#!/usr/bin/env python3
"""Assemble several verified pages into one multi-page handout.

Usage:
    python scripts/build_reader.py work/p1.json work/p2.json work/p3.json \\
        --out output/reader.pdf --student

Single pages are checked by verify_page.py. This script checks the things that
only exist *between* pages, which is where a sequence of individually correct
pages can still go wrong:

  contiguity   the pages' lines, concatenated, must reproduce source_text with
               no gap and no overlap. A dropped verse between two pages is
               invisible on either page — both look complete — and this is the
               only place it can be caught.
  sequence     page numbers run 1..n
  tier         every page is the same tier; a reader that changes register
               partway is not one handout
  carry-over   if a page ends mid-sentence the next must open mid-sentence,
               and vice versa. A marker on one side without its partner sends
               the student looking for a clause that isn't there.

It then renders each page and merges them.
"""

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_page import (  # noqa: E402
    breaks_mid_sentence, opens_mid_sentence, normalise, tokenise,
    edition_verse_lines, matches_verse_span,
)

HERE = Path(__file__).resolve().parent

# What share of a sheet a finished page should reach, by tier. novice targets
# two thirds rather than three quarters because a novice annotates and the
# margin is used.
TIER_FILL = {"novice": 67, "reader": 75, "scholar": 75}


def flat(t):
    return re.sub(r"\s+", " ", t).strip()


def page_text(page):
    return flat(" ".join(l.get("text", "") for l in page.get("lines", [])))


def check_sequence(pages, report):
    nums = [p.get("page") for p in pages]
    if nums != list(range(1, len(pages) + 1)):
        report.append(f"FAIL  [sequence] page numbers are {nums}; "
                      f"expected 1..{len(pages)}")

    tiers = {p.get("tier") for p in pages}
    if len(tiers) > 1:
        report.append(f"FAIL  [tier] pages mix tiers {sorted(tiers)}; a handout "
                      "should hold one register throughout")


def check_contiguity(pages, report):
    """Each chapter's pages must reproduce that chapter's source_text.

    Checking the whole reader against page 1's source was wrong as soon as a
    reader spanned two chapters: chapter 2's pages carry chapter 2's text, so
    every page after the boundary looked like a gap. Group by chapter and check
    each group against its own source."""
    groups = []
    for p in pages:
        ch = p.get("chapter")
        if groups and groups[-1][0] == ch:
            groups[-1][1].append(p)
        else:
            groups.append((ch, [p]))
    for ch, group in groups:
        _check_one_span(group, ch, report)


def _check_one_span(pages, chapter, report):
    label = f"chapter {chapter}" if chapter is not None else "the reader"
    src = pages[0].get("source_text")
    key = "quoted_verse_source_lines"
    if any(key in page for page in pages) and any(
        key not in page or page[key] != pages[0].get(key)
        or page.get("source_text") != src for page in pages
    ):
        report.append(f"FAIL  [quoted-verse] {label} must use the same literal "
                      "source and quoted verse rows on every page.")
        return
    if not src:
        report.append(f"      No source_text on the first page of {label}; "
                      "contiguity not checked.")
        return
    if all(p.get("form") == "verse" for p in pages):
        edition = edition_verse_lines(src)
        draft = [flat(line.get("text", ""))
                 for p in pages for line in p.get("lines", [])]
        if len(edition) > 1:
            if not matches_verse_span(edition, draft):
                report.append(
                    f"FAIL  [contiguity] {label} does not reproduce a consecutive "
                    "span of complete edition verses. Check for a rewrapped, "
                    "missing, or repeated line across pages."
                )
            return
        if len(draft) > 1:
            report.append(
                f"WARN  [verse-contiguity] {label} has no edition line breaks in "
                "source_text; only the word stream can be checked."
            )
    source = flat(src)
    joined = flat(" ".join(page_text(p) for p in pages))
    if joined in source:
        return

    # find which junction broke, so the report names a page rather than an offset
    running = ""
    for i, p in enumerate(pages):
        nxt = flat(f"{running} {page_text(p)}") if running else page_text(p)
        if nxt not in source:
            where = f"page {p.get('page', i + 1)}"
            report.append(
                f"FAIL  [contiguity] {where} does not continue the previous page "
                "without a gap or overlap. Concatenated, the pages must "
                "reproduce source_text exactly — a verse dropped between two "
                "pages looks correct on both.")
            return
        running = nxt
    report.append("FAIL  [contiguity] pages do not reproduce source_text.")


