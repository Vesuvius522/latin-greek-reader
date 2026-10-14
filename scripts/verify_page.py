#!/usr/bin/env python3
"""Check a drafted reader page against the things that have right answers.

Usage:
    python scripts/verify_page.py work/page-1.json

Exit code 0 means every mechanical check passed. Exit code 1 means at least
one FAIL. Warnings do not affect the exit code.

This script deliberately checks only what is objectively verifiable. It says
nothing about whether a gloss carries the right sense, whether a morphological
identification is correct, or whether a grammar note is true. Those need a
reader who knows Latin.
"""

import argparse
import json
import pathlib
import difflib
import re
import sys
import unicodedata
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
ASSETS = SKILL_ROOT / "assets"

# Language is a property of the page, and everything language-specific lives in
# assets/<language>/. The scripts themselves are almost entirely neutral: of
# roughly 3,100 lines, about 150 were Latin-specific, and they are the tables
# rather than the logic.
LANGUAGES = ("latin", "greek")
DEFAULT_LANGUAGE = "latin"
BASE_LIST = {"latin": "dcc_core_latin.tsv", "greek": "dcc_core_greek.tsv"}

_language = DEFAULT_LANGUAGE


def set_language(name):
    global _language
    if name is None:
        return _language
    if name not in LANGUAGES:
        raise ValueError(f"unknown language {name!r}; expected one of {LANGUAGES}")
    _language = name
    return _language


def get_language():
    return _language


def forms_path():
    """Attested inflected forms of the core headwords, kept beside the list.

    Greek needs this far more than Latin does. Prefix matching is defeated by
    the augment (ἐγένετο shares no opening with γίνομαι), by reduplication
    (γέγονεν), by stem change (ἐλάβομεν beside λαμβάνω) and by contraction. And
    the DCC list gives ὁ ἡ τό and nothing else of the article, while a page of
    Greek is full of τόν, τῶν, τῇ, τοῖς.

    Enumerating what a lemmatised corpus actually attests sidesteps all of it,
    and is only possible because such a corpus exists for Greek."""
    return ASSETS / _language / "forms.tsv"


# Which attested-forms tables a profile draws on. Every entry is a form of a
# core headword, so a table can only improve coverage and never cause a false
# acceptance — but a Homeric form counting as known under an Attic profile would
# still understate the difficulty for a student who has never read Homer, so the
# tables follow the dialects. An Ionic reader is assumed to know Attic too.
def names_path():
    """Attested forms of proper names.

    Names are not vocabulary a student learns, and on a real page they go into
    skipped_non_core. But the difficulty measure counted every one as unknown,
    and a historical narrative is full of them: seven of the fourteen unmatched
    forms in the opening of the Anabasis are Darius, Cyrus, Artaxerxes and a
    place called Kastolos. Counting those as difficulty overstates the text.

    Names inflect, so a list of nominatives catches almost nothing — Δαρείου
    never meets Δαρεῖος. The forms are enumerated like any other paradigm."""
    return ASSETS / _language / "names.tsv"


def load_names():
    p = names_path()
    return _read_list(p) if p.exists() else set()


FORMS_BY_PROFILE = {
    "attic":   ("attic_forms.tsv",),
    "koine":   ("forms.tsv",),
    "ionic":   ("ionic_forms.tsv", "attic_forms.tsv"),
    "homeric": ("homeric_forms.tsv",),
}


LATIN_FORMS_BY_PROFILE = {"archaic": ("archaic_forms.tsv", "forms.tsv")}


def forms_paths():
    if _language != "greek":
        names = LATIN_FORMS_BY_PROFILE.get(get_profile(), ("forms.tsv",))
        return [ASSETS / _language / n for n in names
                if (ASSETS / _language / n).exists()]
    names = FORMS_BY_PROFILE.get(get_profile(), ("forms.tsv",))
    return [ASSETS / _language / n for n in names
            if (ASSETS / _language / n).exists()]


def core_list_path():
    return ASSETS / _language / BASE_LIST[_language]

# Extra lists merged into the core vocabulary. A classical list is the wrong
# instrument for a medieval text: on the Gesta Francorum the DCC list leaves 45%
# of tokens unmatched, not because the Latin is hard but because words like
# episcopus, abbas and evangelium were never in it. Stack a period-appropriate
# list on top rather than replacing it, since the classical core is still
# largely valid.
_extra_lists = []


def set_core_lists(paths):
    global _extra_lists
    _extra_lists = [Path(p) for p in (paths or [])]
MACRON_TABLE = SKILL_ROOT / "assets" / "macrons.txt"

VALID_CONFIDENCE = {
    "high", "check-sense", "check-form", "check-macron", "check-claim",
}

# Per-tier limits. See references/tiers.md for what each tier is for.
# "bridge" was the original name for the novice tier. Accepted as an alias so
# pages drafted before the rename still verify.
TIER_ALIASES = {"bridge": "novice"}

