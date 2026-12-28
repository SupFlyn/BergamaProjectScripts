# -*- coding: utf-8 -*-
"""Bergama: can a script make dressed people with Human Generator (HumGen3D)?  One woman, one man, adults, spring clothes, walking.  v1, 28 Dec 2026
Run: blender -b --factory-startup --python bergama_people_probe_v1.py -- <content folder of Human Generator> <output folder>
Writes people_probe.blend (finished meshes only: posed, clothed, skin under the clothes cut away), people_probe.json (what exists, triangles, materials).
Nothing is saved before the clothes are on.  No render, no network (update check switched off), user settings of Blender untouched (factory start)."""
import json, os, sys, time, traceback
import bpy

CONTENT, OUT = sys.argv[sys.argv.index("--") + 1:][:2]
os.makedirs(OUT, exist_ok=True)
T0 = time.time()
PEOPLE = {
    "woman": dict(gender="female", preset="Clara", age=32, cm=167, hair="Medium Side Part", outfit="Presentation", shoes="HG_Leather_Sneakers_Female", pose="HG_walking_3"),
    "man": dict(gender="male", preset="Theo", age=38, cm=179, hair="Short Side Part", outfit="On the road", shoes="HG_Suede_Sneakers_Male", pose="HG_walking_5"),
}
REPORT = {"people": {}}


def log(*a):
    print("BGH %5.0f s" % (time.time() - T0), *a, flush=True)


def pick(options, name):
    """the option whose file is called name"""
    for o in options:
        if os.path.splitext(os.path.basename(o))[0].lower() == name.lower():
            return o
    raise RuntimeError("no '%s' among %d options, e.g. %s" % (name, len(options), options[:3]))


def material(m):
    if m is None or not m.node_tree:
        return {}
    n = [q for q in m.node_tree.nodes]
    d = {"kinds": sorted({q.bl_idname for q in n}), "pictures": []}
    todo = list(n)
    while todo:
        q = todo.pop()
        if q.bl_idname == "ShaderNodeGroup" and q.node_tree:
            todo += list(q.node_tree.nodes)
        if q.bl_idname == "ShaderNodeTexImage" and q.image:
            d["pictures"].append("%s | %s | %dx%d" % (q.label or q.name, q.image.name, *q.image.size))
    b = next((q for q in n if q.bl_idname == "ShaderNodeBsdfPrincipled"), None)
    if b:
        d["linked"] = {s.name: s.links[0].from_node.bl_idname for s in b.inputs if s.is_linked}
    return d


def freeze(human, name, coll):
    """posed and masked copies without rig, shape keys and hidden skin"""
    dg = bpy.context.evaluated_depsgraph_get()
    out = []
    for o in [q for q in human.objects if q.type == "MESH"]:
        if o.hide_get() or o.hide_viewport or o.hide_render:
            log("   hidden, left out:", o.name)
            continue
        ev = o.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg)
        me.transform(o.matrix_world)
        new = bpy.data.objects.new("%s__%s" % (name, o.name), me)
        coll.objects.link(new)
        me.calc_loop_triangles()
        out.append((new, len(me.loop_triangles), [m.name if m else None for m in me.materials]))
    return out


