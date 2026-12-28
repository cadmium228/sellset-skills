"""Suggest interview cuts from timed words or render a reviewed straight-cut EDL."""
import argparse
from fractions import Fraction
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

if __name__ == '__main__':
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_edl import check, media_end, probe, read_json
from speech_timing import validate_words


def new_file(path, suffixes):
    if path.suffix.lower() not in suffixes:
        raise ValueError('Output must be ' + ' or '.join(suffixes))
    if path.exists() or path.is_symlink():
        raise ValueError(f'Choose an unused path: {path}')


def suggest(args):
    new_file(args.edl, ('.json',))
    if not 0 <= 2 * args.handle_ms < args.pause_ms:
        raise ValueError('pause-ms must exceed twice the nonnegative handle-ms')
    data = read_json(args.words)
    words = validate_words(data)
    track, duration = data.get('track', 0), data['duration_ms']
    source = args.source
    if source is None:
        if not isinstance(data.get('source'), str) or not data['source'].strip():
            raise ValueError('Missing source, specify --source')
        source = args.words.parent / data['source']
    source = source.resolve(strict=True)
    fmt, video, audio = probe(source)
    if type(track) is not int or not 0 <= track < len(audio):
        raise ValueError(f'Audio track {track!r} not available')
    try:
        src = os.path.relpath(source, args.edl.parent)
    except ValueError:  # Different Windows drives.
        src = str(source)

    rows, tokens = [], []
    last, begin = 0, 0

    def keep(stop):
        rows.append({'marker': 'hook' if not rows else f'cut{len(rows) + 1:03d}',
                     'src': src, 'track': track, 'in': begin / 1000, 'out': stop / 1000,
                     'speed': 1, 'transition': 'cut', 'why': 'Proposed speech range, verify in context'})

    for i, word in enumerate(words, 1):
        start, end = word['start_ms'], word['end_ms']
        if start - last >= args.pause_ms:
            if i > 1:
                keep(last + args.handle_ms)
            begin = start - args.handle_ms
        last = max(last, end)
        token = re.sub(r'[^\w]+', '', word['text'].casefold())
        tokens.append(token)
        for size in range(min(6, i // 2), 0, -1):
            if token and tokens[-size:] == tokens[-2 * size:-size]:
                first = words[i - 2 * size]['start_ms']
                print(f'Possible repetition {first / 1000:.3f}–{end / 1000:.3f}s, kept both occurrences')
                break
    stop = last + args.handle_ms if duration - last >= args.pause_ms else duration
    # A decoded AAC tail can include padding beyond the muxed track duration.
    limit = int(1000 * min(media_end(fmt, s) for s in (video, audio[track]) if s))
    if stop > limit:
        if audio[track].get('codec_name') != 'aac' or last > limit or duration - limit > 100:
            raise ValueError(f'Check words and source lengths near {limit / 1000:.3f}s before cutting')
        print(f'Limited the untranscribed AAC tail to {limit / 1000:.3f}s. Check the last word.')
        stop = limit
    keep(stop)
    args.edl.parent.mkdir(parents=True, exist_ok=True)
    with args.edl.open('x', encoding='utf-8', newline='\n') as output:
        json.dump(rows, output, ensure_ascii=False, indent=2)
        output.write('\n')
    print(f'{len(rows)} proposed ranges. Review gaps, question and full answers before rendering.')


def video_format(video):
    if not video:
        raise ValueError('MP4 requires video in each selection. Use WAV for audio only.')
    if video.get('color_transfer') in ('arib-std-b67', 'smpte2084') or any(
            'dovi' in str(d).lower() for d in video.get('side_data_list', [])):
        raise ValueError('Prepare an SDR working copy first')
    rotation = next((s['rotation'] for s in video.get('side_data_list', []) if 'rotation' in s),
                    video.get('tags', {}).get('rotate', 0))
    return (video['width'], video['height'], int(rotation) % 360, video.get('sample_aspect_ratio'),
            Fraction(video['avg_frame_rate']))


def render_group(clips, picture, path):
    command = ['ffmpeg', '-nostdin', '-n', '-v', 'error', '-xerror', '-filter_complex_threads', '2']
    filters, inputs = [], []
    for i, (src, start, end, _, video, sound) in enumerate(clips):
        # Input seeking keeps a selection near the end of a long interview practical.
        command += ['-protocol_whitelist', 'file', '-threads', '1', '-ss', f'{float(start):.9f}',
                    '-t', f'{float(end-start):.9f}', '-i', str(src)]
        if picture:
            filters.append(f"[{i}:{video['index']}]setpts=PTS-STARTPTS,format=yuv420p[v{i}]")
            inputs.append(f'[v{i}]')
        filters.append(f"[{i}:{sound['index']}]aresample=48000:async=1:first_pts=0,"
                       f"aformat=channel_layouts=stereo[a{i}]")
        inputs.append(f'[a{i}]')
    outputs = '[video][audio]' if picture else '[audio]'
    filters.append(''.join(inputs) + f'concat=n={len(clips)}:v={int(picture)}:a=1' + outputs)
    command += ['-filter_complex', ';'.join(filters)]
    if picture:
        command += ['-map', '[video]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20',
                    '-fps_mode', 'vfr']
    if path.suffix.lower() == '.mp4':
        command += ['-movflags', '+faststart', '-c:a', 'aac', '-b:a', '192k']
    else:
        command += ['-c:a', 'pcm_s16le']
    command += ['-map', '[audio]', '-map_metadata', '-1', str(path.absolute())]
    subprocess.run(command, check=True)


def render(args):
    new_file(args.output, ('.wav', '.mp4'))
    clips, seconds = check(args.edl, args.timing)
    picture = args.output.suffix.lower() == '.mp4'
    if picture:
        spec = video_format(clips[0][4])
    for i, (_, start, end, speed, video, sound) in enumerate(clips, 1):
        if speed != 1 or not sound:
            raise ValueError(f'Clip {i}: use real-time selections with audio')
        if picture:
            if video_format(video) != spec or spec[-1] <= 0:
                raise ValueError('Use working copies with matching size, rotation, aspect and rate')
            if (end - start) * spec[-1] < 1:
                raise ValueError(f'Clip {i}: shorter than one frame')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    # Bound decoder memory and the Windows command line. Encode AAC only once.
    batch = 8
    if len(clips) <= batch:
        render_group(clips, picture, args.output)
    else:
        with tempfile.TemporaryDirectory(dir=args.output.parent) as temp:
            manifest = Path(temp) / 'parts.ffconcat'
            with manifest.open('x', encoding='ascii', newline='\n') as listing:
                for index in range(0, len(clips), batch):
                    part = Path(temp) / f'part-{index}.mov'
                    render_group(clips[index:index + batch], picture, part)
                    listing.write(f'file {part.name}\n')
            command = ['ffmpeg', '-nostdin', '-n', '-v', 'error', '-xerror', '-f', 'concat',
                       '-safe', '1', '-i', str(manifest.absolute())]
            if picture:
                command += ['-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart']
            else:
                command += ['-c:a', 'copy', '-rf64', 'auto']
            subprocess.run(command + [str(args.output.absolute())], check=True)
    print(f'Rough cut: {args.output}. Planned {float(seconds):.3f}s. Check actual boundaries and sync.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True)
    draft = commands.add_parser('suggest', help='Create a proposed EDL without touching the footage')
    draft.add_argument('words', type=Path)
    draft.add_argument('edl', type=Path)
    draft.add_argument('--source', type=Path, help='Override the source path after a move')
    draft.add_argument('--pause-ms', type=int, default=1200)
    draft.add_argument('--handle-ms', type=int, default=250)
    draft.set_defaults(run=suggest)
    build = commands.add_parser('render', help='Check the edited EDL and assemble MP4 or WAV')
    build.add_argument('edl', type=Path)
    build.add_argument('output', type=Path)
    build.add_argument('--timing', type=Path)
    build.set_defaults(run=render)
    args = parser.parse_args()
    args.run(args)


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError, ZeroDivisionError, OverflowError) as exc:
        sys.exit(f'Auto edit: {exc}')
