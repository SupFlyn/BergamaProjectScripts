# -*- coding: utf-8 -*-
"""Bergama: buildings from outside with the render library, in Octane.  v1, 28 Dec 2026
Run     blender.exe --background --python bergama_octane_outdoor_v1.py -- n6_yard build|test|final        test = 1600 px wide
Then    python bergama_house_tone_v1.py n6_yard <mode>
Strips  one upright strip of the picture alone, so that only its own models are loaded:  ... -- <view> test 1of2 , then 2of2 (or 1of3 ...); then python bergama_join_halves_v1.py <view> test, then python bergama_house_tone_v1.py <view> joined
Words   after the mode, in any order: full = more people, plants and tree models;  ooc = pictures of the surfaces may lie in normal memory;  spp=200 = samples;  noise=0.02 = a pixel stops when it is calm enough.  They become part of the file names
Needs   cached/bergama_ue5/ifc/<model>.glb + .rooms.json, cached/render_outdoor/outdoor_<key>.npz + .json (bergama_outdoor_pack_v1.py), the library kit; bergama_octane_house_v1.py and _v2.py beside it
Works when output/bergama_octane/house/<view>_<mode>.txt has no FLAG line.
Building, ground, canopy, old town, trees and plants stand where the Archicad files have them; surfaces: one material per element (table ELEMENT).
No river in the picture (Aras 28 Dec: the water waits for its tool).  Choices of this script: people, light of 25 September 16:00 (sun calculated for Bergama: 33 degrees high, compass 236), tufts of grass near the camera."""
import os, re, sys, time
_D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _D)
_B = (sys.argv[sys.argv.index("--") + 1:] + ["n6_yard", "test"])[:2] if "--" in sys.argv else ["n6_yard", "test"]
WORDS = [q for q in (sys.argv[sys.argv.index("--") + 3:] if "--" in sys.argv else []) if q]
HALF = next((q for q in WORDS if re.fullmatch(r"\d+of\d+", q)), "")      # one strip of the picture (Aras 31 Dec: dense scenes within 8 GB)
STRIP = tuple(int(q) for q in HALF.split("of")) if HALF else (1, 1)
WORD = dict((q.split("=") + [""])[:2] for q in WORDS if q != HALF)
os.environ.setdefault("BGA_PRO_WATER", "" if "pro" in WORD else "0")      # wide views keep our own waves: with the calculated ones the shallow river read as grey gravel (heritage_steps, 1 Jan); word pro = calculated
_O, sys.argv = sys.argv, sys.argv[:1] + ["--", "n6_cafe_lib", _B[1]]
_T2 = open(os.path.join(_D, "bergama_octane_house_v2.py"), encoding="utf-8").read()
exec(compile(_T2[:_T2.index("\ntry:\n    main()")], "bergama_octane_house_v2.py", "exec"), globals())
sys.argv = _O

# cam: x, y of the eye, x, y looked at, in metres of the .glb;  people: person, x, y, direction (0 = +x, 90 = +y), height of the floor (None = the ground there)
OUTDOOR = {"n6_yard": {"model": "Guideline_N6_v18", "pack": "n6", "sit": [], "no_tree": [], "eye": 1.60, "cam": (58.0, 2.0, 72.0, 34.0), "lens": 20, "shift": 0.06, "px": (4096, 2048), "sun": (201.0, 33.0),
                       "sky": ("kloofendal_calm2_puresky_4k.hdr", 0.0), "seen": ("kloofendal_48d_partly_cloudy_puresky", (0.90, 1.05, 1.0), None), "near": 70.0, "life": "", "hall": None, "floors": (0.0, 3.5), "rooms_at": ((96.0, 24.0), (26.0, 36.0)), "chair": "cgx_48_27", "pots": [],
                       "people": [("hg_w02", 62.2, 11.2, 104, None), ("hg_m03", 63.0, 11.0, 104, None), ("job_talk_1", 69.6, 18.6, 20, None), ("job_talk_2", 70.7, 19.0, 200, None), ("job_talk_3", 70.0, 19.6, 290, None),
                                  ("hg_w13", 67.4, 14.6, 172, None), ("hg_m14", 56.6, 21.5, 80, None), ("hg_w04", 54.6, 27.0, 250, None), ("job_researcher_talk", 80.4, 22.6, 160, None), ("job_lab_talk", 79.3, 23.0, 340, None),
                                  ("hg_m01", 58.6, 33.0, 265, 0.0), ("hg_w05", 57.4, 40.5, 90, 0.0), ("hg_m13", 76.0, 24.5, 5, None), ("hg_w14", 54.0, 37.4, 0, 3.5), ("hg_m02", 88.6, 30.5, 250, 3.5)]}}
_P = os.path.join(_D, "outdoor_places_v1.json")            # further places: name -> model or null, survey turn, camera, lens, sun; one pack per view (bergama_outdoor_pack_v1.py)
if os.path.isfile(_P):
    for _k, _v in json.load(open(_P)).items():
        OUTDOOR[_k] = dict(OUTDOOR["n6_yard"], model=_v.get("model"), pack=_v.get("pack", _k), cam=tuple(_v["cam"]), lens=_v["lens"], shift=_v.get("shift", .06), sun=tuple(_v["sun"]), px=tuple(_v.get("px", (3840, 2160))), z=_v.get("z"), tz=_v.get("tz"), near=_v.get("near", 70.0), near_trees=_v.get("near_trees", True), sit=_v.get("sit", []), no_tree=_v.get("no_tree", []), people=[tuple(q) for q in _v["people"]] if "people" in _v else "auto", rooms_at=tuple(map(tuple, _v.get("rooms_at", ()))), floors=tuple(_v.get("floors", (0.0,))))
_F = os.path.join(_D, "outdoor_fill_v1.json")             # place -> plants [kind, x, y, height], benches and bicycles [what, x, y, turn], people [key, x, y, direction, where]: our own additions round N6
FILL = json.load(open(_F)) if os.path.isfile(_F) else {}
if __name__ == "__main__":
    VIEW, MODE = _B
    V = OUTDOOR[VIEW]
    FILL = FILL.get("n6" if (V["model"] or "").startswith("N6") else "begum" if (V["model"] or "").startswith("community_v2") else "", {})
    V["clouds"] = "clouds" in WORD                           # word clouds: small test first, see seen_sky()
    SPP = {"test": 96, "final": 700}.get(MODE, 16)
    W, HT = (1600, round(1600 * V["px"][1] / V["px"][0])) if MODE != "final" else V["px"]
    _H = next((int(q[:-1]) for q in WORDS if re.fullmatch(r"\d+p", q)), 0)      # 480p: height of a first check (Aras 31 Dec: "You can even get 480p")
    if _H:
        W, HT = 2 * round(_H * V["px"][0] / V["px"][1] / 2), _H
    SPP = int(WORD.get("spp") or SPP)
    TAG, FULL = "_".join([MODE] + sorted(q.replace("=", "") for q in WORDS if q != HALF) + ([HALF] if HALF else [])), W
PACK = os.path.join(ROOT, "cached", "render_outdoor")
LAP = 64                                                    # pixels a strip reaches over its edges


def strip():
    """first and last column of the strip in the whole picture"""
    i, n = STRIP
    return max(0, round(FULL * (i - 1) / n) - LAP), min(FULL, round(FULL * i / n) + LAP)
LIBRARY = os.path.join(os.path.expanduser("~"), "Downloads", "Render Library", "GreyScale Gorilla - Octane Material Collection (12-03-2026) [.orbx]", "Greyscalegorilla")
NEW_ORBX = {"out_plaster": "Textured Plaster Materials/Plaster Sand.orbx", "canopy_wood": "Colorwash Pine Materials/Natural Pine Wood 01.orbx"}      # not in the kit folder: opened from the library itself
PLAIN.update({"canopy_white": ("F2F2F0", .45, 0), "canopy_steel": ("C9CBCB", .35, 1.0), "drain": ("54585A", .55, 0), "drain_grate": ("2E3133", .6, 0), "drain_dark": ("0C0D0E", .95, 0), "house_a": ("D8CDBB", .9, 0), "house_b": ("CFC6BC", .9, 0), "house_c": ("C4B49C", .95, 0), "house_red": ("8A5E4C", .95, 0), "rooftile": ("93503A", .9, 0), "gravelroof": ("A9A49A", .95, 0), "oldstone": ("9A8F80", .95, 0)})
if __name__ == "__main__" and (V["model"] or "").startswith(("community_v1", "community_v2")) and V["model"] != "community_v15":      # exports with Turkish surface names and the canopies on the deck; table of the interior script (bergama_octane_rooms_v1.py), canopy parts as on the site
    RULES2[:0] = [("BEAM|ROOF", "roof glass", "glass"), ("ROOF", "shading facet", "canopy_white"), ("BEAM", "canopy timber|yatay|horizontal", "canopy_wood"), ("BEAM|COLUMN", "beton|açık gri", "in_plaster"), ("BEAM", ".*", "canopy_steel"),
                  (".*", r"^cam\b|railing glass", "glass"), ("CEILING", ".*", "in_ceiling"), ("SLAB", ".*", "in_floor"), ("WALL|COLUMN", "aerated|cement plaster|insulation|light gray|açık gri", "in_plaster"),
                  ("STAIR", "beton|concrete|stone", "step"), (".*", "retaining", "concrete"), (".*", "granit", "terrace"), (".*", "ahşap|kereste|laminat|wood|timber", "in_timber"), (".*", "krom|çelik|nickel|stainless", "steel"),
                  (".*", "demir|çinko|siyah|koyu", "dark"), (".*", "seramik|porselen|beyaz", "white"), (".*", "deri", "leather"), (".*", "kum beji|şeftali|peach|yellow", "fabric")]
    for _f in json.load(open(os.path.join(IFC, V["model"] + ".rooms.json"), encoding="utf-8"))["furniture"]:      # Turkish furniture names, lib_en holds the English one
        _k = {"Chair 02": "chair", "Dining Chair 01": "chair", "Round Table 01": "round", "Dining Table 01": "table", "Office Table": "table", "Coffee Table 02": "low", "Sofa 02": "cgx_68_07", "Sofa": "cgx_68_07", "Armchair 02": "cgx_78_15", "Bar Stool": "cgx_99_11", "Office Chair 02": "cgx_80_05"}.get(_f.get("lib_en") or _f["lib"])
        if _k:
            SWAP[_f["lib"]] = _k
    _load = C1["load"]

    def _clean(path):
        """building without the flower shapes of its file and without the drain bars that stood above the floor (Aras 31 Dec: "There are such drawing errors")"""
        L = _load(path)
        for o in [o for o in L if re.search("BGA flower|Canopy drains", o.name)]:
            L.remove(o); bpy.data.objects.remove(o)
        return L
    C1["load"] = _clean
SAME = {"ground": "lawn", "glass": "glass_rail"}                                   # roles of the pack that share an element

_surf = surf


