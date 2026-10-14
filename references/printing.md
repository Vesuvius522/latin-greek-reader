# Printing

The deliverable is a sheet of paper a student sets beside them. That constrains
things a screen doesn't, and two of the constraints are easy to get wrong.

## Two columns are not decoration

Vocabulary and notes are set in two columns. A single-column list of twenty
glosses runs off the sheet; the same list in two columns fits with room to
spare. Printed readers have always done this, for this reason.

Entries fill the left column first, then the right, so the list still reads in
order. The split point is chosen by measured height, not entry count, so a few
long entries don't leave one column stranded.

Each column is stacked independently. The obvious implementation — one table
row per pair of entries — looks fine until entries differ in height: a table row
is as tall as its tallest cell, so a one-line gloss opposite a three-line one
gets padded out to three lines. That produces ragged gaps down the page which
look random because they are: they encode the length of whatever happens to sit
opposite. Stacking each column on its own removes them.

## Typographic conventions

**Line numbers every fifth line, plus the first.** Numbering every line builds a
distracting column of its own, and a note keyed to line 7 is no harder to find
when only 5 is printed. Marking note-anchored lines as well was tried and
abandoned — it produced sequences like 1, 5, 6, 7, 9 that read as noise.

**Hanging indents in the apparatus.** The headword sits proud of its own wrapped
gloss, so it stays findable when an entry runs to three lines. Without this a
long entry reads as a paragraph and the alphabetical or occurrence ordering
stops paying for itself.

**Rules carry the structure.** A heavier rule (0.9pt) separates text from
apparatus; hairlines (0.4pt) divide the apparatus internally, and a very light
vertical rule sits between the two columns. All one weight and the page reads as
a single undifferentiated column.

**Running head.** Citation left, page number right. A multi-page handout that
gets shuffled cannot otherwise be put back together.

**Widow control.** The column splitter balances by measured height but will not
leave fewer than two entries in either column; a lone entry at the head of the
right column reads as a mistake.

## Chapter openers

The first page of a chapter carries a centred label above the text, set larger
than the running head and separated by its own rule.

Without it a new chapter is announced only by the citation in the running head,
which is small, and by line numbers restarting at 1 — both easy to read past. A
student who misses both takes the opening sentence of a new chapter as a
continuation of the last one, which is exactly the misreading the format exists
to prevent.

No new field is needed to detect it: numbering restarts at 1 only at a chapter
break, so a page whose first line is 1 and which carries a `chapter` value is
opening one. Set `chapter_title` for a human label — "John 2" rather than
"Chapter 2" — and it will be used instead.

## Long lists

Glossaries and appendices are broken into sheet-sized blocks by
`build_list_story`, which fits each block by measuring the real table and
binary-searching the largest prefix that fits.

Estimating from the sum of entry heights was tried and failed twice. The
two-column layout is a table with a single row, and a one-row table cannot
split: when it does not fit it moves whole to the next sheet, leaving the first
blank under its heading. The estimate has to be right to within a few points,
and it was not — first because it ignored the spacing between flowables, then
because `two_column` splits where the running height passes halfway, so the left
column can come out taller than half. Measuring the assembled table removes both
problems.

Autofit does not apply to list pages. Shrinking type to avoid a second sheet
makes a multi-sheet glossary harder to read for no gain.

## Vocabulary order

Set `"vocab_order"` in the page JSON to `alphabetical` or `occurrence`.

**Alphabetical** is what printed readers use. It serves the student who has
stalled on a word and wants to look it up.

**Occurrence** follows the direction of reading, so a student working line by
line meets each gloss at the point they need it and never scans at all. It suits
the novice tier especially, where stalling is the thing the page exists to
prevent.

The checker enforces whichever is declared. A list that is nearly ordered is
worse than either, because it invites scanning and then defeats it.

## The typeface

**Cardo**, bundled in `assets/fonts/`, by David J. Perry — a Renaissance-style
face designed for classicists and medievalists, under the SIL Open Font License.
It is bundled rather than assumed because the skill may run with no network, and
because the fallbacks are silently worse.

Chosen for three reasons: it sets Latin as a text face rather than a Times
clone; it carries full polytonic Greek in all three weights, so a Greek reader
needs no second font; and it has breves as well as macrons, which matters if
prosody is ever marked. `render_pdf.py` falls back to Liberation Serif and then
DejaVu Serif, verifying macron coverage before trusting any of them.

## Macrons will silently vanish in the wrong font

ReportLab's built-in Type 1 fonts use WinAnsi encoding, which has no macron
characters. Set a Latin reader in Times-Roman and every `ā ē ī ō ū` disappears
without an error — fatal for a page whose job includes vowel quantity.

`render_pdf.py` registers a Unicode TrueType face instead (Liberation Serif,
falling back to DejaVu Serif) and exits with a clear message if neither is
installed. Liberation Serif is preferred: it is metrically compatible with
Times New Roman, so it looks like a classical text and sets compactly.

If you port this renderer anywhere, check macrons in the output before
trusting it. The failure is invisible.

## Fitting one page

```bash
python scripts/render_pdf.py work/page-1.json --out output/page-1.pdf --student --autofit
```

The script measures total flowable height against the printable area and
reports the fill percentage. Overflow is otherwise silent — you find out when
a student is holding two sheets with the notes on the wrong one.

- **Overflow**: exits non-zero, states the overflow in points, and estimates
  how many lines to cut. Rerun with `--autofit` or shorten the chunk.
- **Headroom**: estimates how many more lines would still fit, apparatus
  included. Useful when deciding where to break the next page.

`--autofit` sets the page at its **tier's target size** and shrinks toward the
tier's minimum only if the page would otherwise overflow. It does not grow type
to fill the sheet.

| Tier | Target | Minimum |
|---|---|---|
| `novice` | 14pt | 12pt |
| `reader` | 13pt | 11pt |
| `scholar` | 13pt | 11.5pt |

Growing type until the sheet is full sounds like the obvious behaviour and is
wrong: it consumes exactly the space the tier is supposed to spend on content.
A novice page inflated to 16pt has no room left for the extra glosses that tier
wants, so the type-fitting and the slack policy quietly fight each other. Aiming
at a fixed target keeps leftover space available as leftover space.

Below the minimum, the answer is a shorter chunk, not smaller type. The renderer
refuses to go there and says how many lines to cut.

## Options

| Flag | Effect |
|---|---|
| `--student` | strips review flags for the classroom version |
| `--autofit` | largest type that fits one page (recommended) |
| `--a4` | A4 instead of US Letter |
| `--margin` | inches, default 0.6 |
| `--text-size` / `--app-size` | starting sizes; autofit searches from here |

## Also considered

The review copy prints `notes_considered` in its own band, sorted by severity,
after the notes, under a line explaining what the bracketed figure means. The
student copy prints none of it.

A teacher can disagree with a selection they can see and cannot disagree with an
absence, so recording the rejected candidates is worth nothing if they stay in
the JSON.

## Two versions, always

Render both. The teacher copy carries `[!]` markers and flag reasons; the
student copy is clean. Print the student copy; keep the teacher copy for the
review pass. Handing students the flagged version tells them which parts of
their reader are uncertain, which is not information they can use.
