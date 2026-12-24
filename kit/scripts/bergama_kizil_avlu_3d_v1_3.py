# -*- coding: utf-8 -*-
"""Bergama Kizil Avlu in 3D on the detailed plan, Archicad 30 + Tapir 3, v1.3 (24 Dec 2026).
v1.3: present-day houses are tested with their eaves and walls, so no precinct wall touches one.
v1.2: floors and podium go down into the ground (no gap under the hall); solid black cut (pen 27, element_pens v7) in sections;
      precinct walls stop where present-day houses stand; tower fixes of the first run on the laptop taken over.
v1.1: north tower, west front, north wall and both tower fronts from new photos (sources: research_v2_input/photos/SOURCES.txt).

Aras 24 Dec 11:19 UTC: link the Kizil Avlu file to the master "with the facade, plan and all the parts to the finest
detail"; "make it more detailed if you can".

Draws into Bergama_Kizil_Avlu_plan.pln, next to the 2D plan, what stands or lies there TODAY: every black (recorded)
shape of the plan gets a height; white (reconstructed) shapes stay 2D only. Four library objects on four layers:
  KA 3D hall      walls with niches, openings, cornices, brick piers, west front, east corners, podium, basin
  KA 3D towers    hollow round towers, upper doors, rooms beside them
  KA 3D courts    bases of columns and supports, basin rims, the rebuilt support figure
  KA 3D precinct  west gate wall, south wall with its niches, pieces of the north wall
PLAN     bergama_kizil_avlu_plan_v1_1.py (Hoffmann 2003 Resim 2 after Radt 1999 Resim 144), same place, same pixels
HEIGHTS  above DATUM = the 0 of the facade sheet (ground at the north side of the hall), tags in the code:
  PHOTO  read off photos with the plan's own distances (+-0.5 m unless said)    PUB  published    ASSUMED  no source
Needs beside it: bergama_heritage_v6b.py (drawing tools, surfaces) and bergama_kizil_avlu_plan_v1_1.py.

Run (the file open in Archicad):  py -3 bergama_kizil_avlu_3d_v1_3.py --port N [--dry]       a second run replaces the first
Not saved: look at it first, then save.
"""
import json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bergama_heritage_v6b as H
import bergama_kizil_avlu_plan_v1_1 as K

DATUM = 65.30                                        # project z of the sheet's 0; ASSUMED on 23 Dec between the hall corners' ground 64.23 and 66.05
S, N0 = K.S, 626.0                                   # m per px; hall axis
BOT = -3.5
BAND, TOP = 15.0, 19.0                               # PHOTO marble band; PUB walls at least 19 m (Findley 2015 p. 186)
SILL, CROWN = 3.6, 9.65                              # PHOTO niches of the long walls; PUB niche 6 m high
FLOOR = 0.9                                          # PHOTO threshold 2.7 m under the niche sills (person at the door)
NICHE = [(1371, 1354.5), (1405, 1388), (1437, 1421), (1471, 1453.5), (1503, 1488)]
W, E_ = 1316.0, 1659.0                               # px west and east end of the hall
L = (E_ - W) * S
LOW, ROOM, SOUTH, GATE = 0.45, 4.0, 3.0, 13.0        # ASSUMED column bases; ASSUMED room walls; ASSUMED south and north precinct wall; PUB west gate front up to 13 m, 46.5 m long (de.wikipedia after Brueckener 2005)
LAYERS = {"hall": "KA 3D hall", "towers": "KA 3D towers", "courts": "KA 3D courts", "precinct": "KA 3D precinct"}
NOTES = ["datum 65.30", "south wall openings: 2nd, 4th and 5th niche open, 1st and 3rd bricked up (photo from the south-west)",
         "west front wings 16.8 m (frontal photo, scaled on the plan width, +-1 m)", "east wall between the corners: lost, drawn 1.5 m high (height ASSUMED)",
         "north wall east of the niches and north-east corner (two small photos, +-2 m)", "back (east) sides of both towers and of the hall; mosque entrance not drawn",
         "rooms beside the towers 4 m, south and north precinct walls 3 m, column bases 0.45 m: heights ASSUMED",
         "west gate wall 13 m over its whole length (published: up to 13 m)", "place of the rebuilt support figure in its row", "basins shown by their rims only, not dug out"]


def sv(p):
    """straightened px -> survey m"""
    x, y = K.model(p)
    return (x + K.ORIGIN[0], y + K.ORIGIN[1])


def poly(ring):
    r = [sv(p) for p in ring]
    return r if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(r, r[1:] + r[:1])) > 0 else r[::-1]       # counter-clockwise


def rect(x0, y0, x1, y1):
    return poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def shapes(f, *a):
    del K.E[:]
    f(*a)
    return list(K.E)


def bounds(r):
    return min(p[0] for p in r), min(p[1] for p in r), max(p[0] for p in r), max(p[1] for p in r)


