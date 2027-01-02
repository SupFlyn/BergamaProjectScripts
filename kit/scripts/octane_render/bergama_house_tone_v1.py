# -*- coding: utf-8 -*-
"""Bergama: light groups of a building picture -> the picture.  v1, 26 Dec 2026.  Plain Python.
Run    python bergama_house_tone_v1.py <view> <mode> [group=factor ...] [bright=0.30]
Each lamp group was rendered alone in white: here it gets its strength and colour, then the sum goes through the same film curve as corner and blocks.  bright = middle brightness (log mean) the picture is exposed to.
Writes output/bergama_octane/house/<view>_<mode>.png, and <view>_<mode>_beside.jpg = Octane above, Unreal test of the same camera below."""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bergama_unreal_tone_v1 as U
import bergama_block_tone_v1 as T
D, N = os.path.join(T.ROOT, "output", "bergama_octane", "house"), os.path.join(T.ROOT, "output", "bergama_ue5", "nil")
VIEW, MODE = sys.argv[1:3]
SET = {  # group -> (share of the picture's light, colour in kelvin or linear colour); shares are of the mean light of the whole picture
    "begum_hall": {"ref": os.path.join(N, "la1_58", "begum_glass_I1.png"), "wb": 3500.0, "bright": 0.27,
                   "groups": {"lamps": (0.65, 3000.0), "pools": (0.45, 2900.0), "wall": (0.10, 3000.0), "rooms": (0.10, 3000.0), "outside": (0.012, 2900.0), "sky": (0.04, (0.85, 0.95, 1.05)), "seen": (0.07, (1.0, 1.0, 1.0)), "glow": (0.05, 2800.0)}},
    "hub_hall": {"ref": os.path.join(N, "n3_r13_58", "hub_I6.png"), "wb": 5900.0, "bright": 0.20,
                 "groups": {"sun": (0.30, 4300.0), "sky": (0.14, (1.0, 1.0, 1.0)), "fill": (0.50, 5000.0), "seen": (0.03, (1.0, 1.0, 1.0)), "rooms": (0.004, 4200.0)}},
    "hub_title": {"ref": "", "wb": 6000.0, "bright": 0.22, "groups": {"sun": (0.50, 4600.0), "sky": (0.36, (1.0, 1.0, 1.0)), "seen": (0.20, (1.0, 1.0, 1.0)), "rooms": (0.012, 3000.0)}},
    "begum_title": {"ref": "", "wb": 6000.0, "bright": 0.22, "groups": {"sun": (0.50, 4600.0), "sky": (0.36, (1.0, 1.0, 1.0)), "seen": (0.20, (1.0, 1.0, 1.0)), "rooms": (0.012, 3000.0), "lamps": (0.01, 2800.0), "glow": (0.004, 2800.0)}},
    "n6_cafe": {"ref": os.path.join(N, "n8_r4_58", "n6v122_I8.png"), "wb": 5900.0, "bright": 0.20, "groups": {"sun": (0.5, 4600.0), "sky": (0.4, (1.0, 1.0, 1.0)), "seen": (0.2, (1.0, 1.0, 1.0)), "rooms": (0.0, 3500.0)}},
    "n6_cafe_lib": {"ref": "", "sky_deep": (1.7, 1.3, 0.85), "wb": 5900.0, "bright": 0.31, "contrast": 1.06, "leaf": 0.76, "groups": {"sun": (0.54, 4600.0), "sky": (0.38, (1.25, 1.0, 0.92)), "fill": (0.296, 5000.0), "seen": (0.336, (1.0, 1.0, 1.0))}},      # light of version 2, lamps off by day (Aras 28 Dec)
    "n6_library_lib": {"ref": "", "sky_deep": (1.7, 1.3, 0.85), "wb": 5900.0, "bright": 0.31, "contrast": 1.06, "leaf": 0.76, "groups": {"sun": (0.54, 4600.0), "sky": (0.38, (1.25, 1.0, 0.92)), "fill": (0.296, 5000.0), "seen": (0.336, (1.0, 1.0, 1.0))}},      # all as in the cafe: one building, one hour
    "n6_yard": {"ref": "", "wb": 6000.0, "bright": 0.24, "groups": {"sun": (0.52, 5000.0), "sky": (0.34, (1.0, 1.0, 1.0)), "seen": (0.20, (1.0, 1.0, 1.0)), "rooms": (0.012, 3200.0)}},
    "n6_title": {"ref": "", "wb": 6000.0, "bright": 0.22, "groups": {"sun": (0.50, 4600.0), "sky": (0.36, (1.0, 1.0, 1.0)), "seen": (0.20, (1.0, 1.0, 1.0)), "rooms": (0.012, 3000.0)}},
}
SET["river_section"] = SET["river_section_near"] = {"ref": "", "wb": 6000.0, "bright": 0.24, "groups": {"sun": (0.55, 5000.0), "sky": (0.40, (1.0, 1.0, 1.0)), "seen": (0.05, (1.0, 1.0, 1.0))}}
SET["river_test"] = SET["river_test_near"] = {"ref": "", "wb": 6000.0, "bright": 0.24, "groups": {"sun": (0.50, 5000.0), "sky": (0.28, (1.0, 1.0, 1.0)), "seen": (0.36, (1.0, 1.0, 1.0))}}      # river water test, look and mode in one word: all_test
SET["river_winter"] = dict(SET["river_test"], bright=0.17)      # more dark water in the picture, else the steps turn white
SET["river_evening"] = SET["river_evening_high"] = {"ref": "", "dusk": 0.55, "shore": .48, "wb": 5400.0, "bright": 0.15, "groups": {"sun": (0.45, 3800.0), "sky": (0.20, (0.95, 1.0, 1.08)), "seen": (0.60, (1.0, 1.0, 1.0))}}
SET["river_evening_high"] = dict(SET["river_evening"], shore=.42)
for _q in ("begum_lounge","begum_cafe","hub_hall_lib","hub_read","hub_cafe"): SET[_q] = dict(SET["n6_cafe_lib"])
SET["begum_rest"] = {"ref": "", "wb": 3900.0, "bright": 0.24, "contrast": 1.06, "leaf": 0.76, "groups": {"lamps": (0.50, 2900.0), "fill": (0.28, 3100.0), "sky": (0.08, (0.85, 0.95, 1.05)), "seen": (0.14, (1.0, 1.0, 1.0))}}
for n in range(1, 7):
    SET["node_N%d" % n] = dict(SET["river_section"])
