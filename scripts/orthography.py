#!/usr/bin/env python3
"""Orthographic folding for matching. Never for display.

A core vocabulary list is a list of spellings. A text that spells the same words
differently will not match it, and every failure to match becomes a word the
page glosses as unknown — so a medieval reader spends apparatus defining `omo`
to a student who knows `homo` perfectly well. Measured on the Johannine Prologue
and Tacitus *Annals* 1.1 respelled with medieval conventions, four to six forms
per passage broke on spelling alone, and they were content words: `dominacio`,
`potencia`, `gracia`.

This module folds spelling variants so that matching sees through them.

Two rules govern everything here.

**Folding is convergent, not corrective.** Both the text's spelling and the core
list's spelling pass through the same function and must land on the same key.
The key need not be a real Latin word — `gratia` and `gracia` both fold to
`gracia`, and it does not matter which direction wins, only that they agree.

**The printed text is never folded.** Students read exactly what the source has.
Folding happens on the way into a comparison and nowhere else. If a folded form
ever reaches a page, that is a bug.

Profiles are opt-in per project, because folding is lossy: `ae` → `e` makes
`aequus` and `equus` the same word, which is right for a scribe who wrote them
identically and wrong for Cicero.
"""

import re
import unicodedata

PROFILES = ("classical", "medieval", "archaic",
            "attic", "koine", "ionic", "homeric")

LATIN_PROFILES = ("classical", "medieval", "archaic")
GREEK_PROFILES = ("attic", "koine", "ionic", "homeric")

# Greek diacritics carry more information than Latin macrons, so the Latin
# approach must not simply be copied.
#
# Accents are stripped. They cannot be kept: enclitics shift the accent of the
# word before them (λόγος becomes λόγός before one) and dialects accent
# differently, so an accented key matches nothing reliably. Stripping merges
# τις with τίς — indefinite with interrogative — and that is accepted, because
# for deciding whether a word is in the core list both are words the student
# knows. The distinction belongs to the gloss and the note, and never belonged
# to the matcher.
#
# Breathings and iota subscript are KEPT. They separate real words that accents
# alone do not: ἡ from ἠ, and the subscript marks a case ending.
ACCENTS = {
    "\u0301",  # oxia / acute
    "\u0300",  # varia / grave
    "\u0342",  # perispomeni / circumflex
    "\u0304",  # macron, where an edition marks quantity
    "\u0306",  # breve
}
KEEP_MARKS = {
    "\u0313",  # psili, smooth breathing
    "\u0314",  # dasia, rough breathing
    "\u0345",  # ypogegrammeni, iota subscript
    "\u0308",  # dialytika, which distinguishes a diphthong from two vowels
}
_profile = "classical"

# Word-level substitutions, applied before the letter rules. Used where a
# general rule would do damage: folding `ch` to `h` everywhere would wreck
# `pulcher`, but `michi` and `nichil` are worth handling by name.
# Latin letters, Greek and Greek Extended, plus the marks that write elision.
# The apostrophe has to survive tokenisation: in Greek it is not punctuation but
# part of the word, and dropping it turns δι᾽ into δι, which matches nothing.
# Include editorial accents such as Plautus' iússu and let a combining
# mark remain attached to its letter, not split an otherwise ordinary word.
# Latin Extended Additional includes precomposed underdotted letters used
# in documentary editions, e.g. Vindolanda ụạḷeam. Match as for decomposed
# underdots without changing the letters the reader actually sees.
# U+02C9 is a spacing macron in epigraphic Greek, not a word separator.
# The Greek block intersperses question mark (037E) and ano teleia
# (0387) with letters. Keep punctuation outside analysis tokens.
WORD_LETTER = r"[A-Za-z\u00C0-\u00D6\u00D8-\u00F6\u00F8-\u017F\u0370-\u037d\u037f-\u0386\u0388-\u03ff\u1e00-\u1eff\u1f00-\u1fff]"
WORD_RE = (rf"(?:{WORD_LETTER}[\u0300-\u036f\u02c9]*)+"
           r"[\u2019\u1fbd\u02bc']?")

# Elided forms, restored before matching. Greek elides far more than Latin and
# writes the apostrophe, so this is spelling rather than metre. The aspirated
# set — ἐφ᾽, καθ᾽, μεθ᾽, ἀνθ᾽, ὑφ᾽ — is elision plus assimilation to a following
# rough breathing, and would otherwise be missed twice over.
ELIDED = {
    "δι": "διά", "ἀπ": "ἀπό", "ἐπ": "ἐπί", "ὑπ": "ὑπό", "μετ": "μετά",
    "κατ": "κατά", "παρ": "παρά", "ἀντ": "ἀντί", "ἀμφ": "ἀμφί",
    "ἐφ": "ἐπί", "ὑφ": "ὑπό", "καθ": "κατά", "μεθ": "μετά", "ἀνθ": "ἀντί",
    "δ": "δέ", "τ": "τε", "ἀλλ": "ἀλλά", "οὐδ": "οὐδέ", "μηδ": "μηδέ",
    "οὔτ": "οὔτε", "μήτ": "μήτε", "ἔτ": "ἔτι", "τοῦτ": "τοῦτο",
    "ταῦτ": "ταῦτα", "πάντ": "πάντα", "ἅμ": "ἅμα", "ἄρ": "ἄρα",
}

MEDIEVAL_WORDS = {
    "michi": "mihi", "nichil": "nihil", "nichilominus": "nihilominus",
    "michimet": "mihimet",
}

ARCHAIC_WORDS = {
    "quom": "cum", "duellum": "bellum", "duelli": "belli",
    "endo": "in", "sed": "sed", "siet": "sit", "sient": "sint",
    "escit": "erit", "quoius": "cuius", "quoi": "cui",
}


