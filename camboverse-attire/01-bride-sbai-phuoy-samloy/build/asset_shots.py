"""asset_shots.py <blend> <out_dir> — render each garment / jewel ON ITS OWN (no body), one PNG per asset.
The camera frames each asset's bounding box from the front (she faces -Y), slightly from above."""
import bpy, sys, math, os
from mathutils import Vector
blend, out = sys.argv[-2], sys.argv[-1]; os.makedirs(out, exist_ok=True)
GROUPS = [("sbai_phuoy", ["KA3D_sbai_phuoy", "KA3D_sbai_fringe", "KA3D_sbai_brooch"], 0),
          ("sbai_phuoy_back", ["KA3D_sbai_phuoy", "KA3D_sbai_fringe", "KA3D_sbai_brooch"], 180),
          ("samloy", ["KA3D_samloy", "KA3D_samloy_pleats", "KA3D_samloy_waistband"], 0),
          ("bodice", ["KA3D_bodice"], 20),
          ("belt", ["KA3D_belt"], 0),
          ("khsae_chheang", ["KA3D_khsae_chheang_1", "KA3D_khsae_chheang_2", "KA3D_khsae_chheang_3"], 0),
          ("pendant_necklace", ["KA3D_pendant_necklace"], 0),
          ("earring", ["KA3D_earring_R"], 0),
          ("bangles", ["KA3D_bangle_L%d" % i for i in range(1, 6)], 60),
          ("anklets", ["KA3D_anklet_L1", "KA3D_anklet_L2"], 30),
          ("hairpin_fan", ["KA3D_hair_fan"], 180)]
for name, keep, ang in GROUPS:
    bpy.ops.wm.open_mainfile(filepath=blend); sc = bpy.context.scene
    for o in list(sc.objects):
        if o.name not in keep: bpy.data.objects.remove(o, do_unlink=True)
    obs = [o for o in sc.objects]
    dg = bpy.context.evaluated_depsgraph_get()
    pts = [o.matrix_world @ Vector(c) for o in obs for c in o.evaluated_get(dg).bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    c = (lo + hi) / 2; size = max((hi - lo).x, (hi - lo).y, (hi - lo).z)
    w = bpy.data.worlds.new("studio"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.36, 0.33, 0.30, 1)
    a = math.radians(ang); d = Vector((math.sin(a), -math.cos(a), 0.25)).normalized()
    sc.render.resolution_x = sc.render.resolution_y = 800
    bpy.ops.object.camera_add(location=c + d * size * 2.4); cam = bpy.context.object; cam.data.lens = 50
    cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler(); sc.camera = cam
    def area(loc, e, s):
        bpy.ops.object.light_add(type="AREA", location=loc); l = bpy.context.object; l.data.energy = e * size * size; l.data.size = size * 2
        l.rotation_euler = (c - loc).to_track_quat("-Z", "Y").to_euler()
    R = Vector((-d.y, d.x, 0)).normalized()
    area(c + (d + R * 0.8 + Vector((0, 0, 0.6))) * size * 2.5, 900, 1); area(c + (d - R + Vector((0, 0, 0.2))) * size * 2.5, 350, 1)
    area(c + (-d + Vector((0, 0, 0.8))) * size * 2.5, 500, 1)
    sc.view_settings.view_transform = "Standard"
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 32; sc.cycles.use_denoising = True
    sc.render.filepath = os.path.join(out, name + ".png"); bpy.ops.render.render(write_still=True)
    print("SHOT", name, "size %.2f m" % size)