# `fill` is the share of the sheet a finished page should reach. `cap_lift` is
# the fill below which the note cap may be exceeded.
#
# The cap is pedagogical rather than spatial — past it a page stops being a text
# with help and becomes a commentary read instead of the Latin — so it does not
# simply yield to empty space. But a page that is still thin at its shortest
# allowed chunk is thin because the passage is dense, and a dense passage
# genuinely warrants more notes. Letting the cap lift only below two thirds
# relaxes it exactly where the difficulty justifies it, and the page reaching
# two thirds stops it again.
#
# novice targets two thirds rather than three quarters: a novice annotates, and
# the margin is used.
# `notes` is (floor, flat cap). The working cap is the greater of the flat cap
# and `note_ratio` x lines, bounded by `note_ceiling`.
#
# A flat per-page cap makes note density depend on chunk length, which is
# arbitrary: measured on the Gesta, lengthening pages from 8-14 lines to 14-16
# dropped support from 0.88 notes a line to 0.50, and squeezed the severity-2
# notes off page 2. What the cap is really guarding is commentary-ness, and that
# is notes per line of text, not notes per sheet.
#
# Taking the greater of the two never removes a slot a page has today. The
# ratios keep the tiers distinct and in the right order — a novice needs more
# help per line than a reader, and a scholar page is apparatus by design.
TIERS = {
    "novice":  {"lines": (4, 9),  "notes": (3, 5),  "note_words": 25,
                "note_ratio": 0.80, "note_ceiling": 8,
                "fill": 67, "cap_lift": 67},
    "reader":  {"lines": (8, 16), "notes": (4, 8),  "note_words": 40,
                "note_ratio": 0.65, "note_ceiling": 12,
                "fill": 75, "cap_lift": 67},
    "scholar": {"lines": (8, 14), "notes": (6, 12), "note_words": 90,
                "note_ratio": 1.00, "note_ceiling": 16,
                "fill": 75, "cap_lift": 67},
}


def note_cap(tier, n_lines):
    """The working note cap for a page of this many lines."""
    spec = TIERS[tier]
    return min(spec["note_ceiling"],
               max(spec["notes"][1], round(spec["note_ratio"] * n_lines)))

# Register that belongs to higher tiers only. A novice reader who stops to
# weigh a textual crux has stopped reading Latin, so these are checked for.
# A keyword scan catches the obvious cases and misses subtle ones: a floor,
# not a guarantee.
HIGHER_TIER_REGISTER = {
    "greek", "hebrew", "aramaic", "septuagint", "manuscript", "manuscripts",
    "codex", "variant", "variants", "editions", "editors", "emendation",
    "crux", "patristic", "scholars", "commentators", "vulgate tradition",
    "textual", "attested", "reading of", "some editions", "other editions",
}


# --------------------------------------------------------------------------
# normalisation
# --------------------------------------------------------------------------

sys.path.insert(0, str(Path(__file__).resolve().parent))
from orthography import (  # noqa: E402
    fold, strip_macrons, set_profile, get_profile, add_profile_arg, PROFILES,
    WORD_RE,
)
from periods import resolve as resolve_period, add_period_arg  # noqa: E402


def apply_period(period, orthography, core_lists, report=None, tier=None,
                 assumes=None):
    """Period and tier supply defaults; anything named explicitly wins.

    Precedence, narrowest first: an explicit list, then `assumes` (what the
    student is known to have studied), then what the period and tier imply."""
    p_orth, p_lists, warnings = resolve_period(period, tier, get_language())
    default_profile = "koine" if get_language() == "greek" else "classical"
    set_profile(orthography or p_orth or default_profile)
    chosen = core_lists or assumes or p_lists
    if assumes and not core_lists:
        warnings = [w for w in warnings if not w.startswith("tier 'novice'")]
    set_core_lists(chosen)
    if report is not None:
        for w in warnings:
            report.warn("period", w)
    return warnings


def normalise(word):
    """Fold a word to a comparison key under the active orthographic profile.

    Matching only. The printed text is never folded — students read exactly
    what the source has. See scripts/orthography.py."""
    return fold(word)


def sort_key(word):
    """Alphabetising key. Deliberately does NOT fold u/v or i/j: students scan
    the list in conventional spelling, so 'virtus' belongs under v, not u.

    Greek letters are kept as well. Stripping to [a-z] alone reduced every Greek
    headword to the empty string, so an entire vocabulary list counted as one
    repeated word and the duplicate check fired on all of it."""
    w = strip_macrons(word).lower().replace("\u03c2", "\u03c3")
    return re.sub(r"[^a-z\u03b1-\u03c9]", "", w)


ENCLITICS = ("que", "ve", "ne")


