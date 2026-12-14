"""yscene.py -- <panel left|right> <frame or a-b> <out_prefix> <res_x> <res_y> <samples> [yantra_dir] [mpfb_dir]
Left: the traced yantra as raised ink on a cloth panel.  Right: the same yantra as a tattoo on the upper back of the
MakeHuman (CC0) base body.  Lines come only from the book trace (yantra.svg / yantra_ink.png)."""
import bpy, sys, math, os
A = sys.argv[sys.argv.index("--") + 1:]
panel, fr, outp, rx, ry, spp = A[0], A[1], A[2], int(A[3]), int(A[4]), int(A[5])
YD = A[6] if len(A) > 6 else os.path.dirname(__file__) + "/y05"
MP = A[7] if len(A) > 7 else os.path.dirname(__file__) + "/../mpfb/mpfb"
N = 300                                    # 10 s at 30 fps
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.samples = spp; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = rx, ry; sc.render.fps = 30
sc.frame_start, sc.frame_end = 1, N
sc.view_settings.view_transform = "Khronos PBR Neutral"
W = bpy.data.worlds.new("w"); sc.world = W; W.use_nodes = True
W.node_tree.nodes["Background"].inputs[0].default_value = (0.035, 0.028, 0.024, 1)
W.node_tree.nodes["Background"].inputs[1].default_value = 1.0

def mat(name, col, rough=0.5, sss=0.0, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if sss: b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2)
    return m, b

def light(name, kind, loc, rot, energy, size, col=(1, 1, 1)):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = col
    if kind == "AREA": d.size = size
    o = bpy.data.objects.new(name, d); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]
    sc.collection.objects.link(o)
    if AIM is not None:
        c = o.constraints.new("TRACK_TO"); c.target = AIM; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    return o
AIM = None

def svg_mesh(path, res, extrude=0.0):
    """SVG -> one mesh. Each <path> (one shape with its own holes) is filled on its own, then all are joined."""
    import bmesh as _bm
    before = set(bpy.data.objects); bpy.ops.import_curve.svg(filepath=path)
    cs = [o for o in bpy.data.objects if o not in before and o.type == "CURVE"]
    for c in cs:
        c.data.dimensions = "2D"; c.data.fill_mode = "BOTH"; c.data.extrude = extrude; c.data.resolution_u = res
    dg = bpy.context.evaluated_depsgraph_get(); bm = _bm.new()
    for c in cs:
        m = bpy.data.meshes.new_from_object(c.evaluated_get(dg)); m.transform(c.matrix_world); bm.from_mesh(m); bpy.data.meshes.remove(m)
    for c in cs: bpy.data.objects.remove(c)
    me = bpy.data.meshes.new("yantra_ink"); bm.to_mesh(me); bm.free(); return me
def ease(t): return t * t * (3 - 2 * t)

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam

if panel == "left":
    # ---- cloth panel (ក្រណាត់) with raised ink ----
    cu = bpy.data.objects.new("yantra_ink", svg_mesh(YD + "/yantra.svg", 3 if fr == "glb" else 6, 0.0012)); sc.collection.objects.link(cu)
    bpy.context.view_layer.update()
    dx, dy = cu.dimensions[0], cu.dimensions[1]
    s = 0.40 / max(dx, dy); cu.scale = (s / cu.scale[0] * cu.scale[0],) * 3
    bpy.context.view_layer.update()
    # centre it: bounding box in world
    import mathutils
    bb = [cu.matrix_world @ mathutils.Vector(c) for c in cu.bound_box]
    cx = (min(v.x for v in bb) + max(v.x for v in bb)) / 2; cy = (min(v.y for v in bb) + max(v.y for v in bb)) / 2
    cu.location.x -= cx; cu.location.y -= cy; cu.location.z = 0.0013
    w, h = max(v.x for v in bb) - min(v.x for v in bb), max(v.y for v in bb) - min(v.y for v in bb)
    mi, bi = mat("ink", (0.012, 0.010, 0.012), 0.35); cu.data.materials.clear(); cu.data.materials.append(mi)
    bpy.ops.mesh.primitive_plane_add(size=1); cl = bpy.context.object
    cl.scale = (w + 0.06, h + 0.06, 1)
    mc, bc = mat("cloth", (0.72, 0.62, 0.45), 0.85); cl.data.materials.append(mc)
    nt = mc.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 900; nz.inputs["Detail"].default_value = 2
    bm = nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = 0.08
    nt.links.new(nz.outputs["Fac"], bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"], bc.inputs["Normal"])
    sol = cl.modifiers.new("s", "SOLIDIFY"); sol.thickness = 0.002
    # red border cloth behind (traditional framing)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -0.003)); bd = bpy.context.object
    bd.scale = (w + 0.11, h + 0.11, 1); md, _ = mat("border", (0.22, 0.015, 0.012), 0.7); bd.data.materials.append(md)
    root = bpy.data.objects.new("root", None); sc.collection.objects.link(root)
    for o in (cu, cl, bd): o.parent = root
    root.rotation_euler = (math.radians(90), 0, 0); root.location = (0, 0, 0)
    for f in range(1, N + 1, 5):                       # slow turn, -22° .. +22° and back
        t = (f - 1) / (N - 1)
        root.rotation_euler[2] = math.radians(40 * math.sin(2 * math.pi * t))
        root.rotation_euler[0] = math.radians(90 - 8 * math.sin(math.pi * t))
        root.keyframe_insert("rotation_euler", frame=f)
    cam.data.lens = 76
    cam.location = (0, -1.35, 0.0); cam.rotation_euler = (math.radians(90), 0, 0)
    AIM = bpy.data.objects.new("aim", None); sc.collection.objects.link(AIM)
    light("key", "AREA", (-0.7, -1.0, 0.7), (0, 0, 0), 30, 0.8, (1.0, 0.93, 0.82))
    light("fill", "AREA", (0.9, -0.9, -0.1), (0, 0, 0), 10, 1.0, (0.85, 0.9, 1.0))
    light("rake", "AREA", (0.0, -0.25, 0.9), (0, 0, 0), 8, 0.4, (1.0, 0.9, 0.75))
else:
    # ---- MakeHuman base body, yantra tattoo on the upper back ----
    bpy.ops.wm.obj_import(filepath=MP + "/data/3dobjs/base.obj", use_split_groups=True)
    for o in list(bpy.data.objects):
        if o.type == "MESH" and o.name != "body": bpy.data.objects.remove(o)
    b = bpy.data.objects["body"]
    from mathutils import Vector
    ARM = math.radians(float(os.environ.get("ARMDOWN", "34")))
    ARMV = set()
    for v in b.data.vertices:
        x, y, z = v.co; ax = abs(x)
        if ax < 1.25 or (ax < 2.3 and y < 4.0): continue          # arms only, never the hips
        ARMV.add(v.index)
        w = min(1, (ax - 1.25) / 0.55); w = w * w * (3 - 2 * w)
        sx = 1.55 if x > 0 else -1.55; py = 5.05
        a = -ARM * w * (1 if x > 0 else -1)
        dx, dy = x - sx, y - py
        v.co.x = sx + dx * math.cos(a) - dy * math.sin(a); v.co.y = py + dx * math.sin(a) + dy * math.cos(a)
    for p in b.data.polygons: p.use_smooth = True
    b.scale = (0.1,) * 3                                 # decimetres -> metres
    sub = b.modifiers.new("sub", "SUBSURF"); sub.levels = sub.render_levels = 2
    ms, bs = mat("skin", (0.27, 0.145, 0.085), 0.5, sss=0.1); b.data.materials.clear(); b.data.materials.append(ms)
    nt = ms.node_tree; L = nt.links
    # decal projector: an empty behind the back, local XY square = the yantra
    pj = bpy.data.objects.new("proj", None); sc.collection.objects.link(pj); pj.parent = b
    TW = 2.3                                              # tattoo width in dm (23 cm)
    pj.location = (0, 0.2, 0.445); pj.rotation_euler = (math.radians(90), 0, math.radians(180))
    import numpy as np
    ih = 2336 / 2480; pj.scale = (TW / 10, TW / 10 * ih, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.object = pj
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (0.5, 0.5, 0)
    im = nt.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(YD + "/yantra_ink.png")
    im.extension = "CLIP"; im.interpolation = "Cubic"
    L.new(tc.outputs["Object"], mp.inputs["Vector"]); L.new(mp.outputs["Vector"], im.inputs["Vector"])
    # only the back-facing side receives ink
    tn = nt.nodes.new("ShaderNodeTexCoord")                 # body-space normal: the back is -Z in mesh coords
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L.new(tn.outputs["Normal"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -0.05; mr.inputs[2].default_value = -0.3
    L.new(sep.outputs["Z"], mr.inputs[0])
    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = "MULTIPLY"
    L.new(im.outputs["Alpha"], m1.inputs[0]); L.new(mr.outputs[0], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; m2.inputs[1].default_value = 0.97
    L.new(m1.outputs[0], m2.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    sk = nt.nodes.new("ShaderNodeTexNoise"); sk.inputs["Scale"].default_value = 60
    skc = nt.nodes.new("ShaderNodeMix"); skc.data_type = "RGBA"; skc.inputs["Factor"].default_value = 0.08
    skc.inputs[6].default_value = (0.27, 0.145, 0.085, 1); L.new(sk.outputs["Color"], skc.inputs[7])
    L.new(skc.outputs[2], mx.inputs[6]); mx.inputs[7].default_value = (0.03, 0.04, 0.07, 1)   # blue-black ink
    L.new(m2.outputs[0], mx.inputs["Factor"]); L.new(mx.outputs[2], bs.inputs["Base Color"])
    # wrap cloth (សំពត់) below the waist: a copy of the body's lower part, pushed out 8 mm
    sp = b.copy(); sp.data = b.data.copy(); sc.collection.objects.link(sp); sp.modifiers.clear()
    import bmesh
    bmo = bmesh.new(); bmo.from_mesh(sp.data)
    bmo.verts.ensure_lookup_table()
    bmesh.ops.delete(bmo, geom=[v for v in bmo.verts if v.index in ARMV or v.co.y > 1.55 or abs(v.co.x) > 1.95 or v.co.y < -3.5], context="VERTS")
    bmo.to_mesh(sp.data); bmo.free()
    sp.modifiers.new("sub", "SUBSURF").levels = 1
    dp = sp.modifiers.new("d", "DISPLACE"); dp.strength = 0.08; dp.mid_level = 0
    sp.modifiers.new("s", "SOLIDIFY").thickness = 0.03
    mk, bk = mat("sampot", (0.16, 0.012, 0.01), 0.45); sp.data.materials.clear(); sp.data.materials.append(mk)
    bk.inputs["Sheen Weight"].default_value = 0.6
    sp.parent = b; sp.matrix_parent_inverse = b.matrix_world.inverted() if False else sp.matrix_parent_inverse
    sp.location = (0, 0, 0); sp.rotation_euler = (0, 0, 0); sp.scale = (1, 1, 1)
    # parent the projector at rest pose, then turn: 3/4 back -> straight back -> slight other side
    bpy.context.view_layer.update()
    pj.parent = b; pj.matrix_parent_inverse = b.matrix_world.inverted()
    for f in range(1, N + 1, 5):
        t = (f - 1) / (N - 1)
        a = 28 * math.sin(2 * math.pi * t)        # sway left/right, the back always facing the camera
        b.rotation_euler[2] = math.radians(a); b.keyframe_insert("rotation_euler", frame=f)
    cam.data.lens = 78
    cam.location = (0, 1.55, 0.47); cam.rotation_euler = (math.radians(90), 0, math.radians(180))
    AIM = bpy.data.objects.new("aim", None); sc.collection.objects.link(AIM); AIM.location = (0, 0, 0.42)
    light("key", "AREA", (-1.0, 1.4, 1.2), (0, 0, 0), 80, 1.0, (1.0, 0.92, 0.82))
    light("rim", "AREA", (1.3, -0.4, 0.9), (0, 0, 0), 70, 0.8, (0.85, 0.9, 1.0))
    light("fill", "AREA", (0.9, 1.6, 0.3), (0, 0, 0), 18, 1.5, (1.0, 0.95, 0.9))

for o in bpy.data.objects:
    if o.animation_data and o.animation_data.action:
        for fc in getattr(o.animation_data.action, "fcurves", []):
            for k in fc.keyframe_points: k.interpolation = "BEZIER"
import bmesh, mathutils
if fr == "glb":                                           # static GLB export instead of a render
    for o in bpy.data.objects: o.animation_data_clear()
    for o in [o for o in bpy.data.objects if o.type in ("LIGHT", "CAMERA", "EMPTY") and o.name not in ("proj", "root")]:
        bpy.data.objects.remove(o)
    if panel == "left":
        root.rotation_euler = (math.radians(90), 0, 0)
        cu.name = "yantra_ink"; cl.name = "cloth"; bd.name = "border"
        bpy.context.view_layer.objects.active = cu; cu.select_set(True); bpy.ops.object.convert(target="MESH")
        if os.environ.get("LINES_ONLY"):                    # the yantra alone: ink lines, no cloth behind
            bpy.data.objects.remove(cl); bpy.data.objects.remove(bd)
    else:
        b.rotation_euler = (math.radians(90), 0, 0); bpy.context.view_layer.update(); sp.name = "sampot"
        # tattoo made of the real ink-line shapes, wrapped onto the skin 0.6 mm above it (no transparency needed)
        sub.levels = sub.render_levels = 1; bpy.context.view_layer.update()
        import numpy as np
        al = np.array(bpy.data.images.load(YD + "/yantra_ink.png").pixels[:]).reshape(-1, 4)[:, 3]
        im_ = bpy.data.images["yantra_ink.png"]; iw, ih_ = im_.size; al = al.reshape(ih_, iw) > 0.5
        ys_, xs_ = np.where(al)                                            # ink extent in the image, 0..1 (v up)
        u0, u1, v0, v1 = xs_.min() / iw, (xs_.max() + 1) / iw, ys_.min() / ih_, (ys_.max() + 1) / ih_
        tm = svg_mesh(YD + "/yantra.svg", 3)
        xs = [v.co.x for v in tm.vertices]; ys = [v.co.y for v in tm.vertices]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        PW = pj.matrix_world.copy()
        for v in tm.vertices:                                             # curve bbox -> ink extent -> projector square
            uu = u0 + (v.co.x - x0) / (x1 - x0) * (u1 - u0); vv = v0 + (v.co.y - y0) / (y1 - y0) * (v1 - v0)
            v.co = PW @ mathutils.Vector((uu - 0.5, vv - 0.5, 0.02))
        bmt = bmesh.new(); bmt.from_mesh(tm)                              # short edges so the lines follow the skin
        for _ in range(8):
            long_ = [e for e in bmt.edges if e.calc_length() > 0.004]
            if not long_: break
            bmesh.ops.subdivide_edges(bmt, edges=long_, cuts=1, use_grid_fill=False)
            bmesh.ops.triangulate(bmt, faces=[f for f in bmt.faces if len(f.verts) > 3])
        bmt.to_mesh(tm); bmt.free()
        tm.materials.clear()
        dec = bpy.data.objects.new("yantra_tattoo", tm); sc.collection.objects.link(dec)
        sw = dec.modifiers.new("wrap", "SHRINKWRAP"); sw.target = b; sw.wrap_method = "PROJECT"
        sw.use_project_y = True; sw.use_negative_direction = True; sw.use_positive_direction = True; sw.offset = 0.0006
        mt, _ = mat("tattoo_ink", (0.03, 0.04, 0.07), 0.5); tm.materials.append(mt)
        m = bpy.data.materials.new("skin"); m.use_nodes = True
        pb = m.node_tree.nodes["Principled BSDF"]; pb.inputs["Base Color"].default_value = (0.27, 0.145, 0.085, 1)
        pb.inputs["Roughness"].default_value = 0.5
        b.data.materials.clear(); b.data.materials.append(m)
        bpy.data.objects.remove(pj)
        if os.environ.get("TATTOO_ONLY"):                   # the curved tattoo yantra alone, body taken off
            dg = bpy.context.evaluated_depsgraph_get()
            fm = bpy.data.meshes.new_from_object(dec.evaluated_get(dg)); dec.modifiers.clear(); dec.data = fm
            bpy.data.objects.remove(b); bpy.data.objects.remove(sp)
    bpy.ops.export_scene.gltf(filepath=outp, export_format="GLB", export_apply=True, export_image_format="JPEG",
                              export_animations=False)
    print("done glb"); sys.exit(0)
if "-" in fr:
    a, z = map(int, fr.split("-")); frames = range(a, z + 1)
else: frames = [int(f) for f in fr.split(",")]
for f in frames:
    sc.frame_set(f); sc.render.filepath = "%s%04d.png" % (outp, f); bpy.ops.render.render(write_still=True)
print("done")
