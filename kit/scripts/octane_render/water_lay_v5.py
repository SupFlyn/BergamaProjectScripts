# -*- coding: utf-8 -*-
"""lays our water and the new one side by side.  python water_lay_v5.py <letter> <words>"""
import os, shutil, sys
from PIL import Image, ImageDraw, ImageFont
O = os.path.dirname(os.path.abspath(__file__)); H = r"C:\Users\Administrator\Downloads\Bergama\Assets\output\bergama_octane\house"; L, words = sys.argv[1:3]
r, l = os.path.join(O, "right_v5%s.png" % L), os.path.join(O, "left_no_dots.png"); shutil.copy2(H + r"\river_winter_pairleftD_test.png", l); shutil.copy2(H + r"\river_winter_pairright%s_test.png" % L, r)
P = [Image.open(q).convert("RGB") for q in (l, r)]; w, h = P[0].size; I = Image.new("RGB", (2 * w + 12, h + 56), "white"); d = ImageDraw.Draw(I); F = ImageFont.truetype("arial.ttf", 30)
for i, (p, t) in enumerate(zip(P, ("Our water", "New water (Pro Particles), " + words))):
    I.paste(p, (i * (w + 12), 56)); d.text((i * (w + 12) + 8, 10), t, fill=(30, 30, 30), font=F)
I.save(os.path.join(O, "side_by_side_v5%s.png" % L)); print("saved side_by_side_v5%s.png" % L)
