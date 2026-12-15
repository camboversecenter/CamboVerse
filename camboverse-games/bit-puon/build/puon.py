"""puon.py — ល្បែងបិទពួន (Bit Puon, hide and seek): the base, the hiding places and the key moments.

Source: «ល្បែងប្រជាប្រិយខ្មែរ», Institut Bouddhique 1964, game 9 (book pp.29–31; the scan lacks pp.32–33).
Run:  python puon.py -- <out_dir> <glb|renders|all>     env: PCT, SPP

World: the base («ទី») is a marked circle at the origin; trees and bushes stand round it at 3–6 m. Metres, z up.
"""
import sys, os
sys.path.insert(0, os.environ.get("GMLIB", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib")))
from gm import *

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/puon"; WHAT = argv[1] if len(argv) > 1 else "all"
os.makedirs(OUT, exist_ok=True)
M_SEEK, M_HIDE = M_SA, M_SB
M_LEAF = mat("leaves", (0.20, 0.34, 0.14), 0.8)
M_MARK = mat("base_mark", (0.50, 0.40, 0.30), 0.9)
TREES = [V(4.2, 2.0, 0), V(5.0, -1.6, 0), V(2.8, -3.8, 0)]
BUSHES = [V(2.2, 3.6, 0), V(6.2, 0.9, 0)]

def base_mark():
    """p.30: a clear place chosen as the base, called «ទី» (a scratched circle on the ground, ours)"""
    bpy.ops.mesh.primitive_torus_add(major_radius=0.70, minor_radius=0.025, location=(0, 0, 0.0))
    o = bpy.context.object; o.name = "base_ti"; o.scale = (1, 1, 0.3); o.data.materials.append(M_MARK); return o

def tree(i, at):
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.16, depth=2.6, location=at + V(0, 0, 1.3))
    t = bpy.context.object; t.name = "tree%d_trunk" % i; t.data.materials.append(M_WOOD); bpy.ops.object.shade_smooth()
    for j, (d, r) in enumerate(((V(0, 0, 3.0), 1.1), (V(0.6, 0.3, 2.6), 0.8), (V(-0.5, -0.4, 2.7), 0.8))):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=at + d)
        c = bpy.context.object; c.name = "tree%d_crown%d" % (i, j); c.data.materials.append(M_LEAF); bpy.ops.object.shade_smooth()

def bush(i, at):
    for j, (d, r) in enumerate(((V(0, 0, 0.45), 0.6), (V(0.45, 0.2, 0.35), 0.45), (V(-0.4, -0.25, 0.35), 0.45))):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=at + d)
        c = bpy.context.object; c.name = "bush%d_%d" % (i, j); c.data.materials.append(M_LEAF); bpy.ops.object.shade_smooth()

def place():
    clear(); ground(18, 14); base_mark()
    for i, t in enumerate(TREES): tree(i, t)
    for i, b in enumerate(BUSHES): bush(i, b)

def behind(obj_at, d=0.55):
    """a spot on the far side of a tree or bush, as seen from the base"""
    out = V(obj_at.x, obj_at.y, 0).normalized(); return obj_at + out * d

def face(a, b): return math.degrees(math.atan2(b.y - a.y, b.x - a.x))

HIDE = dict(hip=V(-0.05, 0, 0.40), lean=24, fL=V(0.20, 0.17, 0), fR=V(0.12, -0.17, 0), kL=V(1, 0.4, 0.5), kR=V(1, -0.4, 0.5),
            hL=V(0.30, 0.15, 0.50), eL=V(0, 1, -0.3), hR=V(0.30, -0.15, 0.50), eR=V(0, -1, -0.3))
EYES = dict(hL=V(0.13, 0.04, 1.53), eL=V(0.3, 1, -1), hR=V(0.13, -0.04, 1.53), eR=V(0.3, -1, -1), look=V(3, 0, 1.0), lean=8)

def run_pose(lean=16, phase=1, **kw):
    s = 1 if phase else -1
    p = P(hip=V(0, 0, 0.88), lean=lean, fL=V(0.30 * s, 0.11, 0.0 if s > 0 else 0.18), fR=V(-0.30 * s, -0.11, 0.18 if s > 0 else 0.0),
          dL=None if s > 0 else V(-1, 0, -0.8), dR=V(-1, 0, -0.8) if s > 0 else None, kR=V(1, -0.2, -0.4) if s > 0 else None,
          kL=None if s > 0 else V(1, 0.2, -0.4),
          hL=V(-0.25 * s, 0.24, 0.95), eL=V(-1, 1, -0.2), hR=V(0.25 * s, -0.24, 0.95), eR=V(-1, -1, -0.2), look=V(3, 0, 1.3))
    p.update(kw); return p