def surf(role):
    if role in ("glass_rail", "glass") and role not in MATS:  # railings on the site: coated glass that mirrors little; with 1.5 the people in front stood in it like a second crowd; windows: 1.5 showed ragged pale pieces of sky (hub view 51, 2 Jan)
        m = MATS[role] = pane(role, (0.95, 0.955, 0.95)); k = 0
        for q in m.node_tree.nodes:
            if "Index of refraction" in q.inputs:
                q.inputs["Index of refraction"].default_value = 1.2 if role == "glass_rail" else 1.3; k += 1
        if not k:
            log("FLAG %s: no index of refraction found" % role)
    if role in NEW_ORBX and role not in MATS:
        d = os.path.join(KIT_DIR, "gsg", LT.ORBX[role][0])
        p = d if os.path.isdir(d) else os.path.join(LIBRARY, *NEW_ORBX[role].split("/"))
        if os.path.exists(p):
            MATS[role] = OX.orbx_load(p, None, 1, lift=0.0, edit=LT.GOAL[role], log=log)
        else:
            log("FLAG material %s not found: %s" % (role, p))
            MATS[role] = BL["plain"]("out_" + role, srgb_lin(LT.GOAL[role][0]), .8, 0)
    return _surf(role)


def outer_walls(J):
    """plaster faces that look outside get the material of the outer walls: the point 15 cm before the face lies in no room"""
    R_ = [([p[:2] for p in r["poly"]], r["z0"] - .4, r["z1"] + 1.5, min(p[0] for p in r["poly"]), max(p[0] for p in r["poly"]), min(p[1] for p in r["poly"]), max(p[1] for p in r["poly"])) for r in J["rooms"]]
    n = [0, 0]
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or not o.name.startswith("WALL") or not o.data.materials or o.data.materials[0] != MATS.get("in_plaster"):
            continue
        me = o.data
        me.materials.append(surf("out_plaster"))
        out = []
        for p in me.polygons:
            x, y, z = p.center + p.normal * .15
            out.append(int(not any(a <= x <= b and c <= y <= d and lo <= z <= hi and inside((x, y), q) for q, lo, hi, a, b, c, d in R_)))
        me.polygons.foreach_set("material_index", out)
        n[0] += len(out) - sum(out); n[1] += sum(out)
    log(("" if min(n) else "FLAG ") + "wall faces inside %d, outside %d" % tuple(n))


def open_floors(J):
    """floor faces above the ground floor that lie in no room are the open deck: concrete as in the Archicad file, not the tile of the rooms"""
    n = 0
    for o in bpy.context.scene.objects:
        if o.type == "MESH" and o.name.startswith("SLAB") and max(v.co.z for v in o.data.vertices) > 2.5:
            me = o.data; me.materials.append(surf("concrete")); k = len(me.materials) - 1
            for p in me.polygons:
                if p.center.z > 2 and not any(abs(r["z0"] - 3.0) < .6 and inside(p.center[:2], r["poly"]) for r in J["rooms"]):
                    p.material_index = k; n += 1
    log("deck: %d open floor faces" % n)


def seated(chairs):
    """people of the view's list on the chair nearest to their place"""
    n = 0
    for x, y, key in V["sit"]:
        c = min(chairs, key=lambda c: math.hypot(c[0] - x, c[1] - y), default=None)
        me = LIB.load(key)
        if c is None or me is None or math.hypot(c[0] - x, c[1] - y) > .5:
            log("FLAG no chair or person %s at %.1f, %.1f" % (key, x, y)); continue
        turn, h, z = chairs[c]
        if key.startswith("job_caf_"):                       # their hands meet a table of .75 m on a seat of .525 m; the chair is made that high, as in the interiors
            for o in [o for o in bpy.context.scene.objects if o.name.startswith(V["chair"]) and math.hypot(o.matrix_world.translation.x - c[0], o.matrix_world.translation.y - c[1]) < .02 and abs(o.matrix_world.translation.z - z) < .1]:
                o.matrix_world = o.matrix_world @ Matrix.Diagonal((1, 1, .525 / h, 1))
            h = .525
        put(me, c[0], c[1], z + h, turn - 180, name="person_" + key); n += 1
    log("seated on chairs: %d of %d" % (n, len(V["sit"])))


def around():
    """ground, canopy, seats, old town of the pack; pavers near the camera are single blocks"""
    Z, n = np.load(os.path.join(PACK, "outdoor_%s.npz" % V["pack"])), 0
    w = os.path.join(PACK, "outdoor_%s_water.npz" % V["pack"])
    deck = os.path.join(PACK, "outdoor_%s_deck.npz" % V["pack"])
    for k in sorted({q[:-3] for q in Z.files if q.endswith("__v")} | ({"water"} if os.path.isfile(w) else set())):
        v, t = (Z[k + "__v"], Z[k + "__t"]) if k + "__v" in Z.files else (None, None)
        if k == "water":
            if os.path.isfile(w):                            # the one water of all renders (Aras 31 Dec: "update all waters to be created in the same way")
                import bergama_river_piece_v1 as RP
                w = np.load(w); v, t = RP.river_sheet(w["lev"], w["at"], w["flow"], math.atan2(V["cam"][4] - V["cam"][1], V["cam"][3] - V["cam"][0]), wide=w["wide"] if "wide" in w.files else None)
                t = np.concatenate([t[:, [0, 1, 2]], t[:, [0, 2, 3]]])
                log("water sheet: %d faces, flow %s" % (len(t), w["flow"].round(2).tolist()))
            else:
                log("FLAG older water: %s missing" % w)
        if k == "timber" and os.path.isfile(deck):
            t = np.delete(t, np.load(deck)["cut"], 0)
        if k == "river" and len(t):                          # the model's water blocks still have sides and undersides: they showed as thin dark lines through the clear water
            a = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); t = t[a[:, 2] > .5 * np.linalg.norm(a, axis=1)]
        me = bpy.data.meshes.new("SITE_" + k)
        me.vertices.add(len(v)); me.vertices.foreach_set("co", v.ravel())
        me.loops.add(t.size); me.loops.foreach_set("vertex_index", t.ravel())
        me.polygons.add(len(t)); me.polygons.foreach_set("loop_start", np.arange(0, t.size, 3, dtype=np.int32))
        me.update(calc_edges=True)
        if not re.search("lawn|ground", k):                  # flat faces; only the ground is smooth
            me.attributes.new("sharp_face", "BOOLEAN", "FACE").data.foreach_set("value", np.ones(len(t), bool))
        o = bpy.data.objects.new("SITE_" + k, me)
        bpy.context.scene.collection.objects.link(o)
        n += len(t)
        if k == "water":
            import bergama_river_piece_v1 as RP
            SW = []
            m, _node = RP.water_material(globals(), SW)
            for f in SW:
                f(RP.WATER)
            for name in ("UV1", "UV2"):
                me.uv_layers.new(name=name).data.foreach_set("uv", (v[t.ravel()][:, :2] / 2.0).astype(np.float32).ravel())
            me.polygons.foreach_set("use_smooth", np.ones(len(t), bool)); me.attributes.remove(me.attributes["sharp_face"]) if "sharp_face" in me.attributes else None
            me.materials.append(m)
            continue
        role = k.replace("stones_", "").split("far_")[-1].replace("seat_", "")
        if k.startswith("stones_"):
            r = "stones__" + role
            if r not in MATS:
                MATS[r] = OX.orbx_load(os.path.join(KIT_DIR, "gsg", LT.ORBX[r][0]), None, 1, lift=0.0, edit=LT.GOAL[r], log=log)
            me.materials.append(MATS[r])
            me.uv_layers.new(name="lay").data.foreach_set("uv", Z[k + "__u"][t.ravel()].astype(np.float32).ravel())
        else:
            role = SAME.get(role, role)
            if role.startswith("win_") and role not in PLAIN:      # windows and doors of the town houses: the colour stands in the name; the panes are dark and mirror, not see-through
                PLAIN[role] = (*{"glass": ("14181B", .04), "curtain": ("E4E0D6", .9), "handle": (role[-6:], .35)}.get(role.split("_")[1], (role[-6:], .55)), 0)
            dress(o, role)
            if role in ("canopy_wood", "timber"):            # grain along every beam and board
                lay(me, LT.ORBX[role][1], "piece")
    if os.path.isfile(deck):                                 # wooden decks as separate boards (bergama_deck_boards_v1.py), oak in three tones, dark joints
        D, (gsg, _w), (tone, _f) = np.load(deck), LT.ORBX["stones__deck"], LT.GOAL["stones__deck"]
        for k, f in (("b0", 1.0), ("b1", .84), ("b2", 1.13), ("gap", 0)):
            if k + "__v" not in D.files:
                continue
            v, t = D[k + "__v"], D[k + "__t"]
            me = bpy.data.meshes.new("SITE_deck_gap" if k == "gap" else "SITE_timber_" + k)
            me.vertices.add(len(v)); me.vertices.foreach_set("co", v.ravel())
            me.loops.add(t.size); me.loops.foreach_set("vertex_index", t.ravel())
            me.polygons.add(len(t)); me.polygons.foreach_set("loop_start", np.arange(0, t.size, 3, dtype=np.int32))
            me.update(calc_edges=True)
            me.attributes.new("sharp_face", "BOOLEAN", "FACE").data.foreach_set("value", np.ones(len(t), bool))
            bpy.context.scene.collection.objects.link(bpy.data.objects.new(me.name, me))
            if k == "gap":
                me.materials.append(BL["plain"]("deck_gap", srgb_lin("3A332C"), .9)); continue
            me.materials.append(OX.orbx_load(os.path.join(KIT_DIR, "gsg", gsg), None, 1, lift=0.0, edit=(tone, f), log=log))
            me.uv_layers.new(name="lay").data.foreach_set("uv", D[k + "__u"][t.ravel()].ravel()); n += len(t)
        log("wooden deck: separate boards, %d flat triangles replaced" % len(D["cut"]))
    else:
        log("wooden deck: no board file, flat")
    log("surroundings: %d triangles in %d surfaces" % (n, len(Z.files) // 2))


def farm():
    """ploughed soil of the fields and of the raised beds (bergama_farm_fields_v1.py; Aras 2 Jan 2027: "the brown dirt should be underneath the crops and etc. Just like in real life"), soil in the greenhouse beds"""
    f = os.path.join(PACK, "outdoor_%s_farm.npz" % V["pack"])
    beds = bpy.data.objects.get("SITE_seat_ground")
    if not os.path.isfile(f) or not VIEW.startswith("n6"):
        return
    m, nt, u = BL["tree"]("soil")
    p, k, c = LT.pictures(KIT_DIR, LIB.kit, "pbr_GroundTexture_ground_18"), nt.nodes.new("OctaneMultiplyTexture"), nt.nodes.new("OctaneRGBColor")
    c.a_value = (.50, .43, .38)                              # moist, freshly turned: darker than the dry earth of the picture
    nt.links.new(BL["pic"](nt, p["col"], False).outputs["Texture out"], k.inputs["Texture 1"]); nt.links.new(c.outputs[0], k.inputs["Texture 2"])
    nt.links.new(k.outputs[0], u.inputs["Albedo"]); nt.links.new(BL["pic"](nt, p["nor"], True).outputs["Texture out"], u.inputs["Normal"])
    u.inputs["Specular"].default_value, u.inputs["Roughness"].default_value = .05, .95
    Z = np.load(f); v, t = Z["soil__v"], Z["soil__t"]
    me = bpy.data.meshes.new("SITE_soil")
    me.vertices.add(len(v)); me.vertices.foreach_set("co", v.ravel())
    me.loops.add(t.size); me.loops.foreach_set("vertex_index", t.ravel())
    me.polygons.add(len(t)); me.polygons.foreach_set("loop_start", np.arange(0, t.size, 3, dtype=np.int32)); me.update(calc_edges=True)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("SITE_soil", me))
    for q in [me] + ([beds.data] if beds else []):
        q.materials.clear(); q.materials.append(m); lay(q, 2.0)
    log("farmland: %d triangles of soil, %d crops%s" % (len(t), len(Z["crops"]), "" if beds else " FLAG no soil in the greenhouses"))


def brackets():
    """river decks fixed to the wall (Aras 2 Jan 2027: "Make these decks connected to the walls"): the old posts go, steel beams and slanting struts stand out from the wall; list deck_brackets_v1.json, sizes = our choice, not calculated"""
    f, sv = os.path.join(_D, "deck_brackets_v1.json"), json.load(open(_P))[VIEW].get("survey") if os.path.isfile(_P) else None
    if not os.path.isfile(f) or not sv or sv[2]:
        return
    L, gone, ox, oy, oz = json.load(open(f)), 0, sv[0] - 30300, sv[1] - 31800, sv[3]
    o = bpy.data.objects.get("SITE_step")
    if o:
        me = o.data; c = np.empty(len(me.polygons) * 3, np.float32); me.polygons.foreach_get("center", c); c = c.reshape(-1, 3); k = np.zeros(len(c), bool)
        if not any((np.abs(c[:, :2] - (x - ox, y - oy)).max(1) < .2).any() for x, y, z0, z1 in L["posts"] if z1 > 69):
            log("river decks: this scene has the decks of the newer site file already, nothing changed"); return
        for x, y, z0, z1 in L["posts"]:
            k |= (np.abs(c[:, :2] - (x - ox, y - oy)).max(1) < .2) & (c[:, 2] > z0 - oz - .1) & (c[:, 2] < z1 - oz + .1)
        gone = int(k.sum())
        if gone:
            import bmesh
            b = bmesh.new(); b.from_mesh(me); b.faces.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.faces[i] for i in np.nonzero(k)[0]], context="FACES"); b.to_mesh(me); b.free()
    far_ = lambda x, y: math.hypot(x - ox - V["cam"][0], y - oy - V["cam"][1]) > 260
    made = []
    for role, what in (("canopy_steel", [q for q in L["parts"] if not far_(*q[0][0][:2])]), ("step", [q for q in L["new_posts"] if not far_(*q[:2])])):
        v, t = [], []
        for q in what:
            i = len(v)
            if role == "step":                               # the second deck keeps posts, now up to the deck
                v += [(q[0] + a * .125, q[1] + b * .125, z) for z in q[2:4] for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F_ = ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))
            else:
                v += q[0]; F_ = q[1]
            t += [tuple(i + k for k in w) for w in F_]
        made.append(len(what))
        if t:
            me = bpy.data.meshes.new("SITE_%s_decks" % role); me.from_pydata([(x - ox, y - oy, z - oz) for x, y, z in v], [], t); me.update()
            o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o); dress(o, role)
    log("river decks: %d bracket parts on the wall, %d posts up to the second deck, %d faces of old posts taken out%s" % (made[0], made[1], gone, " FLAG no posts found" if sum(made) and not gone else ""))


