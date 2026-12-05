"""wear_thom2.py — sbai thom, «sbai chrok ka», the insert style: one piece put on over the head (see _thom2 notes inside).
SCENE_ARGS: {"blend": in.blend, "tex_out": dir for its texture, "save_blend": out.blend, "frames": 80, "thick": m, "lining": [r,g,b], "cloth": {...}}"""
import bpy, bmesh, math, os, sys, json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
A = json.loads(os.environ.get("SCENE_ARGS", "{}"))
bpy.ops.wm.open_mainfile(filepath=A["blend"])
import bride as BR
BR.TEX = A.get("tex_out", ".")
LEN = 2.80; W = 0.50; FR = int(A.get("frames", 80))

ob = bpy.data.objects
for n in ("KA3D_sbai_phuoy", "KA3D_sbai_fringe", "KA3D_sbai_wrap_diagonal", "KA3D_sbai_wrap_level", "KA3D_waist_fan"):   # fan removed (project review)
    if n in ob: bpy.data.objects.remove(ob[n])
body = ob["KA3D_body"]
L = BR.landmarks(body)
co, arm, leg = L["co"], L["arm"], L["leg"]
trunkm = ~arm & ~leg

# trunk-only copy (arms removed) for the wrapped part, like bride.py
bmt = bmesh.new(); bmt.from_mesh(body.data)
armv = {v.index for v in bmt.verts if (arm[v.index] and "shoulder01" not in L["dom"][v.index]) or v.co.z > L["neck_base_z"] + 0.03}
bmesh.ops.delete(bmt, geom=[f for f in bmt.faces if any(v.index in armv for v in f.verts)], context="FACES")
tme = bpy.data.meshes.new("_trunk"); bmt.to_mesh(tme); bmt.free()
trunk = bpy.data.objects.new("_trunk", tme); bpy.context.scene.collection.objects.link(trunk)
clothes = [ob[n] for n in ("KA3D_bodice", "KA3D_samloy", "KA3D_samloy_pleats", "KA3D_samloy_waistband", "KA3D_belt") if n in ob]
t_wrap = BR.bvh_of([trunk, ob["KA3D_bodice"]])
t_all = BR.bvh_of([body] + clothes)

def centre(z):
    s = trunkm & (np.abs(co[:, 2] - z) < 0.01)
    if not s.any(): s = trunkm & (np.abs(co[:, 2] - z) < 0.03)
    p = co[s]; return Vector(((p[:, 0].min() + p[:, 0].max()) / 2, (p[:, 1].min() + p[:, 1].max()) / 2, z))

def radial(phi, z, off, tree=t_wrap):
    c = centre(z); d = Vector((math.sin(math.radians(phi)), -math.cos(math.radians(phi)), 0))
    p = BR.cast_in(tree, c + d * 0.8, c, off)
    return p if p is not None else c + d * 0.15

def from_dir(p, d, off, tree=t_all):
    """cast toward p along d (unit) from 0.8 m away; return the hit backed off by off."""
    d = Vector(d).normalized()
    q = BR.cast_in(tree, p - d * 0.3, p + d * 0.08, off)   # short: past the shoulder tip it must not fall to the hip
    return q if q is not None else p

# ------------------------------------------------------------------ landmarks for the path
wz = L["waist"]; shL = Vector(L["shoulder_L"]); tip_x = L["shoulder_x"]
# armpit: the arm hugs the trunk in this A-pose; the gap opens at ~shoulder - 0.20, so use the fold under the arm
z_arm = shL.z - 0.15
# ============================ SBAI THOM = «sbai chrok ka», the "insert" style (how it is worn: project review): ONE piece put on over the head.
# BOOKLET ONLY (MoCFA 2026 p. 32, the official reference; videos and photos are derivative and not used for the design):
# gold cloth with a dark maroon diamond net, gold edges, a gold collar; it covers BOTH shoulders and comes to a V at the
# waist in front; a plain yellow-gold panel hangs at her LEFT side to mid-shin. No red end panel, no fringe (none shown).
# The back is not shown in the booklet: we let it hang to the same mid-shin level as the side panel (open question).
from PIL import Image
shL = Vector(L["shoulder_L"]); tip_x = L["shoulder_x"]; wz = L["waist"]; nbz = L["neck_base_z"]
HW = float(A.get("hw", 0.235))                                      # half width across the shoulders (the booklet photo: the cape reaches both shoulder tips)
M = 47; XS = np.linspace(-HW, HW, M); HWB = min(HW, 0.205)
t_sh = BR.bvh_of([body, ob["KA3D_bodice"]])
def hit(tree, a, b, off):
    return BR.cast_in(tree, Vector(a), Vector(b), off)
