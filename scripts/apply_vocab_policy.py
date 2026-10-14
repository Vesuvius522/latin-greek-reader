#!/usr/bin/env python3
"""Apply the tapering vocabulary policy across an assembled reader.

Usage:
    python scripts/apply_vocab_policy.py work/p*.json --out-dir work/final
    python scripts/apply_vocab_policy.py work/p*.json --out-dir work/final \\
        --cap 3 --decay 30 --front-threshold 12

Drafting produces pages that gloss every unfamiliar word on them, which is
correct for a page read in isolation and wasteful across a long reader: a word
met on ninety pages does not need ninety glosses. This pass decides, for the
reader as a whole, which of those glosses to keep.

The policy has three parts, and each exists for a different reason.

CAP — a word is glossed the first `cap` times it appears, then dropped. Three
encounters in real sentences teach a word better than a list does, and after
three the student is expected to have it. This is the whole mechanism, and it
is deliberately not a memorisation list: nothing is demanded before page 1.

DECAY — but three glosses on pages 3, 4 and 5 teach a word; three on pages 3,
50 and 120 do not. If more than `decay` pages pass without an encounter, the
word has lapsed and its tapering restarts. Spacing is what makes a repetition
count, so raising the cap is the wrong lever; this is the right one.

FRONT MATTER — a handful of words appear so relentlessly that even three glosses
each would clutter the opening pages. Words appearing on `front_threshold` or
more pages are lifted out into a short list at the front. Kept small on purpose:
past roughly a hundred words a front list stops being something a student reads
and becomes something they are expected to drill, which is the mode this whole
format exists to move them out of.

Words are also marked when they are glossed for the last time but appear again
later unaided, so a student is told rather than left to discover it.
"""

import argparse
import json
import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parent))
from orthography import fold, set_profile, add_profile_arg  # noqa: E402


def key(headword):
    """Match headwords across pages under the active orthographic profile, so a
    word spelled two ways in one text is still one word."""
    return fold(headword)


