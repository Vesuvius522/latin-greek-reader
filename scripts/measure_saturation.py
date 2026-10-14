#!/usr/bin/env python3
"""Measure how fast a text stops introducing new vocabulary.

Usage:
    python scripts/measure_saturation.py passage.txt --lines-per-page 6
    python scripts/measure_saturation.py - --lines-per-page 11 --words-per-line 11

The question this answers: does a long reader get cheaper to build as it goes?

Every gloss on a page costs judgment to write. If a text keeps introducing new
words at a constant rate, page 90 costs as much as page 1 and a book-length
reader is ninety times the work. If new vocabulary saturates — the text reusing
words it has already spent — later pages need fewer glosses and the total cost
grows far more slowly than the page count.

Counting is at the level of a GLOSS, not a word form. A gloss covers a headword,
so `erat` and `est` and `sunt` cost one gloss between them, not three. Getting
this wrong overstates new vocabulary badly, because every fresh inflection of an
old word looks like a new word.
"""

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_page import (  # noqa: E402
    load_core_list, normalise, set_core_lists, add_core_list_arg,
)
from orthography import WORD_RE, set_profile, add_profile_arg  # noqa: E402
from plan_chunks import IRREGULAR, build_stems  # noqa: E402


def lemma_key(tok, stems):
    """Approximate a headword. Returns the longest matching core stem, so every
    inflection of one word collapses to a single key. Words with no matching
    stem key on themselves, which slightly overstates variety among rare words —
    exactly the words that do get glossed, so the bias is conservative."""
    best = None
    for s in stems:
        if tok.startswith(s) and (best is None or len(s) > len(best)):
            best = s
    return best or tok


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("passage", type=str)
    ap.add_argument("--lines-per-page", type=int, default=6)
    ap.add_argument("--words-per-line", type=int, default=11)
    ap.add_argument("--label", default="passage")
    ap.add_argument("--quiet", action="store_true")
    add_profile_arg(ap)
    add_core_list_arg(ap)
    args = ap.parse_args()

    text = sys.stdin.read() if args.passage == "-" \
        else Path(args.passage).read_text(encoding="utf-8")

    set_profile(args.orthography or "classical")
    set_core_lists(args.core_list)
    core = load_core_list()
    if core is None:
        print("FAIL  assets/dcc_core_latin.tsv not found.")
        return 1
    stems = build_stems(core)

    words = [w for w in (normalise(x) for x in
                         re.findall(WORD_RE, text)) if w]
    per_page = args.lines_per_page * args.words_per_line

    # Two different costs, and they behave differently.
    #   new      headwords never glossed before -> DRAFTING cost, since a gloss
    #            is written once and thereafter reused
    #   onpage   distinct headwords occurring on this page at all -> SPACE cost,
    #            since a page glosses what is on it whether or not an earlier
    #            page glossed it too
    seen = set()
    rows = []
    for i in range(0, len(words), per_page):
        chunk = words[i:i + per_page]
        new = 0
        here = set()
        for w in chunk:
            if w in core or w in IRREGULAR:
                continue
            k = lemma_key(w, stems)
            here.add(k)
            if k not in seen:
                seen.add(k)
                new += 1
        rows.append((i // per_page + 1, len(chunk), new, len(seen), len(here)))

    print(f"{args.label}: {len(words)} words -> {len(rows)} pages "
          f"at {per_page} words/page\n")
    if not args.quiet:
        if len(rows) <= 25:
            print(f"{'page':>5} {'new':>6} {'on page':>8} {'cumulative':>11}")
            for n, _, new, cum, here in rows:
                print(f"{n:>5} {new:>6} {here:>8} {cum:>11}  {'#' * min(new, 40)}")
        else:
            # too many pages to list; show the shape in tenths
            print(f"{'pages':>13} {'new/page':>9} {'on page':>8} {'cumulative':>11}")
            step = len(rows) / 10.0
            for d in range(10):
                lo, hi = int(d * step), int((d + 1) * step)
                seg = rows[lo:hi] or rows[-1:]
                avg = sum(r[2] for r in seg) / len(seg)
                onp = sum(r[4] for r in seg) / len(seg)
                print(f"{lo+1:>5}-{hi:<7} {avg:>9.1f} {onp:>8.1f} {seg[-1][3]:>11}  "
                      f"{'#' * min(int(avg), 40)}")
        print()

    if len(rows) >= 4:
        q = max(1, len(rows) // 4)
        first = sum(r[2] for r in rows[:q]) / q
        last = sum(r[2] for r in rows[-q:]) / q
        fon = sum(r[4] for r in rows[:q]) / q
        lon = sum(r[4] for r in rows[-q:]) / q
        print(f"NEW glosses (drafting cost)   first quarter {first:5.1f}/page"
              f"   last quarter {last:5.1f}/page"
              f"   falloff {(1 - last / first) * 100 if first else 0:.0f}%")
        print(f"ON-PAGE glosses (space cost)  first quarter {fon:5.1f}/page"
              f"   last quarter {lon:5.1f}/page"
              f"   falloff {(1 - lon / fon) * 100 if fon else 0:.0f}%")
        total = len(seen)
        print(f"\n{total} distinct glosses for the whole text; "
              f"{total / len(rows):.1f} per page averaged, "
              f"against {rows[0][2]} on page 1.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
