"""grob.py — ល្បែងគ្របមាន់ (Grob Moan, "cover the chicken"; in some places ល្បែងលាក់មាន់, "hide the chicken").

Source: «ល្បែងប្រជាប្រិយខ្មែរ», Institut Bouddhique 1964, game 8 (book pp.26–28).
Run:  python grob.py -- <out_dir> <glb|renders|all>     env: PCT, SPP

World: the two covered "chickens" crouch face to face across the origin on the x axis; the girls' side stands at -x,
the boys' side at +x. Metres, z up.
"""
import sys, os
sys.path.insert(0, os.environ.get("GMLIB", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib")))
from gm import *

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/grob"; WHAT = argv[1] if len(argv) > 1 else "all"
os.makedirs(OUT, exist_ok=True)
M_GIRL, M_BOY = M_SB, M_SA
M_SAMPOT = mat("sampot_cover", (0.42, 0.16, 0.14), 0.85)   # a plain cloth colour of our own
HEN_AT, HEN_YAW = V(-0.95, 0, 0), 0.0       # the girls' chicken faces +x
ROO_AT, ROO_YAW = V(0.95, 0, 0), 180.0      # the boys' chicken faces -x

CROUCH = dict(hip=V(0, 0, 0.40), lean=82, fL=V(-0.42, 0.12, 0), fR=V(-0.42, -0.12, 0), kL=V(1, 0.1, -0.2), kR=V(1, -0.1, -0.2),
              dL=V(-1, 0, -0.1), dR=V(-1, 0, -0.1), hL=V(0.40, 0.14, 0.02), eL=V(0, 0.6, -1), hR=V(0.40, -0.14, 0.02), eR=V(0, -0.6, -1),
              look=V(1, 0, -1.2))

def chicken(name, at, yaw, msh, covered=True):
    """p.26: one player crouches, facing the other side's chicken, covered head to foot with a sarong or a kroma so
    that nobody can tell who it is"""
    body(name, P(**CROUCH), at, yaw, M_BODY, msh)
    if covered:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1.0)
        o = bpy.context.object; o.name = name + "cover"; o.data.materials.append(M_SAMPOT); bpy.ops.object.shade_smooth()
        o.scale = (0.86, 0.60, 0.80); o.location = at + rot_z(yaw, V(0.12, 0, 0.0)); o.rotation_euler = (0, 0, math.radians(yaw))
        # soft folds where the cloth falls to the ground (ours)
        for j in range(10):
            a = 2 * math.pi * j / 10
            bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=1.0)
            f = bpy.context.object; f.name = "%sfold%d" % (name, j); f.data.materials.append(M_SAMPOT); bpy.ops.object.shade_smooth()
            f.scale = (0.09, 0.07, 0.04)
            f.location = o.location + rot_z(yaw, V(0.80 * math.cos(a), 0.53 * math.sin(a), 0.01))
        return o

def side(names_at, msh, pre, look, overs=None):
    for k, (at, yaw) in enumerate(names_at):
        kw = dict(look=look)
        if overs and k in overs: kw.update(overs[k])
        body("%s%d_" % (pre, k), P(**kw), at, yaw, M_BODY, msh)

GIRLS = [(V(-2.3, y, 0), 0) for y in (-0.9, -0.3, 0.3, 0.9)]
BOYS = [(V(2.3, y, 0), 180) for y in (-0.9, -0.3, 0.3, 0.9)]
EAR = dict(hR=V(0.02, -0.20, 1.52), eR=V(0, -1, -0.6))      # a hand cupped to the ear: listening (ours)

# ---------------------------------------------------------------- scenes
def sc_setup():
    """p.26: two sides, boys and girls; each has one covered chicken; the two crouch face to face"""
    clear(); ground(10, 8)
    chicken("hen_", HEN_AT, HEN_YAW, M_GIRL); chicken("rooster_", ROO_AT, ROO_YAW, M_BOY)
    side(GIRLS, M_GIRL, "girl", V(0, 0, 0.4)); side(BOYS, M_BOY, "boy", V(0, 0, 0.4))

