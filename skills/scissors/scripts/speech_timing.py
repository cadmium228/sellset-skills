"""Derive ducking, Remotion pages, reveal-safe subtitles and stable caption placement."""
import argparse
from bisect import bisect_left, bisect_right
from fractions import Fraction
from itertools import accumulate
import json
import math
from pathlib import Path
import re
import sys


def validate_words(data):
    """Require real, ordered word intervals. Never infer them from caption holds."""
    if not isinstance(data, dict):
        raise ValueError('Expected a word track object')
    duration, words = data.get('duration_ms'), data.get('words')
    if type(duration) is not int or duration <= 0 or not isinstance(words, list) or not words:
        raise ValueError('Provide a positive integer duration_ms and a nonempty words list')
    previous = 0
    for index, word in enumerate(words, 1):
        if not isinstance(word, dict) or not isinstance(word.get('text'), str) or not word['text'].strip():
            raise ValueError(f'Word {index} needs text')
        start, end = word.get('start_ms'), word.get('end_ms')
        if type(start) is not int or type(end) is not int or not previous <= start < end <= duration:
            raise ValueError(f'Check the order and millisecond boundaries of word {index}')
        previous = start
    return words


def project_rate(timing):
    if not isinstance(timing, dict):
        raise ValueError('Expected a timing.json object')
    try:
        fps = Fraction(str(timing.get('fps')))
    except (ValueError, ZeroDivisionError):
        raise ValueError('Invalid fps in timing.json') from None
    frames = timing.get('frames')
    if not 0 < fps <= 1000 or type(frames) is not int or frames <= 0:
        raise ValueError('Check fps and frames in timing.json')
    return fps


# Fish writes seconds as doubles. Compare on the frame clock even for fractional fps.
_FISH_FRAME_EPSILON = Fraction(1, 10**7)


def _check_clip_timing(line, markers, fps):
    """Reconcile the source clock with the edit before trusting project-time segments."""
    line_id, name = line['id'], line.get('onsetMarker')
    anchored = 'onsetMarker' in line or 'sourceOnset' in line
    if anchored and ('startMarker' in line or not isinstance(name, str) or name not in markers):
        raise ValueError(f'Check onsetMarker for Fish clip {line_id!r}. Use one marker type per clip.')
    # Older segment-only exports may not carry a source clock.
    if not anchored and 'sourceDuration' not in line and 'playbackRate' not in line:
        return

    def positive(key):
        value = line.get(key)
        if type(value) not in (int, float) or not 0 < value < math.inf:
            raise ValueError(f'Expected a positive finite {key} for Fish clip {line_id!r}')
        return Fraction(str(value))

    duration = positive('sourceDuration')
    frames_per_source_second = fps / positive('playbackRate')
    first = Fraction(str(line['start'])) * fps
    stop = Fraction(str(line['end'])) * fps
    if abs(first + duration * frames_per_source_second - stop) > _FISH_FRAME_EPSILON:
        raise ValueError(f'Check sourceDuration and playbackRate against the end of Fish clip {line_id!r}')
    if not anchored:
        return
    onset = positive('sourceOnset')
    if onset >= duration or not first < markers[name] < stop:
        raise ValueError(f'Word onset must be inside Fish clip {line_id!r}. Check source seconds.')
    if abs(first + onset * frames_per_source_second - markers[name]) > _FISH_FRAME_EPSILON:
        raise ValueError(f'Check sourceOnset and playbackRate for Fish clip {line_id!r} at {name!r}')


