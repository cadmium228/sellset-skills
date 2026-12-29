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
from common import Fail, die, reconfigure_stdio  # noqa: E402


def describe(path: str) -> None:
    from imutil import alpha_stats, border_background, dominant_colors, open_photo, saturation
    im = open_photo(path)
    print(f"== {path}")
    print(f"   format  : {im.format} {im.width}×{im.height}, {im.mode} (after EXIF rotation)")
    a = alpha_stats(im)
    if a["has_alpha"] and a["transparent"] > 0.005:
        x0, y0, x1, y1 = a["bbox"]
        print(f"   alpha   : transparent background ({a['transparent']:.0%} of the frame), content box {x1 - x0}×{y1 - y0} at ({x0}, {y0})")
        print("   next    : inspect the silhouette and edge on contrasting backgrounds; cutout.py can trim the margins")
    else:
        bg, busy, coverage = border_background(im)
        light = sum(bg) > 600
        print("   alpha   : no clear transparent background")
        print(f"   border  : #{bg[0]:02x}{bg[1]:02x}{bg[2]:02x}, {'plain' if busy < 8 else 'busy'} (texture {busy:.1f}), {coverage:.0%} of the frame resembles the border")
        if busy >= 8:
            print("   verdict : busy background — run cutout.py with --check and look at the sheet; a cluttered photo may need --model all to pick the best model, --crop or --fill-holes (references/components.md)")
        elif light:
            print("   next    : light border — inspect the original or use cutout.py --check")
        else:
            print("   next    : dark border — inspect the original or use cutout.py --check")
    colors = dominant_colors(im)
    accent = next((c for c, _ in colors if saturation(c) > 0.25), None)
    print("   palette : " + ", ".join(f"{c} {s:.0%}" for c, s in colors))
    if accent:
        print(f"   accent  : {accent} (the most common saturated colour)")
    w, h = im.size
    if a["bbox"]:
        x0, y0, x1, y1 = a["bbox"]
        w, h = x1 - x0, y1 - y0
    if max(w, h) < 900:
        scope = "visible content" if (w, h) != im.size else "frame"
        print(f"   low-res : {scope} is only {w}×{h}; check native pixels against the planned placement")
    print()


def main() -> None:
    reconfigure_stdio()
    ap = argparse.ArgumentParser(description="Inspect product and background images.")
    ap.add_argument("images", nargs="+")
    failed = False
    for path in ap.parse_args().images:
        try:
            describe(path)
        except ImportError as e:
            die(f"missing dependency: {e.name}", hint="pip install pillow numpy")
        except Fail as e:
            failed = True
            message = str(e)
            if not message.startswith(path + ":"):
                message = f"{path}: {message}"
            print(f"ERROR: {message}", file=sys.stderr)
            if e.hint:
                print(f"fix:   {e.hint}", file=sys.stderr)
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
