"""groom.py — the KA3D groom, after MoCFA 2026 "Traditional Khmer Groom's Attire", pp. 26-28 (booklet only).

Outfit "kben" (p. 26): a high-collared tunic (av kot kar) to the upper thigh, long sleeves, buttoned down the front,
flap pockets on the chest and below the belt (p. 27); a chang kben (wrapped and tucked lower, here as the full
trousers it reads as, gathered below the knee) "in a colour coordinated with the bride's attire, most commonly
gold"; a decorative belt (khsae khem khat) and a pendant necklace (khsae kor bantaung chi) (p. 28); dark socks and
black shoes, as the photos show.
Outfit "samloy" (p. 27): the same tunic over a samloy (tube skirt) "in gold, deep red, or a combination of red tones".
Outfit "phay" (p. 28): a sarabap shirt (red in the photo) with the av phay (outer ceremonial robe) over it, and a samloy.
Colours: measured from the booklet photos, used as numbers only. Shapes and sizes are our estimates.
SCENE_ARGS: {"outfit": "kben"|"samloy"|"phay", "save_blend": ..., "tunic": [r,g,b], "lower": [r,g,b]}"""
import bpy, bmesh, math, os, sys, json
import numpy as np
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
B01 = os.path.join(HERE, "..", "..", "01-bride-sbai-phuoy-samloy", "build")   # in the repo: bride.py and body.py live there
if os.path.isdir(B01): sys.path.insert(1, os.path.abspath(B01))
import bride as BR
A = json.loads(os.environ.get("SCENE_ARGS", "{}"))
OUTFIT = A.get("outfit", "kben")
MAN = {"gender": 1.0, "age": 0.5, "muscle": 0.55, "weight": 0.48, "proportions": 0.6, "height": 0.6,
       "race": {"asian": 1.0, "caucasian": 0.0, "african": 0.0}}

