"""wear_sim.py — wearing test: ONE continuous sbai (Ministry design, 240 cm long) put on the bride along the
how-to-video path, then a cloth simulation settles the free end. Design and wearing are separate: the texture is the
Ministry-design sbai (sbai_tex.py); this script only decides where the cloth goes.

Path (owner's video): 1) once round the torso, level, above the waist to under the arms; 2) on round the front
diagonally, from under the RIGHT arm up to the LEFT shoulder; 3) over the left shoulder and down the back.
Worn folded lengthwise (40 cm -> ~24 cm): the decorated border runs along the top edge.
Coordinates: she faces -Y; her LEFT is +X. phi = 0 front, +90 her left, -90 her right.

SCENE_ARGS: {"blend": in.blend, "tex": dir with sbaiF_*.png, "save_blend": out.blend, "frames": 60, "fold_w": 0.24}
"""
import bpy, bmesh, math, os, sys, json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
A = json.loads(os.environ.get("SCENE_ARGS", "{}"))
bpy.ops.wm.open_mainfile(filepath=A["blend"])
import bride as BR
BR.TEX = A["tex"]
LEN = 2.40; W = float(A.get("fold_w", 0.24)); FR = int(A.get("frames", 60))

ob = bpy.data.objects
for n in ("KA3D_sbai_phuoy", "KA3D_sbai_fringe", "KA3D_sbai_wrap_diagonal", "KA3D_sbai_wrap_level", "KA3D_waist_fan"):   # fan removed (owner)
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
zb = wz - 0.015                  # bottom edge: at the waist, on top of the belt line
bco = np.array([ob["KA3D_bodice"].matrix_world @ v.co for v in ob["KA3D_bodice"].data.vertices])
zt = float(bco[(np.abs(bco[:, 0] + 0.12) < 0.012) & (bco[:, 1] < 0)][:, 2].max()) - 0.005   # its top: the blouse's top edge under the right arm (the sbai covers it, video 555)
print("PATH waist %.3f armpit %.3f level %.3f..%.3f shoulderL %s tip_x %.3f" % (wz, z_arm, zb, zt, tuple(round(x, 3) for x in shL), tip_x))

M = 13                                   # points across the width
cols = []                                # (list of M points, mode)
def col_radial(phi_t, z_t, phi_b, z_b, off):
    pts = []
    for j in range(M):
        f = j / (M - 1); pts.append(radial(phi_t + (phi_b - phi_t) * f, z_t + (z_b - z_t) * f, off))
    cols.append(pts)
def smooth(s): return s * s * (3 - 2 * s)

# ONE WIDTH ALL ALONG (owner): a real sbai is one long rectangle, folded the same all the way, so the shown
# width W is the same round the waist, from the waist up to the shoulder, on the shoulder and down the back.
def wlen(pts): return sum((pts[j + 1] - pts[j]).length for j in range(len(pts) - 1))
def fit_width(mk):
    """scale a column's reach so its width measured ON the body is exactly W (the body curves under the cloth)"""
    lo, hi = 0.3, 1.6
    for _ in range(12):
        k = (lo + hi) / 2
        if wlen(mk(k)) > W: hi = k
        else: lo = k
    return mk((lo + hi) / 2)
# 1) level wrap round the waist, once round + overlap; its bottom on the belt line, its top W higher
phi0, phi1 = -90 - 360 - 25, -90
for phi in np.arange(phi0, phi1 + 0.1, 2.5):
    off = 0.004 + 0.018 * (phi - phi0) / (phi1 - phi0)   # the second turn lies clear over the tucked start
    dip = 0.02 * math.sin(math.radians(phi)) ** 2           # a little lower under the arms, same width
    cols.append(fit_width(lambda k: [radial(phi, zb - dip + W * k * (1 - j / (M - 1)), off) for j in range(M)]))
