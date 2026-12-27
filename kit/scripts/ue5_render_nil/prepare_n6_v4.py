# -*- coding: utf-8 -*-
"""Bergama: takes the N6 export v122 for the pictures n7 to n11.  v4, 25 Dec 2026 (v4: build 4 of the export, low cupboards under the windows; v3: people of C9 and C11 for the cameras further back).  Run: python -P -X utf8 prepare_n6_v4.py  (again after every new export)
Reads   Project Files/output/n6_export_v122_build4_2026-12-25/n6_v122.glb + .rooms.json (sources stay as they are); seat habits of the figures from hub_people.json and begum_paved_people.json
Writes  cached/bergama_ue5/ifc/n6v122.glb + .rooms.json + n6v122_people.json + n6v122_books.json (books before the readers of I8b)
Metres in the frame of the model file (Archicad minus 7 in x, plus 30 in y)."""
import json, os, shutil, struct
import numpy as np
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IFC, PPL = os.path.join(B, *(("Assets",) if os.path.isdir(os.path.join(B, "Assets", "cached", "bergama_ue5")) else ()), "cached", "bergama_ue5", "ifc"), os.path.join(B, *(("Assets",) if os.path.isdir(os.path.join(B, "Assets", "cached", "bergama_ue5")) else ()), "cached", "bergama_ue5", "people")
SRC = os.path.join(B, "output", "n6_export_v122_build4_2026-12-25", "n6_v122")
KEY = os.path.join(IFC, "n6v122")
for e in (".glb", ".rooms.json"):
    if not os.path.isfile(KEY + e) or os.path.getsize(KEY + e) != os.path.getsize(SRC + e) or os.path.getmtime(KEY + e) != os.path.getmtime(SRC + e):
        shutil.copy2(SRC + e, KEY + e)
F = json.load(open(KEY + ".rooms.json", encoding="utf-8"))["furniture"]
SEAT = {"Metal Garden Chair": 0.45, "Armchair 04": 0.45, "Designer Sofa 03": 0.329, "Dining Chair 01": 0.40, "Chair 05": 0.45, "Bar Stool": 0.81}      # measured in the glb (highest surface over the middle of the seat)
DIR = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}

H = {}                                                      # figure -> (its seat height, hips forward of the seat middle), from the lists already in use
for k in ("hub", "begum_paved"):
    for L in json.load(open(os.path.join(IFC, k + "_people.json"), encoding="utf-8"))["views"].values():
        for q in L:
            if q.get("cushion") and round(q["face"]) in DIR and q["on"].startswith("Chair"):
                d = DIR[round(q["face"])]
                x, y, z, h = q["cushion"]
                H[q["id"]] = (round(z + h - q["z"], 3), round((q["x"] - x) * d[0] + (q["y"] - y) * d[1], 3))


def hips(fid):
    """height of the figure's seat over its feet: the lowest point within 10 cm of the hips, from its own file"""
    if fid not in H:
        b = open(os.path.join(PPL, fid, fid + ".glb"), "rb").read()
        n = struct.unpack("<I", b[12:16])[0]
        g, D, low = json.loads(b[20:20 + n]), b[28 + n:], 9.0
        for m in g["meshes"]:
            for q in m["primitives"]:
                a = g["accessors"][q["attributes"]["POSITION"]]
                v = g["bufferViews"][a["bufferView"]]
                st = v.get("byteStride", 12)
                P = np.ndarray((a["count"], 3), "<f4", D, v.get("byteOffset", 0) + a.get("byteOffset", 0), (st, 4))
                k = np.hypot(P[:, 0], P[:, 2]) < 0.10
                low = min(low, float(P[k, 1].min())) if k.any() else low
        H[fid] = (round(max(low, 0.445), 3), 0.0)            # README of the figures: 0.445 - 0.488 m, a long coat hangs lower
    return H[fid]


def sit(fid, lib, x, y, why, side=0.0):
    f = min((f for f in F if f["lib"] == lib), key=lambda f: (f["at"][0] - x) ** 2 + (f["at"][1] - y) ** 2)
    if abs(f["at"][0] - x) + abs(f["at"][1] - y) > 0.3:
        raise SystemExit("FLAG no %s at %.2f, %.2f in the new export: check the people list" % (lib, x, y))
    face = int(round(f["turn"] - 90.0)) % 360
    d, (h, fw), s = DIR[face], hips(fid), SEAT[lib]
    cx, cy = f["at"][0] - d[1] * side, f["at"][1] + d[0] * side
    q = {"id": fid, "x": round(cx + d[0] * fw, 3), "y": round(cy + d[1] * fw, 3), "z": round(f["z"], 3), "face": float(face), "on": lib, "why": why}
    if h - s > 0.005:
        q["cushion"] = [round(cx, 3), round(cy, 3), round(f["z"] + s, 3), round(h - s, 3)]
    return q


def go(fid, x, y, z, face, why):
    return {"id": fid, "x": x, "y": y, "z": z, "face": float(face), "on": "floor", "why": why}