# ---------------- ground of the site file, read live ----------------
class Ground(object):
    def __init__(self):
        self.p, self.h = [], []
        f = os.path.join(K.ROOT, "Project Files", "logs", "heritage_audit", "ctx_details.json")
        if not os.path.isfile(f):
            print("FLAG no ground file %s: everything stands on the datum" % f)
            return
        for e in json.load(open(f, encoding="utf-8")):
            d = e.get("d") or {}
            if d.get("type") in ("Roof", "Slab") and str(d.get("id") or "").startswith(("BGA-houses", "BGA-structure")):
                c = outline((d.get("details") or {}).get("polygonOutline")) or outline(d.get("details"))      # present-day houses: roofs with their eaves, floors
                if c and any(-345 < x < -20 and 85 < y < 315 for x, y in c):
                    self.h.append(c)
            if d.get("type") == "Wall" and str(d.get("id") or "").startswith("BGA-houses"):
                k = d.get("details") or {}           # present-day houses: wall bodies, both sides of the wall line
                p, q = k.get("begCoordinate"), k.get("endCoordinate")
                if p and q and -345 < p["x"] < -20 and 85 < p["y"] < 315:
                    n = math.hypot(q["x"] - p["x"], q["y"] - p["y"]) or 1.0
                    t = (k.get("begThickness") or k.get("thickness") or 0.2) / 2.0 / n
                    u, v = -(q["y"] - p["y"]) * t, (q["x"] - p["x"]) * t
                    self.h.append([(p["x"] + u, p["y"] + v), (q["x"] + u, q["y"] + v), (q["x"] - u, q["y"] - v), (p["x"] - u, p["y"] - v)])
            if d.get("type") != "Mesh" or not str(d.get("id") or "").startswith(("BGA-terrain", "BGA-streets")):
                continue
            det = d.get("details") or {}
            lv = det.get("level") or 0.0
            for c in [det.get("polygonCoordinates") or []] + [(s.get("coordinates") if isinstance(s, dict) else s) or [] for s in det.get("sublines") or []]:
                self.p += [(q["x"], q["y"], q["z"] + lv) for q in c if isinstance(q, dict) and "z" in q and -345 < q["x"] < -20 and 85 < q["y"] < 315]
        print("ground: %d points, present-day houses: %d outlines" % (len(self.p), len(self.h)))
        if not self.h:
            print("FLAG no house outlines found: precinct walls not cut")

    def house(self, ring):
        """does a present-day house stand on this piece (corners, edges' middles and centre tested)"""
        q = [K.model(p) for p in ring]
        q += [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(q, q[1:] + q[:1])]
        q.append((sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q)))
        r = [K.model(p) for p in ring]
        side = lambda a, b, p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        cross = lambda a, b, c, d: side(a, b, c) * side(a, b, d) <= 0 and side(c, d, a) * side(c, d, b) <= 0
        ed = lambda c: list(zip(c, c[1:] + c[:1]))
        return any(any(H._in(p, c) for p in q) or any(H._in(p, r) for p in c) or any(cross(a, b, e, f) for a, b in ed(r) for e, f in ed(c)) for c in self.h)

    def at(self, px):
        """level above the datum at a plan point: middle of the 5 nearest ground points"""
        if not self.p:
            return 0.0
        x, y = K.model(px)
        n = sorted(self.p, key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2)[:5]
        return sorted(q[2] for q in n)[2] - DATUM


def outline(d):
    """first list of three or more points in the details of a roof or slab"""
    if isinstance(d, list):
        p = [(q["x"], q["y"]) for q in d if isinstance(q, dict) and "x" in q and "y" in q]
        if len(p) > 2:
            return p
    for v in (d.values() if isinstance(d, dict) else d if isinstance(d, list) else ()):
        c = outline(v) if isinstance(v, (dict, list)) else None
        if c:
            return c
    return None


