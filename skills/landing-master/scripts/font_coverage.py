#!/usr/bin/env python3
"""Script coverage and variable axes for Google Fonts families (network, read-only).

Usage: font_coverage.py [--require latin,cyrillic] "Playfair Display" "Oswald" ...
Exit: 0 every family covers the required scripts, 1 coverage gap, 2 usage/setup error.

Subsets come from the Google Fonts CSS API (one unicode-range block per subset);
axes come from the Google Fonts metadata endpoint. A listed subset means the
family has that script's glyphs — it does not prove every glyph of the real copy
exists. Spot-check the rendered page for tofu at 320 px and 200 % zoom.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

CSS_API = "https://fonts.googleapis.com/css2"
METADATA_URL = "https://fonts.google.com/metadata/fonts"
UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
)
SUBSET_COMMENT = re.compile(r"/\*\s*([a-z\-]+)\s*\*/")


def parse_subsets(css: str) -> list[str]:
    """Sorted subset names from the `/* cyrillic */` comments of a CSS API response."""
    return sorted(set(SUBSET_COMMENT.findall(css)))


def parse_axes(raw: str) -> dict[str, list[dict]]:
    """family -> axes list, from the metadata endpoint's JSON object."""
    start = raw.find("{")
    if start < 0:
        raise ValueError("no JSON object in metadata response")
    data = json.loads(raw[start:])
    return {item.get("family", ""): item.get("axes", []) for item in data.get("familyMetadataList", [])}


def fetch(url: str, timeout: int = 25) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return response.read().decode("utf-8", "replace")


def format_axes(axes: list[dict] | None) -> str:
    if not axes:
        return "-"
    return ", ".join(f"{a.get('tag')} {a.get('min')}..{a.get('max')}" for a in axes)


def report_row(family: str, subsets: list[str], axes: list[dict] | None, required: list[str]) -> tuple[str, bool]:
    """One output line and whether a required subset is missing (axes None = metadata unavailable)."""
    axes_text, variable = ("n/a", "?") if axes is None else (format_axes(axes), "yes" if axes else "no")
    line = f"{family} | {' '.join(subsets) or '-'} | {axes_text} | {variable}"
    missing = [s for s in required if s not in subsets]
    if missing:
        line += f" | MISSING {','.join(missing)}"
    return line, bool(missing)


def main() -> int:
    ap = argparse.ArgumentParser(description="Script coverage and axes of Google Fonts families.")
    ap.add_argument("families", nargs="*", help='family names in quotes, e.g. "Playfair Display"')
    ap.add_argument("--require", default="", help="comma-separated subsets every family must have (e.g. latin,cyrillic)")
    args = ap.parse_args()
    if not args.families:
        ap.print_usage(sys.stderr)
        return 2
    required = [s.strip() for s in args.require.split(",") if s.strip()]

    try:
        meta = parse_axes(fetch(METADATA_URL, timeout=40))
    except Exception as exc:  # noqa: BLE001 - any failure means "axes unknown", not "no axes"
        meta = {}
        print(f"metadata endpoint unavailable ({exc}); axes column will show n/a", file=sys.stderr)

    lower_meta = {k.lower(): v for k, v in meta.items()}
    gaps = 0
    errors = 0
    print("family | subsets | axes | variable")
    for family in args.families:
        try:
            css = fetch(CSS_API + "?" + urllib.parse.urlencode({"family": family, "display": "swap"}))
        except urllib.error.HTTPError as exc:
            print(f"{family} | HTTP {exc.code} (unknown family?) | - | -")
            errors += 1
            continue
        except Exception as exc:  # noqa: BLE001
            print(f"{family} | ERROR {exc} | - | -")
            errors += 1
            continue
        subsets = parse_subsets(css)
        line, gap = report_row(family, subsets, lower_meta.get(family.lower()), required)
        gaps += gap
        print(line)
        time.sleep(0.15)

    if errors:
        print(f"font_coverage.py: {errors} request error(s).", file=sys.stderr)
        return 2
    if gaps:
        print(f"font_coverage.py: {gaps} family/families lack a required subset ({','.join(required)}).")
        return 1
    print(f"font_coverage.py: {len(args.families)} families checked; no missing required subsets.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
