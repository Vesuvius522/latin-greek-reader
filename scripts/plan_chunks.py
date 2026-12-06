#!/usr/bin/env python3
"""Measure a passage's difficulty and recommend how much of it fits on a page.

Usage:
    python scripts/plan_chunks.py passage.txt --tier novice
    echo "In principio erat Verbum..." | python scripts/plan_chunks.py - --tier reader

Tier sets the baseline chunk; difficulty shortens it. A novice student reading
Tacitus gets fewer lines than a novice student reading Nepos, because the
constraint is how much the reader can absorb, not how much fits on paper.

Three things are measured, none of which needs a parser:

  lexical      share of tokens outside the DCC core list
  subordinate  subordinating markers per 100 tokens (how deeply clauses nest)
  period       mean words per sentence (how long a thought runs)

These are proxies, not parses. They rank passages sensibly against each other
and should not be read as absolute scores.
"""

import argparse
import re
import unicodedata
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_page import (  # noqa: E402
    load_core_list, normalise, set_core_lists, add_core_list_arg, set_language,
    load_names,
)
from orthography import WORD_RE, set_profile, add_profile_arg  # noqa: E402
from dialogue import add_speaker_label_arg, without_speaker_labels  # noqa: E402
from diagram_labels import add_diagram_label_arg, without_diagram_labels  # noqa: E402
from inline_references import add_inline_reference_arg, without_inline_references  # noqa: E402
from periods import resolve as resolve_period, add_period_arg  # noqa: E402

# Markers that introduce or signal a subordinate clause. Deliberately broad:
# several are ambiguous (cum, quod, ut), and counting them all is fine for a
# relative difficulty score even though a parser would disambiguate.
SUBORDINATORS = {
    "ut", "ne", "cum", "si", "nisi", "quod", "quia", "quoniam", "dum", "donec",
    "priusquam", "antequam", "postquam", "quamquam", "quamvis", "etsi", "licet",
    "ubi", "quando", "quotiens", "simulac", "simulatque", "quasi", "tamquam",
    "quo", "quominus", "quin",
    "qui", "quae", "quod", "quem", "quam", "quos", "quas", "cuius", "cui",
    "quibus", "quorum", "quarum", "quo", "qua", "quibuscum",
}

# A deliberately conservative heuristic, not a clause parser. Skip especially
# ambiguous forms such as ὡς and unaccented homographs of the article.
GREEK_SUBORDINATORS = {
    "ἵνα", "ὅτι", "διότι", "ὅπως", "ὅκως", "ὥστε",
    "ἐπεί", "ἐπειδή", "ἐπειδήπερ", "ὅτε", "ὅταν", "ὁπότε",
    "εἰ", "ἐάν", "ἐπήν", "ἐπάν",
}

TIERS = {
    "novice":  {"base": 8,  "floor": 4,  "notes": (3, 5)},
    "reader":  {"base": 14, "floor": 8,  "notes": (4, 8)},
    "scholar": {"base": 14, "floor": 9,  "notes": (6, 12)},
}


