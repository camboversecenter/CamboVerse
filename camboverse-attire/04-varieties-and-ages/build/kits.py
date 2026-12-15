"""kits.py -- Khmer Fashion -> Varieties and Through the ages, built the CamboVerse Attire way.

Same workflow as 01-bride-sbai-phuoy-samloy: the MPFB2 (CC0 MakeHuman) body, and garments CUT FROM THE BODY'S OWN
SURFACE (6 mm off the skin), a tube skirt fitted to the hips, the bride's belt / bangles / earrings / necklace and
sbai wrap (bride.py), with woven fabric drawn by code. Cloth is tintable: the viewer colours the `skirt` and `top`
materials from src/fashion.ts.

Run (MPFB is loaded from camboverse-sak-yant/mpfb through a throw-away extension folder, nothing is installed):
  S=$(mktemp -d); mkdir -p $S/user_default; ln -s "$PWD/camboverse-sak-yant/mpfb/mpfb" $S/user_default/mpfb
  BLENDER_USER_EXTENSIONS=$S blender --background --python camboverse-attire/04-varieties-and-ages/build/kits.py -- [kit ...]
Outputs: public/models/fashion/kits-body-<tier>.glb and kit-<id>-<tier>.glb; review renders in public/models/local/fashion-kits/
Coordinates: she faces -Y; her LEFT is +X; metres; feet on z = 0.
"""
import bpy, bmesh, math, os, sys, json
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
sys.path.insert(0, os.path.join(ROOT, "camboverse-attire/01-bride-sbai-phuoy-samloy/build"))
import bride as BR          # landmarks, bvh_of, cast_in, mesh_obj, belt, bangles, earrings, sbai_cloth ...
import body as B

OUT = os.path.join(ROOT, "public/models/fashion"); REVIEW = os.path.join(ROOT, "public/models/local/fashion-kits")
os.makedirs(OUT, exist_ok=True); os.makedirs(REVIEW, exist_ok=True)
MALE = os.environ.get("GENDER", "female") == "male"; SUF = "-male" if MALE else ""
ONLY = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
TILE = 0.07          # metres of cloth per texture tile

# ----------------------------------------------------------------------------------------------- fabric (drawn by code)
def _img(name, arr):
    h, w = arr.shape[:2]
    im = bpy.data.images.new(name, w, h, alpha=False)
    rgba = np.ones((h, w, 4), np.float32); rgba[..., :3] = arr
    im.pixels = rgba.ravel(); im.pack(); im.file_format = "PNG"
    return im

