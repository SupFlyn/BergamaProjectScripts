# -*- coding: utf-8 -*-
"""Bergama: the five pictures of the water diagram (four seasons, long section) laid out with the assets of the newest renders.  v1, 29 Dec 2026.  Aras: "update the assets in those renders to fit with others"
Run     python bergama_water_assets_pack_v1.py <folder of blender_scenes_v4> <Guideline_N6_v18.glb> <kit.json> <folder to write>      (needs bpy, numpy, scipy, shapely)
Writes  water_assets.npz (paving as single stones, kerb, soil, N6 cut by element) + water_assets.json (what goes, surface of what stays, place of every library model); read by bergama_octane_season_v1.py
Kept: camera, cut faces, water, store, canopy form, places and heights of the trees, kinds of the trees (plane, olive, willow), cotton (the library has none).
Choices of this script: places of grass, flowers and reeds beside those of before, stone sizes 100 x 50 cm (road paving), steps in pieces of 150 cm."""
import bpy, json, math, os, random, re, struct, sys
import numpy as np
import shapely
from mathutils import Matrix, Vector
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
from shapely.geometry import Polygon
SRC, GLB, KIT, OUT = sys.argv[1:5]
KIT = json.load(open(KIT, encoding="utf-8"))
N6J = json.load(open(GLB[:-4] + ".rooms.json", encoding="utf-8"))
A, D = {}, {}
S, SA = "_spring-summer", "_spring-summer-autumn"
REED = ["btq_Grass_Phalaris-arundinacea_%s_summer-autumn" % q for q in "ABC"] + ["btq_Grass_Calamagrostis-acutiflora_B" + S]
SHORT = ["btq_Grass-Cut_Lolium-perenne_A" + S, "btq_Grass-Cut_Lolium-perenne_D" + S]
MID = ["btq_Grass_Lolium-perenne_A" + S, "btq_Grass_Lolium-perenne_D" + S, "btq_Grass_Poa-trivialis_A" + S, "btq_Grass_Poa-trivialis_B" + S]
DRY = ["btq_Grass-Dry_Lolium-perenne_A" + S, "btq_Grass-Dry_Lolium-perenne_D" + S]
FLOWER = ["btq_Flower_Achillea-millefolium_A" + S, "btq_Flower_Bellis-perennis_A" + S, "btq_Weed_Taraxacum-officinale_A" + S, "btq_Flower_Centaurea-cyanus_B" + S, "btq_Flower_Centaurea-cyanus_E" + S]
LAV = ["btq_Flower_Lavandula-angustifolia_%s%s" % (q, S) for q in "BC"]
STONES = ["btq_Rock_Sandstone-Photoscan_%s%s" % (q, SA) for q in "ACDEF"] + ["btq_Rock_Granite-Photoscan_D" + SA]
PEBBLES = ["btq_Rock_Pebble_%s%s" % (q, SA) for q in "ABCDE"]


def open_(name):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(SRC, "water_%s.blend" % name), load_ui=False)
    bpy.context.view_layer.update()
    return bpy.context.scene


def tris(o):
    """points and triangles in metres of the scene, material of every triangle"""
    me = o.data
    me.calc_loop_triangles()
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co)
    M = np.array(o.matrix_world)
    v = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    return v, np.array([t.vertices[:] for t in me.loop_triangles]).reshape(-1, 3)


def add(key, role, v, t, u=None):
    q = A.setdefault("%s|%s" % (key, role), [[], [], [], 0])
    q[0].append(v); q[1].append(np.asarray(t) + q[3]); q[3] += len(v)
    if u is not None:
        q[2].append(u)


R = np.random.default_rng(7)


