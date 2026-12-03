"""export_tiers.py <bride.blend> <out_dir> <name> — web tiers of the KA3D model: <name>-ultra.glb, <name>-normal.glb, <name>.stats.json.
Same pieces and materials in both; only geometry density and texture size differ (like CamboVerse's fashion-day model)."""
import bpy, sys, os, json
blend, out, name = sys.argv[-3:]
bpy.ops.wm.open_mainfile(filepath=blend)
objs = [o for o in bpy.context.scene.objects if o.type == "MESH" and o.name.startswith("KA3D_")]
def sel(o):
    for x in bpy.context.selected_objects: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o
def tris(o):
    o.data.calc_loop_triangles(); return len(o.data.loop_triangles)
for o in objs:                       # bake modifiers (no subdivision for the web)
    sel(o)
    for m in list(o.modifiers):
        if m.type == "SUBSURF": o.modifiers.remove(m)
        else: bpy.ops.object.modifier_apply(modifier=m.name)
def reduce_to(target):
    total = sum(tris(o) for o in objs); ratio = min(1.0, target / total)
    for o in objs:
        r = min(1.0, ratio * (2.2 if o.name in ("KA3D_body", "KA3D_sbai_phuoy", "KA3D_bodice") else 0.9))
        if r >= 0.999 or tris(o) < 300: continue
        sel(o); m = o.modifiers.new("lod", "DECIMATE"); m.ratio = r; bpy.ops.object.modifier_apply(modifier=m.name)
def export(tier, tex):
    for im in bpy.data.images:
        if min(im.size) > tex and im.size[0] > 0:   # long strips (the 40 x 240 cm sbai) keep their width at tex px
            f = tex / min(im.size); im.scale(max(1, int(im.size[0] * f)), max(1, int(im.size[1] * f)))
    for x in bpy.context.scene.objects: x.select_set(x in objs)
    path = os.path.join(out, f"{name}-{tier}.glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
                              export_image_format="JPEG", export_jpeg_quality=82)
    return {"bytes": os.path.getsize(path), "triangles": sum(tris(o) for o in objs), "meshes": len(objs), "texture_px": tex}
os.makedirs(out, exist_ok=True); stats = {}
for o in objs: o.data.validate()
reduce_to(110000); stats["ultra"] = export("ultra", 1024)
reduce_to(36000); stats["normal"] = export("normal", 512)
json.dump(stats, open(os.path.join(out, f"{name}.stats.json"), "w"), indent=2); print("STATS", json.dumps(stats))
