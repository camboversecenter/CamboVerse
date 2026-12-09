"""objects.py — Khmer traditional household objects, built by code in Blender.

Usage:  python objects.py <name|all> <tex_dir> <out_dir> <tag> [--render] [--res 900]
  out_dir gets blend/<name>_<tag>.blend, glb/<name>_<tag>.glb and renders/<name>_<tag>/view_<k>.png.

The photos the owner gave are used only to read shapes and proportions. Every texture is drawn by code
(obj_tex.py). Sizes are estimates: the photos have no scale.
"""
import math, os, sys
import numpy as np
import bpy, bmesh
from PIL import Image

ARGS = [a for a in sys.argv[1:]]
NAME, TEX, OUT, TAG = ARGS[0], ARGS[1], ARGS[2], ARGS[3]
RENDER = "--render" in ARGS
RES = int(ARGS[ARGS.index("--res") + 1]) if "--res" in ARGS else 900
SAMPLES = int(ARGS[ARGS.index("--samples") + 1]) if "--samples" in ARGS else 48
TAU = 2 * math.pi
rng = np.random.default_rng(11)


# ----------------------------------------------------------------- mesh accumulator
class M:
    def __init__(self):
        self.V, self.F, self.UV = [], [], []

    def grid(self, P, U):
        """P: (nu, nv, 3) points, U: (nu, nv, 2) uvs. Quads between neighbours (no wrap: repeat a column to close)."""
        nu, nv = P.shape[:2]
        base = len(self.V)
        self.V.extend(map(tuple, P.reshape(-1, 3)))
        idx = lambda i, j: base + i * nv + j
        for i in range(nu - 1):
            for j in range(nv - 1):
                f = (idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1))
                self.F.append(f)
                self.UV.append((U[i, j], U[i + 1, j], U[i + 1, j + 1], U[i, j + 1]))

    def fan(self, ring, centre, uv_c=(0.5, 0.5)):
        """Close a ring of points (list of xyz, last != first) with a fan to centre."""
        base = len(self.V)
        self.V.extend(map(tuple, ring)); self.V.append(tuple(centre))
        n = len(ring); c = base + n
        for k in range(n):
            a = TAU * k / n; b = TAU * (k + 1) / n
            self.F.append((base + k, base + (k + 1) % n, c))
            self.UV.append(((0.5 + 0.5 * math.cos(a), 0.5 + 0.5 * math.sin(a)),
                            (0.5 + 0.5 * math.cos(b), 0.5 + 0.5 * math.sin(b)), uv_c))


def frames(pts, up=None):
    pts = np.asarray(pts, float)
    T = np.gradient(pts, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12
    n = len(pts)
    N = np.zeros_like(pts)
    if up is not None:
        up = np.broadcast_to(np.asarray(up, float), pts.shape)
        N = up - (up * T).sum(1)[:, None] * T
    else:
        a = np.array([0, 0, 1.0]) if abs(T[0, 2]) < 0.9 else np.array([1.0, 0, 0])
        N[0] = a - a.dot(T[0]) * T[0]
        for i in range(1, n):
            v = N[i - 1] - N[i - 1].dot(T[i]) * T[i]
            N[i] = v if np.linalg.norm(v) > 1e-9 else N[i - 1]
            N[i] /= np.linalg.norm(N[i])
    N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12
    B = np.cross(T, N)
    return T, N, B


def tube(m, pts, r, sides=6, up=None, rect=None, vscale=4.0, closed=False, uoff=0.0):
    """Sweep a circle (radius r: float or per-point array) or a rectangle rect=(width, thick) along pts."""
    pts = np.asarray(pts, float)
    if closed:
        pts = np.vstack([pts, pts[:1]])
        if up is not None and np.ndim(up) == 2 and len(up) == len(pts) - 1:
            up = np.vstack([up, up[:1]])
    T, N, B = frames(pts, up)
    if closed:  # make the seam frames match
        T[-1], N[-1], B[-1] = T[0], N[0], B[0]
    n = len(pts)
    r = np.broadcast_to(np.asarray(r, float), (n,))
    if rect:
        w, t = rect
        cs = [(-w / 2, -t / 2), (w / 2, -t / 2), (w / 2, t / 2), (-w / 2, t / 2), (-w / 2, -t / 2)]
        us = [0, 0.4, 0.5, 0.9, 1.0]
        P = np.stack([pts + a * B + b * N for a, b in cs], 0)
    else:
        ks = np.arange(sides + 1) / sides
        P = np.stack([pts + r[:, None] * (np.cos(TAU * k) * N + np.sin(TAU * k) * B) for k in ks], 0)
        us = ks
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]) * vscale
    U = np.stack(np.broadcast_arrays(np.asarray(us)[:, None] + uoff, L[None, :]), -1)
    m.grid(P, U)
    return P


def lathe(m, prof, segs=64, vscale=4.0, axis="z", origin=(0, 0, 0), a0=0.0):
    """prof: list of (r, h). Revolve about axis."""
    prof = np.asarray(prof, float)
    ang = a0 + TAU * np.arange(segs + 1) / segs
    r, h = prof[:, 0], prof[:, 1]
    c, s = np.cos(ang)[:, None], np.sin(ang)[:, None]
    if axis == "z":
        P = np.stack([r[None] * c, r[None] * s, np.broadcast_to(h, (segs + 1, len(h)))], -1)
    else:  # axis x
        P = np.stack([np.broadcast_to(h, (segs + 1, len(h))), r[None] * c, r[None] * s], -1)
    P = P + np.asarray(origin)
    L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(r), np.diff(h)))]) * vscale
    U = np.stack(np.broadcast_arrays((ang - a0)[:, None] / TAU, L[None, :]), -1)
    m.grid(P, U)
    return P


# ----------------------------------------------------------------- blender objects and materials
COLL = None


def coll():
    global COLL
    if COLL is None:
        COLL = bpy.data.collections.new("KHMER_OBJ"); bpy.context.scene.collection.children.link(COLL)
    return COLL


def tinted(tex, tint):
    if tint is None:
        return os.path.join(TEX, tex)
    out = os.path.join(TEX, "_t_%s_%s" % ("".join("%02x" % int(c * 200) for c in tint), tex))
    if not os.path.exists(out):
        a = np.asarray(Image.open(os.path.join(TEX, tex)).convert("RGB")) / 255.0 * np.asarray(tint)
        Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8)).save(out)
    return out


_MATS = {}


def mat(name, tex=None, rough=0.7, tint=None, metal=0.0, color=None, sheen=0.0):
    key = (name, tex, tint)
    if key in _MATS:
        return _MATS[key]
    mt = bpy.data.materials.new(name); mt.use_nodes = True
    nt = mt.node_tree; bs = nt.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = rough; bs.inputs["Metallic"].default_value = metal
    if tex:
        im = nt.nodes.new("ShaderNodeTexImage")
        im.image = bpy.data.images.load(tinted(tex, tint), check_existing=True)
        nt.links.new(im.outputs["Color"], bs.inputs["Base Color"])
    else:
        bs.inputs["Base Color"].default_value = (*color, 1)
    _MATS[key] = mt
    return mt


def obj(name, m, material, smooth=True, merge=1e-6):
    me = bpy.data.meshes.new(name)
    me.from_pydata(m.V, [], m.F)
    uvl = me.uv_layers.new(name="UVMap")
    flat = [uv for f in m.UV for uv in f]
    uvl.data.foreach_set("uv", np.asarray(flat, float).reshape(-1))
    bm = bmesh.new(); bm.from_mesh(me)
    if merge:
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=merge)
    bm.to_mesh(me); bm.free()
    me.validate()
    for p in me.polygons:
        p.use_smooth = smooth
    o = bpy.data.objects.new(name, me); coll().objects.link(o)
    o.data.materials.append(material)
    return o


def box_uv(o, scale=3.0):
    me = o.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    uv = me.uv_layers[0].data
    for p in me.polygons:
        n = p.normal; ax = int(np.argmax(np.abs(n)))
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            a, b = [c for i, c in enumerate((co.x, co.y, co.z)) if i != ax]
            uv[li].uv = (a * scale, b * scale)


def apply_mods(o):
    bpy.context.view_layer.objects.active = o
    for md in list(o.modifiers):
        bpy.ops.object.modifier_apply(modifier=md.name)


def prim(kind, name, material, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), **kw):
    getattr(bpy.ops.mesh, "primitive_%s_add" % kind)(location=loc, rotation=rot, **kw)
    o = bpy.context.active_object; o.name = name; o.scale = scale
    for c in o.users_collection:
        c.objects.unlink(o)
    coll().objects.link(o)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    if material:
        o.data.materials.append(material)
    return o


def boolean(o, cutter, op="DIFFERENCE"):
    md = o.modifiers.new("b", "BOOLEAN"); md.object = cutter; md.operation = op; md.solver = "EXACT"
    apply_mods(o)
    bpy.data.objects.remove(cutter, do_unlink=True)


def ring_pts(r, x=None, z=None, n=96, axis="x", c=(0, 0)):
    a = TAU * np.arange(n) / n
    if axis == "x":
        return np.stack([np.full(n, x), c[0] + r * np.cos(a), c[1] + r * np.sin(a)], 1)
    return np.stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a), np.full(n, z)], 1)


def rope_ring(m, centre_pts, r_rope, strands=2, twists=40, sides=5):
    """Twisted rattan ring: strands spiralling round a closed centre line."""
    P = np.asarray(centre_pts, float); n = len(P)
    T, N, B = frames(np.vstack([P, P[:1]]))
    T, N, B = T[:-1], N[:-1], B[:-1]
    t = np.arange(n) / n
    for s in range(strands):
        ph = TAU * (twists * t + s / strands)
        q = P + r_rope * (np.cos(ph)[:, None] * N + np.sin(ph)[:, None] * B)
        tube(m, q, r_rope * 0.9, sides=sides, closed=True, vscale=20)


# ----------------------------------------------------------------- materials
def M_bamboo(t=None): return mat("bamboo", "bamboo.png", 0.55, t)
def M_rattan(t=None): return mat("rattan", "rattan.png", 0.6, t)


# ================================================================= the objects
import json as _json
MEAS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ref", "measured")


