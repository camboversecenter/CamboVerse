"""trolok.py — ល្បែងគោះត្រឡោក (Koh Trolok, knocking coconut shells): the shells, the seven knocks, the wedding gate.

Source: «ល្បែងប្រជាប្រិយខ្មែរ», Institut Bouddhique 1964, game 12 (book pp.47–49).
Run:  python trolok.py -- <out_dir> <glb|renders|all>     env: PCT, SPP

World: metres, z up. The seven knocks stand in a row along x, facing -y.
"""
import sys, os
sys.path.insert(0, os.environ.get("GMLIB", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib")))
from gm import *

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/trolok"; WHAT = argv[1] if len(argv) > 1 else "all"
os.makedirs(OUT, exist_ok=True)
M_SHELL = mat("coconut_shell", (0.30, 0.18, 0.09), 0.6)
M_MAT = mat("mat", (0.72, 0.60, 0.38), 0.9)
M_BOTTLE = mat("bottle", (0.25, 0.35, 0.22), 0.25)

def shell(name, at, outward):
    """p.47: a good coconut shell (half), the two of the same size; ~13 cm across (ours)"""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=0.065)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -1e-4], context="VERTS")
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o); o.data.materials.append(M_SHELL)
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = V(0, 0, 1).rotation_difference(outward.normalized())
    o.location = at; return o

def shells(J, pre="s"):
    """one shell in each hand, open sides facing each other"""
    a, b = J["fistL"], J["fistR"]; d = a - b
    if d.length < 1e-3: d = V(0, 1, 0)
    shell(pre + "_L", a - d.normalized() * 0.01, d); shell(pre + "_R", b + d.normalized() * 0.01, -d)

def knocker(name, at, yaw, msh=M_SA, **kw):
    J, _ = body(name, P(**kw), at, yaw, M_BODY, msh); shells(J, name + "shell"); return J

def both(l, r, el, er): return dict(hL=l, eL=el, hR=r, eR=er)
# the seven knocks (p.47), standing; our reading of where the two shells meet
SEVEN = [("head", both(V(0.10, 0.04, 1.96), V(0.10, -0.04, 1.96), V(0, 1, 0.2), V(0, -1, 0.2))),
         ("front", both(V(0.46, 0.04, 1.20), V(0.46, -0.04, 1.20), V(-0.3, 1, -0.4), V(-0.3, -1, -0.4))),
         ("armpit_R", dict(both(V(0.10, -0.25, 1.12), V(0.04, -0.33, 1.06), V(0.6, 1, -0.6), V(-0.5, -1, -0.2)), tw=-12)),
         ("armpit_L", dict(both(V(0.04, 0.33, 1.06), V(0.10, 0.25, 1.12), V(-0.5, 1, -0.2), V(0.6, -1, -0.6)), tw=12)),
         ("leg_R", dict(both(V(0.30, -0.06, 0.62), V(0.30, -0.20, 0.62), V(-0.3, 1, -0.3), V(-0.3, -1, -0.3)),
                        hip=V(0, 0, 0.86), lean=30, fR=V(0.34, -0.13, 0.30), kR=V(1, 0, 0.6), dR=V(1, 0, -0.5))),
         ("leg_L", dict(both(V(0.30, 0.20, 0.62), V(0.30, 0.06, 0.62), V(-0.3, 1, -0.3), V(-0.3, -1, -0.3)),
                        hip=V(0, 0, 0.86), lean=30, fL=V(0.34, 0.13, 0.30), kL=V(1, 0, 0.6), dL=V(1, 0, -0.5))),
         ("back", both(V(-0.26, 0.05, 1.00), V(-0.26, -0.05, 1.00), V(0.2, 1, -0.6), V(0.2, -1, -0.6)))]

SIT = dict(hip=V(0, 0, 0.14), lean=6, fL=V(0.26, -0.10, 0.0), fR=V(0.24, 0.11, 0.03), kL=V(0.4, 1, 0.25), kR=V(0.4, -1, 0.25),
           dL=V(0.3, -1, 0), dR=V(0.3, 1, 0), look=V(3, 0, 0.8))

