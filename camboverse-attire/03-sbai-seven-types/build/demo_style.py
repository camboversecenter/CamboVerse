"""demo_style.py <in.blend> <out.blend> <r,g,b> — recolour the samloy to the colour the booklet shows with this sbai
(MoCFA 2026 pp. 32-33; colour measured from the photo, used as a number only). The woven pattern keeps its light
and dark (its value), the hue becomes the booklet's."""
import bpy, sys
src, dst, rgb = sys.argv[-3], sys.argv[-2], [float(v) for v in sys.argv[-1].split(",")]
bpy.ops.wm.open_mainfile(filepath=src)
lin = [min(1.0, (c * 1.15) ** 2.2) for c in rgb]             # photo is shaded: lift a little toward the cloth's own colour
def recolour(m):
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; bc = b.inputs["Base Color"]
    if bc.links:
        img = bc.links[0].from_node; im = img.image; px = list(im.pixels[:]) if im else []
        mean = (sum(0.2126 * px[i] + 0.7152 * px[i + 1] + 0.0722 * px[i + 2] for i in range(0, len(px), 4 * 97)) / max(1, len(px) // (4 * 97))) or 0.5
        bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(img.outputs["Color"], bw.inputs[0])
        mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 1.0 / mean
        nt.links.new(bw.outputs[0], mu.inputs[0])
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0
        mx.inputs[6].default_value = lin + [1]; nt.links.new(mu.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], bc)
    else:
        bc.default_value = lin + [1]
    b.inputs["Metallic"].default_value = min(b.inputs["Metallic"].default_value, 0.3) if not b.inputs["Metallic"].links else b.inputs["Metallic"].default_value
done = set()
for n in ("KA3D_samloy", "KA3D_samloy_pleats", "KA3D_samloy_waistband", "KA3D_samloy_tail", "KA3D_chong_kben", "KA3D_chong_kben_L", "KA3D_chong_kben_R"):
    o = bpy.data.objects.get(n)
    for m in (o.data.materials if o else []):
        if m and m.name not in done: recolour(m); done.add(m.name)
print("RECOLOURED", sorted(done), [round(c, 3) for c in lin])
bpy.ops.wm.save_as_mainfile(filepath=dst, compress=True)
