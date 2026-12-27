"""Image helpers for inspection, colour selection and cutouts (Pillow + numpy)."""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageOps

from common import Fail

ALPHA_FLOOR = 8  # Ignore almost invisible flecks for bounds, trimming and sampling.


def open_photo(path: str) -> Image.Image:
    """Match the orientation seen in the phone gallery before measuring or cropping."""
    try:
        with Image.open(path) as source:
            im = ImageOps.exif_transpose(source)
            im.format = source.format
            return im
    except (OSError, ValueError, Image.DecompressionBombError) as exc:
        raise Fail(f"{path}: {exc}") from None


def alpha_channel(im: Image.Image) -> Image.Image | None:
    if "A" in im.getbands():
        return im.getchannel("A")
    if "a" in im.getbands() or "transparency" in im.info:
        return im.convert("RGBA").getchannel("A")
    return None


def visible_bounds(alpha: Image.Image) -> tuple[int, int, int, int]:
    box = alpha.point(lambda v: 255 if v > ALPHA_FLOOR else 0).getbbox()
    if not box:
        raise Fail("empty alpha mask: no visible subject", hint="check the source, crop or segmentation model")
    return box


def alpha_stats(im: Image.Image) -> dict:
    """How much of the image is really transparent, and where the opaque content sits."""
    alpha = alpha_channel(im)
    if alpha is None:
        return {"has_alpha": False, "transparent": 0.0, "semi": 0.0, "bbox": None}
    hist = alpha.histogram()
    pixels = im.width * im.height
    return {"has_alpha": True, "transparent": sum(hist[:ALPHA_FLOOR + 1]) / pixels,
            "semi": sum(hist[ALPHA_FLOOR + 1:248]) / pixels, "bbox": visible_bounds(alpha)}


def border_background(im: Image.Image) -> tuple[tuple[int, int, int], float, float]:
    """(background colour, how busy the border is, share of the frame that is background).

    Busyness is the 90th percentile of the Laplacian on the border ring: a studio backdrop with a
    smooth gradient reads as plain, tiles or clutter do not."""
    scale = min(1.0, 400 / im.width)
    rgb = np.asarray(im.convert("RGB").resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.LANCZOS)).astype(np.float64)
    h, w = rgb.shape[:2]
    k = max(3, min(h, w) // 50)
    ring = np.concatenate([rgb[:k].reshape(-1, 3), rgb[-k:].reshape(-1, 3), rgb[:, :k].reshape(-1, 3), rgb[:, -k:].reshape(-1, 3)])
    bg = np.median(ring, axis=0)
    g = rgb.mean(axis=2)
    lap = np.abs(4 * g[1:-1, 1:-1] - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:])
    edge = np.zeros(lap.shape, dtype=bool)
    edge[: k - 1] = edge[-(k - 1):] = True
    edge[:, : k - 1] = edge[:, -(k - 1):] = True
    busy = float(np.percentile(lap[edge], 90)) if edge.any() else 0.0
    coverage = float((np.abs(rgb - bg).sum(axis=2) < 24).mean())
    return tuple(int(v) for v in bg), busy, coverage


def dominant_colors(im: Image.Image, n: int = 6) -> list[tuple[str, float]]:
    """Median-cut palette of visible pixels, sampling by opacity rather than hidden RGB."""
    alpha = alpha_channel(im)
    if alpha is None:
        thumb = im.convert("RGB")
        thumb.thumbnail((160, 160))
    else:
        # Pick a bounded, deterministic sample of real pixels. Resizing the whole image
        # before sampling would mix the edge with the colour behind a transparent mask.
        box = visible_bounds(alpha)
        weights = np.asarray(alpha.crop(box)).copy()
        weights[weights <= ALPHA_FLOOR] = 0
        cumulative = np.cumsum(weights.sum(axis=1))
        total = int(cumulative[-1])
        count = min(160 * 160, int(np.count_nonzero(weights)))
        levels = (np.arange(count) + 0.5) * total / count
        rows = np.searchsorted(cumulative, levels, side="right")
        xs = np.empty(count, dtype=int)
        for row, first, length in zip(*np.unique(rows, return_index=True, return_counts=True)):
            part = slice(first, first + length)
            start = int(cumulative[row - 1]) if row else 0
            xs[part] = np.searchsorted(np.cumsum(weights[row]), levels[part] - start, side="right")
        # Only decode the sampled RGB values. No full-frame RGB float array is needed.
        pixels = im if im.mode in ("RGBA", "RGB") else im.convert("RGB")
        rgb = [pixels.getpixel((int(x) + box[0], int(y) + box[1]))[:3] for x, y in zip(xs, rows)]
        thumb = Image.new("RGB", (count, 1))
        thumb.putdata(rgb)
    q = thumb.quantize(colors=n, method=Image.Quantize.MEDIANCUT)
    pal = q.getpalette()[: n * 3]
    total = thumb.width * thumb.height
    out = []
    for count, index in sorted(q.getcolors(), reverse=True):
        r, g, b = pal[index * 3: index * 3 + 3]
        out.append((f"#{r:02x}{g:02x}{b:02x}", count / total))
    return out


def saturation(hex_color: str) -> float:
    r, g, b = (int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return max(r, g, b) - min(r, g, b)


def load_font(size: int):
    """A UI font for contact sheets: Arial on Windows, DejaVu elsewhere, Pillow's default as the last resort."""
    from PIL import ImageFont
    for name in ("arial.ttf", "DejaVuSans.ttf", "segoeui.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def fit_within(im: Image.Image, max_side: int) -> Image.Image:
    """Downscale so the long edge is at most max_side (never upscales)."""
    if max(im.size) <= max_side:
        return im
    im = im.copy()
    im.thumbnail((max_side, max_side), Image.LANCZOS)
    return im


def trim(rgba: Image.Image, pad_frac: float = 0.0) -> tuple[Image.Image, tuple[int, int, int, int]]:
    """Crop to the box of non-transparent pixels plus a small padding."""
    bbox = visible_bounds(rgba.getchannel("A"))
    pad = round(max(bbox[2] - bbox[0], bbox[3] - bbox[1]) * pad_frac)
    box = (max(0, bbox[0] - pad), max(0, bbox[1] - pad), min(rgba.width, bbox[2] + pad), min(rgba.height, bbox[3] + pad))
    return rgba.crop(box), bbox
