# -*- coding: utf-8 -*-
"""Bergama: test of the river water: one place, one light, several waters side by side.  v1, 28 Dec 2026
Aras, 28 Dec: "i want the best water quality we can use different materials on it".
Run     blender.exe --background --python bergama_octane_river_test_v1.py -- river_test|river_test_near|river_winter build|test|final [looks, e.g. clear,tone,bed,all,sun]
Then    python bergama_house_tone_v1.py river_test <look>_<mode> like=all_<mode>        the same exposure for all
Needs   bergama_river_piece_v1.py, bergama_octane_river_section_v1.py and what that needs
Works when output/bergama_octane/house/river_test_<mode>.txt has no FLAG line.
Place   the stone ramp below the seating steps of the left bank (site file 27b), seen by someone who stands in the level water at its foot;  near = from the edge of the ramp;  river_winter = the same place on a day when the stream runs 16 cm above the stones
Looks   clear = clear water over a clean bed;  tone = the same with the slate green of the river;  bed = clear water over a bed with silt, algae film and foam;  all = both;  firm = all, with the library's own water material (Greyscalegorilla);  sun = all, with true sunlight through the waves (photon tracing)"""
import os, sys
_D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _D)
_G = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
_G += ["river_test", "test", "clear,tone,bed,all,sun"][len(_G):]
_K4, sys.argv = sys.argv, sys.argv[:1] + ["--", "river_section", _G[1]]
_T4 = open(os.path.join(_D, "bergama_octane_river_section_v1.py"), encoding="utf-8").read()
exec(compile(_T4[:_T4.index("\ndef main():")], "bergama_octane_river_section_v1.py", "exec"), globals())
sys.argv = _K4
import bergama_river_piece_v1 as RP

NEW_ORBX["river_sand"] = "Sand Materials/Riverbed Sand.orbx"
LT.ORBX["river_sand"], LT.GOAL["river_sand"], BED_ROLE = ("gsg_Sand_Riverbed_Sand", 1.1), ("8A8272", 1.0), "river_sand"
RP.TINT["bed"] = (.52, .98, .74)                             # the sand came out purple-brown in the first pictures: back to grey-beige
FIRM = os.path.join(LIBRARY, "Everyday Materials", "Water.orbx")      # the water material of the library, look "firm": same surface, only the material changes
VIEW, MODE = _G[:2]
LOOKS = _G[2].split(",")
# eye, point looked at, height above the water, degrees downwards, lens
RP.deep_line(VIEW == "river_winter")                         # bed chosen by Aras 28 Dec 20:41 UTC
EYE, AIM, UP, DOWN, LENS = {"river_winter": ((17.2, 2.6), (7.0, 12.2), 1.60, 12.0, 24), "river_test": ((17.2, 2.6), (7.0, 12.2), 1.60, 12.0, 24), "river_test_near": ((12.5, 2.8), (4.6, 9.6), 1.60, 23.0, 28)}[VIEW]
V.update(cam=(*EYE, 0.0, *AIM), lens=LENS, shift=0.0, sun=(209.0, 33.0))
W, HT = (3200, 1800) if MODE == "final" else (1280, 720)
SPP = {"test": 220, "final": 900}.get(MODE, 16)


def photon(k):
    """kernel that carries the sun through the waves onto the bed; None when this Octane has none"""
    nt = k.id_data
    n = "OctanePhotonTracingKernel"                          # by name: the nodes of the add-on do not show up in dir(bpy.types)
    try:
        p = nt.nodes.new(n)
    except Exception:
        return None
    for s in k.inputs:
        if s.name in p.inputs:
            try:
                p.inputs[s.name].default_value = s.default_value
            except Exception:
                pass
    for q, w in (("Parallel samples", 8), ("Photon count multiplier", 14), ("Photon gathering radius", .035)):      # 2 and .01 gave hard white dots, 14 and .022 pale spots; more radius = softer net (28 Dec)
        if q in p.inputs:
            p.inputs[q].default_value = w
    nt.links.new(p.outputs[0], next(q for q in nt.nodes if q.bl_idname == "OctaneKernelOutputNode").inputs[0])
    log("photon kernel %s: %s" % (n, [s.name for s in p.inputs if "hoton" in s.name.lower() or "caustic" in s.name.lower()]))
    return p


def behind():
    """only for this test: a strip of lawn and trees upstream, where the piece of the site file ends"""
    r = random.Random(4)
    me = bpy.data.meshes.new("behind"); me.from_pydata([(-26, -60, .62), (-26, 70, .62), (-120, 70, 3), (-120, -60, 3)], [], [(0, 1, 2, 3)])
    o = bpy.data.objects.new("SITE_behind", me)
    bpy.context.scene.collection.objects.link(o)
    dress(o, "lawn")
    T = [(q, *box_of(q)) for q in (LIB.load(LT.TREES[s][0]) for s in ("willow", "ash", "ash")) if q]
    for i in range(26):
        q, lo, hi = T[r.randrange(len(T))]
        h = r.uniform(5, 9)
        k = h / float(hi[2] - lo[2])
        BL["PUT"].setdefault(q.name, []).append(Matrix.Translation((-29 - 22 * r.random(), -34 + 3.1 * i + r.uniform(-1, 1), .7 - float(lo[2]) * k)) @ Matrix.Rotation(r.uniform(0, 6.28), 4, "Z") @ Matrix.Scale(k, 4))


