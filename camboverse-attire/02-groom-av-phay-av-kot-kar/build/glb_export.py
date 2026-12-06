"""glb_export.py <in.blend> <out.glb> — export the KA3D_ objects of a figure as one GLB (textures embedded)."""
import bpy, sys
src, out = sys.argv[-2:]
bpy.ops.wm.open_mainfile(filepath=src)
for o in bpy.context.scene.objects: o.select_set(o.name.startswith("KA3D_"))
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_apply=True, use_selection=True, export_yup=True)
print("GLB", out)
