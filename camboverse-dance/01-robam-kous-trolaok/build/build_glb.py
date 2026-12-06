"""build_glb.py — CamboVerse Dance: turn the joint dump of each dancer (jdump.py) into two animated humanoid skeletons
with simple mannequin skins, and export glTF 2.0 binaries in two tiers.

  blender -b -P build_glb.py -- WOMAN_JOINTS MAN_JOINTS OUT_PREFIX      (or: python build_glb.py … with the bpy module)

WOMAN_JOINTS / MAN_JOINTS: the joint dumps in ../motion/ (.json or .json.gz).

Writes OUT_PREFIX-normal.glb (15 fps keys, 8-sided limbs), OUT_PREFIX-ultra.glb (30 fps keys, 16-sided limbs) and
OUT_PREFIX.stats.json. Bone names follow the VRM 1.0 humanoid names (hips, spine, chest, neck, head, leftUpperArm …),
so the motion can be retargeted to any humanoid. Rest pose = T-pose, facing −Y in Blender (+Z in glTF), metres.
SPDX-License-Identifier: Apache-2.0 — CamboVerse Center
"""
import bpy, bmesh, gzip, json, math, os, sys
from mathutils import Vector, Matrix, Quaternion

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
W_JSON, M_JSON, OUT = argv[0], argv[1], argv[2]
def load(p): return json.load(gzip.open(p, "rt", encoding="utf-8") if p.endswith(".gz") else open(p))

# bone: (name, parent, head joint, tail joint, roll reference)
BONES = [
    ("hips", None, "hips", "hipsTop", "pel"),
    ("spine", "hips", "hips", "mid", "mid"),
    ("chest", "spine", "mid", "neck", "tor"),
    ("neck", "chest", "neck", "neckTop", "tor"),
    ("head", "neck", "neckTop", "headTop", "head"),
]
for s, S_ in (("L", "left"), ("R", "right")):
    BONES += [
        (f"{S_}Shoulder", "chest", "neck", f"sho{s}", "tor"),
        (f"{S_}UpperArm", f"{S_}Shoulder", f"sho{s}", f"elb{s}", "tor"),
        (f"{S_}LowerArm", f"{S_}UpperArm", f"elb{s}", f"wri{s}", "tor"),
        (f"{S_}Hand", f"{S_}LowerArm", f"wri{s}", f"hand{s}", "tor"),
        (f"{S_}UpperLeg", "hips", f"hip{s}", f"knee{s}", "yaw"),
        (f"{S_}LowerLeg", f"{S_}UpperLeg", f"knee{s}", f"ank{s}", "yaw"),
        (f"{S_}Foot", f"{S_}LowerLeg", f"ank{s}", f"toe{s}", "up"),
    ]

def M3(v): return Matrix((v[0:3], v[3:6], v[6:9]))

def joints(f, dims, kneel, dy):
    """All joint positions of one frame in the shared stage world (the man's world)."""
    off = Vector((0, -dy, 0))
    P = {k: Vector(v) + off for k, v in f.items() if not k.startswith(("_", "R", "fa"))}
    R = {"tor": M3(f["Rtor"]), "pel": M3(f["Rpel"]), "head": M3(f["Rhead"]), "yaw": M3(f["Ryaw"]), "mid": M3(f["Rmid"])}
    P["hipsTop"] = P["hips"] + R["pel"] @ Vector((0, 0, 0.12))
    P["mid"] = P["hips"] + R["mid"] @ Vector((0, 0, dims["SPINE"] * 0.45))
    P["neckTop"] = P["neck"] + R["tor"] @ Vector((0, 0, dims["NECK"]))
    P["headTop"] = P["head"] + R["head"] @ Vector((0, 0, 0.11))
    fwd = R["yaw"] @ Vector((0, -1, 0))
    for s in "LR":
        P[f"hand{s}"] = P[f"wri{s}"] + Vector(f[f"fa{s}"]).normalized() * 0.16
        # kneeling (_up = 0): the instep lies on the floor, toes pointing back; standing (_up = 1): toes forward. In between
        # the foot swings smoothly through pointing down (the driver's shoe switched at _up = 0.5 in one frame)
        u_ = max(0.0, min(1.0, f.get(f"_up{s}", 1.0))) if kneel else 1.0
        ph = math.pi * (1.0 - u_)
        P[f"toe{s}"] = P[f"ank{s}"] + (fwd * math.cos(ph) + Vector((0, 0, -1)) * math.sin(ph)) * 0.15 + Vector((0, 0, -0.05 + 0.04 * (1 - u_)))
    R["up"] = None
    return P, R

