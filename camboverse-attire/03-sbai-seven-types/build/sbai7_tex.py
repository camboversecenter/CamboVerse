"""sbai7_tex.py <type> <out_dir> — textures for the other sbai types of MoCFA 2026, pp. 32–33 ("The seven types of sbai").
Drawn by code from the booklet's words (and the general look of its photos: colour, plain or patterned, lattice or not);
no photo pixels. One image for the whole cloth, u across, v along, same layout as sbai_tex.py (40 cm x 240 cm at
25.6 px/cm) so the same wearing script can put any of them on. Writes sbaiF_col / sbaiF_orm / sbaiF_nrm .png.
  khviel     (sbai viel)  Royal Ballet / Lakhon khol; colour varies with the character -> gold, densely embroidered
  chhiang    once Royal Ballet, Lakhon khol, weddings; now classical dance -> dark bead net (lattice) on gold
  tat        gold or silver fabric, often imported; royal family / lead dancers -> smooth pale gold lame
  thom       (sbai chrok ka, sbai phluoh) classical dance, female roles, yakshini -> gold with a dark maroon net
  chib_phli  fine, small pleats; everyday wear of officials' children, servants, musicians -> pleated gold satin
  leat       fine, long, generally undecorated; women of all classes -> plain silk"""
import os, sys, math
import numpy as np
from PIL import Image
T, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)
W_CM, L_CM, PX = 40.0, 240.0, 25.6
# all types 40 x 240 cm: the booklet gives no sizes (estimate)
NX, NY = int(W_CM * PX), int(L_CM * PX)
y, x = np.mgrid[0:NY, 0:NX].astype(np.float32); X, Y = x / PX, y / PX
GOLD = np.array([1.0, 0.80, 0.38]); SILVER = np.array([0.93, 0.93, 0.90]); PEARL = np.array([0.97, 0.96, 0.92])
col = np.zeros((NY, NX, 3), np.float32); metal = np.zeros((NY, NX), np.float32); rough = np.full((NY, NX), 0.45, np.float32)
height = np.zeros((NY, NX), np.float32)
bx = (x % 4) - 1.5; by = (y % 4) - 1.5; bead = np.clip(1 - (bx * bx + by * by) / 4.0, 0, 1)
noise = rng.random((NY // 4 + 1, NX // 4 + 1)).repeat(4, 0).repeat(4, 1)[:NY, :NX]
def ground(c, met, rgh, weave=6.0, amp=0.12):
    tw = 0.5 + 0.5 * np.sin(2 * np.pi * (x + y) / weave)
    col[:] = c * (1 - amp + amp * tw[..., None]); metal[:] = met; rough[:] = rgh
def paint(mask, c, met=0.85, rgh=0.3, h=0.7, beads=True):
    g = c * ((0.78 + 0.3 * bead[..., None] * (0.6 + 0.4 * noise[..., None])) if beads else 1.0)
    col[mask] = np.broadcast_to(g, col.shape)[mask]; metal[mask] = met; rough[mask] = rgh
    height[mask] = (h * (0.6 + 0.4 * bead) if beads else np.full_like(height, h))[mask]
dl = np.minimum(X, W_CM - X); de = np.minimum(Y, L_CM - Y); d = np.minimum(dl, de)
def edge_band(B, c, met=0.85, h=0.6, beads=True):
    paint(d < B, c, met=met, h=h, beads=beads)
def lattice(P, line_w, ox=0.0, oy=0.0):
    """chak chan style: a square grid turned 45 deg; returns distance to the nearest line (cm) and cell-local coords"""
    u = (X - ox) / P; v = (Y - oy) / P; a = u + v; b = u - v
    fa, fb = a - np.floor(a), b - np.floor(b)
    dline = np.minimum(np.minimum(fa, 1 - fa), np.minimum(fb, 1 - fb)) * P / math.sqrt(2)
    cu = (fa - 0.5) * P / math.sqrt(2); cv = (fb - 0.5) * P / math.sqrt(2)
    return dline, (cu + cv) / math.sqrt(2), (cu - cv) / math.sqrt(2)
def four_petal(lx, ly, R):
    r = np.hypot(lx, ly); ang = np.arctan2(ly, lx)
    q = np.mod(ang + np.pi / 4, np.pi / 2) - np.pi / 4
    return (r < R * np.clip(1 - np.abs(q) / 0.6, 0, 1) ** 0.55), r

if T == "khviel":       # booklet p. 32: gold, densely embroidered all over (gold on gold, no other colour), gold edges
    ground(np.array([0.80, 0.60, 0.20]), 0.5, 0.4)
    P = 3.6; cx = (X % P) - P / 2; cy = ((Y + (np.floor(X / P) % 2) * P / 2) % P) - P / 2
    fl, r = four_petal(cx, cy, 1.45); paint(fl & (d > 2.5), GOLD, h=0.9)
    sc = (np.abs(np.hypot(cx, cy) - 1.65) < 0.16) & ~fl; paint(sc & (d > 2.5), GOLD * 0.95, h=0.6)   # fine scroll ring round each flower
    paint((r < 0.35) & (d > 2.5), GOLD * 1.05, met=0.95, rgh=0.2, h=1.0, beads=False)
    edge_band(2.5, np.array([0.86, 0.66, 0.22]))
    paint(np.abs(d - 2.5) < 0.2, GOLD, h=0.8)
elif T == "chhiang":    # gold-yellow satin ground; field: a dark bead net (diamond lattice) with gold-bead lines and a gold dot per cell
    ground(np.array([0.86, 0.72, 0.32]), 0.35, 0.3, amp=0.08)
    fld = d > 3.2
    dline, lx, ly = lattice(5.5, 0.5, 3.2, 3.2)
    paint(fld & (dline > 0.32), np.array([0.16, 0.09, 0.05]), met=0.2, rgh=0.45, h=0.5)     # dark cells (black-brown beads)
    paint(fld & (dline <= 0.32), GOLD, h=0.9)                                                   # gold bead lines
    paint(fld & (np.hypot(lx, ly) < 0.45), GOLD, h=1.0)                                         # gold dot in each cell
    edge_band(3.2, np.array([0.78, 0.58, 0.16]), h=0.6)
    paint(np.abs(d - 3.2) < 0.2, GOLD, h=0.9)
elif T == "tat":        # booklet p. 32: gold or silver fabric (imported); the photo shows a smooth, pale champagne-gold lame
                        # with a soft satin shine, no fringe, no pattern
    ground(np.array([0.90, 0.82, 0.60]), 0.8, 0.25, weave=2.0, amp=0.05)
    paint(d < 0.8, np.array([0.88, 0.78, 0.52]), met=0.85, rgh=0.25, h=0.2, beads=False)
elif T == "thom":       # booklet p. 32: gold cloth with a dark maroon diamond net (double lines) and gold edges; no end panel, no fringe
    ground(np.array([0.82, 0.62, 0.22]), 0.6, 0.35)
    fld = d > 3.5
    dline, lx, ly = lattice(7.0, 0.6, W_CM / 2, 0.0)
    paint(fld, GOLD * 0.92, h=0.7)
    paint(fld & (np.abs(dline - 0.45) < 0.30), np.array([0.36, 0.06, 0.05]), met=0.15, rgh=0.45, h=0.5, beads=False)
    edge_band(3.5, np.array([0.80, 0.60, 0.20])); paint(np.abs(d - 3.5) < 0.25, GOLD, h=0.9)
elif T == "chib_phli":  # fine gold satin; the pleats are geometry (sbai7_object.py), here only the satin and its sheen lines
    ground(np.array([0.95, 0.74, 0.28]), 0.45, 0.22, weave=2.5, amp=0.06)
    pl = 0.5 + 0.5 * np.cos(2 * np.pi * X / 2.5)                                                  # pleats along the length; the booklet photo shows ~2-3 cm
    col *= (0.82 + 0.25 * pl[..., None]); height += 0.4 * pl
    paint(d < 0.8, np.array([0.85, 0.62, 0.20]), met=0.6, h=0.3, beads=False)
elif T == "leat":       # fine, long, generally undecorated: plain silk with a self-coloured woven edge
    ground(np.array([0.93, 0.80, 0.42]), 0.05, 0.35, weave=2.0, amp=0.05)
    paint((dl < 1.5) & ((np.floor(dl / 0.3) % 2) == 0), np.array([0.88, 0.74, 0.36]), met=0.05, rgh=0.35, h=0.2, beads=False)
else:
    raise SystemExit("unknown type " + T)
def save(n, arr):
    Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB").save(os.path.join(OUT, n))
save("sbaiF_col.png", col); save("sbaiF_orm.png", np.dstack([np.ones_like(rough), rough, metal]))
h = height; h = (h + np.roll(h, 1, 0) + np.roll(h, -1, 0) + np.roll(h, 1, 1) + np.roll(h, -1, 1)) / 5
dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 2.0; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 2.0
n = np.dstack([-dx, dy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
save("sbaiF_nrm.png", n * 0.5 + 0.5)
print("sbai texture", T, NX, NY, "->", OUT)
