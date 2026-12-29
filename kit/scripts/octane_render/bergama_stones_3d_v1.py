# -*- coding: utf-8 -*-
"""Bergama: every stone of an old stone bridge and every slab of the quay and terrace paving as its own 3D block.  v1, 28 Dec 2026.  Aras: "each brick should be 3D and should be casting it's own shadow".
Reads site.glb of a block, writes stones.glb beside it: stones__a, b, c (three groups for three tones), stones__cap, stones__quay, stones__terrace.
Slabs follow the slope of the ground, 4 cm above it, sizes of the drawing: quay 100 x 50 cm, terrace 120 x 60 cm.  The old flat wall stays behind the stones as the mortar.
The bridge keeps its form: stones stand 2.5 to 6.5 cm out of the wall face, the cap stones 4 cm over the old top.  Stone sizes are our choice, no survey: courses 20 to 34 cm, stones 28 to 75 cm, arch stones 30 x 48 cm, cap stones 75 cm.
Run: python bergama_stones_3d_v1.py <folder with site.glb>      (needs numpy, shapely)"""
import json, os, struct, sys
import numpy as np
import shapely
from shapely.geometry import LineString, Polygon, box
from shapely.affinity import affine_transform
from shapely.ops import unary_union

SRC = sys.argv[1]
PAV = (.30, .15)                                            # gsg Running_Bond_Tan: 5 x 10 stones on a picture 1.5 m wide (counted)
JOINT = (-10.4, 1, -10.4, -8, -7.4, -8, -5.4, -10, -2.4, -7)      # its joints lie this much (of 1024) beside the even grid, rows from below (read off the picture)
# ground: length, width of a piece along the longest free edge of its surface, joint (m).  Boards as in the drawing (14 cm, 1 cm joint, 4.2 m); pavers = the pattern of their .orbx picture, so every block shows one paver of the original;
# strip = pieces across a narrow band, cut square to it.  Sizes of slabs, kerbs, steps and path are our choice, no survey
PAVE = {"quay": (1.0, .5, .040), "terrace": (1.2, .6, .036), "step": (1.5, 9.0, .010), "paving": (1.0, .5, .040), "deck": (4.2, .15, .010), "pavers": PAV + (.016,), "bridge_road": ("setts", .115, .014), "kerb": ("strip", 1.0, .022), "cycle": ("strip", 3.0, .020), "wall": ("strip", 1.5, .010)}
# Aras 28 Dec: "Make the indivual parts of the bridge more uneven like in reallife also apply to ground": height +- m, tilt +- (m per m), turn +- degrees, worn edge m.  The old bridge road most, new paving and boards less (our choice)
UNEVEN = {"bridge_road": (.007, .045, 2.5, .012), "pavers": (.006, .030, 1.4, .004), "quay": (.007, .012, .8, .009), "terrace": (.006, .010, .6, .008), "paving": (.007, .012, .8, .009), "kerb": (.004, .006, .4, .005), "step": (.002, .002, 0, .003), "deck": (.0018, .004, .08, .0015), "cycle": (.002, .001, 0, .002), "wall": (.003, .002, 0, .003)}
RAISE = .050                                                # all pieces alike, so that neighbours stay level.  Aras 28 Dec on the road paving: "every single unit should be casting its own shadow": 1.5 cm deep joints were thinner than a pixel, so 4 cm deep and 3 cm wide
TONES = ("quay", "terrace", "paving", "pavers")             # three slightly different tones of the same stone (table EDIT), as from one quarry
HALF, GAP, LOW = 12.0, .011, json.load(open(os.path.join(SRC, "scene.json"), encoding="utf-8"))["lowest_bed"] - .2                           # block edge, half a joint, nothing below the river bed
R = np.random.default_rng(7)
OUT = {k: [[], [], []] for k in ("stones__a", "stones__b", "stones__c", "stones__cap", *("stones__" + r + q for r in PAVE for q in (("", "_2", "_3") if r in TONES else ("",))))}      # points, UVs, triangles


