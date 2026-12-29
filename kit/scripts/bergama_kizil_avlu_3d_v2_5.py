# -*- coding: utf-8 -*-
"""Bergama Kizil Avlu in 3D on the measured plan, Archicad 30 + Tapir 3, v2_5 (29 Dec 2026).
v2_5: the rebuilt figure shaped after photos F19 and F36 (robe, headcloth, lion head, arms, square capital, crown), no edge lines between the pieces of round walls,
      precinct walls again with --precinct; house outlines from a list given with --houses F (JSON, [[[x, y], ...], ...] in Archicad metres) when ctx_details.json is missing.
v2_4: the rest of the newest research (answer v3) and the measured river tunnels: repaired brick on both long walls (up to 74.60 / 73.40 m south, 73.70 m north, 74.00 m inside),
      dark lamella field with its two light blocks and three consoles on the south tower, figure in its measured heights (pedestal 2.60, figure and capital 5.87),
      four old pieces on their modern bases, checkerboard paving, both river tunnels on their own layer. The precinct walls are left as they stand in the file.
v2_3: as it looks today (research answer v3): figure on the third foundation, marble strip beside it, lead roof with open hole on the south tower,
      wider lantern on the north tower, two roofs over the room south of the south tower, tops of the two west wings.
v2_2: goes to the floor plan by itself before it places anything; floor of the room south of the south tower 66.95 (vol. 1 p. 135).
v2_1: the foundations of the forecourt portico end at 67.17 as measured (vol. 1 p. 163), not at the paving level 66.86.
v2: rebuilt from the measured survey. Every height is metres above sea level as the survey gives it; the hall floor rises
from 66.20 to 68.10, the long walls from 84.30 to 88.30, the south wall steps out at the south court.

Aras 24 Dec 14:18 UTC: "go on" to using the survey of C. Brueckener to correct the plan and the 3D model.

Draws into a copy of Bergama_Kizil_Avlu_plan.pln, next to the 2D plan, what stands or lies there TODAY. Five library objects on four layers:
  KA 3D hall      walls with niches, windows, frieze, beam pockets, marble bands, west front, stairs, basin, trench, podium
  KA 3D towers    hollow domed towers, west fronts, walls beside them, south wall with its two buttress arches
  KA 3D courts    foundations, floor slabs, basins, pedestals, the rebuilt support figure
  KA 3D precinct  west gate wall, long piece of the south wall, round recess (rebuilt only with --precinct)
  KA 3D river tunnels  the two tubes under the forecourt
SOURCE   C. Brueckener, Die Rote Halle in Pergamon, dissertation BTU Cottbus 2018; page numbers are PDF pages of the volume.
         ASSUMED = no source, listed when the script runs.
Needs beside it: bergama_heritage_v6d.py (drawing tools, surfaces) and bergama_kizil_avlu_plan_v2_1.py (places in plan).

Run (the file open in Archicad):  py -3 bergama_kizil_avlu_3d_v2_5.py --port N [--dry] [--precinct] [--houses F]       a second run replaces the first
Not saved: look at it first, then save.
"""
import json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bergama_heritage_v6d as H
import bergama_kizil_avlu_plan_v2_1 as K

W, X, E_ = -44.47, 3.06, 14.04                       # west front, inner face of the east wall, east end (m on the hall axis)
L = E_ - W
FLOOR, SILL, CROWN = 68.10, 71.00, 76.70             # vol. 1 pp. 70, 92
WSILL, WCROWN = 82.55, 87.05                         # upper windows, vol. 1 pp. 90-91
BOT, LOWEST = 61.10, 60.00                           # foundation of the hall (vol. 2 p. 1304); foot of the south wall
ROOM = 68.50                                         # ASSUMED remains of the inner walls beside the towers
LAYERS = {"hall": "KA 3D hall", "towers": "KA 3D towers", "courts": "KA 3D courts", "precinct": "KA 3D precinct", "tunnels": "KA 3D river tunnels"}
H.SURF["repair"], H.PICT["repair"] = ("Heritage repair brick", "936650"), ("wall", 0.075, 0.30)      # old brick x (A27F6B / A58B79), the two shades measured on photos, answer v3 Q4
H.SURF["lamella"] = ("Heritage dark lamella", "57534D")                                              # answer v3 Q4-D021
NOTES = ["south long wall: top line and openings from photos (vol. 2 pp. 1271, 1282; site photos), no measured elevation of it in the survey; +-0.5 m",
         "short wall ends beside the west front 69.0 m, inner walls beside the towers 68.5 to 70.0 m: heights ASSUMED",
         "stones of the gate in the middle of the forecourt portico drawn at the paving level 66.86", "marble strip beside the figure: place from photo F14, step levels assumed; depot roofs: slopes assumed",
         "west gate wall: simplified to one outline with its openings; shop fronts drawn as low walls",
         "basements and canals not drawn in 3D; scaffolding on the south wall not drawn",
         "repaired brick on the outside of the south wall: border read from photo F40, +-0.7 m; its steps drawn as one step", "lamella field, blocks, consoles, old pieces, checkerboard: sizes read from photos F14, F19, F26, about +-0.3 m; slat spacing ASSUMED",
         "river tunnels: places +-0.3 m; thickness of the outer side walls (as the vault, 1.40 m) and of the bed slab (0.50 m) ASSUMED; the 12 square openings in the crown not drawn, their places are not known",
         "new gravel path and river railing of 2025 not drawn: no measured outline"]


def sv(p):
    """monument m -> survey m"""
    x, y = K.model(p)
    return (x + K.ORIGIN[0], y + K.ORIGIN[1])


def poly(ring):
    r = [sv(p) for p in ring]
    return r if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(r, r[1:] + r[:1])) > 0 else r[::-1]       # counter-clockwise


def rect(x0, y0, x1, y1):
    return poly(K.rc(x0, y0, x1, y1))


def solid(g, ring, z0, z1, mat, holes=()):
    g.flat(poly(ring), z0, z1 - z0, mat, [poly(h) for h in holes])


def ew(s, b):
    """line along the hall axis at b, seen from the south (s = 1) or from the north (s = -1)"""
    return (sv((W, b)), sv((E_, b))) if s > 0 else (sv((E_, b)), sv((W, b)))


def em(s, c):
    """outline (a, z) for a face on ew(s)"""
    return [(a - W, z) for a, z in c] if s > 0 else [(E_ - a, z) for a, z in c][::-1]


def top(r, x0, x1, z0):
    """wall outline between two places, its upper edge following the ragged line r"""
    f = lambda x: next(p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]) for p, q in zip(r, r[1:]) if p[0] <= x <= q[0] + 1e-9)
    return [(x0, z0), (x1, z0), (x1, f(x1))] + [p for p in r if x0 + 1e-6 < p[0] < x1 - 1e-6][::-1] + [(x0, f(x0))]


