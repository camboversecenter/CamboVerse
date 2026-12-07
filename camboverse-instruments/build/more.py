# more.py — the other instruments (loaded by instruments.py; same helpers, same rules). SPDX-License-Identifier: Apache-2.0

def join(name, objs):
    """Merge many small parts (pins, studs, cords) into one object, so the GLB stays light."""
    objs = [o for o in objs if o]
    if not objs: return None
    ctx = bpy.context
    for o in ctx.scene.objects: o.select_set(False)
    for o in objs: o.select_set(True)
    ctx.view_layer.objects.active = objs[0]; bpy.ops.object.join(); objs[0].name = name; objs[0].data.name = name
    return objs[0]

def disc(name, c, n, r, m, t=0.002, seg=None):
    return obj(name, xform(lathe([(0, r), (t, r)], seg or max(8, SEG // 2)), Matrix.Translation(c) @ align_z_to(n)), m)

def lacing(name, n, top, bot, m, r=0.0018, bulge=0.0, seg=4):
    """n cords from a ring (r_top, z_top) to a ring (r_bot, z_bot) about +Z; bulge pushes the middle out (barrels)."""
    (rt, zt_), (rb, zb_) = top, bot; parts = []
    for k in range(n):
        a = 2 * math.pi * k / n; pts = []
        for i in range(7):
            u = i / 6; rr = rt + (rb - rt) * u + bulge * math.sin(math.pi * u)
            pts.append((rr * math.cos(a), rr * math.sin(a), zt_ + (zb_ - zt_) * u))
        parts.append(tube_path(f"{name}{k}", pts, r, m, seg))
    return join(name, parts)

def holes(name, pts_normals, r, m):
    return join(name, [disc(f"{name}{i}", c, n, r, m, 0.0015) for i, (c, n) in enumerate(pts_normals)])

def place(o, M):
    o.matrix_world = M @ o.matrix_world; return o

def group(objs, M):
    for o in objs: place(o, M)

def objs_since(n0):
    return list(bpy.context.scene.objects)[n0:]

def smooth(pts, n=6):
    P_ = [Vector(p) for p in pts]; P_ = [P_[0]] + P_ + [P_[-1]]; out = []
    for i in range(1, len(P_) - 2):
        p0, p1, p2, p3 = P_[i - 1], P_[i], P_[i + 1], P_[i + 2]
        for k in range(n):
            t = k / n; out.append(0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return out + [P_[-2]]

def nobj(): return len(bpy.context.scene.objects)

# ================================================================ TRO SAU «ទ្រសោ»
def tro_sau():
    """Two-string fiddle, the higher of the pair with the tro ou: a hardwood tube body with a skin face, a long neck
    with a bone head, turned rosewood pegs."""
    WOOD = mat("redwood", (0.30, 0.12, 0.06), 0.35, tex="redwood_v.png"); BODY = mat("redwood_body", (0.32, 0.14, 0.07), 0.3, tex="redwood.png")
    BONE = mat("bone", (0.93, 0.89, 0.80), 0.4); PEG = mat("rosewood", (0.12, 0.06, 0.035), 0.35, tex="rosewood_v.png")
    SKIN = mat("skin", (0.8, 0.7, 0.55), 0.7, tex="skin.png"); STR = mat("string", (0.85, 0.85, 0.82), 0.3, 0.6)
    CORD = mat("red_cord", (0.75, 0.08, 0.08), 0.8); HAIR = mat("bow_hair", (0.93, 0.92, 0.88), 0.7)
    C = Vector((0, 0.01, 0.06)); Lb, Rb = 0.13, 0.047
    obj(P + "body", xform(lathe([(0, Rb), (Lb, Rb)], close=(False, False)), Matrix.Translation(C + Vector((0, Lb / 2, 0))) @ align_z_to((0, -1, 0))), BODY)
    obj(P + "skin", xform(lathe([(0, Rb - 0.002), (0.001, 0.0)]), Matrix.Translation(C + Vector((0, -Lb / 2 - 0.001, 0))) @ align_z_to((0, -1, 0))), SKIN)
    obj(P + "rim", xform(lathe([(0, Rb + 0.003), (0.012, Rb + 0.003)]), Matrix.Translation(C + Vector((0, -Lb / 2 + 0.002, 0))) @ align_z_to((0, -1, 0))), BONE)
    obj(P + "back_ring", xform(lathe([(0, Rb + 0.002), (0.006, Rb + 0.002)]), Matrix.Translation(C + Vector((0, Lb / 2 - 0.004, 0))) @ align_z_to((0, 1, 0))), BONE)
    obj(P + "neck", lathe([(-0.01, 0.006), (0.0, 0.009), (0.11, 0.0115), (0.62, 0.011)]), WOOD)
    obj(P + "collar", xform(lathe([(0, 0.013), (0.045, 0.012)]), Matrix.Translation((0, 0, 0.11))), BONE)
    hb = lathe([(0, 0.011), (0.10, 0.0125), (0.15, 0.0135), (0.155, 0.0)])
    for v in hb.verts: v.co.y += 1.6 * max(0.0, v.co.z - 0.09) ** 2 * 4
    obj(P + "head", xform(hb, Matrix.Translation((0, 0, 0.62))), BONE)
    for i, z in enumerate((0.59, 0.52)):
        pr = [(0, 0.005), (0.03, 0.006), (0.04, 0.009), (0.05, 0.006), (0.075, 0.01), (0.09, 0.012), (0.105, 0.007), (0.12, 0.004), (0.135, 0.002), (0.14, 0.0)]
        obj(P + f"peg{i + 1}", xform(lathe(pr), Matrix.Translation((-0.03, 0, z)) @ align_z_to((1, 0, 0))), PEG)
    br = C + Vector((0, -Lb / 2 - 0.006, -0.012))
    obj(P + "bridge", xform(lathe([(0, 0.003), (0.01, 0.003)], 8), Matrix.Translation(br + Vector((-0.005, 0, 0))) @ align_z_to((1, 0, 0))), BONE)
    for i, (z, dx) in enumerate(((0.59, -0.003), (0.52, 0.003))):
        tube_path(P + f"string{i + 1}", [(dx, -0.0115, z), (dx, -0.013, 0.34), (dx * 1.2, br.y - 0.002, br.z + 0.003), (dx, -0.06, 0.012)], 0.0005, STR, 6)
    obj(P + "loop", xform(lathe([(0, 0.013), (0.01, 0.013)], SEG), Matrix.Translation((0, -0.002, 0.34))), CORD)
    bs = [(-0.06 + 0.035 * (1 - t) ** 3, -0.013, 0.02 + 0.82 * t) for t in [i / 16 for i in range(17)]]
    tube_path(P + "bow_stick", bs, 0.005, WOOD); rod(P + "bow_hair", (0.0, -0.013, 0.05), (0.0, -0.013, 0.78), 0.002, HAIR, 6)
    rod(P + "bow_frog", (-0.055, -0.013, 0.78), (0.0, -0.013, 0.78), 0.0035, BONE)

# ================================================================ SKOR DAI «ស្គរដៃ ឬ ស្គរដី»
def skor_dai():
    """Goblet hand drum: turned wood with a flared foot, a round bowl under a skin head, laced with cords."""
    WOOD = mat("redwood", (0.42, 0.16, 0.06), 0.25, tex="redwood_v.png"); SKIN = mat("skin", (0.8, 0.7, 0.55), 0.7, tex="skin.png")
    CORD = mat("lacing", (0.90, 0.90, 0.88), 0.6)
    pr = [(0, 0.0), (0.0, 0.10), (0.012, 0.102), (0.03, 0.09), (0.07, 0.066), (0.16, 0.052), (0.21, 0.054), (0.225, 0.065), (0.235, 0.06),
          (0.25, 0.08), (0.28, 0.11), (0.31, 0.125), (0.345, 0.122), (0.37, 0.11), (0.385, 0.105)]
    obj(P + "body", lathe(pr), WOOD)
    for z in (0.03, 0.045, 0.19, 0.205): obj(P + f"ring{int(z * 1000)}", xform(lathe([(0, 0.0), (0, 0.0)], 4), Matrix.Translation((0, 0, z))), WOOD) if False else None
    obj(P + "head", xform(lathe([(0, 0.108), (0.004, 0.107), (0.006, 0.0)]), Matrix.Translation((0, 0, 0.385))), SKIN)
    obj(P + "hoop", xform(lathe([(0, 0.110), (0.008, 0.110)]), Matrix.Translation((0, 0, 0.382))), CORD)
    lacing(P + "lacing", 36 if SEG > 20 else 18, (0.111, 0.386), (0.095, 0.25), CORD, bulge=0.034)
    obj(P + "lace_ring", xform(lathe([(0, 0.082), (0.008, 0.082)]), Matrix.Translation((0, 0, 0.248))), CORD)

# ================================================================ KHIM «ឃឹម»
def khim():
    """Hammered dulcimer: a trapezoid box (14 courses of 3 strings over two long bridges), two carved rosettes, tuning
    pins on the right; the lid lies open behind; two bamboo hammers."""
    DARK = mat("teak", (0.30, 0.14, 0.06), 0.35, tex="redwood.png"); TOP = mat("soundboard", (0.62, 0.45, 0.28), 0.5, tex="lightwood.png")
    BR = mat("bridge", (0.22, 0.10, 0.05), 0.4); METAL = mat("brass", (0.80, 0.62, 0.30), 0.3, 1.0); STR = mat("string", (0.85, 0.85, 0.82), 0.3, 0.8)
    HAM = mat("bamboo", (0.75, 0.62, 0.40), 0.5, tex="bamboo.png"); TIP = mat("leather", (0.15, 0.1, 0.07), 0.8)
    Lb, Lf, D, H0, H1 = 0.86, 0.70, 0.36, 0.03, 0.12
    def outline(scale=1.0, wav=0.008):
        pts = []
        for i in range(41): u = i / 40; x = (-Lf / 2 + Lf * u); pts.append((x, -D / 2 + wav * math.sin(u * math.pi * 8)))
        for i in range(9): u = i / 8; pts.append((Lf / 2 + (Lb - Lf) / 2 * u, -D / 2 + D * u))
        for i in range(41): u = i / 40; x = (Lb / 2 - Lb * u); pts.append((x, D / 2 + wav * math.sin(u * math.pi * 8)))
        for i in range(1, 8): u = i / 8; pts.append((-Lb / 2 + (Lb - Lf) / 2 * u, D / 2 - D * u))
        return [(x * scale, y * scale) for x, y in pts]
    def slab(name, pts, z0, z1, m, uvs=True):
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new(); vs = [bm.verts.new((x, y, z0)) for x, y in pts]; f = bm.faces.new(vs)
        ext = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, 0, z1 - z0), verts=[e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)])
        for f in bm.faces:
            for lp in f.loops: lp[uvl].uv = (lp.vert.co.x + 0.5, lp.vert.co.y + 0.5 + lp.vert.co.z)
        bm.normal_update(); return obj(name, bm, m, smooth=False)
    slab(P + "box", outline(), H0, H1, DARK); slab(P + "soundboard", outline(0.93, 0.0), H1, H1 + 0.004, TOP)
    for i, x in enumerate((-0.07, 0.09)):
        disc(P + f"rosette{i + 1}", (x, 0.0, H1 + 0.004), (0, 0, 1), 0.035, METAL, 0.003)
    for k, x in enumerate((-0.17, 0.16)):
        box(P + f"bridge{k + 1}", (x, 0, H1 + 0.012), (0.012, D * 0.86, 0.012), BR)
    zs = H1 + 0.02; strs, pins = [], []
    for c in range(14):
        y = -D * 0.40 + D * 0.80 * c / 13; xl = -Lb / 2 + 0.06 + (Lb - Lf) / 2 * (0.5 - y / D) * 0.0; xr = Lf / 2 + (Lb - Lf) / 2 * (y / D + 0.5) - 0.04
        xl = -(Lf / 2 + (Lb - Lf) / 2 * (y / D + 0.5)) + 0.04
        for s in range(3):
            yy = y + (s - 1) * 0.004
            strs.append(rod(P + f"s{c}_{s}", (xl, yy, zs - 0.006), (xr, yy, zs - 0.006), 0.0005, STR, 4))
            pins.append(rod(P + f"pin{c}_{s}", (xr + 0.01, yy, H1 + 0.004), (xr + 0.01, yy, H1 + 0.02), 0.0022, METAL, 6))
            pins.append(rod(P + f"hitch{c}_{s}", (xl - 0.008, yy, H1 + 0.004), (xl - 0.008, yy, H1 + 0.012), 0.0018, METAL, 6))
    join(P + "strings", strs); join(P + "pins", pins)
    n0 = nobj(); slab(P + "lid", outline(1.0), 0.0, 0.025, DARK); box(P + "lid_lining", (0, 0, 0.026), (Lf * 0.85, D * 0.8, 0.002), TOP)
    group(objs_since(n0), Matrix.Translation((0, D / 2 + 0.02, H0)) @ Matrix.Rotation(math.radians(-100), 4, "X") @ Matrix.Translation((0, -D / 2, 0)))
    for i, x in enumerate((-0.05, 0.05)):
        rod(P + f"hammer{i + 1}", (x, -0.05, H1 + 0.03), (x + 0.12, -0.30, H1 + 0.03), 0.003, HAM, 6)
        disc(P + f"hammer{i + 1}_tip", (x - 0.002, -0.04, H1 + 0.03), (0.12, -0.25, 0), 0.007, TIP, 0.012)
    for i, (x, y) in enumerate(((-0.30, -0.12), (0.30, -0.12), (-0.36, 0.12), (0.36, 0.12))):
        obj(P + f"foot{i + 1}", xform(lathe([(0, 0.016), (0.03, 0.013)]), Matrix.Translation((x, y, 0))), DARK)

# ================================================================ RONEAT THUNG «រនាតធុង (រនាតធំ)»
def roneat_thung():
    """Low xylophone: 16 bamboo keys on cords over a box-shaped trough with a shallow curve and rounded ear-shaped end
    boards, on four turned feet."""
    WOOD = mat("rosewood", (0.12, 0.06, 0.035), 0.3, tex="rosewood.png"); KEY = mat("key_bamboo", (0.70, 0.48, 0.26), 0.45, tex="keys_bamboo.png")
    TRIM = mat("trim", (0.80, 0.62, 0.30), 0.35, 0.6); CORD = mat("cord", (0.88, 0.85, 0.75), 0.8); HEAD = mat("mallet_head", (0.08, 0.07, 0.07), 0.8)
    HL, NX = 0.60, 30; zt = lambda x: 0.31 + 0.05 * (x / HL) ** 2; zb = lambda x: 0.07 + 0.015 * (x / HL) ** 2; wt, wb = 0.30, 0.26
    xs = [-HL + 2 * HL * i / NX for i in range(NX + 1)]
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
    rows = [[bm.verts.new((x, -wt / 2, zt(x))), bm.verts.new((x, -wb / 2, zb(x))), bm.verts.new((x, wb / 2, zb(x))), bm.verts.new((x, wt / 2, zt(x)))] for x in xs]
    for i in range(NX):
        for a_, b_ in ((0, 1), (1, 2), (2, 3)):
            f = bm.faces.new((rows[i][a_], rows[i + 1][a_], rows[i + 1][b_], rows[i][b_]))
            for lp, (du, dv) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uvl].uv = ((i + du) / NX, dv)
    obj(P + "body", bm, WOOD, smooth=False)
    for s in (-1, 1):
        tube_path(P + f"rim_top_{'front' if s < 0 else 'back'}", [(x, s * wt / 2, zt(x)) for x in xs], 0.007, TRIM)
        tube_path(P + f"rim_bottom_{'front' if s < 0 else 'back'}", [(x, s * wb / 2, zb(x)) for x in xs], 0.005, TRIM)
    for s, nm in ((-1, "left"), (1, "right")):
        z0 = zt(HL); pts = [(-wb / 2, zb(HL))] + [(-wt / 2 - 0.01 * math.sin(math.pi * t), z0 - 0.05 + 0.12 * t) for t in [i / 6 for i in range(7)]]
        pts += [(-0.15 * math.cos(math.pi * k / 12), z0 + 0.07 + 0.09 * math.sin(math.pi * k / 12)) for k in range(1, 12)]
        pts += [(-y, z) for y, z in reversed(pts[1:8])] + [(wb / 2, zb(HL))]
        lean = lambda z: s * 0.25 * max(0.0, z - z0 + 0.05) ** 1.2
        bm = bmesh.new(); vs = [bm.verts.new((0, y, z)) for y, z in pts]; f = bm.faces.new(vs)
        ext = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0.03 * s, 0, 0), verts=[e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)])
        for v in bm.verts: v.co.x += s * (HL - 0.01) + lean(v.co.z)
        bm.normal_update(); obj(P + f"end_{nm}", bm, WOOD, smooth=False)
        tube_path(P + f"end_{nm}_rim", [(s * (HL + 0.022) + lean(z), y, z) for y, z in pts], 0.007, TRIM)
        disc(P + f"end_{nm}_hook", (s * (HL + 0.024) + lean(z0 + 0.06), 0, z0 + 0.06), (s, 0, 0), 0.02, TRIM, 0.004)
    for i, (x, y) in enumerate(((-HL + 0.08, -0.10), (-HL + 0.08, 0.10), (HL - 0.08, -0.10), (HL - 0.08, 0.10))):
        obj(P + f"foot{i + 1}", xform(lathe([(0, 0.022), (0.012, 0.026), (0.03, 0.018), (0.05, 0.024), (0.06, 0.02)]), Matrix.Translation((x, y, zb(x) - 0.06))), WOOD)
    NK, gap = 16, 0.006; span = 2 * (HL - 0.05); wk = (span - gap * (NK - 1)) / NK
    for k in range(NK):
        x = -span / 2 + wk / 2 + k * (wk + gap); L = 0.40 - 0.06 * k / (NK - 1)
        rot = Matrix.Rotation(-math.atan((zt(x + 0.01) - zt(x - 0.01)) / 0.02), 4, "Y")
        box(P + f"key{k + 1:02d}", (x, 0, zt(x) + 0.03), (wk, L, 0.026), KEY, rot)
    for s in (-1, 1):
        yc = s * 0.12
        tube_path(P + f"cord_{'front' if s < 0 else 'back'}", [(-HL - 0.02, yc, zt(HL) + 0.06)] + [(x, yc, zt(x) + 0.03) for x in xs[2:-2]] + [(HL + 0.02, yc, zt(HL) + 0.06)], 0.0018, CORD, 6)
    for i, dx in enumerate((-0.05, 0.05)):
        rod(P + f"mallet{i + 1}_stick", (dx, -0.34, 0.02), (dx + 0.06, -0.66, 0.007), 0.006, KEY)
        obj(P + f"mallet{i + 1}_head", xform(lathe([(-0.03, 0.0), (-0.022, 0.03), (0.022, 0.03), (0.03, 0.0)]), Matrix.Translation((dx - 0.003, -0.33, 0.03)) @ align_z_to((0.19, -1, 0))), HEAD)

