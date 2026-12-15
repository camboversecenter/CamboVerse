"""kite.py — ខ្លែងអេក (khleng ek), the Khmer humming kite, built part by part with code in Blender.

  blender -b --factory-startup -P kite.py -- TIER OUTDIR [VERSION] [DESIGN]
      TIER     normal | ultra
      OUTDIR   writes OUTDIR/<name>-VERSION-TIER.glb and the textures it drew in OUTDIR/tex-<name>-TIER/
      VERSION  default v2
      DESIGN   plain (brown paper, id khleng_ek, name khleng-ek) or painted (festival colours, id khleng_ek_painted,
               name khleng-ek-painted); default plain

Shape: the festival khleng ek, read from photographs (outline and proportions only; nothing from a photo is used as
texture). A wide wing with upturned horn tips and rounded lobes; a short, wide neck; a broad-shouldered lower lobe
ending in two hooked curls; a long thin pointed tail; the ek (humming bow) low over the wing, wider than it. Sizes are
estimates: wingspan 1.9 m, height 2.0 m, ek 2.24 m (a mid-size festival kite; large ones pass 4 m).

Every part is its own named object (KI3D_<id>_<part>, the same scheme as camboverse-instruments: the ek makes it a
musical instrument too). Metres, +Z up, the kite's face toward -Y (glTF +Z), the frame behind it (+Y).
Textures are drawn by code here (numpy), no photo is traced or sampled. The painted design is drawn freely in the
spirit of Khmer ornament (lotus, scrolls, flame leaves); it copies no kite.
SPDX-License-Identifier: Apache-2.0 — CamboVerse Center"""
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
TIER = a[0] if a else "normal"
OUT = os.path.abspath(a[1] if len(a) > 1 else "out")
VER = a[2] if len(a) > 2 else "v2"
DESIGN = a[3] if len(a) > 3 else "plain"
assert TIER in ("normal", "ultra"), TIER
assert DESIGN in ("plain", "painted"), DESIGN
ID = "khleng_ek" if DESIGN == "plain" else "khleng_ek_painted"
NAME = ID.replace("_", "-")
ULTRA = TIER == "ultra"
TEX_N = 1024 if ULTRA else 512          # paper texture size
BAM_N = 512 if ULTRA else 256           # bamboo texture size
SEG = 10 if ULTRA else 6                # sides of every round stick
STEP = 0.012 if ULTRA else 0.025        # spacing of points along the outline (m)
CUTS = 3 if ULTRA else 2                # extra subdivisions of the paper, so it can bend smoothly
TEXDIR = os.path.join(OUT, f"tex-{NAME}-{TIER}")
os.makedirs(TEXDIR, exist_ok=True)

for c in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.images):
    for x in list(c):
        c.remove(x)
P = f"KI3D_{ID}_"

# ------------------------------------------------------------------ outline (right half, from the top centre down to
# the tail tip; x right, z up, z = 0 at the wing's top edge). Read from photos of festival kites, scaled to a 1.9 m
# wingspan. The marked points are corners (kept sharp): the wing's horn tips, the hooked curls, the tail tip.
HALF = [
    (0.000, 0.040), (0.100, 0.032), (0.230, 0.010), (0.450, 0.000), (0.640, -0.008), (0.760, -0.025), (0.850, -0.040),
    (0.935, -0.005, "corner"),                                   # horn tip of the wing, turned up and out (tassel)
    (0.900, -0.085), (0.885, -0.170), (0.905, -0.280), (0.905, -0.390), (0.865, -0.490), (0.785, -0.575),
    (0.665, -0.610),                                             # the wing lobe, bulging out below the horn
    (0.545, -0.590), (0.420, -0.545), (0.300, -0.510), (0.215, -0.500),
    (0.180, -0.530), (0.175, -0.600), (0.195, -0.648),           # the neck: short and wide
    (0.300, -0.665), (0.400, -0.700), (0.440, -0.780), (0.442, -0.880), (0.412, -0.960), (0.362, -1.020),  # lobe
    (0.372, -1.080), (0.408, -1.128), (0.445, -1.190, "corner"),  # the curl, hooking out and down (tassel)
    (0.385, -1.165), (0.300, -1.112), (0.200, -1.090), (0.120, -1.110), (0.080, -1.170),
    (0.058, -1.350), (0.040, -1.550), (0.024, -1.750), (0.000, -1.950, "corner"),  # the long thin tail
]
WING_X = 0.93
BEND = 0.16                    # the wings sweep back 16 cm at the tips (the kite is bowed, not flat)


