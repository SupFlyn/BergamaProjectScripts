# -*- coding: utf-8 -*-
"""Bergama Group 6: library shelves of the hub's reading room for the renders.  v3, 25 Dec 2026 (v3: also the four racks at the wall and the free-standing double row, places from the element list of hub_final2; v2: rack places of hub_final2, nothing moved; works without an older shelf list)   (no Unreal, no Archicad; Nil's file stays as it is)

Aras 24 Dec: "find better bookshelves" and "bookshelves in frront of a window doesnt makes much sense".
Reads   cached/bergama_ue5/ifc/hub_racks_as_in_file.glb (made on the first run as a copy of hub.glb) and hub_shelf.json
Writes  hub.glb        the metal racks of ROOM taken out, oak shelves with end panels, plinth, top, thick boards and chamfered edges in their place
        hub_shelf.json book rows per bay (racks of other rooms as before)
        output/bergama_ue5/library_shelves_hub.csv   old place, new place or left out, in file coordinates
MOVE: a rack that stands before a window gets a new place or None = left out.
Run: python -X utf8 bergama_ue5_library_shelves_v3.py            back to the racks: copy hub_racks_as_in_file.glb over hub.glb
"""
import csv, json, os, shutil, struct, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
B = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
IFC, OUT = os.path.join(B, *(("Assets",) if os.path.isdir(os.path.join(B, "Assets", "cached", "bergama_ue5")) else ()), "cached", "bergama_ue5", "ifc"), os.path.join(B, *(("Assets",) if os.path.isdir(os.path.join(B, "Assets", "output", "bergama_ue5")) else ()), "output", "bergama_ue5")
OFF = (14.0, 1.0)                                            # file coordinates = coordinates here + OFF
ROOM = (15.34, 16.7, 30.55, 23.65)                           # W01 Reading room + library
# racks of the room (x0 y0 x1 y1), side that is open: S = towards smaller y, W, E, or SN = both
RACKS = [("R2", (16.14, 23.26, 17.34, 23.61), "S"), ("R5", (27.91, 23.26, 30.31, 23.61), "S"), ("R6", (30.18, 20.1, 30.53, 22.5), "W"), ("R3", (20.45, 23.26, 25.25, 23.61), "S"), ("R4", (19.80, 21.05, 24.60, 21.75), "SN")]      # v2: places of hub_final2 (measured by prepare_shelves.py)
MOVE = {}                                                    # v2: the racks stand clear of the windows in the file itself
H, BAY, PLINTH, SET = 1.80, 1.2, 0.10, 0.045                 # height as drawn, bay as drawn, plinth height, plinth set back
END, MID, TOP, BOARD, BACK = 0.040, 0.030, 0.040, 0.030, 0.014
TIERS, CH, BOOK = 5, 0.003, 0.25                             # shelves per bay, chamfer, depth of the book row at the front


def read(p):
    b = open(p, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20:20 + n]), bytearray(b[20 + n + 8:])


def write(p, g, bb):
    j = json.dumps(g, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    j += b" " * (-len(j) % 4)
    bb = bytes(bb) + b"\0" * (-len(bb) % 4)
    with open(p, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(j) + len(bb)) + struct.pack("<II", len(j), 0x4E4F534A) + j + struct.pack("<II", len(bb), 0x004E4942) + bb)


def arr(g, bb, i):
    a = g["accessors"][i]
    v = g["bufferViews"][a["bufferView"]]
    k, t = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[a["type"]], {5126: "<f4", 5125: "<u4", 5123: "<u2"}[a["componentType"]]
    o, w = v.get("byteOffset", 0) + a.get("byteOffset", 0), np.dtype(t).itemsize * k
    if v.get("byteStride", w) != w:
        raise SystemExit("FLAG packed buffers expected")
    return np.frombuffer(bytes(bb[o:o + w * a["count"]]), t).reshape(-1, k)


