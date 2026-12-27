"""Search and download CC0 3D models from Poly Haven with provenance.

usage:
  python -I -X utf8 models.py search "chair" [--limit 8] [--json]
  python -I -X utf8 models.py get ArmChair_01 --out public/models/armchair [--res 2k]
                                                  [--format gltf] [--max-mb 150]

Downloads only from api.polyhaven.com and dl.polyhaven.org over HTTPS, verifies
MD5 from Poly Haven metadata, records SHA-256 in manifest.json and refuses path
traversal or a non-empty output folder. Nothing downloaded is executed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlparse
from urllib.request import Request, urlopen

API_ROOT = 'https://api.polyhaven.com'
ALLOWED_API_HOSTS = {'api.polyhaven.com'}
ALLOWED_DOWNLOAD_HOSTS = {'dl.polyhaven.org'}
FORMATS = ('gltf', 'fbx', 'blend')
RESOLUTIONS = ('1k', '2k', '4k')
ASSET_ID_RE = re.compile(r'^[A-Za-z0-9_-]{1,80}$')
SAFE_PART_RE = re.compile(r'^[A-Za-z0-9._+-]+$')
ALLOWED_EXTENSIONS = {
    '.gltf', '.glb', '.bin', '.fbx', '.blend', '.jpg', '.jpeg', '.png', '.webp',
    '.exr', '.hdr', '.ktx2', '.tga', '.bmp', '.tif', '.tiff',
}
USER_AGENT = 'scissors-skill/1.1 (local short-video tool)'


def request_raw(url: str, timeout: float, limit: int) -> bytes:
    parsed = urlparse(url)
    host = parsed.hostname or ''
    if parsed.scheme != 'https':
        raise ValueError('Разрешён только HTTPS')
    if host not in ALLOWED_API_HOSTS and host not in ALLOWED_DOWNLOAD_HOSTS:
        raise ValueError('Недопустимый домен: ' + host)
    request = Request(url, headers={'User-Agent': USER_AGENT, 'Accept': '*/*'})
    try:
        with urlopen(request, timeout=timeout) as response:
            raw = response.read(limit + 1)
    except HTTPError as exc:
        raise RuntimeError(f'HTTP {exc.code} для {host}') from exc
    except (URLError, TimeoutError, OSError) as exc:
        raise RuntimeError(f'Нет доступа к {host}: {exc}') from exc
    if len(raw) > limit:
        raise RuntimeError(f'Ответ больше лимита {limit} байт')
    return raw


def fetch_json(url: str, timeout: float = 30.0):
    host = urlparse(url).hostname or ''
    if host not in ALLOWED_API_HOSTS:
        raise ValueError('Недопустимый API-домен: ' + host)
    raw = request_raw(url, timeout, 8_000_000)
    try:
        return json.loads(raw.decode('utf-8'))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise RuntimeError('API вернул некорректный JSON') from exc


def normalize(text: str) -> str:
    return re.sub(r'\s+', ' ', re.sub(r'[^\w\s-]', ' ', str(text).lower())).strip()


def search_assets(assets: dict, query: str, limit: int = 8) -> list[dict]:
    tokens = [token for token in normalize(query).split() if token]
    if not tokens:
        return []
    rows = []
    for asset_id, meta in assets.items():
        if not isinstance(meta, dict):
            continue
        name = str(meta.get('name') or asset_id)
        tags = [str(item) for item in (meta.get('tags') or [])]
        categories = [str(item) for item in (meta.get('categories') or [])]
        hay_name = normalize(asset_id + ' ' + name)
        hay_tags = normalize(' '.join(tags + categories + [str(meta.get('category') or '')]))
        hay_desc = normalize(meta.get('description') or '')
        score = 0
        for token in tokens:
            if token in hay_name:
                score += 4
            elif token in hay_tags:
                score += 2
            elif token in hay_desc:
                score += 1
        if score:
            rows.append((score, str(name).lower(), asset_id, meta))
    rows.sort(key=lambda item: (-item[0], item[1], item[2]))
    result = []
    for score, _, asset_id, meta in rows[:limit]:
        authors = meta.get('authors')
        if isinstance(authors, dict):
            authors = sorted(str(key) for key in authors)
        result.append({
            'id': asset_id,
            'name': meta.get('name') or asset_id,
            'categories': meta.get('categories') or [],
            'tags': (meta.get('tags') or [])[:12],
            'polycount': meta.get('polycount'),
            'dimensions_mm': meta.get('dimensions'),
            'authors': authors or [],
            'license': 'CC0 1.0 (Poly Haven)',
            'source': f'https://polyhaven.com/a/{asset_id}',
            'score': score,
        })
    return result


def safe_relative_path(name: str) -> str:
    if not isinstance(name, str) or not name or '\\' in name or name.startswith('/'):
        raise ValueError(f'Небезопасный путь в модели: {name!r}')
    raw_parts = name.split('/')
    if any(part in ('', '.', '..') for part in raw_parts):
        raise ValueError(f'Небезопасный путь в модели: {name!r}')
    path = PurePosixPath(name)
    for part in path.parts:
        if not SAFE_PART_RE.fullmatch(part):
            raise ValueError(f'Недопустимое имя файла в модели: {part!r}')
    if path.suffix.lower() not in ALLOWED_EXTENSIONS:
        raise ValueError(f'Недопустимый тип файла в модели: {name!r}')
    return path.as_posix()


def check_download_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme != 'https' or (parsed.hostname or '') not in ALLOWED_DOWNLOAD_HOSTS:
        raise ValueError('Ссылка на файл должна вести на dl.polyhaven.org по HTTPS')


def select_variant(files: dict, fmt: str, resolution: str) -> tuple[dict, dict[str, dict]]:
    if fmt not in FORMATS:
        raise ValueError('Формат должен быть одним из: ' + ', '.join(FORMATS))
    if resolution not in RESOLUTIONS:
        raise ValueError('Разрешение должно быть одним из: ' + ', '.join(RESOLUTIONS))
    try:
        entry = files[fmt][resolution][fmt]
    except (KeyError, TypeError) as exc:
        raise ValueError(f'У модели нет варианта {fmt}/{resolution}') from exc
    if not isinstance(entry, dict) or not isinstance(entry.get('url'), str):
        raise ValueError('API не вернул ссылку на файл модели')
    check_download_url(entry['url'])
    includes = entry.get('include') or {}
    if not isinstance(includes, dict):
        raise ValueError('Поле include должно быть объектом')
    for name, info in includes.items():
        safe_relative_path(name)
        if not isinstance(info, dict) or not isinstance(info.get('url'), str):
            raise ValueError(f'Некорректная запись include: {name}')
        check_download_url(info['url'])
    return entry, includes


def download_file(url: str, destination: Path, expected_md5: str | None, timeout: float, max_bytes: int) -> tuple[int, str]:
    destination.parent.mkdir(parents=True, exist_ok=True)
    digest_md5 = hashlib.md5()
    digest_sha = hashlib.sha256()
    total = 0
    fd, temporary = tempfile.mkstemp(prefix='.part-', dir=destination.parent)
    temp_path = Path(temporary)
    try:
        with open(fd, 'wb') as sink, urlopen(Request(url, headers={'User-Agent': USER_AGENT}), timeout=timeout) as response:
            while True:
                chunk = response.read(64 * 1024)
                if not chunk:
                    break
                total += len(chunk)
                if total > max_bytes:
                    raise RuntimeError('Файл превышает лимит загрузки')
                digest_md5.update(chunk)
                digest_sha.update(chunk)
                sink.write(chunk)
        if expected_md5 and digest_md5.hexdigest().lower() != str(expected_md5).lower():
            raise RuntimeError(f'MD5 не совпадает для {destination.name}')
        temp_path.replace(destination)
    except Exception:
        temp_path.unlink(missing_ok=True)
        raise
    return total, digest_sha.hexdigest()


def fetch_model(asset_id: str, out: Path, resolution: str = '2k', fmt: str = 'gltf',
                max_mb: float = 150.0, timeout: float = 30.0) -> dict:
    if not isinstance(asset_id, str) or not ASSET_ID_RE.fullmatch(asset_id):
        raise ValueError('Некорректный id модели')
    if max_mb <= 0:
        raise ValueError('max-mb должен быть > 0')
    files = fetch_json(f'{API_ROOT}/files/{asset_id}', timeout)
    if not isinstance(files, dict):
        raise ValueError('API вернул неожиданный ответ')
    main, includes = select_variant(files, fmt, resolution)
    main_name = PurePosixPath(urlparse(main['url']).path).name
    main_name = safe_relative_path(main_name)
    plan = [(main_name, main)]
    seen = {main_name}
    for name, info in includes.items():
        rel = safe_relative_path(name)
        if rel in seen:
            raise ValueError(f'Дублирующийся путь в модели: {rel}')
        seen.add(rel)
        plan.append((rel, info))
    limit_bytes = int(max_mb * 1024 * 1024)
    declared = 0
    for name, info in plan:
        size = info.get('size')
        if isinstance(size, (int, float)) and not isinstance(size, bool):
            declared += int(size)
        if name == main_name and not isinstance(size, (int, float)):
            pass
    if declared > limit_bytes:
        raise ValueError(f'Модель с текстурами весит около {declared / 2**20:.1f} МБ — больше лимита {max_mb:g} МБ')

    target = out.resolve()
    if target.exists() and (not target.is_dir() or any(target.iterdir())):
        raise ValueError('Выбери новую или пустую папку: существующие файлы не перезаписываются')
    target.mkdir(parents=True, exist_ok=True)
    downloaded = []
    remaining = limit_bytes
    try:
        for rel, info in plan:
            size = info.get('size')
            if isinstance(size, (int, float)) and not isinstance(size, bool):
                size = int(size)
            else:
                size = None
            cap = remaining if size is None else min(remaining, size + 1024 * 1024)
            if cap <= 0:
                raise ValueError('Превышен общий лимит загрузки')
            got, sha256 = download_file(info['url'], target / rel, info.get('md5'), timeout, cap)
            remaining -= got
            if remaining < 0:
                raise ValueError('Превышен общий лимит загрузки')
            downloaded.append({
                'path': rel, 'bytes': got, 'sha256': sha256,
                'source_url': info['url'], 'source_md5': info.get('md5'),
            })
    except Exception:
        # Папка была новой или пустой: не оставляем полускачанную модель для повторного запуска.
        shutil.rmtree(target, ignore_errors=True)
        raise
    manifest = {
        'asset_id': asset_id,
        'source': f'https://polyhaven.com/a/{asset_id}',
        'license': 'CC0 1.0 Universal (Poly Haven)',
        'format': fmt,
        'resolution': resolution,
        'main_file': main_name,
        'files': downloaded,
        'total_bytes': sum(row['bytes'] for row in downloaded),
        'downloaded_at': datetime.now(timezone.utc).isoformat(timespec='seconds'),
    }
    (target / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    search = commands.add_parser('search', help='Find CC0 models by English keywords')
    search.add_argument('query')
    search.add_argument('--limit', type=int, default=8)
    search.add_argument('--json', action='store_true', dest='as_json')
    get = commands.add_parser('get', help='Download one model with textures and manifest')
    get.add_argument('asset_id')
    get.add_argument('--out', type=Path, required=True)
    get.add_argument('--res', choices=RESOLUTIONS, default='2k')
    get.add_argument('--format', choices=FORMATS, default='gltf')
    get.add_argument('--max-mb', type=float, default=150.0)
    get.add_argument('--timeout', type=float, default=30.0)
    args = parser.parse_args()

    try:
        if args.command == 'search':
            if args.limit <= 0:
                parser.error('--limit должен быть > 0')
            assets = fetch_json(f'{API_ROOT}/assets?t=models', 30.0)
            if not isinstance(assets, dict):
                raise RuntimeError('API вернул неожиданный список моделей')
            rows = search_assets(assets, args.query, args.limit)
            if args.as_json:
                print(json.dumps(rows, ensure_ascii=False, indent=2))
            elif not rows:
                print('Ничего не найдено. Попробуй английские слова: chair, lamp, laptop, plant.', file=sys.stderr)
                return 1
            else:
                for row in rows:
                    print(f"{row['id']}  |  {row['name']}  |  {row['polycount'] or '?'} tris  |  "
                          f"{', '.join(row['tags'][:6])}")
            return 0
        manifest = fetch_model(args.asset_id, args.out, args.res, args.format, args.max_mb, args.timeout)
        out = args.out.resolve()
        print(f"Модель {manifest['asset_id']} ({manifest['format']}/{manifest['resolution']}), "
              f"{manifest['total_bytes'] / 2**20:.2f} МБ, файлов {len(manifest['files'])}")
        print(out / manifest['main_file'])
        return 0
    except (RuntimeError, ValueError, OSError) as exc:
        print('Scissors models:', exc, file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
