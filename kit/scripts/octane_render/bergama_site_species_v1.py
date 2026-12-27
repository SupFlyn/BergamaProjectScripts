"""Bergama: planned species of the site trees by place (list TREES_BY_SPECIES_v38, survey coordinates) for the near site models, and the ground under the three outside cameras.  26 Dec 2026"""
import collections, csv, json, math, os, sys
import numpy as np
from scipy.spatial import cKDTree
B = os.path.join(os.path.expanduser("~"), "Downloads", "Bergama", "Assets", "cached", "bergama_ue5")
I = os.path.join(B, "ifc")
R = [r for r in csv.DictReader(open(os.path.join(B, "trees_real", "species", "TREES_BY_SPECIES_v38_survey.csv"), encoding="utf-8-sig")) if r["species"] != "shrub"]
KP = cKDTree(np.array([[float(r["E"]), float(r["N"])] for r in R]))
PLACE = {"begum": (30523.937, 31516.079, 54.479, 321.588, (54, -77)), "hub": (29695.203, 32668.687, 81.915, 310.094, (14, 1)), "n6": (30887.153, 31207.937, 50.20, 325.1244, (7, -30))}
CAM = {"begum": ((121, -148), (108.4, -99.2)), "hub": ((32, -24), (64.4, 14.1)), "n6": ((59, -110), (68.5, 0))}
for k, (e, n, z, t, off) in PLACE.items():
    J = [q for q in json.load(open(os.path.join(I, k + "_rb7_site.json"), encoding="utf-8"))["plants"]]
    A = [q for q in J if "Tree" in q["lib"]]
    P = np.array([q["at"] for q in A]) + off
    c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
    d, i = KP.query(P @ np.array([[c, s], [-s, c]]) + (e, n))
    ok = d < 0.6
    out = [[q["at"][0], q["at"][1], R[j]["species"]] for q, j, g in zip(A, i, ok) if g] + [[q["at"][0], q["at"][1], "stone_pine"] for q, g in zip(A, ok) if not g and "Pine" in q["lib"]]
    json.dump(out, open(os.path.join(I, k + "_rb7_species.json"), "w"))
    print(k, "trees", len(A), "with a planned species", len(out), dict(collections.Counter(q[2] for q in out)), "| plants", dict(collections.Counter(q["lib"] for q in J)))
    G = json.load(open(os.path.join(I, k + "_rb7_ground.json"), encoding="utf-8"))
    Z, K = np.array(G["z"]), np.array(G["k"])
    cell = lambda x, y: (int((x - G["x0"]) / G["cell"]), int((y - G["y0"]) / G["cell"]))
    (x0, y0), (x1, y1) = CAM[k]
    L = math.hypot(x1 - x0, y1 - y0)
    for q in list(range(-20, 90, 5)):
        a, b = cell(x0 - off[0] + (x1 - x0) * q / L, y0 - off[1] + (y1 - y0) * q / L)
        if 0 <= a < G["n"] and 0 <= b < G["n"]:
            print("  %4d m from the camera: %.2f  %s" % (q, Z[a, b], G["names"][K[a, b]] if K[a, b] >= 0 else "nothing"))
    W = np.isin(K, [j for j, v in enumerate(G["names"]) if "Water" in v])
    a, b = np.nonzero(W)
    X, Y = G["x0"] + (a + .5) * G["cell"], G["y0"] + (b + .5) * G["cell"]
    dd = np.hypot(X - (x0 - off[0]), Y - (y0 - off[1]))
    if len(dd):
        j = dd.argmin()
        print("  nearest water: %.0f m away at %.1f, %.1f (model), level %.2f" % (dd[j], X[j], Y[j], Z[a[j], b[j]]))
