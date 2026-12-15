"""aob.py — ល្បែងឱបត្រឡាច ឬ បេះឪឡឹក (Aob Trolach, "hug the gourd", or Beh Ovloek, "pick the watermelon").

Source: «ល្បែងប្រជាប្រិយខ្មែរ», Institut Bouddhique 1964, game 6 (book pp.21–23).
Run:  python aob.py -- <out_dir> <glb|renders|all>     env: PCT, SPP

World: the post stands at the origin; the chain of sitting "gourds" runs from it along -x, facing +x. Metres, z up.
"""
import sys, os
sys.path.insert(0, os.environ.get("GMLIB", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib")))
from gm import *

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/aob"; WHAT = argv[1] if len(argv) > 1 else "all"
os.makedirs(OUT, exist_ok=True)
N = 6          # p.22: "many" players; we show 6 gourds + the owner + the buyer
DX = 0.42      # hip-to-hip spacing in the chain (ours)
HZ = 0.14      # hip height when sitting on the ground

def post():
    """p.22: a tree, a house post, or anything firm enough to hug"""
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.11, depth=2.4, location=(0, 0, 1.2))
    o = bpy.context.object; o.name = "post"; o.data.materials.append(M_WOOD)
    bv = o.modifiers.new("bev", "BEVEL"); bv.width = 0.01; bv.segments = 2
    return o

def hip_x(k): return -DX * (k + 1)

def gourd(k, lean=20, extra=None):
    """p.22: child 1 hugs the post with arms and legs; each next child sits behind, legs over the thighs of the
    one in front, arms round that one's waist"""
    at = V(hip_x(k), 0, 0)
    if k == 0:
        p = dict(hip=V(0, 0, HZ), lean=lean, fL=V(0.40, 0.22, 0.02), fR=V(0.40, -0.22, 0.02),
                 kL=V(0.3, 0.6, 1), kR=V(0.3, -0.6, 1), dL=V(0.4, -0.3, -0.4), dR=V(0.4, 0.3, -0.4),
                 hL=V(0.50, 0.05, 0.48), eL=V(0.2, 1, 0), hR=V(0.50, -0.05, 0.50), eR=V(0.2, -1, 0), look=V(2, 0, 0.6))
    else:
        p = dict(hip=V(0, 0, HZ), lean=lean, fL=V(0.58, 0.27, 0.10), fR=V(0.58, -0.27, 0.10),
                 kL=V(0.3, 0.5, 1), kR=V(0.3, -0.5, 1), dL=V(0.6, 0, -0.5), dR=V(0.6, 0, -0.5),
                 hL=V(DX + 0.13, 0.05, 0.34), eL=V(0, 1, -0.2), hR=V(DX + 0.13, -0.05, 0.36), eR=V(0, -1, -0.2),
                 look=V(2, 0, 0.9))
    if extra: p.update(extra)
    J, _ = body("gourd%d_" % k, P(**p), at, 0.0, M_BODY, M_SB); return J

def chain(n=N, **kw):
    return [gourd(k, **kw) for k in range(n)]

def stand(at, yaw, msh, name, **kw):
    p = P(**kw); return body(name, p, at, yaw, M_BODY, msh)[0]

# ---------------------------------------------------------------- scenes
def sc_chain():
    """p.22: the gourds hug the post and each other; the owner walks up and down beside them; the buyer comes to
    ask the price, as in a real market, and they bargain"""
    clear(); ground(10, 8); post(); chain()
    stand(V(-1.9, 1.25, 0), -10, M_SK, "owner_", hR=V(0.30, -0.25, 1.05), eR=V(-0.3, -1, -0.5), look=V(3, -0.5, 1.5))
    stand(V(-0.9, 1.1, 0), 170, M_SA, "buyer_",
          hR=V(0.32, -0.15, 1.10), eR=V(-0.2, -1, -0.5), hL=V(0.20, 0.22, 0.95), eL=V(-0.4, 1, -0.5), look=V(3, 0, 1.5))

def sc_knock():
    """p.22–23: the buyer knocks on each head in turn, from the post outward, asking «ខ្ចីឬទុំ?» "unripe or ripe?";
    each answers «ខ្ចី» "unripe", until the last, who answers «ទុំ» "ripe" """
    clear(); ground(10, 8); post(); Js = chain()
    k = 3; head = Js[k]["head"] + V(0, 0, HEAD_R + 0.01)
    at = V(hip_x(k) + 0.15, 0.62, 0); yaw = -90
    stand(at, yaw, M_SA, "buyer_", hip=V(0, 0, 0.88), lean=12, hR=bpos(at, yaw, head + V(0, 0.02, 0.02)), eR=V(-0.5, -1, 0.2),
          hL=V(0.05, 0.24, 0.62), eL=V(-1, 1, -0.3), look=bpos(at, yaw, head))
    stand(V(-3.4, 0.9, 0), -20, M_SK, "owner_", look=V(3, 0.8, 1.0))

def sc_pick():
    """p.23: the buyer picks the ripe one at the end, pulling with all his strength while the chain holds tight;
    those picked go on one pile"""
    clear(); ground(10, 8); post()
    n = N - 2
    Js = chain(n, lean=28)
    last = Js[-1]; at = V(hip_x(n - 1) - 0.62, 0, 0); yaw = 0.0
    grab = lambda s: bpos(at, yaw, last["sho" + s] + V(-0.05, 0, -0.10))
    stand(at, yaw, M_SA, "buyer_", hip=V(-0.18, 0, 0.66), lean=-8, fL=V(0.30, 0.20, 0), fR=V(-0.05, -0.18, 0),
          kL=V(1, 0.3, 0.2), kR=V(1, -0.3, 0.2), hL=grab("L"), eL=V(-0.3, 1, -0.6), hR=grab("R"), eR=V(-0.3, -1, -0.6),
          look=bpos(at, yaw, last["head"]))
    # the pile: those already picked (p.23)
    for j, (pos, yw) in enumerate(((V(-2.9, 1.25, 0), -70), (V(-2.4, 1.55, 0), -110))):
        body("picked%d_" % j, P(hip=V(0, 0, HZ), lean=8, fL=V(0.45, 0.14, 0), fR=V(0.45, -0.14, 0), kL=V(0.2, 0.3, 1), kR=V(0.2, -0.3, 1),
             dL=V(0.5, 0, -0.6), dR=V(0.5, 0, -0.6), hL=V(0.40, 0.18, 0.32), eL=V(0, 1, -0.3), hR=V(0.40, -0.18, 0.32), eR=V(0, -1, -0.3),
             look=V(3, 0, 0.6)), pos, yw, M_BODY, M_SB)
    stand(V(-1.2, 1.3, 0), -100, M_SK, "owner_", look=V(3, 1.2, 0.8))

SCENES = dict(chain=sc_chain, knock=sc_knock, pick=sc_pick)
CAMS = dict(
    chain=[("side", V(-1.4, -4.6, 1.8), V(-1.3, 0, 0.5), 30), ("end", V(-5.4, -2.2, 1.6), V(-1.2, 0, 0.4), 30)],
    knock=[("side", V(-1.0, -4.2, 1.6), V(-1.3, 0, 0.6), 32), ("high", V(-4.6, -3.4, 3.0), V(-1.4, 0, 0.3), 30)],
    pick=[("side", V(-1.2, -4.6, 1.7), V(-1.5, 0.3, 0.5), 30), ("end", V(-5.4, -2.0, 1.8), V(-1.6, 0.3, 0.4), 30)])

if __name__ == "__main__":
    if WHAT in ("glb", "all"):
        clear(); post(); chain(); export(os.path.join(OUT, "aob_gourds.glb"))
        for k, f in SCENES.items():
            f(); export(os.path.join(OUT, "aob_%s.glb" % k))
    if WHAT in ("renders", "all"):
        for k, f in SCENES.items():
            f()
            for nm, loc, aim, lens in CAMS[k]:
                setup_render(loc, aim, lens); render(os.path.join(OUT, "r_%s_%s.png" % (k, nm)))
    print("done")
