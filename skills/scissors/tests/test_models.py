import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'scripts'))
import models


class ModelsTests(unittest.TestCase):
    def test_safe_relative_path(self):
        self.assertEqual(models.safe_relative_path('textures/diff_1k.jpg'), 'textures/diff_1k.jpg')
        for bad in ('../secret.jpg', '/etc/passwd', 'textures\\x.jpg', 'a/../../x.png', 'run.exe', 'a//b.jpg', 'a/b.js'):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    models.safe_relative_path(bad)

    def test_search_assets_scores_tokens(self):
        assets = {
            'chair': {'name': 'Arm Chair', 'tags': ['chair', 'wood'], 'categories': ['furniture'],
                      'description': 'wooden chair', 'polycount': 1000},
            'lamp': {'name': 'Desk Lamp', 'tags': ['lamp', 'light'], 'categories': ['furniture'],
                     'description': 'metal lamp', 'polycount': 500},
        }
        rows = models.search_assets(assets, 'wooden chair', 5)
        self.assertEqual([row['id'] for row in rows], ['chair'])
        self.assertEqual(rows[0]['license'], 'CC0 1.0 (Poly Haven)')
        self.assertEqual(models.search_assets(assets, 'nothing', 5), [])

    def test_select_variant_rejects_bad_host_and_traversal(self):
        good = {
            'gltf': {'2k': {'gltf': {
                'url': 'https://dl.polyhaven.org/file/model.gltf', 'size': 10, 'md5': 'abc',
                'include': {'textures/a.jpg': {'url': 'https://dl.polyhaven.org/file/a.jpg', 'size': 5}},
            }}}
        }
        main, includes = models.select_variant(good, 'gltf', '2k')
        self.assertIn('textures/a.jpg', includes)
        bad_host = {'gltf': {'2k': {'gltf': {'url': 'https://evil.example/model.gltf'}}}}
        with self.assertRaises(ValueError):
            models.select_variant(bad_host, 'gltf', '2k')
        bad_path = {'gltf': {'2k': {'gltf': {
            'url': 'https://dl.polyhaven.org/file/model.gltf',
            'include': {'../evil.jpg': {'url': 'https://dl.polyhaven.org/file/e.jpg'}},
        }}}}
        with self.assertRaises(ValueError):
            models.select_variant(bad_path, 'gltf', '2k')

    def test_fetch_model_writes_manifest_with_mocked_download(self):
        fake_files = {
            'gltf': {'1k': {'gltf': {
                'url': 'https://dl.polyhaven.org/file/model.gltf', 'size': 4, 'md5': 'm',
                'include': {'textures/a.jpg': {'url': 'https://dl.polyhaven.org/file/a.jpg', 'size': 2, 'md5': 'n'}},
            }}}
        }

        def fake_download(url, destination, expected_md5, timeout, max_bytes):
            destination.parent.mkdir(parents=True, exist_ok=True)
            data = b'data'
            destination.write_bytes(data)
            return len(data), 'sha-' + destination.name

        with tempfile.TemporaryDirectory() as temp, \
                mock.patch.object(models, 'fetch_json', return_value=fake_files), \
                mock.patch.object(models, 'download_file', side_effect=fake_download):
            out = Path(temp) / 'model'
            manifest = models.fetch_model('Test_Asset', out, '1k', 'gltf')
            self.assertEqual(manifest['asset_id'], 'Test_Asset')
            self.assertEqual(manifest['license'], 'CC0 1.0 Universal (Poly Haven)')
            self.assertEqual(manifest['main_file'], 'model.gltf')
            self.assertTrue((out / 'manifest.json').is_file())
            self.assertTrue((out / 'textures' / 'a.jpg').is_file())
            with self.assertRaises(ValueError):
                models.fetch_model('Test_Asset', out, '1k', 'gltf')


if __name__ == '__main__':
    unittest.main()
