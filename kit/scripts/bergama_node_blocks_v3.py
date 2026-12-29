# -*- coding: utf-8 -*-
"""bergama_node_blocks_v3.py (29 Dec 2026; v3 after Aras's pins on the nodes sheet: every monument stands on its outline in the masterplan, no precinct wall across the street,
the yard of the Kızıl Avlu has its wall on the masterplan's yard edge, Tabaklar Hamamı is an open ruin on level ground; 24 Dec 2026; v2 after Aras's pins: tree crowns with leaves that keep clear of every building, canopies panel by panel,
heritage buildings with their facades in the masterplan red, Turkish names, N6 as one building on the spot of the drawn laboratory): the six place blocks N1 to N6 of the concept sheet A0-2, cut out of the MASTERPLAN and the survey.
It replaces the blocks "The six nodes" of Panel III (sheet 2, Grasshopper page_spine v2.54): same idea, now with the present masterplan and
buildings and in the board pens. Runs without Archicad and Rhino, so a new masterplan only needs one new run.
  python bergama_node_blocks_v3.py --svg <recoloured masterplan.svg> --basemap basemap_layers.json --models DIR --out DIR [--only N1,N4] [--png]
--models holds hub.glb, begum.glb, n6.glb (render models of the three buildings).
What is what: ground = node_ground_v1.npz (survey levels); stream, lawns, paths, decks, canopies, trees = shapes of the masterplan; houses = the existing
buildings drawn in the masterplan, 3 m a storey (storeys = numbers written in the survey, one where there is none); new buildings = their models;
heritage = the shapes of the site files (bergama_heritage_mesh_v1); canopies = the module rule and part sizes of the build script v2.20db on the masterplan's outlines. Heights without a source are drawing choices and are logged.
Works when every place writes its PDF (125.2 x 111 mm, the box without its title) and the log has no FLAG. Needs numpy, scipy, shapely, trimesh, numba, pymupdf."""
import ast, glob, io, json, math, os, sys
import numpy as np
import trimesh
from lxml import etree
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.interpolate import LinearNDInterpolator
from scipy.spatial import cKDTree
from shapely.geometry import MultiPoint, Point, Polygon, box
from shapely.ops import unary_union

import bergama_heritage_mesh_v1 as HM
import bergama_node_axo_v1 as N
import bergama_section_zones_v1 as Z

arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
SIZE, GRID, FINE, PX, DEPTH = float(arg("--size", 170)), 0.5, 0.1, 2200, 4.0           # block side m, ground mesh m, colour raster m, picture px, m of ground under the lowest point
STOREY, WATER = 3.0, 0.25                                            # m: storey of a house, water over the bed (drawing choices)
FILL = dict(N.FILL)
RED, DARK = N.RGB(N.PEN["heritage"]["fill"][0]), N.RGB(N.PEN["heritage"]["line"])
FILL.update(h_wall=RED, h_open=DARK, h_trim=tuple(int(.72 * a + .28 * b) for a, b in zip(RED, DARK)), h_roof=tuple(int(.80 * a + 51) for a in RED),
            steel=N.RGB(N.PEN["edge"]["line"]), panel=(255, 255, 255), slat=FILL["timber"], leaf=FILL["tree"])
SKIN = {"glass": "h_open", "metal": "h_open", "timber": "h_open", "brick": "h_trim", "trim": "h_trim", "wedge": "h_trim", "stone_d": "h_trim", "tile": "h_roof", "dome": "h_roof"}
# heritage: name on the drawing, floor level (None = from the ground at its walls), metres over the floor for the name
HER = {"ULU": ("Ulu Cami", None, 14), "K4": ("Ulucami Köprüsü", None, 0), "TAB": ("Tabaklar Hamamı", None, 8), "K3": ("Tabak Köprüsü", None, 0),
       "HHH": ("Hacı Hekim Hamamı", None, 11), "KIZ": ("Kızıl Avlu", 66.80, 20)}
EXU, EYU = Z.M[:, 0] / np.hypot(*Z.M[:, 0]), Z.M[:, 1] / np.hypot(*Z.M[:, 1])          # masterplan right, masterplan down; the viewer stands beyond the lower right corner
# centre of the block (masterplan units), names at things (words, masterplan units, metres over the ground)
NODES = {"N1": ((480, 590), [("Connection Hub", (470, 473), 12)]),
         "N2": ((1190, 745), []),
         "N3": ((1540, 680), []),
         "N4": ((2290, 690), []),
         "N5": ((3650, 870), [("Community Production Center", (3659, 833), 9)]),
         "N6": ((4600, 555), [("Research + Education Centre", (4600, 505), 11)])}
# file, place on the site (MB_TABLE of the site model script), turn, offset of the render model (as in bergama_river_link_v1)
MODEL = {"N1": ("hub", (29695.203, 32668.687), 310.094, (14, 1)), "N5": ("begum", (30523.937, 31516.079), 321.588, (54, -77)), "N6": ("n6", (30887.153, 31207.937), 325.1244, (0, 0))}      # N6: zone plan v27, model v122 moved to building metres; its place is a proposal
LOW = 5.0                                                            # m, monuments without a model (no source)
LOG = []


def log(s):
    LOG.append(s)
    print(s, flush=True)


S = lambda p: np.asarray(p, float)[..., :2] @ Z.M.T + Z.E0            # masterplan units -> survey m
INV = np.linalg.inv(Z.M)


def survey_points():
    """ground points and storey numbers, prepared by bergama_node_ground_v1.py"""
    d = np.load(os.path.join(Z.KDATA, "node_ground_v1.npz"))
    return d["points"], d["storeys"]


