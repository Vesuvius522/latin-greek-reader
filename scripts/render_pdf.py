#!/usr/bin/env python3
"""Render a verified page JSON as a print-ready one-page PDF.

Usage:
    python scripts/render_pdf.py work/john1.json --out output/john1.pdf --student
    python scripts/render_pdf.py work/john1.json --out output/john1-teacher.pdf
    python scripts/render_pdf.py work/john1.json --out out.pdf --a4

The page is built to the Pharr shape: text on top, vocabulary in the middle,
grammar notes at the bottom, all on one sheet a student can put beside them.

Two things here matter more than they look:

1. Vocabulary and notes are set in TWO COLUMNS. This is not decoration. A
   single-column list of twenty glosses runs off the sheet; the same list in
   two columns fits with room to spare. Printed readers have always done this.

2. The script MEASURES the result and tells you whether it actually fits on
   one page. Overflow is silent otherwise — you don't find out until a student
   is holding two sheets and the notes are on the wrong one.
"""

import argparse
import json
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics, ttfonts
from reportlab.pdfbase.ttfonts import TTFont
sys.path.insert(0, str(Path(__file__).resolve().parent))
from note_headings import punctuate_heading  # noqa: E402
from pos_labels import display_pos
from principal_parts import display_parts, placeholder_legend  # noqa: E402
from verify_page import (  # noqa: E402
    breaks_mid_sentence, opens_mid_sentence, quoted_verse_rows, note_selection_problem,
)

from reportlab.platypus import (
    BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Table, TableStyle,
    KeepTogether, PageBreak,
)

# --------------------------------------------------------------------------
# Fonts
#
# ReportLab's built-in Type 1 fonts use WinAnsi encoding, which has no macron
# characters. Setting a Latin reader in them silently drops every macron —
# fatal for a page whose whole job is vowel quantity. So register a Unicode
# TrueType face and fail loudly if none is present.
# --------------------------------------------------------------------------

BUNDLED = Path(__file__).resolve().parent.parent / "assets" / "fonts"

FONT_CANDIDATES = [
    # Cardo first: a text face designed for classicists, with polytonic Greek
    # and breves as well as macrons. Bundled, so it works in a sandbox.
    ("Cardo", str(BUNDLED / "Cardo-Regular.ttf"), str(BUNDLED / "Cardo-Bold.ttf"),
     str(BUNDLED / "Cardo-Italic.ttf"), str(BUNDLED / "Cardo-Italic.ttf")),
    ("LiberationSerif", "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
     "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
     "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf",
     "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf"),
    ("DejaVuSerif", "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
     "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
     "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf",
     "/usr/share/fonts/truetype/dejavu/DejaVuSerif-BoldItalic.ttf"),
]

MACRONS = "āēīōūȳĀĒĪŌŪ"

# Slack left when filling a sheet, so rounding in the height measurement cannot
# tip a block over the edge and strand it on the following page.
SHEET_MARGIN = 12.0

# Per-tier type. `target` is the size the page should normally be set at;
# autofit aims for it rather than for the largest size that fits.
#
# Growing type until the sheet is full sounds right and is not: it consumes
# exactly the space the tier is supposed to spend on content (see
# references/tiers.md). A novice page inflated to 16pt has no room left for
# the extra glosses that tier wants, and the two features quietly fight.
# Aiming at a fixed target keeps leftover space available as leftover space.
TYPE = {
    "novice":  {"target": 15.0, "min": 12.0, "app_ratio": 0.74},
    "reader":  {"target": 13.0, "min": 11.0, "app_ratio": 0.76},
    "scholar": {"target": 13.0, "min": 11.5, "app_ratio": 0.72},
}


def register_font():
    for name, reg, bold, ital, bi in FONT_CANDIDATES:
        if not Path(reg).exists():
            continue
        pdfmetrics.registerFont(TTFont(name, reg))
        for suffix, path in (("-Bold", bold), ("-Italic", ital), ("-BoldItalic", bi)):
            if Path(path).exists():
                pdfmetrics.registerFont(TTFont(name + suffix, path))
        pdfmetrics.registerFontFamily(
            name, normal=name, bold=name + "-Bold",
            italic=name + "-Italic", boldItalic=name + "-BoldItalic")
        # prove the face can actually draw a macron before trusting it
        try:
            pdfmetrics.stringWidth(MACRONS, name, 10)
        except Exception:
            continue
        return name
    raise SystemExit(
        "No Unicode serif font found. Latin macrons cannot be set in ReportLab's\n"
        "built-in fonts. Install fonts-liberation or fonts-dejavu and retry."
    )


