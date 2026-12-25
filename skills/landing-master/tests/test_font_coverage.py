"""Offline maintenance tests. Run: python -I <skill-dir>/tests/test_font_coverage.py"""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "font_coverage.py"
spec = importlib.util.spec_from_file_location("font_coverage", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

SAMPLE_CSS = """/* cyrillic-ext */
@font-face { font-family: 'Playfair Display'; font-style: normal; font-weight: 400 900; src: url(x) format('woff2'); unicode-range: U+0460-052F; }
/* cyrillic */
@font-face { font-family: 'Playfair Display'; src: url(y) format('woff2'); unicode-range: U+0301; }
/* latin */
@font-face { font-family: 'Playfair Display'; src: url(z) format('woff2'); }
/* latin */
@font-face { font-family: 'Playfair Display'; src: url(w) format('woff2'); }
"""


class FontCoverageTests(unittest.TestCase):
    def test_parse_subsets_sorted_and_unique(self):
        self.assertEqual(module.parse_subsets(SAMPLE_CSS), ["cyrillic", "cyrillic-ext", "latin"])

    def test_parse_subsets_empty(self):
        self.assertEqual(module.parse_subsets(""), [])
        self.assertEqual(module.parse_subsets("/* no subset comment */ body{}"), [])

    def test_parse_axes(self):
        raw = ")]}'\n" + json.dumps({"familyMetadataList": [
            {"family": "Playfair Display", "axes": [{"tag": "wght", "min": 400.0, "max": 900.0}]},
            {"family": "PT Serif", "axes": []},
        ]})
        axes = module.parse_axes(raw)
        self.assertEqual(axes["Playfair Display"], [{"tag": "wght", "min": 400.0, "max": 900.0}])
        self.assertEqual(axes["PT Serif"], [])

    def test_parse_axes_garbage(self):
        for bad in ("", "<html>error</html>", "{not json}"):
            with self.assertRaises((ValueError, json.JSONDecodeError)):
                module.parse_axes(bad)

    def test_format_axes(self):
        self.assertEqual(module.format_axes(None), "-")
        self.assertEqual(module.format_axes([]), "-")
        self.assertEqual(
            module.format_axes([{"tag": "wght", "min": 200, "max": 900}, {"tag": "wdth", "min": 75, "max": 100}]),
            "wght 200..900, wdth 75..100",
        )

    def test_report_row(self):
        line, gap = module.report_row(
            "Playfair", ["cyrillic", "latin"], [{"tag": "wght", "min": 400, "max": 900}], ["latin", "cyrillic"]
        )
        self.assertFalse(gap)
        self.assertEqual(line, "Playfair | cyrillic latin | wght 400..900 | yes")

        line, gap = module.report_row("Anton", ["latin"], [], ["latin", "cyrillic"])
        self.assertTrue(gap)
        self.assertEqual(line, "Anton | latin | - | no | MISSING cyrillic")

        line, gap = module.report_row("New Face", [], None, [])
        self.assertFalse(gap)
        self.assertEqual(line, "New Face | - | n/a | ?")

    def test_cli_usage_error(self):
        result = subprocess.run([sys.executable, "-I", str(SCRIPT)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
