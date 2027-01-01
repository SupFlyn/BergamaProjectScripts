# -*- coding: utf-8 -*-
"""Bergama: our water and the water of Pro Particles side by side: what both pictures share.  v1, 31 Dec 2026.  New file, changes no older script.
Place   foot of the stone ramp on the high-water day, close view upstream, about 3.6 x 2.5 m of water
Run     blender.exe --background --factory-startup --offline-mode --python bergama_water_pair_v1.py       ground of both waters (no Octane, no card)
        python bergama_water_pair_v1.py flow                                                              our water over the same ground (processor only)
Ours    camera, places and sizes of the three new stones"""
import math, os, sys, time
import numpy as np

ROOT = r"C:\Users\Administrator\Downloads\Bergama"
HERE = os.path.join(ROOT, "Blender_Octane", "blender", "scripts")
sys.path.insert(0, HERE)
import bergama_river_piece_v1 as RP
RP.deep_line(True)
CACHE = r"D:\Bergama\cached\water_pair"
OUT = os.path.join(ROOT, "output", "bergama_octane", "plugins_2026-12-31")
OLD_FLOW = os.path.join(ROOT, "Assets", "cached", "render_outdoor", "river_flow_line_winter.npz")
PACK_JSON = os.path.join(ROOT, "Assets", "cached", "render_outdoor", "outdoor_river_test.json")
os.makedirs(CACHE, exist_ok=True)
GROUND, FLOW, BODY = (os.path.join(CACHE, q) for q in ("ground.npz", "flow.npz", "collider.npz"))
# camera: eye, point it looks towards, height above the level water, degrees downwards, lens
EYE, AIM, UP, DOWN, LENS = (14.7, 9.1), (5.3, 12.5), 1.35, 34.0, 40
_a = math.atan2(AIM[1] - EYE[1], AIM[0] - EYE[0])
_f, _r = np.array([math.cos(_a), math.sin(_a)]), np.array([math.sin(_a), -math.cos(_a)])
spot = lambda right, away: tuple(float(q) for q in np.array(EYE) + right * _r + away * _f)
# new stones: model, metres right of the middle of the picture, metres away from the eye, length, top above the water, turn
NEW = [("A", .72, 3.05, 1.10, .20, 2.7), ("D", -.30, 2.45, .70, .09, 1.2), ("E", .62, 1.95, .48, -.03, .3)]
# box of the calculated water, middle of the inflow, sill at the end (from, to, height)
X, Y, ZR, IN, WEIR = (9.8, 14.5), (8.4, 12.4), (-.12, .78), 9.95, (14.15, 14.30, .12)
LEVEL_AT = lambda x: float(RP.concrete(x)) + RP.LEVEL        # wanted height of the water


def corners(up=UP, far=0.0):
    """four corners of the picture on the water, from above"""
    v, h = math.atan(9 / 16 * 18 / LENS), 18 / LENS
    out = []
    for s in (-1, 1):
        for d in (math.radians(DOWN) + v, math.radians(DOWN) - v):
            slant = up / math.sin(d) * math.cos(v)           # distance along the axis of the camera
            out.append(spot(s * h * slant, up / math.tan(d)))
    return out


def with_stones(Z, S):
    return RP.ground_of([(0, w, t, None) for w, t in S], Z)


