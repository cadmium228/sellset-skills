"""Serve selected sound files from a local cache or from pinned upstream sources."""
import gzip
import hashlib
import json
import os
from pathlib import Path
import struct
import tempfile
import time
import urllib.error
import urllib.request
import zlib

import field

ASSETS = Path(__file__).resolve().parents[1] / 'assets'
CATALOG = ASSETS / 'catalog.json.gz'
MAX_MEMBER = 8_000_000
TIMEOUT = 60


def cache_dir():
    raw = os.environ.get('SCISSORS_CACHE')
    if raw:
        return Path(raw).expanduser()
    if os.name == 'nt':
        base = os.environ.get('LOCALAPPDATA') or Path.home() / 'AppData' / 'Local'
        return Path(base) / 'scissors' / 'cache'
    return Path(os.environ.get('XDG_CACHE_HOME') or Path.home() / '.cache') / 'scissors'


def cache_path(sha256):
    return cache_dir() / 'sounds' / sha256[:2] / sha256


def cached(sha256):
    return cache_path(sha256).is_file()


def catalog(online=False):
    with gzip.open(CATALOG, 'rb') as stream:
        bank = json.load(stream)
    for key, entry in field.index().items():
        if key not in bank and (online or entry.get('origin') == 'recording'):
            bank[key] = entry
    return bank


def _request(url, headers=None):
    request = urllib.request.Request(url, headers={'User-Agent': 'scissors-sound/1', **(headers or {})})
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        return response.status, response.read()


def _download(url, headers, check, what):
    error = None
    for attempt in range(3):
        try:
            status, raw = _request(url, headers)
            if check(status, raw):
                return raw
            error = f'unexpected response {status}, {len(raw)} bytes'
        except urllib.error.HTTPError as exc:
            error = exc
            if exc.code in (400, 401, 403, 404, 410):
                break
        except OSError as exc:
            error = exc
        if attempt < 2:
            time.sleep(1 + attempt)
    raise ValueError(f'Could not download {what}: {error}')


def fetch(url, path):
    return _download(url, None, lambda status, raw: status == 200, path)


def fetch_member(url, pos, size, expanded, name, what):
    if not (0 < size <= MAX_MEMBER and 0 < expanded <= MAX_MEMBER):
        raise ValueError('Recording size is outside the SFX range')
    count = size + 512
    raw = _download(url, {'Range': f'bytes={pos}-{pos + count - 1}'},
                    lambda status, body: status == 206 and len(body) == count, what)
    # One local ZIP header, its filename/extra fields, and the raw deflate stream.
    if raw[:4] != b'PK\x03\x04' or struct.unpack_from('<H', raw, 8)[0] != 8:
        raise ValueError('Unknown archive format for ' + what)
    name_len, extra = struct.unpack_from('<HH', raw, 26)
    start = 30 + name_len + extra
    if start > 512 or raw[30:30 + name_len] != name.encode():
        raise ValueError('Archive contents have changed: ' + what)
    try:
        data = zlib.decompressobj(-15).decompress(raw[start:start + size], expanded + 1)
    except zlib.error as exc:
        raise ValueError('Could not extract ' + what) from exc
    if len(data) != expanded:
        raise ValueError('Incorrect size for ' + what)
    return data


def get_bytes(entry, item):
    sha = item['sha256']
    path = cache_path(sha)
    if path.is_file():
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() == sha:
            return data
    if entry['id'].startswith('fs:'):
        data = field.fetch(entry)
    elif 'range' in item:
        data = fetch_member(entry['archive'], *item['range'], item['path'].partition('/')[2], item['path'])
    else:
        data = fetch(item['url'], item['path'])
    if hashlib.sha256(data).hexdigest() != sha:
        raise ValueError('Corrupt file: ' + item['path'])
    if not path.parent.exists():
        path.parent.mkdir(parents=True)
    fd, temp = tempfile.mkstemp(dir=path.parent, prefix='.tmp-')
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
        os.replace(temp, path)
    except BaseException:
        Path(temp).unlink(missing_ok=True)
        raise
    return data
