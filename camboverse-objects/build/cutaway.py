"""cutaway.py -- <in.blend> <out.png> cam_xyz tgt_xyz lens : removes the back half (y > 0) of the lon body to show the cone."""
import sys, bpy, bmesh
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
for o in list(bpy.data.objects):
    if o.type == "MESH" and o.name.split("_")[0] in ("lon", "tru") and not o.name.endswith(("_cone", "_entrance")):
        bm = bmesh.new(); bm.from_mesh(o.data)
        mw = o.matrix_world
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if ({'z': (mw @ v.co).z > 0.10, 'yneg': (mw @ v.co).y < 0.0}.get(a[9] if len(a) > 9 else '', (mw @ v.co).y > -0.005))], context="VERTS")
        bm.to_mesh(o.data); bm.free()
sc = bpy.context.scene
cam = bpy.data.objects.new("cc", bpy.data.cameras.new("cc")); sc.collection.objects.link(cam); sc.camera = cam
p = Vector([float(v) for v in a[2:5]]); t = Vector([float(v) for v in a[5:8]])
cam.location = p; cam.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = float(a[8]); cam.data.clip_start = 0.005
sc.render.resolution_x, sc.render.resolution_y = 900, 680; sc.cycles.samples = 32
sc.render.filepath = a[1]; bpy.ops.render.render(write_still=True)
