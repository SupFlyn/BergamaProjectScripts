# -*- coding: utf-8 -*-
"""Bergama Kizil Avlu (Red Hall): detailed ground plan in its own Archicad file, Archicad 30 + Tapir 3, v2_1 (24 Dec 2026).
v2_1: the place note for KA-02 names the bottom left corner, which stays right when an existing sheet keeps its old page size.
v2: redrawn from the measured survey; v1 was read off a small general plan and was up to 1.4 m wrong.

Aras 24 Dec 14:18 UTC: "go on" to using the survey of C. Brueckener to correct the plan and the 3D model.

SOURCE of every shape: Corinna Brueckener, Die Rote Halle in Pergamon, dissertation BTU Cottbus 2018, vol. 2 p. 1315
(measured plan 1:250, cut at 72.00 m above sea level), widths and spacings from vol. 1 where a line names the page.
  stands today at the cut        dark in the survey                 -> solid black
  reconstructed                  dashed outlines, turquoise lines   -> white with a thin grey line
  foundations, floors, basins    drawn stone by stone in the survey -> outline and joints
  not proved, river tunnels      dashed                             -> dashed grey line
PLACE: the 17 fixed points on the sheet (PerKSys2005) went into the site survey, then the city blocks of the sheet were
fitted to the building corners of the site file: 1796 corners, 0.09 m middle error. Walls were read from the vector
drawing (about 0.02 m), foundations and basins off the picture (about 0.1 m).

Archicad = survey - (30300, 31800), as in the site files.
Run (file open in Archicad):   py -3 bergama_kizil_avlu_plan_v2_1.py --port N          draws, makes both layouts, publishes
Outputs: Downloads/Bergama/output/kizil_avlu_plan/
"""
import json, math, os, sys, urllib.request

ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
OUT = os.path.join(ROOT, *(("Archicad", "06_heritage") if os.path.isdir(os.path.join(ROOT, "Archicad", "06_heritage", "kizil_avlu_plan")) else ("output",)), "kizil_avlu_plan")
PROJECT = "Bergama_Kizil_Avlu_plan"                  # the open file's name must hold this
ORIGIN = (30300.0, 31800.0)
MID = (30232.1315, 31962.5465)                       # site survey: middle between the two towers
EA, EB = (0.94321936, -0.33217050), (-0.33217050, -0.94321936)                           # east along the hall axis (bearing 109.40 deg), south
MP = (29777.8778, 0.294267, -0.34952, 32932.2147)    # masterplan svg -> survey: x = c + a X + b Y, y = f + b X - a Y
PT = 25.4 / 72.0                                     # 1 svg unit = 1 pt on paper
PEN_CUT, PEN_LINE, PEN_FLOOR, PEN_WHITE = 27, 81, 18, 19
PENS = [(27, "171614", 0.25), (81, "7B7C79", 0.10), (18, "F0F0F0", 0.10), (19, "FFFFFF", 0.10)]   # element_pens v7
PEN_SET = "Bergama elements v7 Kizil Avlu"
FLOOR, SOLID, RECON, LINE, DASH = "KA floor", "KA recorded", "KA reconstructed", "KA edges and basins", "KA assumed and river tunnels"
E = []                                               # (layer, kind, ring or line in metres of the monument)


# ---------------- geometry, metres of the monument: a = east along the hall axis, b = south ----------------
def model(p):
    """monument m -> Archicad m"""
    return (MID[0] + p[0] * EA[0] + p[1] * EB[0] - ORIGIN[0], MID[1] + p[0] * EA[1] + p[1] * EB[1] - ORIGIN[1])


