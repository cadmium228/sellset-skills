#!/usr/bin/env python3
"""Check local font glyphs offline or look up Google Fonts families online.

Usage: font_coverage.py [--require latin,cyrillic] "Playfair Display" "Oswald" ...
       font_coverage.py --file assets/Onest.ttf --text "Ёж 1 250 ₽"
       font_coverage.py --file page.woff2 --text-file copy.txt
Exit: 0 no gaps detected, 1 coverage gap, 2 usage/setup error.

Local mode needs fontTools (plus Brotli for WOFF2). It checks the font's
Unicode cmap against plain UTF-8 copy, not shaping, fallback or actual CSS
selection. It makes no HTTP requests and never falls back to a family lookup.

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
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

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


def check_file(path: Path, text: str) -> int:
    # Ignore controls, formatting characters and variation selectors. Spaces
    # such as U+202F in prices can have distinct glyphs, so keep them.
    codes = {
        ord(ch) for ch in text
        if unicodedata.category(ch) not in {"Cc", "Cf"}
        and not 0xFE00 <= ord(ch) <= 0xFE0F
        and not 0xE0100 <= ord(ch) <= 0xE01EF
    }
    if not any(not chr(code).isspace() for code in codes):
        print("No printable copy to check.", file=sys.stderr)
        return 2
    try:
        from fontTools.ttLib import TTFont
    except ImportError:
        print("Local mode requires fontTools. WOFF2 also needs Brotli.", file=sys.stderr)
        return 2
    try:
        with TTFont(path, lazy=True) as font:
            cmap = font.getBestCmap()
            if not cmap:
                raise ValueError("no usable Unicode cmap")
            missing = sorted(code for code in codes if cmap.get(code, ".notdef") == ".notdef")
    except Exception as exc:
        print(f"Cannot read {path}: {exc}", file=sys.stderr)
        return 2
    print(f"{path} | Unicode cmap: checked={len(codes)}, missing={len(missing)}")
    if missing:
        print("MISSING " + ", ".join(f"U+{code:04X} {chr(code)!r}" for code in missing))
        return 1
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Check a font file offline or Google Fonts family subsets online.")
    ap.add_argument("families", nargs="*", help='family names in quotes, e.g. "Playfair Display"')
    ap.add_argument("--require", help="online only: required subsets (e.g. latin,cyrillic)")
    ap.add_argument("--file", type=Path, help="offline only: local font file")
    copy = ap.add_mutually_exclusive_group()
    copy.add_argument("--text", help="offline only: literal copy to check")
    copy.add_argument("--text-file", type=Path, help="offline only: plain UTF-8 copy")
    args = ap.parse_args()
    if args.file is not None or args.text is not None or args.text_file is not None:
        if args.families or args.require is not None:
            ap.error("local font checks cannot be mixed with family names or --require")
        if args.file is None or (args.text is None and args.text_file is None):
            ap.error("offline mode needs --file and either --text or --text-file")
        try:
            text = args.text_file.read_text(encoding="utf-8-sig") if args.text_file else args.text
        except (OSError, ValueError) as exc:
            ap.error(f"cannot read copy: {exc}")
        return check_file(args.file, text)
    if not args.families:
        ap.print_usage(sys.stderr)
        return 2
    if any(re.search(r"[/\\]|\.(?:ttf|otf|ttc|woff2?)$", name, re.I) for name in args.families):
        ap.error("use --file with --text or --text-file for local fonts")
    required = [s.strip() for s in (args.require or "").split(",") if s.strip()]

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
