# Grammar notes

## What to flag

The student has met these constructions in a grammar course. What they haven't done is recognize them at speed in a real sentence. Notes exist to shorten that gap, not to reteach the syntax.

Flag a construction when it is likely to **stop** a reader — not merely when it is present. `est` is a verb; nobody needs a note. An ablative absolute buried in a long period will stop someone, every time.

### High priority — flag nearly always

- **Ablative absolute**, especially when separated from its participle or when the participle is missing (`Caesare duce`)
- **Indirect statement** (accusative + infinitive), especially when the introducing verb is distant or implied
- **Subjunctive in subordinate clauses** — purpose, result, indirect question, `cum` circumstantial, fear, characteristic. Name which one; the student's problem is telling them apart.
- **Gerundive of obligation** and **gerundive in purpose expressions** (`ad` + gerundive, `causā` + gerundive)
- **Conditional sentences**, especially mixed or contrary-to-fact
- **Impersonal constructions** and impersonal passives

### Medium priority — flag when the sentence is dense

- Syncopated verb forms (`amāsse`, `dīxtī`, `petiēre`)
- Historical infinitive
- Objective vs. subjective genitive where the difference changes the meaning
- Dative of agent, dative of purpose, double dative
- Ablative of respect, ablative of degree of difference
- Supine
- Greek accusative, accusative of respect
- Deponents that look passive to a tired reader

### Structural notes — flag when word order is the obstacle

Sometimes the problem isn't a construction at all; it's that the subject is nine words from its verb, or a relative clause has swallowed the main clause. A note that says which words go together is often the most useful thing on the page.

### Don't flag

- Standard agreement
- Common prepositions with their ordinary cases
- Anything explained in the vocabulary section already
- Meter and prosody, unless the user asked for a verse reader with metrical help

## How to write one

**Structure:** name the construction, then say what it does *here*.

**Length:** one or two sentences. If it needs three, the note is doing the student's work.

**Never supply the translation of the clause.** This is the single most common way these notes fail. The student is meant to arrive at the meaning; the note is meant to remove the obstacle, not the destination.

### Examples

Line: *hīs rēbus cognitīs, Caesar exercitum in Galliam dūxit.*

**Good:**
> Ablative absolute. `hīs rēbus` with `cognitīs` — literally "these things having been learned," but English prefers a clause: "when/since…"

**Bad:**
> Ablative absolute meaning "When these things had been found out, Caesar led his army into Gaul."

The bad version translates the sentence. Nothing is left to do.

---

Line: *tantus timor omnium occupāvit animōs ut nēmō prōgredī audēret.*

**Good:**
> Result clause after `tantus`. `audēret` is imperfect subjunctive — the sequence follows the perfect main verb.

**Bad:**
> `ut` introduces a result clause. Result clauses take the subjunctive. They are introduced by `ut` for positive results and `ut nōn` for negative ones, and they often follow a signal word like `tantus`, `tālis`, or `sīc`.

The bad version is a grammar textbook. The student has one; this is a reading page.

---

Line: *Caesar, cum id nūntiātum esset, mātūrat ab urbe proficīscī.*

**Good:**
> `cum` circumstantial with pluperfect subjunctive: "when/after." Note `mātūrat` is present — Caesar shifts to the historical present here.

Two observations, both about this line, neither of them a translation.

---

Line: *ōrātōrēs ad Caesarem mittunt rogātum auxilium.*

**Good, flagged:**
> `rogātum` is a supine expressing purpose after a verb of motion — "to ask for." Not the perfect passive participle, which would be `rogātum` too.

```json
{ "confidence": "check-form", "flag_reason": "supine vs. PPP is exactly the ambiguity worth a second opinion" }
```

The flag is appropriate here. The form genuinely is ambiguous in isolation, and if the identification is wrong the note actively misleads.

## Draft each tier from scratch

Do not write one apparatus and cut it down for the tier below. The first attempt
at *Gesta* 1.3 did exactly that, and the `novice` page came out with the same
four glosses and the same three notes as the first eight lines of the `reader`
page — a reader page with wider margins.

