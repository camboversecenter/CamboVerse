"""boat.py — ទូកង (tuk ngo), the racing boat of the Water Festival (Bon Om Touk), built part by part with code in Blender.

  blender -b --factory-startup -P boat.py -- TIER OUTDIR [VERSION] [DESIGN]
      TIER     normal | ultra
      OUTDIR   writes OUTDIR/<name>-VERSION-TIER.glb and the textures it drew in OUTDIR/tex-<name>-TIER/
      VERSION  default v2
      DESIGN   classic (black lacquer and gold, after the 1884 account; id tuk_ngo, name tuk-ngo) or painted
               (festival colours; id tuk_ngo_painted, name tuk-ngo-painted); default classic

From written sources: a long, narrow canoe hollowed from a single tree trunk; "painted black with golden decorations"
(1884); eyes painted at the bow "to see the river"; sometimes hair; the boat seen as a living naga; the rail rising "in a
graceful curve" at the bow and the stern; forty or more paddlers. Read from photographs (shape
only): a long, low hull; paddlers packed in pairs, side by side; the hull itself sweeps up at the bow into a long
pointed prow that lifts clear of the water and turns up to a fine point, with coloured cloths tied at its tip; the
stern rises the same way; bright painted bands along the sides, with a name panel. In the Khmer style there is no
carved dragon head: the naga is the painted boat itself (its eyes and scales).
Chosen or estimated: every size (25 m long, 1.24 m beam, 30 rows = 60 paddlers), the exact curve of the prow and
stern points, both painted designs, the cloths' colours, and the paddles' form.

Every part is its own named object (KI3D_tuk_ngo_<part>, the scheme of camboverse-instruments). Metres, +Z up, the
bow toward +X, the starboard side toward -Y (glTF +Z, toward the viewer); the waterline is at z = -0.28.
Textures are drawn by code here (numpy); no photo is traced or sampled.
SPDX-License-Identifier: Apache-2.0 — CamboVerse Center"""
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Matrix, Vector

a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
TIER = a[0] if a else "normal"
OUT = os.path.abspath(a[1] if len(a) > 1 else "out")
VER = a[2] if len(a) > 2 else "v2"
DESIGN = a[3] if len(a) > 3 else "classic"
ID = "tuk_ngo" if DESIGN == "classic" else "tuk_ngo_painted"
NAME = ID.replace("_", "-")
ULTRA = TIER == "ultra"
TEX_W, TEX_H = (4096, 512) if ULTRA else (2048, 256)    # the hull's painted skin: along the boat x around it
NL, NA = (200, 32) if ULTRA else (64, 16)                # hull sections along the length, points around each
SEG = 10 if ULTRA else 6                                 # sides of round sticks
CARVE = 16 if ULTRA else 8                               # sides of the prow and stern points
BLADE_SEG = 6 if ULTRA else 4                            # sides of a paddle blade
TEXDIR = os.path.join(OUT, f"tex-{NAME}-{TIER}")
os.makedirs(TEXDIR, exist_ok=True)

for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for m in list(bpy.data.meshes): bpy.data.meshes.remove(m)
P = f"KI3D_{ID}_"

# ------------------------------------------------------------------ the hull's form
L = 25.0; L2 = L / 2                    # a mid-size racer: sources give 20 m (1901) to "more than 30 m" (2023)
W2 = 0.62                               # half-beam amidships
T = 0.035                               # wall thickness of the dugout
WATER = -0.28
N_ROWS = 30                             # 30 rows of two = 60 paddlers (recent crews: 64 to 77)


def shape(s):
    """s from -1 (stern) to 1 (bow) -> half-beam, sheer (top of the side) and keel heights."""
    a_ = abs(s)
    w = max(0.022, W2 * max(0.0, 1 - a_ ** 3.2) ** 0.85)        # long parallel middle, fine ends
    top = 0.62 * max(0.0, (s - 0.6) / 0.4) ** 2.0 if s >= 0 else 0.50 * max(0.0, (-s - 0.6) / 0.4) ** 2.0
    rise = max(0.0, (a_ - 0.62) / 0.38) ** 1.6                   # the keel sweeps up into a pointed beak
    keel = -0.40 + (0.40 + top - 0.10) * rise
    return w, top, keel


def section(s, inner=False):
    """Points around one section from the starboard sheer (phi 0) under the keel to the port sheer (phi pi)."""
    w, top, keel = shape(s)
    if inner: w, keel = max(0.006, w - T), min(keel + T, top - 0.02)
    out = []
    for k in range(NA + 1):
        ph = math.pi * k / NA; c = math.cos(ph)
        y = -w * math.copysign(abs(c) ** 0.55, c)
        z = top - (top - keel) * math.sin(ph) ** 0.7
        out.append((y, z))
    return out