# ---------------- hall ----------------
def hall():
    g = H.G(*sv((W, N0)))
    B = BAND
    a = lambda x: (x - W) * S
    rag = {1: [(0, B - 2), (1.6, B - 1.2), (2.2, B), (18.2, B), (19.4, B - 0.8), (24, B - 1.3), (30, B - 0.7), (33.5, B), (47.6, B), (48.7, 18.2), (50, TOP), (57, TOP), (L, 18.3)],
           -1: [(0, B - 2), (1.4, B - 1.1), (3.4, B), (33.6, B), (34.0, 17.6), (36, 18.4), (41, 18.0), (45.5, 18.6), (47.2, 17.2), (47.8, 7.0), (49.2, 6.5), (49.8, 16.4), (52, 17.3), (57, 17.0), (L, 15.8)]}
    for s in (1, -1):
        def line_(d):                                # wall line at d px from the axis, outside on the right
            p, q = sv((W, N0 + s * d)), sv((E_, N0 + s * d))
            return (p, q) if s > 0 else (q, p)
        m = (lambda c: c) if s > 0 else (lambda c: [(L - x, z) for x, z in c][::-1])
        r = rag[s]

        def cut(x0, x1, z0=BOT):
            """wall face between two distances, its top following the ragged edge"""
            f = lambda x: next(p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]) for p, q in zip(r, r[1:]) if p[0] <= x <= q[0] + 1e-9)
            return [(x0, z0), (x1, z0), (x1, f(x1))] + [p for p in r if x0 + 1e-6 < p[0] < x1 - 1e-6][::-1] + [(x0, f(x0))]
        cen = [(a(p) + a(q)) / 2 for p, q in NICHE]
        wid = [abs(a(p) - a(q)) for p, q in NICHE]
        # outer skin with the openings, inner leaf with the five arched niches
        if s > 0:
            op = [H.arch(cen[i], 2.5, SILL, 8.3, "rect") for i in (1, 3, 4)]             # PHOTO
        else:
            op = [H.arch(cen[i], wid[i], SILL, CROWN) for i in (1, 2, 3, 4)]             # PHOTO
        p, q = line_(72.4)
        g.face(p, q, 4.9 * S, m(cut(0, L)), [m(o) for o in op], "brick")
        pi, qi = line_(67.5)
        x0, x1 = a(1338), a(1507)
        ni = [H.arch(c, w, SILL, CROWN) for c, w in zip(cen, wid)]
        g.face(pi, qi, 9.3 * S, m(cut(x0, x1)), [m(o) for o in ni], "brick")
        g.face(pi, qi, 10.5 * S, m(cut(x1, L)), mat="brick")
        for x in ((1507, 1519), (1535, 1545), (1559, 1569), (1585, 1594)):               # pilasters of the east part (plan); height to the cornice
            u, v = line_(57)
            g.face(u, v, 4.0 * S, m([(a(x[0]), BOT), (a(x[1]), BOT), (a(x[1]), 11.9), (a(x[0]), 11.9)]), mat="brick")
        # seen from inside: brick rings of the niches, two courses of the stone cornice (PHOTO 11.9 to 12.75 m)
        inn = tuple(reversed(line_(58.2)))                                               # inside on the right
        mi = (lambda c: [(L - x, z) for x, z in c][::-1]) if s > 0 else (lambda c: c)
        ring_(g, inn, mi, [(c, w) for c, w in zip(cen, wid)])
        for z0, z1, pr in ((11.9, 12.3, 0.10), (12.3, 12.75, 0.28)):
            g.face(inn[0], inn[1], 0.3 + pr, mi([(a(1348), z0), (a(1594) if s > 0 else 47.0, z0), (a(1594) if s > 0 else 47.0, z1), (a(1348), z1)]), mat="plaster", proud=pr)
        if s < 0:
            ring_(g, (p, q), m, [(cen[i], wid[i]) for i in (1, 2, 3, 4)])
        else:                                        # bricked-up niches, newer brick set back a little (PHOTO)
            for i in (0, 2):
                g.face(p, q, 0.05, m(H.arch(cen[i], wid[i], SILL, CROWN - 1.6, "rect")), mat="stone_d", proud=0.012)
        for i in range(10):                          # beam holes, two rows, as dark plates (PHOTO)
            for z in (11.1, 12.8):
                c = 3.0 + 2.85 * i
                g.face(p, q, 0.05, m([(c - 0.27, z), (c + 0.27, z), (c + 0.27, z + 0.65), (c - 0.27, z + 0.65)]), mat="glass", proud=0.01)
        for u, v in ((2.2, 18.2), (33.5, 47.6)) if s > 0 else ((3.4, 47.0),):            # marble band (PHOTO)
            g.face(p, q, 12.0 * S, m([(u, B), (v, B), (v, B + 0.35), (u, B + 0.35)]), mat="plaster", proud=0.12)
        # brick piers between the lost upper windows (PHOTO; places from the plan's niche rhythm)
        for c, w, t in ((4.1, 3.8, TOP), (10.95, 2.9, TOP - 0.1), (16.6, 2.9, TOP - 0.9), (40.0, 2.6, TOP - 0.9), (44.8, 2.6, TOP - 0.7)) if s > 0 else ((5.2, 2.9, TOP - 0.3), (10.95, 2.9, TOP)):
            pier(g, p, q, m, c, w, B + 0.35, t)
        if s > 0:                                    # marble bands of the south-east corner (PHOTO)
            for z in (15.4, 16.5, 17.6):
                g.face(p, q, 0.5, m([(49.6, z), (57.2, z), (57.2, z + 0.28), (49.6, z + 0.28)]), mat="plaster", proud=0.08)
        else:                                        # banded mass east of the niches (PHOTO from the acropolis road)
            for z in (16.2, 17.2):
                g.face(p, q, 0.5, m([(34.4, z), (46.6, z), (46.6, z + 0.28), (34.4, z + 0.28)]), mat="plaster", proud=0.08)
        # west front wing: outer facing lower than the wall behind it, arched niche inside
        y = lambda d: N0 + s * d
        fr = 16.8 if s > 0 else 13.0                 # PHOTO outer face: south wing full height, north wing broken off lower
        g.flat(rect(1316, y(51), 1323, y(67.5)), BOT, fr - BOT, "brick")
        g.flat(rect(1323, y(44), 1328, y(67.5)), BOT, fr - BOT, "brick")
        g.flat(rect(1328, y(21), 1338, y(67.5)), BOT, 16.8 - BOT, "brick")
        g.flat(rect(1323, y(21), 1328, y(44)), BOT, fr - BOT, "brick")
        g.flat(rect(1327, y(13), 1338, y(21)), BOT, FLOOR + 1.4 - BOT, "stone")          # low jambs of the narrowed door (PHOTO height)
        u, v = sv((1348, y(58.2 if s > 0 else 21))), sv((1348, y(21 if s > 0 else 58.2)))  # inner face, seen from the east
        w = 37.2 * S
        c = (58.2 - 45.5) * S if s > 0 else (45.5 - 21) * S
        o = H.arch(c, 17 * S, SILL, CROWN)
        g.face(u, v, 10 * S, [(0, BOT), (w, BOT), (w, 16.8), (0, 16.8)], [o], "brick")
        ring_(g, (u, v), lambda q_: q_, [(c, 17 * S)])
        door = (w - 0.02, w + 1.5) if s > 0 else (0.02, -1.5)                            # brick left hanging over the door (PHOTO)
        h = [(door[0], 14.4), (door[1], 16.4), (door[1], 16.8), (door[0], 16.8)]
        g.face(u, v, 20 * S, h if s > 0 else h[::-1], mat="brick")
        for z0, z1, pr in ((11.9, 12.3, 0.10), (12.3, 12.75, 0.28)):
            g.face(u, v, 0.3 + pr, [(0, z0), (w, z0), (w, z1), (0, z1)], mat="plaster", proud=pr)
        # east corners: solid masses beside the half-round recess (PHOTO south-east)
        arc = [(x, N0 + s * b) for x, b in K.arc(1658.5, 0, 48.5, 90, 150, 10)]
        t = 18.3 if s > 0 else 15.8
        g.flat(poly([(1620, y(57)), (1659, y(57))] + arc[:6] + [(1620, y(34))]), BOT, t - BOT, "brick")
        g.flat(poly([(1594, y(0)), (1594, y(47)), (1620, y(47)), (1620, y(34))] + arc[6:] + [(x, N0 + s * b) for x, b in K.arc(1658.5, 0, 48.5, 156, 180, 4)]), BOT, FLOOR + 1.5 - BOT, "brick")
        g.flat(rect(1594, y(47), 1620, y(57)), BOT, FLOOR + 1.5 - BOT, "brick")          # stair passage in the wall, open to the sky
        # low walls inside, later church (PHOTO: inner face 5.9 m from the axis, 1.4 m high)
        g.flat(rect(1356, y(34.3), 1498, y(41.5)), BOT, FLOOR + 1.4 - BOT, "stone")
        for x in (1513, 1541, 1563.5, 1589):
            g.flat(poly(K.arc(x, y(42.5), 4.0, 0, 345, 23)), FLOOR, LOW, "trim")
        for b, d in ((72.4, 90.0), (102.5, 115.5)):                                      # wall stub and pier beside the west front
            g.flat(rect(1315.5, y(b), 1325, y(d)), BOT, LOW + 0.6 - BOT, "stone")
    # floor, podium, statue base, basins (plan; PUB podium 1.50 m high, base 4.60 m square, basin 0.22 m deep)
    bx = [(1454, N0 - 31.5), (1487.5, N0 - 31.5), (1487.5, N0 + 31.5), (1454, N0 + 31.5)]
    g.flat(rect(1348, N0 - 58.2, 1594, N0 + 58.2), BOT, FLOOR - BOT, "trim", [poly(bx)])
    g.flat(rect(1338, N0 - 21, 1348, N0 + 21), BOT, FLOOR - BOT, "trim")
    g.flat(poly(bx), BOT, FLOOR - 0.6 - BOT, "stone_d")                                  # bottom of the three pits
    g.flat(poly(bx), FLOOR - 0.6, 0.38, "stone_d", [rect(1463, N0 + b - 4.3, 1479.5, N0 + b + 4.3) for b in (-18.5, 0.0, 18.5)])
    g.flat(rect(1513, N0 - 27.7, 1594, N0 + 27.7), FLOOR, 1.5, "trim")
    g.flat(rect(1556.5, N0 - 13, 1584, N0 + 13), FLOOR + 1.5, 0.35, "plaster", [rect(1565.8, N0 - 4.4, 1574.6, N0 + 4.4)])
    g.flat(rect(1326, N0 - 13, 1338, N0 + 13), BOT, FLOOR + 0.05 - BOT, "plaster")             # one-piece door sill
    return g


