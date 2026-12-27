# -*- coding: utf-8 -*-
"""Bergama: river water for the Octane blocks: mirroring surface, cloudy body, calm and ruffled patches, a hint of flow.  v1, 25 Dec 2026
Opens the finished scene of a block (<block>.blend of bergama_octane_blocks_v3.py), changes only the water, renders it. The block script and its scene file stay as they are.
Run     blender.exe --background --python bergama_octane_water_v1.py -- <block> <version>-<view>      e.g. e2_boulders_and_earth V1-full
        versions V1 slate blue, V2 between, V3 deep green and nearly still;  views: table VIEW
Writes  output/bergama_octane/water/<block>_<version>-<view>_{sun,sky,mirror,mask}.npy;  picture: bergama_water_tone_v1.py
Any block: 1. "<block>[,<block>...] V6-prep" (ground under and above the water, ducks)  2. python bergama_water_surface_v1.py <block>  3. "<block> V6-full".  octane_river_v6.ps1 does all three.
Surface shape: height() only. Put another height map there (metres, rows from low y to high y, 24 x 24 m), all the rest follows.
Works when the .txt has no FLAG line."""
import bpy, json, math, os, shutil, sys, time
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bergama_octane_raw as R
import bergama_water_flow_v1 as F

ROOT = (os.environ.get("BGA_ASSETS") or os.path.join(os.path.expanduser("~"), "Downloads", "Bergama", "Assets"))
KEYS, MODE = sys.argv[sys.argv.index("--") + 1:][:2]
KEYS = KEYS.split(",")
KEY = KEYS[0]
VER, VN = MODE.split("-")
BL, OUT = os.path.join(ROOT, "output", "bergama_octane", "blocks"), os.path.join(ROOT, "output", "bergama_octane", "water")
os.makedirs(OUT, exist_ok=True)
SIZE, PX, LOG, T0 = 24.0, 4096, [], time.time()
# view: middle of the crop in the full picture (from left, from top), share of its width and height, pixels of the full picture, samples
VIEW = {"full": (.5, .5, 1, 1, 1920, 512), "small": (.5, .5, 1, 1, 1920, 200), "shore": (.43, .62, .36, .36, 1920, 300), "open": (.62, .70, .36, .36, 1920, 300), "stones": (.50, .55, .36, .36, 3840, 400)}
# the look, one row per version.  murk: how cloudy, share of light lost per metre of depth (the one place for depth colour); body: colour of the deep water, thin: colour of the first decimetres
# ripple, fine, swell: mean steepness of the three wave sizes in ruffled places; calm: what is left of them in glassy places; share: how much of the river is ruffled
# bank: colour of the water at the bank, going over to body at about 4 to 7 m from it
LOOK = {"V1": dict(body="33464E", bank="33453F", thin="46504A", murk=4.0, ripple=.070, fine=.040, swell=.007, calm=.16, share=.52),
        "V2": dict(body="30454C", bank="2B4236", thin="414D3C", murk=4.0, ripple=.062, fine=.035, swell=.006, calm=.14, share=.46),
        "V3": dict(body="2B4138", bank="25392D", thin="3B4836", murk=4.0, ripple=.048, fine=.026, swell=.005, calm=.10, share=.36),
        # V4: Aras 25 Dec "dont make it like fade out make it a colour between slate blue and deep green": one colour everywhere; tint: colour of the light that comes back through the surface, so bed and stones take the water's colour
        "V4": dict(body="334546", bank="334546", thin="334546", murk=5.0, ripple=.062, fine=.035, swell=.006, calm=.14, share=.46, tint=(.74, .93, .92)),
        # V5: colour of V4; the current shows: bands and thin smooth lines along the river, trails behind stones, leaves in loose lines (bergama_water_flow_v1.py)
        "V5": dict(body="334546", bank="334546", thin="334546", murk=5.0, ripple=.066, fine=.036, swell=.005, calm=.10, share=.50, tint=(.74, .93, .92), flow=True),
        # V6: V5 with the waves of the simulation on top (lines around the stones, soft trails of the ducks); sim: strength
        "V6": dict(body="334546", bank="334546", thin="334546", murk=5.0, ripple=.056, fine=.031, swell=.005, calm=.10, share=.50, tint=(.74, .93, .92), flow=True, sim=1.0)}[VER]
