# -*- coding: utf-8 -*-
"""Bergama: Archicad IFC (IFC2X3, "Exact Geometry" translator = closed faceted solids, openings cut) -> GLB for Unreal.  v7, 26 Dec 2026

v7: node name = CLASS@Archicad layer__surface. Options after "glb in out": off=X,Y (fixed offset in metres), far=M (stray limit), nopave (draw no
paving strip of its own around the building; the site file brings the ground).
v6: the file is read piece by piece from its text (same results, far less memory).
v5: autumn water level instead of summer: the pictures' sun stands on 15 November; at the summer level the river bed lay bare.

v4: no upright closing face inside the building footprint above the floor (a 0.3 m face along a leftover sliver of the paving ran through Begum's
hall as a dark diagonal band); slivers thinner than SLIVER left by the cut are dropped. Edges along the outline and outside are closed as before.

Why: an FBX grouped by surface mixes people, furniture and building in one mesh. Here every mesh is one element class +
one surface, so the render script can treat glass, walls, roofs, furniture on their own, and people are left out by
their library part name (read from Archicad through Tapir).

  1. export: python bergama_ifc_to_glb_v4.py export PORT PROJECTNAME out.ifc     (own Archicad; checks projectName)
             writes out.ifc and out.names.json ({element GUID: library part name})
  2. convert: python bergama_ifc_to_glb_v4.py glb in.ifc out.glb                 (reads in.names.json beside it)
Mesh / node name: CLASS__surface (e.g. WINDOW__Cam - Saydam Net); material name: the surface name, or for the layers of
composite walls / slabs the building material name. Coordinates: model metres minus the whole-metre offset in the log.
v3: loose furniture (STAND) goes into its own meshes FURN-<library name>__<surface> and every piece is listed in <key>.rooms.json "furniture"
(library name, centre, size, turn, side of the backrest), so Unreal can hide it and set detailed stand-ins at the same places;
house plants are listed the same way (still not drawn); the paving lies flush with the wall foot (2 cm lower in v2 = dark line)
and has a kerb of its own (SITE__Kerb).
v3: files with their site (node context): everything on the layers "Proposal - ", "Context - ", "Canopies - " goes to <key>_site.glb
(same coordinates): terrain, paths, river bed, canopies, boulders, street furniture, neighbours as SITE-<group>-<class>__<surface>; of the
four water levels only one season (SEASON); trees, shrubs and reeds are listed in <key>_site.json "plants" (place, height), not drawn.
Hidden operator layers are left out. "glb in out site" converts only the site part (the building comes from its own file).
v2: the paved strip has a straight, faceted outline (project form rule: no curves away from the water).
Only facts from the file: nothing is invented; whatever cannot be read is counted and printed as FLAG.
"""
import array, bisect, collections, json, math, os, re, struct, sys, time, urllib.request

PEOPLE = re.compile(r"\b(kadın|adam|people|person|human|insan|çocuk|child|woman|man|men|women|figure)\b", re.I)
PLANT = re.compile(r"saksı|çiçe|ağaç|\btree|plant(?!er)|bitki|shrub", re.I)
STAND = re.compile(r"chair|sandalye|stool|tabure|armchair|koltuk|sofa|kanepe|ottoman|table|masa|sehpa|bean bag", re.I)   # v3: loose furniture that may get a stand-in
SITE_L = re.compile(r"^(Proposal|Context|Canopies) - ", re.I)
SEASON = "autumn"                                        # v5: the look "soft" stands on 15 November (summer = 28 August, look "day")
SITE_M = 450.0                                           # site faces further than this from the building are left out
FAR_M = 150.0                                            # a solid further than this from the median is a stray, left out
SLIVER = 0.003                                           # v4: m, mean width; thinner leftovers of a cut are no ground
SKIP = ("IFCSPACE", "IFCOPENINGELEMENT", "IFCSITE", "IFCGRID", "IFCANNOTATION", "IFCVIRTUALELEMENT")
CREASE = math.cos(math.radians(32.0))      # faces meeting flatter than this share a smooth normal (round columns, chairs)


def tapir(port, c, p=None, to=1800):
    b = json.dumps({"command": "API.ExecuteAddOnCommand", "parameters": {
        "addOnCommandId": {"commandNamespace": "TapirCommand", "commandName": c}, "addOnCommandParameters": p or {}}}).encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "http://127.0.0.1:%d" % port, b, {"Content-Type": "application/json"}), timeout=to).read())
    if not r.get("succeeded"):
        raise RuntimeError("%s: %s" % (c, str(r)[:300]))
    return r["result"]["addOnCommandResponse"]


