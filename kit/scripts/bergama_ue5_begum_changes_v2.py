# -*- coding: utf-8 -*-
"""Bergama Group 6: BEGUM CHANGES v2 (25 Dec 2026; v2: the new export draws each upstairs bench once, v1 expected twice; checks that no part of a bench stays): two changes of Aras's in the RENDER MODEL of the community centre. Archicad file unchanged.
1. "can we move this one a little bit more right": the left leaning post before the court entrance, KLN-001 (ground) and KLN-033 (upstairs, stands on it),
   goes MOVE metres north, away from the door; same lean, length and thickness.
2. "make this different frrom the street benches": every Outdoor Bench that stands indoors becomes an upholstered oak bench on the same place, same length, turned as before.
Reads   cached/bergama_ue5/ifc/begum_paved_as_in_file.glb (made on the first run as a copy of begum_paved.glb)
Writes  begum_paved.glb and output/bergama_ue5/begum_changes.csv
Run: python -X utf8 bergama_ue5_begum_changes_v2.py            back: copy begum_paved_as_in_file.glb over begum_paved.glb"""
import csv
import json
import math
import os
import shutil
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bergama_ue5_library_shelves_v1 as L

KEY, OFF = "begum_paved", (54.0, -77.0)                      # file coordinates = coordinates here + OFF
MOVE = 0.90
POST = ("KLN-001 5FCCE240-375E-D622-3E97-30EE14A058E4", (26.99, 14.89, -0.01, 27.31, 15.70, 2.71)), ("KLN-033 CDA4FF3B-4FCF-A564-4B39-57EBD252CDE5", (26.99, 15.42, 2.99, 27.31, 16.59, 7.76))
LONG, DEEP = 1.72, 0.64                                      # as the bench of the file
# place x0 y0 z of the lower left corner, back towards S or N, GUIDs of the file (upstairs each bench is drawn twice, 10 cm apart), box to clear
BENCH = [((35.14 + 5.5 * i, 22.16, 3.0), "S", g, (35.05 + 5.5 * i, 22.0, 2.95, 36.95 + 5.5 * i, 22.9, 3.95)) for i, g in enumerate((
    "C3AC68CB-A366-4AEB-5572-82DB38983176 + 0EFBDA59-1316-6D0C-641A-32FA67FDA8E9", "021BC796-AB28-EECB-EDE0-C9BD6ADBB2A2 + 526ACEE3-157E-C75A-8835-2BE82132A5E2",
    "9B270B30-CC85-EECD-BBF0-2C976DE87BEF + 0A14919D-39FD-949F-B91C-2E5AA057D049", "66691053-1112-0F04-F254-C2CE74C21BC8 + 8AE93BB9-7C9C-F836-F16E-FC5CE4B62D11"))]
BENCH += [((x, 24.08, 0.0), "N", g, (x - 0.09, 24.0, -0.05, x + 1.81, 24.8, 0.95)) for x, g in ((69.14, "FF612B2E-0F80-519E-E1BA-4BAA5FD8F1B1"), (79.14, "AADB8336-70BF-B68D-E12A-98116B360D8E"))]


def cushion(a, b, r=0.045, crown=0.018, axis=2):
    """soft box a..b: rounded edges of radius r, the two broad faces (axis) swell by crown -> triangles, smooth normals"""
    a, b = np.array(a, float), np.array(b, float)
    st = [np.unique(np.r_[a[i] + r * (1 - np.cos(np.linspace(0, math.pi / 2, 6))), np.linspace(a[i] + r, b[i] - r, 11), b[i] - r * (1 - np.cos(np.linspace(0, math.pi / 2, 6)))].round(6)) for i in range(3)]
    T = []
    for i in range(3):
        j, k = [q for q in range(3) if q != i]
        for e in (a[i], b[i]):
            U, V = np.meshgrid(st[j], st[k], indexing="ij")
            P = np.zeros(U.shape + (3,))
            P[..., i], P[..., j], P[..., k] = e, U, V
            q = np.stack([P[:-1, :-1], P[1:, :-1], P[1:, 1:], P[:-1, 1:]], 2).reshape(-1, 4, 3)
            t = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
            n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, i]
            T.append(np.where((n * (1 if e == b[i] else -1) > 0)[:, None, None], t, t[:, ::-1]))
    T = np.concatenate(T)
    core = np.clip(T, a + r, b - r)
    d = T - core
    T = core + r * d / np.linalg.norm(d, axis=2, keepdims=True)
    m, h = (a + b) / 2, (b - a) / 2
    s = (T - m) / h
    o = [q for q in range(3) if q != axis]
    T[..., axis] += np.sign(s[..., axis]) * crown * (1 - s[..., o[0]] ** 4) * (1 - s[..., o[1]] ** 4) * np.abs(s[..., axis])
    key, inv = np.unique(T.reshape(-1, 3).round(5), axis=0, return_inverse=True)
    inv = inv.reshape(-1)
    fn = np.repeat(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), 3, 0)
    N = np.zeros_like(key)
    np.add.at(N, inv, fn)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    return T, N[inv].reshape(-1, 3, 3)


