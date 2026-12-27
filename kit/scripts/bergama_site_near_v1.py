# -*- coding: utf-8 -*-
"""Bergama: a building file and the site file round it, two Archicad files -> one building GLB and one site GLB in the building's own frame.  v1, 24 Dec 2026

python bergama_site_near_v1.py export PORT PROJECTNAME out.ifc X Y R     (own Archicad with a copy of the site file, never saved)
    site elements within R m of X, Y (site file coordinates), without plants, hidden layers and the three other water seasons
python bergama_site_near_v1.py join KEY OLDKEY X Y Z TURN
    reads <KEY>.ifc (building file) and <KEY>_near.ifc (site), writes <KEY>.glb, .rooms.json, _site.glb, _site.json, _ground.json
    X Y Z TURN = place of the building in the site file (m, radians), as in the master's link. The building file's own old copy of the site is left out,
    only its canopies stay. Plants: list of OLDKEY, each moved up or down with the ground under it (old ground -> new ground).
Reader and geometry: bergama_ifc_to_glb_v6.py. Nothing is invented; what cannot be read is printed."""
import json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bergama_ifc_to_glb_v6 as C

IFC = os.path.join(("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama")), *(("Assets",) if os.path.isdir(os.path.join(("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama")), "Assets", "cached", "bergama_ue5")) else ()), "cached", "bergama_ue5", "ifc")


def export(port, want, out, x, y, r):
    pn = C.tapir(port, "GetProjectInfo").get("projectName")
    if pn != want:
        raise SystemExit("STOP: port %d holds %s, not %s" % (port, pn, want))
    layer = {a["index"]: a["name"] for a in C.tapir(port, "GetAttributesByType", {"attributeType": "Layer"})["attributes"]}
    names, take, W, drop = {}, [], [], {}
    def left(k):
        drop[k] = drop.get(k, 0) + 1
    for typ in ("Mesh", "Object", "Lamp", "Wall", "Column", "Beam", "Slab", "Roof", "Shell", "Morph", "Stair", "Railing", "CurtainWall", "Skylight"):
        el, n0 = C.tapir(port, "GetElementsByType", {"elementType": typ}).get("elements", []), len(take)
        for i in range(0, len(el), 500):
            part = el[i:i + 500]
            B = C.tapir(port, "Get2DBoundingBoxes", {"elements": part})["boundingBoxes2D"]
            near = []
            for e, b in zip(part, B):
                b = b.get("boundingBox2D")
                if not b:
                    left("no outline in the plan: " + typ)
                    near.append(e)                           # not seen in this storey's plan: taken along
                elif math.hypot(max(b["xMin"] - x, 0, x - b["xMax"]), max(b["yMin"] - y, 0, y - b["yMax"])) < r:
                    near.append(e)
                else:
                    left("too far")
            if not near:
                continue
            for e, q in zip(near, C.tapir(port, "GetDetailsOfElements", {"elements": near})["detailsOfElements"]):
                L, de = layer.get(q.get("layerIndex")) or "", q.get("details") or {}
                lib = (de.get("libPart") or {}).get("name") or ""
                if lib:
                    names[e["elementId"]["guid"].upper()] = lib
                if "(hidden)" in L.lower():
                    left("hidden layer")
                elif typ == "Object" and (C.PLANT.search(lib) or re.search(r"reed|saz|tree|abelia|shrub", lib, re.I)):
                    left("plant")
                elif re.search(r"water - \d", L, re.I) and C.SEASON not in L.lower():
                    left("other water season")
                else:
                    take.append(e)
                    if re.search(r"water - \d", L, re.I) and "polygonCoordinates" in de:
                        W.append({"layer": L, "id": q.get("id"), "level": de["level"], "floor": de.get("floorIndex", 0),
                                  "pts": [[c["x"], c["y"], c.get("z", 0.0)] for c in de["polygonCoordinates"]]})
        print("%s: %d in the file, %d taken" % (typ, len(el), len(take) - n0), flush=True)
    json.dump(names, open(out[:-4] + ".names.json", "w", encoding="utf-8"), ensure_ascii=False)
    json.dump({"water": W, "stories": C.tapir(port, "GetStories").get("stories", []), "meshes": 0}, open(out[:-4] + ".water.json", "w", encoding="utf-8"), ensure_ascii=False)
    print("to export %d, water pieces %d, left out %s" % (len(take), len(W), drop), flush=True)
    for i in range(0, len(take), 2000):
        C.tapir(port, "ChangeSelectionOfElements", {"addElementsToSelection": take[i:i + 2000]})
    n = len(C.tapir(port, "GetSelectedElements").get("elements", []))
    print("selected %d%s" % (n, "" if n >= len(take) else "  FLAG fewer than wanted"), flush=True)
    if not n:
        raise SystemExit("STOP: nothing selected")
    tr = next((q["name"] for q in C.tapir(port, "GetIFCExportTranslators")["translators"] if "exact" in q["name"].lower()), None)
    if not tr:
        raise SystemExit("STOP: no Exact Geometry translator")
    r_ = C.tapir(port, "IFCFileOperation", {"method": "save", "ifcFilePath": os.path.abspath(out), "fileType": "ifc", "translatorName": tr, "elementsToExport": "SelectedElementsOnly"})
    print(r_)
    if not r_.get("success"):
        raise SystemExit("STOP: the IFC was not written")


def height(g, x, y):
    i, j = int((x - g["x0"]) / g["cell"]), int((y - g["y0"]) / g["cell"])
    z = g["z"][i][j] if 0 <= i < g["n"] and 0 <= j < g["n"] else -999
    return z if z > -900 else None


