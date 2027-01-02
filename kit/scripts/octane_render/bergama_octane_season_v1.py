# -*- coding: utf-8 -*-
"""Bergama: season block of the water diagram with Octane and the river water V7.  v1, 26 Dec 2026; people by their job 28 Dec; trees, plants, paving, furniture and materials of the newest renders 29 Dec
Needs   cached/water_diagram/<season>/ (scene.blend with flat colours, colour pictures, materials.json, water.json), output/bergama_octane/water/season_<season>_{prep,V7_surface}.npz,
        cached/bergama_octane/blocks/b1_seating_steps/bake.json (light and tone of the river blocks), PEOPLE_WATER.json beside this script, water_assets.npz + .json (bergama_water_assets_pack_v1.py) beside this script, people_cast.json and the models of the library kit, OctaneServer open and signed in
Run     blender --background --python bergama_octane_season_v1.py -- spring [share of the full size, 1.0] [samples, 512]
Writes  output/bergama_octane/water_diagram/<season>.png (transparent, size and camera of the scene), <season>_{sun,sky,mirror}.npy, <season>.txt.  Works when the .txt has no FLAG line."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
A = sys.argv[sys.argv.index("--") + 1:]
SEASON, SHARE, SPP = A[0], float(A[1]) if len(A) > 1 else 1.0, int(A[2]) if len(A) > 2 else 512
sys.argv = sys.argv[:sys.argv.index("--") + 1]
W_ = {"__file__": os.path.join(HERE, "bergama_octane_water_v3.py"), "__name__": "water"}          # water body, sky for mirrors, wet line
B_ = {"__file__": os.path.join(HERE, "bergama_octane_blocks_v4.py"), "__name__": "blocks"}        # materials, light, kernel
head = sys.argv[:]
for g, fn, a, end in ((B_, "bergama_octane_blocks_v4.py", ["b1_seating_steps", "test"], "\ntry:\n    main()"), (W_, "bergama_octane_water_v3.py", ["season_" + SEASON.rstrip("4"), "V7-full"], "\ntry:\n    main2()")):
    sys.argv = head + a
    t = open(os.path.join(HERE, fn), encoding="utf-8").read()
    exec(compile(t[:t.index(end)], fn, "exec"), g)
import bpy, json, math, traceback
import numpy as np
from mathutils import Vector
import bergama_octane_raw as R
ROOT = B_["ROOT"]
DIR, OUT = os.path.join(ROOT, "cached", "water_diagram", SEASON), os.path.join(ROOT, "output", "bergama_octane", "water_diagram")
os.makedirs(OUT, exist_ok=True)
LOG = []
CLEAR = .06                             # water of the store against the river water: about 0.35 per metre, so columns and back wall show softly


def log(x):
    LOG.append(str(x))
    print("BGA " + str(x), flush=True)


B_["log"] = W_["log"] = log
BASE = SEASON.rstrip("4")               # spring4 = spring with the canopy of 27 Dec, same river
LONG = SEASON == "long"                 # the long section: 153 x 28 m, river 35 m wide, no store
GROUND = ("30", "31", "32", "33", "35", "36") if LONG else ("1", "2", "3", "4", "5", "6", "7", "8", "10", "12")


# elements of the season pictures that are no complete .orbx: (picture of the kit, width in metres, colour of its mean, how far)
LAWN = {"spring": "83A04A", "summer": "869A4A", "autumn": "978F50", "winter": "858A55"}
SOFT = {"lawn": ("pbr_GrassTexture_grass_25", 2.2, LAWN.get(BASE, LAWN["summer"]), .85), "soil": ("pbr_GroundTexture_ground_18", 2.0, "80664C", .7), "bank": ("pbr_GroundTexture_ground_08", 2.5, "8E7C62", .6)}
PLAIN = {"canopy_steel": ("C9CBCB", .35, 1.0), "dark": ("2E3032", .45, 0), "steel": ("B9BBBC", .28, 1.0), "white": ("E9E8E4", .25, 0), "leather": ("8A5A38", .5, 0), "fabric": ("C9BDA6", .9, 0), "green": ("3C4733", .7, 0), "blue": ("5C7A86", .7, 0), "red": ("8B2D2D", .6, 0), "cut": ("171614", .9, 0), "joints": ("4E4943", .95, 0)}      # joints: dark grit between the slabs, rain runs through (Aras 2 Jan); others as in the interior and outdoor renders
# colours of the season for models that exist in the library in their summer dress only (start of the model name)
TONES = {"long": {"btq_Tree_Olea": ("9EA08C", 1.0), "cgx_67": ("8C9E74", .9)}, "spring": {"cgx_54": ("9DB35E", .85)}, "autumn": {"cgx_54": ("B9782F", .95), "btq_Grass_Phalaris": ("B08A4A", .9), "btq_Grass_Calamagrostis": ("B08A4A", .9), "btq_Grass": ("9C9048", .85), "btq_Grass-Cut": ("978F50", .9)},
         "winter": {"btq_Grass_Phalaris": ("A98E5C", .9), "btq_Grass_Calamagrostis": ("A98E5C", .9), "btq_Grass": ("83874F", .85), "btq_Grass-Cut": ("858A55", .9), "btq_Flower_Lavandula": ("8C8C72", .8)}}
CROWN = .28                                                 # share of the height kept free of leaves below the crown of a plane tree, as on a pruned street tree: people and trunks stay visible
# mean colour the material's own picture is brought to, written into a copy of the picture: the colour node of Octane stops at 1, so a factor above 1 (orbx_load, edit) changes nothing.
# Set from the test pictures of 29 Dec, where a sunlit surface comes out about 1.5 times as bright as its picture
EDIT = {"paving": "B1ADA8", "stones__paving": "B1ADA8", "stones__paving_2": "A39F9A", "stones__paving_3": "BAB6B1", "step": "C0BCB5", "stones__step": "C0BCB5", "in_timber": "A58A66", "out_roof": "BD9E78", "canopy_wood": "C4A882", "in_plaster": "D8D5CF", "river_sand": "47493C"}      # river_sand: dark wet river bed as in the edge blocks (31 Dec)
# river since 29 Dec: the water of the river pictures (Aras 29 Dec on river_winter_sun_v12: "this watere looks pretty decent, the visibality changes according to the depth ig which how it should be"; on river_evening_sun_v1: "this is good"; here: "update the water")
sys.path.insert(0, HERE)
from bergama_river_piece_v1 import WATER as RIVER             # colour of the one water of all renders (Aras 31 Dec)
RIVER = dict(RIVER, swallow=(2.2, 1.3, 1.1), scatter=(.5, .85, 1.1))      # Aras 2 Jan on the edge blocks: "less transparancy", "The bluish colour is beter"; before it the spring river was almost black
DEEP = (122.6, .45)                                         # long section: near the middle of the river, between the people in the water, deep line 4 m wide and .45 m lower, sides 1:2 (Aras 28 Dec: "Deep line in the middle"); the season blocks end before it
MATS = {}


def without(me, name, gone):
    """copy of a library mesh without some of its faces; gone: true for each face that goes"""
    import bmesh
    c = me.copy(); c.name = me.name + name
    bm = bmesh.new(); bm.from_mesh(c)
    bmesh.ops.delete(bm, geom=[f for f, q in zip(bm.faces, gone) if q], context="FACES")
    bm.to_mesh(c); bm.free()
    log("%s%s: %d of %d faces left" % (me.name, name, len(c.polygons), len(me.polygons)))
    return c


def glass(n):
    m, nt, u = W_["mat"](n + "_oct", "OctaneSpecularMaterial")
    u.inputs["Index of refraction"].default_value, u.inputs["Roughness"].default_value, u.inputs["Fake shadows"].default_value = 1.5, 0.0, True
    u.inputs["Transmission"].default_value, u.inputs["Thin wall"].default_value = (.93, .96, .95), True
    return m


def bake(nt, lib, tag, hexa):
    """the colour picture of a finished material as a copy brought to a mean colour; grain and stains stay"""
    import bergama_orbx_v1 as OX, re, shutil
    n = next((n for n in nt.nodes if n.bl_idname in OX.IMAGES and n.image and re.search("basecolor|albedo|diffuse|color", n.image.filepath + n.image.name, re.I)), None)
    if n is None:
        log("FLAG %s: no colour picture found, colour not changed" % tag)
        return
    src = bpy.path.abspath(n.image.filepath)
    p = os.path.join(lib.dir, "small", "own_%s_%s" % (tag, os.path.basename(src)))
    if not os.path.isfile(p):
        os.makedirs(os.path.dirname(p), exist_ok=True); shutil.copyfile(src, p)
    q = bpy.data.images.load(lib.toned(p, hexa, 1.0), check_existing=True)
    q.colorspace_settings.name = n.image.colorspace_settings.name
    n.image = q
    log("%s: picture brought to %s" % (tag, hexa))


def surf(role, lib):
    """material of an element, the one of the table every render uses"""
    import bergama_library_table_v1 as LT, bergama_orbx_v1 as OX
    key, role = role, {"out_roof": "in_ceiling"}.get(role, role)
    if key not in MATS:
        if role == "glass":
            MATS[key] = glass("asset_glass")
        elif role in PLAIN:
            c, r, m = PLAIN[role]
            MATS[key] = B_["plain"]("asset_%s_oct" % role, B_["srgb_lin"](c), r, m)
        elif role in SOFT:
            k, _, c, f = SOFT[role]
            p = LT.pictures(lib.dir, lib.kit, k)
            m, nt, u = B_["tree"]("asset_%s_oct" % role)
            nt.links.new(B_["pic"](nt, lib.toned(p["col"], c, f), False).outputs["Texture out"], u.inputs["Albedo"])
            if p["nor"]:
                nt.links.new(B_["pic"](nt, p["nor"], True).outputs["Texture out"], u.inputs["Normal"])
            u.inputs["Roughness"].default_value, u.inputs["Specular"].default_value = .9, .1
            MATS[key] = m
        else:
            d = os.path.join(lib.dir, "gsg", LT.ORBX[role][0])
            if role == "canopy_wood" and not os.path.isdir(d):      # not in the kit: opened from the library itself, as in the outdoor renders
                d = os.path.join(os.path.expanduser("~"), "Downloads", "Render Library", "GreyScale Gorilla - Octane Material Collection (12-03-2026) [.orbx]", "Greyscalegorilla", "Colorwash Pine Materials", "Natural Pine Wood 01.orbx")
            if role == "river_sand" and not os.path.isdir(d):
                d = os.path.join(os.path.expanduser("~"), "Downloads", "Render Library", "GreyScale Gorilla - Octane Material Collection (12-03-2026) [.orbx]", "Greyscalegorilla", "Sand Materials", "Riverbed Sand.orbx")
            if os.path.exists(d):
                m = MATS[key] = OX.orbx_load(d, None, 1, lift=0.0, edit=None if key in EDIT else LT.GOAL.get(role), log=log)
                if key in EDIT:
                    bake(m.node_tree, lib, os.path.splitext(os.path.basename(d))[0].replace(" ", "_"), EDIT[key])
                if not m.name.endswith("_oct"):
                    m.name = m.name[:58] + "_oct"
                if LONG:
                    lib.slim_all(m.node_tree, os.path.basename(d)[:30])
            else:
                log("FLAG material %s missing: %s" % (role, d))
                MATS[key] = B_["plain"]("asset_%s_oct" % role, B_["srgb_lin"](LT.GOAL[role][0]), .8)
    return MATS[key]


def lay(me, role):
    """places of the picture in its real size"""
    import bergama_library_table_v1 as LT, bergama_orbx_v1 as OX
    role = {"out_roof": "in_ceiling"}.get(role, role)
    w = SOFT[role][1] if role in SOFT else LT.ORBX[role][1] if role in LT.ORBX else 0
    if w:
        OX.box_uv(me, 1)
        q = np.empty(len(me.loops) * 2, np.float32)
        me.uv_layers[0].data.foreach_get("uv", q); me.uv_layers[0].data.foreach_set("uv", q / w)


def open_joints(v, t, lo, hi, s=.004):
    """paving that lets the rain through (Aras 2 Jan: no rain channel, "something that is permuable to water and water drops between them"): every slab s smaller on all sides, dark grit 10 mm below its top.
    16 to 20 mm between the slabs, the same look as in the outdoor renders, a choice for the picture -> slabs, points and triangles of the grit"""
    far = np.zeros(len(v), np.int64)                        # the points of a slab stand together: a new slab starts where no triangle reaches across
    np.maximum.at(far, t.min(1), t.max(1))
    cut = np.flatnonzero(np.maximum.accumulate(far)[:-1] == np.arange(len(v) - 1)) + 1
    v, P, F, m = v.copy(), [], [], 0
    for i in np.split(np.arange(len(v)), cut):
        k = len(i) // 3                                     # three rings: foot, edge, top
        q = v[i]; d = q[:, :2] - (q[:k, :2].min(0) + q[:k, :2].max(0)) / 2
        f = np.c_[q[:k, :2] + np.sign(d[:k]) * .018, q[2 * k:, 2] - .010]
        f[:, :2] = np.clip(f[:, :2], lo, hi)
        v[i, :2] = q[:, :2] - np.sign(d) * np.minimum(np.abs(d) * .3, s)
        P.append(f); F += [(m, m + j, m + j + 1) for j in range(1, k - 1)]; m += k
    return v, np.concatenate(P).astype(np.float32), np.array(F, np.int32)


def assets(sc, lib, D):
    """what the pack adds: single stones, kerbs, the N6 piece, plants, trees, furniture (Aras 29 Dec 2026: "update the assets in those renders to fit with others")"""
    from mathutils import Matrix
    from mathutils.bvhtree import BVHTree
    key, Z, n = "long" if LONG else "season", np.load(os.path.join(HERE, "water_assets.npz")), 0
    Z = {q: Z[q] for q in Z.files}
    if not LONG:                                            # one grid of slabs over terrace and quay: the straight line between them read as a rain channel
        S = np.load(os.path.join(HERE, "paving_season_v1.npz"))
        Z.update({q: S[q] for q in S.files})
    L = [q for q in Z if q.startswith(key + "|stones__paving") and q.endswith("|v")]
    lo, hi = np.min([Z[q].min(0)[:2] for q in L], 0), np.max([Z[q].max(0)[:2] for q in L], 0)
    if not LONG:
        lo, hi = np.maximum(lo, -12), np.minimum(hi, 12)
    for i, q in enumerate(L):
        Z[q], Z["%s|joints %d|v" % (key, i)], Z["%s|joints %d|t" % (key, i)] = open_joints(Z[q], Z[q[:-1] + "t"], lo, hi)
    log("paving: open joints with grit, %d triangles" % sum(len(Z[q]) for q in Z if "|joints " in q and q.endswith("|t")))
    for k in sorted(q[:-2] for q in Z if q.startswith(key + "|") and q.endswith("|v")):
        role, v, t = k.split("|")[1].split(" ")[0], Z[k + "|v"], Z[k + "|t"]
        me = bpy.data.meshes.new("asset_" + role)
        me.vertices.add(len(v)); me.vertices.foreach_set("co", v.ravel())
        me.loops.add(t.size); me.loops.foreach_set("vertex_index", t.ravel())
        me.polygons.add(len(t)); me.polygons.foreach_set("loop_start", np.arange(0, t.size, 3, dtype=np.int32))
        me.update(calc_edges=True)
        me.attributes.new("sharp_face", "BOOLEAN", "FACE").data.foreach_set("value", np.ones(len(t), bool))
        r = role if role.startswith("stones__") else role.replace("n6__", "")
        me.materials.append(surf(r, lib))
        if k + "|u" in Z:
            me.uv_layers.new(name="lay").data.foreach_set("uv", Z[k + "|u"][t.ravel()].astype(np.float32).ravel())
        else:
            lay(me, r)
        o = bpy.data.objects.new("asset__" + role, me)
        sc.collection.objects.link(o); n += len(t)
    log("assets: %d triangles of paving, kerbs, building" % n)
    col = bpy.data.collections.new("library"); sc.collection.children.link(col)
    skip, P, bare = set(D["winter_out"]) if BASE == "winter" else (), {}, {}
    if BASE == "autumn":
        skip = set(D["winter_out"][::2])
    for i, (m, x, y, z, deg, a, b, c) in enumerate(D["put"]):
        if i in skip:
            continue
        if BASE == "summer" and "Lolium-perenne" in m and "Cut" not in m and i % 3 == 0:      # some dry grass at the end of the summer
            m = m.replace("btq_Grass_", "btq_Grass-Dry_")
        me = lib.load(m)
        if me is None:
            continue
        if m.startswith(("cgx_54", "cgx_67_40")):           # plane: bare in winter, pruned below its crown otherwise; big willow: every second bit of its leaves (15 cm), the card has 8 GB
            if m not in bare:
                mid, slot = np.empty(len(me.polygons) * 3, np.float32), np.empty(len(me.polygons), np.int32)
                me.polygons.foreach_get("center", mid); me.polygons.foreach_get("material_index", slot)
                mid = mid.reshape(-1, 3)
                leaf = np.isin(slot, [j for j, q in enumerate(lib.kit[m]["materials"].values()) if q.get("alpha")])
                if m.startswith("cgx_67"):
                    e = np.floor(mid / .15).astype(np.int64)
                    e -= e.min(0); k = e[:, 0] + 200 * (e[:, 1] + 200 * e[:, 2])
                    bare[m] = without(me, "_thin", leaf & (np.random.default_rng(5).random(int(k.max()) + 1)[k] < .5))
                else:
                    bare[m] = without(me, "_bare", leaf) if BASE == "winter" else without(me, "_pruned", leaf & (mid[:, 2] < CROWN * lib.kit[m]["size"][2]))
            me = bare[m]
        P.setdefault(me.name, []).append(Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(deg), 4, "Z") @ Matrix.Diagonal((a, b, c, 1)))
    if D.get("stones"):                                     # bank: top of the scanned stone at the height of the old one; the big ones in the water have moss at the water line, as in the river blocks
        import bergama_octane_library_v1 as LL
        tree = lambda o: BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
        lib.water = [tree(sc.objects["water_river"])]
        T_ = [tree(q) for q in D["ground_ob"]]
        def level(x, y):
            z = [q[0].z for q in (t.ray_cast(Vector((x, y, 100)), Vector((0, 0, -1))) for t in T_) if q[0] is not None]
            return max(z) if z else None
        moss = 0
        for i, (m, x, y, top, deg, k, L) in enumerate(D["stones"]):
            me = lib.load(m)
            if me is None:
                continue
            lo, hi = LL.box(me)
            R_ = Matrix.Rotation(math.radians(deg), 4, "Z")
            c = R_ @ Vector(((lo[0] + hi[0]) / 2 * k, (lo[1] + hi[1]) / 2 * k, 0))
            M = Matrix.Translation((x - c.x, y - c.y, top - float(hi[2]) * k)) @ R_ @ Matrix.Diagonal((k, k, k, 1))
            if L >= LL.BIG and lib.mossy(me, M, level, "boulder_%d" % i, col):
                moss += 1
            else:
                P.setdefault(me.name, []).append(M)
        log("bank: %d stones, %d with moss at the water line" % (len(D["stones"]), moss))
    for nm, L in P.items():
        for M in L:
            o = bpy.data.objects.new(nm, bpy.data.meshes[nm]); col.objects.link(o); o.matrix_world = M
    log("library models: %d, %d different" % (sum(map(len, P.values())), len(P)))


def dig(x):
    """how much lower the bed lies in the deep line"""
    return np.clip((2.0 - np.abs(np.asarray(x, float) - DEEP[0])) / 2, 0, DEEP[1]) if LONG else 0 * np.asarray(x, float)


def river_bed(sc, lib):
    """the bed seen through the water: sand of the river pictures, in the long section with the deep line, and loose pebbles of the library in drifts"""
    import bergama_river_piece_v1 as RP, bergama_library_table_v1 as LT
    from mathutils import Matrix
    if LONG:
        J = json.load(open(os.path.join(DIR, "water.json")))["water_river"]
        for o in [o for o in sc.objects if o.name.startswith("site__quay_32")]:
            bpy.data.objects.remove(o)
        x = np.unique(np.r_[np.linspace(105.55, 140.67, 60), DEEP[0] + np.array([-2, -1.1, 1.1, 2])])
        z = J["bed_z"] - dig(x)
        n = len(x)
        me = bpy.data.meshes.new("river_bed")
        me.from_pydata([(a, y, c) for y in (0, 28) for a, c in zip(x, z)], [], [(i, i + 1, i + 1 + n, i + n) for i in range(n - 1)])
        me.materials.append(surf("river_sand", lib)); lay(me, "river_sand")
        bed = bpy.data.objects.new("site__riverbed", me); sc.collection.objects.link(bed)
        box, many = (105.7, 140.4, .15, 27.85), 16
    else:
        bed = next(o for o in sc.objects if o.name.startswith("site__quay_6"))
        box, many = (2.35, 11.85, -11.85, 11.85), 45
    models = [RP.darker(None, me, (.56, .57, .55)) for me in (lib.load(k) for k in LT.PEBBLES) if me]
    from mathutils.bvhtree import BVHTree
    r, M = np.random.default_rng(31), bed.matrix_world.copy()
    floor = BVHTree.FromPolygons([M @ v.co for v in bed.data.vertices], [tuple(p.vertices) for p in bed.data.polygons])      # bed.ray_cast would recalculate the whole scene after every pebble
    drift = RP.noise(91, .8, (1200, 1600), .025, stretch=1.0)
    col, n = bpy.data.collections.new("pebbles"), 0
    sc.collection.children.link(col)
    for _ in range(int(many * 2 * (box[1] - box[0]) * (box[3] - box[2]))):
        x, y = r.uniform(*box[:2]), r.uniform(*box[2:])
        if r.uniform() > .15 + .85 * RP.sst(-.2, 1.1, float(drift[int((y - box[2]) * 40), int((x - box[0]) * 40)])):
            continue
        h = floor.ray_cast(Vector((x, y, 60)), Vector((0, 0, -1)))
        if h[0] is None:
            continue
        z, me = h[0].z, models[r.integers(len(models))]
        a, b = RP.box(me)
        k = (.05 + .17 * r.uniform() ** 2.4) / float(max(b[:2] - a[:2]))
        o = bpy.data.objects.new("pebble", me); col.objects.link(o); n += 1
        o.matrix_world = Matrix.Translation((x, y, z - (float(a[2]) + .3 * float(b[2] - a[2])) * k)) @ Matrix.Rotation(r.uniform(0, 6.283), 4, "Z") @ Matrix.Scale(k, 4)
    log("river bed: %d pebbles%s" % (n, ", deep line at x %.1f, %.2f m lower" % DEEP if LONG else ""))


def river_waves(across, length, deep):
    """height of the water in metres on 2.5 cm squares, rows along the river towards +y: the wind waves that all renders have in common; the current runs towards -y"""
    import bergama_river_piece_v1 as RP
    e = RP.open_water((round(across / RP.DX), round(length / RP.DX)), RP.DX)
    log("river waves: %.0f x %.0f m, highest %.1f cm" % (across, length, 100 * np.abs(e).max()))
    return .5 * e.T[::-1].astype(np.float64)                # half of the relief, as calm as in the edge blocks (Aras 1 Jan: "too dense for this big pictures", "even calmer")


def materials(sc, lib, roles):
    M, new, old = json.load(open(os.path.join(DIR, "materials.json"))), {}, {}
    M["canopy_white"] = {"alpha": 1, "colour": (.905, .896, .863), "rough": .45}      # closed roof panels: their mean colour so far
    def make(n):
        r = M.get(n)
        if not r:
            log("FLAG no colour for the material %s" % n)
            return B_["plain"](n + "_oct", (.5, .5, .5), .8)
        if r.get("tree"):
            m, nt, u = B_["tree"](n + "_oct")
            pic = B_["pic"](nt, os.path.join(DIR, r["picture"]), False)
            if "leafs platano" in n.lower() and BASE != "winter":      # the picture exists in green and in orange under one name: a wrong one stops the run here
                def px(i):
                    a = np.empty(len(i.pixels), np.float32)
                    i.pixels.foreach_get(a)
                    return a.reshape(i.size[1], i.size[0], i.channels)
                q = px(pic.image)[::4, ::4, :3]
                if r.get("mask"):                            # only the leaf itself counts: around it the pictures are yellowish in every season
                    a = px(bpy.data.images.load(os.path.join(DIR, r["mask"]), check_existing=True))[..., 0]
                    j, i = np.arange(q.shape[0]) * a.shape[0] // q.shape[0], np.arange(q.shape[1]) * a.shape[1] // q.shape[1]
                    q = q[a[j][:, i] > .5]
                q = np.median(q.reshape(-1, 3), axis=0)
                log("plane leaves: %s, red %.2f green %.2f" % (r["picture"], q[0], q[1]))
                if (q[1] > q[0]) == (BASE == "autumn"):
                    raise RuntimeError("plane leaves have the colour of another season: " + os.path.join(DIR, r["picture"]))
            c = pic.outputs["Texture out"]
            nt.links.new(c, u.inputs["Albedo"])
            u.inputs["Roughness"].default_value = r["rough"]
            if r.get("mask"):
                nt.links.new(B_["pic"](nt, os.path.join(DIR, r["mask"]), True, True).outputs["Texture out"], u.inputs["Opacity"])
                k = nt.nodes.new("OctaneMultiplyTexture")
                nt.links.new(c, k.inputs["Texture 1"]); k.inputs["Texture 2"].default_value = .5
                nt.links.new(k.outputs["Texture out"], u.inputs["Transmission"])
                u.inputs["Transmission type"].default_value = "Thin wall (diffuse)"
            return m
        if r["alpha"] < .9:                                 # roof panels: clear thin glass, as in the river blocks
            return glass(n)
        if r.get("picture"):
            m, nt, u = B_["tree"](n + "_oct")
            nt.links.new(B_["pic"](nt, os.path.join(DIR, r["picture"]), False).outputs["Texture out"], u.inputs["Albedo"])
            u.inputs["Roughness"].default_value = r["rough"]
            return m
        return B_["plain"](n + "_oct", r["colour"], r["rough"])
    for o in sc.objects:
        if o.type != "MESH" or o.name.startswith("water_"):
            continue
        names = [s.material.name for s in o.material_slots if s.material]
        if names and names[0] in GROUND:
            o.name = "site__quay_" + names[0]
        role = roles.get(names[0]) if names else None
        if role:                                            # the element's own material, laid on in metres; cut faces (second slot) stay
            if o.data.users > 1:
                o.data = o.data.copy()
            lay(o.data, role)
            o.data.materials[0] = surf(role, lib)
            old[role] = old.get(role, 0) + 1
            names[0] = "_oct"
        for i, n in enumerate(names):
            if not n.endswith("_oct"):
                new[n] = new.get(n) or make(n)
                o.data.materials[i] = new[n]
    log("materials: %d of the scene; elements of the table on %s" % (len(new), old))


def side(o, m):
    """upright faces of a water body: the cut faces, colour of the water as in the river blocks"""
    me = o.data.copy()
    me.transform(o.matrix_world)
    n = [abs(p.normal.z) < .5 for p in me.polygons]
    V = [v.co[:] for v in me.vertices]
    F = [tuple(p.vertices) for p, k in zip(me.polygons, n) if k]
    s = bpy.data.meshes.new(o.name + "_side")
    s.from_pydata(V, [], F)
    s.materials.append(m)
    q = bpy.data.objects.new(o.name + "_side", s)
    bpy.context.scene.collection.objects.link(q)
    return q


def wide_river(h, m, J):
    """closed body of the long section's river, its floor follows the deep line"""
    x, y, z = np.arange(J["x"][0], J["x"][1], .035), np.arange(J["y"][0], J["y"][1] + .01, .035), J["bed_z"] + J["depth"]
    X, Y = np.meshgrid(x, y)
    c = (J["x"][0] + J["x"][1]) / 2, (J["y"][0] + J["y"][1]) / 2
    q = 1.5
    T = z + h[np.clip(((Y - y[0]) * 40).astype(int), 0, h.shape[0] - 1), np.clip(((X - x[0]) * 40).astype(int), 0, h.shape[1] - 1)]
    a, b = len(y), len(x)
    V = np.concatenate([np.stack([X, Y, T], -1).reshape(-1, 3), np.stack([X, Y, J["bed_z"] - .02 - dig(X)], -1).reshape(-1, 3)]).astype(np.float32)
    i = (np.arange(a - 1)[:, None] * b + np.arange(b - 1)).ravel()
    top = np.stack([i, i + 1, i + b + 1, i + b], 1)
    e = np.concatenate([np.arange(b - 1), np.arange(a - 1) * b + b - 1, (a - 1) * b + np.arange(b - 1, 0, -1), np.arange(a - 1, 0, -1) * b])
    e = np.stack([e, np.roll(e, -1)], 1)
    n = a * b
    F = np.concatenate([top, top[:, ::-1] + n, np.stack([e[:, 1], e[:, 0], e[:, 0] + n, e[:, 1] + n], 1)]).astype(np.int32)
    me = bpy.data.meshes.new("water_real")
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel())
    me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.arange(len(F)) < len(top))
    uv = me.uv_layers.new(name="UVMap")
    uv.data.foreach_set("uv", ((V[F.ravel(), :2] - c) / q / 24 + .5).astype(np.float32).ravel())
    me.update(calc_edges=True)
    log("river: %d points, %.1f m wide%s" % (len(V), x[-1] - x[0], ", FLAG mesh had faults" if me.validate() else ""))
    o = bpy.data.objects.new("water_real", me)
    bpy.context.scene.collection.objects.link(o)
    me.materials.append(m)