def tokenise(text):
    """Map each surface word in a line to the set of keys it may match on.

    Returns {surface_key: {surface_key, enclitic-stripped variant, ...}}.

    The distinction matters: enclitic stripping is speculative — 'quoque' is one
    word, not 'quo' + '-que'. So variants widen what a form may match against,
    but only the surface form has to be accounted for in coverage. Treating
    variants as separate words invents vocabulary that isn't in the passage.
    """
    raw = re.findall(WORD_RE, text)
    tokens = {}
    for word in raw:
        key = normalise(word)
        if not key:
            continue
        variants = {key}
        for enc in ENCLITICS:
            if key.endswith(enc) and len(key) > len(enc) + 2:
                variants.add(key[: -len(enc)])
        tokens.setdefault(key, set()).update(variants)
    return tokens


# --------------------------------------------------------------------------
# data loading
# --------------------------------------------------------------------------

def _read_list(path):
    out = set()
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            cell = line.split("\t")[0].strip()
            if not cell or cell.lower() in {"headword", "lemma"}:
                continue
            key = normalise(cell.split(",")[0])
            if key:
                out.add(key)
    return out


def load_core_list():
    path = core_list_path()
    if not path.exists():
        return None
    core = _read_list(path)
    for f in forms_paths():
        core |= _read_list(f)
    for extra in _extra_lists:
        if extra.exists():
            core |= _read_list(extra)
    return core


def add_core_list_arg(parser):
    parser.add_argument(
        "--core-list", action="append", metavar="FILE",
        help="extra vocabulary list merged with the DCC core; repeatable")
    return parser


def load_macron_table():
    if not MACRON_TABLE.exists():
        return None
    table = {}
    with MACRON_TABLE.open(encoding="utf-8") as fh:
        for line in fh:
            parts = line.split()
            if not parts:
                continue
            surface = parts[0]
            table.setdefault(normalise(surface), set()).add(surface.lower())
    return table


# --------------------------------------------------------------------------
# reporting
# --------------------------------------------------------------------------

class Report:
    def __init__(self):
        self.failures = []
        self.warnings = []
        self.notes = []

    def fail(self, check, detail):
        self.failures.append((check, detail))

    def warn(self, check, detail):
        self.warnings.append((check, detail))

    def info(self, detail):
        self.notes.append(detail)

    def render(self):
        out = []
        for check, detail in self.failures:
            out.append(f"FAIL  [{check}] {detail}")
        for check, detail in self.warnings:
            out.append(f"WARN  [{check}] {detail}")
        for detail in self.notes:
            out.append(f"      {detail}")
        return "\n".join(out)


# --------------------------------------------------------------------------
# checks
# --------------------------------------------------------------------------

def check_tier(page, tier, report):
    """Tier governs gloss scope, note register, and chunk size. Enforce the
    parts of that with right answers; the rest belongs to the review pass."""
    spec = TIERS[tier]
    lo, hi = spec["lines"]
    n = len(page.get("lines", []))
    if not lo <= n <= hi:
        report.warn("tier-chunk",
                    f"{n} lines; tier '{tier}' expects {lo}-{hi}. "
                    f"Run plan_chunks.py to size the chunk against this text.")

    notes = page.get("notes", [])
    nlo = spec["notes"][0]
    nhi = note_cap(tier, len(page.get("lines", [])))
    fill = page.get("fill_percent")
    if len(notes) > nhi:
        if fill is None:
            report.fail("tier-notes",
                        f"{len(notes)} notes; tier '{tier}' allows at most {nhi}. "
                        f"The cap may be exceeded only on a page filling under "
                        f"{spec['cap_lift']}%, and no fill has been measured — "
                        f"render with --write-fill first.")
        elif fill >= spec["cap_lift"]:
            report.fail("tier-notes",
                        f"{len(notes)} notes; tier '{tier}' allows at most {nhi}. "
                        f"The page fills {fill}%, at or above the {spec['cap_lift']}% "
                        f"below which the cap may lift. Cut back to {nhi}.")
        elif not page.get("notes_considered"):
            report.fail("tier-notes",
                        f"{len(notes)} notes, over the cap of {nhi}, with no "
                        f"notes_considered. Extra notes must come from the "
                        f"enumeration, never be invented to fill space.")
        else:
            report.warn("tier-notes",
                        f"{len(notes)} notes, over the cap of {nhi}, permitted "
                        f"because the page fills {fill}% (under {spec['cap_lift']}%). "
                        f"Stop at {spec['fill']}%.")
    elif len(notes) < nlo:
        report.warn("tier-notes",
                    f"{len(notes)} note(s); tier '{tier}' expects {nlo}-{nhi}.")

    cap = spec["note_words"]
    for note in notes:
        words = len(re.findall(r"\S+", note.get("text", "")))
        if words > cap:
            report.fail("tier-length",
                        f"note on line {note.get('line')} runs {words} words; "
                        f"tier '{tier}' caps notes at {cap}. Split it or cut it.")

    if tier == "novice":
        for note in notes:
            blob = f"{note.get('text','')} {note.get('construction','')}".lower()
            hits = sorted(t for t in HIGHER_TIER_REGISTER if t in blob)
            if hits:
                report.fail("tier-register",
                            f"note on line {note.get('line')} refers to "
                            f"{', '.join(hits)} — reserved for higher tiers. "
                            "Rewrite it about the Latin on the page, or drop it.")


