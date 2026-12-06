#!/usr/bin/env python3
"""Periods: one setting for orthography and core vocabulary together.

Spelling profile and core list are almost always chosen together — a medieval
text wants medieval folding *and* a medieval word list — and keeping them as two
independent flags means one can be set and the other forgotten. That failure is
silent and it is the expensive one: a medieval text checked against a classical
list quietly treats `episcopus` and `abbās` as unfamiliar and buries the page in
glosses nobody needs.

So a period sets both, and either can still be overridden on its own.

## The list belongs to the reader, not to the text

This is why a period is a *default* rather than a rule. The core list encodes
what a student already knows, which is a fact about the student. Two cases where
the text's date is the wrong guide:

- A classicist reading the Vulgate for the first time knows the classical core
  and not the medieval one. `period: medieval` would under-gloss them.
- A medieval-studies student reading Tacitus knows the medieval core. The
  classical list would gloss `episcopus` at them pointlessly.

The two mistakes are not equally bad. Too small a list over-glosses: irritating,
visible, harmless. Too large a list under-glosses: the student meets a word with
no help and no way of knowing the reader ever considered it. Prefer the smaller
list when unsure.
"""

from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"


def _dir(language="latin"):
    return ASSETS / language

PERIODS = {
    "preclassical": {
        "orthography": "archaic",
        "lists": ["preclassical_core.tsv"],
        "note": ("Spelling folding, an enumerated forms table, and a "
                 "hand-built vocabulary list — not frequency-derived, since no "
                 "lemmatised Old Latin corpus exists. Plautus is also verse: "
                 "set form: verse. See references/orthography.md."),
    },
    "classical": {
        "orthography": "classical",
        "lists": ["classical_core.tsv"],
        "note": None,
    },
    "late": {
        "orthography": "medieval",
        "lists": ["cms_medieval_core.tsv"],
        "note": "Late antique and patristic: medieval spelling has begun.",
    },
    "medieval": {
        "orthography": "medieval",
        "lists": ["cms_medieval_core.tsv"],
        "note": None,
    },
    "contemporary": {
        "orthography": "classical",
        "lists": ["classical_core.tsv", "contemporary_core.tsv"],
        "note": ("Living Latin — Nuntii Latini, Vicipaedia, the Vatican's "
                 "Lexicon Recentis Latinitatis. Unlike renaissance, this one "
                 "does need its own list: computatrum, autocinetum, interrete "
                 "and telephonulum are in no classical corpus. The list is "
                 "hand-built and thin, since there is no lemmatised corpus of "
                 "contemporary Latin to count."),
    },

    # Greek varieties. For Latin a period is a date; for Greek it is a dialect,
    # because an Atticising author of the second century AD writes classical
    # Attic and Homer is chronologically first but dialectally sui generis.
    "attic": {
        "orthography": "attic",
        "lists": ["attic_core.tsv"],
        "note": None,
    },
    "koine": {
        "orthography": "koine",
        "lists": ["koine_core.tsv"],
        "note": None,
    },
    "ionic": {
        "orthography": "ionic",
        "lists": ["ionic_core.tsv", "attic_core.tsv"],
        "note": "Herodotus and the Hippocratic corpus; an Ionic reader is "
                "assumed to know Attic as well.",
    },
    "homeric": {
        "orthography": "homeric",
        "lists": ["homeric_core.tsv"],
        "note": "Epic diction is a dialect of its own and shares little "
                "vocabulary with Attic prose.",
    },
    "renaissance": {
        "orthography": "classical",
        "lists": ["classical_core.tsv"],
        "note": ("Humanist and later Neo-Latin is deliberately classicising, so "
                 "it takes the classical list and spelling. There is no "
                 "Renaissance supplement, and measurement says none is wanted: "
                 "what Lhomond leaves unmatched is sex, piscis, firmamentum, "
                 "limus — ordinary classical words missing from a thousand-word "
                 "core, not humanist coinage."),
    },
}


# Learned medieval Greek is not medieval Latin. An Attic-oriented starting
# profile suits an Atticising historian, without claiming a Byzantine lexicon
# or modelling vernacular, documentary, or regional Greek.
GREEK_MEDIEVAL = {
    "orthography": "attic",
    "lists": ["attic_core.tsv"],
    "note": ("Learned Byzantine Greek: using Attic matching and core vocabulary "
             "as a starting point, not a dedicated Byzantine list. Review the "
             "glosses or override the assumed lists for your readers."),
}


