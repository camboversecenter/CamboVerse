"""sei.py — ល្បែងសី (Sei): the three kinds of sei (សីមីលោង, សីដក់, សីពែន) and how each is played.

Source: «ល្បែងប្រជាប្រិយខ្មែរ», Institut Bouddhique 1964, game 13 (book pp.50–55).
Run:  python sei.py -- <out_dir> <glb|renders|all>     env: PCT, SPP

World: the players stand in a ring round the origin, facing in. Metres, z up.
"""
import sys, os
sys.path.insert(0, os.environ.get("GMLIB", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib")))
from gm import *

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/sei"; WHAT = argv[1] if len(argv) > 1 else "all"
os.makedirs(OUT, exist_ok=True)
M_RATTAN = mat("rattan", (0.62, 0.46, 0.24), 0.6)
M_FEATHER = mat("feather", (0.88, 0.86, 0.80), 0.7)
M_SCALE = mat("leather_or_fish_scale", (0.45, 0.32, 0.22), 0.5)

def mesh_ball(name, at, r, wire):
    """សីមីលោង / សីដក់ (pp.50, 52): strips of rattan woven into an open round ball. Mi Long is about the size of a small
    coconut shell; Dak is a little bigger with bigger holes (sizes ours)"""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=at)
    o = bpy.context.object; o.name = name; o.data.materials.append(M_RATTAN)
    w = o.modifiers.new("weave", "WIREFRAME"); w.thickness = wire; w.use_even_offset = True
    return o

def sei_pen(name, at, tilt=0.0):
    """សីពែន (p.53): 3–4 layers of leather or fish scale, a hole in the middle, 4–5 feathers pushed through and tied"""
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.024, depth=0.018, location=(0, 0, 0))
    base = bpy.context.object; base.name = name; base.data.materials.append(M_SCALE); bpy.ops.object.shade_smooth()
    for k in range(5):
        a = 2 * math.pi * k / 5
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        f = bpy.context.object; f.name = "%s_feather%d" % (name, k); f.data.materials.append(M_FEATHER)
        f.scale = (0.014, 0.002, 0.12)
        f.rotation_euler = (0, math.radians(20), a)
        f.location = V(0.030 * math.cos(a), 0.030 * math.sin(a), 0.07)
        f.parent = base
    base.location = at; base.rotation_euler = (tilt, 0, 0); return base

def ring_pos(k, n, r):
    a = math.radians(90 + k * 360 / n); return V(r * math.cos(a), r * math.sin(a), 0), math.degrees(a) + 180

WATCH = dict(hL=V(0.05, 0.25, 0.80), eL=V(-1, 1, -0.3), hR=V(0.05, -0.25, 0.80), eR=V(-1, -1, -0.3), lean=4)
# kicks (ours, from the book's pictures)
KICK_FOOT = dict(hip=V(-0.04, 0, 0.88), lean=-6, fR=V(0.50, -0.10, 0.42), kR=V(1, 0, 0.4), dR=V(1, 0, 0.3),
                 hL=V(0.20, 0.34, 1.05), eL=V(-0.3, 1, -0.3), hR=V(-0.05, -0.30, 0.95), eR=V(-1, -1, 0))
KNEE = dict(hip=V(0, 0, 0.88), lean=10, fL=V(0.10, 0.12, 0.42), kL=V(1, 0, 0.6), dL=V(0.3, 0, -1),
            hL=V(0.10, 0.36, 0.90), eL=V(-0.5, 1, -0.2), hR=V(0.10, -0.36, 0.90), eR=V(-0.5, -1, -0.2))
PEN = dict(hip=V(0, 0, 0.86), lean=6, fR=V(0.12, 0.02, 0.48), kR=V(0.3, -1, 0.4), dR=V(0.2, 1, 0),
           hL=V(0.05, 0.40, 1.00), eL=V(-0.5, 1, -0.2), hR=V(0.05, -0.42, 1.05), eR=V(-0.5, -1, 0))

def ring(n, r, msh, over, look_at):
    Js = {}
    for k in range(n):
        at, yaw = ring_pos(k, n, r); p = dict(WATCH)
        if k in over: p.update(over[k])
        p["look"] = bpos(at, yaw, look_at)
        Js[k] = (body("p%d_" % k, P(**p), at, yaw, M_BODY, msh)[0], at, yaw)
    return Js

# ---------------------------------------------------------------- scenes
def sc_milong():
    """pp.51–52: 4 or 5 players stand in a ring, in pairs facing each other. The holder throws to his partner, who
    kicks it up with the foot; whoever it falls near kicks it on, always to his partner, and all keep ready"""
    clear(); ground(10, 10)
    ball = V(0.05, 0.85, 1.45)
    ring(5, 1.5, M_SA, {0: KICK_FOOT}, ball)
    mesh_ball("sei_milong", ball, 0.055, 0.006)

def sc_dak():
    """p.52: សីដក់ is played the same way, but struck with the elbow, the knee, the shoulder and the head"""
    clear(); ground(10, 10)
    J, _ = body("p0_", P(**KNEE, look=V(0.45, 0.12, 0.6)), V(0, 0, 0), 0, M_BODY, M_SA)
    mesh_ball("sei_dak", J["kneeL"] + V(0.05, 0, 0.32), 0.075, 0.007)

def sc_pen():
    """pp.53–55: the partner takes សីពែន on the sole of the foot, lifting the leg and turning the sole up, as if
    sitting cross-legged (ពែន). Sole, ankle, heel, elbow, knee, head and shoulder are allowed; the top of the foot and
    the palm are not"""
    clear(); ground(10, 10)
    top = V(0.05, 1.05, 1.15)
    Js = ring(4, 1.4, M_SB, {0: PEN}, top)
    sei_pen("sei_pen", top, tilt=0.3)

SCENES = dict(milong=sc_milong, dak=sc_dak, pen=sc_pen)
RING = [("wide", V(3.6, -3.4, 2.4), V(0, 0, 1.0), 30), ("low", V(-1.0, -4.6, 1.2), V(0, 0, 1.2), 30)]
CAMS = dict(milong=RING, pen=RING, dak=[("side", V(0.6, -3.0, 1.1), V(0.1, 0, 0.9), 35)])

if __name__ == "__main__":
    if WHAT in ("glb", "all"):
        clear(); mesh_ball("sei_milong", V(-0.25, 0, 0.055), 0.055, 0.006); mesh_ball("sei_dak", V(0, 0, 0.075), 0.075, 0.007)
        sei_pen("sei_pen", V(0.25, 0, 0.01)); export(os.path.join(OUT, "sei_three.glb"))
        for k, f in SCENES.items():
            f(); export(os.path.join(OUT, "sei_%s.glb" % k))
    if WHAT in ("renders", "all"):
        clear(); ground(2, 2)
        mesh_ball("sei_milong", V(-0.25, 0, 0.055), 0.055, 0.006); mesh_ball("sei_dak", V(0, 0, 0.075), 0.075, 0.007)
        sei_pen("sei_pen", V(0.25, 0, 0.01))
        setup_render(V(0.15, -1.0, 0.45), V(0, 0, 0.07), 50); render(os.path.join(OUT, "r_three.png"))
        for k, f in SCENES.items():
            f()
            for nm, loc, aim, lens in CAMS[k]:
                setup_render(loc, aim, lens); render(os.path.join(OUT, "r_%s_%s.png" % (k, nm)))
    print("done")
