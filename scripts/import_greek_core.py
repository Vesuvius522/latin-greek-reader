#!/usr/bin/env python3
"""Build the Greek core vocabulary list.

Usage:
    python scripts/import_greek_core.py greek_japanese_core_vocabulary_list.csv \\
        --out assets/greek/dcc_core_greek.tsv

The DCC Greek Core Vocabulary is the 500 commonest words in ancient Greek,
compiled by Christopher Francese and a team at Dickinson College in 2012–13 from
a subset of the Thesaurus Linguae Graecae and the Perseus corpus under
PhiloLogic. Licensed CC BY-SA 3.0.

The convenient machine-readable copy is the Japanese translation maintained by
ncrt035, released under the same licence. Only the headword column is taken —
the glosses are in Japanese and this skill needs the list for matching, not for
display, so they are irrelevant rather than a problem.

A headword may name several forms:

    ὁ ἡ τό                  the article, all three genders
    αὐτός αὐτή αὐτό         adjective with its feminine and neuter
    ἀγαθός -ή -όν           the same, abbreviated

Each is split out and each part kept, since the text will show whichever the
syntax calls for and the matcher compares surface forms. Abbreviated endings
beginning with a hyphen are dropped: `-ή` is a suffix, not a word, and adding it
would match the end of nothing.
"""

import argparse
import csv
import re
import sys
import unicodedata
from pathlib import Path

GREEK = re.compile(r"^[\u0370-\u03ff\u1f00-\u1fff]+$")


def headwords(cell):
    out = []
    for part in cell.replace(",", " ").split():
        part = part.strip()
        if not part or part.startswith("-"):
            continue
        part = unicodedata.normalize("NFC", part)
        if GREEK.match(part):
            out.append(part)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    if not args.csv.exists():
        print(f"FAIL  no such file: {args.csv}")
        return 1

    rows, seen, entries = 0, set(), []
    with args.csv.open(encoding="utf-8") as fh:
        reader = csv.reader(fh)
        next(reader, None)                      # header
        for row in reader:
            if not row or not row[0].strip():
                continue
            rows += 1
            rank = row[4].strip() if len(row) > 4 else ""
            for h in headwords(row[0]):
                if h in seen:
                    continue
                seen.add(h)
                entries.append((h, rank))

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8") as fh:
        fh.write("headword\trank\tsource\n")
        for h, rank in entries:
            fh.write(f"{h}\t{rank}\tDCC Greek Core Vocabulary\n")

    print(f"{rows} entries read, {len(entries)} headwords written "
          f"(a headword may name more than one form)")
    print(f"\nWrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
