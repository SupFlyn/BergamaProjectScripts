"""bergama_watercolour_trees_v1.py: the six tree species of the project painted as watercolour for sections.

from bergama_watercolour_trees_v1 import tree;  colour, cover = tree("plane", height_m, width_m, far=0, seed=1, px=0.0125)
Drawn from nothing but the numbers below, no photo. How each species looks:
  plane       Platanus orientalis: wide dome, massive twisting limbs, bark flaking brown and whitish, bright green (treesandshrubsonline.org)
  ash         Fraxinus angustifolia: broad oval crown, fine airy leaves, shiny dark green, furrowed brown bark (dendro.cnre.vt.edu)
  willow      Salix alba: limbs rising steeply, hanging at the ends, silky grey-green leaves (treesandshrubsonline.org)
  tamarisk    Tamarix: many stems, low and round, drooping red-brown twigs, grey-green feathery leaves, some pink flowers (dendro.cnre.vt.edu, rhs.org.uk)
  olive       Olea europaea: gnarled short trunk, rounded crown, grey-green and silver (plants.ces.ncsu.edu)
  stone_pine  Pinus pinea: bare trunk, flat umbrella of dark green needles
Works when `python bergama_watercolour_trees_v1.py out.png` writes a sheet with the six species."""
import sys
import numpy as np
import cv2

# stem = where the crown starts (share of the height), bole = trunk width (share of the height), stems, limbs, bend = how crooked, puff = size of a leaf cloud (share of the width),
# n = clouds, dab = one brush mark: length, width in m, its fall in degrees from level, marks per m2; tones = light wash to dark; shape = crown outline (x -1 to 1, y 0 to 1 in the crown): low and high edge
KIND = {
    "plane": dict(stem=0.20, bole=0.060, stems=1, limbs=6, bend=0.12, puff=0.125, n=46, dab=(0.30, 0.19, 20, 5), bark=((214, 203, 184), (150, 134, 114)),
                  tones=((190, 204, 142), (150, 175, 104), (106, 138, 82), (78, 108, 74)), low=lambda x: 0.05 + 0.16 * x ** 2, high=lambda x: (1 - np.abs(x) ** 2.6) ** 0.55),
    "ash": dict(stem=0.24, bole=0.036, stems=1, limbs=7, bend=0.07, puff=0.092, n=52, dab=(0.20, 0.09, 35, 14), bark=((166, 152, 134), (112, 98, 84)),
                tones=((170, 190, 134), (122, 152, 96), (82, 116, 76), (58, 88, 66)), low=lambda x: 0.03 + 0.45 * np.abs(x) ** 2.2, high=lambda x: 0.97 * (1 - np.abs(x) ** 2.0) ** 0.62),
    "willow": dict(stem=0.16, bole=0.052, stems=2, limbs=7, bend=0.10, puff=0.105, n=40, dab=(0.62, 0.07, 72, 10), bark=((160, 150, 134), (108, 98, 86)),
                   tones=((200, 211, 184), (164, 182, 150), (124, 148, 122), (94, 120, 104)), low=lambda x: 0.10 - 0.06 * np.abs(x), high=lambda x: 0.95 * (1 - np.abs(x) ** 2.4) ** 0.6),
    "tamarisk": dict(stem=0.05, bole=0.030, stems=6, limbs=2, bend=0.13, puff=0.10, n=30, dab=(0.42, 0.045, 48, 26), bark=((158, 112, 94), (116, 80, 70)),
                     tones=((198, 206, 178), (164, 179, 150), (130, 148, 126), (104, 124, 110)), low=lambda x: 0.10 + 0.10 * np.abs(x), high=lambda x: 0.92 * (1 - np.abs(x) ** 2.2) ** 0.6, pink=(214, 160, 164)),
    "olive": dict(stem=0.27, bole=0.125, stems=2, limbs=5, bend=0.24, puff=0.105, n=38, dab=(0.17, 0.07, 25, 20), bark=((160, 150, 136), (106, 97, 88)),
                  tones=((196, 204, 182), (156, 168, 142), (116, 130, 110), (86, 101, 88)), low=lambda x: 0.05 + 0.30 * np.abs(x) ** 1.8, high=lambda x: 0.95 * (1 - np.abs(x) ** 2.6) ** 0.6),
    "stone_pine": dict(stem=0.60, bole=0.036, stems=1, limbs=8, bend=0.05, puff=0.115, n=38, dab=(0.24, 0.05, -50, 16), bark=((188, 146, 116), (134, 98, 80)),
                       tones=((150, 172, 118), (104, 134, 86), (70, 102, 70), (50, 78, 60)), low=lambda x: 0.12 + 0.30 * np.abs(x) ** 1.6, high=lambda x: 0.55 + 0.42 * (1 - np.abs(x) ** 2.4) ** 0.6),
}


