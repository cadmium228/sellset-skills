"""Align one local retention curve with the published timeline. No interpolation."""
from __future__ import annotations

import argparse
from bisect import bisect_left, bisect_right
import csv
from fractions import Fraction
import hashlib
import io
import json
from pathlib import Path
import re
from statistics import median
import sys

if __name__ == '__main__':
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_plan import Report, validate_timing


def key(name):
    return ''.join(c for c in name.casefold() if c.isalnum())


TIME_COLUMNS = {key(s) for s in (
    'time', 'time s', 'time sec', 'time seconds', 'timestamp', 'second', 'seconds', 'elapsed time',
    'elapsed video time', 'elapsed video time seconds', 'elapsedVideoTimeRatio', 'video time',
    'video position', 'video progress', 'video timestamp', 'timecode', 'time percent', 'time pct',
    'time ratio', 'elapsed seconds', 'время', 'время с',
    'время сек', 'время секунды', 'секунда', 'секунды', 'время видео', 'время просмотра с',
    'прошедшее время', 'прошедшее время видео', 'время с начала видео', 'позиция в видео',
    'момент видео', 'таймкод', 'доля длительности видео', 'позиция', 'время с начала ролика',
    'длительность видео в процентах', 'время от начала видео', 'время воспроизведения',
)}
VALUE_COLUMNS = {key(s) for s in (
    'retention', 'retention percent', 'retention pct', 'retention ratio', 'audience retention',
    'absolute audience retention', 'audienceWatchRatio', 'viewer retention',
    'удержание', 'удержание аудитории', 'абсолютное удержание аудитории', 'удержание зрителей',
    'доля зрителей', 'процент зрителей', 'процент удержания', 'удержание аудитории в процентах',
)}
DELIMITERS = {'comma': ',', 'tab': '\t', 'semicolon': ';'}


def column(headers, chosen, aliases, option):
    matches = [i for i, name in enumerate(headers)
               if (name.casefold() == chosen.casefold() if chosen else key(name) in aliases)]
    if len(matches) != 1:
        raise ValueError(f'Select exactly one {option} by header name. Found columns: {headers}')
    return matches[0]


def table(args, raw):
    encoding = args.encoding or ('utf-16' if raw.startswith((b'\xff\xfe', b'\xfe\xff')) else 'utf-8-sig')
    text = raw.decode(encoding).lstrip('\ufeff')
    stream = io.StringIO(text, newline='')
    for _ in range(args.skip_rows):
        stream.readline()
    line = stream.readline()
    while line and not line.strip():
        line = stream.readline()
    sep = DELIMITERS.get(args.delimiter)
    if line.strip('\r\n').casefold() in ('sep=;', 'sep=,', 'sep=\t'):
        sep = sep or line[4]
        line = stream.readline()
    if not line:
        raise ValueError('Expected a header followed by at least two observations')
    if not sep:
        # Inspect the header alone so decimal commas in the data cannot determine the dialect.
        counts = {d: len(next(csv.reader([line], delimiter=d))) for d in DELIMITERS.values()}
        sep = max(counts, key=counts.get)
        if counts[sep] < 2 or list(counts.values()).count(counts[sep]) > 1:
            raise ValueError('Ambiguous header. Specify --delimiter and check --skip-rows')
    headers = [s.strip() for s in next(csv.reader([line], delimiter=sep, strict=True))]
    x = column(headers, args.time_column, TIME_COLUMNS, '--time-column')
    y = column(headers, args.value_column, VALUE_COLUMNS, '--value-column')
    if x == y:
        raise ValueError('Time and retention require separate columns')
    rows = []
    reader = csv.reader(stream, delimiter=sep, strict=True)
    for row in reader:
        if not row or (len(row) == 1 and not row[0].strip()):
            continue
        if len(row) != len(headers):
            raise ValueError(f'Data row {reader.line_num}: expected {len(headers)} columns, found {len(row)}')
        rows.append((reader.line_num, row[x].strip(), row[y].strip()))
    if len(rows) < 2:
        raise ValueError('At least two time observations required. Totals alone cannot locate a drop')
    return headers[x], headers[y], rows


def unit(name, chosen, fields, is_time):
    name_key = key(name)
    marked = sum(s.endswith('%') for s in fields)
    if chosen == 'auto':
        if '%' in name or 'percent' in name_key or 'процент' in name_key or name_key.endswith('pct'):
            chosen = 'percent'
        elif name_key.endswith('ratio') or name_key == 'долядлительностивидео':
            chosen = 'ratio'
        elif marked == len(fields):
            chosen = 'percent'
        elif marked:
            raise ValueError(f'Mixed percent signs in {name!r}. Confirm the units explicitly')
        elif is_time:
            chosen = 'seconds'
    if marked and chosen != 'percent':
        raise ValueError(f'Percent suffix conflicts with {chosen} in {name!r}')
    return chosen


