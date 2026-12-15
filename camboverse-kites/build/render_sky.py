"""render_sky.py — preview renders of a kite GLB against the sky (imports the GLB, so it checks the file itself).
  blender -b --factory-startup -P render_sky.py -- GLB OUTPREFIX [SIZE] [SAMPLES]
Writes OUTPREFIX_front.jpg (from below, as seen flying), _quarter.jpg and _back.jpg (the bamboo frame).
SPDX-License-Identifier: Apache-2.0 — CamboVerse Center"""
import bpy, math, sys
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
glb, pre = a[0], a[1]
SZ = int(a[2]) if len(a) > 2 else 900
SMP = int(a[3]) if len(a) > 3 else 64
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=glb)
S = bpy.context.scene
ms = [o for o in S.objects if o.type == "MESH"]
pts = [o.matrix_world @ Vector(c) for o in ms for c in o.bound_box]
lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
ctr = (lo + hi) / 2; R = (hi - lo).length / 2

w = S.world or bpy.data.worlds.new("sky"); S.world = w; w.use_nodes = True
nt = w.node_tree; bg = nt.nodes["Background"]
sky = nt.nodes.new("ShaderNodeTexSky")
try:
    sky.sky_type = "NISHITA"; sky.sun_elevation = math.radians(38); sky.sun_rotation = math.radians(200)
except Exception:
    pass
nt.links.new(sky.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.35
bpy.ops.object.light_add(type="SUN", rotation=(math.radians(50), 0, math.radians(200)))
bpy.context.object.data.energy = 2.2; bpy.context.object.data.angle = math.radians(1.5)

bpy.ops.object.camera_add(); cam = bpy.context.object; S.camera = cam; cam.data.lens = 50
S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = SMP; S.cycles.use_denoising = True
S.render.resolution_x = S.render.resolution_y = SZ
S.view_settings.view_transform = "AgX"; S.render.image_settings.file_format = "JPEG"; S.render.image_settings.quality = 88
for name, az, el in (("front", -90, -12), ("quarter", -55, -20), ("back", 90, -8)):
    d = Vector((math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el))))
    dist = R / math.tan(math.atan(18 / cam.data.lens)) * 1.1
    cam.location = ctr + d * dist
    cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()
    S.render.filepath = f"{pre}_{name}.jpg"; bpy.ops.render.render(write_still=True)
print("rendered", flush=True)