z_apex = wz - 0.03; z_ft = shL.z - 0.03; z_bot = float(A.get("z_bot", 0.31))
rows, kind = [], []                           # kind: 0 front, 1 over the shoulders, 2 back
prev = None
for z in np.arange(z_apex, z_ft + 1e-6, 0.02):             # 1) front, from the V's point up to the shoulders
    r = []
    for k, x in enumerate(XS):
        q = hit(t_all, (x, -0.8, z), (x, 0.3, z), float(A.get("front_off", 0.02)))   # the stiff beaded front stands a little off the body
        r.append(q if q is not None else (prev[k] if prev else Vector((x, -0.10, z))))
    rows.append(r); kind.append(0); prev = r
yF = float(np.mean([p.y for p in rows[-1]]))
yB = None
for x in XS:
    q = hit(t_all, (x, 0.8, shL.z - 0.03), (x, -0.3, shL.z - 0.03), 0.012)
    if q is not None: yB = q.y if yB is None else max(yB, q.y)
for t in np.linspace(0, 1, 12)[1:-1]:                       # 2) over both shoulders (the neck opening is cut out below)
    y = yF + (yB - yF) * t; r = []
    for x in XS:
        q = hit(t_sh, (x, y, shL.z + 0.30), (x, y, shL.z - 0.30), -0.012)
        zz = q.z if q is not None else shL.z - 0.01           # past the shoulder tip: the stiff corner stays level (booklet photo)
        r.append(Vector((x, y, min(max(zz, shL.z - 0.06), shL.z + 0.005))))   # a flat, straight top edge: no points up the neck
    rows.append(r); kind.append(1)
yflat = None
for z in np.arange(shL.z - 0.03, z_bot - 1e-6, -0.02):     # 3) back: hangs straight from the shoulder blades to the ankles
    ys = [hit(t_all, (x, 0.8, z), (x, -0.3, z), 0.02) for x in XS]
    ym = max([q.y for q in ys if q is not None] or [0.12])
    if z < shL.z - 0.15: yflat = ym if yflat is None else max(yflat, ym)
    r = [Vector((x, (ys[k].y if (ys[k] is not None and yflat is None) else (yflat if yflat is not None else ym)) , z)) for k, x in enumerate(XS)]
    rows.append(r); kind.append(2)
C = np.array([[list(p) for p in r] for r in rows]); kind = np.array(kind)
mid = C.mean(1); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(mid, axis=0), axis=1))]); S = float(s[-1])
s_ft = float(s[kind == 0][-1]); s_bt = float(s[kind == 2][0]); s_nk = 0.5 * (s_ft + s_bt)
print("THOM cape: front %.2f m, shoulders %.2f m, back %.2f m" % (s_ft, s_bt - s_ft, S - s_bt))
# pattern (x across, s along): what is cloth
def is_cloth(x, sv):
    if sv <= s_ft:                                          # V: full width at the shoulders, a point at the waist
        return abs(x) <= HW * (sv / s_ft) + 1e-6 and not (((x / 0.075) ** 2 + ((sv - s_nk) / 0.12) ** 2) < 1)
    if sv > s_bt + 0.04 and abs(x) > HWB + 1e-6: return False   # the back (not shown in the booklet) stays clear of the arms
    return not (((x / 0.075) ** 2 + ((sv - s_nk) / 0.12) ** 2) < 1)
def edge_dist(x, sv):                                       # cm to the nearest cut edge (for the gold border)
    ds = [HW - abs(x), S - sv]
    if sv <= s_ft:
        ang = math.atan2(HW, s_ft); ds.append((HW * sv / s_ft - abs(x)) * math.cos(ang))
    e = math.sqrt((x / 0.075) ** 2 + ((sv - s_nk) / 0.12) ** 2); ds.append((e - 1) * 0.075)
    return min(ds) * 100
# ---- texture for this pattern (drawn here: it follows the cut). Booklet p. 32: gold ground, dark maroon net lines.
TX = A.get("tex_out"); os.makedirs(TX, exist_ok=True); PX = 12.8
NX, NY = int(2 * HW * 100 * PX), int(S * 100 * PX)
yy, xx = np.mgrid[0:NY, 0:NX].astype(np.float32); Xc = xx / PX - HW * 100; Sc = yy / PX
def lat(Xc, Sc, P=4.2):
    a = (Xc + Sc) / P; b = (Xc - Sc) / P; fa, fb = a - np.floor(a), b - np.floor(b)
    dl = np.minimum(np.minimum(fa, 1 - fa), np.minimum(fb, 1 - fb)) * P / math.sqrt(2)
    cu = (fa - 0.5) * P / math.sqrt(2); cv = (fb - 0.5) * P / math.sqrt(2); return dl, (cu + cv) / math.sqrt(2), (cu - cv) / math.sqrt(2)
