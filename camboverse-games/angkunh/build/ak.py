"""ak.py — អង្គញ់ (angkunh) pilot: the seed, the field and key poses, built by code in Blender.

Rules source: «ល្បែងប្រជាប្រិយខ្មែរ / Jeux populaires au Cambodge», Commission des Mœurs et Coutumes du Cambodge,
Institut Bouddhique 1964, chapter 10 (book pp.34–43). The book's text is used to understand the game only.

Run:  python ak.py -- <out_dir> <what>      what = glb | renders | all
World: +x points from the planted seeds toward the throwing line (ទី). The planted seeds are at x≈0, the line at
x = LINE; the thrower stands behind the line and faces -x. z up, metres.
Env: PCT (render size %, default 100), SPP (Cycles samples, default 48).
The mannequin is the same plain figure as the Kun Khmer clips (own IK, no armature).
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/ak"
WHAT = argv[1] if len(argv) > 1 else "all"
os.makedirs(OUT, exist_ok=True)

LINE = 3.5          # p.34: the line «ទី» is 3–4 m in front of the planted seeds
SEED = (0.050, 0.046, 0.016)   # seed width, height, thickness (Entada seed: a big flat round seed; not in the scan)

def V(*a): return Vector(a)
def rot_z(d, v):
    c, s = math.cos(math.radians(d)), math.sin(math.radians(d)); return V(c * v.x - s * v.y, s * v.x + c * v.y, v.z)
def fwd(d): return rot_z(d, V(1, 0, 0))
def left(d): return rot_z(d, V(0, 1, 0))

# ---------------------------------------------------------------- scene helpers
S = bpy.context.scene
def clear():
    for o in list(S.objects): bpy.data.objects.remove(o, do_unlink=True)
def mat(name, rgb, rough=0.55, spec=0.5, alpha=1.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    if alpha < 1: b.inputs["Alpha"].default_value = alpha; m.surface_render_method = "BLENDED"
    m.diffuse_color = (*rgb, alpha); return m
M_SEED = mat("seed", (0.10, 0.04, 0.02), 0.25)
M_SEED2 = mat("seed_planted", (0.13, 0.055, 0.025), 0.25)
M_EARTH = mat("earth", (0.55, 0.43, 0.31), 0.95)
M_HOLE = mat("hole", (0.30, 0.22, 0.15), 1.0)
M_LINE = mat("line", (0.36, 0.27, 0.19), 1.0)
M_BODY = mat("body", (0.52, 0.40, 0.29)); M_JOINT = mat("joint", (0.32, 0.24, 0.17))
M_SH = mat("shorts", (0.16, 0.16, 0.18), 0.7); M_EYE = mat("eye", (0.05, 0.05, 0.06), 0.3)
M_B2 = mat("body2", (0.46, 0.36, 0.27)); M_SH2 = mat("shorts2", (0.22, 0.26, 0.40), 0.7)

def seed_mesh(name):
    """a flat round seed: a squashed sphere with a slightly sharper rim (lens shape), a little irregular"""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co
        r = math.sqrt(x * x + y * y)
        z2 = math.copysign(abs(z) ** 1.25, z)            # flatter faces, rounder rim
        a = math.atan2(y, x)
        w = 1.0 + 0.025 * math.cos(2 * a + 0.4) + 0.015 * math.sin(3 * a)   # not a perfect circle
        v.co = V(x * SEED[0] / 2 * w, y * SEED[1] / 2 * w, z2 * SEED[2] / 2)
    # the seed's small scar (hilum) on the rim
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o); return o

def seed(name, loc, rot=(0, 0, 0), m=M_SEED):
    o = seed_mesh(name); o.data.materials.append(m); o.location = loc; o.rotation_euler = rot; return o

# ---------------------------------------------------------------- field
def layout(n):
    """p.34: the planted seeds start from one middle seed «មេក្លោង ឬ កន្លោង», one or two on each side, shaped like a
    flying water crow (ក្អែកទឹកហើរ): the leader in front, the two wings in slanting rows behind. Front = toward the
    thrower (+x). Spacing is ours (the book gives none)."""
    sp = 0.17
    pts = [("mekloang", V(0, 0, 0))]
    for k in range(1, (n - 1) // 2 + 1):
        pts += [("wingL%d" % k, V(-sp * k * 0.8, sp * k, 0)), ("wingR%d" % k, V(-sp * k * 0.8, -sp * k, 0))]
    return pts

def field(n=5, with_throw=True):
    bpy.ops.mesh.primitive_plane_add(size=1); g = bpy.context.object; g.name = "ground"
    g.scale = (LINE + 1.6, 2.2, 1); g.location = (LINE / 2 - 0.1, 0, 0); g.data.materials.append(M_EARTH)
    P = []
    for nm, p in layout(n):
        # the small pit «រន្ធ / រន្ធកោយ» the seed is set in, so it stands on its edge, facing the thrower
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.032, depth=0.004, location=p + V(0, 0, 0.001))
        h = bpy.context.object; h.name = "hole_" + nm; h.scale = (0.75, 1.0, 1.0); h.data.materials.append(M_HOLE)
        s = seed("kaoy_dam_" + nm, p + V(0, 0, SEED[1] / 2 - 0.008), (0, math.radians(90), 0), M_SEED2)
        s.rotation_euler = (math.radians(90), 0, math.radians(90))   # standing on its rim, flat face toward +x
        P.append(s)
    # the throwing line «ទី», drawn in the earth
    bpy.ops.mesh.primitive_cube_add(size=1, location=(LINE, 0, 0.001)); ln = bpy.context.object; ln.name = "line_ti"
    ln.scale = (0.025, 2.4, 0.002); ln.data.materials.append(M_LINE)
    if with_throw:   # the throwers' seeds «កោយបោះ», waiting beside the line
        for i in range(n):
            seed("kaoy_baoh_%d" % i, V(LINE + 0.18, -0.9 + i * 0.07, SEED[2] / 2), (0, 0, math.radians(i * 23)))
    return P

# ---------------------------------------------------------------- mannequin (from the Kun Khmer clips' kun.py)
HIP_W, SPINE, SH_W, NECK, HEAD_R = 0.10, 0.47, 0.19, 0.09, 0.105
L_UA, L_FA, L_TH, L_SH, ANK = 0.29, 0.27, 0.44, 0.44, 0.07
FIST = 0.05
def ik2(a, t, l1, l2, pole):
    d = t - a; n = d.length
    n = max(0.05, min(n, l1 + l2 - 1e-4)); u = d.normalized(); t = a + u * n
    x = (l1 * l1 + n * n - l2 * l2) / (2 * n); h = math.sqrt(max(l1 * l1 - x * x, 0.0))
    p = pole - u * pole.dot(u)
    if p.length < 1e-6: p = V(0, 0, -1) - u * (-u.z)
    return a + u * x + p.normalized() * h, t

def solve(p):
    """pose → joints, in the body's own frame (faces +x); the caller moves it into the world"""
    J = {}; H = p["hip"]; hy = p.get("hy", 0.0); sy = hy + p.get("tw", 0.0)
    J["hips"] = H
    J["hipL"], J["hipR"] = H + left(hy) * HIP_W, H - left(hy) * HIP_W
    lean = math.radians(p.get("lean", 0.0)); up = (fwd(sy) * math.sin(lean) + V(0, 0, math.cos(lean))).normalized()
    J["chest"] = H + up * SPINE
    J["shoL"], J["shoR"] = J["chest"] + left(sy) * SH_W - up * 0.03, J["chest"] - left(sy) * SH_W - up * 0.03
    J["neck"] = J["chest"] + up * 0.02
    look = (p["look"] - J["neck"]).normalized()
    J["head"] = J["neck"] + (up * 0.9 + look * 0.25).normalized() * (NECK + HEAD_R * 0.9)
    J["look"] = look; J["up"] = up; J["sy"] = sy; J["hy"] = hy
    for s, sgn in (("L", 1), ("R", -1)):
        f = p["f" + s]; ank = V(f.x, f.y, ANK + f.z)
        kp = p.get("k" + s) or (fwd(hy) * 1.0 + left(hy) * 0.18 * sgn)
        J["knee" + s], J["ank" + s] = ik2(J["hip" + s], ank, L_TH, L_SH, kp)
        fd = p.get("d" + s)
        if fd is None:
            J["toe" + s] = V(ank.x, ank.y, f.z + 0.03) + fwd(hy - sgn * 15) * 0.17
            J["heel" + s] = V(ank.x, ank.y, f.z + 0.035) - fwd(hy - sgn * 15) * 0.05
        else:
            fd = fd.normalized(); a2 = J["ank" + s]; J["toe" + s] = a2 + fd * 0.16; J["heel" + s] = a2 - fd * 0.06
        hand = p["h" + s]; sh = J["sho" + s]
        d = (hand - sh); wr = hand - d.normalized() * FIST
        J["elb" + s], J["wri" + s] = ik2(sh, wr, L_UA, L_FA, p["e" + s])
        J["fist" + s] = J["wri" + s] + (J["wri" + s] - J["elb" + s]).normalized() * FIST
    return J

