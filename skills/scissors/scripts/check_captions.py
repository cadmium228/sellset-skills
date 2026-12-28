"""Check SRT/WebVTT structure and timing without modifying the file."""
from __future__ import annotations

import argparse
import html
import math
import re
from pathlib import Path


def positive(value: str) -> float:
    number = float(value)
    if not math.isfinite(number) or number <= 0:
        raise argparse.ArgumentTypeError('expected a finite number greater than zero')
    return number


def milliseconds(value: str, vtt: bool) -> int:
    pattern = r'(?:(\d{2,12}):)?([0-5]\d):([0-5]\d)\.(\d{3})' if vtt else (
        r'(\d{2,12}):([0-5]\d):([0-5]\d),(\d{3})')
    match = re.fullmatch(pattern, value, re.ASCII)
    if not match:
        raise ValueError
    h, m, s, ms = map(int, match.groups('0'))
    return ((h * 60 + m) * 60 + s) * 1000 + ms


def blocks(lines: list[str]):
    block = []
    for line, raw in enumerate(lines, 1):
        if raw.strip():
            block.append((line, raw.strip()))
        elif block:
            yield block
            block = []
    if block:
        yield block


def check(path: Path, duration: float | None, max_cps: float | None,
          *, pages: list[tuple[int, int, str]] | None = None) -> int:
    lines = path.read_text(encoding='utf-8-sig').split('\n')
    header = re.fullmatch(r'WEBVTT(?:[ \t].*)?', lines[0])
    suffix = path.suffix.lower()
    vtt = suffix == '.vtt' or (suffix != '.srt' and bool(header))
    errors, warnings, cues = [], [], []
    if vtt and not header:
        errors.append((1, 'missing WEBVTT header'))
    if vtt and header:
        # Exporters include metadata such as Kind and Language before the blank line.
        for line, value in enumerate(lines[1:], 2):
            if not value.strip() or '-->' in value:
                break
            if value.startswith('X-TIMESTAMP-MAP='):
                warnings.append((line, 'WebVTT timestamps are local. Verify the media offset before use'))
                if pages is not None:
                    errors.append((line, 'convert mapped WebVTT to project time before importing cues'))
            elif ':' not in value:
                errors.append((line, 'expected a blank line after WEBVTT metadata'))
                break

    count = 0
    for block in blocks(lines):
        first, title = block[0]
        if vtt and ((first == 1 and header) or re.match(r'NOTE(?:[ \t]|$)', title)
                    or title in ('STYLE', 'REGION')):
            for line, text in block:
                if '-->' in text:
                    errors.append((line, 'timestamp arrow in a metadata block. Check for a missing blank line'))
            continue

        count += 1
        offset = 0 if '-->' in title else 1
        if not vtt and offset and not re.fullmatch('[0-9]+', title):
            errors.append((first, 'unexpected text in place of an SRT cue number'))
        elif not vtt and (not offset or title != str(count)):
            warnings.append((first, f'expected SRT cue number {count}'))
        if offset >= len(block):
            errors.append((first, 'missing timing line'))
            continue
        line, timing = block[offset]
        parts = timing.split()
        try:
            if len(parts) < 3 or parts[1] != '-->':
                raise ValueError
            if not vtt and not all(re.fullmatch(r'[XY][12]:[0-9]+', v) for v in parts[3:]):
                raise ValueError
            if timing.count('-->') != 1:
                raise ValueError
            start, end = (milliseconds(value, vtt) for value in (parts[0], parts[2]))
        except ValueError:
            errors.append((line, 'invalid time format or --> separator'))
            continue

        body = []
        for number, text in block[offset + 1:]:
            if '-->' in text and (vtt or re.match(r'\d+:', text)):
                errors.append((number, 'check for a missing blank line between cues'))
                break
            body.append(text)
        plain = html.unescape(re.sub(r'<(?:/?[a-zA-Z][^>]*|\d+:[^>]*)>', '', '\n'.join(body)))
        visible = ' '.join(plain.split())
        if not visible:
            errors.append((line, 'empty cue'))
        if end <= start:
            errors.append((line, 'end time must be later than start time'))
            continue
        # Subtitle times round to the nearest millisecond, including at fractional fps.
        if duration is not None and end - duration * 1000 > 0.5000001:
            errors.append((line, f'end time {end / 1000:.3f} s exceeds duration {duration} s'))
        if cues and start < cues[-1][0]:
            errors.append((line, 'cue start times are out of order'))
        cps = len(visible) * 1000 / (end - start)
        if max_cps is not None and cps > max_cps:
            warnings.append((line, f'{cps:.2f} characters/s exceeds the threshold of {max_cps}'))
        cues.append((start, end, line, cps))
        if pages is not None:
            pages.append((start, end, plain))

    if not count:
        errors.append((1, 'no cues'))
    # Keep the furthest end, including when several shorter cues fit inside one.
    last_end = last_line = 0
    for start, end, line, _ in sorted(cues, key=lambda cue: cue[0]):
        if start < last_end:
            warnings.append((line, f'overlaps the cue on line {last_line}'))
        if end > last_end:
            last_end, last_line = end, line
    for label, issues in [('Error', errors), ('Warning', warnings)]:
        for line, detail in sorted(issues):
            print(f'{label}, line {line}: {detail}')
    print(f'{path.name}: {len(cues)} of {count} cues have valid intervals, '
          f'{len(errors)} errors, {len(warnings)} warnings.')
    if cues:
        _, _, line, peak = max(cues, key=lambda cue: cue[3])
        print(f'End time {last_end / 1000:.3f} s (line {last_line}), '
              f'peak {peak:.2f} characters/s (line {line}).')
    return int(bool(errors))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path, metavar='FILE', help='UTF-8 SRT or WebVTT file')
    parser.add_argument('--duration', type=positive, metavar='SECONDS', help='Video duration in seconds')
    parser.add_argument('--max-cps', type=positive, metavar='N', help='Warn above N characters per second')
    args = parser.parse_args()
    try:
        return check(args.file, args.duration, args.max_cps)
    except (OSError, UnicodeError) as exc:
        print(f'Error reading {args.file}: {exc}')
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
