---
name: latin-greek-reader
license: MIT; third-party assets retain separate terms (see THIRD_PARTY_NOTICES.md)
description: Turn raw Latin or ancient Greek text into a student-facing reader page in the Pharr format — passage on top, glosses for uncommon vocabulary in the middle, grammar notes at the bottom. Use this skill whenever the user supplies Latin or Greek and wants a reader, commentary, running vocabulary, glossed passage, annotated text, student edition, or classroom handout — and also when they ask for "notes on" or "vocab for" a passage, or mention Steadman, Pharr format, DCC core vocabulary, or facing vocabulary, even if they don't use the word "reader." Handles classical, late, medieval, Renaissance and contemporary Latin, and Attic, Koine, Ionic, Homeric and learned Byzantine Greek, in prose or verse.
---

# Latin and Greek Reader

Build a single-page reader for a Latin or ancient Greek passage: the text at the top, glosses for the words a student won't know in the middle, grammar notes at the bottom. Modeled on the Pharr format used by Clyde Pharr and Geoffrey Steadman.

The audience is a student who has finished a grammar sequence and is starting on continuous texts. They know the high-frequency vocabulary. They do not yet read long periodic sentences fluently, and they lose momentum every time they reach for a dictionary. The page exists so they don't have to.

## Before starting

If the passage is not classical Latin, set `"period"` on the page — `medieval`, `late`, `renaissance`, `preclassical`. It selects the spelling profile and the core vocabulary lists together, which are almost always chosen as a pair and fail silently when only one is set. See `references/vocabulary-lists.md`, and `references/orthography.md` for the spelling side alone.

Set `"language": "greek"` for Greek, and use `period` values `attic`, `koine`, `ionic`, or `homeric`; for learned Byzantine Greek use `medieval`, which starts with Attic matching and vocabulary. Read `references/greek.md`.

For an early modern Greek source use `period: renaissance`; for a later Greek source use `period: contemporary`. These select Greek spelling matching, not a period-specific or regional lexicon. Preserve the source spelling, consult a dictionary appropriate to the passage and its register, and check what vocabulary these learners actually know. Do not assume that an ancient principal-parts entry describes a later verb. Mark unverified slots for review rather than inventing forms. Latin also supports `period: contemporary`, with a separate Latin supplement.

Run commands from the skill folder (or use absolute script paths), keeping drafts and outputs in the task workspace. Check that `assets/latin/dcc_core_latin.tsv` exists for Latin, or `assets/greek/dcc_core_greek.tsv` for Greek. If it doesn't, stop and tell the user — the skill cannot decide what counts as "unusual vocabulary" without a core list, and guessing produces a page that glosses words students already know while skipping ones they don't. `references/data-sources.md` says where to get the file and what attribution it carries.

`assets/macrons.txt` is optional but improves headword accuracy. Same reference file covers it.

## Workflow

Five phases (0–4). Don't collapse them — the separation is what makes the output checkable.

### Phase 0 — Pick the tier

Ask who is reading, not what the text is. `references/tiers.md` defines three
tiers and governs gloss scope, what a note may say, and how much text goes on a
page. Default to `novice`. Record it as `"tier"` in the page JSON.

A hard text never promotes the reader; it shortens the chunk.

For book-length projects, first read `references/book-length-projects.md`: source the complete project from one edition, run `survey_vocab.py`, and validate the master vocabulary with `check_vocab.py` before drafting. Both tools accept `--language`, `--period`, and `--tier`.

### Phase 1 — Segment

Size the chunk against the text rather than guessing:

```bash
python scripts/plan_chunks.py passage.txt --tier novice
```

For a dialogue with printed speaker labels, pass each exact label to the planner and vocabulary survey (for example, `--speaker-label be. --speaker-label gu.`). This excludes only line-leading labels from analysis. Keep all labels in the source and the handout; in draft coverage, account for them as speaker cues, not vocabulary.