GOLDc = np.array([1.0, 0.80, 0.38]); MAR = np.array([0.36, 0.06, 0.05]); RED = np.array([0.55, 0.08, 0.06])
dl, lx, ly = lat(Xc, Sc); r = np.hypot(lx, ly); ang = np.arctan2(ly, lx); q = np.mod(ang + np.pi / 4, np.pi / 2) - np.pi / 4
net = dl < 0.40                                                     # booklet photo: ONE thick dark maroon line per strand, small gold cells
col = np.where(net[..., None], MAR, GOLDc * 0.92).astype(np.float32)
met = np.where(net, 0.15, 0.85).astype(np.float32)
# edges: vectorised distance
X_m, S_m = Xc / 100, Sc / 100
d_side = np.where(S_m > s_bt + 0.04, HWB - np.abs(X_m), HW - np.abs(X_m)); d_bot = S - S_m
angV = math.atan2(HW, s_ft); d_v = np.where(S_m <= s_ft, (HW * S_m / s_ft - np.abs(X_m)) * math.cos(angV), 9.0)
e = np.sqrt((X_m / 0.075) ** 2 + ((S_m - s_nk) / 0.12) ** 2); d_nk = (e - 1) * 0.075
dmin = np.minimum(np.minimum(d_side, d_bot), d_v) * 100; dneck = d_nk * 100
border = (dmin < 1.8); collar = (dneck < 2.5)                      # a gold edge all round and a narrow gold collar
col[border] = np.array([0.80, 0.60, 0.20]); met[border] = 0.85
col[collar] = GOLDc * 1.05; met[collar] = 0.95
band = (np.abs(dmin - 1.8) < 0.25) | (np.abs(dneck - 2.5) < 0.25); col[band] = GOLDc
rm = np.hypot(X_m, S_m - s_ft * 0.72) * 100                         # the round gold ornament at the middle of the chest (booklet photo)
med = rm < 3.6; col[med] = GOLDc * 1.05; met[med] = 0.95
col[np.abs(rm - 3.6) < 0.3] = np.array([0.80, 0.60, 0.20]); col[(np.abs(rm - 1.8) < 0.25)] = np.array([0.85, 0.64, 0.22])
hgt = (met > 0.5).astype(np.float32) * 0.8
def save(n, arr): Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB").save(os.path.join(TX, n))
save("thomC_col.png", col[::-1]); save("thomC_orm.png", np.dstack([np.ones_like(met), np.where(met > 0.5, 0.3, 0.45), met])[::-1])
hh = (hgt + np.roll(hgt, 1, 0) + np.roll(hgt, -1, 0) + np.roll(hgt, 1, 1) + np.roll(hgt, -1, 1)) / 5
dx = (np.roll(hh, -1, 1) - np.roll(hh, 1, 1)); dy = (np.roll(hh, -1, 0) - np.roll(hh, 1, 0))
nn = np.dstack([-dx, dy, np.ones_like(hh)]); nn /= np.linalg.norm(nn, axis=2, keepdims=True); save("thomC_nrm.png", (nn * 0.5 + 0.5)[::-1])
# ---- mesh: resample every 2 cm along s, keep the cloth faces only
NS = int(S / 0.02) + 1; ss = np.linspace(0, S, NS); R = np.zeros((NS, M, 3))
for j in range(M):
    for a in range(3): R[:, j, a] = np.interp(ss, s, C[:, j, a])
verts = R.reshape(-1, 3); faces = []
for i in range(NS - 1):
    for j in range(M - 1):
        if is_cloth(0.5 * (XS[j] + XS[j + 1]), 0.5 * (ss[i] + ss[i + 1])): faces.append((i * M + j, (i + 1) * M + j, (i + 1) * M + j + 1, i * M + j + 1))
