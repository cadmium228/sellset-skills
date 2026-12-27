"""Select CC0 audio from the FSD50K release without downloading the multi-GB set."""
import argparse
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import re
import struct
import subprocess
from zipfile import ZipFile
import zlib

REPO = 'owoevan-dev/sfx-skill'
RELEASE = f'https://github.com/{REPO}/releases/tag/v0.1.3'
INDEX_SHA = '3911bb1cd0c39305afc721ab028dea018d0cd18fa3edd7da33ebbe6f010c3b6e'
PARTS = (783507902, 783518323, 783529905)
ASSETS = Path(__file__).resolve().parents[1] / 'assets'
INDEX = ASSETS / 'field.json.gz'
# Only this hand-picked foley subset receives the recording tag automatically.
FOLEY = {
    '213180': 'camera shutter click', '168258': 'step footstep wood',
    '250390': 'keyboard typing', '398897': 'paper rustle', '389806': 'paper tear',
    '389798': 'wood door knock', '391951': 'coin drop wood', '393457': 'zipper',
    '395920': 'door close', '400113': 'coin metal drop', '401719': 'rain thunder',
    '404477': 'glass clink', '404829': 'water splash', '405632': 'step footstep ice',
    '406197': 'metal door close', '406270': 'wood impact', '406271': 'wood impact',
    '406285': 'wood spoon drop', '406399': 'paper', '414260': 'clock wind up',
}
NOTICE = ('FSD50K — E. Fonseca, X. Favory, J. Pons, F. Font, X. Serra (MTG, Universitat Pompeu Fabra). '
          'https://doi.org/10.5281/zenodo.4060432 · metadata subset adapted via ' + RELEASE +
          ' · CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ · selected audio CC0 1.0.')


def read_range(part, pos, count):
    env = dict(os.environ, GH_HOST='github.com', GH_REPO='github.com/' + REPO, GH_PROMPT_DISABLED='1')
    cmd = ['gh', 'api', f'repos/{REPO}/releases/assets/{PARTS[part]}',
           '-H', 'Accept: application/octet-stream', '-H', f'Range: bytes={pos}-{pos + count - 1}']
    for _ in range(3):
        try:
            result = subprocess.run(cmd, capture_output=True, env=env, timeout=35)
        except subprocess.TimeoutExpired:
            continue
        if result.returncode == 0 and len(result.stdout) == count:
            return result.stdout
        if b'HTTP 4' in result.stderr:
            break
    raise ValueError('Cannot access the FSD50K clip. Check gh auth status and your network connection or choose a local file.')


def fetch(entry):
    part, pos, size, expanded = entry['range']
    if not (0 < size <= 8_000_000 and 0 < expanded <= 8_000_000):
        raise ValueError('Recording size is outside the SFX range')
    # One local ZIP header, its filename/extra fields, and the raw deflate stream.
    raw = read_range(part, pos, size + 512)
    if raw[:4] != b'PK\x03\x04' or struct.unpack_from('<H', raw, 8)[0] != 8:
        raise ValueError('Unknown FSD50K archive format')
    name_len, extra = struct.unpack_from('<HH', raw, 26)
    start = 30 + name_len + extra
    if raw[30:30+name_len].decode() != entry['takes'][0]['path'] or start > 512:
        raise ValueError('Archive contents have changed')
    try:
        data = zlib.decompressobj(-15).decompress(raw[start:start+size], expanded + 1)
    except zlib.error as exc:
        raise ValueError('Could not extract the FSD50K clip') from exc
    if len(data) != expanded or hashlib.sha256(data).hexdigest() != entry['takes'][0]['sha256']:
        raise ValueError('FSD50K checksum mismatch')
    return data


def index():
    with gzip.open(INDEX, 'rb') as stream:
        return json.load(stream)


def build(path):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != INDEX_SHA:
        raise ValueError('Use the original fsd50k-cc0-index.json from ' + RELEASE)
    source = json.loads(data)
    ranges = {}
    # ZipFile offsets are relative to the supplied buffer, including missing leading bytes.
    for part, meta in enumerate(source['parts']):
        n = 512 * 1024
        pos = meta['bytes'] - n
        with ZipFile(io.BytesIO(read_range(part, pos, n))) as z:
            for item in z.infolist():
                if item.compress_type == 8 and item.file_size <= 8_000_000:
                    ranges[item.filename] = [part, pos + item.header_offset, item.compress_size, item.file_size]
    entries = {}
    for e in source['files']:
        if e['licence'] != 'CC0-1.0' or e.get('screen') or e['path'] not in ranges:
            continue
        key = e['file']
        if not re.fullmatch(r'\d+', key) or e['page'] != f'https://freesound.org/s/{key}/':
            continue
        raw_tags = e.get('tags', []) + e.get('labels', []) + FOLEY.get(key, '').split()
        entry = {
            'id': 'fs:' + key, 'category': 'foley', 'title': e['title'], 'desc': '',
            'author': e.get('author') or e['page'], 'source': e['page'], 'license': e['licence'],
            'proof': RELEASE, 'origin': 'recording' if key in FOLEY else 'library',
            'tags': sorted(set(raw_tags)), 'range': ranges[e['path']],
            'takes': [{'path': e['path'], 'samples': round(48000 * e['seconds']), 'sha256': e['sha256']}],
        }
        entries[entry['id']] = entry
    if not all('fs:' + k in entries for k in FOLEY):
        raise ValueError('Not enough recordings for the local collection')
    with gzip.open(INDEX, 'xb') as stream:
        stream.write(json.dumps(entries, ensure_ascii=False, separators=(',', ':')).encode())
    print(f'{len(entries)} records · {INDEX}')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build', type=Path)
    args = p.parse_args()
    if args.build:
        build(args.build)
