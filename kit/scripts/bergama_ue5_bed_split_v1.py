# -*- coding: utf-8 -*-
"""Bergama: splits the river bed surface of a site model into the flat bed under water and the earth bank.  v1, 24 Dec 2026
python bergama_ue5_bed_split_v1.py hub begum_slim n6v115b
reads <key>_site_clean.glb and <key>_ground.json, writes <key>_site_bed.glb (read by bergama_ue5_render_v1_81.py). No face is moved or removed:
the surface "Stonework - 13" becomes "River bed" where a whole face lies under the water and is flatter than 20 deg, else "Earth bank".
A site model whose bed already has its own building material ("River bed" of bergama_ifc_to_glb_v6.py) is not split.
Also writes <key>_depth.png / .json: water depth measured in the model, 0 - 2 m = 0 - 255, for the river water of the render script."""
import json, math, os, re, struct, sys, zlib
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IFC = next(p for p in (os.path.join(HERE, *(("Assets",) if os.path.isdir(os.path.join(HERE, "Assets", "cached", "bergama_ue5")) else ()), "cached", "bergama_ue5", "ifc"), os.path.join(os.path.dirname(HERE), *(("Assets",) if os.path.isdir(os.path.join(os.path.dirname(HERE), "Assets", "cached", "bergama_ue5")) else ()), "cached", "bergama_ue5", "ifc")) if os.path.isdir(p))
FLAT = math.cos(math.radians(20.0))


def depth_map(key, js, bd, g, wet, K, Z):
    """depth = water surface - highest ground under it, per cell of the ground grid"""
    n, bed = g["n"], np.full((g["n"], g["n"]), -999.0)
    for m in js["meshes"]:
        if "Terrain" not in m["name"] or "water" in m["name"].lower():
            continue
        for q in m["primitives"]:
            a, b = js["accessors"][q["attributes"]["POSITION"]], js["accessors"][q["indices"]]
            rd = lambda a, c, t: np.frombuffer(bytes(bd), t, a["count"] * c, js["bufferViews"][a["bufferView"]].get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, c)
            T = rd(a, 3, "<f4").astype(float)[rd(b, 1, "<u4").reshape(-1, 3)][:, :, [0, 2, 1]] * [1, -1, 1]
            up = np.abs(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2]) > 1e-6
            T = T[up]
            s = np.ceil(np.max(np.linalg.norm(T - T[:, [1, 2, 0]], axis=2), axis=1) / (g["cell"] * 0.6)).astype(int).clip(1, 400)
            for k in np.unique(s):
                u, v = np.meshgrid(np.arange(k + 1) / k, np.arange(k + 1) / k)
                i = u + v <= 1 + 1e-9
                w = np.c_[1 - u[i] - v[i], u[i], v[i]]
                for part in np.array_split(T[s == k], max(1, int((s == k).sum() * len(w) / 4e6))):
                    P = np.einsum("wc,tcd->twd", w, part).reshape(-1, 3)
                    x, y = np.floor((P[:, 0] - g["x0"]) / g["cell"]).astype(int), np.floor((P[:, 1] - g["y0"]) / g["cell"]).astype(int)
                    i = (x >= 0) & (x < n) & (y >= 0) & (y < n)
                    x, y, h = x[i], y[i], P[i, 2]
                    i = wet[K[x, y]] & (h < Z[x, y] + 0.02)
                    np.maximum.at(bed, (x[i], y[i]), h[i])
    W = wet[K] & (Z > -900)
    D = np.where(W & (bed > -900), np.maximum(0.0, Z - bed), np.nan)
    ok = D[~np.isnan(D)]
    miss = int((W & np.isnan(D)).sum())
    med = float(np.median(ok)) if len(ok) else 0.0
    D = np.where(np.isnan(D), np.where(W, med, 0.0), D)
    for _ in range(2):                                      # soft steps, water cells only
        q, c = np.zeros_like(D), np.zeros_like(D)
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                w = np.roll(W, (i, j), (0, 1))
                q, c = q + np.where(w, np.roll(D, (i, j), (0, 1)), 0), c + w
        D = np.where(c > 0, q / np.maximum(c, 1), 0.0)
    im = np.clip(D / 2.0 * 255 + 0.5, 0, 255).astype(np.uint8).T[::-1]      # rows from north to south, columns from west to east
    ch = lambda k, x: struct.pack(">I", len(x)) + k + x + struct.pack(">I", zlib.crc32(k + x) & 0xffffffff)
    with open(os.path.join(IFC, key + "_depth.png"), "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", n, n, 8, 0, 0, 0, 0)) + ch(b"IDAT", zlib.compress(b"".join(b"\0" + r.tobytes() for r in im))) + ch(b"IEND", b""))
    half = n * g["cell"] / 2
    d = {"size_m": 2 * half, "mid": [g["x0"] + half, g["y0"] + half], "median": med, "p90": float(np.percentile(ok, 90)) if len(ok) else 0.0, "deepest": float(ok.max()) if len(ok) else 0.0}
    json.dump(d, open(os.path.join(IFC, key + "_depth.json"), "w"))
    print("%s: water %.0f m2, depth median %.2f m, 10 %% under %.2f, 90 %% under %.2f, deepest %.2f m; %d of %d cells without ground under the water%s" % (
        key, W.sum() * g["cell"] ** 2, med, np.percentile(ok, 10) if len(ok) else 0, d["p90"], d["deepest"], miss, W.sum(), "  FLAG" if miss > 0.1 * W.sum() else ""))