class Houses(object):
    """outlines of the present-day houses, read live from the site file's list"""
    def __init__(self):
        self.h = []
        if "--houses" in sys.argv:
            self.h = [[tuple(p) for p in c] for c in json.load(open(sys.argv[sys.argv.index("--houses") + 1], encoding="utf-8"))]
            print("present-day houses: %d outlines" % len(self.h))
            return
        f = os.path.join(K.ROOT, "logs", "heritage_audit", "ctx_details.json")
        if not os.path.isfile(f):
            print("FLAG no house list %s: precinct walls not cut" % f)
            return
        near = lambda c: any(-345 < x < -20 and 85 < y < 315 for x, y in c)
        for e in json.load(open(f, encoding="utf-8")):
            d = e.get("d") or {}
            k = d.get("details") or {}
            if d.get("type") in ("Roof", "Slab") and str(d.get("id") or "").startswith(("BGA-houses", "BGA-structure")):
                c = outline(k.get("polygonOutline")) or outline(k)                       # roofs with their eaves, floors
                if c and near(c):
                    self.h.append(c)
            if d.get("type") == "Wall" and str(d.get("id") or "").startswith("BGA-houses"):
                p, q = k.get("begCoordinate"), k.get("endCoordinate")                    # wall bodies, both sides of the wall line
                if p and q and near([(p["x"], p["y"])]):
                    n = math.hypot(q["x"] - p["x"], q["y"] - p["y"]) or 1.0
                    t = (k.get("begThickness") or k.get("thickness") or 0.2) / 2.0 / n
                    u, v = -(q["y"] - p["y"]) * t, (q["x"] - p["x"]) * t
                    self.h.append([(p["x"] + u, p["y"] + v), (q["x"] + u, q["y"] + v), (q["x"] - u, q["y"] - v), (p["x"] - u, p["y"] - v)])
        print("present-day houses: %d outlines" % len(self.h))
        if not self.h:
            print("FLAG no house outlines found: precinct walls not cut")

    def on(self, ring):
        """does a present-day house stand on this piece (corners, edges' middles and centre tested)"""
        r = [K.model(p) for p in ring]
        q = r + [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(r, r[1:] + r[:1])]
        q.append((sum(p[0] for p in r) / len(r), sum(p[1] for p in r) / len(r)))
        side = lambda a, b, p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        cross = lambda a, b, c, d: side(a, b, c) * side(a, b, d) <= 0 and side(c, d, a) * side(c, d, b) <= 0
        ed = lambda c: list(zip(c, c[1:] + c[:1]))
        return any(any(H._in(p, c) for p in q) or any(H._in(p, r) for p in c) or any(cross(a, b, e, f) for a, b in ed(r) for e, f in ed(c)) for c in self.h)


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
# upper edge of the long walls, west to east: north from the elevation vol. 2 p. 1307, south from photos with the same levels
RAG = {-1: [(-44.47, 81.4), (-42.5, 81.5), (-42.4, 85.9), (-41.6, 87.5), (-37.9, 87.6), (-37.75, 82.5), (-34.95, 82.5), (-34.85, 87.5), (-33.4, 87.8), (-32.1, 87.6), (-32.0, 82.3), (-24.0, 82.1),
            (-14.0, 82.3), (-12.6, 82.5), (-12.5, 87.7), (-11.0, 88.0), (-6.0, 88.0), (2.9, 87.9), (4.2, 84.6), (8.0, 83.6), (8.2, 82.3), (10.9, 82.2), (11.1, 74.6), (13.2, 71.0), (14.04, 70.4)],
       1: [(-44.47, 81.4), (-42.5, 81.5), (-42.4, 85.7), (-41.5, 87.0), (-38.5, 87.0), (-38.4, 82.5), (-34.95, 82.5), (-34.85, 87.6), (-32.1, 87.6), (-32.0, 82.4), (-29.3, 82.4), (-29.2, 86.8),
           (-26.5, 86.8), (-26.4, 82.3), (-12.6, 82.5), (-12.5, 88.1), (-6.0, 88.3), (3.5, 88.2), (4.5, 89.2), (5.5, 90.05), (9.0, 89.95), (12.5, 89.6), (14.04, 88.8)]}
PIERS = {-1: [(-42.0, -37.9), (-34.85, -32.1), (-12.4, 3.0)], 1: [(-42.0, -38.5), (-34.85, -32.1), (-29.2, -26.5), (-12.4, 13.9)]}
BEAMS = [-43.2, -39.1, -34.9, -30.6, -26.2, -21.9, -17.7, -13.5, -9.9, -6.6]             # vol. 2 p. 1307, 4.25 to 4.30 m apart


