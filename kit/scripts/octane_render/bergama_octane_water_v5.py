# -*- coding: utf-8 -*-
"""Bergama: river water V7 for the Octane blocks, clear and shallow.  v5, 28 Dec 2026
v5: Aras "water is still our weakspot": clear water in place of the dark sheet, gravel bed with loose pebbles, cobbles and rocks, wet stony edge, calm waves, the cut faces open.  RECIPE holds every number.
v4: streaks and foam;  v3: any block, level from the block itself, river to high y mirrored back
Run     blender.exe --background --python bergama_octane_water_v5.py -- <block> V7-<view>        views as in v1 (shore2 = close up at double size, full, stones ...)
Before  bergama_water_v7_prep_v1.py (ground, level, ducks), bergama_water_liquid_v1.py (current), bergama_water_waves_v1.py (waves)
What    The painted layer of V1 to V6 is gone.  Closed water body, bent light 1.333, real loss and scatter of light with depth (table BODY); surface = the simulated waves as true shape;
        dark wet line on stones and bank; mirrors the real bank, plants and people and the soft sky of V6.  Leaves lie on the waves.
Writes  output/bergama_octane/water/<block>_V7-<view>_{sun,sky,mirror,mask}.npy;  picture: bergama_water_tone_v2.py
Works when the .txt has no FLAG line."""
import ast, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy, bmesh, random, re
from mathutils import Matrix
import bergama_water_streaks_v1 as MARK
import bergama_water_current_v1 as CU
import bergama_river_piece_v1 as RP
import bergama_library_table_v1 as LT
import bergama_octane_library_v1 as LL
import bergama_orbx_v1 as OX
ARG = sys.argv[sys.argv.index("--") + 1:][:2]
OPEN = "open" in sys.argv               # third word "open": one more light pass, the sky mirrored in the water without deck and walls; the picture mixes half of it into dark mirrored places
PART = next((q for q in sys.argv if re.fullmatch(r"\dof\d", q)), "")      # word "1of2": only this upright strip of the picture, 64 pixels over the seam; bergama_water_tone_v2.py joins them (BGA_STRIPS=2)
OOC = "ooc" in sys.argv                 # pictures of the surfaces may lie in normal memory
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [ARG[0], "V6-full"]
_t = open(os.path.join(HERE, "bergama_octane_water_v1.py"), encoding="utf-8").read()
__file__ = os.path.join(HERE, "bergama_octane_water_v1.py")
exec(compile(_t[:_t.index("\nfor KEY in KEYS:")], "water_v1", "exec"), globals())
MODE = ARG[1]
VER, VN = MODE.split("-")
VIEW["shore2"] = (.43, .62, .36, .36, 3840, 500)
VIEW["edge2"] = (.36, .64, .20, .20, 5760, 500)
VIEW["close"] = (.62, .70, .36, .36, 3840, 300)         # lawn seats: grass, edge, open water, a piece of the cut
VIEW["tiny"], VIEW["check"] = (.5, .5, 1, 1, 854, 200), (.5, .5, 1, 1, 1280, 200)      # Aras 31 Dec: 480p is enough for first tests; check = where stones and water are judged
RECIPE = dict(
    dig=.30,                                                # the middle of the river lies this much lower, metres (the built deep line is 60 cm deep); its place in the block is a look choice
    stones=1.5, calm=.045,                                      # gain on the tones of the wet river stones;  wind waves smoothed over this many metres: the bed stays readable from above
    size=(.06, .18, .18, .45),                              # river stones, smallest and largest pebble and cobble, metres
    swallow=RP.WATER["swallow"], scatter=RP.WATER["scatter"],       # light in the water per metre (red, green, blue): swallowed, scattered back; the same at every depth
    bed="84735E", bed_m=5.0,                                           # mean colour of the gravel inside the .orbx and width of its picture in metres (stones of about 25 mm); the water makes it darker and greener
    lift=(.26, .36, .30),                                   # factor on the finished bed colour (red, green, blue), may be above 1: at 84735E the bed stayed so dark that the water looked like mud (quay test, 29 Dec)
    speed=.80,                                              # middle of the current, metres a second: sets the waves behind stones; look choice
    mounds=.04,                                             # the bed rises in soft banks by up to this, metres: light and dark water
    net=.60,                                                # light net of the sun on the bed: darkest share taken off
    strip=(.40, 1.10),                                      # stony strip between water and grass, metres
    pebbles=(80, 150), cobbles=(20.0, 24.0), rocks=48,           # stones per square metre far from and at the edge;  rocks 26 to 68 cm long, partly buried, that break the surface, whole block
    deep=.30,                                               # the water looks as deep as this, metres: the deep line in the accepted river picture
    wind=.35,                                               # share of the wind waves that all renders have in common
    foam=0.0,                                               # cover of the thin broken lines behind rocks
    wet=((.04, .20), (.08, .20), (.14, .18)))               # wet line in three layers: height above the water, cover
RECIPE.update(pebbles=(20, 150), cobbles=(1.0, 20.0), size=(.04, .16, .16, .45), deep=.6, wind=.8, calm=.03, scatter=(.14, .18, .20), swallow=(1.3, .85, .80))      # after e2_calc_9 beside the picture of 27 Dec: bed clear at the bank only, grey-blue further out, crisper waves
RECIPE.update(boulders=0.0, boulder=(.45, 1.10), swell=0.0, cloud=16, uneven=False)
RECIPE.update(scatter=RP.WATER["scatter"], swallow=RP.WATER["swallow"], deep=.30, lift=(.62, .64, .56), pebbles=(70, 150), cobbles=(7.0, 20.0), size=(.05, .16, .18, .50), boulders=.45, wind=.8, calm=.05, swell=.03, cloud=7, uneven=True)      # Aras 31 Dec 16:26 on calc_9: "Those look like older water".  Clear water of the river picture he praised: 4 times less scattered light, half the density, a bright bed of gravel, stones and big mossy stones to the far edge, long soft waves in place of even ripples, clouds with edges in the mirror
RECIPE.update(mix=None, blue=.35)                           # mix: our own long waves + this share of the calculated ones (None = calculated ones alone when they are there);  blue: share of the sky's colour in the mirror
RECIPE.update(mix=.15, wind=.40, calm=.10, swell=.010, speed=.50, pebbles=(25, 150), cobbles=(3.0, 20.0), boulders=.15, tones=.45)      # Aras 1 Jan 21:08 on the sheet of 13: "these waters are too dense for this big pictures", on our long waves "even calmer than this", "make it match with our outdoor renders however make it more calmer".  Colour, index and sky stay those of the outdoor river;  tones: share of the contrast between the stones that stays
RECIPE.update(clouds=False, mix=.5)                         # Aras 1 Jan 22:56 "no in every render please": the shared calm calculated water (main 62d084d5) under the normal sky; mix .5 = half of its relief on our long waves
RECIPE.update(dig=.08, clear=.65, blue=.60)                 # 2 Jan, edge block 1 came out darker and greener than the accepted water: about 38 cm of water instead of 60, 0.65 of the density, more of the sky's blue in the mirror; tried on the saved light of block 1, tone step 1.0 0 0 1.2
RECIPE.update(dense=0.0)                                    # more plants on soil and bank (share of those that are there), more rushes, dry stones and rocks (Aras 31 Dec 17:33: "make the scenes more detailed")
RECIPE.update(rounded=True, earth=(.45, .43, .46))          # the bank of 27 Dec that Aras called good: rounded boulders, dark brown soil (factor on the sandy ground picture; None = off)
RECIPE.update(slope=0.0, fill=0.0)                         # slope: metres of depth per metre from a planted bank; fill: plants per square metre thrown over the whole bare bank
RECIPE.update(json.loads(os.environ.get("BGA_WATER", "{}")))
if RECIPE["rounded"]:                                       # the library's round river stones and its granite as boulders, in place of the sharp yellow sandstone
    LT.STONES = LT.PEBBLES + [q for q in LT.STONES if "Granite" in q]
WET = RECIPE["wet"]
INDEX = RP.WATER["index"]                            # as in every other render
GLINT = (51.0, 53.0, 60.0)              # bright ring in the mirror sky, seen only by the steepest crests: few small sun glints (look choice)
S = 24.0
B_HARD = KEY.startswith(("c1_", "j_", "i2_", "g_", "b1_", "d2_"))      # straight walls and steps: no plants over the water


_q = np.load(os.path.join(OUT, KEY + "_prep.npz"))
REL, LEVEL = _q["rel"].astype(np.float32), _q["level"].astype(np.float32)        # ground above the water and level of the water, 1200 x 1200, true directions
TURN = DOWN() > 0                       # the simulation runs to low y; this block's river runs to high y: mirrored
FIT = np.linalg.lstsq(np.stack([a.ravel()[::97] for a in (*np.meshgrid((np.arange(1200) + .5) / 50 - 12, (np.arange(1200) + .5) / 50 - 12), np.ones((1200, 1200)))], 1), LEVEL.ravel()[::97], rcond=None)[0]


