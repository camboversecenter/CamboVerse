"""ydemo.py: demo v3 of a traced yantra.
  panel "solo":  the yantra alone (the tattoo shape, curved like the upper back) turning a full circle on a light
                 gradient background.
  panel "body":  the MakeHuman (CC0) base body swaying, with the same yantra on the upper back as real ink-line shapes.
Lines come only from the book trace (yantra.svg; yantra_ink.png gives the ink extent).

Local:  python ydemo.py -- <solo|body> <frames a-b | a,b,c> <out_prefix> <res_x> <res_y> <samples> <yantra_dir> <base.obj>
Blender worker (scene_url job; the worker renders): SCENE_ARGS = {"panel": "solo"|"body", "svg": url, "ink": url, "obj": url}
"""
import bpy, bmesh, mathutils, sys, math, os, json
import numpy as np

SA = json.loads(os.environ.get("SCENE_ARGS", "{}"))
WORKER = "panel" in SA
if WORKER:
    import urllib.request
    os.makedirs("/tmp/yant", exist_ok=True)
    for k, n in (("svg", "yantra.svg"), ("ink", "yantra_ink.png"), ("obj", "base.obj")):
        urllib.request.urlretrieve(SA[k], "/tmp/yant/" + n)
    panel, YD, OBJ = SA["panel"], "/tmp/yant", "/tmp/yant/base.obj"
else:
    A = sys.argv[sys.argv.index("--") + 1:]
    panel, fr, outp, rx, ry, spp, YD, OBJ = A[0], A[1], A[2], int(A[3]), int(A[4]), int(A[5]), A[6], A[7]

N = 300                                                    # 10 s at 30 fps
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.use_denoising = True; sc.render.fps = 30
sc.frame_start, sc.frame_end = 1, N
sc.view_settings.view_transform = "Khronos PBR Neutral"
if not WORKER:
    sc.cycles.samples = spp; sc.render.resolution_x, sc.render.resolution_y = rx, ry

def mat(name, col, rough=0.5, sss=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    if sss: b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2)
    return m, b

AIM = bpy.data.objects.new("aim", None); sc.collection.objects.link(AIM)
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
def light(name, loc, energy, size, col=(1, 1, 1)):
    d = bpy.data.lights.new(name, "AREA"); d.energy = energy; d.color = col; d.size = size
    o = bpy.data.objects.new(name, d); o.location = loc; sc.collection.objects.link(o)
    c = o.constraints.new("TRACK_TO"); c.target = AIM; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    return o

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam

# ---------------- body (arms lowered), sampot, projector square on the upper back ----------------
bpy.ops.wm.obj_import(filepath=OBJ, use_split_groups=True)
for o in list(bpy.data.objects):
    if o.type == "MESH" and o.name != "body": bpy.data.objects.remove(o)
b = bpy.data.objects["body"]
# Optional MakeHuman targets (MH_TARGETS="file.target.gz:weight,..."), e.g. the male shape: the raw base mesh is
# between male and female. Target indices are base.obj's own vertex order; the split import reorders, so match by
# position.
CO0 = [tuple(v.co) for v in b.data.vertices]                # before any target: the arm and sampot cuts use these
if os.environ.get("MH_TARGETS"):
    import gzip
    src = [tuple(round(float(c), 4) for c in l.split()[1:4]) for l in open(OBJ) if l.startswith("v ")]
    where = {c: i for i, c in enumerate(src)}
    idx = [where.get(tuple(round(c, 4) for c in v.co)) for v in b.data.vertices]
    hits = sum(i is not None for i in idx); print("MH_TARGETS matched", hits, "of", len(idx))
    assert hits == len(idx), "base mesh vertices did not match base.obj"
    back = {i: k for k, i in enumerate(idx)}
    for spec in os.environ["MH_TARGETS"].split(","):
        path, w = spec.rsplit(":", 1); w = float(w)
        for line in gzip.open(path, "rt"):
            if not line.strip() or line.startswith("#"): continue
            f = line.split(); k = back.get(int(f[0]))
            if k is not None: v = b.data.vertices[k].co; v.x += w * float(f[1]); v.y += w * float(f[2]); v.z += w * float(f[3])
ARM = math.radians(34); ARMV = set()
for v in b.data.vertices:
    x, y, z = v.co; ax = abs(CO0[v.index][0]); y0 = CO0[v.index][1]
    # arms only, never the hips, and never the legs: the feet stand apart, so the outer toes are also |x| > 2.3
    # (lowering them with the arms dragged the foot skin into a wide flap). The arms never reach below y +1.2.
    if y0 < 0 or ax < 1.25 or (ax < 2.3 and y0 < 4.0): continue
    ARMV.add(v.index)
    w = min(1, (ax - 1.25) / 0.55); w = w * w * (3 - 2 * w)
    sx = 1.55 if x > 0 else -1.55; py = 5.05; a = -ARM * w * (1 if x > 0 else -1)
    dx, dy = x - sx, y - py
    v.co.x = sx + dx * math.cos(a) - dy * math.sin(a); v.co.y = py + dx * math.sin(a) + dy * math.cos(a)