def number(text):
    # Keep decimal fractions exact until JSON serialization. Reject totals and missing values.
    if not re.fullmatch(r'(?:\d+(?:[.,]\d*)?|[.,]\d+)', text):
        raise ValueError(f'Expected a nonnegative decimal, got {text!r}')
    return Fraction(text.replace(',', '.'))


def amount(text, scale):
    if scale == 'percent':
        text = text.removesuffix('%').rstrip()
    if scale != 'seconds' or ':' not in text:
        return number(text)
    parts = text.split(':')
    if len(parts) not in (2, 3) or not all(s.isdecimal() for s in parts[:-1]):
        raise ValueError(f'Expected MM:SS or HH:MM:SS, got {text!r}')
    seconds = number(parts[-1])
    if seconds >= 60 or (len(parts) == 3 and int(parts[1]) >= 60):
        raise ValueError(f'Invalid clock time {text!r}')
    return int(parts[0]) * (3600 if len(parts) == 3 else 60) + (
        int(parts[1]) * 60 if len(parts) == 3 else 0) + seconds


def timeline(args):
    duration = amount(args.duration, 'seconds') if args.duration is not None else None
    if duration is not None and duration <= 0:
        raise ValueError('--duration must be positive')
    if not args.timing:
        return duration, {}, None
    raw = args.timing.read_bytes()
    report = Report()
    timing = validate_timing(json.loads(raw.decode('utf-8-sig')), 'timing', report, project=False)
    if report.errors:
        raise ValueError(' / '.join(report.errors))
    if not timing['markers']:
        raise ValueError('Missing markers in --timing. Omit it for a time-only report')
    fps = timing['fps']
    length = timing['frames'] / fps
    if duration and abs(length - duration) > 1 / fps:
        raise ValueError('Duration differs by more than a frame. Verify the published cut and its timeline')
    markers = {}
    for name, frame in sorted(timing['markers'].items(), key=lambda item: item[1]):
        markers.setdefault(frame / fps, []).append(name)
    source = dict(file=args.timing.name, sha256=hashlib.sha256(raw).hexdigest(),
                  fps=str(fps), frames=timing['frames'])
    return length, markers, source


def observations(args, raw, duration):
    x, y, rows = table(args, raw)
    x_unit = unit(x, args.time_unit, [r[1] for r in rows], True)
    y_unit = unit(y, args.value_unit, [r[2] for r in rows], False)
    if x_unit != 'seconds' and duration is None:
        raise ValueError('Relative video positions require --timing or --duration')
    times, values = [], []
    for i, time, value in rows:
        try:
            t = amount(time, x_unit)
            if x_unit != 'seconds':
                t *= duration / (100 if x_unit == 'percent' else 1)
            if duration is not None and t > duration:
                raise ValueError('Position after the end. Verify time units, duration and version')
            if times and t <= times[-1]:
                raise ValueError('Times must be strictly increasing. Select one ordered video and audience')
            times.append(t)
            values.append(amount(value, y_unit) * (100 if y_unit == 'ratio' else 1))
        except ValueError as exc:
            raise ValueError(f'Data row {i}: {exc}') from exc
    inferred = y_unit == 'auto'
    if inferred:
        if max(values) <= 1:
            raise ValueError('Ambiguous retention values. Specify --value-unit percent or ratio')
        y_unit = 'percent'
    return times, values, dict(time_column=x, time_unit=x_unit, value_column=y, value_unit=y_unit,
                               assumed_percent=inferred)


def rounded(value):
    return round(float(value), 9)


