# -*- coding: utf-8 -*-
"""Bergama: the river cut lengthwise along its deep line, through one stone ramp (level water, ramp, level water), with the render library, in Octane.  v1, 28 Dec 2026
Aras, 28 Dec: "there was a river flow solution diagram that we have shelved before ... we need to create that section's render aswell".
Run     blender.exe --background --python bergama_octane_river_section_v1.py -- river_section|river_section_near build|test|final        near = the layers at the start of the ramp
Then    python bergama_house_tone_v1.py river_section <mode>        -> transparent PNG, so the diagram puts its own paper, level line and words around it
Needs   cached/render_outdoor/outdoor_river_section.npz + .json (bergama_river_section_pack_v1.py), the library kit; bergama_octane_outdoor_v1.py and what it needs beside it
Works when output/bergama_octane/house/<view>_<mode>.txt has no FLAG line.
True scale, no height stretched.  River, bank, steps, paving, trees, plants of the park stand where site file 28c has them.  Choices of this script: people, plants in the soil pockets, tufts of grass, light of 25 September 16:00 (sun 33 degrees high, compass 236).
Stones, water, foam: bergama_river_piece_v1.py (shallow water simulation, about 3 minutes the first time, kept in cached/render_outdoor).  31 Dec 2026: no foam, new rushes and sedges."""
import os, sys
_D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _D)
_Q = (sys.argv[sys.argv.index("--") + 1:] + ["river_section", "test"][len(sys.argv[sys.argv.index("--") + 1:]):])[:2] if "--" in sys.argv else ["river_section", "test"]
_ARGV_KEEP, sys.argv = sys.argv, sys.argv[:1] + ["--", "n6_yard", _Q[1]]
_T3 = open(os.path.join(_D, "bergama_octane_outdoor_v1.py"), encoding="utf-8").read()
exec(compile(_T3[:_T3.index('\nif __name__ == "__main__":\n    try:')], "bergama_octane_outdoor_v1.py", "exec"), globals())
sys.argv = _ARGV_KEEP

import bergama_river_piece_v1 as RP
import bergama_new_plants_v1 as NP

VIEW, MODE = _Q
LOOK, WATER = "all", True                                   # look of the water in bergama_river_piece_v1.py; chosen by Aras 31 Dec 2026: "Yes seems decet" to the river without foam, with the new plants


def _nofoam(h, *a, **k):
    f = np.zeros_like(h); f[:6, :6] = 1                      # the water code needs a few squares; the look below keeps them hidden
    return f, f.copy()


RP.foam, RP.froth = _nofoam, lambda *a, **k: None
RP.LOOK["all"]["foam"] = False                              # water colour as in the chosen river picture
FAR = 900.0                                                 # a long lens from far away: practically no perspective, as in the other blocks
SEC = {"river_section": {"mid": (-1.0, 0.0, 11.9), "wide": 58.0, "high": 18.0, "px": (5460, 2680)},      # mid = the point of the cut plane in the middle of the picture, wide = metres across
       "river_section_near": {"mid": (-10.5, 0.0, 0.9), "wide": 9.0, "high": 14.0, "px": (3600, 1800)}}[VIEW]
V = {"pack": "river_section", "sky": ("kloofendal_calm2_puresky_4k.hdr", 0.0), "seen": ("kloofendal_48d_partly_cloudy_puresky", (0.90, 1.05, 1.0), None), "sun": (209.0, 33.0), "near": 0.0, "life": "", "hall": None,
     "offset": (0, 0), "cam": (0.0, 0.0, 0.0, 0.0, 1.0), "lens": 36.0 * FAR / SEC["wide"], "shift": 0.0}      # y of the pack looks to compass 27: 236 - 27 = 209
W, HT = SEC["px"] if MODE == "final" else (1800, round(1800 * SEC["px"][1] / SEC["px"][0]))
SPP = {"test": 96, "final": 700}.get(MODE, 16)
CUT = {"cut_concrete": ("concrete", 3.0), "cut_soil": ("pbr_GroundTexture_ground_18", 2.0), "cut_gravel": ("pbr_GroundTexture_ground_08", 1.5)}
PLAIN["cut_membrane"] = ("17181A", .45, 0)
_surf2, _dress2 = surf, dress


def surf(role):
    """cut faces: concrete as everywhere, earth and drain gravel from the scans of the library"""
    if role in CUT and role not in MATS:
        n = CUT[role][0]
        if n in LT.ORBX:
            MATS[role] = _surf2(n)
        else:
            p = LT.pictures(KIT_DIR, LIB.kit, n)
            m, nt, u = BL["tree"]("cut_" + role)
            for q, s, data in (("col", "Albedo", False), ("rough", "Roughness", True), ("nor", "Normal", True)):
                if p[q]:
                    nt.links.new(BL["pic"](nt, p[q], data).outputs["Texture out"], u.inputs[s])
            if not p["col"]:
                log("FLAG picture of %s missing" % n)
            u.inputs["Specular"].default_value = .1
            MATS[role] = m
    return MATS[role] if role in MATS else _surf2(role)