def hall():
    g = H.G(*sv((W, 0.0)))
    g.round = True
    for s in (-1, 1):
        r = RAG[s]
        nic = [((p + q) / 2, q - p) for p, q in (K.NICHE_N if s < 0 else K.NICHE_S)]
        bo, bm, bi = (-12.72, -11.95, -10.45) if s < 0 else (12.58, 11.78, 10.25)        # outside, back of the niches, inside
        out, mid, ins = ew(s, bo), ew(s, bm), ew(-s, bi)
        m, mi = (lambda c, s=s: em(s, c)), (lambda c, s=s: em(-s, c))
        if s > 0:                                    # photos: 2nd, 4th and 5th niche open, square top
            op = [H.arch(nic[i][0], 2.5, SILL, 75.7, "rect") for i in (1, 3, 4)]
        else:                                        # vol. 2 p. 1307: four niches open, the west one closed; small door in the east
            op = [H.arch(nic[i][0], nic[i][1], SILL, CROWN) for i in (1, 2, 3, 4)] + [H.arch(1.4, 1.9, FLOOR, 71.2)]
        g.face(out[0], out[1], abs(bo - bm), m(top(r, W, X, BOT)), [m(o) for o in op], "brick")
        ni = [H.arch(c, w, SILL, CROWN) for c, w in nic] + ([H.arch(1.4, 1.9, FLOOR, 71.2)] if s < 0 else [])
        g.face(mid[0], mid[1], abs(bm - bi), m([(-39.27, BOT), (X, BOT), (X, 79.75), (-39.27, 79.75)]), [m(o) for o in ni], "brick")
        g.face(mid[0], mid[1], abs(bm - bi) - 0.30, m(top(r, -39.27, X, 79.75)), mat="brick")     # set back 0.30 above the frieze, vol. 1 p. 93
        # frieze between niches and windows: andesite, marble above it (vol. 1 p. 97: 78.80 to 79.75)
        for z0, z1, pr, mt in ((78.80, 79.20, 0.03, "stone"), (79.20, 79.75, 0.12, "plaster")):
            g.face(ins[0], ins[1], 0.3 + pr, mi([(-39.27, z0), (-11.7, z0), (-11.7, z1), (-39.27, z1)]), mat=mt, proud=pr)
        ring_(g, ins, mi, nic, CROWN)
        if s < 0:
            ring_(g, out, m, [nic[i] for i in (1, 2, 3, 4)], CROWN)
            ring_(g, out, m, [(c, 2.8) for c in (-8.5, -2.9)], WCROWN)                   # closed upper windows of the east part
        else:                                        # closed niches, newer brick
            for i in (0, 2):
                g.face(out[0], out[1], 0.05, m(H.arch(nic[i][0], nic[i][1], SILL, 75.1, "rect")), mat="repair", proud=0.012)
            repair_(g, out, m, -42.4, 13.9, FLOOR - 1.0, [(-42.4, 74.60), (nic[1][0], 73.40)], [(nic[i][0], 2.5) for i in (1, 3, 4)])
        if s < 0:                                    # north: closed west niche, band under and between the niches (vol. 2 p. 1308)
            g.face(out[0], out[1], 0.05, m(H.arch(nic[0][0], nic[0][1], SILL, CROWN)), mat="repair", proud=0.012)
            repair_(g, out, m, -42.4, -12.0, 68.70, [(-42.4, 72.60), (nic[0][0] + 1.6, 73.70)], [nic[i] for i in (1, 2, 3, 4)])
        repair_(g, ins, mi, -39.27, X, FLOOR, [(-39.27, 74.00)], nic, [(1.4, 1.9)] if s < 0 else [])      # inside up to 74.00 (vol. 1 p. 92)
        for x in BEAMS:                              # beam pockets of the portico roof (vol. 1 pp. 110, 120)
            w = 0.20 if x == BEAMS[0] else 0.39
            for z in ((76.90, 79.20) if s > 0 else (76.80, 79.15)):
                g.face(out[0], out[1], 0.05, m([(x - w, z), (x + w, z), (x + w, z + 0.82), (x - w, z + 0.82)]), mat="glass", proud=0.01)
        if s > 0:                                    # brick ledge above the portico roof (vol. 1 p. 110: 80.20 to 81.60)
            for i in range(4):
                z = 80.20 + 0.35 * i
                g.face(out[0], out[1], 0.10 + 0.09 * (i + 1), m([(-42.4, z), (13.9, z), (13.9, z + 0.35), (-42.4, z + 0.35)]), mat="brick", proud=0.09 * (i + 1))
        for x0, x1 in PIERS[s]:                      # marble bands of the window zone
            for z0, z1 in ((82.65, 83.05), (84.21, 84.33), (85.74, 85.85)):
                g.face(out[0], out[1], 0.4, m([(x0 - 0.05, z0), (x1 + 0.05, z0), (x1 + 0.05, z1), (x0 - 0.05, z1)]), mat="plaster", proud=0.10)
        # east end of the long wall, full thickness
        p, q = ew(s, -12.87 if s < 0 else 12.65)
        g.face(p, q, 2.42 if s < 0 else 2.30, m(top(r, X, E_, BOT)), mat="brick")
        y = lambda b: s * b
        o_ = 12.68 if s < 0 else 12.54               # outer face of the west front body, just behind the wall skin
        # west front: lower outer layer, main wall, inner layer with one niche
        solid(g, K.rc(-44.46, y(o_), -42.55, y(9.40)), BOT, 81.55, "brick")
        solid(g, K.rc(-43.27, y(9.40), -42.55, y(8.00)), BOT, 81.55, "brick")
        wt = 86.15 if s < 0 else 85.90                    # wing tops, vol. 2 p. 1305; the south wing has one piece up to 87.06
        solid(g, K.rc(-42.55, y(12.0), -39.27, y(10.45)), BOT, wt if s < 0 else 87.06, "brick")
        end = 3.85 if s < 0 else 3.50
        solid(g, K.rc(-42.55, y(10.45), -40.76, y(end)), BOT, wt, "brick")
        u, v = (sv((-39.27, -end)), sv((-39.27, -10.45))) if s < 0 else (sv((-39.27, 10.45)), sv((-39.27, end)))      # seen from the east
        c0 = (7.65 - end) if s < 0 else (10.45 - 7.25)
        w = 10.45 - end
        g.face(u, v, 1.49, [(0, BOT), (w, BOT), (w, wt), (0, wt)], [H.arch(c0, 2.85, SILL, CROWN)], "brick")
        ring_(g, (u, v), lambda q_: q_, [(c0, 2.85)], CROWN)
        for z0, z1, pr, mt in ((78.80, 79.20, 0.03, "stone"), (79.20, 79.75, 0.12, "plaster")):
            g.face(u, v, 0.3 + pr, [(0, z0), (w, z0), (w, z1), (0, z1)], mat=mt, proud=pr)
        k = [(0.0, 83.6), (-1.35, 85.3), (-1.35, wt), (0.0, wt)]                      # start of the relieving arch left hanging over the portal
        g.face(u, v, 1.6, k[::-1] if s < 0 else [(w - a, z) for a, z in k], mat="brick")
        for z in (82.55, 84.15, 86.03 if s < 0 else 85.53):              # marble corner blocks of the west front
            solid(g, K.rc(-42.62, y(o_ + 0.10), -41.9, y(11.8)), z, z + 0.37, "plaster")
        solid(g, K.rc(-44.47, y(15.10), -43.38, y(12.68)), BOT, 69.0, "stone")            # wall end beside the front, height ASSUMED
        if s < 0:
            solid(g, K.rc(-44.37, -19.43, -43.39, -17.79), 65.0, 69.0, "stone")
        # east end: masonry between the hall and the outer recess, with the stair wells open
        hi = 84.6 if s < 0 else 89.5
        ap = lambda a0, a1, n: K.arc(K.APSE[0], K.APSE[1], K.APSE[2], a0, a1, n)
        a0, a1, a2 = (210.3, 250.9, 269.9) if s < 0 else (146.6, 106.4, 90.1)
        solid(g, [(X, y(8.12)), (X, y(4.5))] + ap(a0, a1, 10) + [(8.20, y(8.12))], BOT, 82.0 if s < 0 else 84.9, "brick")
        solid(g, [(8.45, y(8.12)), (11.15, y(8.12)), (11.15, y(10.45)), (8.45, y(10.45))], BOT, 82.2 if s < 0 else hi, "brick")
        solid(g, [(11.15, y(8.12))] + ap(a1, a2, 6) + [(E_, y(10.45)), (11.15, y(10.45))], BOT, 73.0 if s < 0 else hi, "brick")
        solid(g, K.rc(X, y(9.07), 4.03, y(10.45)), BOT, hi, "brick")
        solid(g, K.rc(X, y(8.12), 4.03, y(9.07)), 71.0, hi, "brick")                      # over the stair door
        for i in range(12):                          # steps, 0.33 m deep (vol. 2 p. 1301), rise ASSUMED 0.20 m
            solid(g, K.rc(4.05 + 0.33 * i, y(8.15), 4.38 + 0.33 * i, y(9.60)), BOT, FLOOR + 0.20 * (i + 1), "stone")
        # church foundations and block foundations of the inner columns
        for q0 in (((-34.35, -6.95, 2.96, -5.60), (-34.35, -10.45, -33.0, -6.95), (-34.35, -5.60, -33.0, -0.60)) if s < 0 else ((-33.0, 5.30, 2.96, 6.65), (-34.35, 1.55, -33.0, 10.20))):
            solid(g, K.rc(*q0), BOT, 70.25, "stone_d")
        for x0 in (-11.70, -7.45, -3.20, 1.28):
            q0 = (x0, -8.50, x0 + 1.70, -6.95) if s < 0 else (x0, 6.65, x0 + 1.70, 8.30)
            solid(g, K.rc(*q0), BOT, FLOOR + 0.02, "stone")
    # low middle of the recess, floor with basin and trench, podium, base of the statue
    solid(g, [(X, -4.5), (X, 4.5)] + K.arc(K.APSE[0], K.APSE[1], K.APSE[2], 146.6, 210.3, 14), BOT, 70.4, "brick")
    pits = [(K.rc(-20.50, -5.58, -15.30, 5.28), 67.58), (K.rc(-13.30, -5.58, -11.90, 5.28), 66.48)]                    # vol. 1, basin and trench
    solid(g, K.rc(-39.27, -10.45, X, 10.25), BOT, FLOOR, "trim", [p for p, _z in pits])
    for p, z in pits:
        solid(g, p, BOT, z, "stone_d")
    solid(g, K.rc(-42.55, -3.85, -39.27, 3.50), BOT, FLOOR + 0.02, "plaster")
    solid(g, K.rc(-10.65, -4.30, X, 4.45), FLOOR, FLOOR + 1.26, "trim")
    solid(g, K.rc(-3.50, -2.35, 1.35, 2.40), FLOOR + 1.26, FLOOR + 1.61, "plaster", [K.rc(-2.05, -1.10, 0.05, 0.80)])
    return g


