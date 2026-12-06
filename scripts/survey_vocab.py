#!/usr/bin/env python3
"""Survey a whole work's vocabulary before drafting begins.

Phase 0 asks you to list every word the core lists leave unfamiliar. Done by
reading, that is a recall task, and recall over a few thousand words is about
sixty per cent complete however carefully it is done. The *Gesta* survey came
in at 57%: seventy-seven headwords, against a hundred and thirty-five by the
time the last page was drafted.

The missing entries were not found by better reading. They were extracted one
page at a time by the page checker, which refuses to emit a page until every
surface form on it is accounted for — glossed, declared an inflection of a core
lemma, or skipped with a stated reason. Exhaustive beats recall. This script
runs that same exhaustive pass over the whole work at Phase 0, so the survey is
complete by construction rather than by effort.

    python scripts/survey_vocab.py work/src-*.txt --tier reader \\
        --period medieval --vocab work/vocab.py

It prints a worksheet in three bins, each wanting a different decision:

  NAMES        capitalised forms found in the bundled name table. Skim for
               cases where a reader needs an identification.
  ACCOUNTED    a core lemma plausibly explains the form, so it is probably a
               page's core_forms. Skim.
  DECIDE       unfamiliar forms, including unconfirmed capitalised ones.
               Each needs a headword or a reason.

A word on what this cannot do. Roughly one entry in six is not a lexical gap at
all but a core word carrying an unusual sense: brachium is 'arm' everywhere and
the Bosphorus here, suō is the trap that looks like suus, senior is a feudal
lord. No lexical scan finds those. They surface only when somebody reads the
passage, and they will keep arriving during drafting. Build the vocabulary file
to be appended to, and treat 100% coverage of DECIDE as the target rather than
100% of the finished list.
"""
import argparse
import pathlib
import re
import sys
from collections import defaultdict

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import verify_page as V
from orthography import set_profile
from dialogue import add_speaker_label_arg, without_speaker_labels
from diagram_labels import add_diagram_label_arg, without_diagram_labels
from inline_references import add_inline_reference_arg, without_inline_references
from periods import resolve

# Endings chopped to guess a lemma's stem. Order matters: longest first, and
# only one is removed. This is a heuristic for sorting a worksheet, not a
# lemmatiser, and it is used only to decide which bin a word goes in.
ENDINGS = ("ibus", "orum", "arum", "atus", "itus", "are", "ere", "ire", "ari",
           "or", "is", "es", "us", "um", "am", "as", "os", "ae",
           "a", "e", "i", "o", "s")
MIN_STEM = 5
RESIDUE = 5


def stems_of(word):
    out = {word}
    for e in ENDINGS:
        if word.endswith(e) and len(word) - len(e) >= 4:
            out.add(word[: -len(e)])
            break
    return {s for s in out if len(s) >= MIN_STEM}


# Derivational suffixes. A form that adds one of these to a core stem is a
# different lemma, not a different ending: fidelis -> fidelitas, sagitta ->
# sagitto, incendo -> incendium. Each needs its own decision, so it belongs in
# DECIDE however neatly its stem matches. Without this the bin quietly absorbs
# them and the survey reports a completeness it does not have.
DERIVATIONAL = ("tas", "tat", "tio", "tion", "itas", "iter", "alis", "ali",
                "aris", "osus", "atus", "ium", "ulus", "men", "mentum",
                "bilis", "ficus", "tor", "ura", "antia", "entia", "itia",
                "escere", "esco", "izo", "icus")


def accounted_by(form, core_stems):
    """Longest core stem that prefixes this form, if the rest is inflection.

    'Accounted for' means the form is an *inflection* of a core lemma and can
    be skimmed. A derivative is a separate word that happens to share a root,
    and gets no free pass."""
    for n in range(len(form), MIN_STEM - 1, -1):
        if form[:n] not in core_stems:
            continue
        residue = form[n:]
        if len(residue) > RESIDUE:
            return None
        if any(residue.startswith(d) for d in DERIVATIONAL):
            return None
        return form[:n]
    return None


