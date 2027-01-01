# -*- coding: utf-8 -*-
"""Bergama: the surface of a Pro Particles calculation as one clean open sheet inside our river water.  v1, 31 Dec 2026.  New file, changes no older script.
Why     the tool's own mesh is a closed body full of cavities (4 to 6 thousand bubbles): light crossed the water skin many times = turquoise lines, bed hidden
How     1. highest skin seen from above on fine squares, only from the big body   2. carried on under stones   3. bumps shorter than a few cells taken out, longer waves stay
        4. joined to our water at the rim of the box over a strip                 5. put in the hole of our sheet, same edge points, no gap
Check   python bergama_pro_water_v1.py <mesh.npz> [short=.06 long=.10]      steps 1 to 3, numbers; box=x0,x1,y0,y1  save=<skin.npz for Blender>"""
import math, sys
import numpy as np
try:                                                         # steps 1 to 3 run outside Blender (Blender has no scipy) and leave a small file; 4 and 5 run in Blender
    from scipy import ndimage as nd
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
except ImportError:
    nd = None
import bergama_river_piece_v1 as RP


def body(v, f):
    """faces of the biggest connected body only, without drops and bubbles"""
    m = len(v)
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]]])
    c, l = connected_components(coo_matrix((np.ones(len(e), np.int8), (e[:, 0], e[:, 1])), (m, m)), directed=False)
    b = np.bincount(l, minlength=c).argmax()
    return f[l[f[:, 0]] == b], c - 1


def skin(v, f, X, Y, d):
    """highest point of the body on squares of d metres; X, Y: middles of the squares.  NaN = no water"""
    p = v[f]
    T = np.full((len(Y), len(X)), -9.0)
    n = max(1, int(math.ceil(np.percentile(np.abs(p - np.roll(p, 1, 1)).max((1, 2)), 99) / d * 1.5)))
    for a in range(n + 1):                                   # points spread over every triangle
        for b in range(n + 1 - a):
            q = (p[:, 0] * a + p[:, 1] * b + p[:, 2] * (n - a - b)) / n
            i, j = np.floor((q[:, 1] - Y[0]) / d + .5).astype(int), np.floor((q[:, 0] - X[0]) / d + .5).astype(int)
            k = (i >= 0) & (i < len(Y)) & (j >= 0) & (j < len(X))
            np.maximum.at(T, (i[k], j[k]), q[k, 2])
    return np.where(T < -8, np.nan, T)


def carry(E, ok, base):
    """values where ok; elsewhere the neighbours' height carried on, so real stones cut the sheet"""
    e, w = np.where(ok, E - base, 0), ok.astype(float)
    out, done = e.copy(), ok.copy()
    for s in (1.5, 4, 10, 30, 90):
        a, b = nd.gaussian_filter(e, s, mode="nearest"), nd.gaussian_filter(w, s, mode="nearest")
        k = ~done & (b > .02)
        out[k] = a[k] / b[k]; done |= k
    return np.where(done, out, 0) + base


def lowpass(E, d, short, long):
    """takes out waves shorter than short, keeps those longer than long (metres), smooth passage between; no shrinking"""
    m = int(1.0 / d)
    p = np.pad(E, m, mode="reflect")
    f = np.hypot(np.fft.fftfreq(p.shape[0], d)[:, None], np.fft.rfftfreq(p.shape[1], d)[None])
    t = np.clip((f - 1 / long) / (1 / short - 1 / long), 0, 1)
    return np.fft.irfft2(np.fft.rfft2(p) * (.5 + .5 * np.cos(np.pi * t)), p.shape)[m:-m, m:-m]


def bands(E, d, name, say=print):
    """height of the bumps by wave length, mm"""
    w = np.outer(np.hanning(E.shape[0]), np.hanning(E.shape[1]))
    P = np.abs(np.fft.fft2((E - nd.gaussian_filter(E, .2 / d)) * w)) ** 2
    f = np.hypot(np.fft.fftfreq(E.shape[0], d)[:, None], np.fft.fftfreq(E.shape[1], d)[None])
    r = {"%d-%d cm" % (round(100 * a), round(100 * b)): round(1000 * float(np.sqrt(P[(f > 1 / b) & (f <= 1 / a)].sum() / ((w ** 2).mean() * E.size ** 2))), 2) for a, b in ((.03, .06), (.06, .12), (.12, .25), (.25, .5))}
    say(name, r)
    return r


def ground_fine(Z, X, Y):
    a, b = np.interp(Y, RP.gy, np.arange(RP.NY)), np.interp(X, RP.gx, np.arange(RP.NX))
    i, j = np.minimum(a.astype(int), RP.NY - 2), np.minimum(b.astype(int), RP.NX - 2)
    a, b = (a - i)[:, None], (b - j)[None]
    q = lambda m, n: Z[np.ix_(i + m, j + n)].astype(np.float64)
    return (q(0, 0) * (1 - b) + q(0, 1) * b) * (1 - a) + (q(1, 0) * (1 - b) + q(1, 1) * b) * a


