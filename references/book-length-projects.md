# Planning a book-length reader

Written from the *Gesta Francorum* at reader tier: roughly 20,000 words, about
**125 pages** and **1,000 notes**. Book I alone is about 16 pages and 125 notes.

Everything below follows from three constraints that only appear at this scale.

## The three constraints

**Drafting is judgment and cannot be batched blindly.** Each page needs its notes
enumerated, rated and selected, and each gloss needs a sense chosen for *this*
sentence. That is the cost centre, and it does not compress.

**Some passes need the whole text before they can run.** The vocabulary policy
decides what to gloss on page 40 by looking at pages 1–39 and 41–125. The
construction ledger, the glossary and the grammar appendix are the same. None of
them can run until drafting is finished.

**No session holds 125 pages.** So the work has to survive being put down, which
means the state that matters must live in files rather than in the conversation.

## The shape that follows

    Phase 0  survey and master vocabulary      once, before anything
    Phase 1  chunking                          once, deterministic
    Phase 2  drafting                          in batches, resumable
    Phase 3  cross-page passes                 once, at the end

### Phase 0 — survey and master vocabulary

Verify the text against an edition and record which one. Then run
`plan_chunks.py` over each book separately: difficulty varies across a work far
more than between works, and knowing that book VII is harder than book I changes
the chunking before any of it is drafted.

Then **write the master vocabulary once, for the whole work**. This is the single
most valuable thing in the plan. Rather than glossing page by page, build one
file mapping every non-core lemma to its principal parts, part of speech, gloss
and attested forms; pages then look up from it.

It is worth doing because it makes gloss consistency structural rather than
something the cross-page check has to catch afterwards, and because the
per-page cost collapses to a lookup. Both John and the *Gesta* samples in this
package were built this way. Expect 400–600 entries for a work of this length.

## Before the survey: source every section, from one edition

**Do not run `survey_vocab.py` until every section of the project is in hand,
in one edition, and readable.** Not just before drafting — before the survey.
A survey run over part of a work measures that part and nothing else, and its
numbers will be quietly mistaken for numbers about the project. Not "the first book is online and the rest presumably
is" — actually retrieved, actually checked to run to the end.

This is a prerequisite rather than advice because the failure is expensive and
arrives late. The *Gesta* reader was built through Book I on the Latin Library
text, and only when Book II was called for did it emerge that the Latin Library
hosts Book I alone. Everything downstream is bound to the edition: the u-to-v
exception list is a lexicon of that copy's spellings, the punctuation
conventions are decisions about that copy's quotation marks, `source_text`
contiguity is checked against it, and the chunker's line breaks are a function
of its exact characters. Changing edition mid-project invalidates all of it, and
a reader whose second half is set from a different text is not one reader.

Check three things before Phase 0:

1. **Coverage.** Every book, chapter or section you mean to include is present
   in that one source. Fetch the last one, not just the first.
2. **Rights.** The underlying text may be centuries out of copyright while the
   edition that constitutes it is not. Modern critical editions are typically
   protected even when scans circulate; nineteenth-century editions generally
   are not. A transcription under a share-alike licence is usable, but the
   licence follows anything you hand out.
3. **Reachability.** You can actually retrieve it as text. A source you can see
   but not fetch is not a source.

Record the edition and the date you retrieved it at the top of the progress
file, and do not change it again for the life of the project.

### Why the survey in particular

A vocabulary survey over a subset produces a real, checkable number, and that
is exactly what makes it dangerous: it invites extrapolation to the rest of the
work, which it cannot support. On the *Gesta* the Book I survey was used to
predict that Book II would need "a fraction" of the same effort, on the
reasoning that it is the same author in the same register. Measured once Book II
was actually sourced, only **21 of Book I's 135 headwords have a form that
occurs in Book II**, and carrying the whole list over saved **17 of 157 forms —
about 10%.** Book II's survey was very nearly the size of Book I's.

The same trap applies to the tool's own recall figure. Measuring
`survey_vocab.py` against the vocabulary derived from the same text is an
in-sample test: it shows the script would have found what you already found. It
says nothing about text you have not seen. Quote such a figure as in-sample, or
do not quote it.

## Several books in one reader

When a project runs to more than one book, the reader is still one reader, and
a student works through it start to finish. So:

- **Line numbers reset per book.** `number_lines.py` already resets whenever
  the `chapter` field changes, and a book boundary is always a section
  boundary, so this needs nothing special — just keep chapter numbers running
  on rather than restarting.
- **The master vocabulary is project-wide.** Do not restart it for a new book.
  A word glossed in Book I has been met; glossing it again in Book IV wastes the
  budget. Carry one file and append.
- **The grammar appendix is project-wide, and there is one of them.** Run
  `review_reader --emit-index` over every page of every book at the end, not per
  book, so an entry cites all the pages that show the construction.
