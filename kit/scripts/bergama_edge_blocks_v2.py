# -*- coding: utf-8 -*-
"""Bergama: stream edge section blocks, part 1 = read + cut.   v2, 24 Dec 2026 (corrected site file: no repairs for the picture any more)
  python bergama_edge_blocks_v2.py dump KEY PORT PROJECTNAME      reads one open COPY of a site file (nothing is written to the model)
                                                                  -> cached/edge_blocks/geo_KEY.pkl : every element with its exact 3D bodies, surfaces, box, id;
                                                                  plants and trees as placements only (library name, place, size, turn)
  python bergama_edge_blocks_v2.py block NAME [--scene] [--season=summer]   (run with cached/edge_blocks/venv) one block of the table: cut, scene, camera, label points
                                                                  -> cached/edge_blocks/NAME/ ; --scene = keep the last cut, build only the additions again
  (needs only the Python standard library for "dump")
Archicad coordinates = survey minus (30300, 31800)."""
import collections, json, os, pickle, sys, time, urllib.request

ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
WORK = os.path.join(ROOT, *(("Assets",) if os.path.isdir(os.path.join(ROOT, "Assets", "cached", "edge_blocks")) else ()), "cached", "edge_blocks")
LOG = os.path.join(ROOT, "logs", "edge_blocks_log.txt")
OX, OY = 30300.0, 31800.0
SKIP_LAYER = ("Ground view", "BG reg", "SEO operators", "Marker", "Excavation")     # duplicates of the ground, registration, hidden operators
PLACE_ONLY = ("Tree Model", "Plant ", "Pine Tree", "BGA Reed", "BGA Shrub")          # plants: placement is enough


def log(s):
    print(s, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + s + "\n")


def tapir(port, c, p=None, to=600):
    b = json.dumps({"command": "API.ExecuteAddOnCommand", "parameters": {"addOnCommandId": {
        "commandNamespace": "TapirCommand", "commandName": c}, "addOnCommandParameters": p or {}}}).encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "http://127.0.0.1:%d" % port, b, {"Content-Type": "application/json"}), timeout=to).read())
    if not r.get("succeeded"):
        raise RuntimeError("%s: %s" % (c, str(r)[:300]))
    return r["result"]["addOnCommandResponse"]


