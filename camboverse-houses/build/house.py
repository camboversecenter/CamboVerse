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
GX = [-4.75, -2.55, 0.0, 2.55, 4.75]        # post lines ក..ង : bays 2200 2550 2550 2200 (= 9500)
GY = [-2.75, 0.0, 2.75]                     # post lines 3..1 : bays 2750 2750 (= 5500)
POST = 0.15                                 # សសរ 150 x 150
FLOOR = 2.10                                # floor level +2100
PLATE = 4.80                                # wall plate (under the roof; drawings +4950 = top of plate/roof line)
RIDGE = 7.15                                # ridge +7150
OX, OY = 1.189, 0.759                       # roof overhang past the post lines: ends 1189, sides 759
EX, EY = 4.75 + OX, 2.75 + OY               # eave edge 5.939 x 3.509
PITCH = 0.82                                # long-side roof slope (end elevation: eave tip ~ +4.2 m, apex +7.15)
BX, BY = 2.50, 1.34                         # raised-gable (ឌឿង) break line, from the roof plan p100
ZE = RIDGE - PITCH * EY                     # eave edge height  ~4.27
ZB = RIDGE - PITCH * BY                     # break height       ~6.05 (drawings +6150)
DOOR_W, DOOR_H = 1.00, 2.10
BIGW = (0.80, 1.10); SMALLW = (0.50, 0.60); SILL = 0.45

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
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=400); add("ground", bm, M_SOIL, "site")
bm = bmesh.new()
for x in GX:
    for y in GY:
        box(bm, (x, y, 0.04), (0.32, 0.32, 0.08))           # top of the buried footing (ជើងតម្កល់ 450 at -0.4 m)
add("footings", bm, M_CONC)
bm = bmesh.new()
for x in GX:
    for y in GY:
        box(bm, (x, y, (0.08 + PLATE) / 2), (POST, POST, PLATE - 0.08))
add("posts", bm, M_POST)

# ---------------------------------------------------------------- floor structure
bm = bmesh.new()
ZB0 = FLOOR - 0.025 - 0.10                                   # under the joists
for x in GX:                                                  # cross beams (ធ្នឹមទទឹង) clamp each post line, both faces
    for s in (-1, 1):
        box(bm, (x + s * (POST / 2 + 0.025), 0, ZB0 - 0.075), (0.05, 5.5 + 0.35, 0.15))
for y in GY:                                                  # long beams (ធ្នឹមរនោច)
    for s in (-1, 1):
        box(bm, (0, y + s * (POST / 2 + 0.025), ZB0 - 0.075 - 0.15), (9.5 + 0.35, 0.05, 0.15))
n = 14
for i in range(n + 1):                                        # joists along x
    y = -2.75 + 5.5 * i / n
    box(bm, (0, y, ZB0 + 0.05), (9.5 + 0.10, 0.05, 0.10))
add("floor_frame", bm, M_BEAM)
bm = bmesh.new()
nb = int(5.6 / 0.2)
for i in range(nb):                                           # floor boards (ក្តារ) along x
    y = -2.80 + 0.2 * (i + 0.5)
    box(bm, (0, y, FLOOR - 0.0125), (9.6, 0.196, 0.025))
add("floor", bm, M_BOARD)
bm = bmesh.new()                                              # rim / skirt board round the floor
for s in (-1, 1):
    box(bm, (0, s * 2.84, FLOOR - 0.10), (9.75, 0.03, 0.22))
    box(bm, (s * 4.84, 0, FLOOR - 0.10), (0.03, 5.71, 0.22))
add("skirt", bm, M_TRIM)