def plane(x, y):
    """level of the still water at x, y"""
    q, p = np.clip((np.asarray(x) + 12) * 50 - .5, 0, 1198.99), np.clip((np.asarray(y) + 12) * 50 - .5, 0, 1198.99)
    i, j = q.astype(int), p.astype(int)
    s, t = q - i, p - j
    return (LEVEL[j, i] * (1 - s) + LEVEL[j, i + 1] * s) * (1 - t) + (LEVEL[j + 1, i] * (1 - s) + LEVEL[j + 1, i + 1] * s) * t


def pick(a, x, y):
    """value of a wave grid (28 x 28 m) at x, y"""
    n = a.shape[0]
    q, p = np.clip((x + 14) / 28 * n - .5, 0, n - 1.001), np.clip((y + 14) / 28 * n - .5, 0, n - 1.001)
    i, j = q.astype(int), p.astype(int)
    s, t = q - i, p - j
    return (a[j, i] * (1 - s) + a[j, i + 1] * s) * (1 - t) + (a[j + 1, i] * (1 - s) + a[j + 1, i + 1] * s) * t


def at(a, x, y):
    """value of a 1200 x 1200 map of the block at x, y"""
    q, p = np.clip((np.asarray(x) + 12) * 50 - .5, 0, 1198.99), np.clip((np.asarray(y) + 12) * 50 - .5, 0, 1198.99)
    i, j = q.astype(int), p.astype(int)
    s, t = q - i, p - j
    return (a[j, i] * (1 - s) + a[j, i + 1] * s) * (1 - t) + (a[j + 1, i] * (1 - s) + a[j + 1, i + 1] * s) * t


# ---- helpers of the blocks script (materials, instances), taken from its file so there is one version of them
_H = dict(bpy=bpy, os=os, np=np, math=math, log=log, SHEEN=.35, PUT={}, __file__=os.path.join(HERE, "bergama_octane_blocks_v5.py"))
_p = os.path.join(HERE, "bergama_octane_blocks_v5.py")
exec(compile(ast.Module([n for n in ast.parse(open(_p, encoding="utf-8").read()).body if isinstance(n, ast.FunctionDef) and n.name in ("tree", "pic", "plain", "spread", "canopy_new", "thin_edges", "box_uv")], []), _p, "exec"), _H)


def true_ground(sc):
    """height of the solid ground above the water from the meshes themselves: the older map has gaps along the shore"""
    V, F_, k = [], [], 0
    for o in sc.objects:
        if o.type == "MESH" and re.match("site__(bank|soil|riverbed|lawn|ground|meadow|rock|path)", o.name):
            o.data.calc_loop_triangles()
            t = np.empty(len(o.data.loop_triangles) * 3, np.int32); o.data.loop_triangles.foreach_get("vertices", t)
            V.append(points(o.data)); F_.append(t.reshape(-1, 3) + k); k += len(V[-1])
    T = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F_).tolist(), all_triangles=True)
    Z, d, g = REL + LEVEL, Vector((0, 0, -1)), (np.arange(1200) + .5) / 50 - 12
    for j in range(1200):
        for i in range(1200):
            p = T.ray_cast(Vector((g[i], g[j], 200.0)), d)[0]
            if p:
                Z[j, i] = p.z
    return (Z - LEVEL).astype(np.float32)


def brown(sc, which=("site__bank", "site__soil"), f=None):
    """soil and bank take a darker brown: a factor on their own ground picture"""
    n, new = 0, {}
    for o in sc.objects:
        if o.type != "MESH" or not o.name.startswith(which):
            continue
        for i, m in enumerate(o.data.materials):
            if not m or not m.use_nodes:
                continue
            if m.name not in new:
                c = m.copy(); nt = c.node_tree
                for u in [q for q in nt.nodes if q.inputs.get("Albedo") or (f and q.inputs.get("Base color"))]:
                    a, k = u.inputs.get("Albedo") or u.inputs["Base color"], nt.nodes.new("OctaneMultiplyTexture")
                    g = nt.nodes.new("OctaneRGBColor"); g.a_value = tuple(f or RECIPE["earth"])
                    if a.is_linked:
                        nt.links.new(a.links[0].from_socket, k.inputs["Texture 1"])
                    else:
                        b = nt.nodes.new("OctaneRGBColor"); b.a_value = tuple(a.default_value)[:3]
                        nt.links.new(b.outputs[0], k.inputs["Texture 1"])
                    nt.links.new(g.outputs[0], k.inputs["Texture 2"]); nt.links.new(k.outputs[0], a); n += 1
                new[m.name] = c
            o.data.materials[i] = new[m.name]
    log("%scolour factor on %s: %d materials" % ("" if n else "FLAG ", which[0], n))


PLANKS = ((.84, .89, 1.0), (.66, .70, .79), (.76, .82, .93))      # three tones of the boards: factors on the oak, a little greyer than before (the orange floor looked painted)


def planks(sc):
    """every board of a wooden deck gets one of three tones and its own height, up to 3 mm (Aras 1 Jan 2027: "make the wooden pavement over here more 3D just like real life outside wooden floor, right now it looks like a vinyl")"""
    R_, n = np.random.default_rng(5), 0
    for o in sc.objects:
        if o.type != "MESH" or not o.name.startswith("stones__deck") or not len(o.data.polygons) or not o.data.materials or not o.data.materials[0]:
            continue
        me = o.data; v = points(me); me.calc_loop_triangles()
        t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3)
        _, w = np.unique(np.round(v, 3), axis=0, return_inverse=True); w = w.reshape(-1)
        k, up_ = w[t], np.arange(w.max() + 1)
        while True:                                         # triangles that share points are one board
            m = up_[k].min(1); new = up_.copy()
            for c in range(3):
                np.minimum.at(new, k[:, c], m)
            new = new[new]
            if (new == up_).all():
                break
            up_ = new
        b = up_[w]                                          # board of each point
        ids, b = np.unique(b, return_inverse=True); b = b.reshape(-1); n += len(ids)
        v = v.copy(); v[:, 2] -= R_.uniform(0, .003, len(ids))[b]
        me.vertices.foreach_set("co", v.astype(np.float32).ravel())
        m0 = me.materials[0]; me.materials.clear()
        for f_ in PLANKS:
            c = m0.copy(); nt = c.node_tree
            for u in [q for q in nt.nodes if q.inputs.get("Albedo") or q.inputs.get("Base color")]:
                a, k_, g = u.inputs.get("Albedo") or u.inputs.get("Base color"), nt.nodes.new("OctaneMultiplyTexture"), nt.nodes.new("OctaneRGBColor")
                g.a_value = f_
                if a.is_linked:
                    nt.links.new(a.links[0].from_socket, k_.inputs["Texture 1"])
                else:
                    q = nt.nodes.new("OctaneRGBColor"); q.a_value = tuple(a.default_value)[:3]
                    nt.links.new(q.outputs[0], k_.inputs["Texture 1"])
                nt.links.new(g.outputs[0], k_.inputs["Texture 2"]); nt.links.new(k_.outputs[0], a)
            me.materials.append(c)
        first = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_start", first)
        lv_ = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", lv_)
        me.polygons.foreach_set("material_index", R_.choice(3, len(ids), p=(.5, .25, .25))[b[lv_[first]]].astype(np.int32)); me.update()
    log("wooden deck: %d boards in three tones" % n)


def round_rocks(sc):
    """the big rocks of the finished scene: every sharp sandstone takes the shape and surface of a rounded river stone, in the same place, size and height"""
    LIB = LL.Lib(os.path.join(ROOT, "cached", "render_library_kit"), _H["tree"], _H["pic"], _H["plain"], log)
    P, rnd, n = [me for me in (LIB.load(k) for k in LT.PEBBLES) if me], random.Random(7), 0
    if not P:
        log("FLAG no river stones in the kit, the rocks stay sharp"); return
    for me in list(bpy.data.meshes):
        if not me.users or me in P or not len(me.vertices) or not ("Rock_Sandstone" in me.name or me.name.startswith("boulder_") or me.name.startswith("lib_") and "Rock_Granite" in me.name):
            continue
        src = P[n % len(P)] if me.name.startswith("lib_") else rnd.choice(P)
        (a, b), (c, d) = LL.box(me), LL.box(src)
        v = points(src)
        turn = (b[0] - a[0] > b[1] - a[1]) != (d[0] - c[0] > d[1] - c[1])      # long side on long side
        if turn:
            v = np.stack([-v[:, 1], v[:, 0], v[:, 2]], 1)
        lo, hi = v.min(0), v.max(0)
        v = a + (v - lo) / np.maximum(hi - lo, 1e-6) * (b - a)
        g = bmesh.new(); g.from_mesh(src); g.verts.ensure_lookup_table()
        for q, w_ in zip(g.verts, v):
            q.co = w_
        me.clear_geometry(); g.to_mesh(me); g.free()
        me.materials.clear()
        for m in src.materials:
            me.materials.append(m)
        me.shade_smooth(); me.update(); n += 1
    log("%srounded rocks: %d shapes" % ("" if n else "FLAG ", n))