SET.setdefault(VIEW, dict(SET["n6_yard"]))                  # outdoor places without values of their own
for _q in ("hub_lounge","begum_carpet","begum_dining","hub13_terrace","hub13_yoga","hub13_cafe","hub13_tables","hub13_computers","n6_lab_lib","hub13_hall","hub13_exhibition","hub13_reading","hub13_youth","hub13_yoga_close","hub13_cafe_close","hub13_tables_close","hub13_computers_close","begum_cafe_close","begum_dining_close"): SET[_q] = dict(SET["n6_cafe_lib"])
for _q in ("cafe_evening_n6","hub_read_evening","hub13_reading_evening"): SET[_q] = dict(SET["begum_rest"])
if os.path.isfile(os.path.join(os.path.dirname(os.path.abspath(__file__)), "outdoor_places_v1.json")):
    import json
    _v = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "outdoor_places_v1.json")))
    if VIEW == "n6_yard" or VIEW in _v:
        SET[VIEW] = dict(SET[VIEW], sky_want=_v.get(VIEW, {}).get("sky_want", 1.6), corners=.55, grade=True, bright=.28)      # Aras 29 Dec: "Apply these to all renders ... ambient occlusion ... color grade"
SET = SET[VIEW]
import bergama_tone_effects_v1 as FX
Y = np.array([0.2126, 0.7152, 0.0722])


def kelvin(K):
    u = (0.860117757 + 1.54118254e-4 * K + 1.28641212e-7 * K * K) / (1 + 8.42420235e-4 * K + 7.08145163e-7 * K * K)
    v = (0.317398726 + 4.22806245e-5 * K + 4.20481691e-8 * K * K) / (1 - 2.89741816e-5 * K + 1.61456053e-7 * K * K)
    x, y = 3 * u / (2 * u - 8 * v + 4), 2 * v / (2 * u - 8 * v + 4)
    return np.clip(np.array([[3.2404542, -1.5371385, -0.4985314], [-0.9692660, 1.8760108, 0.0415560], [0.0556434, -0.2040259, 1.0572252]]) @ np.array([x / y, 1.0, (1 - x - y) / y]), 0, None)


opt = dict(a.split("=") for a in sys.argv[3:])
_f = lambda g: os.path.join(D, "%s_%s_%s.npy" % (VIEW, MODE, g))
if os.path.isfile(_f("air")) and os.path.getmtime(_f("air")) > os.path.getmtime(_f("sky")):      # rays in the air (bergama_octane_effects_v1.py), rendered last; an older file belongs to another run
    _l = "sun" if "sun" in SET["groups"] else "lamps"
    SET = dict(SET, groups=dict(SET["groups"], air=(0.02 if _l == "sun" else 0.03, SET["groups"][_l][1])))