uvs = [((XS[j] + HW) / (2 * HW), ss[i] / S) for i in range(NS) for j in range(M)]   # image is stored flipped: v = s / S
BR.TEX = TX
lining = BR.mat_basic("KA3D_sbai_thom_lining", tuple(A.get("lining", (0.80, 0.72, 0.32))), metal=0.4, rough=0.45, sheen=0.3)
emb = BR.mat_tex("KA3D_sbai_thom", "thomC", sheen=0.2, bump=0.6)
sb = BR.mesh_obj("KA3D_sbai_thom", verts, faces, uvs, None); sb.data.materials.append(emb); sb.data.materials.append(lining)
bm = bmesh.new(); bm.from_mesh(sb.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS"); bm.to_mesh(sb.data); bm.free()
vote = sum(p.normal.dot(Vector((0, -1, 0)) if p.center.y < 0 else Vector((0, 1, 0))) for p in sb.data.polygons if p.center.z < shL.z - 0.10)
if vote < 0:
    for p in sb.data.polygons: p.flip()
    sb.data.update()
# pins: the neck edge and shoulders held (it sits on the shoulders); the V's point tucked under the belt; the rest settles
vg = sb.vertex_groups.new(name="pin"); Pc = A.get("cloth", {})
uvl = sb.data.uv_layers.active.data; vs_of = {}
for p in sb.data.polygons:
    for li, vi in zip(p.loop_indices, p.vertices): vs_of[vi] = uvl[li].uv[1]
for vi, v in vs_of.items():
    sv = v * S
    if abs(sv - s_nk) <= (s_bt - s_ft) / 2 + 0.05: vg.add([vi], 1.0, "REPLACE")
    elif sv <= 0.08: vg.add([vi], 1.0, "REPLACE")
    elif sv <= s_ft and (sv > s_ft - 0.06 or abs(sb.data.vertices[vi].co.x) > 0.17): vg.add([vi], 1.0, "REPLACE")   # stiff top edge and corners, straight out past the arms (booklet)
    elif sv <= s_ft: vg.add([vi], Pc.get("hold_front", 0.8), "REPLACE")
    else: vg.add([vi], Pc.get("hold", 0.5), "REPLACE")
# ---- the side panel: plain yellow-gold, from the left shoulder outside her left arm to mid-shin (booklet p. 32)
TW = 0.16; TM = 9; tail_rows = []
for z in np.arange(shL.z - 0.02, z_bot - 1e-6, -0.03):
    r = []
    for k in range(TM):
        yv = -0.03 + TW * k / (TM - 1) - TW / 2
        q = hit(t_all, (0.8, yv, z), (0.0, yv, z), 0.015)
        r.append(Vector((q.x if q is not None else tip_x + 0.06, yv, z)))
    tail_rows.append(r)
xo = max(p.x for r in tail_rows for p in r if p.z < shL.z - 0.12) if tail_rows else tip_x + 0.08
for r in tail_rows:
    for p in r:
        if p.z < shL.z - 0.12: p.x = xo
TN = len(tail_rows)
tv = [p for r in tail_rows for p in r]; tf = [(i * TM + j, (i + 1) * TM + j, (i + 1) * TM + j + 1, i * TM + j + 1) for i in range(TN - 1) for j in range(TM - 1)]
tuv = [(0.35 + 0.30 * j / (TM - 1), 0.08 + 0.55 * i / (TN - 1)) for i in range(TN) for j in range(TM)]
tl = BR.mesh_obj("KA3D_sbai_thom_tail", tv, tf, tuv, lining); tl.data.materials.append(lining)
tg = tl.vertex_groups.new(name="pin")
for i in range(TN):
    tg.add([i * TM + j for j in range(TM)], 1.0 if i < 3 else Pc.get("hold", 0.5), "REPLACE")
bmp = bmesh.new()
for c in clothes:
    t = bmesh.new(); t.from_mesh(c.data); t.transform(c.matrix_world)
    m1 = bpy.data.meshes.new("_t"); t.to_mesh(m1); t.free(); bmp.from_mesh(m1); bpy.data.meshes.remove(m1)
bmp.faces.ensure_lookup_table()
for f in bmp.faces:
    cc = f.calc_center_median(); ax = centre(min(max(cc.z, 0.75), L["neck_base_z"] - 0.02)) if cc.z > 0.75 else Vector((0, 0, cc.z))
    if cc.z <= 0.75: ax = Vector((float(co[trunkm | leg][:, 0].mean()), float(co[trunkm | leg][:, 1].mean()), cc.z))
    f.normal_update()
    if f.normal.dot(cc - Vector((ax.x, ax.y, cc.z))) < 0: f.normal_flip()
pme = bpy.data.meshes.new("_collide_clothes"); bmp.to_mesh(pme); bmp.free()
proxy = bpy.data.objects.new("_collide_clothes", pme); sc0 = bpy.context.scene; sc0.collection.objects.link(proxy)
colliders = [body, proxy]
for c in colliders:
    cm = c.modifiers.new("collide", "COLLISION"); c.collision.thickness_outer = 0.006; c.collision.cloth_friction = 8
P = A.get("cloth", {})
def cloth_on(o):
    cl = o.modifiers.new("cloth", "CLOTH"); st = cl.settings; cs = cl.collision_settings
    st.quality = P.get("quality", 15); st.mass = P.get("mass", 0.3); st.tension_stiffness = 40; st.compression_stiffness = 40
    st.shear_stiffness = 5; st.bending_stiffness = P.get("bending", 15) * (3 if o.name == "KA3D_sbai_thom" else 1); st.air_damping = 5   # the beaded cape is stiff
    st.vertex_group_mass = "pin"; st.pin_stiffness = P.get("pin_k", 4)
    cs.use_collision = True; cs.distance_min = 0.008; cs.collision_quality = 5
    cs.use_self_collision = True; cs.self_distance_min = 0.008; cs.self_friction = 10
    cl.point_cache.frame_start = 1; cl.point_cache.frame_end = FR
    return cl
cls = [(sb, cloth_on(sb)), (tl, cloth_on(tl))]
sc = bpy.context.scene; sc.frame_start = 1; sc.frame_end = FR
for f in range(1, FR + 1): sc.frame_set(f)
dg = bpy.context.evaluated_depsgraph_get()
for o, cl in cls:
    new = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); new.name = o.name
    old = o.data; o.modifiers.remove(cl); o.data = new; bpy.data.meshes.remove(old)
    if o == sb and A.get("widen", 1.0) != 1.0:              # the stiff front and shoulders, as big as in the booklet photo:
        k = float(A["widen"]) - 1.0; uvd = o.data.uv_layers.active.data; sv_of = {}   # (held in shape, so widened after the sim)
        for p in o.data.polygons:
            for li, vi in zip(p.loop_indices, p.vertices): sv_of[vi] = uvd[li].uv[1] * S
        for vi, sv in sv_of.items():
            if sv <= s_bt:
                v = o.data.vertices[vi].co; f = min(max((abs(v.x) - 0.07) / 0.14, 0.0), 1.0)
                v.x *= 1.0 + k * f * f; v.z += 0.012 * f * f * (1 if sv > s_ft - 0.03 else 0)   # corners straight out, a touch up
    BR.solidify(o, float(A.get("thick", 0.004)), 1); md = o.modifiers["thick"]; md.material_offset = 1; md.material_offset_rim = 0
    o.modifiers.new("smooth", "SUBSURF").levels = 1