def bend(x):
    """How far back (+y) the paper sits at a given x."""
    return BEND * (x / WING_X) ** 2


def catmull(pts, step):
    """Smooth open polyline through pts (sharp at the corner flags), resampled about every `step` metres."""
    out = []
    n = len(pts)
    for i in range(n - 1):
        p0 = Vector(pts[max(i - 1, 0)][:2]); p1 = Vector(pts[i][:2]); p2 = Vector(pts[i + 1][:2]); p3 = Vector(pts[min(i + 2, n - 1)][:2])
        if len(pts[i]) > 2: p0 = p1 - (p2 - p1)          # a corner: no tangent carried across it
        if len(pts[i + 1]) > 2: p3 = p2 + (p2 - p1)
        k = max(1, int((p2 - p1).length / step + 0.5))
        for j in range(k):
            t = j / k; t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(Vector(pts[-1][:2]))
    return [(v.x, v.y) for v in out]


RIGHT = catmull(HALF, STEP)
OUTLINE = RIGHT + [(-x, z) for x, z in reversed(RIGHT[1:-1])]   # closed loop, clockwise from the top centre
XMIN, XMAX, ZMIN, ZMAX = -1.06, 1.06, -2.00, 0.12                 # the paper's UV square (planar, front view)


def uv_of(x, z):
    return ((x - XMIN) / (XMAX - XMIN), (z - ZMIN) / (ZMAX - ZMIN))


def crossings(x, zlo, zhi):
    """z values where the right half of the outline crosses a vertical line at x, within [zlo, zhi]."""
    zs = []
    for (x0, z0), (x1, z1) in zip(RIGHT, RIGHT[1:]):
        if (x0 - x) * (x1 - x) <= 0 and x0 != x1:
            z = z0 + (z1 - z0) * (x - x0) / (x1 - x0)
            if zlo <= z <= zhi: zs.append(z)
    return zs


def across(z, xlo=0.0):
    """x where the right half of the outline crosses a horizontal line at z (the outer crossing)."""
    xs = []
    for (x0, z0), (x1, z1) in zip(RIGHT, RIGHT[1:]):
        if (z0 - z) * (z1 - z) <= 0 and z0 != z1:
            xs.append(x0 + (x1 - x0) * (z - z0) / (z1 - z0))
    return max(xs)


# Sticks of the frame, as front-view polylines (x, z); `y` is added from bend() and an offset behind the paper.
CORNERS = [i for i, p in enumerate(HALF) if len(p) > 2]
TOP_TIP, CURL = CORNERS[0], CORNERS[1]           # the wing tip and the curled tip in HALF
top_r = catmull(HALF[:TOP_TIP + 1], STEP)
RIBS_X = [0.30, 0.60]
LOBE_Z = -0.89
FRAME = {
    "spine": [(0.0, 0.06)] + [(0.0, z) for z in np.linspace(0.0, HALF[-1][1] + 0.04, 30)],
    "spar_top": [(-x, z) for x, z in reversed(top_r[1:])] + top_r,
    "spar_lobe": [(x, LOBE_Z) for x in np.linspace(-across(LOBE_Z) + 0.01, across(LOBE_Z) - 0.01, 12)],
}
for i, rx in enumerate(RIBS_X):
    for s, side in ((1, "r"), (-1, "l")):
        zs = crossings(rx, -0.65, 0.1)
        FRAME[f"rib{2 * i + (1 if s > 0 else 2)}"] = [(s * rx, z) for z in np.linspace(max(zs) - 0.008, min(zs) + 0.008, 10)]


