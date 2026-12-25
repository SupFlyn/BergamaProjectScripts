# -*- coding: utf-8 -*-
"""Bergama: real shapes of the objects that the whole-site export holds only as points (railings, furniture, heritage, bridge) -> joined to the site model for Unreal.  v2, 25 Dec 2026
v2: entries of the export without a place of their own are skipped in the position check (v1 stopped there); shapes already read from the same IFC are used again

python -X utf8 bergama_site_objects_join_v2.py OBJECTS.ifc KEY EXPORT.pkl
    OBJECTS.ifc   IFC of only these objects from the same site file (OBJECTS.names.json beside it, written by bergama_ifc_to_glb_v6.py export)
    KEY           site model to join to, e.g. siteair7: cached/bergama_ue5/ifc/KEY_site_clean.glb (made by bergama_site_light_to_glb_v5.py)
    EXPORT.pkl    the export KEY was made from: its points tell whether the shapes stand at the right place
Needs bergama_ifc_to_glb_v6.py and bergama_site_light_to_glb_v5.py in the same folder.
Nothing is moved, scaled or invented: the shapes keep the coordinates of the file. The whole-metre offset the converter takes off is put back.
Against the single-building use of the converter: nothing is left out for its distance (FAR_M), no paving strip is added.
Position check: each point of the export (origin of a library object) must have a shape within 3 m, seen from above. Under 90 % = FLAG and nothing is written.
The model before is kept as KEY_site_clean_before_objects.glb; a second run starts from that one, so objects are never joined twice."""
import collections, json, os, shutil, struct, sys
import numpy as np
import bergama_ifc_to_glb_v6 as C
import bergama_site_light_to_glb_v5 as L

BODY = ("SITE", "SLAB", "CEILING", "WALL", "WALLSTANDARDCASE", "ROOF", "STAIR", "COLUMN", "BEAM")      # already in the site model as real shapes
NEAR, SHARE = 3.0, 0.90


def load(p):
    b = open(p, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20:20 + n]), bytearray(b[28 + n:])


def corners(g, b, m):
    out = []
    for q in m["primitives"]:
        a = g["accessors"][q["attributes"]["POSITION"]]
        v = g["bufferViews"][a["bufferView"]]
        out.append(np.frombuffer(bytes(b[v.get("byteOffset", 0) + a.get("byteOffset", 0):][:a["count"] * 12]), "<f4").reshape(-1, 3))
    return np.concatenate(out)


def main(ifc, key, pkl):
    from scipy.spatial import cKDTree
    base = os.path.join(L.OUT, key + "_site_clean")
    keep = base + "_before_objects.glb"
    if not os.path.isfile(base + ".glb"):
        raise SystemExit("STOP: no %s.glb: run bergama_site_light_to_glb_v5.py first" % base)
    C.FAR_M, C.paving = 1e9, lambda G: None
    obj = os.path.join(L.OUT, key + "_objects.glb")
    if os.path.isfile(obj) and os.path.getmtime(obj) > os.path.getmtime(ifc):
        print("shapes already read: %s" % os.path.basename(obj))
    else:
        C.convert(ifc, obj)
    off = json.load(open(obj[:-4] + ".rooms.json", encoding="utf-8"))["offset"]
    src = keep if os.path.isfile(keep) else base + ".glb"
    g, b = load(src)
    o, ob = load(obj)
    P, use = [], []
    for m in o["meshes"]:
        cls = m["name"].split("__")[0]
        if cls in BODY:
            print("left out, the site model has these as real shapes: %s" % m["name"])
            continue
        use.append(m)
        v = corners(o, ob, m)
        P.append(np.c_[v[:, 0] + off[0], -v[:, 2] + off[1]])
    if not use:
        raise SystemExit("STOP: no objects in %s" % ifc)
    d = L.Plain(open(pkl, "rb")).load()
    pts = [(p["lib"], p["origin"]["x"], p["origin"]["y"]) for p in d["plants"] if p["origin"] and not L.PLANT.search(p["lib"])]
    none = collections.Counter(p["lib"] for p in d["plants"] if not p["origin"])
    if none:
        print("without a place in the export, not checked: %s" % dict(none))
    dist = cKDTree(np.concatenate(P)).query(np.array([q[1:] for q in pts], float))[0]
    by = collections.defaultdict(list)
    for q, r in zip(pts, dist):
        by[q[0]].append(r)
    for lib, r in sorted(by.items()):
        r = np.array(r)
        print("  %s%-34s %4d of %4d have their shape within %.0f m" % ("" if (r <= NEAR).all() else "FLAG ", lib, (r <= NEAR).sum(), len(r), NEAR))
    share = float((dist <= NEAR).mean())
    print("position check: %.1f %% of %d objects have their shape in place" % (100 * share, len(pts)))
    if share < SHARE:
        raise SystemExit("FLAG position: under %.0f %%: objects missing in the IFC or another origin. Nothing joined." % (100 * SHARE))
    b += b"\0" * (-len(b) % 4)
    shift, nv, na, nm = len(b), len(g["bufferViews"]), len(g["accessors"]), len(g["materials"])
    b += ob
    g["bufferViews"] += [dict(v, byteOffset=v.get("byteOffset", 0) + shift) for v in o["bufferViews"]]
    g["accessors"] += [dict(a, bufferView=a["bufferView"] + nv) for a in o["accessors"]]
    g["materials"] += o["materials"]
    # the offset goes into the corner points themselves, not into a node: the render route reads the points
    tri = 0
    for m in use:
        for q in m["primitives"]:
            i = q["attributes"]["POSITION"] + na
            a, v = g["accessors"][i], g["bufferViews"][g["accessors"][i]["bufferView"]]
            s = v["byteOffset"] + a.get("byteOffset", 0)
            V = np.frombuffer(bytes(b[s:s + a["count"] * 12]), "<f4").reshape(-1, 3).astype(float) + (off[0], off[2], -off[1])
            V = V.astype("<f4")
            b[s:s + a["count"] * 12] = V.tobytes()
            a["min"], a["max"] = [float(x) for x in V.min(0)], [float(x) for x in V.max(0)]
            q["attributes"] = {k: x + na for k, x in q["attributes"].items()}
            q["indices"] += na
            q["material"] += nm
            tri += g["accessors"][q["indices"]]["count"] // 3
        cls, sf = m["name"].split("__", 1)
        m["name"] = "SITE-Objects-%s__%s" % (cls, sf)
        g["meshes"].append(m)
        g["nodes"].append({"name": m["name"], "mesh": len(g["meshes"]) - 1})
        g["scenes"][0]["nodes"].append(len(g["nodes"]) - 1)
    b += b"\0" * (-len(b) % 4)
    g["buffers"][0]["byteLength"] = len(b)
    if not os.path.isfile(keep):
        shutil.copy2(base + ".glb", keep)
    j = json.dumps(g, ensure_ascii=False).encode("utf-8")
    j += b" " * (-len(j) % 4)
    with open(base + ".glb", "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(b)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(b), b"BIN\0"))
        f.write(b)
    print("%s_site_clean.glb: %d object meshes, %d triangles joined; offset put back: %s; %.0f MB" % (key, len(use), tri, off, os.path.getsize(base + ".glb") / 1e6))
    print("then run bergama_ue5_bed_split_v1.py %s again: it reads this file" % key)


if __name__ == "__main__":
    main(*sys.argv[1:4])
