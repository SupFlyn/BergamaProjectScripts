# -*- coding: utf-8 -*-
"""Bergama heritage buildings as detailed Archicad 30 files, one .pln per building, v1 (29 Dec 2026). Tapir 3.

Aras 29 Dec 2026: "yes do it please also maybe detail the kizil avlu further we have any extra information".
Walls, piers, slabs, roofs, domes, vaults = Archicad's own elements with real openings; grilles, cornices, portals, minaret tops =
library objects. Archicad = survey - (30300, 31800), rotation 0, heights absolute (metres above sea level), story "Floor" at the floor.

Run:   py -3 bergama_heritage_native_v1.py PORT --build ULU --expect Heritage_Ulu_Cami [--dry]
       The open project's name must hold --expect. A second run deletes what the first one made (IDs that start with the building's key).
       Not saved: check, then save.
Beside it: bergama_heritage_v6d.py (drawing tools), bergama_heritage_buildings_v1.py (sizes and sources). Surface pictures are painted into heritage_pictures\\
"""
import json, math, os, random, struct, sys, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bergama_heritage_v6d as H

OFF = H.OFF
PEN = 61
LAYERS = {"shell": "Heritage - Walls and piers", "roof": "Heritage - Roofs and domes", "detail": "Heritage - Details", "floor": "Heritage - Floors", "cut": "Heritage - Cutting planes (hidden)"}
GROUP = {"shell": 1}                                     # intersection group: 0 = Archicad joins no walls on that layer
SURF = dict(H.SURF)
SURF.update({"band": ("Heritage stone and brick bands", "B9956F"), "lead": ("Heritage lead", "8E9296"), "plain": ("Heritage inside plaster", "E4E0D6"),
             "rubble": ("Heritage rubble", "857A70"), "door": ("Heritage door", "5E4636"), "paving": ("Heritage paving", "9B948A")})
H.SURF.update(SURF)                                      # the drawing tools name surfaces through this table
PICS = {"stone": 6.0, "stone_d": 6.0, "trim": 6.0, "yellow": 6.0, "brick": 6.0, "sand": 6.0, "bridge": 6.0, "drum": 6.0, "band": 6.0, "tile": 4.0, "rubble": 6.0}   # picture width in m
PRIO = {"tile": 900, "lead": 900}


def xy(p):
    return dict(x=round(p[0] - OFF[0], 4), y=round(p[1] - OFF[1], 4))


class Model(object):
    """what a building is made of; survey metres in plan, z over the building's own floor"""
    def __init__(self, key, name, floor, stories=((0.0, "Floor"),)):
        self.key, self.name, self.floor, self.stories = key, name, floor, list(stories)
        self.items, self.notes = [], []

    def add(self, kind, id, **k):
        self.items.append(dict(k, kind=kind, id="%s-%s" % (self.key, id)))

    def wall(self, id, p, q, z0, z1, t, mat, ops=(), inside=None, trim=False, top=None):
        """outer face on p -> q (counter-clockwise ring), body t inward; ops = outlines (a along p -> q, z); top = outline after the roof trim (preview)"""
        self.add("wall", id, p=p, q=q, z0=z0, z1=z1, t=t, mat=mat, ops=list(ops), inside=inside, trim=trim, top=top)

    def slab(self, id, poly, ztop, t, mat, holes=(), layer="floor"):
        self.add("slab", id, poly=list(poly), ztop=ztop, t=t, mat=mat, holes=[list(h) for h in holes], layer=layer)

    def column(self, id, c, z0, z1, w, d, ang, mat):
        self.add("column", id, c=c, z0=z0, z1=z1, w=w, d=d, ang=ang, mat=mat)

    def prism(self, id, poly, z0, z1, mat, layer="shell"):
        """upright solid with any outline: a slab as high as it is"""
        self.slab(id, poly, z1, z1 - z0, mat, (), layer)

    def roof(self, id, poly, piv, level, ang, t, mat, holes=(), cut=None):
        """one plane: level = underside at the pivot line, rises to the left of it; cut = the outline without its notches, when a notch
        reaches over a wall: Archicad takes away the full height of a wall part that is not under the trimming roof"""
        self.add("roof", id, poly=list(poly), piv=piv, level=level, ang=ang, t=t, mat=mat, holes=[list(h) for h in holes], cut=cut)

    def dome(self, id, c, z0, r, h, t, mat, seg=36, inside="plain"):
        """outer face: cap of radius r at z0, h high; t thick inward; inside = surface of the inner face"""
        self.add("dome", id, c=c, z0=z0, r=r, h=h, t=t, mat=mat, seg=seg, inside=inside)

    def vault(self, id, a, b, half, z0, rise, t, mat):
        """barrel along a -> b: inner face, half width, springing z0"""
        self.add("vault", id, a=a, b=b, half=half, z0=z0, rise=rise, t=t, mat=mat)

    def bridge(self, id, a, u, w, prof, mat, holes=()):
        """solid with a drawn side view: prof (s along u from a, z), w = width to the left of u"""
        self.add("bridge", id, a=a, u=u, w=w, prof=list(prof), holes=[list(h) for h in holes], mat=mat)

    def part(self, id, g, lines=(), layer="detail"):
        """library object from the drawing tools (H.G); lines = plan symbol, survey points"""
        self.add("part", id, g=g, lines=list(lines), layer=layer)


