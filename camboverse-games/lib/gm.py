"""gm.py — shared helpers for the CamboVerse Khmer games builds: scene, materials, the plain mannequin (own IK, no
armature, as in the Kun Khmer clips), GLB export and Cycles stills. Import from a game script:
    sys.path.insert(0, <dir of gm.py>); from gm import *
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix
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

# ---------------------------------------------------------------- shared extras
M_GROUND = mat("ground", (0.60, 0.50, 0.38), 0.95)
M_WOOD = mat("wood", (0.36, 0.22, 0.12), 0.6)
M_CLOTH = mat("cloth", (0.70, 0.62, 0.45), 0.8)
# group colours (shorts): side A grey, side B blue, a judge/king gold. Colour codes, not dress.
M_SA = M_SH; M_SB = M_SH2; M_SK = mat("shorts_k", (0.58, 0.44, 0.14), 0.6)

def ground(sx=8, sy=8, at=(0, 0, 0), m=None):
    bpy.ops.mesh.primitive_plane_add(size=1, location=at); g = bpy.context.object; g.name = "ground"
    g.scale = (sx, sy, 1); g.data.materials.append(m or M_GROUND); return g

def box(name, c, size, m, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c); o = bpy.context.object; o.name = name; o.scale = size
    o.data.materials.append(m)
    if bevel:
        b = o.modifiers.new("bv", "BEVEL"); b.width = bevel; b.segments = 2
    return o

def wpos(at, yaw, v):   # body-frame point → world
    return V(at[0], at[1], at[2] if len(at) > 2 else 0) + rot_z(yaw, v)
def bpos(at, yaw, w):   # world point → body frame
    return rot_z(-yaw, w - V(at[0], at[1], at[2] if len(at) > 2 else 0))

STAND = dict(hip=V(0, 0, 0.92), lean=2, fL=V(0.0, 0.12, 0), fR=V(0.0, -0.12, 0),
             hL=V(0.02, 0.26, 0.70), eL=V(-0.3, 1, 0), hR=V(0.02, -0.26, 0.70), eR=V(-0.3, -1, 0))
def P(base=None, **kw):
    p = dict(base or STAND); p.update(kw)
    if "look" not in p: p["look"] = V(3, 0, 1.4)
    return p

def contact_sheet(files, out, cols=3, w=640, h=400):
    """files: list of rows (lists of png paths); written with PIL inside Blender's python if available"""
    try:
        from PIL import Image
    except Exception:
        return False
    rows = files; o = Image.new("RGB", (w * cols, h * len(rows)), "white")
    for r, fs in enumerate(rows):
        for c, f in enumerate(fs):
            o.paste(Image.open(f).convert("RGB").resize((w, h)), (c * w, r * h))
    o.save(out, quality=88); return True

def kroma_mat(name="kroma", scale=8.0, c1=(0.62, 0.08, 0.07), c2=(0.92, 0.90, 0.85)):
    """a Khmer kroma look: two-colour checks (a simple procedural pattern, not a real kroma design)"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.85
    ck = nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = scale
    ck.inputs["Color1"].default_value = (*c1, 1); ck.inputs["Color2"].default_value = (*c2, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Generated"], ck.inputs["Vector"])
    nt.links.new(ck.outputs["Color"], b.inputs["Base Color"]); m.diffuse_color = (0.7, 0.3, 0.28, 1); return m

def arc_path(name, a, b, h, m, r=0.008, n=40):
    """a thin dotted-free tube along a throw arc from a to b, peak height h above the higher end (a motion guide)"""
    pts = []
    for i in range(n + 1):
        t = i / n; p = a.lerp(b, t); p.z += 4 * h * t * (1 - t); pts.append(p)
    for i in range(0, n, 2):
        s = cyl("%s%d" % (name, i), m); put_seg(s, pts[i], pts[i + 1], r)
    return pts
