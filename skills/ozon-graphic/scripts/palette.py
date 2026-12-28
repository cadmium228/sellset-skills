#!/usr/bin/env python3
"""Suggest opaque CSS colour pairs from an oriented photo or transparent cutout.

    python palette.py product.png [--json]
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import Fail, die, reconfigure_stdio  # noqa: E402
from imutil import alpha_stats, dominant_colors, open_photo, saturation  # noqa: E402


def luminance(color: str) -> float:
    """Relative luminance of an opaque sRGB swatch."""
    rgb = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in rgb]
    return sum(v * w for v, w in zip(linear, (0.2126, 0.7152, 0.0722)))


def contrast(a: str, b: str) -> float:
    lo, hi = sorted((luminance(a), luminance(b)))
    return (hi + 0.05) / (lo + 0.05)


def ink_for(color: str) -> str:
    return max(("#000000", "#ffffff"), key=lambda ink: contrast(color, ink))


def propose(path: str) -> dict:
    im = open_photo(path)
    stats = alpha_stats(im)
    colors = dominant_colors(im)
    main = colors[0][0]
    accent = next((c for c, fraction in colors if fraction >= 0.02 and saturation(c) >= 0.25), main)
    paper = max(("#ffffff", "#16181c"), key=lambda c: contrast(main, c))
    css = {"--paper": paper, "--ink": ink_for(paper),
           "--accent": accent, "--accent-ink": ink_for(accent)}
    pairs = []
    for fg, bg in (("--ink", "--paper"), ("--accent-ink", "--accent"), ("--accent", "--paper")):
        ratio = contrast(css[fg], css[bg])
        pairs.append({"foreground": fg, "background": bg, "ratio": round(ratio, 3),
                      "normal_text": ratio >= 4.5, "large_text": ratio >= 3.0})
    return {
        "image": path,
        "scope": "visible alpha, weighted by opacity" if stats["transparent"] or stats["semi"] else "whole frame including background",
        "palette": [{"hex": c, "share": round(share, 5)} for c, share in colors],
        "css": css,
        "contrast": pairs,
        "note": "Suggestions for solid fills only. Check the actual card, especially photos, gradients and glass.",
    }


def main() -> None:
    reconfigure_stdio()
    parser = argparse.ArgumentParser(description="Sample visible colours and suggest contrast pairs for a card.")
    parser.add_argument("image")
    parser.add_argument("--json", action="store_true", help="print a JSON object with numeric contrast ratios")
    args = parser.parse_args()
    try:
        report = propose(args.image)
    except Fail as exc:
        die(str(exc), hint=exc.hint)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return
    print(f"== {args.image} ({report['scope']})")
    print("palette  : " + ", ".join(f"{p['hex']} {p['share']:.1%}" for p in report["palette"]))
    print(":root { " + " ".join(f"{k}: {v};" for k, v in report["css"].items()) + " }")
    for pair in report["contrast"]:
        role = "normal text" if pair["normal_text"] else "large text only" if pair["large_text"] else "avoid for text"
        print(f"{pair['foreground']} on {pair['background']}: {pair['ratio']:.3f}:1 ({role})")
    print(report["note"])


if __name__ == "__main__":
    main()
