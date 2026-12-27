# -*- coding: utf-8 -*-
"""Bergama: tables and chairs of Begum's dining hall with rounded edges, sorted by the direction of the grain; closed wall of the hall with real relief.  v1, 25 Dec 2026.  Normal Python.
Places, number and sizes stay as in the Archicad file; every board is pulled in by 2.5 mm and rolled round (make_rounded_furniture_v1.py).  Hall = x 7..30, y 6.6..12, z 0..1.
In   cached/bergama_ue5/ifc/begum_glass.glb (first run keeps it as begum_glass_square_furniture.glb)
Out  begum_glass.glb without these pieces; cached/bergama_ue5/study/hall_oak_<up|a<angle>>.glb and hall_wall_relief.glb; hall_oak.json = list with the angle of the grain (degrees from x towards north)"""
import collections, json, os, re, shutil, sys
import numpy as np
import trimesh
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bergama_ue5_library_shelves_v1 as L
UEC = os.path.join(L.B, *(("Assets",) if os.path.isdir(os.path.join(L.B, "Assets", "cached", "bergama_ue5")) else ()), "cached", "bergama_ue5")
S, IFC = os.path.join(UEC, "study"), os.path.join(UEC, "ifc")
src, keep = os.path.join(IFC, "begum_glass.glb"), os.path.join(IFC, "begum_glass_square_furniture.glb")
if not os.path.isfile(keep):
    shutil.copy2(src, keep)
T_ = open(os.path.join(HERE, "make_rounded_furniture_v1.py"), encoding="utf-8").read()
exec(compile(T_[:T_.index('for name in ("table"')], "rounded", "exec"), globals())      # ball, rounded, ring

# ---- take the pieces out
g, bb = L.read(keep)
PICK, node = r"^(FURN-Round-Table-01|FURN-Chair-02)__", {}
for n in g["nodes"]:
    if "mesh" in n:
        node[n["mesh"]] = n
V, F, out = {"T": [], "C": []}, {"T": [], "C": []}, 0
for i, m in enumerate(g["meshes"]):
    nm = node[i].get("name") or m.get("name", "")
    if not re.search(PICK, nm):
        continue
    assert not any(k in node[i] for k in ("matrix", "translation", "rotation", "scale")), nm
    kind = "T" if "Table" in nm else "C"
    for q in m["primitives"]:
        P, ac = L.arr(g, bb, q["attributes"]["POSITION"]), g["accessors"][q["indices"]]
        t = L.arr(g, bb, q["indices"]).dtype
        f = L.arr(g, bb, q["indices"]).reshape(-1, 3).astype(np.int64)
        c = P[f].mean(1)
        hit = (c[:, 0] > 7) & (c[:, 0] < 30) & (-c[:, 2] > 6.6) & (-c[:, 2] < 12) & (c[:, 1] < 1.0)
        a, F_ = sum(len(v) for v in V[kind]), f[hit]
        V[kind].append(P.astype(float)); F[kind].append(F_ + a)
        if hit.all():                                         # a mesh must not be empty: its smallest triangle stays, flush with the new piece
            ar = np.linalg.norm(np.cross(P[f[:, 1]] - P[f[:, 0]], P[f[:, 2]] - P[f[:, 0]]), axis=1)
            hit[np.argmin(np.where(ar > 1e-7, ar, 9e9))] = False
        r = f[~hit].astype(t).reshape(-1)
        assert len(r), nm
        o = g["bufferViews"][ac["bufferView"]].get("byteOffset", 0) + ac.get("byteOffset", 0)
        bb[o:o + r.nbytes] = r.tobytes()
        ac["count"] = int(r.size); ac.pop("min", None); ac.pop("max", None)
        out += int(hit.sum())
L.write(src, g, bb)
_t = os.path.getmtime(os.path.join(IFC, "begum_glass_as_in_file.glb"))
os.utime(src, (_t, _t))                                       # only furniture left the file: the door list still fits

# ---- round them, sort them by grain
G, square, chairs = collections.defaultdict(list), [], []


