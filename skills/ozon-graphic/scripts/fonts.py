#!/usr/bin/env python3
"""Google Fonts helper for marketplace cards (Cyrillic first).

    python fonts.py                                # curated catalog, live Google metadata
    python fonts.py --all                          # every Google family with a Cyrillic subset
    python fonts.py search script                  # family names matching a word, Cyrillic only
    python fonts.py check "Bebas Neue" Oswald      # Cyrillic really there? weights, axes, live subsets
    python fonts.py link "Montserrat:900,700" "Inter:400,600"   # ready <link data-embed> for the card

Why it exists: a family without a Cyrillic subset silently falls back to Arial for Russian text, and
a wrong weight in the Google Fonts URL returns HTTP 400, dropping the whole family. Both are invisible
in code and obvious in the render, so verify here before embedding.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
import time
import urllib.parse

sys.dont_write_bytecode = True  # keep the skill folder free of __pycache__
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import UA, Fail, cache_dir, fail_from, http_get, http_json, read_json, reconfigure_stdio, write_json  # noqa: E402

METADATA_URL = "https://fonts.google.com/metadata/fonts"
CSS_URL = "https://fonts.googleapis.com/css2?family={}"
MAX_AGE = 30 * 24 * 3600  # metadata is 2.7 MB; refresh monthly

# (role, family, when it fits). Every family here is listed with a cyrillic subset by Google.
CURATED = [
    ("headline", "Raleway", "HOUSE DEFAULT for all products: variable 100–900, geometric sans with the signature w; 800–900 display, 500–600 text"),
    ("headline", "Onest", "selective alternative: modern Russian grotesque, very even Cyrillic; tech, minimal, poster cards"),
    ("headline", "Montserrat", "geometric, wide; the classic marketplace face for CAPS headlines"),
    ("headline", "Inter", "neutral UI grotesque; tight and legible at any size, the safe default"),
    ("headline", "Inter Tight", "Inter with narrower spacing for very large headlines"),
    ("headline", "Manrope", "geometric with squarish curves; tech, gadgets, food — friendly and round"),
    ("headline", "Golos Text", "clean Russian humanist grotesque; warm, good for food and everyday goods"),
    ("headline", "Rubik", "soft rounded corners; friendly, everyday goods"),
    ("headline", "Raleway", "elegant, thin to black; beauty and fashion"),
    ("headline", "Exo 2", "futuristic; gaming, electronics, sport"),
    ("headline", "Jost", "Futura-like geometry; fashion, cosmetics, minimal cards"),
    ("headline", "Geologica", "variable sharpness and slant; contemporary tech"),
    ("headline", "Wix Madefor Display", "neutral, sturdy display sans"),
    ("headline", "Days One", "wide heavy display; toys, promo-heavy cards"),
    ("headline", "Russo One", "heavy tech/sport display"),
    ("headline", "Play", "minimal tech sans, 400/700 only"),
    ("headline", "El Messiri", "soft wide sans with a warm tone"),
    ("headline", "Philosopher", "quirky Cyrillic; handmade and craft goods"),
    ("condensed", "Oswald", "condensed DIN-like caps; the Cyrillic stand-in for Bebas/Impact"),
    ("condensed", "Roboto Condensed", "compact workhorse for dense feature lists"),
    ("condensed", "Fira Sans Condensed", "compact, slightly techy"),
    ("condensed", "Sofia Sans Condensed", "compact Cyrillic, clean"),
    ("condensed", "Sofia Sans Extra Condensed", "very compact; big caps numbers"),
    ("condensed", "PT Sans Narrow", "narrow Cyrillic classic"),
    ("condensed", "Ubuntu Condensed", "tech-flavoured condensed"),
    ("condensed", "Alumni Sans", "sporty condensed, 12 styles"),
    ("display", "Unbounded", "wide futuristic display; stands out in a feed"),
    ("display", "Tektur", "wide tech display with a width axis"),
    ("display", "Dela Gothic One", "ultra heavy; loud promo cards"),
    ("display", "Rubik Mono One", "monospaced retro-tech display"),
    ("display", "Comfortaa", "rounded geometric display; baby and kids"),
    ("display", "Lobster", "script-like display; food, gifts"),
    ("display", "Forum", "Roman caps; classic, premium"),
    ("display", "Poiret One", "thin Art-Deco; perfume, jewellery"),
    ("display", "Yeseva One", "lush display serif; festive, premium"),
    ("display", "Oi", "ultra bold poster display"),
    ("display", "Kelly Slab", "slab display; craft, tools"),
    ("display", "Press Start 2P", "pixel font; gaming"),
    ("display", "Prosto One", "rounded casual display"),
    ("display", "Rubik Bubbles", "bubble letters; kids"),
    ("display", "Rubik Wet Paint", "wet paint display"),
    ("display", "Rubik Dirt", "grunge texture display"),
    ("display", "Rubik Glitch", "glitch display; gaming, tech"),
    ("display", "Rubik Moonrocks", "stone texture display"),
    ("display", "Shantell Sans", "playful marker-style sans"),
    ("display", "Balsamiq Sans", "comic-like rounded; kids, fun"),
    ("display", "Bellota Text", "light rounded display"),
    ("display", "Underdog", "hand-drawn Slavic display"),
    ("display", "Ruslan Display", "ornate Slavic display; folklore, gifts"),
    ("display", "Monomakh", "old-Russian calligraphic display"),
    ("serif", "Playfair Display", "high-contrast fashion serif"),
    ("serif", "Playfair", "the 2019 cut of Playfair, heavier display weights"),
    ("serif", "Cormorant", "delicate display serif; cosmetics, jewellery"),
    ("serif", "Cormorant Garamond", "bookish garamond"),
    ("serif", "Prata", "elegant Didone-like Cyrillic"),
    ("serif", "Lora", "warm text serif; home, books"),
    ("serif", "PT Serif", "classic Russian text serif"),
    ("serif", "Spectral", "modern serif for long feature text"),
    ("serif", "EB Garamond", "renaissance garamond"),
    ("serif", "Alice", "gentle Cyrillic serif"),
    ("serif", "Oranienbaum", "Russian Didone; premium"),
    ("serif", "Bitter", "slab serif for reading"),
    ("serif", "Roboto Slab", "neutral slab; tools, hardware"),
    ("serif", "Roboto Serif", "neutral serif family"),
    ("serif", "Source Serif 4", "quiet text serif"),
    ("serif", "Vollkorn", "sturdy text serif"),
    ("serif", "Literata", "book serif by Google Play Books"),
    ("serif", "Kurale", "sturdy Cyrillic serif"),
    ("serif", "Ledger", "news serif"),
    ("serif", "Old Standard TT", "pre-revolution Russian book type"),
    ("serif", "Podkova", "slab with a shaped terminal"),
    ("serif", "Gabriela", "delicate Cyrillic serif"),
    ("serif", "Bona Nova", "polished Cyrillic serif"),
    ("text", "Nunito", "rounded terminals; kids, family, soft goods"),
    ("text", "Nunito Sans", "softer humanist sans"),
    ("text", "Open Sans", "humanist, very readable; neutral"),
    ("text", "PT Sans", "classic Russian editorial sans"),
    ("text", "Roboto", "neutral default sans"),
    ("text", "Mulish", "clean geometric sans"),
    ("text", "Ubuntu", "friendly tech sans"),
    ("text", "M PLUS Rounded 1c", "rounded with Cyrillic"),
    ("text", "Commissioner", "versatile variable sans"),
    ("text", "Wix Madefor Text", "neutral text sans"),
    ("text", "Source Sans 3", "Adobe's text sans"),
    ("text", "Noto Sans", "every script covered"),
    ("text", "Libre Franklin", "American gothic"),
    ("text", "Alegreya Sans", "humanist with character"),
    ("text", "Istok Web", "web Cyrillic sans"),
    ("text", "Cuprum", "narrow humanist"),
    ("text", "Scada", "neutral Cyrillic sans"),
    ("text", "Arsenal", "quiet grotesque"),
    ("text", "Didact Gothic", "schoolbook sans"),
    ("text", "Carlito", "Calibri metrics clone"),
    ("text", "Tinos", "Arial metrics clone"),
    ("script", "Caveat", "neat handwriting; the most legible script for notes and arrows"),
    ("script", "Bad Script", "thin casual Cyrillic handwriting"),
    ("script", "Neucha", "sketchy notebook handwriting"),
    ("script", "Marck Script", "flowing Cyrillic script"),
    ("script", "Pacifico", "brush script; food, beach, leisure"),
    ("script", "Amatic SC", "tall thin handwritten caps"),
    ("script", "Great Vibes", "elegant calligraphy"),
    ("script", "Playpen Sans", "children's handwriting"),
    ("script", "Pangolin", "casual rounded handwriting"),
    ("script", "Klee One", "pencil-like handwriting"),
    ("mono", "JetBrains Mono", "code and specs"),
    ("mono", "Roboto Mono", "specs, article numbers"),
    ("mono", "PT Mono", "Cyrillic mono"),
    ("mono", "IBM Plex Mono", "technical labels"),
]

# Families people reach for that have NO Cyrillic subset on Google Fonts, with the nearest
# Cyrillic-capable replacements (verified against Google's family metadata).
NO_CYRILLIC = {
    "Bebas Neue": ["Oswald", "Alumni Sans", "Sofia Sans Extra Condensed"],
    "Anton": ["Oswald", "Days One", "Dela Gothic One"],
    "Barlow": ["Inter", "Manrope", "Onest"],
    "Barlow Condensed": ["Oswald", "Roboto Condensed", "Fira Sans Condensed"],
    "League Spartan": ["Montserrat", "Days One"],
    "Poppins": ["Montserrat", "Manrope", "Jost"],
    "Figtree": ["Inter", "Onest", "Manrope"],
    "Outfit": ["Montserrat", "Jost"],
    "Sora": ["Exo 2", "Inter"],
    "Urbanist": ["Inter", "Manrope"],
    "Epilogue": ["Inter", "Manrope"],
    "Fredoka": ["Nunito", "Comfortaa", "M PLUS Rounded 1c"],
    "Quicksand": ["Nunito", "Comfortaa"],
    "Kanit": ["Rubik", "Manrope"],
    "Gabarito": ["Rubik", "Nunito"],
    "Bungee": ["Rubik Mono One", "Russo One"],
    "Exo": ["Exo 2"],
}


def load_metadata(refresh: bool = False) -> dict | None:
    """Google's family metadata, cached. Returns {family: record} or None when unreachable."""
    path = os.path.join(cache_dir("fonts"), "metadata.json")
    fresh = os.path.exists(path) and time.time() - os.path.getmtime(path) < MAX_AGE
    data = None
    if fresh and not refresh:
        data = read_json(path)
    if data is None:
        try:
            data = http_json(METADATA_URL, timeout=90, what="Google Fonts metadata")
            write_json(path, data)
        except Fail:
            data = read_json(path)
    if not data or "familyMetadataList" not in data:
        return None
    return {rec["family"]: rec for rec in data["familyMetadataList"]}