def weave_image():
    """A fine twill, near white so it takes any tint: diagonal ribs and thread noise, seamless."""
    n, pitch = 256, 8
    rng = np.random.default_rng(3)
    y, x = np.mgrid[0:n, 0:n]
    rib = 0.5 + 0.5 * np.sin(2 * np.pi * (x + y) / pitch)
    noise = rng.random((n // 2, n // 2)).repeat(2, 0).repeat(2, 1)
    v = 0.90 + 0.10 * (0.5 * rib + 0.5 * noise)
    return _img("weave", np.stack([v, v, v], -1).astype(np.float32))

def krama_image():
    """Red and white checks with a fine twill; a krama keeps its own colours."""
    n = 256; cells = 8; c = n // cells
    y, x = np.mgrid[0:n, 0:n]
    on = (((x // c) + (y // c)) % 2 == 0)
    line = ((x % c) < 3) | ((y % c) < 3)
    red = np.array([0.74, 0.17, 0.14]); white = np.array([0.93, 0.90, 0.84])
    img = np.where(on[..., None], red, white)
    img = np.where((line & ~on)[..., None], red * 0.9 + 0.1, img)
    tw = 0.9 + 0.1 * (0.5 + 0.5 * np.sin(2 * np.pi * (x + y) / 8))
    return _img("krama", (img * tw[..., None]).astype(np.float32))

def mat_img(name, im, rough=0.7, sheen=0.1):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]; t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = im
    m.node_tree.links.new(t.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = rough; p.inputs["Sheen Weight"].default_value = sheen
    return m

def materials():
    wv = weave_image()
    return {
        "skin": BR.mat_basic("skin", (0.70, 0.50, 0.38), rough=0.62, sss=0.12),
        "hair": BR.mat_basic("hair", (0.03, 0.022, 0.018), rough=0.32),
        "eye": BR.mat_basic("eye", (0.06, 0.04, 0.03), rough=0.1),
        "gold": BR.mat_basic("antique-gold", (1.0, 0.78, 0.36), metal=1.0, rough=0.3),
        "silver": BR.mat_basic("silver", (0.92, 0.92, 0.9), metal=1.0, rough=0.25),
        "skirt": mat_img("skirt", wv), "top": mat_img("top", wv),
        "krama": mat_img("krama-check", krama_image(), 0.8, 0.1),
    }

# ----------------------------------------------------------------------------------------------- cutting cloth from the body
def finish(o):
    """Bake the modifiers so objects can be joined and exported."""
    bpy.context.view_layer.objects.active = o
    for x in bpy.context.selected_objects: x.select_set(False)
    o.select_set(True)
    for md in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
    return o

def cut_cloth(body, L, keep, offset, mat, name, planes=(), flare=None, thick=0.002, smooth_passes=3, relax=0):
    """A garment cut from the body surface: the faces whose vertices all pass `keep(i, co)`, trimmed by planes
    [(point, normal)] (the side the normal points to is removed), pushed `offset` out along the skin's normal."""
    bm = bmesh.new(); bm.from_mesh(body.data); bm.transform(body.matrix_world); bm.verts.ensure_lookup_table()
    ok = {v.index for v in bm.verts if keep(v.index, v.co)}
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(v.index in ok for v in f.verts)], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    for pl in planes:
        co, no = pl[0], pl[1]; flt = pl[2] if len(pl) > 2 else None
        if flt is None: g = bm.verts[:] + bm.edges[:] + bm.faces[:]
        else:     # cut only the part of the garment that passes `flt` (the sleeve, not the torso)
            vs = {v for v in bm.verts if flt(v.co)}
            g = list(vs) + [e for e in bm.edges if all(v in vs for v in e.verts)] + [f for f in bm.faces if all(v in vs for v in f.verts)]
        bmesh.ops.bisect_plane(bm, geom=g, plane_co=Vector(co), plane_no=Vector(no), clear_outer=True)
    bm.normal_update()
    for v in bm.verts: v.co += v.normal * (offset + (flare(v.co) if flare else 0.0))
    for _ in range(smooth_passes): bmesh.ops.smooth_vert(bm, verts=bm.verts[:], factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=False)
    for _ in range(relax): bmesh.ops.smooth_vert(bm, verts=bm.verts[:], factor=0.4, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    for _ in range(4):        # straighten ragged cut edges: slide boundary vertices toward their boundary neighbours
        mv = {}
        for v in bm.verts:
            nb = [e.other_vert(v) for e in v.link_edges if e.is_boundary]
            if len(nb) == 2: mv[v] = (nb[0].co + nb[1].co) / 2
        for v, t in mv.items(): v.co = v.co.lerp(t, 0.6)
    uvl = bm.loops.layers.uv.new("UVMap"); c = L["skirt_c"]
    for f in bm.faces:
        for lp in f.loops:
            p = lp.vert.co; a = math.atan2(p.x - c[0], -(p.y - c[1])); r = math.hypot(p.x - c[0], p.y - c[1]) + 0.05
            lp[uvl].uv = (a * r / TILE, p.z / TILE)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    o.data.materials.append(mat); BR.solidify(o, thick, 1)
    return o

def trunk_obj(body, L):
    """A copy of the body without its arms (the shoulder cap stays): rays for belts and wraps must not land on the arms."""
    bmt = bmesh.new(); bmt.from_mesh(body.data)
    armv = {v.index for v in bmt.verts if (L["arm"][v.index] and "shoulder01" not in L["dom"][v.index]) or v.co.z > L["neck_base_z"] + 0.03}
    bmesh.ops.delete(bmt, geom=[f for f in bmt.faces if any(v.index in armv for v in f.verts)], context="FACES")
    me = bpy.data.meshes.new("_trunk"); bmt.to_mesh(me); bmt.free()
    o = bpy.data.objects.new("_trunk", me); bpy.context.scene.collection.objects.link(o); return o

def tree_of(body, L, extra):
    t = trunk_obj(body, L); bpy.context.view_layer.update()
    tree = BR.bvh_of([t] + list(extra)); bpy.data.objects.remove(t); return tree

def groups(L):
    ds = L["dom"].astype(str)
    st = lambda *k: np.array([d.startswith(k) for d in ds])
    return dict(
        arm_cloth=st("shoulder01", "upperarm", "lowerarm"),          # what a sleeve covers
        head=st("neck", "head", "ears", "eye", "orbicularis", "jaw", "tongue", "teeth", "nose", "mouth", "levator", "oris", "zygo", "temporalis", "procerus", "risorius", "buccinator", "depressor", "mentalis", "masseter", "orbicularis"),
    )

def blouse(body, L, M, sleeve=0.45, hem=None, neck_drop=0.0, name="blouse", flare_hem=0.0):
    """A fitted top cut from the torso and, for sleeves, the arms. sleeve = how far down the arm (0 none .. 1 wrist)."""
    G = groups(L); co = L["co"]; nb = L["neck_base_z"]; hem = L["waist"] - 0.03 if hem is None else hem
    nc = L["neck_c"]; tip = L["shoulder_x"]
    def in_cap(c):      # the shoulder cap: a ball round the shoulder joint, covered by both the body piece and the sleeve
        return min(math.dist(c, (sx * (tip - 0.035), nc[1], nb - 0.06)) for sx in (1, -1)) < 0.115
    def trunk_ok(i, c):
        if L["leg"][i] or c.z < hem - 0.03 or c.z > nb + 0.07: return False
        if L["arm"][i] and not in_cap(c): return False
        # a round neckline, scooped a little below the base of the neck
        return not (math.hypot((c.x - nc[0]) / 0.082, (c.y - nc[1]) / 0.098) < 1.0 and c.z > nb - 0.045 - neck_drop)
    objs = [cut_cloth(body, L, trunk_ok, 0.006, M["top"], name + "_body", planes=[((0, 0, hem), (0, 0, -1)), ((0, 0, nb + 0.02), (0, 0, 1))],
                      flare=(lambda c: flare_hem * max(0, (hem + 0.12 - c.z) / 0.12)) if flare_hem else None)]
    if sleeve > 0:
        for side, s in (("L", 1), ("R", -1)):
            sh = Vector(L["shoulder_L"]); sh.x *= s; wr = Vector(L[f"wrist_{side}"]); axis = (wr - sh).normalized()
            end = sh + (wr - sh) * sleeve
            ok = lambda i, c, s=s: (G["arm_cloth"][i] or in_cap(c)) and c.x * s > 0.07 and c.z < nb + 0.07 and not (math.hypot((c.x - nc[0]) / 0.082, (c.y - nc[1]) / 0.098) < 1.0 and c.z > nb - 0.045)
            ease = lambda c: 0.005 * min(1.0, max(0.0, (min(math.dist(c, (sx * (tip - 0.035), nc[1], nb - 0.06)) for sx in (1, -1)) - 0.08) / 0.10)) ** 1.5
            objs.append(cut_cloth(body, L, ok, 0.007, M["top"], f"{name}_sleeve_{side}", planes=[(end, axis), ((0, 0, nb + 0.02), (0, 0, 1))], flare=ease, smooth_passes=1))
    return objs

def lower(body, L, M, hem, top=None, offset=0.007, flare=None, name="lower", material="skirt"):
    """Trousers / chang kben: hips and both legs, cut from the body between a hem and the waist."""
    top = L["waist"] + 0.01 if top is None else top; G = groups(L)
    ok = lambda i, c: (not L["arm"][i]) and (not G["head"][i]) and hem - 0.03 < c.z < top + 0.03
    return cut_cloth(body, L, ok, offset, M[material], name, planes=[((0, 0, hem), (0, 0, -1)), ((0, 0, top), (0, 0, 1))], flare=flare, smooth_passes=4, relax=2)

def tube_skirt(L, M, hem_z, name="skirt", material="skirt", ease=0.012, trim=None):
    """BR.samloy with a choice of hem: a tube skirt fitted to hips and waist."""
    co, H = L["co"], L["H"]; trunk = ~L["arm"]
    top = L["waist"] + 0.015; hem = hem_z; NA, NZ = 128, 60
    zs = np.linspace(top, hem, NZ)
    c = L["skirt_c"]; angs = np.linspace(0, 2 * np.pi, NA, endpoint=False); dirs = np.stack([np.cos(angs), np.sin(angs)], 1)
    def support(z, band=0.012):
        s = trunk & (np.abs(co[:, 2] - z) < band)
        while s.sum() < 40 and band < 0.08: band *= 1.5; s = trunk & (np.abs(co[:, 2] - z) < band)
        return ((co[s][:, :2] - c) @ dirs.T).max(0)
    s_hip = support(L["hip"]); R = np.zeros((NZ, NA))
    for k, z in enumerate(zs):
        sz = support(z)
        if z >= L["hip"]:
            u = clip01((top - z) / max(1e-6, top - L["hip"])); u = u * u * (3 - 2 * u)      # ease out gradually from waist to hip
            R[k] = sz + 0.008 + max(0.0, ease - 0.008) * u
        else:
            t = (L["hip"] - z) / max(1e-6, (L["hip"] - hem))
            R[k] = np.maximum(s_hip * (1 - 0.14 * t ** 0.8) + ease, sz + 0.010)
    front = np.abs(np.angle(np.exp(1j * (angs + np.pi / 2))))
    for k, z in enumerate(zs):
        t = max(0.0, (L["hip"] - z) / max(1e-6, (L["hip"] - hem))); R[k] += 0.007 * t * np.sin(angs * 13 + 0.7)
    verts, uvs = [], []; circ = 2 * np.pi * R.mean()
    for i, a in enumerate(list(angs) + [angs[0]]):
        ii = i % NA
        for k, z in enumerate(zs):
            x, y = c + dirs[ii] * R[k, ii]; verts.append((x, y, z)); uvs.append((i / NA * circ / TILE, z / TILE))
    o = BR.mesh_obj(name, verts, BR.grid_faces(NA + 1, NZ), uvs, M[material]); BR.solidify(o, 0.003, -1)
    if trim is not None:       # a gold border round the hem
        zt = np.linspace(hem + 0.034, hem, 4); tv, tu = [], []
        for i, a in enumerate(list(angs) + [angs[0]]):
            ii = i % NA
            for z in zt:
                r = R[-1, ii] + 0.005; x, y = c + dirs[ii] * r; tv.append((x, y, z)); tu.append((i / NA * 40, z / 0.034))
        tb = BR.mesh_obj(name + "_trim", tv, BR.grid_faces(NA + 1, 4), tu, trim); BR.solidify(tb, 0.003, 1)
    return o

# ----------------------------------------------------------------------------------------------- small pieces
def head_ring(L, drop):
    co = L["co"]; hd = L["dom"] == "head"; z = L["head_top"] - drop
    s = hd & (np.abs(co[:, 2] - z) < 0.006); p = co[s]
    return (p[:, 0].min() + p[:, 0].max()) / 2, (p[:, 1].min() + p[:, 1].max()) / 2, (p[:, 0].max() - p[:, 0].min()) / 2, (p[:, 1].max() - p[:, 1].min()) / 2, z

def lathe(name, prof, mat, seg, cx, cy, ex, ey, thick=0.002, uv=False):
    vs, fs = [], []
    for r, z in prof:
        for i in range(seg):
            t = i * 2 * math.pi / seg; vs.append((cx + ex * r * math.sin(t), cy - ey * r * math.cos(t), z))
    for j in range(len(prof) - 1):
        for i in range(seg): a = j * seg + i; b = j * seg + (i + 1) % seg; fs.append((a, b, b + seg, a + seg))
    uvs = [(i / seg * 6, j / max(1, len(prof) - 1) * 2) for j in range(len(prof)) for i in range(seg)] if uv else None
    o = BR.mesh_obj(name, vs, fs, uvs, mat)
    if thick: BR.solidify(o, thick, 0)
    return o

def crown(L, M, tall=False):
    """The mkot, worn: its base ring is ray-fitted to the skull (8 mm clear), so it sits on the head, not in front of it."""
    body = L["body"]; tree = BR.bvh_of([body]); hc = Vector(L["head_c"]); z0 = L["head_top"] - 0.040
    base = BR.ring_wrap(L, tree, z0, 0.016, 48, cx=hc.x, cy=hc.y)
    c = Vector((sum(p.x for p in base) / 48, sum(p.y for p in base) / 48, 0)); H = 1.45 if tall else 1.0
    tiers = [(1.00, 0), (1.07, .016), (1.02, .032), (.88, .042), (.96, .058 * H), (.76, .074 * H), (.80, .092 * H), (.58, .11 * H), (.60, .124 * H), (.38, .145 * H), (.2, .175 * H), (.08, .205 * H), (0.0, .232 * H)]
    verts, faces = [], []
    for sc, dz in tiers:
        for q in base: verts.append((c.x + (q.x - c.x) * sc, c.y + (q.y - c.y) * sc, z0 + dz))
    for j in range(len(tiers) - 1):
        for i in range(48):
            a = j * 48 + i; b = j * 48 + (i + 1) % 48; faces.append((a, b, b + 48, a + 48))
    o = BR.mesh_obj("mkot", verts, faces, None, M["gold"]); BR.solidify(o, 0.002, 0)
    for p in o.data.polygons: p.use_smooth = True
    return [o]

def arm_fit(L, side, p, ax, pad=0.006):
    """Centre and radius of the arm at point p along axis ax, measured from the body's own arm vertices."""
    co = L["co"]; s = 1 if side == "L" else -1; ds = L["dom"].astype(str)
    sel = np.array([d.startswith(("upperarm", "lowerarm")) for d in ds]) & (co[:, 0] * s > 0) & (np.abs((co - np.array(p)) @ np.array(ax)) < 0.014) & (np.linalg.norm(co - np.array(p), axis=1) < 0.12)
    pts = co[sel]
    if len(pts) < 6: return Vector(p), 0.04
    ctr = pts.mean(0); r = np.linalg.norm((pts - ctr) - np.outer((pts - ctr) @ np.array(ax), np.array(ax)), axis=1).max()
    return Vector(ctr), float(r) + pad

def fitted_ring(L, side, t, minor, mat, name, pad=0.006, beads=0, from_wrist=False):
    s = 1 if side == "L" else -1; sh = Vector(L["shoulder_L"]); sh.x *= s; wr = Vector(L[f"wrist_{side}"]); ax = (wr - sh).normalized()
    p = wr - ax * t if from_wrist else sh + (wr - sh) * t
    ctr, r = arm_fit(L, side, p, ax, pad)
    return ring_light(ctr, ax, r, minor, mat, name, beads=beads)

def ring_light(center, axis, radius, minor, mat, name, beads=0):
    """BR.ring_around with fewer polygons: a torus, and low-poly beads."""
    axis = Vector(axis).normalized()
    bpy.ops.mesh.primitive_torus_add(major_radius=radius, minor_radius=minor, major_segments=24, minor_segments=6, location=center)
    o = bpy.context.object; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(axis)
    o.data.materials.append(mat); o.name = name; objs = [o]; q = o.rotation_quaternion
    for k in range(beads):
        a = 2 * math.pi * k / beads
        bpy.ops.mesh.primitive_uv_sphere_add(radius=minor * 1.5, segments=6, ring_count=4, location=center + q @ Vector((math.cos(a) * radius, math.sin(a) * radius, 0)))
        bpy.context.object.data.materials.append(mat); objs.append(bpy.context.object)
    return objs

def bangles_light(L, M):
    out = []
    for side in ("L", "R"):
        for k, (dr, m, mt, b) in enumerate([(0.0, 0.0035, M["gold"], 0), (0.002, 0.003, M["gold"], 16), (0.004, 0.0035, M["silver"], 0), (0.006, 0.005, M["gold"], 0), (0.009, 0.004, M["gold"], 14)]):
            out += fitted_ring(L, side, 0.025 + k * 0.0095, m, mt, f"bangle_{side}{k}", pad=0.004 + dr, beads=b, from_wrist=True)
    return out

def belt_light(L, tree, M):
    """The bride's belt (a studded gold band and a round buckle), with low-poly studs for the web."""
    gold = M["gold"]; z = L["waist"] - 0.045; h = 0.05; n = 72
    lo = BR.ring_wrap(L, tree, z - h / 2, 0.004, n); hi = BR.ring_wrap(L, tree, z + h / 2, 0.004, n)
    verts, uvs = [], []
    for i in range(n): verts += [lo[i], hi[i]]; uvs += [(i / n * 12, 0), (i / n * 12, 1)]
    faces = [(2 * i, 2 * ((i + 1) % n), 2 * ((i + 1) % n) + 1, 2 * i + 1) for i in range(n)]
    band = BR.mesh_obj("belt", verts, faces, uvs, gold); BR.solidify(band, 0.004, 1); objs = [band]
    for p in BR.ring_wrap(L, tree, z, 0.008, 48):
        for dz in (-0.012, 0.0, 0.012):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0045, segments=8, ring_count=4, location=p + Vector((0, 0, dz)))
            o = bpy.context.object; o.data.materials.append(gold); objs.append(o)
    front = BR.ring_wrap(L, tree, z, 0.012, 4)[3]
    bpy.ops.mesh.primitive_cylinder_add(radius=0.045, depth=0.008, vertices=32, location=front, rotation=(math.radians(90), 0, 0)); d = bpy.context.object; d.data.materials.append(gold); objs.append(d)
    for k in range(12):
        a = 2 * math.pi * k / 12
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.011, segments=8, ring_count=4, location=front + Vector((math.cos(a) * 0.033, -0.006, math.sin(a) * 0.033)))
        pe = bpy.context.object; pe.scale = (1.0, 0.45, 0.6); pe.rotation_euler = (0, -a, 0); pe.data.materials.append(gold); objs.append(pe)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.016, segments=12, ring_count=6, location=front + Vector((0, -0.008, 0))); dm = bpy.context.object; dm.scale = (1, 0.6, 1); dm.data.materials.append(gold); objs.append(dm)
    return objs

def hair_plain(body, L, M, bun=True):
    """Hair drawn back from the forehead into a bun (the bride's scalp cap and bun, without the gold fan)."""
    bm = bmesh.new(); bm.from_mesh(body.data); bm.transform(body.matrix_world)
    sg = body.vertex_groups.get("scalp"); dl = bm.verts.layers.deform.active
    keep = {v.index for v in bm.verts if sg is not None and v[dl].get(sg.index, 0) > 0.3}
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(v.index in keep for v in f.verts)], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS"); bm.normal_update()
    for v in bm.verts: v.co += v.normal * 0.004
    me = bpy.data.meshes.new("hair"); bm.to_mesh(me); bm.free()
    cap = bpy.data.objects.new("hair", me); bpy.context.scene.collection.objects.link(cap)
    for p in me.polygons: p.use_smooth = True
    cap.data.materials.append(M["hair"]); BR.solidify(cap, 0.004, 1); out = [cap]
    if bun:
        hc = Vector(L["head_c"]); bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, segments=24, ring_count=12, location=Vector((hc.x, L["head_back_y"] + 0.025, hc.z - 0.015)))
        b = bpy.context.object; b.scale = (1.0, 0.75, 0.85); b.data.materials.append(M["hair"]); out.append(b)
    return out