# ================================================================ RONEAT DEK «រនាតដែក»
def roneat_dek():
    """Metal xylophone: 21 bronze/iron bars lying on cushioned rails in a long rectangular wooden box on short legs,
    turned finials at the four corners; two mallets with soft heads."""
    WOOD = mat("redwood", (0.42, 0.16, 0.06), 0.3, tex="redwood.png"); BAR = mat("bronze", (0.50, 0.46, 0.28), 0.4, 0.9)
    TRIM = mat("trim", (0.85, 0.72, 0.45), 0.4, 0.3); HEAD = mat("mallet_red", (0.75, 0.10, 0.08), 0.7); STICK = mat("bamboo", (0.75, 0.62, 0.40), 0.5, tex="bamboo.png")
    L, W, z0, z1 = 1.04, 0.30, 0.07, 0.22
    box(P + "box_front", (0, -W / 2 + 0.01, (z0 + z1) / 2), (L, 0.02, z1 - z0), WOOD); box(P + "box_back", (0, W / 2 - 0.01, (z0 + z1) / 2), (L, 0.02, z1 - z0), WOOD)
    box(P + "box_left", (-L / 2 + 0.01, 0, (z0 + z1) / 2), (0.02, W, z1 - z0), WOOD); box(P + "box_right", (L / 2 - 0.01, 0, (z0 + z1) / 2), (0.02, W, z1 - z0), WOOD)
    box(P + "box_bottom", (0, 0, z0 + 0.008), (L, W, 0.016), WOOD)
    for s in (-1, 1):
        box(P + f"trim_{'front' if s < 0 else 'back'}", (0, s * (W / 2 + 0.001), z1 - 0.012), (L - 0.04, 0.003, 0.008), TRIM)
        box(P + f"rail_{'front' if s < 0 else 'back'}", (0, s * 0.085, z1 - 0.004), (L - 0.08, 0.018, 0.012), TRIM)
    NK, gap = 21, 0.004; span = L - 0.08; wk = (span - gap * (NK - 1)) / NK
    bars = [box(P + f"bar{k + 1:02d}", (-span / 2 + wk / 2 + k * (wk + gap), 0, z1 + 0.006), (wk, 0.24 - 0.04 * k / (NK - 1), 0.006), BAR) for k in range(NK)]
    for i, (x, y) in enumerate(((-L / 2 + 0.02, -W / 2 + 0.02), (-L / 2 + 0.02, W / 2 - 0.02), (L / 2 - 0.02, -W / 2 + 0.02), (L / 2 - 0.02, W / 2 - 0.02))):
        obj(P + f"post{i + 1}", xform(lathe([(0, 0.02), (0.03, 0.022), (0.05, 0.015), (0.07, 0.024), (0.085, 0.02), (0.10, 0.012), (0.11, 0.016), (0.125, 0.0)]), Matrix.Translation((x, y, z1 - 0.01))), WOOD)
        obj(P + f"leg{i + 1}", xform(lathe([(0, 0.016), (0.02, 0.02), (0.045, 0.014), (0.07, 0.02)]), Matrix.Translation((x, y, 0))), WOOD)
    for i, dy in enumerate((-0.03, 0.0)):
        rod(P + f"mallet{i + 1}_stick", (-0.30, -0.30 + dy, 0.008), (0.05, -0.32 + dy, 0.008), 0.004, STICK, 6)
        obj(P + f"mallet{i + 1}_head", xform(lathe([(-0.012, 0.0), (-0.008, 0.016), (0.008, 0.016), (0.012, 0.0)]), Matrix.Translation((-0.31, -0.30 + dy, 0.016)) @ align_z_to((1, 0, 0))), HEAD)

