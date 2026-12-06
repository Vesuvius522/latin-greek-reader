"""Exclude explicitly named speaker labels from analysis, never from source."""
import argparse
import re


def _label(value):
    label = value.strip()
    if not label or "\n" in label or "\r" in label:
        raise argparse.ArgumentTypeError("expected one non-empty speaker label on a single line")
    return label


def add_speaker_label_arg(parser):
    parser.add_argument(
        "--speaker-label", action="append", default=[], type=_label, metavar="LABEL",
        help="exclude this exact line-leading label (including punctuation) from "
             "analysis; repeat for each speaker; does not change the source",
    )


def without_speaker_labels(text, labels):
    if not labels:
        return text
    # Anchor at a physical line start, consume only horizontal space, and
    # require separation from speech. Never consume an in-line occurrence.
    choices = "|".join(re.escape(s) for s in sorted(set(labels), key=len, reverse=True))
    return re.sub(rf"^[ \t]*(?:{choices})[ \t]+", "", text, flags=re.MULTILINE)
