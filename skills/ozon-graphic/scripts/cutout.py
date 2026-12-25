#!/usr/bin/env python3
"""Remove the background of a product photo (salient-object segmentation with onnxruntime).

    python cutout.py product.jpg                        -> product.png (RGBA), transparent margins trimmed
    python cutout.py product.jpg --check                -> also product.check.jpg: the cutout on dark, magenta and white
    python cutout.py photo.jpg --model all              -> product.models.jpg: all four models side by side, pick one
    python cutout.py photo.jpg --model u2net --fill-holes --crop 300,120,1700,2350
    python cutout.py a.jpg b.jpg --outdir cut/          -> cut/a.png, cut/b.png

Models are downloaded once into the skill cache. Preprocessing and normalisation follow rembg's
session code (rembg/sessions/u2net.py, dis_general_use.py, base.py), read on 2026-12-20.

    isnet   isnet-general-use  1024px  best on clean product shots, 178 MB   (default)
    u2net   u2net               320px  classic all-rounder, 176 MB
    silueta silueta             320px  light e-commerce model, 43 MB
    u2netp  u2netp              320px  tiny and fast, 4.5 MB

Edge shaping: the mask is sharpened (--levels), shrunk by --erode px to drop the light fringe the
model keeps from a white background, then softened by --feather px. Floating debris (straw, leaves,
a bag beside the product) is dropped unless it is a substantial part of the silhouette (--min-part).
--fill-holes gives back solid parts the model punched out (a panel seen through a strap frame).
Both need scipy and are skipped when it is not installed.
"""
from __future__ import annotations

import argparse
import os
import sys
import time

sys.dont_write_bytecode = True  # keep the skill folder free of __pycache__
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import Fail, cache_dir, die, http_download_stream, reconfigure_stdio  # noqa: E402
from imutil import alpha_stats, fit_within, load_font, trim  # noqa: E402

RELEASE = "https://github.com/danielgatis/rembg/releases/download/v0.0.0/"
IMAGENET = dict(mean=(0.485, 0.456, 0.406), std=(0.229, 0.224, 0.225))
MODELS = {
    "isnet": dict(file="isnet-general-use.onnx", size=1024, mean=(0.5, 0.5, 0.5), std=(1.0, 1.0, 1.0), md5="fc16ebd8b0c10d971d3513d564d01e29"),
    "u2net": dict(file="u2net.onnx", size=320, md5="60024c5c889badc19c04ad937298a77b", **IMAGENET),
    "silueta": dict(file="silueta.onnx", size=320, md5="55e59e0d8062d2f5d013f4725ee84782", **IMAGENET),
    "u2netp": dict(file="u2netp.onnx", size=320, md5="8e83ca70e441ab06c318d82300c84806", **IMAGENET),
}
ORDER = ("isnet", "u2net", "silueta", "u2netp")
TILES = [((27, 29, 34), "dark"), ((255, 47, 208), "magenta"), ((242, 242, 242), "white")]


def get_model(name: str) -> str:
    spec = MODELS[name]
    path = os.path.join(cache_dir("models"), spec["file"])
    if not (os.path.isfile(path) and os.path.getsize(path) > 0):
        print(f"downloading {spec['file']} (one time, into the skill cache)...", flush=True)
        http_download_stream(RELEASE + spec["file"], path)
    return path


def normalize(im, mean, std, size):
    """rembg BaseSession.normalize: resize, divide by the brightest level, subtract mean, divide by std."""
    import numpy as np
    from PIL import Image
    im = im.convert("RGB").resize((size, size), Image.LANCZOS)
    pixels = np.asarray(im)
    levels = np.arange(256, dtype=np.float64) / max(pixels.max(), 1e-6)
    tensor = np.empty((1, 3, im.height, im.width), dtype=np.float32)
    for c in range(3):
        tensor[0, c] = ((levels - mean[c]) / std[c]).astype(np.float32)[pixels[:, :, c]]
    return tensor


def predict_mask(session, im, spec):
    import numpy as np
    from PIL import Image
    tensor = normalize(im, spec["mean"], spec["std"], spec["size"])
    out = session.run(None, {session.get_inputs()[0].name: tensor})[0][:, 0, :, :]
    lo, hi = float(out.min()), float(out.max())
    pred = (out - lo) / (hi - lo) if hi != lo else out * 0.0
    return Image.fromarray((pred[0].clip(0, 1) * 255).astype("uint8"), "L").resize(im.size, Image.LANCZOS)


def shape_mask(mask, levels: tuple[float, float], erode: int, feather: float):
    """Sharpen the soft mask, shrink it a little (drops the light fringe), soften the result."""
    import numpy as np
    from PIL import Image, ImageFilter
    lo, hi = levels
    a = np.asarray(mask).astype(np.float32) / 255.0
    t = np.clip((a - lo) / (hi - lo), 0, 1)
    mask = Image.fromarray((t * t * (3 - 2 * t) * 255).astype("uint8"), "L")
    if erode > 0:
        mask = mask.filter(ImageFilter.MinFilter(2 * erode + 1))
    if feather > 0:
        mask = mask.filter(ImageFilter.GaussianBlur(feather))
    return mask


