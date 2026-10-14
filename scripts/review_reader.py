#!/usr/bin/env python3
"""Cross-page quality review of an assembled reader.

Usage:
    python scripts/review_reader.py work/p*.json
    python scripts/review_reader.py work/p*.json --emit-index work/grammar-index.json
    python scripts/review_reader.py work/p*.json --covered-before 12

Pages are drafted independently, which keeps them verifiable on their own and
blind to each other. Three faults follow from that blindness, and none of them
is visible on any single page.

LEDGER — the same construction explained over and over. At novice a page gets
three to five notes, so a note spent re-explaining the ablative absolute for the
fourth time is a note not spent on the thing actually blocking the reader. Unlike
a repeated gloss this is not merely wasteful: it tells a student who did learn it
the first time that the reader is not tracking what they know.

CONSISTENCY — the same word glossed two different ways in one reader, or given
different principal parts. A student who notices has to decide which page to
trust, and there is no way for them to settle it.

NAMING — the same construction called "purpose clause" here and "clause of
purpose" there. Beyond looking careless, it defeats the ledger, which counts by
name and cannot see that two labels are one construction.

This reports; it does not rewrite. A repeated note cannot simply be deleted —
that would drop the page below its tier's note floor — so the fix is to write a
different note, which needs judgment.
"""

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from orthography import fold, set_profile, add_profile_arg  # noqa: E402

STOP = {"a", "an", "the", "of", "with", "in", "and", "for", "to", "as"}

ASSETS = Path(__file__).resolve().parent.parent / "assets"


def constructions_path(language="latin"):
    return ASSETS / language / "constructions.tsv"


def load_constructions(language="latin"):
    """Canonical construction names with standing definitions.

    Definitions live in a shipped file rather than being written per reader
    because they are corpus-independent: what an ablative absolute is does not
    change with the passage. Glosses are the opposite, which is why they are
    drafted and these are not."""
    path = constructions_path(language)
    if not path.exists():
        return {}
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines()[1:]:
        if not line.strip():
            continue
        parts = line.split("\t")
        if len(parts) >= 2:
            out[parts[0].strip()] = parts[1].strip()
    return out


def label_key(name):
    """Content words, crudely stemmed by truncation, as a set.

    Truncation to six characters is enough to fold possession/possessive and
    comparison/comparative, which is the pair that matters, without merging
    active/passive or future/perfect."""
    words = [w[:6] for w in re.findall(r"[a-z]+", (name or "").lower())
             if w not in STOP]
    return frozenset(words)


def similar(a, b):
    """Overlap of content words only.

    Raw string similarity was tried and rejected: grammatical labels share long
    words — 'participle', 'clause', 'genitive' — so 'future active participle'
    and 'perfect passive participle' scored 0.74 as strings and were reported as
    possibly the same construction. They are opposites. Set overlap scores them
    0.2 and flags 'purpose clause' against 'clause of purpose' at 1.0, which is
    the case worth catching."""
    ka, kb = label_key(a), label_key(b)
    if not ka or not kb:
        return 0.0
    return len(ka & kb) / len(ka | kb)


def canonical_pages(pages, known):
    """Page numbers per canonical construction name, for the grammar appendix.

    Separate from the ledger on purpose. The ledger keys on `construction`,
    which is deliberately specific so that two different lessons never look
    like a repeat. The appendix keys on `canonical`, which is deliberately
    general so that one entry can carry a standing definition and every page
    that shows it. A note that gives no `canonical` still contributes if its
    `construction` happens to be a canonical name already."""
    where = defaultdict(list)
    for p in pages:
        for n in p.get("notes", []):
            name = n.get("canonical")
            if name is None and n.get("construction") in known:
                name = n["construction"]
            if name in known:
                where[name].append(p.get("page"))
    return where


def check_ledger(pages, cap, decay, out):
    where = defaultdict(list)
    for p in pages:
        for n in p.get("notes", []):
            c = n.get("construction")
            if c:
                where[c].append(p.get("page"))

    over = []
    for c, ps in sorted(where.items()):
        if len(ps) <= cap:
            continue
        # A repeat after a long gap is reinforcement, not waste — the same
        # spacing argument as the vocabulary policy.
        kept, last = 0, None
        wasted = []
        for pg in ps:
            if last is None or (pg - last) > decay or kept < cap:
                kept += 1
            else:
                wasted.append(pg)
            last = pg
        if wasted:
            over.append((c, ps, wasted))

    if over:
        out.append(f"CONSTRUCTIONS EXPLAINED MORE THAN {cap}x "
                   f"(within {decay} pages)")
        for c, ps, wasted in over:
            out.append(f"  {c}")
            out.append(f"      explained on pp. {', '.join(map(str, ps))}"
                       f"  — redundant on {', '.join(map(str, wasted))}")
        out.append("  Replace the redundant notes; do not just delete them, or the")
        out.append("  page drops below its tier's note floor.")
        out.append("")
    return where


def check_known(where, known, out, mapped=frozenset()):
    """Every construction named in a note should match the canonical list.

    An unrecognised name is one of two things and the user has to decide which:
    a typo or variant wording, which fragments the ledger; or a descriptive
    label like 'word order' or 'repetition', which is a perfectly good thing for
    a note to say but has no standing definition and does not belong in a
    grammar index."""
    if not known:
        out.append("No assets/constructions.tsv; names not checked.")
        out.append("")
        return
    unknown = sorted(c for c in where if c not in known and c not in mapped)
    if unknown:
        out.append("CONSTRUCTION NAMES WITH NO STANDING DEFINITION AND NO canonical")
        for c in unknown:
            near = [k for k in known if similar(c, k) >= 0.6]
            hint = f"  — did you mean '{near[0]}'?" if near else ""
            out.append(f"  '{c}' (pp. {', '.join(map(str, where[c]))}){hint}")
        out.append("  Give the note a `canonical` field naming the standing term it")
        out.append("  instantiates, add the name to constructions.tsv, or leave it as a")
        out.append("  descriptive label and accept that it will not be in the index.")
        out.append("")


