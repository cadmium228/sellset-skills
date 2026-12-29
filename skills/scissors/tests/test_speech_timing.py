"""Regression cases for Fish project clocks and visible caption frames."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / 'scripts'
sys.path.insert(0, str(SCRIPTS))
import speech_timing


class SpeechTiming(unittest.TestCase):
    def test_retimed_clips_use_absolute_speech_and_validate_the_source_clock(self):
        timing = dict(fps='30000/1001', frames=90, markers=dict(voice=30, answer=45))
        line = dict(id='price', start=1.001, end=2.002, sourceDuration=2.002, playbackRate=2,
                    segments=[dict(text='Цена', start=1.5015, end=2.002)])
        track = dict(fps=30000 / 1001, fpsInput=timing['fps'], projectFrames=90,
                     summary=dict(clipCount=1, overrunIds=[], overlapIds=[], missingTimingIds=[]))

        def render(**changes):
            return speech_timing.speech_frames([], timing, 0, fish={**track, **changes})

        for fields, markers in [({}, {}), (dict(startMarker='voice'), dict(voice=30)),
                                (dict(onsetMarker='answer', sourceOnset=1.001), dict(answer=45))]:
            with self.subTest(fields=fields):
                clip = {**line, **fields}
                track.update(lines=[clip], projectMarkers=markers)
                self.assertEqual(render()['speech'], [[45, 60]])
                with self.assertRaisesRegex(ValueError, 'playbackRate'):
                    render(lines=[dict(clip, playbackRate=1)])
        with self.assertRaisesRegex(ValueError, 'fps'):
            render(fps=29.97)
        with self.assertRaisesRegex(ValueError, 'sourceOnset'):
            render(lines=[dict(clip, sourceOnset=.95)])

    def test_check_visible_frames_after_splitting_at_the_final_reveal(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)

            def run(frames, end, *flags):
                (root / 'timing.json').write_text(json.dumps(
                    dict(fps='30000/1001', frames=frames, markers=dict(answer=1))), encoding='utf8')
                (root / 'words.json').write_text(json.dumps(dict(duration_ms=end, words=[
                    dict(text='Цена', start_ms=0, end_ms=30),
                    dict(text='пять', start_ms=60, end_ms=end)])), encoding='utf8')
                (root / 'draft.srt').write_text(
                    f'1\n00:00:00,000 --> 00:00:00,{end:03}\nЦена — пять.\n', encoding='utf8')
                return subprocess.run([sys.executable, '-I', '-X', 'utf8', str(SCRIPTS / 'speech_timing.py'),
                                       'words.json', '--captions', 'draft.srt', '--timing', 'timing.json',
                                       '--out', 'speech.json', '--srt-out', 'edit.srt', *flags],
                                      cwd=root, capture_output=True, encoding='utf8')

            # 66.733 ms rounds to 67 ms but frame 2 is outside a two-frame project.
            for flags in [('--protect', 'answer'), ('--require-highlights',)]:
                result = run(2, 67, *flags)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn('no visible', result.stderr)
                self.assertFalse((root / 'speech.json').exists())
                self.assertFalse((root / 'edit.srt').exists())
            result = run(3, 100, '--protect', 'answer', '--require-highlights')
            self.assertEqual(result.returncode, 0, result.stderr)
            pages = json.loads((root / 'speech.json').read_text(encoding='utf8'))['pages']
            self.assertEqual([(p['startMs'], p['endMs']) for p in pages], [(0, 60), (60, 100)])
            self.assertNotIn('пять', pages[0]['text'])
            self.assertIn('пять', pages[1]['text'])
            self.assertIn('00:00:00,060 --> 00:00:00,100', (root / 'edit.srt').read_text(encoding='utf8'))


if __name__ == '__main__':
    unittest.main()
