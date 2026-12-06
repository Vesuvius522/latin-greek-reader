"""Show the distinction between a particle and a participle on reader pages."""

def display_pos(value):
    """Preserve existing labels except for the two that collide as 'part.'."""
    if not value:
        return ""
    name = value.strip().casefold().rstrip(".")
    if name in {"particle", "participle"}:
        return name
    return f"{value[:4]}."
