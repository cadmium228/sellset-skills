"""Render a variable-speed (speed ramp) clip from a time-map, frame-exact.

usage: python -I -X utf8 timemap.py SRC OUT ramps.json [--fps 60] [--size 1080x1920] [--blend 3]

ramps.json:
{
  "src_start": 2.0,                     # source time at output t=0
  "segments": [                         # consecutive output segments
    {"dur": 0.8, "speed": [1.0, 1.0]},
    {"dur": 0.6, "speed": [1.0, 4.0], "ease": "in"},     # ramp up
    {"dur": 0.4, "speed": [4.0, 0.3], "ease": "out"},    # slam down onto the hit
    {"dur": 1.0, "speed": [0.3, 1.0], "ease": "inout"}
  ]
}
Speed is interpolated across each segment with the given easing. Source time is the
integral of speed. --blend N averages N sub-frames when speed > 1.5 (motion blur).
Video only; build the audio separately (music bed). Source is decoded once into RAM
at the output size, so keep clips short (a few seconds of 1080p is fine).
"""
import argparse
import json
import subprocess
from pathlib import Path

import numpy as np

EASE = {
    "linear": lambda u: u,
    "in": lambda u: u ** 3,
    "out": lambda u: 1 - (1 - u) ** 3,
    "inout": lambda u: 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2,
}


def build_map(spec, fps):
    """Return source time for every output frame (and the speed there)."""
    segments = spec.get("segments")
    if not isinstance(segments, list) or not segments:
        raise ValueError("В ramps.json нужен непустой список segments")
    t_src, out = float(spec.get("src_start", 0.0)), []
    if t_src < 0:
        raise ValueError("src_start не может быть отрицательным")
    sub = 8  # integration sub-steps per frame
    for seg in segments:
        if not isinstance(seg, dict) or not isinstance(seg.get("speed"), list) or len(seg["speed"]) != 2:
            raise ValueError("Сегмент должен содержать dur и speed: [начало, конец]")
        dur = float(seg.get("dur", 0))
        if dur <= 0:
            raise ValueError("dur сегмента должен быть положительным")
        s0, s1 = map(float, seg["speed"])
        if s0 < 0 or s1 < 0:
            raise ValueError("Скорость не может быть отрицательной")
        name = seg.get("ease", "inout")
        if name not in EASE:
            raise ValueError(f"Неизвестный ease {name!r}; доступны: {', '.join(EASE)}")
        ease = EASE[name]
        n = max(1, int(round(dur * fps)))
        for i in range(n):
            out.append((t_src, s0 + (s1 - s0) * ease(i / n)))
            for k in range(sub):
                u = (i + (k + 0.5) / sub) / n
                t_src += (s0 + (s1 - s0) * ease(min(u, 1))) / fps / sub
    return out


def read_frames(src, w, h, fps_src):
    p = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(src), "-vf",
                        f"fps={fps_src},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    if not p or len(p) % (w * h * 3):
        raise ValueError("ffmpeg не вернул целые кадры источника")
    frames = np.frombuffer(p, np.uint8).reshape(-1, h, w, 3)
    if not len(frames):
        raise ValueError("В источнике нет кадров")
    return frames


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("src", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("ramps", type=Path)
    ap.add_argument("--fps", type=float, default=60)
    ap.add_argument("--src-fps", type=float, default=60, help="decode rate; use the source's real fps")
    ap.add_argument("--size", default="1080x1920")
    ap.add_argument("--blend", type=int, default=3)
    a = ap.parse_args()
    if not a.src.is_file():
        ap.error(f"Источник не найден: {a.src}")
    if not a.ramps.is_file():
        ap.error(f"Файл рамп не найден: {a.ramps}")
    if a.fps <= 0 or a.src_fps <= 0 or a.blend < 1:
        ap.error("fps и src-fps должны быть положительными, blend >= 1")
    try:
        w, h = map(int, a.size.lower().split("x"))
        if w <= 0 or h <= 0:
            raise ValueError
    except ValueError:
        ap.error("--size нужен в формате ШИРИНАxВЫСОТА, например 1080x1920")
    spec = json.loads(a.ramps.read_text(encoding="utf-8-sig"))
    try:
        tmap = build_map(spec, a.fps)
    except (ValueError, TypeError) as exc:
        ap.error(str(exc))
    frames = read_frames(a.src, w, h, a.src_fps)
    last = len(frames) - 1
    a.out.parent.mkdir(parents=True, exist_ok=True)

    enc = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{w}x{h}", "-r", str(a.fps), "-i", "-", "-c:v", "libx264",
                            "-crf", "12", "-pix_fmt", "yuv420p", str(a.out)],
                           stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        for t, speed in tmap:
            idx = t * a.src_fps
            if speed > 1.5 and a.blend > 1:
                span = speed * a.src_fps / a.fps
                ids = np.clip(np.round(idx + np.linspace(-span / 2, span / 2, a.blend)).astype(int), 0, last)
                img = frames[ids].astype(np.float32).mean(0).astype(np.uint8)
            else:
                img = frames[min(max(int(round(idx)), 0), last)]
            enc.stdin.write(img.tobytes())
    except BrokenPipeError:
        pass
    finally:
        if enc.stdin:
            enc.stdin.close()
    err = enc.stderr.read().decode("utf-8", "replace") if enc.stderr else ""
    code = enc.wait()
    if code:
        raise SystemExit(f"ffmpeg завершился с ошибкой: {err.strip()[-400:]}")
    print(f"{len(tmap)} frames ({len(tmap) / a.fps:.2f}s), source used {tmap[0][0]:.2f}-{tmap[-1][0]:.2f}s -> {a.out}")


if __name__ == "__main__":
    main()