def measured(name, clamp=None):
    """Half-width over length along the axis, read from the owner's photo outline (numbers only).
    Dents cut by the caption letters are removed with a running maximum, then smoothed."""
    d = _json.load(open(os.path.join(MEAS, name + ".json")))
    t = np.asarray(d["t"]); r = np.asarray(d["r_over_L"])
    k = 4
    rp = np.pad(r, k, mode="edge")
    r = np.max(np.stack([rp[i:i + len(r)] for i in range(2 * k + 1)]), 0)
    r = np.convolve(np.pad(r, 3, mode="edge"), np.ones(7) / 7, "valid")
    if clamp:
        lo, hi = clamp
        r = np.where(t < lo, np.interp(lo, t, r), np.where(t > hi, np.interp(hi, t, r), r))
    return lambda x: np.interp(x, t, r)


def stitched_rim(m, loop, r_cane, every_m, r_stitch=0.0018, grow=1.0):
    """A thick round cane rim with small even binding stitches."""
    tube(m, loop, r_cane, sides=10, closed=True, vscale=6)
    T, N, B = frames(np.vstack([loop, loop[:1]]))
    seg = np.linalg.norm(np.diff(np.vstack([loop, loop[:1]]), axis=0), axis=1)
    acc = 0.0
    for i in range(len(loop)):
        acc += seg[i]
        if acc < every_m:
            continue
        acc = 0.0
        a = np.linspace(0, TAU, 13)
        ring = loop[i] + (r_cane + r_stitch * 0.6) * (np.cos(a)[:, None] * N[i] + np.sin(a)[:, None] * B[i]) + T[i] * (np.linspace(-0.003, 0.003, 13)[:, None])
        tube(m, ring, r_stitch, sides=4)


def lop():
    """លាយ: long woven cone fish trap. Profile measured on the photo: swells fast from the tip, then a long
    straight cone to the mouth (mouth radius 0.154 of the length)."""
    L = 1.0
    f = measured("lop", clamp=(0.0, 0.955))
    t0, t1 = 0.075, 0.955
    xs = np.linspace(t0, t1, 140) * L
    r = f(xs / L) * L
    ds = np.hypot(np.gradient(xs), np.gradient(r))
    phi = np.cumsum(ds / r) * math.tan(math.radians(42))
    rods = M(); N = 34
    for sgn in (1, -1):
        for k in range(N):
            th = TAU * k / N + sgn * phi
            tube(rods, np.stack([xs, r * np.cos(th), r * np.sin(th)], 1), 0.0022, sides=4, vscale=6)
    R = f(t1) * L
    fun = M()
    for k in range(28):
        a = TAU * k / 28
        x = np.linspace(t1 * L, t1 * L - 0.30, 20); rr = np.linspace(R - 0.006, 0.035, 20)
        tube(fun, np.stack([x, rr * np.cos(a), rr * np.sin(a)], 1), 0.0018, sides=4)
    rim = M()
    tube(rim, ring_pts(R + 0.004, x=t1 * L + 0.006), 0.009, sides=10, closed=True, vscale=8)
    tube(rim, ring_pts(R - 0.004, x=t1 * L - 0.006), 0.005, sides=8, closed=True, vscale=8)
    tip = M()                                   # turned knob: the measured outline below t0
    tt = np.linspace(0.0, t0 + 0.01, 14)
    prof = [(0.0, 0.0)] + [(max(0.006, f(t) * L * 0.95), t * L) for t in tt[1:]] + [(0.0, (t0 + 0.01) * L)]
    lathe(tip, prof, segs=32, axis="x")
    for x in (0.02, 0.045, t0 * L - 0.004):
        tube(tip, ring_pts(f(x / L) * L + 0.001, x=x), 0.0028, sides=6, closed=True)
    obj("lop_lattice", rods, M_bamboo((1.0, 0.95, 0.85)))
    obj("lop_funnel", fun, M_bamboo((0.8, 0.7, 0.6)))
    obj("lop_rim", rim, M_rattan((1.2, 1.1, 1.0)))
    obj("lop_tip", tip, M_rattan((1.2, 1.1, 1.0)))
    lift(R + 0.013)
    return "horiz"


def tru_profile(L):
    xs = np.linspace(0, L, 200); u = xs / L
    # spindle: pointed left end, widest at 2/3, blunt right end (measured on the photo: 0.20 dia/len, end 0.58 of max)
    r = 0.09 * np.sin(np.clip(u * 1.0, 0, 1) * math.pi * 0.75 + 0.0) ** 0.9
    r = np.maximum(r, 0.005)
    r = np.where(u > 0.66, 0.09 - (0.09 - 0.052) * ((u - 0.66) / 0.34) ** 1.6, r)
    r[:] = np.convolve(np.pad(r, 6, mode="edge"), np.ones(13) / 13, "valid")
    return xs, r


def tru():
    """ទ្រូ: spindle fish trap. Profile read off the photo's top and bottom edges (half-width / length): a straight cone
    from a tied point (0.010) to 0.100 at t 0.36, a body widest (0.107) at t 0.55, easing down to a blunt right end
    (0.045) closed by a lid of sticks. On top at t 0.635 (tipped a little away from the viewer) a round entrance with a
    woven cone pointing inwards; the cone's strips stick out past the rim as the tuft seen in the photo. Ties and
    bands at the positions read from the photo."""
    L = 0.9
    kt = np.array([0.0, 0.05, 0.12, 0.2, 0.27, 0.36, 0.42, 0.47, 0.55, 0.62, 0.69, 0.76, 0.81, 0.86, 0.91, 0.956, 0.98, 1.0])
    kr = np.array([0.010, 0.0225, 0.040, 0.060, 0.0775, 0.100, 0.104, 0.106, 0.107, 0.106, 0.103, 0.100, 0.090, 0.080,
                   0.066, 0.054, 0.048, 0.045])
    xs = np.linspace(0, L, 260); r = np.interp(xs / L, kt, kr) * L
    r = np.convolve(np.pad(r, 5, mode="edge"), np.ones(11) / 11, "valid")          # soften the corners a little
    # entrance on top
    xh = 0.635 * L; ah = math.radians(90 - 18); rh = 0.024; rH = float(np.interp(xh, xs, r))
    sl = M(); N = 56
    for k in range(N):
        a = TAU * k / N + rng.normal(0, 0.008)
        da = (a - ah + math.pi) % TAU - math.pi
        rr = r * (1 + rng.normal(0, 0.006))
        inside = ((xs - xh) / rh) ** 2 + (rH * da / rh) ** 2 < 1.0
        idx = np.where(~inside)[0]
        for sg in np.split(idx, np.where(np.diff(idx) > 1)[0] + 1):
            if len(sg) < 2: continue
            pts = np.stack([xs[sg], rr[sg] * np.cos(a), rr[sg] * np.sin(a)], 1)
            up = np.stack([np.zeros(len(sg)), np.full(len(sg), math.cos(a)), np.full(len(sg), math.sin(a))], 1)
            tube(sl, pts, 0, up=up, rect=(0.0085, 0.0022), vscale=1.2, uoff=rng.random())
    bands = M()
    for t, turns, rad in ((0.049, 1, 0.0016), (0.106, 1, 0.0016), (0.155, 1, 0.0016), (0.212, 1, 0.0016), (0.281, 1, 0.0016),
                          (0.355, 4, 0.0026), (0.42, 2, 0.0022), (0.54, 1, 0.0018), (0.66, 2, 0.0022), (0.76, 1, 0.0018),
                          (0.84, 1, 0.0018), (0.90, 1, 0.0018), (0.96, 2, 0.0022), (0.985, 2, 0.0026)):
        for j in range(turns):
            xx = (t + (j - (turns - 1) / 2) * 0.0055) * L
            rr = np.interp(xx, xs, r) + 0.0022 + rad * 0.3
            ring = ring_pts(rr, x=xx, n=72)
            if abs(xx - xh) < rh + 0.006:                      # keep bands clear of the entrance
                ang = np.arctan2(ring[:, 2], ring[:, 1]); da = (ang - ah + math.pi) % TAU - math.pi
                keep = np.abs(da) * rH > rh + 0.004
                idx = np.where(keep)[0]; idx = np.roll(idx, -np.argmax(np.diff(np.concatenate([idx, [idx[0] + 72]])) > 1) - 1)
                tube(bands, ring[idx], rad, sides=5, vscale=10)
            else:
                tube(bands, ring, rad, sides=5, closed=True, vscale=10)
    tip = M()                                                # the point: slat ends gathered and wrapped
    for k in range(9):
        x = -0.004 - 0.0035 * k; rr = 0.0075 - 0.0004 * k
        tube(tip, ring_pts(rr, x=x, n=24), 0.0018, sides=4, closed=True)
    for k in range(12):
        a = TAU * k / 12
        tube(tip, np.array([[0.02, 0.009 * math.cos(a), 0.009 * math.sin(a)], [-0.036, 0.004 * math.cos(a), 0.004 * math.sin(a)]]), 0.0016, sides=4)
    # entrance: rim on the surface, woven cone of strips pointing inwards, strip ends sticking out (the tuft)
    nrm = np.array([0, math.cos(ah), math.sin(ah)]); tang = np.array([0, -math.sin(ah), math.cos(ah)]); ax = np.array([1.0, 0, 0])
    cH = np.array([xh, 0, 0]) + nrm * rH
    def on_surface(u, v, lift_=0.0):
        a = ah + v / rH; rr = float(np.interp(xh + u, xs, r)) + lift_
        return np.array([xh + u, rr * math.cos(a), rr * math.sin(a)])
    ent = M(); cone = M()
    rim = np.array([on_surface(rh * math.cos(b), rh * math.sin(b), 0.003) for b in np.linspace(0, TAU, 48, endpoint=False)])
    tube(ent, rim, 0.0026, sides=6, closed=True, vscale=8)
    rope_ring(ent, rim, 0.0032, strands=1, twists=26, sides=4)
    D = 0.06; rt = 0.007
    def cone_pt(b, s_):
        base = on_surface(rh * math.cos(b), rh * math.sin(b), 0.001)
        tipc = cH - nrm * D + rt * (math.cos(b) * ax + math.sin(b) * tang)
        return base + (tipc - base) * s_
    NS = 18
    for k in range(NS):
        b = TAU * k / NS + rng.normal(0, 0.03)
        ss = np.linspace(-0.25 - 0.2 * rng.random(), 1, 16)  # s < 0: past the rim, outside the trap
        pts = np.array([cone_pt(b, s_) for s_ in ss])
        ctr = np.array([cH - nrm * D * s_ for s_ in ss])
        up = pts - ctr; up /= np.linalg.norm(up, axis=1, keepdims=True)
        tube(cone, pts, 0, up=up, rect=(0.0045, 0.0014), vscale=1.2, uoff=rng.random())
        p1 = pts[-1]; p2 = p1 + (p1 - pts[-3]) / np.linalg.norm(p1 - pts[-3]) * 0.010
        tube(cone, np.linspace(p1, p2, 4), np.linspace(0.0011, 0.0004, 4), sides=4)
    for s_ in (0.35, 0.65, 0.95):
        tube(ent, np.array([cone_pt(b, s_) for b in np.linspace(0, TAU, 36, endpoint=False)]), 0.0012, sides=4, closed=True)
    # lid at the right end: parallel sticks, two cords across, a ring, ties to the last band
    lid = M(); cord = M(); Rl = r[-1] - 0.002; xl = L + 0.003
    ys = np.arange(-Rl + 0.0045, Rl, 0.0092)
    for y in ys:
        hz = math.sqrt(max(Rl ** 2 - y ** 2, 0)) * (0.96 + 0.08 * rng.random())
        tube(lid, np.array([[xl + rng.normal(0, 0.0012), y, -hz], [xl + rng.normal(0, 0.0012), y, hz]]), 0.0042, sides=6, vscale=2, uoff=rng.random())
    for zc in (-0.010, 0.010):
        pts = [[xl + 0.0047 * (1 if (i + (zc > 0)) % 2 else -1), y, zc] for i, y in enumerate(ys)]
        tube(cord, np.array(pts), 0.0015, sides=4)
    tube(cord, ring_pts(Rl + 0.002, x=xl, n=64), 0.003, sides=5, closed=True)
    for bb in np.linspace(0, TAU, 8, endpoint=False):
        p0 = np.array([xl, (Rl + 0.003) * math.cos(bb), (Rl + 0.003) * math.sin(bb)])
        x1 = 0.96 * L; r1 = float(np.interp(x1, xs, r)) + 0.004
        p1 = np.array([x1, r1 * math.cos(bb + 0.1), r1 * math.sin(bb + 0.1)])
        tube(cord, np.linspace(p0, p1, 4), 0.0012, sides=4)
    obj("tru_slats", sl, M_bamboo((1.05, 0.95, 0.85)))
    obj("tru_bands", bands, M_rattan())
    obj("tru_tip", tip, M_rattan())
    obj("tru_cone", cone, M_bamboo((0.95, 0.85, 0.72)))
    obj("tru_entrance", ent, M_rattan((1.1, 1.0, 0.9)))
    obj("tru_lid", lid, M_bamboo((1.1, 1.0, 0.9)))
    obj("tru_lid_cord", cord, M_rattan((1.2, 1.05, 0.9)))
    lift(r.max() + 0.006)
    return "horiz"


