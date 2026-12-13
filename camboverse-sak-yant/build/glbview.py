import bpy, sys, math, mathutils
A = sys.argv[sys.argv.index("--") + 1:]; src, out, yaw = A[0], A[1], float(A[2])
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=src)
obs = [o for o in sc.objects if o.type == "MESH"]
for o in obs: print(o.name, len(o.data.polygons), [m.name for m in o.data.materials])
bb = [o.matrix_world @ mathutils.Vector(c) for o in obs for c in o.bound_box]
lo = mathutils.Vector([min(v[i] for v in bb) for i in range(3)]); hi = mathutils.Vector([max(v[i] for v in bb) for i in range(3)])
c = (lo + hi) / 2; r = (hi - lo).length
if "body" in src: c.z = lo.z + (hi.z - lo.z) * 0.75; r = 0.9
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
d = r * 1.6; a = math.radians(yaw)
cam.location = c + mathutils.Vector((math.sin(a) * d, -math.cos(a) * d, 0.05 * d))
cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
for p, e in (((2, -3, 3), 400), ((-3, 3, 2), 250), ((3, 3, 1), 150)):
    L = bpy.data.objects.new("l", bpy.data.lights.new("l", "AREA")); L.data.energy = e; L.data.size = 2
    L.location = c + mathutils.Vector(p); L.rotation_euler = (c - L.location).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(L)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.05, 0.05, 1)
sc.render.engine = "CYCLES"; sc.cycles.samples = 16; sc.render.resolution_x = 700; sc.render.resolution_y = 800
sc.render.filepath = out; bpy.ops.render.render(write_still=True)
