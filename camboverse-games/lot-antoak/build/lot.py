"""lot.py — ល្បែងលោតអន្ទាក់ (Lot Antoak, "jump the trap"): the ring of joined hands, the jumpers and the key moments.

Source: «ល្បែងប្រជាប្រិយខ្មែរ», Institut Bouddhique 1964, game 4 (book pp.14–17).
Run:  python lot.py -- <out_dir> <glb|renders|all>     env: PCT, SPP

World: the ring of sitters is centred at the origin. Metres, z up.
"""
import sys, os
sys.path.insert(0, os.environ.get("GMLIB", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib")))
from gm import *

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/lot"; WHAT = argv[1] if len(argv) > 1 else "all"
os.makedirs(OUT, exist_ok=True)
N = 6          # p.14: two equal sides of 4 or 6, or more
R = 1.15       # radius of the sitters (ours)
RH = 0.75      # radius of the joined hands (ours)
HZ = 0.30      # height of the joined hands (ours)

def sit_pos(i):
    a = math.radians(i * 360 / N); return V(R * math.cos(a), R * math.sin(a), 0), math.degrees(a) + 180
def link(j, z=HZ):
    """the joined hands of sitter j and sitter j+1"""
    a = math.radians(j * 360 / N + 180 / N); return V(RH * math.cos(a), RH * math.sin(a), z)
def tang(j):
    a = math.radians(j * 360 / N + 180 / N); return V(-math.sin(a), math.cos(a), 0)   # towards sitter j+1

# sitting on the heels, knees forward, leaning in (ours, from the book's picture)
KNEEL = dict(hip=V(0, 0, 0.33), lean=24, fL=V(-0.05, 0.13, 0), fR=V(-0.05, -0.13, 0),
             kL=V(1, 0.2, -0.3), kR=V(1, -0.2, -0.3), dL=V(-1, 0, -0.15), dR=V(-1, 0, -0.15), look=V(2, 0, 0.2))
def sitters(raise_link=None, rz=0.62, lift_to=None):
    """p.15: one side sits in a ring, spaced so a jumper can pass, holding fingertips with both neighbours: the trap"""
    for i in range(N):
        at, yaw = sit_pos(i)
        jl, jr = (i - 1) % N, i                       # left hand → link with i-1, right hand → link with i+1
        wl = link(jl) + tang(jl) * 0.035; wr = link(jr) - tang(jr) * 0.035
        if raise_link is not None:
            if jl == raise_link: wl = (lift_to or link(jl, rz)) + tang(jl) * 0.035
            if jr == raise_link: wr = (lift_to or link(jr, rz)) - tang(jr) * 0.035
        p = dict(KNEEL, hL=bpos(at, yaw, wl), eL=V(0, 1, -0.6), hR=bpos(at, yaw, wr), eR=V(0, -1, -0.6))
        if raise_link is not None and raise_link in (jl, jr):
            p["look"] = bpos(at, yaw, link(raise_link, 0.8)); p["lean"] = 14
        body("sit%d_" % i, P(**p), at, yaw, M_BODY, M_SB)

def walk(phase=1, **kw):
    s = 1 if phase else -1
    p = P(hip=V(0, 0, 0.90), lean=6, fL=V(0.22 * s, 0.11, 0.0 if s > 0 else 0.10), fR=V(-0.22 * s, -0.11, 0.10 if s > 0 else 0.0),
          dL=None if s > 0 else V(-1, 0, -0.6), dR=V(-1, 0, -0.6) if s > 0 else None,
          hL=V(-0.15 * s, 0.24, 0.62), eL=V(-1, 1, -0.4), hR=V(0.15 * s, -0.24, 0.62), eR=V(-1, -1, -0.4), look=V(-1, 3, 1.1))
    p.update(kw); return p

def jumper_out(ang, r=2.1, phase=1, look_in=True):
    """p.15: the other side stands round the ring, waiting to jump in; they circle it to catch the sitters off guard"""
    a = math.radians(ang); at = V(r * math.cos(a), r * math.sin(a), 0); yaw = ang + 90
    p = walk(phase, look=bpos(at, yaw, V(0, 0, 0.5)) if look_in else V(3, 0, 1.4))
    return at, yaw, p

def mid_air(j, frac, h, name, touch=False):
    """a jumper going over link j: frac 0 = outside, 1 = inside; h = height of the feet"""
    lk = link(j, 0); out = lk.normalized()
    at = lk + out * (0.55 - 1.1 * frac); yaw = math.degrees(math.atan2(-out.y, -out.x))
    p = P(hip=V(0, 0, 0.62 + h), lean=18, fL=V(0.22, 0.12, h + 0.08), fR=V(-0.12, -0.12, h),
          kL=V(1, 0.1, 0.3), kR=V(1, -0.1, 0), dL=V(1, 0, -0.5), dR=V(-0.6, 0, -1),
          hL=V(0.25, 0.42, 1.55 + h * 0.5), eL=V(-0.3, 1, 0), hR=V(0.25, -0.42, 1.55 + h * 0.5), eR=V(-0.3, -1, 0),
          look=V(2, 0, 0.3))
    J, _ = body(name, p, at, yaw, M_BODY, M_SA); return J

def astride(j, name, face_in=True):
    """p.16–17: those who got in stand astride the hands: one foot inside the trap, one outside"""
    lk = link(j, 0); out = lk.normalized()
    at = lk; yaw = math.degrees(math.atan2(-out.y, -out.x)) + (0 if face_in else 180)
    p = P(hip=V(0, 0, 0.84), lean=4, fL=V(0.24, 0.10, 0), fR=V(-0.24, -0.10, 0), dR=V(1, -0.2, 0),
          hL=V(0.05, 0.22, 0.62), eL=V(-1, 1, -0.3), hR=V(0.05, -0.22, 0.62), eR=V(-1, -1, -0.3), look=V(3, 0, 0.6))
    body(name, p, at, yaw, M_BODY, M_SA)

# ---------------------------------------------------------------- scenes
def sc_trap():
    """p.14–15: the sitters make the trap; the jumpers walk round it, waiting for a chance"""
    clear(); ground(10, 10); sitters()
    for k, ang in enumerate((15, 75, 140, 200, 255, 315)):
        at, yaw, p = jumper_out(ang, phase=k % 2); body("jump%d_" % k, p, at, yaw, M_BODY, M_SA)

def sc_jump():
    """p.15–16: a jumper springs over the joined hands into the trap, before the sitters can lift them"""
    clear(); ground(10, 10); sitters()
    mid_air(0, 0.45, 0.45, "jump0_")
    for k, ang in enumerate((120, 180, 240, 345)):
        at, yaw, p = jumper_out(ang, phase=k % 2); body("jump%d_" % (k + 1), p, at, yaw, M_BODY, M_SA)

def sc_astride():
    """p.16–17: those who got in stand astride the trap, one foot in, one out; they must leave by the same gap,
    one at a time"""
    clear(); ground(10, 10); sitters()
    astride(0, "jump0_"); astride(2, "jump1_", face_in=False); astride(4, "jump2_")
    for k, ang in enumerate((90, 210, 330)):
        at, yaw, p = jumper_out(ang, r=2.2, phase=k % 2); body("jump%d_" % (k + 3), p, at, yaw, M_BODY, M_SA)

def sc_touch():
    """p.16: the two sitters lift their joined hands fast and touch the jumper's foot: the jumper loses, and the
    sides change places"""
    clear(); ground(10, 10)
    J = mid_air(0, 0.40, 0.30, "jump0_")
    foot = (J["ankR"] + J["toeR"]) / 2
    sitters(raise_link=0, lift_to=foot - V(0, 0, 0.06))
    for k, ang in enumerate((120, 180, 240, 345)):
        at, yaw, p = jumper_out(ang, phase=k % 2); body("jump%d_" % (k + 1), p, at, yaw, M_BODY, M_SA)

SCENES = dict(trap=sc_trap, jump=sc_jump, astride=sc_astride, touch=sc_touch)
CAMS = dict(
    trap=[("high", V(4.0, -4.0, 3.6), V(0, 0, 0.3), 28), ("low", V(-4.2, -2.0, 1.3), V(0, 0, 0.5), 30)],
    jump=[("side", V(2.9, 1.9, 2.4), V(0.55, 0.32, 0.7), 30), ("high", V(4.0, -4.0, 3.6), V(0, 0, 0.3), 28)],
    astride=[("high", V(4.0, -4.0, 3.6), V(0, 0, 0.3), 28), ("low", V(-3.8, 2.4, 1.4), V(0, 0, 0.5), 30)],
    touch=[("side", V(2.9, 1.9, 2.2), V(0.6, 0.35, 0.6), 32), ("high", V(4.0, -4.0, 3.6), V(0, 0, 0.3), 28)])

if __name__ == "__main__":
    if WHAT in ("glb", "all"):
        clear(); sitters(); export(os.path.join(OUT, "lot_ring.glb"))
        for k, f in SCENES.items():
            f(); export(os.path.join(OUT, "lot_%s.glb" % k))
    if WHAT in ("renders", "all"):
        for k, f in SCENES.items():
            f()
            for nm, loc, aim, lens in CAMS[k]:
                setup_render(loc, aim, lens); render(os.path.join(OUT, "r_%s_%s.png" % (k, nm)))
    print("done")
