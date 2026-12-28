"""Turn word timestamps (integer milliseconds) into editable Russian subtitles."""
from __future__ import annotations

import html
import re
from typing import Iterable

Word = tuple[str, int, int]
WIDTH = 32
JOIN_RIGHT = set('а в во для до за и из к ко на не ни но о об от по под при с со у через'.split())
UNITS = set('г кг мг км м см мм мл л с мин ч руб % °c'.split())


def _cost(left: str, right: str) -> int:
    """Penalty shared by line wraps and cue boundaries."""
    if left.casefold() in JOIN_RIGHT or left.endswith(('«', '(')):
        return 35
    if left[-1].isdigit() and right.casefold().rstrip('.,!?') in UNITS:
        return 35
    if left.rstrip('»”)').endswith(('.', '!', '?', '…')):
        return -8
    if left.endswith((',', ':', ';')) or right == '—':
        return -4
    return 0


def _layout(tokens: list[str]) -> tuple[float, str] | None:
    text = ' '.join(tokens)
    if len(text) <= WIDTH or len(tokens) == 1:
        return 0, text
    if len(text) > 2 * WIDTH + 1:
        return None
    best = None
    for i in range(1, len(tokens)):
        a, b = ' '.join(tokens[:i]), ' '.join(tokens[i:])
        if max(len(a), len(b)) <= WIDTH:
            cost = 4 + abs(len(a) - len(b)) / 3 + _cost(tokens[i - 1], tokens[i])
            if best is None or cost < best[0]:
                best = cost, a + '\n' + b
    return best


def _cues(words: list[Word], duration: int):
    # Pick breaks jointly so a locally good cut doesn't strand the last word.
    n = len(words)
    scores = [float('inf')] * n + [0.0]
    choices = {}
    for i in range(n - 1, -1, -1):
        start = words[i][1]
        tokens = []
        end = start + 1
        internal_breaks = 0
        for j in range(i, n):
            token, _, stop = words[j]
            tokens.append(token)
            end = max(end, stop)
            layout = _layout(tokens)
            if layout is None or (j > i and end - start > 4500):
                break
            wrap, text = layout
            next_start = words[j + 1][1] if j + 1 < n else duration
            if next_start <= start:
                continue
            gap = next_start - end
            out = min(next_start, max(end + 120, start + 850))
            cost = 13 + wrap + internal_breaks + max(0, 1000 - (out - start)) / 80
            if j + 1 < n:
                boundary = _cost(token, words[j + 1][0])
                cost += boundary - min(6, max(0, gap) / 65)
                if boundary == -8 or gap >= 350:
                    internal_breaks += 12
            if cost + scores[j + 1] < scores[i]:
                scores[i] = cost + scores[j + 1]
                choices[i] = (j + 1, start, out, text)
            if gap >= 600:
                break
    i = 0
    while i < n:
        if i not in choices:
            raise ValueError('Check for duplicate word timestamps and verify the recording duration.')
        i, start, out, text = choices[i]
        yield start, out, text


def _timestamp(ms: int, sep: str) -> str:
    minutes, remainder = divmod(ms, 60000)
    hours, minutes = divmod(minutes, 60)
    return f'{hours:02}:{minutes:02}:{remainder // 1000:02}{sep}{remainder % 1000:03}'


def render(words: Iterable[Word], duration_ms: int, vtt: bool = False) -> str:
    """Keep speech in transcript order. Do not invent cues for empty audio."""
    if duration_ms <= 0:
        raise ValueError('Recording duration must be positive.')
    clean: list[Word] = []
    for text, start, end in words:
        text = ' '.join(text.split())
        if not text:
            continue
        start = max(0, start)
        if start >= duration_ms or (clean and start < clean[-1][1]):
            raise ValueError(f'Check the word start time at {start} ms.')
        end = min(duration_ms, max(start + 1, end))
        if clean and re.fullmatch(r'[.,!?;:…»%)]+', text):
            prev, onset, stop = clean[-1]
            clean[-1] = prev + text, onset, max(stop, end)
        else:
            clean.append((text, start, end))
    if not clean:
        raise ValueError('No speech could be recognized for captions.')
    return render_cues(_cues(clean, duration_ms), vtt)


def render_cues(cues: Iterable[tuple[int, int, str]], vtt: bool = False) -> str:
    """Serialize final cue boundaries verbatim, without regrouping proofread text."""
    sep = '.' if vtt else ','
    blocks = ['WEBVTT'] if vtt else []
    for index, (start, end, text) in enumerate(cues, 1):
        number = '' if vtt else f'{index}\n'
        timing = f'{_timestamp(start, sep)} --> {_timestamp(end, sep)}'
        blocks.append(f'{number}{timing}\n{html.escape(text, quote=False)}')
    return '\n\n'.join(blocks) + '\n'