def fish_intervals(track, timing):
    """Fish segment boundaries are already on the project clock, even after a speed edit."""
    from caption_layout import marker_frame

    fps = project_rate(timing)
    frames = timing['frames']
    if not isinstance(track, dict) or not isinstance(track.get('summary'), dict):
        raise ValueError('Use a Fish sync-timeline export, not a batch manifest or raw clip timings')
    summary, lines = track['summary'], track.get('lines')
    if not isinstance(lines, list) or not lines or len(lines) != summary.get('clipCount'):
        raise ValueError('Incomplete Fish timeline. Check summary.clipCount and lines')
    for key in ('overrunIds', 'overlapIds', 'missingTimingIds'):
        if summary.get(key) != []:
            raise ValueError(f'Check Fish timeline {key}: {summary.get(key)}. Resolve before import.')
    rates = [track[k] for k in ('fpsInput', 'fps') if k in track]
    if not rates or any(
            not math.isclose(project_rate(dict(fps=rate, frames=frames)), fps, rel_tol=1e-12) for rate in rates):
        raise ValueError('Fish and project fps differ. Rebuild the voice timeline at the project rate.')
    if track.get('projectFrames', frames) != frames:
        raise ValueError('Project length changed. Rebuild the Fish timeline.')
    markers = track.get('projectMarkers', {})
    if not isinstance(markers, dict):
        raise ValueError('Invalid Fish projectMarkers')
    for name, frame in markers.items():
        if type(frame) is not int or marker_frame(timing, name) != frame:
            raise ValueError(f'Voice marker {name!r} moved. Rebuild the Fish timeline.')

    def ms(value):
        if type(value) not in (int, float) or not 0 <= value < math.inf:
            raise ValueError(f'Invalid time in Fish line {line_id!r}')
        # A double such as 1001/30000 can fall just below the exact frame.
        pos = Fraction(str(value)) * fps
        nearest = round(pos)
        if abs(pos - nearest) < _FISH_FRAME_EPSILON:
            pos = nearest
        return pos * 1000 / fps

    intervals, seen = [], set()
    for line in lines:
        line_id = line.get('id') if isinstance(line, dict) else None
        if not isinstance(line_id, str) or not line_id.strip() or line_id.casefold() in seen:
            raise ValueError(f'Missing or duplicate Fish line ID: {line_id!r}')
        seen.add(line_id.casefold())
        start, end = ms(line.get('start')), ms(line.get('end'))
        if not start < end <= frames * 1000 / fps:
            raise ValueError(f'Fish clip {line_id!r} is empty or exceeds the project')
        if 'startMarker' in line:
            name = line['startMarker']
            if not isinstance(name, str) or name not in markers or start * fps != markers[name] * 1000:
                raise ValueError(f'Check startMarker for Fish clip {line_id!r}')
        _check_clip_timing(line, markers, fps)
        segments = line.get('segments')
        if not isinstance(segments, list) or not segments:
            raise ValueError(f'No speech timings for Fish line {line_id!r}')
        previous, count = start, len(intervals)
        for seg in segments:
            if not isinstance(seg, dict) or not isinstance(seg.get('text'), str):
                raise ValueError(f'Invalid speech segment in Fish line {line_id!r}')
            a, b = ms(seg.get('start')), ms(seg.get('end'))
            if not previous <= a <= b <= end:
                raise ValueError(f'Unordered or out-of-bounds speech in Fish line {line_id!r}')
            if b > a and seg['text'].strip():
                intervals.append((a, b))
            previous = a
        if count == len(intervals):
            raise ValueError(f'No usable speech in Fish line {line_id!r}')
    return sorted(intervals), markers


def speech_frames(words, timing, gap_ms, *, fish=None):
    fps = project_rate(timing)
    frames = timing['frames']
    if gap_ms < 0:
        raise ValueError('Use a nonnegative gap in milliseconds')
    duration_ms = math.ceil(frames * 1000 / fps)
    result = {'fps': float(fps), 'frames': frames}
    if fish is not None:
        intervals, markers = fish_intervals(fish, timing)
        if markers:
            result['speechMarkers'] = markers
    else:
        intervals = ((w['start_ms'], w['end_ms']) for w in words)
    spans = []
    for a, b in intervals:
        if b > duration_ms:
            raise ValueError(f'Word ending at {b} ms exceeds the project. Use the final edited speech.')
        if spans and a - spans[-1][1] <= gap_ms:
            spans[-1][1] = max(b, spans[-1][1])
        else:
            spans.append([a, b])
    # Cover every frame touched by speech. Caption visibility uses exact ms instead.
    speech = []
    for a, b in spans:
        start = math.floor(a * fps / 1000)
        end = min(frames, math.ceil(b * fps / 1000))
        if speech and start <= speech[-1][1]:
            speech[-1][1] = max(end, speech[-1][1])
        else:
            speech.append([start, end])
    result['speech'] = speech
    return result


