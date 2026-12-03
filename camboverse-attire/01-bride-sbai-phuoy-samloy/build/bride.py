"""bride.py — KA3D pilot v1 (draft): the bride in «ស្បៃភួយ» sbai phuoy + gold sarabap samloy (MoCFA 2026 pp. 20–25, 33–34).

A Blender BUILD script (it never renders). Run locally (render_job.py / preview.py) or on the RunPod Blender worker.
Garments are built by code from the body surface (ray casts + profiles), not by cloth simulation: a fast, repeatable draft.
Coordinates: the bride faces −Y; her LEFT is +X. Units: metres.

SCENE_ARGS: {"tex": "<dir with texgen.py output>", "save_blend": "<path>", "export_glb": "<path>"}
"""
import bpy, bmesh, math, os, sys, json
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
sys.path.insert(0, HERE)
A = json.loads(os.environ.get("SCENE_ARGS", "{}"))
TEX = A.get("tex") or os.path.join(HERE, "tex")

# ======================================================================= materials (glTF-friendly Principled BSDF)
def srgb(c): return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)

def mat_basic(name, col, metal=0.0, rough=0.5, sheen=0.0, sss=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*srgb(col), 1)
    p.inputs["Metallic"].default_value = metal; p.inputs["Roughness"].default_value = rough
    if sheen: p.inputs["Sheen Weight"].default_value = sheen
    if sss:
        p.inputs["Subsurface Weight"].default_value = sss
        p.inputs["Subsurface Radius"].default_value = (0.9, 0.45, 0.3)
        p.inputs["Subsurface Scale"].default_value = 0.004
    return m

def mat_tex(name, stem, sheen=0.25, bump=0.4):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    p = N["Principled BSDF"]
    def img(suffix, noncolor):
        t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TEX, f"{stem}_{suffix}.png"), check_existing=True)
        if noncolor: t.image.colorspace_settings.name = "Non-Color"
        return t
    c, orm, h = img("col", False), img("orm", True), img("nrm", True)
    L.new(c.outputs["Color"], p.inputs["Base Color"])
    sep = N.new("ShaderNodeSeparateColor"); L.new(orm.outputs["Color"], sep.inputs["Color"])   # glTF packing: G rough, B metal
    L.new(sep.outputs["Green"], p.inputs["Roughness"]); L.new(sep.outputs["Blue"], p.inputs["Metallic"])
    b = N.new("ShaderNodeNormalMap"); b.inputs["Strength"].default_value = bump * 1.5   # a real normal map: exports to glTF
    L.new(h.outputs["Color"], b.inputs["Color"]); L.new(b.outputs["Normal"], p.inputs["Normal"])
    p.inputs["Sheen Weight"].default_value = sheen; p.inputs["Sheen Roughness"].default_value = 0.4
    return m