def check_structure(page, report):
    for field in ("citation", "lines", "vocabulary", "notes"):
        if field not in page:
            report.fail("structure", f"missing required top-level field: {field}")
    lines = page.get("lines", [])
    if not lines:
        report.fail("structure", "page has no lines")
        return False
    numbers = [ln.get("n") for ln in lines]
    # Consecutive and ascending, but not necessarily from 1: in a multi-page
    # reader numbering runs continuously through a chapter, so page 2 may open
    # at line 10. See scripts/number_lines.py.
    if (any(not isinstance(n, int) for n in numbers)
            or numbers != list(range(numbers[0], numbers[0] + len(lines)))):
        report.fail("structure",
                    f"line numbers must be consecutive and ascending, got {numbers}")
    elif numbers[0] < 1:
        report.fail("structure", f"line numbering starts at {numbers[0]}")
    return True


TERMINAL = ".?!"


def flat(t):
    return re.sub(r"\s+", " ", t).strip()


def breaks_mid_sentence(page):
    """True if the chunk stops before its sentence does."""
    lines = page.get("lines", [])
    if not lines:
        return False
    last = flat(lines[-1].get("text", ""))
    return bool(last) and last[-1] not in TERMINAL


def opens_mid_sentence(page):
    """True if the chunk starts inside a sentence that began earlier. Needs
    source_text, since a page alone cannot see what preceded it."""
    src = page.get("source_text")
    lines = page.get("lines", [])
    if not src or not lines:
        return False
    joined = flat(" ".join(l.get("text", "") for l in lines))
    source = flat(src)
    i = source.find(joined)
    if i <= 0:
        return False
    before = source[:i].rstrip()
    return bool(before) and before[-1] not in TERMINAL


def check_continuation(page, report):
    """A sentence split across pages must say so on the page.

    The tempting fix for a chunk that stops mid-sentence is a full stop, which
    hands the student a sentence the author did not write. The right fix is to
    move the break; the acceptable one is to mark the continuation so the
    reader knows a clause is missing and goes looking for it. What is not
    acceptable is a page that looks complete and is not."""
    if breaks_mid_sentence(page):
        report.warn(
            "continuation",
            "the chunk stops mid-sentence. Prefer moving the break to a "
            "sentence boundary; the page will otherwise print a continuation "
            "marker. Never add a full stop to tidy the break.",
        )
    for key, derived in (("continues_to_next", breaks_mid_sentence(page)),
                         ("continues_from_previous", opens_mid_sentence(page))):
        if key in page and page[key] is False and derived:
            report.fail(
                "continuation",
                f"{key} is set false but the text says otherwise. The marker "
                "is what tells the student a clause sits on another page.",
            )


def check_source_fidelity(page, report):
    """If the page carries the passage it was cut from, verify the lines still
    reproduce it exactly.

    Chunking invites silent editing: a chunk that stops mid-sentence is tidied
    with a full stop, a clause is dropped to make the break land cleanly, a
    macron creeps into the running text. Each looks harmless and each hands the
    student a text that is not what the author wrote. Joining the lines and
    demanding a contiguous match catches all of it.

    Optional, because a user may paste in lines directly with no source to
    compare against — but supply it whenever the passage came from somewhere."""
    src = page.get("source_text")
    if not src:
        report.info("No source_text supplied; text fidelity not checked.")
        return

    joined = flat(" ".join(l.get("text", "") for l in page["lines"]))
    source = flat(src)
    if joined in source:
        return

    # locate the first divergence to make the report actionable
    start = 0
    best, best_at = 0, 0
    for i in range(len(source)):
        n = 0
        while (n < len(joined) and i + n < len(source)
               and joined[n] == source[i + n]):
            n += 1
        if n > best:
            best, best_at = n, i
    got = joined[best:best + 40]
    exp = source[best_at + best:best_at + best + 40]
    report.fail(
        "source-fidelity",
        f"the lines do not reproduce source_text. They diverge after "
        f"...{joined[max(0, best-40):best]!r}: page has {got!r}, source has "
        f"{exp!r}. Do not repunctuate or trim the text to make a chunk break "
        f"cleanly; move the break instead.",
    )


