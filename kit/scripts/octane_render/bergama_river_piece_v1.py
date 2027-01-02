# -*- coding: utf-8 -*-
"""Bergama: a piece of the built river bed: stone ramp and level water, with a real shallow water simulation.  v1, 28 Dec 2026.  Module for the river pictures; numpy + bpy, no Octane.
Frame   ramp RIVER-RAMP-308E311N-01 of site file 27b, as in outdoor_river_section.npz: x downstream, y from the cut (0) to the left bank, z above the concrete of the lower level part
Data    ramp x -10.6 to 13.5, 0.59 m high; stones 15 to 20 cm out of the concrete; water 15 cm deep on the level parts; 35 l/s in a narrow running line on the ramp (river bed sheet v7, card x148)
Ours    place (y about 6.3), width (2.8 m) and depth (5 cm) of the running line, stone sizes: not in the sheet
flow()  shallow water equations (finite volumes, second order, HLL; Audusse 2004 for the uneven bed): depth and speed of thin water between stones.  It knows no splashes"""
import math
import numpy as np

TOP, FOOT, DROP, LEVEL, Q = -10.6, 13.5, 0.59, 0.15, 0.035
DX, X0, Y0, NX, NY = 0.025, -26.0, 0.0, 2080, 1280           # the field: x -26 to 26, y 0 to 32
gx, gy = X0 + (np.arange(NX) + .5) * DX, Y0 + (np.arange(NY) + .5) * DX
SIM = (slice(120, 380), slice(480, 1680))                    # simulated part: y 3 to 9.5, x -14 to 16
OVER = 0.0                                                   # water over the stones of the ramp; 0 = the sheet's low water, running between them


LINE = None                                                  # middle of the deep line and of the low channel, corners (x, y); None = the old open running line


ENDS = .5, .5      # the deep line ends this far before and after the ramp
CUT, SPAN, BANK = False, (0.0, 21.5), None                                      # CUT: the field starts in the middle of the deep line (river section); SPAN = stones and pebbles from this y to this y, up to under the first steps;  BANK = squares of the field covered by steps and quays (whole river)


def deep_line(winter=False, cut=False, whole=False):
    """call before river().  Bed chosen by Aras 28 Dec 20:41 UTC "Deep line in the middle" (BUILD_SPEC_deep_line.md): on the level parts a line 4 m wide, 60 cm of water, sides and ends 1:2, 15 cm beside it; through the ramp a channel 30 cm wide and 16 cm deep; crest 10 cm above the concrete over 1.8 m.  Straight pieces, corners
    winter: the same bed on a day when the stream covers the ramp: 16 cm of water above stones 20 cm high
    cut: frame of the river section from site file 28c: the cut y = 0 runs along the middle of the line, drawn straight, only the half towards the steps (their foot at y 13.6);  whole: the same frame, both sides, y -26 to 22"""
    global LINE, LEVEL, OVER, SIM, line_y, half, CUT, SPAN, ENDS, Y0, NY, gy
    LINE = np.array([(-40, 6.3), (-10.6, 6.3), (-6.5, 7.0), (-1.5, 5.7), (3.5, 6.9), (8.5, 5.9), (13.5, 6.3), (40, 6.3)])
    line_y, half = lambda x: np.interp(x, LINE[:, 0], LINE[:, 1]), lambda x: .15 + 0 * np.asarray(x, float)      # half the channel; Aras 28 Dec 21:37 UTC: "20 cm stones", so 30 cm wide
    if winter:
        LEVEL, OVER, SIM = .36, .16, (slice(0, 560 if cut else 880), slice(480, 1680))
    if cut or whole:
        CUT, SPAN, ENDS, LINE = cut, (0.0, 15.5) if cut else (-25.8, 17.0), (.43, .35), np.array([(-40, 0), (40, 0)], float)
        SIM = SIM if winter else (slice(0, 140), slice(480, 1680))      # y 0 to 3.5
    if whole:
        Y0, NY = -26.0, 1920
        gy = Y0 + (np.arange(NY) + .5) * DX
        SIM = slice(0, 1800) if winter else slice(900, 1180), slice(480, 1680)
    for k in ("tone", "all"):
        LOOK[k].update(swallow=WATER["swallow"], scatter=WATER["scatter"])      # per metre; lighter than for 15 cm, so the floor of the deep line still shows


def dig(x, y):
    """how much lower the concrete lies in the deep line, metres"""
    if LINE is None:
        return 0 * (np.asarray(x, float) + y)
    side = (2.0 - np.abs(y - line_y(x))) / 2
    end = np.maximum(TOP - ENDS[0] - np.asarray(x, float), np.asarray(x, float) - FOOT - ENDS[1]) / 2
    return np.clip(np.minimum(side, end), 0, .45)


def sst(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def soft(a, s):
    """blur by s cells, edges repeated"""
    m = min(int(3 * s) + 2, min(a.shape) - 1)
    p = np.pad(a, m, mode="edge")
    k = np.exp(-2 * (math.pi * s) ** 2 * (np.fft.fftfreq(p.shape[0])[:, None] ** 2 + np.fft.rfftfreq(p.shape[1])[None] ** 2))
    return np.fft.irfft2(np.fft.rfft2(p) * k, p.shape)[m:-m, m:-m].astype(np.float32)


def noise(seed, size, shape=None, d=DX, stretch=1.0):
    """soft random field, spots of about `size` metres, spread 1; stretch: longer along the river"""
    shape = shape or (NY, NX)
    ky, kx = np.fft.fftfreq(shape[0], d)[:, None], np.fft.rfftfreq(shape[1], d)[None] * stretch
    a = np.fft.irfft2(np.fft.rfft2(np.random.default_rng(seed).standard_normal(shape)) * np.exp(-2 * (math.pi * size / 2.4) ** 2 * (kx * kx + ky * ky)), shape)
    return ((a - a.mean()) / a.std()).astype(np.float32)


line_y = lambda x: 6.3 + .75 * np.sin(np.asarray(x) * .42 + .6) + .28 * np.sin(np.asarray(x) * 1.1)      # middle of the running line
half = lambda x: 1.35 + .40 * np.sin(np.asarray(x) * .71 + 2.0) + .22 * np.sin(np.asarray(x) * 1.63)      # and half its width: pools and narrows
concrete = lambda x: DROP * np.clip((FOOT - np.asarray(x, float)) / (FOOT - TOP), 0, 1)
still = lambda x: concrete(x) + LEVEL                        # water level: level above and below, straight between


funnel = lambda x: np.interp(x, (TOP + .3, TOP + 1.8), (.9, .17))      # half width of the way from the crest into the low channel


ends = lambda x: sst(FOOT + .4, FOOT - 1.2, x) * sst(TOP - .4, TOP + 1.2, x)      # the layer of stones runs out at both ends


def bed(pockets=()):
    """top of concrete and of the mortar between the stones, NY x NX.  The mortar is thin, so the stones stand 15 to 20 cm out of it (Aras 28 Dec: "the height of 15cm is not there"); only the crest is filled up, it holds the level water above"""
    X, Y = np.meshgrid(gx, gy)
    if OVER:
        return (concrete(X) + ends(X + .2 * noise(3, .5)) * (.05 + .015 * noise(2, .3)) - dig(X, Y)).astype(np.float32)
    if LINE is not None:
        d = np.abs(Y - line_y(X)) - half(X) + .15 + .012 * noise(6, .25)
        lip = .18 * sst(.14, .20, d) * sst(.62, .32, d + .05 * noise(5, .35))     # packed gravel beside the channel, so the water stays in it
        crest = np.where(np.abs(Y - line_y(X)) < funnel(X), .10 * sst(TOP + 1.6, TOP + .8, X), .185 * sst(TOP + 2.6, TOP + 1.8, X))      # 10 cm over 1.8 m holds the level water, then a funnel leads it into the channel
        mortar = np.maximum(np.maximum(.05 * sst(.14, .20, d), lip), crest) + .006 * noise(2, .3) * (d > .15)
        for a, b, c in pockets:
            mortar = np.maximum(mortar, .13 * sst(c, .55 * c, np.hypot(X - a, Y - b)))
        e = .15 * noise(3, .4)
        return (concrete(X) + mortar * sst(FOOT + .3, FOOT - .4, X + e) * sst(TOP - .3, TOP + .4, X + e) - dig(X, Y)).astype(np.float32)
    d = np.abs(Y - line_y(X)) - half(X) + 1.35 + .32 * noise(1, .7) + .12 * noise(6, .25)
    crest = sst(TOP + 3.2, TOP + 1.0, X)
    mortar = .022 + .035 * sst(.95, 1.8, d) + crest * (.075 + .035 * sst(.95, 1.8, d)) + .007 * noise(2, .3)
    for a, b, c in pockets:                                  # soil, for the plants
        mortar = np.maximum(mortar, .13 * sst(c, .55 * c, np.hypot(X - a, Y - b)))
    e = .15 * noise(3, .4)
    ramp = sst(FOOT + .3, FOOT - .4, X + e) * sst(TOP - .3, TOP + .4, X + e)
    return (concrete(X) + mortar * ramp).astype(np.float32)


def stone_places(pockets=(), seed=7, loose=60):
    """[(x, y, length, height of the top above the concrete)]: packed on the ramp, open in the running line, none in the soil pockets (x, y, radius), a few loose ones on the level parts"""
    r, out, cell = np.random.default_rng(seed), [], {}

    def add(x, y, L, top):
        k = int(x // .7), int(y // .7)
        if any(math.hypot(x - a, y - b) < c + .3 * L for a, b, c in pockets) or any(math.hypot(x - a, y - b) < .345 * (L + c) for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b, c, _ in cell.get((k[0] + i, k[1] + j), ())):
            return
        q = (x, y, L, top); cell.setdefault(k, []).append(q); out.append(q)
    side = lambda x, y, L: abs(y - float(line_y(x))) - float(half(x)) - .44 * L      # room between a stone and the low channel
    if LINE is not None:
        for s in (-1, 1):                                    # the channel first: its two rows of stones, touching
            x = TOP + 1.4
            while x < FOOT - .1:
                L = r.uniform(.32, .66)
                x += .40 * L
                add(x, float(line_y(x)) + s * (float(half(x)) + .02 + .44 * L), L, r.uniform(.27, .36)); x += .36 * L
    if OVER:                                                 # a rough layer, tops around LEVEL - OVER, single large ones break the surface
        for lo, hi, n in ((.70, 1.25, 1500), (.45, .72, 7000), (.28, .46, 26000), (.16, .28, 40000)):
            for _ in range(round(n * (SPAN[1] - SPAN[0]) / 21.5)):
                x, y, L = r.uniform(TOP - .3, FOOT + .4), r.uniform(SPAN[0] - .2, SPAN[1]), r.uniform(lo, hi)
                e, high = float(ends(x)), LEVEL - OVER + r.normal(0, .025)
                if L > .9 and r.uniform() < .30:
                    high = LEVEL + r.uniform(-.08, .08)
                if side(x, y, L) < 0:
                    continue
                add(x, y, L, max(.10, high * (.25 + .75 * e)))
        for _ in range(loose):
            L = r.uniform(.25, .95)
            add(FOOT + .4 + abs(r.normal(0, 2.6)), r.uniform(SPAN[0] + .3, min(19, SPAN[1])), L, r.uniform(.3, .75) * L)
        return out
    inside = lambda x, y: abs(y - float(line_y(x))) - float(half(x))
    for lo, hi, n in ((.62, 1.0, 2600), (.40, .66, 9000), (.24, .40, 30000), (.12, .24, 60000)):            # packed: the large ones first, touching, the next size into the gaps
        for _ in range(round(n * (SPAN[1] - SPAN[0]) / 21.5)):
            x, y, L = r.uniform(TOP, FOOT + .25 * math.sin(3 * lo)), r.uniform(SPAN[0] - .2, SPAN[1]), r.uniform(lo, hi)
            if LINE is not None:
                if side(x, y, L) < 0 or x < TOP + 1.8 and abs(y - float(line_y(x))) < float(funnel(x)) + .35 * L:
                    continue
            elif inside(x, y) < .25 * L and r.uniform() > (.02 if L > .4 else .012) * (2.2 if math.sin(1.9 * x + 1.3 * math.sin(2.3 * y)) > .3 else .3):      # the running line stays open, with a few groups
                continue
            add(x, y, L, min(.31, .13 + .17 * L + r.uniform(0, .05)))
    for _ in range(loose):
        add(FOOT + .3 + abs(r.normal(0, 1.8)), r.uniform(SPAN[0] + .3, min(19, SPAN[1])), r.uniform(.2, .5), r.uniform(.07, .21))
    return out


def arrays(me):
    me.calc_loop_triangles()
    v, t, tl, uv = np.empty(len(me.vertices) * 3, np.float32), np.empty(len(me.loop_triangles) * 3, np.int32), np.empty(len(me.loop_triangles) * 3, np.int32), np.empty(len(me.loops) * 2, np.float32)
    me.vertices.foreach_get("co", v); me.loop_triangles.foreach_get("vertices", t); me.loop_triangles.foreach_get("loops", tl)
    if me.uv_layers:
        me.uv_layers.active.data.foreach_get("uv", uv)
    return v.reshape(-1, 3), t.reshape(-1, 3), uv.reshape(-1, 2)[tl]


def slim(bpy, me, faces, worn=.24):
    """copy with about this many faces, edges rounded as by a river"""
    o = bpy.data.objects.new("slim", me)
    bpy.context.scene.collection.objects.link(o)
    o.modifiers.new("d", "DECIMATE").ratio = min(1.0, faces / len(me.polygons))
    s = o.modifiers.new("s", "SMOOTH")
    s.factor, s.iterations = .5, max(1, round(worn * math.sqrt(min(faces, len(me.polygons)))))
    q = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    return q


def mesh(bpy, name, v, f, uvs=(), smooth=True):
    me = bpy.data.meshes.new(name)
    n = f.shape[1]
    me.vertices.add(len(v)); me.vertices.foreach_set("co", np.asarray(v, np.float32).ravel())
    me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.astype(np.int32).ravel())
    me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, n, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.full(len(f), smooth))
    for k, u in enumerate(uvs):
        me.uv_layers.new(name="UV%d" % (k + 1)).data.foreach_set("uv", np.asarray(u, np.float32).ravel())
    me.update(calc_edges=True)
    return me