def park(eye):
    """library benches, bicycles and people on the lawns and the promenade (Aras 2 Jan 2027: "Fill those greenary areas with few things right now they are too empty"); places = our choice, not in the Archicad model"""
    n, used, seat = {}, {k for _o, _f, k in WALK}, .45
    for what, x, y, turn in FILL.get("things", []):
        key = {"bench0": "cgx_30_05", "bench1": "cgx_30_15", "bike": "veh_Bicycle"}[what]
        me, z = LIB.load(key), ground_at(x, y)
        if me is None or z is None:
            log("FLAG %s at %.1f, %.1f not placed" % (key, x, y)); continue
        if what != "bike":
            lo, hi = box_of(me); seat = BE.seat(me)[0] or .45
            turn += 0 if hi[0] - lo[0] >= hi[1] - lo[1] else 90
        put(me, x, y, z, turn - (90 if what == "bike" else 0), name="park_" + what); n[what[:5]] = n.get(what[:5], 0) + 1
    for key, x, y, face, where in FILL.get("people", []):
        me, z = LIB.load(key) if key not in used else None, ground_at(x, y, only="SITE_")
        if me is None or z is None or math.hypot(x - eye[0], y - eye[1]) < 4:
            continue
        o = put(me, x, y, z + (seat if where == "bench" else 0), face - 90, name="person_" + key); n["people"] = n.get("people", 0) + 1
        if where == "walk" and key.startswith("hg_"):
            WALK.append((o, face, key))
    log("park: %s" % n)


def drains():
    """slot drains let into the paving (Aras, 2 Jan 2027: "Fix these gray lines"): straight in plan as in the site file, two thin steel edges, dark grating with cross slots; the paving beside a run is eased by a few cm so that the run does not wave with every slab, and the slabs are cut clean at it; pieces on timber decks or without paving go"""
    from mathutils.bvhtree import BVHTree
    import bmesh
    o = bpy.data.objects.get("SITE_drain")
    if o is None:
        return
    G = [q for q in bpy.data.objects if q.type == "MESH" and re.match("SITE_(stones|pavers|quay|cycle|asphalt|timber|deck)", q.name) and len(q.data.polygons)]
    T = [(q.name, BVHTree.FromPolygons([v.co[:] for v in q.data.vertices], [p.vertices[:] for p in q.data.polygons])) for q in G]
    up = list(range(len(o.data.vertices)))

    def root(i):
        while up[i] != i:
            up[i] = up[up[i]]; i = up[i]
        return i
    for e in o.data.edges:
        up[root(e.vertices[0])] = root(e.vertices[1])
    runs = {}
    for i in range(len(up)):
        runs.setdefault(root(i), []).append(i)

    def soft(s, z, w):                                       # height along the run, straightened over w metres
        k = np.exp(-.5 * ((s[:, None] - s) / w) ** 2); n_ = k.sum(1); m = (k * s).sum(1) / n_; h = (k * z).sum(1) / n_
        b = (k * (s - m[:, None]) * (z - h[:, None])).sum(1) / np.maximum((k * (s - m[:, None]) ** 2).sum(1), 1e-9)
        return h + b * (s - m)
    parts, gone = [], 0
    for I in runs.values():                                  # corners of one run: left top, right top, left bottom, right bottom
        m = len(I) // 4
        L = np.array([(o.data.vertices[I[k]].co + o.data.vertices[I[m + k]].co) / 2 for k in range(m)])
        f = (L[-1] - L[0])[:2]; n_ = np.hypot(*f); f = f / n_; w = np.array([-f[1], f[0]])
        S = np.linspace(0, n_, max(2, round(n_ / .2) + 1)); zc = np.interp(S, (L[:, :2] - L[0, :2]) @ f, L[:, 2]); H = []
        for q, z in zip(S, zc):
            h = []
            for d in (-.12, -.06, 0, .06, .12):
                x, y = L[0, :2] + q * f + d * w
                c = max(((r.z, nm) for nm, b in T if (r := b.ray_cast(Vector((x, y, z + .15)), Vector((0, 0, -1)), .3)[0]) is not None), default=None)
                h += [c] if c else []
            H.append(None if len(h) < 3 or any(re.search("timber|deck", q_[1]) for q_ in h) else float(np.median([q_[0] for q_ in h])))
        k = 0
        while k < len(S):
            j = k
            while j < len(S) and H[j] is not None and (j == k or abs(H[j] - H[j - 1]) < .06):      # a step in the paving ends a piece
                j += 1
            if j - k >= 8:
                z = np.array(H[k:j]); parts.append((L[0, :2], f, w, S[k:j], soft(S[k:j], z, .35), soft(S[k:j], z, 2.2)))
            elif j > k:
                gone += 1
            k = max(j, k + 1)
    parts = [(*q[:5], q[4] + np.clip(q[5] - q[4], -.06, .06)) for q in parts]
    most = max([float(abs(q[5] - q[4]).max()) for q in parts], default=0)
    for q in G:                                              # paving: eased, then cut
        if re.search("timber|deck", q.name):
            continue
        me = q.data; co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); cuts = []; old = co.copy()
        for p0, f, w, S, z0, z1 in parts:
            s, d = (old[:, :2] - p0) @ f, (old[:, :2] - p0) @ w
            k = np.nonzero((abs(d) < 1.5) & (s > S[0] - 1.3) & (s < S[-1] + 1.3))[0]
            k = k[abs(old[k, 2] - np.interp(s[k], S, z0)) < .25]
            if len(k):
                fade = np.clip((1.5 - abs(d[k])) / 1.3, 0, 1) * np.clip(1 - np.maximum(S[0] - s[k], s[k] - S[-1]) / 1.3, 0, 1)
                co[k, 2] += fade * np.interp(s[k], S, z1 - z0); cuts.append((p0, f, w, S, z1))
        if not cuts:
            continue
        me.vertices.foreach_set("co", co.ravel()); bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
        t = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", t); t = co[t.reshape(-1, 3)]; hit = []
        for p0, f, w, S, z1 in cuts:
            s, d = (t[:, :, :2] - p0) @ f, (t[:, :, :2] - p0) @ w
            k = np.nonzero((d.min(1) < .0499) & (d.max(1) > -.0499) & (s.min(1) < S[-1]) & (s.max(1) > S[0]))[0]
            hit.append([bm.faces[i] for i in k[abs(t[k, :, 2].mean(1) - np.interp(s[k].mean(1), S, z1)) < .3]])
        for (p0, f, w, S, z1), F_ in zip(cuts, hit):
            F_ = [a for a in F_ if a.is_valid]
            for c, n_ in ((p0 + .05 * w, w), (p0 - .05 * w, w), (p0 + S[0] * f, f), (p0 + S[-1] * f, f)):
                E = {e for a in F_ for e in a.edges}; W = {v for a in F_ for v in a.verts}
                r = bmesh.ops.bisect_plane(bm, geom=list(F_) + list(E) + list(W), plane_co=(*c, 0), plane_no=(*n_, 0), dist=1e-5)
                F_ = [a for a in r["geom"] if isinstance(a, bmesh.types.BMFace)]
            bad = []
            for a in F_:
                c = a.calc_center_median(); s, d = (c.x - p0[0]) * f[0] + (c.y - p0[1]) * f[1], (c.x - p0[0]) * w[0] + (c.y - p0[1]) * w[1]
                if abs(d) < .05 and S[0] < s < S[-1]:
                    bad.append(a)
            bmesh.ops.delete(bm, geom=bad, context="FACES")
        bm.to_mesh(me); bm.free(); me.update()
    M = {"drain": ([], []), "drain_grate": ([], []), "drain_dark": ([], [])}; eye = np.array(V["cam"][:2], float)

    def slab(k, p0, f, w, s0, s1, d0, d1, a0, a1, deep):     # top with four sides
        v, t = M[k]; i = len(v)
        for dz in (0, deep):
            for s, d, z in ((s0, d0, a0), (s1, d0, a1), (s1, d1, a1), (s0, d1, a0)):
                x = p0 + s * f + d * w; v.append((float(x[0]), float(x[1]), float(z - dz)))
        t.extend([(i, i + 1, i + 2, i + 3), (i, i + 4, i + 5, i + 1), (i + 1, i + 5, i + 6, i + 2), (i + 2, i + 6, i + 7, i + 3), (i + 3, i + 7, i + 4, i)])
    for p0, f, w, S, _z, z1 in parts:
        zz = lambda s: float(np.interp(s, S, z1)) + .002
        for a, b in zip(S, S[1:]):
            for d in (-.05, .042):
                slab("drain", p0, f, w, a, b, d, d + .008, zz(a), zz(b), .07)
            slab("drain_dark", p0, f, w, a, b, -.042, .042, zz(a) - .03, zz(b) - .03, .001)
            if np.hypot(*(p0 + a * f - eye)) > 30:
                slab("drain_grate", p0, f, w, a, b, -.042, .042, zz(a) - .004, zz(b) - .004, .02)
        for a in np.arange(S[0], S[-1] - .02, .028):         # bars 17 mm, slots 11 mm
            if np.hypot(*(p0 + a * f - eye)) <= 30.2:
                slab("drain_grate", p0, f, w, a, a + .017, -.042, .042, zz(a) - .003, zz(a + .017) - .003, .025)
    bpy.data.objects.remove(o)
    for k, (v, t) in M.items():
        if t:
            me = bpy.data.meshes.new("SITE_" + k); me.from_pydata(v, [], t); me.update()
            o = bpy.data.objects.new("SITE_" + k, me); bpy.context.scene.collection.objects.link(o); dress(o, k)
    log("slot drains: %d pieces, %d short ones left out, paving beside them eased by at most %.0f mm" % (len(parts), gone, 1000 * most))


