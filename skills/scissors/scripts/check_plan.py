"""Проверить план удержания, маркеры таймлайна и согласованность звуковых подсказок."""
from __future__ import annotations

import argparse
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

REQUIRED_SECTIONS = (
    'Контракт со зрителем',
    'Обещание и расплата',
    'Смысловые биты',
    'Проверка перед монтажом',
    'Гипотеза для следующей версии',
)
REQUIRED_FIELDS = (
    'Площадка и поверхность просмотра',
    'Для кого ролик',
    'Что зритель сможет',
    'Источники фактов и доказательств',
    'Первая реплика',
    'Первый кадр',
    'Раннее доказательство',
    'Расплата',
    'Проверка факта',
)
REQUIRED_MARKERS = ('hook', 'payoff', 'end')
CHECKBOX_RE = re.compile(r'^\s*-\s*\[([ xX])\]\s+(.*)$')
FIELD_RE = re.compile(r'^\s*-\s+([^:]+):\s*(.*)$')
HEADING_RE = re.compile(r'^\s*#{2,3}\s+(.+?)\s*$')
PLACEHOLDER_RE = re.compile(r'\[([^\]\n]+)\]')
INLINE_CODE_RE = re.compile(r'`[^`]*`')
TABLE_SEPARATOR_RE = re.compile(r':?-{2,}:?')


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.notes: list[str] = []

    def error(self, message: str) -> None:
        self.errors.append(message)

    def warn(self, message: str) -> None:
        self.warnings.append(message)

    def note(self, message: str) -> None:
        self.notes.append(message)


def parse_fps(value) -> Fraction | None:
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        return None
    try:
        fps = Fraction(str(value))
    except (ValueError, ZeroDivisionError):
        return None
    if fps <= 0 or fps > 1000:
        return None
    return fps


def load_json(path: Path, label: str, report: Report):
    try:
        return json.loads(path.read_text(encoding='utf-8-sig')), None
    except OSError as exc:
        report.error(f'{label}: не удалось прочитать файл — {exc}')
        return None, exc
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        report.error(f'{label}: некорректный JSON — {exc}')
        return None, exc


def validate_timing(data, label: str, report: Report, *, project: bool = True):
    if not isinstance(data, dict):
        report.error(f'{label}: ожидается JSON-объект тайминга')
        return None

    if project:
        for key in ('width', 'height'):
            value = data.get(key)
            if type(value) is not int or value <= 0:
                report.error(f'{label}: {key} должен быть положительным целым числом')

    fps = parse_fps(data.get('fps'))
    if fps is None:
        report.error(f'{label}: fps должен быть положительным числом или дробью вроде "30000/1001"')

    frames = data.get('frames')
    if type(frames) is not int or frames <= 0:
        report.error(f'{label}: frames должен быть положительным целым числом')
        frames = None

    if project:
        raw_markers = data.get('markers')
        if not isinstance(raw_markers, dict) or not raw_markers:
            report.error(f'{label}: markers должен быть непустым объектом с именами событий и номерами кадров')
            raw_markers = {}
    else:
        raw_markers = data.get('markers', {})
        if not isinstance(raw_markers, dict):
            report.error(f'{label}: markers должен быть объектом с именами событий и номерами кадров')
            raw_markers = {}

    markers: dict[str, int] = {}
    for name, value in raw_markers.items():
        if not isinstance(name, str) or not name.strip():
            report.error(f'{label}: пустое имя маркера')
            continue
        if type(value) is not int:
            report.error(f'{label}: маркер {name} должен быть целым числом кадров')
            continue
        if frames is not None and not 0 <= value < frames:
            report.error(f'{label}: маркер {name}={value} вне таймлайна 0…{frames - 1}')
            continue
        markers[name] = value

    if project:
        for name in REQUIRED_MARKERS:
            if name not in raw_markers:
                report.error(f'{label}: нет обязательного маркера {name}')

        chain = ['hook'] + [name for name in ('proof', 'development') if name in markers] + ['payoff', 'end']
        for left, right in zip(chain, chain[1:]):
            if left not in markers or right not in markers:
                continue
            if right == 'payoff':
                if markers[left] >= markers[right]:
                    report.error(
                        f'{label}: {left} ({markers[left]}) должен идти раньше payoff ({markers[right]})'
                    )
            elif markers[left] > markers[right]:
                report.error(
                    f'{label}: {left} ({markers[left]}) не может идти позже {right} ({markers[right]})'
                )

        if 'hook' in markers and markers['hook'] != 0:
            report.warn(
                f"{label}: hook начинается с кадра {markers['hook']}, а не с 0 — "
                'первый кадр должен сразу начинать содержание'
            )
        if 'payoff' in markers and 'end' in markers and markers['payoff'] == markers['end']:
            report.warn(
                f"{label}: payoff и end совпадают на кадре {markers['end']} — "
                'проверь, нужен ли отдельный финальный бит'
            )

    if frames is not None and fps is not None:
        report.note(f'{label}: {frames} кадров × {float(fps):g} fps ≈ {frames / float(fps):.1f} с')

    return {
        'frames': frames,
        'fps': fps,
        'markers': markers,
        'names': {name for name in raw_markers if isinstance(name, str) and name.strip()},
    }


