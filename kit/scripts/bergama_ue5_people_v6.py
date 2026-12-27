# -*- coding: utf-8 -*-
"""Bergama: which posed figure sits, stands or walks where in the room pictures (24 Dec 2026). Reads only; writes ifc/<key>_people.json for the render script.
Seats: the drawn chairs of <key>.rooms.json / <key>.glb (armchairs: the stand-in model the render script puts there, same size rule).
Rules: hips on the seat, back at the backrest, feet on the floor, face to the table; no face nearer than NEAR, below TURN_M only faces turned away;
no figure twice in one picture; fixed seed. Checked for each figure: gap to the seat, parts inside a table top, walls and furniture beside standing ones.
Where the drawn seat is lower than the figure's, a cushion fills the gap (an addition in Unreal, like the figure).
Figures: Microsoft Rocketbox Avatar Library, (c) 2020 Microsoft, MIT License (cached/bergama_ue5/people).
Hard check (Aras 24 Dec: "this guy is sitting wrong way"): the backrest side is measured again on the triangles of the seat; the face must look away from it,
towards the table, not at a wall; no part in the table top or the armrests. List: output/bergama_ue5/people_check_<key>.csv; check cameras: "checks" in the json.
Run: python -I -X utf8 bergama_ue5_people_v1.py [key ...]"""
import csv, json, math, os, random, re, struct, sys
import numpy as np
import shapely

import bergama_ue5_begum_stools_v1 as STOOLS