def sphere(name, r, m, seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=1.0)
    o = bpy.context.object; o.name = name; o.data.materials.append(m); bpy.ops.object.shade_smooth()
    o.scale = (r, r, r); return o
def cyl(name, m):
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=1.0, depth=1.0)
    o = bpy.context.object; o.name = name; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
def put_seg(o, a, b, r0):
    d = b - a; o.location = (a + b) / 2
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = V(0, 0, 1).rotation_difference(d.normalized())
    o.scale = (r0, r0, d.length)
def put_ell(o, c, xa, ya, za, sx, sy, sz):
    m = Matrix((xa, ya, za)).transposed(); o.location = c
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = m.to_quaternion(); o.scale = (sx, sy, sz)

SEGS_B = [("uaL", "shoL", "elbL", 0.045, 0), ("faL", "elbL", "wriL", 0.038, 0),
          ("uaR", "shoR", "elbR", 0.045, 0), ("faR", "elbR", "wriR", 0.038, 0),
          ("thL", "hipL", "kneeL", 0.068, 1), ("shL", "kneeL", "ankL", 0.050, 0),
          ("thR", "hipR", "kneeR", 0.068, 1), ("shR", "kneeR", "ankR", 0.050, 0),
          ("footL", "heelL", "toeL", 0.038, 0), ("footR", "heelR", "toeR", 0.038, 0),
          ("neckS", "chest", "head", 0.045, 0), ("spine", "hips", "chest", 0.11, 0)]

