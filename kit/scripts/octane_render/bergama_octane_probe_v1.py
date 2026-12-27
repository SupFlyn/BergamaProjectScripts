# -*- coding: utf-8 -*-
"""Bergama: what the installed Octane add-on offers to scripts.  v1, 25 Dec 2026.  Renders and changes nothing.
Run, with OctaneServer open and signed in: blender.exe --background --python bergama_octane_probe_v1.py
Works if: output/bergama_octane/octane_probe.json lists the engine, its settings, all Octane nodes with their inputs, and every command whose name holds orbx, db or convert."""
import bpy, json, os, addon_utils
R = {"blender": bpy.app.version_string, "addons": [], "engine": None, "nodes": {}, "commands": [], "scene": {}}
for m in addon_utils.modules():
    if "octane" in (m.__name__ + str(m.bl_info.get("name"))).lower():
        R["addons"].append([m.__name__, str(m.bl_info.get("version")), addon_utils.check(m.__name__)])
for e in ("octane", "OCTANE"):
    try:
        bpy.context.scene.render.engine = e
        R["engine"] = e
        break
    except TypeError as ex:
        R["engine_error"] = str(ex)
mt = bpy.data.materials.new("probe")
mt.use_nodes = True


def subs(c):
    return {c.__name__} | {n for q in c.__subclasses__() for n in subs(q)}


for n in sorted(q for q in subs(bpy.types.Node) if "octane" in q.lower()):      # dir(bpy.types) does not list the add-on's nodes
    try:
        x = mt.node_tree.nodes.new(n)
    except Exception:
        continue
    R["nodes"][n] = {"label": x.bl_label, "in": [[s.name, s.bl_idname, str(getattr(s, "default_value", None))[:60]] for s in x.inputs], "out": [s.name for s in x.outputs],
                     "own": [p.identifier for p in x.bl_rna.properties if not p.is_readonly and p.identifier not in bpy.types.Node.bl_rna.properties]}
    mt.node_tree.nodes.remove(x)
for g in dir(bpy.ops):
    for c in dir(getattr(bpy.ops, g)):
        if "octane" in g + c or any(k in c for k in ("orbx", "localdb", "livedb")):
            R["commands"].append(g + "." + c)
for owner, ob in (("scene", bpy.context.scene), ("material", mt), ("object", bpy.types.Object), ("light", bpy.types.Light), ("camera", bpy.types.Camera)):
    for p in ob.bl_rna.properties:
        if "octane" in p.identifier.lower() or "oct" == p.identifier[:3].lower():
            v = getattr(p, "fixed_type", None)
            R["scene"]["%s.%s" % (owner, p.identifier)] = [q.identifier for q in v.properties] if v else str(p.type)
out = os.path.join(os.path.expanduser("~"), "Downloads", "Bergama", "Assets", "output", "bergama_octane")
os.makedirs(out, exist_ok=True)
json.dump(R, open(os.path.join(out, "octane_probe.json"), "w", encoding="utf-8"), indent=1)
print("BGA %sengine %s, add-ons %s, %d nodes, %d commands" % ("" if R["engine"] and R["nodes"] else "FLAG ", R["engine"], R["addons"], len(R["nodes"]), len(R["commands"])))
