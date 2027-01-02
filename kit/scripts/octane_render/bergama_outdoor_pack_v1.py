# -*- coding: utf-8 -*-
"""Bergama: ground, houses, canopy, trees and furniture around one building -> one small file for the outdoor renders.  v1, 28 Dec 2026.  Plain Python with numpy and shapely, runs beside the project files.
Run     python bergama_outdoor_pack_v1.py n6|n6_cafe|hub_hall|begum_hall <out folder>        n6_cafe = what the windows of the cafe show: both banks, the river as in autumn
Writes  <out>/outdoor_n6.npz (per surface: v = corner points, t = triangles) and outdoor_n6.json (places of trees, plants, furniture)
Pavers near the camera are single blocks of 30 x 15 cm in running bond (Aras 28 Dec: "every single unit should be casting its own shadow"), 3 cm deep joints; the flat paving below them lies 3 cm lower.
Works when it prints no FLAG line.
Coordinates: metres of the building's .glb, z = height above floor 0.  The river (water, bed, river walls) is left out: river pictures wait for the water tool."""
import collections, json, lzma, math, os, pickle, re, sys
import numpy as np
import shapely
from shapely.geometry import Polygon
P = "/mnt/project-files/"
F = P + "final_review_2026-12-23/master_fix/"
# survey E, N, turn, height of floor 0; model -> .glb shift; surroundings with the paving cut to the building; its frame in model metres
B = {"n6": ((30887.153, 31207.937, 325.1244, 50.20), (-7, 30), P + "building_context_2026-12-27/lists_n6_v20/CTX_N6.json", (4.9, -33.2, 123.7, 23.5))}
B["n6_cafe"] = B["n6"]
_S = P + "building_context_2026-12-27/lists_small/"
B["hub_hall"] = ((29695.203, 32668.687, 310.094, 81.915), (-24, 2), _S + "CTX_HUB.json", (20.9, -4.7, 109.6, 34.7))
B["begum_hall"] = ((30523.937, 31516.079, 321.588, 54.479), (-54, 77), _S + "CTX_BEGUM.json", (49.3, -80.8, 144.8, -41.2))
# whole places from site file 28c (29 Dec): the building's frame in the survey, no cut-out; canopies from the list of the building's surroundings
L_ = P + "building_context_2026-12-27/lists/CTX_%s.json"
PLACE = {"hub": ((29695.203, 32668.687, 310.094, 81.915), (-24, 2), L_ % "HUB", None), "begum": ((30523.937, 31516.079, 321.588, 54.479), (-54, 77), L_ % "BEGUM", None),
         "n6": (B["n6"][0], (-7, 30), "", None)}          # with the yard canopy of the canopy list
VIEWS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "outdoor_places_v1.json")))      # name -> place, camera of the paver blocks
if sys.argv[1] in VIEWS:
    B[sys.argv[1]] = PLACE[VIEWS[sys.argv[1]]["place"]] if VIEWS[sys.argv[1]]["place"] in PLACE else ((*VIEWS[sys.argv[1]]["survey"],), (0, 0), "", None)
KEY, OUT = sys.argv[1:3]
(E, N, TURN, Z0), (SX, SY), CTX, WIN = B[KEY]
C, S = math.cos(math.radians(TURN)), math.sin(math.radians(TURN))
CAM = {"n6": (58.0, 2.0, 72.0, 34.0, 50.0, 62.0), "n6_cafe": (22.6, 42.4, 9.0, 35.5, 48.0, 50.0), "hub_hall": (65.9, 18.3, 78.5, 8.0, 50.0, 40.0), "begum_hall": (6.8, 9.6, 30.0, 9.0, 50.0, 40.0)}.get(KEY) or (*VIEWS[KEY]["cam"], 58.0, VIEWS[KEY].get("pave", 45.0))                  # eye, point looked at, half angle of the block field, how far it goes (m)
NEAR, FAR = (170.0, 430.0) if KEY == "n6" else (330.0, 700.0)      # metres round the middle of the building: site, old town
MID = np.array([50.0, 24.0] if KEY == "n6" else CAM[:2])
SOUTH = -18.0 if KEY == "n6" else -1e9                      # the yard looks away from the river; the cafe sees over it
ROOM = KEY != "n6"
WHOLE = KEY in VIEWS
ROLE = [("Bergama water", "river"), ("river bed", "riverbed"), ("rubble", "oldstone"), ("roadway", "asphalt"), ("cycle path", "cycle"), ("park green", "lawn"), ("kerb granite", "kerb"), ("concrete pavers", "pavers"), ("quay paving", "quay"), ("stepped terrace", "step"), ("timber deck", "timber"), ("ground", "ground"), ("retaining wall", "wall"),
        ("road surface", "asphalt"), ("bridge stone", "oldstone"), ("clay tile", "rooftile"), ("gravel", "gravelroof"), ("stair", "step"), ("historic red", "house_red"), ("traditional", "house_c"), ("apartment", "house_a"), ("large / public", "house_b"),
        ("planned low-rise", "house_a"), ("gecekondu", "house_b"), ("floor|Concrete - Structural", "concrete"), ("CLT", "canopy_wood"), ("Steel|Aluminium", "canopy_steel"), ("Glass", "glass")]
V, T, NV = collections.defaultdict(list), collections.defaultdict(list), collections.Counter()


def world(p):
    p = np.asarray(p, float)
    x, y = p[:, 0] - (E - 30300), p[:, 1] - (N - 31800)
    return np.stack([x * C + y * S + SX, -x * S + y * C + SY, p[:, 2] - Z0], 1)


def glb(path):
    """(name, points with z up, triangles) of every piece of a model export"""
    b = open(path, "rb").read(); k = int.from_bytes(b[12:16], "little"); g = json.loads(b[20:20 + k]); b = b[28 + k:]

    def acc(i):
        a = g["accessors"][i]; w = g["bufferViews"][a["bufferView"]]
        d, c = {5126: "<f4", 5125: "<u4", 5123: "<u2"}[a["componentType"]], {"SCALAR": 1, "VEC3": 3}[a["type"]]
        return np.frombuffer(b, d, a["count"] * c, w.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, c)
    for q in g["nodes"]:
        if "mesh" in q:
            assert not set(q) & {"matrix", "rotation", "scale"}, "node is turned: " + q["name"]
            for m in g["meshes"][q["mesh"]]["primitives"]:
                v = acc(m["attributes"]["POSITION"]).astype(float) + q.get("translation", (0, 0, 0))
                yield q["name"], np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1), acc(m["indices"]).reshape(-1, 3).astype(int)