def offset_part(body, L, keep, name, mat, off, thick, smooth=3, cut_top=None, box_uv=False):
    """a garment piece = the body faces where keep(vertex index, co) is true, pushed out along the normal."""
    bm = bmesh.new(); bm.from_mesh(body.data); bm.transform(body.matrix_world); bm.verts.ensure_lookup_table()
    ok = {v.index for v in bm.verts if keep(v.index, v.co)}
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(v.index in ok for v in f.verts)], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    if cut_top is not None:
        g = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=g, plane_co=Vector((0, 0, cut_top)), plane_no=Vector((0, 0, 1)), clear_outer=True)
    bm.normal_update()
    for v in bm.verts: v.co += v.normal * off
    for _ in range(smooth): bmesh.ops.smooth_vert(bm, verts=bm.verts[:], factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    for lay in list(bm.loops.layers.uv.values()): bm.loops.layers.uv.remove(lay)   # drop the body's own UV map
    uvl = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        n = f.normal
        for lp in f.loops:
            p = lp.vert.co
            if not box_uv: lp[uvl].uv = (math.atan2(p.x, -p.y) * 0.15 / 0.12, p.z / 0.12)
            elif abs(n.z) > 0.75: lp[uvl].uv = (p.x / 0.12, p.y / 0.12)             # tops of the shoulders and sleeves
            elif abs(n.y) >= abs(n.x): lp[uvl].uv = (p.x / 0.12, p.z / 0.12)         # front and back
            else: lp[uvl].uv = (p.y / 0.12, p.z / 0.12)                             # the sides
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    o.data.materials.append(mat); BR.solidify(o, thick, 1)
    return o

def loft(name, rings, mat, uscale=3.0, vscale=0.3, closed=True, v0=0.0):
    """rings: list of (z, [(x, y)] * NA) from top to bottom → a closed tube."""
    NA = len(rings[0][1]); V, U = [], []
    for i in range(NA + 1):                                  # vertex order as grid_faces wants it: around (outer), down (inner)
        for k, (z, pts) in enumerate(rings):
            x, y = pts[i % NA]; V.append((x, y, z)); U.append((i / NA * uscale, (z - v0) / vscale))
    return BR.mesh_obj(name, V, BR.grid_faces(NA + 1, len(rings)), U, mat)

TEXG = A.get("tex") or next((d for d in (os.path.join(HERE, "..", "textures"), os.path.join(HERE, "..", "tex", "groom")) if os.path.isdir(d)), "")
def mat_img(name, png, metal=0.1, rough=0.45, sheen=0.3):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; p = N["Principled BSDF"]
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TEXG, png), check_existing=True)
    m.node_tree.links.new(t.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Metallic"].default_value = metal; p.inputs["Roughness"].default_value = rough; p.inputs["Sheen Weight"].default_value = sheen
    return m

def support_fn(co, NA):
    angs = np.linspace(0, 2 * np.pi, NA, endpoint=False); dirs = np.stack([np.cos(angs), np.sin(angs)], 1)
    def support(mask, z, cen, band=0.012):
        s = mask & (np.abs(co[:, 2] - z) < band)
        while s.sum() < 20 and band < 0.08: band *= 1.5; s = mask & (np.abs(co[:, 2] - z) < band)
        return ((co[s][:, :2] - cen) @ dirs.T).max(0) if s.sum() else np.full(NA, 0.08)
    return angs, dirs, support

def flap(tree, x, z, w, h, mat, name, point=False):
    """a pocket flap: a small panel cast onto the tunic from the front (−Y)."""
    V, U = [], []; NX, NZ = 8, 4
    for j in range(NX):                                      # across (outer), down (inner): the order grid_faces wants
        for k in range(NZ):
            u = j / (NX - 1) - 0.5; t = k / (NZ - 1)
            zz = z - t * h * (1 - (0.35 * (1 - 2 * abs(u)) if point else 0) * 0) - (0.012 * (1 - 2 * abs(u)) * t if point else 0)
            p = BR.cast_in(tree, Vector((x + u * w, -1.0, zz)), Vector((x + u * w, 0.3, zz)), 0.002) or Vector((x + u * w, -0.15, zz))
            V.append(p); U.append((u, t))
    o = BR.mesh_obj(name, V, BR.grid_faces(NX, NZ), U, mat); BR.solidify(o, 0.003, 1); return o

def av_phay(body, L, c, support, dirs, angs, trunk, leg, hand, head, gold):
    """av phay (p. 28): a long robe, open down the front, over the shirt; wide sleeves; gold brocade with a wide
    embroidered border along the front edges, round the back of the neck, at the hem and at the cuffs."""
    co, H = L["co"], L["H"]; ds = L["dom"].astype(str)
    bro = mat_img("KA3D_av_phay_brocade", "phay_brocade.png", 0.3, 0.4, 0.3)
    bor = mat_img("KA3D_av_phay_border", "phay_border.png", 0.6, 0.3, 0.2)
    z_h = 0.14 * H                                                  # hem: on the lower shin (p. 28)
    gap = lambda z: 0.062 + 0.035 * np.clip((L["waist"] - z) / (L["waist"] - z_h), 0, 1)   # half-width of the front opening
    # upper robe: the body (with the arms) pushed out, then the sleeves widened toward the wrist
    up = offset_part(body, L, lambda i, p: (not leg[i]) and (not hand[i]) and (not head[i] or p.z < L["neck_base_z"] + 0.005) and p.z > L["waist"] - 0.12,
                     "KA3D_av_phay", bro, 0.022, 0.004, 6, cut_top=L["neck_base_z"] + 0.012, box_uv=True)
    chains = {}
    for side in ("L", "R"):
        def cen(name):
            m = np.char.startswith(ds, name + "." + side); return co[m].mean(0)
        sx = 1 if side == "L" else -1
        S = np.array([sx * abs(L["shoulder_x"]), c[1], L["neck_base_z"] - 0.06])
        chains[side] = [S, cen("upperarm02"), cen("lowerarm01"), cen("lowerarm02"), np.array(L["wrist_" + side])]
    me = up.data; sleeve_end = set()
    for v in me.vertices:
        p = np.array(v.co); best = None
        side = "L" if p[0] > c[0] else "R"; ch = chains[side]
        seg_len = [np.linalg.norm(ch[k + 1] - ch[k]) for k in range(4)]; tot = sum(seg_len); acc = 0
        for k in range(4):
            a, b = ch[k], ch[k + 1]; d = b - a; t = float(np.clip(np.dot(p - a, d) / np.dot(d, d), 0, 1)); q = a + t * d
            dist = np.linalg.norm(p - q)
            if best is None or dist < best[0]: best = (dist, (acc + t * seg_len[k]) / tot, q)
            acc += seg_len[k]
        dist, s_, q = best
        if s_ > 0.12 and dist < 0.10 and abs(p[0] - c[0]) > 0.13:
            f = ((s_ - 0.12) / 0.88) ** 1.2
            rad = (p - q); n = np.linalg.norm(rad)
            if n > 1e-6: p = p + rad / n * 0.070 * f + np.array([0, 0, -0.03]) * f * max(0.0, -rad[2] / n)   # wide and loose, sagging below
            v.co = p.tolist()
            if s_ > 0.86: sleeve_end.add(v.index)
    # open front and the border material: faces near the opening, round the neck, at the cuffs
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    dead = [f for f in bm.faces if (lambda m: m.y < c[1] and abs(m.x - c[0]) < gap(m.z))(f.calc_center_median())]
    bmesh.ops.delete(bm, geom=dead, context="FACES")
    bm.to_mesh(me); bm.free()
    me.materials.append(bor)
    for f in me.polygons:
        m = f.center
        nearfront = m.y < c[1] + 0.02 and abs(m.x - c[0]) < gap(m.z) + 0.12 and abs(m.x - c[0]) < 0.22
        neck = m.z > L["neck_base_z"] - 0.06 and abs(m.x - c[0]) < 0.15
        cuff = all(vi in sleeve_end for vi in f.vertices)
        if nearfront or neck or cuff: f.material_index = 1
    # lower robe: hangs from the waist to below the knee, flaring a little, open in front
    NA = len(angs); rings = []
    s_hip = support(trunk, L["hip"], c)
    zs = np.linspace(max(L["waist"] + 0.05, L["belt_z"] + 0.05), z_h, 36)        # starts above the belt, so the belt stays under the robe
    for k, z in enumerate(zs):
        t = k / (len(zs) - 1)
        R = np.maximum(support(trunk, z, c), s_hip if z < L["hip"] else 0); R0 = R.copy()
        for _ in range(8): R = 0.25 * np.roll(R, 1) + 0.5 * R + 0.25 * np.roll(R, -1)
        R = np.maximum(R, R0) + 0.050 + 0.035 * t
        R = R + 0.006 * np.sin(angs * 9 + 1.3) * t                   # soft folds toward the hem
        rings.append((z, [(c[0] + dirs[i][0] * R[i], c[1] + dirs[i][1] * R[i]) for i in range(NA)]))
    lo = loft("KA3D_av_phay_skirt", rings, bro, uscale=9.0, vscale=0.12)
    lo.data.materials.append(bor)
    bm = bmesh.new(); bm.from_mesh(lo.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if (lambda m: m.y < c[1] and abs(m.x - c[0]) < gap(m.z))(f.calc_center_median())], context="FACES")
    bm.to_mesh(lo.data); bm.free()
    for f in lo.data.polygons:
        m = f.center
        if (m.y < c[1] + 0.02 and abs(m.x - c[0]) < gap(m.z) + 0.12) or m.z < z_h + 0.08: f.material_index = 1
    BR.solidify(lo, 0.004, 1)
    return up, lo