def check_forms_present(page, report):
    """Every form claimed to be in the passage must actually be in the passage."""
    passage = {}
    for line in page["lines"]:
        for surface, variants in tokenise(line.get("text", "")).items():
            passage.setdefault(surface, set()).update(variants)

    for entry in page.get("vocabulary", []):
        head = entry.get("headword", "<unnamed>")
        forms = entry.get("forms_in_passage") or []
        if not forms:
            report.fail("forms-present", f"'{head}' lists no forms_in_passage")
            continue
        for form in forms:
            if normalise(form) not in passage:
                report.fail(
                    "forms-present",
                    f"'{head}' claims form '{form}' but it does not occur in the text",
                )
    return passage


def check_core_exclusion(page, core, tier, report):
    """Glossing a core word is allowed anywhere if a reason is given, but how
    remarkable it is depends on the tier.

    At `novice` it is the expected way to spend spare room on the sheet, so a
    justified core gloss passes silently — warning on every one would bury the
    page in noise and teach the reader to skip warnings. At `reader` and
    `scholar` it is unusual enough to be worth surfacing."""
    if core is None:
        report.fail(
            "core-list",
            f"{CORE_LIST} not found — cannot decide what counts as unusual vocabulary. "
            "See references/data-sources.md.",
        )
        return
    for entry in page.get("vocabulary", []):
        head = entry.get("headword", "")
        if normalise(head) in core:
            if entry.get("flag_reason"):
                if tier != "novice":
                    report.warn(
                        "core-exclusion",
                        f"'{head}' is core vocabulary but was glossed; "
                        f"stated reason: {entry['flag_reason']}",
                    )
            else:
                report.fail(
                    "core-exclusion",
                    f"'{head}' is in the core list — students know it. "
                    "Remove it, or give flag_reason explaining the unusual sense.",
                )


def check_coverage(page, passage, core, report):
    """Every word in the passage must be accounted for exactly one way:
    glossed, declared an inflection of a core lemma, or deliberately skipped.

    The checker cannot lemmatise — it has no parser. So a token whose spelling
    happens to match a core lemma is accepted automatically, and every other
    token must be positively accounted for in the draft. That bookkeeping is
    the check: a word escapes glossing only if someone claims it is known.
    """
    if core is None:
        return

    glossed = set()
    for entry in page.get("vocabulary", []):
        for form in entry.get("forms_in_passage") or []:
            glossed.add(normalise(form))

    declared_core = {normalise(f) for f in page.get("core_forms", [])}
    skipped = {normalise(s.get("form", "")) for s in page.get("skipped_non_core", [])}

    accounted = core | declared_core | glossed | skipped
    uncovered = sorted(
        surface for surface, variants in passage.items()
        if not (variants & accounted)
    )
    if uncovered:
        shown = ", ".join(uncovered[:12])
        more = f" (+{len(uncovered) - 12} more)" if len(uncovered) > 12 else ""
        report.fail(
            "coverage",
            f"{len(uncovered)} word(s) unaccounted for — gloss each, or add it to "
            f"core_forms if it inflects a core lemma, or to skipped_non_core with a "
            f"reason: {shown}{more}",
        )

    both = (glossed & declared_core) | (glossed & skipped)
    if both:
        report.fail(
            "coverage",
            f"word(s) both glossed and declared known: {', '.join(sorted(both))}. "
            "Pick one.",
        )

    for skip in page.get("skipped_non_core", []):
        if not skip.get("reason"):
            report.fail(
                "coverage",
                f"skipped word '{skip.get('form')}' has no reason given",
            )


def check_notes(page, report):
    line_map = {}
    for ln in page["lines"]:
        keys = set()
        for surface, variants in tokenise(ln.get("text", "")).items():
            keys |= variants
        line_map[ln["n"]] = keys
    verse = page.get("form") == "verse"
    order = [ln["n"] for ln in page["lines"]]
    seen = []

    for note in page.get("notes", []):
        n = note.get("line")
        if n not in line_map:
            report.fail("note-line", f"note refers to line {n}, which does not exist")
            continue
        seen.append(n)
        anchor = note.get("anchor", "")
        if not anchor:
            report.fail("note-anchor", f"note on line {n} has no anchor")
            continue
        # WORD_RE, not \w+ — the two must tokenise identically or an anchor
        # containing an elided word never matches its own line. \w+ drops the
        # apostrophe, so δι’ became δι while the line kept δι’ and restored it
        # to διά; the anchor was rejected as absent from the line it was quoted
        # from.
        anchor_tokens = [normalise(w) for w in re.findall(WORD_RE, anchor)]
        anchor_tokens = [t for t in anchor_tokens if t]

        # In prose an anchor must sit wholly on the line it cites, and one that
        # spills over is fixed by moving the chunk break. Verse has no such
        # remedy: the line breaks belong to the poet, and a clause running past
        # the line end is not a fault but the single most characteristic thing
        # verse does. So a verse anchor may reach into the following line — but
        # it must still *begin* on the line it cites, or it points nowhere.
        allowed = set(line_map[n])
        if verse:
            i = order.index(n)
            if i + 1 < len(order):
                allowed |= line_map[order[i + 1]]
            if anchor_tokens and anchor_tokens[0] not in line_map[n]:
                report.fail(
                    "note-anchor",
                    f"note on line {n} anchors to '{anchor}', which starts on "
                    f"another line. A verse anchor may run past the line end but "
                    f"must begin on the line it cites.")
                continue
        missing = [t for t in anchor_tokens if t not in allowed]
        if missing:
            where = "that line or the next" if verse else "that line"
            report.fail(
                "note-anchor",
                f"note on line {n} anchors to '{anchor}' but "
                f"{', '.join(missing)} is not on {where}",
            )
        if not note.get("text"):
            report.fail("note-text", f"note on line {n} has no text")

    if seen != sorted(seen):
        report.fail("note-order", "notes must be in ascending line order")