# ------------------------------------------------------------------ textures drawn by code
def seg_dist(px, pz, poly, closed=False):
    """Distance (m) from every pixel to a polyline."""
    d = np.full(px.shape, 1e9, np.float32)
    pts = list(poly) + ([poly[0]] if closed else [])
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        dx, dz = x1 - x0, z1 - z0; L2 = dx * dx + dz * dz or 1e-12
        t = np.clip(((px - x0) * dx + (pz - z0) * dz) / L2, 0, 1)
        d = np.minimum(d, np.hypot(px - (x0 + t * dx), pz - (z0 + t * dz)))
    return d


def inside(px, pz, poly):
    res = np.zeros(px.shape, bool)
    for (x0, z0), (x1, z1) in zip(poly, poly[1:] + poly[:1]):
        cond = (z0 > pz) != (z1 > pz)
        xi = x0 + (pz - z0) * (x1 - x0) / ((z1 - z0) or 1e-12)
        res ^= cond & (px < xi)
    return res


def blur(a, r, axis):
    """Box blur of a 2D array along one axis (wraps)."""
    c = np.cumsum(np.concatenate([a.take(range(-r, 0), axis), a, a.take(range(r), axis)], axis), axis)
    n = a.shape[axis]
    hi = c.take(range(2 * r, 2 * r + n), axis); lo = c.take(range(0, n), axis)
    return (hi - lo) / (2 * r)


def noise(n, scale, rng, axis=None):
    """Smooth value noise: random field blurred to about `scale` pixels (along one axis only if given)."""
    a = rng.random((n, n)).astype(np.float32)
    for ax in ((0, 1) if axis is None else (axis,)):
        r = max(1, int(scale))
        a = blur(blur(a, r, ax), r, ax)
    a -= a.min(); a /= a.max() or 1
    return a


def save_image(name, rgb):
    n = rgb.shape[0]
    im = bpy.data.images.new(name, n, n, alpha=False)
    px = np.concatenate([np.clip(rgb, 0, 1), np.ones((n, n, 1), np.float32)], 2)
    im.pixels.foreach_set(px.astype(np.float32).ravel())
    path = os.path.join(TEXDIR, name + ".jpg")
    im.filepath_raw = path; im.file_format = "JPEG"; im.save()
    im.reload()
    return im


def paper_texture():
    """Brown kraft paper (the cement-bag paper used today), glued in sheets over the frame, edged with a simple red
    and black painted band. The sticks behind show through as darker lines, as they do against the sky."""
    n = TEX_N; rng = np.random.default_rng(7)
    v, u = np.mgrid[0:n, 0:n].astype(np.float32) + 0.5
    px = XMIN + u / n * (XMAX - XMIN); pz = ZMIN + v / n * (ZMAX - ZMIN)
    base = np.array([0.74, 0.52, 0.22], np.float32)
    blot = noise(n, n / 18, rng)[..., None]; fib = noise(n, n / 60, rng, axis=1)[..., None]
    grain = rng.random((n, n, 1)).astype(np.float32)
    rgb = base * (0.90 + 0.12 * blot) * (0.96 + 0.05 * fib) * (0.985 + 0.03 * grain)
    for zs in (-0.27, -0.66, -1.05, -1.48):                            # overlaps where paper sheets are glued
        rgb *= 1 - 0.07 * np.exp(-((pz - zs) / 0.006) ** 2)[..., None]
    sticks = np.full((n, n), 1e9, np.float32)
    for poly in FRAME.values():
        sticks = np.minimum(sticks, seg_dist(px, pz, poly))
    rgb *= (1 - 0.22 * np.exp(-(sticks / 0.006) ** 2))[..., None]      # the sticks behind, seen through the paper
    d = seg_dist(px, pz, OUTLINE, closed=True)
    ins = inside(px, pz, OUTLINE)
    d = np.where(ins, d, 0)
    rgb *= np.where(d < 0.012, 0.80, 1.0)[..., None]                   # paper folded over the outline stick
    paint = noise(n, n / 90, rng)[..., None]
    red = np.array([0.66, 0.09, 0.06], np.float32) * (0.85 + 0.2 * paint)
    blk = np.array([0.07, 0.05, 0.04], np.float32)
    band = ((d > 0.024) & (d < 0.033))[..., None]
    line = ((d > 0.040) & (d < 0.044))[..., None]
    rgb = np.where(band, red, rgb); rgb = np.where(line, blk, rgb)
    return save_image(f"paper_{n}", rgb.astype(np.float32))