class Block:
    """raster of the block: x to the right of the masterplan, y down the masterplan, both in m from the centre"""
    def __init__(s, c):
        s.c = S(c)
        s.n = int(SIZE / FINE)
        g = (np.arange(s.n) + .5) * FINE - SIZE / 2
        s.X, s.Y = np.meshgrid(g, g)
        s.poly = box(-SIZE / 2, -SIZE / 2, SIZE / 2, SIZE / 2)

    def local(s, p):
        q = np.asarray(p, float)[..., :2] - s.c
        return np.stack([q @ EXU, q @ EYU], -1)

    def shapes(s, gs):
        """masterplan shapes -> clipped, in block m"""
        out = []
        for g in gs:
            for q in getattr(g, "geoms", [g]):
                if q.geom_type == "Polygon" and not q.is_empty:
                    q = Polygon(s.local(S(np.array(q.exterior.coords))), [s.local(S(np.array(r.coords))) for r in q.interiors])
                    if q.intersects(s.poly):
                        q = q.buffer(0).intersection(s.poly)
                        out += [v for v in getattr(q, "geoms", [q]) if v.geom_type == "Polygon" and v.area > .05]
        return out

    def mask(s, gs):
        im = Image.new("L", (s.n, s.n))
        for q in gs:
            one = Image.new("L", (s.n, s.n)) if q.interiors else im
            d = ImageDraw.Draw(one)
            d.polygon([tuple(v) for v in (np.array(q.exterior.coords) + SIZE / 2) / FINE], fill=1)
            for r in q.interiors:
                d.polygon([tuple(v) for v in (np.array(r.coords) + SIZE / 2) / FINE], fill=0)
            if one is not im:
                im = Image.fromarray(np.maximum(np.asarray(im), np.asarray(one)))
        return np.asarray(im) > 0

    def units(s, X, Y):
        """block m -> masterplan units"""
        p = s.c + X[..., None] * EXU + Y[..., None] * EYU
        return (p - Z.E0) @ INV.T


def tan(root, layer):
    """the timber pieces of a masterplan picture: (mask, units per px, corner)"""
    out = []
    Image.MAX_IMAGE_PIXELS = None
    for g in root.iter():
        if isinstance(g.tag, str) and g.get("id") == layer:
            for e in g.iter():
                if isinstance(e.tag, str) and etree.QName(e).localname == "image":
                    im = Image.open(io.BytesIO(Z.base64.b64decode(e.get(Z.XL).split(",", 1)[1]))).convert("RGBA")
                    m = Z.matrix(e)
                    d = max(1, int(.3 / (m[0, 0] * float(e.get("width")) / im.width)))
                    im = im.resize((im.width // d, im.height // d), Image.BOX)
                    k = m[0, 0] * float(e.get("width")) / im.width
                    a = np.asarray(im).astype(int)
                    out.append((((a[..., 0] - a[..., 2] > 22) & (a[..., 3] > 128)).astype(np.float32), k, m[:2, 2]))
    return out


def prism(q, z0, z1):
    """closed body over an outline, (n, 3, 3)"""
    try:
        m = trimesh.creation.extrude_polygon(q, max(.05, z1 - z0))
    except Exception:
        return None
    return (m.vertices + (0, 0, z0))[m.faces]


def rod(a, b, r, n=6):
    """round bar between two points"""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / max(1e-9, np.linalg.norm(b - a))
    u = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(d, u)
    t = np.arange(n) * 2 * math.pi / n
    c = r * (np.cos(t)[:, None] * u + np.sin(t)[:, None] * v)
    p, q = a + c, b + c
    p1, q1 = np.roll(p, -1, 0), np.roll(q, -1, 0)
    return np.concatenate([np.stack([p, p1, q1], 1), np.stack([p, q1, q], 1)])


def bar(a, b, w, h):
    """square beam under the line a-b"""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a)[:2]
    n = np.array([-d[1], d[0], 0]) / max(1e-9, np.hypot(*d)) * w / 2
    dn = np.array([0, 0, -h])
    c = [a - n, a + n, a + n + dn, a - n + dn], [b - n, b + n, b + n + dn, b - n + dn]
    out = []
    for i in range(4):
        k = (i + 1) % 4
        out += [(c[0][i], c[0][k], c[1][k]), (c[0][i], c[1][k], c[1][i])]
    return np.array(out)


def rule():
    """the module rule of the canopies, taken out of the newest build script (never a second copy)"""
    fp = sorted(f for f in os.listdir(os.path.dirname(os.path.abspath(__file__))) if f.startswith("bergama_acbuild_v2_20"))[-1]
    g = {"math": math, "_geos_retry_install": lambda: None}
    for n in ast.parse(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), fp), encoding="utf-8").read()).body:
        fn = isinstance(n, ast.FunctionDef) and n.name in ("_can_modules_sq", "_slats_dir", "_shp", "area")
        if fn or (isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id.startswith("CAN_") for t in n.targets)):
            try:
                exec(compile(ast.Module([n], []), fp, "exec"), g)
            except NameError:                                          # a constant made of others: not used here
                pass
    return fp, g


def real_canopies():
    """the canopies as they stand in the Archicad model (canopies_db_shapes_*.json of the canopy work): {number: [(triangles, material)]}, survey m"""
    out, skin = {}, {"glass": "glass", "white": "panel", "timber": "slat"}
    for fp in sorted(glob.glob(os.path.join(arg("--canopies", ""), "canopies_db_shapes_*.json"))):
        d = json.load(open(fp, encoding="utf-8"))
        for e in d["elements"]:
            if e["t"] != "plate":                                      # foot plates lie under the paving
                v = np.array(e["v"]) + (*d["origin_survey"], 0)
                t = [(f[0], f[i], f[i + 1]) for f in e["p"] for i in range(1, len(f) - 1)]
                out.setdefault(e["c"], []).append((v[np.array(t)], next((k for w, k in skin.items() if w in e["m"]), "steel"), e["t"] == "tree"))
    return out


def canopy(q, g, zat):
    """one canopy outline (block m) -> its parts: steel tree columns, frame, glass, white panels, slats"""
    out = []
    ring = lambda q: [tuple(v) for v in np.array(q.exterior.coords)[:-1]]
    specs = g["_can_modules_sq"]([(ring(q), [])], [])
    for sp in specs:
        V, low = np.array(sp["V"]), sp["low"]
        gz = np.array([zat(p) for p in V])
        zr = np.full(len(V), 0.0)
        # the rim follows the ground, at most 8 degrees steep: highest ground nearby minus the slope
        d = np.hypot(V[:, None, 0] - V[None, :, 0], V[:, None, 1] - V[None, :, 1])
        zr = (gz[None] - .14 * d).max(1) + g["CAN_SQ_EDGE_M"]
        for k in range(len(V)):
            if low[k]:
                zr[k] += .2
        P3 = np.c_[V, zr]
        seen = set()
        for t, kind, od in zip(sp["tris"], sp["ptype"], sp["odir"]):
            T_ = P3[list(t)]
            if kind != "sliced":
                out.append((np.array([T_, T_ - (0, 0, .06)]), "glass" if kind == "glazed" else "panel"))
            else:
                u = np.array(sp["u"])
                v = u if od == "v" else np.array([-u[1], u[0]])
                for a, b, za, zb in g["_slats_dir"]([tuple(p) for p in T_[:, :2]], list(T_[:, 2]), tuple(v), g["CAN_TREE_SLAT_SP"] / 2):
                    out.append((bar((*a, za), (*b, zb), .07, .15), "slat"))
            for i in range(3):
                e = tuple(sorted((t[i], t[(i + 1) % 3])))
                if e not in seen:
                    seen.add(e)
                    out.append((bar(P3[e[0]] - (0, 0, .06), P3[e[1]] - (0, 0, .06), .12, g["CAN_SQ_FR_H"]), "steel"))
        feet = [(V[k], [p for p in range(len(V)) if not low[p] and np.hypot(*(V[p] - V[k])) < sp["s"] * .75]) for k in range(len(V)) if low[k]] + [(np.array(c), list(n)) for c, n in sp["dsup"]]
        for c, near in feet:
            z0 = zat(c)
            top = min([zr[p] for p in near] or [z0 + 4]) - g["CAN_TREE_RISE_M"]
            out.append((rod((*c, z0), (*c, top), .11, 8), "steel"))
            for p in near:
                m = c + (V[p] - c) * .72
                out.append((rod((*c, top - .1), (*m, zr[p] - .25), .06, 5), "steel"))
    return out


