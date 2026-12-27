# -*- coding: utf-8 -*-
"""Bergama: one sheet with the h1 test cameras, free part of the facade under each.  v1, 25 Dec 2026"""
import os
from PIL import Image, ImageDraw, ImageFont
O = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), *(("Assets",) if os.path.isdir(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Assets", "output", "bergama_ue5")) else ()), "output", "bergama_ue5", "nil")
T = [("f", "1", "77 % free (crowns as closed solids 69 %)", "eye (1.5, -32.5), 1.6 m, lens 30 mm"), ("g", "2", "78 % free (crowns as closed solids 72 %)", "eye (10.5, -28.0), 1.6 m, lens 25 mm"), ("h", "3", "82 % free (crowns as closed solids 77 %)", "eye (18.0, -25.0), 1.6 m, lens 28 mm"), ("c", "Water side, for comparison", "54 % free before trunks were counted: below 60", "eye (103, -86), 1.6 m, lens 40 mm")]
F = [ImageFont.truetype(r"C:\Windows\Fonts\%s.ttf" % f, s) for f, s in (("arialbd", 22), ("arial", 19))]
W, H = 960, 462; S = Image.new("RGB", (2 * W + 60, 2 * (H + 100) + 20), "white"); D = ImageDraw.Draw(S)
for i, (k, n, a, c) in enumerate(T):
    x, y = 20 + i % 2 * (W + 20), 20 + i // 2 * (H + 100)
    S.paste(Image.open(os.path.join(O, "c_h1_" + k, "hub_T1.png")).convert("RGB").resize((W, H), Image.LANCZOS), (x, y)); D.text((x, y + H + 10), n + ":  " + a, "black", F[0]); D.text((x, y + H + 40), c + "  (local coordinates of the hub)", "#444444", F[1])
S.save(os.path.join(O, "H1_CAMERAS.jpg"), quality=92, subsampling=0)