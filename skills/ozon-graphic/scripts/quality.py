#!/usr/bin/env python3
"""Inspect camera photos, cutouts or renders locally, without inferring product facts.

    python quality.py original.jpg cutout.png [--json]

Compare sharpness only for similar material, framing and measured pixel sizes.
White/black materials, backgrounds and highlights can all be near the channel limits.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import Fail, reconfigure_stdio  # noqa: E402
from imutil import ALPHA_FLOOR, alpha_stats, fit_within, open_photo  # noqa: E402

NOTE = ("Measurements only. A white field or a dark item can dominate the extremes. "
        "Compare edge detail at similar scales and inspect material, labels and highlights by eye.")


def edge_variance(luma: np.ndarray, mask: np.ndarray) -> float | None:
    """Exclude the cutout boundary so a crisp alpha edge cannot mask a blurred subject."""
    inside = (mask[1:-1, 1:-1] & mask[1:-1, 2:] & mask[1:-1, :-2]
              & mask[2:, 1:-1] & mask[:-2, 1:-1])
    if not inside.any():
        return None
    lap = (4 * luma[1:-1, 1:-1] - luma[1:-1, 2:] - luma[1:-1, :-2]
           - luma[2:, 1:-1] - luma[:-2, 1:-1])
    return round(float(np.var(lap[inside], dtype=np.float64)), 3)


def inspect_photo(path: str) -> dict:
    im = open_photo(path)
    stats = alpha_stats(im)
    silhouette = None
    sample = im
    if stats["transparent"] > 0:
        left, top, right, bottom = stats["bbox"]
        silhouette = {
            "bbox": [left, top, right, bottom],
            "size": [right - left, bottom - top],
            "width_fraction": round((right - left) / im.width, 5),
            "height_fraction": round((bottom - top) / im.height, 5),
            "visible_fraction": round(1 - stats["transparent"], 6),
        }
        sample = im.crop(stats["bbox"])
    # Downscale only for signal estimates. The bounds above always use source pixels.
    rgba = fit_within(sample.convert("RGBA"), 1600)
    frame = np.asarray(rgba)
    mask = frame[:, :, 3] > ALPHA_FLOOR
    if not mask.any():
        raise Fail("no usable sample after downscaling a sparse mask", hint="inspect a tighter crop")
    rgb = frame[:, :, :3]
    luma = rgb @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    p05, p95 = np.percentile(luma[mask], (5, 95))
    visible = rgb[mask]
    return {
        "image": path, "size": list(im.size), "alpha_silhouette": silhouette,
        "scope": "visible alpha pixels" if silhouette else "whole frame including background",
        "sample_size": list(rgba.size),
        "luma_p05": round(float(p05), 2),
        "luma_p95": round(float(p95), 2),
        "contrast_p95_p05": round(float(p95 - p05), 2),
        "near_white_fraction": round(float((visible.min(axis=1) >= 250).mean()), 6),
        "near_black_fraction": round(float((visible.max(axis=1) <= 5).mean()), 6),
        "laplacian_variance": edge_variance(luma, mask),
        "note": NOTE,
    }


def show(result: dict) -> None:
    print(f"== {result['image']}")
    w, h = result["size"]
    print(f"source    : {w}×{h} after EXIF rotation")
    s = result["alpha_silhouette"]
    if s:
        print(f"alpha     : {s['size'][0]}×{s['size'][1]} at ({s['bbox'][0]}, {s['bbox'][1]}) "
              f"({s['width_fraction']:.1%} width, {s['height_fraction']:.1%} height, "
              f"{s['visible_fraction']:.1%} visible pixels)")
    else:
        print("alpha     : silhouette unknown")
    print(f"sample    : {result['sample_size'][0]}×{result['sample_size'][1]}, {result['scope']}")
    print(f"contrast  : P95 − P05 = {result['contrast_p95_p05']:.1f} on 0..255")
    print(f"extremes  : {result['near_white_fraction']:.2%} near white (RGB ≥ 250), "
          f"{result['near_black_fraction']:.2%} near black (RGB ≤ 5)")
    variance = result["laplacian_variance"]
    print(f"sharpness : Laplacian variance {variance}" if variance is not None else "sharpness : too few interior pixels")


def main() -> None:
    reconfigure_stdio()
    parser = argparse.ArgumentParser(description="Inspect image quality and silhouette bounds. No pass/fail thresholds.")
    parser.add_argument("images", nargs="+")
    parser.add_argument("--json", action="store_true", help="print one JSON array, in input order")
    args = parser.parse_args()
    results = []
    failed = False
    for path in args.images:
        try:
            result = inspect_photo(path)
        except Fail as exc:
            failed = True
            result = {"image": path, "error": str(exc), "hint": exc.hint}
        results.append(result)
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for result in results:
            if "error" in result:
                print(f"ERROR: {result['image']}: {result['error']}", file=sys.stderr)
            else:
                show(result)
        print(NOTE)
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