def repair_(g, pq, m, x0, x1, z0, tops, ops, doors=()):
    """thin skin of repaired brick from z0 up to tops [(from x, z)], open at the niches (above SILL) and at doors"""
    cut = sorted({x0, x1} | {c + d * w / 2 for c, w in list(ops) + list(doors) for d in (-1, 1)} | {a for a, _z in tops})
    cut = [x for x in cut if x0 <= x <= x1]
    for a, b in zip(cut, cut[1:]):
        c = (a + b) / 2
        if b - a < 0.01 or any(abs(c - p) < w / 2 for p, w in doors):
            continue
        z = SILL if any(abs(c - p) < w / 2 for p, w in ops) else [z for x, z in tops if x <= c][-1]
        g.face(pq[0], pq[1], 0.04, m([(a, z0), (b, z0), (b, z), (a, z)]), mat="repair", proud=0.008)


def ring_(g, pq, m, ops, crown):
    """ring of long bricks round the niche arches"""
    for c, w in ops:
        r = w / 2.0
        for i in range(21):
            a0, a1 = math.pi * (i + 0.06) / 21, math.pi * (i + 0.94) / 21
            f = lambda t, q: (c - q * math.cos(t), crown - r + q * math.sin(t))
            g.face(pq[0], pq[1], 0.06, m([f(a0, r), f(a0, r + 0.6), f(a1, r + 0.6), f(a1, r)][::-1]), mat="stone_d", proud=0.02)