def collar(L, M):
    """The broad collar of the Angkor reliefs: a gold shell that follows the shoulders (rays dropped onto the body)."""
    body = L["body"]; tree = BR.bvh_of([body]); nc = L["neck_c"]; nb = L["neck_base_z"]; tip = L["shoulder_x"]
    NA, NR = 64, 6; verts = []
    for i in range(NA + 1):
        a = 2 * math.pi * (i % NA) / NA
        for k in range(NR):
            e = k / (NR - 1); rx = 0.074 + (tip * 0.98 - 0.074) * e; ry = 0.072 + (0.112 - 0.072) * e
            x, y = nc[0] + math.cos(a) * rx, nc[1] + math.sin(a) * ry
            hit = tree.ray_cast(Vector((x, y, nb + 0.05)), Vector((0, 0, -1)), 0.4)
            z = min(nb + 0.02, max(nb - 0.02 - 0.06 * e, (hit[0].z if hit[0] is not None else nb - 0.05))) + 0.007 + 0.006 * e
            verts.append((x, y, z))
    o = BR.mesh_obj("collar", verts, [(i * NR + k, (i + 1) * NR + k, (i + 1) * NR + k + 1, i * NR + k + 1) for i in range(NA) for k in range(NR - 1)], None, M["gold"])
    BR.solidify(o, 0.003, 1)
    for p in o.data.polygons: p.use_smooth = True
    return [o]

