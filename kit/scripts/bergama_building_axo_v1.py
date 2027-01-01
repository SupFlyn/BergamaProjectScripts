# -*- coding: utf-8 -*-
"""bergama_building_axo_v1.py (23 Dec 2026): the exploded axonometry of one building for the student sheets, drawn from the render model
(<key>.glb + <key>.rooms.json, written by bergama_ifc_to_glb from the Archicad file). Runs in the cloud or on a laptop, without Archicad.
  python bergama_building_axo_v1.py --model n6v115.glb --building n6 --out DIR [--px 3000]
Look = the clay drawings (parallel view from 35.264 degrees, corner to the viewer, white ground, black cut, one sun). Every floor is cut
CUT m above its level, so rooms and furniture can be seen; what lies between the cut and the next floor is left out. Above the floors: the
timber columns and beams, whole, and the roof. Floor tones = room pens by access (open to all / bookable + staff / service), from rooms_<building>.json.
Colours and line widths = element_pens_v7.json. Scale and split into sheet boxes: SHEET below.
Works when every box writes a PDF and the log has no FLAG. Needs numpy, numba, pillow, trimesh, shapely, mapbox_earcut, opencv, pymupdf."""
import json
import math
import os
import re
import sys
import time

import cv2
import numpy as np
import shapely
import trimesh
from numba import njit
from PIL import Image
from shapely.geometry import LineString, Polygon, box as rect_of
from shapely.ops import polygonize, unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "Data")
arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
load = lambda n: json.load(open(os.path.join(DATA, n), encoding="utf-8"))
PEN = {e["key"]: e for e in load("element_pens_v7.json")["elements"]}
T = {s["key"]: s["min_mm"] for s in load("text_sizes_v1.json")["sizes"]}
RGB = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
fill = lambda k: RGB(PEN[k]["fill"][0])
INK, GREY = RGB(PEN["sign"]["line"]), RGB(PEN["edge"]["line"])
CUT = 1.4                                                           # m above the floor
LIGHT = (0.70, 0.30)                                                # share of light in the shade, share from the sun
SHADE = 0.72                                                        # what stays of the light in a cast shadow
SKIP = re.compile(r"^SITE")
TONE = {"open": "room_public", "booked": "room_lab", "staff": "room_lab", "service": "room_service"}      # access -> room pen; the rest stays white
# name of the sheet box -> mm, layers in it from top to bottom; high = a one-storey part is higher than the first floor; lift = m on the page between two layers; k = mm per m; shift = rooms file -> model
SHEET = {"n6": {"levels": [0.0, 3.5], "k": 1.1, "lift": 56.0, "shift": (0, 0), "az": -135,      # az = where the viewer stands, degrees; the others -45
                "boxes": {"exploded_axonometry": ((136, 255), ["Roof", "Timber structure", "First floor", "Ground floor"])}},
         "begum": {"levels": [0.0, 3.0], "k": 2.6, "lift": 34.0, "shift": (0, 0),
                   "corners": [(0.5, 6.4), (0.5, 22.3), (68.2, 32.4), (87.7, 16.0)],
                   "boxes": {"exploded_axonometry": ((291, 391), ["Roof", "Timber structure", "First floor", "Ground floor"])}},
         # corners = points of the plan where a dashed line runs through all layers; stand = the columns stand on the outline of the roof
         "hub": {"levels": [0.0, 3.5], "k": 2.9, "lift": 27.0, "shift": (0, 0), "say": {"Timber structure": "Columns"}, "high": True, "stand": True,
                 "corners": [(50.1, 1.9), (90.2, 1.9), (90.2, 25.1), (15.2, 15.0)],
                 "boxes": {"exploded_axonometry": ((291, 391), ["Roof", "Timber structure", "First floor", "Ground floor"])}}}
FLAGS = []


def log(s):
    print(s, flush=True)
    if s.startswith("FLAG"):
        FLAGS.append(s)


