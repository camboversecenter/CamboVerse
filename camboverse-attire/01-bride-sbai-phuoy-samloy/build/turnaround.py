"""turnaround.py — studio + camera for the KA3D bride. A BUILD script for render_job.py / the RunPod Blender worker.
SCENE_ARGS: {"blend": "ka3d_bride.blend" (path, or relative to this script / cwd), "angle": 0..315 (0 = front, 90 = her left side,
180 = back), "shot": "full" | "sbai" | "jewel" | "back_hair"}"""
import bpy, json, math, os
from mathutils import Vector
A = json.loads(os.environ.get("SCENE_ARGS", "{}"))
bp = A.get("blend", "ka3d_bride.blend")
if not os.path.isabs(bp):
    for base in (os.getcwd(), os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else "."):
        if os.path.exists(os.path.join(base, bp)): bp = os.path.join(base, bp); break
bpy.ops.wm.open_mainfile(filepath=bp)
sc = bpy.context.scene
objs = [o for o in sc.objects if o.name.startswith("KA3D_")]
H = max((o.matrix_world @ Vector(c)).z for o in objs for c in o.bound_box)
# backdrop: plain warm grey, seamless curve
w = bpy.data.worlds.new("studio"); sc.world = w; w.use_nodes = True
BG = tuple(A.get("bg", (0.36, 0.33, 0.30))) + (1,)   # optional backdrop colour (linear)
bpy.context.scene.view_settings.exposure = float(A.get("exposure", 0.0))      # optional: darker or lighter overall
w.node_tree.nodes["Background"].inputs[0].default_value = BG; w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0)); fl = bpy.context.object
m = bpy.data.materials.new("backdrop"); m.use_nodes = True
m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = BG; m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
fl.data.materials.append(m); fl.is_shadow_catcher = True
ang = math.radians(float(A.get("angle", 0))); shot = A.get("shot", "full")
shots = {"full": (Vector((0, 0, H * 0.5)), 4.6, 50), "sbai": (Vector((0.05, 0, H * 0.72)), 1.9, 70),
         "jewel": (Vector((0, 0, H * 0.80)), 1.5, 85), "back_hair": (Vector((0, 0, H * 0.88)), 1.3, 85), "waist": (Vector((0.0, 0, H * 0.66)), 1.4, 85), "back": (Vector((0.08, 0, H * 0.55)), 2.6, 70), "shoulder": (Vector((0.09, 0, H * 0.81)), 1.1, 85), "wrist": (Vector((0.20, 0, H * 0.53)), 1.0, 85), "feet": (Vector((0.0, 0, H * 0.06)), 1.6, 85)}
tgt, dist, lens = shots[shot]
# camera orbits; angle 0 looks at her front (she faces −Y); positive angles go toward her LEFT side (+X)
d = Vector((math.sin(ang), -math.cos(ang), 0))
bpy.ops.object.camera_add(location=tgt + d * dist + Vector((0, 0, 0.05))); cam = bpy.context.object; cam.data.lens = lens
cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler(); sc.camera = cam
cam.data.sensor_fit = "VERTICAL"
# soft studio light that travels with the camera: big key, fill, rim
def area(off, energy, size, col=(1, 1, 1)):
    R = Vector((d.y, -d.x, 0))  # camera right
    loc = tgt + d * off[1] + R * off[0] + Vector((0, 0, off[2]))
    bpy.ops.object.light_add(type="AREA", location=loc); l = bpy.context.object
    l.data.energy = energy; l.data.size = size; l.data.color = col
    l.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
area((1.8, 3.0, 1.6), 420, 3.0, (1.0, 0.97, 0.92)); area((-2.2, 2.2, 0.6), 150, 3.5); area((-0.8, -2.5, 1.8), 260, 1.5, (1.0, 0.95, 0.85))
sc.view_settings.view_transform = "Standard"

# optional sway for a preview video: {"sway": 38} turns the view front → her left → front → her right → front over the frame range
if A.get("sway"):
    f0, f1 = int(A.get("frame_start", 1)), int(A.get("frame_end", 1)); amp = math.radians(float(A["sway"]))
    piv = bpy.data.objects.new("pivot", None); sc.collection.objects.link(piv); piv.location = (tgt.x, tgt.y, 0)
    bpy.context.view_layer.update()
    for o in [cam] + [o for o in sc.objects if o.type == "LIGHT"]:
        mw = o.matrix_world.copy(); o.parent = piv; o.matrix_world = mw
    sc.frame_start, sc.frame_end = f0, f1
    for f in range(f0, f1 + 1):
        t = (f - f0) / max(1, f1 - f0)
        piv.rotation_euler = (0, 0, amp * math.sin(2 * math.pi * t)); piv.keyframe_insert("rotation_euler", frame=f)