def water(sc):
    depth = float(-np.median(W_["REL"][W_["REL"] < -.02]))
    J = json.load(open(os.path.join(DIR, "water.json")))["water_river"] if LONG else None
    h = river_waves(J["x"][1] - J["x"][0], J["y"][1] - J["y"][0], J["depth"]) if LONG else river_waves(28, 28, depth)
    log("river: %.0f cm deep" % (100 * (J["depth"] if LONG else depth)))
    g = (np.arange(1200) + .5) / 50 - 12
    f = .022 * W_["waves"](3, .022, .05, -65, 1, 1.0)
    gy, gx = np.gradient(f, W_["SIZE"] / W_["PX"])
    nrm = np.stack([-gx, -gy, np.ones_like(f)], -1)
    nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
    out = []
    still = np.stack([-gx * .5, -gy * .5, np.ones_like(f)], -1)
    still /= np.linalg.norm(still, axis=-1, keepdims=True)
    for name, fine in (("river", True), ("store", False), ("store_top", False)):
        m, nt, u = W_["mat"]("water_real_" + name, "OctaneSpecularMaterial")
        if fine:
            nt.links.new(W_["tex"](nt, W_["picture"]("fine", nrm * .5 + .5)), u.inputs["Normal"])
        if name == "store_top":
            nt.links.new(W_["tex"](nt, W_["picture"]("still", still * .5 + .5)), u.inputs["Normal"])
        u.inputs["Index of refraction"].default_value, u.inputs["Roughness"].default_value, u.inputs["Fake shadows"].default_value = 1.333, 0.0, True
        u.inputs["Transmission"].default_value, u.inputs["Reflection"].default_value = (1.0, 1.0, 1.0), (1.0, 1.0, 1.0)
        s = nt.nodes.new("OctaneScattering")
        for nm, c in (("Absorption", (RIVER if fine else W_["BODY"])["swallow"]), ("Scattering", (RIVER if fine else W_["BODY"])["scatter"])):
            r = nt.nodes.new("OctaneRGBColor")
            r.a_value = tuple(x / 10.0 for x in c)
            nt.links.new(r.outputs[0], s.inputs[nm])
        s.inputs["Density"].default_value, s.inputs["Invert absorption"].default_value = 10.0 * (float(np.clip(.48 / max(J["depth"] if LONG else depth, .05), .7, 5)) if fine else CLEAR), False      # look choice: the thin water of these scenes (15 cm) gets the colour of the water in the edge blocks since 2 Jan (38 cm at 0.65 of the density = 25 cm)
        nt.links.new(s.outputs[0], u.inputs["Medium"])
        out.append(m)
    cut = W_["mat"]("water_cut", "OctaneDiffuseMaterial")
    cut[2].inputs["Diffuse"].default_value = tuple(W_["lin"]("334546") * .9)
    river, store = sc.objects.get("water_river"), sc.objects.get("water_store")
    if LONG:
        wide_river(h, out[0], J)
    else:
        W_["body"](h, W_["REL"], out[0])
    if LONG:                                                # cut faces with the outline of the deep line
        x = np.unique(np.r_[J["x"][0], J["x"][1], DEEP[0] + np.array([-2, -1.1, 1.1, 2])])
        n, me = len(x), bpy.data.meshes.new("water_river_side")
        me.from_pydata([(a, y, z) for y in J["y"] for z_ in (0, 1) for a, d in zip(x, dig(x)) for z in (J["bed_z"] - d if z_ == 0 else J["bed_z"] + J["depth"],)], [], [(k + i, k + i + 1, k + i + 1 + n, k + i + n) for k in (0, 2 * n) for i in range(n - 1)])
        me.materials.append(cut[0]); sc.collection.objects.link(bpy.data.objects.new("water_river_side", me))
    else:
        side(river, cut[0])
    river.hide_render = True
    if store:                                               # as full as the accepted water figures say at the end of the season (Aras 28 Dec); room of bergama_water_seasonblocks_scene_v8.py: floor 37.6, 7.4 m high
        q = json.load(open(os.path.join(HERE, "water_river15_v15_97ha_real_mix.json"), encoding="utf-8"))
        full = q["level_end_of_month"][{"winter": 2, "spring": 5, "summer": 8, "autumn": 11}[BASE] - 1] / q["all_tanks_m3"]
        T, old = store.matrix_world.copy(), max((store.matrix_world @ v.co).z for v in store.data.vertices)
        for v in store.data.vertices:
            c = T @ v.co
            if c.z > old - .01:
                c.z = 37.6 + 7.4 * full
                v.co = T.inverted() @ c
        log("store: %.0f %% full (was %.0f %%), water at %.2f" % (100 * full, 100 * (old - 37.6) / 7.4, 37.6 + 7.4 * full))
    if store:                                               # still water: flat, no ripples; body a little inside its cut faces
        side(store, cut[0])
        store.data.materials.clear(); store.data.materials.append(out[1]); store.data.materials.append(out[2])
        while store.data.uv_layers:
            store.data.uv_layers.remove(store.data.uv_layers[0])
        uv = store.data.uv_layers.new(name="xy")
        for p in store.data.polygons:
            p.material_index = int((store.matrix_world.to_3x3() @ p.normal).z > .5)
            for i in p.loop_indices:
                v = store.matrix_world @ store.data.vertices[store.data.loops[i].vertex_index].co
                uv.data[i].uv = v.x / 24 + .5, v.y / 24 + .5
        c = sum((v.co for v in store.data.vertices), Vector()) / len(store.data.vertices)
        for v in store.data.vertices:
            v.co.x, v.co.y = c.x + (v.co.x - c.x) * .999, c.y + (v.co.y - c.y) * .999
    for i, (a_, b_) in enumerate(() if LONG else W_["WET"]):
        W_["wet_line"](sc, a_, b_, .0015 + .001 * i)


