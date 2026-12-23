# -*- coding: utf-8 -*-
"""bergama_node_shapes_v1.py  (23 Dec 2026): reads the 3D shapes round each node out of the open master copy, for the small
axonometries of the concept sheet A0-2 (drawn afterwards by bergama_node_axo_v1.py). READ ONLY: nothing in the model changes.
  py -3 bergama_node_shapes_v1.py --port N --want "Bergama_AC_v2.20ch_final_review_r2" [--only N2,N3,N4] [--out DIR]
Centre of a node = middle of its two section lines in section_lines.json, RADIUS m round it. Plants and trees are read as
placements (library name, place, size). Every element type is saved when it is done, so a stopped run goes on where it was.
Writes <out>/shapes_<type>.pkl.gz + shapes_log.txt. Works when the log ends with "RESULT ok". Standard library only."""
import collections, gzip, json, os, pickle, sys, time

import bergama_node_sections_v1_3 as NS
from bergama_node_sections_v1_3 import log, t

RADIUS = 100.0                                                     # m round the node centre (drawing choice: the block shows 120 x 120 m)
TYPES = ("Mesh", "Slab", "Wall", "Roof", "Shell", "Morph", "Column", "Beam", "Stair", "Railing", "CurtainWall", "Object", "Lamp", "Door", "Window", "Skylight")
SKIP = ("Ground view", "BG reg", "SEO operators", "Marker", "Excavation", "summer", "spring", "autumn")       # winter water only
PLACE = ("Tree Model", "Plant ", "Pine Tree", "BGA Reed", "BGA Shrub", "Silhouette People")
arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d


def main():
    t0 = time.time()
    port, want = int(arg("--port")), arg("--want")
    NS.URL[0] = "http://127.0.0.1:%d" % port
    guard = lambda: (t("GetProjectInfo", None, 60).get("projectName") or "").replace(".pln", "") == want.replace(".pln", "")
    if not guard():
        raise SystemExit("STOP: port %d does not hold %s" % (port, want))
    out = os.path.abspath(arg("--out", os.path.join(NS.ROOT, "output", "node_shapes")))
    os.makedirs(out, exist_ok=True)
    O = NS.origin()
    L, _look = NS.lines()
    only = arg("--only", "N1,N2,N3,N4,N5").split(",")
    C = {}
    for n in only:
        p = L[n + "-A"] + L[n + "-B"]
        C[n] = (sum(q[0] for q in p) / 4.0 - O[0], sum(q[1] for q in p) / 4.0 - O[1])
    log("node centres (model m): %s" % {k: [round(v, 1) for v in c] for k, c in C.items()})
    A = {}
    for a in ("Layer", "BuildingMaterial", "Surface", "Composite", "Profile"):
        A[a] = {}
        for x in t("GetAttributesByType", {"attributeType": a}).get("attributes", []):
            A[a][x["index"]] = A[a][x["attributeId"]["guid"].upper()] = x["name"]
    st = next(ni for p, ni in NS.tree("ProjectMap") if ni.get("type") == "StoryItem")      # the floor plan database, whatever window is open
    DB = t("GetDatabaseIdFromNavigatorItemId", {"navigatorItemIds": [{"navigatorItemId": st["navigatorItemId"]}]})["databases"]
    n_all = 0
    for ty in TYPES:
        fp = os.path.join(out, "shapes_%s.pkl.gz" % ty)
        if os.path.isfile(fp):
            log("%s: already there" % ty)
            continue
        if not guard():
            raise SystemExit("STOP: port %d no longer holds %s" % (port, want))
        try:
            els = t("GetElementsByType", {"elementType": ty, "databases": DB}).get("elements") or []
        except Exception as ex:
            log("FLAG %s not readable: %s" % (ty, str(ex)[:100]))
            continue
        near = []
        for i in range(0, len(els), 200):                          # 2000 slabs at once ran past 15 minutes (23 Dec)
            part = els[i:i + 200]
            for e, b in zip(part, t("Get3DBoundingBoxes", {"elements": part}).get("boundingBoxes3D") or []):
                b = b.get("boundingBox3D")
                if b and any(b["xMin"] < x + RADIUS and b["xMax"] > x - RADIUS and b["yMin"] < y + RADIUS and b["yMax"] > y - RADIUS for x, y in C.values()):
                    near.append((e, [b[k] for k in ("xMin", "yMin", "zMin", "xMax", "yMax", "zMax")]))
        rows, todo, left, bad = [], [], collections.Counter(), 0
        for i in range(0, len(near), 500):
            part = near[i:i + 500]
            for (e, b), d in zip(part, t("GetDetailsOfElements", {"elements": [e for e, _ in part]})["detailsOfElements"]):
                la, q = A["Layer"].get(d.get("layerIndex"), "?"), d.get("details") or {}
                if any(s in la for s in SKIP):
                    left[la] += 1
                    continue
                r = {"g": e["elementId"]["guid"], "type": ty, "layer": la, "id": d.get("id") or "", "box": b, "link": str(d.get("hotlinkId") or "")}
                for k, a in (("buildingMaterialId", "BuildingMaterial"), ("compositeId", "Composite"), ("profileId", "Profile")):
                    if isinstance(q.get(k), dict) and q[k].get("guid"):
                        r["mat"] = A[a].get(q[k]["guid"].upper(), "?")
                if "libPart" in q:
                    r["lib"], r["origin"], r["dim"], r["angle"] = q["libPart"].get("name") or "", q.get("origin"), q.get("dimensions"), q.get("angle")
                    if r["lib"].startswith(PLACE):
                        rows.append(r)
                        continue
                todo.append((e, r))
        for i in range(0, len(todo), 40):
            part = todo[i:i + 40]
            try:
                G = t("Get3DGeometryOfElements", {"elements": [e for e, _ in part]})["geometries3D"]
            except Exception as ex:
                bad += len(part)
                log("FLAG %s %d..: %s" % (ty, i, str(ex)[:100]))
                continue
            for (e, r), g in zip(part, G):
                if g.get("bodies"):
                    r["bodies"] = g["bodies"]
                    rows.append(r)
                else:
                    bad += 1
        with gzip.open(fp + ".part", "wb", 5) as f:
            pickle.dump({"rows": rows, "surface": A["Surface"], "origin": O, "centres": C}, f, protocol=4)
        os.replace(fp + ".part", fp)
        n_all += len(rows)
        log("%-11s %6d in the model, %5d near a node, %5d saved, %4d without a 3D body, left out %s   %4.0f s" % (ty, len(els), len(near), len(rows), bad, dict(left), time.time() - t0))
    log("%s: %d elements in %s" % ("RESULT ok" if n_all else "FLAG nothing read", n_all, out))
    with open(os.path.join(out, "shapes_log.txt"), "a", encoding="utf-8") as f:
        f.write("\n".join(NS.LOG) + "\n")


if __name__ == "__main__":
    main()
