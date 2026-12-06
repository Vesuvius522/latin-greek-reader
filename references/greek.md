# Greek

Set `"language": "greek"` on the page. Everything language-specific lives in
`assets/greek/`; the scripts are shared, because almost none of the machinery
was ever about Latin.

Current package: Greek profiles, dialect-specific forms, core vocabulary lists, grammar definitions, and shared rendering/checking tools are bundled. Set `language: greek` and the appropriate dialect in `period`.

The measurements and development observations below are historical reports, not fresh validation of this release. Later sections supersede earlier gaps: Koine, Attic, Ionic, and Homeric core lists are now included.

## What is in place

- **`language` field and per-language assets.** `assets/latin/` and
  `assets/greek/`, with fonts shared. Cardo carries full polytonic Greek in all
  three weights, so nothing typographic was needed.
- **Greek folding profiles** — `attic`, `koine`, `ionic`, `homeric`.
- **The DCC Greek core**, 524 entries yielding 1,377 headwords, CC BY-SA 3.0.
- **An irregular-forms table**, 24 paradigms and 341 forms.
- **38 Greek constructions** with standing definitions.

## Diacritics: where the Latin approach must not be copied

Latin macrons strip for free. Greek accents do not, and the policy is
deliberate:

- **Accents are stripped.** They cannot be kept: an enclitic shifts the accent of
  the word before it (`λόγος` becomes `λόγός`), so an accented key matches
  nothing reliably.
- **Breathings and iota subscript are kept.** They separate real words that
  accents alone do not — `ἡ` from `ἠ`, and the subscript marks a case ending.
- **`τίς` and `τις` therefore merge**, interrogative with indefinite. This is
  accepted. For deciding whether a word is in the core list both are words the
  student knows; the distinction belongs to the gloss and never belonged to the
  matcher.

Measured cost on the Greek core list: **13 collisions in 1,377 headwords,
0.9%** — `εἰμί`/`εἶμι`, `κρίνω`/`κρινῶ`, `ποτε`/`πότε`, `που`/`ποῦ`. Latin's
equivalent is 0.3%, and the difference is exactly what one would expect.

**Unicode normalisation is mandatory.** `ᾳ` is either U+1FB3 or alpha plus
U+0345; the two are visually identical and compare unequal. Every Greek string
is decomposed before anything else happens. Final sigma folds to medial.

## Dialect folding

`-σσ-`/`-ττ-` and `-ρσ-`/`-ρρ-` fold in **every** Greek profile, not only the
Ionic ones. The alternation marks a dialect, but the core list has a dialect of
its own — DCC prints `πράσσω` and `θάλασσα` — so an Attic text writing `πράττω`
and `θάλατταν` would otherwise miss its own vocabulary list.

The genuinely dialectal folds belong to `ionic` and `homeric`: `-εσσι` to
`-οις`, `-οιο` to `-ου`, and Ionic `η` back to Attic `ᾱ` after ε, ι, ρ. Under
`ionic`, `πρήσσω` and `πράττω` meet; under `attic` they correctly do not.

Folding runs on both the text and the list, so over-folding costs false merges
and never false misses. `νηῦς`/`ναῦς` is not covered — a different history from
the productive rule.

## Matching inflected forms

Greek defeats prefix matching in ways Latin does not: the augment prefixes the
word, so `ἐγένετο` shares no opening with `γίνομαι`; reduplication does the same
in `γέγονεν`; verbs change stem, as `ἐλάβομεν` beside `λαμβάνω`; and contract
verbs merge their endings.

So Greek leans on an **attested-forms table** rather than a stemmer.
`assets/greek/forms.tsv` holds 4,229 forms of 468 core headwords, harvested from
MorphGNT's lemmatisation of the New Testament. Enumerating what a corpus
actually attests sidesteps the whole problem, and is possible only because such
a corpus exists for Greek.

A stemmer backs it up, with two guards found by measurement:

- **No stem shorter than three characters, and none from a headword under four.**
  A first attempt allowed two-letter stems so `θεός` could reach `θεόν`. Tested
  against Hebrews it accepted **63%** of the lemmas lying outside the DCC 500,
  because particles — `γε`, `τε` — became stems matching every word beginning
  with those letters, and `γεωργέω` counted as known on the strength of `γε`.
- **A stem must cover 60% of what it matches, or be five characters itself.** A
  flat ratio alone was too blunt the other way: `πιστευ-` covers only 55% of
  `πιστεύουσιν` and was refused.

Measured together: **10% false acceptance** on Hebrews, against 63% before.

One bug worth recording, because it failed silently: folding turns final sigma
into medial, so endings written with `ς` matched nothing at all and no noun
stemmed. `ἄνθρωπος` folds to `ἀνθρωποσ`.

## Elision

`δι᾽` for `διά` is restored before matching. Greek elides far more than Latin
and writes the apostrophe, so it is spelling rather than metre, and the
tokeniser keeps the apostrophe rather than discarding it as punctuation. The
table covers the prepositions, `δ᾽`, `τ᾽`, `ἀλλ᾽`, `οὐδ᾽`, and the aspirated set
— `ἐφ᾽`, `καθ᾽`, `μεθ᾽`, `ἀνθ᾽`, `ὑφ᾽` — which is elision plus assimilation to a
following rough breathing and would otherwise be missed twice over.

## Where it stands