@njit(cache=False)
def draw(P, C, F, Z, I, N):
    """z-buffer: P triangles (n, 3, 3) in picture px and depth, C colours, F face number for the lines"""
    h, w = Z.shape
    for n in range(len(P)):
        ax, ay, az = P[n, 0]
        bx, by, bz = P[n, 1]
        cx, cy, cz = P[n, 2]
        det = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
        if abs(det) < 1e-9:
            continue
        i0, i1 = max(0, int(math.floor(min(ax, bx, cx) - .5))), min(w - 1, int(math.ceil(max(ax, bx, cx) - .5)))
        j0, j1 = max(0, int(math.floor(min(ay, by, cy) - .5))), min(h - 1, int(math.ceil(max(ay, by, cy) - .5)))
        for j in range(j0, j1 + 1):
            for i in range(i0, i1 + 1):
                px, py = i + .5 - ax, j + .5 - ay
                u = (px * (cy - ay) - (cx - ax) * py) / det
                v = ((bx - ax) * py - px * (by - ay)) / det
                if u >= -1e-9 and v >= -1e-9 and u + v <= 1 + 1e-9:
                    z = az + u * (bz - az) + v * (cz - az)
                    if z > Z[j, i]:
                        Z[j, i] = z
                        I[j, i] = C[n]
                        N[j, i] = F[n]


def pen_of(name):
    """class__surface -> pen"""
    c, s = name.split("__", 1)
    if re.search(r"glass|cam\b|cam ", s, re.I) and not s.lower().startswith("çam"):
        return "glass"
    if c.startswith("FURN") or c == "OBJECT":
        return "furniture"
    return "timber" if c in ("COLUMN", "BEAM") and re.search("wood|timber|pine|ah.ap", s, re.I) else "proposed"


def clip_z(P, z0, z1):
    """triangles between two levels (n, 3, 3); crossing ones are cut"""
    for sign, d in ((1, z1), (-1, -z0)):
        h = P[:, :, 2] * sign - d
        keep, cross = P[(h <= 1e-9).all(1)], np.where(~(h <= 1e-9).all(1) & ~(h >= -1e-9).all(1))[0]
        new = []
        for t, q in zip(P[cross], h[cross]):
            out = []
            for i in range(3):
                j = (i + 1) % 3
                if q[i] <= 0:
                    out.append(t[i])
                if (q[i] < 0 < q[j]) or (q[j] < 0 < q[i]):
                    out.append(t[i] + (t[j] - t[i]) * q[i] / (q[i] - q[j]))
            new += [(out[0], out[i], out[i + 1]) for i in range(1, len(out) - 1)]
        P = np.concatenate([keep, np.array(new).reshape(-1, 3, 3)]) if new else keep
    return P


def cap(P, z):
    """the cut face of one closed body at level z, as triangles (n, 3, 3)"""
    h = P[:, :, 2] - z
    X, h = P[(h.min(1) < 0) & (h.max(1) >= 0)], h[(h.min(1) < 0) & (h.max(1) >= 0)]
    L = []
    for t, q in zip(X, h):
        g = [t[i] + (t[(i + 1) % 3] - t[i]) * q[i] / (q[i] - q[(i + 1) % 3]) for i in range(3) if (q[i] < 0) != (q[(i + 1) % 3] < 0)]
        if len(g) == 2 and np.linalg.norm(g[0] - g[1]) > 1e-4:
            L.append(LineString([np.round(g[0][:2], 3), np.round(g[1][:2], 3)]))
    out = []
    if L:
        A = [q for q in polygonize(unary_union(L)) if q.area > 1e-4]
        A = sorted(A, key=lambda q: -q.area)
        rings = [q for q in A]
        for q in rings:                                             # an area inside an odd number of outlines is solid
            pt = q.representative_point()
            n = sum(1 for g in rings if g.area >= q.area and Polygon(g.exterior).contains(pt))
            if n % 2:
                v, f = trimesh.creation.triangulate_polygon(q, engine="earcut")
                out.append(np.column_stack([v, np.full(len(v), z)])[f])
    return np.concatenate(out) if out else np.zeros((0, 3, 3))


