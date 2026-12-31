# -*- coding: utf-8 -*-
"""Bergama: the wide node views N1 to N6 with the render library, in Octane.  v1, 29 Dec 2026.  First test: the shapes, trees and greens of the people views of 27 Dec, now with the library's materials and plants.  No people: they are drawn on top later (Aras 26 Dec).
Run     blender.exe --background --python bergama_octane_node_v1.py -- N1 build|test        N1 to N6;  test = 2400 px wide
Then    python bergama_house_tone_v1.py node_N1 test        -> transparent PNG
Needs   cached/render_outdoor/node_N1.npz.xz (bergama_node_pack_v1.py), the library kit; bergama_octane_outdoor_v1.py and what it needs beside it
Works when output/bergama_octane/house/node_N1_test.txt has no FLAG line.
Direction, height of the camera and sun are those of the pictures Aras saw; the frame is fitted to the block."""
import io, lzma, os, sys
_D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _D)
_Q = (sys.argv[sys.argv.index("--") + 1:] + ["test"])[:2]
_ARGV_KEEP, sys.argv = sys.argv, sys.argv[:1] + ["--", "n6_yard", _Q[1]]
_T3 = open(os.path.join(_D, "bergama_octane_outdoor_v1.py"), encoding="utf-8").read()
exec(compile(_T3[:_T3.index('\nif __name__ == "__main__":\n    try:')], "bergama_octane_outdoor_v1.py", "exec"), globals())
sys.argv = _ARGV_KEEP

NODE, MODE = _Q
VIEW, W, SPP, FAR = "node_" + NODE, 2400, 96, 4000.0
from bergama_river_piece_v1 import WATER as RIVER             # colour of the one water of all renders (Aras 31 Dec)
AS = {"wall": "wall", "deck": "stones__deck", "timber_roof": "canopy_wood", "plaster": "out_plaster", "floor": "in_floor", "frame_grey": "canopy_steel", "facet": "canopy_steel", "metal": "n_metal", "railing": "n_metal",
      "tile": "rooftile", "roofskin": "n_roof", "cut": "n_cut", "water_side": "n_side", "riverbed_back": "riverbed", "ground": "earth", "bank": "earth", "meadow": "lawn"}      # surface of the scene -> element of the table
PLAIN.update({"n_metal": ("4A4D50", .4, 0), "n_roof": ("A9ADAB", .5, 0), "n_cut": ("17181A", .9, 0), "n_side": ("334546", .5, 0)})
EARTH = ("pbr_GroundTexture_ground_18", 2.0)
BED = ("pbr_GroundTexture_ground_08", 1.5)                  # gravel, toned dark and wet as the river bed of the edge blocks (31 Dec)
KIND = {"shrub": "shrub", "short": "short", "white": "white", "yellow": "yellow", "blue": "blue", "mid": "mid", "tall": "tall", "dry": "dry", "herb": "herb", "mound": "mound", "reed": "reed"}
_surf2 = surf