# Greek printed poetry is not Humanist Latin. Until there is a suitable
# regional baseline, keep Greek matching and disclose the Attic fallback.
GREEK_RENAISSANCE = {
    "orthography": "attic",
    "lists": ["attic_core.tsv"],
    "note": ("Early modern Greek: using Greek matching and Attic core "
             "vocabulary as a starting point, not a vernacular or regional "
             "wordlist. Review the glosses or supply a reader's assumed lists."),
}


# The date selects the later Greek workflow, not a historical lexicon.
# A conservative Greek baseline is preferable to Latin tokenization. Keep
# period supplements empty rather than implying that an Attic list is modern.
GREEK_CONTEMPORARY = {
    "orthography": "attic",
    "lists": [],
    "note": ("Later Greek: using Greek spelling matching and the default "
             "Greek core, not a modern or regional lexicon. Review the glosses "
             "or supply the vocabulary your readers know."),
}


def _period_spec(period, language):
    if language == "greek":
        if period == "medieval":
            return GREEK_MEDIEVAL
        if period == "renaissance":
            return GREEK_RENAISSANCE
        if period == "contemporary":
            return GREEK_CONTEMPORARY
    return PERIODS[period]


def lists_for(period, tier, language="latin"):
    """Which core lists a reader at this tier, on a text of this period, knows.

    The list models the student, and the tier is the best proxy available for
    what the student has studied.

    `novice` gets the classical list whatever the text's date. This is not a
    mismatch deliberately imposed to force more glossing — it is the accurate
    answer. A novice reader is by definition someone who has just finished a
    grammar sequence, and grammar sequences are classical almost without
    exception. Their vocabulary is the classical core no matter what they have
    been handed to read next, so giving them the medieval list would credit them
    with words nobody has taught them.

    `reader` gets the period's list. A student reading medieval Latin fluently
    enough to be at this tier is in a course that taught it.

    `scholar` gets everything, cumulatively. Measured on Tacitus, the words the
    medieval list adds over the classical one are `mīles`, `nōmen`, `ēloquentia`,
    `vīgintī`, `memorō` and the like — ordinary Latin that a thousand-word list
    had no room for, not ecclesiastical vocabulary. Stacking it on a classical
    text costs nothing and spares a scholar glosses they do not need.

    The exceptions are real, which is why `assumes` overrides this outright: a
    course teaching ecclesiastical Latin from the beginning produces novice
    readers who do know the medieval core, and a classicist meeting the Vulgate
    for the first time is a scholar who does not.
    """
    if period is None:
        return [], []
    spec = _period_spec(period, language)
    if tier == "bridge":       # pre-rename alias
        tier = "novice"
    if tier == "novice":
        names = []
    elif tier == "scholar":
        greek_periods = {"attic", "koine", "ionic", "homeric"}
        names = sorted({n for key, p in PERIODS.items()
                        if (key in greek_periods) == (language == "greek")
                        for n in p["lists"]})
    else:
        names = list(spec["lists"])

    paths, warnings = [], []
    for name in names:
        p = _dir(language) / name
        if p.exists():
            paths.append(p)
        else:
            warnings.append(
                f"period '{period}' expects {name}, which is not in assets/. "
                f"Falling back to the classical core alone, which will treat "
                f"ordinary {period} vocabulary as unfamiliar. See "
                f"references/vocabulary-lists.md.")
    if tier == "novice" and spec["lists"]:
        core_language = "Greek" if language == "greek" else "Latin"
        warnings.append(
            f"tier 'novice' keeps the DCC {core_language} core for '{period}' "
            f"without adding the {period} vocabulary supplements. Set 'assumes' "
            f"on the page if your students know a different vocabulary list.")
    return paths, warnings


def resolve(period, tier=None, language="latin"):
    """Return (orthography, [list paths], warnings) for a period and tier."""
    if period is None:
        return None, [], []
    if period not in PERIODS:
        raise ValueError(f"unknown period {period!r}; "
                         f"expected one of {sorted(PERIODS)}")
    spec = _period_spec(period, language)
    paths, warnings = lists_for(period, tier or "reader", language)
    if spec["note"]:
        warnings.append(f"period '{period}': {spec['note']}")
    return spec["orthography"], paths, warnings


def add_period_arg(parser):
    parser.add_argument(
        "--period", choices=sorted(PERIODS), default=None,
        help="set orthography and core lists together; overridden by "
             "--orthography or --core-list given explicitly")
    parser.add_argument(
        "--assumes", action="append", metavar="FILE",
        help="core lists the student is known to have studied; overrides "
             "whatever the period and tier would otherwise choose")
    return parser
