# -*- coding: utf-8 -*-
"""Bergama: mesh parts of the study corner s1 and of the brick sample s2.  v1, 25 Dec 2026.  Normal Python (numpy, Pillow, trimesh), not in Unreal.
Out: cached/bergama_ue5/study/*.glb, metres of the building file begum_paved (glTF: x, z up, -y)
table, table_top, chairs  = the pieces of begum_paved.glb at (10.90, 10.83), moved for the study to TABLE
wall_flat / wall_relief   = closed wall of the hall, inner face y 14.62; relief = height picture of the plaster scan built into the mesh
floor_flat / floor_relief = floor z 0
brick                     = 3 x 2 m sample, relief of the brick scan
The points of the relief fall on the same places as the wall projection of render v1.96 (u = x / tile, v = -z / tile), so colour and relief fit.
Real size of one repeat: api.polyhaven.com/info (plaster 2.0 m, concrete 3.0 m, brick 2.0 m).  The heights are NOT on those pages: drawing choices."""
import os
import numpy as np
import trimesh
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UEC = os.path.join(ROOT, *(("Assets",) if os.path.isdir(os.path.join(ROOT, "Assets", "cached", "bergama_ue5")) else ()), "cached", "bergama_ue5")
OUT = os.path.join(UEC, "study")
os.makedirs(OUT, exist_ok=True)
WALL_Y, TABLE, SRC = 14.62, (15.25, 12.95), (10.90, 10.83)
RELIEF = {"plaster": 0.003, "concrete": 0.0015, "brick": 0.014}      # m, lowest to highest point: drawing choices


def save(name, v, f, uv=None):
    """v in metres of the building file -> glTF axes"""
    w = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)
    m = trimesh.Trimesh(w, f, process=False)
    if uv is not None:
        m.visual = trimesh.visual.TextureVisuals(uv=uv, material=trimesh.visual.material.PBRMaterial(name=name))
    sc = trimesh.Scene()
    sc.add_geometry(m, node_name=name, geom_name=name)
    sc.export(os.path.join(OUT, name + ".glb"))
    print("%s: %d triangles, x %.2f..%.2f y %.2f..%.2f z %.4f..%.4f" % ((name, len(f)) + tuple(np.stack([v.min(0), v.max(0)], 1).ravel())))


def height(aid):
    h = np.asarray(Image.open(os.path.join(UEC, "textures", aid, aid + "_disp.png"))).astype(np.float64)
    h = h[..., 0] if h.ndim == 3 else h
    lo, hi = np.percentile(h, (0.2, 99.8))
    print(aid, h.shape, "height values", h.min(), h.max(), "0.2-99.8 %:", lo, hi)
    return np.clip((h - lo) / (hi - lo), 0, 1)


def sample(h, u, v):
    """bilinear, repeating; v runs down the picture"""
    H, W = h.shape
    x, y = (u % 1.0) * W - 0.5, (v % 1.0) * H - 0.5
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    a, b = x - i, y - j
    g = lambda jj, ii: h[jj % H, ii % W]
    return (g(j, i) * (1 - a) + g(j, i + 1) * a) * (1 - b) + (g(j + 1, i) * (1 - a) + g(j + 1, i + 1) * a) * b


def grid(a0, a1, b0, b1, step):
    na, nb = int(round((a1 - a0) / step)) + 1, int(round((b1 - b0) / step)) + 1
    A, B = np.meshgrid(np.linspace(a0, a1, na), np.linspace(b0, b1, nb))
    i = (np.arange(nb - 1)[:, None] * na + np.arange(na - 1)).ravel()
    f = np.concatenate([np.stack([i, i + 1, i + na + 1], 1), np.stack([i, i + na + 1, i + na], 1)])
    return A.ravel(), B.ravel(), f


def wall(name, x0, x1, z0, z1, y, step, h=None, tile=1.0, depth=0.0):
    """faces the room (-y); the highest point of the relief lies on y"""
    x, z, f = grid(x0, x1, z0, z1, step)
    d = (1.0 - sample(h, x / tile, -z / tile)) * depth if h is not None else 0.0 * x
    save(name, np.stack([x, y + d, z], 1), f, np.stack([x / tile, z / tile], 1))


def floor(name, x0, x1, y0, y1, step, h=None, tile=1.0, depth=0.0):
    x, y, f = grid(x0, x1, y0, y1, step)
    d = (1.0 - sample(h, x / tile, -y / tile)) * depth if h is not None else 0.0 * x
    save(name, np.stack([x, y, -d], 1), f, np.stack([x / tile, y / tile], 1))


hp, hc, hb = height("painted_plaster_wall"), height("concrete_floor_worn_001"), height("medieval_red_brick")
wall("wall_flat", 9.9, 17.6, 0.0, 2.8, WALL_Y, 0.5)
floor("floor_flat", 9.9, 17.6, 8.6, WALL_Y + 0.01, 0.5)
wall("wall_relief", 11.6, 16.6, 0.0, 2.4, WALL_Y, 0.003, hp, 2.0, RELIEF["plaster"])
floor("floor_relief", 12.0, 16.6, 11.0, WALL_Y + 0.01, 0.004, hc, 3.0, RELIEF["concrete"])
wall("brick", 12.4, 15.4, 0.0, 2.0, WALL_Y, 0.002, hb, 2.0, RELIEF["brick"])
s = trimesh.load(os.path.join(UEC, "ifc", "begum_paved.glb"))


def cut(pattern, name, keep):
    V, F, n = [], [], 0
    for node in s.graph.nodes_geometry:
        T, g = s.graph[node]
        if not g.startswith(pattern):
            continue
        m = s.geometry[g]
        w = trimesh.transform_points(m.vertices, T)
        p = np.stack([w[:, 0], -w[:, 2], w[:, 1]], 1)          # building file: x, y, z
        c = p[m.faces].mean(1)
        k = keep(c)
        if not k.any():
            continue
        f = m.faces[k]
        u, r = np.unique(f, return_inverse=True)
        V.append(p[u] + np.array([TABLE[0] - SRC[0], TABLE[1] - SRC[1], 0.0]))
        F.append(r.reshape(-1, 3) + n)
        n += len(u)
    save(name, np.concatenate(V), np.concatenate(F))


near = lambda c, x, y, r: (np.hypot(c[:, 0] - x, c[:, 1] - y) < r) & (c[:, 2] < 1.0)
tab = lambda c: near(c, SRC[0], SRC[1], 0.62)
cut("FURN-Round-Table-01__Ahşap - Çam", "table", tab)
cut("FURN-Round-Table-01__Ahşap - Maun", "table_top", tab)
cut("FURN-Chair-02", "chairs", lambda c: near(c, 10.30, 11.43, 0.42) | near(c, 11.51, 11.43, 0.42))
