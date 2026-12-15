"""moan.py — ល្បែងប្រដល់មាន់ (Bradal Moan, "the cockfight game"): people play the birds; no animals.

Source: «ល្បែងប្រជាប្រិយខ្មែរ», Institut Bouddhique 1964, game 7 (book pp.24–25).
Run:  python moan.py -- <out_dir> <glb|renders|all>     env: PCT, SPP

World: the two "birds" meet at the origin along the x axis. Metres, z up.
"""
import sys, os
sys.path.insert(0, os.environ.get("GMLIB", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib")))
from gm import *

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/moan"; WHAT = argv[1] if len(argv) > 1 else "all"
os.makedirs(OUT, exist_ok=True)
M_ROO, M_HEN, M_HAND = M_SA, M_SB, M_SK      # rooster (a man) grey, hen (a woman) blue, the two handlers gold
M_CUP = mat("cup", (0.55, 0.42, 0.25), 0.5)

def cup(at):
    """a small bowl for the drink after the bout (p.25: palm juice or porridge); our own simple shape"""
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.055, depth=0.07, location=at + V(0, 0, 0.035))
    o = bpy.context.object; o.name = "cup"; o.data.materials.append(M_CUP)
    bpy.ops.object.shade_smooth(); return o

def wings(up=0.0, k=1.0, **kw):
    """arms spread like wings, wrists low and back, as in the book's picture"""
    return dict(hL=V(-0.12, 0.66 * k, 1.12 + up), eL=V(-0.3, 0.3, 1), hR=V(-0.12, -0.66 * k, 1.12 + up), eR=V(-0.3, -0.3, 1), **kw)

def bird(name, at, yaw, msh, crouch=0.0, step=0.0, kick=0.0, up=0.0, look=None):
    p = P(hip=V(0, 0, 0.90 - crouch), lean=10 + crouch * 60, fL=V(0.12 + step, 0.13, kick), fR=V(-0.12, -0.13, 0),
          kL=V(1, 0.2, 0.3 if kick else 0), dL=V(1, 0, -0.3) if kick else None,
          **wings(up=up - crouch * 0.8, look=look or V(3, 0, 1.2)))
    return body(name, p, at, yaw, M_BODY, msh)[0]

def handler(name, at, yaw, clap=False, look=None, **kw):
    if clap:
        kw.setdefault("hL", V(0.32, 0.03, 1.22)); kw.setdefault("eL", V(-0.3, 1, -0.6))
        kw.setdefault("hR", V(0.32, -0.03, 1.20)); kw.setdefault("eR", V(-0.3, -1, -0.6))
    return body(name, P(look=look or V(3, 0, 1.4), **kw), at, yaw, M_BODY, M_HAND)[0]

# ---------------------------------------------------------------- scenes
def sc_start():
    """p.24: four players. The rooster (a man) and the hen (a woman) take their places back to back, one facing
    north, one facing south; each handler (a man and a woman) stands by his or her own bird"""
    clear(); ground(10, 8)
    bird("rooster_", V(0.25, 0, 0), 0, M_ROO, crouch=0.12, up=-0.15)
    bird("hen_", V(-0.25, 0, 0), 180, M_HEN, crouch=0.12, up=-0.15)
    handler("handlerA_", V(1.1, 0.9, 0), -110, look=V(2, 0, 1.0))
    handler("handlerB_", V(-1.1, 0.9, 0), -70, look=V(2, 0, 1.0))

def sc_match():
    """p.25: the handlers clap and call «យើងបានគ្នាហើយ» "we are matched"; the birds flap their wings and step in to
    face each other"""
    clear(); ground(10, 8)
    bird("rooster_", V(0.85, 0, 0), 180, M_ROO, step=0.22, up=0.25, look=V(3, 0, 1.3))
    bird("hen_", V(-0.85, 0, 0), 0, M_HEN, step=0.22, up=0.25, look=V(3, 0, 1.3))
    handler("handlerA_", V(1.9, 1.0, 0), -150, clap=True, look=V(3, 0, 1.3))
    handler("handlerB_", V(-1.9, 1.0, 0), -30, clap=True, look=V(3, 0, 1.3))

def sc_spar():
    """p.25: the birds act out the fight, but never touch body or hand; they lift both arms in time with the
    handlers' song, jump into the middle and out again. The boldest, liveliest bird wins"""
    clear(); ground(10, 8)
    bird("rooster_", V(0.48, 0, 0), 180, M_ROO, crouch=0.10, kick=0.30, up=0.45, look=V(3, 0, 0.9))
    bird("hen_", V(-0.50, 0, 0), 0, M_HEN, crouch=0.18, up=0.05, look=V(3, 0, 1.0))
    handler("handlerA_", V(1.7, 1.1, 0), -140, clap=True, look=V(-1, -0.8, 1.2))
    handler("handlerB_", V(-1.7, 1.1, 0), -40, clap=True, look=V(-1, -0.8, 1.2))

def sc_drink():
    """p.25: after a bird wins, the handlers give the birds a drink (palm juice) or porridge, for fun, then set up
    the next bout"""
    clear(); ground(10, 8)
    for nm, at, yaw, msh, hat, hyaw in (("rooster_", V(1.3, 0, 0), 0, M_ROO, V(1.9, 0, 0), 180),
                                       ("hen_", V(-1.3, 0, 0), 180, M_HEN, V(-1.9, 0, 0), 0)):
        body(nm, P(hip=V(0, 0, 0.88), lean=12, hL=V(0.22, 0.22, 1.02), eL=V(-0.5, 1, -0.5), hR=V(0.05, -0.24, 0.66),
             eR=V(-1, -1, -0.3), look=V(1, 0, 1.2)), at, yaw, M_BODY, msh)
        cupw = at + rot_z(yaw, V(0.28, 0.0, 1.32))
        J = handler("h" + nm, hat, hyaw, look=bpos(hat, hyaw, cupw), hR=bpos(hat, hyaw, cupw - V(0, 0, 0.05)),
                    eR=V(-0.3, -1, -0.5))
        cup(J["fistR"] + V(0, 0, 0.0))

SCENES = dict(start=sc_start, match=sc_match, spar=sc_spar, drink=sc_drink)
CAMS = {k: [("side", V(0.3, -6.0, 1.6), V(0, 0.2, 0.95), 30), ("high", V(3.2, -4.4, 3.2), V(0, 0.2, 0.8), 30)] for k in SCENES}

if __name__ == "__main__":
    if WHAT in ("glb", "all"):
        for k, f in SCENES.items():
            f(); export(os.path.join(OUT, "moan_%s.glb" % k))
    if WHAT in ("renders", "all"):
        for k, f in SCENES.items():
            f()
            for nm, loc, aim, lens in CAMS[k]:
                setup_render(loc, aim, lens); render(os.path.join(OUT, "r_%s_%s.png" % (k, nm)))
    print("done")