# ================================================================ CHHAP «ឆាប» and CHHING «ឈឹង»
def chhap():
    """A pair of flat cymbals with a small central dome, tied together with a cord through the domes."""
    BR = mat("bronze_patina", (0.62, 0.52, 0.32), 0.35, 1.0); CORD = mat("cord", (0.95, 0.95, 0.93), 0.8)
    pr = [(0.017, 0.0), (0.016, 0.018), (0.012, 0.026), (0.004, 0.034), (0.0, 0.078), (-0.002, 0.078), (0.002, 0.034), (0.010, 0.026), (0.013, 0.018), (0.014, 0.004)]
    a_ = obj(P + "cymbal1", xform(lathe(pr, close=(False, False)), Matrix.Translation((-0.06, 0, 0.002))), BR)
    b_ = obj(P + "cymbal2", xform(lathe(pr, close=(False, False)), Matrix.Translation((0.07, 0.02, 0.05)) @ Matrix.Rotation(math.radians(70), 4, "Y")), BR)
    tube_path(P + "cord", smooth([(-0.06, 0, 0.02), (-0.075, 0.03, 0.07), (-0.03, 0.08, 0.10), (0.04, 0.06, 0.09), (0.085, 0.02, 0.05)]), 0.0025, CORD, 6)
    obj(P + "knot", xform(lathe([(-0.006, 0.0), (0.0, 0.008), (0.006, 0.0)], 8), Matrix.Translation((-0.06, 0, -0.002))), CORD)

