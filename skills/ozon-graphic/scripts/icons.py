#!/usr/bin/env python3
"""Icon search over Iconify: 150+ open-licensed sets through one endpoint.

    python icons.py sets                                  # recommended sets with live license info
    python icons.py search drop droplet                   # icon names grouped by set (line sets)
    python icons.py search gift --sets fluent-color,noto  # colour / 3D sets
    python icons.py preview lucide:box ph:package --out icons.png   # look before you commit

Never type an icon name from memory: about half of the plausible names do not exist, and a 404 fails
the build. Search first, then put the exact `prefix:name` into the card:

    <i data-icon="lucide:check"></i>
"""
from __future__ import annotations

import argparse
import os
import sys
import urllib.parse

sys.dont_write_bytecode = True  # keep the skill folder free of __pycache__
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import Fail, die, fail_from, http_get, http_json, reconfigure_stdio  # noqa: E402

API = "https://api.iconify.design"
LINE_SETS = ["lucide", "tabler", "ph", "solar", "iconoir", "hugeicons", "mynaui", "mingcute", "iconamoon",
             "material-symbols", "mdi", "fluent", "ri", "clarity", "tdesign", "ix", "uil", "bi", "ion",
             "octicon", "fa7-solid", "streamline-flex", "glyphs", "eva", "basil", "gravity-ui", "jam",
             "akar-icons", "majesticons", "heroicons", "carbon", "bx", "icon-park-outline"]
COLOR_SETS = ["fluent-color", "fluent-emoji", "fluent-emoji-flat", "noto", "noto-v1", "twemoji", "openmoji",
              "icon-park-solid", "icon-park-twotone", "flat-color-icons", "streamline-color"]
NOTES = {
    "lucide": "clean 2px line, consistent — default",
    "tabler": "line, 7000+ names, filled twins (`*-filled`)",
    "ph": "Phosphor: -thin/-light/-bold/-fill/-duotone twins",
    "iconoir": "thin airy line",
    "hugeicons": "6000+ mixed line sets",
    "material-symbols": "filled by default; `-outline`, `-rounded`, `-sharp` twins",
    "mdi": "Material Design Icons, 7000+ filled",
    "fluent": "Microsoft Fluent; `-filled` / `-regular` twins",
    "ri": "Remix: `-line` / `-fill` twins",
    "gravity-ui": "tight 16px grid line icons",
    "jam": "chunky friendly line",
    "akar-icons": "simple line",
    "majesticons": "rounded line",
    "heroicons": "Tailwind's outline / solid",
    "carbon": "IBM Carbon line",
    "bx": "Boxicons",
    "icon-park-outline": "ByteDANCE outline, twotone and solid twins",
    "fluent-color": "Microsoft Fluent colour illustrations",
    "fluent-emoji": "Fluent 3D emoji (the open-licensed Apple-emoji look-alike)",
    "fluent-emoji-flat": "Fluent flat emoji",
    "noto": "Google Noto colour emoji",
    "icon-park-solid": "filled colour icons",
    "icon-park-twotone": "two-tone colour icons",
    "flat-color-icons": "flat colour illustrations",
    "streamline-color": "bold colour illustrations (CC-BY: credit needed)",
    "solar": "Solar: -bold / -linear / -outline / -duotone twins (CC-BY: credit needed)",
    "mynaui": "Myna UI: clean 24px line + solid",
    "mingcute": "MingCute: rounded line and `-fill` twins",
    "iconamoon": "IconaMoon: thin line + fill (CC-BY: credit needed)",
    "clarity": "Clarity: line + `-solid`",
    "tdesign": "TDesign: line + `-filled` twins",
    "ix": "Siemens IX: industrial line icons",
    "uil": "Unicons: `-line` / `-solid` / monochrome",
    "bi": "Bootstrap Icons: line and fill",
    "ion": "Ionicons: `-outline` / `-sharp` / filled",
    "octicon": "GitHub Octicons",
    "fa7-solid": "Font Awesome 7 Solid (CC-BY: credit needed)",
    "streamline-flex": "Streamline Flex line (CC-BY: credit needed)",
    "glyphs": "Glyphs: `-line` / `-bold` / `-fill` / `-duotone`",
    "eva": "Eva Icons: `-outline` / `-fill`",
    "basil": "Basil: line + `-solid` (CC-BY: credit needed)",
    "noto-v1": "Noto Emoji v1 (monochrome and colour)",
    "twemoji": "Twitter Emoji (CC-BY: credit needed)",
    "openmoji": "OpenMoji (CC-BY-SA: credit needed)",
}


