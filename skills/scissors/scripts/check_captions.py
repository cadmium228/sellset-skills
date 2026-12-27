"""Проверка структуры и времени субтитров SRT/WebVTT без изменения файла."""
from __future__ import annotations

import argparse
import html
import math
import re
from pathlib import Path


def positive(value: str) -> float:
    number = float(value)
    if not math.isfinite(number) or number <= 0:
        raise argparse.ArgumentTypeError('нужно конечное число больше нуля')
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


def check(path: Path, duration: float | None, max_cps: float | None) -> int:
    lines = path.read_text(encoding='utf-8-sig').split('\n')
    header = re.fullmatch(r'WEBVTT(?:[ \t].*)?', lines[0])
    suffix = path.suffix.lower()
    vtt = suffix == '.vtt' or (suffix != '.srt' and bool(header))
    errors, warnings, cues = [], [], []
    if vtt and not header:
        errors.append((1, 'нет заголовка WEBVTT'))
    if vtt and header and (len(lines) < 2 or lines[1].strip()):
        errors.append((2, 'после WEBVTT нужна пустая строка'))

    count = 0
    for block in blocks(lines):
        first, title = block[0]
        if vtt and ((first == 1 and header) or re.match(r'NOTE(?:[ \t]|$)', title)
                    or title in ('STYLE', 'REGION')):
            for line, text in block:
                if '-->' in text:
                    errors.append((line, 'стрелка в служебном блоке, проверь пустую строку'))
            continue

        count += 1
        offset = 0 if '-->' in title else 1
        if not vtt and offset and not re.fullmatch('[0-9]+', title):
            errors.append((first, 'вместо номера SRT найден посторонний текст'))
        elif not vtt and (not offset or title != str(count)):
            warnings.append((first, f'ожидался номер SRT {count}'))
        if offset >= len(block):
            errors.append((first, 'нет строки времени'))
            continue
        line, timing = block[offset]
        parts = timing.split()
        try:
            if len(parts) < 3 or parts[1] != '-->' or (not vtt and len(parts) != 3):
                raise ValueError
            if timing.count('-->') != 1:
                raise ValueError
            start, end = (milliseconds(value, vtt) for value in (parts[0], parts[2]))
        except ValueError:
            errors.append((line, 'неверный формат времени или разделитель -->'))
            continue

        body = []
        for number, text in block[offset + 1:]:
            if '-->' in text and (vtt or re.match(r'\d+:', text)):
                errors.append((number, 'проверь пустую строку между репликами'))
                break
            body.append(text)
        plain = html.unescape(re.sub(r'<(?:/?[a-zA-Z][^>]*|\d+:[^>]*)>', '', ' '.join(body)))
        visible = ' '.join(plain.split())
        if not visible:
            errors.append((line, 'пустая реплика'))
        if end <= start:
            errors.append((line, 'конец должен быть позже начала'))
            continue
        if duration is not None and end / 1000 > duration:
            errors.append((line, f'конец {end / 1000:.3f} с позже длительности {duration} с'))
        if cues and start < cues[-1][0]:
            errors.append((line, 'нарушен порядок начала реплик'))
        cps = len(visible) * 1000 / (end - start)
        if max_cps is not None and cps > max_cps:
            warnings.append((line, f'{cps:.2f} зн/с выше порога {max_cps}'))
        cues.append((start, end, line, cps))

    if not count:
        errors.append((1, 'нет реплик'))
    # Keep the furthest end, including when several shorter cues fit inside one.
    last_end = last_line = 0
    for start, end, line, _ in sorted(cues, key=lambda cue: cue[0]):
        if start < last_end:
            warnings.append((line, f'наложение на реплику из строки {last_line}'))
        if end > last_end:
            last_end, last_line = end, line
    for label, issues in [('Ошибка', errors), ('Предупреждение', warnings)]:
        for line, detail in sorted(issues):
            print(f'{label}, строка {line}: {detail}')
    print(f'{path.name}: реплик с корректным интервалом {len(cues)} из {count}, '
          f'ошибок {len(errors)}, предупреждений {len(warnings)}.')
    if cues:
        _, _, line, peak = max(cues, key=lambda cue: cue[3])
        print(f'Конец {last_end / 1000:.3f} с (строка {last_line}), '
              f'пик {peak:.2f} зн/с (строка {line}).')
    return int(bool(errors))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path, metavar='FILE', help='SRT или WebVTT в UTF-8')
    parser.add_argument('--duration', type=positive, metavar='SECONDS', help='длина видео в секундах')
    parser.add_argument('--max-cps', type=positive, metavar='N', help='предупреждать выше N знаков/с')
    args = parser.parse_args()
    try:
        return check(args.file, args.duration, args.max_cps)
    except (OSError, UnicodeError) as exc:
        print(f'Ошибка чтения {args.file}: {exc}')
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