def drop_debris(mask, min_part: float):
    """Zero the parts of the mask that are separate from the product and smaller than min_part of the
    largest part. Returns (mask, removed parts); -1 when scipy is missing and nothing was done."""
    import numpy as np
    from PIL import Image
    if min_part <= 0:
        return mask, 0
    try:
        from scipy import ndimage
    except ImportError:
        return mask, -1
    a = np.asarray(mask)
    labels, count = ndimage.label(a > 96)
    if count <= 1:
        return mask, 0
    sizes = np.bincount(labels.ravel())
    sizes[0] = 0
    keep = sizes >= sizes.max() * min_part
    keep[0] = False
    near = ndimage.binary_dilation(keep[labels], iterations=6)  # keeps the soft fringe of the kept parts
    return Image.fromarray(np.where(near, a, 0), "L"), int(count - int(keep[1:].sum()))


def fill_holes(mask):
    """Give back the parts inside the silhouette that the model wrongly punched out (a solid panel seen
    through a strap frame). Holes that reach the image border are real gaps between parts and stay.
    Tiny pores in a mesh texture are filled too but not counted.
    Returns (mask, notable holes filled); -1 when scipy is missing and nothing was done."""
    import numpy as np
    from PIL import Image
    try:
        from scipy import ndimage
    except ImportError:
        return mask, -1
    a = np.asarray(mask)
    labels, count = ndimage.label(a <= 96)
    if count <= 1:
        return mask, 0
    outer = set(labels[0, :]) | set(labels[-1, :]) | set(labels[:, 0]) | set(labels[:, -1])
    inner = [n for n in range(1, count + 1) if n not in outer]
    if not inner:
        return mask, 0
    sizes = np.bincount(labels.ravel())
    notable = sum(1 for n in inner if sizes[n] >= max(8, 0.0005 * a.size))
    a = a.copy()
    a[np.isin(labels, inner)] = 255
    return Image.fromarray(a, "L"), notable


def session_for(model: str, sessions: dict):
    try:
        import onnxruntime as ort
    except ImportError:
        raise Fail("onnxruntime is not installed", hint="pip install onnxruntime  (or place a PNG with transparency and skip the cutout)") from None
    if model not in sessions:
        sessions[model] = ort.InferenceSession(get_model(model), providers=["CPUExecutionProvider"])
    return sessions[model]


def segment(im, model: str, args, sessions: dict):
    """Cut an opaque image with one model. Returns (rgba trimmed to the product, note)."""
    import numpy as np
    started = time.time()
    base = fit_within(im, args.max)
    mask = predict_mask(session_for(model, sessions), base, MODELS[model])
    mask = shape_mask(mask, tuple(float(v) for v in args.levels.split(",")), args.erode, args.feather)
    mask, removed = drop_debris(mask, args.min_part)
    notes = []
    if removed > 0:
        notes.append(f"{removed} stray part(s) removed")
    if args.fill_holes:
        mask, filled = fill_holes(mask)
        if filled > 0:
            notes.append(f"{filled} hole(s) filled")
    if removed < 0 or (args.fill_holes and filled < 0):
        notes.append("scipy filters skipped (pip install scipy)")
    rgba = base.convert("RGBA")
    rgba.putalpha(mask)
    rgba, _ = trim(rgba, args.pad)
    return rgba, f"{model}, {time.time() - started:.1f}s" + (", " + ", ".join(notes) if notes else "")


def load_photo(path: str, args):
    from PIL import Image
    im = Image.open(path)
    im.load()
    if args.crop:
        try:
            box = tuple(int(v) for v in args.crop.split(","))
            assert len(box) == 4 and 0 <= box[0] < box[2] <= im.width and 0 <= box[1] < box[3] <= im.height
        except (ValueError, AssertionError):
            raise Fail(f"bad --crop '{args.crop}'", hint="x0,y0,x1,y1 in pixels of the original image") from None
        im = im.crop(box)
    return im


def tile(cut, color, height: int):
    """The cutout scaled to `height`, composited on a solid colour tile."""
    from PIL import Image
    cut = cut.copy()
    cut.thumbnail((round(cut.width * height / cut.height), height), Image.LANCZOS)
    tile = Image.new("RGB", cut.size, color)
    tile.paste(cut, (0, 0), cut)
    return tile


def check_sheet(rgba, path: str) -> str:
    """One cutout on dark, magenta and white at card size: magenta shows every light fringe and every hole."""
    from PIL import Image, ImageDraw
    tiles = [tile(rgba, color, 560) for color, _ in TILES]
    step = tiles[0].width + 16
    sheet = Image.new("RGB", (len(tiles) * step + 16, tiles[0].height + 56), (255, 255, 255))
    draw = ImageDraw.Draw(sheet)
    for i, (cut, (_, name)) in enumerate(zip(tiles, TILES)):
        sheet.paste(cut, (16 + i * step, 16))
        draw.text((22 + i * step, cut.height + 26), name, fill=(0, 0, 0), font=load_font(18))
    sheet.save(path, "JPEG", quality=88)
    return path