def dump(key, port, want):
    def T(c, p=None, to=600):
        if tapir(port, "GetProjectInfo", None, 60).get("projectName") != want:
            raise SystemExit("STOP: port %d no longer holds %s" % (port, want))
        return tapir(port, c, p, to)
    t0 = time.time()
    A = {}
    for a in ("Layer", "BuildingMaterial", "Surface", "Composite", "Profile"):
        A[a] = {}
        for x in T("GetAttributesByType", {"attributeType": a}).get("attributes", []):
            A[a][x["index"]] = x["name"]
            A[a][x["attributeId"]["guid"].upper()] = x["name"]
    out, plants, skipped, err = [], [], collections.Counter(), collections.Counter()
    fp = os.path.join(WORK, "far_%s.json" % key)                     # elements known to lie more than 40 m from every candidate spot
    far = set(json.load(open(fp))) if os.path.isfile(fp) else set()
    for ty in ("Mesh", "Slab", "Wall", "Roof", "Shell", "Morph", "Column", "Beam", "Stair", "Railing", "CurtainWall", "Object", "Lamp", "Door", "Window", "Skylight"):
        try:
            el = T("GetElementsByType", {"elementType": ty}).get("elements", [])
        except Exception as e:
            log("FLAG dump %s: %s not readable (%s)" % (key, ty, str(e)[:80]))
            continue
        el = [e for e in el if e["elementId"]["guid"].upper() not in far]
        todo = []
        for i in range(0, len(el), 500):
            for e, d in zip(el[i:i + 500], T("GetDetailsOfElements", {"elements": el[i:i + 500]})["detailsOfElements"]):
                L, q = A["Layer"].get(d.get("layerIndex"), "?"), d.get("details") or {}
                if any(s in L for s in SKIP_LAYER):
                    skipped[L] += 1
                    continue
                g = e["elementId"]["guid"].upper()
                r = {"g": g, "type": ty, "layer": L, "id": d.get("id") or ""}
                for k, a in (("buildingMaterialId", "BuildingMaterial"), ("compositeId", "Composite"), ("profileId", "Profile")):
                    v = q.get(k)
                    if isinstance(v, dict) and v.get("guid"):
                        r["mat"] = A[a].get(v["guid"].upper(), "?")
                for k in ("thickness", "height", "stepNum", "riserHeight", "treadDepth", "flightWidth", "totalHeight", "skirtType"):
                    if k in q:
                        r[k] = q[k]
                if "libPart" in q:
                    r["lib"], r["origin"], r["dim"], r["angle"] = q["libPart"].get("name") or "", q.get("origin"), q.get("dimensions"), q.get("angle")
                    if r["lib"].startswith(PLACE_ONLY):
                        plants.append(r)
                        continue
                todo.append((e, r))
        n, tl = 30 if ty == "Mesh" else 60, time.time()
        for i in range(0, len(todo), n):
            part = todo[i:i + n]
            try:
                G = T("Get3DGeometryOfElements", {"elements": [e for e, _ in part]})["geometries3D"]
            except Exception as x:
                err[ty] += len(part)
                log("FLAG dump %s: %s %d..: %s" % (key, ty, i, str(x)[:100]))
                continue
            for (e, r), g in zip(part, G):
                if "error" in g or not g.get("bodies"):
                    err[ty] += 1
                    continue
                r["bodies"] = g["bodies"]
                P = [v for b in g["bodies"] for v in b["vertices"]]
                r["box"] = [f(p[k] for p in P) for f in (min, max) for k in "xyz"]
                out.append(r)
            if time.time() - tl > 20:
                tl = time.time()
                print("   %s %d of %d, %.0f s" % (ty, i + n, len(todo), tl - t0), flush=True)
        log("dump %s: %-10s %6d elements, %6d read, %5d no 3D body   %4.0f s" % (key, ty, len(el), len(todo) - err[ty], err[ty], time.time() - t0))
    pickle.dump({"attr": A, "el": out, "plants": plants}, open(os.path.join(WORK, "geo_%s.pkl" % key), "wb"), protocol=4)
    log("dump %s: written, %d elements with bodies, %d plants as placements, left out %s, %.0f s" % (key, len(out), len(plants), dict(skipped), time.time() - t0))


# ---------------------------------------------------------------- part 2: one block (run with cached/edge_blocks/venv)
SIZE = 24.0                                                # block side, m (one size for all blocks; "size" in a row overrides it)
BASE = 0.9                                                 # black base below the lowest river bed in the block, m (drawing choice)
PX = (1920, 1080)                                          # size of the final picture (Aras 23 Dec)
# timber decks that the masterplan (123-son, layer teras/teraslar) draws and the Archicad files do not hold: outline in survey m; level = quay edge beside it
CAM_UP = 35.264                                            # isometric view: degrees above the horizon, square on the corner
# name: centre in survey coordinates, direction land -> water in degrees (0 = east, counter-clockwise), season shown first
BLOCKS = {
    "b1_seating_steps": dict(at=(30833.0, 31132.0), water=54.9, season="winter"),
    "b2_seating_reeds": dict(at=(30896.78, 31084.92), water=70.1, season="winter"),
    "b3_seating_corner": dict(at=(30603.07, 31260.71), water=26.0, season="winter"),
    "d2_high_seating": dict(at=(30815.76, 31182.35), water=-127.5, season="winter"),
    "a_low_terrace": dict(at=(29742.55, 32509.42), water=-146.0, season="summer"),
    "c1_quay_promenade": dict(at=(29798.74, 32428.17), water=-165.4, season="winter"),
    "j_road_wall": dict(at=(30021.813, 32121.213), water=127.1, season="winter"),
    "d1_gravel_promenade": dict(at=(31109.0, 30920.0), water=-144.4, season="winter"),
    "e1_reed_bank": dict(at=(30999.0, 31060.0), water=-136.5, season="winter"),
    "e2_natural_bank": dict(at=(29676.0, 32563.0), water=24.6, season="winter"),
    "g_inlet": dict(at=(31185.34, 30675.40), water=62.2, season="winter"),
    "h_old_bridge": dict(at=(30292.61, 31791.52), water=-159.1, season="winter"),
    "i1_lawn_seats": dict(at=(30488.29, 31428.21), water=-145.3, season="winter"),
    "i2_seat_reeds": dict(at=(29783.15, 32482.0), water=-154.2, season="winter"),
    "f1_timber_deck": dict(at=(31026.5, 30911.0), water=-172.8, season="winter"),
}
STYLE_SKIP = ("ground strips",)
WHAT = {}


