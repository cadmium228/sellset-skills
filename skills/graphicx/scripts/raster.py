"""Inspect, export or compare still images locally. Requires Pillow with LittleCMS."""
from __future__ import annotations

import argparse
import io
import json
import os
from pathlib import Path
import re
import sys
import tempfile

try:
    from PIL import Image, ImageCms, ImageDraw, ImageOps
    SRGB = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB"))
except ImportError:
    sys.exit("Нужен Pillow с поддержкой LittleCMS (ImageCms).")

Image.init()
INPUTS = [fmt for fmt in ("JPEG", "PNG", "WEBP", "GIF", "TIFF", "BMP", "AVIF") if fmt in Image.OPEN]
OUTPUTS = {".png": "PNG", ".jpg": "JPEG", ".jpeg": "JPEG", ".webp": "WEBP"}
ERRORS = (OSError, ValueError, SyntaxError, Image.DecompressionBombError, ImageCms.PyCMSError)


def load(path: Path) -> tuple[Image.Image, dict]:
    """Normalize EXIF and ICC before reading, compositing or resizing pixels."""
    with Image.open(path, formats=INPUTS) as src:
        if getattr(src, "n_frames", 1) != 1 or getattr(src, "is_animated", False):
            raise ValueError("Многокадровый файл. Выберите отдельный статичный кадр.")
        image = ImageOps.exif_transpose(src)
        data = dict(path=str(path), bytes=path.stat().st_size, format=src.format,
                    size=image.size, mode=image.mode, icc=None)
    if image.mode not in ("1", "L", "LA", "RGB", "RGBA", "P", "PA", "CMYK", "LAB"):
        raise ValueError(f"Режим {image.mode}. Подготовьте 8-битную копию с профилем.")

    profile = image.info.get("icc_profile")
    alpha = None
    channels = image
    if image.mode in ("CMYK", "LAB"):
        if not profile:
            raise ValueError(f"Для {image.mode} нужен исходный ICC-профиль.")
    elif image.mode not in ("L", "RGB") or "transparency" in image.info:
        rgba = image.convert("RGBA")  # Includes indexed palettes and PNG colour keys.
        alpha = rgba.getchannel("A")
        channels = image.convert("L") if image.mode in ("1", "L", "LA") else rgba.convert("RGB")
        del rgba

    if profile:
        source = ImageCms.ImageCmsProfile(io.BytesIO(profile))
        data["icc"] = ImageCms.getProfileDescription(source).strip() or "embedded"
        result = ImageCms.profileToProfile(channels, source, SRGB, outputMode="RGB")
    else:
        result = channels if channels.mode == "RGB" else channels.convert("RGB")
    result.info.clear()
    if alpha is not None and alpha.getextrema()[0] < 255:
        result.putalpha(alpha)
    return result, data


def describe(path: Path) -> None:
    im, data = load(path)
    alpha = im.getchannel("A") if im.mode == "RGBA" else None
    bounds = alpha.getbbox() if alpha is not None else (0, 0, *im.size)
    # Compute the weighted centre of each coarse RGB bin on a small sample.
    bins = {}
    if bounds:
        sample = im.crop(bounds)
        sample.thumbnail((192, 192), Image.Resampling.BOX)
        for count, (r, g, b, a) in sample.convert("RGBA").getcolors(192 * 192):
            if a:
                row = bins.setdefault((r >> 4, g >> 4, b >> 4), [0, 0, 0, 0])
                for i, value in enumerate((1, r, g, b)):
                    row[i] += count * a * value
    colors = ["#" + "".join(f"{round(v / w):02X}" for v in rgb)
              for w, *rgb in sorted(bins.values(), reverse=True)[:6]]
    data.update(transparent=alpha is not None, visible_box=bounds, palette_srgb=colors)
    print(json.dumps(data, ensure_ascii=False))


