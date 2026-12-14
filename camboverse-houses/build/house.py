"""house.py — ផ្ទះរោងឌឿង (Khmer stilt house with a hipped lower roof and a raised gable), built from the measured
survey drawings (ITC group 3, 1:50: plans p95-102, elevations p103-106, sections p107-108, stair p109).
Units: metres. x = east (long axis), y = north, z = up. Ground = 0.

Blender worker: a BUILD script (render_job.py renders). SCENE_ARGS {"views": [...]} — one camera per frame
(timeline markers bind cameras), so one job renders every view. Local: python -I house.py [out.blend]
"""
import bpy, bmesh, math, os, sys, json
from mathutils import Vector, Matrix

A = json.loads(os.environ.get("SCENE_ARGS", "{}"))

# ---------------------------------------------------------------- measured dimensions (survey drawings)
HOUSES = {
    # ITC group 3: ផ្ទះរោងឌឿង (plans p95-102, elevations p103-106, sections p107-108, stair p109)
    "rong-deung": dict(GX=[-4.75, -2.55, 0.0, 2.55, 4.75], GY=[-2.75, 0.0, 2.75], FLOOR=2.10, WALL=2.70, RIDGE=7.15,
                       OX=1.189, OY=0.759, PITCH=0.82, BX=2.50, BY=1.34, PLAT=None, BW=0.20,
                       BIGW=(0.80, 1.10), BIGS=0.45, SMALLW=(0.50, 0.60), SMALLS=0.45, DOOR=(1.00, 2.10),
                       OPEN=[("S", -3.65, "B"), ("S", -1.275, "B"), ("S", 1.275, "B"), ("S", 3.65, "s"),
                             ("N", -3.65, "B"), ("N", -1.275, "B"), ("N", 1.275, "s"), ("N", 3.65, "s"),
                             ("W", -0.62, "D"), ("W", 1.375, "B"), ("E", -0.62, "D"), ("E", 1.375, "s")],
                       STAIRS=[("W", -0.62, 1.20, 2.00)], AWN=dict(z0=1.85, z1=1.15, out=1.90, w=1.9),
                       SPIRE=False, FAN=True, VIEW=dict(cz=3.7, ortho=14.5, k=1.0)),
    # ITC group 4: ផ្ទះរោងឌឿង, Koh Dach, Phnom Penh (grid p125, plan p126, roof p128, elevations p130-133,
    # details p134-135). Levels are from the floor (±0.00): platform -2.65, ground -3.05, eave +2.50, gable base
    # +4.72, ridge +5.96, finial tips +6.95. Roof plan: overhangs 875 (ends) / ~550 (sides), stair run 1450.
    "koh-dach": dict(GX=[-4.8, -2.6, 0.0, 2.6, 4.8], GY=[-2.6, 0.0, 2.6], FLOOR=2.65, WALL=2.75, RIDGE=2.65 + 5.96,
                     OX=0.875, OY=0.55, PITCH=(5.96 - 2.50) / (2.6 + 0.55), BX=2.65, BY=1.20,
                     PLAT=dict(x=7.8, y=4.7, h=0.40), BW=0.165,
                     BIGW=(0.75, 1.10), BIGS=0.86, SMALLW=(0.60, 0.52), SMALLS=1.14, DOOR=(1.00, 2.05),
                     OPEN=[("N", 3.7, "s"), ("N", 1.3, "B"), ("N", -1.3, "B"), ("N", -3.7, "B"),
                           ("S", -3.7, "B"), ("S", -1.3, "B"), ("S", 1.3, "s"), ("S", 3.7, "s"),
                           ("W", -0.68, "D"), ("W", 1.2, "B"), ("E", 0.62, "D")],
                     STAIRS=[("W", -0.68, 1.20, 1.45)], AWN=dict(z0=2.2, z1=1.05, out=2.3, w=1.9),
                     SPIRE=True, FAN=False, VIEW=dict(cz=4.6, ortho=21.5, k=1.3, cx=1.6),
                     # kitchen bay (ផ្ទះបាយ) at the back: survey text p118 gives the whole house as 14 x 6 m with the
                     # kitchen behind, "lower than the other bays"; the back way is a stair on the right (south) side.
                     # Not drawn in the survey: length 14 - 9.6 = 4.4 m (2 bays of 2.2), floor 0.5 m lower (two
                     # steps), a lower tiled gable roof under the main eave: these sizes are estimates.
                     KITCHEN=dict(bays=[2.2, 2.2], drop=0.50, ridge=5.05, eave=4.00, oy=0.50, oend=0.55,
                                  door_x=1.2, win=[("N", 1.1), ("E", 0.0)], stair_run=1.9)),
    # ITC group 2: ផ្ទះរោងឌឿង, Koh Dach, Phnom Penh (grid p65, plan p66, roof plan p68, sections p69-70, elevations
    # p71-74, stair p77). Levels from the floor: ground -2.30 (concrete pedestals 330 high), plate +2.27, ridge +4.91.
    # Grid 2150 / 2850 / 2850 / 2150 x 2700 / 2700 (the plan's last bay reads 2100; its 9950 total gives 2150 for
    # symmetric ends). Roof plan: overhangs 1096 (ends) / 745 (sides). Raised gable at x = +-3.43 (side elevation),
    # base half-width 1.2 (end elevation). An open entry porch (រានហាល) fills the south-west bay: a balustrade
    # outside, a double door east into the hall and a single door north into the room; the stair (8 steps, 1180 clear,
    # 2435 long, rising 1850) climbs onto it from a concrete landing.
    "koh-dach-2": dict(GX=[-4.975, -2.825, 0.025, 2.875, 4.975], GY=[-2.7, 0.0, 2.7], FLOOR=2.30, WALL=2.27,
                       RIDGE=2.30 + 4.91, OX=1.096, OY=0.745, PITCH=(4.91 - 2.10) / (2.7 + 0.745), BX=3.43, BY=1.20,
                       PLAT=None, BW=0.20, PED=dict(s=0.30, h=0.33, base=0.50),
                       BIGW=(0.75, 1.10), BIGS=0.72, SMALLW=(0.75, 1.10), SMALLS=0.72, DOOR=(0.90, 2.00),
                       DDOOR=(1.30, 2.00),
                       OPEN=[("N", -3.9, "B"), ("N", -1.4, "B"), ("N", 1.45, "B"), ("N", 3.925, "B"),
                             ("S", -1.4, "B"), ("S", 1.45, "B"), ("S", 3.925, "B"),
                             ("W", 1.36, "B"), ("E", -1.35, "DD"),
                             ("PX", -1.36, "DD"), ("PY", -3.92, "D")],
                       PORCH=dict(x0=-4.975, x1=-2.825, y0=-2.7, y1=0.0, rail=0.75),
                       STAIRS=[("W", -1.92, 1.18, 1.95, dict(base=0.45, steps=8, pad=(1.07, 1.85)))], AWN=None,
                       SPIRE=False, FAN=False, VIEW=dict(cz=3.9, ortho=15.5, k=1.0)),
    # ផ្ទះរោងដោល: NOT from a measured survey. The form follows the Norton report's photo and its two scale models
    # (p5-6): a steep gable roof along the house, ending at the west in a lower hipped skirt (ដោល) with a small raised
    # gable, at the east in a plain full gable; two stairs straight out from the front (south) wall. Every size is an
    # estimate, taken from the three measured houses (grid, floor, walls, boards, windows) and the photo (pitch ~46°).
    "rong-daol": dict(GX=[-4.8, -2.4, 0.0, 2.4, 4.8], GY=[-2.7, 0.0, 2.7], FLOOR=2.30, WALL=2.40,
                      RIDGE=2.30 + 2.40 - 0.30 + 1.05 * 3.40, OX=0.90, OY=0.70, PITCH=1.05, BX=3.30, BY=1.00,
                      PLAT=None, BW=0.20, PED=dict(s=0.30, h=0.30, base=0.50),
                      BIGW=(0.75, 1.05), BIGS=0.70, SMALLW=(0.55, 0.60), SMALLS=1.00, DOOR=(0.95, 2.00),
                      OPEN=[("S", -3.6, "D"), ("S", -1.2, "B"), ("S", 1.2, "B"), ("S", 3.6, "D"),
                            ("N", -3.6, "B"), ("N", -1.2, "B"), ("N", 1.2, "B"), ("N", 3.6, "B"),
                            ("W", 1.35, "B"), ("W", -1.35, "B"), ("E", 0.0, "s")],
                      STAIRS=[("S", -3.6, 1.0, 2.0), ("S", 3.6, 1.0, 2.0)], AWN=None,
                      GABLE_E=dict(over=0.60),
                      SPIRE=False, FAN=False, VIEW=dict(cz=4.1, ortho=16.0, k=1.1)),
    # ផ្ទះប៉ិត: NOT from a measured survey. The form follows the Norton report's photo and text (p10-11): a roof that
    # slopes down on all four sides, with no gable (ហោ), finials on the ends of a short ridge; one stair up the middle
    # of the front wall to the door, a louvred window either side. Sizes are estimates from the measured houses;
    # the low pitch (about 29°) is read off the photo; the four slopes are equal.
    "pet": dict(GX=[-4.8, -2.4, 0.0, 2.4, 4.8], GY=[-2.7, 0.0, 2.7], FLOOR=2.10, WALL=2.40,
                RIDGE=2.10 + 2.40 - 0.25 + 0.55 * 3.50, OX=0.80, OY=0.80, PITCH=0.55, BX=5.60 - 3.50, BY=0.0,
                PLAT=None, BW=0.20, PED=dict(s=0.30, h=0.30, base=0.50),
                BIGW=(0.75, 1.05), BIGS=0.70, SMALLW=(0.55, 0.60), SMALLS=1.00, DOOR=(1.00, 2.00),
                OPEN=[("S", -2.9, "B"), ("S", 0.0, "D"), ("S", 2.9, "B"),
                      ("N", -3.6, "B"), ("N", -1.2, "B"), ("N", 1.2, "B"), ("N", 3.6, "B"),
                      ("W", 0.0, "B"), ("E", 0.0, "B")],
                STAIRS=[("S", 0.0, 1.0, 1.9)], AWN=None, PIT=True,
                SPIRE=False, FAN=False, VIEW=dict(cz=3.4, ortho=14.5, k=0.95)),
    # ផ្ទះកឹង: NOT from a measured survey. The form follows the Norton report's photo (p10) and text (p9): a roof in two
    # tiers, a low hipped skirt all round (like a ផ្ទះប៉ិត) and above it, past a short boarded band, a steep gable
    # roof whose eaves lap over the skirt; plain gable faces with a sunburst of battens; tall louvred windows. Sizes
    # are estimates from the measured houses; the pitches (about 22° and 45°) are read off the photo.
    "keng": dict(GX=[-4.8, -2.4, 0.0, 2.4, 4.8], GY=[-2.7, 0.0, 2.7], FLOOR=2.30, WALL=2.60,
                 RIDGE=2.30 + 2.60 - 0.15 + 0.40 * 3.60, OX=0.90, OY=0.90, PITCH=0.40, BX=1.0, BY=0.0,
                 PLAT=None, BW=0.20, PED=dict(s=0.30, h=0.30, base=0.50),
                 BIGW=(0.80, 1.40), BIGS=0.55, SMALLW=(0.55, 0.60), SMALLS=1.00, DOOR=(1.00, 2.05),
                 OPEN=[("S", -3.6, "D"), ("S", -1.2, "B"), ("S", 1.2, "B"), ("S", 3.6, "B"),
                       ("N", -3.6, "B"), ("N", -1.2, "B"), ("N", 1.2, "B"), ("N", 3.6, "B"),
                       ("W", 1.35, "B"), ("W", -1.35, "B"), ("E", 1.35, "B"), ("E", -1.35, "B")],
                 STAIRS=[("S", -3.6, 1.0, 2.0)], AWN=None,
                 KENG=dict(kx=4.1, ky=2.0, p1=0.40, p2=1.0, band=0.35, ou=0.40, og=0.35),
                 SPIRE=False, FAN=False, VIEW=dict(cz=3.9, ortho=15.0, k=1.0)),
    # ផ្ទះរោង (later also called ផ្ទះកន្តាំង): NOT from a measured survey. The Norton report (p8-9) describes it as the
    # common, cheap house with a plain two-slope roof, and shows a photo (p9). Plain board gables at both ends.
    # Sizes are estimates, a little smaller than the measured houses; the pitch (about 31°) is read off the photo.
    "rong": dict(GX=[-4.4, -2.2, 0.0, 2.2, 4.4], GY=[-2.4, 0.0, 2.4], FLOOR=2.00, WALL=2.30,
                 RIDGE=2.00 + 2.30 - 0.20 + 0.60 * 3.20, OX=0.50, OY=0.80, PITCH=0.60, BX=1.0, BY=0.0,
                 PLAT=None, BW=0.20, PED=dict(s=0.28, h=0.25, base=0.45),
                 BIGW=(0.75, 1.00), BIGS=0.70, SMALLW=(0.55, 0.60), SMALLS=1.00, DOOR=(0.95, 1.95),
                 OPEN=[("S", -3.3, "D"), ("S", -1.1, "B"), ("S", 1.1, "B"), ("S", 3.3, "B"),
                       ("N", -3.3, "B"), ("N", -1.1, "B"), ("N", 1.1, "B"), ("N", 3.3, "B"),
                       ("W", 0.0, "B"), ("E", 0.0, "B")],
                 STAIRS=[("S", -3.3, 0.95, 1.8)], AWN=None, GABLE_E=dict(over=0.50, both=True),
                 SPIRE=False, FAN=False, VIEW=dict(cz=3.3, ortho=13.5, k=0.9)),
    # ផ្ទះខ្មែរ: NOT from a measured survey or a photo. The Norton report (p4) describes the basic Khmer house: two
    # roof slopes meeting very steeply, built as a single unit standing alone (as in temple paintings of the early
    # 20th century), or joined in pairs or rows. This is the single unit. Every size is an estimate: a small
    # three-bay house; the steep pitch (about 54°, 1.4) follows the description.
    "khmer": dict(GX=[-3.3, -1.1, 1.1, 3.3], GY=[-2.2, 0.0, 2.2], FLOOR=2.00, WALL=2.00,
                  RIDGE=2.00 + 2.00 - 0.15 + 1.40 * 2.90, OX=0.50, OY=0.70, PITCH=1.40, BX=1.0, BY=0.0,
                  PLAT=None, BW=0.20, PED=dict(s=0.28, h=0.25, base=0.45),
                  BIGW=(0.70, 0.95), BIGS=0.65, SMALLW=(0.55, 0.60), SMALLS=1.00, DOOR=(0.90, 1.85),
                  OPEN=[("S", 0.0, "D"), ("S", -2.2, "B"), ("S", 2.2, "B"),
                        ("N", -2.2, "B"), ("N", 0.0, "B"), ("N", 2.2, "B"), ("W", 0.0, "B"), ("E", 0.0, "B")],
                  STAIRS=[("S", 0.0, 0.90, 1.8)], AWN=None, GABLE_E=dict(over=0.45, both=True),
                  SPIRE=False, FAN=False, VIEW=dict(cz=3.9, ortho=12.5, k=1.1)),
}
HN = A.get("house") or os.environ.get("HOUSE") or "rong-deung"
H = HOUSES[HN]
GX, GY = H["GX"], H["GY"]                   # post lines (x: ក..ង, y: 3..1)
HX, HY = GX[-1], GY[-1]                     # half length / half width on the post lines
POST = 0.15                                 # សសរ 150 x 150
FLOOR = H["FLOOR"]                          # floor level
PLATE = FLOOR + H["WALL"]                   # wall plate (top of the walls, under the roof)
RIDGE = H["RIDGE"]
OX, OY = H["OX"], H["OY"]                   # roof overhang past the post lines (ends, sides)
EX, EY = HX + OX, HY + OY                   # eave edge
PITCH = H["PITCH"]                          # long-side roof slope
BX, BY = H["BX"], H["BY"]                   # raised-gable (ឌឿង) break line, from the roof plan
ZE = RIDGE - PITCH * EY                     # eave edge height
ZB = RIDGE - PITCH * BY                     # break height
DOOR_W, DOOR_H = H["DOOR"]
BIGW = H["BIGW"]; SMALLW = H["SMALLW"]

sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)

# ---------------------------------------------------------------- materials (all procedural: drawn by code)
def mat_wood(name, rgb, grain=1.0, rough=0.8, scale=(1, 1, 18)):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = rough
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 10
    nz.inputs["Distortion"].default_value = 0.4
    L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB")
    c0 = [v * (1 - 0.35 * grain) for v in rgb]; c1 = [min(1, v * (1 + 0.25 * grain)) for v in rgb]
    cr.color_ramp.elements[0].color = (*c0, 1); cr.color_ramp.elements[1].color = (*c1, 1)
    L.new(nz.outputs["Fac"], cr.inputs["Fac"]); L.new(cr.outputs["Color"], b.inputs["Base Color"])
    bm = N.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = 0.25
    L.new(nz.outputs["Fac"], bm.inputs["Height"]); L.new(bm.outputs["Normal"], b.inputs["Normal"])
    return m

def mat_plain(name, rgb, rough=0.9):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    return m

def mat_tile(name):
    """clay tiles: UV u = along the eave (m), v = up the slope (m); brick texture = tile joints, per-tile tint."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.75
    uv = N.new("ShaderNodeUVMap")
    br = N.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 1.0; br.inputs["Brick Width"].default_value = 0.16
    br.inputs["Row Height"].default_value = 0.22; br.inputs["Mortar Size"].default_value = 0.008
    br.offset = 0.5; br.inputs["Color1"].default_value = (0.28, 0.065, 0.03, 1)
    br.inputs["Color2"].default_value = (0.20, 0.045, 0.022, 1); br.inputs["Mortar"].default_value = (0.08, 0.04, 0.03, 1)
    L.new(uv.outputs["UV"], br.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.0
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 0.5
    L.new(br.outputs["Color"], mx.inputs["A"]); L.new(nz.outputs["Color"], mx.inputs["B"])
    L.new(mx.outputs["Result"], b.inputs["Base Color"])
    bm = N.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = 0.6; bm.inputs["Distance"].default_value = 0.02
    L.new(br.outputs["Fac"], bm.inputs["Height"]); L.new(bm.outputs["Normal"], b.inputs["Normal"])
    return m

M_POST = mat_wood("post", (0.060, 0.045, 0.030))
M_BOARD = mat_wood("board", (0.13, 0.10, 0.075), 1.3)
M_BEAM = mat_wood("beam", (0.08, 0.06, 0.04))
M_TRIM = mat_wood("trim", (0.10, 0.075, 0.05))
M_SHUT = mat_wood("shutter", (0.11, 0.08, 0.06), 1.0, scale=(1, 18, 1))
M_TILE = mat_tile("tile")
M_UNDER = mat_wood("roof_under", (0.06, 0.045, 0.03))
M_CONC = mat_plain("concrete", (0.30, 0.29, 0.27))
M_SOIL = mat_wood("soil", (0.28, 0.19, 0.12), 0.6, 0.95, scale=(1, 1, 1))
M_ORN = mat_wood("ornament", (0.09, 0.065, 0.045))

# ---------------------------------------------------------------- helpers
parts = {}
def add(name, bm_, m, coll="house"):
    me = bpy.data.meshes.new(name); bm_.to_mesh(me); bm_.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    o.data.materials.append(m)
    parts.setdefault(coll, []).append(o)
    return o

def box(bm_, c, s, rot=None):
    """axis box centre c, size s, optional rotation matrix about c"""
    r = bmesh.ops.create_cube(bm_, size=1.0)
    vs = r["verts"]
    bmesh.ops.scale(bm_, vec=Vector(s), verts=vs)
    if rot is not None: bmesh.ops.rotate(bm_, cent=(0, 0, 0), matrix=rot, verts=vs)
    bmesh.ops.translate(bm_, vec=Vector(c), verts=vs)

def beam(bm_, p0, p1, w, h, up=Vector((0, 0, 1))):
    """a rectangular member from p0 to p1, cross-section w (side) x h (along 'up')"""
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; L_ = d.length; t = d.normalized()
    side = t.cross(up)
    if side.length < 1e-6: side = t.cross(Vector((1, 0, 0)))
    side.normalize(); u = side.cross(t).normalized()
    R = Matrix((t, side, u)).transposed().to_4x4()
    box(bm_, (p0 + p1) / 2, (L_, w, h), R)

def quad_strip(bm_, pts, uv=None):
    vs = [bm_.verts.new(p) for p in pts]
    f = bm_.faces.new(vs)
    return f

# ---------------------------------------------------------------- ground, footings, posts
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=400)
if H["PLAT"]:                                                 # raised earth platform (survey: -2.65 / -3.05)
    bmesh.ops.translate(bm, vec=(0, 0, -H["PLAT"]["h"]), verts=bm.verts)
    x1 = max(H["PLAT"]["x"], HX + sum(H["KITCHEN"]["bays"]) + 1.6) if H.get("KITCHEN") else H["PLAT"]["x"]
    x0 = -H["PLAT"]["x"]
    box(bm, ((x0 + x1) / 2, 0, -H["PLAT"]["h"] / 2), (x1 - x0, 2 * H["PLAT"]["y"], H["PLAT"]["h"]))
add("ground", bm, M_SOIL, "site")
bm = bmesh.new()
PED = H.get("PED")
for x in GX:
    for y in GY:
        if PED:                                             # concrete pedestal (ជើងតម្កល់) on a wider base
            box(bm, (x, y, 0.03), (PED["base"], PED["base"], 0.06))
            box(bm, (x, y, PED["h"] / 2), (PED["s"], PED["s"], PED["h"]))
        else:
            box(bm, (x, y, 0.04), (0.32, 0.32, 0.08))       # top of the buried footing (ជើងតម្កល់ 450 at -0.4 m)
add("footings", bm, M_CONC)
bm = bmesh.new()
PZ = PED["h"] if PED else 0.08
for x in GX:
    for y in GY:
        box(bm, (x, y, (PZ + PLATE) / 2), (POST, POST, PLATE - PZ))
add("posts", bm, M_POST)

# ---------------------------------------------------------------- floor structure
bm = bmesh.new()
ZB0 = FLOOR - 0.025 - 0.10                                   # under the joists
for x in GX:                                                  # cross beams (ធ្នឹមទទឹង) clamp each post line, both faces
    for s in (-1, 1):
        box(bm, (x + s * (POST / 2 + 0.025), 0, ZB0 - 0.075), (0.05, 2 * HY + 0.35, 0.15))
for y in GY:                                                  # long beams (ធ្នឹមរនោច)
    for s in (-1, 1):
        box(bm, (0, y + s * (POST / 2 + 0.025), ZB0 - 0.075 - 0.15), (2 * HX + 0.35, 0.05, 0.15))
n = 14
for i in range(n + 1):                                        # joists along x
    y = -HY + 2 * HY * i / n
    box(bm, (0, y, ZB0 + 0.05), (2 * HX + 0.10, 0.05, 0.10))
add("floor_frame", bm, M_BEAM)
bm = bmesh.new()
nb = int((2 * HY + 0.1) / 0.2)
for i in range(nb):                                           # floor boards (ក្តារ) along x
    y = -HY - 0.05 + 0.2 * (i + 0.5)
    box(bm, (0, y, FLOOR - 0.0125), (2 * HX + 0.1, 0.196, 0.025))
add("floor", bm, M_BOARD)
bm = bmesh.new()                                              # rim / skirt board round the floor
for s in (-1, 1):
    box(bm, (0, s * (HY + 0.09), FLOOR - 0.10), (2 * HX + 0.25, 0.03, 0.22))
    box(bm, (s * (HX + 0.09), 0, FLOOR - 0.10), (0.03, 2 * HY + 0.21, 0.22))
add("skirt", bm, M_TRIM)

# ---------------------------------------------------------------- openings (survey elevations p103-106)
# (wall, centre along wall, width, height, sill, kind)  wall: N/S long walls (u = x), W/E end walls (u = y)
KIND = {"B": (*BIGW, H["BIGS"], "win"), "s": (*SMALLW, H["SMALLS"], "win"), "D": (DOOR_W, DOOR_H, 0.0, "door"),
        "DD": (*H.get("DDOOR", (1.3, 2.0)), 0.0, "door")}
PORCH = H.get("PORCH")
OPEN = [(w, u, *KIND[k]) for w, u, k in H["OPEN"]]
WALL_OFF = POST / 2 + 0.012                                   # boards on the outside face of the posts

def wall_frame(w):
    """returns origin, u axis (along wall), n (outward normal), length"""
    if w == "S": return Vector((0, -HY - WALL_OFF, 0)), Vector((1, 0, 0)), Vector((0, -1, 0)), 2 * HX
    if w == "N": return Vector((0, HY + WALL_OFF, 0)), Vector((1, 0, 0)), Vector((0, 1, 0)), 2 * HX
    if w == "W": return Vector((-HX - WALL_OFF, 0, 0)), Vector((0, 1, 0)), Vector((-1, 0, 0)), 2 * HY
    # porch walls (boards on the porch side): PX = the wall on post line x1 (u = y), PY = on post line y1 (u = x)
    if w == "PX": return Vector((PORCH["x1"] - WALL_OFF, 0, 0)), Vector((0, 1, 0)), Vector((-1, 0, 0)), 0
    if w == "PY": return Vector((0, PORCH["y1"] - WALL_OFF, 0)), Vector((1, 0, 0)), Vector((0, -1, 0)), 0
    return Vector((HX + WALL_OFF, 0, 0)), Vector((0, 1, 0)), Vector((1, 0, 0)), 2 * HY

def wall_ranges(w):
    """board runs (u0, u1) along wall w: outer walls minus the open porch, porch walls along the porch"""
    if w in ("PX", "PY"):
        return [(PORCH["y0"] - WALL_OFF, PORCH["y1"] - WALL_OFF)] if w == "PX" else \
               [(PORCH["x0"] - WALL_OFF, PORCH["x1"] - WALL_OFF)]
    half = wall_frame(w)[3] / 2 + WALL_OFF + 0.012
    rs = [(-half, half)]
    if PORCH and w == "W" and PORCH["x0"] <= -HX + 0.01: rs = intervals_minus(-half, half, [(-half - 1, PORCH["y1"] - WALL_OFF)])
    if PORCH and w == "S" and PORCH["y0"] <= -HY + 0.01: rs = intervals_minus(-half, half, [(-half - 1, PORCH["x1"] - WALL_OFF)])
    return rs

def intervals_minus(a, b, cuts):
    out = [(a, b)]
    for c0, c1 in cuts:
        nxt = []
        for s0, s1 in out:
            if c1 <= s0 or c0 >= s1: nxt.append((s0, s1)); continue
            if c0 > s0: nxt.append((s0, c0))
            if c1 < s1: nxt.append((c1, s1))
        out = nxt
    return [(s0, s1) for s0, s1 in out if s1 - s0 > 0.005]

bmw = bmesh.new(); bmb = bmesh.new()
Z0, Z1 = FLOOR - 0.02, PLATE - 0.01
for w, (ra, rb) in [(w, r) for w in ("SNWE" + ("XY" if PORCH else "")) for r in
                     wall_ranges({"X": "PX", "Y": "PY"}.get(w, w))]:
    w = {"X": "PX", "Y": "PY"}.get(w, w)
    O, U, Nn, Lw = wall_frame(w)
    ops = [o for o in OPEN if o[0] == w]
    BW = H["BW"]                                              # ក្តារជញ្ជាំង (200 or 165) x 12
    k = max(1, int(round((rb - ra) / BW)))
    for i in range(k):
        u0 = ra + (rb - ra) * i / k; u1 = ra + (rb - ra) * (i + 1) / k
        # cut the board where it overlaps an opening (split the board's width at the opening edges)
        segs_u = sorted(set([u0, u1] + [v for o in ops for v in (o[1] - o[2] / 2, o[1] + o[2] / 2) if u0 < v < u1]))
        for a, b in zip(segs_u[:-1], segs_u[1:]):
            m_ = (a + b) / 2
            cuts = [(FLOOR + o[4], FLOOR + o[4] + o[3]) for o in ops if abs(m_ - o[1]) < o[2] / 2]
            for z0, z1 in intervals_minus(Z0, Z1, cuts):
                c = O + U * m_ + Vector((0, 0, (z0 + z1) / 2))
                g_ = 0.0015 * ((a == u0) + (b == u1))          # joint gaps only at real board edges, not at cuts
                c = c + U * 0.0015 * ((a == u0) - (b == u1)) / 2
                s = (b - a - g_) * U + Vector((0, 0, z1 - z0)) + 0.012 * Nn
                box(bmw, c, (abs(s.x) or 0.012, abs(s.y) or 0.012, s.z))
        # batten (នីវ 35 x 12) over the joint
        if i > 0:
            for z0, z1 in intervals_minus(Z0, Z1, [(FLOOR + o[4] - 0.06, FLOOR + o[4] + o[3] + 0.06) for o in ops
                                                    if abs(u0 - o[1]) < o[2] / 2 + 0.06]):
                c = O + U * u0 + Nn * 0.012 + Vector((0, 0, (z0 + z1) / 2))
                s = 0.035 * U + 0.012 * Nn + Vector((0, 0, z1 - z0))
                box(bmb, c, (abs(s.x) or 0.012, abs(s.y) or 0.012, s.z))
add("walls", bmw, M_BOARD); add("battens", bmb, M_TRIM)

if PORCH:                                                     # porch balustrade (elevations p71, p73): rails + slats
    bm = bmesh.new(); RH = PORCH["rail"]
    gaps = [(s[1] - s[2] / 2 - 0.03, s[1] + s[2] / 2 + 0.03) for s in H["STAIRS"] if s[0] == "W"]
    runs = [((PORCH["x0"], y0_), (PORCH["x0"], y1_)) for y0_, y1_ in intervals_minus(PORCH["y0"], PORCH["y1"], gaps)]
    runs.append(((PORCH["x0"], PORCH["y0"]), (PORCH["x1"], PORCH["y0"])))
    for (xa, ya), (xb, yb) in runs:
        a_ = Vector((xa, ya, FLOOR)); b_ = Vector((xb, yb, FLOOR)); L_ = (b_ - a_).length
        for z_, hh in ((RH, 0.06), (0.10, 0.05)):
            beam(bm, a_ + Vector((0, 0, z_)), b_ + Vector((0, 0, z_)), 0.07, hh)
        n_ = max(1, int(L_ / 0.12))
        for j in range(1, n_):
            p = a_.lerp(b_, j / n_); box(bm, (p.x, p.y, FLOOR + (0.125 + RH - 0.03) / 2), (0.035, 0.035, RH - 0.155))
        for p in (a_, b_): box(bm, (p.x, p.y, FLOOR + (RH + 0.05) / 2), (0.09, 0.09, RH + 0.05))
    add("porch_rail", bm, M_TRIM)

# wall plate, belt rail at floor level
bm = bmesh.new()
for s in (-1, 1):
    box(bm, (0, s * HY, PLATE - 0.075), (2 * HX + 0.3, 0.15, 0.15))
    box(bm, (s * HX, 0, PLATE - 0.075), (0.15, 2 * HY + 0.3, 0.15))
add("plate", bm, M_BEAM)

# window / door frames and leaves (closed, as drawn)
bmf = bmesh.new(); bms = bmesh.new(); bmk = bmesh.new()
for w, uc, ow, oh, sill, kind in OPEN:
    O, U, Nn, Lw = wall_frame(w)
    zb = FLOOR + sill; zt = zb + oh
    t = 0.05; d = Nn * 0.03
    for (cu, cz, su, sz) in ((uc - ow / 2 - t / 2, (zb + zt) / 2, t, oh + 2 * t), (uc + ow / 2 + t / 2, (zb + zt) / 2, t, oh + 2 * t),
                             (uc, zt + t / 2, ow + 2 * t + 0.10, t), (uc, zb - t / 2, ow + 2 * t, t)):
        c = O + U * cu + Vector((0, 0, cz)) + d
        s = su * U + 0.04 * Nn + Vector((0, 0, sz))
        box(bmf, c, (abs(s.x) or 0.04, abs(s.y) or 0.04, s.z))
    # two leaves, recessed, with raised panels
    for side in (-1, 1):
        cu = uc + side * ow / 4
        c = O + U * cu + Vector((0, 0, (zb + zt) / 2)) - Nn * 0.01
        s = (ow / 2 - 0.008) * U + 0.03 * Nn + Vector((0, 0, oh - 0.01))
        box(bms, c, (abs(s.x) or 0.03, abs(s.y) or 0.03, s.z))
        npan = 3 if kind == "door" else (2 if oh > 0.8 else 1)
        ph = (oh - 0.12 * (npan + 1)) / npan
        for k_ in range(npan):
            z = zb + 0.12 + k_ * (ph + 0.12) + ph / 2
            c = O + U * cu + Vector((0, 0, z)) + Nn * 0.01
            s = (ow / 2 - 0.14) * U + 0.012 * Nn + Vector((0, 0, ph))
            box(bms, c, (abs(s.x) or 0.012, abs(s.y) or 0.012, s.z))
    c = O + U * uc + Vector((0, 0, (zb + zt) / 2)) - Nn * 0.04     # backing: no see-through (the model has no rooms)
    s = (ow + 0.02) * U + 0.01 * Nn + Vector((0, 0, oh + 0.02))
    box(bmk, c, (abs(s.x) or 0.01, abs(s.y) or 0.01, s.z))
add("frames", bmf, M_TRIM); add("leaves", bms, M_SHUT); add("backing", bmk, M_UNDER)

# ---------------------------------------------------------------- stairs (9 steps, handrails 950) and the awning
def stair(end, SY, SW, RUN, awning, opt=None):
    opt = opt or {}
    sx = -1 if end == "W" else 1
    # S / N stairs (straight out from a long wall) are built like an E stair, then turned; SY = x along the wall
    LONG = end in "SN"
    if end == "N": SY = -SY
    def turn(b_):
        if LONG: bmesh.ops.rotate(b_, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(-90 if end == "S" else 90), 3, "Z"),
                                  verts=b_.verts)
    X0 = sx * ((HY if LONG else HX) + 0.10)                   # top, at the floor edge
    bm = bmesh.new()
    zb_ = opt.get("base", 0.0) + 0.10; ns = opt.get("steps", 9)
    top = Vector((X0, 0, FLOOR)); bot = Vector((X0 + sx * RUN, 0, zb_))
    for s in (-1, 1):
        y = SY + s * (SW / 2 + 0.025)
        beam(bm, bot + Vector((0, y, 0.05)), top + Vector((0, y, -0.05)), 0.05, 0.18, Vector((0, 0, 1)))
    for i in range(1, ns + 1):
        p = bot.lerp(top, i / (ns + 1.0))
        box(bm, (p.x, SY, p.z), (0.26, SW, 0.035))
    for s in (-1, 1):                                         # handrails
        y = SY + s * (SW / 2 + 0.03)
        for f in (0.0, 0.5, 1.0):
            p = bot.lerp(top, f)
            box(bm, (p.x, y, p.z + 0.475), (0.05, 0.05, 0.95))
        beam(bm, bot + Vector((0, y, 0.95)), top + Vector((0, y, 0.95)), 0.05, 0.05)
        beam(bm, bot + Vector((0, y, 0.50)), top + Vector((0, y, 0.50)), 0.04, 0.04)
    turn(bm); add("stair_%s_%d" % (end, len(STAIR_AWN) + len(parts.get("house", []))), bm, M_TRIM)
    bm = bmesh.new()
    if "pad" in opt:                                          # raised concrete landing at the foot (plan p66)
        pl, pw = opt["pad"]; hb = opt.get("base", 0.0) + 0.10
        box(bm, (bot.x + sx * (pl / 2 - 0.15), SY, hb / 2), (pl, pw, hb))
    else:
        box(bm, (bot.x + sx * 0.25, SY, 0.05), (0.7, SW + 0.4, 0.10))
    turn(bm); add("stair_pad_" + end, bm, M_CONC)
    if not awning or not H.get("AWN") or LONG: return
    AW = H["AWN"]                                             # lean-to over the stair, on struts (side elevations)
    bm = bmesh.new()
    a0 = Vector((X0, 0, FLOOR + AW["z0"])); a1 = Vector((sx * (HX + AW["out"]), 0, FLOOR + AW["z1"]))
    for s in (-1, 1):
        y = SY + s * (AW["w"] / 2 - 0.1)
        beam(bm, a0 + Vector((0, y, 0)), a1 + Vector((0, y, 0)), 0.05, 0.08)
        beam(bm, Vector((sx * (HX + 0.10), y, FLOOR + 0.9)), a0.lerp(a1, 0.6) + Vector((0, y, -0.04)), 0.04, 0.04)
    add("awning_frame_" + end, bm, M_BEAM)
    L_ = (a1 - a0).length; e = a1 + (a1 - a0).normalized() * 0.15
    P = [Vector((a0.x, SY - AW["w"] / 2, a0.z + 0.06)), Vector((e.x, SY - AW["w"] / 2, e.z + 0.06)),
         Vector((e.x, SY + AW["w"] / 2, e.z + 0.06)), Vector((a0.x, SY + AW["w"] / 2, a0.z + 0.06))]
    uv = [(0, L_ + 0.15), (0, 0), (AW["w"], 0), (AW["w"], L_ + 0.15)]
    if sx > 0: P = P[::-1]; uv = uv[::-1]
    STAIR_AWN.append((P, uv))
STAIR_AWN = []
for i_, st_ in enumerate(H["STAIRS"]):
    stair(*st_[:4], i_ == 0, *st_[4:])

def roof_quad(name, P, uvs, m, thick=0.04):
    bm_ = bmesh.new()
    vs = [bm_.verts.new(p) for p in P]
    f = bm_.faces.new(vs)
    lay = bm_.loops.layers.uv.new("UVMap")
    for lp, uv in zip(f.loops, uvs): lp[lay].uv = uv
    bm_.normal_update()
    if f.normal.z < 0: f.normal_flip()
    r = bmesh.ops.extrude_face_region(bm_, geom=[f])
    nv = [g for g in r["geom"] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm_, vec=-f.normal * thick, verts=nv)
    bm_.normal_update()
    o = add(name, bm_, m)
    o.data.materials.append(M_UNDER)
    for p_ in o.data.polygons: p_.material_index = 0 if p_.normal.z > 0.2 else 1
    return o

for P, uv in STAIR_AWN:
    roof_quad("awning", P, uv, M_TILE, 0.02)

# ---------------------------------------------------------------- roof (roof plan p100, elevations p103-106)
KG = H.get("KENG")                                            # ផ្ទះកឹង: its two-tier roof is built below instead
if not KG:
    def zl(y): return RIDGE - PITCH * abs(y)                      # long-side planes
    SE = (ZB - ZE) / (EX - BX)                                    # end hip slope
    def ze(x): return ZE + SE * (EX - abs(x))
    PIT = H.get("PIT", False)                                     # ផ្ទះប៉ិត: a plain hip roof, no gable at all
    GO = 0.0 if PIT else 0.18                                     # upper roof overhangs the gable face
    slopeL = math.hypot(1, PITCH); slopeE = math.hypot(1, SE)
    GE = H.get("GABLE_E")                     # plain full gables: east only (ផ្ទះរោងដោល) or both ends (ផ្ទះរោង)
    GSIDES = ((-1, 1) if GE.get("both") else (1,)) if GE else ()
    HIPS = tuple(t for t in (-1, 1) if t not in GSIDES)
    EXG = HX + GE["over"] if GE else EX                           # verge of the long planes at a gable end
    def xend(t): return t * (EXG if t in GSIDES else EX)          # eave-line end at side t
    for s in (-1, 1):                                             # long sides (continuous to the ridge)
        right = [(EXG, 0, RIDGE)] if 1 in GSIDES else [(BX, s * BY, ZB), (BX + GO, s * BY, ZB), (BX + GO, 0, RIDGE)]
        left = [(-EXG, 0, RIDGE)] if -1 in GSIDES else [(-BX - GO, 0, RIDGE), (-BX - GO, s * BY, ZB), (-BX, s * BY, ZB)]
        P = [(xend(-1), s * EY, ZE), (xend(1), s * EY, ZE)] + right + left
        P = [Vector(p) for p in P]
        uvs = [(p.x, (EY - abs(p.y)) * slopeL) for p in P]
        if s < 0: P = P[::-1]; uvs = uvs[::-1]
        roof_quad("roof_%s" % ("N" if s > 0 else "S"), P, uvs, M_TILE)
    for s in HIPS:                                                # hipped ends
        P = [Vector((s * EX, -EY, ZE)), Vector((s * EX, EY, ZE)), Vector((s * BX, BY, ZB)), Vector((s * BX, -BY, ZB))]
        uvs = [(p.y, (EX - abs(p.x)) * slopeE) for p in P]
        if s < 0: P = P[::-1]; uvs = uvs[::-1]
        roof_quad("roof_%s" % ("E" if s > 0 else "W"), P, uvs, M_TILE)

    # ridge and hip caps (half-round tiles), fascia boards along the eaves
    bm = bmesh.new()
    def cap(p0, p1, r=0.07):
        p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
        q = d.to_track_quat("Z", "Y")
        rr = bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=r, radius2=r, depth=d.length)
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=q.to_matrix(), verts=rr["verts"])
        bmesh.ops.translate(bm, vec=(p0 + p1) / 2, verts=rr["verts"])
    cap((-EXG if -1 in GSIDES else -BX - GO, 0, RIDGE + 0.03), (EXG if 1 in GSIDES else BX + GO, 0, RIDGE + 0.03), 0.09)
    for sx in HIPS:
        for sy in (-1, 1):
            cap((sx * EX, sy * EY, ZE + 0.03), (sx * BX, sy * BY, ZB + 0.03))
        if not PIT: cap((sx * BX, -BY, ZB + 0.03), (sx * BX, BY, ZB + 0.03), 0.05)
    add("caps", bm, mat_plain("cap", (0.22, 0.055, 0.03), 0.7))
    bm = bmesh.new()
    for s in (-1, 1):
        beam(bm, (xend(-1), s * EY, ZE - 0.06), (xend(1), s * EY, ZE - 0.06), 0.03, 0.16, Vector((0, -s, 1)))
        if s in HIPS: beam(bm, (s * EX, -EY, ZE - 0.06), (s * EX, EY, ZE - 0.06), 0.03, 0.16, Vector((-s, 0, 1)))
    add("fascia", bm, M_TRIM)

    # ---------------------------------------------------------------- gable (ហោ): pediment, bargeboards, ornaments
    bmg = bmesh.new(); bmo = bmesh.new()
    for t in GSIDES:                                              # full gables: boards from the plate to the roof
        xg = t * (HX + WALL_OFF + 0.012); nbd = 27; XG_ = t * EXG
        for i in range(nbd):
            y0 = -HY - 0.1 + 2 * (HY + 0.1) * i / nbd; y1 = -HY - 0.1 + 2 * (HY + 0.1) * (i + 1) / nbd; ym = (y0 + y1) / 2
            h = zl(ym) - 0.08 - (PLATE - 0.02)
            if h > 0.02: box(bmg, (xg, ym, PLATE - 0.02 + h / 2), (0.024, (y1 - y0) - 0.004, h))
        for i in range(1, nbd):                                   # battens on the gable
            y = -HY - 0.1 + 2 * (HY + 0.1) * i / nbd; h = zl(y) - 0.08 - (PLATE - 0.02)
            if h > 0.05: box(bmg, (xg + t * 0.015, y, PLATE - 0.02 + h / 2), (0.012, 0.035, h))
        box(bmg, (xg + t * 0.02, 0, PLATE - 0.02), (0.05, 2 * HY + 0.3, 0.10))     # gable sill
        for sy in (-1, 1):                                        # bargeboards with curled tips, apex spike
            beam(bmo, (XG_, sy * (EY + 0.05), ZE + 0.02), (XG_, 0, RIDGE + 0.10), 0.05, 0.24, Vector((0, 0, 1)))
            cx, cy, cz = XG_, sy * (EY + 0.08), ZE + 0.08
            for k_ in range(9):
                a = math.pi * k_ / 9; a2 = math.pi * (k_ + 1) / 9
                beam(bmo, (cx, cy + sy * 0.10 * math.sin(a), cz + 0.10 * (1 - math.cos(a))),
                     (cx, cy + sy * 0.10 * math.sin(a2), cz + 0.10 * (1 - math.cos(a2))), 0.05, 0.05)
        beam(bmo, (XG_, 0, RIDGE + 0.05), (XG_, 0, RIDGE + 0.60), 0.05, 0.05)
        box(bmo, (XG_, 0, RIDGE + 0.20), (0.06, 0.16, 0.16))
    for s in HIPS:
        xg = s * BX
        if PIT:                                                   # finials on the ridge ends (Norton p10 photo)
            z = RIDGE + 0.06
            for r, h in ((0.10, 0.08), (0.07, 0.10), (0.09, 0.08), (0.05, 0.10), (0.065, 0.07), (0.035, 0.08)):
                cc = bmesh.ops.create_cone(bmo, cap_ends=True, segments=12, radius1=r, radius2=r * 0.75, depth=h)
                bmesh.ops.translate(bmo, vec=(xg, 0, z + h / 2), verts=cc["verts"]); z += h
            cc = bmesh.ops.create_cone(bmo, cap_ends=True, segments=8, radius1=0.025, radius2=0.002, depth=RIDGE + 0.85 - z)
            bmesh.ops.translate(bmo, vec=(xg, 0, (z + RIDGE + 0.85) / 2), verts=cc["verts"])
            continue
        # pediment: radiating boards (p107) as a solid triangle with fine vertical boards
        nbd = 13
        for i in range(nbd):
            y0 = -BY + 2 * BY * i / nbd; y1 = -BY + 2 * BY * (i + 1) / nbd; ym = (y0 + y1) / 2
            h = zl(ym) - ZB - 0.02
            if h > 0.02: box(bmg, (xg + s * 0.02, ym, ZB + h / 2), (0.03, (y1 - y0) - 0.006, h))
        # bargeboards along the gable edges, with curled tips at the bottom and a spike at the apex
        for sy in (-1, 1):
            beam(bmo, (xg + s * GO, sy * (BY + 0.10), zl(BY + 0.10) + 0.10), (xg + s * GO, 0, RIDGE + 0.10), 0.05, 0.22,
                 Vector((0, 0, 1)))
            # curled tip (ក្បាលនាគ, simplified): a rising hook
            cx, cy, cz = xg + s * GO, sy * (BY + 0.14), zl(BY + 0.10) + 0.18
            for k_ in range(10):
                a = math.pi * k_ / 9
                p0 = Vector((cx, cy + sy * 0.10 * math.sin(a), cz + 0.10 * (1 - math.cos(a))))
                a2 = math.pi * (k_ + 1) / 9
                p1 = Vector((cx, cy + sy * 0.10 * math.sin(a2), cz + 0.10 * (1 - math.cos(a2))))
                if k_ < 9: beam(bmo, p0, p1, 0.05, 0.05)
        if H["SPIRE"]:                                            # កំពូលមេប្រែ, 1 m (detail p134): tiered bulbs on a rod
            px_ = xg + s * GO; z = RIDGE + 0.08
            for r, h in ((0.09, 0.06), (0.13, 0.10), (0.10, 0.06), (0.075, 0.12), (0.11, 0.10), (0.06, 0.06), (0.08, 0.09),
                         (0.045, 0.05), (0.035, 0.08)):
                cc = bmesh.ops.create_cone(bmo, cap_ends=True, segments=12, radius1=r, radius2=r * 0.75, depth=h)
                bmesh.ops.translate(bmo, vec=(px_, 0, z + h / 2), verts=cc["verts"]); z += h
            cc = bmesh.ops.create_cone(bmo, cap_ends=True, segments=8, radius1=0.02, radius2=0.002, depth=RIDGE + 1.0 - z)
            bmesh.ops.translate(bmo, vec=(px_, 0, (z + RIDGE + 1.0) / 2), verts=cc["verts"])
        else:
            beam(bmo, (xg + s * GO, 0, RIDGE + 0.05), (xg + s * GO, 0, RIDGE + 0.55), 0.05, 0.05)   # apex spike
            box(bmo, (xg + s * GO, 0, RIDGE + 0.18), (0.06, 0.16, 0.16))
        # carved panel at the base of the pediment (relief, drawn: a flame motif of curls round a lotus bud)
        zc = ZB + 0.22
        box(bmo, (xg + s * 0.05, 0, ZB + 0.04), (0.04, 2 * BY - 0.2, 0.06))
        for sy in (-1, 1):
            for j in range(4):
                r = 0.11 - 0.015 * j; cy = sy * (0.18 + 0.20 * j); cz = zc - 0.02 * j
                for k_ in range(10):
                    a0_ = 2 * math.pi * k_ / 10 * 0.8; a1_ = 2 * math.pi * (k_ + 1) / 10 * 0.8
                    p0 = Vector((xg + s * 0.06, cy + sy * r * math.cos(a0_), cz + r * math.sin(a0_) * 0.8))
                    p1 = Vector((xg + s * 0.06, cy + sy * r * math.cos(a1_), cz + r * math.sin(a1_) * 0.8))
                    beam(bmo, p0, p1, 0.035, 0.03)
        for k_ in range(8):                                       # lotus bud in the centre
            a = math.pi * k_ / 7
            box(bmo, (xg + s * 0.07, 0.10 * math.cos(a), zc + 0.12 * math.sin(a)), (0.04, 0.05, 0.05))
        box(bmo, (xg + s * 0.07, 0, zc + 0.16), (0.04, 0.06, 0.22))
    add("pediments", bmg, M_BOARD); add("gable_orn", bmo, M_ORN)

    # eave-corner hooks (p103-106: curled finials at the four eave corners and the gable-base corners)
    bm = bmesh.new()
    def hook(p, d):
        p = Vector(p); d = Vector(d).normalized()
        for k_ in range(9):
            a0_ = math.pi * 1.2 * k_ / 9; a1_ = math.pi * 1.2 * (k_ + 1) / 9
            q0 = p + d * 0.12 * math.sin(a0_) + Vector((0, 0, 0.12 * (1 - math.cos(a0_))))
            q1 = p + d * 0.12 * math.sin(a1_) + Vector((0, 0, 0.12 * (1 - math.cos(a1_))))
            beam(bm, q0, q1, 0.045, 0.045)
    for sx in HIPS:                                               # (plain gables have curled bargeboard tips)
        for sy in (-1, 1):
            hook((sx * (EX + 0.02), sy * (EY + 0.02), ZE + 0.06), (sx, sy, 0))
            if not PIT: hook((sx * BX, sy * (BY + 0.02), ZB + 0.10), (0, sy, 0))
    # ridge centrepiece (group 3, p105/p106: a fan-shaped ornament at mid-ridge)
    for k_ in (range(9) if H["FAN"] else []):
        a = math.pi * k_ / 8
        beam(bm, (0, 0, RIDGE + 0.12), (0.30 * math.cos(a), 0, RIDGE + 0.12 + 0.26 * math.sin(a)), 0.03, 0.03)
    for k_ in (range(16) if H["FAN"] else []):
        a0_ = math.pi * k_ / 16; a1_ = math.pi * (k_ + 1) / 16
        beam(bm, (0.30 * math.cos(a0_), 0, RIDGE + 0.12 + 0.26 * math.sin(a0_)),
             (0.30 * math.cos(a1_), 0, RIDGE + 0.12 + 0.26 * math.sin(a1_)), 0.04, 0.04)
    add("finials", bm, M_ORN)

# ---------------------------------------------------------------- ផ្ទះកឹង: two-tier roof (Norton report p9-10 photos)
# a low hipped skirt all round (like a ផ្ទះប៉ិត) up to an inner block; a short boarded band; on it a steep gable
# roof whose eaves lap over the skirt; plain gable faces with a sunburst of battens.
if KG:
    KX_, KY_ = KG["kx"], KG["ky"]; P1, P2 = KG["p1"], KG["p2"]
    ZK = ZE + P1 * (EY - KY_)                                 # where the skirt meets the band
    ZU = ZK + KG["band"]                                      # top of the band = upper roof springing at y = KY_
    RU = ZU + P2 * KY_                                        # upper ridge
    YU = KY_ + KG["ou"]; XU = KX_ + KG["og"]                  # upper eave / gable verge
    def zu(y): return RU - P2 * abs(y)
    sl1 = math.hypot(1, P1); sl2 = math.hypot(1, P2)
    for s in (-1, 1):                                         # skirt: long sides
        P = [Vector(p) for p in ((-EX, s * EY, ZE), (EX, s * EY, ZE), (KX_, s * KY_, ZK), (-KX_, s * KY_, ZK))]
        uvs = [(p.x, (EY - abs(p.y)) * sl1) for p in P]
        if s < 0: P = P[::-1]; uvs = uvs[::-1]
        roof_quad("skirt_%s" % ("N" if s > 0 else "S"), P, uvs, M_TILE)
    for s in (-1, 1):                                         # skirt: ends
        P = [Vector(p) for p in ((s * EX, -EY, ZE), (s * EX, EY, ZE), (s * KX_, KY_, ZK), (s * KX_, -KY_, ZK))]
        uvs = [(p.y, (EX - abs(p.x)) * sl1) for p in P]
        if s < 0: P = P[::-1]; uvs = uvs[::-1]
        roof_quad("skirt_%s" % ("E" if s > 0 else "W"), P, uvs, M_TILE)
    for s in (-1, 1):                                         # upper gable roof
        P = [Vector(p) for p in ((-XU, s * YU, zu(YU)), (XU, s * YU, zu(YU)), (XU, 0, RU), (-XU, 0, RU))]
        uvs = [(p.x, (YU - abs(p.y)) * sl2) for p in P]
        if s < 0: P = P[::-1]; uvs = uvs[::-1]
        roof_quad("upper_%s" % ("N" if s > 0 else "S"), P, uvs, M_TILE)
    bmg = bmesh.new(); bmo = bmesh.new()
    for sx in (-1, 1):                                        # band boards (ends) and gable faces
        nb_ = 24
        for i in range(nb_):
            y0 = -KY_ + 2 * KY_ * i / nb_; y1 = -KY_ + 2 * KY_ * (i + 1) / nb_; ym = (y0 + y1) / 2
            h = zu(ym) - 0.06 - (ZK - 0.05)
            box(bmg, (sx * KX_, ym, ZK - 0.05 + h / 2), (0.025, (y1 - y0) - 0.004, h))
        cz = ZU + 0.25                                        # sunburst of battens from a hub near the gable base
        for k_ in range(9):
            a = math.pi * (k_ + 0.5) / 9; r = 0.25
            p0 = Vector((sx * (KX_ + 0.02), r * math.cos(a), cz + r * math.sin(a)))
            yt = math.cos(a); zt = math.sin(a)               # run the ray until it meets the roof line
            L_ = 0.3
            while True:
                q = Vector((sx * (KX_ + 0.02), (r + L_) * yt, cz + (r + L_) * zt))
                if q.z > zu(q.y) - 0.12 or abs(q.y) > KY_ - 0.05: break
                L_ += 0.05
            beam(bmo, p0, q, 0.03, 0.025)
        for k_ in range(12):                                  # the hub: a half disc
            a0_ = math.pi * k_ / 12; a1_ = math.pi * (k_ + 1) / 12
            beam(bmo, (sx * (KX_ + 0.03), 0.22 * math.cos(a0_), cz + 0.22 * math.sin(a0_)),
                 (sx * (KX_ + 0.03), 0.22 * math.cos(a1_), cz + 0.22 * math.sin(a1_)), 0.04, 0.04)
        box(bmo, (sx * (KX_ + 0.03), 0, cz), (0.04, 0.5, 0.05))
        for sy in (-1, 1):                                    # bargeboards with curled tips, apex spike
            beam(bmo, (sx * XU, sy * (YU + 0.05), zu(YU) + 0.06), (sx * XU, 0, RU + 0.10), 0.05, 0.22, Vector((0, 0, 1)))
            cx, cy, cz2 = sx * XU, sy * (YU + 0.09), zu(YU) + 0.12
            for k_ in range(9):
                a = math.pi * k_ / 9; a2 = math.pi * (k_ + 1) / 9
                beam(bmo, (cx, cy + sy * 0.10 * math.sin(a), cz2 + 0.10 * (1 - math.cos(a))),
                     (cx, cy + sy * 0.10 * math.sin(a2), cz2 + 0.10 * (1 - math.cos(a2))), 0.05, 0.05)
        beam(bmo, (sx * XU, 0, RU + 0.05), (sx * XU, 0, RU + 0.50), 0.05, 0.05)
    for sy in (-1, 1):                                        # band boards (long sides)
        nb_ = int(2 * KX_ / 0.2)
        for i in range(nb_):
            x0 = -KX_ + 2 * KX_ * i / nb_; x1 = -KX_ + 2 * KX_ * (i + 1) / nb_
            h = zu(KY_) - 0.04 - (ZK - 0.05)
            box(bmg, ((x0 + x1) / 2, sy * KY_, ZK - 0.05 + h / 2), ((x1 - x0) - 0.004, 0.025, h))
    add("upper_walls", bmg, M_BOARD); add("gable_orn", bmo, M_ORN)
    bm = bmesh.new()
    def cap(p0, p1, r=0.07):
        p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
        q = d.to_track_quat("Z", "Y")
        rr = bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=r, radius2=r, depth=d.length)
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=q.to_matrix(), verts=rr["verts"])
        bmesh.ops.translate(bm, vec=(p0 + p1) / 2, verts=rr["verts"])
    cap((-XU, 0, RU + 0.03), (XU, 0, RU + 0.03), 0.09)
    for sx in (-1, 1):
        for sy in (-1, 1): cap((sx * EX, sy * EY, ZE + 0.03), (sx * KX_, sy * KY_, ZK + 0.03))
    add("caps", bm, mat_plain("cap", (0.22, 0.055, 0.03), 0.7))
    bm = bmesh.new()
    for s in (-1, 1):
        beam(bm, (-EX, s * EY, ZE - 0.06), (EX, s * EY, ZE - 0.06), 0.03, 0.16, Vector((0, -s, 1)))
        beam(bm, (s * EX, -EY, ZE - 0.06), (s * EX, EY, ZE - 0.06), 0.03, 0.16, Vector((-s, 0, 1)))
        beam(bm, (-XU, s * YU, zu(YU) - 0.05), (XU, s * YU, zu(YU) - 0.05), 0.03, 0.12, Vector((0, -s, 1)))
    for sx in (-1, 1):                                        # eave-corner hooks on the skirt
        for sy in (-1, 1):
            p = Vector((sx * (EX + 0.02), sy * (EY + 0.02), ZE + 0.06)); d = Vector((sx, sy, 0)).normalized()
            for k_ in range(9):
                a0_ = math.pi * 1.2 * k_ / 9; a1_ = math.pi * 1.2 * (k_ + 1) / 9
                beam(bm, p + d * 0.12 * math.sin(a0_) + Vector((0, 0, 0.12 * (1 - math.cos(a0_)))),
                     p + d * 0.12 * math.sin(a1_) + Vector((0, 0, 0.12 * (1 - math.cos(a1_)))), 0.045, 0.045)
    add("fascia", bm, M_TRIM)

# ---------------------------------------------------------------- kitchen bay (house 2 only)
K = H.get("KITCHEN")
if K:
    KX = [HX] + [HX + sum(K["bays"][:i + 1]) for i in range(len(K["bays"]))]   # post lines (the first is the house's)
    KX1 = KX[-1]; KF = FLOOR - K["drop"]
    KEY = HY + K["oy"]; KXE = KX1 + K["oend"]
    KP = (K["ridge"] - K["eave"]) / KEY                        # kitchen roof slope
    def kz(y): return K["ridge"] - KP * abs(y)
    KPLATE = kz(HY) - 0.10
    bm = bmesh.new()                                            # posts and footings (new post lines only)
    for x in KX[1:]:
        for y in GY:
            box(bm, (x, y, (0.08 + KPLATE) / 2), (POST, POST, KPLATE - 0.08))
    add("k_posts", bm, M_POST)
    bm = bmesh.new()
    for x in KX[1:]:
        for y in GY: box(bm, (x, y, 0.04), (0.32, 0.32, 0.08))
    add("k_footings", bm, M_CONC)
    bm = bmesh.new()                                            # floor frame
    zb0 = KF - 0.025 - 0.10; L_ = KX1 - HX; cx = (HX + KX1) / 2
    for x in KX[1:]:
        for s_ in (-1, 1): box(bm, (x + s_ * (POST / 2 + 0.025), 0, zb0 - 0.075), (0.05, 2 * HY + 0.35, 0.15))
    for y in GY:
        for s_ in (-1, 1): box(bm, (cx, y + s_ * (POST / 2 + 0.025), zb0 - 0.225), (L_ + 0.35, 0.05, 0.15))
    for i in range(15):
        y = -HY + 2 * HY * i / 14; box(bm, (cx, y, zb0 + 0.05), (L_, 0.05, 0.10))
    add("k_floor_frame", bm, M_BEAM)
    bm = bmesh.new()
    for i in range(int((2 * HY + 0.1) / 0.2)):
        y = -HY - 0.05 + 0.2 * (i + 0.5); box(bm, (cx + 0.05, y, KF - 0.0125), (L_ - 0.1, 0.196, 0.025))
    add("k_floor", bm, M_BOARD)
    bm = bmesh.new()                                            # two steps down from the house's east door
    for i, dz in enumerate((K["drop"] / 3, 2 * K["drop"] / 3)):
        box(bm, (HX + 0.25 + 0.26 * i, 0.62, FLOOR - dz), (0.26, 1.0, 0.035))
    add("k_steps", bm, M_TRIM)
    # walls (N, S, E) with openings
    KOPEN = [("S", HX + K["door_x"], DOOR_W * 0.9, 1.9, 0.0)] + \
            [(w, (cx + u if w != "E" else u), SMALLW[0], SMALLW[1], 0.9) for w, u in K["win"]]
    bmw = bmesh.new(); bmf = bmesh.new()
    for w in "NSE":
        if w == "E": O = Vector((KX1 + WALL_OFF, 0, 0)); U = Vector((0, 1, 0)); Nn = Vector((1, 0, 0)); u0, u1 = -HY - 0.09, HY + 0.09
        else:
            sy = 1 if w == "N" else -1
            O = Vector((0, sy * (HY + WALL_OFF), 0)); U = Vector((1, 0, 0)); Nn = Vector((0, sy, 0)); u0, u1 = HX + 0.09, KX1 + 0.09
        ops = [(o[1] if w == "E" else o[1], o[2], o[3], o[4]) for o in KOPEN if o[0] == w]
        k_ = int(round((u1 - u0) / H["BW"]))
        for i in range(k_):
            a = u0 + (u1 - u0) * i / k_; b = u0 + (u1 - u0) * (i + 1) / k_
            cuts_u = sorted(set([a, b] + [v for o in ops for v in (o[0] - o[1] / 2, o[0] + o[1] / 2) if a < v < b]))
            for a2, b2 in zip(cuts_u[:-1], cuts_u[1:]):
                m_ = (a2 + b2) / 2
                # wall top follows the roof: under the gable on the east wall, at the plate on the long walls
                ztop = (kz(m_) - 0.06) if w == "E" else KPLATE
                cuts = [(KF + o[3], KF + o[3] + o[2]) for o in ops if abs(m_ - o[0]) < o[1] / 2]
                for z0, z1 in intervals_minus(KF - 0.02, ztop, cuts):
                    c = O + U * m_ + Vector((0, 0, (z0 + z1) / 2)); sv = (b2 - a2 - 0.003) * U + Vector((0, 0, z1 - z0)) + 0.012 * Nn
                    box(bmw, c, (abs(sv.x) or 0.012, abs(sv.y) or 0.012, sv.z))
        for uc, ow, oh, sill in ops:                            # frames
            zb = KF + sill; zt = zb + oh; t = 0.05
            for (cu, cz_, su, sz) in ((uc - ow / 2 - t / 2, (zb + zt) / 2, t, oh + 2 * t), (uc + ow / 2 + t / 2, (zb + zt) / 2, t, oh + 2 * t),
                                      (uc, zt + t / 2, ow + 2 * t + 0.1, t), (uc, zb - t / 2, ow + 2 * t, t)):
                c = O + U * cu + Vector((0, 0, cz_)) + Nn * 0.03; sv = su * U + 0.04 * Nn + Vector((0, 0, sz))
                box(bmf, c, (abs(sv.x) or 0.04, abs(sv.y) or 0.04, sv.z))
            for side in (-1, 1):                                # leaves
                c = O + U * (uc + side * ow / 4) + Vector((0, 0, (zb + zt) / 2)) - Nn * 0.01
                sv = (ow / 2 - 0.008) * U + 0.03 * Nn + Vector((0, 0, oh - 0.01))
                box(bmf, c, (abs(sv.x) or 0.03, abs(sv.y) or 0.03, sv.z))
    add("k_walls", bmw, M_BOARD); add("k_frames", bmf, M_TRIM)
    bm = bmesh.new()
    for s_ in (-1, 1): box(bm, (cx, s_ * HY, KPLATE - 0.075), (L_ + 0.3, 0.15, 0.15))
    add("k_plate", bm, M_BEAM)
    # roof: a gable roof tucked under the main eave
    slK = math.hypot(1, KP)
    for s_ in (-1, 1):
        P = [Vector((HX - 0.3, s_ * KEY, K["eave"])), Vector((KXE, s_ * KEY, K["eave"])), Vector((KXE, 0, K["ridge"])),
             Vector((HX - 0.3, 0, K["ridge"]))]
        uv = [(p.x, (KEY - abs(p.y)) * slK) for p in P]
        if s_ < 0: P = P[::-1]; uv = uv[::-1]
        roof_quad("k_roof_%d" % s_, P, uv, M_TILE)
    bm = bmesh.new()
    cap((HX - 0.3, 0, K["ridge"] + 0.03), (KXE, 0, K["ridge"] + 0.03), 0.08)
    add("k_cap", bm, mat_plain("k_capm", (0.22, 0.055, 0.03), 0.7))
    bm = bmesh.new()
    for s_ in (-1, 1):
        beam(bm, (HX - 0.3, s_ * KEY, K["eave"] - 0.06), (KXE, s_ * KEY, K["eave"] - 0.06), 0.03, 0.14, Vector((0, -s_, 1)))
        beam(bm, (KXE, s_ * KEY, K["eave"] + 0.08), (KXE, 0, K["ridge"] + 0.08), 0.05, 0.18)     # bargeboards
    add("k_trim", bm, M_TRIM)
    # back stair: on the south (right) side, down from the kitchen door
    sx_ = HX + K["door_x"]                                    # x of the kitchen door
    bm = bmesh.new()
    top = Vector((sx_, -(HY + 0.10), KF)); bot = Vector((sx_, -(HY + 0.10 + K["stair_run"]), 0.10))
    for s_ in (-1, 1):
        beam(bm, bot + Vector((s_ * 0.475, 0, 0.05)), top + Vector((s_ * 0.475, 0, -0.05)), 0.05, 0.18)
    for i in range(1, 9):
        p = bot.lerp(top, i / 9.0); box(bm, (sx_, p.y, p.z), (0.9, 0.24, 0.035))
    for s_ in (-1, 1):
        for f in (0.0, 0.5, 1.0):
            p = bot.lerp(top, f); box(bm, (sx_ + s_ * 0.48, p.y, p.z + 0.475), (0.05, 0.05, 0.95))
        beam(bm, bot + Vector((s_ * 0.48, 0, 0.95)), top + Vector((s_ * 0.48, 0, 0.95)), 0.05, 0.05)
    add("k_stair", bm, M_TRIM)
    bm = bmesh.new(); box(bm, (sx_, bot.y - 0.25, 0.05), (1.3, 0.7, 0.10)); add("k_stair_pad", bm, M_CONC)

# ---------------------------------------------------------------- render setup (render_job.py sets engine/samples/res)
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = -0.3
w = bpy.data.worlds.new("sky"); sc.world = w; w.use_nodes = True
bgn = w.node_tree.nodes["Background"]
sky = w.node_tree.nodes.new("ShaderNodeTexSky")
try:
    sky.sky_type = "NISHITA"
except Exception: pass
try:
    sky.sun_elevation = math.radians(38); sky.sun_rotation = math.radians(215)
except Exception: pass
w.node_tree.links.new(sky.outputs["Color"], bgn.inputs["Color"]); bgn.inputs["Strength"].default_value = 0.12
sd = bpy.data.lights.new("sun", "SUN"); sd.energy = 3.0; sd.angle = math.radians(1.5)
so = bpy.data.objects.new("sun", sd); sc.collection.objects.link(so)
so.rotation_euler = (math.radians(52), 0, math.radians(215 - 180))

VIEWS = A.get("views") or ["W", "E", "N", "S", "SW", "NE", "under"]
CZ, ORT, KC = H["VIEW"]["cz"], H["VIEW"]["ortho"], H["VIEW"]["k"]; CX = H["VIEW"].get("cx", 0.0)
def cam(name, loc, tgt, ortho=None, lens=35):
    cd = bpy.data.cameras.new(name); c = bpy.data.objects.new(name, cd); sc.collection.objects.link(c)
    c.location = loc; c.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if ortho: cd.type = "ORTHO"; cd.ortho_scale = ortho
    else: cd.lens = lens
    cd.clip_end = 500
    return c
CAMS = {
    "W": lambda: cam("cW", (-40, 0, CZ), (0, 0, CZ), ORT), "E": lambda: cam("cE", (40, 0, CZ), (0, 0, CZ), ORT),
    "N": lambda: cam("cN", (CX, 40, CZ), (CX, 0, CZ), ORT), "S": lambda: cam("cS", (CX, -40, CZ), (CX, 0, CZ), ORT),
    "SW": lambda: cam("cSW", (CX - 12.5 * KC, -14.5 * KC, 2.2 * KC), (CX - 0.6, 0, 3.4 * KC), lens=28),
    "NE": lambda: cam("cNE", (CX + 13.5 * KC, 13.0 * KC, 6.0 * KC), (CX, 0, 3.4 * KC), lens=28),
    "under": lambda: cam("cU", (-9.0 * KC, -6.0 * KC, 1.2 * KC), (-2.5, 0, 1.6 * KC), lens=24),
}
if VIEWS == ["orbit"]:                                      # turntable: the camera circles the house once
    NF = int(A.get("frames", 240))
    piv = bpy.data.objects.new("orbit", None); sc.collection.objects.link(piv); piv.location = (CX, 0, 0)
    c = cam("cO", (0, 0, 0), (0, 1, 0), lens=28)
    R_, H_, T_ = 18.0 * KC, 4.2 * KC, Vector((0, 0, 3.1 * KC))
    c.location = (0, -R_, H_); c.rotation_euler = (T_ - Vector(c.location)).to_track_quat("-Z", "Y").to_euler()
    c.parent = piv; sc.camera = c
    a0 = math.radians(-35)
    piv.rotation_euler = (0, 0, a0); piv.keyframe_insert("rotation_euler", index=2, frame=1)
    piv.rotation_euler = (0, 0, a0 + 2 * math.pi * NF / (NF + 1)); piv.keyframe_insert("rotation_euler", index=2, frame=NF)
    act = piv.animation_data.action
    try:
        fcs = [fc for l in act.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
    except AttributeError:
        fcs = list(act.fcurves)
    for fc in fcs:
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    VIEWS = []
for i, v in enumerate(VIEWS):
    c = CAMS[v]()
    mk = sc.timeline_markers.new(v, frame=i + 1); mk.camera = c
    if i == 0: sc.camera = c
sc.frame_start, sc.frame_end = 1, max(1, len(VIEWS))

def export_glb(path):
    """GLB for the web: procedural colours become flat colours (glTF cannot carry Blender's procedural nodes)."""
    FLAT = {"tile": (0.24, 0.055, 0.026), "cap": (0.22, 0.055, 0.03)}
    for m in bpy.data.materials:
        b_ = m.node_tree.nodes.get("Principled BSDF")
        if b_ is None: continue
        inp = b_.inputs["Base Color"]
        col = FLAT.get(m.name)
        if col is None and inp.is_linked:
            src = inp.links[0].from_node
            if src.type == "VALTORGB":
                e = src.color_ramp.elements; col = tuple((e[0].color[i] + e[1].color[i]) / 2 for i in range(3))
        for l_ in list(inp.links): m.node_tree.links.remove(l_)
        for l_ in list(b_.inputs["Normal"].links): m.node_tree.links.remove(l_)
        if col: inp.default_value = (*col, 1)
    for o in bpy.data.objects:
        o.select_set(o.type == "MESH" and o.name != "ground")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True)

if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[-1].endswith(".glb"):
    export_glb(os.path.abspath(sys.argv[-1])); print("saved", sys.argv[-1])
if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[-1].endswith(".blend"):
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[-1]))
    print("saved", sys.argv[-1])
