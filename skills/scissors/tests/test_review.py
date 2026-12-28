"""Check marker sampling, display orientation and VFR timestamps."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import review
import probe


def options(markers=False, frames=None):
    return argparse.Namespace(frames=frames, markers=markers)


class MarkerSelection(unittest.TestCase):
    def test_missing_pts_is_a_labeled_estimate(self):
        times = review.sample_times(b'[showinfo] n: 0 pts: NOPTS pts_time:NOPTS', [30], 30, 1)
        self.assertEqual(times, [dict(frame=30, pts_s=None, time_s=1, source='estimate')])

    def test_phone_video_uses_display_size_and_actual_pts(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            clip, phone, plan = root / 'vfr.mp4', root / 'phone.mp4', root / 'timing.json'
            ffmpeg = ['ffmpeg', '-nostdin', '-v', 'error']
            subprocess.run([*ffmpeg, '-f', 'lavfi', '-i', 'color=s=160x90:r=10:d=0.6',
                            '-vf', "setpts='N+2*gte(N,3)'", '-fps_mode', 'vfr', '-c:v', 'libx264',
                            str(clip)], check=True)
            subprocess.run([*ffmpeg, '-display_rotation:v:0', '90', '-i', str(clip), '-c', 'copy',
                            str(phone)], check=True)
            video = probe.probe(str(phone))['streams'][0]
            self.assertIn('90x160', probe.summary(str(phone)))
            plan.write_text(json.dumps(dict(width=90, height=160, frames=6, fps=video['avg_frame_rate'])))
            result = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(ROOT / 'scripts/review.py'),
                                     str(phone), '--expect', str(plan), '--frames', '0,3,5'],
                                    capture_output=True, encoding='utf8')
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            report = json.loads(phone.with_suffix('.review.json').read_text(encoding='utf8'))
            self.assertEqual(report['display_size'], [90, 160])
            self.assertEqual([report['width'], report['height']], [160, 90])
            self.assertEqual([t['source'] for t in report['sample_times']], ['pts'] * 3)
            self.assertEqual([round(t['time_s'], 3) for t in report['sample_times']], [0, .5, .7])

    def test_neighbors_when_few_markers(self):
        markers = {'hook': 0, 'proof': 100, 'payoff': 500, 'end': 600}
        picked = review.select_frames(options(markers=True), markers, 1000)
        self.assertEqual(picked, [0, 1, 99, 100, 101, 499, 500, 501, 599, 600, 601, 999])

    def test_edges_and_explicit_frames_are_reserved_before_neighbors(self):
        markers = {f'm{i}': 30 * i for i in range(1, 22)}
        picked = review.select_frames(options(markers=True, frames='42'), markers, 1000)
        self.assertEqual(picked, sorted([0, 42, 999, *markers.values()]))
        with self.assertRaisesRegex(ValueError, '25 required positions'):
            review.select_frames(options(markers=True, frames='42,43'), markers, 1000)

    def test_many_markers_degrade_to_frame_and_next(self):
        markers = {f'm{i}': 100 + 150 * i for i in range(10)}
        picked = review.select_frames(options(markers=True), markers, 2000)
        self.assertLessEqual(len(picked), 24)
        for frame in markers.values():
            self.assertIn(frame, picked)
            self.assertIn(frame + 1, picked)

    def test_too_many_markers_without_frames_asks_for_subset(self):
        markers = {f'm{i}': 60 * i for i in range(30)}
        with self.assertRaises(ValueError):
            review.select_frames(options(markers=True), markers, 3000)


if __name__ == '__main__':
    unittest.main(verbosity=2)
