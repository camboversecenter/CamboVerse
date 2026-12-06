"""groom_tex.py <out_dir> — the groom's cloth textures, drawn by code from the booklet's descriptions (MoCFA 2026
pp. 26-28). Nothing is copied or traced from its photos; the colours are numbers measured from them.
  samloy_red.png    p. 27: "Lboeuk, Sarabap or Pha Muong silk … gold, deep red, or a combination of red tones":
                    an orange-red ground with a small gold diamond-and-dot pattern, and a gold-red border band near the hem.
                    Full height: v = 0 at the hem, 1 at the waist; u repeats 4 times round the body.
  phay_brocade.png  p. 28: av phay "woven from silk and elaborately decorated … in brilliant gold tones": a gold trellis
                    (diamonds) with small four-petal flowers. Tiles; one tile = 12 cm.
  phay_border.png   the robe's wide embroidered border: rows of gold beads and scrolls. Tiles.
  samloy_gold.png   p. 28: the samloy under the robe, gold-brown sarabap with fine vertical lines. Tiles."""
import sys, os, math
import numpy as np
from PIL import Image, ImageFilter
O = sys.argv[1]; os.makedirs(O, exist_ok=True)
def save(a, n): Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6)).save(os.path.join(O, n))
def mix(a, b, m): return a * (1 - m[..., None]) + np.array(b) * m[..., None]

# ---- red samloy (p. 27): rust-orange ikat (hol): motifs with soft, ragged edges (the tie-dyed weft), gold border
W, H = 1024, 2048
rng = np.random.default_rng(7)
y, x = np.mgrid[0:H, 0:W].astype(float); v = 1 - y / H; u = x / W
jit = np.repeat(rng.normal(0, 0.012, (H, 1)), W, 1)                 # ikat: each weft row shifts a little sideways
uj = u + jit
img = np.zeros((H, W, 3)) + np.array((0.55, 0.22, 0.09))
cu = (uj * 8) % 1 - 0.5; cv = (v * 22) % 1 - 0.5                    # small lozenges, staggered rows
row = np.floor(v * 22) % 2; cu = np.where(row == 1, ((uj * 8 + 0.5) % 1) - 0.5, cu)
d = np.abs(cu) * 1.3 + np.abs(cv)
img = mix(img, (0.80, 0.44, 0.15), (np.abs(d - 0.36) < 0.07).astype(float))        # orange-gold ring
img = mix(img, (0.36, 0.10, 0.05), (np.abs(d - 0.20) < 0.05).astype(float))        # dark red inner ring
img = mix(img, (0.88, 0.60, 0.24), (d < 0.08).astype(float))                       # gold centre
img = mix(img, (0.42, 0.14, 0.06), (np.abs(((uj * 32) % 1) - 0.5) < 0.06).astype(float) * 0.35)   # fine warp lines
for a_, b_, col in ((0.035, 0.125, (0.66, 0.30, 0.10)), (0.045, 0.052, (0.90, 0.64, 0.26)), (0.108, 0.115, (0.90, 0.64, 0.26)), (0.14, 0.146, (0.90, 0.64, 0.26))):
    img = mix(img, col, ((v > a_) & (v < b_)).astype(float))
band = (v > 0.060) & (v < 0.100)
tri = (np.abs(((u * 40) % 1) - 0.5) * 2 > (v - 0.060) / 0.040)
img = mix(img, (0.90, 0.64, 0.26), (band & tri).astype(float))
img = mix(img, (0.55, 0.22, 0.09), (v < 0.03).astype(float))
save(img, "samloy_red.png")

# ---- av phay brocade (p. 28): gold trellis with four-petal flowers
T = 512; y, x = np.mgrid[0:T, 0:T].astype(float) / T
img = np.zeros((T, T, 3)) + np.array((0.72, 0.50, 0.20))
cu = (x * 2) % 1 - 0.5; cv = (y * 2) % 1 - 0.5; d = np.abs(cu) + np.abs(cv)
img = mix(img, (0.38, 0.20, 0.07), (np.abs(d - 0.5) < 0.075).astype(float))                # trellis lines (warm brown-gold)
img = mix(img, (0.92, 0.74, 0.40), (np.abs(d - 0.5) < 0.016).astype(float))                # bright thread on the line
r = np.hypot(cu, cv); th = np.arctan2(cv, cu)
petal = r < 0.13 + 0.07 * np.cos(4 * th)
img = mix(img, (0.90, 0.70, 0.34), petal.astype(float))
img = mix(img, (0.78, 0.48, 0.18), (r < 0.04).astype(float))
img = mix(img, (0.97, 0.84, 0.50), ((np.abs(cu) < 0.02) | (np.abs(cv) < 0.02)).astype(float) * (d > 0.5) * 0.0)
save(img, "phay_brocade.png")

# ---- the robe's embroidered border: bead rows and scrolls, dense gold
img = np.zeros((T, T, 3)) + np.array((0.86, 0.72, 0.44))
for k in range(4):                                                    # rows of beads
    cy = 0.12 + k * 0.25
    bx = (x * 8) % 1 - 0.5; by = (y - cy) * 8
    img = mix(img, (1.0, 0.88, 0.55), (np.hypot(bx, by) < 0.28).astype(float))
    img = mix(img, (0.62, 0.38, 0.12), (np.abs(np.hypot(bx, by) - 0.3) < 0.04).astype(float))
s = 0.245 + 0.075 * np.sin(2 * np.pi * x * 4)                         # scroll vines between the bead rows
for off in (0.0, 0.5):
    img = mix(img, (0.98, 0.84, 0.48), (np.abs(((y + off) % 1) - s) < 0.022).astype(float))
    cu = (x * 4) % 1 - 0.25; cv = ((y + off) % 1) - 0.25
    img = mix(img, (0.98, 0.84, 0.48), (np.hypot(cu, cv) < 0.05).astype(float))
save(img, "phay_border.png")

# ---- gold-brown samloy (p. 28)
img = np.zeros((T, T, 3)) + np.array((0.48, 0.30, 0.11))
img = mix(img, (0.64, 0.44, 0.18), (((x * 24) % 1) < 0.35).astype(float) * 0.7)             # fine vertical lines
cu = (x * 4) % 1 - 0.5; cv = (y * 6) % 1 - 0.5
img = mix(img, (0.92, 0.72, 0.36), ((np.abs(cu) * 1.6 + np.abs(cv)) < 0.16).astype(float))   # small woven lozenges
save(img, "samloy_gold.png")
print("textures ->", O)
