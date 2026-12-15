"""kas.py — ល្បែងលាក់កូនកាស (Leak Kon Kas): a floating stick is pushed under the water; whoever spots it first
when it floats up shouts «ញៀច!» and chases the others to twist their ears.

Source: «ល្បែងប្រជាប្រិយខ្មែរ», Institut Bouddhique 1964, game 19 (book pp.73–74).
Run:  python kas.py -- <out_dir> <glb|renders|all>     env: PCT, SPP

World: the water surface is z = WATER (waist to chest deep); the river bed is z = 0. The player who holds or finds
the កូនកាស has gold shorts; the others blue (hidden under the water). Metres, z up.
"""
import sys, os
sys.path.insert(0, os.environ.get("GMLIB", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib")))
from gm import *

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/kas"; WHAT = argv[1] if len(argv) > 1 else "all"
os.makedirs(OUT, exist_ok=True)
M_WATER = mat("river_water", (0.36, 0.42, 0.36), 0.12)
M_STICK = mat("float_stick", (0.62, 0.50, 0.30), 0.6)
WATER = 1.00; R = 1.05; N = 5

def river():
    """p.73: a pond or a river, waist-deep or chest-deep on the players"""
    clear(); ground(20, 20)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, WATER)); o = bpy.context.object
    o.name = "water"; o.scale = (20, 20, 1); o.data.materials.append(M_WATER)

def kon_kas(at, yaw=0.0, name="kon_kas"):
    """p.73: a short piece of light wood or a reed stem that floats (ខ្ទាច់), shown to everyone so no one mistakes it
    for other bits of wood; ~22 cm (ours)"""
    d = rot_z(yaw, V(0.11, 0, 0)); o = cyl(name, M_STICK); put_seg(o, at - d, at + d, 0.014); return o

def ring_pos(i, extra=0.0):
    a = math.radians(90 + 360 * i / N + extra); return V(R * math.cos(a), R * math.sin(a), 0), math.degrees(a) + 180

def stand(name, at, yaw, msh, **kw):
    base = dict(hL=V(0.30, 0.30, 1.10), eL=V(-1, 1, -0.2), hR=V(0.30, -0.30, 1.10), eR=V(-1, -1, -0.2), look=V(3, 0, 1.0))
    base.update(kw); return body(name, P(**base), at, yaw, M_BODY, msh)[0]

# ---------------------------------------------------------------- scenes
def sc_show():
    """p.73: 4–5 players stand in a ring in the water; one holds up the កូនកាស so all can see it, then it is set in
    the middle of the ring (the picture on p.74)"""
    river()
    for i in range(N):
        at, yaw = ring_pos(i)
        if i == 0:
            J = stand("P0_", at, yaw, M_SK, hR=V(0.18, -0.20, 1.95), eR=V(-0.2, -1, 0.4), look=V(1.5, -0.6, 2.2))
            kon_kas(J["fistR"] + V(0, 0, 0.02), yaw + 60)
        else:
            stand("P%d_" % i, at, yaw, M_SB, look=V(0.6, 0, 1.6) if i % 2 else V(3, 0, 1.2))

def sc_sink():
    """p.74: when all is ready, one pushes the កូនកាស under and lets it go; they all churn the water, wait a little,
    then watch for where it floats up and drifts away"""
    river()
    for i in range(N):
        at, yaw = ring_pos(i)
        if i == 0:
            stand("P0_", at + rot_z(yaw, V(0.25, 0, 0)), yaw, M_SK, lean=28, hR=V(0.55, -0.05, 0.78), eR=V(-0.4, -1, -0.2),
                  hL=V(0.50, 0.20, 1.05), look=V(2, 0, 0.6))
        else:
            stand("P%d_" % i, at, yaw, M_SB, lean=10, hL=V(0.45, 0.28, WATER + 0.02), hR=V(0.40, -0.32, WATER + 0.04),
                  look=V(3, 0, 0.9))
    kon_kas(V(0.05, 0.05, 0.50), 30, "kon_kas_under")       # under the water (hidden by the water plane)