def make_ground():
    """stones and bed exactly as the picture lays them, plus the new stones -> squares for our water, one closed body for Pro Particles"""
    import bpy, json
    bpy.ops.wm.read_homefile(use_empty=True)
    import bergama_octane_library_v1 as LL, bergama_library_table_v1 as LT, bergama_new_plants_v1 as NP
    log = lambda *a: print("%5.0f s " % (time.time() - T0), *a, flush=True)
    T0 = time.time()
    L = LL.Lib(os.path.join(ROOT, "Assets", "cached", "render_library_kit"), None, None, None, log)
    plain = bpy.data.materials.new("plain")
    L.material, L.weave = lambda *a: plain, lambda *a: None  # only the shapes are needed here
    pockets = json.load(open(PACK_JSON, encoding="utf-8"))["pockets"]
    models = [me for me in (L.load(k) for k in LT.STONES) if me]
    B = RP.bed(pockets)
    S_ = RP.lay_stones(bpy, models, RP.stone_places(pockets), EYE, 6.0, (3200, 700))
    Z0 = RP.ground_of(S_, B)
    N = NP.New(None, None, log); N.material = lambda *a: plain
    S = []
    for key, right, away, long, top, yaw in NEW:
        x, y = spot(right, away)
        w, t, _l = N.stone(key, x, y, long, top, LEVEL_AT(x), float(np.percentile(at(Z0, x, y, .3), 25)) + .05, yaw)
        S.append((w, t))
    Z = with_stones(Z0, S)
    if "body" not in sys.argv:
        np.savez_compressed(GROUND, Z=Z, B=B, mark0=float(Z0.sum()))
    log("ground: %d stone bodies and %d new stones, sum of heights %.1f" % (len(S_), len(S), Z.sum()))
    # one closed body: bed with flat inflow floor and sill, every stone near the box with its true shape
    m, parts = .30, []
    i, j = np.flatnonzero((RP.gx > X[0] - m) & (RP.gx < X[1] + m)), np.flatnonzero((RP.gy > Y[0] - m) & (RP.gy < Y[1] + m))
    x, y, z = RP.gx[i], RP.gy[j], B[np.ix_(j, i)].astype(float).copy()
    k = RP.sst(IN + .42, IN + .27, x)[None]
    z = z * (1 - k) + (RP.concrete(x)[None] + .13) * k
    z[:, x > WEIR[0]] = WEIR[2]; z[:, x > WEIR[1]] = -.5
    ny, nx = z.shape
    P, R = np.meshgrid(x, y)
    top = np.stack([P, R, z], -1).reshape(-1, 3); low = top.copy(); low[:, 2] = -.8
    a = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)).ravel(); n = nx * ny
    up = np.stack([a, a + 1, a + nx + 1, a + nx], 1)
    rim = np.concatenate([np.arange(nx), np.arange(1, ny) * nx + nx - 1, (ny - 1) * nx + np.arange(nx - 2, -1, -1), np.arange(ny - 2, 0, -1) * nx]); r2 = np.roll(rim, -1)
    q = np.concatenate([up, up[:, ::-1] + n, np.stack([rim, rim + n, r2 + n, r2], 1)])
    parts.append((np.concatenate([top, low]), np.concatenate([q[:, :3], q[:, [0, 2, 3]]])))
    used = 0
    for _i, v, t, _u in S_:
        c = v[t].mean(1)
        t = t[(c[:, 0] > X[0] - 1.2) & (c[:, 0] < X[1] + 1.2) & (c[:, 1] > Y[0] - 1.2) & (c[:, 1] < Y[1] + 1.2)]
        if not len(t):
            continue
        use, t = np.unique(t, return_inverse=True); t, v = t.reshape(-1, 3), v[use]
        lab = np.arange(len(v))
        while True:                                          # which points belong to one stone
            low_ = lab[t].min(1); new = lab.copy()
            for c in range(3):
                np.minimum.at(new, t[:, c], low_)
            new = new[new]
            if (new == lab).all():
                break
            lab = new
        for s in np.unique(lab):
            w = v[lab == s]; lo, hi = w.min(0), w.max(0)
            if len(w) < 20 or lo[0] < IN + .28 or hi[0] > WEIR[0] - .02 or hi[1] < Y[0] - m or lo[1] > Y[1] + m:
                continue
            f = t[lab[t[:, 0]] == s]; g = np.full(len(v), -1); g[lab == s] = np.arange(len(w))
            parts.append((w, g[f])); used += 1
    parts += S
    n, V, F = 0, [], []
    for v, t in parts:
        V.append(v); F.append(t + n); n += len(v)
    me = RP.mesh(bpy, "body", np.concatenate(V), np.concatenate(F), smooth=False)
    o = bpy.data.objects.new("body", me); bpy.context.scene.collection.objects.link(o)
    r = o.modifiers.new("one", "REMESH"); r.mode, r.voxel_size, r.adaptivity = "VOXEL", .0125, 0.0; less = o.modifiers.new("less", "DECIMATE")      # 1.5 million triangles made the add-on need 8 s a frame
    import bmesh
    for ratio in (.10, .11, .12, .13, .15, .17, .2, .25, 1.0):      # the add-on fills an open body with water, so it must stay closed
        less.ratio = ratio
        q = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        b = bmesh.new(); b.from_mesh(q); bad = sum(len(e.link_faces) != 2 for e in b.edges); b.free()
        if not bad:
            break
    log("faces kept %.2f, open edges %d" % (ratio, bad))
    q.calc_loop_triangles()
    v, t = np.empty(len(q.vertices) * 3, np.float32), np.empty(len(q.loop_triangles) * 3, np.int32)
    q.vertices.foreach_get("co", v); q.loop_triangles.foreach_get("vertices", t)
    v, t = v.reshape(-1, 3), t.reshape(-1, 3)
    import bmesh
    b = bmesh.new(); b.from_mesh(q)
    log("body: %d stones of the river, %d new ones; %d points, %d triangles, open edges %d, volume %.2f m3" % (used, len(S), len(v), len(t), sum(len(e.link_faces) != 2 for e in b.edges), b.calc_volume(signed=True))); b.free()
    H = np.full((RP.NY, RP.NX), -9.0, np.float32); H = RP.ground_of([(0, v, t, None)], H)
    a, b = np.meshgrid((RP.gx > 10.5) & (RP.gx < 14.0), (RP.gy > Y[0] + .1) & (RP.gy < Y[1] - .1)); d = (H - Z)[a & b]
    log("body against the squares of our water: middle %+.1f cm, 5 and 95 %% of the places %+.1f and %+.1f cm" % tuple(100 * q for q in (np.median(d), *np.percentile(d, (5, 95)))))
    v, t = largest(v, t)
    np.savez_compressed(BODY, v=v, t=t)
    log("picture on the water:", [tuple(round(w, 2) for w in q) for q in corners()], "box", X, Y)
    log("new stones:", [(k, *(round(q, 2) for q in spot(a, b))) for k, a, b, *_ in NEW])