def surf(role):
    if role in MATS:
        return MATS[role]
    if role.startswith("hex_"):
        MATS[role] = BL["plain"]("n_" + role, srgb_lin(role[4:10]), .75, 0)
    elif role == "bridge" and not os.path.isdir(os.path.join(KIT_DIR, "gsg", LT.ORBX[role][0])):
        log("old bridges in a plain stone colour, their material is not in the kit")
        MATS[role] = BL["plain"]("n_bridge", srgb_lin("B9AE9C"), .85, 0)
    elif role in ("earth", "riverbed"):
        p = LT.pictures(KIT_DIR, LIB.kit, (EARTH if role == "earth" else BED)[0])
        m, nt, u = BL["tree"]("n_" + role)
        for q, s, data in (("col", "Albedo", False), ("rough", "Roughness", True), ("nor", "Normal", True)):
            if p[q]:
                nt.links.new(BL["pic"](nt, p[q], data).outputs["Texture out"], u.inputs[s])
        if role == "riverbed" and u.inputs["Albedo"].is_linked:
            k, c = nt.nodes.new("OctaneMultiplyTexture"), nt.nodes.new("OctaneRGBColor")
            c.a_value = (.30, .38, .32)
            nt.links.new(u.inputs["Albedo"].links[0].from_socket, k.inputs["Texture 1"]); nt.links.new(c.outputs[0], k.inputs["Texture 2"]); nt.links.new(k.outputs[0], u.inputs["Albedo"])
        u.inputs["Specular"].default_value = .1
        MATS[role] = m
    elif role == "water":
        m, nt, u = new("n_water", "OctaneSpecularMaterial")
        u.inputs["Index of refraction"].default_value, u.inputs["Roughness"].default_value, u.inputs["Fake shadows"].default_value = 1.333, 0.0, True
        u.inputs["Transmission"].default_value = u.inputs["Reflection"].default_value = (1.0, 1.0, 1.0)
        s = nt.nodes.new("OctaneScattering")
        for n, k in (("Absorption", "swallow"), ("Scattering", "scatter")):
            r = nt.nodes.new("OctaneRGBColor")
            r.a_value = tuple(q / 10 for q in RIVER[k])
            nt.links.new(r.outputs[0], s.inputs[n])
        s.inputs["Density"].default_value, s.inputs["Invert absorption"].default_value = 10.0, False
        nt.links.new(s.outputs[0], u.inputs["Medium"])
        MATS[role] = m
    else:
        return _surf2(role)
    return MATS[role]