# ---------------------------------------------------------------- openings (survey elevations p103-106)
# (wall, centre along wall, width, height, sill, kind)  wall: N/S long walls (u = x), W/E end walls (u = y)
OPEN = [
    ("S", -3.65, *BIGW, SILL, "win"), ("S", -1.275, *BIGW, SILL, "win"), ("S", 1.275, *BIGW, SILL, "win"),
    ("S", 3.65, *SMALLW, SILL, "win"),
    ("N", -3.65, *BIGW, SILL, "win"), ("N", -1.275, *BIGW, SILL, "win"), ("N", 1.275, *SMALLW, SILL, "win"),
    ("N", 3.65, *SMALLW, SILL, "win"),
    ("W", -0.62, DOOR_W, DOOR_H, 0.0, "door"), ("W", 1.375, *BIGW, SILL, "win"),
    ("E", -0.62, DOOR_W, DOOR_H, 0.0, "door"), ("E", 1.375, *SMALLW, SILL, "win"),
]
WALL_OFF = POST / 2 + 0.012                                   # boards on the outside face of the posts

def wall_frame(w):
    """returns origin, u axis (along wall), n (outward normal), length"""
    if w == "S": return Vector((0, -2.75 - WALL_OFF, 0)), Vector((1, 0, 0)), Vector((0, -1, 0)), 9.5
    if w == "N": return Vector((0, 2.75 + WALL_OFF, 0)), Vector((1, 0, 0)), Vector((0, 1, 0)), 9.5
    if w == "W": return Vector((-4.75 - WALL_OFF, 0, 0)), Vector((0, 1, 0)), Vector((-1, 0, 0)), 5.5
    return Vector((4.75 + WALL_OFF, 0, 0)), Vector((0, 1, 0)), Vector((1, 0, 0)), 5.5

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
for w in "SNWE":
    O, U, Nn, Lw = wall_frame(w)
    ops = [o for o in OPEN if o[0] == w]
    half = Lw / 2 + WALL_OFF + 0.012
    BW = 0.20                                                 # ក្តារជញ្ជាំង 200 x 12
    k = int(round(2 * half / BW))
    for i in range(k):
        u0 = -half + 2 * half * i / k; u1 = -half + 2 * half * (i + 1) / k
        # cut the board where it overlaps an opening (split the board's width at the opening edges)
        segs_u = sorted(set([u0, u1] + [v for o in ops for v in (o[1] - o[2] / 2, o[1] + o[2] / 2) if u0 < v < u1]))
        for a, b in zip(segs_u[:-1], segs_u[1:]):
            m_ = (a + b) / 2
            cuts = [(FLOOR + o[4], FLOOR + o[4] + o[3]) for o in ops if abs(m_ - o[1]) < o[2] / 2]
            for z0, z1 in intervals_minus(Z0, Z1, cuts):
                c = O + U * m_ + Vector((0, 0, (z0 + z1) / 2))
                s = (b - a - 0.003) * U + Vector((0, 0, z1 - z0)) + 0.012 * Nn
                box(bmw, c, (abs(s.x) or 0.012, abs(s.y) or 0.012, s.z))
        # batten (នីវ 35 x 12) over the joint
        if i > 0:
            for z0, z1 in intervals_minus(Z0, Z1, [(FLOOR + o[4] - 0.06, FLOOR + o[4] + o[3] + 0.06) for o in ops
                                                    if abs(u0 - o[1]) < o[2] / 2 + 0.06]):
                c = O + U * u0 + Nn * 0.012 + Vector((0, 0, (z0 + z1) / 2))
                s = 0.035 * U + 0.012 * Nn + Vector((0, 0, z1 - z0))
                box(bmb, c, (abs(s.x) or 0.012, abs(s.y) or 0.012, s.z))
add("walls", bmw, M_BOARD); add("battens", bmb, M_TRIM)

# wall plate, belt rail at floor level
bm = bmesh.new()
for s in (-1, 1):
    box(bm, (0, s * 2.75, PLATE - 0.075), (9.5 + 0.3, 0.15, 0.15))
    box(bm, (s * 4.75, 0, PLATE - 0.075), (0.15, 5.5 + 0.3, 0.15))
add("plate", bm, M_BEAM)

# window / door frames and leaves (closed, as drawn)
bmf = bmesh.new(); bms = bmesh.new()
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
add("frames", bmf, M_TRIM); add("leaves", bms, M_SHUT)