John 1.1–18 under `koine`: **22% of forms unmatched**, and every one is either a
proper noun or genuinely outside the DCC 500. At token level it scores 12.3%
lexical, against 20.1% for the Vulgate of the same passage against the DCC Latin
list.

The stragglers say what the next step is. `ἐξουσία`, `θέλημα`, `σάρξ`,
`μαρτυρία`, `ζωή` are all absent from the DCC 500 — which is drawn from a
classical corpus, so Koine-frequent vocabulary falls outside it. This is exactly
the *Gesta Francorum* problem: a period-mismatched list. **Greek wants a Koine
supplement the way Latin wanted the CMS medieval list**, and the same
`--core-list` mechanism is already there to take it.

## A page that works

`Xenophon, Anabasis 1.1.1–3` at `reader`, `attic` profile: 9 lines, 16 glosses,
8 notes, 88% of a sheet. Attic prose is what the DCC list is drawn from, and it
handles it: 32.1% of tokens outside the core, difficulty 0.49, and of 17
unmatched forms 7 are proper nouns — so 26% of the real vocabulary, close to the
22% for Koine John.

The notes are what an Attic reader needs and a Koine-trained one will not have:
the genitive of origin with γίγνονται, the **dual** τὼ παῖδε ἀμφοτέρω, the
supplementary participle in παρὼν ἐτύγχανε, attraction of the relative in τῆς
ἀρχῆς ἧς, the intransitive root aorist κατέστη, and the oblique optative
ἐπιβουλεύοι.

One known gap: `γίγνονται` goes unmatched because its stem `γιγν` is four
characters and the guard accepts a short stem only at five. Lowering the
threshold to four nearly doubles false acceptance, from 10% to 18%, so the word
is glossed instead — defensible at `reader`, since "be born of" is not the sense
expected.

## The forms tables

Four tables, one per dialect, loaded according to the profile:

| Table | Source | Headwords | Forms |
|---|---|---|---|
| `attic_forms.tsv` | Thucydides, Plato, Lysias, Sophocles, Aeschylus, and the Atticising prose of Plutarch, Athenaeus and Aesop | 540 | 9,761 |
| `homeric_forms.tsv` | Homer, Hesiod, the Homeric Hymns | 438 | 6,886 |
| `ionic_forms.tsv` | Herodotus | 468 | 2,882 |
| `forms.tsv` | the New Testament, Polybius, Diodorus | 482 | 3,041 |

Built by `scripts/import_greek_forms.py` from the Perseus Ancient Greek
Dependency Treebank — 1.1 million lemmatised words — and by
`scripts/import_greek_core.py` for the Koine table from MorphGNT.

**Only forms of core headwords are kept.** That bounds the tables and, more
importantly, means they cannot cause a false acceptance: every entry is by
construction a form of a word the student is assumed to know. Measured, false
acceptance on Hebrews stayed at 11% after adding 22,000 forms. Coverage is the
only thing they change.

**They are separated by dialect all the same.** A Homeric form counting as known
under an Attic profile would understate difficulty for a student who has never
read Homer. An `ionic` reader is assumed to know Attic, so that profile loads
both tables.

Effect on Xenophon: 38% of forms unmatched before, **31%** after, and `γίγνονται`
and the dual `τὼ` now match rather than needing a gloss. Of the fourteen still
unmatched, seven are proper nouns and the other seven — `πεδίον`, `σατράπης`,
`ἀθροίζω`, `ὑποπτεύω`, `ἀσθενέω`, `μεταπέμπω`, `ἀποδείκνυμι` — are genuinely
absent from the DCC 500.

## Homer needs its own vocabulary, not its own forms

*Iliad* 1.1–5 scores 61% unmatched under `homeric` and 64% under `attic`. The
forms table barely moves it, which says the difficulty is vocabulary rather than
matching: `μῆνις`, `οὐλόμενος`, `ἴφθιμος`, `ἕλωρ`, `οἰωνός` are simply not in a
classical 500.

This is the *Gesta Francorum* lesson again, and the answer is the same — a
period-appropriate core list, stacked with `--core-list`. Pharr's own *Homeric
Greek* carries such a list, and Homeric frequency lists exist.

## Sources

- DCC Greek Core Vocabulary, Christopher Francese and the Dickinson College
  Commentaries team, CC BY-SA 3.0. Converted by `scripts/import_greek_core.py`
  from the machine-readable copy maintained by ncrt035 under the same licence.
- Irregular forms derived from MorphGNT's lemmatisation of the SBL Greek New
  Testament. SBLGNT text CC BY 4.0; MorphGNT annotation CC BY-SA 3.0.


### Learned Byzantine prose

For an Atticising author such as Anna Komnene, set `language: greek` and
`period: medieval`. This uses Attic spelling matching and an Attic vocabulary
starting point (the novice tier keeps just the DCC Greek core). It does not
change the printed edition, assume a dedicated Byzantine word list, or model
vernacular and regional forms. Check period senses and override what the
reader is assumed to know when needed. The same period in Latin still uses
the Medieval Latin profile.

### Early modern and regional Greek
With `language: greek` and `period: renaissance`, the reader uses Greek
matching and an Attic core vocabulary starting point, rather than the
Neo-Latin settings. This is sufficient to examine a Cretan text without
discarding its words, but is not a vernacular Greek lexicon. Verify regional
senses and historical verb forms, and substitute the intended learner's
assumed list if appropriate. Retain the edition's spelling.
