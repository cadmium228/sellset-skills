#!/usr/bin/env python3
"""Anti-template scan for landing source (markup/components).

Usage: template_gate.py <source-dir>
Exit: 0 clean, 1 review findings, 2 setup/error.

This is a pattern review, not a rendering/accessibility certificate.
"""
from __future__ import annotations

import os
import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

EXTS = {
    ".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte", ".astro", ".mdx",
    ".js", ".ts", ".mjs", ".cjs",
}
SKIP_DIRS = {
    "node_modules", "dist", "build", ".next", ".astro", ".nuxt", ".svelte-kit",
    ".git", "coverage", "vendor", "out", "tests", "test", "__tests__", "e2e",
    "playwright-report", "test-results", "scripts",
}
SKIP_FILE = re.compile(r"(\.test\.|\.spec\.|\.stories\.|\.config\.|credentials?\.|licen[cs]e)", re.I)


def rules() -> list[tuple[str, re.Pattern[str]]]:
    return [
        (
            "Demo pill / chip / badge (use plain fine print instead)",
            re.compile(
                r"""(?:class|className)\s*=\s*["'][^"']*\b(?:demo-badge|demo-pill|demo-chip|demo-tag|demo-label)\b"""
                r"""|>\s*(?:DEMO|Demo|Demo data)\s*<""",
            ),
        ),
        (
            "Bracketed / tracked micro-label eyebrow (heading should carry the section)",
            re.compile(
                r"""(?:>\s*|["'`]\s*|:\s*["'`]\s*)\[\s*[A-Z][A-Za-z\s\-–—·]{2,}\]\s*(?:<|["'`])"""
            ),
        ),
        (
            "Initials avatar (use a licensed portrait photo or no avatar)",
            re.compile(
                r"""(?:class|className)\s*=\s*["'][^"']*\bavatar\b[^"']*["'][^>]*>\s*[A-Z]{1,2}\s*<"""
            ),
        ),
        (
            "Initials avatar data (derive faces/photos or omit the avatar, not initials)",
            re.compile(r"""\binitials\s*[:=]\s*["'`][A-Z]{1,2}["'`]""", re.I),
        ),
        (
            "Stock/font credits in visible markup (move to assets/credits.md)",
            re.compile(r"""Pexels|Unsplash|Pixabay|SIL\s+OFL|Onest\s+font""", re.I),
        ),
        (
            "Cliché landing copy (review context; replace with a concrete fact)",
            re.compile(
                r"""individual\s+approach|team\s+of\s+professionals|wide\s+range\s+of\s+services|fast\s+and\s+high-quality"""
                r"""|in\s+today's\s+world|market\s+leader|best\s+prices|high\s+quality|affordable\s+prices"""
                r"""|modern\s+equipment|from\s+idea\s+to\s+result|full\s+cycle"""
                r"""|unlock\s+(?:the\s+)?(?:full\s+)?potential|unleash|elevate\s+your|empower\s+your|transform\s+your\s+business"""
                r"""|take\s+it\s+to\s+the\s+next\s+level|next[-\s]level|seamless(?:ly)?|cutting[-\s]edge|next[-\s]gen"""
                r"""|revolutionary|game[-\s]chang|supercharg|world[-\s]class|industry[-\s]leading|trusted\s+by\s+thousands"""
                r"""|the\s+future\s+of\s+\w+|we\s+deliver\s+excellence|we\s+make\s+your\s+business\s+better""",
                re.I,
            ),
        ),
        (
            "Default LLM typefaces (choose a display face for DESIGN.md §3; Onest stays body/UI)",
            re.compile(
                r"""(?:font-family\s*:\s*["']?|family=["']|font-\[["'])(?:Inter|Roboto|Space Grotesk|Instrument Serif|Geist|Poppins|Montserrat|Open Sans|Lato)\b"""
                r"""|\bfont-(?:inter|roboto|poppins|montserrat)\b""",
            ),
        ),
        (
            "Default Tailwind indigo / violet / blue palette (use subject-derived hex roles)",
            re.compile(
                r"""\b(?:bg|text|border|from|via|to|ring|fill|stroke)-(?:indigo|violet|purple|fuchsia)-(?:400|500|600|700)\b"""
                r"""|\b(?:bg|text|border)-(?:blue|sky|cyan)-(?:500|600|700)\b"""
                r"""|#(?:6366f1|4f46e5|4338ca|818cf8|8b5cf6|7c3aed|6d28d9|a855f7|9333ea|c084fc|3b82f6|2563eb|1d4ed8)\b""",
                re.I,
            ),
        ),
        (
            "Purple / cyan gradient utilities or serif-italic accent word (flat authored palette instead)",
            re.compile(
                r"""(?:bg-(?:gradient|linear)-to-[a-z]+|bg-linear-to-[a-z]+)[^"']*(?:purple|violet|indigo|fuchsia|cyan)"""
                r"""|\b(?:font-serif\s+italic|italic\s+font-serif|font-serif[^"']*\bitalic\b|italic[^"']*\bfont-serif\b)""",
                re.I,
            ),
        ),
        (
            "Colored left/top border stripe on cards (remove the decorative stripe)",
            re.compile(r"""\bborder-[ltb]r?-(?:4|8)\b|\bborder-(?:left|top)\s*:\s*(?:[3-9]|\d{2,})px""", re.I),
        ),
        (
            "Placeholder media / lorem ipsum (use real media or a marked gap)",
            re.compile(r"""placehold\.co|via\.placeholder\.com|picsum\.photos|dummyimage\.com|placekitten|loremflickr|lorem\s+ipsum""", re.I),
        ),
        (
            "Emoji in UI markup or copy (use a custom inline SVG or nothing)",
            re.compile(r"""[\U0001F000-\U0001FAFF]|✨|🚀|🔥|💡|✅|❌|⚡|🎯|📈|💎|🤖"""),
        ),
        (
            "Generic 'eyebrow' class on visible markup (the heading carries the section)",
            re.compile(r"""(?:class|className)\s*=\s*["'][^"']*\beyebrow\b""", re.I),
        ),
    ]


