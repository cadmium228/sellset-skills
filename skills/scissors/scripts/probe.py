"""One-line technical summary per media file (needs ffprobe on PATH).

usage: python probe.py FILE [FILE ...]
Prints: name  display WxH  rotation  fps (possible VFR)  duration  codec/pix_fmt  HDR  audio  subtitles
"""
from fractions import Fraction
import json
import subprocess
import sys


def probe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path],
        capture_output=True, check=True).stdout
    return json.loads(out)


def rotation(stream):
    rot = int(stream.get("tags", {}).get("rotate", 0) or 0)
    for sd in stream.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = int(sd["rotation"])
    return rot % 360


def display_size(stream):
    """Square-pixel display dimensions after applying sample aspect ratio and rotation."""
    w, h = stream["width"], stream["height"]
    sar = stream.get("sample_aspect_ratio")
    if sar and sar not in ("0:1", "N/A"):
        w = round(w * Fraction(sar.replace(":", "/")))
    if rotation(stream) in (90, 270):
        w, h = h, w
    if min(w, h) <= 0:
        raise ValueError("Invalid display aspect ratio")
    return w, h


def subtitles(info):
    return [s for s in info.get("streams", []) if s["codec_type"] == "subtitle"]


def language(track):
    return (track.get("tags", {}).get("language") or "und").lower()


def fps(rate):
    n, d = (rate or "0/1").split("/")
    return float(n) / float(d) if float(d) else 0.0


def summary(path):
    info = probe(path)
    v = next((s for s in info["streams"] if s["codec_type"] == "video"
              and not s.get("disposition", {}).get("attached_pic")), None)
    tracks = [s for s in info["streams"] if s["codec_type"] == "audio"]
    labels = []
    for index, track in enumerate(tracks):
        lang = language(track)
        suffix = f" {lang}" if lang != "und" else ""
        labels.append(f"a:{index} {track['codec_name']} {track.get('sample_rate')}Hz ch={track.get('channels')}{suffix}")
    aud = " | ".join(labels) or "no-audio"
    subs = []
    for index, track in enumerate(subtitles(info)):
        flags = "".join(f" {name}" for name in ("default", "forced") if track.get("disposition", {}).get(name))
        subs.append(f"s:{index} {track.get('codec_name', 'unknown')} {language(track)}{flags}")
    if subs:
        aud += "  " + " | ".join(subs)
    duration = info["format"].get("duration")
    dur = f"{float(duration):.2f}s" if duration not in (None, "N/A") else "duration unknown"
    if v is None:
        if not tracks:
            raise ValueError("No audio or video stream (cover art excluded)")
        return f"{path}  audio-only  {dur}  {aud}"
    w, h = display_size(v)
    rot = rotation(v)
    coded = "" if (w, h) == (v["width"], v["height"]) else f" coded={v['width']}x{v['height']}"
    r, avg = fps(v.get("r_frame_rate")), fps(v.get("avg_frame_rate"))
    vfr = " possible-VFR" if r and avg and abs(r - avg) > 0.01 else ""
    trc = v.get("color_transfer", "")
    hdr = {"arib-std-b67": "HDR-HLG", "smpte2084": "HDR-PQ"}.get(trc, "SDR")
    if any("dovi" in str(sd).lower() for sd in v.get("side_data_list", []) or []):
        hdr += "+DolbyVision"
    return (f"{path}  {w}x{h} rot={rot}{coded}  {avg or r:.3f}fps{vfr}  {dur}  "
            f"{v['codec_name']}/{v.get('pix_fmt')}  {hdr}  {aud}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    failed = False
    for p in sys.argv[1:]:
        try:
            print(summary(p))
        except Exception as e:  # keep going on bad files
            failed = True
            print(f"{p}  ERROR {e}")
    if failed:
        sys.exit(1)
