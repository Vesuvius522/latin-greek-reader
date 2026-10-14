# Vocabulary lists

The core list decides what counts as unfamiliar, so it has to match the period.
The bundled DCC list is classical, and on medieval Latin it is the wrong
instrument: on the opening of the *Gesta Francorum* it leaves 45% of tokens
outside the core, not because the prose is hard — it is plain — but because
`episcopus`, `abbās`, `ēvangelium` and `praedicāre` were never in a classical
thousand.

## Setting a period

One setting for spelling and word list together, since they are almost always
chosen as a pair:

```bash
python scripts/plan_chunks.py passage.txt --tier reader --period medieval
```

or in the page JSON: `"period": "medieval"`.

| Period | Orthography | Core lists |
|---|---|---|
| `preclassical` | `archaic` | DCC |
| `classical` | `classical` | DCC |
| `late` | `medieval` | DCC + CMS |
| `medieval` | `medieval` | DCC + CMS |
| `renaissance` | `classical` | DCC |

`--orthography` and `--core-list` still work and win over the period when given.
Setting them separately is what the period exists to prevent: the two can drift
apart, and a medieval text checked against a classical list fails silently, with
`episcopus` and `abbās` treated as unfamiliar and the page buried in glosses
nobody needs.

If a period names a list that is not installed, the tools say so rather than
falling back quietly — a missing list looks exactly like a period-appropriate
one that happens to match nothing.

**Renaissance takes the classical settings, not the medieval ones.** Humanist
Latin is deliberately classicising, which is why it fits a classical list better
than the *Gesta* does.

## The list belongs to the reader, not the text

The core list encodes what a student already knows, which is a fact about the
student. The text's date is only a proxy for it, and the tier is a second proxy —
a better one, because it says something about the reader directly.

| Tier | Lists | Because |
|---|---|---|
| `novice` | classical only, whatever the period | their vocabulary came from a grammar sequence |
| `reader` | the period's lists | fluent in this period means taught in it |
| `scholar` | all lists, cumulatively | knows the classical core and the period's |

**Bridge keeps the classical list on a medieval text, and this is not a
mismatch imposed to force more glossing.** It is the accurate answer. A novice
reader is by definition someone who has just finished a grammar sequence, and
grammar sequences are classical almost without exception. Their vocabulary is
the classical core whatever they have been handed to read next, so giving them
the medieval list would credit them with words nobody has taught them.

The consequence is a heavy page, and the tools say so. On the opening of the
*Gesta Francorum*, novice sees 41.5% of tokens as outside the core against
32.3% at reader, and the recommended chunk drops from 9 lines to 5. That is the
correct shape for a student in that position — and often the correct conclusion
is that the passage is too hard for the tier, which `plan_chunks.py` also says.

**Scholar stacks everything.** Measured on Tacitus, the words the medieval list
adds over the classical are `mīles`, `nōmen`, `ēloquentia`, `vīgintī`, `memorō`,
`cēdō` — ordinary Latin a thousand-word list had no room for, not ecclesiastical
vocabulary. Stacking it on a classical text costs nothing and spares a scholar
glosses they do not need.

## When you know the student

`assumes` names the lists a student has actually studied and overrides whatever
the period and tier would choose:

```bash
python scripts/plan_chunks.py passage.txt --tier novice --period medieval \
    --assumes assets/latin/cms_medieval_core.tsv
```

or `"assumes": ["assets/latin/cms_medieval_core.tsv"]` in the page JSON. Use it for the
cases the defaults get wrong: a course teaching ecclesiastical Latin from the
beginning produces novice readers who do know the medieval core, and a
classicist meeting the Vulgate for the first time is a scholar who does not.
Setting it silences the novice warning, since you have answered the question it
was asking.

## Periods and their lists

| Period | Orthography | Lists beyond the base |
|---|---|---|
| `preclassical` | `archaic` | `preclassical_core.tsv` |
| `classical` | `classical` | `classical_core.tsv` |
| `late` | `medieval` | `cms_medieval_core.tsv` |
| `medieval` | `medieval` | `cms_medieval_core.tsv` |
| `renaissance` | `classical` | `classical_core.tsv` |
| `contemporary` | `classical` | `classical_core.tsv`, `contemporary_core.tsv` |

Tier decides how many of these load: `novice` takes the base list alone,
`reader` the period's, `scholar` all of them. The review copy prints what a page
actually assumed, since that is the claim the page rests on.

### Renaissance needs no list of its own

