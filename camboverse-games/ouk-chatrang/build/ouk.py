"""ouk.py — ល្បែងចត្រង្គ / ល្បែងអុក / ល្បែងឈើត្រង់ (Chatrang, Ouk): Khmer chess. Board, 32 pieces, the start,
the first moves, and a check («អុក»).

Source: «ល្បែងប្រជាប្រិយខ្មែរ», Institut Bouddhique 1964, game 22 (book pp.84–104; pp.88–89 and p.100 are missing
from the scan).
Run:  python ouk.py -- <out_dir> <glb|renders|all>     env: PCT, SPP

World: the board lies on the ground at the origin. The lower side (ivory) sits at -x and plays toward +x; the upper
side (horn) at +x. Files a–h run from +y to -y as the lower player sees them (his left is +y). Metres, z up.
"""
import sys, os
sys.path.insert(0, os.environ.get("GMLIB", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib")))
from gm import *

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/ouk"; WHAT = argv[1] if len(argv) > 1 else "all"
os.makedirs(OUT, exist_ok=True)
M_IVORY = mat("ivory_side", (0.86, 0.80, 0.66), 0.35)
M_HORN = mat("horn_side", (0.13, 0.10, 0.08), 0.30)
M_BWOOD = mat("board_wood", (0.56, 0.40, 0.22), 0.5)
M_GRID = mat("board_lines", (0.18, 0.11, 0.06), 0.6)
SQ = 0.045; BT = 0.03          # square size, board thickness (ours)

def lathe(name, prof, m, seg=40, at=V(0, 0, 0)):
    """a turned piece: p.85 says the pieces are turned on a lathe (គ្រឿងក្រឡឹង), all but the horses, which are carved"""
    bm = bmesh.new(); rings = []
    for r, z in prof:
        if r < 1e-6: rings.append([bm.verts.new((0, 0, z))]); continue
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)])
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1 and len(b) == 1: continue
        if len(a) == 1:
            for k in range(seg): bm.faces.new((a[0], b[k], b[(k + 1) % seg]))
        elif len(b) == 1:
            for k in range(seg): bm.faces.new((a[k], b[0], a[(k + 1) % seg]))
        else:
            for k in range(seg): bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o); o.data.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    o.location = at; return o

# profiles (radius, height) in metres — shapes ours, after the drawings on p.87
PROF = {
    "khon": [(0, 0), (0.017, 0), (0.017, 0.006), (0.012, 0.010), (0.010, 0.018), (0.014, 0.032), (0.015, 0.042), (0.012, 0.051),
             (0.009, 0.055), (0.012, 0.057), (0.009, 0.060), (0.004, 0.071), (0, 0.078)],
    "kol": [(0, 0), (0.015, 0), (0.015, 0.005), (0.011, 0.009), (0.009, 0.015), (0.012, 0.027), (0.012, 0.035), (0.009, 0.042),
            (0.012, 0.044), (0.009, 0.047), (0.004, 0.055), (0, 0.060)],
    "neang": [(0, 0), (0.013, 0), (0.013, 0.005), (0.009, 0.008), (0.008, 0.013), (0.010, 0.022), (0.009, 0.029), (0.006, 0.033),
              (0.003, 0.040), (0, 0.045)],
    "touk": [(0, 0), (0.017, 0), (0.017, 0.004), (0.011, 0.011), (0.005, 0.017), (0, 0.019)],
    "trei": [(0, 0), (0.0145, 0), (0.0150, 0.0030), (0.0135, 0.0065), (0.0060, 0.0072), (0.0050, 0.0090), (0, 0.0092)],
    "base": [(0, 0), (0.016, 0), (0.016, 0.005), (0.011, 0.009), (0.010, 0.012), (0, 0.012)],
}

