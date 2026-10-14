# Options

Everything this skill can be told to do, in one place. Written for an assistant
meeting the package cold: read this before deciding you need to open the other
references, and open them only for the setting you are actually changing.

---

## The three settings that matter

Almost every decision follows from these. Set them first.

| Setting | Values | Sets |
|---|---|---|
| `tier` | `novice`, `reader`, `scholar` | who is reading; drives everything below |
| `period` | Latin: `preclassical`, `classical`, `late`, `medieval`, `renaissance`, `contemporary`; Greek: `attic`, `koine`, `ionic`, `homeric` | spelling profile and core vocabulary lists |
| `assumes` | list of files | overrides the vocabulary the student is credited with |
| `language` | `latin` (default), `greek` | selects `assets/<language>/` throughout |
| `form` | `prose` (default), `verse` | line breaks belong to the poet: numbering, anchors and chunk size all change |

`tier` and `period` go in the page JSON, or on the command line as `--tier` and
`--period`.

### tier

| | `novice` | `reader` | `scholar` |
|---|---|---|---|
| Who | finished a grammar course, starting continuous text | reads prose, meeting idiom and style | reads for content, wants apparatus |
| Lines per page | 5–8 | 10–15 | 12–14 |
| Notes per page | 3–5 | 4–8 | 6–12 |
| Note length | ≤25 words | ≤40 | unlimited |
| Type target | 15pt | 13pt | 13pt |
| Core lists assumed known | classical only | the period's | all of them |
| Spare room on the sheet goes to | vocabulary | more text | more notes, if warranted |
| Source-language and textual notes | forbidden | where it changes the Latin | yes |

`novice` was called `bridge` before; the old name still works.

`novice` keeps the classical list on a medieval text on purpose — a novice's
vocabulary comes from a classical grammar sequence whatever they are reading
now. Override with `assumes` when that is wrong.

### period

| Period | Orthography | Core lists |
|---|---|---|
| `preclassical` | `archaic` (spelling only, not morphology) | DCC + preclassical core |
| `classical` | `classical` | DCC + classical core |
| `late` | `medieval` | DCC + CMS |
| `medieval` | `medieval` | DCC + CMS |
| `renaissance` | `classical` — humanist Latin is classicising | DCC + classical core |
| `contemporary` | `classical` | DCC + classical + contemporary cores |
| `attic` | `attic` | DCC Greek + Attic core |
| `koine` | `koine` | DCC Greek + Koine core |
| `ionic` | `ionic` | DCC Greek + Ionic + Attic cores |
| `homeric` | `homeric` | DCC Greek + Homeric core |

These are `reader` defaults. `novice` uses the language’s DCC baseline; `scholar` stacks the available cores for that language. `assumes` overrides those choices.

Setting `--orthography` or `--core-list` directly overrides the period.

---

## Scripts, in the order you use them

| Script | Does | Needs |
|---|---|---|
| `plan_chunks.py` | measures difficulty, recommends lines per page | stdlib |
| `survey_vocab.py` | builds the Phase 0 vocabulary worksheet for a whole work | stdlib |
| `check_vocab.py` | checks a master vocabulary against the core lists | stdlib |
| `verify_page.py` | checks one drafted page | stdlib |
| `number_lines.py` | renumbers lines continuously per chapter | stdlib |
| `review_reader.py` | cross-page: repeated constructions, gloss consistency, grammar appendix | stdlib |
| `apply_vocab_policy.py` | caps repeated glosses, writes the glossary | stdlib |
| `render_page.py` | one page as Markdown | stdlib |
| `render_pdf.py` | one page as print-ready PDF | `reportlab` |
| `build_reader.py` | assembles and merges a multi-page reader | `pypdf` |
| `measure_saturation.py` | how fast new vocabulary falls off | stdlib |
| `import_cms_list.py` | converts the CMS medieval vocabulary PDF | `pdftotext` |

Workflow: **plan → draft → verify → number → review → policy → render → build.**
The last four only matter past a couple of pages.

---

## Page JSON fields

Required: `citation`, `page`, `tier`, `lines`, `vocabulary`, `notes`,
`core_forms`, `skipped_non_core`.

Worth setting: `period`, `chapter`, `chapter_title`, `source_text`,
`vocab_order`, `assumes`.

- `source_text` — the passage the page was cut from, verbatim. Enables the check
  that catches silent repunctuation, dropped clauses and typos. Supply it.
- `vocab_order` — `occurrence` (reading order) or `alphabetical` (look-up order).
- `chapter` + `chapter_title` — line numbering restarts per chapter, and the
  first page of each gets a heading.

Confidence on each entry: `high`, `check-sense`, `check-form`, `check-macron`,
`check-claim`. Anything but `high` needs a `flag_reason`.

---

## Vocabulary policy

`apply_vocab_policy.py`, for readers past a few pages.

| Flag | Default | Effect |
|---|---|---|
| `--cap` | 3 | times a word is glossed before it drops to the glossary |
| `--decay` | 30 | pages of absence after which tapering restarts |
| `--front-threshold` | off | pages a word must appear on to reach a front-matter list |
| `--full-glossary` | off | list every word glossed, not only those met unaided |

Front matter is off by default: it duplicates the glossary, and once decay was
measured from appearances rather than glosses it saved only about two glosses a
page. The glossary holds exactly the words a student can meet with no gloss on
the page, so the rule they need is *if it is not glossed here, it is in the back*.

A `°` after a headword means the next appearance will have none.

---

## What gets checked

`verify_page.py`, per page: every glossed form occurs in the text; no core word
glossed without a reason; every word accounted for; note anchors on the line
they cite; headwords ordered and unduplicated; tier limits on note count, length
and register; line numbers consecutive; text matches `source_text`.

`build_reader.py`, across pages: contiguity, page sequence, one tier throughout,
matched carry-over markers, numbering continuous per chapter, under-filled pages.

`review_reader.py`: constructions explained too often, glosses that differ
between pages, canonical names not in `assets/<language>/constructions.tsv`. Specific `construction` labels track repeated lessons; optional `canonical` labels group them in the grammar appendix.

**Not checked, ever:** whether a gloss carries the right sense, whether the
morphology is right, whether a note is true. Those need a Latinist, and the
fresh-eyes pass in `SKILL.md` is where they belong.

---

## Where to read further

| Question | File |
|---|---|
| what the tiers mean | `references/tiers.md` |
| non-classical spelling | `references/orthography.md` |
| core lists, and swapping them | `references/vocabulary-lists.md` |
| glossing across a long reader | `references/vocabulary-policy.md` |
| repeated notes, the appendix | `references/cross-page-review.md` |
| page layout, fonts, printing | `references/printing.md` |
| the JSON schema | `references/page-format.md` |
| which constructions to flag | `references/grammar-notes.md` |
| choosing a passage | `references/choosing-texts.md` |
| poetry | `references/verse.md` |
| Greek | `references/greek.md` |
| coverage, and how to improve it | `references/coverage.md` |
| a book-length project | `references/book-length-projects.md` |
| where the data comes from | `references/data-sources.md` |
