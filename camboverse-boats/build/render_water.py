"""render_water.py — preview renders of a boat GLB on calm river water (imports the GLB, so it checks the file itself).
  blender -b --factory-startup -P render_water.py -- GLB OUTPREFIX [WIDTH] [SAMPLES] [WATER_Z]
Writes OUTPREFIX_side.jpg (the starboard side), _quarter.jpg (from ahead of the bow) and _bow.jpg (the head), and two
clean drawings on white: _elevation.jpg (the side, orthographic) and _plan.jpg (from above, orthographic).
SPDX-License-Identifier: Apache-2.0 — CamboVerse Center"""
import bpy, math, sys
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
glb, pre = a[0], a[1]
W = int(a[2]) if len(a) > 2 else 1600
SMP = int(a[3]) if len(a) > 3 else 64
WZ = float(a[4]) if len(a) > 4 else -0.28
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=glb)
S = bpy.context.scene
ms = [o for o in S.objects if o.type == "MESH"]
pts = [o.matrix_world @ Vector(c) for o in ms for c in o.bound_box]
lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
ctr = (lo + hi) / 2

w = S.world or bpy.data.worlds.new("sky"); S.world = w; w.use_nodes = True
nt = w.node_tree; bg = nt.nodes["Background"]
sky = nt.nodes.new("ShaderNodeTexSky")
try:
    sky.sky_type = "NISHITA"; sky.sun_elevation = math.radians(30); sky.sun_rotation = math.radians(220)
except Exception:
    pass
nt.links.new(sky.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.35
bpy.ops.object.light_add(type="SUN", rotation=(math.radians(55), 0, math.radians(-30)))
bpy.context.object.data.energy = 2.6; bpy.context.object.data.angle = math.radians(1.5)

bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, WZ))       # the river: brown-green, a little glossy
water = bpy.data.materials.new("water"); water.use_nodes = True
b = water.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.20, 0.16, 0.09, 1); b.inputs["Roughness"].default_value = 0.12
bpy.context.object.data.materials.append(water)

bpy.ops.object.camera_add(); cam = bpy.context.object; S.camera = cam; cam.data.lens = 50
S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = SMP; S.cycles.use_denoising = True
S.render.resolution_x = W; S.render.resolution_y = W * 9 // 20
S.view_settings.view_transform = "AgX"; S.render.image_settings.file_format = "JPEG"; S.render.image_settings.quality = 88
half_fov = math.atan(18 / cam.data.lens)                               # horizontal, sensor 36 mm wide
span = hi.x - lo.x
heads = [o for o in ms if "bow_prow" in o.name or "bow_cloths" in o.name]
hp = [o.matrix_world @ Vector(c) for o in heads for c in o.bound_box] or pts
bow = sum(hp, Vector()) / len(hp)
for name, target, az, el, reach in (("side", ctr, -90, 7, span / 2 * 1.06),
                                    ("quarter", ctr + Vector((span * 0.08, 0, 0)), -28, 10, span / 2 * 0.72),
                                    ("bow", bow, -60, 4, 1.3)):
    d = Vector((math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el))))
    cam.location = target + d * (reach / math.tan(half_fov))
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    S.render.filepath = f"{pre}_{name}.jpg"; bpy.ops.render.render(write_still=True)
# clean drawings: no water, an even white studio, orthographic
for o in list(S.objects):
    if o.type == "MESH" and o.name.startswith("Plane"): bpy.data.objects.remove(o)
nt.links.clear(); bg.inputs["Color"].default_value = (1, 1, 1, 1); bg.inputs["Strength"].default_value = 1.0
nt.links.new(bg.outputs["Background"], nt.nodes["World Output"].inputs["Surface"])
S.view_settings.view_transform = "Standard"
cam.data.type = "ORTHO"
for name, d, up_h in (("elevation", Vector((0, -1, 0)), (hi.z - lo.z)), ("plan", Vector((0, 0, 1)), (hi.y - lo.y))):
    cam.data.ortho_scale = span * 1.04
    S.render.resolution_y = max(240, int(W * max(up_h * 1.6, span * 0.12) / span))
    cam.location = ctr + d * 60
    cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler() if name == "elevation" else (0, 0, 0)   # plan: bow to the right
    S.render.filepath = f"{pre}_{name}.jpg"; bpy.ops.render.render(write_still=True)
print("rendered", flush=True)
