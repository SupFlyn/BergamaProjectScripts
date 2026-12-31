# -*- coding: utf-8 -*-
"""Bergama: river views (river_winter, river_test, river_evening, river_evening_high) with our own water and the new plants, stones and dead wood (bergama_new_plants_v1.py).  v1, 31 Dec 2026, all river views since the afternoon.  Runs the older scripts unchanged and writes under its own names.
Run     blender.exe --background --python bergama_new_plants_picture_v1.py -- [view, else river_winter] build|test [sky=<file .hdr>] [foam=old|<white_...npz of bergama_pro_particles_river_v1.py>]
Then    python bergama_house_tone_v1.py <view> plantsnofoam_test        with a sky of its own: ... river_winter plantsky_test
Foam    none unless asked for (Aras 31 Dec);  foam=old: the older foam;  foam=<file>: spray, foam and bubbles of Pro Particles, set down on our water surface.  One foam particle = 16 bubbles of 1 to 6 mm, drawn out along the current of the solver
Places  the soil pockets of the ramp from the site file; there the rushes replace the older reed models.  Stones and wood stand at the edge of three pockets: our choice.  The normal day and the high-water day have the same pieces in the same places"""
import os, sys, shutil
_D9 = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _D9)
_A9 = sys.argv[sys.argv.index("--") + 1:]
_V9 = _A9.pop(0) if _A9[0].startswith("river_") else "river_winter"
_MODE9, _SKY9 = _A9[0], next((q[4:] for q in _A9 if q[:4] == "sky="), None)
_FOAM9 = next((q[5:] for q in _A9 if q[:5] == "foam="), "none")      # Aras 31 Dec: river pictures without foam
if _FOAM9 == "old":
    _FOAM9 = None
_TAG9 = "plantsky" if _SKY9 else "plantsnofoam" if _FOAM9 == "none" else "plantsfoam" if _FOAM9 else "plants"
sys.argv = sys.argv[:1] + ["--", _V9, _MODE9, "sun"]
__file__ = os.path.join(_D9, "bergama_octane_river_test_v1.py")
_S9 = open(__file__, encoding="utf-8").read()
exec(compile(_S9[:_S9.index('\nif __name__ == "__main__":')], "bergama_octane_river_test_v1.py", "exec"), globals())
import bergama_new_plants_v1 as NP
_HOUSE = OUT
OUT = os.path.join(os.path.dirname(OUT), _TAG9 + "_test")
_KEEP, _surface, _green = {}, RP.surface, green


def _surface9(h, Z, *a, **k):
    _KEEP.update(h=h, Z=Z, E=_surface(h, Z, *a, **k))
    return _KEEP["E"]


RP.surface = _surface9
if _FOAM9:                                                   # the older foam and its bubbles are switched off everywhere
    _foam, _sheet = RP.foam, RP.water_sheet

    def _nofoam(h, *a, **k):
        f = np.zeros_like(h); f[:6, :6] = 1                  # the older code needs a few squares; they stay hidden
        return f, f.copy()

    def _sheet9(b, E, Z, *a, **k):
        _KEEP["E1"] = E
        return _sheet(b, E, Z, *a, **k)

    RP.foam, RP.water_sheet, RP.froth = _nofoam, _sheet9, lambda *a, **k: None
    for _q in RP.LOOK.values():
        _q["foam"] = False


