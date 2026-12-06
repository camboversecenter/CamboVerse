"""check_glb.py — re-import a CamboVerse Dance GLB and compare its bones with the joint dumps it was built from.

  blender -b -P check_glb.py -- GLB WOMAN_JOINTS MAN_JOINTS

Prints the worst distance (metres) between a bone head and its joint over ~30 sample frames (expect 0.0), and the
largest turn of any bone between two frames over the whole dance. SPDX-License-Identifier: Apache-2.0 — CamboVerse Center
"""
import bpy, gzip, json, sys
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
glb, wj, mj = a[0], a[1], a[2]
def load(p): return json.load(gzip.open(p, "rt", encoding="utf-8") if p.endswith(".gz") else open(p))
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
S = bpy.context.scene; S.render.fps = 30          # the importer converts glTF seconds with the scene's fps
bpy.ops.import_scene.gltf(filepath=glb)
arms = {o.name: o for o in bpy.data.objects if o.type == "ARMATURE"}
D = {"KousWoman": load(wj), "KousMan": load(mj)}
pairs = {"hips": "hips", "leftUpperArm": "shoL", "rightUpperArm": "shoR", "leftHand": "wriL", "rightHand": "wriR",
         "leftLowerLeg": "kneeL", "rightLowerLeg": "kneeR", "leftFoot": "ankL", "rightFoot": "ankR"}
n = len(D["KousMan"]["frames"]); worst = 0.0
for fr in range(1, n + 1, max(2, n // 30 // 2 * 2)):    # odd frames: keys exist on them in both tiers
    S.frame_set(fr)
    for nm, d in D.items():
        ob = arms[nm]; f = d["frames"][fr - 1]; off = Vector((0, -d.get("stage_dy", 0.0), 0))
        for b, j in pairs.items():
            worst = max(worst, ((ob.matrix_world @ ob.pose.bones[b].head) - (Vector(f[j]) + off)).length)
print(f"worst joint error: {worst:.4f} m")
prev, turn = {}, {}
for fr in range(1, n + 1):
    S.frame_set(fr)
    for ob in arms.values():
        for pb in ob.pose.bones:
            q = (ob.matrix_world @ pb.matrix).to_quaternion(); k = (ob.name, pb.name)
            if k in prev:
                t = q.rotation_difference(prev[k]).angle * 57.2958; t = min(t, 360 - t)
                if t > turn.get(k, (0, 0))[0]: turn[k] = (round(t, 1), fr)
            prev[k] = q
for k, v in sorted(turn.items(), key=lambda kv: -kv[1][0])[:8]: print("largest turn per frame:", k, f"{v[0]}° at frame {v[1]}")