class Canvas:
    """Antialiased drawing in kite coordinates (metres) on an n x n texture; each shape touches only its own box."""

    def __init__(self, n, rgb):
        self.n, self.rgb = n, rgb
        v, u = np.mgrid[0:n, 0:n].astype(np.float32) + 0.5
        self.px = XMIN + u / n * (XMAX - XMIN); self.pz = ZMIN + v / n * (ZMAX - ZMIN)
        self.pix = (XMAX - XMIN) / n

    def _box(self, pts, pad):
        xs = [p[0] for p in pts]; zs = [p[1] for p in pts]; n = self.n
        i0 = max(0, int((min(xs) - pad - XMIN) / (XMAX - XMIN) * n)); i1 = min(n, int((max(xs) + pad - XMIN) / (XMAX - XMIN) * n) + 2)
        j0 = max(0, int((min(zs) - pad - ZMIN) / (ZMAX - ZMIN) * n)); j1 = min(n, int((max(zs) + pad - ZMIN) / (ZMAX - ZMIN) * n) + 2)
        return np.s_[j0:j1, i0:i1]

    def _blend(self, sl, alpha, col):
        a = alpha[..., None]
        self.rgb[sl] = self.rgb[sl] * (1 - a) + np.asarray(col, np.float32) * a

    def fill(self, poly, col):
        poly = list(poly); sl = self._box(poly, 2 * self.pix)
        m = inside(self.px[sl], self.pz[sl], poly); d = seg_dist(self.px[sl], self.pz[sl], poly, closed=True)
        self._blend(sl, np.where(m, np.clip(d / self.pix + 0.5, 0, 1), np.clip(0.5 - d / self.pix, 0, 1)), col)

    def stroke(self, poly, w, col, closed=False):
        poly = list(poly); sl = self._box(poly, w + 2 * self.pix)
        d = seg_dist(self.px[sl], self.pz[sl], poly, closed)
        self._blend(sl, np.clip((w / 2 - d) / self.pix + 0.5, 0, 1), col)

    def disc(self, c, r, col):
        sl = self._box([c], r + 2 * self.pix)
        d = np.hypot(self.px[sl] - c[0], self.pz[sl] - c[1])
        self._blend(sl, np.clip((r - d) / self.pix + 0.5, 0, 1), col)


def spiral(c, r0, turns, sgn=1, a0=0.0, k=0.85, n=90):
    return [(c[0] + r0 * (1 - k * t) * math.cos(a0 + sgn * t * turns * 2 * math.pi),
             c[1] + r0 * (1 - k * t) * math.sin(a0 + sgn * t * turns * 2 * math.pi)) for t in (i / (n - 1) for i in range(n))]


def leaf(base, L, ang, w):
    """A pointed leaf / flame petal from `base`, `L` long, pointing at `ang` degrees, `w` half-wide."""
    a = math.radians(ang); dx, dz = math.cos(a), math.sin(a); nx, nz = -dz, dx
    ts = [i / 12 for i in range(13)]
    side1 = [(base[0] + dx * L * t + nx * w * math.sin(math.pi * t) * (1 - 0.35 * t), base[1] + dz * L * t + nz * w * math.sin(math.pi * t) * (1 - 0.35 * t)) for t in ts]
    side2 = [(base[0] + dx * L * t - nx * w * math.sin(math.pi * t) * (1 - 0.35 * t), base[1] + dz * L * t - nz * w * math.sin(math.pi * t) * (1 - 0.35 * t)) for t in reversed(ts)]
    return side1 + side2[1:-1]


