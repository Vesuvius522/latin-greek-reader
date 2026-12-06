"""Opt-in exclusion of exact inline references from analysis, not display."""
import argparse
import re


def _reference(value):
    # Require an internal dot and a word-like final character so it cannot
    # consume trailing sentence punctuation.
    if (value != value.strip() or len(value.splitlines()) != 1
            or not re.fullmatch(r"\w.*\.\s+.*\w", value)):
        raise argparse.ArgumentTypeError("expected a single inline reference such as 'Rom. I'")
    return value


def add_inline_reference_arg(parser):
    parser.add_argument(
        "--inline-reference", action="append", default=[], type=_reference, metavar="REF",
        help="exclude this exact inline citation from analysis only; repeat for each reference",
    )


def without_inline_references(text, references):
    if not references:
        return text, 0
    choices = "|".join(re.escape(s) for s in sorted(set(references), key=len, reverse=True))
    pattern = rf"(?<![\w’'])(?:{choices})(?![\w’'])"
    return re.subn(pattern, " ", text)