def check_numbering(pages, report):
    """Keep consecutive lines; only handout-numbered prose opens at 1."""
    prev_last, prev_chapter, prev_origin = None, object(), None
    prev_edition_prose = False
    for p in pages:
        lines = p.get("lines", [])
        if not lines:
            continue
        first, last = lines[0]["n"], lines[-1]["n"]
        chapter = p.get("chapter")
        verse = p.get("form") == "verse"
        # Verse already uses published numbering. An explicit option lets
        # a documentary prose excerpt cite real lines without renumbering it.
        origin = "edition" if verse else p.get("line_number_origin", "handout")
        edition_prose = not verse and origin == "edition"
        if chapter != prev_chapter:
            if origin != "edition" and first != 1:
                report.append(
                    f"FAIL  [numbering] page {p.get('page')} starts a new chapter "
                    f"but opens at line {first}; a prose chapter restarts at 1.")
        else:
            if origin != prev_origin and (edition_prose or prev_edition_prose):
                report.append(
                    f"FAIL  [numbering] page {p.get('page')} changes the line-number "
                    "origin within one chapter; use the same scheme throughout.")
            if prev_last is not None and first != prev_last + 1:
                advice = ("Compare the verse numbers and breaks with the edition."
                          if verse else
                          "Compare line numbers and breaks with the edition." if edition_prose
                          else "Run scripts/number_lines.py.")
                report.append(
                    f"FAIL  [numbering] page {p.get('page')} opens at line {first}; "
                    f"the previous page ended at {prev_last}. Numbering runs "
                    f"continuously through a chapter. {advice}")
        prev_last, prev_chapter, prev_origin = last, chapter, origin
        prev_edition_prose = edition_prose


def check_carryover(pages, report):
    for a, b in zip(pages, pages[1:]):
        out = breaks_mid_sentence(a)
        into = opens_mid_sentence(b)
        if out and not into:
            report.append(
                f"FAIL  [carry-over] page {a.get('page')} ends mid-sentence but "
                f"page {b.get('page')} does not open mid-sentence.")
        if into and not out:
            report.append(
                f"FAIL  [carry-over] page {b.get('page')} opens mid-sentence but "
                f"page {a.get('page')} does not end mid-sentence.")


