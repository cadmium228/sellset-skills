import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'scripts'))
import project_brief


class ProjectBriefTests(unittest.TestCase):
    def test_brief_reads_metadata_and_media_and_skips_secrets(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / 'README.md').write_text('# Demo Project\n\nA real description.\n', encoding='utf-8')
            (root / 'package.json').write_text(json.dumps({
                'name': 'demo-app', 'description': 'Demo desc', 'version': '1.2.3',
                'scripts': {'dev': 'vite', 'build': 'vite build'},
                'dependencies': {'react': '19', 'vite': '7'},
            }), encoding='utf-8')
            (root / '.env').write_text('SECRET=do-not-read', encoding='utf-8')
            (root / 'id_rsa').write_text('private', encoding='utf-8')
            (root / 'secrets.json').write_text('{"token":"x"}', encoding='utf-8')
            (root / 'node_modules' / 'pkg').mkdir(parents=True)
            (root / 'node_modules' / 'pkg' / 'index.js').write_text('ignored', encoding='utf-8')
            (root / 'public').mkdir()
            (root / 'public' / 'screenshot-main.png').write_bytes(b'\x89PNG\r\n\x1a\n')
            (root / 'public' / 'demo.mp4').write_bytes(b'0000')
            (root / 'public' / 'music.mp3').write_bytes(b'0000')

            data = project_brief.brief(root, max_files=100, readme_chars=1000)
            self.assertEqual(data['project']['name'], 'demo-app')
            self.assertEqual(data['project']['description'], 'Demo desc')
            self.assertIn('React', data['detected'])
            self.assertIn('Vite', data['detected'])
            self.assertIn('README.md', data['docs'])
            self.assertIn('public/screenshot-main.png', data['screenshots'])
            self.assertEqual([row['path'] for row in data['media']['audio']], ['public/music.mp3'])
            self.assertEqual([row['path'] for row in data['media']['video']], ['public/demo.mp4'])
            serialized = json.dumps(data, ensure_ascii=False)
            self.assertNotIn('SECRET', serialized)
            self.assertNotIn('.env', serialized)
            self.assertNotIn('node_modules', serialized)
            self.assertGreaterEqual(data['skipped_secret_like_files'], 3)

    def test_non_directory_is_rejected_by_cli(self):
        with tempfile.TemporaryDirectory() as temp:
            file_path = Path(temp) / 'file.txt'
            file_path.write_text('x', encoding='utf-8')
            import subprocess
            result = subprocess.run(
                [sys.executable, '-I', '-X', 'utf8', str(ROOT / 'scripts' / 'project_brief.py'), str(file_path)],
                capture_output=True, text=True, encoding='utf-8')
            self.assertNotEqual(result.returncode, 0)


if __name__ == '__main__':
    unittest.main()