def painted_texture():
    """The festival kite: painted all over. Drawn freely by code in the spirit of Khmer ornament, copying no kite: a
    green field, a lotus medallion at the heart of the wing and another on the lower lobe, gold scrolls (ក្បាច់) curling
    in the wing lobes and the lower lobe, flame leaves along the wing, chevrons on the neck and the tail, and a red,
    gold and black border."""
    n = TEX_N; rng = np.random.default_rng(5)
    GREEN, GOLD, RED = (0.09, 0.28, 0.18), (0.86, 0.64, 0.18), (0.64, 0.08, 0.05)
    BLACK, CREAM = (0.05, 0.04, 0.035), (0.93, 0.84, 0.62)
    rgb = np.empty((n, n, 3), np.float32); rgb[:] = GREEN
    cv = Canvas(n, rgb); px, pz = cv.px, cv.pz

    def outlined(poly, w, col):                       # a gold line with a black edge, as painted with a brush
        cv.stroke(poly, w * 1.6, BLACK); cv.stroke(poly, w, col)

    # Right-hand ornaments; the left side is their mirror image, as a painter keeps a kite symmetrical.
    scroll = spiral((0.67, -0.35), 0.17, 1.65, sgn=1, a0=math.radians(250))           # curls in the wing lobe
    stem = [(0.24, -0.40), (0.38, -0.445), (0.52, -0.46)] + [scroll[0]]
    fan = [leaf((0.50, -0.455), 0.08, 100 + 32 * j, 0.020) for j in range(4)]           # leaves where stem meets scroll
    flames = [leaf((x, -0.150), 0.105, 70, 0.028) for x in np.arange(0.20, 0.80, 0.085)]  # flame leaves on the wing
    small = spiral((0.29, -0.93), 0.085, 1.3, sgn=-1, a0=math.radians(-60))            # scrolls on the lower lobe
    for m in (1, -1):
        mir = lambda pts: [(m * x, z) for x, z in pts]
        outlined(mir(scroll), 0.020, GOLD); outlined(mir(stem), 0.016, GOLD); outlined(mir(small), 0.014, GOLD)
        for lf in fan + flames:
            cv.fill(mir(lf), GOLD); cv.stroke(mir(lf), 0.004, BLACK, closed=True)
        cv.stroke(mir([(0.16, -0.165), (0.86, -0.165)]), 0.010, RED)
    # the lotus medallion at the heart of the wing
    for r, col in ((0.155, BLACK), (0.140, RED), (0.125, BLACK)):
        cv.disc((0.0, -0.27), r, col)
    for j in range(12):
        lf = leaf((0.0, -0.27), 0.115, 90 + 30 * j, 0.030)
        cv.fill(lf, GOLD); cv.stroke(lf, 0.004, BLACK, closed=True)
    cv.disc((0.0, -0.27), 0.040, RED); cv.disc((0.0, -0.27), 0.022, GOLD)
    # the neck: chevrons
    for k, z in enumerate((-0.54, -0.585, -0.63)):
        cv.stroke([(-0.13, z + 0.03), (0.0, z), (0.13, z + 0.03)], 0.014, GOLD if k % 2 == 0 else RED)
    # the lower lobe's lotus, red on cream
    cv.disc((0.0, -0.86), 0.115, BLACK); cv.disc((0.0, -0.86), 0.102, CREAM)
    for j in range(8):
        lf = leaf((0.0, -0.86), 0.085, 90 + 45 * j, 0.026)
        cv.fill(lf, RED); cv.stroke(lf, 0.003, BLACK, closed=True)
    cv.disc((0.0, -0.86), 0.026, GOLD)
    # the tail: chevrons, gold and red in turn
    for k, z in enumerate(np.arange(-1.16, -1.90, -0.065)):
        cv.stroke([(-0.09, z + 0.035), (0.0, z), (0.09, z + 0.035)], 0.016, GOLD if k % 2 == 0 else RED)

    rgb *= (0.92 + 0.10 * noise(n, n / 70, rng))[..., None]            # brushed paint on paper
    sticks = np.full((n, n), 1e9, np.float32)
    for poly in FRAME.values():
        sticks = np.minimum(sticks, seg_dist(px, pz, poly))
    rgb *= (1 - 0.10 * np.exp(-(sticks / 0.006) ** 2))[..., None]      # paint is denser, the sticks show less
    d = seg_dist(px, pz, OUTLINE, closed=True)
    d = np.where(inside(px, pz, OUTLINE), d, 0)
    for lo, hi, col in ((0.0, 0.012, (0.30, 0.20, 0.10)), (0.012, 0.032, RED), (0.032, 0.046, GOLD), (0.046, 0.052, BLACK)):
        rgb = np.where(((d >= lo) & (d < hi))[..., None], np.asarray(col, np.float32) * (0.93 + 0.07 * rng.random((n, n, 1))), rgb)
    return save_image(f"painted_{n}", rgb.astype(np.float32))


