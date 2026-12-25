"""Token consistency checks. Run: python -I -B <skill-dir>/tests/test_tokens.py"""
import re
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOKENS = (ROOT / "references" / "tokens.md").read_text(encoding="utf-8")
COLOR = (ROOT / "references" / "color.md").read_text(encoding="utf-8")

HEX_TOKENS = [
    "bg", "bg-2", "surface", "surface-2", "ink", "ink-2", "ink-3",
    "accent", "accent-hover", "accent-pressed", "accent-text",
    "focus", "danger", "success", "warning",
]


def light_dark(value):
    value = value.strip()
    match = re.fullmatch(r"light-dark\(\s*(#[0-9a-fA-F]{3,8})\s*,\s*(#[0-9a-fA-F]{3,8})\s*\)", value)
    if match:
        return (match.group(1).lower(), match.group(2).lower())
    if re.fullmatch(r"#[0-9a-fA-F]{3,8}", value):
        return (value.lower(), value.lower())
    raise ValueError(f"Not a comparable color token: {value}")


def css_tokens():
    found = {}
    for name in HEX_TOKENS:
        match = re.search(rf"--{re.escape(name)}:\s*(light-dark\([^;]+\)|#[0-9a-fA-F]{{3,8}});", TOKENS)
        if match:
            found[name] = light_dark(match.group(1))
    return found


def tailwind_tokens():
    found = {}
    for name in HEX_TOKENS:
        match = re.search(rf"--color-{re.escape(name)}:\s*(light-dark\([^;]+\)|#[0-9a-fA-F]{{3,8}});", TOKENS)
        if match:
            found[name] = light_dark(match.group(1))
    return found


def color_table():
    found = {}
    for name, light, dark in re.findall(
        r"^\|\s*`--([\w-]+)`\s*\|\s*`(#[0-9a-fA-F]{3,8})`\s*\|\s*`(#[0-9a-fA-F]{3,8})`\s*\|",
        COLOR,
        flags=re.MULTILINE,
    ):
        if name in HEX_TOKENS:
            found[name] = (light.lower(), dark.lower())
    return found


class TokenTests(unittest.TestCase):
    def test_css_and_color_table_agree(self):
        css = css_tokens()
        table = color_table()
        shared = sorted(set(css) & set(table))
        self.assertGreaterEqual(len(shared), 10, f"Too few shared tokens: {shared}")
        mismatches = {name: (css[name], table[name]) for name in shared if css[name] != table[name]}
        self.assertEqual({}, mismatches, f"tokens.md and color.md disagree: {mismatches}")

    def test_tailwind_theme_matches_css_tokens(self):
        css = css_tokens()
        tw = tailwind_tokens()
        shared = sorted(set(css) & set(tw))
        self.assertGreaterEqual(len(shared), 8, f"Too few shared Tailwind tokens: {shared}")
        mismatches = {name: (css[name], tw[name]) for name in shared if css[name] != tw[name]}
        self.assertEqual({}, mismatches, f"CSS and Tailwind blocks disagree: {mismatches}")

    def test_ink_3_is_distinct_from_ink_2(self):
        css = css_tokens()
        self.assertIn("ink-3", css)
        self.assertIn("ink-2", css)
        self.assertNotEqual(css["ink-2"], css["ink-3"])
        self.assertEqual(("#86868b", "#86868b"), css["ink-3"])

    def test_known_contrast_claims(self):
        # The pairs quoted in color.md must still pass; values live in this test so a token edit fails loudly.
        def channel(value):
            value = value.lstrip("#")
            if len(value) == 3:
                value = "".join(ch * 2 for ch in value)
            return [int(value[i:i + 2], 16) / 255 for i in (0, 2, 4)]

        def luminance(value):
            def linear(c):
                return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
            r, g, b = [linear(c) for c in channel(value)]
            return 0.2126 * r + 0.7152 * g + 0.0722 * b

        def ratio(a, b):
            la, lb = luminance(a), luminance(b)
            high, low = max(la, lb), min(la, lb)
            return (high + 0.05) / (low + 0.05)

        css = css_tokens()
        self.assertGreaterEqual(ratio(css["ink-2"][0], css["bg"][0]), 4.5)
        self.assertGreaterEqual(ratio("#ffffff", css["accent"][0]), 4.5)
        self.assertGreaterEqual(ratio(css["accent-text"][0], css["bg"][0]), 4.5)


if __name__ == "__main__":
    unittest.main()