def bodies(g):
    """the separate solids of one mesh, (n, 3, 3) each, x / y / height"""
    m = trimesh.Trimesh(g.vertices, g.faces, process=False)
    m.merge_vertices(merge_tex=True, merge_norm=True, digits_vertex=4)
    lab = trimesh.graph.connected_component_labels(m.face_adjacency, node_count=len(m.faces))
    V = np.asarray(m.vertices)[m.faces][:, :, [0, 2, 1]] * (1, -1, 1)
    V = V[:, ::-1] if np.linalg.det(np.array(((1, 0, 0), (0, 0, -1), (0, 1, 0)))) < 0 else V
    o = np.argsort(lab, kind="stable")
    return [V[i] for i in np.split(o, np.cumsum(np.bincount(lab))[:-1])]


def sort_parts(path, lev):
    """the model taken apart: (triangles, class, pen, loose, lowest, highest, footprint) and the roofs over one storey"""
    todo, low = [], []
    for n, g in trimesh.load(path, process=False).geometry.items():
        if SKIP.match(n):
            continue
        k, c = pen_of(n), n.split("__")[0]
        loose = c.startswith("FURN") or c == "OBJECT"
        if loose or k == "glass" and c != "WALL":
            V = np.asarray(g.vertices)[g.faces][:, :, [0, 2, 1]] * (1, -1, 1)
            B = [V]
        else:
            B = bodies(g)
        wood = re.search("wood|timber|ah.ap", n, re.I)
        for P in B:
            lo, hi = P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0)
            size = hi - lo
            foot = rect_of(*lo[:2], *hi[:2]).buffer(0.01)
            c_, k_ = c, k
            if c == "BUILDINGELEMENTPROXY" and wood:                # the converter joins classes: told apart by size again
                c_ = "ROOF" if lo[2] > lev[1] - 0.45 and (min(size[:2]) > 2.4 or min(size[:2]) < 0.02) else "COLUMN" if max(size[:2]) < 2.3 else c
                k_ = "timber" if c_ == "COLUMN" else k
            if not loose and sorted(size)[1] < 0.1:                 # railing bars: thin grey, like furniture
                k_ = "furniture"
            if c_ == "ROOF" and lo[2] < lev[1] + 1:
                low.append((foot, hi[2] + 0.3))                     # over a part with one storey
            todo.append((P, c_, k_, loose, lo[2], hi[2], foot))
    return todo, low


def in_shade(Z, T, R, sun, s, x0, y0):
    """True where the sun does not reach the point seen in a pixel: a second depth picture, taken from the sun"""
    Q = np.array([np.cross((0, 0, 1), sun), np.cross(sun, np.cross((0, 0, 1), sun)), sun])
    Q = Q / np.linalg.norm(Q, axis=1)[:, None]
    P = T @ Q.T
    lo, hi, d = P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0), 40.0                              # 2.5 cm dots
    D = np.full((int((hi[1] - lo[1]) * d) + 3, int((hi[0] - lo[0]) * d) + 3), -1e9)
    P = np.stack([(P[:, :, 0] - lo[0]) * d + 1, (P[:, :, 1] - lo[1]) * d + 1, P[:, :, 2]], 2)
    n = len(P)
    draw(P, np.zeros((n, 1)), np.zeros(n, np.int64), D, np.zeros(D.shape + (1,)), np.zeros(D.shape, np.int64))
    j, i = np.where(Z > -1e8)
    p = np.column_stack([x0 + (i + .5) / s, y0 - (j + .5) / s, Z[j, i]]) @ R @ Q.T
    a, b = ((p[:, 0] - lo[0]) * d + 1).astype(int), ((p[:, 1] - lo[1]) * d + 1).astype(int)
    ok = (a >= 0) & (b >= 0) & (a < D.shape[1]) & (b < D.shape[0])
    M = np.zeros(Z.shape, bool)
    M[j[ok], i[ok]] = D[b[ok], a[ok]] > p[ok, 2] + 0.25
    return M


