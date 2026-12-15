"""render_field.py — preview renders of a farm tool GLB standing on bare earth (imports the GLB, so it checks the file itself).
  blender -b --factory-startup -P render_field.py -- GLB OUTPREFIX [WIDTH] [SAMPLES] [CLOSE_PART]
Use absolute paths. Writes OUTPREFIX_side.jpg (the right side), _quarter.jpg (from ahead, on the right), _rear.jpg (from
behind, on the left) and _close.jpg (CLOSE_PART, default share, close), and two clean drawings on white: _elevation.jpg
(the side, orthographic) and _plan.jpg (from above, orthographic; the beam to the right).
SPDX-License-Identifier: Apache-2.0 — CamboVerse Center"""
import bpy, math, sys
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
glb, pre = a[0], a[1]
W = int(a[2]) if len(a) > 2 else 1600
SMP = int(a[3]) if len(a) > 3 else 64
CLOSE = a[4] if len(a) > 4 else "share"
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
    sky.sky_type = "NISHITA"; sky.sun_elevation = math.radians(35); sky.sun_rotation = math.radians(220)
except Exception:
    pass
nt.links.new(sky.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.35
bpy.ops.object.light_add(type="SUN", rotation=(math.radians(50), 0, math.radians(-35)))
bpy.context.object.data.energy = 2.2; bpy.context.object.data.angle = math.radians(2)

bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0))        # dry red-brown earth
earth = bpy.data.materials.new("earth"); earth.use_nodes = True
b = earth.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.13, 0.075, 0.042, 1); b.inputs["Roughness"].default_value = 0.95
bpy.context.object.data.materials.append(earth)

bpy.ops.object.camera_add(); cam = bpy.context.object; S.camera = cam; cam.data.lens = 50
S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = SMP; S.cycles.use_denoising = True
S.render.resolution_x = W; S.render.resolution_y = W * 9 // 16
S.view_settings.view_transform = "AgX"; S.render.image_settings.file_format = "JPEG"; S.render.image_settings.quality = 88
half_v = math.atan(18 * 9 / 16 / cam.data.lens)                       # vertical half angle, sensor 36 mm wide
cross = [o for o in ms if o.name.endswith("_" + CLOSE)]
cp = [o.matrix_world @ Vector(c) for o in cross for c in o.bound_box] or pts
cc = sum(cp, Vector()) / len(cp)
for name, target, az, el, reach in (("side", ctr, -90, 6, R * 0.62),
                                    ("quarter", ctr, -38, 14, R * 0.80),
                                    ("rear", ctr, 140, 16, R * 0.80),
                                    ("close", cc, -50, 18, 0.30)):
    d = Vector((math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el))))
    cam.location = target + d * (reach / math.tan(half_v))
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    S.render.filepath = f"{pre}_{name}.jpg"; bpy.ops.render.render(write_still=True)
# clean drawings: no ground, an even white studio, orthographic
for o in list(S.objects):
    if o.type == "MESH" and o.name.startswith("Plane"): bpy.data.objects.remove(o)
nt.links.clear(); bg.inputs["Color"].default_value = (1, 1, 1, 1); bg.inputs["Strength"].default_value = 1.0
nt.links.new(bg.outputs["Background"], nt.nodes["World Output"].inputs["Surface"])
S.view_settings.view_transform = "Standard"
cam.data.type = "ORTHO"
span = hi.x - lo.x
for name, d, up_h in (("elevation", Vector((0, -1, 0)), hi.z - lo.z), ("plan", Vector((0, 0, 1)), hi.y - lo.y)):
    cam.data.ortho_scale = span * 1.08
    S.render.resolution_y = int(W * up_h * 1.15 / span)
    cam.location = ctr + d * 30
    cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler() if name == "elevation" else (0, 0, 0)
    S.render.filepath = f"{pre}_{name}.jpg"; bpy.ops.render.render(write_still=True)
print("rendered", flush=True)