def blocks(key, role, top, along_y, long, wide, tile, tones, x0=0.0, raise_=.04, gap=.008, half=True):
    """every piece a block of its own with a worn, slightly tilted top, raise_ above the old flat surface.  top: triangles (n, 3, 3) of that surface"""
    top = top[np.cross(top[:, 1] - top[:, 0], top[:, 2] - top[:, 0])[:, 2] > 1e-7]
    area = shapely.union_all([Polygon(t[:, :2]).buffer(2e-3) for t in top]).buffer(-2e-3)
    P = np.unique(top.reshape(-1, 3).round(3), axis=0)
    P = np.concatenate([P, top.mean(1)])
    high, near = LinearNDInterpolator(P[:, :2], P[:, 2]), NearestNDInterpolator(P[:, :2], P[:, 2])
    turn = (lambda c: c[:, ::-1]) if along_y else (lambda c: c)
    ax0, ay0, ax1, ay1 = area.bounds
    if along_y:
        ax0, ay0, ax1, ay1 = ay0, ax0, ay1, ax1
    gx, gy = np.meshgrid(np.arange(math.floor(ax0 / long) - 1, ax1 / long + 1), np.arange(math.floor((ay0 - x0) / wide) - 1, (ay1 - x0) / wide + 1))
    gx, gy = ((gx + (.5 * (gy % 2) if half else 0)) * long).ravel(), (gy * wide + x0).ravel()
    q = shapely.box(gy, gx, gy + wide, gx + long) if along_y else shapely.box(gx, gy, gx + long, gy + wide)
    n = 0
    for h in (h for w in shapely.intersection(q, area) for h in getattr(w, "geoms", [w]) if h.geom_type == "Polygon" and h.area > .002):
        for w in ([h.convex_hull] if h.convex_hull.area < h.area * 1.02 else shapely.constrained_delaunay_triangles(h).geoms):
            c = shapely.get_coordinates(shapely.orient_polygons(w.simplify(.002)))[:-1]
            k = len(c)
            if k < 3:
                continue
            m = c.mean(0)
            inn = (m - c) / np.maximum(np.linalg.norm(m - c, axis=1, keepdims=True), 1e-6)
            lo, up = c + inn * gap * .7, c + inn * (gap * .7 + .004 + .005 * R.random((k, 1)))
            z = high(c[:, 0], c[:, 1]); z = np.where(np.isnan(z), near(c[:, 0], c[:, 1]), z) + raise_
            z = z + ((c - m) * R.uniform(-.008, .008, 2)).sum(1) + R.uniform(-.005, .003)
            pts = np.concatenate([np.c_[lo, z - raise_ - .02], np.c_[lo, z - .005], np.c_[up, z]])
            i = np.arange(k); j = (i + 1) % k
            tr = np.concatenate([np.concatenate([np.stack([i + r * k, j + r * k, j + (r + 1) * k], 1), np.stack([i + r * k, j + (r + 1) * k, i + (r + 1) * k], 1)]) for r in (0, 1)] + [np.stack([np.full(k - 2, 2 * k), 2 * k + i[1:-1], 2 * k + i[2:]], 1)])
            add(key, "stones__" + role + (("", "", "_2", "_3")[R.integers(4)] if tones else ""), pts, tr, turn(pts[:, :2] + R.random(2) * 9) / tile)
            n += 1
    print("%s %s: %d blocks, %.0f m2" % (key, role, n, area.area))


def levels(q, x0, gap):
    """steps: every level surface laid on its own"""
    for a in sorted({round(float(w), 2) for w in q[np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])[:, 2] / np.maximum(np.linalg.norm(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), axis=1), 1e-9) > .9].reshape(-1, 3)[:, 2]}):
        k = (np.abs(q[..., 2] - a) < .012).all(1)
        if k.any():
            blocks(key, "step", q[k], True, 1.5, 9.0, 3.0, False, x0=x0, raise_=.03, gap=gap, half=False)


def put(key, model, x, y, z, deg, sx, sy=None, sz=None):
    if model not in KIT:
        raise SystemExit("not in the kit: " + model)
    D[key]["put"].append([model, round(float(x), 3), round(float(y), 3), round(float(z), 3), round(float(deg), 1), round(float(sx), 4), round(float(sy or sx), 4), round(float(sz or sx), 4)])


def grow(key, L, x, y, z, h, rnd):
    """a plant of the list brought to height h"""
    m = rnd.choice(L)
    k = h / KIT[m]["size"][2]
    put(key, m, x, y, z - .01, rnd.uniform(0, 360), k)


