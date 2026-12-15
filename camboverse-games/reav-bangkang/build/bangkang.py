"""bangkang.py — ល្បែងរាវបង្កង (Reav Bangkang): two blindfolded players; one knocks a bamboo tube, one gropes for him.

Source: «ល្បែងប្រជាប្រិយខ្មែរ», Institut Bouddhique 1964, game 16 (book p.64 and the page after it).
Run:  python bangkang.py -- <out_dir> <glb|renders|all>     env: PCT, SPP

World: the two players are in the middle of a ring of onlookers (radius ~3 m, ours). The knocker has gold shorts,
the groper blue; onlookers have the plain shorts. Metres, z up.
"""
import sys, os
sys.path.insert(0, os.environ.get("GMLIB", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib")))
from gm import *

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/bangkang"; WHAT = argv[1] if len(argv) > 1 else "all"
os.makedirs(OUT, exist_ok=True)
M_BAMBOO = mat("bamboo_tube", (0.62, 0.58, 0.30), 0.5)
M_SHELL = mat("coconut_shell", (0.32, 0.20, 0.10), 0.7)
M_BAND = mat("krama_band", (0.75, 0.22, 0.18), 0.8)
RING = 3.0

def blindfold(pre, J):
    """p.64: a krama or a cloth is tied over the eyes so they are fully covered"""
    hz = (J["head"] - J["neck"]).normalized()
    put_seg(cyl(pre + "blindfold", M_BAND), J["head"] + hz * 0.0, J["head"] + hz * 0.055, HEAD_R * 1.02)

def tube(name, a, b):
    """p.64: a piece of bamboo (បំពង់ឫស្សី), closed at the node so it sounds when knocked; ~30 cm (ours)"""
    put_seg(cyl(name, M_BAMBOO), a, b, 0.035)
    d = (b - a).normalized(); put_seg(cyl(name + "_node", M_BAMBOO), b - d * 0.01, b + d * 0.01, 0.040)

def shell(name, at):
    """p.64: or a coconut shell (ត្រឡោកដូង)"""
    o = sphere(name, 1, M_SHELL); o.scale = (0.075, 0.075, 0.055); o.location = at; return o

def onlookers(skip=()):
    """the other children stand round and watch (the picture on p.64)"""
    for i in range(8):
        if i in skip: continue
        a = math.radians(22.5 + 45 * i); at = V(RING * math.cos(a), RING * math.sin(a), 0)
        yaw = math.degrees(a) + 180
        p = P(hL=V(0.18, 0.22, 1.05), eL=V(-1, 1, -0.3), hR=V(0.18, -0.22, 1.05), eR=V(-1, -1, -0.3), look=V(3, 0, 1.0)) if i % 2 \
            else P(look=V(3, 0, 1.2))
        body("W%d_" % i, p, at, yaw, M_BODY)

def knocker_crouch(at, yaw, hit_w):
    """bent down, knocking the tube end on the ground at hit_w"""
    hb = bpos(at, yaw, hit_w + V(0, 0, 0.28))
    p = P(hip=V(-0.05, 0, 0.58), lean=38, fL=V(0.22, 0.17, 0), fR=V(-0.12, -0.16, 0),
          hR=hb, eR=V(-0.4, -1, -0.3), hL=V(0.30, 0.30, 0.62), eL=V(-1, 1, -0.3), look=V(3, 0, 0.6))
    J, _ = body("K_", p, at, yaw, M_BODY, M_SK); blindfold("K_", J)
    tube("K_tube", J["fistR"] + V(0, 0, 0.06), hit_w + V(0, 0, 0.015)); return J

def knocker_sneak(at, yaw):
    """after each knock he slips away fast, so no footstep is heard"""
    p = P(hip=V(0, 0, 0.86), lean=12, fL=V(0.18, 0.11, 0), fR=V(-0.28, -0.12, 0.10),
          hL=V(0.10, 0.36, 0.95), eL=V(-1, 1, 0), hR=V(0.12, -0.30, 0.88), eR=V(-1, -1, -0.2), look=V(3, 0.5, 1.3))
    J, _ = body("K_", p, at, yaw, M_BODY, M_SK); blindfold("K_", J)
    d = rot_z(yaw, V(0.05, 0, -0.30)); tube("K_tube", J["fistR"] + rot_z(yaw, V(0, 0, 0.06)), J["fistR"] + d); return J

def groper(at, yaw, reach_w=None, lunge=False):
    """he listens, then springs to grab where he guesses the sound was"""
    if reach_w is not None:
        hb = bpos(at, yaw, reach_w)
        hl, hr = hb + V(0, 0.09, 0.02), hb + V(0, -0.09, -0.02)
    else:
        hl, hr = V(0.48, 0.24, 1.18), V(0.50, -0.22, 1.12)
    kw = dict(hip=V(0.04, 0, 0.84), lean=18, fL=V(0.40, 0.13, 0), fR=V(-0.22, -0.12, 0.04)) if lunge else \
         dict(hip=V(0, 0, 0.90), lean=6, fL=V(0.10, 0.14, 0), fR=V(-0.06, -0.14, 0))
    p = P(hL=hl, eL=V(-0.5, 1, -0.4), hR=hr, eR=V(-0.5, -1, -0.4), look=V(3, 0, 1.2), **kw)
    J, _ = body("G_", p, at, yaw, M_BODY, M_SB); blindfold("G_", J); return J

def court():
    clear(); ground(10, 10)

# ---------------------------------------------------------------- scenes
def sc_knock():
    """p.64: the knocker knocks the tube once here; the groper turns toward the sound"""
    court(); onlookers()
    hit = V(0.55, 0.40, 0)
    knocker_crouch(V(0.10, 0.55, 0), -20, hit)
    groper(V(-1.0, -0.6, 0), 35)

def sc_grope():
    """p.64: the knocker has slipped away; the groper springs to the spot where he heard the knock"""
    court(); onlookers()
    knocker_sneak(V(1.10, 1.35, 0), 50)
    groper(V(0.05, 0.05, 0), 30, reach_w=V(0.55, 0.40, 0.70), lunge=True)
    shell("knock_mark", V(0.55, 0.40, 0.03)).hide_render = True     # where the sound was (hidden; a marker in the glb)

def sc_catch():
    """p.65: if he catches the knocker, they swap: the groper becomes the knocker"""
    court(); onlookers()
    J = knocker_sneak(V(0.55, 0.15, 0), 20)
    groper(V(-0.30, -0.10, 0), 15, reach_w=J["shoL"] + V(-0.02, 0, 0), lunge=True)

SCENES = dict(knock=sc_knock, grope=sc_grope, catch=sc_catch)
CAMS = dict(knock=[("wide", V(0.6, -4.6, 4.6), V(0, 0.2, 0.4), 30), ("close", V(2.2, -1.8, 1.3), V(0.1, 0.2, 0.6), 35)],
            grope=[("wide", V(0.8, -4.6, 4.6), V(0.4, 0.5, 0.4), 30), ("close", V(0.9, -2.8, 1.4), V(0.55, 0.6, 0.8), 30)],
            catch=[("close", V(1.2, -2.6, 1.4), V(0.1, 0, 1.0), 35)])

if __name__ == "__main__":
    if WHAT in ("glb", "all"):
        clear(); tube("bamboo_tube", V(0, 0, 0.035), V(0.30, 0, 0.035)); shell("coconut_shell", V(0.0, 0.25, 0.055))
        export(os.path.join(OUT, "bangkang_gear.glb"))
        for k, f in SCENES.items():
            f(); export(os.path.join(OUT, "bangkang_%s.glb" % k))
    if WHAT in ("renders", "all"):
        clear(); ground(3, 3); tube("bamboo_tube", V(-0.2, 0, 0.035), V(0.10, 0, 0.035)); shell("coconut_shell", V(0.25, 0.1, 0.055))
        setup_render(V(0.1, -1.1, 0.6), V(0.0, 0, 0.05), 40); render(os.path.join(OUT, "r_gear.png"))
        for k, f in SCENES.items():
            f()
            for nm, loc, aim, lens in CAMS[k]:
                setup_render(loc, aim, lens); render(os.path.join(OUT, "r_%s_%s.png" % (k, nm)))
    print("done")