def linked_speech(plan, base, timing):
    """Read only ducking inputs. Caption spelling and layout do not affect the SFX cache."""
    if 'speech' in plan:
        raise ValueError('Choose either speech or speech_file in cues.json')
    path = plan['speech_file']
    if not isinstance(path, str) or not path.strip():
        raise ValueError('speech_file needs a path relative to cues.json')
    track = read(base / path)
    fps = project_rate(timing)
    if (not isinstance(track, dict) or track.get('frames') != timing['frames']
            or not math.isclose(project_rate(track), fps, rel_tol=1e-12)):
        raise ValueError('speech_file fps or frame count differs from the project')
    markers = track.get('speechMarkers', {})
    if not isinstance(markers, dict) or not isinstance(timing.get('markers', {}), dict):
        raise ValueError('Invalid speechMarkers in speech_file')
    for name, frame in markers.items():
        if type(frame) is not int or timing.get('markers', {}).get(name) != frame:
            raise ValueError(f'Voice marker {name!r} changed. Rebuild the speech track.')
    spans = track.get('speech')
    if not isinstance(spans, list) or not spans:
        raise ValueError('speech_file needs speech intervals. Caption holds cannot drive ducking.')
    for span in spans:
        if (not isinstance(span, list) or len(span) != 2 or not all(type(v) is int for v in span)
                or not 0 <= span[0] < span[1] <= timing['frames']):
            raise ValueError(f'Invalid speech_file interval: {span}')
    return spans, markers


def caption(text, start, end):
    return {'text': text, 'startMs': start, 'endMs': end, 'timestampMs': None, 'confidence': None}


def normalized(text):
    return text.casefold().strip('.,!?;:…«»"“”()—–')


def aligned_tokens(text, words):
    """Match one cue in spoken order. Keep the proofreader's exact text and line breaks."""
    matches = [m for m in re.finditer(r'\S+', text) if normalized(m.group())]
    spoken = [w for w in words if normalized(w['text'])]
    if len(matches) != len(spoken):
        return []
    tokens = []
    cursor = 0
    for match, word in zip(matches, spoken):
        if normalized(match.group()) != normalized(word['text']):
            return []
        if tokens and tokens[-1]['endMs'] > word['start_ms']:
            return []
        tokens.append(caption(text[cursor:match.end()], word['start_ms'], word['end_ms']))
        cursor = match.end()
    if tokens:
        tokens[-1]['text'] += text[cursor:]
    return tokens


def caption_pages(words, path, duration, *, require_highlights=False):
    from check_captions import check

    cues = []
    if check(path, duration, None, pages=cues):
        raise ValueError('Correct the caption errors first')
    starts = [word['start_ms'] for word in words]
    pages, plain = [], []
    covered = 0
    skipped = []
    for index, (start, end, text) in enumerate(cues, 1):
        if pages and start < pages[-1]['endMs']:
            raise ValueError('CaptionLayer needs nonoverlapping cues. Use separate layers for simultaneous speakers.')
        first, stop = bisect_left(starts, start), bisect_left(starts, end)
        if require_highlights:
            skipped.extend(i + 1 for i in range(covered, first) if normalized(words[i]['text']))
            covered = stop
        tokens = aligned_tokens(text, words[first:stop])
        if tokens and tokens[-1]['endMs'] > end:
            tokens = []
        if not tokens:
            plain.append(index)
        pages.append({**caption(text, start, end), 'tokens': tokens})
    if require_highlights:
        skipped.extend(i + 1 for i in range(covered, len(words)) if normalized(words[i]['text']))
        if skipped:
            raise ValueError(f'Words outside all caption cues ({len(skipped)}), first word numbers: {skipped[:10]}')
    if plain and words:
        if require_highlights:
            raise ValueError(f'Word highlighting needs manual alignment for cues: {plain}')
        print(f'Plain captions without reliable word alignment ({len(plain)}), first cue numbers: {plain[:10]}')
    return pages