def chhnang():
    """ឆ្នាំងដី: clay pot. From the photo (view 35 deg from above, measured on the lip ellipse): lip radius 0.86 of the
    body radius; widest at mid-height; 0.66 R below the widest line (a flattened round bottom), 0.68 R above it to the lip."""
    R = 0.13
    zw = 0.66 * R
    out = []
    for a in np.linspace(-90, 0, 14):                       # flattened round bottom up to the widest line
        out.append((R * math.cos(math.radians(a)), zw + zw * math.sin(math.radians(a))))
    out = [(max(0.0, r), z) for r, z in out]
    out += [(0.985 * R, zw + 0.15 * R), (0.95 * R, zw + 0.30 * R), (0.88 * R, zw + 0.45 * R), (0.81 * R, zw + 0.56 * R),
            (0.79 * R, zw + 0.62 * R), (0.82 * R, zw + 0.665 * R), (0.86 * R, zw + 0.69 * R), (0.875 * R, zw + 0.715 * R)]
    zl = zw + 0.715 * R
    inn = [(0.83 * R, zl + 0.002), (0.78 * R, zl - 0.010), (0.745 * R, zw + 0.58 * R), (0.80 * R, zw + 0.45 * R),
           (0.93 * R, zw + 0.20 * R), (0.95 * R, zw), (0.80 * R, zw * 0.45), (0.45 * R, zw * 0.12), (0.0, 0.008)]
    pot = M(); lathe(pot, out + inn, segs=96, vscale=2.5)
    lid = M()                                                  # lid sits inside the lip, low dome, small knob
    zr = zl - 0.012
    lathe(lid, [(0.0, zr + 0.040), (0.006, zr + 0.040), (0.009, zr + 0.034), (0.012, zr + 0.028), (0.03, zr + 0.024),
                (0.06, zr + 0.017), (0.085, zr + 0.009), (0.80 * R, zr + 0.003), (0.80 * R, zr - 0.002), (0.07, zr + 0.006),
                (0.03, zr + 0.014), (0.0, zr + 0.016)], segs=96, vscale=2.5)
    obj("pot_body", pot, mat("clay", "clay.png", 0.85))
    obj("pot_lid", lid, mat("clay", "clay.png", 0.85))
    return "pot"


def stadium(name, length, width, height, z0, material, cx=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=width / 2, depth=height, location=(0, 0, 0))
    o = bpy.context.active_object
    bm = bmesh.new(); bm.from_mesh(o.data)
    for v in bm.verts:
        v.co.x += (length / 2 - width / 2) * (1 if v.co.x > 0 else -1)
    bm.to_mesh(o.data); bm.free()
    o.location = (cx, 0, z0 + height / 2); o.name = name
    for c in o.users_collection:
        c.objects.unlink(o)
    coll().objects.link(o); bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True)
    if material:
        o.data.materials.append(material)
    return o


def tbal():
    """ត្បាល់កិនម្សៅ: stone flour mill. From the photo: base 0.40 m across with a broad raised rim round a grooved
    grinding floor (0.67 of the base) and a wide spout; the runner is 0.62 of the base across, so it sits inside the rim;
    its two lugs span 2.4 times its width; a wooden peg about 0.65 of the base long."""
    st = mat("stone", "stone.png", 0.9)
    RB = 0.20; RI = 0.135; HB = 0.085
    base = prim("cylinder", "tbal_base", st, vertices=96, radius=RB, depth=HB, loc=(0, 0, HB / 2))
    sp = stadium("_spout", 0.30, 0.17, HB - 0.01, 0.0, None, cx=0.17)
    sp.rotation_euler.z = math.radians(-62); bpy.context.view_layer.objects.active = sp
    bpy.ops.object.transform_apply(rotation=True)
    boolean(base, sp, "UNION")
    cut = prim("cylinder", "_basin", None, vertices=96, radius=RI, depth=0.04, loc=(0, 0, HB + 0.02 - 0.022))
    boolean(base, cut)
    ch = stadium("_chan", 0.30, 0.10, 0.04, HB - 0.025, None, cx=0.19)
    ch.rotation_euler.z = math.radians(-62); bpy.context.view_layer.objects.active = ch
    bpy.ops.object.transform_apply(rotation=True)
    boolean(base, ch)
    for k in range(22):
        a = TAU * k / 22
        g = prim("cube", "_g", None, loc=(0.07 * math.cos(a), 0.07 * math.sin(a), HB - 0.022), rot=(0, 0, a), size=1.0,
                 scale=(0.12, 0.003, 0.005))
        boolean(base, g)
    peg = prim("cube", "tbal_peg", st, loc=(0, 0, HB - 0.022 + 0.012), size=1, scale=(0.02, 0.02, 0.028))
    boolean(base, peg, "UNION")
    X, Y = 0.0, 0.0; RR = 0.62 * RB
    run = prim("cylinder", "tbal_runner", st, vertices=96, radius=RR, depth=0.10, loc=(X, Y, 0.05))
    lug = stadium("_lug", 2.4 * 2 * RR, 0.11, 0.065, 0.0, None, cx=X)
    lug.location.y = Y; bpy.context.view_layer.objects.active = lug; bpy.ops.object.transform_apply(location=True)
    boolean(run, lug, "UNION")
    hop = prim("uv_sphere", "_hop", None, loc=(X, Y, 0.10 + 0.05), segments=64, ring_count=32, radius=1, scale=(0.105, 0.105, 0.075))
    boolean(run, hop)
    hole = prim("cylinder", "_h", None, vertices=32, radius=0.014, depth=0.3, loc=(X, Y, 0.05))
    boolean(run, hole)
    span = 2.4 * RR
    for s in (-1, 1):
        h = prim("cylinder", "_lh", None, vertices=32, radius=0.014, depth=0.3, loc=(X + s * (span - 0.045), Y, 0.03))
        boolean(run, h)
        for k in range(8):
            xx = X + s * (RR + 0.012 + k * 0.016)
            for sy in (-1, 1):
                g = prim("cube", "_c", None, loc=(xx, Y + sy * 0.022, 0.065), rot=(0, 0, sy * s * 0.7), size=1,
                         scale=(0.03, 0.003, 0.006))
                boolean(run, g)
    bpy.context.view_layer.objects.active = run
    run.rotation_euler.z = math.radians(-54); run.location = (0.47, 0.02, 0)
    stick = M()
    lathe(stick, [(0, 0), (0.007, 0.003), (0.0085, 0.03), (0.008, 0.25), (0.006, 0.26), (0, 0.262)], segs=16, axis="x")
    so = obj("tbal_stick", stick, mat("wood", "wood.png", 0.6, (1.15, 0.8, 0.7)))
    so.location = (0.27, -0.14, 0.0085); so.rotation_euler.z = math.radians(-59)
    for o in (base, run):
        box_uv(o, 3.0)
        for p in o.data.polygons:
            p.use_smooth = False
    return "low"


