#!/usr/bin/env python3
"""Render a verified page JSON into a readable reader page.

Usage:
    python scripts/render_page.py work/page-1.json --out output/page-1.md
    python scripts/render_page.py work/page-1.json --out output/page-1.md --student

By default the page is rendered for the reviewing teacher: flagged entries carry
a marker and a reason, so the things needing judgment are findable at a glance.
Pass --student to strip the markers for the classroom version.
"""

import argparse
import json
import sys
from pathlib import Path

MARKER = "\u26a0"  # warning sign


def fmt_vocab(entry, student):
    head = entry.get("headword", "")
    parts = entry.get("principal_parts")
    lemma = f"**{head}**"
    if parts:
        lemma += f", {parts}"
    pos = entry.get("pos", "")
    if pos:
        lemma += f" *{pos[:4]}.*"

    gloss = entry.get("gloss", "")
    if not student and entry.get("confidence", "high") != "high":
        gloss = f"{MARKER} {gloss} — *{entry.get('flag_reason', '')}*"
    return f"| {lemma} | {gloss} |"


def fmt_note(note, student):
    anchor = note.get("anchor", "")
    body = note.get("text", "")
    construction = note.get("construction")
    if construction:
        body = f"*{construction}.* {body}"
    if not student and note.get("confidence", "high") != "high":
        body = f"{MARKER} {body} — *{note.get('flag_reason', '')}*"
    return f"| **{note.get('line')}** {anchor} | {body} |"


def render(page, student=False):
    out = []
    out.append(f"# {page.get('citation', 'Latin Reader')}")
    if page.get("page"):
        out.append(f"*Page {page['page']}*")
    out.append("")

    out.append("## Text")
    out.append("")
    for line in page.get("lines", []):
        out.append(f"{line['n']:>3}  {line.get('text','')}")
        out.append("")

    out.append("## Vocabulary")
    out.append("")
    out.append("| | |")
    out.append("|---|---|")
    for entry in page.get("vocabulary", []):
        out.append(fmt_vocab(entry, student))
    out.append("")

    out.append("## Notes")
    out.append("")
    out.append("| Line | |")
    out.append("|---|---|")
    for note in page.get("notes", []):
        out.append(fmt_note(note, student))
    out.append("")

    if not student:
        flagged = [
            e.get("headword") for e in page.get("vocabulary", [])
            if e.get("confidence", "high") != "high"
        ] + [
            f"line {n.get('line')}" for n in page.get("notes", [])
            if n.get("confidence", "high") != "high"
        ]
        out.append("---")
        out.append("")
        if flagged:
            out.append(f"**Check before use:** {', '.join(str(f) for f in flagged)}")
        else:
            out.append("**Check before use:** nothing flagged — read once anyway.")
        out.append("")
        out.append(
            "*Drafted automatically. Vocabulary senses, morphology, and grammatical "
            "claims have not been verified by any tool and need a Latinist's eye "
            "before this reaches students.*"
        )
        out.append("")
        out.append(
            "*Core vocabulary list: Dickinson College Commentaries, CC BY-SA 3.0.*"
        )

    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("page", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument(
        "--student", action="store_true",
        help="strip review markers for the classroom version",
    )
    args = parser.parse_args()

    page = json.loads(args.page.read_text(encoding="utf-8"))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(render(page, args.student), encoding="utf-8")
    print(f"Wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
