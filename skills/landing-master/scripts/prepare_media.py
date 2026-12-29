#!/usr/bin/env python3
"""Prepare stock/photo/video media for a landing page.

Images -> cropped, resized WebP variants (one per requested width).
Video  -> web-optimised H.264 MP4 (no audio, faststart) + optional WebP poster.

Examples:
  python prepare_media.py image hero.jpg out/ hero --widths 1600,960 --ratio 16:9
  python prepare_media.py image cat.jpg  out/ card --widths 1200 --ratio 16:10 --focus 0.5,0.4
  python prepare_media.py image render.png out/ product --widths 1100,700 --ratio 13:14 --alpha
  python prepare_media.py video clip.mp4 out/ hero --width 1280 --crf 29 --trim 3:9 --pingpong --poster-at 2

Needs: Pillow (images). ffmpeg on PATH (video), ffprobe for video dimensions.
Only generated sizes are reported. Keep originals separate from derivatives.
"""
from __future__ import annotations

import argparse
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def parse_name(value: str) -> str:
    if not value.strip() or value in {".", ".."} or Path(value).name != value:
        raise argparse.ArgumentTypeError("Use a base name. Put the directory in outdir.")
    return value


def parse_ratio(value: str) -> tuple[float, float]:
    for sep in (":", "/", "x"):
        if sep in value:
            a, b = value.split(sep, 1)
            w, h = float(a), float(b)
            if not (0 < w < math.inf and 0 < h < math.inf and 0 < w / h < math.inf):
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
        if not 80 <= n <= 16383:
            raise argparse.ArgumentTypeError("WebP widths must be 80..16383 px")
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


def parse_trim(value: str) -> tuple[float, float]:
    try:
        start, end = map(float, value.split(":", 1))
    except ValueError as exc:
        raise argparse.ArgumentTypeError("Use START:END in seconds") from exc
    if not 0 <= start < end < math.inf:
        raise argparse.ArgumentTypeError("Trim needs finite seconds, 0 <= START < END")
    return start, end


def check_destinations(src: Path, targets: list[Path]) -> None:
    for target in targets:
        if target.is_symlink() or (target.exists() and (not target.is_file() or target.samefile(src))):
            raise ValueError(f"Choose another output name or directory for {target}")


def publish(staged: Path, targets: list[Path]) -> None:
    """Restore the previous set if a later file cannot be replaced, e.g. an open poster."""
    if len(targets) == 1:
        (staged / targets[0].name).replace(targets[0])
        return
    backup = Path(tempfile.mkdtemp(prefix=".previous-media-", dir=targets[0].parent))
    replaced = []
    unresolved = []
    try:
        # Only earlier replacements need rollback if the last operation fails.
        for target in targets[:-1]:
            if target.exists():
                shutil.copy2(target, backup / target.name)
        for target in targets:
            (staged / target.name).replace(target)
            replaced.append(target)
    except OSError as exc:
        for target in reversed(replaced):
            previous = backup / target.name
            try:
                if previous.exists():
                    previous.replace(target)
                else:
                    target.unlink(missing_ok=True)
            except OSError:
                unresolved.append(target.name)
        if unresolved:
            raise OSError(f"Cannot restore {', '.join(unresolved)}. Retained backups in {backup}") from exc
        raise
    finally:
        if not unresolved:
            shutil.rmtree(backup, ignore_errors=True)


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
    ratio_w, ratio_h = args.ratio
    with Image.open(src) as image:
        image = ImageOps.exif_transpose(image)
        src_w, src_h = image.size
        # Check both dimensions of the usable crop, not the full photograph.
        if src_w / src_h > ratio_w / ratio_h:
            crop_w, crop_h = round(src_h * (ratio_w / ratio_h)), src_h
        else:
            crop_w, crop_h = src_w, round(src_w * (ratio_h / ratio_w))
        if min(crop_w, crop_h) < 1:
            raise ValueError("The requested ratio leaves an empty crop.")
        variants = []
        for width in args.widths:
            raw_height = width * (ratio_h / ratio_w)
            if not math.isfinite(raw_height) or not 1 <= round(raw_height) <= 16383:
                raise ValueError(f"Invalid WebP height for width {width} and ratio {ratio_w:g}:{ratio_h:g}.")
            height = round(raw_height)
            if not args.allow_upscale and (width > crop_w or height > crop_h):
                print(f"Skipped {width}x{height}: crop is {crop_w}x{crop_h}.", file=sys.stderr)
                continue
            variants.append((width, height, outdir / f"{args.name}-{width}.webp"))
        if not variants:
            print("Every size exceeds the crop. Add a smaller width or pass --allow-upscale.", file=sys.stderr)
            return 1
        targets = [dest for _, _, dest in variants]
        check_destinations(src, targets)
        fx, fy = args.focus
        left = round((src_w - crop_w) * fx)
        top = round((src_h - crop_h) * fy)
        box = (left, top, left + crop_w, top + crop_h)
        crop = image.crop(box).convert("RGBA" if args.alpha else "RGB")
        outdir.mkdir(parents=True, exist_ok=True)
        # Encode all requested derivatives before replacing any previous output.
        with tempfile.TemporaryDirectory(dir=outdir) as tmp:
            resampling = getattr(Image, "Resampling", Image)
            for width, height, dest in variants:
                variant = crop.resize((width, height), resampling.LANCZOS)
                variant.save(Path(tmp) / dest.name, "WEBP", quality=args.quality, method=6)
            publish(Path(tmp), targets)
            for width, height, dest in variants:
                print(f"{dest}  {width}x{height}  {dest.stat().st_size / 1024:.0f} KB")
    width, height, _ = variants[0]
    print(f'Use: width="{width}" height="{height}" (natural ratio {ratio_w:g}:{ratio_h:g})')
    return 0