def skirt(sc):
    """dark face below the bed on the four cut sides, just behind them: closes the gap that opens where the bed was lowered"""
    V, F_ = [], []
    g = np.linspace(-11.985, 11.985, 600)
    for ax, c in ((0, 11.985), (0, -11.985), (1, -11.985), (1, 11.985)):
        x_, y_ = (np.full(600, c), g) if ax == 0 else (g, np.full(600, c))
        rel, z = at(REL, x_, y_), plane(x_, y_)
        for i in range(599):
            if rel[i] < -.02 and rel[i + 1] < -.02:
                k = len(V)
                V += [(x_[j], y_[j], z[j] + rel[j] - e) for j, e in ((i, .0), (i + 1, .0), (i + 1, .45), (i, .45))]
                F_.append((k, k + 1, k + 2, k + 3))
    if not V:
        return
    me = bpy.data.meshes.new("skirt"); me.from_pydata(V, [], F_)
    me.materials.append(_H["plain"]("skirt", (.0110, .0086, .0065), .9, 0))
    sc.collection.objects.link(bpy.data.objects.new("skirt", me))


def shore(rel):
    """distance to the water line in metres: + on land, - in the water"""
    from mathutils.kdtree import KDTree
    g = (np.arange(1200) + .5) / 50 - 12
    w = blur(rel, 1.5) < 0
    e = np.zeros_like(w); e[1:] |= w[1:] != w[:-1]; e[:, 1:] |= w[:, 1:] != w[:, :-1]
    J, I = np.nonzero(e)
    T = KDTree(len(J))
    for n, (j, i) in enumerate(zip(J, I)):
        T.insert((g[i], g[j], 0), n)
    T.balance()
    D = np.full(rel.shape, 9.0, np.float32)
    for j, i in zip(*np.nonzero((rel < .9)[::2, ::2])):
        D[2 * j:2 * j + 2, 2 * i:2 * i + 2] = T.find((g[2 * i], g[2 * j], 0))[2]
    return np.where(w, -D, D)


def bed_skin(sc, D, w, sunlight):
    """gravel over bed, bank below the water and the stony strip beside it"""
    g = np.linspace(-12, 12, 601)
    X, Y = np.meshgrid(g, g)
    d, w_ = at(D, X, Y), at(w, X, Y)
    use = (d < w_) & (np.abs(at(REL, X, Y)) < 3)
    z = at(LEVEL + REL, X, Y) - .004 + .016 * sst(0, .15, w_ - d)
    c = use[1:, 1:] & use[:-1, 1:] & use[1:, :-1] & use[:-1, :-1]
    if B_HARD:                                              # not over steps and walls
        c &= np.ptp(np.stack([z[1:, 1:], z[:-1, 1:], z[1:, :-1], z[:-1, :-1]]), 0) < .05
    j, k = np.nonzero(c)
    q = j * 601 + k
    F_ = np.stack([q, q + 1, q + 602, q + 601], 1)
    us, inv = np.unique(F_, return_inverse=True)
    v = np.stack([X.ravel()[us], Y.ravel()[us], z.ravel()[us]], 1)
    me = bpy.data.meshes.new("site__bank_skin")
    me.from_pydata(v.tolist(), [], inv.reshape(-1, 4).tolist())
    me.polygons.foreach_set("use_smooth", np.ones(len(F_), bool))
    ix = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", ix)
    aid, tile = LT.ORBX["riverbed"][0], RECIPE["bed_m"]
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", (v[ix, :2] / tile).astype(np.float32).ravel())
    me.uv_layers.new(name="map").data.foreach_set("uv", ((v[ix, :2] + 12) / S).astype(np.float32).ravel())
    m = OX.orbx_load(os.path.join(ROOT, "cached", "render_library_kit", "gsg", aid), None, 1, lift=0.0, edit=(RECIPE["bed"], 1.0), log=log)
    nt = m.node_tree
    s = next((s for n in nt.nodes for s in n.inputs if s.is_linked and s.name.lower() in ("base color", "albedo", "albedo color", "diffuse")), None)
    if s is None:
        log("FLAG gravel: no colour picture found")
    else:                                                   # light net and large soft patches, laid over the maker's colour
        net = up(sunlight, 2048)                            # reckoned from the surface of the water
        gravel, algae = (sst(a_, b_, MARK.grain(n_, z_, 2048))[..., None] for n_, z_, a_, b_ in ((43, 1.1, -.6, .9), (44, .7, .2, 1.5)))
        a = (1 - RECIPE["net"] + RECIPE["net"] * np.clip(net, 0, 3.5))[..., None] * (1.08 * (1 - gravel) + .75 * gravel) * (1 - algae * np.array([.25, .20, .26])) * np.array(RECIPE["lift"])
        t = tex(nt, picture("bed_light", a.astype(np.float32)))
        u2 = nt.nodes.new("OctaneMeshUVProjection"); u2.inputs["UV set"].default_value = 2
        nt.links.new(u2.outputs[0], t.node.inputs["Projection"])
        k_ = nt.nodes.new("OctaneMultiplyTexture")
        nt.links.new(s.links[0].from_socket, k_.inputs["Texture 1"]); nt.links.new(t, k_.inputs["Texture 2"]); nt.links.new(k_.outputs[0], s)
    me.materials.append(m)
    o = bpy.data.objects.new("site__bank_skin", me)
    sc.collection.objects.link(o)
    log("gravel: %d faces" % len(F_))
    return o


def wet_copy(me, f=(.8, .8, .8), rough=.28):
    """the same scanned stone, wet: darker and smoother"""
    n = me.copy(); n.name = me.name + "_wet"
    for i, m in enumerate(me.materials):
        m = m.copy(); nt = m.node_tree
        for u in [u for u in nt.nodes if u.bl_idname == "OctaneUniversalMaterial"]:
            u.inputs["Roughness"].default_value, u.inputs["Specular"].default_value = rough, .8
            s = u.inputs["Albedo"]
            if s.is_linked:
                k, c = nt.nodes.new("OctaneMultiplyTexture"), nt.nodes.new("OctaneRGBColor")
                c.a_value = f
                nt.links.new(s.links[0].from_socket, k.inputs["Texture 1"]); nt.links.new(c.outputs[0], k.inputs["Texture 2"]); nt.links.new(k.outputs[0], s)
        n.materials[i] = m
    return n