def cut_clean(bpy, w, t, u, y=0.0):
    """stone cut off at the front of the section, with a closed face"""
    import bmesh
    me = mesh(bpy, "cut", w, t, [u.reshape(-1, 2)])
    b = bmesh.new(); b.from_mesh(me)
    g = bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, y, 0), plane_no=(0, -1, 0), clear_outer=True)
    bmesh.ops.holes_fill(b, edges=[e for e in g["geom_cut"] if isinstance(e, bmesh.types.BMEdge)], sides=0)
    bmesh.ops.triangulate(b, faces=b.faces[:])
    b.to_mesh(me); b.free()
    r = arrays(me) if len(me.polygons) else None
    bpy.data.meshes.remove(me)
    return r


def lay_stones(bpy, models, places, eye=(14.0, 1.0), near=6.0, faces=(3200, 700), seed=3):
    """library rocks at the places, one body per model and distance from the eye  -> [(model, points, triangles, uv per corner)]"""
    r, got = np.random.default_rng(seed), {}
    small = {(i, far): arrays(slim(bpy, me, (*faces, 260)[far])) for i, me in enumerate(models) for far in (0, 1, 2)}
    for x, y, L, top in places:
        i, far = int(r.integers(len(models))), int(math.hypot(x - eye[0], y - eye[1]) > near)
        far = 2 if L < .23 and math.hypot(x - eye[0], y - eye[1]) > .6 * near else far
        v, t, u = small[i, far]
        a, b = v.min(0), v.max(0)
        w = (v - (a + b) / 2) * (L / float(max(b[0] - a[0], b[1] - a[1]))) * np.array([r.uniform(.85, 1.1), r.uniform(.85, 1.1), 1])
        q = r.uniform(0, 6.283)
        c, s = math.cos(q), math.sin(q)
        w = np.stack([w[:, 0] * c - w[:, 1] * s, w[:, 0] * s + w[:, 1] * c, w[:, 2]], 1)
        w[:, 2] *= min(1.0, (.09 + .36 * L) / max(np.ptp(w[:, 2]), 1e-3)) * r.uniform(.9, 1.15)                 # flat rather than upright
        top = min(top, (.13 if LINE is not None and not OVER and abs(y - float(line_y(x))) < float(half(x)) + .02 + .46 * L and TOP + 1 < x < FOOT else .03 * float(ends(x)) if OVER else .03 if TOP < x < FOOT - .4 else 0) + .85 * float(np.ptp(w[:, 2])))                       # a flat stone still sits in the bed
        w += np.array([x, y, float(concrete(x)) - float(dig(x, y)) + top - w[:, 2].max()])
        if w[:, 1].min() < Y0 and Y0 == 0:
            z = cut_clean(bpy, w, t, u)
            if z is None:
                continue
            w, t, u = z
        P = got.setdefault((i, far), [[], [], [], 0])
        P[0].append(w); P[1].append(t + P[3]); P[2].append(u); P[3] += len(w)
    return [(i, np.concatenate(p[0]), np.concatenate(p[1]), np.concatenate(p[2])) for (i, _), p in sorted(got.items())]


def ground_of(stones, B):
    """height of bed and stones together on the grid: every triangle is sampled finer than a cell"""
    Z, n = B.copy(), 4
    for _, v, t, _u in stones:
        p = v[t]
        for a in range(n + 1):
            for b in range(n + 1 - a):
                q = (p[:, 0] * a + p[:, 1] * b + p[:, 2] * (n - a - b)) / n
                i, j = ((q[:, 0] - X0) / DX).astype(int), ((q[:, 1] - Y0) / DX).astype(int)
                k = (i >= 0) & (i < NX) & (j >= 0) & (j < NY)
                np.maximum.at(Z, (j[k], i[k]), q[k, 2])
    return Z


# ---- the simulation
G = 9.81


def _side(h, un, ut, B, dx):
    """change of depth and of both momenta by the flow along axis 1"""
    e = h + B
    def lim(a):
        d = np.diff(a, axis=1)
        s = np.zeros_like(a)
        p, q = d[:, :-1], d[:, 1:]
        s[:, 1:-1] = np.where(p * q > 0, np.where(np.abs(p) < np.abs(q), p, q), 0)
        return s
    dry = h < 2e-3
    sh, se, su, st = (np.where(dry, 0, lim(q)) for q in (h, e, un, ut))
    hl, hr = np.maximum(h + sh / 2, 0)[:, :-1], np.maximum(h - sh / 2, 0)[:, 1:]                    # left and right of every face
    el, er = (e + se / 2)[:, :-1], (e - se / 2)[:, 1:]
    bl, br = el - hl, er - hr
    ul, ur, tl, tr = (un + su / 2)[:, :-1], (un - su / 2)[:, 1:], (ut + st / 2)[:, :-1], (ut - st / 2)[:, 1:]
    bs = np.maximum(bl, br)
    a, b = np.maximum(el - bs, 0), np.maximum(er - bs, 0)
    ca, cb = np.sqrt(G * a), np.sqrt(G * b)
    lo, hi = np.minimum(np.minimum(ul - ca, ur - cb), 0), np.maximum(np.maximum(ul + ca, ur + cb), 0)
    w = np.maximum(hi - lo, 1e-6)
    qa, qb = a * ul, b * ur
    f0 = (hi * qa - lo * qb + lo * hi * (b - a)) / w
    f1 = (hi * (qa * ul + G / 2 * a * a) - lo * (qb * ur + G / 2 * b * b) + lo * hi * (qb - qa)) / w
    f2 = np.where(f0 > 0, f0 * tl, f0 * tr)
    out = [np.zeros_like(h) for _ in range(3)]
    for o, f in ((out[0], f0), (out[2], f2)):
        o[:, :-1] -= f; o[:, 1:] += f
    out[1][:, :-1] -= f1 + G / 2 * (hl * hl - a * a)
    out[1][:, 1:] += f1 + G / 2 * (hr * hr - b * b)
    lft, rgt = h - sh / 2, h + sh / 2                                                              # weight of the water on the slope inside the cell
    out[1] -= G / 2 * (lft + rgt) * ((e + se / 2 - rgt) - (e - se / 2 - lft))
    out[1][:, 0] += G / 2 * h[:, 0] ** 2; out[1][:, -1] -= G / 2 * h[:, -1] ** 2                    # closed at the sides
    return [o / dx for o in out]


