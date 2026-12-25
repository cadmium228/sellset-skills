"""Check marker frame sampling without rendering a video."""
import argparse
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import review


def options(markers=False, frames=None):
    return argparse.Namespace(frames=frames, markers=markers)


class MarkerSelection(unittest.TestCase):
    def test_neighbors_when_few_markers(self):
        markers = {'hook': 0, 'proof': 100, 'payoff': 500, 'end': 600}
        picked = review.select_frames(options(markers=True), markers, 1000)
        self.assertEqual(picked, [0, 1, 99, 100, 101, 499, 500, 501, 599, 600, 601])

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