def dress(o, role):
    _dress2(o, role)
    if role in CUT:
        lay(o.data, CUT[role][1])


# ---- places; no Octane in this part
def strip(role, x):
    """middle of a strip (quay, cycle ...) behind the steps at x"""
    Y_ = [y for y in np.arange(19, 44, .25) if role in top_at(x, y)[1]]
    return sum(Y_) / len(Y_) if Y_ else None


def top_at(x, y):
    hit, p, _n, _i, o, _m = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector((x, y, 30)), Vector((0, 0, -1)), distance=60)
    return (p.z, o.name) if hit else (None, "")


def seats(x):
    """edges of the big seating steps at x: (y of the edge, height), only steps of 38 to 50 cm"""
    H_ = [(y, *top_at(x, y)) for y in np.arange(12, 28, .04)]
    return [(b[0], b[1]) for a, b in zip(H_, H_[1:]) if "SITE_step" in b[2] and "SITE_step" in a[2] and .38 < b[1] - a[1] < .50]


SIT = [("hg_w09", -9.4, 1, 176), ("hg_m09", -8.5, 1, 186), ("hg_m11", -4.6, 0, 180), ("job_student_sit", -6.1, 2, 172), ("hg_w10", -5.2, 2, 190), ("hg_m10", -12.6, 3, 180), ("hg_w11", 3.0, 0, 176), ("hg_m08", 3.9, 0, 196),
       ("hg_w20", 6.6, 2, 184), ("hg_m18", 7.5, 2, 172), ("hg_m20", 9.4, 1, 180), ("hg_w19", 5.0, 3, 178)]      # person, x, number of the step from below, turn (180 = looks at the river)
STAND = [("hg_w02", -21.0, "quay", 90), ("hg_m03", -20.2, "quay", 92), ("job_talk_1", -2.0, "quay", 20), ("job_talk_2", -.9, "quay", 200), ("job_talk_3", -1.6, "quay", 290), ("hg_w13", 8.6, "quay", -92), ("hg_m14", 17.0, "quay", -90),
         ("hg_w04", 22.0, "quay", 88), ("hg_m01", -11.0, "quay", -86), ("hg_m13", -14.0, "pavers", 82), ("hg_w14", 9.6, "pavers", -78)]      # person, x, strip, direction of the walk (90 = downstream)
WADE = [("job_wade_1", -20.3, 3.4, 70), ("job_wade_2", -19.0, 4.8, -110), ("job_wade_3", -15.6, 8.4, 200), ("job_wade_4", 17.4, 3.6, -80), ("job_wade_5", 18.8, 5.8, 160), ("job_sampler_sample", 21.4, 2.9, 40)]      # beside the deep line, 15 cm deep


def places():
    """[person, x, y, z, turn]; turn 0 = as stored, looking along +y, 90 = looking along +x"""
    out = []
    for key, x, n, t in SIT:
        s = seats(x)
        if len(s) <= n:
            log("FLAG no seat %d at x %.1f" % (n, x)); continue
        out.append((key, x, s[n][0] + .20, s[n][1], t))
    for key, x, role, t in STAND:
        y = strip(role, x)
        if y is None:
            log("FLAG no %s at x %.1f" % (role, x)); continue
        y += {"job_talk_3": .8, "job_talk_2": .25, "hg_m03": -.7, "hg_m14": .8}.get(key, 0)
        out.append((key, x, y, top_at(x, y)[0], t))
    for key, x, y, t in WADE:
        z, on = top_at(x, y)
        if "riverbed" not in on:
            log("FLAG %s stands on %s" % (key, on))
        out.append((key, x, y, z, t))
    return out


def bed(x):
    return float(np.interp(x, BED[0], BED[1]))