def collect(root: str) -> list[str]:
    files: list[str] = []
    for base, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(names):
            if os.path.splitext(name)[1].lower() not in EXTS:
                continue
            if SKIP_FILE.search(name):
                continue
            files.append(os.path.join(base, name))
    return files


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: template_gate.py <source-dir>", file=sys.stderr)
        return 2
    root = sys.argv[1]
    if not os.path.isdir(root):
        print(f"Directory not found: {root}", file=sys.stderr)
        return 2
    files = collect(root)
    if not files:
        print(f"No eligible markup/component files under {root}", file=sys.stderr)
        return 2

    checks = rules()
    findings = 0
    for name, rx in checks:
        hits: list[str] = []
        for path in files:
            try:
                text = open(path, encoding="utf-8", errors="ignore").read()
            except OSError as exc:
                print(f"ERROR reading {path}: {exc}", file=sys.stderr)
                return 2
            for lineno, line in enumerate(text.splitlines(), 1):
                if rx.search(line):
                    snippet = line.strip()
                    if len(snippet) > 180:
                        snippet = snippet[:180] + "…"
                    hits.append(f"{path}:{lineno}: {snippet}")
        if hits:
            findings += 1
            print(f"REVIEW {name}")
            print("\n".join(hits[:40]))
            if len(hits) > 40:
                print(f"… and {len(hits) - 40} more")
        else:
            print(f"CLEAR  {name}")

    print(f"Scanned {len(files)} files, {len(checks)} checks.")
    if findings:
        print(
            f"template_gate.py: {findings}/{len(checks)} checks have review findings. "
            "Inspect context."
        )
        return 1
    print("template_gate.py: no pattern findings. Visual and content review still required.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