FLOW = -1.0                                                 # all fields are made for a river towards low y; for the other blocks they are mirrored at the end
DOWN = lambda: -1 if KEY[:2] in ("b1", "e2", "g_", "j_", "se") else 1      # true direction of the river along local y, from the fall of each block's water surface (26 Dec 2026)

SIDEWAYS = lambda: KEY[:2] == "j_"                          # river along local -x (road wall with the Tabak bridge, 27 Dec 2026): x and y change places for the simulation, which always runs to low y


def log(x):
    LOG.append(x)
    print("BGA " + x)


def lin(h):
    return np.array([q / 12.92 if q <= .04045 else ((q + .055) / 1.055) ** 2.4 for q in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))])


# ---- fields over the 24 x 24 m of the block, row 0 = lowest y
def up(a, n=PX):
    """small field -> full size, soft"""
    i = np.clip((np.arange(n) + .5) * a.shape[0] / n - .5, 0, a.shape[0] - 1.001)
    k, f = i.astype(int), (i % 1).astype(np.float32)
    a = a[k] * (1 - f)[:, None] + a[k + 1] * f[:, None]
    return a[:, k] * (1 - f) + a[:, k + 1] * f


def waves(seed, short, long_, turn=0, spread=0, stretch=1.0, n=PX):
    """random waves with lengths from short to long_ (m), mean steepness 1; turn: travel direction from +x in degrees, spread: 0 = all directions; stretch along the river"""
    k = np.fft.fftfreq(n, SIZE / n).astype(np.float32)       # waves per metre
    kx, ky = np.meshgrid(k, k * stretch)
    q = np.hypot(kx, ky)
    q[0, 0] = 1e-6
    mid, wide = -.5 * (math.log(short) + math.log(long_)), .5 * math.log(long_ / short)
    A = np.exp(-.5 * ((np.log(q) - mid) / (wide * .75)) ** 2) / q ** 1.2
    if spread:
        A *= (((kx * math.cos(math.radians(turn)) + ky * math.sin(math.radians(turn))) / q) ** 2) ** (spread / 2) + .06
    r = np.random.default_rng(seed)
    F = A * (r.standard_normal((n, n), np.float32) + 1j * r.standard_normal((n, n), np.float32))
    h = np.fft.ifft2(F).real
    gy, gx = np.gradient(h, SIZE / n)
    return (h / math.sqrt((gx * gx + gy * gy).mean())).astype(np.float32)


def patches(seed, a, b, stretch, n=512):
    """soft patches a to b metres wide, 0 to 1, evenly spread in value"""
    h = waves(seed, a, b, stretch=stretch, n=n)
    o = np.empty(h.size, np.float32)
    o[np.argsort(h, axis=None)] = np.linspace(0, 1, h.size)
    return o.reshape(h.shape)


