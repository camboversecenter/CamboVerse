"""baykhom.py — ល្បែងបាយខុំ (Bay Khom): a board of 10 holes in two rows, 42 seeds, sowing and capturing.

Source: «ល្បែងប្រជាប្រិយខ្មែរ», Institut Bouddhique 1964, game 18 (book pp.69–72).
Run:  python baykhom.py -- <out_dir> <glb|renders|all>     env: PCT, SPP

World: the board lies along x, centred on the origin. Player A (grey) sits at -y facing +y; player B (blue) at +y
facing -y. Each player's row is the one nearest them; each row's head hole is at that player's right hand. Metres, z up.
"""
import sys, os, random
sys.path.insert(0, os.environ.get("GMLIB", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib")))
from gm import *

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/baykhom"; WHAT = argv[1] if len(argv) > 1 else "all"
os.makedirs(OUT, exist_ok=True)
M_BOARD = mat("board_wood", (0.46, 0.30, 0.17), 0.55)
M_SEED = mat("tamarind_seed", (0.22, 0.12, 0.06), 0.25)
TOP = 0.05; DX = 0.10; ROWY = 0.062; HR = 0.033; HR_HEAD = 0.038

def holes():
    """p.69: 10 holes, 2 rows of 5. The first hole of each row is the head (ក្បាល...); p.70: each player's head hole is
    at his right hand. Returns {(row, i): centre}; row 0 = A (-y), row 1 = B (+y); i = 0 is the head hole"""
    H = {}
    for i in range(5):
        H[(0, i)] = V(2 * DX - i * DX, -ROWY, TOP)       # A faces +y: right hand is +x
        H[(1, i)] = V(-2 * DX + i * DX, ROWY, TOP)       # B faces -y: right hand is -x
    return H

def board(name="bay_khom_board", at=V(0, 0, 0)):
    """p.69: holes dug in the ground, or small bowls, or a plank carved with holes 3–4 cm deep. The whole set is laid
    out in an oval, like a crocodile egg (ពងក្រពើ). Ours: a carved oval plank"""
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=1, depth=1, location=at + V(0, 0, TOP / 2)); o = bpy.context.object
    o.name = name; o.scale = (0.32, 0.155, TOP); o.data.materials.append(M_BOARD)
    for k, c in holes().items():
        r = HR_HEAD if k[1] == 0 else HR
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1, location=at + c + V(0, 0, r * 0.25))
        cut = bpy.context.object; cut.scale = (r, r, r * 0.95); cut.name = "cut_%d_%d" % k; cut.hide_render = True
        m = o.modifiers.new("hole_%d_%d" % k, "BOOLEAN"); m.object = cut; m.operation = "DIFFERENCE"; m.solver = "EXACT"
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
    for c in [x for x in S.objects if x.name.startswith("cut_")]: bpy.data.objects.remove(c)
    for p in o.data.polygons: p.use_smooth = False
    return o

_SEEDS = [0]
def seed(at, rng):
    """p.69: tamarind seeds (most often), shells, wild fruit stones or small pebbles"""
    _SEEDS[0] += 1
    o = sphere("seed_%03d" % _SEEDS[0], 1, M_SEED, 12); o.scale = (0.0080, 0.0060, 0.0035); o.location = at
    o.rotation_euler = (rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), rng.uniform(0, 6.3)); return o

