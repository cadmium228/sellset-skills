"""Image helpers shared by imginfo.py and cutout.py (Pillow + numpy)."""
from __future__ import annotations

import numpy as np
from PIL import Image


def alpha_stats(im: Image.Image) -> dict:
    """How much of the image is really transparent, and where the opaque content sits."""
    has = im.mode in ("RGBA", "LA", "PA") or (im.mode == "P" and "transparency" in im.info)
    if not has:
        return {"has_alpha": False, "transparent": 0.0, "semi": 0.0, "bbox": None}
    a = np.asarray(im.convert("RGBA").getchannel("A"))
    solid = a > 8
    ys, xs = np.nonzero(solid)
    bbox = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1) if xs.size else None
    return {"has_alpha": True, "transparent": float((~solid).mean()),
            "semi": float(((a > 8) & (a < 248)).mean()), "bbox": bbox}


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
    busy = float(np.percentile(lap[edge], 90))
    coverage = float((np.abs(rgb - bg).sum(axis=2) < 24).mean())
    return tuple(int(v) for v in bg), busy, coverage


def dominant_colors(im: Image.Image, n: int = 6) -> list[tuple[str, float]]:
    """[(hex, share)] of the n most common colours — a ready palette for the card."""
    thumb = im.convert("RGB")
    thumb.thumbnail((160, 160))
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
    bbox = rgba.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox() or (0, 0, rgba.width, rgba.height)
    pad = round(max(bbox[2] - bbox[0], bbox[3] - bbox[1]) * pad_frac)
    box = (max(0, bbox[0] - pad), max(0, bbox[1] - pad), min(rgba.width, bbox[2] + pad), min(rgba.height, bbox[3] + pad))
    return rgba.crop(box), bbox
