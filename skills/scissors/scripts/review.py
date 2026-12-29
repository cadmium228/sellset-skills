"""Check an export and save a contact sheet and a compact review report."""
import argparse
import io
import json
import math
import re
import subprocess
import sys
from contextlib import ExitStack
from fractions import Fraction
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

if __name__ == '__main__':
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from probe import display_size, rotation


def run(*args):
    result = subprocess.run(args, capture_output=True)
    if result.returncode:
        lines = result.stderr.decode('utf-8', 'replace').strip().splitlines()
        raise ValueError(f"{args[0]} failed: {' '.join(lines[-2:])}")
    return result


def execute(*args, log=False):
    result = run(*args)
    return result.stderr if log else result.stdout


def fps_value(value, where):
    try:
        rate = Fraction(str(value))
        if rate > 0:
            return rate
    except (ValueError, ZeroDivisionError):
        pass
    raise ValueError(f'{where}: expected positive fps, got {value!r}')


def timeline(path, fps, count):
    try:
        data = json.loads(path.read_text(encoding='utf-8-sig'))
    except ValueError as exc:
        raise ValueError(f'{path.name}: {exc}') from exc
    if not isinstance(data, dict):
        raise ValueError(f'{path.name}: expected a JSON object')
    rate = fps_value(data.get('fps'), path.name)
    if abs(rate - fps) > max(rate, fps) / 1_000_000:
        raise ValueError(f'{path.name}: expected {rate} fps, video has {fps}')
    if type(data.get('frames')) is not int or data['frames'] != count:
        raise ValueError(f"{path.name}: frames={data.get('frames')!r}, video has {count}")
    return data, rate


def frame_index(value, count, where):
    if type(value) is not int or not 0 <= value < count:
        raise ValueError(f'{where}: expected an integer frame in 0..{count - 1}, got {value!r}')
    return value


def marker_map(data, count):
    markers = data.get('markers', {})
    if not isinstance(markers, dict):
        raise ValueError('markers must be a JSON object of named frames')
    for name, frame in markers.items():
        if not name.strip():
            raise ValueError('Empty marker name')
        frame_index(frame, count, f'marker {name!r}')
    return markers


def select_frames(args, markers, count):
    selected = set()
    if args.frames is not None:
        try:
            selected = {int(v) for v in args.frames.split(',')}
        except ValueError:
            raise ValueError('--frames: use comma-separated integers, e.g. 0,12,45') from None
    if args.markers:
        if not markers:
            raise ValueError('--markers needs --expect with a non-empty markers object')
        frames = sorted(set(markers.values()))
        selected.update((0, count - 1))
        selected.update(frames)
        if len(selected) > 24:
            raise ValueError(f'{len(selected)} required positions including first/last frames. '
                             'Use --frames without --markers in groups of up to 24')
        # Reserve all required positions before adding optional neighbors.
        for step in (1, -1):
            for frame in frames:
                if len(selected) < 24 and 0 <= frame + step < count:
                    selected.add(frame + step)
    if not selected:
        selected = {round((count - 1) * i / 5) for i in range(6)}
    if min(selected) < 0 or max(selected) >= count or len(selected) > 24:
        raise ValueError(f'Select up to 24 frames in 0..{count - 1}. Use --frames for a subset')
    return sorted(selected)


def integer(value, field, minimum=None):
    if type(value) is not int or (minimum is not None and value < minimum):
        limit = '' if minimum is None else f' >= {minimum}'
        raise ValueError(f'{field}: expected an integer{limit}, got {value!r}')
    return value