def tri(v, ring, holes):
    """triangles of one polygon that keep its facing"""
    a = v[ring]
    n = np.cross(a - a[0], np.roll(a, -1, 0) - a[0]).sum(0)
    if len(ring) == 3 and not holes:
        return [ring]
    k = [j for j in range(3) if j != int(np.abs(n).argmax())]
    at = {}
    for j in [*ring, *(q for h in holes for q in h)]:
        at.setdefault((round(v[j][k[0]], 6), round(v[j][k[1]], 6)), j)
    out = []
    try:
        for g in shapely.constrained_delaunay_triangles(Polygon(v[ring][:, k], [v[h][:, k] for h in holes])).geoms:
            t = [at[(round(x, 6), round(y, 6))] for x, y in list(g.exterior.coords)[:3]]
            out.append(t if np.cross(v[t[1]] - v[t[0]], v[t[2]] - v[t[0]]) @ n > 0 else t[::-1])
    except Exception:
        BAD[0] += 1
    return out


BAD = [0]


def add(mat, v, polys, group=""):
    r = next((q for p, q in ROLE if re.search(p, mat or "", re.I)), None)
    if r is None:
        print("FLAG no surface for", mat); return
    t = [q for p in polys for q in tri(v, p[0], p[1])]
    if t:
        r = group + r
        V[r].append(v); T[r].append(np.array(t) + NV[r]); NV[r] += len(v)


def bodies(e):
    for b in e["bodies"]:
        if b["vertices"]:
            v = world([(q["x"], q["y"], q["z"]) for q in b["vertices"]])
            yield v, [(q["vertexIds"], [h.get("vertexIds") if isinstance(h, dict) else h for h in q.get("holes", [])]) for q in b["polygons"]]


def lay_flat(i):
    """top surface of a cover of the list: outline, holes, inner points"""
    r = [i["outline"], *i["holes"]]
    p = [q for k in r for q in k] + i["points"] + [q for l in i.get("lines", []) for q in l]
    v = np.array(p, float) + (SX, SY, 0)
    g, at = shapely.Polygon(v[:len(r[0]), :2], [np.array(h, float)[:, :2] + (SX, SY) for h in r[1:]]).buffer(0), {}
    for j, q in enumerate(v):
        at.setdefault((round(q[0], 4), round(q[1], 4)), j)
    from shapely.ops import triangulate
    D = shapely.delaunay_triangles(shapely.MultiPoint(v[:, :2]))
    rim, out, extra = shapely.constrained_delaunay_triangles(g), [], []
    if len(i["points"]) + len(i.get("lines", [])) == 0:
        D = rim
    from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
    near = NearestNDInterpolator(v[:, :2], v[:, 2])
    try:
        lin = LinearNDInterpolator(v[:, :2], v[:, 2])
    except Exception:
        lin = near
    for t in D.geoms:                                       # triangles over the rim are cut there
        for q in (getattr(k, "geoms", [k]) for k in [t.intersection(g)]):
            for h in q:
                if h.geom_type != "Polygon" or h.area < 1e-5:
                    continue
                for w in (shapely.constrained_delaunay_triangles(h).geoms if len(h.exterior.coords) > 4 else [h]):
                    c = shapely.orient_polygons(w).exterior.coords[:3]
                    extra += [(x, y, at.get((round(x, 4), round(y, 4)))) for x, y in c]
    z = []
    for x, y, j in extra:
        u = v[j][2] if j is not None else float(lin(x, y))
        z.append((x, y, u if u == u else float(near(x, y))))
    a = np.array(z)
    return a, [([k, k + 1, k + 2], []) for k in range(0, len(a), 3)]


# 1 surroundings of the building, paving cut to its outline, canopy 11
J = json.load(open(CTX)) if CTX else {"covers": [], "plates": [], "wall_morphs": []}
if WHOLE:
    J = {"covers": [], "plates": [], "wall_morphs": [i for i in J["wall_morphs"] if re.match("CLT|Steel|Glass|Concrete - Structural", i["material"])]}
    WIN = (1e6, 1e6, 1e6 + 1, 1e6 + 1)
DEEP, LONG, WIDE, GAP = .03, .30, .15, .008
quay, flat = [], []                                                    # paving of the frame: (outline, corner points, triangles)
for i in J["covers"]:
    v, t = lay_flat(i)
    if "pavers" in i["material"]:
        flat.append((v.copy(), np.arange(len(v)).reshape(-1, 3)))
        v[:, 2] -= DEEP
    add(i["material"], v, t)
for i in J["plates"]:
    v = np.array([(x, y) for x, y in i["outline"]], float) + (SX, SY)
    n = len(v)
    q = np.vstack([np.c_[v, np.full(n, i["z"])], np.c_[v, np.full(n, i["z"] - i["thickness"])]])
    if i["slope"]:
        print("FLAG sloped plate drawn level:", i["id"])
    o = list(range(n)) if Polygon(v).exterior.is_ccw else list(range(n))[::-1]
    add(i["material"], q, [(o, []), ([k + n for k in o[::-1]], [])] + [([o[(k + 1) % n], o[k], o[k] + n, o[(k + 1) % n] + n], []) for k in range(n)], "seat_")
for i in J["wall_morphs"]:
    add(i["material"], np.array(i["vertices"], float) + (SX, SY, 0), [(q, []) for q in i["polygons"]])
frame = shapely.box(WIN[0] + SX, WIN[1] + SY, WIN[2] + SX, WIN[3] + SY)



# 2 the site beyond that frame, its triangles cut along the frame
def out_of(v, t):
    keep, more, k = [], [], len(v)
    for q, h in t:
        a = v[q]
        if a[:, 0].max() <= X0 or a[:, 0].min() >= X1 or a[:, 1].max() <= Y0 or a[:, 1].min() >= Y1:
            keep.append((q, h)); continue
        n = np.cross(a[1] - a[0], a[2] - a[0])
        if len(q) != 3 or abs(n[2]) < 1e-3 * np.linalg.norm(n) or not np.linalg.norm(n):      # upright faces: by their middle
            if not frame.contains(shapely.Point(a[:, :2].mean(0))):
                keep.append((q, h))
            continue
        g = shapely.Polygon(a[:, :2]).difference(frame)
        for w in getattr(g, "geoms", [g]):
            if w.geom_type == "Polygon" and w.area > 1e-5:
                for d in shapely.constrained_delaunay_triangles(w).geoms:
                    c = [(x, y, a[0][2] - ((x - a[0][0]) * n[0] + (y - a[0][1]) * n[1]) / n[2]) for x, y in shapely.orient_polygons(d).exterior.coords[:3]]
                    more += c if n[2] > 0 else c[::-1]
                    keep.append(([k, k + 1, k + 2], [])); k += 3
    return (np.vstack([v, np.array(more)]) if more else v), keep


