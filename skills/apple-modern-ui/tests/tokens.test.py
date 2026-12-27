"""Token consistency checks. Run: python -I -B <skill-dir>/tests/tokens.test.py"""
import re
from pathlib import Path
from runpy import run_path
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOKENS = (ROOT / "references" / "tokens.md").read_text(encoding="utf-8")
COLOR = (ROOT / "references" / "color.md").read_text(encoding="utf-8")
contrast = run_path(str(ROOT / "scripts" / "contrast.py"))["contrast"]

HEX_TOKENS = [
    "bg", "bg-2", "surface", "surface-2", "ink", "ink-2", "ink-3",
    "accent", "accent-hover", "accent-pressed", "accent-text", "on-accent",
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
        missing = set(HEX_TOKENS) - {"on-accent"} - set(shared)
        self.assertFalse(missing, f"Missing CSS or color table tokens: {sorted(missing)}")
        mismatches = {name: (css[name], table[name]) for name in shared if css[name] != table[name]}
        self.assertEqual({}, mismatches, f"tokens.md and color.md disagree: {mismatches}")

    def test_tailwind_theme_matches_css_tokens(self):
        css = css_tokens()
        tw = tailwind_tokens()
        shared = sorted(set(css) & set(tw))
        self.assertCountEqual(HEX_TOKENS, shared, "Missing shared CSS or Tailwind tokens")
        mismatches = {name: (css[name], tw[name]) for name in shared if css[name] != tw[name]}
        self.assertEqual({}, mismatches, f"CSS and Tailwind blocks disagree: {mismatches}")

    def test_ink_3_is_distinct_from_ink_2(self):
        css = css_tokens()
        self.assertIn("ink-3", css)
        self.assertIn("ink-2", css)
        self.assertNotEqual(css["ink-2"], css["ink-3"])
        self.assertEqual(("#86868b", "#86868b"), css["ink-3"])

    def test_known_contrast_claims(self):
        css = css_tokens()
        surfaces = ("bg", "bg-2", "surface", "surface-2")
        pairs = (
            ("ink", surfaces, 4.5),
            ("ink-2", surfaces, 4.5),
            ("ink-3", surfaces, 3.0),  # Large text only.
            ("accent-text", surfaces, 4.5),
            ("on-accent", ("accent", "accent-hover", "accent-pressed"), 4.5),
            ("focus", surfaces, 3.0),
            ("danger", surfaces, 4.5),
            ("success", ("bg",), 4.5),
            ("warning", ("bg",), 4.5),
        )
        for index, theme in enumerate(("light", "dark")):
            for foreground, backgrounds, minimum in pairs:
                for background in backgrounds:
                    with self.subTest(theme=theme, foreground=foreground, background=background):
                        ratio = contrast(css[foreground][index], css[background][index])
                        self.assertGreaterEqual(ratio, minimum)


if __name__ == "__main__":
    unittest.main()