def check_placements(path, fps, count, markers, warnings):
    data, rate = timeline(path, fps, count)
    # Sound Studio records only the markers used by cues and speech intervals.
    for name, frame in marker_map(data, count).items():
        if markers.get(name) != frame:
            raise ValueError(f'{path.name}: marker {name!r} at f{frame} is stale or missing from --expect')
    sr = integer(data.get('sample_rate', 48000), 'sample_rate', 1)
    if 'samples' in data and integer(data['samples'], 'samples') != round(count * sr / rate):
        raise ValueError(f'{path.name}: samples does not match frames and fps')
    cues = data.get('cues')
    if not isinstance(cues, list) or not cues:
        raise ValueError(f'{path.name}: expected a non-empty cues array')
    for i, cue in enumerate(cues):
        where = f'{path.name} cues[{i}]'
        if not isinstance(cue, dict) or not isinstance(cue.get('file'), str) or not cue['file'].strip():
            raise ValueError(f'{where}: missing or invalid file')
        frame = frame_index(cue.get('frame'), count, where)
        where = f"f{frame} {cue['file']}"
        if 'marker' in cue or 'offset_frames' in cue:
            name = cue.get('marker')
            if not isinstance(name, str) or name not in markers:
                raise ValueError(f'{where}: marker {name!r} missing from --expect')
            offset = integer(cue.get('offset_frames', 0), f'{where} offset_frames')
            if frame != markers[name] + offset:
                raise ValueError(f'{where}: marker {name!r} with offset now gives f{markers[name] + offset}')
        hit = integer(cue.get('hit_sample'), f'{where} hit_sample', 0)
        start = integer(cue.get('start_sample'), f'{where} start_sample')
        sync = integer(cue.get('sync_sample'), f'{where} sync_sample', 0)
        expected = round(frame * sr / rate)
        if hit != expected:
            raise ValueError(f'{where}: hit_sample={hit}, expected {expected}')
        if start + sync != hit:
            raise ValueError(f'{where}: start_sample + sync_sample must equal hit_sample ({hit})')
        front = integer(cue.get('trim_front', max(0, -start)), f'{where} trim_front', 0)
        tail = integer(cue.get('trim_tail', 0), f'{where} trim_tail', 0)
        if front or tail:
            warnings.append(f'{where}: trimmed {front} samples from start, {tail} from end')
    return len(cues)


def measure_audio(source, audio, video, duration, tolerance, warnings, track=0):
    log = execute('ffmpeg', '-nostdin', '-hide_banner', '-nostats', '-xerror', '-i', str(source),
                  '-map', f'0:a:{track}', '-af', 'loudnorm=print_format=json', '-f', 'null', '-', log=True)
    match = re.search(rb'\{\s*"input_i"[^}]*\}', log)
    if not match:
        raise ValueError(f'FFmpeg could not measure audio track a:{track}')
    levels = json.loads(match[0])
    loudness, peak = float(levels['input_i']), float(levels['input_tp'])
    if not math.isfinite(peak):
        raise ValueError(f'Audio track a:{track} is silent or empty')
    if not math.isfinite(loudness):
        # A short or quiet nonzero signal can fall below the integrated loudness gate.
        loudness = None
        warnings.append('Integrated loudness unavailable: audio too short or below the gate')
    if peak > -1:
        warnings.append(f'True peak {peak:.2f} dBTP exceeds -1 dBTP')

    def seconds(stream, key):
        value = stream.get(key)
        if value in (None, 'N/A'):
            return None
        value = float(value)
        return value if math.isfinite(value) else None

    def report_offset(edge, offset):
        if abs(offset) > tolerance:
            direction = 'after' if offset > 0 else 'before'
            warnings.append(f'Audio {edge} {abs(offset):.3f}s {direction} video')

    # Compare both absolute ends. An early start can cancel a longer stream duration.
    audio_start, video_start = seconds(audio, 'start_time'), seconds(video, 'start_time')
    delay = tail = None
    if audio_start is not None and video_start is not None:
        delay = audio_start - video_start
        report_offset('starts', delay)
        length = seconds(audio, 'duration')
        if length is not None:
            tail = delay + length - duration
            report_offset('ends', tail)
    return dict(track=track, stream_index=audio['index'], codec=audio['codec_name'], sample_rate=int(audio['sample_rate']),
                channels=audio['channels'], integrated_lufs=loudness, true_peak_dbtp=peak,
                start_offset_s=delay, end_offset_s=tail)


def sample_times(log, sample, fps, origin):
    # showinfo runs immediately after select. Its n is the ordinal in the sample.
    base = re.search(rb'config in time_base:\s*(\d+)/(\d+)', log)
    unit = Fraction(int(base[1]), int(base[2])) if base and int(base[2]) else None
    pts = {}
    for line in log.splitlines():
        if b'showinfo' not in line:
            continue
        match = re.search(rb'\bn:\s*(\d+)\s+pts:\s*(\S+)\s+pts_time:\s*(\S+)', line)
        if match:
            try:
                value = float(int(match[2]) * unit) if unit else float(match[3])
            except ValueError:
                continue
            if math.isfinite(value):
                pts[int(match[1])] = value
    return [dict(frame=frame, pts_s=pts.get(i),
                 time_s=pts[i] - origin if i in pts else float(frame / fps),
                 source='pts' if i in pts else 'estimate') for i, frame in enumerate(sample)]


