#!/usr/bin/env python3
"""Check that everything the skill needs is in place. Run this first when a build fails for no visible reason.

    python doctor.py            # dependencies, browser, cache
    python doctor.py --net      # also probe the asset sources (fonts, icons, emoji, backgrounds)
"""
from __future__ import annotations

import argparse
import os
import platform
import sys
import urllib.error
import urllib.request

sys.dont_write_bytecode = True  # keep the skill folder free of __pycache__
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import UA, WIKI_UA, cache_dir, reconfigure_stdio  # noqa: E402

ENDPOINTS = [
    ("Google Fonts (css2)", "https://fonts.googleapis.com/css2?family=Inter:wght@400&display=swap"),
    ("Google Fonts metadata", "https://fonts.google.com/metadata/fonts"),
    ("Iconify icons", "https://api.iconify.design/lucide/check.svg"),
    ("emojicdn emoji", "https://emojicdn.elk.sh/%F0%9F%94%A5?style=apple"),
    ("Openverse backgrounds", "https://api.openverse.org/v1/images/?q=test&page_size=1"),
    ("Wikimedia Commons", "https://commons.wikimedia.org/w/api.php?action=query&format=json&meta=siteinfo"),
    ("GitHub (cutout models)", "https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2netp.onnx"),
]


def module(name: str, hint: str) -> str:
    try:
        mod = __import__(name)
        return f"OK   {name} {getattr(mod, '__version__', '')}"
    except ImportError:
        return f"MISS {name}   -> {hint}"


def main() -> None:
    reconfigure_stdio()
    ap = argparse.ArgumentParser(description="Environment check for the ozon-graphic skill.")
    ap.add_argument("--net", action="store_true", help="also probe the asset sources")
    args = ap.parse_args()
    print(f"Python {platform.python_version()} ({platform.system()} {platform.release()})")
    results = [
        module("PIL", "pip install pillow"),
        module("numpy", "pip install numpy"),
        module("playwright", "pip install playwright && python -m playwright install chromium"),
        module("onnxruntime", "optional, for cutout.py: pip install onnxruntime"),
    ]
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch(args=["--force-color-profile=srgb"])
            results.append(f"OK   Chromium {browser.version}")
            browser.close()
    except Exception as e:  # noqa: BLE001 — any launch problem is one answer for the user
        results.append(f"MISS Chromium   -> python -m playwright install chromium  ({str(e).splitlines()[0][:80]})")
    for line in results:
        print(line)
    print(f"cache: {cache_dir()}")
    if args.net:
        print("\nnetwork:")
        for name, url in ENDPOINTS:
            try:
                # Wikimedia throttles anonymous browser-like clients: identify the skill there
                agent = WIKI_UA if "wikimedia" in url else UA
                req = urllib.request.Request(url, headers={"User-Agent": agent, "Range": "bytes=0-0"})
                with urllib.request.urlopen(req, timeout=25) as resp:
                    extra = ""
                    if "openverse" in url:
                        extra = f"  (anonymous searches left today: {resp.headers.get('x-ratelimit-available-anon_search', '?')})"
                    print(f"OK   {name}{extra}")
            except urllib.error.HTTPError as e:
                print(f"FAIL {name}: HTTP {e.code}")
            except (urllib.error.URLError, OSError, TimeoutError) as e:
                print(f"FAIL {name}: {e}")
    print("\nmissing pieces make build.py fail; everything else is optional.")


if __name__ == "__main__":
    main()