# ---------------- towers and the rooms beside them ----------------
def towers():
    g = H.G(*sv((0.0, 0.0)))
    g.round = True
    cir = lambda c, r, n=48: K.arc(c[0], c[1], r, 0, 360.0 * (n - 1) / n, n - 1)
    solid(g, K.rc(-5.80, -43.05, 8.60, -12.90), BOT, 67.50, "stone_d")                    # floors; vol. 2 p. 1303
    solid(g, K.rc(-5.85, 12.70, 8.45, 42.60), LOWEST, 67.40, "stone_d")
    solid(g, K.rc(-5.85, 42.60, 8.45, 54.10), LOWEST, 66.95, "stone_d")                   # vol. 1 p. 135, floor of the building over it
    solid(g, cir((0.0, -33.16), K.TOWER_IN), 67.50, 68.75, "trim")
    for s in (-1, 1):
        x, bi, bo = K.TOWERS[s]
        c, ci = (x, bo), (x, bi)
        for r in K.tower_rings(s):
            solid(g, r, BOT, 79.20, "drum")
        b0, b1 = (73.35, 73.75) if s < 0 else (73.41, 73.83)                              # ashlar band, vol. 1 p. 111
        for r in K.tower_rings(s, K.TOWER_OUT + 0.05):
            solid(g, r, b0, b1, "trim")
        e0, e1 = K.EAST[s]
        solid(g, K.rc(5.70, e0, 8.50, e1), 78.60, 79.90, "drum")                          # over the east niche
        ho = [cir(ci, K.TOWER_IN)]
        solid(g, [(max(p, -6.80), q) for p, q in cir(c, K.TOWER_OUT)], 79.20, 80.20, "drum", ho)
        # brick wall round the dome, marble frieze, plaited band (vol. 1 p. 138: wall 84.16; vol. 2 p. 1303)
        lev = [(80.20, 81.00), (81.00, 81.80), (81.80, 82.60), (82.60, 83.36), (83.36, 83.71), (83.71, 84.16)] + ([(84.16, 84.70)] if s < 0 else [])
        inn = lambda z: math.sqrt(max(1.7 ** 2, K.TOWER_IN ** 2 - (z - 80.10) ** 2))      # inside of the dome, 6.00 m high
        for z0, z1 in lev:
            band = z0 == 83.36
            g.soft = z0 not in (83.36, 83.71)            # the brick rings are one wall, no lines between them
            solid(g, cir(c, K.TOWER_OUT + (0.28 if band else 0.05)), z0, z1, "plaster" if band else "brick" if z0 < 83 else "stone", [cir(ci, inn(z0))])
            g.soft = False
        for i in range(24):                          # marble consoles of the frieze
            if s > 0 and 9 <= i <= 15:               # west side of the south tower: only three left (photo F26), below
                continue
            t = math.radians(15 * i)
            q = [(c[0] + r * math.cos(t + d / r), c[1] + r * math.sin(t + d / r)) for r, d in ((7.9, -0.3), (8.35, -0.3), (8.35, 0.3), (7.9, 0.3))]
            solid(g, q, 80.20, 80.87, "plaster")
        # roof as rings, one smooth skin over them
        if s < 0:                                    # low roof and glass lantern
            pr = [(8.15, 84.70), (6.6, 85.20), (5.1, 85.70), (3.25, 86.30), (3.20, 86.70), (2.10, 86.72)]     # raised ring 6.50 m wide, photo F14
        else:                                        # lead roof of 2008: flat cone, open round hole 1.15 m wide at 86.80 (vol. 1 pp. 113, 141; vol. 2 p. 1303)
            pr = [(8.15 - 7.575 * i / 6.0, 84.20 + 2.60 * i / 6.0) for i in range(7)]
        for (r0, z0), (r1, z1) in zip(pr, pr[1:]):
            h = inn(z0) if z0 < 86.0 else (1.65 if s < 0 else 0.575)
            if r1 > h + 0.15 and z1 - z0 > 0.05:
                solid(g, cir(c, r1 - 0.03), z0, z1, "stone_d", [cir(ci, h)] if h else [])
            a, b = poly(cir(c, r0)), poly(cir(c, r1))
            g.soft = "all"
            g.loft(a, z0, b, z1, "dome")
            g.soft = False
        if s < 0:
            o = sv(c)
            g.rev(o, [(2.05, 86.70), (2.05, 88.60)], "glass", 8, 22.5)            # eight sides, 4.00 m wide
            for i in range(8):
                t = math.radians(45 * i)
                g.rev(sv((c[0] + 2.10 * math.cos(t + math.pi / 8), c[1] + 2.10 * math.sin(t + math.pi / 8))), [(0.06, 86.70), (0.06, 88.60)], "metal", 6)
            g.rev(o, [(2.30, 88.60), (0.10, 89.80)], "dome", 8, 22.5)
        for q in (K.SIDE_N if s < 0 else K.SIDE_S):
            solid(g, K.rc(*q), BOT, 79.90, "drum")
    # straight walls: east side from the elevation vol. 2 p. 1313
    for a0, y0, a1, y1, z, mt in ((8.58, -37.50, 9.66, -28.95, 80.40, "stone"), (8.58, -28.95, 9.66, -12.87, 69.70, "stone"), (8.70, -25.30, 9.55, -23.40, 75.00, "stone_d"),
                                  (8.45, 12.65, 9.58, 16.90, 68.30, "stone"), (8.45, 18.90, 9.58, 28.90, 68.30, "stone"), (8.45, 28.90, 9.58, 41.40, 80.30, "stone"), (8.28, 41.40, 9.56, 54.10, 72.00, "stone")):
        solid(g, K.rc(a0, y0, a1, y1), LOWEST if y0 > 0 else BOT, z, mt)
    for q in K.ROOM_N:
        solid(g, K.rc(*q), BOT, 70.0, "stone")
    for q in K.ROOM_S:
        solid(g, K.rc(*q), LOWEST, ROOM, "stone")
    # roofs of the depot of 2006 over the room south of the south tower, about 72 m; places from photo F14, slopes ASSUMED
    solid(g, K.rc(-1.60, 43.00, 8.28, 54.08), 71.55, 71.85, "stone")
    g.face(sv((-5.80, 54.08)), sv((-1.60, 54.08)), 11.08, [(0, 71.55), (4.20, 71.55), (2.10, 72.25)], mat="tile")
    # west fronts: outline and openings from vol. 2 p. 1304; m = place of the tower axis on the face
    def front(y0, y1, tp, holes=(), t=1.0):
        u, v = sv((-6.80, y0)), sv((-6.80, y1))
        g.face(u, v, t, [(0, LOWEST), (y1 - y0, LOWEST)] + tp[::-1], holes, "stone", 0.04)
        return u, v
    m, w = 43.11 - 33.2, 43.11 - 22.10               # north tower
    oval = [(m + 0.65 * math.cos(math.radians(a)), 77.0 + 1.0 * math.sin(math.radians(a))) for a in range(0, 360, 15)]
    dr = H.arch(m - 7.4, 1.3, 67.66, 71.0)
    u, v = front(-43.11, -22.10, [(0, 71.0), (m - 9.4, 71.9), (m - 8.6, 73.8), (m - 6.1, 75.5), (m - 5.5, 77.9), (m - 4.6, 80.2), (m + 4.4, 80.2), (m + 5.2, 78.9), (m + 7.2, 76.2), (m + 7.9, 74.1),
                                  (m + 8.4, 72.1), (m + 8.7, 70.2), (w, 69.9)], [oval, dr])
    front(-19.59, -12.90, [(0, 69.4), (4.6, 70.5), (6.69, 72.6)])
    g.face(u, v, 0.3, [(m - 8.6, 73.35), (m + 7.9, 73.35), (m + 7.9, 73.75), (m - 8.6, 73.75)], mat="trim", proud=0.055)
    g.ring(u, v, dr, 0.4, "brick", 0.065)
    g.face(u, v, 0.05, dr, mat="timber", proud=-0.4)
    g.face(u, v, 0.05, oval, mat="glass", proud=-0.25)
    g.face(u, v, 0.10, H.grow(oval, 0.42, False), [oval], "brick", 0.06)
    for z, wd in ((75.5, 4.45), (79.2, 4.45)):       # brick arch of the closed great door, relieving arch above
        g.ring(u, v, [(m - wd / 2, z - 3.0), (m + wd / 2, z - 3.0)] + H.arch(m, wd, z - 2.5, z, "flat")[2:], 0.5 if z < 77 else 0.85, "brick", 0.065)
    g.face(u, v, 0.03, [(m - 2.08, 67.5), (m + 2.19, 67.5), (m + 2.19, 74.6), (m - 2.08, 74.6)], mat="stone_d", proud=0.05)      # rubble filling of the great door
    front(12.70, 19.32, [(0, 69.2), (2.0, 68.7), (6.62, 68.2)])                          # south tower
    m, w = 33.2 - 22.36, 54.10 - 22.36
    big = H.arch(m - 0.17, 4.43, 74.1, 78.6, "flat")
    op = [H.arch(m + d, wd, z0, z1, "rect") for d, wd, z0, z1 in ((-6.2, 0.9, 67.8, 70.9), (8.6, 0.9, 68.0, 70.6), (10.4, 1.8, 69.0, 70.4), (15.05, 1.2, 69.1, 70.6), (18.4, 1.2, 69.1, 70.6))]
    u, v = front(22.36, 54.10, [(0, 72.2), (m - 7.9, 72.9), (m - 7.4, 79.9), (m + 6.8, 79.9), (m + 7.4, 73.0), (m + 7.5, 71.9), (w, 71.9)], [big] + op)
    for x0, x1 in ((m - 7.7, m - 2.40), (m + 2.06, m + 7.3)):
        g.face(u, v, 0.3, [(x0, 73.41), (x1, 73.41), (x1, 73.83), (x0, 73.83)], mat="trim", proud=0.055)
    g.ring(u, v, big, 0.55, "brick", 0.065)
    g.face(u, v, 0.06, big, mat="glass", proud=-0.45)                                    # lamella field of 2007 (vol. 1 p. 43, photo F26)
    zt = lambda a: next(p[1] + (q[1] - p[1]) * (a - p[0]) / (q[0] - p[0]) for p, q in zip(big[2:], big[3:]) if q[0] <= a <= p[0] + 1e-9)
    c, hw = m - 0.17, 4.43 / 2
    g.soft = True
    for i in range(30):                              # slats
        z = 74.16 + 0.15 * i
        xs = [a for a in [c - hw + 0.02 + k * (2 * hw - 0.04) / 60 for k in range(61)] if zt(a) >= z + 0.09]
        if len(xs) > 1:
            g.face(u, v, 0.08, [(xs[0], z), (xs[-1], z), (xs[-1], z + 0.09), (xs[0], z + 0.09)], mat="lamella", proud=-0.34)
    for k in range(9):                               # uprights, eight panels
        a = c - hw + 0.03 + k * (2 * hw - 0.06) / 8
        g.face(u, v, 0.05, [(a - 0.03, 74.1), (a + 0.03, 74.1), (a + 0.03, zt(min(max(a, c - hw + 0.03), c + hw - 0.03)) - 0.01), (a - 0.03, zt(min(max(a, c - hw + 0.03), c + hw - 0.03)) - 0.01)], mat="lamella", proud=-0.29)
    g.soft = False
    for a, b in ((c - hw - 0.80, c - hw), (c + hw, c + hw + 0.70)):                      # light blocks at the foot of the opening
        g.face(u, v, 0.4, [(a, 74.45), (b, 74.45), (b, 74.80), (a, 74.80)], mat="plaster", proud=0.12)
    for d, k in ((-4.3, 1), (-1.95, 1), (2.25, 1), (0.2, 0), (4.6, 0)):                  # consoles left on the drum and two square holes
        x = -math.sqrt((K.TOWER_OUT + 0.05) ** 2 - d * d)
        y = 33.03 + d
        solid(g, K.rc(x - (0.45 if k else 0.02), y - 0.28, x + 0.25, y + 0.28), 80.25, 80.90, "plaster" if k else "glass")
    for i, o in enumerate(op):
        g.face(u, v, 0.06, o, mat="timber" if i < 2 else "glass", proud=-0.4)
    # south wall at the court (vol. 2 p. 1310): high piece with windows, two buttress arches
    solid(g, [(-45.12, 53.14), (-42.41, 55.25), (-42.41, 54.12), (-44.94, 52.89)], LOWEST, 67.70, "stone")
    x0 = -42.41
    u, v = sv((x0, 55.25)), sv((9.56, 55.25))
    f = lambda c: [(a - x0, z) for a, z in c]
    g.face(u, v, 1.13, f([(x0, LOWEST), (-34.3, LOWEST), (-34.3, 67.7), (x0, 67.7)]), mat="stone")
    win = [f([(a, z0), (b, z0), (b, z1), (a, z1)]) for a, b, z0, z1 in ((-31.7, -30.4, 69.4, 71.2), (-25.75, -24.6, 69.6, 71.3), (-20.5, -19.3, 68.9, 70.8), (-17.4, -16.6, 68.2, 69.75), (-14.25, -13.1, 69.85, 71.4), (-9.0, -7.9, 67.9, 69.9))]
    g.face(u, v, 1.13, f([(-34.3, LOWEST), (-27.4, LOWEST), (-27.4, 71.7), (-34.3, 71.7)]), win[:1], "stone_d")
    g.face(u, v, 1.13, f([(-27.4, LOWEST), (9.56, LOWEST), (9.56, 67.0), (3.2, 67.9), (-2.5, 68.2), (-3.0, 71.4), (-5.8, 72.2), (-6.0, 75.6), (-27.4, 75.75)]), win[1:], "stone")
    for o in win:
        g.face(u, v, 0.06, o, mat="glass", proud=-0.4)
    g.face(u, v, 0.4, f([(-27.3, 73.41), (-6.0, 73.41), (-6.0, 73.83), (-27.3, 73.83)]), mat="trim", proud=0.05)
    for a0, a1 in ((-25.10, -22.20), (-15.90, -12.85)):                                  # vol. 1 p. 173: radius 5 m, underside 68.45, top 69.85
        t = [(0.1 + 5.0 * math.sin(math.radians(9 * i)), 63.45 + 5.0 * math.cos(math.radians(9 * i))) for i in range(11)]
        prof = [(5.1, LOWEST), (8.05, LOWEST), (8.05, 64.0), (7.2, 66.3), (5.5, 68.4), (3.2, 69.85), (0.1, 69.85)] + t
        g.face(sv((a1, 63.30)), sv((a1, 55.25)), a1 - a0, [(8.05 - d, z) for d, z in prof][::-1], mat="stone")
    return g