for key in sys.argv[1:]:
    B = open(os.path.join(IFC, key + "_site_clean.glb"), "rb").read()
    n = struct.unpack("<I", B[12:16])[0]
    js, bd = json.loads(B[20:20 + n]), bytearray(B[28 + n:])
    g = json.load(open(os.path.join(IFC, key + "_ground.json"), encoding="utf-8"))
    K, Z, wet = np.array(g["k"]), np.array(g["z"]), np.array(["water" in q.lower() for q in g["names"]] + [False])
    arr = lambda i, c, t: np.frombuffer(bytes(bd), t, js["accessors"][i]["count"] * c, js["bufferViews"][js["accessors"][i]["bufferView"]].get("byteOffset", 0) + js["accessors"][i].get("byteOffset", 0)).reshape(-1, c)
    depth_map(key, js, bd, g, wet, K, Z)
    own = any("River bed" in m["name"] for m in js["meshes"])
    mats, sums = {}, [0.0, 0.0]
    for name in ("River bed", "Earth bank"):
        mats[name] = len(js["materials"])
        js["materials"].append({"name": name, "doubleSided": True, "pbrMetallicRoughness": {"baseColorFactor": [.6, .6, .6, 1], "metallicFactor": 0, "roughnessFactor": .9}})
    for mi in [i for i, m in enumerate(js["meshes"]) if not own and re.search(r"Terrain.*__Stonework - 13", m["name"])]:
        m = js["meshes"][mi]
        q = m["primitives"][0]
        P, F = arr(q["attributes"]["POSITION"], 3, "<f4").astype(float), arr(q["indices"], 1, "<u4").reshape(-1, 3)
        T = P[F][:, :, [0, 2, 1]] * [1, -1, 1]                 # x, y (north), z (up)
        c, nn = T.mean(1), np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
        A = np.linalg.norm(nn, axis=1)
        i = np.clip(((c[:, 0] - g["x0"]) / g["cell"]).astype(int), 0, g["n"] - 1)
        j = np.clip(((c[:, 1] - g["y0"]) / g["cell"]).astype(int), 0, g["n"] - 1)
        bed = wet[K[i, j]] & (T[:, :, 2].max(1) < Z[i, j] + 0.02) & (np.abs(nn[:, 2]) > FLAT * np.maximum(A, 1e-12))
        for name, w in (("River bed", bed), ("Earth bank", ~bed)):
            sums[name == "Earth bank"] += A[w].sum() / 2
            if not w.any():
                continue
            ib = F[w].astype("<u4").tobytes()
            bd += b"\0" * (-len(bd) % 4)
            js["bufferViews"].append({"buffer": 0, "byteOffset": len(bd), "byteLength": len(ib), "target": 34963})
            bd += ib
            js["accessors"].append({"bufferView": len(js["bufferViews"]) - 1, "componentType": 5125, "count": int(w.sum()) * 3, "type": "SCALAR"})
            p = {"attributes": q["attributes"], "indices": len(js["accessors"]) - 1, "material": mats[name]}
            nm = m["name"].split("__")[0] + "__" + name
            js["meshes"].append({"name": nm, "primitives": [p]})
            js["nodes"].append({"name": nm, "mesh": len(js["meshes"]) - 1})
            js["scenes"][0]["nodes"].append(len(js["nodes"]) - 1)
        old = [k for k, o in enumerate(js["nodes"]) if o.get("mesh") == mi]
        js["scenes"][0]["nodes"] = [k for k in js["scenes"][0]["nodes"] if k not in old]
    js["buffers"][0]["byteLength"] = len(bd)
    bd += b"\0" * (-len(bd) % 4)
    b = json.dumps(js, ensure_ascii=False).encode("utf-8")
    b += b" " * (-len(b) % 4)
    with open(os.path.join(IFC, key + "_site_bed.glb"), "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(b) + len(bd)) + struct.pack("<I4s", len(b), b"JSON") + b + struct.pack("<I4s", len(bd), b"BIN\0") + bytes(bd))
    print("%s: bed and bank by their building materials, not split" % key if own else "%s: flat bed under water %.0f m2, earth bank %.0f m2%s" % (key, sums[0], sums[1], "" if sums[0] else "  FLAG no bed found"))