def tree(key, o, L, ground):
    """library tree at the place, height and width of the old one, its foot on the ground (the old ones had roots half a metre below it)"""
    v, _ = tris(o)
    foot = v[v[:, 2] < v[:, 2].min() + .3].mean(0)
    z = [q for q in (g(foot[0], foot[1]) for g in ground) if q is not None]
    z = max(z) if z else v[:, 2].min() + .47
    h, w = v[:, 2].max() - z, (np.ptp(v[:, 0]) + np.ptp(v[:, 1])) / 2
    m = min(L, key=lambda q: abs(math.log(KIT[q]["size"][0] / KIT[q]["size"][2] / (w / h))))
    s = KIT[m]["size"]
    kz, kx = h / s[2], w / (s[0] + s[1]) * 2
    kx = min(max(kx, kz * .8), kz * 1.25)                   # not squeezed or stretched by more than a quarter
    put(key, m, foot[0], foot[1], z - .03, (hash_(o.name) * 137.5) % 360, kx, kx, kz)
    D[key]["remove"].append(o.name)


def hash_(n):
    return sum(ord(c) * (i + 1) for i, c in enumerate(n))


def ray(o):
    I = o.matrix_world.inverted()
    def f(x, y):
        a, d = I @ Vector((x, y, 90)), I.to_3x3() @ Vector((0, 0, -1))
        h = o.ray_cast(a, d)
        return (o.matrix_world @ h[1]).z if h[0] else None
    return f


# ---- the season block: the same in all four files but for leaves, water level and the bicycle of the spring
sc, key = open_("season_spring"), "season"
ob = sc.objects
D[key] = {"remove": ["o.%03d" % i for i in range(54, 70)], "bicycle": ["o.%03d" % i for i in range(126, 131)], "put": [], "winter_out": [],
          "roles": {"1": "step", "2": "step", "3": "paving", "4": "concrete", "5": "lawn", "11": "canopy_wood", "12": "canopy_steel"}}
v, t = tris(ob["o.003"]); blocks(key, "paving", v[t], True, 1.0, .5, 3.0, True)
v, t = tris(ob["o.006"]); q = v[t]
c, up = q.mean(1), np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])[:, 2] > 1e-7
flat = c[:, 2] > 49.3                                      # everything on the level of the square, up to the edge of the top step
blocks(key, "paving", q[up & flat], True, 1.0, .5, 3.0, True)
for a, b in ((.42, 1.32), (1.32, 2.3)):
    k = up & (c[:, 0] > a) & (c[:, 0] < b) & (c[:, 2] > 48.3)      # not the floor below the small stair
    if k.any():
        blocks(key, "step", q[k], True, 1.5, 9.0, 3.0, False, x0=-4.0, raise_=.03, gap=.012, half=False)
v, t = tris(ob["o.001"]); levels(v[t], -4.0, .004)          # the small stair, tread by tread
for n in ("plane", "plane.001", "plane.002"):
    tree(key, ob[n], ["cgx_54_32"], [ray(ob["o.%03d" % i]) for i in (3, 4)])
rnd, z = random.Random(5), ray(ob["o.004"])
grid = [(x + rnd.uniform(-.09, .09), y + rnd.uniform(-.09, .09)) for x in np.arange(-11.85, -9.8, .24) for y in np.arange(-11.8, 4.9, .24)]
own = [ray(ob[n]) for n in ("o.002", "o.003")]
free = lambda x, y, r=.12: all((q := z(x + a, y + b)) is not None and all((w := g(x + a, y + b)) is None or w < q for g in own) for a, b in ((0, 0), (r, 0), (-r, 0), (0, r), (0, -r)))
for x, y in grid:
    if free(x, y):
        grow(key, SHORT if rnd.random() < .7 else MID, x, y, z(x, y), rnd.uniform(.07, .15), rnd)
for i in range(90):
    x, y = rnd.uniform(-11.8, -9.9), rnd.uniform(-11.8, 4.7)
    if free(x, y, .2):
        D[key]["winter_out"].append(len(D[key]["put"]))
        grow(key, FLOWER, x, y, z(x, y), rnd.uniform(.18, .30), rnd)
for x, y in ((-11.5, -5.6), (-11.35, -4.6), (-11.55, 1.6), (-11.4, -10.9)):
    if free(x, y, .3):
        grow(key, LAV, x, y, z(x, y), rnd.uniform(.5, .65), rnd)