def export(port, want, out):
    pn = tapir(port, "GetProjectInfo").get("projectName")
    if pn != want:
        raise SystemExit("STOP: port %d holds %s, not %s" % (port, pn, want))
    names = {}
    for t in ("Object", "Lamp", "Door", "Window"):
        el = tapir(port, "GetElementsByType", {"elementType": t}).get("elements", [])
        if not el:
            continue
        for e, d in zip(el, tapir(port, "GetDetailsOfElements", {"elements": el})["detailsOfElements"]):
            names[e["elementId"]["guid"].upper()] = ((d.get("details") or {}).get("libPart") or {}).get("name") or ""
    json.dump(names, open(out[:-4] + ".names.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    el = tapir(port, "GetElementsByType", {"elementType": "Mesh"}).get("elements", [])      # v3: the water levels, to tell the seasons apart
    ln = {a["index"]: a["name"] for a in tapir(port, "GetAttributesByType", {"attributeType": "Layer"})["attributes"]}
    W = []
    for i in range(0, len(el), 100):
        for d in tapir(port, "GetDetailsOfElements", {"elements": el[i:i + 100]})["detailsOfElements"]:
            L, q = ln.get(d.get("layerIndex")) or "", d.get("details") or {}
            if re.search(r"water - \d", L, re.I) and "polygonCoordinates" in q:
                p = q["polygonCoordinates"] + [c for k in ("holes", "sublines") for h in q.get(k, []) for c in (h.get("polygonCoordinates") or h.get("coordinates") or [])]
                W.append({"layer": L, "id": d.get("id"), "level": q["level"], "floor": q.get("floorIndex", 0), "pts": [[c["x"], c["y"], c.get("z", 0.0)] for c in p]})
    st = tapir(port, "GetStories").get("stories", [])
    json.dump({"water": W, "stories": st, "meshes": len(el)}, open(out[:-4] + ".water.json", "w", encoding="utf-8"), ensure_ascii=False)
    print("meshes %d, water levels %s" % (len(el), [(w["layer"], len(w["pts"])) for w in W]))
    trs = [t["name"] for t in tapir(port, "GetIFCExportTranslators")["translators"]]
    tr = next((t for t in trs if "exact" in t.lower()), None)
    if not tr:
        raise SystemExit("STOP: no Exact Geometry translator in %s" % trs)
    r = tapir(port, "IFCFileOperation", {"method": "save", "ifcFilePath": os.path.abspath(out), "fileType": "ifc", "translatorName": tr,
                                         "elementsToExport": "EntireProject"})
    print("export %s: %s, %d named objects" % (tr, r, len(names)))


# ---- IFC reading
class Lines:
    """v6: {number: (type, arguments)} read from the text when asked for; only number and position are held; order = order in the file"""
    RX = re.compile(r"#(\d+)\s*=\s*(IFC\w+)\s*\(((?:'(?:[^']|'')*'|[^';])*)\)\s*;")

    def __init__(self, fp):
        import numpy as np
        d = open(fp, encoding="latin1").read()
        self.d = d[d.index("DATA;"):]
        n, p = array.array("q"), array.array("q")
        for m in self.RX.finditer(self.d):
            n.append(int(m[1]))
            p.append(m.start())
        n, p = np.frombuffer(n, "int64"), np.frombuffer(p, "int64")
        o = np.argsort(n, kind="stable")
        self.n, self.p = array.array("q", n[o].tobytes()), array.array("q", p[o].tobytes())

    def get(self, k, other=None):
        i = bisect.bisect_right(self.n, k) - 1               # the last one of a number, as in a dict
        if i < 0 or self.n[i] != k:
            return other
        m = self.RX.match(self.d, self.p[i])
        return m[2], m[3]

    def __getitem__(self, k):
        v = self.get(k)
        if v is None:
            raise KeyError(k)
        return v

    def __contains__(self, k):
        return self.get(k) is not None

    def items(self):
        for m in self.RX.finditer(self.d):
            yield int(m[1]), (m[2], m[3])

    def values(self):
        for _, v in self.items():
            yield v


GEO = ("IFCCARTESIANPOINT", "IFCPOLYLOOP", "IFCFACE", "IFCFACEOUTERBOUND", "IFCFACEBOUND")      # v6: millions of lines, not kept once read


def load(fp):
    return Lines(fp)


def split(s):
    out, dep, a, q = [], 0, 0, False
    for i, ch in enumerate(s):
        if ch == "'":
            q = not q
        elif q:
            continue
        elif ch == "(":
            dep += 1
        elif ch == ")":
            dep -= 1
        elif ch == "," and dep == 0:
            out.append(s[a:i].strip())
            a = i + 1
    out.append(s[a:].strip())
    return out


def refs(s):
    return [int(x) for x in re.findall(r"#(\d+)", s)]


def nums(s):
    return [float(x) for x in re.findall(r"[-+]?\d*\.?\d+(?:[Ee][-+]?\d+)?|[-+]?\d+\.", s)]


def txt(s):
    s = s.strip("'").replace("''", "'")
    s = re.sub(r"\\X2\\([0-9A-F]+)\\X0\\", lambda m: bytes.fromhex(m[1]).decode("utf-16-be"), s)
    s = re.sub(r"\\X\\([0-9A-F]{2})", lambda m: bytes.fromhex(m[1]).decode("latin1"), s)
    return re.sub(r"\\S\\(.)", lambda m: chr(ord(m[1]) + 128), s)


G64 = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_$"


def guid(g):
    n = 0
    for ch in g:
        n = n * 64 + G64.index(ch)
    h = "%032X" % (n & ((1 << 128) - 1))
    return "-".join((h[:8], h[8:12], h[12:16], h[16:20], h[20:]))


I4 = ((1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0))


def mul(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) + (a[i][3] if j == 3 else 0) for j in range(4))
                 for i in range(3))


def app(m, p):
    return tuple(m[i][0] * p[0] + m[i][1] * p[1] + m[i][2] * p[2] + m[i][3] for i in range(3))


def unit(v):
    l = math.sqrt(sum(q * q for q in v)) or 1.0
    return tuple(q / l for q in v)


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


class Ifc:
    def __init__(self, fp):
        self.E = load(fp)
        self.A = {}
        self.pl = {}
        self.bad = collections.Counter()

    def a(self, k):
        if k not in self.A:
            t, s = self.E[k]
            if t in GEO:
                return split(s)
            self.A[k] = split(s)
        return self.A[k]

    def pt(self, k):
        v = nums(self.a(k)[0])
        return tuple(v + [0.0] * (3 - len(v)))

    def ax(self, k):
        a = self.a(k)
        o = self.pt(refs(a[0])[0])
        z = unit(self.pt(refs(a[1])[0])) if len(a) > 1 and refs(a[1]) else (0.0, 0.0, 1.0)
        x = self.pt(refs(a[2])[0]) if len(a) > 2 and refs(a[2]) else (1.0, 0.0, 0.0)
        d = sum(p * q for p, q in zip(x, z))
        x = unit(tuple(p - d * q for p, q in zip(x, z)))
        y = cross(z, x)
        return tuple((x[i], y[i], z[i], o[i]) for i in range(3))

    def place(self, k):
        if k not in self.pl:
            a = self.a(k)
            m = self.ax(refs(a[1])[0])
            self.pl[k] = mul(self.place(refs(a[0])[0]), m) if refs(a[0]) else m
        return self.pl[k]

    def op(self, k):                                     # IfcCartesianTransformationOperator3D
        a = self.a(k)
        g = lambda i, d: self.pt(refs(a[i])[0]) if refs(a[i]) else d
        x, y, o = unit(g(0, (1., 0., 0.))), unit(g(1, (0., 1., 0.))), g(2, (0., 0., 0.))
        s = nums(a[3])[0] if a[3] != "$" else 1.0
        z = unit(g(4, cross(x, y)))
        return tuple((x[i] * s, y[i] * s, z[i] * s, o[i]) for i in range(3))

    def items(self, rep, m):
        for r in refs(self.a(rep)[3]):
            if self.E[r][0] == "IFCMAPPEDITEM":
                a = self.a(r)
                rm = self.a(refs(a[0])[0])
                org = self.ax(refs(rm[0])[0])
                inv = tuple((org[0][i], org[1][i], org[2][i], -sum(org[j][i] * org[j][3] for j in range(3))) for i in range(3))
                yield from self.items(refs(rm[1])[0], mul(mul(m, self.op(refs(a[1])[0])), inv))
            else:
                yield r, m

    def faces(self, it):
        t = self.E[it][0]
        if t == "IFCFACETEDBREP":
            sh = refs(self.a(it)[0])
        elif t in ("IFCSHELLBASEDSURFACEMODEL", "IFCFACEBASEDSURFACEMODEL"):
            sh = refs(self.a(it)[0])
        else:
            self.bad["item " + t] += 1
            return
        for s in sh:
            for f in refs(self.a(s)[0]):
                out, holes = None, []
                for b in refs(self.a(f)[0]):
                    lp, ori = self.a(b)[0], self.a(b)[1]
                    ring = [self.pt(q) for q in refs(self.a(refs(lp)[0])[0])]
                    if ori == ".F.":
                        ring.reverse()
                    if self.E[b][0] == "IFCFACEOUTERBOUND" or (out is None and len(refs(self.a(f)[0])) == 1):
                        out = ring
                    else:
                        holes.append(ring)
                if out and len(out) >= 3:
                    yield out, holes


