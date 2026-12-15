"""leak.py — ល្បែងលាក់កន្សែង (Leak Kansaeng, "hide the towel"): the knotted kroma, the circle and the key moments.

Source: «ល្បែងប្រជាប្រិយខ្មែរ», Institut Bouddhique 1964, game 5 (book pp.18–20).
Run:  python leak.py -- <out_dir> <glb|renders|all>     env: PCT, SPP

World: the circle of sitting players is centred at the origin. Metres, z up.
"""
import sys, os
sys.path.insert(0, os.environ.get("GMLIB", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib")))
from gm import *

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/leak"; WHAT = argv[1] if len(argv) > 1 else "all"
os.makedirs(OUT, exist_ok=True)
N = 7          # p.18: 6–7 players or more
R = 1.45       # radius of the circle (ours)

def kroma_mat():
    """a Khmer kroma: red and white checks (procedural, our own)"""
    m = bpy.data.materials.get("kroma")
    if m: return m
    m = bpy.data.materials.new("kroma"); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.85
    ck = nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = 8.0
    ck.inputs["Color1"].default_value = (0.62, 0.08, 0.07, 1); ck.inputs["Color2"].default_value = (0.92, 0.90, 0.85, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["UV"], ck.inputs["Vector"])
    nt.links.new(ck.outputs["Color"], b.inputs["Base Color"]); m.diffuse_color = (0.7, 0.3, 0.28, 1); return m
M_KROMA = kroma_mat()
M_DROP = mat("shorts_drop", (0.55, 0.20, 0.12), 0.7)

def kroma(name="kansaeng", at=V(0, 0, 0), yaw=0.0, lift=0.0, tilt=0.0):
    """p.18: a towel or kroma, twisted tight and knotted, ~45 cm (a tube with a knot at one end)"""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    L, r, segs, ring = 0.42, 0.022, 40, 10
    rows = []
    for i in range(segs + 1):
        t = i / segs; x = t * L
        rr = r * (1.0 + 0.12 * math.sin(t * 60))         # the twist shows as small bulges
        tw = t * 18.0
        row = []
        for j in range(ring):
            a = 2 * math.pi * j / ring + tw
            row.append(bm.verts.new((x, rr * math.cos(a), rr * math.sin(a) + 0.02)))
        rows.append(row)
    for i in range(segs):
        for j in range(ring):
            bm.faces.new((rows[i][j], rows[i][(j + 1) % ring], rows[i + 1][(j + 1) % ring], rows[i + 1][j]))
    uv = bm.loops.layers.uv.new()
    for f in bm.faces:
        for lp in f.loops:
            v = lp.vert.co; lp[uv].uv = (v.x / L * 3, (math.atan2(v.z - 0.02, v.y) / math.pi + 1) * 0.5)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o); o.data.materials.append(M_KROMA)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, radius=0.045, location=(0, 0, 0))
    k = bpy.context.object; k.name = name + "_knot"; k.scale = (1.1, 0.9, 0.85); k.location = (L + 0.02, 0, 0.035)
    k.data.materials.append(M_KROMA); bpy.ops.object.shade_smooth(); k.parent = o
    o.location = at + V(0, 0, lift); o.rotation_euler = (0, tilt, math.radians(yaw)); return o

def seat_pos(i):
    a = math.radians(90 + i * 360 / N); return V(R * math.cos(a), R * math.sin(a), 0), math.degrees(a) + 180

SQUAT = dict(hip=V(-0.08, 0, 0.36), lean=22, fL=V(0.20, 0.16, 0), fR=V(0.20, -0.16, 0), kL=V(1, 0.4, 0.5), kR=V(1, -0.4, 0.5),
             hL=V(0.30, 0.15, 0.46), eL=V(0, 1, -0.3), hR=V(0.30, -0.15, 0.46), eR=V(0, -1, -0.3), look=V(2, 0, 0.6))
def sitters(skip=(), over=None):
    """p.18: sitting in a big circle, both hands forward on the knees; no looking back, no reaching back"""
    for i in range(N):
        if i in skip: continue
        at, yaw = seat_pos(i); p = dict(SQUAT)
        if over and i in over: p.update(over[i])
        body("sit%d_" % i, p, at, yaw, M_BODY, M_SB)

def run_pose(lean=16, phase=1, **kw):
    s = 1 if phase else -1
    p = P(hip=V(0, 0, 0.88), lean=lean, fL=V(0.30 * s, 0.11, 0.0 if s > 0 else 0.18), fR=V(-0.30 * s, -0.11, 0.18 if s > 0 else 0.0),
          dL=None if s > 0 else V(-1, 0, -0.8), dR=V(-1, 0, -0.8) if s > 0 else None, kR=V(1, -0.2, -0.4) if s > 0 else None,
          kL=None if s > 0 else V(1, 0.2, -0.4),
          hL=V(-0.25 * s, 0.24, 0.95), eL=V(-1, 1, -0.2), hR=V(0.25 * s, -0.24, 0.95), eR=V(-1, -1, -0.2), look=V(3, 0, 1.3))
    p.update(kw); return p