def wght_range(rec: dict) -> tuple[int, int] | None:
    """Usable weight range of the wght axis, clamped to the 100–900 CSS knows; None for static fonts."""
    wght = next((a for a in rec.get("axes", []) if a["tag"] == "wght"), None)
    if not wght:
        return None
    return max(100, int(wght["min"])), min(900, int(wght["max"]))


def weights_of(rec: dict) -> str:
    """Weights as Google accepts them: a range for variable fonts, the list for static ones."""
    rng = wght_range(rec)
    listed = sorted({int(k.rstrip("i")) for k in rec.get("fonts", {}) if k.rstrip("i").isdigit()})
    if rng:
        return f"{rng[0]}–{rng[1]}"
    return ",".join(str(w) for w in listed)


def valid_weight(rec: dict, weight: int) -> bool:
    rng = wght_range(rec)
    if rng:
        return rng[0] <= weight <= rng[1]
    return str(weight) in rec.get("fonts", {}) or f"{weight}i" in rec.get("fonts", {})


def live_subsets(family: str) -> list[str]:
    """Subsets Google's CSS API really serves for this family today."""
    url = CSS_URL.format(urllib.parse.quote_plus(family))
    css, _ = http_get(url, headers={"User-Agent": UA}, what=f"Google Fonts CSS for {family}")
    return re.findall(r"/\*\s*([a-z-]+)\s*\*/", css.decode("utf-8"))


