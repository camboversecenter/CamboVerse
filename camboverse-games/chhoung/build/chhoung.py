"""chhoung.py — ល្បែងឈូង (Chhoung): the knotted cloth ball, the two rows and the key moments.

Source: «ល្បែងប្រជាប្រិយខ្មែរ», Institut Bouddhique 1964, game 2 (book pp.5–9).
Run:  python chhoung.py -- <out_dir> <glb|renders|all>     env: PCT, SPP

World: the men's row stands at x = -GAP/2 facing +x, the women's row at x = +GAP/2 facing -x. Metres, z up.
"""
import sys, os
sys.path.insert(0, os.environ.get("GMLIB", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib")))
from gm import *

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/chhoung"; WHAT = argv[1] if len(argv) > 1 else "all"
os.makedirs(OUT, exist_ok=True)
GAP = 9.0          # p.5: the two rows face each other about 8 or 10 m apart
N = 10             # p.5: 10 or 20 a side, or more
SP = 0.85          # spacing in a row (ours)
M_KR = kroma_mat("kroma_chhoung", 6.0, (0.20, 0.30, 0.55), (0.90, 0.88, 0.82))
M_PATH = mat("throw_path", (0.85, 0.55, 0.15), 0.6)

def chhoung(name="chhoung", at=V(0, 0, 0), yaw=0.0, tilt=0.0):
    """p.5: a kroma or cloth knotted into a firm round ball, with a short tail left on it, «ឈូង»"""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.065, location=(0, 0, 0))
    b = bpy.context.object; b.name = name
    bm = bmesh.new(); bm.from_mesh(b.data)
    for v in bm.verts:   # the folds of a knotted cloth: a lumpy ball
        n = v.co.normalized(); w = 1 + 0.10 * math.sin(5 * n.x + 2) * math.cos(4 * n.y) + 0.06 * math.sin(7 * n.z)
        v.co = v.co * w
    bm.to_mesh(b.data); bm.free(); b.data.materials.append(M_KR); bpy.ops.object.shade_smooth()
    for i, (dy, dz) in enumerate(((0.025, 0.0), (-0.025, 0.01))):   # the short tail: two loose ends
        bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.11, dy, dz))
        t = bpy.context.object; t.name = name + "_tail%d" % i; t.scale = (0.07, 0.022, 0.005)
        t.rotation_euler = (0.3 * (1 - 2 * i), 0.15, 0.25 * (1 - 2 * i)); t.data.materials.append(M_KR); t.parent = b
        bv = t.modifiers.new("bv", "BEVEL"); bv.width = 0.003
    b.location = at; b.rotation_euler = (0, tilt, math.radians(yaw)); return b

def row(pre, side, msh, n=N, skip=(), over=None):
    """side -1: men at x = -GAP/2 facing +x; +1: women at x = +GAP/2 facing -x"""
    yaw = 0.0 if side < 0 else 180.0
    for i in range(n):
        if i in skip: continue
        y = (i - (n - 1) / 2) * SP; at = V(side * GAP / 2, y, 0)
        p = P(look=bpos(at, yaw, V(0, 0, 1.4)))
        if over and i in over: p.update(over[i])
        body("%s%d_" % (pre, i), p, at, yaw, M_BODY, msh)

THROW = dict(hip=V(0.02, 0, 0.90), lean=6, tw=-25, fL=V(0.30, 0.13, 0), fR=V(-0.28, -0.14, 0.02),
             hR=V(0.30, -0.22, 1.85), eR=V(-0.4, -1, 0.3), hL=V(0.45, 0.25, 1.15), eL=V(0, 1, -0.3))
CATCH = dict(hip=V(-0.02, 0, 0.88), lean=-4, fL=V(0.10, 0.15, 0), fR=V(-0.12, -0.15, 0),
             hL=V(0.28, 0.12, 1.72), eL=V(0, 1, -0.3), hR=V(0.28, -0.12, 1.72), eR=V(0, -1, -0.3))

def sc_overview():
    """p.5–6: the men throw the chhoung to the women; the women try to catch it before it falls"""
    clear(); ground(16, 12)
    thr, cat = 4, 6
    row("m", -1, M_SA, over={thr: dict(THROW)}); row("w", +1, M_SB, over={cat: dict(CATCH)})
    a = V(-GAP / 2, (thr - (N - 1) / 2) * SP, 0) + rot_z(0, V(0.30, -0.22, 2.0))
    b = V(GAP / 2, (cat - (N - 1) / 2) * SP, 0) + rot_z(180, V(0.28, 0, 1.78))
    pts = arc_path("path", a, b, 2.4, M_PATH)
    chhoung(at=pts[28])

def sc_throw():
    """p.6: a throw aimed at one player of the other side"""
    clear(); ground(8, 8); at = V(0, 0, 0)
    J, _ = body("thrower_", P(**THROW, look=V(4, 0, 1.8)), at, 0.0, M_BODY, M_SA)
    chhoung(at=J["fistR"] + V(0.02, 0, 0.05), yaw=180)

