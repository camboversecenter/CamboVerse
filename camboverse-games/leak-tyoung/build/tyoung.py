"""tyoung.py — ល្បែងលាក់ធ្យូង (Leak Tyoung): hide a lump of charcoal in someone's cupped hands; another guesses who.

Source: «ល្បែងប្រជាប្រិយខ្មែរ», Institut Bouddhique 1964, game 20 (book pp.76–78).
Run:  python tyoung.py -- <out_dir> <glb|renders|all>     env: PCT, SPP

World: the two sitters sit side by side at x = 0, legs stretched toward +x, hands cupped on their knees. The hider
(gold) kneels facing them; the guesser (grey) stands at the side. Sitters have blue shorts. Metres, z up.
"""
import sys, os
sys.path.insert(0, os.environ.get("GMLIB", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib")))
from gm import *

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/tyoung"; WHAT = argv[1] if len(argv) > 1 else "all"
os.makedirs(OUT, exist_ok=True)
M_COAL = mat("charcoal", (0.03, 0.03, 0.03), 0.9)
SIT_Y = (0.28, -0.28)

def charcoal(at, name="tyoung"):
    """p.77: a small lump of charcoal, or a pebble; ~3 cm (ours)"""
    o = sphere(name, 1, M_COAL, 10); o.scale = (0.018, 0.013, 0.011); o.rotation_euler = (0.3, 0.2, 0.7); o.location = at; return o

def sitter(name, y, open_hands=False, rise=False):
    """p.76: sitting with both legs stretched out (សណ្ដូកជើង), hands palm-down or cupped on the knees"""
    if rise:      # p.77: the one found with the charcoal gets up to guess next
        p = P(hip=V(-0.05, 0, 0.55), lean=34, fL=V(0.18, 0.13, 0), fR=V(-0.10, -0.15, 0), hL=V(0.30, 0.25, 0.50),
              hR=V(0.30, -0.25, 0.45), look=V(3, 0, 0.6))
        return body(name, p, V(0, y, 0), 0, M_BODY, M_SB)[0]
    hz = 0.24 if not open_hands else 0.27
    p = P(hip=V(0, 0, 0.12), lean=12, fL=V(0.86, 0.12, 0.0), fR=V(0.86, -0.12, 0.0), kL=V(0, 0, 1), kR=V(0, 0, 1),
          hL=V(0.42, 0.11, hz), eL=V(-0.3, 1, -0.2), hR=V(0.42, -0.11, hz), eR=V(-0.3, -1, -0.2), look=V(3, 0, 0.5))
    return body(name, p, V(0, y, 0), 0, M_BODY, M_SB)[0]

def hider(name, at, yaw, hand_w=None, other_w=None, lean=30):
    """kneeling in front of the sitters (the picture on p.76)"""
    hr = bpos(at, yaw, hand_w) if hand_w is not None else V(0.25, -0.18, 0.55)
    hl = bpos(at, yaw, other_w) if other_w is not None else V(0.25, 0.18, 0.55)
    p = P(hip=V(0, 0, 0.42), lean=lean, fL=V(-0.30, 0.12, 0.05), fR=V(-0.30, -0.12, 0.05), kL=V(1, 0, -0.4), kR=V(1, 0, -0.4),
          hR=hr, eR=V(-0.5, -1, -0.4), hL=hl, eL=V(-0.5, 1, -0.4), look=V(3, 0, -0.5))
    return body(name, p, at, yaw, M_BODY, M_SK)[0]

def guesser(name, at, yaw, point_w=None):
    """watches the faces; then says «ធ្យូងនៅលើអ្នកនេះ» (the charcoal is on this one), pointing"""
    kw = dict(hL=V(0.10, 0.22, 0.95), eL=V(-1, 1, -0.2), hR=V(0.08, -0.12, 1.05), eR=V(-1, -1, -0.3), look=V(3, 0, 0.3))
    if point_w is not None:
        kw.update(hR=bpos(at, yaw, point_w), eR=V(-0.5, -1, -0.2), look=bpos(at, yaw, point_w))
    return body(name, P(lean=6, **kw), at, yaw, M_BODY, M_SA)[0]

def knee(y, side):
    return V(0.42, y + side * 0.11, 0.25)

def yard():
    """p.76: in the daytime, in the shade of a tree or in an open place on a cool day"""
    clear(); ground(8, 8); box("mat", V(0.25, 0, 0.002), (1.6, 1.4, 0.004), M_CLOTH)

# ---------------------------------------------------------------- scenes
def sc_set():
    """p.76–77: two sit with legs out, hands cupped on their knees. The hider shows the lump of charcoal"""
    yard()
    for i, y in enumerate(SIT_Y): sitter("S%d_" % i, y)
    J = hider("H_", V(0.55, -0.85, 0), 90, other_w=V(0.70, -0.55, 0.62), hand_w=V(0.62, -0.50, 0.72), lean=8)
    charcoal(J["fistR"] + V(0, 0, 0.035))
    guesser("G_", V(1.45, 0.75, 0), -150)

def sc_hide():
    """p.77: the hider goes to each pair of cupped hands in turn, opening them as if to drop the charcoal, and quickly
    leaves it in one of them; the guesser watches"""
    yard()
    for i, y in enumerate(SIT_Y): sitter("S%d_" % i, y, open_hands=(i == 1))
    k = knee(SIT_Y[1], 1)
    hider("H_", V(0.50, -0.82, 0), 90, hand_w=k + V(0.0, 0, 0.07), other_w=knee(SIT_Y[1], -1) + V(0.0, -0.02, 0.07), lean=36)
    charcoal(k + V(0, 0, 0.01))
    guesser("G_", V(1.45, 0.75, 0), -150)

def sc_guess():
    """p.77: the guesser points: «ធ្យូងនៅលើអ្នកនេះ». If right, he becomes the hider, the one holding the charcoal gets up
    to guess, and the old hider sits in his place. If wrong, the hider hides again"""
    yard()
    for i, y in enumerate(SIT_Y): sitter("S%d_" % i, y)
    charcoal(knee(SIT_Y[1], 1) + V(0, 0, 0.01))
    hider("H_", V(0.55, -0.85, 0), 90, lean=6)
    guesser("G_", V(1.30, 0.55, 0), -150, point_w=V(0.25, -0.28, 0.80))

SCENES = dict(set=sc_set, hide=sc_hide, guess=sc_guess)
CAMS = dict(set=[("wide", V(3.0, -1.1, 1.6), V(0.4, -0.2, 0.45), 35)],
            hide=[("wide", V(3.0, -1.1, 1.6), V(0.4, -0.2, 0.45), 35), ("close", V(1.35, -0.55, 0.95), V(0.42, -0.20, 0.28), 45)],
            guess=[("wide", V(3.0, -1.6, 1.7), V(0.5, 0, 0.55), 35), ("faces", V(2.4, -0.3, 1.0), V(0, 0, 0.55), 40)])

if __name__ == "__main__":
    if WHAT in ("glb", "all"):
        clear(); charcoal(V(0, 0, 0.011)); export(os.path.join(OUT, "tyoung_charcoal.glb"))
        for k, f in SCENES.items():
            f(); export(os.path.join(OUT, "tyoung_%s.glb" % k))
    if WHAT in ("renders", "all"):
        for k, f in SCENES.items():
            f()
            for nm, loc, aim, lens in CAMS[k]:
                setup_render(loc, aim, lens); render(os.path.join(OUT, "r_%s_%s.png" % (k, nm)))
    print("done")
