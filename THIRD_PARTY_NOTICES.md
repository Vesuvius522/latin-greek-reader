# Third-party notices

The MIT license in `LICENSE` covers the original code, skill instructions,
documentation, and original assets in this project. It does not relicense the
third-party material identified below. Preserve the applicable notices and
terms when sharing those files or adaptations of them.

## Vocabulary and linguistic data

The following attributions and terms are recorded in the supplied package.
They describe the data separately from the project's MIT-licensed code.

| Files | Attribution / source | Terms recorded in the package |
|---|---|---|
| `assets/latin/dcc_core_latin.tsv` | Christopher Francese and the Dickinson College Commentaries team; [DCC core vocabulary](https://dcc.dickinson.edu/vocab/core-vocabulary) | [CC BY-SA 3.0 Unported](https://creativecommons.org/licenses/by-sa/3.0/) |
| `assets/greek/dcc_core_greek.tsv` | DCC Greek Core Vocabulary, via the machine-readable copy maintained by ncrt035 | CC BY-SA 3.0 Unported |
| `assets/latin/forms.tsv`, `assets/latin/names.tsv`, `assets/latin/classical_core.tsv` | Perseus Ancient Greek and Latin Dependency Treebanks | CC BY-SA 3.0 Unported |
| Greek forms, core supplements, and names under `assets/greek/`, except original `constructions.tsv` | Perseus dependency treebanks; MorphGNT for Koine-derived data | CC BY-SA 3.0 Unported, as recorded in the package; preserve each file's source information |
| `assets/latin/cms_medieval_core.tsv` | Jesse D. Billett, Centre for Medieval Studies, University of Toronto | No explicit license stated; see below |

The package describes the Koine data as derived in part from MorphGNT's
annotation of the SBL Greek New Testament. The annotation and underlying text
have distinct terms; consult the upstream notices if redistributing the text
itself. This project does not grant additional rights to that text.

## CMS medieval vocabulary

The source document states:

> The intent has been for each entry to be clear without the use of different typefaces (such as italic or boldface), so that it can be made available in a plain-text version that will be function across varied platforms and easily adaptable for use in, for example, vocabulary-learning software applications.

The maintainer includes the converted plain-text list for this stated
educational-software purpose, interpreting the paragraph as supporting that
use. The source supplies no explicit license. The list is not relicensed under
MIT; its authorship and this source statement remain separate from the project
license. The paragraph does not specify the full scope of downstream
redistribution rights.

Credit: Jesse D. Billett and the Centre for Medieval Studies, University of
Toronto. Conversion tool: `scripts/import_cms_list.py`.

## Cardo fonts

`assets/fonts/Cardo-Regular.ttf`, `Cardo-Italic.ttf`, and `Cardo-Bold.ttf`:
Copyright (c) 2002–2011 David J. Perry. Licensed under the SIL Open Font License
1.1. The full supplied license and copyright notice are preserved in
`assets/fonts/OFL.txt`. These fonts are excluded from the project MIT license.

## Original assets

The original Latin preclassical and contemporary cores, archaic forms, and
Latin/Greek construction definitions are covered by MIT. Third-party-derived
assets listed above retain their separate terms even if reformatted or
processed by this project's scripts.

## Optional data not bundled

`assets/macrons.txt` and full dictionary files are not included. Adding them
does not make them MIT-licensed; preserve their own provenance and terms.
See `references/data-sources.md`.