def seg_axes(L, side):
    """The real upper-arm and forearm axes, from the body's own arm vertices (the shoulder-to-wrist line cuts through air)."""
    co, ds = L["co"], L["dom"].astype(str); sf = ".L" if side == "L" else ".R"
    c = lambda g: co[np.array([d == g + sf for d in ds])].mean(0)
    u1, u2, f1, f2 = c("upperarm01"), c("upperarm02"), c("lowerarm01"), c("lowerarm02")
    n = lambda v: v / np.linalg.norm(v)
    return u1, u2, n(u2 - u1), f1, f2, n(f2 - f1)

def band_on(L, side, pts_mask, ctr_axis, pad, minor, mat, name, beads=0):
    co = L["co"]; pts = co[pts_mask]; ctr = pts.mean(0); ax = np.array(ctr_axis)
    r = np.linalg.norm((pts - ctr) - np.outer((pts - ctr) @ ax, ax), axis=1).max() + pad
    return ring_light(Vector(ctr), Vector(ctr_axis), float(r), minor, mat, name, beads=beads)

def armlets(L, M):
    out = []; co = L["co"]; ds = L["dom"].astype(str)
    for side, s in (("L", 1), ("R", -1)):
        u1, u2, ua, *_ = seg_axes(L, side); p = u1 + (u2 - u1) * 0.55
        m = np.array([d.startswith("upperarm") for d in ds]) & (co[:, 0] * s > 0) & (np.abs((co - p) @ ua) < 0.014)
        out += band_on(L, side, m, ua, 0.008, 0.007, M["gold"], f"armlet_{side}", beads=14)
    return out

