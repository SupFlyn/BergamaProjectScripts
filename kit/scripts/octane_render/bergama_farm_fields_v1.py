# -*- coding: utf-8 -*-
"""Bergama: the eight fields beside N6 as ploughed brown soil with a ridge under every crop row, and soil in the raised beds -> one file beside the pack of an N6 view.  v1, 2 Jan 2027.  Plain Python with numpy, scipy and shapely.
Aras 2 Jan 2027: "Make the farmland renders to show like just farmland the brown dirt should be underneath the crops and etc. Just like in real life"
Run     python bergama_farm_fields_v1.py <view> <folder of the packs>
Writes  outdoor_<view>_farm.npz: soil (corner points, triangles) places (of the list) and crops (kind 0 rosemary 1 lavender 2 shrub, x, y, z, height).  Outlines, rows and species = list of the N6 thread; height of the ridges (14 cm), plants between two places of a row and plants in the six raised beds = our choice for the picture.
Works when it prints no FLAG line."""
import json, os, sys
import numpy as np
import shapely
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
LIST = "/mnt/project-files/archicad_rebuild_2026-12-25/n6/fields_greenhouses_2027-01-02/FIELDS_N6_r2.json"
SHIFT, STEP, RIDGE = np.array([-7.0, 30.0, 0.0]), .09, .14      # own metres of N6 -> metres of its .glb; grid of the soil; height of a ridge over the furrow
VIEW, OUT = sys.argv[1:3]
if not VIEW.startswith("n6"):                                # the list is in the coordinates of N6: in the hub, heritage and Begum scenes the fields stood in the wrong place (2 Jan)
    sys.exit("fields: only for the N6 views, nothing written")
D, R = json.load(open(LIST)), np.random.default_rng(7)
Z = np.load(os.path.join(OUT, "outdoor_%s.npz" % VIEW))
KIND = {"BGA Flowers rosemary": 0, "BGA Flowers lavender": 1}
P = [(KIND.get(p["part"], 2), *(np.array(p["new_own"]) + SHIFT), p["dim"][2]) for p in D["plants"]]
PX = np.array([p[1:3] for p in P])
g = Z["lawn__v"]; g = g[(g[:, 0] > 105) & (g[:, 0] < 185) & (g[:, 1] < 45) & (g[:, 1] > -25)]
GROUND, NEXT = LinearNDInterpolator(g[:, :2], g[:, 2]), NearestNDInterpolator(g[:, :2], g[:, 2])


def ground(q):
    z = GROUND(q); return np.where(np.isnan(z), NEXT(q), z)


def soft(q, size, seed):
    """soft chance pattern, -1 to 1, patches about size metres wide"""
    a = np.random.default_rng(seed).uniform(0, 6.283, (7, 2))
    return sum(np.sin(6.283 / size * (q[:, 0] * np.cos(t) + q[:, 1] * np.sin(t)) * (.8 + .07 * i) + f) for i, (t, f) in enumerate(a)) / 4.0


V, T, C, n = [], [], [], 0


def sheet(poly, height):
    """grid over an outline, cut to it; height(points, metres to the edge) over the ground"""
    global n
    x0, y0, x1, y1 = poly.bounds
    X, Y = np.meshgrid(np.linspace(x0, x1, int((x1 - x0) / STEP) + 2), np.linspace(y0, y1, int((y1 - y0) / STEP) + 2)); q = np.c_[X.ravel(), Y.ravel()]
    rim = shapely.distance(shapely.points(q), poly.exterior); ok = shapely.contains_xy(poly.buffer(.01), q[:, 0], q[:, 1])
    z = height(q, rim); w = X.shape[1]
    i = np.arange(len(q)).reshape(X.shape)[:-1, :-1].ravel(); i = i[ok[i] & ok[i + 1] & ok[i + w] & ok[i + w + 1]]
    V.append(np.c_[q, z]); T.append(np.concatenate([np.c_[i, i + 1, i + w + 1], np.c_[i, i + w + 1, i + w]]) + n); n += len(q)