# Suppletive and irregular paradigms. These are the highest-frequency words in
# any Latin text and none of them can be reached by stem-matching a headword
# (sum -> erat, is -> eum, fero -> tulit). Leaving them out made the lexical
# measure count the commonest words in the language as unknown vocabulary.
IRREGULAR = set("""
sum es est sumus estis sunt eram eras erat eramus eratis erant ero eris erit
erimus eritis erunt fui fuisti fuit fuimus fuistis fuerunt fuere fueram fuerat
fueramus fuerant fuero fuerit sim sis sit simus sitis sint essem esses esset
essemus essetis essent fuerim fuerimus fuissem fuisset fuissent esse fuisse
futurus futura futurum forem foret
possum potes potest possumus potestis possunt poteram poterat poterant potero
poterit potui potuit potuimus potuerunt possim possit possint possem posset
possemus possent posse potuisse potens potentis
eo is it imus itis eunt ibam ibat ibant ibo ibit ii ivi iit ierunt ieram eam
eas eat eamus eatis eant irem iret irent ire isse iens euntis eundum itum
fero fers fert ferimus fertis ferunt ferebam ferebat ferebant feram feret tuli
tulisti tulit tulimus tulerunt latum lata latus ferre tulisse ferens ferentis
volo vis vult volumus vultis volunt volebam volebat volui voluit velim velit
vellem vellet vellent velle nolo non vult nolunt nolebat nolui nolle noli nolite
malo mavis mavult malumus malunt malebat malui mallem mallet malle
fio fis fit fiunt fiebat fiet factus facta factum fieri
is ea id eius ei eum eam eo eos eas eis iis eorum earum earumque
hic haec hoc huius huic hunc hanc hi hae horum harum his
ille illa illud illius illi illum illam illo illae illorum illarum illis illos
illas
ipse ipsa ipsum ipsius ipsi ipso ipsam ipsae ipsorum ipsarum ipsis ipsos ipsas
iste ista istud istius isti istum istam isto
idem eadem eiusdem eidem eundem eandem eodem eaedem eorundem earundem eisdem
qui quae quod cuius cui quem quam quo qua quibus quorum quarum quos quas
quicumque quaecumque quodcumque
quis quid quem quam cuius cui quo qua quibus
nos nobis vos vobis me mihi te tibi se sibi sui ego tu nostri vestri
do das dat damus datis dant dabam dabat dedi dedit dederunt datum data datus
dare dedisse dans
""".split())

MIN_STEM = 4

_IRREG_CACHE = {}


def _folded_irregular():
    """The irregular table is written in classical spelling, so it needs folding
    under the active profile like everything else."""
    from orthography import get_profile
    p = get_profile()
    if p not in _IRREG_CACHE:
        _IRREG_CACHE[p] = {normalise(w) for w in IRREGULAR}
    return _IRREG_CACHE[p]


# Greek endings, longest first so the longest match wins. Greek inflects more
# heavily than Latin and the list is correspondingly longer.
_RAW_GREEK_ENDINGS = (
    "ομενος", "ομενον", "ομενη", "μενος", "μενον", "μενη", "σθαι",
    "οντος", "ουσιν", "ουσι", "ονται", "οντο", "ομεν", "ετε", "ουν",
    "ματος", "ματι", "ματα", "μασι",
    "ειν", "εις", "ει", "ω", "εται", "εσθε", "ομαι", "ται", "μαι",
    "ους", "οις", "ον", "ου", "ῳ", "οι", "ος", "ς", "ν",
    "ης", "ῃ", "ην", "η", "αι", "ας", "ᾳ", "αν", "α",
    "ες", "ων", "σιν", "σι", "ις", "ιν", "ας", "εως", "εων",
)

# The endings are matched against FOLDED headwords, where final sigma has become
# medial. Writing them with ς silently matched nothing: ἄνθρωπος folds to
# ἀνθρωποσ, so the ending "ος" never fired and no noun stemmed at all.
GREEK_ENDINGS = tuple(e.replace("\u03c2", "\u03c3") for e in _RAW_GREEK_ENDINGS)

# A syllabic augment is prefixed, so it defeats prefix matching outright:
# ἐγένετο shares no opening with γίνομαι. Stripping a leading epsilon and
# retrying recovers the regular cases; the suppletive ones are what the
# irregular table is for.
AUGMENTS = ("ἐ", "ἠ", "ᾐ", "ε", "η")


def build_stems_greek(core):
    """Truncate Greek headwords to a matchable stem.

    Two guards, both learned by measurement. A first attempt used a floor of 2
    for short headwords so that θεός would reach θεόν; tested against Hebrews it
    accepted 63% of the lemmas lying outside the DCC 500, because two-letter
    particles — γε, τε, δέ — became stems that prefix-matched every word
    beginning with those letters, and γεωργέω was counted known on the strength
    of γε.

    So: no stem shorter than three characters, and none built from a headword
    too short to inflect. Indeclinables match exactly or not at all, which is
    right, since they have no other forms to reach."""
    stems = set()
    for h in core:
        if len(h) < 4:
            continue                       # indeclinables: exact match only
        s = h
        for end in GREEK_ENDINGS:
            if s.endswith(end) and len(s) - len(end) >= 3:
                s = s[: -len(end)]
                break
        if len(s) >= 3:
            stems.add(s)
    return stems