def sst(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def blur(a, s):
    m, n = min(int(3 * s) + 2, a.shape[0] - 1), a.shape[0]                 # edges repeated outwards, else the bank shows up again at the far side of the block
    a = np.pad(a, m, mode="edge")
    f = np.exp(-2 * (math.pi * s) ** 2 * (np.fft.fftfreq(a.shape[0])[:, None] ** 2 + np.fft.rfftfreq(a.shape[1])[None] ** 2))
    return np.fft.irfft2(np.fft.rfft2(a) * f, a.shape).astype(np.float32)[m:m + n, m:m + n]


def height(near, trail, run=None):
    """height of the water surface in metres and the share of ruffling 0 to 1.  near: 1 at the shore, 0 from 1.2 m on;  trail: 1 behind stones"""
    e = patches(11, 2.2, 7.0, .55) * .75 + patches(12, .7, 2.0, .5) * .25
    e = sst(1 - LOOK["share"] - .28, 1 - LOOK["share"] + .28, e)
    e = up(e) * (1 - .75 * near) * (1 - .8 * trail)
    if run:
        e = sst(1 - LOOK["share"] - .30, 1 - LOOK["share"] + .30, run["band"]) * (1 - .8 * run["thin"]) * (1 - .92 * run["trail"]) * (.72 + .36 * run["mid"])
        e = up(e.astype(np.float32)) * (1 - .55 * near)
    s = LOOK["calm"] + (1 - LOOK["calm"]) * e
    a = .85 * waves(1, .11, .55, 66 * FLOW, 2, 1.2) + .35 * waves(2, .09, .30, 130 * FLOW, 1, 1.2) + .4 * waves(5, .10, .40)      # several directions and a wide range of lengths, else it looks woven
    f = waves(3, .055, .12, 75 * FLOW, 1, 1.2)
    h = LOOK["ripple"] * a * s + LOOK["fine"] * f * s * e + LOOK["swell"] * waves(4, .8, 3.0, stretch=.7)
    if run:
        h = h + up(run["vee"].astype(np.float32))
    return h, e


def picture(name, a, data=True):
    """float picture for Octane; a: rows from the bottom, 1 or 3 channels"""
    a = np.repeat(a[..., None], 3, 2) if a.ndim == 2 else a
    p = os.path.join(OUT, "%s_%s_%s.exr" % (KEY, VER, name))
    i = bpy.data.images.new(name, a.shape[1], a.shape[0], alpha=False, float_buffer=True, is_data=True)
    i.pixels.foreach_set(np.concatenate([a, np.ones_like(a[..., :1])], -1).astype(np.float32).ravel())
    i.filepath_raw, i.file_format = p, "OPEN_EXR"
    i.save()
    bpy.data.images.remove(i)
    return p


def tex(nt, path):
    n = nt.nodes.new("OctaneRGBImage")
    n.image = bpy.data.images.load(path)
    n.inputs["Color space"].ocio_color_space_name, n.inputs["Legacy gamma"].default_value = " Non-Color data", 1.0
    return n.outputs["Texture out"]


def mat(name, kind):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    u, o = nt.nodes.new(kind), nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(u.outputs[0], o.inputs["Surface"])
    return m, nt, u


def points(me):
    a = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", a)
    return a.reshape(-1, 3)


def bed(sc, n=1200):
    """height of everything solid under each map point, with the boulders"""
    f = os.path.join(OUT, KEY + "_bed.npy")
    if os.path.isfile(f):
        return np.load(f)
    V, F, k = [], [], 0
    for o in sc.objects:
        if o.type == "MESH" and o.name.startswith("site__"):
            o.data.calc_loop_triangles()
            t = np.empty(len(o.data.loop_triangles) * 3, np.int32)
            o.data.loop_triangles.foreach_get("vertices", t)
            V.append(points(o.data)); F.append(t.reshape(-1, 3) + k); k += len(V[-1])
    T = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F).tolist(), all_triangles=True)
    Z, d, top = np.full((n, n), -99, np.float32), Vector((0, 0, -1)), float(np.concatenate(V)[:, 2].max()) + 1
    for j in range(n):
        for i in range(n):
            p = T.ray_cast(Vector((((i + .5) / n - .5) * SIZE, ((j + .5) / n - .5) * SIZE, top)), d)[0]
            if p:
                Z[j, i] = p.z
    np.save(f, Z)
    return Z


