#!/usr/bin/env python3
"""WCAG contrast of flat sRGB colors in hex or CSS rgb()/rgba() notation."""
import argparse
import math
import re
import sys


def _channel(token, scale):
    if not re.fullmatch(r"[+-]?(?:[0-9]*\.[0-9]+|[0-9]+)(?:[eE][+-]?[0-9]+)?%?", token):
        raise ValueError("Expected a numeric RGB or alpha channel, optionally in percent.")
    level = float(token.removesuffix("%")) / (100 if token.endswith("%") else scale)
    if not 0 <= level <= 1:
        raise ValueError("Use RGB 0..255, alpha 0..1, or percentages 0..100%.")
    return level


def color(value):
    value = value.strip()
    functional = re.fullmatch(r"rgba?\(([^()]*)\)", value, re.I)
    if functional:
        parts = functional.group(1)
        if "," in parts:
            fields = [field.strip() for field in parts.split(",")]
            if len(fields) not in (3, 4) or len({c.endswith("%") for c in fields[:3]}) != 1:
                raise ValueError("Comma syntax needs three RGB channels with matching units and optional alpha.")
            rgb, alpha = fields[:3], fields[3] if len(fields) == 4 else "1"
        else:
            values, slash, opacity = parts.partition("/")
            rgb, alpha = values.split(), opacity.strip() if slash else "1"
            if len(rgb) != 3:
                raise ValueError("Use rgb(R G B) or rgb(R G B / alpha).")
        return tuple(_channel(c, 255) for c in rgb) + (_channel(alpha, 1),)
    value = value.removeprefix("#")
    if not re.fullmatch(r"(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})", value):
        raise ValueError("Use #RGB, #RGBA, #RRGGBB, #RRGGBBAA or rgb()/rgba().")
    if len(value) in (3, 4):
        value = "".join(char * 2 for char in value)
    channels = tuple(int(value[index:index + 2], 16) / 255 for index in range(0, len(value), 2))
    return channels if len(channels) == 4 else channels + (1.0,)


def luminance(rgb):
    linear = tuple(channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4 for channel in rgb)
    return sum(channel * weight for channel, weight in zip(linear, (0.2126, 0.7152, 0.0722)))


def _over(layer, base):
    return tuple(layer[i] * layer[3] + base[i] * (1 - layer[3]) for i in range(3))


def contrast(foreground, background, backdrop=None):
    fg, bg = color(foreground), color(background)
    if backdrop is not None:
        base = color(backdrop)
        if base[3] != 1:
            raise ValueError("--backdrop must be opaque.")
        surface = _over(bg, base)
    elif bg[3] != 1:
        raise ValueError("A translucent background needs its actual opaque --backdrop.")
    else:
        surface = bg[:3]
    a, b = sorted((luminance(_over(fg, surface)), luminance(surface)))
    return (b + 0.05) / (a + 0.05)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("foreground")
    parser.add_argument("background")
    parser.add_argument("--backdrop", help="Opaque color beneath a translucent background")
    parser.add_argument("--min", type=float, default=4.5, dest="minimum", help="Threshold from 1 to 21; default 4.5")
    args = parser.parse_args(argv)
    if not math.isfinite(args.minimum) or not 1 <= args.minimum <= 21:
        parser.error("--min must be finite and between 1 and 21")
    try:
        ratio = contrast(args.foreground, args.background, args.backdrop)
    except ValueError as error:
        parser.error(str(error))
    passed = ratio >= args.minimum
    display = f"{ratio:.4f}"
    if not passed and float(display) >= args.minimum:
        display = str(ratio)
    print(f"{'PASS' if passed else 'FAIL'} {display}:1 (minimum {args.minimum}:1, compared before rounding)")
    print("Flat sRGB pair only; not a photo, gradient, glass or full-page accessibility audit.")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