def cuffs(L, M, at=0.6):
    out = []; co = L["co"]; ds = L["dom"].astype(str)
    for side, s in (("L", 1), ("R", -1)):
        sh = np.array(L["shoulder_L"]); sh[0] *= s; wr = np.array(L[f"wrist_{side}"]); ax = wr - sh; ln = np.linalg.norm(ax); ax = ax / ln
        u1, u2, ua, f1, f2, fa = seg_axes(L, side)
        m = np.array([d.startswith(("upperarm", "lowerarm")) for d in ds]) & (co[:, 0] * s > 0) & (np.abs(((co - sh) @ ax) / ln - at) < 0.02)
        c0 = co[m].mean(0); axis = fa if c0[2] < 1.12 else ua
        m2 = np.array([d.startswith(("upperarm", "lowerarm")) for d in ds]) & (co[:, 0] * s > 0) & (np.abs((co - c0) @ axis) < 0.014) & (np.linalg.norm(co - c0, axis=1) < 0.1)
        out += band_on(L, side, m2, axis, 0.014, 0.004, M["gold"], f"cuff_{side}")
    return out

def krama_on(body, L, M, tree, tails=True):
    """A checkered krama round the neck, its ends hanging at the front, fitted to the shirt beneath."""
    nc = L["neck_c"]; z = L["neck_base_z"] + 0.02; objs = []
    pts = BR.ring_wrap(L, tree, z, 0.004, 48, cx=nc[0], cy=nc[1] + 0.004)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.07, minor_radius=0.021, major_segments=40, minor_segments=10, location=(nc[0], nc[1] + 0.004, z))
    t = bpy.context.object; t.data.materials.append(M["krama"]); t.scale = (1.0, 0.92, 0.9)
    for p in t.data.polygons: p.use_smooth = True
    uvl = t.data.uv_layers.new(name="UVMap")
    for poly in t.data.polygons:
        for li, vi in zip(poly.loop_indices, poly.vertices):
            v = t.data.vertices[vi].co; uvl.data[li].uv = (math.atan2(v.y, v.x) * 0.07 / 0.05, v.z / 0.05)
    objs.append(t)
    if tails:
        cols, rows = 7, 26; verts, uvs = [], []; top = z - 0.03; bot = L["waist"] + 0.02
        for side in (1, -1):
            base = len(verts)
            for j in range(rows + 1):
                zz = top + (bot - top) * j / rows
                for i in range(cols + 1):
                    x = side * 0.055 + (i / cols - 0.5) * 0.10 + side * 0.012 * j / rows
                    p = BR.cast_in(tree, Vector((x, -1, zz)), Vector((x, 0.2, zz)), 0.010 + 0.004 * math.sin(j * 0.7 + i), None)
                    y = p.y if p is not None else -0.12
                    verts.append((x, y, zz)); uvs.append((x / 0.16, zz / 0.16))
            if side == 1: nf = len(verts)
        fa = [(j * (cols + 1) + i, j * (cols + 1) + i + 1, (j + 1) * (cols + 1) + i + 1, (j + 1) * (cols + 1) + i) for j in range(rows) for i in range(cols)]
        n1 = (rows + 1) * (cols + 1); faces = fa + [tuple(v + n1 for v in f) for f in fa]
        o = BR.mesh_obj("krama_tails", verts, faces, uvs, M["krama"]); BR.solidify(o, 0.003, 1); objs.append(o)
    return objs

# ----------------------------------------------------------------------------------------------- sbai (the bride's wearing path)
def sbai_over_shoulder(body, L, M, extra_for_tree, with_chest_wrap=True, diagonal=True):
    """The shoulder cloth as worn in 01-bride: round the chest, diagonally to the left shoulder, end down the back."""
    bmt = bmesh.new(); bmt.from_mesh(body.data)
    armv = {v.index for v in bmt.verts if (L["arm"][v.index] and "shoulder01" not in L["dom"][v.index]) or v.co.z > L["neck_base_z"] + 0.03}
    bmesh.ops.delete(bmt, geom=[f for f in bmt.faces if any(v.index in armv for v in f.verts)], context="FACES")
    tme = bpy.data.meshes.new("_trunk"); bmt.to_mesh(tme); bmt.free()
    trunk = bpy.data.objects.new("_trunk", tme); bpy.context.scene.collection.objects.link(trunk)
    out = []
    t_bo = BR.bvh_of([trunk] + extra_for_tree)
    if with_chest_wrap:
        rows = 12; zs = np.linspace(L["waist"] + 0.005, L["waist"] + 0.17, rows); n = 128; va, ua = [], []
        for r, z in enumerate(zs):
            ring = BR.ring_wrap(L, t_bo, z, 0.010, n)
            for i in range(n + 1): va.append(ring[i % n]); ua.append((i / n * 2.5, r / (rows - 1) * 0.42))
        fa = [(r * (n + 1) + i, r * (n + 1) + i + 1, (r + 1) * (n + 1) + i + 1, (r + 1) * (n + 1) + i) for r in range(rows - 1) for i in range(n)]
        wa = BR.mesh_obj("sbai_level", va, fa, ua, M["top"]); BR.solidify(wa, 0.004, 1); out.append(wa)
    if diagonal:
        wb2 = BR.bodice(body, L, M["top"], name="sbai_diagonal", offset=0.026, top_drop=0.0, bottom_drop=0.0, thick=0.004, uv="sbai", band=0.30, front_only=True); out.append(wb2)
        t_wr = BR.bvh_of([trunk, wb2] + extra_for_tree + out[:1])
    else:          # men: only the long cloth itself, slung from the left shoulder, no chest piece beneath
        t_wr = BR.bvh_of([trunk] + extra_for_tree + out[:1])
    sb, fr, _ = BR.sbai_cloth(L, M["top"], M["top"], t_wr, M["gold"], M["gold"], front=False, z_back_f=0.40)
    out += [sb, fr] if fr is not None else [sb]
    bpy.data.objects.remove(trunk)
    return [o for o in out if o is not None]

