# Latin Reader

Turns a passage of Latin into a student-facing reader page in the Pharr format:
the text at the top, glosses for the words a student will not know in the
middle, grammar notes at the bottom. Modelled on the readers of Clyde Pharr and
Geoffrey Steadman.

Handles classical, late, medieval and Renaissance Latin, at three levels of
reader, and produces print-ready single-sheet PDFs.

Greek support includes Attic, Koine, Ionic, and Homeric profiles, vocabulary data, and shared checking/rendering tools. See `references/greek.md` for limitations.

**Start here:** `SKILL.md` is the operating instruction. `references/options.md`
is a one-page summary of every setting, written for an assistant meeting this
package cold.

---

## What it actually needs

The one hard requirement is **the ability to run Python**. The format the
package is wrapped in matters much less than people expect.

| Component | Needs |
|---|---|
| Everything except PDF output | Python 3, standard library only |
| `render_pdf.py` | `reportlab` |
| `build_reader.py` merging | `pypdf` |
| `import_cms_list.py` | the `pdftotext` binary, once |

`render_page.py` produces the same page as Markdown with no dependencies at
all, so a system with Python but no `reportlab` still works end to end.

Without any code execution the skill degrades to a style guide: an assistant can
still follow the format and the tier rules from `SKILL.md` and the references,
but nothing is checked and nothing is typeset. Given that the verification is
most of the value here, that is a real loss rather than a minor one.

---

## Installing it

### Codex

Install the complete `latin-greek-reader/` directory into your personal Codex skills folder, keeping its subdirectories intact. Invoke `$latin-greek-reader` or request an annotated Latin or Greek reader.

### Claude (Skills)

Upload the folder or the `.skill` zip. `SKILL.md` is discovered automatically.
Nothing else to do.

### A Custom GPT

1. Paste `INSTRUCTIONS.md` into the Configure → Instructions field. It is
   written to fit the character limit and to stand alone.
2. Make the complete skill archive available to Code Interpreter, preserving its directory layout.
3. Enable Code Interpreter and follow the extraction/setup guidance in `INSTRUCTIONS.md`.

Do not upload the data as flat individual files: Latin and Greek reuse filenames. Knowledge retrieval alone may not expose executable files to Code Interpreter.

### A Gemini Gem, or any assistant with a system prompt and file upload

Same as the Custom GPT: `INSTRUCTIONS.md` as the system prompt, the rest as
attachments, code execution on.

### A coding agent, or a local checkout

Point it at the folder. `SKILL.md` and `references/options.md` are enough.

```bash
pip install reportlab pypdf
```

---

## First run

```bash
python scripts/plan_chunks.py passage.txt --tier novice
```

That reports the passage's difficulty and how many lines belong on a page, and
needs nothing but the text. It is the cheapest way to confirm the package works
and to see whether a passage suits the reader you have in mind.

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
