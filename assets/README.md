# Data files

Bundled vocabulary and forms live under `latin/` and `greek/`; fonts live under `fonts/`. See `references/data-sources.md` and the root README for sources and notices.

## dcc_core_latin.tsv  (required)

DCC Core Latin Vocabulary — roughly 1,000 headwords, the skill's definition of
"a word the student already knows." Download from
https://dcc.dickinson.edu/vocab/core-vocabulary and save here.

Tab-separated, headword in column one. A header row is fine.

Licensed CC BY-SA 3.0. Credit: Christopher Francese and the Dickinson College
Commentaries team.

Without this file the skill has no principled way to decide what counts as
unusual vocabulary, and should refuse to run rather than guess.

## macrons.txt  (optional)

Macron lookup table from https://github.com/Alatius/latin-macronizer
(`macrons.txt` in the repository root). Enables vowel-length checking on
headwords. Credit: Johan Winge. See the licensing note in
`references/data-sources.md` before redistributing.

---

**Note on the bundled TSV.** `dcc_core_latin.tsv` in this folder is a
reformatting of the DCC Core Latin Vocabulary (1,004 headwords derived from the
997 published entries; alternates like `ā ab abs` are split into separate keys,
principal parts are not). As an adaptation of CC BY-SA 3.0 material it carries
the same licence. Credit: Christopher Francese and the Dickinson College
Commentaries team.


---

## constructions.tsv

Canonical construction names with a standing definition for each, used to check
the `construction` field on notes and to build the grammar appendix.

Shipped rather than generated because these definitions are corpus-independent:
what a purpose clause is does not change with the passage. Extend the file as
new constructions come up — a name with no definition is reported and omitted
from the appendix, never padded in as a bare pointer.

---

## cms_medieval_core.tsv

The CMS Core Medieval Latin Vocabulary — 1,983 entries compiled by Jesse D.
Billett for the Latin Committee of the Centre for Medieval Studies, University
of Toronto, drawing on the same Diederich frequency counts behind the DCC
classical list. Converted from the published PDF by
`scripts/import_cms_list.py`.

Use it stacked on the DCC list rather than instead of it, since the classical
core stays largely valid:

```bash
python scripts/verify_page.py page.json --period medieval
```

### On including it here

The CMS list is included for the educational-software purpose stated in its source document. It has no explicit license and is excluded from the project MIT license. Credit Jesse D. Billett and the Centre for Medieval Studies, University of Toronto. See the root `THIRD_PARTY_NOTICES.md` for the exact source paragraph and the maintainer’s interpretation.

`scripts/import_cms_list.py` converts a supplied PDF.

---

## Text sources used in the sample pages

Some sample pages take their text from the Dickinson College Commentaries
edition of the *Gesta Francorum*, edited by William Turpin (2025), CC BY-SA 3.0.
That text is Rosalind Hill's, with macrons added and **classical spellings
substituted for medieval ones** — so it differs from the Latin Library text used
by the earlier Gesta pages in this repository, which keeps the medieval
orthography. Neither is wrong; they are different editorial policies, and a
reader built from one should not be spliced with a reader built from the other.
