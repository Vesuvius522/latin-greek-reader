#!/usr/bin/env python3
"""Derive a frequency-ranked vocabulary supplement from a lemmatised corpus.

Usage:
    python scripts/build_supplement.py --treebank /path/to/treebank_data \\
        --language greek --dialect homeric --size 500 \\
        --out assets/greek/homeric_core.tsv

A core list decides what counts as unfamiliar, so it has to match the text. The
DCC lists are drawn from classical corpora, and measured against them the
remaining coverage gap is almost entirely vocabulary rather than matching:
*Iliad* 1.1–5 leaves 46% of its forms outside the Greek core, and every one is
ordinary epic diction — μῆνις, ἄειδω, οὐλόμενος, ἄλγος, ἥρως, τεύχω, οἰωνός.

This was tried once for Latin and abandoned. Without a lemmatiser the counts are
of surface forms, and the top of a Vulgate-derived list came out as `est`,
`eius`, `dīxit`, `ait`, `omnēs` — words every reader knows, occupying the space
the list exists to fill. A treebank removes that objection entirely: it counts
lemmas, because a human annotated them.

Two rules keep the supplement honest:

- **Only lemmas absent from the base list**, so a supplement supplements rather
  than duplicates.
- **Names excluded**, since a name is not vocabulary to be learned and belongs
  in `skipped_non_core` on the page.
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

GREEK_DIALECT = {
    "0003": "attic", "0059": "attic", "0540": "attic", "0011": "attic",
    "0085": "attic", "0006": "attic", "0019": "attic", "0032": "attic",
    "0014": "attic", "0007": "attic", "0008": "attic", "0096": "attic",
    "0016": "ionic",
    "0012": "homeric", "0020": "homeric", "0013": "homeric",
    "0543": "koine", "0060": "koine",
}
# Annotation artefacts, not words. The treebanks lemmatise punctuation as
# "comma" and "punc", and some annotators wrote "other" — in Greek letters, as
# οτηερ — as a placeholder for anything unanalysed. All three came out at the
# top of a frequency list, where "comma" had 11,591 occurrences and stood as the
# single commonest word in Latin.
JUNK = {"comma", "punc", "punc1", "other", "unknown", "οτηερ", "ουνκνοων"}

WORDISH = {
    "greek": re.compile(r"^[\u0370-\u03ff\u1f00-\u1fff]+$"),
    "latin": re.compile(r"^[A-Za-z\u0100-\u017F]+$"),
}


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--treebank", type=Path, required=True)
    ap.add_argument("--language", choices=("greek", "latin"), required=True)
    ap.add_argument("--dialect", default=None,
                    help="greek only: attic, ionic, homeric, koine")
    ap.add_argument("--base", type=Path, action="append", default=[],
                    help="list(s) already in use; lemmas in these are skipped")
    ap.add_argument("--profile", default="attic",
                    help="folding profile for comparing against the base list")
    ap.add_argument("--size", type=int, default=500)
    ap.add_argument("--min-count", type=int, default=3)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    base = set()
    for b in args.base:
        if not b.exists():
            print(f"FAIL  base list not found: {b}")
            return 1
        for line in b.read_text(encoding="utf-8").splitlines()[1:]:
            if line.strip():
                base.add(fold(line.split("\t")[0], args.profile))

    sub = "Greek" if args.language == "greek" else "Latin"
    files = sorted(set(glob.glob(str(args.treebank / "**" / "*.tb.xml"),
                                 recursive=True)))
    files = [f for f in files if f"/{sub}/" in f or f"/{sub.lower()}/" in f]
    if not files:
        print(f"FAIL  no {sub} treebank files under {args.treebank}")
        return 1

    wordish = WORDISH[args.language]
    counts = collections.Counter()
    display = {}
    scanned = 0
    for path in files:
        if args.dialect:
            m = re.search(r"tlg(\d{4})", path)
            if not m or GREEK_DIALECT.get(m.group(1)) != args.dialect:
                continue
        text = Path(path).read_text(encoding="utf-8", errors="replace")
        for tag in re.finditer(r"<word\b[^>]*>", text):
            lm = re.search(r'lemma="([^"]*)"', tag.group(0))
            if not lm:
                continue
            scanned += 1
            lemma = unicodedata.normalize("NFC",
                                          re.sub(r"\d+$", "", lm.group(1).strip()))
            if not lemma or not wordish.match(lemma):
                continue
            if lemma[0].isupper():          # a name is not vocabulary
                continue
            if lemma.lower() in JUNK:
                continue
            key = fold(lemma, args.profile)
            if not key or key in base:
                continue
            counts[key] += 1
            display.setdefault(key, lemma)

    kept = [(k, n) for k, n in counts.most_common() if n >= args.min_count]
    kept = kept[: args.size]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8") as fh:
        fh.write("headword\tcount\tsource\n")
        label = f"{args.dialect or args.language} supplement, Perseus AGDT"
        for k, n in kept:
            fh.write(f"{display[k]}\t{n}\t{label}\n")

    covered = sum(n for _, n in kept)
    outside = sum(counts.values())
    print(f"{scanned} lemma tokens scanned, {len(counts)} lemmas outside the base list")
    print(f"kept {len(kept)}, covering {covered} of {outside} out-of-base tokens "
          f"({covered / max(1, outside) * 100:.0f}%)")
    print(f"\nWrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