def largest(v, t):
    """only the largest connected piece: slivers without volume made the add-on take the body for an open one"""
    lab = np.arange(len(v))
    while True:
        low = lab[t].min(1); new = lab.copy()
        for c in range(3):
            np.minimum.at(new, t[:, c], low)
        new = new[new]
        if (new == lab).all():
            break
        lab = new
    i, n = np.unique(lab, return_counts=True); k = lab == i[np.argmax(n)]
    g = np.cumsum(k) - 1
    return v[k], g[t[k[t[:, 0]]]].astype(np.int32)


def at(A, x, y, r):
    n = max(1, int(r / RP.DX)); i, j = int((x - RP.X0) / RP.DX), int((y - RP.Y0) / RP.DX)
    return A[j - n:j + n + 1, i - n:i + n + 1]


def litres(h, u, a=10.4, b=13.4):
    """litres a second for each metre of width that our calculation sends through the box"""
    return 1000 * float((h * u)[np.ix_((RP.gy > Y[0]) & (RP.gy < Y[1]), (RP.gx > a) & (RP.gx < b))].mean())


def make_flow():
    """our water, same whole flow as in the accepted river picture, over the ground with the new stones"""
    o = np.load(OLD_FLOW); w = (RP.SIM[0].stop - RP.SIM[0].start) * RP.DX
    k = (RP.gx > -5) & (RP.gx < 9)
    q = float((o["h"] * o["u"])[RP.SIM[0]][:, k].mean()) * w
    print("whole flow of the accepted picture: %.2f m3/s over %.0f m; through this place %.0f l/s per metre" % (q, w, litres(o["h"], o["u"])), flush=True)
    Z = np.load(GROUND)["Z"]
    h, u, v = RP.flow(Z, ((.10, 45.0), (.05, 14.0), (.025, 2.5)), q, .035, lambda *a: print(*a, flush=True))
    np.savez_compressed(FLOW, h=h, u=u, v=v, mark=float(Z.sum()))
    k = (RP.gx > 10.5) & (RP.gx < 13.4); j = (RP.gy > Y[0]) & (RP.gy < Y[1]); s = np.ix_(j, k)
    lie = (h + Z - RP.concrete(RP.gx)[None])[s][h[s] > .03]
    print("RESULT with the new stones: %.0f l/s per metre through this place, water %.1f cm above the concrete" % (litres(h, u), 100 * np.median(lie)), flush=True)


if __name__ == "__main__":
    make_flow() if "flow" in sys.argv else make_ground()
    sys.stdout.flush()
    if "flow" not in sys.argv:
        os._exit(0)