def flow_deep(Zall, log=print):
    """searches the flow whose water lies LEVEL above the concrete in the middle of the ramp, so OVER above the stones, then calculates it on 5 cm squares"""
    q, lie = 2.0, None
    for turn in range(4):
        H, U, V = flow(Zall, ((.10, 45.0),), q, .035, lambda *a: None)
        r = SIM[0], slice(int((-5 - X0) / DX), int((9 - X0) / DX))
        w = H[r] > .02
        lie = float(np.median((H + Zall)[r][w] - np.broadcast_to(concrete(gx)[r[1]], w.shape)[w]))
        log("search: %.2f m3/s puts the water %.0f cm above the concrete of the ramp (wanted %.0f)" % (q, 100 * lie, 100 * LEVEL))
        if abs(lie - LEVEL) < .01:
            break
        q *= (max(.03, lie - LEVEL + OVER) / OVER) ** -1.5
    out = flow(Zall, ((.10, 45.0), (.05, 14.0), (.025, 2.5)), q, .035, log)      # the last seconds on 2.5 cm: the shape of the water over each stone
    log("RESULT level water %.0f cm, %.0f cm over the stones: %.0f litres a second over %.0f m of width, %.0f l/s per metre of width; the sheet has %.0f l/s for the whole river" % (100 * LEVEL, 100 * OVER, 1000 * q, (SIM[0].stop - SIM[0].start) * DX, 1000 * q / ((SIM[0].stop - SIM[0].start) * DX), 1000 * Q))
    return out


