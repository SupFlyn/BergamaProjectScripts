# -*- coding: utf-8 -*-
"""bergama_plan_area_tint_v1.py (29 Dec 2026): colours the existing houses of the masterplan copy by node area (Aras, 29 Dec: "showing areas with colouring over them was better").
python bergama_plan_area_tint_v1.py --plan plan_full.png --out plan_areas.png      areas = Data/bergama_area_zones.json (Aras's marks of 9 Nov); a house takes the nearest area. The masterplan itself is not changed."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
Image.MAX_IMAGE_PIXELS = None
HERE = os.path.dirname(os.path.abspath(__file__)); arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
DATA = arg("--data", os.path.join(HERE, "..", "Data")); F = 1.45 * .75
COL = {"N1": "AAB98F", "N2": "DBA6A1", "N3": "DDBD8C", "N4": "9DBFB0", "N5": "9DBBCB", "N6": "B9B791"}
KEY = {"YN": "N1", "DN": "N1", "2": "N2", "3": "N3", "4": "N4", "5": "N5", "6": "N6"}
Z = json.load(open(os.path.join(DATA, "bergama_area_zones.json")))["areas"]; P = json.load(open(os.path.join(DATA, "masterplan_place_v1.json")))
M, E = np.array(P["matrix"][:4]).reshape(2, 2), np.array(P["matrix"][4:])
im = np.asarray(Image.open(arg("--plan")).convert("RGB")).astype(np.float32); H, W = im.shape[:2]
S = 8; D = []; names = list(COL)                                   # distance to every area on a coarse grid
for n in names:
    m = Image.new("L", (W // S + 1, H // S + 1)); d = ImageDraw.Draw(m)
    for k, v in Z.items():
        if KEY[k] == n: d.polygon([tuple(p * F / S) for p in np.linalg.solve(M, (np.array(v["ring"])[:, :2] - E).T).T], fill=1)
    D.append(nd.distance_transform_edt(np.asarray(m) == 0))
D = np.array(D); near = D.argmin(0)
lo, hi = im.min(2), im.max(2); grey = hi - lo < 4
house = grey & (lo > 226) & (lo < 238); house = nd.binary_opening(house, iterations=1)
lab, n = nd.label(house); size = np.bincount(lab.ravel()); com = np.array(nd.center_of_mass(house, lab, range(1, n + 1)))
own = np.zeros(n + 1, int); own[1:] = near[(com[:, 0] / S).astype(int), (com[:, 1] / S).astype(int)]
c = np.array([[int(COL[k][i:i + 2], 16) for i in (0, 2, 4)] for k in names], np.float32)
out = im.copy(); ok = (size[lab] > 25) & (size[lab] < 60000) & (lab > 0); out[ok] = c[own[lab[ok]]]
# light wash on the ground inside each area
big = np.asarray(Image.fromarray(np.where(D.min(0) < 1, near, 255).astype(np.uint8)).resize((W // S * S + S, H // S * S + S), 0))[:H, :W]
g = grey & ~ok & (big < 255) & (lo > 200); t = c[np.minimum(big[g], 5)]
out[g] *= (1 - .3 * (1 - t / 255))
Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(arg("--out")); print("houses coloured", int((size[1:] > 25).sum()), {k: int((own[1:][size[1:] > 25] == i).sum()) for i, k in enumerate(names)}); print("RESULT ok")
