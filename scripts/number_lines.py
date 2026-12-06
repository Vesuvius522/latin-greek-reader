#!/usr/bin/env python3
"""Number lines continuously within a chapter, across page breaks.

Usage:
    python scripts/number_lines.py work/p*.json --in-place
    python scripts/number_lines.py work/p*.json --out-dir work/numbered

Pages are drafted independently, so each one numbers its lines from 1. That is
right for a single sheet and wrong for a reader: in a three-page handout there
are three line 3s, and a note keyed to "line 3" no longer says which. Printed
readers number continuously and reset at a chapter, which is also how anyone
citing the text will refer to it.

This pass renumbers each page to continue from the one before, restarting at 1
whenever the `chapter` field changes. Note references are shifted by the same
amount, so a note that pointed at its line still points at it.

Pages without a `chapter` field are treated as one continuous chapter.
Edition-numbered prose is copied unchanged to --out-dir and never modified
in place.
"""

import argparse
import json
import sys
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pages", nargs="+", type=Path)
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--in-place", action="store_true")
    group.add_argument("--out-dir", type=Path)
    args = ap.parse_args()

    loaded = [(p, json.loads(p.read_text(encoding="utf-8"))) for p in args.pages]
    loaded.sort(key=lambda t: t[1].get("page", 0))

    if args.out_dir:
        args.out_dir.mkdir(parents=True, exist_ok=True)

    prev_chapter = object()          # sentinel: first page always "changes"
    next_n = 1
    for path, page in loaded:
        chapter = page.get("chapter")
        if chapter != prev_chapter:
            next_n = 1
            prev_chapter = chapter

        lines = page.get("lines", [])
        if not lines:
            continue

        # Verse line numbers are the citation. "Aeneid 1.1" names a line, and
        # renumbering it to suit the pagination would make every note and every
        # cross-reference point at a line nobody else can find. Prose lines are
        # a typesetting artefact and may be renumbered freely; verse lines are
        # not, so they are left exactly as the edition has them.
        if page.get("form") == "verse":
            print(f"  page {page.get('page')}: lines {lines[0]['n']}-{lines[-1]['n']} "
                  f"(verse — left as they stand)")
            next_n = lines[-1]["n"] + 1
            prev_chapter = chapter
            continue

        if page.get("line_number_origin") == "edition":
            if args.out_dir:
                target = args.out_dir / path.name
                if target.resolve() != path.resolve():
                    target.write_bytes(path.read_bytes())
            print(f"  page {page.get('page')}: lines {lines[0]['n']}-{lines[-1]['n']} "
                  "(edition — left as they stand)")
            next_n = lines[-1]["n"] + 1
            continue

        offset = next_n - lines[0]["n"]

        if offset:
            for ln in lines:
                ln["n"] += offset
            for note in page.get("notes", []):
                if isinstance(note.get("line"), int):
                    note["line"] += offset

        first, last = lines[0]["n"], lines[-1]["n"]
        next_n = last + 1

        target = path if args.in_place else args.out_dir / path.name
        target.write_text(json.dumps(page, ensure_ascii=False, indent=2),
                          encoding="utf-8")
        ch = f"ch. {chapter}" if chapter is not None else "single chapter"
        print(f"  page {page.get('page')}: lines {first}-{last}  ({ch})")

    return 0


if __name__ == "__main__":
    sys.exit(main())
