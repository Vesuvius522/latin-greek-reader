# Vocabulary policy

How a long reader decides which glosses to keep. Applies to readers of more than
a few pages; a standalone page glosses everything unfamiliar on it and needs
none of this.

Run after drafting, before assembly:

```bash
python scripts/apply_vocab_policy.py work/p*.json --out-dir work/final \\
    --cap 3 --decay 30 --front-threshold 12
```

## Why a policy is needed at all

Measured over the whole Gospel of John (214 novice pages), two costs behave
oppositely as a reader lengthens. **New** glosses per page — what it costs to
write — falls by about half and plateaus. **On-page** glosses — what it costs in
sheet space — does not move at all: page 200 carries as many glossable words as
page 1, they are simply words glossed earlier. Nothing improves page space on
its own. That is what this policy is for.

## The three rules

**Cap.** A word is glossed the first three times it appears, then dropped. Three
encounters in real sentences teach a word better than a list does. Note that in
John, 80% of headwords appear on three pages or fewer, so the cap never fires
for them — rare words keep full support, and only the recurring fifth of the
vocabulary is tapered.

**Decay.** Three glosses on pages 3, 4 and 5 teach a word; three on pages 3, 50
and 120 do not. After 30 pages without an encounter the word has lapsed and its
tapering restarts. Spacing, not count, is what makes a repetition work — which
is why a longer text wants decay rather than a higher cap.

**Front matter is off by default.** The option remains
(`--front-threshold N`, or `auto` to scale with length), but a pre-learned list
is no longer part of the policy.

It was removed for three reasons. It duplicates the glossary exactly: a
front-matter word is never glossed on a page, so it appears unaided everywhere
and lands in the glossary as well — the same word listed twice, in two places a
student has to know to choose between. Its threshold collides awkwardly with the
cap, since a value too close promotes every word that would otherwise cap out
and silences the handoff marker entirely. And once decay was fixed to measure
appearances, most of its apparent benefit evaporated: over the Gospel of John it
now saves 2.2 glosses a page (15.5 against 13.3) rather than the 4.2 measured
before, and the glossary is 196 words either way.

Against that, a list to learn before page 1 is the mode this format exists to
move students out of. Two glosses a page is not worth it.

## What the settings cost

Measured on John, 214 pages:

| Policy | Glosses/page | First ¼ → last ¼ | Front matter |
|---|---|---|---|
| gloss every time | 24.7 | 24.8 → 24.6 | 0 |
| cap 3 only | 12.5 | 18.6 → 9.8 | 0 |
| cap 3 + decay 30 | 17.8 | 19.4 → 18.0 | 0 |
| **cap 3 + decay 30 + front ≥12** | **13.6** | **14.8 → 14.2** | **85** |
| front matter ≥5, no cap | 9.4 | 10.1 → 10.4 | 245 |

The default is the fourth row. It is not the smallest apparatus available — the
last row is — but it holds a flat load of about fourteen entries a page, which
is what the hand-drafted novice pages already carried, while asking the student
to pre-learn 85 words instead of 245.

Cap 3 alone is tempting and front-loads badly: 18.6 entries a page in the first
quarter, which will not fit beside six lines at 15pt with five notes. The
student meets the heaviest pages when they are least able to take them.

## The degree mark

A gloss is marked `°` when the word's **next** appearance has none, and the page
footer explains it: from here the word may turn up without a gloss, and is in
the glossary.

Marking only a word's very last gloss was tried and was wrong. A word can cap
out, run unglossed for a stretch, then lapse past the decay window and be
glossed again — so its final gloss is the late one and no mark fired, leaving
the student to meet it unaided in the middle with no warning. On John that was
52 marks against 111 words that actually go unaided somewhere. A word may now be
marked more than once, each time support is about to drop away.

Being told is the point. Without the mark, tapering is indistinguishable from an
omission, and a student who cannot find a word does not know whether to look in
the back or to conclude the reader is broken.

## What goes in the glossary

**Only words a student can meet on a page with no gloss beside them** — the ones
that capped out, plus the front-matter words, which are never glossed on a page
at all.

Listing every word glossed anywhere makes the glossary enormous and mostly
useless. A word glossed on every page it appears on is never looked up, because
the answer is already in front of the student; carrying it in the back costs
sheets and buys nothing. On the Gospel of John this is the difference between
1,588 entries and **196** — roughly twelve sheets against two.

It also gives the student one rule to hold: *if it is not glossed here, it is in
the back.* `--full-glossary` restores the complete list for anyone who wants a
word index rather than a reference.

A short reader may need no glossary at all, and none is written. Over three
pages nothing caps out, so every word is glossed where it appears and there is
nothing to look up.

## Front matter and glossary

The pass writes `front-matter.json` and `glossary.json` alongside the revised
pages. Both are `"kind": "vocabulary-list"` pages: a title, a line of
instruction, and the words in two columns, with no text band and no notes. They
may run to several sheets and are not fit-constrained. The glossary lists every
word glossed anywhere in the reader with the pages it appears on, and is what
the degree mark points to.

## Excerpts

Counts are computed over whatever set of pages is passed in. A teacher assigning
three chapters builds a reader for those chapters and the tapering restarts
within them, so no word is silently missing because it capped out in a part the
student was never given. Build the excerpt; do not hand out a slice of a longer
reader.
