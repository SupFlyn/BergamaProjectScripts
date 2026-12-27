# -*- coding: utf-8 -*-
"""Bergama: gives the leaning roof posts of a building model their own surface "Roof post timber" (Aras 24 Dec: "why not make the stands for the roof wooden").
python bergama_ue5_roof_posts_v1.py hub     reads and rewrites <key>.glb; the first run keeps the old file as <key>_posts_as_in_file.glb.
Only columns that lean more than 5 degrees change (they carry the roofs); upright ones keep the file's surface. No point is moved."""
import json, math, os, shutil, struct, sys
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IFC = next(p for p in (os.path.join(HERE, *(("Assets",) if os.path.isdir(os.path.join(HERE, "Assets", "cached", "bergama_ue5")) else ()), "cached", "bergama_ue5", "ifc"), os.path.join(os.path.dirname(HERE), *(("Assets",) if os.path.isdir(os.path.join(os.path.dirname(HERE), "Assets", "cached", "bergama_ue5")) else ()), "cached", "bergama_ue5", "ifc")) if os.path.isdir(p))
NAME = "Roof post timber"
for key in sys.argv[1:]:
    src = os.path.join(IFC, key + ".glb")
    B = open(src, "rb").read()
    n = struct.unpack("<I", B[12:16])[0]
    js, bd = json.loads(B[20:20 + n]), bytearray(B[28 + n:])
    if any(m["name"].endswith("__" + NAME) for m in js["meshes"]):
        print("%s: posts already apart, nothing done" % key)
        continue
    arr = lambda i, c, t: np.frombuffer(bytes(bd), t, js["accessors"][i]["count"] * c, js["bufferViews"][js["accessors"][i]["bufferView"]].get("byteOffset", 0) + js["accessors"][i].get("byteOffset", 0)).reshape(-1, c)
    mt = len(js["materials"])
    js["materials"].append({"name": NAME, "doubleSided": True, "pbrMetallicRoughness": {"baseColorFactor": [.8, .65, .45, 1], "metallicFactor": 0, "roughnessFactor": .8}})
    posts = rest = 0
    for mi in [i for i, m in enumerate(js["meshes"]) if m["name"].startswith("COLUMN__")]:
        m = js["meshes"][mi]
        q = m["primitives"][0]
        if len(m["primitives"]) != 1 or js["accessors"][q["indices"]]["componentType"] != 5125:
            raise SystemExit("STOP: unexpected mesh layout in " + m["name"])
        P, F = arr(q["attributes"]["POSITION"], 3, "<f4").astype(float), arr(q["indices"], 1, "<u4").reshape(-1, 3)
        V, ix = np.unique(np.round(P, 3), axis=0, return_inverse=True)
        G, p = ix.reshape(-1)[F], np.arange(len(V))
        while True:                                          # connected bodies
            lo, r = p[G].min(1), p.copy()
            for k in range(3):
                np.minimum.at(r, G[:, k], lo)
            r = r[r]
            if (r == p).all():
                break
            p = r
        lean = np.zeros(len(V), bool)
        for k in np.unique(p[G[:, 0]]):
            W = V[p == k]                                    # x, z up, y
            a, b = W[W[:, 1] < W[:, 1].min() + 0.05], W[W[:, 1] > W[:, 1].max() - 0.05]
            mid = lambda Q: (Q.min(0) + Q.max(0)) / 2
            d = mid(b) - mid(a)
            if math.degrees(math.atan2(math.hypot(d[0], d[2]), max(d[1], 1e-6))) > 5 and d[1] > 1.5:
                lean[p == k] = True
                posts += 1
                print("  %s: leaning post, foot x %.2f, y %.2f, z %.2f, top z %.2f" % (key, mid(a)[0], -mid(a)[2], W[:, 1].min(), W[:, 1].max()))
            else:
                rest += 1
        w = lean[G[:, 0]]
        if not w.any():
            continue
        for nm, mat, sel in ((m["name"], q.get("material"), ~w), ("COLUMN__" + NAME, mt, w)):
            if not sel.any():
                continue
            ib = F[sel].astype("<u4").tobytes()
            bd += b"\0" * (-len(bd) % 4)
            js["bufferViews"].append({"buffer": 0, "byteOffset": len(bd), "byteLength": len(ib), "target": 34963})
            bd += ib
            js["accessors"].append({"bufferView": len(js["bufferViews"]) - 1, "componentType": 5125, "count": int(sel.sum()) * 3, "type": "SCALAR"})
            new = {"attributes": q["attributes"], "indices": len(js["accessors"]) - 1}
            if mat is not None:
                new["material"] = mat
            js["meshes"].append({"name": nm, "primitives": [new]})
            js["nodes"].append({"name": nm, "mesh": len(js["meshes"]) - 1})
            js["scenes"][0]["nodes"].append(len(js["nodes"]) - 1)
        gone = [k for k, o in enumerate(js["nodes"]) if o.get("mesh") == mi]
        js["scenes"][0]["nodes"] = [k for k in js["scenes"][0]["nodes"] if k not in gone]
    if not posts:
        print("FLAG %s: no leaning post found, file unchanged" % key)
        continue
    # meshes no node of the scene uses any more are taken out (readers go through all nodes)
    keep = js["scenes"][0]["nodes"]
    js["nodes"] = [js["nodes"][k] for k in keep]
    js["scenes"][0]["nodes"] = list(range(len(keep)))
    js["buffers"][0]["byteLength"] = len(bd)
    bd += b"\0" * (-len(bd) % 4)
    b = json.dumps(js, ensure_ascii=False).encode("utf-8")
    b += b" " * (-len(b) % 4)
    old = os.path.join(IFC, key + "_posts_as_in_file.glb")
    if not os.path.isfile(old):
        shutil.copy2(src, old)
    with open(src, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(b) + len(bd)) + struct.pack("<I4s", len(b), b"JSON") + b + struct.pack("<I4s", len(bd), b"BIN\0") + bytes(bd))
    print("%s: %d leaning roof posts now %s, %d upright columns as in the file; %d nodes" % (key, posts, NAME, rest, len(js["nodes"])))