def newell(r):
    n = [0.0, 0.0, 0.0]
    for p, q in zip(r, r[1:] + r[:1]):
        n[0] += (p[1] - q[1]) * (p[2] + q[2])
        n[1] += (p[2] - q[2]) * (p[0] + q[0])
        n[2] += (p[0] - q[0]) * (p[1] + q[1])
    return n


def triang(out, holes, bad):
    """-> (unit normal, [triangle of 3-D points]); constrained Delaunay for concave rings / holes"""
    n = newell(out)
    l = math.sqrt(sum(q * q for q in n))
    if l < 1e-9:
        return None, []
    n = tuple(q / l for q in n)
    if not holes and len(out) == 3:
        return n, [tuple(out)]
    if not holes:                                        # convex: fan
        ok = True
        for i in range(len(out)):
            a, b, c = out[i - 1], out[i], out[(i + 1) % len(out)]
            if sum(p * q for p, q in zip(cross([b[k] - a[k] for k in range(3)], [c[k] - b[k] for k in range(3)]), n)) < -1e-9:
                ok = False
                break
        if ok:
            return n, [(out[0], out[i], out[i + 1]) for i in range(1, len(out) - 1)]
    import shapely
    from shapely.geometry import Polygon
    ux = unit(cross(n, (0., 0., 1.) if abs(n[2]) < 0.9 else (1., 0., 0.)))
    uy = cross(n, ux)
    o = out[0]
    to2 = lambda p: (sum((p[k] - o[k]) * ux[k] for k in range(3)), sum((p[k] - o[k]) * uy[k] for k in range(3)))
    to3 = lambda q: tuple(o[k] + q[0] * ux[k] + q[1] * uy[k] for k in range(3))
    pg = Polygon([to2(p) for p in out], [[to2(p) for p in h] for h in holes if len(h) >= 3])
    if not pg.is_valid:
        pg = shapely.make_valid(pg)
        bad["face repaired"] += 1
    res = []
    for g in getattr(pg, "geoms", [pg]):
        if g.geom_type != "Polygon" or g.area < 1e-9:
            continue
        for t in shapely.constrained_delaunay_triangles(g).geoms:
            a, b, c = list(t.exterior.coords)[:3]
            if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) < 0:
                b, c = c, b
            res.append((to3(a), to3(b), to3(c)))
    return n, res


def read_rooms(F, scale):
    """every IfcSpace: name, long name, outline of its lowest faces, floor and top height (m)"""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    out = []
    for k, (t, _) in F.E.items():
        if t != "IFCSPACE":
            continue
        a = F.a(k)
        m, tri, zs = F.place(refs(a[5])[0]), [], []
        for rep in refs(F.a(refs(a[6])[0])[2]) if refs(a[6]) else []:
            for it, mm in F.items(rep, m):
                if F.E[it][0] != "IFCFACETEDBREP":
                    continue
                for o, h in F.faces(it):
                    p3 = [tuple(q * scale for q in app(mm, p)) for p in o]
                    zs += [p[2] for p in p3]
                    n = unit(newell(p3))
                    if abs(n[2]) > 0.95:
                        tri.append((min(p[2] for p in p3), [(p[0], p[1]) for p in p3]))
        if not tri:
            continue
        z0 = min(z for z, _ in tri)
        pg = unary_union([Polygon(r).buffer(0) for z, r in tri if z < z0 + 0.05])
        if pg.geom_type != "Polygon":
            pg = max(pg.geoms, key=lambda g: g.area) if getattr(pg, "geoms", None) else None
        if pg is None or pg.area < 0.5:
            continue
        out.append({"name": txt(a[2]), "long": txt(a[7]) if len(a) > 7 and a[7] != "$" else "", "z0": round(z0, 3),
                    "z1": round(max(zs), 3), "area": round(pg.area, 2), "poly": list(pg.exterior.coords)[:-1]})
    return sorted(out, key=lambda r: -r["area"])


PAVE_M = 1.8                                             # drawing choice: paved strip round the building, m


def piece(name, m, P):
    """v3: one piece of furniture: centre (m), floor height, size along its own axes, turn (deg), direction of the backrest"""
    a = math.atan2(m[1][0], m[0][0])
    c, s = math.cos(a), math.sin(a)
    L = [(p[0] * c + p[1] * s, -p[0] * s + p[1] * c, p[2]) for p in P]
    lo, hi = [min(q[i] for q in L) for i in range(3)], [max(q[i] for q in L) for i in range(3)]
    mx, my = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
    top = [q for q in L if q[2] > lo[2] + 0.85 * (hi[2] - lo[2])]
    back = [round((sum(q[i] for q in top) / len(top) - (mx, my)[i]) / max(hi[i] - lo[i], 1e-6), 3) for i in (0, 1)]
    return {"lib": name, "at": [mx * c - my * s, mx * s + my * c], "z": round(lo[2], 3), "size": [round(hi[i] - lo[i], 3) for i in range(3)],
            "turn": round(math.degrees(a), 2), "back": back}