def glb(path):
    f = open(path, "rb").read()
    n = struct.unpack("<I", f[12:16])[0]
    g, b, out = json.loads(f[20:20 + n]), f[28 + n:], {}

    def acc(i):
        a = g["accessors"][i]
        v, t, k = g["bufferViews"][a["bufferView"]], {5126: np.float32, 5125: np.uint32, 5123: np.uint16}[a["componentType"]], {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[a["type"]]
        return np.frombuffer(b, t, a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
    for nd in g["nodes"]:
        q = g["meshes"][nd["mesh"]]["primitives"][0]
        P = acc(q["attributes"]["POSITION"])
        I = acc(q["indices"]).reshape(-1, 3) if "indices" in q else np.arange(len(P)).reshape(-1, 3)
        out[nd["name"]] = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1)[I].astype(float)
    return out


def ears(P):
    """triangles of an outline by cutting ears"""
    I, out = list(range(len(P))), []
    x = lambda a, b, c: (P[b, 0] - P[a, 0]) * (P[c, 1] - P[a, 1]) - (P[b, 1] - P[a, 1]) * (P[c, 0] - P[a, 0])
    while len(I) > 3:
        n = len(I)
        for m in range(n):
            a, b, c = I[m - 1], I[m], I[(m + 1) % n]
            if x(a, b, c) > 1e-12 and not any(x(a, b, d) >= 0 and x(b, c, d) >= 0 and x(c, a, d) >= 0 for d in I if d not in (a, b, c)):
                break
        else:
            m = 0
        out.append((I[m - 1], I[m], I[(m + 1) % n])); I.pop(m)
    return np.array(out + [tuple(I)])


def small(p, frame, name, joint, ground, whole=None):
    """paver or board: flat block with a fine bevel, few faces; whole = middle and picture shift of its place in the picture"""
    o, u, v, n = frame
    q = max(polys(p.buffer(-joint / 2, join_style=2)), key=lambda a: a.area, default=None)
    if q is None or q.area < 4e-4:
        return 0
    P = np.array(shapely.geometry.polygon.orient(q.simplify(.001), 1.0).exterior.coords[:-1])
    if len(P) < 3:
        return 0
    t = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
    inn, k = np.stack([-t[:, 1], t[:, 0]], 1), len(P)
    high, lean, deg, worn = rough(name)
    P = turned(P + inn * R.random((k, 1)) * worn, P.mean(0), deg)
    e = inn * (.4 + .9 * R.random((k, 1))) * max(worn, .002)      # bevel, at every corner another one
    q = np.concatenate([P, P, P + e])
    c = P.mean(0)
    z = np.concatenate([np.full(k, -.012), RAISE - (.4 + .8 * R.random(k)) * max(worn, .002), np.full(k, RAISE)])
    tilt = (R.random(2) - .5) * 2 * lean
    z = z + max(R.uniform(-1, 1) * high, .004 - RAISE - ((q - c) @ tilt).min())
    pts = np.column_stack([q, z + ground(q) + (q - c) @ tilt])
    a = np.arange(k); b = (a + 1) % k
    tri = [np.concatenate([np.stack([a + i * k, b + i * k, b + (i + 1) * k], 1), np.stack([a + i * k, b + (i + 1) * k, a + (i + 1) * k], 1)]) for i in range(2)]
    tri.append(ears(q[2 * k:]) + 2 * k)
    tri = np.concatenate(tri)
    X = o + pts[:, :1] * u + pts[:, 1:2] * v + pts[:, 2:] * n
    X[:, :2] = np.clip(X[:, :2], -HALF + .002, HALF - .002)
    uv = q + np.concatenate([inn * .012, inn * .002, inn * 0])
    if whole:                                               # its own stone of the picture, without the drawn joints
        uv = np.array(whole[0]) + (uv - whole[0]) * .92 + [whole[1], 0]
    else:
        uv = (uv if R.random() < .5 else -uv) + R.random(2) * 10
    g = OUT[name]
    g[2].append(tri + sum(len(w) for w in g[0])); g[0].append(X); g[1].append(uv)
    return 1


def band(area, step):
    """a narrow band cut every step metres, square to its direction"""
    w = 2 * area.area / area.length
    x0, y0, x1, y1 = area.bounds
    d = max(w / 6, .03)
    for back in (.40, .30, .15, 0):
        g = np.stack(np.meshgrid(np.arange(x0, x1, d), np.arange(y0, y1, d)), -1).reshape(-1, 2)
        g = g[shapely.contains_xy(area.buffer(-back * w), g)]
        if len(g) > area.length / step:
            break
    if len(g) < 2:
        return [area]
    P = [g[((g - g.mean(0)) ** 2).sum(1).argmax()]]          # one end; from there always the nearest place that is a step away from all others
    while True:
        e = np.linalg.norm(g[:, None] - np.array(P)[None], axis=2)
        ok = e.min(1) >= step
        if not ok.any():
            break
        P.append(g[ok][e[ok].min(1).argmin()])
    if len(P) < 2:
        return [area]
    V = shapely.voronoi_polygons(shapely.MultiPoint(P), extend_to=area)
    return [c for q in V.geoms for c in polys(q.intersection(area)) if c.area > .3 * step * w or c.area > .01]


def unit(role):
    """name of one piece: its surface, and one of three tones"""
    return "stones__" + role + (("", "", "_2", "_3")[R.integers(4)] if role in TONES else "")


def rough(name):
    return UNEVEN[name[8:].rsplit("_", 1)[0] if name[-2:] in ("_2", "_3") else name[8:]]


def polys(g):
    return [g] if g.geom_type == "Polygon" else [q for q in getattr(g, "geoms", []) if q.geom_type == "Polygon"]


def ring(p, step=.05):
    """outline with worn corners, evenly spaced, anticlockwise"""
    q = p.buffer(-GAP, join_style=2)
    r = .015 + .05 * R.random() ** 1.5
    q = max(polys(q.buffer(-r).buffer(r)), key=lambda a: a.area, default=None)
    if q is None or q.area < .008:
        return None
    if R.random() < .35:                                    # a corner broken off
        c = np.array(q.exterior.coords)[R.integers(len(q.exterior.coords))]
        w = max(polys(q.difference(shapely.Point(c).buffer(R.uniform(.03, .07), quad_segs=2))), key=lambda a: a.area, default=q)
        q = w if w.area > .7 * q.area else q
    e = shapely.geometry.polygon.orient(q, 1.0).exterior
    n = max(8, int(e.length / step))
    return np.array([e.interpolate(i / n, normalized=True).coords[0] for i in range(n)])


def turned(P, c, deg):
    a = np.radians(R.uniform(-1, 1) * deg)
    return c + (P - c) @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])


