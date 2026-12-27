# -*- coding: utf-8 -*-
"""Bergama: people for the three outside pictures of the hub (T1 from across the stream, W1 west side, A2 foot of the ramp).  v4, 25 Dec 2026.  Run: python -P -X utf8 prepare_hub_outside.py [site key]
Figures are additions in Unreal (Microsoft Rocketbox, MIT), not in Archicad. Ramp: foot x 42.2 at 0.00, top x 90.2 at 3.50, middle y -1.0 (measured in hub_final2.glb).
On the ground a figure goes to the nearest paved cell of the site model, at its height. The list before is kept once as hub_people_before_outside.json."""
import json, math, os, shutil, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IFC, KEY = os.path.join(B, *(("Assets",) if os.path.isdir(os.path.join(B, "Assets", "cached", "bergama_ue5")) else ()), "cached", "bergama_ue5", "ifc"), sys.argv[1] if len(sys.argv) > 1 else "hub_river7"
G = json.load(open(os.path.join(IFC, KEY + "_ground.json"), encoding="utf-8"))
P = os.path.join(IFC, "hub_people.json")
keep = P[:-5] + "_before_outside.json"
if not os.path.isfile(keep):
    shutil.copy2(P, keep)
PAVED = [any(w in n for w in ("quay", "Stonework - 12", "timber deck", "park path", "terrace")) for n in G["names"]]


def ground(x, y):
    best = None
    c = G["cell"]
    i0, j0 = int((x - G["x0"]) / c), int((y - G["y0"]) / c)
    for i in range(i0 - 16, i0 + 17):
        for j in range(j0 - 16, j0 + 17):
            if all(0 <= i + a < G["n"] and 0 <= j + b < G["n"] and G["k"][i + a][j + b] >= 0 and PAVED[G["k"][i + a][j + b]] and abs(G["z"][i + a][j + b] - G["z"][i][j]) < 0.15 for a in (-1, 0, 1) for b in (-1, 0, 1)):
                d = math.hypot(i - i0, j - j0)
                if best is None or d < best[0]:
                    best = (d, G["x0"] + (i + 0.5) * c, G["y0"] + (j + 0.5) * c, G["z"][i][j], G["names"][G["k"][i][j]])
    return best


def ramp(fid, x, up, side=0.0, why="walking on the ramp"):
    return {"id": fid, "x": x, "y": -1.0 + side, "z": round(3.5 * (x - 42.2) / 48.0, 3), "face": 0.0 if up else 180.0, "on": "floor", "why": why}


def paved(fid, x, y, face, why):
    q = ground(x, y)
    if not q:
        print("FLAG no paving near %.1f, %.1f: %s left out" % (x, y, fid))
        return None
    return {"id": fid, "x": round(q[1], 2), "y": round(q[2], 2), "z": round(q[3], 3), "face": face, "on": q[4], "why": why}


def floor(fid, x, y, face):
    return {"id": fid, "x": x, "y": y, "z": 0.0, "face": face, "on": "floor", "why": "standing on the paved terrace"}


def seat(fid, x, y, face):
    """on the park bench of the site file at -2.0, 6.4 (seat side towards the paving)"""
    q = ground(x + 0.7 * math.cos(math.radians(face)), y + 0.7 * math.sin(math.radians(face)))
    return {"id": fid, "x": x, "y": y, "z": round(q[3], 3), "face": face, "on": "bench of the site file", "why": "sitting on the bench"}


L = {
    "T1": [ramp("rb_walk_f02", 48.0, True), ramp("rb_walk_m01", 48.9, True, 0.6), ramp("rb_walk_m03", 56.5, False, -0.4), ramp("rb_walk_f01", 67.0, True, 0.3), ramp("rb_walk_m04", 74.5, False),
           paved("rb_stand_f01", 95.5, -69.5, 235.0, "standing on the deck, looking over the stream"), paved("rb_stand_m01", 94.3, -69.2, 245.0, "standing on the deck beside her"),
           paved("rb_walk_m02", 80.0, -63.0, 170.0, "walking along the promenade"), paved("rb_walk_f02", 64.0, -63.0, 350.0, "walking along the promenade"), paved("rb_child_walk_f01", 81.5, -62.5, 170.0, "walking beside him"),
           paved("rb_stand_f02", 87.0, -64.5, 100.0, "in a group on the promenade"), paved("rb_stand_m02", 88.2, -64.2, 200.0, "in a group on the promenade"), paved("rb_stand_f03", 87.4, -65.5, 60.0, "in a group on the promenade"),
           paved("rb_walk_m03", 73.0, -62.5, 172.0, "walking in a pair"), paved("rb_walk_f01", 73.2, -61.6, 172.0, "walking in a pair"), paved("rb_child_walk_m01", 72.0, -62.0, 172.0, "walking ahead of them"),
           paved("rb_walk_m04", 56.0, -60.5, 350.0, "walking along the promenade")],
    "W1": [paved("rb_walk_f01", 9.0, 3.4, 5.0, "family on the way to the ramp"), paved("rb_child_walk_f01", 9.4, 2.7, 5.0, "family on the way to the ramp"), paved("rb_walk_m01", 8.8, 1.9, 5.0, "family on the way to the ramp"),
           seat("rb_chair_f02", -1.98, 6.38, 310.0), paved("rb_walk_m02", 15.0, 3.4, 186.0, "walking in a pair"), paved("rb_walk_f02", 15.2, 2.4, 186.0, "walking in a pair"),
           paved("rb_stand_m02", 23.0, 2.0, 60.0, "standing in a group"), paved("rb_stand_f01", 23.9, 2.6, 200.0, "standing in a group"), paved("rb_child_walk_m01", 28.0, 2.2, 0.0, "running ahead"),
           ramp("rb_walk_m03", 47.0, True), ramp("rb_walk_m04", 58.0, False, 0.4), floor("rb_stand_m01", 9.0, 11.2, 265.0), floor("rb_stand_f02", 10.0, 11.3, 250.0)],
    "A2": [ramp("rb_walk_f01", 46.5, True, 0.4), ramp("rb_child_walk_m01", 47.2, True, -0.4, "walking up beside her"), ramp("rb_walk_m03", 53.0, False, -0.4), ramp("rb_walk_f02", 60.0, True, 0.3), ramp("rb_walk_m04", 68.0, False),
           floor("rb_stand_m02", 41.5, 6.0, 200.0), floor("rb_stand_f02", 40.7, 5.6, 30.0), dict(floor("rb_walk_m01", 45.5, 3.2, 182.0), why="walking towards the way out"), floor("rb_stand_f01", 49.0, 2.6, 265.0), floor("rb_stand_m01", 49.9, 2.7, 235.0)],
}
D = json.load(open(P, encoding="utf-8"))
for v, q in L.items():
    D["views"][v] = [r for r in q if r]
    for r in D["views"][v]:
        print(v, r["id"], r["x"], r["y"], r["z"], r["on"])
json.dump(D, open(P, "w", encoding="utf-8"), ensure_ascii=False)
