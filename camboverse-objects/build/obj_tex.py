"""obj_tex.py <out_dir> — draws the material textures for the Khmer household objects (all by code)."""
import os, sys
import numpy as np
from PIL import Image

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(3)


def noise(h, w, scale, oct=4):
    """Smooth value noise in 0..1."""
    acc = np.zeros((h, w)); amp = 1.0; tot = 0
    for o in range(oct):
        s = max(2, int(scale * 2 ** o))
        g = rng.random((s + 1, s + 1))
        im = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        acc += amp * np.asarray(im) / 255.0; tot += amp; amp *= 0.5
    return acc / tot


def save(name, rgb):
    Image.fromarray(np.clip(rgb * 255, 0, 255).astype(np.uint8)).save(os.path.join(OUT, name))


def fibres(h, w, base, dark, n_streak, streak_len_frac=1.0):
    """Long fibres along v (rows = length)."""
    col = rng.normal(0, 1, w)
    col = np.convolve(col, np.ones(3) / 3, "same")
    s = (col[None, :] * 0.5 + 0.5)
    lng = noise(h, w, 3) * 0.6 + 0.4
    t = np.clip(0.55 + 0.25 * s + 0.2 * (lng - 0.5), 0, 1)
    return base[None, None, :] * (1 - t[..., None]) * 0 + (base * t[..., None] + dark * (1 - t[..., None]))


# bamboo slat: straw-gold, fibre streaks along length, nodes every so often
h, w = 1024, 128
base = np.array([0.72, 0.52, 0.30]); dark = np.array([0.42, 0.26, 0.12])
img = fibres(h, w, base, dark, 40)
for y in rng.integers(0, h, 3):
    d = np.exp(-((np.arange(h) - y) / 4.0) ** 2)[:, None, None]
    img = img * (1 - 0.35 * d) + dark * 0.35 * d
img *= (0.9 + 0.1 * noise(h, w, 6))[..., None]
save("bamboo.png", img)

# rattan binding: darker, wrapped strands (diagonal bands)
h, w = 256, 256
yy, xx = np.mgrid[0:h, 0:w]
band = 0.5 + 0.5 * np.sin((xx + yy * 0.6) / w * 2 * np.pi * 10)
base = np.array([0.55, 0.36, 0.18]); dark = np.array([0.25, 0.14, 0.06])
t = (band ** 0.5 * 0.8 + 0.2 * noise(h, w, 8))[..., None]
save("rattan.png", base * t + dark * (1 - t))

# clay: terracotta, mottled, faint wheel rings (v = height)
h, w = 512, 1024
n = noise(h, w, 4); n2 = noise(h, w, 24)
base = np.array([0.78, 0.50, 0.34]); dark = np.array([0.60, 0.34, 0.22]); light = np.array([0.86, 0.62, 0.46])
t = (0.6 * n + 0.4 * n2)[..., None]
img = dark * (1 - t) + light * t
rings = 0.03 * np.sin(np.arange(h) / h * 2 * np.pi * 60)[:, None, None]
img = img * (1 + rings) * (0.95 + 0.05 * rng.random((h, w, 1)))
img = 0.5 * img + 0.5 * base * (0.85 + 0.3 * n[..., None])
save("clay.png", img)

# stone: pale sandstone / limestone with speckles
h, w = 1024, 1024
n = noise(h, w, 6); sp = (rng.random((h, w)) > 0.985).astype(float)
base = np.array([0.80, 0.76, 0.68]); dark = np.array([0.62, 0.57, 0.50])
t = n[..., None]
img = base * t + dark * (1 - t)
img -= 0.15 * sp[..., None]
img *= (0.94 + 0.06 * rng.random((h, w, 1)))
save("stone.png", img)

# wood: warm brown grain along v
h, w = 1024, 256
x = np.arange(w)[None, :] + 12 * noise(h, w, 3)
grain = 0.5 + 0.5 * np.sin(x / w * 2 * np.pi * 9 + 3 * noise(h, w, 2))
base = np.array([0.62, 0.40, 0.22]); dark = np.array([0.40, 0.23, 0.11])
t = (0.7 * grain + 0.3 * noise(h, w, 10))[..., None]
save("wood.png", base * t + dark * (1 - t))