def ring_(g, pq, m, ops):
    """ring of long bricks round the niche arches, a hand above the wall (PHOTO)"""
    for c, w in ops:
        r = w / 2.0
        for i in range(21):
            a0, a1 = math.pi * (i + 0.06) / 21, math.pi * (i + 0.94) / 21
            f = lambda t, q: (c - q * math.cos(t), CROWN - r + q * math.sin(t))
            g.face(pq[0], pq[1], 0.06, m([f(a0, r), f(a0, r + 0.6), f(a1, r + 0.6), f(a1, r)][::-1]), mat="stone_d", proud=0.02)


def pier(g, p, q, m, c, w, z0, z1):
    h, t = w / 2.0, 14.2 * S
    g.face(p, q, t - 0.3, m([(c - h, z0), (c + h, z0), (c + h, z1 - 0.5), (c + h * 0.4, z1), (c - h * 0.6, z1 - 0.1), (c - h, z1 - 0.7)]), mat="brick", proud=-0.05)
    for f in (0.36, 0.72):
        z = z0 + (z1 - z0) * f
        g.face(p, q, t - 0.1, m([(c - h - 0.1, z), (c + h + 0.1, z), (c + h + 0.1, z + 0.28), (c - h - 0.1, z + 0.28)]), mat="plaster", proud=0.06)


