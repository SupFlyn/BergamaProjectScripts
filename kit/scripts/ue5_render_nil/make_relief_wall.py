# -*- coding: utf-8 -*-
"""Bergama: a wall or floor panel with REAL relief, so that light from the side makes every brick, joint and board edge throw its own shadow.  v1, 25 Dec 2026.
Runs with normal Python (numpy, Pillow, trimesh), not in Unreal.
Why: displacement in Unreal needs Nanite, which is off in our path tracer scenes (out of memory).  The height picture of the scan is built into the mesh instead.
Use:  python make_relief_wall.py HEIGHT.png OUT.glb  REPEAT_M  DEPTH_M  WIDTH_M  HEIGHT_M  [STEP_MM]
      REPEAT_M = real width of one repeat of the scan, DEPTH_M = difference between the lowest and highest point (both from the page of the scan)
The panel stands upright: x = width, y = up (glTF), relief towards +z; texture coordinates repeat every REPEAT_M, so colour, normal and roughness of the same scan fit exactly."""
import sys
import numpy as np
import trimesh
from PIL import Image

src, out = sys.argv[1:3]
repeat, depth, width, height = map(float, sys.argv[3:7])
step = (float(sys.argv[7]) if len(sys.argv) > 7 else 4.0) / 1000.0
h = np.asarray(Image.open(src)).astype(np.float64)
h = h[..., 0] if h.ndim == 3 else h
h = (h - h.min()) / (h.max() - h.min())
nx, ny = int(round(width / step)) + 1, int(round(height / step)) + 1
if nx * ny > 2_500_000:
    sys.exit("FLAG too many points: %d; take a larger step or a smaller panel" % (nx * ny))
x, y = np.linspace(0, width, nx), np.linspace(0, height, ny)
col = (x / repeat % 1.0 * h.shape[1]).astype(int) % h.shape[1]
row = ((1.0 - y / repeat % 1.0) * h.shape[0]).astype(int) % h.shape[0]
X, Y = np.meshgrid(x, y)
Z = h[np.ix_(row, col)] * depth
i = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)).ravel()
faces = np.concatenate([np.stack([i, i + 1, i + nx + 1], 1), np.stack([i, i + nx + 1, i + nx], 1)])
uv = np.stack([X.ravel() / repeat, Y.ravel() / repeat], 1)
mesh = trimesh.Trimesh(np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1), faces, process=False,
                       visual=trimesh.visual.TextureVisuals(uv=uv, material=trimesh.visual.material.PBRMaterial(name="relief")))
mesh.export(out)
print("%s: %.2f x %.2f m, relief %.0f mm, %d triangles" % (out, width, height, depth * 1000, len(faces)))
