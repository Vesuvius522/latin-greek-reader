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
import re
from html import escape as html_escape
import sys
from pathlib import Path

from note_headings import punctuate_heading
from principal_parts import display_parts, placeholder_legend
from pos_labels import display_pos
from verify_page import complete_source_spans, ends_sentence, flat, quoted_verse_rows

MARKER = "\u26a0"  # warning sign


def fmt_vocab(entry, student):
    head = entry.get("headword", "")
    parts = display_parts(entry, student)
    lemma = f"**{head}**"
    if parts:
        lemma += f", {parts}"
    pos = display_pos(entry.get("pos"))
    if pos:
        lemma += f" *{pos}*"

    gloss = entry.get("gloss", "")
    if not student and entry.get("confidence", "high") != "high":
        gloss = f"{MARKER} {gloss} — *{entry.get('flag_reason', '')}*"
    return f"| {lemma} | {gloss} |"


def edition_text(text):
    """Keep editorial angle brackets visible in rendered Markdown."""
    return text.replace("<", "&lt;").replace(">", "&gt;")


def fmt_note(note, student):
    anchor = edition_text(note.get("anchor", ""))
    body = note.get("text", "")
    construction = punctuate_heading(note.get("construction"))
    if construction:
        body = f"*{construction}* {body}"
    if not student and note.get("confidence", "high") != "high":
        body = f"{MARKER} {body} — *{note.get('flag_reason', '')}*"
    return f"| **{note.get('line')}** {anchor} | {body} |"


def continuation_cues(page):
    """Label a standalone page from its unique location in the supplied source.

    A Markdown page has no assembled-handout context. It can describe a break
    without promising that a previous or next page actually exists.
    """
    source = flat(page.get("source_text") or "")
    excerpt = flat(" ".join(line.get("text", "") for line in page.get("lines", [])))
    matches = complete_source_spans(source, excerpt)
    span = next(matches, None)
    if span is None or next(matches, None) is not None:
        return None, None

    start, end = span
    language = page.get("language") or "latin"
    incoming = outgoing = None
    previous = source[:start].rstrip()
    if previous and not ends_sentence(previous, language):
        incoming = "This page starts mid-sentence."
    if end < len(source) and source[end] == " " and not ends_sentence(excerpt, language):
        outgoing = "The sentence continues in the source."
    return incoming, outgoing


def render(page, student=False):
    out = []
    out.append(f"# {page.get('citation', 'Latin Reader')}")
    if page.get("page"):
        out.append(f"*Page {page['page']}*")
    out.append("")

    out.append("## Text")
    out.append("")
    incoming, outgoing = continuation_cues(page)
    if incoming:
        out.extend((f"*{incoming}*", ""))

    def format_speaker(label):
        return re.sub(r"([\\*_`\[\]])", r"\\\1", html_escape(label, quote=False))

    quoted = quoted_verse_rows(page)
    for i, line in enumerate(page.get("lines", [])):
        if label := line.get("stanza"):
            out.extend([f"**{format_speaker(label)}**", ""])
        if parts := line.get("parts"):
            for i, part in enumerate(parts):
                number = f'{line["n"]:>3}  ' if i == 0 else ""
                label = part.get("speaker")
                cue = f"**{format_speaker(label)}:** " if label else ""
                out.extend([f'{number}{cue}{edition_text(part["text"])}', ""])
            continue
        if label := line.get("speaker"):
            out.extend([f"**{format_speaker(label)}**", ""])
        if i in quoted:
            out.append(f"> {line['n']}  {edition_text(line.get('text', ''))}  ")
            if i + 1 not in quoted:
                out.append("")
        else:
            out.append(f"{line['n']:>3}  {edition_text(line.get('text', ''))}")
            out.append("")

    if outgoing:
        out.extend((f"*{outgoing}*", ""))

    out.append("## Vocabulary")
    out.append("")
    vocabulary = page.get("vocabulary", [])
    if not student and (legend := placeholder_legend(vocabulary)):
        out.extend((f"*{legend}*", ""))
    out.append("| | |")
    out.append("|---|---|")
    for entry in vocabulary:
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
            "claims still need expert review before this reaches students.*"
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