def bench(fid, x, y, face, side, why):                       # the timber benches of the view script: top 0.42 m over floor 0
    a = np.radians(face)
    return {"id": fid, "x": round(x - float(np.sin(a)) * side, 3), "y": round(y + float(np.cos(a)) * side, 3), "z": round(0.42 - hips(fid)[0], 3), "face": float(face), "on": "timber bench (addition)", "why": why}


def stool(fid, x, y, face, why):                             # sits sideways on a lab stool: the figure is lifted, the feet hang
    q = sit(fid, "Bar Stool", x, y, why)
    q.update(x=x, y=y, z=round(SEAT["Bar Stool"] - hips(fid)[0], 3), face=float(face))
    q.pop("cushion", None)
    return q


G = -0.04                                                    # the lawn lies 4 cm under floor 0 (render script)
V = {"C7": [go("rb_walk_f01", 54.6, 27.8, 0.0, 268, "walking out towards the stream side"),
            go("rb_walk_m02", 57.8, 31.6, 0.0, 95, "walking in with the child"),
            go("rb_child_walk_f01", 58.6, 31.4, 0.0, 95, "walking in with the man"),
            go("rb_walk_m01", 53.2, 35.0, 0.0, 85, "walking through the open way"),
            go("rb_walk_m03", 58.6, 39.6, 0.0, 268, "walking through the open way"),
            go("rb_walk_m04", 53.4, 37.2, 3.5, 0, "crossing the bridge"),
            go("rb_walk_f02", 58.6, 37.9, 3.5, 180, "crossing the bridge"),
            sit("rb_chair_f04", "Designer Sofa 03", 47.4, 33.37, "sits in the lounge", 0.45),
            sit("rb_chair_m01", "Designer Sofa 03", 47.4, 33.37, "sits in the lounge", -0.45),
            sit("rb_chair_f01", "Designer Sofa 03", 43.8, 33.37, "sits in the lounge", -0.45),
            sit("rb_chair_m03", "Armchair 04", 48.15, 30.97, "sits in the lounge")],
     "C9": [go("rb_walk_m02", 56.8, -52.0, G, 82, "walking to the open way with the child"),
            go("rb_child_walk_f01", 57.8, -52.4, G, 82, "walking to the open way with the man"),
            go("rb_walk_f01", 60.2, -40.0, G, 268, "coming from the open way"),
            go("rb_stand_f01", 38.0, -44.0, G, 10, "talking in the meadow"),
            go("rb_stand_m01", 39.0, -43.8, G, 190, "talking in the meadow"),
            bench("rb_chair_f02", 70.0, -44.0, 70.0, 0.42, "sits on the bench"),
            bench("rb_chair_m01", 70.0, -44.0, 70.0, -0.42, "sits on the bench"),
            go("rb_walk_m01", 60.4, -20.0, G, 95, "walking to the open way"),
            go("rb_stand_f02", 82.0, -34.0, G, 150, "talking in the meadow"),
            go("rb_stand_m02", 81.0, -33.5, G, 330, "talking in the meadow"),
            go("rb_walk_f02", 55.0, 29.5, 0.0, 268, "coming out of the open way"),
            go("rb_child_walk_m01", 57.4, 24.0, 0.0, 268, "coming out of the open way"),
            go("rb_walk_m03", 24.0, 20.0, G, 5, "walking along the building"),
            go("rb_walk_m04", 53.4, 36.9, 3.5, 0, "crossing the bridge"),
            sit("rb_table_m02", "Metal Garden Chair", 6.402, 35.9, "eats on the terrace"),
            sit("rb_chair_f04", "Metal Garden Chair", 8.198, 35.9, "sits on the terrace")],
     "C11": [go("rb_walk_f01", 50.0, 112.0, G, 12, "walking through the meadow"),
             go("rb_walk_m02", 65.0, 104.0, G, 200, "walking with the child"),
             go("rb_child_walk_f01", 64.8, 103.0, G, 200, "walking with the man"),
             go("rb_stand_f01", 40.0, 99.0, G, 30, "talking in the meadow"),
             go("rb_stand_m01", 40.9, 99.5, G, 210, "talking in the meadow"),
             go("rb_walk_m01", 83.0, 100.0, G, 180, "walking through the meadow"),
             go("rb_walk_m03", 56.5, 64.0, G, 268, "walking to the open way"),
             go("rb_walk_f02", 32.0, 66.0, G, 5, "walking along the building"),
             go("rb_stand_f03", 77.5, 65.0, G, 160, "talking in the meadow"),
             go("rb_stand_m02", 76.5, 65.4, G, 340, "talking in the meadow"),
             bench("rb_chair_f02", 50.0, 108.0, 90.0, 0.42, "sits on the bench"),
             bench("rb_chair_m01", 50.0, 108.0, 90.0, -0.42, "sits on the bench"),
             bench("rb_chair_f04", 75.0, 111.0, 60.0, 0.42, "sits on the bench"),
             bench("rb_chair_m04", 75.0, 111.0, 60.0, -0.42, "sits on the bench")],
     "I8": [sit("rb_table_f02", "Dining Chair 01", 16.72, 38.72, "eats at the round table"),
            sit("rb_table_m01", "Dining Chair 01", 15.82, 37.82, "eats at the round table"),
            sit("rb_table_f05", "Dining Chair 01", 17.62, 37.82, "eats at the round table"),
            sit("rb_table_m04", "Dining Chair 01", 16.72, 33.92, "eats at the round table"),
            sit("rb_table_f04", "Dining Chair 01", 15.82, 34.82, "eats at the round table"),
            sit("rb_table_m05", "Dining Chair 01", 15.82, 43.82, "eats at the round table"),
            sit("rb_table_m02", "Metal Garden Chair", 6.402, 35.9, "eats on the terrace"),
            sit("rb_chair_f02", "Metal Garden Chair", 8.198, 35.9, "sits on the terrace"),
            sit("rb_chair_m02", "Metal Garden Chair", 7.3, 42.698, "sits on the terrace"),
            sit("rb_table_f01", "Metal Garden Chair", 6.402, 41.8, "eats on the terrace"),
            go("rb_walk_f01", 11.6, 37.2, 3.5, 92, "walking along the terrace"),
            go("rb_walk_m02", 14.2, 41.2, 3.5, 200, "walking out to the terrace")],
     "I8b": [sit("rb_table_f01", "Chair 05", 37.4, 43.4, "reads"),
             sit("rb_table_m03", "Chair 05", 36.6, 41.4, "reads"),
             sit("rb_table_f05", "Chair 05", 33.3, 43.4, "reads"),
             sit("rb_table_m01", "Chair 05", 32.5, 41.4, "reads"),
             sit("rb_table_f06", "Chair 05", 36.6, 44.6, "reads"),
             sit("rb_table_m06", "Chair 05", 33.3, 46.6, "reads"),
             sit("rb_table_f02", "Chair 05", 29.2, 41.4, "reads"),
             sit("rb_table_m04", "Chair 05", 36.6, 46.6, "reads"),
             go("rb_stand_f03", 38.6, 40.05, 3.5, 270, "looking for a book at the shelves"),
             go("rb_stand_m02", 31.2, 40.0, 3.5, 255, "looking for a book at the shelves")],
     "I10": [go("rb_lab_standing_m01", 105.6, 40.02, 0.0, 270, "works at the bench"),
             stool("rb_lab_seated_f01", 104.9, 39.98, 0.0, "sits on a lab stool at the same bench"),
             go("rb_stand_m01", 107.9, 43.28, 0.0, 262, "stands at the sink of the bench"),
             go("rb_stand_f03", 108.72, 42.35, 0.0, 170, "looks at the samples on the bench"),
             go("rb_stand_f01", 105.2, 46.3, 0.0, 5, "talking before the shelves"),
             go("rb_stand_m02", 106.3, 46.4, 0.0, 185, "talking before the shelves")]}
