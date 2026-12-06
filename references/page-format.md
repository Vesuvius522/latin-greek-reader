# Page format

## Why JSON first

The draft is structured data, not prose, because a script can check structured data and cannot check prose. Rendering to a readable page happens at the end, once the checkable claims have been checked.

## Schema

```json
{
  "citation": "Caesar, Bellum Gallicum 1.1",
  "page": 1,
  "lines": [
    { "n": 1, "text": "Gallia est omnis divisa in partes tres, quarum unam incolunt Belgae," },
    { "n": 2, "text": "aliam Aquitani, tertiam qui ipsorum lingua Celtae, nostra Galli appellantur." }
  ],
  "vocabulary": [
    {
      "headword": "incolō",
      "principal_parts": "incolere, incoluī, ——",
      "pos": "verb",
      "gloss": "inhabit, dwell in",
      "forms_in_passage": ["incolunt"],
      "confidence": "high",
      "flag_reason": null
    }
  ],
  "notes": [
    {
      "line": 1,
      "anchor": "quarum",
      "construction": "partitive genitive with relative pronoun",
      "canonical": "partitive genitive",
      "text": "Genitive with unam: 'one of which.' The relative looks back to partes.",
      "confidence": "high",
      "flag_reason": null
    }
  ],
  "core_forms": ["est", "omnis", "partes", "quarum", "unam"],
  "skipped_non_core": [
    { "form": "Belgae", "reason": "proper noun, identified in notes" }
  ]
}
```


### Distinguish particles from participles

Write `"pos": "particle"` or `"pos": "participle"` when the distinction
helps the learner. Markdown, PDF and PDF glossaries print both terms in
full. If you write only `"part."`, the renderer cannot know which you
meant. This field labels the analysis you supply; the script does not
determine the word’s grammatical category.

### Optional full numbering in print

Use `"line_numbering": "all"` when every line or numbered source unit is
a reference point, as with biblical verses. It adds numbers in the existing
PDF gutter; a wrapped line still has only one number. The default
`"landmarks"` numbers only the first, every fifth, and shared dialogue lines.
Markdown already displays every number. The field does not renumber the draft,
change the cited edition, or insert numbers into the source.

### Prose taken from a numbered edition

For prose printed with line numbers that students need to cite, set
`"line_number_origin": "edition"` on every page in that chapter and copy the
edition's actual positive, consecutive numbers into the line `n` fields and
note anchors. An excerpt can start after 1. Preserve source text and line
breaks and identify the edition and range in the citation. The handout
renumberer leaves edition-numbered prose unchanged. Use `"line_numbering": "all"` if all
numbers should appear in print. For ordinary prose omit the origin (or use
`"handout"`); each chapter still starts at 1. Verse already uses edition
numbers. The option does not support discontinuous lacuna numbering within a
chapter: use a continuous selected range.

### Optional quoted verse within prose

For prose that quotes a poem, keep `"form": "prose"` and provide literal
`source_text` with one source row per quoted verse. Set
`"quoted_verse_source_lines": [4, 5, 6]` to identify those nonblank source
rows (counting from 1). This list is not made of handout note numbers or
verse citation numbers. Copy each selected verse into its own displayed row;
the surrounding prose can still wrap. Both renderers set the quotation apart.
For several handout pages in one chapter, give each page the same source and
the same indices, even when a page does not contain any quoted lines.

Select a source span without repeated identical copies of the whole page and
put the intended verse boundaries in the source before drafting. This is an
explicit instruction, not automatic verse detection. Page numbering, notes,
and the planner still use the prose rules. Give the actual literary citation
in the page heading or notes. For a passage entirely in verse, keep using
`"form": "verse"`.

### Optional dialogue speaker