def cmd_catalog(args, by_name: dict | None) -> None:
    if by_name is None:
        print("Google metadata unreachable; showing the curated list without weight details.\n")
        for role, family, note in CURATED:
            print(f"{role:9} {family:24} {note}")
        return
    if args.all:
        groups: dict[str, list[str]] = {}
        for rec in by_name.values():
            if "cyrillic" in rec.get("subsets", []):
                groups.setdefault(rec["category"], []).append(rec["family"])
        total = sum(len(v) for v in groups.values())
        print(f"{total} Google families with a Cyrillic subset ({time.strftime('%Y-%m-%d')})\n")
        for cat, fams in sorted(groups.items(), key=lambda kv: -len(kv[1])):
            print(f"[{cat}] {len(fams)}\n  " + ", ".join(sorted(fams)) + "\n")
        return
    print(f"{'role':9} {'family':24} {'weights':9} {'ext':3} note")
    print("-" * 100)
    for role, family, note in CURATED:
        rec = by_name.get(family)
        if rec is None:
            print(f"{role:9} {family:24} (not in Google metadata — verify with `fonts.py check`)")
            continue
        ext = "yes" if "cyrillic-ext" in rec.get("subsets", []) else "no"
        print(f"{role:9} {family:24} {weights_of(rec):9} {ext:3} {note}")
    print("\nweights 'a–b' = variable font, any weight in range works; a list = static weights only.")
    print("`ext yes` covers Kazakh and other extended Cyrillic letters.")
    print("Next: python fonts.py link \"<Family>:<weight>,<weight>\" ...")