def girth(sec):
    """Distance (m) from the sheer to each point, measured along the hull, from the nearer side."""
    d = [0.0]
    for (y0, z0), (y1, z1) in zip(sec, sec[1:]): d.append(d[-1] + math.hypot(y1 - y0, z1 - z0))
    return [min(v, d[-1] - v) for v in d]


TS = [(1 - math.cos(math.pi * k / (NL - 1))) / 2 for k in range(NL)]      # denser toward the ends
SS = [2 * t - 1 for t in TS]
GM = max(max(girth(section(s))) for s in SS)                               # the deepest half-girth
SIDE = 0.45                                                                # each side's share of the texture height
INNER_V = 0.92                                                             # the inside of the boat


# ------------------------------------------------------------------ helpers shared with camboverse-kites
def seg_dist(px, pz, poly, closed=False):
    d = np.full(px.shape, 1e9, np.float32)
    pts = list(poly) + ([poly[0]] if closed else [])
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        dx, dz = x1 - x0, z1 - z0; L2_ = dx * dx + dz * dz or 1e-12
        t = np.clip(((px - x0) * dx + (pz - z0) * dz) / L2_, 0, 1)
        d = np.minimum(d, np.hypot(px - (x0 + t * dx), pz - (z0 + t * dz)))
    return d


def inside(px, pz, poly):
    res = np.zeros(px.shape, bool)
    for (x0, z0), (x1, z1) in zip(poly, poly[1:] + poly[:1]):
        cond = (z0 > pz) != (z1 > pz)
        xi = x0 + (pz - z0) * (x1 - x0) / ((z1 - z0) or 1e-12)
        res ^= cond & (px < xi)
    return res


def blur(a_, r, axis):
    c = np.cumsum(np.concatenate([a_.take(range(-r, 0), axis), a_, a_.take(range(r), axis)], axis), axis)
    n = a_.shape[axis]
    return (c.take(range(2 * r, 2 * r + n), axis) - c.take(range(0, n), axis)) / (2 * r)


def noise(shape_, scale, rng, axis=None):
    a_ = rng.random(shape_).astype(np.float32)
    for ax in ((0, 1) if axis is None else (axis,)):
        r = max(1, int(scale)); a_ = blur(blur(a_, r, ax), r, ax)
    a_ -= a_.min(); a_ /= a_.max() or 1
    return a_


def save_image(name, rgb):
    h, w = rgb.shape[:2]
    im = bpy.data.images.new(name, w, h, alpha=False)
    px = np.concatenate([np.clip(rgb, 0, 1), np.ones((h, w, 1), np.float32)], 2)
    im.pixels.foreach_set(px.astype(np.float32).ravel())
    im.filepath_raw = os.path.join(TEXDIR, name + ".jpg"); im.file_format = "JPEG"; im.save(); im.reload()
    return im


def catmull(pts, n_per=8):
    """Smooth curve through 2D/3D control points."""
    P_ = [Vector(p) for p in pts]; P_ = [P_[0] * 2 - P_[1]] + P_ + [P_[-1] * 2 - P_[-2]]
    out = []
    for i in range(1, len(P_) - 2):
        p0, p1, p2, p3 = P_[i - 1], P_[i], P_[i + 1], P_[i + 2]
        for k in range(n_per):
            t = k / n_per
            out.append(0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P_[-2])
    return out


def xz(pts, y=0.0):
    return [(p[0], y, p[1]) for p in pts]


# ------------------------------------------------------------------ textures drawn by code
GOLD_C = np.array([0.86, 0.62, 0.19], np.float32)
RED_C = np.array([0.62, 0.07, 0.04], np.float32)
BLACK_C = np.array([0.030, 0.026, 0.024], np.float32)