def body(pre, p, at=V(0, 0, 0), yaw=0.0, mb=M_BODY, msh=M_SH):
    """build one posed mannequin. at/yaw: where the body's own frame sits in the world."""
    J0 = solve(p); T = Matrix.Translation(at) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
    J = {k: (T @ v if k not in ("look", "up") else T.to_3x3() @ v) if isinstance(v, Vector) else v for k, v in J0.items()}
    objs = []
    for n, a, b, r, k in SEGS_B:
        o = cyl(pre + n, msh if k else mb); put_seg(o, J[a], J[b], r); objs.append(o)
    for k, r, m in (("shoL", 0.055, M_JOINT), ("shoR", 0.055, M_JOINT), ("elbL", 0.042, M_JOINT), ("elbR", 0.042, M_JOINT),
                    ("kneeL", 0.058, M_JOINT), ("kneeR", 0.058, M_JOINT), ("ankL", 0.045, M_JOINT), ("ankR", 0.045, M_JOINT),
                    ("hipL", 0.075, msh), ("hipR", 0.075, msh)):
        o = sphere(pre + k + "b", r, m); o.location = J[k]; objs.append(o)
    for s in "LR":   # open hands (a flat paddle), not fists
        o = sphere(pre + "hand" + s, 1, mb); d = (J["fist" + s] - J["wri" + s]).normalized()
        side = d.cross(V(0, 0, 1)); side = side.normalized() if side.length > 1e-3 else V(0, 1, 0); upv = side.cross(d)
        put_ell(o, J["fist" + s], d, side, upv, 0.065, 0.045, 0.022); objs.append(o)
    sy = J["sy"] + yaw; up = J["up"]; lf = left(sy); fw = lf.cross(up).normalized()
    o = sphere(pre + "chestE", 1, mb, 32); put_ell(o, J["chest"] - up * 0.12, fw, lf, up, 0.115, 0.20, 0.17); objs.append(o)
    hl = left(J["hy"] + yaw); hf = fwd(J["hy"] + yaw)
    o = sphere(pre + "pelvis", 1, msh, 32); put_ell(o, J["hips"], hf, hl, V(0, 0, 1), 0.12, 0.17, 0.11); objs.append(o)
    lk = J["look"]; hz = (J["head"] - J["neck"]).normalized(); hx = (lk - hz * lk.dot(hz)).normalized(); hyv = hz.cross(hx)
    o = sphere(pre + "head", 1, mb, 32); put_ell(o, J["head"], hx, hyv, hz, HEAD_R * 0.95, HEAD_R * 0.9, HEAD_R * 1.12); objs.append(o)
    o = sphere(pre + "nose", 0.022, mb); o.location = J["head"] + hx * HEAD_R * 0.95 - hz * 0.01; objs.append(o)
    for i, sg in enumerate((1, -1)):
        o = sphere(pre + "eye%d" % i, 0.014, M_EYE); o.location = J["head"] + hx * HEAD_R * 0.80 + hyv * sg * 0.038 + hz * 0.025; objs.append(o)
    return J, objs