for k, L in V.items():
    for q in L:
        if not os.path.isfile(os.path.join(PPL, q["id"], q["id"] + ".glb")):
            print("FLAG figure not on this laptop:", q["id"])
    if len(set(q["id"] for q in L)) != len(L):
        print("FLAG the same figure twice in", k)
    print(k, len(L), "figures,", sum("cushion" in q for q in L), "cushions, thickest %.3f m" % max([q["cushion"][3] for q in L if "cushion" in q] or [0]))
json.dump({"credit": "Microsoft Rocketbox Avatar Library, (c) 2020 Microsoft, MIT License", "views": V}, open(KEY + "_people.json", "w", encoding="utf-8"), indent=1)
BK = []
for i, q in enumerate(V["I8b"]):
    if q["on"] == "Chair 05":
        a, c = np.radians(q["face"]), next(f for f in F if f["lib"] == "Chair 05" and np.hypot(f["at"][0] - q["x"], f["at"][1] - q["y"]) < 0.25)
        BK.append({"x": round(float(c["at"][0] + 0.60 * np.cos(a)), 3), "y": round(float(c["at"][1] + 0.60 * np.sin(a)), 3), "z": 4.253, "face": q["face"], "kind": "open"})
        if i % 2:
            BK.append({"x": round(float(c["at"][0] + 0.60 * np.cos(a) - 0.36 * np.sin(a)), 3), "y": round(float(c["at"][1] + 0.60 * np.sin(a) + 0.36 * np.cos(a)), 3), "z": 4.253, "face": q["face"], "kind": "pile", "n": 3})
for x, y, a, k in ((40.70, 42.02, 90.0, "open"), (41.55, 42.02, 90.0, "pile"), (41.45, 42.78, 270.0, "open"), (40.45, 42.80, 270.0, "pile"), (41.95, 42.80, 270.0, "pile")):      # the front table
    BK.append(dict({"x": x, "y": y, "z": 4.253, "face": a, "kind": k}, **({"n": 4} if k == "pile" else {})))
json.dump({"view": "I8b", "books": BK}, open(KEY + "_books.json", "w", encoding="utf-8"), indent=1)
print(len(BK), "books before readers")
print("ready:", KEY + ".glb", os.path.getsize(KEY + ".glb"), "bytes")