# ---------------- towers and the rooms beside them ----------------
def towers():
    g = H.G(*sv((1577.8, 626.6)))
    cir = lambda c, r, n=64: poly(K.arc(c[0], c[1], r, 0, 360.0 * (n - 1) / n, n - 1))
    TW = [((1578, 431.0), 9.5), ((1577.5, 822.2), 11.5)]
    for lay, kind, r in shapes(K.towers):
        if kind != "fill":
            continue
        x0, y0, x1, y1 = bounds(r)
        c, _dw = min(TW, key=lambda t: abs(t[0][1] - (y0 + y1) / 2))
        if lay == K.FLOOR:
            g.flat(poly(r), BOT, -BOT, "stone_d")
        elif len(r) > 20:                            # pieces of the round wall; the plan's two reconstructed pieces stand in the photo
            g.flat(poly([(max(px_, 1539.0), py_) for px_, py_ in r]), BOT, 11.0 - BOT, "drum")
        elif x1 - x0 > 15 and abs((y0 + y1) / 2 - c[1]) < 28:
            g.flat(poly(r), BOT, 11.0 - BOT, "drum")                                    # piers of the east recess
        elif 1530 < x0 and x1 < 1546 and y1 - y0 > 30:             # west wall of the rooms: drawn below as one front with its ragged top
            continue
        else:
            g.flat(poly(r), BOT, ROOM - BOT, "stone")
    k = 1.0 / S
    for c, _dw in TW:
        north = c[1] < N0
        hole = [cir(c, 35.0)]                        # inside 12.0 m = PUB 12 m, outside 15.8 m (plan)
        # PHOTO: south tower bands from the south-west; north tower scaled on its 15.8 m width (+-0.5 m)
        b0, b1, c0, c1 = (14.9, 15.3, 17.2, 17.6) if north else (14.6, 14.95, 16.9, 17.5)
        wt = 14.0 if north else 12.0                 # behind the west front the drum is cut flat, as in the plan
        g.flat(poly([(max(px_, 1539.0), py_) for px_, py_ in K.arc(c[0], c[1], 46.0, 0, 354.375, 63)]), 11.0, wt - 11.0, "stone_d", hole)
        g.flat(cir(c, 46.0), wt, b0 - wt, "stone_d", hole)
        g.flat(cir(c, 46.0 + 0.22 * k), b0, b1 - b0, "plaster", hole)
        g.flat(cir(c, 46.0), b1, 16.0 - b1, "stone_d", hole)
        g.flat(cir(c, 46.0), 16.0, c0 - 16.0, "stone_d")                                # PUB dome springs at about 16 m; drawn as a flat ceiling
        g.flat(cir(c, 46.0 + 0.18 * k), c0, (c1 - c0) / 2, "plaster")
        g.flat(cir(c, 46.0 + 0.35 * k), (c0 + c1) / 2, (c1 - c0) / 2, "plaster")
        if north:                                    # PHOTO: plain wall above the cornice, low roof, eight-sided glass lantern
            g.flat(cir(c, 46.0), c1, 19.0 - c1, "stone")
            g.flat(cir(c, 46.0 + 0.12 * k), 19.0, 0.10, "metal")
            g.rev(sv(c), [(7.95, 19.1), (2.0, 19.75)], "metal", 32)
            g.rev(sv(c), [(1.55, 19.6), (1.55, 20.7)], "glass", 8, 22.5)
            for i in range(8):
                t = math.radians(45 * i)
                g.rev(sv((c[0] + 1.6 * k * math.cos(t), c[1] + 1.6 * k * math.sin(t))), [(0.06, 19.6), (0.06, 20.7)], "metal", 6)
            g.rev(sv(c), [(2.0, 20.7), (0.1, 21.2)], "metal", 8, 22.5)
        else:                                        # low grey dome (PHOTO; PUB height 18 to 19 m)
            q, z0, z1 = 7.65, 17.5, 19.0
            rr = (q * q + (z1 - z0) ** 2) / (2 * (z1 - z0))
            pf = [(rr * math.sin(math.asin(q / rr) * (1 - i / 8.0)), z1 - rr + rr * math.cos(math.asin(q / rr) * (1 - i / 8.0))) for i in range(9)]
            g.rev(sv(c), pf, "dome", 48)
        # west front of the tower and its rooms, one wall with a ragged top; m left (north) and right (south) of the tower axis
        y0, y1 = (309.8, 553.6) if north else (698.4, 946.0)
        u, v = sv((1537.5, y0)), sv((1537.5, y1))
        m = (c[1] - y0) * S
        w, t = (y1 - y0) * S, 7 * S
        if north:                                    # PHOTO of 2023
            top = [(0, ROOM), (m - 9.7, ROOM), (m - 9.6, 5.0), (m - 8.7, 6.2), (m - 8.6, 7.5), (m - 6.3, 9.5), (m - 5.8, 12.2), (m - 5.4, 14.0), (m + 5.0, 14.0), (m + 5.2, 13.4), (m + 6.0, 10.5),
                   (m + 8.2, 8.2), (m + 9.5, 6.0), (m + 9.6, ROOM), (w, ROOM)]
            oval = [(m + 0.68 * math.cos(math.radians(a)), 10.5 + 1.03 * math.sin(math.radians(a))) for a in range(0, 360, 15)]
            holes = [oval, H.arch(m - 7.6, 1.2, 0.0, 3.0, "flat"), H.arch(m + 14.6, 2.4, 0.0, 3.0, "rect")]
        else:
            top = [(0, ROOM), (m - 9.5, ROOM), (m - 9.0, 6.0), (m - 7.5, 11.0), (m - 7.3, 12.0), (m + 7.3, 12.0), (m + 7.5, 11.0), (m + 9.0, 6.5), (m + 9.5, ROOM), (w, ROOM)]
            holes = [H.arch(m, 4.3, 6.3, 10.6, "flat"), H.arch(m, 1.0, 0.0, 2.1, "rect"), H.arch((746.5 - y0) * S, 13 * S, 0.0, 3.0, "rect")]
        g.face(u, v, t, [(0, BOT), (w, BOT)] + top[::-1], holes, "stone")
        g.ring(u, v, holes[1] if north else holes[0], 0.4 if north else 0.55, "brick")
        if north:
            g.face(u, v, 0.05, oval, mat="glass", proud=-0.25)
            g.face(u, v, 0.10, H.grow(oval, 0.42, False), [oval], "brick", 0.02)         # brick frame of the oval window
            for z, wd in ((8.3, 4.3), (13.3, 4.2)):  # brick arch of the closed great door, relieving arch above
                g.ring(u, v, [(m - wd / 2, z - 3.0), (m + wd / 2, z - 3.0)] + H.arch(m, wd, z - 2.5, z, "flat")[2:], 0.5 if z < 9 else 0.9, "brick")
            g.face(u, v, 0.03, [(m - 2.05, 0.0), (m + 2.05, 0.0), (m + 2.05, 7.5), (m - 2.05, 7.5)], mat="stone_d", proud=0.012)                      # rubble filling of the great door
            for i in (-2.3, 2.3):                    # marble door frame of the south room
                e = m + 14.6 + (0.13 if i > 0 else -0.13) + (1.2 if i > 0 else -1.2)
                g.face(u, v, 0.35, [(e - 0.13, 0.0), (e + 0.13, 0.0), (e + 0.13, 2.6), (e - 0.13, 2.6)], mat="plaster", proud=0.05)
        else:
            o = holes[0]
            g.face(u, v, 0.06, o, mat="glass", proud=-0.5)
            for i in range(-3, 4):                   # shutter boards
                g.face(u, v, 0.05, [(m + i * 0.55 - 0.03, 6.3), (m + i * 0.55 + 0.03, 6.3), (m + i * 0.55 + 0.03, 9.8), (m + i * 0.55 - 0.03, 9.8)], mat="metal", proud=-0.44)
            g.face(u, v, 0.08, holes[1], mat="timber", proud=-0.6)
    return g