def analyse(args):
    duration, markers, timing = timeline(args)
    raw = args.curve.read_bytes()
    times, values, columns = observations(args, raw, duration)
    steps = [b - a for a, b in zip(times, times[1:])]
    cadence = median(steps)
    boundaries = list(markers)
    warnings = []
    if columns['assumed_percent']:
        warnings.append('Unlabelled retention interpreted as percent. Verify units, especially for loops.')
    if not timing:
        warnings.append('No marker mapping. Use the timing file from the published version if available.')
    if times[0] > 0 or (duration is not None and times[-1] < duration):
        warnings.append('Coverage is partial. No values have been added at the endpoints.')
    if max(values) > 100:
        warnings.append('Retention above 100% retained. Check metric definition and units.')
    if max(steps) != min(steps):
        warnings.append('Sampling intervals differ. Compare their lengths before interpreting changes.')

    def point(i):
        return dict(time_s=rounded(times[i]), retention_pct=rounded(values[i]))

    events = []
    for t, names in markers.items():
        i = bisect_left(times, t)
        event = dict(names=names, time_s=rounded(t), frame=int(t * Fraction(timing['fps'])))
        if i < len(times) and times[i] == t:
            event['retention_pct'] = rounded(values[i])
        else:
            event['before'] = point(i - 1) if i else None
            event['after'] = point(i) if i < len(times) else None
        events.append(event)

    def interval(i, j):
        start = bisect_right(boundaries, times[i]) - 1
        stop = bisect_right(boundaries, times[j])
        return dict(start=point(i), stop=point(j), drop_pp=rounded(values[i] - values[j]),
                    duration_s=rounded(times[j] - times[i]), intervals=j - i,
                    active_at_start=markers[boundaries[start]] if start >= 0 else [],
                    markers_reached=[name for t in boundaries[start + 1:stop] for name in markers[t]])

    # Separate long sampling gaps from local changes. Also retain sustained falls split over samples.
    gaps, drops, runs = [], [], []
    start = None
    for i, step in enumerate(steps):
        if step > cadence * 2:
            gaps.append((i, i + 1))
        elif values[i] > values[i + 1]:
            drops.append((i, i + 1))
            if start is None:
                start = i
            continue
        if start is not None and i - start > 1:
            runs.append((start, i))
        start = None
    if start is not None and len(steps) - start > 1:
        runs.append((start, len(steps)))
    if gaps:
        warnings.append('Long intervals excluded from local rankings. Inspect sampling_gaps separately.')

    def ranked(pairs):
        pairs = [(i, j) for i, j in pairs if values[i] - values[j] >= args.min_drop]
        pairs.sort(key=lambda pair: values[pair[1]] - values[pair[0]])
        return [interval(i, j) for i, j in pairs[:args.top]]

    curve = dict(file=args.curve.name, sha256=hashlib.sha256(raw).hexdigest(), **columns)
    return dict(version=args.version, curve=curve, timing=timing, duration_s=rounded(duration) if duration else None,
                samples=len(times), first=point(0), last=point(-1), median_step_s=rounded(cadence),
                markers=events, min_drop_pp=rounded(args.min_drop), top=args.top,
                largest_drops=ranked(drops), sustained_drops=ranked(runs),
                sampling_gaps=[interval(i, j) for i, j in gaps], warnings=warnings)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('curve', type=Path, help='CSV or TSV with a header, one time series')
    parser.add_argument('--timing', type=Path, help='Published version of src/timing.json')
    parser.add_argument('--version', help='Published cut label for the report')
    parser.add_argument('--duration', help='Full running time in seconds or HH:MM:SS')
    parser.add_argument('--time-column', help='Exact header for elapsed video position')
    parser.add_argument('--value-column', help='Exact header for absolute retention')
    parser.add_argument('--time-unit', choices=['auto', 'seconds', 'percent', 'ratio'], default='auto')
    parser.add_argument('--value-unit', choices=['auto', 'percent', 'ratio'], default='auto')
    parser.add_argument('--encoding', help='Text encoding, e.g. cp1251 (default UTF-8 or BOM UTF-16)')
    parser.add_argument('--delimiter', choices=DELIMITERS, help='Default: detect from the header')
    parser.add_argument('--skip-rows', type=int, default=0, help='Metadata lines before the header')
    parser.add_argument('--top', type=int, default=3, help='Maximum entries per ranked list')
    parser.add_argument('--min-drop', default='0', help='Minimum change in percentage points')
    parser.add_argument('--out', type=Path, help='New local JSON file (default: stdout)')
    args = parser.parse_args()
    if args.top <= 0 or args.skip_rows < 0:
        parser.error('Use --top > 0 and --skip-rows >= 0')
    try:
        args.min_drop = number(args.min_drop)
        result = json.dumps(analyse(args), ensure_ascii=False, indent=2, allow_nan=False)
        if args.out:
            if args.out.suffix.lower() != '.json':
                raise ValueError('Choose an unused .json path for --out')
            args.out.parent.mkdir(exist_ok=True, parents=True)
            with args.out.open('x', encoding='utf-8') as f:
                f.write(result + '\n')
        else:
            print(result)
    except (OSError, ValueError, LookupError, csv.Error, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