n_lvl_end = len(cols)
# 2) from under the right arm up across the front to the left shoulder: the top border is a straight line (front view)
#    and the bottom border runs parallel to it, W below; the band turns from level to diagonal over its first quarter
x_in = shL.x - 0.045
def phi_for_x(xt, z, off=0.012):
    lo, hi = -90.0, 100.0
    if radial(hi, z, off).x <= xt: return hi
    for _ in range(14):
        m = (lo + hi) / 2
        if radial(m, z, off).x < xt: lo = m
        else: hi = m
    return (lo + hi) / 2
def blouse_top(x): return float(bco[(np.abs(bco[:, 0] - x) < 0.012) & (bco[:, 1] < 0)][:, 2].max())
zA = zb + W - 0.02; xA = radial(-90, zA, 0.032).x
zT1 = blouse_top(x_in) + 0.015                       # ends just above the blouse's edge by the neck: it covers it
dvec = np.array([x_in - xA, zT1 - zA]); dvec /= np.linalg.norm(dvec)
nperp = np.array([dvec[1], -dvec[0]])                 # perpendicular, pointing down
for s in np.linspace(0, 1, 49)[1:]:
    xt, z_t = xA + (x_in - xA) * s, zA + (zT1 - zA) * s
    nv = np.array([0.0, -1.0]) * (1 - smooth(min(1.0, s / 0.25))) + nperp * smooth(min(1.0, s / 0.25)); nv /= np.linalg.norm(nv)
    pt = phi_for_x(xt, z_t, 0.032)
    def mk(k):
        xb, z_b = xt + nv[0] * W * k, z_t + nv[1] * W * k; pb = phi_for_x(xb, z_b, 0.032)
        return [radial(pt + (pb - pt) * j / (M - 1), z_t + (z_b - z_t) * j / (M - 1), 0.032) for j in range(M)]
    cols.append(fit_width(mk))
# 3) over the left shoulder, W wide from beside the neck outward: past the shoulder tip it lies on the upper arm
yF = co[trunkm & (np.abs(co[:, 0] - shL.x) < 0.02) & (np.abs(co[:, 2] - (shL.z - 0.06)) < 0.02)][:, 1]
y0, y1 = float(yF.min()) + 0.02, float(yF.max()) - 0.02
t_sh = BR.bvh_of([body, ob["KA3D_bodice"]])
def on_top(x, y, off=0.010):
    p = Vector((x, y, shL.z + 0.05)); q = BR.cast_in(t_sh, p, p - Vector((0, 0, 0.40)), off)
    return q if q is not None else Vector((x, y, shL.z - 0.10))
n_diag_end = len(cols)
top_len = (tip_x + 0.005) - x_in                      # across the top of the shoulder, then down its outside
def on_cross(dist, y):
    if dist <= top_len: return on_top(x_in + dist, y)
    zt0 = on_top(tip_x + 0.005, y).z; z = zt0 - (dist - top_len)
    q = BR.cast_in(t_sh, Vector((0.6, y, z)), Vector((0.0, y, z)), 0.010)
    return q if q is not None else Vector((tip_x + 0.03, y, z))
for k in range(15):
    y = y0 + (y1 - y0) * k / 14
    cols.append(fit_width(lambda k: [on_cross(W * k * j / (M - 1), y) for j in range(M)]))
n_before_back = len(cols)
# 4) straight down the back from the shoulder (owner): same W, edges vertical, right under the shoulder part
xb_in = x_in - 0.045; xb_out = xb_in + W   # 4.5 cm nearer the spine: less of the end shows past her left arm (owner)
def back_row(z, k):
    row = []
    for j in range(M):
        p0 = Vector((xb_in + W * k * j / (M - 1), 0, z))
        q = BR.cast_in(t_all, p0 + Vector((0, 0.8, 0)), p0, 0.045 if z > wz - 0.06 else 0.025)
        row.append(q if q is not None else Vector((p0.x, -9, z)))      # a miss (past the hip): placed below
    yf = max(q.y for q in row)
    row = [q if q.y > -9 else Vector((q.x, yf, q.z)) for q in row]
    return [Vector((q.x, yf if z > wz else 0.6 * q.y + 0.4 * yf, q.z)) for q in row]   # flat and straight down to the waist