def sc_catch():
    """p.6: catching it before it touches the ground — if it falls, the throw is «ស្អុយ» and thrown again"""
    clear(); ground(8, 8)
    J, _ = body("catcher_", P(**CATCH, look=V(1, 0, 2.6)), V(0, 0, 0), 0.0, M_BODY, M_SB)
    chhoung(at=(J["fistL"] + J["fistR"]) / 2 + V(0.04, 0, 0.06))

def sc_dance():
    """p.6: the woman who was hit must sing and dance the chhoung back to the men: one carries it in front, one
    follows dancing behind, singing «ប្អូនចាប់ឈូងបាន ឈូងបែកជាបួន…»; the other women answer «ឱណាកែវ…»"""
    clear(); ground(16, 12)
    row("m", -1, M_SA)
    row("w", +1, M_SB, skip=(4, 5))
    at1 = V(0.6, -0.25, 0); y1 = 180.0
    p1 = P(hip=V(0, 0, 0.86), lean=4, fL=V(0.18, 0.12, 0), fR=V(-0.16, -0.12, 0.06), kR=V(1, -0.3, 0.2),
           hR=V(0.36, -0.12, 1.10), eR=V(0, -1, -0.4), hL=V(0.20, 0.38, 1.25), eL=V(0, 1, 0.1), look=V(3, 0, 1.4))
    J1, _ = body("carry_", p1, at1, y1, M_BODY, M_SB)
    chhoung(at=J1["fistR"] + V(0, 0, 0.06))
    at2 = V(1.45, 0.25, 0); y2 = 180.0
    p2 = P(hip=V(0, 0, 0.82), lean=6, tw=12, fL=V(0.14, 0.13, 0.05), fR=V(-0.10, -0.13, 0), kL=V(1, 0.4, 0.3),
           hL=V(0.32, 0.38, 1.38), eL=V(0, 1, -0.2), hR=V(-0.05, -0.45, 1.05), eR=V(-0.4, -1, 0), look=V(3, 0.4, 1.4))
    body("dance_", p2, at2, y2, M_BODY, M_SB)

def sc_prisoner():
    """p.7–8 ឈូងលោះខ្ញុំ: a man hit by the women's throw is taken to their side and kept; he is freed only when the men
    hit a woman in turn. Sometimes the captured one is blindfolded for fun (p.9)."""
    clear(); ground(16, 12)
    row("m", -1, M_SA, skip=(3,)); row("w", +1, M_SB)
    at = V(GAP / 2 - 1.1, 0.0, 0); yaw = 180.0
    body("prisoner_", P(look=V(3, 0, 1.4)), at, yaw, M_BODY, M_SA)
    for k, dy in ((0, -0.55), (1, 0.55)):
        a2 = V(GAP / 2 - 1.3, dy, 0); y2 = 90.0 if dy < 0 else -90.0
        g = bpos(a2, y2, at + V(0, (-0.22 if dy < 0 else 0.22), 1.15))
        body("guard%d_" % k, P(hR=g if dy < 0 else V(0.02, -0.26, 0.70), hL=g if dy > 0 else V(0.02, 0.26, 0.70),
                               look=bpos(a2, y2, at + V(0, 0, 1.5))), a2, y2, M_BODY, M_SB)

SCENES = dict(overview=sc_overview, throw=sc_throw, catch=sc_catch, dance=sc_dance, prisoner=sc_prisoner)
CAMS = dict(
    overview=[("side", V(0, -11.0, 3.4), V(0, 0, 1.4), 30), ("end", V(-8.4, -5.2, 2.2), V(0, 0, 1.2), 32)],
    throw=[("side", V(0.4, -3.6, 1.3), V(0.1, 0, 1.1), 32)],
    catch=[("side", V(0.4, -3.6, 1.3), V(0.1, 0, 1.1), 32)],
    dance=[("near", V(3.0, -4.6, 1.8), V(1.2, 0, 0.9), 30), ("wide", V(0, -11.0, 3.4), V(0, 0, 1.0), 30)],
    prisoner=[("near", V(-0.6, -2.4, 1.7), V(3.4, 0, 1.0), 32)])

if __name__ == "__main__":
    if WHAT in ("glb", "all"):
        clear(); chhoung(); export(os.path.join(OUT, "chhoung_ball.glb"))
        for k, f in SCENES.items():
            f(); export(os.path.join(OUT, "chhoung_%s.glb" % k))
    if WHAT in ("renders", "all"):
        clear(); ground(2, 2); chhoung(at=V(0, 0, 0.065), yaw=30)
        setup_render(V(0.38, -0.30, 0.22), V(-0.02, 0, 0.05), 50); render(os.path.join(OUT, "r_ball.png"))
        for k, f in SCENES.items():
            f()
            for nm, loc, aim, lens in CAMS[k]:
                setup_render(loc, aim, lens); render(os.path.join(OUT, "r_%s_%s.png" % (k, nm)))
    print("done")
