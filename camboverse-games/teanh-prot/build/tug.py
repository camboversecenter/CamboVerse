"""tug.py — ល្បែងទាញព្រ័ត្រ (Teanh Prot, tug of war): the rope, the gong, the two sides and the key moments.

Source: «ល្បែងប្រជាប្រិយខ្មែរ», Institut Bouddhique 1964, game 14 (book pp.56–59).
Run:  python tug.py -- <out_dir> <glb|renders|all>     env: PCT, SPP

World: the middle of the rope is at the origin, the rope runs along x. The men pull toward -x, the women toward +x.
Metres, z up.
"""
import sys, os
sys.path.insert(0, os.environ.get("GMLIB", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib")))
from gm import *

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/tug"; WHAT = argv[1] if len(argv) > 1 else "all"
os.makedirs(OUT, exist_ok=True)
ROPE_L = 20.0      # p.57: about 20 m or more
N_MEN, N_WOMEN = 8, 10   # p.57: e.g. men 8, women 10 (the women's side has at least 2 more)
M_ROPE = mat("rope_hide", (0.36, 0.24, 0.14), 0.8)
M_GONG = mat("gong_bronze", (0.55, 0.40, 0.16), 0.35)
M_BEAT = mat("beater", (0.80, 0.75, 0.62), 0.8)
M_MARK = mat("mark", (0.38, 0.30, 0.22), 1.0)

def rope(z=0.92, x0=-ROPE_L / 2, x1=ROPE_L / 2, sag=0.0, name="prot"):
    """p.57: the rope «ខ្សែព្រ័ត្រ» is twisted from cow or buffalo hide, or made of rattan, about 20 m long"""
    me = bpy.data.meshes.new(name); bm = bmesh.new(); r, ring, segs = 0.022, 10, 240
    rows = []
    for i in range(segs + 1):
        t = i / segs; x = x0 + (x1 - x0) * t
        zz = z - sag * 4 * t * (1 - t)
        row = []
        for j in range(ring):
            a = 2 * math.pi * j / ring + t * 260            # twisted strands show as a spiral
            rr = r * (1 + 0.15 * math.cos(3 * (2 * math.pi * j / ring) + t * 900))
            row.append(bm.verts.new((x, rr * math.cos(a), zz + rr * math.sin(a))))
        rows.append(row)
    for i in range(segs):
        for j in range(ring):
            bm.faces.new((rows[i][j], rows[i][(j + 1) % ring], rows[i + 1][(j + 1) % ring], rows[i + 1][j]))
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o); o.data.materials.append(M_ROPE); return o

def gong(at=V(0, -1.2, 0), yaw=0.0):
    """p.57: a drum, a gong (គងម៉ង់) or a cymbal-gong (គាំង), beaten when the pulling starts. A bossed gong hung on a
    small wooden frame (our own design)."""
    o = []
    T = Matrix.Translation(at) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
    def put(ob):
        bpy.context.view_layer.update(); ob.matrix_world = T @ ob.matrix_world; o.append(ob)
    for y in (-0.36, 0.36):
        put(box("gong_post", V(0, y, 0.55), (0.05, 0.05, 1.10), M_WOOD))
    put(box("gong_bar", V(0, 0, 1.08), (0.06, 0.82, 0.05), M_WOOD))
    put(box("gong_foot", V(0, 0, 0.02), (0.36, 0.82, 0.04), M_WOOD))
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.26, depth=0.06, location=(0, 0, 0.66), rotation=(0, math.radians(90), 0))
    g = bpy.context.object; g.name = "gong"; g.data.materials.append(M_GONG); bpy.ops.object.shade_smooth(); put(g)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=0.07, location=(0.03, 0, 0.66))
    b = bpy.context.object; b.name = "gong_boss"; b.scale = (0.7, 1, 1); b.data.materials.append(M_GONG); bpy.ops.object.shade_smooth(); put(b)
    for y in (-0.12, 0.12):
        s = cyl("gong_cord", M_ROPE); put_seg(s, V(0, y, 0.90), V(0, y * 0.8, 1.08), 0.006); put(s)
    return o, T

def beater(at, d):
    s = cyl("beater_stick", M_WOOD); put_seg(s, at, at + d * 0.34, 0.012)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=0.045, location=at + d * 0.36)
    h = bpy.context.object; h.name = "beater_head"; h.data.materials.append(M_BEAT); bpy.ops.object.shade_smooth()