def angrut():
    """អង្រុត: plunge basket. From the photo (seen nearly side-on): height 2.3 x the bottom radius, top radius 0.26 of
    the bottom, a bell-shaped (convex) side; stakes run past the bottom ring as points."""
    Rb = 0.33; H = 2.3 * Rb
    S = [0, 0.25, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90, 1.0]
    F = [1.0, 0.96, 0.88, 0.80, 0.69, 0.57, 0.45, 0.34, 0.26]
    rad = lambda z: Rb * float(np.interp(z / H, S, F))
    rods = M(); N = 78
    for k in range(N):
        a = TAU * k / N + rng.normal(0, 0.005)
        zs = np.linspace(-0.045, H + 0.02, 44)
        rr = np.array([rad(max(z, 0)) + (min(z, 0) * -0.25) for z in zs])
        pts = np.stack([rr * np.cos(a), rr * np.sin(a), zs], 1)
        thick = np.where(zs < 0, 0.0048 * np.clip((zs + 0.045) / 0.045, 0.08, 1), 0.0048)
        tube(rods, pts, thick, sides=5, vscale=1.5, uoff=rng.random())
    rings = M()
    for s in (0.02, 0.22, 0.47, 0.72, 0.985):
        z = s * H
        rope_ring(rings, ring_pts(rad(z) + 0.007, z=z, axis="z", n=160), 0.004, strands=2, twists=60)
    obj("angrut_stakes", rods, M_bamboo((0.55, 0.42, 0.34)))
    obj("angrut_rings", rings, M_rattan((0.8, 0.7, 0.6)))
    lift(0.045)
    return "tall"


def ladle():
    """កាបោយ: coconut-shell ladle. From the photo: the shell is 0.29 of the whole length across, cut well above its middle
    (opening 0.76 of its width); the handle is thin with a metal ferrule at the shell, swells towards the far end and
    ends in a turned point. Handle profile measured on the photo."""
    Lt = 0.44
    f = measured("ladle")
    Rs = 0.142 * Lt
    sh = M(); prof = []
    for a in np.linspace(-90, 40, 32):
        prof.append((Rs * math.cos(math.radians(a)), Rs * math.sin(math.radians(a))))
    for a in np.linspace(40, -90, 32):
        prof.append(((Rs - 0.005) * math.cos(math.radians(a)), (Rs - 0.005) * math.sin(math.radians(a)) + 0.0005))
    lathe(sh, prof, segs=72, vscale=3)
    so = obj("ladle_shell", sh, mat("coconut", "coconut.png", 0.55))
    so.rotation_euler.y = math.radians(-18)                      # opening turned a little towards the handle side
    x0 = 0.27 * Lt                                               # handle starts just inside the shell
    ts = np.linspace(0.29, 1.0, 60)
    hr = np.array([f(t) * Lt for t in ts]); hr = np.minimum(hr, 0.0135)
    hr[-1] = 0.0
    hz = (ts - 0.29) * Lt
    fer_n = int(np.searchsorted(ts, 0.385))
    h1 = M(); lathe(h1, [(0, -0.015)] + [(max(0.0085, hr[i]), hz[i]) for i in range(fer_n + 1)] + [(0, hz[fer_n] + 0.0005)], segs=24, axis="x")
    h2 = M(); lathe(h2, [(0, hz[fer_n] - 0.001)] + [(hr[i], hz[i]) for i in range(fer_n, len(ts))], segs=24, axis="x")
    fer = obj("ladle_ferrule", h1, mat("metal", None, 0.35, metal=1.0, color=(0.55, 0.53, 0.5)))
    wo = obj("ladle_handle", h2, mat("wood", "wood.png", 0.55, (1.15, 1.05, 0.95)))
    for o in (fer, wo):
        o.location = (Rs * 0.85, 0, 0.006); o.rotation_euler.y = math.radians(-6)
    lift(Rs)
    return "horiz"


def kantrong():
    """កន្ត្រងប្រហុក: prahok scoop-sieve. Shape fitted to the photo outline and its near rim line
    (ref/measured/kantrong_egg2.json: overlap 0.88, rim within 4 px): handle 0.44 of the length (where the photo shows the neck; fits as well as 0.50); an egg-shaped bag round
    the handle axis (widest 0.135 L from the axis at 0.70 of its length, section 0.79 as tall as wide) with the
    opening cut along its top (rim 44 deg either side of straight up), so the rim is narrower than the body and the
    bag hangs deep below it. Woven of lengthwise wefts and crosswise stakes, lined inside with coarse dark fibre; rim
    of two canes lashed together; handle a bundle of sticks that splay out under the basket."""
    Lt = 0.80; a = 0.44; Rm = 0.135 * Lt; c = 0.70; qw = 1.0; th0 = 0.762; ez = 0.786; beta = 0.0
    Lb = (1 - a) * Lt; Lh = a * Lt
    def prof(s, Mx, q):
        s = np.asarray(s, float)
        return np.where(s < c, Mx * (np.clip(s, 0, 1) / c) ** q, Mx * np.sqrt(np.clip(1 - ((s - c) / (1 - c)) ** 2, 0, 1)))
    def S(s, ph):                                            # s 0 neck .. 1 far tip; ph 0..pi round the bag, rim to rim
        s = np.asarray(s, float); ph = np.asarray(ph, float)
        th = th0 + ph / math.pi * (TAU - 2 * th0); R = prof(s, Rm, qw)
        return np.stack([s * Lb + 0 * ph, R * np.sin(th), ez * R * np.cos(th)], -1)
    def Nrm(s, ph, e=1e-3):                                  # outward normal by finite differences
        ds = S(np.clip(s + e, 0, 1), ph) - S(np.clip(s - e, 0, 1), ph)
        dp = S(s, ph + e) - S(s, ph - e)
        n = np.cross(ds, dp); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
        return n
    # wefts: lengthwise strips at phi spaced evenly by arc length across the widest section
    phf = np.linspace(0.0, math.pi, 2001); P = S(np.full_like(phf, c), phf)
    arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    NW, NS = 64, 92
    phw = np.interp(np.linspace(0, arc[-1], NW + 2)[1:-1], arc, phf)
    sst = np.linspace(0.02, 0.985, NS)                       # stake positions along the basket
    we = M(); st = M(); ln = M()
    ss = np.linspace(0.012, 0.999, 170)
    for j, ph in enumerate(phw):
        pts = S(ss, np.full_like(ss, ph)); n = Nrm(ss, np.full_like(ss, ph))
        wob = 0.0009 * np.cos(math.pi * np.interp(ss, sst, np.arange(NS)) + math.pi * (j % 2))
        tube(we, pts + n * (0.0016 + wob[:, None]), 0, up=n, rect=(0.0034, 0.0010), vscale=1.0, uoff=rng.random())
    pp = np.linspace(0.0, math.pi, 90)
    for i, s0 in enumerate(sst):
        pts = S(np.full_like(pp, s0), pp); n = Nrm(np.full_like(pp, s0), pp)
        wob = 0.0009 * np.cos(math.pi * np.interp(pp, phw, np.arange(NW)) + math.pi * (i % 2 + 1))
        tube(st, pts + n * (0.0016 + wob[:, None]), 0.0009, sides=4, vscale=6)
    # lining inside: coarse fibre, a thin shell just inside the weave
    sg, pg = np.meshgrid(np.linspace(0.005, 0.999, 72), np.linspace(0.0, math.pi, 50), indexing="ij")
    L0 = S(sg, pg) - Nrm(sg, pg) * 0.0008
    U = np.stack([pg / math.pi * 2.0, sg * 4.0], -1)
    ln.grid(L0, U)
    # rim: two canes, outer and inner, with lashings
    sr = np.linspace(0, 1, 120)
    side = lambda ph: S(sr, np.full_like(sr, ph))
    loop = np.vstack([side(0.0), side(math.pi)[::-1][1:-1]])
    cen = np.array([Lb * 0.5, 0, 0])
    def offset(lp, d, dz):
        out = lp.copy(); v = lp[:, :2] - np.array([Lb * 0.45, 0]); v[:, 0] *= 0.35
        v /= np.linalg.norm(v, axis=1, keepdims=True) + 1e-9
        out[:, :2] += v * d; out[:, 2] += dz; return out
    rim = M()
    tube(rim, offset(loop, 0.0042, 0.004), 0.0048, sides=8, closed=True, vscale=10)
    tube(rim, offset(loop, -0.0040, 0.003), 0.0042, sides=8, closed=True, vscale=10, uoff=0.3)
    wl = offset(loop, 0.0, 0.0035)
    keep = np.linalg.norm(wl[:, :2], axis=1) > 0.05            # no lashings right at the neck
    lash = M(); wraps(lash, wl[keep], 6, 0.0082, rad=0.0016, turns=2)
    # handle: a bundle of sticks, tilted a little down towards its end, splaying out under the basket
    hd = M(); cb, sb = math.cos(beta), math.sin(beta)
    def tilt(x, y, z):                                       # x <= 0 on the handle
        return np.stack([x * cb - z * sb, y, x * sb + z * cb], -1)
    hr = lambda x: 0.0105 + 0.0045 * (1 + x / Lh) ** 2         # bundle radius, thicker towards the basket
    NB = 18
    for b in range(NB):
        ang = TAU * b / NB * 1.0 + rng.normal(0, 0.05); rf = 0.35 + 0.6 * ((b * 7) % NB) / NB
        xh = np.linspace(-Lh, -0.005, 40)
        hp = tilt(xh, rf * hr(xh) * np.cos(ang), rf * hr(xh) * np.sin(ang))
        phs = 0.18 * math.pi + 0.64 * math.pi * b / (NB - 1)
        sb_ = np.linspace(0.015, 0.22 + 0.1 * rng.random(), 14)
        bp = S(sb_, np.full_like(sb_, phs)) + Nrm(sb_, np.full_like(sb_, phs)) * 0.0035
        tube(hd, np.vstack([hp, bp]), np.concatenate([np.full(40, 0.0023), np.linspace(0.0023, 0.0015, 14)]), sides=5, vscale=2, uoff=rng.random())
    for sgn in (1, -1):                                      # the two rim canes run on down the handle
        xh = np.linspace(-Lh * 0.97, -0.004, 30)
        hp = tilt(xh, sgn * hr(xh) * 0.55, hr(xh) * 0.55)
        tube(hd, np.vstack([hp, offset(loop, 0.0042, 0.004)[:1] * 0 + np.array([[0.004, sgn * 0.006, 0.002]])]), 0.0042, sides=6, vscale=3)
    bind = M()
    def band(x0, x1, pitch, rad=0.0017):                     # a spiral wrap round the bundle
        n = max(int((x1 - x0) / pitch * 16), 16); x = np.linspace(x0, x1, n); t = (x - x0) / pitch * TAU
        r = hr(x) + 0.0028
        tube(bind, tilt(x, r * np.cos(t), r * np.sin(t)), rad, sides=4, vscale=3)
    band(-Lh, -Lh + 0.018, 0.0036, 0.0024)                   # knob at the end
    band(-Lh + 0.065, -Lh + 0.175, 0.0042)                   # long grip wrap
    band(-0.035, -0.012, 0.0040)                             # band before the neck
    for x in (-Lh + 0.10, -Lh + 0.14):                       # a couple of raised rings on the grip
        t = np.linspace(0, TAU, 33); r = hr(x) + 0.0045
        tube(bind, tilt(np.full_like(t, x), r * np.cos(t), r * np.sin(t)), 0.0019, sides=4, closed=False)
    obj("kantrong_wefts", we, M_rattan((1.2, 1.05, 0.88)))
    obj("kantrong_stakes", st, M_rattan((1.05, 0.9, 0.72)))
    obj("kantrong_lining", ln, mat("fibre", "fibre.png", 0.9))
    obj("kantrong_rim", rim, M_rattan((1.25, 1.1, 0.95)))
    obj("kantrong_lashing", lash, M_rattan((1.1, 0.95, 0.78)))
    obj("kantrong_handle", hd, M_bamboo((1.0, 0.92, 0.8)))
    obj("kantrong_bind", bind, M_rattan((1.25, 1.1, 0.95)))
    lift(ez * Rm + 0.012)
    return "horiz"


