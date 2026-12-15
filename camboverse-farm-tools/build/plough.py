"""plough.py — នង្គ័ល (neangkoal), the Khmer wooden plough, built part by part with code in Blender.

  blender -b --factory-startup -P plough.py -- TIER OUTDIR [VERSION] [DESIGN]
      TIER     normal | ultra
      OUTDIR   writes OUTDIR/<name>-VERSION-TIER.glb and the textures it drew in OUTDIR/tex-<name>-TIER/
      VERSION  default v1
      DESIGN   classic (hardwood with an iron share; id neangkoal, name neangkoal) or ceremonial (red lacquer, gold,
               a flower garland and cloths; id neangkoal_ceremonial, name neangkoal-ceremonial); default classic

From written sources: a wooden plough pulled by a pair of oxen or water buffalo under a neck-yoke; the basic parts of a
traditional plough are the sole (shoe), the share, the body, the handle and the beam, and the beam is tied to the yoke
with rope (FAO); at the Royal Ploughing Ceremony two oxen decorated with flowers and gold draw a wooden plough. The Khmer
part names (ផាល the share, ដៃនង្គ័ល the handle, ដងនង្គ័ល the beam, នឹម the yoke) are the ones already used in the
app's Khmer Life page. The usual form (general knowledge, not yet checked against photographs or a farmer): a short
wooden sole that runs in the furrow with an iron point at its nose, one handle rising at the back, a long beam from the
handle to the yoke, and a peg between beam and sole that sets the depth.
Chosen or estimated: every size, the curve of the handle and the beam, the depth peg, the lashing, the prop (the plough
unyoked), and the whole ceremonial design (red lacquer, gold bands, garland, cloths): it copies no real plough.

Every part is its own named object (KI3D_neangkoal_<part>, the scheme of camboverse-instruments). Metres, +Z up, the
beam toward +X, the right side toward -Y (glTF +Z, toward the viewer); the ground is at z = 0.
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
FEST = DESIGN == "ceremonial"
ID = "neangkoal_ceremonial" if FEST else "neangkoal"
NAME = ID.replace("_", "-")
ULTRA = TIER == "ultra"
WOOD_PX = 512 if ULTRA else 256
SEG = 12 if ULTRA else 7                         # sides of round sticks
N_PATH = 10 if ULTRA else 6                      # points per span of the curved members
TEXDIR = os.path.join(OUT, f"tex-{NAME}-{TIER}")
os.makedirs(TEXDIR, exist_ok=True)

for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for m in list(bpy.data.meshes): bpy.data.meshes.remove(m)
P = f"KI3D_{ID}_"


# ------------------------------------------------------------------ helpers shared with camboverse-carts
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
RED_C = np.array([0.62, 0.06, 0.04], np.float32)
HARDWOOD = np.array([0.46, 0.29, 0.16], np.float32)
lin = lambda c: tuple(float(v) ** 2.2 for v in c)      # display (sRGB) colours, as in the textures, to material colours


def wood_texture(name, col, seed):
    """Grain runs along v (down the image), which is along every member (their v follows their length)."""
    n = WOOD_PX; rng = np.random.default_rng(seed)
    g = 0.65 * noise((n, n), n // 24, rng, axis=0) + 0.35 * noise((n, n), 2, rng)
    rgb = np.asarray(col, np.float32) * (0.76 + 0.34 * g[..., None])
    return save_image(f"{name}_{n}", rgb.astype(np.float32))


def lacquer_texture():
    """Ceremonial: red lacquer along each member (v runs 0 to 1 from its root to its tip), a gold band at each end,
    thin gold bands between, and a row of small gold diamonds in the middle of every red field."""
    n = 512 if ULTRA else 256; rng = np.random.default_rng(21)
    v = (np.arange(n, dtype=np.float32) + 0.5) / n
    u = (np.arange(64, dtype=np.float32) + 0.5) / 64
    V, U = np.meshgrid(v, u, indexing="ij")
    rgb = np.empty((n, 64, 3), np.float32); rgb[:] = RED_C
    gold = np.zeros((n, 64), np.float32)
    for v0, v1 in ((0.0, 0.035), (0.965, 1.0), (0.245, 0.26), (0.495, 0.51), (0.745, 0.76)):
        gold = np.maximum(gold, ((V >= v0) & (V < v1)).astype(np.float32))
    for c in (0.135, 0.38, 0.625, 0.87):                 # diamonds: 4 round each member, in each red field
        du = np.abs(np.mod(U * 4, 1.0) - 0.5) / 0.5
        dv = np.abs(V - c) / 0.045
        gold = np.maximum(gold, np.clip((1 - (du + dv)) * 6, 0, 1))
    rgb = rgb * (1 - gold[..., None]) + GOLD_C * gold[..., None]
    rgb *= 0.94 + 0.1 * noise((n, 64), 3, rng)[..., None]
    return save_image(f"lacquer_{n}", rgb.astype(np.float32))


def swatch_texture(name, cols):
    """Flat colours side by side (u picks the colour)."""
    rgb = np.zeros((16, 16 * len(cols), 3), np.float32)
    for i, c in enumerate(cols): rgb[:, i * 16:(i + 1) * 16] = c
    return save_image(name, rgb)


# ------------------------------------------------------------------ materials
def mat(name, rgb, rough=0.6, image=None, metal=0.0, two_sided=False):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if image is not None:
        t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = image
        m.node_tree.links.new(t.outputs["Color"], b.inputs["Base Color"])
    m.use_backface_culling = not two_sided
    return m


WOOD = mat("hardwood", lin(HARDWOOD), 0.62, wood_texture("hardwood", HARDWOOD, 3))
IRON = mat("iron", (0.07, 0.07, 0.075), 0.5, metal=0.85)
if FEST:
    BODY = mat("lacquer", lin(RED_C), 0.38, lacquer_texture())
    YOKE_M = mat("gilt", lin(GOLD_C), 0.32, metal=0.35)
    ROPE = mat("red_cord", lin((0.70, 0.08, 0.05)), 0.8)
else:
    BODY = WOOD
    YOKE_M = mat("yoke_wood", lin((0.52, 0.36, 0.21)), 0.65, wood_texture("yoke_wood", (0.52, 0.36, 0.21), 4))
    ROPE = mat("rattan", lin((0.66, 0.52, 0.30)), 0.8)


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
    ellipse of `seg` sides, or a rectangle when `box`. v runs along the path, one unit every `uv_len` metres, or from
    0 to 1 over the whole path when uv_len is None."""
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
    uv_len = uv_len or svals[-1] or 1.0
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