def stone(p, frame, high, name, foot=-.01, ground=None, joint=.016):
    """one block: outline p in the wall plane, high = how far it stands out; ground = heights below a paving slab, which stays flat and straight"""
    o, u, v, n = frame
    P = ring(p) if ground is None else flat_ring(p, joint)
    if P is None:
        return
    t = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
    inn, c = np.stack([-t[:, 1], t[:, 0]], 1), P.mean(0)
    a_, b_ = (.008, .024) if ground is None else (.008, .014)
    if ground is not None:
        P = turned(P, c, rough(name)[2]) + inn * np.sin(np.arange(len(P))[:, None] * 1.7 + 6 * R.random()) * .0015
    P = P + inn * (R.random((len(P), 1)) - .3) * a_         # chipped edges
    rows = [(P, foot), (P, high * .45), (P + inn * a_, high * .80), (P + inn * b_, high * .97)]
    Q = P + inn * b_
    rows += [(c + (Q - c) * s, high * a) for s, a in (() if ground is None else ((.6, 1), (.2, 1)))]
    f1, f2, k = R.random(4) * 6, 9 + 8 * R.random(4), len(P)
    tilt = (R.random(2) - .5) * (.22 if ground is None else 2 * rough(name)[1])
    wave = lambda q: np.sin(q[:, 0] * f2[0] + f1[0]) * np.sin(q[:, 1] * f2[1] + f1[1]) * .011 + np.sin(q[:, 0] * 31 + f1[2]) * np.sin(q[:, 1] * 27 + f1[3]) * .005 + (q - c) @ tilt
    pts = []
    for i, (q, h) in enumerate(rows):
        w = (q - c) @ tilt if ground is not None else 0 if i == 0 else wave(q) * (1 if i > 2 else .6)
        pts.append(np.column_stack([q, h + w * np.ones(k)]))
    if ground is None:                                      # rough face: a net of points inside the rim, about 6 cm apart
        g = np.stack(np.meshgrid(np.arange(Q[:, 0].min(), Q[:, 0].max(), .06), np.arange(Q[:, 1].min(), Q[:, 1].max(), .06)), -1).reshape(-1, 2)
        g = g + (R.random(g.shape) - .5) * .03
        face = Polygon(Q).buffer(0)
        g = g[shapely.contains_xy(face.buffer(-.022), g)]
        rim = np.minimum(shapely.distance(shapely.points(g), face.boundary) / .08, 1) if len(g) else np.zeros(0)
        pts.append(np.column_stack([g, high * (.97 + .10 * rim) + wave(g) + R.uniform(-.004, .004, len(g))]))
        net = np.concatenate([Q, g])
        at = {tuple(q): n_ for n_, q in enumerate(net.round(9).tolist())}
        T_ = np.array([[at.get((round(x, 9), round(y, 9)), -1) for x, y in e.exterior.coords[:3]] for e in shapely.delaunay_triangles(shapely.MultiPoint(net)).geoms])
        T_ = T_[(T_ >= 0).all(1)]
        T_ = T_[shapely.contains_xy(face, net[T_].mean(1))]
        q = net[T_]
        turn_ = (q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 1, 1] - q[:, 0, 1]) * (q[:, 2, 0] - q[:, 0, 0]) < 0
        T_[turn_] = T_[turn_][:, ::-1]
        pts = np.concatenate(pts)
    else:
        pts = np.concatenate(pts + [np.array([[*c, high]])])
    a = np.arange(k)
    b = (a + 1) % k
    tri = [np.concatenate([np.stack([a + i * k, b + i * k, b + (i + 1) * k], 1), np.stack([a + i * k, b + (i + 1) * k, a + (i + 1) * k], 1)]) for i in range(len(rows) - 1)]
    j = (len(rows) - 1) * k
    tri = np.concatenate(tri + [T_ + j if ground is None else np.stack([a + j, b + j, np.full(k, len(rows) * k)], 1)])
    if ground is not None:
        pts[:, 2] += ground(pts[:, :2]) + max(R.uniform(-1, 1) * rough(name)[0], .005 - high - ((P - c) @ tilt).min())      # no two slabs quite level, none dips under the old surface
    X = o + pts[:, :1] * u + pts[:, 1:2] * v + pts[:, 2:] * n
    X[:, :2] = np.clip(X[:, :2], -HALF + .002, HALF - .002)
    d = np.concatenate([np.full(k, -(high - foot)), np.full(k, -high * .55), np.full(k, -.01), np.zeros(len(pts) - 3 * k)])      # sides carry the picture on, without stretching
    uv = pts[:, :2] + np.concatenate([inn] * 3 + [np.zeros((len(pts) - 3 * k, 2))]) * d[:, None]
    uv = (uv if R.random() < .5 else -uv) + R.random(2) * 10      # metres; every stone shows another part of the picture
    g = OUT[name]
    g[2].append(tri + sum(len(q) for q in g[0])); g[0].append(X); g[1].append(uv)