UEC = os.path.join(("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama")), *(("Assets",) if os.path.isdir(os.path.join(("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama")), "Assets", "cached", "bergama_ue5")) else ()), "cached", "bergama_ue5")
IFC, PPL, FUR = os.path.join(UEC, "ifc"), os.path.join(UEC, "people"), os.path.join(UEC, "furniture_polyhaven")
NEAR, TURN_M = 4.0, 6.5
# picture: camera (x, y, z), target, lens, seats to fill, farthest seat m, figures by hand: (id, x, y, looks towards x, y, why)
VIEWS = {
    "n6v115b": {"I2": {"pos": (103.1, 41.7, 1.55), "to": (110, 37.4), "lens": 20, "n": 13, "far": 18, "up": 2,
                       "free": [("rb_stand_f01", 113.0, 37.35, 114.1, 37.75, "talking in the aisle between the cafe tables"), ("rb_stand_m01", 114.1, 37.75, 113.0, 37.35, "listening"),
                                ("rb_walk_m02", 118.6, 37.5, 112.0, 37.6, "walking along the aisle to the entrance")]},
                "I3": {"pos": (13.4, 36.6, 1.6), "to": (6.5, 49.5), "lens": 20, "n": 0, "far": 14, "up": 0,      # lab 5.1: bar stools fit no seated figure, so all stand
                       "free": [("rb_lab_standing_m01", 8.66, 38.58, 8.66, 39.3, "works standing at the lab bench"), ("rb_bench_standing_m02", 10.06, 40.85, 10.06, 40.2, "works standing at the lab bench"),
                                ("rb_stand_f02", 12.35, 43.5, 12.5, 44.4, "listening in the aisle"), ("rb_stand_m01", 12.5, 44.4, 12.35, 43.5, "talking in the aisle")]}},
    "hub": {"I2": {"pos": (75.9, 24.0, 1.6), "to": (89, 13.5), "lens": 20, "n": 12, "far": 16, "up": 0,
                   "free": [("rb_stand_f03", 84.1, 17.2, 84.9, 16.9, "talking between the tables"), ("rb_stand_m02", 84.95, 16.85, 84.1, 17.2, "talking"),
                            ("rb_walk_f02", 88.6, 19.6, 84.0, 20.8, "coming in from the glazed door")]},
            # v5: the hall for the sheet: from the free corner without a table, glazed door and garden windows ahead, set tables on both sides
            "I5": {"pos": (77.0, 15.9, 1.6), "to": (90, 19.9), "lens": 20, "n": 14, "near": 3.6, "far": 13, "up": 0,
                   "free": [("rb_walk_f02", 88.6, 19.6, 84.0, 20.6, "coming in from the glazed door"), ("rb_stand_m02", 84.1, 17.1, 84.9, 16.9, "talking between the tables"), ("rb_stand_f03", 84.9, 16.9, 84.1, 17.1, "talking")]},
            # v6: the hall from its south-west corner: no table cut by the picture edge, nobody standing about, one person comes in
            "I6": {"pos": (77.7, 12.7, 1.55), "to": (85.09, 22.16), "lens": 20, "n": 16, "near": 3.6, "far": 14, "up": 0, "any": True,
                   "free": [("rb_walk_f02", 88.9, 19.6, 84.0, 20.6, "coming in from the glazed door")]},
            "I3": {"pos": (30.2, 19.4, 1.6), "to": (16, 20.4), "lens": 20, "n": 5, "near": 5.5, "far": 13, "up": 0,      # reading room
                   "free": [("rb_stand_f03", 22.6, 20.55, 22.6, 21.9, "looking for a book at the shelves"), ("rb_walk_f02", 19.6, 20.6, 24.0, 20.3, "walking along the aisle")]},
             # v3: reading room from beyond the computer desk, nobody nearer than 4 m
             "I4": {"pos": (25.3, 20.5, 1.6), "to": (15.5, 19.0), "lens": 20, "n": 5, "near": 3.9, "far": 9, "up": 0,
                    "free": [("rb_stand_f03", 21.0, 20.72, 20.75, 21.9, "looking for a book at the shelves"), ("rb_walk_f02", 17.4, 19.95, 24.0, 20.2, "walking along the aisle")]},
            "I3 desks": {"pos": (30.2, 19.4, 1.6), "to": (16, 20.4), "lens": 20, "n": 2, "near": 3.5, "far": 5, "up": 0, "only": (101, 105), "desk": True, "any": True, "join": "I3", "free": []}},
    "begum_slim": {"I1": {"pos": (6.8, 9.6, 1.75), "to": (30, 9.0), "lens": 20, "n": 13, "far": 19, "up": 0,
                          "free": []},
                   # added to I1: two people at the front left table, seats 68 and 71 = backs to the camera (no close face)
                   "I1 front": {"pos": (6.8, 9.6, 1.75), "to": (30, 9.0), "lens": 20, "n": 2, "near": 3.0, "far": 5, "up": 0, "only": (68, 71), "any": True, "join": "I1", "free": []}},
}
VIEWS["begum_paved"] = dict(VIEWS["begum_slim"], C1={"pos": (42.5, 13.0, 1.54), "to": (29.3, 20.0), "lens": 24, "n": 0, "far": 14, "up": 0,      # v2: the court; 7th value = height, "ground" = height of the site there
    "free": [("rb_stand_f01", 35.3, 18.6, 34.4, 18.25, "talking on the lawn", "ground"), ("rb_stand_m01", 34.4, 18.25, 35.3, 18.6, "listening", "ground"),
             ("rb_walk_f02", 31.5, 14.4, 26.0, 17.2, "walking across the court to the entrance", "ground"), ("rb_stand_m02", 26.95, 17.4, 36.0, 15.5, "looking into the court from the balcony", 3.0)]},
    # v6: scroll workshop G10 (12.4 x 7.1 m) from its south-west corner: four or five at the tables on lowered stools, a teacher, one at the cabinet
    G2={"pos": (42.95, 25.40, 1.55), "to": (50.3, 30.6), "lens": 20, "n": 0, "far": 14, "up": 0, "sit": True,
        "free": [("rb_stand_m02", 46.55, 29.60, 45.7, 28.9, "teacher, talking to the woman at the table"),
                 ("rb_bench_standing_m02", 49.30, 30.90, 49.30, 31.9, "takes a scroll from the cabinet"),
                 ("rb_walk_f02", 51.0, 25.65, 46.0, 25.5, "coming in")]})
ROWS = []
SEAT = re.compile(r"^(chair|dining chair|metal garden chair|armchair|school chair)", re.I)
TABLE = re.compile(r"^(round table|dining table)", re.I)