def tree(x, y, z, h, w, rng):
    """trunk, branches and a crown of leaf clusters; the lit side and the top are lighter -> [(triangles, pen, shade)]"""
    out, low = [], w < 3.2
    c0 = z + (.18 if low else .30) * h
    if not low:
        out.append((rod((x, y, z - .3), (x, y, z + .55 * h), max(.12, .018 * h), 7), "trunk", None))
    ry = (z + h - c0) / 2
    cz = c0 + ry
    lobes = [((x, y, cz), w * .30, ry * .62)]
    n = 5 if low else 9
    for i in range(n):
        a = 2.4 * i + rng.uniform(-.4, .4)
        t = -0.45 + 1.25 * (i + .5) / n
        r = w * .5 * math.sqrt(max(.05, 1 - min(1, abs(t)) ** 2)) * rng.uniform(.52, .66)
        lobes.append(((x + r * math.cos(a), y + r * math.sin(a), cz + ry * t * .8), w * rng.uniform(.17, .23), ry * rng.uniform(.30, .40)))
        if not low:
            out.append((rod((x, y, z + .40 * h), (x + .8 * r * math.cos(a), y + .8 * r * math.sin(a), cz + ry * t * .5), max(.05, .006 * h), 4), "trunk", None))
    sun = np.array([-.35, .55, .62]) / np.linalg.norm((-.35, .55, .62))
    size = float(np.clip(.045 * w, .20, .42))
    for (cx, cy, cz_), a, b in lobes:
        m = int(np.clip(9.0 * (a * a + a * b) / (size * size), 60, 700))
        d = rng.normal(size=(m, 3))
        d /= np.linalg.norm(d, axis=1)[:, None]
        p = np.array((cx, cy, cz_)) + d * (a, a, b) * rng.uniform(.80, 1.04, (m, 1))
        r = np.hypot(p[:, 0] - x, p[:, 1] - y)                             # never wider than the crown of the plan
        k = np.minimum(1, .5 * w / np.maximum(r, 1e-6))
        p[:, 0], p[:, 1] = x + (p[:, 0] - x) * k, y + (p[:, 1] - y) * k
        nn = d + rng.normal(scale=.45, size=(m, 3))
        nn /= np.linalg.norm(nn, axis=1)[:, None]
        u = np.cross(nn, rng.normal(size=(m, 3)))
        u /= np.linalg.norm(u, axis=1)[:, None]
        v = np.cross(nn, u)
        s = (size * rng.uniform(.7, 1.3, m))[:, None]
        A, B, C, D = p - u * s, p - v * s * .6, p + u * s, p + v * s * .6
        sh = .60 + .34 * np.clip(d @ sun, 0, 1) + .22 * np.clip((p[:, 2] - c0) / (2 * ry), 0, 1) + rng.uniform(-.06, .06, m)
        out.append((np.concatenate([np.stack([A, B, C], 1), np.stack([A, C, D], 1)]), "leaf", np.tile(sh, 2)))
    return out


def reeds(p, zat, rng):
    """a tuft of blades at every reed of the masterplan"""
    t, sh = [], []
    for q in p:
        z = zat(q)
        for _ in range(5):
            a, l, h = rng.uniform(0, 6.28), rng.uniform(.1, .45), rng.uniform(.8, 1.7)
            x, y = q[0] + rng.normal(scale=.35), q[1] + rng.normal(scale=.35)
            t.append(((x - .06 * math.sin(a), y + .06 * math.cos(a), z - .1), (x + .06 * math.sin(a), y - .06 * math.cos(a), z - .1), (x + l * math.cos(a), y + l * math.sin(a), z + h)))
            sh.append(rng.uniform(.78, 1.04))
    return np.array(t), np.array(sh)


