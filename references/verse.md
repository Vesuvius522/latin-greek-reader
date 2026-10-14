# Verse

Set `"form": "verse"` on the page. Four things change, and the reason is the
same in each: **in prose the line break is the typesetter's, in verse it is the
poet's.** Everything the prose path does by moving a line break is unavailable.

## Lines are given, never re-wrapped

Supply the lines as the edition has them, one verse line to one entry. Nothing
in the skill re-flows them, and nothing should: a hexameter is a unit of
composition, and breaking it at 68 characters would destroy the thing the
student is meant to be reading.

## Line numbers are the citation

`number_lines.py` leaves verse pages alone. "Aeneid 1.1" *names* a line;
renumbering it to suit the pagination would make every note and every
cross-reference point at a line no one else can find. Prose line numbers are a
typesetting artefact and may be reassigned freely — verse numbers may not.

Number them from the edition, and let them run non-contiguously if your
selection does.

## Note anchors may cross one line end

An anchor in prose must sit wholly on the line it cites, and one that spills
over is fixed by moving the break. Verse has no such remedy, and a clause
running past the line end is not a fault but the most characteristic thing verse
does. So a verse anchor may reach into the **following** line.

Two limits hold it in place:

- it must still **begin** on the line it cites, or it points nowhere
- it may reach one line on, not two

Both are enforced. A note on *Troiae qui primus ab oris Italiam* verifies at
Aeneid 1.1; the same anchor beginning at *Italiam* does not.

## More lines fit a sheet

The tier baselines were calibrated on prose lines of roughly 68 characters. A
hexameter runs nearer 45, so the same count of verse lines fills about two
thirds of the page. `plan_chunks.py --form verse` scales the recommendation by
1.4 and reports the answer in verse lines.

The line is still the unit. It is simply a smaller one.

## A long line hangs rather than wraps

Where a verse line does exceed the measure, its remainder is indented well in,
so the eye reads it as the tail of the line above rather than as another line of
poetry. Without this a wrapped hexameter silently becomes two lines on the page
and one in the numbering, and a student counting down from the last printed
number lands in the wrong place.

## Metre is not scanned

There is no automatic scansion, and this is deliberate rather than pending.
Quantitative metre needs vowel lengths, which the running text does not carry —
Latin texts are printed without macrons — and adding them means the full
macronizer apparatus plus positional-length rules plus the elisions that the
metre itself determines. It is a project in its own right.

What the skill does support is metrical notes written by hand, and the verse
constructions in `assets/latin/constructions.tsv`: `elision`, `synizesis`,
`metrical lengthening`, `enjambment`, `hyperbaton`, `interlocking word order`,
`tmesis`, `anastrophe`, `hendiadys`, `poetic plural`, `patronymic` and the rest.

Record the metre in `chapter_title` if it is worth having on the page —
"Aeneid I (dactylic hexameter)".

## Word order carries more of the difficulty

`plan_chunks.py` measures vocabulary, subordination and sentence length. In
verse a fourth factor — dislocated word order — does much of the work and is not
measured at all, so a verse score understates the difficulty relative to prose
at the same number. Expect to want more notes than the tier's floor suggests,
and expect most of them to be about which words go together.
