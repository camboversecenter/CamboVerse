"""thom_asset.py <worn.blend> <out.glb> <out.png> — the sbai thom cape (and its side panel) on its own, as shaped on the
figure: keep only those objects, export a GLB, and render one front three-quarter view (no body)."""
import bpy, sys, math
from mathutils import Vector
blend, glb, png = sys.argv[-3:]
bpy.ops.wm.open_mainfile(filepath=blend); sc = bpy.context.scene
keep = ("KA3D_sbai_thom", "KA3D_sbai_thom_tail")
for o in list(sc.objects):
    if o.name not in keep: bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", export_apply=True, export_image_format="AUTO")
obs = list(sc.objects); dg = bpy.context.evaluated_depsgraph_get()
pts = [o.matrix_world @ Vector(c) for o in obs for c in o.evaluated_get(dg).bound_box]
lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
c = (lo + hi) / 2; size = max((hi - lo).x, (hi - lo).y, (hi - lo).z)
w = bpy.data.worlds.new("studio"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.36, 0.33, 0.30, 1)
a = math.radians(float(__import__("os").environ.get("ANG", "150"))); d = Vector((math.sin(a), -math.cos(a), 0.2)).normalized()
sc.render.resolution_x, sc.render.resolution_y = 700, 1000
bpy.ops.object.camera_add(location=c + d * size * 2.2); cam = bpy.context.object; cam.data.lens = 50
cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler(); sc.camera = cam
for loc, e in ((c + Vector((1.5, -2.5, 2.0)), 350), (c + Vector((-2.5, -1.5, 0.5)), 120), (c + Vector((1.0, 2.5, 1.5)), 350)):
    bpy.ops.object.light_add(type="AREA", location=loc); l = bpy.context.object; l.data.energy = e; l.data.size = 2
    l.rotation_euler = (c - loc).to_track_quat("-Z", "Y").to_euler()
sc.view_settings.view_transform = "Standard"; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 32
sc.render.filepath = png; bpy.ops.render.render(write_still=True); print("THOM ASSET", glb, "size %.2f m" % size)
