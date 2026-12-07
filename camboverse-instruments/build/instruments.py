"""instruments.py — Khmer musical instruments built by code in Blender (CamboVerse Instruments / KOMSAN).

  blender -b -P instruments.py -- NAME TIER TEXDIR OUTDIR        NAME: see the table at the end   TIER: normal | ultra

The first two builders are here; the other twenty are in more.py (same helpers), loaded below.

Every part is its own named object (KI3D_<instrument>_<part>), metres, +Z up, the player's side toward −Y.
Sizes are typical values, not measurements of one instrument (see each SPEC). Shapes follow the general form of the
instrument; no photo is traced and no photo is used as a texture (textures come from texgen.py).
SPDX-License-Identifier: Apache-2.0 — CamboVerse Center
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix

a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
NAME, TIER, TEX, OUT = a[0], a[1], a[2], a[3]
SEG = 14 if TIER == "normal" else 36
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
for c in (bpy.data.meshes, bpy.data.materials, bpy.data.images): [c.remove(x) for x in list(c)]

# ---------------------------------------------------------------- materials
def mat(name, rgb=(0.5, 0.5, 0.5), rough=0.5, metal=0.0, tex=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*rgb, 1); bs.inputs["Roughness"].default_value = rough; bs.inputs["Metallic"].default_value = metal
    if tex:
        im = bpy.data.images.load(os.path.join(TEX, tex)); n = nt.nodes.new("ShaderNodeTexImage"); n.image = im
        nt.links.new(n.outputs["Color"], bs.inputs["Base Color"])
    m.diffuse_color = (*rgb, 1)
    return m

def obj(name, bm, m, smooth=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.data.materials.append(m)
    return o

def lathe(profile, seg=None, close=(True, True), uv_rep=1.0):
    """Surface of revolution about +Z: profile = [(z, r), …] bottom → top. UVs: u = angle, v = position along profile."""
    seg = seg or SEG; bm = bmesh.new(); uvl = bm.loops.layers.uv.new(); rings = []
    L = [0.0]
    for i in range(1, len(profile)): L.append(L[-1] + math.hypot(profile[i][0] - profile[i - 1][0], profile[i][1] - profile[i - 1][1]))
    tot = max(L[-1], 1e-6)
    for (z, r) in profile:
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)])
    for i in range(len(rings) - 1):
        for k in range(seg):
            f = bm.faces.new((rings[i][k], rings[i][(k + 1) % seg], rings[i + 1][(k + 1) % seg], rings[i + 1][k]))
            for lp, (du, dv) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
                lp[uvl].uv = ((k + du) / seg * uv_rep, L[i + dv] / tot)
    if close[0] and profile[0][1] > 1e-5: bm.faces.new(list(reversed(rings[0])))
    if close[1] and profile[-1][1] > 1e-5: bm.faces.new(rings[-1])
    bm.normal_update(); return bm

def xform(bm, M):
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts); return bm

def align_z_to(d):
    return Vector((0, 0, 1)).rotation_difference(Vector(d).normalized()).to_matrix().to_4x4()

def rod(name, a, b, r, m, seg=None, r2=None):
    a, b = Vector(a), Vector(b); bm = lathe([(0, r), ((b - a).length, r2 if r2 is not None else r)], seg or max(6, SEG // 2))
    return obj(name, xform(bm, Matrix.Translation(a) @ align_z_to(b - a)), m)

def tube_path(name, pts, r, m, seg=None):
    """A round tube along a polyline (rims, cords)."""
    seg = seg or max(6, SEG // 2); bm = bmesh.new(); rings = []
    pts = [Vector(p) for p in pts]
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        n = t.cross(Vector((0, 0, 1))) if abs(t.z) < 0.9 else t.cross(Vector((1, 0, 0)))
        n.normalize(); b2 = t.cross(n)
        rings.append([bm.verts.new(p + (n * math.cos(2 * math.pi * k / seg) + b2 * math.sin(2 * math.pi * k / seg)) * r) for k in range(seg)])
    for i in range(len(rings) - 1):
        for k in range(seg): bm.faces.new((rings[i][k], rings[i][(k + 1) % seg], rings[i + 1][(k + 1) % seg], rings[i + 1][k]))
    return obj(name, bm, m)

def box(name, c, size, m, rot=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    uvl = bm.loops.layers.uv.new()
    for f in bm.faces:
        for lp in f.loops:
            v = lp.vert.co; nrm = f.normal
            lp[uvl].uv = (v.x + 0.5, v.z + 0.5) if abs(nrm.y) > 0.5 else ((v.y + 0.5, v.z + 0.5) if abs(nrm.x) > 0.5 else (v.x + 0.5, v.y + 0.5))
    M = Matrix.Translation(c) @ (rot or Matrix.Identity(4)) @ Matrix.Diagonal((*size, 1))
    return obj(name, xform(bm, M), m, smooth=False)

P = f"KI3D_{NAME}_"

# ================================================================ TRO OU «ទ្រអ៊ូ»
def tro_ou():
    """Two-string bowed fiddle with a coconut-shell body. Neck ~66 cm through the shell, carved bone head, two pegs
    with bulbous bone heads, the bow's hair passes between the two strings."""
    WOOD = mat("rosewood", (0.12, 0.06, 0.035), 0.35, tex="rosewood.png")
    BONE = mat("bone_carved", (0.92, 0.88, 0.78), 0.45, tex="bone_carved.png")
    BONE_P = mat("bone", (0.93, 0.89, 0.80), 0.4)
    SHELL = mat("coconut", (0.16, 0.08, 0.04), 0.25, tex="coconut_carved.png")
    SKIN = mat("skin_face", (0.78, 0.66, 0.48), 0.7)
    STR = mat("string", (0.85, 0.85, 0.82), 0.3, 0.6); CORD = mat("cord", (0.95, 0.95, 0.93), 0.8)
    HAIR = mat("bow_hair", (0.93, 0.92, 0.88), 0.7)
    R = 0.075; C = Vector((0, 0, R))                         # shell sits on the floor, centre 7.5 cm up
    # coconut shell: a sphere cut flat at the front (player side −Y), axis along −Y; the face is covered with skin
    cut = 0.052; prof = [(-R, 0.0)] + [(-R * math.cos(t), R * math.sin(t)) for t in [i / 24 * math.pi for i in range(1, 25)] if -R * math.cos(t) < cut] + [(cut, math.sqrt(R * R - cut * cut))]
    sh = lathe(prof, close=(False, False), uv_rep=2.0)
    o = obj(P + "shell", xform(sh, Matrix.Translation(C) @ align_z_to((0, -1, 0))), SHELL)
    rf = math.sqrt(R * R - cut * cut)
    obj(P + "skin", xform(lathe([(0, rf), (0.002, rf * 0.98), (0.003, 0.0)]), Matrix.Translation(C + Vector((0, -cut, 0))) @ align_z_to((0, -1, 0))), SKIN)
    METAL = mat("rim_metal", (0.72, 0.70, 0.66), 0.35, 1.0)
    obj(P + "face_rim", xform(lathe([(0, rf + 0.002), (0.006, rf + 0.002), (0.006, rf - 0.003), (0, rf - 0.003)], close=(False, False)), Matrix.Translation(C + Vector((0, -cut + 0.004, 0))) @ align_z_to((0, -1, 0))), METAL)
    # neck: through the shell (enters at the top, a short foot below), up to 0.61 m; bone collar above the shell
    obj(P + "neck", xform(lathe([(0.01, 0.009), (0.15, 0.012), (0.61, 0.0115)]), Matrix.Translation((0, -0.01, 0))), WOOD)
    obj(P + "collar", xform(lathe([(0, 0.0135), (0.03, 0.0135)]), Matrix.Translation((0, -0.01, 0.148))), BONE)
    # carved bone head: widens upward and bends back, flat-cut top
    hb = lathe([(0, 0.0125), (0.06, 0.016), (0.13, 0.020), (0.19, 0.022), (0.195, 0.0)], uv_rep=1.0)
    for v in hb.verts:
        h = v.co.z; v.co.x *= 0.75; v.co.y += 0.25 * (h ** 2) * 2.2; v.co.x += 0.10 * h ** 2
    obj(P + "head", xform(hb, Matrix.Translation((0, -0.01, 0.61))), BONE)
    # two pegs through the neck, bulbous bone heads to the right (+X), small knobs to the left
    for i, z in enumerate((0.585, 0.525)):
        rod(P + f"peg{i + 1}_shaft", (-0.07, -0.01, z), (0.035, -0.01, z), 0.0055, WOOD)
        pb = lathe([(0, 0.006), (0.012, 0.010), (0.035, 0.016), (0.05, 0.011), (0.062, 0.007), (0.066, 0.0085), (0.07, 0.006), (0.074, 0.0075), (0.078, 0.004), (0.082, 0.0)])
        obj(P + f"peg{i + 1}_head", xform(pb, Matrix.Translation((0.035, -0.01, z)) @ align_z_to((1, 0, 0))), BONE_P)
        obj(P + f"peg{i + 1}_knob", xform(lathe([(0, 0.006), (0.012, 0.0075), (0.016, 0.0)]), Matrix.Translation((-0.07, -0.01, z)) @ align_z_to((-1, 0, 0))), BONE_P)
    # strings: from the pegs down the front of the neck, over the bridge on the skin, tied under the shell
    br = C + Vector((0, -cut - 0.006, -0.025))
    obj(P + "bridge", xform(lathe([(0, 0.004), (0.012, 0.004)], 8), Matrix.Translation(br + Vector((-0.006, 0, 0))) @ align_z_to((1, 0, 0))), BONE_P)
    for i, (z, dx) in enumerate(((0.585, -0.003), (0.525, 0.003))):
        tube_path(P + f"string{i + 1}", [(dx, -0.0225, z), (dx, -0.024, 0.36), (dx * 1.3, br.y - 0.003, br.z + 0.004), (dx, -0.03, 0.006)], 0.0006, STR, 6)
    # the loop «ឆ្នុក»-style cord tying the strings to the neck (sets the speaking length)
    obj(P + "loop", xform(lathe([(0, 0.0145), (0.012, 0.0145)], SEG), Matrix.Translation((0, -0.012, 0.37))), CORD)
    # bow: stick to the left, its hair runs between the two strings
    bs = [(-0.055 + 0.04 * (1 - t) ** 3, -0.024, 0.04 + 0.80 * t) for t in [i / 16 for i in range(17)]]
    tube_path(P + "bow_stick", bs, 0.0055, WOOD)
    obj(P + "bow_tip", xform(lathe([(0, 0.006), (0.03, 0.0065), (0.045, 0.004), (0.055, 0.0)]), Matrix.Translation(bs[-1])), BONE_P)
    rod(P + "bow_hair", (0.0, -0.024, 0.07), (0.0, -0.024, 0.76), 0.0022, HAIR, 6)
    rod(P + "bow_frog", (-0.05, -0.024, 0.74), (0.0, -0.024, 0.76), 0.004, BONE_P)
    rod(P + "bow_heel", (-0.012, -0.024, 0.065), (0.003, -0.024, 0.07), 0.004, WOOD)