def puller(pre, x, side, k, msh, strong=False, phase="pull"):
    """one puller beside the rope. side: -1 men (pull toward -x, face +x), +1 women (face -x).
    k: alternate sides of the rope (0/1)."""
    yaw = 0.0 if side < 0 else 180.0
    yo = (0.24 if k % 2 == 0 else -0.24)
    at = V(x, yo * (1 if side < 0 else -1) * -1, 0)
    if phase == "ready":
        p = P(hip=V(-0.05, 0, 0.80), lean=8, fL=V(0.22, 0.12, 0), fR=V(-0.26, -0.12, 0))
    else:
        p = P(hip=V(-0.20, 0, 0.72), lean=-22, fL=V(0.28, 0.13, 0), fR=V(-0.06, -0.13, 0.0))
    # both hands on the rope, one in front of the other
    rz = 0.92 if phase == "ready" else 0.86
    h1 = bpos(at, yaw, V(x, 0, rz)) + V(0.30, 0, 0); h2 = bpos(at, yaw, V(x, 0, rz)) + V(0.08, 0, 0)
    h1.x = max(h1.x, 0.22); h2.x = max(h2.x, 0.02)
    sgn = 1 if yo * (1 if side < 0 else -1) * -1 > 0 else -1
    p.update(hL=h1 if sgn < 0 else h2, hR=h2 if sgn < 0 else h1, eL=V(0, 1, -0.5), eR=V(0, -1, -0.5),
             look=V(3, -sgn * 0.6, 1.3 if phase == "ready" else 1.6))
    body(pre, p, at, yaw, M_BODY, msh)

def teams(phase="pull", near=0.9):
    """p.58: a big strong man and woman hold the two ends; a big strong man and woman stand at the middle and lead
    their side; the smaller, weaker players stand in the middle of each side"""
    for i in range(N_MEN):
        x = -(near + i * 0.72); puller("m%d_" % i, x, -1, i, M_SA, phase=phase)
    for i in range(N_WOMEN):
        x = near + i * 0.62; puller("w%d_" % i, x, +1, i, M_SB, phase=phase)

def caller(phase="pull"):
    """p.58: a man with the drum or gong stands in the middle near the two leaders and starts calling «យក្សអរ!!»;
    the pullers answer «ហ៊ឺយ!» three times, then pull; the gong is beaten all through the pull"""
    _, T = gong(V(0.0, -1.35, 0), 90.0)
    gpos = T @ V(0, 0, 0.66); at = V(0.0, -1.95, 0); yaw = 90.0
    hit = bpos(at, yaw, gpos) + V(-0.30, -0.10, 0.06)
    p = P(hip=V(-0.04, 0, 0.90), lean=6, hR=hit, eR=V(-0.3, -1, -0.2),
          hL=V(0.30, 0.30, 1.40 if phase == "ready" else 1.0), eL=V(0, 1, 0.2), look=V(1, 2.5, 1.6))
    J, _ = body("caller_", p, at, yaw, M_BODY, M_SK)
    beater(J["fistR"], (gpos - J["fistR"]).normalized())

def centre_mark():
    box("mark_middle", V(0, 0, 0.003), (0.04, 2.2, 0.004), M_MARK)

def sc_overview():
    clear(); ground(26, 10); centre_mark(); rope(); teams("pull"); caller("pull")
def sc_ready():
    clear(); ground(26, 10); centre_mark(); rope(z=0.92); teams("ready"); caller("ready")
def sc_pull():
    clear(); ground(26, 10); centre_mark(); rope(z=0.86, x0=-ROPE_L / 2 - 0.6, x1=ROPE_L / 2 - 0.6); teams("pull"); caller("pull")
def sc_gong():
    clear(); ground(6, 6); gong(V(0, 0, 0), 0.0); beater(V(0.30, 0.05, 0.55), V(-0.6, -0.1, 0.4).normalized())

SCENES = dict(overview=sc_overview, ready=sc_ready, pull=sc_pull, gong=sc_gong)
CAMS = dict(
    overview=[("high", V(0.0, -11.5, 6.5), V(0, 0, 0.5), 30), ("end", V(-12.5, -3.8, 2.6), V(0, 0, 0.8), 30)],
    ready=[("middle", V(0.6, 5.4, 1.7), V(0, 0, 0.9), 30), ("low", V(3.6, -3.2, 1.2), V(0, 0, 0.9), 30)],
    pull=[("middle", V(0.6, 5.4, 1.7), V(0, 0, 0.9), 30), ("low", V(-3.8, -3.0, 1.2), V(0, 0, 0.9), 30)],
    gong=[("close", V(1.8, -1.2, 1.2), V(0, 0, 0.6), 35)])

if __name__ == "__main__":
    if WHAT in ("glb", "all"):
        clear(); rope(); export(os.path.join(OUT, "tug_rope.glb"))
        clear(); gong(V(0, 0, 0)); beater(V(0.30, 0.05, 0.55), V(-0.6, -0.1, 0.4).normalized()); export(os.path.join(OUT, "tug_gong.glb"))
        for k in ("overview", "ready", "pull"):
            SCENES[k](); export(os.path.join(OUT, "tug_%s.glb" % k))
    if WHAT in ("renders", "all"):
        for k, f in SCENES.items():
            f()
            for nm, loc, aim, lens in CAMS[k]:
                setup_render(loc, aim, lens); render(os.path.join(OUT, "r_%s_%s.png" % (k, nm)))
    print("done")
