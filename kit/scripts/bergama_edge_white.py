# -*- coding: utf-8 -*-
"""Bergama Group 6: pure white background for the edge block renders.   v1, 23 Dec 2026
Needs Pillow and numpy (cached/edge_blocks/venv has both). The render itself is never changed; the result is a copy beside it.
Use:  python bergama_edge_white.py <picture.png> [more pictures]   ->  <picture>_white.png
How: the background tone is measured in the four corners. Pixels near that tone are lifted towards 255, the nearer the more (soft step over BAND levels),
so leaf edges keep their soft edge and holes in the crowns turn white too. Everything darker than background - BAND (stone, water, plants, shadows) stays as rendered.
Prints a FLAG line when the corners differ, or when more than 3 % of the picture is lifted outside the connected background (gaps in tree crowns and the outline give about 1 %)."""
import sys
import numpy as np
from PIL import Image

BAND = 14.0

for fp in sys.argv[1:]:
    a = np.asarray(Image.open(fp).convert("RGB")).astype(float)
    c = np.array([a[:24, :24], a[:24, -24:], a[-24:, :24], a[-24:, -24:]]).reshape(4, -1, 3).mean(1)
    bg = c.mean(0)
    if np.ptp(c, axis=0).max() > 2.0 or bg.min() < 225:
        print("FLAG %s: corners differ or are not near white: %s" % (fp, c.round(1).tolist()))
        continue
    w = np.clip(((a - bg).min(2) + BAND) / (BAND - 2.0), 0.0, 1.0)      # 1 from 2 levels under the background tone on, 0 from BAND levels under it
    w = (w * w * (3 - 2 * w))[..., None]
    out = np.clip(a + (255.0 - bg) * w, 0, 255)
    out = np.where(w > 0.999, 255.0, out).round().astype(np.uint8)
    im = np.asarray(out)
    edge = np.zeros(w.shape[:2], bool)                                  # background area = reached from the border through lifted pixels
    lift = w[..., 0] > 0
    edge[0], edge[-1], edge[:, 0], edge[:, -1] = lift[0], lift[-1], lift[:, 0], lift[:, -1]
    while True:
        g = edge.copy()
        for ax in (0, 1):
            for back in (False, True):                                  # sweep in the four directions
                q = np.moveaxis(g, ax, 0)
                l = np.moveaxis(lift, ax, 0)
                r = range(len(q) - 2, -1, -1) if back else range(1, len(q))
                for i in r:
                    q[i] |= q[i + 1 if back else i - 1] & l[i]
        if (g == edge).all():
            break
        edge = g
    inside = float((lift & ~edge).mean() * 100)
    dst = fp.rsplit(".", 1)[0] + "_white.png"
    Image.fromarray(im).save(dst)
    print("%s: background %s -> 255; %.2f %% of the picture lifted outside the connected background%s" % (dst, bg.round(1).tolist(), inside, "   FLAG" if inside > 3.0 else ""))