def paving(G):
    """a flat paved strip that follows the real footprint (walls, slabs, columns within 1.2 m of the lowest floor)"""
    import shapely
    from shapely.geometry import MultiPoint
    from shapely.ops import unary_union
    solids = [[p for _, tr in fs for x in tr for p in x] for (c, _), v in G.items()
              if c.split("@")[0] in ("WALL", "SLAB", "COLUMN", "BUILDINGELEMENTPROXY") for fs in v]
    if not solids:
        return None
    z = min(p[2] for (c, _), v in G.items() if c.split("@")[0] == "WALL" for fs in v for _, tr in fs for x in tr for p in x)
    hull = [MultiPoint([(p[0], p[1]) for p in s if p[2] < z + 1.2]).convex_hull for s in solids if min(p[2] for p in s) < z + 1.0]
    M = dict(join_style=2, mitre_limit=5.0)                # square corners; the buildings stand on a straight grid
    pg = unary_union([shapely.box(*h.bounds).buffer(4.4, **M) for h in hull if h.geom_type == "Polygon" and h.area < 400])
    pg = pg.buffer(3.0, **M).buffer(-3.0, **M)              # bays and small steps filled: one straight edge along a row of columns
    pg = pg.buffer(PAVE_M - 4.4, **M)
    pg = pg.buffer(-1.5, **M).buffer(1.5, **M).simplify(0.05)
    pg = unary_union([shapely.Polygon(g.exterior) for g in getattr(pg, "geoms", [pg])])
    # v3: flush with the wall foot; cut out where a floor slab already lies at that height (two faces in one plane flicker)
    flo = unary_union([shapely.Polygon([(p[0], p[1]) for p in x]).buffer(0.001) for (c, _), v in G.items() if c.split("@")[0] == "SLAB" for fs in v for n, tr in fs
                       if n[2] > 0.9 for x in tr if z - 0.06 < x[0][2] < z + 0.03])
    inner = pg.buffer(-0.14, **M)

    def tris(g0, h):
        res = []
        for g in getattr(g0, "geoms", [g0]):
            if g.geom_type != "Polygon" or g.area < 1e-4:
                continue
            for t in shapely.constrained_delaunay_triangles(g).geoms:
                a, b, c = [(q[0], q[1], h) for q in list(t.exterior.coords)[:3]]
                if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) < 0:
                    b, c = c, b
                res.append((a, b, c))
        return res
    res, kerb = tris(inner.difference(flo), z + 0.003), tris(pg.difference(inner).difference(flo), z + 0.012)
    rings = [[(round(q[0], 3), round(q[1], 3)) for q in list(g.exterior.coords)[:-1]] for g in getattr(pg, "geoms", [pg])]
    return [((0.0, 0.0, 1.0), res)], rings, z, [((0.0, 0.0, 1.0), kerb)]


def season_of(src):
    """v3: function (points in m) -> name of the water layer whose mesh has these points, None = no match"""
    try:
        D = json.load(open(src[:-4] + ".water.json", encoding="utf-8"))
    except OSError:
        return None
    lev = {x["index"]: x["level"] for x in D["stories"]}
    S, lvl = collections.defaultdict(set), {}
    for w in [w for w in D["water"] if re.search(r"water - \d", w["layer"], re.I)]:
        z0 = w["level"] + lev.get(w["floor"], 0.0)
        lvl.setdefault(w["layer"], []).append((z0 - 0.05, w["pts"]))        # the underside of the water body lies 5 cm under the level
        S[w["layer"]] |= set((round(x * 50), round(y * 50), round((z + z0) * 50)) for x, y, z in w["pts"])

    def f(P):
        n = {k: sum(1 for p in P if any((round(p[0] * 50) + i, round(p[1] * 50) + j, round(p[2] * 50) + h) in v for i in (0, 1, -1) for j in (0, 1, -1) for h in (0, 1, -1)))
             for k, v in S.items()}
        k = max(n, key=n.get) if n else None
        if k and n[k]:
            return k
        z = min(p[2] for p in P)
        b = min(((abs(z - q), k) for k, v in lvl.items() for q, _ in v), default=(9, None))
        return b[1] if b[0] < 0.015 else None
    return f


def write_glb(G, off, dst, smooth=True):
    buf, views, acc, meshes, nodes, mats, mi = bytearray(), [], [], [], [], [], {}
    for (cls, sf), v in sorted(G.items()):
        vb, nb, ib, seen = [], [], [], {}
        for fs in v:
            at = collections.defaultdict(list)           # smooth normals inside one solid, by crease angle
            for n, tr in fs:
                for p in set(q for x in tr for q in x):
                    at[tuple(round(q, 4) for q in p)].append(n)
            for n, tr in fs:
                for x in tr:
                    for p in x:
                        key = tuple(round(q, 4) for q in p)
                        ns = [n] if not smooth else [q for q in at[key] if sum(i * j for i, j in zip(q, n)) > CREASE]
                        s = unit([sum(q[i] for q in ns) for i in range(3)])
                        kk = (key, tuple(round(q, 3) for q in s))
                        if kk not in seen:
                            seen[kk] = len(vb)
                            vb.append((p[0] - off[0], p[2] - off[2], -(p[1] - off[1])))
                            nb.append((s[0], s[2], -s[1]))
                        ib.append(seen[kk])
        if sf not in mi:
            mi[sf] = len(mats)
            mats.append({"name": sf, "doubleSided": True, "pbrMetallicRoughness": {"baseColorFactor": [.6, .6, .6, 1], "metallicFactor": 0, "roughnessFactor": .7}})
        ids = []
        for arr, fmt, typ, ct, tg in ((vb, "<3f", "VEC3", 5126, 34962), (nb, "<3f", "VEC3", 5126, 34962), (ib, "<I", "SCALAR", 5125, 34963)):
            o = len(buf)
            for q in arr:
                buf += struct.pack(fmt, *q) if typ == "VEC3" else struct.pack(fmt, q)
            views.append({"buffer": 0, "byteOffset": o, "byteLength": len(buf) - o, "target": tg})
            ac = {"bufferView": len(views) - 1, "componentType": ct, "count": len(arr), "type": typ}
            if arr is vb:
                ac["min"] = [min(struct.unpack("<f", struct.pack("<f", q[i]))[0] for q in vb) for i in range(3)]
                ac["max"] = [max(struct.unpack("<f", struct.pack("<f", q[i]))[0] for q in vb) for i in range(3)]
            acc.append(ac)
            ids.append(len(acc) - 1)
        nm = "%s__%s" % (cls, sf)
        meshes.append({"name": nm, "primitives": [{"attributes": {"POSITION": ids[0], "NORMAL": ids[1]}, "indices": ids[2], "material": mi[sf]}]})
        nodes.append({"name": nm, "mesh": len(meshes) - 1})
        print("  %-60s %4d solids %7d triangles" % (nm, len(v), len(ib) // 3))
    js = {"asset": {"version": "2.0", "generator": "bergama_ifc_to_glb_v7"}, "scene": 0, "scenes": [{"nodes": list(range(len(nodes)))}],
          "nodes": nodes, "meshes": meshes, "materials": mats, "buffers": [{"byteLength": len(buf)}], "bufferViews": views, "accessors": acc}
    j = json.dumps(js, ensure_ascii=False).encode("utf-8")
    j += b" " * (-len(j) % 4)
    buf += b"\0" * (-len(buf) % 4)
    with open(dst, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(j) + 8 + len(buf)))
        f.write(struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(buf), b"BIN\0") + bytes(buf))
    return len(meshes), len(mats), (len(buf) + len(j)) / 1e6


