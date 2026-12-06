# Tiers

One passage can support very different pages depending on who is reading it.
A tier fixes three things: **what gets glossed**, **what a note is allowed to
say**, and **how much text goes on a page**.

Pick the tier from the student, never from the text. A hard text does not
promote the reader; it shortens the chunk.

---

## `novice` — finished grammar, starting continuous text

*Called `bridge` in earlier versions. Pages using the old name still verify.*

The default, and the reason this skill exists. The student has completed an
introductory sequence. They know the core vocabulary and have met every
standard construction at least once. What they cannot yet do is recognise
those constructions at speed inside a real sentence, and every dictionary
lookup costs them the thread.

**Gloss** everything outside the core list, plus core words used in a sense
they won't have met.

**Notes name the construction and say what it does here. One sentence.**
Twenty-five words is the ceiling. If it needs two sentences, it is either two
notes or the wrong tier.

**Do not include:**

- another source language behind a translation (for example, Greek or Hebrew behind a Latin passage)
- textual variants, manuscript readings, or what other editions print
- scholarly disagreement of any kind
- literary or theological interpretation
- etymology, unless it unlocks the word's meaning right now

These are not too hard for the student. They are *irrelevant* to the student,
and irrelevance on a reading page costs attention the passage needs. A novice
reader who stops to consider a textual crux has stopped reading the passage.

**Chunk:** 5–8 lines, fewer when the text is dense. See `plan_chunks.py`.

**Notes per page:** 3–5. On a short chunk, more than five means the page is
teaching rather than supporting.

**Spare room goes to vocabulary.** Lower the gloss threshold and take in
borderline words — core entries in a slightly unfamiliar sense, compounds a
student might not decompose, words met once and long ago. Do not add lines and
do not add notes. A novice reader's bottleneck is lookup, so the marginal
glossed word buys more than the marginal line of text.

**But do not manufacture entries.** The threshold drops to borderline words, not
to every word. Glossing `et`, `in`, `sum`, or `qui` for a student who by
definition knows them wastes the space it fills and tells the reader this page
was not written for them. On a lexically easy passage the honest maximum will
sometimes leave a third of the sheet empty, and that is the correct outcome, not
a failure to fill.

When it happens, the diagnosis is upstream: if the vocabulary runs out before
the sheet does, the chunk is short for this text. Take more lines *at Phase 1*,
within the tier's range — which is a different act from spending layout slack on
lines, and is allowed. Failing that, leave the space. A novice student annotates
heavily and the margin gets used.

---

## `reader` — reads continuous prose, meeting idiom and style

The student handles standard constructions without prompting. What stops them
is idiom, author-specific habit, and genuine ambiguity.

**Gloss** non-core words and idioms; skip words whose sense is obvious from a
known root.

**Notes** may run to two sentences (about forty words) and may say *why* the
author wrote it this way, not merely what it is. Ambiguity may be named as
ambiguity.

**May include:** source-language comparison where it changes the meaning in
the Latin. Not where it is merely interesting.

**Still excludes:** manuscript variants, editorial disagreement, secondary
scholarship.

**Chunk:** 10–15 lines. **Notes per page:** 4–8.

**Spare room goes to the text.** Add lines. This student's bottleneck is
stamina and momentum, not lookup: they benefit most from covering more ground
in one sitting, and a longer run of continuous prose is itself the exercise.

---

## `scholar` — reads for content and wants the apparatus

The student reads fluently and is working on a text, not on their Latin.

**Gloss** only rare, technical, or author-specific usage.

**Notes** may be as long as the point requires and may cover textual cruxes,
source-language comparison, editorial history, intertext, and open questions.

**Chunk:** 15–20 lines. **Notes per page:** 6–12.

**Spare room goes to the notes** — but only if there is something to say. A
scholar page is worth reading for its apparatus, so depth beats coverage here.
If the passage raises no further question worth a note, leave the space empty
rather than manufacturing commentary. Padding an apparatus is worse than a
short one, because it teaches the reader to skim it.

---

## Worked contrast

John 1:10, *Erat lux vera, quae illuminat omnem hominem venientem in hunc
mundum.*

**novice**
> **10** venientem — *present participle.* Accusative, agreeing with hominem:
> the man is the one coming.

**reader**
> **10** venientem — *present participle.* Accusative, so it agrees with
> hominem rather than with lux: the man comes into the world, not the light.
> The word order invites the other reading and the case endings refuse it.

