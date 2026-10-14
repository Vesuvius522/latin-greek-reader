# Choosing a passage

`plan_chunks.py` scores a passage and, at `novice`, says when it is too
demanding. This is what the score is made of and what to do about it.

## The three measures are not equally actionable

- **Vocabulary** is answered by glossing. Mechanical, bounded, and the apparatus
  absorbs it.
- **Subordination** is partly answerable by notes.
- **Sentence length** is answerable by nothing. A fifty-word period cannot be
  glossed away, and a shorter chunk only postpones it.

So the useful question is not "how hard is this" but "which measure is high".
The tools report each as a share of its own ceiling for that reason. Comparing
weighted contributions instead was tried and fails: lexical load carries the
heaviest weight and sits near its ceiling for almost any medieval text, so it
wins that comparison every time and distinguishes nothing.

## Measured: medieval prose at novice

All with `--tier novice --period medieval`.

| Passage | Lexical | Subord. | Words/sentence | Difficulty |
|---|---|---|---|---|
| Vulgate, Mark | 31.4% | 4.9 | 15.0 | **0.50** moderate |
| Vulgate, Genesis | 34.8% | 4.0 | 15.7 | **0.52** moderate |
| Einhard, portrait ch. 22 | 42.9% | 2.0 | 16.3 | **0.56** moderate |
| *Gesta Francorum* [ii], narrative | 37.7% | 9.0 | 13.6 | **0.65** demanding |
| Einhard, Walafrid's prologue | 41.1% | 4.4 | 30.0 | **0.72** demanding |
| *Gesta Francorum* [i], opening | 44.2% | 8.0 | 56.5 | **0.84** demanding |

Two things fall out of this.

**Vocabulary is a constant tax, not a discriminator.** Every passage sits
between 31% and 44% outside the core, even with the medieval list stacked. It
barely moves while difficulty ranges from 0.50 to 0.84.

**Sentence length is what separates them.** The *Gesta*'s opening and its
narrative two sections later are close lexically — 44% against 38% — and 0.19
apart in difficulty. Period length accounts for 78% of that gap: 56.5 words a
sentence against 13.6. The opening is a single enormous period with a Gospel
quotation inside it; the narrative is short declarative clauses.

## Measure the passage, not the work

Difficulty varies enormously *within* a single work — far more than between
works — so the useful unit is the passage you actually intend to set.

| Passage | Lexical | Words/sentence | Difficulty |
|---|---|---|---|
| Einhard, Walafrid's prologue | 41.1% | 30.0 | 0.72 |
| Einhard, his own prologue | 33.0% | 51.5 | 0.72 |
| Einhard, ch. 1 | 35.8% | 21.2 | 0.64 |
| Einhard, ch. 7 (Saxon wars) | 39.6% | 32.0 | **0.78** |
| Einhard, ch. 22 (portrait) | 42.9% | 16.3 | 0.56 |
| Genesis, opening | 31.2% | 11.1 | **0.39** |
| Genesis, later | 41.5% | 15.5 | 0.60 |
| Luke, preface | 30.1% | 26.6 | 0.60 |
| Luke, later | 33.2% | 13.4 | 0.56 |

Einhard alone spans 0.56 to 0.78. That range is wider than the gap between most
pairs of authors.

### The preface pattern is a tendency, not a rule

Prefaces are often the most elaborate part of a medieval work, and the reason is
plausible: a preface is where a writer is most conscious of being read. It holds
for the *Gesta* (0.84 against 0.65 for the narrative), for Walafrid's prologue,
and mildly for Luke.

**But it fails as often as it holds.** Einhard's hardest passage is chapter 7,
in the middle of the work, harder than either of its two prefaces. Genesis opens
with the easiest thing in the book and gets harder. Luke's preface is only 0.04
above a later chapter.

So treat it as a hypothesis worth testing on the work in front of you, not as a
reason to skip openings. Measuring costs one command, and there is a real cost
to skipping a preface: it usually states what the work is for. The *Gesta*'s
opening establishes the crusade as the literal performance of a Gospel command,
which is the frame for everything after it.

## Bridge-appropriate medieval Latin

The Vulgate genuinely is: Mark at 0.50 and Genesis's opening at 0.39 sit at or
below the band where Tacitus falls at reader tier. Einhard's portrait chapter
follows at 0.56, though his chapter 7 at 0.78 does not. The *Gesta* is workable
from [ii] onward at six lines a page.

Note that these figures move with the tier, since the tier decides which core
lists count as known. The same passages score lower at `reader`.

Where a passage is demanding *only* on vocabulary — as the *Gesta*'s narrative
is — it remains workable at novice with a short chunk and a full apparatus.
Where sentence length is at its ceiling, change the passage.