def set_profile(name):
    global _profile
    if name is None:
        return _profile
    if name not in PROFILES:
        raise ValueError(f"unknown orthography profile {name!r}; "
                         f"expected one of {PROFILES}")
    _profile = name
    return _profile


def get_profile():
    return _profile


def strip_macrons(text):
    d = unicodedata.normalize("NFD", text)
    return unicodedata.normalize(
        "NFC", "".join(c for c in d if not unicodedata.combining(c)))


def fold_greek(word, profile):
    """Fold a Greek word to a comparison key.

    NFD first, always. `ᾳ` is either U+1FB3 or alpha plus U+0345; the two look
    identical on the page and compare unequal, so nothing else works until the
    string is decomposed. Final sigma folds to medial — a purely positional
    variant that would otherwise split every noun in the genitive."""
    # Some epigraphic editions print vowel length with a spacing macron.
    # Treat it like a combining macron for matching, not for display.
    word = word.replace("\u02c9", "")
    # Restore an elided word before anything else, so διά and δι᾽ meet.
    bare = word.rstrip("\u2019\u1fbd\u02bc'")
    if bare != word:
        key = unicodedata.normalize("NFC", "".join(
            c for c in unicodedata.normalize("NFD", bare.lower())
            if not unicodedata.combining(c) or c in KEEP_MARKS))
        word = ELIDED.get(key, bare)
    w = unicodedata.normalize("NFD", word.lower())
    w = "".join(c for c in w if not unicodedata.combining(c) or c in KEEP_MARKS)
    w = unicodedata.normalize("NFC", w)
    w = w.replace("\u03c2", "\u03c3")          # final sigma to medial

    # -σσ-/-ττ- and -ρσ-/-ρρ- are folded in EVERY Greek profile, not only the
    # Ionic ones. The alternation marks a dialect, but the core list has a
    # dialect of its own: DCC prints πράσσω and θάλασσα, so an Attic text
    # writing πράττω and θάλατταν would miss its own vocabulary list. Folding
    # both sides to one shape is what makes the list usable at all.
    w = w.replace("\u03c3\u03c3", "\u03c4\u03c4")       # -σσ- to -ττ-
    w = w.replace("\u03c1\u03c3", "\u03c1\u03c1")       # -ρσ- to -ρρ-

    if profile in ("ionic", "homeric"):
        # These are genuinely dialectal and belong to the profile.
        w = w.replace("\u03c3\u03b5\u03c3\u03c3\u03b9", "\u03bf\u03b9\u03c3")  # -εσσι to -οις
        w = w.replace("\u03bf\u03b9\u03bf", "\u03bf\u03c5")            # -οιο to -ου
        # Original long alpha became eta in Ionic everywhere; Attic reverted to
        # alpha after epsilon, iota and rho. Folding the other way lets an Attic
        # list match Ionic text. It over-applies — Attic ῥήτωρ keeps its eta and
        # is folded too — but folding runs on both sides, so the two still meet.
        # Over-folding costs false merges, never false misses.
        w = re.sub("(?<=[\u03b5\u03b9\u03c1])\u03b7", "\u03b1", w)

    if profile == "koine":
        w = w.replace("\u03b3\u03b9\u03bd", "\u03b3\u03b9\u03b3\u03bd")  # γιν- to γιγν-
        w = w.replace("\u03bf\u03c5\u03b8", "\u03bf\u03c5\u03b4")          # οὐθ- to οὐδ-
        w = w.replace("\u03bc\u03b7\u03b8", "\u03bc\u03b7\u03b4")          # μηθ- to μηδ-

    return w


def expand_latin_ligatures(text):
    """Comparison only: æ/œ are typographical variants of ae/oe."""
    return text.replace("æ", "ae").replace("œ", "oe")


def fold(word, profile=None):
    """Fold a word to a comparison key under the active profile."""
    p = profile or _profile
    if p in GREEK_PROFILES:
        return fold_greek(word, p)
    w = expand_latin_ligatures(strip_macrons(word).lower())
    # every profile: the u/v and i/j distinction is an editorial convention,
    # not a feature of the language
    w = w.replace("v", "u").replace("j", "i")

    if p == "medieval":
        w = MEDIEVAL_WORDS.get(w, w)
        w = w.replace("ae", "e").replace("oe", "e")   # monophthongisation
        w = re.sub(r"ti(?=[aeou])", "ci", w)          # gratia / gracia
        w = w.replace("ph", "f")                      # philosophus / filosofus
        w = w.replace("y", "i")                       # sylua / silua
        w = re.sub(r"^h", "", w)                      # unstable initial h
        w = w.replace("th", "t")

    elif p == "archaic":
        w = ARCHAIC_WORDS.get(w, w)
        w = re.sub(r"ai\b", "ae", w)                  # aulai / aulae
        # No ae -> e here. That is the MEDIEVAL monophthongisation and it was
        # copied into this profile by mistake, where it runs against the history:
        # Old Latin has ai becoming ae, not ae becoming e. Measured on Plautus it
        # broke aedis and deaeque while fixing nothing, and the profile as a whole
        # scored worse than no profile at all.
        w = re.sub(r"os\b", "us", w)                  # seruos / seruus
        w = re.sub(r"om\b", "um", w)                  # suom / suum
        w = w.replace("ss", "s")                      # caussa / causa
        w = w.replace("ei", "i")                       # deiuos / diuus
        w = w.replace("uo", "u") if w.endswith("uom") else w

    return re.sub(r"[^a-z]", "", w)


def add_profile_arg(parser):
    parser.add_argument(
        "--orthography", choices=PROFILES, default=None,
        help="spelling profile for matching only; never affects printed text")
    return parser