def contact_sheet(source, stream, fps, sample, markers, origin):
    width, height = display_size(stream)
    size = 480 if width >= height else 270
    scaled_height = max(2, 2 * round(size * height / width / 2))
    cols = min(len(sample), 3)
    filt = "select='" + '+'.join(f'eq(n,{n})' for n in sample) + (
        f"',showinfo=checksum=0,scale={size}:{scaled_height},setsar=1")
    decoded = run('ffmpeg', '-nostdin', '-hide_banner', '-nostats', '-v', 'info', '-copyts',
                  '-i', str(source), '-map', f"0:{stream['index']}", '-an',
                  '-vf', filt, '-fps_mode', 'passthrough', '-frames:v', str(len(sample)),
                  '-f', 'image2pipe', '-c:v', 'png', 'pipe:1')
    times = sample_times(decoded.stderr, sample, fps, origin)
    signature = b'\x89PNG\r\n\x1a\n'
    chunks = decoded.stdout.split(signature)[1:]
    if len(chunks) != len(sample):
        raise ValueError(f'Only decoded {len(chunks)} of {len(sample)} requested frames')
    images = [Image.open(io.BytesIO(signature + d)).convert('RGB') for d in chunks]
    w, h = images[0].size
    target = Image.new('RGB', (w * cols, math.ceil(len(sample) / cols) * (h + 25)), '#202124')
    draw = ImageDraw.Draw(target)
    font = ImageFont.load_default()
    for i, (num, image) in enumerate(zip(sample, images)):
        x, y = (i % cols) * w, (i // cols) * (h + 25)
        target.paste(image, (x, y))
        estimate = 'est. ' if times[i]['source'] == 'estimate' else ''
        label = f"f{num}   {estimate}{times[i]['time_s']:.3f}s"
        if num in markers.values():
            label += '   [marker]'
        draw.text((x + 7, y + h + 5), label, font=font, fill='#FFFFFF')
    return target, times


def review(args):
    source = args.video.resolve(strict=True)
    out_dir = getattr(args, 'out_dir', None)
    base = source if out_dir is None else out_dir.resolve() / source.name
    sheet, dest = base.with_suffix('.frames.png'), base.with_suffix('.review.json')
    if out_dir is not None:
        for path in (sheet, dest):
            if path.exists() or path.is_symlink():
                raise ValueError(f'{path} already exists. Choose a different --out-dir')
    info = json.loads(execute('ffprobe', '-v', 'error', '-show_entries',
        'stream=index,codec_type,codec_name,avg_frame_rate,r_frame_rate,width,height,nb_frames,'
        'start_time,duration,sample_rate,channels,sample_aspect_ratio:stream_disposition=attached_pic:'
        'stream_tags=rotate:stream_side_data=rotation:format=start_time,duration',
        '-of', 'json', str(source)))
    video = next((s for s in info['streams'] if s['codec_type'] == 'video'
                  and not s.get('disposition', {}).get('attached_pic')), None)
    tracks = [s for s in info['streams'] if s['codec_type'] == 'audio']
    requested = getattr(args, 'track', None)
    track = 0 if requested is None else integer(requested, '--track', 0)
    if requested is not None and track >= len(tracks):
        raise ValueError(f'No audio track a:{track}. Found {len(tracks)} audio tracks (zero-based)')
    audio = tracks[track] if tracks else None
    if not video:
        raise ValueError('No video stream')
    width, height = display_size(video)
    if not audio and (args.require_audio or args.placements):
        raise ValueError('Audio required but the video has no audio stream')
    rate = video.get('avg_frame_rate')
    fps = fps_value(video.get('r_frame_rate') if rate in (None, '0/0') else rate, 'video')
    count = int(video.get('nb_frames') or execute('ffprobe', '-v', 'error', '-count_frames',
        '-select_streams', str(video['index']), '-show_entries', 'stream=nb_read_frames', '-of',
        'default=nokey=1:noprint_wrappers=1', str(source)))
    duration = float(video['duration']) if video.get('duration') not in (None, 'N/A') else float(count / fps)
    tolerance = max(.05, 1 / float(fps))
    markers, warnings = {}, []
    if args.expect:
        plan, _ = timeline(args.expect, fps, count)
        for key, size in (('width', width), ('height', height)):
            if type(plan.get(key)) is not int or plan[key] != size:
                raise ValueError(f'display {key}: expected {plan.get(key)!r}, video has {size}')
        if abs(duration - float(count / fps)) > tolerance:
            raise ValueError('Video stream duration differs from the planned frame count and rate')
        if abs(float(info['format'].get('duration', duration)) - duration) > tolerance:
            raise ValueError('Check the track lengths and end of the muxed file')
        markers = marker_map(plan, count)
    sample = select_frames(args, markers, count)
    checked = check_placements(args.placements, fps, count, markers, warnings) if args.placements else 0
    levels = measure_audio(source, audio, video, duration, tolerance, warnings, track) if audio else None
    measured = []
    if args.stem:
        from audio_match import check_stem
        measured = check_stem(source, args.stem, args.placements, fps, track)
        for row in measured:
            if row['status'] == 'inconclusive':
                warnings.append(f"f{row['frame']}: insufficient evidence for a reliable SFX timing match")
            elif row['status'] == 'shifted':
                warnings.append(f"f{row['frame']}: SFX lag {row['lag_ms']} ms exceeds half a frame")
    origin = float(info['format'].get('start_time', 0))
    image, times = contact_sheet(source, video, fps, sample, markers if args.markers else {}, origin)
    if any(t['source'] == 'estimate' for t in times):
        warnings.append('Some frame timestamps are estimates (frame / fps). Verify PTS before cutting.')
    report = dict(width=video['width'], height=video['height'], fps=str(fps), frames=count,
                  display_size=[width, height], rotation=rotation(video), start_time_s=origin, sample_times=times,
                  sampled_frames=sample, markers=markers, audio=levels,
                  placements_checked=checked, audio_matches=measured, warnings=warnings)
    payload = json.dumps(report, ensure_ascii=False, allow_nan=False, indent=2) + '\n'
    if out_dir is None:
        image.save(sheet)
        dest.write_text(payload, encoding='utf-8')
    else:
        # Another review may have claimed either name while we were decoding.
        base.parent.mkdir(parents=True, exist_ok=True)
        with ExitStack() as rollback:
            with sheet.open('xb') as png:
                rollback.callback(sheet.unlink, missing_ok=True)
                with dest.open('x', encoding='utf-8') as output:
                    rollback.callback(dest.unlink, missing_ok=True)
                    image.save(png, format='PNG')
                    output.write(payload)
            rollback.pop_all()
    summary = f"{width}x{height} rot={rotation(video)} | {count} frames @ {fps} fps"
    if levels:
        value = levels['integrated_lufs']
        summary += f" | a:{track} I {value if value is not None else 'N/A'} LUFS, TP {levels['true_peak_dbtp']:.2f} dBTP"
    else:
        summary += ' | no audio'
    if measured:
        passed = sum(r['status'] == 'ok' for r in measured)
        summary += f' | SFX timing matches {passed}/{checked}'
    elif checked:
        summary += f' | SFX {checked} (metadata only)'
    print(summary)
    for warning in warnings:
        print('Warning:', warning)
    print(f'Review: {sheet} + {dest.name}')
    if any(row['status'] == 'shifted' for row in measured):
        raise ValueError('One or more SFX matches differ by more than half a frame')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('video', type=Path)
    parser.add_argument('--out-dir', type=Path, help='Write PNG and JSON here without overwriting existing reports')
    parser.add_argument('--expect', type=Path, help='Check width, height, frames and fps in a timing JSON')
    parser.add_argument('--frames', help='Comma-separated zero-based decoded frame indices')
    parser.add_argument('--markers', action='store_true', help='Include first/last frames, all --expect markers and neighbors when space permits')
    parser.add_argument('--placements', type=Path, help='Check Sound Studio cue metadata and require audio')
    parser.add_argument('--track', type=int, help='Require and analyze this zero-based audio track for levels and SFX (default: first if present)')
    parser.add_argument('--require-audio', action='store_true', help='Fail if the selected audio track is missing or silent')
    parser.add_argument('--stem', type=Path, help='Match the SFX WAV against the encoded audio using --placements')
    args = parser.parse_args()
    if args.stem and not args.placements:
        parser.error('--stem requires --placements')
    if args.markers and not args.expect:
        parser.error('--markers requires --expect timing.json')
    try:
        review(args)
    except (OSError, ValueError, ArithmeticError, ImportError, subprocess.CalledProcessError, RuntimeError, KeyError) as exc:
        parser.exit(1, f'Review: {exc}\n')


if __name__ == '__main__':
    main()