def is_known_greek(tok, core, stems, ratio=0.6, solid=5):
    """A stem matches if it covers most of the token, or is long in itself.

    Prefix matching alone lets a three-letter stem claim a nine-letter word. But
    a flat ratio is too blunt the other way: πιστευ- covers only 55% of
    πιστεύουσιν and was refused, though it is plainly the same verb. A long stem
    is evidence on its own, so five characters or more is accepted regardless of
    how long the form it matches has grown."""
    if tok in core:
        return True
    for st in stems:
        if tok.startswith(st) and (len(st) >= solid or len(st) / len(tok) >= ratio):
            return True
    for a in AUGMENTS:
        if tok.startswith(a) and len(tok) > len(a) + 2:
            rest = tok[len(a):]
            if rest in core:
                return True
            if any(rest.startswith(st) and
                   (len(st) >= solid or len(st) / len(rest) >= ratio)
                   for st in stems):
                return True
    return False


def build_stems(core):
    """Truncate headwords to a matchable stem. Latin inflects by suffix, so a
    prefix test recovers most regular forms; short stems are dropped because
    they overmatch, and the words they'd cover are in IRREGULAR anyway."""
    stems = set()
    for h in core:
        s = h
        for end in ("orum", "arum", "ibus", "que", "ium", "ius", "eus", "us",
                    "um", "is", "es", "ae", "as", "os", "am", "em", "im",
                    "o", "a", "e", "i", "s"):
            if s.endswith(end) and len(s) - len(end) >= MIN_STEM:
                s = s[: -len(end)]
                break
        if len(s) >= MIN_STEM:
            stems.add(s)
    return stems


def is_known(tok, core, stems, language="latin"):
    if language == "greek":
        return is_known_greek(tok, core, stems)
    if tok in core or tok in IRREGULAR or tok in _folded_irregular():
        return True
    return any(tok.startswith(s) for s in stems)


# Conventional dotted Roman praenomina (Allen & Greenough §108c).
# Only suppress a dot before a capitalised Latin name-shaped word. Do not
# guess other abbreviations, undotted forms, all-capital inscriptions or
# isolated initials. This is a sentence-length heuristic, not a name parser.
INITIAL_PERIOD = re.compile(
    rf"(?<![\w.'’])(?:A|App|Ap|C|G|Cn|Gn|D|K|L|M['’]?|M[aā]m|"
    rf"N|Num|P|Q|S|Ser|Sex|Sp|T|Ti|Tib)(?P<dot>\.)(?=\s+(?P<name>{WORD_RE}))"
)


def sentences(text, language="latin"):
    # Semicolons and colons do not terminate Latin sentences. The Greek
    # question mark looks like a semicolon; U+037E is canonically equivalent.
    terminal = r"[.?!;\u037e]+" if language == "greek" else r"[.?!]+"
    protected = set()
    if language == "latin":
        for initial in INITIAL_PERIOD.finditer(text):
            name = initial["name"]
            if (name[0].isupper() and any(ch.islower() for ch in name)
                    and unicodedata.name(name[0], "").startswith("LATIN ")):
                protected.add(initial.start("dot"))
    parts, start = [], 0
    for end in re.finditer(terminal, text):
        if end.start() in protected:
            continue
        if part := text[start:end.start()].strip():
            parts.append(part)
        start = end.end()
    if part := text[start:].strip():
        parts.append(part)
    return parts


