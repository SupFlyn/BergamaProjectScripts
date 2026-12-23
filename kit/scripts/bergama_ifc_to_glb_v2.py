# -*- coding: utf-8 -*-
"""Bergama: Archicad IFC (IFC2X3, "Exact Geometry" translator = closed faceted solids, openings cut) -> GLB for Unreal.  v2, 23 Dec 2026

Why: an FBX grouped by surface mixes people, furniture and building in one mesh. Here every mesh is one element class +
one surface, so the render script can treat glass, walls, roofs, furniture on their own, and people are left out by
their library part name (read from Archicad through Tapir).

  1. export: python bergama_ifc_to_glb_v2.py export PORT PROJECTNAME out.ifc     (own Archicad; checks projectName)
             writes out.ifc and out.names.json ({element GUID: library part name})
  2. convert: python bergama_ifc_to_glb_v2.py glb in.ifc out.glb                 (reads in.names.json beside it)
Mesh / node name: CLASS__surface (e.g. WINDOW__Cam - Saydam Net); material name: the surface name, or for the layers of
composite walls / slabs the building material name. Coordinates: model metres minus the whole-metre offset in the log.
v2: the paved strip has a straight, faceted outline (project form rule: no curves away from the water).
Only facts from the file: nothing is invented; whatever cannot be read is counted and printed as FLAG.
"""
import collections, json, math, re, struct, sys, time, urllib.request

PEOPLE = re.compile(r"\b(kadın|adam|people|person|human|insan|çocuk|child|woman|man|men|women|figure)\b", re.I)
PLANT = re.compile(r"saksı|çiçe|ağaç|\btree|plant|bitki|shrub", re.I)
FAR_M = 150.0                                            # a solid further than this from the median is a stray, left out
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
    trs = [t["name"] for t in tapir(port, "GetIFCExportTranslators")["translators"]]
    tr = next((t for t in trs if "exact" in t.lower()), None)
    if not tr:
        raise SystemExit("STOP: no Exact Geometry translator in %s" % trs)
    r = tapir(port, "IFCFileOperation", {"method": "save", "ifcFilePath": out, "fileType": "ifc", "translatorName": tr,
                                         "elementsToExport": "EntireProject"})
    print("export %s: %s, %d named objects" % (tr, r, len(names)))


# ---- IFC reading
def load(fp):
    d = open(fp, encoding="latin1").read()
    d = d[d.index("DATA;"):]
    return {int(m[1]): (m[2], m[3]) for m in
            re.finditer(r"#(\d+)\s*=\s*(IFC\w+)\s*\(((?:'(?:[^']|'')*'|[^';])*)\)\s*;", d)}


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
            self.A[k] = split(self.E[k][1])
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


def paving(G):
    """a flat paved strip that follows the real footprint (walls, slabs, columns within 1.2 m of the lowest floor)"""
    import shapely
    from shapely.geometry import MultiPoint
    from shapely.ops import unary_union
    solids = [[p for _, tr in fs for x in tr for p in x] for (c, _), v in G.items()
              if c in ("WALL", "SLAB", "COLUMN", "BUILDINGELEMENTPROXY") for fs in v]
    if not solids:
        return None
    z = min(p[2] for (c, _), v in G.items() if c == "WALL" for fs in v for _, tr in fs for x in tr for p in x)
    hull = [MultiPoint([(p[0], p[1]) for p in s if p[2] < z + 1.2]).convex_hull for s in solids if min(p[2] for p in s) < z + 1.0]
    M = dict(join_style=2, mitre_limit=5.0)                # square corners; the buildings stand on a straight grid
    pg = unary_union([shapely.box(*h.bounds).buffer(4.4, **M) for h in hull if h.geom_type == "Polygon" and h.area < 400])
    pg = pg.buffer(3.0, **M).buffer(-3.0, **M)              # bays and small steps filled: one straight edge along a row of columns
    pg = pg.buffer(PAVE_M - 4.4, **M)
    pg = pg.buffer(-1.5, **M).buffer(1.5, **M).simplify(0.05)
    res = []
    for g in getattr(pg, "geoms", [pg]):
        g = shapely.Polygon(g.exterior)
        for t in shapely.constrained_delaunay_triangles(g).geoms:
            a, b, c = [(q[0], q[1], z - 0.02) for q in list(t.exterior.coords)[:3]]
            if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) < 0:
                b, c = c, b
            res.append((a, b, c))
    rings = [[(round(q[0], 3), round(q[1], 3)) for q in list(g.exterior.coords)[:-1]] for g in getattr(pg, "geoms", [pg])]
    return [((0.0, 0.0, 1.0), res)], rings, z


