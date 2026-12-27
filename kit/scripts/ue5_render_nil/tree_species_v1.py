# -*- coding: utf-8 -*-
"""Bergama: every tree of the site file gets the species of its partner in the project's tree layer (TREES_BY_SPECIES_*_survey.csv).  v1, 25 Dec 2026.
python -I -X utf8 tree_species_v1.py <river number> <list csv> [site file names without _site.json ...]
Archicad coordinates = survey - (30300, 31800); the cuts lie in the frame of their building (PLACE, ROT of the render script).  Pairs are made nearest first, every list tree once.  Fields added: species, species_by (list / step / nearest), species_m (distance).  Backup *_before_species.json."""
import collections as C, csv, json, math, os, shutil, sys
I = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), *(("Assets",) if os.path.isdir(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Assets", "cached", "bergama_ue5")) else ()), "cached", "bergama_ue5", "ifc")
river, lst = sys.argv[1], sys.argv[2]
names = sys.argv[3:] or ["siteair" + river, "hub_river" + river, "begum_river" + river]
L = [(r["species"], float(r["E"]) - 30300.0, float(r["N"]) - 31800.0) for r in csv.DictReader(open(lst, encoding="utf-8")) if r["species"] != "shrub"]
FRAME = {"hub": (29695.203 - 30300.0, 32668.687 - 31800.0, 310.094), "begum": (30523.937 - 30300.0, 31516.079 - 31800.0, 321.588)}
load = lambda n: json.load(open(os.path.join(I, n + "_site.json"), encoding="utf-8"))
istree = lambda q: "tree" in q["lib"].lower()
W = load("siteair" + river)
T = [(q["at"][0] + W["offset"][0], q["at"][1] + W["offset"][1], q["size"][2]) for q in W["plants"] if istree(q)]
P = sorted((math.hypot(r[1] - x, r[2] - y), i, j) for i, (x, y, _h) in enumerate(T) for j, r in enumerate(L) if abs(r[1] - x) < 14 and abs(r[2] - y) < 14)
got, used = {}, set()
for d, i, j in P:
    if i not in got and j not in used:
        got[i] = (d, j)
        used.add(j)
by = {}
for i, (x, y, h) in enumerate(T):
    d, j = got.get(i, (99.0, -1))
    k = round(d / 0.55)
    how = "list" if d <= 0.05 else "step" if j >= 0 and k > 0 and abs(d - 0.55 * k) <= 0.02 else "nearest"
    if how == "nearest":
        d, j = min((math.hypot(r[1] - x, r[2] - y), q) for q, r in enumerate(L))
    by[(round(x, 2), round(y, 2))] = (L[j][0].replace("stone_pine", "pine"), how, round(d, 2))
print("whole site:", len(T), "trees;", dict(C.Counter(v[1] for v in by.values())), dict(C.Counter(v[0] for v in by.values())))
H = C.defaultdict(list)
for x, y, h in T:
    H[by[(round(x, 2), round(y, 2))][0]].append(h)
Q = {s: [round(sorted(v)[int(f * (len(v) - 1))], 2) for f in (0, .1, .5, .9, 1)] for s, v in H.items()}
print("heights (lowest, 10 %, middle, 90 %, highest):", Q)
json.dump({"list": os.path.basename(lst), "heights": Q, "share": dict(C.Counter(r[0].replace("stone_pine", "pine") for r in L))}, open(os.path.join(I, "tree_species.json"), "w"), indent=1)
for n in names:
    p = os.path.join(I, n + "_site.json")
    D, miss, c = load(n), 0, C.Counter()
    for q in D["plants"]:
        if istree(q):
            x, y = q["at"][0] + D["offset"][0], q["at"][1] + D["offset"][1]
            if n.split("_")[0] in FRAME:
                ox, oy, r = FRAME[n.split("_")[0]]
                r = math.radians(r)
                x, y = ox + x * math.cos(r) - y * math.sin(r), oy + x * math.sin(r) + y * math.cos(r)
            v = by.get((round(x, 2), round(y, 2))) or next((w for (a, b), w in by.items() if abs(a - x) < 0.03 and abs(b - y) < 0.03), None)
            if v is None:
                miss += 1
                continue
            q["species"], q["species_by"], q["species_m"] = v
            c[v[0]] += 1
    if not os.path.isfile(p.replace(".json", "_before_species.json")):
        shutil.copy2(p, p.replace(".json", "_before_species.json"))
    json.dump(D, open(p, "w", encoding="utf-8"))
    print(n, "offset", D["offset"], dict(c), "FLAG without partner in the whole site: %d" % miss if miss else "all found")