def capitalised_names(text):
    """Capitalised words that are not sentence-initial.

    The names tables are bounded by the corpus they came from, so a name from a
    text the treebanks do not contain is missed: Parysatis and Kastolos in the
    Anabasis, Lavinia in the Aeneid. Both languages capitalise proper nouns, so
    position supplies what the table lacks.

    Sentence-initial words are excluded, since they are capitalised for position
    rather than for being names. That is why this cannot live in the folding
    layer, which sees one word at a time and has lost the sentence."""
    out, start = set(), True
    for tok in re.findall(r"[^\s]+", text):
        word = re.match(WORD_RE, tok)
        if word:
            w = word.group(0)
            if not start and w[:1].isupper():
                out.add(normalise(w))
            start = False
        if tok.rstrip('"\u2019').endswith((".", ";", "\u00b7", "?", "!", ":")):
            start = True
    return out


def measure(text, core, stems, language="latin", names=frozenset()):
    # The shared word pattern does not span decomposed accent marks. Compose
    # a copy for measurement so a source's Unicode storage does not split words.
    if language == "greek":
        text = unicodedata.normalize("NFC", text)
    # Use the same folding as the passage so accent placement, final sigma,
    # and NFC/NFD do not change the count.
    markers = ({normalise(w) for w in GREEK_SUBORDINATORS}
               if language == "greek" else SUBORDINATORS)
    # Names are set aside rather than counted as difficulty: they belong in
    # skipped_non_core on the page, not in the vocabulary a student must learn.
    # A Latin clause marker is better evidence than a treebank name collision
    # (the table lists Ut) or an uppercase letter in an older edition.
    name_keys = names | capitalised_names(text)
    if language == "latin":
        name_keys = name_keys - markers
    # Use the same remaining words for the displayed count and rate denominators.
    keys = []
    for token in re.finditer(WORD_RE, text):
        word = token.group()
        key = normalise(word)
        if language == "latin" and key == "a":
            # Distinguish the printed praenomen A. (Aulus) from the core
            # preposition a/ā. A folded table key cannot do this by itself.
            if word != "A" or text[token.end():token.end() + 1] != ".":
                keys.append(key)
        elif key and key not in name_keys:
            keys.append(key)
    n = len(keys) or 1
    non_core = sum(1 for k in keys if not is_known(k, core, stems, language))
    subs = sum(1 for k in keys if k in markers)
    sents = sentences(text, language)
    mean_sent = (len(keys) / len(sents)) if sents else len(keys)

    return {
        "tokens": len(keys),
        "sentences": len(sents),
        "lexical": non_core / n,
        "subordinate": subs / n * 100,
        "period": mean_sent,
    }


