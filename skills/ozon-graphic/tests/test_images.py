"""Offline image regressions. Transparent fixtures need no model, network or browser."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


class ImageTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.photo = self.folder / "товар.png"
        # Fully transparent magenta must not contribute to a palette or measurements.
        image = Image.new("RGBA", (48, 64), (255, 0, 255, 0))
        image.paste((12, 34, 56, 255), (10, 10, 30, 40))
        image.save(self.photo)

    def cli(self, script, *args, status=0):
        result = subprocess.run([sys.executable, "-B", str(SCRIPTS / script), *map(str, args)],
                                capture_output=True, encoding="utf-8", timeout=30)
        log = result.stdout + result.stderr
        self.assertNotIn("Traceback", log)
        self.assertEqual(result.returncode, status, log)
        return result.stdout

    def test_auto_cutout_and_check_preserve_originals(self):
        original = self.photo.read_bytes()
        self.cli("cutout.py", self.photo, "--kit", "--check")
        self.assertEqual(self.photo.read_bytes(), original)
        with Image.open(self.folder / "товар.cutout.png") as result:
            self.assertEqual(result.size, (20, 30))
        self.assertTrue((self.folder / "товар.cutout.check.jpg").is_file())

    def test_collision_of_explicit_png_or_auxiliary_sheet_with_input(self):
        before = self.photo.read_bytes()
        self.cli("cutout.py", self.photo, "-o", self.photo, status=1)
        self.assertEqual(self.photo.read_bytes(), before)
        check = self.folder / "card.check.jpg"
        check.write_bytes(before)
        self.cli("cutout.py", check, "-o", self.folder / "card.png", "--check", status=1)
        self.assertEqual(check.read_bytes(), before)
        self.assertFalse((self.folder / "card.png").exists())

    def test_batch_never_reuses_a_basename_or_another_input(self):
        nested = self.folder / "second"
        nested.mkdir()
        other = nested / self.photo.name
        reserved = self.folder / "товар.cutout.png"
        before = self.photo.read_bytes()
        other.write_bytes(before)
        reserved.write_bytes(before)
        self.cli("cutout.py", self.photo, other, reserved, "--outdir", self.folder)
        for path in (self.photo, other, reserved):
            self.assertEqual(path.read_bytes(), before)
        exports = set(self.folder.glob("*.png")) - {self.photo, reserved}
        self.assertEqual(len(exports), 3)

    def test_empty_alpha_leaves_named_result_untouched(self):
        output = self.folder / "result.png"
        before = self.photo.read_bytes()
        output.write_bytes(before)
        Image.new("RGBA", (48, 64)).save(self.photo)
        self.cli("cutout.py", self.photo, "-o", output, status=1)
        self.assertEqual(output.read_bytes(), before)
        self.cli("imginfo.py", self.photo, status=1)

    def test_palette_and_quality_ignore_hidden_pixels(self):
        report = json.loads(self.cli("palette.py", self.photo, "--json"))
        self.assertEqual(report["palette"], [{"hex": "#0c2238", "share": 1.0}])
        for pair in report["contrast"]:
            if "ink" in pair["foreground"]:
                self.assertGreaterEqual(pair["ratio"], 4.5)
        metrics, = json.loads(self.cli("quality.py", self.photo, "--json"))
        self.assertEqual(metrics["alpha_silhouette"]["size"], [20, 30])
        self.assertEqual(metrics["contrast_p95_p05"], 0)
        self.assertAlmostEqual(metrics["laplacian_variance"], 0)

    def test_mobile_rotation_precedes_measurement(self):
        photo = self.folder / "portrait.jpg"
        exif = Image.Exif()
        exif[274] = 6
        Image.new("RGB", (64, 32), "white").save(photo, exif=exif)
        report, = json.loads(self.cli("quality.py", photo, "--json"))
        self.assertEqual(report["size"], [32, 64])
        self.assertIsNone(report["alpha_silhouette"])
        self.assertEqual(report["near_white_fraction"], 1)