The tiers want different things, not different amounts of the same thing.
Rebuilt properly on the same passage, `novice` carries sixteen glosses and five
notes of plain mechanics — which participle agrees with what, where the new
subject arrives — while `reader` carries three glosses and six notes, every one
about medieval usage. **No note anchor appears on both pages.**

Nothing checks this. The tier limits catch a page with too many notes or notes
that are too long, and cannot see that the notes are the wrong ones.

## Enumerate first, then select

**Do not draft notes in reading order until the cap runs out.** That gives the
first N opportunities on the page, which is not the same as the best N, and the
difference is large.

Work in three passes:

1. **Enumerate.** Go through every line and list every opportunity, without
   writing any of them. Expect three or four times the budget.
2. **Rate each by how badly a reader is stuck without it:**

   | | |
   |---|---|
   | **1** | the reader cannot parse the sentence at all — a participle mistaken for the main verb, an ablative absolute unrecognised, a clause with no verb |
   | **2** | the form misleads or slows — a deponent looking passive, a syncopated ending, a split pair |
   | **3** | recognisable with a moment's thought |
   | **4** | true and interesting, and not needed |

3. **Select downward from severity 1.** Never reach 4 at `novice`.

### Severity belongs to the reader, not to the construction

Rate for the tier you are drafting, and expect the ranking to move a long way.
The same twenty-three candidates on *Aeneid* 1 rate quite differently:

| Candidate | novice | reader |
|---|---|---|
| `qui`, antecedent is virum | 1 | 4 |
| `iactatus`, participle not the main verb | 1 | 4 |
| `passus`, deponent active in sense | 1 | 4 |
| `memorem ... iram` interlocked | 1 | 1 |
| `quo numine laeso` | 1 | 1 |

Only two survive as severity 1 in both. A reader tracks a relative's antecedent
and knows a deponent cold; what still stops them is a line that must be
assembled and a genuine ambiguity.

The tier also changes the chunk, and a longer chunk brings its own severity-1
items into view. At `reader` the *Aeneid* page runs to line 14 and picks up
three the novice page never reaches: `volvere` and `adīre` waiting three lines
for `impulerit`; `īnsīgnem pietāte virum` as their subject rather than another
object; and `Karthāgō` naming the subject only after two intervening clauses.

Re-rating the reader page this way replaced a note on hendiadys — true and
interesting, severity 3 for this reader — and a second note on the syncopated
genitive that repeated the first.

Measured on *Aeneid* 1.1–8 at `novice`: 23 candidates, of which eight were
severity 1, for a budget of five. Drafting linearly had produced `arma virumque`,
`superum` and `dum conderet` — all severity 2 — while the interlocking word order
of line 4, the hardest thing on the page, went unmentioned.

### Record what was passed over

`notes_considered` lists the candidates not selected, with their severity. It is
optional and worth the trouble: a teacher reviewing the page can see what was
weighed and disagree, which they cannot do with an absence.

`verify_page.py` warns when a page sits at its tier's cap with no
`notes_considered` — at the cap, the selection mattered, and its absence means
nothing was weighed.

### Rate before you look at the budget, and never rate to fit

The severities must be fixed before the selection begins. Revising one downward
so it need not be written is the one move that destroys the method: it makes the
`chunk-too-long` check unfalsifiable, since any page can be made to pass by
re-rating.

It is easy to do without noticing. Drafting *Aeneid* 1 at `novice`, this skill's
own page rated `Italiam` as severity 1 during enumeration and recorded it as 2,
and dropped `genus unde Latinum` — also severity 1, and inside the chunk — from
the record altogether. Both were adjusted to make five notes cover six lines.
Rated honestly, six lines needed six notes and the chunk had to come down to
four.

### Filling the budget

- **Severity 1 first, all of it.** Nothing rated 1 may be left unaddressed.
- **Spend what remains on severity 2.** An unspent note is waste, and severity-2
  items earn their place: the `reader` page carries five severity-1 notes and
  three severity-2 in a budget of eight.
- **One note may cover two candidates.** The two interlocked pairs in *Aeneid*
  1.4 are a single note; `tenuēre` is explained inside the note on the delayed
  subject that shares its line. That is consolidation, not re-rating. Mark such
  a candidate `covered_by` with the line of the note carrying it, so it is not
  counted as passed over.
