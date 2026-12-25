# -*- coding: utf-8 -*-
"""bergama_water_underground_v1.py (25 Dec 2026): the ground below the cut line of the water diagram in the project's own section style
(Aras 25 Dec, 11:22 UTC: "lets use our own section style over there").  Earth, roots and paving come from bergama_section_look_v1_9.py, as in the node sections.
layer(...) gives one picture of a cut face; put(...) lays it on the sheet along the slope of the view."""
import copy, os, sys
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
try:
    import bergama_section_look_v1_9 as look
except ImportError:
    import look19 as look
TREES, TEX = "/mnt/project-files/library/trees_real_2026-12-24/", "/mnt/project-files/final_review_2026-12-23/surface_textures/"
LOOK0 = copy.deepcopy(look.LOOK)
PX = 48                                                            # points of the picture for 1 m


class Face(look.Section):
    """collects the pictures of the section look on one canvas"""
    def picture(self, key, make, x, z, w, h):
        im = make().resize((max(1, round(w * PX)), max(1, round(h * PX))), Image.LANCZOS)
        q = Image.new("RGBA", self.canvas.size, (0, 0, 0, 0))
        q.paste(im, (round((x - w / 2 - self.s["x"][0]) * PX), round((self.s["z"][1] - z - h) * PX)))
        self.canvas = Image.alpha_composite(self.canvas, q)


def layer(ground, low, depth, roots=(), planted=(), paved=(), stores=(), strength=.8, seed=8):
    """ground = [[x, z]..] left to right; low = lower edge; depth = m until the earth has faded; roots [[x, height, picture]..]; paved [[from, to, texture]..]"""
    look.LOOK.clear(); look.LOOK.update(copy.deepcopy(LOOK0))
    U = look.LOOK["under"]; U["px_per_m"] = PX
    x, hi = [ground[0][0], ground[-1][0]], max(z for _, z in ground) + .5
    s = Face(dict(scale=250, x=x, z=[low, hi], ground=ground, view=[], trees=[], people=[], labels=[]), TREES, TEX)
    s.canvas = Image.new("RGBA", (round((x[1] - x[0]) * PX), round((hi - low) * PX)), (0, 0, 0, 0))
    u = dict(planted=planted, stores=[dict(x=q) for q in stores])
    s.trunks = [r[0] for r in roots]
    grown = [s.grow(u, *r, seed=seed + i) for i, r in enumerate(roots)]
    U["earth_m"], U["earth_alpha"] = depth, strength
    s.earth(u, grown)
    if paved:                                                      # paving as deep as in the node sections
        U["earth_m"], U["earth_alpha"] = 3.4, .92
        keep, s.canvas = s.canvas, Image.new("RGBA", s.canvas.size, (0, 0, 0, 0))
        s.earth(dict(paved=paved), [])
        m = Image.new("L", s.canvas.size, 0); d = ImageDraw.Draw(m)
        for a, b, _ in paved:
            d.rectangle([(a - x[0]) * PX, 0, (b - x[0]) * PX, m.height], fill=255)
        s.canvas = Image.alpha_composite(keep, Image.composite(s.canvas, Image.new("RGBA", m.size, (0, 0, 0, 0)), m))
    for r in grown:
        s.roots(r)
    return s.canvas, (x[0], hi)


def put(canvas, at, to, res=11.8):
    """to(x, z) = place on the sheet in mm (a flat face, so the map is linear); gives the picture and its box in mm"""
    x0, z0 = at; w, h = canvas.width / PX, canvas.height / PX
    o, a, b = (np.array(to(*q), float) for q in ((x0, z0), (x0 + 1, z0), (x0, z0 - 1)))
    M = np.c_[a - o, b - o]                                        # mm for 1 m
    K = np.array([o + M @ q for q in ((0, 0), (w, 0), (0, h), (w, h))])
    lo, hi = K.min(0), K.max(0); n = np.ceil((hi - lo) * res).astype(int)
    I = np.linalg.inv(M) * PX
    c = I @ (lo - o); I = I / res
    return canvas.transform(tuple(n), Image.AFFINE, (I[0, 0], I[0, 1], c[0], I[1, 0], I[1, 1], c[1]), Image.BICUBIC), (*lo, *(lo + n / res))