def in_half(x, y, r):
    """does something r metres wide at x, y lie in the strip of the picture that is rendered now?"""
    cx, cy, _z, tx, ty = V["cam"]
    a = math.atan2(ty - cy, tx - cx); dx, dy = x - cx, y - cy
    f, s = dx * math.cos(a) + dy * math.sin(a), dx * math.sin(a) - dy * math.cos(a)      # forward, to the right
    if V.get("tz") is not None:                              # camera looks up or down: a high or low thing lies elsewhere in the picture than its foot, so everything between 4 m below and 14 m above the eye counts
        t = math.atan2(V["tz"] - V["z"], math.hypot(tx - cx, ty - cy)); r = r + abs(math.sin(t)) * 14 * 18 / V["lens"]
    u0, u1 = ((q + m - FULL / 2) / FULL * 36.0 / V["lens"] for q, m in zip(strip(), (-30, 30)))
    return (f > -r) & (s + r * math.hypot(1, u0) >= u0 * f) & (s - r * math.hypot(1, u1) <= u1 * f)


def reach(me):
    return max(math.hypot(q[0], q[1]) for q in me.bound_box) if hasattr(me, "bound_box") else max(math.hypot(q[0], q[1]) for q in box_of(me))


def halve_plants(P):
    """a model no plant of this strip shows is not loaded: its places, which only throw shadow or mirror, get the model of this strip that is closest in size.  Nothing disappears"""
    size = {}
    for nm in P:
        lo, hi = box_of(bpy.data.meshes[nm]); size[nm] = (float(hi[2] - lo[2]), reach(bpy.data.meshes[nm]), float(lo[2]))
    seen = {nm for nm, L in P.items() if any(in_half(M.translation.x, M.translation.y, size[nm][1] * max(M.to_scale())) for M in L)}
    gone = [nm for nm in P if nm not in seen and len(bpy.data.meshes[nm].polygons) > 2000]
    for nm in gone:
        big = [q for q in seen if .4 < size[q][0] / size[nm][0] < 2.5]
        if not big:
            continue
        q = min(big, key=lambda q: abs(math.log(size[q][0] / size[nm][0])) + abs(math.log(size[q][1] / size[nm][1])))
        k = size[nm][0] / size[q][0]
        for M in P.pop(nm):
            z = M.translation.z + (size[nm][2] - size[q][2] * k) * M.to_scale().z
            N = M @ Matrix.Scale(k, 4); N.translation.z = z
            P[q].append(N)
        log("strip %s: %s (%d faces) not loaded, %s stands in" % (HALF, nm, len(bpy.data.meshes[nm].polygons), q))


def halve_objects():
    """water and paving blocks outside the strip are left out, people there wear the model of somebody inside it"""
    for o in list(bpy.context.scene.objects):
        if o.type == "MESH" and re.match("SITE_(water$|stones_)", o.name) and len(o.data.polygons):
            import bmesh
            me, n = o.data, len(o.data.polygons)
            c = np.empty(n * 3, np.float32); me.polygons.foreach_get("center", c); c = c.reshape(-1, 3)
            out = ~in_half(c[:, 0], c[:, 1], 1.5)
            if out.all():
                bpy.data.objects.remove(o); continue
            b = bmesh.new(); b.from_mesh(me); b.faces.ensure_lookup_table()
            bmesh.ops.delete(b, geom=[b.faces[i] for i in np.nonzero(out)[0]], context="FACES"); b.to_mesh(me); b.free()
            log("strip %s: %s %d of %d faces" % (HALF, o.name, len(me.polygons), n))
    who = [o for o in bpy.context.scene.objects if o.name.startswith("person_")]
    seen = {o.data.name for o in who if in_half(o.location.x, o.location.y, 1.2)}
    for i, o in enumerate(who):
        if seen and o.data.name not in seen:
            o.data = bpy.data.meshes[sorted(seen)[i % len(seen)]]


def half_camera(c):
    """the same eye and lens, only the strip of the film"""
    a, b = strip(); w = b - a
    c.sensor_width, c.shift_y, c.shift_x = 36.0 * w / FULL, c.shift_y * FULL / w, ((a + b) / 2 - FULL / 2) / w
    return w


def ground_at(x, y, z=60.0, only="SITE_"):
    """height of the ground at a place, through trees, canopy and roof"""
    sc, dg = bpy.context.scene, bpy.context.evaluated_depsgraph_get()
    for _ in range(40):
        hit, p, nz, _i, o, _m = sc.ray_cast(dg, Vector((x, y, z)), Vector((0, 0, -1)), distance=200)
        if not hit:
            return None
        if o.name.startswith(only) and not re.search("canopy|glass|seat|deck_gap|far_house|far_roof|far_grav", o.name) and nz.z > .3:
            return p.z
        z = p.z - .003
    return None


TREE_OF = {"plane": "plane", "ash": "ash", "willow": "willow", "tamarisk": "willow", "olive": "olive", "stone_pine": "ash"}
SLIM = {"plane": 2, "ash": 1, "willow": 3, "olive": 5} if "full" in WORD else {"plane": 2, "ash": 1, "willow": 1, "olive": 1}      # models per kind: every plane, willow or tamarisk model has over a million faces and the card 8 GB; the small willow (131,000) stands in for tamarisk


def own_plants():
    """tamarisk and rockrose of the library, converted from 3ds Max, with our own Octane materials: light goes through the leaves (Aras 1 Jan: "we can use our superior octane special made materials anyways") -> {name: [(mesh, low corner, high corner)]}"""
    f, L = os.path.normpath(os.path.join(ROOT, "output", "render_library", "outdoor_plants.blend")), {}
    f = f if os.path.isfile(f) else f.replace(os.sep + "Assets" + os.sep, os.sep)
    if not os.path.isfile(f):
        log("FLAG own plants: no file " + f); return L
    with bpy.data.libraries.load(f, link=False) as (a, b):
        b.objects = [n for n in a.objects if n == "MT77_rockrose_01_01" or n == "Tamarix_gallica_05" and "tamarisk" in WORD]      # tamarisk only with the word tamarisk: its flowers came out a loud magenta (test of 2 Jan)
    for o in b.objects:
        me = o.data; me.name = "own_" + o.name; me.use_fake_user = True
        for i, old in enumerate(list(me.materials)):
            pic = {n.label: bpy.path.abspath(n.image.filepath, library=n.image.library) for n in old.node_tree.nodes if n.type == "TEX_IMAGE" and n.image}
            pic = {k: os.path.join(os.path.dirname(f), "outdoor_plants", re.split(r"[\\/]", q)[-1]) for k, q in pic.items()}
            m, nt, u = BL["tree"]("own_" + old.name)
            out = lambda k, data, grey=False: BL["pic"](nt, pic[k], data, grey).outputs["Texture out"]
            nt.links.new(out("albedo", False), u.inputs["Albedo"]); u.inputs["Roughness"].default_value, u.inputs["Specular"].default_value = .55, .35
            if "normal" in pic:
                nt.links.new(out("normal", True), u.inputs["Normal"])
            if "opacity" in pic:
                nt.links.new(out("opacity", True, True), u.inputs["Opacity"])
                q = nt.nodes.new("OctaneMultiplyTexture"); nt.links.new(out("translucency" if "translucency" in pic else "albedo", False), q.inputs["Texture 1"]); q.inputs["Texture 2"].default_value = .6 if "translucency" in pic else .4
                nt.links.new(q.outputs["Texture out"], u.inputs["Transmission"]); u.inputs["Transmission type"].default_value = "Thin wall (diffuse)"
            lost = [k for k, q in pic.items() if not os.path.isfile(q)]
            log("own plant %s: %s%s" % (old.name, sorted(pic), " FLAG missing " + str(lost) if lost else "")); me.materials[i] = m
        L["tamarisk" if "Tamarix" in o.name else "rockrose"] = [(me, *box_of(me))]
        bpy.data.objects.remove(o)
    return L


