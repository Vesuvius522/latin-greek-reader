"""Shared audience-specific display of dictionary forms."""

import re

_UNVERIFIED = re.compile(r"(^|[:,]\s*)\?(?=\s*(?:,|$))")


def display_parts(entry, student):
    """Translate placeholders only in the parts field, not in prose."""
    parts = entry.get("principal_parts")
    if student and isinstance(parts, str):
        return _UNVERIFIED.sub(r"\1—", parts)
    return parts


def placeholder_legend(vocabulary):
    """Explain unresolved forms, not the dashes in absent slots."""
    for entry in vocabulary:
        parts = entry.get("principal_parts")
        if (entry.get("pos") == "verb" and isinstance(parts, str)
                and _UNVERIFIED.search(parts)):
            return "Verb forms: ? = not yet verified."
    return ""