def site_end(S, plants, off, dst, F, drop, nw, c, foot=None):
    for k in list(S):
        S[k] = [q for q in ([(n, tr) for n, tr in fs if math.hypot(tr[0][0][0] - c[0], tr[0][0][1] - c[1]) < SITE_M] for fs in S[k]) if q]
        if not S[k]:
            del S[k]
    if nw:
        print("water pieces by season: %s; drawn: %s" % (dict(nw), SEASON))
        if nw["not matched"] or not any(SEASON in str(k).lower() for k in nw):
            print("FLAG water: %d pieces fit no season and are not drawn" % nw["not matched"])
    write_site(S, plants, off, dst, F, drop, dict(nw), foot)
    print("site, left out: %s" % dict(drop))


def floor_slabs(glb, off):
    """v3: top faces of the ground floor slabs of the finished building file, as outlines in model metres"""
    import numpy as np
    B = open(glb, "rb").read()
    n = struct.unpack("<I", B[12:16])[0]
    js, bd, out = json.loads(B[20:20 + n]), B[20 + n + 8:], []

    def arr(i, c, t):
        a = js["accessors"][i]
        v = js["bufferViews"][a["bufferView"]]
        return np.frombuffer(bd, t, a["count"] * c, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, c)
    for m in js["meshes"]:
        if m["name"].startswith(("SLAB", "BUILDINGELEMENTPROXY")):      # Begum's floor is an Archicad mesh
            for q in m["primitives"]:
                T = arr(q["attributes"]["POSITION"], 3, "<f4")[arr(q["indices"], 1, "<u4").ravel()].reshape(-1, 3, 3)
                for t in T[(np.ptp(T[:, :, 1], axis=1) < 0.05) & (abs(T[:, 0, 1]) < 0.1)]:
                    out.append([(float(c[0]) + off[0], -float(c[2]) + off[1]) for c in t])
    return out


def clear_rooms(S, polys, floor=0.0):
    """v3: site ground that rises above the ground floor is taken out inside the building (rooms + floor slabs); ground below the floor stays; -> the footprint (v4)"""
    import shapely
    from shapely.ops import unary_union
    U = unary_union([shapely.Polygon(q).buffer(0.02, join_style=2) for q in polys]).buffer(0.35, join_style=2).buffer(-0.30, join_style=2)
    if U.is_empty:
        return None
    shapely.prepare(U)
    b, n, zc = U.bounds, 0, floor - 0.02
    for k in [k for k in S if k[0].startswith("SITE-Terrain") and not re.search("water", k[1], re.I)]:
        for i, fs in enumerate(S[k]):
            new = []
            for nn, tr in fs:
                if abs(nn[2]) < 0.2:                         # upright faces: only those that stand inside, above the floor
                    tr = [t for t in tr if max(q[2] for q in t) <= zc or not U.contains(shapely.Point(sum(q[0] for q in t) / 3, sum(q[1] for q in t) / 3))]
                    if tr:
                        new.append((nn, tr))
                    continue
                keep = []
                for t in tr:
                    x, y = [q[0] for q in t], [q[1] for q in t]
                    if max(x) < b[0] or min(x) > b[2] or max(y) < b[1] or min(y) > b[3] or max(q[2] for q in t) <= zc or not U.intersects(shapely.Polygon([q[:2] for q in t])):
                        keep.append(t)
                        continue
                    n += 1
                    up = []                                  # the part of this triangle above the floor
                    for p, q in zip(t, t[1:] + t[:1]):
                        if p[2] > zc:
                            up.append(p[:2])
                        if (p[2] > zc) != (q[2] > zc):
                            f = (zc - p[2]) / (q[2] - p[2])
                            up.append((p[0] + f * (q[0] - p[0]), p[1] + f * (q[1] - p[1])))
                    if len(up) < 3:
                        keep.append(t)
                        continue
                    d = shapely.Polygon([q[:2] for q in t]).buffer(0).difference(shapely.Polygon(up).buffer(0).intersection(U))
                    a = t[0]
                    z = lambda q: a[2] - (nn[0] * (q[0] - a[0]) + nn[1] * (q[1] - a[1])) / nn[2]
                    for g in getattr(d, "geoms", [d]):
                        if g.geom_type != "Polygon" or g.area < max(1e-5, SLIVER * g.length / 2):
                            continue
                        for c in shapely.constrained_delaunay_triangles(g).geoms:
                            c = [(q[0], q[1], z(q)) for q in list(c.exterior.coords)[:3]]
                            if ((c[1][0] - c[0][0]) * (c[2][1] - c[0][1]) - (c[1][1] - c[0][1]) * (c[2][0] - c[0][0])) * nn[2] < 0:
                                c = [c[0], c[2], c[1]]
                            keep.append(tuple(c))
                if keep:
                    new.append((nn, keep))
            S[k][i] = new
        S[k] = [q for q in S[k] if q]
    # added, not in the Archicad model: a plinth set back 0.12 m under the floor edge, down to 1.6 m, where the ground lies lower than the floor
    pl = []
    for g in (lambda q: getattr(q, "geoms", [q]))(U.buffer(-0.17, join_style=2).simplify(0.02)):
        for ring in ([g.exterior] + list(g.interiors) if g.geom_type == "Polygon" and g.area > 4 else []):
            q = list(ring.coords)
            for a, c in zip(q, q[1:]):
                w = math.hypot(c[0] - a[0], c[1] - a[1])
                if w > 0.02:
                    A, B, C, D = (a[0], a[1], zc - 0.1), (c[0], c[1], zc - 0.1), (c[0], c[1], floor - 1.6), (a[0], a[1], floor - 1.6)
                    pl.append((((c[1] - a[1]) / w, (a[0] - c[0]) / w, 0.0), [(A, D, C), (A, C, B)]))
                    pl.append((((a[1] - c[1]) / w, (c[0] - a[0]) / w, 0.0), [(A, C, D), (A, B, C)]))
    if pl:
        S[("SITE-Plinth-ADDED", "Concrete plinth")].append(pl)
    print("site ground above the floor cut out inside the building (%d outlines, %.0f m2): %d triangles" % (len(polys), U.area, n))
    return U


