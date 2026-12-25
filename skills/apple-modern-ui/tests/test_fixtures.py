"""Fixture checks: the known-good page stays gate-clean and the negative page is caught."""
from pathlib import Path
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
GATE = ROOT / "scripts" / "gate.sh"
LANDING = ROOT / "tests" / "fixtures" / "landing"
NEGATIVE = ROOT / "tests" / "fixtures" / "negative"
BASH = shutil.which("bash")
NODE = shutil.which("node")


@unittest.skipUnless(BASH and shutil.which("rg"), "bash and ripgrep are required")
class FixtureGateTests(unittest.TestCase):
    def run_gate(self, target):
        return subprocess.run(
            [BASH, str(GATE), str(target)],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )

    def test_landing_fixture_is_clean(self):
        result = self.run_gate(LANDING)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("no pattern findings", result.stdout)

    def test_negative_fixture_is_caught(self):
        result = self.run_gate(NEGATIVE)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("REVIEW", result.stdout)


@unittest.skipUnless(NODE, "node is required for the script syntax check")
class FixtureScriptTests(unittest.TestCase):
    def test_app_js_is_valid(self):
        result = subprocess.run(
            [NODE, "--check", str(LANDING / "app.js")],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
