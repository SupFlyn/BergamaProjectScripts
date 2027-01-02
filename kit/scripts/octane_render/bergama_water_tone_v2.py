# -*- coding: utf-8 -*-
"""Bergama: light of the water render -> picture; the land of a full view comes from this render (31 Dec: its rocks and soil changed); BGA_LAND=final takes it from the finished block picture.  v2, 26 Dec 2026
v2: water in the shade is measured against the sunlit water of the same picture
Run: python bergama_water_tone_v2.py <block> <version>-<view> [mirror strength] [shade] [veil] [light in the water] [ripples in the mirror]"""
import json, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bergama_unreal_tone_v1 as U
import bergama_block_tone_v1 as T
KEY, MODE = sys.argv[1:3]
SHADE = float(sys.argv[4]) if len(sys.argv) > 4 else .28      # clear water (v5): about .05, its shadows are real
MIR = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0
VEIL = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0      # share of the even part of the mirror taken off, as a polarising filter does: deeper colour, the bright folds stay
GAIN = float(sys.argv[6]) if len(sys.argv) > 6 else 1.0      # light that comes out of the water (bed and stones) times this; the mirror stays: the bed of the river pictures is about as bright as their dry stones
FOLDS = float(sys.argv[7]) if len(sys.argv) > 7 else 1.0     # share of the ripples in the mirror that stays; its even brightness stays whole (Aras 2 Jan on the 13 blocks: "too ripply")
W = os.path.join(T.ROOT, "output", "bergama_octane", "water")
LAP = 128


def join(n):
    """upright strips of one light layer -> <key>_<mode>_<n>.npy; soft over the 128 pixels they share"""
    F = [os.path.join(W, "%s_%s_%dof%d_%s.npy" % (KEY, MODE, i + 1, STRIPS, n)) for i in range(STRIPS)]
    if not all(os.path.isfile(q) for q in F):
        if n in ("sun", "sky", "mirror", "mask"):
            sys.exit("FLAG strips of %s missing" % n)
        return
    out = np.load(F[0])
    for q in F[1:]:
        b = np.load(q); p, s = out[:, -LAP:], b[:, :LAP]
        k = float(s[..., :3].mean() / max(p[..., :3].mean(), 1e-9)) if out.ndim == 3 else 1.0
        g = np.linspace(0, 1, LAP + 2)[1:-1].astype(out.dtype); g = g[None, :, None] if out.ndim == 3 else g[None]
        print("%sjoin %s: brightness in the overlap x %.3f" % ("FLAG " if abs(k - 1) > .08 else "", n, k))
        out = np.concatenate([out[:, :-LAP], p * (1 - g) + s * g, b[:, LAP:]], 1)
    np.save(os.path.join(W, "%s_%s_%s.npy" % (KEY, MODE, n)), out)


STRIPS = int(os.environ.get("BGA_STRIPS", "0"))
if STRIPS > 1:
    for n_ in ("sun", "sky", "mirror", "mask", "ao", "open"):
        join(n_)
f = lambda n: np.load(os.path.join(W, "%s_%s_%s.npy" % (KEY, MODE, n))).astype(np.float64)
B = json.load(open(os.path.join(T.ROOT, "cached", "bergama_octane", "blocks", KEY, "bake.json")))
a = f("sun")
m = f("mask")[..., 1:2] if os.path.isfile(os.path.join(W, "%s_%s_mask.npy" % (KEY, MODE))) else np.ones_like(a[..., 1:2])
mi = f("mirror")[..., :3]
if os.path.isfile(os.path.join(W, "%s_%s_open.npy" % (KEY, MODE))):      # high decks and walls mirror as one dark flat field: half of the open sky is mixed in, so the ripples stay visible
    mi += .5 * np.clip(f("open")[..., :3] - mi, 0, None)
land = a.copy(); land[..., :3] += f("sky")[..., :3] + f("mirror")[..., :3]      # the land of this render, with its own rocks and soil


