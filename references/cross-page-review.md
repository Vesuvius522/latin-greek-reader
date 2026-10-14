# Cross-page review

Pages are drafted independently. That keeps each one verifiable on its own and
blind to every other, and three faults follow from the blindness — none of them
visible on any single page.

```bash
python scripts/review_reader.py work/p*.json
python scripts/review_reader.py work/p*.json --emit-index work/grammar-index.json
```

Run it during drafting, not only at assembly. It reports; it does not rewrite.

## The ledger

Counts how often each construction is explained, keyed on the `construction`
field of each note. A construction explained more than twice within 25 pages is
reported as redundant.

At novice a page gets three to five notes, so a note re-explaining the ablative
absolute for the fourth time is a note not spent on whatever is actually
blocking the reader. It is worse than waste: it tells a student who did learn it
the first time that the reader is not tracking what they know.

Spacing earns a repeat, as with vocabulary — a construction returning after 25
pages is reinforcement, not repetition, and is not reported.

**Do not fix a redundant note by deleting it.** That drops the page below its
tier's note floor. Write a different note; the ledger has just told you the
budget was being wasted.

### Drafting against the ledger

```bash
python scripts/review_reader.py work/p*.json --covered-before 12
```

Lists what has already been explained before page 12, to consult while drafting
it. This is the cheaper direction — avoiding the redundant note beats finding it
afterwards.

## Consistency

Compares every headword glossed on more than one page.

- **Principal parts or part of speech differing is an error.** A student who
  notices has no way to decide which page to trust.
- **A differing gloss is reported for confirmation.** It may be deliberate where
  the sense really changes: `crēdō` takes `per` + accusative on one page of the
  Johannine Prologue and `in` + ablative on another, and both glosses are right.
- One gloss containing another is treated as elaboration, not conflict. "flesh"
  and "flesh; carō here is the predicate" agree.

## Naming

`assets/<language>/constructions.tsv` holds the canonical construction names and their standing definitions. Use specific `construction` labels for the repetition ledger and optional `canonical` labels for grouping in the grammar appendix. The page checker rejects unknown explicit `canonical` names; descriptive labels without one remain valid and may be omitted from the appendix. See `references/page-format.md`.

An unrecognised name is one of two things, and only the writer can say which:

- a **variant wording** — the review caught "genitive with an adjective" against
  the canonical "genitive with adjectives", and suggests the near match. Variants
  fragment the ledger, which counts by name and cannot see that two labels are
  one construction.
- a **descriptive label** — "pronoun reference", "word order", "repetition".
  These are perfectly good things for a note to say. They simply have no
  standing definition and do not belong in a grammar appendix.

A second check catches variants of each other rather than of the canonical list,
matching on content words stemmed by truncation. Raw string similarity was tried
and rejected: grammatical labels share long words — `participle`, `clause`,
`genitive` — so "future active participle" and "perfect passive participle"
scored 0.74 as strings and were reported as possibly the same construction. They
are opposites. Set overlap scores them 0.2 and the purpose-clause pair 1.0.

## Grammar appendix

Optional, and off by default. `--emit-index` writes a back-matter page giving,
for each construction used, **what it is** and the pages where this reader
explains it in context.

**Skip it on a short handout; keep it on anything long.** The reason is that it
does not grow the way the glossary does. The glossary reached 1,588 entries over
the Gospel of John and would keep going, because a text never stops introducing
new words. Constructions are bounded — the current language’s `constructions.tsv` defines the available terms, and a
reader can never use more than the file defines — so the appendix asymptotes at
one or two sheets however long the reader gets. Its cost is flat while its value
rises with length, which is exactly the profile of something worth keeping on a
long project and not worth a sheet on a three-page one.

`review_reader.py` says so unprompted once a reader passes eight pages.

The definition is the whole point. An index carrying only a name and a page
number explains nothing: it sends a student who has forgotten a construction
back to a page they have already read and did not understand at the time. The
glossary works because it contains the gloss; the appendix has to contain the
grammar for the same reason.

Definitions are shipped rather than drafted because they are corpus-independent
— what an ablative absolute is does not change with the passage. Glosses are the
opposite, which is why those are drafted per reader and these are not. Add
constructions to the file as you meet them; anything without a definition is
reported and left out of the appendix rather than padding it with pointers.