def bamboo_texture():
    """Split bamboo: straw-coloured, fine streaks along the stick, faint nodes (v runs along the stick, 0.5 m a tile)."""
    n = BAM_N; rng = np.random.default_rng(11)
    v, u = np.mgrid[0:n, 0:n].astype(np.float32) / n
    streak = noise(n, max(1, n / 128), rng, axis=0)                    # varies around the stick, smooth along it
    base = np.array([0.80, 0.64, 0.36], np.float32)
    rgb = base * (0.86 + 0.16 * streak[..., None])
    for c in (0.25, 0.75):                                             # nodes every 25 cm
        rgb *= (1 - 0.28 * np.exp(-((v - c) / 0.012) ** 2))[..., None]
    return save_image(f"bamboo_{n}", rgb.astype(np.float32))


# ------------------------------------------------------------------ materials
def mat(name, rgb, rough=0.6, image=None, two_sided=False):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    if image is not None:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = image
        nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    m.use_backface_culling = not two_sided
    return m


if DESIGN == "plain":
    PAPER = mat("paper_kraft", (0.72, 0.53, 0.27), 0.85, paper_texture(), two_sided=True)
else:
    PAPER = mat("paper_painted", (0.30, 0.35, 0.20), 0.8, painted_texture(), two_sided=True)
BAMBOO = mat("bamboo", (0.80, 0.64, 0.36), 0.55, bamboo_texture())
RATTAN = mat("rattan_strip", (0.78, 0.63, 0.40), 0.45)
CLOTH = mat("red_cloth", (0.62, 0.04, 0.03), 0.9, two_sided=True)
CORD = mat("cotton_cord", (0.86, 0.83, 0.75), 0.9)


