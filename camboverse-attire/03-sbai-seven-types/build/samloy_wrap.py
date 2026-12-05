"""samloy_wrap.py <in.blend> <out.blend> <mode> — change the lower garment of a worn figure to what MoCFA 2026 pp. 32-33 shows.
  wrap        «sampot samloy» as WRAPPED (booklet photos): diagonal drape folds across the front, running down toward the
              centre pleats, and the spare cloth bunched into a short hanging tail at her LEFT hip.
  chong_kben  «sampot chong kben» (chib phli photo, p. 33): the cloth taken between the legs, so it reads as full, loose
              trousers: one body from the waist to the crotch, then a full leg each side, gathered just below the knee.
Shapes are our reading of the photos; how a real one is tied is a question for a costume specialist."""
import bpy, bmesh, sys, os, math
import numpy as np
from mathutils import Vector
src, dst, mode = sys.argv[-3:]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=src)
import bride as BR
ob = bpy.data.objects
body = [o for o in ob if o.name.startswith("KA3D_body")][0]
L = BR.landmarks(body); co, H = L["co"], L["H"]
sk = ob["KA3D_samloy"]; mat = sk.data.materials[0]
plain = bpy.data.materials.get("KA3D_samloy_silk_plain") or mat
c = co[(~L["arm"]) & (np.abs(co[:, 2] - L["hip"]) < 0.02)][:, :2].mean(0)
z_top, hem = L["waist"] + 0.015, 0.075 * H

if mode == "wrap":
    # 1) drape folds: ridges along lines |u| + k (z_top - z) = const on the front, kept off the centre pleat band
    z_hi, z_lo = L["hip"] + 0.02, L["hip"] - 0.55
    me = sk.data
    for v in me.vertices:
        p = v.co; u = p.x - c[0]; fy = c[1] - p.y                     # fy > 0: front
        if fy <= 0 or abs(u) < 0.045 or not (z_lo < p.z < z_hi): continue
        q = abs(u) + 0.30 * (z_hi - p.z)
        ridge = max(0.0, math.cos(2 * math.pi * q / 0.07)) ** 2
        fade = math.sin(math.pi * (p.z - z_lo) / (z_hi - z_lo)) * min(1.0, (abs(u) - 0.045) / 0.03) * min(1.0, fy / 0.05)
        d = Vector((u, -fy, 0)).normalized()
        p += d * 0.018 * ridge * fade
    me.update()
    # 2) the bunched tail at her LEFT hip (+X is her left; front is -Y), hanging from the waist
    ang = -math.pi / 2 + 1.05
    out = Vector((math.cos(ang), math.sin(ang), 0)); side = Vector((-math.sin(ang), math.cos(ang), 0))
    zs = np.linspace(L["waist"] + 0.005, L["waist"] - 0.30, 40); NX = 25; verts, uvs = [], []
    rad = max(float(((co[(~L["arm"]) & (np.abs(co[:, 2] - L["hip"]) < 0.02)][:, :2] - c) @ np.array([math.cos(ang), math.sin(ang)])).max()), 0.12)
    for k, z in enumerate(zs):
        t = k / (len(zs) - 1); w = 0.10 * (1 - 0.45 * t)
        for j in range(NX):
            s = j / (NX - 1) - 0.5; tri = abs(((j / (NX - 1) * 8) % 1.0) - 0.5) * 2
            base = Vector((c[0], c[1], z)) + out * (rad + 0.030 + 0.014 * tri + 0.02 * t)
            verts.append(base + side * (s * w) + Vector((0, 0, 0))); uvs.append((j / (NX - 1), t))
    o = BR.mesh_obj("KA3D_samloy_tail", verts, BR.grid_faces(NX, len(zs)), uvs, plain, smooth=True)
    BR.solidify(o, 0.003, 0)
    print("WRAP done: folds + tail at the left hip")

