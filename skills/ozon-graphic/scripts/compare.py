#!/usr/bin/env python3
"""Compare the delivered raster images at a common catalogue width, in input order."""
from __future__ import annotations

import argparse
import math
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
from PIL import Image, ImageDraw, ImageFont, ImageOps
from common import Fail, die, fail_from, reconfigure_stdio
from publish import check_outputs, publish


def font(size: int):
    for name in ("segoeui.ttf", "DejaVuSans.ttf", "Arial.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def thumbnail(path: Path, width: int) -> Image.Image:
    if not 64 <= width <= 1200:
        raise Fail("tile width must be 64–1200 px")
    with Image.open(path) as src:
        src = ImageOps.exif_transpose(src)
        height = round(width * src.height / src.width)
        if not 1 <= height <= width * 5:
            raise Fail(f"unexpected card ratio: {path}")
        rgba = src.convert("RGBA").resize((width, height), Image.LANCZOS)
        paper = Image.new("RGB", rgba.size, "white")
        paper.paste(rgba, mask=rgba.getchannel("A"))
        return paper


def board(tiles: list[tuple[Image.Image, str]], columns: int = 3) -> Image.Image:
    """Keep true ratios and common width. Never crop or stretch to equalise heights."""
    if not tiles or not 1 <= columns <= 10:
        raise Fail("supply images and 1–10 columns")
    columns = min(columns, len(tiles))
    w = tiles[0][0].width
    gap = max(14, w // 14)
    line = max(28, w // 8)
    heights = [max(t.height for t, _ in tiles[i:i+columns]) for i in range(0, len(tiles), columns)]
    size = columns * (w + gap) + gap, sum(heights) + len(heights) * (gap + line) + gap
    if math.prod(size) > 60_000_000:
        raise Fail("sheet too large; lower --width or split into groups")
    out = Image.new("RGB", size, "#eff1f5")
    draw = ImageDraw.Draw(out)
    face = font(max(12, min(24, w // 17)))
    y = gap
    for row, h in enumerate(heights):
        for j, (tile, label) in enumerate(tiles[row*columns:(row+1)*columns]):
            x = gap + j * (w + gap)
            label = label[:160]
            if draw.textlength(label, font=face) > w - 4:
                while label and draw.textlength(label + "...", font=face) > w - 4:
                    label = label[:-1]
                label += "..."
            draw.text((x + 1, y + 1), label, fill="#293549", font=face)
            out.paste(tile, (x, y + line))
        y += line + h + gap
    return out


def save_sheet(image: Image.Image, path: Path, inputs: list[Path], replace: bool) -> None:
    if path.suffix.lower() != ".png":
        raise Fail("choose a .png output path")
    check_outputs([path], set(inputs))
    if path.exists() and not replace:
        raise Fail(f"already exists: {path}", "choose -o or pass --replace to update this diagnostic")
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent, prefix=".sheet-") as temp:
        file = Path(temp) / path.name
        image.save(file, "PNG")
        publish([file], path.parent, failed=False)
    print(f"review only: {path} ({image.width}×{image.height})")


def make_sheet(images: list[Path], width: int, columns: int) -> Image.Image:
    tiles = [(thumbnail(p, width), f"{i:02}   {p.stem.removesuffix('.thumb')}") for i, p in enumerate(images, 1)]
    return board(tiles, columns)


def main():
    reconfigure_stdio()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("images", nargs="+", type=Path)
    parser.add_argument("--width", type=int, default=240)
    parser.add_argument("--columns", type=int, default=3)
    parser.add_argument("-o", type=Path, help="output PNG (default: comparison.png by first input)")
    parser.add_argument("--replace", action="store_true")
    a = parser.parse_args()
    try:
        sheet = make_sheet(a.images, a.width, a.columns)
        save_sheet(sheet, a.o or a.images[0].with_name("comparison.png"), a.images, a.replace)
    except Fail as exc:
        fail_from(exc)
    except (OSError, ValueError) as exc:
        die(str(exc))


if __name__ == "__main__":
    main()
