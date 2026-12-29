"""Local regressions for image preparation, bundled assets and gallery planning."""
import base64
import contextlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from PIL import Image

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import build
import cutout
import series
from common import Fail


class PreflightTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.source = self.folder / "card.src.html"
        self.project = self.folder / "design.json"

    def test_png_colour_key_is_resolved_before_resampling(self):
        image = Image.new("RGB", (240, 120), "magenta")
        image.paste((0, 0, 255), (60, 30, 180, 90))
        original = io.BytesIO()
        image.save(original, "PNG", transparency=(255, 0, 255))
        data = original.getvalue()
        self.assertEqual(build.cap_raster(data, "image/png", 240), data)
        small = build.cap_raster(data, "image/png", 120)
        with Image.open(io.BytesIO(small)) as result:
            self.assertEqual(result.size, (120, 60))
            rgba = result.convert("RGBA")
            self.assertEqual(rgba.getpixel((0, 0))[3], 0)
            self.assertEqual(rgba.getpixel((60, 30)), (0, 0, 255, 255))
            colours = rgba.getcolors(maxcolors=rgba.width * rgba.height)
            self.assertTrue(any(0 < a < 255 for _, (_, _, _, a) in colours))
            self.assertFalse(any(r for _, (r, _, _, a) in colours if a > 0))

    def test_nested_css_uses_its_own_assets_and_keeps_svg_ids(self):
        styles = self.folder / "тема"
        styles.mkdir()
        image = styles / "product image.png"
        Image.new("RGB", (4, 4), "red").save(image)
        Image.new("RGB", (4, 4), "blue").save(self.folder / image.name)
        (styles / "mask.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg"/>', encoding="utf-8")
        (styles / "card.css").write_text('''/* url(missing.png) */
            .a { background: URL('product%20image.png') }
            .b { background: url("./product image.png") }
            .c { mask: url(mask.svg#detail); filter: url(#shadow); content: "url(fake.png)" }''',
            encoding="utf-8-sig")
        bundler = build.Bundler(str(self.source), 3200)
        with patch.object(build, "cap_raster", wraps=build.cap_raster) as cap:
            css = bundler.link_css("тема/card.css", "")
            self.assertEqual(cap.call_count, 1)
        self.assertEqual(css.count(base64.b64encode(image.read_bytes()).decode("ascii")), 2)
        self.assertIn(image, bundler.inputs)
        self.assertIn('#detail")', css)
        self.assertIn("url(#shadow)", css)
        self.assertIn('"url(fake.png)"', css)

    def test_mixed_stylesheet_keeps_layout_and_font_references(self):
        css = b'@font-face { src: url(../fonts/body.woff2) } .price { color: red }'
        bundler = build.Bundler(str(self.source), 3200)
        with patch.object(build, "http_get", return_value=(css, {})), \
                patch.object(bundler, "data_uri_for", return_value="data:font/woff2;base64,eA==") as resolve:
            result = bundler.link_css("https://example.invalid/css/main.css", "")
        resolve.assert_called_once_with("https://example.invalid/fonts/body.woff2")
        self.assertIn(".price { color: red }", result)
        self.assertIn("data:font/woff2;base64,", result)

    def test_missing_photo_does_not_hide_a_tiny_subject_on_a_large_canvas(self):
        image = Image.new("RGBA", (1500, 1000))
        image.paste((10, 80, 90, 255), (500, 100, 650, 500))
        file = self.folder / "товар.png"
        image.save(file)
        result = subprocess.run([sys.executable, "-B", str(SCRIPTS / "imginfo.py"),
                                 str(self.folder / "missing.jpg"), str(file)],
                                capture_output=True, encoding="utf-8", timeout=30)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("missing.jpg", result.stderr)
        self.assertRegex(result.stdout, "low-res.*150×400")

    def test_failed_sheet_keeps_the_previous_pair(self):
        photo = self.folder / "source.png"
        image = Image.new("RGBA", (32, 64))
        image.paste((40, 120, 80, 255), (4, 5, 18, 60))
        image.save(photo)
        output = self.folder / "result.v2.png"
        sheet = self.folder / "result.v2.check.jpg"
        output.write_bytes(b"previous picture")
        sheet.write_bytes(b"previous sheet")
        before = {p: p.read_bytes() for p in self.folder.iterdir()}
        args = SimpleNamespace(crop=None, pad=0, check=True, model="isnet")
        with patch.object(cutout, "check_sheet", side_effect=OSError("sheet encoding failed")):
            with self.assertRaises(OSError):
                cutout.cutout(str(photo), str(output), args, {})
        self.assertEqual({p: p.read_bytes() for p in self.folder.iterdir()}, before)

    def init_project(self, html):
        self.source.write_text(html, encoding="utf-8")
        args = SimpleNamespace(sources=[self.source], design=self.project, first="main", target="ozon",
                               direction="", light="", icons="", sku="T500")
        with contextlib.redirect_stdout(io.StringIO()):
            series.init(args)
        return series.read_design(self.project)

    def test_inactive_markup_cannot_change_gallery_style_or_variant(self):
        design = self.init_project('''<style>:root{--w:1200px;--h:1200px;--ink:navy}</style>
            <!-- <style>:root{--h:1600px}</style> -->
            <script>let text = "<style>:root{--ink:red}</style>"</script>
            <template><style>:root{--ink:lime}</style>
              <div class="card" data-gradient data-sku="other" data-fact="old">400</div></template>
            <span data-layer="info"><span data-fact="volume">500&nbsp;мл</span></span>''')
        self.assertEqual(design["slides"][0]["size"], "1200x1200")
        self.assertEqual(design["tokens"]["--ink"], "navy")
        self.assertEqual(design["finishes"], [])
        design["facts"]["volume"] = {"verified": True, "source": "label", "value": "500 мл"}
        design["slides"].append(dict(design["slides"][0], target="wb"))
        with contextlib.redirect_stdout(io.StringIO()):
            jobs = series.plan(self.project, design, strict=True)
        self.assertEqual([job.cover for job in jobs], [False, True])
        design["slides"][0].pop("size")
        design["facts"]["volume"]["value"] = "450 мл"
        with contextlib.redirect_stdout(io.StringIO()) as report:
            series.plan(self.project, design, strict=False, impact=["volume"])
        self.assertIn("ozon/main", report.getvalue())
        self.assertNotIn("wb/main", report.getvalue())
        with self.assertRaises(Fail):
            series.plan(self.project, design, strict=False)
        design["slides"][0]["size"] = "1200x1600"
        with self.assertRaisesRegex(Fail, "450 мл"):
            series.plan(self.project, design, strict=False)
        design["facts"]["volume"]["value"] = "500 мл"
        with contextlib.redirect_stdout(io.StringIO()) as warning:
            series.plan(self.project, design, strict=True)
        self.assertIn("canvas-size", warning.getvalue())

    def test_hidden_unit_does_not_complete_a_visible_fact(self):
        design = self.init_project('''<span data-fact="volume">500<span data-layer="info"> мл</span></span>''')
        design["slides"][0]["slot"] = "cover"
        design["facts"]["volume"] = {"verified": True, "source": "label", "value": "500 мл"}
        with self.assertRaisesRegex(Fail, "500 мл"):
            series.plan(self.project, design, strict=False)

    def test_unusable_style_cannot_leave_an_unreadable_design_file(self):
        with self.assertRaisesRegex(Fail, "--bg-1"):
            self.init_project("<style>:root{--bg-1:url(photo.jpg)}</style>")
        self.assertFalse(self.project.exists())