def shapes(Z):
    """all surfaces of the pack -> (corner points of the whole block)"""
    n, box = 0, []
    for k in sorted(q[:-3] for q in Z.files if q.endswith("__v")):
        v, t = (Z["base"] + Z[k + "__v"] * float(Z["step"])).astype(np.float32), Z[k + "__t"].astype(np.int32)
        me = bpy.data.meshes.new("SITE_" + k)
        me.vertices.add(len(v)); me.vertices.foreach_set("co", v.ravel())
        me.loops.add(t.size); me.loops.foreach_set("vertex_index", t.ravel())
        me.polygons.add(len(t)); me.polygons.foreach_set("loop_start", np.arange(0, t.size, 3, dtype=np.int32))
        me.update(calc_edges=True); me.validate()
        me.polygons.foreach_set("use_smooth", np.full(len(me.polygons), k in ("water", "lawn", "meadow", "bank", "ground", "riverbed")))
        o = bpy.data.objects.new("SITE_" + k, me)
        bpy.context.scene.collection.objects.link(o)
        role = AS.get(k, k)
        dress(o, role)
        if role in ("canopy_wood", "timber", "stones__deck"):
            lay(me, LT.ORBX[role][1], "piece")
        elif role in ("earth", "riverbed"):
            lay(me, (EARTH if role == "earth" else BED)[1])
        n += len(t); box.append((v.min(0), v.max(0)))
    log("block: %d triangles in %d surfaces" % (n, len(box)))
    lo, hi = np.min([b[0] for b in box], 0), np.max([b[1] for b in box], 0)
    return np.concatenate([(Z["base"] + Z[k][:: max(1, len(Z[k]) // 20000)] * float(Z["step"])) for k in Z.files if k.endswith("__v")]), lo, hi


def greens(Z):
    P, col, n, rnd = BL["PUT"], bpy.data.collections.new("plants"), {}, random.Random(11)
    bpy.context.scene.collection.children.link(col)
    fetch = lambda L: [(me, *box_of(me)) for me in (LIB.load(LT.full(LIB.kit, q)) for q in L if LT.full(LIB.kit, q)) if me]
    M = {}
    for i, x, y, z, h, turn in Z["plants"]:
        k = str(Z["names"][int(i)])
        if k not in M:
            s = TREE_OF.get(k[5:]) or ("willow" if h < 4.2 else "plane")
            M[k] = fetch(LT.TREES[s][:SLIM[s]] if k.startswith("tree_") else LT.PLANTS[KIND[k]][:3 if k == "shrub" else None])
            if not M[k]:
                log("FLAG no model for " + k)
        if not M[k]:
            continue
        me, lo, hi = min(M[k], key=lambda m: abs(math.log(float(m[2][2] - m[1][2]) / max(h, .05))) + .35 * rnd.random())
        c = float(h) / float(hi[2] - lo[2])
        P.setdefault(me.name, []).append(Matrix.Translation((x, y, z - .03 - float(lo[2]) * c)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Scale(c, 4))
        n[k] = n.get(k, 0) + 1
    for nm, L in P.items():
        BL["spread"](col, bpy.data.meshes[nm], L)
    BL["check_places"]()
    log("plants: %s" % n)


def main():
    global BL, LIB, HT, V
    os.makedirs(OUT, exist_ok=True)
    Z = np.load(io.BytesIO(lzma.open(os.path.join(PACK, "node_%s.npz.xz" % NODE)).read()))
    s = [float(q) for q in Z["sun"]]
    V = dict(pack=VIEW, sky=("kloofendal_calm2_puresky_4k.hdr", 0.0), seen=("kloofendal_48d_partly_cloudy_puresky", (0.90, 1.05, 1.0), None), sun=(math.degrees(math.atan2(s[0], s[1])) % 360, math.degrees(math.asin(s[2]))), near=0.0, life="",
             hall=None, offset=(0, 0), cam=(0.0, 0.0, 0.0, 0.0, 1.0), lens=50.0, shift=0.0)
    HT = W // 2
    bpy.ops.wm.read_homefile(use_empty=True)
    import addon_utils
    if not addon_utils.check("octane")[1]:
        addon_utils.enable("octane")
    BL = borrow("bergama_octane_blocks_v5.py", "\ntry:\n", ("i1_lawn_seats", "build"))
    LIB = LL.Lib(KIT_DIR, BL["tree"], BL["pic"], BL["plain"], log)
    BL["LIB"] = LIB
    sc = bpy.context.scene
    k, _e = camera(sc)
    k.inputs["Alpha channel"].default_value = True
    pts, _lo, _hi = shapes(Z)
    trees = np.array([(p[1], p[2], p[3] + p[4]) for p in Z["plants"] if str(Z["names"][int(p[0])]).startswith("tree_")])
    pts = np.concatenate([pts, trees])
    v = Vector((-1, 1, -1)).normalized()
    R3 = np.array(v.to_track_quat("-Z", "Y").to_matrix())   # right, up, back
    q = pts @ R3
    a, b = q.min(0), q.max(0)
    wide, high = (b[0] - a[0]) * 1.04, (b[1] - a[1]) * 1.06
    mid = R3 @ ((a + b) / 2)
    HT = round(W * high / wide)
    sc.camera.data.lens, sc.camera.data.clip_end = 36.0 * FAR / wide, 9000.0
    sc.camera.matrix_world = Matrix.Translation(Vector(mid) - v * FAR) @ v.to_track_quat("-Z", "Y").to_matrix().to_4x4()
    log("frame %.0f x %.0f m, %d x %d" % (wide, high, W, HT))
    greens(Z)
    lights({"rooms": []}, tuple(mid))
    d = Vector(s)                                            # lights() puts the sun 400 m away; over 200 m its shadows would fan out
    bpy.data.objects["sun"].matrix_world = Matrix.Translation(Vector(mid) + d * 4000) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Scale(10, 4)
    log("scene: %d objects, %.2f million faces" % (len(sc.objects), sum(len(o.data.polygons) for o in sc.objects if o.type == "MESH") / 1e6))
    for L in SOCK.values():
        for q, w in L:
            q.default_value = w
    if MODE == "build":
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, VIEW + ".blend"))
        return
    for g in SOCK:                                           # each light group alone; strength and colour are set in the tone step
        for h, L in SOCK.items():
            for q, w in L:
                q.default_value = w if h == g else 0.0
        R.raw(sc, os.path.join(OUT, "%s_%s_%s" % (VIEW, MODE, g)), W, HT, SPP, k, True, log)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        import traceback
        log("FLAG stopped: " + traceback.format_exc())
    finally:
        os.makedirs(OUT, exist_ok=True)
        open(os.path.join(OUT, "%s_%s.txt" % (VIEW, MODE)), "w", encoding="utf-8").write("\n".join(LOG))