# ---------------------------------------------------------------- the poses (body frame: faces +x)
# The thrower stands behind the line at x = LINE and faces the planted seeds (-x): yaw 180, at (LINE + 0.25, 0, 0).
LOOK_SEEDS = V(LINE + 0.25, 0, 0)   # in body frame the seeds are LINE+0.25 m straight ahead
def LS(z=0.0): return V(LINE + 0.25, 0, z)
POSES = {}
# 1 បោះ — throw from the line: step forward with the left foot, the right arm swings low and forward, releasing
POSES["1_baoh"] = dict(
    kh="ថ្នាក់ទី ១ បោះ", en="Level 1 · throw from the line", page="book p.35–36",
    p=dict(hip=V(0.02, 0, 0.88), lean=14, fL=V(0.30, 0.13, 0), fR=V(-0.28, -0.13, 0.0),
           hR=V(0.48, -0.16, 0.86), eR=V(-0.3, -0.6, -1), hL=V(-0.05, 0.36, 0.95), eL=V(-0.3, 1, -0.4),
           look=LS()),
    seed_in="R")
# 2 ស៊ីគោល — kneel at the line, one knee a little forward; the seed sits on top of that knee and is flicked
POSES["2_si_kaol"] = dict(
    kh="ថ្នាក់ទី ២ ស៊ីគោល", en="Level 2 · flick the seed off the top of the knee", page="book p.36–37",
    p=dict(hip=V(-0.12, 0, 0.47), lean=30, fR=V(0.30, -0.12, 0), kR=V(1, -0.1, 0.25),
           fL=V(-0.52, 0.13, 0.0), kL=V(0.6, 0.1, -1), dL=V(-1, 0, -0.15),
           hR=V(0.30, -0.10, 0.62), eR=V(-0.2, -1, -0.6), hL=V(0.18, 0.14, 0.55), eL=V(0, 1, -0.6),
           look=LS()),
    seed_knee="R")
# 3 ស៊ីប៉ារេត — the seed on the ground at the line, flicked with one finger
POSES["3_si_paret"] = dict(
    kh="ថ្នាក់ទី ៣ ស៊ីប៉ារេត", en="Level 3 · flick the seed along the ground", page="book p.38",
    p=dict(hip=V(-0.15, 0, 0.40), lean=70, fR=V(0.18, -0.16, 0), kR=V(1, -0.3, 0.3),
           fL=V(-0.50, 0.13, 0.0), kL=V(0.6, 0.1, -1), dL=V(-1, 0, -0.15),
           hR=V(0.47, -0.06, 0.035), eR=V(-0.1, -1, 0.4), hL=V(0.20, 0.22, 0.28), eL=V(0, 1, -0.5),
           look=LS()),
    seed_ground=V(0.535, -0.06, 0))
# 4 ត្រកង — roll the seed on its rim like a wheel
POSES["4_trakong"] = dict(
    kh="ថ្នាក់ទី ៤ ត្រកង", en="Level 4 · roll the seed on its rim like a wheel", page="book p.38–39",
    p=dict(hip=V(0.0, 0, 0.48), lean=65, fL=V(0.34, 0.15, 0), fR=V(-0.32, -0.14, 0.0), kR=V(1, -0.2, -0.3),
           hR=V(0.58, -0.12, 0.07), eR=V(-0.3, -1, 0.2), hL=V(0.36, 0.22, 0.42), eL=V(0, 1, -0.5),
           look=LS()),
    seed_roll=V(0.66, -0.12, 0))
