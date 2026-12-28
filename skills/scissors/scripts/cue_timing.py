"""Resolve cue positions exactly once, in the composition's global frame coordinates."""
from fractions import Fraction
import json
from pathlib import Path

import numpy as np

SR = 48000


def number(x, name, low, high):
    if type(x) not in (int, float) or not low <= x <= high:
        raise ValueError(f'{name} must be a number in the range {low}…{high}')
    return x


def frame_index(value, frames, label):
    if type(value) is not int or not 0 <= value < frames:
        raise ValueError(f'{label} {value} is outside the timeline 0…{frames - 1}')
    return value


def resolve(data, base: Path, bank, recorded=False):
    if not isinstance(data, dict) or not isinstance(data.get('cues'), list) or not data['cues']:
        raise ValueError('Expected an object with a nonempty cues list')
    timing = data
    if 'timing' in data:
        if any(key in data for key in ('fps', 'frames', 'markers')):
            raise ValueError('When timing is set, define fps, frames, and markers in the referenced timeline')
        timing = json.loads((base / data['timing']).read_text(encoding='utf-8-sig'))
    if not isinstance(timing, dict):
        raise ValueError('Expected a timeline object')
    fps, frames = Fraction(str(timing['fps'])), timing['frames']
    if type(frames) is not int or frames <= 0 or not 0 < fps <= 1000:
        raise ValueError('Invalid fps or frames')
    length = round(frames * SR / fps)
    if length > SR * 3600:
        raise ValueError('Split edits longer than an hour into parts')
    markers = timing.get('markers', {})
    if not isinstance(markers, dict):
        raise ValueError('markers must be an object mapping event names to frame numbers')
    for key, value in markers.items():
        if not isinstance(key, str) or not key.strip():
            raise ValueError('Empty marker name')
        frame_index(value, frames, 'Marker ' + key)
    used = {}

    def locate(value):
        if isinstance(value, str):
            if value not in markers:
                raise ValueError(f'Unknown marker “{value}”')
            used[value] = markers[value]
            return markers[value]
        return value

    speech = []
    spans = data.get('speech', [])
    if 'speech_file' in data:
        from speech_timing import linked_speech
        spans, voice_markers = linked_speech(data, base, timing)
        used.update(voice_markers)
    if not isinstance(spans, list):
        raise ValueError('speech must be a list of frame or marker pairs')
    for span in spans:
        if not isinstance(span, list) or len(span) != 2:
            raise ValueError('Specify each speech interval as [first frame, exclusive end frame]')
        a, b = map(locate, span)
        if type(a) is not int or type(b) is not int or not 0 <= a < b <= frames:
            raise ValueError(f'Invalid speech interval {span}')
        speech.append((round(a * SR / fps), round(b * SR / fps)))
    resolved, variations = [], {}
    for index, raw in enumerate(data['cues'], 1):
        try:
            if not isinstance(raw, dict) or ('frame' in raw) == ('marker' in raw):
                raise ValueError('Specify either frame or marker')
            if ('id' in raw) == ('file' in raw):
                raise ValueError('Specify one source, either id or file')
            cue = raw.copy()
            if 'marker' in raw:
                offset = raw.get('offset_frames', 0)
                if type(offset) is not int or not isinstance(raw['marker'], str):
                    raise ValueError('Expected a string for marker and an integer for offset_frames')
                cue['frame'] = locate(raw['marker']) + offset
                cue['offset_frames'] = offset
            elif 'offset_frames' in raw:
                raise ValueError('offset_frames requires a marker')
            frame_index(cue['frame'], frames, 'Frame')
            entry = raw
            if 'id' in raw:
                name = raw['id']
                if name not in bank:
                    hint = ' Add --online to use the extended catalog.' if str(name).startswith('fs:') else ''
                    raise ValueError(f'Sound {name} not found.{hint}')
                entry = bank[name]
                count = len(entry['takes'])
                take = raw.get('take', 1)
                if take == 'auto':
                    take = 1 + variations.get(name, 0) % count
                if type(take) is not int or not 1 <= take <= count:
                    raise ValueError(f'Take {take} not found for {name}')
                variations[name] = take
                cue['take'] = take
            else:
                if not (base / raw['file']).is_file():
                    raise ValueError(f"Local sound file not found: {raw['file']}")
                if 'take' in raw:
                    raise ValueError('Use take only with a sound bank id')
            if recorded and (entry.get('origin') != 'recording' or not str(entry.get('proof') or '').strip()):
                raise ValueError('No verified live recording for ' + str(raw.get('id', raw.get('file'))))
            number(raw.get('gain_db', -10), 'gain_db', -100, 24)
            number(raw.get('pan', 0), 'pan', -1, 1)
            cue['duck_db'] = number(raw.get('duck_db', data.get('duck_db', entry.get('voice_db', -6))), 'duck_db', -60, 0)
            resolved.append(cue)
        except (TypeError, ValueError, KeyError) as exc:
            raise ValueError(f'Cue {index}: {exc}') from exc
    return fps, frames, length, used, speech, resolved


def duck(audio, start, speech, db):
    """Apply a shared envelope to overlapping utterances without doubling attenuation."""
    if not speech or not db:
        return False
    attack, release = round(.05 * SR), round(.25 * SR)
    envelope = None
    for a, b in speech:
        left = max(0, a - attack - start)
        right = min(len(audio), b + release - start)
        if right <= left:
            continue
        if envelope is None:
            envelope = np.zeros(len(audio), dtype=np.float32)
        t = np.arange(left, right, dtype=np.float64) + start
        ramp = np.minimum(1, np.minimum((t - a) / attack + 1, (b - t) / release + 1))
        np.maximum(envelope[left:right], ramp, out=envelope[left:right])
    if envelope is None:
        return False
    audio *= (10 ** (envelope * (db / 20)))[:, None]
    return True
