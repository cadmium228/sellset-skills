import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SCRIPT = SKILL / 'scripts' / 'check_plan.py'
TEMPLATE = (SKILL / 'assets' / 'hook-plan.md').read_text(encoding='utf-8')


def filled_plan() -> str:
    text = TEMPLATE.replace('- [ ] ', '- [x] ')

    def replace(match):
        content = match.group(1).strip()
        return match.group(0) if content.lower() == 'x' else 'filled in'

    return re.sub(r'\[([^\]\n]+)\]', replace, text)


TIMING = {
    'width': 1080, 'height': 1920, 'fps': 30, 'frames': 690,
    'markers': {'hook': 0, 'proof': 45, 'development': 150, 'payoff': 520, 'end': 600},
}
CUES = {
    'timing': 'timing.json',
    'speech': [[0, 'development'], [100, 145]],
    'cues': [
        {'marker': 'hook', 'id': 'bart:kit-click', 'gain_db': -10},
        {'marker': 'development', 'id': 'wyz:click-button-soft', 'gain_db': -8},
        {'marker': 'payoff', 'file': 'hit.wav', 'gain_db': -5},
    ],
}


class CheckPlanTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix='scissors-test-'))
        self.src = self.root / 'src'
        self.src.mkdir()
        self.addCleanup(shutil.rmtree, self.root, True)

    def write(self, name: str, value):
        path = self.src / name
        if isinstance(value, str):
            path.write_text(value, encoding='utf-8')
        else:
            path.write_text(json.dumps(value, ensure_ascii=False), encoding='utf-8')

    def run_script(self, *args):
        result = subprocess.run(
            [sys.executable, '-I', '-X', 'utf8', str(SCRIPT), str(self.root), *args],
            capture_output=True, text=True, encoding='utf-8',
        )
        return result.returncode, result.stdout + result.stderr

    def test_filled_project_passes_strict(self):
        self.write('hook-plan.md', filled_plan())
        self.write('timing.json', TIMING)
        self.write('cues.json', CUES)
        code, output = self.run_script('--strict')
        self.assertEqual(code, 0, output)
        self.assertIn('Plan and timing are consistent', output)

    def test_template_with_placeholders_fails(self):
        self.write('hook-plan.md', TEMPLATE)
        self.write('timing.json', TIMING)
        code, output = self.run_script()
        self.assertEqual(code, 1, output)
        self.assertIn('unfilled placeholder', output)
        self.assertIn('unchecked item', output)

    def test_bad_markers_fail(self):
        self.write('hook-plan.md', filled_plan())
        self.write('timing.json', {
            'width': 1080, 'height': 1920, 'fps': 30, 'frames': 690,
            'markers': {'hook': 5, 'proof': 300, 'development': 100, 'payoff': 50, 'end': 900},
        })
        code, output = self.run_script()
        self.assertEqual(code, 1, output)
        self.assertIn('hook starts at frame 5', output)
        self.assertIn('must precede payoff', output)
        self.assertIn('outside the timeline', output)
        self.assertNotIn('missing from timing.json', output)

    def test_bad_cues_fail(self):
        self.write('hook-plan.md', filled_plan())
        self.write('timing.json', TIMING)
        self.write('cues.json', {
            'timing': 'timing.json',
            'speech': [[0, 'nope'], [150, 20]],
            'cues': [
                {'marker': 'nope', 'id': 'x', 'gain_db': -5},
                {'frame': 700, 'id': 'x'},
            ],
        })
        code, output = self.run_script()
        self.assertEqual(code, 1, output)
        self.assertIn('unknown marker “nope”', output)
        self.assertIn('frame 700 is outside the timeline', output)
        self.assertIn('expected 0 ≤ start < end', output)

    def test_humor_without_optional_markers_passes(self):
        plan = filled_plan()
        for marker in ('proof', 'development'):
            plan = '\n'.join(
                line for line in plan.splitlines() if not line.startswith(f'| `{marker}` |')
            )
        self.write('hook-plan.md', plan)
        self.write('timing.json', {
            'width': 1080, 'height': 1920, 'fps': 30, 'frames': 540,
            'markers': {'hook': 0, 'development': 60, 'payoff': 390, 'end': 480},
        })
        code, output = self.run_script('--strict')
        self.assertEqual(code, 0, output)

    def test_standalone_cues_without_dimensions_pass(self):
        self.write('hook-plan.md', filled_plan())
        self.write('timing.json', TIMING)
        self.write('cues.json', {
            'fps': '30000/1001', 'frames': 180,
            'cues': [{'frame': 10, 'id': 'x'}],
        })
        code, output = self.run_script('--strict')
        self.assertEqual(code, 0, output)

    def test_final_beat_can_resolve_the_story_but_cannot_precede_it(self):
        self.write('hook-plan.md', filled_plan())
        timing = {**TIMING, 'markers': {**TIMING['markers'], 'end': 520}}
        self.write('timing.json', timing)
        code, output = self.run_script('--strict')
        self.assertEqual(code, 0, output)
        timing['markers']['end'] = 519
        self.write('timing.json', timing)
        code, output = self.run_script('--strict')
        self.assertEqual(code, 1, output)
        self.assertIn('cannot come after end', output)

    def test_linked_audio_checks_only_referenced_markers_and_project_rate(self):
        self.write('hook-plan.md', filled_plan())
        self.write('timing.json', TIMING)
        self.write('SoundLayer.tsx', '// project component')
        audio = dict(fps='30000/1001', frames=680, markers=dict(proof=42, payoff=520),
                     speech=[['proof', 180]], cues=[dict(marker='payoff', id='x')])
        self.write('cues.json', audio)
        code, output = self.run_script('--strict')
        self.assertEqual(code, 1, output)
        for detail in ('project fps', 'project frames', 'proof'):
            self.assertIn(detail, output)
        audio.update(fps='30/1', frames=690, markers=dict(proof=45, payoff=520, end=590))
        self.write('cues.json', audio)
        code, output = self.run_script('--strict')
        self.assertEqual(code, 0, output)

    def test_strict_promotes_warnings(self):
        self.write('hook-plan.md', filled_plan())
        self.write('timing.json', {
            'width': 1080, 'height': 1920, 'fps': 30, 'frames': 600,
            'markers': {'hook': 12, 'proof': 45, 'development': 150, 'payoff': 520, 'end': 520},
        })
        code, output = self.run_script()
        self.assertEqual(code, 0, output)
        self.assertIn('Warning:', output)
        code, output = self.run_script('--strict')
        self.assertEqual(code, 1, output)
        self.assertIn('In --strict mode', output)


if __name__ == '__main__':
    unittest.main()