def horse(name, m, at, face):
    """p.87: a horse's head with mouth, nose, ears, neck and shoulders, carved (the drawing on p.87); face = +1 or -1 (x)"""
    lathe(name + "_base", PROF["base"], m, at=at)
    def bx(n, c, size, tilt):
        o = box(name + n, at + V(c[0] * face, c[1], c[2]), size, m, 0.002); o.rotation_euler = (0, math.radians(tilt * face), 0); return o
    bx("_neck", (0.000, 0, 0.028), (0.016, 0.014, 0.034), -18)
    bx("_head", (0.008, 0, 0.046), (0.030, 0.013, 0.014), 30)
    bx("_muzzle", (0.020, 0, 0.038), (0.012, 0.011, 0.011), 30)
    for s in (-1, 1): bx("_ear%d" % (s > 0), (-0.003, s * 0.004, 0.058), (0.004, 0.003, 0.009), -10)

def piece(kind, side, f, r, flipped=False, name=None):
    """side 0 = lower (ivory), 1 = upper (horn). f = file 0–7 (a–h), r = rank 0–7 (1–8)"""
    m = M_IVORY if side == 0 else M_HORN; at = sq(f, r) + V(0, 0, BT)
    nm = name or "%s_%s_%s%d" % ("lo" if side == 0 else "up", kind, "abcdefgh"[f], r + 1)
    if kind == "seh": horse(nm, m, at, 1 if side == 0 else -1); return
    o = lathe(nm, PROF[kind], m, at=at)
    if flipped:   # p.92: a fish that has been promoted is laid upside down (ផ្កាប់) so it is not mixed up
        o.rotation_euler = (math.pi, 0, 0); o.location = at + V(0, 0, 0.0092)

def sq(f, r):
    return V((r - 3.5) * SQ, (3.5 - f) * SQ, 0)

def board():
    """p.87: a square board of 64 squares (ក្ដារអុក); size not fixed. A plain grid, as in the drawing"""
    box("board", V(0, 0, BT / 2), (8 * SQ + 0.03, 8 * SQ + 0.03, BT), M_BWOOD, 0.004)
    for i in range(9):
        c = (i - 4) * SQ
        box("line_x%d" % i, V(c, 0, BT + 0.0004), (0.0016, 8 * SQ, 0.001), M_GRID)
        box("line_y%d" % i, V(0, c, BT + 0.0004), (8 * SQ, 0.0016, 0.001), M_GRID)

BACK_LO = ["touk", "seh", "kol", "khon", "neang", "kol", "seh", "touk"]   # p.94: ខុន on d1, នាង on e1
BACK_UP = ["touk", "seh", "kol", "neang", "khon", "kol", "seh", "touk"]   # ... and នាង on d8, ខុន on e8

def start_position(skip=()):
    """p.94: the back rank, and the 8 fish (ត្រី) on the third rank of each side"""
    pos = {}
    for f in range(8):
        pos[(f, 0)] = (BACK_LO[f], 0); pos[(f, 2)] = ("trei", 0)
        pos[(f, 7)] = (BACK_UP[f], 1); pos[(f, 5)] = ("trei", 1)
    for k in skip: pos.pop(k, None)
    return pos

def place(pos, flipped=()):
    for (f, r), (k, s) in pos.items(): piece(k, s, f, r, flipped=(f, r) in flipped)

def opening_position():
    """p.93–94: the usual opening: first move two or three fish in front of the king; on their first move the នាង may jump
    one square straight ahead (to the fish rank) and the ខុន may jump like a horse"""
    p = start_position()
    for a, b in (((4, 2), (4, 3)), ((5, 2), (5, 3)), ((4, 0), (4, 2)), ((3, 0), (1, 1)),     # lower: e3-e4, f3-f4, នាង e1-e3, ខុន d1-b2
                 ((2, 5), (2, 4)), ((3, 5), (3, 4)), ((3, 7), (3, 5)), ((4, 7), (6, 6))):   # upper: c6-c5, d6-d5, នាង d8-d6, ខុន e8-g7
        p[b] = p.pop(a)
    return p

def ouk_position():
    """a middle-game check (ours, after the drawings on pp.95–98): the lower ទូក on a6 checks the upper ខុន on f6 along the
    rank — «អុក!». A lower fish that reached the sixth rank has been promoted and lies upside down on h6"""
    p = {(0, 5): ("touk", 0), (5, 5): ("khon", 1), (7, 5): ("trei", 0), (1, 1): ("khon", 0), (6, 3): ("seh", 0), (4, 2): ("neang", 0),
         (3, 2): ("trei", 0), (5, 3): ("trei", 0), (6, 6): ("kol", 1), (7, 7): ("touk", 1), (4, 4): ("trei", 1), (6, 4): ("trei", 1),
         (1, 6): ("seh", 1), (2, 0): ("kol", 0), (7, 2): ("trei", 0)}
    return p, {(7, 5)}

