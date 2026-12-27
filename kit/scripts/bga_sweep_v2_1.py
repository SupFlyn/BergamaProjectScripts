# -*- coding: utf-8 -*-
r"""Bergama: BGA sweep v2.1 (29 Nov 2026, laptop KernelOS-PC; JOB 32; v2.1: measure 9 uses the deck TOP and AcBuild's end points, as found in JOB 31). v2 (JOB 30). READ ONLY: it never changes a
project (no Tapir write command is sent). The Desktop's bga_sweep_v1.py is not on this PC or on GitHub; this is a new
tool for the same purpose, so its numbers are measured with the methods written below, not the Desktop's.

  py -3 bga_sweep_v2.py dump <name>                 the Archicad that answers first (19723-19743): every element's
                                                     details into cached\bga_sweep\<name>.json
  py -3 bga_sweep_v2.py run <before.pln> <after.pln> [label]
                                                     opens each file in its own Archicad (one at a time, never two),
                                                     dumps it, quits Archicad, then compares (below)
  py -3 bga_sweep_v2.py compare <before> <after> [label]
                                                     the measures from two dumps -> logs\check_<label>.txt

Methods (coordinates: Archicad project metres; survey = project + origin of cached\bergama_archicad_proposal\acbuild.json):
  surfaces   mesh tops = Delaunay triangles of each mesh's outline + inner level points (z = mesh level + point z),
             triangles kept where their middle lies in the mesh outline (an approximation of Archicad's own
             triangulation of a smooth mesh); slab tops = slab level (reference plane Top); "built surface" at a point =
             the highest of: terrain (BGA Terrain), river (BGA River + water), covers (BGA Proposal + BGA Streets meshes)
             and proposal / canopy / other slabs, not higher than the object's own base + 0.5 m
  kinds      a cover's kind = the masterplan.json layer of the smallest piece under its inner point: bike, paving,
             quay, green, terrace, water, town, other; BGA Streets meshes = street
  1 gaps     pairs of covers less than 0.15 m apart: (A + 0.075 m) x (B + 0.075 m) minus every cover and slab = the gap;
             counted when over 0.005 m2; width = 2 x the radius of its biggest inscribed circle
  2 steps    covers touching (under 0.02 m apart) along at least 0.10 m: every 0.5 m along the shared edge the tops 0.02 m
             inside each piece; a step = their difference over 0.03 m
  3 jogs     union of the bike covers closed by 0.5 m (buffer +0.5 then -0.5) minus the union: notches over 0.005 m2,
             sideways = the short side of the notch's smallest turned rectangle; counted when over 0.10 m
  4 spikes   corners under 30 degrees pointing out of a cover mesh or proposal slab outline (holes too)
  5 terraces row slabs = proposal slabs whose inner point lies in his begum_su_merdiven outlines (+0.5 m); a terrace =
             touching row slabs; back edge = the outline of its highest row on the terrace outline, sampled every 0.5 m:
             top - the cover top 0.30 m outside (median, max); bare = no cover or slab within 0.20 m outside the back
             edge; open underside = a row whose bottom stands over 0.05 m above the built surface (terrain, river,
             covers) at any point of a 0.5 m grid inside it
  6 river    river = union of the BGA River + water meshes; cover / slab edges within 50 m of it, sampled every 0.5 m,
             whose outside lies nearer the river: face = top 0.02 m inside - the highest surface 0.02 m outside, summed
             by band; walls (BGA Proposal / BGA Other) within 30 m of the river: top - the cover top 0.5 m on the side
             away from the river (the promenade), counted over 0.05 m
  7 shore    terrain (BGA Terrain) on a 2 m grid within 30 m of the river: after - before; the 5 largest cuts and fills
             with a profile from the spot to the river (2 m steps: before, after, cover top)
  8 objects  object base (origin z) - the built surface under it; counted when over 0.05 m either way; piers = the
             lowest column of each place on BGA Proposal - canopies + our buildings (bottom vs built surface)
  9 bridge   roof 13283684 (or the roof nearest its box in the other file): deck TOP (roof plane = level + tan(angle) x
             distance from its pivot line, the roof's bottom, + thickness / cos(angle)) at AcBuild's end points (outline
             points within 1.0 m of each end of the longest side), the worst per end, against the built surface 0.5 m beyond
"""
import json, math, os, re, subprocess, sys, time, glob, urllib.request
from collections import Counter, defaultdict

VERSION = "v2.1"
_BG = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
ROOT = os.path.join(_BG, "Project Files") if os.path.isdir(os.path.join(_BG, "Project Files", "scripts")) else _BG
DUMP_DIR = os.path.join(ROOT, "cached", "bga_sweep")
LOG_DIR = os.path.join(ROOT, "logs")
PORTS = range(19723, 19744)
TYPES = ("Mesh", "Slab", "Object", "Wall", "Roof", "Column", "Beam", "Stair", "Lamp", "Morph")
L_TERRAIN, L_RIVER, L_STREETS, L_PROP, L_CANOPY, L_OTHER = (u"BGA Terrain", u"BGA River + water", u"BGA Streets",
                                                            u"BGA Proposal", u"BGA Proposal - canopies + our buildings",
                                                            u"BGA Other")
URL = [None]