def angle(d):
    """direction in the file (x, north) -> 0..165, steps of 15"""
    return int(round(np.degrees(np.arctan2(d[1], d[0])) / 15.0) * 15) % 180


for kind in "TC":
    m = trimesh.Trimesh(np.concatenate(V[kind]), np.concatenate(F[kind]), process=True)
    m.merge_vertices(merge_norm=True, merge_tex=True)
    parts = [c for c in m.split(only_watertight=False, repair=False) if len(c.faces) >= 4]
    seats = [c for c in parts if kind == "C" and c.extents[1] < 0.03 and min(c.extents[0], c.extents[2]) > 0.3]
    for c in parts:
        e, mid = c.extents, c.bounds.mean(0)
        if e[1] > max(e[0], e[2]):
            k = "up"
        elif any(c is s for s in seats):                   # seat: from back to front; the back = parts over the seat
            back = [p.bounds.mean(0) for p in parts if p.bounds[1][1] > mid[1] + 0.2 and np.hypot(*(p.bounds.mean(0) - mid)[[0, 2]]) < 0.42]
            d = np.mean(back, 0) - mid
            k = "a%d" % angle((d[0], -d[2]))
        elif kind == "T" and min(e[0], e[2]) > 0.8:
            k = "a0"
        else:
            w = c.vertices[:, [0, 2]] * [1, -1]
            k = "a%d" % angle(np.linalg.svd(w - w.mean(0), full_matrices=False)[2][0])
        if kind == "T" and min(e[0], e[2]) > 1.1 and np.hypot(*(c.vertices - mid)[:, [0, 2]].T).min() > 0.3 and c.area_faces[c.face_normals[:, 1] > 0.9].sum() < 0.5 * np.pi * (e[0] / 2) ** 2:      # edge band of the round top
            G[k].append(ring(c))
            continue
        try:
            G[k].append(rounded(c))
        except Exception as ex:                              # stays square
            square.append((e.round(3).tolist(), str(ex)[:60]))
            f = c.faces
            G[k].append((c.vertices[f].reshape(-1, 3), np.repeat(c.face_normals, 3, 0), np.arange(3 * len(f)).reshape(-1, 3)))
    print(kind, len(parts), "parts,", len(seats), "seats")
rows = []
for k, w in sorted(G.items()):
    at = np.cumsum([0] + [len(p[0]) for p in w])
    o = trimesh.Trimesh(np.concatenate([p[0] for p in w]), np.concatenate([p[2] + i for p, i in zip(w, at)]), vertex_normals=np.concatenate([p[1] for p in w]), process=False)
    s, nm = trimesh.Scene(), "hall_oak_" + k
    s.add_geometry(o, node_name=nm, geom_name=nm)
    s.export(os.path.join(S, nm + ".glb"), include_normals=True)
    rows.append({"name": nm, "angle": None if k == "up" else int(k[1:])})
    print("%s: %d parts, %d triangles, x %.2f..%.2f, y %.2f..%.2f, z %.3f..%.3f" % (nm, len(w), len(o.faces), o.bounds[0][0], o.bounds[1][0], -o.bounds[1][2], -o.bounds[0][2], o.bounds[0][1], o.bounds[1][1]))
json.dump(rows, open(os.path.join(S, "hall_oak.json"), "w"), indent=1)
print("taken out of the building: %d triangles; left square: %s" % (out, square))

# ---- closed wall x 9.95..16.05, z 0..2.68 (under the gallery), 4 mm in front of the drawn wall face, relief as in the study corner
T_ = open(os.path.join(HERE, "make_study_corner_v1.py"), encoding="utf-8").read()
T_ = T_[:T_.index("hp, hc, hb = height(")]
ns = {"__file__": os.path.join(HERE, "make_study_corner_v1.py")}
exec(compile(T_, "study", "exec"), ns)
if not os.path.isfile(os.path.join(S, "hall_wall_relief.glb")):
    ns["wall"]("hall_wall_relief", 9.95, 16.05, 0.0, 2.68, 14.62 - 0.004, 0.004, ns["height"]("painted_plaster_wall"), 2.0, ns["RELIEF"]["plaster"])