def cmd_search(args, by_name: dict | None) -> None:
    if by_name is None:
        die("Google Fonts metadata unreachable; try again when online")
    for word in args.words:
        hits = [f for f, rec in by_name.items() if word.lower() in f.lower() and "cyrillic" in rec.get("subsets", [])]
        print(f"[{word}] {len(hits)}: " + (", ".join(sorted(hits)) or "nothing"))


def cmd_check(args, by_name: dict | None) -> None:
    for family in args.families:
        rec = (by_name or {}).get(family)
        print(f"== {family}")
        if rec is None and by_name is not None:
            print("   not a Google Fonts family (check the spelling on fonts.google.com)")
        if rec is not None:
            subs = rec.get("subsets", [])
            print(f"   category : {rec['category']}")
            print(f"   cyrillic : {'yes' if 'cyrillic' in subs else 'NO'}   cyrillic-ext: {'yes' if 'cyrillic-ext' in subs else 'no'}")
            print(f"   weights  : {weights_of(rec)}")
            axes = ", ".join(f"{a['tag']} {int(a['min'])}..{int(a['max'])}" if a['tag'] in ("wght", "wdth", "opsz", "slnt") else a['tag'] for a in rec.get("axes", []))
            print(f"   axes     : {axes or 'none (static font)'}")
            if "cyrillic" not in subs:
                alt = NO_CYRILLIC.get(family) or ["Montserrat", "Inter", "Oswald"]
                print(f"   -> NO Cyrillic: Russian text would fall back to Arial. Use instead: {', '.join(alt)}")
        try:
            subs = live_subsets(family)
            print(f"   live CSS : {len(subs)} subsets: {', '.join(subs)}")
        except Fail as e:
            print(f"   live CSS : {e}")
        print()


