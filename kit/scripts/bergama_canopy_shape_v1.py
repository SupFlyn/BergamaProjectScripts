# -*- coding: utf-8 -*-
"""bergama_canopy_shape_v1.py (27 Dec 2026): one canopy of the current design (roofs version 6, supports version 4) as plain faces for a block scene.
shape(no) -> {part: (points, faces)}: centre of the roof at 0,0, its long side along y, lowest ground at z = 0. Parts: roof, glass, frame, timber, foot."""
import json, os
import numpy as np
import trimesh
from shapely.geometry import MultiPoint, Point

BASE = "/mnt/project-files/archicad_rebuild_2026-12-25/canopies/"


def box(a, b, w, h):
    """a bar from a to b, given at its top axis: w wide, h high"""
    a, b = np.array(a, float), np.array(b, float); d = b - a; s = np.cross(d, (0, 0, 1)); s *= w / 2 / np.linalg.norm(s); dn = np.array((0, 0, -h))
    V = [a - s, a + s, a + s + dn, a - s + dn, b - s, b + s, b + s + dn, b - s + dn]
    return V, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def shape(no):
    c = next(q for q in json.load(open(BASE + "build_input_v06/canopy_roofs.json", encoding="utf-8"))["canopies"] if q["canopy"] == no)
    N = np.array(c["nodes"], float); G = {}

    def add(k, V, F):
        v, f = G.setdefault(k, ([], [])); n = len(v); v.extend(map(tuple, V)); f.extend(tuple(int(i) + n for i in p) for p in F)
    for p in c["panels"]:
        if p["type"] == "sliced":
            continue                                               # open, with slats
        V = N[p["nodes"]]
        if np.cross(V[1] - V[0], V[2] - V[0])[2] < 0:
            V = V[::-1]
        n = len(V); D = V - (0, 0, .06)
        add("glass" if p["type"] == "glazed" else "roof", np.vstack([V, D]), [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)])
    for a, b in c["beams"]:
        add("frame", *box(a, b, .10, .20))
    for a, b in c["slats"]:
        add("timber", *box(a, b, .05, .15))
    hull = MultiPoint(N[:, :2]).convex_hull.buffer(.6)
    for n, g in trimesh.load(BASE + "export_3d/canopies_v04.glb").geometry.items():
        if "supports" not in n:
            continue
        V = np.c_[g.vertices[:, 0] + 30300, -g.vertices[:, 2] + 31800, g.vertices[:, 1]]
        for q in trimesh.Trimesh(V, g.faces, process=True).split(only_watertight=False):
            if hull.contains(Point(q.vertices[:, :2].mean(0))):
                add("timber" if "Wood" in n else "foot" if "Concrete" in n else "frame", q.vertices, q.faces)
    r = np.array(MultiPoint(N[:, :2]).minimum_rotated_rectangle.exterior.coords)
    d = max((r[1] - r[0], r[2] - r[1]), key=lambda v: np.hypot(*v)); d /= np.hypot(*d)
    R, m = np.array([[d[1], -d[0]], [d[0], d[1]]]), r[:4].mean(0)
    low = min(min(v[2] for v in V) for V, _ in G.values())
    return {k: (np.c_[(np.array(V)[:, :2] - m) @ R.T, np.array(V)[:, 2] - low], F) for k, (V, F) in G.items()}


if __name__ == "__main__":
    for no in (1, 4, 10, 11):
        s = shape(no); print(no, {k: (len(F), V.min(0).round(1).tolist(), V.max(0).round(1).tolist()) for k, (V, F) in s.items()})