def scatter(sc, D, w):
    """pebbles and cobbles as instances on the bed and the strip, rocks at the edge as objects of their own -> objects, meshes, places of the rocks (x, y, length)"""
    LIB = LL.Lib(os.path.join(ROOT, "cached", "render_library_kit"), _H["tree"], _H["pic"], _H["plain"], log)
    big, small = ([me for me in (LIB.load(k) for k in q) if me] for q in (LT.STONES, LT.PEBBLES))
    r, col = np.random.default_rng(17), bpy.data.collections.new("river_stones")
    sc.collection.children.link(col)
    lump = up(patches(35, .5, 2.2, 1.0), 1200)
    wetm, PUT, n = {}, {}, [0, 0, 0]
    old = set(sc.objects)

    def matrix(me, L, x, y, top=None, sink=.3, under=None):
        a, b = LL.box(me)
        s = L / float(max(b[0] - a[0], b[1] - a[1]))
        q = Matrix.Rotation(r.uniform(0, 2 * math.pi), 4, "Z") @ Matrix.Diagonal((s, s * r.uniform(.8, 1.1), s * r.uniform(.8, 1.1), 1))
        c, hz = q @ Vector((*((a + b) / 2)[:2], 0)), q[2][2]
        g_ = float(at(LEVEL + REL, x, y))
        if under is not None:                               # stays below the water: flatter where it is shallow
            q[2][2] = hz = min(hz, under / (float(b[2] - a[2]) * (1 - sink)))
        z = g_ - float(a[2]) * hz - sink * float(b[2] - a[2]) * hz
        if top is not None:                                 # stands on the ground and breaks the surface: taller where the water is deeper
            q[2][2] = hz = float(np.clip((top - g_ + .03) / float(b[2] - a[2]), hz * .8, hz * 2.2))
            z = g_ - .03 - float(a[2]) * hz
        return Matrix.Translation((x - c.x, y - c.y, z)) @ q

    for kind, (far, near), lo, hi, L_ in ((0, RECIPE["pebbles"], *RECIPE["size"][:2], small), (1, RECIPE["cobbles"], *RECIPE["size"][2:], small), (2, (RECIPE["boulders"], .5 * RECIPE["boulders"] + .01), *RECIPE["boulder"], small)):
        P = r.uniform(-11.85, 11.85, (int(576 * max(near, far) * 1.8), 2))
        d, w_, q = at(D, P[:, 0], P[:, 1]), at(w, P[:, 0], P[:, 1]), at(lump, P[:, 0], P[:, 1])
        dens = np.where(d < 0, far + (near - far) * np.exp(d / .7), near * np.clip(1 - d / np.maximum(w_, .01), 0, 1)) * (.1 + 2.1 * q ** 1.6 if RECIPE["uneven"] else .2 + 1.6 * q)
        if B_HARD:
            dens = np.where((d < -.12) & (at(REL, P[:, 0], P[:, 1]) < -.05), dens, 0)
        P = P[(r.uniform(0, max(near, far) * 1.8, len(P)) < dens)]
        for x_, y_ in P:
            me = L_[r.integers(len(L_))]
            under = None
            if kind == 2:                                   # big stones on the bed, their tops 5 cm or more under the water
                under = -float(at(REL, x_, y_)) - .05
                if under < .10 or at(D, x_, y_) > -.5:
                    continue
            if at(REL, x_, y_) < .10:
                k_ = me.name, 4 if kind == 2 and r.uniform() < .6 else int(r.choice(4, p=(.4, .3, .15, .15)))
                if k_ not in wetm:
                    wetm[k_] = wet_copy(me, tuple(RECIPE["stones"] * (m_ + RECIPE["tones"] * (c - m_)) for m_, c in zip((.65, .66, .63), ((.74, .72, .68), (.56, .62, .68), (1.0, .96, .86), (.40, .43, .44), (.50, .58, .34))[k_[1]])))      # grey, blue-grey, pale, dark: river gravel of several stones
                me = wetm[k_]
            s_ = lo * (hi / lo) ** (r.uniform() ** 1.5)
            if max(abs(x_), abs(y_)) + .62 * s_ > 11.97:    # nothing pokes through the cut faces
                continue
            PUT.setdefault(me.name, []).append(matrix(me, s_, x_, y_, under=under))
            n[kind] += 1
    for nm, Q in PUT.items():
        _H["spread"](col, bpy.data.meshes[nm], Q)
    R_ = []
    if not B_HARD:
        for _ in range(6000):
            if len(R_) >= RECIPE["rocks"]:
                break
            x_, y_ = r.uniform(-11.6, 11.6, 2)
            if not (-.70 < at(D, x_, y_) < .25 and at(lump, x_, y_) > .25 and -.22 < at(REL, x_, y_)):
                continue
            L = .26 + .42 * r.uniform() ** 1.4
            if any(math.hypot(x_ - a, y_ - b) < .55 * (L + c) for a, b, c in R_):
                continue
            me = big[r.integers(len(big))]
            o = bpy.data.objects.new("stones__a_edge_%d" % len(R_), me.copy())
            o.data.transform(matrix(me, L, x_, y_, float(at(LEVEL, x_, y_)) + r.uniform(.03, .15)))
            col.objects.link(o)
            R_.append((x_, y_, L))
    log("river stones: %d pebbles, %d cobbles, %d big stones under water, %d rocks at the edge" % (*n, len(R_)))
    return [o for o in col.objects], R_


def thin_grass(sc, D, w):
    """the strip is stony: most low grass goes there and all of it in the water; reeds stay, a few blades hang over"""
    r, n = np.random.default_rng(23), 0
    for o in sc.objects:
        if not o.name.startswith("places_lib_btq_") or not re.search("Grass|Weed|Flower", o.name):
            continue
        p = points(o.data)
        d, w_ = at(D, p[:, 0], p[:, 1]), at(w, p[:, 0], p[:, 1])
        keep = np.where(d > w_ + .30, 1.0, np.where(d > w_, .6, np.where(d > 0, .08, .0)))
        if re.search("Phalaris|Calamagrostis|Juncus", o.name):
            keep = np.ones(len(p))                         # reeds stand in the water as placed; until 29 Dec those further out than 80 cm were lost
        out = np.flatnonzero(r.uniform(size=len(p)) > keep)
        if len(out):
            b = bmesh.new(); b.from_mesh(o.data); b.verts.ensure_lookup_table()
            bmesh.ops.delete(b, geom=[b.verts[int(i)] for i in out], context="VERTS")
            b.to_mesh(o.data); b.free(); n += len(out)
    log("low plants taken out of the strip and the water: %d" % n)


def dense(sc, D):
    """the plants that are there get neighbours of their own kind, round stones lie between them; only where soil, bank or meadow is open to the sky, never on paving, decks or steps"""
    V, F_, own, k = [], [], [], 0
    for o in sc.objects:
        if o.type == "MESH" and o.name.startswith("site__"):
            v = points(o.data)
            if not len(v):
                continue
            o.data.calc_loop_triangles()
            t = np.empty(len(o.data.loop_triangles) * 3, np.int32); o.data.loop_triangles.foreach_get("vertices", t)
            V.append(v); F_.append(t.reshape(-1, 3) + k); k += len(v)
            own += [2 if re.match("site__(bank|soil)", o.name) else 1 if o.name.startswith("site__meadow") else 0] * (len(t) // 3)
    T = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F_).tolist(), all_triangles=True)
    r, n = np.random.default_rng(61), [0, 0]

    def ground(x, y):
        p, _, i, _ = T.ray_cast(Vector((x, y, 200.0)), Vector((0, 0, -1)))
        return (None, 0) if p is None else (p.z, own[i])
    kinds = max(sum(1 for o in sc.objects if o.type == "MESH" and o.name.startswith("places_lib_btq_") and re.search("Grass|Weed|Flower", o.name) and not re.search("Phalaris|Calamagrostis|Juncus", o.name)), 1)
    for o in list(sc.objects):
        if o.type != "MESH" or not o.name.startswith("places_lib_btq_") or not re.search("Grass|Weed|Flower", o.name) or ("Grass-Cut" in o.name and not RECIPE["fill"]):
            continue
        cut = "Grass-Cut" in o.name                         # short grass only fills the bare soil
        me = o.data
        p, A = points(me), {}
        for a in me.attributes:
            if a.domain == "POINT" and a.data_type == "FLOAT_VECTOR" and a.name in ("turn", "size"):
                q = np.empty(len(p) * 3, np.float32); a.data.foreach_get("vector", q); A[a.name] = q.reshape(-1, 3)
        if len(A) != 2 or not len(p):
            continue
        reed, new = bool(re.search("Phalaris|Calamagrostis|Juncus", o.name)), []
        for i in r.choice(len(p), 0 if cut else min(int(len(p) * RECIPE["dense"] * (.5 if reed else 1)), 1500), replace=True):
            w, s = r.uniform(0, 2 * math.pi), r.uniform(.30, 1.0)
            x, y = float(p[i, 0] + s * math.cos(w)), float(p[i, 1] + s * math.sin(w))
            if max(abs(x), abs(y)) > 11.75:
                continue
            z, kind = ground(x, y)
            if not kind or (at(REL, x, y) < .05 and not reed) or (reed and at(D, x, y) < -.9):
                continue
            new.append(((x, y, z - .01), A["turn"][i] + np.array([0, 0, r.uniform(0, 6.28)]), A["size"][i] * r.uniform(.70, 1.05)))
        if RECIPE["fill"] and not reed:                      # the gaps between the clumps (Aras 2 Jan: bare soil on blocks 1, 2, 5)
            for x, y in r.uniform(-11.75, 11.75, (int(RECIPE["fill"] * 552 / kinds), 2)):
                z, kind = ground(x, y)
                if kind == 2 and at(REL, x, y) > .05:
                    i = r.integers(len(p))
                    new.append(((x, y, z - .01), A["turn"][i] + np.array([0, 0, r.uniform(0, 6.28)]), A["size"][i] * r.uniform(.60, 1.0)))
        if not new:
            continue
        me.vertices.add(len(new))
        me.vertices.foreach_set("co", np.concatenate([p, np.array([q[0] for q in new], np.float32)]).astype(np.float32).ravel())
        for j, a in ((1, "turn"), (2, "size")):
            me.attributes[a].data.foreach_set("vector", np.concatenate([A[a], np.array([q[j] for q in new], np.float32)]).astype(np.float32).ravel())
        me.update(); n[0] += len(new)
    LIB = LL.Lib(os.path.join(ROOT, "cached", "render_library_kit"), _H["tree"], _H["pic"], _H["plain"], log)
    P, PUT = [me for me in (LIB.load(q) for q in LT.PEBBLES) if me], {}
    for x, y in r.uniform(-11.6, 11.6, (int(1400 * RECIPE["dense"]), 2)):      # half buried, most of them small
        z, kind = ground(x, y)
        if kind != 2 or at(REL, x, y) < .10 or not P:
            continue
        me = P[r.integers(len(P))]; a, b = LL.box(me)
        L = .06 + .30 * r.uniform() ** 2.5
        s = L / float(max(b[0] - a[0], b[1] - a[1]))
        PUT.setdefault(me.name, []).append(Matrix.Translation((x, y, z - (float(a[2]) + .35 * float(b[2] - a[2])) * s)) @ Matrix.Rotation(r.uniform(0, 6.28), 4, "Z") @ Matrix.Scale(s, 4)); n[1] += 1
    if PUT:
        col = bpy.data.collections.new("dry_stones"); sc.collection.children.link(col)
        for nm, Q in PUT.items():
            _H["spread"](col, bpy.data.meshes[nm], Q)
    log("denser: %d plants and %d stones more" % tuple(n))