def room(o, name=None):
    """walls and columns of the store"""
    return (name or (o.data.materials[0].name if o.data.materials else "")).split("_")[0] == "8" and max((o.matrix_world @ Vector(c)).z for c in o.bound_box) < 45.1


def seam():
    """closes the 2 cm open joint between terrace (o.003) and quay paving (o.006) of the season scenes, with the paving's own picture"""
    from mathutils.geometry import barycentric_transform, intersect_point_tri
    a, b = bpy.data.objects.get("o.003"), bpy.data.objects.get("o.006")
    if LONG or not a or not b:
        return
    top = lambda o, x, y: (lambda q: q[1].z if q[0] else None)(o.ray_cast(Vector((x, y, 60)), Vector((0, 0, -1))))
    V = []
    for n in range(97):
        y = -11.99 + n * 23.98 / 96
        e = [i / 200 for i in range(-1700, -1200) if top(a, i / 200, y) is not None]
        if not e:
            log("FLAG seam: no edge of the terrace at y %.2f" % y)
            return
        x = max(e)                                          # river side edge of the terrace
        z = top(a, x - .02, y)
        V += [(x - .03, y, z + .003), (x + .05, y, (top(b, x + .06, y) or z) + .003)]
    m = bpy.data.meshes.new("seam_fill")
    m.from_pydata(V, [], [(2 * n, 2 * n + 1, 2 * n + 3, 2 * n + 2) for n in range(96)])
    b.data.calc_loop_triangles()
    src, uv, T = b.data.uv_layers.active.data, m.uv_layers.new(name="bake").data, {}
    for t in b.data.loop_triangles:
        T.setdefault(t.polygon_index, []).append(t)
    for p in m.polygons:                                    # each piece takes the picture of the paving 6 to 14 cm beside it
        q = b.closest_point_on_mesh(Vector(V[2 * p.index + 1]) + Vector((.06, .05, 0)))
        t = T[q[3]][0]
        co = [b.data.vertices[i].co for i in t.vertices]
        to = [Vector((*src[i].uv, 0)) for i in t.loops]
        c = sum(co, Vector()) / 3
        for i in p.loop_indices:
            v = barycentric_transform(c + (Vector(V[m.loops[i].vertex_index]) - Vector(V[2 * p.index])) * .2, *co, *to)
            uv[i].uv = v.x, v.y
    m.materials.append(b.data.materials[0])
    o = bpy.data.objects.new("site__quay_seam", m)
    bpy.context.scene.collection.objects.link(o)
    log("seam filled, x %.2f to %.2f" % (V[0][0], V[-1][0]))


