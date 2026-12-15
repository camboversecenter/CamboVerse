"""chab.py — ល្បែងចាប់កូនខ្លែង (Chab Kon Khleng, "the kite catches the chicks"): the small fire, and the key moments.

Source: «ល្បែងប្រជាប្រិយខ្មែរ», Institut Bouddhique 1964, game 3 (book pp.10–14; p.12 is missing from our scan).
Run:  python chab.py -- <out_dir> <glb|renders|all>     env: PCT, SPP

World: the small fire is at the origin. Metres, z up.
"""
import sys, os
sys.path.insert(0, os.environ.get("GMLIB", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib")))
from gm import *

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/chab"; WHAT = argv[1] if len(argv) > 1 else "all"
os.makedirs(OUT, exist_ok=True)

def emit_mat(name, rgb, strength):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Emission Color"].default_value = (*rgb, 1)
    b.inputs["Emission Strength"].default_value = strength; m.diffuse_color = (*rgb, 1); return m
M_FLAME = emit_mat("flame", (1.0, 0.45, 0.08), 6.0)
M_EMBER = emit_mat("ember", (0.9, 0.20, 0.03), 2.0)
M_LOG = mat("log", (0.30, 0.20, 0.12), 0.85)
M_ASH = mat("ash", (0.35, 0.33, 0.31), 1.0)
# the hen (មេមាន់) red-brown, the chicks (កូនមាន់) blue, the kite (ខ្លែង) grey — colour codes
M_HEN = mat("shorts_hen", (0.55, 0.20, 0.12), 0.7)

def fire():
    """p.10–11: they light a small fire («គុក១តូច») from twigs and scraps"""
    o = []
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.30, depth=0.02, location=(0, 0, 0.01))
    a = bpy.context.object; a.name = "fire_ash"; a.data.materials.append(M_ASH); o.append(a)
    for i in range(7):   # sticks leaning together
        ang = math.radians(i * 360 / 7 + 10); base = V(math.cos(ang) * 0.26, math.sin(ang) * 0.26, 0.02)
        top = V(math.cos(ang) * 0.03, math.sin(ang) * 0.03, 0.30)
        s = cyl("fire_stick%d" % i, M_LOG); put_seg(s, base, top, 0.018); o.append(s)
    for i, (r, h, z, sx) in enumerate(((0.13, 0.34, 0.17, 1.0), (0.08, 0.26, 0.30, 0.8), (0.05, 0.18, 0.40, 0.7))):
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=r, radius2=0.0, depth=h, location=(0.01 * i, -0.01 * i, z))
        f = bpy.context.object; f.name = "flame%d" % i; f.data.materials.append(M_FLAME); f.scale = (sx, 1.0, 1.0)
        bpy.ops.object.shade_smooth(); o.append(f)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=0.16, location=(0, 0, 0.04))
    e = bpy.context.object; e.name = "embers"; e.scale = (1, 1, 0.25); e.data.materials.append(M_EMBER); o.append(e)
    return o

def line_of(pre, pts, yaws, hen_pose=None, hen_m=M_HEN, chick_m=M_SH2, extra=None):
    """the hen first, then the chicks; each chick holds the waist of the one in front (p.10–11).
    pts: hip xy for each; yaws: facing. extra: dict index → pose overrides"""
    hips = []
    for i, (xy, yaw) in enumerate(zip(pts, yaws)):
        at = V(xy[0], xy[1], 0)
        if i == 0:
            p = dict(hen_pose or P(look=V(3, 0, 1.3))); m = hen_m
        else:
            fa, fy = V(pts[i - 1][0], pts[i - 1][1], 0), yaws[i - 1]
            hl = bpos(at, yaw, wpos(fa, fy, V(-0.04, 0.17, 0.90)))   # the front one's waist, left and right
            hr = bpos(at, yaw, wpos(fa, fy, V(-0.04, -0.17, 0.90)))
            p = P(hip=V(0, 0, 0.90), lean=10, hL=hl, hR=hr, eL=V(0, 1, -0.6), eR=V(0, -1, -0.6),
                  look=bpos(at, yaw, wpos(fa, fy, V(0, 0, 1.4))))
            m = chick_m
        if extra and i in extra: p.update(extra[i])
        body("%s%d_" % (pre, i), p, at, yaw, M_BODY, m)

def arc(c, r, a0, step, n):
    """n points on a circle (centre c, radius r), starting at angle a0, step degrees apart; facing along the walk"""
    pts, yaws = [], []
    for i in range(n):
        a = math.radians(a0 - i * step); pts.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a)))
        yaws.append(math.degrees(a) + 90)   # counter-clockwise walk
    return pts, yaws

def walk_legs(pose, phase):
    p = dict(pose); s = 0.16 if phase else -0.16
    p["fL"] = V(s, 0.12, 0); p["fR"] = V(-s, -0.12, 0.02); return p

# ---------------------------------------------------------------- scenes
def sc_song():
    """p.10–11: the hen leads her chicks around the fire, singing «ចាប់កូនខ្លែង…»; the kite squats near the fire,
    pretending not to care"""
    clear(); ground(8, 8); fire()
    pts, yaws = arc((0, 0), 1.55, 60, 23, 5)
    hen = P(look=V(3, 0, 1.3), hL=V(0.20, 0.30, 1.0), eL=V(0, 1, -0.4))
    line_of("L", pts, yaws, hen_pose=hen)
    kite = P(hip=V(-0.05, 0, 0.36), lean=20, fL=V(0.22, 0.17, 0), fR=V(0.22, -0.17, 0), kL=V(1, 0.4, 0.5), kR=V(1, -0.4, 0.5),
             hL=V(0.30, 0.14, 0.42), eL=V(0, 1, -0.3), hR=V(0.30, -0.14, 0.42), eR=V(0, -1, -0.3), look=V(2, 0.5, 0.2))
    body("kite_", kite, V(-0.70, -0.05, 0), 0.0, M_BODY, M_SA)