def ring_out(ang_deg, r=R + 0.75):
    a = math.radians(ang_deg); return V(r * math.cos(a), r * math.sin(a), 0), ang_deg + 90   # running counter-clockwise

# ---------------------------------------------------------------- scenes
def sc_circle():
    """p.18: the players sit in a circle; one runs round outside with the kroma, so no one knows where it drops"""
    clear(); ground(12, 12); sitters()
    at, yaw = ring_out(20)
    p = run_pose(hR=V(0.15, -0.28, 0.98)); J, _ = body("drop_", p, at, yaw, M_BODY, M_DROP)
    kroma(at=J["fistR"] + V(-0.02, 0, -0.06), yaw=yaw - 90, tilt=math.radians(70))

def sc_drop():
    """p.19: the runner drops the kroma quietly behind a player who is not careful"""
    clear(); ground(12, 12); sitters()
    i = 3; sat, syaw = seat_pos(i); back = sat - rot_z(syaw, V(0.38, 0, 0))
    at = sat - rot_z(syaw, V(0.80, 0, 0)); yaw = syaw
    lay = bpos(at, yaw, back + V(0, 0, 0.25))
    p = P(hip=V(-0.06, 0, 0.56), lean=50, fL=V(0.20, 0.15, 0), fR=V(-0.10, -0.15, 0), kL=V(1, 0.3, 0.3), kR=V(1, -0.3, 0.3),
          hR=lay, eR=V(0, -1, 0.2), hL=V(0.05, 0.30, 0.75), eL=V(-0.5, 1, 0), look=lay)
    body("drop_", p, at, yaw, M_BODY, M_DROP)
    kroma(at=back + rot_z(syaw, V(0, 0.20, 0)), yaw=syaw - 90)

def sc_grab():
    """p.19–20: the player feels the kroma behind him, grabs it before the runner comes round, and stands up"""
    clear(); ground(12, 12)
    i = 3; sat, syaw = seat_pos(i)
    sitters(skip=(i,))
    back = sat - rot_z(syaw, V(0.30, 0, 0))
    p = P(hip=V(-0.10, 0, 0.62), lean=18, fL=V(0.10, 0.16, 0), fR=V(-0.15, -0.16, 0), kR=V(1, -0.3, 0.2),
          hR=bpos(sat, syaw, back + V(0, 0, 0.35)), eR=V(-0.2, -1, -0.2), hL=V(0.25, 0.25, 0.70), eL=V(0, 1, -0.4),
          look=bpos(sat, syaw, back + V(0, 0, 0.4)) + V(0, -0.5, 0))
    J, _ = body("grab_", p, sat, syaw, M_BODY, M_SB)
    kroma(at=J["fistR"] + V(0, 0, -0.04), yaw=syaw + 200, tilt=math.radians(-60))
    at, yaw = ring_out(math.degrees(math.atan2(sat.y, sat.x)) + 70)
    body("drop_", run_pose(lean=20), at, yaw, M_BODY, M_DROP)

def sc_chase():
    """p.20: the one with the kroma chases the runner round the circle to hit him; if the runner gets to the empty
    place and sits down first, he is safe"""
    clear(); ground(12, 12)
    i = 3; sat, syaw = seat_pos(i)
    sitters(skip=(i,))
    a0 = math.degrees(math.atan2(sat.y, sat.x))
    at, yaw = ring_out(a0 - 30, R + 0.55)
    body("drop_", run_pose(lean=22, phase=0), at, yaw, M_BODY, M_DROP)
    at2, yaw2 = ring_out(a0 - 85, R + 0.70)
    p = run_pose(lean=14, phase=1, hR=V(-0.05, -0.20, 1.75), eR=V(-0.5, -1, 0.3), look=bpos(at2, yaw2, at + V(0, 0, 1.2)))
    J, _ = body("chase_", p, at2, yaw2, M_BODY, M_SB)
    kroma(at=J["fistR"] + V(0, 0, 0.0), yaw=yaw2 + 180, tilt=math.radians(-75))

SCENES = dict(circle=sc_circle, drop=sc_drop, grab=sc_grab, chase=sc_chase)
CAMS = {k: [("high", V(4.3, -4.3, 3.9), V(0, 0, 0.3), 28), ("low", V(-4.6, -2.2, 1.5), V(0, 0, 0.5), 30)] for k in SCENES}

if __name__ == "__main__":
    if WHAT in ("glb", "all"):
        clear(); kroma(); export(os.path.join(OUT, "leak_kroma.glb"))
        for k, f in SCENES.items():
            f(); export(os.path.join(OUT, "leak_%s.glb" % k))
    if WHAT in ("renders", "all"):
        clear(); ground(2, 2); kroma(at=V(-0.2, 0, 0))
        setup_render(V(0.35, -0.45, 0.30), V(0.0, 0, 0.03), 45); render(os.path.join(OUT, "r_kroma.png"))
        for k, f in SCENES.items():
            f()
            for nm, loc, aim, lens in CAMS[k]:
                setup_render(loc, aim, lens); render(os.path.join(OUT, "r_%s_%s.png" % (k, nm)))
    print("done")