# ---------------------------------------------------------------- stair (p109: 9 steps, run 2000, width 1200, rails 950)
SY, SW, RUN = -0.62, 1.20, 2.00
X0 = -4.75 - 0.10                                             # top, at the floor edge
bm = bmesh.new()
top = Vector((X0, 0, FLOOR)); bot = Vector((X0 - RUN, 0, 0.10))
for s in (-1, 1):
    y = SY + s * (SW / 2 + 0.025)
    beam(bm, bot + Vector((0, y, 0.05)), top + Vector((0, y, -0.05)), 0.05, 0.18, Vector((0, 0, 1)))
for i in range(1, 10):
    f = i / 10.0
    p = bot.lerp(top, f)
    box(bm, (p.x, SY, p.z), (0.26, SW, 0.035))
for s in (-1, 1):                                             # handrails
    y = SY + s * (SW / 2 + 0.03)
    for f in (0.0, 0.5, 1.0):
        p = bot.lerp(top, f)
        box(bm, (p.x, y, p.z + 0.475), (0.05, 0.05, 0.95))
    beam(bm, bot + Vector((0, y, 0.95)), top + Vector((0, y, 0.95)), 0.05, 0.05)
    beam(bm, bot + Vector((0, y, 0.50)), top + Vector((0, y, 0.50)), 0.04, 0.04)
add("stair", bm, M_TRIM)
bm = bmesh.new(); box(bm, (bot.x - 0.25, SY, 0.05), (0.7, 1.6, 0.10)); add("stair_pad", bm, M_CONC)

# awning over the stair (lean-to on struts, elevations p105/p106)
bm = bmesh.new()
a0 = Vector((-4.75 - 0.10, 0, 3.95)); a1 = Vector((-4.75 - 1.90, 0, 3.25))
for s in (-1, 1):
    y = SY + s * 0.85
    beam(bm, a0 + Vector((0, y, 0)), a1 + Vector((0, y, 0)), 0.05, 0.08)
    beam(bm, Vector((-4.85, y, 3.0)), a0.lerp(a1, 0.6) + Vector((0, y, -0.04)), 0.04, 0.04)
add("awning_frame", bm, M_BEAM)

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

aw_len = (a1 - a0).length
roof_quad("awning", [Vector((a0.x, SY - 0.95, a0.z + 0.06)), Vector((a1.x - 0.15, SY - 0.95, a1.z + 0.06 - 0.055)),
                     Vector((a1.x - 0.15, SY + 0.95, a1.z + 0.06 - 0.055)), Vector((a0.x, SY + 0.95, a0.z + 0.06))],
          [(0, aw_len + 0.15), (0, 0), (1.9, 0), (1.9, aw_len + 0.15)], M_TILE, 0.02)

# ---------------------------------------------------------------- roof (roof plan p100, elevations p103-106)
def zl(y): return RIDGE - PITCH * abs(y)                      # long-side planes
SE = (ZB - ZE) / (EX - BX)                                    # end hip slope
def ze(x): return ZE + SE * (EX - abs(x))
GO = 0.18                                                     # upper roof overhangs the gable face
slopeL = math.hypot(1, PITCH); slopeE = math.hypot(1, SE)
for s in (-1, 1):                                             # long sides (continuous to the ridge)
    P = [(-EX, s * EY, ZE), (EX, s * EY, ZE), (BX, s * BY, ZB), (BX + GO, s * BY * (1 - 0) , ZB),
         (BX + GO, 0, RIDGE), (-BX - GO, 0, RIDGE), (-BX - GO, s * BY, ZB), (-BX, s * BY, ZB)]
    P = [Vector(p) for p in P]
    uvs = [(p.x, (EY - abs(p.y)) * slopeL) for p in P]
    if s < 0: P = P[::-1]; uvs = uvs[::-1]
    roof_quad("roof_%s" % ("N" if s > 0 else "S"), P, uvs, M_TILE)