When two speakers share one metrical verse, keep its one edition number and full `text` row. Add ordered `parts` with a `speaker` and the exact portion of `text` for each turn, instead of setting a separate row-level `speaker`. Check the division against the edition and never send half a verse to the next page.

When a prose passage quotes verse, preserve the poet's lines from the cited
edition even if the surrounding prose reflows. Keep the page in prose mode
and use `quoted_verse_source_lines` as described in `references/page-format.md`.
Do not treat the full page as verse or infer a break you cannot verify.

For a passage with uppercase diagram labels, pass each exact label to the planner and survey (for example, `--diagram-label ΑΒ --diagram-label Γ`). Do this only when every exact occurrence in the input is a label. Keep all labels in the source and handout. Use the same exact declarations in the page’s `diagram_labels` list rather than entering labels or their fragments as vocabulary. This includes labels like `Γ∠` where a digital edition includes the angle-shaped glyph. Explain unfamiliar diagram notation unobtrusively at first use. Run the survey separately on passages that use a different label set.

When an exact inline citation is distorting the metrics, pass it to both
analysis tools as `--inline-reference "Rom. I"`. Use this only when every
exact match is a citation. The abbreviation stays in the source and handout:
account for non-vocabulary tokens in `skipped_non_core` and expand an unfamiliar
abbreviation in a short line note.

It measures lexical load, subordination density, and sentence length, then
recommends lines per page for that tier. Treat the figure as a starting point,
not a constant: it is averaged over the whole passage, and a dense stretch needs
fewer lines than an easy one. `build_reader.py` reports pages that come out
under-filled as a result.

At `novice` it also reports which measure is making a passage demanding, which
decides whether the answer is more glossing or a different passage. See
`references/choosing-texts.md`. Prose can break at sentence
boundaries; verse breaks at line numbers.

Number the lines from 1 within each chunk. Notes refer to these numbers.

Break at sentence boundaries wherever possible. Where a sentence must span two pages, leave its punctuation exactly as the author wrote it and let the renderer mark the carry-over — never add a full stop to tidy the break. Record the passage in `source_text` so the checker can verify the lines still reproduce it.

Handle one chunk at a time, all the way through Phase 4, before starting the next. A reader is a sequence of pages, not one long document.

Give every page in a chapter the **same** `source_text` — that whole chapter, not its own page slice. For an unchaptered handout, use the whole passage on every page. The assembler checks contiguity separately within each `chapter`.

### Phase 2 — Draft

Produce a structured draft as JSON at `work/page-N.json`. `references/page-format.md` gives the schema and the entry conventions — read it before writing the first page.

Every word in the passage must be accounted for: glossed, declared an inflection of a core lemma, or deliberately skipped with a reason. `references/page-format.md` explains the three fields. This is tedious and it is the point — it is what stops a hard word from quietly falling through.

Selection rule for vocabulary: gloss every word **not** in the active core lists selected by language, tier, period, and any explicit `assumes` override. A core headword can still need a gloss: its sense may be unusual here, or an unfamiliar spelling or inflection may hide the connection to the dictionary. Keep the printed form, show the relevant bridge, and give a specific `flag_reason` for the exception. If an existing note supplies all the help this tier needs, do not repeat it in the glossary. Skip proper nouns unless the reference is one a student plausibly won't place, in which case identify it rather than defining it.

Enumerate every note opportunity on the page before writing any, rate each by how badly a reader is stuck without it, and select downward — see `references/grammar-notes.md`. Taking them in reading order until the cap runs out gives the first notes, not the best ones.

Use the dictionary headword and the parts that help a reader derive the
actual form, not a full array of placeholders. For Novice, always show or
explain irregular entries and identify the printed form, its stem or ending,
and how it connects to the headword. Reader may use a full or abbreviated entry.
Scholar needs only the potentially obscure connection. Use the full conventional
list when useful; for sparse or dialect-specific forms use the selected style in
`references/page-format.md` and label the attested form. Keep the contextual
English sense separate from the dictionary forms. Do not invent forms or turn
unverified parts into proven absences. Use a dash for a known missing slot and a
question mark with a review reason for an unverified slot; student output renders
the latter as a dash. Do not add a dash legend or pad an entry with empty slots.