# old weathered wood (for the yarn reel)
base = np.array([0.40, 0.30, 0.22]); dark = np.array([0.20, 0.14, 0.10])
t = (0.6 * grain + 0.4 * noise(h, w, 12))[..., None]
save("wood_old.png", base * t + dark * (1 - t))

# coconut shell: dark brown, fine fibre marks
h, w = 512, 512
n = noise(h, w, 5); f = noise(h, w, 60)
base = np.array([0.42, 0.28, 0.20]); dark = np.array([0.22, 0.14, 0.10])
t = (0.55 * n + 0.45 * f)[..., None]
save("coconut.png", base * t + dark * (1 - t))

# yarn: off-white raw cotton/silk fibres along v
h, w = 512, 256
img = fibres(h, w, np.array([0.90, 0.86, 0.76]), np.array([0.70, 0.64, 0.52]), 60)
save("yarn.png", img)

# plain weave (fine rattan, for the prahok sieve basket): over-under strips
h, w = 512, 512
cells = 24
yy, xx = np.mgrid[0:h, 0:w] / h * cells
cu, cv = np.floor(xx), np.floor(yy)
fu, fv = xx - cu, yy - cv
over_h = ((cu + cv) % 2 == 0)
strip_h = np.sin(np.pi * fv) ** 0.6           # horizontal strip shading across its width
strip_v = np.sin(np.pi * fu) ** 0.6
shade = np.where(over_h, strip_h * (0.75 + 0.25 * np.sin(np.pi * fu)), strip_v * (0.75 + 0.25 * np.sin(np.pi * fv)))
base = np.array([0.70, 0.48, 0.26]); dark = np.array([0.30, 0.18, 0.08])
t = (0.25 + 0.75 * shade)[..., None] * (0.9 + 0.1 * noise(h, w, 16)[..., None])
save("weave.png", base * t + dark * (1 - t))

# 2/2 twill of fine strips (trays and bowl baskets): diagonal steps, honey colour, strip-to-strip variation
h, w = 1024, 1024
cells = 64
yy, xx = np.mgrid[0:h, 0:w] / h * cells
cu, cv = np.floor(xx), np.floor(yy)
fu, fv = xx - cu, yy - cv
over_h = (((cu + cv) // 2) % 2 == 0)
sh_h = np.sin(np.pi * fv) ** 0.5; sh_v = np.sin(np.pi * fu) ** 0.5
var_h = rng.normal(0, 0.06, cells + 1)[cv.astype(int)]; var_v = rng.normal(0, 0.06, cells + 1)[cu.astype(int)]
shade = np.where(over_h, sh_h * 0.95 + var_h, sh_v * 0.85 + var_v)
base = np.array([0.80, 0.56, 0.32]); dark = np.array([0.36, 0.22, 0.10])
t = np.clip((0.2 + 0.8 * shade) * (0.9 + 0.1 * noise(h, w, 12)), 0, 1)[..., None]
save("twill.png", base * t + dark * (1 - t))

# flat bamboo strip (wide strips of open baskets): lighter skin side with fine fibres
h, w = 512, 64
img = fibres(h, w, np.array([0.80, 0.58, 0.34]), np.array([0.55, 0.36, 0.18]), 30)
save("strip.png", img * (0.92 + 0.08 * noise(h, w, 5))[..., None])
print("textures ok", sorted(os.listdir(OUT)))

# fibre lining (inside the prahok scoop-sieve): short wavy dark-brown strands
from PIL import ImageDraw, ImageFilter
rf = np.random.default_rng(7); N = 1024
im = Image.new("RGB", (N, N), (70, 38, 22)); d = ImageDraw.Draw(im)
for _ in range(9000):
    x, y = rf.uniform(0, N, 2); a = rf.uniform(0, np.pi); Lf = rf.uniform(20, 70); pts = []
    for t in np.linspace(0, 1, 8):
        pts.append((x + np.cos(a) * Lf * t + rf.normal(0, 1.5), y + np.sin(a) * Lf * t + rf.normal(0, 1.5)))
    c = int(rf.uniform(60, 150)); d.line(pts, fill=(c, int(c * 0.55), int(c * 0.3)), width=int(rf.integers(1, 3)))
im.filter(ImageFilter.GaussianBlur(0.6)).save(os.path.join(OUT, "fibre.png"))