On the first numbered line of a speaker's turn, add a separate single-line
`"speaker": "Ἀντιγόνη"` field alongside `n` and `text`. Both renderers print
the cue above that line without assigning it a verse or prose line number.
Keep the cue out of `text` and `source_text` when the edition records it
separately. Vocabulary and note anchors still refer to the spoken text.
Repeat a speaker only when the edition identifies a new turn or when an
excerpt starts mid-speech and needs orientation. Do not insert invented
labels or renumber a split verse to make space for one.

For two or more speakers sharing one verse, supply a `parts` array while
retaining the full spoken verse in `text`. When the previous speaker simply
continues into the first part of the shared line, and their cue already appears
on this page, leave `speaker` out of that first part. Give each subsequent
part its actual speaker. At the start of a page, identify the first speaker
for orientation. Both formats retain one number for the whole verse.

### Optional verse stanza heading

On the first numbered verse line after an edition's stanza boundary, add a
separate single-line `"stanza": "Strophe 1"` (or the edition's equivalent).
The heading prints above the line without a line number, in both formats and
both audiences. Do not insert it into `text` or `source_text`, or repeat it
merely because a stanza continues across a page. A stanza may begin
mid-sentence; keep the independent continuation cue. The verifier checks its
shape only, not its placement in the edition.

### Explain signs in the displayed edition

Preserve the source's unusual editorial signs as printed, and explain each
distinct sign in a brief, unobtrusive line note near its first use. Group
related signs if that is clearer. Check the selected edition's conventions;
for example, square brackets can mark supplied or deleted text depending on
the source. Say whether an underdot is an editorial mark of uncertain
reading, not punctuation by the original writer. Do not add a separate legend
or discuss alternative editions when a short reading note is enough.
Keep angle brackets as literal characters in the JSON; Markdown renders them
as visible editorial signs, not HTML tags. The PDF uses the same literal text.

### Optional editorial restorations

For a Latin or Greek documentary transcription that marks supplied letters in
square brackets (e.g. `op[to]` or `[σ]οῦ`), set `"editorial_brackets": true` on that
page. Lexical and anchor checks treat those letters as part of the same word.
Forms and anchors may keep their brackets. Leave the brackets in both
`source_text` and the displayed lines: fidelity checking is literal, and
rendering is unchanged. Do not use this for a notation in which brackets
mean deletion. The flag handles compact alphabetic supplies, not multiword supplements, nested brackets,
erasure signs, or numeric lacunae. It does not normalize editions or change
the raw-text planner or survey.

### Optional editorial expansions of abbreviations

If the edition uses parentheses to complete an abbreviation attached to
a visible word (e.g. `μεμετρή(μεθα)`), set `"editorial_expansions": true` on
edition-numbered prose with literal `source_text`. Keep the parentheses in
the source, printed lines and note anchors. The verifier reads the example
as one word, not two vocabulary entries. The first use can get a short note
explaining the expansion convention. The flag does not change the planner or
survey, or join across spaces, nested parentheses or unexpanded marks. A
standalone parenthesis like `(πυροῦ ἀρτάβας)` remains two words. Do not use
this flag when the parentheses contain ordinary comments rather than
letter completions for the edition.

### Diagram labels

When every occurrence of a literal label refers to the diagram, list the
exact labels used on that page, for instance
`"diagram_labels": ["ΑΒ", "Γ∠", "Γ∠ΚΖ"]`. Use the same exact spellings in
the planner/survey's repeated `--diagram-label` flags. Do not enter those
labels or fragments as glossary forms. Only analysis and vocabulary checks
ignore them; source lines, note anchors and the handout retain them. The
glyph ∠ can be part of a label or a label by itself in some digital Greek
editions. Do not assume the glyph marks an angle, or apply the option to
ordinary words or mathematical punctuation.

### Explain a core vocabulary exception

A familiar dictionary headword is not always recognizable in a particular
edition. If its local sense, historical spelling, or irregular inflection
needs a glossary entry at this tier, use the dictionary headword and list the
literal printed form in `forms_in_passage`. In the gloss, show how the two
connect; in `flag_reason`, give the concrete reason for glossing a core word.
A form already explained sufficiently in a note does not need a duplicate
gloss. A documented reason does not itself mean the reading is uncertain:
set `confidence` separately.

### `construction` and `canonical`

Give a short heading, either a bare label or a punctuated question. The
renderers add a period only when the heading has no ending punctuation.
The JSON label remains unchanged for the review checks.

These are two fields because they answer to two readers, and one field cannot
serve both.

`construction` names what *this note* teaches, and is compared string-for-string
across pages by `review_reader.py` to catch a note that re-explains something
already covered. So it has to be specific. "indirect statement after a
participle" and "indirect statement with three accusatives in agreement" are
different lessons and must not collide in that ledger.

`canonical` names the standing grammatical term the note instantiates, and must
match a row in `assets/<language>/constructions.tsv`. It is what the grammar
appendix indexes under, so it has to be general: one entry, *indirect
statement*, with its definition and every page that shows it.

`canonical` is optional. Plenty of notes teach something real that has no
standing definition — "the narrative changes to the first person" is a good
thing for a note to say and belongs in no grammar index. But a `canonical` that
is not in the table is always a mistake, and `verify_page.py` fails on it,
because it would silently drop out of the appendix.

Before the split, the *Gesta* reader could have a fine-grained ledger or a
usable appendix, not both: 104 labels produced a 3-entry appendix, and
coarsening them to canonical names would have made 15 terms each look like a
repeat. With the split it keeps all 104 labels and gets 29 appendix entries.

## Field conventions

**headword** — the dictionary form (macronized for Latin). Nouns: nominative singular. Verbs: first person singular present active indicative, or the deponent equivalent. Adjectives: masculine nominative singular.

**principal_parts** — the optional selected forms or conventional dictionary
parts beside the headword. In the default full style supply the remaining
dictionary parts as one comma-separated string, excluding the headword. Set
`"principal_parts_style": "selected"` when you supply only relevant forms, for
example `"principal_parts": "aorist: ἦλθον"`. If the headword and a short form
explanation suffice, use selected style and omit the parts field. For Novice
always explain irregular dictionary entries in a brief gloss or note; Reader
can choose the fuller or shorter treatment; Scholar needs the link only where
it aids recognition. Keep contextual English meanings distinct from the forms.

- **Latin:** present infinitive, perfect, supine or the dictionary's
  corresponding participial form. Include macrons. A deponent or
  semideponent with a dictionary's three-part entry can end after its
  participial perfect (for example, `sequor` + `sequī, secūtus sum`).
- **Greek:** future, aorist, perfect active, perfect middle/passive, aorist
  passive. Use dialect-appropriate forms or identify the dictionary convention
  where it matters for the passage.
- Put attested alternatives for the same slot together with `/` instead of
  commas. Use `——` for a part the dictionary identifies as absent or not
  applicable. Use `?` plus a `check-form` flag and reason for an unresolved
  part. Review output retains `?`; student output displays a dash for the
  same slot. Never invent a form to fill a slot or print an array of dashes
  when you can simply show the one helpful stem. Dashes have no legend.

For nouns the field holds the genitive and gender instead; for adjectives it
holds remaining nominative forms. Omit it for indeclinables. The verifier can
flag missing slots, not establish whether any individual form is correct.

**pos** — one of: noun, verb, adjective, adverb, pronoun, preposition, conjunction, interjection, particle.

**gloss** — the contextual sense first, then at most two more. Semicolons separate senses that differ in kind; commas separate near-synonyms. Keep it under about ten words. A student reading a gloss should be able to drop it into the sentence and keep moving.

**forms_in_passage** — every inflected form of this headword appearing in the chunk, spelled exactly as the passage spells them. The checker matches these against the text, so this field is what makes the whole verification possible. Get it right.

**source** — for scholar notes claiming something about the scholarly record: who says so. Required unless the note is flagged `check-claim`.

**confidence** — `high`, or one of the flag values below.

**flag_reason** — required whenever confidence isn't `high`. One clause, specific.

### Confidence values

| Value | Use when |
|---|---|
| `high` | No live doubt. |
| `check-sense` | The word has multiple plausible senses here and you picked one. |
| `check-form` | The form is ambiguous, syncopated, or you're unsure of the parse. |
| `check-macron` | Headword vowel length uncertain, or macron table disagrees. |
| `check-claim` | (notes only) The grammatical claim is one you're not certain of. |

Flags are the point of the review step, not a failure of it. Use them.

## Accounting for every word

The checker has no parser, so it cannot tell that `partes` is an inflection of core `pars`. It therefore requires every word in the passage to be accounted for exactly one way. A token whose spelling happens to match a core lemma passes automatically; everything else needs a positive claim.

**core_forms** — a flat list of surface forms that inflect a core-list lemma. `["est", "partes", "appellantur"]`. This is bookkeeping, and the bookkeeping is the check: a word escapes glossing only because someone claimed the student knows it.

**skipped_non_core** — non-core words deliberately left unglossed, each with a reason. This forces the omission to be deliberate. Common legitimate reasons:

- proper noun a student can pass over
- form so transparent from a core word that a gloss would insult them (`bellum` → `bellicus`)
- already glossed on an earlier page of the same reader and repeated here within a few lines

"Seemed unimportant" is not a reason. If it's in the passage the student has to read it.

A word may not appear in more than one of these three places. If you glossed it, don't also declare it known.

## Worked example of a good and a bad entry

**Bad:**
```json
{ "headword": "pars", "gloss": "part, portion, piece, share, party, faction, role, direction, side", "confidence": "high" }
```
Nine senses, no principal parts, and `pars` is core vocabulary — it shouldn't be here at all. The checker will reject it.

**Good:**
```json
{
  "headword": "obses",
  "principal_parts": "obsidis, m./f.",
  "pos": "noun",
  "gloss": "hostage",
  "forms_in_passage": ["obsides"],
  "confidence": "high",
  "flag_reason": null
}
```
One sense, because the word has one. Principal parts a student can use to recognize it next time.

**Good, flagged:**
```json
{
  "headword": "virtūs",
  "principal_parts": "virtūtis, f.",
  "pos": "noun",
  "gloss": "courage; manliness; excellence",
  "forms_in_passage": ["virtute"],
  "confidence": "check-sense",
  "flag_reason": "Caesar often means military courage specifically; teacher may prefer to narrow this."
}
```

## Line numbering across pages

Draft each page numbering its lines from 1, then renumber the sequence before
assembly:

```bash
python scripts/number_lines.py work/p*.json --in-place
```

Numbering runs **continuously through a chapter** and restarts at 1 where the
chapter does. Set `"chapter"` on each page to mark the boundaries; pages without
it are treated as one continuous chapter.

Per-page numbering is right for a single sheet and wrong for a reader. In a
three-page handout there are three line 3s, and a note keyed to "line 3" stops
saying which one. Continuous numbering is also how anyone citing the text will
refer to it.

The pass shifts note references by the same amount, so a note that pointed at
its line still points at it. `build_reader.py` checks that numbering continues
across pages and restarts only at a chapter change.

Set `chapter_title` alongside `chapter` for the label printed at the head of a
chapter's first page; without it the opener reads "Chapter 2".

Give each chapter its own `source_text`. Contiguity is checked per chapter, so a
reader spanning several chapters compares each group of pages against the text it
was cut from rather than against the first page's.

**notes_considered** — optional list of objects for candidates considered but
not selected, not a list of strings. Each object has a positive integer
`line`, nonempty text `construction`, an integer `severity` from 1 to 4, and
optionally `covered_by` (the positive integer line number of a note that
addresses it anyway). For example:
`{"line": 2, "construction": "vowel spelling", "severity": 3, "covered_by": 1}`.
Omit the field or use an empty list when there is no ledger. This records a
real selection rather than a first-come list. See `references/grammar-notes.md`.

Anchors are tokenised with the same pattern as the lines. They have to be: an
earlier version split anchors on `\w+` while lines used the shared word pattern,
so an elided Greek word never matched — `δι’` in the anchor became `δι` while
the line kept the apostrophe and restored `διά`, and the anchor was rejected as
absent from the line it had been quoted from. An anchor consisting only of a
printed mark (for example, the documentary half sign 𐅵) must quote that
mark exactly on the line it cites.

## Text fidelity and page breaks

**source_text** — the passage the chunk was cut from, verbatim. Optional but
supply it whenever the text came from somewhere. The checker joins the lines and
requires them to reproduce a contiguous span of it, which catches dropped
clauses, typos introduced while laying out lines, stray macrons in the running
text, and above all silent repunctuation.

Two limits worth knowing. If `source_text` is omitted, nothing is checked. And
if it is filled in from the already-edited lines, the check passes trivially —
it compares the page against what you say the source is, not against the author.
Paste it from the edition.

**Never add a full stop to make a chunk break cleanly.** Prefer a sentence
boundary. Mark carry-over only when it tells readers where to continue. Both continuation flags are derived automatically — `continues_to_next`
from the final line's punctuation, `continues_from_previous` from where the chunk
sits inside `source_text` — and the renderer prints:

- `… continued from the previous page` above the text
- `the sentence continues on the next page →` below it

The assembled PDF can refer to neighboring reading pages. The standalone
PDF never points to unprovided pages; the assembled PDF omits the incoming
cue on the first reading page and the outgoing cue on the last. Standalone Markdown labels a break only if the
sentence actually continues in the supplied source. It does not assume other
pages are available and omits such cues if the exact word-bounded passage
cannot be located unambiguously in `source_text`. Do not add an end-of-excerpt
announcement for its own sake.

A student who cannot find the main verb needs to know it is overleaf. Without
the marker they conclude they have misparsed, which is the exact failure the
page exists to prevent. You may set either flag explicitly, but the checker will
reject setting one to false when the text says otherwise.

## Optional matter

Three list pages can be assembled around the reader, all opt-in:

```bash
python scripts/build_reader.py work/p*.json --out output/reader.pdf --student \\
    --front-matter work/final/front-matter.json \\
    --glossary     work/final/glossary.json \\
    --appendix     work/appendix.json
```

Front matter goes before page 1, glossary and appendix after the last page, in
that order. Omit any or all of them: a short handout wants none, and the default
build produces the reader pages alone.

`front-matter.json` and `glossary.json` come from `apply_vocab_policy.py`;
`appendix.json` from `review_reader.py --emit-index`.

## Rendered output

`render_page.py` produces Markdown with three sections in order: numbered text, vocabulary in a two-column table, notes in a two-column table keyed by line. Flagged entries carry a marker so the reviewing teacher can find them at a glance. The marker is stripped from the student version.

### Words printed across two source lines

When the edition actually divides a single word with a line-end hyphen or editorial en dash, set
`join_next_word: true` on the first of the two source lines, keeping both lines verbatim.
Use it in verse or with `"line_number_origin": "edition"` on numbered prose
with a literal `source_text`, not for house line wraps. Keep both pieces on
the same handout page. Use the joined spelling in
`forms_in_passage`; keep note anchors in the literal printed spelling. Add a
short first-use note if students may not recognize the convention. This setting
never edits the printed text or guesses whether an unmarked hyphen joins a word.
If the edition supplies letters at the split (e.g. `π[α]–` followed by
`[ρ]εχομένους`), use both flags: `join_next_word` and `editorial_brackets`.
The vocabulary can then cite the joined `παρεχομένους` while the handout keeps
the two printed pieces. This does not join across multiword supplies or gaps.
If planning and surveying need a joined form, keep a separate, documented
analysis-only copy (join the word onto its first line; retain both source lines).
