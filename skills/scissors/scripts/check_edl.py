"""Validate a local straight-cut edit list, optionally against project markers."""
import argparse
from fractions import Fraction
import json
import math
from pathlib import Path
import subprocess
import sys


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def probe(path):
    if not path.is_file():
        raise ValueError(f'Local media file missing: {path}')
    result = subprocess.run([
        'ffprobe', '-v', 'error', '-protocol_whitelist', 'file', '-show_streams',
        '-show_format', '-of', 'json', str(path),
    ], stdout=subprocess.PIPE, check=True)
    info = json.loads(result.stdout)
    video = next((s for s in info['streams'] if s['codec_type'] == 'video'
                  and not s.get('disposition', {}).get('attached_pic')), None)
    audio = [s for s in info['streams'] if s['codec_type'] == 'audio']
    if not video and not audio:
        raise ValueError(f'No playable streams: {path}')
    return info['format'], video, audio


def media_end(fmt, stream):
    origin = Fraction(fmt.get('start_time', '0'))
    if stream.get('duration') not in (None, 'N/A'):
        return Fraction(stream.get('start_time', origin)) - origin + Fraction(stream['duration'])
    if fmt.get('duration') in (None, 'N/A'):
        raise ValueError('Unknown source duration')
    return Fraction(fmt['duration'])


def check(edl, timing=None):
    rows = read_json(edl)
    if not isinstance(rows, list) or not rows:
        raise ValueError('Expected a nonempty array of source selections')
    if timing:
        plan = read_json(timing)
        if not isinstance(plan, dict) or not isinstance(plan.get('markers'), dict):
            raise ValueError('Expected a timing object with markers')
        markers, frames = plan['markers'], plan.get('frames')
        fps = Fraction(str(plan.get('fps')))
        if not 0 < fps <= 1000 or type(frames) is not int or frames <= 0:
            raise ValueError('Invalid timing fps or frames')
    cache, seen, clips = {}, set(), []
    total = Fraction(0)
    for i, row in enumerate(rows, 1):
        if not isinstance(row, dict):
            raise ValueError(f'Clip {i}: expected an object')
        marker, src = row.get('marker'), row.get('src')
        if not isinstance(marker, str) or not marker.strip() or marker in seen:
            raise ValueError(f'Clip {i}: missing or duplicate marker {marker!r}')
        seen.add(marker)
        if not isinstance(src, str) or not src.strip():
            raise ValueError(f'Clip {i}: expected a local src path')
        if row.get('transition', 'cut') != 'cut':
            raise ValueError(f'Clip {i}: only straight cuts can be checked')
        values = row.get('in'), row.get('out'), row.get('speed', 1)
        if any(type(n) not in (int, float) or not math.isfinite(n) for n in values):
            raise ValueError(f'Clip {i}: use finite numbers for in, out and speed')
        start, end, speed = (Fraction(str(n)) for n in values)
        if not 0 <= start < end or speed <= 0:
            raise ValueError(f'Clip {i}: expected 0 <= in < out and speed > 0')
        source = (edl.parent / src).resolve()
        if source not in cache:
            cache[source] = probe(source)
        fmt, video, audio = cache[source]
        track = row.get('track', 0)
        if audio or 'track' in row:
            if type(track) is not int or not 0 <= track < len(audio):
                raise ValueError(f'Clip {i}: audio track {track!r} not available')
        sound = audio[track] if audio else None
        for stream in (video, sound):
            if stream:
                limit = media_end(fmt, stream)
                if end > limit:
                    raise ValueError(f"Clip {i}: out exceeds {stream['codec_type']} end {float(limit):.6f}s")
        previous = total
        total += (end - start) / speed
        if timing:
            frame = markers.get(marker)
            if type(frame) is not int or not 0 <= frame < frames:
                raise ValueError(f'Clip {i}: missing or invalid marker {marker!r} in timing')
            if i == 1:
                anchor = frame
            expected = anchor + round(previous * fps)
            finish = anchor + round(total * fps)
            if frame != expected:
                raise ValueError(f'Clip {i}: {marker} starts at {frame}, expected {expected}')
            if not frame < finish <= frames:
                raise ValueError(f'Clip {i}: zero frames or beyond the project end')
        clips.append((source, start, end, speed, video, sound))
    return clips, total


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('edl', type=Path)
    parser.add_argument('--timing', type=Path, help='Check cumulative cuts starting at the first marker')
    args = parser.parse_args()
    clips, total = check(args.edl, args.timing)
    print(f'{len(clips)} selections, {float(total):.6f}s. Checked source bounds'
          + (' and project alignment.' if args.timing else '. Project alignment unchecked.'))


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError, ZeroDivisionError, OverflowError) as exc:
        sys.exit(f'EDL: {exc}')