def board(a, b, c=CH):
    """box a..b with chamfered edges -> triangles (n, 3, 3), outside faces"""
    a, b = np.minimum(a, b), np.maximum(a, b)
    c = min(c, 0.3 * float((b - a).min()))
    P = []
    for sx in (0, 1):
        for sy in (0, 1):
            for sz in (0, 1):
                s = (sx, sy, sz)
                q = np.array([b[i] if s[i] else a[i] for i in range(3)])
                into = np.array([-c if s[i] else c for i in range(3)])
                P.append([q + into * (np.arange(3) != i) for i in range(3)])      # the corner point that lies on face i
    P, T, mid = np.array(P), [], (a + b) / 2
    ix = lambda s: s[0] * 4 + s[1] * 2 + s[2]

    def quad(pts):
        o = np.array(pts).mean(0) - mid
        n = np.cross(pts[1] - pts[0], pts[2] - pts[0])
        pts = pts if np.dot(n, o) > 0 else pts[::-1]
        for k in range(1, len(pts) - 1):
            T.append([pts[0], pts[k], pts[k + 1]])
    for i in range(3):
        j, k = [q for q in range(3) if q != i]
        for e in (0, 1):
            ring = []
            for u, v in ((0, 0), (1, 0), (1, 1), (0, 1)):
                s = [0, 0, 0]
                s[i], s[j], s[k] = e, u, v
                ring.append(P[ix(s), i])
            quad(ring)
            for v in (0, 1):                                 # edge along axis k between faces i and j
                if i < j or True:
                    s0, s1 = [0, 0, 0], [0, 0, 0]
                    s0[i] = s1[i] = e
                    s0[j] = s1[j] = v
                    s1[k] = 1
                    if i < j:
                        quad([P[ix(s0), i], P[ix(s1), i], P[ix(s1), j], P[ix(s0), j]])
                    s0, s1 = [0, 0, 0], [0, 0, 0]
                    s0[i] = s1[i] = e
                    s0[k] = s1[k] = v
                    s1[j] = 1
                    if i < k:
                        quad([P[ix(s0), i], P[ix(s1), i], P[ix(s1), k], P[ix(s0), k]])
    for q in P:
        quad([q[0], q[1], q[2]])
    return np.array(T)


def shelf(r, side):
    """one shelf on the footprint r, open to 'side' -> triangles, book rows"""
    x0, y0, x1, y1 = r
    ax = x1 - x0 >= y1 - y0
    L, D = (x1 - x0, y1 - y0) if ax else (y1 - y0, x1 - x0)
    T, rows, both = [], [], len(side) == 2
    # u along the shelf, v from the open side to the back, w up
    flip = side in ("E", "N")

    def put(u0, u1, v0, v1, w0, w1):
        if flip:
            v0, v1 = D - v1, D - v0
        T.append(board(np.array([x0 + u0, y0 + v0, w0]) if ax else np.array([x0 + v0, y0 + u0, w0]), np.array([x0 + u1, y0 + v1, w1]) if ax else np.array([x0 + v1, y0 + u1, w1])))
    n = max(1, int(round(L / BAY)))
    U = [(0.0, END)] + [(L * i / n - MID / 2, L * i / n + MID / 2) for i in range(1, n)] + [(L - END, L)]
    for i, (a, b) in enumerate(U):
        put(a, b, 0.0 if i in (0, n) else 0.006, D if i in (0, n) or not both else D - 0.006, 0.0 if i in (0, n) else PLINTH, H - (TOP if 0 < i < n else 0))
    put(END, L - END, SET, D - (SET if both else 0.0), 0.0, PLINTH)
    put(END, L - END, 0.0, D, H - TOP, H)
    m0, m1 = (D / 2 - 0.009, D / 2 + 0.009) if both else (D - BACK, D)
    clear = (H - TOP - PLINTH - TIERS * BOARD) / TIERS
    for i in range(n):
        a, b = U[i][1], U[i + 1][0]
        put(a, b, m0, m1, PLINTH, H - TOP)
        for k in range(TIERS):
            z = PLINTH + k * (clear + BOARD)
            for v0, v1, front in ([(0.012, m0, 0.02)] + ([(m1, D - 0.012, D - 0.02 - BOOK)] if both else [])):
                put(a, b, v0, v1, z, z + BOARD)
                f0, f1 = front, front + BOOK
                if flip:
                    f0, f1 = D - f1, D - f0
                q = (x0 + a, y0 + f0, x0 + b, y0 + f1) if ax else (x0 + f0, y0 + a, x0 + f1, y0 + b)
                rows.append([round(float(v), 3) for v in q + (z + BOARD, clear)])
    return np.vstack(T), rows