def protect_reveals(pages, words, timing, markers):
    """Split only at verified word boundaries. Never infer the answer from its spelling."""
    from caption_layout import marker_frame

    fps = Fraction(str(timing['fps']))
    spoken = [word for word in words if normalized(word['text'])]
    starts = [word['start_ms'] for word in spoken]
    # One prefix maximum handles overlapping words without rescanning the track per marker.
    prior_ends = list(accumulate((w['end_ms'] for w in spoken), max, initial=0))
    page_starts = [page['startMs'] for page in pages]
    cuts = {}
    for name in dict.fromkeys(markers):
        frame = marker_frame(timing, name)
        at = math.ceil(frame * 1000 / fps)
        word_index = bisect_left(starts, at)
        if word_index == len(spoken):
            raise ValueError(f'No spoken word at or after marker {name!r}. Check the edited dialogue.')
        onset = starts[word_index]
        # A continuous phrase may have no gap. Put the marker on the frame
        # containing the answer onset, even when the previous word ends there.
        if onset * fps >= (frame + 1) * 1000 and prior_ends[word_index] > at:
            raise ValueError(f'Marker {name!r} falls inside speech. Mark the frame containing the answer onset.')
        i = bisect_right(page_starts, onset) - 1
        if i < 0 or onset >= pages[i]['endMs']:
            raise ValueError(f'Marker {name!r}: no caption covering the word at {onset} ms')
        for k in range(max(0, bisect_right(page_starts, at) - 1), i + 1):
            if pages[k]['endMs'] > at and not pages[k]['tokens']:
                raise ValueError(f'Marker {name!r}: align cue {k + 1} with the verified words before splitting')
        tokens = pages[i]['tokens']
        index = next((j for j, token in enumerate(tokens) if token['startMs'] == onset), None)
        if index is None:
            raise ValueError(f'Marker {name!r}: verify the word at {onset} ms in cue {i + 1}')
        cuts.setdefault(i, set()).add(index)
        print(f'Protect {name}: input cue {i + 1}, word {word_index + 1} at {onset} ms')

    result = []
    for i, page in enumerate(pages):
        if i not in cuts:
            result.append(page)
            continue
        tokens = [dict(token) for token in page['tokens']]
        # A separator at the end of the proofreader's previous line belongs
        # there. Do not strand a dash on a line by itself above the answer.
        for index in cuts[i]:
            if index:
                before, newline, after = tokens[index]['text'].partition('\n')
                if newline and before.strip() and not normalized(before.strip()):
                    tokens[index - 1]['text'] += before
                    tokens[index]['text'] = after
        boundaries = sorted(cuts[i] | {0, len(tokens)})
        for a, b in zip(boundaries, boundaries[1:]):
            start = tokens[a]['startMs'] if a in cuts[i] else page['startMs']
            end = tokens[b]['startMs'] if b < len(tokens) else page['endMs']
            part = tokens[a:b]
            if a:
                part[0] = {**part[0], 'text': part[0]['text'].lstrip()}
            result.append({**caption(''.join(token['text'] for token in part), start, end), 'tokens': part})
    return result


