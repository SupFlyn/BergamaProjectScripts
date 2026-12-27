# -*- coding: utf-8 -*-
"""Bergama: people and book lists of picture n12 (hub reading room, shelves of hub_final2).  v2, 25 Dec 2026 (v2: a man looks out of the back window).  Run after bergama_ue5_library_shelves_v3.py: python -X utf8 prepare_reading_room.py
Adds the view "I4n" to hub_people.json (the other views stay; the file before is kept as hub_people_before_n12.json) and writes hub_books.json.
Against view I4: the walking woman goes to the shelf and looks to the side of the picture; the standing woman stands before the shelf at its new place."""
import json, math, os, shutil
I = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), *(("Assets",) if os.path.isdir(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Assets", "cached", "bergama_ue5")) else ()), "cached", "bergama_ue5", "ifc")
p = os.path.join(I, "hub_people.json")
if not os.path.isfile(os.path.join(I, "hub_people_before_n12.json")):
    shutil.copy2(p, os.path.join(I, "hub_people_before_n12.json"))
P = json.load(open(p, encoding="utf-8"))
L = json.loads(json.dumps(P["views"]["I4"]))
for q in L:
    if q["id"] == "rb_walk_f02":
        q.update(x=18.6, y=21.0, face=105.0, why="walking to the shelves")
    if q["id"] == "rb_stand_f03":
        q.update(x=16.75, y=22.80, face=90.0, why="looking for a book at the shelf")
m = next(q for v in P["views"].values() for q in v if q["id"] == "rb_stand_m02")
L.append(dict(m, x=16.15, y=20.75, face=195.0, on="floor", z=0.0, why="looking out of the window"))
P["views"]["I4n"] = L
json.dump(P, open(p, "w", encoding="utf-8"), indent=1)
F = [f for f in json.load(open(os.path.join(I, "hub.rooms.json"), encoding="utf-8"))["furniture"] if f["lib"] == "Chair 02" and f["z"] < 0.5]
B = []
for i, q in enumerate(q for q in L if q["on"].startswith("Chair 02")):
    a, f = math.radians(q["face"]), min(F, key=lambda f: math.dist(f["at"], (q["x"], q["y"])))
    if math.dist(f["at"], (q["x"], q["y"])) > 0.3:
        print("FLAG no chair under", q["id"])
    B.append({"x": round(f["at"][0] + 0.42 * math.cos(a), 3), "y": round(f["at"][1] + 0.42 * math.sin(a), 3), "z": 0.753, "face": q["face"], "kind": "open"})
    if i % 2:
        B.append({"x": round(f["at"][0] + 0.42 * math.cos(a) - 0.30 * math.sin(a), 3), "y": round(f["at"][1] + 0.42 * math.sin(a) + 0.30 * math.cos(a), 3), "z": 0.753, "face": q["face"], "kind": "pile", "n": 3})
json.dump({"view": "I4n", "books": B}, open(os.path.join(I, "hub_books.json"), "w", encoding="utf-8"), indent=1)
print(len(L), "people,", len(B), "books or piles before readers")
