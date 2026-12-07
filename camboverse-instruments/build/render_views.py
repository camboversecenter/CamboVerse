"""render_views.py — studio renders of an instrument GLB (imports the GLB, so it checks the file itself).
  blender -b -P render_views.py -- GLB OUTPREFIX [SIZE] [SAMPLES]
SPDX-License-Identifier: Apache-2.0 — CamboVerse Center"""
import bpy, math, sys
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
glb, pre = a[0], a[1]; SZ = int(a[2]) if len(a) > 2 else 900; SMP = int(a[3]) if len(a) > 3 else 48
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=glb)
S = bpy.context.scene
ms = [o for o in S.objects if o.type == "MESH"]
lo = Vector((min(min((o.matrix_world @ Vector(c)).x for c in o.bound_box) for o in ms), min(min((o.matrix_world @ Vector(c)).y for c in o.bound_box) for o in ms), min(min((o.matrix_world @ Vector(c)).z for c in o.bound_box) for o in ms)))
hi = Vector((max(max((o.matrix_world @ Vector(c)).x for c in o.bound_box) for o in ms), max(max((o.matrix_world @ Vector(c)).y for c in o.bound_box) for o in ms), max(max((o.matrix_world @ Vector(c)).z for c in o.bound_box) for o in ms)))
ctr = (lo + hi) / 2; R = (hi - lo).length / 2
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, lo.z)); fl = S.objects[-1] if False else bpy.context.object
m = bpy.data.materials.new("floor"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.82, 0.8, 0.77, 1); fl.data.materials.append(m)
S.world = S.world or bpy.data.worlds.new("w"); S.world.use_nodes = True; S.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.9, 0.9, 0.9, 1)
S.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
for loc, e, sz in (((2, -3, 4), 600, 3), ((-3, -1.5, 2.5), 250, 3), ((0.5, 3, 3), 300, 2)):
    bpy.ops.object.light_add(type="AREA", location=Vector(loc) * max(R, 0.4) + ctr); L = bpy.context.object; L.data.energy = e * max(R, 0.4) ** 2; L.data.size = sz * max(R, 0.4)
    L.rotation_euler = (ctr - L.location).to_track_quat("-Z", "Y").to_euler()
bpy.ops.object.camera_add(); cam = bpy.context.object; S.camera = cam; cam.data.lens = 70
S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = SMP; S.cycles.use_denoising = True
S.render.resolution_x = S.render.resolution_y = SZ; S.view_settings.view_transform = "AgX"
for name, az, el in (("front", -90, 8), ("q", -50, 18), ("side", 0, 6), ("top", -70, 55)):
    d = Vector((math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el))))
    dist = R / math.tan(math.atan(18 / cam.data.lens)) * 1.15
    cam.location = ctr + d * dist; cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()
    S.render.filepath = f"{pre}_{name}.png"; bpy.ops.render.render(write_still=True)
print("rendered", flush=True)