def bench():
    """one bench, u along, v from the back to the front, w up -> oak triangles, (cushion triangles, normals)"""
    A = lambda u0, v0, w0, u1, v1, w1: L.board(np.array([u0, v0, w0]), np.array([u1, v1, w1]), 0.004)
    leg = 0.05
    oak = [A(u, 0.0, 0.0, u + leg, leg, 0.80) for u in (0.0, LONG - leg)] + [A(u, DEEP - leg, 0.0, u + leg, DEEP, 0.34) for u in (0.0, LONG - leg)]
    oak += [A(leg, 0.008, 0.26, LONG - leg, 0.036, 0.34), A(leg, DEEP - 0.036, 0.26, LONG - leg, DEEP - 0.008, 0.34)]              # long rails
    oak += [A(u, leg, 0.26, u + 0.028, DEEP - leg, 0.34) for u in (0.011, LONG - 0.039)] + [A(0.03, 0.03, 0.325, LONG - 0.03, DEEP - 0.03, 0.34)]      # side rails, seat board
    oak += [A(leg, 0.010, w, LONG - leg, 0.036, w + 0.07) for w in (0.45, 0.72)]                                                     # rails of the back
    half, soft = (LONG - 0.02) / 2, []
    for i in (0, 1):
        soft.append(cushion((0.01 + i * half + 0.003, 0.05, 0.34), (0.01 + (i + 1) * half - 0.003, DEEP + 0.005, 0.46)))
        T, N = cushion((leg + 0.005 + i * (half - leg + 0.005) + 0.003, 0.045, 0.45), (leg + 0.005 + (i + 1) * (half - leg + 0.005) - 0.003, 0.165, 0.82), axis=1)
        w = math.radians(8.0)                                # the back leans 8 degrees
        R = np.array([[1, 0, 0], [0, math.cos(w), -math.sin(w)], [0, math.sin(w), math.cos(w)]])
        p = np.array([0, 0.045, 0.45])
        soft.append(((T - p) @ R + p, N @ R))
    return np.vstack(oak), np.concatenate([q[0] for q in soft]), np.concatenate([q[1] for q in soft])