Selection rule for notes: `references/grammar-notes.md` lists the constructions worth flagging and shows what a good note looks like. The tier sets how many notes and how long each may run — at `novice`, three to five notes of one sentence each. Past that the page stops being a text with help and becomes a commentary the student reads instead of the Latin.

At `novice`, notes stay on the source language in front of the student: no cross-language comparison, no discussion of competing readings or scholarly disagreement. An unusual editorial sign already on the page is part of what the student needs to read. Preserve it and explain its function in this edition once, in a short line note near its first use. Don't turn a necessary explanation into a discussion of other versions.

Mark uncertainty honestly as you go, using the confidence fields in the schema. A page with six flagged entries is more useful than a page that sounds certain and is wrong in six places — the teacher can check six flags in a minute, but has no way to find six confident errors short of reading everything.

### Phase 3 — Verify

Run the checker:

```bash
python scripts/verify_page.py work/page-N.json
```

It tests the things that have right answers: that every glossed form actually occurs in the passage, that no core-list word got glossed, that every word is accounted for, that note line numbers point at lines containing what the note discusses, that headwords are alphabetized and unduplicated, that macrons match the macron table when one is available, and that the page obeys its tier's limits on note count, note length, and register.

Fix what it reports and rerun until it passes. These are mechanical errors and there is no reason to ship them.

**What the checker cannot tell you** — and what you must not assume it has covered:

- whether a gloss gives the right sense for this context
- whether a morphological identification is correct
- whether a grammar note's explanation is true

Those need judgment, which is Phase 4.

### Phase 4 — Review with fresh eyes, then hand off

Reread the finished page **against the source text only**, not against your reasoning from Phase 2. Working from your own earlier reasoning produces agreement; working from the artifact produces evaluation. Ask:

- Does each gloss fit *this* sentence? A word with five dictionary senses probably got the first one. Check it against the syntax around it.
- Does each note describe what is actually on the line? Verify the claim, not the plausibility of the claim. Check that unusual editorial signs are explained and hard-to-recognize forms are linked to their dictionary entries.
- Do the vocabulary section and the notes contradict each other? If a note calls a phrase an ablative absolute, do the glossed forms it names parse as ablative? If a gloss gives a transitive sense, does the sentence supply an object? Contradictions between the two halves of the page are cheap to look for and reliably indicate a real error.
- Is anything missing that a stuck student would need?

Raise confidence flags where this pass finds problems. Lower them only when you have a specific reason, not because the entry has now been looked at twice.

Then render. These are two separate documents and must stay that way:

```bash
python scripts/render_pdf.py work/page-N.json --out output/page-N.pdf --student --autofit
python scripts/render_pdf.py work/page-N.json --out output/page-N-review.pdf --review
```

The **student** page is the deliverable: one sheet, clean, `--autofit` sizing
type as large as will fit. The **review** copy carries `[!]` markers and flag
reasons and may run to as many pages as it needs. For a near fit, the default
review layout can use slightly smaller type to keep review-only material from
stranding a separate sheet. This does not affect the student copy.

For a reader of more than a few pages, renumber the lines so they run
continuously through each chapter rather than restarting on every sheet:

```bash
python scripts/number_lines.py work/p*.json --in-place
```

If the teacher is citing the edition's own numbered prose lines, set
`line_number_origin: edition` and retain the lines and their numbers on every
page of that chapter. Cite the numbered source range. The renumberer leaves
those pages alone, as it does verse.

Check the reader across pages as you go, since a page cannot see the others:

```bash
python scripts/review_reader.py work/p*.json --covered-before N
```

Then apply the vocabulary policy before assembling, so a word met ninety times is not glossed ninety times:

```bash
python scripts/apply_vocab_policy.py work/p*.json --out-dir work/final
```