def lon():
    """លាន់: cylinder fish trap. From the photo: radius 0.15 of the length, tapering to 0.11 at the far end; ring
    positions read from the photo; crossing cords between the middle rings. The far (right) end is closed by a round
    lid of parallel sticks lashed together and tied in, and so is the near end. Near the middle, on the front a little
    below the axis, a round side entrance (about 6.5 cm across): a woven cone pointing inwards to a narrow mouth, so
    fish get in, not out."""
    L = 0.62
    f = measured("lon", clamp=(0.10, 0.95))
    xs = np.linspace(0, 0.95 * L, 120)
    r = np.array([f(x / L) * L for x in xs])
    xe = np.linspace(0.95 * L, L, 8); re = np.full(8, r[-1])
    xs = np.concatenate([xs, xe[1:]]); r = np.concatenate([r, re[1:]])
    # side entrance: centre on the surface at t 0.55, 29 deg below the front (-y) direction
    xh = 0.55 * L; ah = math.atan2(-math.sin(math.radians(29)), -math.cos(math.radians(29))); rh = 0.033
    rH = float(np.interp(xh, xs, r))
    sl = M(); N = 42
    for k in range(N):
        a = TAU * k / N + rng.normal(0, 0.01)
        da = (a - ah + math.pi) % TAU - math.pi
        inside = ((xs - xh) / rh) ** 2 + (rH * da / rh) ** 2 < 1.0
        segs, cur = [], []
        for i, ins in enumerate(inside):
            if ins:
                if len(cur) > 1: segs.append(cur)
                cur = []
            else:
                cur.append(i)
        if len(cur) > 1: segs.append(cur)
        uo = rng.random()
        for sg in segs:
            xx, rr = xs[sg], r[sg]
            pts = np.stack([xx, rr * np.cos(a), rr * np.sin(a)], 1)
            up = np.stack([np.zeros_like(xx), np.full_like(xx, math.cos(a)), np.full_like(xx, math.sin(a))], 1)
            tube(sl, pts, 0, up=up, rect=(0.0085, 0.0025), vscale=1.2, uoff=uo)
        for xe0, re0, sg in ((L, r[-1], 1), (0.0, r[0], -1)):       # slat ends: long at the far end, short at the near end
            ex = np.array([[xe0, re0 * math.cos(a), re0 * math.sin(a)], [xe0 + sg * ((0.018 + 0.012 * rng.random()) if sg > 0 else 0.006), re0 * math.cos(a), re0 * math.sin(a)]])
            tube(sl, ex, 0.002, sides=4)
    # side entrance: a woven cone of flat strips pointing inwards, with a narrow mouth at its tip
    nrm = np.array([0, math.cos(ah), math.sin(ah)]); tang = np.array([0, -math.sin(ah), math.cos(ah)]); ax = np.array([1.0, 0, 0])
    cH = np.array([xh, 0, 0]) + nrm * rH
    def on_surface(u, v, lift=0.0):               # u along the axis, v round the surface (metres)
        a = ah + v / rH
        return np.array([xh + u, (rH + lift) * math.cos(a), (rH + lift) * math.sin(a)])
    ent = M(); cone = M()
    rim = np.array([on_surface(rh * math.cos(b), rh * math.sin(b), 0.003) for b in np.linspace(0, TAU, 48, endpoint=False)])
    tube(ent, rim, 0.0028, sides=6, closed=True, vscale=8)
    rope_ring(ent, rim, 0.0036, strands=1, twists=30, sides=4)
    D = 0.075; rt = 0.009                                    # cone depth inwards, radius of the narrow tip
    def cone_pt(b, s):                                       # s 0 at the rim, 1 at the tip
        base = on_surface(rh * math.cos(b), rh * math.sin(b), 0.001)
        tipc = cH - nrm * D + rt * (math.cos(b) * ax + math.sin(b) * tang)
        return base + (tipc - base) * s
    NS = 22
    for k in range(NS):                                      # flat strips from the rim to the tip
        b = TAU * k / NS + rng.normal(0, 0.02)
        ss = np.linspace(0, 1, 14)
        pts = np.array([cone_pt(b, s) for s in ss])
        ctr = np.array([cH - nrm * D * s for s in ss])
        up = pts - ctr; up /= np.linalg.norm(up, axis=1, keepdims=True)
        tube(cone, pts, 0, up=up, rect=(0.0052, 0.0016), vscale=1.2, uoff=rng.random())
        p1 = pts[-1]; p2 = p1 + (p1 - pts[-3]) / np.linalg.norm(p1 - pts[-3]) * 0.012   # sharp ends past the tip
        tube(cone, np.linspace(p1, p2, 4), np.linspace(0.0012, 0.0004, 4), sides=4)
    for s in (0.3, 0.55, 0.8, 0.97):                         # rings woven round the cone
        tube(ent, np.array([cone_pt(b, s) for b in np.linspace(0, TAU, 40, endpoint=False)]), 0.0013, sides=4, closed=True)
    for k in range(9):                                       # loose ties round the entrance, as in the photo
        b = rng.uniform(0, TAU); p0 = on_surface((rh + 0.004) * math.cos(b), (rh + 0.004) * math.sin(b), 0.004)
        b2 = b + rng.normal(0, 0.9); d = rng.uniform(0.015, 0.05)
        p1 = on_surface((rh + d) * math.cos(b2), (rh + d) * math.sin(b2), 0.004)
        mid = (p0 + p1) / 2 + nrm * 0.004
        tube(ent, np.array([p0, mid, p1]), 0.0012, sides=4)
    bd = M()
    for t, n in ((0.03, 3), (0.20, 3), (0.37, 3), (0.69, 3), (0.77, 2), (0.89, 3), (0.94, 3)):
        for j in range(n):
            xx = t * L + j * 0.0055
            tube(bd, ring_pts(np.interp(xx, xs, r) + 0.0028, x=xx, n=64), 0.0026, sides=5, closed=True)
    for k in range(6):
        a0 = TAU * k / 6
        for sgn in (1, -1):
            x = np.linspace(0.37 * L, 0.77 * L, 30); a = a0 + sgn * np.linspace(0, 1.0, 30)
            rr = np.interp(x, xs, r) + 0.003
            P = np.stack([x, rr * np.cos(a), rr * np.sin(a)], 1)
            da = (a - ah + math.pi) % TAU - math.pi
            keep = ((x - xh) / (rh + 0.006)) ** 2 + (rr * da / (rh + 0.006)) ** 2 > 1.0
            idx = np.where(keep)[0]
            for sg in np.split(idx, np.where(np.diff(idx) > 1)[0] + 1):
                if len(sg) > 1:
                    tube(bd, P[sg], 0.0013, sides=4)
    # a lid at each end: parallel sticks side by side, cut round, two cords across, a ring round it, ties to the band
    lid = M(); cord = M()
    for xl, Rl, xb, rb in ((L + 0.004, r[-1] - 0.002, 0.94 * L, r[-1]), (-0.004, r[0] - 0.002, 0.045 * L, float(np.interp(0.045 * L, xs, r)))):
        ys = np.arange(-Rl + 0.0045, Rl, 0.0092)
        for y in ys:
            hz = math.sqrt(max(Rl ** 2 - y ** 2, 0)) * (0.96 + 0.08 * rng.random())
            tube(lid, np.array([[xl + rng.normal(0, 0.0015), y, -hz], [xl + rng.normal(0, 0.0015), y, hz]]), 0.0043, sides=6, vscale=2, uoff=rng.random())
        for zc in (-0.012, 0.012):
            pts = [[xl + 0.0048 * (1 if (i + (zc > 0)) % 2 else -1), y, zc] for i, y in enumerate(ys)]
            tube(cord, np.array(pts), 0.0016, sides=4)
        tube(cord, ring_pts(Rl + 0.002, x=xl, n=64), 0.0032, sides=5, closed=True)
        for bb in np.linspace(0, TAU, 9, endpoint=False):
            p0 = np.array([xl, (Rl + 0.003) * math.cos(bb), (Rl + 0.003) * math.sin(bb)])
            p1 = np.array([xb, (rb + 0.004) * math.cos(bb + 0.1), (rb + 0.004) * math.sin(bb + 0.1)])
            tube(cord, np.linspace(p0, p1, 4), 0.0013, sides=4)
    obj("lon_slats", sl, M_bamboo((1.05, 0.98, 0.9)))
    obj("lon_cone", cone, M_bamboo((0.95, 0.85, 0.72)))
    obj("lon_entrance", ent, M_rattan((1.1, 1.0, 0.9)))
    obj("lon_bands", bd, M_rattan((1.1, 1.0, 0.9)))
    obj("lon_lid", lid, M_bamboo((1.1, 1.0, 0.9)))
    obj("lon_lid_cord", cord, M_rattan((1.2, 1.05, 0.9)))
    lift(r.max() + 0.005)
    return "horiz"

