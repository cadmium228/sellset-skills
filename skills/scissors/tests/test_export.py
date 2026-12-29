"""Guard the previous export, including when a late verification step fails."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import export
import probe


class SafeExport(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.src = Path(temp.name) / 'source.mp4'
        self.out = Path(temp.name) / 'final.mp4'
        self.src.write_bytes(b'original')
        self.out.write_bytes(b'approved')
        self.args = argparse.Namespace(src=self.src, out=self.out, preset='shorts', size='160x90',
                                       fps=None, loudnorm=False, track=None, overwrite=False)

    def test_refuse_destination_and_source_alias(self):
        with self.assertRaisesRegex(ValueError, 'already exists'):
            export.export(self.args)
        self.args.overwrite = True
        self.args.out = self.src
        with self.assertRaisesRegex(ValueError, 'different files'):
            export.export(self.args)
        self.assertEqual(self.src.read_bytes(), b'original')
        self.assertEqual(self.out.read_bytes(), b'approved')

    def test_missing_measurement_does_not_replace_previous_export(self):
        self.args.overwrite = True

        def encode(cmd, **kwargs):
            Path(cmd[-1]).write_bytes(b'new video')

        with patch.object(export, 'probe', return_value=({}, 1)), \
                patch.object(export.subprocess, 'run', side_effect=encode), \
                patch.object(export, 'audio_log', return_value='no measurements\n'), \
                self.assertRaisesRegex(ValueError, 'EBU R128'):
            export.export(self.args)
        self.assertEqual(self.out.read_bytes(), b'approved')

    def test_anamorphic_source_fits_square_pixels_at_exact_requested_rate(self):
        source = self.src.with_name('wide.mp4')
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-f', 'lavfi', '-i',
                        'color=c=white:s=160x90:r=30:d=1,setsar=2/1', '-c:v', 'libx264', str(source)],
                       check=True)
        result = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(ROOT / 'scripts/export.py'),
                                 str(source), str(self.out), '--preset', 'shorts', '--size', '160x90',
                                 '--fps', '30000/1001', '--overwrite'], capture_output=True, encoding='utf8')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        video = probe.probe(str(self.out))['streams'][0]
        self.assertEqual(probe.display_size(video), (160, 90))
        self.assertEqual(video['sample_aspect_ratio'], '1:1')
        self.assertEqual(video['avg_frame_rate'], '30000/1001')
        # The white 32:9 picture occupies half the height, with dark padding above and below.
        pixels = subprocess.check_output(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(self.out),
                                          '-frames:v', '1', '-pix_fmt', 'gray', '-f', 'rawvideo', '-'])
        rows = pixels[80::160]
        self.assertLess(max(rows[0], rows[-1]), 30)
        self.assertIn(sum(value > 220 for value in rows), (44, 46))

    def test_invalid_size_or_rate_is_not_silently_ignored(self):
        self.args.overwrite = True
        with patch.object(export, 'probe') as read:
            for size, fps in [('161x90', None), ('-1x90', None), ('160x90', 0),
                              ('160x90', '30/0'), ('160x90', 'nan')]:
                self.args.size, self.args.fps = size, fps
                with self.subTest(size=size, fps=fps), self.assertRaises(ValueError):
                    export.export(self.args)
            read.assert_not_called()
        self.assertEqual(self.out.read_bytes(), b'approved')

    def test_mismatched_video_metadata_preserves_approved_export(self):
        self.args.overwrite, self.args.fps = True, '30000/1001'
        video = dict(codec_type='video', width=160, height=90, sample_aspect_ratio='1:1',
                     avg_frame_rate='30000/1001')
        for changed in [dict(width=158), dict(sample_aspect_ratio='2:1'), dict(avg_frame_rate='2997/100')]:
            info = dict(streams=[{**video, **changed}])
            with self.subTest(changed=changed), patch.object(export, 'probe', return_value=(info, 0)), \
                    patch.object(export.subprocess, 'run'), self.assertRaisesRegex(ValueError, 'Expected'):
                export.export(self.args)
            self.assertEqual(self.out.read_bytes(), b'approved')

    def test_selectable_tracks_and_failed_subtitle_export_preserve_approved_file(self):
        clip = self.src.with_name('silent.mp4')
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-f', 'lavfi', '-i', 'color=s=160x90:d=2',
                        '-c:v', 'libx264', str(clip)], check=True)
        ru = self.src.with_name('речь.srt')
        en = self.src.with_name('speech.vtt')
        ru.write_text('1\n00:00:00,240 --> 00:00:01,040\nПервая\nстрока\n\n'
                      '2\n00:00:01,100 --> 00:00:01,900\nВторая\n', encoding='utf8')
        en.write_text('WEBVTT\n\n00:00.400 --> 00:01.800\nHello!\n', encoding='utf8')
        self.args.src, self.args.overwrite = clip, True
        self.args.subtitle_file, self.args.subtitle_language = [ru, en], ['rus', 'eng']
        export.export(self.args)
        summary = probe.summary(str(self.out))
        self.assertIn('s:0 mov_text rus', summary)
        self.assertIn('s:1 mov_text eng', summary)
        approved = self.out.read_bytes()
        self.args.src, self.args.out = self.out, self.src
        self.args.subtitle_file, self.args.subtitle_language = [], []
        self.args.subtitle = [2]
        with self.assertRaisesRegex(ValueError, 'No input subtitle'):
            export.export(self.args)
        self.assertEqual(self.src.read_bytes(), b'original')
        self.args.subtitle = [1]
        export.export(self.args)
        self.assertIn('s:0 mov_text eng', probe.summary(str(self.src)))
        self.assertNotIn('s:1 ', probe.summary(str(self.src)))
        self.assertEqual(self.out.read_bytes(), approved)

    def test_incorrect_output_subtitle_text_blocks_publication(self):
        self.args.overwrite = True
        self.args.subtitle = [0]
        info = dict(streams=[dict(codec_type='video', duration='2'),
                             dict(codec_type='subtitle', codec_name='mov_text', tags={'language': 'rus'})])
        with patch.object(export, 'probe', return_value=(info, 0)), \
                patch.object(export, 'extract_pages', side_effect=[[(0, 500, 'Да')], [(0, 500, 'Нет')]]), \
                patch.object(export.subprocess, 'run'), self.assertRaisesRegex(ValueError, 'cue 1 changed'):
            export.export(self.args)
        self.assertEqual(self.out.read_bytes(), b'approved')

    def test_select_track_for_review_and_both_normalization_passes(self):
        video = self.src.with_name('two tracks.mp4')
        stem = self.src.with_name('stem.wav')
        subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-f', 'lavfi', '-i',
                        'anoisesrc=d=2:r=48000:seed=13:amplitude=0.15', '-ac', '2', str(stem)], check=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-f', 'lavfi', '-i', 'color=s=160x90:d=2',
                        '-f', 'lavfi', '-i', 'anullsrc=r=48000:d=2', '-i', str(stem),
                        '-map', '0:v', '-map', '1:a', '-map', '2:a', '-c:v', 'libx264', '-c:a', 'aac',
                        str(video)], check=True)
        placements = video.with_suffix('.placements.json')
        placements.write_text(json.dumps(dict(fps=25, frames=50, samples=96000, sample_rate=48000,
                                              cues=[dict(file=stem.name, frame=25, hit_sample=48000,
                                                         start_sample=48000, sync_sample=0)])), encoding='utf8')
        review = [sys.executable, '-I', '-X', 'utf8', str(ROOT / 'scripts/review.py')]
        subprocess.run([*review, str(video), '--track', '1', '--require-audio', '--stem', str(stem),
                        '--placements', str(placements)], check=True)
        report = json.loads(video.with_suffix('.review.json').read_text(encoding='utf8'))
        self.assertEqual((report['audio']['track'], report['audio']['stream_index']), (1, 2))
        self.assertEqual(report['audio_matches'][0]['status'], 'ok')
        self.args.src, self.args.overwrite, self.args.loudnorm = video, True, True
        self.args.track = 2
        with self.assertRaisesRegex(ValueError, 'No input audio track'):
            export.export(self.args)
        self.assertEqual(self.out.read_bytes(), b'approved')
        self.args.track = 1
        export.export(self.args)
        subprocess.run([*review, str(self.out), '--require-audio'], check=True, capture_output=True)
        result = json.loads(self.out.with_suffix('.review.json').read_text(encoding='utf8'))
        self.assertEqual(result['audio']['track'], 0)
        self.assertAlmostEqual(result['audio']['integrated_lufs'], -14, delta=1)


if __name__ == '__main__':
    unittest.main()