def worn(f=.60):
    """concrete of the seating steps: f darker (it came out almost white, 28 Dec), clouds and run marks, a damp dark band just above the water"""
    o = bpy.data.objects.get("SITE_step")
    if o is None:
        log("FLAG no seating steps"); return
    me, n = o.data, (512, 2048)
    a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", a)
    i = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", i)
    x, y, z = a.reshape(-1, 3)[i].T
    d = 52 / n[1]
    cloud = .10 * RP.noise(301, 1.1, n, d) + .07 * RP.noise(302, .28, n, d) + .05 * RP.noise(303, .06, n, d)
    run = np.repeat(RP.noise(304, .07, (8, n[1]), d)[:1], n[0], 0) * RP.sst(-.3, 1.4, RP.noise(305, 1.6, n, d))      # thin marks where rain runs down
    A = np.clip(f * (1 + cloud - .10 * np.maximum(run, 0)), .15, 1)
    h = np.linspace(-.5, 1.5, 256)[:, None]                   # height above the water, metres; the band ends unevenly
    B = .52 + .48 * RP.sst(-.02, .40, h - .10 * RP.noise(306, .35, (256, n[1]), d) - .02 * RP.noise(307, .08, (256, n[1]), d))
    lev = RP.LEVEL + (RP.concrete(x) if RP.OVER else 0)       # normal day: the still water below the ramp
    m = me.materials[0] = me.materials[0].copy()
    nt = m.node_tree
    s = next((s for q in nt.nodes for s in q.inputs if s.is_linked and s.name.lower() in ("base color", "albedo", "albedo color", "diffuse")), None)
    if s is None:
        log("FLAG no colour picture in " + m.name); return
    out = s.links[0].from_socket
    for j, (name, pic, uv) in enumerate((("steps_worn", A, (x / 52 + .5, (y + z - 19) / 13)), ("steps_damp", B, (x / 52 + .5, np.clip((z - lev + .5) / 2, .002, .998))))):
        me.uv_layers.new(name="worn%d" % j).data.foreach_set("uv", np.stack(uv, -1).astype(np.float32).ravel())
        k = nt.nodes.new("OctaneMultiplyTexture")
        nt.links.new(out, k.inputs["Texture 1"]); nt.links.new(RP.tex(globals(), nt, RP.picture(globals(), name, pic), 2 + j), k.inputs["Texture 2"])
        out = k.outputs[0]
    nt.links.new(out, s)
    log("seating steps: worn concrete, %d UV sets, middle factor %.2f" % (len(me.uv_layers), A.mean()))


def main():
    global BL, LIB, F_, BED
    os.makedirs(OUT, exist_ok=True)
    F_ = json.load(open(os.path.join(PACK, "outdoor_river_section.json"), encoding="utf-8"))
    Z = np.load(os.path.join(PACK, "outdoor_river_section.npz"))
    BED = Z["bed_x"], Z["bed_z"]
    bpy.ops.wm.read_homefile(use_empty=True)
    import addon_utils
    if not addon_utils.check("octane")[1]:
        addon_utils.enable("octane")
    BL = borrow("bergama_octane_blocks_v5.py", "\ntry:\n", ("i1_lawn_seats", "build"))
    LIB = LL.Lib(KIT_DIR, BL["tree"], BL["pic"], BL["plain"], log)
    BL["LIB"] = LIB
    sc = bpy.context.scene
    k, _e = camera(sc)
    c = sc.camera
    c.location.z = RP.LEVEL + UP
    c.rotation_euler.x = math.radians(90 - DOWN)
    around()
    worn()
    bpy.context.view_layer.update()
    for key, x, y, z, t in sorted((q for q in places() if q[3] > (RP.DROP if q[1] < RP.TOP else float(RP.concrete(q[1]))) + RP.LEVEL + .1), key=lambda q: math.hypot(q[1] - AIM[0], q[2] - AIM[1]))[:8]:      # only eight people: the card has 8 GB
        me = LIB.load(key) if math.hypot(x - EYE[0], y - EYE[1]) > 2.5 else None
        if me:
            put(me, x, y, z, -t, name="person_" + key)
    change, water, _w = RP.river(globals(), F_["pockets"], os.path.join(PACK, "river_flow_line%s.npz" % ("_winter" if RP.OVER else "")), EYE)
    behind()
    green()
    lights({"rooms": []}, (EYE[0], EYE[1], 1.0))
    log("scene: %d objects, %.2f million faces" % (len(sc.objects), sum(len(o.data.polygons) for o in sc.objects if o.type == "MESH") / 1e6))
    for L in SOCK.values():
        for q, w in L:
            q.default_value = w
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, VIEW + ".blend"))
    if MODE == "build":
        return
    k0 = k
    for look in LOOKS:
        change("all" if look in ("sun", "firm") else look)
        if look == "firm":
            if not os.path.isfile(FIRM):
                log("FLAG not found: " + FIRM); continue
            own = _w.data.materials[0]
            _w.data.materials[0] = OX.orbx_load(FIRM, None, 1, lift=0.0, log=log)
        elif "own" in locals():
            _w.data.materials[0] = own
        if look == "sun":
            p = photon(k0)
            if p is None:
                log("FLAG this Octane has no photon tracing kernel: look sun left out"); continue
            k = p
            water.inputs["Fake shadows"].default_value = False
            for q in water.inputs:
                if "caustic" in q.name.lower():
                    q.default_value = True
        for g in SOCK:                                       # each light group alone; strength and colour are set in the tone step
            for h, L in SOCK.items():
                for q, w in L:
                    q.default_value = w if h == g else 0.0
            R.raw(sc, os.path.join(OUT, "%s_%s_%s_%s" % (VIEW, look, MODE, g)), W, HT, SPP, k, True, log)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        import traceback
        log("FLAG stopped: " + traceback.format_exc())
    finally:
        os.makedirs(OUT, exist_ok=True)
        open(os.path.join(OUT, "%s_%s.txt" % (VIEW, MODE)), "w", encoding="utf-8").write("\n".join(LOG))