def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import body as B
    body = B.build(arm_down_deg=float(A.get("arm", 35)), leg_in_deg=float(A.get("leg", -3.0)), macros=MAN,
                   arm_swing_deg=float(A.get("swing", -20)), elbow_deg=float(A.get("elbow", 5)), elbow_in_deg=float(A.get("elbow_in", 0)))
    L = BR.landmarks(body); co, H = L["co"], L["H"]
    trunk = ~L["arm"]
    # crotch: the lowest z at which the body still has skin at the centre line (x ≈ 0) — measured, not guessed
    mid = trunk & (np.abs(co[:, 0]) < 0.012) & (co[:, 2] < 0.6 * H) & (co[:, 2] > 0.3 * H)
    L["crotch"] = float(co[mid][:, 2].min())
    L["hip"] = L["crotch"] + 0.08                                  # widest at the seat, a little above the crotch
    L["skirt_c"] = co[trunk & (np.abs(co[:, 2] - L["hip"]) < 0.02)][:, :2].mean(0)
    c = L["skirt_c"]; ds = L["dom"].astype(str)
    print("GROOM H %.3f waist %.3f hip %.3f crotch %.3f neck %.3f" % (H, L["waist"], L["hip"], L["crotch"], L["neck_base_z"]))
    skin = BR.mat_basic("KA3D_skin", (0.64, 0.45, 0.33), rough=0.6, sss=0.12)
    body.data.materials.clear(); body.data.materials.append(skin)
    gold = BR.mat_basic("KA3D_gold", (1.0, 0.78, 0.36), metal=1.0, rough=0.28)
    DEF = {"kben": dict(tunic=(0.80, 0.60, 0.37), lower=(0.90, 0.38, 0.10)),
           "samloy": dict(tunic=(0.50, 0.48, 0.45), lower=None),       # p. 27: a silver-grey tunic (measured 0.51, 0.43, 0.37 in warm light)
           "phay": dict(tunic=(0.40, 0.06, 0.04), lower=None)}[OUTFIT]  # p. 28: a deep red sarabap shirt (measured 0.73, 0.28, 0.19)
    tun_c = tuple(A.get("tunic", DEF["tunic"]))          # p. 26, the groom: pale gold silk (measured 0.86, 0.62, 0.30 in warm light)
    low_c = tuple(A.get("lower", DEF["lower"] or (0.90, 0.42, 0.16)))          # p. 26, his chang kben: orange-gold satin (measured 0.86, 0.41, 0.19)
    tun_m = BR.mat_basic("KA3D_av_kot_kar_silk", tun_c, metal=0.3 if OUTFIT == "samloy" else 0.1, rough=0.4, sheen=0.3)
    low_m = BR.mat_basic("KA3D_chang_kben_silk", low_c, metal=0.12, rough=0.38, sheen=0.35)
    if OUTFIT == "samloy": low_m = mat_img("KA3D_samloy_red_silk", "samloy_red.png", 0.08, 0.42, 0.35)
    if OUTFIT == "phay": low_m = mat_img("KA3D_samloy_gold_silk", "samloy_gold.png", 0.35, 0.36, 0.35)
    if OUTFIT == "phay": tun_m.name = "KA3D_sarabap_shirt_silk"
    sock_m = BR.mat_basic("KA3D_socks", (0.07, 0.06, 0.06), rough=0.7, sheen=0.3)
    shoe_m = BR.mat_basic("KA3D_shoes", (0.03, 0.03, 0.03), rough=0.18)
    hair_m = BR.mat_basic("KA3D_hair", (0.03, 0.022, 0.018), rough=0.35)
    NA = 72; angs, dirs, support = support_fn(co, NA)
    leg = L["leg"]; hip = L["hip"]; z_cr = L["crotch"]
    knee = 0.285 * H; z_g = 0.19 * H                              # chang kben cuff: 0.19 of his height (measured, p. 26)
    z_belt = float(A.get("belt_z", 0.61)) * H; L["belt_z"] = z_belt                     # belt centre: 0.61 of his height (measured, pp. 26 and 27)                             # chang kben gathered on the upper calf (p. 26)
    out = []
    # ---- chang kben (p. 26): one body from the waist to the crotch, then a full leg each side, gathered below the knee
    rings = []
    s_hip = support(trunk, hip, c)
    for z in np.linspace(L["waist"] - 0.02, z_cr - 0.05, 16):
        R = np.maximum(support(trunk, z, c), s_hip if z < hip else 0) + 0.016
        rings.append((z, [(c[0] + dirs[i][0] * R[i], c[1] + dirs[i][1] * R[i]) for i in range(NA)]))
    if OUTFIT == "kben":
        out.append(loft("KA3D_chang_kben", rings, low_m))
        for sgn, nm in ((1, "L"), (-1, "R")):
            m = leg & (np.sign(co[:, 0] - c[0]) == sgn); rings = []
            zs = np.linspace(z_cr + 0.03, z_g, 36)
            for k, z in enumerate(zs):
                t = k / (len(zs) - 1); band = m & (np.abs(co[:, 2] - z) < 0.02)
                cen = co[band][:, :2].mean(0) if band.sum() else c + np.array([sgn * 0.1, 0])
                cen = cen + np.array([sgn * 0.012 * math.sin(math.pi * min(1, t / 0.7)), 0])
                full = 0.004 + 0.046 * math.sin(math.pi * min(1.0, 0.5 * t / 0.45)) - (0.022 * max(0.0, t - 0.75) / 0.20)
                if t > 0.94: full = 0.014                                       # a smooth gathered cuff
                base = support(m, z, cen)
                R = base + 0.008 + full + (0.004 + 0.006 * min(t, 0.85)) * np.sin(angs * 5 + 0.8 * t + sgn) ** 2 * 1.6 * min(1.0, max(0.0, (0.94 - t) / 0.20))   # long vertical folds
                rings.append((z, [(cen[0] + dirs[i][0] * R[i], cen[1] + dirs[i][1] * R[i]) for i in range(NA)]))
            out.append(loft("KA3D_chang_kben_" + nm, rings, low_m, uscale=1.6))
    else:   # samloy (p. 27/28): a straight tube from the waist to the ankle
        hem = 0.07 * H; rings = []
        s_low = support(trunk, hip - 0.05, c)
        da = np.angle(np.exp(1j * (angs - 1.5 * np.pi))); Rprev = np.zeros(NA)              # angle from the centre front (−Y)
        for z in np.linspace(L["waist"] - 0.07, hem, 40):          # its top is hidden under the tunic
            R = np.maximum(support(trunk, z, c), s_hip * 0.98 if z < hip else 0) + 0.016
            if z < hip - 0.05: R = np.maximum(R, s_low + 0.016)
            for _ in range(4): R = 0.25 * np.roll(R, 1) + 0.5 * R + 0.25 * np.roll(R, -1)
            if z < hip: R = np.maximum(R, Rprev)
            Rprev = R.copy()
            R = R + 0.018 * np.clip(1 - np.abs(da - 0.10) / 0.06, 0, 1) ** 0.7     # the front fold, a little to his left (p. 27)
            rings.append((z, [(c[0] + dirs[i][0] * R[i], c[1] + dirs[i][1] * R[i]) for i in range(NA)]))
        top_z = L["waist"] - 0.02  # (the tube itself starts at waist - 0.02; see below)
        if OUTFIT == "samloy": out.append(loft("KA3D_samloy", rings, low_m, uscale=4.0, vscale=top_z - hem, v0=hem))
        else: out.append(loft("KA3D_samloy", rings, low_m, uscale=9.0, vscale=0.12))
    # ---- socks and shoes (pp. 26-27: dark socks to the knee, black shoes)
    foot = np.char.startswith(ds, "foot") | np.char.startswith(ds, "toe")
    out.append(offset_part(body, L, lambda i, p: leg[i] and not foot[i] and p.z < knee - 0.02 and p.z > 0.03, "KA3D_socks", sock_m, 0.002, 0.001, 1))
    for sgn, nm in ((1, "L"), (-1, "R")):                       # a shoe: slices along the foot (toe at −Y), each a ring in x–z
        m = (foot | leg) & (np.sign(co[:, 0] - c[0]) == sgn) & (co[:, 2] < 0.075)
        P = co[m]; y0, y1 = P[:, 1].max() + 0.008, P[:, 1].min() - 0.010
        NS, NR = 26, 40; th = np.linspace(0, 2 * np.pi, NR, endpoint=False); V, U = [], []
        for i in range(NR + 1):
            for k in range(NS):
                t = k / (NS - 1); y = y0 + (y1 - y0) * t
                sl = P[np.abs(P[:, 1] - y) < 0.012]
                if len(sl) < 4: sl = P[np.argsort(np.abs(P[:, 1] - y))[:12]]
                cx, cz = sl[:, 0].mean(), 0.5 * (sl[:, 2].max() + 0.0)
                d2 = np.stack([np.cos(th), np.sin(th)], 1)
                R = ((sl[:, [0, 2]] - [cx, cz]) @ d2.T).max(0)
                for _ in range(3): R = 0.25 * np.roll(R, 1) + 0.5 * R + 0.25 * np.roll(R, -1)
                R = R + 0.007 * (1 - 0.5 * t ** 4)
                a_ = th[i % NR]; z = max(0.0, cz + math.sin(a_) * R[i % NR])
                V.append((cx + math.cos(a_) * R[i % NR], y, z)); U.append((i / NR, t))
        sh = BR.mesh_obj("KA3D_shoe_" + nm, V, BR.grid_faces(NS, NR + 1) if False else [(i * NS + k, (i + 1) * NS + k, (i + 1) * NS + k + 1, i * NS + k + 1) for i in range(NR) for k in range(NS - 1)], U, shoe_m)
        bm = bmesh.new(); bm.from_mesh(sh.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        e = [ed for ed in bm.edges if ed.is_boundary]
        if e: bmesh.ops.holes_fill(bm, edges=e, sides=0)
        bm.to_mesh(sh.data); bm.free(); BR.solidify(sh, 0.003, -1)
    # ---- av kot kar: the upper body and sleeves follow the body; below the waist it hangs straight to the upper thigh
    head = np.char.startswith(ds, "head") | np.char.startswith(ds, "neck")
    hand = np.char.startswith(ds, "wrist") | np.char.startswith(ds, "finger") | np.char.startswith(ds, "metacarpal")
    top = offset_part(body, L, lambda i, p: (not leg[i]) and (not hand[i]) and (not head[i] or p.z < L["neck_base_z"] + 0.01) and p.z > L["waist"] - 0.10,
                      "KA3D_av_kot_kar", tun_m, 0.012, 0.003, 3, cut_top=L["neck_base_z"] + 0.006)
    hem_t = 0.455 * H                                             # tunic hem: 0.45-0.46 of his height (measured, pp. 26-27)                                           # tunic hem: the upper thigh (pp. 26-27)
    rings = []
    zs = np.linspace(L["waist"] + 0.01, hem_t, 24)
    for k, z in enumerate(zs):
        t = k / (len(zs) - 1)
        R = np.maximum(support(trunk, z, c), s_hip if z < hip else 0)
        R0 = R.copy()
        for _ in range(6): R = 0.25 * np.roll(R, 1) + 0.5 * R + 0.25 * np.roll(R, -1)
        R = np.maximum(R, R0) + (0.024 + 0.006 * t if OUTFIT == "samloy" else 0.030 + 0.012 * t)
        rings.append((z, [(c[0] + dirs[i][0] * R[i], c[1] + dirs[i][1] * R[i]) for i in range(NA)]))
    skirt = loft("KA3D_av_kot_kar_skirt", rings, tun_m); BR.solidify(skirt, 0.003, 1)
    for o in out[:-1]: BR.solidify(o, 0.003, -1)
    # collar: a standing band round the neck base, open a little at the front (p. 26-27)
    nk = np.char.startswith(ds, "neck"); nc = co[nk][:, :2].mean(0); rings = []
    for z in np.linspace(L["neck_base_z"] + 0.042, L["neck_base_z"] - 0.006, 6):
        R = support(nk & (co[:, 2] > L["neck_base_z"] + 0.02), L["neck_base_z"] + 0.035, nc, band=0.015) + 0.012 + 0.004 * (L["neck_base_z"] + 0.042 - z) / 0.048
        rings.append((z, [(nc[0] + dirs[i][0] * R[i], nc[1] + dirs[i][1] * R[i]) for i in range(NA)]))
    col = loft("KA3D_av_kot_kar_collar", rings, tun_m)
    me = col.data; bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(abs(math.atan2(v.co.x - nc[0], -(v.co.y - nc[1]))) < 0.07 for v in f.verts)], context="FACES")
    bm.to_mesh(me); bm.free(); BR.solidify(col, 0.004, 1)
    t_tun = BR.bvh_of([top, skirt, col])
    # flap pockets: two on the chest, two below the belt (p. 27); buttons down the front
    obj = []
    zc = L["neck_base_z"] - 0.13
    for s in ((1, -1) if OUTFIT != "phay" else ()):
        obj.append(flap(t_tun, c[0] + s * 0.085, zc, 0.10, 0.035, tun_m, "_pk"))
        obj.append(flap(t_tun, c[0] + s * 0.095, z_belt - 0.045, 0.11, 0.04, tun_m, "_pk"))
    zb = [L["neck_base_z"] - 0.025 - k * (L["neck_base_z"] - 0.025 - (z_belt - 0.10)) / 6 for k in range(7)]
    for z in zb:
        if abs(z - z_belt) < 0.035: continue        # the belt covers this one
        p = BR.cast_in(t_tun, Vector((c[0], -1.0, z)), Vector((c[0], 0.3, z)), 0.001)
        if p is None: continue
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0065, segments=16, ring_count=8, location=p); b = bpy.context.object; b.scale = (1, 0.55, 1)
        b.data.materials.append(gold); obj.append(b)
    for s in ((1, -1) if OUTFIT != "phay" else ()):               # a small button on each flap
        for z in (zc - 0.022, z_belt - 0.045 - 0.026):
            x = c[0] + s * (0.085 if z > z_belt else 0.095)
            p = BR.cast_in(t_tun, Vector((x, -1.0, z)), Vector((x, 0.3, z)), 0.004)
            if p is None: continue
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.005, segments=12, ring_count=6, location=p); b = bpy.context.object; b.scale = (1, 0.55, 1)
            b.data.materials.append(gold); obj.append(b)
    BR.join(obj, "KA3D_av_kot_kar_details")
    # belt (khsae khem khat) and pendant necklace (khsae kor bantaung chi), p. 28
    # the belt is cast on the tunic body only (a copy without the sleeves), never on the arms
    bb = offset_part(body, L, lambda i, p: (not leg[i]) and (not L["arm"][i]) and (not head[i]) and p.z > L["waist"] - 0.10, "_belt_base", tun_m, 0.012, 0.003, 3)
    w0 = L["waist"]; L["waist"] = z_belt + 0.045                  # BR.belt puts its centre at waist - 0.045
    bt = BR.belt(L, BR.bvh_of([bb, skirt]), gold); L["waist"] = w0; zc_b = z_belt
    for v in bt.data.vertices: v.co.z = zc_b + (v.co.z - zc_b) * 0.68                          # cast on the tunic body only, never on the sleeves
    # pendant necklace (khsae kor bantaung chi, pp. 26-28): a chain from under the collar to a large gold flower pendant on the chest
    t_nk = BR.bvh_of([top, col]); zp = L["neck_base_z"] - 0.105
    pc = BR.cast_in(t_nk, Vector((c[0], -1.0, zp)), Vector((c[0], 0.3, zp)), 0.006) or Vector((c[0], -0.14, zp))
    pts = []
    for s_ in (1, -1):
        for k in range(14):
            t = k / 13; a = math.radians(90 - s_ * (90 - 60 * t)) if False else None
            x = c[0] + s_ * 0.075 * (1 - t) ** 0.8; z = L["neck_base_z"] + 0.005 - (L["neck_base_z"] + 0.005 - (zp + 0.032)) * t ** 1.3
            q = BR.cast_in(t_nk, Vector((x, -1.0, z)), Vector((x, 0.3, z)), 0.003)
            if q is not None: pts.append((s_, k, q))
    oj = []
    for s_ in (1, -1):
        ch = [q for ss, k, q in pts if ss == s_]
        if len(ch) > 1: oj.append(BR.beads_along(ch, 0.0022, gold, "_ch", step=0.006))
    # a lozenge plate about 6 x 8 cm, a bead rim, four petals round a dome, a small drop below (pp. 26-28)
    hw_, hh_ = 0.030, 0.040; V = [(pc.x, pc.y, pc.z + hh_), (pc.x + hw_, pc.y, pc.z), (pc.x, pc.y, pc.z - hh_), (pc.x - hw_, pc.y, pc.z)]
    pl = BR.mesh_obj("_pl", V, [(0, 1, 2, 3)], None, gold); BR.solidify(pl, 0.004, 1); oj.append(pl)
    rim = [Vector(V[k % 4]) * (1 - t) + Vector(V[(k + 1) % 4]) * t + Vector((0, -0.003, 0)) for k in range(4) for t in np.linspace(0, 1, 9)[:-1]]
    oj.append(BR.beads_along(rim + [rim[0]], 0.0032, gold, "_rim", step=0.0055))
    for k in range(4):
        a = math.pi / 2 * k
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.010, segments=12, ring_count=8, location=pc + Vector((math.cos(a) * 0.016, -0.006, math.sin(a) * 0.021)))
        pe = bpy.context.object; pe.scale = (1.0, 0.5, 0.7); pe.rotation_euler = (0, -a, 0); oj.append(pe)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.010, location=pc + Vector((0, -0.009, 0))); d = bpy.context.object; d.scale = (1, 0.6, 1); oj.append(d)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.006, location=pc + Vector((0, -0.003, -hh_ - 0.010))); d = bpy.context.object; d.scale = (0.8, 0.6, 1.3); oj.append(d)
    for q in oj:
        q.data.materials.clear(); q.data.materials.append(gold)
    BR.join(oj, "KA3D_khsae_kor_bantaung_chi")
    if OUTFIT == "phay": av_phay(body, L, c, support, dirs, angs, trunk, leg, hand, head, gold)
    # short hair: the scalp, a little proud of the head
    bm = bmesh.new(); bm.from_mesh(body.data); bm.transform(body.matrix_world); sg = body.vertex_groups.get("scalp"); dl = bm.verts.layers.deform.active
    keep = {v.index for v in bm.verts if sg is not None and v[dl].get(sg.index, 0) > 0.3}
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(v.index in keep for v in f.verts)], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS"); bm.normal_update()
    for v in bm.verts: v.co += v.normal * (0.004 + 0.010 * max(0.0, min(1.0, (v.co.z - (L["head_top"] - 0.09)) / 0.06)))
    me = bpy.data.meshes.new("KA3D_hair"); bm.to_mesh(me); bm.free()
    hr = bpy.data.objects.new("KA3D_hair", me); bpy.context.scene.collection.objects.link(hr)
    for p in me.polygons: p.use_smooth = True
    hr.data.materials.append(hair_m); BR.solidify(hr, 0.004, 1)
    BR.eyes(body, L, BR.mat_basic("KA3D_eye", (0.06, 0.04, 0.03), rough=0.1))
    if OUTFIT == "phay":                                          # under the robe it is the sarabap shirt (p. 28)
        for o in list(bpy.context.scene.collection.objects):
            if o.name.startswith("KA3D_av_kot_kar"): o.name = o.name.replace("av_kot_kar", "sarabap_shirt")
    colc = bpy.data.collections.new("KA3D_bride"); bpy.context.scene.collection.children.link(colc)   # name kept: the render tools look for it
    for o in list(bpy.context.scene.collection.objects):
        if o.name.startswith("KA3D_"): bpy.context.scene.collection.objects.unlink(o); colc.objects.link(o)
        elif o.name.startswith("_"): bpy.data.objects.remove(o)
    return L

if __name__ == "__main__":
    build()
    if A.get("save_blend"): bpy.ops.wm.save_as_mainfile(filepath=A["save_blend"], compress=True)
    print("GROOM done", OUTFIT, len([o for o in bpy.context.scene.objects if o.name.startswith("KA3D_")]), "objects")