def chhing():
    """A pair of small, thick cup cymbals tied with a cord; the beat-keeper of the orchestra."""
    BR = mat("bronze", (0.70, 0.55, 0.30), 0.3, 1.0); CORD = mat("cord", (0.92, 0.90, 0.82), 0.8)
    pr = [(0.03, 0.0), (0.03, 0.008), (0.027, 0.016), (0.022, 0.024), (0.012, 0.030), (0.004, 0.032), (0.0, 0.033), (-0.002, 0.031), (0.002, 0.029), (0.010, 0.027), (0.019, 0.021), (0.025, 0.014), (0.028, 0.006)]
    obj(P + "cup1", xform(lathe(pr), Matrix.Translation((-0.04, 0, -0.0)) @ Matrix.Rotation(math.pi, 4, "X") @ Matrix.Translation((0, 0, -0.03))), BR)
    obj(P + "cup2", xform(lathe(pr), Matrix.Translation((0.035, 0.01, 0.0))), BR)
    for i, v in enumerate((-0.03, 0.03)): obj(P + f"ring{i + 1}", xform(lathe([(0, 0.034), (0.003, 0.034)]), Matrix.Translation((v * 1.2, 0, 0.012))), BR) if False else None
    tube_path(P + "cord", smooth([(-0.04, 0, 0.003), (-0.045, 0.035, 0.03), (0.0, 0.06, 0.05), (0.035, 0.01, 0.032)]), 0.0025, CORD, 6)
    obj(P + "knot", xform(lathe([(-0.006, 0.0), (0.0, 0.009), (0.008, 0.0)], 8), Matrix.Translation((-0.04, 0, -0.004))), CORD)