def fill(counts, rng, at=V(0, 0, 0)):
    """counts: {(row, i): n}. Seeds sit in the bottom of the hole, piling up a little"""
    H = holes()
    for k, n in counts.items():
        c = at + H[k] - V(0, 0, (HR_HEAD if k[1] == 0 else HR) * 0.55)
        for j in range(n):
            a = rng.uniform(0, 6.3); r = rng.uniform(0, 0.016) if j < 6 else rng.uniform(0, 0.012)
            seed(c + V(r * math.cos(a), r * math.sin(a), 0.004 + 0.005 * (j // 5)), rng)

def start_counts():
    """p.70: the head holes take 5 seeds each, the others 4 each: 42 in all"""
    return {(r, i): (5 if i == 0 else 4) for r in (0, 1) for i in range(5)}

def player(pre, y, msh, hand=None, other=None, lean=34, look=None):
    """sitting back on the heels, knees on the ground, facing the board (the picture on p.70)"""
    s = -1 if y < 0 else 1; at = V(0, y, 0); yaw = 90 if s < 0 else -90
    kw = dict(hip=V(0, 0, 0.42), fL=V(-0.30, 0.12, 0.05), fR=V(-0.30, -0.12, 0.05), kL=V(1, 0, -0.4), kR=V(1, 0, -0.4))
    hr = bpos(at, yaw, hand) if hand is not None else V(0.22, -0.20, 0.30)
    hl = bpos(at, yaw, other) if other is not None else V(0.30, 0.16, 0.10)
    kw["lean"] = lean
    p = P(hR=hr, eR=V(-0.6, -1, -0.4), hL=hl, eL=V(-0.6, 1, -0.4), look=look or V(3, 0, -1.5), **kw)
    return body(pre, p, at, yaw, M_BODY, msh)[0]

def mat_floor():
    clear(); ground(6, 6); box("mat", V(0, 0, 0.002), (1.6, 1.4, 0.004), M_CLOTH)

# ---------------------------------------------------------------- scenes
def sc_board():
    """p.70: the set-up, 42 seeds"""
    mat_floor(); board(); fill(start_counts(), random.Random(1))

def sc_sow():
    """p.70–71: A lifts the seeds of one of his holes in the right hand and drops them one by one into the holes that
    follow; when the hand is empty, he lifts the seeds of the next hole and goes on"""
    mat_floor(); board(); rng = random.Random(2)
    c = start_counts(); c[(0, 2)] = 0; c[(0, 3)] += 1; c[(0, 4)] += 1
    fill(c, rng)
    H = holes(); over = H[(1, 0)] + V(0.0, 0.0, 0.10)
    seed(H[(1, 0)] + V(0.004, 0.003, 0.045), rng)          # one seed falling into B's head hole
    player("A_", -0.42, M_SA, lean=46, hand=over, other=V(0.18, -0.30, 0.14))
    player("B_", 0.50, M_SB, lean=8, look=V(3, 0, -0.8))

def sc_capture():
    """p.71: the last seed falls, the next hole is empty: A pats the empty hole (កិះ) and takes all the seeds of the
    hole after it, putting them in front of him (ស៊ី, 'eats')"""
    mat_floor(); board(); rng = random.Random(3)
    c = start_counts(); c[(1, 2)] = 0; c[(1, 3)] = 0; c[(1, 1)] = 6; c[(0, 0)] = 0; c[(0, 4)] = 7
    fill(c, rng)
    H = holes()
    for j in range(9):                                     # A's pile in front of him
        a = rng.uniform(0, 6.3); r = rng.uniform(0, 0.035); seed(V(-0.24 + r * math.cos(a), -0.20 + r * math.sin(a), 0.004), rng)
    player("A_", -0.42, M_SA, lean=46, hand=H[(1, 2)] + V(0, 0, 0.025), other=H[(1, 3)] + V(0, 0, 0.05))
    player("B_", 0.50, M_SB, lean=8, look=V(3, 0, -0.8))

def sc_blow():
    """p.71: the loser is the one whose seeds are all eaten. The winner puts 21 seeds in one hole and the loser must
    blow them out (or blow them in from the rim); what is not blown out earns a forfeit"""
    mat_floor(); board(); rng = random.Random(4)
    fill({(0, 2): 21}, rng)
    H = holes()
    body("A_", P(hip=V(0.0, 0, 0.30), lean=98, fL=V(-0.30, 0.12, 0.05), fR=V(-0.30, -0.12, 0.05), kL=V(1, 0, -0.4), kR=V(1, 0, -0.4),
                 hL=V(0.48, 0.24, 0.03), eL=V(-0.4, 1, -0.6), hR=V(0.48, -0.24, 0.03), eR=V(-0.4, -1, -0.6), look=V(3, 0, -2.5)),
         V(0, -0.74, 0), 90, M_BODY, M_SA)
    player("B_", 0.42, M_SB, lean=20, look=V(3, 0, -1.0))

SCENES = dict(board=sc_board, sow=sc_sow, capture=sc_capture, blow=sc_blow)
CAMS = dict(board=[("top", V(0.30, -0.55, 0.85), V(0, 0, 0.04), 40)],
            sow=[("side", V(1.9, -0.9, 0.9), V(0, 0, 0.35), 35), ("close", V(0.50, 0.02, 0.85), V(-0.02, 0.0, 0.05), 45)],
            capture=[("close", V(0.50, -0.05, 0.85), V(-0.04, -0.04, 0.05), 45), ("side", V(-1.9, -0.9, 0.9), V(0, 0, 0.35), 35)],
            blow=[("side", V(1.7, -0.9, 0.7), V(0, -0.15, 0.22), 35)])

if __name__ == "__main__":
    if WHAT in ("glb", "all"):
        clear(); board(); fill(start_counts(), random.Random(1)); export(os.path.join(OUT, "baykhom_board.glb"))
        for k, f in SCENES.items():
            if k == "board": continue
            f(); export(os.path.join(OUT, "baykhom_%s.glb" % k))
    if WHAT in ("renders", "all"):
        for k, f in SCENES.items():
            f()
            for nm, loc, aim, lens in CAMS[k]:
                setup_render(loc, aim, lens); render(os.path.join(OUT, "r_%s_%s.png" % (k, nm)))
    print("done")
