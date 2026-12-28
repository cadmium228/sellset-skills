"""Create an independent Remotion project with a pinned npm installation and the local render browser."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess

SKILL = Path(__file__).resolve().parents[1]
runtime = SKILL / 'assets' / 'runtime'
manifest = json.loads((runtime / 'package.json').read_text(encoding='utf-8'))
config = {'version': manifest['dependencies']['remotion'], 'parallelFrames': 2}
local = SKILL / 'local.json'
if local.is_file():
    config.update(json.loads(local.read_text(encoding='utf-8-sig')))
engine = Path(os.environ.get('MOTIONLAB_HOME') or config.get('remotionHome') or runtime).resolve()
blender = Path(os.environ.get('BLENDER_EXE') or config.get('blender') or shutil.which('blender') or 'blender')
REMOTION_PACKAGES = ('remotion', '@remotion/cli', '@remotion/studio', '@remotion/renderer',
                     '@remotion/fonts', '@remotion/media')


def render_browsers():
    return list((engine / 'node_modules/.remotion/chrome-headless-shell').glob('*/win64/*/chrome-headless-shell.exe'))


def check(*, flat=False):
    for name in ['node', 'npm', 'ffmpeg', 'ffprobe']:
        if not shutil.which(name):
            raise SystemExit(f'Missing {name} on PATH')
    active = engine / 'node_modules'
    for name in REMOTION_PACKAGES:
        path = active / name / 'package.json'
        if not path.is_file() or json.loads(path.read_text(encoding='utf-8'))['version'] != config['version']:
            raise SystemExit(f'Check {path} and restore the pinned packages with npm ci')
    if not flat:
        if not blender.is_file():
            raise SystemExit('Set BLENDER_EXE to blender.exe, or use --flat for 2D projects.')
        print(subprocess.check_output([str(blender), '--version'], text=True, errors='replace').splitlines()[0])
    print(f"Remotion {config['version']}\n{engine}")
    bins = render_browsers()
    if len(bins) != 1:
        raise SystemExit('Expected one pinned browser. In MotionLab run: npx --no-install remotion browser ensure')
    print('Browser:', bins[0])
    return bins[0]


def create(folder, example, browser):
    target = folder.resolve()
    if target.exists() and (not target.is_dir() or any(target.iterdir())):
        raise SystemExit('Choose a new or empty directory. Existing files will not be overwritten.')
    target.mkdir(parents=True, exist_ok=True)
    for name in ['package.json', 'package-lock.json', 'tsconfig.json']:
        shutil.copyfile(engine / name, target / name)
    assets = SKILL / 'assets' / 'example'
    if example:
        shutil.copytree(assets, target, dirs_exist_ok=True, ignore=shutil.ignore_patterns('__pycache__'))
    else:
        (target / 'src').mkdir()
        shutil.copytree(assets / 'public' / 'fonts', target / 'public' / 'fonts')
        shutil.copyfile(assets / 'tracks.py', target / 'tracks.py')
    shutil.copyfile(SKILL / 'assets' / 'zoom.ts', target / 'src' / 'zoom.ts')
    shutil.copyfile(SKILL / 'assets' / 'Open-Studio.cmd', target / 'Open-Studio.cmd')
    (target / 'out').mkdir(exist_ok=True)
    (target / '.gitignore').write_text('node_modules/\nout/\nwork/.scissors/\n*.blend1\n__pycache__/\n', encoding='utf-8')
    (target / 'remotion.config.ts').write_text(
        "import {Config} from '@remotion/cli/config';\nimport {existsSync} from 'node:fs';\n"
        f"const localBrowser = {json.dumps(browser.as_posix())};\n"
        "if (existsSync(localBrowser)) Config.setBrowserExecutable(localBrowser);\n"
        f"Config.setConcurrency({int(config['parallelFrames'])});\n", encoding='utf-8')
    print('Installing pinned dependencies in', target, flush=True)
    subprocess.run([shutil.which('npm'), 'ci', '--no-audit', '--no-fund', '--ignore-scripts', '--prefer-offline'],
                   cwd=target, check=True)
    print('Created', target)
    return target


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('folder', nargs='?', type=Path, help='New project directory. Without a path, just check the installation.')
    modes = cli.add_mutually_exclusive_group()
    modes.add_argument('--example', action='store_true', help='Include the soil cross-section test, not a general-purpose theme.')
    modes.add_argument('--flat', action='store_true', help='Skip Blender for a standalone 2D edit.')
    modes.add_argument('--sound-demo', action='store_true', help='Include the 2D marker and sound example.')
    args = cli.parse_args()
    browser = check(flat=args.flat or args.sound_demo)
    if args.folder:
        target = create(args.folder, args.example, browser)
        if args.sound_demo:
            shutil.copytree(SKILL / 'assets' / 'sound-demo', target / 'src', dirs_exist_ok=True)
            import sys
            subprocess.run([sys.executable, '-I', '-X', 'utf8', str(SKILL / 'scripts/sync.py'),
                            str(target), '--recorded'], check=True)