# ================================================================ KONG VONG «គងវង់»
def kong_vong(Ro, Ri, n, g0, g1, z_g, dark):
    """Gong circle: two rattan rings joined by turned spindles, open at the back (the player sits inside and enters
    there), n bossed gongs tied flat between the rings, the largest at the player's left."""
    WOOD = mat("frame_wood", (0.22, 0.10, 0.05) if dark else (0.36, 0.16, 0.07), 0.4, tex="redwood_v.png"); RATTAN = mat("rattan", (0.55, 0.32, 0.12), 0.5)
    GONG = mat("gong_bronze", (0.72, 0.58, 0.32), 0.3, 1.0); CORD = mat("cord", (0.88, 0.85, 0.75), 0.8)
    gap = math.radians(50); a0, a1 = math.pi / 2 + gap / 2, math.pi / 2 + 2 * math.pi - gap / 2      # opening toward +Y
    arc = lambda R, z: [(R * math.cos(a0 + (a1 - a0) * i / 60), R * math.sin(a0 + (a1 - a0) * i / 60), z) for i in range(61)]
    for nm, R in (("outer", Ro), ("inner", Ri)):
        for zz, tag in ((0.05, "low"), (z_g, "high")): tube_path(P + f"ring_{nm}_{tag}", arc(R, zz), 0.012, RATTAN)
        sp = []
        for i in range(int(24 * R / 0.5) + 1):
            a = a0 + (a1 - a0) * i / int(24 * R / 0.5); c = Vector((R * math.cos(a), R * math.sin(a), 0.05))
            sp.append(obj(P + f"sp_{nm}{i}", xform(lathe([(0, 0.011), (0.03, 0.016), (0.06, 0.012), (0.10, 0.017), (z_g - 0.05, 0.011)], 8), Matrix.Translation(c)), WOOD))
        join(P + f"spindles_{nm}", sp)
    for s, a in (("left", a1), ("right", a0)):
        c = Vector((((Ro + Ri) / 2) * math.cos(a), ((Ro + Ri) / 2) * math.sin(a), z_g + 0.02))
        t = Vector((-math.sin(a), math.cos(a), 0))
        box(P + f"end_{s}", c + Vector((0, 0, 0.03)), (0.05, Ro - Ri + 0.08, 0.05), WOOD, Matrix.Rotation(a, 4, "Z"))
        for k, R in enumerate((Ri, Ro)):
            obj(P + f"end_{s}_post{k}", xform(lathe([(0, 0.012), (0.05, 0.016), (0.09, 0.008), (0.11, 0.012), (0.13, 0.0)], 8), Matrix.Translation((R * math.cos(a), R * math.sin(a), z_g))), WOOD)
    gs, ties = [], []
    for k in range(n):
        u = (k + 0.5) / n; a = a1 - (a1 - a0) * u; g = g0 + (g1 - g0) * u; R = (Ro + Ri) / 2
        c = Vector((R * math.cos(a), R * math.sin(a), z_g + 0.005))
        pr = [(0.0, g), (0.045 * g / 0.07, g), (0.05 * g / 0.07, g * 0.97), (0.05 * g / 0.07, g * 0.42), (0.064 * g / 0.07, g * 0.36), (0.074 * g / 0.07, g * 0.2), (0.076 * g / 0.07, 0.0)]
        gs.append(obj(P + f"gong{k + 1:02d}", xform(lathe(pr), Matrix.Translation(c - Vector((0, 0, 0.03)))), GONG))
        for side in (-1, 1):
            d = Vector((math.cos(a), math.sin(a), 0))
            ties.append(tube_path(P + f"tie{k}_{side}", [c + d * side * g * 0.9 + Vector((0, 0, 0.012)), c + d * side * ((Ro - Ri) / 2) + Vector((0, 0, -0.005))], 0.0015, CORD, 4))
    join(P + "ties", ties)
    for i, dx in enumerate((-0.04, 0.04)):
        rod(P + f"mallet{i + 1}_stick", (dx, -0.05, 0.02), (dx + 0.03, -0.27, 0.02), 0.005, WOOD, 6)
        disc(P + f"mallet{i + 1}_head", (dx - 0.001, -0.04, 0.02), (0.13, -1, 0), 0.026, mat("mallet_pad", (0.85, 0.80, 0.70), 0.8), 0.02)

def kong_vong_toch(): kong_vong(0.56, 0.38, 16, 0.068, 0.058, 0.24, False)
def kong_vong_thom(): kong_vong(0.68, 0.48, 16, 0.088, 0.072, 0.26, True)

# ================================================================ TAKHE «តាខេ»
def takhe():
    """Floor zither: a long hollow body (a wide resonator joined to a narrower neck), 11 high frets, 3 strings, three
    lateral tuning pegs at the right end, on small feet."""
    WOOD = mat("lightwood", (0.62, 0.36, 0.17), 0.35, tex="lightwood.png"); BONE = mat("bone", (0.93, 0.89, 0.80), 0.4)
    DARK = mat("rosewood", (0.12, 0.06, 0.035), 0.35, tex="rosewood_v.png"); STR = mat("string", (0.85, 0.85, 0.82), 0.3, 0.6)
    pts = []
    for i in range(25):
        a = math.pi / 2 + math.pi * i / 24; pts.append((-0.42 + 0.20 * math.cos(a), 0.15 * math.sin(a)))
    pts += [(-0.20, -0.14), (-0.08, -0.09), (0.62, -0.085), (0.66, -0.06), (0.66, 0.06), (0.62, 0.085), (-0.08, 0.09), (-0.20, 0.14)]
    z0, z1 = 0.035, 0.15
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new(); vs = [bm.verts.new((x, y, z0)) for x, y in pts]; f = bm.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, 0, z1 - z0), verts=[e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)])
    for f in bm.faces:
        for lp in f.loops: lp[uvl].uv = (lp.vert.co.x + 0.7, lp.vert.co.y + 0.5 + lp.vert.co.z)
    bm.normal_update(); obj(P + "body", bm, WOOD, smooth=False)
    tube_path(P + "inlay", [(x, y, z1 + 0.001) for x, y in pts] + [(pts[0][0], pts[0][1], z1 + 0.001)], 0.003, BONE, 6)
    for k in range(11):
        x = -0.02 + 0.48 * k / 10; h = 0.012 + 0.024 * k / 10
        box(P + f"fret{k + 1:02d}", (x, 0, z1 + h / 2), (0.008, 0.07, h), BONE)
    box(P + "bridge", (-0.46, 0, z1 + 0.012), (0.012, 0.06, 0.024), BONE); box(P + "tail", (-0.58, 0, z1 + 0.006), (0.02, 0.07, 0.012), DARK)
    box(P + "nut", (0.53, 0, z1 + 0.045), (0.012, 0.07, 0.09), DARK)
    for i, (x, y) in enumerate(((0.56, -1), (0.60, 1), (0.64, -1))):
        obj(P + f"peg{i + 1}", xform(lathe([(0, 0.007), (0.05, 0.009), (0.06, 0.011), (0.08, 0.008), (0.10, 0.01), (0.12, 0.0)]), Matrix.Translation((x, -y * 0.03, z1 + 0.04)) @ align_z_to((0, y * -1, 0.25))), BONE)
    for i, y in enumerate((-0.02, 0.0, 0.02)):
        tube_path(P + f"string{i + 1}", [(-0.58, y, z1 + 0.012), (-0.46, y, z1 + 0.026), (0.53, y, z1 + 0.04), (0.56 + 0.04 * i, y * 0.5, z1 + 0.04)], 0.0006, STR, 4)
    for i, (x, y) in enumerate(((-0.52, -0.08), (-0.52, 0.08), (-0.25, 0.0), (0.58, -0.05), (0.58, 0.05))):
        obj(P + f"foot{i + 1}", xform(lathe([(0, 0.014), (z0, 0.012)]), Matrix.Translation((x, y, 0))), DARK)