def obj(name, bm, m, smooth=True):
    me = bpy.data.meshes.new(P + name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = smooth
    o = bpy.data.objects.new(P + name, me); bpy.context.collection.objects.link(o)
    me.materials.append(m)
    return o


def tube(name, pts, r, m, seg=SEG, uv_len=0.5, closed=False, rfun=None):
    """A round stick along 3D points (parallel-transport frames). rfun(t) scales the radius along the stick."""
    pts = [Vector(p) for p in pts]
    if closed: pts = pts + [pts[0]]
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
    tangents = []
    for i in range(len(pts)):
        a_ = pts[max(i - 1, 0)]; b_ = pts[min(i + 1, len(pts) - 1)]
        if closed and i in (0, len(pts) - 1): a_, b_ = pts[-2], pts[1]
        tangents.append((b_ - a_).normalized())
    ref = Vector((0, 1, 0)) if abs(tangents[0].y) < 0.9 else Vector((1, 0, 0))
    nrm = tangents[0].cross(ref).normalized()
    rings, s, svals = [], 0.0, []
    for i, (p, t) in enumerate(zip(pts, tangents)):
        if i: s += (p - pts[i - 1]).length
        svals.append(s)
        nrm = (nrm - t * nrm.dot(t)).normalized(); bi = t.cross(nrm)
        rr = r * (rfun(i / (len(pts) - 1)) if rfun else 1)
        rings.append([bm.verts.new(p + (nrm * math.cos(2 * math.pi * k / seg) + bi * math.sin(2 * math.pi * k / seg)) * rr) for k in range(seg)])
    for i in range(len(rings) - 1):
        for k in range(seg):
            f = bm.faces.new((rings[i][k], rings[i][(k + 1) % seg], rings[i + 1][(k + 1) % seg], rings[i + 1][k]))
            for lp, (uu, vv) in zip(f.loops, ((k / seg, svals[i]), ((k + 1) / seg, svals[i]), ((k + 1) / seg, svals[i + 1]), (k / seg, svals[i + 1]))):
                lp[uvl].uv = (uu, vv / uv_len)
    if not closed:
        for ring in (rings[0], rings[-1]):
            c = bm.faces.new(ring if ring is rings[-1] else list(reversed(ring)))
            for lp in c.loops: lp[uvl].uv = (0.5, 0.5)
    return obj(name, bm, m)


def on_kite(poly, behind):
    """Front-view points onto the bent kite surface, `behind` metres behind the paper."""
    return [(x, bend(x) + behind, z) for x, z in poly]


def resample(poly, step):
    out = [Vector(poly[0])]
    for i, p in enumerate(poly[1:], 1):
        p = Vector(p)
        if (p - out[-1]).length >= step or i == len(poly) - 1: out.append(p)
    return [tuple(v) for v in out]


# ------------------------------------------------------------------ the paper cover
bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
vs = [bm.verts.new((x, 0.0, z)) for x, z in OUTLINE]
es = [bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=es)
bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=CUTS, use_grid_fill=True)
bmesh.ops.triangulate(bm, faces=list(bm.faces))
for v in bm.verts: v.co.y = bend(v.co.x)
bm.normal_update()
for f in bm.faces:
    if f.normal.y > 0: f.normal_flip()                       # the painted face looks toward -Y (the viewer)
    for lp in f.loops: lp[uvl].uv = uv_of(lp.vert.co.x, lp.vert.co.z)
obj("cover", bm, PAPER)

# ------------------------------------------------------------------ the bamboo frame (behind the paper)
R_SPINE, R_SPAR, R_RIB, R_EDGE = 0.007, 0.006, 0.004, 0.0035
tube("spine", on_kite(FRAME["spine"], 0.011), R_SPINE, BAMBOO, rfun=lambda t: 1 - 0.35 * t)
tube("spar_top", on_kite(FRAME["spar_top"], 0.009), R_SPAR, BAMBOO, rfun=lambda t: 0.75 + 0.25 * math.sin(math.pi * t))
tube("spar_lobe", on_kite(FRAME["spar_lobe"], 0.009), R_RIB, BAMBOO)
for k in sorted(k for k in FRAME if k.startswith("rib")):
    tube(k, on_kite(FRAME[k], 0.006), R_RIB, BAMBOO)
tube("rib_outline", on_kite(resample(OUTLINE, STEP * 1.5), 0.004), R_EDGE, BAMBOO, closed=True)

