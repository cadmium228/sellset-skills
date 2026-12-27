"""Resolve cue positions exactly once, in the composition's global frame coordinates."""
from fractions import Fraction
import json
from pathlib import Path

import numpy as np

SR = 48000


def number(x, name, low, high):
    if type(x) not in (int, float) or not low <= x <= high:
        raise ValueError(f'{name} должен быть числом в диапазоне {low}…{high}')
    return x


def frame_index(value, frames, label):
    if type(value) is not int or not 0 <= value < frames:
        raise ValueError(f'{label} {value} вне таймлайна 0…{frames - 1}')
    return value


def resolve(data, base: Path, bank, recorded=False):
    if not isinstance(data, dict) or not isinstance(data.get('cues'), list) or not data['cues']:
        raise ValueError('Ожидается объект с непустым списком cues')
    timing = data
    if 'timing' in data:
        if any(key in data for key in ('fps', 'frames', 'markers')):
            raise ValueError('При наличии timing задайте fps, frames и markers в указанном таймлайне')
        timing = json.loads((base / data['timing']).read_text(encoding='utf-8-sig'))
    if not isinstance(timing, dict):
        raise ValueError('Ожидается объект таймлайна')
    fps, frames = Fraction(str(timing['fps'])), timing['frames']
    if type(frames) is not int or frames <= 0 or not 0 < fps <= 1000:
        raise ValueError('Неверные fps или frames')
    length = round(frames * SR / fps)
    if length > SR * 3600:
        raise ValueError('Разделите монтаж длиннее часа на части')
    markers = timing.get('markers', {})
    if not isinstance(markers, dict):
        raise ValueError('markers должен быть объектом с именами событий и номерами кадров')
    for key, value in markers.items():
        if not isinstance(key, str) or not key.strip():
            raise ValueError('Пустое имя маркера')
        frame_index(value, frames, 'Маркер ' + key)
    used = {}

    def locate(value):
        if isinstance(value, str):
            if value not in markers:
                raise ValueError(f'Неизвестный маркер «{value}»')
            used[value] = markers[value]
            return markers[value]
        return value

    speech = []
    if not isinstance(data.get('speech', []), list):
        raise ValueError('speech должен быть списком пар кадров или маркеров')
    for span in data.get('speech', []):
        if not isinstance(span, list) or len(span) != 2:
            raise ValueError('Для фрагмента речи укажите [первый кадр, конец без включения]')
        a, b = map(locate, span)
        if type(a) is not int or type(b) is not int or not 0 <= a < b <= frames:
            raise ValueError(f'Некорректный интервал речи {span}')
        speech.append((round(a * SR / fps), round(b * SR / fps)))
    resolved, variations = [], {}
    for index, raw in enumerate(data['cues'], 1):
        try:
            if not isinstance(raw, dict) or ('frame' in raw) == ('marker' in raw):
                raise ValueError('Укажите либо frame, либо marker')
            if ('id' in raw) == ('file' in raw):
                raise ValueError('Укажите один источник, id или file')
            cue = raw.copy()
            if 'marker' in raw:
                offset = raw.get('offset_frames', 0)
                if type(offset) is not int or not isinstance(raw['marker'], str):
                    raise ValueError('Ожидаются строковый marker и целый offset_frames')
                cue['frame'] = locate(raw['marker']) + offset
                cue['offset_frames'] = offset
            elif 'offset_frames' in raw:
                raise ValueError('offset_frames можно использовать только с marker')
            frame_index(cue['frame'], frames, 'Кадр')
            entry = raw
            if 'id' in raw:
                name = raw['id']
                if name not in bank:
                    hint = ' Для расширенного каталога добавьте --online.' if str(name).startswith('fs:') else ''
                    raise ValueError(f'Нет звука {name}.{hint}')
                entry = bank[name]
                count = len(entry['takes'])
                take = raw.get('take', 1)
                if take == 'auto':
                    take = 1 + variations.get(name, 0) % count
                if type(take) is not int or not 1 <= take <= count:
                    raise ValueError(f'Нет дубля {take} у {name}')
                variations[name] = take
                cue['take'] = take
            else:
                if not (base / raw['file']).is_file():
                    raise ValueError(f"Не найден локальный звук {raw['file']}")
                if 'take' in raw:
                    raise ValueError('Дубль take задаётся для банкового id')
            if recorded and (entry.get('origin') != 'recording' or not str(entry.get('proof') or '').strip()):
                raise ValueError('Нет подтверждения живой записи для ' + str(raw.get('id', raw.get('file'))))
            number(raw.get('gain_db', -10), 'gain_db', -100, 24)
            number(raw.get('pan', 0), 'pan', -1, 1)
            cue['duck_db'] = number(raw.get('duck_db', data.get('duck_db', entry.get('voice_db', -6))), 'duck_db', -60, 0)
            resolved.append(cue)
        except (TypeError, ValueError, KeyError) as exc:
            raise ValueError(f'Событие {index}: {exc}') from exc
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