# ================================================================ DRUMS: SAMPHO, THOM, YIKE, CHHAYAM
def barrel(name, L, re, rm, m_body, m_skin, seg_axis=24):
    pr = [(-L / 2 + L * i / seg_axis, re + (rm - re) * math.sin(math.pi * i / seg_axis)) for i in range(seg_axis + 1)]
    o = obj(name, lathe(pr, close=(False, False)), m_body)
    obj(name + "_head1", xform(lathe([(0, re), (0.002, 0.0)]), Matrix.Translation((0, 0, L / 2))), m_skin)
    obj(name + "_head2", xform(lathe([(0, re), (0.002, 0.0)]), Matrix.Translation((0, 0, -L / 2)) @ Matrix.Rotation(math.pi, 4, "X")), m_skin)
    return o

def skor_sampho():
    """Two-headed barrel drum lying on a wooden stand, laced end to end with thongs and bound by a woven band;
    played with both hands. One head is a little larger."""
    WOOD = mat("lightwood", (0.62, 0.36, 0.17), 0.3, tex="lightwood_v.png"); SKIN = mat("skin", (0.8, 0.7, 0.55), 0.7, tex="skin.png")
    LACE = mat("lacing", (0.92, 0.90, 0.85), 0.6); STAND = mat("stand_wood", (0.40, 0.18, 0.08), 0.35, tex="redwood.png")
    n0 = nobj(); L = 0.50
    barrel(P + "body", L, 0.125, 0.15, WOOD, SKIN)
    obj(P + "hoop1", xform(lathe([(0, 0.13), (0.012, 0.13)]), Matrix.Translation((0, 0, L / 2 - 0.012))), LACE)
    obj(P + "hoop2", xform(lathe([(0, 0.13), (0.012, 0.13)]), Matrix.Translation((0, 0, -L / 2))), LACE)
    lacing(P + "lacing", 40 if SEG > 20 else 20, (0.133, L / 2 - 0.006), (0.133, -L / 2 + 0.006), LACE, r=0.0022, bulge=0.025)
    obj(P + "band", xform(lathe([(-0.05, 0.159), (0.05, 0.159)], close=(False, False)), Matrix.Translation((0, 0, 0.02))), LACE)
    tube_path(P + "handle", [(0.13, 0, L / 2 - 0.02), (0.20, 0, L / 2 - 0.04), (0.22, 0, L / 2 - 0.12), (0.155, 0, L / 2 - 0.15)], 0.006, LACE, 6)
    group(objs_since(n0), Matrix.Translation((0, 0, 0.32)) @ Matrix.Rotation(math.pi / 2, 4, "Y"))
    box(P + "stand_base", (0, 0, 0.02), (0.44, 0.24, 0.04), STAND)
    for s in (-1, 1):
        box(P + f"stand_post{'L' if s < 0 else 'R'}", (s * 0.15, 0, 0.11), (0.05, 0.06, 0.16), STAND)
        box(P + f"stand_cradle{'L' if s < 0 else 'R'}", (s * 0.15, 0, 0.19), (0.06, 0.26, 0.04), STAND)

def skor_thom():
    """A pair of large barrel drums, red lacquer with gold bands and a gold sun medallion, studded heads; each rests
    tilted on a wooden A-frame stand and is struck with sticks."""
    BODY = mat("red_lacquer", (0.35, 0.06, 0.05), 0.2, tex="redlac_gold.png"); SKIN = mat("skin_dark", (0.20, 0.13, 0.08), 0.6)
    GOLD = mat("gold", (0.80, 0.62, 0.20), 0.3, 1.0); STUD = mat("stud", (0.05, 0.05, 0.05), 0.3, 0.8); STAND = mat("stand_wood", (0.32, 0.12, 0.06), 0.3, tex="redwood_v.png")
    for d, (x, tilt) in enumerate(((-0.36, 35), (0.36, 35))):
        n0 = nobj(); L, re, rm = 0.46, 0.21, 0.24; nm = P + f"drum{d + 1}"
        barrel(nm, L, re, rm, BODY, SKIN)
        st = [obj(nm + f"_stud{k}", xform(lathe([(0, 0.006), (0.004, 0.0)], 6), Matrix.Translation(((re + 0.006) * math.cos(2 * math.pi * k / 28), (re + 0.006) * math.sin(2 * math.pi * k / 28), zz)) @ align_z_to((math.cos(2 * math.pi * k / 28), math.sin(2 * math.pi * k / 28), 0))), STUD)
              for zz in (L / 2 - 0.012, -L / 2 + 0.012) for k in range(28 if SEG > 20 else 14)]
        join(nm + "_studs", st)
        disc(nm + "_sun", (0, -rm - 0.002, 0), (0, -1, 0), 0.045, GOLD, 0.006)
        obj(nm + "_sun_rays", xform(lathe([(0, 0.07), (0.002, 0.05)], 16), Matrix.Translation((0, -rm + 0.004, 0)) @ align_z_to((0, -1, 0))), GOLD)
        group(objs_since(n0), Matrix.Translation((x, 0.05, 0.42)) @ Matrix.Rotation(math.radians(90 - tilt), 4, "X"))
        for s in (-1, 1):
            rod(P + f"stand{d + 1}_leg{s}", (x + s * 0.29, -0.22, 0.0), (x + s * 0.29, 0.16, 0.62), 0.016, STAND, 8)
            rod(P + f"stand{d + 1}_back{s}", (x + s * 0.29, 0.34, 0.0), (x + s * 0.29, 0.14, 0.56), 0.014, STAND, 8)
            rod(P + f"stand{d + 1}_peg{s}", (x + s * 0.29, 0.05, 0.42), (x + s * 0.235, 0.05, 0.42), 0.012, STAND, 8)
        rod(P + f"stand{d + 1}_cross", (x - 0.29, 0.30, 0.10), (x + 0.29, 0.30, 0.10), 0.012, STAND, 8)
        rod(P + f"stand{d + 1}_cross2", (x - 0.29, -0.16, 0.10), (x + 0.29, -0.16, 0.10), 0.012, STAND, 8)