s = cover = ref = seen_ = None
for g, (share, col) in sorted(SET["groups"].items(), key=lambda q: q[0] == "seen"):      # the visible sky last
    f = os.path.join(D, "%s_%s_%s.npy" % (VIEW, MODE, g))
    if not os.path.isfile(f):
        print("FLAG light group %s missing" % g)
        continue
    a = np.load(f).astype(np.float64)
    if a[..., 3].min() < .5:                                 # transparent around the block: it gets the mean light, so that it does not count in brightness and edges
        cover = a[..., 3:] if cover is None else np.maximum(cover, a[..., 3:])
        a[..., :3] = np.where(a[..., 3:] > .02, a[..., :3] / np.maximum(a[..., 3:], .02), a[..., :3][a[..., 3] > .98].mean(0))
    a = a[..., :3]
    m = float((a @ Y).mean())
    if "like" in opt:                                       # light and exposure of another picture of the same view, so several waters can be compared
        b = np.load(os.path.join(D, "%s_%s_%s.npy" % (VIEW, opt["like"], g)))[..., :3].astype(np.float64)
        m = float((b @ Y).mean())
    c = np.array(kelvin(col) if np.isscalar(col) else col, float)
    if g == "seen" and "sky_deep" in SET:                   # the sky one sees: more difference between blue and cloud, deeper blue (Aras 28 Dec: "sky is indistungishable still")
        k, sat, dim = SET["sky_deep"]
        l = np.maximum(a @ Y, 1e-9)
        w = np.clip(l / l.max() * 25, 0, 1)                  # only where the sky itself is seen, not its weak light on things
        ref_ = np.percentile(l[w > .9], 85) if (w > .9).any() else l.max()
        new = np.maximum(l[..., None] + (a - l[..., None]) * sat, 0) * ((l / ref_) ** (k - 1) * dim)[..., None]
        a = a * (1 - w[..., None]) + new * w[..., None]
    share *= float(opt.get(g, 1))
    if g == "air" and m < 1e-8:                              # no rays at all, only rounding noise: scaled up it tears the edge of the picture
        print("FLAG light group air is empty, left out"); continue
    print("group %-8s mean light %.5g, share %.3f, colour %s" % (g, m, share, (c / (c @ Y)).round(2).tolist()))
    if m > 0:
        a = a / m * share * (c / (c @ Y))
        if g == "seen" and SET.get("sky_want") and s is not None:      # equally bright sky in every view, however much of it is in the picture
            l = a @ Y
            sky_ = l > .04 * np.percentile(l, 99.5)
            if .002 < sky_.mean() < .98:
                k = FX.sky(a, float(opt.get("sky_want", SET["sky_want"])), float(np.median((s @ Y)[~sky_])), sky_)
                a = a * k; print("visible sky x %.2f" % k)
                seen_ = a
        s = a if s is None else s + a
        if "like" in opt:
            b = b / m * share * (c / (c @ Y))
            ref = b if ref is None else ref + b
if seen_ is not None and ref is None:
    s, k = FX.rim(s, seen_); print("light line at the edge of the sky taken away on %.2f %% of the picture" % (100 * k))
f = os.path.join(D, "%s_%s_ao.npy" % (VIEW, MODE))
if float(opt.get("corners", SET.get("corners", 0))) and os.path.isfile(f):
    ao = np.array(Image.fromarray(np.load(f).astype(np.float32)).resize((s.shape[1], s.shape[0]))) if np.load(f).shape != s.shape[:2] else np.load(f)
    ao = (ao + np.roll(ao, 1, 0) + np.roll(ao, -1, 0) + np.roll(ao, 1, 1) + np.roll(ao, -1, 1)) / 5      # the pass comes without noise filter
    s = FX.corners(s, ao, float(opt.get("corners", SET["corners"]))); print("corner darkening, mean of the pass %.3f" % ao.mean())
if SET.get("dusk"):                                          # leaves against a low sun: olive brown and darker, not mint green
    k = np.clip((s[..., 1] / np.maximum(np.maximum(s[..., 0], s[..., 2]), 1e-9) - 1.05) / .2, 0, 1)
    low = np.clip((np.arange(len(s))[:, None] / len(s) - SET["shore"]) / .02, 0, 1)      # below the shore only mirrored leaves: half as much and soft, else ragged streaks
    k = k * (1 - low) + low * .5 * np.clip((s[..., 1] / np.maximum(np.maximum(s[..., 0], s[..., 2]), 1e-9) - 1.0) / .6, 0, 1)
    l0 = s @ np.array([.21, .72, .07])
    s[..., 0] += k * np.maximum(.92 * s[..., 1] - s[..., 0], 0)
    s[..., 2] -= k * np.maximum(s[..., 2] - .5 * s[..., 1], 0)
    s = s * (1 - k * (1 - SET["dusk"] * l0 / np.maximum(s @ np.array([.21, .72, .07]), 1e-9)))[..., None]
