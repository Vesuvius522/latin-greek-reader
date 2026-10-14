#!/usr/bin/env python3
"""Build Greek attested-forms tables from the Perseus Ancient Greek Dependency
Treebank.

Usage:
    git clone --depth 1 https://github.com/PerseusDL/treebank_data.git
    python scripts/import_greek_forms.py treebank_data --out assets/greek

Greek defeats prefix matching — the augment prefixes the word, reduplication and
stem change do the rest — so this skill matches inflected forms by enumerating
what a lemmatised corpus actually attests. The New Testament supplies that for
Koine. The AGDT supplies it for everything else.

Only forms of headwords already in the core list are kept. That bounds the
tables, and it means **the tables cannot cause false acceptance**: every entry is
by construction a form of a word the student is assumed to know. Coverage is the
only thing they change.

## Tables are separated by dialect

A Homeric form matching under an Attic profile would understate difficulty for a
student who has never read Homer, so the tables follow the profiles:

| Table | From |
|---|---|
| `attic_forms.tsv` | Thucydides, Plato, Lysias, Sophocles, Aeschylus, and the Atticising prose of Plutarch, Athenaeus and Aesop |
| `ionic_forms.tsv` | Herodotus |
| `homeric_forms.tsv` | Homer, Hesiod, the Homeric Hymns |
| `forms.tsv` | the New Testament, built separately by MorphGNT |

Polybius and Diodorus write Koine and are filed with it rather than with Attic.

An `ionic` reader is assumed to know Attic as well, so that profile loads both.
"""

import argparse
import collections
import glob
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from orthography import fold  # noqa: E402

DIALECT = {
    "0003": "attic",     # Thucydides
    "0059": "attic",     # Plato
    "0540": "attic",     # Lysias
    "0011": "attic",     # Sophocles
    "0085": "attic",     # Aeschylus
    "0006": "attic",     # Euripides
    "0019": "attic",     # Aristophanes
    "0032": "attic",     # Xenophon
    "0014": "attic",     # Demosthenes
    "0007": "attic",     # Plutarch, atticising
    "0008": "attic",     # Athenaeus, atticising
    "0096": "attic",     # Aesop
    "0016": "ionic",     # Herodotus
    "0012": "homeric",   # Homer
    "0020": "homeric",   # Hesiod
    "0013": "homeric",   # Homeric Hymns
    "0543": "koine",     # Polybius
    "0060": "koine",     # Diodorus
}

WORD = re.compile(r'<word\b[^>]*\bform="([^"]*)"[^>]*\blemma="([^"]*)"[^>]*/>')
WORD_ALT = re.compile(r'<word\b[^>]*\blemma="([^"]*)"[^>]*\bform="([^"]*)"[^>]*/>')
GREEK = re.compile(r"^[\u0370-\u03ff\u1f00-\u1fff]+$")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("treebank", type=Path, help="a clone of PerseusDL/treebank_data")
    ap.add_argument("--out", type=Path, required=True, help="assets/greek")
    ap.add_argument("--core", type=Path,
                    default=Path("assets/greek/dcc_core_greek.tsv"))
    args = ap.parse_args()

    if not args.core.exists():
        print(f"FAIL  core list not found: {args.core}")
        return 1

    # Match lemmas by folded key, so the list's γίγνομαι meets a corpus γίνομαι.
    folded = {}
    for line in args.core.read_text(encoding="utf-8").splitlines()[1:]:
        if not line.strip():
            continue
        h = line.split("\t")[0]
        folded.setdefault(fold(h, "attic"), h)

    files = sorted(set(glob.glob(str(args.treebank / "**" / "*.tb.xml"),
                                 recursive=True)))
    if not files:
        print(f"FAIL  no .tb.xml files under {args.treebank}")
        return 1

    forms = collections.defaultdict(lambda: collections.defaultdict(set))
    seen_files = collections.Counter()
    for path in files:
        m = re.search(r"tlg(\d{4})", path)
        dialect = DIALECT.get(m.group(1)) if m else None
        if dialect is None:
            continue
        seen_files[dialect] += 1
        text = Path(path).read_text(encoding="utf-8", errors="replace")
        pairs = WORD.findall(text)
        pairs += [(f, l) for l, f in WORD_ALT.findall(text)]
        for form, lemma in pairs:
            form = unicodedata.normalize("NFC", form.strip())
            lemma = unicodedata.normalize("NFC", re.sub(r"\d+$", "", lemma.strip()))
            if not GREEK.match(form) or not lemma:
                continue
            key = fold(lemma, "attic")
            if key in folded:
                forms[dialect][folded[key]].add(form)

    args.out.mkdir(parents=True, exist_ok=True)
    for dialect, table in sorted(forms.items()):
        name = "forms.tsv" if dialect == "koine" else f"{dialect}_forms.tsv"
        out = args.out / name
        if dialect == "koine" and out.exists():
            # never overwrite the MorphGNT table; add to it
            existing = [l for l in out.read_text(encoding="utf-8").splitlines()[1:]
                        if l.strip()]
        else:
            existing = []
        rows = set(existing)
        for lemma in table:
            for f in table[lemma]:
                rows.add(f"{f}\t{lemma}\tPerseus AGDT")
        with out.open("w", encoding="utf-8") as fh:
            fh.write("form\tlemma\tsource\n")
            for r in sorted(rows):
                fh.write(r + "\n")
        n = sum(len(v) for v in table.values())
        print(f"  {dialect:<9} {seen_files[dialect]:>3} files, "
              f"{len(table):>4} headwords, {n:>6} forms -> {out.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