def what(e):
    """kind of the element: river water by its layer, everything else by the list of the site build"""
    if "Water - " in e["layer"]:
        return "season water " + e["layer"].split()[-1]
    w = WHAT.get(e["g"].upper())
    return w["what"] if w else ""


def role(e, sf):
    """material role of one face: element + material + surface names of the Archicad file"""
    w, m, s, L = what(e).lower(), (e.get("mat") or "").lower(), (sf or "").lower(), e["layer"].lower()
    if "season water" in w or "water - " in L:
        return "water"
    i = e.get("id") or ""
    if i.startswith("BANK-"):                                # ids of the rebuilt site file (26 Dec)
        return "bank"
    if i.startswith("RIVER-"):
        return "riverbed"
    if e["type"] == "Railing":
        return "glass" if "glass" in s else "timber" if "wood" in s else "railing"
    if e["src"] == "canopies":
        if "glass" in s + m:
            return "glass"
        if "BGA Canopy supports" in e["layer"] and "concrete" in m:      # footing of the crossed blades
            return "wall"
        if e["type"] == "Roof":
            return "soffit" if any(k in s for k in ("wood", "timber", "larch", "pine", "oak", "osb", "ah\u015fap")) else ("dark" if "dark" in s or "black" in s else "facet")
        if any(k in s + m for k in ("steel", "metal", "alumin", "grey", "gray", "concrete")):      # the slim posts still carry the old concrete name
            return "frame_grey"
        return "timber"
    if "railing steel" in s + m:
        return "railing"
    if m == "glass":                                         # glass parapets drawn as walls or morphs
        return "glass"
    if e["type"] in ("Object", "Lamp"):
        if "bridge" in L:
            return "bridge"
        if "boulder" in (e.get("lib") or "").lower():
            return "rock"
        if any(k in s for k in ("wood", "timber", "ah\u015fap", "pine", "oak")):
            return "timber"
        return "metal" if any(k in s for k in ("steel", "metal", "iron", "alumin", "chrome")) else "terrace"
    if e["type"] == "Stair":
        return "step"
    if "river bank" in w or (e.get("id") or "").startswith("MF-bank"):
        return "bank"
    for k, r in (("kerb granite", "kerb"), ("retaining wall concrete", "wall"), ("bridge roadway", "bridge_road"), ("railing steel", "railing"), ("river bed", "riverbed"), ("timber deck", "deck"), ("cycle", "cycle"), ("quay paving", "quay"), ("concrete pavers", "pavers"), ("road", "asphalt"), ("park path", "path"),
                 ("park green", "lawn"), ("stepped terrace", "kerb" if "kerb" in w else "terrace"), ("rubble stone", "wall"), ("bridge stone", "wall" if "wall" in w or "pier" in w or "streetwall" in (e.get("id") or "") else "bridge"), ("historic red", "wall"), ("generic", "wall"), ("bergama ground", "ground")):
        if k in m:
            return r
    return "wall" if e["type"] == "Wall" else "terrace"