def white_water(r):
    """spray, foam and bubbles of the solver on our own water"""
    q = np.load(_FOAM9); p, kind, rad = q["pos"], q["kind"], q["radius"]
    m, nt, u = BL["tree"]("white_water")
    u.inputs["Albedo"].default_value, u.inputs["Roughness"].default_value, u.inputs["Specular"].default_value = (.50, .54, .54), .20, .5
    u.inputs["Transmission"].default_value = (.34, .38, .38)
    u.inputs["Transmission type"].default_value = "Thin wall (diffuse)"
    g = (1 + 5 ** .5) / 2
    B_ = np.array([(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)]) / math.hypot(1, g)
    T_ = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
    R = np.random.default_rng(5)
    def ball(name, n, wide):
        s = .0005 + .0025 * R.random(n) ** 2                 # radius: bubbles of 1 to 6 mm, most of them small
        w, d = R.random(n) * 6.283, wide * R.random(n) ** .5
        v = (B_[None] * s[:, None, None] + np.stack([2.2 * d * np.cos(w), .6 * d * np.sin(w), .3 * s], -1)[:, None]).reshape(-1, 3)
        me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], (T_[None] + 12 * np.arange(n)[:, None, None]).reshape(-1, 3).tolist())
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); me.materials.append(m)
        return me
    rafts = [ball("white_raft_%d" % i, 16, .045) for i in range(5)]; drop = ball("white_drop", 1, 0)
    lo, hi = np.percentile(p[:, :2], .5, 0), np.percentile(p[:, :2], 99.5, 0)
    hi[0] = min(hi[0], 14.4)                                 # behind it the sill of the box makes foam of its own
    edge = np.minimum(np.minimum(p[:, 0] - lo[0] - .25, (hi[0] - p[:, 0]) / 2.4), np.minimum(p[:, 1] - lo[1] - .10, hi[1] - p[:, 1] - .10))
    keep = R.random(len(p)) < RP.sst(0, .5, edge)            # thins out to the edge of the piece
    c = np.zeros((RP.NY, RP.NX), np.float32); I, J = ((p[:, 0] - RP.X0) / RP.DX).astype(int), ((p[:, 1] - RP.Y0) / RP.DX).astype(int)
    in_ = (I >= 0) & (I < RP.NX) & (J >= 0) & (J < RP.NY); s = in_ & (kind > 0); np.add.at(c, (J[s], I[s]), 1); c = RP.soft(c, 3)
    I, J = np.clip(I, 0, RP.NX - 1), np.clip(J, 0, RP.NY - 1)
    j, i = np.mgrid[int((lo[1] + .1 - RP.Y0) / RP.DX):int((hi[1] - .1 - RP.Y0) / RP.DX), int((lo[0] + .5 - RP.X0) / RP.DX):int((hi[0] - RP.X0) / RP.DX)]
    low = float(np.percentile(c[j, i], 65))                  # the solver also strews single bubbles evenly over all fast water: this even share is left out, else the whole stream looks dusty
    keep &= in_ & (R.random(len(p)) < np.clip(1 - low / np.maximum(c[J, I], 1e-6), .02, 1))
    log("white water: even share left out below %.0f particles per m2, densest place %.0f" % (low / RP.DX ** 2, c[j, i].max() / RP.DX ** 2))
    n = [0, 0, 0]
    for (x, y, z), k, (vx, vy, _vz) in zip(p[keep], kind[keep], q["vel"][keep]):
        i, j = int((x - RP.X0) / RP.DX), int((y - RP.Y0) / RP.DX)
        if _KEEP["h"][j, i] < .01:
            continue
        a, b = (x - RP.X0) / RP.DX - .5, (y - RP.Y0) / RP.DX - .5
        i, j = int(a), int(b); a, b = a - i, b - j; E = _KEEP["E1"]
        e = float((E[j, i] * (1 - a) + E[j, i + 1] * a) * (1 - b) + (E[j + 1, i] * (1 - a) + E[j + 1, i + 1] * a) * b)
        me, dz = (drop, r.uniform(0, 1) ** 2 * .10) if k == 0 else (rafts[r.randrange(5)], 0.0) if k == 1 else (rafts[r.randrange(5)], -.01 - .06 * r.random())
        n[k] += 1
        BL["PUT"].setdefault(me.name, []).append(Matrix.Translation((float(x), float(y), e + dz)) @ Matrix.Rotation(math.atan2(vy, vx) + r.gauss(0, .15), 4, "Z") @ Matrix.Scale(r.uniform(.8, 1.2), 4))
    log("white water: %s; used %d spray, %d foam, %d bubbles" % (os.path.basename(_FOAM9), *n))


def _up(x):
    """number of the copy of the river that lies at x (evening views: the piece is repeated upstream) and its shift"""
    n = max(0, math.ceil((-26 - x) / 52)) if EVENING else 0
    return n, (-52.0 * n, 3.6 * (n - 1) if n else 0.0, RP.DROP * n)


def _at(x, y, r=.45, dry=False):
    """height of the water around a place (middle value; dry: None where there is none) and of the bed there"""
    n, (a, b, c) = _up(x)
    x, y = x - a, y - b
    i, j, n = int((x - RP.X0) / RP.DX), int((y - RP.Y0) / RP.DX), max(1, int(r / RP.DX))
    s = np.s_[max(0, j - n):j + n + 1, max(0, i - n):i + n + 1]
    w = _KEEP["h"][s] > .03
    return (float(np.median(_KEEP["E"][s][w])) + c if w.any() else None if dry else RP.LEVEL + c), float(np.percentile(_KEEP["Z"][s], 25)) + c


