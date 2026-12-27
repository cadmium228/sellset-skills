"""Check the batch status that an editing agent sees after probing its sources."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import wave

PROBE = Path(__file__).resolve().parents[1] / 'scripts' / 'probe.py'


class ProbeStatus(unittest.TestCase):
    def run_probe(self, *paths):
        return subprocess.run([sys.executable, '-I', '-X', 'utf8', str(PROBE), *map(str, paths)],
                              capture_output=True, encoding='utf-8')

    def test_failure_does_not_hide_later_sources(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            voice = folder / 'дорожка 1.wav'
            with wave.open(str(voice), 'wb') as audio:
                audio.setparams((1, 2, 48000, 0, 'NONE', 'not compressed'))
                audio.writeframes(bytes(9600))
            result = self.run_probe(folder / 'missing.mov', voice)
            self.assertIn('missing.mov  ERROR', result.stdout)
            self.assertIn('дорожка 1.wav  audio-only', result.stdout)
            self.assertNotEqual(result.returncode, 0)
            result = self.run_probe(voice)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn('48000Hz', result.stdout)


if __name__ == '__main__':
    unittest.main()