Humanist and later Neo-Latin is deliberately classicising, and measurement bears
it out. What Lhomond's *Epitome* leaves unmatched is `sex`, `piscis`,
`firmamentum`, `limus` — ordinary classical words missing from a thousand-word
core, not humanist coinage. Giving `renaissance` the classical supplement took
it from 13% unmatched to 2%. A Renaissance-specific list would have been the
wrong instrument.

### Contemporary Latin does

Living Latin is the opposite case. A passage of Nuntii Latini prose scored 28%
unmatched under the classical settings, and the residue was `computatrum`,
`autocinetum`, `aeroplanum`, `telephonulum`, `interrete`, `diurnarius`,
`photographicus` — coinages no classical corpus can contain. The supplement
takes it to 2%.

It is hand-built and thin, at 113 headwords, because there is no lemmatised
corpus of contemporary Latin to count. The Vatican's *Lexicon Recentis
Latinitatis* is the standard reference and is not available as data.

## Which way to err

The two mistakes are not equal. Too small a list over-glosses: irritating,
visible, harmless. Too large a list under-glosses — the student meets a word with
no help and no sign the reader ever weighed it. **Prefer the smaller list when
unsure**, which is also why novice defaults down rather than up.

## Stacking a list

```bash
python scripts/verify_page.py page.json --core-list assets/latin/cms_medieval_core.tsv
python scripts/plan_chunks.py passage.txt --tier reader \
    --orthography medieval --core-list assets/latin/cms_medieval_core.tsv
```

Repeatable, and merged with the DCC list rather than replacing it, since the
classical core stays largely valid. A page may also name its lists in the JSON
under `core_lists`. Format: tab-separated, headword first, header row optional.

## The CMS Core Medieval Latin Vocabulary

Roughly 2,000 entries compiled by Jesse D. Billett for the Latin Committee of
the Centre for Medieval Studies, University of Toronto — the words expected of
candidates for their Level-One Latin examination. It draws on Diederich's
frequency counts, the same source behind the DCC list, so the two stack cleanly,
and its headwords are standardised to classical orthography with macrons, which
is what this skill wants: macrons are stripped on the way into a comparison and
the orthographic profile folds medieval spellings toward the same keys.

Bundled as `assets/latin/cms_medieval_core.tsv`, converted by
`scripts/import_cms_list.py`. The source PDF states no licence, but its
introduction sets out the intent plainly: entries avoid italic and boldface "so
that it can be made available in a plain-text version that will be function
across varied platforms and easily adaptable for use in, for example,
vocabulary-learning software applications." Credit the compiler and the Centre
for Medieval Studies wherever it is used.

### What it does

Measured on the opening of the *Gesta Francorum*:

| Lists | Lexical load | Difficulty |
|---|---|---|
| DCC, classical profile | 45.1% | 0.85 |
| DCC, medieval profile | 44.2% | 0.84 |
| **DCC + CMS, medieval profile** | **29.2%** | **0.69** |

Of 74 lemmas glossed by hand across six pages of the *Gesta*, **25 are in the
CMS list** — `episcopus`, `abbās`, `presbyter`, `praedicō`, `crux`, `ēvangelium`,
`obsideō`, `ovis`, `altāre` and the rest. Those are glosses a medieval reader
does not need, and a quarter of a page's apparatus recovered for words that
earn it.

Thirty-four remain unlisted, and they are the right ones to keep: `bāiulō`,
`pigritor`, `sermōcinor`, `quantōcius`, `apostolicus`, `archiepiscopus`,
`crēbrēscō`, `scapula`, `kalendae`. Vocabulary specific to a crusade chronicle
rather than to medieval Latin generally.

### Do not use it on classical texts

It lowers Tacitus from 39.7% to 32.8% as well, which is wrong: it would assume a
student reading the *Annals* knows medieval vocabulary. The flag is per project
for that reason. Match the list to the text.

## Why there is no generated list here

Deriving one by frequency from a corpus was tried and abandoned. Without a
lemmatiser the counts are of surface forms, and the stem matching used elsewhere
is too weak to collapse them: the top of a Vulgate-derived list came out as
`est`, `eius`, `dīxit`, `ait`, `omnēs` — words every reader knows, occupying the
space the list exists to fill — and `Israël` split at the diaeresis into `isra`
and `l`. A hand-built list from people who teach the period is worth far more
than a generated one.

## When no list fits

The vocabulary cap is a poor substitute. Tested on six pages of the *Gesta*, it
cut nothing at all: of 82 headwords, 74 appeared on a single page. A cap trims
words met *often*, and the difficulty of a period-mismatched list is breadth —
a long tail of distinct words, each met once. See `references/vocabulary-policy.md`.