def even_of(q, k, px):
    """soft mean over px pixels, only from pixels where k counts: nothing of the land runs into the water"""
    H, B_ = q.shape[:2]
    fy, fx = np.fft.fftfreq(2 * H)[:, None], np.fft.rfftfreq(2 * B_)[None]
    G = np.exp(-2 * (np.pi * px) ** 2 * (fy ** 2 + fx ** 2))
    f_ = lambda z: np.fft.irfft2(np.fft.rfft2(z, (2 * H, 2 * B_)) * G, (2 * H, 2 * B_))[:H, :B_]
    n = np.maximum(f_(k), 1e-4)
    return np.stack([f_(q[..., i] * k) for i in range(q.shape[2])], -1) / n[..., None], n


wet = np.clip(m[..., 0] / max(np.percentile(m, 99.5), 1e-9), 0, 1)
wet = np.where(wet > .6, wet, 0)
if FOLDS < 1:
    e_, _ = even_of(mi, wet, a.shape[1] / 1280 * 30)
    sky_ = np.array(json.loads(os.environ.get("BGA_MIRROR", "null")) or e_, float)      # BGA_MIRROR: one colour of mirrored sky for all blocks (Aras 2 Jan: "make all water in samecolour", "The bluish colour is beter"); walls and bridges mirrored it brown or green
    print("mirror, even part: middle %s, share of ripples kept %.2f" % (np.median(e_[wet > .9], 0).round(4).tolist() if (wet > .9).any() else None, FOLDS))
    GLOSS = float(os.environ.get("BGA_GLOSS", "0"))             # Aras 2 Jan: "a little bit more reflective": banks, walls and sky stay readable in the mirror as light and dark; its colour stays the one of all blocks
    if GLOSS and (wet > .9).any():
        s_, _ = even_of(mi, wet, a.shape[1] / 1280 * 7)
        s_ = s_.mean(-1); sky_ = sky_ * (np.clip(s_ / max(np.median(s_[wet > .9]), 1e-9), .45, 1.5) ** GLOSS)[..., None]
    mi = mi * (1 - wet[..., None]) + (sky_ + FOLDS * (mi - e_)) * wet[..., None]
DEEP = 1.0
MURK = float(os.environ.get("BGA_MURK", "0"))                # trial without the card: share of the bed hidden by cloudy water away from the bank; the real cloud comes from the render
if MURK:
    l_ = a[..., :3] + f("sky")[..., :3]
    e_, n = even_of(l_, wet, a.shape[1] / 1280 * 30)
    k_ = (MURK * np.clip(1.6 * n - .8, 0, 1) * wet)[..., None]
    q = os.path.join(W, KEY + "_depth.npy")                 # trial: depth of the water per pixel, metres (Aras 2 Jan: "make transparancy height based"); clear where it is shallow
    if os.path.isfile(q):
        d_ = np.asarray(Image.fromarray(np.load(q).astype(np.float32)).resize((a.shape[1], a.shape[0]), Image.BILINEAR), float)
        g_, _ = even_of(d_[..., None], wet * (d_ > .01), a.shape[1] / 1280 * 9)
        t_ = np.clip((g_ / np.median(d_[(wet > .9) & (d_ > .01)]) - .25) / .75, 0, 1)
        DEEP = (t_ * t_ * (3 - 2 * t_)) * np.clip(1.6 * n - .8, .0, 1)[..., None]
        k_ = MURK * DEEP * wet[..., None]
    a[..., :3] += k_ * (e_ - l_)
CLEAR = np.array(json.loads(os.environ.get("BGA_CLEAR", "[1, 1, 1]")))      # trial without the card: what clearer or shallower water would let through, red green blue
a[..., :3] = GAIN * (1 + (CLEAR - 1) * DEEP) * (a[..., :3] + f("sky")[..., :3]) + mi * MIR
EVEN = np.median(mi[m[..., 0] > .5 * m.max()], 0)
m = np.clip(m / (np.percentile(m, 99.5) if (m > .5 * m.max()).mean() > .01 else np.percentile(m[m > .5 * m.max()], 50)), 0, 1)      # small water: middle value of the lit pixels
if not KEY.startswith("e2_"):                               # water in the shade of decks and walls keeps its colour instead of going black: a share of the sunlit water of e2 (the picture Aras picked)
    s, k = f("sun")[..., 1], m[..., 0] > .99
    s0 = np.percentile(s[k], 70)
    lit = np.median(a[..., :3][k & (s > .8 * s0)], 0)
    q = 1 - np.clip(s / (.5 * s0), 0, 1)
    a[..., :3] += SHADE * (lit * q[..., None])
    print("shade: %.1f %% of the water has less than half of the sun" % (100 * (q[k] > 0).mean()))
