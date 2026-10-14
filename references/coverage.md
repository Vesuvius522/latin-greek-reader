# Coverage

How much of a passage the tooling recognises, why it falls short, and what
actually moves it.

## The gap is three problems, not one

Measured on real pages, an unmatched form is one of:

1. **A proper name.** Not vocabulary a student learns — it belongs in
   `skipped_non_core` on the page. But the difficulty measure counted every one,
   and a historical narrative is full of them: six of the fourteen unmatched
   forms in the opening of the *Anabasis* were Darius, Cyrus, Artaxerxes and a
   plain called Kastolos.
2. **A matching failure.** An inflected form of a word that *is* in the list.
3. **A genuine vocabulary gap.** The list does not contain the word, usually
   because it is drawn from the wrong period.

They need different fixes, and mistaking one for another wastes effort. The
measurement to run first is the decomposition, not the total.

## Names

`assets/<language>/names.tsv` holds attested forms of proper names — 8,088 Greek,
1,646 Latin, harvested from the Perseus treebanks. They are set aside by the
difficulty measure rather than counted as difficulty.

Names inflect, so a list of nominatives catches almost nothing: `Δαρείου` never
meets `Δαρεῖος`. The forms are enumerated like any other paradigm.

### The table is bounded by its corpus

A name from a text the treebanks do not contain is missed — Parysatis and
Kastolos in the *Anabasis*, Lavinia in the *Aeneid*. Both languages capitalise
proper nouns, so the difficulty measure treats any capitalised word that is not
sentence-initial as a name, which supplies what the table lacks.

Position is why this cannot live in the folding layer: that sees one word at a
time and has lost the sentence. Sentence-initial words are excluded, since they
are capitalised for position rather than for being names.

Together: *Aeneid* 1.1–4 falls to a gap of one, and the *Anabasis* opening to
six, none of which is a name.

## Matching

`assets/<language>/*forms.tsv` holds attested inflected forms of core headwords.
See `references/greek.md` for the Greek tables and why they are split by dialect.
Latin has one, of 8,099 forms from the Perseus Latin treebank.

Coverage is effectively complete in both. Latin: 976 of 1,004 core headwords have
attested forms. Greek reports 540 of 1,364, but that figure is an artefact of
splitting multi-word entries — the "missing" ones are `τό`, `αὐτή`, `ἔσομαι`,
`εἶναι`, `οὐχ`, alternate forms and principal parts whose paradigms hang on the
canonical lemma.

**Only forms of core headwords are kept.** That bounds the tables and means they
cannot cause a false acceptance: every entry is by construction a form of a word
the student is assumed to know. Adding 22,000 Greek forms left false acceptance
on Hebrews unchanged at 11%.

After the forms tables, matching failures are close to zero. On Xenophon every
remaining unmatched form is either a name or genuinely absent from the list.

## Vocabulary

This is what is left, and the only lever on it is a list that fits the text.

`scripts/build_supplement.py` derives a frequency-ranked supplement from a
lemmatised corpus, keeping only lemmas absent from the base list and excluding
names.

**This was tried for Latin once and abandoned.** Without a lemmatiser the counts
are of surface forms, and the top of a Vulgate-derived list came out as `est`,
`eius`, `dīxit`, `ait`, `omnēs` — words every reader knows, filling the space the
list exists for. A treebank removes the objection: it counts lemmas, because a
human annotated them.

| Supplement | From | Covers of out-of-base tokens |
|---|---|---|
| `greek/homeric_core.tsv` | Homer, Hesiod, the Hymns | 55% |
| `greek/attic_core.tsv` | Attic prose and drama | 37% |
| `greek/ionic_core.tsv` | Herodotus | 59% |
| `greek/koine_core.tsv` | Polybius, Diodorus | 61% |
| `latin/classical_core.tsv` | the Perseus Latin treebank | 58% |

Loaded by variety **and by tier**, like every other list: `novice` gets the base
list alone, `reader` the variety's supplement, `scholar` all of them. A
supplement is a claim that the student knows those words, so it follows the same
rule as the CMS medieval list — see `references/vocabulary-lists.md`.

Machine-derived supplements are a fallback, not an equal. A hand-built list from
people who teach the period — the DCC lists, the CMS medieval vocabulary — is
worth more than a frequency count, because it reflects what is worth learning
rather than what happens to be common. Use one where it exists.

## What it bought

| Passage | Before | After |
|---|---|---|
| *Iliad* 1.1–5, `homeric` | 46% | **25%** |
| Xenophon *Anab.* 1.1, `attic` | 38% | **13%** |
| *Aeneid* 1.1–4, `classical` | 15% | **4%** |
| *Gesta* I.i, `medieval` | 23% | **23%** |

The *Gesta* row is the control and the point of the exercise. A classical
supplement cannot help medieval Latin, and it did not. Coverage improves where
the list fits the text, and nowhere else — which is why the decomposition has to
come before the work.

## Minimising is the wrong objective

Names and matching failures are **errors**: the tooling failing to recognise
something it should. Drive those toward zero.

Vocabulary is not an error. It is a **calibration**, and the target is accuracy
rather than coverage. A word should go unrecognised exactly when the student
does not know it — no more and no less. A page with nothing unrecognised has no
vocabulary section, which is to say it is not a reader.

The two mistakes are not symmetrical, and this governs every decision here:

- **Recognising too little** over-glosses. Irritating, visible on the page, and
  harmless.
- **Recognising too much** under-glosses. The student meets a word with no help
  and no sign the reader ever weighed it.

So a supplement is not free just because it raises coverage. It is a claim that
the student knows those five hundred words, and it should be believed only where
that is true — which is why supplements load by variety and by tier, and why
`novice` gets none of them.

## Compounds: a lever worth declining

A tempting fourth category. Strip a known prefix, check the simplex, and
`μεταπέμπεται` and `ἀπέδειξε` both resolve — two of the eight forms still
unmatched in the *Anabasis* opening.

**Do not.** Those two are precisely the words whose sense is not predictable
from their parts: μεταπέμπομαι is *send for, summon*, not *send after*, and
ἀποδείκνυμι here is *appoint*, not *show away*. A reader who decomposes them
gets the wrong meaning confidently, which is worse than not knowing.

Compounding is productive in both languages and mostly transparent, which is
what makes the idea attractive. The exceptions are lexicalised, common, and
exactly what a gloss is for. Better to leave them unrecognised and let the
drafter decide.

## A side effect worth expecting

Better coverage turns silence into failures. Words previously unmatched are now
recognised as core, so glossing them needs a stated reason, and seven existing
sample pages failed on `core-exclusion` the moment the tables loaded — `ōra`,
`multum`, `altum`, `suō`, `sitis`, `opēs`. Every one deserved the gloss and
merely needed the justification written down.

That is the check working. A gloss on a word the student knows should always
have said why.