**scholar**
> **10** venientem — *present participle.* The Greek ἐρχόμενον is formally
> ambiguous between neuter nominative (agreeing with τὸ φῶς) and masculine
> accusative (agreeing with ἄνθρωπον); patristic readers divided on it. Latin
> case morphology cannot preserve the ambiguity, and venientem commits to the
> accusative, so the Vulgate silently resolves a question the Greek leaves
> open.

Same line, same grammar, three different pages. The novice note is not a
worse version of the scholar note — it is the correct note for someone whose
immediate problem is spotting that `venientem` is a participle at all.

---

## Tier and the core vocabulary list

The tier decides which core lists are assumed known, because it says more about
the reader than the text's date does: `novice` keeps the classical list whatever
the period, `reader` takes the period's, `scholar` takes all of them. See
`references/vocabulary-lists.md`, which also covers `assumes` for when the
student's background is known and differs from the default.

## Gloss density, and why it is a diagnostic rather than a target

Measured across the sample pages, glosses per line separates the tiers cleanly
and notes per line does not:

| Tier | Glosses per line | Notes per line |
|---|---|---|
| `novice` | 0.5–4.0 | 0.4–1.3 |
| `reader` | 0.8–2.9 | 0.6–1.1 |
| `scholar` | 0.2–0.8 | 0.6–1.1 |

Use it to ask whether a page has come out at the right tier — a `scholar` page
carrying two glosses a line is a `reader` page wearing the wrong label.

**Measure it per page, never across a passage.** Density falls through a
multi-page reader by design: the opening pages carry the introductions and later
ones coast on the vocabulary cap. A three-page *Gesta* reader ran 1.57, 0.73,
0.81 — a passage average of 1.02, which is wrong about every page in it. The
first page of a reader is legitimately the densest, and a falling curve is health
rather than drift. `build_reader.py` prints the curve.

Within a single page the distribution is even enough that the page figure is
honest: measured across sample pages, the busiest line carries about twice the
page average and no more.

**Do not treat the unrecognised-word percentage as a target.** That figure is a
property of how well the list fits the text, not a dial to turn. Adding lists
until a page hits a number means adjusting what the student is presumed to know
in order to hit a page-design figure, which is backwards, and it under-glosses —
see `references/coverage.md`.

## Citation at `scholar`

The audience for a scholar page is people who will want to check the claim. A
note asserting something about the scholarly record therefore carries a `source`,
and **the source is printed on the student page**, not merely recorded in the
JSON — it had been sitting there and never reaching the page at all.

`verify_page.py` will accept a `check-claim` flag instead while drafting, and
warns if one survives into a finished page: an admission that a claim was never
looked up is honest, and it is not something a classicist can check.

Claims about the text rather than about scholarship — that a passage is in
iambic senarii, that a form is a dual — want verification rather than citation,
and the check does not demand a source for them. Citing an edition is still
worth doing where the reader might want to look.

## Filling a page: the order

Each tier fills a page in a fixed order. Work down the list and stop when the
page reaches its target fill.

| Tier | Target | Order |
|---|---|---|
| `novice` | 67% | severity-1 notes → vocabulary → lines → lift the cap |
| `reader` | 75% | severity-1 notes → lines → vocabulary → lift the cap |
| `scholar` | 75% | vocabulary as needed → notes → lines → lift the cap |

The first step is the same everywhere and is not negotiable: every candidate
rated severity 1 is covered before anything else is considered. What differs is
what the tier reaches for next, and it follows from where the bottleneck is —
lookup at `novice`, stamina at `reader`, apparatus at `scholar`.

`novice` targets two thirds rather than three quarters because a novice
annotates and the margin is used.

### The note cap scales with the chunk

The cap is not a flat number per page. It is the greater of the tier's base cap
and a ratio of the lines on the page, bounded by a ceiling:

| Tier | Base cap | Notes per line | Ceiling |
|---|---|---|---|
| `novice` | 5 | 0.80 | 8 |
| `reader` | 8 | 0.65 | 12 |
| `scholar` | 12 | 1.00 | 16 |

A flat cap makes note density depend on chunk length, which is arbitrary.
Measured on the *Gesta*: lengthening the pages from 8–14 lines to 14–16 to meet
the fill target dropped support from 0.88 notes a line to 0.50, and squeezed the
severity-2 notes off page 2 entirely. What the cap really guards is
commentary-ness, and that is notes per line of text, not notes per sheet.