def lu():
    """ទ្រូរង្វើល: tall upright trap. From the photo: straight lower part (radius 0.166 of the height), narrowest just above
    the middle, flaring to 0.265 at the top ring; stakes run 0.05 H past the top ring; ring heights read from the photo;
    a woven inner funnel fills the lower half."""
    H = 0.86
    S = [0.0, 0.13, 0.39, 0.53, 0.69, 0.85, 1.0]
    F = [0.156, 0.159, 0.165, 0.165, 0.193, 0.221, 0.249]      # measured on the photo, less 6 % for the rings outside
    rad = lambda z: H * float(np.interp(z / H, S, F))
    rods = M(); N = 66
    for k in range(N):
        a = TAU * k / N + rng.normal(0, 0.006)
        zs = np.linspace(0, H + 0.05 * H, 50)
        rr = np.array([rad(min(z, H)) + max(0, z - H) * 0.35 for z in zs])
        tube(rods, np.stack([rr * np.cos(a), rr * np.sin(a), zs], 1), 0.0032, sides=5, vscale=1.5, uoff=rng.random())
    rings = M()
    for s in (0.0, 0.22, 0.39, 0.53, 0.69, 0.85, 1.0):
        z = max(0.006, min(H - 0.004, s * H))
        rope_ring(rings, ring_pts(rad(z) + 0.0045, z=z, axis="z", n=160), 0.0026, strands=2, twists=70)
    inner = M()
    zs = np.linspace(0.02, 0.50 * H, 60); rr = np.interp(zs, [0.02, 0.50 * H], [rad(0.02) - 0.008, 0.05])
    ds = np.hypot(np.gradient(zs), np.gradient(rr)); phi = np.cumsum(ds / rr) * math.tan(math.radians(40))
    for sgn in (1, -1):
        for k in range(26):
            th = TAU * k / 26 + sgn * phi
            tube(inner, np.stack([rr * np.cos(th), rr * np.sin(th), zs], 1), 0.0018, sides=4, vscale=6)
    obj("lu_stakes", rods, M_bamboo((0.75, 0.6, 0.5)))
    obj("lu_rings", rings, M_rattan((1.1, 1.0, 0.9)))
    obj("lu_funnel", inner, M_bamboo((0.6, 0.48, 0.38)))
    return "tall"


def rohat():
    """រហាត់អំបោះ: yarn reel. From the photo (base taken as 0.60 m): base beam 0.12 m high; posts 0.47 m apart and
    0.46 m tall, wider at the foot; the axle runs through the post tops; each hub carries three crossed sticks (six arms
    reaching 0.38 m); cords join the arm tips; the skein hangs round the reel."""
    wd = mat("wood_old", "wood_old.png", 0.8)
    BL, BH, BD = 0.60, 0.12, 0.13
    beam = prim("cube", "rohat_base", wd, loc=(0, 0, BH / 2), size=1, scale=(BL, BD, BH))
    for s in (-1, 1):
        c = prim("cube", "_ch", None, loc=(s * (BL / 2 + 0.01), 0, BH + 0.01), rot=(0, s * 0.5, 0), size=1, scale=(0.07, 0.3, 0.07))
        boolean(beam, c)
    posts = []
    PX = 0.235; PH = 0.46
    for s in (-1, 1):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.5))
        p = bpy.context.active_object; p.name = "rohat_post"
        bm = bmesh.new(); bm.from_mesh(p.data)
        for v in bm.verts:
            v.co.z += 0.5
            k = 1.15 - 0.35 * v.co.z           # taper: wider at the foot
            v.co.x *= 0.045 * k; v.co.y *= 0.055 * k
        bm.to_mesh(p.data); bm.free()
        p.scale = (1, 1, PH); p.location = (s * PX, 0, BH - 0.01)
        for c in p.users_collection:
            c.objects.unlink(p)
        coll().objects.link(p); bpy.context.view_layer.objects.active = p
        bpy.ops.object.transform_apply(location=True, scale=True)
        p.data.materials.append(wd)
        cap = prim("cube", "_cap", None, loc=(s * PX, 0, BH + PH + 0.03), rot=(0.6, 0, 0), size=1, scale=(0.08, 0.06, 0.06))
        boolean(p, cap)
        posts.append(p)
    for o in [beam] + posts:
        box_uv(o, 2.0)
    ZA = BH + PH - 0.03
    ax = M(); lathe(ax, [(0, -PX - 0.03), (0.009, -PX - 0.028), (0.009, PX + 0.028), (0, PX + 0.03)], segs=16, axis="x")
    obj("rohat_axle", ax, wd)
    sp = M(); cords = M(); tips = {}
    R = 0.38; rot0 = math.radians(85); HX = 0.17
    for hx in (-HX, HX):
        tube(sp, np.array([[hx - 0.025, 0, ZA], [hx + 0.025, 0, ZA]]), 0.018, sides=12)
        for k in range(3):                                   # three crossed sticks per hub = six arms
            a = rot0 + k * math.pi / 3 + (0.06 if hx > 0 else 0)
            p1 = np.array([hx, R * math.cos(a), ZA + R * math.sin(a)])
            p2 = np.array([hx, -R * 0.94 * math.cos(a), ZA - R * 0.94 * math.sin(a)])
            tube(sp, np.linspace(p1, p2, 10), 0.0065, sides=6, vscale=2)
            tips[(hx, 2 * k)] = p1; tips[(hx, 2 * k + 1)] = p2
    order = [0, 2, 4, 1, 3, 5]
    for hx in (-HX, HX):
        tube(cords, np.array([tips[(hx, k)] for k in order]), 0.0012, sides=4, closed=True)
    for k in range(6):
        tube(cords, np.linspace(tips[(-HX, k)], tips[(HX, k)], 4), 0.0012, sides=4)
    obj("rohat_spokes", sp, wd)
    obj("rohat_cords", cords, mat("cord", None, 0.8, color=(0.45, 0.36, 0.26)))
    sk = M()                                                 # skein round the reel, over the cords
    poly = np.array([tips[(0.0 if False else HX, k)] for k in order]); poly[:, 0] = 0
    ring = []
    for i in range(6):
        a, b = poly[i], poly[(i + 1) % 6]
        for u in np.linspace(0, 1, 30, endpoint=False):
            q = a + (b - a) * u
            sag = 0.03 * math.sin(math.pi * u) * (1 if (a[2] + b[2]) / 2 < ZA else -0.3)
            ring.append(q + np.array([0, 0, -abs(sag)]))
    ring = np.array(ring)
    c = ring.mean(0); ring = c + (ring - c) * 0.97
    for j in range(5):
        off = rng.normal(0, 0.007, 2)
        tube(sk, ring + np.array([off[0], off[1] * 0.3, off[1]]), 0.014, sides=8, closed=True, vscale=3, uoff=j * 0.2)
    obj("rohat_skein", sk, mat("yarn", "yarn.png", 0.95))
    return "tall"


def profile_fn(prof):
    prof = np.asarray(prof, float)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(prof, axis=0).T))]); s /= s[-1]
    return lambda rho: (np.interp(rho, s, prof[:, 0]), np.interp(rho, s, prof[:, 1]))


def surf(a, b, prof):
    pf = profile_fn(prof)
    def S(rho, th):
        rr, z = pf(np.clip(rho, 0, 1))
        return np.stack([a * rr * np.cos(th), b * rr * np.sin(th), z], -1)
    return S


def uv_to_surface(S, u, v):
    rho = np.hypot(u, v); th = np.arctan2(v, u)
    P = S(rho, th)
    e = 1e-3
    du = S(np.hypot(u + e, v), np.arctan2(v, u + e)) - P
    dv = S(np.hypot(u, v + e), np.arctan2(v + e, u)) - P
    n = np.cross(du, dv); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
    n *= np.where(n[..., 2:3] < 0, -1, 1)
    return P, n, rho


def weave_strips(m, S, n_strips, width, thick, amp, samples=120, rho_max=1.0):
    """Plain weave of flat strips crossing the bottom and turning up the sides, ends cut at rho_max."""
    cs = np.linspace(-1, 1, n_strips)
    pitch = cs[1] - cs[0]
    for dirn in (0, 1):
        for j, c in enumerate(cs):
            t = np.linspace(-1.05, 1.05, samples)
            u, v = (t, np.full_like(t, c)) if dirn == 0 else (np.full_like(t, c), t)
            P, n, rho = uv_to_surface(S, u, v)
            keep = rho <= rho_max
            if keep.sum() < 3:
                continue
            ph = math.pi * (t / pitch) + j * math.pi + dirn * math.pi
            P = P + n * (amp * np.sin(ph))[:, None]
            idx = np.where(keep)[0]
            P, n = P[idx[0]:idx[-1] + 1], n[idx[0]:idx[-1] + 1]
            tube(m, P, 0, up=n, rect=(width, thick), vscale=1.0, uoff=rng.random())


def solid_basket(name, S, texname, tint=None, thick=0.004, nr=48, nt=128, uv_cell=0.64):
    rho = np.linspace(0, 1, nr); th = np.linspace(0, TAU, nt + 1)
    R, T = np.meshgrid(th, rho)
    P = S(T, R)
    U = np.stack([P[..., 0] / uv_cell + P[..., 2] / uv_cell * 0.3, P[..., 1] / uv_cell + P[..., 2] / uv_cell], -1)
    m = M(); m.grid(P, U)
    o = obj(name, m, mat("twill", texname, 0.75, tint))
    md = o.modifiers.new("s", "SOLIDIFY"); md.thickness = thick; md.offset = 1.0; apply_mods(o)
    return o


def rim_loop(S, n=240, rho=1.0, dz=0.0, grow=1.0):
    th = TAU * np.arange(n) / n
    P = S(np.full(n, rho), th)
    P[:, :2] *= grow; P[:, 2] += dz
    return P


def wraps(m, loop, every, rr, rad=0.0022, turns=1):
    """Binding stitches round a rim at intervals."""
    T, N, B = frames(np.vstack([loop, loop[:1]]))
    for i in range(0, len(loop), every):
        for k in range(turns):
            p = loop[(i + k * 2) % len(loop)]
            a = np.linspace(0, TAU, 17)
            ring = p + rr * (np.cos(a)[:, None] * N[i] + np.sin(a)[:, None] * B[i]) + T[i] * (np.linspace(0, 0.006, 17)[:, None] - 0.003)
            tube(m, ring, rad, sides=4)


