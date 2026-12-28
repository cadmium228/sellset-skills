"""Inspect a local reference or compare aligned windows in two video versions."""
import argparse
from fractions import Fraction
import json
import math
from pathlib import Path
import re
import statistics
import subprocess
import sys

from PIL import Image, ImageChops, ImageDraw, ImageOps, ImageStat

if __name__ == '__main__':
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_edl import media_end, probe, read_json
from probe import display_size


def source(path, start):
    path = path.resolve(strict=True)
    fmt, video, audio = probe(path)
    if not video:
        raise ValueError(f'{path.name}: video required')
    end = float(media_end(fmt, video))
    if not math.isfinite(end) or not 0 <= start < end:
        raise ValueError(f'{path.name}: start outside the video')
    w, h = display_size(video)
    tracks = [{k: s.get(k) for k in ('codec_name', 'channels', 'sample_rate', 'start_time', 'duration')}
              for s in audio]
    return dict(file=path.name, display_size=[w, h], video_end_s=end, start_s=start,
                avg_fps=video.get('avg_frame_rate'), color_transfer=video.get('color_transfer'),
                audio_tracks=tracks)


def palette(images):
    # Compute colors before adding any report background or labels.
    strip = Image.new('RGB', (64, 64 * len(images)))
    for i, image in enumerate(images):
        strip.paste(image.resize((64, 64)), (0, 64 * i))
    colors = strip.quantize(colors=6).convert('RGB').getcolors()
    return [{'rgb': '#%02X%02X%02X' % rgb, 'fraction': round(n / (strip.width * strip.height), 3)}
            for n, rgb in sorted(colors, reverse=True)]


def sample(path, meta, length, count):
    w, h = meta['display_size']
    factor = min(352 / w, 288 / h)
    w, h = max(2, round(w * factor)), max(2, round(h * factor))
    step = length / count
    vf = (f'trim=duration={length:.9f},scdet=threshold=10,'
          f'fps={count / length:.12f}:start_time=0:round=up,scale={w}:{h}:flags=area,format=rgb24')
    cmd = ['ffmpeg', '-hide_banner', '-nostdin', '-nostats', '-xerror', '-protocol_whitelist', 'file',
           '-ss', str(meta['start_s']), '-t', f'{length:.9f}', '-i', str(path.resolve()),
           '-map', '0:V:0', '-vf', vf, '-an', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-']
    run = subprocess.run(cmd, capture_output=True)
    log = run.stderr.decode('utf-8', errors='replace')
    if run.returncode:
        raise ValueError(f"{path.name}: {log[-650:]}")
    size = w * h * 3
    if not run.stdout or len(run.stdout) % size:
        raise ValueError(f'{path.name}: no complete samples in this window')
    images = [Image.frombytes('RGB', (w, h), run.stdout[n:n + size])
              for n in range(0, min(count * size, len(run.stdout)), size)]
    cuts = sorted({float(t) for t in re.findall(r'lavfi\.scd\.time:\s*([\d.eE+-]+)', log)
                   if 0 < float(t) < length})
    bounds = [0, *cuts, length]
    meta['candidate_cuts_s'] = [round(meta['start_s'] + t, 6) for t in cuts]
    meta['median_candidate_span_s'] = round(statistics.median(b - a for a, b in zip(bounds, bounds[1:])), 5)
    meta['sample_targets_s'] = [round(meta['start_s'] + i * step, 6) for i in range(len(images))]
    meta['sample_palette'] = palette(images)
    return [ImageOps.pad(im, (352, 288), color='#101318') for im in images]


def marker_changes(paths):
    def times(path):
        data = read_json(path)
        rate = Fraction(str(data['fps']))
        if rate <= 0 or not isinstance(data['markers'], dict):
            raise ValueError(f'Check fps and markers in {path}')
        if any(type(frame) is not int or not 0 <= frame < data['frames'] for frame in data['markers'].values()):
            raise ValueError(f'Invalid marker in {path}')
        return {name: round(float(frame / rate), 6) for name, frame in data['markers'].items()}

    old, new = map(times, paths)
    return {name: [old.get(name), new.get(name)] for name in sorted(old.keys() | new.keys())}


def window_hashes(path, start, length, track=None):
    # Preserve the time of each decoded frame relative to the requested window.
    cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-protocol_whitelist', 'file',
           '-ss', f'{start:.9f}', '-t', f'{length:.9f}', '-i', str(path.resolve())]
    if track is None:
        cmd += ['-map', '0:V:0', '-fps_mode', 'passthrough', '-enc_time_base', '1:1000000']
    else:
        cmd += ['-map', f'0:a:{track}', '-af', 'asetnsamples=n=4096:p=0', '-c:a', 'pcm_f32le',
                '-enc_time_base', '1:1000000']
    log = subprocess.check_output(cmd + ['-f', 'framehash', '-'], text=True)
    timebase = Fraction(re.search(r'(?m)^#tb 0:\s*(\d+/\d+)', log)[1])
    frames = []
    for line in log.splitlines():
        if line and not line.startswith('#'):
            parts = line.split(',')
            frames.append((round(float(int(parts[2]) * timebase), 6), parts[5].strip()))
    if not frames:
        raise ValueError(f'No decoded {"video" if track is None else "audio"} in the window for {path.name}')
    return frames


