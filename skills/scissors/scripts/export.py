"""Final encode to a platform preset, then print a verification summary.

usage: python export.py IN OUT --preset instagram|tiktok|shorts|youtube|master|preview
                        [--size 1080x1920] [--fps 30] [--loudnorm] [--track 0] [--overwrite]

--loudnorm runs two-pass EBU R128 normalisation to the preset's loudness target.
"""
import argparse
import json
import math
import os
from pathlib import Path
import re
import subprocess
import tempfile

PRESETS = {
    # name: (default size, video args, audio args, LUFS target)
    "instagram": ("1080x1920", ["-c:v", "libx264", "-profile:v", "high", "-crf", "17", "-preset", "slow",
                                "-maxrate", "25M", "-bufsize", "50M"], ["-c:a", "aac", "-b:a", "320k", "-ar", "48000"], -14),
    "tiktok": ("1080x1920", ["-c:v", "libx264", "-profile:v", "high", "-crf", "17", "-preset", "slow",
                             "-maxrate", "20M", "-bufsize", "40M"], ["-c:a", "aac", "-b:a", "256k", "-ar", "48000"], -14),
    "shorts": ("1080x1920", ["-c:v", "libx264", "-profile:v", "high", "-crf", "16", "-preset", "slow"],
               ["-c:a", "aac", "-b:a", "320k", "-ar", "48000"], -14),
    "youtube": ("3840x2160", ["-c:v", "libx264", "-profile:v", "high", "-crf", "16", "-preset", "slow"],
                ["-c:a", "aac", "-b:a", "320k", "-ar", "48000"], -14),
    "master": (None, ["-c:v", "prores_ks", "-profile:v", "3", "-pix_fmt", "yuv422p10le"],
               ["-c:a", "pcm_s24le", "-ar", "48000"], -14),
    "preview": ("720x1280", ["-c:v", "libx264", "-crf", "28", "-preset", "veryfast"],
                ["-c:a", "aac", "-b:a", "128k"], None),
}
TAGS = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]


def capture(*args, log=False):
    result = subprocess.run(args, capture_output=True, encoding="utf-8", errors="replace")
    if result.returncode:
        details = " ".join(result.stderr.strip().splitlines()[-3:])
        raise ValueError(f"{args[0]} failed ({result.returncode}): {details}")
    return result.stderr if log else result.stdout


def probe(path):
    info = json.loads(capture("ffprobe", "-v", "error", "-show_entries",
                             "stream=index,codec_type,codec_name,width,height,r_frame_rate,pix_fmt:format=duration",
                             "-of", "json", str(path)))
    if not any(s["codec_type"] == "video" for s in info["streams"]):
        raise ValueError(f"{path.name}: missing video stream")
    return info, sum(s["codec_type"] == "audio" for s in info["streams"])


def audio_log(path, track, af):
    return capture("ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-xerror", "-i", str(path),
                   "-map", f"0:a:{track}", "-af", af, "-f", "null", "-", log=True)


def loudnorm_filter(src, target, track=0):
    first = f"loudnorm=I={target}:TP=-1.0:LRA=11:print_format=json"
    result = re.search(r'\{\s*"input_i"[^}]*\}', audio_log(src, track, first))
    if not result:
        raise ValueError(f"No loudnorm measurements for input a:{track}")
    m = json.loads(result[0])
    if not all(math.isfinite(float(m[k])) for k in ("input_i", "input_tp", "input_lra", "input_thresh", "target_offset")):
        raise ValueError(f"Cannot normalize a:{track}. Check for silence or very short audio")
    return (f"loudnorm=I={target}:TP=-1.0:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
            f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")


def verify(path, expect_audio, target):
    info, tracks = probe(path)
    if tracks != int(expect_audio):
        raise ValueError(f"Expected {int(expect_audio)} output audio tracks, got {tracks}")
    print(json.dumps(info, ensure_ascii=False))
    if not tracks:
        print("No audio stream")
        return
    log = audio_log(path, 0, "ebur128=peak=true:framelog=verbose")
    _, header, summary = log.rpartition("Summary:")
    m = re.search(r"I:\s+(-?\d+(?:\.\d+)?) LUFS", summary)
    if not header or not m:
        raise ValueError("Missing or incomplete EBU R128 measurement for output a:0")
    print(header + summary.rstrip())
    if target is not None and abs(float(m[1]) - target) > 1.0:
        print(f"WARNING: integrated loudness {m[1]} LUFS misses the {target} LUFS target. Check peaks and mix.")


def export(a):
    src = a.src.resolve(strict=True)
    out = a.out.absolute()
    if out.resolve() == src or (out.exists() and out.samefile(src)):
        raise ValueError("Input and output must be different files")
    if out.is_symlink() or (out.exists() and not out.is_file()):
        raise ValueError(f"Expected a regular output path: {out}")
    if out.exists() and not a.overwrite:
        raise ValueError(f"{out} already exists. Choose a new filename")
    _, tracks = probe(src)
    if a.track is not None and not 0 <= a.track < tracks:
        raise ValueError(f"No input audio track a:{a.track}. Found {tracks} audio tracks (zero-based)")
    track = a.track if a.track is not None else 0

    size, vargs, aargs, lufs = PRESETS[a.preset]
    size = a.size or size
    vf = []
    if size:
        w, h = size.split("x")
        vf.append(f"scale={w}:{h}:force_original_aspect_ratio=decrease:flags=lanczos,"
                  f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2")
    if a.fps:
        vf.append(f"fps={a.fps}")
    if a.preset != "master":
        vf.append("format=yuv420p")
    cmd = ["ffmpeg", "-nostdin", "-n", "-xerror", "-v", "error", "-stats", "-i", str(src), "-map", "0:V:0"]
    if tracks:
        cmd += ["-map", f"0:a:{track}"]
        print(f"Input a:{track} -> output a:0")
    if vf:
        cmd += ["-vf", ",".join(vf)]
    cmd += vargs + TAGS
    target = lufs if a.loudnorm and tracks else None
    if target is not None:
        cmd += ["-af", loudnorm_filter(src, target, track)]
    cmd += aargs + ["-movflags", "+faststart"]
    # Keep the previous export intact until encoding and verification have succeeded.
    with tempfile.TemporaryDirectory(dir=out.parent) as folder:
        staged = Path(folder) / ("export" + out.suffix)
        subprocess.run([*cmd, str(staged)], check=True)
        verify(staged, bool(tracks), target)
        if a.overwrite:
            staged.replace(out)
        elif os.name == "nt":
            staged.rename(out)  # Windows refuses an existing target.
        else:
            os.link(staged, out)  # POSIX rename would silently replace an existing file.
    print(f"Export: {out}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--preset", required=True, choices=PRESETS)
    ap.add_argument("--size")
    ap.add_argument("--fps", type=float)
    ap.add_argument("--loudnorm", action="store_true")
    ap.add_argument("--track", type=int, help="Export this zero-based audio track (default: first if present)")
    ap.add_argument("--overwrite", action="store_true", help="Replace a previous export only after verification")
    try:
        export(ap.parse_args())
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        ap.exit(1, f"Export: {exc}\n")


if __name__ == "__main__":
    main()
