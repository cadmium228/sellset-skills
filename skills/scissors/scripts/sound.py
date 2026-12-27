"""Search the sound catalogue, download selected WAVs or render frame-synced effects."""
import argparse
import hashlib
import io
import json
import math
from pathlib import Path
import re
import subprocess
import tempfile
import sys

import numpy as np
import soundfile as sf

# Isolated mode excludes the script directory. Only add this installed skill's scripts.
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import field
from bank import catalog, get_bytes
from cue_timing import SR, duck, number, resolve


def load_bank(entry, take):
    if type(take) is not int or not 1 <= take <= len(entry['takes']):
        raise ValueError(f"Take {take} not found for {entry['id']}")
    item = entry['takes'][take - 1]
    data = get_bytes(entry, item)
    if entry['id'].startswith('fs:'):
        pcm = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-f', 'wav', '-i', 'pipe:0',
                              '-ar', str(SR), '-ac', '2', '-f', 'f32le', 'pipe:1'], input=data,
                             stdout=subprocess.PIPE, timeout=30, check=True).stdout
        y, sr = np.frombuffer(pcm, dtype='<f4').reshape(-1, 2), SR
    else:
        y, sr = sf.read(io.BytesIO(data), dtype='float32', always_2d=True)
    if sr != SR or abs(len(y) - item['samples']) > 2 or y.shape[1] not in (1, 2):
        raise ValueError('Invalid format for ' + item['path'])
    info = {k: entry[k] for k in ('id', 'title', 'category', 'source', 'proof', 'license', 'author', 'origin')}
    if 'asset' in entry:
        info['asset'] = entry['asset']
    return y, dict(info, take=take, member=item['path'], sha256=item['sha256'])


def load_external(base, entry):
    path = (base / entry['file']).resolve(strict=True)
    if not path.is_file() or path.suffix.lower() not in ('.mp3', '.wav', '.flac', '.ogg', '.m4a', '.aif', '.aiff', '.opus'):
        raise ValueError('Expected a local audio file')
    for key in ('source', 'license', 'author'):
        if not str(entry.get(key) or '').strip():
            raise ValueError('Specify ' + key + ' for ' + path.name)
    if str(entry['license']).lower().strip() in ('unknown', 'unverified', 'неизвестно', '?', 'free'):
        raise ValueError(f'Verify the terms of use for {path.name}')
    result = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-protocol_whitelist', 'file,pipe',
                             '-i', str(path), '-map', '0:a:0', '-t', '301', '-ac', '2', '-ar', str(SR),
                             '-f', 'f32le', 'pipe:1'], check=True, stdout=subprocess.PIPE, timeout=70)
    audio = np.frombuffer(result.stdout, dtype='<f4').reshape(-1, 2)
    if len(audio) > 300 * SR:
        raise ValueError('Trim long recordings to the desired excerpt first (up to 5 minutes)')
    info = {k: entry[k] for k in ('source', 'author', 'license', 'proof', 'origin', 'title') if k in entry}
    info.setdefault('origin', 'external')
    info.setdefault('title', path.name)
    with path.open('rb') as f:
        info['sha256'] = hashlib.file_digest(f, 'sha256').hexdigest()
    return audio, info