a[..., :3] = np.maximum(a[..., :3] - VEIL * MIR * np.minimum(EVEN, mi), 0)
k = wet > .9
mid = np.median(a[..., :3][k], 0) if k.any() else np.ones(3)
LEVEL = json.loads(os.environ.get("BGA_LEVEL", "null"))      # the one water colour of all blocks (middle value of the light, red green blue): every block is brought to it, its ripples and stones stay
if LEVEL:
    g = np.clip(np.array(LEVEL) / np.maximum(mid, 1e-6), .4, 2.5)
    a[..., :3] *= 1 + (g - 1) * wet[..., None] * (.4 + .6 * DEEP)
    print("one water colour: this block x %s" % g.round(2).tolist())
print("water, middle of the light:", mid.round(5).tolist())
c = m[..., 0]
for g in (np.maximum, np.minimum):                          # 5 x 5 pixels, plain numpy: the small PIL inside Blender has no filters
    for x in (0, 1):
        e = np.pad(c, [(2, 2) if x == i else (0, 0) for i in (0, 1)], mode="edge")
        c = g.reduce([np.take(e, range(j, j + c.shape[x]), x) for j in range(5)])
m = np.maximum(m, c[..., None])        # moss and leaves on the new stones left small holes in the mask
L = os.path.join(T.OUT, KEY + "_final.npy")
if MODE.endswith(("full", "small", "tiny", "check")):
    b = land
    if os.environ.get("BGA_LAND") == "final":               # the land of the finished block picture instead
        b = np.load(L).astype(np.float64)
    a = b * (1 - m) + a * m
A = os.path.join(W, "%s_%s_ao.npy" % (KEY, MODE))
if os.path.isfile(A):                                       # deeper corners on the land; the water keeps its own light
    import bergama_tone_effects_v1 as FX
    q = np.load(A).astype(np.float64)
    q = q[..., None] if q.ndim == 2 else q[..., :1]
    e = np.pad(q[..., 0], 1, mode="edge")                   # the pass has no noise filter: 3 x 3 pixels
    q = sum(e[i:i + q.shape[0], j:j + q.shape[1]] for i in range(3) for j in range(3)) / 9
    c = FX.corners(np.ones_like(a[..., :3]), q, .55)
    a[..., :3] *= c * (1 - m) + m
    print("corners: darkest 1 %% of the land x %.2f" % np.percentile(c[..., 0][m[..., 0] < .01], 1))
al = np.clip(a[..., 3:], 0, 1)
raw = a[..., :3] + (1 - al) * B["light"]["white"] * 1.2
U.LE = 0.9
p = U.picture(raw * 1.2, B["light"]["ev"], B["look"]["wb"] + B["white"], B["grade"], 1920, 0.0, 0.0)
bg = p[:12, :12].mean((0, 1)) if MODE.split("-")[1] in ("full", "small", "tiny", "check") else np.array([.93] * 3)
w = np.clip(((p - bg).min(2) * 255 + 14) / 12, 0, 1)
w = (w * w * (3 - 2 * w))[..., None] * (1 - al if MODE.split("-")[1] not in ("full", "small", "tiny", "check") else 1)
p = np.where(w > 0.999, 1.0, np.clip(p + (1 - bg) * w, 0, 1))
o = os.path.join(W, "%s_%s%s.png" % (KEY, MODE, os.environ.get("BGA_TRIAL", "")))      # BGA_TRIAL: a name of its own, the finished picture stays
Image.fromarray((p * 255 + 0.5).astype(np.uint8)).save(o)
k = m[..., 0] > .99
q = p[k]
print(MODE, "mirror", MIR, "light in the water", GAIN, "water mean", q.mean(0).round(3).tolist(), "darkest / lightest 5 %", np.percentile(q.mean(1), [5, 95]).round(3).tolist(),
      "light shares sun %.4f sky %.4f mirror %.4f" % tuple(f(n)[..., :3][k].mean() for n in ("sun", "sky", "mirror")))
