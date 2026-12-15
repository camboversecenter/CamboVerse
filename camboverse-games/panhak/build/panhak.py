"""panhak.py — ល្បែងគោះពញ្ញាក់ ឬ ទះពញ្ញាក់ (Koh Panhak / Teah Panhak): body-percussion games, sitting on a mat.

Source: «ល្បែងប្រជាប្រិយខ្មែរ», Institut Bouddhique 1964, game 11 (book pp.44–46).
Run:  python panhak.py -- <out_dir> <glb|renders|all>     env: PCT, SPP

World: players sit cross-legged on a mat at the origin. Metres, z up.
"""
import sys, os
sys.path.insert(0, os.environ.get("GMLIB", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib")))
from gm import *

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/panhak"; WHAT = argv[1] if len(argv) > 1 else "all"
os.makedirs(OUT, exist_ok=True)
M_MAT = mat("mat", (0.72, 0.60, 0.38), 0.9)
GAP = 0.95     # hip to hip, two players face to face (ours)

def mat_(c=V(0, 0, 0), sx=1.6, sy=1.2):
    """the book's picture shows a mat on the ground"""
    return box("mat", c + V(0, 0, 0.006), (sx, sy, 0.012), M_MAT)

# cross-legged (ពែនភ្នែន), our pose from the book's picture
SIT = dict(hip=V(0, 0, 0.14), lean=6, fL=V(0.26, -0.10, 0.0), fR=V(0.24, 0.11, 0.03), kL=V(0.4, 1, 0.25), kR=V(0.4, -1, 0.25),
           dL=V(0.3, -1, 0), dR=V(0.3, 1, 0), look=V(3, 0, 0.8))
def sitter(name, at, yaw, msh, **hands):
    p = dict(SIT); p.update(hands); return body(name, P(**p), at, yaw, M_BODY, msh)[0]

def two(l, r, eo=0.4):
    """hand targets (left, right) with elbows a little out"""
    return dict(hL=l, eL=V(-0.2, 1, -eo), hR=r, eR=V(-0.2, -1, -eo))

# the five knocks of គោះពញ្ញាក់ (p.44), our reading of where each lands
KNOCKS = [("hands", two(V(0.30, 0.02, 0.46), V(0.30, -0.02, 0.46))),
          ("cheeks", dict(hL=V(0.14, 0.15, 0.78), eL=V(0.2, 0.6, -1), hR=V(0.14, -0.15, 0.78), eR=V(0.2, -0.6, -1))),
          ("chin", dict(hL=V(0.22, 0.035, 0.66), eL=V(0.2, 0.6, -1), hR=V(0.22, -0.035, 0.64), eR=V(0.2, -0.6, -1))),
          ("belly", two(V(0.15, 0.07, 0.36), V(0.15, -0.07, 0.38))),
          ("thighs", two(V(0.22, 0.20, 0.21), V(0.22, -0.20, 0.21)))]
SALUTE = dict(hL=V(0.30, 0.02, 0.80), eL=V(0.3, 0.5, -1), hR=V(0.30, -0.02, 0.80), eR=V(0.3, -0.5, -1))

# ---------------------------------------------------------------- scenes
def sc_koh_salute():
    """p.44: one player, sitting cross-legged, first raises the joined hands to salute the teacher or the Buddha"""
    clear(); ground(6, 6); mat_(sx=1.2, sy=1.2); sitter("koh_", V(0, 0, 0), 0, M_SA, **SALUTE)

def sc_koh_stages():
    """p.44: the five knocks, in order: 1 the hands, 2 the cheeks, 3 under the chin, 4 the belly, 5 both thighs;
    then back to 1, down and up again, to make the watchers laugh"""
    clear(); ground(10, 6); mat_(sx=5.8, sy=1.2)
    for k, (nm, h) in enumerate(KNOCKS):
        sitter("koh%d_%s_" % (k + 1, nm), V((k - 2) * 1.1, 0, 0), -90, M_SA, **h)

def pair(hA, hB):
    clear(); ground(6, 6); mat_()
    sitter("A_", V(-GAP / 2, 0, 0), 0, M_SA, **hA); sitter("B_", V(GAP / 2, 0, 0), 180, M_SB, **hB)

MID = GAP / 2
def sc_teah_join():
    """p.45: two players sit cross-legged face to face and join all four hands, then draw them back (this is done
    only at the start)"""
    h = two(V(MID - 0.02, 0.07, 0.46), V(MID - 0.02, -0.07, 0.46)); pair(h, h)

def sc_teah_thighs():
    """p.45: each claps their own hands once, then slaps both their own thighs"""
    h = KNOCKS[4][1]; pair(h, h)

def sc_teah_left():
    """p.45: own hands once more, then the two left hands clap together, across"""
    hA = dict(hL=V(MID - 0.01, 0.0, 0.50), eL=V(-0.3, 1, -0.3), hR=V(0.12, -0.20, 0.40), eR=V(-1, -1, -0.3))
    hB = dict(hL=V(MID - 0.01, 0.0, 0.50), eL=V(-0.3, 1, -0.3), hR=V(0.12, -0.20, 0.40), eR=V(-1, -1, -0.3))
    pair(hA, hB)

def sc_teah_right():
    """p.45: own hands once more, then the two right hands clap together. Faster and faster; whoever falls behind
    loses"""
    hA = dict(hR=V(MID - 0.01, 0.0, 0.50), eR=V(-0.3, -1, -0.3), hL=V(0.12, 0.20, 0.40), eL=V(-1, 1, -0.3))
    pair(hA, dict(hA))

SCENES = dict(koh_salute=sc_koh_salute, koh_stages=sc_koh_stages, teah_join=sc_teah_join, teah_thighs=sc_teah_thighs,
              teah_left=sc_teah_left, teah_right=sc_teah_right)
SIDE2 = [("side", V(0.2, -2.6, 1.0), V(0, 0, 0.45), 35), ("three", V(1.9, -1.7, 1.4), V(0, 0, 0.4), 35)]
CAMS = dict(koh_salute=[("front", V(2.2, -0.9, 0.9), V(0, 0, 0.5), 45), ("side", V(0.3, -2.4, 0.9), V(0, 0, 0.5), 45)],
            koh_stages=[("front", V(0, -5.2, 1.3), V(0, 0, 0.45), 35)],
            teah_join=SIDE2, teah_thighs=SIDE2, teah_left=SIDE2, teah_right=SIDE2)

if __name__ == "__main__":
    if WHAT in ("glb", "all"):
        for k, f in SCENES.items():
            f(); export(os.path.join(OUT, "panhak_%s.glb" % k))
    if WHAT in ("renders", "all"):
        for k, f in SCENES.items():
            f()
            for nm, loc, aim, lens in CAMS[k]:
                setup_render(loc, aim, lens); render(os.path.join(OUT, "r_%s_%s.png" % (k, nm)))
    print("done")