def ground_grid(S, off, dst, half=150.0, cell=0.5):
    """v3: height and surface of the real ground on a 0.5 m grid round the building (<key>_ground.json), for plants and cameras"""
    import numpy as np
    x0, y0, n = 45.0 - half, 15.0 - half, int(2 * half / cell)
    Z, K, names = np.full((n, n), -999.0), np.full((n, n), -1, int), []
    for (cls, sf), v in S.items():
        if not cls.startswith("SITE-Terrain") and not (cls.endswith("-SLAB") and "Proposal" in cls):
            continue
        names.append(sf)
        for fs in v:
            for nn, tr in fs:
                if abs(nn[2]) < 0.2:
                    continue
                for a, b, c in tr:
                    T = np.array([[q[0] - off[0] - x0, q[1] - off[1] - y0, q[2]] for q in (a, b, c)])
                    i0, j0 = np.maximum(np.ceil(T[:, :2].min(0) / cell - 0.5), 0).astype(int)
                    i1, j1 = np.minimum(np.floor(T[:, :2].max(0) / cell - 0.5), n - 1).astype(int)
                    if i1 < i0 or j1 < j0:
                        continue
                    X, Y = np.meshgrid((np.arange(i0, i1 + 1) + 0.5) * cell, (np.arange(j0, j1 + 1) + 0.5) * cell, indexing="ij")
                    d = (T[1, 0] - T[0, 0]) * (T[2, 1] - T[0, 1]) - (T[2, 0] - T[0, 0]) * (T[1, 1] - T[0, 1])
                    if abs(d) < 1e-9:
                        continue
                    u = ((X - T[0, 0]) * (T[2, 1] - T[0, 1]) - (T[2, 0] - T[0, 0]) * (Y - T[0, 1])) / d
                    w = ((T[1, 0] - T[0, 0]) * (Y - T[0, 1]) - (X - T[0, 0]) * (T[1, 1] - T[0, 1])) / d
                    z = T[0, 2] + u * (T[1, 2] - T[0, 2]) + w * (T[2, 2] - T[0, 2])
                    zz, kk = Z[i0:i1 + 1, j0:j1 + 1], K[i0:i1 + 1, j0:j1 + 1]
                    ok = (u >= -1e-6) & (w >= -1e-6) & (u + w <= 1 + 1e-6) & (z > zz)
                    zz[ok], kk[ok] = z[ok], len(names) - 1
    json.dump({"x0": x0, "y0": y0, "cell": cell, "n": n, "names": names, "z": [[round(float(q), 2) for q in row] for row in Z], "k": K.tolist()},
              open(dst[:-4] + "_ground.json", "w", encoding="utf-8"))
    print("ground grid: %s" % {names[i]: int((K == i).sum() * cell * cell) for i in range(len(names))}, "m2; empty %d m2" % ((K < 0).sum() * cell * cell))


def close_edges(S, foot=None, down=0.3, floor=0.0):
    """v3: the proposal's ground is a thin sheet lying about 0.17 m above the old terrain; its open edges get a short upright face (else a black line shows).
    v4: foot = building footprint: no face inside it above the floor"""
    import shapely
    core = foot.buffer(-0.01) if foot is not None else None      # its own outline stays closed
    if core is None or core.is_empty:
        core = None
        print("FLAG close_edges: no building footprint: faces inside the building are not held back")
    else:
        shapely.prepare(core)
    K = [k for k in S if k[0].startswith("SITE-Terrain") and not re.search("water|brown|stonework - 13|river bed|earth bank", k[1], re.I)]
    r3 = lambda q: (round(q[0], 2), round(q[1], 2))
    n, m, held = collections.Counter(), 0, 0.0
    for k in K:
        for fs in S[k]:
            for nn, tr in fs:
                if nn[2] > 0.2:
                    for t in tr:
                        for a, b in zip(t, t[1:] + t[:1]):
                            n[frozenset((r3(a), r3(b)))] += 1
    for k in K:
        new = []
        for fs in S[k]:
            for nn, tr in fs:
                if nn[2] > 0.2:
                    for t in tr:
                        for a, b in zip(t, t[1:] + t[:1]):
                            w = math.hypot(b[0] - a[0], b[1] - a[1])
                            if w > 0.02 and n[frozenset((r3(a), r3(b)))] == 1:
                                parts = [(a, b)]
                                if core is not None and max(a[2], b[2]) > floor - 0.02:
                                    e = shapely.LineString([a[:2], b[:2]])
                                    if core.intersects(e):  # only the pieces outside the building
                                        at = lambda q: (q[0], q[1], a[2] + (b[2] - a[2]) * math.hypot(q[0] - a[0], q[1] - a[1]) / w)
                                        out = e.difference(core)
                                        held += e.length - out.length
                                        parts = [(at(g.coords[0]), at(g.coords[-1])) for g in getattr(out, "geoms", [out]) if g.length > 0.02]
                                for p, q in parts:
                                    c, d = (q[0], q[1], q[2] - down), (p[0], p[1], p[2] - down)
                                    new += [(((b[1] - a[1]) / w, (a[0] - b[0]) / w, 0.0), [(p, d, c), (p, c, q)]), (((a[1] - b[1]) / w, (b[0] - a[0]) / w, 0.0), [(p, c, d), (p, q, c)])]
        m += len(new) // 2
        if new:
            S[k].append(new)
    print("open edges of the ground sheet closed: %d; left open inside the building footprint: %.1f m" % (m, held))