# ---------------- side courts and forecourt: what lies there today ----------------
def courts():
    g = H.G(*sv((-40.0, 0.0)))
    g.round = True
    n = 0
    for lay, kind, r in shapes(K.side_courts) + shapes(K.forecourt):
        if lay != K.FLOOR:
            continue
        x0, y0, x1, y1 = min(p[0] for p in r), min(p[1] for p in r), max(p[0] for p in r), max(p[1] for p in r)
        if x0 < -61:                                 # gate in the middle of the forecourt portico
            z, mt = 66.86, "stone"
        elif x0 < -56:                               # portico of the forecourt, 67.17 (vol. 1 p. 163)
            z, mt = 67.17, "stone"
        elif x0 < -46.5:                             # slabs of the portico floor, 67.45 (vol. 1 p. 161)
            z, mt = 67.45, "plaster"
        elif x1 < -42:                               # row between forecourt and side courts, top layer missing (vol. 1 p. 157)
            z, mt = 66.72, "stone"
        else:                                        # side courts 67.10 to 67.20 (vol. 1 pp. 110, 120)
            z, mt = 67.15, "stone"
        if mt == "plaster":
            solid(g, K.rc(x0 + 0.01, y0 + 0.01, x1 - 0.01, y1 - 0.01), 67.20, z, mt)
        else:
            solid(g, r, 65.0, z, mt)
        n += 1
    for c, rim in zip(K.BASINS, (66.70, 66.72)):
        q = K.basin(c)
        solid(g, K.rc(c[0] - 0.30, c[1] - 0.32, c[2] + 0.30, c[3] + 0.32), 64.8, rim, "stone_d", [q])
        solid(g, q, 64.8, c[4], "stone_d")
        for o in c[5]:
            solid(g, K.arc(o[0], o[1], 1.15, 0, 345, 23), 64.8, rim, "stone_d", [K.arc(o[0], o[1], 0.875, 0, 345, 23)])
            solid(g, K.arc(o[0], o[1], 0.875, 0, 345, 23), 64.8, c[4], "stone_d")
    for q in K.PEDESTALS:                            # marble pedestals at the foot of the hall walls, 1.00 m high
        solid(g, K.rc(*q), 66.5, 68.5, "plaster")
    solid(g, K.rc(-22.70, 38.50, -20.95, 40.90), 65.0, 66.85, "stone")                    # base in the middle of the south court
    # the support figure rebuilt in the south court in 2013: 8.5 m high (Hurriyet Daily News), headpiece well over 2 m (Bachmann, e-Forschungsberichte 2014/3)
    c, z = (-22.20, 18.38), 67.15                        # third foundation from the east corner of the portico (answer v3, Q8)
    st = [(12.70, 20.10, 67.18), (20.10, 20.50, 66.98), (20.50, K.BASINS[1][1] - 0.34, 66.80)]      # strip 4.60 m wide (Bachmann 2014 p. 109), levels ASSUMED
    for y0, y1, zt in st:
        solid(g, K.rc(-24.10, y0, -19.50, y1), 66.0, zt, "plaster")
    for i in range(5):                                   # checkerboard between hall wall and figure, 5 x 5 dark squares set on their corner (photo F14)
        for k in range(5):
            x, y = -24.10 + 0.92 * (i + 0.5), 12.80 + 0.73 * (k + 0.5)
            solid(g, [(x - 0.44, y), (x, y - 0.35), (x + 0.44, y), (x, y + 0.35)], 67.17, 67.19, "trim")
    sq = lambda a, z0, z1, e=c, mt="plaster": solid(g, K.rc(e[0] - a, e[1] - a, e[0] + a, e[1] + a), z0, z1, mt)
    sq(1.10, z, z + 0.30)                                # pedestal 2.60 m, figure with capital 5.87 m (vol. 1 p. 126); shapes from photo F19
    sq(0.75, z + 0.30, z + 2.40)
    sq(0.86, z + 2.40, z + 2.60)
    s, f = sv(c), z + 2.60
    # figure after photos F19 (2018) and F36 (2019): slab, back pillar, pleated robe, sleeves, headcloth, dark lion head and arms, square capital, shield-shaped crown; faces south
    at = lambda x, y: sv((c[0] + x, c[1] + y))
    oval = lambda rx, ry, y=0.0, wave=0.0, n=48, x=0.0: poly([(c[0] + x + (rx + wave * math.cos(12 * t)) * math.cos(t), c[1] + y + (ry + wave * math.cos(12 * t)) * math.sin(t)) for t in (2 * math.pi * i / n for i in range(n))])
    box = lambda h: poly(K.rc(c[0] - h, c[1] - h, c[0] + h, c[1] + h))

    def body(st, mt):
        for (a, za), (b, zb) in zip(st, st[1:]):
            g.loft(a, f + za, b, f + zb, mt)
    solid(g, K.rc(c[0] - 0.50, c[1] - 0.46, c[0] + 0.50, c[1] + 0.46), f, f + 0.12, "plaster")
    solid(g, K.rc(c[0] - 0.38, c[1] - 0.44, c[0] + 0.38, c[1] - 0.10), f + 0.12, f + 3.56, "plaster")
    g.soft = "all"
    body([(oval(0.43, 0.34, 0, 0.025), 0.12), (oval(0.41, 0.31, 0, 0.022), 0.9), (oval(0.41, 0.30, 0, 0.018), 1.7), (oval(0.36, 0.26, 0, 0.010), 2.25), (oval(0.35, 0.25), 2.32)], "plaster")
    body([(oval(0.37, 0.27), 2.32), (oval(0.37, 0.27), 2.38), (oval(0.42, 0.31, 0.02), 2.70), (oval(0.46, 0.26), 2.92), (oval(0.40, 0.22), 3.04), (oval(0.20, 0.18), 3.10)], "plaster")
    for k in (-1, 1):                                    # feet, sleeves, headcloth ends
        body([(oval(0.10, 0.17, 0.30, x=0.16 * k), 0.12), (oval(0.08, 0.13, 0.30, x=0.16 * k), 0.22), (oval(0.02, 0.03, 0.26, x=0.16 * k), 0.25)], "stone_d")
        ov = lambda r, x=k * 0.50: poly([(c[0] + x + r * math.cos(math.radians(20 * i)), c[1] + r * math.sin(math.radians(20 * i))) for i in range(18)])
        body([(ov(0.13), 2.50), (ov(0.14), 2.80), (ov(0.10, k * 0.44), 2.98), (ov(0.02, k * 0.38), 3.03)], "plaster")
    body([(oval(0.25, 0.25, 0.02), 2.86), (oval(0.27, 0.24, 0.0), 3.05), (oval(0.27, 0.22, -0.02), 3.35), (oval(0.22, 0.18, -0.04), 3.52), (oval(0.05, 0.05, -0.04), 3.58)], "plaster")
    body([(oval(0.10, 0.08, 0.16), 2.98), (oval(0.19, 0.16, 0.12), 3.10), (oval(0.20, 0.18, 0.12), 3.28), (oval(0.17, 0.15, 0.10), 3.44), (oval(0.05, 0.05, 0.08), 3.52)], "stone_d")
    body([(oval(0.07, 0.07, 0.28), 3.12), (oval(0.10, 0.12, 0.28), 3.18), (oval(0.09, 0.11, 0.27), 3.28), (oval(0.05, 0.06, 0.22), 3.36)], "stone_d")
    g.rev(at(0.50, 0.02), [(0.07, f + 1.62), (0.09, f + 1.72), (0.06, f + 1.84), (0.09, f + 2.50)], "stone_d", 14)                                # left arm hangs down
    g.rev(at(-0.50, 0.02), [(0.09, f + 2.22), (0.09, f + 2.50)], "stone_d", 14)                                                                    # right arm, forearm reaches out to the south
    ring_ = lambda r: [(5 + r * math.cos(math.radians(20 * i)), f + 2.26 + r * math.sin(math.radians(20 * i))) for i in range(18)]
    g.face(at(-5.50, 0.45), at(4.50, 0.45), 0.45, ring_(0.075), mat="stone_d")
    g.face(at(-5.50, 0.58), at(4.50, 0.58), 0.15, ring_(0.10), mat="stone_d")
    body([(box(0.40), 3.66), (box(0.37), 3.80), (box(0.39), 3.98), (box(0.46), 4.14), (box(0.50), 4.24)], "plaster")
    g.soft = False
    sq(0.42, f + 3.56, f + 3.66)
    sq(0.56, f + 4.24, f + 4.42)
    half = [(0.40, 4.42), (0.56, 4.62), (0.65, 4.90), (0.66, 5.20), (0.62, 5.55), (0.55, 5.87)]
    g.face(at(-5, 0.30), at(5, 0.30), 0.60, [(5 + x, f + h) for x, h in half] + [(5 - x, f + h) for x, h in half[::-1]], mat="plaster")
    # four old pieces on modern bases, on the foundations beside the figure (photos F14, F19): west, west, west (round capital), east
    for a, h0, prof in ((-34.90, 1.15, [(0.50, 0), (0.55, 0.5), (0.50, 1.10)]), (-30.65, 1.15, [(0.42, 0), (0.46, 0.5), (0.40, 0.9), (0.20, 1.15)]),
                        (-26.35, 1.15, [(0.42, 0), (0.45, 0.9), (0.62, 1.5), (0.64, 1.9)]), (-17.75, 0.80, [(0.40, 0), (0.44, 0.5), (0.36, 0.9), (0.18, 1.15)])):
        e = (a, 18.38)
        sq(0.55, z, z + h0, e, "stone_d")
        g.rev(sv(e), [(q, z + h0 + w) for q, w in prof], "plaster", 14)
    solid(g, K.rc(21.85, 9.02, 23.94, 12.29), 65.92, 69.07, "stone")                      # masonry block east of the hall (vol. 1 p. 169: 3.15 m high)
    solid(g, K.rc(23.94, 7.44, 25.92, 12.29), 65.92, 69.07, "stone")
    print("courts: %d foundations and slabs" % n)
    return g