def same_order(key, old):
    """furniture list in the order of the old model: people and table settings name their seats by number"""
    p = os.path.join(IFC, key + ".rooms.json")
    N, O = json.load(open(p, encoding="utf-8")), json.load(open(os.path.join(IFC, old + ".rooms.json"), encoding="utf-8"))
    left, out = list(N["furniture"]), []
    for q in O["furniture"]:
        i = next((i for i, f in enumerate(left) if f["lib"] == q["lib"] and math.dist(f["at"], q["at"]) < 0.02 and abs(f["z"] - q["z"]) < 0.02), None)
        if i is not None:
            out.append(left.pop(i))
    N["furniture"] = out + left
    json.dump(N, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("furniture: %d as in the old model, %d other, %d no longer there%s" % (len(out), len(left), len(O["furniture"]) - len(out), "  FLAG seat numbers differ" if len(out) < len(O["furniture"]) else ""))


def join(key, old, x, y, z, turn):
    dst, write = os.path.join(IFC, key + ".glb"), C.write_site
    keep = {}

    def catch(S, plants, off, *a):
        keep.update({k: v for k, v in S.items() if k[0].startswith("SITE-Canopy")})
        print("building file: canopies kept (%s); its old site copy left out: %d groups" % (", ".join("%s__%s %d" % (k + (len(v),)) for k, v in sorted(keep.items())), len(S) - len(keep)))
    C.write_site = catch
    C.convert(os.path.join(IFC, key + ".ifc"), dst)
    if not keep:
        print("FLAG no canopies in the building file")
    off = json.load(open(dst[:-4] + ".rooms.json", encoding="utf-8"))["offset"]
    same_order(key, old)
    O = json.load(open(os.path.join(IFC, old + "_site.json"), encoding="utf-8"))
    if O["offset"] != off:
        raise SystemExit("STOP: offset %s, the old model has %s: plants and cameras would be displaced" % (off, O["offset"]))

    def both(S, plants, off, *a):
        for k, v in keep.items():
            S[k] = S.get(k, []) + v
        P = [dict(q, at=[q["at"][0] + off[0], q["at"][1] + off[1]]) for q in O["plants"]]
        write(S, P, off, *a)
    C.write_site = both
    c, s, place = math.cos(-turn), math.sin(-turn), C.Ifc.place
    unit = 0.001                                             # Archicad writes mm; checked below

    def turned(self, k):
        if k not in self.pl:
            a = self.a(k)
            m = place(self, k) if C.refs(a[0]) else C.mul(((c, -s, 0, (-c * x + s * y) / unit), (s, c, 0, (-s * x - c * y) / unit), (0, 0, 1, -z / unit)), self.ax(C.refs(a[1])[0]))
            self.pl[k] = m
        return self.pl[k]
    src = os.path.join(IFC, key + "_near.ifc")
    if ".MILLI." not in open(src, encoding="latin1").read(3000000):
        raise SystemExit("STOP: the site IFC is not in mm")
    C.Ifc.place, C.SITE_L = turned, re.compile("")
    p = src[:-4] + ".water.json"
    J = json.load(open(p, encoding="utf-8"))
    if not J.get("turned"):
        base = {f["index"]: f["level"] for f in J["stories"]} if J["stories"] and "index" in J["stories"][0] else {}
        print("site file storeys: %s" % (base or J["stories"][:3]))
        for w in J["water"]:
            w["pts"] = [[c * (a - x) - s * (b - y), s * (a - x) + c * (b - y), h] for a, b, h in w["pts"]]
            w["level"] -= z
        J["turned"] = 1
        json.dump(J, open(p, "w", encoding="utf-8"), ensure_ascii=False)
    C.convert(src, dst, True)
    A, B, p = json.load(open(os.path.join(IFC, old + "_ground.json"), encoding="utf-8")), json.load(open(dst[:-4] + "_ground.json", encoding="utf-8")), dst[:-4] + "_site.json"
    D, moved, dz = json.load(open(p, encoding="utf-8")), 0, []
    for q in D["plants"]:
        h0, h1 = height(A, *q["at"]), height(B, *q["at"])
        if h0 is None or h1 is None:
            continue
        dz.append(h1 - h0)
        if 0.02 < abs(h1 - h0) < 1.5:
            q["z"], moved = q["z"] + h1 - h0, moved + 1
    json.dump(D, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    dz.sort()
    print("plants %d, moved with the ground %d; ground at the plants new - old: median %.3f m%s" % (len(D["plants"]), moved, dz[len(dz) // 2] if dz else 0, "" if dz and abs(dz[len(dz) // 2]) < 0.05 else "  FLAG frame or height differs"))
    n = same = 0
    lows = []
    for i in range(0, A["n"], 4):
        for j in range(0, A["n"], 4):
            h0, h1 = A["z"][i][j], B["z"][i][j] if i < B["n"] and j < B["n"] else -999
            if h0 > -900 and h1 > -900:
                n += 1
                same += abs(h1 - h0) < 0.03
                if h1 - h0 < -0.03:
                    lows.append(h1 - h0)
    print("ground, 2 m steps: %d places in both, %d within 3 cm, %d lower (deepest %.2f m)%s" % (n, same, len(lows), min(lows or [0]), "" if n and same / n > 0.8 else "  FLAG under 80 % the same: check the place"))


if __name__ == "__main__":
    if sys.argv[1] == "export":
        export(int(sys.argv[2]), sys.argv[3], sys.argv[4], *map(float, sys.argv[5:8]))
    else:
        join(sys.argv[2], sys.argv[3], *map(float, sys.argv[4:8]))