# ======================================================================= helpers
def mesh_obj(name, verts, faces, uvs=None, mat=None, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    if uvs is not None:
        uvl = me.uv_layers.new(name="UVMap")
        for poly in me.polygons:
            for li, vi in zip(poly.loop_indices, poly.vertices): uvl.data[li].uv = uvs[vi]
    if smooth: me.shade_smooth() if hasattr(me, "shade_smooth") else [setattr(p, "use_smooth", True) for p in me.polygons]
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if mat: o.data.materials.append(mat)
    return o

def grid_faces(nu, nv, wrap_u=False):
    f = []
    for i in range(nu - (0 if wrap_u else 1)):
        for j in range(nv - 1):
            a = i * nv + j; b = ((i + 1) % nu) * nv + j
            f.append((a, b, b + 1, a + 1))
    return f

def solidify(o, t, offset=1.0):
    md = o.modifiers.new("thick", "SOLIDIFY"); md.thickness = t; md.offset = offset

def bvh_of(objs):
    """BVH in world space of the evaluated meshes."""
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    for o in objs:
        me = o.evaluated_get(dg).to_mesh()
        tmp = bmesh.new(); tmp.from_mesh(me); tmp.transform(o.matrix_world)
        m2 = bpy.data.meshes.new("_t"); tmp.to_mesh(m2); tmp.free(); bm.from_mesh(m2); bpy.data.meshes.remove(m2)
        o.evaluated_get(dg).to_mesh_clear()
    t = BVHTree.FromBMesh(bm); bm.free(); return t

def cast_in(tree, origin, target, offset, fallback=None):
    """ray from `origin` toward `target`; returns hit + offset back toward the origin (or fallback)."""
    d = (target - origin); dist = d.length; d.normalize()
    hit, nrm, idx, t = tree.ray_cast(origin, d, dist)
    if hit is None: return fallback
    return hit - d * offset

# ======================================================================= body + landmarks
def landmarks(body):
    me = body.data
    gi = {g.index: g.name for g in body.vertex_groups}
    co = np.array([body.matrix_world @ v.co for v in me.vertices])
    dom = []
    for v in me.vertices:
        best = max(((gi[g.group], g.weight) for g in v.groups if not gi[g.group] in ("body", "Left", "Right", "Mid", "HelperGeometry", "JointCubes")),
                   key=lambda t: t[1], default=("", 0))
        dom.append(best[0])
    dom = np.array(dom)
    arm = np.array([any(k in n for k in ("shoulder01", "upperarm", "lowerarm", "wrist", "finger", "metacarpal")) for n in dom])
    leg = np.array([any(k in n for k in ("upperleg", "lowerleg", "foot", "toe")) for n in dom])
    H = co[:, 2].max()
    def width(z0, z1, mask):
        s = mask & (co[:, 2] > z0) & (co[:, 2] < z1)
        return co[s, 0].max() - co[s, 0].min() if s.any() else 0
    trunk = ~arm
    zs = np.linspace(0.56 * H, 0.70 * H, 40)
    waist = min(zs, key=lambda z: width(z - 0.008, z + 0.008, trunk & ~leg))
    zs = np.linspace(0.44 * H, 0.56 * H, 40)
    hip = max(zs, key=lambda z: width(z - 0.008, z + 0.008, trunk))
    ears = co[dom == "head"]  # fallback
    L = dict(H=H, waist=float(waist), hip=float(hip), co=co, dom=dom, arm=arm, leg=leg)
    # shoulder top (her left, +X): highest clavicle/shoulder point at x ≈ 0.6·half-shoulder
    sh = (np.char.find(dom.astype(str), "clavicle.L") >= 0) | (np.char.find(dom.astype(str), "shoulder01.L") >= 0)
    ds = dom.astype(str)
    ua = np.char.startswith(ds, "upperarm01.L") | np.char.startswith(ds, "shoulder01.L")
    tip_x = float(co[ua][np.argmax(co[ua][:, 2] + 0.5 * co[ua][:, 0])][0])   # the shoulder tip (acromion area)
    L["shoulder_x"] = tip_x
    nkm = np.char.startswith(ds, "neck")
    neck_base = float(co[nkm][:, 2].min())
    xs = 0.62 * tip_x + 0.015
    band = (np.abs(co[:, 0] - xs) < 0.012) & (co[:, 2] < neck_base + 0.05) & (co[:, 2] > 0.7 * H)
    L["shoulder_L"] = co[band][np.argmax(co[band][:, 2])]
    nk = np.char.startswith(dom.astype(str), "neck")
    L["neck_base_z"] = float(co[nk][:, 2].min()); L["neck_top_z"] = float(co[nk][:, 2].max())
    L["neck_c"] = co[nk].mean(0)
    hd = dom == "head"; L["head_c"] = co[hd].mean(0); L["head_top"] = float(co[hd][:, 2].max())
    L["head_back_y"] = float(co[hd][:, 1].max())
    for side, sx in (("L", 1), ("R", -1)):
        w = dom == f"wrist.{side}"; L[f"wrist_{side}"] = co[w].mean(0)
        la = dom == f"lowerarm02.{side}"; L[f"forearm_{side}"] = co[la].mean(0)
        fo = dom == f"foot.{side}"; L[f"foot_{side}"] = co[fo].mean(0)
        ll = dom == f"lowerleg02.{side}"; L[f"shin_{side}"] = co[ll].mean(0)
    # ears: the lowest point of each ear (vertex group "ears")
    eg = body.vertex_groups.get("ears")
    if eg:
        ev = np.array([body.matrix_world @ v.co for v in me.vertices if any(g.group == eg.index and g.weight > 0.5 for g in v.groups)])
        for side, s in (("L", 1), ("R", -1)):
            e = ev[ev[:, 0] * s > 0]; L[f"ear_{side}"] = e[np.argmin(e[:, 2])]
    return L

# ======================================================================= samloy (tube skirt)
def samloy(L, mat, tree_body):
    co, H = L["co"], L["H"]
    trunk = ~L["arm"]
    top = L["waist"] + 0.015; hem = 0.075 * H
    NA, NZ = 128, 70
    zs = np.linspace(top, hem, NZ)
    c = co[trunk & (np.abs(co[:, 2] - L["hip"]) < 0.02)][:, :2].mean(0)
    angs = np.linspace(0, 2 * np.pi, NA, endpoint=False)
    dirs = np.stack([np.cos(angs), np.sin(angs)], 1)
    def support(z, band=0.012):
        s = trunk & (np.abs(co[:, 2] - z) < band)
        while s.sum() < 40 and band < 0.08:
            band *= 1.5; s = trunk & (np.abs(co[:, 2] - z) < band)
        p = co[s][:, :2] - c
        return (p @ dirs.T).max(0)  # per angle
    s_hip = support(L["hip"])
    R = np.zeros((NZ, NA))
    for k, z in enumerate(zs):
        sz = support(z)
        if z >= L["hip"]:
            R[k] = sz + 0.008
        else:
            t = (L["hip"] - z) / (L["hip"] - hem)
            R[k] = np.maximum(s_hip * (1 - 0.22 * t) + 0.010, sz + 0.012)
    # soft vertical folds, stronger toward the hem; none at centre front (the pleat band sits there)
    front = np.abs(np.angle(np.exp(1j * (angs + np.pi / 2))))  # 0 at −Y
    for k, z in enumerate(zs):
        t = max(0.0, (L["hip"] - z) / (L["hip"] - hem))
        R[k] += 0.004 * t * np.sin(angs * 17 + 0.7) * np.clip(front / 0.4, 0, 1)
    verts, uvs = [], []
    circ = 2 * np.pi * R.mean()
    for i, a in enumerate(angs):
        for k, z in enumerate(zs):
            x, y = c + dirs[i] * R[k, i]
            verts.append((x, y, z)); uvs.append((i / NA * circ / 0.30, (z - hem) / 0.30))
    # close the seam: duplicate column 0 at the end so UVs do not wrap backwards
    for k, z in enumerate(zs):
        x, y = c + dirs[0] * R[k, 0]; verts.append((x, y, z)); uvs.append((circ / 0.30, (z - hem) / 0.30))
    nu = NA + 1
    o = mesh_obj("KA3D_samloy", verts, grid_faces(nu, NZ), uvs, mat)
    solidify(o, 0.003, -1)
    L["skirt_R"], L["skirt_c"], L["skirt_zs"], L["skirt_angs"] = R, c, zs, angs
    return o

def skirt_point(L, ang, z):
    R, c, zs, angs = L["skirt_R"], L["skirt_c"], L["skirt_zs"], L["skirt_angs"]
    k = int(np.clip(np.searchsorted(-zs, -z), 0, len(zs) - 1))
    i = int(round((ang % (2 * np.pi)) / (2 * np.pi) * len(angs))) % len(angs)
    return Vector((c[0] + math.cos(ang) * R[k, i], c[1] + math.sin(ang) * R[k, i], z)), R[k, i]

def pleat_band(L, mat):
    """the band of stacked pleats down the centre front of the samloy, under the buckle: flat, with fine horizontal
    fold lines (PHOTO pp. 25, 33)."""
    zs = np.linspace(L["waist"] - 0.03, 0.075 * L["H"] + 0.003, 260)
    W = 0.075; nx = 9
    verts, uvs = [], []
    for j in range(nx):
        u = j / (nx - 1); x = -W / 2 + W * u
        edge = 0.004 * (1 - min(1.0, min(u, 1 - u) / 0.12))          # the band's edges turn back to the skirt
        for k, z in enumerate(zs):
            p, _ = skirt_point(L, -math.pi / 2 + x / 0.14, z)
            verts.append((x + L["skirt_c"][0], p.y - 0.009 + edge - 0.0025 * (k % 2), z)); uvs.append((u, k / 2))
    o = mesh_obj("KA3D_samloy_pleats", verts, grid_faces(nx, len(zs)), uvs, mat, smooth=False)
    solidify(o, 0.002, -1); return o

def waistband(L, tree, mat):
    """the samloy's folded top: a plain silk band, a hand wide, showing between the sbai and the belt (PHOTO pp. 21, 25)."""
    n = 96; zt, zb = L["waist"] + 0.02, L["waist"] - 0.02; rows = 9
    verts, uvs = [], []
    for r in range(rows):
        z = zt + (zb - zt) * r / (rows - 1)
        ring = ring_wrap(L, tree, z, 0.004 + 0.0025 * (r % 2), n)
        for i in range(n): verts.append(ring[i]); uvs.append((i / n, r / (rows - 1)))
    faces = [(r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i) for r in range(rows - 1) for i in range(n)]
    o = mesh_obj("KA3D_samloy_waistband", verts, faces, uvs, mat); solidify(o, 0.003, 1); return o

def waist_fan(L, mat):
    """the samloy's spare cloth folded into accordion pleats and pulled UP behind the belt at her LEFT waist, front:
    it stands about a hand above the belt, leaning to her left (PHOTO p. 25) — what it is exactly: tailor Q5."""
    ang = -math.pi / 2 + 0.50  # front-left, inside the fringe
    base, _ = skirt_point(L, ang, L["waist"] - 0.045)
    out = Vector((math.cos(ang), math.sin(ang), 0)); side = Vector((-math.sin(ang), math.cos(ang), 0))
    n, Rf, folds = 48, 0.13, 12
    verts, faces, uvs = [base + out * 0.016], [], [(0.5, 0)]
    for i in range(n + 1):
        a = math.radians(55) + math.radians(55) * i / n  # a narrow fan, nearly upright, leaning to her left
        tri = abs(((i / n * folds) % 1.0) - 0.5) * 2
        d = side * math.cos(a) + Vector((0, 0, 1)) * math.sin(a)
        verts.append(base + d * Rf * (0.9 + 0.1 * math.sin(math.pi * i / n)) + out * (0.026 + 0.012 * tri)); uvs.append((i / n, 1))
    for i in range(n): faces.append((0, i + 1, i + 2))
    o = mesh_obj("KA3D_waist_fan", verts, faces, uvs, mat, smooth=False); solidify(o, 0.004, 0); o.modifiers.new("bev", "BEVEL").width = 0.0015; return o

# ======================================================================= bodice (fitted, one-shouldered: right shoulder bare)
def bodice(body, L, mat, name="KA3D_bodice", offset=0.006, top_drop=0.0, bottom_drop=0.03, thick=0.002, uv="cyl", band=None, front_only=False):
    bm = bmesh.new(); bm.from_mesh(body.data); bm.transform(body.matrix_world)
    bm.verts.ensure_lookup_table()
    dom, arm = L["dom"], L["arm"]
    sx = L["shoulder_L"]; H = L["H"]
    # diagonal top line: from under the RIGHT arm (x −, lower) to the LEFT shoulder top (x +, high)
    p_r = Vector((-0.16, 0, L["neck_base_z"] - 0.15 - top_drop)); p_l = Vector((sx[0] - 0.02, 0, sx[2] + 0.045 - top_drop))   # at the shoulder, next to the neck (PHOTO pp. 21, 25, 33)
    def below_line(v):
        t = (v.x - p_r.x) / (p_l.x - p_r.x); zl = p_r.z + (p_l.z - p_r.z) * np.clip(t, 0, 1)
        return v.z < zl
    keep_v = set()
    for v in bm.verts:
        n = dom[v.index]
        if (not arm[v.index]) and not L["leg"][v.index] and not n.startswith(("neck", "head")) and v.co.z > L["waist"] - 0.08 and v.co.z < L["neck_base_z"] + 0.02:
            keep_v.add(v.index)
    dead = [f for f in bm.faces if not all(v.index in keep_v for v in f.verts)]
    bmesh.ops.delete(bm, geom=dead, context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    dline = (p_l - p_r).normalized(); nrm = Vector((-dline.z, 0, dline.x))  # in the x–z plane, pointing up
    if nrm.z < 0: nrm = -nrm
    g = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=g, plane_co=p_r, plane_no=nrm, clear_outer=True)
    if band:
        g = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=g, plane_co=p_r - nrm * band, plane_no=-nrm, clear_outer=True)
    g = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=g, plane_co=Vector((0, 0, L["waist"] - bottom_drop)), plane_no=Vector((0, 0, -1)), clear_outer=True)
    if front_only:      # the diagonal pass crosses the FRONT only; at the back it exists only on top of the left shoulder
        cy = L["neck_c"][1]
        dead = [f for f in bm.faces if any(v.co.y > cy + 0.02 and not (v.co.x > 0.02 and v.co.z > sx[2] - 0.06) for v in f.verts)]
        bmesh.ops.delete(bm, geom=dead, context="FACES")
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.verts.ensure_lookup_table()
    bm.normal_update()
    for v in bm.verts: v.co += v.normal * offset
    # smooth the cleavage a little (a fitted top bridges between the breasts)
    for _ in range(4): bmesh.ops.smooth_vert(bm, verts=bm.verts[:], factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=False)
    uvl = bm.loops.layers.uv.new("UVMap") if not bm.loops.layers.uv else bm.loops.layers.uv[0]
    c = L["skirt_c"]
    for f in bm.faces:
        for lp in f.loops:
            p = lp.vert.co; a = math.atan2(p.x - c[0], -(p.y - c[1]))
            if uv == "cyl":
                lp[uvl].uv = (a * 0.14 / 0.12, p.z / 0.12)
            else:   # sbai cloth: v across its width, measured down from the diagonal top edge (the border runs along it)
                d = (Vector((p.x, 0, p.z)) - p_r).dot(nrm)          # ≤ 0 below the edge
                lp[uvl].uv = (a * 0.15 / 0.84, 1.0 + d / 0.42)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    o.data.materials.append(mat); solidify(o, thick, 1)
    return o