def cap(r, h, n=14):
    """dome profile (radius, height) from the rim to the crown"""
    R = (r * r + h * h) / (2.0 * h)
    a0 = math.asin(min(1.0, r / R)) if h <= r else math.pi - math.asin(min(1.0, r / R))
    return [(R * math.sin(a0 * (1 - i / float(n))), h - R + R * math.cos(a0 * (1 - i / float(n)))) for i in range(n + 1)]


def clean(poly):
    out = []
    for p in poly:
        if not out or math.dist(p, out[-1]) > 0.004:
            out.append((p[0], p[1]))
    if len(out) > 1 and math.dist(out[0], out[-1]) < 0.004:
        out.pop()
    return out


def picture(k, path, px=1024):
    """surface picture: coursed stone from the v6d painter; stone and brick bands and roof tiles drawn here (course sizes ASSUMED from the photos)"""
    if k not in ("band", "tile"):
        H.PICT.setdefault(k, ("wall", 0.30, 0.45))
        H._picture(k, path, px)
        return
    rnd, raw, m = random.Random(k), bytearray(), PICS[k] / px
    rgb = lambda h: [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    st, br, jo, ti = rgb("C4A77F"), rgb("96705A"), rgb("B9B0A2"), rgb("A8593F")
    tone = [[rnd.gauss(1, 0.07) for _ in range(40)] for _ in range(80)]
    for y in range(px):
        raw.append(0)
        v = y * m
        for x in range(px):
            u = x * m
            if k == "band":                                                                  # one course of stone, three of brick, 0.5 m together
                r, w = int(v / 0.5), v % 0.5
                if w < 0.26:
                    n, a = r, (u + (r % 2) * 0.3) % 0.6
                    c = jo if w < 0.012 or a < 0.012 else [q * tone[n % 80][int((u + (r % 2) * 0.3) / 0.6) % 10] for q in st]
                else:
                    b = int((w - 0.26) / 0.08)
                    a = (u + (b % 2) * 0.15) % 0.3
                    c = jo if (w - 0.26) % 0.08 < 0.018 or a < 0.012 else [q * tone[(3 * r + b) % 80][int((u + (b % 2) * 0.15) / 0.3) % 20] for q in br]
            else:                                                                            # round tiles: ribs 0.2 m, rows 0.4 m
                r, a = int(v / 0.4), (u % 0.2) / 0.2
                f = 0.62 + 0.5 * math.sin(math.pi * a) - (0.22 if v % 0.4 < 0.03 else 0)
                c = [q * f * tone[r % 80][int(u / 0.2) % 20] for q in ti]
            j = rnd.uniform(0.96, 1.04)
            raw += bytes(max(0, min(255, int(q * j))) for q in c)
    ck = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    with open(path, "wb") as fh:
        fh.write(b"\x89PNG\r\n\x1a\n" + ck(b"IHDR", struct.pack(">IIBBBBB", px, px, 8, 2, 0, 0, 0)) + ck(b"IDAT", zlib.compress(bytes(raw), 6)) + ck(b"IEND", b""))


# ---------------------------------------------------------------- Archicad
class Build(object):
    def __init__(self, ac, m):
        self.ac, self.m, self.flags, self.made = ac, m, 0, {}

    def flag(self, s):
        self.flags += 1
        print("FLAG " + s)

    def attrs(self, kind):
        out = {}
        for a in self.ac.t("GetAttributesByType", {"attributeType": kind}).get("attributes") or []:
            a = a.get("attribute", a)
            out[a.get("name")] = a
        return out

    def hide(self, on):
        if LAYERS["cut"] in self.attrs("Layer"):
            self.ac.t("CreateLayers", {"overwriteExisting": True, "layerDataArray": [dict(name=LAYERS["cut"], isHidden=on, isLocked=False)]})

    def layer(self, guids, index):
        r = self.ac.t("SetDetailsOfElements", {"elementsWithDetails": [dict(elementId=dict(guid=g), details=dict(layerIndex=index)) for g in guids]})
        for g, e in zip(guids, r.get("executionResults") or []):
            if not e.get("success"):
                self.flag("layer of %s not set: %s" % (g, json.dumps(e)[:250]))

    def prepare(self):
        ac, m = self.ac, self.m
        self.hide(False)                                  # elements on a hidden layer cannot be deleted
        old = [e for e in ac.t("GetAllElements").get("elements") or []]
        if old:
            det = ac.t("GetDetailsOfElements", {"elements": old}).get("detailsOfElements") or []
            mine = [e for e, d in zip(old, det) if str(d.get("id") or "").startswith(m.key + "-") or d.get("type") == "Opening"]
            if mine:
                ac.t("DeleteElements", {"elements": mine})
            print("in the file before: %d elements, %d of them ours, deleted" % (len(old), len(mine)))
        want = [("Sea level", 0.0)] + [(n, round(m.floor + z, 3)) for z, n in m.stories]
        have = sorted(ac.t("GetStories").get("stories") or [], key=lambda s: s.get("index", 0))
        if [(s.get("name"), round(s.get("level", -1), 3)) for s in have] != want:
            for i in range(1, len(want) + 1):                # one more story per call: Archicad moves no story over the one above it
                ac.t("SetStories", {"stories": [dict(name=n, level=z, dispOnSections=True) for n, z in want[:i]]})
            have = sorted(ac.t("GetStories").get("stories") or [], key=lambda s: s.get("index", 0))
        print("stories: " + ", ".join("%s %s %.2f" % (s.get("index"), s.get("name"), s.get("level", 0)) for s in have))
        if [round(s.get("level", -1), 3) for s in have] != [z for _, z in want]:
            self.flag("stories are not as wanted: %s" % want)
        self.st = {i: s["index"] for i, s in enumerate(have)}
        story = [n for n in self.items_of("ProjectMap") if n.get("type") == "StoryItem"]
        pick = [n for n in story if "Floor" in str(n.get("name"))] or story
        ac.t("ChangeWindow", {"navigatorItemId": pick[0]["navigatorItemId"]})
        rgb = lambda h: dict(red=int(h[0:2], 16) / 255.0, green=int(h[2:4], 16) / 255.0, blue=int(h[4:6], 16) / 255.0)
        files, data = [], []
        for k, (n, h) in SURF.items():
            d = dict(name=n, materialType="Matte", ambientReflection=70, diffuseReflection=80, specularReflection=5, transparency=0, shine=5,
                     transparencyAttenuation=0, emissionAttenuation=0, surfaceColor=rgb(h), specularColor=rgb("FFFFFF"), emissionColor=rgb("000000"))
            f = os.path.join(HERE, "heritage_pictures", "BGA_heritage_%s.png" % k)
            if k in PICS and not os.path.isfile(f):
                os.makedirs(os.path.dirname(f), exist_ok=True)
                picture(k, f)
            if k in PICS:
                files.append(dict(inputPath=f, outputPath="BGA/BGA_heritage_%s.png" % k, type="Pict"))
                d["texture"] = dict(name="BGA_heritage_%s" % k, xSize=PICS[k], ySize=PICS[k], rotationAngle=0.0)
            data.append(d)
        ac.t("AddFilesToEmbeddedLibrary", {"files": files, "overwriteExisting": True})
        ac.t("CreateSurfaces", {"overwriteExisting": True, "surfaceDataArray": data})
        surf = self.attrs("Surface")
        fills = self.attrs("Fill")
        solid = next((fills[n]["index"] for n in ("Foreground", "Solid Fill", "Solid", "100 %", "100%") if n in fills), None)
        if solid is None:
            self.flag("no solid fill found among %s" % list(fills)[:12])
        used = sorted({i["mat"] for i in m.items if i.get("mat")})
        ac.t("CreateBuildingMaterials", {"overwriteExisting": True, "buildingMaterialDataArray": [
            dict(dict(name=SURF[k][0], id="BGA-" + k, connPriority=PRIO.get(k, 700), cutFillPen=PEN, cutFillBackgroundPen=PEN, cutSurfaceIndex=surf[SURF[k][0]]["index"]),
                 **({} if solid is None else {"cutFillIndex": solid})) for k in used]})
        bm = self.attrs("BuildingMaterial")
        self.bm = {k: dict(guid=bm[SURF[k][0]]["attributeId"]["guid"]) for k in used}
        self.sf = {k: dict(guid=surf[n]["attributeId"]["guid"]) for k, (n, _) in SURF.items()}
        ac.t("CreateLayers", {"overwriteExisting": True, "layerDataArray": [dict(name=n, isHidden=False, isLocked=False, intersectionGroupNr=GROUP.get(k, 0)) for k, n in LAYERS.items()]})
        lay = self.attrs("Layer")
        self.ly = {k: lay[n]["index"] for k, n in LAYERS.items()}

    def items_of(self, tree):
        t = self.ac.raw("API.GetNavigatorItemTree", {"navigatorTreeId": {"type": tree}})
        out = []

        def walk(n):
            n = n.get("navigatorItem", n)
            out.append(n)
            for c in n.get("children") or []:
                walk(c)
        walk(t["navigatorTree"]["rootItem"])
        return out

    def home(self, z):
        """story index and height over it, for a piece that stands at z over the floor"""
        k = max([i for i, (l, _) in enumerate(self.m.stories) if l <= z + 1e-6] or [0])
        return self.st[k + 1], round(z - self.m.stories[k][0], 4)

    def create(self, cmd, field, pairs):
        """pairs = [(item, data)]; remembers the guid of every item"""
        for i in range(0, len(pairs), 40):
            pk = pairs[i:i + 40]
            r = self.ac.t(cmd, {field: [d for _, d in pk]})
            for (it, _), e in zip(pk, r.get("elements") or []):
                if isinstance(e, dict) and "elementId" in e:
                    self.made[it["id"]] = e["elementId"]["guid"]
                else:
                    self.flag("%s %s not made: %s" % (cmd, it["id"], json.dumps(e)[:300]))

    def run(self):
        m, F = self.m, self.m.floor
        self.prepare()
        by = lambda k: [i for i in m.items if i["kind"] == k]
        L = self.ly
        # walls: Outside line, body on the left of p -> q = flipped
        w = []
        for i in by("wall"):
            s, dz = self.home(i["z0"])
            d = dict(id=i["id"], layerIndex=L["shell"], begCoordinate=xy(i["p"]), endCoordinate=xy(i["q"]), floorIndex=s, zCoordinate=dz, height=round(i["z1"] - i["z0"], 4),
                     thickness=i["t"], structureType="Basic", geometryType="Straight", profileType="Normal", referenceLineLocation="Outside", offset=0.0, flipped=True,
                     buildingMaterialId=self.bm[i["mat"]])
            if i["inside"]:
                d["oppositeMaterial"] = dict(overridden=True, attributeId=self.sf[i["inside"]])
                d["materialsChained"] = False
            w.append((i, d))
        self.create("CreateWalls", "wallsData", w)
        self.check_walls(by("wall"))
        sl = []
        for i in by("slab"):
            s, _ = self.home(i["ztop"] - i["t"])
            sl.append((i, dict(id=i["id"], layerIndex=L[i["layer"]], level=round(F + i["ztop"], 4), floorIndex=s, thickness=round(i["t"], 4), structureType="Basic", buildingMaterialId=self.bm[i["mat"]],
                               referencePlaneLocation="Top", polygonCoordinates=[xy(p) for p in clean(i["poly"])],
                               holes=[dict(polygonCoordinates=[xy(p) for p in clean(h)]) for h in i["holes"]])))
        self.create("CreateSlabs", "slabsData", sl)
        co = []
        for i in by("column"):
            s, dz = self.home(i["z0"])
            c = xy(i["c"])
            co.append((i, dict(id=i["id"], layerIndex=L["shell"], coordinates=dict(x=c["x"], y=c["y"], z=round(F + i["z0"], 4)), height=round(i["z1"] - i["z0"], 4), width=i["w"], depth=i["d"],
                               isWidthAndHeightLinked=False, circleBased=False, axisRotationAngle=i["ang"], coreAnchor="Center", slantAngle=0.0, isSlanted=False, buildingMaterialId=self.bm[i["mat"]])))
        self.create("CreateColumns", "columnsData", co)
        ro = []
        for i in by("roof"):
            s, _ = self.home(max(0.0, i["level"]))
            ro.append((i, dict(id=i["id"], layerIndex=L["roof"], level=round(F + i["level"], 4), floorIndex=s, thickness=i["t"], structureType="Basic", buildingMaterialId=self.bm[i["mat"]],
                               polygonCoordinates=[xy(p) for p in clean(i["poly"])], holes=[dict(polygonCoordinates=[xy(p) for p in clean(h)]) for h in i["holes"]],
                               pivotLine=dict(begCoordinate=xy(i["piv"][0]), endCoordinate=xy(i["piv"][1])), angle=i["ang"])))
        cu = [(dict(i, id=i["id"] + "-CUT"), dict(d, id=i["id"] + "-CUT", layerIndex=L["cut"], polygonCoordinates=[xy(p) for p in clean(i["cut"])], holes=[])) for i, d in ro if i["cut"]]
        if ro:
            self.create("CreateRoofs", "roofsData", ro + cu)
        sh = []
        for i in by("dome"):
            s, _ = self.home(max(0.0, i["z0"]))
            c = xy(i["c"])
            pr = cap(i["r"], i["h"])[:-1] + [(0.0, i["h"])]
            sh.append((i, dict(id=i["id"], shellClass="Revolved", floorIndex=s, thickness=i["t"], isFlipped=True, structureType="Basic", buildingMaterialId=self.bm[i["mat"]],
                               basePlane=dict(origin=dict(x=c["x"], y=c["y"], z=round(F + i["z0"], 4))),       # measured in Archicad 30: profile x = height, y = radius; flipped = thickness inward
                               profile=dict(coordinates=[dict(x=round(b, 4), y=round(a, 4)) for a, b in pr], closed=False), segmentsByCircle=i["seg"])))
        for i in by("vault"):
            s, _ = self.home(max(0.0, i["z0"]))
            a, b = xy(i["a"]), xy(i["b"])
            pr = [(-x, z) for x, z in cap(i["half"], i["rise"], 8)] + [(x, z) for x, z in cap(i["half"], i["rise"], 8)][::-1][1:]
            sh.append((i, dict(id=i["id"], shellClass="Extruded", floorIndex=s, thickness=i["t"], isFlipped=False, structureType="Basic", buildingMaterialId=self.bm[i["mat"]],
                               basePlane=dict(origin=dict(x=a["x"], y=a["y"], z=round(F + i["z0"], 4))), extrusionVector=dict(x=round(b["x"] - a["x"], 4), y=round(b["y"] - a["y"], 4), z=0.0),
                               profile=dict(coordinates=[dict(x=round(x, 4), y=round(z, 4)) for x, z in pr], closed=False))))
        if sh:
            self.create("CreateShells", "shellsData", sh)
            self.layer([self.made[i["id"]] for i, _ in sh if i["id"] in self.made], L["roof"])         # CreateShells takes no layer
            self.check_shells(by("dome") + by("vault"))
            face = [(i, dict(elementId=dict(guid=self.made[i["id"]]), topMaterial=dict(overridden=True, attributeId=self.sf[i["inside"]]), materialsChained=False)) for i in by("dome") if i["inside"] and i["id"] in self.made]
            for (i, _), e in zip(face, self.ac.t("ModifyShells", {"shellsWithDetails": [f for _, f in face]}).get("executionResults") or [] if face else []):
                if not e.get("success"):
                    self.flag("%s keeps its outer surface inside: %s" % (i["id"], json.dumps(e)[:250]))
        self.bridges(by("bridge"))
        self.openings(by("wall"))
        tr = [self.made[i["id"]] for i in by("wall") if i["trim"] and i["id"] in self.made]
        rf = [self.made[k] for k in (i["id"] + ("-CUT" if i["cut"] else "") for i in by("roof")) if k in self.made]
        if tr and rf:
            before = self.box(tr)
            self.ac.t("TrimElements", {"elements": [dict(elementId=dict(guid=g)) for g in rf + tr]})
            after = self.box(tr)
            for g, a, b in zip(tr, before, after):
                if a and b and a["zMax"] - b["zMax"] < 0.02:
                    self.flag("wall %s was not cut by the roof (top %.2f)" % (next(k for k, v in self.made.items() if v == g), b["zMax"]))
            print("walls cut under the roof: %d" % len(tr))
        self.hide(True)
        self.parts(by("part"))
        n = {}
        for i in m.items:
            n.setdefault(i["kind"], [0, 0])
            n[i["kind"]][0] += 1
            n[i["kind"]][1] += i["id"] in self.made
        print("made: " + ", ".join("%s %d of %d" % (k, b, a) for k, (a, b) in sorted(n.items())))
        bx = [b for b in self.box(list(self.made.values())) if b]
        print("whole model: " + "  ".join("%s %.2f..%.2f" % (k, min(b[k + "Min"] for b in bx), max(b[k + "Max"] for b in bx)) for k in "xyz"))
        print("FLAG lines: %d. Not saved: look at the model, then save" % self.flags)

    def box(self, guids):
        if not guids:
            return []
        r = self.ac.t("Get3DBoundingBoxes", {"elements": [dict(elementId=dict(guid=g)) for g in guids]})
        return [(b.get("boundingBox3D") if isinstance(b, dict) else None) for b in r.get("boundingBoxes3D") or []]

    def expect(self, it, pts, zs, tol=0.05):
        """compares the box of a made element with the wanted corners"""
        if it["id"] not in self.made:
            return None
        b = self.box([self.made[it["id"]]])[0]
        if not b:
            self.flag("%s has no 3D body" % it["id"])
            return None
        q = [xy(p) for p in pts]
        want = (min(p["x"] for p in q), max(p["x"] for p in q), min(p["y"] for p in q), max(p["y"] for p in q), self.m.floor + zs[0], self.m.floor + zs[1])
        got = tuple(b[k] for k in ("xMin", "xMax", "yMin", "yMax", "zMin", "zMax"))
        d = max(abs(a - c) for a, c in zip(want, got))
        return None if d <= tol else (d, want, got)

    def check_walls(self, its):
        bad = 0
        for i in its:
            L_ = math.dist(i["p"], i["q"])
            pts = [i["p"], i["q"], H.along(i["p"], i["q"], 0, i["t"]), H.along(i["p"], i["q"], L_, i["t"])]
            r = self.expect(i, pts, (i["z0"], i["z1"]), max(0.05, 0.02 + i["t"] * 1.1))         # corners are joined, so the ends may differ by a thickness
            if r:
                bad += 1
                self.flag("wall %s stands %.2f m off: wanted %s, got %s" % (i["id"], r[0], ["%.2f" % v for v in r[1]], ["%.2f" % v for v in r[2]]))
        print("walls at their place: %d of %d" % (len(its) - bad, len(its)))

    def check_shells(self, its):
        for i in its:
            if i["kind"] == "dome":
                c, r = i["c"], i["r"]
                pts, zs = [(c[0] - r, c[1] - r), (c[0] + r, c[1] + r)], (i["z0"] - i["t"] * (1 - 2 * i["h"] ** 2 / (r * r + i["h"] ** 2)), i["z0"] + i["h"])   # rim is square to the shell
            else:
                n = i["half"] + 0.0
                pts = [H.along(i["a"], i["b"], s, o) for s in (0, math.dist(i["a"], i["b"])) for o in (-n, n)]
                zs = (i["z0"], i["z0"] + i["rise"] + i["t"])
            r = self.expect(i, pts, zs, 0.10 if i["kind"] == "dome" else 0.35)
            if r and i["id"] in self.made:                                                     # thickness on the wrong side: turn it once
                self.ac.t("ModifyShells", {"shellsWithDetails": [dict(elementId=dict(guid=self.made[i["id"]]), isFlipped=True)]})
                r = self.expect(i, pts, zs, 0.10 if i["kind"] == "dome" else 0.35)
                if r:
                    self.flag("shell %s is %.2f m off: wanted %s, got %s" % (i["id"], r[0], ["%.2f" % v for v in r[1]], ["%.2f" % v for v in r[2]]))
        print("domes and vaults checked: %d" % len(its))

    def bridges(self, its):
        """side view as a profile, pushed through the width as a beam"""
        for i in its:
            u, F = i["u"], self.m.floor
            pts = clean(i["prof"])
            s0, s1 = min(p[0] for p in pts), max(p[0] for p in pts)
            z0, z1 = min(p[1] for p in pts), max(p[1] for p in pts)
            sm, zm = (s0 + s1) / 2, (z0 + z1) / 2
            nm = "BGA %s" % i["id"]
            # looking along the beam (to the left of u) the profile's x runs to the right = along u
            ring = lambda c: dict(polygonCoordinates=[dict(x=round(s - sm, 4), y=round(z - zm, 4)) for s, z in clean(c)])
            r = self.ac.t("CreateProfiles", {"overwriteExisting": True, "profileDataArray": [dict(name=nm, wallType=False, beamType=True, coluType=False, handrailType=False, otherGDLObjectType=False, replaceSkins=True,
                          newSkins=[dict(contours=[ring(pts)] + [ring(h) for h in i["holes"]], buildingMaterialId=dict(attributeId=self.bm[i["mat"]]), isCore=True)])]})
            a = (r.get("attributeIds") or [{}])[0]
            if "attributeId" not in a:
                self.flag("profile %s: %s" % (nm, json.dumps(a)[:300]))
                continue
            n = (-u[1], u[0])
            b = (i["a"][0] + u[0] * sm, i["a"][1] + u[1] * sm)
            e = (b[0] + n[0] * i["w"], b[1] + n[1] * i["w"])
            self.create("CreateBeams", "beamsData", [(i, dict(id=i["id"], layerIndex=self.ly["shell"], begCoordinate=xy(b), endCoordinate=xy(e), floorIndex=self.st[1], zCoordinate=round(F + zm, 4),
                        offset=0.0, slantAngle=0.0, isSlanted=False, arcAngle=0.0, profileAngle=0.0, anchorPoint="Center", profileId=a["attributeId"]))])
            c = lambda s, o: (i["a"][0] + u[0] * s + n[0] * o, i["a"][1] + u[1] * s + n[1] * o)
            r = self.expect(i, [c(s, o) for s in (s0, s1) for o in (0, i["w"])], (z0, z1), 0.06)
            if r:
                self.flag("%s is %.2f m off: wanted %s, got %s" % (i["id"], r[0], ["%.2f" % v for v in r[1]], ["%.2f" % v for v in r[2]]))

    def openings(self, walls):
        ac, F, todo = self.ac, self.m.floor, []
        for i in walls:
            if i["id"] not in self.made:
                continue
            for k, o in enumerate(i["ops"]):
                o = clean(o)
                a0, a1, z0, z1 = min(p[0] for p in o), max(p[0] for p in o), min(p[1] for p in o), max(p[1] for p in o)
                c = xy(H.along(i["p"], i["q"], (a0 + a1) / 2.0))
                todo.append((dict(id="%s-O%02d" % (i["id"], k + 1)), i, o, dict(parentElementId=dict(guid=self.made[i["id"]]), point=dict(x=c["x"], y=c["y"], z=round(F + z0, 4)),
                             extrusionParameters=dict(constraint="Aligned", limitType="Infinite", linkedStatus="NotLinked", shapeType="Rectangular", width=round(a1 - a0, 4), height=round(z1 - z0, 4), anchor="BottomCenter"))))
        if not todo:
            return
        r = ac.t("PlaceOpenings", {"openingsData": [t[3] for t in todo]}).get("elements") or []
        ok = []
        for t, e in zip(todo, r):
            if isinstance(e, dict) and "elementId" in e:
                ok.append((t, e["elementId"]["guid"]))
                self.made[t[0]["id"]] = e["elementId"]["guid"]
            else:
                self.flag("opening %s not made: %s" % (t[0]["id"], json.dumps(e)[:300]))
        mod = []
        for (n, i, o, d), g in ok:
            cx, z0 = (min(p[0] for p in o) + max(p[0] for p in o)) / 2.0, min(p[1] for p in o)
            mod.append(dict(elementId=dict(guid=g), polygon=[dict(x=round(p[0] - cx, 4), y=round(p[1] - z0, 4)) for p in o], extrusionParameters=dict(shapeType="Polygonal")))
        res = ac.t("SetOpeningDetails", {"openingsWithDetails": mod}).get("executionResults") or []
        for (t, g), e in zip(ok, res):
            if not e.get("success"):
                self.flag("opening %s keeps a rectangle: %s" % (t[0]["id"], json.dumps(e)[:250]))
        for turn in (0, 1):                               # read back; shift what is off once
            det = ac.t("GetOpeningDetails", {"elements": [dict(elementId=dict(guid=g)) for _, g in ok]}).get("openings") or []
            shift, worst = [], 0.0
            for (t, g), d in zip(ok, det):
                w = self.world(d)
                if not w:
                    self.flag("opening %s cannot be read: %s" % (t[0]["id"], json.dumps(d)[:200]))
                    continue
                i, o = t[1], t[2]
                want = [dict(xy(H.along(i["p"], i["q"], a)), z=F + z) for a, z in o]
                mid = lambda c, k: (min(p[k] for p in c) + max(p[k] for p in c)) / 2.0
                # along the wall and in height only: the depth of the plane does not matter
                L_ = math.dist(i["p"], i["q"])
                ux, uy = (i["q"][0] - i["p"][0]) / L_, (i["q"][1] - i["p"][1]) / L_
                da = (mid(want, "x") - mid(w, "x")) * ux + (mid(want, "y") - mid(w, "y")) * uy
                dz = mid(want, "z") - mid(w, "z")
                dh = abs((max(p["z"] for p in w) - min(p["z"] for p in w)) - (max(p["z"] for p in want) - min(p["z"] for p in want)))
                if max(abs(da), abs(dz)) > 0.005:
                    shift.append(dict(elementId=dict(guid=g), transformation=[1, 0, 0, da * ux, 0, 1, 0, da * uy, 0, 0, 1, dz]))
                worst = max(worst, abs(da), abs(dz), dh)
                if turn and max(abs(da), abs(dz), dh) > 0.02:
                    self.flag("opening %s is off by %.3f along, %.3f up, %.3f in height" % (t[0]["id"], da, dz, dh))
            if shift and not turn:
                ac.t("SetOpeningDetails", {"openingsWithDetails": shift})
                print("openings shifted to their place: %d" % len(shift))
            if not shift and not turn:
                break
        ac.t("SetDetailsOfElements", {"elementsWithDetails": [dict(elementId=dict(guid=g), details=dict(id=t[0]["id"], layerIndex=self.ly["shell"])) for t, g in ok]})
        print("openings: %d of %d, largest error %.3f m" % (len(ok), len(todo), worst))

    @staticmethod
    def world(d):
        g = (d or {}).get("geometry") or {}
        o, ax, ay, pl = g.get("anchorPoint"), g.get("xAxis"), g.get("yAxis"), g.get("polygon") or (d or {}).get("polygon")
        if isinstance(pl, dict):
            pl = pl.get("polygonCoordinates") or pl.get("coordinates")
        if not (o and ax and ay and pl):
            return None
        return [{k: o[k] + p["x"] * ax[k] + p["y"] * ay[k] for k in "xyz"} for p in pl]

    def parts(self, its):
        for i in its:
            g, name = i["g"], "BGA %s" % i["id"]
            ln = "".join("LINE2 %.3f, %.3f, %.3f, %.3f\n" % (a[0] - g.o[0], a[1] - g.o[1], b[0] - g.o[0], b[1] - g.o[1]) for a, b in i["lines"])
            r = self.ac.t("CreateLibraryParts", {"overwriteExisting": True, "libraryParts": [dict(name=name, parentName="Model Element", path="BGA/%s.gsm" % name, script3D=g.text(), script2D="HOTSPOT2 0, 0\n" + ln)]})
            e = (r.get("libraryParts") or [None])[0]
            if not isinstance(e, dict) or e.get("error"):
                self.flag("part %s not made: %s" % (name, json.dumps(e)[:300]))
                continue
            c = xy(g.o)
            r = self.ac.t("CreateObjects", {"objectsData": [dict(libraryPartName=name, coordinates=dict(x=c["x"], y=c["y"], z=self.m.floor), dimensions=dict(x=1.0, y=1.0, z=1.0), angle=0.0, pen=PEN)]})
            el = (r.get("elements") or [None])[0]
            if not isinstance(el, dict) or "elementId" not in el:
                self.flag("object %s not placed: %s" % (name, json.dumps(el)[:300]))
                continue
            self.made[i["id"]] = el["elementId"]["guid"]
            self.ac.t("SetDetailsOfElements", {"elementsWithDetails": [dict(elementId=el["elementId"], details=dict(id=i["id"], layerIndex=self.ly[i["layer"]], floorIndex=self.st[1]))]})
            b = self.box([self.made[i["id"]]])[0]
            if not b:
                self.flag("object %s has no 3D body" % name)


def main():
    import bergama_heritage_buildings_v1 as B
    port = next((int(a) for a in sys.argv[1:] if a.isdigit()), None)
    key, exp = H.arg("--build"), H.arg("--expect")
    if key not in B.BUILD:
        sys.exit("--build one of " + ", ".join(B.BUILD))
    m = B.BUILD[key]()
    print("%s: %d pieces, floor %.2f m" % (m.name, len(m.items), m.floor))
    for n in m.notes:
        print("  " + n)
    if "--dry" in sys.argv:
        return
    if not port or not exp:
        sys.exit("give the port and --expect PROJECTNAME")
    ac = H.AC(port)
    nm = str(ac.t("GetProjectInfo").get("projectName") or "")
    if exp.lower() not in nm.lower():
        sys.exit("STOP: port %d has '%s' open, not '%s'" % (port, nm, exp))
    Build(ac, m).run()


if __name__ == "__main__":
    main()
