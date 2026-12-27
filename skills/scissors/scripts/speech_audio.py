"""Stream a local speech track in small, timeline-aligned windows for GigaAM."""
from pathlib import Path
import subprocess
from typing import Iterator

import numpy as np


RATE = 16_000
_LIMIT = 20 * RATE
_LOOKAHEAD = 2 * RATE
_HOP = RATE // 100  # 10 ms, so every cut has an exact integer timestamp.
_PCM = np.dtype('<f4')


def _cut(samples: np.ndarray) -> int:
    if len(samples) <= _LIMIT:
        return len(samples)

    # Leave enough context for the final words, even for a 20.01 s input.
    stop = min(_LIMIT, len(samples) - _LOOKAHEAD) // _HOP
    candidates = np.arange(12 * RATE // _HOP, stop + 1)
    frames = samples[:(stop + 15) * _HOP].reshape(-1, _HOP)
    energy = np.mean(np.square(frames, dtype=np.float64), axis=1)
    # Favor sustained pauses over brief dips inside a word. On silence use
    # the latest equally quiet boundary to avoid redundant inference calls.
    score = np.zeros(len(candidates))
    for radius, weight in ((2, 0.5), (6, 0.35), (15, 0.15)):
        smoothed = np.convolve(energy, np.full(2 * radius, weight / (2 * radius)), 'valid')
        score += smoothed[candidates - radius]
    return int(candidates[::-1][np.argmin(score[::-1])]) * _HOP


def chunks(source: Path, track: int = 0) -> Iterator[tuple[np.ndarray, int]]:
    """Yield writable mono float32 PCM and its start in ms, track indexed from 0."""
    if track < 0:
        raise ValueError('Номер аудиодорожки должен быть неотрицательным')
    # Shift the container timeline once, then fill delayed audio with silence.
    # Resetting each stream's PTS independently would erase the initial offset.
    command = [
        'ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-copyts', '-start_at_zero',
        '-i', str(source.resolve(strict=True)), '-map', f'0:a:{track}',
        '-af', f'aresample={RATE}:async=1:first_pts=0', '-ac', '1', '-f', 'f32le', 'pipe:1',
    ]
    capacity = (_LIMIT + _LOOKAHEAD) * _PCM.itemsize
    pending = b''
    position = 0
    with subprocess.Popen(command, stdout=subprocess.PIPE) as process:
        try:
            while True:
                pending += process.stdout.read(capacity - len(pending))
                if len(pending) < capacity and process.wait():
                    raise RuntimeError(f'FFmpeg не смог прочитать дорожку a:{track} из {source}')
                if not pending:
                    break
                samples = np.frombuffer(pending, dtype=_PCM)
                end = _cut(samples)
                yield samples[:end].astype(np.float32, copy=True), position * 1000 // RATE
                position += end
                pending = pending[end * _PCM.itemsize:]
            if not position:
                raise ValueError(f'В дорожке a:{track} нет аудиоданных')
        finally:
            if process.poll() is None:
                process.kill()