def store_light(sc, path, w, h, k):
    """the store alone, its ceiling off, so sun and sky come in from above: the light of real clear water with columns and back wall"""
    import bmesh
    hid, back = [], []
    for o in sc.objects:
        if o.type != "MESH":
            continue
        if room(o):
            old, b = o.data, bmesh.new()
            b.from_mesh(old)
            m = o.matrix_world
            bmesh.ops.delete(b, geom=[p for p in b.faces if min((m @ v.co).z for v in p.verts) > 44.3], context="FACES")
            o.data = old.copy()
            b.to_mesh(o.data); b.free()
            back.append((o, old))
        elif o.name != "water_store" and not o.hide_render:
            o.hide_render = True
            hid.append(o)
    a = R.raw(sc, path + "_store", w, h, max(SPP, 256), k, True, log)
    for o in hid:
        o.hide_render = False
    for o, old in back:
        o.data = old
    log("store alone: %d wall object, mean light %.4f" % (len(back), a[..., :3].mean()))


def share(sc, path, w, h, k, lamps, name, pick):
    """share of each pixel that shows the picked surfaces.  Lamps off, they glow, all else stays black.  pick(object, material name)"""
    for s in lamps:
        s.default_value = 0.0
    g, nt, u = W_["mat"]("glow", "OctaneDiffuseMaterial")
    e = nt.nodes.new("OctaneTextureEmission")
    e.inputs["Texture"].default_value, e.inputs["Power"].default_value, e.inputs["Surface brightness"].default_value = (1, 1, 1), 1.0, True
    for q in e.inputs:
        if any(x in q.name.lower() for x in ("illum", "visible on diffuse", "visible on specular", "visible on scatter")):
            q.default_value = False
    nt.links.new(e.outputs[0], u.inputs["Emission"]); u.inputs["Diffuse"].default_value = (0, 0, 0)
    n = 0
    for o in sc.objects:
        if o.type == "MESH":
            for i, s in enumerate(o.material_slots):
                if s.material and pick(o, s.material.name):
                    o.data.materials[i] = g; n += 1
    a = R.raw(sc, path + "_" + name, w, h, 128, k, False, log)[..., 1].astype(np.float64)
    m = np.clip(a / max(a.max() * .5 if (a > a.max() * .5).sum() < 50 else np.median(a[a > a.max() * .5]), 1e-9), 0, 1)
    if not n:
        m[:] = 0
    log("%s: %d surfaces, %.3f of the picture" % (name, n, (m > .5).mean()))
    e.inputs["Power"].default_value = 0.0                  # black again for the next one
    return m