for c in colliders: c.modifiers.remove(c.modifiers["collide"])
bpy.data.objects.remove(proxy)
z = np.array([v.co.z for v in sb.data.vertices]); print("SIM done: lowest z %.3f" % z.min())
# gold fringe: along the bottom of the back panel and the tail's end
fringe = bpy.data.materials.get("KA3D_fringe") or BR.mat_basic("KA3D_fringe", (0.95, 0.74, 0.32), metal=0.6, rough=0.45)
fv, ff = [], []
def fringe_along(pts, n):
    for k in range(n):
        t = k / (n - 1) * (len(pts) - 1); j = min(int(t), len(pts) - 2); f = t - j
        p = pts[j].lerp(pts[j + 1], f); side = (pts[j + 1] - pts[j]).normalized() * 0.0012
        b = len(fv); fv.extend([p - side, p + side, p + Vector((0, 0, -0.05)) + side, p + Vector((0, 0, -0.05)) - side]); ff.append((b, b + 1, b + 2, b + 3))
vb = [sb.matrix_world @ v.co for v in sb.data.vertices]
zb = min(v.z for v in vb if v.y > 0); bot = sorted([v for v in vb if v.y > 0 and v.z < zb + 0.015], key=lambda v: v.x)
if A.get("fringe", False):                                  # off: the booklet shows no fringe on the thom
    if len(bot) > 1: fringe_along(bot, 96)
    vt = [tl.matrix_world @ v.co for v in tl.data.vertices]; tb = sorted(vt[-TM:], key=lambda v: v.y); fringe_along(tb, 30)
    BR.mesh_obj("KA3D_sbai_thom_fringe", fv, ff, None, fringe, smooth=False)
for n in ("KA3D_sbai_brooch",):
    if n in ob: bpy.data.objects.remove(ob[n])
bpy.data.objects.remove(trunk)
col = bpy.data.collections.get("KA3D_bride")
for o in list(bpy.context.scene.collection.objects):
    if o.name.startswith("KA3D_") and col: bpy.context.scene.collection.objects.unlink(o); col.objects.link(o)
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=A["save_blend"], compress=True)
print("SAVED", A["save_blend"])