def anchor(y, category, sync, requested):
    level = np.max(np.abs(y), axis=1)
    peak = float(level.max())
    if requested is not None and not isinstance(requested, str):
        index = round(number(requested, 'sync', 0, len(y) / SR) * SR)
        mode = 'manual'
    elif requested is None and sync:
        index, mode = round(sync['at'] * SR), 'catalog/' + sync['meets']
    else:
        default = {'whoosh': 'peak', 'transition': 'peak', 'riser': 'end', 'ambience': 'start'}
        mode = requested or default.get(category, 'onset')
        if mode == 'peak':
            # Centre of the strongest 10 ms window, avoiding single-sample clicks.
            n = min(len(level), SR // 100)
            energy = np.cumsum(np.r_[0, level * level], dtype=np.float64)
            index = int(np.argmax(energy[n:] - energy[:-n])) + n // 2
        elif mode == 'onset':
            index = int(np.argmax(level >= peak * 10 ** (-30 / 20)))
        elif mode == 'end':
            index = len(level) - 1 - int(np.argmax(level[::-1] >= peak * .01))
        elif mode == 'start':
            index = 0
        else:
            raise ValueError('Invalid sync value')
    if not 0 <= index < len(y):
        raise ValueError('Sync point falls outside the audio clip')
    return index, mode


def save_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def prepare(bank, base, cue, out, used):
    if ('id' in cue) == ('file' in cue):
        raise ValueError('Specify exactly one source per cue, either id or file')
    if 'id' in cue:
        name, take = cue['id'], cue.get('take', 1)
        if name not in bank:
            hint = ' Add --online to use the extended catalog.' if str(name).startswith('fs:') else ''
            raise ValueError('Sound ' + str(name) + ' not found.' + hint)
        entry = bank[name]
        stem = name.replace(':', '-') + (f'-{take}' if len(entry['takes']) > 1 else '')
        y, info = load_bank(entry, take)
    else:
        entry = cue
        y, info = load_external(base, cue)
        stem = 'external-' + info['sha256'][:16]
    if not len(y) or not np.isfinite(y).all() or not y.any():
        raise ValueError('Silence or invalid samples in ' + stem)
    if not re.fullmatch(r'[A-Za-z0-9_-]+', stem):
        raise ValueError('Invalid identifier')
    offset, how = anchor(y, entry.get('category'), entry.get('sync') if 'id' in cue else None, cue.get('sync'))
    # Decode hot previews without clipping their transients when writing PCM.
    peak = float(np.abs(y).max())
    if peak > .999:
        y = y * (.999 / peak)
        info['decode_gain_db'] = 20 * math.log10(.999 / peak)
    filename = 'files/' + stem + '.wav'
    if filename not in used:
        sf.write(out / filename, y, SR, subtype='PCM_24')
        used[filename] = dict(info, samples=len(y), sync_sample=offset, sync_kind=how)
    return filename, y, offset, how


def credits(out, used):
    save_json(out / 'sources.json', used)
    lines = ['# Scissors — sound', '', 'WAV 48 kHz, PCM 24-bit', '']
    if any(info.get('id', '').startswith('fs:') for info in used.values()):
        lines.extend([field.NOTICE, ''])
    for name, info in used.items():
        lines += [f"- `{name}` — {info['title']} · {info['author']} · {info['license']} · {info['origin']}",
                  '  ' + info['source']]
        if info.get('proof'):
            lines.append('  ' + info['proof'])
    (out / 'CREDITS.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')


def render(bank, data, base, out, used, recorded=False):
    fps, frames, length, markers, speech, cues = resolve(data, base, bank, recorded)
    mix = np.zeros((length, 2), dtype=np.float32)
    placements = []
    for cue in cues:
        frame = cue['frame']
        hit = round(frame * SR / fps)
        filename, y, offset, how = prepare(bank, base, cue, out, used)
        db = number(cue.get('gain_db', -10), 'gain_db', -100, 24)
        pan = number(cue.get('pan', 0), 'pan', -1, 1)
        cut = {}
        if 'region' in cue:
            region = cue['region']
            if not isinstance(region, list) or len(region) != 2:
                raise ValueError('Specify region as a pair of times in seconds [start, end]')
            a, b = (round(SR * number(v, 'region', 0, len(y) / SR)) for v in region)
            if not a <= offset < b:
                raise ValueError(f'The sync point for {filename} must fall within region')
            cut = dict(source_in=a, source_out=b)
            y, offset = y[a:b], offset-a
            if not np.any(y):
                raise ValueError(f'The selected part of {filename} is silent')
        start = hit - offset
        left, right = max(0, -start), min(len(y), length - start)
        pos = max(0, start)
        audio = y[left:right] * (10 ** (db / 20))
        if left or cut:
            n = min(len(audio), 96, hit - pos)
            if n:
                audio[:n] *= np.linspace(0, 1, n)[:, None]
        if right < len(y) or cut:
            n = min(480, len(audio) - (hit - pos) - 1)
            if n:
                audio[-n:] *= np.linspace(1, 0, n)[:, None]
        active = duck(audio, pos, speech, cue['duck_db'])
        mix[pos:pos + len(audio)] += audio * np.array([min(1, 1 - pan), min(1, 1 + pan)], dtype=np.float32)
        meta = {key: cue[key] for key in ('marker', 'offset_frames', 'take') if key in cue}
        placements.append(dict(frame=frame, file=filename, hit_sample=hit, sync_sample=offset, sync_kind=how,
                               start_sample=start, trim_front=left, trim_tail=len(y) - right, gain_db=db, pan=pan,
                               duck_db=cue['duck_db'] if active else 0, **meta, **cut))
    peak = max(float(np.max(mix)), -float(np.min(mix)))
    if not peak:
        raise ValueError('Empty output. Check cue start and end times and panning')
    gain = min(1, 10 ** (-3 / 20) / peak)
    mix *= gain
    sf.write(out / 'sfx.wav', mix, SR, subtype='PCM_24')
    report = dict(fps=str(fps), frames=frames, markers=markers, sample_rate=SR, samples=length, bus_gain_db=20 * math.log10(gain),
                  peak_dbfs=20 * math.log10(peak * gain), cues=placements)
    save_json(out / 'placements.json', report)
    print(f"{len(placements)} SFX, {length / SR:.4f} s, {report['peak_dbfs']:.2f} dBFS sample peak")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest='command', required=True)
    query = argparse.ArgumentParser(add_help=False)
    query.add_argument('query')
    query.add_argument('--bank', choices=('bart', 'wyz', 'plink', 'fs'))
    query.add_argument('--online', action='store_true', help='Include the full FSD50K index; chosen files download on first use')
    query.add_argument('--recorded', action='store_true', help='Only documented recordings')
    query.add_argument('--voice', action='store_true', help='Prefer effects suited to dialogue')
    query.add_argument('--seconds', type=float, help='Prefer the closest duration')
    query.add_argument('--strict', action='store_true', help='Match every term')
    find = commands.add_parser('search', parents=[query], help='Find effects by Russian or English keywords')
    find.add_argument('--limit', type=int, default=5)
    find.add_argument('--details', action='store_true')
    preview = commands.add_parser('preview', parents=[query], help='Export a comparison reel with timestamps')
    preview.add_argument('--clip', type=float, default=2.5, help='Seconds per excerpt, maximum 12')
    preview.add_argument('--out', type=Path, required=True, help='New output folder')
    preview.add_argument('--limit', type=int, default=3)
    preview.set_defaults(details=False)
    get = commands.add_parser('get', help='Export one or more effects with credits')
    get.add_argument('ids', nargs='+')
    get.add_argument('--take', type=int, default=1)
    cut = commands.add_parser('render', help='Render effects from a JSON cue list')
    cut.add_argument('plan', type=Path)
    for command in (get, cut):
        command.add_argument('--out', type=Path, required=True, help='New output folder')
        command.add_argument('--online', action='store_true', help='Allow FSD50K entries beyond the 20 default recordings')
        command.add_argument('--recorded', action='store_true', help='Reject effects without recording provenance')
    args = p.parse_args()
    bank = catalog(args.online)
    if args.command in ('search', 'preview'):
        from finder import ranked
        if args.seconds is not None:
            number(args.seconds, 'seconds', .001, 3600)
        number(args.limit, 'limit', 1, 8 if args.command == 'preview' else 100)
        results = ranked(bank, args)
        if not results:
            print('No matches. Refine the query or try a different source.', file=sys.stderr)
            return 1
        if args.command == 'search':
            for row in results:
                print(json.dumps(row, ensure_ascii=False))
            return 0
        number(args.clip, 'clip', .1, 12)
    if args.command == 'render':
        data = json.loads(args.plan.read_text(encoding='utf-8-sig'))
    if args.recorded and args.command == 'get':
        for name in args.ids:
            if bank.get(name, {}).get('origin') != 'recording':
                raise ValueError('No verified live recording for ' + name)
    out = args.out.resolve()
    if out.exists():
        raise ValueError(f'Directory already exists. Choose a new name for {out}')
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as folder:
        temp = Path(folder)
        (temp / 'files').mkdir()
        used = {}
        if args.command == 'preview':
            from audition import audition
            audition(bank, args, temp, used, prepare, results)
        elif args.command == 'get':
            for name in args.ids:
                prepare(bank, Path.cwd(), {'id': name, 'take': args.take}, temp, used)
        else:
            render(bank, data, args.plan.resolve().parent, temp, used, args.recorded)
        credits(temp, used)
        temp.rename(out)
    print(out)
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError, ArithmeticError,
            sf.LibsndfileError, subprocess.SubprocessError) as exc:
        sys.exit('Scissors: ' + str(exc))