def around(p, bad):
    """colour of the nearest good pixels for the edge pixels, so no paper colour is left in the edges"""
    good = ~bad
    for _ in range(3):
        s, c = np.zeros_like(p), np.zeros(p.shape[:2])
        for y in (-1, 0, 1):
            for x in (-1, 0, 1):
                g = np.roll(good, (y, x), (0, 1))
                s += np.roll(p, (y, x), (0, 1)) * g[..., None]; c += g
        f = ~good & (c > 0)
        p[f] = s[f] / c[f][:, None]
        good = good | f
    return p


def clean(p):
    """hairlines of the paper between two parts closed, faint dots and lines around the drawing removed"""
    al = p[..., 3].copy()
    grow = lambda m: np.max([np.roll(m, (y, x), (0, 1)) for y in range(-2, 3) for x in range(-2, 3)], 0)
    solid = al > .8
    seam = ~grow(~grow(solid)) & ~solid
    seam[:p.shape[0] if LONG else int(p.shape[0] * .41)] = False                    # not between the leaves of the trees
    p[..., :3] = np.where(seam[..., None], around(p[..., :3].copy(), seam | (al < .8)), p[..., :3])
    inside = ~grow(grow(~grow(solid)))
    inside[:p.shape[0] if LONG else int(p.shape[0] * .41)] = False
    al[seam | inside] = 1
    al[~grow(al > .5)] = 0
    if not LONG:                                            # loose dots along the lower edges of the store (summer, 2 Jan): less than 12 solid points in 9 x 9
        c = np.pad((al > .1).astype(np.int32), ((5, 4), (5, 4))).cumsum(0).cumsum(1)
        few = (c[9:, 9:] - c[:-9, 9:] - c[9:, :-9] + c[:-9, :-9]) < 12
        few[:int(p.shape[0] * .41)] = False
        log("clean: %d loose dots out" % (few & (al > 0)).sum()); al[few] = 0
    p[..., 3] = al
    log("clean: %d pixels of hairlines closed" % seam.sum())
    return p


