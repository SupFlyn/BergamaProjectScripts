# -*- coding: utf-8 -*-
"""Bergama: raw light of an Octane block render -> the picture, with the tone curve of Unreal, and the comparison with the Unreal picture.  v1, 25 Dec 2026
Run:  python bergama_block_tone_v1.py <block> <mode> [reference.png]
Curve: Unreal's standard film curve (slope 0.88, toe 0.55, shoulder 0.26, black clip 0, white clip 0.04), saturation, contrast and white balance of the render script.
Not copied: Unreal's small widening of very saturated colours.  Works when the picture and the patch list are written."""
import json, os, sys
import numpy as np
from PIL import Image


ROOT = (os.environ.get("BGA_ASSETS") or os.path.join(os.path.expanduser("~"), "Downloads", "Bergama", "Assets"))
OUT = os.path.join(ROOT, "output", "bergama_octane", "blocks")
A01 = np.array([[1.4514393161, -0.2365107469, -0.2149285693], [-0.0765537734, 1.1762296998, -0.0996759264], [0.0083161484, -0.0060324498, 0.9977163014]])      # AP0 -> AP1
A10 = np.linalg.inv(A01)
SX = np.array([[0.4123907993, 0.3575843394, 0.1804807884], [0.2126390059, 0.7151686788, 0.0721923154], [0.0193308187, 0.1191947798, 0.9505321522]])
D60 = np.array([[1.0130349, 0.0061053, -0.0149710], [0.0076982, 0.9981633, -0.0050320], [-0.0028413, 0.0046851, 0.9245061]])                            # D65 -> D60, Bradford
XA = np.array([[1.6410233797, -0.3248032942, -0.2364246952], [-0.6636628587, 1.6153315917, 0.0167563477], [0.0117218943, -0.0082844420, 0.9883948585]])      # XYZ -> AP1
TO1 = XA @ D60 @ SX
FROM1 = np.linalg.inv(TO1)
Y1 = np.array([0.2722287168, 0.6740817658, 0.0536895174])
BLUE = A01 @ np.array([[0.9404372683, -0.0183068787, 0.0778696104], [0.0083786969, 0.8286599939, 0.1629613092], [0.0005471261, -0.0008833746, 1.0003362486]]) @ A10


def srgb(a):
    a = np.clip(a, 0, 1)
    return np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055)


def white_balance(T):
    def xyz(t):
        x = 0.244063 + 0.09911e3 / t + 2.9678e6 / t ** 2 - 4.6070e9 / t ** 3 if t <= 7000 else 0.237040 + 0.24748e3 / t + 1.9018e6 / t ** 2 - 2.0064e9 / t ** 3
        y = -3 * x * x + 2.87 * x - 0.275
        return np.array([x / y, 1, (1 - x - y) / y])
    M = np.array([[0.8951, 0.2664, -0.1614], [-0.7502, 1.7135, 0.0367], [0.0389, -0.0685, 1.0296]])
    a, b = M @ xyz(T * 1.4388 / 1.438), M @ np.array([0.95047, 1, 1.08883])
    return np.linalg.inv(SX) @ np.linalg.inv(M) @ np.diag(b / a) @ M @ SX


