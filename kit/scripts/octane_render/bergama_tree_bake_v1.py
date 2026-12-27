# -*- coding: utf-8 -*-
"""Bergama: leaf and bark pictures of the tree species that no edge block has yet (ash, stone pine, olive), for Octane.  v1, 26 Dec 2026
Same rows, tints and crowns as bergama_ue5_real_trees_v3.py, same rule as leaf_pic() of bergama_block_bake_v3.py.
Writes cached/bergama_octane/trees/*.png and trees.json (full paths). Works when the last line is "bake done"."""
import json, math, os, re
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = (os.environ.get("BGA_ASSETS") or os.path.join(os.path.expanduser("~"), "Downloads", "Bergama", "Assets"))
OUT = os.path.join(ROOT, "cached", "bergama_octane", "trees")
os.makedirs(OUT, exist_ok=True)
O = dict(UEC=os.path.join(ROOT, "cached", "bergama_ue5"), GP="", MAKER={}, toned=None, os=os, re=re, math=math)
exec(open(os.path.join(os.path.dirname(ROOT), "Unreal", "Project Files", "scripts", "bergama_ue5_real_trees_v3.py"), encoding="utf-8-sig").read(), O)
LUM, THROUGH = np.array([0.2126, 0.7152, 0.0722], np.float32), 0.45
full = lambda q: os.path.join(O["TREES_REAL"], *q.split("/"))


def pic(name, path, tint, grey, mask):
    im = Image.open(path)
    a = np.asarray(im.convert("RGB"), np.float32) / 255
    c = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    c = np.clip((c + ((c @ LUM)[..., None] * np.array([0.97, 1.03, 0.90]) - c) * grey) * np.array(tint), 0, 1)
    c = np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
    f = os.path.join(OUT, name + ".png")
    Image.fromarray((c * 255 + 0.5).astype(np.uint8)).save(f, compress_level=1)
    if not mask:
        return f, None
    m = np.asarray(im.convert("RGBA").getchannel("A") if mask == "A" else Image.open(mask).convert("RGB").getchannel("R"))
    print("  %s: mask covers %.0f %%" % (name, 100 * (m > 76).mean()))
    Image.fromarray(((m > 76) * 255).astype(np.uint8)).save(f[:-4] + "_alpha.png")
    return f, f[:-4] + "_alpha.png"


T = {}
for s, k in (("ash", "ash"), ("stone_pine", "pine"), ("olive", "olive")):
    R, slots = O["REAL"][k], []
    for i, (rx, c, m, wood, tint, grey) in enumerate(R["slots"]):
        col, al = pic("tree_%s_%d" % (s, i), full(c), tint, grey, m if m in (None, "A") else full(m))
        slots.append({"rx": rx, "col": col, "alpha": al, "through": 0.0 if wood else THROUGH, "rough": 0.9 if wood else 0.6})
    T[s] = {"file": full(R["file"]), "slots": slots, "full": O["TREE_FULL"].get(k), "trunk": full("plane_trunk/plane_trunk.glb"), "trunk_height": 6.39}
    print(s, os.path.isfile(T[s]["file"]), len(slots), "slots")
json.dump(T, open(os.path.join(OUT, "trees.json"), "w", encoding="utf-8"), indent=1)
print("bake done")