def tone(parts, B, paper, cut, top, walls, river):
    import bergama_unreal_tone_v1 as U
    a = parts["sun"].astype(np.float64)
    a[..., :3] += parts["sky"][..., :3] + parts["mirror"][..., :3] * (.6 + .4 * river[..., None])      # the river mirrors as in the edge blocks (1.0 since 2 Jan)
    al = np.clip(a[..., 3:], 0, 1)
    raw = a[..., :3] / np.maximum(al, .02)                  # colour without the empty background: clean edges in the drawing
    raw = around(raw, (al[..., 0] < .98) | (paper > .02))
    wet = river > .9
    if wet.any():                                           # the one water colour of the edge blocks (BGA_LEVEL there): middle of the river brought to it, its light and dark stay
        g = np.clip(np.array([.100, .133, .156]) / np.maximum(np.median(raw[wet], 0), 1e-6), .4, 2.5)
        l = raw @ np.array([.2126, .7152, .0722]); l = around(l[..., None].repeat(3, 2), river < .5)[..., :1] / max(np.median(l[wet]), 1e-6)
        k = np.clip((l - .25) / .75, 0, 1)                  # the shadow of the canopy keeps its own blue (it turned purple) and is a little softer
        g = (g.mean() + (g - g.mean()) * k) * np.clip(l, .3, 1) ** -.35
        raw = raw * (1 + (g - 1) * np.clip(river, 0, 1)[..., None]); g = np.array([.100, .133, .156]) / np.maximum(np.median(raw[wet], 0), 1e-6)
        log("river colour, goal / reached %s" % g.round(2).tolist())
    al = np.clip(al - paper[..., None], 0, 1)               # both are shares of the pixel
    al[al < .06] = 0
    raw = np.where(al > .002, raw, np.median(raw[al[..., 0] > .5], axis=0))
    U.LE = .9
    p = U.picture(raw * 1.2, B["light"]["ev"], B["look"]["wb"] + B["white"], B["grade"], 1920, 0.0, 0.0)
    p = np.clip(p, 0, 1)
    walls = np.clip(walls - cut - top, 0, 1)                # not the walls seen through the water
    if cut.max() > 0:                                       # the store has its own light: water with the middle colour of the river pictures, dry walls pale concrete
        t = parts["store"].astype(np.float64)
        gone = t[..., 3] < .5                               # the ceiling, left out for the light: flat concrete
        t = around(t[..., :3] / np.maximum(t[..., 3:], .02), t[..., 3] < .98)
        c = np.array([int("3D5A59"[i:i + 2], 16) / 255 for i in (0, 2, 4)]) ** 2.2
        for m, goal, a_, b_ in ((np.maximum(cut, top), c, .16, .16), (walls, np.array([.60, .585, .55]), .6, .3)):
            if (m > .9).sum() < 20:
                continue
            k_ = (m > .9) & ~gone
            q = t * goal / np.maximum(np.median(t[k_], axis=0), 1e-6) if k_.sum() > 500 else np.broadcast_to(goal, t.shape)
            l_ = np.maximum(q @ (.2126, .7152, .0722), 1e-6)[..., None]          # bright spots roll off softly and keep the colour of the water
            e_ = np.where(l_ > a_, a_ + b_ * np.tanh((l_ - a_) / b_), l_)
            v = .6 * np.clip((l_ - a_) / a_, 0, 1)
            q = e_ * (q / l_ * (1 - v) + goal / (goal @ (.2126, .7152, .0722)) * v)
            if goal is not c:
                q = np.where(gone[..., None], goal, q)
            v = np.clip(m[..., None] / np.maximum(al, .02), 0, 1)
            p = p * (1 - v) + np.clip(q, 0, 1) ** (1 / 2.2) * v
            log("store: middle colour %s, darkest / lightest 5 %% %s" % ((np.median(p[m > .9], 0) * 255).round().tolist(), (np.percentile(p[m > .9].mean(-1), [5, 95]) * 255).round().tolist()))
    return clean(np.concatenate([p, al], -1))