# 5 ចាក់ខ្ទែក — the seed on top of the foot; walk two steps, then flick the toes
POSES["5_chak_khtek"] = dict(
    kh="ថ្នាក់ទី ៥ ចាក់ខ្ទែក", en="Level 5 · the seed on top of the foot, flicked with the toes", page="book p.39–40",
    p=dict(hip=V(0.02, 0, 0.90), lean=-4, fL=V(-0.02, 0.11, 0), fR=V(0.34, -0.10, 0.14), dR=V(1, 0, 0.25), kR=V(1, 0, 0.3),
           hR=V(-0.05, -0.42, 0.98), eR=V(0, -1, -0.3), hL=V(0.05, 0.42, 0.98), eL=V(0, 1, -0.3),
           look=LS()),
    seed_foot="R")

# ---------------------------------------------------------------- build & export
def add_hand_seed(J, s):
    d = (J["fist" + s] - J["wri" + s]).normalized()
    o = seed("kaoy_baoh", J["fist" + s] + d * 0.02 + V(0, 0, -0.03)); o.rotation_euler = (0, math.radians(90), 0); return o
def add_knee_seed(J, s):
    k = J["knee" + s]; return seed("kaoy_baoh", k + V(0, 0, 0.058 + SEED[2] / 2))
def add_foot_seed(J, s):
    a, t = J["heel" + s], J["toe" + s]; c = a.lerp(t, 0.62); n = (t - a).normalized()
    o = seed("kaoy_baoh", c + V(0, 0, 0.038 + SEED[2] / 2)); o.rotation_euler = (0, -math.asin(max(-1, min(1, n.z))), 0); return o

def pose_scene(key, field_n=5):
    clear(); field(field_n, with_throw=False); P = POSES[key]
    at = V(LINE + 0.25, 0, 0); J, objs = body("", P["p"], at, 180.0)
    if "seed_in" in P: add_hand_seed(J, P["seed_in"])
    if "seed_knee" in P: add_knee_seed(J, P["seed_knee"])
    if "seed_foot" in P: add_foot_seed(J, P["seed_foot"])
    if "seed_ground" in P: seed("kaoy_baoh", at + rot_z(180, P["seed_ground"]) + V(0, 0, SEED[2] / 2))
    if "seed_roll" in P:
        c = at + rot_z(180, P["seed_roll"]); seed("kaoy_baoh", c + V(0, 0, SEED[1] / 2), (math.radians(90), 0, 0))
    if key == "1_baoh":   # the seed in flight, and its path, low over the ground toward the seeds
        pass
    return J

def jos_scene():
    """p.40–41 ជោះបាយក្រដាក់: a seed is laid on the loser's knee and a second seed taps it from above"""
    clear()
    bpy.ops.mesh.primitive_plane_add(size=4); g = bpy.context.object; g.name = "ground"; g.data.materials.append(M_EARTH)
    # the loser sits on the ground, knees up (body frame faces +x)
    los = dict(hip=V(-0.30, 0, 0.12), lean=-8, fL=V(0.18, 0.14, 0), fR=V(0.18, -0.14, 0), kL=V(0.3, 0.2, 1), kR=V(0.3, -0.2, 1),
               hL=V(-0.48, 0.26, 0.04), eL=V(-0.3, 1, 0.2), hR=V(-0.48, -0.26, 0.04), eR=V(-0.3, -1, 0.2), look=V(0.6, 0, 0.6))
    J1, _ = body("los_", los, V(0, 0, 0), 0.0, M_B2, M_SH2)
    kn = J1["kneeR"]
    seed("kaoy_on_knee", kn + V(0, 0, 0.058 + SEED[2] / 2))
    # the winner kneels at the loser's right side, one hand holds the seed down, the other taps from above
    # winner frame: at (kn.x+0.05, kn.y-0.55), facing +y (yaw 90)
    at = V(kn.x + 0.02, kn.y - 0.72, 0)
    tgt = kn + V(0, 0, 0.09)
    win_tgt = (tgt - at); win_tgt = rot_z(-90, win_tgt)
    win = dict(hip=V(-0.10, 0, 0.50), lean=24, fR=V(0.26, -0.13, 0), kR=V(1, -0.1, 0.3),
               fL=V(-0.45, 0.13, 0), kL=V(0.6, 0.1, -1), dL=V(-1, 0, -0.15),
               hL=win_tgt + V(-0.02, 0.04, 0.01), eL=V(0, 1, -0.5), hR=win_tgt + V(0.0, -0.03, 0.17), eR=V(0, -1, -0.4),
               look=win_tgt)
    J2, _ = body("win_", win, at, 90.0)
    o = seed("kaoy_tap", J2["fistR"] + V(0, 0, -0.045)); o.rotation_euler = (math.radians(90), 0, 0)