- **If the tier's shortest allowed chunk still cannot cover its severity-1
  items, the passage is too hard for the tier.** That is a real answer, and
  `plan_chunks.py` will usually have said so already.

### When shortening fights the slack policy

At `reader` and `scholar` the tier spends spare room on more text, so cutting
lines to fit the notes produces exactly the under-filled page the `thin` check
complains about. Measured on *Aeneid* 1 at `reader`: 14 lines fills 98%, 11
fills 77%, and 8 — the tier's minimum — fills 57%. The two checks pull opposite
ways and both are right about their own concern.

Resolve it in this order:

1. **Consolidate before shortening.** A `reader` note may run to forty words,
   twice the `novice` allowance, so it can carry two adjacent severity-1 points.
   `tenuēre` and the delayed subject of *Aeneid* 1.12 share one note. This is
   the lever that does not cost lines, and at `reader` and `scholar` it should
   be tried first.
2. **Then shorten.** An unaddressed severity-1 item is a page that fails the
   reader it was made for; white space is only a page that could have carried
   more.
3. **Accept the `thin` warning when shortening caused it.** It is reporting a
   real consequence of a correct decision, not an error.
4. **Change the passage** if the tier's minimum chunk still will not hold its
   severity-1 items.

`chunk-too-long` outranks `thin`. Never resolve the tension the other way by
dropping a severity-1 note to keep a page full.

### A form that resembles another form is severity 1

The easiest rating mistake is to see morphology and file it as minor. On the
`reader` page `tenuēre` was rated 2 and passed over — but it differs from
`tenēre` by one letter, and a reader who has not met the `-ēre` perfect reads it
as an infinitive, at which point `Tyriī tenuēre colōnī` has no finite verb and
the sentence collapses. That is the severity-1 profile exactly.

Ask what the reader will do with the form, not what kind of fact it is.
`passus` looking passive, `tenuēre` looking like an infinitive, `superum`
looking accusative: each is severity 1 for whoever has not met it, however small
the point seems written down.

### The enumeration also sizes the chunk

If severity-1 candidates outnumber the note budget, the chunk carries more
critical difficulty than the page can address, and the answer is a shorter chunk
rather than a harder choice. On the *Aeneid* page, seven severity-1 items
against five notes said plainly that six lines was too many; at four lines they
fit exactly.

`verify_page.py` reports this as `chunk-too-long`.

## Spread the notes across the page

The tier's note count is a budget, not a queue. Drafting front to back until the
cap runs out leaves the last lines bare, and the last lines are not the easiest
ones — this skill's own novice page of *Aeneid* 1 explained the `-que` of line 1
and said nothing about the ablative absolute in line 8, which was the hardest
thing on it. `verify_page.py` warns when no note falls in the last third.

## Claims about the scholarly record

Scholar notes often assert something a reader cannot check from the text: that
Servius records something, that editors reject a passage, that a reading is
attested. **Nothing in this skill can verify any of it.** Every other check
compares the page against the text or against itself; there is no mechanism that
knows whether a claim about a manuscript is true, and an assistant writing such
a note is working from recall rather than from the edition.

So `verify_page.py` requires scholar notes containing attributive language to
carry either a `source` naming where the claim comes from, or a `check-claim`
flag admitting it has not been looked up.

The trigger list was narrowed once, after `reports` and `records` fired twice on
ordinary sentences about what an author does — "Xenophon reports it without
endorsing it", "the main verb reports only the act". Those are textual
interpretation, not claims about the record. Dropping the two words costs
nothing, because the strong markers still catch every real case: *Servius
records four lines* trips on Servius, *the manuscripts differ* on manuscripts.
Verified against both. That does not make the claim true. It
makes the claim answerable, which is the most the tooling can do.

Prefer the specific to the summary. "Absent from the early manuscripts,
appearing first in the margin of Bernensis 172 in a different hand" can be
checked and corrected. "No manuscript of authority carries them" cannot, and
sounds more authoritative for saying less.

## Calibration

4–8 notes per page of 10–15 lines. If a passage seems to need fifteen, it is too hard for the reader's audience — say so to the user and suggest a different passage or a shorter chunk. That judgment is part of the job.
