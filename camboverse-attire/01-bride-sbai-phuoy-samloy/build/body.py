"""body.py — the KA3D bride's body from MPFB2 (CC0 MakeHuman mesh): adult Cambodian woman, neutral face, static pose."""
import bpy, math, addon_utils
from importlib import import_module
from mathutils import Vector

def _mpfb():
    m = [x.__name__ for x in addon_utils.modules() if x.__name__.endswith(".mpfb")][0]
    addon_utils.enable(m, default_set=True)
    return import_module(m + ".services.humanservice").HumanService

MACROS = {"gender": 0.0, "age": 0.5, "muscle": 0.45, "weight": 0.42, "proportions": 0.6, "height": 0.56,
          "cupsize": 0.45, "firmness": 0.55, "race": {"asian": 1.0, "caucasian": 0.0, "african": 0.0}}

def build(arm_down_deg=37.0, leg_in_deg=None, macros=None, arm_swing_deg=0.0, elbow_deg=8.0, elbow_in_deg=0.0):
    import os
    leg_in_deg = float(os.environ.get("LEG", "-6.5")) if leg_in_deg is None else leg_in_deg
    HS = _mpfb()
    body = HS.create_human(macro_detail_dict=macros or MACROS, mask_helpers=True)
    body.name = "KA3D_body"
    rig = HS.add_builtin_rig(body, "default")
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="POSE")
    for side, s in (("L", 1), ("R", -1)):
        pb = rig.pose.bones["upperarm01." + side]; pb.rotation_mode = "XYZ"
        # rotate the arm down toward the body around the bone's local axis (sign found by test)
        pb.rotation_euler = (math.radians(arm_swing_deg), 0, math.radians(-s * arm_down_deg))
        fa = rig.pose.bones["lowerarm01." + side]; fa.rotation_mode = "XYZ"; fa.rotation_euler = (math.radians(elbow_deg), 0, math.radians(-s * elbow_in_deg))
    for side, s in (("L", 1), ("R", -1)):
        ul = rig.pose.bones["upperleg01." + side]; ul.rotation_mode = "XYZ"
        ul.rotation_euler = (0, 0, math.radians(-s * leg_in_deg))
    bpy.ops.object.mode_set(mode="OBJECT")
    # bake: shape keys + armature + helper mask → one static mesh
    bpy.context.view_layer.objects.active = body
    for o in bpy.context.selected_objects: o.select_set(False)
    body.select_set(True)
    if body.data.shape_keys:
        body.shape_key_add(name="mix", from_mix=True)
        for k in list(body.data.shape_keys.key_blocks)[:-1]: body.shape_key_remove(k)
        body.shape_key_remove(body.data.shape_keys.key_blocks[0])
    for md in list(body.modifiers):
        bpy.ops.object.modifier_apply(modifier=md.name)
    bpy.data.objects.remove(rig)
    return body

def bbox(o):
    vs = [o.matrix_world @ v.co for v in o.data.vertices]
    return Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs))), Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