# ======================================================================= sbai phuoy (over the LEFT shoulder, end down the back)
def sbai(L, mat, tree, fringe_mat):
    sx = L["shoulder_L"]; H = L["H"]
    piv = Vector((sx[0], sx[1], sx[2] - 0.07))  # inside the shoulder
    z_front_end = piv.z - 0.045            # in front it only reaches the chest wrap (KA3D_sbai_wrap), which it continues
    z_back_end = 0.30 * H               # back end falls to about the back of the knee (PHOTO p. 21)
    # path stations (s along the sbai): front part (bottom → pivot height), over the shoulder (arc), back part
    st = []
    for z in np.linspace(piv.z - 0.13, z_back_end, 40): st.append(("back", z))   # the shoulder part is the cape (sbai_cape)
    x_out = L["shoulder_x"] + 0.035                     # hangs behind the left shoulder and arm
    def centre_w(kind, val):
        if kind == "front":
            t = (val - z_front_end) / (piv.z - z_front_end)  # 0 bottom → 1 shoulder
            w = 0.12
        elif kind == "top":
            w = 0.12
        else:
            t = (piv.z - val) / (piv.z - z_back_end)          # 0 shoulder → 1 bottom
            w = 0.17 + 0.03 * min(1, t * 1.8)
        return x_out - w / 2, w
    NV = 17
    rows = []
    for kind, val in st:
        cx, w = centre_w(kind, val)
        row = []
        for j in range(NV):
            x = cx - w / 2 + w * j / (NV - 1)
            if kind == "front":
                o, tgt = Vector((x, -1.0, val)), Vector((x, piv.y, val))
            elif kind == "back":
                o, tgt = Vector((x, 1.0, val)), Vector((x, piv.y, val))
            else:
                a = math.radians(val); d = Vector((0, math.sin(a), math.cos(a)))
                o, tgt = Vector((x, piv.y, piv.z)) + d * 1.0, Vector((x, piv.y, piv.z))
            row.append((o, tgt))
        rows.append((kind, val, row))
    # ray-cast distances; thick cloth → take the most outward hit in a window (bridges hollows)
    D = np.full((len(rows), NV), np.nan)
    for i, (kind, val, row) in enumerate(rows):
        for j, (o, tgt) in enumerate(row):
            d = (tgt - o); dist = d.length; d.normalize()
            hit = tree.ray_cast(o, d, dist)[0]
            if hit is not None: D[i, j] = (hit - o).length
    # fill misses (beyond the body edge) from neighbours in the row
    for i in range(len(rows)):
        r = D[i]
        if np.isnan(r).all(): r[:] = 1.0 - 0.02
        idx = np.where(~np.isnan(r))[0]; r[np.isnan(r)] = np.interp(np.where(np.isnan(r))[0], idx, r[idx])
    Dw = D.copy()
    for i in range(len(rows)):
        k = 1 if rows[i][0] == "top" else 3
        for j in range(NV): Dw[i, j] = D[i, max(0, j - k): j + k + 1].min()
    # back part hangs: below the shoulder blades it cannot follow the body inward (straight drop)
    kinds = [k for k, _, _ in rows]
    bi = [i for i, k in enumerate(kinds) if k == "back"]
    for n, i in enumerate(bi[1:], 1):
        Dw[i] = np.minimum(Dw[i], Dw[bi[n - 1]] + 0.004)
    # along-length smoothing window too
    D2 = Dw.copy()
    for i in range(len(rows)): D2[i] = Dw[max(0, i - 2): i + 3].min(0)
    verts, uvs = [], []
    s_len = 0.0; prev = None
    pts = []
    for i, (kind, val, row) in enumerate(rows):
        rp = []
        for j, (o, tgt) in enumerate(row):
            d = (tgt - o).normalized()
            rp.append(o + d * (D2[i, j] - 0.012))
        pts.append(rp)
    for i, rp in enumerate(pts):
        mid = rp[NV // 2]
        if prev is not None: s_len += (mid - prev).length
        prev = mid
        for j, p in enumerate(rp):
            verts.append(p); uvs.append((s_len / 0.45 * 2, j / (NV - 1)))
    # mesh is rows × NV: faces between consecutive rows
    nrow = len(pts)
    faces = []
    for i in range(nrow - 1):
        for j in range(NV - 1):
            a = i * NV + j; faces.append((a, a + NV, a + NV + 1, a + 1))
    o = mesh_obj("KA3D_sbai_phuoy", verts, faces, uvs, mat)
    solidify(o, 0.004, 0)
    sub = o.modifiers.new("smooth", "SUBSURF"); sub.levels = 1; sub.render_levels = 2
    return o, None, pts

def sbai_cape(body, L, mat, fringe_mat, gold):
    """the sbai where it lies over the LEFT shoulder: thick cloth covering the shoulder and the upper arm like a cape,
    its fringed lower edge running from the chest brooch out to the arm (PHOTO pp. 21, 25, 33). Built as the stiff
    'tent' (convex hull) over the shoulder, upper arm and left chest, open underneath."""
    import random; random.seed(3)
    sx = L["shoulder_L"]; dom, arm = L["dom"], L["arm"]
    bm = bmesh.new(); bm.from_mesh(body.data); bm.transform(body.matrix_world); bm.verts.ensure_lookup_table(); bm.normal_update()
    bad = []
    for v in bm.verts:
        n = dom[v.index]
        if n.startswith(("neck", "head")) or L["leg"][v.index] or any(k in n for k in ("lowerarm", "wrist", "finger", "metacarpal")) \
           or (arm[v.index] and v.co.x < 0) or v.co.z > L["neck_base_z"] + 0.05 or v.co.z < L["waist"]:
            bad.append(v)
        else: v.co += v.normal * 0.028
    bmesh.ops.delete(bm, geom=bad, context="VERTS")
    # the wrap's top edge (same line as in bodice()) → inner boundary A and lower edge B of the cape, in the x–z plane
    p_r = Vector((-0.16, 0, L["neck_base_z"] - 0.15 - 0.014)); p_l = Vector((sx[0] - 0.02, 0, sx[2] + 0.045 - 0.014))
    zl = lambda x: p_r.z + (p_l.z - p_r.z) * (x - p_r.x) / (p_l.x - p_r.x)
    N = Vector((sx[0] - 0.035, 0, zl(sx[0] - 0.035) + 0.01)); B = Vector((0.050, 0, L["waist"] + 0.035))
    ua = np.array([c for c, n in zip(L["co"], dom) if n.startswith("upperarm") and c[0] > 0])
    ez = sx[2] - 0.21; E = Vector((float(ua[np.abs(ua[:, 2] - ez) < 0.02][:, 0].max()) + 0.03, 0, ez))
    def plane(P, Q, keep):            # plane through P,Q (and the Y axis); normal pointing to the side that is REMOVED
        d = (Q - P).normalized(); n = Vector((-d.z, 0, d.x))
        if n.dot(keep - P) > 0: n = -n
        return P, n
    # one sheet with the chest wrap: its upper edge IS the wrap's neckline (just under the border), its lower edge the fringed diagonal
    q_r = Vector((p_r.x, 0, p_r.z - 0.022)); q_l = Vector((p_l.x, 0, p_l.z - 0.022))
    I0 = Vector((0.010, 0, L["neck_base_z"] + 0.02)); I1 = Vector((0.050, 0, L["waist"]))
    planes = [plane(I0, I1, Vector((0.3, 0, L["waist"] + 0.2))), plane(B, E, Vector((0.1, 0, 2.0)))]
    for pc, pn in planes:
        g = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=g, plane_co=pc, plane_no=pn, clear_outer=True)
    pts = [v.co.copy() for v in bm.verts]; bm.free()
    hb = bmesh.new()
    for p in pts: hb.verts.new(p)
    r = bmesh.ops.convex_hull(hb, input=hb.verts[:])
    bmesh.ops.delete(hb, geom=list({e for e in r["geom_interior"] + r["geom_unused"] if isinstance(e, bmesh.types.BMVert)}), context="VERTS")
    on = lambda v, k: abs((v.co - planes[k][0]).dot(planes[k][1])) < 0.0015
    low = [v.co.copy() for v in hb.verts if on(v, 1)]
    hb.normal_update()
    dead = [f for f in hb.faces if any(all(on(v, k) for v in f.verts) and abs(f.normal.dot(planes[k][1])) > 0.9 for k in (0, 1))]
    bmesh.ops.delete(hb, geom=dead, context="FACES")
    bmesh.ops.delete(hb, geom=[v for v in hb.verts if not v.link_faces], context="VERTS")
    # finer, even faces so the thick cloth shades smoothly
    bmesh.ops.triangulate(hb, faces=hb.faces[:])
    for _ in range(3):
        long_e = [e for e in hb.edges if e.calc_length() > 0.02]
        if not long_e: break
        bmesh.ops.subdivide_edges(hb, edges=long_e, cuts=1); bmesh.ops.triangulate(hb, faces=hb.faces[:])
    inner = [v for v in hb.verts if not v.is_boundary]
    for _ in range(3): bmesh.ops.smooth_vert(hb, verts=inner, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    # UV: u along the sbai (front → over the shoulder → back), v across it (neck side → arm side)
    piv = Vector((sx[0], sx[1], sx[2] - 0.07)); R = 0.09
    xs = [v.co.x for v in hb.verts]; x0, x1 = min(xs), max(xs); W = x1 - x0
    uvl = hb.loops.layers.uv.new("UVMap")
    def s_of(p):
        if p.z < piv.z: return (-(math.pi / 2) * R - (piv.z - p.z)) if p.y < piv.y else ((math.pi / 2) * R + (piv.z - p.z))
        return R * math.atan2(p.y - piv.y, p.z - piv.z)
    for f in hb.faces:
        for lp in f.loops:
            p = lp.vert.co; dB = (E - B).normalized()
            dist = -(p - planes[1][0]).dot(planes[1][1])      # up from the fringed edge: the border band runs along it
            lp[uvl].uv = (((p - B).dot(dB) + 0.7 * p.y) / 0.84, min(0.93, 0.005 + dist / 0.42))
    hb.verts.ensure_lookup_table(); hb.verts.index_update()
    pin_i = [v.index for v in hb.verts if v.is_boundary and on(v, 0)]
    low_i = [v.index for v in hb.verts if v.is_boundary and on(v, 1) and not on(v, 0)]
    me = bpy.data.meshes.new("KA3D_sbai_cape"); hb.to_mesh(me); hb.free()
    o = bpy.data.objects.new("KA3D_sbai_cape", me); bpy.context.scene.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    o.data.materials.append(mat)
    # thick but soft cloth: it lies ON the shoulder and upper arm (PHOTO pp. 21, 25) and only bridges the gap between
    # chest and arm. Pull every point down to the body, except where the body is far below (the bridge).
    tb = bvh_of([body])
    for v in o.data.vertices:
        near, nrm, idx, dist = tb.find_nearest(v.co)
        if near is None: continue
        w = min(1.0, max(0.0, 1.0 - (dist - 0.035) / 0.04))
        d = (v.co - near); d = d.normalized() if d.length > 1e-6 else nrm
        v.co = v.co.lerp(near + d * 0.018, w)
    o.data.update()
    solidify(o, 0.004, 1)
    sm = o.modifiers.new("soft", "SMOOTH"); sm.factor = 0.5; sm.iterations = 4
    # fringe along the FRONT lower edge
    low = [o.data.vertices[i].co.copy() for i in low_i]
    yc = sum(p.y for p in low) / len(low)
    front = sorted([p for p in low if p.y < yc], key=lambda p: p.x)
    chain = [front[0]]
    for p in front[1:]:
        if p.x - chain[-1].x > 0.004: chain.append(p)
    fv, ff = [], []
    seg = [(chain[i], chain[i + 1]) for i in range(len(chain) - 1)]
    tot = sum((b - a).length for a, b in seg); nstr = int(tot / 0.0035)
    for k in range(nstr):
        d = (k + 0.5) / nstr * tot
        for a, b_ in seg:
            l = (b_ - a).length
            if d <= l: top = a.lerp(b_, d / l); break
            d -= l
        if top.x < B.x + 0.03: continue
        ln = 0.075 + random.uniform(-0.008, 0.008)
        sway = Vector((random.uniform(-0.004, 0.004), random.uniform(-0.003, 0.0), 0))
        b = len(fv)
        for (dx, dy) in ((-0.0012, 0), (0.0012, 0), (0, -0.0015)):
            fv.append(top + Vector((dx, dy - 0.002, 0.004))); fv.append(top + Vector((dx, dy - 0.002, -ln)) + sway)
        ff += [(b, b + 1, b + 3, b + 2), (b + 2, b + 3, b + 5, b + 4), (b + 4, b + 5, b + 1, b)]
    fo = mesh_obj("KA3D_sbai_fringe", fv, ff, None, fringe_mat, smooth=False)
    # the gold brooch where the cape's edge meets the chest
    c = min(chain, key=lambda p: abs(p.x - (B.x + 0.02))) ; zc = L["neck_base_z"] - 0.10; xc = 0.045
    c = cast_in(bvh_of([o]), Vector((xc, -1.0, zc)), Vector((xc, 0.2, zc)), 0.006) or Vector((xc, c.y - 0.01, zc)); objs = []
    bpy.ops.mesh.primitive_cylinder_add(radius=0.026, depth=0.006, vertices=40, location=c, rotation=(math.radians(90), 0, 0)); objs.append(bpy.context.object)
    for k in range(10):
        a = 2 * math.pi * k / 10
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.008, segments=12, ring_count=8, location=c + Vector((math.cos(a) * 0.020, -0.004, math.sin(a) * 0.020)))
        pe = bpy.context.object; pe.scale = (1.0, 0.45, 0.6); pe.rotation_euler = (0, -a, 0); objs.append(pe)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.010, location=c + Vector((0, -0.005, 0))); dm = bpy.context.object; dm.scale = (1, 0.6, 1); objs.append(dm)
    for q in objs: q.data.materials.append(gold)
    br = join(objs, "KA3D_sbai_brooch"); L["brooch"] = c.copy()
    return o, fo, br

