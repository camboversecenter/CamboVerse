"""sdach.py — ល្បែងស្តេចចង់ ឬ ល្បែងអឿវ (Sdach Chang / Aeuv): the king's seat, the play area and the key moments.

Source: «ល្បែងប្រជាប្រិយខ្មែរ», Institut Bouddhique 1964, game 1 (book pp.1–4).
Run:  python sdach.py -- <out_dir> <glb|renders|all>     env: PCT, SPP

World: the king sits at the origin facing +x. Side A (the boys, p.1) waits at y = +GAP facing the king, side B (the
girls) at y = -GAP. Metres, z up.
"""
import sys, os
sys.path.insert(0, os.environ.get("GMLIB", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib")))
from gm import *

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/sdach"; WHAT = argv[1] if len(argv) > 1 else "all"
os.makedirs(OUT, exist_ok=True)
GAP = 2.6          # ours: the book gives no distances
SEAT_H = 0.42

def seat():
    """p.1: the king sits on a chair or on something, with a cushion (ខ្នើយ) — a low wooden stool and a cushion"""
    o = [box("seat_top", V(0, 0, SEAT_H - 0.05), (0.42, 0.42, 0.04), M_WOOD, 0.01)]
    for i, (x, y) in enumerate(((0.17, 0.17), (0.17, -0.17), (-0.17, 0.17), (-0.17, -0.17))):
        o.append(box("seat_leg%d" % i, V(x, y, (SEAT_H - 0.07) / 2), (0.04, 0.04, SEAT_H - 0.07), M_WOOD))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1, location=(0, 0, SEAT_H + 0.02))
    c = bpy.context.object; c.name = "cushion"; c.scale = (0.21, 0.21, 0.05); c.data.materials.append(M_CLOTH)
    bpy.ops.object.shade_smooth(); o.append(c)
    return o

KING_SIT = dict(hip=V(-0.02, 0, SEAT_H + 0.10), lean=4, fL=V(0.40, 0.14, 0), fR=V(0.40, -0.14, 0),
                kL=V(1, 0.1, 0.4), kR=V(1, -0.1, 0.4),
                hL=V(0.36, 0.16, 0.56), eL=V(-0.2, 1, -0.3), hR=V(0.36, -0.16, 0.56), eR=V(-0.2, -1, -0.3),
                look=V(3, 0, 1.0))
def king(pose=None, look=None):
    p = dict(KING_SIT); p.update(pose or {})
    if look is not None: p["look"] = look
    return body("king_", p, V(0, 0, 0), 0.0, M_BODY, M_SK)

def group(pre, side, n=4, skip=(), msh=M_SA):
    """a side waiting in a row, facing the king. side +1: y = +GAP, facing -y"""
    yaw = -90 if side > 0 else 90
    for i in range(n):
        if i in skip: continue
        x = (i - (n - 1) / 2) * 0.62
        body("%s%d_" % (pre, i), P(look=V(3, 0, 1.2)), V(x, side * GAP, 0), yaw, M_BODY, msh)

def king_head():
    J = solve(KING_SIT); return J["head"]

# ---------------------------------------------------------------- scenes
def sc_overview():
    """p.1: the king in the middle, the two sides apart, one girl whispering to the king"""
    clear(); ground(9, 9); seat(); king(look=V(0, -1, 1.25))
    group("A", +1); group("B", -1, skip=(1,), msh=M_SB)
    whisper(at_only=True)

def whisper(at_only=False):
    """p.2: a girl goes to the king and whispers the name of the boy she loves (e.g. «ក»)"""
    if not at_only:
        clear(); ground(5, 5); seat(); king(look=V(0, -1, 1.25))
    kh = king_head(); at = V(0.05, -0.62, 0); yaw = 90
    ear = kh + V(0.0, -0.10, 0.0)                     # the king's right ear (he faces +x, right = -y)
    e = bpos(at, yaw, ear)
    p = P(hip=V(-0.04, 0, 0.88), lean=34, fL=V(0.05, 0.12, 0), fR=V(-0.12, -0.12, 0),
          hR=e + V(-0.10, -0.05, -0.02), eR=V(-0.2, -1, -0.5), hL=V(0.10, 0.20, 0.80), eL=V(0, 1, -0.4), look=e)
    body("whisper_", p, at, yaw, M_BODY, M_SB)

def aeuv():
    """p.2: the named boy comes to the king; the king calls «អឿវ!» — the girl will ride on him"""
    clear(); ground(5, 5); seat()
    king(dict(hR=V(0.18, -0.30, 1.55), eR=V(0, -1, 0.2)), look=V(1, 0.5, 1.3))
    at = V(1.05, 0.30, 0); yaw = 195
    body("boy_", P(look=bpos(at, yaw, V(0, 0, 1.15))), at, yaw, M_BODY, M_SA)
    at2 = V(0.55, -0.70, 0); yaw2 = 120
    body("girl_", P(look=bpos(at2, yaw2, V(1.05, 0.30, 1.4)), hR=V(0.35, -0.20, 1.10), eR=V(0, -1, -0.5)), at2, yaw2, M_BODY, M_SB)

def ride(rider_msh=M_SB, carrier_msh=M_SA, pre="", at=V(0, 0, 0), yaw=0.0):
    """p.2: the girl rides on the boy's back («ដិះ») to his side's place, calling «អឿវ អឿវ», then he puts her down"""
    cp = P(hip=V(0, 0, 0.84), lean=34, fL=V(0.18, 0.13, 0), fR=V(-0.20, -0.13, 0.03),
           hL=V(-0.04, 0.27, 0.80), eL=V(-1, 0.6, 0), hR=V(-0.04, -0.27, 0.80), eR=V(-1, -0.6, 0), look=V(3, 0, 1.0))
    Jc, _ = body(pre + "carrier_", cp, at, yaw, M_BODY, carrier_msh)
    rp = P(hip=V(-0.24, 0, 0.98), lean=40, fL=V(0.04, 0.24, 0.36), fR=V(0.04, -0.24, 0.36), kL=V(1, 0.4, 0), kR=V(1, -0.4, 0),
           dL=V(0.3, 0, -1), dR=V(0.3, 0, -1),
           hL=V(0.34, 0.10, 1.18), eL=V(0, 1, -0.3), hR=V(0.34, -0.10, 1.18), eR=V(0, -1, -0.3), look=V(3, 0, 2.0))
    body(pre + "rider_", rp, at, yaw, M_BODY, rider_msh)

def sc_ride():
    clear(); ground(6, 6); ride(at=V(0, 0, 0), yaw=0)

SCENES = dict(overview=sc_overview, whisper=whisper, aeuv=aeuv, ride=sc_ride)
CAMS = dict(
    overview=[("high", V(6.0, -3.5, 4.2), V(0, 0, 0.3), 26), ("side", V(6.5, 0.4, 1.6), V(0, 0, 0.7), 28)],
    whisper=[("side", V(2.6, -2.2, 1.5), V(0.0, -0.3, 0.9), 34), ("front", V(2.8, 0.9, 1.3), V(0, -0.3, 0.9), 34)],
    aeuv=[("side", V(1.6, 3.4, 1.6), V(0.45, 0, 0.9), 32), ("front", V(-1.8, -2.6, 1.6), V(0.35, 0, 0.9), 32)],
    ride=[("side", V(0.2, -3.6, 1.3), V(0, 0, 0.95), 32), ("front", V(3.0, -1.6, 1.5), V(0, 0, 0.95), 32)])

if __name__ == "__main__":
    if WHAT in ("glb", "all"):
        clear(); seat(); export(os.path.join(OUT, "sdach_seat.glb"))
        for k, f in SCENES.items():
            f(); export(os.path.join(OUT, "sdach_%s.glb" % k))
    if WHAT in ("renders", "all"):
        for k, f in SCENES.items():
            f()
            for nm, loc, aim, lens in CAMS[k]:
                setup_render(loc, aim, lens); render(os.path.join(OUT, "r_%s_%s.png" % (k, nm)))
    print("done")
