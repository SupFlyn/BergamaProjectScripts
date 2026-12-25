# -*- coding: utf-8 -*-
"""Bergama: the tree tests side by side, name and height under each.  v1, 25 Dec 2026.  python -X utf8 tree_sheet_v1.py <folder with treetest_*.png> <out png>"""
import json, os, re, sys
from PIL import Image, ImageDraw, ImageFont
D, out = sys.argv[1:3]
T = {m[1]: float(m[2]) for m in re.finditer(r"test (\w+): .*?height ([\d.]+) m", open(os.path.join(D, "log.txt"), encoding="utf-8-sig").read())}
N = {"pine": ("Stone pine", "Pinus pinea, exact species"), "ash": ("Ash", "Green Ash, same genus"), "olive": ("Olive", "Olea europaea, exact species"), "plane": ("Plane", "true plane bark, maple-shaped leaves"),
     "willow": ("Willow", "Salix mucronata, same genus"), "tamarisk": ("Tamarisk", "Tamarix gallica, same genus")}
F = lambda s: ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", s)
W = Image.new("RGB", (3 * 960 + 40, 2 * 820 + 20), "white")
d = ImageDraw.Draw(W)
for i, k in enumerate(N):
    x, y = i % 3 * 980, i // 3 * 840
    W.paste(Image.open(os.path.join(D, "treetest_%s.png" % k)).convert("RGB"), (x, y))
    d.text((x + 8, y + 724), "%s, %.1f m" % (N[k][0], T[k]), font=F(40), fill="black")
    d.text((x + 8, y + 772), N[k][1] + "; person 1.76 m", font=F(26), fill=(90, 90, 90))
W.save(out)