def look(sc, top, n=1200):
    """any block: height of the solid ground above the local water surface (water: minus the depth), and the water surface itself; decks and jetties over the water do not count as ground"""
    f = os.path.join(OUT, KEY + "_prep.npz")
    if os.path.isfile(f):
        q = np.load(f)
        return q["rel"], q["level"]
    tri = lambda o: (o.data.calc_loop_triangles(), np.array([t.vertices for t in o.data.loop_triangles], np.int32))[1]
    V, F_, k = [], [], 0
    for o in sc.objects:
        if o.type == "MESH" and o.name.startswith("site__"):
            V.append(points(o.data)); F_.append(tri(o) + k); k += len(V[-1])
    T = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F_).tolist(), all_triangles=True)
    V, F_, k = [], [], 0                                    # bridge piers standing in the water: sideways the nearest bridge faces look away on every side
    for o in sc.objects:
        if SIDEWAYS() and o.type == "MESH" and o.name.startswith("site__bridge"):
            V.append(points(o.data)); F_.append(tri(o) + k); k += len(V[-1])
    PIER = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F_).tolist(), all_triangles=True) if V else None

    def pier(x, y, z):
        s = []
        for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)):
            q, m = PIER.ray_cast(Vector((x, y, z + .03)), Vector(d), 12.0)[:2]
            s.append(0 if q is None else 1 if m.dot(Vector(d)) > .05 else -1)
        return min(s) >= 0 and sum(s) >= 3

    w = points(top.data)
    A = BVHTree.FromPolygons(w.tolist(), tri(top).tolist(), all_triangles=True)
    c, *_ = np.linalg.lstsq(np.c_[w[:, :2], np.ones(len(w))], w[:, 2], rcond=None)
    rel, lev, dn, u = np.empty((n, n), np.float32), np.empty((n, n), np.float32), Vector((0, 0, -1)), Vector((0, 0, 1))
    high, over = float(w[:, 2].max()) + 5, 0
    for j in range(n):
        y = ((j + .5) / n - .5) * SIZE
        for i in range(n):
            x = ((i + .5) / n - .5) * SIZE
            p = A.ray_cast(Vector((x, y, high)), dn)[0]
            z = p.z if p else c[0] * x + c[1] * y + c[2]
            lev[j, i] = z
            q, m = T.ray_cast(Vector((x, y, z + 1e-4)), u)[:2]
            g, e = T.ray_cast(Vector((x, y, z + 1e-4)), dn)[:2]
            inside = q is not None and m.z > .05 and q.z - z < 2.5      # the next face above looks up and is near: inside the ground; higher ones are bridge parapets without an underside
            if p and g and e.z > .05 and not inside:        # below lies a face that looks up: the river bed
                rel[j, i] = g.z - z
                over += q is not None
            else:                                           # ground, also where a stone is set into it
                rel[j, i] = q.z - z if inside else .5
            if PIER and rel[j, i] < 0 and pier(x, y, z):
                rel[j, i] = .5
    # ducks: middle in metres from the corner of the block, direction they look to
    P = [points(o.data) for o in sc.objects if o.type == "MESH" and o.name.startswith(("hex__", "things__"))]
    P = np.concatenate(P) if P else np.zeros((0, 3), np.float32)
    P = P[(abs(P[:, :2]) < 11.99).all(1)]
    ij = ((P[:, :2] / SIZE + .5) * n).astype(int)
    l = P[:, 2] - lev[ij[:, 1], ij[:, 0]]
    P = P[(l > -.12) & (l < .45)]
    ij = ((P[:, :2] + 12) * 10).astype(int).clip(0, 239)
    G = np.zeros((242, 242), bool)
    for a in (0, 1, 2):
        G[ij[:, 0] + a, ij[:, 1] + 1] = G[ij[:, 0] + 1, ij[:, 1] + a] = True
    G = F.labels(G)
    lab, ducks = G[ij[:, 0] + 1, ij[:, 1] + 1], []
    for q in np.unique(lab):
        Q = P[lab == q]
        e = np.ptp(Q, axis=0)
        if len(Q) < 200 or max(e[:2]) > .9 or max(e[:2]) < .2 or e[2] < .12:
            continue
        m = (Q.max(0) + Q.min(0))[:2] / 2
        if rel[int((m[1] / SIZE + .5) * n), int((m[0] / SIZE + .5) * n)] > 0:
            continue
        t = Q[Q[:, 2] > Q[:, 2].max() - .06][:, :2].mean(0) - m
        t /= np.hypot(*t) + 1e-6
        ducks.append((m[0] + 12, m[1] + 12, t[0], t[1]))
    log("%s: water %.1f %% of the field, %.1f %% under a deck, middle depth %.2f m, %d ducks, %.0f s" % (KEY, 100 * (rel < 0).mean(), 100 * over / n / n, -np.median(rel[rel < 0]), len(ducks), time.time() - T0))
    np.savez(f, rel=rel, level=lev, ducks=np.array(ducks).reshape(-1, 4), down=DOWN())
    return rel, lev


def sky_picture():
    """what the water mirrors: brighter at the horizon, deeper blue above, soft clouds; seen by mirror rays only"""
    h, w = 512, 1024
    el = (np.arange(h) + .5) / h * 180 - 90
    z = np.sin(np.radians(el))[:, None, None]              # low: far trees and hills, dark;  higher: bright winter sky.  Calm water looks at 0.58, so every ripple gets a dark and a light side
    s = sst(.46, .80, z)
    c = np.array([.26, .33, .37]) * (1 - s) + np.array([3.2, 3.6, 3.9]) * s
    n = 1024
    q = waves(21, 1.5, 9.0, stretch=1.6, n=n)[:h, :w]
    q = (q - q.mean()) / q.std()
    c = c * (1 + .22 * np.clip(q, -2, 2))[..., None]
    c = np.where(el[:, None, None] < 0, np.array([.30, .33, .33]), c)
    return picture("sky", c)