def sc_ask():
    """p.11: the kite walks up to the fire and asks «ជួនៗ សុំភ្លើង!»; the hen answers «រលត់» (it has gone out)"""
    clear(); ground(8, 8); fire()
    pts = [(0.85, 0.0), (1.42, 0.05), (1.98, 0.14), (2.52, 0.28), (3.04, 0.45)]; yaws = [180, 175, 168, 162, 158]
    hen = P(look=V(3, 0, 1.3), hR=V(0.30, -0.26, 1.05), eR=V(0, -1, -0.3))
    line_of("L", pts, yaws, hen_pose=hen)
    kite = P(hip=V(0, 0, 0.90), lean=8, hR=V(0.42, -0.10, 1.10), eR=V(0, -1, -0.5), hL=V(0.30, 0.10, 0.95), eL=V(0, 1, -0.5),
             look=V(1.4, 0, 1.5))
    body("kite_", kite, V(-0.55, 0.0, 0), 0.0, M_BODY, M_SA)

def sc_chase():
    """p.14: the kite runs to catch the last chick; the hen spreads her arms to block; the line swings away"""
    clear(); ground(8, 8); fire()
    pts = [(0.35, 0.65), (0.85, 0.35), (1.32, 0.10), (1.80, 0.0), (2.25, 0.15)]
    yaws = [146, 149, 152, 168, 198]
    hen = P(hip=V(0, 0, 0.84), lean=12, fL=V(0.10, 0.24, 0), fR=V(-0.06, -0.24, 0),
            hL=V(0.20, 0.72, 1.20), eL=V(0, 1, 0.2), hR=V(0.20, -0.72, 1.20), eR=V(0, -1, 0.2), look=V(2, -0.6, 1.4))
    line_of("L", pts, yaws, hen_pose=hen, extra={4: dict(lean=22)})
    tail = V(2.25, 0.15, 0)
    at = V(-0.32, 1.08, 0); yaw = -22
    kite = P(hip=V(0, 0, 0.84), lean=26, fL=V(0.40, 0.14, 0), fR=V(-0.38, -0.14, 0.08), dR=V(-1, 0, -0.6),
             hL=V(0.55, 0.30, 1.10), eL=V(0, 1, -0.2), hR=V(0.42, -0.24, 0.95), eR=V(0, -1, -0.3),
             look=bpos(at, yaw, tail + V(0, 0, 1.2)))
    body("kite_", kite, at, yaw, M_BODY, M_SA)

def sc_caught():
    """p.14: the kite has caught the last chick and takes it out of the line"""
    clear(); ground(8, 8); fire()
    pts = [(0.6, -0.2), (1.12, 0.02), (1.60, 0.30), (2.02, 0.65)]; yaws = [-170, -160, -145, -135]
    hen = P(look=V(2, -1, 1.2), hL=V(0.25, 0.60, 1.05), eL=V(0, 1, 0), hR=V(0.25, -0.60, 1.05), eR=V(0, -1, 0))
    line_of("L", pts, yaws, hen_pose=hen)
    cat = V(2.55, 1.35, 0); cy = -100
    chick = P(hip=V(0, 0, 0.90), lean=-6, look=V(1, 2, 1.3), hL=V(0.10, 0.30, 1.0), hR=V(0.15, -0.30, 1.0))
    body("caught_", chick, cat, cy, M_BODY, M_SH2)
    kat = V(3.20, 0.80, 0); ky = 132
    grab = bpos(kat, ky, wpos(cat, cy, V(0.0, 0.26, 1.05)))
    kite = P(hip=V(0, 0, 0.90), lean=10, hL=grab + V(-0.02, 0.0, 0.0), eL=V(0, 1, -0.4),
             hR=grab + V(-0.06, -0.10, -0.06), eR=V(0, -1, -0.4), look=bpos(kat, ky, cat + V(0, 0, 1.4)))
    body("kite_", kite, kat, ky, M_BODY, M_SA)

SCENES = dict(song=sc_song, ask=sc_ask, chase=sc_chase, caught=sc_caught)
CAMS = dict(
    song=[("high", V(0.0, -4.4, 3.6), V(0, 0.4, 0.4), 28), ("low", V(-3.8, -2.6, 1.3), V(0.2, 0.3, 0.8), 30)],
    ask=[("side", V(1.0, -4.6, 1.6), V(1.0, 0.1, 0.8), 30), ("front", V(2.6, -2.8, 1.7), V(-0.1, 0.0, 0.8), 32)],
    chase=[("high", V(0.9, -3.8, 3.0), V(0.9, 0.5, 0.6), 28), ("low", V(2.4, 3.0, 1.5), V(0.5, 0.6, 0.9), 30)],
    caught=[("high", V(4.8, -2.6, 3.0), V(1.5, 0.6, 0.6), 28), ("low", V(-1.8, -3.6, 1.3), V(1.6, 0.6, 0.9), 30)])

if __name__ == "__main__":
    if WHAT in ("glb", "all"):
        clear(); fire(); export(os.path.join(OUT, "chab_fire.glb"))
        for k, f in SCENES.items():
            f(); export(os.path.join(OUT, "chab_%s.glb" % k))
    if WHAT in ("renders", "all"):
        for k, f in SCENES.items():
            f()
            for nm, loc, aim, lens in CAMS[k]:
                setup_render(loc, aim, lens); render(os.path.join(OUT, "r_%s_%s.png" % (k, nm)))
    print("done")
