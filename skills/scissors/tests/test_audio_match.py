"""Check known delays against an actual AAC export. No installed project needed."""
from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile
import unittest

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]


class TimingMatch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cache = tempfile.TemporaryDirectory()
        cls.old_cache = os.environ.get('SCISSORS_CACHE')
        os.environ['SCISSORS_CACHE'] = cls.cache.name
        cls.addClassCleanup(cls.restore_cache)
        cls.addClassCleanup(cls.cache.cleanup)

    @classmethod
    def restore_cache(cls):
        if cls.old_cache is None:
            os.environ.pop('SCISSORS_CACHE', None)
        else:
            os.environ['SCISSORS_CACHE'] = cls.old_cache

    def test_known_offsets(self):
        with tempfile.TemporaryDirectory() as temp:
            d = Path(temp)
            plan = ROOT / 'assets/sound-demo'
            tool = ROOT / 'scripts/sound.py'
            subprocess.run([sys.executable, '-I', '-X', 'utf8', str(tool), 'render', str(plan / 'cues.json'),
                            '--recorded', '--out', str(d / 'sound')], check=True, capture_output=True)
            stem = d / 'sound/sfx.wav'
            settings = json.loads((plan / 'timing.json').read_text(encoding='utf8'))
            duration = settings['frames'] / settings['fps']
            settings.update(width=160, height=90)
            (d / 'timing.json').write_text(json.dumps(settings), encoding='utf8')
            for shift in (0, 40, -35):
                with self.subTest(shift=shift):
                    path = d / f'{shift}.mp4'
                    af = (f'adelay={shift}:all=1,atrim=end={duration}' if shift >= 0 else
                          f'atrim=start={-shift/1000},asetpts=PTS-STARTPTS,apad=whole_dur={duration}')
                    subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-f', 'lavfi', '-i',
                                    f"color=c=black:s=160x90:r={settings['fps']}:d={duration}", '-i', str(stem),
                                    '-af', af, '-c:v', 'libx264', '-threads', '2', '-c:a', 'aac', '-b:a', '256k',
                                    str(path)], check=True)
                    cmd = [sys.executable, '-I', '-X', 'utf8', str(ROOT / 'scripts/review.py'), str(path),
                           '--expect', str(d / 'timing.json'), '--markers', '--placements',
                           str(d / 'sound/placements.json'), '--stem', str(stem)]
                    result = subprocess.run(cmd, capture_output=True, encoding='utf8')
                    self.assertEqual(result.returncode, int(shift != 0), result.stderr)
                    report = json.loads(path.with_suffix('.review.json').read_text(encoding='utf8'))
                    self.assertEqual(len(report['audio_matches']), 4)
                    for entry in report['audio_matches']:
                        self.assertAlmostEqual(entry['lag_ms'], shift, delta=.1)

    def test_loud_music_uses_whole_stem_alignment(self):
        with tempfile.TemporaryDirectory() as temp:
            d = Path(temp)
            plan = ROOT / 'assets/sound-demo'
            tool = ROOT / 'scripts/sound.py'
            subprocess.run([sys.executable, '-I', '-X', 'utf8', str(tool), 'render', str(plan / 'cues.json'),
                            '--recorded', '--out', str(d / 'sound')], check=True, capture_output=True)
            stem = d / 'sound/sfx.wav'
            settings = json.loads((plan / 'timing.json').read_text(encoding='utf8'))
            settings.update(width=160, height=90)
            (d / 'timing.json').write_text(json.dumps(settings), encoding='utf8')
            duration = settings['frames'] / settings['fps']
            y, sr = sf.read(stem, dtype='float64')
            rng = np.random.default_rng(7)
            t = np.arange(len(y)) / sr
            # Music-like colored bed far louder than the quiet cues: most local windows fail.
            raw = 0.5 * np.sin(2 * np.pi * 90 * t) + 0.3 * np.sin(2 * np.pi * 330 * t) + rng.standard_normal(len(y))
            spectrum = np.fft.rfft(raw)
            freq = np.fft.rfftfreq(len(y), 1 / sr)
            spectrum[freq > 2500] *= (2500 / freq[freq > 2500]) ** 2
            bed = np.fft.irfft(spectrum, len(y))
            bed *= 0.07 / np.sqrt((bed ** 2).mean())
            mix = 0.5 * y + np.stack([bed, bed], axis=1)
            wav = d / 'mix.wav'
            sf.write(wav, mix, sr, subtype='FLOAT')
            for shift in (0, 40):
                with self.subTest(shift=shift):
                    path = d / f'mix-{shift}.mp4'
                    af = f'adelay={shift}:all=1,atrim=end={duration}' if shift else f'atrim=end={duration}'
                    subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-y', '-f', 'lavfi', '-i',
                                    f"color=c=black:s=160x90:r={settings['fps']}:d={duration}", '-i', str(wav),
                                    '-af', af, '-c:v', 'libx264', '-threads', '2', '-c:a', 'aac', '-b:a', '256k',
                                    '-t', str(duration), str(path)], check=True)
                    cmd = [sys.executable, '-I', '-X', 'utf8', str(ROOT / 'scripts/review.py'), str(path),
                           '--expect', str(d / 'timing.json'), '--placements', str(d / 'sound/placements.json'),
                           '--stem', str(stem)]
                    result = subprocess.run(cmd, capture_output=True, encoding='utf8')
                    self.assertEqual(result.returncode, int(shift != 0), result.stderr)
                    report = json.loads(path.with_suffix('.review.json').read_text(encoding='utf8'))
                    self.assertEqual(len(report['audio_matches']), 4)
                    self.assertIn('stem', [entry.get('method') for entry in report['audio_matches']])
                    for entry in report['audio_matches']:
                        self.assertAlmostEqual(entry['lag_ms'], shift, delta=.1)


if __name__ == '__main__':
    unittest.main(verbosity=2)
