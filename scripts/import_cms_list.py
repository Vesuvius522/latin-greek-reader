#!/usr/bin/env python3
"""Convert the CMS Core Medieval Latin Vocabulary PDF into a core-list TSV.

Usage:
    python scripts/import_cms_list.py CMS-Core-Vocabulary-2024-02-05.pdf \\
        --out assets/latin/cms_medieval_core.tsv

The list is compiled by Jesse D. Billett for the Latin Committee of the Centre
for Medieval Studies, University of Toronto: roughly two thousand entries chosen
as the words needed to read medieval Latin of easy to moderate difficulty. It
draws on Diederich's frequency counts, the same source behind the DCC classical
list, so the two stack cleanly.

Its headwords are standardised to classical orthography with macrons, which is
exactly what this skill wants: macrons are stripped on the way into a comparison
and the orthographic profile folds medieval spellings toward the same keys.

Extraction notes, both learned the hard way:

- Use `pdftotext -raw`, not `-layout`. The list is set in two columns, and
  `-layout` interleaves them on every line, so a regex sees an entry number from
  one column beside a headword from the other. Parsing that way produced running
  page headers as headwords — `arvus` and `caelum` turned up as entries 2 and 3.
- Stop before "Chapter 2". The alphabetical list is followed by chapters
  regrouping the same words by part of speech, which would double every entry.

Eight entries are enclitics printed with a leading hyphen (-que, -ne, -ve, -met
and so on). They are skipped: the tokeniser strips those endings already, and
adding them as headwords would collide with the real words `cum` and `ipse`.
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

ENTRY = re.compile(
    r"^(\d{1,4}) ([A-Za-zĀ-ſ\u0100-\u024F][A-Za-zĀ-ſ\u0100-\u024F\-]*)(.*)$")
INDECLINABLE = re.compile(r"\((?:prep|co[nǌ]|adv|interj|indecl)")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    if not args.pdf.exists():
        print(f"FAIL  no such file: {args.pdf}")
        return 1

    raw = subprocess.run(["pdftotext", "-raw", str(args.pdf), "-"],
                         capture_output=True, text=True)
    if raw.returncode != 0:
        print("FAIL  pdftotext could not read the file.")
        return 1
    lines = raw.stdout.splitlines()

    try:
        start = next(i for i, l in enumerate(lines)
                     if re.match(r"^1 ā, ab \(prep", l.strip()))
    except StopIteration:
        print("FAIL  could not find entry 1; is this the CMS vocabulary PDF?")
        return 1
    stop = next((i for i, l in enumerate(lines)
                 if l.strip() == "Chapter 2" and i > start), len(lines))

    entries, enclitics = {}, 0
    for line in lines[start:stop]:
        s = line.strip()
        if re.match(r"^\d{1,4} -", s):
            enclitics += 1
            continue
        m = ENTRY.match(s)
        if not m:
            continue
        n = int(m.group(1))
        if n in entries:
            continue
        heads = [m.group(2)]
        if INDECLINABLE.search(m.group(3)):
            alt = re.match(r"\s*,\s*([a-zāēīōūȳ]+)", m.group(3))
            if alt:
                heads.append(alt.group(1))
        entries[n] = heads

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8") as fh:
        fh.write("headword\tentry\tsource\n")
        for n in sorted(entries):
            for h in entries[n]:
                fh.write(f"{h}\t{n}\tCMS Core Medieval Latin Vocabulary\n")

    total = sum(len(v) for v in entries.values())
    print(f"{len(entries)} entries parsed, {total} headwords with alternates")
    print(f"{enclitics} enclitic entries skipped")
    print(f"\nWrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