def new_things(sc, D, fx, fy, rocks):
    """stones with moss and rushes of the new packs in the shallow water near the bank (recipe of 31 Dec 2026); natural banks only -> objects"""
    import bergama_new_plants_v1 as NP
    s_ = json.load(open(os.path.join(ROOT, "cached", "edge_blocks", KEY, "scene.json"), encoding="utf-8"))["sun"]["to_sun_local"]
    N, r, old, S_ = NP.New(_H["tree"], _H["pic"], log, math.degrees(math.atan2(s_[0], s_[1]))), np.random.default_rng(12), set(sc.objects), []
    if RECIPE["rounded"]:                                   # no more sharp stones: the rushes stand behind the biggest rocks at the edge
        S_ = [(x, y, L, 0) for x, y, L in sorted(rocks, key=lambda q: -q[2])[:20 if RECIPE["dense"] else 5]]
    for _ in range(9000):
        if len(S_) >= 5 or RECIPE["rounded"]:
            break
        x, y = r.uniform(-10.5, 10.5, 2)
        L = r.uniform(.90, 1.40)
        if not (-2.6 < at(D, x, y) < -.7 and -.42 < at(REL, x, y) < -.10) or any(math.hypot(x - a, y - b) < 2.6 for a, b, *_ in S_) or any(math.hypot(x - a, y - b) < .6 * (L + c) for a, b, c in rocks):
            continue
        if min((math.hypot(x - a, y - b) for a, b, _ in rocks), default=0) > 1.5:      # beside the rocks that are there: alone in the open water a stone looked like a floating thing
            continue
        lev, gr = float(at(LEVEL, x, y)), float(at(LEVEL + REL, x, y))
        q = N.stone(("BIG", "B", "D", "A", "E")[len(S_)], x, y, L, r.uniform(.20, .36), lev, gr + .05, r.uniform(0, 6.28))
        N.moss(q, lev)
        S_.append((x, y, L, float(q[0][:, 2].max())))
        rocks.append((x, y, L))
    n = 0
    for x, y, L, _ in S_:                                   # rushes in the slack water behind the stones
        for _i in range(9):
            t, u = r.uniform(.45, 1.1) * L, r.normal() * .28 * L
            a, b = x + t * fx - u * fy, y + t * fy + u * fx
            if at(REL, a, b) > .05:
                continue
            me = N.mesh(("rush_a", "rush_b", "sedge_a", "sedge_b")[r.integers(4)])
            v = points(me); k_ = r.uniform(.55, .85) / float(np.ptp(v[:, 2]))
            o = N.put("NEW_rush", me); n += 1
            o.matrix_world = Matrix.Translation((a, b, float(at(LEVEL + REL, a, b)) - .03 - float(v[:, 2].min()) * k_)) @ Matrix.Rotation(r.uniform(0, 6.28), 4, "Z") @ Matrix.Scale(k_, 4)
    log("new things: %d stones, %d rushes and sedges, %s" % (len(S_), n, N.count))
    return [o for o in sc.objects if o not in old]


def edge_line(sc):
    """thin bright line where the surface meets the cut faces"""
    V, F_ = [], []
    g = np.linspace(-11.99, 11.99, 1200)
    for ax, c in ((0, 11.996), (0, -11.996), (1, -11.996), (1, 11.996)):
        x_, y_ = (np.full(1200, c), g) if ax == 0 else (g, np.full(1200, c))
        on, z = at(REL, x_, y_) < -.01, plane(x_, y_)
        for i in np.flatnonzero(on[1:] & on[:-1]):
            k = len(V)
            V += [(x_[i], y_[i], z[i] + .003), (x_[i + 1], y_[i + 1], z[i + 1] + .003), (x_[i + 1], y_[i + 1], z[i + 1] - .009), (x_[i], y_[i], z[i] - .009)]
            F_.append((k, k + 1, k + 2, k + 3))
    me = bpy.data.meshes.new("water_line"); me.from_pydata(V, [], F_)
    m, nt, u = mat("water_line", "OctaneDiffuseMaterial")
    u.inputs["Diffuse"].default_value, u.inputs["Opacity"].default_value = (.55, .66, .68), .35
    me.materials.append(m)
    o = bpy.data.objects.new("water_line", me); sc.collection.objects.link(o)
    return o


def body(h, Z, m, n=1360):
    """closed body: waves on top, walls and floor hidden in the ground and behind the cut faces"""
    g = np.linspace(-11.988, 11.988, n)
    X, Y = np.meshgrid(g, g)
    i = lambda q: np.clip(((q + 12) * 50).astype(int), 0, 1199)
    rel = blur(Z.astype(np.float32), 1.0)[np.ix_(i(g), i(g))]
    wet = rel < .03
    for _ in range(4 if B_HARD else 45):                    # 80 cm into the bank, hidden in the ground: the height map takes plants that hang over the water for land, so holes were left at the shore
        w = wet.copy(); w[1:] |= wet[:-1]; w[:-1] |= wet[1:]; w[:, 1:] |= wet[:, :-1]; w[:, :-1] |= wet[:, 1:]; wet = w
    c = wet[1:, 1:] & wet[:-1, 1:] & wet[1:, :-1] & wet[:-1, :-1]
    top = plane(X, Y) + pick(h, X, Y)
    lab = np.full(n * n, -1)
    j, k = np.nonzero(c)
    q = j * n + k
    F = np.stack([q, q + 1, q + n + 1, q + n], 1)
    use = np.unique(F)
    lab[use] = np.arange(len(use))
    V = np.stack([X.ravel()[use], Y.ravel()[use], top.ravel()[use]], 1)
    low = V.copy(); low[:, 2] = float((LEVEL + REL).min()) - .05
    F = lab[F]
    m_ = len(use)
    E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]])
    key = np.minimum(E[:, 0], E[:, 1]).astype(np.int64) * m_ + np.maximum(E[:, 0], E[:, 1])
    _, first, cnt = np.unique(key, return_index=True, return_counts=True)
    R_ = E[first[cnt == 1]]                                 # outline
    A = np.concatenate([F, F[:, ::-1] + m_, np.stack([R_[:, 1], R_[:, 0], R_[:, 0] + m_, R_[:, 1] + m_], 1)]).astype(np.int32)
    V = np.concatenate([V, low]).astype(np.float32)
    me = bpy.data.meshes.new("water_real")
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel())
    me.loops.add(A.size); me.loops.foreach_set("vertex_index", A.ravel())
    me.polygons.add(len(A)); me.polygons.foreach_set("loop_start", np.arange(0, A.size, 4, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.arange(len(A)) < len(F))
    uv = me.uv_layers.new(name="UVMap")
    uv.data.foreach_set("uv", ((V[A.ravel(), :2] + 12) / S).astype(np.float32).ravel())
    me.update(calc_edges=True)
    bad = me.validate()
    o = bpy.data.objects.new("water_real", me)
    bpy.context.scene.collection.objects.link(o)
    me.materials.append(m)
    log("water body: %d points, grid %.1f mm, %d wall faces%s" % (len(V), 24000 / n, len(R_), ", FLAG mesh had faults" if bad else ""))
    return o


def wet_line(sc, top_, cover, lift):
    """thin dark film on stones, soil and bed around the waterline, a little above the ground itself"""
    V, F, k = [], [], 0
    r = np.random.default_rng(5)
    for o in sc.objects:
        if o.type != "MESH" or not o.name.startswith(("site__bank", "site__soil", "site__ground", "site__riverbed", "site__quay", "site__step", "site__terrace", "site__kerb", "site__rock", "site__lawn", "site__meadow", "site__wall", "stones__a", "stones__b", "stones__c")):
            continue
        b = bmesh.new()                                     # big faces of walls and steps are cut along the two edges of the wet line
        b.from_mesh(o.data)
        up_ = {q: q.co.z - (FIT[0] * q.co.x + FIT[1] * q.co.y + FIT[2]) for q in b.verts}
        far = [f for f in b.faces if min(up_[q] for q in f.verts) > .4 or max(up_[q] for q in f.verts) < -.4]
        bmesh.ops.delete(b, geom=far, context="FACES")
        for z in (-.05, top_):
            bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, FIT[2] + z), plane_no=(-FIT[0], -FIT[1], 1.0))
        bmesh.ops.triangulate(b, faces=b.faces[:])
        b.verts.index_update()
        v = np.array([q.co[:] for q in b.verts], np.float32).reshape(-1, 3)
        t = np.array([[q.index for q in f.verts] for f in b.faces], np.int32).reshape(-1, 3)
        b.free()
        if not len(t):
            continue
        a_ = np.linalg.norm(np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]), axis=1) / 2
        up_ = v[:, 2] - plane(v[:, 0], v[:, 1])
        c = up_[t].mean(1)
        e = top_ * np.where(a_ < .004, 1 + .5 * np.sin(v[t[:, 0], 0] * 2.1 + 3 * np.sin(v[t[:, 0], 1] * 1.3)) * .8, 1.0)      # wavy edge on earth, straight on walls
        q = (c > -.05) & (c < e) & (np.abs(v[t, :2]) < 12.001).all((1, 2))
        t = t[q]
        if not len(t):
            continue
        nm = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
        N_ = np.zeros_like(v)
        for a in (0, 1, 2):
            np.add.at(N_, t[:, a], nm)
        N_ /= np.linalg.norm(N_, axis=1, keepdims=True) + 1e-12
        us, inv = np.unique(t, return_inverse=True)
        V.append(v[us] + N_[us] * lift); F.append(inv.reshape(-1, 3) + k); k += len(us)
    if not F:
        log("FLAG no wet line")
        return None
    V, F = np.concatenate(V), np.concatenate(F)
    me = bpy.data.meshes.new("wet_line")
    me.from_pydata(V.tolist(), [], F.tolist())
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    o = bpy.data.objects.new("wet_line", me)
    sc.collection.objects.link(o)
    m, nt, u = mat("wet_line", "OctaneGlossyMaterial")
    u.inputs["Diffuse"].default_value, u.inputs["Roughness"].default_value, u.inputs["Opacity"].default_value = (.030, .026, .020), .18, cover
    me.materials.append(m)
    log("wet line: %d faces" % len(F))
    return o