def flat_ring(p, joint):
    q = max(polys(p.buffer(-joint / 2, join_style=2)), key=lambda a: a.area, default=None)
    if q is None or q.area < .01:
        return None
    e = shapely.geometry.polygon.orient(q.simplify(.002), 1.0).segmentize(.2).exterior
    return np.array(e.coords[:-1])


def tone():
    return "stones__" + "aaabbc"[R.integers(6)]


def warp(p):
    """courses that are not drawn with a ruler"""
    f = lambda a: np.column_stack([a[:, 0] + .018 * np.sin(a[:, 1] * 9 + a[:, 0] * 2), a[:, 1] + .024 * np.sin(a[:, 0] * 1.9) + .012 * np.sin(a[:, 0] * 5.3 + a[:, 1] * 4)])
    return shapely.transform(p.segmentize(.12), f)


def courses(area, frame):
    if area.is_empty:
        return
    x0, z0, x1, z1 = area.bounds
    shapely.prepare(area)
    z, n = z0, 0
    while z < z1 - .02:
        h = R.uniform(.17, .38)
        h = z1 - z if z1 - z - h < .16 else h
        x = x0 - R.random() * .5
        while x < x1:
            w = R.uniform(.24, .85)
            parts = [box(x, z, x + w, z + h)]
            if h > .28 and w > .4 and R.random() < .18:     # now and then two flat stones instead of one
                m = h * R.uniform(.4, .6)
                parts = [box(x, z, x + w, z + m), box(x, z + m, x + w, z + h)]
            for q in parts:
                for c in polys(warp(q).intersection(area)):
                    if c.area > .012:
                        stone(c, frame, R.uniform(.02, .09), tone()); n += 1
            x += w
        z += h
    return n


