"""Derive ducking, Remotion pages, reveal-safe subtitles and stable caption placement."""
import argparse
from bisect import bisect_left, bisect_right
from fractions import Fraction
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


def speech_frames(words, timing, gap_ms):
    if not isinstance(timing, dict):
        raise ValueError('Expected a timing.json object')
    try:
        fps = Fraction(str(timing.get('fps')))
    except (ValueError, ZeroDivisionError):
        raise ValueError('Invalid fps in timing.json') from None
    frames = timing.get('frames')
    if not 0 < fps <= 1000 or type(frames) is not int or frames <= 0:
        raise ValueError('Check fps and frames in timing.json')
    if gap_ms < 0:
        raise ValueError('Use a nonnegative gap in milliseconds')
    duration_ms = math.ceil(frames * 1000 / fps)
    spans = []
    for word in words:
        a, b = word['start_ms'], word['end_ms']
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
    return {'fps': float(fps), 'frames': frames, 'speech': speech}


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
    for index, (start, end, text) in enumerate(cues, 1):
        if pages and start < pages[-1]['endMs']:
            raise ValueError('CaptionLayer needs nonoverlapping cues. Use separate layers for simultaneous speakers.')
        first, stop = bisect_left(starts, start), bisect_left(starts, end)
        tokens = aligned_tokens(text, words[first:stop])
        if tokens and tokens[-1]['endMs'] > end:
            tokens = []
        if not tokens:
            plain.append(index)
        pages.append({**caption(text, start, end), 'tokens': tokens})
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
        if onset * fps >= (frame + 1) * 1000 and any(w['end_ms'] > at for w in spoken[:word_index]):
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
            if math.ceil(start * fps / 1000) >= math.ceil(end * fps / 1000):
                raise ValueError(f'Splitting cue {i + 1} leaves no visible frame. Adjust the caption breaks.')
            part = tokens[a:b]
            if a:
                part[0] = {**part[0], 'text': part[0]['text'].lstrip()}
            result.append({**caption(''.join(token['text'] for token in part), start, end), 'tokens': part})
    return result


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('words', type=Path, nargs='?', help='Edited speech word JSON. Optional for placement only')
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
    if not args.words and (not args.regions or args.protect or args.require_highlights):
        parser.error('Provide the edited word JSON unless only placing an existing track with --regions')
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
    result = speech_frames(words, timing, args.gap_ms) if args.timing else {}
    if not words:
        del result['speech']
    if args.captions:
        duration = result['frames'] / result['fps'] if args.timing else None
        pages = caption_pages(words, args.captions, duration, require_highlights=args.require_highlights)
        used = set(args.protect or ())
        if args.protect:
            pages = protect_reveals(pages, words, timing, args.protect)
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