def flow(Zall, seconds=((.05, 90.0), (.025, 8.0)), q=Q, rough=.028, log=print):
    """steady water over the ground -> depth, speed downstream, speed across, all on the whole field (level parts outside the simulated piece stand still)"""
    Z, x_, y_ = Zall[SIM], gx[SIM[1]], gy[SIM[0]]
    ny0, nx0 = Z.shape
    h = u = v = None
    for dx, T in seconds:
        k = round(dx / DX)
        B = Z.reshape(ny0 // k, k, nx0 // k, k).mean((1, 3)).astype(np.float32)
        X, Y = x_.reshape(-1, k).mean(1)[None], y_.reshape(-1, k).mean(1)[:, None]
        ny, nx = B.shape
        if h is None:
            h = np.where(X > FOOT, np.maximum(LEVEL - B, 0), np.where(X < TOP, np.maximum(DROP + LEVEL - B, 0), np.maximum(still(X) - B, 0))).astype(np.float32)      # starts full
            if LINE is not None and not OVER:                # the ramp starts dry beside its low channel
                h[(np.abs(Y - line_y(X)) > half(X) + .15) & (X > TOP) & (X < FOOT) & np.ones_like(h, bool)] = 0
            u, v = np.zeros_like(h), np.zeros_like(h)
        else:                                               # finer grid: same surface, same speed
            j, i = np.arange(ny) * h.shape[0] // ny, np.arange(nx) * h.shape[1] // nx
            e = np.where(h > 1e-3, h + old, -9)[j][:, i]
            h = np.maximum(e - B, 0).astype(np.float32); u, v = u[j][:, i], v[j][:, i]
        old = B
        src = ((X < TOP - 1.5) & (Y > Y0) & (B < DROP + LEVEL)).astype(np.float32)
        src *= q / (src.sum() * dx * dx)
        out = X[0] > FOOT + 1.8                             # the level part goes on: its surface stays 15 cm above the concrete
        t, n = 0.0, 0
        while t < T:
            c = float((np.maximum(np.abs(u), np.abs(v)) + np.sqrt(G * h)).max())
            dt = min(.42 * dx / c, T - t + 1e-6)
            h1, m1, k1 = h, h * u, h * v
            for stage in (0, 1):
                a, b, c_ = _side(h, u, v, B, dx)
                d, e_, f = (o.T for o in _side(h.T, v.T, u.T, B.T, dx))
                H = np.maximum(h + dt * (a + d + src), 0)
                M, K = h * u + dt * (b + f), h * v + dt * (c_ + e_)
                if stage:
                    H, M, K = (h1 + H) / 2, (m1 + M) / 2, (k1 + K) / 2
                w = H > 5e-4
                hs = np.maximum(H, 5e-4)
                u, v = np.where(w, M / hs, 0), np.where(w, K / hs, 0)
                if stage:                                   # drag of the rough ground
                    s = 1 / (1 + dt * G * rough ** 2 * np.hypot(u, v) / (hs * np.cbrt(hs)))
                    u, v = u * s, v * s
                h, u, v = H.astype(np.float32), np.clip(u, -3, 3).astype(np.float32), np.clip(v, -3, 3).astype(np.float32)
            h[:, out] = np.maximum(LEVEL - B[:, out], 0)
            t += dt; n += 1
        r = (X[0] > -6) & (X[0] < 10)
        thru, sp = float((h * u)[:, r].sum() * dx / r.sum()), np.hypot(u, v)[:, r]
        wet = h[:, r] > .01
        log("flow, %.0f mm grid: %d steps, %.0f s of water; over the ramp %.1f l/s (wanted %.1f), middle depth %.1f cm, middle speed %.2f m/s, fastest %.2f" % (dx * 1000, n, T, thru * 1000, q * 1000, 100 * np.median(h[:, r][wet]), np.median(sp[wet]), np.percentile(sp[wet], 99)))
    if abs(thru - q) > .2 * q:
        log("FLAG the flow over the ramp is not steady")
    k = round(dx / DX)
    if k > 1:                                                # back to the fine squares: height and speed between the middles of the coarse ones
        def fine(a):
            for ax in (0, 1):
                p = np.clip((np.arange(a.shape[ax] * k) + .5) / k - .5, 0, a.shape[ax] - 1.001)
                i, f = p.astype(int), (p % 1).astype(np.float32)
                f = f[:, None] if ax == 0 else f
                a = np.take(a, i, ax) * (1 - f) + np.take(a, i + 1, ax) * f
            return a
        w = (h > .005).astype(np.float32)
        a, b = soft((h + B) * w, .8), soft(w, .8)            # a dry square takes the height of its wet neighbours
        e = np.where(w > 0, h + B, np.where(b > .05, a / np.maximum(b, .05), B - .01))
        h, u, v = np.maximum(fine(e) - Z, 0).astype(np.float32), fine(u), fine(v)
        ny0, nx0 = Z.shape
    pool = (gx < TOP) | (gx > FOOT)
    H = np.where(pool[None], np.maximum(still(gx)[None] - Zall, 0), 0).astype(np.float32)
    H = np.where(pool[None], H, np.maximum((still(gx)[None] if OVER else LEVEL) - Zall, 0)).astype(np.float32)       # the level water reaches up between the lowest stones
    U, V = np.zeros_like(H), np.zeros_like(H)
    m = (sst(0, 40, np.minimum(np.arange(nx0), np.arange(nx0)[::-1]))[None] * np.ones((ny0, 1))).astype(np.float32)      # the last metre goes over into the still water
    s = 1.0 if OVER else sst(0, 40, np.arange(ny0)[::-1] if CUT else np.minimum(np.arange(ny0), np.arange(ny0)[::-1]))[:, None]
    if OVER:                                                 # the whole river moves, also beyond the simulated part
        U[:, pool] = (q / (ny0 * DX) / np.maximum(H, .1))[:, pool]
    m = np.where(pool[SIM[1]][None], m * s, 1).astype(np.float32)
    for A, a in ((H, h), (U, u), (V, v)):
        A[SIM] = A[SIM] * (1 - m) + a * m
    return H, U, V


def surface(h, Z, wet=2e-3):
    """height of the water; carried on under stones and banks, so the edge is cut by the real stone, not by the grid"""
    w = (h > wet).astype(np.float32)
    e0 = still(gx)[None].astype(np.float32)                  # work on the difference to the plain level, so the fall of the ramp is not smeared
    e = np.where(w > 0, h + Z - e0, 0).astype(np.float32)
    out, done = e.copy(), w > 0
    for s in (1.5, 4, 10, 30):
        a, b = soft(e, s), soft(w, s)
        k = ~done & (b > .02)
        out[k] = (a / np.maximum(b, 1e-6))[k]; done |= k
    out[~done] = -.05
    return out + e0


WINDY = 1.0                                                  # more = stronger wind waves, fewer calm places
WIND = 24.0                                                  # degrees from the river's direction towards the left bank; our choice, no wind data behind it


def waves(seed, lo, hi, to=WIND, focus=3.0, shape=None, d=DX):
    """field of short-crested waves lo to hi metres long that run towards `to` degrees; focus: higher = straighter crests; steepness 1"""
    shape = shape or (NY, NX)
    ky, kx = np.fft.fftfreq(shape[0], d)[:, None], np.fft.rfftfreq(shape[1], d)[None]
    k = np.maximum(np.hypot(kx, ky), 1e-6)
    a = math.radians(to)
    c = np.abs(kx * math.cos(a) + ky * math.sin(a)) / k
    s = k ** -2.0 * sst(1 / hi * .8, 1 / hi * 1.1, k) * sst(1 / lo * 1.2, 1 / lo * .9, k) * c ** (2 * focus)
    z = np.fft.irfft2(np.fft.rfft2(np.random.default_rng(seed).standard_normal(shape)) * s, shape)
    y, x = np.gradient(z, d)
    return (z / math.sqrt((x * x + y * y).mean())).astype(np.float32)


# ONE WATER FOR EVERY RENDER.  Aras 31 Dec 2026: "update all waters to be created in the same way so renders looks a like troughout the every single render"
WATER = dict(swallow=(1.30, .86, 1.08), scatter=(.034, .044, .042), index=1.333)      # light swallowed and scattered back per metre, red green blue; index as in the river picture Aras liked on 31 Dec (15:40, 15:50); 1.37 = a bit more reflection, waits for the choice between two pictures


SKY_CONTRAST = 1.5                                           # Aras 1 Jan 2027: "Stronger clouds in the mirror"; the index of the water stays 1.333


def mirror_sky(a, contrast=None, up_is_last=True):
    """the sky picture that the water mirrors: clouds brighter, blue darker, the middle brightness and the colours stay.  a: linear light (rows, columns, 3 or 4), a whole round sky with the horizon in the middle row;
    up_is_last: rows as Blender's image.pixels gives them (sky = second half); False for pictures with the sky on top.  -> new array; the half below the horizon is unchanged.
    Use it for the picture in the "Visible Environment" only, never for the sky that gives the light.  That environment also serves the camera and glass: where sky is in the picture it gets the contrast too"""
    c = SKY_CONTRAST if contrast is None else contrast
    a = np.array(a, np.float32); h = len(a) // 2; s = a[h:] if up_is_last else a[:len(a) - h]
    Y = np.maximum(s[..., :3] @ np.array([.2126, .7152, .0722], np.float32), 1e-6)
    s[..., :3] *= np.clip((Y / np.median(Y)) ** (c - 1), .4, 2.5)[..., None]
    return a


PRO_FILE = r"D:\Bergama\cached\water_pair\result\pro_water.json"      # result of the Pro Particles calculation; "use" in it is true only when the calculation passed its checks


def pro_load():
    """the calculated waves (moments, rows, columns), where they are open water, size of a cell; None = our own water.  BGA_PRO_WATER = another json, or 0 = off"""
    import json, os
    p = os.environ.get("BGA_PRO_WATER") or PRO_FILE
    if p == "0" or not os.path.isfile(p):
        return None
    try:
        with open(p, encoding="utf-8") as f:
            J = json.load(f)
        if J.get("use") is not True:
            print("water: our own (%s)" % J.get("why", "")); return None
        z = np.load(J["file"])
        PRO_HOW.update({k: float(J[k]) for k in PRO_HOW if k in J})
        return np.asarray(z["h"], np.float32), np.asarray(z["ok"], bool), float(z["d"])
    except Exception as e:
        print("water: our own (result not readable: %s)" % e); return None


PRO_HOW = dict(piece=1.0, height=1.0, fill=1.0, long=1.0)    # side of a piece in metres; factor on the calculated heights, below 1 on slower water; share of our short waves that fills missing steepness; share of our long waves.  The json of a result can set them
PRO_DATA = pro_load()
PRO = PRO_DATA is not None                                   # True = the calculated waves are in use; the edge blocks ask for it


def pro_relief(shape, d, to):
    """waves calculated by Pro Particles, height in metres, laid over any size: pieces of the calculated patch overlap, each from another place and moment, turned to the current.  to: direction of the current, degrees.  None = no usable result, then our own water"""
    global PRO
    if not PRO:
        return None
    try:
        h, ok, pd = PRO_DATA
        h = (h - (np.where(ok, h, 0).sum(1) / np.maximum(ok.sum(0), 1))[:, None]).astype(np.float32)      # without the wave that stands straight across the whole box: laid side by side it drew lines over the river (2 Jan 2027)
        S = np.pad(ok.astype(np.int64).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
        n = min(int(PRO_HOW["piece"] / pd), min(ok.shape) - 1)      # side of a piece in cells, less if the clear water is smaller
        while n * pd > .5:
            full = S[n:, n:] - S[:-n, n:] - S[n:, :-n] + S[:-n, :-n] == n * n
            if full.sum() >= 20 and np.ptp(np.nonzero(full.any(0))[0]) >= .4 * n:      # enough different places along the flow, else the same wave comes back every half piece
                break
            n = int(n * .92)
        else:
            raise ValueError("no clear piece of 0.5 m")
        at = np.argwhere(full)
        if d > 1.5 * pd:
            h = np.stack([soft(q, .5 * d / pd) for q in h])
        a, L, R = math.radians(to), (n - 2) * pd, np.random.default_rng(5)
        y, x = np.mgrid[0:shape[0], 0:shape[1]].astype(np.float32) * d
        u, v = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
        out, power = np.zeros(shape, np.float32), np.zeros(shape, np.float32)
        for ov in (0, .5):
            slip = R.random(64).astype(np.float32)           # every row of pieces starts somewhere else, like bricks: waves across the flow cannot line up
            for ou in (0, .5):
                V = v / L + ov
                iv = np.floor(V).astype(int)
                U = u / L + ou + slip[iv % 64]
                iu = np.floor(U).astype(int)
                U, V = U - iu, V - iv
                w = (np.sin(math.pi * U) * np.sin(math.pi * V)) ** 2
                pick, when = R.integers(len(at), size=(64, 64)), R.integers(len(h), size=(64, 64))
                k, t = at[pick[iv % 64, iu % 64]], when[iv % 64, iu % 64]
                r, c = k[..., 0] + V * (n - 2), k[..., 1] + U * (n - 2)
                r0, c0 = r.astype(int), c.astype(int)
                fr, fc = r - r0, c - c0
                q = (h[t, r0, c0] * (1 - fc) + h[t, r0, c0 + 1] * fc) * (1 - fr) + (h[t, r0 + 1, c0] * (1 - fc) + h[t, r0 + 1, c0 + 1] * fc) * fr
                out += (w * q).astype(np.float32); power += (w * w).astype(np.float32)
        out /= np.sqrt(np.maximum(power, 1e-6))              # same wave height where pieces overlap
        if not np.isfinite(out).all():
            raise ValueError("holes in the result")
        print("water: Pro Particles, pieces of %.2f m, %d moments" % (L, len(h)))
        return PRO_HOW["height"] * (out - out.mean())
    except Exception as e:
        PRO = False
        print("water: our own (result not usable: %s)" % e); return None


def straight_lines(a, d, long=6.0):
    """check for joints that show: the bend of the surface averaged along straight lines `long` metres long, as a share of its usual bend -> (spread, strongest line), the worse of across and along the flow.
    Made-up waves with a line every half piece gave up to .44 and 2.65, without lines up to .29 and 1.43, our own water .21 and 1.20; more than .32 or 1.6 = not for use"""
    n, out = int(long / d), []
    for q in (a, a.T):
        g = np.gradient(np.gradient(q, d)[1], d)[1]
        m = g[:len(g) // n * n].reshape(-1, n, g.shape[1]).mean(1)
        out.append((float(m.std() / g.std()), float(np.abs(m).max() / g.std())))
    return tuple(map(max, zip(*out)))


def wind_relief(shape=None, d=DX, to=WIND, seed=20):
    """light wind on the water, height in metres: waves of one direction in gusts, smooth water between"""
    gust = min(.10 * WINDY ** 2, .5) + .90 * sst(-.25, 1.25, noise(seed + 3, 2.4, shape, d, 1.6) + .35 * noise(seed + 7, .7, shape, d, 1.6))
    short, long_ = WINDY * .060 * waves(seed, .075, .32, to, shape=shape, d=d) * gust, WINDY * .014 * waves(seed + 2, .45, 1.3, to, focus=1.5, shape=shape, d=d)
    pro = pro_relief(short.shape, d, to - WIND)
    if pro is None:
        return short + long_
    pro = pro * gust                                         # true height where the water is lively, a tenth in calm places: laid evenly over 24 m it looked like a fabric (edge block 1, 31 Dec)
    steep = lambda q: sum(float((g * g).mean()) for g in np.gradient(q, d))
    long_ = PRO_HOW["long"] * long_
    k = PRO_HOW["fill"] * math.sqrt(max(0.0, 1 - steep(pro) / max(steep(short), 1e-12)))      # our short waves only fill up what the calculated ones lack in steepness, else the water looks pale; our long waves always stay, wide views live from them
    print("water: cell %.3f m, steepness calculated %.3f, our short waves %.3f x %.2f, long %.3f" % (d, math.sqrt(steep(pro)), math.sqrt(steep(short)), k, math.sqrt(steep(long_))))
    return (pro + k * short + long_).astype(np.float32)


def open_water(shape, d, flow=(1.0, 0.0), solid=None, speed=None, mean=.80, seed=20):
    """surface of open river water where no flow simulation runs, height in metres, rows along y.  No Blender needed.
    shape, d: rows and columns, size of a cell;  flow: direction of the current (x, y);  solid: share of each cell that is stone 0 to 1, square field, or None: then no waves behind stones;  speed: map of the speed, middle 1;  mean: metres a second (look choice)"""
    e = wind_relief(shape, d, math.degrees(math.atan2(flow[1], flow[0])) + WIND, seed)
    if solid is not None and np.any(solid):
        import bergama_water_current_v1 as CU
        k = math.hypot(*flow)
        e = e + CU.standing(np.asarray(solid, np.float32), shape[0] * d, (flow[0] / k, flow[1] / k), np.ones(shape, np.float32) if speed is None else speed, mean)
    return e.astype(np.float32)


def river_sheet(lev, at, flow, aim, most=110000, wide=None):
    """open_water() as a mesh for a place of the site file.  lev: level per square (nan = no water), at: middle x, y and size of a square;  aim: direction of the camera, radians.  Squares a third as large near the camera, inside the picture (at most 9 x `most`);  wide: level further away in squares of 30 cm, or None -> (points, faces of four)"""
    M, (cx, cy, D) = len(lev), at
    d, N = D / 3, 3 * M + 1
    wave = open_water((N, N), d, flow=tuple(flow))
    y, x = np.mgrid[0:M, 0:M]; x, y = (x + .5 - M / 2) * D, (y + .5 - M / 2) * D
    has, far = ~np.isnan(lev), np.hypot(x, y)
    seen = has & (np.abs((np.arctan2(y, x) - aim + math.pi) % (2 * math.pi) - math.pi) < .85)
    r = np.sort(far[seen])[min(seen.sum(), most) - 1] if seen.any() else 0
    V, F, n, wave3 = [], [], 0, soft(wave, 1.5)
    if wide is not None:                                     # beyond the field: longer waves only, as steep as near by; both mixed over the last 15 m, the change along one line looked like an edge (n6_whole, 2 Jan)
        L, far_d = len(wide), .3
        steep = lambda a, q: float(np.sqrt(np.mean(np.gradient(a, q, axis=0) ** 2 + np.gradient(a, q, axis=1) ** 2)))
        long_ = waves(seed=31, lo=.75, hi=3.0, to=math.degrees(math.atan2(flow[1], flow[0])) + WIND, focus=1.5, shape=(L + 1, L + 1), d=far_d)
        long_ = long_ * min(.045 * WINDY, steep(wave3, d) / max(steep(long_, far_d), 1e-6))
        g = ((np.arange(N) - N / 2 + .5) * d) / far_d + L / 2; g0 = np.clip(g.astype(int), 0, L - 1); k = (g - g0).astype(np.float32)
        a = long_[g0] * (1 - k[:, None]) + long_[g0 + 1] * k[:, None]; a = a[:, g0] * (1 - k) + a[:, g0 + 1] * k
        q = (np.arange(N) - N / 2 + .5) * d; end = M * D / 2; b = np.clip((np.hypot(q[:, None], q[None]) - end + 15) / 14.5, 0, 1); b = (b * b * (3 - 2 * b)).astype(np.float32)
        wave, wave3 = wave * (1 - b) + a * b, wave3 * (1 - b) + a * b
    for step, on, w in ((1, seen & (far <= r), wave), (3, has & ~(seen & (far <= r)), wave3)):
        j, i = np.nonzero(on)
        if not len(j):
            continue
        z, j, i = lev[j, i], 3 * j, 3 * i
        if step == 1:
            o = np.array([(a, b) for a in range(3) for b in range(3)])
            j, i, z = (j[:, None] + o[:, 0]).ravel(), (i[:, None] + o[:, 1]).ravel(), np.repeat(z, 9)
        q = j * N + i
        use, f = np.unique(np.stack([q, q + 1 * step, q + step * N + step, q + step * N], 1), return_inverse=True); f = f.reshape(-1, 4)
        h = np.zeros(len(use), np.float32); h[f.ravel()] = np.repeat(z, 4)
        V.append(np.stack([cx + (use % N - N / 2 + .5) * d, cy + (use // N - N / 2 + .5) * d, h + w.ravel()[use]], 1)); F.append(f + n); n += len(use)
    if wide is not None:
        M, D = L, far_d
        y, x = np.mgrid[0:M, 0:M]; x, y = (x + .5 - M / 2) * D, (y + .5 - M / 2) * D
        j, i = np.nonzero(~np.isnan(wide) & (np.hypot(x, y) > len(lev) * at[2] / 2 - .3) & (np.abs((np.arctan2(y, x) - aim + math.pi) % (2 * math.pi) - math.pi) < 1.2))
        if len(j):
            w = long_
            q = j * (M + 1) + i
            use, f = np.unique(np.stack([q, q + 1, q + M + 2, q + M + 1], 1), return_inverse=True); f = f.reshape(-1, 4)
            h = np.zeros(len(use), np.float32); h[f.ravel()] = np.repeat(wide[j, i], 4)
            V.append(np.stack([cx + (use % (M + 1) - M / 2) * D, cy + (use // (M + 1) - M / 2) * D, h + w.ravel()[use]], 1)); F.append(f + n)
    return np.concatenate(V).astype(np.float32), np.concatenate(F).astype(np.int32)


def along(a, u, v, n=14):
    """the field a smeared along the calculated current, n cells each way: streaks that bend with the water"""
    y0, x0 = np.mgrid[0:NY, 0:NX].astype(np.float32)
    at = lambda A, y, x: A[np.clip(y, 0, NY - 1).astype(int), np.clip(x, 0, NX - 1).astype(int)]
    s = np.maximum(np.hypot(u, v), 1e-3)
    p, q, out = v / s, u / s, a.copy()
    for way in (1, -1):
        y, x = y0, x0
        for _ in range(n):
            y, x = y + way * at(p, y, x), x + way * at(q, y, x)
            out += at(a, y, x)
    return out / (2 * n + 1)


def ripples(h, u, v, seed=20, calm_=1.0, quick_=1.0, stir=1.0):
    """fine relief the shallow water model leaves out, height in metres.  Aras 28 Dec: "getting that flowing motion right might be more crucial or getting that winds blowing above the water right"
    wind: waves of one direction, in gusts, smooth water between; steepness .06 in a gust (Cox and Munk 1954 give about .11 for 2 m/s at sea, a sheltered river has less).  current: streaks along the calculated flow and short waves across it.  All steepness is our choice"""
    sp = soft(np.hypot(u, v) * (h > .004), 2)
    run, drift = (sst(.35, .80, sp), sst(.03, .25, sp)) if OVER else (sst(.10, .32, sp), sst(.015, .10, sp))

    def steep(a, s):
        y, x = np.gradient(a, DX)
        return a * s / math.sqrt((x * x + y * y).mean())
    wind = wind_relief(seed=seed)
    uf, vf = soft(u, 6), soft(v, 6)
    us, vs = swirl(uf, vf)
    streak = steep(along(noise(seed + 8, .05), us, vs, 22), .055)
    quick = (steep(along(noise(seed + 4, .05), uf, vf, 5), .10) + .06 * waves(seed + 5, .08, .25, to=0, focus=1.0)) * (.45 + .9 * sst(.2, .6, sp))
    level = 1 - .7 * sst(.60 * LEVEL, .93 * LEVEL, h)        # the deep level water carries softer traces of the current
    return ((calm_ * wind * (1 - .8 * run) + quick_ * (quick * run * level * stir + streak * drift * (1 - run))) * sst(0, .02, h)).astype(np.float32)


def swirl(uf, vf, seed=20, much=.75):
    """the current with slow swirls: the water model is too even for them (Aras's photos, 28 Dec 23:48 UTC)"""
    ey, ex = np.gradient(noise(seed + 30, 1.5) + .45 * noise(seed + 31, .6), DX)
    s = much * np.hypot(uf, vf) / math.sqrt((ey * ey + ex * ex).mean())
    return uf + s * ey, vf - s * ex


def stone_water(places, E, Z, B, h, u, v, log=print):
    """what every single stone does to the water above it.  Aras 29 Dec 00:58 UTC on version 13: "these should be triggered by stones underneath and according to the specs of the stone that effect would be changing"
    measured per stone: d = water over its top, U = speed there, Fr = U / sqrt(g d).  Hydraulic jump (Belanger): depth behind d2 = d/2 (sqrt(1 + 8 Fr^2) - 1), so the step is d2 - d
      deep under or slow  -> only the smooth swell of the calculation;   Fr about 1  -> standing waves behind it, 2 pi U^2 / g apart;   Fr above about 1.2 and a real step  -> it breaks: foam as wide as the stone, longer with a higher step
      top out of the water  -> foam only where quick water parts at its sides
    -> relief of the standing waves in metres, foam source 0 to 1.3, seconds that foam lives, how restless the water is 0 to 1"""
    W, A, A2, T = (np.zeros_like(h) for _ in range(4))
    life, sp, kind = np.full_like(h, .3), np.hypot(u, v), [0, 0, 0, 0]
    us, vs, fray = soft(u, 3), soft(v, 3), noise(91, .14) + .6 * noise(92, .05)
    for x, y, L, _ in places:
        j, i, n = int((y - Y0) / DX), int((x - X0) / DX), max(2, int(.36 * L / DX))
        m = int((1.5 * L + 1.6) / DX)
        if L < .2 or not (n <= j < NY - n and m <= i < NX - m):
            continue
        a = slice(j - n, j + n + 1), slice(i - n, i + n + 1)
        q, w = np.unravel_index(np.argmax(Z[a]), Z[a].shape)
        jt, it = j - n + q, i - n + w                       # its top
        zt = float(Z[jt, it]); d = float(E[a][Z[a] > zt - .04].mean()) - zt
        U = float(np.percentile(sp[a], 85)); c, s = float(us[a].mean()), float(vs[a].mean()); k = math.hypot(c, s)
        if k < .08 or U < .3 or zt - float(B[jt, it]) < .08:
            kind[0] += 1; continue
        c, s = c / k, s / k
        out = d < .012
        d = max(d, .03)
        Fr = U / math.sqrt(G * d); d2 = d / 2 * (math.sqrt(1 + 8 * Fr * Fr) - 1); step = max(d2 - d, 0)
        hard = .45 * float(sst(.7, 1.5, U)) if out else float(sst(1.15, 1.75, Fr) * sst(.018, .09, step))
        b = slice(max(j - m, 0), min(j + m, NY)), slice(max(i - m, 0), min(i + m, NX))
        yy, xx = np.mgrid[b]
        yy, xx = (yy - jt) * DX, (xx - it) * DX
        S, C = xx * c + yy * s, -xx * s + yy * c             # metres downstream of the top, metres beside it
        wide = .40 * L
        lam = min(max(2 * math.pi * U * U / G, .16), 1.1)
        high = 0 if out else min(.40 * step, .045 * lam) * float(sst(.75, 1.05, Fr))
        q = S - .25 * L + .35 * np.abs(C)                    # crests lie across the current and bend back at the ends
        W[b] += high * np.cos(2 * math.pi * (q / lam - .5)) * np.exp(-np.maximum(q, 0) / (1.3 * lam)) * sst(-.05, .12 * lam + .02, q) * np.exp(-(C / (wide + .18 * np.maximum(S, 0))) ** 2)
        if hard > .03:
            far = .15 * L + (1.2 * L if out else 2.2 * d2)   # the roller
            C, S1 = C * (1 + .30 * fray[b]), S + .10 * L * fray[b]                # torn outline, no even band
            edge = np.exp(-((np.abs(C) - (1.05 * wide if out else 0)) / (.10 if out else wide * .80)) ** 4)
            new = 1.3 * hard * edge * sst(-.02 if out else .16 * L, .30 * L + .03, S1) * sst(far, .30 * far, S1)
            if not out:                                      # the water falls off the stone, then rises in a roller: stone, drop, foam in this order
                W[b] += hard * min(step, .10) * np.exp(-(C / wide) ** 4) * (.38 * np.exp(-((S - .22 * L - .5 * far) / (.32 * far)) ** 2) - .50 * np.exp(-((S - .22 * L) / (.13 * L + .02)) ** 2))
            on = new > A[b]
            A[b] = np.where(on, new, A[b]); life[b] = np.where(on & (new > .02), .22 + 1.0 * hard, life[b])
        T[b] = np.maximum(T[b], float(sst(.4, 1.3, Fr if not out else 1.2 * U)) * np.exp(-(C / (wide * 1.3 + .15 * np.maximum(S, 0))) ** 2) * sst(-.4 * L, 0, S) * np.exp(-np.maximum(S, 0) / (1.2 * L + 3 * step)))
        kind[3 if hard > .15 and not out else 2 if high > .004 else 1] += 1
    log("stones and water: %d break into foam, %d carry standing waves, %d only bend the surface, %d lie in slow water" % (kind[3], kind[2], kind[1], kind[0]))
    ok = (h > .006).astype(np.float32)
    return (np.clip(W, -.055, .05) * sst(.02, .08, h)).astype(np.float32), (A * ok).astype(np.float32), life.astype(np.float32), T.astype(np.float32)


def foam(h, u, v, src, life, seed=40):
    """white water as in a real stream -> (film on the surface 0 to 1, cloud of air bubbles below it 0 to 1).  Aras 29 Dec 00:31 UTC on version 12: "these foams and how they are acting is not realistic"
    src, life from stone_water(): air gets in only behind a stone the water breaks over; from there it drifts with the calculated current and thins out, sooner behind a small step; old foam tears into streaks along the current"""
    sp = np.hypot(u, v)
    brake = np.maximum(-(np.gradient(u, DX, axis=1) + np.gradient(v, DX, axis=0)), 0)
    a = soft((src * (.45 + .55 * sst(.3, 2.5, soft(brake.astype(np.float32), 1.5)))).astype(np.float32), 1) * (.75 + .25 * sst(-.6, .9, noise(seed, .10)))      # every source belongs to one stone; strongest where the calculation brakes
    uf, vf = swirl(soft(u, 2), soft(v, 2), much=.45)
    y, x = np.mgrid[0:NY, 0:NX].astype(np.float32)
    near = lambda A: A[np.clip(y, 0, NY - 1).astype(int), np.clip(x, 0, NX - 1).astype(int)]
    f, T, k = a.copy(), np.zeros_like(a), 2.0                # k = squares per step
    old = a * 0
    for _ in range(44):                                     # 2.2 m upstream along the current: what it brings from there
        s = np.maximum(near(np.hypot(uf, vf)), .08)
        p, q = near(vf) / s, near(uf) / s
        y -= k * p; x -= k * q
        T += k * DX / s
        g = near(a) * np.exp(-T / near(life))
        old += g * T; f += g * .30
    age = old / np.maximum(f, .02)
    thread = along(noise(seed + 2, .035), uf, vf, 16)
    thread = thread / thread.std()                           # streaks that bend with the current
    lumps = .6 * noise(seed + 3, .09) + .4 * noise(seed + 4, .035)
    age = np.clip(age / .5, 0, 1)
    c = f * (1 + (.45 + .5 * age) * thread + .30 * lumps * (1 - age))
    film = sst(.18, 1.05, c) * (h > .003)
    return soft(film.astype(np.float32), .5), np.clip(soft(np.minimum(a * 1.2 + .25 * f, 1.2), 3), 0, 1) * sst(.03, .10, h)


def water_sheet(bpy, E, Z, low=.45, eye=None, near=6.0):
    """the water: surface with ripples plus walls down into the ground at its outline (the cut face of the section too).  No floor: light always meets the bed first.  UV1 = share of the field.
    eye: beyond near metres from it the squares are 5 cm instead of 2.5 (the card has 8 GB)"""
    keep = soft(((E - Z) > -.03).astype(np.float32), 2) > .08
    keep = keep[1:, 1:] | keep[:-1, 1:] | keep[1:, :-1] | keep[:-1, :-1]
    keep = np.pad(keep, ((0, 1), (0, 1)))                    # as many squares as points, the last row and column empty
    E, left, S_ = E.copy(), keep.copy(), []
    for k in (2,) if eye else ():
        b = left.reshape(NY // k, k, NX // k, k).all((1, 3))
        cy, cx = gy.reshape(-1, k).mean(1)[:, None], gx.reshape(-1, k).mean(1)[None]
        b &= np.hypot(cx - eye[0], cy - eye[1]) > near * k / 2
        b &= ~((cx > TOP) & (cx < FOOT + 1.5) & (np.abs(cy - line_y(cx)) < half(cx) + .5) | (OVER > 0) & (np.hypot(cx - eye[0], cy - eye[1]) < 2 * near))      # the running line keeps its fine ripples
        left &= ~np.repeat(np.repeat(b, k, 0), k, 1)
        j, i = (a * k for a in np.nonzero(b))
        for n in range(1, k):                               # points in the middle of a long edge lie on it, so no gap opens beside small squares
            f = n / k
            for a, c in (((j, i), (j, i + k)), ((j + k, i), (j + k, i + k)), ((j, i), (j + k, i)), ((j, i + k), (j + k, i + k))):
                E[a[0] + (c[0] - a[0]) * n // k, a[1] + (c[1] - a[1]) * n // k] = E[a] * (1 - f) + E[c] * f
        q = j * NX + i
        S_.append(np.stack([q, q + k, q + k * NX + k, q + k * NX], 1))
    j, i = np.nonzero(left)
    q = j * NX + i
    S_.append(np.stack([q, q + 1, q + NX + 1, q + NX], 1))
    use, F = np.unique(np.concatenate(S_), return_inverse=True)
    F = F.reshape(-1, 4)
    at = lambda q: np.stack([gx[q % NX], np.where(q < NX, Y0, gy[q // NX]), E.ravel()[q]], 1)      # the first row lies exactly in the cut
    V, n = at(use), len(use)
    p = np.pad(keep, 1)
    r = []                                                   # outline, always in small squares
    for (dj, di), (a, b) in (((-1, 0), (0, 1)), ((0, 1), (1, NX + 1)), ((1, 0), (NX + 1, NX)), ((0, -1), (NX, 0))):
        j, i = np.nonzero(keep & ~p[1 + dj:1 + dj + NY, 1 + di:1 + di + NX])
        rim = (j == 0) | (j == NY - 2) | (i == 0) | (i == NX - 2)      # walls only at the rim of the field; at a stone the sheet ends inside the stone, a wall there showed as a pale cut below the water
        r.append(np.stack([j * NX + i + a, j * NX + i + b], 1)[rim])
    r = np.concatenate(r)
    k = len(r)
    W = at(r.ravel())                                 # own points for the walls, so the edge stays sharp
    D = W.copy(); D[:, 2] = np.maximum(D[:, 2] - low, concrete(D[:, 0]) - .02)
    a = n + 2 * np.arange(k)
    A = np.concatenate([F, np.stack([a + 1, a, a + 2 * k, a + 2 * k + 1], 1)])
    P = np.concatenate([V, W, D])
    me = mesh(bpy, "river_water", P, A, [(P[A.ravel(), :2] - (X0, Y0)) / (NX * DX, NY * DX)])
    me.polygons.foreach_set("use_smooth", np.arange(len(A)) < len(F))
    return me


def sheet_part(bpy, name, E, on, lift=.0015):
    """thin film on the water where `on` is true, for foam.  UV1 as the water"""
    k = on[1:, 1:] | on[:-1, 1:] | on[1:, :-1] | on[:-1, :-1]
    j, i = np.nonzero(k)
    q = j * NX + i
    use, F = np.unique(np.stack([q, q + 1, q + NX + 1, q + NX], 1), return_inverse=True)
    F = F.reshape(-1, 4)
    V = np.stack([gx[use % NX], gy[use // NX], E.ravel()[use] + lift], 1)
    return mesh(bpy, name, V, F, [(V[F.ravel(), :2] - (X0, Y0)) / (NX * DX, NY * DX)])


def bed_sheet(bpy, B, step=2):
    """bed and mortar as a surface; UV1 in metres, UV2 as wet_uv()"""
    j, i = np.mgrid[0:NY - step:step, 0:NX - step:step]
    n, m = j.shape
    jj, ii = np.arange(0, (n + 1) * step, step).clip(0, NY - 1), np.arange(0, (m + 1) * step, step).clip(0, NX - 1)
    V = np.stack([*np.meshgrid(gx[ii], gy[jj]), B[jj][:, ii] + .002], -1).reshape(-1, 3)
    V[:m + 1, 1] = Y0
    q = (np.arange(n)[:, None] * (m + 1) + np.arange(m)).ravel()
    F = np.stack([q, q + 1, q + m + 2, q + m + 1], 1)
    return mesh(bpy, "river_bed", V, F, [V[F.ravel(), :2], wet_uv(V)[F.ravel()]])


def wet_uv(v, level=None):
    """second picture place: along = place on the ground, up = height above the water, -25 to +25 cm"""
    L = still(v[:, 0]) if level is None else level[np.clip(((v[:, 1] - Y0) / DX).astype(int), 0, NY - 1), np.clip(((v[:, 0] - X0) / DX).astype(int), 0, NX - 1)]
    x, y = v[:, 0], v[:, 1]
    return np.stack([x * .31 + y * .47 + .12 * np.sin(3.1 * x + 1.7 * np.sin(2.3 * y)) + .10 * np.sin(4.7 * y + 1.9 * np.sin(2.9 * x)), np.clip((v[:, 2] - L) / .5 + .5, .01, .99)], 1)


def wet_picture(aged, n=1024, m=256, seed=9, spots=0.0):
    """gain on the colour of stones and bed, rows from low: wet and dark up to an uneven line above the water.  aged: silt and a thin film of algae below the water"""
    r = np.random.default_rng(seed)
    x, z = np.arange(n) / n * 2 * np.pi, ((np.arange(m) + .5) / m - .5) * .5
    wave = lambda lo, hi, p: sum(np.sin(f * x + r.uniform(0, 6.28)) / f ** p for f in range(lo, hi))
    e, a = wave(3, 60, .6), wave(2, 40, .5)
    e, a = np.clip(e / e.std(), -1.1, 1.1), a / a.std()
    dry = sst(0, .035, z[:, None] - (.045 + .018 * e[None]))
    c = np.array([.50, .50, .52]) * (1 - dry)[..., None] + dry[..., None]
    if aged:
        under = sst(.012, -.03, z)[:, None] * (.35 + .65 * sst(-1.2, .9, a[None] + 6 * z[:, None]))
        film = np.array([.60, .66, .36])
        c = c * (1 - under[..., None]) + c * film * under[..., None]
    c = c * np.clip(1 + spots * a, .5, 1.5)[None, :, None]
    return c.astype(np.float32), (1 - .72 * (1 - dry)).astype(np.float32)


# ---- the piece in an Octane scene: stones, bed, water, foam.  g = globals() of the calling script (bpy, LIB, LT, OX, BL, KIT_DIR, srgb_lin, log)
# what each look adds.  swallow, scatter: light lost and thrown back per metre, red green blue; aged: silt and algae film on the wet stones and bed; foam: thin white threads behind stones.  All values are our choice
LOOK = {"clear": dict(swallow=(.35, .09, .05), scatter=(.004, .006, .008), aged=False, foam=False),
        "tone": dict(swallow=(1.9, 1.15, 1.45), scatter=(.05, .075, .07), aged=False, foam=False),
        "bed": dict(swallow=(.35, .09, .05), scatter=(.004, .006, .008), aged=True, foam=True),
        "all": dict(swallow=(1.9, 1.15, 1.45), scatter=(.05, .075, .07), aged=True, foam=True)}


# gain on the library colour: the sandstone rocks are yellow in the sun (first Octane test, 28 Dec), river stones are grey; the mortar gravel turned pink
TINT = {"stone": (.62, .72, .92), "bed": (.52, .60, .53)}


def picture(g, name, a):
    """float picture on disk, rows from low"""
    import os
    f = os.path.join(g["KIT_DIR"], "tex", "river_%s.exr" % name)
    a = np.asarray(a, np.float32)
    a = np.repeat(a[..., None], 3, 2) if a.ndim == 2 else a
    i = g["bpy"].data.images.new("river_" + name, a.shape[1], a.shape[0], float_buffer=True, alpha=False, is_data=True)
    i.pixels.foreach_set(np.concatenate([a, np.ones((*a.shape[:2], 1), np.float32)], -1).ravel())
    i.filepath_raw, i.file_format = f, "OPEN_EXR"
    i.save()
    return f


def tex(g, nt, f, uv=1, grey=False):
    n = g["BL"]["pic"](nt, f, True, grey)
    if uv > 1:
        p = nt.nodes.new("OctaneMeshUVProjection")
        p.inputs["UV set"].default_value = uv
        nt.links.new(p.outputs[0], n.inputs["Projection"])
    return n.outputs["Texture out"]


def wetted(g, m, PIC, SWITCH, what, rough=None):
    """copy of a library material that is darker and smoother up to the water line; the picture is changed with the look"""
    m = m.copy()
    nt = m.node_tree
    s = next((s for n in nt.nodes for s in n.inputs if s.is_linked and s.name.lower() in ("base color", "albedo", "albedo color", "diffuse")), None)
    if s is None:
        g["log"]("FLAG no colour picture in " + m.name)
        return m
    k = nt.nodes.new("OctaneMultiplyTexture")
    nt.links.new(s.links[0].from_socket, k.inputs["Texture 1"]); nt.links.new(k.outputs[0], s)
    P = {q: tex(g, nt, PIC[what + q], 2) for q in ("clean", "aged")}
    SWITCH.append(lambda look: nt.links.new(P["aged" if look["aged"] else "clean"], k.inputs["Texture 2"]))
    if rough:
        for u in [u for u in nt.nodes if "Roughness" in u.inputs and "Specular" in u.inputs and not u.inputs["Roughness"].is_linked]:
            nt.links.new(tex(g, nt, PIC["rough"], 2, True), u.inputs["Roughness"])
            u.inputs["Specular"].default_value = .7
    return m


def darker(g, me, f=(.62, .62, .59), name="", rough=.3):
    """wet pebbles: the library's own, darker and smoother"""
    me = me.copy()
    me.name = "river_" + name + me.name
    for i, m in enumerate(me.materials):
        m = me.materials[i] = m.copy()
        nt = m.node_tree
        for u in [u for u in nt.nodes if u.bl_idname == "OctaneUniversalMaterial" and u.inputs["Albedo"].is_linked]:
            k, c = nt.nodes.new("OctaneMultiplyTexture"), nt.nodes.new("OctaneRGBColor")
            c.a_value = f
            nt.links.new(u.inputs["Albedo"].links[0].from_socket, k.inputs["Texture 1"]); nt.links.new(c.outputs[0], k.inputs["Texture 2"]); nt.links.new(k.outputs[0], u.inputs["Albedo"])
            if not u.inputs["Roughness"].is_linked:
                u.inputs["Roughness"].default_value = rough
    return me


def water_material(g, SWITCH):
    m, nt, u = g["BL"]["tree"]("river_water")
    s = nt.nodes.new("OctaneSpecularMaterial")
    to = u.outputs[0].links[0].to_socket
    nt.links.new(s.outputs[0], to); nt.nodes.remove(u)
    s.inputs["Index of refraction"].default_value, s.inputs["Roughness"].default_value, s.inputs["Fake shadows"].default_value = WATER["index"], 0.0, True
    s.inputs["Transmission"].default_value = s.inputs["Reflection"].default_value = (1.0, 1.0, 1.0)
    n = 1024                                                # ripples below the grid of the mesh, 2 to 5 cm long, picture of 2 m that repeats
    a = waves(77, .015, .07, focus=2.0, shape=(n, n), d=2 / n)
    y, x = np.gradient(a, 2 / n)
    q = .022 / math.sqrt((x * x + y * y).mean())
    N = np.stack([-x * q, -y * q, np.ones_like(x)], -1)
    nt.links.new(tex(g, nt, picture(g, "fine", N / np.linalg.norm(N, axis=-1, keepdims=True) * .5 + .5), 2), s.inputs["Normal"])
    med, C, top = nt.nodes.new("OctaneScattering"), {}, 10.0      # colours stop at 1 in the add-on, so the size sits in the density
    for k in ("Absorption", "Scattering"):
        C[k] = nt.nodes.new("OctaneRGBColor")
        nt.links.new(C[k].outputs[0], med.inputs[k])
    med.inputs["Density"].default_value, med.inputs["Invert absorption"].default_value = top, False
    nt.links.new(med.outputs[0], s.inputs["Medium"])

    def look(L):
        C["Absorption"].a_value, C["Scattering"].a_value = tuple(q / top for q in L["swallow"]), tuple(q / top for q in L["scatter"])
    SWITCH.append(look)
    return m, s


def foam_lace(cover, k=4):
    """the foam as a fine picture, 6 mm a point: closed where it is young, then holes of 1 to 5 cm open wider and wider until only threads are left.  One even white looked like brush strokes (version 14).  numpy only: Blender's Python has no scipy"""
    j, i = np.nonzero(soft(cover, 1) > .015)
    d = (np.arange(k) + .5) / k
    y, x = ((j[:, None, None] + d[None, :, None]) + 0 * d[None, None, :]).ravel(), ((i[:, None, None] + d[None, None, :]) + 0 * d[None, :, None]).ravel()      # in squares

    def at(A):
        a, b = np.clip(y - .5, 0, A.shape[0] - 1.001), np.clip(x - .5, 0, A.shape[1] - 1.001)
        p, q = a.astype(int), b.astype(int)
        f, g_ = (a % 1).astype(np.float32), (b % 1).astype(np.float32)
        return (A[p, q] * (1 - g_) + A[p, q + 1] * g_) * (1 - f) + (A[p + 1, q] * (1 - g_) + A[p + 1, q + 1] * g_) * f

    def wall(size, seed, x, y, n=211):                      # bubbles of about `size` metres; 0 on the skin between two, larger towards the middle of one
        P = np.random.default_rng(seed).uniform(0, 1, (n, n, 2)).astype(np.float32)
        u, v = x * DX / size, y * DX / size
        iu, iv = np.floor(u).astype(int), np.floor(v).astype(int)
        a, b = np.full(u.shape, 9., np.float32), np.full(u.shape, 9., np.float32)
        for dj in (-1, 0, 1):
            for di in (-1, 0, 1):
                q = P[(iv + dj) % n, (iu + di) % n]
                d = np.hypot(iu + di + q[..., 0] - u, iv + dj + q[..., 1] - v)
                b = np.where(d < a, a, np.minimum(b, d)); a = np.minimum(a, d)
        return b - a
    c = .60 * np.clip(at(cover), 0, 1) * (1 + .30 * at(noise(69, .09)))      # never closed: a lid of white looked like snow
    wx, wy = .5 * at(noise(64, .06)), .5 * at(noise(65, .06))
    big = wall(.042, 66, (x + wx) / 1.4, y + wy) + .10 * at(noise(67, .10))
    small = wall(.014, 68, x, y)
    o = (1 - sst(.02 + .85 * c, .20 + 1.0 * c, big)) * (.62 + .38 * (1 - sst(.10, .70, small))) * (.42 + .80 * c) * sst(.01, .10, c)
    out = np.zeros((NY * k, NX * k), np.float32)
    out[(y * k).astype(int), (x * k).astype(int)] = o
    return out


def foam_material(g, cover, name="foam", white=(.77, .80, .80), top=.95):
    m, nt, u = g["BL"]["tree"]("river_" + name)
    u.inputs["Albedo"].default_value, u.inputs["Roughness"].default_value = white, .45
    a = foam_lace(cover) if name == "foam" else cover
    nt.links.new(tex(g, nt, picture(g, name, a * top), grey=True), u.inputs["Opacity"])
    return m


def froth(g, r, f, E, sp, eye, P_, n=16000, far=4.5):
    """single bubbles of 1 to 5 mm at the rim of the foam close to the eye; no drops in the air: as white dots they looked like snow (version 12)"""
    from mathutils import Matrix
    bpy, a = g["bpy"], (1 + 5 ** .5) / 2
    me = bpy.data.meshes.new("river_bubble")
    v = np.array([(-1, a, 0), (1, a, 0), (-1, -a, 0), (1, -a, 0), (0, -1, a), (0, 1, a), (0, -1, -a), (0, 1, -a), (a, 0, -1), (a, 0, 1), (-a, 0, -1), (-a, 0, 1)]) / math.hypot(1, a)
    me.from_pydata(v.tolist(), [], [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
    me.polygons.foreach_set("use_smooth", np.ones(20, bool))
    me.materials.append(g["BL"]["plain"]("river_bubble", (.62, .66, .66), .08, 0))
    X, Y = np.meshgrid(gx, gy)
    d = np.hypot(X - eye[0], Y - eye[1])
    thin = sst(-.9, 1.1, noise(51, .05, stretch=1.6) + .6 * noise(52, .16, stretch=1.6))      # thick and thin places; 28 Dec, version 10: one even white looked like snow
    f = np.maximum(f, 0) ** 1.5 * (.12 + .88 * thin) + .05 * np.maximum(soft(f, 5), 0) * thin      # and a loose rim of single bubbles
    w = np.where((d > .7) & (d < far), f * sst(far, .4 * far, d), 0).ravel().astype(float)
    if w.sum() < 1:
        return
    k = r.choice(w.size, min(n, int(60 * w.sum())), p=w / w.sum())
    up = np.zeros(len(k), bool)
    L = []
    for i, fly in zip(k, up):
        s = .5 * (.001 + .004 * r.uniform() ** 3)
        x, y = X.ravel()[i] + r.uniform(-.5, .5) * DX, Y.ravel()[i] + r.uniform(-.5, .5) * DX
        z = float(E.ravel()[i]) + (.10 * r.uniform() ** 2.2 if fly else .3 * s)
        L.append(Matrix.Translation((x, y, z)) @ Matrix.Scale(.6 * s if fly else s, 4))
    P_[me.name] = L
    g["log"]("froth: %d bubbles, %d drops in the air" % (len(L), up.sum()))


def water_of(Z, cache, log=print):
    """calculates the water over the ground Z and keeps it in the file cache"""
    h, u, v = flow_deep(Z, log) if OVER else flow(Z, ((.05, 90.0 if LINE is None else 170.0), (.025, 5.0)), Q / 2 if CUT else Q, rough=.028 if LINE is None else .040, log=log)
    if LINE is not None and not OVER:
        r = h[SIM][:, 250:850].max(0)
        log("RESULT low channel: %.0f cm of water in its deepest place, level water %.0f cm in the deep line" % (100 * np.median(r), 100 * h.max()))
    np.savez_compressed(cache, h=h, u=u, v=v, mark=float(Z.sum()))
    return h, u, v


def river(g, pockets, cache, eye=(14.0, 1.0), look="all", near=6.0, faces=(3200, 700), pebbles=110.0):
    """puts the piece into the scene.  cache: .npz that keeps the simulation (about 5 minutes on the processor).  -> function that changes the look, water node, water object"""
    import os
    bpy, LIB, LT, log = g["bpy"], g["LIB"], g["LT"], g["log"]
    models = [me for me in (LIB.load(k) for k in LT.STONES) if me]
    B = bed(pockets)
    at_bank = lambda x, y: BANK is not None and 0 <= int((y - Y0) / DX) < NY and 0 <= int((x - X0) / DX) < NX and BANK[int((y - Y0) / DX), int((x - X0) / DX)]
    PL = stone_places(pockets)
    S_ = lay_stones(bpy, models, [q for q in PL if not at_bank(q[0], q[1])], eye, near, faces)
    Z = ground_of(S_, B)
    if BANK is not None:
        Z = np.where(BANK, 3.0, Z).astype(np.float32)
    mark = float(Z.sum())
    q = np.load(cache) if os.path.isfile(cache) else None
    if q is not None and abs(float(q["mark"]) - mark) < 1:
        h, u, v = q["h"], q["u"], q["v"]
        log("flow: simulation taken from " + os.path.basename(cache))
    else:
        if os.environ.get("BGA_GROUND"):                    # only the ground: the water is then calculated without Blender, see the end of this file
            np.savez_compressed(os.environ["BGA_GROUND"], Z=Z); log("ground saved: " + os.environ["BGA_GROUND"])
            raise SystemExit
        h, u, v = water_of(Z, cache, log)
    if BANK is not None:                                     # the inflow also rained on the banks: no water there
        h, u, v = (np.where(BANK, 0, q).astype(np.float32) for q in (h, u, v))
    E0 = surface(h, Z)
    stand, src, life, stir = stone_water([q for q in PL if not at_bank(q[0], q[1])], E0, Z, B, h, u, v, log)
    E = E0 + ripples(h, u, v, stir=.30 + .85 * stir) + stand      # restless only around and behind the stones that cause it
    f, cloud = foam(h, u, v, src, life)
    E = E + (soft(f, 1) * (.010 * noise(93, .075) + .005 * noise(94, .03))).astype(np.float32)      # bubbling water under the foam is lumpy
    SWITCH, PIC = [], {}
    for k in ("clean", "aged"):
        for what, tint in TINT.items():
            c, r = wet_picture(k == "aged", spots=.20 if what == "bed" else 0.0)            # lighter and darker places on the bed
            PIC[what + k] = picture(g, "wet_%s_%s" % (what, k), c * np.array(tint))
    PIC["rough"] = picture(g, "wet_rough", .85 * r)
    put, mats = lambda n, me: (o := bpy.data.objects.new(n, me), bpy.context.scene.collection.objects.link(o))[0], {}
    lev = soft(E0, 3)
    for n, (i, V, T, uv) in enumerate(S_):
        me = mesh(bpy, "river_stones_%d" % n, V, T, [uv.reshape(-1, 2), wet_uv(V, lev)[T.ravel()]])
        if i not in mats:
            mats[i] = wetted(g, models[i].materials[0], PIC, SWITCH, "stone", True)
        me.materials.append(mats[i]); put("RIVER_stones_%d" % n, me)
    if LINE is not None:                                     # this sheet with its mortar replaces the river bed of the site file
        for o in [o for o in bpy.data.objects if o.name.startswith("SITE_riverbed")]:
            bpy.data.objects.remove(o)
        for o in [o for o in bpy.data.objects if o.name.startswith("SITE_ground") and not CUT]:      # site file 27b: the earth below the concrete goes down with the deep line (28c has it)
            for q in o.data.vertices:
                if q.co.z < -.2:
                    q.co.z -= 1
    if CUT:                                                  # the mortar's own cut face, between the concrete of the pack and the bed
        k = np.flatnonzero(B[0] > concrete(gx) - dig(gx, 0 * gx) + .001)
        V = np.array([[(gx[i], .002, float(concrete(gx[i]) - dig(gx[i], 0.0)) - .01), (gx[i], .002, float(B[0, i]))] for i in k]).reshape(-1, 3)
        F = np.array([(2 * a, 2 * a + 2, 2 * a + 3, 2 * a + 1) for a in range(len(k) - 1) if k[a + 1] == k[a] + 1])
        if len(F):
            me = mesh(bpy, "river_mortar", V, F, smooth=False)
            me.materials.append(g["surf"]("concrete")); put("RIVER_mortar", me)
    toe = 0
    if NY == 1920:                                           # whole river: washed gravel rounds the straight edges of the deep line (a pale line under the water); less than 5 cm, only in the picture, not in the water calculation
        toe = sst(.02, .12, soft((dig(*np.meshgrid(gx, gy)) > .02).astype(np.float32), 4)) * (soft(B, 12) - B + .015 * noise(96, .5) + .010 * noise(97, .15))
    me = bed_sheet(bpy, B + toe)
    me.uv_layers[0].data.foreach_set("uv", metres(me, 1.8 * LT.ORBX[g.get("BED_ROLE", "riverbed")][1]).ravel())
    me.materials.append(wetted(g, g["surf"](g.get("BED_ROLE", "riverbed")), PIC, SWITCH, "bed")); put("RIVER_bed", me)
    m, node = water_material(g, SWITCH)
    me = water_sheet(bpy, E, Z, eye=eye, near=near)
    me.uv_layers.new(name="UV2").data.foreach_set("uv", metres(me).ravel())
    me.materials.append(m); w = put("RIVER_water", me)
    me = sheet_part(bpy, "river_cloud", np.maximum(E - .035, Z + .004), soft(cloud, 2) > .02, 0)      # air bubbles under the surface: a soft pale cloud, seen through the water
    me.uv_layers.new(name="UV2").data.foreach_set("uv", metres(me).ravel())
    me.materials.append(foam_material(g, cloud, "cloud", (.58, .66, .65), .60)); cl = put("RIVER_cloud", me)
    SWITCH.append(lambda L: setattr(cl, "hide_render", not L["foam"]))
    me = sheet_part(bpy, "river_foam", E + .006 * soft(f, 1), soft(f, 2) > .02)
    me.uv_layers.new(name="UV2").data.foreach_set("uv", metres(me).ravel())
    me.materials.append(foam_material(g, f)); fo = put("RIVER_foam", me)
    SWITCH.append(lambda L: setattr(fo, "hide_render", not L["foam"]))
    r, P_ = np.random.default_rng(31), {}
    lib = [me for me in (LIB.load(k) for k in LT.PEBBLES) if me]
    from_ = [darker(g, me) for me in lib], [darker(g, me, (.80, .82, .84), "dry_", .7) for me in lib]
    from mathutils import Matrix
    drift = .20 + .80 * sst(-.1, 1.2, noise(91, .8, stretch=1.7))
    near_ = lambda a, d: (eye[0] + d * math.cos(a), eye[1] + d * math.sin(a), False)
    spots = [near_(r.uniform(0, 6.283), 11 * r.uniform() ** .6) for _ in range(int(pebbles * 600))]            # loose pebbles near the eye, 1 to 13 cm, in drifts
    spots += [(r.uniform(TOP, FOOT + .2), r.uniform(SPAN[0] + .1, SPAN[1] - .5), True) for _ in range(int(pebbles * 900 * (SPAN[1] - SPAN[0]) / 21.5))]       # and closer together between the stones of the whole ramp, so that no bare mortar shows
    tiny = len(spots)
    spots += [near_(r.uniform(0, 6.283), 8 * r.uniform() ** .6) for _ in range(int(pebbles * 500))]              # and gravel of 1 to 3 cm in the same drifts
    for q, (x, y, ramp) in enumerate(spots):
        if not (SPAN[0] + .1 < y < (SPAN[1] - .5 if ramp else min(19, SPAN[1])) and X0 < x < -X0):
            continue
        j, i = int((y - Y0) / DX), int((x - X0) / DX)
        wet = h[j, i] > .004
        if Z[j, i] > B[j, i] + .01 or ramp and wet and not OVER or not ramp and r.uniform() > drift[j, i]:
            continue
        me = from_[0 if wet else 1][r.integers(len(lib))]
        a_, b_ = box(me)
        s = (.03 + .09 * r.uniform() ** 2 if ramp else .010 + .022 * r.uniform() if q >= tiny else .015 + .15 * r.uniform() ** 2.6) / float(max(b_[:2] - a_[:2]))
        P_.setdefault(me.name, []).append(Matrix.Translation((x, y, float(B[j, i]) - float(a_[2]) * s - .3 * float(b_[2] - a_[2]) * s)) @ Matrix.Rotation(r.uniform(0, 6.283), 4, "Z") @ Matrix.Scale(s, 4))
    froth(g, r, f, E, np.hypot(u, v), eye, P_)
    for k, L in P_.items():
        g["BL"]["PUT"].setdefault(k, []).extend(L)

    def change(name):
        L = LOOK[name]
        for q in SWITCH:
            q(L)
        log("look %s: %s" % (name, L))
    change(look)
    log("river: %d pebbles" % sum(len(L) for L in P_.values()))
    log("river: %d stones bodies, %.2f million faces of stone, water %.2f million, foam on %.1f %% of the running water" % (len(S_), sum(len(s[2]) for s in S_) / 1e6, len(w.data.polygons) / 1e6, 100 * (f > .15).sum() / max(1, ((np.hypot(u, v) > .1) & (h > .005)).sum())))
    return change, node, w


def metres(me, tile=2.0):
    """places of the corners seen from above, in tiles of 2 m"""
    v, i = np.empty(len(me.vertices) * 3, np.float32), np.empty(len(me.loops), np.int32)
    me.vertices.foreach_get("co", v); me.loops.foreach_get("vertex_index", i)
    return v.reshape(-1, 3)[i, :2] / tile


def box(me):
    v = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3)
    return v.min(0), v.max(0)


if __name__ == "__main__":                                   # python bergama_river_piece_v1.py <ground.npz> <cache.npz> [winter]: only the water, no Blender, no card
    import sys
    deep_line("winter" in sys.argv)
    water_of(np.load(sys.argv[1])["Z"], sys.argv[2], lambda *a: print(*a, flush=True))