for z in np.arange(shL.z - 0.06, 0.25, -0.02):
    cols.append(fit_width(lambda k: back_row(z, k)))

# ------------------------------------------------------------------ resample every 2 cm of length, cut at 240 cm
C = np.array([[list(p) for p in c] for c in cols])          # (n, M, 3)
mid = C.mean(1); seg = np.linalg.norm(np.diff(mid, axis=0), axis=1); s = np.concatenate([[0], np.cumsum(seg)])
print("PATH length available %.2f m" % s[-1])
NS = int(LEN / 0.02) + 1; ss = np.linspace(0, LEN, NS)
R = np.zeros((NS, M, 3))
for j in range(M):
    for a in range(3): R[:, j, a] = np.interp(ss, s, C[:, j, a])
# smooth over the shoulder (owner: "on the shoulder, should be smooth"): relax the rows along the length there
s_d = s[n_diag_end]; s_b = s[n_before_back]
sel = np.where((ss > s_d - 0.22) & (ss < s_b + 0.15))[0]   # from below the neck, over the shoulder, onto the back
for _ in range(25):
    Rn = R.copy()
    for i in sel:
        if 0 < i < NS - 1: Rn[i] = 0.5 * R[i] + 0.25 * (R[i - 1] + R[i + 1])
    R = Rn
t_body = BR.bvh_of([body])
fix = np.where(ss > s_d - 0.22)[0]          # from below the neck to the hanging end
for _ in range(4):                          # give every row back its full width W, then keep it clear of the body
    for i in fix:                           # and the blouse on it (2.2 cm: blouse + its seam allowance)
        wi = np.linalg.norm(np.diff(R[i], axis=0), axis=1).sum()
        if wi > 1e-6: R[i] = R[i, :1] + (R[i] - R[i, :1]) * (W / wi)
    for i in fix:
        for j in range(M):
            p = Vector(R[i, j]); loc, nrm, _, dist = t_body.find_nearest(p)
            if loc is not None and (p - loc).dot(nrm) < 0.022: R[i, j] = list(loc + nrm * 0.022)
verts = R.reshape(-1, 3)
faces = [(i * M + j, (i + 1) * M + j, (i + 1) * M + j + 1, i * M + j + 1) for i in range(NS - 1) for j in range(M - 1)]
uf = W / 0.40                                               # folded: top border shown, lower part folded under
wid = np.linalg.norm(np.diff(R, axis=1), axis=2).sum(1)          # shown width of each column
# both bordered edges show; the middle is folded under. The hidden band is a whole number of lattice cells
# (P = 6.32 cm, sbai_tex.py) so the lattice runs on across the fold line.
P_CELL = (0.40 - 2 * 0.042) / 5
s_back = s[n_before_back]
kk = np.full(NS, int(round((0.40 - W) / P_CELL)))   # one fold all along
print('WIDTH shown min %.2f max %.2f' % (wid.min(), wid.max()), 'off at', [(round(float(ss[i]), 2), round(float(wid[i]), 3)) for i in np.where(np.abs(wid - W) > 0.012)[0]][:30], 'diag/shoulder/back start', round(s[n_lvl_end], 2), round(s[n_diag_end], 2), round(s[n_before_back], 2))
uvs = None
lining = BR.mat_basic("KA3D_sbai_lining_satin", tuple(A.get("lining", (0.62, 0.61, 0.58))), metal=0.45, rough=0.45, sheen=0.3)   # phuoy: dull silver, like the video; other sbai types pass their own
emb = BR.mat_tex("KA3D_sbai_phuoy_moc", "sbaiF", sheen=0.2, bump=0.6)
sb = BR.mesh_obj("KA3D_sbai_phuoy", verts, faces, uvs, None)
sb.data.materials.append(emb); sb.data.materials.append(lining)
uvl = sb.data.uv_layers.new(name="UVMap"); jm = (M - 1) // 2
cum = np.concatenate([np.zeros((NS, 1)), np.cumsum(np.linalg.norm(np.diff(R, axis=1), axis=2), 1)], 1) / wid[:, None]
for poly in sb.data.polygons:
    top = min(vi % M for vi in poly.vertices) < jm          # face on the top-edge side of the fold line
    for li, vi in zip(poly.loop_indices, poly.vertices):
        i, j = divmod(vi, M); T = 0.40 - kk[i] * P_CELL; xt = cum[i, j] * T
        u = xt if (j < jm or (j == jm and top)) else xt + kk[i] * P_CELL
        uvl.data[li].uv = (u / 0.40, i / (NS - 1))   # solidify +1: the offset (lining) shell lands on the body side
