"""Measure timing against the SFX stem by normalized cross-correlation.

Every cue window is matched on its own. When music or speech masks a quiet cue,
a whitened whole-stem pass estimates the shared offset and resolves those cues.
"""
import json
from pathlib import Path
import subprocess
import tempfile

import numpy as np
import soundfile as sf

# Whole-stem pass loads both mono signals into memory; short videos fit easily.
MAX_GLOBAL_SECONDS = 300


def _smooth_psd(signal, nfft=2048, width=17):
    """Average periodogram of a mono signal, smoothed in log domain."""
    if len(signal) < nfft:
        nfft = 1 << max(8, (len(signal) - 1).bit_length())
        signal = np.pad(signal, (0, max(0, nfft - len(signal))))
    window = np.hanning(nfft)
    count = max(1, len(signal) // nfft)
    power = np.zeros(nfft // 2 + 1)
    for i in range(count):
        frame = signal[i * nfft:(i + 1) * nfft] * window
        power += np.abs(np.fft.rfft(frame)) ** 2
    power /= count
    half = width // 2
    padded = np.pad(np.log(power + 1e-12), half, mode='edge')
    smooth = np.exp(np.convolve(padded, np.ones(width) / width, mode='valid'))
    return np.maximum(smooth, smooth.mean() * 1e-6 + 1e-12)


def _global_alignment(decoded, stem, rate, fps):
    """Shared offset of the whole stem in the decoded mix, robust to loud music.

    The decoded spectrum (music dominates it) whitens both signals, which sharpens
    the correlation peak. Returns None when the audio is too long or empty.
    """
    if decoded.samplerate != rate or stem.samplerate != rate:
        return None
    if stem.frames > MAX_GLOBAL_SECONDS * rate or stem.frames < 64 or decoded.frames < 64:
        return None
    decoded.seek(0)
    stem.seek(0)
    y = decoded.read(dtype='float64', always_2d=True).mean(axis=1)
    x = stem.read(dtype='float64', always_2d=True).mean(axis=1)
    margin = round(.08 * rate)
    n = len(x)

    psd = _smooth_psd(y)
    length = 1 << (max(len(x), len(y)) + margin - 1).bit_length()
    freq = np.fft.rfftfreq(length, 1 / rate)
    weights = 1 / np.sqrt(np.interp(freq, np.linspace(0, rate / 2, len(psd)), psd))
    xw = np.fft.irfft(np.fft.rfft(x, length) * weights, length)[:n]
    yw = np.fft.irfft(np.fft.rfft(y, length) * weights, length)[:len(y)]

    span = 1 << (max(len(xw), len(yw)) + 2 * margin - 1).bit_length()
    cc = np.fft.irfft(np.conj(np.fft.rfft(xw, span)) * np.fft.rfft(yw, span), span)
    lags = np.arange(-margin, margin + 1)
    values = cc[lags % span]
    x2 = np.r_[0, np.cumsum(xw * xw)]
    y2 = np.r_[0, np.cumsum(yw * yw)]
    ncc = np.zeros(len(lags))
    for i, lag in enumerate(lags):
        lo, hi = max(0, -lag), min(n, len(yw) - lag)
        if hi <= lo:
            continue
        ex = x2[hi] - x2[lo]
        ey = y2[hi + lag] - y2[lo + lag]
        if ex > 0 and ey > 0:
            ncc[i] = values[i] / np.sqrt(ex * ey)

    best = int(np.argmax(np.abs(ncc)))
    peak = float(abs(ncc[best]))
    if peak <= 0:
        return None
    distant = np.abs(lags - lags[best]) > round(rate / float(fps) / 2)
    noise = np.abs(ncc[distant]) if distant.any() else np.array([0.0])
    sigma = float(noise.std()) if len(noise) > 1 else 0.0
    null = float(noise.max()) if len(noise) else 0.0
    ratio = peak / null if null > 0 else float('inf')
    confident = peak >= .04 and (sigma == 0 or peak >= 3.5 * sigma) and ratio >= 1.5
    return {
        'lag': int(lags[best]),
        'correlation': round(peak, 4),
        'ratio': round(ratio, 2) if ratio != float('inf') else None,
        'confident': bool(confident),
    }


def compare(decoded, stem, placements, fps):
    data = json.loads(placements.read_text(encoding='utf-8-sig'))
    rate = data['sample_rate']
    margin = round(.08 * rate)
    if stem.samplerate != rate or stem.frames != data['samples'] or stem.channels != 2:
        raise ValueError('Reference SFX WAV does not match the placement report')
    if decoded.samplerate != rate or decoded.channels != 2:
        raise ValueError('Unexpected decoded audio format')
    rows = []
    for cue in data['cues']:
        t = cue['hit_sample']
        start = max(0, t - round(rate * .04))
        end = min(stem.frames, t + round(rate * .09))
        stem.seek(start)
        x = stem.read(end-start, dtype='float64').mean(axis=1)
        x -= x.mean()
        norm = np.linalg.norm(x)
        row = {'frame': cue['frame'], 'file': cue['file']}
        rows.append(row)
        if norm < .0001 or decoded.frames <= start - margin:
            row.update(status='inconclusive', reason='empty window')
            continue
        pos = max(0, start - margin)
        decoded.seek(pos)
        y = decoded.read(end + margin - pos, dtype='float64').mean(axis=1)
        y = np.pad(y, (pos - (start - margin), max(0, end + margin - pos - len(y))))
        # FFT computes all lags from -80 to +80 ms. Normalize each candidate separately.
        size = 1 << (len(x) + len(y) - 2).bit_length()
        products = np.fft.irfft(np.fft.rfft(y, size) * np.fft.rfft(x[::-1], size), size)
        dots = products[len(x)-1:len(y)]
        s = np.cumsum(np.r_[0, y])
        q = np.cumsum(np.r_[0, y*y])
        energy = q[len(x):] - q[:-len(x)] - (s[len(x):] - s[:-len(x)])**2 / len(x)
        corr = dots / (norm * np.sqrt(np.maximum(energy, 1e-12)))
        best = int(np.argmax(corr))
        lag = best - margin
        score = float(corr[best])
        distant = np.abs(np.arange(len(corr)) - best) > round(rate / float(fps) / 2)
        ambiguous = distant.any() and np.max(corr[distant]) >= score - .025
        row['correlation'] = round(score, 4)
        if score < .45 or ambiguous:
            row.update(status='inconclusive', reason='weak or repeated pattern')
        else:
            row.update(status='shifted' if abs(lag) * 2 * fps > rate else 'ok',
                       lag_ms=round(lag * 1000 / rate, 3), lag_samples=lag, method='cue')
    if any(row['status'] == 'inconclusive' for row in rows):
        shared = _global_alignment(decoded, stem, rate, fps)
        if shared and shared['confident']:
            lag = shared['lag']
            for row in rows:
                if row['status'] != 'inconclusive':
                    continue
                row.pop('reason', None)
                row.update(status='shifted' if abs(lag) * 2 * fps > rate else 'ok',
                           lag_ms=round(lag * 1000 / rate, 3), lag_samples=lag,
                           correlation=shared['correlation'], method='stem')
    return rows


def check_stem(source, ref, placements, fps, track=0):
    with tempfile.TemporaryDirectory() as folder:
        audio = Path(folder) / 'audio.wav'
        # Preserve timestamp offsets, including silence before the first audio packet.
        subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-xerror', '-i', str(source), '-map', f'0:a:{track}',
                        '-af', 'aresample=48000:first_pts=0', '-ac', '2', '-c:a', 'pcm_f32le',
                        '-rf64', 'auto', str(audio)], check=True)
        with sf.SoundFile(audio) as decoded, sf.SoundFile(ref) as stem:
            return compare(decoded, stem, placements, fps)