# ---- scene
def green():
    P, col, n, rnd = BL["PUT"], bpy.data.collections.new("plants"), {}, random.Random(11)
    bpy.context.scene.collection.children.link(col)
    fetch = lambda L: [(me, *box_of(me)) for me in (LIB.load(LT.full(LIB.kit, q)) for q in L if LT.full(LIB.kit, q)) if me]

    def place(L, x, y, z, h):
        me, lo, hi = min(L, key=lambda m: abs(math.log(float(m[2][2] - m[1][2]) / h)) + .35 * rnd.random())
        k = h / float(hi[2] - lo[2])
        P.setdefault(me.name, []).append(Matrix.Translation((x, y, z - .03 - float(lo[2]) * k)) @ Matrix.Rotation(rnd.uniform(0, 6.283), 4, "Z") @ Matrix.Scale(k, 4))
    S, M, G_, C_, B_ = fetch(LT.PLANTS["shrub"][:3]), fetch(LT.PLANTS["mound"]), fetch(LT.PLANTS["short"]), fetch(LT.PLANTS["reed"] + LT.RUSH), fetch(LT.PEBBLES)
    for q in F_["objects"]:
        part, sp = (q[0].split("|") + [""])[:2]
        if "Tree" in part:
            s = TREE_OF.get(sp) or ("willow" if q[6] < 4.2 else "plane")
            place(fetch(LT.TREES[s][:1]), q[1], q[2], q[3], q[6]); w = "tree " + (sp or s + " by height")
        elif "Abelia" in part:
            place(S, q[1], q[2], q[3], q[6]); w = "shrub"
        else:
            place(M, q[1], q[2], q[3], .75 * q[6]); w = "low mound"
        n[w] = n.get(w, 0) + 1
    N = NP.New(BL["tree"], BL["pic"], log, V["sun"][0])      # new rushes and sedges in the soil pockets between the stones
    for x, y, r in F_["pockets"]:
        for kind, many, tall, out in (("rush", round(7 * r * r) + 3, (.72, .98), (0, .62)), ("sedge", round(12 * r) + 3, (.60, .85), (.45, 1.0))):
            for _ in range(many):
                a, d = rnd.uniform(0, 6.283), r * rnd.uniform(*out)
                px, py = x + d * math.cos(a), max(.15, y + d * math.sin(a))
                me = N.mesh(rnd.choice([q for q in NP.PLANTS if q.startswith(kind)])); lo, hi = box_of(me)
                k = rnd.uniform(*tall) / float(hi[2] - lo[2])
                P.setdefault(me.name, []).append(Matrix.Translation((px, py, bed(px) - .03 - float(lo[2]) * k)) @ Matrix.Rotation(rnd.uniform(0, 6.283), 4, "Z") @ Matrix.Scale(k, 4)); n[kind] = n.get(kind, 0) + 1
    for _ in range(14000):
        x, y = rnd.uniform(-25.9, 25.9), rnd.uniform(28, 41.9)
        z, on = top_at(x, y)
        if on.startswith("SITE_lawn"):
            place(G_, x, y, z + .02, rnd.uniform(.07, .12)); n["tufts"] = n.get("tufts", 0) + 1
    for _ in range(7000):                                    # drain gravel: single pebbles in the cut face
        x, h = rnd.uniform(-25.97, 25.97), rnd.uniform(.03, .055)
        place(B_, x, -.004, float(np.interp(x, BED[0], BED[2])) - .28 - rnd.uniform(.0, .15 - h) - h + .03, h)
    for nm, L in P.items():
        BL["spread"](col, bpy.data.meshes[nm], L)
    BL["check_places"]()
    log("plants: %s" % n)


def main():
    global BL, LIB, F_, BED
    os.makedirs(OUT, exist_ok=True)
    if MODE == "final" and not WATER:
        raise RuntimeError("the final waits: the water look is not chosen yet")
    F_ = json.load(open(os.path.join(PACK, "outdoor_river_section.json"), encoding="utf-8"))
    Z = np.load(os.path.join(PACK, "outdoor_river_section.npz"))
    BED = Z["bed_x"], Z["bed_z"], Z["cut_z"]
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
    e = math.radians(SEC["high"])
    v = Vector((0, math.cos(e), -math.sin(e)))
    sc.camera.matrix_world = Matrix.Translation(Vector(SEC["mid"]) - v * FAR) @ v.to_track_quat("-Z", "Y").to_matrix().to_4x4()
    around()
    bpy.context.view_layer.update()
    P = places()
    near = {"eye": (-9.0, .5)} if VIEW.endswith("near") else {"eye": (0.0, 0.0), "faces": (700, 700), "pebbles": 0}
    RP.deep_line(cut=True)                                   # Aras 28 Dec: 60 cm of water in the deep line, 20 cm stones
    RP.LOOK["all"].update(swallow=(1.76, 1.04, .88), scatter=(.40, .68, .88))      # the bluish, less see-through water of the edge blocks (Aras 2 Jan), 0.8 of it for 60 cm
    RP.river(globals(), F_["pockets"], os.path.join(PACK, VIEW + "_flow.npz"), look=LOOK, **near)
    n = 0
    for key, x, y, z, t in P:
        me = LIB.load(key)
        if me is None:
            log("FLAG person %s not in the kit" % key); continue
        put(me, x, y, z, -t, name="person_" + key); n += 1
    log("people: %d of %d" % (n, len(SIT) + len(STAND) + len(WADE)))
    green()
    lights({"rooms": []}, (0.0, 15.0, 1.0))
    log("scene: %d objects, %.2f million faces" % (len(sc.objects), sum(len(o.data.polygons) for o in sc.objects if o.type == "MESH") / 1e6))
    for L in SOCK.values():
        for q, w in L:
            q.default_value = w
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, VIEW + ".blend"))
    if MODE == "build":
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
        sys.stdout.flush()
        os._exit(0)                                          # everything is saved; Blender sometimes hangs when it closes after an Octane render
