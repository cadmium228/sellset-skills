#!/usr/bin/env python3
"""Review the catalogue tile next to an annotated copy. Optional neighbours are supplied images only."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from PIL import Image, ImageDraw
from common import Fail, die, fail_from, reconfigure_stdio
from compare import board, save_sheet, thumbnail
from zones import overlays


def annotated(image: Image.Image, market: str) -> Image.Image:
    out = image.convert("RGBA")
    for name, coords in overlays(market):
        layer = Image.new("RGBA", out.size)
        draw = ImageDraw.Draw(layer)
        x0, y0, x1, y1 = [round(v * side) for v, side in zip(coords, out.size * 2)]
        rgb = (26, 103, 216) if name == "WB" else (229, 55, 67)
        draw.rectangle((x0, y0, x1-1, y1-1), fill=rgb + (60,), outline=rgb + (224,),
                       width=max(1, out.width // 200))
        out = Image.alpha_composite(out, layer)
    return out.convert("RGB")


def main():
    reconfigure_stdio()
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("image", type=Path)
    p.add_argument("--market", choices=("ozon", "wb", "yandex", "all"), default="all")
    p.add_argument("--beside", type=Path, nargs="+", help="local cards to compare in a catalogue row")
    p.add_argument("--width", type=int, default=240)
    p.add_argument("-o", type=Path)
    p.add_argument("--replace", action="store_true")
    a = p.parse_args()
    try:
        clean = thumbnail(a.image, a.width)
        peers = a.beside or []
        tiles = [(thumbnail(path, a.width), path.stem) for path in peers]
        mid = len(peers) // 2
        tiles.insert(mid, (clean, f"{a.width} px   /   {a.image.stem}"))
        markets = ("ozon", "wb") if a.market == "all" else (a.market,)
        for market in markets:
            label = "Ozon + Yandex" if a.market == "all" and market == "ozon" else market.upper()
            tiles.append((annotated(clean, market), label + "   /   zones"))
        path = a.o or a.image.with_name(a.image.stem + "." + a.market + ".preview.png")
        save_sheet(board(tiles, min(5, len(tiles))), path, [a.image] + peers, a.replace)
        print("Tint = approximate overlay risk. This local simulation cannot assess moderation.")
    except Fail as exc:
        fail_from(exc)
    except (OSError, ValueError) as exc:
        die(str(exc))


if __name__ == "__main__":
    main()
