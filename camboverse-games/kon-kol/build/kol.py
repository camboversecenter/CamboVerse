"""kol.py — ល្បែងកូនគោល (Kon Kol; in some places ល្បែងប្រដំ, Pradam): hooked sticks, the wooden ball, the «កែ» start.

Source: «ល្បែងប្រជាប្រិយខ្មែរ», Institut Bouddhique 1964, game 15 (book pp.60–63).
Run:  python kol.py -- <out_dir> <glb|renders|all>     env: PCT, SPP

World: the field runs along x; the middle line is at x = 0, the two goals at x = ±12. Side A (grey) drives the
ball to +x, side B (blue) to -x (ours). Metres, z up.
"""
import sys, os
sys.path.insert(0, os.environ.get("GMLIB", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib")))
from gm import *

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/kol"; WHAT = argv[1] if len(argv) > 1 else "all"
os.makedirs(OUT, exist_ok=True)
HALF = 12.0                     # half the field length (ours)
M_STICK = mat("bamboo_root_stick", (0.55, 0.42, 0.22), 0.55)
M_BALL = mat("wood_ball", (0.62, 0.50, 0.32), 0.6)

def ember_mat():
    """p.60: at night the ball is set alight so it glows red as it flies"""
    m = bpy.data.materials.get("ember")
    if m: return m
    m = bpy.data.materials.new("ember"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.9, 0.25, 0.05, 1)
    b.inputs["Emission Color"].default_value = (1.0, 0.30, 0.05, 1); b.inputs["Emission Strength"].default_value = 6.0
    return m

def ball(name="kon_kol", at=V(0, 0, 0.05), m=None):
    """p.60: a light round ball of wood, carved and dried in the sun; ~10 cm across (ours)"""
    o = sphere(name, 0.05, m or M_BALL); o.location = at; return o

def stick(name, hands, tip):
    """p.60: a stick (ដំបង / ទំពក់) of bamboo root or similar, as thick as a child's wrist, with a well-bent hook
    at the end. 'hands' is where it is held, 'tip' where the hook is"""
    d = (tip - hands).normalized(); butt = hands - d * 0.12; L = 0.95
    end = butt + d * L
    put_seg(cyl(name + "_shaft", M_STICK), butt, end, 0.017)
    side = d.cross(V(0, 0, 1)); side = side.normalized() if side.length > 1e-3 else V(1, 0, 0)
    pts = [end, end + d * 0.05 + side * 0.04, end + d * 0.05 + side * 0.10, end + d * 0.01 + side * 0.14]
    for i in range(3):
        put_seg(cyl("%s_hook%d" % (name, i), M_STICK), pts[i], pts[i + 1], 0.017)
        sphere("%s_joint%d" % (name, i), 0.017, M_STICK).location = pts[i + 1]

def field():
    clear(); ground(30, 14)
    box("middle_line", V(0, 0, 0.003), (0.06, 10, 0.006), M_LINE)
    for s in (-1, 1): box("goal_%s" % ("B" if s < 0 else "A"), V(s * HALF, 0, 0.003), (0.06, 10, 0.006), M_LINE)

def player(name, at, yaw, msh, hands_w, tip_w, **kw):
    """hands_w and tip_w are world points; both hands on the stick"""
    hb = bpos(at, yaw, hands_w)
    p = P(hL=hb + V(-0.03, 0.03, -0.05), eL=V(-0.3, 1, -0.4), hR=hb + V(0.03, -0.03, 0.05), eR=V(-0.3, -1, -0.4), **kw)
    J, _ = body(name, p, at, yaw, M_BODY, msh)
    stick(name + "stick", (J["fistL"] + J["fistR"]) / 2, tip_w); return J

def mate(name, at, yaw, msh, run=False):
    """a teammate holding his stick down by his side"""
    if run:
        p = P(hip=V(0, 0, 0.88), lean=16, fL=V(0.30, 0.11, 0), fR=V(-0.30, -0.11, 0.18), dR=V(-1, 0, -0.8), kR=V(1, -0.2, -0.4),
              hL=V(-0.25, 0.24, 0.95), eL=V(-1, 1, -0.2), hR=V(0.20, -0.26, 0.85), eR=V(-1, -1, -0.2), look=V(3, 0, 1.2))
    else:
        p = P(hR=V(0.10, -0.28, 0.80), eR=V(-1, -1, -0.2), look=V(3, 0, 1.0))
    J, _ = body(name, p, at, yaw, M_BODY, msh)
    stick(name + "stick", J["fistR"], J["fistR"] + rot_z(yaw, V(0.40, -0.10, -0.75)))

# ---------------------------------------------------------------- scenes
def sc_kae():
    """p.61–62: one from each side stands at the middle line, face to face; the ball is set in the middle of the
    line. They lift their sticks and cross them three times, calling «កែ», right to left and left to right"""
    field(); ball(at=V(0, 0, 0.05))
    cross = V(0, 0, 2.15)
    player("A0_", V(-0.62, 0.05, 0), 0, M_SA, V(-0.30, -0.02, 1.48), cross + V(0, 0.04, 0), look=V(3, 0, 1.8))
    player("B0_", V(0.62, -0.05, 0), 180, M_SB, V(0.30, 0.02, 1.48), cross + V(0, -0.04, 0), look=V(3, 0, 1.8))
    mate("A1_", V(-2.2, -1.3, 0), 10, M_SA); mate("B1_", V(2.2, 1.3, 0), 190, M_SB)

def sc_strike():
    """p.62: after the third «កែ», both strike for the ball from their right to their left, each trying to send it
    toward his own side's goal. Hands are not allowed (a foot is), and no one may stand behind a striker"""
    field(); b = V(0.15, -0.25, 0.05); ball(at=b)
    player("A0_", V(-0.45, 0.25, 0), 0, M_SA, V(-0.12, 0.05, 0.92), b + V(-0.10, 0.04, -0.03), hip=V(0, 0, 0.78), lean=28,
           fL=V(0.22, 0.16, 0), fR=V(-0.16, -0.16, 0), look=V(3, -1, 0))
    player("B0_", V(0.75, -0.55, 0), 180, M_SB, V(0.48, -0.40, 0.95), b + V(0.10, 0.02, -0.03), hip=V(0, 0, 0.80), lean=26,
           fL=V(0.20, 0.16, 0), fR=V(-0.16, -0.16, 0), look=V(3, -0.6, 0))
    mate("A1_", V(-2.6, 1.6, 0), -20, M_SA, run=True); mate("B1_", V(2.8, 1.9, 0), 200, M_SB, run=True)

def sc_drive():
    """p.63: a side wins a round by striking the ball over its own goal line; then they start again with «កែ»"""
    field(); b = V(9.6, 0.6, 0.18); ball(at=b)
    player("A0_", V(8.4, 0.9, 0), -10, M_SA, V(8.85, 0.85, 1.05), V(9.30, 0.80, 0.05), hip=V(0, 0, 0.82), lean=22,
           fL=V(0.24, 0.16, 0), fR=V(-0.20, -0.16, 0.06), look=V(3, -0.4, 0.3))
    mate("B0_", V(7.2, 1.9, 0), 10, M_SB, run=True); mate("A1_", V(6.3, 3.0, 0), 0, M_SA, run=True)
    mate("B1_", V(5.8, 0.4, 0), 15, M_SB, run=True)

SCENES = dict(kae=sc_kae, strike=sc_strike, drive=sc_drive)
CAMS = dict(kae=[("side", V(0.3, -5.6, 1.6), V(0, 0, 1.1), 30), ("high", V(4.0, -4.6, 3.6), V(0, 0, 0.8), 30)],
            strike=[("side", V(0.4, -5.2, 1.4), V(0.1, 0, 0.6), 30), ("high", V(3.6, -4.2, 3.4), V(0.1, 0, 0.5), 30)],
            drive=[("side", V(9.4, -6.2, 2.2), V(9.4, 0.6, 0.6), 30), ("goal", V(13.4, -1.6, 1.5), V(8.6, 0.8, 0.6), 30)])

if __name__ == "__main__":
    if WHAT in ("glb", "all"):
        clear(); stick("stick_A", V(0, -0.15, 1.0), V(0.0, -0.15, 0.05)); stick("stick_B", V(0, 0.15, 1.0), V(0.0, 0.15, 0.05))
        ball("kon_kol_day", V(0.3, 0, 0.05)); ball("kon_kol_night", V(0.5, 0, 0.05), ember_mat())
        export(os.path.join(OUT, "kol_gear.glb"))
        for k, f in SCENES.items():
            f(); export(os.path.join(OUT, "kol_%s.glb" % k))
    if WHAT in ("renders", "all"):
        clear(); ground(3, 3)
        stick("stick_A", V(0.30, -0.25, 0.03), V(-0.55, -0.25, 0.03)); ball("kon_kol_day", V(0.15, 0.0, 0.05))
        ball("kon_kol_night", V(0.35, 0.05, 0.05), ember_mat())
        setup_render(V(0.1, -1.7, 1.1), V(-0.05, -0.05, 0.05), 40); render(os.path.join(OUT, "r_gear.png"))
        for k, f in SCENES.items():
            f()
            for nm, loc, aim, lens in CAMS[k]:
                setup_render(loc, aim, lens); render(os.path.join(OUT, "r_%s_%s.png" % (k, nm)))
    print("done")