X0, Y0, X1, Y1 = frame.bounds
n = collections.Counter()
SITE = "site_ground_up34/geo_site_ground_up34.pkl.xz"      # newest site file, 2 Jan 2027; it has the paving up to the bazaar's deck itself
DECK = WHOLE and "28c" in SITE and VIEWS[KEY]["place"] == "n3"                 # Aras 31 Dec on the bazaar canopy: "That connecting gray ground shouldnt happen and the railing over there aswell" = the paving runs up to the timber deck, over the top of the river wall; no railing where paving and deck are level (y over 41.37); beside the stair down it stays
deck_z = lambda y: np.interp(y, [41.5, 51.45, 53.5], [-.054, -.021, -.007]) - .005      # level of the deck along its border, the paving 5 mm lower


def fill(x, y):
    """what the site file's paving misses up to the level of the deck, or of the wall beside the stair; runs out over 2.5 m"""
    d = np.abs((x + 12) * 4.9 + (y - 38) * 1.9) / 5.255       # distance from the border, which runs (-12, 38) to (-13.9, 42.9) and on
    return np.interp(y, [36.5, 38, 38.9, 39.8, 41.2, 41.57, 42.8, 44.04, 45.28, 46.5, 47.7, 51], [0, .07, .15, .23, .25, .26, .145, .05, .03, .02, .012, 0]) * np.clip(1 - d / 2.5, 0, 1)


strip_, deck_, near_ = [], [], []                            # top of the river wall, deck, paving and cycle path there
own = []                                                     # railings of the building model: the site file's railing on the same edge is left out
if WHOLE and VIEWS[KEY]["model"]:
    from scipy.spatial import cKDTree
    f_ = {"hub_v08": "hub_v08_export_3d/hub_v08.glb", "hub_v13": "building_context_2026-12-27/hub_v13/export_3d/hub_v13.glb", "hub_v15": "building_context_2026-12-27/hub_v15/export_3d/hub_v15.glb", "community_v15": "archicad_rebuild_2026-12-25/community/export_3d/community_v15.glb",
          "N6_v30": "building_context_2026-12-27/n6_v30/export_3d/N6_v30.glb", "N6_v33": next((q for q in ("building_context_2026-12-27/n6_v%d/export_3d/N6_v%d.glb" % (n, n) for n in (33, 32)) if os.path.isfile(P + q)), ""), "community_v20_outside": "building_context_2026-12-27/begum_v20/export_3d_v20d/community_v20_building.glb", "community_v14_outside": "building_context_2026-12-27/begum_v14_wide/export_3d/community_v14_outside.glb"}[VIEWS[KEY]["model"]]
    own = [v for name, v, w in glb(P + f_) if name.startswith("RAILING")]
    own = cKDTree(np.concatenate(own)) if own else []
G34 = F + "rebuild_guide_2026-12-25/site34/"
if WHOLE and "34" in SITE:                                   # the beds beside N6 and in its greenhouses are in the objects file; the greenhouses themselves are in the site file
    FD = json.load(open(G34 + "OBJECTS_34_fields.json"))
    for i in FD["boxes_replace"] + FD["boxes_new"]:
        c = np.array(i["corners"], float); m = len(c); c = c if Polygon(c).exterior.is_ccw else c[::-1]
        v = world(np.vstack([np.c_[c, np.full(m, i["z1"])], np.c_[c, np.full(m, i["z0"])]]))
        if np.hypot(*(v[:, :2] - MID).T).min() < NEAR:
            add(i["material"], v, [(list(range(m)), []), (list(range(m, 2 * m))[::-1], [])] + [([(k + 1) % m, k, k + m, (k + 1) % m + m], []) for k in range(m)], "seat_"); n["beds"] += 1
RAILS = []
for e in pickle.load(lzma.open(F + (SITE if WHOLE else "site_ground_up27/geo_site_ground_up27.pkl.xz")))["el"]:
    if e["type"] == "Stair" and not e["mat"]:                # the export of site 34 names no material for its 21 stairs: the steps were missing in the hub views (2 Jan); in site 28 all were this stone
        e["mat"] = "Bergama stepped terrace stone"; n["stairs without a material name"] += 1
    if WHOLE and e["type"] == "Railing" and "hidden" not in e["layer"]:      # glass railings on the river walls, left out until 31 Dec; the export names no material, only a surface number
        for b in e["bodies"]:
            v = world([(q["x"], q["y"], q["z"]) for q in b["vertices"]]) if b["vertices"] else None
            if DECK and v is not None and e["id"] == "RAILING-GLASS-299E322N-02" and v[:, 1].mean() > 41.37:
                n["railing pieces between paving and deck left out"] += 1; continue
            if own and v is not None and own.query(v.mean(0))[0] < 1.3:
                n["railings the building has itself"] += 1; continue
            if v is not None and np.hypot(*(v[:, :2] - MID).T).min() < NEAR:
                r_ = "glass" if b["polygons"][0]["surfaceId"]["guid"].startswith("4069EE0F") else "canopy_steel"
                t = [q for p in b["polygons"] for q in tri(v, p["vertexIds"], [h.get("vertexIds") if isinstance(h, dict) else h for h in p.get("holes", [])])]
                V[r_].append(v); T[r_].append(np.array(t) + NV[r_]); NV[r_] += len(v); n["railing pieces"] += 1
                RAILS.append((v, r_ == "glass"))             # the same array: moved below
        continue
    if re.search("Water - [123]|hidden|filled outside" if ROOM else "Water|River|hidden|filled outside", e["layer"]) or e["type"] == "Railing" or not e["mat"] or e["mat"] == "Glass" or re.search("GENERIC|marking|play|sport", e["mat"]):
        continue
    for v, t in bodies(e):
        if DECK and re.search("WALL-RUN-RETAINING-299E322N-020$|lowdeck-2-upper-1$|PAVING-(PATH|BIKE)", e["id"]):
            L_ = strip_ if "WALL" in e["id"] else deck_ if "deck" in e["id"] else near_
            for q, _h in t:
                a = v[q]; m = np.cross(a - a[0], np.roll(a, -1, 0) - a[0]).sum(0)
                if m[2] > .3 * np.linalg.norm(m) and -24 < a[:, 0].mean() < -9 and (a[:, 1].max() > 41.7 or L_ is not strip_) and a[:, 1].min() < 56 and a[:, 0].min() > -60:
                    L_.append(Polygon(a[:, :2]).buffer(1e-3))
            if L_ is strip_:                                 # the wall ends under the paving
                k = (v[:, 0] > -21.9) & (v[:, 0] < -13.4) & (v[:, 1] > 41.4) & (v[:, 1] < 54) & (v[:, 2] > -.3)
                v[k, 2] = np.minimum(v[k, 2], deck_z(v[k, 1]) - .06)
        if np.hypot(*(v[:, :2] - MID).T).min() < NEAR and v[:, 1].max() > SOUTH:
            t = [(q, []) for p in t for q in tri(v, *p)] if e["type"] == "Mesh" else t
            if WHOLE and re.search("pavers|quay paving", e["mat"]):
                t = [q for p in t for q in (tri(v, *p) if len(p[0]) != 3 or p[1] else [p[0]])]
                up = np.array([q for q in t if np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]])[2] > .02 * np.linalg.norm(np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]]))])
                if len(up) and np.hypot(*(v[:, :2] - CAM[:2]).T).min() < CAM[5] + 25:
                    (flat if "pavers" in e["mat"] else quay).append((v.copy(), up)); v = v.copy(); v[np.unique(up), 2] -= DEEP
                t = [(q, []) for q in t]
            add(e["mat"], *out_of(v, t)); n["site"] += 1