def cmd_link(args, by_name: dict | None) -> None:
    families = []
    for spec in args.specs:
        if ":" not in spec:
            die(f"no weights in '{spec}'", hint=f"write \"{spec}:900,700\" or a variable range \"{spec}:400..900\" — Google serves only 400 when weights are omitted")
        family, _, raw = spec.partition(":")
        family, raw = family.strip(), raw.strip()
        tokens = [p.strip() for p in raw.split(",") if p.strip()]
        if not tokens:
            die(f"bad weights '{raw}' in '{spec}'", hint="digits or a range like 400..900, e.g. \"Golos Text:400..900\"")
        is_range = len(tokens) == 1 and ".." in tokens[0]
        lo = hi = 0
        if is_range:
            lo_s, _, hi_s = tokens[0].partition("..")
            if not (lo_s.isdigit() and hi_s.isdigit()) or int(lo_s) > int(hi_s):
                die(f"bad weight range '{tokens[0]}' in '{spec}'", hint="write lo..hi, e.g. 400..900")
            lo, hi = int(lo_s), int(hi_s)
            ws = [f"{lo}..{hi}"]
        else:
            if not all(t.isdigit() for t in tokens):
                die(f"bad weights '{raw}' in '{spec}'", hint="digits only, comma separated, e.g. \"Montserrat:900,700\"")
            nums = sorted({int(t) for t in tokens})
            ws = [str(w) for w in nums]
        rec = (by_name or {}).get(family)
        if by_name is not None:
            if rec is None:
                die(f"'{family}' is not a Google Fonts family", hint="check the name: python fonts.py check \"<Family>\"")
            if "cyrillic" not in rec.get("subsets", []):
                alt = ", ".join(NO_CYRILLIC.get(family) or ["Montserrat", "Inter"])
                die(f"'{family}' has no Cyrillic subset", hint=f"Russian text would fall back to Arial; use {alt}")
            if is_range:
                rng = wght_range(rec)
                if not rng:
                    die(f"'{family}' is not a variable font", hint=f"list weights instead, e.g. \"{family}:{hi},{lo}\" (available: {weights_of(rec)})")
                if lo < rng[0] or hi > rng[1]:
                    die(f"'{family}' has no weight range {lo}..{hi}", hint=f"available: {weights_of(rec)}")
            else:
                bad = [w for w in nums if not valid_weight(rec, w)]
                if bad:
                    die(f"'{family}' has no weight(s) {bad}", hint=f"available: {weights_of(rec)}")
        families.append((family.replace(" ", "+"), ws))
    query = "&".join(f"family={f}:wght@{'%3B'.join(ws)}" for f, ws in families)
    href = f"https://fonts.googleapis.com/css2?{query}&display=swap"
    print(f'<link data-embed href="{href}">')
    print("css:   " + "; ".join(f"{f.replace('+', ' ')}: {', '.join(('variable weight ' + w if '..' in w else 'font-weight ' + w) for w in ws)}" for f, ws in families))


def main() -> None:
    reconfigure_stdio()
    ap = argparse.ArgumentParser(description="Google Fonts helper (Cyrillic first).")
    ap.add_argument("--all", action="store_true", help="list every Cyrillic-capable Google family")
    ap.add_argument("--refresh", action="store_true", help="reload the cached Google metadata")
    sub = ap.add_subparsers(dest="cmd")
    s = sub.add_parser("search", help="family names containing a word")
    s.add_argument("words", nargs="+")
    c = sub.add_parser("check", help="verify families: Cyrillic, weights, live subsets")
    c.add_argument("families", nargs="+")
    lk = sub.add_parser("link", help="build the <link data-embed> tag")
    lk.add_argument("specs", nargs="+", help='Family:weight,weight  e.g. "Montserrat:900,700"')
    args = ap.parse_args()
    try:
        by_name = load_metadata(args.refresh)
        {"search": cmd_search, "check": cmd_check, "link": cmd_link}.get(args.cmd, cmd_catalog)(args, by_name)
    except Fail as e:
        fail_from(e, "check the network; system-font fallbacks: Arial, Tahoma, Verdana, Segoe UI, Bahnschrift")


if __name__ == "__main__":
    main()
