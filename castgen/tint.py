#!/usr/bin/env python3
"""Tint only the skin of a generated piece: the pale, unsaturated blob(s). Ink, hair, clothes and
saturated colours are left alone, and soft shading is kept by multiplying.
Usage: tint.py IN OUT --skin '#8d5524' [--blobs 1]"""
import argparse
import numpy as np
from PIL import Image
from scipy import ndimage


def skin_mask(rgb, alpha, blobs=1):
    f = rgb.astype(np.float32)
    mx, mn = f.max(axis=2), f.min(axis=2)
    pale = (mx > 170) & ((mx - mn) / np.maximum(mx, 1) < 0.22) & (alpha > 8)
    labels, n = ndimage.label(pale)
    if not n:
        return pale
    sizes = ndimage.sum(pale, labels, range(1, n + 1))
    keep = [i + 1 for i in np.argsort(sizes)[::-1][:blobs]]
    core = np.isin(labels, keep)
    # ears: small warm-white blobs beside the head, never above its upper part (hats) and never grey (white hair)
    ys, xs = np.where(core)
    height = ys.max() - ys.min()
    warm = (f[..., 0] - f[..., 2] >= 5) & (f[..., 0] - f[..., 2] <= 45) & (mx > 195)
    left, right = xs.min(), xs.max()
    edge_band = 0.2 * (right - left)
    core_size = int(core.sum())
    for i, box in enumerate(ndimage.find_objects(labels)):
        if box is None:
            continue
        blob = labels[box] == i + 1
        size = int(blob.sum())
        if i + 1 in keep or size < 40 or size > 0.06 * core_size:
            continue
        cy, cx = (box[0].start + box[0].stop) / 2, (box[1].start + box[1].stop) / 2
        near_side = (left - 0.35 * height < cx < left + edge_band or
                     right - edge_band < cx < right + 0.35 * height)
        if ys.min() + 0.3 * height < cy < ys.max() and near_side and warm[box][blob].mean() > 0.6:
            core[box] |= blob
    # take in the anti-aliased rim next to the ink, without crossing it
    rim = ndimage.binary_dilation(core, iterations=2) & (mx > 90) & ((mx - mn) / np.maximum(mx, 1) < 0.3) & (alpha > 8)
    return core | rim


def tint(im, hex_colour, blobs=1):
    a = np.array(im.convert("RGBA"))
    rgb, alpha = a[..., :3], a[..., 3]
    m = skin_mask(rgb, alpha, blobs)
    if not m.any():
        return Image.fromarray(a)
    target = np.array([int(hex_colour.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)], np.float32)
    f = rgb.astype(np.float32)
    lum = f @ np.array([0.299, 0.587, 0.114], np.float32)
    shade = (lum / np.percentile(lum[m], 85))[..., None]
    a[..., :3][m] = np.clip(target * shade, 0, 255).astype(np.uint8)[m]
    return Image.fromarray(a)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--skin", required=True)
    ap.add_argument("--blobs", type=int, default=1)
    a = ap.parse_args()
    tint(Image.open(a.src), a.skin, a.blobs).save(a.dst, lossless=True) if a.dst.endswith(".webp") else \
        tint(Image.open(a.src), a.skin, a.blobs).save(a.dst)