def block(name, L, P, T, out):
    (cu, tags), b = NODES[name], None
    cu, tags = tuple(np.array(cu) + Z.SHIFT), [(t, tuple(np.array(q) + Z.SHIFT), h) for t, q, h in tags]
    b = Block(cu)
    loc = b.local(P)
    near = (np.abs(loc) < SIZE / 2 + 60).all(1)
    ng = int(SIZE / GRID) + 1
    g = np.linspace(-SIZE / 2, SIZE / 2, ng)
    GX, GY = np.meshgrid(g, g)
    zg = LinearNDInterpolator(loc[near], P[near, 2])(GX, GY)
    if np.isnan(zg).any():
        zg = np.where(np.isnan(zg), P[near, 2][cKDTree(loc[near]).query(np.c_[GX.ravel(), GY.ravel()])[1]].reshape(zg.shape), zg)
    zg = nd.gaussian_filter(nd.median_filter(zg, 9), 5)
    her = {}
    for k, parts in T["her"].items():
        parts = [(np.concatenate([b.local(t[:, :, :2]), t[:, :, 2:]], 2), s) for t, s in parts]
        n_all = sum(len(t) for t, _ in parts)
        parts = [(t[(np.abs(t[:, :, :2]) < SIZE / 2 - .2).all((1, 2))], s) for t, s in parts]
        if sum(len(t) for t, _ in parts) < .7 * n_all:                 # mostly outside: no pieces of a building at the edge
            continue
        parts = [(t, s) for t, s in parts if len(t)]
        if sum(len(t) for t, _ in parts) > 200:
            her[k] = parts
    foot, level = {}, {}
    for k, parts in her.items():
        im = np.zeros((int(SIZE), int(SIZE)), bool)                    # 1 m raster of what it covers
        q = np.concatenate([t[:, i, :2] * (1 - s) + t[:, (i + 1) % 3, :2] * s for t, _ in parts for i in range(3) for s in (0, .25, .5, .75)])
        im[tuple((q + SIZE / 2).astype(int).clip(0, int(SIZE) - 1).T[::-1])] = True
        foot[k] = nd.binary_fill_holes(nd.binary_closing(np.pad(im, 3), iterations=2)[3:-3, 3:-3] | im)
    old = {k: v for k, v in L.items()}
    old["bridge"] = [q for q in L["bridge"] if not any(k in her and np.hypot(*(b.local(S(q.centroid.coords[0])) - np.argwhere(foot[k]).mean(0)[::-1] + SIZE / 2)) < 25 for k in ("K3", "K4"))]
    grid = lambda m: m[np.clip(((GY + SIZE / 2) / FINE).astype(int), 0, b.n - 1), np.clip(((GX + SIZE / 2) / FINE).astype(int), 0, b.n - 1)]
    for k in her:                                                      # a monument stands on level ground; the bank rises to it
        if k not in ("KIZ", "TAB", "ULU"):
            continue
        fp = Polygon(b.local(np.array(T["yard"].exterior.coords))) if k == "KIZ" else MultiPoint(np.concatenate([t.reshape(-1, 3) for t, _ in her[k]])[:, :2]).convex_hull if k == "TAB" else None
        if fp is None:
            continue
        m = grid(b.mask([fp.buffer(1.5)]))
        lev = HER[k][1] or float(np.percentile(zg[m], 65))
        w_ = np.clip(1 - nd.distance_transform_edt(~m) * GRID / (18 if k == "KIZ" else 14), 0, 1); w_ = w_ * w_ * (3 - 2 * w_)
        zg = lev * w_ + zg * (1 - w_)
        level[k] = lev
    M = {k: b.shapes(v) for k, v in old.items() if k not in ("houses", "monument", "canopy", "ours", "reed")}
    # one colour per 10 cm of ground, later ones lie on top
    ras = np.zeros((b.n, b.n, 3), np.uint8) + np.uint8(FILL["land"])
    put = lambda m, k: ras.__setitem__(m, np.uint8(FILL[k]))
    for k, pen in (("road", "road"), ("paving", "paving"), ("lawn", "lawn"), ("park", "land"), ("court", "paving"), ("plots", "tree"), ("bike", "bike")):
        put(b.mask(M[k]), pen)
    wet = b.mask(M["water"])
    put(wet, "water")
    U = b.units(b.X, b.Y)
    for m, k, o in T["tan"]:
        i, j = (U[..., 0] - o[0]) / k, (U[..., 1] - o[1]) / k
        put((i > 0) & (j > 0) & (i < m.shape[1]) & (j < m.shape[0]) & (nd.map_coordinates(m, [j, i], order=1, mode="constant") > .5), "deck")
    put(b.mask(M["steps"]), "deck")
    put(b.mask(M["bridge"]), "existing")
    # the stream: level = lowest ground within 12 m, smoothed, so the bank edge of the masterplan is cut into the ground
    wg = wet[np.clip(((GY + SIZE / 2) / FINE).astype(int), 0, b.n - 1), np.clip(((GX + SIZE / 2) / FINE).astype(int), 0, b.n - 1)]
    bed = nd.gaussian_filter(nd.minimum_filter(zg, int(12 / GRID)), 16) + WATER
    span = b.mask(M["bridge"])[np.clip(((GY + SIZE / 2) / FINE).astype(int), 0, b.n - 1), np.clip(((GX + SIZE / 2) / FINE).astype(int), 0, b.n - 1)]
    at = lambda m: nd.map_coordinates(m, [(GY + SIZE / 2) / FINE, (GX + SIZE / 2) / FINE], order=1, mode="nearest")
    far = (nd.distance_transform_edt(~wet[::2, ::2]) - nd.distance_transform_edt(wet[::2, ::2])).astype(np.float32) * 2 * FINE        # m from the bank line, minus = in the water
    far = nd.gaussian_filter(far, 4)
    s_ = np.clip(nd.map_coordinates(far, [(GY + SIZE / 2) / FINE / 2, (GX + SIZE / 2) / FINE / 2], order=1, mode="nearest") / 1.8 + .5, 0, 1)      # the bank rises over 1.8 m
    dry = np.maximum(zg, bed + .1)
    z = np.minimum(zg, bed) * (1 - s_) + dry * s_
    if span.any():                                                 # a bridge deck runs from bank to bank
        lab, k = nd.label(span)
        for i in range(1, k + 1):
            m = lab == i
            z[m] = max(np.percentile(zg[nd.binary_dilation(m, iterations=6) & ~wg], 60) if (nd.binary_dilation(m, iterations=6) & ~wg).any() else 0, (bed[m] + 1.5).max())
    zat = lambda q: float(nd.map_coordinates(z, [[(q[1] + SIZE / 2) / GRID], [(q[0] + SIZE / 2) / GRID]], order=1, mode="nearest")[0])
    idx = np.arange(ng * ng).reshape(ng, ng)
    V = np.c_[GX.ravel(), GY.ravel(), z.ravel()]
    a_, b_, c_, d_ = idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel()
    ground = V[np.concatenate([np.c_[a_, b_, c_], np.c_[a_, c_, d_]])]
    soup = [(ground, "ground")]
    base = float(z.min()) - DEPTH
    # houses the masterplan keeps, outline and storeys from the survey
    ours = unary_union(b.shapes(L["ours"])).buffer(.5)
    n_h = 0
    at1 = lambda im, q: im[min(max(int(q[1] + SIZE / 2), 0), int(SIZE) - 1), min(max(int(q[0] + SIZE / 2), 0), int(SIZE) - 1)]
    cover = lambda q: max([np.mean([at1(m, p) for v in getattr(q, "geoms", [q]) for p in list(v.exterior.coords) + [v.representative_point().coords[0]]]) for m in foot.values()] or [0])
    wide = {k: nd.binary_dilation(m, iterations=12) for k, m in foot.items()}
    mons = [q for q in b.shapes(L["monument"]) if q.area > 40 and not any(at1(m, q.representative_point().coords[0]) for m in wide.values())]
    mon = unary_union(mons).buffer(.5)
    FL = b.local(T["storeys"])
    for u in [w for v in L["houses"] for w in getattr(v, "geoms", [v])]:
        c0 = b.local(S(np.array(u.centroid.coords[0])))
        if np.abs(c0).max() > SIZE / 2 + 30:
            continue
        q = Polygon(b.local(S(np.array(u.exterior.coords)))).buffer(0)
        if q.is_empty or q.area < 6 or not q.intersects(b.poly) or q.intersection(ours).area > .3 * q.area or q.intersection(mon).area > .5 * q.area or cover(q) > .3:
            continue
        near_f = [T["storeys"][i, 2] for i in np.where(np.abs(FL - c0).max(1) < 25)[0] if q.contains(Point(FL[i]))]
        f = float(np.median(near_f)) if near_f else 1.0
        q = q.intersection(b.poly)
        for v in getattr(q, "geoms", [q]):
            if v.geom_type == "Polygon" and v.area > 4:
                e = [zat(p) for p in np.array(v.exterior.coords)]
                t = prism(v, min(e), float(np.mean(e)) + STOREY * max(1, f))
                if t is not None:
                    soup.append((t, "existing"))
                    n_h += 1
    big = []
    for q in sorted(mons, key=lambda v: -v.area):                      # the plan draws outlines twice (line and fill)
        if not any(q.intersection(v).area > .6 * q.area for v in big):
            big.append(q)
    for q in big:
        h = LOW
        e = [zat(p) for p in np.array(q.exterior.coords)]
        t = prism(q, min(e), float(np.mean(e)) + h)
        if t is not None:
            soup.append((t, "h_wall"))
    for k, parts in her.items():
        nm, z0, up = HER[k]
        q = np.argwhere(foot[k])[:, ::-1] + .5 - SIZE / 2
        e = np.array([zat(p) for p in q])
        lo_ = min(t[:, :, 2].min() for t, _ in parts)
        if k in level:
            z0 = level[k]
        if z0 is None:
            z0 = np.percentile(e, 95) if k in ("K3", "K4") else max(np.percentile(e, 3) - lo_ - .3, np.percentile(e, 45))
        soup += [(t + (0, 0, z0), SKIN.get(s, "h_wall")) for t, s in parts]
        top = max(parts, key=lambda v: len(v[0]))[0][:, :, :2].reshape(-1, 2).mean(0) if k != "KIZ" else b.local(np.concatenate([t.reshape(-1, 3) for t, s in T["hall"]])[:, :2]).mean(0)
        tags = tags + [(nm, tuple(top), z0 + up)]
        log("%s: %s floor at %.1f m, ground at it %.1f to %.1f m" % (name, nm, z0, e.min(), e.max()))
    # canopies: module by module on the outlines of the plan
    roof = []
    for q in b.shapes([unary_union([v.buffer(.3) for v in L["canopy"]]).buffer(-.3)]):
        if q.area > 8:
            roof.append(q)
            use = canopy(q, T["rule"], zat)
            for c, parts in T["real"].items():                         # the model's own canopy, where it stands on the outline of the plan
                p = b.local(np.concatenate([t.reshape(-1, 3) for t, k, f_ in parts if k != "steel"])[:, :2])
                high = np.median([np.ptp(t[:, :, 2]) for t, k, f_ in parts if f_])
                if MultiPoint(p).convex_hull.intersection(q).area > .5 * q.area and (np.abs(p).max() > SIZE / 2 or high > 8):
                    log("%s: canopy %d of the model %s, drawn by the module rule" % (name, c, "is cut by the edge" if high <= 8 else "stands on %.1f m columns" % high))
                elif MultiPoint(p).convex_hull.intersection(q).area > .5 * q.area:
                    p = [(np.concatenate([b.local(t.reshape(-1, 3)[:, :2]), t.reshape(-1, 3)[:, 2:]], 1).reshape(-1, 3, 3), k, f_) for t, k, f_ in parts]
                    feet = [t.reshape(-1, 3)[t.reshape(-1, 3)[:, 2].argmin()] for t, k, f_ in p if f_]
                    feet = [v for v in feet if v[2] >= np.median([w[2] for w in feet])]                    # those on the bank; columns in the river run down to the bed
                    dz = np.median([zat(v[:2]) - v[2] for v in feet])
                    p = [(t[(np.abs(t[:, :, :2]) < SIZE / 2).all((1, 2))], k) for t, k, f_ in p]
                    use = [(t + (0, 0, dz), k) for t, k in p if len(t)]
                    log("%s: canopy %d of the model used, moved %.2f m in height onto this ground" % (name, c, dz))
                    break
            soup += use
    # the new building: its own model
    if name in MODEL:
        key, o, rot, off = MODEL[name]
        r = math.radians(rot)
        R2 = np.array([[math.cos(r), -math.sin(r)], [math.sin(r), math.cos(r)]])
        body = []
        for n, part in trimesh.load(os.path.join(arg("--models"), key + ".glb"), process=False).geometry.items():
            if n.startswith(("SITE", "FURN", "OBJECT")):
                continue
            t = np.asarray(part.vertices)[part.faces][:, :, [0, 2, 1]] * (1, -1, 1)
            w = "timber" if "wood" in n.lower() or "timber" in n.lower() or "ah\u015fap" in n.lower() or "ahsap" in n.lower() else "glass" if "glass" in n.lower() or "cam" in n.lower().split("_") else "proposed"
            body.append((np.concatenate([b.local((t[:, :, :2] + off) @ R2.T + o), t[:, :, 2:]], 2), "timber" if w == "timber" else w))
        lo = np.concatenate([q.reshape(-1, 3) for q, _ in body])
        foot = lo[lo[:, 2] < np.percentile(lo[:, 2], 2) + 4]
        z0 = np.median([zat(p) for p in foot[:: max(1, len(foot) // 400), :2]])
        log("%s: model %s stands at %.1f m, ground around it %.1f to %.1f m" % (name, key, z0, *np.percentile([zat(p) for p in foot[:: max(1, len(foot) // 400), :2]], (5, 95))))
        ins = lambda t: t[(np.abs(t[:, :, :2]) < SIZE / 2).all((1, 2))]
        soup += [(ins(q) + (0, 0, z0), k) for q, k in body]
    # trees: crowns of the plan
    al, k, o = T["crowns"]
    q = 4.0
    m = int(SIZE * q)
    gg = (np.arange(m) + .5) / q - SIZE / 2
    XX, YY = np.meshgrid(gg, gg)
    UU = b.units(XX, YY)
    st = nd.map_coordinates(al, [(UU[..., 1] - o[1]) / k, (UU[..., 0] - o[0]) / k], order=1, mode="constant")
    dt = nd.distance_transform_edt(np.pad(nd.gaussian_filter(st.astype(float), 1.0) > 88, 1))[1:-1, 1:-1]
    lab, c = nd.label((dt == nd.maximum_filter(dt, size=11)) & (dt > 4))
    cr = sorted([(x / q - SIZE / 2, y / q - SIZE / 2, 2 * dt[int(y), int(x)] / q) for y, x in nd.center_of_mass(lab > 0, lab, range(1, c + 1))], key=lambda v: -v[2])
    keep = []
    for v in cr:
        if all(np.hypot(v[0] - w[0], v[1] - w[1]) > .4 * max(v[2], w[2]) for w in keep) and max(abs(v[0]), abs(v[1])) < SIZE / 2 - v[2] / 2:
            keep.append(v)
    # a crown keeps clear of every building and canopy: smaller where it is tight, left out where the trunk would stand in one
    full = np.zeros((ng, ng), bool)
    q_ = [v for v, *k_ in soup if k_[0] in ("timber", "proposed", "existing", "panel", "steel", "slat", "h_wall", "h_roof", "h_trim") and v is not None and len(v)]
    q_ = np.concatenate([np.concatenate([v[:, i, :2] * (1 - s) + v[:, (i + 1) % 3, :2] * s for i in range(3) for s in (0, .2, .4, .6, .8)]) for v in q_]) if q_ else np.zeros((0, 2))
    ij = ((q_ + SIZE / 2) / GRID).round().astype(int).clip(0, ng - 1)
    full[ij[:, 1], ij[:, 0]] = True
    full = nd.binary_fill_holes(nd.binary_closing(np.pad(full, 5), iterations=4)[5:-5, 5:-5] | full)
    free = nd.distance_transform_edt(~full) * GRID
    rng, n_out, n_small, kept = np.random.default_rng(7), 0, 0, []
    for x, y, w in keep:
        i_, j_ = min(ng - 1, int(round((y + SIZE / 2) / GRID))), min(ng - 1, int(round((x + SIZE / 2) / GRID)))
        r = free[i_, j_] - .3
        if r < min(1.1, w / 2) or wg[i_, j_]:
            n_out += 1
            continue
        n_small += 2 * r < w
        w = min(w, 2 * r)
        kept.append((x, y, w))
        soup += tree(x, y, zat((x, y)), max(1.6 if w < 3.2 else 4.0, 1.15 * w), w, rng)
    log("%s: crowns %d drawn, %d of them made smaller beside a building, %d left out (trunk in a building or in the water)" % (name, len(kept), n_small, n_out))
    keep = kept
    rp_ = b.local(T["reed"])
    rp_ = rp_[(np.abs(rp_) < SIZE / 2 - .5).all(1)]
    if len(rp_):
        soup.append((lambda v: (v[0], "reed", v[1]))(reeds(rp_[rng.permutation(len(rp_))[:2600]], zat, rng)))
    # the two cut sides towards the viewer
    cut = []
    for side in (0, 1):
        line = z[-1, :] if side else z[:, -1]
        wl = (wg & ~span)[-1, :] if side else (wg & ~span)[:, -1]
        for i in range(ng - 1):
            p, r = ((g[i], g[-1]), (g[i + 1], g[-1])) if side else ((g[-1], g[i]), (g[-1], g[i + 1]))
            for lo_, h0, h1 in ((base, line[i], line[i + 1]),):
                w_ = wl[i] and wl[i + 1]
                if w_:
                    cut.append((p, r, h0 - .9, h1 - .9, h0, h1, "water_side"))
                    h0, h1 = h0 - .9, h1 - .9
                cut.append((p, r, base, base, h0, h1, "cut"))
    for p, r, l0, l1, h0, h1, k in cut:
        p, r = [tuple(v + .06 * (abs(v - g[-1]) < 1e-9) for v in q) for q in (p, r)]        # a hand in front of house walls that end on the cut
        soup.append((np.array([((*p, l0), (*r, l1), (*r, h1)), ((*p, l0), (*r, h1), (*p, h0))]), k))
    # picture: parallel view from 35.264 degrees over the lower right corner of the masterplan
    v = np.array([1, 1, 0]) / math.sqrt(2)
    e = math.radians(35.264)
    R = np.array([(1 / math.sqrt(2), -1 / math.sqrt(2), 0), (*(-math.sin(e) * v[:2]), math.cos(e)), (*(math.cos(e) * v[:2]), math.sin(e))])      # right, up, to the viewer (x right, y down: mirrored system)
    sun = np.array([-.35, .55, .62])
    sun /= np.linalg.norm(sun)
    A, C = [], []
    for t, k, *given in soup:
        if t is None or not len(t):
            continue
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
        n *= np.sign(n @ R[2] + 1e-9)[:, None]                         # every face seen from its front
        s_ = .64 + .36 * np.clip(n @ sun, 0, 1) / sun[2]
        if given and given[0] is not None:
            s_ = given[0]
        if k[:2] == "h_":
            s_ = .30 + .74 * s_                                        # the red stays near its colour on the drawing's shaded sides
        A.append(t)
        if k == "ground":
            C.append(np.stack([np.full(len(t), 1000.0), np.minimum(s_, 1.0), np.zeros(len(t))], 1))
        elif k in ("cut", "water_side"):
            C.append(np.tile(np.array(FILL[k], float), (len(t), 1)))
        else:
            C.append(np.clip(np.array(FILL[k], float)[None] * np.minimum(s_, 1.14 if given else 1.05)[:, None], 0, 255))
    A, C = np.concatenate(A), np.concatenate(C)
    Q = A @ R.T
    lo, hi = Q.reshape(-1, 3).min(0), Q.reshape(-1, 3).max(0)
    sc = 2 * PX / (SIZE * math.sqrt(2) * 1.01)
    W, H = 2 * PX, int((hi[1] - lo[1]) * sc + 40)
    mid = 0.0
    Q = np.stack([(Q[:, :, 0] - mid) * sc + W / 2, (Q[:, :, 1] - lo[1]) * sc + 20, Q[:, :, 2]], 2)
    ZB, I = np.full((H, W), -1e9), np.full((H, W, 3), 255.0)
    N.draw(Q, C, C, ZB, I)
    # ground pixels: back to the block and into the colour raster
    j, i = np.where(I[..., 0] == 1000.0)
    p = np.stack([(i + .5 - W / 2) / sc, (j + .5 - 20) / sc + lo[1], ZB[j, i]], 1) @ R
    sh = I[j, i, 1]
    col = ras[np.clip(((p[:, 1] + SIZE / 2) / FINE).astype(int), 0, b.n - 1), np.clip(((p[:, 0] + SIZE / 2) / FINE).astype(int), 0, b.n - 1)].astype(float)
    # soft shadow of everything that stands on the ground
    I[j, i] = col * sh[:, None]
    s_shadow(A[len(ground):], ground, p, sun, I, j, i)
    im = Image.fromarray(I[::-1].clip(0, 255).astype(np.uint8)).resize((W // 2, H // 2), Image.LANCZOS)
    fp = os.path.join(out, "%s_block.png" % name)
    im.save(fp)
    to = lambda q: (lambda w: ((w[0] * sc + W / 2) / W, 1 - ((w[1] - lo[1]) * sc + 20) / H))(R @ np.array(q))
    marks = []
    for w, c, up in tags:
        if w in [v[0] for v in HER.values()]:
            marks.append((w, to((*c, up))))
        else:
            x, y = b.local(S(c))
            marks.append((w, to((x, y, zat((x, y)) + up))))
    marks.sort(key=lambda v: v[1][1])
    page(name, fp, im.size, marks, out)
    log("%s: %d houses, %d monuments, %d trees, %d triangles, 1:%.0f on the sheet" % (name, n_h, len(big), len(keep), len(A), SIZE * math.sqrt(2) * 1.01 / .1252))


def s_shadow(T_, ground, p, sun, I, j, i):
    """what stands on the ground darkens it: depth picture seen from the sun, 0.1 m per px"""
    a = np.cross((0, 0, 1), sun)
    a /= np.linalg.norm(a)
    c = np.cross(sun, a)
    R = np.array([a, c, sun])
    q, k = T_ @ R.T, 10.0
    lo = q.reshape(-1, 3).min(0) - 1
    hi = q.reshape(-1, 3).max(0) + 1
    D = np.full((int((hi[1] - lo[1]) * k) + 1, int((hi[0] - lo[0]) * k) + 1), -1e9)
    q = np.stack([(q[:, :, 0] - lo[0]) * k, (q[:, :, 1] - lo[1]) * k, q[:, :, 2]], 2)
    N.draw(q, np.zeros((len(q), 3)), np.zeros((len(q), 3)), D, np.zeros((*D.shape, 3)))
    g = p @ R.T
    x, y = ((g[:, 0] - lo[0]) * k).astype(int), ((g[:, 1] - lo[1]) * k).astype(int)
    ok = (x >= 0) & (y >= 0) & (x < D.shape[1]) & (y < D.shape[0])
    s = np.zeros(len(p), bool)
    s[ok] = D[y[ok], x[ok]] > g[ok, 2] + .35
    I[j[s], i[s]] *= .80


def page(name, fp, px, marks, out, w=125.2, h=111.0):
    """the block with its names, the role of the place under it"""
    from bergama_site_maps_v1 import INK, Sheet, T as TS
    import bergama_site_maps_v1 as S1
    import fitz
    S1.OUT = out
    TX = json.load(open(os.path.join(Z.KDATA, "board_texts_v1.json"), encoding="utf-8"))
    s = Sheet({"N1": "n1_neighbourhoods", "N2": "n2_cultural_heritage", "N3": "n3_bazaar", "N4": "n4_archaeological_site", "N5": "n5_settled_housing", "N6": "n6_industrial_area"}[name], w, h)
    ff = fitz.Font(fontfile=N_FONT)
    size, ls = TS["caption"] / .716 * 72 / 25.4, [""]
    for q in TX["roles"][name].split():
        t = (ls[-1] + " " + q).strip()
        ls[-1:] = [ls[-1], q] if ff.text_length(t, size) > w * 72 / 25.4 else [t]
    top = h - 6.6 * len(ls) - 1
    k = min(w / px[0], (top - 7) / px[1])
    x0, y0 = (w - px[0] * k) / 2, top - px[1] * k
    buf = io.BytesIO()
    Image.open(fp).convert("RGB").save(buf, "JPEG", quality=92, subsampling=0)
    s.pg.insert_image(fitz.Rect(*[v * 72 / 25.4 for v in (x0, y0, x0 + px[0] * k, y0 + px[1] * k)]), stream=buf.getvalue())
    row = y0 - 1.5
    for n, (t, (u, v)) in enumerate(marks):
        x, y = x0 + u * px[0] * k, y0 + v * px[1] * k
        wt = ff.text_length(t, TS["drawing_label"] / .716 * 72 / 25.4) * 25.4 / 72
        left = x < w / 2
        tx = max(0, min(w - wt, x - wt - 6 if left and x > wt + 6 else x + 6 if not left and x + wt + 6 < w else x - wt / 2))
        ty = min(row + 6 * n, y - 6)
        ax = tx + wt if tx + wt < x else tx if tx > x else x
        s.poly([[(ax, ty + 1), (x, y)]], None, INK, .18, close=False)
        s.dot(x, y, .6, None, INK)
        s.text(tx, ty, t, "drawing_label", halo=True)
    for n, l in enumerate(ls):
        s.text(0, top + 6.6 * (n + 1) - 1.2, l, "caption")
    s.save()


N_FONT = next(p for p in (r"C:\Windows\Fonts\arial.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf") if os.path.isfile(p))
OUT = os.path.abspath(arg("--out", "node_blocks"))


def on_plan(k, root):
    """a monument as triangles, moved onto its outline in the masterplan"""
    ring = lambda l, t: [Polygon(S(np.array(g.exterior.coords))).buffer(0) for q in Z.shapes(root, l, 8, t) for g in getattr(q, "geoms", [q])]
    mon = ring("tarihi", Z.monument)
    if k == "KIZ":
        import bergama_kizil_avlu_3d_v2_3 as KA
        yard = max(ring("tarihi_bina_hardscape", None), key=lambda g: g.area).buffer(-1.5, join_style=2).buffer(1.5, join_style=2)
        yard = max(getattr(yard, "geoms", [yard]), key=lambda g: g.area)
        T["yard"], T["hall"] = yard, HM.mesh(KA.hall())
        wide, out = yard.buffer(1.8), []
        from shapely import contains_xy
        for g, f in ((KA.hall(), None), (KA.towers(), wide), (KA.courts(), yard.intersection(Polygon([KA.sv(p) for p in ((-90, -70), (14, -70), (14, 70), (-90, 70))])))):
            for t, s in HM.mesh(g):
                if f is not None:                                      # what the survey has beyond the yard edge of the masterplan stays out
                    t = t[contains_xy(f, t[:, :, 0].ravel(), t[:, :, 1].ravel()).reshape(-1, 3).all(1)]
                out.append((t - (0, 0, 66.80), s))
        body = unary_union([MultiPoint(np.concatenate([t.reshape(-1, 3) for t, s in HM.mesh(g)])[:, :2]).convex_hull for g in (KA.hall(),)] + [Point(*KA.sv((0, y))).buffer(9) for y in (-33.1, 33.1)])
        c4 = np.array(NODES["N4"][0]); h4 = SIZE / 2 / Z.U - .6                # the wall ends on the cut of the block
        edge = yard.exterior.buffer(.35, join_style=2).difference(body.buffer(1)).intersection(Polygon(S(c4 + h4 * np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)]))))
        for g in getattr(edge, "geoms", [edge]):
            if g.length < 16:                                          # scraps beside the towers
                continue
            t = prism(g, -1.0, YARD_WALL)
            if t is not None:
                out.append((t, "stone"))
        return out
    if k == "TAB":                                                     # a ruin: walls only, no roof slab, no domes (Aras 29 Dec; lost in the flood of 1842, booklet p. 5)
        flat, dome, face = HM.H.G.flat, HM.H.G.dome, HM.H.G.face
        HM.H.G.face = lambda g, p, q, t, *a, **k_: face(g, p, q, t, *a, **k_) if t != .60 else None      # the low remains round it are not on the plan
        HM.H.G.flat = lambda g, r, z, h, *a: flat(g, r, z, h, *a) if z < 4.9 else None
        HM.H.G.dome = lambda *a, **q: None
        parts = HM.building(k)
        HM.H.G.flat, HM.H.G.dome, HM.H.G.face = flat, dome, face
    else:
        parts = HM.building(k)
    if k not in FIT:
        return parts
    q = np.concatenate([t for t, s in parts])
    if k == "TAB":                                                     # its walls, without the low remains round it
        q = q[q[:, :, 2].max(1) > 4]
    foot = unary_union([Polygon(t[:, :2]).buffer(.02) for t in q if Polygon(t[:, :2]).area > .02])
    foot = max(getattr(foot, "geoms", [foot]), key=lambda g: g.area)
    plan = min(mon, key=lambda g: g.distance(foot.centroid) + g.centroid.distance(foot.centroid))
    def box_(g):
        r = np.array(g.minimum_rotated_rectangle.exterior.coords)[:4]
        c, e = r.mean(0), [r[1] - r[0], r[2] - r[1]]
        e.sort(key=lambda v: abs(math.remainder(math.atan2(v[1], v[0]) - REF[k], math.pi)))
        return c, e
    c0, e0 = box_(foot); REF[k] = math.atan2(e0[0][1], e0[0][0]); c1, e1 = box_(plan)
    if e1[0] @ e0[0] < 0: e1[0] = -e1[0]
    if e1[1] @ e0[1] < 0: e1[1] = -e1[1]
    A_ = np.stack(e1, 1) @ np.linalg.inv(np.stack(e0, 1))
    log("%s moved onto the masterplan outline: %.2f m, size %.2f x %.2f of the survey" % (HER[k][0], np.hypot(*(c1 - c0)), np.hypot(*e1[0]) / np.hypot(*e0[0]), np.hypot(*e1[1]) / np.hypot(*e0[1])))
    return [(np.concatenate([(t[:, :, :2] - c0) @ A_.T + c1, t[:, :, 2:]], 2), s) for t, s in parts]


FIT, REF, YARD_WALL = ("ULU", "TAB"), {"ULU": 0.0, "TAB": 0.0}, 2.0          # m, height of the yard wall: drawing choice, no source


def main():
    global T
    os.makedirs(OUT, exist_ok=True)
    log("bergama_node_blocks_v3")
    log("height: monuments without a model %.0f m, trees 1.15 x crown: drawing choices, no source" % LOW)
    root = etree.parse(arg("--svg"), etree.XMLParser(huge_tree=True)).getroot()
    sh = lambda l, a=3, t=None: Z.shapes(root, l, a, t)
    drawn = lambda i, f: f not in (None, "none")
    nodes = arg("--only", ",".join(NODES)).split(",")
    parks = [Polygon(p["ring"]) for p in json.load(open(os.path.join(Z.KDATA, "existing_parks_v1.json"), encoding="utf-8"))["parks"]]
    L = {"road": sh("araba_yolu", 20), "paving": sh("hardscape_general_circulation", 4) + sh("tarihi_bina_hardscape", 10), "lawn": Z.lawns(root), "park": parks,
         "court": sh("sport_courts", 150) + sh("oyun_ve_spor_alani", 30) + sh("tea_area", 30) + sh("pazar", 60), "plots": sh("sera", 4), "bike": sh("bisiklet_yolu", 2),
         "water": sh("su_outline", 20), "steps": sh("begum_su_merdiven", 3), "bridge": Z.bridges(root, 200), "canopy": sh("kanopi", 4, drawn), "reed": [],
         "monument": sh("tarihi", 60, Z.monument), "houses": sh("existing_buildings", 25),
         "ours": sh("_proposed_buildings", 50, lambda i, f: i.startswith("bina") or i in ("nil", "begum", "aras", "n6_roof"))}
    T = {"tan": sum([tan(root, q) for q in ("teraslar", "iskele_kenari", "mediven_areas", "nil")], []), "crowns": Z.crowns_of(root)}
    P, T["storeys"] = survey_points()
    fp, T["rule"] = rule()
    log("canopies: module rule and sizes of %s" % fp)
    T["real"] = real_canopies()
    near = [[tuple(p) for p in S(np.array(g.exterior.coords)[:, :2]) - (30300, 31800)] for g in L["houses"] if g.geom_type == "Polygon" and 2050 < g.centroid.x < 2700]
    T["her"] = {k: on_plan(k, root) for k in HER}
    T["reed"] = S(np.array([g.centroid.coords[0] for g in sh("sazlik", 1)] or [(0, 0)]))
    log("survey: %d levelled points, %d storey numbers, masterplan shows %d houses" % (len(P), len(T["storeys"]), len(L["houses"])))
    for n in nodes:
        block(n, L, P, T, OUT)
    log("RESULT ok: %d places" % len(nodes))
    open(os.path.join(OUT, "node_blocks_log.txt"), "w", encoding="utf-8").write("\n".join(LOG))


if __name__ == "__main__":
    main()