def kanchreng():
    """កញ្ច្រែង: shallow oval basket of wide bamboo strips in an open plain weave, a split-bamboo rim bound at intervals."""
    S = surf(0.23, 0.16, [(0, 0), (0.62, 0), (0.80, 0.02), (0.93, 0.055), (1.0, 0.085)])
    st = M(); weave_strips(st, S, 24, 0.0145, 0.0018, 0.0016, samples=140)
    obj("kanchreng_strips", st, mat("strip", "strip.png", 0.6))
    rim = M(); loop_o = rim_loop(S, dz=-0.004, grow=1.025); loop_i = rim_loop(S, dz=-0.004, grow=0.985)
    for lp in (loop_o, loop_i):
        up = np.zeros_like(lp); up[:, :2] = lp[:, :2] / np.linalg.norm(lp[:, :2], axis=1)[:, None]
        tube(rim, lp, 0, up=up, rect=(0.022, 0.005), closed=True, vscale=1.0)
    wraps(rim, rim_loop(S, dz=-0.004), 20, 0.014, 0.0018, turns=2)
    obj("kanchreng_rim", rim, M_bamboo((1.05, 0.95, 0.85)))
    return "tray"


def chang_er():
    """ចង្អេរ: large round flat tray, fine twill, a thick cane rim with small even stitches."""
    S = surf(0.39, 0.39, [(0, 0), (0.82, 0.006), (0.93, 0.02), (1.0, 0.045)])
    solid_basket("chang_er_tray", S, "twill.png", thick=0.004)
    rim = M(); stitched_rim(rim, rim_loop(S, n=480, dz=-0.002, grow=1.008), 0.0095, 0.014)
    obj("chang_er_rim", rim, M_rattan((1.35, 1.2, 1.05)))
    return "tray"


def lie():
    """ល្អី: deep round bowl basket in fine twill; depth 0.8 of the radius (from the photo, view 26 deg from above);
    a double cane rim bound with spaced diagonal stitches."""
    Rr = 0.24
    prof = [(0, 0), (0.25, 0.0)] + [(0.25 + 0.75 * math.sin(a), 0.8 * Rr * (1 - math.cos(a))) for a in np.linspace(0.05, math.pi / 2 * 0.98, 24)]
    S = surf(Rr, Rr, prof)
    solid_basket("lie_bowl", S, "twill.png", thick=0.004, uv_cell=0.45)
    rim = M()
    lp = rim_loop(S, n=360, dz=-0.004)
    for g in (1.022, 0.985):
        tube(rim, rim_loop(S, n=360, grow=g, dz=-0.004), 0.0055, sides=6, closed=True, vscale=6)
    T, N, B = frames(np.vstack([lp, lp[:1]]))
    for i in range(0, len(lp), 6):                           # diagonal stitches over both canes
        a = np.linspace(0, TAU, 13)
        ring = lp[i] + 0.0125 * (np.cos(a)[:, None] * N[i] + np.sin(a)[:, None] * B[i]) + T[i] * (np.linspace(-0.007, 0.007, 13)[:, None])
        tube(rim, ring, 0.0016, sides=4)
    obj("lie_rim", rim, M_rattan((1.5, 1.35, 1.1)))
    return "pot"


def scoop_geo(L, W, x0, pw, D, dq, O, sec, ox=3.0):
    """Open scoop basket. Front edge straight along y at x = 0 (on the stick); plan outline straight-sided, then
    rounding to the back at x = L; the floor meets the stick at the front and deepens to a pocket at the back,
    which bulges back past the rim by O. Returns P(x, ph) with ph 0..pi across the section (ph 0 = +y rim)."""
    def w(x):
        s = np.clip((x - x0) / (L - x0), 0, 1)
        return W / 2 * np.clip(1 - s ** pw, 0, 1) ** (1 / pw)
    def P(x, ph):
        x = np.asarray(x, float); ph = np.asarray(ph, float)
        sp = np.abs(np.sin(ph)) ** sec; d = D * np.clip(x / L, 0, 1) ** dq
        return np.stack(np.broadcast_arrays(x + O * np.clip(x / L, 0, 1) ** ox * sp, w(x) * np.cos(ph), -d * sp), -1)
    return P


def scoop_build(name, P, L, W, n_str, str_rect, sp, wv_r, amp, tint_body, tint_str, tint_rim, r_rim, stick_r,
                stick_over, wrap_every, stick=True):
    TM = dict(twill=(169, 116, 64), strip=(179, 127, 72), rattan=(110, 69, 33), bamboo=(152, 107, 59))
    tn = lambda tex, rgb: tuple(round(c / m, 3) for c, m in zip(rgb, TM[tex]))
    def nrm(x, ph, e=1e-3):
        a = P(x + e, ph) - P(x - e, ph); b = P(x, ph + e) - P(x, ph - e)
        n = np.cross(a, b); n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
        return n
    xs = np.linspace(0, L, 140); phs = np.linspace(0, math.pi, 120)
    G = P(xs[:, None], phs[None, :])
    Uv = np.stack(np.meshgrid(phs / math.pi * 6, xs / 0.12, indexing="xy"), -1)
    m = M(); m.grid(G, Uv)
    o = obj(name + "_body", m, mat("twill", "twill.png", 0.8, tn("twill", tint_body)))
    md = o.modifiers.new("s", "SOLIDIFY"); md.thickness = 0.003; md.offset = 0.0; apply_mods(o)
    s_ = int(np.sign(nrm(L * 0.6, math.pi / 2)[2]))          # make the normal point out (down, at the bottom)
    N = lambda x, ph: -s_ * nrm(x, ph)
    stv = M(); wv = M()
    ks = np.arccos(1 - 2 * (np.arange(n_str) + 0.5) / n_str)    # strands evenly spaced across the front
    xx = np.linspace(0.002, L * 0.995, 220)
    for k, ph in enumerate(ks):                               # main strands, front to back, meeting at the pocket
        pts = P(xx, ph); nn = N(xx, np.full_like(xx, ph))
        off = amp * np.cos(math.pi * xx / sp + k * math.pi)
        for sd in (-1, 1):
            tube(stv, pts + nn * (sd * off[:, None]) + sd * nn * 0.0026, 0, up=nn, rect=str_rect, vscale=1.0, uoff=rng.random())
    pp = np.linspace(0.01, math.pi - 0.01, 160)
    for j, x in enumerate(np.arange(sp * 0.6, L * 0.985, sp)):   # cross weavers, over and under the strands
        pts = P(np.full_like(pp, x), pp); nn = N(np.full_like(pp, x), pp)
        kk = n_str * (1 - np.cos(pp)) / 2
        off = -amp * np.cos(math.pi * kk + j * math.pi) * np.cos(math.pi * x / sp + j * math.pi) * 0 \
              - amp * np.cos(math.pi * (kk - 0.5)) * (1 if j % 2 else -1)
        for sd in (-1, 1):
            tube(wv, pts + nn * (sd * off[:, None]) + sd * nn * 0.0026, wv_r, sides=4, vscale=2, uoff=rng.random())
    obj(name + "_strands", stv, mat("strip", "strip.png", 0.65, tn("strip", tint_str)))
    obj(name + "_weave", wv, mat("strip", "strip.png", 0.65, tn("strip", tuple(c * 0.93 for c in tint_str))))
    rim = M(); lash = M()
    xr = np.linspace(0, L, 160)
    edge = np.vstack([P(xr, math.pi), P(xr[::-1], 0.0)[1:]]) + np.array([0, 0, 0.003])
    tube(rim, edge, r_rim, sides=7, vscale=4)
    tube(rim, edge * np.array([1, 0.985, 1]) + np.array([0.004, 0, -0.008]), r_rim * 0.7, sides=6, vscale=4)
    wraps(lash, edge[3:-3], wrap_every, r_rim + 0.002, rad=0.0014, turns=2)
    yy = W / 2 + stick_over
    if stick:
        tube(rim, np.array([[-stick_r * 0.9, -yy, 0.004], [-stick_r * 0.9, yy, 0.004]]), stick_r, sides=10, vscale=2)
    else:                                                     # no bar: the rim cane closes along the front edge
        front = np.stack([np.zeros(40), np.linspace(W / 2, -W / 2, 40), np.full(40, 0.003)], 1)
        tube(rim, front, r_rim, sides=7, vscale=4)
        wraps(lash, front[1:-1], wrap_every, r_rim + 0.002, rad=0.0014, turns=2)
    for dx in (0.010, 0.020):                                 # front strip: two canes parallel to the stick
        tube(rim, np.array([[dx, -W / 2, -0.001 - 0.2 * dx], [dx, W / 2, -0.001 - 0.2 * dx]]), 0.0035, sides=6)
    for yk in np.linspace(-W / 2 + 0.01, W / 2 - 0.01, 11):    # ties binding the front strip to the stick
        a = np.linspace(0, TAU, 13)
        ring = np.stack([0.008 + 0.017 * np.cos(a), np.full_like(a, yk) + 0.003 * np.sin(a), 0.002 + 0.008 * np.sin(a)], 1)
        tube(lash, ring, 0.0013, sides=4, closed=True)
    for sy in ((-1, 1) if stick else ()):                     # corner lashings round the stick and the rim ends
        for k in range(5):
            a = np.linspace(0, TAU, 13); yk = sy * (W / 2 - 0.004 + 0.004 * k * sy * 0 + 0.0032 * k)
            ring = np.stack([-stick_r * 0.9 + (stick_r + 0.002) * np.cos(a), np.full_like(a, sy * (W / 2 - 0.006 + 0.0032 * k)),
                             0.004 + (stick_r + 0.002) * np.sin(a)], 1)
            tube(lash, ring, 0.0014, sides=4, closed=True)
    obj(name + "_rim", rim, M_bamboo(tn("bamboo", tint_rim)))
    obj(name + "_lashing", lash, M_rattan(tn("rattan", (112, 98, 70))))