def skor_yike():
    """Bowl-shaped frame drum (for yike theatre): a shallow wooden bowl laced with strips under one wide skin head."""
    WOOD = mat("redwood", (0.30, 0.08, 0.05), 0.25, tex="redwood_v.png"); SKIN = mat("skin", (0.8, 0.7, 0.55), 0.7, tex="skin.png"); LACE = mat("lacing", (0.92, 0.90, 0.85), 0.6)
    pr = [(0.0, 0.0), (0.0, 0.08), (0.02, 0.13), (0.06, 0.18), (0.11, 0.205), (0.16, 0.212), (0.18, 0.21)]
    obj(P + "bowl", lathe(pr), WOOD)
    obj(P + "head", xform(lathe([(0, 0.214), (0.006, 0.212), (0.008, 0.0)]), Matrix.Translation((0, 0, 0.18))), SKIN)
    obj(P + "hoop", xform(lathe([(0, 0.218), (0.014, 0.218)]), Matrix.Translation((0, 0, 0.176))), LACE)
    lacing(P + "lacing", 32 if SEG > 20 else 16, (0.219, 0.18), (0.13, 0.02), LACE, r=0.004, bulge=0.035)

def skor_chhayam():
    """A pair of tall goblet drums for the chhayam procession dance: carved wooden foot, long body, skin head; the
    upper body is dressed in bands of bright ruffled cloth and a blue cord is tied at the waist."""
    WOOD = mat("lightwood", (0.62, 0.36, 0.17), 0.3, tex="lightwood_v.png"); CARV = mat("carved_wood", (0.5, 0.25, 0.1), 0.35, tex="carved_band.png")
    SKIN = mat("skin", (0.8, 0.7, 0.55), 0.7, tex="skin.png"); BLUE_C = mat("blue_cord", (0.40, 0.75, 0.85), 0.7)
    cols = [mat("cloth_lime", (0.70, 0.95, 0.10), 0.8), mat("cloth_blue", (0.05, 0.25, 0.65), 0.8), mat("cloth_yellow", (0.98, 0.82, 0.05), 0.8), mat("cloth_pink", (0.95, 0.30, 0.50), 0.8)]
    for d, x in enumerate((-0.13, 0.13)):
        n0 = nobj(); nm = P + f"drum{d + 1}"
        obj(nm + "_foot", lathe([(0.0, 0.0), (0.0, 0.105), (0.02, 0.10), (0.05, 0.075), (0.09, 0.058), (0.12, 0.062)]), WOOD)
        obj(nm + "_carved", xform(lathe([(0.0, 0.062), (0.04, 0.07), (0.10, 0.085)], close=(False, False)), Matrix.Translation((0, 0, 0.12))), CARV)
        obj(nm + "_body", xform(lathe([(0.0, 0.085), (0.25, 0.095), (0.44, 0.11)], close=(False, False)), Matrix.Translation((0, 0, 0.22))), WOOD)
        obj(nm + "_head", xform(lathe([(0, 0.112), (0.004, 0.0)]), Matrix.Translation((0, 0, 0.66))), SKIN)
        obj(nm + "_cord", xform(lathe([(0, 0.068), (0.025, 0.066)]), Matrix.Translation((0, 0, 0.115))), BLUE_C)
        for k, (z, h, rr) in enumerate(((0.58, 0.08, 0.135), (0.51, 0.07, 0.132), (0.45, 0.06, 0.128), (0.42, 0.025, 0.122))):
            bm = lathe([(0, rr + 0.012), (h * 0.6, rr - 0.012), (h, rr - 0.026)], seg=SEG * 6, close=(False, False))
            for v in bm.verts:
                a = math.atan2(v.co.y, v.co.x); f = 1 + 0.07 * math.sin(a * 18 + k) * (1 - v.co.z / h); v.co.x *= f; v.co.y *= f
            obj(nm + f"_ruffle{k + 1}", xform(bm, Matrix.Translation((0, 0, z))), cols[[0, 1, 2, 3][k]])
        group(objs_since(n0), Matrix.Translation((x, 0, 0)))

# ================================================================ WIND: SRALAI, KHLOY, PEY AU, PEY POK
def front_holes(name, xs_z, r_tube, r, m, c=(0, 0)):
    return holes(name, [((c[0], c[1] - r_tube - 0.0002, z), (0, -1, 0)) for z in xs_z], r, m)

def sralai():
    """Quadruple-reed oboe: a turned rosewood body with rings, six finger holes, a flared foot, a metal staple and a
    reed of palm leaf at the top."""
    WOOD = mat("rosewood", (0.20, 0.08, 0.04), 0.3, tex="rosewood_v.png"); HOLE = mat("hole", (0.01, 0.01, 0.01), 0.9); REED = mat("reed", (0.08, 0.07, 0.06), 0.6)
    pr = [(0.0, 0.0), (0.0, 0.026), (0.012, 0.024), (0.03, 0.017)]
    for i in range(12):
        z = 0.04 + 0.025 * i; pr += [(z, 0.0175 + 0.002 * (i % 2)), (z + 0.006, 0.0195), (z + 0.012, 0.0175)]
    pr += [(0.36, 0.0165), (0.385, 0.015), (0.39, 0.0)]
    obj(P + "body", xform(lathe(pr), Matrix.Translation((0, 0, 0))), WOOD)
    front_holes(P + "holes", [0.10, 0.135, 0.17, 0.215, 0.25, 0.285], 0.0185, 0.0045, HOLE)
    rod(P + "staple", (0, 0, 0.39), (0, 0, 0.425), 0.0025, mat("metal", (0.6, 0.6, 0.6), 0.3, 1.0), 8)
    box(P + "reed", (0, 0, 0.435), (0.012, 0.004, 0.022), REED)

def khloy():
    """Bamboo duct flutes (two sizes): seven finger holes on the front and a thumb hole behind, node rings."""
    BAM = mat("bamboo", (0.78, 0.64, 0.42), 0.5, tex="bamboo.png"); HOLE = mat("hole", (0.01, 0.01, 0.01), 0.9); NODE = mat("node", (0.62, 0.48, 0.28), 0.5)
    for i, (x, L, r) in enumerate(((-0.03, 0.46, 0.0125), (0.03, 0.40, 0.011))):
        obj(P + f"flute{i + 1}", xform(lathe([(0, r), (L, r)]), Matrix.Translation((x, 0, 0))), BAM)
        obj(P + f"flute{i + 1}_node", xform(lathe([(0, r + 0.001), (0.012, r + 0.001)]), Matrix.Translation((x, 0, L * 0.18))), NODE)
        holes(P + f"flute{i + 1}_holes", [((x, -r - 0.0002, L * (0.18 + 0.075 * k)), (0, -1, 0)) for k in range(7)] + [((x, -r - 0.0002, L * 0.88), (0, -1, 0)), ((x, r + 0.0002, L * 0.60), (0, 1, 0))], r * 0.32, HOLE)