def _high(x, y):
    """height the pieces are set by: the water of the high-water day, 36 cm above the concrete of the ramp; on the level parts the water of the day"""
    n, (a, _b, c) = _up(x)
    return _at(x, y)[0] if RP.OVER or not RP.TOP < x - a < RP.FOOT else float(RP.concrete(x - a)) + .36 + c


# around a pocket: s = metres to the right in the picture, t = metres towards the camera.  stones: model, s, t, length, top above the water, turn;  wood: model, root s t z, tip s t z (z above the water), thickness, roll
GROUPS = {0: {"stones": [("A", -1.05, .05, 1.35, .30, .4), ("D", 1.05, .30, .85, .17, 1.2), ("E", .35, .75, .50, .0, .3), ("C", -.35, .85, .42, .02, 2.0), ("B", 1.75, .55, .55, .03, .8)],
              "wood": [("trunk", (.10, .95, -.08), (-.98, .25, .33), 1.0, .6)]},
          1: {"stones": [("BIG", .95, .05, 1.25, .36, 2.2), ("D", -.85, .35, .80, .14, .2), ("E", .10, .70, .50, .04, 1.9)],
              "wood": [("branch", (.15, .85, -.05), (.95, .25, .38), 1.0, 1.9)]},
          2: {"stones": [("A", .85, .30, 1.10, .24, 2.7), ("C", -.55, .60, .50, .04, 1.0), ("D", -1.05, .15, .75, .12, 2.5)],
              "wood": [("branch_b", (.0, 1.0, -.05), (.80, .50, .26), 1.0, .4)]}}


# one more group in the shallow water of the evening views: place, which of the groups above
FREE = {"river_evening": ((-23.3, 4.7), 0), "river_evening_high": ((14.4, 3.9), 0)}


def green():
    """trees and lawn as before; the reeds in the pockets are the new rushes and sedges"""
    if not RP.OVER:                                          # normal day: dry stones stand beside pale dry ones, the dark tone of the high-water day looked burnt there
        NP.TONE["stone"] = ("8F8775", .90, 1.0, .4)
    N, r = NP.New(BL["tree"], BL["pic"], log, V["sun"][0]), random.Random(8)
    P, pockets = BL["PUT"], F_["pockets"]
    a = math.atan2(AIM[1] - EYE[1], AIM[0] - EYE[0])
    if EVENING:                                              # the pockets of the copies upstream too; only those before the eye and not under steps or quay
        C = [(x - 52 * n, y + (3.6 * (n - 1) if n else 0), q) for n in (0, 1, 2) for x, y, q in pockets]
        near_ = [q for q in C if abs((math.degrees(math.atan2(q[1] - EYE[1], q[0] - EYE[0]) - a) + 180) % 360 - 180) < 40]
        pockets_ = [q for q in near_ if not top_at(q[0], q[1])[1].startswith(("SITE_step", "SITE_quay", "SITE_stones", "SITE_lawn", "SITE_wall", "SITE_ground"))]
        log("soil pockets before the eye: %d of %d, %d of them free" % (len(near_), len(C), len(pockets_)))
    else:
        pockets_ = pockets
    R_, C_ = np.array([math.sin(a), -math.cos(a)]), -np.array([math.cos(a), math.sin(a)])      # to the right in the picture, towards the camera
    near = sorted(pockets_, key=lambda q: math.hypot(q[0] - EYE[0], q[1] - EYE[1]) if abs((math.degrees(math.atan2(q[1] - EYE[1], q[0] - EYE[0]) - a) + 180) % 360 - 180) < 36 else 1e3)
    for p, G in [(near[k][:2], G) for k, G in GROUPS.items()] + [(p, GROUPS[k]) for v, (p, k) in FREE.items() if v == VIEW]:
        p = np.array(p); at = lambda s, t: p + s * R_ + t * C_
        log("group at %.1f %.1f, %.1f m from the eye" % (p[0], p[1], math.hypot(p[0] - EYE[0], p[1] - EYE[1])))
        for key, s, t, long, top, yaw in G["stones"]:
            x, y = at(s, t); wet, bed_ = _at(x, y, dry=True); lev = _high(x, y)
            st = N.stone(key, x, y, long, top, lev, bed_ + .05, yaw, -99 if wet is None else wet)
            if wet is not None:                              # dry stones stay without moss
                N.moss(st, wet)
            if long > 1:
                N.fern(st, lev)
        for key, A, B, thick, roll in G["wood"]:
            lev = _high(*at(*A[:2])), _high(*at(*B[:2])); wet = _at(*at(*A[:2]), dry=True)[0]
            N.wood(key, (*at(*A[:2]), lev[0] + A[2]), (*at(*B[:2]), lev[1] + B[2]), thick, -99 if wet is None else sum(lev) / 2 if RP.OVER else wet, roll)
    n = {"rush": 0, "sedge": 0}
    for x, y, rad in pockets_:
        far = math.hypot(x - EYE[0], y - EYE[1])
        for kind, many, tall, out in (("rush", round(7 * rad * rad) + 3, (.72, .98), (0, .62)), ("sedge", round(12 * rad) + 3, (.72, .92), (.45, 1.0))):
            for _ in range(many):
                w, d = r.uniform(0, 6.283), rad * r.uniform(*out)
                px, py = x + d * math.cos(w), y + d * math.sin(w)
                py = py if EVENING else max(.15, py)
                key = r.choice([q for q in NP.PLANTS if q.startswith(kind)] if far < 30 else [kind + "_a"])
                me = N.mesh(key); lo, hi = box_of(me)
                s = r.uniform(*tall) / float(hi[2] - lo[2])
                P.setdefault(me.name, []).append(Matrix.Translation((px, py, _at(px, py, .1)[1] - .03 - float(lo[2]) * s)) @ Matrix.Rotation(r.uniform(0, 6.283), 4, "Z") @ Matrix.Scale(s, 4)); n[kind] += 1
    log("new plants: %s, %s" % (n, N.count))
    if _FOAM9 and _FOAM9 != "none":
        white_water(random.Random(11))
    F_["pockets"] = []
    _green()
    F_["pockets"] = pockets
    f = [(o.name, len(o.data.polygons)) for o in bpy.data.objects if o.name.startswith("NEW_")]
    log("new objects: %d with %.2f million faces" % (len(f), sum(q for _, q in f) / 1e6))


