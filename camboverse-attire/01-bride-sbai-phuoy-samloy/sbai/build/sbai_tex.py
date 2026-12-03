"""sbai_tex.py <out_dir> — the sbai phuoy cloth as ONE texture for the whole piece (u across 40 cm, v along 240 cm).
Design from the Ministry booklet (MoCFA 2026) only, drawn from its words and its p. 34 diagram, no photo pixels:
  * "rectangular and elongated … thick fabric … generally gold or red" (p. 33)  → gold ground (pilot)
  * "exquisite bead embroidery" (p. 25)
  * krola kom: the «ចាក់ចន្ទ» chak chan lattice (a square grid turned 45°) with a «ផ្កាចន្ទ» phka chan flower in every
    cell: four large pointed petals, four small ones between them, a bead/pearl at the centre (p. 34)
  * "leaves, flowers and scroll motifs" inside the patterns (p. 34) → scroll-and-leaf border bands
  * a fringe at the end (photo p. 25)."""
import os, sys, math
import numpy as np
from PIL import Image
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(11)
W_CM, L_CM, PX = 40.0, 240.0, 25.6
NX, NY = int(W_CM * PX), int(L_CM * PX)
y, x = np.mgrid[0:NY, 0:NX].astype(np.float32)
X, Y = x / PX, y / PX
GROUND = np.array([0.74, 0.53, 0.16]); BAND = np.array([0.60, 0.40, 0.09])
GOLD = np.array([1.0, 0.80, 0.38]); SILVER = np.array([0.93, 0.93, 0.90]); PEARL = np.array([0.97, 0.96, 0.92])
# ground: thick silk with a fine twill
tw = 0.5 + 0.5 * np.sin(2 * np.pi * (x + y) / 6.0)
col = GROUND * (0.88 + 0.12 * tw[..., None])
metal = np.full((NY, NX), 0.35, np.float32); rough = np.full((NY, NX), 0.45, np.float32); height = np.zeros((NY, NX), np.float32)
bx = (x % 4) - 1.5; by = (y % 4) - 1.5; bead = np.clip(1 - (bx * bx + by * by) / 4.0, 0, 1)
noise = rng.random((NY // 4 + 1, NX // 4 + 1)).repeat(4, 0).repeat(4, 1)[:NY, :NX]
def paint(mask, c, met=0.85, rgh=0.3, h=0.7, beads=True, shade=None):
    g = c * ((0.78 + 0.3 * bead[..., None] * (0.6 + 0.4 * noise[..., None])) if beads else 1.0)
    if shade is not None: g = g * shade[..., None]
    col[mask] = np.broadcast_to(g, col.shape)[mask]; metal[mask] = met; rough[mask] = rgh
    height[mask] = (h * (0.6 + 0.4 * bead) if beads else np.full_like(height, h))[mask]
B0, B1 = 0.6, 4.2                     # border band from the edge: 4.2 cm wide (a guess)
dl = np.minimum(X, W_CM - X); de = np.minimum(Y, L_CM - Y); d = np.minimum(dl, de)
band = d < B1
col[band] = (BAND * (0.88 + 0.12 * tw[..., None]))[band]
# --- border: scroll stem with pointed leaves and small flowers (leaves, flowers and scrolls — p. 34)
def scroll(s, t):
    w = B1 - B0 - 0.6; c = w / 2; per = 5.0
    stem_t = c + 0.75 * np.sin(2 * np.pi * s / per)
    stem = np.abs(t - stem_t) < 0.12
    k = np.floor(s / (per / 2)); sc = (k + 0.5) * (per / 2)
    side = np.where(k % 2 == 0, -1.0, 1.0)
    # pointed leaf on the outside of each bend, curling back
    ls, lt = s - sc, (t - (c + side * 0.25)) * side
    a = np.clip((ls + 1.0) / 2.0, 0, 1)
    leaf = (ls > -1.0) & (ls < 1.0) & (lt > 0) & (lt < 0.85 * np.sin(np.pi * a) ** 0.8 * (1 - 0.3 * a))
    vein = leaf & (np.abs(lt - 0.35 * np.sin(np.pi * a)) < 0.05)
    # a small four-petal flower where the stem crosses the middle
    fs = s - (k * (per / 2)); fr = np.hypot(fs, t - c)
    fa = np.arctan2(t - c, fs)
    flower = fr < 0.42 * np.abs(np.cos(2 * fa)) ** 0.6 + 0.08
    return stem | (leaf & ~vein) | flower, flower & (fr < 0.12)
mlong = (dl < B1) & (de >= dl); mend = (de < B1) & (de < dl)
t_long, t_end = dl - B0 - 0.3, de - B0 - 0.3
inner_band_l = mlong & (t_long > 0) & (t_long < B1 - B0 - 0.6)
inner_band_e = mend & (t_end > 0) & (t_end < B1 - B0 - 0.6)
s1, c1 = scroll(Y, t_long); s2, c2 = scroll(X, t_end)
paint((inner_band_l & s1) | (inner_band_e & s2), GOLD)
paint((inner_band_l & c1) | (inner_band_e & c2), PEARL, met=0.1, rgh=0.15, h=1.0, beads=False)
# bead rows framing the band (silver-white beads alternating with gold)
for r0 in (B0, B1):
    row = np.abs(d - r0) < 0.16
    alt = ((np.where(mlong | (dl < de), Y, X) * PX / 7).astype(int) % 2 == 0)
    paint(row & alt, SILVER, met=0.2, rgh=0.2, h=0.9); paint(row & ~alt, GOLD)
# --- field: chak chan lattice (square grid turned 45°) + a phka chan flower in every cell
fld = d >= B1 + 0.25
inner_w = W_CM - 2 * B1; ncell = 5; P = inner_w / ncell          # cell diagonal ≈ 6.4 cm
u = (X - B1) / P; v = (Y - B1) / P
a = u + v; b = u - v                                                 # lattice lines where a or b is an integer
fa_, fb_ = a - np.floor(a), b - np.floor(b)
dline = np.minimum(np.minimum(fa_, 1 - fa_), np.minimum(fb_, 1 - fb_)) * P / math.sqrt(2)     # cm from the nearest line
along = np.where(np.minimum(fa_, 1 - fa_) < np.minimum(fb_, 1 - fb_), fb_, fa_) * P * math.sqrt(2)
bead_line = (dline < 0.13) & (((along / 0.32).astype(int) % 2) == 0)
paint(fld & bead_line, SILVER, met=0.2, rgh=0.2, h=0.9)
paint(fld & (dline < 0.06), GOLD, h=0.5)
# cell centres: a and b half-integer
cu = (fa_ - 0.5) * P / math.sqrt(2); cv = (fb_ - 0.5) * P / math.sqrt(2)
lx = (cu + cv) / math.sqrt(2); ly = (cu - cv) / math.sqrt(2)   # cloth axes: lx across, ly along (petals point to the cell corners)
R = P / 2 * 0.86                                                # to the cell corner (half-diagonal), slightly inside
r = np.hypot(lx, ly); ang = np.arctan2(ly, lx)
def petals(r, ang, n_off, Rp, width):
    q = np.mod(ang - n_off + np.pi / 4, np.pi / 2) - np.pi / 4          # angle from the nearest petal axis
    prof = Rp * np.clip(1 - np.abs(q) / width, 0, 1) ** 0.55 * np.clip(1 - (r / Rp) ** 6, 0, 1) ** 0.1
    return (r < prof) & (r > 0), q
big, qb = petals(r, ang, 0.0, R * 0.90, 0.62)
small, qs = petals(r, ang, np.pi / 4, R * 0.55, 0.45)
fl = fld & (big | small)
shade = 0.75 + 0.35 * np.clip(1 - r / (R * 0.92), 0, 1)
paint(fl, GOLD, shade=shade)
vein = fld & big & (np.abs(qb) * r < 0.05) & (r > 0.35)
col[vein] *= 0.72
pearl = fld & (r < 0.38)
paint(pearl, PEARL, met=0.05, rgh=0.12, h=1.0, beads=False, shade=0.85 + 0.15 * np.clip(1 - r / 0.38, 0, 1))
ring = fld & (np.abs(r - 0.52) < 0.09)
paint(ring, GOLD)
def save(n, arr, mode="RGB"):
    Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8), mode).save(os.path.join(OUT, n))
save("sbaiF_col.png", col); save("sbaiF_orm.png", np.dstack([np.ones_like(rough), rough, metal]))
h = height
h = (h + np.roll(h, 1, 0) + np.roll(h, -1, 0) + np.roll(h, 1, 1) + np.roll(h, -1, 1)) / 5
dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 2.0; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 2.0
n = np.dstack([-dx, dy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
save("sbaiF_nrm.png", n * 0.5 + 0.5)
print("sbai texture (Ministry design)", NX, NY, "->", OUT)
