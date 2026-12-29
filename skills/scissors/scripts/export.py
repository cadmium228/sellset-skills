"""Final encode to a platform preset, then print a verification summary.

usage: python export.py IN OUT --preset instagram|tiktok|shorts|youtube|master|preview
                        [--size 1080x1920] [--fps 30] [--loudnorm] [--track 0] [--overwrite]
                        [--subtitle 0] [--subtitle-file edited.srt] [--subtitle-language rus]

--loudnorm runs two-pass EBU R128 normalisation to the preset's loudness target.
"""
import argparse
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

if __name__ == '__main__':
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_captions import check as check_captions
from check_plan import parse_fps
from probe import display_size, language, subtitles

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
                             "stream=index,codec_type,codec_name,width,height,avg_frame_rate,r_frame_rate,"
                             "sample_aspect_ratio,pix_fmt,duration:stream_disposition=attached_pic:"
                             "stream_tags=language,rotate:stream_side_data=rotation:format=duration",
                             "-of", "json", str(path)))
    if not any(s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic")
               for s in info["streams"]):
        raise ValueError(f"{path.name}: missing video stream")
    return info, sum(s["codec_type"] == "audio" for s in info["streams"])


def fit_filter(size, master):
    """Fit the display aspect, including non-square input pixels, into an exact canvas."""
    match = re.fullmatch(r"\s*([0-9]+)\s*[xX×]\s*([0-9]+)\s*", size)
    if not match:
        raise ValueError("Use --size WIDTHxHEIGHT, e.g. 1080x1920")
    width, height = map(int, match.groups())
    if min(width, height) < 2 or (not master and (width % 2 or height % 2)):
        raise ValueError("Use dimensions of at least 2 pixels and even sides for H.264")
    # FFmpeg evaluates dar after autorotation. Quantize the fit before padding so
    # a rounded inner edge does not change the pixel aspect of the entire canvas.
    unit = 1 if master else 2

    def fit(a, b):
        return f"'max({unit},{unit}*round(min({a},{b})/{unit}))'"

    scale = f"scale={fit(width, f'{height}*dar')}:{fit(height, f'{width}/dar')}:flags=lanczos"
    return (width, height), f"{scale},setsar=1,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2"


def verify_video(info, size, fps):
    video = next(s for s in info["streams"] if s["codec_type"] == "video"
                 and not s.get("disposition", {}).get("attached_pic"))
    if size:
        coded = (video["width"], video["height"])
        sar = video.get("sample_aspect_ratio")
        if coded != size or display_size(video) != size or sar not in (None, "0:1", "N/A", "1:1"):
            raise ValueError(f"Expected {size[0]}x{size[1]} square pixels, got {coded[0]}x{coded[1]} SAR {sar}")
    if fps is not None:
        actual = parse_fps(video.get("avg_frame_rate")) or parse_fps(video.get("r_frame_rate"))
        if actual is None or not math.isclose(actual, fps, rel_tol=1e-9):
            raise ValueError(f"Expected {fps} fps, got {actual or 'unknown'}")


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


def caption_pages(path, duration=None):
    pages = []
    if check_captions(path, duration, None, pages=pages):
        raise ValueError(f"Check {path.name} against the actual video. Use a valid UTF-8 SRT or VTT.")
    if any(right[0] < left[1] for left, right in zip(pages, pages[1:])):
        raise ValueError(f"{path.name}: overlapping cues. Split speakers into separate tracks or retime the cues.")
    return pages


def extract_pages(path, index, dest, duration=None):
    capture("ffmpeg", "-nostdin", "-n", "-v", "error", "-xerror", "-i", str(path),
            "-map", f"0:s:{index}", "-c:s", "srt", str(dest))
    return caption_pages(dest, duration)


def subtitle_options(args, src, out, info, folder):
    indices = getattr(args, "subtitle", None) or []
    files = getattr(args, "subtitle_file", None) or []
    languages = getattr(args, "subtitle_language", None) or []
    tracks = subtitles(info)
    if languages and len(languages) != len(indices) + len(files):
        raise ValueError("Use one --subtitle-language per selected track (embedded first, then sidecars).")
    if len(indices) != len(set(indices)):
        raise ValueError("Duplicate --subtitle. Choose each input subtitle track once.")
    if (indices or files) and out.suffix.lower() not in (".mp4", ".mov"):
        raise ValueError("Selectable subtitles require MP4 or MOV here. For other containers use a compatible muxer.")
    inputs, options, expected = [], [], []
    for index in indices:
        if not 0 <= index < len(tracks):
            raise ValueError(f"No input subtitle track s:{index}. Found {len(tracks)}. Use probe.py to list tracks.")
    skipped = [f"s:{i}" for i in range(len(tracks)) if i not in indices]
    if skipped:
        print("WARNING: omitting " + ", ".join(skipped) + ". Repeat --subtitle N for tracks to keep.")

    def add(mapping, codec, lang, pages):
        n = len(expected)
        lang = languages[n].lower() if languages else lang
        if not re.fullmatch("[a-z]{3}", lang):
            raise ValueError("Use three-letter ISO 639-2 codes, e.g. --subtitle-language rus.")
        options.extend(["-map", mapping, f"-c:s:{n}", "copy" if codec == "mov_text" else "mov_text",
                        f"-metadata:s:s:{n}", f"language={lang}", f"-disposition:s:{n}", "0"])
        expected.append((lang, pages))
        print(f"Input {mapping} -> output s:{n} mov_text {lang} ({len(pages)} cues)")

    for index in indices:
        track = tracks[index]
        codec = track.get("codec_name", "unknown")
        if codec not in ("mov_text", "subrip", "webvtt"):
            raise ValueError(f"Unsupported s:{index} {codec}. Keep the original in a compatible container "
                             "or supply a proofread plain SRT with --subtitle-file.")
        pages = extract_pages(src, index, folder / f"input-{index}.srt")
        add(f"0:s:{index}", codec, language(track), pages)
    for i, filename in enumerate(files, 1):
        path = Path(filename).resolve(strict=True)
        if path == out.resolve() or (out.exists() and path.samefile(out)):
            raise ValueError("Subtitle input and output must be different files")
        if path.suffix.lower() not in (".srt", ".vtt"):
            raise ValueError(f"{path.name}: use a plain UTF-8 SRT or VTT file for MP4/MOV.")
        inputs.extend(["-f", "srt" if path.suffix.lower() == ".srt" else "webvtt", "-i", str(path)])
        add(f"{i}:s:0", "text", "und", caption_pages(path))
    return inputs, options, expected