def noise(shape, k, rng):
    """soft noise, -1 to 1, with spots of about k picture points"""
    k = max(2, int(k))
    q = rng.normal(0, 1, (shape[0] // k + 4, shape[1] // k + 4)).astype(np.float32)
    q = cv2.resize(q, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)[k:k + shape[0], k:k + shape[1]]
    return np.clip(q / 1.6, -1, 1)


def tree(kind, height, width, far=0, seed=1, px=0.0125):
    """far = distance behind the cut in m, 0 = near and clear. Gives colour (h, w, 3) and cover (h, w); the foot of the trunk is the middle of the last row"""
    K, rng = KIND[kind], np.random.default_rng(seed)
    pad = 0.09 * width + 0.9
    size = int((height + 1.2) / px), int((width + 2 * pad) / px)
    P = lambda x, z: (int(size[1] / 2 + x / px), int(size[0] - z / px))
    zero = lambda: np.zeros(size, np.float32)
    blur = lambda q, m: cv2.GaussianBlur(q, (0, 0), max(0.5, m / px))
    base, tall, half = K["stem"] * height, (1 - K["stem"]) * height, width / 2
    # ---- where the leaf clouds sit: spread over the crown, more of them along its edge
    C, r = [], K["puff"] * width
    skew = rng.uniform(-0.10, 0.10)
    for _ in range(4000):
        x, y = rng.uniform(-0.93, 0.93), rng.uniform(0, 1)
        lo, hi = K["low"](x), K["high"](np.clip(x + skew * (1 - x * x), -1, 1))
        if not lo + 0.4 * r / tall < y < hi - 0.7 * r / tall:
            continue
        p = np.array([x * half, base + y * tall])
        if all(np.hypot(*((p - c[0]) / (1, 0.8))) > 0.78 * r for c in C):
            C.append((p, r * rng.uniform(0.72, 1.18)))
        if len(C) >= K["n"]:
            break
    # ---- trunk and limbs: every limb runs to a cloud, thinner on the way
    wood, lit = zero(), zero()

    def limb(a, b, w0, w1, rise):
        """a curved limb from a to b"""
        a, b = np.array(a, float), np.array(b, float)
        mid = a * 0.5 + b * 0.5 + np.array([(b[0] - a[0]) * -0.18 * rise, abs(b[0] - a[0]) * 0.22 * rise]) + rng.normal(0, K["bend"], 2) * np.hypot(*(b - a)) * 0.6
        t = np.linspace(0, 1, 40)[:, None]
        q = (1 - t) ** 2 * a + 2 * t * (1 - t) * mid + t ** 2 * b
        q[:, 0] += np.interp(t[:, 0], np.linspace(0, 1, 7), np.r_[0, rng.normal(0, K["bend"] * w0 * 2.0, 5), 0])
        for i in range(39):
            w = w0 + (w1 - w0) * (i / 39) ** 0.8
            cv2.line(wood, P(*q[i]), P(*q[i + 1]), 1, max(1, int(w / px)), cv2.LINE_AA)
            cv2.line(lit, P(q[i][0] - 0.2 * w, q[i][1]), P(q[i + 1][0] - 0.2 * w, q[i + 1][1]), 1, max(1, int(0.42 * w / px)), cv2.LINE_AA)
        return q
    bole = K["bole"] * height
    ends = sorted((c[0] for c in C), key=lambda c: c[0])
    for s in range(K["stems"]):
        off = (s - (K["stems"] - 1) / 2) / max(1, K["stems"])
        many = K["stems"] > 3
        top = (off * width * (0.62 if many else 0.24) + rng.normal(0, 0.02) * width, base + (0.45 if many else 0.10) * tall)
        w = bole / K["stems"] ** 0.55
        stem = limb((off * bole * (5 if many else 0.7), -0.2), top, w * 1.12, w * 0.72, 0)
        if not many:                                                # the foot widens into the ground
            f = np.array([P(off * bole * 0.7 - w * 0.95, -0.1), P(off * bole * 0.7 - w * 0.42, 0.10 * height * 0.6), P(off * bole * 0.7 + w * 0.42, 0.10 * height * 0.6), P(off * bole * 0.7 + w * 0.95, -0.1)])
            cv2.fillPoly(wood, [f], 1, cv2.LINE_AA)
        mine = [c for i, c in enumerate(ends) if i * K["stems"] // len(ends) == s]
        for j in range(K["limbs"]):
            part = mine[j * len(mine) // K["limbs"]:(j + 1) * len(mine) // K["limbs"]]
            if not part:
                continue
            goal = max(part, key=lambda c: c[1] + abs(c[0]) * 0.8)
            a = stem[int(39 * rng.uniform(0.80, 1.0))]
            q = limb(a, goal, w * 0.50, w * 0.10, 1 if kind != "stone_pine" else -0.4)
            for c in part:
                if c is not goal and rng.random() < 0.75:
                    limb(q[int(rng.uniform(12, 30))], c, w * 0.17, w * 0.05, 0.6)
    # ---- brush masks
    y, x = np.mgrid[0:size[0], 0:size[1]].astype(np.float32)
    loose = 1.0 if not far else 1.4
    wob = [noise(size, 0.55 / px, rng), noise(size, 0.55 / px, rng), noise(size, 0.15 / px, rng), noise(size, 0.15 / px, rng)]
    hand = lambda q, k=1.0: cv2.remap(q, x + (wob[0] * 0.20 + wob[2] * 0.07) * k / px, y + (wob[1] * 0.20 + wob[3] * 0.07) * k / px, cv2.INTER_LINEAR)
    ln, wd, fall, many = K["dab"]

    def clouds(k, dx, dz, keep=1.0, marks=1.0):
        """the clouds, k times their size and moved, with loose brush marks round their edge"""
        q = zero()
        for i, (c, r_) in enumerate(C):
            if keep < 1 and (i * 0.618) % 1 > keep:
                continue
            o = c + np.array([dx, dz]) * r_
            flat = 0.62 if kind == "stone_pine" else 0.80
            for _ in range(3):
                e = o + rng.normal(0, 0.22, 2) * r_ * k
                cv2.ellipse(q, P(*e), (max(1, int(0.80 * r_ * k / px)), max(1, int(0.80 * r_ * k * flat / px))), rng.uniform(-25, 25), 0, 360, 1, -1, cv2.LINE_AA)
            for _ in range(int(many * marks * np.pi * (r_ * k) ** 2)):
                t = rng.uniform(0, 2 * np.pi)
                v = np.array([np.cos(t), np.sin(t) * flat])
                e = o + v * r_ * k * rng.uniform(0.75, 1.28)
                a = fall * (1 if v[0] > 0 else -1) + rng.normal(0, 16) if kind != "stone_pine" else rng.uniform(-90, 90)
                l_ = ln * rng.uniform(0.6, 1.3) * loose
                if kind == "willow" and v[1] < 0.1:                  # the ends of the willow hang
                    l_, a = l_ * 1.7, (84 + rng.normal(0, 5)) * (1 if v[0] > 0 else -1)
                cv2.ellipse(q, P(*e), (max(1, int(l_ / 2 / px)), max(1, int(wd * loose / 2 / px))), a, 0, 360, 1, -1, cv2.LINE_AA)
        return q
    grain, cloudy = noise(size, 0.05 / px, rng), noise(size, 0.9 / px, rng)

    def wash(mask, k=1.0):
        """one wash of paint: soft edge, a darker rim where it dried, uneven inside"""
        m = np.clip((blur(hand(mask, k), 0.022 * loose) - 0.5) * (2.6 if not far else 1.7) + 0.5, 0, 1)
        rim = np.clip(m - blur(m, 0.08), 0, 1)
        return np.clip(m * (0.70 + 0.24 * cloudy + 0.06 * grain) + 0.5 * rim, 0, 1)[..., None]
    out = np.ones(size + (3,), np.float32)
    warm, cool = noise(size, 1.7 / px, rng), noise(size, 1.2 / px, rng)
    hue = np.stack([1 + 0.06 * warm, 1 + 0.015 * cool, 1 - 0.08 * warm], -1)
    pale = 0.20 if not far else np.interp(far, [12, 40, 80, 160], [0.42, 0.58, 0.73, 0.86])      # the near ones soft too: the building comes first
    mist = np.array((226, 233, 236), np.float32) / 255

    def tone(c):
        c = np.clip(np.array(c, np.float32) / 255 * hue, 0, 1)
        c = c * 0.84 + c.mean(2, keepdims=True) * 0.16              # calm greens
        return c * (1 - pale) + mist * pale

    def lay(w, c, k):
        out[:] = out * (1 - w * k * (1 - tone(c)))
    lay(wash(clouds(1.0, 0, 0)), K["tones"][0], 1.0)
    w_ = np.clip(blur(hand(wood, 0.12), 0.008), 0, 1)[..., None]
    out[:] = out * (1 - w_) + w_ * (out * 0.25 + 0.75 * tone(K["bark"][1])) * (1 + 0.10 * grain[..., None])
    l_ = np.clip(blur(hand(lit, 0.12), 0.01), 0, 1)[..., None] * w_ * np.clip(0.75 + 0.5 * noise(size, 0.28 / px, rng), 0, 1)[..., None]
    out[:] = out * (1 - l_) + l_ * tone(K["bark"][0])
    lay(wash(clouds(0.80, 0.16, -0.20, 0.88, 0.8)), K["tones"][1], 0.80)
    if not far or far < 45:
        lay(wash(clouds(0.56, 0.30, -0.42, 0.72, 0.8)), K["tones"][2], 0.62)
    if not far:
        lay(wash(clouds(0.34, 0.36, -0.55, 0.45, 0.8)), K["tones"][3], 0.42)
    if "pink" in K:                                                 # the flowers of the tamarisk, thin plumes at the ends
        q = zero()
        for c, r_ in C:
            for _ in range(int(12 * r_ / 0.5)):
                t = rng.uniform(0.1, np.pi - 0.1)
                e = c + np.array([np.cos(t), np.sin(t) * 0.8]) * r_ * rng.uniform(0.7, 1.35)
                cv2.ellipse(q, P(*e), (max(1, int(0.17 / px)), max(1, int(0.03 / px))), (-50 if np.cos(t) > 0 else 50) + rng.normal(0, 15), 0, 360, 1, -1, cv2.LINE_AA)
        lay(np.clip(blur(q, 0.012), 0, 1)[..., None], K["pink"], 0.75)
    al = np.clip((1 - out.min(2)) * 5, 0, 0.90)                   # as paint on paper: what stands behind shows through the light washes
    al = np.maximum(al, w_[..., 0] * 0.97 * (1 - 0.6 * pale))
    c = np.where(al[..., None] > 0.004, 1 - (1 - out) / np.maximum(al, 0.004)[..., None], 1)
    foot = np.clip((size[0] - np.arange(size[0])) * px / (0.25 if not far else 1.5), 0, 1)[:, None].astype(np.float32)
    return np.clip(c, 0, 1) * 255, al * foot


if __name__ == "__main__":
    im, x = np.full((840, 3900, 3), 255, np.float32), 30
    for i, (k, h, w) in enumerate((("plane", 14.8, 15.6), ("ash", 10.6, 9.3), ("willow", 9.4, 9.2), ("tamarisk", 4.4, 7.4), ("olive", 5.0, 7.0), ("stone_pine", 13.8, 8.7))):
        c, a = tree(k, h, w, 0, i + 1, 0.0208)
        q = im[830 - a.shape[0]:830, x:x + a.shape[1]]
        q[:] = q * (1 - a[..., None]) + c * a[..., None]
        x += a.shape[1] - 10
    cv2.imwrite(sys.argv[1], im[:, :x + 30, ::-1].clip(0, 255).astype(np.uint8))