def sky2():
    """mirror sky of V6 with broader, stronger clouds and the thin bright ring for glints"""
    h, w = 512, 1024
    el = (np.arange(h) + .5) / h * 180 - 90
    s = sst(.46, .80, np.sin(np.radians(el))[:, None, None])
    c = np.array([.26, .33, .37]) * (1 - s) + np.array([3.2, 3.6, 3.9]) * s
    q = waves(21, 1.5, 9.0, stretch=1.6, n=1024)[:h, :w]
    c = c * np.clip(1 + .40 * (q - q.mean()) / q.std(), .3, 1.9)[..., None]
    c = np.where(el[:, None, None] < 0, np.array([.30, .33, .33]), c)
    az = (np.arange(w) + .5) / w * 360.0
    c = np.where((((el > GLINT[0]) & (el < GLINT[1]))[:, None] & ((az % 45.0) < 7.0)[None, :])[..., None], np.array([1.0, .93, .82]) * GLINT[2], c)      # short pieces of the ring: single points, not closed loops round a crest
    return picture("sky", c)


def y_grey(a, keep):
    """share of the colour that stays, the brightness does not change"""
    y = (a @ np.array([.2126, .7152, .0722]))[..., None]
    return y + (a - y) * keep


def photo_sky():
    """mirror sky from the sky photo of the other renders (Aras 29 Dec: "HDRI sky"), as bright on the whole as the painted one before; its sun is held at the strength of the glints"""
    p = os.path.join(ROOT, "cached", "bergama_ue5", "hdri", "kloofendal_48d_partly_cloudy_puresky_4k.hdr")
    if not os.path.isfile(p):
        log("FLAG sky photo missing, painted sky used: " + p)
        return sky2()
    i = bpy.data.images.load(p)
    w, h = i.size
    a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); bpy.data.images.remove(i)
    k = w // 1024
    a = a.reshape(h, w, 4)[..., :3][:512 * k, :1024 * k].reshape(512, k, 1024, k, 3).mean((1, 3))
    el = np.radians((np.arange(512) + .5) / 512 * 180 - 90)
    up_ = (el > .3)[:, None]
    y = a @ np.array([.2126, .7152, .0722])
    a *= 2.6 / float(np.median(y[up_[:, 0]]))                 # middle of the painted sky above 17 degrees
    y = a @ np.array([.2126, .7152, .0722])
    a *= np.minimum(1, GLINT[2] / np.maximum(y, 1e-6))[..., None]
    soft = np.stack([blur(np.minimum(a[..., c], 6 if RECIPE["cloud"] > 10 else 10).astype(np.float32), RECIPE["cloud"]) for c in range(3)], -1)      # clouds without hard edges (6 degrees): with sharp ones every ripple showed a white scratch
    a = np.where((y > 20)[..., None], a, soft)              # the sun stays a point: glints
    a = y_grey(a, RECIPE["blue"])                                      # the blue of the sky made the water bluer than the colour Aras chose (test of 29 Dec)
    if RECIPE["clouds"]:
        a = RP.mirror_sky(a)                                # Aras 1 Jan: "Stronger clouds in the mirror", one function for all renders
    a = np.where(el[:, None, None] < 0, np.array([.30, .33, .33]), a)
    log("sky photo in the mirror: middle 2.6, lightest %.0f" % (a @ np.array([.2126, .7152, .0722])).max())
    return picture("sky", a.astype(np.float32))


def corner_out(sc, x0=11.2, y0=9.45):
    """block a: the small end of the opposite bank (wall, paving, glass railing) in its right corner is out (Aras 2 Jan: "Remove that"); bank and bed run on to the edge"""
    import bmesh
    from mathutils.bvhtree import BVHTree
    n_, cut, low = 0, None, 0.0
    for o in list(sc.objects):
        if o.type != "MESH" or not re.match("site__(quay|wall|glass|railing|timber|cut)|stones__", o.name):
            continue
        b = bmesh.new(); b.from_mesh(o.data)
        if o.name.startswith("site__cut"):
            cut = o; low = min(v.co.z for v in b.verts)
            for co, no in (((x0, 0, 0), (1, 0, 0)), ((0, y0, 0), (0, 1, 0))):
                bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=co, plane_no=no)
            F_ = [f for f in b.faces if (c := f.calc_center_median()).x > x0 and c.y > y0 and abs(f.normal.z) < .5]
        else:
            F_ = [f for f in b.faces if all(v.co.x > x0 and v.co.y > y0 for v in f.verts)]
        if F_:
            n_ += len(F_)
            bmesh.ops.delete(b, geom=F_, context="FACES"); b.to_mesh(o.data); o.data.update()
        b.free()
    soil = next((m for o in sc.objects if o.type == "MESH" and o.name.startswith("site__soil") for m in o.data.materials if m), None)
    k_ = 0
    for o in [o for o in sc.objects if o.type == "MESH" and o.name.startswith("site__ground")]:      # the ground that stood under the paving goes down to the bank beside it (68.6 to 68.9 m)
        v = points(o.data).copy()
        q = (v[:, 0] > x0) & (v[:, 1] > y0) & (v[:, 2] > 68.85)
        if not q.any():
            continue
        v[q, 2] = 68.85 - .10 * np.clip((v[q, 1] - y0) / 2.55, 0, 1); k_ += int(q.sum())
        o.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
        if soil:
            o.data.materials.append(soil)
            for f in o.data.polygons:
                if f.center.x > x0 and f.center.y > y0:
                    f.material_index = len(o.data.materials) - 1
        o.data.update()
    log("corner: %d points of the raised ground lowered" % k_)
    T = [BVHTree.FromPolygons([v.co for v in o.data.vertices], [q.vertices[:] for q in o.data.polygons]) for o in sc.objects if o.type == "MESH" and len(o.data.polygons) and re.match("site__(bank|riverbed|soil|ground|lawn|meadow)", o.name)]

    def top(x, y):
        z = [h[0].z for t in T for h in [t.ray_cast(Vector((min(x, 11.97), min(y, 11.97), 90.0)), Vector((0, 0, -1)))] if h[0] is not None]
        return max(z) if z else np.nan
    V, Q, miss = [], [], 0
    for P in ([(11.999, y) for y in np.linspace(y0, 11.999, 60)], [(x, 11.999) for x in np.linspace(x0, 11.999, 20)]):
        z = np.array([top(*q) for q in P]); ok = np.isfinite(z); miss += int((~ok).sum())
        if not ok.any():
            log("FLAG corner: no bank found under the piece"); return
        z = np.interp(np.arange(len(P)), np.nonzero(ok)[0], z[ok])
        k = len(V); V += [(*q, zz) for q, zz in zip(P, z)] + [(*q, low) for q in P]
        Q += [(k + i, k + i + 1, k + i + 1 + len(P), k + i + len(P)) for i in range(len(P) - 1)]
    me = bpy.data.meshes.new("site__cut_corner"); me.from_pydata(V, [], Q)
    if cut is not None and len(cut.data.materials):
        me.materials.append(cut.data.materials[0])
    sc.collection.objects.link(bpy.data.objects.new("site__cut_corner", me))
    log("%scorner piece out: %d faces, new edge %.2f to %.2f m, %d points without ground" % ("" if cut is not None and n_ else "FLAG ", n_, min(v[2] for v in V[:60]), max(v[2] for v in V[:60]), miss))