SITE = glb(os.path.join(SRC, "site.glb"))
T = SITE.get("site__bridge", np.zeros((0, 3, 3)))
nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
A = np.linalg.norm(nn, axis=1) / 2
T, nn = T[A > 1e-6], nn[A > 1e-6] / (2 * A[A > 1e-6][:, None])
up = np.abs(nn[:, 2]) < .02
road = 0 if not len(T) else np.median(T[(nn[:, 2] > .99)][:, :, 2].min(1)[T[nn[:, 2] > .99][:, :, 2].max(1) < T[..., 2].max() - .5])      # top of the slab under the parapets
off = (nn * T[:, 0]).sum(1)
todo = set(np.flatnonzero(up))
faces = []
while todo:                                                 # flat upright faces: same direction within 1 degree, same plane within 6 cm
    i = max(todo, key=lambda q: np.linalg.norm(np.cross(T[q][1] - T[q][0], T[q][2] - T[q][0])))
    high = T[i][:, 2].min() > road - .1
    k = [j for j in todo if nn[j] @ nn[i] > .9998 and abs(off[j] - off[i]) < .06 and (T[j][:, 2].min() > road - .1) == high]
    todo -= set(k)
    n = nn[i] * [1, 1, 0]
    n /= np.linalg.norm(n)
    u = np.array([-n[1], n[0], 0])
    P = unary_union([Polygon(np.stack([T[j] @ u, T[j][:, 2]], 1)).buffer(1e-3) for j in k]).buffer(-1e-3)
    faces.append((P, high, u, n, max((T[j] @ n).max() for j in k)))
count = 0
for P, high, u, n, d in faces:
    if P.area < .3 or not high and P.bounds[2] - P.bounds[0] < 8:      # sides of the piers stay as they are
        continue
    frame = (n * d, u, np.array([0, 0, 1.0]), n)
    x0, z0, x1, z1 = P.bounds
    if high:
        count += courses(P.intersection(box(x0, z0, x1, z1 - .11)), frame)
        continue
    rings = []
    for q in polys(box(x0, z0, x1, z1).difference(P.buffer(.01))):
        e = np.array(q.buffer(.01).simplify(.004).exterior.coords)
        if q.area < 2 or q.bounds[3] > z1 - .3:
            continue
        L = LineString(e)                                   # the opening: from the foot at one side over the crown to the other
        s = [L.interpolate(t) for t in np.arange(0, L.length, .02)]
        s = np.array([(a.x, a.y) for a in s])
        s = s[(s[:, 1] > LOW) & (s[:, 0] > x0 + .03) & (s[:, 0] < x1 - .03)]
        s = s[np.argsort(-np.arctan2(s[:, 1] - LOW + .01, s[:, 0] - (q.bounds[0] + q.bounds[2]) / 2))]
        L = LineString(s)
        m = max(3, int(round(L.length / .30)))
        at = [np.array(L.interpolate(i / m, normalized=True).coords[0]) for i in range(m + 1)]
        nr = []
        for i in range(m + 1):
            a, b = (np.array(L.interpolate(np.clip(i / m + e_, 0, 1), normalized=True).coords[0]) for e_ in (-.03, .03))
            g = b - a
            g = np.array([-g[1], g[0]]) / np.linalg.norm(g)
            nr.append(g)
        for i in range(m):
            r = .48
            v = Polygon([at[i], at[i + 1], at[i + 1] + nr[i + 1] * r, at[i] + nr[i] * r]).buffer(0)
            for w in polys(v.intersection(P)):
                if w.area > .02 and not any(w.intersection(b_).area > .3 * w.area for b_ in rings):
                    stone(w, frame, R.uniform(.05, .075), "stones__" + "ab"[R.integers(2)]); rings.append(w); count += 1
    count += courses(P.intersection(box(x0, LOW, x1, z1)).difference(unary_union(rings).buffer(.004)) if rings else P.intersection(box(x0, LOW, x1, z1)), frame)
