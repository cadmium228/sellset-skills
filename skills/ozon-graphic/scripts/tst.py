#!/usr/bin/env python3
"""Fetch the latest cadmium228/tilt-shift-text (text effects for HTML headings) and print its README.

    python tst.py                      -> updates the cache, prints the current README
    python tst.py --dest cards/<slug>  -> also copies every .css / .js and LICENSE next to the card
    python tst.py --cached             -> offline: use the cached copy, no network

The repository is alive: the author ships changes and new effects (tilt shift, sand dissolve, ...), so the
skill never vendors a frozen copy. Run this first, read the README it prints (file names, attributes and the
JS API change between updates), then wire the files into the card source with <link data-embed> and
<script data-embed> — build.py inlines both. The file list comes from the GitHub contents API, so a new
effect added to the repo is downloaded automatically.
"""
from __future__ import annotations

import argparse
import io
import json
import os
import re
import shutil
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import Fail, cache_dir, fail_from, http_get, http_json, reconfigure_stdio, safe_replace  # noqa: E402

REPO = "cadmium228/tilt-shift-text"
BRANCHES = ("main", "master")
FALLBACK_FILES = ("README.md", "LICENSE", "index.html", "tilt-shift-text.css", "tilt-shift-text.js", "sand-text.css", "sand-text.js")
KEEP = ("README.md", "LICENSE", "index.html")


def raw_url(branch: str, name: str) -> str:
    return f"https://raw.githubusercontent.com/{REPO}/{branch}/{name}"


def list_files(branch: str) -> list[str]:
    """Root-level files of the repo worth fetching: README, LICENSE and every .css / .js effect."""
    data = http_json(f"https://api.github.com/repos/{REPO}/contents/?ref={branch}", timeout=15, retries=0, what="repo listing")
    names = []
    for item in data if isinstance(data, list) else []:
        n = item.get("name", "")
        if item.get("type") == "file" and (n in KEEP or n.endswith(".css") or n.endswith(".js")):
            names.append(n)
    return names or list(FALLBACK_FILES)


def fetch_commit(branch: str) -> dict:
    try:
        data = http_json(f"https://api.github.com/repos/{REPO}/commits/{branch}", timeout=10, retries=0, what="commit info")
        c = data.get("commit", {})
        return {"sha": (data.get("sha") or "")[:10], "date": (c.get("committer") or {}).get("date", ""), "msg": (c.get("message") or "").splitlines()[0][:90]}
    except Fail:
        return {}


def refresh(dest_dir: str) -> dict:
    """Download every effect file of the default branch into the cache. Returns metadata."""
    last: Fail | None = None
    for branch in BRANCHES:
        try:
            try:
                names = list_files(branch)
            except Fail:
                names = list(FALLBACK_FILES)
            if "README.md" not in names:
                names.append("README.md")
            blobs = {}
            for name in names:
                blobs[name] = http_get(raw_url(branch, name), timeout=20, what=name)[0]
            for name, data in blobs.items():
                tmp = os.path.join(dest_dir, name + ".part")
                with open(tmp, "wb") as fh:
                    fh.write(data)
                safe_replace(tmp, os.path.join(dest_dir, name))
            for old in os.listdir(dest_dir):  # a renamed or removed effect must not linger in the cache
                if old != "meta.json" and old not in blobs and os.path.isfile(os.path.join(dest_dir, old)):
                    os.remove(os.path.join(dest_dir, old))
            meta = {"repo": REPO, "branch": branch, "files": names, **fetch_commit(branch)}
            with open(os.path.join(dest_dir, "meta.json"), "w", encoding="utf-8") as fh:
                json.dump(meta, fh, ensure_ascii=False, indent=1)
            return meta
        except Fail as e:
            last = e
    raise last or Fail(f"could not fetch {REPO}")


def print_presets(cache: str) -> None:
    """Presets live in the demo page (index.html), not in the README: pull them out for the agent."""
    page = os.path.join(cache, "index.html")
    if not os.path.isfile(page):
        return
    html = io.open(page, encoding="utf-8", errors="replace").read()
    hits = re.findall(r"\{\s*id:\s*'([^']+)',\s*label:\s*'([^']+)',\s*params:\s*\{([^}]*)\}\s*\}", html)
    if not hits:
        return
    print("-" * 72)
    print("presets (from the demo page index.html; it is the source of truth):")
    for pid, label, params in hits:
        print(f"  {label} ({pid}): {params.strip()}")


def main() -> None:
    reconfigure_stdio()
    ap = argparse.ArgumentParser(description="Fetch cadmium228/tilt-shift-text and print its README.")
    ap.add_argument("--dest", help="copy every .css / .js and LICENSE into this folder (the card folder)")
    ap.add_argument("--cached", action="store_true", help="offline: do not hit the network, use the cached copy")
    args = ap.parse_args()
    cache = cache_dir("tilt-shift-text")
    try:
        meta_path = os.path.join(cache, "meta.json")
        have = os.path.isfile(os.path.join(cache, "README.md"))
        if args.cached:
            if not have:
                raise Fail("no cached copy of tilt-shift-text", hint="run python tst.py once with network access")
            meta = json.load(io.open(meta_path, encoding="utf-8")) if os.path.isfile(meta_path) else {}
        else:
            try:
                meta = refresh(cache)
            except Fail as e:
                if not have:
                    raise
                print(f"note: could not reach GitHub ({e}); using the cached copy")
                meta = json.load(io.open(meta_path, encoding="utf-8")) if os.path.isfile(meta_path) else {}
        readme = io.open(os.path.join(cache, "README.md"), encoding="utf-8", errors="replace").read()
        effects = sorted(n for n in os.listdir(cache) if n.endswith((".css", ".js")))
        stamp = " · ".join(x for x in (meta.get("branch"), meta.get("sha"), (meta.get("date") or "")[:10], meta.get("msg")) if x)
        print(f"repo   : https://github.com/{REPO}" + (f"  ({stamp})" if stamp else ""))
        print(f"effects: {', '.join(effects) or 'none'}")
        print(f"files  : {cache}")
        if args.dest:
            os.makedirs(args.dest, exist_ok=True)
            copied = []
            for name in effects + (["LICENSE"] if os.path.isfile(os.path.join(cache, "LICENSE")) else []):
                shutil.copyfile(os.path.join(cache, name), os.path.join(args.dest, name))
                copied.append(name)
            print(f"copied : {', '.join(copied)} -> {os.path.abspath(args.dest)}")
            print('wire   : <link data-embed href="<file>.css"> in <head>, <script data-embed src="<file>.js"></script> before </body>, then the data-* attribute from the README on the heading')
        print("=" * 72)
        print(readme)
        print_presets(cache)
    except Fail as e:
        fail_from(e, "check the network, or run with --cached if the repo was fetched before")


if __name__ == "__main__":
    main()