def check_naming(where, out):
    names = sorted(where)
    seen = set()
    clusters = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if (a, b) in seen:
                continue
            if similar(a, b) >= 0.72:
                clusters.append((a, b, where[a], where[b]))
                seen.add((a, b))
    if clusters:
        out.append("CONSTRUCTION LABELS THAT MAY BE THE SAME THING")
        for a, b, pa, pb in clusters:
            out.append(f"  '{a}' (pp. {', '.join(map(str, pa))})")
            out.append(f"  '{b}' (pp. {', '.join(map(str, pb))})")
            out.append("      Settle on one label — the ledger counts by name.")
        out.append("")


def check_consistency(pages, out):
    seen = defaultdict(list)
    for p in pages:
        for e in p.get("vocabulary", []):
            k = fold(e.get("headword", ""))
            if k:
                seen[k].append((p.get("page"), e))

    problems = []
    for k, occurrences in sorted(seen.items()):
        if len(occurrences) < 2:
            continue
        for field, label, hard in (("principal_parts", "principal parts", True),
                                   ("pos", "part of speech", True),
                                   ("gloss", "gloss", False)):
            vals = {}
            for pg, e in occurrences:
                v = (e.get(field) or "").strip()
                if v:
                    vals.setdefault(v, []).append(pg)
            if len(vals) < 2:
                continue
            # One gloss containing another is an elaboration, not a conflict:
            # "flesh" and "flesh; carō here is the predicate" agree.
            texts = list(vals)
            if not hard and all(
                    any(a != b and a in b for b in texts) or
                    all(b in a for b in texts)
                    for a in [max(texts, key=len)]):
                continue
            problems.append((occurrences[0][1].get("headword"),
                             "FAIL" if hard else "check", label, vals))

    if problems:
        out.append("GLOSS CONSISTENCY")
        for head, tag, label, vals in problems:
            out.append(f"  [{tag}] {head}: {label} differs between pages")
            for v, ps in vals.items():
                out.append(f"          pp. {', '.join(map(str, ps))}: {v}")
        out.append("  Differing principal parts or part of speech is an error.")
        out.append("  A differing gloss may be deliberate where the sense really")
        out.append("  changes; otherwise settle on one wording.")
        out.append("")
    return seen


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pages", nargs="+", type=Path)
    ap.add_argument("--cap", type=int, default=2,
                    help="times a construction may be explained (default 2)")
    ap.add_argument("--decay", type=int, default=25,
                    help="pages after which re-explaining is reinforcement")
    ap.add_argument("--emit-index", type=Path,
                    help="write a back-matter grammar index")
    ap.add_argument("--covered-before", type=int, metavar="N",
                    help="list constructions already explained before page N, "
                         "for consulting while drafting that page")
    add_profile_arg(ap)
    args = ap.parse_args()

    set_profile(args.orthography or "classical")
    pages = [json.loads(p.read_text(encoding="utf-8")) for p in args.pages]
    pages.sort(key=lambda d: d.get("page", 0))

    if args.covered_before is not None:
        covered = defaultdict(list)
        for p in pages:
            if p.get("page", 0) >= args.covered_before:
                continue
            for n in p.get("notes", []):
                if n.get("construction"):
                    covered[n["construction"]].append(p.get("page"))
        print(f"Explained before page {args.covered_before} "
              f"— do not spend notes re-explaining these:\n")
        for c, ps in sorted(covered.items()):
            print(f"  {c:<44} p. {', '.join(map(str, ps))}")
        if not covered:
            print("  (nothing yet)")
        return 0

    known = load_constructions(pages[0].get("language", "latin") if pages else "latin")
    out = []
    where = check_ledger(pages, args.cap, args.decay, out)
    canon = canonical_pages(pages, known)
    mapped = {n.get('construction') for p in pages for n in p.get('notes', [])
              if n.get('canonical') in known}
    check_known(where, known, out, mapped)
    check_naming(where, out)
    vocab = check_consistency(pages, out)

    print(f"{len(pages)} pages, {len(where)} distinct constructions, "
          f"{len(vocab)} distinct headwords\n")
    if out:
        print("\n".join(out))
    else:
        print("No cross-page problems found.")

    if not args.emit_index and len(pages) >= 8:
        defined = len(canonical_pages(pages, known))
        print(f"\n{len(pages)} pages and {defined} constructions with standing "
              f"definitions.\nA grammar appendix would be one or two sheets — "
              f"see --emit-index.")

    if args.emit_index:
        # Only constructions with a standing definition go in. An index that
        # lists a name and a page number explains nothing: it sends a student
        # who has forgotten a construction back to a page they have already
        # read and did not understand. The definition is the whole point.
        entries = [{"headword": c, "gloss": known[c], "pages": sorted(set(ps))}
                   for c, ps in sorted(canon.items())]
        skipped = sorted(c for c in where if c not in known and c not in mapped)
        idx = {"kind": "vocabulary-list", "page": len(pages) + 2,
               "title": "Grammar appendix", "show_pages": True,
               "note": ("What each construction is, and the pages where this "
                        "reader explains it in context."),
               "entries": entries}
        args.emit_index.write_text(json.dumps(idx, ensure_ascii=False, indent=2),
                                   encoding="utf-8")
        print(f"\nWrote {args.emit_index} ({len(entries)} constructions)")
        if skipped:
            print(f"  omitted, no standing definition: {', '.join(skipped)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