# ---------------- side courts and front portico: what is recorded lies low ----------------
def courts(gr):
    g = H.G(*sv((1400, 626)))
    n = 0
    items = shapes(K.court, -1) + shapes(K.court, 1) + [e for e in shapes(K.precinct) if bounds(e[2])[0] > 1190 and e[1] == "fill" and len(e[2]) == 16]
    for lay, kind, r in items:
        x0, y0, x1, y1 = bounds(r)
        c = ((x0 + x1) / 2, (y0 + y1) / 2)
        if kind == "fill" and lay == K.SOLID:        # base plate and drum
            z, rad = gr.at(c), (x1 - x0) / 2
            g.flat(rect(c[0] - rad * 1.15, c[1] - rad * 1.15, c[0] + rad * 1.15, c[1] + rad * 1.15), z - 0.8, 0.8 + 0.18, "trim")
            g.flat(poly(r), z + 0.18, LOW - 0.18, "trim")
            n += 1
        elif kind == "line" and x1 - x0 < 75 and len(r) in (9, 21):                      # rims of long and round basins (photo: cut stone, level with the lawn)
            z = gr.at(c)
            f = lambda p, d: (c[0] + (p[0] - c[0]) * (1 + d / ((x1 - x0) / 2)), c[1] + (p[1] - c[1]) * (1 + d / ((y1 - y0) / 2)))
            q = r[:-1]
            g.flat(poly([f(p, 0.38 / S) for p in q]), z - 0.8, 0.95, "stone_d", [poly(q)])
    # the support figure rebuilt in the south court in 2013: 8.5 m high (Hurriyet Daily News), headpiece well over 2 m (Bachmann, e-Forschungsberichte 2014/3)
    c = (1425.5, N0 + 109.2)
    z = gr.at(c) + LOW
    sq = lambda a, b: rect(c[0] - a / S, c[1] - b / S, c[0] + a / S, c[1] + b / S)
    z0 = z - LOW
    g.flat(sq(0.95, 0.95), z0, 1.25, "plaster")
    g.flat(sq(1.05, 1.05), z0 + 1.25, 0.15, "plaster")
    s = sv(c)
    g.rev(s, [(0.58, z0 + 1.4), (0.50, z0 + 2.6), (0.46, z0 + 4.0), (0.52, z0 + 4.7), (0.60, z0 + 5.1), (0.30, z0 + 5.4)], "plaster", 20)      # robe and shoulders
    g.rev(s, [(0.24, z0 + 5.35), (0.40, z0 + 5.6), (0.38, z0 + 6.0), (0.28, z0 + 6.25)], "stone_d", 16)                                        # lion head, dark stone
    for k in (-1, 1):
        a = sv((c[0] + k * 0.60 / S, c[1]))
        g.rev(a, [(0.11, z0 + 3.5), (0.14, z0 + 4.9)], "stone_d", 10)                    # arms, dark stone
    g.rev(s, [(0.45, z0 + 6.2), (0.55, z0 + 6.5), (0.90, z0 + 6.85), (0.95, z0 + 7.0)], "plaster", 20)                                         # bell-shaped console
    ov = [(1.05 * math.sin(math.radians(t)), 7.75 - 0.75 * math.cos(math.radians(t))) for t in range(0, 360, 20)]
    u, v = sv((c[0] - 5 / S, c[1] + 0.22 / S)), sv((c[0] + 5 / S, c[1] + 0.22 / S))
    g.face(u, v, 0.44, [(5 + a, z0 + b) for a, b in ov], mat="plaster")                  # oval disc
    print("courts: %d bases on the ground" % n)
    return g


