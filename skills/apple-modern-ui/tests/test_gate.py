"""Offline gate maintenance tests; requires bash and ripgrep on PATH."""
from pathlib import Path
import os
import shutil
import subprocess
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "gate.sh"
BASH = shutil.which("bash")


@unittest.skipUnless(BASH and shutil.which("rg"), "bash and ripgrep are required")
class GateTests(unittest.TestCase):
    def run_gate(self, root, env=None):
        return subprocess.run([BASH, str(SCRIPT), str(root)], capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)

    def test_clean_and_excluded_dependencies(self):
        with tempfile.TemporaryDirectory(prefix="ui-gate-") as temp:
            root = Path(temp)
            (root / "ui.css").write_text("html, body { overflow-x: clip; } button { color: var(--ink); }", encoding="utf-8")
            (root / "index.html").write_text('<meta name="theme-color" content="#ffffff">', encoding="utf-8")
            (root / "tokens.css").write_text(":root { --ink: #123456; }", encoding="utf-8")
            (root / "node_modules").mkdir()
            (root / "node_modules/bad.css").write_text("button { outline: none; }", encoding="utf-8")
            result = self.run_gate(root)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_global_overflow_hidden_is_reviewed(self):
        with tempfile.TemporaryDirectory(prefix="ui-gate-") as temp:
            root = Path(temp)
            (root / "ui.css").write_text("html { overflow-x: hidden; }", encoding="utf-8")
            result = self.run_gate(root)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("overflow hidden", result.stdout)

    def test_full_viewport_height_is_reviewed(self):
        with tempfile.TemporaryDirectory(prefix="ui-gate-") as temp:
            root = Path(temp)
            (root / "ui.css").write_text(".hero { height: 100vh; }", encoding="utf-8")
            result = self.run_gate(root)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("Full-viewport height", result.stdout)

    def test_review_findings(self):
        with tempfile.TemporaryDirectory(prefix="ui-gate-") as temp:
            root = Path(temp)
            (root / "ui.css").write_text("button { outline: none; transition: all 1s; }", encoding="utf-8")
            result = self.run_gate(root)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("REVIEW", result.stdout)

    def test_empty_tree_is_not_a_pass(self):
        with tempfile.TemporaryDirectory(prefix="ui-gate-") as temp:
            result = self.run_gate(Path(temp))
            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)

    def test_missing_directory(self):
        with tempfile.TemporaryDirectory(prefix="ui-gate-") as temp:
            result = self.run_gate(Path(temp) / "missing")
            self.assertEqual(result.returncode, 2)

    def test_search_errors_are_not_clean(self):
        with tempfile.TemporaryDirectory(prefix="ui-gate-") as temp:
            root = Path(temp)
            (root / "ui.css").write_text("button {}", encoding="utf-8")
            tools = root / "tools"
            tools.mkdir()
            stub = tools / "rg"
            stub.write_text('#!/usr/bin/env bash\nif [ "$1" = "--files" ]; then printf "ui.css\\n"; exit 0; fi\nprintf "simulated search error\\n" >&2\nexit 2\n', encoding="utf-8", newline="\n")
            stub.chmod(0o755)
            env = dict(os.environ, PATH=str(tools) + os.pathsep + os.environ["PATH"])
            result = self.run_gate(root, env)
            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
            self.assertIn("ERROR", result.stderr)


if __name__ == "__main__":
    unittest.main()
