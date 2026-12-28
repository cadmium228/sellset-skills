"""Offline regressions for production publication, kit visibility and mixed-size labels."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

BUILD = Path(__file__).resolve().parents[1] / "scripts" / "build.py"


class ProductionTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        Image.new("RGB", (120, 120), "navy").save(self.folder / "item.png")

    def render(self, body, *args, starter=False, status=0):
        marker = " data-zcode-design" if starter else ""
        source = self.folder / "card.src.html"
        source.write_text(f'''<!doctype html><html{marker}><meta charset="utf-8">
          <style>body {{ margin:64px; background:white; font:80px Arial }}</style>
          <body>{body}</body></html>''', encoding="utf-8")
        run = subprocess.run([sys.executable, "-B", str(BUILD), str(source), "--scale", "1", *args],
                             capture_output=True, encoding="utf-8", timeout=60)
        log = run.stdout + run.stderr
        self.assertNotIn("Traceback", log)
        self.assertEqual(run.returncode, status, log)
        return log

    def test_empty_starter_cover_only_writes_diagnostics(self):
        log = self.render('<div data-layer="info">Title</div>', "--cover", starter=True, status=1)
        self.assertIn("[fail] unmarked-product", log)
        self.assertFalse((self.folder / "card.cover.png").exists())
        self.assertTrue(any((self.folder / "diagnostics").glob("failed-*/card.cover.png")))

    def test_production_also_requires_product_on_regular_slide(self):
        log = self.render('<img src="item.png">', "--production", status=1)
        self.assertIn("[fail] unmarked-product", log)
        self.assertFalse((self.folder / "card.png").exists())

    def test_different_ratio_cannot_replace_published_image(self):
        old = self.folder / "card.png"
        old.write_bytes(b"previous export")
        log = self.render('<img src="item.png" data-product>', "--out-size", "square", starter=True, status=1)
        self.assertIn("aspect-ratio", log)
        self.assertEqual(old.read_bytes(), b"previous export")

    def test_legacy_source_checks_each_required_part_even_when_the_main_item_survives(self):
        part = Image.new("RGBA", (120, 120))
        part.paste("red", (0, 0, 20, 120))
        part.paste("red", (100, 0, 120, 120))
        part.save(self.folder / "part.png")
        log = self.render('''<img data-product src="item.png">
          <img data-product data-required hidden src="item.png" alt="крышка">
          <div style="width:40px; overflow:hidden">
            <img data-product data-required src="part.png" alt="ручки" style="margin-left:-40px">
          </div>''', status=1)
        self.assertEqual(log.count("[fail] missing-required-product"), 2, log)
        self.assertIn("крышка", log)
        self.assertIn("ручки", log)
        self.assertNotIn("[fail] missing-product", log)

    def test_unit_on_same_baseline_keeps_its_own_size_and_contrast(self):
        log = self.render('''<div>500<span style="font-size:20px;color:#ddd">мл</span></div>
          <img data-product src="item.png">''', starter=True)
        self.assertIn("[warn] small-text: мл", log)
        self.assertIn("[warn] low-contrast: мл", log)
        self.assertIn("~4.0px at 240px", log)
        self.assertNotIn("[warn] low-contrast: 500", log)
        self.assertTrue((self.folder / "card.png").is_file())
