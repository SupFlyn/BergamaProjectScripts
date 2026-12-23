# -*- coding: utf-8 -*-
"""bergama_canopy_system_v1.py  (23 Dec 2026): concept sheet A0-2, box "Canopy system" (395.5 x 130 mm): one view of a canopy and the
six steps of the rule that makes it (the steps of the rules board CAN-03, in the colours and text sizes of the boards). Runs outside
Archicad. Module size, share to keep and repeat are read from the newest bergama_acbuild_v2_20*.py; the outline is CAN-03's example.
python bergama_canopy_system_v1.py --basemap basemap_layers.json [--view canopy.png] --out DIR
--view = picture of the slim canopy from its Archicad model (without it the place stays grey). Ends with "RESULT ok"."""
import glob, io, os, re

import fitz
from PIL import Image

import bergama_site_maps_v1 as S1
from bergama_site_maps_v1 import INK, MM, Sheet, arg, log, pen, rgb

W, H = 395.5, 121.0                                                # the box without the 9 mm of its title
VIEW = 150.0                                                       # mm, width of the view at the left
OUTLINE = [(0.6, 0.7), (10.4, 0.7), (10.4, 3.5), (17.3, 3.5), (17.3, 11.2), (7.1, 11.2), (7.1, 8.4), (0.6, 8.4)]      # m, example of CAN-03


def rule():
    fp = sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "bergama_acbuild_v2_20*.py")))[-1]
    s = open(fp, encoding="utf-8").read()
    num = lambda k: float(re.search(r"^%s\s*=\s*([0-9.]+)" % k, s, re.M).group(1))
    rep = re.findall(r"[A-Z]", re.search(r"^CAN_SQ_REPEAT\s*=\s*\(([^)]*)\)", s, re.M).group(1))
    log("rule from %s: module %.1f m, keep from %.0f %%, repeat %s" % (os.path.basename(fp), num("CAN_SQ_M"), num("CAN_SQ_KEEP") * 100, " ".join(rep)))
    return num("CAN_SQ_M"), num("CAN_SQ_KEEP"), rep


def inside(x, y, poly):
    c = False
    for (x1, y1), (x2, y2) in zip(poly, poly[-1:] + poly[:-1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def main():
    log("bergama_canopy_system_v1")
    os.makedirs(S1.OUT, exist_ok=True)
    M, keep, rep = rule()
    cells = {}
    for i in range(-1, 7):
        for j in range(-1, 5):
            f = sum(inside((i + (a + .5) / 10) * M, (j + (b + .5) / 10) * M, OUTLINE) for a in range(10) for b in range(10)) / 100.0
            if f:
                cells[i, j] = f
    kept = [c for c, f in cells.items() if f >= keep]
    i0 = min(i for i, _ in kept)
    kind = {(i, j): rep[(i - i0) % len(rep)] for i, j in kept}
    trees = [c for c, k in kind.items() if k == "X" or (kind.get((c[0] - 1, c[1])) != "X" and kind.get((c[0] + 1, c[1])) != "X")]
    s = Sheet("canopy_system", W, H)
    v = arg("--view")
    if v:
        im = Image.open(v).convert("RGB")
        r = VIEW / H
        w, h = (im.width, int(im.width / r)) if im.width / im.height < r else (int(im.height * r), im.height)
        im = im.crop(((im.width - w) // 2, (im.height - h) // 2, (im.width + w) // 2, (im.height + h) // 2))
        b = io.BytesIO()
        im.save(b, "JPEG", quality=92)
        s.pg.insert_image(fitz.Rect(0, 0, VIEW * MM, H * MM), stream=b.getvalue())
    else:
        s.box(0, 0, VIEW, H, None, rgb("F0F0F0"))
        s.text(VIEW / 2, H / 2, "View of the slim canopy", "caption", al="c")
        log("FLAG no --view: the place of the view stays grey")
    mark, deck, glass, solid, light = pen("marker")[0], pen("deck")[0], rgb("D5D9DE"), rgb("B4B4B4"), rgb("F0F0F0")
    line = rgb("7B7C79")
    steps = ["Outline from the plan", "%.0f m grid" % M, "Keep squares half inside", "Repeat in rows of three", "Trees carry the roof", ""]
    x0, gap = VIEW + 14.0, 9.0
    cw = (W - x0 - 2 * gap) / 3
    k = min(cw / 18.4, 46.0 / 12.4)                                # mm per m
    for n, lab in enumerate(steps):
        ox, oy = x0 + (n % 3) * (cw + gap), (n // 3) * 61.5
        P = lambda x, y: (ox + (x + 0.1) * k, oy + 56.0 - (y + 0.1) * k)
        s.text(ox, oy + 5.0, "%d" % (n + 1), "drawing_title", bold=True)
        s.text(ox + 7.0, oy + 5.0, lab, "drawing_label")
        if n == 5:                                                 # the step is named by its three colours
            for a, (f_, word) in enumerate(((solid, "Solid"), (glass, "Glass"), (deck, "Slats"))):
                s.box(ox + 7 + a * 21.5, oy + 1.3, ox + 11 + a * 21.5, oy + 5.2, line, f_, 0.13)
                s.text(ox + 12.3 + a * 21.5, oy + 5.0, word, "drawing_label")
        for (i, j), f in cells.items():
            q = [P(i * M, j * M), P((i + 1) * M, j * M), P((i + 1) * M, (j + 1) * M), P(i * M, (j + 1) * M)]
            c = P((i + .5) * M, (j + .5) * M)
            X = kind.get((i, j))
            if n == 1:
                s.poly([q], None, line, 0.13)
            elif n >= 2 and X:
                if n == 2:
                    s.poly([q], deck, line, 0.13)
                elif n == 3:
                    s.poly([q], mark if X == "X" else light, line, 0.18)
                elif n == 4:
                    s.poly([q], light, line, 0.18)
                    if X == "X":
                        s.poly([[q[0], q[2]], [q[1], q[3]]], None, line, 0.13, close=False)
                    if (i, j) in trees:
                        s.dot(*c, 1.1, None, INK)
                elif X == "X":
                    for a, b, f_ in ((0, 1, glass), (1, 2, glass), (2, 3, deck), (3, 0, deck)):
                        s.poly([[q[a], q[b], c]], f_, line, 0.13)
                else:
                    s.poly([[q[3], q[0], q[1]]], solid, line, 0.13)
                    s.poly([[q[1], q[2], q[3]]], deck, line, 0.13)
        if n < 3:
            s.poly([[P(*p) for p in OUTLINE]], None, mark, 0.7 if n == 0 else 0.4)
    s.save()
    log("example: %d squares kept, %d trees" % (len(kept), len(trees)))
    log("RESULT ok")


S1.OUT = os.path.abspath(arg("--out", "canopy_system"))
if __name__ == "__main__":
    main()
