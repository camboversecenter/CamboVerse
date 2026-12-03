"""sbai_object.py — the sbai phuoy on its own as a 3D object (no body). SCENE_ARGS:
  tex        folder with sbaiF_col / _orm / _nrm .png
  pose       "flat" (laid flat on the floor) | "rod" (hung over a rod, both ends down) — default flat
  view       "top" | "end" | "front" | "three_q" (camera)
  save_blend, export_glb   optional outputs
Size (a guess until measured): 40 cm × 240 cm, 3 mm thick (lined), gold fringe 4 cm on both ends."""
import os, json, math, random
import bpy, bmesh
from mathutils import Vector
A = json.loads(os.environ.get("SCENE_ARGS", "{}"))
TEX = A.get("tex"); POSE = A.get("pose", "flat"); VIEW = A.get("view", "top")
W, LEN, FR = 0.40, 2.40, 0.04
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
def img_node(nt, name, noncolor):
    n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(os.path.join(TEX, name))
    if noncolor: n.image.colorspace_settings.name = "Non-Color"
    return n
def mat_cloth():
    m = bpy.data.materials.new("KA3D_sbai_phuoy"); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    c = img_node(nt, "sbaiF_col.png", False); o = img_node(nt, "sbaiF_orm.png", True); nm = img_node(nt, "sbaiF_nrm.png", True)
    sp = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(o.outputs["Color"], sp.inputs["Color"])
    nn = nt.nodes.new("ShaderNodeNormalMap"); nn.inputs["Strength"].default_value = 1.0
    nt.links.new(c.outputs["Color"], bs.inputs["Base Color"]); nt.links.new(sp.outputs["Green"], bs.inputs["Roughness"])
    nt.links.new(sp.outputs["Blue"], bs.inputs["Metallic"]); nt.links.new(nm.outputs["Color"], nn.inputs["Color"]); nt.links.new(nn.outputs["Normal"], bs.inputs["Normal"])
    return m