def sbai_end_flap(L, mat, tree, fringe_mat):
    """the fringed end of the sbai showing at her LEFT waist, lying over the belt (PHOTO pp. 25, 33)."""
    import random; random.seed(3)
    x0, x1 = 0.025, L["shoulder_x"] - 0.03
    z1, z0 = L["waist"] + 0.07, L["waist"] - 0.055
    NX, NZ = 13, 8
    verts, uvs, grid = [], [], []
    for i in range(NX):
        x = x0 + (x1 - x0) * i / (NX - 1); col = []
        for k in range(NZ):
            z = z1 + (z0 - z1) * k / (NZ - 1)
            p = cast_in(tree, Vector((x, -1.0, z)), Vector((x, 0.05, z)), 0.012) or Vector((x, -0.12, z))
            col.append(p)
        ymin = min(q.y for q in col)                      # a thick end piece hangs flat from its most forward point
        for k, q in enumerate(col):
            q = Vector((q.x, min(q.y, ymin + 0.004 * (NZ - 1 - k)), q.z)); col[k] = q
            verts.append(q); uvs.append((i / (NX - 1) * (x1 - x0) / 0.84, 0.02 + 0.22 * (NZ - 1 - k) / (NZ - 1)))
        grid.append(col)
    flap = mesh_obj("KA3D_sbai_end", verts, grid_faces(NX, NZ), uvs, mat); solidify(flap, 0.004, 0)
    fv, ff = [], []
    nstr = 64
    for k in range(nstr):
        t = (k + 0.5) / nstr; fi = t * (NX - 1); i = min(NX - 2, int(fi))
        top = grid[i][-1].lerp(grid[i + 1][-1], fi - i); ln = 0.085 + random.uniform(-0.01, 0.01)
        sway = Vector((random.uniform(-0.004, 0.004), random.uniform(-0.003, 0.0), 0))
        b = len(fv)
        for (dx, dy) in ((-0.0012, 0), (0.0012, 0), (0, -0.0015)):
            fv.append(top + Vector((dx, dy, 0))); fv.append(top + Vector((dx, dy, -ln)) + sway)
        ff += [(b, b + 1, b + 3, b + 2), (b + 2, b + 3, b + 5, b + 4), (b + 4, b + 5, b + 1, b)]
    fo = mesh_obj("KA3D_sbai_fringe", fv, ff, None, fringe_mat, smooth=False)
    return fo

