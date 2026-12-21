"""Crop the top AI badge, add a disposable-film look, save web JPEG.
usage: python filmlook.py in.png out.jpg [crop_top_frac] [max_side]
"""
import sys
import numpy as np
from PIL import Image, ImageFilter

src, dst = sys.argv[1], sys.argv[2]
crop = float(sys.argv[3]) if len(sys.argv) > 3 else 0.06
max_side = int(sys.argv[4]) if len(sys.argv) > 4 else 1500

im = Image.open(src).convert("RGB")
w, h = im.size
im = im.crop((0, int(h * crop), w, h))
im.thumbnail((max_side, max_side), Image.LANCZOS)
a = np.asarray(im).astype(np.float32) / 255.0
H, W = a.shape[:2]

# faded film curve: lift blacks, soften highlights, a touch more contrast in mids
a = 0.06 + a * 0.9
a = np.clip(a + 0.08 * np.sin((a - 0.5) * np.pi) * 0.5, 0, 1)
# warm, slightly green-shadow tint like cheap stock
r, g, b = a[..., 0], a[..., 1], a[..., 2]
lum = 0.3 * r + 0.59 * g + 0.11 * b
shadow = np.clip(1 - lum * 1.8, 0, 1)
r = r * 1.05 + 0.01
g = g * 1.0 + 0.015 * shadow
b = b * 0.9 + 0.02 * shadow
a = np.stack([r, g, b], -1)
# slight desaturation
lum = (0.3 * a[..., 0] + 0.59 * a[..., 1] + 0.11 * a[..., 2])[..., None]
a = lum + (a - lum) * 0.88
# vignette
yy, xx = np.mgrid[0:H, 0:W]
d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
a = a * (1 - 0.28 * np.clip(d - 0.55, 0, 1) ** 1.4)[..., None]
# film grain (luma + a little chroma), slightly soft
rng = np.random.default_rng(7)
grain = rng.normal(0, 0.045, (H, W, 1)) + rng.normal(0, 0.012, (H, W, 3))
gimg = Image.fromarray(np.clip((grain + 0.5) * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
grain = np.asarray(gimg).astype(np.float32) / 255 - 0.5
a = np.clip(a + grain * (0.7 + 0.6 * (1 - lum)), 0, 1)
out = Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.35))
out.save(dst, quality=86, optimize=True, progressive=True)
print(dst, out.size)