# ================================================================ RONEAT AEK «រនាតឯក»
def roneat_aek():
    """Treble xylophone: 21 hardwood keys strung on two cords over a curved, boat-shaped trough on one central
    pedestal; black lacquer with a gold «ក្បាច់» band, gold rims, upswept end boards."""
    LAC = mat("lacquer", (0.03, 0.02, 0.015), 0.3, tex="lacquer_wood.png")
    BAND = mat("gold_band", (0.4, 0.3, 0.05), 0.35, 0.25, tex="roneat_band.png")
    GOLD = mat("gold", (0.80, 0.62, 0.20), 0.3, 1.0)
    ENDP = mat("gold_endpanel", (0.4, 0.3, 0.05), 0.35, 0.25, tex="roneat_endpanel.png")
    KEY = mat("key_wood", (0.06, 0.045, 0.035), 0.45, tex="keys_wood.png")
    CORD = mat("cord", (0.88, 0.85, 0.75), 0.8); HEAD = mat("mallet_head", (0.08, 0.07, 0.07), 0.8)
    HL, NX = 0.56, 40                                        # half length of the trough, sections along it
    zt = lambda x: 0.27 + 0.12 * (x / HL) ** 2               # top rim: lowest in the middle (photo), ~13 cm rise at the ends
    zb = lambda x: 0.11 + 0.04 * (x / HL) ** 2               # bottom of the side panel
    wt, wb = 0.25, 0.16                                      # width at the top / bottom (front-back)
    xs = [-HL + 2 * HL * i / NX for i in range(NX + 1)]
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
    rows = [[bm.verts.new((x, -wt / 2, zt(x))), bm.verts.new((x, -wb / 2, zb(x))), bm.verts.new((x, wb / 2, zb(x))), bm.verts.new((x, wt / 2, zt(x)))] for x in xs]
    for i in range(NX):
        for j, (a_, b_) in enumerate(((0, 1), (1, 2), (2, 3))):
            f = bm.faces.new((rows[i][a_], rows[i + 1][a_], rows[i + 1][b_], rows[i][b_]))
            for lp, (du, dv) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
                lp[uvl].uv = ((i + du) / NX, 1 - dv if j == 0 else dv) if j != 1 else ((i + du) / NX * 4, dv)
    obj(P + "body", bm, BAND, smooth=False)
    # the trough's inside and floor (dark), seen between the keys
    bm = bmesh.new(); rows = [[bm.verts.new((x, -wt / 2 + 0.012, zt(x) - 0.002)), bm.verts.new((x, -wb / 2 + 0.01, zb(x) + 0.03)), bm.verts.new((x, wb / 2 - 0.01, zb(x) + 0.03)), bm.verts.new((x, wt / 2 - 0.012, zt(x) - 0.002))] for x in xs]
    for i in range(NX):
        for a_, b_ in ((0, 1), (1, 2), (2, 3)): bm.faces.new((rows[i][b_], rows[i + 1][b_], rows[i + 1][a_], rows[i][a_]))
    obj(P + "trough", bm, LAC, smooth=False)
    for s in (-1, 1):                                        # gold rims along the top and bottom edges, both sides
        tube_path(P + f"rim_top_{'front' if s < 0 else 'back'}", [(x, s * wt / 2, zt(x)) for x in xs], 0.008, GOLD)
        tube_path(P + f"rim_bottom_{'front' if s < 0 else 'back'}", [(x, s * wb / 2, zb(x)) for x in xs], 0.006, GOLD)
    # upswept end boards: a tall rounded board at each end, leaning out, lacquer with a gold rim
    for s, nm in ((-1, "left"), (1, "right")):
        # horn-like end board (seen from the side): wide where it meets the trough, narrowing to a rounded tip ~27 cm
        # above the rim; the tip leans out over the end
        z0 = zt(HL); up = []
        for k in range(13):
            t = k / 12; up.append((-(0.125 - 0.085 * t ** 0.8), z0 - 0.02 + 0.25 * t))
        tip = [(-0.04 * math.cos(math.pi * k / 10), z0 + 0.23 + 0.04 * math.sin(math.pi * k / 10)) for k in range(1, 10)]
        pts = [(-wb / 2, zb(HL) - 0.01)] + up + tip + [(-y, z) for y, z in reversed(up)] + [(wb / 2, zb(HL) - 0.01)]
        lean = lambda z: s * 0.22 * max(0.0, z - z0) ** 1.3
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new(); vs = [bm.verts.new((0, y, z)) for y, z in pts]; f = bm.faces.new(vs)
        ext = bmesh.ops.extrude_face_region(bm, geom=[f]); dv = [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]
        bmesh.ops.translate(bm, vec=(0.028 * s, 0, 0), verts=dv)
        for v in bm.verts: v.co.x += s * (HL - 0.01) + lean(v.co.z)
        bm.normal_update(); obj(P + f"end_{nm}", bm, LAC, smooth=False)
        tube_path(P + f"end_{nm}_rim", [(s * (HL + 0.004) + lean(z), y, z) for y, z in pts], 0.008, GOLD)
        # carved gold panel on the outer face of the board (the band texture, set upright)
        inner = [(y * 0.72, z0 + 0.02 + (z - z0 - 0.02) * 0.80) for y, z in pts[1:-1] if z > z0 + 0.0]
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new(); vs = [bm.verts.new((s * (HL + 0.024) + lean(z), y, z)) for y, z in inner]
        f = bm.faces.new(vs if s > 0 else list(reversed(vs)))
        for lp in f.loops: lp[uvl].uv = (0.5 + lp.vert.co.y / 0.19, (lp.vert.co.z - z0 - 0.02) / 0.23)
        obj(P + f"end_{nm}_panel", bm, ENDP, smooth=False)
    # central pedestal: a black block on a stepped gold-edged plinth
    box(P + "pedestal", (0, 0, 0.075), (0.15, 0.13, 0.07), LAC); box(P + "pedestal_band", (0, 0, 0.042), (0.19, 0.17, 0.012), GOLD)
    box(P + "plinth", (0, 0, 0.018), (0.23, 0.21, 0.036), LAC); box(P + "plinth_band", (0, 0, 0.001), (0.235, 0.215, 0.004), GOLD)
    box(P + "neck_block", (0, 0, 0.12), (0.12, 0.11, 0.03), GOLD)
    # 21 keys: the longest (lowest note) at the player's left; each sits a little above the rim, along the curve
    NK, gap = 21, 0.0035; span = 2 * (HL - 0.04); wk = (span - gap * (NK - 1)) / NK
    for k in range(NK):
        x = -span / 2 + wk / 2 + k * (wk + gap); L = 0.335 - 0.06 * k / (NK - 1)
        slope = (zt(x + 0.01) - zt(x - 0.01)) / 0.02; rot = Matrix.Rotation(-math.atan(slope), 4, "Y")
        box(P + f"key{k + 1:02d}", (x, 0, zt(x) + 0.026), (wk, L, 0.017), KEY, rot)
    for s in (-1, 1):                                        # the two cords threaded through the keys, hooked at the ends
        yc = s * 0.10
        tube_path(P + f"cord_{'front' if s < 0 else 'back'}", [(-HL - 0.02, yc, zt(HL) + 0.05)] + [(x, yc, zt(x) + 0.026) for x in xs[2:-2]] + [(HL + 0.02, yc, zt(HL) + 0.05)], 0.0018, CORD, 6)
    # a pair of padded mallets on the floor in front
    for i, dx in enumerate((-0.05, 0.05)):
        rod(P + f"mallet{i + 1}_stick", (dx, -0.30, 0.02), (dx + 0.06, -0.62, 0.007), 0.006, KEY)
        o = obj(P + f"mallet{i + 1}_head", xform(lathe([(-0.022, 0.0), (-0.016, 0.021), (0.016, 0.021), (0.022, 0.0)]), Matrix.Translation((dx - 0.003, -0.288, 0.022)) @ align_z_to((0.19, -1, 0))), HEAD)

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "more.py")).read())
{"tro_ou": tro_ou, "roneat_aek": roneat_aek, "tro_sau": tro_sau, "skor_dai": skor_dai, "khim": khim, "roneat_thung": roneat_thung,
 "roneat_dek": roneat_dek, "chhap": chhap, "chhing": chhing, "kong_vong_toch": kong_vong_toch, "kong_vong_thom": kong_vong_thom,
 "takhe": takhe, "skor_sampho": skor_sampho, "skor_thom": skor_thom, "skor_yike": skor_yike, "skor_chhayam": skor_chhayam,
 "sralai": sralai, "khloy": khloy, "pey_au": pey_au, "pey_pok": pey_pok, "sadiev": sadiev, "chapei_dong_veng": chapei_dong_veng}[NAME]()
os.makedirs(OUT, exist_ok=True)
path = os.path.join(OUT, f"{NAME.replace('_', '-')}-v1-{TIER}.glb")
bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_yup=True, export_apply=True, export_image_format="JPEG" if TIER == "normal" else "AUTO")
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
print("EXPORT", path, os.path.getsize(path), "bytes", tris, "triangles", len([o for o in bpy.data.objects if o.type == 'MESH']), "parts", flush=True)