def verify_subtitles(path, info, expected):
    tracks = subtitles(info)
    if len(tracks) != len(expected):
        raise ValueError(f"Expected {len(expected)} output subtitle tracks, got {len(tracks)}")
    if not tracks:
        return
    video = next(s for s in info["streams"] if s["codec_type"] == "video"
                 and not s.get("disposition", {}).get("attached_pic"))
    duration = video.get("duration")
    limit = float(duration) + .001 if duration not in (None, "N/A") else None
    for n, (track, (lang, original)) in enumerate(zip(tracks, expected)):
        if track.get("codec_name") != "mov_text" or language(track) != lang:
            raise ValueError(f"Output s:{n} must be mov_text {lang}. Check container and language codes.")
        decoded = extract_pages(path, n, path.parent / f"output-{n}.srt", limit)
        if len(decoded) != len(original):
            raise ValueError(f"Output s:{n} has {len(decoded)} of {len(original)} cues. Check source timing.")
        for i, ((start, end, text), (a, b, body)) in enumerate(zip(original, decoded), 1):
            if max(abs(start - a), abs(end - b)) > 2 or text.strip() != body.strip():
                raise ValueError(f"Output s:{n} cue {i} changed. Check timing and use plain SRT without styling.")


def verify(path, expect_audio, target, expected_subtitles=()):
    info, tracks = probe(path)
    if tracks != int(expect_audio):
        raise ValueError(f"Expected {int(expect_audio)} output audio tracks, got {tracks}")
    verify_subtitles(path, info, expected_subtitles)
    print(json.dumps(info, ensure_ascii=False))
    if not tracks:
        print("No audio stream")
        return info
    log = audio_log(path, 0, "ebur128=peak=true:framelog=verbose")
    _, header, summary = log.rpartition("Summary:")
    m = re.search(r"I:\s+(-?\d+(?:\.\d+)?) LUFS", summary)
    if not header or not m:
        raise ValueError("Missing or incomplete EBU R128 measurement for output a:0")
    print(header + summary.rstrip())
    if target is not None and abs(float(m[1]) - target) > 1.0:
        print(f"WARNING: integrated loudness {m[1]} LUFS misses the {target} LUFS target. Check peaks and mix.")
    return info


def export(a):
    src = a.src.resolve(strict=True)
    out = a.out.absolute()
    if out.resolve() == src or (out.exists() and out.samefile(src)):
        raise ValueError("Input and output must be different files")
    if out.is_symlink() or (out.exists() and not out.is_file()):
        raise ValueError(f"Expected a regular output path: {out}")
    if out.exists() and not a.overwrite:
        raise ValueError(f"{out} already exists. Choose a new filename")
    default_size, vargs, aargs, lufs = PRESETS[a.preset]
    size = default_size if a.size is None else a.size
    dimensions = fps = None
    vf = []
    if size is not None:
        dimensions, fit = fit_filter(size, a.preset == "master")
        vf.append(fit)
    if a.fps is not None:
        fps = parse_fps(a.fps)
        if fps is None:
            raise ValueError("Use a positive --fps up to 1000, e.g. 25 or 30000/1001")
        vf.append(f"fps={fps}")
    if a.preset != "master":
        vf.append("format=yuv420p")
    info, tracks = probe(src)
    if a.track is not None and not 0 <= a.track < tracks:
        raise ValueError(f"No input audio track a:{a.track}. Found {tracks} audio tracks (zero-based)")
    track = a.track if a.track is not None else 0
    cmd = ["-map", "0:V:0"]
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
        inputs, subs, expected = subtitle_options(a, src, out, info, Path(folder))
        subprocess.run(["ffmpeg", "-nostdin", "-n", "-xerror", "-v", "error", "-stats",
                        "-i", str(src), *inputs, *cmd, *subs, str(staged)], check=True)
        result = verify(staged, bool(tracks), target, expected)
        verify_video(result, dimensions, fps)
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
    ap.add_argument("--fps", help="Convert to a frame rate such as 25 or 30000/1001")
    ap.add_argument("--loudnorm", action="store_true")
    ap.add_argument("--track", type=int, help="Export this zero-based audio track (default: first if present)")
    ap.add_argument("--subtitle", type=int, action="append", metavar="N",
                    help="Select embedded subtitle s:N. Repeat for multiple tracks (default: none)")
    ap.add_argument("--subtitle-file", type=Path, action="append", metavar="FILE",
                    help="Attach an aligned UTF-8 SRT or VTT as a selectable track. Repeat as needed")
    ap.add_argument("--subtitle-language", action="append", metavar="LANG",
                    help="ISO 639-2 code per selected track, embedded first (default: source or und)")
    ap.add_argument("--overwrite", action="store_true", help="Replace a previous export only after verification")
    try:
        export(ap.parse_args())
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        ap.exit(1, f"Export: {exc}\n")


if __name__ == "__main__":
    main()