def render(name, layers, R, sun, k, w, h, px, lift=0.0, ground=None, frame=None):
    """layers of (triangles, colour, is cut, pen) -> picture array of w x h mm with px dots per mm, k = mm per m; ground = level (m) of a white ground:
    the sun then casts shadows on it and on the building; frame = lowest and highest point on the page, m, instead of the parts' own"""
    s = px * k
    S = {False: ([], [], []), True: ([], [], [])}               # solid parts, glass
    solid = []                                                  # what casts a shadow
    for i, parts in enumerate(layers):
        for P, col, black, pen in parts:
            n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
            ln = np.linalg.norm(n, axis=1)
            P, n = P[ln > 1e-9], n[ln > 1e-9] / ln[ln > 1e-9][:, None]
            if ground is not None and pen not in ("glass", "lifted"):          # a part drawn lifted off the building casts no shadow
                solid.append(P)
            front = n @ R[2] > 1e-6
            P, n = (P, n) if black else (P[front], n[front])
            if not len(P):
                continue
            Q = P @ R.T
            Q[:, :, 1] -= i * lift
            Q[:, :, 2] += 0.02 if black else 0
            sh = LIGHT[0] + LIGHT[1] * np.clip(n @ sun, 0, 1) / max(sun[2], .01)
            A, C, F = S[pen == "glass"]
            A.append(Q)
            C.append(np.tile(col, (len(P), 1)) if black else np.clip(col[None] * np.minimum(sh, 1.0)[:, None], 0, 255))
            q = np.round(np.column_stack([n * 20, (P[:, 0] * n).sum(1) * 20])).astype(np.int64)      # same plane = same number
            q = (q * (73856093, 19349663, 83492791, 2654435)).sum(1) % 1073741823 + 1
            F.append(np.full(len(q), 1) if pen == "room" else -q if pen in ("furniture", "timber") else q)
    S = {g: [np.concatenate(x) if x else np.zeros((0, 3, 3)) for x in v] for g, v in S.items()}
    A = np.concatenate([S[False][0], S[True][0]])
    lo, hi = frame or (A.reshape(-1, 3).min(0), A.reshape(-1, 3).max(0))
    need = (hi - lo)[:2] * k
    if need[0] > w or need[1] > h:
        log("FLAG %s needs %.0f x %.0f mm, the box has %d x %d" % (name, need[0], need[1], w, h))
    W, H = int(w * px), int(h * px)
    if ground is not None:
        g, c = 400.0, np.concatenate(solid).reshape(-1, 3).mean(0)
        a = np.array(((-g, -g, 0), (g, -g, 0), (g, g, 0), (-g, g, 0))) + (c[0], c[1], ground)
        S[False] = [np.concatenate(x) for x in zip(S[False], (a[[[0, 1, 2], [0, 2, 3]]] @ R.T, np.full((2, 3), 255.0), np.full(2, 2)))]
    B = {}
    for g, (A_, C_, F_) in S.items():
        P = np.stack([(A_[:, :, 0] - (lo[0] + hi[0]) / 2) * s + W / 2, (hi[1] - A_[:, :, 1]) * s + 2, A_[:, :, 2]], 2)
        Z, I, N = np.full((H, W), -1e9), np.full((H, W, 3), 255.0), np.zeros((H, W), np.int64)
        if len(P):
            draw(P, C_, F_, Z, I, N)
            hole = np.where((Z[1:-1, 1:-1] < -1e8) & (Z[1:-1, 2:] > -1e8) & (Z[1:-1, :-2] > -1e8) & (Z[2:, 1:-1] > -1e8) & (Z[:-2, 1:-1] > -1e8))
            for X in (Z, I, N):                                 # single pixels missed between two triangles
                X[hole[0] + 1, hole[1] + 1] = X[hole[0] + 1, hole[1]]
            if ground is not None and not g:
                I[in_shade(Z, np.concatenate(solid), R, sun, s, (lo[0] + hi[0]) / 2 - W / 2 / s, hi[1] + 2 / s)] *= SHADE
        B[g] = lines(Z, I, N, 1000 / k, px)
    see = B[True][0] > B[False][0]                              # glass: half see-through
    I = B[False][1]
    I[see] = I[see] * 0.5 + B[True][1][see] * 0.5
    return I, lo, hi, len(A)


