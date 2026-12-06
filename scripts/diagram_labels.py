"""Opt-in handling for exact diagram labels in analysis text only."""
import argparse
import re

from orthography import WORD_RE

# Some digital Greek editions use an angle-shaped glyph in diagram names.
# Keep a declared label intact and do not remove a shorter label from it.
ANGLE_LABEL = r"[Α-ΡΣ-Ω]*∠[Α-ΡΣ-Ω]*"
BOUNDARY = r"[\w\u0300-\u036f∠]"
COMPLETE_LABEL = re.compile(rf"(?<!{BOUNDARY})(?:{ANGLE_LABEL}|{WORD_RE})(?!{BOUNDARY})")


def valid_diagram_label(value):
    if not isinstance(value, str):
        return False
    if "∠" in value:
        return bool(re.fullmatch(ANGLE_LABEL, value))
    return bool(re.fullmatch(WORD_RE, value) and value.isalpha() and value.isupper())


def _label(value):
    if not valid_diagram_label(value):
        raise argparse.ArgumentTypeError(
            "expected one uppercase alphabetic diagram label, for example ΑΒ, "
            "or an exact Greek diagram label like Γ∠"
        )
    return value


def add_diagram_label_arg(parser):
    parser.add_argument(
        "--diagram-label", action="append", default=[], type=_label, metavar="LABEL",
        help="exclude this exact case-sensitive diagram label from analysis only; "
             "repeat for each label in the passage",
    )


def without_diagram_labels(text, labels):
    """Return analysis text and removed occurrence count; preserve punctuation."""
    if not labels:
        return text, 0
    labels = set(labels)
    removed = 0

    def replace(match):
        nonlocal removed
        if match.group() not in labels:
            return match.group()
        removed += 1
        return " " * len(match.group())

    return COMPLETE_LABEL.sub(replace, text), removed