# normals outward (away from the body axis)
me = sb.data; out = 0
for p in me.polygons:                     # vote on the level wrap only (first 70 cm): its outside is away from the axis
    if p.vertices[0] // M > 35: continue
    c = p.center; out += p.normal.dot((c - centre(c.z)).normalized())
if out < 0:
    for p in me.polygons: p.flip()
    me.update()
# PHYSICS of putting it on (owner: "use physics when we fold"): the cloth starts a little loose and the simulation
# pulls it tight. Held only where a dresser holds or pins it (video 430-520 s: pins): the tucked starting end,
# and a pin on top of the left shoulder. The wrap round the torso shrinks ~10 % (pulled tight by hand), so it
# hugs the body and gathers where it must; the end over the shoulder falls under its own weight.
P = A.get("cloth", {})
s_lvl_end = s[n_lvl_end]
s_mid_sh = 0.5 * (s[n_diag_end] + s[n_before_back])
vg = sb.vertex_groups.new(name="pin"); vs = sb.vertex_groups.new(name="tight")
for i in range(NS):
    rows = [i * M + j for j in range(M)]
    if ss[i] <= s_lvl_end: vg.add(rows, 1.0, "REPLACE")   # the round part round the waist: wrapped smooth and tight, held (owner)
    elif abs(ss[i] - s_lvl_end) <= 0.12: vg.add(rows, 1.0, "REPLACE")   # under the right arm, where it turns upward: laid smooth and pinned
    elif s[n_diag_end] - 0.15 <= ss[i] <= s[n_before_back] + 0.25:   # (+ the first 25 cm down the back, laid flat)   # last stretch of the front + over the shoulder: laid smooth and pinned
        vg.add(rows, 1.0, "REPLACE")
    elif abs(ss[i] - s_mid_sh) <= 0.02:          # the shoulder pin: one small pin by the neck, the rest drapes
        vg.add(rows[:M // 2], 1.0, "REPLACE"); vg.add(rows[M // 2:], P.get("hold", 0.6), "REPLACE")
    elif s[n_diag_end] <= ss[i] <= s[n_before_back] + 0.12: vg.add(rows, P.get("hold", 0.6), "REPLACE")   # held over the shoulder and for the first 12 cm down the back: it leaves the shoulder straight
    elif ss[i] < s[n_diag_end]: vg.add(rows, P.get("hold", 0.6), "REPLACE")   # held by tension, friction and the dresser's pins: soft goal
    else: vg.add(rows, P.get("hold_back", 0.7), "REPLACE")   # the drop down the back: soft goal, it hangs straight and settles
    pass   # no shrinking: the waist wrap is laid tight and smooth
print("PIN start end + shoulder at %.2f m; tight wrap up to %.2f m" % (s_mid_sh, s[n_diag_end]))

# ------------------------------------------------------------------ cloth: heavy, stiff, bead-embroidered fabric
# collision proxy for the clothes: ONE layer each (no solidify: a thin double wall pushes the cloth both ways),
# every face turned to face away from the body axis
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
cl = sb.modifiers.new("cloth", "CLOTH"); st = cl.settings; cs = cl.collision_settings
st.quality = P.get("quality", 15); st.mass = P.get("mass", 0.3); st.tension_stiffness = P.get("tension", 40); st.compression_stiffness = P.get("tension", 40)   # beaded cloth barely stretches or bunches
st.shear_stiffness = 5; st.bending_stiffness = P.get("bending", 15); st.air_damping = P.get("air", 5)
st.vertex_group_mass = "pin"
st.vertex_group_shrink = "tight"; st.shrink_min = 0.0; st.shrink_max = P.get("tight", 0.03); st.pin_stiffness = P.get("pin_k", 2.0)
cs.use_collision = True; cs.distance_min = 0.008; cs.collision_quality = 5
cs.use_self_collision = True; cs.self_distance_min = 0.008; cs.self_friction = 10   # the layers lie on each other (cloth is 6 mm thick)
sc = bpy.context.scene; sc.frame_start = 1; sc.frame_end = FR; cl.point_cache.frame_start = 1; cl.point_cache.frame_end = FR
for f in range(1, FR + 1): sc.frame_set(f)
dg = bpy.context.evaluated_depsgraph_get()
new = bpy.data.meshes.new_from_object(sb.evaluated_get(dg)); new.name = "KA3D_sbai_phuoy"
old = sb.data; sb.modifiers.remove(cl); sb.data = new; bpy.data.meshes.remove(old)
body.modifiers.remove(body.modifiers["collide"]); bpy.data.objects.remove(proxy)
z = np.array([v.co.z for v in new.vertices]); print("SIM done: free end lowest z %.3f" % z.min())
BR.solidify(sb, float(A.get("thick", 0.006)), 1); md = sb.modifiers["thick"]; md.material_offset = 1; md.material_offset_rim = 0   # thick, heavily beaded cloth (MoCFA p. 33)
sb.modifiers.new("smooth", "SUBSURF").levels = 1

# ------------------------------------------------------------------ fringe on the hanging end (gold, 4 cm)
fringe = bpy.data.materials.get("KA3D_fringe") or BR.mat_basic("KA3D_fringe", (0.95, 0.74, 0.32), metal=0.6, rough=0.45)
end = [sb.matrix_world @ new.vertices[(NS - 1) * M + j].co for j in range(M)]
prev = [sb.matrix_world @ new.vertices[(NS - 2) * M + j].co for j in range(M)]
fv, ff = [], []
for k in (range(48) if A.get("fringe", True) else ()):   # only the phuoy has the gold fringe
    t = k / 47 * (M - 1); j = min(int(t), M - 2); f = t - j
    p = end[j].lerp(end[j + 1], f); q = prev[j].lerp(prev[j + 1], f); d = (p - q).normalized()
    side = (end[j + 1] - end[j]).normalized() * 0.0012
    b = len(fv); fv += [p - side, p + side, p + d * 0.04 + side, p + d * 0.04 - side]; ff.append((b, b + 1, b + 2, b + 3))
if fv: BR.mesh_obj("KA3D_sbai_fringe", fv, ff, None, fringe, smooth=False)

# brooch onto the new chest layer
br = ob.get("KA3D_sbai_brooch")
if br and not A.get("brooch", True): bpy.data.objects.remove(br); br = None
if br:
    tb = BR.bvh_of([sb])
    bc = sum((br.matrix_world @ v.co for v in br.data.vertices), Vector()) / len(br.data.vertices)
    hit = BR.cast_in(tb, Vector((bc.x, -1.0, bc.z)), Vector((bc.x, 0.2, bc.z)), -0.002)
    if hit is not None: br.location.y += hit.y - (bc.y + 0.003)
bpy.data.objects.remove(trunk)
col = bpy.data.collections.get("KA3D_bride")
for o in list(sc.collection.objects):
    if o.name.startswith("KA3D_") and col: sc.collection.objects.unlink(o); col.objects.link(o)
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=A["save_blend"], compress=True)
print("SAVED", A["save_blend"])