# --------------------------------------------------------------------------

def make_styles(font, text_size, app_size):
    return {
        "citation": ParagraphStyle(
            "citation", fontName=font + "-Bold", fontSize=10, leading=12,
            spaceAfter=2),
        "text": ParagraphStyle(
            "text", fontName=font, fontSize=text_size,
            leading=text_size * 1.45, alignment=TA_LEFT),
        # Verse: a line too wide for the measure hangs its remainder well in,
        # so the eye reads it as the tail of the line above rather than as
        # another line of poetry. Without this a wrapped hexameter silently
        # becomes two lines on the page and one in the numbering, and the
        # student counting down from 5 lands in the wrong place.
        "verse": ParagraphStyle(
            "verse", fontName=font, fontSize=text_size,
            leading=text_size * 1.45, alignment=TA_LEFT,
            leftIndent=text_size * 1.6, firstLineIndent=-text_size * 1.6),
        "quoted_verse": ParagraphStyle(
            "quoted_verse", fontName=font, fontSize=text_size,
            leading=text_size * 1.45, alignment=TA_LEFT,
            leftIndent=text_size * 2.8, firstLineIndent=-text_size * 1.6),
        "lineno": ParagraphStyle(
            "lineno", fontName=font, fontSize=text_size * 0.72,
            leading=text_size * 1.45, textColor=colors.HexColor("#777777"),
            alignment=2),
        # Hanging indent: the headword sits proud of its own wrapped gloss, so
        # it stays findable when an entry runs to three lines.
        "app": ParagraphStyle(
            "app", fontName=font, fontSize=app_size, leading=app_size * 1.28,
            alignment=TA_LEFT, leftIndent=app_size * 0.9,
            firstLineIndent=-app_size * 0.9),
        "band": ParagraphStyle(
            "band", fontName=font + "-Bold", fontSize=app_size * 0.85,
            leading=app_size, textColor=colors.HexColor("#555555"),
            spaceBefore=1, spaceAfter=3),
        "carry": ParagraphStyle(
            "carry", fontName=font + "-Italic", fontSize=app_size * 0.92,
            leading=app_size * 1.2, textColor=colors.HexColor("#555555"),
            alignment=TA_LEFT, spaceBefore=1, spaceAfter=1),
        "carryr": ParagraphStyle(
            "carryr", fontName=font + "-Italic", fontSize=app_size * 0.92,
            leading=app_size * 1.2, textColor=colors.HexColor("#555555"),
            alignment=2, spaceBefore=2, spaceAfter=0),
        "chapter": ParagraphStyle(
            "chapter", fontName=font + "-Bold", fontSize=text_size * 1.25,
            leading=text_size * 1.45, alignment=1,
            textColor=colors.HexColor("#333333"), spaceBefore=1, spaceAfter=2),
        "folio": ParagraphStyle(
            "folio", fontName=font + "-Bold", fontSize=10, leading=12,
            alignment=2, textColor=colors.HexColor("#555555")),
        "foot": ParagraphStyle(
            "foot", fontName=font + "-Italic", fontSize=6.5, leading=8,
            textColor=colors.HexColor("#666666")),
    }


def esc(s):
    text = str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    # The bundled Cardo faces do not have U+2220. For this verified gap use
    # the standard PDF Symbol face, leaving neighboring letters in Cardo.
    return text.replace("∠", '<font name="Symbol">∠</font>')


def vocab_entry(e, student, font):
    head = f"<b>{esc(e.get('headword',''))}</b>"
    parts = display_parts(e, student)
    if parts:
        head += f", {esc(parts)}"
    pos = display_pos(e.get("pos"))
    if pos:
        head += f" <i>{esc(pos)}</i>"
    if e.get("final_gloss"):
        head += "\u00b0"          # last time this word is glossed
    body = esc(e.get("gloss", ""))
    flag = ""
    if not student and e.get("confidence", "high") != "high":
        flag = f" <b>[!]</b> <i>{esc(e.get('flag_reason',''))}</i>"
    return f"{head}: {body}{flag}"