def first_occurrence(entry, lines):
    """Where in the passage this headword first shows up, as (line, position).
    Used for occurrence ordering; unfound entries sort last so the separate
    forms-present check is the one that reports them."""
    best = (10_000, 10_000)
    wanted = {normalise(f) for f in entry.get("forms_in_passage") or []}
    for ln in lines:
        words = re.findall(WORD_RE, ln.get("text", ""))
        for pos, w in enumerate(words):
            key = normalise(w)
            variants = {key}
            for enc in ENCLITICS:
                if key.endswith(enc) and len(key) > len(enc) + 2:
                    variants.add(key[: -len(enc)])
            if variants & wanted:
                return (ln["n"], pos)
    return best


ATTRIBUTIVE = (
    "servius", "donatus", "macrobius", "quintilian", "varro", "gellius",
    "scholiast", "commentator", "commentators", "editor", "editors",
    "scholars", "manuscript", "manuscripts", "codex", "papyr",
    "attested", "the tradition", "transmitted",
    "most editors", "almost all", "generally agreed", "it is thought",
    "conjecture", "emendation", "apparatus", "variant reading",
)


def check_claims(page, tier, report):
    """Scholar notes asserting something about the scholarly record must name a
    source or be flagged for checking.

    Nothing in this skill can tell whether such a claim is true. Every other
    check compares the page against the text or against itself; this one cannot,
    so rather than verifying the claim it insists the claim be attributable. A
    note saying editors reject a passage should say which editor, or admit it
    has not been looked up.

    The failure this targets is specific and was found in this skill's own
    sample page: a claim right in direction, vague in its specifics, and phrased
    with more confidence than the evidence carried."""
    if tier != "scholar":
        return
    for note in page.get("notes", []):
        blob = f"{note.get('text','')} {note.get('construction','')}".lower()
        hits = sorted({t for t in ATTRIBUTIVE if t in blob})
        if not hits:
            continue
        if note.get("source"):
            continue
        if note.get("confidence") == "check-claim":
            # Honest during drafting, but not publishable. A classicist reading
            # a scholar page will want to check the claim, and cannot check an
            # admission that it was never looked up.
            report.warn(
                "unsourced-claim",
                f"note on line {note.get('line')} is flagged check-claim but "
                f"names no source. That is fine while drafting and not fine on "
                f"a finished scholar page — cite it or drop the claim.")
            continue
        report.fail(
            "unsourced-claim",
            f"note on line {note.get('line')} asserts something about the record "
            f"({', '.join(hits[:3])}) with no source and no check-claim flag. "
            f"Add a 'source', or flag it — nothing here can verify it.")


def check_note_repeats(page, report):
    """Warn when one page explains the same construction twice.

    review_reader.py counts constructions across pages and cannot see a repeat
    inside one. On a single page a repeat is almost always waste — the Aeneid
    reader page explained the syncopated genitive at superum in line 4 and again
    at deum in line 9, spending two of eight notes on one point."""
    from collections import Counter
    counts = Counter(n.get("construction") for n in page.get("notes", [])
                     if n.get("construction"))
    for name, k in counts.items():
        if k > 1:
            where = [n.get("line") for n in page["notes"]
                     if n.get("construction") == name]
            report.warn(
                "note-repeat",
                f"'{name}' is explained {k} times on this page (lines "
                f"{', '.join(map(str, where))}). One of them is probably a note "
                f"that could teach something else.")