def make(name, w):
    from HumGen3D import Human
    log(name, "starts")
    pre = pick(Human.get_preset_options(w["gender"]), w["preset"])
    h = Human.from_preset(pre, prettify_eevee=False)
    log("  from_preset", pre)
    r = REPORT["people"][name] = {"preset": pre, "failed": []}

    def step(label, f):
        try:
            v = f()
            log("  ok ", label)
            return v
        except Exception as x:
            r["failed"].append("%s: %r" % (label, x))
            log("FLAG", label, repr(x)[:300])
            traceback.print_exc()
    c = h.clothing
    r["outfits"], r["shoes"], r["poses"], r["hair"] = (step("options " + k, f) for k, f in (("outfit", c.outfit.get_options), ("footwear", c.footwear.get_options), ("pose", h.pose.get_options), ("hair", h.hair.regular_hair.get_options)))
    ok = step("outfit " + w["outfit"], lambda: (c.outfit.set(pick(r["outfits"], w["outfit"])), 1)[1])
    ok = step("shoes " + w["shoes"], lambda: (c.footwear.set(pick(r["shoes"], w["shoes"])), 1)[1]) and ok
    step("underwear on", lambda: h.skin.set_underwear(True))
    step("age", lambda: h.age.set(w["age"]))
    step("height", lambda: h.height.set(w["cm"]))
    step("hair " + w["hair"], lambda: h.hair.regular_hair.set(pick(r["hair"], w["hair"])))
    for kind in ("regular_hair", "eyebrows", "eyelashes"):
        step("haircards " + kind, lambda k=kind: getattr(h.hair, k).convert_to_haircards(quality="medium"))
    step("pose " + w["pose"], lambda: h.pose.set(pick(r["poses"], w["pose"])))
    bpy.context.view_layer.update()
    dressed = bool(ok and len(c.outfit.objects) and len(c.footwear.objects))
    r["clothes"] = [o.name for o in c.outfit.objects] + [o.name for o in c.footwear.objects]
    body = h.objects.body
    r["masks on the body"] = [m.name + ("" if m.show_render else " (off)") for m in body.modifiers if m.type == "MASK"]
    log("  dressed:", dressed, r["clothes"], "masks:", r["masks on the body"])
    if not dressed:
        raise RuntimeError(name + " is not dressed, nothing is kept")
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    parts = freeze(h, name, coll)
    r["parts"] = {o.name: {"triangles": t, "materials": m} for o, t, m in parts}
    r["triangles"] = sum(t for _, t, _ in parts)
    r["materials"] = {m: material(bpy.data.materials.get(m)) for _, _, ms in parts for m in ms if m}
    z = [v.co.z for o, _, _ in parts for v in o.data.vertices]
    r["height m"], r["lowest m"] = round(max(z) - min(z), 3), round(min(z), 3)
    log("  %d triangles, %.2f m high, lowest point %.3f" % (r["triangles"], r["height m"], r["lowest m"]))
    keep = {o.name for o, _, _ in parts} | {o.name for k in bpy.context.scene.collection.children for o in k.objects if "__" in o.name}
    for k in [o.name for o in bpy.data.objects if o.name not in keep]:      # the working human goes, the finished meshes stay
        if k in bpy.data.objects:
            bpy.data.objects.remove(bpy.data.objects[k], do_unlink=True)
    return coll


def main():
    import addon_utils
    bpy.ops.wm.read_homefile(use_empty=True, use_factory_startup=True)
    if addon_utils.enable("HumGen3D", default_set=True) is None:
        raise RuntimeError("HumGen3D does not switch on")
    p = bpy.context.preferences.addons["HumGen3D"].preferences
    p.skip_url_request = True
    p.filepath_ = os.path.join(CONTENT, "")
    bpy.context.preferences.use_preferences_save = False    # nothing of this goes into Aras's Blender settings
    bpy.context.view_layer.update()
    log("add-on on, content:", os.path.isfile(os.path.join(CONTENT, "content_packs", "Base_Humans.json")))
    made = []
    for i, (n, w) in enumerate(PEOPLE.items()):
        try:
            c = make(n, w)
            for o in c.objects:
                o.location.x = i * 1.2
            made.append(n)
        except Exception as x:
            REPORT["people"].setdefault(n, {})["error"] = repr(x)
            log("FLAG", n, repr(x)[:400])
            traceback.print_exc()
    json.dump(REPORT, open(os.path.join(OUT, "people_probe.json"), "w", encoding="utf-8"), indent=1, default=str)
    if len(made) == len(PEOPLE):                            # only dressed people are ever written
        bpy.data.orphans_purge(do_recursive=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "people_probe.blend"), compress=True)
        log("saved people_probe.blend")
    log("END", made)


main()