def tris(p):
    """{mesh name: triangles in x east, y north, z up}; a .gltf reads its .bin"""
    if p.endswith(".glb"):
        b = open(p, "rb").read()
        n = struct.unpack("<I", b[12:16])[0]
        g, bb = json.loads(b[20:20 + n]), b[28 + n:]
    else:
        g = json.load(open(p, encoding="utf-8"))
        bb = open(os.path.join(os.path.dirname(p), g["buffers"][0]["uri"]), "rb").read()
    out = {}

    def rd(i):
        a = g["accessors"][i]
        v = g["bufferViews"][a["bufferView"]]
        k, t = {"SCALAR": 1, "VEC3": 3}[a["type"]], {5126: "<f4", 5125: "<u4", 5123: "<u2"}[a["componentType"]]
        if v.get("byteStride") not in (None, k * np.dtype(t).itemsize):
            raise SystemExit("STOP: interleaved buffer in " + p)
        return np.frombuffer(bb, t, a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
    for nd in g["nodes"]:
        if "mesh" not in nd:
            continue
        T = np.array(nd.get("translation", (0, 0, 0)), float)
        if any(k in nd for k in ("matrix", "rotation", "scale")):
            print("FLAG node with a turn or scale in %s: %s" % (os.path.basename(p), nd.get("name")))
        for q in g["meshes"][nd["mesh"]]["primitives"]:
            P = rd(q["attributes"]["POSITION"]) + T
            P = np.c_[P[:, 0], -P[:, 2], P[:, 1]]
            out.setdefault(nd.get("name", "?"), []).append(P[rd(q["indices"]).reshape(-1, 3)])
    return {k: np.vstack(v) for k, v in out.items()}


def figure(fid, hip):
    """points as (right-hand side, forward, up) of the figure: hips at 0, 0"""
    V = np.unique(np.vstack(list(tris(os.path.join(PPL, fid, fid + ".glb")).values())).reshape(-1, 3), axis=0)
    V = np.c_[V[:, 0], -V[:, 1], V[:, 2]]                   # the GLB looks to the south: forward = -north
    s = V[(abs(V[:, 0]) < 0.17) & (V[:, 1] > -0.16) & (V[:, 1] < 0.08) & (V[:, 2] > 0.30)]
    r = V[(abs(V[:, 0]) < 0.14) & (V[:, 2] > 0.62) & (V[:, 2] < 0.95)]
    return {"V": V, "seat": max(float(np.percentile(s[:, 2], 0.4)), hip - 0.135) if hip else 0.465, "rear": float(r[:, 1].min()) if len(r) else -0.2}


def place(V, x, y, z, phi):
    """figure points in the room; phi = direction of the face, degrees from east"""
    a = math.radians(phi + 90)
    return np.c_[x + V[:, 0] * math.cos(a) + V[:, 1] * math.sin(a), y + V[:, 0] * math.sin(a) - V[:, 1] * math.cos(a), z + V[:, 2]]


_ARM = []


def armchair(f):
    """triangles of the stand-in armchair as furniture() of the render script places it"""
    if not _ARM:
        T = np.vstack(list(tris(os.path.join(FUR, "modern_arm_chair_01", "modern_arm_chair_01.gltf")).values()))
        _ARM.append((T, T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0)))
    T, lo, hi = _ARM[0]
    clip = lambda v, a, b: max(a, min(b, v))
    w, d, h = f["size"]
    bx, by = f["back"]
    t = f["turn"] + math.degrees(math.atan2(by, bx)) - 90.0
    if abs(bx) > abs(by):
        w, d = d, w
    k = clip((clip(w / (hi[0] - lo[0]), 0.7, 1.6) + clip(d / (hi[1] - lo[1]), 0.7, 1.6)) / 2, 0.8, 1.1)
    kz = clip(clip(h / (hi[2] - lo[2]), 0.6, 1.3), 0.85, 1.1)
    P = (T - np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])) * np.array([k, k, kz])
    a = math.radians(t)
    return np.stack([f["at"][0] + P[..., 0] * math.cos(a) - P[..., 1] * math.sin(a), f["at"][1] + P[..., 0] * math.sin(a) + P[..., 1] * math.cos(a), f["z"] + P[..., 2] + 0.003], -1)


