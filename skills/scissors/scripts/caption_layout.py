"""Choose stable caption bands from marked scene geometry. No image recognition."""
from bisect import bisect_left, bisect_right
from fractions import Fraction
import math


def marker_frame(timing, name):
    markers = timing.get('markers')
    if not isinstance(markers, dict) or not isinstance(name, str) or not name.strip() or name not in markers:
        raise ValueError(f'Unknown caption marker {name!r} in timing.json')
    frame = markers[name]
    if type(frame) is not int or not 0 <= frame < timing['frames']:
        raise ValueError(f'Invalid frame for caption marker {name!r}')
    return frame


def rectangle(box, label):
    if (not isinstance(box, list) or len(box) != 4
            or not all(type(v) in (float, int) and 0 <= v <= 1 for v in box)
            or box[0] >= box[2] or box[1] >= box[3]):
        raise ValueError(f'{label}: expected [left, top, right, bottom] within 0…1')
    return box


def free_bands(scene, width, height, left, right, top, bottom, box_height):
    """Allowed inclusive ranges for the bottom edge of the caption box, in pixels."""
    avoid = scene.get('avoid')
    if not isinstance(avoid, dict) or set(scene) != {'from', 'avoid'}:
        raise ValueError('Each caption scene needs "from" and an "avoid" object of named rectangles')
    gap = math.ceil(min(width, height) * 0.01)
    occupied = []
    for label, box in avoid.items():
        x0, y0, x1, y1 = rectangle(box, f'{scene["from"]}/{label}')
        if x0 * width < right + gap and x1 * width > left - gap:
            occupied.append((math.floor(y0 * height) - gap, math.ceil(y1 * height) + gap))
    free = []
    for start, end in sorted(occupied):
        if top + box_height <= min(bottom, start):
            free.append((top + box_height, min(bottom, start)))
        top = max(top, end)
    if top + box_height <= bottom:
        free.append((top + box_height, bottom))
    return free


def intersect(first, second):
    return [(max(a, c), min(b, d)) for a, b in first for c, d in second if a <= d and c <= b]


def position_pages(pages, timing, config):
    """Hold a single safe position for the longest possible run of whole cues."""
    if not isinstance(config, dict) or set(config) - {'safe', 'lines', 'scenes'}:
        raise ValueError('Caption regions accept scenes, safe and lines')
    scenes, lines = config.get('scenes'), config.get('lines', 3)
    if not isinstance(scenes, list) or not scenes or type(lines) is not int or not 1 <= lines <= 6:
        raise ValueError('Provide at least one scene and reserve 1…6 caption lines')
    width, height = timing.get('width'), timing.get('height')
    if any(type(n) is not int or n <= 0 for n in (width, height)):
        raise ValueError('Caption placement requires width and height in timing.json')
    fps = Fraction(str(timing['fps']))
    x0, y0, x1, y1 = rectangle(config.get('safe', [0.06, 0.08, 0.94, 0.84]), 'safe')
    left, right = math.ceil(x0 * width), math.floor(x1 * width)
    top, bottom = math.ceil(y0 * height), math.floor(y1 * height)
    # Match CaptionLayer.tsx font size, leading and vertical padding. Round outwards.
    font = min(width, height) * 0.043
    box_height = math.ceil(font * (lines * 1.24 + 0.4)) + 2
    if right - left < 2 * font or bottom - top < box_height:
        raise ValueError('Caption safe area too small for this format and line count')
    starts, bands = [], []
    for scene in scenes:
        if not isinstance(scene, dict):
            raise ValueError('Expected an object for each caption scene')
        start = marker_frame(timing, scene.get('from'))
        if (not starts and start != 0) or (starts and start <= starts[-1]):
            raise ValueError('Start caption scenes at frame zero and list markers in strictly increasing order')
        starts.append(start)
        bands.append(free_bands(scene, width, height, left, right, top, bottom, box_height))

    def assign(first, stop, options):
        # Among equally stable placements keep the lowest available one.
        offset = height - max(hi for _, hi in options)
        for page in pages[first:stop]:
            page['bottomPx'] = offset

    first, common = 0, []
    for i, page in enumerate(pages):
        if page['text'].count('\n') + 1 > lines:
            raise ValueError(f'Cue {i + 1} exceeds the reserved {lines} lines. Reflow it or increase lines.')
        start = math.ceil(page['startMs'] * fps / 1000)
        stop = math.ceil(page['endMs'] * fps / 1000)
        if start >= stop:
            raise ValueError(f'Cue {i + 1} has no visible frame. Check the caption breaks.')
        # A caption across a cut must clear BOTH layouts without jumping mid-phrase.
        a, b = bisect_right(starts, start) - 1, bisect_left(starts, stop)
        options = bands[a]
        for other in bands[a + 1:b]:
            options = intersect(options, other)
        if not options:
            names = ', '.join(scene['from'] for scene in scenes[a:b])
            raise ValueError(f'No clear caption band for cue {i + 1} ({names}). '
                             'Recompose the scene, split the cue or adjust the safe area.')
        shared = intersect(common, options)
        if common and not shared:
            assign(first, i, common)
            first = i
        common = shared or options
    if common:
        assign(first, len(pages), common)
    return {'width': width, 'height': height, 'leftPx': left, 'rightPx': width - right,
            'maxHeightPx': box_height}