def shapes(f):
    del K.E[:]
    f()
    return list(K.E)


# ---------------- precinct wall ----------------
def precinct(hs):
    g = H.G(*sv((-150.0, 0.0)))
    # south wall, long piece (vol. 2 p. 1310): 1.5 m steps, left out where a house stands
    tp = [(-135.60, 66.2), (-111.0, 66.4), (-105.0, 67.4), (-92.0, 67.7), (-84.0, 67.2), (-80.8, 65.5), (-72.70, 64.4)]
    n = 42
    st = [-135.60 + 62.90 * i / n for i in range(n + 1)]
    runs = []
    for a, b in zip(st, st[1:]):
        if b > -82.4 or hs.on(K.rc(a, 50.53, b, 51.45)):         # east of it the south river tunnel (Beilage 14) lies in the way: its vault is as high as the wall
            continue
        if runs and abs(runs[-1][1] - a) < 1e-6:
            runs[-1][1] = b
        else:
            runs.append([a, b])
    u, v = sv((-135.60, 51.45)), sv((-72.70, 51.45))
    for a, b in runs:
        g.face(u, v, 0.92, [(x + 135.60, z) for x, z in top(tp, a, b, LOWEST)], mat="stone")
    kept = sum(b - a for a, b in runs)
    # round recess, top 64.75 (vol. 1 p. 171)
    k = 0
    for i in range(12):
        a0, a1 = 9.6 + 14.2 * i, 9.6 + 14.2 * (i + 1)
        r = K.arc(-147.70, 51.33, 7.70, a0, a1, 4) + K.arc(-147.70, 51.33, 6.68, a1, a0, 4)
        if not hs.on(r):
            solid(g, r, LOWEST, 64.75, "stone")
            k += 1
    print("precinct: %.0f of 63 m of the south wall kept, %d of 12 pieces of the round recess; the rest lies under present-day houses" % (kept, k))
    # west gate wall (vol. 2 p. 1312), street level 68.10; it stands with the houses built against it
    def wall(a, t, y0, y1, tp_, holes=()):
        p, q = sv((a, y0)), sv((a, y1))
        g.face(p, q, t, [(y - y0, z) for y, z in top(tp_, y0, y1, 66.5)], [[(y - y0, z) for y, z in h] for h in holes], "stone")
        return p, q, y0
    gate = H.arch(-46.25, 2.5, 68.10, 76.3)
    p, q, o = wall(-251.62, 1.57, -52.21, -40.40, [(-52.21, 77.4), (-49.4, 77.8), (-49.0, 78.38), (-46.0, 78.2), (-43.9, 77.5), (-40.6, 77.2), (-40.4, 75.5)], [gate])
    g.face(p, q, 0.5, [(y - o, z) for y, z in gate], mat="stone_d", proud=-0.6)
    mid = [(-40.40, 71.6), (-34.75, 71.6), (-34.7, 75.3), (-34.3, 76.3), (-31.5, 76.5), (-30.3, 75.9), (-27.35, 75.7), (-27.3, 71.3), (-26.25, 71.3), (-26.2, 75.9), (-23.9, 75.6), (-20.3, 75.5), (-17.05, 75.3),
           (-17.0, 71.5), (-14.95, 71.5), (-14.9, 75.3), (-12.95, 75.2), (-12.9, 71.2), (-9.95, 71.2), (-9.9, 75.2), (-8.27, 75.2)]
    nic = [H.arch(y, 2.29, 70.22, 75.0) for y in (-32.30, -22.10)]                        # niches 2.29 x 4.78 m, vol. 1 p. 176
    p, q, o = wall(-251.04, 1.0, -40.40, -8.27, mid, nic)
    g.face(p, q, 0.10, [(y - o, z) for y, z in nic[1]], mat="timber", proud=-0.5)
    wall(-251.56, 1.54, -8.27, -5.46, [(-8.27, 75.2), (-6.5, 75.0), (-5.46, 74.4)])
    for y in K.HALF_COL:                             # engaged columns, 5.90 m high, 0.79 m thick (vol. 1 p. 177)
        g.rev(sv((-251.22, y)), [(0.40, 68.10), (0.38, 74.00)], "stone_d", 20)
    for y in (-47.68, -44.82):                       # marble jambs of the north gate
        solid(g, K.rc(-251.74, y - 0.17, -251.40, y + 0.17), 68.10, 74.6, "plaster")
    print("west gate wall: %s" % ("houses touch it" if hs.on(K.rc(-251.62, -52.21, -250.05, -5.46)) else "no house touches it"))
    return g