bed = ray(ob["o.005"])
mid = [tris(ob["o.%03d" % i])[0].mean(0)[:2] for i in range(54, 70)]
for i in range(44):                                         # reeds round the places of the old ones
    p = mid[i % 16]
    x, y = min(11.55, p[0] + rnd.gauss(0, .28 if i > 15 else .05)), min(11.55, p[1] + rnd.gauss(0, .30 if i > 15 else .05))
    grow(key, REED, x, y, bed(x, y) or 47.8, rnd.uniform(1.15, 1.75), rnd)

# ---- the long section
sc, key = open_("long_section"), "long"
ob = sc.objects
house = ["o.%03d" % i for i in range(196, 264) if ob.get("o.%03d" % i)]
D[key] = {"remove": house + ["o.%03d" % i for i in list(range(273, 331)) + [183, 195]], "bicycle": [], "put": [], "winter_out": [], "stones": [], "ground": ["o.271", "o.272"],
          "roles": {"3": "soil", "10": "timber", "11": "lawn", "12": "asphalt", "15": "cycle", "21": "paving", "31": "step", "33": "bank", "34": "bank", "22": "canopy_wood", "29": "canopy_steel"}}
HOUSE = (44.52, 0.0, 62.21, 11.31)                          # ground floor of N6: level floor of its own instead of the sloping paving
v, t = tris(ob["o.195"]); v0 = v
base = []
for c in shapely.constrained_delaunay_triangles(shapely.box(37.4, 0, 100, 28).difference(shapely.box(*HOUSE))).geoms:
    c = shapely.get_coordinates(shapely.orient_polygons(c))[:3]
    base.append(np.c_[c, v[:, 2].max() - np.ptp(v[:, 2]) * (c[:, 0] - 37.4) / 62.6])
base = np.array(base)
add(key, "paving", base.reshape(-1, 3), np.arange(len(base) * 3).reshape(-1, 3))
blocks(key, "paving", base, True, 1.0, .5, 3.0, True)
v, t = tris(ob["o.270"]); blocks(key, "paving", v[t], True, 1.0, .5, 3.0, True)
v, t = tris(ob["o.268"]); levels(v[t], 99.0, .012)
v, t = tris(ob["o.267"]); add(key, "canopy_wood", v, t); D[key]["remove"].append("o.267")      # timber of the canopy: the scene on the laptop holds it in one object with the timber of N6


def bar(role, x0, x1, z0, z1, step, tile):
    """kerb in pieces of its own along the road"""
    for y in np.arange(0, 28, step):
        a, b = y + .006, min(28, y + step) - .006
        e, d = .012, R.uniform(-.003, .003)
        p = np.array([(x0, a, z0), (x1, a, z0), (x1, b, z0), (x0, b, z0), (x0, a, z1 - e), (x1, a, z1 - e), (x1, b, z1 - e), (x0, b, z1 - e), (x0 + e, a + e, z1), (x1 - e, a + e, z1), (x1 - e, b - e, z1), (x0 + e, b - e, z1)]) + (0, 0, d)
        f = [(i + r * 4, (i + 1) % 4 + r * 4, (i + 1) % 4 + r * 4 + 4, i + r * 4 + 4) for r in (0, 1) for i in range(4)] + [(8, 9, 10, 11)]
        add(key, "stones__" + role, p, [u for g in f for u in ((g[0], g[1], g[2]), (g[0], g[2], g[3]))], np.c_[p[:, 1], p[:, 0] + p[:, 2]] / tile + R.random(2) * 5)


bar("kerb", 34.80, 35.05, -.04, .06, 1.0, 2.0)
bar("kerb", 28.30, 28.42, -.04, .10, 1.0, 2.0)
bar("kerb", 37.36, 37.48, -.04, -.01, 1.0, 2.0)
rnd = random.Random(5)
for i in range(80, 91):                                     # soil in the planting beds of the greenhouse
    v, _ = tris(ob["o.%03d" % i]); lo, hi = v.min(0), v.max(0)
    add(key, "soil", np.array([(lo[0] + .04, lo[1] + .04, hi[2] + .004), (hi[0] - .04, lo[1] + .04, hi[2] + .004), (hi[0] - .04, hi[1] - .04, hi[2] + .004), (lo[0] + .04, hi[1] - .04, hi[2] + .004)]), [(0, 1, 2), (0, 2, 3)])