def sbai_cloth(L, emb_m, plain_m, tree, fringe_mat, gold, front=True, z_back_f=0.30):
    """the sbai phuoy as ONE long rectangular cloth (owner's photo + MoCFA pp. 21, 25, 33):
    a long narrow rectangle, bead-embroidered over its WHOLE length (owner's photo of one on the embroidery frame).
    One end (fringe on the short end) hangs in FRONT from the LEFT shoulder across the chest to about the waist;
    the cloth gathers over the left shoulder and the rest falls down the back to about the knee."""
    import random; random.seed(5)
    sx = L["shoulder_L"]; H = L["H"]
    piv = Vector((sx[0], sx[1], sx[2] - 0.07))
    z_end = L["waist"] + 0.085                 # the fringed end, just above the belt
    z_back = z_back_f * H
    xo = L["shoulder_x"] + 0.035               # outer (arm-side) long edge
    st = []
    if front:
        for z in np.linspace(z_end, piv.z, 26): st.append(("front", z))
        for a in np.linspace(-90, 90, 13)[1:-1]: st.append(("top", a))
    else:
        for a in np.linspace(-30, 90, 9)[:-1]: st.append(("top", a))
    for z in np.linspace(piv.z, z_back, 40): st.append(("back", z))
    W_TOP, W_FRONT, W_BACK = 0.115, 0.34, (0.22 if not front else 0.34)
    def edges(kind, val):
        if kind == "front":
            t = (val - z_end) / (piv.z - z_end)          # 0 at the end → 1 at the shoulder: the cloth gathers on the shoulder
            w = W_FRONT - (W_FRONT - W_TOP) * t ** 1.3
        elif kind == "top": w = W_TOP
        else:
            t = (piv.z - val) / (piv.z - z_back); w = W_TOP + (W_BACK - W_TOP) * min(1, t * 2.2)
        return xo - w, xo
    NV = 21
    rows = []
    for kind, val in st:
        x0, x1 = edges(kind, val); row = []
        for j in range(NV):
            x = x0 + (x1 - x0) * j / (NV - 1)
            if kind == "front": o, tgt = Vector((x, -1.0, val)), Vector((x, piv.y, val))
            elif kind == "back": o, tgt = Vector((x, 1.0, val)), Vector((x, piv.y, val))
            else:
                a = math.radians(val); d = Vector((0, math.sin(a), math.cos(a)))
                o, tgt = Vector((x, piv.y, piv.z)) + d * 1.0, Vector((x, piv.y, piv.z))
            row.append((o, tgt))
        rows.append((kind, val, row))
    D = np.full((len(rows), NV), np.nan)
    for i, (kind, val, row) in enumerate(rows):
        for j, (o, tgt) in enumerate(row):
            d = (tgt - o); dist = d.length; d.normalize()
            hit = tree.ray_cast(o, d, dist)[0]
            if hit is not None: D[i, j] = (hit - o).length
    for i in range(len(rows)):
        r = D[i]
        if np.isnan(r).all(): r[:] = 1.0 - 0.02
        idx = np.where(~np.isnan(r))[0]; r[np.isnan(r)] = np.interp(np.where(np.isnan(r))[0], idx, r[idx])
    Dw = D.copy()
    for i in range(len(rows)):
        k = 1 if rows[i][0] == "top" else 4
        for j in range(NV): Dw[i, j] = D[i, max(0, j - k): j + k + 1].min()
    kinds = [k for k, _, _ in rows]
    fi = [i for i, k in enumerate(kinds) if k == "front"][::-1]      # shoulder → end: below the bust the cloth hangs straight
    for n, i in enumerate(fi[1:], 1): Dw[i] = np.minimum(Dw[i], Dw[fi[n - 1]] + 0.006)
    bi = [i for i, k in enumerate(kinds) if k == "back"]
    for n, i in enumerate(bi[1:], 1): Dw[i] = np.minimum(Dw[i], Dw[bi[n - 1]] + 0.004)
    D2 = Dw.copy()
    for i in range(len(rows)): D2[i] = Dw[max(0, i - 2): i + 3].min(0)
    pts = []
    for i, (kind, val, row) in enumerate(rows):
        pts.append([o + (tgt - o).normalized() * (D2[i, j] - 0.012) for j, (o, tgt) in enumerate(row)])
    verts, uvs = [], []; s_len = 0.0; prev = None
    for rp in pts:
        mid = rp[NV // 2]
        if prev is not None: s_len += (mid - prev).length
        prev = mid
        for j, p in enumerate(rp): verts.append(p); uvs.append((s_len / 0.45 * 2, j / (NV - 1)))
    faces, fmat = [], []
    for i in range(len(pts) - 1):
        for j in range(NV - 1):
            a = i * NV + j; faces.append((a, a + NV, a + NV + 1, a + 1)); fmat.append(0)
    o = mesh_obj("KA3D_sbai_phuoy", verts, faces, uvs, emb_m)
    o.data.materials.append(plain_m)
    for p, m in zip(o.data.polygons, fmat): p.material_index = m
    solidify(o, 0.004, 0)
    md = o.modifiers["thick"]; md.material_offset = 1; md.material_offset_rim = 1      # the inner side: plain satin lining
    sub = o.modifiers.new("smooth", "SUBSURF"); sub.levels = 1; sub.render_levels = 2
    # fringe on the SHORT END of the decorated panel
    end = pts[0] if front else pts[-1]; fv, ff = [], []
    seg = [(end[i], end[i + 1]) for i in range(NV - 1)]; tot = sum((q - p).length for p, q in seg); nstr = int(tot / 0.0035)
    for k in range(nstr):
        d = (k + 0.5) / nstr * tot
        for p, q in seg:
            l = (q - p).length
            if d <= l: top = p.lerp(q, d / l); break
            d -= l
        ln = 0.075 + random.uniform(-0.008, 0.008)
        sway = Vector((random.uniform(-0.004, 0.004), random.uniform(-0.004, 0.0), 0))
        bb = len(fv)
        for (dx, dy) in ((-0.0012, 0), (0.0012, 0), (0, -0.0015)):
            fv.append(top + Vector((dx, dy - 0.003, 0.004))); fv.append(top + Vector((dx, dy - 0.003, -ln)) + sway)
        ff += [(bb, bb + 1, bb + 3, bb + 2), (bb + 2, bb + 3, bb + 5, bb + 4), (bb + 4, bb + 5, bb + 1, bb)]
    fo = mesh_obj("KA3D_sbai_fringe", fv, ff, None, fringe_mat, smooth=False)
    if not front: return o, fo, None
    # gold brooch on the panel, near the neck (PHOTO p. 25)
    zc = L["neck_base_z"] - 0.10; xc = 0.075
    c = cast_in(bvh_of([o]), Vector((xc, -1.0, zc)), Vector((xc, 0.2, zc)), 0.004) or Vector((xc, -0.15, zc)); objs = []
    bpy.ops.mesh.primitive_cylinder_add(radius=0.024, depth=0.006, vertices=40, location=c, rotation=(math.radians(90), 0, 0)); objs.append(bpy.context.object)
    for k in range(10):
        a = 2 * math.pi * k / 10
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0075, segments=12, ring_count=8, location=c + Vector((math.cos(a) * 0.019, -0.004, math.sin(a) * 0.019)))
        pe = bpy.context.object; pe.scale = (1.0, 0.45, 0.6); pe.rotation_euler = (0, -a, 0); objs.append(pe)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.009, location=c + Vector((0, -0.005, 0))); dm = bpy.context.object; dm.scale = (1, 0.6, 1); objs.append(dm)
    for q in objs: q.data.materials.append(gold)
    br = join(objs, "KA3D_sbai_brooch"); L["brooch"] = c.copy()
    return o, fo, br