def chhneang():
    """ឈ្នាង (chhniang): hand scoop basket for catching fish in shallow water. From the owner's two top-down photos: a
    straight front edge tied along a pole that ends at the corners (no handles; the owner: longer than បង្គី); in plan the sides
    run nearly parallel for the front 0.4 of the length, then curve to a blunt point at the back; the floor rises to
    meet the pole at the front and deepens towards the back into a pocket that bulges back past the rim. Fine weave:
    many narrow strands run front to back and converge into the pocket, crossed by thin weavers."""
    L, W = 0.72, 0.48
    P = scoop_geo(L, W, x0=0.45 * L, pw=1.75, D=0.21, dq=1.15, O=0.07, sec=0.85)
    scoop_build("chhneang", P, L, W, n_str=46, str_rect=(0.0085, 0.0011), sp=0.0075, wv_r=0.0013, amp=0.0012,
                tint_body=(46, 41, 33), tint_str=(128, 116, 88), tint_rim=(138, 126, 98), r_rim=0.0055,
                stick_r=0.012, stick_over=0.012, wrap_every=7)
    lift(0.21 + 0.012)
    return "tray"


def superellipse(a, b, n, t):
    c, s = np.cos(t), np.sin(t)
    return a * np.sign(c) * np.abs(c) ** (2 / n), b * np.sign(s) * np.abs(s) ** (2 / n)


def bangki():
    """បង្គី: open carrying basket (scoop shape) in coarse wicker. From the owner's photos: a straight front edge with
    no bar (the owner: unlike ឈ្នាង), the rim cane running along it; the sides run nearly parallel, then round into an arched back; the
    floor is shallow at the front and deepens towards the back. Coarse flat strips run front to back, crossed by flat
    weavers; a thick, closely coiled rim. Two carrying cords, one on each side, loop from the front corner to the
    middle of the side rim (in one photo one is broken; both are modelled whole)."""
    L, W = 0.40, 0.34
    P = scoop_geo(L, W, x0=0.30 * L, pw=2.3, D=0.13, dq=0.6, O=0.02, sec=0.55)
    scoop_build("bangki", P, L, W, n_str=30, str_rect=(0.0105, 0.0016), sp=0.0125, wv_r=0.0024, amp=0.0018,
                tint_body=(46, 41, 31), tint_str=(132, 120, 84), tint_rim=(128, 116, 82), r_rim=0.008,
                stick_r=0.011, stick_over=0.030, wrap_every=2, stick=False)
    cord = M()
    for sy in (-1, 1):
        ph = 0.0 if sy > 0 else math.pi
        p0 = np.array([0.03, sy * (W / 2 + 0.004), 0.010]); p2 = P(0.62 * L, ph) + np.array([0, sy * 0.004, 0.012])
        mid = (p0 + p2) / 2 + np.array([0, sy * 0.085, 0.035])
        tt_ = np.linspace(0, 1, 40)[:, None]
        path = (1 - tt_) ** 2 * p0 + 2 * (1 - tt_) * tt_ * mid + tt_ ** 2 * p2
        for k in range(3):                                   # three twisted rattan strands
            a = TAU * k / 3 + tt_[:, 0] * 16
            off = np.stack([np.cos(a) * 0.6, np.zeros_like(a), np.sin(a)], 1) * 0.0035
            tube(cord, path + off, 0.0028, sides=5)
        for pe in (p0, p2):                                  # bindings where the cord is tied on
            for k in range(4):
                tube(cord, ring_pts(0.0085, x=pe[0] - 0.006 + 0.004 * k, n=12) + np.array([0, pe[1], pe[2] - 0.004]), 0.0016, sides=4, closed=True)
    obj("bangki_cords", cord, M_rattan((1.1, 1.5, 2.3)))
    lift(0.13 + 0.012)
    return "tray"


def lift(dz):
    for o in coll().objects:
        o.location.z += dz


BUILD = dict(lop=lop, tru=tru, chhnang=chhnang, tbal=tbal, angrut=angrut, ladle=ladle, kantrong=kantrong,
             lon=lon, lu=lu, rohat=rohat, kanchreng=kanchreng, chang_er=chang_er, lie=lie, chhneang=chhneang,
             bangki=bangki)


# ----------------------------------------------------------------- render setup
def scene_setup(kind):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
    sc.cycles.device = "CPU"
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = -0.4
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.011, 0.010, 1)
    # dark floor, like the reference photos
    bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, 0)); fl = bpy.context.active_object; fl.name = "floor"
    fm = bpy.data.materials.new("floor"); fm.use_nodes = True
    fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.004, 0.0038, 0.0035, 1)
    fm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1.0
    fm.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.0
    fl.data.materials.append(fm)
    def area(name, loc, energy, size, col=(1, 0.96, 0.9)):
        ld = bpy.data.lights.new(name, "AREA"); ld.energy = energy; ld.size = size; ld.color = col
        o = bpy.data.objects.new(name, ld); sc.collection.objects.link(o); o.location = loc
        d = -np.asarray(loc, float); o.rotation_euler = vec_to_euler(d)
    area("key", (1.6, -1.8, 2.2), 420, 1.6)
    area("fill", (-2.2, -1.0, 1.2), 140, 2.5, (0.9, 0.93, 1.0))
    area("rim", (-0.6, 2.2, 1.8), 300, 1.2)


def vec_to_euler(d):
    from mathutils import Vector
    return Vector(d).to_track_quat("-Z", "Y").to_euler()


def bounds():
    from mathutils import Vector
    pts = []
    for o in coll().objects:
        pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    P = np.array(pts)
    return P.min(0), P.max(0)


VIEWS = {"horiz": [(-25, 18), (20, 32), (150, 22)], "tall": [(-20, 14), (25, 30), (180, 14)],
         "pot": [(-20, 22), (20, 40), (160, 25)], "low": [(-30, 35), (25, 55), (0, 85)], "tray": [(-20, 30), (25, 55), (0, 85)]}


def render(kind, outdir):
    from mathutils import Vector
    lo, hi = bounds(); c = (lo + hi) / 2; rad = np.linalg.norm(hi - lo) / 2
    sc = bpy.context.scene
    wide = kind in ("horiz", "low", "pot", "tray")
    sc.render.resolution_x, sc.render.resolution_y = (RES, int(RES * 0.66)) if wide else (int(RES * 0.75), RES)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.lens = 55
    fov = 2 * math.atan(18 / 55) * min(1, sc.render.resolution_y / sc.render.resolution_x if wide else 1)
    d = rad / math.sin(fov / 2) * 0.92
    os.makedirs(outdir, exist_ok=True)
    for i, (az, el) in enumerate(VIEWS[kind]):
        a, e = math.radians(az - 90), math.radians(el)
        pos = c + d * np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
        cam.location = Vector(pos); cam.rotation_euler = vec_to_euler(c - pos)
        cam.data.clip_start = 0.01
        sc.render.filepath = os.path.join(outdir, "view_%d.png" % i)
        bpy.ops.render.render(write_still=True)


def cam_at(el, az, ortho=True, pad=1.08):
    """Camera looking at the object's centre from elevation el and azimuth az (az>0 swings the camera towards +x)."""
    from mathutils import Vector
    lo, hi = bounds(); c = (lo + hi) / 2; rad = np.linalg.norm(hi - lo) / 2
    sc = bpy.context.scene
    cam = sc.camera or bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    if cam.name not in sc.collection.objects:
        sc.collection.objects.link(cam)
    sc.camera = cam
    e, a = math.radians(el), math.radians(az)
    d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])
    pos = c + d * rad * 6
    cam.location = Vector(pos); cam.rotation_euler = vec_to_euler(c - pos)
    cam.data.type = "ORTHO" if ortho else "PERSP"; cam.data.ortho_scale = 2 * rad * pad
    cam.data.clip_start = 0.01; cam.data.clip_end = rad * 20
    return cam


def silhouettes(views, outdir):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.samples = 1; sc.cycles.use_denoising = False; sc.cycles.device = "CPU"
    sc.render.filter_size = 0.5
    em = bpy.data.materials.new("_sil"); em.use_nodes = True; nt = em.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (1, 1, 1, 1); o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(e.outputs[0], o.inputs[0])
    vl = bpy.context.view_layer; vl.material_override = em
    w = bpy.data.worlds.new("w0"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x = sc.render.resolution_y = 700
    os.makedirs(outdir, exist_ok=True)
    for el, az in views:
        cam_at(el, az)
        sc.render.filepath = os.path.join(outdir, "sil_%g_%g.png" % (el, az))
        bpy.ops.render.render(write_still=True)
    bpy.context.view_layer.material_override = None
    sc.render.filter_size = 1.5


def export(path_blend, path_glb):
    os.makedirs(os.path.dirname(path_blend), exist_ok=True); os.makedirs(os.path.dirname(path_glb), exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in coll().objects:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path_glb, use_selection=True, export_apply=True, export_format="GLB")
    bpy.ops.wm.save_as_mainfile(filepath=path_blend, compress=True)


def run(name):
    global COLL, _MATS
    bpy.ops.wm.read_factory_settings(use_empty=True)
    COLL = None; _MATS = {}
    kind = BUILD[name]()
    bpy.context.view_layer.update()                      # refresh world matrices after lift()
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in coll().objects)
    lo, hi = bounds()
    print("BUILT %s tris=%d size=%s" % (name, tris, np.round(hi - lo, 3)))
    if "--sil" in ARGS:
        views = [tuple(float(x) for x in v.split(":")) for v in ARGS[ARGS.index("--sil") + 1].split(";")]
        silhouettes(views, os.path.join(OUT, "renders", "%s_%s" % (name, TAG), "sil"))
    if RENDER or "--match" in ARGS:
        scene_setup(kind)
    export(os.path.join(OUT, "blend", "%s_%s.blend" % (name, TAG)), os.path.join(OUT, "glb", "%s_%s.glb" % (name, TAG)))
    if RENDER:
        render(kind, os.path.join(OUT, "renders", "%s_%s" % (name, TAG)))
    if "--match" in ARGS:
        mv = dict(v.split("=") for v in ARGS[ARGS.index("--match") + 1].split(";"))
        if name in mv:
            el, az = (float(x) for x in mv[name].split(":"))
            sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = SAMPLES
            sc.render.resolution_x = sc.render.resolution_y = RES
            cam_at(el, az)
            sc.render.filepath = os.path.join(OUT, "renders", "%s_%s" % (name, TAG), "match.png")
            bpy.ops.render.render(write_still=True)


for n in (BUILD if NAME == "all" else NAME.split(",")):
    run(n)