for o in list(ob):
    if o.name.startswith("plane"):
        tree(key, o, ["cgx_54_32"], [lambda x, y: float(v0[:, 2].max() - np.ptp(v0[:, 2]) * (x - 37.4) / 62.6)])
    elif o.name.startswith("olive"):
        tree(key, o, ["btq_Tree_Olea-europaea_D_summer", "btq_Tree_Olea-europaea_E_summer"], [lambda x, y: 0.0])
    elif o.name.startswith("willow"):
        tree(key, o, ["cgx_67_40"], [ray(ob["o.%03d" % i]) for i in (270, 271, 272)])
for x in np.arange(27.68, 28.28, .2):                       # verge beside the road
    for y in np.arange(.15, 27.9, .22):
        grow(key, SHORT if rnd.random() < .6 else MID, x + rnd.uniform(-.06, .06), y + rnd.uniform(-.06, .06), .02, rnd.uniform(.08, .18), rnd)
for i in range(70):
    grow(key, FLOWER, rnd.uniform(27.7, 28.2), rnd.uniform(.2, 27.8), .02, rnd.uniform(.2, .32), rnd)
for i in range(520):                                        # thin dry grass under the olives, nothing in the rows of cotton
    x, y = rnd.uniform(.25, 10.9), rnd.uniform(.2, 27.8)
    grow(key, DRY if rnd.random() < .6 else MID, x, y, .02, rnd.uniform(.08, .20), rnd)

# bank: each old stone becomes a scanned one of the same length at the same place (method of Lib.stones); very small ones are left to the ground
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
n = [0, 0]
box = np.array([138.0, .02]), np.array([146.6, 27.98])
for name in ("o.273", "o.274", "o.275"):
    v, t = tris(ob[name])
    w, inv = np.unique(v.round(3), axis=0, return_inverse=True)
    t = inv.ravel()[t]
    _, lab = connected_components(coo_matrix((np.ones(len(t) * 2), (np.r_[t[:, 0], t[:, 1]], np.r_[t[:, 1], t[:, 2]])), (len(w), len(w))))
    o_ = np.argsort(lab, kind="stable")
    for q in np.split(w[o_], np.flatnonzero(np.diff(lab[o_])) + 1):
        if len(q) < 4:
            continue
        lo, hi = q.min(0), q.max(0)
        mid = (lo + hi) / 2
        E, V = np.linalg.eigh(np.cov((q[:, :2] - mid[:2]).T))
        L = float(np.ptp((q[:, :2] - mid[:2]) @ V[:, 1]))
        if L < .09:
            n[1] += 1
            continue
        m = rnd.choice(PEBBLES if L < .16 else STONES)
        s = KIT[m]["size"]
        k = L / max(s[:2])
        a = math.degrees(math.atan2(V[1, 1], V[0, 1])) - (0 if s[0] >= s[1] else 90) + 180 * rnd.randrange(2)
        c, r = np.clip(mid[:2], box[0] + L / 2, box[1] - L / 2), None
        D[key]["stones"].append([m, *(round(float(e), 3) for e in (*c, hi[2])), round(a, 1), round(k, 4), round(L, 2)]); n[0] += 1
print("bank: %d stones, %d crumbs left out" % tuple(n))
bank = [ray(ob["o.271"]), ray(ob["o.272"])]
def zb(x, y):
    q = [r for r in (f(x, y) for f in bank) if r is not None]
    return max(q) if q else None
mid = [tris(ob["o.%03d" % i])[0] for i in range(305, 331)]
for i in range(64):                                         # reeds at the water, round the old places
    p = mid[i % 26].mean(0)
    x, y = p[0] + rnd.gauss(0, .30), min(27.6, max(.4, p[1] + rnd.gauss(0, .55)))
    grow(key, REED, x, y, (zb(x, y) if zb(x, y) is not None else -3.38), rnd.uniform(1.2, 1.8), rnd)