def sc_spot():
    """p.74: the one who sees it first grabs it and shouts «ញៀច!» as a signal"""
    river(); fp = V(1.50, -0.90, 0)
    J = stand("P0_", fp, 150, M_SK, lean=6, hR=V(0.15, -0.18, 2.00), eR=V(-0.2, -1, 0.4), look=V(3, 0, 2.0))
    kon_kas(J["fistR"] + V(0, 0, 0.02), 10)
    for i in range(1, N):
        at, yaw = ring_pos(i, 18)
        stand("P%d_" % i, at, math.degrees(math.atan2(fp.y - at.y, fp.x - at.x)), M_SB, look=V(3, 0, 1.6))

def sc_nyiech():
    """p.74: he chases the others to twist their ears (មួលស្លឹកត្រចៀក). Anyone who ducks under the water in time is
    safe and may not be pinched"""
    river()
    vt = V(0.40, 0.10, 0); vy = 200
    Jv = stand("P1_", vt, vy, M_SB, lean=-6, hL=V(0.05, 0.35, 1.60), eL=V(-1, 1, 0.3), look=V(3, 0, 1.4))
    ear = Jv["head"] + left(vy) * 0.10
    ch = V(-0.35, -0.15, 0)
    stand("P0_", ch, math.degrees(math.atan2(ear.y - ch.y, ear.x - ch.x)) + 18, M_SK, lean=10,
          hR=bpos(ch, math.degrees(math.atan2(ear.y - ch.y, ear.x - ch.x)) + 18, ear), eR=V(-0.5, -1, 0),
          hL=V(0.20, 0.32, 1.20), look=V(3, -0.6, 1.5))
    kon_kas(V(-0.25, -0.70, WATER + 0.005), 40)               # dropped, floating
    body("P2_", P(hip=V(0, 0, 0.92), lean=20, hL=V(0.30, 0.25, 0.95), hR=V(0.30, -0.25, 0.95), look=V(3, 0, 0.3)),
         V(1.2, -0.7, -0.62), 160, M_BODY, M_SB)            # ducked under: only the top of the head shows
    stand("P3_", V(-1.3, 0.9, 0), -40, M_SB, lean=-10, look=V(3, 0, 1.8))
    body("P4_", P(hip=V(0, 0, 0.92), lean=25, hL=V(0.35, 0.25, 0.95), hR=V(0.35, -0.25, 0.95), look=V(3, 0, 0.3)),
         V(-0.9, -1.3, -0.60), 60, M_BODY, M_SB)

SCENES = dict(show=sc_show, sink=sc_sink, spot=sc_spot, nyiech=sc_nyiech)
CAMS = dict(show=[("wide", V(0.4, -4.6, 2.5), V(0, 0, 1.4), 35)],
            sink=[("wide", V(3.2, -3.4, 2.8), V(0, 0, 1.2), 35)],
            spot=[("wide", V(-1.2, -4.8, 2.4), V(0.3, -0.2, 1.4), 35)],
            nyiech=[("wide", V(1.0, -4.6, 2.3), V(0, -0.2, 1.4), 35), ("close", V(1.8, -1.6, 1.8), V(0.1, 0, 1.5), 35)])

if __name__ == "__main__":
    if WHAT in ("glb", "all"):
        clear(); kon_kas(V(0, 0, 0.014)); export(os.path.join(OUT, "kas_kon_kas.glb"))
        for k, f in SCENES.items():
            f(); export(os.path.join(OUT, "kas_%s.glb" % k))
    if WHAT in ("renders", "all"):
        for k, f in SCENES.items():
            f()
            for nm, loc, aim, lens in CAMS[k]:
                setup_render(loc, aim, lens); render(os.path.join(OUT, "r_%s_%s.png" % (k, nm)))
    print("done")