def check_visible_pages(pages, timing, require_highlights=False):
    """Check the final splits. Rounding the last millisecond can add a phantom frame."""
    fps, frames = project_rate(timing), timing['frames']

    def visible(item):
        first = math.ceil(item['startMs'] * fps / 1000)
        stop = min(frames, math.ceil(item['endMs'] * fps / 1000))
        return first < stop

    for index, page in enumerate(pages, 1):
        if not visible(page):
            raise ValueError(f'Cue {index} at {page["startMs"]} ms has no visible frame. Check the caption breaks.')
        if require_highlights:
            for number, token in enumerate(page['tokens'], 1):
                if not visible(token):
                    raise ValueError(f'Cue {index}, word {number} at {token["startMs"]} ms has no visible '
                                     'highlight frame. Check the word boundaries against the recording.')


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('words', type=Path, nargs='?', help='Edited speech word JSON for highlights or ducking')
    parser.add_argument('--fish-timeline', type=Path, help='Fish sync-timeline JSON for segment-level ducking')
    parser.add_argument('--timing', type=Path, help='Project timing.json for speech frame intervals')
    parser.add_argument('--gap-ms', type=int, default=120, help='Bridge gaps up to this length for ducking only')
    parser.add_argument('--captions', type=Path, help='Proofread plain SRT or VTT for Remotion')
    parser.add_argument('--require-highlights', action='store_true', help='Report every unmatched cue and stop')
    parser.add_argument('--protect', action='append', metavar='MARKER',
                        help='Hide the first word at/after a named marker until its onset. Repeat for more reveals')
    parser.add_argument('--srt-out', type=Path, help='New SRT matching the final pages. Required with --protect')
    parser.add_argument('--regions', type=Path, help='Scene rectangles to keep clear in CaptionLayer')
    parser.add_argument('--out', type=Path, required=True, help='New derived JSON file')
    args = parser.parse_args()
    if (args.require_highlights or args.srt_out) and not args.captions:
        parser.error('--require-highlights and --srt-out need --captions')
    if (args.protect or args.regions) and not (args.timing and args.captions):
        parser.error('--protect and --regions need --timing and --captions')
    if args.protect and not args.srt_out:
        parser.error('--protect needs --srt-out so both caption formats share the same boundaries')
    if args.fish_timeline and (args.words or not args.timing):
        parser.error('Use --fish-timeline with --timing instead of the positional word JSON')
    if not args.words and (args.protect or args.require_highlights):
        parser.error('Provide verified word JSON for reveals or highlights. Fish segments can cover whole phrases.')
    if not (args.words or args.fish_timeline or args.captions):
        parser.error('Provide word JSON, --fish-timeline or --captions')
    if not args.timing and not args.captions:
        parser.error('Provide --timing, --captions or both')
    for path, ext in [(args.out, '.json'), (args.srt_out, '.srt')]:
        if path is None:
            continue
        if path.suffix.lower() != ext or path.exists() or path.is_symlink():
            parser.error(f'Choose an unused {ext} output file')
        if path.resolve().is_relative_to((Path.home() / '.cache' / 'gigaam').resolve()):
            parser.error('Keep transcripts out of the GigaAM cache')
    if args.srt_out and (args.out.resolve() in args.srt_out.resolve().parents
                         or args.srt_out.resolve() in args.out.resolve().parents):
        parser.error('A caption file cannot also be an output directory')
    words = validate_words(read(args.words)) if args.words else []
    timing = read(args.timing) if args.timing else None
    fish = read(args.fish_timeline) if args.fish_timeline else None
    if args.fish_timeline and not isinstance(fish, dict):
        parser.error('Expected a Fish timeline JSON object')
    result = speech_frames(words, timing, args.gap_ms, fish=fish) if args.timing else {}
    if args.timing and not words and not args.fish_timeline:
        del result['speech']
    if args.captions:
        duration = result['frames'] / result['fps'] if args.timing else None
        pages = caption_pages(words, args.captions, duration, require_highlights=args.require_highlights)
        used = set(args.protect or ()).union(result.get('speechMarkers', {}))
        if args.protect:
            pages = protect_reveals(pages, words, timing, args.protect)
        if args.timing:
            check_visible_pages(pages, timing, args.require_highlights)
        if args.regions:
            from caption_layout import position_pages
            regions = read(args.regions)
            result['layout'] = position_pages(pages, timing, regions)
            used.update(scene['from'] for scene in regions['scenes'])
        if used:
            result['markers'] = {name: timing['markers'][name] for name in sorted(used)}
        result['pages'] = pages
    args.out.parent.mkdir(parents=True, exist_ok=True)
    if args.srt_out:
        from speech_cues import render_cues
        subtitle = render_cues((p['startMs'], p['endMs'], p['text']) for p in pages)
        args.srt_out.parent.mkdir(parents=True, exist_ok=True)
        with args.srt_out.open('x', encoding='utf-8', newline='\n') as output:
            output.write(subtitle)
        print(args.srt_out)
    with args.out.open('x', encoding='utf-8', newline='\n') as output:
        json.dump(result, output, ensure_ascii=False, indent=2)
        output.write('\n')
    print(args.out)


if __name__ == '__main__':
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    try:
        main()
    except (OSError, ValueError) as exc:
        sys.exit(f'Speech timing: {exc}')