def main():
    t0 = time.time()
    key, path, out = arg("--building"), arg("--model"), os.path.abspath(arg("--out", "building_axo"))
    os.makedirs(out, exist_ok=True)
    O = SHEET[key]
    lev = O["levels"]
    v = np.array((math.cos(math.radians(O.get("az", -45))), math.sin(math.radians(O.get("az", -45))), 0))      # from the building to the viewer, in plan
    e = math.radians(35.264)
    R = np.array([np.cross((0, 0, 1), v), -math.sin(e) * v + (0, 0, math.cos(e)), math.cos(e) * v + (0, 0, math.sin(e))])
    sun = -v * 0.35 + R[0] * -0.80
    sun = np.array([sun[0], sun[1], math.tan(math.radians(48)) * math.hypot(sun[0], sun[1])])
    sun /= np.linalg.norm(sun)
    L = {n: [] for n in ("Ground floor", "First floor", "Timber structure", "Roof")}   # layer -> (triangles, colour, is cut, pen)
    names = ["Ground floor", "First floor"]
    count = {}
    rooms = load("rooms_%s.json" % key)["rooms"]
    dx, dy = O["shift"]
    area = {i: unary_union([rect_of(q["rect"][0] + dx, q["rect"][1] + dy, q["rect"][2] + dx, q["rect"][3] + dy) for q in rooms if q["floor"] == i]).buffer(0.7) for i in (0, 1)}
    for q in rooms:
        if q["access"] in TONE:
            x0, y0, x1, y1 = q["rect"]
            z = lev[q["floor"]] + 0.02
            a = np.array(((x0 + dx, y0 + dy, z), (x1 + dx, y0 + dy, z), (x1 + dx, y1 + dy, z), (x0 + dx, y1 + dy, z)))
            L[names[q["floor"]]].append((a[[[0, 1, 2], [0, 2, 3]]], fill(TONE[q["access"]]), False, "room"))
    todo, low = sort_parts(path, lev)
    ramp = unary_union([f for _P, c, _k, _l, _lo, hi, f in todo if c == "ROOF" and hi < lev[1] + 0.15]).buffer(1.5)     # sloped plates up to the first floor
    for P, c, k, loose, lo, hi, foot in todo:
        if not loose and not ramp.is_empty and hi < lev[1] + 1.3 and ramp.contains(foot.centroid) and c in ("ROOF", "RAILING", "COLUMN"):
            L["Ground floor"].append((P, fill(k), False, k))        # a ramp stays whole
            count["ramp parts"] = count.get("ramp parts", 0) + 1
            continue
        if c in ("ROOF", "CANOPY"):                                  # the canopies on the deck hang in the roof layer
            L["Roof"].append((P, fill(k), False, k))
            count["roof parts"] = count.get("roof parts", 0) + 1
            continue
        if c in ("COLUMN", "BEAM"):
            L["Timber structure"].append((P, fill(k), False, k))
            count["columns and beams"] = count.get("columns and beams", 0) + 1
            if c == "BEAM":
                continue
        for i, z in enumerate(lev):
            if i and not loose and (c == "COLUMN" and not area[i].contains(foot.centroid) or any(hi < t and q.intersection(foot).area > 0.5 * foot.area for q, t in low)):
                continue                                        # walls and columns of the parts without this floor
            if i and O.get("high") and c in ("WALL", "WINDOW", "DOOR") and not area[1].intersects(foot):
                continue                                        # one storey, but higher than the first floor
            a, b = z - (0.6 if i else 0.4), z + CUT
            if hi <= a + 0.02 or lo >= b:
                continue
            if O.get("stand") and c == "COLUMN" and not area[i].buffer(-0.5).contains(foot.centroid):
                continue                                            # shown whole in their own layer
            if not loose and i and lo < z - 0.62 and hi < z + 0.05:          # a ground floor wall that only reaches the slab
                continue
            Q = clip_z(P, a if lo > a - 0.02 else z, b)
            if i and O.get("high") and c in ("WINDOW", "DOOR") and len(Q):    # panes come as one body: those of the high part with one storey go
                m = Q.mean(1)
                Q = Q[shapely.contains_xy(area[1], m[:, 0], m[:, 1])]
            if i and loose and len(Q):                              # tall things in the parts with one storey
                m = Q.mean(1)
                for q, t in low:
                    x0, y0, x1, y1 = q.bounds
                    m[(m[:, 0] > x0) & (m[:, 0] < x1) & (m[:, 1] > y0) & (m[:, 1] < y1) & (m[:, 2] < t)] = np.nan
                Q = Q[~np.isnan(m[:, 0])]
            if len(Q):
                L[names[i]].append((Q, fill(k), False, k))
            if hi > b and not loose:
                q = cap(P, b)
                if len(q):
                    L[names[i]].append((q, fill("cut") if k != "glass" else GREY, True, "cut"))
                    count["cut faces"] = count.get("cut faces", 0) + 1
    if O.get("stand"):                                              # otherwise the columns would hang in the air
        import bergama_building_systems_v1 as B
        g = unary_union([rect_of(*q["box"]) for q in B.roof_planes(todo)]).buffer(0.3, join_style=2).buffer(-0.3, join_style=2)
        for q in getattr(g, "geoms", [g]):
            m = trimesh.creation.extrude_polygon(Polygon(q.exterior), 0.15)
            L["Timber structure"].append((np.asarray(m.vertices)[m.faces] - (0, 0, 0.16), fill("proposed"), False, "proposed"))
    log("%s: %s, %.0f s" % (os.path.basename(path), ", ".join("%d %s" % (n, k) for k, n in count.items()), time.time() - t0))
    for box, ((w, h), layers) in O["boxes"].items():
        px = float(arg("--px", 3000)) / max(w, h)                   # picture px per mm
        ss = 2
        ends = [np.concatenate([P.reshape(-1, 3) for P, *_ in L[n]]) @ R.T - (0, i * O["lift"], 0) for i, n in enumerate(layers)]
        frame = None
        if "corners" in O:                                          # to the right edge of the box, the names stand in the free part at the left
            lo, hi = np.min([q.min(0) for q in ends], 0), np.max([q.max(0) for q in ends], 0)
            frame = (np.array((hi[0] - (w - 1) / O["k"], lo[1], 0)), hi)
        I, lo, hi, n_tri = render(box, [L[n] for n in layers], R, sun, O["k"], w, h, px * ss, O["lift"], frame=frame)
        if frame:
            s = px * ss * O["k"]
            for c in O["corners"]:                                  # dashes only where the paper is empty: the line runs behind the building
                top, low_ = np.array((*c, lev[1])) @ R.T, np.array((*c, 0.0)) @ R.T - (0, (len(layers) - 1) * O["lift"], 0)
                x = int((top[0] - (lo[0] + hi[0]) / 2) * s + I.shape[1] / 2)
                t = max(2, int(0.2 * px * ss))
                for j in range(int((hi[1] - top[1]) * s), int((hi[1] - low_[1]) * s)):
                    if j / (px * ss) % 2.6 < 1.5:
                        a = I[j, x:x + t]
                        a[(a == 255).all(1)] = INK
            O["names"] = {n: (((q[q[:, 0].argmin()][0] - (lo[0] + hi[0]) / 2) * O["k"] + w / 2), (hi[1] - q[q[:, 0].argmin()][1]) * O["k"]) for n, q in zip(layers, ends)}
        need = (hi - lo)[:2] * O["k"]
        im = Image.fromarray(I.astype(np.uint8)).resize((I.shape[1] // ss, I.shape[0] // ss), Image.BOX)
        fp = os.path.join(out, box + ".png")
        im.save(fp)
        page(box, fp, w, h, layers, lo, hi, O, out)
        log("%s: %.0f x %.0f mm drawn at 1:%.0f, %d triangles, %.0f s" % (box, need[0], need[1], 1000 / O["k"], n_tri, time.time() - t0))
    log("RESULT ok" if not FLAGS else "RESULT %d flags" % len(FLAGS))


BOLD = 1.0                                                          # wider outlines for a diagram that has to be read from afar


def lines(Z, I, N, scale, px):
    """outlines after the pen table: black where a building part ends, grey between two faces and for furniture"""
    col = "1:200" if scale < 350 else "1:500"
    wide = {"far": PEN["proposed"]["mm"][col] if scale < 700 else PEN["edge"]["mm"]["1:1000"], "near": PEN["edge"]["mm"][col], "loose": PEN["furniture"]["mm"][col] if scale < 700 else 0.05}
    M = {k: np.zeros(Z.shape, np.uint8) for k in wide}
    for ax in (0, 1):
        a = (slice(1, None), slice(None)) if ax == 0 else (slice(None), slice(1, None))
        b = (slice(None, -1), slice(None)) if ax == 0 else (slice(None), slice(None, -1))
        jump, other = np.abs(Z[a] - Z[b]), N[a] != N[b]
        front = np.where(Z[a] > Z[b], N[a], N[b])
        M["loose"][a] |= (other & (front < 0) & (jump > 0.03)).astype(np.uint8)
        M["near"][a] |= (other & (front > 0) & (jump <= 0.6) & (jump > 1e-3)).astype(np.uint8)
        M["far"][a] |= (other & (front > 0) & (jump > 0.6)).astype(np.uint8)
    for k, c in (("loose", GREY), ("near", GREY), ("far", RGB(PEN["proposed"]["line"]))):
        d = max(1, int(round(wide[k] * px * (BOLD if k == "far" else 1))))
        I[cv2.dilate(M[k], np.ones((d, d), np.uint8)) > 0] = c
        Z[(cv2.dilate(M[k], np.ones((d, d), np.uint8)) > 0) & (Z < -1e8)] = -1e8
    return Z, I


def page(name, fp, w, h, layers, lo, hi, O, out):
    import pymupdf as fitz
    MM = 72 / 25.4
    d = fitz.open()
    p = d.new_page(width=w * MM, height=h * MM)
    p.insert_image(p.rect, filename=fp)
    font = next(q for q in (r"C:\Windows\Fonts\arialbd.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf") if os.path.isfile(q))
    size = T["drawing_label"] / 0.716 * MM
    for i, s in enumerate(layers):
        x, y = 0, (i + 1) * O["lift"] * O["k"] - 3
        if "names" in O:                                            # beside the left end of its layer
            x, y = O["names"][s]
            x, y = max(0, x - 8 - fitz.Font(fontfile=font).text_length(O.get("say", {}).get(s, s), size) / MM), y + 1.2
        elif O.get("az") == -135:                                   # the free corner is at the lower right
            x = w - fitz.Font(fontfile=font).text_length(s, size) / MM - 0.5
        p.insert_text((x * MM, y * MM), O.get("say", {}).get(s, s), fontsize=T["drawing_label"] / 0.716 * MM, fontname="FB", fontfile=font, color=tuple(INK / 255))
    d.save(os.path.join(out, name + ".pdf"), garbage=4, deflate=True)


if __name__ == "__main__":
    main()