def green(eye):
    """trees, shrubs, low plants at the places of the site file; tufts on the lawn before the camera"""
    P, col, n, rnd = BL["PUT"], bpy.data.collections.new("plants"), {}, random.Random(11)
    bpy.context.scene.collection.children.link(col)
    fetch = lambda L: [(me, *box_of(me)) for me in (LIB.load(q) for q in L) if me]
    T = {s: fetch(LT.TREES[s][:k]) for s, k in SLIM.items()}
    OWN = own_plants() if "plants" in WORD else {}
    S, M, D = fetch(LT.PLANTS["shrub"][:3]), fetch(LT.PLANTS["mound"]), fetch(LT.PLANTS["white"])
    x, y, _z, tx, ty = V["cam"]
    ux, uy = (tx - x) / math.hypot(tx - x, ty - y), (ty - y) / math.hypot(tx - x, ty - y)

    def place(L, q, h):
        me, lo, hi = min(L, key=lambda m: abs(math.log(float(m[2][2] - m[1][2]) / h)) + .35 * rnd.random())      # the model whose own height fits best
        k = h / float(hi[2] - lo[2])
        P.setdefault(me.name, []).append(Matrix.Translation((q[1], q[2], q[3] - .03 - float(lo[2]) * k)) @ Matrix.Rotation(rnd.uniform(0, 6.283), 4, "Z") @ Matrix.Scale(k, 4))
    J_ = json.load(open(os.path.join(PACK, "outdoor_%s.json" % V["pack"]), encoding="utf-8"))
    FARM = os.path.join(PACK, "outdoor_%s_farm.npz" % V["pack"])
    FARM = np.load(FARM) if os.path.isfile(FARM) and VIEW.startswith("n6") else None
    for q in J_:
        if FARM is not None and np.hypot(*(FARM["places"] - q[1:3]).T).min() < .3:
            continue                                         # stands in the crop rows below
        lib, sp = (q[0].split("|") + [""])[:2]
        a, b = q[1] - eye[0], q[2] - eye[1]
        d, front = math.hypot(a, b), a * ux + b * uy
        if "Tree" in lib and any(math.hypot(q[1] - t[0], q[2] - t[1]) < 1.0 for t in V["no_tree"]):
            n["left out before the building"] = n.get("left out before the building", 0) + 1; continue
        if front < -25 or d < 1.2 or front < 0 and "Tree" not in lib:
            continue
        if "Tree" in lib:
            h = q[6]
            s = TREE_OF.get(sp) or ("willow" if h < 4.2 else "plane")
            place(OWN["tamarisk"] if sp == "tamarisk" and "tamarisk" in OWN and h < 6.5 else T[s], q, h); w = sp or s + " by height"      # the small tamarisk enlarged to 8 m and more would be coarse: there the willow stays
        elif d > 140:
            continue
        elif "Abelia" in lib:
            place(S, q, q[6]); w = "shrub"
        elif re.search("lavender|rosemary|rockrose", lib):
            place(OWN["rockrose"] if "rockrose" in lib and "rockrose" in OWN else M, q, (1.0 if sp == "crop" and FARM is not None else .75) * q[6]); w = "low mound"
        elif "daisy" in lib:
            place(D, q, .5); w = "white flowers"
        else:
            w = lib + " NOT DRAWN"
        n[w] = n.get(w, 0) + 1
    if FARM is not None:                                     # rosemary = grey-green sagebrush, lavender, Abelia = the green rhododendron: the nearest looks of the library
        CROP = [S, M, fetch(LT.PLANTS["shrub"][3:])]
        for kind, a, b, c, h in FARM["crops"]:
            if (a - eye[0]) * ux + (b - eye[1]) * uy > -3:
                place(CROP[int(kind)], (0, a, b, c), h); n["crops in rows"] = n.get("crops in rows", 0) + 1
    KF = {"olive": T["olive"], "shrub": S[:3], "mound": M, "white": D, "blue": fetch(LT.PLANTS["blue"]), "tall": fetch(LT.PLANTS["tall"]), "reed": fetch(LT.PLANTS["reed"][3:])} if FILL else {}
    for kind, a, b, h in FILL.get("plants", []):
        if math.hypot(a - eye[0], b - eye[1]) > (6 if kind == "olive" else 2.2) and (a - eye[0]) * ux + (b - eye[1]) * uy > -6 and not any(math.hypot(a - t[0], b - t[1]) < .3 for t in V["no_tree"]):
            c = ground_at(a, b)
            if c is not None:
                place(KF[kind], (kind, a, b, c), h); n["park " + kind] = n.get("park " + kind, 0) + 1
    G_ = fetch(LT.PLANTS["short"])
    a0, m = math.atan2(uy, ux), 0
    bpy.context.view_layer.update()
    sc, dg = bpy.context.scene, bpy.context.evaluated_depsgraph_get()
    high = eye[2] - (ground_at(*eye[:2]) or 0) > 5           # seen from above the edge of the tufts showed as a line across the lawn: even over the whole lawn in the picture
    for _ in range(160000 if high else 30000):               # lawn tufts, denser near the camera
        d, a = 110 * rnd.random() ** .5 if high else 1.2 + 45 * rnd.random() ** 1.6, a0 + rnd.uniform(-.85, .85)
        px, py = eye[0] + d * math.cos(a), eye[1] + d * math.sin(a)
        hit, p, _nz, _i, o, _m = sc.ray_cast(dg, Vector((px, py, eye[2] + 1.2)), Vector((0, 0, -1)), distance=60 if high else 30)
        if hit and o.name.startswith(("SITE_lawn", "SITE_ground")):      # bare ground that shows has the look of lawn: without tufts it was a flat dark strip (hub from the north, 2 Jan)
            place(G_, (0, px, py, p.z + .02), rnd.uniform(.07, .12)); m += 1
    n["tufts"] = m
    if "full" in WORD:
        n.update(meadow(P, eye, a0, place, fetch))
        def under(px, py):
            hit, p, _nz, _i, o, _m = sc.ray_cast(dg, Vector((px, py, eye[2] + 250)), Vector((0, 0, -1)), distance=600)
            return (o.name, p.z) if hit else None
        trees = [(M.translation.x, M.translation.y) for nm, L in P.items() for M in L if any(nm == q[0].name for K in T.values() for q in K)]
        who = [(o.location.x, o.location.y) for o in sc.objects if o.name.startswith("person_")]
        KIND = {"olive": T["olive"], "reed": fetch(LT.PLANTS["reed"][3:]), "shrub": S + (OWN.get("rockrose") or fetch(LT.PLANTS["shrub"][3:])), "mound": M, "tall": fetch(LT.PLANTS["tall"]), "blue": fetch(LT.PLANTS["blue"]), "white": D}
        for q in lush(under, eye, V["cam"][3:], V["lens"], trees, who, random.Random(VIEW + "lush"), V["model"], [q[1:3] for q in J_ if q[0].endswith("|crop")] + ([] if FARM is None else FARM["crops"][:, 1:3].tolist()) + [q[1:3] for q in FILL.get("plants", [])], V.get("near_trees", True)):
            place(KIND[q[0]], q, q[4]); n["fuller " + q[0]] = n.get("fuller " + q[0], 0) + 1
    if HALF:
        halve_plants(P)
    for nm, L in list(P.items()):
        BL["spread"](col, bpy.data.meshes[nm], L)
    BL["check_places"]()
    log("plants: %s" % n)


def lush(under, eye, aim, lens, trees, people, rnd, model, crops=(), near_trees=True):
    """fuller planting (Aras 1 Jan 2027: "make the greenary more fuller in the related images they are too empty to feel alive in anyway"): beds of shrubs, tall grasses and flowers along the lawn edges, round the trees and as islands; small olive trees at the sides; olive trees between the houses behind.  Places by chance, our choice.  Crop rows and 2 m round them stay free; near_trees False = no olive trees before the building.
    under(x, y) -> (name, height) of what one sees from above.  Paths, doors and walls stay free: every plant keeps its own width from the edge of the lawn -> [(kind, x, y, z, height)]"""
    a0, half, out, step = math.atan2(aim[1] - eye[1], aim[0] - eye[0]), math.atan(18 / lens), [], .7
    wave = lambda x, y, k: math.sin(k * x + 1.7 * math.sin(.6 * k * y)) + math.sin(.9 * k * y + 1.3 * math.sin(.7 * k * x))      # -2 to 2, patches about 3 / k metres wide
    R_ = 95 if not model else 125
    N = int(R_ / step); Z, K = np.full((2 * N + 1, 2 * N + 1), np.nan), np.full((2 * N + 1, 2 * N + 1), -1)
    for i in range(-N, N + 1):
        for j in range(-N, N + 1):
            u, v = i * step, j * step
            d = math.hypot(u, v)
            if 2 < d < R_ and abs((math.atan2(v, u) - a0 + math.pi) % (2 * math.pi) - math.pi) < half * 1.1 + 2 / d:
                t = under(eye[0] + u, eye[1] + v)
                K[i + N, j + N] = bool(t and t[0].startswith("SITE_lawn"))
                Z[i + N, j + N] = t[1] if t else np.nan
    E = np.full(K.shape, 4.0); m = int(4 / step)             # metres to the edge of the lawn, 4 = further away
    for di in range(-m, m + 1):
        for dj in range(-m, m + 1):
            E = np.where(np.roll(K, (di, dj), (0, 1)) == 0, np.minimum(E, step * math.hypot(di, dj)), E)
    T, n = list(trees), 0
    far = lambda L, x, y, r: all((x - q[0]) ** 2 + (y - q[1]) ** 2 > r * r for q in L)
    rows = {(round(x / 2), round(y / 2)) for x, y in crops}; rows = {(a + i, b + j) for a, b in rows for i in (-1, 0, 1) for j in (-1, 0, 1)}
    lawn = [(i, j) for i, j in np.argwhere(K == 1) if (round((eye[0] + (i - N) * step) / 2), round((eye[1] + (j - N) * step) / 2)) not in rows]
    rnd.shuffle(lawn)
    for i, j in lawn:                                        # small trees on the lawn, at the sides of the picture or far behind, never before the middle
        x, y = eye[0] + (i - N) * step, eye[1] + (j - N) * step
        d, a = math.hypot(x - eye[0], y - eye[1]), abs((math.atan2(y - eye[1], x - eye[0]) - a0 + math.pi) % (2 * math.pi) - math.pi) / half
        if near_trees and n < 16 and E[i, j] >= 2.8 and d > 16 and (a > .68 or d > 62 and not model) and far(T, x, y, 5.5) and far(people, x, y, 3):
            out.append(("olive", x, y, Z[i, j], rnd.uniform(4.2, 6.2))); T.append((x, y)); n += 1
    for i, j in lawn:
        x, y = eye[0] + (i - N + rnd.uniform(-.5, .5)) * step, eye[1] + (j - N + rnd.uniform(-.5, .5)) * step
        d, e = math.hypot(x - eye[0], y - eye[1]), E[i, j]
        bed = .7 <= e < 2.7 and wave(x, y, .33) > -.45 or wave(x + 40, y, .21) > 1.05 or not far(T, x, y, 1.9)
        if not bed or not far(people, x, y, 1.1):
            continue
        q, top = wave(x, y + 70, .55), min(.25 + .75 * e, .55 if d < 8 and eye[2] - Z[i, j] < 3 else 1.5)      # one kind per patch; low beside paths and before the camera
        kind, lo, hi, per = ("reed", .75, 1.25, .9) if q > .85 else ("shrub", .6, 1.3, .55) if q > .25 else ("mound", .4, .65, 1.3) if q > -.35 else ("tall", .45, .8, 2.2) if q > -1 else ("blue", .3, .5, 3.0)
        if top < lo + .05:
            kind, lo, hi, per = ("mound", .32, .5, 1.3) if q > 0 else ("white", .2, .35, 3.0)
        for _ in range(int(per + rnd.random())):
            out.append((kind, x + rnd.uniform(-.3, .3), y + rnd.uniform(-.3, .3), Z[i, j], rnd.uniform(lo, max(lo + .05, min(hi, top)))))
    n, green_ = 0, re.compile("SITE_(far_ground|far_lawn|lawn|ground)")
    for _ in range(9000):                                    # between the houses behind: every crown clear of roofs and streets
        d, a = (75 if near_trees else 190) + 345 * rnd.random() ** .8, a0 + rnd.uniform(-1.08, 1.08) * half
        x, y = eye[0] + d * math.cos(a), eye[1] + d * math.sin(a)
        if n >= 650 or not far(T, x, y, 6):
            continue
        t = [under(x + u, y + v) for u, v in ((0, 0), (2.6, 0), (-2.6, 0), (0, 2.6), (0, -2.6))]
        if all(q and green_.match(q[0]) for q in t) and max(q[1] for q in t) - min(q[1] for q in t) < 3.5:
            out.append(("olive", x, y, min(q[1] for q in t), rnd.uniform(4.0, 7.5))); T.append((x, y)); n += 1
    return out


def meadow(P, eye, a0, place, fetch):
    """fuller lawn (Aras 31 Dec: "they look so dull, so empty right now"): grass clumps, clover, daisies, yarrow and cornflowers, denser in drifts, short beside paths.  Places by chance, our choice"""
    rnd, n = random.Random(VIEW + "meadow"), {}
    sc, dg = bpy.context.scene, bpy.context.evaluated_depsgraph_get()
    K = {k: fetch(LT.PLANTS[k]) for k in ("short", "mid", "herb", "white", "blue")}
    for _ in range(90000):
        d, a = 2 + 88 * rnd.random() ** 1.3, a0 + rnd.uniform(-.85, .85)
        px, py = eye[0] + d * math.cos(a), eye[1] + d * math.sin(a)
        drift = math.sin(.31 * px + 1.7 * math.sin(.13 * py)) + math.sin(.27 * py + 1.3 * math.sin(.17 * px))      # -2 to 2
        kind = "short" if rnd.random() < .45 else "herb" if rnd.random() < .4 else "mid" if drift > .2 else "white" if drift > -.4 and rnd.random() < .6 else "blue" if drift > 0 else "short"
        hit, p, _nz, _i, o, _m = sc.ray_cast(dg, Vector((px, py, eye[2] + 14)), Vector((0, 0, -1)), distance=60)
        if not hit or not o.name.startswith("SITE_lawn"):
            continue
        if kind in ("mid", "blue") and any(not ((q := sc.ray_cast(dg, Vector((px + u, py + v, eye[2] + 14)), Vector((0, 0, -1)), distance=60))[0] and q[4].name.startswith("SITE_lawn")) for u, v in ((.8, 0), (-.8, 0), (0, .8), (0, -.8))):
            kind = "short"
        lo, hi = {"short": (.07, .12), "mid": (.18, .34), "herb": (.05, .11), "white": (.12, .28), "blue": (.30, .42)}[kind]
        place(K[kind], (0, px, py, p.z + .02), rnd.uniform(lo, hi)); n["meadow " + kind] = n.get("meadow " + kind, 0) + 1
    return n