Taking the **greater** of the two never removes a slot a page has today, so no
short page loses by it.

The ratios differ by tier and keep the tiers in their proper order: a novice
needs more help per line than a reader, and a scholar page is apparatus by
design. At their usual chunk lengths the densities run roughly 0.8 for `novice`,
0.65 for `reader`, 1.0 for `scholar` — the flat caps produced no such ordering,
only accidents of chunk length.

### Lifting the note cap

The cap is pedagogical, not spatial: past it a page stops being a text with help
and becomes a commentary read instead of the Latin. So it does not simply yield
to empty space.

But a page still thin after everything above it in the order has been tried is
thin because the passage is dense, and a dense passage warrants more notes.
**Below two thirds fill, the cap may be exceeded**, and the page reaching two
thirds stops it again.

Three conditions, all checked:

- the fill must be **measured**, not asserted — render with `--write-fill`,
  which records `fill_percent` in the page JSON
- the extra notes must come from `notes_considered`. Nothing may be invented to
  fill space
- at or above the threshold the cap is hard again

### Two rules that keep the order from looping

**A line may be added only if the page can still cover its severity-1 items at
the resulting fill.** Adding lines raises fill, and raising fill can lock the
cap that the new lines' own severity-1 items needed. Measured on *Aeneid* 1 at
`novice`: four lines fill 66%, and adding a fifth brings `passus` — severity 1 —
while lifting the page to 84%, where the cap no longer yields. The fifth line is
therefore unavailable, and the page is correctly four lines.

**Never manufacture material.** Extra notes come from the enumeration, extra
glosses from genuinely borderline words. When both run out, a page short of its
target is the correct outcome and not a fault. That *Aeneid* page ends at 66%,
one point under target, with the vocabulary exhausted and the fifth line barred
— which is the tooling reporting that the proem sits at the edge of what the
tier can carry.

## Spare room

Every tier fills the sheet differently. `render_pdf.py` reads the tier from the
page JSON and reports headroom in the right currency: entries for `novice`,
lines for `reader`, notes for `scholar`.

| Tier | Spend slack on | Because |
|---|---|---|
| `novice` | vocabulary | the bottleneck is lookup |
| `reader` | text | the bottleneck is stamina |
| `scholar` | notes, if warranted | the apparatus is the point |

## Repeated glosses across pages

A word glossed on page 1 and needed again on page 3 should be **glossed again**.
Sending a novice student back through the handout to find a gloss is exactly the
interruption the format exists to prevent, and the sheet has room. `build_reader.py`
lists words glossed more than once so you can see the pattern; if a word recurs on
every page, it belongs in a front-matter core list instead of in the apparatus
each time.

## Under-filled pages

`build_reader.py` reports any `reader` or `scholar` page filling less than 72%
of its sheet. Bridge is exempt: there the slack goes to vocabulary, and once the
borderline words run out white space is the correct outcome.

The cause is almost always the same. `plan_chunks.py` measures difficulty across
the whole passage and returns one figure, which is then applied to every page —
but apparatus density varies severalfold with content. Six reader pages of the
*Gesta Francorum* ran from 26 glosses on the ecclesiastical prologue down to 7
on a stretch of plain narrative, and the thin page finished at half the height
of the full one. The same number of lines simply does not occupy the same space.

Two responses, and the tier decides which:

- **Give the short page more lines and redraft.** Correct at `reader`, where
  spare room is meant to go to the text — unless the page is short because its
  severity-1 notes would not otherwise fit, in which case the shortening was
  right and the warning is only reporting its cost. See
  `references/grammar-notes.md`.
- **Leave it.** Correct where the page ends a chapter, or where the apparatus is
  genuinely exhausted.

The proper fix is upstream: size each chunk from the density of *its own* lines
rather than from a figure averaged over the whole passage. Until then the report
is the detector and the judgment is yours.

## Enforcement

`verify_page.py --tier <name>` checks what can be checked mechanically: note
count, note length, gloss scope, and — for `novice` — whether any note
strays into source-language or text-critical register. That last check is a
keyword scan, so it catches the obvious cases and misses subtle ones. It is a
floor, not a guarantee. Judgment still belongs to the fresh-eyes pass.