- **The construction ledger is project-wide too.** Keep running
  `--covered-before` across the whole set. A later book starts far ahead of the
  first: same author, same register, most of the syntax already taught.

**Build the list with `survey_vocab.py`, not by reading:**

    python scripts/survey_vocab.py work/src-*.txt --tier reader \
        --period medieval

Surveying by reading is a recall task, and recall over a few thousand words
runs about sixty per cent complete however carefully it is done — the *Gesta*
survey came in at 57%, seventy-seven headwords against a hundred and thirty-five
by the last page. The missing entries were not found by better reading. They
were extracted one page at a time by `verify_page.py`, which will not pass a
page until every surface form on it is accounted for. `survey_vocab.py` runs
that same exhaustive pass over the whole work up front, and sorts the result
into three bins: NAMES to skim, ACCOUNTED to spot-check, DECIDE to work
through. On the *Gesta* it puts 87% of the real lexical gaps in DECIDE.

Roughly one entry in six is not a lexical gap at all but a core word carrying
an unusual sense here — *brachium* meaning the Bosphorus, *suō* looking like
*suus*, *senior* meaning a feudal lord. No lexical scan finds those; they
arrive during drafting. Aim at complete coverage of DECIDE, not of the
finished list, and build the vocabulary file to be appended to.

**Check the list against the core lists before drafting anything:**

    python scripts/check_vocab.py work/vocab.py --text work/src-*.txt \
        --tier reader --period medieval

An error in a master vocabulary is an error on every page that uses the entry,
and its three worst failure modes are all silent. A headword that is already
core does not surface until `verify_page.py` rejects a page, one page at a
time — fifteen of the *Gesta*'s seventy-seven headwords were in that state, and
drafting could not begin until they were fixed. A duplicate dict key silently
replaces the first entry and loses its forms. A form list copied from a
dictionary rather than read off the passage keys glosses to words the student
will never meet. All three are cheap to find here and expensive to find later.

Rerun it whenever the list is edited. Expect to be adding to it well into
Phase 2: the *Gesta* survey was about two thirds complete when drafting began,
and the first four pages alone exposed twenty-two missing headwords.

### Phase 1 — chunking

Lay out the whole text into pages at once, respecting chapter boundaries so that
line numbering can restart where it should. Deterministic, so it can be redone
if the tier changes.

Record the layout in a file. Do not re-derive it per session: a chunk boundary
that moves invalidates every note anchored past it.

### Phase 2 — drafting, in batches

Ten pages a session is a reasonable unit. For each batch:

1. **Ask what has already been taught.**
   `review_reader.py work/pages/*.json --covered-before N` lists the
   constructions explained before page N. Do this *first*, every batch. Over 125
   pages the ledger will otherwise flag scores of repeats at the end, when
   fixing them means rewriting notes rather than not writing them.
2. Draft the batch: enumerate, rate, select, gloss from the master vocabulary.
3. `verify_page.py` each page and fix every failure before moving on.
4. Do the fresh-eyes pass while the Latin is still in front of you.

Save the page JSONs. They are the state; the conversation is not.

### Phase 3 — cross-page passes

Once, in this order, and only when drafting is complete:

    number_lines.py        renumber continuously within each chapter
    review_reader.py       ledger, gloss consistency, grammar appendix
    apply_vocab_policy.py  cap, decay, glossary, handoff marks
    build_reader.py        contiguity, carry-over, assembly

Expect the policy to cut a great deal. Measured over the Gospel of John at 214
pages it removed 45% of drafted glosses, and the glossary that survived was 196
words against 1,588 glossed.

## What to expect at this length

**Gloss density falls, and should.** Measured on a three-page *Gesta* reader:
1.57 glosses a line, then 0.73, then 0.81. The opening pages carry the
introductions. Over 125 pages the curve is much longer and much flatter at the
tail — do not read the taper as the apparatus thinning out.

**The construction ledger becomes the binding constraint on notes, not the tier
cap.** With 1,000 notes and perhaps 100 distinct constructions, most pages past
the first twenty will be re-explaining something. The `--covered-before` check is
what keeps the notes teaching rather than repeating, and it only helps if it is
run before drafting rather than after.

**The grammar appendix pays for itself here and nowhere else.** It is bounded by
`constructions.tsv` and so stays at one or two sheets however long the reader
gets, while the glossary grows with the text. On a 125-page reader it is the
cheapest apparatus on offer.

## Where to start

**Book I, at one tier.** Sixteen pages and 125 notes is a real deliverable, it
exercises every pass including the cross-page ones, and it is small enough that
if the chunking or the tier turns out wrong the work lost is a day rather than a
month.

Decide the tier before drafting rather than after. The tiers want different
apparatus, not different amounts of it, and a `reader` book cannot be cut down
into a `novice` one — that mistake is documented in `references/grammar-notes.md`
and it was made in this very package.
