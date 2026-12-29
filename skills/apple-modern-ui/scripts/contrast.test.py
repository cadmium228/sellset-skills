"""Offline maintenance tests. Run: python -I <skill-dir>/scripts/contrast.test.py"""
import importlib.util
from pathlib import Path
import subprocess
import sys
import unittest

SCRIPT = Path(__file__).with_name("contrast.py")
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

    def test_translucent_layers_use_the_resolved_surface(self):
        surface = "rgb(0 0 0 / 20%)"
        expected = module.contrast("#999", "#ccc")
        self.assertAlmostEqual(module.contrast("rgba(0, 0, 0, .25)", surface, "#fff"), expected)
        self.assertAlmostEqual(module.contrast("rgb(60% 60% 60%)", "#ccc"), expected)
        with self.assertRaises(ValueError):
            module.contrast("#fff", surface)
        with self.assertRaises(ValueError):
            module.contrast("#fff", surface, "#0008")
        for bad in ("rgb(10 30 / .2)", "rgb(0 0 0 / nan)", "rgba(0,0,0,120%)", "rgb(0,1,2%)"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                module.contrast(bad, "#fff")

    def test_known_pairs(self):
        self.assertGreater(module.contrast("#6e6e73", "#f5f5f7"), 4.5)
        self.assertLess(module.contrast("#86868b", "#fff"), 4.5)

    def test_cli_exit_codes(self):
        cases = [(["#000", "#fff"], 0), (["#fff", "#fff"], 1),
                 (["#fff", "#fff", "--min", "1"], 0), (["red", "#fff"], 2),
                 (["#123", "#123", "--min", "1.0000000000001"], 1),
                 (["#fff", "#0006", "--backdrop", "#1d1d1f"], 0),
                 (["#000", "#fff", "--min", "nan"], 2),
                 (["#000", "#fff", "--min", "22"], 2)]
        for args, expected in cases:
            result = subprocess.run([sys.executable, "-I", str(SCRIPT), *args], capture_output=True, text=True)
            self.assertEqual(result.returncode, expected, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