def encode(options: list[str], target: Path) -> bool:
    run = subprocess.run(
        ["ffmpeg", "-nostdin", "-y", "-loglevel", "error", *options, str(target)],
        capture_output=True, text=True, errors="replace",
    )
    if run.returncode:
        print(run.stderr.strip() or "ffmpeg failed", file=sys.stderr)
        return False
    # Seeking past the final frame can return 0 without writing an image.
    return target.is_file() and target.stat().st_size > 0


def video_dimensions(path: Path) -> str:
    if not shutil.which("ffprobe"):
        return ""
    probe = subprocess.run([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height", "-of", "csv=p=0:s=x", str(path),
    ], capture_output=True, text=True, errors="replace")
    if probe.returncode:
        raise ValueError(probe.stderr.strip() or "Could not read encoded video.")
    dimensions = probe.stdout.strip().split("x")
    if len(dimensions) != 2 or not all(v.isdigit() and int(v) > 0 for v in dimensions):
        raise ValueError("No usable video stream in encoded output.")
    return "x".join(dimensions)


def prepare_video(args: argparse.Namespace) -> int:
    if shutil.which("ffmpeg") is None:
        print("ffmpeg is required and was not found on PATH.", file=sys.stderr)
        return 2
    src = Path(args.src)
    if not src.is_file():
        print(f"Source video not found: {src}", file=sys.stderr)
        return 2
    outdir = Path(args.outdir)
    dest = outdir / f"{args.name}.mp4"
    poster = outdir / f"{args.name}-poster.webp"
    targets = [dest] if args.no_poster else [dest, poster]
    check_destinations(src, targets)
    outdir.mkdir(parents=True, exist_ok=True)
    chain = []
    if args.trim:
        start, end = args.trim
        chain.append(f"trim=start={start}:end={end},setpts=PTS-STARTPTS")
    # Honor display aspect ratio for anamorphic sources and encode square pixels.
    chain.append(f"scale={args.width}:max(2\\,round({args.width}/dar/2)*2):flags=lanczos,setsar=1")
    if args.pingpong:
        base = ",".join(chain)
        filter_complex = (
            f"[0:V:0]{base},split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1[out]"
        )
    else:
        filter_complex = f"[0:V:0]{','.join(chain)}[out]"
    options = [
        "-i", str(src.resolve()), "-abort_on", "empty_output",
        "-filter_complex", filter_complex, "-map", "[out]",
        "-an", "-c:v", "libx264", "-preset", "slow", "-crf", str(args.crf),
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
    ]
    with tempfile.TemporaryDirectory(dir=outdir.resolve()) as tmp:
        clip = Path(tmp) / dest.name
        frame = Path(tmp) / poster.name
        if not encode(options, clip):
            print("No video produced. Check the source and trim interval.", file=sys.stderr)
            return 1
        size = video_dimensions(clip)
        if not args.no_poster:
            times = (1.0, 0.0) if args.poster_at is None else (args.poster_at,)
            for at in times:
                if encode(["-ss", str(at), "-i", str(clip), "-frames:v", "1", "-c:v", "libwebp",
                           "-quality", str(args.poster_quality)], frame):
                    break
            else:
                print("No poster frame. Check --poster-at against the encoded clip.", file=sys.stderr)
                return 1
        publish(Path(tmp), targets)
        print(f"{dest}  {size or 'dimensions not measured (ffprobe unavailable)'}  {dest.stat().st_size / 1024:.0f} KB")
        if not args.no_poster:
            print(f"{poster}  {size}  {poster.stat().st_size / 1024:.0f} KB  (at {at:g}s)")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="kind", required=True)

    image = sub.add_parser("image", help="crop + resize an image to WebP variants")
    image.add_argument("src")
    image.add_argument("outdir")
    image.add_argument("name", type=parse_name, help="output base name, e.g. card-therapist")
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
    video.add_argument("name", type=parse_name, help="output base name, e.g. hero")
    video.add_argument("--width", type=int, default=1280, help="output width, height follows the source ratio")
    video.add_argument("--crf", type=int, default=29, help="H.264 quality (lower is bigger/better), default 29")
    video.add_argument("--trim", type=parse_trim, help="cut a segment: START:END in seconds")
    video.add_argument("--pingpong", action="store_true", help="play the segment forward then backward for a seamless loop")
    poster = video.add_mutually_exclusive_group()
    poster.add_argument("--poster-at", type=float, help="seconds into the result (default: 1 s or first frame for short clips)")
    poster.add_argument("--no-poster", action="store_true", help="encode only the MP4")
    video.add_argument("--poster-quality", type=int, default=72)
    video.set_defaults(func=prepare_video)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.kind == "video":
        if args.width <= 0 or args.width % 2:
            parser.error("--width must be positive and even for H.264 yuv420p")
        if not 0 <= args.crf <= 51:
            parser.error("--crf must be between 0 and 51")
        if args.poster_at is not None and not 0 <= args.poster_at < math.inf:
            parser.error("--poster-at must be a finite nonnegative time")
        if not 0 <= args.poster_quality <= 100:
            parser.error("--poster-quality must be between 0 and 100")
    elif not 0 <= args.quality <= 100:
        parser.error("--quality must be between 0 and 100")
    try:
        return args.func(args)
    except (OSError, ValueError, OverflowError) as exc:
        print(f"Cannot prepare {args.kind}: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