# ---------------------------------------------------------------- scenes
def sc_seated():
    """p.48 (the book's picture): sitting cross-legged on a mat, knocking the shells together in front"""
    clear(); ground(6, 6); box("mat", V(0, 0, 0.006), (1.3, 1.1, 0.012), M_MAT)
    knocker("koh_", V(0, 0, 0), 0, **dict(SIT, hL=V(0.40, 0.06, 0.46), eL=V(-0.3, 1, -0.6), hR=V(0.40, -0.06, 0.46), eR=V(-0.3, -1, -0.6)))

def sc_seven():
    """p.47: the seven knocks in order: 1 over the head, 2 in front, 3 under the right armpit, 4 under the left armpit,
    5 under the right leg, 6 under the left leg, 7 behind the back; then from 1 again, in rhythm"""
    clear(); ground(14, 6)
    for k, (nm, h) in enumerate(SEVEN):
        knocker("k%d_%s_" % (k + 1, nm), V((k - 3) * 1.25, 0, 0), -90, **h)

def sc_gate():
    """p.48–49: at a wedding procession the knocker dances in the way, as a guard, so the groom cannot go up into the
    bride's house; the families give him something (a bottle, a little money) and, once he is pleased, he lets them
    pass"""
    clear(); ground(12, 10)
    for i in range(4):     # the steps up to the house (a plain shape of our own)
        box("step%d" % i, V(1.9 + i * 0.28, 0, 0.11 * (i + 1)), (0.28, 1.2, 0.22 * (i + 1)), M_WOOD)
    knocker("koh_", V(1.1, 0, 0), 180, hip=V(0, 0, 0.86), lean=6, fL=V(0.12, 0.14, 0.32), kL=V(1, 0.4, 0.6),
            hL=V(0.20, 0.30, 1.62), eL=V(-0.3, 1, -0.3), hR=V(0.20, 0.18, 1.70), eR=V(-0.3, -1, 0.2), look=V(3, -0.5, 1.5))
    body("groom_", P(hL=V(0.32, 0.10, 1.00), eL=V(-0.3, 1, -0.6), hR=V(0.32, -0.10, 1.00), eR=V(-0.3, -1, -0.6), look=V(3, 0, 1.5)),
         V(-0.6, 0.15, 0), 0, M_BODY, M_SK)
    box("gift_tray", V(-0.25, 0.15, 1.04), (0.30, 0.30, 0.08), M_CLOTH, bevel=0.01)
    J, _ = body("parent_", P(hR=V(0.55, -0.05, 1.15), eR=V(-0.3, -1, -0.4), look=V(3, 0.3, 1.5)), V(0.0, -0.55, 0), 15, M_BODY, M_SB)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.035, depth=0.26, location=J["fistR"] + V(0, 0, 0.08))
    b = bpy.context.object; b.name = "bottle"; b.data.materials.append(M_BOTTLE); bpy.ops.object.shade_smooth()

SCENES = dict(seated=sc_seated, seven=sc_seven, gate=sc_gate)
CAMS = dict(seated=[("front", V(2.0, -1.1, 1.0), V(0, 0, 0.5), 45)],
            seven=[("front", V(0, -10.5, 1.5), V(0, 0, 1.0), 35), ("three", V(5.2, -5.4, 2.0), V(0, 0, 0.9), 35)],
            gate=[("side", V(0.4, -4.6, 1.7), V(0.6, 0, 1.0), 32), ("back", V(-3.2, 2.8, 2.0), V(0.6, 0, 1.0), 32)])

if __name__ == "__main__":
    if WHAT in ("glb", "all"):
        clear(); shell("shell_L", V(0, 0.08, 0.065), V(0, 1, 0)); shell("shell_R", V(0, -0.08, 0.065), V(0, -1, 0))
        export(os.path.join(OUT, "trolok_shells.glb"))
        for k, f in SCENES.items():
            f(); export(os.path.join(OUT, "trolok_%s.glb" % k))
    if WHAT in ("renders", "all"):
        clear(); ground(2, 2); shell("shell_L", V(0, 0.09, 0.0), V(0, 0, 1)); shell("shell_R", V(0, -0.09, 0.0), V(0.2, 0, 1))
        setup_render(V(0.35, -0.40, 0.30), V(0, 0, 0.03), 50); render(os.path.join(OUT, "r_shells.png"))
        for k, f in SCENES.items():
            f()
            for nm, loc, aim, lens in CAMS[k]:
                setup_render(loc, aim, lens); render(os.path.join(OUT, "r_%s_%s.png" % (k, nm)))
    print("done")
