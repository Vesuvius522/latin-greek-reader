# Orthography

Latin is spelled differently in different centuries, and a core vocabulary list
is a list of spellings. Text that spells its words another way will not match,
and **every failure to match becomes a word the page glosses as unknown** — so a
medieval reader spends apparatus defining `omo` to a student who knows `homo`
perfectly well.

Profiles fold spelling variants so matching sees through them.

```bash
python scripts/verify_page.py work/p1.json --orthography medieval
python scripts/plan_chunks.py passage.txt --tier novice --orthography medieval
```

Or set it once in the page JSON:

```json
{ "orthography": "medieval" }
```

## Two rules

**Folding is convergent, not corrective.** The text's spelling and the core
list's spelling pass through the same function and must land on the same key.
The key need not be a real word — `gratia` and `gracia` both fold to `gracia`,
and it does not matter which direction wins, only that they agree.

**The printed text is never folded.** Students read exactly what the source has.
Folding happens on the way into a comparison and nowhere else. A folded form
reaching a page is a bug. This is also why `source_text` fidelity checking is
unaffected: that compares the page against the source verbatim, not by key.

## Profiles

**`classical`** (default) — strips macrons, lowercases, folds `u`/`v` and
`i`/`j`. Those two are editorial conventions rather than features of the
language, so they fold in every profile.

**`medieval`** — adds `ae`/`oe` → `e`, `ti` → `ci` before a vowel, `ph` → `f`,
`th` → `t`, `y` → `i`, unstable initial `h`, and `michi`/`nichil` by name. `ch`
is *not* folded to `h` generally, which would wreck `pulcher`; the two common
words are handled individually instead.

**`archaic`** — `-ai` genitives, early `-os`/`-om` endings, `ss` → `s`,
`ei` → `i`, and a small word table (`quom`, `duellum`, `quoius`). Partial. See
the caution below.

## What folding costs

Folding is lossy. Measured against the 1,004-word core list:

| Profile | Colliding keys | Headwords lost | Examples |
|---|---|---|---|
| classical | 0 | 0 (0.0%) | — |
| medieval | 3 | 3 (0.3%) | `abeō`/`habeō`, `aequus`/`equus`, `caedō`/`cēdō` |
| archaic | 3 | 3 (0.3%) | same |

Three merges in a thousand, and they are exactly the ones the rules predict:
dropping initial `h` merges `abeō` with `habeō`, and `ae` → `e` merges
`aequus` with `equus` and `caedō` with `cēdō`.

This is why profiles are opt-in. Those merges are right for a scribe who wrote
the words identically and wrong for Cicero, so `classical` stays the default.

## What folding recovers

The Johannine Prologue respelled with medieval conventions, matched against the
core list:

| Text | Profile | Unmatched | Broken by spelling alone |
|---|---|---|---|
| classical | classical | 69% | — |
| medieval | classical | 70% | **10** |
| medieval | medieval | 67% | **0** |

All ten spelling-induced failures recover. Difficulty scoring recovers with
them: the medieval text scores 20.3% lexical under the medieval profile, exactly
what the classical text scores under the classical one.

## What folding cannot do

Tested on the opening of the *Gesta Francorum*, a genuinely medieval text with
genuinely medieval spellings — `predicare` for *praedicare*, `presbiteris` for
*presbyteris* — the medieval profile recovered **nothing**. Unmatched forms were
73 under either profile.

The reason is worth understanding before reaching for a profile. Folding only
pays where the classical spelling of the word is in the core list. Checked
against DCC: `praedicō`, `presbyter`, `ēvangelium`, `cotīdiē`, `sepulchrum`,
`episcopus`, `abbās`, `dēnārius` — **none** of them are there. These words are
not classical words in medieval dress. They are medieval vocabulary, and no
amount of respelling will find them in a classical list.

So the two problems are separable, and this is the one that matters more:

- **medieval spelling of classical words** — the profile fixes this, and it is
  what a classicising or Renaissance text mostly presents
- **medieval vocabulary** — the profile is irrelevant; the fix is a different
  core list

The *Gesta* scores 45% of tokens outside the DCC core and a difficulty of 0.85,
which is not a statement about the Latin — the prose is plain — but about the
mismatch between a crusade chronicle and a classical word list. Until a
patristic or medieval core list exists, expect pages on such texts to gloss
heavily and to need editorial judgment about which glosses are worth the space.

## `archaic` was the wrong instrument, and is now a smaller part of the answer

Old Latin was originally handled by a folding profile alone, on the assumption
that its difficulty is orthographic. Tested against Plautus, that assumption was
wrong twice over.

**The profile made things worse than no profile at all** — 20% of forms
unmatched against 17% under plain `classical`. It carried an `ae` → `e` rule,
which is the *medieval* monophthongisation copied into the wrong profile: Old
Latin turns `ai` into `ae`, and the change in the other direction is centuries
later. It broke `aedis` and `deaeque` while fixing nothing. That rule is gone.

**Folding could never have reached the real difficulty.** Old Latin differs
morphologically, and the differences are suppletive and sigmatic rather than
orthographic — `siem` for `sim`, `faxit` for `fecerit`, `duim` for `dem`,
`dicier` for `dici`, `faciundum` for `faciendum`. No spelling rule turns one into
the other, because they are not spellings of the same form.

The instrument that does work is the one the Greek work produced: an enumerated
forms table. `assets/latin/archaic_forms.tsv` holds 128 documented forms of 42
lemmas, hand-built because no lemmatised Old Latin corpus is freely available —
the Perseus Latin treebank has Cicero, Caesar, Ovid and Petronius, and no Plautus
or Terence.

| Handling | Plautus, forms unmatched |
|---|---|
| `classical`, no help | 20% |
| `archaic` folding as first written | 20%, and worse than nothing before the fix |
| `archaic` folding, corrected | 18% |
| **`archaic` folding + forms table** | **15%** |

## What Old Latin still lacks

**Vocabulary.** The residue is Plautine diction — `erus`, `pilleus`, `pultāre`,
`lumbifragium`, `edepol`. A supplement would fix it, and there is no lemmatised
corpus to derive one from, so it would have to be hand-built like the forms
table.

**Metre.** Plautus is iambic senarii and trochaic septenarii, with *brevis
brevians* and prosodic archaisms that no scansion this skill could offer would
handle. Set `"form": "verse"` for the line handling; the metre itself is out of
scope, as it is for Latin verse generally.

**A judgment about the tier.** Old Latin is specialist reading. `novice` gets the
classical core alone, which is right as far as it goes, but a novice meeting
Plautus is implausible in a way that a novice meeting the Vulgate is not.
