"""pak.py — ល្បែងប៉ក់ចាប (Pak Chab): hide pebbles, guess the total, toss and catch them on the back of the hand.

Source: «ល្បែងប្រជាប្រិយខ្មែរ», Institut Bouddhique 1964, game 21 (book pp.79–83).
Run:  python pak.py -- <out_dir> <glb|renders|all>     env: PCT, SPP

World: two players kneel face to face along x: player 1 (grey) at -x facing +x, player 2 (blue) at +x facing -x.
Metres, z up.
"""
import sys, os, random
sys.path.insert(0, os.environ.get("GMLIB", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib")))
from gm import *

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/pak"; WHAT = argv[1] if len(argv) > 1 else "all"
os.makedirs(OUT, exist_ok=True)
M_STONE = mat("pebble", (0.50, 0.48, 0.44), 0.7)
GAP = 0.50

def pebble(at, rng, name="pebble"):
    """p.79: small pebbles (គ្រាប់ក្រួស), usually 5 for each player; ~2 cm (ours)"""
    o = sphere(name, 1, M_STONE, 12); s = rng.uniform(0.85, 1.15)
    o.scale = (0.011 * s, 0.009 * s, 0.008 * s); o.rotation_euler = (rng.uniform(0, 3), rng.uniform(0, 3), rng.uniform(0, 3))
    o.location = at; return o

def heap(c, n, rng, r=0.03, z=0.008, pre="pebble"):
    for j in range(n):
        a = rng.uniform(0, 6.3); d = rng.uniform(0, r); pebble(c + V(d * math.cos(a), d * math.sin(a), z), rng, "%s_%d" % (pre, j))

def kneel(name, x, msh, **kw):
    """kneeling, sitting back on the heels (the picture on p.80)"""
    at = V(x, 0, 0); yaw = 0 if x < 0 else 180
    base = dict(hip=V(-0.10, 0, 0.30), lean=12, fL=V(-0.20, 0.12, 0.03), fR=V(-0.20, -0.12, 0.03), kL=V(1, 0, -0.4), kR=V(1, 0, -0.4),
                hL=V(0.22, 0.16, 0.30), eL=V(-0.6, 1, -0.4), hR=V(0.22, -0.16, 0.30), eR=V(-0.6, -1, -0.4), look=V(3, 0, 0.3))
    for k in ("hL", "hR", "look"):
        if k in kw and isinstance(kw[k], tuple): kw[k] = bpos(at, yaw, kw[k][0])     # ("w", world point) → body frame
    base.update(kw); return body(name, P(**base), at, yaw, M_BODY, msh)[0]

W = lambda v: (v,)     # mark a world point for kneel()

def floor():
    """p.79: often cowherd children, under the shade of a tree while their cattle graze"""
    clear(); ground(6, 6)

# ---------------------------------------------------------------- scenes
def sc_hide():
    """p.80, stage 1 – លាក់: each holds his pebbles in one hand, puts both hands behind his back and moves as many as he
    likes into the empty hand; then brings that closed hand to the front"""
    floor(); rng = random.Random(1)
    kneel("P1_", -GAP, M_SA, hL=V(-0.22, 0.12, 0.62), eL=V(0, 1, 0), hR=V(-0.22, -0.12, 0.62), eR=V(0, -1, 0), lean=4)
    J = kneel("P2_", GAP, M_SB, hR=V(0.30, -0.10, 0.48), lean=10, hL=V(-0.20, 0.14, 0.62), eL=V(0, 1, 0))

def sc_guess():
    """p.80–81, stage 2 – ទាយ: each guesses the total in both closed hands; they open them and count. Whoever guessed the
    total right takes all the pebbles. Here: 2 + 3 = 5, player 1 said «៥»"""
    floor(); rng = random.Random(2)
    J1 = kneel("P1_", -GAP, M_SA, hR=V(0.36, -0.06, 0.30), lean=16)
    J2 = kneel("P2_", GAP, M_SB, hR=V(0.36, -0.06, 0.30), lean=16, hL=V(0.30, 0.12, 0.62), eL=V(-0.3, 1, -0.6))
    heap(J1["fistR"] + V(0, 0, 0.018), 2, rng, 0.012, pre="p1_open")
    heap(J2["fistR"] + V(0, 0, 0.018), 3, rng, 0.012, pre="p2_open")

def sc_toss():
    """p.81, stage 3 – ប៉ក់: the player tosses all the pebbles up a little from one palm, gently so they do not scatter,
    turns the hand over and catches them on the back of the hand; then tosses those up again and catches them in the
    palm. The other watches"""
    floor(); rng = random.Random(3)
    J = kneel("P1_", -GAP, M_SA, hR=V(0.34, -0.10, 0.42), eR=V(-0.4, -1, -0.6), lean=18, look=V(0.4, -0.1, 0.9))
    c = J["fistR"]
    for j, h in enumerate((0.14, 0.18, 0.21, 0.24, 0.17, 0.27, 0.20, 0.23, 0.15, 0.19)):
        a = rng.uniform(0, 6.3); d = rng.uniform(0.0, 0.035); pebble(c + V(d * math.cos(a), d * math.sin(a), h), rng, "air_%d" % j)
    kneel("P2_", GAP, M_SB, lean=8, look=V(1.0, 0.1, 0.9))

def sc_catch():
    """p.81–82: pebbles caught on the back of the hand count; if any fall when he turns to catch in the palm, it is
    «ក្អួត» and the turn passes, with all the pebbles, to the other player"""
    floor(); rng = random.Random(4)
    J = kneel("P1_", -GAP, M_SA, hR=V(0.34, -0.10, 0.36), eR=V(-0.4, -1, -0.6), lean=18, look=V(0.4, -0.1, 0.4))
    heap(J["fistR"] + V(0, 0, 0.028), 4, rng, 0.02, pre="on_hand")
    heap(V(-0.05, -0.12, 0.0), 6, rng, 0.06, pre="dropped")
    kneel("P2_", GAP, M_SB, lean=8, look=V(0.9, 0.1, 0.4))

def sc_knock():
    """p.82–83, stage 4 – រកឈ្នះចាញ់: one who owes 10 pebbles has lost one round (១ ទឹកដៃ) and has his knee knocked with
    the knuckles: «ដោះបាយក្ដៅ» hard, or «ដោះបាយត្រជាក់» soft, 10 or 15 times"""
    floor()
    J2 = kneel("P2_", GAP, M_SB, lean=-4, hL=V(0.10, 0.20, 0.55), hR=V(0.10, -0.20, 0.55), look=V(3, 0, 0.9))
    kneel("P1_", -GAP + 0.18, M_SA, lean=42, hR=W(J2["kneeR"] + V(0, 0, 0.07)), eR=V(-0.4, -1, 0.2), look=V(3, -0.3, -0.6))

SCENES = dict(hide=sc_hide, guess=sc_guess, toss=sc_toss, catch=sc_catch, knock=sc_knock)
SIDE = ("side", V(0.2, -2.6, 1.0), V(0, 0, 0.45), 35)
CAMS = dict(hide=[("back", V(-1.9, 1.4, 1.2), V(0.2, 0, 0.45), 35), SIDE],
            guess=[("close", V(0.05, -1.25, 1.0), V(0, 0, 0.30), 50)],
            toss=[SIDE, ("close", V(0.35, -1.20, 0.90), V(-0.16, -0.08, 0.55), 50)],
            catch=[("close", V(0.35, -1.20, 0.90), V(-0.14, -0.08, 0.32), 50), SIDE],
            knock=[SIDE])

if __name__ == "__main__":
    if WHAT in ("glb", "all"):
        clear(); heap(V(0, 0, 0), 5, random.Random(9), 0.03); export(os.path.join(OUT, "pak_pebbles.glb"))
        for k, f in SCENES.items():
            f(); export(os.path.join(OUT, "pak_%s.glb" % k))
    if WHAT in ("renders", "all"):
        for k, f in SCENES.items():
            f()
            for nm, loc, aim, lens in CAMS[k]:
                setup_render(loc, aim, lens); render(os.path.join(OUT, "r_%s_%s.png" % (k, nm)))
    print("done")