def load(paths):
    pages = []
    for p in paths:
        d = json.loads(Path(p).read_text(encoding="utf-8"))
        pages.append((Path(p), d))
    pages.sort(key=lambda t: t[1].get("page", 0))
    return pages


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pages", nargs="+")
    ap.add_argument("--out-dir", type=Path, required=True)
    ap.add_argument("--cap", type=int, default=3,
                    help="times a word is glossed before it drops out (default 3)")
    ap.add_argument("--decay", type=int, default=30,
                    help="pages of absence after which tapering restarts (default 30)")
    ap.add_argument("--front-threshold", default=None,
                    help="pages a word must appear on to reach front matter. "
                         "Off by default; 'auto' scales with reader length")
    ap.add_argument("--no-front-matter", action="store_true")
    ap.add_argument("--full-glossary", action="store_true",
                    help="list every word glossed anywhere, not only the words "
                         "a student can meet unaided")
    add_profile_arg(ap)
    args = ap.parse_args()

    set_profile(args.orthography or "classical")

    pages = load(args.pages)
    n_pages = len(pages)

    # how many pages each headword appears on, and its canonical form/gloss
    appears = defaultdict(list)
    display = {}
    for i, (_, d) in enumerate(pages):
        for e in d.get("vocabulary", []):
            k = key(e.get("headword", ""))
            if not k:
                continue
            appears[k].append(i)
            display.setdefault(k, e)

    # An absolute page count does not transfer between reader lengths. Twelve
    # pages is a lot of a twenty-page reader and very little of a two-hundred
    # page one, so a fixed threshold produces no front matter at all on
    # anything short: measured on John, a 24-page reader had exactly one word
    # reaching 12 pages, and it took about 40 pages before a list existed.
    #
    # What makes a word worth learning up front is how often the student meets
    # it, which is a density. So scale with length, with a floor so a tiny
    # reader does not promote everything, and a ceiling at 12 so long readers
    # keep the behaviour that was calibrated on them.
    # The floor must clear the cap by at least two, or the two rules collide:
    # with cap 3 and threshold 4, every word that would cap out is promoted to
    # front matter instead, the band between them is empty, and the handoff
    # marker can never fire. Measured on a ten-page reader this produced a
    # four-word front list and zero marks, which looked like the marker was
    # broken when in fact it had nothing to mark.
    if args.front_threshold is None:
        threshold = None
    elif args.front_threshold == "auto":
        threshold = min(12, max(args.cap + 2, round(0.2 * n_pages)))
    else:
        threshold = int(args.front_threshold)

    if threshold is not None and threshold <= args.cap + 1:
        print(f"WARNING: front threshold {threshold} sits within the cap of "
              f"{args.cap}. Words will be promoted before they can cap out, so "
              f"no handoff marks will appear. Use at least {args.cap + 2}.")

    front = set()
    if threshold is not None and not args.no_front_matter:
        front = {k for k, ps in appears.items() if len(ps) >= threshold}

    # first pass: decide which pages keep which entries
    #
    # `seen_at` tracks where the word last APPEARED, not where it was last
    # glossed. Measuring from the last gloss was wrong: a word occurring on
    # ninety pages is met constantly, but it is glossed only three times, so a
    # gloss-based window fires every thirty pages and re-glosses a word the
    # student has been reading all along. Decay is meant to catch a word that
    # has genuinely dropped out of sight, and sight is what it must measure.
    count, seen_at, keeps = {}, {}, defaultdict(list)
    for i, (_, d) in enumerate(pages):
        for e in d.get("vocabulary", []):
            k = key(e.get("headword", ""))
            if not k or k in front:
                continue
            lapsed = k in seen_at and (i - seen_at[k]) > args.decay
            if count.get(k, 0) < args.cap or lapsed:
                count[k] = 1 if lapsed else count.get(k, 0) + 1
                keeps[k].append(i)
            seen_at[k] = i

    # second pass: mark a gloss when the word's NEXT appearance has none.
    #
    # Marking only the very last gloss was tried and was wrong: a word can cap
    # out, go unglossed for a stretch, then lapse past the decay window and be
    # glossed again. Its final gloss is the late one, so no marker fired, and
    # the student met it unaided in the middle with no warning at all. On John
    # that was 52 marks against 111 words that actually go unaided somewhere.
    # A word may therefore be marked more than once, each time support is about
    # to drop away, which is what the student needs to know.
    final_at = defaultdict(set)
    for k, ps in appears.items():
        kept = set(keeps.get(k, []))
        for a, b in zip(ps, ps[1:]):
            if a in kept and b not in kept:
                final_at[k].add(a)

    args.out_dir.mkdir(parents=True, exist_ok=True)

    # Warn about page files already in the output directory that this run will
    # not overwrite. The pass writes each input page under its own name and
    # leaves anything else untouched, so re-chunking a reader from five pages to
    # four strands the old page five — and build_reader.py, given a glob, picks
    # it up and assembles a reader with a duplicated section.
    incoming = {path.name for path, _ in pages}
    strays = sorted(f.name for f in args.out_dir.glob("*.json")
                    if f.name not in incoming
                    and f.name not in ("front-matter.json", "glossary.json"))
    if strays:
        print(f"WARNING: {args.out_dir} already holds page files this run does "
              f"not replace: {', '.join(strays)}")
        print("They are probably left from an earlier chunking. Delete them "
              "before assembling.\n")

    dropped_total = kept_total = 0
    for i, (path, d) in enumerate(pages):
        out, released = [], []
        for e in d.get("vocabulary", []):
            k = key(e.get("headword", ""))
            if k in front or i not in keeps.get(k, []):
                dropped_total += 1
                # Dropping a gloss does not remove the word from the text, and
                # every word on a page must stay accounted for or verify_page
                # reports it as vocabulary nobody decided about. Record where
                # the explanation went instead.
                why = ("in the front-matter list" if k in front
                       else "glossed earlier; see the glossary")
                for f in e.get("forms_in_passage") or []:
                    released.append({"form": f, "reason": why})
                continue
            if i in final_at.get(k, ()):
                e = dict(e, final_gloss=True)
            out.append(e)
            kept_total += 1
        d = dict(d, vocabulary=out,
                 skipped_non_core=list(d.get("skipped_non_core", [])) + released)
        (args.out_dir / path.name).write_text(
            json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")

    # The glossary holds exactly the words a student can meet on a page with no
    # gloss beside them — the ones that capped out, and the front-matter words
    # that are never glossed on a page at all. Listing every word glossed
    # anywhere makes the glossary enormous and mostly useless: a word glossed on
    # every page it appears on is never looked up, because the answer is already
    # on the page. The invariant a student needs is simply "if it is not glossed
    # here, it is in the back".
    unaided = set()
    for k, ps in appears.items():
        if k in front or any(p not in keeps.get(k, []) for p in ps):
            unaided.add(k)

    def entry_of(k):
        e = display[k]
        return {"headword": e.get("headword"), "principal_parts": e.get("principal_parts"),
                "pos": e.get("pos"), "gloss": e.get("gloss"),
                "pages": [p + 1 for p in appears[k]]}

    if front:
        fm = {"kind": "vocabulary-list", "page": 0,
              "title": "Vocabulary to learn first",
              "note": ("These words recur throughout and are not glossed on the "
                       "pages. Learn them before you begin."),
              "entries": sorted((entry_of(k) for k in front),
                                key=lambda e: key(e["headword"]))}
        (args.out_dir / "front-matter.json").write_text(
            json.dumps(fm, ensure_ascii=False, indent=2), encoding="utf-8")

    listed = appears if args.full_glossary else unaided
    gl = {"kind": "vocabulary-list", "page": n_pages + 1, "title": "Glossary",
          "show_pages": True,
          "note": ("Every word in this reader that is not glossed on the page." +
                   ("" if not args.full_glossary else
                    " (Full list: every word glossed anywhere.)")),
          "entries": sorted((entry_of(k) for k in listed),
                            key=lambda e: key(e["headword"]))}
    if gl["entries"]:
        (args.out_dir / "glossary.json").write_text(
            json.dumps(gl, ensure_ascii=False, indent=2), encoding="utf-8")

    total = kept_total + dropped_total
    print(f"{n_pages} pages, {len(appears)} distinct headwords")
    if threshold is None:
        print(f"policy: cap {args.cap}, decay {args.decay} pages, "
              f"no front matter\n")
    else:
        auto = " (auto)" if args.front_threshold == "auto" else ""
        print(f"policy: cap {args.cap}, decay {args.decay} pages, "
              f"front matter at >= {threshold} pages{auto}\n")
    print(f"  front matter   {len(front):>5} words")
    print(f"  glosses kept   {kept_total:>5}  ({kept_total / n_pages:.1f} per page)")
    print(f"  glosses cut    {dropped_total:>5}  "
          f"({dropped_total / total * 100 if total else 0:.0f}% of drafted)")
    print(f"  handoff marks  {sum(len(v) for v in final_at.values()):>5}")
    if args.full_glossary:
        print(f"  glossary       {len(appears):>5} words (full)")
    else:
        print(f"  glossary       {len(unaided):>5} words "
              f"(of {len(appears)} glossed; the rest never appear unaided)")
    print(f"\nWrote {args.out_dir}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
