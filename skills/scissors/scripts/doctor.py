"""Inventory local Scissors dependencies without installing, importing ML libraries or downloading files."""
import argparse
import importlib.util
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
GROUPS = ('media', 'review', 'speech', 'sound', 'beats', 'remotion', 'blender')


def inventory():
    rows = {name: {} for name in GROUPS}

    def record(group, name, available, note):
        rows[group][name] = dict(found=bool(available), detail=str(note))

    def command(group, name):
        path = shutil.which(name)
        record(group, name, path, path or 'missing from PATH')

    def package(group, name):
        spec = importlib.util.find_spec(name)
        record(group, name, spec, (spec.origin or 'found') if spec else 'missing from this Python')

    for name in ('ffmpeg', 'ffprobe'):
        command('media', name)
    package('review', 'PIL')
    for mod in ('numpy', 'soundfile'):
        package('sound', mod)
    for mod in ('numpy', 'soundfile', 'librosa'):
        package('beats', mod)
    record('speech', 'Python 3.11+', sys.version_info >= (3, 11), sys.version.split()[0])
    for mod in ('torch', 'torchaudio', 'sentencepiece', 'numpy', 'tqdm', 'soundfile'):
        package('speech', mod)
    import gigaam_captions as asr
    record('speech', 'cached GigaAM code', (asr.LIB / 'gigaam' / '__init__.py').is_file(), asr.LIB)
    record('speech', 'cached weights', asr.MODEL.is_file(), asr.MODEL)
    for name in ('node', 'npm'):
        command('remotion', name)
    try:
        import project
        record('blender', 'executable', project.blender.is_file(), project.blender)
        engine = project.engine
        modules = engine / 'node_modules'
        for name in ('package.json', 'package-lock.json', 'tsconfig.json'):
            record('remotion', name, (engine / name).is_file(), engine / name)
        wanted = project.config['version']
        for name in project.REMOTION_PACKAGES:
            path = modules / name / 'package.json'
            try:
                have = json.loads(path.read_text(encoding='utf-8-sig')).get('version')
            except (OSError, ValueError, AttributeError):
                have = None
            record('remotion', name, have == wanted, f'{have or "missing"}, expected {wanted}')
        bins = project.render_browsers()
        record('remotion', 'render browser', len(bins) == 1, bins[0] if len(bins) == 1 else f'{len(bins)} matches')
    except (ValueError, TypeError, KeyError, OSError) as exc:
        for group in ('blender', 'remotion'):
            record(group, 'project configuration', False, exc)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--require', nargs='+', choices=GROUPS,
                        help='Exit 1 for missing dependencies in these workflows. Media tools are always required.')
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args()
    items = inventory()
    missing = {g: [k for k, entry in entries.items() if not entry['found']] for g, entries in items.items()}
    required = {'media', *(args.require or ())}
    failed = sorted(g for g in required if missing[g])
    if args.json:
        print(json.dumps(dict(python=sys.executable, inventory=items, missing=missing,
                              required=sorted(required), failed=failed), ensure_ascii=False, indent=2))
    else:
        print(f'Python {sys.version.split()[0]} | {sys.executable}')
        for group in GROUPS:
            print(f'{group} ({"required" if group in required else "optional"}): '
                  + ('missing or mismatched' if missing[group] else 'found'))
            for name in missing[group]:
                print(f"  {name}: {items[group][name]['detail']}")
        print('Presence only. Imports, cache integrity and actual rendering are unchecked.')
    return int(bool(failed))


if __name__ == '__main__':
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(ROOT / 'scripts'))
    sys.exit(main())