def _sky(kind):
    """the chosen sky turned so that its sun stands where the lamp stands; light: without its sun; seen: with a soft bright spot"""
    dst = os.path.join(ROOT, "cached", "bergama_octane", "house", "%s_%s_%s.exr" % (os.path.splitext(os.path.basename(_SKY9))[0], kind, VIEW))
    i = bpy.data.images.load(_SKY9); i.colorspace_settings.name = "Non-Color"
    w, h = i.size
    a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); a = a.reshape(h, w, 4)
    Y = a[..., :3] @ np.array([.2126, .7152, .0722], np.float32)
    row, col = np.unravel_index(int(Y.argmax()), Y.shape)
    a = np.roll(a, int(round(((.75 - (90.0 - V["sun"][0]) / 360.0) - col / w) % 1.0 * w)), 1); Y = a[..., :3] @ np.array([.2126, .7152, .0722], np.float32)
    M = float(np.median(Y[h // 2:]))
    if kind == "light":
        a[..., :3] *= np.minimum(1, np.percentile(Y[h // 2:], 97) / np.maximum(Y, 1e-6))[..., None] / M
    else:
        a[..., :3] = a[..., :3] / M / (1 + Y / (9 * M))[..., None]
    n = bpy.data.images.new("sky9", w, h, float_buffer=True, alpha=False, is_data=True)
    n.pixels.foreach_set(a.ravel()); n.filepath_raw, n.file_format = dst, "OPEN_EXR"; n.save()
    log("sky %s, %s: sun of the photo %.0f degrees high (lamp %.0f), turned to the lamp" % (os.path.basename(_SKY9), kind, (row / h - .5) * 180, V["sun"][1]))
    return dst


if _SKY9:
    if not ("sky_file" in globals() and "seen_sky" in globals()):
        raise SystemExit("FLAG sky functions not found")
    sky_file = lambda f: _sky("light")
    seen_sky = lambda: _sky("seen")
try:
    main()
    for g in SOCK if MODE != "build" else ():
        shutil.copy2(os.path.join(OUT, "%s_sun_%s_%s.npy" % (VIEW, MODE, g)), os.path.join(_HOUSE, "%s_%s_%s_%s.npy" % (VIEW, _TAG9, MODE, g)))
except Exception:
    import traceback
    log("FLAG stopped: " + traceback.format_exc())
os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, "%s_%s.txt" % (VIEW, MODE)), "w", encoding="utf-8").write("\n".join(LOG))
sys.stdout.flush()
os._exit(0)                                                  # everything is saved; Blender sometimes hangs when it closes after an Octane render