# ----------------------------------------------------------------------------------------------- kits
def new_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    macros = dict(B.MACROS, gender=1.0, muscle=0.55, weight=0.45, height=0.62, proportions=0.5) if MALE else None
    body = B.build(macros=macros); L = BR.landmarks(body); L["body"] = body
    M = materials(); body.data.materials.clear(); body.data.materials.append(M["skin"])
    c = L["co"][(~L["arm"]) & (np.abs(L["co"][:, 2] - L["hip"]) < 0.02)][:, :2].mean(0); L["skirt_c"] = c
    return body, L, M


# ---- new garment helpers (v2): one continuous shell for tops, loose trousers, collars, buttons, hem trim
def clip01(x): return max(0.0, min(1.0, x))

def top_shell(body, L, M, sleeve, hem_off=-0.13, neck_drop=0.0, flare_hem=0.0, name="top", ease=0.010):
    """A shirt/blouse as ONE shell cut from the torso and both arms: no seams between body piece and sleeves."""
    nc = L["neck_c"]; nb = L["neck_base_z"]; hem = L["waist"] + hem_off; G = groups(L)
    def hole(c): return math.hypot((c.x - nc[0]) / 0.082, (c.y - nc[1]) / 0.098) < 1.0 and c.z > nb - 0.045 - neck_drop
    def keep(i, c):
        if (L["leg"][i] and c.z < L["hip"] + 0.04) or G["head"][i] or c.z < hem - 0.03 or c.z > nb + 0.03 or hole(c): return False
        if math.hypot(c.x - nc[0], c.y - nc[1]) < 0.12 and c.z > nb - 0.02: return False
        if L["arm"][i]:                  # arm vertices: hands never; the sleeve stops at `sleeve` of the way to the wrist
            if sleeve <= 0 or not G["arm_cloth"][i]: return False
            sh, ax, ln = arms[0] if c.x > 0 else arms[1]
            if (c - sh).dot(ax) / ln > min(sleeve, 0.97): return False
        return True
    planes = [((0, 0, hem), (0, 0, -1))]; arms = []
    for side, s in (("L", 1), ("R", -1)):
        sh = Vector(L["shoulder_L"]); sh.x *= s; wr = Vector(L[f"wrist_{side}"])
        arms.append((sh, (wr - sh).normalized(), (wr - sh).length))
    fl = lambda c: ease + flare_hem * clip01((hem + 0.14 - c.z) / 0.14)
    return cut_cloth(body, L, keep, 0.0, M["top"], name, planes=planes, flare=fl, smooth_passes=2, thick=0.003)

def collar_band(L, M, stand=False, mat=None):
    nc = L["neck_c"]; nb = L["neck_base_z"]; mat = mat or M["top"]
    if stand:
        return [lathe("collar", [(1.0, nb + 0.015), (1.0, nb + 0.055)], mat, 40, nc[0], nc[1] + 0.004, 0.066, 0.078, 0.004)]
    bpy.ops.mesh.primitive_torus_add(major_radius=0.071, minor_radius=0.011, major_segments=36, minor_segments=8, location=(nc[0], nc[1] + 0.006, nb + 0.022))
    t = bpy.context.object; t.scale = (1.0, 1.0, 0.8); t.data.materials.append(mat)
    for p in t.data.polygons: p.use_smooth = True
    return [t]

def buttons(body, L, M, shell, hem_off=-0.13, n=6, z_top=None):
    nc = L["neck_c"]; tree = tree_of(body, L, [shell]); out = []
    z0 = L["neck_base_z"] - 0.045 if z_top is None else z_top; z1 = L["waist"] + hem_off + 0.03
    for k in range(n):
        z = z0 + (z1 - z0) * k / (n - 1)
        p = BR.cast_in(tree, Vector((nc[0], -1, z)), Vector((nc[0], 0.2, z)), 0.005, None)
        if p is None: continue
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0065, segments=8, ring_count=4, location=(nc[0], p.y, z))
        o = bpy.context.object; o.scale = (1, 0.5, 1); o.data.materials.append(M["silver"]); out.append(o)
    return out

def bandeau(body, L, M, name="bandeau"):
    nb = L["neck_base_z"]; z0 = L["waist"] + 0.05; z1 = nb - 0.095
    keep = lambda i, c: (not L["arm"][i]) and (not L["leg"][i]) and z0 - 0.03 < c.z < z1 + 0.03
    return cut_cloth(body, L, keep, 0.009, M["top"], name, planes=[((0, 0, z0), (0, 0, -1)), ((0, 0, z1), (0, 0, 1))], smooth_passes=3, thick=0.003)

def loose(L, hem, spread):
    return lambda c: spread * clip01((L["hip"] - c.z) / max(1e-6, L["hip"] - hem)) ** 0.7

def trousers(body, L, M, hem_frac, base=0.012, spread=0.0, name="trousers", top_off=-0.02):
    hem = hem_frac * L["H"]
    return lower(body, L, M, hem, offset=base, flare=loose(L, hem, spread), top=L["waist"] + top_off, name=name)

def kben(body, L, M, hem_frac=0.30, bulge=0.024):
    hem = hem_frac * L["H"]
    return lower(body, L, M, hem, flare=lambda c: bulge * math.sin(math.pi * clip01((c.z - hem) / (L["waist"] - hem))) ** 0.8, name="chang_kben")

def skirt_set(body, L, M, hem_frac, ease=0.012, trim=False, band=True, name="skirt"):
    sk = tube_skirt(L, M, hem_frac * L["H"], ease=ease, trim=M["gold"] if trim else None, name=name)
    out = [sk]
    if band:
        bpy.context.view_layer.update(); out.append(BR.waistband(L, tree_of(body, L, [sk]), M["skirt"]))
    return out

def ponytail(L, M):
    hc = Vector(L["head_c"]); out = []
    for k in range(7):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.030 - 0.0025 * k, segments=10, ring_count=6, location=(hc.x, L["head_back_y"] + 0.03 + 0.012 * k, hc.z - 0.02 - 0.034 * k))
        o = bpy.context.object; o.scale = (1, 1, 1.25); o.data.materials.append(M["hair"]); out.append(o)
    return out

def krama_head(L, M):
    cx, cy, rx, ry, z0 = head_ring(L, 0.055)
    prof = [(1.0, 0), (1.06, .012), (1.05, .028), (.94, .044), (.72, .054), (.4, .059), (0, .062)]
    o = lathe("krama_head", [(r, z0 + z) for r, z in prof], M["krama"], 28, cx, cy, rx + 0.012, ry + 0.012, 0.003, uv=True)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.03, segments=10, ring_count=6, location=(cx, cy + ry + 0.02, z0 + 0.012))
    k = bpy.context.object; k.data.materials.append(M["krama"]); return [o, k]

