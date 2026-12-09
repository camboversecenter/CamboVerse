"""closeup.py <in.blend> <out.png> x y z  tx ty tz [lens] — one close-up render."""
import sys, bpy
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
sc = bpy.context.scene
cam = bpy.data.objects.new("cc", bpy.data.cameras.new("cc")); sc.collection.objects.link(cam); sc.camera = cam
p = Vector([float(v) for v in a[2:5]]); t = Vector([float(v) for v in a[5:8]])
cam.location = p; cam.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = float(a[8]) if len(a) > 8 else 50; cam.data.clip_start = 0.005
sc.render.resolution_x, sc.render.resolution_y = 900, 680; sc.cycles.samples = 32
sc.render.filepath = a[1]; bpy.ops.render.render(write_still=True)
