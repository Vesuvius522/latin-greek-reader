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


### `construction` and `canonical`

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

**headword** — the dictionary form, macronized. Nouns: nominative singular. Verbs: first person singular present active indicative, or the deponent equivalent. Adjectives: masculine nominative singular.

**principal_parts** — the full set, macronized, comma-separated. Use `——` for parts that don't exist (no supine for `incolō`). Nouns take genitive and gender instead: `pars, partis, f.`. Adjectives take the remaining nominative forms: `-a, -um` or `-is, -e`. Omit the field entirely for indeclinables.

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

**notes_considered** — candidates enumerated and not selected, each with a
`line`, a `construction` and a `severity` from 1 to 4, and optionally `covered_by`
naming the line of a note that addresses it anyway. Optional as a whole, and the
record of a real selection rather than a first-come list. See
`references/grammar-notes.md`.

Anchors are tokenised with the same pattern as the lines. They have to be: an
earlier version split anchors on `\w+` while lines used the shared word pattern,
so an elided Greek word never matched — `δι’` in the anchor became `δι` while
the line kept the apostrophe and restored `διά`, and the anchor was rejected as
absent from the line it had been quoted from.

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

**Never add a full stop to make a chunk break cleanly.** A chunk that stops
mid-sentence should either move its break to a sentence boundary or say so on
the page. Both continuation flags are derived automatically — `continues_to_next`
from the final line's punctuation, `continues_from_previous` from where the chunk
sits inside `source_text` — and the renderer prints:

- `… continued from the previous page` above the text
- `the sentence continues on the next page →` below it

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