def compare_window(files, sources, length, tracks=(None, None)):
    a, b = [window_hashes(path, info['start_s'], length, track)
            for path, info, track in zip(files, sources, tracks)]
    changes = []
    offset_count = 0
    changed = 0
    for i in range(max(len(a), len(b))):
        x, y = a[i] if i < len(a) else None, b[i] if i < len(b) else None
        if x and y and abs(x[0] - y[0]) > 0.000001:
            offset_count += 1
        if x and y and x[1] == y[1]:
            continue
        changed += 1
        if changes and changes[-1]['stop_index'] == i:
            changes[-1]['stop_index'] = i + 1
        else:
            changes.append(dict(first_index=i, stop_index=i + 1,
                                before_s=round(sources[0]['start_s'] + x[0], 6) if x else None,
                                after_s=round(sources[1]['start_s'] + y[0], 6) if y else None))
    return dict(counts=[len(a), len(b)], different_or_missing=changed,
                different_relative_pts=offset_count, changed_runs=changes)


def sheet(report, rows):
    pair = len(rows) == 2
    cols = 3 if pair else min(4, len(rows[0]))
    n = min(map(len, rows))
    labels = [item['sample_targets_s'] for item in report['sources']]
    canvas = Image.new('RGB', (cols * 364 + 12, math.ceil(n / (1 if pair else cols)) * 320 + 12), '#1B2129')
    draw = ImageDraw.Draw(canvas)
    for i in range(n):
        cells = [(images[i], f"{'AB'[j]}   {labels[j][i]:.3f} s") for j, images in enumerate(rows)]
        if pair:
            diff = ImageChops.difference(rows[0][i], rows[1][i])
            mae = round(statistics.mean(ImageStat.Stat(diff).mean), 3)
            report['samples'].append(dict(before_s=labels[0][i], after_s=labels[1][i], mean_abs_rgb=mae))
            cells.append((diff.point(lambda value: min(value * 4, 255)), f'Difference x4    MAE {mae:.2f} / 255'))
        for j, (im, title) in enumerate(cells):
            x, y = (j, i) if pair else (i % cols, i // cols)
            canvas.paste(im, (12 + x * 364, 12 + y * 320))
            draw.text((16 + x * 364, 306 + y * 320), title, fill='#F1F5FA')
    return canvas


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('out_dir', type=Path, help='New report directory')
    parser.add_argument('--compare', type=Path, help='Second version, shown on the right')
    parser.add_argument('--start', type=float, default=0)
    parser.add_argument('--new-start', type=float, help='Start of the corresponding action in version B')
    parser.add_argument('--duration', type=float, help='Seconds, default to the shared remaining range')
    parser.add_argument('--samples', type=int, default=12, help='1 to 24 equally spaced targets per window')
    parser.add_argument('--timings', nargs=2, type=Path, metavar=('OLD', 'NEW'), help='Compare project markers')
    parser.add_argument('--scan', action='store_true', help='Compare every decoded video frame in the window')
    parser.add_argument('--audio-tracks', type=int, nargs=2, metavar=('OLD', 'NEW'),
                        help='Compare PCM blocks in the aligned windows by zero-based track indices')
    a = parser.parse_args()
    if not a.compare and (a.new_start is not None or a.timings or a.audio_tracks or a.scan):
        parser.error('--new-start, --timings, --scan and --audio-tracks require --compare')
    if not 1 <= a.samples <= 24:
        parser.error('Use 1 to 24 samples')
    if a.out_dir.exists() or a.out_dir.is_symlink():
        parser.error('Use a new report directory')
    files = [a.source]
    sources = [source(a.source, a.start)]
    if a.compare:
        files.append(a.compare)
        sources.append(source(a.compare, a.start if a.new_start is None else a.new_start))
    available = min(s['video_end_s'] - s['start_s'] for s in sources)
    length = available if a.duration is None else a.duration
    if not 0 < length <= available + 1e-6:
        parser.error(f'Use a positive duration within both videos, up to {available:.6f}s')
    report = dict(sources=sources, window_duration_s=length, requested_samples=a.samples,
                  note='Targets on an even time grid. Cuts and palette are estimates. Inspect the footage.')
    if a.compare:
        report['samples'] = []
    if a.timings:
        report['project_marker_times_s'] = marker_changes(a.timings)
    if a.scan:
        report['video_scan'] = compare_window(files, sources, length)
    if a.audio_tracks:
        for s, track in zip(sources, a.audio_tracks):
            if not 0 <= track < len(s['audio_tracks']):
                parser.error(f"{s['file']}: missing audio track {track}")
        report['audio_scan'] = dict(tracks=a.audio_tracks, **compare_window(files, sources, length, a.audio_tracks))
    rows = [sample(p, s, length, a.samples) for p, s in zip(files, sources)]
    picture = sheet(report, rows)
    if any(len(row) != a.samples for row in rows):
        report['warning'] = 'Fewer samples decoded than requested. Only complete pairs are shown for comparisons.'
    a.out_dir.mkdir(parents=True)
    with (a.out_dir / 'sheet.png').open('xb') as output:
        picture.save(output, format='PNG')
    with (a.out_dir / 'report.json').open('x', encoding='utf-8', newline='\n') as output:
        json.dump(report, output, allow_nan=False, ensure_ascii=False, indent=2)
        output.write('\n')
    print(f'{a.out_dir}: report.json and sheet.png')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, OverflowError, AttributeError, TypeError, KeyError,
            ZeroDivisionError, subprocess.CalledProcessError) as exc:
        sys.exit(f'Visual report: {exc}')
