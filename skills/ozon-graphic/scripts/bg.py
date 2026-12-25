#!/usr/bin/env python3
"""Find a photo background on the open web (Openverse + Wikimedia Commons), look at candidates, fetch one.

    python bg.py search "wooden desk top view"             -> ./bg-search/sheet.jpg + candidates.json
    python bg.py search "marble texture" --ratio tall --n 12
    python bg.py get 3                                      -> ./bg-3.jpg (+ a line in CREDITS.txt)
    python bg.py list                                       # candidates table again

Two steps on purpose: search relevance is mediocre, so every candidate's thumbnail is laid out on one
contact sheet with its number and licence — look at the sheet, then fetch only the image you chose.

Licences: CC0, public domain and CC BY are accepted and every fetch is written to CREDITS.txt; when the
line says "attribution required", tell the user to keep that credit in the listing. --no-attribution
limits the search to CC0 / public domain. Openverse allows 10 anonymous searches a day; on HTTP 429 the
search falls back to Commons alone.
"""
from __future__ import annotations

import argparse
import html
import io
import json
import math
import os
import re
import sys
import time
import urllib.parse

sys.dont_write_bytecode = True  # keep the skill folder free of __pycache__
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import WIKI_UA, Fail, die, fail_from, http_get, http_json, reconfigure_stdio, write_json  # noqa: E402
from imutil import alpha_stats, fit_within, load_font  # noqa: E402

OPENVERSE = "https://api.openverse.org/v1/images/"
COMMONS = "https://commons.wikimedia.org/w/api.php"
PD_LICENSE = re.compile(r"^(cc0|public domain|pdm)\b", re.I)
CC_BY = re.compile(r"^cc by( \d+(\.\d+)?)?$", re.I)  # no -SA, -NC, -ND: those cannot go on a product card freely
LICENSE_NAMES = {"cc0": "CC0", "pdm": "Public domain (PDM)", "by": "CC BY"}
RATIOS = ("tall", "wide", "square", "any")


def license_ok(name: str, attribution_ok: bool) -> bool:
    return bool(PD_LICENSE.match(name)) or (attribution_ok and bool(CC_BY.match(name)))


def ratio_ok(w: int, h: int, ratio: str) -> bool:
    if ratio == "tall":
        return h >= w * 0.9
    if ratio == "wide":
        return w >= h * 0.9
    if ratio == "square":
        return 0.85 <= w / max(h, 1) <= 1.15
    return True


def search_openverse(q: str, n: int, ratio: str, attribution_ok: bool, category: str) -> list[dict]:
    params = {"q": q, "license": "cc0,pdm,by" if attribution_ok else "cc0,pdm", "page_size": min(n, 20), "mature": "false"}
    if ratio != "any":
        params["aspect_ratio"] = ratio
    if category != "any":
        params["category"] = category
    data = http_json(OPENVERSE + "?" + urllib.parse.urlencode(params), headers={"Accept": "application/json"}, what="Openverse search")
    out = []
    for r in data.get("results", []):
        code = r.get("license", "")
        out.append(dict(source="openverse", title=r.get("title") or "", creator=r.get("creator") or "unknown",
                        license=f"{LICENSE_NAMES.get(code, code.upper())} {r.get('license_version') or ''}".strip(),
                        license_url=r.get("license_url") or "", page=r.get("foreign_landing_url") or "",
                        url=r["url"], thumb=r.get("thumbnail") or r["url"], width=r.get("width") or 0, height=r.get("height") or 0))
    return out