elif mode == "chong_kben":
    bpy.data.objects.remove(ob["KA3D_samloy"])
    pl = ob.get("KA3D_samloy_pleats")                           # keep the front pleats, down to the knee: they hang over the fork
    if pl:
        bm = bmesh.new(); bm.from_mesh(pl.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < 0.42], context="VERTS"); bm.to_mesh(pl.data); bm.free()
    leg = L["leg"]; NA = 64; angs = np.linspace(0, 2 * np.pi, NA, endpoint=False); dirs = np.stack([np.cos(angs), np.sin(angs)], 1)
    def support(mask, z, cen, band=0.012):
        s = mask & (np.abs(co[:, 2] - z) < band)
        while s.sum() < 20 and band < 0.08: band *= 1.5; s = mask & (np.abs(co[:, 2] - z) < band)
        return ((co[s][:, :2] - cen) @ dirs.T).max(0) if s.sum() else np.full(NA, 0.06)
    trunk = ~L["arm"]
    # crotch: the lowest z where the body is still one piece across x = 0 (approx. where legs separate)
    z_cr = L["hip"] - 0.12
    s_hip = support(trunk, L["hip"], c)
    parts = []
    # body: waist to the crotch, full (a loose wrap)
    zs = np.linspace(z_top, z_cr - 0.06, 20); V, U = [], []
    for i in range(NA):
        for k, z in enumerate(zs):
            R = np.maximum(support(trunk, z, c)[i] + 0.012, s_hip[i] * (1.0 + 0.03 * k / (len(zs) - 1)) + 0.012) if z < L["hip"] else support(trunk, z, c)[i] + 0.008
            V.append((c[0] + dirs[i][0] * R, c[1] + dirs[i][1] * R, z)); U.append((i / NA * 3.0, (z - hem) / 0.30))
    for k, z in enumerate(zs):
        R = support(trunk, z, c)[0] + 0.012; V.append((c[0] + R, c[1], z)); U.append((3.0, (z - hem) / 0.30))
    parts.append(BR.mesh_obj("KA3D_chong_kben", V, BR.grid_faces(NA + 1, len(zs)), U, mat))
    # legs: from the crotch (wide, overlapping the body) to the gather below the knee
    z_g = 0.18 * H / 1.6 + 0.04                     # gathered low on the shin, above the anklets (booklet photo p. 33)
    for sgn, nm in ((1, "L"), (-1, "R")):
        m = leg & (np.sign(co[:, 0] - c[0]) == sgn)
        zs = np.linspace(z_cr + 0.02, z_g, 34); V, U = [], []
        cens = [co[m & (np.abs(co[:, 2] - z) < 0.02)][:, :2].mean(0) if (m & (np.abs(co[:, 2] - z) < 0.02)).sum() else c + [sgn * 0.09, 0] for z in zs]
        for i in range(NA):
            for k, z in enumerate(zs):
                t = k / (len(zs) - 1); cen = cens[k]
                base = support(m, z, cen)[i]
                full = 0.002 + 0.055 * math.sin(math.pi * min(1.0, 0.5 * t / 0.6)) * (1 if t < 0.6 else 1) - (0.030 * (t - 0.6) / 0.34 if t > 0.6 else 0)   # close at the top (no ledge), full from the thigh to the knee   # loose, a little fuller at the knee, gathered at the end
                if t > 0.94: full = 0.008
                R = base + 0.008 + full + (0.004 + 0.006 * t) * math.sin(angs[i] * 7 + 3 * t)   # soft folds, more toward the knee
                V.append((cen[0] + dirs[i][0] * R, cen[1] + dirs[i][1] * R, z)); U.append((i / NA * 1.6, (z - hem) / 0.30))
        for k, z in enumerate(zs):
            V.append(V[k]); U.append((1.6, U[k][1]))
        parts.append(BR.mesh_obj("KA3D_chong_kben_" + nm, V, BR.grid_faces(NA + 1, len(zs)), U, mat))
    for o in parts: BR.solidify(o, 0.003, -1)
    # the gathered ends: a narrow band each side
    print("CHONG KBEN done: body to %.2f m, legs gathered at %.2f m" % (z_cr, z_g))
col = bpy.data.collections.get("KA3D_bride")
for o in list(bpy.context.scene.collection.objects):
    if o.name.startswith("KA3D_") and col: bpy.context.scene.collection.objects.unlink(o); col.objects.link(o)
bpy.ops.wm.save_as_mainfile(filepath=dst, compress=True)