if WHOLE and "34" in SITE:                                   # eight glass railings that the export does not hold: glass 16 mm, steel rail on top
    for w in json.load(open(F + "rebuild_guide_2026-12-25/site34/RAILINGS_34.json"))["railings"]:
        q_ = world(w["line"])
        for a, b in zip(q_, q_[1:]):
            if min(np.hypot(*(a[:2] - MID)), np.hypot(*(b[:2] - MID))) > NEAR or np.hypot(*(b - a)[:2]) < .01:
                continue
            o = np.array([a[1] - b[1], b[0] - a[0], 0]) / np.hypot(*(b - a)[:2])
            for r_, half, lo, hi in (("glass", .008, 0, w["height"] - .04), ("canopy_steel", .025, w["height"] - .04, w["height"])):
                v = np.array([e + i * o * half + (0, 0, h) for e in (a, b) for i, h in ((-1, lo), (1, lo), (1, hi), (-1, hi))])
                t = np.array([(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7)] + [x for i in range(4) for x in ((i, (i + 1) % 4, (i + 1) % 4 + 4), (i, (i + 1) % 4 + 4, i + 4))])
                V[r_].append(v); T[r_].append(t + NV[r_]); NV[r_] += 8
            n["railing pieces from the list"] += 1
    for b in json.load(open(G34 + "SITE_34_point_rail.json"))["wall_morphs"]:      # railing round the point of the lower river deck (Aras, 2 Jan 2027 10:25 UTC), not in the export yet
        v = world(b["vertices"])
        if np.hypot(*(v[:, :2] - MID).T).min() < NEAR:
            r_ = {"Glass": "glass", "Aluminium": "canopy_steel"}.get(b["material"], "canopy_wood")      # the handrail is no deck: as "timber" it would get boards
            t = np.array([q for w in b["polygons"] for q in tri(v, w, [])])
            V[r_].append(v); T[r_].append(t + NV[r_]); NV[r_] += len(v); n["railing of the deck's point"] += 1

if DECK:
    from shapely.ops import unary_union
    g = unary_union(strip_).buffer(.35, join_style="mitre").intersection(shapely.box(-21.8, 41.4, -13.2, 54)).difference(unary_union(deck_)).difference(unary_union(near_))
    g = unary_union([h for h in getattr(g, "geoms", [g]) if h.distance(unary_union(deck_)) < .02 and h.area > .02]); p_ = []
    for y in np.arange(41, 54, .5):
        c = g.intersection(shapely.box(-30, y, 0, y + .5))
        for h in getattr(c, "geoms", [c]):
            if h.geom_type == "Polygon" and h.area > 1e-5:
                p_ += [shapely.get_coordinates(shapely.orient_polygons(w))[:3] for w in shapely.constrained_delaunay_triangles(h).geoms]
    p_ = np.concatenate(p_); v = np.c_[p_, deck_z(p_[:, 1]) - fill(p_[:, 0], p_[:, 1])]; t = np.arange(len(v)).reshape(-1, 3)
    flat.append((v.copy(), t)); v[:, 2] = deck_z(p_[:, 1]) - DEEP
    V["pavers"].append(v); T["pavers"].append(t + NV["pavers"]); NV["pavers"] += len(v)
    print("paving up to the timber deck: %.1f m2, %.1f m from north to south" % (g.area, g.bounds[3] - g.bounds[1]))
