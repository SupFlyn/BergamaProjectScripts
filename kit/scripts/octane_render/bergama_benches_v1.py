"""Bergama: library benches at the places of our own simple movable benches in the 13 river blocks.  v1, 28 Dec 2026 (Aras: "Find better benches")

places(ob)              the loose benches in the mesh site__timber of things.glb: [(x, y, top of the seat)], always 1.8 m long along y
put(ob, load, kit, add, log)   one library bench on each place, on the real surface below it, front to the water; removes the old boards.  Old boards stay when no bench is in the kit
Kit form (as every model of the kit): metres, base at z = 0, middle at x = y = 0; length along x, front towards +y
"""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

BENCHES = ("cgx_30_05", "cgx_30_15", "cgx_30_04")           # long timber slats; timber with back; timber on two pale blocks (our choice from BENCHES.jpg)
SEAT, LONGEST = (.40, .52), 2.6                             # seat heights that fit our seated people; longest bench that keeps clear of its neighbours


def places(ob):
    P = np.array([(ob.matrix_world @ v.co)[:] for v in ob.data.vertices])
    out = []
    while len(P):
        q = P[0]
        near = (np.abs(P[:, 0] - q[0]) < .5) & (np.abs(P[:, 1] - q[1]) < 1.85)
        a, b = P[near].min(0), P[near].max(0)
        out.append(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, b[2]))
        P = P[~near]
    return out


def seat(me):
    """(height of the seat, y of the back or None): the largest upward surface between 0.3 and 0.62 m"""
    n, c, a = (np.empty(len(me.polygons) * k, np.float32) for k in (3, 3, 1))
    me.polygons.foreach_get("normal", n); me.polygons.foreach_get("center", c); me.polygons.foreach_get("area", a)
    n, c = n.reshape(-1, 3), c.reshape(-1, 3)
    up = (n[:, 2] > .8) & (c[:, 2] > .3) & (c[:, 2] < .62)
    if not up.any():
        return None, None
    h, e = np.histogram(c[up, 2], 32, (.3, .62), weights=a[up])
    i = int(h.argmax())
    high = c[:, 2] > e[i] + .2
    return float(e[i] + .005), float(np.average(c[high, 1], weights=a[high])) if a[high].sum() > .05 else None


def put(ob, load, kit, add, log):
    B = []
    for k in BENCHES:
        me = load(k) if k in kit else None
        if me is None:
            log("FLAG bench %s is not in the kit" % k)
            continue
        co = np.array([v.co[:] for v in me.vertices])
        lo, hi = co.min(0), co.max(0)
        h, back = seat(me)
        turn = 0 if hi[0] - lo[0] >= hi[1] - lo[1] else 90
        if h is None or not SEAT[0] <= h <= SEAT[1] or max(hi[:2] - lo[:2]) > LONGEST or abs(lo[2]) > .02:
            log("FLAG bench %s: size %s m, seat %s m, base %.2f: check it" % (k, np.round(hi - lo, 2), h and round(h, 2), lo[2]))
        if back is not None and back > 0 and not turn:      # the back belongs behind the seat (-y)
            turn = 180
        B.append((k, me, turn, h or .45))
    if not B:
        return 0
    T = []
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith(("site__", "stones__")) and o is not ob:
            M = o.matrix_world
            T.append(BVHTree.FromPolygons([M @ v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]))
    L = sorted(places(ob))
    for i, (x, y, z) in enumerate(L):
        k, me, turn, h = B[i % len(B)]
        g = []
        for dx in (-.15, .15):
            for dy in (-.6, 0, .6):
                q = [t.ray_cast(Vector((x + dx, y + dy, z - .1)), Vector((0, 0, -1)), 1.0)[0] for t in T]
                g += [max(p.z for p in q if p)] if any(q) else []
        base = max(g) - .005 if g else z - .45
        add(me, Matrix.Translation((x, y, base)) @ Matrix.Rotation(math.radians(turn - 90), 4, "Z"))
        log("bench %s at %.2f %.2f, seat %.2f (old seat %.2f)" % (k, x, y, base + h, z))
    bpy.data.objects.remove(ob)
    return len(L)