def main():
    src, full = os.path.join(L.IFC, KEY + ".glb"), os.path.join(L.IFC, KEY + "_as_in_file.glb")
    if not os.path.isfile(full):
        shutil.copy2(src, full)
    st, was = os.stat(full), os.path.getsize(src)
    g, bb = L.read(full)
    if any(k in nd for nd in g["nodes"] for k in ("matrix", "translation", "rotation", "scale")):
        raise SystemExit("FLAG the model's nodes carry a placement: not expected")
    place = lambda ac: g["bufferViews"][ac["bufferView"]].get("byteOffset", 0) + ac.get("byteOffset", 0)
    inside = lambda X, b: ((X > np.array(b[:3])) & (X < np.array(b[3:]))).all(-1)
    moved, gone, rest = [0] * len(POST), [0] * len(BENCH), 0
    for m in g["meshes"]:
        timber = m["name"].startswith("BUILDINGELEMENTPROXY__") and "Taneli Yatay" in m["name"]
        seat = m["name"].startswith("OBJECT__") and ("Taneli Yatay" in m["name"] or "Paslanmaz" in m["name"])
        for q in m["primitives"] if timber or seat else ():
            ap, ai = g["accessors"][q["attributes"]["POSITION"]], g["accessors"][q["indices"]]
            P, F = L.arr(g, bb, q["attributes"]["POSITION"]).copy(), L.arr(g, bb, q["indices"]).reshape(-1, 3)
            X = np.c_[P[:, 0], -P[:, 2], P[:, 1]]
            if timber:
                for i, (_n, b) in enumerate(POST):
                    v = inside(X, b)
                    f = v[F]
                    if (f.any(1) != f.all(1)).any():
                        raise SystemExit("FLAG the post hangs together with another part: nothing written")
                    moved[i] += int(f.all(1).sum())
                    P[v, 2] -= MOVE                          # north = minus z in the file
                bb[place(ap):place(ap) + P.nbytes] = P.astype("<f4").tobytes()
                ap["min"], ap["max"] = P.min(0).tolist(), P.max(0).tolist()
            else:
                keep = np.ones(len(F), bool)
                for i, b in enumerate(BENCH):
                    hit = inside(X, b[3])[F].all(1)
                    gone[i] += int(hit.sum())
                    keep &= ~hit
                    rest += int((inside(X, b[3])[F].any(1) & ~hit).sum())      # triangles only partly in the box
                F = F[keep]
                bb[place(ai):place(ai) + F.nbytes] = F.tobytes()
                ai["count"] = int(F.size)
                ai.pop("min", None)
                ai.pop("max", None)
    if moved != [108, 108] or len(set(gone)) > 2 or not min(gone) or min(gone) != gone[-1] or rest:
        raise SystemExit("FLAG post or benches not found as expected: %s %s, parts left %d" % (moved, gone, rest))
    oak, soft, nor = bench()
    flat = np.cross(oak[:, 1] - oak[:, 0], oak[:, 2] - oak[:, 0])
    flat = np.repeat((flat / np.linalg.norm(flat, axis=1, keepdims=True))[:, None], 3, 1)

    def put(X, p, back, vec=False):
        if back == "N":                                      # half a turn: the back at the larger y
            X = X * np.array([-1, -1, 1]) + (0 if vec else np.array([LONG, DEEP, 0]))
        return X if vec else X + np.array(p)
    bb.extend(b"\0" * (-len(bb) % 4))

    def add(a, kind, comp, target):
        g["bufferViews"].append({"buffer": 0, "byteOffset": len(bb), "byteLength": a.nbytes, "target": target})
        q = {"bufferView": len(g["bufferViews"]) - 1, "componentType": comp, "count": len(a), "type": kind}
        if kind == "VEC3":
            q.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        g["accessors"].append(q)
        bb.extend(a.tobytes())
        return len(g["accessors"]) - 1
    like = next(m for m in g["meshes"] if m["name"].startswith("OBJECT__") and "Taneli Yatay" in m["name"])
    old = next(i for i, nd in enumerate(g["nodes"]) if nd.get("mesh") == g["meshes"].index(like))
    parent = next((nd for nd in g["nodes"] if old in nd.get("children", [])), None)
    up = lambda a: np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1).astype("<f4").reshape(-1, 3)      # z up -> glTF
    for name, T, N in (("OBJECT-IndoorBench__Oak", oak, flat), ("OBJECT-IndoorBench__Bench fabric sage", soft, nor)):
        V = up(np.concatenate([put(T, p, k) for p, k, _g, _b in BENCH]))
        W = up(np.concatenate([put(N, p, k, True) for p, k, _g, _b in BENCH]))
        pr = {"attributes": {"POSITION": add(V, "VEC3", 5126, 34962), "NORMAL": add(W, "VEC3", 5126, 34962)}, "indices": add(np.arange(len(V)).astype("<u4"), "SCALAR", 5125, 34963)}
        if "TEXCOORD_0" in like["primitives"][0]["attributes"]:
            pr["attributes"]["TEXCOORD_0"] = add((V[:, [0, 1]] + V[:, [2, 2]]).astype("<f4"), "VEC2", 5126, 34962)
        if "material" in like["primitives"][0]:
            pr["material"] = like["primitives"][0]["material"]
        g["meshes"].append({"name": name, "primitives": [pr]})
        g["nodes"].append({"name": name, "mesh": len(g["meshes"]) - 1})
        (parent["children"] if parent else g["scenes"][g.get("scene", 0)]["nodes"]).append(len(g["nodes"]) - 1)
    g["buffers"][0]["byteLength"] = len(bb)
    L.write(src, g, bb)
    os.utime(src, ns=(st.st_atime_ns, st.st_mtime_ns))       # same date: the lists made from the model still fit; the new size makes Unreal read it again
    dj = os.path.join(L.IFC, KEY + "_doors.json")
    d = json.load(open(dj))
    if d["size"] in (os.path.getsize(full), was):
        d["size"] = os.path.getsize(src)
        json.dump(d, open(dj, "w"), indent=0)
    else:
        print("FLAG door list belongs to another model: run bergama_ue5_doors_v1.py")
    os.makedirs(L.OUT, exist_ok=True)
    xy = lambda x, y: "%.3f %.3f" % (x + OFF[0], y + OFF[1])
    with open(os.path.join(L.OUT, "begum_changes.csv"), "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["change in the render model", "element and GUID", "old box, file x y min | max (m)", "new box, file x y min | max (m)"])
        for (n, _b), (y0, y1) in zip(POST, ((14.904, 15.684), (15.433, 16.575))):
            w.writerow(["post moved %.2f m north" % MOVE, n, xy(27.0, y0) + " | " + xy(27.3, y1), xy(27.0, y0 + MOVE) + " | " + xy(27.3, y1 + MOVE)])
        for p, k, n, _b in BENCH:
            w.writerow(["outdoor bench -> upholstered oak bench %.2f x %.2f x 0.82 m, back to the %s" % (LONG, DEEP, k), n, "same place", xy(p[0], p[1]) + " | " + xy(p[0] + LONG, p[1] + DEEP) + ", floor %.2f" % p[2]])
    print("post triangles moved", moved, "| bench triangles out", gone, "| one new bench:", len(oak), "oak,", len(soft), "fabric triangles, box", np.concatenate([oak, soft]).reshape(-1, 3).min(0).round(3), np.concatenate([oak, soft]).reshape(-1, 3).max(0).round(3))


if __name__ == "__main__":
    main()