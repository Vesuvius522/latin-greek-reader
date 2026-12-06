#!/usr/bin/env python3
"""Check a Phase 0 master vocabulary before any page is drafted.

A master vocabulary is written once for a whole work and every page then looks
up from it, so an error in it is an error on every page that uses the entry.
Three of its failure modes are silent and all three have happened in this
package:

- **A headword that is already core.** `verify_page.py` rejects a page that
  glosses a core word without a stated reason, so the fault does not surface
  until drafting, one page at a time. Fifteen of the *Gesta*'s seventy-seven
  headwords were in this state.
- **A duplicate key.** Python dict literals do not warn; the second entry
  silently replaces the first and its forms vanish. Only a coverage check
  downstream notices, and only if the lost forms happen to be on a page.
- **Forms that are not in the text.** A form list copied from a dictionary
  rather than read off the passage produces glosses keyed to words the student
  will never meet, and hides the ones they will.

Run this at the end of Phase 0 and again whenever the list is edited.

    python scripts/check_vocab.py work/vocab.py --text work/src-*.txt \\
        --tier reader --period medieval

Accepts a Python module exposing `VOCAB` as a dict of
`headword -> (principal_parts, pos, gloss, [forms], reason)` or
`headword -> {"gloss": ..., "forms": [...], "reason": ...}`, or a TSV whose
columns are headword, principal parts, pos, gloss, forms (space separated),
reason.
"""
import argparse
import ast
import pathlib
import re
import sys
from collections import Counter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import verify_page as V
from orthography import set_profile
from periods import resolve


def load_vocab(path):
    """Return (entries, duplicate_keys). Duplicates need the source, not the dict."""
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".tsv":
        rows = {}
        for line in text.splitlines():
            if not line.strip() or line.startswith("#"):
                continue
            c = (line.split("\t") + [""] * 6)[:6]
            rows[c[0]] = (c[1], c[2], c[3], c[4].split(), c[5] or None)
        return rows, []

    ns = {}
    exec(compile(text, str(path), "exec"), ns)
    entries = {}
    for k, v in ns["VOCAB"].items():
        if isinstance(v, dict):
            entries[k] = (v.get("principal_parts"), v.get("pos"), v.get("gloss"),
                          list(v.get("forms", [])), v.get("reason"))
        else:
            pp, pos, gloss, forms, reason = (list(v) + [None] * 5)[:5]
            entries[k] = (pp, pos, gloss, list(forms or []), reason)

    dups = []
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.Dict):
            keys = [k.value for k in node.keys
                    if isinstance(k, ast.Constant) and isinstance(k.value, str)]
            dups += [k for k, n in Counter(keys).items() if n > 1]
    return entries, sorted(set(dups))


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("vocab", type=pathlib.Path)
    ap.add_argument("--text", nargs="*", type=pathlib.Path, default=[],
                    help="the work's text, to check forms against and find gaps")
    ap.add_argument("--tier", default="reader", choices=("novice", "reader", "scholar"))
    ap.add_argument("--period",
                    help="orthography and vocabulary preset; default: "
                         "classical for Latin, general Greek core for Greek")
    ap.add_argument("--language", default="latin", choices=("latin", "greek"))
    args = ap.parse_args()

    V.set_language(args.language)
    # With no period, Greek uses the same defaults as planning and verification.
    # Preserve the historical classical preset for an unspecified Latin period.
    period = args.period
    if period is None and args.language == "latin":
        period = "classical"
    profile, paths, warnings = resolve(period, args.tier, args.language)
    for warning in warnings:
        print(f"NOTE  {warning}")
    set_profile(profile or ("koine" if args.language == "greek" else "classical"))
    V.set_core_lists(paths)
    core = V.load_core_list()
    if core is None:
        print("FAIL  core list not found; cannot check anything."); return 1

    entries, dups = load_vocab(args.vocab)
    fails = warns = 0

    for k in dups:
        print(f"FAIL  [duplicate-key] '{k}' appears twice; the second entry silently "
              f"replaced the first and its forms are gone."); fails += 1

    for head, (pp, pos, gloss, forms, reason) in sorted(entries.items()):
        if V.normalise(head) in core and not reason:
            print(f"FAIL  [core-headword] '{head}' is already core vocabulary. Drop it, "
                  f"or record why it is glossed anyway."); fails += 1
        if not forms:
            print(f"WARN  [no-forms] '{head}' lists no forms in the passage."); warns += 1
        if not gloss:
            print(f"FAIL  [no-gloss] '{head}' has no gloss."); fails += 1

    if args.text:
        # keep the surface spelling: the matching key is folded (medieval u/v,
        # ae/e, ti/ci) and reporting it back at a human is unreadable.
        surface = {}
        for t in args.text:
            for w in re.findall(V.WORD_RE, t.read_text(encoding="utf-8")):
                k = V.normalise(w)
                if k:
                    surface.setdefault(k, w)
        listed = {}
        for head, (_pp, _pos, _g, forms, _r) in entries.items():
            for f in forms:
                listed.setdefault(V.normalise(f), []).append(head)

        for key, heads in sorted(listed.items()):
            if key not in surface:
                print(f"WARN  [absent-form] '{key}' ({', '.join(heads)}) does not occur "
                      f"in the text."); warns += 1
            if len(heads) > 1:
                print(f"WARN  [form-clash] '{key}' is claimed by {', '.join(heads)}."); warns += 1

        gaps = sorted((surface[k] for k in surface if k not in core and k not in listed),
                      key=V.sort_key)
        # Capitalisation is a rough proper-noun filter, and rough is enough: the
        # point is to stop names from burying the words that need a decision.
        names = [g for g in gaps if g[:1].isupper()]
        rest = [g for g in gaps if not g[:1].isupper()]
        if rest:
            print(f"\nNOT CORE AND NOT IN THE LIST — {len(rest)} forms. There is no "
                  f"lemmatiser here, so many will be inflections of core lemmas that "
                  f"belong in a page's core_forms rather than in this file. What the "
                  f"check can say is that each one needs a decision somewhere:")
            for i in range(0, len(rest), 6):
                print("      " + "  ".join(rest[i:i + 6]))
        if names:
            print(f"\n{len(names)} capitalised forms not in the list, "
                  f"presumably proper nouns handled per page.")

    print(f"\n{len(entries)} headwords checked against {period or 'default Greek'}/{args.tier} core lists.")
    print(f"{fails} failure(s), {warns} warning(s)." if fails or warns
          else "Master vocabulary is consistent with the core lists.")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