if WHOLE and not CTX:                                        # open places: the canopies of the model export (survey metres, minus 30300 / 31800)
    def bar(a, w, h, mat):                                   # beam or board given by its top axis, w wide, h high
        a = world(np.array(a) - (30300, 31800, 0)); f = a[1] - a[0]
        if np.hypot(*(a[0, :2] - MID)) > NEAR or np.hypot(*f[:2]) < .01:
            return
        o = np.array([-f[1], f[0], 0]) / np.hypot(*f[:2]) * w / 2
        add(mat, np.array([e + i * o - (0, 0, j) for e in a for i, j in ((-1, h), (1, h), (1, 0), (-1, 0))]), [([3, 2, 1, 0], []), ([4, 5, 6, 7], [])] + [([i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4], []) for i in range(4)])
        n["canopy"] += 12

    for c_ in json.load(open(P + "archicad_rebuild_2026-12-25/canopies/build_input_v12/canopy_roofs.json"))["canopies"]:      # roofs of 31 Dec, corners up to 42 cm higher (Aras: "42 is fine")
        q_ = world(np.array(c_["nodes"]) - (30300, 31800, 0))
        for w in c_["panels"]:
            a = q_[w["nodes"]]
            if np.hypot(*(a.mean(0)[:2] - MID)) > NEAR:
                continue
            r_ = "glass" if w["type"] == "glazed" else "canopy_white"
            a = np.vstack([a, a - (0, 0, .06)]); t = np.array([(0, 1, 2), (5, 4, 3)] + [f for i in range(3) for f in ((i, i + 3, (i + 1) % 3), ((i + 1) % 3, i + 3, (i + 1) % 3 + 3))])
            if np.cross(a[1] - a[0], a[2] - a[0])[2] < 0:
                t = t[:, ::-1]
            V[r_].append(a); T[r_].append(t + NV[r_]); NV[r_] += 6; n["canopy"] += len(t)
        for a in c_["beams"]:
            bar(a, .10, .20, "Steel")
        for a in c_["slats"]:
            bar(a, .05, .15, "CLT")

        for q in c_["drain_runs"]:                           # drain channel in the paving: one smooth piece, 10 cm wide (Aras 31 Dec: "smooth it out as a single piece")
            a = world(np.array(q) - (30300, 31800, 0))
            if np.hypot(*(a[:, :2] - MID).T).min() > NEAR:
                continue
            f = np.diff(a[:, :2], axis=0); f /= np.hypot(*f.T)[:, None]; f = np.vstack([f[:1], f[:-1] + f[1:], f[-1:]]); f /= np.hypot(*f.T)[:, None]
            o = np.c_[-f[:, 1], f[:, 0], 0 * f[:, 0]] * .05; m = len(a)
            v = np.vstack([a + o, a - o, a + o - (0, 0, .1), a - o - (0, 0, .1)]); i = np.arange(m - 1)[:, None]
            t = np.vstack([i + w for w in ((0, m, m + 1), (0, m + 1, 1), (2 * m, 0, 1), (2 * m, 1, 2 * m + 1), (m, 3 * m, 3 * m + 1), (m, 3 * m + 1, m + 1))] + [[(0, 2 * m, 3 * m), (0, 3 * m, m), (m - 1, 4 * m - 1, 3 * m - 1), (m - 1, 2 * m - 1, 4 * m - 1)]])
            V["drain"].append(v); T["drain"].append(t + NV["drain"]); NV["drain"] += len(v); n["drain channels"] += 1
    for k, P_ in json.load(open(P + "archicad_rebuild_2026-12-25/canopies/build_input_v12/support_pieces.json")).items():
        for q in P_:
            if q["k"] == "plate":                            # upright plate: outline on both sides, moved half the thickness out
                a = world(np.array(q["pts"]) - (30300, 31800, 0)); m = len(a)
                if np.hypot(*(a[:, :2] - MID).T).min() > NEAR:
                    continue
                f = a[np.argmax(np.hypot(*(a[:, :2] - a[0, :2]).T)), :2] - a[0, :2]; f = np.array([-f[1], f[0], 0]) / np.hypot(*f) * q["th"] / 2
                add("Steel" if q["m"] == "steel" else "CLT", np.vstack([a - f, a + f]), [(list(range(m))[::-1], []), (list(range(m, 2 * m)), [])] + [([i, (i + 1) % m, (i + 1) % m + m, i + m], []) for i in range(m)], "")
            elif q["sec"] == "circle":
                a = world(np.array([q["a"], q["b"]]) - (30300, 31800, 0))
                if np.hypot(*(a[0, :2] - MID)) > NEAR:
                    continue
                w = np.linspace(0, 2 * math.pi, 33)[:-1]; c = np.c_[np.cos(w), np.sin(w), 0 * w] / 2
                add("Concrete - Structural", np.vstack([a[0] + c * q["w"][0], a[1] + c * q["w"][2]]), [(list(range(32, 64)), [])] + [([i, (i + 1) % 32, (i + 1) % 32 + 32, i + 32], []) for i in range(32)])
            else:
                a = world(np.array([q["a"], q["b"]]) - (30300, 31800, 0))
                if np.hypot(*(a[0, :2] - MID)) > NEAR:
                    continue
                f = a[1] - a[0]; o = np.array([-f[1], f[0], 0]) / np.hypot(*f[:2]) * q["w"][0] / 2; h = np.array([0, 0, q["w"][1] / 2])
                c = np.array([e + i * o + j * h for e in a for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
                add("Steel", c, [([3, 2, 1, 0], []), ([4, 5, 6, 7], [])] + [([i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4], []) for i in range(4)])
            n["canopy support pieces"] += 1

# 2b single pavers in the picture
from scipy.interpolate import NearestNDInterpolator


def lying(L):
    """without the faces steeper than 35 degrees: a paving that wraps up a wall gets no blocks there"""
    out = []
    for v, t in L:
        n_ = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
        t = t[np.abs(n_[:, 2]) > .82 * np.linalg.norm(n_, axis=1)]
        if len(t):
            out.append((v, t))
    return out


flat, quay = lying(flat), lying(quay)
R = np.random.default_rng(7)
cx, cy, tx, ty, half, reach = CAM
a0 = math.atan2(ty - cy, tx - cx)
cone = Polygon([(cx - 3 * math.cos(a0), cy - 3 * math.sin(a0))] + [(cx + reach * math.cos(a0 + math.radians(w)), cy + reach * math.sin(a0 + math.radians(w))) for w in np.linspace(-half, half, 25)])
from shapely.ops import unary_union
if not flat:
    flat.append((np.array([(1e5, 1e5, 0), (1e5 + 1, 1e5, 0), (1e5, 1e5 + 1, 0), (1e5 + 1, 1e5 + 1, 0.)]), np.array([(0, 1, 2)])))
area = unary_union([Polygon(v[t][:, :2]).buffer(1e-3) for v, T_ in flat for t in T_]).buffer(-1e-3).intersection(cone)
P_ = np.concatenate([v[np.unique(t)] for v, t in flat])
near = NearestNDInterpolator(P_[:, :2], P_[:, 2])
x0, y0, x1, y1 = area.bounds if not area.is_empty else (0, 0, 1, 1)
gx, gy = np.meshgrid(np.arange(math.floor(x0 / LONG) - 1, x1 / LONG + 1), np.arange(math.floor(y0 / WIDE), y1 / WIDE + 1))
gx, gy = ((gx + .5 * (gy % 2)) * LONG).ravel(), (gy * WIDE).ravel()
Q = shapely.box(gx, gy, gx + LONG, gy + WIDE)
shapely.prepare(area)
Q = Q[shapely.intersects(area, Q)]
whole = shapely.contains(area, Q)
cut = [h for g in shapely.intersection(Q[~whole], area) for h in getattr(g, "geoms", [g]) if h.geom_type == "Polygon" and h.area > .0008]
BL = {q: ([], [], [], [0]) for q in range(6)}                # tone -> points, picture places, triangles


def faces_of(L):
    """triangles of a paving as (search tree, normals, a point on each)"""
    A_ = np.concatenate([v[t] for v, t in L]).astype(float)
    n_ = np.cross(A_[:, 1] - A_[:, 0], A_[:, 2] - A_[:, 0])
    A_, n_ = A_[np.abs(n_[:, 2]) > 1e-9], n_[np.abs(n_[:, 2]) > 1e-9]
    return shapely.STRtree(shapely.polygons(A_[..., :2])), n_, A_[:, 0]


def on_face(p, q):
    """height at q (n x k x 2) on the plane of the face under p (n x 2), nan where no face lies there"""
    tree_, n_, p0 = FACES
    i, j = tree_.query(shapely.points(p), predicate="dwithin", distance=.03)
    z = np.full(q.shape[:2], np.nan)
    if len(i):
        zz = p0[j, 2] - ((p[i] - p0[j, :2]) * n_[j, :2]).sum(1) / n_[j, 2]
        o = np.argsort(zz, kind="stable"); i, j = i[o], j[o]      # the upper one wins where two lie over each other
        f = np.full(len(p), -1); f[i] = j; ok = f >= 0; j = f[ok]
        z[ok] = p0[j, 2][:, None] - ((q[ok] - p0[j, None, :2]) * n_[j, None, :2]).sum(2) / n_[j, 2][:, None]
    return z


def level(C_):
    """height of every corner on the face under that corner, so neighbours meet without steps (31 Dec); where that is over 6 cm off the plane under the middle (terrace walls), that plane. Interpolation between all points pulled the stones up at the hub's terrace wall (29 Dec)"""
    z = on_face(C_.mean(1), C_)
    own = on_face(C_.reshape(-1, 2), C_.reshape(-1, 1, 2)).reshape(C_.shape[:2])
    z = np.where(np.abs(own - z) < .06, own, z)
    z = np.where(np.isnan(z), near(C_[..., 0], C_[..., 1]), z)
    if DECK:
        z = z + fill(C_[..., 0], C_[..., 1])
    return z


FACES = faces_of(flat)


def blocks(tone, C_):
    """C_: n x k x 2 outlines (anticlockwise) of k corners -> blocks with a worn, slightly tilted top"""
    n, k = C_.shape[:2]
    m = C_.mean(1, keepdims=True)
    inn = (m - C_) / np.maximum(np.linalg.norm(m - C_, axis=2, keepdims=True), 1e-6)
    lo, up = C_ + inn * GAP * .7, C_ + inn * (GAP * .7 + .004 + .004 * R.random((n, k, 1)))
    z = level(C_)
    tilt = ((C_ - m) * R.uniform(-.018, .018, (n, 1, 2))).sum(2) * (.2 if tone > 2 else 1) + R.uniform(-.0035, .0025, (n, 1)) * (.5 if tone > 2 else 1)
    pts = np.concatenate([np.dstack([lo, z - DEEP - .01]), np.dstack([lo, z + tilt - .004]), np.dstack([up, z + tilt])], 1)
    a = np.arange(k); b = (a + 1) % k
    tr = np.concatenate([np.concatenate([np.stack([a + i * k, b + i * k, b + (i + 1) * k], 1), np.stack([a + i * k, b + (i + 1) * k, a + (i + 1) * k], 1)]) for i in (0, 1)] + [np.stack([np.full(k - 2, 2 * k), 2 * k + a[1:-1], 2 * k + a[2:]], 1)])
    V_, U_, T_, c = BL[tone]
    V_.append(pts.reshape(-1, 3)); U_.append((pts[..., :2] + R.random((n, 1, 2)) * 9).reshape(-1, 2) / 2.0)
    T_.append((tr[None] + (np.arange(n) * 3 * k)[:, None, None]).reshape(-1, 3) + c[0]); c[0] += n * 3 * k


full = np.array([shapely.get_coordinates(q)[:4] for q in shapely.orient_polygons(Q[whole])]).reshape(-1, 4, 2)
pick = R.integers(0, 4, len(full)); pick = np.where(pick == 3, 0, pick)
for q in range(3):
    blocks(q, full[pick == q])
for h in cut:                                                # cut pavers at kerbs and walls
    for w in ([h] if h.equals(h.convex_hull) or h.convex_hull.area < h.area * 1.02 else shapely.constrained_delaunay_triangles(h).geoms):
        c = shapely.get_coordinates(shapely.orient_polygons(w.convex_hull.simplify(.002)))[:-1]
        if len(c) > 2 and w.area > .0006:
            blocks(int(R.integers(0, 3)), c[None])
if quay:                                                     # the same for the slabs of the quay, 100 x 50 cm (Aras 28 Dec 00:58: "Make ground 3d on every piece aswell")
    area = unary_union([Polygon(v[t][:, :2]).buffer(1e-3) for v, T_ in quay for t in T_]).buffer(-1e-3).intersection(cone)
    P_ = np.concatenate([v[np.unique(t)] for v, t in quay])
    near, FACES = NearestNDInterpolator(P_[:, :2], P_[:, 2]), faces_of(quay)
    if not area.is_empty:
        x0, y0, x1, y1 = area.bounds
        qx, qy = np.meshgrid(np.arange(math.floor(x0) - 1, x1 + 1), np.arange(math.floor(y0 / .5), y1 / .5 + 1))
        qx, qy = (qx + .5 * (qy % 2)).ravel(), (qy * .5).ravel()
        Q = shapely.box(qx, qy, qx + 1.0, qy + .5); shapely.prepare(area); Q = Q[shapely.intersects(area, Q)]
        w_ = shapely.contains(area, Q)
        a_ = np.array([shapely.get_coordinates(q)[:4] for q in shapely.orient_polygons(Q[w_])]).reshape(-1, 4, 2)
        pick = R.integers(3, 6, len(a_))
        for q in (3, 4, 5):
            blocks(q, a_[pick == q])
        for g in shapely.intersection(Q[~w_], area):
            for h in getattr(g, "geoms", [g]):
                if h.geom_type == "Polygon" and h.area > .001:
                    for w in ([h] if h.convex_hull.area < h.area * 1.02 else shapely.constrained_delaunay_triangles(h).geoms):
                        c = shapely.get_coordinates(shapely.orient_polygons(w.convex_hull.simplify(.002)))[:-1]
                        if len(c) > 2 and w.area > .0008:
                            blocks(int(R.integers(3, 6)), c[None])
        print("quay slabs: %d whole, %.0f m2" % (len(a_), area.area))
print("pavers as blocks: %d whole, %d cut, %.0f m2" % (len(full), len(cut), area.area))

# 2c water near the camera: a fine sheet with waves instead of flat faces
top = np.zeros(0, bool)
if WHOLE and V["river"]:
    v, t = np.concatenate(V["river"]), np.concatenate(T["river"])
    n_ = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); m = v[t].mean(1)
    a_ = np.hypot(m[:, 0] - cx, m[:, 1] - cy)
    flat = n_[:, 2] > .5 * np.linalg.norm(n_, axis=1); top = flat & (a_ < 75)
if top.any():
    # the direction of the river and its level; the surface is the one water of all renders (31 Dec)
    c_ = m[top][:, :2] - m[top][:, :2].mean(0); w_ = np.linalg.norm(n_[top], axis=1)
    ax = np.linalg.eigh((c_ * w_[:, None]).T @ c_)[1][:, 1]
    if np.sum(w_ * (c_ @ ax) * (m[top][:, 2] - np.average(m[top][:, 2], weights=w_))) > 0:      # the river runs towards the lower water
        ax = -ax
    def level(M_, D_, R_, g_):
        """level of the water in squares of D_ metres round the camera, out to R_; every square takes the height of its own triangle (one level per triangle left steps along the edges, they looked like cracked slabs), then folds rounded over g_ squares"""
        from scipy.ndimage import distance_transform_edt, gaussian_filter
        J_, I_ = np.mgrid[0:M_, 0:M_]; bx, by = cx + (I_ + .5 - M_ / 2) * D_, cy + (J_ + .5 - M_ / 2) * D_
        far = np.hypot(bx - cx, by - cy); on = np.zeros((M_, M_), bool)
        for z_, g in {z_: unary_union([Polygon(v[q][:, :2]).buffer(.02) for q in t[flat & (a_ < R_ + 60) & (np.abs(m[:, 2] - z_) < .006)]]).buffer(.06) for z_ in np.unique(m[flat & (a_ < R_ + 60)][:, 2].round(2))}.items():
            shapely.prepare(g); k_ = far < R_; k_[k_] = shapely.contains_xy(g, bx[k_], by[k_]); on |= k_
        z = np.full((M_, M_), np.nan)
        for q in t[flat & (a_ < R_ + 60)]:
            A_, B_, C_ = v[q]; e1, e2 = B_ - A_, C_ - A_; det = e1[0] * e2[1] - e1[1] * e2[0]
            if abs(det) < 1e-6:
                continue
            lo, hi = v[q].min(0), v[q].max(0)
            i0, i1 = (int(np.clip(k, 0, M_)) for k in ((lo[0] - cx) / D_ + M_ / 2 - 1, (hi[0] - cx) / D_ + M_ / 2 + 2))
            j0, j1 = (int(np.clip(k, 0, M_)) for k in ((lo[1] - cy) / D_ + M_ / 2 - 1, (hi[1] - cy) / D_ + M_ / 2 + 2))
            px, py = bx[j0:j1, i0:i1] - A_[0], by[j0:j1, i0:i1] - A_[1]
            f, g = (px * e2[1] - py * e2[0]) / det, (py * e1[0] - px * e1[1]) / det
            k_ = (f >= -1e-6) & (g >= -1e-6) & (f + g <= 1 + 1e-6); z[j0:j1, i0:i1][k_] = (A_[2] + f * e1[2] + g * e2[2])[k_]
        if not on.any() or np.isnan(z).all():
            return np.full((M_, M_), np.nan, np.float32)
        z = z[tuple(distance_transform_edt(np.isnan(z), return_distances=False, return_indices=True))]
        return np.where(on, gaussian_filter(np.where(on, z, 0), g_) / np.maximum(gaussian_filter(on.astype(float), g_), 1e-3), np.nan).astype(np.float32)

    lev = level(1866, .075, 70, 6)                           # the waves are made in the picture script (RP.river_sheet)
    wide = level(1200, .3, 180, 1.5)                         # the same water further away: flat triangles there ended the ripples along a straight line (heritage_steps, 2 Jan)
    if not np.isnan(lev).all():
        D_ = .075; g = np.hypot(*np.gradient(lev, D_)); print("water slope: middle %.4f, most %.3f" % (np.nanmedian(g), np.nanmax(g)))
        V["river"], T["river"] = [v], [t[~(flat & (a_ < 172))]]
        os.makedirs(OUT, exist_ok=True)
        np.savez_compressed(os.path.join(OUT, "outdoor_%s_water.npz" % KEY), lev=lev, at=np.array([cx, cy, D_]), flow=ax, wide=wide)
        print("water: %d squares, %d further away, runs towards %.2f %.2f" % ((~np.isnan(lev)).sum(), (~np.isnan(wide)).sum(), *ax))

# 3 the old town
gone = {q[k] for n_ in (24, 25) for q in json.load(open(F + "rebuild_guide_2026-12-25/CONTEXT_%d.json" % n_))["delete"] for k in ("id", "g", "guid") if q.get(k)}
for e in pickle.load(lzma.open(F + "full_export/geo_context_ka_full_2026-12-26_rebuild7.pkl.xz"))["el"]:
    if e["id"] in gone or e["g"] in gone:
        n["old ground left out"] += 1
        continue
    if e["layer"].startswith("BGA Buildings") or e["layer"] in ("BGA Terrain", "BGA Streets"):
        for v, t in bodies(e):
            if np.hypot(*(v[:, :2] - MID).T).min() < FAR and v[:, 1].max() > SOUTH:
                add(e["mat"], v, t, "far_"); n["old town"] += 1
W_ = P + "octane_renders_2026-12-25/outdoor_tools_2027-01-02/town_windows/town_windows_%s.glb" % KEY.split("_")[0]
if WHOLE and os.path.isfile(W_):                             # real windows and doors on the town houses (Aras, 2 Jan 2027: "put real windows and real door everywhere"), for the picture only, not surveyed; metres minus 30300 / 31800
    for name, v, t in glb(W_):
        r_ = "far_" + name
        V[r_].append(world(v)); T[r_].append(t + NV[r_]); NV[r_] += len(v); n["window and door triangles on town houses"] += len(t)
os.makedirs(OUT, exist_ok=True)
A = {}
for r in V:
    A[r + "__v"], A[r + "__t"] = np.concatenate(V[r]).astype(np.float32), np.concatenate(T[r]).astype(np.int32)
    print("%-18s %8d triangles" % (r, len(A[r + "__t"])))
for q, (v, u, w, _c) in BL.items():
    if not v:
        continue
    r = "stones_" + ("pavers", "quay")[q // 3] + ("", "_2", "_3")[q % 3]
    A[r + "__v"], A[r + "__t"], A[r + "__u"] = np.concatenate(v).astype(np.float32), np.concatenate(w).astype(np.int32), np.concatenate(u).astype(np.float32)
    print("%-18s %8d triangles" % (r, len(A[r + "__t"])))
def rails_down():
    """railings near the camera stand on the paving: in the site file they float 5 to 13 cm over the quay in places, and the top rail copies every small change of slope (heritage_quay, 2 Jan 2027)"""
    from scipy.spatial import cKDTree
    g = [A[k][A[k[:-3] + "__t"]] for k in A if k.endswith("__v") and re.match("(stones_)?(pavers|quay|cycle)", k)]
    near = [(v, gl) for v, gl in RAILS if np.hypot(*(v[:, :2].mean(0) - (cx, cy))) < 45]
    if not g or not near:
        return
    g = np.concatenate(g); w = np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]); g = g[(w[:, 2] > .5 * np.linalg.norm(w, axis=1)) & (np.hypot(*(g[:, :, :2].mean(1) - (cx, cy)).T) < 60)]
    tree = shapely.STRtree([shapely.Polygon(q[:, :2]) for q in g])

    def ground(x, y, z):
        best = None
        for a_, b_ in ((0, 0), (.15, 0), (-.15, 0), (0, .15), (0, -.15), (.3, 0), (-.3, 0), (0, .3), (0, -.3)):
            for k in tree.query(shapely.Point(x + a_, y + b_), predicate="intersects"):
                P0, P1, P2 = g[k]; w = np.cross(P1 - P0, P2 - P0); h = P0[2] - (w[0] * (x + a_ - P0[0]) + w[1] * (y + b_ - P0[1])) / w[2]
                if -.3 < h - z < .12:
                    best = h if best is None else max(best, h)
        return best
    Q = []                                                   # both ends of every pane: x, y, foot in the file, paving there
    for v, gl in near:
        if gl:
            k = np.argmax(np.ptp(v[:, :2], axis=0)); o = np.argsort(v[:, k]); m = len(v) // 2
            for h in (v[o[:m]], v[o[m:]]):
                x, y = h[:, :2].mean(0); z = h[:, 2].min(); q = ground(x, y, z); Q.append((x, y, z, z if q is None else q))
    Q = np.array(Q)
    if not len(Q):
        return
    KT = cKDTree(Q[:, :2]); soft = np.zeros(len(Q))
    for k, q in enumerate(Q):
        i = KT.query_ball_point(q[:2], 4.0); w = np.exp(-.5 * (np.hypot(*(Q[i, :2] - q[:2]).T) / 1.3) ** 2); soft[k] = max(np.sum(w * Q[i, 3]) / w.sum(), q[3] - .04)
    for v, gl in near:
        d, i = KT.query(v[:, :2], k=2); w = 1 / (d + .01); w /= w.sum(1, keepdims=True); w[d[:, 0] > 1.5] = 0
        z0, z1, z2 = (w * Q[i, 2]).sum(1), (w * Q[i, 3]).sum(1), (w * soft[i]).sum(1)
        v[:, 2] += np.where(v[:, 2] - z0 < .03, np.minimum(z1, z2) - .01 - z0, z2 - z0) * (w.sum(1) > 0) * np.clip((45 - np.hypot(v[:, 0] - cx, v[:, 1] - cy)) / 5, 0, 1)
    print("railings set on the paving: %d panes, moved down by at most %.3f m" % (len(Q) // 2, (Q[:, 2] - Q[:, 3]).max()))


if WHOLE and RAILS:
    _k = {r: len(V[r]) for r in ("glass", "canopy_steel")}
    rails_down()
    for r in _k:
        if _k[r]:
            A[r + "__v"] = np.concatenate(V[r]).astype(A[r + "__v"].dtype)
np.savez_compressed(os.path.join(OUT, "outdoor_%s.npz" % KEY), **A)

# 4 places, trees with their planned species (list TREES_BY_SPECIES_v38, by place)
import csv
from scipy.spatial import cKDTree
SP = [r for r in csv.DictReader(open(P + "ue5_renders_2026-12-24/TREES_BY_SPECIES_v38_survey.csv", encoding="utf-8-sig")) if r["species"] != "shrub"]
KD = cKDTree([[float(r["E"]) - 30300, float(r["N"]) - 31800] for r in SP])
L = []
OBJ = json.load(open(F + "rebuild_guide_2026-12-25/smooth24/SITE_objects24b.json"))["objects"]
if WHOLE and "34" in SITE:                                   # objects 24 -> 34: 50 moved or new size, one tree moved clear, five chairs and a table under Begum's stair out
    G_ = F + "rebuild_guide_2026-12-25/"
    a, b = json.load(open(G_ + "site33/OBJECTS_33_from29.json")), json.load(open(G_ + "site34/OBJECTS_34.json"))
    OBJ = [o for o in OBJ if not any(q in o["id"] for q in b["delete_id_contains"])]; at, k = {o["id"]: o for o in OBJ}, 0
    for q in a["step1_moves_30"] + a["step2_moves_33"] + b["moves"]:
        o = at.get(q.get("id")) or next(o for o in OBJ if o["id"].startswith(q["id_starts"]))
        if "shift" in q:
            o["x"], o["y"], o["z"] = q["to"][0], q["to"][1], o["z"] + q["z_change"]
        else:
            o["x"], o["y"], o["z"] = q.get("to") or q["to_model"]
        o["dim"] = q.get("size") or q["dim_after"]; k += 1
    for q in FD["moves"]:                                    # crops in rows parallel to N6, plants in the greenhouses
        o = at.get(q["id"])
        if o:
            o["x"], o["y"], o["z"] = q["to"]; o["dim"] = q["size"]; k += 1
        else:
            n["crop without object"] += 1
    small = {(g["house"], g["part"]): g["new_size"] for g in json.load(open(F + "site_ground_up34/PLANTS_34.json"))["groups"]}
    OBJ += [dict(part=q["part"], id=q["id"], x=q["at"][0], y=q["at"][1], z=q["at"][2], dim=small.get((q["id"][:12], q["part"]), q["size"]), angle=math.radians(q["angle_deg"])) for q in FD["plants_new"]]
    print("objects of site 34: %d changed, %d in all" % (k, len(OBJ)))
for o in OBJ:
    p = world([(o["x"], o["y"], o["z"])])[0]
    if np.hypot(*(p[:2] - MID)) < (260 if KEY == "n6" else 420) and p[1] > SOUTH:
        d, j = KD.query((o["x"], o["y"]))
        L.append([o["part"] + ("|" + SP[j]["species"] if "Tree" in o["part"] and d < .6 else "|crop" if re.search("CROP|GREENHOUSE", o.get("id", "")) else ""), *(round(float(q), 3) for q in p), *o["dim"], round(math.degrees(o["angle"]) - TURN, 1)])
json.dump(L, open(os.path.join(OUT, "outdoor_%s.json" % KEY), "w"), separators=(",", ":"))
print(dict(n), "%d polygons not cut into triangles" % BAD[0], collections.Counter(q[0] for q in L).most_common())
if BAD[0] > 20:
    print("FLAG many polygons without triangles")
