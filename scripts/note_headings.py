"""Shared display rules for grammar-note headings in PDF and Markdown."""


def punctuate_heading(heading):
    """Preserve authored ending punctuation; supply a period to bare labels."""
    label = (heading or "").rstrip()
    if not label:
        return ""
    end = label.rstrip("”’\"»)]} ")
    if end.endswith((".", "?", "!", "…", ":", ";", "\u037e")):
        return label
    return label + "."