top = T[(nn[:, 2] > .99) & (T[:, :, 2].min(1) > road + .5)]
for q in polys(unary_union([Polygon(t[:, :2]).buffer(1e-3) for t in top])) if len(top) else []:      # cap stones
    if not q.buffer(-.6).is_empty:                          # wider than 1.2 m = the sloping road, not a parapet (Tabak bridge, 29 Dec: slabs lay across the whole road)
        print("no cap stones on a surface of %.0f m2" % q.area)
        continue
    m = q.minimum_rotated_rectangle.exterior.coords
    a, b, c = (np.array(m[i]) for i in range(3))
    a, b, c = (a, b, c) if np.linalg.norm(b - a) > np.linalg.norm(c - b) else (b, c, np.array(m[3]))
    u, v = (b - a) / np.linalg.norm(b - a), (c - b) / np.linalg.norm(c - b)
    u, v = np.append(u, 0), np.append(v, 0)
    n = np.cross(u, v)
    if n[2] < 0:
        a, v, n = a + (c - b), -v, -n
    ln, wd, z = np.linalg.norm(b - a), np.linalg.norm(c - b), top[..., 2].max() - .11
    cut = np.concatenate([[-.03], np.cumsum(np.full(int(round(ln / .75)), ln / round(ln / .75)))[:-1] + R.uniform(-.06, .06, int(round(ln / .75)) - 1), [ln + .03]])
    for i in range(len(cut) - 1):
        stone(box(cut[i], -.03, cut[i + 1], wd + .03), (np.array([*a, z]), u, v, n), .15 + R.uniform(-.006, .006), "stones__cap", 0); count += 1

# ---- paving slabs
def solve(T, P):
    """height and distance outside (barycentric) of points P over triangles T"""
    a, b, c = T[:, 0], T[:, 1], T[:, 2]
    d = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1])
    x, y = P[:, None, 0] - a[:, 0], P[:, None, 1] - a[:, 1]
    s = (x * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * y) / d
    t = ((b[:, 0] - a[:, 0]) * y - x * (b[:, 1] - a[:, 1])) / d
    return a[:, 2] + s * (b[:, 2] - a[:, 2]) + t * (c[:, 2] - a[:, 2]), -np.minimum(np.minimum(s, t), 1 - s - t) * np.sqrt(np.abs(d))


