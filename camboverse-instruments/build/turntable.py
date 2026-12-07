"""turntable.py — a turning video of an instrument GLB.  blender -b -P turntable.py -- GLB OUTDIR [FRAMES] [SIZE]
SPDX-License-Identifier: Apache-2.0 — CamboVerse Center"""
import bpy, math, sys, os
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]; glb, out = a[0], a[1]; NF = int(a[2]) if len(a) > 2 else 96; SZ = int(a[3]) if len(a) > 3 else 540
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=glb); S = bpy.context.scene
ms = [o for o in S.objects if o.type == "MESH"]
pts = [o.matrix_world @ Vector(c) for o in ms for c in o.bound_box]
lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)]); ctr = (lo + hi) / 2; R = (hi - lo).length / 2
root = bpy.data.objects.new("turn", None); S.collection.objects.link(root); root.location = (ctr.x, ctr.y, lo.z)
for o in ms:
    if o.parent is None: o.parent = root; o.matrix_parent_inverse = root.matrix_world.inverted()
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, lo.z)); fl = bpy.context.object
m = bpy.data.materials.new("floor"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.82, 0.8, 0.77, 1); fl.data.materials.append(m)
S.world = S.world or bpy.data.worlds.new("w"); S.world.use_nodes = True; bg = S.world.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (0.9, 0.9, 0.9, 1); bg.inputs["Strength"].default_value = 0.6
for loc, e, sz in (((2, -3, 4), 600, 3), ((-3, -1.5, 2.5), 250, 3), ((0.5, 3, 3), 300, 2)):
    bpy.ops.object.light_add(type="AREA", location=Vector(loc) * max(R, 0.4) + ctr); L = bpy.context.object; L.data.energy = e * max(R, 0.4) ** 2; L.data.size = sz * max(R, 0.4)
    L.rotation_euler = (ctr - L.location).to_track_quat("-Z", "Y").to_euler()
bpy.ops.object.camera_add(); cam = bpy.context.object; S.camera = cam; cam.data.lens = 60
d = Vector((0, -math.cos(math.radians(15)), math.sin(math.radians(15)))); cam.location = ctr + d * (R / math.tan(math.atan(18 / 60)) * 1.1)
cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()
S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = int(a[4]) if len(a) > 4 else 16; S.cycles.use_denoising = True
S.render.resolution_x = S.render.resolution_y = SZ; S.view_settings.view_transform = "AgX"; os.makedirs(out, exist_ok=True)
for f in range(NF):
    root.rotation_euler = (0, 0, 2 * math.pi * f / NF); S.render.filepath = f"{out}/f{f:04d}.png"; bpy.ops.render.render(write_still=True)
print("done", flush=True)
