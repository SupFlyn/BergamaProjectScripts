# -*- coding: utf-8 -*-
"""Bergama: the side-by-side test, both pictures from one scene: left = our water, right = the mesh of Pro Particles.  v1, 31 Dec 2026.  New file, runs the older scripts unchanged.
Run     blender.exe --background --python bergama_water_pair_picture_v4.py -- build|test <skin_....npz of bergama_pro_water_v1.py> [only=left|right] [current=0..1] [index=1.333] [sky=1.0] [name=B]
        index = bending of the water, set here by name, never taken from the shared file;  sky = contrast between cloud and blue in the seen and mirrored sky, 1 = the photo;  name = added to the picture's name
Then    python bergama_house_tone_v1.py river_winter pairleft_test   and   ... pairright_test like=pairleft_test
Same    stones, plants, light, sky, water material with its fine wind texture (waves of 2 to 5 cm), the wind waves of 7 cm to 1.3 m, camera, samples.  No foam in either
Ours    the bottom of the calculated mesh is pushed 3 cm into the ground, else there is a gap of air between water and stone; its free surface keeps its shape"""
import os, sys, shutil
_DP = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _DP)
_AP = sys.argv[sys.argv.index("--") + 1:]
_MESHP, _ONLYP = _AP[1], next((q[5:] for q in _AP if q[:5] == "only="), None)
sys.argv = sys.argv[:1] + ["--", "river_winter", _AP[0]]
__file__ = os.path.join(_DP, "bergama_new_plants_picture_v1.py")
_SP = open(__file__, encoding="utf-8").read()
exec(compile(_SP[:_SP.rindex("\ntry:\n    main()")], "bergama_new_plants_picture_v1.py", "exec"), globals())
import time
import bergama_water_pair_v1 as WP, bergama_pro_water_v1 as PW
from mathutils.bvhtree import BVHTree
OUT = os.path.join(os.path.dirname(OUT), "pair_test")
# own view, the stones stay where they are: only the ramp from x 10.2 to 12.6 m, where both levels match; lower down the tool's water lies too low because of our sill
EYE, AIM, UP, DOWN, LENS = (13.78, 10.33), (5.0, 10.33), 1.60, 38.0, 40
V.update(cam=(*EYE, 0.0, *AIM), lens=LENS)
GROUPS, FREE = {}, {}
places = lambda: []                                         # nobody stands in this view
_P9 = {"stones": []}
_OP = dict(q.split("=", 1) for q in _AP[2:] if "=" in q)
_INDEX, _SKY, _NAME = float(_OP.get("index", 1.333)), float(_OP.get("sky", 1)), _OP.get("name", "")
_seenP = seen_sky