# ======================================================================= belt + buckle
def ring_wrap(L, tree, z, offset, n=96, cx=None, cy=None, zfun=None):
    c = Vector((L["skirt_c"][0] if cx is None else cx, L["skirt_c"][1] if cy is None else cy, 0))
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        zz = z if zfun is None else zfun(a)
        o = Vector((c.x + math.cos(a), c.y + math.sin(a), zz)); t = Vector((c.x, c.y, zz))
        p = cast_in(tree, o, t, offset)
        pts.append(p if p is not None else (pts[-1] if pts else t))
    return pts

def belt(L, tree, gold):
    z = L["waist"] - 0.045; h = 0.05; n = 96
    lo = ring_wrap(L, tree, z - h / 2, 0.004, n); hi = ring_wrap(L, tree, z + h / 2, 0.004, n)
    verts = []; uvs = []
    for i in range(n): verts += [lo[i], hi[i]]; uvs += [(i / n * 12, 0), (i / n * 12, 1)]
    faces = [(2 * i, 2 * ((i + 1) % n), 2 * ((i + 1) % n) + 1, 2 * i + 1) for i in range(n)]
    band = mesh_obj("KA3D_belt", verts, faces, uvs, gold); solidify(band, 0.004, 1)
    # studded plaques along the band (cast-gold relief, not a link chain)
    objs = [band]
    mid = ring_wrap(L, tree, z, 0.008, 64)
    for i, p in enumerate(mid):
        for dz in (-0.012, 0.0, 0.012):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0045, segments=10, ring_count=6, location=p + Vector((0, 0, dz)))
            s = bpy.context.object; s.data.materials.append(gold); objs.append(s)
    # round buckle at centre front: disc + petals + dome
    front = ring_wrap(L, tree, z, 0.012, 4)[3]  # angle 270° = −Y
    bpy.ops.mesh.primitive_cylinder_add(radius=0.045, depth=0.008, vertices=48, location=front, rotation=(math.radians(90), 0, 0))
    d = bpy.context.object; d.data.materials.append(gold); objs.append(d)
    for k in range(12):
        a = 2 * math.pi * k / 12
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.011, segments=12, ring_count=8,
                                             location=front + Vector((math.cos(a) * 0.033, -0.006, math.sin(a) * 0.033)))
        pe = bpy.context.object; pe.scale = (1.0, 0.45, 0.6); pe.rotation_euler = (0, -a, 0); pe.data.materials.append(gold); objs.append(pe)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.016, location=front + Vector((0, -0.008, 0)))
    dm = bpy.context.object; dm.scale = (1, 0.6, 1); dm.data.materials.append(gold); objs.append(dm)
    return join(objs, "KA3D_belt")

def join(objs, name):
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join(); o = bpy.context.object; o.name = name; return o

# ======================================================================= jewellery
def beads_along(points, r, gold, name, step=0.009, squash=(1, 1, 1)):
    """a string of cast beads along a polyline (khsae chheang-style links), as one mesh."""
    objs = []
    acc = 0.0; prev = points[0]
    path = []
    for p in points[1:]:
        seg = (p - prev).length; n = max(1, int(seg / step))
        for k in range(n): path.append(prev.lerp(p, k / n))
        prev = p
    for i, p in enumerate(path):
        rr = r * (1.25 if i % 4 == 0 else 0.85)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=rr, segments=8, ring_count=6, location=p)
        o = bpy.context.object; o.scale = squash; o.data.materials.append(gold); objs.append(o)
    return join(objs, name)

def chains_chheang(L, tree, gold):
    """three or more chains ACROSS the upper body (MoCFA p. 21) — draft: from the left shoulder diagonally to the right waist."""
    sx = L["shoulder_L"]; out = []
    for k in range(3):
        off = 0.035 * k
        bc = L["brooch"]                       # from the brooch down to her RIGHT hip, over the belt (PHOTO p. 25)
        a = Vector((bc.x - 0.01 - off * 0.2, 0, bc.z - 0.02))
        b = Vector((-0.135 + off * 0.5, 0, L["waist"] - 0.10 - off * 0.8))
        pts = []
        for t in np.linspace(0, 1, 40):
            p = a.lerp(b, t); p.z -= 0.02 * math.sin(math.pi * t)  # slight sag
            q = cast_in(tree, Vector((p.x, -1, p.z)), Vector((p.x, 0.1, p.z)), 0.006 + 0.002 * k)
            if q is not None: pts.append(q)
        if len(pts) > 2: out.append(beads_along(pts, 0.0032, gold, f"KA3D_khsae_chheang_{k+1}"))
    return out

def pendant_necklace(L, tree, gold):
    nc = L["neck_c"]; z0 = L["neck_base_z"] - 0.005
    pts = ring_wrap(L, tree, z0, 0.004, 64, cx=nc[0], cy=nc[1] + 0.005,
                    zfun=lambda a: z0 - 0.045 * max(0, -math.sin(a)) ** 1.5)
    chain = beads_along(pts + [pts[0]], 0.0022, gold, "KA3D_khsae_kor_bantaung_chi", step=0.006)
    front = min(pts, key=lambda p: p.y)
    objs = [chain]
    bpy.ops.mesh.primitive_cylinder_add(radius=0.016, depth=0.005, vertices=32, location=front + Vector((0, -0.004, -0.018)), rotation=(math.radians(90), 0, 0))
    objs.append(bpy.context.object)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.008, location=front + Vector((0, -0.008, -0.018)))
    objs.append(bpy.context.object)
    bpy.ops.mesh.primitive_cone_add(radius1=0.008, radius2=0.0, depth=0.022, location=front + Vector((0, -0.004, -0.045)), rotation=(math.radians(180), 0, 0))
    objs.append(bpy.context.object)
    for o in objs[1:]: o.data.materials.append(gold)
    return join(objs, "KA3D_pendant_necklace")

