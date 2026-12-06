# Latin and Greek Reader

Turn a Latin or ancient Greek passage into a classroom handout in the Pharr
format: the source text at the top, vocabulary glosses in the middle, and
grammar notes at the bottom. Paste a passage from your chosen edition and tell
the assistant who will read it. The skill can produce a printable student
copy and a separate review copy for you.

### Choose a student tier

- **Novice (`novice`)** — For students who have finished introductory grammar
  and are starting continuous reading. Use shorter passages, more vocabulary
  help, and brief notes on essential constructions.
- **Reader (`reader`)** — For students who can follow continuous prose.
  Give them longer passages and focus the notes on idiom and difficult syntax.
- **Scholar (`scholar`)** — For advanced readers who benefit from deeper
  linguistic, textual, or literary notes where the passage warrants them.
  Notes that make claims about editions, manuscript readings, or scholarship
  cite their sources on the student handout. Unverified claims are flagged for
  the teacher to check. See [how Scholar handles citations](references/tiers.md#citation-at-scholar).

**Review mode** flags entries that warrant a closer look and explains why
they were flagged. It also shows what vocabulary the skill assumed students
already knew. The automated checks catch problems such as missing word coverage
and incorrect line references. Review the meaning of glosses and the accuracy
of grammar notes against the passage before handing out the clean student copy.

### Supported Periods and Dialects

The examples below describe the testing documented so far. Most measured
results concern **how well the vocabulary and spelling rules match the text**.
Expect to review the glosses and notes at every setting.

| Language and setting | Evidence so far and what to watch for |
|---|---|
| Latin · Classical (`classical`) | The default and a good starting point for standard classical spelling. Development examples include Tacitus and Vergil. Review unusual senses, dense syntax, and poetry. |
| Latin · Preclassical (`preclassical`) | Tested on Plautus. The forms table improves matching, but unusual inflections, early vocabulary, and metre still need careful review. Test more authors and genres before relying on it broadly. |
| Latin · Late (`late`) | Uses the same spelling rules and vocabulary supplement as Medieval. Vulgate passages provide some evidence for biblical Latin. More testing is needed across late antique and patristic authors. |
| Latin · Medieval (`medieval`) | Tested on the *Gesta Francorum*, with a dedicated CMS vocabulary supplement. Check texts with substantially different spelling or specialised vocabulary. |
| Latin · Renaissance (`renaissance`) | Uses the Classical spelling and vocabulary settings. Those matched well on a sample from Lhomond, a later Neo-Latin author. More testing on Renaissance authors is needed. |
| Latin · Contemporary (`contemporary`) | A small, hand-built supplement improved matching on a *Nuntii Latini* passage. New terms and other subject areas need more testing and refinement. |
| Greek · Attic (`attic`) | A worked *Anabasis* page and vocabulary checks on Xenophon give a starting point for Attic prose. More testing across authors and verse is needed. |
| Greek · Koine (`koine`) | Vocabulary matching tested on John and Hebrews. The evidence is strongest for New Testament Greek. Check other genres and any forms the tool may have treated as already known. |
| Greek · Ionic (`ionic`) | Includes spelling rules and attested forms drawn from Herodotus. It needs more testing on complete handouts and across Ionic authors. |
| Greek · Homeric (`homeric`) | Early tests on the opening of the *Iliad* found many unmatched forms. This remains one of the settings most in need of testing and refinement. Check epic vocabulary, forms, and metre closely. |
| Greek · Learned Byzantine (`medieval`) | Attic matching and vocabulary as a starting point, tested on Anna Komnene’s *Alexiad*. This is not a dedicated Byzantine lexicon or a profile for vernacular Greek. |

The [Latin vocabulary notes](references/vocabulary-lists.md),
[spelling notes](references/orthography.md), and [Greek notes](references/greek.md)
give the examples and their limits. See [student tiers](references/tiers.md)
for more help choosing a level.

---

## What you need

- An assistant that can use the skill files and run Python 3. Give it the
  [complete skill download](latin-greek-reader.skill) so it has the vocabulary,
  fonts, and checking tools in their original folders.
- The Latin or Greek passage you want students to read, and an idea of their
  reading level.

Python’s standard library is enough for the checks and a **Markdown** handout.
For **PDF**, the environment needs `reportlab`. Add `pypdf` for assembling
multiple pages or rendering a standalone vocabulary list. If PDF setup is
unavailable, ask for Markdown. An assistant without Python can still draft a
reader in the same format, but it cannot run the checks or the PDF renderer.

---

## Installation

### Codex

Install the complete `latin-greek-reader/` directory in your personal skills
folder. Keep the included folders together. Then invoke `$latin-greek-reader`
or ask for an annotated Latin or Greek reader.

### Claude

Upload the [`.skill` file](latin-greek-reader.skill) through Claude's Skills
interface. Then ask for a reader using the example below.

### Custom GPT or another assistant that can run Python

For a Custom GPT, paste [`INSTRUCTIONS.md`](INSTRUCTIONS.md) into **Configure →
Instructions** and enable **Code Interpreter**. Make the complete skill archive
available in the session so the assistant can extract it. Keep the folders
intact because Latin and Greek use some of the same filenames. For other
assistants, use the same instructions if the assistant can access the archive
and run Python.

### Running the scripts yourself

From the extracted skill directory, install the PDF dependencies if needed.

```bash
python -m pip install reportlab pypdf
```

[Skill instructions](SKILL.md) and the [options reference](references/options.md)
describe the commands and file formats.

---

## Try your first handout

Paste a short passage and name its author or edition if you know it. For
example, you could ask:

> Make a one-page reader for students who have finished introductory Latin.
> Use the classical setting and the novice tier. Give me a teacher review copy
> and a printable student copy. Here is the passage …

Read the review copy alongside your source. Pay particular attention to any
flagged entries, glosses whose meaning depends on context, and grammar notes
students will rely on. Once you’re happy with the page, hand out the clean copy.

If you prefer the command line, you can preview the difficulty and suggested
page length before making a handout.

```bash
python scripts/plan_chunks.py passage.txt --tier novice
```

---

## Licensing

Original code, skill instructions, documentation, and original assets are licensed under **MIT**; see `LICENSE`. Teachers may customize the skill for their curriculum and keep those versions private. There is no obligation to publish changes or contribute them back. When redistributing MIT-covered material, retain the copyright and license notices.

Bundled vocabulary and fonts retain their separate terms. See `THIRD_PARTY_NOTICES.md` for exclusions, attribution, and the CMS source statement.

### Bundled data

| File | Source | Licence |
|---|---|---|
| `assets/latin/dcc_core_latin.tsv` | DCC Core Latin Vocabulary, Christopher Francese and the Dickinson College Commentaries team | CC BY-SA 3.0 |
| `assets/greek/dcc_core_greek.tsv` | DCC Core Greek Vocabulary, via the machine-readable copy maintained by ncrt035 | CC BY-SA 3.0 |
| `assets/latin/cms_medieval_core.tsv` | CMS Core Medieval Latin Vocabulary, Jesse D. Billett for the Centre for Medieval Studies, Toronto | **none stated** — see below |
| `assets/latin/forms.tsv`, `names.tsv`, `classical_core.tsv` | Perseus Ancient Greek and Latin Dependency Treebanks | CC BY-SA 3.0 |
| `assets/greek/*_forms.tsv`, `*_core.tsv`, `names.tsv` | the same treebanks, and MorphGNT for the Koine tables | CC BY-SA 3.0 |
| `assets/fonts/` | Cardo, David J. Perry | SIL Open Font License |
| `assets/latin/preclassical_core.tsv`, `contemporary_core.tsv`, `archaic_forms.tsv`, both `constructions.tsv` | written for this skill | MIT |

The Koine forms table is built from MorphGNT's annotation of the SBL Greek New
Testament. The annotation is CC BY-SA 3.0; the SBLGNT text itself is under the
[SBLGNT EULA](http://sblgnt.com/license/), which permits this use but is worth
reading before redistributing the text itself rather than a form list.

### The CMS list

The CMS list is included for the educational-software purpose stated in its source document. It has no explicit license and is not relicensed under MIT. The exact source paragraph, attribution, and the maintainer's interpretation are preserved in `THIRD_PARTY_NOTICES.md`.

### What this means in practice

Credit the DCC, Perseus and MorphGNT wherever the lists are used. Rendered pages
carry the DCC attribution in the footer automatically; the others are not on the
page and need crediting in whatever you publish. Do not automatically assign one license to every rendered reader: track the source text and any reused or adapted third-party material separately.
