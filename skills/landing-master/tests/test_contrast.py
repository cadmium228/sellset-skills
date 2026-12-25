"""Offline maintenance tests. Run: python -I <skill-dir>/tests/test_contrast.py"""
import importlib.util
from pathlib import Path
import subprocess
import sys
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "contrast.py"
spec = importlib.util.spec_from_file_location("contrast", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class ContrastTests(unittest.TestCase):
    def test_black_white(self):
        self.assertAlmostEqual(module.contrast("#000", "#fff"), 21)
        self.assertAlmostEqual(module.contrast("#fff", "#000"), 21)

    def test_identical(self):
        self.assertAlmostEqual(module.contrast("#123456", "#123456"), 1)

    def test_alpha(self):
        self.assertAlmostEqual(module.contrast("#0000", "#fff"), 1)
        self.assertAlmostEqual(module.contrast("#000000ff", "#ffffff"), 21)
        self.assertAlmostEqual(module.contrast("#00000080", "#fff"), module.contrast("#7f7f7f", "#fff"))

    def test_invalid_input(self):
        for bad in ("red", "#12", "#fffff", "#1234567", "#xyz", "#123456789"):
            with self.assertRaises(ValueError):
                module.contrast(bad, "#fff")
        with self.assertRaises(ValueError):
            module.contrast("#fff", "#0008")

    def test_known_pairs(self):
        self.assertGreater(module.contrast("#6e6e73", "#f5f5f7"), 4.5)
        self.assertLess(module.contrast("#86868b", "#fff"), 4.5)

    def test_cli_exit_codes(self):
        cases = [(["#000", "#fff"], 0), (["#fff", "#fff"], 1),
                 (["#fff", "#fff", "--min", "1"], 0), (["red", "#fff"], 2),
                 (["#000", "#fff", "--min", "nan"], 2),
                 (["#000", "#fff", "--min", "22"], 2)]
        for args, expected in cases:
            result = subprocess.run([sys.executable, "-I", str(SCRIPT), *args], capture_output=True, text=True)
            self.assertEqual(result.returncode, expected, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