def convert(src, dst):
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
    G = collections.defaultdict(list)                    # (class, surface) -> [(element, [(normal, tris)])]
    drop, lib, sizes = collections.Counter(), collections.Counter(), {}
    for k, (t, _) in list(E.items()):
        if t in SKIP or t.endswith("TYPE") or t.endswith("STYLE"):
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
        if PLANT.search(ln):
            drop["plant: " + ln] += 1
            continue
        if ln and cls not in ("DOOR", "WINDOW"):
            cls = "OBJECT"
            lib[ln] += 1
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
                if fs:
                    if E[it][0] == "IFCFACETEDBREP":     # outward faces: signed volume > 0
                        v = sum(sum(p * q for p, q in zip(x, cross(y, z))) for _, tr in fs for x, y, z in tr)
                        if v < 0:
                            fs = [(tuple(-q for q in n), [(x, z, y) for x, y, z in tr]) for n, tr in fs]
                            F.bad["solid turned outward"] += 1
                    G[(cls, sf)].append(fs)
    rooms = read_rooms(F, scale)
    C = [fs[0][1][0][0] for v in G.values() for fs in v]
    med = [sorted(c[i] for c in C)[len(C) // 2] for i in (0, 1)]
    far = lambda q: math.hypot(q[0] - med[0], q[1] - med[1]) > FAR_M
    for k in list(G):                                    # faces, not solids: one broken corner must not cost a whole wall
        n0 = sum(len(fs) for fs in G[k])
        w = [p for fs in G[k] for _, tr in fs for x in tr for p in x if far(p)][:1]
        G[k] = [q for q in ([(n, tr) for n, tr in fs if not any(far(p) for x in tr for p in x)] for fs in G[k]) if q]
        n1 = sum(len(fs) for fs in G[k])
        if n1 < n0:
            print("FLAG stray: %d of %d faces of %s__%s reach over %.0f m away (e.g. to %.1f, %.1f, %.1f): left out" % ((n0 - n1, n0) + k + (FAR_M,) + tuple(w[0])))
        if not G[k]:
            del G[k]
    rooms = [r for r in rooms if not far(r["poly"][0])]
    for k in [k for k in G if k[0] == "SLAB"]:           # undersides of slabs = ceilings, their own mesh (painted, not floor finish)
        up = [[f for f in fs if f[0][2] > -0.7] for fs in G[k]]
        dn = [[f for f in fs if f[0][2] <= -0.7] for fs in G[k]]
        G[k], G[("CEILING", k[1])] = [q for q in up if q], [q for q in dn if q]
    pts = [p for v in G.values() for fs in v for _, tr in fs for x in tr for p in x]
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    off = [math.floor(lo[0]), math.floor(lo[1]), 0]
    print("model x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f m; offset taken off: %s" % (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], off))
    pave = paving(G)
    rings, zg = [], lo[2]
    if pave:
        G[("SITE", "Paving")].append(pave[0])
        rings, zg = [[[round(x - off[0], 3), round(y - off[1], 3)] for x, y in r] for r in pave[1]], pave[2]
    for r in rooms:
        r["poly"] = [[round(x - off[0], 3), round(y - off[1], 3)] for x, y in r["poly"]]
    json.dump({"source": src, "offset": off, "lo": [lo[i] - off[i] for i in range(3)], "hi": [hi[i] - off[i] for i in range(3)],
               "pave": rings, "ground_z": zg, "rooms": rooms}, open(dst[:-4] + ".rooms.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("rooms (IfcSpace): %d, %.0f m2" % (len(rooms), sum(r["area"] for r in rooms)))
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
                        ns = [q for q in at[key] if sum(i * j for i, j in zip(q, n)) > CREASE]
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
    js = {"asset": {"version": "2.0", "generator": "bergama_ifc_to_glb_v1"}, "scene": 0, "scenes": [{"nodes": list(range(len(nodes)))}],
          "nodes": nodes, "meshes": meshes, "materials": mats, "buffers": [{"byteLength": len(buf)}], "bufferViews": views, "accessors": acc}
    j = json.dumps(js, ensure_ascii=False).encode("utf-8")
    j += b" " * (-len(j) % 4)
    buf += b"\0" * (-len(buf) % 4)
    with open(dst, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(j) + 8 + len(buf)))
        f.write(struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(buf), b"BIN\0") + bytes(buf))
    print("left out: %s" % dict(drop))
    if not any(k.startswith("person") for k in drop):
        print("FLAG no people found by library part name")
    print("objects kept: %s" % dict(lib.most_common()))
    print("not read / repaired: %s" % dict(F.bad))
    print("%s: %d meshes, %d materials, %.1f MB, %.0f s" % (dst, len(meshes), len(mats), (len(buf) + len(j)) / 1e6, time.time() - t0))


if __name__ == "__main__":
    if sys.argv[1] == "export":
        export(int(sys.argv[2]), sys.argv[3], sys.argv[4])
    else:
        convert(sys.argv[2], sys.argv[3])