def check_note_selection(page, tier, report):
    """Check that the notes were selected rather than merely accumulated.

    Drafting linearly and stopping at the cap gives the first N opportunities,
    not the best N. On this skill's own Aeneid novice page that put three
    severity-2 items on the sheet while five severity-1 items — including the
    interlocking word order of line 4, the hardest thing on the page — went
    unmentioned.

    `notes_considered` records what was weighed and passed over. It is optional,
    but when a page sits exactly at its tier's note cap the selection mattered,
    and its absence means nothing was weighed."""
    if tier not in TIERS:
        return
    cap = TIERS[tier]["notes"][1]
    notes = page.get("notes", [])
    considered = page.get("notes_considered")

    if len(notes) >= cap and not considered:
        report.warn(
            "note-selection",
            f"{len(notes)} notes, at the cap for tier '{tier}', with no "
            f"notes_considered. Enumerate every opportunity on the page and pick "
            f"the most deserving, rather than taking them in order until the cap "
            f"runs out.")
        return
    if not considered:
        return

    # A candidate marked covered_by was addressed inside another note rather
    # than dropped — the two interlocked pairs of Aeneid 1.4 are one note, and
    # tenuēre is explained inside the note on the delayed subject. Counting
    # those as passed over reports a chunk as too long when nothing was lost.
    passed = sum(1 for c in considered
                 if c.get("severity") == 1 and not c.get("covered_by"))
    if passed:
        report.warn(
            "chunk-too-long",
            f"{passed} candidate note(s) rated severity 1 were passed over for "
            f"lack of room. The chunk carries more critical difficulty than "
            f"{cap} notes can cover — a shorter one would be better served.")


