"""Build a compact, read-only brief of a project for a video overview.

usage: python -I -X utf8 project_brief.py ROOT [--out out/project-brief.json]
                                                [--max-files 200] [--readme-chars 8000]

Reads only safe metadata and README, lists media files, and skips secrets, VCS,
caches and build directories. Never modifies ROOT.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

SKIP_DIRS = {
    '.git', '.hg', '.svn', 'node_modules', '.venv', 'venv', 'env', '__pycache__',
    '.next', '.nuxt', '.svelte-kit', '.cache', '.turbo', '.parcel-cache',
    'dist', 'build', 'target', 'coverage', '.pytest_cache', '.mypy_cache',
    '.idea', '.vscode', '.ssh', '.aws', '.gnupg', '.kube', '.docker',
}
MEDIA = {
    'image': {'.png', '.jpg', '.jpeg', '.webp', '.gif', '.bmp', '.avif', '.svg'},
    'video': {'.mp4', '.mov', '.webm', '.mkv', '.avi', '.m4v'},
    'audio': {'.mp3', '.wav', '.m4a', '.aac', '.flac', '.ogg', '.opus'},
}
SECRET_NAME = re.compile(
    r'(^\.env(?:\.|$)|\.(?:pem|key|p12|pfx)$|^id_(?:rsa|dsa|ecdsa|ed25519)|'
    r'(?:^|[._-])(?:secret|credential|password|passwd|token)s?(?:[._-]|$)|history$)',
    re.I,
)
TEXT_SUFFIXES = {
    '.md', '.txt', '.rst', '.json', '.toml', '.yaml', '.yml', '.py', '.ts', '.tsx',
    '.js', '.jsx', '.css', '.html', '.vue', '.svelte', '.go', '.rs', '.java', '.rb',
}


SECRET_DIRS = {'.ssh', '.aws', '.gnupg', '.kube', '.docker'}
SAFE_EXAMPLES = {'.env.example', '.env.sample', '.env.template'}


def is_secret(relative: Path) -> bool:
    if any(part in SECRET_DIRS for part in relative.parts):
        return True
    name = relative.name.lower()
    if name in SAFE_EXAMPLES:
        return False
    return bool(SECRET_NAME.search(name))


def read_safe(path: Path, limit: int) -> str:
    try:
        with path.open('rb') as stream:
            raw = stream.read(limit + 1)
        text = raw.decode('utf-8-sig', errors='replace')
    except OSError:
        return ''
    if len(text) > limit:
        text = text[:limit].rstrip() + '\n…'
    return text


def project_metadata(root: Path, files: list[str]) -> tuple[dict, str]:
    meta: dict = {}
    detected: list[str] = []
    package = root / 'package.json'
    if package.is_file():
        try:
            data = json.loads(read_safe(package, 200_000))
        except json.JSONDecodeError:
            data = {}
        if isinstance(data, dict):
            for key in ('name', 'description', 'version'):
                if isinstance(data.get(key), str):
                    meta[key] = data[key]
            if isinstance(data.get('keywords'), list):
                meta['keywords'] = [str(item) for item in data['keywords'][:20]]
            if isinstance(data.get('scripts'), dict):
                meta['scripts'] = sorted(str(name) for name in data['scripts'])[:40]
            deps = set()
            for key in ('dependencies', 'devDependencies', 'peerDependencies'):
                if isinstance(data.get(key), dict):
                    deps.update(str(name) for name in data[key])
            meta['dependencies'] = sorted(deps)[:80]
            frameworks = {
                'next': 'Next.js', 'react': 'React', 'vue': 'Vue', 'nuxt': 'Nuxt', 'svelte': 'Svelte',
                'vite': 'Vite', 'astro': 'Astro', 'remotion': 'Remotion', 'three': 'Three.js',
                'express': 'Express', 'fastify': 'Fastify', 'electron': 'Electron', 'phaser': 'Phaser',
            }
            detected.extend(label for key, label in frameworks.items() if key in deps)
    pyproject = root / 'pyproject.toml'
    if pyproject.is_file():
        try:
            import tomllib
            data = tomllib.loads(read_safe(pyproject, 200_000))
            project = data.get('project') if isinstance(data.get('project'), dict) else {}
            for key in ('name', 'description', 'version'):
                if isinstance(project.get(key), str) and key not in meta:
                    meta[key] = project[key]
            if not meta.get('keywords') and isinstance(project.get('keywords'), list):
                meta['keywords'] = [str(item) for item in project['keywords'][:20]]
            if isinstance(project.get('dependencies'), list):
                meta.setdefault('dependencies', [])
                for item in project['dependencies'][:60]:
                    name = re.split(r'[<>=!~;\s\[]', str(item), maxsplit=1)[0]
                    if name and name not in meta['dependencies']:
                        meta['dependencies'].append(name)
                meta['dependencies'] = meta['dependencies'][:80]
        except (ImportError, ValueError, OSError):
            pass
    languages = {'python': '.py', 'typescript': '.ts', 'tsx': '.tsx', 'javascript': '.js', 'jsx': '.jsx',
                 'go': '.go', 'rust': '.rs', 'java': '.java', 'ruby': '.rb', 'css': '.css',
                 'html': '.html', 'vue': '.vue', 'svelte': '.svelte'}
    counts = {}
    for name, suffix in languages.items():
        count = sum(1 for item in files if item.lower().endswith(suffix))
        if count:
            counts[name] = count
    if counts:
        meta['code_files'] = counts
    if (root / 'requirements.txt').is_file():
        detected.append('Python')
    if (root / 'pyproject.toml').is_file():
        detected.append('Python')
    if (root / 'go.mod').is_file():
        detected.append('Go')
    if (root / 'Cargo.toml').is_file():
        detected.append('Rust')
    if (root / 'Dockerfile').is_file() or (root / 'docker-compose.yml').is_file():
        detected.append('Docker')
    if not meta.get('name'):
        meta['name'] = root.name
    return meta, ', '.join(dict.fromkeys(detected))


def brief(root: Path, max_files: int, readme_chars: int) -> dict:
    files: list[str] = []
    media: dict[str, list[dict]] = {'image': [], 'video': [], 'audio': []}
    media_limits = {'image': 120, 'video': 80, 'audio': 50}
    truncated = False
    skipped_secrets = 0

    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        current = Path(dirpath)
        kept = []
        for name in sorted(dirnames):
            child = current / name
            if name in SKIP_DIRS or child.is_symlink():
                continue
            kept.append(name)
        dirnames[:] = kept
        for name in sorted(filenames):
            path = current / name
            if path.is_symlink():
                continue
            relative = path.relative_to(root)
            if is_secret(relative):
                skipped_secrets += 1
                continue
            relative_text = relative.as_posix()
            if len(files) < max_files:
                files.append(relative_text)
            else:
                truncated = True
            suffix = path.suffix.lower()
            for kind, suffixes in MEDIA.items():
                if suffix in suffixes:
                    if len(media[kind]) < media_limits[kind]:
                        try:
                            size = path.stat().st_size
                        except OSError:
                            size = 0
                        media[kind].append({'path': relative_text, 'bytes': size})
                    else:
                        truncated = True
                    break

    meta, detected = project_metadata(root, files)
    readme_path = None
    for candidate in sorted(root.iterdir(), key=lambda p: p.name.lower()):
        if candidate.is_file() and candidate.name.lower().startswith('readme'):
            readme_path = candidate
            break
    readme = read_safe(readme_path, readme_chars) if readme_path else ''
    docs = [item for item in files if item.lower().endswith(('.md', '.rst', '.txt'))][:40]
    screenshots = [
        item['path'] for item in media['image']
        if re.search(r'screen|shot|preview|cover|thumb|demo|ui', item['path'], re.I)
    ][:40]
    top_level = sorted(
        entry.name for entry in root.iterdir()
        if not is_secret(Path(entry.name)) and entry.name not in SKIP_DIRS
    )[:60]
    return {
        'root': str(root),
        'detected': detected,
        'project': meta,
        'top_level': top_level,
        'readme_file': readme_path.name if readme_path else None,
        'readme_excerpt': readme,
        'docs': docs,
        'screenshots': screenshots,
        'media': media,
        'files': files,
        'truncated': truncated,
        'skipped_secret_like_files': skipped_secrets,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--out', type=Path, help='Write JSON to this file instead of stdout')
    parser.add_argument('--max-files', type=int, default=200)
    parser.add_argument('--readme-chars', type=int, default=8000)
    args = parser.parse_args()
    root = args.root.resolve()
    if not root.is_dir():
        parser.exit(2, f'Scissors: project directory not found: {root}\n')
    if args.max_files <= 0 or args.readme_chars < 0:
        parser.error('Expected --max-files > 0 and --readme-chars >= 0')
    data = brief(root, args.max_files, args.readme_chars)
    payload = json.dumps(data, ensure_ascii=False, indent=2) + '\n'
    if args.out:
        out = args.out.resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(payload, encoding='utf-8')
        print(out)
    else:
        sys.stdout.write(payload)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