def seekers_at_base(n=4, eyes=True):
    for k in range(n):
        a = math.radians(200 + k * 40); at = V(0.38 * math.cos(a), 0.38 * math.sin(a), 0)
        yaw = math.degrees(a) + 180                     # facing inward, away from the hiding places
        body("seek%d_" % k, P(**EYES) if eyes else P(look=V(3, 0, 1.4)), at, yaw, M_BODY, M_SEEK)

# ---------------------------------------------------------------- scenes
def sc_hide():
    """p.30: the base side stands at «ទី» with eyes shut or covered (peeking is a fault); the other side runs off to
    hide where they will not be found easily"""
    place(); seekers_at_base()
    for k, (pos, tgt) in enumerate(((V(1.8, 0.9, 0), TREES[0]), (V(2.4, -0.9, 0), TREES[1]), (V(1.5, -2.2, 0), TREES[2]))):
        body("hide%d_" % k, run_pose(phase=k % 2), pos, face(pos, behind(tgt)), M_BODY, M_HIDE)
    p = behind(BUSHES[0]); body("hide3_", P(**HIDE, look=V(-2, 0, 0.6)), p, face(p, V(0, 0, 0)), M_BODY, M_HIDE)

def sc_seek():
    """p.30: after 2–3 minutes they open their eyes and shout «បើកគ្របបាយ…»; one sturdy player guards the base,
    the rest search every hiding place"""
    place()
    body("guard_", P(hip=V(0, 0, 0.88), fL=V(0.05, 0.20, 0), fR=V(-0.05, -0.20, 0), hL=V(0.02, 0.22, 0.95), eL=V(-1, 1, 0),
         hR=V(0.02, -0.22, 0.95), eR=V(-1, -1, 0), look=V(3, 0, 1.3)), V(0, 0, 0), 20, M_BODY, M_SEEK)
    for k, (pos, look) in enumerate(((V(2.4, 1.2, 0), TREES[0]), (V(3.2, -2.2, 0), TREES[2]), (V(1.4, 2.4, 0), BUSHES[0]))):
        body("seek%d_" % k, P(hip=V(0, 0, 0.86), lean=14, fL=V(0.18, 0.12, 0), fR=V(-0.15, -0.12, 0.05), look=look + V(0, 0, 0.8)),
             pos, face(pos, look), M_BODY, M_SEEK)
    for k, obj in enumerate((TREES[0], TREES[1], TREES[2], BUSHES[0])):
        p = behind(obj, 0.50 if k < 3 else 0.75)
        body("hide%d_" % k, P(**HIDE, look=V(3, 0, 0.6)), p, face(p, V(0, 0, 0)), M_BODY, M_HIDE)

def sc_chase():
    """p.30–31: a seeker spots a hider and all chase to catch and «ញៀច» him; if the hider gets into the base first and
    shouts «ចូលទី», he is safe"""
    place()
    body("guard_", P(hip=V(0, 0, 0.88), lean=8, hL=V(0.35, 0.25, 1.10), eL=V(-0.3, 1, -0.4), hR=V(0.35, -0.25, 1.10),
         eR=V(-0.3, -1, -0.4), look=V(3, 0, 1.1)), V(-0.2, -0.1, 0), 20, M_BODY, M_SEEK)
    h = V(1.4, 0.6, 0); body("hide0_", run_pose(lean=22, look=V(3, 0, 1.6)), h, face(h, V(0, 0, 0)), M_BODY, M_HIDE)
    for k, pos in enumerate((V(2.7, 1.0, 0), V(3.1, 0.2, 0))):
        body("seek%d_" % k, run_pose(lean=20, phase=k % 2, hR=V(0.55, -0.15, 1.25), eR=V(-0.5, -1, -0.2)), pos, face(pos, h), M_BODY, M_SEEK)
    for k, obj in enumerate((TREES[1], TREES[2])):
        p = behind(obj); body("hide%d_" % (k + 1), P(**HIDE, look=V(3, 0, 0.6)), p, face(p, V(0, 0, 0)), M_BODY, M_HIDE)

SCENES = dict(hide=sc_hide, seek=sc_seek, chase=sc_chase)
CAMS = {k: [("wide", V(-3.4, -5.6, 3.4), V(2.4, 0, 0.6), 26), ("back", V(10.5, 1.0, 1.6), V(2.6, 0.0, 0.7), 26)] for k in SCENES}
CAMS["chase"][0] = ("wide", V(-1.6, -4.8, 2.0), V(1.6, 0.4, 0.8), 28)

if __name__ == "__main__":
    if WHAT in ("glb", "all"):
        place(); export(os.path.join(OUT, "puon_ground.glb"))
        for k, f in SCENES.items():
            f(); export(os.path.join(OUT, "puon_%s.glb" % k))
    if WHAT in ("renders", "all"):
        for k, f in SCENES.items():
            f()
            for nm, loc, aim, lens in CAMS[k]:
                setup_render(loc, aim, lens); render(os.path.join(OUT, "r_%s_%s.png" % (k, nm)))
    print("done")