MAX_BEND_DEG = 20.0   # per frame (30 fps)
def smooth_elbows(PR):
    """Keep shoulder and wrist EXACT (so the shells still meet) and both arm segments at their exact lengths, but let the
    elbow's bend direction turn at most MAX_BEND_DEG per frame. In the fast raises the wrist passes within ~12 cm of the
    shoulder; there the driver's two-bone IK swings the elbow up to ~170° in one frame. The hand turns with the forearm."""
    for s in "LR":
        nprev = None
        for P, R in PR:
            S_, E, W = P[f"sho{s}"], P[f"elb{s}"], P[f"wri{s}"]
            d = W - S_
            if d.length < 1e-4: continue
            u = d.normalized(); a = (E - S_).dot(u); perp = (E - S_) - u * a; h = perp.length
            if h < 1e-5: continue
            n = perp / h
            if nprev is not None:
                q = nprev - u * nprev.dot(u)
                if q.length > 1e-4:
                    q.normalize(); ang = math.degrees(q.angle(n))
                    if ang > MAX_BEND_DEG:
                        ax = q.cross(n)
                        ax = ax.normalized() if ax.length > 1e-6 else u
                        n = (Quaternion(ax, math.radians(MAX_BEND_DEG)) @ q).normalized()
            E2 = S_ + u * a + n * h
            fa_old = (W - E).normalized(); fa_new = (W - E2).normalized()
            hd = (P[f"hand{s}"] - W)
            P[f"hand{s}"] = W + fa_old.rotation_difference(fa_new) @ hd
            P[f"elb{s}"] = E2; nprev = n

def frame_mat(head, tail, zref):
    y = (tail - head).normalized()
    z = zref - y * zref.dot(y)
    if z.length < 1e-4: z = Vector((0, 0, 1)) - y * y.z
    if z.length < 1e-4: z = Vector((0, -1, 0)) - y * (-y.y)
    z.normalize(); x = y.cross(z).normalized(); z = x.cross(y).normalized()
    M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = head
    return M

def anat_ref(rkey, R):
    if rkey == "up": return Vector((0, 0, 1))
    return R[rkey] @ Vector((0, -1, 0))   # the body part's forward