def tail_krama(body, L, M, shell_objs, tails=True): return krama_on(body, L, M, tree_of(body, L, [o for o in shell_objs if "sleeve" not in o.name]), tails=tails)

def sbai_part(body, L, M, extra, diagonal=True): return sbai_over_shoulder(body, L, M, extra, with_chest_wrap=False, diagonal=diagonal)

def shirt_full(body, L, M, sleeve, collar="open", btn=True, hem_off=-0.13, flare_hem=0.012, name="shirt"):
    sh = top_shell(body, L, M, sleeve, hem_off=hem_off, flare_hem=flare_hem, name=name)
    out = [sh] + collar_band(L, M, stand=(collar == "stand"))
    if btn: out += buttons(body, L, M, sh, hem_off=hem_off)
    return out

# ---------------------------------------------------------------- WOMEN
def f_sbai_sampot(body, L, M):
    sk = tube_skirt(L, M, 0.075 * L["H"], trim=M["gold"]); bo = BR.bodice(body, L, M["skirt"], name="underwrap")
    bpy.context.view_layer.update(); wb = BR.waistband(L, BR.bvh_of([body, sk, bo]), M["skirt"])
    bl = belt_light(L, tree_of(body, L, [sk, bo, wb]), M)
    return [sk, bo, wb] + bl + sbai_part(body, L, M, [sk, bo, wb] + bl) + hair_plain(body, L, M) + crown(L, M) + bangles_light(L, M)

def f_changkben(body, L, M):
    k = kben(body, L, M); bpy.context.view_layer.update(); bl = belt_light(L, tree_of(body, L, [k]), M)
    return [k, bandeau(body, L, M)] + bl + hair_plain(body, L, M) + crown(L, M) + bangles_light(L, M) + armlets(L, M) + [BR.pendant_necklace(L, tree_of(body, L, [k] + bl), M["gold"])]

def f_angkor(body, L, M):
    k = kben(body, L, M); bpy.context.view_layer.update(); bl = belt_light(L, tree_of(body, L, [k]), M)
    return [k, bandeau(body, L, M)] + bl + hair_plain(body, L, M) + crown(L, M, tall=True) + bangles_light(L, M) + armlets(L, M) + collar(L, M) + BR.earrings(L, M["gold"])

def f_middle(body, L, M):
    k = kben(body, L, M, 0.24, 0.020); bd = bandeau(body, L, M); bpy.context.view_layer.update()
    return [k, bd] + sbai_part(body, L, M, [k, bd]) + hair_plain(body, L, M)

def f_blouse_sampot(body, L, M):
    t = shirt_full(body, L, M, 0.40, btn=False, name="blouse"); ss = skirt_set(body, L, M, 0.075, trim=True)
    return t + ss + belt_light(L, tree_of(body, L, [ss[0], t[0]]), M) + hair_plain(body, L, M) + bangles_light(L, M)

def f_avpak(body, L, M):
    t = shirt_full(body, L, M, 0.72, collar="stand", btn=False, name="blouse"); ss = skirt_set(body, L, M, 0.075, trim=True)
    bl = belt_light(L, tree_of(body, L, [ss[0], t[0]]), M)
    return t + ss + bl + BR.earrings(L, M["gold"]) + [BR.pendant_necklace(L, tree_of(body, L, [ss[0], t[0]] + bl), M["gold"])] + hair_plain(body, L, M) + bangles_light(L, M)

def f_french(body, L, M):
    t = shirt_full(body, L, M, 0.72, collar="stand", name="blouse"); ss = skirt_set(body, L, M, 0.15, ease=0.016, band=False)
    return t + ss + hair_plain(body, L, M)

def f_farmer(body, L, M):
    t = shirt_full(body, L, M, 0.95, hem_off=-0.17, name="blouse"); ss = skirt_set(body, L, M, 0.20, ease=0.02, band=False)
    return t + ss + hair_plain(body, L, M) + krama_head(L, M)

def f_war(body, L, M):
    t = shirt_full(body, L, M, 0.97, hem_off=-0.15, name="shirt"); ss = skirt_set(body, L, M, 0.17, ease=0.016, band=False)
    return t + ss + tail_krama(body, L, M, [ss[0], t[0]], tails=False) + hair_plain(body, L, M)

def f_modern(body, L, M):
    t = shirt_full(body, L, M, 0.30, collar="none", btn=False, hem_off=-0.09, name="tee"); ss = skirt_set(body, L, M, 0.30, ease=0.020, band=False)
    return t[:1] + ss + hair_plain(body, L, M, bun=False) + ponytail(L, M)

# ---------------------------------------------------------------- MEN
def m_sbai_sampot(body, L, M):
    k = kben(body, L, M); bpy.context.view_layer.update(); bl = belt_light(L, tree_of(body, L, [k]), M)
    return [k] + bl + sbai_part(body, L, M, [k] + bl, diagonal=False) + hair_plain(body, L, M, bun=False) + crown(L, M) + bangles_light(L, M)

def m_changkben(body, L, M):
    k = kben(body, L, M); bpy.context.view_layer.update(); bl = belt_light(L, tree_of(body, L, [k]), M)
    return [k] + bl + hair_plain(body, L, M, bun=False) + crown(L, M) + bangles_light(L, M) + armlets(L, M)

def m_angkor(body, L, M): return m_changkben(body, L, M) + collar(L, M) + BR.earrings(L, M["gold"])

def m_middle(body, L, M):
    k = kben(body, L, M, 0.24, 0.020); bpy.context.view_layer.update()
    return [k] + sbai_part(body, L, M, [k], diagonal=False) + hair_plain(body, L, M, bun=False)

def m_blouse_sampot(body, L, M):
    t = shirt_full(body, L, M, 0.40, name="shirt"); k = kben(body, L, M, 0.28, 0.020)
    return t + [k] + hair_plain(body, L, M, bun=False)

def m_avpak(body, L, M):
    t = shirt_full(body, L, M, 0.72, collar="stand", name="shirt"); k = kben(body, L, M); bpy.context.view_layer.update()
    return t + [k] + belt_light(L, tree_of(body, L, [k, t[0]]), M) + hair_plain(body, L, M, bun=False)

def m_french(body, L, M):
    t = shirt_full(body, L, M, 0.72, name="shirt"); k = kben(body, L, M, 0.27, 0.018)
    return t + [k] + hair_plain(body, L, M, bun=False)