# ---------------- river tunnels ----------------
# side of each tube as (upstream point, downstream point), Beilage 14, +-0.3 m; lengths vol. 1 p. 173
TUBES = [(((-195.40, -66.00), (-67.25, 35.65)), ((-202.40, -60.15), (-66.00, 48.00)), 194.75), (((-205.10, -59.25), (-66.00, 51.00)), ((-209.60, -52.05), (-68.50, 60.25)), 181.20)]
BED, SPRING, UNDER = (59.93, 57.80), (62.20, 60.40), (66.38, 64.93)                       # paved bed, top of the side walls, underside of the crown: upstream, downstream (vol. 1 p. 191; vol. 2 p. 1064)
SHELL, BEDSLAB, HALFMID = 1.40, 0.50, 1.18                                               # vault shell vol. 1 p. 177; bed slab ASSUMED; half of the middle wall as drawn


def tunnels():
    g = H.G(*sv((-135.0, -5.0)))
    g.round = True
    n = 40
    for k, (l0, l1, L_) in enumerate(TUBES):
        run = lambda ln, d: (lambda a, b, s: (a[0] + (b[0] - a[0]) * d / s, a[1] + (b[1] - a[1]) * d / s))(ln[0], ln[1], math.dist(*ln))
        for i in range(n):
            f = (i + 0.5) / n
            lv = lambda p: p[0] + (p[1] - p[0]) * f
            p, q = run(l0, L_ * i / n), run(l1, L_ * i / n)                            # seen looking upstream; body runs downstream
            c, q2 = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), run(l1, L_ * (i + 1) / n)
            ax = (q2[0] - q[0], q2[1] - q[1])
            al = math.hypot(*ax)
            nx = (-ax[1] / al, ax[0] / al)                                              # across the tube, towards the south side
            w = abs((q[0] - p[0]) * nx[0] + (q[1] - p[1]) * nx[1]) / 2
            zb, zs, zc = lv(BED), lv(SPRING), lv(UNDER)
            rise = zc - zs
            R = (w * w + rise * rise) / (2 * rise)
            oz = zc - R
            am = math.asin(min(1.0, w / R)) if rise <= w else math.pi - math.asin(w / R)
            inner = [(-w, zb), (w, zb)] + [(R * math.sin(am - 2 * am * j / 24), oz + R * math.cos(am - 2 * am * j / 24)) for j in range(25)]
            RR = R + SHELL
            le, ri = (w + SHELL, w + HALFMID) if k == 0 else (w + HALFMID, w + SHELL)      # north side, south side
            xs = [ri - (le + ri) * j / 24 for j in range(25)]
            outer = [(-le, zb - BEDSLAB), (ri, zb - BEDSLAB)] + [(x, oz + math.sqrt(max(0.04, RR * RR - x * x)) if abs(x) < RR else zs) for x in xs]
            A, B = (c[0] - nx[0] * 20, c[1] - nx[1] * 20), (c[0] + nx[0] * 20, c[1] + nx[1] * 20)
            fl = lambda o: [(x + 20, z) for x, z in o]
            u, v = sv(A), sv(B)
            t0, t1 = sv(c), sv((c[0] + ax[0], c[1] + ax[1]))
            left = (v[0] - u[0]) * (t1[1] - t0[1]) - (v[1] - u[1]) * (t1[0] - t0[0]) > 0
            if left:
                g.face(u, v, al + 0.002, fl(outer), [fl(inner)], "stone")
            else:
                g.face(v, u, al + 0.002, [(40 - x, z) for x, z in fl(outer)][::-1], [[(40 - x, z) for x, z in fl(inner)][::-1]], "stone")
    print("river tunnels: north 194.75 m, south 181.20 m, %d pieces" % g.n)
    return g


# ---------------- Archicad ----------------
def main():
    if "--port" not in sys.argv:
        sys.exit("give --port N")
    ac = H.AC(int(sys.argv[sys.argv.index("--port") + 1]))
    nm = str(ac.t("GetProjectInfo").get("projectName") or "")
    if K.PROJECT.lower() not in nm.lower():
        sys.exit("STOP: '%s' is open there, not %s" % (nm, K.PROJECT))
    parts = {"hall": hall(), "towers": towers(), "courts": courts(), "tunnels": tunnels()}
    if "--precinct" in sys.argv:
        parts["precinct"] = precinct(Houses())
    for k, g in parts.items():
        print("%s: %d bodies, %.0f KB" % (k, g.n, len(g.text()) / 1024.0))
    print("ASSUMED or uncertain:\n  " + "\n  ".join(NOTES))
    if "--dry" in sys.argv:
        return
    K.URL = "http://127.0.0.1:%d" % int(sys.argv[sys.argv.index("--port") + 1])
    story = next(n for n in K.tree("ProjectMap") if n.get("type") == "StoryItem" and str(n.get("prefix", "")).strip(". ") in ("0", ""))
    ac.t("ChangeWindow", {"navigatorItemId": story["navigatorItemId"]})                     # floor plan in front, or the objects land on a sheet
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
    old = [i for i, d in zip(ids, det) if d.get("layerIndex") in {lay[LAYERS[k]] for k in parts}]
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
        r = ac.t("CreateObjects", {"objectsData": [dict(libraryPartName=part, coordinates=dict(x=g.o[0] - K.ORIGIN[0], y=g.o[1] - K.ORIGIN[1], z=0.0),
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