# ---------------------------------------------------------------------------------------------- Archicad (read only)
def post(body, t=900.0, url=None):
    r = urllib.request.Request(url or URL[0], json.dumps(body).encode("utf-8"), {"Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=t) as f:
        return json.loads(f.read().decode("utf-8"))


def tapir(name, params=None, t=1800.0):
    p = {"addOnCommandId": {"commandNamespace": "TapirCommand", "commandName": name}}
    if params is not None:
        p["addOnCommandParameters"] = params
    r = post({"command": "API.ExecuteAddOnCommand", "parameters": p}, t)
    if not r.get("succeeded"):
        raise RuntimeError(u"%s failed: %s" % (name, json.dumps(r)[:300]))
    return r["result"]["addOnCommandResponse"]


def alive(url):
    try:
        return bool(post({"command": "API.IsAlive"}, 0.6, url)["result"]["isAlive"])
    except Exception:
        return False


def find_ac():
    for p in PORTS:
        u = "http://127.0.0.1:%d" % p
        if alive(u):
            return u
    return None


def dump(name):
    URL[0] = URL[0] or find_ac()
    if not URL[0]:
        raise RuntimeError(u"no Archicad answers on 19723-19743")
    info = tapir("GetProjectInfo")
    lay = {a["index"]: a["name"] for a in tapir("GetAttributesByType", {"attributeType": "Layer"})["attributes"]}
    out = {"version": VERSION, "made": time.strftime("%Y-%m-%d %H:%M"), "project": info.get("projectPath"),
           "layers": lay, "elements": []}
    for t in TYPES:
        try:
            els = tapir("GetElementsByType", {"elementType": t})["elements"]
        except Exception:
            continue
        for i in range(0, len(els), 1500):
            part = els[i:i + 1500]
            det = tapir("GetDetailsOfElements", {"elements": part})["detailsOfElements"]
            for e, d in zip(part, det):
                dd = d.get("details") or {}
                keep = {k: dd[k] for k in ("level", "thickness", "polygonCoordinates", "polygonOutline", "holes", "sublines",
                                           "origin", "libPart", "begCoordinate", "endCoordinate", "zCoordinate", "height",
                                           "bottomOffset", "angle", "pivotLine", "roofClass", "bottomOffset",
                                           "baseLinePoints", "totalHeight") if k in dd}
                if "libPart" in keep:
                    keep["libPart"] = (keep["libPart"] or {}).get("name")
                out["elements"].append({"guid": e["elementId"]["guid"], "type": t, "layer": lay.get(d.get("layerIndex"), u"?"),
                                        "eid": d.get("id"), "d": keep})
        print(u"%s: %d" % (t, len(els)), flush=True)
    os.makedirs(DUMP_DIR, exist_ok=True)
    f = os.path.join(DUMP_DIR, name + ".json")
    with open(f, "w", encoding="utf-8") as fh:
        json.dump(out, fh)
    print(u"dump: %s (%d elements, %.1f MB)" % (f, len(out["elements"]), os.path.getsize(f) / 1048576.0), flush=True)
    return f


def open_dump_quit(pln, name):
    """one file in its own Archicad: start, wait for Tapir with that file open, dump, quit, wait until gone"""
    if subprocess.run(["tasklist", "/FI", "IMAGENAME eq Archicad.exe"], capture_output=True, text=True).stdout.lower().count("archicad.exe"):
        raise RuntimeError(u"Archicad is already running: close it first (one Archicad at a time)")
    exe = sorted(glob.glob(r"C:\Program Files\GRAPHISOFT\Archicad 30*\Archicad.exe"))[-1]
    subprocess.Popen([exe, pln])
    want = os.path.splitext(os.path.basename(pln))[0].lower()
    t_end = time.time() + 1800
    while time.time() < t_end:
        time.sleep(3)
        u = find_ac()
        if not u:
            continue
        URL[0] = u
        try:
            pi = tapir("GetProjectInfo")
            if want in (u"%s %s" % (pi.get("projectPath"), pi.get("projectName"))).lower():
                break
        except Exception:
            pass
    else:
        raise RuntimeError(u"Archicad did not open %s within 30 min" % pln)
    f = dump(name)
    try:
        tapir("QuitArchicad", None, 120.0)
    except Exception:
        pass
    t_end = time.time() + 600
    while time.time() < t_end and "archicad.exe" in subprocess.run(["tasklist"], capture_output=True, text=True).stdout.lower():
        time.sleep(3)
    URL[0] = None
    return f


# ---------------------------------------------------------------------------------------------- geometry
import numpy as np
import shapely
import shapely.prepared
import shapely.geometry.polygon
from shapely.geometry import Polygon, Point, LineString, MultiPoint
from shapely.ops import unary_union, polylabel, nearest_points
from shapely.strtree import STRtree


def _ring(pts):
    return [(p["x"], p["y"]) for p in pts]


def _holes(h):
    out = []
    for x in h or []:
        pts = x.get("polygonCoordinates") or x.get("polygonOutline") if isinstance(x, dict) else x
        if pts and len(pts) >= 3:
            out.append(pts)
    return out


def poly_of(e):
    d = e["d"]
    ext = d.get("polygonCoordinates") or d.get("polygonOutline")
    if not ext or len(ext) < 3:
        return None
    try:
        p = Polygon(_ring(ext), [_ring(h) for h in _holes(d.get("holes"))])
        if not p.is_valid:
            p = shapely.make_valid(p)
            p = unary_union([g for g in getattr(p, "geoms", [p]) if g.geom_type in ("Polygon", "MultiPolygon")])
        return p if not p.is_empty and p.area > 1e-6 else None
    except Exception:
        return None


class Surf:
    """highest top surface of a set of meshes / slabs at points"""

    def __init__(self, items):
        tris, zs, owner = [], [], []
        for k, (e, P) in enumerate(items):
            d = e["d"]
            if e["type"] == "Mesh":
                lev = d.get("level") or 0.0
                pts = list(d.get("polygonCoordinates") or [])
                for h in _holes(d.get("holes")):
                    pts += h
                for s in d.get("sublines") or []:
                    pts += s.get("coordinates") or []
                zmap = {}
                for p in pts:
                    zmap[(round(p["x"], 4), round(p["y"], 4))] = lev + (p.get("z") or 0.0)
                if len(zmap) < 3:
                    continue
                mp = MultiPoint([xy for xy in zmap])
                prep = shapely.prepared.prep(P.buffer(1e-6))
                for t in shapely.delaunay_triangles(mp).geoms:
                    c = list(t.exterior.coords)[:3]
                    if not prep.contains(t.representative_point()):
                        continue
                    try:
                        tz = [zmap[(round(x, 4), round(y, 4))] for x, y in c]
                    except KeyError:
                        continue
                    tris.append(t)
                    zs.append([(c[0][0], c[0][1], tz[0]), (c[1][0], c[1][1], tz[1]), (c[2][0], c[2][1], tz[2])])
                    owner.append(k)
            else:                                   # slab: flat top
                top = d.get("level") or 0.0
                for g in getattr(P, "geoms", [P]):
                    tris.append(g)
                    zs.append(None)
                    owner.append(k)
                    items[k] = (e, P, top) if len(items[k]) == 2 else items[k]
        self.items, self.tris, self.zs, self.owner = items, tris, zs, np.array(owner, dtype=int)
        self.tree = STRtree(tris) if tris else None

    def at(self, xs, ys, zcap=None):
        """-> (z, owner index) arrays (nan / -1 where none)"""
        n = len(xs)
        z = np.full(n, np.nan)
        own = np.full(n, -1, dtype=int)
        if self.tree is None or n == 0:
            return z, own
        pts = shapely.points(np.asarray(xs, float), np.asarray(ys, float))
        qi, ti = self.tree.query(pts, predicate="intersects")
        for q, t in zip(qi, ti):
            tz = self.zs[t]
            if tz is None:
                it = self.items[self.owner[t]]
                v = it[2] if len(it) > 2 else (it[0]["d"].get("level") or 0.0)
            else:
                (x1, y1, z1), (x2, y2, z2), (x3, y3, z3) = tz
                det = (y2 - y3) * (x1 - x3) + (x3 - x2) * (y1 - y3)
                if abs(det) < 1e-12:
                    continue
                a = ((y2 - y3) * (xs[q] - x3) + (x3 - x2) * (ys[q] - y3)) / det
                b = ((y3 - y1) * (xs[q] - x3) + (x1 - x3) * (ys[q] - y3)) / det
                v = a * z1 + b * z2 + (1 - a - b) * z3
            if zcap is not None and v > zcap[q]:
                continue
            if np.isnan(z[q]) or v > z[q]:
                z[q], own[q] = v, self.owner[t]
        return z, own


def surf1(S, x, y, zcap=None):
    z, o = S.at([x], [y], None if zcap is None else [zcap])
    return (None if np.isnan(z[0]) else float(z[0])), int(o[0])


# ---------------------------------------------------------------------------------------------- kinds (masterplan)
def kind_of_key(k):
    if "bisiklet" in k:
        return "bike"
    if "iskele" in k:
        return "quay"
    if "begum_su_merdiven" in k or k.startswith("teras"):
        return "terrace"
    if k.startswith("kopruler"):
        return "bridge"
    if k.startswith(("yuruyus", "araba_yolu", "doldrurma", "builts2", "desings")):
        return "paving"
    if "yesil" in k or k.startswith(("alanlar", "Doldurma_renk", "master")):
        return "green"
    if k.startswith(("su", "sazlik")):
        return "water"
    if k.startswith("ev-yol"):
        return "town"
    return "other"


def load_kinds(origin):
    f = os.path.join(ROOT, "cached", "bergama_masterplanbase", "masterplan.json")
    with open(f, encoding="utf-8") as fh:
        M = json.load(fh)
    polys, kinds, order, terr = [], [], [], []
    for n, (k, pieces) in enumerate(M["layers"].items()):
        if k.startswith("agaclar") or k in ("su/su-2/su_bitkii/tas", "su/kaya") or k.startswith("heritage"):
            continue
        kd = kind_of_key(k)
        for pc in pieces:
            if pc[0] not in ("r", "a", "s") or len(pc[4]) < 3:
                continue
            try:
                p = Polygon([(x - origin[0], y - origin[1]) for x, y in pc[4]])
                if not p.is_valid:
                    p = p.buffer(0)
            except Exception:
                continue
            if p.is_empty:
                continue
            polys.append(p)
            kinds.append(kd)
            order.append(n)
            if k.startswith("begum_su_merdiven"):
                terr.append(p)
    return STRtree(polys), polys, kinds, order, terr


# ---------------------------------------------------------------------------------------------- measures
def load(name_or_path):
    f = name_or_path if os.path.isfile(name_or_path) else os.path.join(DUMP_DIR, name_or_path + ".json")
    with open(f, encoding="utf-8") as fh:
        return json.load(fh)


def tag(e):
    return u"%s %s" % (e["guid"][:8], (e.get("eid") or u"").split(u"@")[0])


def corners_under(P, deg=30.0):
    out = []
    for g in getattr(P, "geoms", [P]):
        g = shapely.geometry.polygon.orient(g, 1.0)
        for ring, sign in [(g.exterior, 1.0)] + [(r, -1.0) for r in g.interiors]:
            c = list(ring.coords)[:-1]
            n = len(c)
            if n < 3:
                continue
            for i in range(n):
                a, b, d = c[i - 1], c[i], c[(i + 1) % n]
                v1 = (a[0] - b[0], a[1] - b[1])
                v2 = (d[0] - b[0], d[1] - b[1])
                l1, l2 = math.hypot(*v1), math.hypot(*v2)
                if l1 < 1e-4 or l2 < 1e-4:
                    continue
                cross = (b[0] - a[0]) * (d[1] - b[1]) - (b[1] - a[1]) * (d[0] - b[0])
                ang = math.degrees(math.acos(max(-1.0, min(1.0, (v1[0] * v2[0] + v1[1] * v2[1]) / (l1 * l2)))))
                if ang < deg and cross * sign > 0:     # convex = a tip pointing out
                    out.append((ang, b))
    return out


def analyse(D, origin, KT):
    tree_k, kpolys, kkinds, korder, terr_out = KT
    E = D["elements"]
    R = {"n": Counter(e["type"] for e in E)}
    meshes = [(e, poly_of(e)) for e in E if e["type"] == "Mesh"]
    meshes = [(e, P) for e, P in meshes if P is not None]
    slabs = [(e, poly_of(e)) for e in E if e["type"] == "Slab"]
    slabs = [(e, P) for e, P in slabs if P is not None]
    terrain = [(e, P) for e, P in meshes if e["layer"] == L_TERRAIN]
    river = [(e, P) for e, P in meshes if e["layer"] == L_RIVER]
    covers = [(e, P) for e, P in meshes if e["layer"] in (L_PROP, L_STREETS)]
    pslabs = [(e, P) for e, P in slabs if e["layer"] == L_PROP]
    bslabs = [(e, P) for e, P in slabs if e["layer"] in (L_PROP, L_CANOPY, L_OTHER)]
    S_terr, S_riv, S_cov = Surf(list(terrain)), Surf(list(river)), Surf(list(covers))
    S_slab = Surf(list(bslabs))

    def built(xs, ys, zcap=None, with_slabs=True, with_covers=True):
        best = np.full(len(xs), np.nan)
        for S in [S_terr, S_riv] + ([S_cov] if with_covers else []) + ([S_slab] if with_slabs else []):
            z, _ = S.at(xs, ys, zcap)
            best = np.where(np.isnan(best) | (z > best), z, best) if True else best
            best = np.where(np.isnan(z), np.where(np.isnan(best), np.nan, best), best)
        return best

    def built_fix(xs, ys, zcap=None, with_slabs=True, with_covers=True):
        best = np.full(len(xs), -1e9)
        for S in [S_terr, S_riv] + ([S_cov] if with_covers else []) + ([S_slab] if with_slabs else []):
            z, _ = S.at(xs, ys, zcap)
            best = np.where(~np.isnan(z) & (z > best), z, best)
        return np.where(best < -1e8, np.nan, best)

    built = built_fix
    # kinds of covers
    ckind = []
    for e, P in covers:
        if e["layer"] == L_STREETS:
            ckind.append("street")
            continue
        rp = P.representative_point()
        hit = [i for i in tree_k.query(rp, predicate="intersects")]
        ckind.append(kkinds[min(hit, key=lambda i: kpolys[i].area)] if hit else "other")   # the smallest piece under it
    R["cover_kinds"] = Counter(ckind)
    cpolys = [P for e, P in covers]
    allcov = cpolys + [P for e, P in pslabs]
    tree_c = STRtree(cpolys)
    tree_all = STRtree(allcov)
    riverU = unary_union([P for e, P in river]) if river else None
    R["river_m2"] = riverU.area if riverU is not None else 0.0

    # 1 gaps + 2 steps
    bufs = [P.buffer(0.075) for P in cpolys]
    qa, qb = tree_c.query(cpolys, predicate="dwithin", distance=0.15)
    gaps, steps = [], []
    gp_by = Counter()
    gp_m2 = Counter()
    st_by = Counter()
    for a, b in zip(qa, qb):
        if a >= b:
            continue
        A, B = cpolys[a], cpolys[b]
        G = bufs[a].intersection(bufs[b])
        if G.is_empty:
            continue
        near = tree_all.query(G, predicate="intersects")
        G = G.difference(unary_union([allcov[i] for i in near]))
        pair = u" / ".join(sorted((ckind[a], ckind[b])))
        if G.area > 0.005:
            w = 0.0
            for g in getattr(G, "geoms", [G]):
                if g.geom_type == "Polygon" and g.area > 1e-6:
                    try:
                        w = max(w, 2.0 * g.boundary.distance(polylabel(g, 0.002)))
                    except Exception:
                        pass
            c = G.representative_point()
            gaps.append((G.area, w, c.x, c.y, tag(covers[a][0]), tag(covers[b][0])))
            gp_by[pair] += 1
            gp_m2[pair] += G.area
        if A.distance(B) < 0.02:
            sh = A.boundary.intersection(B.buffer(0.02))
            L = sh.length if not sh.is_empty else 0.0
            if L < 0.10:
                continue
            Ai, Bi = A.buffer(-0.02), B.buffer(-0.02)
            if Ai.is_empty or Bi.is_empty:
                continue
            worst = 0.0
            wpt = None
            for ln in getattr(sh, "geoms", [sh]):
                if ln.geom_type not in ("LineString", "LinearRing") or ln.length < 1e-3:
                    continue
                for s in np.arange(0.0, ln.length + 1e-9, 0.5):
                    p = ln.interpolate(s)
                    pa = nearest_points(Ai, p)[0]
                    pb = nearest_points(Bi, p)[0]
                    if pa.distance(pb) > 0.10:
                        continue
                    za, _ = S_cov.at([pa.x], [pa.y])
                    zb, _ = S_cov.at([pb.x], [pb.y])
                    if np.isnan(za[0]) or np.isnan(zb[0]):
                        continue
                    dz = abs(za[0] - zb[0])
                    if dz > worst:
                        worst, wpt = dz, p
            if worst > 0.03:
                steps.append((worst, wpt.x, wpt.y, tag(covers[a][0]), tag(covers[b][0]), pair))
                st_by[pair] += 1
    R["gaps"] = sorted(gaps, reverse=True)
    R["gaps_by"] = gp_by
    R["gaps_m2_by"] = gp_m2
    R["steps"] = sorted(steps, reverse=True)
    R["steps_by"] = st_by

    # 3 bike jogs
    bike = [cpolys[i] for i, k in enumerate(ckind) if k == "bike"]
    jogs = []
    if bike:
        U = unary_union(bike)
        N = U.buffer(0.5, join_style=2).buffer(-0.5, join_style=2).difference(U)
        for g in getattr(N, "geoms", [N]):
            if g.geom_type != "Polygon" or g.area < 0.005:
                continue
            r = g.minimum_rotated_rectangle
            cc = list(r.exterior.coords)
            side = min(math.dist(cc[0], cc[1]), math.dist(cc[1], cc[2]))
            if side > 0.10:
                jogs.append((side, g.centroid.x, g.centroid.y, g.area))
    R["jogs"] = sorted(jogs, reverse=True)

    # 4 spikes + 5 terraces
    rows = []
    tree_t = STRtree([p.buffer(0.5) for p in terr_out]) if terr_out else None
    for e, P in pslabs:
        if tree_t is not None and len(tree_t.query(P.representative_point(), predicate="intersects")):
            rows.append((e, P))
    rowset = set(id(e) for e, P in rows)
    sp_all, sp_rows = [], []
    for e, P in covers + pslabs:
        for ang, b in corners_under(P):
            sp_all.append((ang, b[0], b[1], tag(e)))
            if id(e) in rowset:
                sp_rows.append((ang, b[0], b[1], tag(e)))
    R["spikes"] = sorted(sp_all)
    R["spikes_rows"] = sorted(sp_rows)
    terr = []
    if rows:
        U = unary_union([P.buffer(0.01) for e, P in rows])
        groups = defaultdict(list)
        for e, P in rows:
            for gi, g in enumerate(getattr(U, "geoms", [U])):
                if g.intersects(P.representative_point()):
                    groups[gi].append((e, P))
                    break
        for gi, rs in groups.items():
            T = unary_union([P for e, P in rs])
            top_e, top_P = max(rs, key=lambda r: r[0]["d"].get("level") or 0.0)
            top = top_e["d"].get("level") or 0.0
            back = top_P.boundary.intersection(T.boundary.buffer(0.02))
            diffs, bare, bare_pts = [], 0, []
            for ln in getattr(back, "geoms", [back]):
                if ln.is_empty or ln.geom_type not in ("LineString", "LinearRing", "Polygon", "MultiPolygon"):
                    continue
                ln = ln.exterior if ln.geom_type == "Polygon" else ln
                for s in np.arange(0.0, ln.length, 0.5):
                    p = ln.interpolate(s)
                    q = nearest_points(T.buffer(-0.01), p)[0] if not T.buffer(-0.01).is_empty else None
                    if q is None or q.distance(p) < 1e-6:
                        continue
                    ux, uy = (p.x - q.x) / q.distance(p), (p.y - q.y) / q.distance(p)
                    o = Point(p.x + 0.30 * ux, p.y + 0.30 * uy)
                    if T.contains(o):
                        continue
                    zc, _ = S_cov.at([o.x], [o.y])
                    if not np.isnan(zc[0]):
                        diffs.append(top - zc[0])
                    cov = False
                    for dd in (0.05, 0.10, 0.15, 0.20):
                        oo = Point(p.x + dd * ux, p.y + dd * uy)
                        if len(tree_all.query(oo, predicate="intersects")) and not T.contains(oo):
                            cov = True
                            break
                    if not cov:
                        bare += 1
                        bare_pts.append((p.x, p.y))
            openr = []
            for e, P in rs:
                bot = (e["d"].get("level") or 0.0) - (e["d"].get("thickness") or 0.0)
                x0, y0, x1, y1 = P.bounds
                gx, gy = np.meshgrid(np.arange(x0 + 0.25, x1, 0.5), np.arange(y0 + 0.25, y1, 0.5))
                gx, gy = gx.ravel(), gy.ravel()
                inn = shapely.contains_xy(P, gx, gy)
                if not inn.any():
                    c = P.representative_point()
                    gx, gy = np.array([c.x]), np.array([c.y])
                else:
                    gx, gy = gx[inn], gy[inn]
                g = built(gx, gy, np.full(len(gx), bot + 0.001), with_slabs=False)
                ok = ~np.isnan(g)
                if ok.any():
                    hmax = float(np.max(bot - g[ok]))
                    if hmax > 0.05:
                        k = int(np.argmax(np.where(ok, bot - g, -1e9)))
                        openr.append((hmax, gx[k], gy[k], tag(e)))
            c = T.centroid
            terr.append(dict(x=c.x, y=c.y, rows=len(rs), top=top,
                             med=(float(np.median(diffs)) if diffs else None),
                             mx=(float(max(diffs, key=abs)) if diffs else None), n=len(diffs),
                             bare=bare, bare_pts=bare_pts[:3], open=sorted(openr, reverse=True)))
    R["terraces"] = sorted(terr, key=lambda t: (t["x"], t["y"]))

    # 6 river side
    bands = [0.0, 0.0, 0.0, 0.0]
    faces = []
    walls_out = []
    if riverU is not None and not riverU.is_empty:
        Rp = shapely.prepared.prep(riverU)
        zone = riverU.buffer(50.0)
        for e, P in covers + pslabs:
            if not P.intersects(zone):
                continue
            Pin = P.buffer(-0.02)
            for g in getattr(P, "geoms", [P]):
                for ring in [g.exterior] + list(g.interiors):
                    for s in np.arange(0.25, ring.length, 0.5):
                        p = ring.interpolate(s)
                        if Rp.contains(p):
                            continue
                        dr = riverU.distance(p)
                        if dr > 50.0:
                            continue
                        q = nearest_points(Pin, p)[0] if not Pin.is_empty else None
                        if q is None or q.distance(p) < 1e-6:
                            continue
                        ux, uy = (p.x - q.x) / q.distance(p), (p.y - q.y) / q.distance(p)
                        pin = Point(p.x - 0.02 * ux, p.y - 0.02 * uy)
                        pout = Point(p.x + 0.02 * ux, p.y + 0.02 * uy)
                        if riverU.distance(pout) >= riverU.distance(pin):
                            continue
                        if e["type"] == "Mesh":
                            zi, _ = S_cov.at([pin.x], [pin.y])
                            zi = zi[0]
                        else:
                            zi = e["d"].get("level") or 0.0
                        zo = built([pout.x], [pout.y])[0]
                        if np.isnan(zi) or np.isnan(zo):
                            continue
                        h = zi - zo
                        if h <= 0.005:
                            continue
                        bands[0 if h <= 0.1 else 1 if h <= 0.5 else 2 if h <= 1.0 else 3] += 0.5
                        faces.append((h, p.x, p.y, tag(e)))
        for e in E:
            if e["type"] != "Wall" or e["layer"] not in (L_PROP, L_OTHER):
                continue
            d = e["d"]
            if "begCoordinate" not in d:
                continue
            a, b = d["begCoordinate"], d["endCoordinate"]
            m = Point((a["x"] + b["x"]) / 2, (a["y"] + b["y"]) / 2)
            dr = riverU.distance(m)
            if dr > 30.0:
                continue
            L = math.hypot(b["x"] - a["x"], b["y"] - a["y"])
            if L < 1e-3:
                continue
            nx, ny = -(b["y"] - a["y"]) / L, (b["x"] - a["x"]) / L
            p1, p2 = Point(m.x + 0.5 * nx, m.y + 0.5 * ny), Point(m.x - 0.5 * nx, m.y - 0.5 * ny)
            land = p1 if riverU.distance(p1) > riverU.distance(p2) else p2
            zl, _ = S_cov.at([land.x], [land.y])
            top = (d.get("zCoordinate") or d.get("bottomOffset") or 0.0) + (d.get("height") or 0.0)
            if np.isnan(zl[0]):
                continue
            h = top - zl[0]
            if h > 0.05:
                walls_out.append((h, m.x, m.y, tag(e), dr))
    R["river_bands"] = bands
    R["faces"] = sorted(faces, reverse=True)
    R["walls"] = sorted(walls_out, reverse=True)

    # 8 objects
    kinds = {"BGA Reed": "reeds", "BGA Boulder": "boulders", "Outdoor Bench": "benches", "Tree Model Detailed": "trees",
             "Pine Tree Model": "trees"}
    ob = defaultdict(list)
    objs = [e for e in E if e["type"] == "Object" and kinds.get(e["d"].get("libPart"))]
    if objs:
        xs = np.array([e["d"]["origin"]["x"] for e in objs])
        ys = np.array([e["d"]["origin"]["y"] for e in objs])
        zs = np.array([e["d"]["origin"]["z"] for e in objs])
        g = built(xs, ys, zs + 0.5)
        for e, z0, gz, x, y in zip(objs, zs, g, xs, ys):
            k = kinds[e["d"]["libPart"]]
            ob[k + "_n"].append(1)
            if not np.isnan(gz) and abs(z0 - gz) > 0.05:
                ob[k].append((round(float(z0 - gz), 3), float(x), float(y), tag(e)))
    cols = [e for e in E if e["type"] == "Column" and e["layer"] == L_CANOPY and "origin" in e["d"]]
    piers = {}
    for e in cols:
        o = e["d"]["origin"]
        key = (round(o["x"] / 0.3), round(o["y"] / 0.3))
        bz = e["d"].get("bottomOffset")
        bz = o.get("z") if bz is None else bz
        if bz is None:
            continue
        if key not in piers or bz < piers[key][0]:
            piers[key] = (bz, o["x"], o["y"], e)
    for k_, (bz, x, y, e) in piers.items():
        gz = built(np.array([x]), np.array([y]), np.array([bz + 0.5]))[0]
        ob["piers_n"].append(1)
        if not np.isnan(gz) and abs(bz - gz) > 0.05:
            ob["piers"].append((round(float(bz - gz), 3), x, y, tag(e)))
    R["objects"] = ob

    # 9 bridge
    roofs = [e for e in E if e["type"] == "Roof"]
    br = [e for e in roofs if e["guid"].upper().startswith("13283684")]
    R["bridge_raw"] = br[0] if br else None
    R["_roofs"] = roofs
    R["_built"] = built
    R["_terrain"] = S_terr
    R["_cov"] = S_cov
    R["_river"] = riverU
    return R


def bridge_ends(e, built):
    """v2.1 (JOB 31): the deck TOP = the roof plane (level + tan(angle) x distance from the pivot line, which is the
    roof's bottom: AcBuild sends bottom heights) + thickness / cos(angle); the ends as AcBuild's _br_slope takes them:
    long axis = the longest outline side, end points = outline points within 1.0 m of each end; per end the point
    whose built surface 0.5 m beyond (along the axis) differs most from the deck top"""
    d = e["d"]
    P = poly_of(e)
    if P is None or "pivotLine" not in d:
        return None
    pv = d["pivotLine"]
    a, b = pv["begin"], pv["end"]
    L = math.hypot(b["x"] - a["x"], b["y"] - a["y"]) or 1.0
    nx, ny = -(b["y"] - a["y"]) / L, (b["x"] - a["x"]) / L
    c = P.centroid
    if (c.x - a["x"]) * nx + (c.y - a["y"]) * ny < 0:
        nx, ny = -nx, -ny
    ang = d.get("angle") or 0.0
    tg = math.tan(ang)
    th = (d.get("thickness") or 0.0) / math.cos(ang)

    def ztop(x, y):
        return (d.get("level") or 0.0) + tg * ((x - a["x"]) * nx + (y - a["y"]) * ny) + th

    H = list(P.exterior.coords)[:-1]
    e_ = max(((H[i - 1], H[i]) for i in range(len(H))), key=lambda ab: math.dist(ab[0], ab[1]))
    Le = math.dist(e_[0], e_[1]) or 1e-9
    u = ((e_[1][0] - e_[0][0]) / Le, (e_[1][1] - e_[0][1]) / Le)
    cx, cy = sum(q[0] for q in H) / len(H), sum(q[1] for q in H) / len(H)
    ts = [(q[0] - cx) * u[0] + (q[1] - cy) * u[1] for q in H]
    t0, t1 = min(ts), max(ts)
    out = []
    for sel, s_ in (([q for q, t in zip(H, ts) if t <= t0 + 1.0], -1.0), ([q for q, t in zip(H, ts) if t >= t1 - 1.0], 1.0)):
        best = None
        for x, y in sel:
            bx, by = x + u[0] * s_ * 0.5, y + u[1] * s_ * 0.5
            g = built(np.array([bx]), np.array([by]), np.array([ztop(x, y) + 2.0]))[0]
            rec = dict(x=x, y=y, deck=ztop(x, y), beyond=None if np.isnan(g) else float(g))
            if best is None or (rec["beyond"] is not None and (best["beyond"] is None or
                                                                abs(rec["deck"] - rec["beyond"]) > abs(best["deck"] - best["beyond"]))):
                best = rec
        if best is not None:
            out.append(best)
    return out


def shore(Rb, Ra):
    riv = Ra["_river"]
    if riv is None:
        return []
    z0 = riv.buffer(30.0).difference(riv)
    x0, y0, x1, y1 = z0.bounds
    gx, gy = np.meshgrid(np.arange(x0, x1, 2.0), np.arange(y0, y1, 2.0))
    gx, gy = gx.ravel(), gy.ravel()
    inn = shapely.contains_xy(z0, gx, gy)
    gx, gy = gx[inn], gy[inn]
    zb, _ = Rb["_terrain"].at(gx, gy)
    za, _ = Ra["_terrain"].at(gx, gy)
    ok = ~np.isnan(zb) & ~np.isnan(za)
    d = np.where(ok, za - zb, 0.0)
    out = []
    for lab, idx in (("cut", np.argsort(d)[:5]), ("fill", np.argsort(-d)[:5])):
        for i in idx:
            if not ok[i]:
                continue
            p = Point(gx[i], gy[i])
            q = nearest_points(riv, p)[0]
            L = p.distance(q)
            prof = []
            for s in np.arange(0.0, L + 2.0, 2.0):
                t = min(s / L, 1.0) if L > 0 else 1.0
                x, y = p.x + (q.x - p.x) * t, p.y + (q.y - p.y) * t
                b_, _ = Rb["_terrain"].at([x], [y])
                a_, _ = Ra["_terrain"].at([x], [y])
                c_, _ = Ra["_cov"].at([x], [y])
                prof.append((round(s, 1), None if np.isnan(b_[0]) else round(float(b_[0]), 2),
                             None if np.isnan(a_[0]) else round(float(a_[0]), 2),
                             None if np.isnan(c_[0]) else round(float(c_[0]), 2)))
            out.append((lab, float(d[i]), float(gx[i]), float(gy[i]), round(L, 1), prof))
    return out, int(ok.sum()), int((np.abs(d) > 0.10).sum())


def f3(v):
    return u"-" if v is None else u"%.3f" % v


def compare(before, after, label):
    origin = [30300.0, 31800.0]
    try:
        with open(os.path.join(ROOT, "cached", "bergama_archicad_proposal", "acbuild.json"), encoding="utf-8") as fh:
            origin = json.load(fh)["origin"]
    except Exception:
        pass
    KT = load_kinds(origin)
    Db, Da = load(before), load(after)
    Rb = analyse(Db, origin, KT)
    Ra = analyse(Da, origin, KT)
    L = []
    w = L.append
    w(u"BGA sweep %s, %s: before %s, after %s (origin %s; coordinates in project metres, survey = + origin)" % (
        VERSION, time.strftime("%Y-%m-%d %H:%M"), Db.get("project"), Da.get("project"), origin))
    w(u"methods: see the head of scripts\\bga_sweep_v2_1.py (new tool; not the Desktop's bga_sweep_v1 methods)")
    w(u"")
    w(u"%-58s %14s %14s" % (u"measure", u"before", u"after"))

    def row(name, b, a):
        w(u"%-58s %14s %14s" % (name, b, a))

    for t in TYPES:
        row(u"elements: %s" % t, Rb["n"].get(t, 0), Ra["n"].get(t, 0))
    row(u"cover kinds (masterplan lookup)", u"", u"")
    for k in sorted(set(Rb["cover_kinds"]) | set(Ra["cover_kinds"])):
        row(u"  %s" % k, Rb["cover_kinds"].get(k, 0), Ra["cover_kinds"].get(k, 0))
    for R in (Rb, Ra):
        R["gm2"] = sum(g[0] for g in R["gaps"])
        R["gw"] = max([g[1] for g in R["gaps"]] or [0.0])
    row(u"1 gaps: pairs over 0.005 m2", len(Rb["gaps"]), len(Ra["gaps"]))
    row(u"1 gaps: total m2", u"%.2f" % Rb["gm2"], u"%.2f" % Ra["gm2"])
    row(u"1 gaps: max width m", u"%.3f" % Rb["gw"], u"%.3f" % Ra["gw"])
    for k in sorted(set(Rb["gaps_by"]) | set(Ra["gaps_by"])):
        row(u"  %s (pairs / m2)" % k, u"%d / %.2f" % (Rb["gaps_by"].get(k, 0), Rb["gaps_m2_by"].get(k, 0.0)),
            u"%d / %.2f" % (Ra["gaps_by"].get(k, 0), Ra["gaps_m2_by"].get(k, 0.0)))
    row(u"2 steps: touching pairs with a step over 0.03 m", len(Rb["steps"]), len(Ra["steps"]))
    row(u"2 steps: max m", f3(Rb["steps"][0][0] if Rb["steps"] else None), f3(Ra["steps"][0][0] if Ra["steps"] else None))
    for k in sorted(set(Rb["steps_by"]) | set(Ra["steps_by"])):
        row(u"  %s" % k, Rb["steps_by"].get(k, 0), Ra["steps_by"].get(k, 0))
    row(u"3 bike jogs over 0.10 m", len(Rb["jogs"]), len(Ra["jogs"]))
    row(u"3 bike jogs: max sideways m", f3(Rb["jogs"][0][0] if Rb["jogs"] else None), f3(Ra["jogs"][0][0] if Ra["jogs"] else None))
    row(u"4 spike tips under 30 deg (covers + proposal slabs)", len(Rb["spikes"]), len(Ra["spikes"]))
    row(u"4   of them on terrace row slabs", len(Rb["spikes_rows"]), len(Ra["spikes_rows"]))
    for R in (Rb, Ra):
        R["t_open"] = sum(len(t["open"]) for t in R["terraces"])
        R["t_bare"] = sum(t["bare"] for t in R["terraces"])
    row(u"5 terraces (groups of touching row slabs)", len(Rb["terraces"]), len(Ra["terraces"]))
    row(u"5 rows with an open underside (> 0.05 m)", Rb["t_open"], Ra["t_open"])
    row(u"5 back-edge samples with bare ground > 0.20 m", Rb["t_bare"], Ra["t_bare"])
    row(u"6 river faces 0-0.1 m (m)", u"%.1f" % Rb["river_bands"][0], u"%.1f" % Ra["river_bands"][0])
    row(u"6 river faces 0.1-0.5 m (m)", u"%.1f" % Rb["river_bands"][1], u"%.1f" % Ra["river_bands"][1])
    row(u"6 river faces 0.5-1 m (m)", u"%.1f" % Rb["river_bands"][2], u"%.1f" % Ra["river_bands"][2])
    row(u"6 river faces over 1 m (m)", u"%.1f" % Rb["river_bands"][3], u"%.1f" % Ra["river_bands"][3])
    row(u"6 walls within 30 m of the river over the promenade", len(Rb["walls"]), len(Ra["walls"]))
    row(u"6 walls: max height over the promenade m", f3(Rb["walls"][0][0] if Rb["walls"] else None),
        f3(Ra["walls"][0][0] if Ra["walls"] else None))
    for k in ("reeds", "boulders", "benches", "trees", "piers"):
        b, a = Rb["objects"].get(k, []), Ra["objects"].get(k, [])
        row(u"8 %s over / under the built surface > 0.05 m (of n)" % k,
            u"%d / %d (%d)" % (sum(1 for x in b if x[0] > 0), sum(1 for x in b if x[0] < 0), len(Rb["objects"].get(k + "_n", []))),
            u"%d / %d (%d)" % (sum(1 for x in a if x[0] > 0), sum(1 for x in a if x[0] < 0), len(Ra["objects"].get(k + "_n", []))))
        row(u"8 %s: worst m" % k, f3(max([x[0] for x in b], key=abs) if b else None), f3(max([x[0] for x in a], key=abs) if a else None))
    w(u"")
    w(u"WORST SPOTS (3 per measure; x, y project m; ids = guid prefix + Element ID head)")
    for nm, key, fmt in (("1 gaps", "gaps", lambda g: u"%.3f m2 w %.3f m at %.2f, %.2f: %s | %s" % g),
                         ("2 steps", "steps", lambda g: u"%.3f m at %.2f, %.2f: %s | %s (%s)" % g),
                         ("3 jogs", "jogs", lambda g: u"%.3f m at %.2f, %.2f (notch %.3f m2)" % g),
                         ("4 spikes", "spikes", lambda g: u"%.1f deg at %.2f, %.2f: %s" % g),
                         ("4 spikes on rows", "spikes_rows", lambda g: u"%.1f deg at %.2f, %.2f: %s" % g),
                         ("6 river faces", "faces", lambda g: u"%.3f m at %.2f, %.2f: %s" % g),
                         ("6 walls", "walls", lambda g: u"%.3f m at %.2f, %.2f: %s (%.1f m from the river)" % g)):
        for lab, R in (("before", Rb), ("after", Ra)):
            w(u"%s %s: %s" % (nm, lab, u"; ".join(fmt(g) for g in R[key][:3]) or u"none"))
    for k in ("reeds", "boulders", "benches", "trees", "piers"):
        for lab, R in (("before", Rb), ("after", Ra)):
            xs = sorted(R["objects"].get(k, []), key=lambda x: -abs(x[0]))[:3]
            w(u"8 %s %s: %s" % (k, lab, u"; ".join(u"%+.3f m at %.2f, %.2f: %s" % x for x in xs) or u"none"))
    w(u"")
    w(u"5 TERRACES (after; before in brackets where the same place): x, y, rows, top, top - paving 0.3 m behind "
      u"(median / max, samples), bare samples, open rows (worst)")
    tb = {(round(t["x"]), round(t["y"])): t for t in Rb["terraces"]}
    for t in Ra["terraces"]:
        o = min(Rb["terraces"], key=lambda u: math.hypot(u["x"] - t["x"], u["y"] - t["y"])) if Rb["terraces"] else None
        if o is not None and math.hypot(o["x"] - t["x"], o["y"] - t["y"]) > 5.0:
            o = None
        w(u"  %.1f, %.1f: %d rows, top %.3f, %s / %s (%d), bare %d, open %d%s%s" % (
            t["x"], t["y"], t["rows"], t["top"], f3(t["med"]), f3(t["mx"]), t["n"], t["bare"], len(t["open"]),
            (u" worst %.3f at %.2f, %.2f %s" % t["open"][0]) if t["open"] else u"",
            (u"   [before: %s / %s, bare %d, open %d]" % (f3(o["med"]), f3(o["mx"]), o["bare"], len(o["open"]))) if o else u""))
    w(u"")
    w(u"7 SHORE GRADE (terrain after - before on a 2 m grid within 30 m of the after river)")
    sh = shore(Rb, Ra)
    if sh:
        spots, n_ok, n_moved = sh
        w(u"  %d grid points compared, %d moved over 0.10 m" % (n_ok, n_moved))
        for lab, d, x, y, L_, prof in spots:
            w(u"  %s %+.3f m at %.2f, %.2f (survey %.2f, %.2f), %.1f m from the river; profile to the river "
              u"(s m: before / after terrain / after cover): %s" % (lab, d, x, y, x + origin[0], y + origin[1], L_,
                                                                   u"; ".join(u"%s: %s/%s/%s" % p for p in prof[:16])))
    w(u"")
    w(u"9 BRIDGE 13283684")
    bb = Rb.get("bridge_raw")
    if bb is not None:
        P0 = poly_of(bb)
        cand = sorted(Ra["_roofs"], key=lambda e: (poly_of(e).centroid.distance(P0.centroid) if poly_of(e) is not None and P0 is not None else 1e9))
        ba = cand[0] if cand else None
        for lab, e, R in (("before", bb, Rb), ("after", ba, Ra)):
            if e is None:
                w(u"  %s: none" % lab)
                continue
            ends = bridge_ends(e, R["_built"])
            w(u"  %s: %s %s, angle %.5f rad, level %.3f: %s" % (lab, e["guid"], e.get("eid"), e["d"].get("angle") or 0.0,
                                                              e["d"].get("level") or 0.0, u"; ".join(
                u"end %.2f, %.2f deck top %.3f, built 0.5 m beyond %s" % (q["x"], q["y"], q["deck"], f3(q["beyond"])) for q in ends or [])))
    else:
        w(u"  roof 13283684 not in the before file")
    txt = u"\n".join(L) + u"\n"
    os.makedirs(LOG_DIR, exist_ok=True)
    f = os.path.join(LOG_DIR, u"check_%s.txt" % label)
    with open(f, "w", encoding="utf-8") as fh:
        fh.write(txt)
    flags = {"gaps": [(g[2], g[3], g[4], g[5]) for g in Ra["gaps"]],
             "steps": [(g[1], g[2], g[3], g[4]) for g in Ra["steps"]],
             "spikes": [(g[1], g[2], g[3]) for g in Ra["spikes"]],
             "faces": [(g[1], g[2], g[3]) for g in Ra["faces"] if g[0] > 0.1],
             "walls": [(g[1], g[2], g[3]) for g in Ra["walls"]],
             "objects": [(x[1], x[2], x[3]) for k in ("reeds", "boulders", "benches", "trees", "piers") for x in Ra["objects"].get(k, [])],
             "open_rows": [(o[1], o[2], o[3]) for t in Ra["terraces"] for o in t["open"]],
             "jogs": [(g[1], g[2]) for g in Ra["jogs"]]}
    with open(os.path.join(DUMP_DIR, u"flags_%s.json" % label), "w", encoding="utf-8") as fh:
        json.dump(flags, fh)
    print(txt)
    print(u"written: %s" % f)


def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__)
        return
    if a[0] == "dump":
        dump(a[1])
    elif a[0] == "run":
        lab = a[3] if len(a) > 3 else time.strftime("sweep_%Y-%m-%d_%H%M")
        nb = os.path.splitext(os.path.basename(a[1]))[0]
        na = os.path.splitext(os.path.basename(a[2]))[0]
        open_dump_quit(a[1], nb)
        open_dump_quit(a[2], na)
        compare(nb, na, lab)
    elif a[0] == "compare":
        compare(a[1], a[2], a[3] if len(a) > 3 else time.strftime("sweep_%Y-%m-%d_%H%M"))


if __name__ == "__main__":
    main()
