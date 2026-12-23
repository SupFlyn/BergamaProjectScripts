# -*- coding: utf-8 -*-
"""bergama_canopy_view_v1.py: one slim canopy of the Archicad model as a clay drawing for the concept sheet A0-2 (box "Canopy system").
Shapes = the JSON the canopy thread reads out of the model (vertices + polygons per element). Same look and pens as the exploded views.
The ground is the plane through the canopy's own foot plates; the footings under it are not shown.
Run:  python3 bergama_canopy_view_v1.py --shapes canopy_18_modules_shapes.json --out DIR
Works: canopy_view.png is written and the log ends "RESULT ok"."""
import json, math, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bergama_building_axo_v1 as axo

W, H, PX = 150.0, 121.0, 12                                         # mm of the picture, dots per mm
arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
TONE = {"roof glass": ("D5D9DE", "glass"), "facet white": ("B4B4B4", "roof"), "timber deck": ("D3BFA9", "timber"), "frame grey": ("9A9B98", "steel")}      # as in step 6 of the rule beside it


def main():
    D, out = json.load(open(arg("--shapes"), encoding="utf-8"))["elements"], os.path.abspath(arg("--out", "."))
    os.makedirs(out, exist_ok=True)
    parts, feet, turn = [], [], None
    for e in D:
        if e["type"] == "Column":                                   # footing under the ground
            continue
        col, pen = next((v for k, v in TONE.items() if k in e["mat"]), (None, None))
        if not col:
            axo.log("FLAG material without a tone: %s" % e["mat"])
            continue
        for b in e["bodies"]:
            V, T = np.array([[p["x"], p["y"], p["z"]] for p in b["vertices"]]), []
            for p in b["polygons"]:
                q = p["vertexIds"]
                T += [(q[0], q[i], q[i + 1]) for i in range(1, len(q) - 1)]
            parts.append([V[np.array(T)], axo.RGB(col), False, pen])
            if e["type"] == "Slab":
                feet.append((V[:, 0].mean(), V[:, 1].mean(), V[:, 2].min()))
                d = V[b["polygons"][0]["vertexIds"]]
                d = next(d[i + 1] - d[i] for i in range(len(d) - 1) if np.hypot(*(d[i + 1] - d[i])[:2]) > 0.2)
                turn = math.atan2(d[1], d[0]) if turn is None else turn
    F = np.array(feet)
    c0 = F.mean(0)
    g = np.linalg.lstsq(np.column_stack([F[:, :2] - c0[:2], np.ones(len(F))]), F[:, 2], rcond=None)[0]
    off = F[:, 2] - (F[:, :2] - c0[:2]) @ g[:2] - g[2]
    axo.log("%d parts, %d columns, ground = plane through the foot plates, largest miss %.0f cm" % (len(parts), len(F), 100 * abs(off).max()))
    if abs(off).max() > 0.08:
        axo.log("FLAG the foot plates do not lie in one plane")
    ca, sa = math.cos(-turn), math.sin(-turn)
    M = np.array(((ca, sa, 0), (-sa, ca, 0), (0, 0, 1.0)))          # row vectors: x, y along the modules
    mv = lambda P: (P - c0) @ M
    for p in parts:
        p[0] = mv(p[0])
    A = np.concatenate([p[0] for p in parts]).reshape(-1, 3)
    lo, hi = A.min(0)[:2] - 1.2, A.max(0)[:2] + 1.2
    n = np.array((g[0], g[1], 0)) @ M
    top = np.array([(x, y, g[2] - c0[2] + n[0] * x + n[1] * y) for x, y in ((lo[0], lo[1]), (hi[0], lo[1]), (hi[0], hi[1]), (lo[0], hi[1]))])
    low = top.copy()
    low[:, 2] = top[:, 2].min() - 0.5
    parts.append([top[[[0, 1, 2], [0, 2, 3]]], axo.fill("paving"), False, "ground"])
    for i in range(4):
        j = (i + 1) % 4
        parts.append([np.array([(low[i], low[j], top[j]), (low[i], top[j], top[i])]), axo.fill("cut"), True, "cut"])
    v = np.array((1.0, -1.0, 0)) / math.sqrt(2)
    e = math.radians(float(arg("--up", 35.264)))
    R = np.array([np.cross((0, 0, 1), v), -math.sin(e) * v + (0, 0, math.cos(e)), math.cos(e) * v + (0, 0, math.sin(e))])
    sun = -v * 0.35 + R[0] * -0.80
    sun = np.array([sun[0], sun[1], math.tan(math.radians(48)) * math.hypot(sun[0], sun[1])])
    sun /= np.linalg.norm(sun)
    Q = np.concatenate([p[0] for p in parts]).reshape(-1, 3) @ R.T
    size = (Q.max(0) - Q.min(0))[:2]
    k = min((W - 4) / size[0], (H - 4) / size[1])
    axo.log("roof %.1f x %.1f m, %.2f mm per m, view from %.0f degrees up" % (*(A.max(0) - A.min(0))[:2], k, math.degrees(e)))
    box = ("canopy", [parts], R, sun, k, W, size[1] * k + 3, PX)
    I, _l, _h, nt = axo.render(*box, ground=low[0, 2] - 0.001)
    I[(axo.render(*box)[0] > 254).all(2)] = 255                     # no shadow outside the block
    P = np.full((int(H * PX), int(W * PX), 3), 255.0)
    y0 = (P.shape[0] - I.shape[0]) // 2
    P[max(y0, 0):max(y0, 0) + I.shape[0]] = I[:P.shape[0]]
    Image.fromarray(P.round().astype(np.uint8)).save(os.path.join(out, "canopy_view.png"), dpi=(PX * 25.4, PX * 25.4))
    axo.log("canopy_view.png: %d triangles" % nt)
    axo.log("RESULT ok" if not axo.FLAGS else "RESULT %d flags" % len(axo.FLAGS))


if __name__ == "__main__":
    main()
