"""bramat.py — ល្បែងបោះប្រមាត់ (Baoh Bramat): a men's boat chases a women's boat and tips it over in the water.

Source: «ល្បែងប្រជាប្រិយខ្មែរ», Institut Bouddhique 1964, game 17 (book pp.66–68).
Run:  python bramat.py -- <out_dir> <glb|renders|all>     env: PCT, SPP

World: the water surface is z = 0 and the boats run along +x. The men's boat has grey shorts, the women's boat blue
(a colour code, not clothing). Metres, z up.
"""
import sys, os
sys.path.insert(0, os.environ.get("GMLIB", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib")))
from gm import *

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/bramat"; WHAT = argv[1] if len(argv) > 1 else "all"
os.makedirs(OUT, exist_ok=True)
M_HULL = mat("dugout_wood", (0.40, 0.28, 0.16), 0.6)
M_PADDLE = mat("paddle_wood", (0.55, 0.42, 0.25), 0.55)
M_WATER = mat("lake_water", (0.33, 0.42, 0.40), 0.12)
N_ROW = 5; GAP = 0.78; L = GAP * N_ROW + 1.6; W = 0.78; FLOOR = -0.16; RIM = 0.20

def hull(name, at=V(0, 0, 0), yaw=0.0, roll=0.0):
    """a long wooden boat, pointed and raised at both ends (the picture on p.66; sizes ours)"""
    bm = bmesh.new(); NX, NA = 28, 10; rings = []
    for i in range(NX + 1):
        t = -1 + 2 * i / NX; x = t * L / 2
        w = W / 2 * max(1 - t * t, 0.0) ** 0.55 + 0.01
        sheer = RIM + 0.28 * t ** 6; keel = -0.26 + 0.30 * t ** 6
        ring = []
        for j in range(NA + 1):
            a = math.pi * j / NA; c = math.cos(a); s = math.sin(a)
            ring.append(bm.verts.new((x, w * c, sheer - (sheer - keel) * s ** 0.8)))
        rings.append(ring)
    for i in range(NX):
        for j in range(NA):
            bm.faces.new((rings[i][j], rings[i + 1][j], rings[i + 1][j + 1], rings[i][j + 1]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o); o.data.materials.append(M_HULL)
    for p in me.polygons: p.use_smooth = True
    m = o.modifiers.new("solid", "SOLIDIFY"); m.thickness = 0.035
    o.rotation_euler = (math.radians(roll), 0, math.radians(yaw)); o.location = at; return o

def water(sx=40, sy=24):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); o = bpy.context.object
    o.name = "water"; o.scale = (sx, sy, 1); o.data.materials.append(M_WATER); return o

def lake():
    """p.67: they play where the water is neck-deep or over the head"""
    clear(); water(); ground(40, 24, at=(0, 0, -1.6))

def paddle(name, top, low):
    """a short paddle (អុំ); the blade goes into the water past the lower hand"""
    d = (low - top).normalized(); end = top + d * 1.35
    put_seg(cyl(name + "_shaft", M_PADDLE), top - d * 0.05, end - d * 0.32, 0.016)
    side = d.cross(V(0, 0, 1)); side = side.normalized() if side.length > 1e-3 else V(1, 0, 0)
    b = box(name + "_blade", end - d * 0.16, (0.11, 0.018, 0.34), M_PADDLE)
    b.rotation_mode = "QUATERNION"; b.rotation_quaternion = V(0, 0, 1).rotation_difference(d)

def rower(name, at, yaw, msh, side, reach=0.0):
    """sitting low in the boat, feet forward, paddling on one side (side +1 = left, -1 = right)"""
    top = V(0.20 + reach * 0.3, side * 0.16, 0.80); low = V(0.34 + reach, side * 0.40, 0.36)
    kw = dict(hL=top, eL=V(-0.6, 1, -0.4), hR=low, eR=V(-0.6, -1, -0.4)) if side < 0 else \
         dict(hR=top, eR=V(-0.6, -1, -0.4), hL=low, eL=V(-0.6, 1, -0.4))
    p = P(hip=V(0, 0, 0.24), lean=14 + reach * 30, fL=V(0.42, 0.12, 0), fR=V(0.42, -0.12, 0), look=V(3, 0, 0.9), **kw)
    J, _ = body(name, p, at, yaw, M_BODY, msh)
    lw = wpos(at, yaw, low); tw = wpos(at, yaw, top)
    paddle(name + "paddle", J["fistL" if side < 0 else "fistR"], J["fistR" if side < 0 else "fistL"])
    return J

def boat(pre, at, yaw, msh, reach=0.0, skip=()):
    hull(pre + "hull", at, yaw)
    for i in range(N_ROW):
        if i in skip: continue
        x = (i - (N_ROW - 1) / 2) * GAP
        rower("%s%d_" % (pre, i), at + rot_z(yaw, V(x, 0, FLOOR)), yaw, msh, 1 if i % 2 else -1, reach)

def swimmer(name, at, yaw, msh, arms_up=False):
    """standing in neck-deep water (the water plane hides what is below)"""
    hl, hr = (V(0.25, 0.30, 1.55), V(0.30, -0.28, 1.45)) if arms_up else (V(0.35, 0.30, 1.28), V(0.35, -0.30, 1.28))
    body(name, P(hL=hl, eL=V(-1, 1, -0.3), hR=hr, eR=V(-1, -1, -0.3), lean=8, look=V(3, 0, 1.6)), at + V(0, 0, -1.30), yaw, M_BODY, msh)

# ---------------------------------------------------------------- scenes
def sc_ask():
    """p.67: the men paddle slowly up to the women's boat and call «បោះប្រមាត់?»; the women answer «បោះក៏បោះ», «ទេ»,
    or nothing"""
    lake(); boat("W", V(1.2, 1.4, 0), 0, M_SB); boat("M", V(-1.6, -1.2, 0), 14, M_SA)

def sc_chase():
    """p.67: whatever the answer, the men shout «ដេញៗ!» and give chase; the women paddle away as hard as they can"""
    lake(); boat("W", V(3.6, 0.6, 0), 4, M_SB, reach=0.22); boat("M", V(-3.4, -0.6, 0), 6, M_SA, reach=0.22)

def sc_tip():
    """p.67: if the men catch up, they jump across, grab the women's boat and pull it over; all end up in the water,
    splashing and playing, until they tire, bail the boat out and start again"""
    lake()
    hull("Whull", V(1.0, 1.15, -0.10), 6, roll=118)
    boat("M", V(-0.2, -0.85, 0), 6, M_SA, skip=(3, 4))
    for i, (x, y, yaw) in enumerate(((-1.4, 2.0, -60), (0.2, 2.2, -100), (1.8, 2.1, -120), (2.9, 0.6, 160), (-0.4, 0.2, 40))):
        swimmer("W%d_" % i, V(x, y, 0), yaw, M_SB, arms_up=i % 2 == 0)
    swimmer("M3_", V(1.5, 0.15, 0), 80, M_SA, arms_up=True)
    p = P(hip=V(0.10, 0, 0.88), lean=34, fL=V(0.20, 0.14, 0.10), fR=V(-0.26, -0.12, 0),
          hL=V(0.55, 0.32, 0.95), eL=V(-1, 1, -0.2), hR=V(0.55, 0.05, 0.95), eR=V(-1, -1, -0.2), look=V(3, 0, 0.6))
    body("M4_", p, V(1.1, -0.60, FLOOR + 0.1), 75, M_BODY, M_SA)

SCENES = dict(ask=sc_ask, chase=sc_chase, tip=sc_tip)
CAMS = dict(ask=[("side", V(0.5, -9.5, 2.6), V(-0.2, 0.2, 0.3), 35), ("high", V(-6.5, -6.0, 5.0), V(0, 0, 0), 30)],
            chase=[("side", V(0.2, -12.0, 3.0), V(0.1, 0, 0.3), 35), ("behind", V(-11.0, -4.5, 3.2), V(0.5, 0, 0.3), 32)],
            tip=[("side", V(0.6, -7.5, 2.2), V(0.6, 0.6, 0.3), 35), ("high", V(5.5, -5.5, 4.4), V(0.6, 0.6, 0.1), 32)])

if __name__ == "__main__":
    if WHAT in ("glb", "all"):
        clear(); hull("boat_hull"); paddle("paddle", V(0, 1.0, 1.2), V(0, 1.0, 0.8))
        export(os.path.join(OUT, "bramat_boat.glb"))
        for k, f in SCENES.items():
            f(); export(os.path.join(OUT, "bramat_%s.glb" % k))
    if WHAT in ("renders", "all"):
        clear(); ground(12, 8); hull("boat_hull", V(0, 0, 0.30)); paddle("paddle", V(-0.7, -0.75, 0.03), V(0.5, -0.75, 0.03))
        setup_render(V(2.5, -5.8, 2.4), V(0, 0.2, 0.3), 35); render(os.path.join(OUT, "r_boat.png"))
        for k, f in SCENES.items():
            f()
            for nm, loc, aim, lens in CAMS[k]:
                setup_render(loc, aim, lens); render(os.path.join(OUT, "r_%s_%s.png" % (k, nm)))
    print("done")
