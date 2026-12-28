"""Approximate catalogue overlay rectangles, shared by the builder and diagnostic previews.
All coordinates are relative to the final card, never to the surrounding sheet.
"""

# Fractions of width and height (left, top, right, bottom). See references/platforms.md.
ZONES = {
    "heart": (0.77, 0.00, 1.00, 0.16),
    "bottom band": (0.00, 0.807, 1.00, 1.0),
}
WB_TOP = (0.0, 0.0, 1.0, 0.13)


def overlays(market: str):
    if market in ("all", "ozon", "yandex"):
        yield from ZONES.items()
    if market in ("all", "wb"):
        yield "WB", WB_TOP
