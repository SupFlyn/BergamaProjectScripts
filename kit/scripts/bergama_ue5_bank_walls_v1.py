# -*- coding: utf-8 -*-
"""Bergama: bank walls as an own model beside the hub's site model (24 Dec 2026), so they can be swapped without touching the site.
In:  <in.glb> of bergama_ifc_to_glb_v6.py + its .rooms.json (offset), bank_walls.json (survey places of the walls)
Out: ifc/hub_bank.glb (hub render frame = hub file minus 14, 1), ifc/hub_bank.json (axis lines, for keeping plants off the walls)
Run: python -X utf8 bergama_ue5_bank_walls_v1.py in.glb bank_walls.json"""
import json, math, os, struct, sys
import numpy as np

IFC = os.path.join(("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama")), *(("Assets",) if os.path.isdir(os.path.join(("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama")), "Assets", "cached", "bergama_ue5")) else ()), "cached", "bergama_ue5", "ifc")
KEY, OFF, ORIGIN, ROT, FLOOR = "hub", (14.0, 1.0), (29695.203, 32668.687), 310.094, 81.915      # PLACE / ROT of the render script

b = open(sys.argv[1], "rb").read()
n = struct.unpack("<I", b[12:16])[0]
g, bd = json.loads(b[20:20 + n]), bytearray(b[28 + n:])
o = json.load(open(sys.argv[1][:-4] + ".rooms.json", encoding="utf-8"))["offset"]
dx, dy = o[0] - OFF[0], o[1] - OFF[1]
keep = [i for i, m in enumerate(g["meshes"]) if m["name"].startswith("WALL__")]
g["meshes"] = [g["meshes"][i] for i in keep]
P = []
for m in g["meshes"]:
    m["name"] = "SITE-Bank-" + m["name"]
    for q in m["primitives"]:
        a = g["accessors"][q["attributes"]["POSITION"]]
        v = g["bufferViews"][a["bufferView"]]
        s = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        X = np.frombuffer(bytes(bd[s:s + 12 * a["count"]]), "<f4").reshape(-1, 3) + np.array([dx, 0, -dy], "<f4")      # glTF: x east, y up, z = -north
        bd[s:s + 12 * a["count"]] = X.astype("<f4").tobytes()
        a["min"], a["max"] = X.min(0).tolist(), X.max(0).tolist()
        P.append(np.c_[X[:, 0], -X[:, 2], X[:, 1]])
g["nodes"] = [{"name": m["name"], "mesh": i} for i, m in enumerate(g["meshes"])]
g["scenes"], g["scene"] = [{"nodes": list(range(len(g["nodes"])))}], 0
j = json.dumps(g, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
j += b" " * (-len(j) % 4)
bd += b"\0" * (-len(bd) % 4)
with open(os.path.join(IFC, KEY + "_bank.glb"), "wb") as f:
    f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(j) + len(bd)) + struct.pack("<II", len(j), 0x4E4F534A) + j + struct.pack("<II", len(bd), 0x004E4942) + bd)
P, c, s = np.vstack(P), math.cos(math.radians(ROT)), math.sin(math.radians(ROT))


def loc(p):
    x, y = p[0] - ORIGIN[0], p[1] - ORIGIN[1]
    return x * c + y * s - OFF[0], -x * s + y * c - OFF[1]


W = json.load(open(sys.argv[2], encoding="utf-8"))["walls"]
rows, far, dz = [], [], []
for w in W:
    a, e = loc(w["start"]), loc(w["end"])
    rows.append([round(v, 3) for v in (*a, *e, w["bottom"] - FLOOR, w["top"] - FLOOR, w["thickness"])])
    for q in (a, e):                                        # every wall end of the list must have a corner of the model within the wall thickness
        d = np.hypot(P[:, 0] - q[0], P[:, 1] - q[1])
        i = d < w["thickness"] + 0.05
        far.append(d.min())
        dz.append(min(np.abs(P[i, 2] - (w["top"] - FLOOR)).min(), 9.0) if i.any() else 9.0)
json.dump({"note": "x0 y0 x1 y1 bottom top thickness, m, hub render frame", "rows": rows}, open(os.path.join(IFC, KEY + "_bank.json"), "w"), indent=0)
print("walls", len(W), "| wall end to nearest model corner: largest %.3f m | top height difference: largest %.3f m" % (max(far), max(dz)))
print("model x %.1f..%.1f y %.1f..%.1f z %.2f..%.2f" % tuple(v for k in range(3) for v in (P[:, k].min(), P[:, k].max())))
if max(far) > 0.5 or max(dz) > 0.05:
    print("FLAG position differs from the survey list")