def earrings(L, gold):
    out = []
    for side in ("L", "R"):
        e = L.get(f"ear_{side}")
        if e is None: continue
        top = Vector(e) + Vector((0, 0, -0.004)); objs = []
        for k, (r, h) in enumerate(((0.006, 0.012), (0.009, 0.014), (0.012, 0.016))):  # 3 tiers, widening (PHOTO p. 21)
            z = top.z - 0.008 - k * 0.017
            bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r * 0.35, depth=h, vertices=16, location=(top.x, top.y, z))
            objs.append(bpy.context.object)
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0025, location=(top.x, top.y, z - h / 2 - 0.002)); objs.append(bpy.context.object)
        for o in objs: o.data.materials.append(gold)
        out.append(join(objs, f"KA3D_earring_{side}"))
    return out

def ring_around(center, axis, radius, minor, gold, name, beads=0):
    axis = Vector(axis).normalized()
    bpy.ops.mesh.primitive_torus_add(major_radius=radius, minor_radius=minor, major_segments=40, minor_segments=10, location=center)
    o = bpy.context.object
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(axis)
    o.data.materials.append(gold); o.name = name
    if beads:
        objs = [o]
        q = o.rotation_quaternion
        for k in range(beads):
            a = 2 * math.pi * k / beads
            p = center + q @ Vector((math.cos(a) * radius, math.sin(a) * radius, 0))
            bpy.ops.mesh.primitive_uv_sphere_add(radius=minor * 1.5, segments=8, ring_count=6, location=p)
            bpy.context.object.data.materials.append(gold); objs.append(bpy.context.object)
        o = join(objs, name)
    return o

def bangles(L, gold, silver):
    out = []
    for side in ("L", "R"):
        w = Vector(L[f"wrist_{side}"]); fa = Vector(L[f"forearm_{side}"])
        axis = (w - fa).normalized()
        styles = [(0.034, 0.0035, gold, 0), (0.035, 0.003, gold, 22), (0.036, 0.0035, silver, 26), (0.037, 0.005, gold, 0), (0.039, 0.004, gold, 18)]
        for k, (r, m, mt, b) in enumerate(styles):  # stacked up the forearm from the wrist (PHOTO pp. 22, 25)
            c = w - axis * (0.005 + k * 0.0095)
            out.append(ring_around(c, axis, r, m, mt, f"KA3D_bangle_{side}{k+1}", beads=b))
    return out

def anklets(L, gold):
    out = []
    for side in ("L", "R"):
        f = Vector(L[f"foot_{side}"]); sh = Vector(L[f"shin_{side}"])
        co = L["co"]; z = 0.085
        s = (np.abs(co[:, 2] - z) < 0.006) & (co[:, 0] * (1 if side == "L" else -1) > 0) & L["leg"]
        c = co[s].mean(0); r = np.hypot(co[s][:, 0] - c[0], co[s][:, 1] - c[1]).max()
        for k in range(2):
            out.append(ring_around(Vector((c[0], c[1], z - 0.012 * k)), (0, 0, 1), r + 0.010, 0.0055, gold, f"KA3D_anklet_{side}{k+1}", beads=24 if k == 0 else 0))
    return out

# ======================================================================= hair: sleek cap + bun + gold fan of flower-tipped pins
def hair(body, L, hair_mat, gold):
    bm = bmesh.new(); bm.from_mesh(body.data); bm.transform(body.matrix_world)
    sg = body.vertex_groups.get("scalp")
    dom = L["dom"]
    hc = Vector(L["head_c"]); top = L["head_top"]
    keep = set()
    dl = bm.verts.layers.deform.active
    for v in bm.verts:
        if sg is not None and v[dl].get(sg.index, 0) > 0.3: keep.add(v.index)
    print("HAIR scalp verts", len(keep))
    dead = [f for f in bm.faces if not all(v.index in keep for v in f.verts)]
    bmesh.ops.delete(bm, geom=dead, context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.normal_update()
    for v in bm.verts: v.co += v.normal * 0.004
    me = bpy.data.meshes.new("KA3D_hair"); bm.to_mesh(me); bm.free()
    cap = bpy.data.objects.new("KA3D_hair", me); bpy.context.scene.collection.objects.link(cap)
    for p in me.polygons: p.use_smooth = True
    cap.data.materials.append(hair_mat); solidify(cap, 0.004, 1)
    # bun at the back of the head, slightly low (PHOTO p. 22)
    bun_c = Vector((hc.x, L["head_back_y"] + 0.025, hc.z - 0.015))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, segments=32, ring_count=16, location=bun_c)
    bun = bpy.context.object; bun.name = "KA3D_hair_bun"; bun.scale = (1.0, 0.75, 0.85); bun.data.materials.append(hair_mat)
    bpy.ops.object.shade_smooth()
    # gold fan ornament around the upper half of the bun: a curved band + flower-tipped pins (PHOTO p. 22)
    objs = []
    n = 11; R0, R1 = 0.05, 0.082
    for k in range(n):
        a = math.radians(-95 + 190 * k / (n - 1))  # from her right, over the top, to her left (in the back plane)
        d = Vector((math.sin(a) * 0.9, 0.45, math.cos(a))).normalized()
        p0 = bun_c + d * R0; p1 = bun_c + d * R1
        mid = (p0 + p1) / 2; ln = (p1 - p0).length
        bpy.ops.mesh.primitive_cylinder_add(radius=0.0016, depth=ln, vertices=8, location=mid)
        pin = bpy.context.object; pin.rotation_mode = "QUATERNION"; pin.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d); objs.append(pin)
        # 8-point flower head facing backward (+Y)
        for j in range(8):
            b = 2 * math.pi * j / 8
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0055, segments=8, ring_count=6, location=p1 + Vector((math.cos(b) * 0.007, 0.002, math.sin(b) * 0.007)))
            pe = bpy.context.object; pe.scale = (1, 0.4, 0.55); pe.rotation_euler = (0, -b, 0); objs.append(pe)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.004, location=p1 + Vector((0, 0.004, 0))); objs.append(bpy.context.object)
    # the comb band (arc of beads) at the base of the pins
    arc = [bun_c + Vector((math.sin(math.radians(a)) * 0.9, 0.45, math.cos(math.radians(a)))).normalized() * (R0 + 0.004) for a in range(-100, 101, 4)]
    objs.append(beads_along(arc, 0.004, gold, "_arc", step=0.006))
    for o in objs: o.data.materials.clear(); o.data.materials.append(gold)
    fan = join(objs, "KA3D_hair_fan")
    return [cap, bun, fan]

# ======================================================================= eyes (simple, the face is locked separately)
def eyes(body, L, mat):
    out = []
    white = mat_basic("KA3D_eye_white", (0.93, 0.92, 0.9), rough=0.25)
    ds = L["dom"].astype(str)
    for side in ("L", "R"):
        m = np.char.startswith(ds, "orbicularis03." + side) | np.char.startswith(ds, "orbicularis04." + side)
        if not m.any(): continue
        ev = L["co"][m]; c = ev.mean(0); r = 0.0125
        cen = Vector((c[0], c[1] + r * 0.95, c[2]))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=cen); o = bpy.context.object; o.data.materials.append(white); bpy.ops.object.shade_smooth()
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r * 0.72, location=cen + Vector((0, -r * 0.42, 0))); i = bpy.context.object; i.data.materials.append(mat); bpy.ops.object.shade_smooth()
        out.append(join([o, i], f"KA3D_eye_{side}"))
    return out

