"""Check the viewer retention plan, timeline markers, and sound cues for consistency."""
from __future__ import annotations

import argparse
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

# Accept headings and field labels from existing Russian projects as well.
STORY_BEATS = ('Story beats', 'Смысловые биты')
REQUIRED_SECTIONS = (
    ('Viewer contract', 'Контракт со зрителем'),
    ('Promise and payoff', 'Обещание и расплата'),
    STORY_BEATS,
    ('Pre-edit checklist', 'Проверка перед монтажом'),
    ('Hypothesis for the next version', 'Гипотеза для следующей версии'),
)
REQUIRED_FIELDS = (
    ('Platform and viewing surface', 'Площадка и поверхность просмотра'),
    ('Target viewer', 'Для кого ролик'),
    ('What the viewer will be able to', 'Что зритель сможет'),
    ('Sources and evidence', 'Источники фактов и доказательств'),
    ('Opening line', 'Первая реплика'),
    ('First frame', 'Первый кадр'),
    ('Early proof', 'Раннее доказательство'),
    ('Payoff', 'Расплата'),
    ('Fact check', 'Проверка факта'),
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
    if isinstance(value, bool) or not isinstance(value, (int, float, str, Fraction)):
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
        report.error(f'{label}: could not read the file — {exc}')
        return None, exc
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        report.error(f'{label}: invalid JSON — {exc}')
        return None, exc


def validate_timing(data, label: str, report: Report, *, project: bool = True):
    if not isinstance(data, dict):
        report.error(f'{label}: expected a JSON timing object')
        return None

    if project:
        for key in ('width', 'height'):
            value = data.get(key)
            if type(value) is not int or value <= 0:
                report.error(f'{label}: {key} must be a positive integer')

    fps = parse_fps(data.get('fps'))
    if fps is None:
        report.error(f'{label}: fps must be a positive number or a fraction such as "30000/1001"')

    frames = data.get('frames')
    if type(frames) is not int or frames <= 0:
        report.error(f'{label}: frames must be a positive integer')
        frames = None

    if project:
        raw_markers = data.get('markers')
        if not isinstance(raw_markers, dict) or not raw_markers:
            report.error(f'{label}: markers must be a nonempty object mapping event names to frame numbers')
            raw_markers = {}
    else:
        raw_markers = data.get('markers', {})
        if not isinstance(raw_markers, dict):
            report.error(f'{label}: markers must be an object mapping event names to frame numbers')
            raw_markers = {}

    markers: dict[str, int] = {}
    for name, value in raw_markers.items():
        if not isinstance(name, str) or not name.strip():
            report.error(f'{label}: empty marker name')
            continue
        if type(value) is not int:
            report.error(f'{label}: marker {name} must be an integer frame number')
            continue
        if frames is not None and not 0 <= value < frames:
            report.error(f'{label}: marker {name}={value} is outside the timeline 0…{frames - 1}')
            continue
        markers[name] = value

    if project:
        for name in REQUIRED_MARKERS:
            if name not in raw_markers:
                report.error(f'{label}: missing required marker {name}')

        # The final shot may itself deliver the answer. Its tail runs to frames.
        chain = ['hook'] + [name for name in ('proof', 'development') if name in markers] + ['payoff', 'end']
        for left, right in zip(chain, chain[1:]):
            if left not in markers or right not in markers:
                continue
            if right == 'payoff':
                if markers[left] >= markers[right]:
                    report.error(
                        f'{label}: {left} ({markers[left]}) must precede payoff ({markers[right]})'
                    )
            elif markers[left] > markers[right]:
                report.error(
                    f'{label}: {left} ({markers[left]}) cannot come after {right} ({markers[right]})'
                )

        if 'hook' in markers and markers['hook'] != 0:
            report.warn(
                f"{label}: hook starts at frame {markers['hook']} instead of 0 — "
                'start the content on the very first frame'
            )

    if frames is not None and fps is not None:
        report.note(f'{label}: {frames} frames at {float(fps):g} fps ≈ {frames / float(fps):.1f} s')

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
        report.error(f'Plan: could not read the file — {exc}')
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
            elif stripped.startswith('|') and any(name.lower() in current_section.lower() for name in STORY_BEATS):
                cells = [cell.strip() for cell in stripped.strip('|').split('|')]
                if cells:
                    first = cells[0].strip('`').strip()
                    if (
                        first
                        and first.lower() not in ('marker', 'маркер')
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
            report.error(f'Plan, line {lineno}: unfilled placeholder [{content}]')

    for required, legacy in REQUIRED_SECTIONS:
        if not any(required.lower() in section.lower() or legacy.lower() in section.lower() for section in sections):
            report.error(f'Plan: missing section “{required}”')

    for required, legacy in REQUIRED_FIELDS:
        found = None
        for label, value in fields.items():
            if required.lower() in label or legacy.lower() in label:
                found = (label, value)
                break
        if found is None:
            report.error(f'Plan: missing field “{required}”')
        else:
            label, (lineno, value) = found
            if not value:
                report.error(f'Plan, line {lineno}: empty field “{label}”')

    if not checkboxes:
        report.error('Plan: the pre-edit checklist has no items')
    for lineno, mark, text in checkboxes:
        if mark == ' ':
            report.error(f'Plan, line {lineno}: unchecked item — {text}')

    plan_markers: set[str] = set()
    seen: set[str] = set()
    for lineno, name in marker_rows:
        if name in seen:
            report.error(f'Plan, line {lineno}: duplicate marker “{name}” in the table')
            continue
        seen.add(name)
        plan_markers.add(name)

    for required in REQUIRED_MARKERS:
        if required not in plan_markers:
            report.error(f'Plan: the story beats table is missing the required marker “{required}”')

    return {'markers': plan_markers}


def sound_alignment(project, audio, names):
    """Compare only timing consumed by SoundLayer, including speech ducking markers."""
    if any(not isinstance(t, dict) or not isinstance(t.get('markers', {}), dict) for t in (project, audio)):
        return ['expected a project and audio timeline with named markers']
    issues = []
    project_fps, audio_fps = (parse_fps(t.get('fps')) for t in (project, audio))
    if project_fps is None or project_fps != audio_fps:
        issues.append(f"fps {audio.get('fps')} differs from project fps {project.get('fps')}")
    if type(project.get('frames')) is not int or audio.get('frames') != project['frames']:
        issues.append(f"frames {audio.get('frames')} differs from project frames {project.get('frames')}")
    expected, actual = project.get('markers', {}), audio.get('markers', {})
    for name in sorted(set(names), key=str):
        if name not in expected or name not in actual:
            issues.append(f'Unknown marker “{name}” in project or audio timing')
        elif type(expected[name]) is not int or expected[name] != actual[name]:
            issues.append(f'marker “{name}” at {actual[name]} differs from project frame {expected[name]}')
    return issues


def validate_cues(path: Path, base_timing_path: Path | None, timing_info, report: Report, *, linked=False):
    data, _ = load_json(path, 'cues.json', report)
    if data is None:
        return
    if not isinstance(data, dict):
        report.error('cues.json: expected a JSON object')
        return

    tinfo = None
    if 'timing' in data:
        if any(key in data for key in ('fps', 'frames', 'markers')):
            report.error('cues.json: omit fps, frames, and markers when timing is set')
        timing_value = data['timing']
        if not isinstance(timing_value, str) or not timing_value.strip():
            report.error('cues.json: timing must be a string containing the path to the timing file')
        else:
            timing_path = (path.parent / timing_value).resolve()
            if not timing_path.is_file():
                report.error(f'cues.json: timing file {timing_value} not found')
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
        report.error('cues.json: expected a nonempty cues list')
        cues = []

    frames = tinfo.get('frames') if tinfo else None
    markers = tinfo.get('markers', {}) if tinfo else None
    used = set()

    for index, raw in enumerate(cues, 1):
        if not isinstance(raw, dict):
            report.error(f'cues.json: cue {index} must be an object')
            continue
        has_frame = 'frame' in raw
        has_marker = 'marker' in raw
        if has_frame == has_marker:
            report.error(f'cues.json: cue {index} — specify exactly one of frame or marker')
        if ('id' in raw) == ('file' in raw):
            report.error(f'cues.json: cue {index} — specify exactly one of id or file')

        if has_marker:
            marker = raw['marker']
            if not isinstance(marker, str):
                report.error(f'cues.json: cue {index} — marker must be a string')
            else:
                offset = raw.get('offset_frames', 0)
                if type(offset) is not int:
                    report.error(f'cues.json: cue {index} — offset_frames must be an integer')
                    offset = 0
                if markers is not None:
                    used.add(marker)
                    if marker not in markers:
                        report.error(f'cues.json: cue {index} — unknown marker “{marker}”')
                    else:
                        frame = markers[marker] + offset
                        if frames is not None and not 0 <= frame < frames:
                            report.error(
                                f'cues.json: cue {index} — frame {frame} is outside the timeline 0…{frames - 1}'
                            )
        elif has_frame:
            if 'offset_frames' in raw:
                report.error(f'cues.json: cue {index} — offset_frames requires a marker')
            frame = raw['frame']
            if type(frame) is not int:
                report.error(f'cues.json: cue {index} — frame must be an integer')
            elif frames is not None and not 0 <= frame < frames:
                report.error(f'cues.json: cue {index} — frame {frame} is outside the timeline 0…{frames - 1}')

    speech = data.get('speech', [])
    if 'speech_file' in data and tinfo:
        from speech_timing import linked_speech
        try:
            speech, voice_markers = linked_speech(data, path.parent, tinfo)
            used.update(voice_markers)
        except (OSError, ValueError) as exc:
            report.error(f'cues.json: speech_file: {exc}')
            speech = []
    if not isinstance(speech, list):
        report.error('cues.json: speech must be a list of frame or marker pairs')
        speech = []
    for index, span in enumerate(speech, 1):
        if not isinstance(span, list) or len(span) != 2:
            report.error(f'cues.json: speech interval {index} — expected a [start, end) pair')
            continue
        resolved: list[int] = []
        valid = True
        for point in span:
            if isinstance(point, str):
                used.add(point)
                if markers is None:
                    valid = False
                    resolved.append(0)
                elif point not in markers:
                    report.error(f'cues.json: speech interval {index} — unknown marker “{point}”')
                    valid = False
                    resolved.append(0)
                else:
                    resolved.append(markers[point])
            elif type(point) is int:
                resolved.append(point)
            else:
                report.error(f'cues.json: speech interval {index} — expected frame numbers or marker names')
                valid = False
                resolved.append(0)
        if not valid:
            continue
        start, end = resolved
        if not 0 <= start < end:
            report.error(f'cues.json: speech interval {index} — expected 0 ≤ start < end')
        elif frames is not None and end > frames:
            report.error(f'cues.json: speech interval {index} — end {end} exceeds the duration of {frames} frames')

    if linked and timing_info and tinfo and timing_info is not tinfo:
        for issue in sound_alignment(timing_info, tinfo, used):
            report.error(f'SoundLayer: {issue}. Reference the project timing.json in cues.json.')
    report.note(f'cues.json: {len(cues)} cues, {len(speech)} speech intervals')


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        'project', type=Path, nargs='?', default=Path.cwd(),
        help='Project root (containing src/) or src itself',
    )
    parser.add_argument('--plan', type=Path, help='Path to hook-plan.md')
    parser.add_argument('--timing', type=Path, help='Path to timing.json')
    parser.add_argument('--cues', type=Path, help='Path to cues.json')
    parser.add_argument('--strict', action='store_true', help='Treat warnings as errors')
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
        report.error(f'Plan not found at {plan_path}. Copy assets/hook-plan.md to src/hook-plan.md.')
    else:
        plan_info = validate_plan(plan_path, report)

    if not timing_path.is_file():
        report.error(f'Timing file not found at {timing_path}. Follow the Scissors instructions to add markers in src/timing.json.')
    else:
        timing_data, _ = load_json(timing_path, timing_path.name, report)
        if timing_data is not None:
            timing_info = validate_timing(timing_data, timing_path.name, report)

    if plan_info and timing_info:
        timing_names = timing_info.get('names', timing_info['markers'])
        for name in sorted(plan_info['markers']):
            if name not in timing_names:
                report.error(f'Markers: “{name}” from hook-plan.md is missing from timing.json')

    linked = cues_path.resolve() == (src / 'cues.json').resolve() and (
        (src / 'SoundLayer.tsx').is_file() or (src / 'sound-studio.json').is_file())
    if cues_path.is_file():
        validate_cues(cues_path, timing_path if timing_path.is_file() else None, timing_info, report, linked=linked)
    elif linked:
        report.error(f'SoundLayer: missing cues file {cues_path}')

    for line in report.errors:
        print('Error:', line)
    for line in report.warnings:
        print('Warning:', line)
    for line in report.notes:
        print(line)

    failed = bool(report.errors) or (args.strict and bool(report.warnings))
    if failed:
        if args.strict and report.warnings:
            print('In --strict mode, warnings count as errors.')
        print(f'Summary: {len(report.errors)} errors, {len(report.warnings)} warnings. Fix the issues above.')
        return 1
    print(f'Summary: 0 errors, {len(report.warnings)} warnings. Plan and timing are consistent.')
    return 0


if __name__ == '__main__':
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    sys.exit(main())