def leaves(sc, run, lev):
    """floating leaves of the scene -> loose lines along the current; same leaves, same number.  A leaf = 12 points in a row (4 triangles)"""
    P, full, n, turn = [], run["dry"].copy(), run["dry"].shape[0], DOWN() > 0
    level = lambda v: lev[tuple(((v[..., k] / SIZE + .5) * lev.shape[0]).astype(int).clip(0, lev.shape[0] - 1) for k in (1, 0))]
    for o in sc.objects:
        if o.type == "MESH" and o.name.startswith("hex__"):
            v = points(o.data)
            if abs(v[:, 2] - level(v)).max() < .06 and len(v) % 12 == 0:
                P.append((o, v.reshape(-1, 12, 3)))
            else:                                           # ducks and whatever else is in the water: keep clear of them
                v = v[abs(v[:, 2] - level(v)) < .5]
                i, j = (((v[:, k] / SIZE + .5) * n).astype(int).clip(0, n - 1) for k in (0, 1))
                full[(i, j) if SIDEWAYS() else (n - 1 - j if turn else j, i)] = True
    c = sum(len(v) for _, v in P)
    wide = max([float(np.ptp(v[..., :2], axis=1).max()) for _, v in P] + [0])
    if not c or wide > .3:
        log("FLAG leaves not moved: %d pieces, widest %.2f m" % (c, wide))
        return []
    T = F.leaves(run, c, full)
    if len(T) < c:
        log("FLAG places for %d of %d leaves" % (len(T), c))
    r = np.random.default_rng(3)
    T = [T[q] for q in r.permutation(len(T))]
    T = [(y, x, math.pi / 2 - t) for x, y, t in T] if SIDEWAYS() else [(x, -y, -t) for x, y, t in T] if turn else T
    q = 0
    for o, v in P:
        v = v.copy()
        for leaf in v:
            if q >= len(T):
                break
            m = leaf.mean(0)
            a = leaf[:, :2] - m[:2]
            w, e = np.linalg.eigh(a.T @ a)
            t = T[q][2] - math.atan2(e[1, 1], e[0, 1])
            C, S = math.cos(t), math.sin(t)
            leaf[:, 2] += level(np.array(T[q][:2])) - level(m)
            leaf[:, 0], leaf[:, 1] = a[:, 0] * C - a[:, 1] * S + T[q][0], a[:, 0] * S + a[:, 1] * C + T[q][1]
            q += 1
        o.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
        o.data.update()
    log("flow: %d stones and bank points with a trail, %d leaves moved, longest side %.2f m" % (len(run["stops"]), q, wide))
    return [o for o, _ in P]


def simulated():
    """height of the simulated surface in metres on the grid of the other fields; the strongest trails are held back"""
    d = os.path.join(ROOT, "cached", "bergama_octane", "incoming", "water_surface")
    if KEY.startswith("e2_"):
        h, s = np.load(os.path.join(d, "e2_water_height_m.npy")).T, np.load(os.path.join(d, "e2_solid.npy")).T      # first index there is x
    else:
        q = np.load(os.path.join(OUT, KEY + "_surface.npz"))
        h, s = q["h"], q["solid"]
    h = np.where(s, 0, h - h[~s].mean()).astype(np.float32)
    h *= 1 - sst(.0, .6, blur(s.astype(np.float32), 1.5))
    r = np.sqrt(np.maximum(blur(h * h, 8), 1e-12))
    top = 1.6 * float(np.median(r[~s]))
    log("simulation: %.2f mm in the middle, strongest place %.2f mm, held at %.2f mm" % (np.median(r[~s]) * 1000, r.max() * 1000, top * 1000))
    return up(h * np.minimum(1, top / r))