def check_note_spread(page, report):
    """Warn when a stretch of the page carries no note at all.

    Drafting front to back and stopping at the tier's cap leaves the last lines
    bare. That is how this skill's own Aeneid novice page came to explain the
    -que of line 1 and say nothing of the ablative absolute in line 8, which is
    the hardest thing on it. The cap is a budget, not a queue."""
    lines = [l["n"] for l in page.get("lines", [])]
    noted = {n.get("line") for n in page.get("notes", [])}
    if not lines or not noted:
        return
    tail = lines[max(1, len(lines) * 2 // 3):]
    if tail and not (noted & set(tail)):
        report.warn(
            "note-spread",
            f"no note falls in the last third of the page (lines "
            f"{tail[0]}-{tail[-1]}). Spend the note budget where the difficulty "
            f"is, not where the drafting started.")


def check_vocab_order(page, report):
    """Two orderings are legitimate and they serve different readers.

    Alphabetical is what printed readers use: the student who has stalled on a
    word looks it up. Occurrence order matches the direction of reading, so the
    student working line by line meets each gloss as they need it, and never
    scans. Whichever is declared, the list must actually follow it — a list
    that is nearly ordered is worse than either, because it invites scanning
    and then defeats it."""
    vocab = page.get("vocabulary", [])
    scheme = page.get("vocab_order", "alphabetical")
    if scheme not in ("alphabetical", "occurrence"):
        report.fail("vocab-order",
                    f"vocab_order is {scheme!r}; expected 'alphabetical' or "
                    "'occurrence'.")
        return

    if scheme == "alphabetical":
        keys = [sort_key(e.get("headword", "")) for e in vocab]
        label = "alphabetised"
    else:
        keys = [first_occurrence(e, page["lines"]) for e in vocab]
        label = "in order of first appearance"

    if keys != sorted(keys):
        bad = [vocab[i].get("headword", "?") for i in range(1, len(keys))
               if keys[i] < keys[i - 1]]
        report.fail(
            "vocab-order",
            f"vocabulary is not {label} — students scan this list, so order "
            f"matters. First out of place: {', '.join(bad[:5])}",
        )

    heads = [sort_key(e.get("headword", "")) for e in vocab]
    dupes = {h for h in heads if heads.count(h) > 1}
    if dupes:
        report.fail("duplicates", f"repeated headwords: {', '.join(sorted(dupes))}")


def load_canonical_names(language="latin"):
    """Canonical construction names, for validating a note's `canonical` field."""
    path = (pathlib.Path(__file__).resolve().parent.parent
            / "assets" / language / "constructions.tsv")
    if not path.exists():
        return set()
    names = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        name = line.split("\t")[0].strip()
        if name and name != "name":
            names.add(name)
    return names


def check_canonical(page, report):
    """`construction` names what a note teaches; `canonical` names the standing
    grammatical term it instantiates.

    They are separate because they answer to different readers. `construction`
    is compared string-for-string across pages to catch a note that re-teaches
    something, so it has to be specific: 'indirect statement after a participle'
    and 'indirect statement with three accusatives in agreement' are not the
    same lesson and must not collide. The grammar appendix wants the opposite —
    one entry, 'indirect statement', with its standing definition and every page
    that shows it. Before `canonical` existed, one field served both and the
    appendix could only be built by coarsening the labels the ledger depends on.

    `canonical` is optional: plenty of notes teach something real that has no
    standing definition, and a descriptive label is a perfectly good thing for a
    note to carry. But a `canonical` that is not in the table is always a
    mistake — it silently drops out of the appendix."""
    known = load_canonical_names(page.get("language", "latin"))
    if not known:
        return
    for note in page.get("notes", []):
        name = note.get("canonical")
        if name is None:
            continue
        if name not in known:
            near = difflib.get_close_matches(name, known, n=1, cutoff=0.6)
            hint = f" Did you mean '{near[0]}'?" if near else ""
            report.fail(
                "canonical",
                f"note on line {note.get('line','?')} gives canonical "
                f"'{name}', which has no standing definition in "
                f"constructions.tsv, so it would vanish from the grammar "
                f"appendix.{hint}",
            )


def check_confidence(page, report):
    flagged = 0
    for group, key in (("vocabulary", "headword"), ("notes", "anchor")):
        for entry in page.get(group, []):
            label = entry.get(key, "<unnamed>")
            conf = entry.get("confidence")
            if conf not in VALID_CONFIDENCE:
                report.fail(
                    "confidence",
                    f"{group} '{label}' has confidence '{conf}'; "
                    f"expected one of {sorted(VALID_CONFIDENCE)}",
                )
                continue
            if conf != "high":
                flagged += 1
                if not entry.get("flag_reason"):
                    report.fail(
                        "confidence",
                        f"{group} '{label}' is flagged '{conf}' but gives no flag_reason",
                    )
    total = len(page.get("vocabulary", [])) + len(page.get("notes", []))
    if total and flagged == 0:
        report.warn(
            "confidence",
            "nothing flagged on this page. Possible, but uniform confidence across "
            "a whole page is worth a second look before it reaches a teacher.",
        )
    report.info(f"{flagged} of {total} entries flagged for review.")


def check_macrons(page, table, report):
    if table is None:
        report.info("Macron table absent; vowel-length checking skipped.")
        return
    for entry in page.get("vocabulary", []):
        head = entry.get("headword", "")
        key = normalise(head)
        known = table.get(key)
        if not known:
            continue
        if strip_macrons(head).lower() == head.lower() and any(
            strip_macrons(k) != k for k in known
        ):
            report.warn(
                "macron",
                f"'{head}' has no macrons but the macron table has long vowels for it",
            )
        elif head.lower() not in known:
            report.warn(
                "macron",
                f"'{head}' disagrees with the macron table ({', '.join(sorted(known))})",
            )


# --------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("page", type=Path, help="path to the page JSON")
    parser.add_argument("--language", choices=LANGUAGES, default=None,
                        help="overrides the language recorded in the page JSON")
    parser.add_argument("--tier", choices=sorted(TIERS), default=None,
                        help="override the tier recorded in the page JSON")
    add_profile_arg(parser)
    add_core_list_arg(parser)
    add_period_arg(parser)
    args = parser.parse_args()

    try:
        page = json.loads(args.page.read_text(encoding="utf-8"))
    except FileNotFoundError:
        print(f"FAIL  [input] no such file: {args.page}")
        return 1
    except json.JSONDecodeError as exc:
        print(f"FAIL  [input] {args.page} is not valid JSON: {exc}")
        return 1

    # Set the profile BEFORE loading the core list: both the list and the text
    # must be folded the same way or nothing matches.
    set_language(args.language or page.get("language") or DEFAULT_LANGUAGE)
    report = Report()
    apply_period(args.period or page.get("period"),
                 args.orthography or page.get("orthography"),
                 args.core_list or page.get("core_lists"),
                 report,
                 tier=args.tier or page.get("tier"),
                 assumes=args.assumes or page.get("assumes"))
    core = load_core_list()
    macrons = load_macron_table()

    if not check_structure(page, report):
        print(report.render())
        return 1

    tier = args.tier or page.get("tier")
    tier = TIER_ALIASES.get(tier, tier)
    if tier not in TIERS:
        report.fail("tier",
                    f"page has no valid tier (got {tier!r}). Set \"tier\" in the "
                    f"JSON to one of {sorted(TIERS)}; see references/tiers.md.")
    else:
        check_tier(page, tier, report)

    check_source_fidelity(page, report)
    check_continuation(page, report)
    passage = check_forms_present(page, report)
    check_core_exclusion(page, core, tier if tier in TIERS else None, report)
    check_coverage(page, passage, core, report)
    check_notes(page, report)
    check_note_spread(page, report)
    check_note_repeats(page, report)
    check_note_selection(page, tier if tier in TIERS else None, report)
    check_claims(page, tier if tier in TIERS else None, report)
    check_vocab_order(page, report)
    check_confidence(page, report)
    check_canonical(page, report)
    check_macrons(page, macrons, report)

    if get_profile() != "classical":
        report.info(f"Orthography profile: {get_profile()} (matching only).")
    rendered = report.render()
    if rendered:
        print(rendered)

    print()
    if report.failures:
        print(f"{len(report.failures)} failure(s), {len(report.warnings)} warning(s).")
        print("Fix the failures and rerun.")
        return 1

    print(f"Mechanical checks passed ({len(report.warnings)} warning(s)).")
    print(
        "Not checked: whether each gloss carries the right sense here, whether the\n"
        "morphology is right, whether the notes are true. Do the fresh-eyes pass next."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