# ---------------- precinct wall ----------------
def precinct(gr):
    g = H.G(*sv((97, 626)))
    tot = gone = left = 0
    for lay, kind, r in shapes(K.precinct):
        if kind != "fill" or lay != K.SOLID:
            continue
        x0, y0, x1, y1 = bounds(r)
        if x0 > 1190 and len(r) == 16:               # portico columns are in courts()
            continue
        gate = x1 < 160 and y1 < 600
        if x1 - x0 > 30 and len(r) == 4:             # long pieces: 1.5 m steps, left out where a house stands, then joined up to 8 m
            k = max(1, int((x1 - x0) * S / 1.5))
            runs = []
            for i in range(k):
                a, b = x0 + (x1 - x0) * i / k, x0 + (x1 - x0) * (i + 1) / k
                if gr.house([(a, y0), (b, y0), (b, y1), (a, y1)]):
                    gone += (b - a) * S
                elif runs and abs(runs[-1][1] - a) < 1e-6 and (b - runs[-1][0]) * S < 8.2:
                    runs[-1][1] = b
                else:
                    runs.append([a, b])
            for a, b in runs:
                z = gr.at(((a + b) / 2, (y0 + y1) / 2))
                h = GATE if gate and x0 < 130 else SOUTH
                g.flat(rect(a, y0, b, y1), z - 2.0, 2.0 + h, "stone")
                tot += (b - a) * S
        elif gr.house(r):
            left += 1
        else:
            z = gr.at(((x0 + x1) / 2, (y0 + y1) / 2)) if not gate else gr.at((92, 440))
            g.flat(poly(r), z - 2.0, 2.0 + (GATE if gate else SOUTH), "stone")
    print("precinct: left out under present-day houses: %.0f m of long wall and %d other pieces" % (gone, left))
    print("precinct: %.0f m of long wall; ground at the west gate %.2f, at the south wall %.2f above the datum" % (tot, gr.at((92, 440)), gr.at((900, 935))))
    return g


