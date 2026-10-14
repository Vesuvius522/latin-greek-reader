# Data sources

## Required: DCC Core Latin Vocabulary

**File:** `assets/latin/dcc_core_latin.tsv`
**Source:** Dickinson College Commentaries — https://dcc.dickinson.edu/vocab/core-vocabulary
**License:** Creative Commons Attribution-ShareAlike 3.0 Unported
**Credit:** Christopher Francese and the DCC team, 2012–13

Roughly 1,000 headwords representing the most common lemmas in Latin. DCC reports these generate about 70% of word forms in a typical text — around 91% for Caesar's *Gallic War* and 81% for the *Aeneid*.

This list is the skill's definition of "a word the student already knows." Everything not on it gets glossed. Without the file, the skill has no principled selection rule and should refuse to run rather than improvise.

**Expected format:** tab-separated, headword in the first column, one per line. A leading header row is fine — the checker skips any row whose first cell is `headword` or `lemma`. Macrons in the source are fine; the checker strips them before comparing.

Download from the DCC vocabulary page, which offers several formats, and save as `assets/latin/dcc_core_latin.tsv`.

## Optional: macron table

**File:** `assets/macrons.txt`
**Source:** https://github.com/Alatius/latin-macronizer — `macrons.txt` in the repository root
**License:** the surrounding project is GPLv3; see the note on licensing below

A lookup table of macronized forms from Johan Winge's Latin Macronizer. The full macronizer needs compiled dependencies and a database, which won't run in a sandboxed skill environment — but this plain text table will, and it's enough to check vowel lengths on headwords.

When present, the checker compares each headword's macronization against the table and raises `check-macron` on disagreements. When absent, macron checking is skipped and the checker says so.

## Dictionary

The skill does not bundle a dictionary. Lewis & Short entries run to hundreds of lines for common words, and a student gloss is under ten words — the compression is the work, and it needs judgment about the context, not a lookup.

If you want dictionary grounding, the Perseus digitizations are the standard source:

- **Lewis & Short**, *A Latin Dictionary* (1879) — https://github.com/PerseusDL/lexica
- **Elementary Lewis** — shorter entries, closer to what a student reader needs

Both are distributed by Perseus under Creative Commons Attribution-ShareAlike. Verify the exact version on the specific files you download: published descriptions vary between CC BY-SA 3.0 and 4.0, and at least one derivative circulates under a non-commercial variant. Some Perseus XML additionally asks that you offer modifications back to the project.

## Licensing summary

Attribution-ShareAlike licenses **do not** prohibit charging for a work. They require credit and require that adaptations of the licensed material carry compatible terms. If this skill is distributed, it should carry:

- credit to Dickinson College Commentaries for the core vocabulary
- credit to Johan Winge for macron data, if the macron table is bundled
- credit to the Perseus Digital Library for any dictionary data

GPLv3 on the macronizer is copyleft over *code*. Bundling only the `macrons.txt` data file is a different question from bundling the program, and the answer isn't obvious. If distributing publicly, get the licensing checked properly rather than relying on this summary — none of this is legal advice.

## A note on what isn't here

The full pipeline this skill approximates would run LatinCy — a spaCy pipeline for Latin reporting about 97% POS tagging accuracy and 95% lemmatization — to handle tokenizing, lemmatizing, and parsing before any drafting happened. That model is far too large to bundle in a skill.

So in this environment, the lemmatization and morphological analysis come from the model's own reading of the Latin, which is less reliable than a trained parser. This is the reason the confidence flags and the teacher review step are not optional politeness. They are carrying the weight that a parser would otherwise carry.

If accuracy matters more than portability for a given use, run the full pipeline locally instead.

## CMS medieval vocabulary

`assets/latin/cms_medieval_core.tsv`: The CMS list is included for the educational-software purpose stated in its source document. It has no explicit license and is excluded from the project MIT license. Credit Jesse D. Billett and the Centre for Medieval Studies, University of Toronto. See the root `THIRD_PARTY_NOTICES.md` for the exact source paragraph and the maintainer’s interpretation.
