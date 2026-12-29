#!/usr/bin/env python3
"""Remove the background of a product photo (salient-object segmentation with onnxruntime).

    python cutout.py product.jpg                        -> product.png (RGBA), transparent margins trimmed
    python cutout.py product.jpg --check                -> also product.check.jpg: the cutout on dark, magenta and white
    python cutout.py product.png --kit --check          -> product.cutout.png, keeps separate small components
    python cutout.py photo.jpg --model all              -> photo.models.jpg: all four models side by side, pick one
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
import math
import os
import sys
import tempfile
import time
from pathlib import Path

sys.dont_write_bytecode = True  # keep the skill folder free of __pycache__
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import Fail, cache_dir, die, http_download_stream, reconfigure_stdio  # noqa: E402
from imutil import alpha_stats, fit_within, load_font, open_photo, trim  # noqa: E402
from publish import publish  # noqa: E402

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
    im = open_photo(path)
    if args.crop:
        try:
            box = tuple(int(v) for v in args.crop.split(","))
            if not (len(box) == 4 and 0 <= box[0] < box[2] <= im.width and 0 <= box[1] < box[3] <= im.height):
                raise ValueError
        except ValueError:
            raise Fail(f"bad --crop '{args.crop}'", hint=f"x0,y0,x1,y1 in the EXIF-oriented {im.width}×{im.height} image") from None
        im = im.crop(box)
    if args.model == "all":
        alpha_stats(im)  # reject an empty crop before loading any model
    return im


def plan_outputs(args) -> list[tuple[str, str]]:
    """Reserve names for the whole batch before writing, including auxiliary sheets."""
    inputs = [Path(path) for path in args.images]
    for source in inputs:
        if not source.is_file():
            raise Fail(f"not found: {source}")
    reserved = {path.resolve() for path in inputs}
    plan = []
    for source in inputs:
        stem = (Path(args.outdir) if args.outdir else source.parent) / source.stem
        index = 0
        while True:
            suffix = "" if index == 0 else ".cutout" if index == 1 else f".cutout-{index}"
            out = Path(args.out) if args.out else Path(f"{stem}{suffix}.png")
            if args.model == "all":
                targets = [out.with_suffix(".models.jpg")]
            else:
                targets = [out]
                if args.check:
                    targets.append(out.with_suffix(".check.jpg"))
            if args.out:
                for target in targets:
                    if target.resolve() in reserved or (target.exists() and any(target.samefile(p) for p in inputs)):
                        raise Fail(f"refusing to overwrite an input: {target}", hint="choose a different -o path")
                    if target.is_symlink() or (target.exists() and not target.is_file()):
                        raise Fail(f"not a regular output file: {target}")
                break
            if not any(os.path.lexists(t) or t.resolve() in reserved for t in targets):
                break
            index += 1
        reserved.update(t.resolve() for t in targets)
        plan.append((str(source), str(out)))
    return plan


def save_image(image, path: str, fmt: str, **options) -> None:
    """Leave any explicitly selected previous export intact on encode failure."""
    dest = Path(path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as file:
        temp = Path(file.name)
    try:
        image.save(temp, fmt, **options)
        os.replace(temp, dest)
    finally:
        temp.unlink(missing_ok=True)


def sheet_sample(cut, height: int):
    """Scale once per cutout and reuse it on all three backgrounds."""
    from PIL import Image
    if cut.width <= 1800 and cut.height <= height:
        return cut
    cut = cut.copy()
    cut.thumbnail((1800, height), Image.LANCZOS)
    return cut


def tile(cut, color, height: int):
    """Composite an unmodified cutout on a solid colour tile."""
    from PIL import Image
    cut = sheet_sample(cut, height)
    tile = Image.new("RGB", cut.size, color)
    tile.paste(cut, (0, 0), cut)
    return tile


def label_width(font, text: str) -> int:
    """Pillow before 9.2 exposes getsize instead of getlength."""
    if hasattr(font, "getlength"):
        return math.ceil(font.getlength(text))
    return font.getsize(text)[0]


def check_sheet(rgba, path: str) -> str:
    """One cutout on dark, magenta and white at card size: magenta shows every light fringe and every hole."""
    from PIL import Image, ImageDraw
    sample = sheet_sample(rgba, 560)
    font = load_font(18)
    label = max(label_width(font, name) for _, name in TILES)
    step = max(sample.width, label) + 16
    sheet = Image.new("RGB", (len(TILES) * step + 16, sample.height + 56), (255, 255, 255))
    draw = ImageDraw.Draw(sheet)
    for i, (color, name) in enumerate(TILES):
        x = 16 + i * step
        sheet.paste(tile(sample, color, 560), (x + (step - 16 - sample.width) // 2, 16))
        draw.text((x, sample.height + 26), name, fill=(0, 0, 0), font=font)
    save_image(sheet, path, "JPEG", quality=88)
    return path


def model_sheet(im, args, sessions: dict, path: str) -> list[tuple[str, str, float]]:
    """Every model on the same photo: rows = backgrounds, columns = models. Only the sheet is saved;
    the chosen model is run again with --model <name> to get the PNG."""
    import numpy as np
    from PIL import Image, ImageDraw
    results, cutouts = [], []
    height, gap, head = 420, 12, 60
    for model in ORDER:
        rgba, note = segment(im, model, args, sessions)
        cutouts.append(sheet_sample(rgba, height))
        results.append((model, note, float((np.asarray(rgba.getchannel("A")) > 128).mean())))
    font = load_font(20)
    labels = [f"{model}  ({cover:.0%} of frame)" for model, _, cover in results]
    widths = [max(t.width, label_width(font, label)) for t, label in zip(cutouts, labels)]
    sheet = Image.new("RGB", (sum(widths) + gap * (len(widths) + 1), head + len(TILES) * (height + gap)), (255, 255, 255))
    draw = ImageDraw.Draw(sheet)
    x = gap
    for label, width in zip(labels, widths):
        draw.text((x, 14), label, fill=(0, 0, 0), font=font)
        x += width + gap
    for row, (color, _) in enumerate(TILES):
        x = gap
        for sample, width in zip(cutouts, widths):
            t = tile(sample, color, height)
            sheet.paste(t, (x + (width - t.width) // 2, head + row * (height + gap)))
            x += width + gap
    save_image(sheet, path, "JPEG", quality=88)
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
    cover = float((np.asarray(rgba.getchannel("A")) > 128).mean())
    check = None
    if args.check:
        # A failed diagnostic must never leave a new PNG beside a stale review sheet.
        dest = Path(out)
        check = str(dest.with_suffix(".check.jpg"))
        dest.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=dest.parent, prefix=".cutout-") as stage:
            png = Path(stage) / dest.name
            jpg = Path(stage) / Path(check).name
            rgba.save(png, "PNG", optimize=True)
            check_sheet(rgba, str(jpg))
            publish([png, jpg], dest.parent)
    else:
        save_image(rgba, out, "PNG", optimize=True)
    return {"out": out, "size": rgba.size, "cover": cover, "note": note, "check": check}


def main() -> None:
    reconfigure_stdio()
    ap = argparse.ArgumentParser(description="Cut the product out of its background.")
    ap.add_argument("images", nargs="+")
    dest = ap.add_mutually_exclusive_group()
    dest.add_argument("-o", "--out", help="explicit output PNG, replaces an existing export (single input only)")
    dest.add_argument("--outdir", help="output folder for multiple inputs (default: next to each input)")
    ap.add_argument("--crop", help="use only x0,y0,x1,y1 in the photo after EXIF rotation")
    ap.add_argument("--kit", action="store_true", help="keep separate accessories and thin parts (defaults to --min-part 0 --erode 0)")
    ap.add_argument("--check", action="store_true", help="also write <out>.check.jpg: the cutout on dark, magenta and white")
    ap.add_argument("--model", default="isnet", choices=[*MODELS, "all"], help="all = comparison sheet instead of a PNG")
    ap.add_argument("--fill-holes", action="store_true", help="fill parts inside the silhouette that the model punched out")
    ap.add_argument("--max", type=int, default=2000, help="work at most this many px on the long edge (default 2000)")
    ap.add_argument("--levels", default="0.15,0.85", help="mask contrast: values below the first become 0, above the second 1")
    ap.add_argument("--erode", type=int, help="shrink the mask by N px to drop the light fringe (default 1)")
    ap.add_argument("--feather", type=float, default=1.0, help="soften the edge by N px (default 1)")
    ap.add_argument("--min-part", type=float, help="drop separate parts smaller than this share of the largest one (default 0.02, 0 = off)")
    ap.add_argument("--pad", type=float, default=0.01, help="keep this fraction of the content size as margin (default 0.01)")
    args = ap.parse_args()
    if args.out and len(args.images) > 1:
        die("--out takes one input; use --outdir for several")
    if args.model == "all" and len(args.images) > 1:
        die("--model all takes one photo at a time")
    if args.min_part is None:
        args.min_part = 0 if args.kit else 0.02
    if args.erode is None:
        args.erode = 0 if args.kit else 1
    if not 0 <= args.min_part <= 1 or args.max < 1 or args.erode < 0:
        die("--min-part must be in 0..1, --max positive and --erode non-negative")
    if not all(math.isfinite(v) and v >= 0 for v in (args.pad, args.feather)):
        die("--pad and --feather must be finite, non-negative numbers")
    try:
        lo, hi = (float(v) for v in args.levels.split(","))
        if not 0 <= lo < hi <= 1:
            raise ValueError
    except ValueError:
        die("expected --levels low,high with 0 <= low < high <= 1")
    sessions: dict = {}
    try:
        for path, out in plan_outputs(args):
            if args.model == "all":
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
    except OSError as e:
        die(str(e))


if __name__ == "__main__":
    main()
