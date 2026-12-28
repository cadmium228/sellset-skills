"""Offline regressions: python -B -m unittest discover -s <skill-dir>/tests."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / 'scripts' / 'build.py'


class BuildTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.src = self.folder / 'card.src.html'
        self.source('')

    def source(self, body, css=''):
        self.src.write_text(f'''<!doctype html><meta charset="utf-8"><style>
          body {{ margin: 0; background:white; font: 28px/1.2 Arial; }}
          .card {{ width:100vw; height:100vh; padding:64px; box-sizing:border-box; }}
          {css}</style><main class="card">{body}</main>''', encoding='utf-8')

    def build(self, *args, status=0):
        result = subprocess.run([sys.executable, '-B', str(BUILD), str(self.src), '--scale', '1', *args],
                                capture_output=True, encoding='utf-8', timeout=60)
        log = result.stdout + result.stderr
        self.assertNotIn('Traceback', log)
        self.assertEqual(result.returncode, status, log)
        return log

    def test_unmarked_cover_text_fails_even_with_a_layer_in_a_comment(self):
        self.source('<!-- data-layer="info" --><h1>рюкзак</h1>')
        self.assertIn('cover-text', self.build('--cover', status=1))
        self.assertTrue((self.folder / 'card.cover.png').is_file())
        self.assertFalse((self.folder / 'card.png').exists())

    def test_cover_hides_info_and_sets_layout_hook_only_on_cover(self):
        self.source("<div data-layer='info'>карман</div>", 'html[data-cover] .card {background:#329061}')
        self.assertIn('1 lines', self.build())
        self.assertRegex(self.build('--cover'), r'text\s*: none')
        for name, color in [('card', (255, 255, 255)), ('card.cover', (50, 144, 97))]:
            with Image.open(self.folder / f'{name}.png') as image:
                self.assertEqual(image.size, (1200, 1600))
                self.assertEqual(image.getpixel((10, 10)), color)

    def test_text_free_cover_without_info_layers(self):
        Image.new('RGB', (500, 500), 'navy').save(self.folder / 'product.png')
        self.source('<img src="product.png" alt="сумка">')
        log = self.build('--cover', '--size', 'square')
        self.assertRegex(log, r'text\s*: none')
        with Image.open(self.folder / 'card.cover.thumb.png') as thumb:
            self.assertEqual(thumb.size, (240, 240))
            self.assertEqual(thumb.getpixel((40, 40)), (0, 0, 128))

    def test_full_copy_and_scoped_quote(self):
        self.source('<p>У рюкзака есть передний карман и боковые карманы из сетки. Скидка 100 ₽</p>'
                    '<p><span data-audit="text-ok">Лучший</span> <span>распродажа</span></p>')
        log = self.build(status=1)
        for word in ('Скидка', '₽', 'распродажа'):
            self.assertIn('[fail] banned-text: ' + word, log)
        self.assertNotIn('banned-text: Лучший', log)

    def test_wrapped_text_and_advisory(self):
        self.source('<p>Передний карман на молнии и боковые карманы из сетки. Гарантия</p>'
                    '<p data-audit="text-ok">Лучший</p>', 'p {width:320px}')
        log = self.build()
        self.assertEqual(log.count('[warn] banned-text: Гарантия'), 1, log)
        self.assertNotIn('banned-text: Лучший', log)

    def test_mixed_css_urls_survive_and_render(self):
        Image.new('RGB', (8, 8), 'red').save(self.folder / 'pattern.png')
        svg = 'data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22%3E%3C/svg%3E'
        self.source(f'''<div style="background:url('{svg}');height:24px"></div>''',
                    f'.card {{background:url("{svg}"),url(pattern.png)}}')
        self.build('--out-size', '900x1200', '--jpg')
        html = (self.folder / 'card.html').read_text(encoding='utf-8')
        self.assertNotRegex(html, r'url\(["\']?url\(')
        self.assertEqual(html.count(svg), 2)
        self.assertEqual(html.count('data:image/png;base64,'), 1)
        for file, size in [('card.png', (900, 1200)), ('card.jpg', (900, 1200)), ('card.thumb.png', (240, 320))]:
            with Image.open(self.folder / file) as im:
                self.assertEqual(im.size, size)
                self.assertGreater(im.getpixel((3, 3))[0], 245)
                self.assertLess(im.getpixel((3, 3))[1], 10)

    def test_invalid_dimensions_do_not_touch_previous_export(self):
        target = self.folder / 'card.png'
        target.write_bytes(b'previous export')
        for option, value in [('--out-size', 'bad'), ('--out-size', '000x000'), ('--size', '000x900'),
                              ('--thumb', '0'), ('--scale', '-1'), ('--max-side', '0')]:
            with self.subTest(option=option, value=value):
                log = self.build(option, value, status=1)
                self.assertRegex(log, 'bad size|positive')
                self.assertEqual(target.read_bytes(), b'previous export')
                self.assertFalse((self.folder / 'card.html').exists())

    def test_aspect_change_is_not_silent(self):
        self.assertIn('[warn] aspect-ratio', self.build('--out-size', 'square'))

    def test_ratio_change_preserves_geometry(self):
        self.source('', '.card { background: navy }')
        self.build('--out-size', 'square')
        with Image.open(self.folder / 'card.png') as image:
            self.assertEqual(image.size, (1200, 1200))
            self.assertEqual(image.getpixel((149, 600)), (255, 255, 255))
            self.assertEqual(image.getpixel((150, 600)), (0, 0, 128))
            self.assertEqual(image.getpixel((1050, 600)), (255, 255, 255))

    def test_outputs_must_not_replace_html_or_local_assets(self):
        self.src = self.src.with_name('plain.html')
        self.source('<img src="product.png">')
        photo = self.folder / 'product.png'
        Image.new('RGB', (100, 100), 'navy').save(photo)
        saved = {p: p.read_bytes() for p in (photo, self.src)}
        self.build(status=1)
        self.build('-o', str(photo), status=1)
        for path, data in saved.items():
            self.assertEqual(path.read_bytes(), data)

    def test_failed_audit_preserves_dotted_variant_and_original(self):
        original = self.folder / 'card.png'
        original.write_bytes(b'original')
        args = ('--jpg', '-o', str(self.folder / 'card.cover'))
        self.source('<p>Спортивный топ</p><p>аналоговые часы</p>'
                    '<aside data-zone-check style="position:absolute;top:1240px;height:80px;width:80px"></aside>')
        log = self.build(*args)
        self.assertNotIn('banned-text', log)
        self.assertIn('[warn] overlay-zone: aside', log)
        exports = [self.folder / ('card.cover.' + ext) for ext in ('html', 'png', 'thumb.png', 'jpg')]
        saved = {p: p.read_bytes() for p in exports}
        self.source('<p>Топ продаж</p>')
        self.assertIn('[fail] banned-text', self.build(*args, status=1))
        for path, data in saved.items():
            self.assertEqual(path.read_bytes(), data)
        self.assertTrue(any((self.folder / 'diagnostics').glob('*/card.cover.png')))
        self.assertEqual(original.read_bytes(), b'original')

    def test_cover_requires_visible_marked_product(self):
        photo = self.folder / 'product.png'
        Image.new('RGB', (100, 100), 'navy').save(photo)
        Image.new('RGBA', (100, 100), (0, 0, 120, 0)).save(self.folder / 'blank.png')
        self.source('<div data-layer="info"><img data-product src="product.png"></div>'
                    '<img data-product src="blank.png">'
                    '<img data-product src="product.png" style="position:absolute;right:110vw">')
        self.assertIn('[fail] missing-product', self.build('--cover', status=1))

    def test_cover_does_not_ignore_decorative_text(self):
        self.source('<div data-layer="info">скрыто</div><div data-decor>надпись</div>')
        self.assertIn('[fail] cover-text', self.build('--cover', status=1))

    def test_starter_fits_wide_and_tall_silhouettes_and_recenters_cover(self):
        starter = (ROOT / 'assets' / 'starter.html').read_text(encoding='utf-8')
        starter = '\n'.join(line for line in starter.splitlines() if not line.startswith('<link data-embed'))
        starter = starter.replace('<h1 class="headline"></h1>', '<h1 class="headline">товар</h1>')
        starter = starter.replace('<p class="chip" data-zone-check></p>', '<p class="chip" data-zone-check>1 шт</p>')
        for layout, size in [('wide', (1800, 900)), ('split', (540, 1620))]:
            with self.subTest(layout=layout):
                # A flat test colour makes the visible pixels measurable independently of the CSS box.
                Image.new('RGB', size, 'blue').save(self.folder / 'product.png')
                self.src.write_text(starter.replace('data-layout="stage"', f'data-layout="{layout}"'), encoding='utf-8')
                for cover in (False, True):
                    log = self.build('--market', 'wb', '--cover') if cover else self.build('--market', 'ozon')
                    self.assertRegex(log, r'text\s*: none' if cover else r'text\s*: 2 lines')
                    with Image.open(self.folder / ('card.cover.png' if cover else 'card.png')) as im:
                        mask = ImageChops.subtract(im.getchannel('B'), im.getchannel('R')).point(lambda v: 255 if v > 140 else 0)
                        left, top, right, bottom = mask.getbbox()
                        self.assertAlmostEqual((right - left) / (bottom - top), size[0] / size[1], delta=0.01)
                        self.assertGreater(max(right - left, bottom - top), 960)
                        if cover:
                            self.assertAlmostEqual((left + right) / 2, im.width / 2, delta=1)
                            self.assertAlmostEqual((top + bottom) / 2, im.height / 2, delta=1)
                            self.assertEqual(im.getpixel((0, 0)), (255, 255, 255))


if __name__ == '__main__':
    unittest.main()