# ------------------------------------------------------------------ the ek: a bamboo bow with a rattan strip, on a post
EK_HALF, EK_END_Z, EK_MID_Z = 1.12, 0.055, 0.115            # 2.24 m, low over the wing, wider than it
ek_pts = [(x, 0.0, EK_END_Z + (EK_MID_Z - EK_END_Z) * (1 - (x / EK_HALF) ** 2)) for x in np.linspace(-EK_HALF, EK_HALF, 41 if ULTRA else 25)]
tube("ek_bow", ek_pts, 0.009, BAMBOO, rfun=lambda t: 0.55 + 0.45 * math.sin(math.pi * t))
tube("ek_string", [(-EK_HALF + 0.012, -0.004, EK_END_Z), (EK_HALF - 0.012, -0.004, EK_END_Z)], 0.0016, RATTAN, seg=max(4, SEG - 2))
tube("ek_post", [(0.0, 0.011, 0.04), (0.0, 0.006, EK_MID_Z - 0.006)], 0.0055, BAMBOO)
for i, s in enumerate((1, -1), 1):                            # cords tying the bow down to the wing's top spar
    xb = s * 0.50
    tube(f"ek_tie{i}", [(xb, bend(xb) + 0.009, -0.0), (xb, 0.002, EK_END_Z + (EK_MID_Z - EK_END_Z) * (1 - (xb / EK_HALF) ** 2) - 0.006)], 0.0015, CORD, seg=4)

# ------------------------------------------------------------------ red tassels at the wing tips and the curled tips
def tassel(name, at, direction, length, strands):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
    at = Vector(at); d = Vector(direction).normalized()
    side = d.cross(Vector((0, 1, 0))).normalized(); deep = d.cross(side).normalized()
    rng = np.random.default_rng(len(name))
    knot = bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=0.016)
    for v in knot["verts"]: v.co += at
    W, K = 0.011, 6
    for s in range(strands):
        ang = 2 * math.pi * s / strands + rng.uniform(-0.2, 0.2)
        spread = (side * math.cos(ang) + deep * math.sin(ang)) * rng.uniform(0.10, 0.22)
        L = length * rng.uniform(0.85, 1.05)
        axis = (d + spread).normalized(); wv = (side * -math.sin(ang) + deep * math.cos(ang)) * (W / 2)
        row = []
        for k in range(K + 1):
            t = k / K
            p = at + axis * (L * t) + Vector((0, 0, -0.05 * t * t))   # a little sag toward the ground
            row.append((bm.verts.new(p - wv), bm.verts.new(p + wv)))
        for k in range(K):
            f = bm.faces.new((row[k][0], row[k][1], row[k + 1][1], row[k + 1][0]))
            for lp, uvv in zip(f.loops, ((0, k / K), (1, k / K), (1, (k + 1) / K), (0, (k + 1) / K))): lp[uvl].uv = uvv
    return obj(name, bm, CLOTH)


N_STR = 12 if ULTRA else 8
wx, wz = HALF[TOP_TIP][:2]
cx, cz = HALF[CURL][:2]
tassel("tassel1", (wx + 0.01, bend(wx), wz), (0.75, 0, -0.65), 0.20, N_STR)
tassel("tassel2", (-wx - 0.01, bend(wx), wz), (-0.75, 0, -0.65), 0.20, N_STR)
tassel("tassel3", (cx, bend(cx), cz - 0.01), (0.35, 0, -1), 0.22, N_STR)
tassel("tassel4", (-cx, bend(cx), cz - 0.01), (-0.35, 0, -1), 0.22, N_STR)

# ------------------------------------------------------------------ bridle on the face, with the towing ring
TOW = (0.0, -0.55, -0.50)
tube("bridle", [(0.0, -0.002, -0.14), TOW, (0.0, -0.002, -0.95)], 0.0013, CORD, seg=4)
bm = bmesh.new(); ring = bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=0.009)
for v in ring["verts"]: v.co += Vector(TOW)
obj("bridle_ring", bm, CORD)

# ------------------------------------------------------------------ export
path = os.path.join(OUT, f"{NAME}-{VER}-{TIER}.glb")
bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_yup=True, export_apply=True, export_image_format="JPEG")
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
print(f"KITE {path} {os.path.getsize(path)} bytes, {tris} triangles, {len(bpy.data.objects)} parts", flush=True)
