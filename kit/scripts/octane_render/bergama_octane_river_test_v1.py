# -*- coding: utf-8 -*-
"""Bergama: test of the river water: one place, one light, several waters side by side.  v1, 28 Dec 2026
Aras, 28 Dec: "i want the best water quality we can use different materials on it".
Run     blender.exe --background --python bergama_octane_river_test_v1.py -- river_test|river_test_near|river_winter|river_evening|river_evening_high build|test|final [looks, e.g. clear,tone,bed,all,sun]
Then    python bergama_house_tone_v1.py river_test <look>_<mode> like=all_<mode>        the same exposure for all
Needs   cached/render_outdoor/outdoor_river_test.npz + .json (the river section pack of 28 Dec 17:44 UTC, site file 27b, kept under its own name), bergama_river_piece_v1.py, bergama_octane_river_section_v1.py and what that needs
Works when output/bergama_octane/house/river_test_<mode>.txt has no FLAG line.
Place   the stone ramp below the seating steps of the left bank (site file 27b), seen by someone who stands in the level water at its foot;  near = from the edge of the ramp;  river_winter = the same place on a day when the stream runs 16 cm above the stones
        river_evening, river_evening_high = the same two days seen upstream, low over the deep line, towards the sun of 20 April 18:50 (compass 275.5, 11 degrees high, calculated); both real banks (site file 28c, pack river_whole); trees and lawn around the pack are stand-ins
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
EVENING = VIEW.startswith("river_evening")
RP.deep_line(VIEW in ("river_winter", "river_evening_high"), whole=EVENING)      # bed chosen by Aras 28 Dec 20:41 UTC
EYE, AIM, UP, DOWN, LENS = {"river_evening": ((-12.3, 1.2), (-35.0, -0.8), 1.2, 3.5, 26), "river_evening_high": ((23.0, 1.2), (0.0, -0.8), 1.2, 4.0, 26), "river_winter": ((17.2, 2.6), (7.0, 12.2), 1.60, 12.0, 24), "river_test": ((17.2, 2.6), (7.0, 12.2), 1.60, 12.0, 24), "river_test_near": ((12.5, 2.8), (4.6, 9.6), 1.60, 23.0, 28)}[VIEW]
V.update(pack="river_test", cam=(*EYE, 0.0, *AIM), lens=LENS, shift=0.0, sun=(209.0, 33.0))
if EVENING:                                                  # 20 April 19:15, calculated: compass 279.5, 6.2 degrees high; y of the pack looks to compass 27.  The sky photo has its sun at the same height, so lamp and photo are one sun
    V.update(pack="river_whole", sun=(252.5, 6.2), sky=("qwantani_dusk_2_puresky_4k.hdr", 0.0), seen=("qwantani_sunset_puresky", (1.0, 1.0, 1.0), None), glow=80)
    WADE = []                                                # nobody in the water on the high-water day
    if not RP.OVER:                                          # looks upstream from x -12: the steps with seats lie beside and behind the eye, so people stand on the quay and in 15 cm of water
        SIT, STAND, WADE = [], [("job_talk_1", -47.0, "quay", 20), ("job_talk_2", -45.9, "quay", 200), ("hg_w02", -36.0, "quay", 90), ("hg_m03", -35.2, "quay", 92)], [("job_wade_1", -29.6, 3.2, 70), ("job_wade_2", -28.3, 4.4, -110)]
    RP.WINDY = 1.8                                           # wind breaks the sun into sparkles; our choice
    # the water itself stays the one of the daytime views (Aras 29 Dec 00:31 UTC on river_winter_sun_v12: "the visibality changes according to the depth ig which how it should be")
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
    if EVENING:
        return around_whole(r)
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


def around_whole(r):
    """evening view: the river goes on upstream (the same piece again: it ends as it begins), lawn and trees outside the pack; a gap in the trees before the sun"""
    for o in [o for o in bpy.data.objects if o.name.startswith("RIVER_")]:
        for n in (1, 2):
            q = o.copy(); q.location = (-52.0 * n, 3.6 * (n - 1), RP.DROP * n); q.name = "%s_up%d" % (o.name, n)      # the second one stands aside, else both low channels lie in one line
            bpy.context.scene.collection.objects.link(q)
    P = [(-134, -30, 2.6), (-134, 30, 2.6), (-260, 30, 3.4), (-260, -30, 3.4), (-260, -260, 7), (26, -260, 7), (26, -40, 4.3), (-90, -40, 4.3), (-90, -21, 2.2), (-260, -21, 3), (-260, 23, 3), (-90, 23, 2.4), (-90, 42, 5), (26, 42, 5), (26, 200, 8), (-260, 200, 8)]
    F = [(0, 1, 2, 3), (4, 5, 6, 7), (4, 7, 8, 9), (10, 11, 12, 15), (12, 13, 14, 15)]
    low = len(P); P += [(x, y, -3.0) for x, y, _ in P]       # the edges go down into the ground: the sky showed through below them (29 Dec, version 1)
    F += [(a, b, b + low, a + low) for f in list(F) for a, b in zip(f, f[1:] + f[:1])]
    me = bpy.data.meshes.new("behind"); me.from_pydata(P, [], F)
    o = bpy.data.objects.new("SITE_behind", me); bpy.context.scene.collection.objects.link(o); dress(o, "lawn")
    T, n = [(q, *box_of(q)) for q in (LIB.load(LT.TREES[s][0]) for s in ("willow", "ash", "plane", "tamarisk")) if q], 0
    U_ = [(q, *box_of(q)) for q in (LIB.load(LT.full(LIB.kit, k)) for k in LT.PLANTS["shrub"][:2] + LT.PLANTS["reed"][:2] if LT.full(LIB.kit, k)) if q]
    a0 = math.atan2(math.cos(math.radians(V["sun"][0])), math.sin(math.radians(V["sun"][0])))
    for k in range(900):
        x, y = (r.uniform(-170, -134), r.uniform(-45, 45)) if k % 3 == 0 else (r.uniform(-150, 20), r.choice((-1, 1)) * r.uniform(24, 75))      # every third closes the view upstream, as where a river bends
        if x > -91 and abs(y) < 43 or n >= 230:
            continue
        a = math.atan2(y - EYE[1], x - EYE[0]) - a0
        a = abs((a + math.pi) % (2 * math.pi) - math.pi)
        if a < math.radians(3.5) or a < math.radians(9) and r.random() < .55:
            continue
        wood = math.sin(.11 * x + 1.7) * math.sin(.09 * y + .6) + .25 * math.sin(.31 * (x + y))      # groups and clearings instead of a hedge
        if r.random() > .30 + .9 * max(0, wood + .25):
            continue
        q, lo, hi = T[min(len(T) - 1, int(abs(2.1 * wood + r.gauss(0, .8)) * 1.6)) if r.random() < .8 else r.randrange(len(T))]
        h = r.uniform(4, 7) if "54_41" in q.name else r.triangular(6, 17, 11); s = h / float(hi[2] - lo[2]); n += 1
        BL["PUT"].setdefault(q.name, []).append(Matrix.Translation((x, y, 3.0 + .012 * max(0, abs(y) - 21) - float(lo[2]) * s)) @ Matrix.Rotation(r.uniform(0, 6.28), 4, "Z") @ Matrix.Scale(s, 4))
    for k in range(520):                                    # low growth along the foot of the banks and at the edge of the wood
        if k < 200:
            x, y = r.uniform(-135.5, -134), r.uniform(-30, 30)
        else:
            x, y = r.uniform(-132, -91), r.choice((r.uniform(-24, -20.8), r.uniform(22.8, 26)))
        q, lo, hi = U_[r.randrange(len(U_))]
        s = r.uniform(.7, 2.1) / float(hi[2] - lo[2])
        BL["PUT"].setdefault(q.name, []).append(Matrix.Translation((x, y, 2.35 - float(lo[2]) * s)) @ Matrix.Rotation(r.uniform(0, 6.28), 4, "Z") @ Matrix.Scale(s, 4))
    log("around: %d stand-in trees" % n)


def banks(Z):
    """squares of the field covered by steps, quays and lawns of the site file: no water, no stones there"""
    im = np.zeros((RP.NY, RP.NX), bool)
    for k in ("step", "quay", "lawn", "wall"):
        for p in Z[k + "__v"][Z[k + "__t"]]:
            x, y = (p[:, 0] - RP.X0) / RP.DX - .5, (p[:, 1] - RP.Y0) / RP.DX - .5
            i0, i1, j0, j1 = max(0, math.floor(x.min())), min(RP.NX, math.ceil(x.max()) + 1), max(0, math.floor(y.min())), min(RP.NY, math.ceil(y.max()) + 1)
            d = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
            if i0 >= i1 or j0 >= j1 or abs(d) < 1e-3 or p[:, 2].max() < .02:
                continue
            Y, X = np.mgrid[j0:j1, i0:i1]
            a, b = ((y[1] - y[2]) * (X - x[2]) + (x[2] - x[1]) * (Y - y[2])) / d, ((y[2] - y[0]) * (X - x[2]) + (x[0] - x[2]) * (Y - y[2])) / d
            z = a * p[0, 2] + b * p[1, 2] + (1 - a - b) * p[2, 2]
            im[j0:j1, i0:i1] |= (np.minimum(np.minimum(a, b), 1 - a - b) > -1e-6) & (z > RP.concrete((X + .5) * RP.DX + RP.X0) + .02)
    log("banks cover %.0f %% of the field" % (100 * im.mean()))
    return im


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
    F_ = json.load(open(os.path.join(PACK, "outdoor_%s.json" % V["pack"]), encoding="utf-8"))
    Z = np.load(os.path.join(PACK, "outdoor_%s.npz" % V["pack"]))
    BED = Z["bed_x"], Z["bed_z"], Z["bed_z"]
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
    c.location.z = (float(RP.still(EYE[0])) if EVENING else RP.LEVEL) + UP
    c.rotation_euler.x = math.radians(90 - DOWN)
    around()
    worn()
    bpy.context.view_layer.update()
    for key, x, y, z, t in sorted((q for q in places() if EVENING and q[0].startswith("job_wade") or q[3] > (RP.DROP if q[1] < RP.TOP else float(RP.concrete(q[1]))) + RP.LEVEL + .1), key=lambda q: math.hypot(q[1] - AIM[0], q[2] - AIM[1]))[:8]:      # only eight people: the card has 8 GB
        me = LIB.load(key) if math.hypot(x - EYE[0], y - EYE[1]) > 2.5 else None
        if me:
            put(me, x, y, z, -t, name="person_" + key)
    if EVENING:
        RP.BANK = banks(Z)
    change, water, _w = RP.river(globals(), F_["pockets"], os.path.join(PACK, "river_flow_%s%s.npz" % ("whole" if EVENING else "line", "_winter" if RP.OVER else "")), EYE)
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
