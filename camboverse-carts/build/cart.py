"""cart.py — រទេះគោ (rotes ko), the Khmer ox cart, built part by part with code in Blender.

  blender -b --factory-startup -P cart.py -- TIER OUTDIR [VERSION] [DESIGN]
      TIER     normal | ultra
      OUTDIR   writes OUTDIR/<name>-VERSION-TIER.glb and the textures it drew in OUTDIR/tex-<name>-TIER/
      VERSION  default v1
      DESIGN   classic (oiled hardwood, carved, iron tyres; id rotes_ko, name rotes-ko) or painted (festival colours;
               id rotes_ko_painted, name rotes-ko-painted); default classic

From written sources: two-wheeled; about 4 m long and 1.73 m wide; two wooden wheels of 16 spokes, 1.24 m across; built
of the best hardwoods; a Khmer design carved on the crosspiece of the shaft; the same carts are carved on the walls of
the Bayon and Banteay Chhmar. The usual form (general knowledge, not yet checked against photographs): a long, narrow bed between tall wheels; two long poles
that carry the bed and run forward, closing together to make the shaft, their ends turned up; a yoke across the shaft
tip with pegs that hang either side of each ox's neck; low slatted sides.
Chosen or estimated: the bed, rails and shaft dimensions, the yoke, the prop under the shaft (the cart unyoked), the
carved and painted patterns (designed here; they copy no cart), and the cloths on the painted cart.

Every part is its own named object (KI3D_rotes_ko_<part>, the scheme of camboverse-instruments). Metres, +Z up, the
shaft toward +X, the right side toward -Y (glTF +Z, toward the viewer); the ground is at z = 0.
Textures are drawn by code here (numpy); no photo is traced or sampled.
SPDX-License-Identifier: Apache-2.0 — CamboVerse Center"""
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
TIER = a[0] if a else "normal"
OUT = os.path.abspath(a[1] if len(a) > 1 else "out")
VER = a[2] if len(a) > 2 else "v1"
DESIGN = a[3] if len(a) > 3 else "classic"
PAINTED = DESIGN == "painted"
ID = "rotes_ko_painted" if PAINTED else "rotes_ko"
NAME = ID.replace("_", "-")
ULTRA = TIER == "ultra"
WOOD_PX = 512 if ULTRA else 256
BOARD_PX = 2048 if ULTRA else 1024              # the carved boards: pixels along their length
RIM_N = 96 if ULTRA else 48                     # sides of the wheel rims and tyres
SEG = 10 if ULTRA else 6                        # sides of round sticks
HUB_SEG = 24 if ULTRA else 14
TEXDIR = os.path.join(OUT, f"tex-{NAME}-{TIER}")
os.makedirs(TEXDIR, exist_ok=True)

for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for m in list(bpy.data.meshes): bpy.data.meshes.remove(m)
P = f"KI3D_{ID}_"

# ------------------------------------------------------------------ the main sizes
WHEEL_R = 0.62                   # 1.24 m across (sources)
SPOKES = 16                      # (sources)
AX_X, AX_Z = -0.10, WHEEL_R      # the axle, a little behind the middle of the bed
WHEEL_Y = 0.70                   # centre plane of each wheel; with the hubs the cart is 1.74 m wide (sources: 1.73)
HUB_HALF = 0.15
REAR, BED_FRONT = -1.12, 0.95    # the bed; with the shaft the cart is 4.0 m long (sources: 4 m)
BEAM_Y, BEAM_Z = 0.46, 0.76      # the two long poles under the bed
BEAM_W, BEAM_H = 0.036, 0.05     # their half-width and half-height
DECK_Z = BEAM_Z + BEAM_H         # top of the beams = underside of the deck
RAIL_Z = 1.10
YOKE_X = 2.56


# ------------------------------------------------------------------ helpers shared with camboverse-boats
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


# ------------------------------------------------------------------ textures drawn by code
GOLD_C = np.array([0.86, 0.62, 0.19], np.float32)
RED_C = np.array([0.66, 0.08, 0.05], np.float32)
GREEN_C = np.array([0.07, 0.36, 0.20], np.float32)
CREAM_C = np.array([0.95, 0.90, 0.76], np.float32)
TEAK = np.array([0.50, 0.32, 0.17], np.float32)