def main():
    src, full = os.path.join(IFC, "hub.glb"), os.path.join(IFC, "hub_racks_as_in_file.glb")
    if not os.path.isfile(full):
        shutil.copy2(src, full)
    st, was = os.stat(full), os.path.getsize(src)
    g, bb = read(full)
    inside = lambda x, r, e=0.03: (x[..., 0] > r[0] - e) & (x[..., 0] < r[2] + e) & (x[..., 1] > r[1] - e) & (x[..., 1] < r[3] + e)
    gone = {n: 0 for n, _r, _s in RACKS}
    for m in g["meshes"]:
        if not m["name"].startswith("OBJECT__") or not any(w in m["name"] for w in ("Chrome", "Zinc", "Wood - Pine Grained Vertical")):
            continue
        for q in m["primitives"]:
            P, ac = arr(g, bb, q["attributes"]["POSITION"]), g["accessors"][q["indices"]]
            F = arr(g, bb, q["indices"]).reshape(-1, 3)
            X = np.c_[P[:, 0], -P[:, 2], P[:, 1]][F]
            keep = np.ones(len(F), bool)
            for n, r, _s in RACKS:
                hit = inside(X, r).all(1) & (X[..., 2].max(1) < H + 0.05)
                gone[n] += int(hit.sum())
                keep &= ~hit
            F = F[keep].astype({5125: "<u4", 5123: "<u2"}[ac["componentType"]])
            o = g["bufferViews"][ac["bufferView"]].get("byteOffset", 0) + ac.get("byteOffset", 0)
            bb[o:o + F.nbytes] = F.tobytes()
            ac["count"] = int(F.size)
            ac.pop("min", None)
            ac.pop("max", None)
    if min(gone.values()) == 0:
        raise SystemExit("FLAG a rack was not found in the model: %s" % gone)
    tri, rows, table = [], [], []
    for n, r, s in RACKS:
        new = MOVE.get(n, [(r, s)])
        for r2, s2 in new:
            t, w = shelf(r2, s2)
            tri.append(t)
            rows += w
        table.append((n, r, new))
    T = np.vstack(tri)
    N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    up = lambda a: np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1).astype("<f4")      # z up -> glTF
    V, N = up(T).reshape(-1, 3), np.repeat(up(N), 3, 0)
    I = np.arange(len(V)).astype("<u4")
    bb.extend(b"\0" * (-len(bb) % 4))

    def add(a, kind, comp, target):
        g["bufferViews"].append({"buffer": 0, "byteOffset": len(bb), "byteLength": a.nbytes, "target": target})
        q = {"bufferView": len(g["bufferViews"]) - 1, "componentType": comp, "count": len(a), "type": kind}
        if kind == "VEC3":
            q.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        g["accessors"].append(q)
        bb.extend(a.tobytes())
        return len(g["accessors"]) - 1
    like = next(m for m in g["meshes"] if m["name"] == "OBJECT__Wood - Pine Grained Vertical")
    pr = {"attributes": {"POSITION": add(V, "VEC3", 5126, 34962), "NORMAL": add(N, "VEC3", 5126, 34962)}, "indices": add(I, "SCALAR", 5125, 34963)}
    if "TEXCOORD_0" in like["primitives"][0]["attributes"]:
        pr["attributes"]["TEXCOORD_0"] = add((V[:, [0, 1]] + V[:, [2, 2]]).astype("<f4"), "VEC2", 5126, 34962)
    if "material" in like["primitives"][0]:
        pr["material"] = like["primitives"][0]["material"]
    name = "OBJECT-LibraryShelf__Wood - Pine Grained Vertical"
    g["meshes"].append({"name": name, "primitives": [pr]})
    old = next(i for i, nd in enumerate(g["nodes"]) if nd.get("mesh") == g["meshes"].index(like))
    if any(k in g["nodes"][old] for k in ("matrix", "translation", "rotation", "scale")):
        raise SystemExit("FLAG the model's nodes carry a placement: not expected")
    g["nodes"].append({"name": name, "mesh": len(g["meshes"]) - 1})
    parent = next((nd for nd in g["nodes"] if old in nd.get("children", [])), None)
    (parent["children"] if parent else g["scenes"][g.get("scene", 0)]["nodes"]).append(len(g["nodes"]) - 1)
    g["buffers"][0]["byteLength"] = len(bb)
    write(src, g, bb)
    os.utime(src, ns=(st.st_atime_ns, st.st_mtime_ns))       # same date: the door and railing lists still fit; the new size makes Unreal read it again
    dj = os.path.join(IFC, "hub_doors.json")                    # the door list names the model by its size: the doors have not changed
    if os.path.isfile(dj):
        d = json.load(open(dj))
        if d["size"] in (os.path.getsize(full), was):
            d["size"] = os.path.getsize(src)
            json.dump(d, open(dj, "w"), indent=0)
        else:
            print("FLAG door list belongs to another model: run bergama_ue5_doors_v1.py")
    sj = os.path.join(IFC, "hub_shelf.json")
    if not os.path.isfile(sj):
        json.dump({"note": "book rows", "rows": []}, open(sj, "w"))
    if not os.path.isfile(sj.replace(".json", "_racks_as_in_file.json")):
        shutil.copy2(sj, sj.replace(".json", "_racks_as_in_file.json"))
    d = json.load(open(sj.replace(".json", "_racks_as_in_file.json")))
    rest = [r for r in d["rows"] if not (ROOM[0] < (r[0] + r[2]) / 2 < ROOM[2] and ROOM[1] < (r[1] + r[3]) / 2 < ROOM[3])]
    json.dump({"note": d["note"] + "; reading room: library shelves of this script", "rows": rest + rows}, open(sj, "w"), indent=0)
    f = lambda r: "%.2f %.2f to %.2f %.2f" % (r[0] + OFF[0], r[1] + OFF[1], r[2] + OFF[0], r[3] + OFF[1])
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "library_shelves_hub.csv"), "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["shelf", "old place, file x y (m)", "old length", "depth", "height", "new place, file x y (m)", "new length", "left out (m)"])
        for n, r, new in table:
            L = lambda q: max(q[2] - q[0], q[3] - q[1])
            w.writerow([n, f(r), round(L(r), 2), round(min(r[2] - r[0], r[3] - r[1]), 2), H, " and ".join(f(q) for q, _s in new) if n in MOVE else "same", round(sum(L(q) for q, _s in new), 2), round(L(r) - sum(L(q) for q, _s in new), 2)])
    print("racks taken out, triangles:", gone, "| new shelves:", len(tri), "with", len(T), "triangles,", len(rows), "book rows; clear height %.3f m" % rows[0][5], "| other rooms' rows kept:", len(rest))
    e = {}
    for t in np.round(T, 5):                                 # every edge twice = closed boards
        k = [tuple(p) for p in t]
        for a, b in ((0, 1), (1, 2), (2, 0)):
            e[(k[a], k[b])] = e.get((k[a], k[b]), 0) + 1
    print("open or wrongly turned edges:", sum(1 for a, b in e if (b, a) not in e))


if __name__ == "__main__":
    main()