def main2():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(BL, KEY + ".blend"))
    sc = bpy.context.scene
    k = next(n for g in bpy.data.node_groups for n in g.nodes if n.bl_idname == "OctanePathTracingKernel")
    q = np.load(os.path.join(OUT, KEY + "_V7_surface.npz"))
    h, live = q["h"].astype(np.float64), q["live"]
    if SIDEWAYS():
        h, live = h.T, live.T
    elif TURN:
        h, live = h[::-1], live[::-1]
    top = next(o for o in sc.objects if o.name.startswith("water__top"))
    side = [o for o in sc.objects if o.name.startswith("water__side")]
    g = (np.arange(1200) + .5) / 50 - 12
    global REL
    if RECIPE["earth"] and not B_HARD:
        brown(sc)
    if RECIPE["rounded"] and not B_HARD:
        round_rocks(sc)
    if KEY.startswith("a_"):
        corner_out(sc)
    if KEY.startswith("f1_"):                               # canopies of 2 Jan; the saved scene has the older ones
        _H["canopy_new"](list(sc.objects))
        for o in [o for o in sc.objects if o.type == "MESH" and o.name.split(".")[0] in ("site__glass", "site__timber")]:
            if "glass" in o.name:
                _H["thin_edges"](o.data)
            elif len(o.data.uv_layers):                     # wood grain on the new beams too
                while o.data.uv_layers:
                    o.data.uv_layers.remove(o.data.uv_layers[0])
                _H["box_uv"](o.data, LT.ORBX["timber"][1])
            o.data.update()
    if KEY.startswith("c1_"):                               # a leftover strip of quay on the bed, seen as a pale streak
        n_ = 0
        for o in [o for o in sc.objects if o.type == "MESH" and re.match("site__quay|stones__quay", o.name)]:
            b = bmesh.new(); b.from_mesh(o.data)
            F_ = [q for q in b.faces if all(v.co.x > 5.3 and v.co.y < -9 and v.co.z < 69 for v in q.verts)]; n_ += len(F_)
            bmesh.ops.delete(b, geom=F_, context="FACES"); b.to_mesh(o.data); o.data.update(); b.free()
        log("%sstrip of quay on the bed out: %d faces" % ("" if n_ else "FLAG ", n_))
    if KEY.startswith("j_"):                                # asphalt looked dark blue
        brown(sc, ("site__asphalt",), (1.06, 1.0, .80))
    planks(sc)
    if not B_HARD:
        REL = true_ground(sc)
    Z = REL
    log("water: %.1f %% of the field, middle depth %.2f m" % (100 * (Z < 0).mean(), -np.median(Z[Z < 0])))
    X, Y = np.meshgrid(g, g)
    D = shore(Z)
    flat = -np.median(Z[Z < -.02])                          # middle depth before the banks
    REL = Z = (Z + RECIPE["mounds"] * sst(.3, 1.6, -D) * sst(-1.3, 1.3, up(MARK.grain(45, 1.6, 600), 1200)) * (Z < -.20)).astype(np.float32)      # raised only, nothing is dug
    REL = Z = np.where((Z < -.15) & (D < -.8), np.maximum(Z, np.minimum(blur(Z, 35), -.12)), Z).astype(np.float32)      # the bed of the model has a straight step of 11 cm: here a slope of gravel, in the picture only
    if RECIPE["slope"] and KEY.startswith(("e1_", "e2_", "d1_", "i1_", "f1_")):      # transparency by depth (Aras 2 Jan: "make transparancy height based"): gravel falls gently from the planted bank, raised only, in the picture only
        REL = Z = np.where((Z < -.03) & (D < 0), np.maximum(Z, D * RECIPE["slope"] - .03), Z).astype(np.float32)
        log("gravel slope: depth 0.5 / 2 / 4 m from the bank %s m" % [round(float(-np.median(Z[np.abs(D + q_) < .1])), 2) if (np.abs(D + q_) < .1).any() else None for q_ in (.5, 2, 4)])
    if RECIPE["dig"]:                                       # the bed falls away from the bank, as in the river picture: clear stones at the edge, deep blue-green in the middle
        REL = Z = (Z - RECIPE["dig"] * sst(1.6, 6.0, -D)).astype(np.float32)
        n_ = 0
        for o in sc.objects:                                # the older bed and the top of the cut faces go down with it, 6 cm more, so nothing stands above the new bed
            if o.type == "MESH" and o.name.startswith("site__"):
                v = points(o.data)
                if not len(v) or np.abs(v[:, :2]).max() > 60:
                    continue
                d_, up_ = at(D, v[:, 0], v[:, 1]), v[:, 2] - plane(v[:, 0], v[:, 1])
                q_ = (d_ < -.6) & (up_ < -.08) & (up_ > -.75)
                if q_.any():
                    v = v.copy(); v[q_, 2] -= (RECIPE["dig"] * sst(1.6, 6.0, -d_) + .06 * sst(.6, 1.2, -d_))[q_]
                    o.data.vertices.foreach_set("co", v.astype(np.float32).ravel()); o.data.update(); n_ += int(q_.sum())
        log("bed lowered by up to %.0f cm, %d points of the older bed moved" % (100 * RECIPE["dig"], n_))
    if RECIPE["dense"]:
        dense(sc, D)
    lo_, hi_ = RECIPE["strip"]
    w_ = np.zeros((1200, 1200), np.float32) if B_HARD else (lo_ + (hi_ - lo_) * up(patches(31, .7, 2.4, 1.0), 1200)).astype(np.float32)
    thin_grass(sc, D, w_)
    loose, rocks = scatter(sc, D, w_)
    lev = LEVEL + pick(h, X, Y)
    run = F.river(Z.T if SIDEWAYS() else Z[::-1] if TURN else Z, 0.0, across=None)
    lv = F.leaves
    F.leaves = lambda a_, b_, c_: lv(a_, b_, c_, wide=.045, held=9)
    afloat = leaves(sc, run, lev) if os.environ.get("BGA_OLD") == "1" else []      # our simple leaves are out: library only

    us, vs = q["u"], q["v"]                                 # current in the true directions of the block
    if SIDEWAYS():
        us, vs = vs.T, us.T
    elif TURN:
        us, vs = us[::-1], -vs[::-1]
    fx, fy = float(us.mean()), float(vs.mean())
    fx, fy = fx / math.hypot(fx, fy), fy / math.hypot(fx, fy)
    fresh = [] if B_HARD else new_things(sc, D, fx, fy, rocks)
    # the surface is calculated: waves that stand in the current around everything that sticks out, and a breath of the simulated wind waves
    gw = (np.arange(2048) + .5) / 2048 * 28 - 14
    XW, YW = np.meshgrid(gw, gw)
    dry = (at(REL, XW, YW) > -.01).astype(np.float32)
    dry *= CU.up(blur(dry[::4, ::4], 12), 2048) < .80        # single stones and the rim of the bank, not the land behind
    for x_, y_, L in rocks:
        dry = np.maximum(dry, 1 - sst(.32 * L, .42 * L, np.hypot(XW - x_, YW - y_)))
    sp = np.hypot(us, vs)
    sp = CU.up((sp / max(np.median(pick(sp, X, Y)[REL < -.1]), 1e-6)).astype(np.float32), 2048)
    sp = np.clip(sp, .75, 1.3)                              # slack water near the bank would show no wave at all (trial of 31 Dec: 3 mm)
    stand = CU.standing(dry.astype(np.float32), 28.0, (fx, fy), sp, RECIPE["speed"])
    log("waves around stones: highest %.1f cm, current %.2f %.2f" % (100 * np.abs(stand[dry < .1]).max(), fx, fy))
    wave = RP.open_water((2048, 2048), 28 / 2048, (fx, fy))
    pro = bool(getattr(RP, "PRO", False))                   # the water calculation of Pro Particles is ready: open_water() gives its relief, taken as it is
    log("surface: " + ("calculated water (Pro Particles)" if pro else "our own waves"))
    extra = 0
    if pro and RECIPE["mix"] is not None:
        extra, RP.PRO = RECIPE["mix"] * wave, False
        wave, RP.PRO, pro = RP.open_water((2048, 2048), 28 / 2048, (fx, fy)), True, False
    h = extra + (wave + stand if pro else RECIPE["wind"] * blur(wave, RECIPE["calm"] / (28 / 2048)) + stand)      # the same wind waves as in every other render
    if RECIPE["swell"] and not pro:                                     # long soft faces that mirror the sky in large pieces
        h = h + RECIPE["swell"] * RP.waves(31, .55, 2.0, math.degrees(math.atan2(fy, fx)) + RP.WIND, focus=1.0, shape=(2048, 2048), d=28 / 2048)
    e_ = (np.arange(2400) + .5) / 100 - 12
    EX, EY = np.meshgrid(e_, e_)
    light = CU.caustic(pick(h, EX, EY), np.clip(-CU.up(Z.astype(np.float32), 2400), .04, .5), json.load(open(os.path.join(ROOT, "cached", "edge_blocks", KEY, "scene.json"), encoding="utf-8"))["sun"]["to_sun_local"], 24.0, 2048)
    log("light on the bed: darkest / lightest 1 %% %.2f / %.2f, surface steepness %.3f" % (*np.percentile(light, [1, 99]), np.hypot(*np.gradient(h, 28 / 2048)).std()))
    skin = bed_skin(sc, D, w_, light)
    m, nt, u = mat("water_real", "OctaneSpecularMaterial")
    u.inputs["Index of refraction"].default_value, u.inputs["Roughness"].default_value, u.inputs["Fake shadows"].default_value = INDEX, 0.0, True
    u.inputs["Transmission"].default_value, u.inputs["Reflection"].default_value = (1.0, 1.0, 1.0), (1.0, 1.0, 1.0)
    s = nt.nodes.new("OctaneScattering")
    for nm, c in (("Absorption", RECIPE["swallow"]), ("Scattering", RECIPE["scatter"])):
        top_ = 10.0
        r = nt.nodes.new("OctaneRGBColor")
        r.a_value = tuple(x / top_ for x in c)
        nt.links.new(r.outputs[0], s.inputs[nm])
    even = float(np.clip(RECIPE["deep"] / max(flat, .05), 1.0, 4.0))      # look choice: every block has the same depth of colour, however deep its bed lies
    s.inputs["Density"].default_value, s.inputs["Invert absorption"].default_value = top_ * even * RECIPE["clear"], False
    log("water density x %.2f" % (even * RECIPE["clear"]))
    log("recipe: " + json.dumps(RECIPE))
    nt.links.new(s.outputs[0], u.inputs["Medium"])
    w = body(h, Z, m)
    skirt(sc)
    top.hide_render = True
    wl = [q for q in (wet_line(sc, a_, b_, .0015 + .001 * i_) for i_, (a_, b_) in enumerate(WET)) if q]
    wl += fresh
    for o in side:                                          # the closed body ends here as real clear water
        o.hide_render = True
    side = []
    wl += [skin, edge_line(sc), *[o for o in loose if o.type == "MESH" and not o.name.startswith("places_")]]

    # the sky for mirror rays only: the soft sky of V6
    wt = sc.world.node_tree
    out, env = (next(n for n in wt.nodes if n.bl_idname == q) for q in ("OctaneEditorWorldOutputNode", "OctaneTextureEnvironment"))
    vis, j = wt.nodes.new("OctaneTextureEnvironment"), wt.nodes.new("OctaneSpherical")
    im = tex(wt, photo_sky())
    wt.links.new(j.outputs[0], im.node.inputs["Projection"]); wt.links.new(im, vis.inputs["Texture"]); wt.links.new(vis.outputs[0], out.inputs["Visible Environment"])
    vis.inputs["Reflections"].default_value, vis.inputs["Backplate"].default_value, vis.inputs["Refractions"].default_value = True, False, False
    sun = next(n for n in bpy.data.objects["sun"].data.node_tree.nodes if n.bl_idname == "OctaneTextureEmission").inputs["Power"]
    sky, mir = env.inputs["Power"], vis.inputs["Power"]
    mir.default_value = sky.default_value

    cx, cy, fw, fh, full, spp = VIEW[VN]
    cam = sc.camera
    if PART:
        i_, n_ = int(PART[0]), int(PART[3])
        a_, b_ = max(full * (i_ - 1) // n_ - 64, 0), min(full * i_ // n_ + 64, full)
        cx, fw = (a_ + b_) / 2 / full, (b_ - a_) / full
        cam.data.sensor_fit = "HORIZONTAL"                  # a strip is higher than wide
    if OOC:
        sc.octane.out_of_core_enable, sc.octane.out_of_core_limit, sc.octane.out_of_core_gpu_headroom = True, 24576, 600
    cam.data.lens /= fw
    cam.data.shift_x, cam.data.shift_y = (cx - .5) / fw, (.5 - cy) * 9 / 16 / fw
    W, H = round(full * fw), round(full * 9 / 16 * fh)
    path = os.path.join(OUT, "%s_%s%s" % (KEY, MODE, "_" + PART if PART else ""))
    if PART:                                                # what lies far outside the strip stays off the card; 40 % of a strip beside it is kept for shadows and the mirror
        from bpy_extras.object_utils import world_to_camera_view as see
        sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
        bpy.context.view_layer.update()
        n_ = 0
        for o in list(sc.objects):
            if o.type != "MESH" or o.hide_render or o.name.startswith(("site__", "water", "skirt", "stones__")) or not len(o.data.vertices):
                continue
            v = points(o.data); v = v[::max(len(v) // 400, 1)]
            x_ = [see(sc, cam, o.matrix_world @ Vector(q)).x for q in v.tolist()]
            if max(x_) < -.4 or min(x_) > 1.4:
                o.hide_render = True; n_ += 1
        log("strip %s: %d x %d pixels, %d things outside it left out" % (PART, W, H, n_))
    if OPEN:
        for o in sc.objects:
            if o.type in ("MESH", "CURVE", "EMPTY") and o not in side + [w] + afloat + wl:
                o.hide_render = True
        shutil.copy(os.path.join(BL, "_card_sky.npy"), os.path.join(OUT, "_card_open.npy"))
        sun.default_value = sky.default_value = 0.0
        a = R.raw(sc, path + "_open", W, H, spp, k, True, log)
        np.save(path + "_open.npy", a)
        log("open sky in the water: mean %.4f" % a[..., :3].mean())
        return
    for q, f_ in (("sun", "sun"), ("sky", "sky"), ("mirror", "sky")):
        shutil.copy(os.path.join(BL, "_card_%s.npy" % f_), os.path.join(OUT, "_card_%s.npy" % q))
    warm = json.load(open(next(q for q in (os.path.join(d_, "sun_colour.json") for d_ in (BL, OUT)) if os.path.isfile(q))))      # written by the blocks script
    R.split(sc, path, W, H, spp, k, {"sun": sun, "sky": sky, "mirror": mir}, {"sun": warm, "sky": None, "mirror": None}, OUT, log)
    sun.default_value = sky.default_value = mir.default_value = 0.0
    g_, nt, u = mat("glow", "OctaneDiffuseMaterial")
    e_ = nt.nodes.new("OctaneTextureEmission")
    e_.inputs["Texture"].default_value, e_.inputs["Power"].default_value, e_.inputs["Surface brightness"].default_value = (1, 1, 1), 1.0, True
    for q in e_.inputs:
        if any(x in q.name.lower() for x in ("illum", "visible on diffuse", "visible on specular", "visible on scatter")):
            q.default_value = False
    nt.links.new(e_.outputs[0], u.inputs["Emission"]); u.inputs["Diffuse"].default_value = (0, 0, 0)
    for o in side + [w] + afloat + wl:
        o.data.materials.clear(); o.data.materials.append(g_)
        if o in fresh:
            o.data.polygons.foreach_set("material_index", np.zeros(len(o.data.polygons), np.int32))
    L_ = sc.view_layers[0].octane                           # corner darkening, a pass of its own (Aras 29 Dec: "ambient occlusion")
    L_.use_pass_info_ao, L_.info_pass_ao_distance, L_.info_pass_alpha_shadows = True, 1.5, True
    a = R.raw(sc, path + "_mask", W, H, 64, k, False, log)
    if "AmbientOcclusion" in R.GOT:
        np.save(path + "_ao.npy", R.GOT["AmbientOcclusion"][..., 0])
    else:
        log("FLAG no pass for the corner darkening: %s" % sorted(R.GOT))
    log("mask: water covers %.3f of the picture" % (a[..., 1] > .5 * a[..., 1].max()).mean())


try:
    main2()
except Exception:
    import traceback
    log("FLAG stopped: " + traceback.format_exc())
finally:
    open(os.path.join(OUT, "%s_%s%s.txt" % (KEY, MODE, ("_" + PART if PART else "") + ("_open" if OPEN else ""))), "w", encoding="utf-8").write("\n".join(LOG))
