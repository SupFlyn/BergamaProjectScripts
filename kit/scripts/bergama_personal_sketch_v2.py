# -*- coding: utf-8 -*-
"""bergama_personal_sketch_v2.py (2 Jan 2027): pages 2 to 5 of the personal diagrams, after Aras's remarks of 2 Jan 2027 00:58:
space interaction as a hand drawn plan, soft clouds and people for what happens AROUND the building, mood board with sharp material scans.
  python bergama_personal_sketch_v2.py --building hub|begum|n6 --what interaction,clouds,users,mood --site site2.pkl --textures DIR --files /mnt/project-files --canopies canopy_roofs.json --basemap basemap_layers.json --out DIR
Places, words, clouds, pictures = personal_sketch_v2.json. Works when the log ends with "RESULT ok"."""
import io, json, math, os, pickle
import cv2
import numpy as np
import pymupdf as fitz
from PIL import Image
from scipy import ndimage as nd
from shapely.geometry import Point, Polygon, LineString, box
from shapely.ops import unary_union

import bergama_personal_sheet_diagrams_v1 as V1
import bergama_river_link_v1 as RL
import bergama_room_diagrams_v1 as R1

Image.MAX_IMAGE_PIXELS = None
arg, log, MM = R1.arg, R1.log, R1.MM
DATA = R1.load("personal_sketch_v2.json")
C_ = DATA["colours"]
rgb = V1.rgb
c1 = lambda h: tuple(rgb(h) / 255)
INK, W = (0.16, 0.15, 0.14), 420.0
HAND = fitz.Font(fontfile=os.path.join(R1.DATA, "fonts", "PatrickHandSC-Regular.ttf"))
parts = lambda g: [q for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon" and not q.is_empty]


class Page:
    def __init__(s, w, h):
        s.w, s.h, s.doc = w, h, fitz.open()
        s.pg = s.doc.new_page(width=w * MM, height=h * MM)

    def path(s, P, col=None, w=.5, fill=None, close=False, op=1.0, dash=None):
        P = [fitz.Point(x * MM, y * MM) for x, y in P]
        h = s.pg.new_shape()
        h.draw_polyline(P)
        h.finish(color=col, fill=fill, width=w * MM if col else 0, closePath=close, lineCap=1, lineJoin=1, stroke_opacity=op, fill_opacity=op, dashes=dash)
        h.commit()

    def image(s, a, x, y, w, h, q=None):
        b = io.BytesIO()
        a = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        a.save(b, "JPEG", quality=q, subsampling=0) if q else a.save(b, "PNG")
        s.pg.insert_image(fitz.Rect(x * MM, y * MM, (x + w) * MM, (y + h) * MM), stream=b.getvalue())

    def word(s, t, x, y, mm, col=INK, turn=0, bold=.055):
        """hand lettering, middle at x y, mm = height of the capitals; several lines with |; a thin stroke of its own colour makes it bolder"""
        size = mm / .70 * MM
        L = t.split("|")
        for i, l in enumerate(L):
            w = HAND.text_length(l, size)
            o = fitz.Point(x * MM - w / 2, y * MM + mm * MM / 2 + (i - (len(L) - 1) / 2) * mm * 1.28 * MM)
            tw = fitz.TextWriter(s.pg.rect, color=col)
            tw.append(o, l, font=HAND, fontsize=size)
            m = (fitz.Point(x * MM, y * MM), fitz.Matrix(turn))
            tw.write_text(s.pg, color=col, morph=m)
            for a in range(6):
                d = fitz.Point(math.cos(a * math.pi / 3), math.sin(a * math.pi / 3)) * size * bold * .3
                t2 = fitz.TextWriter(s.pg.rect, color=col)
                t2.append(o + d, l, font=HAND, fontsize=size)
                t2.write_text(s.pg, color=col, morph=m)

    def size(s, t, mm):
        L = t.split("|")
        return max(HAND.text_length(l, mm / .70) for l in L), mm * (1 + 1.28 * (len(L) - 1))

    def save(s, f):
        s.doc.save(f, garbage=4, deflate=True)
        s.pg.get_pixmap(dpi=110).save(f[:-4] + ".png")
        log("%s: %.0f x %.0f mm, %.1f MB" % (os.path.basename(f), s.w, s.h, os.path.getsize(f) / 1e6))


rng = np.random.default_rng(11)


def hand(P, close=False, a=.45, step=2.2):
    """a line as the hand draws it: even steps, slow drift to both sides, soft corners"""
    P = np.asarray(P, float)
    if close and np.hypot(*(P[0] - P[-1])) > 1e-6:
        P = np.vstack([P, P[:1]])
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    n = max(6, int(s[-1] / step))
    t = np.linspace(0, s[-1], n + 1)
    Q = np.column_stack([np.interp(t, s, P[:, i]) for i in (0, 1)])
    d = nd.gaussian_filter1d(rng.normal(size=(n + 1, 2)), 2.5, axis=0, mode="wrap" if close else "nearest") * a * 3.0
    Q = nd.gaussian_filter1d(Q, .7, axis=0, mode="nearest") + d
    if close:
        Q[-1] = Q[0]
    return Q


def thin(m):
    """the middle line of a band (Zhang and Suen 1984)"""
    m = np.pad(m, 1).astype(np.uint8)
    while True:
        n0 = m.sum()
        for k in (0, 1):
            P = [np.roll(m, d, (0, 1)) for d in ((1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1))]
            B = sum(P)
            T = sum((P[i] == 0) & (P[(i + 1) % 8] == 1) for i in range(8))
            a, b = (P[0] & P[2] & P[4], P[2] & P[4] & P[6]) if k == 0 else (P[0] & P[2] & P[6], P[0] & P[4] & P[6])
            m = m & ~((m == 1) & (B >= 2) & (B <= 6) & (T == 1) & (a == 0) & (b == 0)).astype(np.uint8)
        if m.sum() == n0:
            return m[1:-1, 1:-1] > 0


def edge(P, a=.3, step=3.0):
    """a closed line with its corners kept: every side a little crooked, the corners a little off"""
    P = np.asarray(P, float)[:-1]
    P = P + rng.normal(size=P.shape) * a * .35
    L = []
    for u, v in zip(P, np.roll(P, -1, 0)):
        n = max(1, int(np.hypot(*(v - u)) / step))
        t = np.linspace(0, 1, n + 1)[:-1, None]
        d = np.array((-(v - u)[1], (v - u)[0])) / max(np.hypot(*(v - u)), 1e-9)
        w = nd.gaussian_filter1d(rng.normal(size=n + 1), 1.5) * a if n > 2 else np.zeros(n + 1)
        w[0] = 0
        L.append(u + (v - u) * t + d * w[:n, None])
    L = np.concatenate(L)
    return np.vstack([L, L[:1]])


class Site:
    """one building with its surroundings: masterplan units -> page mm"""
    def __init__(s, key, top=26.0, side=8.0, foot=8.0):
        s.O, s.S, s.PL = DATA["buildings"][key], pickle.load(open(arg("--site"), "rb"))[key], RL.PLACE[key]
        s.D = R1.load("rooms_%s.json" % key)
        X0, Y0, X1, Y1 = s.win = s.O["win"]
        s.k = (W - 2 * side) / (X1 - X0)
        s.o = np.array((X0 - side / s.k, Y0 - top / s.k))
        s.H = (Y1 - Y0) * s.k + top + foot
        r = math.radians(s.PL["rot"])
        s.Ro, s.inv = np.array(((math.cos(r), -math.sin(r)), (math.sin(r), math.cos(r)))), np.linalg.inv(RL.Z.M)
        plan = lambda q: ((np.asarray(q, float) + s.PL["offset"]) @ s.Ro.T + s.PL["origin"] - RL.Z.E0) @ s.inv.T
        s.on = lambda q: (np.asarray(q, float)[..., :2] - s.o) * s.k
        s.pt = lambda q: s.on(plan(np.array([q[1:]]))[0]) if q[0] == "m" else s.on(q)
        s.mm = lambda g: unary_union([Polygon(s.on(np.array(q.exterior.coords)), [s.on(np.array(c.coords)) for c in q.interiors]).buffer(0) for q in parts(g)])
        # a plot: ["m", x0, y0, x1, y1] in metres of the building, or [layer, y from, y to, x from, x to] out of the masterplan
        s.plot = lambda n: [Polygon(s.on(plan(np.array(box(*n[1:]).exterior.coords))))] if n[0] == "m" else [s.mm(g.buffer(.8)).buffer(0) for g in s.S.get(n[0], []) if n[1] <= g.centroid.y < n[2] and n[3] <= g.centroid.x < n[4]]
        s.U = lambda *n: s.mm(unary_union([g.buffer(0) for l in n for g in s.S.get(l, [])]))
        f = lambda f: [Polygon(s.on(plan(np.array(Polygon(d["rings"][0]).exterior.coords)))) for d in s.D["decks"] if d["floor"] == f] + [Polygon(s.on(plan(np.array(box(*q["rect"]).exterior.coords)))) for q in s.D["rooms"] if q["floor"] == f]
        s.floor = [unary_union(f(i)).buffer(.9, join_style=2).buffer(-.6, join_style=2) for i in (0, 1)]
        s.house = unary_union(s.floor).buffer(-1.0, join_style=2).buffer(2.2, join_style=2).buffer(-1.2, join_style=2)
        # the piece of land as one soft shape
        x0, y0, x1, y1 = side, top, W - side, s.H - foot
        t = np.linspace(0, 2 * math.pi, 241)
        n = 3.6
        e = lambda v: np.sign(v) * np.abs(v) ** (2 / n)
        q = np.random.default_rng(DATA["seed"][key])
        w = sum(q.normal() * np.sin(j * t + q.uniform(0, 6.3)) * 1.6 / j for j in range(2, 7))
        s.land = Polygon(np.column_stack([(x0 + x1) / 2 + e(np.cos(t)) * ((x1 - x0) / 2 - 3 + w), (y0 + y1) / 2 + e(np.sin(t)) * ((y1 - y0) / 2 - 3 + w)])).buffer(0)
        if not s.land.buffer(-4).contains(s.house):
            R1.FLAGS.append("the building leaves the drawn land")
        r_ = lambda g, b: g.buffer(-b * .6).buffer(b * 1.6).buffer(-b)
        s.water = r_(s.U("su_outline").intersection(s.land), 1)
        s.lawn = r_(s.U("lawn").intersection(s.land.buffer(-1.2)).difference(s.house.buffer(s.O.get("apron", 4.0), join_style=2)), 2.6)
        s.canopy = []
        for c in json.load(open(arg("--canopies")))["canopies"]:
            N = s.on((np.array(c["nodes"])[:, :2] - RL.Z.E0) @ s.inv.T)
            if s.land.contains(Point(*N.mean(0))):
                s.canopy.append([N[t["nodes"]] for t in c["panels"]])


def interaction(key, out):
    s = Site(key)
    O, p, px = s.O, Page(W, s.H), 8
    hh, ww = int(s.H * px), int(W * px)
    C = np.full((hh, ww, 3), 255.0)
    q = np.random.default_rng(3)
    cloud = nd.zoom(q.normal(size=(int(s.H / 9) + 4, int(W / 9) + 4)), 9 * px, order=3)[:hh, :ww]
    fine = nd.gaussian_filter(q.normal(size=(hh, ww)), 1.1)

    def wash(g, col, a=1.0, rim=.13, spots=.055):
        """watercolour: blotches, a darker rim, paper grain"""
        m = np.zeros((hh, ww), np.uint8)
        for v in parts(g):
            cv2.fillPoly(m, [np.round(np.array(c.coords) * px).astype(np.int32) for c in [v.exterior] + list(v.interiors)], 255)
        d = nd.distance_transform_edt(m)
        t = np.clip(1 - d / (1.5 * px), 0, 1) ** 1.5 * rim + np.clip(cloud, -1.6, 1.6) * spots * .42 + fine * .04
        e = (np.clip(d / 2.5, 0, 1) * a)[:, :, None]
        C[:] = C * (1 - e) + np.clip(rgb(col) * (1 - t)[:, :, None], 0, 255) * e
    wash(s.land, C_["path"], rim=.05, spots=.02)
    road, town = s.U("araba_yolu").intersection(s.land), s.U("existing_buildings", "evler").intersection(s.land)
    for g, c in ((road, "E3DFD8"), (town, "D9D3CA")):
        if not g.is_empty:
            wash(g, c, spots=.02)
    wash(s.water, C_["water"], rim=.16, spots=.07)
    wash(s.lawn, C_["lawn"], rim=.20, spots=.085)
    for v in O.get("fields", []):                                    # lawns with a use of their own, in a warmer green
        g = max([l for l in parts(s.lawn)], key=lambda l: l.intersection(Point(*s.pt(v)).buffer(6)).area)
        wash(g, C_["field"], rim=.15)
    deck = s.U(*O["deck"]).intersection(s.land)
    steps = [g for n in ("begum_su_merdiven", "basamak") for v in s.S.get(n, []) for g in parts(s.mm(v).intersection(s.land)) if g.area > 1]
    if not deck.is_empty:
        wash(deck.buffer(-.4).buffer(.9), C_["deck"])
    wash(unary_union([g.buffer(.3) for g in steps]), C_["deck"])
    for L, c in O.get("plots", []):
        for n in L:
            wash(unary_union(s.plot(n)).intersection(s.land), C_[c])
    words = []
    for w in O["words"]:
        x, y = s.on(w[1])
        b = p.size(w[0], w[2])
        words.append(box(x - b[0] / 2 - 2, y - b[1] / 2 - 2, x + b[0] / 2 + 2, y + b[1] / 2 + 2))
    sign = unary_union(words)
    for w, b in zip(O["words"], words):                               # a pale spot of paint under a word that stands on a busy place
        if len(w) > 5:
            v = np.array(b.buffer(2.5).exterior.coords)
            wash(Polygon(hand(v, True, .5, 5)).buffer(3).intersection(s.land.buffer(-3)), C_[w[5]], rim=.06, spots=.03)
    p.image(C, 0, 0, W, s.H, 93)
    dark, brown, blue = c1(C_["leaf_line"]), c1(C_["brown"]), c1(C_["wave"])
    for g in parts(s.lawn):                                          # the green line inside the lawn, lifted off the paper here and there
        for v in parts(g.buffer(-1.3)):
            if v.area < 25:
                continue
            L = hand(v.exterior.coords, True, .35)
            i, n = 0, len(L)
            while i < n - 2:
                j = min(n, i + int(q.integers(14, 46)))
                p.path(L[i:j], dark, .55, op=.85)
                i = j + int(q.integers(1, 5))
    # trees: round dabs of paint where the masterplan has crowns
    A, ck, co = s.S["crowns"]
    free = s.lawn.buffer(-2.0).difference(unary_union([sign.buffer(1.5), deck, s.house.buffer(5)] + [Polygon(t).buffer(1.5) for c in s.canopy for t in c]))
    plots = [s.mm(g).buffer(3) for L, _c in O.get("plots", []) for n in L for g in s.S.get(n[0], [])] + [g.buffer(3) for L, _c in O.get("plots", []) for n in L if n[0] == "m" for g in s.plot(n)]
    free = free.difference(unary_union(plots)) if plots else free
    way = unary_union([LineString([s.pt(v) for v in P]).buffer(4) for P in O["links"]])
    free = free.difference(way)
    from shapely.prepared import prep
    F, T = prep(free), []
    x0, y0, x1, y1 = s.land.bounds
    for _ in range(14000):
        x, y = q.uniform(x0, x1), q.uniform(y0, y1)
        if not F.contains(Point(x, y)):
            continue
        u = (np.array((x, y)) / s.k + s.o - co) / ck
        i, j = int(u[1]), int(u[0])
        if not (0 <= i < A.shape[0] and 0 <= j < A.shape[1]) or A[i, j] < 60:
            continue
        r = q.uniform(2.6, 5.4)
        if all(math.hypot(x - a, y - b) > .72 * (r + c) for a, b, c in T):
            T.append((x, y, r))
    for x, y, r in T:
        a = np.linspace(0, 2 * math.pi, 26)
        w = r * (1 + .05 * np.sin(3 * a + q.uniform(0, 6)) + .03 * np.sin(5 * a + q.uniform(0, 6)))
        ring = np.column_stack([x + w * np.cos(a), y + w * np.sin(a)])
        p.path(ring + (.5, .7), None, 0, c1(C_["tree_dark"]), True, .30)
        p.path(ring, None, 0, c1(C_["tree"] if q.random() < .6 else C_["tree_2"]), True, .72)
        if r > 4:
            p.path(np.column_stack([x + .66 * r * np.cos(a[14:20]), y + .66 * r * np.sin(a[14:20])]), c1(C_["tree_dark"]), .3, op=.5)
    # boards of the decks, treads of the steps
    for g in parts(deck):
        if g.area < 12:
            continue
        e = np.array(g.minimum_rotated_rectangle.exterior.coords)
        l = [np.hypot(*(e[i + 1] - e[i])) for i in (0, 1)]
        u, v = (e[1] - e[0], e[2] - e[1]) if l[0] > l[1] else (e[2] - e[1], e[0] - e[1])
        o, n = (e[0] if l[0] > l[1] else e[1]), int(max(l) / 3.0)
        for i in range(1, n):
            h = LineString([o + u * i / n - v * .1, o + u * i / n + v * 1.1]).intersection(g)
            for m in getattr(h, "geoms", [h]):
                if m.length > 1:
                    p.path(np.array(m.coords), brown, .25, op=.6)
        p.path(edge(g.exterior.coords, .25), brown, .55)
    for g in steps:
        p.path(edge(g.exterior.coords, .15), brown, .4)
    for L, c in O.get("plots", []):
        for n in L:
            if n[0] == "m":                                          # field: outline and rows
                v = s.plot(n)[0]; c_ = np.array(v.exterior.coords)[:4]; u = (c_[1] - c_[0], c_[3] - c_[0]); k = 0 if math.hypot(*u[0]) > math.hypot(*u[1]) else 1
                p.path(edge(v.exterior.coords, .15), c1(C_[c + "_line"]), .4)
                m = max(2, round(math.hypot(*u[1 - k]) / 2.6))
                for i in range(1, m):
                    a_ = c_[0] + u[1 - k] * i / m; p.path(edge([a_ + u[k] * .06, a_ + u[k] * .94], .12), c1(C_[c + "_line"]), .2)
                continue
            for g in s.S.get(n[0], []):
                if n[1] <= g.centroid.y < n[2] and n[3] <= g.centroid.x < n[4]:
                    for v in parts(s.mm(g)):
                        if v.area > 2 and s.land.contains(v):
                            p.path(edge(v.exterior.coords, .15), c1(C_[c + "_line"]), .4 if v.area > 40 else .22)
    for v in parts(s.water):
        sh = v.exterior.difference(s.land.exterior.buffer(1))
        for l in getattr(sh, "geoms", [sh]):
            if l.length > 15:
                p.path(hand(l.coords, False, .3), brown, .5, op=.55)
    for x, y in O["waves"]:
        x, y = s.on((x, y))
        for i, (dx, ln) in enumerate(((0, 30), (9, 20), (3, 13))):
            t = np.linspace(0, 1, 34)
            p.path(np.column_stack([x + dx + t * ln, y + i * 4.2 + 1.25 * np.sin(t * ln / 8.5 * 2 * math.pi)]), blue, .75)
    # cycle path, one thick line
    m = np.zeros((hh, ww), np.uint8)
    for v in parts(s.U("bisiklet_yolu").buffer(1.6).buffer(-.9)):
        cv2.fillPoly(m, [np.round(np.array(c.coords) * px).astype(np.int32) for c in [v.exterior] + list(v.interiors)], 255)
    m = thin(m > 0)
    d = nd.gaussian_filter(nd.distance_transform_edt(~m) / px, 1.5)
    rose = c1(C_["bike"])
    for lim, c in ((2.3, (1, 1, 1)), (1.35, rose)):
        L, hi = cv2.findContours((d < lim).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
        g = unary_union([Polygon(l[:, 0]).buffer(0) for l, h in zip(L, hi[0]) if h[3] < 0 and len(l) > 60]).difference(unary_union([Polygon(l[:, 0]).buffer(0) for l, h in zip(L, hi[0]) if h[3] >= 0 and len(l) > 60]))
        g = unary_union([Polygon(np.array(v.exterior.coords) / px, [np.array(r.coords) / px for r in v.interiors]) for v in parts(g)]).intersection(s.land)
        for v in parts(g):
            h = p.pg.new_shape()
            for r_ in [v.exterior] + list(v.interiors):
                h.draw_polyline([fitz.Point(x * MM, y * MM) for x, y in np.array(r_.simplify(.04).coords)])
            h.finish(color=None, fill=c, even_odd=True, closePath=True)
            h.commit()
    # the building, its first floor lighter where it bridges the way, canopies as crossed squares
    for v in parts(s.house):
        p.path(np.array(v.exterior.coords) + (1.3, 1.6), None, 0, c1("6B5440"), True, .28)
        p.path(edge(v.exterior.coords, .2), c1(C_["house_line"]), .8, c1(C_["house"]), True)
    for g in parts(s.floor[1].difference(s.floor[0].buffer(.6, join_style=2)).buffer(-.8, join_style=2).buffer(.8, join_style=2)):
        if g.area < 45:
            continue
        p.path(edge(g.exterior.coords, .12), c1(C_["house_line"]), .45, c1(C_["house_2"]), True)
    r0 = s.house.bounds
    for i in range(int((r0[2] - r0[0] + r0[3] - r0[1]) / 3.2)):       # pencil strokes over the roof
        a = r0[0] + i * 3.2
        h = LineString([(a, r0[1]), (a - (r0[3] - r0[1]), r0[3])]).intersection(s.house.buffer(-.8))
        for m in getattr(h, "geoms", [h]):
            if m.length > 2 and q.random() < .8:
                p.path(hand(m.coords, False, .1), c1(C_["house_line"]), .2, op=.35)
    for c in s.canopy:
        for t in c:
            p.path(t, brown, .32, (1, .995, .98), True)

    def link(P, col, mm, heads=(1, 1)):
        P = V1.smooth([s.pt(v) if not isinstance(v[0], str) or v[0] == "m" else v for v in P])
        L = hand(P, False, .35, 3)
        L[0], L[-1] = P[0], P[-1]
        H_ = [(L[0], L[3] - L[0]), (L[-1], L[-4] - L[-1])]
        for c, w in (((1, 1, 1), mm + 1.8), (col, mm)):
            p.path(L, c, w)
            for on_, (a, d) in zip(heads, H_):
                if on_:
                    d = d / np.hypot(*d)
                    n = np.array((-d[1], d[0]))
                    p.path([a + d * mm * 2.9 + n * mm * 2.1, a, a + d * mm * 2.9 - n * mm * 2.1], c, w)
    for P in O["links"]:
        link(P, c1(C_["link"]), 2.0)
    m = s.land.exterior                                              # outer line: green round the land, thick arrow along the green side
    e = np.array(s.land.buffer(1.6).exterior.coords)
    p.path(hand(e, True, .35), c1(C_["leaf_line"]), .9)
    ring = np.array(s.land.buffer(6.5).exterior.coords)
    for a, b in O["buffer"]:
        a, b = s.on((a, 0))[0], s.on((b, 0))[0]
        top = np.array([v for v in ring if v[1] < s.land.centroid.y and a < v[0] < b])
        L = hand(top[np.argsort(top[:, 0])], False, .5, 4)
        c, w = c1(C_["buffer"]), 3.0
        p.path(L, c, w)
        for o, d in ((L[0], L[3] - L[0]), (L[-1], L[-4] - L[-1])):
            d = d / np.hypot(*d)
            n = np.array((-d[1], d[0]))
            p.path([o + d * 8 + n * 5.5, o, o + d * 8 - n * 5.5], c, w)
    for t, x, h, c in O["above"]:
        p.word(t.upper(), s.on((x, 0))[0], 8.5, h, c1(C_[c]))
    for w in O["words"]:
        x, y = s.on(w[1])
        p.word(w[0].upper(), x, y, w[2], c1(C_[w[3]]), w[4])
        if w[0] == "Cycle path":                                     # little strokes that make it lively
            b = p.size(w[0].upper(), w[2])[0] / 2 + 3
            for sg in (-1, 1):
                for a in (-35, 0, 35):
                    r = math.radians(a)
                    u = np.array((math.cos(r) * sg, math.sin(r)))
                    o = np.array((x + sg * b, y))
                    t = math.radians(-w[4])
                    f = lambda v: np.array((x, y)) + np.array(((math.cos(t), -math.sin(t)), (math.sin(t), math.cos(t)))) @ (v - (x, y))
                    p.path([f(o + u * 1), f(o + u * 4.2)], c1(C_[w[3]]), .7)
    log("%d trees, building %.0f mm long" % (len(T), r0[2] - r0[0]))
    p.save(os.path.join(out, "space_interaction.pdf"))


def clouds(key, out):
    """what happens around the building: one soft cloud per place, steps like ink on wet paper"""
    s = Site(key, top=10.0)
    O, p, px = s.O, Page(W, s.H), 5
    hh, ww = int(s.H * px), int(W * px)
    y, x = np.mgrid[0:hh, 0:ww] / px
    q = np.random.default_rng(8)
    n = [nd.zoom(q.normal(size=(int(s.H / 26) + 5, int(W / 26) + 5)), 26 * px, order=3)[:hh, :ww] for _ in range(2)]
    X, Y = x + n[0] * 4.5, y + n[1] * 4.5
    F = []
    for c in O["clouds"]:
        f = np.full((hh, ww), 1e9)
        L = [(*s.on(v[:2]), v[2] * s.k) for v in c["at"]]
        for a, b in zip(L, L[1:] if len(L) > 1 else L):
            d = np.subtract(b[:2], a[:2])
            t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / max(d @ d, 1e-9), 0, 1)
            f = np.minimum(f, np.hypot(X - a[0] - t * d[0], Y - a[1] - t * d[1]) / (a[2] + t * (b[2] - a[2])))
        F.append(f)
    F = np.array(F)
    C = np.full((hh, ww, 3), 255.0)
    for i, c in enumerate(O["clouds"]):
        near = np.min(np.delete(F, i, 0), 0)
        g = F[i] + np.clip(F[i] - near + .35, 0, None) * .55          # gives way where a neighbour is stronger
        for lim, a in ((2.3, .10), (1.75, .13), (1.45, .16), (1.24, .22), (1.0, .28), (.78, .32), (.55, .36), (.32, .38)):
            e = (np.clip((lim - g) / .018, 0, 1) * a)[:, :, None]
            C = C * (1 - e) + rgb(DATA["verbs"][c["do"]][0]) * e
    m = np.zeros((hh, ww), np.uint8)
    for v in parts(s.land):
        cv2.fillPoly(m, [np.round(np.array(v.exterior.coords) * px).astype(np.int32)], 255)
    e = np.clip(nd.gaussian_filter((m > 0).astype(float), 1.6 * px) * 2 - 1, 0, 1)[:, :, None]
    C = 255 * (1 - e) + C * e
    p.image(C, 0, 0, W, s.H, 95)
    p.path(np.array(s.land.buffer(1.5).exterior.coords), c1(C_["bike"]), .55, close=True, dash="[%.2f %.2f] 0" % (3.4 * MM, 2.3 * MM))
    for v in parts(s.house):                                         # the building in the middle of it
        p.path(np.array(v.exterior.coords), c1(C_["house_line"]), .7, c1(C_["house"]), True)
    for P in O["reach"]:
        a, b = s.pt(P[0]), s.pt(P[1])
        d = (b - a) / np.hypot(*(b - a))
        u = np.array((-d[1], d[0]))
        p.path([a, b], INK, .9, dash="[%.2f %.2f] 0" % (.1 * MM, 2.4 * MM))
        for o, f in ((a, d), (b, -d)):
            p.path([o + f * 4.2 + u * 2.8, o, o + f * 4.2 - u * 2.8], INK, .9)
    f = fitz.Font(fontfile=R1.FONT[True])
    g = fitz.Font(fontfile=R1.FONT[False])

    def say(t, x, y, mm, font, col):
        w = font.text_length(t, mm / .716 * MM)
        tw = fitz.TextWriter(p.pg.rect, color=col)
        tw.append(fitz.Point(x * MM - w / 2, y * MM), t, font=font, fontsize=mm / .716 * MM)
        tw.write_text(p.pg)
    for c in O["clouds"]:
        x, y = s.on(c["word"])
        say(c["do"], x, y, 9.5, f, INK)
        say(c["place"], x, y + 9.4, 5.0, g, INK)
    t, at, turn, mm = O["name"]
    x, y = s.on(at)
    m = (fitz.Point(x * MM, y * MM), fitz.Matrix(turn))
    for i, l in enumerate(t.split("|")):
        w, z = f.text_length(l, mm / .716 * MM), len(t.split("|"))
        tw = fitz.TextWriter(p.pg.rect, color=(1, 1, 1))
        tw.append(fitz.Point(x * MM - w / 2, (y + mm / 2 + (i - (z - 1) / 2) * mm * 1.5) * MM), l, font=f, fontsize=mm / .716 * MM)
        tw.write_text(p.pg, morph=m)
    p.save(os.path.join(out, "zones_around_the_building.pdf"))


def users(key, out):
    """the same places on one ground line from the street to the stream: who is there and what they do"""
    O, K = DATA["buildings"][key], DATA["buildings"][key]["line"]
    H, y, mm = 146.0, 98.0, 25.0
    p = Page(W, H)
    f, g = fitz.Font(fontfile=R1.FONT[True]), fitz.Font(fontfile=R1.FONT[False])

    def say(t, x, y, h, font, col=INK):
        tw = fitz.TextWriter(p.pg.rect, color=col)
        tw.append(fitz.Point(x * MM, y * MM), t, font=font, fontsize=h / .716 * MM)
        tw.write_text(p.pg)
        if x + font.text_length(t, h / .716) > min([k["x1"] for k in K if k["x1"] > x] + [W]) + 2.5:
            log("FLAG wide text " + t)

    def cut(n, x, h, col, root=os.path.join(R1.DATA, "cutouts"), flip=False, base=y):
        a = Image.open(os.path.join(root, n + ".png")).convert("RGBA").getchannel("A")
        a = a.crop(a.getbbox())
        if flip:
            a = a.transpose(Image.FLIP_LEFT_RIGHT)
        h_ = h if h else a.height / 100 * mm
        a.thumbnail((1400, 1400))
        im = Image.new("RGBA", a.size, tuple(int(v * 255) for v in col) + (0,))
        im.putalpha(a)
        b = io.BytesIO()
        im.save(b, "PNG")
        w = h_ * a.width / a.height
        p.pg.insert_image(fitz.Rect((x - w / 2) * MM, (base - h_) * MM, (x + w / 2) * MM, base * MM), stream=b.getvalue())
        return w
    n = len(K)
    tot = sum(k["w"] for k in K)
    x = 0.0
    pale = lambda u, t: tuple(1 - (1 - v) * t for v in rgb(DATA["verbs"][u][0]) / 255)
    for k in K:                                                      # soft ground colour of each place
        k["x0"], k["x1"] = x, x + W * k["w"] / tot
        x = k["x1"]
    G = np.full((int(y * 5), int(W * 5), 3), 255.0)
    xx = np.arange(G.shape[1]) / 5
    wt = np.array([np.clip(np.minimum(xx - k["x0"], k["x1"] - xx) / 16 + .5, 0, 1) for k in K])
    wt /= wt.sum(0)
    tint = sum(wt[i][:, None] * np.array(pale(k["do"], .55)) * 255 for i, k in enumerate(K))
    q = np.random.default_rng(4)
    hump = 30 + 9 * np.sin(xx / 31) + 6 * np.sin(xx / 13 + 1)
    yy = np.arange(G.shape[0])[:, None] / 5
    for j, t in enumerate((0, 14, 28, 42)):
        e = np.clip((yy - hump[None] - t - 3 * np.sin(xx / (17 + 5 * j) + j)[None]) / .25, 0, 1)[:, :, None] * .30
        G = G * (1 - e) + tint[None] * e
    p.image(G, 0, 0, W, y, 95)
    for k in K:
        wd = k["x1"] - k["x0"]
        for t, r, h in k.get("trees", []):
            cut(t, k["x0"] + wd * r, h, pale(k["do"], .62))
        for t in k.get("roof", []):
            pts = [(k["x0"] + wd * a, y - b) for a, b in t]
            p.path(pts, c1(C_["house_line"]), 1.6)
        for a in k.get("posts", []):
            p.path([(k["x0"] + wd * a[0], y), (k["x0"] + wd * a[1], y - a[2])], c1(C_["house_line"]), 1.0)
    st = [k for k in K if k["do"] == K[-1]["do"]][-1]
    p.path([(0, y), (W, y), (W, y + 2.2), (0, y + 2.2)], None, 0, c1("CFC6B6"), True)
    wa = K[-1]
    xa = wa["x0"] + (wa["x1"] - wa["x0"]) * .70                      # the stream at the end of the line, two steps down to it
    p.path([(xa, y - .1), (W, y - .1), (W, y + 2.6), (xa, y + 2.6)], None, 0, c1(C_["water"]), True)
    for i in range(2):
        t = np.linspace(xa + 3, W - 3, 40)
        p.path(np.column_stack([t, y - 1.6 - i * 3 + .7 * np.sin(t / 1.6)]), c1(C_["wave"]), .6)
    for k in K:
        wd = k["x1"] - k["x0"]
        deep = tuple(v * .62 for v in rgb(DATA["verbs"][k["do"]][0]) / 255)
        for m in k["people"]:
            name, r = m[:2]
            if name[0] == "@":                                       # older cutouts: height in m given
                cut(name[1:], k["x0"] + wd * r, m[2] * mm, deep)
                continue
            if "sit" in name or name in ("read_f", "read_m", "listen_m", "listen_f", "office_laptop_m"):
                X = k["x0"] + wd * r
                for d in (-.16, .16):
                    p.path([(X + d * mm, y), (X + d * mm, y - .42 * mm)], c1("A89A86"), .9)
                p.path([(X - .23 * mm, y - .43 * mm), (X + .23 * mm, y - .43 * mm)], c1("A89A86"), 1.3)
            cut(name + "_90", k["x0"] + wd * r, None, deep, V1.FIG, len(m) > 2)
        X = k["x0"] + 3.0
        p.path([(X, y + 3), (X, H - 3)], deep, .5)
        p.path([(X + 2.6 * math.cos(a), y + 1.1 + 2.6 * math.sin(a)) for a in np.arange(6) * math.pi / 3], None, 0, deep, True)
        say(k["head"], X + 4, y + 14, 6.6, f, deep)
        say(k["place"], X + 4, y + 23, 4.3, f)
        for i, t in enumerate(k["who"]):
            say(t, X + 4, y + 32 + i * 7.4, 4.3, g)
    p.save(os.path.join(out, "users_around_the_building.pdf"))


def mood(key, out):
    """whole renders, and material scans lit from one side that show a few metres of the surface"""
    M, TX, root = DATA["buildings"][key]["mood"], arg("--textures"), arg("--files")
    H = 290.0
    p = Page(W, H)
    p.path([(0, 0), (W, 0), (W, H), (0, H)], None, 0, c1("F4F0E8"), True)
    dpi = 300 / 25.4

    def shadow(x, y, w, h):
        a = np.zeros((int((h + 12) * 4), int((w + 12) * 4)))
        a[int(7 * 4):int((h + 7) * 4), int(7 * 4):int((w + 7) * 4)] = 1
        a = nd.gaussian_filter(a, 6) * 70
        im = Image.fromarray(np.dstack([np.full(a.shape, v, np.uint8) for v in (70, 58, 45)] + [a.astype(np.uint8)]), "RGBA")
        b = io.BytesIO()
        im.save(b, "PNG")
        p.pg.insert_image(fitz.Rect((x - 6) * MM, (y - 6) * MM, (x + w + 6) * MM, (y + h + 6) * MM), stream=b.getvalue())

    def surface(n, w, h):
        """scan repeated to the wanted size, relief from its normal map, colour of the material in our renders"""
        t = DATA["materials"][n]
        size = t["m"]                                                # real width of one scan in m
        show = t["show"]                                             # metres that the longer side of the sample shows
        px = int(round(size / show * max(w, h) * dpi))               # pixels of one scan on the page
        L = {}
        for k in ("diff", "nor_gl", "ao"):
            L[k] = np.asarray(Image.open(os.path.join(TX, t["scan"] + "_" + k + ".jpg")).convert("RGB").resize((px, px), Image.LANCZOS)).astype(float) / 255
        d, nn = L["diff"], L["nor_gl"] * 2 - 1
        sun = np.array((-.55, .50, .67))
        lit = np.clip(nn @ sun, 0, None) / sun[2]
        g = d * (1 + (lit - 1) * t.get("relief", 1.0))[:, :, None] * (.45 + .55 * L["ao"])
        v = rgb(t["col"]) / 255
        mean = g.reshape(-1, 3).mean(0)
        grey = g @ (.3, .59, .11)
        own = t.get("own", .5)                                       # how much of the scan's own colour differences stays
        rel = own * g / mean + (1 - own) * (grey / grey.mean())[:, :, None]
        g = v * (1 + (rel - 1) * t.get("contrast", 1.0))
        if t.get("turn"):
            g = np.rot90(g)
        ny, nx = int(h * dpi), int(w * dpi)
        g = np.tile(g, (ny // px + 2, nx // px + 2, 1))[int(px * .13):, int(px * .31):][:ny, :nx]
        yy, xx = np.mgrid[0:ny, 0:nx]
        fall = 1.06 - .14 * (xx / nx * .6 + yy / ny * .4)            # light fades to one side, as on a table
        log("%s: %.1f m wide, scan %.0f dpi" % (n, show * w / max(w, h), 4096 / (px / dpi) * 25.4))
        return np.clip(g * fall[:, :, None], 0, 1) * 255
    at = {}
    for it in M["items"]:
        x, y, w, h = it["at"]
        shadow(x, y, w, h)
        if "mat" in it:
            a = surface(it["mat"], w, h)
            at[it["mat"]] = it["at"]
        else:
            im = Image.open(os.path.join(root, it["pic"])).convert("RGB")
            iw, ih = im.size
            f = it.get("mid", (.5, .5))
            if iw / ih > w / h:
                cw = ih * w / h
                x0 = (iw - cw) * f[0]
                im = im.crop((int(x0), 0, int(x0 + cw), ih))
            else:
                ch = iw * h / w
                y0 = (ih - ch) * f[1]
                im = im.crop((0, int(y0), iw, int(y0 + ch)))
            r = im.width / w * 25.4
            log("%s: %.0f dpi, %.0f %% of the render" % (os.path.basename(it["pic"]), r, 100 * im.width * im.height / iw / ih))
            if r < 200:
                R1.FLAGS.append("picture below 200 dpi: " + it["pic"])
            if r < 300:
                im = im.resize((int(w * dpi), int(h * dpi)), Image.LANCZOS)
            a = np.asarray(im).astype(float)
            g = a @ (.3, .59, .11)
            a = (g[:, :, None] * .15 + a * .85) * (1.015, 1.0, .975)
        p.image(a, x, y, w, h, 93)
    for i, h in enumerate(M["colours"]):
        x, y = M["dots"][0] + i * 21, M["dots"][1]
        a = np.linspace(0, 2 * math.pi, 50)
        p.path(np.column_stack([x + 8.5 * np.cos(a), y + 8.5 * np.sin(a)]), None, 0, c1(h), True)
    for t, (x, y), (u, v), b in M["words"]:
        w, h = p.size(t.upper(), 6.4)
        d = np.array((u - x, v - y), float)
        a = np.array((x + math.copysign(w / 2 + 2, d[0]), y)) if abs(d[0]) > w / 2 + 4 else np.array((x, y + math.copysign(h / 2 + 2.5, d[1])))
        e = np.array((u, v), float)
        m = (a + e) / 2 + np.array((-(e - a)[1], (e - a)[0])) * b
        L = np.array([(1 - t_) ** 2 * a + 2 * t_ * (1 - t_) * m + t_ * t_ * e for t_ in np.linspace(0, 1, 30)])
        p.path(L, INK, .55)
        d = (L[-4] - e) / np.hypot(*(L[-4] - e))
        n = np.array((-d[1], d[0]))
        p.path([e + d * 3.4 + n * 2.0, e, e + d * 3.4 - n * 2.0], INK, .55)
        p.word(t.upper(), x, y, 6.4, INK, 0, .04)
    p.save(os.path.join(out, "mood_board.pdf"))


if __name__ == "__main__":
    key, out = arg("--building"), os.path.abspath(arg("--out", "personal_v2"))
    os.makedirs(out, exist_ok=True)
    for w in arg("--what", "interaction,clouds,users,mood").split(","):
        {"interaction": interaction, "clouds": clouds, "users": users, "mood": mood}[w](key, out)
    log("RESULT ok" if not R1.FLAGS else "RESULT flags: %s" % R1.FLAGS)
