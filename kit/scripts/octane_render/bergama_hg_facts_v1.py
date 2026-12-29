# -*- coding: utf-8 -*-
"""Lists what the installed Human Generator holds, names and measures only (no add-on file is copied, nothing is rendered or saved to the library).  v1, 29 Dec 2026
Run: blender -b --factory-startup --python bergama_hg_facts_v1.py -- <Human Generator content folder> <output folder>
Processor only, safe beside an Octane render.  Works when the log ends with END and every line of facts.json "errors" is empty or explained."""
import json, math, os, sys, time, traceback
import bpy
CONTENT, OUT = sys.argv[sys.argv.index("--") + 1:][:2]
os.makedirs(OUT, exist_ok=True)
T0, R = time.time(), {"errors": []}
POSES = ["HG_walking_3", "HG_walking_5", "HG_Walking", "HG_walking_2", "HG_walking_4", "HG_walking_6", "HG_sitting_straight", "HG_sitting_legs_together", "HG_sitting_legs_together_2", "HG_sitting_hands_together", "HG_sitting_explaining", "HG_sitting_body_forward", "HG_sitting_straight_looking_at_phone", "HG_gesturing", "HG_Standing_arm_out_direction", "HG_Standing_arms_out_front", "HG_standing_looking_up", "HG_Standing_looking_back", "HG_Standing_looking_at_watch", "HG_standing_talking_on_phone", "Standing F (Legs Cross 001)", "Sitting 006 (Indian F)"]
base = lambda p: os.path.splitext(os.path.basename(str(p)))[0]


def step(name, f):
    t = time.time()
    try:
        R[name] = f()
    except Exception as x:
        R["errors"].append("%s: %r" % (name, x)); traceback.print_exc()
    print("HGF %5.0f s  %s (%.1f s)" % (time.time() - T0, name, time.time() - t), flush=True)
    json.dump(R, open(os.path.join(OUT, "facts.json"), "w", encoding="utf-8"), indent=1, default=str)


def sockets(tree, deep=0):
    """group inputs with their values, and the kinds of nodes inside"""
    out = []
    for n in tree.nodes:
        if n.bl_idname == "ShaderNodeGroup" and n.node_tree:
            out.append({"group": n.node_tree.name, "inputs": {s.name: (round(s.default_value, 4) if isinstance(s.default_value, float) else [round(q, 4) for q in s.default_value]) if hasattr(s, "default_value") and not isinstance(s.default_value, str) and s.type in ("VALUE", "RGBA", "VECTOR") else s.type for s in n.inputs}, "linked": [s.name for s in n.inputs if s.is_linked], "inside": sockets(n.node_tree, deep + 1) if deep < 1 else []})
        elif n.bl_idname == "ShaderNodeBsdfPrincipled":
            out.append({"principled": {s.name: [round(q, 4) for q in s.default_value] if s.type in ("RGBA", "VECTOR") else round(s.default_value, 4) for s in n.inputs if hasattr(s, "default_value") and s.type in ("VALUE", "RGBA", "VECTOR")}, "linked": [s.name for s in n.inputs if s.is_linked]})
        elif n.bl_idname == "ShaderNodeTexImage" and n.image:
            out.append({"picture": n.label or n.name, "size": list(n.image.size)})
    return out


def objects(h):
    return {o.name: {"type": o.type, "points": len(o.data.vertices) if o.type == "MESH" else None, "faces": len(o.data.polygons) if o.type == "MESH" else None, "materials": [m.name for m in o.data.materials if m] if o.type == "MESH" else None, "modifiers": ["%s:%s%s" % (m.type, m.name, "" if m.show_viewport else " (off)") for m in o.modifiers], "shape_keys": len(o.data.shape_keys.key_blocks) if o.type == "MESH" and o.data.shape_keys else 0} for o in h.objects if o}


def skeleton(rig):
    d = rig.animation_data.drivers if rig.animation_data else []
    return [{"bone": b.name, "parent": b.parent.name if b.parent else "", "head": [round(q, 4) for q in b.head_local], "tail": [round(q, 4) for q in b.tail_local], "deform": b.use_deform, "constraints": [c.type for c in rig.pose.bones[b.name].constraints], "driven": any('"%s"' % b.name in q.data_path for q in d)} for b in rig.data.bones]


def angles(rig):
    """rounded to 5 degrees: a description of the pose, not the pose"""
    P = rig.pose.bones; v = lambda a, b: P[b].head - P[a].head
    five = lambda x: int(5 * round(x / 5))
    ang = lambda a, b: five(math.degrees(a.angle(b)))
    out = {"trunk_from_upright": ang(v("spine", "neck"), __import__("mathutils").Vector((0, 0, 1)))}
    for s in "LR":
        out.update({"knee_" + s: ang(v("thigh." + s, "shin." + s), v("shin." + s, "foot." + s)), "thigh_from_down_" + s: ang(v("thigh." + s, "shin." + s), __import__("mathutils").Vector((0, 0, -1))), "elbow_" + s: ang(v("upper_arm." + s, "forearm." + s), v("forearm." + s, "hand." + s)), "arm_from_down_" + s: ang(v("upper_arm." + s, "forearm." + s), __import__("mathutils").Vector((0, 0, -1)))})
        for f in ("index", "middle", "ring", "pinky"):
            a, b, c = ("f_%s.%s.%s" % (f, j, s) for j in ("01", "02", "03"))
            out["finger_%s_%s" % (f, s)] = [ang(v(a, b), v(b, c)), ang(v(b, c), P[c].tail - P[c].head)]
    hip = (P["thigh.L"].head.z + P["thigh.R"].head.z) / 2
    out["hip_height_m"], out["ankles_z_m"] = round(hip, 2), [round(P["foot." + s].head.z, 2) for s in "LR"]
    return out