def main():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(BL, KEY + ".blend"))
    sc = bpy.context.scene
    k = next(n for g in bpy.data.node_groups for n in g.nodes if n.bl_idname == "OctanePathTracingKernel")
    top = next(o for o in sc.objects if o.name.startswith("water__top"))
    side = [o for o in sc.objects if o.name.startswith("water__side")]
    c = points(top.data)
    WL = float(np.median(c[:, 2]))
    if KEY.startswith("e2_"):                               # e2 stays as Aras picked it
        Z, lev, across = bed(sc) - WL, np.full((8, 8), WL), None
    else:
        Z, lev = look(sc, top)
        if VN == "prep":
            return
        across = np.load(os.path.join(OUT, KEY + "_surface.npz"))["s"]
        across = across[np.ix_(*[((np.arange(300) + .5) * across.shape[0] / 300).astype(int)] * 2)]
    turn = (lambda a: a[::-1]) if DOWN() > 0 else (lambda a: a)
    d = np.clip(-Z, 0, 3)
    wet = d > 0
    near = np.clip(blur((~wet).astype(np.float32), 30) * 2.2, 0, 1)
    tr, solid = np.zeros_like(d), turn((Z > 0) & (Z < 1.2))
    row = np.zeros(d.shape[1], np.float32)
    J = range(d.shape[0] - 1, -1, -1) if FLOW < 0 else range(d.shape[0])
    for j in J:                                             # calm trail behind everything that stands in the water, fading over about 1.6 m
        row = np.maximum(solid[j], (np.roll(row, 1) + 2 * row + np.roll(row, -1)) / 4 * math.exp(-SIZE / d.shape[0] / 1.6))
        tr[j] = row
    run = F.river(turn(Z), 0.0, across=None if across is None else turn(across)) if LOOK.get("flow") else None
    h, e = (turn(q) for q in height(turn(up(near)), up(tr), run))
    if LOOK.get("sim"):
        h = h + LOOK["sim"] * simulated()
    afloat = leaves(sc, run, lev) if run else []
    gy, gx = np.gradient(h, SIZE / PX)
    nrm = np.stack([-gx, -gy, np.ones_like(h)], -1)
    nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
    log("water level %.3f, depth middle value %.2f m, steepness %.3f on average, %.0f s" % (WL, np.median(d[wet]), np.hypot(gx, gy).mean(), time.time() - T0))
    body = 1 - np.exp(-LOOK["murk"] * blur(d, 1.0))
    deep = sst(.05, .35, blur(d, 6))
    big = up((.65 * (1 - run["band"]) + .35 * patches(31, 3.0, 9.0, 2.0, n=1024)).astype(np.float32)) if run else up(patches(31, 3.0, 9.0, .5))
    big = turn(big)
    far = up(1 - sst(.12, .50, blur((~wet).astype(np.float32), 170)))[..., None]
    col = 1 / np.array(LOOK.get("tint", (1, 1, 1))) * (lin(LOOK["thin"]) * (1 - up(deep))[..., None] + (lin(LOOK["bank"]) * (1 - far) + lin(LOOK["body"]) * far) * up(deep)[..., None]) * (.88 + .24 * big)[..., None]
    log("body: share of its colour at 5 / 15 / 40 cm depth %s" % [round(1 - math.exp(-LOOK["murk"] * q), 2) for q in (.05, .15, .40)])

    # the cloudy body: a thin layer just under the surface, the deeper the denser
    lay = top.copy()
    lay.data = top.data.copy()
    lay.name = "water_body"
    lay.data.transform(__import__("mathutils").Matrix.Translation((0, 0, -.012)))
    sc.collection.objects.link(lay)
    m, nt, u = mat("water_body", "OctaneDiffuseMaterial")
    nt.links.new(tex(nt, picture("body_col", col)), u.inputs["Diffuse"]); nt.links.new(tex(nt, picture("body_share", up(body))), u.inputs["Opacity"])
    lay.data.materials.clear(); lay.data.materials.append(m)
    # the surface: mirrors and lets light through, bent as in water
    m, nt, u = mat("water_surface", "OctaneSpecularMaterial")
    nt.links.new(tex(nt, picture("normal", nrm * .5 + .5)), u.inputs["Normal"])
    nt.links.new(tex(nt, picture("mirror", np.clip(.70 + .30 * (.7 * e + .3 * big), 0, 1))), u.inputs["Reflection"])
    u.inputs["Index of refraction"].default_value, u.inputs["Roughness"].default_value, u.inputs["Fake shadows"].default_value = 1.333, .02, True
    if "tint" in LOOK:
        u.inputs["Transmission"].default_value = LOOK["tint"]
    top.data.materials.clear(); top.data.materials.append(m)
    top.octane.shadow_visibility = False
    for p in top.data.polygons:
        p.use_smooth = True
    ms, nt, u = mat("water_cut", "OctaneDiffuseMaterial")
    u.inputs["Diffuse"].default_value = tuple(lin(LOOK["body"]) * .9)
    for o in side:
        o.data.materials.clear(); o.data.materials.append(ms)

    # the sky for mirror rays only
    wt = sc.world.node_tree
    out, env = (next(n for n in wt.nodes if n.bl_idname == q) for q in ("OctaneEditorWorldOutputNode", "OctaneTextureEnvironment"))
    vis, j = wt.nodes.new("OctaneTextureEnvironment"), wt.nodes.new("OctaneSpherical")
    im = tex(wt, sky_picture())
    wt.links.new(j.outputs[0], im.node.inputs["Projection"]); wt.links.new(im, vis.inputs["Texture"]); wt.links.new(vis.outputs[0], out.inputs["Visible Environment"])
    vis.inputs["Reflections"].default_value, vis.inputs["Backplate"].default_value, vis.inputs["Refractions"].default_value = True, False, False
    sun = next(n for n in bpy.data.objects["sun"].data.node_tree.nodes if n.bl_idname == "OctaneTextureEmission").inputs["Power"]
    sky, mir = env.inputs["Power"], vis.inputs["Power"]
    mir.default_value = sky.default_value

    cx, cy, fw, fh, full, spp = VIEW[VN]
    cam = sc.camera
    cam.data.lens /= fw
    cam.data.shift_x, cam.data.shift_y = (cx - .5) / fw, (.5 - cy) * 9 / 16 / fw
    W, H = round(full * fw), round(full * 9 / 16 * fh)
    path = os.path.join(OUT, "%s_%s" % (KEY, MODE))
    for q, f in (("sun", "sun"), ("sky", "sky"), ("mirror", "sky")):
        shutil.copy(os.path.join(BL, "_card_%s.npy" % f), os.path.join(OUT, "_card_%s.npy" % q))
    B = json.load(open(os.path.join(ROOT, "cached", "bergama_octane", "blocks", KEY, "bake.json")))
    warm = json.load(open(os.path.join(OUT, "sun_colour.json")))
    R.split(sc, path, W, H, spp, k, {"sun": sun, "sky": sky, "mirror": mir}, {"sun": warm, "sky": None, "mirror": None}, OUT, log)
    # which pixels are water: the water glows, everything else is black
    sun.default_value = sky.default_value = mir.default_value = 0.0
    g, nt, u = mat("glow", "OctaneDiffuseMaterial")
    e_ = nt.nodes.new("OctaneTextureEmission")
    e_.inputs["Texture"].default_value, e_.inputs["Power"].default_value, e_.inputs["Surface brightness"].default_value = (1, 1, 1), 1.0, True
    for q in e_.inputs:                                     # seen by the camera only, lights nothing
        if any(w in q.name.lower() for w in ("illum", "visible on diffuse", "visible on specular", "visible on scatter")):
            q.default_value = False
            log("mask lamp: %s off" % q.name)
    nt.links.new(e_.outputs[0], u.inputs["Emission"]); u.inputs["Diffuse"].default_value = (0, 0, 0)
    lay.hide_render = True
    for o in side + [top] + afloat:                         # moved leaves count as water: the land picture has them in the old places
        o.data.materials.clear(); o.data.materials.append(g)
    a = R.raw(sc, path + "_mask", W, H, 64, k, False, log)
    log("mask: largest %.4g, water covers %.3f of the picture, middle values %.3f" % (a[..., :3].max(), (a[..., 1] > .5 * a[..., 1].max()).mean(), ((a[..., 1] > .1 * a[..., 1].max()) & (a[..., 1] < .9 * a[..., 1].max())).mean()))


for KEY in KEYS:
    LOG.clear()
    T0 = time.time()
    try:
        main()
    except Exception:
        import traceback
        log("FLAG stopped: " + traceback.format_exc())
    finally:
        open(os.path.join(OUT, "%s_%s.txt" % (KEY, MODE)), "w", encoding="utf-8").write("\n".join(LOG))