def validate_plan(path: Path, report: Report):
    try:
        text = path.read_text(encoding='utf-8-sig')
    except (OSError, UnicodeDecodeError) as exc:
        report.error(f'План: не удалось прочитать файл — {exc}')
        return None

    lines = text.splitlines()
    in_fence = False
    current_section = ''
    sections: list[str] = []
    fields: dict[str, tuple[int, str]] = {}
    checkboxes: list[tuple[int, str, str]] = []
    marker_rows: list[tuple[int, str]] = []

    for lineno, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith('```'):
            in_fence = not in_fence
            continue
        if in_fence:
            continue

        heading = HEADING_RE.match(line)
        if heading:
            current_section = heading.group(1).strip()
            sections.append(current_section)
            continue

        checkbox = CHECKBOX_RE.match(line)
        if checkbox:
            checkboxes.append((lineno, checkbox.group(1), checkbox.group(2).strip()))
        else:
            field = FIELD_RE.match(line)
            if field:
                fields[field.group(1).strip().lower()] = (lineno, field.group(2).strip())
            elif stripped.startswith('|') and 'смысловые биты' in current_section.lower():
                cells = [cell.strip() for cell in stripped.strip('|').split('|')]
                if cells:
                    first = cells[0].strip('`').strip()
                    if (
                        first
                        and first.lower() != 'маркер'
                        and not TABLE_SEPARATOR_RE.fullmatch(first)
                        and re.fullmatch(r'[a-z][a-z0-9_-]*', first)
                    ):
                        marker_rows.append((lineno, first))

        scan = INLINE_CODE_RE.sub('', line)
        for match in PLACEHOLDER_RE.finditer(scan):
            content = match.group(1).strip()
            if not content or content.lower() == 'x' or content.isdigit():
                continue
            if match.end() < len(scan) and scan[match.end()] in '([':
                continue
            if not re.search(r'[A-Za-zА-Яа-яЁё]', content):
                continue
            report.error(f'План, строка {lineno}: не заполнена заглушка [{content}]')

    for required in REQUIRED_SECTIONS:
        if not any(required.lower() in section.lower() for section in sections):
            report.error(f'План: нет раздела «{required}»')

    for required in REQUIRED_FIELDS:
        found = None
        for label, value in fields.items():
            if required.lower() in label:
                found = (label, value)
                break
        if found is None:
            report.error(f'План: нет поля «{required}»')
        else:
            label, (lineno, value) = found
            if not value:
                report.error(f'План, строка {lineno}: пустое поле «{label}»')

    if not checkboxes:
        report.error('План: в разделе «Проверка перед монтажом» нет пунктов')
    for lineno, mark, text in checkboxes:
        if mark == ' ':
            report.error(f'План, строка {lineno}: не отмечен пункт проверки — {text}')

    plan_markers: set[str] = set()
    seen: set[str] = set()
    for lineno, name in marker_rows:
        if name in seen:
            report.error(f'План, строка {lineno}: маркер «{name}» указан в таблице повторно')
            continue
        seen.add(name)
        plan_markers.add(name)

    for required in REQUIRED_MARKERS:
        if required not in plan_markers:
            report.error(f'План: в таблице «Смысловые биты» нет обязательного маркера «{required}»')

    return {'markers': plan_markers}