def loop(bm, uvl, centre, axis, r_major, r_minor, n=None, u=0.5):
    """A ring of rope round `axis` through `centre`."""
    n = n or (20 if ULTRA else 12)
    axis = Vector(axis).normalized(); c = Vector(centre)
    e1 = axis.orthogonal().normalized(); e2 = axis.cross(e1)
    pts = [c + (e1 * math.cos(2 * math.pi * k / n) + e2 * math.sin(2 * math.pi * k / n)) * r_major for k in range(n + 1)]
    loft(bm, uvl, pts, lambda t: (r_minor, r_minor), 5, side=axis, uv_len=None)


def path_at(path, x):
    """(z) of a path drawn in the centre plane, at x."""
    for p0, p1 in zip(path, path[1:]):
        if min(p0.x, p1.x) <= x <= max(p0.x, p1.x):
            t = (x - p0.x) / ((p1.x - p0.x) or 1e-9); return p0.z + (p1.z - p0.z) * t
    return path[-1].z


# ------------------------------------------------------------------ the sole: the short wooden body that runs in the furrow
SOLE_R, SOLE_F = -0.46, 0.30          # rear and front of the sole
SOLE_W, SOLE_H = 0.060, 0.050         # half-width, half-height
bm, uvl = new_bm()
xs = np.linspace(SOLE_R, SOLE_F, 7)
loft(bm, uvl, [(x, 0, SOLE_H + 0.004 * math.sin(math.pi * (x - SOLE_R) / (SOLE_F - SOLE_R))) for x in xs],
     lambda t: (SOLE_W * (1 - 0.30 * max(0, t - 0.6) / 0.4), SOLE_H * (1 - 0.35 * max(0, t - 0.6) / 0.4)), box=True,
     uv_len=None if FEST else 0.5)
obj("sole", bm, BODY, smooth=False)

# ------------------------------------------------------------------ the share (ផាល): an iron point socketed on the sole's nose
bm, uvl = new_bm()
loft(bm, uvl, [(SOLE_F - 0.10, 0, SOLE_H * 0.8), (SOLE_F + 0.015, 0, SOLE_H * 0.78)], lambda t: (SOLE_W * 0.78, SOLE_H * 0.72), box=True)
tip = [(SOLE_F + 0.01, 0, SOLE_H * 0.74), (SOLE_F + 0.11, 0, SOLE_H * 0.48), (SOLE_F + 0.21, 0, 0.012)]
loft(bm, uvl, tip, lambda t: (max(0.004, SOLE_W * 0.86 * (1 - t) ** 0.9), max(0.003, SOLE_H * 0.55 * (1 - t) ** 1.2)), box=True)
obj("share", bm, IRON, smooth=False)