for p in b.data.polygons: p.use_smooth = True
b.scale = (0.1,) * 3                                         # decimetres -> metres
sub = b.modifiers.new("sub", "SUBSURF"); sub.levels = sub.render_levels = 2
pj = bpy.data.objects.new("proj", None); sc.collection.objects.link(pj)
TW = 2.3                                                     # tattoo width, dm (23 cm)
pj.location = (0, 0.2, 0.445); pj.rotation_euler = (math.radians(90), 0, math.radians(180))
bpy.context.view_layer.update()

# ---------------- the tattoo: traced ink shapes, wrapped onto the skin 0.6 mm above it ----------------
img = bpy.data.images.load(YD + "/yantra_ink.png"); iw, ih = img.size
pj.scale = (TW / 10, TW / 10 * ih / iw, 1)                 # the square follows this yantra's shape
if ih / iw > 1.15: pj.scale = (TW / 10 * iw / ih, TW / 10, 1)   # tall yantra: 23 cm high instead
bpy.context.view_layer.update()
al = np.array(img.pixels[:]).reshape(ih, iw, 4)[..., 3] > 0.5
ys_, xs_ = np.where(al)
u0, u1, v0, v1 = xs_.min() / iw, (xs_.max() + 1) / iw, ys_.min() / ih, (ys_.max() + 1) / ih
tm = svg_mesh(YD + "/yantra.svg", 4)
xs = [v.co.x for v in tm.vertices]; ys = [v.co.y for v in tm.vertices]
x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
PW = pj.matrix_world.copy()
for v in tm.vertices:
    uu = u0 + (v.co.x - x0) / (x1 - x0) * (u1 - u0); vv = v0 + (v.co.y - y0) / (y1 - y0) * (v1 - v0)
    v.co = PW @ mathutils.Vector((uu - 0.5, vv - 0.5, 0.02))
bmt = bmesh.new(); bmt.from_mesh(tm)
for _ in range(8):
    long_ = [e for e in bmt.edges if e.calc_length() > 0.004]
    if not long_: break
    bmesh.ops.subdivide_edges(bmt, edges=long_, cuts=1, use_grid_fill=False)
    bmesh.ops.triangulate(bmt, faces=[f for f in bmt.faces if len(f.verts) > 3])
bmt.to_mesh(tm); bmt.free(); tm.materials.clear()
dec = bpy.data.objects.new("yantra", tm); sc.collection.objects.link(dec)
sw = dec.modifiers.new("wrap", "SHRINKWRAP"); sw.target = b; sw.wrap_method = "PROJECT"
sw.use_project_y = True; sw.use_negative_direction = True; sw.use_positive_direction = True; sw.offset = 0.0006
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
fm = bpy.data.meshes.new_from_object(dec.evaluated_get(dg)); dec.modifiers.clear(); dec.data = fm
bpy.data.objects.remove(pj)