def report_repeats(pages, report):
    """Words glossed on more than one page. Not an error — at novice, a student
    who has to flip back to page 1 has been interrupted, which is the thing the
    format exists to prevent — but worth seeing, since a word glossed on every
    page may belong in a front-matter core list instead."""
    seen = {}
    for p in pages:
        for e in p.get("vocabulary", []):
            seen.setdefault(e.get("headword"), []).append(p.get("page"))
    repeats = {h: ps for h, ps in seen.items() if len(ps) > 1}
    if repeats:
        listed = "; ".join(f"{h} (pp. {', '.join(map(str, ps))})"
                           for h, ps in sorted(repeats.items()))
        report.append(f"      Glossed more than once: {listed}")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pages", nargs="+", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--student", action="store_true")
    ap.add_argument("--review", action="store_true")
    ap.add_argument("--a4", action="store_true")
    # Optional matter. All three are separate documents produced by other
    # passes, and all three are opt-in: a short handout wants none of them.
    ap.add_argument("--front-matter", type=Path,
                    help="vocabulary-to-learn-first list, placed before page 1")
    ap.add_argument("--glossary", type=Path,
                    help="full glossary, placed after the last page")
    ap.add_argument("--appendix", type=Path,
                    help="grammar appendix, placed last")
    args = ap.parse_args()

    if not (args.student or args.review):
        raise SystemExit("Choose --student or --review.")

    pages = [json.loads(p.read_text(encoding="utf-8")) for p in args.pages]
    report = []
    check_sequence(pages, report)
    check_contiguity(pages, report)
    check_numbering(pages, report)
    check_carryover(pages, report)
    report_repeats(pages, report)

    # per-page checks, delegated
    failed = False
    for path in args.pages:
        r = subprocess.run([sys.executable, str(HERE / "verify_page.py"), str(path)],
                           capture_output=True, text=True)
        if r.returncode != 0:
            failed = True
            report.append(f"FAIL  [{path.name}] page did not verify:")
            for line in r.stdout.splitlines():
                if line.startswith("FAIL"):
                    report.append(f"          {line}")

    for line in report:
        print(line)
    if any(l.startswith("FAIL") for l in report) or failed:
        print("\nFix the failures before assembling.")
        return 1

    # render each page, then merge, with any optional matter around it
    from pypdf import PdfWriter
    writer = PdfWriter()
    mode = "--student" if args.student else "--review"

    fills = []
    edition_openers = {
        f"p{i+1}" for i, page in enumerate(pages)
        if page.get("line_number_origin") == "edition"
        and (i == 0 or page.get("chapter") != pages[i-1].get("chapter"))
    }
    sequence = []
    if args.front_matter:
        sequence.append(("front matter", args.front_matter))
    sequence += [(f"p{i}", p) for i, p in enumerate(args.pages, 1)]
    if args.glossary:
        sequence.append(("glossary", args.glossary))
    if args.appendix:
        sequence.append(("appendix", args.appendix))

    with tempfile.TemporaryDirectory() as td:
        for n, (label, path) in enumerate(sequence, 1):
            tmp = Path(td) / f"{n:03d}.pdf"
            cmd = [sys.executable, str(HERE / "render_pdf.py"), str(path),
                   "--out", str(tmp), mode]
            if label in edition_openers:
                cmd.append("--chapter-opener")
            if label.startswith("p"):
                reading_index = int(label[1:])
                if reading_index > 1:
                    cmd.append("--has-previous-reading-page")
                if reading_index < len(args.pages):
                    cmd.append("--has-next-reading-page")
            if args.student:
                cmd.append("--autofit")
            if args.a4:
                cmd.append("--a4")
            r = subprocess.run(cmd, capture_output=True, text=True)
            if r.returncode != 0:
                print(r.stdout)
                print(f"FAIL  {label} did not render.")
                return 1
            for line in r.stdout.splitlines():
                if line.startswith(("Type:", "Fill:")):
                    print(f"  {label:<13} {line}")
                if line.startswith("Fill:") and label.startswith("p"):
                    m = re.search(r"\((\d+)% of one page\)", line)
                    if m:
                        fills.append((label, int(m.group(1))))
            writer.append(str(tmp))

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("wb") as fh:
        writer.write(fh)
    # Flag under-filled pages, but only where the tier would spend the room on
    # more text. Chunk size comes from the difficulty of the whole passage, so
    # every page is handed the same figure, while apparatus density varies
    # severalfold with content: six pages of the Gesta Francorum ran from 26
    # glosses on the ecclesiastical prologue down to 7 on plain narrative, and
    # the thin page finished at half the height of the full one.
    #
    # The test is against a floor, not against the average of the reader. An
    # average-based test was tried and fails precisely when it is most needed —
    # several thin pages drag the average down with them, so on the Gesta,
    # page 3 at 53% sat only 13 points under a mean of 66 and escaped notice.
    #
    # Bridge is exempt. There the slack policy spends spare room on vocabulary,
    # and when the borderline words run out white space is the correct outcome
    # rather than a fault. See references/tiers.md.
    tier = pages[0].get("tier") if pages else None
    if fills and tier in TIER_FILL:
        target = TIER_FILL[tier]
        thin = [(lab, f) for lab, f in fills if f < target]
        if thin:
            print()
            for lab, f in thin:
                print(f"THIN  {lab} fills {f}% of its sheet.")
            print(f"Tier '{tier}' targets {target}%. Work down its fill order in")
            print("references/tiers.md; a page that reaches the end of the order")
            print("with room left is correctly short.")
            print("If a page is short because its severity-1 notes would not")
            print("otherwise fit, the shortening was right and this is only its")
            print("cost: chunk-too-long outranks thin.")

    # Gloss density per page, and never averaged over the passage. Density falls
    # through a reader by design — the opening pages carry the introductions and
    # later ones coast on the cap — so a passage figure describes no actual
    # page. Measured on a three-page Gesta reader: 1.57, 0.73, 0.81, average
    # 1.02. The average is wrong about every page in the reader.
    dens = [(p.get("page"), len(p.get("vocabulary", [])), len(p.get("lines", [])))
            for p in pages if p.get("lines")]
    if len(dens) > 1:
        print("\nGlosses per line, by page (a falling curve is expected):")
        print("  " + "  ".join(f"p{n}: {g / l:.2f}" for n, g, l in dens))

    extra = sum(1 for f in (args.front_matter, args.glossary, args.appendix) if f)
    note = f" + {extra} of optional matter" if extra else ""
    print(f"\nWrote {args.out} ({len(args.pages)} reader pages{note})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