FAR = {"sit": "sit", "walk": "walk", "push": "walk", "wade": "wade", "talk": "stand"}     # act -> role of the cast; every other act is a standing one


def people(sc, lib):
    """the old flat figures out, Human Generator people of PEOPLE_WATER.json in, dressed for their job (Aras 28 Dec 2026: "regenerate all the people with human generator aswell according to the job they do").
    A person of the cast counts by "job" + "act", then "act", then "role"; nobody in work clothes stands in for a visitor"""
    from mathutils import Matrix
    D = json.load(open(os.path.join(HERE, "PEOPLE_WATER.json"), encoding="utf-8"))[SEASON]
    cast = json.load(open(os.path.join(lib.dir, "people_cast.json"), encoding="utf-8"))
    cast = [c for c in (cast["people"] if isinstance(cast, dict) else cast) if c.get("sex")]
    for n in (n for r in D for n in r["old"]):
        o = sc.objects.get(n)
        if o:
            bpy.data.objects.remove(o)
    bpy.context.view_layer.update()
    dg, used, no = bpy.context.evaluated_depsgraph_get(), {}, []
    ground = lambda x, y, z, up: next(iter([h[1].z] if (h := sc.ray_cast(dg, Vector((x, y, z + up)), Vector((0, 0, -1)), distance=up + .4))[0] else []), None)
    todo, moved = [], []
    for i, r in enumerate(D):
        if r["action"] == "remove":
            continue
        work, role = r["job"] not in ("visitor", "student", "cyclist"), "sit" if r["act"] == "sit" else FAR.get(r["act"], "stand")
        job = lambda c: c.get("job") or "visitor"
        L = [c for c in cast if (job(c) == r["job"] if work else job(c) in ("visitor", "student", "cyclist"))]
        if not work and r["job"] != "student" and r["act"] in ("sit", "walk", "talk"):      # visitors: everybody of that pose, nobody barefoot on the square, coats only in winter
            L = [c for c in L if c["role"] == role and c.get("act") not in ("wade", "push") and (BASE == "winter" or c.get("season") != "winter")]
        L = [c for c in L if c.get("act") == r["act"] and (work or r["act"] in ("wade", "push"))] or [c for c in L if c["role"] == role] or ([c for c in cast if c["role"] == "walk" and job(c) == "visitor"] if role == "wade" else [])
        if not L:
            no.append("%s (%s, %s)" % (r["id"], r["job"], r["act"]))
            continue
        cold = BASE == "winter"
        c = min(L, key=lambda c: (job(c) != r["job"], (c.get("season") == "winter") != cold, used.get(c["key"], 0), (L.index(c) * 7 + i * 5) % 11))
        used[c["key"]] = used.get(c["key"], 0) + 1
        a, x, y, z = math.radians(r["facing"]), r["x"], r["y"], r["z"]
        if role == "sit":                                   # origin = the seat: the step, stool or chair below the hips
            for s in (0,) if r.get("seat") else (.12, *np.arange(.2, 1.5, .06)):      # the edge of the step may lie further back
                q = x - s * math.cos(a), y - s * math.sin(a)
                h = ground(*q, z, .95)
                if h is not None and .3 < h - z < .8:
                    x, y = q if s < .2 else (q[0] - .1 * math.cos(a), q[1] - .1 * math.sin(a))
                    break
            if h is None or not .3 < h - z < .8:
                log("FLAG no seat below %s: %s" % (r["id"], h if h is None else round(h - z, 2)))
                h = z + .45
            z = h
        elif r["act"] in ("wade", "sample", "rake", "sickle") or r["job"] == "water sampler":      # feet on the river bed, not on the water
            q = z + .6
            for _ in range(4):
                h = sc.ray_cast(dg, Vector((x, y, q)), Vector((0, 0, -1)), distance=1.5)
                if not h[0] or not h[4].name.startswith("water"):
                    break
                q = h[1].z - .002
            z = h[1].z if h[0] else z
        else:                                               # feet on the paving: the listed heights are up to 0.19 m off in the four seasons
            h = ground(x, y, z, .35)
            if h is None:
                log("FLAG no ground below %s" % r["id"])
            else:
                moved.append(abs(h - z)); z = h
        todo.append((c["key"], "person_" + r["id"], x, y, z, r["facing"]))
        if r["act"] == "push":                              # the bicycle at the right hand
            todo.append(("veh_Bicycle", "bicycle_" + r["id"], x + .5 * math.sin(a) + .25 * math.cos(a), y - .5 * math.cos(a) + .25 * math.sin(a), z, r["facing"]))
    for key, name, x, y, z, deg in todo:                    # all heights are taken before the first person stands there
        me = lib.load(key)
        if me:
            o = bpy.data.objects.new(name, me)
            sc.collection.objects.link(o)
            o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(deg - 90), 4, "Z")
    log("people: %d of %d placed, %d models, the same one twice: %d" % (sum(used.values()), sum(r["action"] != "remove" for r in D), len(used), sum(q - 1 for q in used.values())))
    log("feet set on the ground: %d people, farthest %.2f m" % (len(moved), max(moved, default=0)))
    if no:
        log("FLAG no model for: " + ", ".join(no))


def canopy_new(sc):
    """the canopy of the scene (roofs of 27 Dec) gets the roofs and supports of version 12 (Aras 2 Jan); same place, same materials"""
    Z = np.load(os.path.join(HERE, "canopy_water_v12.npz"))
    k, names = ("long_", ("o.264", "o.265", "o.266", "o.215")) if LONG else ("season_", ("o.050", "o.051", "o.052", "o.053"))
    for n, r in zip(names, ("glass", "panels", "steel", "timber")):
        o = sc.objects.get(n)
        if o is None:
            raise RuntimeError("canopy part %s (%s) is not in the scene" % (n, r))
        V, F = Z[k + r].astype(float), Z[r + "_faces"]
        W = np.array([o.matrix_world @ v.co for v in o.data.vertices])
        inv = np.array(o.matrix_world.inverted())
        P = V @ inv[:3, :3].T + inv[:3, 3]
        me = bpy.data.meshes.new("canopy_v12_" + r)
        me.from_pydata(P.tolist(), [], F.tolist())
        if n == "o.215":                                    # here the timber is part of a larger object: only the old canopy's faces go
            import bmesh
            old = [f.index for f in o.data.polygons if all(86.6 < W[i][0] < 95.9 and 3.6 < W[i][1] < 24.8 and W[i][2] > -.7 for i in f.vertices)]
            log("canopy timber in the long section: %d old faces out%s" % (len(old), "" if len(old) in (1002, 2004) else "  CHECK, 1002 expected"))
            gone = set(old)
            b = bmesh.new(); b.from_mesh(o.data); b.faces.ensure_lookup_table()
            bmesh.ops.delete(b, geom=[b.faces[i] for i in gone], context="FACES")
            b.from_mesh(me); b.to_mesh(o.data); b.free()
        else:
            a, e = np.vstack([W.min(0), W.max(0)]), np.vstack([V.min(0), V.max(0)])
            if np.abs(a[:, :2] - e[:, :2]).max() > .3:
                raise RuntimeError("canopy part %s stands elsewhere: %s, new %s" % (n, a.round(2).tolist(), e.round(2).tolist()))
            for m in o.data.materials:
                me.materials.append(m)
            if r == "panels":                               # the old colour picture was made for the old panels: on the new ones it came out black
                me.materials.clear(); me.materials.append(bpy.data.materials.new("canopy_white"))
            o.data = me
    log("canopy: roofs and supports of version 12")