def write_site(S, plants, off, dst, F, drop, note, foot=None):
    """v3: the site next to the building, same offset"""
    pts = [p for v in S.values() for fs in v for _, tr in fs for x in tr for p in x]
    if not pts:
        return print("no site layers in this file")
    lo, hi = [min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)]
    for q in plants:
        q["at"] = [round(q["at"][0] - off[0], 3), round(q["at"][1] - off[1], 3)]
    json.dump({"offset": off, "lo": [lo[i] - off[i] for i in range(3)], "hi": [hi[i] - off[i] for i in range(3)], "plants": plants, "note": note},
              open(dst[:-4] + "_site.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("site x %.1f..%.1f y %.1f..%.1f z %.2f..%.2f m; plants listed: %s" % (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], dict(collections.Counter(q["lib"] for q in plants))))
    ground_grid(S, off, dst)
    close_edges(S, foot)
    write_glb(S, off, dst[:-4] + "_site.glb", smooth=False)


def convert(src, dst, site_only=False, fix=None, far_m=FAR_M, nopave=False):
    t0 = time.time()
    F = Ifc(src)
    try:
        names = json.load(open(src[:-4] + ".names.json", encoding="utf-8"))
    except OSError:
        names = {}
        print("FLAG no %s.names.json: people cannot be recognised" % src[:-4])
    E = F.E
    sty = {}
    for k, (t, _) in E.items():
        if t == "IFCSTYLEDITEM":
            a = F.a(k)
            if refs(a[0]):
                s = refs(a[1])
                while s and E[s[0]][0] != "IFCSURFACESTYLE":
                    s = [x for x in refs(E[s[0]][1]) if E[x][0] in ("IFCSURFACESTYLE", "IFCPRESENTATIONSTYLEASSIGNMENT")]
                if s:
                    sty[refs(a[0])[0]] = txt(F.a(s[0])[0])
    scale = 0.001 if any(t == "IFCSIUNIT" and "LENGTHUNIT" in a and ".MILLI." in a for t, a in E.values()) else 1.0
    agg = {}
    for k, (t, _) in E.items():
        if t == "IFCRELAGGREGATES":
            a = F.a(k)
            for c in refs(a[5]):
                agg[c] = refs(a[4])[0]
    bm = collections.defaultdict(str)                    # building material names of the site ground (24 Dec 2026)
    for k, (t, _) in E.items():
        if t == "IFCRELASSOCIATESMATERIAL":
            a = F.a(k)
            todo, seen = refs(a[5]), []
            while todo:
                x = todo.pop()
                if x in seen or not E[x][0].startswith("IFCMATERIAL"):
                    continue
                seen.append(x)
                if E[x][0] == "IFCMATERIAL":
                    nm = txt(F.a(x)[0])
                    for c in refs(a[4]):
                        bm[c] += "|" + nm
                else:
                    todo += [int(q) for q in re.findall(r"#(\d+)", str(E[x][1]))]
    lay = {}                                             # v3: Archicad layer of every representation / item
    for k, (t, _) in E.items():
        if t == "IFCPRESENTATIONLAYERASSIGNMENT":
            a = F.a(k)
            for x in refs(a[2]):
                lay[x] = txt(a[0])
    water, S, plants, nw = season_of(src), collections.defaultdict(list), [], collections.Counter()
    G = collections.defaultdict(list)                    # (class, surface) -> [(element, [(normal, tris)])]
    drop, lib, furn = collections.Counter(), collections.Counter(), []
    for k, (t, _) in E.items():
        if (t in SKIP and t != "IFCSITE") or t.endswith("TYPE") or t.endswith("STYLE"):
            continue
        a = F.a(k)
        if len(a) < 7 or not re.match(r"^#\d+$", a[6]) or E.get(int(a[6][1:]), ("",))[0] != "IFCPRODUCTDEFINITIONSHAPE":
            continue
        own = k
        cls = t[3:]
        if t == "IFCBUILDINGELEMENTPART":
            own = agg.get(k, k)
            cls = E[own][0][3:]
        try:
            ln = names.get(guid(txt(F.a(own)[0])), "")
        except ValueError:
            ln = ""
        if PEOPLE.search(ln):
            drop["person: " + ln] += 1
            continue
        plant = bool(PLANT.search(ln))
        rp = refs(F.a(int(a[6][1:]))[2])
        L = next((lay[x] for x in rp + [i for q in rp for i in refs(F.a(q)[3])] if x in lay), "")
        if not L and own != k:
            L = lay.get(own, "")
        site = t == "IFCSITE" or bool(SITE_L.match(L))
        if "(hidden)" in L.lower():
            drop["hidden layer: " + L] += 1
            continue
        if site_only and not site:
            continue
        if re.search(r"water - \d", L, re.I) and SEASON not in L.lower():
            drop["other water season: " + L] += 1
            continue
        if site:
            plant = plant or bool(re.search(r"reed|saz|tree|abelia", ln, re.I))
            grp = "Terrain" if t == "IFCSITE" else re.sub(r"\W+", "", re.sub(r"^BGA ", "", L.split(" - ", 1)[-1])) if not L.startswith("Canopies") else "Canopy"
            m, mine, run = F.place(refs(a[5])[0]), [], []
            for rep in rp:
                if txt(F.a(rep)[1]) not in ("Body", "Facetation", "Surface", "$"):
                    continue
                for ni, (it, mm) in enumerate(F.items(rep, m)):
                    if E[it][0] not in ("IFCFACETEDBREP", "IFCSHELLBASEDSURFACEMODEL", "IFCFACEBASEDSURFACEMODEL"):
                        continue
                    if plant:
                        mine += [tuple(q * scale for q in app(mm, p)) for out, _h in F.faces(it) for p in out]
                        continue
                    sf = txt(a[2]) if t == "IFCBUILDINGELEMENTPART" and a[2] != "$" else sty.get(it) or "no surface"
                    if t == "IFCSITE" and re.search("river bed concrete", bm[k] + "|" + sf, re.I) and not re.search("water", sf, re.I):
                        sf = "River bed"                     # the concrete bed has its own building material
                    elif t == "IFCSITE" and "bergama ground" in bm[k].lower() and sf == "Stonework - 13":
                        sf = "Earth bank"
                    fs = []
                    for out, holes in F.faces(it):
                        n, tr = triang([tuple(q * scale for q in app(mm, p)) for p in out], [[tuple(q * scale for q in app(mm, p)) for p in h] for h in holes], F.bad)
                        if tr:
                            fs.append((n, tr))
                    if grp == "Terrain" and re.search(r"water|su\b", sf, re.I):
                        P = list(set(p for _, tr in fs for x in tr for p in x))
                        if not P:
                            continue
                        run.append([ni, sf, fs, water(P[:400]) if water else None])
                        continue
                    if fs:
                        S[("SITE-%s-%s" % (grp, "OBJECT-" + re.sub(r"\W+", "-", ln) if ln and cls not in ("DOOR", "WINDOW") else cls), sf)].append(fs)
            for q in run:                                    # a piece without a match belongs to the nearest matched piece of the same row of pieces
                if not q[3]:
                    c = [(abs(o[0] - q[0]), o[3]) for o in run if o[3] and abs(o[0] - q[0]) < 60]
                    q.append(min(c)[1] if c else None)
                who = q[3] or q[4]
                nw[(who or "not matched") + ("" if q[3] else " (by its neighbours)")] += 1
                if who and SEASON in who.lower():
                    solid = any(abs(g[0][2]) < 0.05 for g in q[2])      # a closed body: only its upper faces are drawn
                    low = min(p[2] for _, tr in q[2] for x in tr for p in x) + 0.03
                    fs = [f for f in q[2] if abs(f[0][2]) > 0.3 and (not solid or max(p[2] for x in f[1] for p in x) > low)]
                    if fs:
                        S[("SITE-Terrain-SITE", q[1])].append(fs)
            if plant and mine:
                q = piece(ln, m, mine)
                q["layer"] = L
                plants.append(q)
            continue
        if plant:
            drop["plant: " + ln] += 1
        elif ln and cls not in ("DOOR", "WINDOW"):
            cls = "FURN-" + re.sub(r"\W+", "-", ln) if STAND.search(ln) else "OBJECT"
            lib[ln] += 1
        mine = []                                        # v3: corner points of this piece
        m = F.place(refs(a[5])[0])
        for rep in refs(F.a(int(a[6][1:]))[2]):
            if txt(F.a(rep)[1]) not in ("Body", "Facetation", "Surface", "$"):
                continue
            for it, mm in F.items(rep, m):
                if E[it][0] not in ("IFCFACETEDBREP", "IFCSHELLBASEDSURFACEMODEL", "IFCFACEBASEDSURFACEMODEL"):
                    F.bad["item " + E[it][0]] += 1
                    continue
                sf = txt(a[2]) if t == "IFCBUILDINGELEMENTPART" and a[2] != "$" else sty.get(it) or "no surface"
                fs = []
                for out, holes in F.faces(it):
                    o3 = [tuple(q * scale for q in app(mm, p)) for p in out]
                    h3 = [[tuple(q * scale for q in app(mm, p)) for p in h] for h in holes]
                    n, tr = triang(o3, h3, F.bad)
                    if tr:
                        fs.append((n, tr))
                    else:
                        F.bad["face without area"] += 1
                if cls.startswith("FURN") or plant:
                    mine += [p for _, tr in fs for x in tr for p in x]
                if plant:
                    continue
                if fs:
                    if E[it][0] == "IFCFACETEDBREP":     # outward faces: signed volume > 0
                        v = sum(sum(p * q for p, q in zip(x, cross(y, z))) for _, tr in fs for x, y, z in tr)
                        if v < 0:
                            fs = [(tuple(-q for q in n), [(x, z, y) for x, y, z in tr]) for n, tr in fs]
                            F.bad["solid turned outward"] += 1
                    G[(cls + "@" + (L or "no layer"), sf)].append(fs)
        if mine:
            furn.append(piece(ln, m, mine))
    if site_only:
        J = json.load(open(dst[:-4] + ".rooms.json", encoding="utf-8"))
        off = J["offset"]                                    # the offset of the building's own file
        foot = clear_rooms(S, [[(x + off[0], y + off[1]) for x, y in q["poly"]] for q in J["rooms"] if q["z0"] < 1.0] + floor_slabs(dst, off))
        c = [off[0] + 60.0, off[1] + 25.0]
        return site_end(S, plants, off, dst, F, drop, nw, c, foot)
    rooms = read_rooms(F, scale)
    C = [fs[0][1][0][0] for v in G.values() for fs in v]
    med = [sorted(c[i] for c in C)[len(C) // 2] for i in (0, 1)]
    far = lambda q: math.hypot(q[0] - med[0], q[1] - med[1]) > far_m
    for k in list(G):                                    # faces, not solids: one broken corner must not cost a whole wall
        n0 = sum(len(fs) for fs in G[k])
        w = [p for fs in G[k] for _, tr in fs for x in tr for p in x if far(p)][:1]
        G[k] = [q for q in ([(n, tr) for n, tr in fs if not any(far(p) for x in tr for p in x)] for fs in G[k]) if q]
        n1 = sum(len(fs) for fs in G[k])
        if n1 < n0:
            print("FLAG stray: %d of %d faces of %s__%s reach over %.0f m away (e.g. to %.1f, %.1f, %.1f): left out" % ((n0 - n1, n0) + k + (far_m,) + tuple(w[0])))
        if not G[k]:
            del G[k]
    rooms = [r for r in rooms if not far(r["poly"][0])]
    for k in [k for k in G if k[0].split("@")[0] == "SLAB"]:           # undersides of slabs = ceilings, their own mesh (painted, not floor finish)
        up = [[f for f in fs if f[0][2] > -0.7] for fs in G[k]]
        dn = [[f for f in fs if f[0][2] <= -0.7] for fs in G[k]]
        G[k], G[(k[0].replace("SLAB", "CEILING", 1), k[1])] = [q for q in up if q], [q for q in dn if q]
    pts = [p for v in G.values() for fs in v for _, tr in fs for x in tr for p in x]
    if S:
        foot = clear_rooms(S, [q["poly"] for q in rooms if q["z0"] < 1.0] + [[p[:2] for p in x] for (c, _), v in G.items() if c.split("@")[0] in ("SLAB", "BUILDINGELEMENTPROXY") for fs in v for n, tr in fs if n[2] > 0.95 and abs(tr[0][0][2]) < 0.1 for x in tr])
        site_end(S, plants, [math.floor(min(p[i] for p in pts)) for i in (0, 1)] + [0], dst, F, drop, nw, med, foot)
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    off = fix or [math.floor(lo[0]), math.floor(lo[1]), 0]
    print("model x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f m; offset taken off: %s" % (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], off))
    pave = None if nopave else paving(G)
    rings, zg = [], lo[2]
    if pave:
        G[("SITE", "Paving")].append(pave[0])
        G[("SITE", "Kerb")].append(pave[3])
        rings, zg = [[[round(x - off[0], 3), round(y - off[1], 3)] for x, y in r] for r in pave[1]], pave[2]
    for r in rooms:
        r["poly"] = [[round(x - off[0], 3), round(y - off[1], 3)] for x, y in r["poly"]]
    for f in furn:
        f["at"] = [round(f["at"][0] - off[0], 3), round(f["at"][1] - off[1], 3)]
    print("furniture pieces listed: %d" % len(furn))
    json.dump({"furniture": furn, "source": src, "offset": off, "lo": [lo[i] - off[i] for i in range(3)], "hi": [hi[i] - off[i] for i in range(3)],
               "pave": rings, "ground_z": zg, "rooms": rooms}, open(dst[:-4] + ".rooms.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("rooms (IfcSpace): %d, %.0f m2" % (len(rooms), sum(r["area"] for r in rooms)))
    n_mesh, n_mat, mb = write_glb(G, off, dst)
    print("left out: %s" % dict(drop))
    if not any(k.startswith("person") for k in drop):
        print("FLAG no people found by library part name")
    print("objects kept: %s" % dict(lib.most_common()))
    print("not read / repaired: %s" % dict(F.bad))
    print("%s: %d meshes, %d materials, %.1f MB, %.0f s" % (dst, n_mesh, n_mat, mb, time.time() - t0))


if __name__ == "__main__":
    if sys.argv[1] == "export":
        export(int(sys.argv[2]), sys.argv[3], sys.argv[4])
    else:
        o = dict(x.split("=", 1) for x in sys.argv[4:] if "=" in x)
        convert(sys.argv[2], sys.argv[3], "site" in sys.argv[4:], [int(q) for q in o["off"].split(",")] + [0] if "off" in o else None,
                float(o.get("far", FAR_M)), "nopave" in sys.argv[4:])