def note_entry(n, student):
    head = f"<b>{n.get('line')}</b> <b>{esc(n.get('anchor',''))}</b>"
    con = punctuate_heading(n.get("construction"))
    body = f"<i>{esc(con)}</i> " if con else ""
    body += esc(n.get("text", ""))

    # A citation goes on the STUDENT page, not only the review copy. The
    # audience for a scholar page is people who will want to check the claim,
    # and a note that asserts something about the record without saying whose
    # claim it is asks to be taken on trust — which is precisely what that
    # reader will not do. The source field had been sitting in the JSON and
    # never reaching the page at all.
    src = n.get("source")
    if src:
        body += f" <font color='#555555'>[{esc(src)}]</font>"

    flag = ""
    if not student and n.get("confidence", "high") != "high":
        flag = f" <b>[!]</b> <i>{esc(n.get('flag_reason',''))}</i>"
    return f"{head} — {body}{flag}"


def two_column(items, style, total_width, gutter=14):
    """Set items in two columns, filling the left column first.

    Each column is its own stacked table, and the two are placed side by side
    in a single outer row. The obvious implementation — one outer row per pair
    of entries — looks fine until the entries differ in height: a table row is
    as tall as its tallest cell, so a one-line gloss opposite a three-line one
    gets padded out to three lines. That produces ragged, apparently random
    gaps down the page. Stacking each column independently removes them."""
    if not items:
        return None
    col_w = (total_width - gutter) / 2.0
    heights = [Paragraph(t, style).wrap(col_w, 10_000)[1] + 3 for t in items]
    total = sum(heights)

    split, run = len(items), 0
    for i, h in enumerate(heights):
        run += h
        if run >= total / 2.0:
            split = i + 1
            break
    # Widow control: a lone entry in the right column reads as a mistake.
    if len(items) >= 4:
        split = max(2, min(split, len(items) - 2))

    def column(entries):
        if not entries:
            return ""
        t = Table([[Paragraph(e, style)] for e in entries], colWidths=[col_w])
        t.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
        ]))
        return t

    outer = Table([[column(items[:split]), column(items[split:])]],
                  colWidths=[col_w + gutter, col_w])
    style = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (0, -1), gutter),
        ("RIGHTPADDING", (1, 0), (1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]
    if items[split:]:
        style.append(("LINEBEFORE", (1, 0), (1, -1), 0.25,
                      colors.HexColor("#cccccc")))
    outer.setStyle(TableStyle(style))
    return outer


def rule(width, space_before=5, space_after=4, weight=0.4, shade="#999999"):
    """Rules carry the page's structure. A heavier one under the text band
    separates text from apparatus; hairlines divide the apparatus internally.
    All one weight and the page reads as a single undifferentiated column."""
    t = Table([[""]], colWidths=[width], rowHeights=[0.1])
    t.setStyle(TableStyle([
        ("LINEABOVE", (0, 0), (-1, 0), weight, colors.HexColor(shade)),
        ("TOPPADDING", (0, 0), (-1, -1), space_before),
        ("BOTTOMPADDING", (0, 0), (-1, -1), space_after),
    ]))
    return t


def build_list_story(page, font, width, text_size, app_size, avail, student=False):
    """Front matter, glossary and grammar appendix: a title, a line of
    instruction, and the words in two columns. No text band and no notes, so it
    shares the column machinery and nothing else.

    Long lists are broken into page-sized blocks here rather than left to the
    frame. The two-column layout is a table with a single row, and a one-row
    table cannot split: when it does not fit it moves whole to the next sheet,
    leaving the first one blank under its heading. Chunking the entries to fit
    is what stops that."""
    st = make_styles(font, text_size, app_size)
    story = [Paragraph(esc(page.get("title", "Vocabulary")), st["citation"]),
             rule(width, 2, 5)]
    if page.get("note"):
        story.append(Paragraph(f"<i>{esc(page['note'])}</i>", st["carry"]))
        story.append(Spacer(1, 5))

    items = []
    for e in page.get("entries", []):
        head = f"<b>{esc(e.get('headword',''))}</b>"
        if parts := display_parts(e, student):
            head += f", {esc(parts)}"
        if pos := display_pos(e.get("pos")):
            head += f" <i>{esc(pos)}</i>"
        gl = esc(e.get("gloss", "") or "")
        line = f"{head}: {gl}" if gl else head
        pages = e.get("pages") or []
        if pages and (page.get("show_pages") or page.get("title") == "Glossary"):
            shown = ", ".join(str(p) for p in pages[:6])
            if len(pages) > 6:
                shown += ", …"
            line += f" <font color='#777777'>[{shown}]</font>"
        items.append(line)

    if not items:
        return story

    # Fit each block by measuring the real table, not by estimating from the
    # sum of entry heights. Estimating is unreliable because two_column splits
    # where the running height passes halfway, so the left column can come out
    # taller than half — enough to tip a block onto the next sheet and leave
    # this one blank under its heading. A binary search over the prefix keeps
    # the measuring cheap.
    head_h = measure(story, width, avail) + SHEET_MARGIN

    chunks, remaining, first = [], list(items), True
    while remaining:
        room = avail - (head_h if first else SHEET_MARGIN)
        lo, hi, best = 1, len(remaining), 1
        while lo <= hi:
            mid = (lo + hi) // 2
            tbl = two_column(remaining[:mid], st["app"], width)
            if tbl.wrap(width, 100_000)[1] <= room:
                best, lo = mid, mid + 1
            else:
                hi = mid - 1
        chunks.append(remaining[:best])
        remaining = remaining[best:]
        first = False

    for n, chunk in enumerate(chunks):
        if n:
            story.append(PageBreak())
        story.append(two_column(chunk, st["app"], width))
    return story


def build_story(page, student, font, width, text_size, app_size, *,
                include_review_tail=True, has_previous_page=False,
                has_next_page=False, chapter_opener=False):
    st = make_styles(font, text_size, app_size)
    story = []

    # Running head: citation left, page number right. A multi-page handout that
    # gets shuffled cannot be put back together without one.
    cite = esc(page.get("citation", "Latin Reader"))
    folio = str(page.get("page", "")) if page.get("page") else ""
    head = Table([[Paragraph(cite, st["citation"]),
                   Paragraph(folio, st["folio"])]],
                 colWidths=[width * 0.88, width * 0.12])
    head.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "BOTTOM"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]))
    story.append(head)
    story.append(rule(width, 2, 6, weight=0.9, shade="#555555"))

    # Chapter opener. A new chapter is otherwise announced only by the citation
    # in the running head, which is small, and by line numbers restarting — both
    # easy to read past. A student who does not notice will take the first
    # sentence of a new chapter as a continuation of the last one.
    #
    # A page opens a chapter when its numbering starts at 1, which the numbering
    # pass guarantees happens only at a chapter break. No extra field needed.
    lines = page.get("lines", [])
    chapter = page.get("chapter")
    if chapter is not None and lines and (lines[0].get("n") == 1 or chapter_opener):
        label = page.get("chapter_title") or f"Chapter {chapter}"
        story.append(Spacer(1, 2))
        story.append(Paragraph(esc(label), st["chapter"]))
        story.append(rule(width, 1, 6, weight=0.6, shade="#555555"))

    # --- continuation in ---
    # A sentence carried across a page break has to be visible to the student.
    # Without a marker the page reads as complete, and a reader who cannot find
    # the main verb concludes they have misparsed rather than that it is
    # overleaf.
    if has_previous_page and opens_mid_sentence(page):
        story.append(Paragraph(
            "\u2026 continued from the previous page", st["carry"]))

    # --- text band: line numbers in a narrow gutter ---
    # Number every fifth line, plus the first. Numbering every line builds a
    # distracting column of its own; notes key to line numbers just as well when
    # only the landmarks are printed, and counting two lines down from 5 is no
    # burden. Marking note-anchored lines as well was tried and abandoned: it
    # produced irregular sequences like 1, 5, 6, 7, 9 that read as noise.
    num_w = 22
    number_all = page.get("line_numbering") == "all"
    marked = {l["n"] for l in lines if number_all or l["n"] % 5 == 0 or l.get("parts")}
    if lines:
        marked.add(lines[0]["n"])          # one number to orient from
        # The gutter must not wrap three-digit and longer edition numbers.
        number_style = st["lineno"]
        num_w = max(num_w, 9 + max(pdfmetrics.stringWidth(str(n), number_style.fontName,
                                                        number_style.fontSize) for n in marked))
    body = st["verse"] if page.get("form") == "verse" else st["text"]
    rows, keep_with_verse = [], []
    quoted = quoted_verse_rows(page)
    for i, line in enumerate(lines):
        cue_start = len(rows)
        for field in ("stanza", "speaker"):
            if label := line.get(field):
                rows.append(["", Paragraph(esc(label), st["band"])])
        if cue_start < len(rows):
            keep_with_verse.append(("NOSPLIT", (0, cue_start), (-1, len(rows))))
        content = esc(line.get("text", ""))
        if parts := line.get("parts"):
            # One row per metrical line: its two voices cannot split over sheets.
            cue = st["band"]
            def speech(part):
                if not (label := part.get("speaker")):
                    return esc(part["text"])
                return (f'<font name="{cue.fontName}" size="{cue.fontSize}">{esc(label)}:</font>'
                        f'&#160;&#160;{esc(part["text"])}')
            content = "<br/>".join(speech(part) for part in parts)
        rows.append([Paragraph(str(line["n"]) if line["n"] in marked else "", st["lineno"]),
                     Paragraph(content, st["quoted_verse"] if i in quoted else body)])
    txt = Table(rows, colWidths=[num_w, width - num_w])
    txt.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (0, -1), 8),
        ("RIGHTPADDING", (1, 0), (1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
    ] + keep_with_verse))
    story.append(txt)

    # --- continuation out ---
    # No outgoing label on the last reading page, even if the source
    # is unpunctuated or resumes outside this selection.
    if has_next_page and breaks_mid_sentence(page):
        story.append(Paragraph(
            "the sentence continues on the next page \u2192", st["carryr"]))

    # --- vocabulary band ---
    vocab = page.get("vocabulary", [])
    if vocab:
        divider = rule(width, weight=0.9, shade="#555555")
        heading = Paragraph("VOCABULARY", st["band"])
        story.extend((divider, heading))
        if not student and (legend := placeholder_legend(vocab)):
            legend_line = Paragraph(esc(legend), st["carry"])
            divider.keepWithNext = heading.keepWithNext = legend_line.keepWithNext = 1
            story.append(legend_line)
        story.append(two_column(
            [vocab_entry(e, student, font) for e in vocab], st["app"], width))

    # --- notes band ---
    notes = page.get("notes", [])
    if notes:
        divider = rule(width)
        heading = Paragraph("NOTES", st["band"])
        if not student:
            # The two-column table currently moves as a unit. On a flowing
            # teacher copy its heading and rule must move with it. Student
            # sizing and the contents of the notes table are unchanged.
            divider.keepWithNext = heading.keepWithNext = 1
        story.extend((divider, heading, two_column(
            [note_entry(n, student) for n in notes], st["app"], width)))

    if not student and not include_review_tail:
        return story

    # Candidates weighed and passed over, on the review copy only. A teacher can
    # disagree with a selection they can see and cannot disagree with an absence
    # — the whole reason for recording them is lost if they stay in the JSON.
    considered = page.get("notes_considered") or []
    if not student and considered:
        story.append(rule(width, 5, 3))
        story.append(Paragraph("ALSO CONSIDERED", st["band"]))
        story.append(Paragraph(
            "<i>Weighed and not selected. The bracketed figure is severity: "
            "1 the reader cannot parse it without help, 2 the form misleads or "
            "slows, 3 recognisable with thought, 4 interesting and not needed."
            "</i>", st["carry"]))
        items = []
        for c in sorted(considered, key=lambda c: (c.get("severity", 9),
                                                   c.get("line", 0))):
            sev = c.get("severity")
            mark = f"<b>[{sev}]</b> " if sev else ""
            tail = (f" <font color='#777777'>&#8594; in the note on {c['covered_by']}</font>"
                    if c.get("covered_by") else "")
            items.append(f"{mark}<b>{c.get('line','')}</b> "
                         f"{esc(c.get('construction',''))}{tail}")
        tbl = two_column(items, st["app"], width)
        if tbl is not None:
            story.append(tbl)

    # What vocabulary the page assumed, on the review copy. A teacher checking a
    # page needs to know which lists it counted as known — that is the whole
    # claim the page rests on, and it was previously derivable only by running
    # the tooling.
    if not student:
        try:
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            from periods import lists_for
            from verify_page import BASE_LIST
            lang = page.get("language", "latin")
            per = page.get("period")
            tier_ = page.get("tier")
            if per and tier_:
                paths, _ = lists_for(per, tier_, lang)
                names = [BASE_LIST.get(lang, "")] + [q.name for q in paths]
                story.append(Paragraph(
                    f"<i>Assumed known: {esc(', '.join(n for n in names if n))} "
                    f"(period {esc(per)}, tier {esc(tier_)}).</i>", st["carry"]))
        except Exception:
            pass

    story.append(rule(width, 6, 3))
    credit = ("Core vocabulary: Dickinson College Commentaries, CC BY-SA 3.0.")
    if any(e.get("final_gloss") for e in vocab):
        credit = ("\u00b0 from here this word may appear without a gloss "
                  "\u2014 it is in the glossary. " + credit)
    if not student:
        flagged = [e.get("headword") for e in vocab
                   if e.get("confidence", "high") != "high"]
        flagged += [f"line {n.get('line')}" for n in notes
                    if n.get("confidence", "high") != "high"]
        mark = ", ".join(str(f) for f in flagged) if flagged else "nothing flagged"
        story.append(Paragraph(
            f"<b>Check before use:</b> {esc(mark)}. Senses, morphology, and "
            f"grammatical claims still need expert review. {credit}",
            st["foot"]))
    else:
        story.append(Paragraph(credit, st["foot"]))
    return story