# ---------------- Archicad ----------------
def main():
    if "--port" not in sys.argv:
        sys.exit("give --port N")
    ac = H.AC(int(sys.argv[sys.argv.index("--port") + 1]))
    nm = str(ac.t("GetProjectInfo").get("projectName") or "")
    if K.PROJECT.lower() not in nm.lower():
        sys.exit("STOP: '%s' is open there, not %s" % (nm, K.PROJECT))
    gr = Ground()
    parts = {"hall": hall(), "towers": towers(), "courts": courts(gr), "precinct": precinct(gr)}
    for k, g in parts.items():
        print("%s: %d bodies, %.0f KB" % (k, g.n, len(g.text()) / 1024.0))
    print("ASSUMED or uncertain:\n  " + "\n  ".join(NOTES))
    if "--dry" in sys.argv:
        return
    surfaces(ac)
    fills = {a["name"]: a["index"] for a in ac.t("GetAttributesByType", {"attributeType": "Fill"})["attributes"]}
    solid = next((fills[n] for n in ("Foreground", "Solid Fill", "Solid", "100 %", "100%") if n in fills), None)
    if solid is None:
        print("FLAG no solid fill: the cut stays empty")
    cut = "" if solid is None else "SECT_FILL %d, %d, %d, %d\n" % (solid, K.PEN_CUT, K.PEN_CUT, K.PEN_CUT)
    ac.t("CreateLayers", {"overwriteExisting": False, "layerDataArray": [dict(name=n, isHidden=False, isLocked=False) for n in LAYERS.values()]})
    lay = {a["name"]: a["index"] for a in ac.t("GetAttributesByType", {"attributeType": "Layer"})["attributes"]}
    ids = ac.t("GetElementsByType", {"elementType": "Object"}).get("elements") or []
    det = ac.t("GetDetailsOfElements", {"elements": ids}).get("detailsOfElements") or [] if ids else []
    old = [i for i, d in zip(ids, det) if d.get("layerIndex") in {lay[n] for n in LAYERS.values()}]
    if old:
        ac.t("DeleteElements", {"elements": old})
        print("removed from the last run: %d" % len(old))
    for k, g in parts.items():
        part = "BGA Kizil Avlu %s" % k
        r = ac.t("CreateLibraryParts", {"libraryParts": [dict(name=part, parentName="Model Element", path="BGA/%s.gsm" % part, script3D=cut + g.text(),
                                                              script2D="HOTSPOT2 0, 0\n")], "overwriteExisting": True})      # 2D stays the drawn plan
        e = (r.get("libraryParts") or [None])[0]
        if not isinstance(e, dict) or e.get("error"):
            print("FLAG %s: part not made: %s" % (k, json.dumps(e)[:400]))
            continue
        r = ac.t("CreateObjects", {"objectsData": [dict(libraryPartName=part, coordinates=dict(x=g.o[0] - K.ORIGIN[0], y=g.o[1] - K.ORIGIN[1], z=DATUM),
                                                        dimensions=dict(x=1.0, y=1.0, z=1.0), angle=0.0, pen=61)]})
        el = (r.get("elements") or [None])[0]
        if not isinstance(el, dict) or "elementId" not in el:
            print("FLAG %s: not placed: %s" % (k, json.dumps(el)[:400]))
            continue
        ac.t("SetDetailsOfElements", {"elementsWithDetails": [dict(elementId=el["elementId"], details=dict(layerIndex=lay[LAYERS[k]]))]})
        print("placed %s %s" % (part, el["elementId"]["guid"]))
    print("not saved: look at the model, then save")


def surfaces(ac):
    """the heritage surfaces with their masonry pictures, same names and colours as in the site files"""
    rgb = lambda h: dict(red=int(h[0:2], 16) / 255.0, green=int(h[2:4], 16) / 255.0, blue=int(h[4:6], 16) / 255.0)
    files, data = [], []
    os.makedirs(os.path.join(H.HERE, "pictures"), exist_ok=True)
    for k, (n, h) in H.SURF.items():
        d = dict(name=n, materialType="Matte", ambientReflection=70, diffuseReflection=80, specularReflection=5, transparency=0, shine=5,
                 transparencyAttenuation=0, emissionAttenuation=0, surfaceColor=rgb(h), specularColor=rgb("FFFFFF"), emissionColor=rgb("000000"))
        if k in H.PICT:
            f = "BGA_heritage_%s" % k
            path = os.path.join(H.HERE, "pictures", f + ".png")
            if not os.path.isfile(path):
                H._picture(k, path)
            files.append(dict(inputPath=path, outputPath="BGA/%s.png" % f, type="Pict"))
            d["texture"] = dict(name=f, xSize=6.0, ySize=6.0, rotationAngle=0.0)
        data.append(d)
    ac.t("AddFilesToEmbeddedLibrary", {"files": files, "overwriteExisting": True})
    ac.t("CreateSurfaces", {"overwriteExisting": True, "surfaceDataArray": data})
    print("surfaces: %d, pictures: %d" % (len(data), len(files)))


if __name__ == "__main__":
    main()
