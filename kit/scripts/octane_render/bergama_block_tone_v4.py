# -*- coding: utf-8 -*-
"""Bergama: raw light of an Octane block -> the picture as Unreal 5.8 makes it, and the comparison.  v4, 25 Dec 2026 (one comparison picture per water).  Run: python bergama_block_tone_v4.py <block> <mode> [reference.png]
v3: difference per part of the picture (surfaces.npy of the block script, mode build)"""
import json, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bergama_unreal_tone_v1 as U
import bergama_block_tone_v1 as T
# exposure factor, local exposure, sharpening. The reference pictures were rendered in Unreal 5.9 on another laptop with its own project and are brighter; fitted on paving, steps and water of b1.
# Pictures rendered on this laptop (folder final_site3) follow the settings of its own Unreal 5.8 project
NEW59, OLD58 = (1.2, 0.9, 0.0), (1.0, 0.8, 2.0)
KEY, MODE = sys.argv[1:3]
REF = sys.argv[3] if len(sys.argv) > 3 else os.path.join(T.ROOT, "output", "edge_blocks", "final_site3", KEY + "_iso.png")
B = json.load(open(os.path.join(T.ROOT, "cached", "bergama_octane", "blocks", KEY, "bake.json")))
a = np.load(os.path.join(T.OUT, "%s_%s.npy" % (KEY, MODE))).astype(np.float64)
al = np.clip(a[..., 3:], 0, 1)
raw = a[..., :3] + (1 - al) * B["light"]["white"] * 1.2      # the background glows with white x 1.2 x 2^EV in the Unreal script
gain, U.LE, SHARP = OLD58 if "final_site3" in REF else NEW59
p = U.picture(raw * gain, B["light"]["ev"], B["look"]["wb"] + B["white"], B["grade"], 1920, SHARP if a.shape[1] >= 1920 else 0.0, 0.0)
if "final_site3" not in REF:                                            # pure white background, same step as bergama_edge_white.py
    bg = p[:12, :12].mean((0, 1))
    w = np.clip(((p - bg).min(2) * 255 + 14) / 12, 0, 1)
    w = (w * w * (3 - 2 * w))[..., None]
    p = np.where(w > 0.999, 1.0, np.clip(p + (1 - bg) * w, 0, 1))
Image.fromarray((p * 255 + 0.5).astype(np.uint8)).save(os.path.join(T.OUT, "%s_%s.png" % (KEY, MODE)))
if os.path.isfile(REF):
    r = np.asarray(Image.open(REF).convert("RGB").resize((p.shape[1], p.shape[0]), Image.BOX), float) / 255
    d, m = np.abs(p - r).mean(-1), al[..., 0] > 0.99
    print("%s: block difference %.4f, whole %.4f, over 5 %% on the block: %.1f %%; block mean Octane %s, Unreal %s; background %s / %s" % (KEY, d[m].mean(), d.mean(), 100 * (d[m] > .05).mean(),
          p[m].mean(0).round(3).tolist(), r[m].mean(0).round(3).tolist(), p[5:40, 5:40].mean().round(3), r[5:40, 5:40].mean().round(3)))
    F = os.path.join(T.OUT, KEY + "_surfaces.npy")
    if os.path.isfile(F):
        s = np.load(F)
        s = s[(np.arange(p.shape[0]) * s.shape[0] // p.shape[0])[:, None], np.arange(p.shape[1]) * s.shape[1] // p.shape[1]]
        N = json.load(open(F[:-3] + "json"))
        for i, n in enumerate(N):
            k = s == i
            if k.sum() > 0.0005 * k.size:
                print("  %-16s %5.1f %% of the block, difference %.4f, Octane %s, reference %s" % (n, 100 * k.sum() / m.sum(), d[k].mean(), p[k].mean(0).round(3).tolist(), r[k].mean(0).round(3).tolist()))
    Image.fromarray((np.concatenate([p, np.ones((12, p.shape[1], 3)), r]) * 255 + 0.5).astype(np.uint8)).save(os.path.join(T.OUT, KEY + ("_newer_water" if MODE.endswith("-new") else "") + "_octane_above_reference_below.jpg"), quality=93)