def seat_of(f, T):
    """(face direction, seat height above the floor, distance of the backrest's front from the middle of the chair)"""
    phi = math.degrees(math.atan2(f["back"][1], f["back"][0])) + f["turn"] + 180.0
    c, s = math.cos(math.radians(phi)), math.sin(math.radians(phi))
    if f["lib"].lower().startswith("armchair"):
        t = armchair(f)
    else:
        m = T.mean(1)
        t = T[(np.hypot(m[:, 0] - f["at"][0], m[:, 1] - f["at"][1]) < 0.36) & (abs(m[:, 2] - f["z"] - 0.5) < 0.6)]
    q = t.reshape(-1, 3) - np.array([f["at"][0], f["at"][1], f["z"]])
    u, v = (q[:, 0] * c + q[:, 1] * s).reshape(-1, 3), (-q[:, 0] * s + q[:, 1] * c).reshape(-1, 3)
    z = q[:, 2].reshape(-1, 3)
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    A = np.linalg.norm(n, axis=1) / 2
    up = (abs(n[:, 2]) / (2 * A + 1e-12) > 0.85) & (abs(v.mean(1)) < 0.2) & (abs(u.mean(1)) < 0.2) & (z.mean(1) > 0.28) & (z.mean(1) < 0.52)
    if not up.any():
        return None
    o = np.argsort(z.mean(1)[up])[::-1]
    a = np.cumsum(A[up][o])
    h = float(z.mean(1)[up][o][np.searchsorted(a, 0.15 * a[-1])])                     # upper side of the seat
    b = (abs(v) < 0.17) & (z > h + 0.18) & (z < h + 0.45) & (u < 0.05)
    hi_ = (z > h + 0.25) & (abs(v) < 0.4)                   # everything above elbow height is the backrest
    off = math.degrees(math.atan2(v[hi_].mean(), -u[hi_].mean())) if hi_.any() else 180.0      # 0 = the backrest is exactly behind the figure
    arm = (z > h + 0.08) & (z < h + 0.30) & (u > -0.05) & (u < 0.2) & (abs(v) > 0.15)
    return phi, h, float(u[b].max()) if b.any() else -0.18, off, float(abs(v[arm]).min()) if arm.any() else 9.0, float(z[arm].max()) if arm.any() else 0.0


def ahead(body, x, y, z, phi):
    """free metres in front of the eyes (building and furniture above 1 m)"""
    return min(9.0, hit(body, np.array([x, y, z]), np.array([math.cos(math.radians(phi)), math.sin(math.radians(phi)), 0.0])))


def check_cam(body, q, P):
    """low, near camera beside a figure with a free line to head, hips and feet; the freest of 12 directions"""
    best = None
    for w in (90, -90, 65, -65, 115, -115, 40, -40, 140, -140, 0, 180):
        for r in (2.1, 1.6):
            a = math.radians(q["face"] + w)
            cx, cy = q["x"] + r * math.cos(a), q["y"] + r * math.sin(a)
            n = 0
            for h in (0.2, 0.55, 0.8, 1.2):
                dz = (q["z"] + h - (q["z"] + 1.25)) / r
                o, d = np.array([cx, cy, q["z"] + 1.25]), np.array([-math.cos(a), -math.sin(a), dz])
                n += hit(body, o, d) > r - 0.42
            for o in P:                                     # nobody else before the camera
                e = max(0.0, min(1.0, ((o["x"] - cx) * (q["x"] - cx) + (o["y"] - cy) * (q["y"] - cy)) / r ** 2))
                n -= o is not q and abs(o["z"] - q["z"]) < 1 and math.hypot(cx + e * (q["x"] - cx) - o["x"], cy + e * (q["y"] - cy) - o["y"]) < (0.7 if e < 0.7 else 0.3)
            n -= 4 * (hit(body, np.array([cx, cy, q["z"] + 1.25]), np.array([-math.sin(a), math.cos(a), 0.0])) < 0.15)
            if best is None or n > best[0]:
                best = (n, cx, cy)
        if best[0] == 4:
            break
    return {"pos": [round(best[1], 2), round(best[2], 2), round(q["z"] + 1.25, 2)], "to": [q["x"], q["y"]], "clear": best[0]}


