#!/usr/bin/env python3
"""Make a clean 9:16 background from a province's own avatar picture.
   python3 scripts/scene.py 10-kep [cropLeft 0-221] [left|right]  -> assets/scene/10-kep.webp
The person is taken out and the gap is filled with the scenery on both sides, or only from the left or the right side
(use this when a thing or a person beside the avatar is copied). LOOK at the result: a scene
with straight objects behind the person (houses, looms) can show a mirrored part. Needs Pillow and numpy.
SPDX-License-Identifier: Apache-2.0"""
import sys, glob, os
import numpy as np
from PIL import Image, ImageFilter
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); pid = sys.argv[1]; left = int(sys.argv[2]) if len(sys.argv) > 2 else 110; side = sys.argv[3] if len(sys.argv) > 3 else ''
src = glob.glob(f"{S}/../../camboverse-provinces/{pid}/avatar/*approved*.jpg")
im = Image.open(src[0]).convert("RGB"); cut = Image.open(f"{S}/assets/cut/{pid}.webp").convert("RGBA").resize(im.size)
mask = cut.split()[3].point(lambda a: 255 if a > 8 else 0).filter(ImageFilter.MaxFilter(41))
a = np.asarray(im).astype(float); m = np.asarray(mask) > 0; h, w = m.shape; o = a.copy()
xs = np.arange(w)
for y in range(h):
    r = np.where(m[y])[0]
    if not len(r): continue
    L, R = r[0], r[-1]; g = xs[L:R + 1]
    tri = lambda d, n: np.abs((d % (2 * n)) - 0) if n < 1 else np.where(d % (2 * n) < n, d % (2 * n), 2 * n - 1 - d % (2 * n))
    fl = a[y, np.clip(L - 1 - tri(g - L, max(L, 1)), 0, w - 1)]; fr = a[y, np.clip(R + 1 + tri(R - g, max(w - R - 1, 1)), 0, w - 1)]
    t = np.clip(((g - L) / max(R - L, 1) - .3) / .4, 0, 1)[:, None]; t = t * t * (3 - 2 * t); t = t * 0 if side == 'left' else t * 0 + 1 if side == 'right' else t; o[y, L:R + 1] = fl * (1 - t) + fr * t
full = Image.fromarray(o.astype("uint8"))
full = Image.composite(full, im, Image.fromarray((m * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(3)).point(lambda v: 255 if v > 127 else v * 2))
cw = round(h * 9 / 16); full.crop((left, 0, left + cw, h)).resize((1200, 2134), Image.LANCZOS).save(f"{S}/assets/scene/{pid}.webp", quality=86)