def pey_au():
    """Bamboo pipe with a free reed set in a side mouthpiece; burnt-in flower patterns."""
    BAM = mat("bamboo_burnt", (0.78, 0.64, 0.42), 0.5, tex="bamboo_burnt.png"); HOLE = mat("hole", (0.01, 0.01, 0.01), 0.9); PLAIN = mat("bamboo", (0.78, 0.64, 0.42), 0.5, tex="bamboo.png")
    L, r = 0.48, 0.0135
    obj(P + "pipe", lathe([(0, r), (L, r)]), BAM)
    holes(P + "holes", [((0, -r - 0.0002, L * (0.15 + 0.08 * k)), (0, -1, 0)) for k in range(7)], r * 0.33, HOLE)
    rod(P + "mouthpiece", (0, -0.005, L - 0.03), (0.0, -0.04, L + 0.06), 0.0095, PLAIN, 10)
    box(P + "reed_holder", (0, -0.03, L + 0.02), (0.022, 0.018, 0.035), PLAIN, Matrix.Rotation(math.radians(-20), 4, "X"))
    obj(P + "ring", xform(lathe([(0, r + 0.0012), (0.01, r + 0.0012)]), Matrix.Translation((0, 0, L - 0.04))), mat("cord", (0.88, 0.85, 0.75), 0.8))

def pey_pok():
    """Long bamboo pipe with a free reed at the top end; burnt-in patterns."""
    BAM = mat("bamboo_burnt", (0.78, 0.64, 0.42), 0.5, tex="bamboo_burnt.png"); HOLE = mat("hole", (0.01, 0.01, 0.01), 0.9); DARK = mat("burnt_end", (0.25, 0.15, 0.08), 0.6)
    L, r = 0.56, 0.0155
    obj(P + "pipe", lathe([(0, r), (L, r)]), BAM)
    obj(P + "top", xform(lathe([(0, r + 0.0005), (0.04, r + 0.0005)]), Matrix.Translation((0, 0, L - 0.04))), DARK)
    holes(P + "holes", [((0, -r - 0.0002, L * (0.18 + 0.075 * k)), (0, -1, 0)) for k in range(7)], r * 0.3, HOLE)
    disc(P + "reed_window", (0, -r - 0.0003, L - 0.06), (0, -1, 0), 0.006, HOLE, 0.001)

# ================================================================ STRINGS: SADIEV, CHAPEI DONG VENG
def sadiev():
    """Monochord stick zither: a long stick with an upturned head, one string, a half-gourd resonator held against the
    chest, a tuning peg at the lower end."""
    WOOD = mat("rosewood", (0.24, 0.10, 0.05), 0.35, tex="rosewood_v.png"); GOURD = mat("gourd", (0.62, 0.40, 0.18), 0.4, tex="lightwood.png")
    BONE = mat("bone", (0.93, 0.89, 0.80), 0.4); STR = mat("string", (0.85, 0.85, 0.82), 0.3, 0.6)
    zs = 0.21
    tube_path(P + "stick", [(-0.42, 0, zs), (0.30, 0, zs), (0.36, 0, zs + 0.015), (0.40, 0, zs + 0.05), (0.42, 0, zs + 0.09)], 0.012, WOOD)
    rod(P + "end", (-0.50, 0, zs), (-0.42, 0, zs), 0.012, BONE)
    obj(P + "peg", lathe([(-0.06, 0.0), (-0.055, 0.02), (-0.045, 0.022), (-0.04, 0.006), (0.02, 0.005)]), WOOD).location = (-0.46, 0, zs)
    R = 0.085
    obj(P + "gourd", xform(lathe([(R * math.sin(t), R * math.cos(t)) for t in [i / 12 * math.pi / 2 for i in range(13)]], close=(False, False)), Matrix.Translation((-0.18, 0, 0))), GOURD)
    rod(P + "gourd_post", (-0.18, 0, R - 0.005), (-0.18, 0, zs), 0.008, WOOD)
    tube_path(P + "string", [(-0.46, 0, zs + 0.02), (0.30, 0, zs + 0.03), (0.41, 0, zs + 0.08)], 0.0006, STR, 4)

def chapei_dong_veng():
    """Long-necked lute: a rounded square body, a long neck with 12 high frets, a head bent back with two lateral pegs,
    two strings; it accompanies sung stories."""
    BODY = mat("lightwood", (0.62, 0.36, 0.17), 0.35, tex="lightwood.png"); NECK = mat("rosewood", (0.30, 0.13, 0.06), 0.35, tex="rosewood_v.png")
    BONE = mat("bone", (0.93, 0.89, 0.80), 0.4); STR = mat("string", (0.85, 0.85, 0.82), 0.3, 0.6); DARK = mat("hole", (0.02, 0.02, 0.02), 0.8)
    n = 4.0; a_, b_ = 0.15, 0.155; pts = []
    for i in range(48):
        t = 2 * math.pi * i / 48; c, s = math.cos(t), math.sin(t)
        pts.append((a_ * math.copysign(abs(c) ** (2 / n), c), b_ * math.copysign(abs(s) ** (2 / n), s)))
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new(); vs = [bm.verts.new((x, -0.04, z + 0.16)) for x, z in pts]; f = bm.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, 0.075, 0), verts=[e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)])
    for f in bm.faces:
        for lp in f.loops: lp[uvl].uv = (lp.vert.co.x + 0.5, lp.vert.co.z + lp.vert.co.y)
    bm.normal_update(); obj(P + "body", bm, BODY, smooth=False)
    disc(P + "soundhole", (0.0, -0.0405, 0.18), (0, -1, 0), 0.004, DARK, 0.001)
    box(P + "bridge", (0.0, -0.046, 0.06), (0.04, 0.012, 0.02), BONE); box(P + "tail", (0.0, -0.044, 0.02), (0.05, 0.01, 0.03), NECK)
    box(P + "neck", (0, -0.02, 0.31 + 0.36), (0.026, 0.024, 0.72), NECK)
    for k in range(12):
        z = 0.42 + 0.044 * k; box(P + f"fret{k + 1:02d}", (0, -0.038, z), (0.03, 0.012 + 0.002 * (11 - k) / 11 * 3, 0.004), BONE)
    tube_path(P + "head", [(0, -0.02, 1.03), (0, -0.01, 1.10), (0, 0.02, 1.17), (0, 0.06, 1.22)], 0.012, NECK)
    for i, z in enumerate((1.08, 1.13)):
        obj(P + f"peg{i + 1}", xform(lathe([(0, 0.006), (0.04, 0.008), (0.05, 0.011), (0.07, 0.007), (0.09, 0.01), (0.10, 0.0)]), Matrix.Translation((-0.04 if i else 0.04, -0.012 + 0.02 * (z - 1.08) / 0.05, z)) @ align_z_to((1 if i else -1, 0, 0) if False else ((-1 if i else 1), 0, 0))), NECK)
    for i, dx in enumerate((-0.005, 0.005)):
        tube_path(P + f"string{i + 1}", [(dx, -0.045, 0.02), (dx, -0.053, 0.07), (dx, -0.04, 1.03), (dx, -0.012, 1.08 + 0.05 * i)], 0.0006, STR, 4)