def m_farmer(body, L, M):
    t = shirt_full(body, L, M, 0.95, name="shirt"); tr = trousers(body, L, M, 0.27, 0.012, 0.014, "shorts")
    return t + [tr] + tail_krama(body, L, M, [tr, t[0]]) + hair_plain(body, L, M, bun=False)

def m_war(body, L, M):
    t = shirt_full(body, L, M, 0.97, name="shirt"); tr = trousers(body, L, M, 0.04, 0.014, 0.026)
    return t + [tr] + tail_krama(body, L, M, [tr, t[0]], tails=False) + hair_plain(body, L, M, bun=False)

def m_modern(body, L, M):
    t = shirt_full(body, L, M, 0.30, collar="none", btn=False, hem_off=-0.09, name="tee"); tr = trousers(body, L, M, 0.04, 0.014, 0.010, "jeans")
    return t[:1] + [tr] + hair_plain(body, L, M, bun=False)

IDS = ["sbai-sampot", "changkben", "angkor", "middle", "blouse-sampot", "avpak", "french", "farmer", "war", "modern"]
KITS = dict(zip(IDS, [f_sbai_sampot, f_changkben, f_angkor, f_middle, f_blouse_sampot, f_avpak, f_french, f_farmer, f_war, f_modern]))
MKITS = dict(zip(IDS, [m_sbai_sampot, m_changkben, m_angkor, m_middle, m_blouse_sampot, m_avpak, m_french, m_farmer, m_war, m_modern]))
if MALE: KITS = MKITS

# ----------------------------------------------------------------------------------------------- export + review
def flatten(xs):
    for x in xs:
        if isinstance(x, (list, tuple)): yield from flatten(x)
        elif x is not None: yield x

def tidy(objs):
    """Bake modifiers, join by material, return the resulting meshes."""
    meshes = []
    for o in objs:
        if o.name not in bpy.data.objects: continue
        if o.type == "CURVE": continue
        if o.type == "MESH": finish(o); meshes.append(o)
    by = {}
    for o in meshes:
        if not o.data.materials: continue
        real = [m for m in o.data.materials if m]
        if not real: continue
        by.setdefault(real[0].name, []).append(o)
    out = []
    for name, group in by.items():
        for x in bpy.context.selected_objects: x.select_set(False)
        for o in group: o.select_set(True)
        bpy.context.view_layer.objects.active = group[0]
        if len(group) > 1: bpy.ops.object.join()
        group[0].name = name; out.append(group[0])
    return out

def lod(objs, ratio):
    for o in objs:
        if ratio >= 0.99: continue
        for x in bpy.context.selected_objects: x.select_set(False)
        o.select_set(True); bpy.context.view_layer.objects.active = o
        d = o.modifiers.new("lod", "DECIMATE"); d.ratio = ratio; bpy.ops.object.modifier_apply(modifier=d.name)

def tris(objs):
    t = 0
    for o in objs: o.data.calc_loop_triangles(); t += len(o.data.loop_triangles)
    return t

def export(path, objs, tex):
    for im in bpy.data.images:
        if im.size[0] > tex: im.scale(tex, tex)
    for x in bpy.context.scene.objects: x.select_set(x in objs)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True, export_yup=True, export_image_format="JPEG", export_jpeg_quality=85)

def render(name, objs_visible):
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = 16; sc.cycles.use_denoising = False
    sc.render.resolution_x, sc.render.resolution_y = 420, 700
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (.3, .3, .3); sc.view_settings.view_transform = "AgX"
    bpy.ops.mesh.primitive_plane_add(size=200); bpy.context.object.data.materials.append(BR.mat_basic("floor", (.35, .33, .3), rough=.9))
    bpy.ops.object.camera_add(location=(0, -4, 1)); cam = bpy.context.object; sc.camera = cam; cam.data.type = "ORTHO"
    for pos, e, s in [((-2, -3, 4), 350, 3), ((2, -1, 2), 150, 2), ((1, 2, 3), 350, 2)]:
        bpy.ops.object.light_add(type="AREA", location=pos); l = bpy.context.object; l.data.energy = e; l.data.size = s
        l.rotation_euler = (Vector((0, 0, .9)) - l.location).to_track_quat("-Z", "Y").to_euler()
    views = {"front": ((.4, -4, .95), (0, 0, .82), 1.85), "side": ((4, -.5, .95), (0, 0, .82), 1.85), "top": ((.6, -3.2, 1.5), (0, -.02, 1.25), .8)}
    for v, (loc, tgt, sz) in views.items():
        cam.location = loc; cam.data.ortho_scale = sz; cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(REVIEW, f"{name}-{v}.png"); bpy.ops.render.render(write_still=True)

stats = {}
# the shared mannequin, once per tier
body, L, M = new_scene()
eyes = BR.eyes(body, L, M["eye"]); eyes = [e for e in eyes] if isinstance(eyes, list) else [eyes]
for t, ratio, tex in (("normal", 0.30, 256), ("ultra", 0.65, 256)):
    pass
parts = tidy([body] + list(flatten(eyes)))
bodies = [o for o in parts]
for tier, ratio in (("normal", 0.28), ("ultra", 0.65)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    body, L, M = new_scene(); ey = list(flatten(BR.eyes(body, L, M["eye"])))
    objs = tidy([body] + ey); lod(objs[:1], ratio)
    p = os.path.join(OUT, f"kits-body{SUF}-{tier}.glb"); export(p, objs, 256)
    stats[f"body{SUF}-{tier}"] = {"bytes": os.path.getsize(p), "triangles": tris(objs)}

for name in [k for k in KITS if not ONLY or k in ONLY]:
    for tier, ratio in (("normal", 0.32), ("ultra", 0.75)):
        body, L, M = new_scene()
        before = set(bpy.data.objects)
        made = list(flatten(KITS[name](body, L, M)))
        extra = [o for o in bpy.data.objects if o not in before and o not in made and o.type == "MESH"]
        garments = tidy(made + extra)
        lod(garments, ratio)
        p = os.path.join(OUT, f"kit-{name}{SUF}-{tier}.glb"); export(p, garments, 256)
        stats[f"{name}{SUF}-{tier}"] = {"bytes": os.path.getsize(p), "triangles": tris(garments), "meshes": len(garments)}
        if tier == "ultra":
            render(name + SUF, garments); print("RENDERED", name, stats[f"{name}{SUF}-{tier}"])
sp = os.path.join(OUT, "fashion-kits.stats.json")
old = json.load(open(sp)) if os.path.exists(sp) else {}
old.update(stats); json.dump(old, open(sp, "w"), indent=2)
print(json.dumps(stats))