# ------------------------------------------------------------------ the handle (ដៃនង្គ័ល): one post, rising back from the sole
HANDLE = [Vector(p) for p in xz(catmull([(SOLE_R + 0.06, 0.04), (SOLE_R - 0.04, 0.36), (SOLE_R - 0.18, 0.72), (SOLE_R - 0.36, 1.02)], N_PATH))]
bm, uvl = new_bm()
loft(bm, uvl, HANDLE, lambda t: (0.040 - 0.010 * t, 0.040 - 0.010 * t), uv_len=None if FEST else 0.5)
top = HANDLE[-1]
loft(bm, uvl, [(top.x - 0.02, -0.12, top.z + 0.01), (top.x - 0.02, 0.12, top.z + 0.01)], lambda t: (0.022, 0.022), side=(1, 0, 0),
     uv_len=None if FEST else 0.5)
obj("handle", bm, BODY)

# ------------------------------------------------------------------ the beam (ដងនង្គ័ល): from the handle forward and up to the yoke
YOKE_X = 2.40


def handle_x_at(z):
    for p0, p1 in zip(HANDLE, HANDLE[1:]):
        if p0.z <= z <= p1.z:
            t = (z - p0.z) / ((p1.z - p0.z) or 1e-9); return p0.x + (p1.x - p0.x) * t
    return HANDLE[-1].x


BZ = 0.44
hx = handle_x_at(BZ)
BEAM = catmull([(hx - 0.07, BZ), (hx + 0.30, BZ + 0.005), (0.45, 0.50), (1.30, 0.68), (2.10, 0.87), (YOKE_X + 0.07, 0.99),
                (YOKE_X + 0.20, 1.12)], N_PATH)
BEAM = [Vector(p) for p in xz(BEAM)]
bm, uvl = new_bm()
loft(bm, uvl, BEAM, lambda t: (0.036 - 0.012 * t, 0.046 - 0.016 * t), box=True, uv_len=None if FEST else 0.5)
obj("beam", bm, BODY, smooth=False)

# ------------------------------------------------------------------ the depth peg: from the sole up through the beam, with a wedge
STAY_X = 0.02
bz = path_at(BEAM, STAY_X)
bm, uvl = new_bm()
loft(bm, uvl, [(STAY_X, 0, SOLE_H), (STAY_X, 0, bz + 0.09)], lambda t: (0.022, 0.022), uv_len=None if FEST else 0.5)
loft(bm, uvl, [(STAY_X - 0.045, 0, bz + 0.05), (STAY_X - 0.012, 0, bz + 0.07)], lambda t: (0.026, 0.012 + 0.012 * t), box=True)
obj("depth_peg", bm, BODY, smooth=False)

# ------------------------------------------------------------------ the yoke (នឹម): a bar across the necks, pegs either side of each
yz = path_at(BEAM, YOKE_X) + 0.034 + 0.045
bm, uvl = new_bm()
pts = [(YOKE_X, y, yz + 0.09 * (abs(y) / 0.84) ** 3) for y in np.linspace(-0.84, 0.84, 25 if ULTRA else 15)]
loft(bm, uvl, pts, lambda u: ((0.045 - 0.015 * abs(2 * u - 1) ** 2),) * 2, SEG + 2, side=(1, 0, 0), uv_len=0.6)
for y in (-0.63, -0.27, 0.27, 0.63):
    loft(bm, uvl, [(YOKE_X, y, yz + 0.07), (YOKE_X, y, yz - 0.36)], lambda u: (0.018 - 0.005 * u,) * 2, SEG)
obj("yoke", bm, YOKE_M)

# ------------------------------------------------------------------ the lashing: rope binding the beam to the yoke
bm, uvl = new_bm()
for y in (-0.075, -0.06, 0.06, 0.075):                      # round the yoke, either side of the beam
    loop(bm, uvl, (YOKE_X, y, yz), (0, 1, 0), 0.05, 0.007)
for dx in (-0.075, -0.06, 0.06, 0.075):                     # round the beam, in front of and behind the yoke
    x = YOKE_X + dx; z = path_at(BEAM, x)
    loop(bm, uvl, (x, 0, z), (1, 0, 0.35 if dx > 0 else 0.2), 0.048, 0.007)
