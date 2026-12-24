"""bergama_surface_textures_v1.py: the one texture set of all drawings (sections and material plans).

python bergama_surface_textures_v1.py [OUT_DIR]

Writes one seamless picture per surface, 8 x 8 m at 128 px per metre, from kit/Data/surface_textures_v1.json. Colours and slab
sizes there are those of the edge block renders. Default folder: Downloads/Bergama/output/surface_textures. Needs numpy, pillow.
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
SET = json.load(open(os.path.join(HERE, "..", "Data", "surface_textures_v1.json"), encoding="utf-8"))
M, PX = SET["tile_m"], SET["px_per_m"]
N = M * PX


def noise(rnd, size_m):
    """soft random spots of about this size, without a seam, mean 0, spread 1"""
    f = np.hypot(np.fft.fftfreq(N)[:, None], np.fft.rfftfreq(N)[None, :])
    a = np.fft.irfft2(np.fft.rfft2(rnd.standard_normal((N, N))) * np.exp(-(f * size_m * PX * 2) ** 2), s=(N, N))
    return a / a.std()


def slabs(rnd, a, long_m, short_m, joint_m):
    """running bond along x: one tone per slab, thin darker joints"""
    rows, cols = round(M / short_m), round(M / long_m)
    y, x = np.mgrid[0:N, 0:N] / PX
    r = (y * rows / M).astype(int) % rows
    u = x * cols / M + 0.5 * (r % 2)
    tone = rnd.standard_normal((rows, cols))[r, u.astype(int) % cols]
    dx, dy = np.abs(u - np.round(u)) * M / cols, np.abs(y * rows / M - np.round(y * rows / M)) * M / rows
    return a + 0.030 * tone, np.minimum(dx, dy) < joint_m / 2


def leaves(rnd, base, count, size_m, spread):
    """many small leaf strokes over each other, dark ones first"""
    im = Image.new("RGB", (N, N), tuple(int(v * 255) for v in base * 0.55))
    d = ImageDraw.Draw(im)
    tones = np.sort(rnd.normal(0.62, 0.05, count) + np.linspace(0, 0.42, count))
    for t in tones:
        x, y, w, k = rnd.uniform(0, N), rnd.uniform(0, N), rnd.uniform(0.5, 1) * size_m * PX, rnd.uniform(0, np.pi)
        c = np.clip(base * t + rnd.normal(0, spread, 3) * [1, 0.6, 0.5], 0, 1)
        u, v = np.array([np.cos(k), np.sin(k)]) * w, np.array([-np.sin(k), np.cos(k)]) * w * 0.35
        for ox in (0, N) if x < 60 else (0, -N) if x > N - 60 else (0,):
            for oy in (0, N) if y < 60 else (0, -N) if y > N - 60 else (0,):
                o = np.array([x + ox, y + oy])
                d.polygon([tuple(o - u), tuple(o + v), tuple(o + u), tuple(o - v)], fill=tuple(int(q * 255) for q in c))
    return np.asarray(im) / 255


def make(name, s):
    rnd = np.random.default_rng(sum(map(ord, name)))
    base = np.array([int(s["colour"][i:i + 2], 16) for i in (0, 2, 4)]) / 255
    if s.get("leaves"):
        c = leaves(rnd, base, *s["leaves"])
        c = c * (base / c.mean((0, 1))) * (1 + 0.05 * noise(rnd, 1.2))[..., None]
    else:
        a = 1 + s["spots"] * noise(rnd, 0.6) + s["grain"] * noise(rnd, 0.012) + s["grain"] * 0.6 * noise(rnd, 0.04)
        joint = None
        if s.get("slab_m"):
            a, joint = slabs(rnd, a, *s["slab_m"], s["joint_m"])
        if s.get("specks"):
            a = a - 0.22 * (noise(rnd, 0.02) > s["specks"])
        c = base * a[..., None]
        if joint is not None:
            c = np.where(joint[..., None], c * s["joint_tone"], c)
    return Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8))


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama", "output", "surface_textures")
    os.makedirs(out, exist_ok=True)
    for name, s in SET["surfaces"].items():
        make(name, s).save(os.path.join(out, name + ".png"))
    print("%d textures, %d x %d m each, in %s" % (len(SET["surfaces"]), M, M, out))


if __name__ == "__main__":
    main()
