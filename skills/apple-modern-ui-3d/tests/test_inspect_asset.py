import json
import runpy
import struct
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'inspect_asset.py'
inspect = runpy.run_path(str(SCRIPT))['inspect']


class AssetTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_gltf_counts_references_without_opening_them(self):
        path = self.root / 'sample.gltf'
        path.write_text(json.dumps({'asset': {'version': '2.0'}, 'buffers': [{'uri': 'missing.bin'}],
                                    'images': [{'uri': 'data:image/png;base64,AA=='}, {'bufferView': 1}]}))
        self.assertEqual(inspect(path)['external_references'], 1)

    def test_glb_metadata(self):
        path = self.root / 'sample.glb'
        meta = b'{"asset":{"version":"2.0"},"scenes":[{}]}'
        meta += b' ' * (-len(meta) % 4)
        path.write_bytes(struct.pack('<4sIII4s', b'glTF', 2, 20 + len(meta), len(meta), b'JSON') + meta)
        self.assertEqual(inspect(path)['scenes'], 1)

    def test_rejects_truncated_or_inconsistent_headers(self):
        path = self.root / 'bad.glb'
        for payload in [b'glTF', struct.pack('<4sIII4s', b'glTF', 2, 20, 512, b'JSON')]:
            path.write_bytes(payload)
            with self.assertRaises(ValueError):
                inspect(path)


if __name__ == '__main__':
    unittest.main()
