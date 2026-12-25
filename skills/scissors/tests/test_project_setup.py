import json
import os
from pathlib import Path
import runpy
import shutil
import tempfile
import unittest
from unittest.mock import patch


SKILL = Path(__file__).resolve().parents[1]


class PortableProjectTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.runtime = self.root / 'assets' / 'runtime'
        self.runtime.mkdir(parents=True)
        shutil.copyfile(SKILL / 'assets/runtime/package.json', self.runtime / 'package.json')
        self.script = self.root / 'scripts' / 'project.py'
        self.script.parent.mkdir()
        shutil.copyfile(SKILL / 'scripts/project.py', self.script)

    def test_first_run_uses_bundled_manifest(self):
        with patch.dict(os.environ, {}, clear=True):
            project = runpy.run_path(str(self.script))
        manifest = json.loads((self.runtime / 'package.json').read_text(encoding='utf-8'))
        self.assertEqual(project['engine'], self.runtime.resolve())
        self.assertEqual(project['config']['version'], manifest['dependencies']['remotion'])
        self.assertGreater(project['config']['parallelFrames'], 0)

    def test_environment_overrides_local_paths(self):
        (self.root / 'local.json').write_text(json.dumps({'remotionHome': 'old', 'blender': 'old', 'parallelFrames': 3}))
        with patch.dict(os.environ, {'MOTIONLAB_HOME': str(self.root), 'BLENDER_EXE': 'custom-blender'}):
            project = runpy.run_path(str(self.script))
        self.assertEqual(project['engine'], self.root.resolve())
        self.assertEqual(project['blender'], Path('custom-blender'))
        self.assertEqual(project['config']['parallelFrames'], 3)


if __name__ == '__main__':
    unittest.main()