# ======================================================================= main
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import body as B
    body = B.build()
    L = landmarks(body)
    print("LANDMARKS H %.3f waist %.3f hip %.3f shoulderL %s" % (L["H"], L["waist"], L["hip"], tuple(round(float(x), 3) for x in L["shoulder_L"])))
    skin = mat_basic("KA3D_skin", (0.70, 0.50, 0.38), rough=0.62, sss=0.12)
    body.data.materials.clear(); body.data.materials.append(skin)
    gold = mat_basic("KA3D_gold", (1.0, 0.78, 0.36), metal=1.0, rough=0.28)
    silver = mat_basic("KA3D_silver", (0.92, 0.92, 0.9), metal=1.0, rough=0.25)
    hairm = mat_basic("KA3D_hair", (0.03, 0.022, 0.018), rough=0.32)
    eye_m = mat_basic("KA3D_eye", (0.06, 0.04, 0.03), rough=0.1)
    sarabap = mat_tex("KA3D_sarabap_silk", "sarabap", sheen=0.3)
    sbai_m = mat_tex("KA3D_sbai_phuoy", "sbai", sheen=0.2, bump=0.6)
    bod_m = mat_tex("KA3D_bodice", "bodice", sheen=0.2, bump=0.5)
    fringe_m = mat_basic("KA3D_fringe", (0.95, 0.74, 0.32), metal=0.6, rough=0.45)
    tb = bvh_of([body])
    sk = samloy(L, sarabap, tb); pl = pleat_band(L, mat_basic("KA3D_samloy_pleat_silk", (0.80, 0.52, 0.14), metal=0.3, rough=0.4, sheen=0.4))
    bo = bodice(body, L, mat_basic("KA3D_blouse_silk", (0.90, 0.76, 0.42), metal=0.15, rough=0.35, sheen=0.4))
    # the sbai must not climb onto the arms: a copy of the body without the arms (the shoulder cap stays)
    bmt = bmesh.new(); bmt.from_mesh(body.data)
    armv = {v.index for v in bmt.verts if (L["arm"][v.index] and "shoulder01" not in L["dom"][v.index]) or v.co.z > L["neck_base_z"] + 0.03}
    bmesh.ops.delete(bmt, geom=[f for f in bmt.faces if any(v.index in armv for v in f.verts)], context="FACES")
    tme = bpy.data.meshes.new("_trunk"); bmt.to_mesh(tme); bmt.free()
    trunk = bpy.data.objects.new("_trunk", tme); bpy.context.scene.collection.objects.link(trunk)
    # the sbai's chest wrap: its top edge runs from under the RIGHT arm up to the LEFT shoulder (PHOTO pp. 21, 23, 25, 33)
    sbaiw_m = mat_tex("KA3D_sbai_phuoy_wide", "sbaiw", sheen=0.2, bump=0.6)
    t_base = bvh_of([trunk, sk, bo, pl])
    silk = mat_basic("KA3D_samloy_silk_plain", (0.78, 0.50, 0.12), metal=0.35, rough=0.36, sheen=0.4)
    wb = waistband(L, t_base, silk)
    t_wb = bvh_of([trunk, sk, bo, pl, wb])
    bl = belt(L, t_wb, gold)
    t_all = bvh_of([trunk, sk, bo, pl, wb, bl])
    sbai_plain = mat_basic("KA3D_sbai_lining_satin", (0.88, 0.87, 0.82), metal=0.2, rough=0.25, sheen=0.5)
    # the sbai as it is put on (owner's how-to video): 1) once round the chest, level, waist to under the bust;
    # 2) up the back to the LEFT shoulder, down diagonally across the chest and round again — its top edge from
    # under the RIGHT arm up to the LEFT shoulder; 3) the long end over the left shoulder, down the back behind the arm.
    t_bo = bvh_of([trunk, bo])
    rows = 12; zs = np.linspace(L["waist"] + 0.005, L["waist"] + 0.17, rows); n = 128
    va, ua = [], []
    for r, z in enumerate(zs):
        ring = ring_wrap(L, t_bo, z, 0.010, n)
        for i in range(n + 1): va.append(ring[i % n]); ua.append((i / n * 0.84 / 0.84 * 2.5, r / (rows - 1) * 0.42))
    fa = [(r * (n + 1) + i, r * (n + 1) + i + 1, (r + 1) * (n + 1) + i + 1, (r + 1) * (n + 1) + i) for r in range(rows - 1) for i in range(n)]
    wa = mesh_obj("KA3D_sbai_wrap_level", va, fa, ua, sbaiw_m); solidify(wa, 0.004, 1)
    wb2 = bodice(body, L, sbaiw_m, name="KA3D_sbai_wrap_diagonal", offset=0.026, top_drop=0.0, bottom_drop=0.0, thick=0.004, uv="sbai", band=0.30, front_only=True)
    t_wr = bvh_of([trunk, bo, wa, wb2, sk, pl, wb, bl])
    sb, fr, _ = sbai_cloth(L, sbai_plain, sbai_m, t_wr, fringe_m, gold, front=False, z_back_f=0.40)   # base = lining (body side), outer shell = embroidery
    sb.modifiers["thick"].material_offset_rim = 0
    # gold brooch on the chest (PHOTO p. 25)
    zc = L["neck_base_z"] - 0.11; xc = 0.05
    c = cast_in(bvh_of([wb2]), Vector((xc, -1.0, zc)), Vector((xc, 0.2, zc)), 0.004) or Vector((xc, -0.15, zc)); objs = []
    bpy.ops.mesh.primitive_cylinder_add(radius=0.026, depth=0.006, vertices=40, location=c, rotation=(math.radians(90), 0, 0)); objs.append(bpy.context.object)
    for k in range(10):
        a = 2 * math.pi * k / 10
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.008, segments=12, ring_count=8, location=c + Vector((math.cos(a) * 0.020, -0.004, math.sin(a) * 0.020)))
        pe = bpy.context.object; pe.scale = (1.0, 0.45, 0.6); pe.rotation_euler = (0, -a, 0); objs.append(pe)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.010, location=c + Vector((0, -0.005, 0))); dm = bpy.context.object; dm.scale = (1, 0.6, 1); objs.append(dm)
    for q in objs: q.data.materials.append(gold)
    br = join(objs, "KA3D_sbai_brooch"); L["brooch"] = c.copy()
    t_out = bvh_of([trunk, sk, bo, pl, wa, wb2, sb, wb, bl])
    bpy.data.objects.remove(trunk)
    fan = waist_fan(L, silk)
    ch = chains_chheang(L, t_out, gold)
    pn = pendant_necklace(L, t_out, gold)
    er = earrings(L, gold); bg = bangles(L, gold, silver); an = anklets(L, gold)
    hr = hair(body, L, hairm, gold); ey = eyes(body, L, eye_m)
    col = bpy.data.collections.new("KA3D_bride"); bpy.context.scene.collection.children.link(col)
    for o in list(bpy.context.scene.collection.objects):
        if o.name.startswith("KA3D_"):
            bpy.context.scene.collection.objects.unlink(o); col.objects.link(o)
    return L

if __name__ == "__main__":
    L = build()
    if A.get("save_blend"):
        bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=A["save_blend"], compress=True)
    if A.get("export_glb"):
        for o in bpy.context.scene.objects: o.select_set(o.name.startswith("KA3D_"))
        bpy.ops.export_scene.gltf(filepath=A["export_glb"], export_format="GLB", export_apply=True, use_selection=True, export_yup=True)
    tris = 0
    dg = bpy.context.evaluated_depsgraph_get()
    for o in bpy.context.scene.objects:
        if o.type == "MESH" and o.name.startswith("KA3D_"):
            me = o.evaluated_get(dg).to_mesh(); me.calc_loop_triangles(); tris += len(me.loop_triangles); o.evaluated_get(dg).to_mesh_clear()
    print("TRIANGLES", tris, "OBJECTS", len([o for o in bpy.context.scene.objects if o.name.startswith("KA3D_")]))
