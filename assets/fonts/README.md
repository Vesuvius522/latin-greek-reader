# Fonts

**Cardo**, by David J. Perry — a Renaissance-style face designed for classicists,
medievalists, and linguists. Bundled here because the skill may run in a sandbox
with no network, and because the alternatives silently drop macrons.

Licensed under the SIL Open Font License 1.1 (`OFL.txt`), which permits
redistribution as part of a larger work. The font may not be sold on its own.

Chosen over Liberation Serif and DejaVu Serif for three reasons: it sets Latin
in a text face rather than a Times clone; it carries full polytonic Greek, so a
Greek reader needs no second font; and it includes breves as well as macrons,
which matters if prosody is ever marked.

`render_pdf.py` prefers Cardo and falls back to Liberation Serif then DejaVu
Serif if it is missing, verifying macron coverage before trusting any of them.
