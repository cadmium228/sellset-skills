#!/usr/bin/env python3
"""Prepare stock/photo/video media for a landing page.

Images -> cropped, resized WebP variants (one per requested width).
Video  -> web-optimised H.264 MP4 (no audio, faststart) + WebP poster.

Examples:
  python prepare_media.py image hero.jpg out/ hero --widths 1600,960 --ratio 16:9
  python prepare_media.py image cat.jpg  out/ card --widths 1200 --ratio 16:10 --focus 0.5,0.4
  python prepare_media.py image render.png out/ product --widths 1100,700 --ratio 13:14 --alpha
  python prepare_media.py video clip.mp4 out/ hero --width 1280 --crf 29 --trim 3:9 --pingpong --poster-at 2

Needs: Pillow (images). ffmpeg on PATH (video). No network access.
The script prints the exact width/height values to put into <img>/<video>.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path


def parse_ratio(value: str) -> tuple[float, float]:
    for sep in (":", "/", "x"):
        if sep in value:
            a, b = value.split(sep, 1)
            w, h = float(a), float(b)
            if w <= 0 or h <= 0:
                break
            return w, h
    raise argparse.ArgumentTypeError("Use W:H, e.g. 16:10")


def parse_widths(value: str) -> list[int]:
    widths = []
    for part in value.split(","):
        part = part.strip()
        if not part:
            continue
        n = int(part)
        if n < 80:
            raise argparse.ArgumentTypeError("Widths must be >= 80 px")
        widths.append(n)
    if not widths:
        raise argparse.ArgumentTypeError("Give at least one width, e.g. 1600,960,640")
    return sorted(set(widths), reverse=True)


def parse_focus(value: str) -> tuple[float, float]:
    try:
        x, y = (float(v) for v in value.split(",", 1))
    except ValueError as exc:
        raise argparse.ArgumentTypeError("Use X,Y in 0..1, e.g. 0.5,0.4") from exc
    if not (0 <= x <= 1 and 0 <= y <= 1):
        raise argparse.ArgumentTypeError("Focus values must be between 0 and 1")
    return x, y


def prepare_image(args: argparse.Namespace) -> int:
    try:
        from PIL import Image, ImageOps
    except ImportError:
        print("Pillow is required: python -m pip install pillow", file=sys.stderr)
        return 2
    src = Path(args.src)
    if not src.is_file():
        print(f"Source image not found: {src}", file=sys.stderr)
        return 2
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    ratio_w, ratio_h = args.ratio
    with Image.open(src) as image:
        image = ImageOps.exif_transpose(image)
        image = image.convert("RGBA" if args.alpha else "RGB")
        src_w, src_h = image.size
        target_h = None
        for width in args.widths:
            if not args.allow_upscale and width > src_w:
                continue
            height = round(width * ratio_h / ratio_w)
            # Crop to the requested ratio around the focus point, then resize.
            crop_w, crop_h = src_w, round(src_w * ratio_h / ratio_w)
            if crop_h > src_h:
                crop_h, crop_w = src_h, round(src_h * ratio_w / ratio_h)
            fx, fy = args.focus
            left = round((src_w - crop_w) * fx)
            top = round((src_h - crop_h) * fy)
            box = (left, top, left + crop_w, top + crop_h)
            variant = image.crop(box).resize((width, height), Image.LANCZOS)
            dest = outdir / f"{args.name}-{width}.webp"
            variant.save(dest, "WEBP", quality=args.quality, method=6)
            size_kb = dest.stat().st_size / 1024
            print(f"{dest}  {width}x{height}  {size_kb:.0f} KB")
            target_h = height
        if target_h is None:
            print("Every requested width exceeds the source; add a smaller width or pass --allow-upscale.", file=sys.stderr)
            return 1
    print(f"Use: width=\"{args.widths[0]}\" height=\"{round(args.widths[0] * ratio_h / ratio_w)}\" (natural ratio {ratio_w:g}:{ratio_h:g})")
    return 0


def prepare_video(args: argparse.Namespace) -> int:
    if shutil.which("ffmpeg") is None:
        print("ffmpeg is required and was not found on PATH.", file=sys.stderr)
        return 2
    src = Path(args.src)
    if not src.is_file():
        print(f"Source video not found: {src}", file=sys.stderr)
        return 2
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    dest = outdir / f"{args.name}.mp4"
    chain = []
    if args.trim:
        start, end = (float(v) for v in args.trim.split(":", 1))
        chain.append(f"trim=start={start}:end={end},setpts=PTS-STARTPTS")
    chain.append(f"scale={args.width}:-2:flags=lanczos")
    if args.pingpong:
        base = ",".join(chain)
        filter_complex = (
            f"[0:v]{base},split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1[out]"
        )
    else:
        filter_complex = f"[0:v]{','.join(chain)}[out]"
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error", "-i", str(src),
        "-filter_complex", filter_complex, "-map", "[out]",
        "-an", "-c:v", "libx264", "-preset", "slow", "-crf", str(args.crf),
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(dest),
    ]
    run = subprocess.run(cmd, capture_output=True, text=True)
    if run.returncode != 0:
        print(run.stderr.strip() or "ffmpeg failed", file=sys.stderr)
        return 1
    size_kb = dest.stat().st_size / 1024
    print(f"{dest}  {size_kb:.0f} KB")
    if args.poster_at is not None:
        poster = outdir / f"{args.name}-poster.webp"
        cmd = [
            "ffmpeg", "-y", "-loglevel", "error", "-ss", str(args.poster_at),
            "-i", str(dest), "-frames:v", "1",
            "-c:v", "libwebp", "-quality", str(args.poster_quality), str(poster),
        ]
        run = subprocess.run(cmd, capture_output=True, text=True)
        if run.returncode != 0:
            print(run.stderr.strip() or "poster extraction failed", file=sys.stderr)
            return 1
        print(f"{poster}  {poster.stat().st_size / 1024:.0f} KB")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="kind", required=True)

    image = sub.add_parser("image", help="crop + resize an image to WebP variants")
    image.add_argument("src")
    image.add_argument("outdir")
    image.add_argument("name", help="output base name, e.g. card-therapist")
    image.add_argument("--widths", type=parse_widths, default=parse_widths("1600,960,640"))
    image.add_argument("--ratio", type=parse_ratio, default=parse_ratio("16:10"))
    image.add_argument("--focus", type=parse_focus, default=(0.5, 0.5), help="crop focus X,Y (0..1), default 0.5,0.5")
    image.add_argument("--quality", type=int, default=78)
    image.add_argument("--allow-upscale", action="store_true")
    image.add_argument("--alpha", action="store_true", help="keep transparency (RGBA) — for cutouts, logos, PNG renders on a transparent film")
    image.set_defaults(func=prepare_image)

    video = sub.add_parser("video", help="transcode a video to web MP4 + poster")
    video.add_argument("src")
    video.add_argument("outdir")
    video.add_argument("name", help="output base name, e.g. hero")
    video.add_argument("--width", type=int, default=1280, help="output width, height follows the source ratio")
    video.add_argument("--crf", type=int, default=29, help="H.264 quality (lower is bigger/better), default 29")
    video.add_argument("--trim", help="cut a segment: START:END in seconds")
    video.add_argument("--pingpong", action="store_true", help="play the segment forward then backward for a seamless loop")
    video.add_argument("--poster-at", type=float, default=1.0, help="seconds into the result for the poster frame; omit to skip")
    video.add_argument("--poster-quality", type=int, default=72)
    video.set_defaults(func=prepare_video)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
