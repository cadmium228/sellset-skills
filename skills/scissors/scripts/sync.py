"""Synchronize one project-local SFX stem with Remotion without replacing previous versions."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

if __name__ == '__main__':
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_plan import sound_alignment

SKILL = Path(__file__).resolve().parents[1]
SOUND = SKILL / 'scripts' / 'sound.py'
TAG = 'motion-studio/sync-1'
# Projects created before the English translation use this SoundLayer.tsx.
PRE_TRANSLATION_SHA256 = '55d3a53682bacee8b96bc643c8f357b1e6ca18d72beab8f1fbbc1c79152f2e3c'


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def inputs(plan, recorded):
    cues = read(plan)
    project_path = plan.parent / 'timing.json'
    timing_path = (plan.parent / cues['timing']).resolve() if 'timing' in cues else None
    timing = read(timing_path) if timing_path else cues
    names = [cue['marker'] for cue in cues['cues'] if 'marker' in cue]
    if 'speech_file' in cues:
        from speech_timing import linked_speech
        spans, voice_markers = linked_speech(cues, plan.parent, timing)
        cues = {**cues, 'speech': spans}
        # A fresh caption revision can have a different filename but identical ducking.
        del cues['speech_file']
        names.extend(voice_markers)
    names += [v for pair in cues.get('speech', []) for v in pair if isinstance(v, str)]
    markers = timing.get('markers', {})
    selected = {name: markers.get(name) for name in names}
    # Compare before the cache lookup. A changed project can make a cached inline plan stale.
    if project_path.is_file() and timing_path != project_path.resolve():
        issues = sound_alignment(read(project_path), timing, names)
        if issues:
            raise ValueError('SoundLayer: ' + '. '.join(issues) + '. Reference the project timing.json in cues.json.')
    files = {cue['file'] for cue in cues['cues'] if 'file' in cue}
    sources = {name: sha(plan.parent / name) for name in files}
    return digest([cues, timing['fps'], timing['frames'], selected, sources, recorded])


def sync(folder, *, check=False, recorded=False, online=False, sound=SOUND):
    project = folder.resolve(strict=True)
    src, public = project / 'src', project / 'public'
    plan = src / 'cues.json'
    pointer, component = src / 'sound-studio.json', src / 'SoundLayer.tsx'
    template = SKILL / 'assets' / component.name
    if component.exists():
        current = component.read_bytes().replace(b'\r\n', b'\n')
        current = current.replace(b'motion-studio/scripts/sync.py', b'scissors/scripts/sync.py')
        expected = template.read_bytes().replace(b'\r\n', b'\n')
        if current != expected and hashlib.sha256(current).hexdigest() != PRE_TRANSLATION_SHA256:
            raise ValueError(f'{component.name} was edited manually. Save your changes under a different name.')
    previous = read(pointer) if pointer.exists() else {}
    if pointer.exists() and (not isinstance(previous, dict) or previous.get('generator') != TAG):
        raise ValueError(f'File {pointer} already exists and was left unchanged.')
    # A rerun keeps an existing strict recording policy, even without the flag.
    recorded = recorded or previous.get('recorded', False)
    signature = inputs(plan, recorded)
    if previous.get('signature') == signature and component.exists():
        stem = public / previous['src']
        report = project / previous['report']
        if (stem.is_file() and report.is_file() and sha(stem) == previous['sha256'] and
                sha(report) == previous['report_sha256']):
            print('Audio is up to date.', stem, report, sep='\n')
            return previous
    if check:
        raise ValueError('Track is missing, modified, or out of date. Run sync.py without --check.')
    if not sound.is_file():
        raise ValueError('Use --sound to specify the path to scripts/sound.py in Scissors')
    versions = project / 'out' / 'sound'
    versions.mkdir(parents=True, exist_ok=True)
    # Keep source audio and attribution outside public. Only the final stem goes to Remotion.
    with tempfile.TemporaryDirectory(dir=versions) as tmp:
        temp = Path(tmp) / 'build'
        cmd = [sys.executable, '-I', '-X', 'utf8', str(sound), 'render', str(plan), '--out', str(temp)]
        if online:
            cmd.append('--online')
        if recorded:
            cmd.append('--recorded')
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
        data = read(temp / 'placements.json')
        if inputs(plan, recorded) != signature:
            raise ValueError('The project changed during the build. Run the sync again.')
        checksum = sha(temp / 'sfx.wav')
        version = versions / (signature[:12] + '-' + checksum[:12])
        if version.exists():
            for f in temp.rglob('*'):
                if f.is_file() and sha(f) != sha(version / f.relative_to(temp)):
                    raise ValueError(f'Local files for version {version} have changed. Save them separately.')
        else:
            temp.rename(version)
    report = version / 'placements.json'
    stem = public / 'sfx' / (checksum[:20] + '.wav')
    stem.parent.mkdir(parents=True, exist_ok=True)
    if stem.exists() and sha(stem) != checksum:
        raise ValueError(f'Track {stem} has changed. The original file was left untouched.')
    if not stem.exists():
        with tempfile.TemporaryDirectory(dir=stem.parent) as tmp:
            staged = Path(tmp) / stem.name
            shutil.copyfile(version / 'sfx.wav', staged)
            staged.rename(stem)
    from fractions import Fraction
    track = dict(generator=TAG, src=stem.relative_to(public).as_posix(), sha256=checksum,
                 signature=signature, frames=data['frames'], fps=float(Fraction(data['fps'])),
                 markers=data['markers'], recorded=recorded, report=report.relative_to(project).as_posix(),
                 report_sha256=sha(report))
    if not component.exists():
        shutil.copyfile(template, component)
    with tempfile.TemporaryDirectory(dir=src) as tmp:
        staged = Path(tmp) / pointer.name
        staged.write_text(json.dumps(track, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
        os.replace(staged, pointer)
    print(f"Track contains {len(data['cues'])} cues. Rendered WAV and report", stem, report, sep='\n')
    return track


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project', type=Path, nargs='?', default=Path.cwd())
    parser.add_argument('--sound', type=Path, default=SOUND)
    parser.add_argument('--check', action='store_true', help='Only check the current build, without writing files')
    parser.add_argument('--recorded', action='store_true', help='Require documented recordings')
    parser.add_argument('--online', action='store_true', help='Allow chosen remote Freesound files')
    args = parser.parse_args()
    try:
        sync(args.project, check=args.check, recorded=args.recorded, online=args.online, sound=args.sound)
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        sys.exit('Scissors: ' + ('audio build failed' if isinstance(exc, subprocess.CalledProcessError) else str(exc)))