for s in (-1, 1):                                             # hipped ends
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
cap((-BX - GO, 0, RIDGE + 0.03), (BX + GO, 0, RIDGE + 0.03), 0.09)
for sx in (-1, 1):
    for sy in (-1, 1):
        cap((sx * EX, sy * EY, ZE + 0.03), (sx * BX, sy * BY, ZB + 0.03))
    cap((sx * BX, -BY, ZB + 0.03), (sx * BX, BY, ZB + 0.03), 0.05)
add("caps", bm, mat_plain("cap", (0.22, 0.055, 0.03), 0.7))
bm = bmesh.new()
for s in (-1, 1):
    beam(bm, (-EX, s * EY, ZE - 0.06), (EX, s * EY, ZE - 0.06), 0.03, 0.16, Vector((0, -s, 1)))
    beam(bm, (s * EX, -EY, ZE - 0.06), (s * EX, EY, ZE - 0.06), 0.03, 0.16, Vector((-s, 0, 1)))
add("fascia", bm, M_TRIM)

# ---------------------------------------------------------------- gable (ហោ): pediment, bargeboards, ornaments
bmg = bmesh.new(); bmo = bmesh.new()
for s in (-1, 1):
    xg = s * BX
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
for sx in (-1, 1):
    for sy in (-1, 1):
        hook((sx * (EX + 0.02), sy * (EY + 0.02), ZE + 0.06), (sx, sy, 0))
        hook((sx * BX, sy * (BY + 0.02), ZB + 0.10), (0, sy, 0))
# ridge centrepiece (p105/p106: a fan-shaped ornament at mid-ridge)
for k_ in range(9):
    a = math.pi * k_ / 8
    beam(bm, (0, 0, RIDGE + 0.12), (0.30 * math.cos(a), 0, RIDGE + 0.12 + 0.26 * math.sin(a)), 0.03, 0.03)
for k_ in range(16):
    a0_ = math.pi * k_ / 16; a1_ = math.pi * (k_ + 1) / 16
    beam(bm, (0.30 * math.cos(a0_), 0, RIDGE + 0.12 + 0.26 * math.sin(a0_)),
         (0.30 * math.cos(a1_), 0, RIDGE + 0.12 + 0.26 * math.sin(a1_)), 0.04, 0.04)
add("finials", bm, M_ORN)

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
def cam(name, loc, tgt, ortho=None, lens=35):
    cd = bpy.data.cameras.new(name); c = bpy.data.objects.new(name, cd); sc.collection.objects.link(c)
    c.location = loc; c.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if ortho: cd.type = "ORTHO"; cd.ortho_scale = ortho
    else: cd.lens = lens
    cd.clip_end = 500
    return c
CAMS = {
    "W": lambda: cam("cW", (-40, 0, 3.7), (0, 0, 3.7), 14.5), "E": lambda: cam("cE", (40, 0, 3.7), (0, 0, 3.7), 14.5),
    "N": lambda: cam("cN", (0, 40, 3.7), (0, 0, 3.7), 14.5), "S": lambda: cam("cS", (0, -40, 3.7), (0, 0, 3.7), 14.5),
    "SW": lambda: cam("cSW", (-12.5, -14.5, 2.2), (-0.6, 0, 3.4), lens=28),
    "NE": lambda: cam("cNE", (13.5, 13.0, 6.0), (0, 0, 3.4), lens=28),
    "under": lambda: cam("cU", (-9.0, -6.0, 1.2), (-2.5, 0, 1.6), lens=24),
}
if VIEWS == ["orbit"]:                                      # turntable: the camera circles the house once
    NF = int(A.get("frames", 240))
    piv = bpy.data.objects.new("orbit", None); sc.collection.objects.link(piv); piv.location = (0, 0, 0)
    c = cam("cO", (0, 0, 0), (0, 1, 0), lens=28)
    R_, H_, T_ = 18.0, 4.2, Vector((0, 0, 3.1))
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