def difficulty(m):
    """Fold the three measures into 0..1. Anchors are rough and calibrated by
    hand against familiar texts; treat the ranking as meaningful and the
    absolute number as indicative only."""
    lex = min(m["lexical"] / 0.45, 1.0)          # 45% non-core reads as very hard
    sub = min(m["subordinate"] / 14.0, 1.0)      # 14 per 100 tokens is dense
    per = min(max(m["period"] - 8, 0) / 22.0, 1.0)  # 30-word sentences are long
    return 0.45 * lex + 0.35 * sub + 0.20 * per


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("passage", type=str, help="text file, or - for stdin")
    ap.add_argument("--tier", choices=sorted(TIERS), default="novice")
    ap.add_argument("--form", choices=("prose", "verse"), default="prose",
                    help="verse lines are fixed by the poet and carry fewer "
                         "words, so more of them fit a sheet")
    add_profile_arg(ap)
    add_core_list_arg(ap)
    add_period_arg(ap)
    add_speaker_label_arg(ap)
    add_diagram_label_arg(ap)
    add_inline_reference_arg(ap)
    ap.add_argument("--language", choices=("latin", "greek"), default="latin")
    args = ap.parse_args()

    text = sys.stdin.read() if args.passage == "-" \
        else Path(args.passage).read_text(encoding="utf-8")

    text = without_speaker_labels(text, args.speaker_label)
    text, labels_removed = without_diagram_labels(text, args.diagram_label)
    text, references_removed = without_inline_references(text, args.inline_reference)
    set_language(args.language)
    p_orth, p_lists, warnings = resolve_period(args.period, args.tier, args.language)
    default_profile = "koine" if args.language == "greek" else "classical"
    set_profile(args.orthography or p_orth or default_profile)
    set_core_lists(args.core_list or args.assumes or p_lists)
    if args.assumes and not args.core_list:
        warnings = [w for w in warnings if not w.startswith("tier 'novice'")]
    for w in warnings:
        print(f"NOTE  {w}\n")
    core = load_core_list()
    if core is None:
        print("FAIL  assets/dcc_core_latin.tsv not found; cannot measure lexical "
              "difficulty. See references/data-sources.md.")
        return 1

    stems = (build_stems_greek(core) if args.language == "greek"
             else build_stems(core))
    m = measure(text, core, stems, args.language, load_names())
    d = difficulty(m)
    spec = TIERS[args.tier]
    lines = max(spec["floor"], round(spec["base"] * (1 - 0.45 * d)))
    if args.form == "verse":
        # The baselines were calibrated on prose lines of roughly 68 characters.
        # A hexameter runs nearer 45, so the same number of verse lines fills
        # about two thirds of the sheet and leaves the page thin. The line is
        # still the unit — it is simply a smaller one.
        lines = round(lines * 1.4)

    band = "gentle" if d < 0.33 else "moderate" if d < 0.6 else "demanding"

    print(f"Passage: {m['tokens']} tokens, {m['sentences']} sentences")
    if args.inline_reference:
        print(f"  Skipped {references_removed} exact inline reference(s) in planning only.")
    if args.diagram_label:
        print(f"Excluded {labels_removed} diagram label occurrence(s) from analysis.")
    print()
    print(f"  lexical      {m['lexical']*100:5.1f}%  of tokens outside the core list")
    print(f"  subordinate  {m['subordinate']:5.1f}   markers per 100 tokens")
    print(f"  period       {m['period']:5.1f}   mean words per sentence")
    print()
    print(f"Difficulty: {d:.2f} ({band})")
    print(f"Tier: {args.tier}  (baseline {spec['base']} lines)")
    print()
    unit = "verse lines" if args.form == "verse" else "lines"
    print(f"RECOMMENDED CHUNK: {lines} {unit} per page, "
          f"{spec['notes'][0]}-{spec['notes'][1]} notes")

    if d >= 0.6 and args.tier == "novice":
        # Report each measure as a share of its own ceiling, rather than naming
        # a single "largest contribution". The weighted contributions are not
        # comparable for diagnosis: lexical load carries the heaviest weight and
        # sits near its ceiling for almost any medieval text, so it wins that
        # test every time and distinguishes nothing. Measured on the Gesta, the
        # opening (0.84) and the narrative two sections later (0.65) both came
        # back "vocabulary" although what separates them is period length —
        # 56 words a sentence against 14.
        parts = [("vocabulary", min(m["lexical"] / 0.45, 1.0)),
                 ("subordination", min(m["subordinate"] / 14.0, 1.0)),
                 ("sentence length", min(max(m["period"] - 8, 0) / 22.0, 1.0))]
        print("\nDemanding for a novice reader. Each measure against its ceiling:")
        for name, r in parts:
            print(f"  {name:<16} {r * 100:3.0f}%{'  <-- at ceiling' if r >= 0.95 else ''}")

        high = [n for n, r in parts if r >= 0.7]
        print()
        if "sentence length" in high:
            print(f"Sentences average {m['period']:.0f} words. Glossing cannot help with")
            print("that and a shorter chunk only postpones it.")
            print("Difficulty varies widely inside a single work, so measure another")
            print("passage before settling on this one. Prefaces are often the most")
            print("elaborate part, but not reliably: Einhard's hardest chapter is in")
            print("the middle of the work, and Genesis opens with its easiest.")
        if "subordination" in high:
            print("Clauses nest deeply. Short chunks and generous notes help, but this")
            print("is the hardest of the three to gloss around.")
        if "vocabulary" in high and len(high) == 1:
            print("Only the vocabulary is high, which glossing answers. Workable with a")
            print("short chunk and a full apparatus — check the core list matches the")
            print("period first (references/vocabulary-lists.md).")
        elif "vocabulary" in high:
            print("Vocabulary is high too, but it is near its ceiling on almost any")
            print("medieval text and is the least informative of the three.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