def whole(px, py, z):
    """raised cameras only: the feet stand inside the picture, so nobody is cut off at its edge (hub view 51, 2 Jan)"""
    from bpy_extras.object_utils import world_to_camera_view as see
    sc = bpy.context.scene
    if sc.camera.location.z - z < 4:
        return True
    q = see(sc, sc.camera, Vector((px, py, z)))
    return .05 < q.y < .97 and .04 < q.x < .96


def crowd_full():
    """people sitting on the big steps, on the lawn, riding on the cycle path and more walkers and talkers; every place is checked against the ground, same places every time"""
    rnd, sc = random.Random(VIEW + "full"), bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    e, x, y = sc.camera.location.copy(), V["cam"][3] - V["cam"][0], V["cam"][4] - V["cam"][1]
    a0, half, todo, n = math.atan2(y, x), math.atan(18 / V["lens"]), [], {}
    had = [(o.location.x, o.location.y) for o, _f, _k in WALK]

    def top(px, py):
        z = 40.0
        for _ in range(30):
            hit, p, nz, _i, o, _m = sc.ray_cast(dg, Vector((px, py, z)), Vector((0, 0, -1)), distance=90)
            if not hit:
                return None
            if not re.search("canopy|glass|person", o.name):
                return p.z, o.name, nz.z
            z = p.z - .003

    def seen(px, py, z):
        return whole(px, py, z - 1.4) and not sc.ray_cast(dg, e, (Vector((px, py, z)) - e).normalized(), distance=max(.1, math.dist((px, py, z), e) - .8))[0]

    def tries(lo, hi, wide=.95):
        for _ in range(4000):
            d, a = rnd.uniform(lo, hi), a0 + rnd.uniform(-wide, wide) * half
            yield e.x + d * math.cos(a), e.y + d * math.sin(a)

    def free(px, py, r):
        return all(math.hypot(px - u, py - w) > r for u, w in had)

    def add(what, key, px, py, z, face):
        todo.append((key, px, py, z, face)); had.append((px, py)); n[what] = n.get(what, 0) + 1
    sit = ["hg_w09", "hg_m08", "hg_m11", "job_student_sit", "hg_w10", "hg_m10", "hg_w11", "hg_m09", "hg_m20"]; rnd.shuffle(sit)
    for px, py in tries(4, 45):                              # seats: an edge of 38 to 50 cm, soles on the step below
        if not sit:
            break
        t = top(px, py)
        if not t or "SITE_step" not in t[1] or t[2] < .95 or not free(px, py, .75):
            continue
        for k in range(16):
            a = k * math.pi / 8; c, s = math.cos(a), math.sin(a)
            u, w, b = top(px + .24 * c, py + .24 * s), top(px + .16 * c, py + .16 * s), top(px - .35 * c, py - .35 * s)
            f = top(px + .62 * c, py + .62 * s)
            if u and w and f and b and .38 < t[0] - u[0] < .50 and abs(u[0] - f[0]) < .02 and abs(w[0] - t[0]) < .02 and b[0] - t[0] < .02 and abs(b[0] - t[0]) < .6 and all(q and .38 < t[0] - q[0] < .50 for q in (top(px + .24 * c - .3 * s, py + .24 * s + .3 * c), top(px + .24 * c + .3 * s, py + .24 * s - .3 * c))) and seen(px, py, t[0] + .6):
                add("on the steps", sit.pop(), px, py, t[0], math.degrees(a)); break
    for key in ("hg_w12", "hg_m12"):                         # on the lawn, side by side
        for px, py in tries(9, 40):
            t = top(px, py)
            if t and "SITE_lawn" in t[1] and t[2] > .97 and free(px, py, .9) and seen(px, py, t[0] + .5):
                add("on the lawn", key, px, py, t[0], math.degrees(math.atan2(e.y - py, e.x - px)) + rnd.uniform(-70, 70)); break
    for key in ("hg_w18", "hg_m16"):                         # riders, along the path
        for px, py in tries(10, 90):
            t = top(px, py)
            if not t or "SITE_cycle" not in t[1] or not free(px, py, 4) or not seen(px, py, t[0] + 1.2):
                continue
            run = lambda a: next((q for q in np.arange(.3, 9, .3) if "SITE_cycle" not in (top(px + q * math.cos(a), py + q * math.sin(a)) or (0, ""))[1]), 9)
            a = max((k * math.pi / 18 for k in range(18)), key=lambda a: min(run(a), run(a + math.pi)))
            if run(a + math.pi / 2) > .5 and run(a - math.pi / 2) > .5:
                add("riding", key, px, py, t[0], math.degrees(a) + rnd.choice((0, 180))); break
    if VIEW == "heritage_steps":                             # idea of this view: the steps lead from the town down to the water, so people also stand on the lowest steps and look at the river
        low = []
        for px, py in tries(4, 40):
            t = top(px, py)
            if t and "SITE_step" in t[1] and t[2] > .97 and all(q and abs(q[0] - t[0]) < .03 for q in (top(px + .2 * math.cos(k), py + .2 * math.sin(k)) for k in np.arange(0, 6.2, .8))) and seen(px, py, t[0] + 1.2):
                low.append((t[0], px, py))
        low.sort()
        for key in ("job_talk_6", "hg_w17", "hg_w16", "hg_m15"):
            for z, px, py in low[:len(low) // 3]:
                if free(px, py, 1.6):
                    away = max((k * math.pi / 8 for k in range(16)), key=lambda k: z - (top(px + 1.2 * math.cos(k), py + 1.2 * math.sin(k)) or (z,))[0])
                    add("at the water", key, px, py, z, math.degrees(away)); break
    pairs = [("job_talk_4", "job_talk_5"), ("hg_w01", "hg_m04"), ("hg_w06", "hg_m07"), ("hg_w03",), ("hg_m13", "hg_w15"), ("hg_w08",), ("hg_m05", "hg_w07"), ("job_talk_6",), ("hg_m15", "hg_w16"), ("hg_w17",), ("hg_m02",)]
    used = {k for _o, _f, k in WALK} | {q[0] for q in todo}
    for j, G_ in enumerate(pairs):
        G_ = [k for k in G_ if k not in used]
        for px, py in tries(*((8, 22) if j < 3 else (16, 45) if j < 7 else (30, 80))) if G_ else ():
            t = top(px, py)
            if not t or not re.search("SITE_(stones_|pavers|quay|timber)", t[1]) or t[2] < .97 or not free(px, py, 2.0) or not seen(px, py, t[0] + 1.4):
                continue
            around_ = [top(px + 1.1 * math.cos(k), py + 1.1 * math.sin(k)) for k in np.arange(0, 6.2, .8)]
            if any(q is None or abs(q[0] - t[0]) > .15 for q in around_):
                continue
            a = rnd.uniform(0, 360)
            for i, k in enumerate(G_):                       # a pair faces each other when it talks, walks side by side otherwise
                q = math.radians(a + 90); side = (i - (len(G_) - 1) / 2) * .85
                walks = re.match("hg_(w0[1-5]|w1[35]|m0[1-4]|m1[34])", k)
                add("walking" if walks else "standing", k, px + side * math.cos(q), py + side * math.sin(q), t[0], a if walks or len(G_) == 1 else a + (90 if i == 0 else -90))
            break
    for key, px, py, z, face in todo:
        me = LIB.load(key)
        if me:
            o = put(me, px, py, z, face - 90, name="person_" + key)
            if key.startswith("hg_") and re.match("hg_(w0[1-5]|w1[35]|m0[1-4]|m1[34])", key):
                WALK.append((o, face, key))
    log("%speople added: %s" % ("" if len(todo) > 12 else "few ", n))


def riverside(eye):
    """river near the camera: pebbles and stones on the bed, larger new stones with moss, rushes and sedges where the lawn meets the water (look chosen by Aras 31 Dec; places, number and size are our choice)"""
    from mathutils.bvhtree import BVHTree
    import bergama_new_plants_v1 as NP
    part = {o.name[5:]: o.data for o in bpy.data.objects if o.name.startswith("SITE_")}
    if "water" not in part or "riverbed" not in part:
        return
    tree = lambda me: BVHTree.FromPolygons([v.co[:] for v in me.vertices], [p.vertices[:] for p in me.polygons])
    sea, bed, lawn = tree(part["water"]), tree(part["riverbed"]), tree(part["lawn"])
    down = lambda t, x, y, z=60.0: t.ray_cast(Vector((x, y, z)), Vector((0, 0, -1)), 150)[0]
    import bergama_river_piece_v1 as RP
    x, y, _z, tx, ty = V["cam"]
    R_ = lambda t, X, Y: np.array([[(q.z if (q := t.ray_cast(Vector((u, v, 60)), Vector((0, 0, -1)), 150)[0]) is not None else np.nan) for u in X] for v in Y], np.float32)
    ramp = None                                              # the stone ramps of the site file are plain slabs: 15 cm lower and part of the bed sheet, so that they run out softly and single stones carry the picture
    if "oldstone" in part:
        me = part["oldstone"]
        low = [p for p in me.polygons if p.normal.z > .9 and (b := down(bed, *p.center[:2])) is not None and .02 < p.center.z - b.z < .6]
        if low:
            co = [q.co[:] for q in me.vertices]
            ramp = BVHTree.FromPolygons([(q[0], q[1], q[2] - .15) for q in co], [p.vertices[:] for p in low])
            slab = []                                        # corners on, in or under a ramp
            for c in co:
                q = ramp.find_nearest(Vector(c), .7)[0]
                slab.append(q is not None and math.hypot(q.x - c[0], q.y - c[1]) < .12 and -.65 < c[2] - q.z < .16)
            gone = {p.index for p in me.polygons if all(slab[i] for i in p.vertices)}      # the slab with its sides and underside
            import bmesh
            bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
            bmesh.ops.delete(bm, geom=[bm.faces[i] for i in gone], context="FACES"); bm.to_mesh(me); bm.free(); me.update()
            log("stone ramps: %d faces of the slabs go into the bed" % len(gone))

    def bed_field(cx, cy, D, n):
        """heights of bed and ramps on squares of D metres, all edges rounded; which squares are ramp"""
        X, Y = cx + (np.arange(n) - n / 2) * D, cy + (np.arange(n) - n / 2) * D
        H = R_(bed, X, Y); on = ~np.isnan(H); h = np.where(on, H, 0); up = np.zeros_like(h)
        if ramp:
            r = R_(ramp, X, Y); r = np.where(np.isnan(r) | ~on, 0, np.maximum(r - h, 0))
            j, i = np.mgrid[0:n, 0:n]                        # the outline wanders by about 60 cm
            jj, ii = (np.clip(np.round(q + .6 / D * RP.noise(k, 2.5, (n, n), D)).astype(int), 0, n - 1) for q, k in ((j, 73), (i, 74)))
            up = np.where(on[jj, ii], r[jj, ii], r)
        w, W = (np.maximum(RP.soft(on.astype(np.float32), q / D), 1e-3) for q in (.6, .9))
        up = RP.soft(up, .9 / D) / W
        h = np.where(on, RP.soft(h, .6 / D) / w + up, 0)
        return X, Y, on, h, up > .02
    lx, ly = tx - x, ty - y; l_ = max(math.hypot(lx, ly), 1e-6); lx, ly = lx / l_, ly / l_
    cx, cy = x + 45 * lx, y + 45 * ly                        # fine squares from 25 m behind the camera to 115 m before it, coarse ones to 300 m
    V_, F_, n_, near_ = [], [], 0, None
    for D_, N_, mx, my in ((.2, 700, cx, cy), (.8, 500, x + 110 * lx, y + 110 * ly)):
        X_, Y_, on, h, isr = bed_field(mx, my, D_, N_)
        h = h + .03 * RP.noise(71, 1.6, (N_, N_), D_) + (.015 * RP.noise(72, .6, (N_, N_), D_) if near_ is None else 0)
        ok = on[:-1, :-1] & on[1:, :-1] & on[:-1, 1:] & on[1:, 1:]
        if near_ is None:
            near_ = X_, Y_, isr
        else:                                                # not under the fine sheet; 4 m overlap, a little lower there
            gx, gy = np.meshgrid(X_, Y_); k = np.maximum(abs(gx - cx), abs(gy - cy))
            h = np.where(k < 71, h - .06, h); ok &= k[:-1, :-1] > 66; wide_ = X_, Y_, isr
        j, i = np.nonzero(ok)
        if len(j):
            q = j * N_ + i; use, F = np.unique(np.stack([q, q + 1, q + N_ + 1, q + N_], 1), return_inverse=True); F = F.reshape(-1, 4)
            V_.append(np.stack([X_[use % N_], Y_[use // N_], h.ravel()[use]], 1)); F_.append(F + n_); n_ += len(use)

    def on_ramp(px, py):
        for X, Y, m in (near_, wide_):
            i, j = int((px - X[0]) / (X[1] - X[0]) + .5), int((py - Y[0]) / (Y[1] - Y[0]) + .5)
            if 0 <= i < len(X) and 0 <= j < len(Y):
                return bool(m[j, i])
        return False
    if V_:
        co, F = np.concatenate(V_), np.concatenate(F_)
        old = bpy.data.objects["SITE_riverbed"]; old.location.z -= .4
        me = bpy.data.meshes.new("bed_near"); me.from_pydata(co.tolist(), [], F.tolist()); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
        o = bpy.data.objects.new("RIVERBED_near", me); bpy.context.scene.collection.objects.link(o)
        dress(o, "riverbed"); bed = tree(me)
        wet_ = RP.darker(globals(), me, RP.TINT["bed"], "wet_", .35); me.materials.append(wet_.materials[0]); bpy.data.meshes.remove(wet_)      # under water the bed is wet and darker: pale ground below 15 cm of clear water read as grey gravel
        me.polygons.foreach_set("material_index", np.array([(q := down(sea, *p.center[:2])) is not None and q.z > p.center.z for p in me.polygons], np.int32))
        log("river bed sheet: %d squares" % len(F))
    far_ = tree(part["river"]) if "river" in part else sea        # flat water beyond the sheet with waves
    solid = [tree(me) for k, me in part.items() if re.fullmatch("lawn|step|quay|wall|walls|pavers|cycle|asphalt|oldstone|kerb", k)]
    NP.TONE["stone"] = ("8F8775", .90, 1.0, .4)                  # dry tops as pale as the other stones
    N, rnd, P, n = NP.New(BL["tree"], BL["pic"], log, V["sun"][0]), random.Random(VIEW + "river"), BL["PUT"], {}
    a0, half = math.atan2(ty - y, tx - x), math.atan(18 / V["lens"]) + .06
    small = [(me, *box_of(me)) for me in (LIB.load(k) for k in LT.PEBBLES) if me]
    wet_small = [(me, *box_of(me)) for me in (RP.darker(globals(), q[0], tuple(.72 * c for c in RP.TINT["stone"]), "wet_") for q in small)]      # darker and fewer under water: pale and close together they read as dry gravel where the water mirrors grey steps
    big = [(me, *box_of(me)) for me in (RP.darker(globals(), RP.slim(bpy, q, 1500), tuple(.70 * c for c in RP.TINT["stone"]), "bed_", .45) for q in (LIB.load(k) for k in LT.STONES) if q)]      # rounded and tinted as in the river pictures; untouched they came out yellow and creased

    def floor(px, py):
        """(bed, water or None, on a ramp) where the river bed lies open, else None"""
        b = down(bed, px, py)
        if b is None or any((q := t.ray_cast(b + Vector((0, 0, .02)), Vector((0, 0, 1)), 30)[0]) is not None for t in solid):
            return None
        w = down(sea, px, py) or down(far_, px, py)
        return b.z, w.z if w is not None and w.z > b.z else None, on_ramp(px, py)

    def lay(L, px, py, z, size, what, sink=.3, top=None):
        me, lo, hi = L[rnd.randrange(len(L))]
        k = size / max(float(hi[0] - lo[0]), float(hi[1] - lo[1]))
        h = k * min(1.0, (.05 + .33 * size) / (k * float(hi[2] - lo[2]))) if L is big else k      # flat rather than upright
        P.setdefault(me.name, []).append(Matrix.Translation((px, py, top - float(hi[2]) * h if top is not None else z - (float(lo[2]) + sink * float(hi[2] - lo[2])) * h)) @ Matrix.Rotation(rnd.uniform(0, 6.283), 4, "Z") @ Matrix.Diagonal((k, k, h, 1))); n[what] = n.get(what, 0) + 1

    def spot(lo, hi, p=1.0):
        d, a = lo + (hi - lo) * rnd.random() ** p, a0 + rnd.uniform(-half, half)
        return eye[0] + d * math.cos(a), eye[1] + d * math.sin(a), d
    for _ in range(160000):                                  # they also cover the straight edge of the deep line
        px, py, d = spot(2, 48)
        q = floor(px, py)
        if not q or q[1] is None and d >= 30 or q[1] is not None and rnd.random() > .35:
            continue
        L_ = rnd.uniform(.05, .13) * (1 + d / 40) if rnd.random() < .88 else rnd.uniform(.14, .34)      # one in eight clearly larger: even stones read as gravel
        if q[1] is None or q[1] - q[0] > .05 + .45 * L_:     # each at least about 5 cm under water: brown groups at the surface seemed to float (bazaar_walk, 2 Jan); none at all on the 15 cm shelf left a bare murky bed (heritage_steps, 2 Jan)
            lay(small if q[1] is None else wet_small, px, py, q[0], L_, "pebbles")
    cell = {}
    for _ in range(200000):
        px, py, d = spot(3, 90, .7)
        q = floor(px, py)
        if not q or _ >= 70000 and not q[2]:
            continue
        up = rnd.random() < .002                              # Aras 31 Dec: "too much rocks are standing out from the river": his 20 cm stones, 2 to 6 cm under water, about one in seventy larger ones looks out
        L_ = (rnd.uniform(.30, .45) if up else rnd.triangular(.15, .27, .20)) if q[2] else rnd.triangular(.15, .50, .24)
        if q[2]:                                             # ramps: packed, side by side
            k = int(px // .6), int(py // .6)
            if any(math.hypot(px - a, py - b) < .43 * (L_ + c) for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b, c in cell.get((k[0] + i, k[1] + j), ())):
                continue
            cell.setdefault(k, []).append((px, py, L_))
        elif rnd.random() > .08 + .08 * (math.sin(.7 * px + 1.3) * math.sin(.6 * py) > .35) or q[1] is not None and .65 * (.05 + .33 * L_) > q[1] - q[0] - .06:      # on the bed in groups, nearly all at least 5 cm under water: pale groups just below the surface seemed to float
            continue
        lay(big, px, py, q[0], L_, "stones on ramps" if q[2] else "stones", .35, None if not q[2] or q[1] is None else q[1] + (rnd.uniform(.02, .06) if up else -rnd.uniform(.09, .15)))
    had = []
    for _ in range(4000):                                    # new stones: they stand in shallow water, tops 5 to 25 cm above it
        if len(had) == 8:
            break
        px, py, d = spot(7, 45)
        q = floor(px, py)
        if not q or q[2] or q[1] is None or not .08 < q[1] - q[0] < .30 or any(math.hypot(px - u, py - w) < .75 for u, w in had) or had and len(had) % 4 and min(math.hypot(px - u, py - w) for u, w in had[-(len(had) % 4):]) > 2.2:      # groups of four
            continue
        L_ = (1.15, .70, .50, .42)[len(had) % 4]
        st = N.stone("ADEC"[len(had) % 4], px, py, L_, .24 * L_, q[1], q[0] + .05, rnd.uniform(0, 6.283))
        N.moss(st, q[1]); had.append((px, py))
    wet = 0
    for _ in range(40000):                                   # rushes at the foot of the lawn banks
        px, py, d = spot(5, 65, .8)
        g = down(lawn, px, py)
        if g is None or wet >= 900 or math.sin(.45 * px + .9) + math.sin(.5 * py + .31 * px) < .1:
            continue
        w = next((q for q in (down(sea, px + .7 * math.cos(k), py + .7 * math.sin(k)) for k in (0, 1.57, 3.14, 4.71)) if q is not None), None)
        if w is None or not -.12 < g.z - w.z < .30 or any((h := down(t, px, py)) is not None and h.z > g.z + .05 for t in solid):
            continue
        for kind, tall in (("rush", (.70, .98)), ("sedge", (.55, .85))):
            u, v = px + rnd.gauss(0, .15), py + rnd.gauss(0, .15)
            z = down(lawn, u, v)
            if z is None:
                continue
            me = N.mesh(rnd.choice([q for q in NP.PLANTS if q.startswith(kind)] if d < 30 else [kind + "_a"])); lo, hi = box_of(me)
            s = rnd.uniform(*tall) / float(hi[2] - lo[2])
            P.setdefault(me.name, []).append(Matrix.Translation((u, v, z.z - .03 - float(lo[2]) * s)) @ Matrix.Rotation(rnd.uniform(0, 6.283), 4, "Z") @ Matrix.Scale(s, 4)); wet += 1
    log("%splants and stones at the river: %s, %d rushes and sedges, new pieces %s" % ("" if n else "no river bed in the picture; ", n, wet, N.count))


WALK = []                                                   # people of the picture: (object, direction, key)


def crowd_auto():
    """first version of a place: people on paving, quay, steps or decks in the picture, with free room around them; places are drawn by chance, the same every time"""
    rnd, sc = random.Random(VIEW), bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    e, x, y = sc.camera.location, V["cam"][3] - V["cam"][0], V["cam"][4] - V["cam"][1]
    a0, half, had, todo = math.atan2(y, x), math.atan(18 / V["lens"]), [], []

    def free(px, py, z, r):
        for q in range(12):
            d = Vector((math.cos(q * math.pi / 6), math.sin(q * math.pi / 6), 0))
            if sc.ray_cast(dg, Vector((px, py, z + 1.0)), d, distance=r)[0]:
                return False
        return True

    def spot(lo, hi, r):
        for _ in range(500):
            d, a = rnd.uniform(lo, hi), a0 + rnd.uniform(-.82, .82) * half
            px, py = e.x + d * math.cos(a), e.y + d * math.sin(a)
            z = 40.0
            for _k in range(30):
                hit, p, nz, _i, o, _m = sc.ray_cast(dg, Vector((px, py, z)), Vector((0, 0, -1)), distance=90)
                if not hit or p.z < e.z + 1.0 and not re.search("canopy|glass", o.name):
                    break
                z = p.z - .003
            if not hit or not re.search("SITE_(stones_|pavers|quay|timber|cycle)", o.name) or nz.z < .97 or abs(p.z - e.z + V["eye"]) > 3 or not free(px, py, p.z, r) or any(math.hypot(px - u, py - w) < 1.6 + r for u, w in had):
                continue
            if not whole(px, py, p.z) or sc.ray_cast(dg, e, (Vector((px, py, p.z + 1.4)) - e).normalized(), distance=max(.1, d - 1.0))[0]:      # hidden from the camera
                continue
            had.append((px, py)); return px, py, p.z
    groups = [((9, 16), 1.6, (("job_talk_1", 0, 0, 20), ("job_talk_2", 1.1, .4, 200), ("job_talk_3", .4, 1.0, 290))), ((6, 11), .9, (("hg_w02", 0, 0, 180), ("hg_m03", .1, .75, 180))), ((7, 14), .6, (("hg_w13", 0, 0, 15),)),
              ((12, 22), .6, (("hg_m14", 0, 0, 170),)), ((14, 26), .9, (("hg_w04", 0, 0, 5), ("hg_m01", .1, .8, 5))), ((18, 32), .6, (("hg_w05", 0, 0, 185),)), ((20, 40), .6, (("hg_m13", 0, 0, 90),)), ((24, 45), .9, (("hg_w14", 0, 0, 0), ("hg_m02", 0, .8, 0)))]
    for (lo, hi), r, G_ in groups:
        s = spot(lo, hi, r)
        if s is None:
            continue
        for key, u, w, face in G_:
            c, q = math.cos(a0), math.sin(a0)
            todo.append((key, s[0] + u * c - w * q, s[1] + u * q + w * c, s[2], math.degrees(a0) + face))
    who = random.Random(VIEW + "who")                        # other walkers in every view, so the same couple does not come back
    W_, M_ = who.sample(["hg_w01", "hg_w02", "hg_w03", "hg_w04", "hg_w05", "hg_w13", "hg_w14", "hg_w15"], 5), who.sample(["hg_m01", "hg_m02", "hg_m03", "hg_m04", "hg_m13", "hg_m14"], 5)
    new = {**dict(zip(("hg_w02", "hg_w13", "hg_w04", "hg_w05", "hg_w14"), W_)), **dict(zip(("hg_m03", "hg_m14", "hg_m01", "hg_m13", "hg_m02"), M_))}
    away = 180 if who.random() < .5 else 0                   # in every second view the front pair walks away from the camera
    todo = [(new.get(k, k), px, py, z, face + (away if k in ("hg_w02", "hg_m03") else 0)) for k, px, py, z, face in todo]
    for key, px, py, z, face in todo:                        # put down after the search: every new object makes Blender recalculate the scene for the next ray
        me = LIB.load(key)
        if me:
            WALK.append((put(me, px, py, z, face - 90, name="person_" + key), face, key))
    n = len(todo)
    log("%speople placed by chance: %d" % ("" if n > 3 else "few ", n))


def crowd():
    """people of the cast; clothes and jobs come from people_cast.json"""
    cast = json.load(open(os.path.join(KIT_DIR, "people_cast.json"), encoding="utf-8"))
    cast = {c["key"]: c for c in (cast["people"] if isinstance(cast, dict) else cast)}
    n = 0
    for key, x, y, face, z in V["people"]:
        me = LIB.load(key) if key in cast else None
        g = ground_at(x, y) if z is None else z
        if me is None or g is None:
            log("FLAG person %s at %.1f, %.1f: %s" % (key, x, y, "not in the kit" if me is None else "no ground"))
            continue
        WALK.append((put(me, x, y, g, face - 90, name="person_" + key), face, key)); n += 1
    log("people: %d of %d" % (n, len(V["people"])))


def effects(sc):
    """Aras 29 Dec: "Apply these to all renders, Procedural noise, ... particles volumetric light, motion blur, color grade"; the values are choices"""
    import bergama_octane_effects_v1 as FX
    a, el = (math.radians(q) for q in V["sun"])
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, HT, 100
    go = [(o, (math.cos(math.radians(f)), math.sin(math.radians(f)), 0), 1.2) for o, f, k in WALK if re.match("hg_(w0[1-5]|w1[35]|m0[1-4]|m1[34])", k)]      # only the walkers move
    E = {"noise": [dict(names="in_lawn", size=5.0, colour=.10), dict(names="Paver|Travertine|Asphalt|Greige|Tan_Smooth|Plaster", size=4.0, colour=.05, rough=.06)],
         "air": dict(mode="outdoor", per_m=V.get("haze", .0006), radius=350.0),
         "specks": dict(number=300, size=(.0008, .002), distance=(3.0, 14.0), sun=(math.sin(a) * math.cos(el), math.cos(a) * math.cos(el), math.sin(el)))}
    if go:
        E["blur"] = dict(shutter=1 / 125, objects=go)
    FX.apply(sc, E, log)


def main():
    global W
    t0 = time.time()
    global Z0, BL, LIB
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.read_homefile(use_empty=True)
    import addon_utils
    if not addon_utils.check("octane")[1]:
        addon_utils.enable("octane")
    BL = borrow("bergama_octane_blocks_v5.py", "\ntry:\n", ("i1_lawn_seats", "build"))
    LIB = LL.Lib(KIT_DIR, BL["tree"], BL["pic"], BL["plain"], log)
    BL["LIB"] = LIB
    V["offset"], c = (0, 0), V["cam"]
    V["cam"] = (c[0], c[1], None, c[2], c[3])
    sc = bpy.context.scene
    k, eye = camera(sc)
    J = json.load(open(os.path.join(IFC, V["model"] + ".rooms.json"), encoding="utf-8")) if V["model"] else {"rooms": [], "furniture": []}
    if V["model"]:
        building(J)
        outer_walls(J)
        open_floors(J)
    around()
    farm()
    drains()
    bpy.context.view_layer.update()
    z = ground_at(*eye[:2])
    if z is None:
        raise RuntimeError("no ground under the camera")
    z = V["z"] if V.get("z") is not None else z + V["eye"]     # a camera set in Archicad keeps its own height
    if V.get("tz") is not None:
        sc.camera.rotation_euler.x += math.atan2(V["tz"] - z, math.hypot(V["cam"][3] - eye[0], V["cam"][4] - eye[1]))
    sc.camera.location.z, eye = z, (eye[0], eye[1], z)
    log("camera %.2f m above floor 0, %.2f m above the ground there" % (z, z - (ground_at(*eye[:2]) or 0)))
    left, chairs = J["furniture"], {}
    for q in (eye, *V["rooms_at"]):                          # chairs and tables on both floors; furniture() takes what stands within 34 m of a point
        now = [f for f in left if math.hypot(f["at"][0] - q[0], f["at"][1] - q[1]) <= 34]
        left = [f for f in left if f not in now]
        for Z0 in V["floors"]:
            chairs.update(furniture(dict(J, furniture=now), q)[1])
    if V["sit"]:
        seated(chairs)
    crowd_auto() if V["people"] == "auto" else crowd()
    if "full" in WORD and V["people"] == "auto":
        crowd_full()
    brackets()
    park(eye)
    riverside(eye)
    green(eye)
    lights(J, eye)
    log("scene built after %.0f s" % (time.time() - t0))
    log("scene: %d objects, %.2f million faces" % (len(sc.objects), sum(len(o.data.polygons) for o in sc.objects if o.type == "MESH") / 1e6))
    for L in SOCK.values():
        for q, v in L:
            q.default_value = v
    if HALF:
        halve_objects()
    effects(sc)
    if "ooc" in WORD:                                        # surface pictures that do not fit on the card stay in normal memory
        sc.octane.out_of_core_enable, sc.octane.out_of_core_limit, sc.octane.out_of_core_gpu_headroom = True, 24576, 600
        log("normal memory for pictures: %s, %s MB" % (sc.octane.out_of_core_enable, sc.octane.out_of_core_limit))
    if "noise" in WORD:
        for name, q in (("Adaptive sampling", True), ("Noise threshold", float(WORD["noise"])), ("Min. adaptive samples", max(32, SPP // 8))):
            if name in k.inputs:
                k.inputs[name].default_value = q
            else:
                log("FLAG kernel has no %s: %s" % (name, [i.name for i in k.inputs if re.search("adapt|noise", i.name, re.I)]))
    if HALF:                                                 # after the effects, so that all strips get the same dust
        W = half_camera(sc.camera.data)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, VIEW + TAG[len(MODE):] + ".blend"))
    if MODE == "build":
        return
    if "aidn" in WORD:                                       # the other denoiser, to see what each costs in card memory
        q = sc.camera.data.octane.imager; q.denoiser_type = "Octane AI denoiser"
        log("effect denoiser: %s" % q.denoiser_type)
    if "onego" in WORD:                                      # the scene stays on the card for all light groups
        L_ = sc.view_layers[0].octane
        L_.use_pass_info_ao, L_.info_pass_ao_distance, L_.info_pass_alpha_shadows = True, 1.5, True
        got = R.raw_frames(sc, {g: os.path.join(OUT, "%s_%s_%s" % (VIEW, TAG, g)) for g in SOCK}, W, HT, SPP, k, SOCK, sc.frame_current, log=log)
        ao = got[next(iter(SOCK))].get("AmbientOcclusion")
        if ao is not None:
            np.save(os.path.join(OUT, "%s_%s_ao.npy" % (VIEW, TAG)), ao[..., 0])
        else:
            log("FLAG no pass for the corner darkening")
        return
    for g in SOCK:                                           # each light group alone; strength and colour are set in the tone step
        for h, L in SOCK.items():
            for q, v in L:
                q.default_value = v if h == g else 0.0
        L_, ao = sc.view_layers[0].octane, g == next(iter(SOCK))      # corner darkening: one extra pass, with the first light group only
        L_.use_pass_info_ao, L_.info_pass_ao_distance, L_.info_pass_alpha_shadows = ao, 1.5, True
        R.raw(sc, os.path.join(OUT, "%s_%s_%s" % (VIEW, TAG, g)), W, HT, SPP, k, True, log)
        if ao and "AmbientOcclusion" in R.GOT:
            np.save(os.path.join(OUT, "%s_%s_ao.npy" % (VIEW, TAG)), R.GOT["AmbientOcclusion"][..., 0])
        elif ao:
            log("FLAG no pass for the corner darkening: %s" % sorted(R.GOT))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        import traceback
        log("FLAG stopped: " + traceback.format_exc())
    finally:
        os.makedirs(OUT, exist_ok=True)
        open(os.path.join(OUT, "%s_%s.txt" % (VIEW, TAG)), "w", encoding="utf-8").write("\n".join(LOG))
        sys.stdout.flush()
        os._exit(0)                                          # everything is saved; Blender sometimes hangs when it closes after an Octane render
