#!/usr/bin/env python3
"""WCAG sRGB contrast for a flat color pair; no dependencies or network."""
import argparse
import math
import re
import sys


def color(value):
    value = value.removeprefix("#")
    if not re.fullmatch(r"(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})", value):
        raise ValueError("Use #RGB, #RGBA, #RRGGBB or #RRGGBBAA.")
    if len(value) in (3, 4):
        value = "".join(char * 2 for char in value)
    channels = tuple(int(value[index:index + 2], 16) / 255 for index in range(0, len(value), 2))
    return channels if len(channels) == 4 else channels + (1.0,)


def luminance(rgb):
    linear = tuple(channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4 for channel in rgb)
    return sum(channel * weight for channel, weight in zip(linear, (0.2126, 0.7152, 0.0722)))


def contrast(foreground, background):
    fg, bg = color(foreground), color(background)
    if bg[3] != 1:
        raise ValueError("Background must be opaque. Resolve its actual backdrop first.")
    composite = tuple(fg[index] * fg[3] + bg[index] * (1 - fg[3]) for index in range(3))
    a, b = sorted((luminance(composite), luminance(bg[:3])))
    return (b + 0.05) / (a + 0.05)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("foreground")
    parser.add_argument("background")
    parser.add_argument("--min", type=float, default=4.5, dest="minimum", help="Threshold from 1 to 21; default 4.5")
    args = parser.parse_args(argv)
    if not math.isfinite(args.minimum) or not 1 <= args.minimum <= 21:
        parser.error("--min must be finite and between 1 and 21")
    try:
        ratio = contrast(args.foreground, args.background)
    except ValueError as error:
        parser.error(str(error))
    passed = ratio + 1e-12 >= args.minimum
    print(f"{'PASS' if passed else 'FAIL'} {ratio:.4f}:1 (minimum {args.minimum:g}:1)")
    print("Flat sRGB pair only; not a photo, gradient, glass or full-page accessibility audit.")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