def save(image: Image.Image, path: Path, fmt: str, **options) -> None:
    """Finish encoding before publishing. Never replace an existing destination."""
    if path.exists() or path.is_symlink():
        raise FileExistsError(f"Путь занят. Выберите новое имя для {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as folder:
        staged = Path(folder) / "output"
        image.save(staged, format=fmt, icc_profile=SRGB.tobytes(), **options)
        if os.name == "nt":
            staged.rename(path)  # On Windows this fails if the destination now exists.
        else:
            os.link(staged, path)
    print(f"{path}  {image.width}x{image.height}  {fmt}  sRGB  {path.stat().st_size} B")


def export(args) -> None:
    fmt = OUTPUTS.get(args.output.suffix.lower())
    if not fmt or fmt not in Image.SAVE:
        raise ValueError("Выберите доступный формат .png, .jpg, .jpeg или .webp.")
    if args.quality is not None and (fmt == "PNG" or not 1 <= args.quality <= 100):
        raise ValueError("--quality принимает 1–100 только для JPEG и WebP.")
    image, _ = load(args.file)
    if args.size:
        if not re.fullmatch(r"[1-9][0-9]*[xX×][1-9][0-9]*", args.size):
            raise ValueError("Задайте --size в пикселях, например 1280x720.")
        w, h = map(int, re.split("[xX×]", args.size))
        if w > image.width or h > image.height:
            raise ValueError(f"Увеличение {image.width}x{image.height}. Нужен больший исходник.")
        if abs(w * image.height - h * image.width) * 2 > max(image.size):
            raise ValueError("Другие пропорции. Перекомпонуйте макет перед экспортом.")
        image = image.resize((w, h), Image.Resampling.LANCZOS)
    if image.mode == "RGBA":
        if args.matte:
            flat = Image.new("RGB", image.size, args.matte)
            flat.paste(image, mask=image.getchannel("A"))
            image = flat
        elif fmt == "JPEG":
            raise ValueError("JPEG не хранит прозрачность. Задайте --matte '#FFFFFF' или выберите PNG/WebP.")
    options = {}
    if fmt == "JPEG":
        options.update(quality=args.quality or 94, subsampling=0)
    if fmt == "WEBP":
        options.update(lossless=args.quality is None, quality=args.quality or 90, exact=True)
    save(image, args.output, fmt, **options)


def proof(args) -> None:
    side, count = args.tile, len(args.files)
    if args.output.suffix.lower() != ".png":
        raise ValueError("Для листа сравнения задайте имя с .png.")
    if not 96 <= side <= 2048 or args.columns < 1:
        raise ValueError("--tile принимает 96–2048, --columns от 1.")
    cols = min(args.columns, count)
    rows = (count + cols - 1) // cols
    width, height = cols * (side + 16) + 16, rows * (side + 40) + 16
    if width * height > 48_000_000:
        raise ValueError("Уменьшите --tile или разделите серию на несколько листов.")
    sheet = Image.new("RGB", (width, height), "#E6E8EB")
    draw = ImageDraw.Draw(sheet)
    for i, path in enumerate(args.files):
        try:
            im, _ = load(path)
        except ERRORS as exc:
            raise ValueError(f"{path} — {exc}") from exc
        x = 16 + i % cols * (side + 16)
        y = 16 + i // cols * (side + 40)
        label = f"{i + 1:02}   {im.width}x{im.height}"
        draw.text((x, y), label, fill="#22242B")
        im.thumbnail((side, side), Image.Resampling.LANCZOS)
        x += (side - im.width) // 2
        y += 24 + (side - im.height) // 2
        if im.mode == "RGBA":
            draw.rectangle((x, y, x + im.width - 1, y + im.height - 1), fill=args.matte)
            sheet.paste(im, (x, y), im.getchannel("A"))
        else:
            sheet.paste(im, (x, y))
    save(sheet, args.output, "PNG")


def matte(value: str) -> str:
    if not re.fullmatch(r"#[a-fA-F0-9]{6}", value):
        raise argparse.ArgumentTypeError("Нужен цвет в виде '#RRGGBB'.")
    return value


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    info = commands.add_parser("info", help="JSON, одна строка на изображение")
    out = commands.add_parser("export", help="Экранная копия sRGB")
    sheet = commands.add_parser("proof", help="Лист сравнения PNG в порядке ввода")
    for cmd in info, sheet:
        cmd.add_argument("files", type=Path, nargs="+")
    for cmd in out, sheet:
        cmd.add_argument("-o", "--output", required=True, type=Path)
        cmd.add_argument("--matte", type=matte, metavar="#RRGGBB")
    out.add_argument("file", type=Path)
    out.add_argument("--size", metavar="WxH", help="Точный размер с теми же пропорциями")
    out.add_argument("--quality", type=int, help="JPEG или WebP с потерями, 1–100")
    sheet.set_defaults(matte="#FFFFFF")
    sheet.add_argument("--tile", type=int, default=320)
    sheet.add_argument("--columns", type=int, default=3)
    args = parser.parse_args()
    if args.action == "info":
        status = 0
        for path in args.files:
            try:
                describe(path)
            except ERRORS as exc:
                print(f"{path} — {exc}", file=sys.stderr)
                status = 1
        return status
    try:
        (export if args.action == "export" else proof)(args)
    except ERRORS as exc:
        print(f"{args.action} — {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