def block(name, season=None, r_plants=True):
    import math
    import numpy as np
    import shapely
    from shapely.geometry import Polygon, LineString
    from shapely.ops import unary_union
    import mapbox_earcut as earcut
    import trimesh
    from scipy import ndimage
    import bergama_edge_geo_v1 as G
    B = BLOCKS[name]
    season = season or B["season"]
    H = B.get("size", SIZE) / 2
    WHAT.update({k.upper(): v for k, v in json.load(open(os.path.join(ROOT, "cached", "bergama_archicad_site", "what_proposal.json"), encoding="utf-8")).items()})
    cx, cy = B["at"]
    a = math.radians(B["water"])
    ex, ey = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))      # local x = towards the water, local y = along the bank
    L = lambda V: np.c_[(V[:, :2] - (cx, cy)) @ ex, (V[:, :2] - (cx, cy)) @ ey, V[:, 2]]
    planes = [(np.array(n, float), H) for n in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0))]
    faces = collections.defaultdict(list)                   # role -> [(V, T)]
    solids, tops, used, plants = [], [], collections.Counter(), []
    for key in ("proposal", "canopies", "context", "additions"):
        if not os.path.isfile(os.path.join(WORK, "geo_%s.pkl" % key)):
            log("FLAG block %s: %s was not read" % (name, key))
            continue
        d = G.load(key)
        S = d["attr"]["Surface"]
        for e in G.near(d, cx, cy, H * 1.42):
            w = what(e)
            if any(q in w for q in STYLE_SKIP) or ("season water" in w and season not in w) or ("Water - " in e["layer"] and season not in e["layer"]):
                continue
            if key == "context" and "water" in (e.get("mat") or ""):      # water outside the site has no season
                continue
            if key == "context" and (e.get("id") or "").startswith("BGA-proposal-2f80930394d94a69"):      # old piece of wall in front of the Tabak bridge, the river wall of the proposal stands there now
                continue
            if key == "additions" and "kerb_lawn" in (e.get("id") or ""):      # the proposal holds the same kerbs already
                used[("left out", "kerb of the additions file, already in the proposal", "")] += 1
                continue
            if e["type"] == "Object" and "boulder" in (e.get("lib") or "").lower():
                q = np.concatenate([L(V)[:, :2] for V, T, N in G.tris(e, S)] or [np.full((1, 2), 99.0)])
                if (np.abs(q) < H).all(1).any() and (np.abs(q) > H).any():     # a boulder sliced by the side of the block gives black splinters
                    used[("left out", "boulder on the edge of the block", "")] += 1
                    continue
            hit = False
            for V, T, N in G.tris(e, S):
                V = L(V)
                rs = [role(e, n) for n in N]
                if rs and rs[0] == "water":                 # only the top of the water body
                    A = V[T]
                    nz = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
                    keep = nz[:, 2] > 0.7 * np.linalg.norm(nz, axis=1)
                    T, rs = T[keep], [r for r, k in zip(rs, keep) if k]
                A = V[T]
                near_ = ((A[:, :, 0].min(1) < H) & (A[:, :, 0].max(1) > -H) & (A[:, :, 1].min(1) < H) & (A[:, :, 1].max(1) > -H))
                if not near_.any():
                    continue
                v2, t2, n2 = G.clip_soup(V, T[near_], [r for r, k in zip(rs, near_) if k], planes)
                if not len(t2):
                    continue
                q = v2[np.unique(t2)]
                if rs[0] in ("bridge", "railing", "wall") and np.ptp(q[:, :2], axis=0).max() < 0.25 and np.abs(q[:, :2]).max() > H - 0.01:      # the last few centimetres of a railing or parapet at the side of the block: a loose post
                    continue
                hit = True
                n2 = np.array(n2)
                for r in set(n2):
                    faces[r].append((v2, t2[n2 == r], e))
                if rs and rs[0] != "water":
                    solids.append((V, T, e))
            if hit:
                used[(key, w or e["type"], e.get("mat") or e.get("lib") or "")] += 1
        for p in d["plants"]:
            q = L(np.array([p["at"]]))[0]
            if abs(q[0]) < H and abs(q[1]) < H:
                plants.append({"lib": p["lib"], "at": [round(float(v), 3) for v in q], "h": p["dim"]["z"], "w": p["dim"]["x"], "turn": round(math.degrees(p["angle"] or 0) - B["water"], 1), "id": p["g"]})
    earth = [i for i, (V, T, e) in enumerate(solids) if e["src"] != "canopies" and e["type"] not in ("Object", "Lamp", "Door", "Window")]
    # ---- height scan: ground without canopies, water level
    st = 0.1
    n = int(round(2 * H / st))
    ZG, KG = G.raster([(solids[i][0], solids[i][1]) for i in earth], -H, -H, n, st)
    ZW, _ = G.raster([(v, t) for v, t, _ in faces.get("water", [])], -H, -H, n, st)
    RG = np.array([role(solids[i][2], "") for i in earth] + ["none"])[KG]
    stub = [i for k, i in enumerate(earth) if solids[i][2]["type"] == "Wall" and 0 < (KG == k).sum() * st * st < 0.6 and np.abs(solids[i][0][:, :2]).max() < H
            and np.ptp(ZG[ndimage.binary_dilation(KG == k, iterations=4)]) < 0.6 and not (RG[ndimage.binary_dilation(KG == k, iterations=4)] == "deck").any()]      # wall ends buried in the bank: only a loose piece of the top shows
    stub += [i for k, i in enumerate(earth) if solids[i][2]["type"] == "Wall" and 0 < (KG == k).sum() * st * st < 0.15 and np.abs(solids[i][0][:, :2]).max() >= H - 1e-3
             and np.ptp(ZG[ndimage.binary_dilation(KG == k, iterations=4) & (KG != k)]) < 1.0]      # splinter of a neighbouring wall in a corner of the block
    if stub:
        gone = {id(solids[i][2]) for i in stub}
        for r in faces:
            faces[r] = [q for q in faces[r] if id(q[2]) not in gone]
        solids = [q for q in solids if id(q[2]) not in gone]
        used[("left out", "buried wall end of which only a loose piece of the top shows", "")] += len(gone)
        log("block %s: %d buried wall ends left out" % (name, len(gone)))
        earth = [i for i, (V, T, e) in enumerate(solids) if e["src"] != "canopies" and e["type"] not in ("Object", "Lamp", "Door", "Window")]
        ZG, KG = G.raster([(solids[i][0], solids[i][1]) for i in earth], -H, -H, n, st)
        RG = np.array([role(solids[i][2], "") for i in earth] + ["none"])[KG]
    PV = np.isin(RG, ("quay", "terrace", "pavers", "cycle", "path", "step"))
    low = 0
    for V, T, e in faces.get("ground", []):                  # thin edges of the terrain that stand up in the joint between two pavings go under them
        for k in np.unique(T):
            i, j = int((V[k][0] + H) / st), int((V[k][1] + H) / st)
            q = (slice(max(0, i - 3), max(0, i + 4)), slice(max(0, j - 3), max(0, j + 4)))
            if PV[q].size and PV[q].mean() > 0.7 and V[k][2] > ZG[q][PV[q]].min() - 0.03:
                V[k][2] = ZG[q][PV[q]].min() - 0.03
                low += 1
    if low:
        log("block %s: %d terrain corners between pavings lowered under them" % (name, low))
    for v, t, e in faces.get("bridge_road", []):             # the road beside a bridge deck: its corners go onto the corners of the deck, no 2 cm joint across the road
        if e["type"] == "Mesh":
            C_ = np.concatenate([q[0] for q in faces["bridge_road"] if q[2]["type"] == "Roof"] or [np.zeros((0, 3))])
            for k in range(len(v)) if len(C_) else ():
                d_ = np.hypot(*(C_[:, :2] - v[k, :2]).T)
                if d_.min() < 0.05:
                    v[k, :2] = C_[d_.argmin(), :2]
    paved = []                                              # open joints and notches up to 0.35 m wide between two pavings are closed with a stone strip
    for r in ("quay", "terrace", "pavers", "deck", "wall", "bridge", "bridge_road", "kerb"):
        for v, t, e in faces.get(r, []):
            A = v[t]
            nz = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
            k = nz[:, 2] > 0.7 * np.maximum(np.linalg.norm(nz, axis=1), 1e-9)
            if k.any():
                paved.append(unary_union(shapely.make_valid(shapely.polygons(A[k][:, :, :2]))).buffer(0.002))
    if paved:
        U = unary_union(paved)
        gap = U.buffer(0.175, join_style=2).buffer(-0.175, join_style=2).intersection(shapely.box(-H, -H, H, H)).difference(U)
        area, PZ = 0, np.where(np.isin(RG, ("quay", "terrace", "pavers", "deck", "wall", "bridge", "bridge_road", "kerb")), ZG, 1e9)
        for g in getattr(gap, "geoms", [gap]):
            if g.geom_type != "Polygon" or g.area < 0.02:
                continue
            g = shapely.segmentize(g.buffer(0.004, join_style=2), 0.5)
            rings = [np.array(g.exterior.coords)[:-1]] + [np.array(q.coords)[:-1] for q in g.interiors]
            P = np.concatenate(rings)
            t = earcut.triangulate_float64(P, np.cumsum([len(r) for r in rings]).astype(np.uint32)).reshape(-1, 3).astype(int)
            w = np.array([(P[b] - P[a])[0] * (P[c] - P[a])[1] - (P[b] - P[a])[1] * (P[c] - P[a])[0] for a, b, c in t])
            t[w < 0] = t[w < 0][:, ::-1]
            z = []
            for x, y in P:
                i, j = int((x + H) / st), int((y + H) / st)
                z.append(PZ[max(0, i - 3):i + 4, max(0, j - 3):j + 4].min())
            if max(z) > 1e8:
                continue
            faces["terrace"].append((np.c_[P, np.array(z) - 0.005], t, dict(g="", type="Object", layer="", id="joint strip", mat="stone strip in an open joint", lib="", src="plan", box=[])))
            area += g.area
        if area:
            used[("added", "stone strip in the open joints between two pavings, %.1f m2" % area, "")] += 1
            log("block %s: open joints between pavings closed, %.1f m2" % (name, area))
    for r in ("quay", "pavers", "cycle", "path", "asphalt", "bridge_road", "lawn"):      # these meshes are only a top face in the Archicad file: an edge face 0.35 m down, or one looks under them (black lines)
        for q, (v, t, e) in enumerate(faces.get(r, [])):
            A = v[t]
            nz = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
            if e["type"] != "Mesh" or (nz[:, 2] < 0.3 * np.linalg.norm(nz, axis=1)).any():
                continue
            _, first, inv = np.unique(np.round(v, 3), axis=0, return_index=True, return_inverse=True)
            w = first[np.asarray(inv).reshape(-1)[t]]
            E = np.concatenate([w[:, [0, 1]], w[:, [1, 2]], w[:, [2, 0]]])
            E = E[E[:, 0] != E[:, 1]]
            have = {(a, b) for a, b in E.tolist()}
            E = np.array([(a, b) for a, b in E.tolist() if (b, a) not in have and not any(abs(v[a, k] - c) < 1e-3 and abs(v[b, k] - c) < 1e-3 for k in (0, 1) for c in (H, -H))])
            if len(E):
                m, d = len(v), np.array((0, 0, 0.35))
                faces[r][q] = (np.r_[v, v - d], np.r_[t, np.c_[E[:, 0], E[:, 0] + m, E[:, 1]], np.c_[E[:, 1], E[:, 0] + m, E[:, 1] + m]], e)
    for v, t, e in list(faces.get("riverbed", [])) if not faces.get("bank") else []:         # (a file with its own river bank pieces needs no split) steep parts of the gravel = bank: own surface in Unreal
        A = v[t]
        nz = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
        ar = np.linalg.norm(nz, axis=1)
        k = (nz[:, 2] < 0.94 * ar) & bool(B.get("bank", True))
        if B.get("bank", True) is True:                     # concrete bed (Aras 24 Dec 13:51 UTC): only the flat part under water; every slope and every dry part is earth bank
            c = A.mean(1)
            ij = np.clip(((c[:, :2] + H) / st).astype(int), 0, len(ZW) - 1)
            w = ZW[ij[:, 0], ij[:, 1]]
            k |= (w < -1e8) | (w - c[:, 2] < 0.05)
        elif k.any():                                         # one piece from 20 degrees on, if at least 2 m2 of it are steeper than 39 degrees; the rest stays river bed
            m = trimesh.Trimesh(np.round(v, 3), t[k], process=False)
            m.merge_vertices()
            j = np.flatnonzero(k)
            for c in trimesh.graph.connected_components(m.face_adjacency, nodes=np.arange(len(j)), min_len=1):
                if ar[j[c]][nz[j[c], 2] < 0.78 * ar[j[c]]].sum() / 2 < 2.0:
                    k[j[c]] = False
        if k.any():
            faces["bank"].append((v, t[k], e))
            faces["riverbed"] = [q for q in faces["riverbed"] if q[2] is not e] + [(v, t[~k], e)]
    for v, t, e in list(faces.get("ground", [])):            # the corrected river slopes of the site file are "ground" there: steep parts = earth bank, flat parts stay green
        if not (e.get("id") or "").startswith("MF-ground"):
            continue
        A = v[t]
        nz = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
        k = nz[:, 2] < 0.94 * np.linalg.norm(nz, axis=1)
        if k.any():
            faces["bank"].append((v, t[k], e))
            faces["ground"] = [q for q in faces["ground"] if q[2] is not e] + ([(v, t[~k], e)] if not k.all() else [])
    if faces.get("bank"):                                    # the class map follows: dry earth slopes = bank
        zk = G.raster([(v, t) for v, t, _ in faces["bank"]], -H, -H, n, st)[0]
        RG = np.where(np.isin(RG, ("riverbed", "ground")) & (np.abs(zk - ZG) < 0.06) & ~((ZW > ZG + 0.05) & (ZW > -1e8)), "bank", RG)
    bed = ZG[ZG > -1e8].min()
    zb = float(math.floor((bed - BASE) * 10) / 10)
    for r in list(faces):                                   # nothing below the black base
        low = [(v, t, e) for v, t, e in faces[r] if v[:, 2].min() >= zb]
        for v, t, e in faces[r]:
            if v[:, 2].min() < zb:
                v2, t2, _ = G.clip_soup(v, t, [r] * len(t), [(np.array((0, 0, -1.0)), -zb)])
                if len(t2):
                    low.append((v2, t2, e))
        faces[r] = low
    if (ZG < -1e8).any():
        log("FLAG block %s: %d cells of 0.1 m without ground" % (name, int((ZG < -1e8).sum())))
    # ---- the four sides: section of every solid with the plane, filled down to the base; water between bed and level
    cut, wside = [], []

    def polys(gg):
        return [p for p in getattr(gg, "geoms", [gg]) if p.geom_type == "Polygon" and p.area > 1e-5]

    def to3(ax, sg, p2):
        p2 = np.asarray(p2)
        c = np.full(len(p2), sg * H)
        return np.c_[c, p2[:, 0], p2[:, 1]] if ax == 0 else np.c_[p2[:, 0], c, p2[:, 1]]

    def tri2(p, ax, sg):
        rings = [np.array(p.exterior.coords)[:-1]] + [np.array(r.coords)[:-1] for r in p.interiors]
        P = np.concatenate(rings)
        t = earcut.triangulate_float64(P, np.cumsum([len(r) for r in rings]).astype(np.uint32)).reshape(-1, 3)
        V3 = to3(ax, sg, P)
        nrm = np.cross(V3[t[:, 1]] - V3[t[:, 0]], V3[t[:, 2]] - V3[t[:, 0]])[:, ax] * sg
        t[nrm < 0] = t[nrm < 0][:, ::-1]
        return V3, t
    for ax, sg in ((0, 1), (0, -1), (1, 1), (1, -1)):
        o = 1 - ax
        segs_w, pieces = [], []
        prof = np.full(int(round(2 * H / 0.02)) + 1, -1e9)     # highest earth along the side, every 2 cm
        slab = prof.copy()                                       # timber deck slabs: earth goes up to them only where it lies close under them, the river goes on below the rest
        ss = np.linspace(-H, H, len(prof))
        for V, T, e in solids + [(v, t, ee) for v, t, ee in faces.get("water", [])]:
            wat = role(e, "") == "water"
            A = V[T]
            dd = A[:, :, ax] - sg * (H - 1e-4)
            c = (dd.min(1) < 0) & (dd.max(1) > 0)
            if not c.any():
                continue
            sg2 = []
            for t, q in zip(A[c], dd[c]):
                pts = []
                for i in range(3):
                    j = (i + 1) % 3
                    if (q[i] < 0) != (q[j] < 0):
                        f = q[i] / (q[i] - q[j])
                        pts.append(t[i] + (t[j] - t[i]) * f)
                if len(pts) == 2 and np.linalg.norm(pts[0] - pts[1]) > 1e-6:
                    sg2.append([(round(float(p[o]), 5), round(float(p[2]), 5)) for p in pts])
            if wat:
                segs_w += sg2
                continue
            above = e["src"] == "canopies" or e["type"] in ("Object", "Lamp") or (e.get("id") or "").startswith(("HERITAGE-ROAD-300E321N", "HERITAGE-CYCLE-300E321N"))      # road on the Tabak bridge: no earth under it, the arches stay open
            pg = polys(shapely.polygonize([LineString(q) for q in sg2])) if len(sg2) > 2 else []
            soil = role(e, "") == "ground"                   # terrain: thin upright edges (under 0.2 m wide) are left out of the black cut
            pieces += [] if soil else pg
            if not pg and not above and e.get("skirtType") != "SurfaceOnlyWithoutSkirt" and len(sg2) > 2:
                used[("open section", e["type"], e.get("mat") or "")] += 1
            if not above:
                own = np.full(len(prof), -1e9)
                for (s0, z0), (s1, z1) in sg2:
                    if s0 > s1:
                        s0, z0, s1, z1 = s1, z1, s0, z0
                    i0, i1 = np.searchsorted(ss, (s0 - 1e-6, s1 + 1e-6))
                    if i1 > i0:
                        z = z0 + (ss[i0:i1] - s0) * ((z1 - z0) / max(s1 - s0, 1e-9))
                        own[i0:i1] = np.maximum(own[i0:i1], z)
                if e["type"] == "Slab" and role(e, "") == "deck":
                    slab = np.maximum(slab, own)
                    continue
                prof = np.maximum(prof, ndimage.grey_opening(own, 11, mode="nearest") if soil else own)
        prof = np.where(slab - prof < 0.7, np.maximum(prof, slab), prof)
        bad = prof < zb
        if bad.any():
            log("FLAG block %s: side %s%+d: %d of %d points without ground" % (name, "xy"[ax], sg, int(bad.sum()), len(prof)))
            prof[bad] = np.interp(ss[bad], ss[~bad], prof[~bad])
        fill = Polygon([(-H, zb)] + list(zip(ss, prof)) + [(H, zb)]).buffer(0)
        box = shapely.box(-H, zb, H, 500)
        whole = unary_union([fill] + [p.intersection(box) for p in pieces]).simplify(0.002)
        for p in polys(whole):
            cut.append(tri2(p, ax, sg))
        if segs_w:
            lev = np.full(len(ss), -1e9)
            for (s0, z0), (s1, z1) in segs_w:
                if s0 > s1:
                    s0, z0, s1, z1 = s1, z1, s0, z0
                i0, i1 = np.searchsorted(ss, (s0 - 1e-6, s1 + 1e-6))
                if i1 > i0:
                    lev[i0:i1] = np.maximum(lev[i0:i1], z0 + (ss[i0:i1] - s0) * ((z1 - z0) / max(s1 - s0, 1e-9)))
            m = lev > prof + 0.003
            i = 0
            while i < len(m):
                if not m[i]:
                    i += 1
                    continue
                j = i
                while j + 1 < len(m) and m[j + 1]:
                    j += 1
                if j > i:
                    q = Polygon(list(zip(ss[i:j + 1], prof[i:j + 1])) + list(zip(ss[i:j + 1], lev[i:j + 1]))[::-1]).buffer(0).simplify(0.002)
                    for p in polys(q):
                        wside.append(tri2(p, ax, sg))
                i = j + 1
    b4 = np.array([(-H, -H, zb), (H, -H, zb), (H, H, zb), (-H, H, zb)], float)
    cut.append((b4, np.array([(0, 2, 1), (0, 3, 2)])))
    return dict(name=name, season=season, H=H, faces=faces, cut=cut, wside=wside, plants=plants, used=used, ZG=ZG, ZW=ZW, RG=RG, st=st, zb=zb, bed=float(bed), B=B, up=CAM_UP, px=PX)