def mat_basic(name, rgb, metal=0.0, rough=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough
    return m
cloth = mat_cloth(); lining = mat_basic("KA3D_sbai_lining_satin", (0.85, 0.83, 0.76), 0.1, 0.3); fringe_m = mat_basic("KA3D_sbai_fringe", (0.86, 0.66, 0.24), 0.8, 0.35)
# ---- the cloth path: s along the length (0..LEN) → position; v across (0..W) along +X
NS, NV = 481, 41
def place(s, v):
    x = v - W / 2
    if POSE == "flat":
        return Vector((s - LEN / 2, -x, 0.006 + 0.003 * math.sin(s * 9.0) * math.sin(v * 7.0)))   # length along X
    # over a rod (along X) of radius r at height zr; both halves hang down
    r, zr, s0 = 0.02, 1.40, LEN / 2; arc = math.pi * r
    d = s - s0
    if abs(d) <= arc / 2:
        a = d / r
        return Vector((x, r * math.sin(a), zr + r * math.cos(a)))
    side = 1 if d > 0 else -1; h = abs(d) - arc / 2
    return Vector((x, side * (r + 0.004 * h + 0.01 * math.sin(h * 6 + x * 9) * min(1, h * 3)), zr - h))
verts, uvs = [], []
for i in range(NS):
    s = LEN * i / (NS - 1)
    for j in range(NV):
        v = W * j / (NV - 1); verts.append(place(s, v)); uvs.append((v / W, s / LEN))
faces = [(i * NV + j, i * NV + j + 1, (i + 1) * NV + j + 1, (i + 1) * NV + j) for i in range(NS - 1) for j in range(NV - 1)]
me = bpy.data.meshes.new("KA3D_sbai_phuoy"); me.from_pydata([tuple(p) for p in verts], [], faces); me.update()
uvl = me.uv_layers.new(name="UVMap")
for p in me.polygons:
    p.use_smooth = True
    for li, vi in zip(p.loop_indices, p.vertices): uvl.data[li].uv = uvs[vi]
ob = bpy.data.objects.new("KA3D_sbai_phuoy", me); sc.collection.objects.link(ob)
ob.data.materials.append(cloth); ob.data.materials.append(lining)
sd = ob.modifiers.new("thick", "SOLIDIFY"); sd.thickness = 0.003; sd.offset = -1; sd.material_offset = 1; sd.material_offset_rim = 1
# ---- fringe on both short ends: gold threads
random.seed(4); fv, ff = [], []
for end in (0, NS - 1):
    a, b = verts[end * NV], verts[end * NV + NV - 1]
    s_end = 0 if end == 0 else LEN
    n = int(W / 0.0025)
    for k in range(n):
        t = (k + 0.5) / n; v = W * t
        top = place(s_end, v); inner = place(s_end + (0.01 if end == 0 else -0.01), v)
        out = (top - inner).normalized()
        if POSE == "rod": out = Vector((0, 0, -1))
        ln = FR + random.uniform(-0.004, 0.004)
        tip = top + out * ln + Vector((random.uniform(-0.002, 0.002), random.uniform(-0.002, 0.002), 0 if POSE == "rod" else 0.0005))
        bb = len(fv)
        for d in (Vector((-0.0006, 0, 0)), Vector((0.0006, 0, 0)), Vector((0, 0.0006, 0.0006))):
            fv.append(top + d); fv.append(tip + d)
        ff += [(bb, bb + 1, bb + 3, bb + 2), (bb + 2, bb + 3, bb + 5, bb + 4), (bb + 4, bb + 5, bb + 1, bb)]
fm = bpy.data.meshes.new("KA3D_sbai_fringe"); fm.from_pydata([tuple(p) for p in fv], [], ff); fm.update()
fo = bpy.data.objects.new("KA3D_sbai_fringe", fm); sc.collection.objects.link(fo); fo.data.materials.append(fringe_m)
if POSE == "rod":
    bpy.ops.mesh.primitive_cylinder_add(radius=0.018, depth=0.70, location=(0, 0, 1.40), rotation=(0, math.radians(90), 0))
    rod = bpy.context.object; rod.name = "_rod"; rod.data.materials.append(mat_basic("_wood", (0.25, 0.15, 0.08), 0, 0.5))
# ---- studio: floor, lights, camera
bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, 0)); fl = bpy.context.object; fl.name = "_floor"
fl.data.materials.append(mat_basic("_floor", (0.42, 0.40, 0.38), 0, 0.8))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
sc.view_settings.view_transform = "Standard"
for loc, en, sz in (((-2.0, -2.5, 3.0), 300, 3.0), ((2.5, -1.5, 2.5), 130, 3.0), ((0.5, 2.5, 3.0), 160, 2.0)):
    bpy.ops.object.light_add(type="AREA", location=loc); L = bpy.context.object; L.data.energy = en; L.data.size = sz
    d = Vector((0, 0, 0.6 if POSE == "rod" else 0)) - L.location; L.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
def cam(loc, tgt, lens=50, ortho=None):
    bpy.ops.object.camera_add(location=loc); c = bpy.context.object; sc.camera = c
    c.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); c.data.lens = lens
    if ortho: c.data.type = "ORTHO"; c.data.ortho_scale = ortho
if POSE == "flat":
    if VIEW == "top": cam((0, 0, 3), (0, 0, 0), ortho=2.62)
    elif VIEW == "end": cam((-1.62, -0.42, 0.50), (-1.02, 0.0, 0), lens=42)
    else: cam((1.3, -1.9, 1.3), (0, -0.3, 0), lens=40)
else:
    if VIEW == "front": cam((0, -2.3, 0.95), (0, 0, 0.82), lens=40)
    else: cam((1.3, -1.9, 1.15), (0, 0, 0.82), lens=38)
sc.render.film_transparent = False
if A.get("save_blend"):
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=A["save_blend"], compress=True)
if A.get("export_glb"):
    for o in sc.objects: o.select_set(o.name.startswith("KA3D_"))
    bpy.ops.export_scene.gltf(filepath=A["export_glb"], export_format="GLB", export_apply=True, use_selection=True, export_yup=True)