def cmd_sets(_: argparse.Namespace) -> None:
    data = http_json(f"{API}/collections", timeout=60, what="Iconify collections")
    for title, prefixes in (("LINE", LINE_SETS), ("COLOUR / 3D / EMOJI", COLOR_SETS)):
        print(f"[{title}]")
        for prefix in prefixes:
            info = data.get(prefix)
            if not info:
                print(f"  {prefix:22} (not found)")
                continue
            lic = info.get("license", {})
            flag = "  credit required" if "BY" in lic.get("spdx", "") else ""
            print(f"  {prefix:22} {info['total']:>6}  {lic.get('spdx', '?'):12} {NOTES.get(prefix, '')}{flag}")
        print()
    print(f"{len(data)} sets in total: https://icon-sets.iconify.design")


def cmd_search(args: argparse.Namespace) -> None:
    prefixes = ",".join(s.strip() for s in args.sets.split(",") if s.strip())
    found: dict[str, set[str]] = {}
    for query in args.queries:
        url = f"{API}/search?{urllib.parse.urlencode({'query': query, 'prefixes': prefixes, 'limit': args.limit})}"
        data = http_json(url, what="Iconify search")
        for name in data.get("icons", []):
            prefix = name.split(":", 1)[0]
            found.setdefault(prefix, set()).add(name)
    total = sum(len(v) for v in found.values())
    if not total:
        die(f"no icons for {args.queries} in {prefixes}",
            hint="search matches part of the icon name: try a shorter stem (drop, box, shield, check, star, gift)")
    print(f"{total} icons for {' / '.join(args.queries)}")
    for prefix in sorted(found, key=lambda p: -len(found[p])):
        names = sorted(found[prefix])
        print(f"[{prefix}] {len(names)}: " + ", ".join(n.split(":", 1)[1] for n in names))
    print('\nuse:  <i data-icon="prefix:name"></i>     (set size with font-size or width/height)')
    if args.out:
        # shortest names first: they are the generic icons, long ones are variants
        render_preview(sorted((n for names in found.values() for n in names), key=lambda n: (len(n), n))[:args.limit], args.out)


def render_preview(icons: list[str], out_path: str) -> None:
    """Render icons to a PNG so they can be looked at before use."""
    cells = []
    for name in icons:
        prefix, _, icon = name.partition(":")
        try:
            svg, _ = http_get(f"{API}/{prefix}/{icon}.svg", what=f"icon {name}")
            cells.append((name, svg.decode("utf-8")))
        except Exception as e:  # noqa: BLE001 — report every missing icon, not just the first
            print(f"missing {name}: {e}")
    if not cells:
        die("nothing to preview")
    html = ["<!doctype html><meta charset='utf-8'><style>body{margin:0;padding:24px;background:#fff;"
            "font:14px Arial,sans-serif;color:#333;display:flex;flex-wrap:wrap;gap:12px;width:960px}"
            "figure{margin:0;width:150px;text-align:center}svg{width:96px;height:96px;color:#111}"
            "</style>"]
    for name, svg in cells:
        html.append(f"<figure>{svg}<figcaption>{name}</figcaption></figure>")
    out = os.path.abspath(out_path)
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        die("playwright is not installed", hint="pip install playwright && python -m playwright install chromium")
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--force-color-profile=srgb"])
        page = browser.new_page(viewport={"width": 1008, "height": 600}, device_scale_factor=1)
        page.set_content("".join(html))
        rows = (len(cells) + 5) // 6
        page.set_viewport_size({"width": 1008, "height": max(120, rows * 150 + 48)})
        page.screenshot(path=out, full_page=True)
        browser.close()
    print(f"preview: {out}")


def main() -> None:
    reconfigure_stdio()
    ap = argparse.ArgumentParser(description="Iconify search and preview.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("sets", help="recommended sets with licenses")
    s = sub.add_parser("search", help="find icon names")
    s.add_argument("queries", nargs="+")
    s.add_argument("--sets", default=",".join(LINE_SETS[:5]), help="comma separated Iconify prefixes")
    s.add_argument("--color", action="store_true", help=f"search the colour sets instead ({', '.join(COLOR_SETS)})")
    s.add_argument("--limit", type=int, default=32, help="max icons per query (Iconify caps at 999)")
    s.add_argument("--out", help="also write a preview PNG to this path")
    pv = sub.add_parser("preview", help="render icons to a PNG")
    pv.add_argument("icons", nargs="+")
    pv.add_argument("--out", default="icons-preview.png")
    args = ap.parse_args()
    if args.cmd == "search" and args.color:
        args.sets = ",".join(COLOR_SETS)
    if args.cmd == "preview":
        render_preview(args.icons, args.out)
    else:
        try:
            {"sets": cmd_sets, "search": cmd_search}[args.cmd](args)
        except Fail as e:
            fail_from(e, "check the network, or run python icons.py sets")


if __name__ == "__main__":
    main()