def measure(story, width, height):
    """Total flowable height, so overflow is a number rather than a surprise."""
    total = 0
    for f in story:
        try:
            total += f.wrap(width, height)[1]
        except Exception:
            pass
        total += getattr(f, "getSpaceBefore", lambda: 0)()
        total += getattr(f, "getSpaceAfter", lambda: 0)()
    return total


def fit_review_tail(page, story, used, font, width, height, text_size, spec,
                    **page_context):
    """Try a modest adjustment only for a near-fit review whose tail spills."""
    if used <= height or used > height + 48:
        return story, None
    ratio = spec["app_ratio"]
    body = build_story(page, False, font, width, text_size,
                       round(text_size * ratio, 1), include_review_tail=False,
                       **page_context)
    if measure(body, width, height) > height:
        return story, None
    # Try the smallest adjustment first, never more than 1 point. The normal
    # tier minimum still applies. Keep the original when a tidy fit is elusive.
    for quarter_pt in range(1, 5):
        candidate = text_size - quarter_pt / 4
        if candidate < spec["min"]:
            break
        fitted = build_story(page, False, font, width, candidate,
                             round(candidate * ratio, 1), **page_context)
        if measure(fitted, width, height) <= height:
            return fitted, candidate
    return story, None


def build_with_unicode_cmap(doc, story):
    """Write valid Unicode mappings for copy/paste, search, and assistive tools.

    Some ReportLab versions write supplementary characters as a bare integer
    in the TrueType ToUnicode map (e.g. <10175>). PDF expects UTF-16BE code
    units (<D800DD75>). The embedded glyph itself is already correct.
    Scope the compatibility fix to serialization; leave other mappings and
    versions that already write UTF-16BE unchanged.
    """
    original = ttfonts.makeToUnicodeCMap

    def utf16_cmap(fontname, subset):
        cmap = original(fontname, subset)
        for index, codepoint in enumerate(subset):
            if 0xFFFF < codepoint <= 0x10FFFF:
                old = f"<{index:02X}> <{codepoint:04X}>"
                encoded = chr(codepoint).encode("utf-16-be").hex().upper()
                cmap = cmap.replace(f"\n{old}\n", f"\n<{index:02X}> <{encoded}>\n")
        return cmap

    ttfonts.makeToUnicodeCMap = utf16_cmap
    try:
        doc.build(list(story))
    finally:
        ttfonts.makeToUnicodeCMap = original


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("page", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--student", action="store_true",
                    help="the printable classroom page: one sheet, no review markers")
    ap.add_argument("--review", action="store_true",
                    help="teacher review copy: flags shown, multiple pages allowed")
    ap.add_argument("--a4", action="store_true", help="A4 instead of US Letter")
    ap.add_argument("--write-fill", action="store_true",
                    help="record the measured fill back into the page JSON, so "
                         "the checker can judge whether the note cap may lift")
    ap.add_argument("--margin", type=float, default=0.6, help="inches")
    ap.add_argument("--text-size", type=float, default=None,
                    help="override the tier's target text size")
    ap.add_argument("--app-size", type=float, default=None,
                    help="override the apparatus size")
    ap.add_argument("--autofit", action="store_true",
                    help="set at the tier's target size, shrinking toward its "
                         "minimum only if the page would otherwise overflow")
    ap.add_argument("--chapter-opener", action="store_true",
                    help="show the chapter title at a noninitial edition-line number")
    adjacent = ap.add_mutually_exclusive_group()
    adjacent.add_argument("--end-of-handout", action="store_true",
                          help="omit outgoing page cues (the standalone default)")
    adjacent.add_argument("--has-next-reading-page", action="store_true",
                          help="allow an outgoing cue when assembling with a next reading page")
    ap.add_argument("--has-previous-reading-page", action="store_true",
                    help="allow an incoming cue when assembling with a previous reading page")
    args = ap.parse_args()

    if args.student and args.review:
        raise SystemExit("--student and --review are different documents; "
                         "render them separately.")
    if not (args.student or args.review):
        raise SystemExit(
            "Choose --student (printable one-page handout) or --review "
            "(teacher copy). They are separate documents by design: the review "
            "copy must never constrain the student page's layout or pacing."
        )

    page = json.loads(args.page.read_text(encoding="utf-8"))
    if problem := note_selection_problem(page):
        print(f"FAIL  [note-selection] {problem}")
        return 1
    font = register_font()
    pagesize = A4 if args.a4 else letter
    m = args.margin * inch
    fw, fh = pagesize[0] - 2 * m, pagesize[1] - 2 * m

    tier = page.get("tier", "novice")
    spec = TYPE.get(tier, TYPE["novice"])
    text_size = args.text_size if args.text_size else spec["target"]
    app_size = args.app_size if args.app_size else round(text_size * spec["app_ratio"], 1)
    is_list = page.get("kind") == "vocabulary-list"
    chapter_opener = args.chapter_opener or (
        page.get("line_number_origin") == "edition" and page.get("page") == 1)
    page_context = dict(
        has_previous_page=args.has_previous_reading_page,
        has_next_page=args.has_next_reading_page,
        chapter_opener=chapter_opener,
    )
    if is_list:
        story = build_list_story(page, font, fw, text_size, app_size, avail=fh, student=args.student)
    else:
        story = build_story(page, args.student, font, fw, text_size, app_size,
                            **page_context)
    used = measure(story, fw, fh)

    if args.review:
        # The review copy is a working document. It may run to as many pages as
        # the flag reasons need, and it takes no part in sizing the student
        # page: pacing is set by what a student can absorb, never by how much
        # commentary a teacher wants beside it. A small review-only adjustment
        # can prevent a nearly empty extra sheet without hiding any material.
        adjusted = None
        if not is_list and args.text_size is None and args.app_size is None:
            story, adjusted = fit_review_tail(
                page, story, used, font, fw, fh, text_size, spec,
                **page_context)
        doc = BaseDocTemplate(str(args.out), pagesize=pagesize,
                              leftMargin=m, rightMargin=m,
                              topMargin=m, bottomMargin=m,
                              title=page.get("citation", "Latin Reader") + " (review)")
        doc.addPageTemplates([PageTemplate(
            id="flow", frames=[Frame(m, m, fw, fh, id="body",
                                     leftPadding=0, rightPadding=0,
                                     topPadding=0, bottomPadding=0)])])
        args.out.parent.mkdir(parents=True, exist_ok=True)
        build_with_unicode_cmap(doc, story)
        print(f"Wrote {args.out} (review copy)")
        if adjusted is not None:
            print(f"Review text {adjusted:g}pt to keep the review details with the passage.")
        print("May run to several pages when the review needs the space.")
        return 0

    # A list paginates, so shrinking type to make it fit is pointless — it
    # would only make a multi-sheet glossary harder to read.
    if args.autofit and used > fh and not is_list:
        # Shrink toward the tier's minimum, never below it. Below the minimum
        # the page is legible only in principle; the right response then is a
        # shorter chunk, not smaller type.
        floor = spec["min"]
        while used > fh and text_size - 0.25 >= floor:
            text_size -= 0.25
            app_size = round(text_size * spec["app_ratio"], 1)
            story = build_story(page, args.student, font, fw, text_size, app_size,
                                **page_context)
            used = measure(story, fw, fh)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    doc = BaseDocTemplate(str(args.out), pagesize=pagesize,
                          leftMargin=m, rightMargin=m, topMargin=m, bottomMargin=m,
                          title=page.get("citation", "Latin Reader"))
    doc.addPageTemplates([PageTemplate(
        id="single", frames=[Frame(m, m, fw, fh, id="body",
                                   leftPadding=0, rightPadding=0,
                                   topPadding=0, bottomPadding=0)])])
    build_with_unicode_cmap(doc, story)

    pct = used / fh * 100
    if args.write_fill and not is_list:
        # Measured, not asserted. The checker will not lift the note cap on a
        # claim about how full a page is; it wants the renderer's own figure.
        page["fill_percent"] = round(pct)
        args.page.write_text(json.dumps(page, ensure_ascii=False, indent=2),
                             encoding="utf-8")
        print(f"Recorded fill_percent {round(pct)} in {args.page}")
    print(f"Wrote {args.out}")
    print(f"Type: text {text_size:g}pt / apparatus {app_size:g}pt "
          f"on {'A4' if args.a4 else 'US Letter'}")
    print(f"Fill: {used:.0f}pt of {fh:.0f}pt available ({pct:.0f}% of one page)")

    if is_list:
        from pypdf import PdfReader
        sheets = len(PdfReader(str(args.out)).pages)
        print(f"Wrote {args.out} (list, {sheets} sheet{'s' if sheets != 1 else ''})")
        return 0
    if used > fh:
        over = used - fh
        lines = len(page.get("lines", []))
        est = max(1, round(over / (text_size * 1.45)))
        print(f"\nOVERFLOW by {over:.0f}pt at {text_size:g}pt, the smallest type "
              f"tier '{tier}' allows.")
        print(f"Shorten the chunk by about {est} line(s) (currently {lines}) and "
              f"redraft. Do not set smaller type: below {spec['min']:g}pt the "
              f"page stops being readable on paper.")
        return 1
    if text_size < spec["target"]:
        print(f"Below tier target of {spec['target']:g}pt — the chunk is long "
              f"for this tier. A shorter one would print better.")

    # Headroom, reported in the currency the tier actually spends it in.
    # See references/tiers.md: novice buys glosses, reader buys lines,
    # scholar buys notes.
    spare = fh - used
    tier = page.get("tier", "novice")
    n_lines = max(1, len(page.get("lines", [])))
    n_vocab = max(1, len(page.get("vocabulary", [])))
    n_notes = max(1, len(page.get("notes", [])))

    per_line = used / n_lines
    per_vocab = (app_size * 1.28 * 2.2)   # a gloss runs ~2 wrapped lines
    per_note = (app_size * 1.28 * 3.4)    # a note runs ~3

    if tier == "reader":
        more = int(spare // per_line)
        unit, what = more, "more line(s) of text"
    elif tier == "scholar":
        more = int(spare // (per_note / 2))   # two columns
        unit, what = more, "more note(s), if the passage warrants them"
    else:
        more = int(spare // (per_vocab / 2))
        unit, what = more, "more vocabulary entr(y/ies)"

    if unit >= 2:
        print(f"\nHeadroom ({tier}): room for about {unit} {what}.")
        if tier == "novice":
            print("Lower the gloss threshold rather than adding lines or notes.")
        elif tier == "scholar":
            print("Leave it empty rather than padding the apparatus.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