def build_dancer(name, data, dy, colours, seg, step):
    dims, kneel, frames = data["dims"], data["kneel"], data["frames"]
    PR = [joints(f, dims, kneel, dy) for f in frames]
    smooth_elbows(PR)
    # ---- rest lengths = median over the dance
    L = {}
    for b, par, h, t, rk in BONES:
        ds = sorted((P[t] - P[h]).length for P, _ in PR); L[b] = ds[len(ds) // 2]
    hipw = sorted((P["hipL"] - P["hipR"]).length for P, _ in PR)[len(PR) // 2] / 2
    # ---- T-pose rest joints (facing −Y, left = +X)
    up = Vector((0, 0, 1)); hipz = L["leftUpperLeg"] + L["leftLowerLeg"] + 0.07
    T = {"hips": Vector((0, -dy, hipz))}
    T["hipsTop"] = T["hips"] + up * L["hips"]; T["mid"] = T["hips"] + up * L["spine"]; T["neck"] = T["mid"] + up * L["chest"]
    T["neckTop"] = T["neck"] + up * L["neck"]; T["headTop"] = T["neckTop"] + up * L["head"]
    for s, sg, S_ in (("L", 1, "left"), ("R", -1, "right")):
        X = Vector((sg, 0, 0))
        T[f"sho{s}"] = T["neck"] + Vector((sg * math.sqrt(max(L[f"{S_}Shoulder"] ** 2 - 0.02 ** 2, 1e-4)), 0, -0.02))
        T[f"elb{s}"] = T[f"sho{s}"] + X * L[f"{S_}UpperArm"]; T[f"wri{s}"] = T[f"elb{s}"] + X * L[f"{S_}LowerArm"]
        T[f"hand{s}"] = T[f"wri{s}"] + X * L[f"{S_}Hand"]
        T[f"hip{s}"] = T["hips"] + Vector((sg * hipw, 0, -0.03))
        T[f"knee{s}"] = T[f"hip{s}"] - up * L[f"{S_}UpperLeg"]; T[f"ank{s}"] = T[f"knee{s}"] - up * L[f"{S_}LowerLeg"]
        T[f"toe{s}"] = T[f"ank{s}"] + Vector((0, -1, 0)) * math.sqrt(max(L[f"{S_}Foot"] ** 2 - 0.05 ** 2, 1e-4)) + Vector((0, 0, -0.05))
    # ---- armature
    arm = bpy.data.armatures.new(name + "Rig"); ob = bpy.data.objects.new(name, arm); bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob; ob.select_set(True); bpy.ops.object.mode_set(mode="EDIT")
    for b, par, h, t, rk in BONES:
        eb = arm.edit_bones.new(b); eb.head, eb.tail = T[h], T[t]
        zr = Vector((0, 0, 1)) if rk == "up" else Vector((0, -1, 0))
        if abs((T[t] - T[h]).normalized().dot(zr)) > 0.9: zr = Vector((0, 0, 1))
        eb.align_roll(zr)
        if par: eb.parent = arm.edit_bones[par]; eb.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")
    REST = {b.name: b.matrix_local.copy() for b in arm.bones}
    # ---- the mannequin skin (rigid: every part is weighted to one bone)
    mesh_ob = make_skin(name, ob, T, L, colours, seg, dy)
    # ---- animation: exact world matrices → pose-bone basis (loc + quat), smooth roll (parallel transport + body anchor)
    n = len(PR); zprev = {}; qprev = {}
    chans = {b: ([], []) for b, *_ in BONES}
    for i, (P, R) in enumerate(PR):
        W = {}
        for b, par, h, t, rk in BONES:
            y = (P[t] - P[h]).normalized(); za = anat_ref(rk, R)
            za = za - y * za.dot(y)
            zp = zprev.get(b)
            if zp is not None:
                zp = zp - y * zp.dot(y)
                ref = (zp.normalized() * 0.85 + za.normalized() * 0.15) if za.length > 1e-3 and zp.length > 1e-3 else (zp if zp.length > 1e-3 else za)
            else: ref = za
            Wm = frame_mat(P[h], P[t], ref); W[b] = Wm; zprev[b] = Wm.col[2].xyz.copy()
            basis = REST[b].inverted() @ Wm if par is None else REST[b].inverted() @ REST[par] @ W[par].inverted() @ Wm
            loc, q, _sc = basis.decompose()
            if b in qprev and q.dot(qprev[b]) < 0: q = -q
            qprev[b] = q
            chans[b][0].append(loc); chans[b][1].append(q)
    act = bpy.data.actions.new(name + "_kous"); ob.animation_data_create(); ob.animation_data.action = act
    fr = list(range(1, n + 1))
    for b, (locs, qs) in chans.items():
        for path, vals, k in ((f'pose.bones["{b}"].location', locs, 3), (f'pose.bones["{b}"].rotation_quaternion', qs, 4)):
            for idx in range(k):
                fc = act.fcurve_ensure_for_datablock(ob, path, index=idx)
                fc.keyframe_points.add(n)
                co = [0.0] * (2 * n)
                co[0::2] = fr; co[1::2] = [v[idx] for v in vals]
                fc.keyframe_points.foreach_set("co", co)
                fc.keyframe_points.foreach_set("interpolation", [1] * n)   # LINEAR
                fc.update()
    for pb in ob.pose.bones: pb.rotation_mode = "QUATERNION"
    # NLA: both dancers' actions on a track of the same name → one glTF animation that plays both
    tr = ob.animation_data.nla_tracks.new(); tr.name = "robam_kous_trolaok"
    tr.strips.new("robam_kous_trolaok", 1, act); ob.animation_data.action = None
    return ob, mesh_ob, n, {b: round(v, 4) for b, v in L.items()}

def mat(name, rgb, rough=0.6):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True; bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*rgb, 1); bs.inputs["Roughness"].default_value = rough
    return m

def make_skin(name, arm_ob, T, L, colours, seg, dy):
    bm = bmesh.new(); dl = bm.verts.layers.deform.verify(); groups = []; mats = []
    def gi(b):
        if b not in groups: groups.append(b)
        return groups.index(b)
    def mi(m):
        if m not in mats: mats.append(m)
        return mats.index(m)
    def add(geom_fn, bone, m, **kw):
        res = geom_fn(bm, **kw); vs = res["verts"]; g = gi(bone)
        for v in vs: v[dl][g] = 1.0
        fs = {f for v in vs for f in v.link_faces}
        for f in fs: f.material_index = mi(m); f.smooth = True
        return vs
    def tube(bone, a, b, r0, r1, m):
        d = b - a; Ln = d.length
        vs = add(bmesh.ops.create_cone, bone, m, cap_ends=True, segments=seg, radius1=r0, radius2=r1, depth=Ln)
        rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
        bmesh.ops.transform(bm, matrix=Matrix.Translation((a + b) / 2) @ rot, verts=vs)
    def blob(bone, c, sx, sy, sz, m):
        vs = add(bmesh.ops.create_uvsphere, bone, m, u_segments=seg, v_segments=max(4, seg // 2), radius=1.0)
        bmesh.ops.transform(bm, matrix=Matrix.Translation(c) @ Matrix.Diagonal((sx, sy, sz, 1)), verts=vs)
    SK, TOP, BOT, HAIR, SHELL = colours["skin"], colours["top"], colours["bottom"], colours["hair"], colours["shell"]
    hz = T["hips"]
    blob("hips", hz + Vector((0, 0, -0.02)), 0.17, 0.11, 0.13, BOT)
    tube("spine", hz, T["mid"], 0.13, 0.125, TOP)
    blob("chest", (T["mid"] + T["neck"]) / 2 + Vector((0, 0, 0.02)), 0.16, 0.10, 0.17, TOP)
    tube("neck", T["neck"], T["neckTop"], 0.042, 0.04, SK)
    blob("head", T["neckTop"] + Vector((0, 0, 0.11)), 0.078, 0.092, 0.11, SK)
    blob("head", T["neckTop"] + Vector((0, 0.02, 0.135)), 0.085, 0.09, 0.105, HAIR)
    for s, S_ in (("L", "left"), ("R", "right")):
        blob(f"{S_}Shoulder", T[f"sho{s}"], 0.05, 0.05, 0.05, TOP)
        tube(f"{S_}UpperArm", T[f"sho{s}"], T[f"elb{s}"], 0.045, 0.04, TOP if colours["long_sleeves"] else SK)
        blob(f"{S_}LowerArm", T[f"elb{s}"], 0.04, 0.04, 0.04, TOP if colours["long_sleeves"] else SK)
        tube(f"{S_}LowerArm", T[f"elb{s}"], T[f"wri{s}"], 0.038, 0.03, TOP if colours["long_sleeves"] else SK)
        tube(f"{S_}Hand", T[f"wri{s}"], T[f"hand{s}"], 0.028, 0.022, SK)
        c = T[f"wri{s}"] + (T[f"hand{s}"] - T[f"wri{s}"]) * 0.4 + Vector((0, -0.03, 0))
        blob(f"{S_}Hand", c, 0.06, 0.035, 0.06, SHELL)   # the coconut shell held in the palm (rest: palm faces −Y)
        tube(f"{S_}UpperLeg", T[f"hip{s}"], T[f"knee{s}"], 0.085, 0.07, BOT)
        blob(f"{S_}LowerLeg", T[f"knee{s}"], 0.065, 0.065, 0.065, BOT)
        tube(f"{S_}LowerLeg", T[f"knee{s}"], T[f"ank{s}"], 0.07, 0.06, BOT if colours["long_legs"] else SK)
        tube(f"{S_}Foot", T[f"ank{s}"] + Vector((0, 0, -0.03)), T[f"toe{s}"] + Vector((0, 0, 0.02)), 0.04, 0.035, SK)
    me = bpy.data.meshes.new(name + "Body"); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    mo = bpy.data.objects.new(name + "Body", me); bpy.context.scene.collection.objects.link(mo)
    for g in groups: mo.vertex_groups.new(name=g)
    mo.parent = arm_ob; md = mo.modifiers.new("Armature", "ARMATURE"); md.object = arm_ob
    return mo

def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.armatures, bpy.data.actions, bpy.data.materials):
        for x in list(coll): coll.remove(x)

stats = {"name": "Robam Kous Trolaok — pair v1", "fps_source": 30, "tiers": {}}
for tier, seg, step in (("normal", 8, 2), ("ultra", 16, 1)):
    clear()
    S = bpy.context.scene; S.render.fps = 30
    W = load(W_JSON); Mn = load(M_JSON)
    skin = mat("skin", (0.62, 0.36, 0.24), 0.45); hair = mat("hair", (0.01, 0.008, 0.008), 0.3); shell = mat("shell", (0.16, 0.07, 0.03), 0.45)
    wcol = dict(skin=skin, hair=hair, shell=shell, top=mat("woman_top", (0.30, 0.012, 0.025), 0.35), bottom=mat("woman_sampot", (0.015, 0.015, 0.018), 0.4), long_sleeves=True, long_legs=True)
    mcol = dict(skin=skin, hair=hair, shell=shell, top=mat("man_shirt", (0.80, 0.74, 0.60), 0.5), bottom=mat("man_sampot", (0.22, 0.025, 0.035), 0.4), long_sleeves=False, long_legs=False)
    wo, wb, n, wl = build_dancer("KousWoman", W, W.get("stage_dy", 0.70), wcol, seg, step)
    mo_, mb, n2, ml = build_dancer("KousMan", Mn, Mn.get("stage_dy", 0.0), mcol, seg, step)
    S.frame_start, S.frame_end = 1, n
    path = f"{OUT}-{tier}.glb"
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_animations=True, export_animation_mode="NLA_TRACKS",
                              export_frame_range=False, export_frame_step=step, export_force_sampling=True,
                              export_optimize_animation_size=True, export_skins=True, export_yup=True, export_apply=False)
    tris = sum(len(p.vertices) - 2 for o in (wb, mb) for p in o.data.polygons)
    stats["tiers"][tier] = {"file": os.path.basename(path), "bytes": os.path.getsize(path), "triangles": tris,
                            "bones_per_dancer": len(BONES), "keys_fps": 30 // step, "frames_source": n,
                            "duration_s": round(n / 30, 2)}
    stats["bone_lengths_m"] = {"KousWoman": wl, "KousMan": ml}
    print(tier, stats["tiers"][tier], flush=True)
stats["bones"] = [{"name": b, "parent": p} for b, p, *_ in BONES]
json.dump(stats, open(f"{OUT}.stats.json", "w"), indent=2, ensure_ascii=False)