if __name__ == "__main__":
    if len(sys.argv) > 4 and sys.argv[1] == "dump":
        dump(sys.argv[2], int(sys.argv[3]), sys.argv[4])
    elif len(sys.argv) > 2 and sys.argv[1] == "block":
        import bergama_edge_scene_v1 as SC
        t_ = time.time()
        fp_ = os.path.join(WORK, "block_%s.pkl" % sys.argv[2])
        if "--scene" in sys.argv and os.path.isfile(fp_):       # only the additions changed: the cut of the last run is used again
            b_ = pickle.load(open(fp_, "rb"))
        else:
            b_ = block(sys.argv[2], next((a[9:] for a in sys.argv if a.startswith("--season=")), None))
            for L_ in b_["faces"].values():
                L_[:] = [(v, t, {k: e.get(k) for k in ("g", "type", "mat", "lib", "src", "layer", "id")}) for v, t, e in L_]
            pickle.dump(b_, open(fp_, "wb"))
        r_ = SC.build(b_, log)
        SC.preview(*r_, path=os.path.join(WORK, sys.argv[2], "check.png"), W=int(os.environ.get("BGA_CHECK_W", 1600)))
        log("block %s: written to %s, %.0f s" % (sys.argv[2], os.path.join(WORK, sys.argv[2]), time.time() - t_))