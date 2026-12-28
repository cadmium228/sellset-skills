"""Exercise the installed pair with real files, in temporary project directories."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import numpy as np
import soundfile as sf

MOTION = Path(__file__).resolve().parents[1]
SOUND = MOTION / 'scripts' / 'sound.py'


def run(*args, fails=False):
    proc = subprocess.run([sys.executable, '-I', '-X', 'utf8', *map(str, args)], capture_output=True, encoding='utf8')
    if bool(proc.returncode) != fails or 'Traceback' in proc.stderr:
        raise AssertionError(proc.stdout + proc.stderr)
    return proc.stderr if fails else proc.stdout


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False), encoding='utf8')


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


class Pair(unittest.TestCase):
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

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / 'Тест со звуком'
        self.src = self.root / 'src'
        self.src.mkdir(parents=True)
        self.plan = self.src / 'cues.json'
        self.timing = self.src / 'timing.json'
        self.track = self.src / 'sound-studio.json'
        self.cmd = (MOTION / 'scripts/sync.py', self.root)
        for path in (self.plan, self.timing):
            shutil.copyfile(MOTION / 'assets/sound-demo' / path.name, path)

    def test_edit(self):
        run(*self.cmd, '--recorded')
        v1 = read(self.track)
        old = self.root / 'public' / v1['src']
        self.assertTrue(old.is_file())
        initial = self.track.stat().st_mtime_ns
        run(*self.cmd)
        self.assertEqual(self.track.stat().st_mtime_ns, initial)
        data = read(self.timing)
        data['markers']['glass'] += 6
        write(self.timing, data)
        self.assertIn('out of date', run(*self.cmd, '--check', fails=True))
        run(*self.cmd)
        run(*self.cmd, '--check')
        v2 = read(self.track)
        self.assertTrue(v2['recorded'])
        self.assertNotEqual(v1['src'], v2['src'])
        self.assertTrue(old.is_file())
        first, second = (read(self.root / item['report'])['cues'] for item in (v1, v2))
        self.assertEqual([b['hit_sample']-a['hit_sample'] for a,b in zip(first, second)], [0,0,4800,0])
        data['markers'].pop('metal')
        write(self.timing, data)
        self.assertIn('Unknown marker', run(*self.cmd, fails=True))
        self.assertEqual(read(self.track), v2)

    def test_sync_rejects_an_independent_timeline_before_rendering(self):
        timing = read(self.timing)
        write(self.plan, dict(fps=30, frames=260, markers=dict(wood=42, glass=179),
                              speech=[['wood', 90]], cues=[dict(marker='glass', id='fs:406270')]))
        error = run(*self.cmd, '--check', fails=True)
        for detail in ('project fps', 'project frames', 'wood'):
            self.assertIn(detail, error)
        self.assertFalse(self.track.exists())
        self.assertEqual(read(self.timing), timing)

    def test_speech_and_takes(self):
        p = {'fps': '30000/1001', 'frames': 150, 'markers': {'coin': 61},
             'cues': [{'id':'plink:coin', 'take':'auto', 'frame':15},
                      {'id':'plink:coin', 'take':'auto', 'marker':'coin', 'offset_frames':-1},
                      {'id':'plink:coin', 'take':'auto', 'frame':110}]}
        tracks = []
        for i in range(2):
            write(self.plan, p)
            out = self.root / str(i)
            run(SOUND, 'render', self.plan, '--out', out)
            data = read(out / 'placements.json')
            self.assertEqual([r['take'] for r in data['cues']], [1,2,3])
            self.assertEqual(data['cues'][1]['hit_sample'], 96096)
            y, sr = sf.read(out / 'sfx.wav')
            self.assertEqual((sr, len(y)), (48000, 240240))
            tracks.append(y)
            p.update(speech=[[50,80],[55,90]], duck_db=-9)
        a,b = tracks
        self.assertTrue(np.array_equal(a[:60000], b[:60000]))
        self.assertTrue(np.array_equal(a[170000:], b[170000:]))
        self.assertAlmostEqual(20*np.log10(np.max(np.abs(b[96096:120000]))/np.max(np.abs(a[96096:120000]))), -9, places=3)

    def test_non_destructive_region(self):
        plan = {'fps':60, 'frames':90, 'cues':[
            {'frame':30,'id':'fs:400113','sync':'peak','region':[.285,.65]}]}
        write(self.plan, plan)
        out = self.root / 'trimmed'
        run(SOUND, 'render', self.plan, '--out', out, '--recorded')
        cue = read(out / 'placements.json')['cues'][0]
        self.assertEqual(cue['source_in'], 13680)
        self.assertEqual(cue['start_sample'] + cue['sync_sample'], 24000)
        y, sr = sf.read(out / 'sfx.wav')
        self.assertTrue(np.all(y[:cue['start_sample']] == 0))
        self.assertGreater(np.max(abs(y[23000:25000])), .01)
        self.assertGreater(sf.info(out / cue['file']).frames, cue['source_out'])
        plan['cues'][0]['region'] = [0, .2]
        write(self.plan, plan)
        self.assertIn('region', run(SOUND, 'render', self.plan, '--out', self.root / 'invalid', fails=True))

    def test_boundaries(self):
        p = {'fps':60, 'frames':12, 'cues':[{'frame':0,'id':'wyz:whoosh-fast-soft'},
                                         {'frame':11,'id':'plink:coin'}]}
        write(self.plan, p)
        out = self.root / 'trim'
        run(SOUND, 'render', self.plan, '--out', out)
        data = read(out / 'placements.json')['cues']
        self.assertGreater(data[0]['trim_front'], 0)
        self.assertGreater(data[1]['trim_tail'], 0)
        self.assertIn('already exists', run(SOUND, 'render', self.plan, '--out', out, fails=True))
        for update in [{'marker':'wood'}, {'frame':12}, {'frame':True}, {'offset_frames':1}]:
            write(self.plan, dict(p, cues=[dict(p['cues'][0], **update)]))
            run(SOUND, 'render', self.plan, '--out', self.root / 'error', fails=True)
            self.assertFalse((self.root / 'error').exists())


if __name__ == '__main__':
    unittest.main(verbosity=2)