if panel == "solo":
    # ---------------- the yantra alone, a full turn, light gradient background ----------------
    bpy.data.objects.remove(b)
    me = dec.data; co = np.array([v.co for v in me.vertices]); c = (co.min(0) + co.max(0)) / 2
    me.transform(mathutils.Matrix.Translation(-mathutils.Vector(c)))
    for p in me.polygons: p.use_smooth = True
    so = dec.modifiers.new("thick", "SOLIDIFY"); so.thickness = 0.0012; so.offset = 0
    mi, bi = mat("ink", (0.020, 0.028, 0.055), 0.35); me.materials.clear(); me.materials.append(mi)
    bi.inputs["Coat Weight"].default_value = 0.3
    root = bpy.data.objects.new("turn", None); sc.collection.objects.link(root); dec.parent = root
    root.location = (0, 0, 0)
    for f in range(1, N + 2, 3):                          # steady full turn
        root.rotation_euler = (0, 0, math.radians(360 * (f - 1) / N)); root.keyframe_insert("rotation_euler", frame=f)
    cam.data.lens = 130
    cam.location = (0, 1.25, 0.12); cam.rotation_euler = (mathutils.Vector((0, 0, 0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    # world: light warm gradient for the camera, soft grey light for everything else
    W = bpy.data.worlds.new("w"); sc.world = W; W.use_nodes = True; nt = W.node_tree; L = nt.links
    bg = nt.nodes["Background"]; out = nt.nodes["World Output"]
    tcw = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L.new(tcw.outputs["Window"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); L.new(sep.outputs["Y"], ramp.inputs[0])
    ramp.color_ramp.elements[0].color = (0.62, 0.60, 0.57, 1); ramp.color_ramp.elements[1].color = (0.95, 0.93, 0.89, 1)
    camw = nt.nodes.new("ShaderNodeBackground"); L.new(ramp.outputs[0], camw.inputs[0])
    bg.inputs[0].default_value = (0.8, 0.8, 0.8, 1); bg.inputs[1].default_value = 0.7
    lp = nt.nodes.new("ShaderNodeLightPath"); mix = nt.nodes.new("ShaderNodeMixShader")
    L.new(lp.outputs["Is Camera Ray"], mix.inputs[0]); L.new(bg.outputs[0], mix.inputs[1]); L.new(camw.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs[0])
    light("key", (-0.8, 1.0, 0.9), 40, 0.8, (1.0, 0.95, 0.88))
    light("rim", (0.9, -0.6, 0.5), 25, 0.8, (0.9, 0.94, 1.0))
else:
    # ---------------- the body, swaying; the back always faces the camera ----------------
    ms, bs = mat("skin", (0.27, 0.145, 0.085), 0.5, sss=0.1); b.data.materials.clear(); b.data.materials.append(ms)
    nt = ms.node_tree; sk = nt.nodes.new("ShaderNodeTexNoise"); sk.inputs["Scale"].default_value = 60
    skc = nt.nodes.new("ShaderNodeMix"); skc.data_type = "RGBA"; skc.inputs["Factor"].default_value = 0.08
    skc.inputs[6].default_value = (0.27, 0.145, 0.085, 1); nt.links.new(sk.outputs["Color"], skc.inputs[7])
    nt.links.new(skc.outputs[2], bs.inputs["Base Color"])
    for p in dec.data.polygons: p.use_smooth = True
    mt, _ = mat("tattoo_ink", (0.03, 0.04, 0.07), 0.5); dec.data.materials.clear(); dec.data.materials.append(mt)
    sp = b.copy(); sp.data = b.data.copy(); sc.collection.objects.link(sp); sp.modifiers.clear()
    bmo = bmesh.new(); bmo.from_mesh(sp.data); bmo.verts.ensure_lookup_table()
    # arms by their own set: a width cut (|x| > 1.95) also took the outer thighs, a hole seen from the side
    bmesh.ops.delete(bmo, geom=[v for v in bmo.verts if v.index in ARMV or CO0[v.index][1] > 1.55 or CO0[v.index][1] < -3.5], context="VERTS")
    bmo.to_mesh(sp.data); bmo.free()
    sp.modifiers.new("sub", "SUBSURF").levels = 1
    dp = sp.modifiers.new("d", "DISPLACE"); dp.strength = 0.08; dp.mid_level = 0
    sp.modifiers.new("s", "SOLIDIFY").thickness = 0.03
    mk, bk = mat("sampot", (0.16, 0.012, 0.01), 0.45); sp.data.materials.clear(); sp.data.materials.append(mk)
    bk.inputs["Sheen Weight"].default_value = 0.6
    sp.parent = b; sp.location = (0, 0, 0); sp.rotation_euler = (0, 0, 0); sp.scale = (1, 1, 1)
    bpy.context.view_layer.update()
    dec.parent = b; dec.matrix_parent_inverse = b.matrix_world.inverted()
    for f in range(1, N + 1, 5):
        t = (f - 1) / (N - 1)
        b.rotation_euler[2] = math.radians(28 * math.sin(2 * math.pi * t)); b.keyframe_insert("rotation_euler", frame=f)
    cam.data.lens = 78
    cam.location = (0, 1.55, 0.47); cam.rotation_euler = (math.radians(90), 0, math.radians(180))
    AIM.location = (0, 0, 0.42)
    W = bpy.data.worlds.new("w"); sc.world = W; W.use_nodes = True
    W.node_tree.nodes["Background"].inputs[0].default_value = (0.035, 0.028, 0.024, 1)
    light("key", (-1.0, 1.4, 1.2), 80, 1.0, (1.0, 0.92, 0.82))
    light("rim", (1.3, -0.4, 0.9), 70, 0.8, (0.85, 0.9, 1.0))
    light("fill", (0.9, 1.6, 0.3), 18, 1.5, (1.0, 0.95, 0.9))

GLB = os.environ.get("GLB_OUT")
if GLB:                                                    # static GLB instead of a render
    for o in bpy.data.objects: o.animation_data_clear()
    for o in [o for o in bpy.data.objects if o.type in ("LIGHT", "CAMERA", "EMPTY")]:
        if o.name != "turn": bpy.data.objects.remove(o)
    if panel == "solo":
        dec.parent = None; dec.modifiers.clear()           # thin flat-shaded ink, curved like the back
    else:
        b.rotation_euler = (math.radians(90), 0, 0); dec.name = "yantra_tattoo"; sp.name = "sampot"
        m, _ = mat("skin", (0.27, 0.145, 0.085), 0.5); b.data.materials.clear(); b.data.materials.append(m)   # plain: GLB has no procedural skin
    for o in [o for o in bpy.data.objects if o.type == "EMPTY"]: bpy.data.objects.remove(o)
    bpy.ops.export_scene.gltf(filepath=GLB, export_format="GLB", export_apply=True, export_animations=False)
    print("done glb"); sys.exit(0)
if not WORKER:
    frames = range(*(lambda a, z: (a, z + 1))(*map(int, fr.split("-")))) if "-" in fr else [int(f) for f in fr.split(",")]
    for f in frames:
        sc.frame_set(f); sc.render.filepath = "%s%04d.png" % (outp, f); bpy.ops.render.render(write_still=True)
    print("done")
