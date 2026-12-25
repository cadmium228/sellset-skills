#!/usr/bin/env python3
"""Look at a product or background photo the way the card will use it.

    python imginfo.py product.jpg bg.png ...

Per image: format and size, whether it has a real transparent background, the box the content
occupies, the background colour and how uniform it is (decides whether a cutout is needed), and the
dominant colours with their share — a ready palette for the card's accent and background.
"""
from __future__ import annotations

import argparse
import os
import sys

sys.dont_write_bytecode = True  # keep the skill folder free of __pycache__
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import die, reconfigure_stdio  # noqa: E402


def describe(path: str) -> None:
    import numpy as np  # noqa: F401 — imutil needs it; a clear message beats a traceback
    from PIL import Image
    from imutil import alpha_stats, border_background, dominant_colors, saturation
    try:
        im = Image.open(path)
        im.load()
    except OSError as e:
        die(f"{path}: {e}")
    print(f"== {path}")
    print(f"   format  : {im.format} {im.width}×{im.height}, {im.mode}")
    a = alpha_stats(im)
    if a["has_alpha"] and a["transparent"] > 0.005:
        x0, y0, x1, y1 = a["bbox"]
        print(f"   alpha   : transparent background ({a['transparent']:.0%} of the frame), content box {x1 - x0}×{y1 - y0} at ({x0}, {y0})")
        print("   verdict : ready for any background; trim the margins (cutout.py does it)")
    else:
        bg, busy, coverage = border_background(im)
        light = sum(bg) > 600
        print(f"   alpha   : none")
        print(f"   border  : #{bg[0]:02x}{bg[1]:02x}{bg[2]:02x}, {'plain' if busy < 8 else 'busy'} (texture {busy:.1f}), {coverage:.0%} of the frame is background")
        if busy >= 8:
            print("   verdict : busy background — run cutout.py with --check and look at the sheet; a cluttered photo may need --model all to pick the best model, --crop or --fill-holes (references/components.md)")
        elif light:
            print("   verdict : product on a plain light background — cutout.py lifts it cleanly (or mix-blend-mode: multiply on a light card)")
        else:
            print("   verdict : plain dark background — cutout.py works; a multiply blend will not")
    colors = dominant_colors(im)
    accent = next((c for c, _ in colors if saturation(c) > 0.25), None)
    print("   palette : " + ", ".join(f"{c} {s:.0%}" for c, s in colors))
    if accent:
        print(f"   accent  : {accent} (the most common saturated colour)")
    if max(im.size) < 900:
        print(f"   low-res : only {im.width}×{im.height}; a hero shot above ~800px will look soft")
    print()


def main() -> None:
    reconfigure_stdio()
    ap = argparse.ArgumentParser(description="Inspect product and background images.")
    ap.add_argument("images", nargs="+")
    try:
        for path in ap.parse_args().images:
            describe(path)
    except ImportError as e:
        die(f"missing dependency: {e.name}", hint="pip install pillow numpy")


if __name__ == "__main__":
    main()