Draft each page as if it stood alone, glossing everything unfamiliar on it; this
pass decides across the whole reader which glosses to keep, marks the last gloss
of a word with `°`, and writes the front matter and glossary.
`references/vocabulary-policy.md` explains the settings and what they cost.

For a multi-page handout, assemble instead of rendering one page at a time:

```bash
python scripts/build_reader.py work/p1.json work/p2.json work/p3.json \
    --out output/reader.pdf --student
```

It runs every per-page check, adds the ones that only exist between pages —
contiguity, page sequence, consistent tier, matched carry-over markers — and
merges the result. Front matter, glossary, and grammar appendix can be included
with `--front-matter`, `--glossary`, and `--appendix`; all three are optional and
a short handout should have none of them. Contiguity is the one that matters most: a verse dropped
between two pages is invisible on both, because each page is internally
perfect. Only the join can catch it.

The review copy takes no part in sizing or pacing the student page. Chunk
length follows what a student can absorb, never how much commentary a teacher
wants beside it. Read `references/printing.md` before changing any layout
setting — two of the constraints there fail silently. `render_page.py`
produces Markdown, which is usually the better review format since it scrolls.

Present the rendered page to the user with a short list of what to check first — the flagged entries, named specifically. Say plainly that the page needs a teacher's eye before it reaches students. This is not a disclaimer; it is the actual workflow. The tool drafts; a teacher competent in the source language approves.

## Page shape

Roughly a third of the page each, but the proportion follows the passage rather than the reverse — dense text earns more glosses. A lexically easy but syntactically hard passage will invert the ratio entirely, and that is correct behaviour, not a fault. If the sections crowd the text off the page, reduce the line count for that chunk and redraft rather than cutting entries a student needs.

Vocabulary runs alphabetically in two columns. Notes run in line-number order in two columns. Both conventions come from the printed readers this imitates and both matter: alphabetical order means a student can find a word without scanning, line order means they can find a note without hunting, and two columns are what make the apparatus fit on one sheet at all.

One page means one sheet of paper. `render_pdf.py` measures this and reports it; a page that silently prints on two sheets puts the notes where the student can't see the text.

## Register

Write for the student, not about them.

- Glosses are short. Two or three senses at most, the contextual one first.
- Notes are one or two sentences. Name the construction, then say what it does here. Don't teach the construction from scratch — the student has met it — but don't assume they'll spot it either.
- Never translate the whole clause. A note that hands over the translation removes the work the page exists to support. Point at the structure and let them finish it.
- Don't editorialize about the literary quality of the passage. That's the teacher's job, in class.

## Reference files

- `references/options.md` — every setting in one page. Read this first if you have not used the skill before; it will usually save opening anything else.

- `references/greek.md` — Greek language setup, dialects, and matching limits. Read for Greek passages.
- `references/page-format.md` — JSON schema, entry conventions, worked example. Read before drafting.
- `references/grammar-notes.md` — which constructions to flag, with sample notes. Read before drafting.
- `references/data-sources.md` — where the core list, dictionary, and macron data come from; licensing and attribution. Read during setup or when attribution questions come up.
- `references/tiers.md` — the three tiers: gloss scope, note register, chunk size. Read at Phase 0, before anything else.
- `references/cross-page-review.md` — the construction ledger, gloss consistency, and the grammar index. Read when building a reader of more than a few pages.
- `references/vocabulary-lists.md` — stacking a period-appropriate core list. Read when the text is not classical: the bundled list is classical and will treat ordinary medieval vocabulary as unfamiliar.
- `references/orthography.md` — spelling profiles for medieval, archaic, and other non-classical text. Read when the passage is not classical Latin; the default silently treats variant spellings as unknown words.
- `references/book-length-projects.md` — pass structure, batching and resumption for a reader of more than about twenty pages. Read before starting one, not during.
- `references/verse.md` — what changes for poetry. Read before drafting any verse page.
- `references/printing.md` — print layout, the one-page fit check, and the font trap that makes macrons vanish. Read before rendering or before changing any layout setting.
