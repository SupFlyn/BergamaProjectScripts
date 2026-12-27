# -*- coding: utf-8 -*-
"""Bergama: finds the shelf boards of a model file for the book shapes of the render script.  v1, 25 Dec 2026
Run:    python -P -X utf8 prepare_shelves.py <key> <x0> <y0> <x1> <y1> <floor z> [write]      (metres in the model's frame; a room or a part of it)
Reads   cached/bergama_ue5/ifc/<key>.glb
Writes  with "write": cached/bergama_ue5/ifc/<key>_shelf.json {"rows": [[x0, y0, x1, y1, board top z, clear height]]}; an older list is kept beside it as *.before
Only level faces 0.45 - 20 m long and 0.18 - 0.7 m deep, 0.05 - 2.1 m over the floor, with 0.2 - 0.6 m clear height count as a board; nothing is invented."""
import json, os, shutil, struct, sys
import numpy as np
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IFC = os.path.join(B, *(("Assets",) if os.path.isdir(os.path.join(B, "Assets", "cached", "bergama_ue5")) else ()), "cached", "bergama_ue5", "ifc")
key, (X0, Y0, X1, Y1, FZ) = sys.argv[1], map(float, sys.argv[2:7])
b = open(os.path.join(IFC, key + ".glb"), "rb").read()
n = struct.unpack("<I", b[12:16])[0]
g, D = json.loads(b[20:20 + n]), b[28 + n:]


def acc(i):
    a = g["accessors"][i]
    v = g["bufferViews"][a["bufferView"]]
    w, t = {"SCALAR": 1, "VEC3": 3}[a["type"]], {5126: "<f4", 5125: "<u4", 5123: "<u2"}[a["componentType"]]
    return np.frombuffer(D, t, a["count"] * w, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, w)


T, who = [], []
for m in g["meshes"]:
    if m["name"].startswith(("WALL", "SLAB", "CEILING", "ROOF", "SITE", "COLUMN", "WINDOW", "DOOR", "RAILING")):
        continue
    for q in m["primitives"]:
        P = acc(q["attributes"]["POSITION"])
        t = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1)[acc(q["indices"]).reshape(-1, 3).astype(int)].astype("f8")
        c = t.mean(1)
        k = (c[:, 0] > X0) & (c[:, 0] < X1) & (c[:, 1] > Y0) & (c[:, 1] < Y1) & (c[:, 2] > FZ) & (c[:, 2] < FZ + 2.8)
        T.append(t[k])
        who += [m["name"]] * int(k.sum())
T, who = np.concatenate(T), np.array(who)
N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
ar = np.linalg.norm(N, axis=1) / 2
lev = (ar > 1e-6) & (abs(N[:, 2]) > 0.995 * 2 * np.maximum(ar, 1e-9))
L, W, up = T[lev], who[lev], N[lev, 2] > 0
z = L[:, :, 2].mean(1)
rows, seen = [], {}
for h in np.unique(z[up & (z > FZ + 0.05) & (z < FZ + 2.1)].round(3)):
    idx = np.where(up & (abs(z - h) < 0.0011))[0]
    par = {i: i for i in idx}

    def root(i):
        while par[i] != i:
            i = par[i]
        return i
    at = {}
    for i in idx:                                            # triangles that share a corner belong to one board
        for p in L[i][:, :2].round(3):
            j = at.setdefault(tuple(p), i)
            par[root(i)] = root(j)
    G = {}
    for i in idx:
        G.setdefault(root(i), []).append(i)
    for I in G.values():
        p = L[I][:, :, :2].reshape(-1, 2)
        (x0, y0), (x1, y1) = p.min(0), p.max(0)
        a, l, d = np.abs(np.cross(L[I][:, 1] - L[I][:, 0], L[I][:, 2] - L[I][:, 0])[:, 2]).sum() / 2, max(x1 - x0, y1 - y0), min(x1 - x0, y1 - y0)
        if not (0.45 <= l <= 20.0 and 0.18 <= d <= 0.7 and a > 0.9 * l * d):
            continue
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        over = (z > h + 0.03) & (L[:, :, 0].min(1) <= cx + 0.02) & (L[:, :, 0].max(1) >= cx - 0.02) & (L[:, :, 1].min(1) <= cy + 0.02) & (L[:, :, 1].max(1) >= cy - 0.02)
        clear = float(z[over].min() - h) if over.any() else 9.0
        k = (W[I[0]], "ok" if 0.2 <= clear <= 0.6 else "no room above" if clear < 0.2 else "open above")
        seen[k] = seen.get(k, 0) + 1
        if k[1] == "ok":
            m = max(1, int(round(l / 2.4)))                  # racks standing end to end: one row each 2.4 m
            for i in range(m):
                u = [x0, y0, x1, y1]
                e = 0 if x1 - x0 >= y1 - y0 else 1
                u[e], u[e + 2] = [x0, y0][e] + l * i / m, [x0, y0][e] + l * (i + 1) / m
                rows.append([round(float(q), 3) for q in u + [h, clear]])
rows = [r for i, r in enumerate(rows) if not any(abs(r[4] - q[4]) < 0.05 and all(abs(r[j] - q[j]) < 0.05 for j in range(4)) for q in rows[:i])]
for k, v in sorted(seen.items(), key=str):
    print(v, *k)
print(len(rows), "boards; heights over the floor", sorted({round(r[4] - FZ, 2) for r in rows}))
F = {}
for r in rows:
    F.setdefault(tuple(r[:4]), []).append(round(r[4] - FZ, 2))
for k, v in list(sorted(F.items()))[:40]:
    print(k, v)
if "write" in sys.argv and rows:
    out = os.path.join(IFC, key + "_shelf.json")
    if os.path.isfile(out) and not os.path.isfile(out + ".before"):
        shutil.copy2(out, out + ".before")
    json.dump({"source": "%s.glb %d bytes, box %s" % (key, len(b), sys.argv[2:7]), "rows": rows}, open(out, "w", encoding="utf-8"), indent=0)
    print("written:", out)
