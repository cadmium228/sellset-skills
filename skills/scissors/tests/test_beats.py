import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'scripts'))
import timemap


class BeatToolsTests(unittest.TestCase):
    def test_beats_script_on_click_track(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            sr = 22050
            duration = 4.0
            y = np.zeros(round(sr * duration), dtype=np.float32)
            for index in range(8):
                start = round(index * 0.5 * sr)
                n = min(round(0.08 * sr), len(y) - start)
                t = np.arange(n, dtype=np.float32) / sr
                click = np.sin(2 * np.pi * 1000 * t) * np.exp(-t * 45) + np.random.default_rng(index).normal(0, 0.25, n) * np.exp(-t * 60)
                y[start:start + n] += click.astype(np.float32)
            audio = folder / 'clicks.wav'
            sf.write(audio, y, sr)
            out = folder / 'beats.json'
            result = subprocess.run(
                [sys.executable, '-I', '-X', 'utf8', str(ROOT / 'scripts' / 'beats.py'), str(audio),
                 '--fps', '60', '--out', str(out)],
                capture_output=True, text=True, encoding='utf-8')
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            data = json.loads(out.read_text(encoding='utf-8'))
            self.assertGreater(data['tempo'], 0)
            self.assertTrue(100 <= data['tempo'] <= 140, data['tempo'])
            self.assertTrue(data['beats'])
            self.assertEqual(len(data['beat_frames']), len(data['beats']))
            self.assertEqual(len(data['downbeat_frames']), len(data['downbeats']))
            self.assertTrue(data['hits'])
            self.assertEqual(data['fps'], 60.0)

    def test_timemap_build_map_and_validation(self):
        spec = {
            'src_start': 1.0,
            'segments': [
                {'dur': 0.5, 'speed': [1.0, 1.0]},
                {'dur': 0.5, 'speed': [1.0, 2.0], 'ease': 'in'},
            ],
        }
        frames = timemap.build_map(spec, 60)
        self.assertEqual(len(frames), 60)
        self.assertAlmostEqual(frames[0][0], 1.0)
        source_times = [row[0] for row in frames]
        self.assertTrue(all(b >= a for a, b in zip(source_times, source_times[1:])))
        self.assertGreater(frames[-1][1], 1.8)
        self.assertLessEqual(frames[-1][1], 2.0)
        final_src = frames[-1][0] + frames[-1][1] / 60.0
        # First 0.5 s at 1x, then cubic ease-in for an average speed of 1.25x.
        self.assertAlmostEqual(final_src, 2.125, delta=0.01)
        with self.assertRaises(ValueError):
            timemap.build_map({'segments': []}, 60)
        with self.assertRaises(ValueError):
            timemap.build_map({'segments': [{'dur': 1, 'speed': [1, 1], 'ease': 'nope'}]}, 60)
        with self.assertRaises(ValueError):
            timemap.build_map({'segments': [{'dur': 1, 'speed': [-1, 1]}]}, 60)


if __name__ == '__main__':
    unittest.main()
