"""Build the offline sound catalogue (metadata only) from the pinned inputs in references/sources.md."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
from zipfile import ZipFile

import numpy as np
import soundfile as sf

WYZ = '92780e7ab0cdfb557497a988089c47f46e8c7412'
BART = '3d83d987d658601d8a1269eb691622bdcd427335'
PLINK = 'v0.3.0'
RELEASE_SHA = 'bafbad93d4146fd8b657f2921700feee7c448c91ea761030dbbb91b66cde3b2f'
WYZ_BASE = f'https://raw.githubusercontent.com/wyzowl/sfx-kit/{WYZ}/'
BART_BASE = f'https://raw.githubusercontent.com/Barty-Bart/motion-graphics/{BART}/skills/sound-effects/sfx/'
PLINK_URL = f'https://github.com/maximilianfeix/plinkfx/releases/download/{PLINK}/plinkfx-wav-ogg.zip'


def check(ok, what):
    if not ok:
        raise ValueError(what)


def read(z, key):
    check(0 < z.getinfo(key).file_size <= 32 * 1024**2, key)
    return z.read(key)


def manifest(z, suffix, revision):
    key, = [k for k in z.namelist() if k.endswith('/' + suffix)]
    check(revision[:7] in key.split('/')[0], 'Wrong revision in ' + key)
    return key.rsplit('/', 1)[0] + '/', json.loads(read(z, key))


def wyzowl(z):
    base, data = manifest(z, 'sounds.json', WYZ)
    check(data['license'] == 'CC0-1.0', 'Wyzowl licence')
    for s in data['sounds']:
        raw = read(z, base + s['file'])
        check(hashlib.sha256(raw).hexdigest() == s['sha256'], s['id'])
        yield {
            'id': 'wyz:' + s['id'], 'category': s['category'], 'title': s['name'],
            'desc': s['description'], 'tags': s['tags'], 'use': s['use_for'], 'avoid': s['avoid_for'],
            'fits': s.get('fits_seconds'), 'voice_db': s['under_voiceover_db'], 'sync': s['sync'],
            'author': 'Wyzowl', 'origin': 'published-synthesis',
            'source': f'https://github.com/wyzowl/sfx-kit/blob/{WYZ}/' + s['file'],
            'proof': f'https://github.com/wyzowl/sfx-kit/blob/{WYZ}/LICENSE',
        }, [(s['file'], raw, {'url': WYZ_BASE + s['file']})]


def bart(z):
    base, data = manifest(z, 'skills/sound-effects/sfx/manifest.json', BART)
    root = f'https://github.com/Barty-Bart/motion-graphics/blob/{BART}/skills/sound-effects/sfx/'
    for s in data['default_kit'] + data['bundled']:
        if not s['bundled'] or s.get('license') != 'CC0 1.0':
            continue
        key = s['file']
        name = PurePosixPath(key).stem
        if key.startswith('kit/'):
            name = 'kit-' + name
        yield {
            'id': 'bart:' + name, 'category': s['category'],
            'title': s.get('title', name.replace('-', ' ')), 'desc': s.get('note', ''),
            'author': s.get('creator') or s['attribution'].split(' via ')[0].split(' (')[0],
            'source': s['source_url'], 'proof': root + 'manifest.json', 'asset': root + key,
            'origin': 'library',
        }, [(key, read(z, base + key), {'url': BART_BASE + key})]


def plinkfx(z, data):
    check(b'CC0 1.0' in read(z, 'LICENSE-SOUNDS.txt'), 'PlinkFX licence')
    for s in data['sounds']:
        keys = [f"{s['cat']}/{s['name']}-{n}.wav" for n in range(1, 5)]
        takes = []
        for key in keys:
            item = z.getinfo(key)
            check(item.compress_type == 8, 'PlinkFX member is not deflated: ' + key)
            takes.append((key, read(z, key), {'range': [item.header_offset, item.compress_size, item.file_size]}))
        yield {
            'id': 'plink:' + s['name'], 'category': s['cat'], 'title': s['name'].replace('-', ' '),
            'desc': s['desc'], 'author': 'Maximilian Feix (PlinkFX)', 'origin': 'published-synthesis',
            'source': f'https://github.com/maximilianfeix/plinkfx/releases/tag/{PLINK}',
            'proof': f'https://github.com/maximilianfeix/plinkfx/releases/download/{PLINK}/plinkfx-wav-ogg.zip#LICENSE-SOUNDS.txt',
            'archive': PLINK_URL,
        }, takes


def pack(catalog, rows):
    count = 0
    for entry, files in rows:
        name = entry['id']
        check(re.fullmatch(r'[a-z]+:[A-Za-z0-9_-]+', name) and name not in catalog, name)
        entry['license'] = 'CC0-1.0'
        entry['takes'] = []
        for key, audio, extra in files:
            check(re.fullmatch(r'[A-Za-z0-9_-]+(?:/[A-Za-z0-9_-]+)+\.(wav|ogg)', key), key)
            y, rate = sf.read(io.BytesIO(audio), dtype='float32', always_2d=True)
            check(rate == 48000 and y.shape[1] in (1, 2) and np.isfinite(y).all() and np.any(y), key)
            path = name.split(':')[0] + '/' + key
            entry['takes'].append(dict(path=path, samples=len(y), sha256=hashlib.sha256(audio).hexdigest(), **extra))
            count += 1
        catalog[name] = entry
    return count


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ['wyz_zip', 'bart_zip', 'plink_zip', 'plink_json', 'out']:
        p.add_argument(arg, type=Path)
    a = p.parse_args()
    check(hashlib.sha256(a.plink_zip.read_bytes()).hexdigest() == RELEASE_SHA, 'Unexpected PlinkFX release')
    catalog = {}
    with ZipFile(a.wyz_zip) as w, ZipFile(a.bart_zip) as b, ZipFile(a.plink_zip) as pl:
        rows = (wyzowl(w), bart(b), plinkfx(pl, json.loads(a.plink_json.read_bytes())))
        counts = [pack(catalog, source) for source in rows]
        check(counts == [320, 109, 1096] and len(catalog) == 703, counts)
        licenses = {
            'plinkfx.txt': read(pl, 'LICENSE-SOUNDS.txt'),
            'wyzowl.txt': read(w, next(k for k in w.namelist() if k.endswith('/LICENSE'))),
        }
    a.out.parent.mkdir(exist_ok=True, parents=True)
    (a.out.parent / 'licenses').mkdir(exist_ok=True)
    with gzip.open(a.out, 'xb') as stream:
        stream.write(json.dumps(catalog, ensure_ascii=False, separators=(',', ':')).encode())
    for name, data in licenses.items():
        (a.out.parent / 'licenses' / name).write_bytes(data)
    print(f'{len(catalog)} sounds, {sum(counts)} files, {a.out.stat().st_size / 2**10:.0f} KiB · {a.out}')


if __name__ == '__main__':
    main()