def film(c):
    """linear AP1 -> 0..1 linear AP1"""
    c = c @ BLUE.T * 0.6 + c * 0.4
    a = np.maximum(c @ A10.T, 0)
    mx, mn = a.max(-1), a.min(-1)
    sat = (np.maximum(mx, 1e-10) - np.maximum(mn, 1e-10)) / np.maximum(mx, 1e-2)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    chroma = np.sqrt(np.maximum(b * (b - g) + g * (g - r) + r * (r - b), 0))
    yc = (r + g + b + 1.75 * chroma) / 3
    x = (sat - 0.4) / 0.2
    t = np.maximum(1 - np.abs(x / 2), 0)
    s = (1 + np.sign(x) * (1 - t * t)) / 2
    gg = 0.05 * s
    glow = np.where(yc <= 2 / 3 * 0.08, gg, np.where(yc >= 0.16, 0, gg * (0.08 / np.maximum(yc, 1e-6) - 0.5)))
    a = a * (1 + glow)[..., None]
    hue = np.degrees(np.arctan2(np.sqrt(3) * (a[..., 1] - a[..., 2]), 2 * a[..., 0] - a[..., 1] - a[..., 2]))
    hw = np.clip(1 - np.abs(hue / 67.5), 0, 1)
    hw = (hw * hw * (3 - 2 * hw)) ** 2
    a[..., 0] += hw * sat * (0.03 - a[..., 0]) * 0.18
    w = np.maximum(a @ A01.T, 0)
    w = (w @ Y1)[..., None] * 0.04 + w * 0.96
    sl, toe, sh, bc, wc = 0.88, 0.55, 0.26, 0.0, 0.04
    ts, ss = 1 + bc - toe, 1 + wc - sh
    bt = (0.18 + bc) / ts - 1
    tm = np.log10(0.18) - 0.5 * np.log((1 + bt) / (1 - bt)) * (ts / sl)
    st = (1 - toe) / sl - tm
    sm = sh / sl - st
    L = np.log10(np.maximum(w, 1e-10))
    line = sl * (L + st)
    lo = -bc + 2 * ts / (1 + np.exp(-2 * sl / ts * (L - tm)))
    hi = (1 + wc) - 2 * ss / (1 + np.exp(2 * sl / ss * (L - sm)))
    lo, hi = np.where(L < tm, lo, line), np.where(L > sm, hi, line)
    t = np.clip((L - tm) / (sm - tm), 0, 1)
    t = 1 - t if sm < tm else t
    t = (3 - 2 * t) * t * t
    o = lo + (hi - lo) * t
    o = np.maximum((o @ Y1)[..., None] * 0.07 + o * 0.93, 0)
    return o @ np.linalg.inv(BLUE * 0.6 + np.eye(3) * 0.4).T


def picture(raw, B, gain=1.0):
    g = B["grade"]
    c = np.maximum(raw * gain, 0) @ white_balance(B["look"]["wb"] + B["white"]).T
    c = c @ TO1.T
    y = (c @ Y1)[..., None]
    c = np.maximum(y + (c - y) * g[0], 0)
    c = (c / 0.18) ** g[1] * 0.18 * np.array(g[2:5])
    return srgb(film(c) @ FROM1.T)


if __name__ == "__main__":
    KEY, MODE = sys.argv[1:3]
    REF = sys.argv[3] if len(sys.argv) > 3 else os.path.join(ROOT, "output", "edge_blocks", "final_site3", KEY + "_iso.png")
    B = json.load(open(os.path.join(ROOT, "cached", "bergama_octane", "blocks", KEY, "bake.json")))
    print("paper white 1.0 -> %s, background %.1f -> %s" % (picture(np.ones((1, 3)), B).round(3).tolist(), B["light"]["white"], picture(np.full((1, 3), B["light"]["white"]), B).round(3).tolist()))
    ref = np.asarray(Image.open(REF).convert("RGB"), np.float32) / 255
    print("background of the Unreal picture", ref[10:60, 10:60].mean((0, 1)).round(3).tolist())
    GAIN = 1 / 1.2                                     # Unreal: exposure 1 / (1.2 x 2^EV)
    lo, hi, want = 0.5, 30.0, float(ref[10:60, 10:60].mean())      # paper level that gives the measured background of the Unreal picture
    for _ in range(40):
        mid = (lo * hi) ** 0.5
        lo, hi = (mid, hi) if picture(np.full((1, 3), mid), B, GAIN).mean() < want else (lo, mid)
    if MODE != "curve":
        a = np.load(os.path.join(OUT, "%s_%s.npy" % (KEY, MODE))).astype(np.float64)
        al = np.clip(a[..., 3:], 0, 1)
        raw = a[..., :3] + (1 - al) * mid
        p = picture(raw, B, GAIN)
        Image.fromarray((p * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, "%s_%s.png" % (KEY, MODE)))
        r = np.asarray(Image.open(REF).convert("RGB").resize((p.shape[1], p.shape[0]), Image.BOX), np.float32) / 255
        solid = al[..., 0] > 0.99
        print("mean difference on the block %.3f, mean Octane %s, Unreal %s" % (np.abs(p - r)[solid].mean(), p[solid].mean(0).round(3).tolist(), r[solid].mean(0).round(3).tolist()))
        h, w = p.shape[:2]
        for n, (x0, y0, x1, y1) in {"cycle path": (.26, .39, .30, .42), "pavers": (.30, .27, .34, .31), "quay": (.245, .47, .26, .49), "bank": (.40, .47, .44, .53), "water": (.55, .62, .65, .70), "cut left": (.15, .50, .25, .55), "cut right": (.6, .87, .7, .9)}.items():
            q = np.s_[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
            print("  %-10s Octane %s  Unreal %s" % (n, p[q].mean((0, 1)).round(3).tolist(), r[q].mean((0, 1)).round(3).tolist()))