def wood_texture(name, col, seed):
    """Grain runs along v (down the image), which is along every beam and stick (their v follows their length)."""
    n = WOOD_PX; rng = np.random.default_rng(seed)
    g = 0.65 * noise((n, n), n // 24, rng, axis=0) + 0.35 * noise((n, n), 2, rng)
    rgb = np.asarray(col, np.float32) * (0.78 + 0.32 * g[..., None])
    return save_image(f"{name}_{n}", rgb.astype(np.float32))


class Canvas:
    """Antialiased drawing on a flat board: x along it (m), y up it (m), image row 0 at the bottom (v = 0)."""

    def __init__(self, LW, LH, w):
        self.LW, self.LH = LW, LH
        h = max(8, int(round(w * LH / LW)))
        r, c = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
        self.X = c / w * LW; self.Y = r / h * LH
        self.pix = LW / w
        self.a = np.zeros((h, w), np.float32)      # coverage of the pattern

    def put(self, alpha): self.a = np.maximum(self.a, alpha)

    def stroke(self, poly, w, closed=False):
        self.put(np.clip((w / 2 - seg_dist(self.X, self.Y, poly, closed)) / self.pix + 0.5, 0, 1))

    def fill(self, poly):
        m = inside(self.X, self.Y, poly); d = seg_dist(self.X, self.Y, poly, closed=True)
        return np.where(m, np.clip(d / self.pix + 0.5, 0, 1), np.clip(0.5 - d / self.pix, 0, 1))

    def disc(self, c, r):
        return np.clip((r - np.hypot(self.X - c[0], self.Y - c[1])) / self.pix + 0.5, 0, 1)


def petal(c, ang, r0, r1, wd):
    """A pointed leaf shape from radius r0 to r1 along the angle `ang`."""
    ca, sa = math.cos(ang), math.sin(ang)
    out = []
    left = [(r0 + (r1 - r0) * t, wd * math.sin(math.pi * t) ** 0.8 * (1 - 0.35 * t)) for t in np.linspace(0, 1, 10)]
    right = [(r, -w) for r, w in left[::-1]][1:-1]
    for r, w in left + right:
        out.append((c[0] + r * ca - w * sa, c[1] + r * sa + w * ca))
    return out


def scroll(cv, x0, x1, mid, amp, lam, w, curl):
    """A running Khmer scroll (kbach): a wavy stem with a curl and a leaf at every crest and trough."""
    sel = (cv.X >= x0) & (cv.X <= x1)
    yc = mid + amp * np.sin(2 * np.pi * (cv.X - x0) / lam)
    cv.put(np.clip((w / 2 - np.abs(cv.Y - yc)) / cv.pix + 0.5, 0, 1) * sel)
    k = 0
    while x0 + lam / 4 + k * lam / 2 < x1 - lam * 0.3:
        xc = x0 + lam / 4 + k * lam / 2
        sg = 1 if k % 2 == 0 else -1                         # crest: the curl hangs below the stem; trough: above
        c = (xc + lam * 0.16, mid - sg * amp * 0.05)
        cv.stroke([(c[0] + curl * (1 - 0.8 * t) * math.cos(math.pi + sg * t * 2.6 * math.pi),
                    c[1] + curl * (1 - 0.8 * t) * math.sin(math.pi + sg * t * 2.6 * math.pi)) for t in np.linspace(0, 1, 40)], w * 0.9)
        cv.put(cv.fill(petal((xc - lam * 0.02, mid + sg * amp), sg * math.radians(70), 0.0, amp * 1.1, amp * 0.28)))
        k += 1


def medallion(cv, c, r, w):
    """A lotus: two rings, eight petals and a centre."""
    for rr in (r, r * 0.8):
        cv.stroke([(c[0] + rr * math.cos(t), c[1] + rr * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 73)], w)
    for j in range(8):
        cv.stroke(petal(c, j * math.pi / 4 + math.pi / 8, r * 0.22, r * 0.74, r * 0.17), w * 0.8, closed=True)
    cv.put(cv.disc(c, r * 0.16))


def compose(cv, ground, design_fills=()):
    """Classic: the pattern is cut into the wood (dark in the cut, a light edge where the light catches it).
    Painted: the ground colour, the fills, then the pattern in gold on top."""
    rng = np.random.default_rng(11)
    h, w = cv.a.shape
    if not PAINTED:
        g = 0.65 * noise((h, w), max(2, w // 60), rng, axis=1) + 0.35 * noise((h, w), 2, rng)
        base = TEAK * (0.80 + 0.30 * g[..., None])
        m = cv.a
        sh = np.roll(np.roll(m, -2, 0), 2, 1)                # the pattern moved down and right
        rgb = base * (1 - 0.58 * m)[..., None]
        rgb *= (1 + 0.40 * np.clip(sh - m, 0, 1))[..., None]
        return rgb
    rgb = np.empty((h, w, 3), np.float32); rgb[:] = ground
    for alpha, col in design_fills:
        rgb = rgb * (1 - alpha[..., None]) + np.asarray(col, np.float32) * alpha[..., None]
    rgb = rgb * (1 - cv.a[..., None]) + GOLD_C * cv.a[..., None]
    return rgb * (0.95 + 0.08 * noise((h, w), 3, rng)[..., None])


CROSS_W, CROSS_H = 0.88, 0.22                     # the carved crosspiece at the front of the bed
SIDE_W, SIDE_H = BED_FRONT - REAR, 0.14           # the boards along each side of the bed


def cross_texture():
    cv = Canvas(CROSS_W, CROSS_H, BOARD_PX)
    LW, LH = CROSS_W, CROSS_H
    for ins, w in ((0.012, 0.006), (0.024, 0.003)):
        cv.stroke([(ins, ins), (LW - ins, ins), (LW - ins, LH - ins), (ins, LH - ins)], w, closed=True)
    c, r = (LW / 2, LH / 2), 0.074
    medallion(cv, c, r, 0.005)
    scroll(cv, 0.036, c[0] - r - 0.012, LH / 2, LH * 0.15, 0.115, 0.005, 0.017)
    scroll(cv, c[0] + r + 0.012, LW - 0.036, LH / 2, LH * 0.15, 0.115, 0.005, 0.017)
    fills = [(cv.disc(c, r * 0.8), CREAM_C), (cv.disc(c, r * 0.55), GREEN_C)] if PAINTED else []
    return save_image(f"crosspiece_{BOARD_PX}", compose(cv, RED_C, fills).astype(np.float32))


def side_texture():
    cv = Canvas(SIDE_W, SIDE_H, BOARD_PX)
    LW, LH = SIDE_W, SIDE_H
    for y in (0.014, LH - 0.014):
        cv.stroke([(0.0, y), (LW, y)], 0.004)
    fills = []
    xs = np.arange(0.13, LW - 0.05, 0.26)
    for x in xs:                                          # four-petal flowers
        c = (x, LH / 2)
        for j in range(4):
            pt = petal(c, j * math.pi / 2 + math.pi / 4, 0.006, 0.040, 0.014)
            cv.stroke(pt, 0.003, closed=True)
            if PAINTED: fills.append((cv.fill(pt), RED_C))
        cv.put(cv.disc(c, 0.009))
    for x0, x1 in zip(xs, xs[1:]):                        # a zigzag between the flowers
        n = 6; xx = np.linspace(x0 + 0.055, x1 - 0.055, n * 2 + 1)
        cv.stroke([(x, LH / 2 + (0.016 if i % 2 else -0.016)) for i, x in enumerate(xx)], 0.003)
    if PAINTED:                                           # a green field between red edges
        fills.insert(0, (np.clip((LH / 2 - 0.022 - np.abs(cv.Y - LH / 2)) / cv.pix + 0.5, 0, 1), GREEN_C))
    return save_image(f"sides_{BOARD_PX}", compose(cv, RED_C, fills).astype(np.float32))


# ------------------------------------------------------------------ materials
def mat(name, rgb, rough=0.6, image=None, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if image is not None:
        t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = image
        m.node_tree.links.new(t.outputs["Color"], b.inputs["Base Color"])
    return m


WOOD = mat("wood", TEAK, 0.62, wood_texture("wood", TEAK, 3))
WHEEL_WOOD = mat("wheel_wood", (0.38, 0.25, 0.15), 0.7, wood_texture("wheel_wood", (0.38, 0.25, 0.15), 4))
DECK_WOOD = mat("deck_wood", (0.56, 0.41, 0.26), 0.7, wood_texture("deck_wood", (0.56, 0.41, 0.26), 5))
IRON = mat("iron", (0.10, 0.10, 0.11), 0.45, metal=0.8)
CROSS = mat("crosspiece", TEAK, 0.55, cross_texture())
SIDES = mat("side_boards", TEAK, 0.55, side_texture())
lin = lambda c: tuple(float(v) ** 2.2 for v in c)      # the colours above are display (sRGB) values, as in the textures
if PAINTED:
    FRAME = mat("paint_red", lin(RED_C), 0.45)
    WHEEL = mat("paint_red_wheel", lin(RED_C * 0.92), 0.5)
    RAILS = mat("paint_green", lin(GREEN_C), 0.45)
    HUB = mat("gilt", lin(GOLD_C), 0.35, metal=0.3)
    YOKE = FRAME
else:
    FRAME, WHEEL, RAILS, HUB, YOKE = WOOD, WHEEL_WOOD, WOOD, WHEEL_WOOD, WOOD


# ------------------------------------------------------------------ mesh helpers
def new_bm():
    bm = bmesh.new(); return bm, bm.loops.layers.uv.new()


def obj(name, bm, m, smooth=True):
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    for f in bm.faces: f.smooth = smooth
    me = bpy.data.meshes.new(P + name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(P + name, me); bpy.context.collection.objects.link(o)
    me.materials.append(m)
    return o


def quad(bm, uvl, vs, uvs):
    f = bm.faces.new(vs)
    for lp, uv in zip(f.loops, uvs): lp[uvl].uv = uv
    return f


def loft(bm, uvl, pts, prof, seg=SEG, side=(0, 1, 0), uv_len=0.5, box=False):
    """A closed body along a path, its section `prof(t)` = (half-width along `side`, half-height) at each point: an
    ellipse of `seg` sides, or a rectangle when `box`. v runs along the path, one unit every `uv_len` metres."""
    pts = [Vector(p) for p in pts]; n = len(pts)
    side = Vector(side).normalized()
    corners = [(1, 1), (-1, 1), (-1, -1), (1, -1)] if box else \
        [(math.cos(2 * math.pi * k / seg), math.sin(2 * math.pi * k / seg)) for k in range(seg)]
    rings, svals, s = [], [], 0.0
    for i, p in enumerate(pts):
        tan = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        up = tan.cross(side).normalized(); sd = up.cross(tan).normalized()
        if i: s += (p - pts[i - 1]).length
        svals.append(s)
        rw, rh = prof(i / (n - 1))
        rings.append([bm.verts.new(p + sd * rw * cx + up * rh * cy) for cx, cy in corners])
    m = len(corners)
    for i in range(n - 1):
        v0, v1 = svals[i] / uv_len, svals[i + 1] / uv_len
        for k in range(m):
            k1 = (k + 1) % m
            quad(bm, uvl, (rings[i][k], rings[i][k1], rings[i + 1][k1], rings[i + 1][k]),
                 ((k / m, v0), ((k + 1) / m, v0), ((k + 1) / m, v1), (k / m, v1)))
    for ring, v in ((rings[0], 0.0), (rings[-1], svals[-1] / uv_len)):
        c = bm.verts.new(sum((vv.co for vv in ring), Vector()) / m)
        for k in range(m):
            quad(bm, uvl, (ring[k], ring[(k + 1) % m], c), ((k / m, v), ((k + 1) / m, v), (0.5, v)))


def board(bm, uvl, c, right, n, LW, LH, th):
    """A flat board standing upright: its face toward `n` shows the whole texture, read left to right along `right`;
    the back shows it from behind; the edges take the texture's corner."""
    c, right, n, up = Vector(c), Vector(right), Vector(n), Vector((0, 0, 1))
    V = lambda sr, su, sn: bm.verts.new(c + right * (sr * LW / 2) + up * (su * LH / 2) + n * (sn * th / 2))
    f = [V(-1, -1, 1), V(1, -1, 1), V(1, 1, 1), V(-1, 1, 1)]
    b = [V(-1, -1, -1), V(1, -1, -1), V(1, 1, -1), V(-1, 1, -1)]
    quad(bm, uvl, f, ((0, 0), (1, 0), (1, 1), (0, 1)))
    quad(bm, uvl, [b[1], b[0], b[3], b[2]], ((0, 0), (1, 0), (1, 1), (0, 1)))
    for i in range(4):
        j = (i + 1) % 4
        quad(bm, uvl, [f[i], b[i], b[j], f[j]], ((0.003, 0.03),) * 4)


# ------------------------------------------------------------------ wheels: 16 spokes, a rim of felloes, an iron tyre
def ring(bm, uvl, cy, r0, r1, wd, uv_rep):
    """A ring of rectangular section round the axle; v runs round it."""
    prof = [(r0, -wd / 2), (r1, -wd / 2), (r1, wd / 2), (r0, wd / 2)]
    rs = []
    for i in range(RIM_N):
        t = 2 * math.pi * i / RIM_N
        rs.append([bm.verts.new((AX_X + r * math.cos(t), cy + dy, AX_Z + r * math.sin(t))) for r, dy in prof])
    for i in range(RIM_N):
        p, q = rs[i], rs[(i + 1) % RIM_N]
        v0, v1 = i / RIM_N * uv_rep, (i + 1) / RIM_N * uv_rep
        for k in range(4):
            k1 = (k + 1) % 4
            quad(bm, uvl, (p[k], q[k], q[k1], p[k1]), ((k / 4, v0), (k / 4, v1), ((k + 1) / 4, v1), ((k + 1) / 4, v0)))


RIM_IN, RIM_OUT, TYRE = 0.505, 0.600, 0.020
HUB_R = 0.105
bm, uvl = new_bm()
for sgn in (-1, 1):
    cy = sgn * WHEEL_Y
    ring(bm, uvl, cy, RIM_IN, RIM_OUT, 0.072, 8)
    for k in range(SPOKES):
        t = 2 * math.pi * (k + 0.5) / SPOKES
        d = Vector((math.cos(t), 0, math.sin(t)))
        c = Vector((AX_X, cy, AX_Z))
        loft(bm, uvl, [c + d * (HUB_R * 0.85), c + d * (RIM_IN + 0.02)], lambda u: (0.021 - 0.004 * u, 0.016 - 0.003 * u), max(5, SEG - 1))
obj("wheels", bm, WHEEL)

bm, uvl = new_bm()
for sgn in (-1, 1):
    ring(bm, uvl, sgn * WHEEL_Y, RIM_OUT, RIM_OUT + TYRE, 0.066, 8)
obj("tyres", bm, IRON, smooth=False)

bm, uvl = new_bm()
for sgn in (-1, 1):
    cy = sgn * WHEEL_Y
    pts = [(AX_X, cy - HUB_HALF + 2 * HUB_HALF * k / 8, AX_Z) for k in range(9)]
    loft(bm, uvl, pts, lambda u: (0.072 + (HUB_R - 0.072) * math.sin(math.pi * u) ** 0.6,) * 2, HUB_SEG, side=(1, 0, 0), uv_len=0.3)
obj("hubs", bm, HUB)

# ------------------------------------------------------------------ the axle, its pins and the blocks that carry the bed
bm, uvl = new_bm()
loft(bm, uvl, [(AX_X, -(WHEEL_Y + HUB_HALF + 0.03), AX_Z), (AX_X, WHEEL_Y + HUB_HALF + 0.03, AX_Z)], lambda u: (0.042, 0.042), SEG + 2, side=(1, 0, 0))
for sgn in (-1, 1):
    y = sgn * (WHEEL_Y + HUB_HALF + 0.016)
    loft(bm, uvl, [(AX_X, y, AX_Z - 0.075), (AX_X, y, AX_Z + 0.075)], lambda u: (0.008, 0.008), 5)      # the linchpins
    loft(bm, uvl, [(AX_X, sgn * BEAM_Y, AX_Z + 0.02), (AX_X, sgn * BEAM_Y, BEAM_Z - BEAM_H)], lambda u: (0.04, 0.07), box=True)
obj("axle", bm, WHEEL_WOOD, smooth=False)

# ------------------------------------------------------------------ the frame: two long poles that close into the shaft
POLE = catmull([(REAR, BEAM_Y, BEAM_Z), (-0.1, BEAM_Y, BEAM_Z), (BED_FRONT, BEAM_Y, BEAM_Z), (1.75, 0.25, 0.88),
                (2.42, 0.075, 1.00), (2.72, 0.062, 1.06), (2.88, 0.058, 1.20)], 10 if ULTRA else 6)


def pole_at(x):
    """(y, z) of the right-hand pole's centre line at x."""
    for p0, p1 in zip(POLE, POLE[1:]):
        if p0.x <= x <= p1.x:
            t = (x - p0.x) / ((p1.x - p0.x) or 1e-9); return p0.y + (p1.y - p0.y) * t, p0.z + (p1.z - p0.z) * t
    return POLE[-1].y, POLE[-1].z


bm, uvl = new_bm()
for sgn in (-1, 1):
    pts = [Vector((p.x, sgn * p.y, p.z)) for p in POLE]
    n = len(pts)
    loft(bm, uvl, pts, lambda u: (BEAM_W * (1 - 0.3 * max(0, u - 0.45) / 0.55), BEAM_H * (1 - 0.35 * max(0, u - 0.45) / 0.55)), box=True)
for x in (REAR + 0.04, AX_X, BED_FRONT - 0.03):          # cross-bars under the deck
    loft(bm, uvl, [(x, -BEAM_Y, BEAM_Z - 0.01), (x, BEAM_Y, BEAM_Z - 0.01)], lambda u: (0.03, 0.03), side=(1, 0, 0), box=True)
yy, zz = pole_at(2.66)                                    # a block that ties the two poles together under the yoke
loft(bm, uvl, [(2.66, -yy - BEAM_W * 0.7, zz - 0.01), (2.66, yy + BEAM_W * 0.7, zz - 0.01)], lambda u: (0.035, 0.03), side=(1, 0, 0), box=True)
obj("frame", bm, FRAME, smooth=False)

# ------------------------------------------------------------------ the deck: planks laid across the poles
bm, uvl = new_bm()
PLANK = 0.15
xs = np.arange(REAR + PLANK / 2, BED_FRONT - PLANK / 2 + 1e-6, PLANK + 0.006)
for x in xs:
    loft(bm, uvl, [(x, -(BEAM_Y + BEAM_W), DECK_Z + 0.012), (x, BEAM_Y + BEAM_W, DECK_Z + 0.012)], lambda u: (PLANK / 2, 0.012), side=(1, 0, 0), box=True)
obj("deck", bm, DECK_WOOD, smooth=False)

# ------------------------------------------------------------------ the side rails: a top rail on spindles, posts at the corners
bm, uvl = new_bm()
for sgn in (-1, 1):
    y = sgn * BEAM_Y
    loft(bm, uvl, [(REAR + 0.02, y, RAIL_Z), (BED_FRONT - 0.02, y, RAIL_Z)], lambda u: (0.024, 0.022), box=True)
    for x in (REAR + 0.03, BED_FRONT - 0.04):
        loft(bm, uvl, [(x, y, DECK_Z + 0.024), (x, y, RAIL_Z + 0.06)], lambda u: (0.03, 0.03), box=True)
    for x in np.linspace(REAR + 0.03, BED_FRONT - 0.04, 12)[1:-1]:
        loft(bm, uvl, [(x, y, DECK_Z + 0.024), (x, y, RAIL_Z)], lambda u: (0.013, 0.013), SEG)
obj("rails", bm, RAILS)

# ------------------------------------------------------------------ the boards along the sides, and the carved crosspiece
bm, uvl = new_bm()
for sgn in (-1, 1):
    y = sgn * (BEAM_Y + BEAM_W + 0.011)
    board(bm, uvl, ((REAR + BED_FRONT) / 2, y, BEAM_Z + 0.015), (-sgn, 0, 0), (0, sgn, 0), SIDE_W, SIDE_H, 0.02)
obj("side_boards", bm, SIDES, smooth=False)

bm, uvl = new_bm()
board(bm, uvl, (BED_FRONT + 0.005, 0, DECK_Z + 0.024 + CROSS_H / 2), (0, 1, 0), (1, 0, 0), CROSS_W, CROSS_H, 0.035)
obj("crosspiece", bm, CROSS, smooth=False)

# ------------------------------------------------------------------ the yoke: a bar across the shaft tip, pegs either side of each neck
yy, zz = pole_at(YOKE_X)
YZ = zz + BEAM_H * 0.7 + 0.045
bm, uvl = new_bm()
pts = [(YOKE_X, y, YZ + 0.10 * (abs(y) / 0.86) ** 3) for y in np.linspace(-0.86, 0.86, 25 if ULTRA else 15)]
loft(bm, uvl, pts, lambda u: ((0.046 - 0.016 * abs(2 * u - 1) ** 2),) * 2, SEG + 2, side=(1, 0, 0), uv_len=0.6)
for y in (-0.63, -0.27, 0.27, 0.63):
    loft(bm, uvl, [(YOKE_X, y, YZ + 0.07), (YOKE_X, y, YZ - 0.38)], lambda u: (0.019 - 0.005 * u,) * 2, SEG)
obj("yoke", bm, YOKE)

# ------------------------------------------------------------------ unyoked: a forked stick holds the shaft up
bm, uvl = new_bm()
px = YOKE_X - 0.10
yy, zz = pole_at(px)
top = zz - BEAM_H
loft(bm, uvl, [(px, 0, 0.0), (px, 0, top - 0.10)], lambda u: (0.028 - 0.004 * u,) * 2, SEG)
for sgn in (-1, 1):
    loft(bm, uvl, catmull([(px, 0, top - 0.12), (px, sgn * 0.05, top - 0.05), (px, sgn * (yy + 0.02), top + 0.01)], 4), lambda u: (0.02 - 0.006 * u,) * 2, SEG)
obj("prop", bm, WOOD)


# ------------------------------------------------------------------ the painted cart: cloths tied at the shaft tip
def cloth_texture():
    cols = [(0.70, 0.05, 0.04), (0.95, 0.66, 0.08), (0.94, 0.92, 0.86)]
    rgb = np.zeros((16, 48, 3), np.float32)
    for i, c in enumerate(cols): rgb[:, i * 16:(i + 1) * 16] = c
    return save_image("cloths", rgb)


if PAINTED:
    CLOTHS = mat("cloths", (0.7, 0.1, 0.05), 0.9, cloth_texture())
    CLOTHS.use_backface_culling = False
    yy, zz = pole_at(2.80)
    at = Vector((2.80, 0.0, zz + 0.03))
    bm, uvl = new_bm(); rng = np.random.default_rng(8)
    knot = bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=0.045)
    for v in knot["verts"]: v.co += at
    K, n = 8, (9 if ULTRA else 6)
    for s_ in range(n):
        col = (s_ % 3 + 0.5) / 3
        ang = 2 * math.pi * s_ / n + rng.uniform(-0.25, 0.25)
        Ln = rng.uniform(0.35, 0.55); wd = rng.uniform(0.05, 0.075)
        out = Vector((math.cos(ang) * 0.3, math.sin(ang) * 0.8, 0))
        wv = Vector((-math.sin(ang), math.cos(ang), 0)).normalized() * (wd / 2)
        row = []
        for k in range(K + 1):
            t = k / K
            p = at + Vector((0.05 * t, 0, -Ln * t)) + out * (0.14 * t) + Vector((0, 0, 0.02 * math.sin(math.pi * t * 2 + s_)))
            row.append((bm.verts.new(p - wv * (1 - 0.3 * t)), bm.verts.new(p + wv * (1 - 0.3 * t))))
        for k in range(K):
            quad(bm, uvl, (row[k][0], row[k][1], row[k + 1][1], row[k + 1][0]), ((col, 0.5),) * 4)
    for v in knot["verts"]:
        for lp in v.link_loops: lp[uvl].uv = (0.17, 0.5)
    me = bpy.data.meshes.new(P + "cloths"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(P + "cloths", me); bpy.context.collection.objects.link(o); me.materials.append(CLOTHS)

# ------------------------------------------------------------------ export
os.makedirs(OUT, exist_ok=True)
path = os.path.join(OUT, f"{NAME}-{VER}-{TIER}.glb")
bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_yup=True, export_apply=True, export_image_format="JPEG")
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
lo = [min((o.matrix_world @ Vector(c))[i] for o in bpy.data.objects for c in o.bound_box) for i in range(3)]
hi = [max((o.matrix_world @ Vector(c))[i] for o in bpy.data.objects for c in o.bound_box) for i in range(3)]
print(f"CART {path} {os.path.getsize(path)} bytes, {tris} triangles, {len(bpy.data.objects)} parts, "
      f"size {hi[0] - lo[0]:.2f} x {hi[1] - lo[1]:.2f} x {hi[2] - lo[2]:.2f} m", flush=True)