class Strip:
    """Antialiased drawing on one side of the hull: x along the boat (m), d down from the sheer (m)."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        r, c = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
        self.X = -L2 + c / w * L; self.D = r / h * GM
        self.pix = max(L / w, GM / h)
        self.rgb = np.zeros((h, w, 3), np.float32)

    def _box(self, pts, pad):
        xs = [p[0] for p in pts]; ds = [p[1] for p in pts]
        i0 = max(0, int((min(xs) - pad + L2) / L * self.w)); i1 = min(self.w, int((max(xs) + pad + L2) / L * self.w) + 2)
        j0 = max(0, int((min(ds) - pad) / GM * self.h)); j1 = min(self.h, int((max(ds) + pad) / GM * self.h) + 2)
        return np.s_[j0:j1, i0:i1]

    def blend(self, sl, alpha, col):
        a_ = alpha[..., None]; self.rgb[sl] = self.rgb[sl] * (1 - a_) + np.asarray(col, np.float32) * a_

    def fill(self, poly, col):
        sl = self._box(poly, 2 * self.pix)
        m = inside(self.X[sl], self.D[sl], poly); d = seg_dist(self.X[sl], self.D[sl], poly, closed=True)
        self.blend(sl, np.where(m, np.clip(d / self.pix + 0.5, 0, 1), np.clip(0.5 - d / self.pix, 0, 1)), col)

    def stroke(self, poly, w, col, closed=False):
        sl = self._box(poly, w + 2 * self.pix)
        self.blend(sl, np.clip((w / 2 - seg_dist(self.X[sl], self.D[sl], poly, closed)) / self.pix + 0.5, 0, 1), col)

    def disc(self, c, r, col):
        sl = self._box([c], r + 2 * self.pix)
        self.blend(sl, np.clip((r - np.hypot(self.X[sl] - c[0], self.D[sl] - c[1])) / self.pix + 0.5, 0, 1), col)

    def band(self, d0, d1, col):
        self.blend(np.s_[:, :], np.clip(np.minimum(self.D - d0, d1 - self.D) / self.pix + 0.5, 0, 1), col)


def hull_texture():
    """Black lacquer with gold decoration, after the 1884 description; the pattern itself is designed here: a gold
    sheer band, a row of flame leaves, naga scales, and an eye painted at the bow on each side."""
    rng = np.random.default_rng(5)
    hs = int(round(SIDE * TEX_H))
    st = Strip(TEX_W, hs)
    X, D, pix = st.X, st.D, st.pix
    lac = noise((hs, TEX_W), 6, rng, axis=1)
    st.rgb[:] = BLACK_C * (0.85 + 0.35 * lac[..., None])
    st.band(0.0, 0.035, GOLD_C)                                             # gold along the sheer
    st.band(0.046, 0.054, RED_C)
    # flame leaves: base 0.165 m below the sheer, tips pointing up toward it, every 13 cm
    sp, H, Wl, base = 0.13, 0.10, 0.042, 0.165
    xl = np.mod(X + L2, sp) - sp / 2; h = (base - D) / H
    wl = Wl * np.sin(np.pi * np.clip(h, 0, 1)) ** 0.9 * (1 - 0.45 * np.clip(h, 0, 1))
    leaf = np.clip((wl - np.abs(xl)) / pix + 0.5, 0, 1) * ((h > 0) & (h < 1))
    st.blend(np.s_[:, :], leaf, GOLD_C)
    inner = np.clip((wl * 0.45 - np.abs(xl)) / pix + 0.5, 0, 1) * ((h > 0.12) & (h < 0.75))
    st.blend(np.s_[:, :], inner, RED_C)
    st.band(0.172, 0.182, GOLD_C)
    # naga scales: rows of arcs, each row offset by half a scale
    sw, sh, r, lw = 0.10, 0.042, 0.05, 0.009
    for k, dc in enumerate(np.arange(0.205, 0.335, sh)):
        off = 0.5 * sw * (k % 2)
        cx = np.round((X + L2 - off) / sw) * sw + off - L2
        d = np.hypot(X - cx, D - dc)
        arc = np.clip((lw / 2 - np.abs(d - r)) / pix + 0.5, 0, 1) * (D > dc) * (D < dc + sh + 0.01)
        st.blend(np.s_[:, :], arc, GOLD_C * 0.88)
    st.band(0.352, 0.362, RED_C)
    st.band(0.372, 0.380, GOLD_C)
    # the eye at the bow, on its own black ground
    ex, ed = L2 - 2.05, 0.215
    eye = [(ex + 0.26 * math.cos(t), ed + 0.12 * math.sin(t) * abs(math.sin(t)) ** 0.25) for t in np.linspace(0, 2 * math.pi, 49)[:-1]]
    halo = [(ex + (x - ex) * 1.35, ed + (d_ - ed) * 1.55) for x, d_ in eye]
    st.fill(halo, BLACK_C)
    st.fill([(ex + (x - ex) * 1.16, ed + (d_ - ed) * 1.25) for x, d_ in eye], GOLD_C)
    st.fill([(ex + (x - ex) * 1.06, ed + (d_ - ed) * 1.10) for x, d_ in eye], RED_C)
    st.fill(eye, (0.93, 0.90, 0.82))
    st.disc((ex + 0.04, ed), 0.088, GOLD_C)
    st.disc((ex + 0.04, ed), 0.072, BLACK_C)
    st.disc((ex + 0.065, ed - 0.03), 0.018, (0.97, 0.95, 0.9))
    st.stroke([(ex + 0.26, ed), (ex + 0.42, ed - 0.07), (ex + 0.52, ed - 0.05)], 0.016, GOLD_C)    # a flick at the corner
    wear = noise((hs, TEX_W), 3, rng)[..., None]
    st.rgb *= 0.92 + 0.12 * wear
    img = np.zeros((TEX_H, TEX_W, 3), np.float32)
    img[0:hs] = st.rgb                                     # starboard: v = SIDE * d / GM
    img[hs:2 * hs] = st.rgb[::-1]                          # port: v = 2 * SIDE - SIDE * d / GM
    i0 = int(INNER_V * TEX_H) - 2
    ochre = np.array([0.42, 0.12, 0.06], np.float32)
    img[i0:] = ochre * (0.85 + 0.25 * noise((TEX_H - i0, TEX_W), 4, rng, axis=1)[..., None])
    img[2 * hs:i0] = BLACK_C
    return save_image(f"hull_{TEX_W}x{TEX_H}", img)


def painted_hull_texture():
    """Festival colours, designed here in the spirit of the painted boats in photographs and of Khmer ornament (it
    copies no boat): a gold rail; a red band of gold flame leaves; a green field with a running gold scroll (kbach)
    and lotus medallions; a blue band with a cream zigzag; red below. The eye at the bow, and a blank name panel."""
    rng = np.random.default_rng(6)
    hs = int(round(SIDE * TEX_H))
    st = Strip(TEX_W, hs)
    X, D, pix = st.X, st.D, st.pix
    GREEN = np.array([0.06, 0.36, 0.20], np.float32); BLUE = np.array([0.08, 0.22, 0.58], np.float32)
    CREAM = np.array([0.95, 0.90, 0.76], np.float32); RED2 = np.array([0.72, 0.09, 0.05], np.float32)
    st.rgb[:] = GREEN
    st.band(0.0, 0.03, GOLD_C)
    st.band(0.03, 0.112, RED2)
    sp, H, Wl, base = 0.09, 0.068, 0.028, 0.106                  # gold flame leaves on the red band
    xl = np.mod(X + L2, sp) - sp / 2; h = (base - D) / H
    wl = Wl * np.sin(np.pi * np.clip(h, 0, 1)) ** 0.9 * (1 - 0.45 * np.clip(h, 0, 1))
    st.blend(np.s_[:, :], np.clip((wl - np.abs(xl)) / pix + 0.5, 0, 1) * ((h > 0) & (h < 1)), GOLD_C)
    st.band(0.112, 0.122, GOLD_C)
    # the running scroll: a wavy gold stem with a curl at every crest and trough
    lam, amp, mid = 0.90, 0.042, 0.212
    zc = mid + amp * np.sin(2 * np.pi * (X + L2) / lam)
    st.blend(np.s_[:, :], np.clip((0.006 - np.abs(D - zc)) / pix + 0.5, 0, 1) * (D > 0.125) * (D < 0.30), GOLD_C)
    keep_out = [(L2 - 4.7, L2 - 2.55), (L2 - 2.55, L2)]           # the name panel and the eye
    medals = [x for x in np.arange(-L2 + 2.0, L2 - 5.0, 3.0)]
    for k in range(int(L / (lam / 2)) + 1):
        x0 = -L2 + lam / 4 + k * lam / 2
        if any(a_ - 0.3 < x0 < b_ + 0.1 for a_, b_ in keep_out) or any(abs(x0 - m) < 0.4 for m in medals): continue
        sg = 1 if k % 2 == 0 else -1                             # crest (curl below the stem) or trough (curl above)
        c = (x0 + 0.13, mid - sg * amp * 0.15)
        sp_ = [(c[0] + 0.05 * (1 - 0.8 * t) * math.cos(math.pi + sg * t * 2.6 * math.pi), c[1] + 0.05 * (1 - 0.8 * t) * math.sin(math.pi + sg * t * 2.6 * math.pi)) for t in np.linspace(0, 1, 40)]
        st.stroke(sp_, 0.010, GOLD_C)
        lf = [(x0 + 0.02 + 0.07 * t, mid - sg * (amp + 0.03 * math.sin(math.pi * t))) for t in np.linspace(0, 1, 8)]
        lf2 = [(x0 + 0.02 + 0.07 * t, mid - sg * (amp - 0.012 * math.sin(math.pi * t))) for t in np.linspace(1, 0, 8)]
        st.fill(lf + lf2, GOLD_C)
    for m in medals:                                             # lotus medallions on the green field
        c = (m, mid)
        st.disc(c, 0.092, GREEN); st.disc(c, 0.085, GOLD_C); st.disc(c, 0.075, RED2)
        for j in range(8):
            a0_ = j * math.pi / 4
            pet = [(c[0] + 0.07 * t * math.cos(a0_) - 0.022 * math.sin(math.pi * t) * math.sin(a0_), c[1] + 0.07 * t * math.sin(a0_) + 0.022 * math.sin(math.pi * t) * math.cos(a0_)) for t in np.linspace(0, 1, 8)]
            pet += [(c[0] + 0.07 * t * math.cos(a0_) + 0.022 * math.sin(math.pi * t) * math.sin(a0_), c[1] + 0.07 * t * math.sin(a0_) - 0.022 * math.sin(math.pi * t) * math.cos(a0_)) for t in np.linspace(1, 0, 8)][1:-1]
            st.fill(pet, CREAM)
        st.disc(c, 0.022, GOLD_C)
    st.band(0.300, 0.310, GOLD_C)
    st.band(0.310, 0.362, BLUE)
    zz = 0.336 + 0.016 * (2 * np.abs(np.mod((X + L2) / 0.08, 1.0) - 0.5) * 2 - 1)       # a cream zigzag on the blue
    st.blend(np.s_[:, :], np.clip((0.005 - np.abs(D - zz)) / pix + 0.5, 0, 1) * (D > 0.31) * (D < 0.362), CREAM)
    st.band(0.362, 0.372, GOLD_C)
    st.band(0.372, 3.0, RED2 * 0.85)
    # a blank name panel near the bow (each team paints its boat's name here)
    px0, px1, pd0, pd1 = L2 - 4.6, L2 - 2.65, 0.135, 0.292
    panel = [(px0, pd0), (px1, pd0), (px1, pd1), (px0, pd1)]
    st.fill([(px0 - 0.03, pd0 - 0.012), (px1 + 0.03, pd0 - 0.012), (px1 + 0.03, pd1 + 0.012), (px0 - 0.03, pd1 + 0.012)], GOLD_C)
    st.fill(panel, RED2)
    st.fill([(px0 + 0.03, pd0 + 0.014), (px1 - 0.03, pd0 + 0.014), (px1 - 0.03, pd1 - 0.014), (px0 + 0.03, pd1 - 0.014)], CREAM)
    # the eye at the bow
    ex, ed = L2 - 2.05, 0.215
    eye = [(ex + 0.24 * math.cos(t), ed + 0.11 * math.sin(t) * abs(math.sin(t)) ** 0.25) for t in np.linspace(0, 2 * math.pi, 49)[:-1]]
    st.fill([(ex + (x - ex) * 1.32, ed + (d_ - ed) * 1.5) for x, d_ in eye], GREEN)
    st.fill([(ex + (x - ex) * 1.18, ed + (d_ - ed) * 1.28) for x, d_ in eye], GOLD_C)
    st.fill([(ex + (x - ex) * 1.07, ed + (d_ - ed) * 1.11) for x, d_ in eye], RED2)
    st.fill(eye, (0.97, 0.95, 0.88))
    st.disc((ex + 0.04, ed), 0.082, GOLD_C); st.disc((ex + 0.04, ed), 0.066, BLACK_C)
    st.disc((ex + 0.062, ed - 0.028), 0.017, (0.97, 0.95, 0.9))
    st.stroke([(ex + 0.24, ed), (ex + 0.40, ed - 0.07), (ex + 0.50, ed - 0.05)], 0.016, GOLD_C)
    st.rgb *= 0.95 + 0.08 * noise((hs, TEX_W), 3, rng)[..., None]
    img = np.zeros((TEX_H, TEX_W, 3), np.float32)
    img[0:hs] = st.rgb; img[hs:2 * hs] = st.rgb[::-1]
    i0 = int(INNER_V * TEX_H) - 2
    img[i0:] = np.array([0.55, 0.12, 0.06], np.float32) * (0.85 + 0.25 * noise((TEX_H - i0, TEX_W), 4, rng, axis=1)[..., None])
    img[2 * hs:i0] = RED2 * 0.85
    return save_image(f"hull_painted_{TEX_W}x{TEX_H}", img)


def tip_texture():
    """The prow and stern points carry on the hull's own paint (u runs along the point, 0 at its root): the hull's
    ground colour, a gold band where the cloths are tied, and a gold tip."""
    n = 256; rng = np.random.default_rng(9)
    u = (np.arange(n, dtype=np.float32) + 0.5) / n                 # image rows, bottom up = v along the point
    ground = BLACK_C if DESIGN == "classic" else np.array([0.06, 0.36, 0.20], np.float32)
    row = np.tile(ground, (n, 1))
    for u0, u1, c in ((0.0, 0.04, GOLD_C), (0.52, 0.60, GOLD_C), (0.55, 0.57, RED_C), (0.90, 1.0, GOLD_C)):
        row[(u >= u0) & (u < u1)] = c
    rgb = np.tile(row[:, None], (1, 16, 1)) * (0.92 + 0.1 * noise((n, 16), 3, rng, axis=0)[..., None])
    return save_image("tips", rgb.astype(np.float32))


def wood_texture():
    n = 256; rng = np.random.default_rng(3)
    g = noise((n, n), 2, rng, axis=0)
    rgb = np.array([0.55, 0.36, 0.20], np.float32) * (0.78 + 0.3 * g[..., None])
    return save_image("wood_256", rgb.astype(np.float32))


# ------------------------------------------------------------------ materials
def mat(name, rgb, rough=0.6, image=None, two_sided=False):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    if image is not None:
        t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = image
        m.node_tree.links.new(t.outputs["Color"], b.inputs["Base Color"])
    m.use_backface_culling = not two_sided
    return m


HULL = mat("hull_lacquer", (0.05, 0.04, 0.03), 0.35, hull_texture()) if DESIGN == "classic" else mat("hull_painted", (0.1, 0.35, 0.2), 0.45, painted_hull_texture())
TIPS = mat("tips", (0.05, 0.04, 0.03), 0.35, tip_texture())
GILT = mat("gilt", (0.86, 0.62, 0.19), 0.35)
WOOD = mat("wood", (0.55, 0.36, 0.20), 0.6, wood_texture())


def new_bm():
    bm = bmesh.new(); return bm, bm.loops.layers.uv.new()


def obj(name, bm, m, smooth=True, recalc=True):
    if recalc: bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    for f in bm.faces: f.smooth = smooth
    me = bpy.data.meshes.new(P + name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(P + name, me); bpy.context.collection.objects.link(o)
    me.materials.append(m)
    return o


def quad(bm, uvl, vs, uvs):
    f = bm.faces.new(vs)
    for lp, uv in zip(f.loops, uvs): lp[uvl].uv = uv
    return f


def add_loft(bm, uvl, pts, prof, seg, side=None, uv_len=0.25, caps=True):
    """A closed body along a path: an ellipse `prof(t)` = (half-width across, half-height) at each point.
    `side` is the across direction (default +Y, for paths drawn in the boat's centre plane). v runs along the path, one
    unit every `uv_len` metres, or 0 to 1 over the whole path when uv_len is None."""
    pts = [Vector(p) for p in pts]; n = len(pts)
    side = Vector(side or (0, 1, 0)).normalized()
    rings, svals, s = [], [], 0.0
    for i, p in enumerate(pts):
        tan = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        up = tan.cross(side).normalized(); sd = up.cross(tan).normalized()
        if i: s += (p - pts[i - 1]).length
        svals.append(s)
        rw, rh = prof(i / (n - 1))
        rings.append([bm.verts.new(p + sd * rw * math.cos(2 * math.pi * k / seg) + up * rh * math.sin(2 * math.pi * k / seg)) for k in range(seg)])
    uv_len = uv_len or svals[-1] or 1.0
    for i in range(n - 1):
        for k in range(seg):
            k1 = (k + 1) % seg
            quad(bm, uvl, (rings[i][k], rings[i][k1], rings[i + 1][k1], rings[i + 1][k]),
                 ((k / seg, svals[i] / uv_len), ((k + 1) / seg, svals[i] / uv_len), ((k + 1) / seg, svals[i + 1] / uv_len), (k / seg, svals[i + 1] / uv_len)))
    if caps:
        for ring, p in ((rings[0], pts[0]), (rings[-1], pts[-1])):
            c = bm.verts.new(sum((v.co for v in ring), Vector()) / seg)
            for k in range(seg):
                quad(bm, uvl, (ring[k], ring[(k + 1) % seg], c), ((0.5, 0.5),) * 3)




def box_uv(bm, uvl, k=2.0):
    for f in bm.faces:
        nrm = f.normal; ax = max(range(3), key=lambda i: abs(nrm[i]))
        for lp in f.loops:
            c = lp.vert.co; uv = [(c.y, c.z), (c.x, c.z), (c.x, c.y)][ax]
            lp[uvl].uv = (uv[0] * k, uv[1] * k)


# ------------------------------------------------------------------ the hull: one log, hollowed
bm, uvl = new_bm()
outer, inner = [], []
for s in SS:
    x = s * L2
    so, si = section(s), section(s, True)
    outer.append([bm.verts.new((x, y, z)) for y, z in so])
    inner.append([bm.verts.new((x, y, z)) for y, z in si])
    so_g = girth(so)
    outer[-1] = (outer[-1], so_g)
for i in range(NL - 1):
    (r0, g0), (r1, g1) = outer[i], outer[i + 1]
    u0, u1 = TS[i], TS[i + 1]
    for k in range(NA):
        port = k >= NA // 2                                    # each side keeps its own half of the texture
        def v_of(g, kk): return 2 * SIDE - SIDE * g[kk] / GM if port else SIDE * g[kk] / GM
        quad(bm, uvl, (r0[k], r1[k], r1[k + 1], r0[k + 1]), ((u0, v_of(g0, k)), (u1, v_of(g1, k)), (u1, v_of(g1, k + 1)), (u0, v_of(g0, k + 1))))
    i0, i1 = inner[i], inner[i + 1]
    for k in range(NA):
        quad(bm, uvl, (i0[k], i0[k + 1], i1[k + 1], i1[k]),
             ((u0, INNER_V + 0.07 * k / NA), (u0, INNER_V + 0.07 * (k + 1) / NA), (u1, INNER_V + 0.07 * (k + 1) / NA), (u1, INNER_V + 0.07 * k / NA)))
    for k in (0, NA):                                          # the rim along the top of each side
        quad(bm, uvl, (r0[k], i0[k], i1[k], r1[k]), ((u0, 0.004), (u0, 0.004), (u1, 0.004), (u1, 0.004)))
for idx in (0, NL - 1):                                        # close the two ends (the stems carry on above)
    r, _ = outer[idx]; ri = inner[idx]
    for k in range(NA):
        quad(bm, uvl, (r[k], r[k + 1], ri[k + 1], ri[k]), ((TS[idx], 0.004),) * 4)
obj("hull", bm, HULL)

# ------------------------------------------------------------------ gilded rails along both sheers
bm, uvl = new_bm()
for sgn in (-1, 1):
    pts = []
    for s in np.linspace(-0.975, 0.975, 120 if ULTRA else 60):
        w, top, _ = shape(s); pts.append((s * L2, sgn * (w + 0.004), top + 0.012))
    add_loft(bm, uvl, pts, lambda t: (0.024, 0.024), SEG, side=(0, 0, 1), uv_len=0.2)
obj("gunwales", bm, GILT)


# ------------------------------------------------------------------ the prow and the stern: the hull rises to fine points
# Khmer style: no carved head. The hull's own beak carries on up into a slender, upturned point painted like the hull, and the
# stern does the same. The naga is the painted boat itself: its eyes and scales are painted on the hull.
PROW = catmull([(L2 - 0.85, 0.34), (L2 - 0.30, 0.50), (L2 + 0.10, 0.62), (L2 + 0.50, 0.84), (L2 + 0.88, 1.12)], 10 if ULTRA else 6)
bm, uvl = new_bm()
add_loft(bm, uvl, xz(PROW), lambda t: (max(0.006, 0.05 * (1 - t) ** 0.8), max(0.008, 0.10 * (1 - t) ** 0.9)), CARVE, uv_len=None)
obj("bow_prow", bm, TIPS)

STERN = catmull([(-L2 + 0.65, 0.32), (-L2 + 0.05, 0.49), (-L2 - 0.35, 0.66), (-L2 - 0.75, 0.95), (-L2 - 1.02, 1.28)], 10 if ULTRA else 6)
bm, uvl = new_bm()
add_loft(bm, uvl, xz(STERN), lambda t: (max(0.006, 0.05 * (1 - t) ** 0.8), max(0.008, 0.10 * (1 - t) ** 0.9)), CARVE, uv_len=None)
obj("stern_tail", bm, TIPS)


def cloth_texture():
    """Three cloth colours side by side: red, saffron yellow, white (u picks the colour)."""
    cols = [(0.70, 0.05, 0.04), (0.95, 0.66, 0.08), (0.94, 0.92, 0.86)]
    rgb = np.zeros((16, 48, 3), np.float32)
    for i, c in enumerate(cols): rgb[:, i * 16:(i + 1) * 16] = c
    return save_image("cloths", rgb)


CLOTHS = mat("cloths", (0.7, 0.1, 0.05), 0.9, cloth_texture(), two_sided=True)


def cloths(name, at, n):
    """Cloths tied round the prow point, hanging down and a little back, as in photographs of the races."""
    bm, uvl = new_bm(); at = Vector(at); rng = np.random.default_rng(8)
    knot = bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=0.03)
    for v in knot["verts"]: v.co += at
    K = 8
    for s_ in range(n):
        col = (s_ % 3 + 0.5) / 3
        ang = 2 * math.pi * s_ / n + rng.uniform(-0.25, 0.25)
        Ln = rng.uniform(0.45, 0.70); wd = rng.uniform(0.05, 0.08)
        out = Vector((math.cos(ang) * 0.35, math.sin(ang) * 0.6, 0))
        wv = Vector((-math.sin(ang), math.cos(ang), 0)).normalized() * (wd / 2)
        row = []
        for k in range(K + 1):
            t = k / K
            p = at + Vector((-0.10 * t, 0, -Ln * t)) + out * (0.12 * t) + Vector((0, 0, 0.03 * math.sin(math.pi * t * 2 + s_)))
            row.append((bm.verts.new(p - wv * (1 - 0.3 * t)), bm.verts.new(p + wv * (1 - 0.3 * t))))
        for k in range(K):
            quad(bm, uvl, (row[k][0], row[k][1], row[k + 1][1], row[k + 1][0]), ((col, 0.5),) * 4)
    for v in knot["verts"]:
        for lp in v.link_loops: lp[uvl].uv = (0.17, 0.5)        # the knot is red
    return obj(name, bm, CLOTHS, recalc=False)


cloths("bow_cloths", (L2 + 0.42, 0.0, 0.79), 9 if ULTRA else 6)


# ------------------------------------------------------------------ seats: one thwart per pair of paddlers
def half_width_at(s, z):
    sec = section(s, True)
    for (y0, z0), (y1, z1) in zip(sec, sec[1:]):
        if (z0 - z) * (z1 - z) <= 0 and z0 != z1:
            return abs(y0 + (z - z0) * (y1 - y0) / (z1 - z0))
    return 0.2


ROWS = np.linspace(-10.0, 9.6, N_ROWS)
SEAT_Z = -0.20
bm, uvl = new_bm()
for x in ROWS:
    hw = half_width_at(x / L2, SEAT_Z) - 0.004
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.LocRotScale(Vector((x, 0, SEAT_Z)), None, Vector((0.16, 2 * hw, 0.035))))
bm.normal_update(); box_uv(bm, uvl)
obj("seats", bm, WOOD, smooth=False)

# ------------------------------------------------------------------ paddles: 60, at rest across the gunwales
PADDLE, BLADE = 1.55, 0.50
bm, uvl = new_bm()
for x in ROWS:
    for sgn in (-1, 1):
        xo = x + 0.05 * sgn
        w, top, _ = shape(xo / L2)
        handle = Vector((xo, -sgn * min(0.30, half_width_at(xo / L2, SEAT_Z) - 0.06), SEAT_Z + 0.035))
        rail = Vector((xo + 0.05, sgn * (w + 0.03), top + 0.04))
        d = (rail - handle).normalized()
        shaft_end = handle + d * (PADDLE - BLADE)
        across = Vector((1, 0, 0)) - d * d.x
        add_loft(bm, uvl, [handle + d * k * (PADDLE - BLADE + 0.02) for k in range(2)], lambda t: (0.016, 0.016), max(5, SEG - 1), side=across)
        add_loft(bm, uvl, [shaft_end + d * (BLADE * k / 5) for k in range(6)],
                 lambda t: (max(0.004, 0.072 * math.sin(math.pi * min(0.97, 0.10 + 0.95 * t)) ** 0.7), 0.007), BLADE_SEG, side=across)
box_uv(bm, uvl, 1.0)
obj("paddles", bm, WOOD)

# ------------------------------------------------------------------ export
os.makedirs(OUT, exist_ok=True)
path = os.path.join(OUT, f"{NAME}-{VER}-{TIER}.glb")
bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_yup=True, export_apply=True, export_image_format="JPEG")
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
print(f"BOAT {path} {os.path.getsize(path)} bytes, {tris} triangles, {len(bpy.data.objects)} parts", flush=True)
