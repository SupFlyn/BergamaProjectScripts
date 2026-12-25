# -*- coding: utf-8 -*-
"""Bergama: raw light of an Octane block -> the picture as Unreal 5.8 makes it, and the comparison.  v2, 25 Dec 2026.  Run: python bergama_block_tone_v2.py <block> <mode> [reference.png]"""
import json, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bergama_unreal_tone_v1 as U
import bergama_block_tone_v1 as T
KEY, MODE = sys.argv[1:3]
REF = sys.argv[3] if len(sys.argv) > 3 else os.path.join(T.ROOT, "output", "edge_blocks", "final_site3", KEY + "_iso.png")
B = json.load(open(os.path.join(T.ROOT, "cached", "bergama_octane", "blocks", KEY, "bake.json")))
a = np.load(os.path.join(T.OUT, "%s_%s.npy" % (KEY, MODE))).astype(np.float64)
al = np.clip(a[..., 3:], 0, 1)
raw = a[..., :3] + (1 - al) * B["light"]["white"] * 1.2      # the background glows with white x 1.2 x 2^EV in the Unreal script
p = U.picture(raw, B["light"]["ev"], B["look"]["wb"] + B["white"], B["grade"], 1920, 2.0 if a.shape[1] >= 1920 else 0.0, 0.0)
Image.fromarray((p * 255 + 0.5).astype(np.uint8)).save(os.path.join(T.OUT, "%s_%s.png" % (KEY, MODE)))
if os.path.isfile(REF):
    r = np.asarray(Image.open(REF).convert("RGB").resize((p.shape[1], p.shape[0]), Image.BOX), float) / 255
    d, m = np.abs(p - r).mean(-1), al[..., 0] > 0.99
    print("%s: block difference %.4f, whole %.4f, over 5 %% on the block: %.1f %%; block mean Octane %s, Unreal %s; background %s / %s" % (KEY, d[m].mean(), d.mean(), 100 * (d[m] > .05).mean(),
          p[m].mean(0).round(3).tolist(), r[m].mean(0).round(3).tolist(), p[5:40, 5:40].mean().round(3), r[5:40, 5:40].mean().round(3)))
    Image.fromarray((np.concatenate([p, np.ones((12, p.shape[1], 3)), r]) * 255 + 0.5).astype(np.uint8)).save(os.path.join(T.OUT, KEY + "_octane_above_unreal_below.jpg"), quality=93)