def hit(body, o, d):
    a, e1, e2 = body[:, 0], body[:, 1] - body[:, 0], body[:, 2] - body[:, 0]
    h = np.cross(d, e2)
    k = (e1 * h).sum(1)
    ok = abs(k) > 1e-9
    f = np.where(ok, 1 / np.where(ok, k, 1), 0)
    q = o - a
    u, w = f * (q * h).sum(1), np.cross(q, e1)
    v, m = f * (w @ d), f * (e2 * w).sum(1)
    i = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (m > 0.02)
    return float(m[i].min()) if i.any() else 99.0


def ground(key, x, y):
    """height of the site at a point: grid of <key>_ground.json"""
    g = json.load(open(os.path.join(IFC, key + "_ground.json"), encoding="utf-8"))
    i, j = int((x - g["x0"]) / g["cell"]), int((y - g["y0"]) / g["cell"])
    print("   ground at %.2f, %.2f: %.3f m, %s" % (x, y, g["z"][i][j], g["names"][g["k"][i][j]]))
    return round(float(g["z"][i][j]), 3)


def edge(t, x, y):
    """the point of the table top nearest to a chair: at a long table one sits across the edge, not towards the middle"""
    if t["lib"].lower().startswith("round"):
        return t["at"]
    a, w, d = math.radians(t["turn"]), t["size"][0] / 2, t["size"][1] / 2
    u, v = x - t["at"][0], y - t["at"][1]
    p, q = u * math.cos(a) + v * math.sin(a), -u * math.sin(a) + v * math.cos(a)
    p, q = max(-w, min(w, p)), max(-d, min(d, q))
    return t["at"][0] + p * math.cos(a) - q * math.sin(a), t["at"][1] + p * math.sin(a) + q * math.cos(a)


def in_table(P, t):
    """how many points of the figure stand inside the table top, and the deepest"""
    top, w, d = t["z"] + t["size"][2], t["size"][0], t["size"][1]
    q = P[:, :2] - np.array(t["at"])
    a = math.radians(-t["turn"])
    x, y = q[:, 0] * math.cos(a) - q[:, 1] * math.sin(a), q[:, 0] * math.sin(a) + q[:, 1] * math.cos(a)
    i = np.hypot(x, y) < w / 2 if t["lib"].lower().startswith("round") else (abs(x) < w / 2) & (abs(y) < d / 2)
    i &= (P[:, 2] > top - 0.035) & (P[:, 2] < top - 0.004)
    return int(i.sum()), float(top - P[i, 2].min()) if i.any() else 0.0


