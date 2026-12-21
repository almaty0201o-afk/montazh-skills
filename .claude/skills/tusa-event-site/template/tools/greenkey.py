"""Chroma-key a pure-green background to transparency, despill, crop, resize.
usage: python greenkey.py input.png output.png [max_side]
"""
import sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

src, dst = sys.argv[1], sys.argv[2]
max_side = int(sys.argv[3]) if len(sys.argv) > 3 else 1400

img = Image.open(src).convert("RGB")
a = np.asarray(img).astype(np.float32)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
# greenness relative to brightness, so dark green shadows count as background too
gx = g - np.maximum(r, b)
ratio = gx / np.maximum(g, 1)
alpha = 1 - np.clip((ratio - 0.22) / 0.22, 0, 1)
alpha = np.where(gx < 12, 1.0, alpha)
# keep only the largest solid region (drop specks)
solid = alpha > 0.5
lab, n = ndimage.label(solid)
if n > 1:
    sizes = ndimage.sum(solid, lab, range(1, n + 1))
    big = [i + 1 for i, s in enumerate(sizes) if s > 0.01 * sizes.max()]
    keep = np.isin(lab, big)
    keep = ndimage.binary_dilation(keep, iterations=3)
    alpha = alpha * keep
alpha = ndimage.gaussian_filter(alpha, 0.6)
# despill: pull green down to max(r,b) on edges
spill = np.clip(g - np.maximum(r, b), 0, None)
a[..., 1] = g - spill * np.clip(1.2 - alpha, 0, 1) - np.clip(spill - 25, 0, None) * alpha * 0.6
out = np.dstack([np.clip(a, 0, 255), alpha * 255]).astype(np.uint8)
im = Image.fromarray(out, "RGBA")
bbox = Image.fromarray((alpha > 0.08).astype(np.uint8) * 255).getbbox()
if bbox:
    p = 6
    W, H = im.size
    im = im.crop((max(bbox[0] - p, 0), max(bbox[1] - p, 0), min(bbox[2] + p, W), min(bbox[3] + p, H)))
im.thumbnail((max_side, max_side), Image.LANCZOS)
im.save(dst, optimize=True)
print(dst, im.size)