if SET.get("leaf"):                                          # leaves and grass: red at least this share of green, as real leaves have it; the plant models throw a poison green
    k = np.clip((s[..., 1] - s[..., 2]) / np.maximum(.3 * s[..., 1], 1e-9), 0, 1)
    s[..., 0] += k * np.maximum(SET["leaf"] * s[..., 1] - s[..., 0], 0)
    s[..., 2] += k * np.maximum(.36 * s[..., 1] - s[..., 2], 0) * (s[..., 0] < 1.08 * s[..., 1])      # sunlit lawn was a harsh yellow-green
    q = s[..., 0] / np.maximum(s[..., 1], 1e-9)              # pale wood under trees turns olive: back to the warm tone the same wood has inside the room; lawn and leaves lie below 1.08
    k = np.clip((q - 1.08) / .10, 0, 1) * np.clip((s[..., 1] - s[..., 2]) / np.maximum(.3 * s[..., 1], 1e-9), 0, 1)
    a = np.sqrt(np.maximum(1.55 / np.maximum(q, 1e-9), 1)) ** k
    s = s * np.stack([a, 1 / a, np.where(s[..., 2] < .46 * s[..., 1], (.46 * s[..., 1] / np.maximum(s[..., 2], 1e-9)) ** (.6 * k), 1)], -1)
if os.path.isfile(_f("mask")) and float(opt.get("pink", 1)) > 0:      # walls and wood from pink towards neutral warm; people, food and the outside keep their colour
    k, k2 = (np.asarray(Image.fromarray(((np.load(_f("mask")) == q) * 255).astype(np.uint8)).resize((s.shape[1], s.shape[0]), Image.BILINEAR), float)[..., None] / 255 * float(opt.get("pink", 1)) for q in (1, 2))
    c = s * kelvin(6500.0) / kelvin(SET["wb"])               # as the eye sees it after the white balance
    r, g, b = (np.maximum(c[..., i], 1e-9) for i in range(3))
    k = k + .8 * k2 * np.clip((3.5 - r / b) / 1.5, 0, 1)[..., None]      # white and grey clothes, cups, napkins go along, else they turn pink beside the neutral walls; skin and coloured clothes stay
    up = np.maximum((1 + .12 * np.log(np.clip(r / b, 1, 8))) * np.sqrt(r * b) / g, 1) ** .9
    n = s * np.stack([np.ones_like(up), up, np.ones_like(up)], -1)
    n *= ((s @ Y) / np.maximum(n @ Y, 1e-9))[..., None]      # same brightness
    s = s * (1 - k) + n * k
    print("pink taken out on %.0f %% of the picture, green up by %.2f in the middle" % (100 * k.mean(), np.median(up[k[..., 0] > .5]) if (k > .5).any() else 1))
L = np.exp(np.log(np.maximum((s if ref is None else ref) @ Y, 1e-6)).mean())
s *= float(opt.get("bright", SET["bright"])) / L
h, w = s.shape[:2]
p = U.picture(s, 6.2, SET["wb"], (0.90, float(opt.get("contrast", SET.get("contrast", 1.05))), 1.0, 1.0, 1.0), 1600, 0.3, float(opt.get("vignette", SET.get("vignette", 0.2))))
if int(opt.get("grade", SET.get("grade", 0))):
    p = FX.grade(np.clip(p, 0, 1))
im = Image.fromarray((np.clip(p, 0, 1) * 255 + 0.5).astype(np.uint8))
if cover is not None:
    im.putalpha(Image.fromarray((np.clip(cover[..., 0], 0, 1) * 255 + .5).astype(np.uint8)))
out = os.path.join(D, "%s_%s" % (VIEW, MODE))
im.save(out + ".png")
print("picture %d x %d, mean %s, burnt out %.2f %%, black %.2f %%" % (w, h, p.mean((0, 1)).round(3).tolist(), 100 * (p.min(-1) > .99).mean(), 100 * (p.max(-1) < .02).mean()))
if os.path.isfile(SET["ref"]):
    r = Image.open(SET["ref"]).convert("RGB")
    r = r.resize((w, round(r.height * w / r.width)), Image.LANCZOS)
    b = Image.new("RGB", (w, h + r.height + 12), "white")
    b.paste(im, (0, 0)); b.paste(r, (0, h + 12))
    b.save(out + "_beside.jpg", quality=92)