def main():
    import addon_utils
    bpy.ops.wm.read_homefile(use_empty=True, use_factory_startup=True)
    addon_utils.enable("HumGen3D", default_set=True)
    p = bpy.context.preferences.addons["HumGen3D"].preferences
    p.skip_url_request = True
    p.filepath_ = os.path.join(CONTENT, "")
    bpy.context.preferences.use_preferences_save = False
    bpy.context.view_layer.update()
    ctx = bpy.context
    import HumGen3D
    from HumGen3D import Human
    step("versions", lambda: {"blender": bpy.app.version_string, "python": sys.version.split()[0], "addon_bl_info": str(getattr(HumGen3D, "bl_info", {}).get("version")), "addon_version": str(getattr(HumGen3D, "__version__", None)), "api_top": [q for q in dir(HumGen3D) if not q.startswith("_")]})
    step("content_packs", lambda: sorted(os.listdir(os.path.join(CONTENT, "content_packs"))))
    for sex in ("female", "male"):
        H = {}
        step(sex + "_presets", lambda: [base(q) for q in Human.get_preset_options(sex, context=ctx)])

        def born():
            t = time.time(); o = Human.get_preset_options(sex, context=ctx)
            H["h"] = Human.from_preset(next(q for q in o if base(q) == {"female": "Luna", "male": "Kent"}[sex]), context=ctx, prettify_eevee=False)
            return round(time.time() - t, 1)
        step(sex + "_seconds_from_preset", born)
        h = H.get("h")
        if h is None:
            continue
        for n, o in (("outfits", h.clothing.outfit), ("shoes", h.clothing.footwear), ("hair", h.hair.regular_hair), ("poses", h.pose), ("expressions", h.expression)) + ((("face_hair", h.hair.face_hair),) if sex == "male" else ()):
            step("%s_%s" % (sex, n), lambda: [os.path.join(os.path.basename(os.path.dirname(str(q))), base(q)) for q in o.get_options(ctx)])
        step(sex + "_skin_textures", lambda: [base(q) for q in h.skin.texture.get_options(ctx)])
        for n in ("body", "face"):
            step("%s_%s_sliders" % (sex, n), lambda: {k.name: round(k.value, 3) for k in getattr(h, n).keys})
        step(sex + "_skin_values", lambda: h.skin.as_dict())
        step(sex + "_objects", lambda: objects(h))
        step(sex + "_body_shape_keys", lambda: [k.name for k in h.objects.body.data.shape_keys.key_blocks])
        step(sex + "_vertex_groups", lambda: [g.name for g in h.objects.body.vertex_groups])
        step(sex + "_materials", lambda: {m.name: sockets(m.node_tree) for o in h.objects if o and o.type == "MESH" for m in o.data.materials if m and m.node_tree})
        step(sex + "_skeleton", lambda: skeleton(h.objects.rig))

        def dress():
            out = {}
            for q in h.clothing.outfit.get_options(ctx):
                t = time.time()
                try:
                    h.clothing.outfit.set(q, ctx)
                    out[base(q)] = {"garments": {o.name: {"points": len(o.data.vertices), "faces": len(o.data.polygons), "modifiers": [m.type for m in o.modifiers], "corrective_keys": [k.name for k in o.data.shape_keys.key_blocks][:12] if o.data.shape_keys else [], "material_inputs": [s.name for m in o.data.materials if m and m.node_tree for n in m.node_tree.nodes if n.bl_idname == "ShaderNodeGroup" for s in n.inputs][:25]} for o in h.clothing.outfit.objects}, "seconds": round(time.time() - t, 1)}
                except Exception as x:
                    out[base(q)] = {"error": repr(x)[:200]}
            return out
        step(sex + "_garments", dress)

        def poses():
            out, o = {}, {base(q).lower(): q for q in h.pose.get_options(ctx)}
            for n in POSES:
                if n.lower() in o:
                    h.pose.set(o[n.lower()], ctx); ctx.view_layer.update(); out[n] = angles(h.objects.rig)
            return out
        step(sex + "_pose_angles", poses)

        def faces():
            out = {}
            for q in h.expression.get_options(ctx):
                have = {k.name for k in h.objects.body.data.shape_keys.key_blocks}
                try:
                    h.expression.set(q); out[base(q)] = [k.name for k in h.objects.body.data.shape_keys.key_blocks if k.name not in have]
                except Exception as x:
                    out[base(q)] = repr(x)[:150]
            return out
        step(sex + "_expression_keys", faces)
    print("END errors:", len(R["errors"]))


main()