obj("lashing", bm, ROPE)

# ------------------------------------------------------------------ unyoked: a forked stick holds the beam up
bm, uvl = new_bm()
px = YOKE_X - 0.22
ptop = path_at(BEAM, px) - 0.04
loft(bm, uvl, [(px, 0, 0.0), (px, 0, ptop - 0.10)], lambda u: (0.024 - 0.004 * u,) * 2, SEG)
for sgn in (-1, 1):
    loft(bm, uvl, catmull([(px, 0, ptop - 0.12), (px, sgn * 0.035, ptop - 0.05), (px, sgn * 0.05, ptop + 0.01)], 4),
         lambda u: (0.017 - 0.005 * u,) * 2, SEG)
obj("prop", bm, WOOD)

# ------------------------------------------------------------------ ceremonial: a garland round the beam, cloths at the yoke
if FEST:
    FLOWERS = mat("flowers", (0.9, 0.5, 0.1), 0.85, swatch_texture("flowers", [(0.98, 0.55, 0.05), (0.99, 0.78, 0.10), (0.96, 0.95, 0.90)]))
    bm, uvl = new_bm()
    n = 150 if ULTRA else 84
    x0, x1 = 0.30, YOKE_X - 0.30
    for i in range(n):
        t = i / (n - 1); x = x0 + (x1 - x0) * t
        z = path_at(BEAM, x); ang = t * 2 * math.pi * 14                 # fourteen turns round the beam
        c = Vector((x, 0.046 * math.cos(ang), z + 0.050 * math.sin(ang)))
        r = 0.026 if i % 3 != 2 else 0.018                               # marigolds, with a small white jasmine every third
        sph = bmesh.ops.create_uvsphere(bm, u_segments=8 if ULTRA else 6, v_segments=5 if ULTRA else 4, radius=r)
        col = (2.5 / 3) if i % 3 == 2 else ((0.5 if i % 2 else 1.5) / 3)
        for v in sph["verts"]:
            v.co = c + Vector((v.co.x, v.co.y, v.co.z * 0.85))
            for lp in v.link_loops: lp[uvl].uv = (col, 0.5)
    obj("garland", bm, FLOWERS)

    CLOTHS = mat("cloths", (0.7, 0.1, 0.05), 0.9, swatch_texture("cloths", [(0.70, 0.05, 0.04), (0.95, 0.66, 0.08), (0.94, 0.92, 0.86)]), two_sided=True)
    bm, uvl = new_bm(); rng = np.random.default_rng(8)
    at = Vector((YOKE_X, 0.0, yz + 0.05))
    K, ns = 8, (9 if ULTRA else 6)
    for s_ in range(ns):
        col = (s_ % 3 + 0.5) / 3
        side = -1 if s_ % 2 else 1
        y0 = side * (0.10 + 0.035 * (s_ // 2))
        Ln = rng.uniform(0.30, 0.45); wd = rng.uniform(0.05, 0.07)
        row = []
        for k in range(K + 1):
            t = k / K
            p = Vector((YOKE_X + 0.05 * t + 0.015 * math.sin(math.pi * t * 2 + s_), y0 + side * 0.06 * t, yz + 0.02 - Ln * t))
            wv = Vector((1, 0, 0)) * (wd / 2) * (1 - 0.3 * t)
            row.append((bm.verts.new(p - wv), bm.verts.new(p + wv)))
        for k in range(K):
            quad(bm, uvl, (row[k][0], row[k][1], row[k + 1][1], row[k + 1][0]), ((col, 0.5),) * 4)
    me = bpy.data.meshes.new(P + "cloths"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(P + "cloths", me); bpy.context.collection.objects.link(o); me.materials.append(CLOTHS)

# ------------------------------------------------------------------ export
os.makedirs(OUT, exist_ok=True)
path = os.path.join(OUT, f"{NAME}-{VER}-{TIER}.glb")
bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_yup=True, export_apply=True, export_image_format="JPEG")
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
lo = [min((o.matrix_world @ Vector(c))[i] for o in bpy.data.objects for c in o.bound_box) for i in range(3)]
hi = [max((o.matrix_world @ Vector(c))[i] for o in bpy.data.objects for c in o.bound_box) for i in range(3)]
print(f"PLOUGH {path} {os.path.getsize(path)} bytes, {tris} triangles, {len(bpy.data.objects)} parts, "
      f"size {hi[0] - lo[0]:.2f} x {hi[1] - lo[1]:.2f} x {hi[2] - lo[2]:.2f} m", flush=True)