def validate_cues(path: Path, base_timing_path: Path | None, timing_info, report: Report):
    data, _ = load_json(path, 'cues.json', report)
    if data is None:
        return
    if not isinstance(data, dict):
        report.error('cues.json: ожидается JSON-объект')
        return

    tinfo = None
    if 'timing' in data:
        if any(key in data for key in ('fps', 'frames', 'markers')):
            report.error('cues.json: при наличии timing не задавай fps, frames и markers')
        timing_value = data['timing']
        if not isinstance(timing_value, str) or not timing_value.strip():
            report.error('cues.json: timing должен быть строкой с путём к файлу тайминга')
        else:
            timing_path = (path.parent / timing_value).resolve()
            if not timing_path.is_file():
                report.error(f'cues.json: не найден файл тайминга {timing_value}')
            elif base_timing_path is not None and timing_path == base_timing_path.resolve():
                tinfo = timing_info
            else:
                other, _ = load_json(timing_path, f'cues.json → {timing_value}', report)
                if other is not None:
                    tinfo = validate_timing(other, f'cues.json → {timing_value}', report)
    else:
        tinfo = validate_timing(data, 'cues.json', report, project=False)

    cues = data.get('cues')
    if not isinstance(cues, list) or not cues:
        report.error('cues.json: ожидается непустой список cues')
        cues = []

    frames = tinfo.get('frames') if tinfo else None
    markers = tinfo.get('markers', {}) if tinfo else None

    for index, raw in enumerate(cues, 1):
        if not isinstance(raw, dict):
            report.error(f'cues.json: событие {index} должно быть объектом')
            continue
        has_frame = 'frame' in raw
        has_marker = 'marker' in raw
        if has_frame == has_marker:
            report.error(f'cues.json: событие {index} — укажи ровно одно из frame или marker')
        if ('id' in raw) == ('file' in raw):
            report.error(f'cues.json: событие {index} — укажи ровно одно из id или file')

        if has_marker:
            marker = raw['marker']
            if not isinstance(marker, str):
                report.error(f'cues.json: событие {index} — marker должен быть строкой')
            else:
                offset = raw.get('offset_frames', 0)
                if type(offset) is not int:
                    report.error(f'cues.json: событие {index} — offset_frames должен быть целым числом')
                    offset = 0
                if markers is not None:
                    if marker not in markers:
                        report.error(f'cues.json: событие {index} — неизвестный маркер «{marker}»')
                    else:
                        frame = markers[marker] + offset
                        if frames is not None and not 0 <= frame < frames:
                            report.error(
                                f'cues.json: событие {index} — кадр {frame} вне таймлайна 0…{frames - 1}'
                            )
        elif has_frame:
            if 'offset_frames' in raw:
                report.error(f'cues.json: событие {index} — offset_frames можно использовать только с marker')
            frame = raw['frame']
            if type(frame) is not int:
                report.error(f'cues.json: событие {index} — frame должен быть целым числом')
            elif frames is not None and not 0 <= frame < frames:
                report.error(f'cues.json: событие {index} — кадр {frame} вне таймлайна 0…{frames - 1}')

    speech = data.get('speech', [])
    if not isinstance(speech, list):
        report.error('cues.json: speech должен быть списком пар кадров или маркеров')
        speech = []
    for index, span in enumerate(speech, 1):
        if not isinstance(span, list) or len(span) != 2:
            report.error(f'cues.json: интервал речи {index} — нужна пара [начало, конец)')
            continue
        resolved: list[int] = []
        valid = True
        for point in span:
            if isinstance(point, str):
                if markers is None:
                    valid = False
                    resolved.append(0)
                elif point not in markers:
                    report.error(f'cues.json: интервал речи {index} — неизвестный маркер «{point}»')
                    valid = False
                    resolved.append(0)
                else:
                    resolved.append(markers[point])
            elif type(point) is int:
                resolved.append(point)
            else:
                report.error(f'cues.json: интервал речи {index} — ожидаются кадры или имена маркеров')
                valid = False
                resolved.append(0)
        if not valid:
            continue
        start, end = resolved
        if not 0 <= start < end:
            report.error(f'cues.json: интервал речи {index} — нужно 0 ≤ начало < конец')
        elif frames is not None and end > frames:
            report.error(f'cues.json: интервал речи {index} — конец {end} выходит за {frames} кадров')

    report.note(f'cues.json: {len(cues)} событий, {len(speech)} интервалов речи')


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        'project', type=Path, nargs='?', default=Path.cwd(),
        help='Корень проекта (папка с src/) или сама папка src',
    )
    parser.add_argument('--plan', type=Path, help='Путь к hook-plan.md')
    parser.add_argument('--timing', type=Path, help='Путь к timing.json')
    parser.add_argument('--cues', type=Path, help='Путь к cues.json')
    parser.add_argument('--strict', action='store_true', help='Считать предупреждения ошибками')
    args = parser.parse_args(argv)

    project = args.project.resolve()
    if (project / 'src').is_dir():
        src = project / 'src'
    elif any((project / name).exists() for name in ('hook-plan.md', 'timing.json', 'cues.json')):
        src = project
    else:
        src = project / 'src'

    plan_path = args.plan or src / 'hook-plan.md'
    timing_path = args.timing or src / 'timing.json'
    cues_path = args.cues or src / 'cues.json'

    report = Report()
    plan_info = None
    timing_info = None

    if not plan_path.is_file():
        report.error(f'Не найден план {plan_path}. Скопируй assets/hook-plan.md в src/hook-plan.md.')
    else:
        plan_info = validate_plan(plan_path, report)

    if not timing_path.is_file():
        report.error(f'Не найден тайминг {timing_path}. Добавь маркеры по инструкции scissors (src/timing.json).')
    else:
        timing_data, _ = load_json(timing_path, timing_path.name, report)
        if timing_data is not None:
            timing_info = validate_timing(timing_data, timing_path.name, report)

    if plan_info and timing_info:
        timing_names = timing_info.get('names', timing_info['markers'])
        for name in sorted(plan_info['markers']):
            if name not in timing_names:
                report.error(f'Маркеры: «{name}» из hook-plan.md отсутствует в timing.json')

    if cues_path.is_file():
        validate_cues(cues_path, timing_path if timing_path.is_file() else None, timing_info, report)

    for line in report.errors:
        print('Ошибка:', line)
    for line in report.warnings:
        print('Предупреждение:', line)
    for line in report.notes:
        print(line)

    failed = bool(report.errors) or (args.strict and bool(report.warnings))
    if failed:
        if args.strict and report.warnings:
            print('Режим --strict: предупреждения считаются ошибками.')
        print(f'Итог: ошибок {len(report.errors)}, предупреждений {len(report.warnings)}. Есть что исправить.')
        return 1
    print(f'Итог: ошибок 0, предупреждений {len(report.warnings)}. План и тайминг согласованы.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
