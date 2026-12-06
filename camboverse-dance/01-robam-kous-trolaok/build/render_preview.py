"""render_preview.py — silent preview of the CamboVerse Kous pair GLB: imports the GLB (proves it plays), a 3/4 stage
camera, Workbench, PNG frames.
  blender -b -P render_preview.py -- GLB OUTDIR STEP [W H [VIEW=q|front [FIRST LAST]]]
SPDX-License-Identifier: Apache-2.0 — CamboVerse Center"""
import bpy, sys, math, os
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
glb, out, step = a[0], a[1], int(a[2]); W, H = (int(a[3]), int(a[4])) if len(a) > 4 else (1280, 720)
view = a[5] if len(a) > 5 else "q"; f0 = int(a[6]) if len(a) > 6 else 1; f1 = int(a[7]) if len(a) > 7 else 0
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
S = bpy.context.scene; S.render.fps = 30
bpy.ops.import_scene.gltf(filepath=glb)
bpy.ops.mesh.primitive_plane_add(size=12, location=(0, -0.4, 0)); fl = bpy.context.object
m = bpy.data.materials.new("floor"); m.diffuse_color = (0.30, 0.30, 0.32, 1); fl.data.materials.append(m)
for mt in bpy.data.materials:
    if mt.node_tree and "Principled BSDF" in mt.node_tree.nodes:
        mt.diffuse_color = tuple(mt.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value)
cam_loc, aim = ((3.4, -5.4, 1.7), (0, -0.35, 0.85)) if view == "q" else ((0, -6.2, 1.5), (0, -0.35, 0.85))
bpy.ops.object.camera_add(location=cam_loc); cam = bpy.context.object; S.camera = cam; cam.data.lens = 40
d = Vector(aim) - Vector(cam_loc); cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
S.render.engine = "BLENDER_WORKBENCH"; S.display.shading.light = "STUDIO"; S.display.shading.color_type = "MATERIAL"
S.display.shading.show_shadows = True; S.display.shading.show_cavity = False
S.world = S.world or bpy.data.worlds.new("w"); S.world.color = (0.12, 0.12, 0.14)
S.render.resolution_x, S.render.resolution_y = W, H; S.render.resolution_percentage = 100
S.render.image_settings.file_format = "PNG"; S.view_settings.view_transform = "Standard"
end = f1 or 8310
os.makedirs(out, exist_ok=True)
for fr in range(f0, end + 1, step):
    S.frame_set(fr); S.render.filepath = f"{out}/f{fr:05d}.png"; bpy.ops.render.render(write_still=True)
print("done", flush=True)