def player(name, x, msh, hand_w=None, point=False):
    """two players kneel face to face across the board (ours; the book has no picture of the players)"""
    at = V(x, 0, 0); yaw = 0 if x < 0 else 180
    kw = dict(hip=V(-0.10, 0, 0.30), lean=22, fL=V(-0.20, 0.12, 0.03), fR=V(-0.20, -0.12, 0.03), kL=V(1, 0, -0.4), kR=V(1, 0, -0.4),
              hL=V(0.20, 0.17, 0.22), eL=V(-0.6, 1, -0.4), hR=V(0.20, -0.17, 0.22), eR=V(-0.6, -1, -0.4), look=V(3, 0, -1.4))
    if hand_w is not None: kw.update(hR=bpos(at, yaw, hand_w), eR=V(-0.4, -1, -0.3), lean=30)
    return body(name, P(**kw), at, yaw, M_BODY, msh)[0]

def floor():
    clear(); ground(6, 6); box("mat", V(0, 0, 0.002), (1.5, 1.2, 0.004), M_CLOTH)

# ---------------------------------------------------------------- scenes
def sc_pieces():
    """p.85–87: the six kinds, both sides: ខុន (king), នាង, គោល, សេះ, ទូក, ត្រី (and a ត្រីបក laid upside down)"""
    clear(); ground(2, 2)
    kinds = ["khon", "neang", "kol", "seh", "touk", "trei"]
    for i, k in enumerate(kinds):
        for s in (0, 1):
            at = V((s - 0.5) * 0.07, (2.5 - i) * 0.05, 0)
            if k == "seh": horse("%s_%s" % ("lo" if s == 0 else "up", k), M_IVORY if s == 0 else M_HORN, at, -1)
            else: lathe("%s_%s" % ("lo" if s == 0 else "up", k), PROF[k], M_IVORY if s == 0 else M_HORN, at=at)
    o = lathe("lo_trei_bak", PROF["trei"], M_IVORY, at=V(0.10, -0.125, 0.0092)); o.rotation_euler = (math.pi, 0, 0)

def sc_start():
    clear(); ground(3, 3); board(); place(start_position())

def sc_opening():
    clear(); ground(3, 3); board(); place(opening_position())

def sc_ouk():
    """p.97: a piece that moves to a square from which it can take the ខុន; the player says «អុក»"""
    floor(); board(); p, fl = ouk_position(); place(p, fl)
    player("A_", -0.46, M_SA, hand_w=sq(0, 5) + V(0, 0, BT + 0.035))
    player("B_", 0.46, M_SB)

SCENES = dict(pieces=sc_pieces, start=sc_start, opening=sc_opening, ouk=sc_ouk)
CAMS = dict(pieces=[("front", V(0.42, -0.30, 0.20), V(0.0, 0.0, 0.03), 45)],
            start=[("low", V(-0.55, -0.42, 0.34), V(0, 0, 0.03), 40), ("top", V(-0.001, 0, 0.95), V(0, 0, 0), 35)],
            opening=[("top", V(-0.001, 0, 0.95), V(0, 0, 0), 35)],
            ouk=[("side", V(0.25, -1.6, 0.95), V(0, 0, 0.25), 35), ("board", V(0.0, -0.55, 0.42), V(0, 0.02, 0.04), 40)])

if __name__ == "__main__":
    if WHAT in ("glb", "all"):
        for k, f in SCENES.items():
            f(); export(os.path.join(OUT, "ouk_%s.glb" % k))
    if WHAT in ("renders", "all"):
        for k, f in SCENES.items():
            f()
            for nm, loc, aim, lens in CAMS[k]:
                setup_render(loc, aim, lens); render(os.path.join(OUT, "r_%s_%s.png" % (k, nm)))
    print("done")