def main(keys):
    use, hips = {}, {}
    for r in csv.DictReader(open(os.path.join(PPL, "people.csv"), encoding="utf-8-sig")):
        use[r["id"]], hips[r["id"]] = r["use"], float(r["hip_joint_height_m"] or 0)
    FIG = {}
    fig = lambda i: FIG.setdefault(i, None) or FIG.__setitem__(i, figure(i, hips[i])) or FIG[i]
    for key in keys:
        J = json.load(open(os.path.join(IFC, key + ".rooms.json"), encoding="utf-8"))
        M = tris(os.path.join(IFC, key + ".glb"))
        S = {}
        for n, T in M.items():
            if n.startswith("FURN-"):
                S.setdefault(n.split("__")[0][5:].replace("-", " "), []).append(T)
        S = {n: np.vstack(v) for n, v in S.items()}
        body = np.vstack([T for n, T in M.items() if n.split("__")[0] not in ("SITE", "CEILING", "ROOF")])
        F, out, chk = J["furniture"], {}, {}
        tabs = [f for f in F if TABLE.match(f["lib"])]
        for view, v in VIEWS[key].items():
            rnd, (cx, cy, _z) = random.Random(24), v["pos"]
            L = math.hypot(v["to"][0] - cx, v["to"][1] - cy)
            dx, dy = (v["to"][0] - cx) / L, (v["to"][1] - cy) / L
            seats = []
            for i, f in enumerate(F):
                if not (SEAT.match(f["lib"]) or v.get("desk") and f["lib"].lower().startswith("office chair")) or not (abs(f["z"]) < 0.3 or v["up"] and f["z"] > 2):
                    continue
                x, y = f["at"]
                dep, side = (x - cx) * dx + (y - cy) * dy, (x - cx) * dy - (y - cy) * dx
                r = math.hypot(x - cx, y - cy)
                if dep < 1 or abs(side) / dep > 18.0 / v["lens"] * 0.92 or not v.get("near", NEAR) < r < v["far"] or i not in v.get("only", (i,)):
                    continue
                q = seat_of(f, S.get(f["lib"], np.zeros((1, 3, 3))))
                if not q:
                    print("FLAG %s %d: no seat surface found" % (f["lib"], i))
                    continue
                t = min(tabs, key=lambda t: math.hypot(t["at"][0] - x, t["at"][1] - y) + abs(t["z"] - f["z"]) * 9)
                gap = math.hypot(t["at"][0] - x, t["at"][1] - y)
                t = t if gap < 1.35 and abs(t["z"] - f["z"]) < 0.3 else None
                turned = abs((q[0] - math.degrees(math.atan2(cy - y, cx - x)) + 180) % 360 - 180)
                seats.append({"i": i, "f": f, "r": r, "q": q, "t": t, "away": turned, "g": tuple(t["at"]) + (t["z"],) if t else ("easy", round(y / 5.0), f["z"])})
            G = {}
            for s in seats:
                if s["r"] > TURN_M or s["away"] > 80:
                    G.setdefault(s["g"], []).append(s)
            gs = sorted(G, key=lambda g: (min(s["r"] for s in G[g]) * rnd.uniform(0.75, 1.35), str(g)))
            P, taken, up = [], {q["id"] for q in out.get(v.get("join"), [])}, 0
            for g in gs:
                if len(P) >= v["n"]:
                    break
                high = G[g][0]["f"]["z"] > 2
                if high and up >= v["up"]:
                    continue
                up += high
                c = sorted(G[g], key=lambda s: s["i"])
                rnd.shuffle(c)
                for s in c[:min(len(c), rnd.choice((2, 2, 3, 3, 4)), v["n"] - len(P))]:
                    kind = "seated at table" if s["t"] else "seated on chair, sofa or bench"
                    pool = [i for i in use if (use[i] == kind or v.get("any") and use[i].startswith("seated")) and i not in taken and "lab" not in i and "child" not in i]
                    phi, h, back, off, arm, armtop = s["q"]
                    e = edge(s["t"], *s["f"]["at"]) if s["t"] else None
                    aim = math.degrees(math.atan2(e[1] - s["f"]["at"][1], e[0] - s["f"]["at"][0])) if s["t"] else None
                    turn = abs((phi - aim + 180) % 360 - 180) if s["t"] else 0.0
                    free_ = ahead(body, s["f"]["at"][0], s["f"]["at"][1], s["f"]["z"] + 1.2, phi)
                    bad = [w for w, b_ in (("backrest not behind", abs(off) > 20), ("table not in front", turn > 25), ("wall in front", free_ < 1.2)) if b_]
                    if bad:
                        print("   REFUSED seat: %s %d: %s (backrest %.0f, table %.0f deg, free %.1f m)" % (s["f"]["lib"], s["i"], ", ".join(bad), off, turn, free_))
                        ROWS.append([key, view, "", "%s %d" % (s["f"]["lib"], s["i"]), "%.0f" % (phi % 360), "%.0f" % off, "%.0f" % turn, "%.1f" % free_, "%.3f" % h, "", "", "", "", "refused: " + ", ".join(bad)])
                        continue
                    best = None
                    for fid in rnd.sample(pool, len(pool)):
                        g_ = fig(fid)
                        t_ = max(-0.12, min(0.12, back - g_["rear"] + 0.01))
                        x, y = s["f"]["at"][0] + t_ * math.cos(math.radians(phi)), s["f"]["at"][1] + t_ * math.sin(math.radians(phi))
                        gap = g_["seat"] - h
                        dz = -gap if -0.03 <= gap < 0.014 else 0.0
                        W = place(g_["V"], x, y, s["f"]["z"] + dz, phi)
                        hit_ = in_table(W, s["t"]) if s["t"] else (0, 0.0)
                        cost = hit_[0] * hit_[1] / 1.5 + max(0, gap - 0.11) * 60 + max(0, -gap - 0.03) * 200
                        if best is None or cost < best[0]:
                            best = (cost, fid, x, y, s["f"]["z"] + dz, gap, hit_, t_)
                        if cost < 0.6:
                            break
                    if not best:
                        continue
                    cost, fid, x, y, z, gap, hit_, t_ = best
                    if gap > 0.118 or hit_[0] > 60 and hit_[1] > 0.018:
                        print("   left empty: %s %d (gap %.3f m, %d points in the table)" % (s["f"]["lib"], s["i"], gap, hit_[0]))
                        continue
                    W = place(fig(fid)["V"], 0, 0, 0, 0)                          # figure looking east: y = sideways
                    clash = int(((W[:, 2] > gap + h + 0.02) & (W[:, 2] < armtop - 0.015) & (abs(W[:, 1]) > arm + 0.01) & (W[:, 0] > -0.05) & (W[:, 0] < 0.2)).sum())
                    if clash > 60:
                        print("   REFUSED figure %s on %s %d: %d points in the armrests" % (fid, s["f"]["lib"], s["i"], clash))
                        ROWS.append([key, view, fid, "%s %d" % (s["f"]["lib"], s["i"]), "%.0f" % (phi % 360), "%.0f" % off, "%.0f" % turn, "%.1f" % free_, "%.3f" % h, "%.3f" % FIG[fid]["seat"], "", hit_[0], clash, "refused: armrests"])
                        continue
                    ROWS.append([key, view, fid, "%s %d" % (s["f"]["lib"], s["i"]), "%.0f" % (phi % 360), "%.0f" % off, "%.0f" % turn if s["t"] else "no table", "%.1f" % free_, "%.3f" % h, "%.3f" % FIG[fid]["seat"], "%.0f" % (max(0, gap - 0.012) * 1000 if gap >= 0.014 else 0), hit_[0], clash, "ok"])
                    taken.add(fid)
                    q = {"id": fid, "x": round(x, 3), "y": round(y, 3), "z": round(z, 3), "g": s["g"], "face": round(phi % 360, 1), "on": "%s %d" % (s["f"]["lib"], s["i"]), "why": "sits at a table" if s["t"] else "sits in an armchair or chair"}
                    if gap >= 0.014:
                        q["cushion"] = [round(s["f"]["at"][0] + 0.01 * math.cos(math.radians(phi)), 3), round(s["f"]["at"][1] + 0.01 * math.sin(math.radians(phi)), 3), round(s["f"]["z"] + h, 3), round(gap - 0.012, 3)]      # the figure sinks 12 mm into it
                    P.append(q)
                    print("%s %s %-13s on %-22s %4.1f m, face turned %3.0f deg from the camera | seat %.3f figure %.3f gap %+.3f | hips %+.2f | points in the table top %d, deepest %.3f" % (
                        key, view, fid, q["on"], s["r"], s["away"], h, FIG[fid]["seat"], gap, t_, hit_[0], hit_[1]))
            grp = {}
            for q in P:
                grp.setdefault(q.pop("g"), []).append(q)
            for g, c in grp.items():
                if len(c) == 1 and g[0] != "easy":          # nobody alone at a table for four
                    print("   taken out: %s, alone at the table" % c[0]["id"])
                    P.remove(c[0])
                    for w in ROWS:
                        if w[:3] == [key, view, c[0]["id"]]:
                            w[-1] = "taken out: alone at the table"
            for ox, oy, x, h, fid, phi in STOOLS.SEATED if v.get("sit") else ():      # v6: places and seat heights of bergama_ue5_begum_stools_v1.py
                W = place(fig(fid)["V"], x, oy, h - fig(fid)["seat"], phi)
                t = min((f for f in F if f["lib"].startswith("Dining Table")), key=lambda f: math.hypot(f["at"][0] - x, f["at"][1] - oy))
                b = in_table(W, t)
                P.append({"id": fid, "x": x, "y": oy, "z": round(h - fig(fid)["seat"], 3), "face": float(phi), "on": "Bar Stool", "why": "sits at the table over the sheets"})
                print("%s %s %-13s on a stool of %.3f m, feet %+.3f m, points in the table top %d, deepest %.3f%s" % (key, view, fid, h, h - fig(fid)["seat"] + float(fig(fid)["V"][:, 2].min()), b[0], b[1], "  FLAG" if b[0] > 60 and b[1] > 0.018 else ""))
            for fid, x, y, tx, ty, why, *zz in v["free"]:
                zf = ground(key, x, y) if zz == ["ground"] else zz[0] if zz else 0.0
                near = body[(abs(body[..., 0] - x).min(1) < 3) | (body[..., 0].min(1) < x) & (body[..., 0].max(1) > x)]
                z0, z1 = near[..., 2].min(1), near[..., 2].max(1)
                near = near[(z1 > zf + 0.25) & (z0 < zf + 1.7)]
                poly = shapely.buffer(shapely.polygons(near[..., :2]), 0.0005)
                d = float(shapely.distance(poly, shapely.Point(x, y)).min()) if len(near) else 9.0
                phi = math.degrees(math.atan2(ty - y, tx - x))
                P.append({"id": fid, "x": x, "y": y, "z": zf, "face": round(phi % 360, 1), "on": "ground" if zz == ["ground"] else "floor", "why": why})
                dep, side = (x - cx) * dx + (y - cy) * dy, (x - cx) * dy - (y - cy) * dx
                print("%s %s %-13s stands or walks at %.2f, %.2f; %.1f m away, picture x %d of 960; nearest wall, column or furniture %.2f m%s" % (
                    key, view, fid, x, y, math.hypot(x - cx, y - cy), 480 + v["lens"] / 36.0 * 960 * side / dep, d, "  FLAG too near" if d < 0.35 else ""))
            out[view] = P
            chk[view] = {"Ic%02d" % (n + 1): dict(check_cam(body, q, P), id=q["id"]) for n, q in enumerate(P)}
            if v.get("join"):                                # the same picture: counted on after its other figures
                n0 = len(out[v["join"]])
                out[v["join"]] += out.pop(view)
                chk[v["join"]].update({"Ic%02d" % (n0 + 1 + n): c for n, c in enumerate(chk[view].values())})
            print("   check cameras without a free line: %s" % ([c["id"] for c in chk[view].values() if c["clear"] < 3] or "none"))
            if v.get("join"):
                chk.pop(view)
            print("%s %s: %d figures, %d cushions" % (key, view, len(P), sum("cushion" in q for q in P)))
        with open(os.path.join(IFC, key + "_people.json"), "w", encoding="utf-8") as f:
            json.dump({"credit": "Microsoft Rocketbox Avatar Library, (c) 2020 Microsoft, MIT License", "views": out, "checks": chk}, f, indent=1)
        with open(os.path.join(os.path.dirname(os.path.dirname(UEC)), *(("Assets",) if os.path.isdir(os.path.join(os.path.dirname(os.path.dirname(UEC)), "Assets", "output", "bergama_ue5")) else ()), "output", "bergama_ue5", "people_check_%s.csv" % key), "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(["building", "picture", "figure", "seat (library name, number in the list)", "looks to, deg from east", "backrest off straight behind, deg", "table off straight ahead, deg", "free view ahead at eye height, m", "seat height, m", "figure seat height, m", "cushion, mm", "points in table top", "points in armrests", "result"])
            w.writerows(q for q in ROWS if q[0] == key)


if __name__ == "__main__":
    main(sys.argv[1:] or list(VIEWS))