def seen_sky():
    """the same sky photo; with sky= above 1 bright clouds get brighter and the blue darker, the middle of the sky stays.  Own file"""
    p = _seenP()
    if _SKY == 1:
        return p
    i = bpy.data.images.load(p); i.colorspace_settings.name = "Non-Color"
    w, h = i.size; a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); a = a.reshape(h, w, 4)
    Y = np.maximum(a[..., :3] @ np.array([.2126, .7152, .0722], np.float32), 1e-6); M = float(np.median(Y[h // 2:]))
    k = np.clip((Y / M) ** (_SKY - 1), .4, 2.5); k[:h // 2] = 1
    a[..., :3] *= k[..., None]
    n = bpy.data.images.new("seen_contrast", w, h, float_buffer=True, alpha=False, is_data=True); n.pixels.foreach_set(a.ravel())
    n.filepath_raw, n.file_format = os.path.join(WP.CACHE, "tex", "seen_sky_%.2f.exr" % _SKY), "OPEN_EXR"; n.save()
    q = np.percentile(Y[h // 2:], (10, 50, 90)); q2 = np.percentile((Y * k)[h // 2:], (10, 50, 90))
    log("sky contrast %.2f: dark / middle / bright part of the sky %s, before %s" % (_SKY, q2.round(3).tolist(), q.round(3).tolist()))
    return n.filepath_raw


_riverP, _groundP, _stoneP, _greenP, _rawP = RP.river, RP.ground_of, RP.stone_water, green, R.raw


def _ground(S_, B):
    Z = _groundP(S_, B)
    if _P9["stones"]:
        return Z
    N = _P9["N"] = NP.New(BL["tree"], BL["pic"], log, V["sun"][0])
    for key, right, away, long, top, yaw in WP.NEW:
        x, y = WP.spot(right, away)
        _P9["stones"].append(N.stone(key, x, y, long, top, WP.LEVEL_AT(x), 9, yaw))
    Z = _groundP([(0, w, t, None) for w, t, _l in _P9["stones"]], Z)
    have = float(np.load(WP.GROUND)["Z"].sum())
    log("ground: sum of heights %.1f, in the calculation of both waters %.1f" % (Z.sum(), have))
    if abs(float(Z.sum()) - have) > .9:
        raise RuntimeError("the ground is not the one both waters were calculated on")
    return Z


def _stones(places_, *a, **k):
    return _stoneP(list(places_) + [(*WP.spot(r, f), long, top + RP.LEVEL) for _k, r, f, long, top, _y in WP.NEW], *a, **k)


def _river(g, pockets, cache, eye, *a, **k):
    c, node, w = _riverP(g, pockets, WP.FLOW, (*WP.EYE, eye[2]) if len(eye) > 2 else WP.EYE, *a, **k)      # fineness of the stones as in the calculation of both waters
    node.inputs["Index of refraction"].default_value = _INDEX
    log("water index %.3f, set by name" % node.inputs["Index of refraction"].default_value)
    q = np.load(WP.FLOW)
    _P9["ours"] = w; _P9["tool"] = tool_water(q["h"], q["u"], q["v"], None)
    return c, node, w


def tool_water(h, u, v_, _mat):
    """only the skin of the tool's water, cleaned, as an open sheet in the hole of ours (bergama_pro_water_v1.py)"""
    sp = RP.soft(np.hypot(u, v_) * (h > .004), 2)
    wind = RP.wind_relief(seed=20) * (1 - .8 * RP.sst(.35, .80, sp))
    E, Z = _P9["sheet"]
    cur = next((float(q[8:]) for q in _AP[2:] if q.startswith("current=")), 0.0)
    if cur:                                                  # the same short waves of the current as on our water (same function, same strength), fading out within 15 cm of every stone that breaks the surface
        dry = (Z > RP.surface(h, Z) - .03).astype(np.float32); far = 1 - RP.sst(.02, .30, RP.soft(dry, 3))
        wind = wind + cur * far * (_P9["ripples"] - wind); log("short waves of the current as on our water, strength %.2f" % cur)
    if "calm" in np.load(_MESHP):                            # calm upper half (bergama_pro_calm_v1.py): our added short waves go out there
        a_, b_, keep_ = np.load(_MESHP)["calm"]; wind = wind * (RP.sst(a_, b_, RP.gx) * (1 - keep_) + keep_)[None].astype(np.float32); log("calm up to x %.2f, lively from x %.2f, short waves kept in the calm part %.2f" % (a_, b_, keep_))
    kw = {k: float(q[len(k) + 1:]) for q in _AP[2:] for k in ("strip",) if q.startswith(k + "=")}
    mesh_ = _MESHP; q = dict(np.load(_MESHP))
    if "back" in q:                                          # our finished sheet in the back, blended along the line where both levels are closest (bergama_pro_back_v1.py)
        import bergama_pro_back_v1 as PB
        RP.deep_line(True); X, Y = q["X"], q["Y"]; f_ = lambda A: PW.ground_fine(A, X, Y); m = PB.share(X, q["back"], float(q["back_wide"])); w_ = f_(wind); o_ = f_(E.astype(np.float64)); e_ = q["E"].astype(np.float64)
        z_ = (m > .01) & (m < .99) & (e_ > f_(Z) + .01); log("our own surface behind x %.2f to %.2f, blended over %.2f m; level difference in the blend, middle %.1f, 95 %% below %.1f cm" % (q["back"].min(), q["back"].max(), float(q["back_wide"]), *(100 * np.percentile(np.abs(e_ + w_ - o_)[z_], (50, 95)))))
        q["E"] = (m * (e_ + w_) + (1 - m) * o_ - w_).astype(np.float64); mesh_ = os.path.join(WP.CACHE, "skin_mixed_now.npz"); np.savez(mesh_, **q)
    return PW.patch(bpy, _P9["ours"], E, Z, mesh_, wind, say=log, **kw)


def green():
    for st, q in zip(_P9["stones"], WP.NEW):
        _P9["N"].moss(st, WP.LEVEL_AT(WP.spot(q[1], q[2])[0]))
    _greenP()


def _raw(sc, path, *a, **k):
    for side in ("left", "right"):
        if _ONLYP and side != _ONLYP:
            continue
        _P9["ours"].hide_render = side == "right"
        for o_ in _P9["tool"]:
            o_.hide_render = side == "left"
        g = path.rsplit("_", 1)[1]
        p = os.path.join(OUT, "pair%s%s_%s_%s" % (side, _NAME, MODE, g))
        for go in range(8):                                  # an Octane server that is just busy or restarting gets up to two minutes
            try:
                _rawP(sc, p, *a, **k); break
            except RuntimeError as e:
                if "Cannot connect" not in str(e) or go == 7:
                    raise
                log("no answer from the Octane server, try %d" % (go + 1)); time.sleep(15)
        shutil.copy2(p + ".npy", os.path.join(_HOUSE, "river_winter_pair%s%s_%s_%s.npy" % (side, _NAME, MODE, g)))


RP.river, RP.ground_of, RP.stone_water, R.raw = _river, _ground, _stones, _raw
_pictureP, _sheet_before = RP.picture, RP.water_sheet


def _sheet_keep(b_, E, Z, *a, **k):
    _P9["sheet"] = (E.copy(), Z)
    return _sheet_before(b_, E, Z, *a, **k)


RP.water_sheet = _sheet_keep
_ripplesP = RP.ripples


def _ripples_keep(*a, **k):
    _P9["ripples"] = _ripplesP(*a, **k)
    return _P9["ripples"]


RP.ripples = _ripples_keep
os.makedirs(os.path.join(WP.CACHE, "tex"), exist_ok=True)
RP.picture = lambda g, name, a: _pictureP({**g, "KIT_DIR": WP.CACHE}, name, a)      # own folder; the pictures of the shared kit are read by all water renders
try:
    main()
except Exception:
    import traceback
    log("FLAG stopped: " + traceback.format_exc())
os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, "pair_%s.txt" % MODE), "w", encoding="utf-8").write("\n".join(LOG))
sys.stdout.flush()
os._exit(0)