def clean(q, Z, box, k=2, short=.06, long=.10, film=.012, say=print):
    """box: first and last square of our field (j0, j1, i0, i1).  -> heights at the points of the fine net (corners of our squares, k parts), wet or not"""
    v, f = q["v"].astype(np.float64), q["f"]
    f, drops = body(v, f)
    d = RP.DX / k
    X = float(RP.gx[box[2]]) + d * np.arange((box[3] - box[2]) * k + 1)
    Y = float(RP.gy[box[0]]) + d * np.arange((box[1] - box[0]) * k + 1)
    T = skin(v, f, X, Y, d)
    say("skin: %d separate drops and bubbles left out, %.2f %% of the squares without water" % (drops, 100 * np.isnan(T).mean()))
    g = ground_fine(Z, X, Y)
    ok = ~np.isnan(T) & (np.nan_to_num(T, nan=-9) > g + film)
    base = np.broadcast_to(np.interp(X, RP.gx, RP.still(RP.gx))[None], T.shape)
    E = carry(np.nan_to_num(T), ok, base)
    jump = E - nd.median_filter(E, 7)                        # splashes thinner than a few squares
    E = np.where(np.abs(jump) > .02, E - jump, E)
    return X, Y, E, lowpass(E - base, d, short, long) + base, ok


def patch(bpy, w, E_ours, Z, skin_file, wind, strip=.45, say=print):
    """replaces the box of our sheet object w by the cleaned skin; wind: the same fine ripple as on our water, on our squares.  -> new object, our sheet with the hole"""
    q = np.load(skin_file); X, Y, E, box, k = q["X"], q["Y"], q["E"], q["box"], int(q["k"])
    s = np.minimum.outer(np.minimum(Y - Y[0], Y[-1] - Y), np.full(len(X), 9.0))
    s = np.minimum(s, np.minimum(X - X[0], X[-1] - X)[None])
    m = RP.sst(0, strip, s)
    fine = lambda A: ground_fine(A, X, Y)
    ours = fine(E_ours.astype(np.float64)); E = (E + fine(wind)) * m + ours * (1 - m)
    g = ground_fine(Z, X, Y)
    keep = RP.soft(((E - g) > -.03).astype(np.float32), 2 * k) > .08
    cell = keep[1:, 1:] | keep[:-1, 1:] | keep[1:, :-1] | keep[:-1, :-1]
    j, i = np.nonzero(cell); n = len(X); c = j * n + i
    F = np.stack([c, c + 1, c + n + 1, c + n], 1)
    use, F = np.unique(F, return_inverse=True); F = F.reshape(-1, 4)
    V = np.stack([X[use % n], Y[use // n], E.ravel()[use]], 1)
    me = RP.mesh(bpy, "pro_water", V, F, [((V[:, :2] - (RP.X0, RP.Y0)) / (RP.NX * RP.DX, RP.NY * RP.DX))[F.ravel()]])
    me.uv_layers.new(name="UV2").data.foreach_set("uv", RP.metres(me).ravel())
    me.materials.append(w.data.materials[0])
    import bmesh                                              # the hole in a copy of our sheet
    o = w.copy(); o.data = w.data.copy(); bpy.context.scene.collection.objects.link(o)
    b = bmesh.new(); b.from_mesh(o.data)
    e = 1e-4
    dead = [p for p in b.faces if abs(p.normal.z) > 1e-3 and X[0] - e < p.calc_center_median().x < X[-1] + e and Y[0] - e < p.calc_center_median().y < Y[-1] + e]
    big = sum(p.calc_area() > 1.7 * RP.DX ** 2 * 1.5 for p in dead)
    bmesh.ops.delete(b, geom=dead, context="FACES"); b.to_mesh(o.data); b.free()
    r = bpy.data.objects.new("RIVER_pro", me); bpy.context.scene.collection.objects.link(r)
    say("pro water: %d faces of %.1f mm put in, %d faces of ours taken out (%d large ones), step at the rim up to %.1f mm" % (len(F), 1000 * RP.DX / k, len(dead), big, 1000 * float(np.abs((E - ours)[0]).max())))
    return r, o


def squares(x0, x1, y0, y1):
    """box in metres -> squares of our field, even numbers"""
    i = lambda a, z: 2 * int(round(((a - z) / RP.DX - .5) / 2))
    return i(y0, RP.Y0), i(y1, RP.Y0), i(x0, RP.X0), i(x1, RP.X0)


if __name__ == "__main__":
    RP.deep_line(True)
    o = dict(q.split("=") for q in sys.argv[2:] if "=" in q)
    Z = np.load(r"D:\Bergama\cached\water_pair\ground.npz")["Z"]; h = np.load(r"D:\Bergama\cached\water_pair\flow.npz")["h"]
    B = squares(*(float(x) for x in o.get("box", "10.0,13.1,8.5,12.3").split(",")))
    X, Y, raw, E, ok = clean(np.load(sys.argv[1]), Z, B, short=float(o.get("short", .06)), long=float(o.get("long", .10)))
    c = np.ix_((Y > 9.2) & (Y < 11.6), (X > 10.4) & (X < 11.6)); d = X[1] - X[0]
    bands(raw[c], d, "before"); bands(E[c], d, "after ")
    ours = ground_fine(h + Z, X, Y); k = ok & (ground_fine(h, X, Y) > .05)
    for a, b in ((10.4, 11), (11, 11.6), (11.6, 12.2), (12.2, 12.6), (12.6, 13.2)):
        m = k & ((X > a) & (X < b))[None]; print("x %.1f-%.1f: against ours %.1f cm in the middle, change by cleaning up to %.1f cm (99 %%)" % (a, b, 100 * np.median((E - ours)[m]), 100 * np.percentile(np.abs(E - raw)[m], 99)))
    y, x = np.gradient(E, d); print("steepness (middle square root) before %.3f after %.3f" % (np.sqrt(np.mean(np.square(np.gradient(raw, d))[:, c[0], c[1]].sum(0))), np.sqrt((x[c] ** 2 + y[c] ** 2).mean())))
    if "save" in o:
        np.savez_compressed(o["save"], X=X, Y=Y, E=E, box=np.array(B), k=2); print("saved", o["save"])