def main():
    import addon_utils
    log("Blender %s, season %s, size x %.2f, %d samples" % (bpy.app.version_string, SEASON, SHARE, SPP))
    bpy.ops.wm.open_mainfile(filepath=os.path.join(DIR, "scene.blend"))
    canopy_new(bpy.context.scene)
    if not addon_utils.check("octane")[1]:
        addon_utils.enable("octane")
    if LONG:                                                # loose strokes under the section
        for o in [o for o in bpy.context.scene.objects if o.type == "MESH" and len(o.data.vertices) == 8 and o.dimensions.y < .3 and max((o.matrix_world @ v.co).z for v in o.data.vertices) < -4]:
            bpy.data.objects.remove(o)
    seam()
    sc, B = bpy.context.scene, B_["B"]
    cam = sc.camera
    w, h = round(sc.render.resolution_x * SHARE), round(sc.render.resolution_y * SHARE)
    d = next(o for o in sc.objects if o.type == "LIGHT" and o.data.type == "SUN").matrix_world.col[2].to_3d().normalized()
    for o in [o for o in sc.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(o)
    B_["S"]["sun"]["to_sun_local"] = list(d)                # sun of the season scene
    own, k = B_["setup"](sc)
    sun, e, sky = B_["lights"](sc)
    near = cam.data.clip_start, cam.data.clip_end
    R.measure(sc, own, k, {"sun": (e.inputs["Power"], (0, 0, 0), (0, 0, 1), B["light"]["sun_lux"] * d.z), "sky": (sky.inputs["Power"], (0, 0, 0), (0, 0, 1), B["light"]["sky_lux"])}, OUT, B["light"]["ev"], log)
    sc.camera = cam
    cam.data.octane.autofocus, cam.data.octane.aperture = False, 0.0
    c = Vector((0, 0, 47))                                  # the sun lamp stands 400 m from the middle of the block
    sun.location = c + d * 400
    if LONG:                                                # ten times as far and as large: the same light, even over 153 m
        sun.data.size *= 10
        sun.location = Vector((76, 14, 0)) + d * 4000
    log("camera %s, %.3f m wide; sun %s" % (cam.data.type, cam.data.ortho_scale, [round(x, 3) for x in d]))
    if LONG:
        os.environ.setdefault("BGA_LEAN", "1")              # small pictures for clothes and surfaces: a person is about 40 pixels high here, the card has 8 GB
    import bergama_octane_library_v1 as LL, bergama_library_table_v1 as LT
    LT.TONE.update(TONES.get(BASE, {}))
    lib = LL.Lib(os.path.join(ROOT, "cached", "render_library_kit"), B_["tree"], B_["pic"], B_["plain"], log)
    D = json.load(open(os.path.join(HERE, "water_assets.json"), encoding="utf-8"))["long" if LONG else "season"]
    gone = 0
    for q in D["remove"] + (D["bicycle"] if BASE == "spring" else []):
        o = sc.objects.get(q)
        if o:
            bpy.data.objects.remove(o)
        else:
            gone += 1
    log("old objects: %d taken out, %d were already part of another one" % (len(D["remove"]) - gone, gone))
    if LONG:                                                # the last road dash ended 1.1 m behind the block
        for o in sc.objects:
            if o.type == "MESH" and o.data.materials and o.data.materials[0] and o.data.materials[0].name == "13":
                for v in o.data.vertices:
                    q = o.matrix_world @ v.co
                    if q.y > 27.99:
                        q.y = 27.99; v.co = o.matrix_world.inverted() @ q
    D["ground_ob"] = [sc.objects[q] for q in D.get("ground", ())]      # their names change with the materials
    LT.ORBX["river_sand"] = ("gsg_Sand_Riverbed_Sand", 1.1)
    if not LONG:
        D["roles"]["6"] = "river_sand"
    materials(sc, lib, D["roles"])
    river_bed(sc, lib)
    assets(sc, lib, D)
    people(sc, lib)
    water(sc)
    wt = sc.world.node_tree
    out, env = (next(n for n in wt.nodes if n.bl_idname == q) for q in ("OctaneEditorWorldOutputNode", "OctaneTextureEnvironment"))
    vis, j = wt.nodes.new("OctaneTextureEnvironment"), wt.nodes.new("OctaneSpherical")
    im = W_["tex"](wt, W_["sky2"]())
    wt.links.new(j.outputs[0], im.node.inputs["Projection"]); wt.links.new(im, vis.inputs["Texture"]); wt.links.new(vis.outputs[0], out.inputs["Visible Environment"])
    vis.inputs["Reflections"].default_value, vis.inputs["Backplate"].default_value, vis.inputs["Refractions"].default_value = True, False, False
    vis.inputs["Power"].default_value = env.inputs["Power"].default_value
    i = cam.data.octane.imager
    i.denoiser, i.denoiser_type = True, "Open Image Denoise"
    np.save(os.path.join(OUT, "_card_mirror.npy"), np.load(os.path.join(OUT, "_card_sky.npy")))
    if LONG or "ooc" in A:                                  # pictures of the surfaces may lie in normal memory: the long section filled the card (7701 MB)
        sc.octane.out_of_core_enable, sc.octane.out_of_core_limit, sc.octane.out_of_core_gpu_headroom = True, 24576, 600
        log("pictures of the surfaces may lie in normal memory")
    path = os.path.join(OUT, SEASON)
    if "keep" in A and all(os.path.isfile(path + "_%s.npy" % n) for n in ("sun", "sky", "mirror")):
        log("light of the last run kept")                   # only the picture steps again
    else:
        R.split(sc, path, w, h, SPP, k, {"sun": e.inputs["Power"], "sky": env.inputs["Power"], "mirror": vis.inputs["Power"]}, {"sun": B_["kelvin"](B["light"]["sun_k"]), "sky": None, "mirror": None}, OUT, log)
    store = bool(sc.objects.get("water_store"))
    if store and ("keep" not in A or not os.path.isfile(path + "_store.npy")):
        store_light(sc, path, w, h, k)
    P = {n: np.load(path + "_%s.npy" % n) for n in ("sun", "sky", "mirror", "store")[:4 if store else 3]}
    q = lambda n, f: share(sc, path, w, h, k, (e.inputs["Power"], env.inputs["Power"], vis.inputs["Power"]), n, f)
    if store:
        M = q("paper", lambda o, m: m.startswith("paper")), q("cut", lambda o, m: o.name == "water_store_side"), q("top", lambda o, m: o.name == "water_store"), q("room", room)
    else:
        M = [np.zeros((h, w))] * 4
    M = (*M, q("river", lambda o, m: o.name.startswith("water_real")))      # last: from here on the river is black
    p = tone(P, B, *M)
    log("covered %.3f of the picture" % (p[..., 3] > .5).mean())
    im = bpy.data.images.new("out", w, h, alpha=True)
    im.alpha_mode = "STRAIGHT"
    im.pixels.foreach_set(p[::-1].astype(np.float32).ravel())
    im.filepath_raw, im.file_format = path + ".png", "PNG"
    im.save()


if __name__ == "__main__":
    sys.path.insert(1, os.path.join(HERE, "helpers"))
    try:
        main()
    except Exception:
        log("FLAG stopped: " + traceback.format_exc())
    finally:
        open(os.path.join(OUT, SEASON + ".txt"), "w", encoding="utf-8").write("\n".join(LOG))