def load_listed(path):
    """Surface forms already covered by a master vocabulary, if one exists."""
    if path is None or not path.exists():
        return {}
    ns = {}
    exec(compile(path.read_text(encoding="utf-8"), str(path), "exec"), ns)
    listed = {}
    for head, v in ns.get("VOCAB", {}).items():
        forms = v.get("forms", []) if isinstance(v, dict) else (list(v) + [[]] * 4)[3]
        for f in forms or []:
            listed[V.normalise(f)] = head
    return listed


def main():
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("text", nargs="+", type=pathlib.Path)
    ap.add_argument("--tier", default="reader", choices=("novice", "reader", "scholar"))
    ap.add_argument("--period",
                    help="orthography and vocabulary preset; default: "
                         "classical for Latin, general Greek core for Greek")
    ap.add_argument("--language", default="latin", choices=("latin", "greek"))
    ap.add_argument("--vocab", type=pathlib.Path,
                    help="an existing master vocabulary, to show what is still missing")
    ap.add_argument("--show", default="decide",
                    choices=("decide", "all"),
                    help="'decide' prints only the bin that needs work (default)")
    add_speaker_label_arg(ap)
    add_diagram_label_arg(ap)
    add_inline_reference_arg(ap)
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
    if not core:
        print("FAIL  core list not found."); return 1

    core_stems = set()
    for lemma in core:
        core_stems |= stems_of(lemma)

    # every distinct surface form, with the first spelling and the files it is in
    seen, where = {}, defaultdict(set)
    capitalised, other_case = set(), set()
    labels_removed = references_removed = 0
    for f in args.text:
        spoken = without_speaker_labels(f.read_text(encoding="utf-8"), args.speaker_label)
        spoken, removed = without_diagram_labels(spoken, args.diagram_label)
        labels_removed += removed
        spoken, removed = without_inline_references(spoken, args.inline_reference)
        references_removed += removed
        for w in re.findall(V.WORD_RE, spoken):
            k = V.normalise(w)
            if not k:
                continue
            seen.setdefault(k, w)
            where[k].add(f.stem)
            (capitalised if w[:1].isupper() else other_case).add(k)

    known_names = V.load_names()
    listed = load_listed(args.vocab)
    names, accounted, decide = [], [], []
    for k, surface in sorted(seen.items(), key=lambda kv: V.sort_key(kv[1])):
        if k in core or k in listed:
            continue
        # A capital at the start of a sentence or line is not name evidence.
        # Mixed case can also be a homograph: leave the read-through decision
        # visible rather than asking the reader to skim it as a name.
        if k in known_names and k in capitalised and k not in other_case:
            names.append(surface)
        elif k not in capitalised and (stem := accounted_by(k, core_stems)):
            accounted.append((surface, stem))
        else:
            decide.append((surface, sorted(where[k])))

    total = len(seen)
    print(f"{total} distinct forms in {len(args.text)} file(s), "
          f"{period or 'default Greek'}/{args.tier} core lists"
          + (f", {len(set(listed.values()))} headwords already listed" if listed else ""))
    if args.inline_reference:
        print(f"  Skipped {references_removed} exact inline reference(s) in vocabulary analysis only.")
    if args.diagram_label:
        print(f"Excluded {labels_removed} diagram label occurrence(s) from analysis.")
    print(f"\n  NAMES      {len(names):4}   in name table; skim")
    print(f"  ACCOUNTED  {len(accounted):4}   a core lemma explains the form; skim")
    print(f"  DECIDE     {len(decide):4}   needs a headword or a stated reason")

    if args.show == "all":
        print("\nNAMES\n-----")
        for i in range(0, len(names), 6):
            print("   " + "  ".join(f"{w:<18}" for w in names[i:i + 6]))
        print("\nACCOUNTED\n---------")
        print("   form                     explained by core stem")
        for surface, stem in accounted:
            print(f"   {surface:<24} {stem}-")

    print("\nDECIDE\n------")
    if not decide:
        print("   (nothing — every non-core form is named or accounted for)")
    for surface, files in decide:
        print(f"   {surface:<24} {', '.join(files)}")

    print(f"\nACCOUNTED is a guess from stem shape, not a lemmatiser. On the "
          f"Gesta it put\n87% of the real gaps in DECIDE and kept 13 back — all "
          f"of them derivatives\nof a core root whose suffix this script does not "
          f"know. Run --show all and\nread the stem column: a wrong guess is "
          f"obvious there, and cheap to move.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