for i in range(620):                                        # grass and flowers between the stones, denser towards the top
    x, y = 141.2 + 4.9 * rnd.random() ** .6, rnd.uniform(.2, 27.8)
    q = zb(x, y)
    if q is not None and q > -2.9:
        e = rnd.random()
        grow(key, MID if e < .62 else DRY if e < .82 else FLOWER, x, y, q, rnd.uniform(.16, .42), rnd)
for i in range(16):
    x, y = rnd.uniform(143.5, 145.8), rnd.uniform(.8, 27.2)
    if zb(x, y) is not None:
        grow(key, LAV + ["btq_Shrub_Artemisia-tridentata_C_summer", "btq_Shrub_Artemisia-tridentata_D_summer"], x, y, zb(x, y), rnd.uniform(.5, .9), rnd)

# the piece of N6: cut again from the same model at the same place, every part with the material of its element; loose furniture comes from the library
SWAP = {"Dining Chair 01": "cgx_48_38", "Chair 05": "cgx_48_38", "Office Table": "cgx_99_14", "Bar Stool": "cgx_99_11", "Office Chair 05": "cgx_80_05"}
RULES = [(".*", "glass", "glass"), ("ROOF", ".*", "out_roof"), (".*", "tile - floor|stone - finish", "in_floor"), ("WALL|CEILING|SLAB|BEAM", "stucco|plaster|brick|insulation|titanium", "in_plaster"), (".*", "screed|concrete", "concrete"),
         (".*", "wood|timber|laminate", "in_timber"), (".*", "iron|anthracite|black|zinc|dark gray", "dark"), (".*", "steel|chrome|aluminium|metal", "steel"), (".*", "porcelain|white|light gray", "white"),
         (".*", "leather", "leather"), (".*", "textile|sand beige", "fabric"), (".*", "green", "green"), (".*", "blue|jade", "blue"), (".*", "vermilion", "red")]
old = [q for q in (tris(ob[n])[0] for n in house) if len(q)]
low = min(q[:, 2].min() for q in old)
top_old = max(q[:, 2].max() for q in old)
off = np.array([7 + 43.5 - 98.0, -30 - 6.4, 0.0])


def glb(path):
    f = open(path, "rb").read()
    n = struct.unpack("<I", f[12:16])[0]
    g, b = json.loads(f[20:20 + n]), f[28 + n:]
    def acc(i):
        a = g["accessors"][i]; w = g["bufferViews"][a["bufferView"]]
        t, k = {5126: np.float32, 5125: np.uint32, 5123: np.uint16}[a["componentType"]], {"SCALAR": 1, "VEC3": 3, "VEC2": 2}[a["type"]]
        return np.frombuffer(b, t, a["count"] * k, w.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
    for nd in g["nodes"]:
        if "mesh" in nd:
            for p in g["meshes"][nd["mesh"]]["primitives"]:
                P = acc(p["attributes"]["POSITION"]).astype(float)
                yield nd["name"], np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1), (acc(p["indices"]).reshape(-1, 3) if "indices" in p else np.arange(len(P)).reshape(-1, 3)).astype(int)