def model_sheet(im, args, sessions: dict, path: str) -> list[tuple[str, str, float]]:
    """Every model on the same photo: rows = backgrounds, columns = models. Only the sheet is saved;
    the chosen model is run again with --model <name> to get the PNG."""
    import numpy as np
    from PIL import Image, ImageDraw
    results, cutouts = [], []
    for model in ORDER:
        rgba, note = segment(im, model, args, sessions)
        cutouts.append(rgba)
        results.append((model, note, float((np.asarray(rgba.getchannel("A")) > 128).mean())))
    height, gap, head = 420, 12, 60
    scaled = [tile(c, TILES[0][0], height) for c in cutouts]
    widths = [t.width for t in scaled]
    sheet = Image.new("RGB", (sum(widths) + gap * (len(widths) + 1), head + len(TILES) * (height + gap)), (255, 255, 255))
    draw = ImageDraw.Draw(sheet)
    x = gap
    for (model, _, cover), width in zip(results, widths):
        draw.text((x + 4, 14), f"{model}  ({cover:.0%} of frame)", fill=(0, 0, 0), font=load_font(20))
        x += width + gap
    for row, (color, _) in enumerate(TILES):
        x = gap
        for rgba in cutouts:
            t = tile(rgba, color, height)
            sheet.paste(t, (x, head + row * (height + gap)))
            x += t.width + gap
    sheet.save(path, "JPEG", quality=88)
    return results


def cutout(path: str, out: str, args, sessions: dict) -> dict:
    import numpy as np
    im = load_photo(path, args)
    stats = alpha_stats(im)
    if stats["has_alpha"] and stats["transparent"] > 0.005:
        rgba, note = im.convert("RGBA"), "already transparent, margins trimmed"
        rgba, _ = trim(rgba, args.pad)
    else:
        rgba, note = segment(im, args.model, args, sessions)
    rgba.save(out, "PNG", optimize=True)
    cover = float((np.asarray(rgba.getchannel("A")) > 128).mean())
    check = check_sheet(rgba, os.path.splitext(out)[0] + ".check.jpg") if args.check else None
    return {"out": out, "size": rgba.size, "cover": cover, "note": note, "check": check}


def main() -> None:
    reconfigure_stdio()
    ap = argparse.ArgumentParser(description="Cut the product out of its background.")
    ap.add_argument("images", nargs="+")
    ap.add_argument("-o", "--out", help="output PNG (single input only)")
    ap.add_argument("--outdir", help="output folder for multiple inputs (default: next to each input)")
    ap.add_argument("--crop", help="use only this part of the photo first: x0,y0,x1,y1")
    ap.add_argument("--check", action="store_true", help="also write <out>.check.jpg: the cutout on dark, magenta and white")
    ap.add_argument("--model", default="isnet", choices=[*MODELS, "all"], help="all = comparison sheet instead of a PNG")
    ap.add_argument("--fill-holes", action="store_true", help="fill parts inside the silhouette that the model punched out")
    ap.add_argument("--max", type=int, default=2000, help="work at most this many px on the long edge (default 2000)")
    ap.add_argument("--levels", default="0.15,0.85", help="mask contrast: values below the first become 0, above the second 1")
    ap.add_argument("--erode", type=int, default=1, help="shrink the mask by N px to drop the light fringe (default 1)")
    ap.add_argument("--feather", type=float, default=1.0, help="soften the edge by N px (default 1)")
    ap.add_argument("--min-part", type=float, default=0.02, help="drop separate parts smaller than this share of the largest one (default 0.02, 0 = off)")
    ap.add_argument("--pad", type=float, default=0.01, help="keep this fraction of the content size as margin (default 0.01)")
    args = ap.parse_args()
    if args.out and len(args.images) > 1:
        die("--out takes one input; use --outdir for several")
    sessions: dict = {}
    try:
        for path in args.images:
            if not os.path.isfile(path):
                die(f"not found: {path}")
            if args.out:
                out = args.out
            else:
                folder = args.outdir or os.path.dirname(os.path.abspath(path))
                out = os.path.join(folder, os.path.splitext(os.path.basename(path))[0] + ".png")
            if args.model == "all":
                if len(args.images) > 1:
                    die("--model all takes one photo at a time")
                sheet = os.path.splitext(out)[0] + ".models.jpg"
                for model, note, cover in model_sheet(load_photo(path, args), args, sessions, sheet):
                    print(f"  {model:8} {cover:.0%} of frame, {note}")
                print(f"compare them by eye: {sheet}")
                print("next: python cutout.py <photo> --model <best> -o <out>.png --check")
                return
            r = cutout(path, out, args, sessions)
            print(f"{path} -> {r['out']}  {r['size'][0]}×{r['size'][1]}, the product's silhouette fills {r['cover']:.0%} of the frame, {r['note']}")
            if r["check"]:
                print(f"check it by eye: {r['check']}")
    except Fail as e:
        die(str(e), hint=e.hint)


if __name__ == "__main__":
    main()