HALF = max(np.abs(t[..., :2]).max() for t in SITE.values())
for role, (lx, ly, joint) in PAVE.items():
    T = SITE.get("site__" + role)
    if T is None:
        continue
    nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    T = T[(nn[:, 2] > .9 * np.linalg.norm(nn, axis=1)) & (nn[:, 2] > 1e-5)]
    lab = np.arange(len(T))                                 # pieces that meet at one height belong together; a step between them parts them
    for i in range(len(T)):
        z, far = solve(T, np.concatenate([T[i], T[i].mean(0)[None]]))
        for j in np.flatnonzero(((far < .01) & (np.abs(z - np.append(T[i][:, 2], T[i][:, 2].mean())[:, None]) < .03)).any(0)):
            lab[lab == lab[j]] = lab[i]
    for g in np.unique(lab):
        t = T[lab == g]

        def ground(P, t=t):
            z, far = solve(t, a + P[:, :1] * u + P[:, 1:] * np.array([-u[1], u[0]]))      # P in the direction of the slabs
            return z[np.arange(len(P)), far.argmin(1)]
        area = unary_union([Polygon(q[:, :2]).buffer(1e-3) for q in t]).buffer(-1e-3)
        E = [(np.array(a), np.array(b)) for q in polys(area.simplify(.03)) for a, b in zip(q.exterior.coords[:-1], q.exterior.coords[1:])]      # slabs run along the longest edge that is no cut of the block
        a, b = max(E, key=lambda e: np.linalg.norm(e[1] - e[0]) * (1e-3 if (np.abs(np.abs(np.array(e)) - HALF) < .05).all(0).any() else 1))
        u = (b - a) / np.linalg.norm(b - a)
        area = affine_transform(area, [u[0], u[1], -u[1], u[0], -a @ u, -(a[1] * u[0] - a[0] * u[1])])
        frame = (np.array([*a, 0.0]), np.array([*u, 0.0]), np.array([-u[1], u[0], 0.0]), np.array([0, 0, 1.0]))
        print("%s piece %.1f m2: slabs along an edge of %.1f m at %.0f deg" % (role, area.area, np.linalg.norm(b - a), np.degrees(np.arctan2(u[1], u[0])) % 180))
        shapely.prepare(area)
        x0, y0, x1, y1 = area.bounds
        if lx == "strip":
            for c in band(area, ly):
                count += small(c, frame, unit(role), joint, ground)
            continue
        if lx == "setts":                                   # old stone setts: courses and lengths change
            y = y0
            while y < y1:
                h, x = ly * R.uniform(.8, 1.25), x0 - .2 * R.random()
                while x < x1:
                    w = R.uniform(.11, .25)
                    q = box(x, y, x + w, y + h)
                    if area.intersects(q):
                        for c in [q] if area.contains(q) else polys(q.intersection(area)):
                            if c.area > 1e-3:
                                count += small(c, frame, unit(role), joint, ground)
                    x += w
                y += h
            continue
        fine = role == "pavers"
        for r in range(int(np.floor(y0 / ly)), int(np.ceil(y1 / ly))):
            off = R.random() if role == "deck" else .5 * ((r + (role == "pavers")) % 2)
            for k in range(int(np.floor(x0 / lx)) - 1, int(np.ceil(x1 / lx)) + 1):
                q = box((k + off) * lx, r * ly, (k + 1 + off) * lx, (r + 1) * ly)
                if not area.intersects(q):
                    continue
                for c in [q] if area.contains(q) else polys(q.intersection(area)):
                    if c.area > (8e-4 if fine or role == "deck" else .015):
                        if role in ("quay", "terrace", "paving"):
                            stone(c, frame, RAISE, unit(role), 0, ground, joint); count += 1
                        else:
                            count += small(c, frame, unit(role), joint, ground, (((k + .5 + off) * lx, (r + .5) * ly), JOINT[r % 10] / 1024 * 1.5) if fine else None)

# ---- glb: y up, as the other parts
B, views, accs, meshes, nodes = b"", [], [], [], []
for name, (P, U, I) in OUT.items():
    if not P:
        continue
    P, U, I = np.concatenate(P), np.concatenate(U), np.concatenate(I)
    row = {}
    for key, a, typ, kind, target in (("POSITION", np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1).astype("<f4"), "VEC3", 5126, 34962), ("TEXCOORD_0", np.stack([U[:, 0], 1 - U[:, 1]], 1).astype("<f4"), "VEC2", 5126, 34962), ("I", I.astype("<u4").ravel(), "SCALAR", 5125, 34963)):
        views.append({"buffer": 0, "byteOffset": len(B), "byteLength": a.nbytes, "target": target})
        q = {"bufferView": len(views) - 1, "componentType": kind, "count": len(a), "type": typ}
        if key == "POSITION":
            q["min"], q["max"] = a.min(0).tolist(), a.max(0).tolist()
        accs.append(q); row[key] = len(accs) - 1; B += a.tobytes()
    i = row.pop("I")
    meshes.append({"name": name, "primitives": [{"attributes": row, "indices": i}]}); nodes.append({"name": name, "mesh": len(meshes) - 1})
    print("%s: %d triangles" % (name, len(I)))
J = json.dumps({"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": list(range(len(nodes)))}], "nodes": nodes, "meshes": meshes, "accessors": accs, "bufferViews": views, "buffers": [{"byteLength": len(B)}]}).encode()
J += b" " * (-len(J) % 4)
with open(os.path.join(SRC, "stones.glb"), "wb") as f:
    f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(J) + len(B)) + struct.pack("<II", len(J), 0x4E4F534A) + J + struct.pack("<II", len(B), 0x004E4942) + B)
print("%d stones, %d wall faces, %.0f MB" % (count, len(faces), len(B) / 1e6))