def search_commons(q: str, n: int, ratio: str, attribution_ok: bool) -> list[dict]:
    params = {"action": "query", "format": "json", "generator": "search", "gsrsearch": f"{q} filetype:bitmap",
              "gsrnamespace": 6, "gsrlimit": min(n * 3, 50), "prop": "imageinfo",
              "iiprop": "url|size|mime|extmetadata", "iiurlwidth": 480}
    data = http_json(COMMONS + "?" + urllib.parse.urlencode(params), headers={"User-Agent": WIKI_UA}, what="Wikimedia Commons search")
    out = []
    for page in ((data.get("query") or {}).get("pages") or {}).values():
        info = (page.get("imageinfo") or [{}])[0]
        w, h = info.get("width", 0), info.get("height", 0)
        if info.get("mime") not in ("image/jpeg", "image/png", "image/webp") or min(w, h) < 700 or not ratio_ok(w, h, ratio):
            continue
        meta = info.get("extmetadata") or {}
        lic = html.unescape((meta.get("LicenseShortName") or {}).get("value") or "").strip()
        if not license_ok(lic, attribution_ok):
            continue
        out.append(dict(source="commons", title=page["title"].removeprefix("File:"), creator=strip_tags((meta.get("Artist") or {}).get("value") or "unknown"),
                        license=lic, license_url=(meta.get("LicenseUrl") or {}).get("value") or "", page=info.get("descriptionurl") or "",
                        url=info["url"], thumb=info.get("thumburl") or info["url"], width=w, height=h))
    return out