def sc_knock():
    """p.27: a boy knocks on the girls' chicken to make it crow «កិកកិកែកឹត», in a disguised voice; up to three times.
    The boys listen hard and guess the girl's name"""
    clear(); ground(10, 8)
    chicken("hen_", HEN_AT, HEN_YAW, M_GIRL); chicken("rooster_", ROO_AT, ROO_YAW, M_BOY)
    top = HEN_AT + V(0.08, 0.10, 0.62)
    at = HEN_AT + V(0.15, 0.78, 0); yaw = -90
    body("knocker_", P(hip=V(0, 0, 0.84), lean=26, hR=bpos(at, yaw, top), eR=V(-0.3, -1, 0.4), hL=V(0.05, 0.24, 0.60), eL=V(-1, 1, -0.3),
         look=bpos(at, yaw, top)), at, yaw, M_BODY, M_BOY)
    side(GIRLS, M_GIRL, "girl", V(0, 0, 0.4))
    side(BOYS[:3], M_BOY, "boy", V(-1, 0, 0.5), overs={0: EAR, 2: EAR})

def sc_reveal():
    """p.27: the boys name a girl, then lift the cover. A right guess wins that chicken for the boys' side; then it is
    the girls' turn to knock on the boys' chicken and guess"""
    clear(); ground(10, 8)
    chicken("hen_", HEN_AT, HEN_YAW, M_GIRL, covered=False); chicken("rooster_", ROO_AT, ROO_YAW, M_BOY)
    at = HEN_AT + V(0.05, 0.85, 0); yaw = -90
    hold = lambda dy: bpos(at, yaw, HEN_AT + V(0.05 + dy, 0.45, 1.45))
    J, _ = body("lifter_", P(hip=V(0, 0, 0.90), lean=-4, hL=hold(0.25), eL=V(-0.6, 1, -0.2), hR=hold(-0.25), eR=V(-0.6, -1, -0.2),
                look=bpos(at, yaw, HEN_AT + V(0, 0, 0.3))), at, yaw, M_BODY, M_BOY)
    # the lifted cloth, hanging from both hands (a simple drape of our own)
    mid = (J["fistL"] + J["fistR"]) / 2
    box("hen_cover_lifted", mid + V(0, 0.10, -0.42), (0.62, 0.025, 0.80), M_SAMPOT, bevel=0.01)
    side(GIRLS, M_GIRL, "girl", V(0, 0, 0.4))
    side(BOYS[:3], M_BOY, "boy", V(-1, 0, 0.4), overs={1: dict(hL=V(0.55, 0.05, 1.30), eL=V(0, 1, -0.4))})

SCENES = dict(setup=sc_setup, knock=sc_knock, reveal=sc_reveal)
CAMS = {k: [("side", V(0.2, -5.6, 1.8), V(0, 0, 0.6), 32), ("high", V(3.4, -4.0, 3.2), V(0, 0, 0.4), 30)] for k in SCENES}

if __name__ == "__main__":
    if WHAT in ("glb", "all"):
        clear(); chicken("hen_", V(0, 0, 0), 0, M_GIRL); export(os.path.join(OUT, "grob_covered.glb"))
        for k, f in SCENES.items():
            f(); export(os.path.join(OUT, "grob_%s.glb" % k))
    if WHAT in ("renders", "all"):
        clear(); ground(4, 4); chicken("hen_", V(0, 0, 0), 0, M_GIRL)
        setup_render(V(1.6, -2.0, 1.2), V(0, 0, 0.3), 40); render(os.path.join(OUT, "r_covered.png"))
        for k, f in SCENES.items():
            f()
            for nm, loc, aim, lens in CAMS[k]:
                setup_render(loc, aim, lens); render(os.path.join(OUT, "r_%s_%s.png" % (k, nm)))
    print("done")
