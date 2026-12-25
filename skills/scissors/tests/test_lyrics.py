import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'scripts'))
import lyrics


class LyricsTests(unittest.TestCase):
    def test_parse_lrc_basic_and_metadata(self):
        raw = """[ar:Artist]
[ti:Title]
[00:01.50] First line
[00:03.00][00:05.25] Repeated <00:04.00>line
[00:07] No fraction
"""
        lines = lyrics.parse_lrc(raw)
        self.assertEqual(
            lines,
            [
                {'time': 1.5, 'text': 'First line'},
                {'time': 3.0, 'text': 'Repeated line'},
                {'time': 5.25, 'text': 'Repeated line'},
                {'time': 7.0, 'text': 'No fraction'},
            ],
        )

    def test_window_lines_shifts_and_filters(self):
        raw = lyrics.parse_lrc('[00:10.00] A\n[00:12.50] B\n[00:20.00] C')
        result = lyrics.window_lines(raw, 10.0, 20.0, 60)
        self.assertEqual(result, [
            {'time': 0.0, 'frame': 0, 'text': 'A'},
            {'time': 2.5, 'frame': 150, 'text': 'B'},
        ])

    def test_plain_lines_have_no_fake_timing(self):
        rows = lyrics.plain_lines('one\n\ntwo')
        self.assertEqual(rows, [
            {'time': None, 'frame': None, 'text': 'one'},
            {'time': None, 'frame': None, 'text': 'two'},
        ])

    def test_rank_prefers_title_artist_duration_and_synced(self):
        rows = [
            {'id': 1, 'trackName': 'Different Song', 'artistName': 'Other', 'duration': 100.0,
             'syncedLyrics': None, 'plainLyrics': 'x', 'instrumental': False},
            {'id': 2, 'trackName': 'Harder, Better, Faster, Stronger', 'artistName': 'Daft Punk',
             'duration': 225.0, 'syncedLyrics': '[00:01.00] Work it', 'plainLyrics': 'Work it',
             'instrumental': False},
            {'id': 3, 'trackName': 'Harder Better Faster Stronger', 'artistName': 'Daft Punk',
             'duration': 225.0, 'syncedLyrics': None, 'plainLyrics': 'Work it', 'instrumental': False},
        ]
        match = lyrics.rank_results(rows, 'Harder Better Faster Stronger', 'Daft Punk', 225.0)
        self.assertEqual(match['id'], 2)
        self.assertEqual(match['confidence'], 'high')
        self.assertEqual(match['_raw']['id'], 2)

    def test_rank_pick_validates_range(self):
        self.assertIsNone(lyrics.rank_results([], title='x', artist='y'))
        one = [{'id': 1, 'trackName': 'X', 'artistName': 'Y', 'duration': 10.0}]
        with self.assertRaises(ValueError):
            lyrics.rank_results(one, 'X', 'Y', 10.0, pick=2)


if __name__ == '__main__':
    unittest.main()
