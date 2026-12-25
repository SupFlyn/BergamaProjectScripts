# -*- coding: utf-8 -*-
"""bergama_water_ue_export_v2.py (25 Dec 2026): the scenes of the water diagram as models for Unreal (Aras 25 Dec, 10:38 UTC: "make all in UE5").
python bergama_water_ue_export_v2.py long | winter | spring | summer | autumn  OUTDIR
Writes OUTDIR/<name>/model.glb (metres, one mesh per surface, the look in its name) and scene.json (camera, sun, trees, size).
Runs the same scene scripts as the Blender pictures and stops before the render, so both show the same place.
Mesh names: hex__RRGGBB_roughness = plain colour; role__<row of MAT> = scanned material; grad__C0_C1_xa_xb = water in the cut, colour changing along x (cm, + = p, - = m); surf__C_alpha = open water; soil__lift; glass__; cutw__C0_C1_xa_xb_z0_z1 = water where it is cut, lit from above, z0 = floor, z1 = surface; paper__ = earth and walls of the cut, white here, drawn by bergama_water_one_v5.py."""
import json, math, os, sys
import numpy as np
import trimesh
HERE = os.path.dirname(os.path.abspath(__file__))
ID_, OUTD = sys.argv[1], os.path.join(os.path.abspath(sys.argv[2]), sys.argv[1])
os.makedirs(OUTD, exist_ok=True)
pick = lambda *n: next(p for q in n for p in (os.path.join(HERE, q), q) if os.path.isfile(p))
F = pick("bergama_water_longblock_scene_v8.py", "scene8.py") if ID_ == "long" else pick("bergama_water_seasonblocks_scene_v4.py", "seas4.py")
sys.argv = [F, os.path.join(OUTD, "x.png")] if ID_ == "long" else [F, ID_, os.path.join(OUTD, "x.png")]
T = open(F, encoding="utf-8").read()
R = "bpy.ops.render.render(write_still=True)"
assert T.count(R) == 1
__file__ = F
exec(compile(T[:T.index(R)], F, "exec"))
import bpy
bpy.context.view_layer.update()
# scanned materials for the surfaces that have a pattern; everything else keeps its plain colour
ROLE = {"9A9996": "asphalt", "BCA88C": "ground_bare", "8D9A62": "lawn", "9A9B78": "lawn", "9DB06C": "lawn", "A19A68": "lawn", "CDC5B7": "quay", "CDC8BE": "terrace", "D8D2C6": "step", "EDE8DE": "step",
        "CFCAC0": "riverbed", "C3BFB6": "riverbed", "A9AE84": "meadow", "C2B3A6": "cycle", "ADA89F": "kerb", "E4DFD4": "kerb"}
KEY = {id(m): k for k, m in _M.items()} if False else {m.name: k for k, m in _M.items()}
G, TREES_, dg = {}, [], bpy.context.evaluated_depsgraph_get()


def look(m):
    if m is None:
        return "hex__EFEDE8_85"
    if m.name == CUT.name:
        return "hex__2A2927_90"
    k = m.get("kind")
    if k:
        q = k.split("|")
        if q[0] == "paper":
            return "paper__"
        if q[0] == "cutwater":
            return "cutw__%s_%s_" % (q[1], q[2]) + "_".join(("m%d" if float(v) < 0 else "p%d") % abs(round(float(v) * 100)) for v in q[3:7])
        if q[0] == "soil":
            return "soil__%d" % round(float(q[1]) * 100)
        c0, c1, a, b, al, calm = q[1], q[2], float(q[3]), float(q[4]), float(q[5]), q[6] == "1"
        n = lambda v: ("m%d" if v < 0 else "p%d") % abs(round(v * 100))
        return "grad__%s_%s_%s_%s" % (c0, c1, n(a), n(b)) if calm or al >= .95 else "surf__%s_%d" % (c0, round(al * 100))
    h, rough, var, brick, alpha, scale = KEY[m.name.split(".")[0]]
    if alpha < 1:
        return "glass__"
    if (var or brick) and h in ROLE:
        return "role__" + ROLE[h]
    return "hex__%s_%d" % (h, round(rough * 100))


for o in list(S.collection.objects):
    if o.type not in ("MESH", "CURVE"):
        continue
    if o.type == "MESH" and o.data.name.split(".")[0] in ("plane", "willow", "olive"):
        TREES_.append([o.data.name.split(".")[0], *(round(v, 3) for v in o.location), round(o.scale[2], 3), round(math.degrees(o.rotation_euler[2]), 1), round(o.scale[0] / o.scale[2], 3)])
        continue
    e = o.evaluated_get(dg); me = e.to_mesh()
    if not len(me.polygons):
        e.to_mesh_clear(); continue
    me.calc_loop_triangles()
    V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V)
    W = np.array(o.matrix_world); V = V.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]
    t = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3)
    i = np.empty(len(me.loop_triangles), int); me.loop_triangles.foreach_get("material_index", i)
    mats = list(me.materials) or [None]
    for k in np.unique(i):
        f = t[i == k]; u, inv = np.unique(f, return_inverse=True)
        L = G.setdefault(look(mats[min(k, len(mats) - 1)]), [[], [], 0])
        L[0].append(V[u]); L[1].append(inv.reshape(-1, 3) + L[2]); L[2] += len(u)
    e.to_mesh_clear()
sc = trimesh.Scene()
for n, (V, F_, _) in G.items():
    V, F_ = np.concatenate(V), np.concatenate(F_)
    me = trimesh.Trimesh(np.c_[V[:, 0], V[:, 2], -V[:, 1]].astype(np.float32), F_, process=False)
    sc.add_geometry(me, node_name=n, geom_name=n)
sc.export(os.path.join(OUTD, "model.glb"))
A = np.array([v for L in G.values() for a in L[0] for v in (a.min(0), a.max(0))])
c = S.camera
v = c.matrix_world.to_3x3() @ __import__("mathutils").Vector((0, 0, -1))
sun = next(o for o in S.collection.objects if o.type == "LIGHT" and o.data.type == "SUN").matrix_world.to_3x3() @ __import__("mathutils").Vector((0, 0, 1))
r = S.render
json.dump({"name": ID_, "target": [(XW + XE) / 2, 14, 0] if ID_ == "long" else [0, 0, 45.6], "view": [round(q, 6) for q in v], "width_m": c.data.ortho_scale * (1 if r.resolution_x >= r.resolution_y else r.resolution_x / r.resolution_y),
           "px": [r.resolution_x, r.resolution_y], "sun": [round(q, 5) for q in sun], "trees": TREES_, "season": ID_ if ID_ != "long" else "summer", "lo": A.min(0).round(2).tolist(), "hi": A.max(0).round(2).tolist()}, open(os.path.join(OUTD, "scene.json"), "w"), indent=1)
for n, L in sorted(G.items(), key=lambda q: -sum(map(len, q[1][1])))[:14]:
    print(n, sum(map(len, L[1])), "faces")
print(len(G), "surfaces,", len(TREES_), "trees,", round(os.path.getsize(os.path.join(OUTD, "model.glb")) / 1e6, 1), "MB")
print("RESULT ok")