import bmesh
N, used, gone = list(glb(GLB)), {}, set()                   # version 18 stands 7, -30 m from the older export
zz = low - .001                                             # the old piece was cut off 1 mm above its ground floor
p = np.array([(x, y, z) for z in (zz - .2, zz + .005) for x, y in ((HOUSE[0], 0), (HOUSE[2], 0), (HOUSE[2], HOUSE[3]), (HOUSE[0], HOUSE[3]))])
add(key, "n6__in_floor", p, [(4, 5, 6), (4, 6, 7), (1, 2, 6), (1, 6, 5), (3, 0, 4), (3, 4, 7), (2, 3, 7), (2, 7, 6)])
add(key, "n6__cut", p, [(0, 1, 5), (0, 5, 4)])
print("N6: old piece z %.2f to %.2f" % (low, top_old))
for name, V, F in N:
    if name.startswith("SITE"):
        continue
    V = V + off + (0, 0, zz)
    c = V[F]
    k = F[(c[..., 0].max(1) > 43.5) & (c[..., 0].min(1) < 67) & (c[..., 1].max(1) > 0) & (c[..., 1].min(1) < 28)]
    if not len(k) or (name.startswith("OBJECT__Boya") and len(F) > 1e5):
        continue
    cls, _, sf = name.partition("__")
    cls, sl = cls.split("@")[0], sf.lower().replace("_", " ")
    if cls.startswith("FURN") and cls[5:].replace("-", " ") in SWAP:
        gone.add(cls)
        continue
    role = next((r for a, b, r in RULES if re.match("(%s)$" % a, cls) and re.search(b, sl)), None)
    if role is None:
        print("FLAG no surface for", name); role = "in_plaster"
    used.setdefault(role, set()).add(name)
    i, inv = np.unique(k, return_inverse=True)
    b = bmesh.new()
    P = [b.verts.new(p) for p in V[i]]
    for f in inv.reshape(-1, 3):
        try:
            b.faces.new([P[j] for j in f])
        except ValueError:
            pass
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4)
    for p, q in (((0, 0, 0), (0, -1, 0)), ((43.5, 0, 0), (-1, 0, 0)), ((67, 0, 0), (1, 0, 0)), ((0, 28, 0), (0, 1, 0)), ((0, 0, zz + .001), (0, 0, -1))):
        r = bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=p, plane_no=q, clear_outer=True)
        if q[1] == -1 and role != "glass" and len(F) < 12000:
            e = [g for g in r["geom_cut"] if isinstance(g, bmesh.types.BMEdge)]
            if e:
                for f in bmesh.ops.triangle_fill(b, edges=e, use_beauty=False, use_dissolve=False, normal=q)["geom"]:
                    if isinstance(f, bmesh.types.BMFace):
                        f.material_index = 1
    bmesh.ops.triangulate(b, faces=b.faces[:])
    b.verts.index_update()
    W = np.array([v_.co[:] for v_ in b.verts]).reshape(-1, 3)
    for m, r in ((0, "n6__" + role), (1, "n6__cut")):
        T_ = [[v_.index for v_ in f.verts] for f in b.faces if f.material_index == m]
        if T_:
            j, inv = np.unique(np.array(T_), return_inverse=True)
            add(key, r, W[j], inv.reshape(-1, 3))
    b.free()
for r, q in sorted(used.items()):
    print("  N6 %s <- %s" % (r, "; ".join(sorted(q))[:230]))
m = {}
for f in N6J["furniture"]:
    x, y, z = f["at"][0] + off[0], f["at"][1] + off[1], f["z"] + zz
    kit = SWAP.get(f["lib"])
    if not kit or not (43.6 < x < 66.9 and .25 < y < 27.8) or z < zz - .2:
        continue
    s, d = f["size"], KIT[kit]["size"]
    if kit == "cgx_99_14":
        q = 90 if (d[0] < d[1]) != (s[0] < s[1]) else 0
        a = (s[1], s[0]) if q else (s[0], s[1])
        put(key, kit, x, y, z, f["turn"] + q, a[0] / d[0], a[1] / d[1], s[2] / d[2])
    else:
        put(key, kit, x, y, z, f["turn"] - 180, 1.0)
    m[kit] = m.get(kit, 0) + 1
print("N6 furniture from the library:", m, "instead of", sorted(gone))

os.makedirs(OUT, exist_ok=True)
Z = {}
for k, (v, t, u, _) in A.items():
    Z[k + "|v"], Z[k + "|t"] = np.concatenate(v).astype(np.float32), np.concatenate(t).astype(np.int32)
    if u:
        Z[k + "|u"] = np.concatenate(u).astype(np.float32)
    print("%-34s %7d triangles, x %.2f to %.2f, z %.2f to %.2f" % (k, len(Z[k + "|t"]), Z[k + "|v"][:, 0].min(), Z[k + "|v"][:, 0].max(), Z[k + "|v"][:, 2].min(), Z[k + "|v"][:, 2].max()))
np.savez_compressed(os.path.join(OUT, "water_assets.npz"), **Z)
json.dump(D, open(os.path.join(OUT, "water_assets.json"), "w"), separators=(",", ":"))
for k in D:
    print(k, "%d library models placed, %d stones, %d old objects out" % (len(D[k]["put"]), len(D[k].get("stones", ())), len(D[k]["remove"])))