def strip_tags(text: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", text))).strip()[:60]


def cmd_search(args) -> None:
    from PIL import Image, ImageDraw, ImageOps
    sources = [s.strip() for s in args.source.split(",") if s.strip()]
    attribution_ok = not args.no_attribution
    found: list[dict] = []
    if "openverse" in sources:
        try:
            found += search_openverse(args.query, args.n, args.ratio, attribution_ok, args.category)
        except Fail as e:
            print(f"note: Openverse skipped ({e}); using Wikimedia Commons only")
    if "commons" in sources and len(found) < args.n:
        found += search_commons(args.query, args.n - len(found), args.ratio, attribution_ok)
    if not found:
        die(f"nothing found for \"{args.query}\"", hint="try simpler words (2–3 nouns), --ratio any, or --source commons")
    os.makedirs(os.path.join(args.out, "thumbs"), exist_ok=True)
    kept, thumbs = [], []
    for c in found:
        if len(kept) >= args.n:
            break
        path = os.path.join(args.out, "thumbs", f"{len(kept) + 1:02d}.img")
        try:
            data, _ = http_get(c["thumb"], headers={"User-Agent": WIKI_UA}, timeout=30, retries=1, what="thumbnail")
        except Fail:
            continue
        time.sleep(0.4)  # Wikimedia and Openverse throttle bursts of downloads
        with open(path, "wb") as fh:
            fh.write(data)
        kept.append(c)
        thumbs.append(path)
    cols, cw, ch, cap = 4, 300, 300, 96
    rows = math.ceil(len(kept) / cols)
    sheet = Image.new("RGB", (cols * cw, rows * (ch + cap)), "white")
    draw = ImageDraw.Draw(sheet)
    font, small = load_font(16), load_font(14)
    for i, (c, path) in enumerate(zip(kept, thumbs)):
        x, y = (i % cols) * cw, (i // cols) * (ch + cap)
        try:
            sheet.paste(ImageOps.fit(Image.open(path).convert("RGB"), (cw - 8, ch - 8), Image.LANCZOS), (x + 4, y + 4))
        except OSError:
            draw.rectangle((x + 4, y + 4, x + cw - 4, y + ch - 4), fill=(225, 225, 225))
        draw.text((x + 8, y + ch + 4), f"#{i + 1}  {c['license']}  ·  {c['source']}", fill=(0, 0, 0), font=font)
        title = c["title"][:44] + ("…" if len(c["title"]) > 44 else "")
        draw.text((x + 8, y + ch + 26), title, fill=(70, 70, 70), font=small)
        draw.text((x + 8, y + ch + 46), f"{c['width']}×{c['height']}  ·  {c['creator'][:30]}", fill=(110, 110, 110), font=small)
    sheet_path = os.path.join(args.out, "sheet.jpg")
    sheet.save(sheet_path, "JPEG", quality=86)
    write_json(os.path.join(args.out, "candidates.json"), kept)
    print(f"{len(kept)} candidates -> {sheet_path}")
    print_table(kept)
    print("\nnext: open the sheet, then  python bg.py get <number>")


def print_table(kept: list[dict]) -> None:
    for i, c in enumerate(kept, 1):
        print(f"  #{i:<2} {c['license']:18} {c['source']:8} {c['width']}×{c['height']:<5} {c['title'][:60]}")


def commons_large(c: dict) -> str:
    """A pre-rendered large thumbnail instead of the original: Wikimedia rate-limits original downloads
    hard (HTTP 429, 10-minute penalty) and asks for the common widths: 960, 1280, 1920, 3840."""
    m = re.match(r"^(https://(?:upload|thumb)\.wikimedia\.org/wikipedia/commons/thumb/\w/\w\w/[^/]+/)\d+px-([^?]+)", c["thumb"])
    if not m:
        return c["url"]  # too small to thumbnail (or not renderable): the API already returned the original
    width = max((w for w in (500, 960, 1280, 1920, 3840) if w <= c["width"]), default=500)
    return f"{m.group(1)}{width}px-{m.group(2)}"


def cmd_get(args) -> None:
    from PIL import Image
    try:
        with open(os.path.join(args.dir, "candidates.json"), encoding="utf-8") as fh:
            data = json.load(fh)
    except OSError:
        die(f"no candidates.json in {args.dir}", hint='run  python bg.py search "<query>"  first')
    if not 1 <= args.number <= len(data):
        die(f"there are only {len(data)} candidates", hint="python bg.py list")
    c = data[args.number - 1]
    out = args.out or f"bg-{args.number}.jpg"
    url = commons_large(c) if c["source"] == "commons" else c["url"]
    raw, _ = http_get(url, headers={"User-Agent": WIKI_UA}, timeout=180, what="image")
    im = fit_within(Image.open(io.BytesIO(raw)), args.max)
    if alpha_stats(im)["transparent"] > 0.005:
        out = os.path.splitext(out)[0] + ".png"
        im.save(out, "PNG", optimize=True)
    else:
        im.convert("RGB").save(out, "JPEG", quality=92, subsampling=0, optimize=True)
    credit = f"{os.path.basename(out)} | {c['title']} | {c['creator']} | {c['license']} | {c['page'] or c['license_url']}"
    with open(os.path.join(os.path.dirname(os.path.abspath(out)), "CREDITS.txt"), "a", encoding="utf-8") as fh:
        fh.write(credit + "\n")
    print(f"saved {out} ({im.width}×{im.height})")
    print(f"credit: {credit}" + ("" if re.match(r"^(cc0|public domain)", c["license"], re.I) else "   <- attribution required, keep it in the listing or description"))


def main() -> None:
    reconfigure_stdio()
    ap = argparse.ArgumentParser(description="Search and fetch photo backgrounds.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search", help="search Openverse and Wikimedia Commons")
    s.add_argument("query")
    s.add_argument("--n", type=int, default=12, help="how many candidates on the sheet (default 12)")
    s.add_argument("--ratio", default="tall", choices=RATIOS, help="target orientation (default tall, i.e. 3:4)")
    s.add_argument("--category", default="any", choices=["photograph", "illustration", "any"])
    s.add_argument("--no-attribution", action="store_true", help="CC0 / public domain only (default also accepts CC BY and records the credit)")
    s.add_argument("--source", default="openverse,commons")
    s.add_argument("--out", default="bg-search", help="folder for the sheet and candidates")
    g = sub.add_parser("get", help="download a candidate at full size")
    g.add_argument("number", type=int)
    g.add_argument("--dir", default="bg-search")
    g.add_argument("--out", help="output file (default ./bg-<number>.jpg)")
    g.add_argument("--max", type=int, default=2400, help="downscale to this many px on the long edge (default 2400)")
    sub.add_parser("list", help="print the candidate table again").add_argument("--dir", default="bg-search")
    args = ap.parse_args()
    try:
        if args.cmd == "search":
            cmd_search(args)
        elif args.cmd == "get":
            cmd_get(args)
        else:
            with open(os.path.join(args.dir, "candidates.json"), encoding="utf-8") as fh:
                print_table(json.load(fh))
    except (Fail, ImportError) as e:
        fail_from(e, "pip install pillow")


if __name__ == "__main__":
    main()