def export(path, sel=None):
    bpy.ops.object.select_all(action="DESELECT")
    for o in (sel or S.objects): o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True)

# ---------------------------------------------------------------- render setup
def setup_render(cam_loc, aim, lens=40, res=(1280, 800)):
    for o in [o for o in S.objects if o.type in ("CAMERA", "LIGHT")]: bpy.data.objects.remove(o, do_unlink=True)
    w = bpy.data.worlds.get("w") or bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.93, 0.93, 0.92, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.9
    bpy.ops.object.light_add(type="SUN", location=(0, 0, 6)); sun = bpy.context.object
    sun.data.energy = 3.2; sun.data.angle = math.radians(8); sun.rotation_euler = (math.radians(38), 0, math.radians(-35))
    bpy.ops.object.camera_add(location=cam_loc); cam = bpy.context.object; S.camera = cam
    cam.rotation_euler = (aim - cam_loc).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
    S.render.engine = "CYCLES"; S.cycles.samples = 48; S.cycles.use_denoising = True
    S.render.resolution_x, S.render.resolution_y = res; S.render.resolution_percentage = int(os.environ.get("PCT", "100")); S.cycles.samples = int(os.environ.get("SPP", "48"))
    S.view_settings.view_transform = "AgX"
def render(path):
    S.render.filepath = path; bpy.ops.render.render(write_still=True)

if __name__ == "__main__":
    if WHAT in ("glb", "all"):
        clear(); s = seed("kaoy", V(0, 0, 0)); export(os.path.join(OUT, "angkunh_seed.glb"))
        for n in (3, 5):
            clear(); field(n); export(os.path.join(OUT, "angkunh_field_%d.glb" % n))
        for k in POSES:
            pose_scene(k); export(os.path.join(OUT, "angkunh_pose_%s.glb" % k))
        jos_scene(); export(os.path.join(OUT, "angkunh_pose_6_jos.glb"))
    if WHAT in ("renders", "all"):
        clear(); seed("kaoy", V(0, 0, SEED[1] / 2), (math.radians(90), 0, math.radians(30)))
        seed("kaoy2", V(0.06, -0.05, SEED[2] / 2), (0, 0, 0.5))
        bpy.ops.mesh.primitive_plane_add(size=1); bpy.context.object.data.materials.append(M_EARTH)
        setup_render(V(0.20, -0.22, 0.12), V(0.03, -0.02, 0.02), 60, (1000, 700)); render(os.path.join(OUT, "r_seed.png"))
        clear(); field(5)
        setup_render(V(LINE + 2.4, -2.6, 2.6), V(LINE / 2, 0, 0), 30); render(os.path.join(OUT, "r_field.png"))
        clear(); field(5, False)
        setup_render(V(0.75, -0.30, 0.30), V(-0.12, 0, 0.02), 45); render(os.path.join(OUT, "r_field_close.png"))
        DET = {"1_baoh": None, "2_si_kaol": ("kneeR", 0.0), "3_si_paret": ("fistR", 0.0), "4_trakong": ("fistR", 0.0),
               "5_chak_khtek": ("toeR", 0.0)}
        for k in POSES:
            J = pose_scene(k)
            setup_render(V(LINE + 0.3, -3.8, 1.1), V(LINE, 0, 0.55), 30); render(os.path.join(OUT, "r_%s_side.png" % k))
            setup_render(V(LINE - 2.7, -1.3, 1.25), V(LINE + 0.25, 0, 0.55), 30); render(os.path.join(OUT, "r_%s_front.png" % k))
            if DET.get(k):
                c = J[DET[k][0]]
                setup_render(c + V(-0.45, -0.85, 0.30), c + V(-0.05, 0, -0.02), 45); render(os.path.join(OUT, "r_%s_detail.png" % k))
        jos_scene()
        setup_render(V(2.6, -2.6, 1.5), V(-0.05, -0.25, 0.35), 30); render(os.path.join(OUT, "r_6_jos_side.png"))
        setup_render(V(-2.4, -2.8, 1.6), V(-0.05, -0.25, 0.35), 30); render(os.path.join(OUT, "r_6_jos_front.png"))
        kn = bpy.data.objects["kaoy_on_knee"].location
        setup_render(kn + V(0.75, 0.1, 0.25), kn + V(0, -0.05, 0.05), 45); render(os.path.join(OUT, "r_6_jos_detail.png"))
    print("done")