def rc(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def fill(ring, layer=SOLID, kind="fill"):
    E.append((layer, kind, ring))


def box(x0, y0, x1, y1, layer=SOLID):
    fill(rc(x0, y0, x1, y1), layer)


def line(pts, layer=LINE):
    E.append((layer, "line", pts))


def frame(x0, y0, x1, y1, layer=LINE):
    line(rc(x0, y0, x1, y1) + [(x0, y0)], layer)


def dash(a, b, on=1.6, off=0.8):
    d = math.dist(a, b)
    t = 0.0
    while t < d:
        e = min(d, t + on)
        line([(a[0] + (b[0] - a[0]) * q / d, a[1] + (b[1] - a[1]) * q / d) for q in (t, e)], DASH)
        t = e + off


def dashes(*pts):
    for a, b in zip(pts, pts[1:]):
        dash(a, b)


def arc(cx, cy, r, a0, a1, n=24):
    """angles in degrees, 0 = east along the axis, 90 = south"""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def blocks(x0, y0, x1, y1, nx=3, ny=3):
    """foundation of dressed blocks: outline and joints"""
    fill(rc(x0, y0, x1, y1), FLOOR)
    frame(x0, y0, x1, y1)
    for i in range(1, nx):
        line([(x0 + (x1 - x0) * i / nx, y0), (x0 + (x1 - x0) * i / nx, y1)])
    for i in range(1, ny):
        line([(x0, y0 + (y1 - y0) * i / ny), (x1, y0 + (y1 - y0) * i / ny)])


# standing walls of the hall in one ring (vol. 2 p. 1315)
NICHE_N = [(-37.93, -34.90), (-32.31, -29.31), (-26.69, -23.66), (-21.08, -18.06), (-15.52, -12.61)]     # niches of the long walls, west to east
NICHE_S = [(-37.89, -34.97), (-32.29, -29.37), (-26.70, -23.75), (-21.07, -18.15), (-15.47, -12.51)]
APSE = (14.02, -0.09, 8.53)                          # outer recess of the east side: centre, radius
SHAFTS = [rc(-43.52, -11.55, -42.65, -10.68), rc(-43.55, 10.30, -42.71, 11.17), rc(9.61, -11.30, 10.46, -10.55), rc(9.60, 10.38, 10.42, 11.21)]
STAIR_N = [(3.08, -8.15), (8.20, -8.16), (8.50, -8.88), (8.57, -9.56), (8.40, -10.24), (8.22, -10.46), (4.28, -10.47), (4.05, -9.99), (4.01, -9.08), (3.08, -9.07)]
STAIR_S = [(3.08, 9.01), (3.99, 9.01), (3.99, 9.61), (4.27, 10.45), (8.20, 10.44), (8.53, 9.36), (8.43, 8.80), (8.18, 8.17), (3.08, 8.10)]


def hall_ring():
    r = [(14.04, 12.65), (14.04, 8.44)] + arc(APSE[0], APSE[1], APSE[2], 90, 270, 36) + [(14.04, -8.62), (14.04, -12.86), (9.67, -12.87), (-6.70, -12.72), (-43.38, -12.72), (-43.38, -15.12),
         (-44.47, -15.14), (-44.45, -9.40), (-43.27, -9.40), (-43.27, -8.00), (-42.56, -7.96), (-42.55, -3.84), (-39.27, -3.86), (-39.27, -6.23), (-40.76, -6.23), (-40.76, -9.05),
         (-39.28, -9.07), (-39.27, -10.48)]
    for x0, x1 in NICHE_N:
        r += [(x0, -10.45), (x0, -11.93), (x1, -11.92), (x1, -10.43)]
    r += [(3.08, -10.35)] + STAIR_N[::-1] + STAIR_S[::-1] + [(3.03, 10.35)]
    for x0, x1 in NICHE_S[::-1]:
        r += [(x1, 10.30), (x1, 11.76), (x0, 11.75), (x0, 10.24)]
    return r + [(-39.26, 10.17), (-39.27, 8.72), (-40.75, 8.72), (-40.75, 5.80), (-39.27, 5.77), (-39.27, 3.52), (-42.55, 3.48), (-42.60, 7.55), (-43.22, 7.56), (-43.22, 8.85), (-44.47, 8.87),
                (-44.50, 15.02), (-43.39, 15.05), (-43.39, 12.54), (9.60, 12.62)]


def hall():
    fill(rc(-42.55, -3.85, -39.27, 3.50), FLOOR)
    fill(rc(-39.27, -11.95, 3.06, 11.78), FLOOR)
    fill(hall_ring())
    box(-44.37, -19.43, -43.39, -17.79)
    for r in SHAFTS:
        fill(r, SOLID, "void")
    for s, st in ((-1, STAIR_N), (1, STAIR_S)):      # treads of the two stairs
        for i in range(12):
            x = 4.25 + 0.33 * i
            line([(x, s * 8.20), (x, s * 9.60)])
    for n, y in ((NICHE_N, -10.45), (NICHE_S, 10.25)):
        for x0, x1 in n:
            line([(x0, y), (x1, y)])
    frame(-42.30, -3.60, -39.10, 3.50)               # one-piece door sill
    # church foundations of 1.30 m, cross wall in the west
    for r in (rc(-34.35, -6.95, 2.96, -5.60), rc(-33.00, 5.30, 2.96, 6.65), rc(-34.35, -10.45, -33.00, -6.95), rc(-34.35, -5.60, -33.00, -0.60), rc(-34.35, 1.55, -33.00, 10.20)):
        frame(r[0][0], r[0][1], r[2][0], r[2][1])
    for x0 in (-11.70, -7.45, -3.20, 1.28):          # block foundations of the inner columns
        blocks(x0, -8.50, x0 + 1.70, -6.95, 2, 1)
        blocks(x0, 6.65, x0 + 1.70, 8.30, 2, 1)
    # basin, tub, trench, podium, base of the statue
    frame(-20.50, -5.60, -15.30, 5.30)
    tub = (-19.65, -3.87, -16.65, -2.37)
    line([(tub[0] + 0.3, tub[1]), (tub[2] - 0.3, tub[1]), (tub[2], tub[1] + 0.3), (tub[2], tub[3] - 0.3), (tub[2] - 0.3, tub[3]), (tub[0] + 0.3, tub[3]), (tub[0], tub[3] - 0.3), (tub[0], tub[1] + 0.3), (tub[0] + 0.3, tub[1])])
    frame(-22.40, -5.10, -21.00, 5.00)
    frame(-13.30, -5.60, -11.90, 5.30)
    frame(-11.90, -4.30, -10.65, 5.30)
    frame(-10.65, -4.30, 3.06, 4.45)
    frame(-3.50, -2.35, 1.35, 2.40)
    frame(-2.05, -1.10, 0.05, 0.80)
    # later apse in the recess
    line(arc(7.10, 0.0, 4.85, -90, 90, 24))
    line(arc(7.10, 0.0, 6.10, -52, 52, 16))


TOWER_IN, TOWER_OUT = 5.92, 8.00                     # radii; vol. 1 pp. 138-141: 11.85 inside, 15.90 to 16.00 outside
TOWERS = {-1: (0.0, -33.16, -33.25), 1: (0.0, 33.16, 33.25)}                             # a, b of the inner and of the outer circle
DOOR = {-1: (-35.28, -31.01), 1: (30.82, 35.25)}     # west doors
EAST = {-1: (-35.25, -31.00), 1: (31.28, 35.57)}     # east niches


def tower_rings(s, R=TOWER_OUT):
    """both halves of the round wall, open to the west door and to the east niche"""
    x, bi, bo = TOWERS[s]
    g = lambda b, r, c: math.degrees(math.asin((b - c) / r))
    d0, d1 = DOOR[s]
    e0, e1 = EAST[s]
    clip = lambda r: [(max(p, -6.80), q) for p, q in r]
    south = clip(arc(x, bo, R, g(e1, R, bo), 180 - g(d1, R, bo), 40)) + arc(x, bi, TOWER_IN, 180 - g(d1, TOWER_IN, bi), g(e1, TOWER_IN, bi), 40)
    north = clip(arc(x, bo, R, 180 - g(d0, R, bo), 360 + g(e0, R, bo), 40)) + arc(x, bi, TOWER_IN, 360 + g(e0, TOWER_IN, bi), 180 - g(d0, TOWER_IN, bi), 40)
    return [north, south]


# straight walls round the towers: (a0, b0, a1, b1)
WEST_N = [(-6.75, -43.11, -5.75, -35.28), (-6.75, -31.01, -5.75, -22.10), (-6.66, -19.59, -5.75, -12.72)]
EAST_N = [(8.58, -37.50, 9.66, -12.87)]
ROOM_N = [(-5.75, -24.17, 0.95, -23.22), (1.95, -24.20, 8.60, -23.25), (-5.75, -23.22, -2.73, -22.12), (5.62, -23.25, 8.60, -22.24), (-5.75, -13.80, -2.68, -12.72), (5.64, -13.98, 8.68, -12.80)]
SIDE_N = [(5.65, -37.50, 8.58, -35.25), (5.65, -31.00, 8.58, -28.95)]                   # solid mass both sides of the east niche
WEST_S = [(-6.80, 12.60, -5.82, 19.32), (-6.80, 22.36, -5.82, 30.82), (-6.85, 35.25, -5.85, 40.60)]
EAST_S = [(8.45, 12.62, 9.58, 31.28), (8.45, 35.57, 9.58, 41.40), (8.28, 41.40, 9.56, 54.10)]
ROOM_S = [(-4.17, 23.50, 8.60, 24.28), (-5.82, 22.40, -5.28, 24.31), (-4.17, 22.35, -2.33, 23.50), (6.09, 22.20, 8.60, 23.50), (-5.80, 12.60, -2.35, 13.72), (6.15, 12.62, 8.57, 13.72),
          (-3.42, 42.28, 4.66, 43.00), (7.14, 42.04, 8.28, 43.21)]
SIDE_S = [(5.65, 28.80, 8.45, 31.28), (5.65, 35.57, 8.45, 40.68)]
SOUTH = [(-45.12, 53.14), (-42.41, 55.30), (9.56, 55.21), (9.56, 54.08), (-41.99, 54.13), (-44.94, 52.89)]     # south wall at the court, 3.70 m further out than the rest


def towers():
    fill(rc(-5.80, -43.05, 8.60, -12.80), FLOOR)
    fill(rc(-5.85, 12.62, 8.45, 54.10), FLOOR)
    for s in (-1, 1):
        for r in tower_rings(s):
            fill(r)
        fill([(-6.80, DOOR[s][0]), (-5.0, DOOR[s][0]), (-5.0, DOOR[s][1]), (-6.80, DOOR[s][1])], FLOOR)
        line([(-6.75, DOOR[s][0]), (-6.75, DOOR[s][1])])
    for q in WEST_N + EAST_N + ROOM_N + SIDE_N + WEST_S + EAST_S + ROOM_S + SIDE_S:
        box(*q)
    box(-6.80, 40.60, -5.86, 54.10, RECON)           # hatched in the survey: this stretch does not stand at the cut
    fill(SOUTH)


# basins of the side courts (vol. 1 pp. 115, 122): a0, b0, a1, b1, level of the bottom, centres of the round basins of 1.75 m
BASINS = [(-34.95, -26.60, -21.65, -24.05, 65.40, ((-36.40, -25.25), (-20.28, -25.25))), (-34.95, 23.70, -21.75, 26.35, 65.72, ((-36.50, 24.90), (-20.45, 25.05)))]
PEDESTALS = [(-37.90, -13.65, -35.30, -12.90), (-30.20, -13.65, -27.20, -12.90), (-24.40, -13.65, -21.60, -12.90), (-34.20, 12.62, -31.90, 13.37), (-29.50, 12.62, -27.30, 13.37), (-21.00, 12.62, -18.80, 13.37)]


def basin(c):
    """long basin with two small apses at each end"""
    x0, y0, x1, y1 = c[:4]
    r = (y1 - y0) / 4
    return [(x0 + r, y0)] + arc(x1 - r, y0 + r, r, -90, 90, 8) + arc(x1 - r, y1 - r, r, -90, 90, 8)[1:] + arc(x0 + r, y1 - r, r, 90, 270, 8) + arc(x0 + r, y0 + r, r, 90, 270, 8)[1:-1]


def side_courts():
    # north court: foundations that lie there, squares of the reconstruction, steps, basins
    for x in (-39.00, -34.80, -30.40, -26.20, -22.05, -17.80):
        blocks(x - 0.75, -19.35, x + 0.75, -17.85, 2, 1)
    blocks(-14.20, -19.75, -12.30, -17.90, 2, 2)
    for y in (-43.35, -39.35, -35.25, -31.15, -27.05, -22.95):
        blocks(-13.80, y - 0.83, -12.00, y + 0.83, 1, 2)
    for x in (-39.02, -34.76, -30.45, -26.15, -21.85, -17.55):
        box(x - 0.74, -48.45, x + 0.74, -46.98, RECON)
    box(-43.45, -48.42, -42.10, -46.95, RECON)
    fill([(-14.23, -48.46), (-12.28, -48.46), (-12.28, -46.53), (-13.77, -46.53), (-13.77, -46.98), (-14.23, -46.98)], RECON)
    line([(-42.64, -46.95), (-13.77, -46.98), (-13.77, -19.36), (-42.61, -19.33), (-42.64, -46.95)])
    line([(-14.60, -45.40), (-14.60, -19.70)])
    for y0, y1, k in ((-46.96, -44.76, 0), (-42.09, -39.41, 0), (-36.74, -34.06, 0), (-31.90, -28.80, 1), (-26.40, -23.50, 1), (-21.50, -19.40, 1)):
        blocks(-45.29, y0, -42.63, y1) if k else box(-45.30, y0, -42.64, y1, RECON)
    # south court
    for x in (-39.05, -34.90, -30.65, -26.35, -22.20, -17.75):
        blocks(x - 0.85, 17.55, x + 0.85, 19.22, 2, 1)
    blocks(-13.95, 17.60, -12.20, 19.60, 2, 2)
    for y0, y1 in ((22.05, 23.75), (26.00, 27.95)):
        blocks(-13.87, y0, -12.30, y1, 1, 2)
    for y in (31.35, 35.40, 39.45, 43.50):
        box(-13.87, y - 0.75, -12.37, y + 0.75, RECON)
    for x in (-38.85, -34.55, -30.30, -26.00, -21.70, -17.45):
        box(x - 0.75, 47.34, x + 0.75, 48.81, RECON)
    box(-43.29, 47.35, -41.95, 48.83, RECON)
    fill([(-13.86, 46.84), (-12.37, 46.84), (-12.37, 48.78), (-14.31, 48.78), (-14.31, 47.30), (-13.86, 47.30)], RECON)
    line([(-42.52, 19.24), (-13.88, 19.24), (-13.88, 47.30), (-42.52, 47.34), (-42.52, 19.24)])
    for y0, y1, k in ((19.20, 20.70, 1), (22.95, 25.90, 1), (28.45, 31.30, 1), (34.10, 36.10, 1), (39.32, 42.00, 0), (46.01, 47.32, 0)):
        blocks(-45.25, y0, -42.55, y1, 3, 2 if y1 - y0 < 2.2 else 3) if k else box(-45.17, y0, -42.49, y1, RECON)
    for c in BASINS:
        line(basin(c) + basin(c)[:1])
        frame(c[0] - 0.30, c[1] - 0.32, c[2] + 0.30, c[3] + 0.32)
        for q in c[5]:
            line(arc(q[0], q[1], 0.875, 0, 360, 24))
            line(arc(q[0], q[1], 1.15, 0, 360, 24))
    # benches and pedestals at the foot of the hall, drain and later footings in the south court
    for q in PEDESTALS:
        frame(*q)
    frame(-28.60, 26.30, -27.60, 45.60)
    frame(-22.40, 41.40, -19.70, 44.15)
    frame(-22.70, 38.50, -20.95, 40.90)


# foundations of the great portico in front of the hall, 2.70 m square at 5.36 m (vol. 1 p. 155)
PORTICO = [(-20.90, -18.05), (-15.40, -12.65), (-10.00, -7.25), (6.70, 9.34), (12.15, 15.20), (17.50, 20.45), (23.05, 25.80), (28.50, 31.35), (34.00, 36.80)]
PORTICO_LOST = [(-36.72, -34.06), (-31.36, -28.69), (-26.00, -23.33)]
SLABS = [(-9.80, -8.90, -49.30, -47.50), (-8.90, -8.00, -49.60, -46.80), (-8.00, -7.10, -51.00, -47.80), (-7.10, -6.15, -51.35, -48.00), (-6.15, -5.25, -51.35, -48.40), (-5.25, -4.40, -51.20, -48.00),
         (-4.40, -3.45, -50.50, -44.50), (-3.45, -2.55, -48.90, -46.50), (-2.55, -1.60, -49.60, -47.40), (-1.60, -0.70, -50.60, -47.80), (-0.70, 0.20, -50.60, -47.80), (0.20, 1.10, -51.40, -45.10),
         (1.10, 2.00, -51.40, -45.10), (2.00, 2.90, -51.40, -45.10), (2.90, 3.80, -52.30, -45.10), (3.80, 4.70, -52.30, -47.80), (4.70, 5.60, -50.90, -47.80), (5.60, 6.50, -50.90, -47.80),
         (6.50, 7.30, -50.90, -48.20), (7.30, 8.20, -52.10, -48.70), (8.20, 9.10, -50.60, -48.70), (9.10, 10.00, -50.60, -48.60), (10.00, 10.90, -50.60, -48.20), (10.90, 11.80, -50.60, -48.20), (11.80, 12.70, -50.60, -48.20)]


def forecourt():
    for y0, y1 in PORTICO:
        blocks(-60.00, y0, -57.35, y1)
    for y0, y1 in PORTICO_LOST:
        box(-60.03, y0, -57.37, y1, RECON)
    blocks(-65.80, -10.50, -62.70, -7.35)            # gate in the middle of the portico
    blocks(-65.60, 6.60, -62.40, 9.35)
    for q in ((-65.35, -3.55, -64.45, -2.70), (-63.50, -4.50, -62.60, -2.70), (-64.35, -2.70, -62.50, -1.80), (-65.30, 1.15, -62.60, 3.00), (-63.65, 3.00, -62.70, 3.90)):
        blocks(*(q + (1, 1)))
    for y0, y1, x0, x1 in SLABS:                     # floor of the portico: marble slabs still there
        fill(rc(x0, y0, x1, y1), FLOOR)
        frame(x0, y0, x1, y1)
        line([((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)])
    # edges of the portico and of its steps
    dashes((-60.05, -52.95), (-60.05, -36.7))
    dashes((-57.35, -52.95), (-57.35, -36.7))
    for x, y, z in ((-65.36, 10.92, 9.92), (-66.36, 11.92, 10.92), (-67.36, 12.92, 11.92)):
        dashes((x, -39.34), (x, -y), (x - 0.98, -y), (x - 0.98, y), (x, y), (x, 39.33))
    dashes((-65.33, -9.92), (-59.96, -9.92))
    frame(-61.20, 16.10, -60.05, 40.20)
    frame(-68.65, 15.80, -68.10, 24.40)
    # north, south and west porticoes of the forecourt
    for y0, y1 in ((-40.45, -39.20), (39.45, 40.82)):
        dash((-250.0, y0), (-57.3, y0))
        dash((-250.0, y1), (-57.3, y1))
    for x in (-239.75, -238.44):
        dash((x, -39.1), (x, 39.6))


# west gate wall: front line, back line; what stands (vol. 2 p. 1312, vol. 1 pp. 175-177)
HALF_COL = [-34.97, -29.62, -24.34, -19.00, -13.63]
GATE = [[(-251.62, -52.21), (-250.05, -52.21), (-250.05, -47.99), (-251.62, -47.99)],
        [(-251.62, -44.62), (-250.05, -44.62), (-249.98, -5.46), (-251.56, -5.46), (-251.56, -8.27), (-250.99, -8.28), (-251.04, -40.40), (-251.62, -40.40)]]


def precinct():
    # west wall
    for r in GATE:
        fill(r)
    for y in HALF_COL:
        fill(arc(-251.22, y, 0.42, 0, 345, 23))
    for y in (-47.85, -44.75):
        box(-251.80, y - 0.18, -249.88, y + 0.18)
    line([(-251.62, -47.67), (-251.62, -44.93)])
    line([(-250.05, -47.67), (-250.05, -44.93)])
    box(-250.45, 1.85, -249.97, 6.07, RECON)
    fill([(-251.53, 8.89), (-249.97, 8.89), (-249.97, 45.12), (-251.53, 45.12), (-251.53, 41.02), (-250.93, 41.02), (-250.93, 9.35), (-251.53, 9.35)], RECON)
    fill([(-251.53, 48.60), (-249.97, 48.60), (-249.97, 50.42), (-211.0, 50.42), (-211.0, 51.36), (-251.53, 51.36)], RECON)
    for y in (13.90, 19.25, 24.60, 29.95, 35.30):
        fill(arc(-251.20, y, 0.42, 0, 345, 23), RECON)
    for y in (-48.55, -44.05, -5.05, -1.55, 2.30, 5.75):
        fill(arc(-255.20, y, 0.40, 0, 345, 23), RECON)
    # south wall: the long piece and the round recess stand
    box(-135.60, 50.53, -72.70, 51.45)
    fill(arc(-147.70, 51.33, 7.70, 180, 9.6, 36) + arc(-147.70, 51.33, 6.68, 9.6, 180, 36))
    box(-211.0, 50.42, -155.40, 51.36, RECON)
    box(-140.00, 50.53, -135.60, 51.42, RECON)
    fill([(-72.70, 50.54), (-46.65, 50.60), (-44.94, 52.89), (-45.12, 53.14), (-47.10, 51.50), (-72.70, 51.46)], RECON)
    # north wall
    fill([(-251.62, -52.30), (-46.0, -53.02), (-43.47, -54.42), (9.62, -54.58), (9.62, -37.70), (8.62, -37.70), (8.62, -53.74), (-42.87, -53.62), (-45.40, -52.13), (-250.06, -51.33)], RECON)
    box(-6.66, -53.68, -5.80, -43.11, RECON)
    # rooms and recesses behind the porticoes, not proved
    dashes((-198.9, -38.0), (-198.9, -59.75), (-167.1, -59.75), (-167.1, -38.0))
    dashes((-128.1, -38.0), (-128.1, -59.8), (-96.3, -59.8), (-96.3, -38.0))
    q = arc(-147.70, -51.40, 7.70, 0, 360, 48)
    for i in range(0, 48, 2):
        line([q[i], q[i + 1]], DASH)
    dashes((-198.7, 43.2), (-198.7, 60.1), (-166.9, 60.1), (-166.9, 48.4))
    dashes((-127.9, 40.8), (-127.9, 60.0), (-108.4, 60.0))
    for x in (-108.0, -102.24, -96.47):              # buttresses with two arches at the south wall
        frame(x - 0.38, 51.45, x + 0.38, 59.95)
    # buttress arches at the south court, masonry block east of the hall
    frame(-25.10, 55.25, -22.20, 63.30)
    frame(-15.90, 55.25, -12.85, 63.45)
    fill([(21.85, 9.02), (21.85, 12.29), (25.92, 12.29), (25.92, 7.44), (23.94, 7.44), (23.94, 9.02)])


def tunnels():
    """the two river tunnels under the forecourt: side walls and the wall between them"""
    for a, b in (((-195.40, -66.00), (-67.25, 35.65)), ((-202.40, -60.15), (-66.00, 48.00)), ((-205.10, -59.25), (-66.00, 51.00)), ((-209.60, -52.05), (-68.50, 60.25))):
        dash(a, b, 2.4, 1.2)


def build():
    del E[:]
    for f in (tunnels, precinct, forecourt, side_courts, towers, hall):
        f()
    # floors first, black last, shafts on top of the black
    out = [e for e in E if e[0] == FLOOR] + [e for e in E if e[1] == "line"] + [e for e in E if e[0] == RECON and e[1] == "fill"] + \
          [e for e in E if e[0] == SOLID and e[1] == "fill"] + [e for e in E if e[1] == "void"]
    assert len(out) == len(E)
    return [(l, k, [model(p) for p in r]) for l, k, r in out]


# ---------------- Archicad ----------------
def post(body, timeout):
    rq = urllib.request.Request(URL, json.dumps(body).encode("utf-8"), {"Content-Type": "application/json"})
    r = json.loads(urllib.request.urlopen(rq, timeout=timeout).read().decode("utf-8"))
    if not r.get("succeeded"):
        raise RuntimeError(json.dumps(r.get("error"))[:400])
    return r.get("result") or {}


def t(cmd, params=None, timeout=900):
    p = {"addOnCommandId": {"commandNamespace": "TapirCommand", "commandName": cmd}}
    if params is not None:
        p["addOnCommandParameters"] = params
    r = post({"command": "API.ExecuteAddOnCommand", "parameters": p}, timeout).get("addOnCommandResponse") or {}
    if isinstance(r, dict) and r.get("error"):
        raise RuntimeError("%s: %s" % (cmd, json.dumps(r["error"])[:400]))
    return r


def tree(kind, name=None):
    out = []

    def walk(n):
        n = n.get("navigatorItem", n)
        out.append(n)
        for c in n.get("children") or []:
            walk(c)
    i = {"type": kind}
    if name:
        i["name"] = name
    walk(post({"command": "API.GetNavigatorItemTree", "parameters": {"navigatorTreeId": i}}, 120)["navigatorTree"]["rootItem"])
    return out


def made(r, n, what):
    ok = [e["elementId"] for e in r.get("elements") or [] if isinstance(e, dict) and e.get("elementId")]
    bad = [e for e in r.get("elements") or [] if not (isinstance(e, dict) and e.get("elementId"))]
    print("%s: %d of %d%s" % (what, len(ok), n, "" if len(ok) == n else "  FLAG " + json.dumps(bad[:1])[:300]))
    return ok


def to_page(p):
    """Archicad m -> svg units of the masterplan (X right, Y down)"""
    x, y = p[0] + ORIGIN[0] - MP[0], p[1] + ORIGIN[1] - MP[3]
    k = MP[1] ** 2 + MP[2] ** 2
    return ((MP[1] * x + MP[2] * y) / k, (MP[2] * x - MP[1] * y) / k)


def main():
    global URL
    if "--port" not in sys.argv:
        sys.exit("give --port N")
    URL = "http://127.0.0.1:%d" % int(sys.argv[sys.argv.index("--port") + 1])
    nm = str(t("GetProjectInfo").get("projectName") or "")
    if PROJECT.lower() not in nm.lower():
        sys.exit("STOP: '%s' is open there, not %s" % (nm, PROJECT))
    os.makedirs(OUT, exist_ok=True)
    try:
        t("SetDialogAutoClose", {"enabled": True})
    except Exception as ex:
        print("dialog auto close:", ex)
    els = build()
    rgb = lambda h: dict(zip(("red", "green", "blue"), (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))))
    t("CreatePenTables", {"overwriteExisting": True, "penTableDataArray": [dict(name=PEN_SET, isActiveForModel=True, isActiveForLayout=True,
                          pens=[dict(index=i, color=rgb(h), width=w) for i, h, w in PENS])]})
    t("CreateLayers", {"overwriteExisting": False, "layerDataArray": [dict(name=n, isHidden=False, isLocked=False) for n in (FLOOR, SOLID, RECON, LINE, DASH)]})
    lay = {a["name"]: a["index"] for a in t("GetAttributesByType", {"attributeType": "Layer"})["attributes"]}
    fills = {a["name"]: a["attributeId"] for a in t("GetAttributesByType", {"attributeType": "Fill"})["attributes"]}
    solid = next((fills[n] for n in ("Foreground", "Solid Fill", "Solid", "100 %", "100%") if n in fills), None)
    if not solid:
        sys.exit("STOP: no solid fill among %s" % sorted(fills)[:40])
    # floor plan of story 0; a second run first removes what this script drew before
    story = next(n for n in tree("ProjectMap") if n.get("type") == "StoryItem" and str(n.get("prefix", "")).strip(". ") in ("0", ""))
    t("ChangeWindow", {"navigatorItemId": story["navigatorItemId"]})
    mine = {lay[n] for n in (FLOOR, SOLID, RECON, LINE, DASH)}
    old = []
    for ty in ("Hatch", "PolyLine"):
        ids = t("GetElementsByType", {"elementType": ty}).get("elements") or []
        det = t("GetDetailsOfElements", {"elements": ids}).get("detailsOfElements") or [] if ids else []
        old += [i for i, d in zip(ids, det) if d.get("layerIndex") in mine]
    if old:
        t("DeleteElements", {"elements": old})
        print("removed from the last run: %d" % len(old))
    pen = {FLOOR: (0, PEN_FLOOR), RECON: (PEN_LINE, PEN_WHITE), SOLID: (PEN_CUT, PEN_CUT), "void": (PEN_CUT, PEN_WHITE)}
    xy = lambda r: [dict(x=round(a, 4), y=round(b, 4)) for a, b in r]
    for grp in (FLOOR, None, RECON, SOLID, "void"):
        if grp is None:
            d = [dict(floorInd=0, layerIndex=lay[l], coordinates=xy(r), linePenIndex=PEN_LINE) for l, k, r in els if k == "line"]
            made(t("CreatePolylines", {"polylinesData": d}), len(d), "lines")
        else:
            d = [dict(floorInd=0, layerIndex=lay[l], coordinates=xy(r), contourPenIndex=pen[grp][0], fillPenIndex=pen[grp][1],
                      fillBackgroundPenIndex=pen[grp][1], fillId=solid, showArea=False) for l, k, r in els if (k == "void" if grp == "void" else l == grp and k == "fill")]
            made(t("CreateHatches", {"hatchesData": d}), len(d), grp)
    # views, layouts
    unit = math.hypot(MP[1], MP[2])                  # m per svg unit
    mp_scale = unit * 1000.0 / PT                    # masterplan scale when 1 svg unit = 1 pt
    ang = math.atan2(-MP[2], MP[1])
    pg = [to_page(p) for _l, _k, r in els for p in r]
    X0, X1, Y0, Y1 = min(p[0] for p in pg), max(p[0] for p in pg), min(p[1] for p in pg), max(p[1] for p in pg)
    X0, Y1 = math.floor(X0 / 10.0) * 10 - 10, math.ceil(Y1 / 10.0) * 10 + 10             # page corner on round svg units
    W, H = math.ceil(X1 / 10.0) * 10 + 10 - X0, Y1 - (math.floor(Y0 / 10.0) * 10 - 10)
    o = to_page((0.0, 0.0))
    k5 = unit * 1000.0 / 500.0                       # mm on paper per svg unit at 1:500
    A1 = (841.0, 594.0)
    jobs = [("KA-01 Kizil Avlu plan 1-500", 500, A1, 1.0, ((o[0] - X0 - W / 2.0) * k5 + A1[0] / 2, (Y1 - H / 2.0 - o[1]) * k5 + A1[1] / 2)),
            ("KA-02 Kizil Avlu masterplan insert", int(round(mp_scale)), (W * PT, H * PT), round(mp_scale) / mp_scale, ((o[0] - X0) * PT, (Y1 - o[1]) * PT))]
    have = {n.get("name"): n["navigatorItemId"] for n in tree("ViewMap")}
    fold = have.get("Kizil Avlu") or t("CreateViewMapFolder", {"folderName": "Kizil Avlu"})["navigatorItemId"]
    for name, scale, size, ratio, pos in jobs:
        if name not in have:
            r = t("CreateViewsInViewMap", {"viewsData": [dict(navigatorItemId=story["navigatorItemId"], parentNavigatorItemId=fold, name=name)]})
            have[name] = r["navigatorItems"][0]["navigatorItemId"]
        r = t("SetViewSettings", {"navigatorItemIdsWithViewSettings": [dict(navigatorItemId=have[name], viewSettings=dict(penSetName=PEN_SET, drawingScale=scale))]})
        print("view %s: %s" % (name, json.dumps(r)[:160]))
        db = next((d["databaseId"] for d in t("GetDatabases", {"types": ["Layout"]})["databases"] if d.get("name") == name), None)
        if db:
            t("ChangeWindow", {"databaseId": db})
            ids = [i for ty in ("Drawing", "PolyLine", "Text") for i in t("GetElementsByType", {"elementType": ty, "databases": [{"databaseId": db}]}).get("elements") or []]
            if ids:
                t("DeleteElements", {"elements": ids})
        else:
            r = t("CreateLayout", {"layoutsData": [dict(layoutName=name, masterLayoutName="Kizil Avlu blank %d" % scale, paperWidth=size[0], paperHeight=size[1], position="last",
                                   layoutParameters=dict(leftMargin=0, rightMargin=0, topMargin=0, bottomMargin=0, doNotIncludeInNumbering=True))]})
            db = (r.get("databases") or r.get("layouts"))[0]["databaseId"]
            t("ChangeWindow", {"databaseId": db})
        r = t("CreateDrawings", {"drawingsData": [dict(navigatorItemId=have[name], layoutDatabaseId=db, name=name, scale=ratio, angle=ang,
                                 position=dict(x=pos[0] / 1000.0, y=pos[1] / 1000.0),
                                 clipPolygon=[dict(x=a * size[0] / 1000.0, y=b * size[1] / 1000.0) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))])]})
        dr = made(r, 1, "drawing on %s" % name)
        pti = next(a["index"] for a in t("GetAttributesByType", {"attributeType": "PenTable"})["attributes"] if a["name"] == PEN_SET)
        t("SetDetailsOfElements", {"elementsWithDetails": [dict(elementId=i, details=dict(typeSpecificDetails=dict(
            penTableUsageMode="OwnPenTable", penTableIndex=pti, titleLibraryPartIndex=0))) for i in dr]})
        if scale == 500:                             # scale bar 0-10-20-50 m and north arrow
            m = lambda x, y: dict(x=x / 1000.0, y=y / 1000.0)
            bx, by = 30.0, 25.0
            L = [[m(bx, by), m(bx + 100, by)]] + [[m(bx + q * 2, by), m(bx + q * 2, by + 2)] for q in (0, 10, 20, 50)]
            nx, ny, r_ = bx + 125, by + 6, 10.0
            d = (-math.sin(ang), math.cos(ang))      # survey north on the sheet
            tip, tail, e = (nx + d[0] * r_, ny + d[1] * r_), (nx - d[0] * r_, ny - d[1] * r_), (d[1], -d[0])
            L += [[m(*tail), m(*tip)], [m(tip[0] - d[0] * 5 + e[0] * 2, tip[1] - d[1] * 5 + e[1] * 2), m(*tip), m(tip[0] - d[0] * 5 - e[0] * 2, tip[1] - d[1] * 5 - e[1] * 2)]]
            made(t("CreatePolylines", {"polylinesData": [dict(coordinates=c, linePenIndex=PEN_CUT) for c in L]}), len(L), "scale bar and north arrow")
            T = [(bx + q * 2, by + 3, "%d%s" % (q, " m" if q == 50 else "")) for q in (0, 10, 20, 50)] + [(tip[0] + d[0] * 3, tip[1] + d[1] * 3, "N")]
            made(t("CreateTexts", {"databaseId": db, "textsData": [dict(coordinate=dict(x=x / 1000.0, y=y / 1000.0, z=0), text=s, height=3.0, pen=PEN_CUT,
                                   style=dict(anchor="MiddleBottom")) for x, y, s in T]}), len(T), "scale bar texts")
        t("UpdateDrawings", {"elements": [dict(elementId=i) for i in dr]})
        t("SaveCurrentWindowAsImage", {"imageFilePath": os.path.join(OUT, name + ".png"), "entireDrawing": True})
    t("SaveProject")
    sets = [s["name"] for s in t("GetPublisherSets")["publisherSets"]]
    ps = next((s for s in sets if "layout" in s.lower()), sets[0])
    names = [j[0] for j in jobs]
    sel = [dict(navigatorItemId=n["navigatorItemId"]) for n in tree("PublisherSets", ps) if n.get("name") in names]
    print("publisher set '%s': %d of 2 layouts in it" % (ps, len(sel)))
    if sel:
        r = t("PublishPublisherSet", {"publisherSetName": ps, "outputPath": OUT, "selectedNavigatorItemIds": sel}, 1800)
        print("published:", json.dumps(r.get("writtenFiles"))[:400])
    rd = "masterplan insert: scale 1:%.1f, place it at 100 %% with its BOTTOM left corner at svg X %.0f, Y %.0f." % (mp_scale, X0, Y1)
    open(os.path.join(OUT, "PLACE_IN_MASTERPLAN.txt"), "w", encoding="utf-8").write(rd + "\n")
    print(rd)


if __name__ == "__main__":
    main()