for f in D["fields"]:
    poly = shapely.Polygon(np.array(f["outline_own"])[:, :2] + SHIFT[:2])
    mine = np.nonzero(shapely.contains_xy(poly, PX[:, 0], PX[:, 1]))[0]
    blocks = []                                              # one block per species and size: its rows run along y
    for key in sorted({(P[i][0], P[i][4]) for i in mine}):
        a = np.array([P[i][1:3] for i in mine if (P[i][0], P[i][4]) == key]); rows = [a[:, 0].min()]
        for x in np.sort(a[:, 0]):
            if x - rows[-1] > .5:
                rows.append(x)
        blocks.append((a.min(0), a.max(0), np.array(rows), key, a))

    def height(q, rim):
        h = np.full(len(q), .03)
        for lo, hi, rows, _k, _a in blocks:
            out = np.hypot(*np.maximum(np.maximum(lo - q, q - hi), 0).T)      # metres outside the block
            d = np.abs(q[:, :1] - rows).min(1); pitch = np.diff(rows).mean()
            h = np.maximum(h, .03 + RIDGE * (.5 + .5 * np.cos(np.minimum(6.283 * d / pitch, 3.1416))) ** .8 * np.clip(1.5 - out / .5, 0, 1))
        h += .018 * soft(q, .55, 1) + .014 * soft(q, .24, 2) + R.normal(0, .009, len(q))      # clods
        return ground(q) + np.maximum(h, .012) * np.clip(rim / .35, 0, 1) - .04 * np.clip(1 - rim / .12, 0, 1)
    sheet(poly, height)
    for lo, hi, rows, (kind, size), a in blocks:
        for x in rows:                                       # a closed row: the places of the list and one plant between two of them
            y = np.sort(a[np.abs(a[:, 0] - x) < .5][:, 1]); y = np.concatenate([y, (y[1:] + y[:-1])[np.diff(y) < 1.6] / 2])
            C += [(kind, x + R.uniform(-.05, .05), b + R.uniform(-.08, .08), size) for b in y]
    print("%s: %.0f m2, %d rows" % (f["id"], poly.area, sum(len(b[2]) for b in blocks)))
C = np.array(C)
top = ground(C[:, 1:3]) + .03 + RIDGE
C = np.c_[C[:, :3], top, np.where(C[:, 0] == 2, np.clip(C[:, 3], .7, .95), np.clip(C[:, 3] * .95, .55, .75)) * R.uniform(.88, 1.12, len(C))]
B = []
for j, b in enumerate(D["beds"]):                            # raised beds: the box of the model is solid, the soil lies on it 5 cm inside its edge
    poly = shapely.Polygon(np.array(b["corners_own"]) + SHIFT[:2])
    top_ = b["z1_own"]
    sheet(poly.buffer(-.05, join_style="mitre"), lambda q, rim: top_ + .005 + .05 * np.clip(rim / .25, 0, 1) + .012 * soft(q, .4, 3) * np.clip(rim / .1, 0, 1))
    x0, y0, x1, y1 = poly.bounds
    B += [(j % 3, x, y, top_ + .05, R.uniform(.38, .5)) for x in np.arange(x0 + .35, x1 - .3, .5) for y in (y0 + .38, y1 - .38)]
V, T = np.concatenate(V).astype(np.float32), np.concatenate(T).astype(np.int32)
C = np.concatenate([C, np.array(B)])
np.savez_compressed(os.path.join(OUT, "outdoor_%s_farm.npz" % VIEW), soil__v=V, soil__t=T, crops=C.round(3), places=PX)
print("soil %d triangles, crops %d (list: %d places in the fields)" % (len(T), len(C), len(P)))
if len(C) < len(P) or np.isnan(V).any():
    print("FLAG crops missing or ground unknown")
