# -*- coding: utf-8 -*-
"""Bergama: rooms of the buildings with the render library, in Octane.  v2, 28 Dec 2026 (Aras: "Take few interior renders aswell with new asset library")
Run     blender.exe --background --python bergama_octane_house_v2.py -- n6_cafe_lib|n6_library_lib build|test|final        test = 1600 px wide
Then    python bergama_house_tone_v1.py n6_cafe_lib <mode>
Views with "pack" show the real surroundings of the site file (cached/render_outdoor/outdoor_<pack>.npz + .json of bergama_outdoor_pack_v1.py, functions of bergama_octane_outdoor_v1.py beside this script).
Needs   the newest building export as cached/bergama_ue5/ifc/<model>.glb + .rooms.json, the library kit, people_cast.json, hdri, table_set; bergama_octane_house_v1.py beside it (camera, light, sky come from there)
Works when output/bergama_octane/house/<view>_<mode>.txt has no FLAG line.
Furniture stands where the Archicad file has it (chairs, tables, sofas: library models in their size); surfaces: one material per element, table ELEMENT of bergama_library_table_v1.py.
Additions of this script, not in Archicad: people, table things, hanging lamps, pot plants, grass tufts; without a pack also trees and meadow outside."""
import os as _os
_os.environ.setdefault("BGA_LEAN", "1")                  # pictures of the detailed people small enough for a whole room (bergama_octane_library_v1.py)
import os, sys
_D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _D)
_A = (sys.argv[sys.argv.index("--") + 1:] + ["n6_cafe_lib", "test"])[:2] if "--" in sys.argv else ["n6_cafe_lib", "test"]
_K, sys.argv = sys.argv, sys.argv[:1] + ["--", "n6_cafe", _A[1]]
_T = open(os.path.join(_D, "bergama_octane_house_v1.py"), encoding="utf-8").read()
exec(compile(_T[:_T.index("\nPEOPLE = []\ntry:")], "bergama_octane_house_v1.py", "exec"), globals())
sys.argv = _K
import bergama_benches_v1 as BE
import bergama_library_table_v1 as LT
import bergama_octane_library_v1 as LL
import bergama_orbx_v1 as OX

DAY = {"sky": ("kloofendal_calm2_puresky_4k.hdr", 0.0), "sun": (183.0, 13.0), "seen": ("kloofendal_48d_partly_cloudy_puresky", (0.90, 1.05, 1.0), None)}
SUN = (198.0, 20.0)                                         # real position on 25 October about 16:15 (building frame): shadows 2.7 times the height (13 degrees gave 4.3, Aras 28 Dec: "the shadows are so long"), 47 % of the seen floor in the sun (at 33 degrees the roof left only 8 %: flat and dark, "MUCH worser")
NEW = {"n6_cafe_lib": dict(DAY, sun=SUN, model="Guideline_N6_v18", offset=(7, -30), cam=(29.60, 12.40, 5.10, 16.00, 5.50), lens=20, shift=-0.0094, px=(2277, 1070), life="", hall="1.4", near=26.0, fill=1.0, pack="n6_cafe",
       chair="cgx_99_07", shared=True,                      # own places of the plates below, no glasses
       plates=("job_caf_front_w", "job_caf_front_m", "job_caf_mid_w", "job_caf_mid_m"),      # lay(): straight before the guest, the resting hand beside it
       sit=[(19.11, 41.70, "job_caf_front_w"), (19.11, 42.70, "job_caf_front_m"), (16.00, 35.60, "job_caf_mid_w"), (17.20, 35.60, "job_caf_mid_m"), (7.30, 42.70, "job_caf_out_w"), (6.40, 41.80, "job_caf_out_m"), (17.32, 32.17), (17.32, 31.02)],      # each looks at the other of the pair
       walk=[(17.88, 38.44, 258.0, "job_caf_guest"), (18.75, 40.3, 66.0, "job_caf_tray"), (9.6, 38.3, 180.0, "hg_m04")],           # x, y, direction: the waitress brings the tray to the front table and looks at it
       lamps=[(19.6, 42.2), (22.3, 42.2), (16.6, 33.6), (16.6, 35.6), (16.6, 41.6), (16.6, 43.4), (17.0, 31.6), (19.3, 31.6), (20.2, 34.6), (21.8, 34.6)],
       pots=[("cgx_60_12", 15.75, 30.75, 20), ("cgx_60_14", 15.72, 47.1, 200), ("cgx_60_12", 25.3, 30.75, 110)], ceiling="F2C6B2", lighter=("models_99_07_01", "C9A273")),      # ceiling: takes back the green that the garden throws at it; lighter: the walnut chair becomes light oak; the lamps hang there switched off (Aras 28 Dec: "these lamps would be off in a daylight situation")
       "n6_library_lib": dict(DAY, sun=SUN, model="Guideline_N6_v18", offset=(7, -30), cam=(50.30, 10.90, 5.10, 34.00, 14.00), lens=20, shift=0.0094, px=(2277, 1070), life="", hall="4.5", near=26.0, fill=1.0, pack="n6_cafe",
       chair="cgx_99_04", study=True,
       sit=[(38.53, 41.10, "job_caf_front_w"), (38.53, 42.70, "job_caf_front_m"), (36.67, 41.10, "hg_m18"), (31.60, 44.80, "hg_w20"), (32.53, 46.40, "hg_m19"), (28.20, 46.40, "hg_w19"), (39.10, 46.78, "job_researcher_sit")],      # the two detailed ones talk to each other 5 m from the camera, the simple ones sit from 6.6 m on; the last one at a desk with a screen
       dress={"job_caf_front_w|blouse": "gsg_LinenFabric_Sage_Washed_Linen_Fabric", "job_caf_front_m|dress_shirt_male": "gsg_LinenFabric_Indigo_Washed_Linen_Fabric"},      # not the clothes of the cafe picture
       books={"job_caf_front_w": None, "job_caf_front_m": .62},      # size: she holds a cup and has none, his is a small one between his arms
       walk=[(33.6, 43.4, 180.0, "hg_w01")],      # calm step, the pose of the approved walkers
       lamps=[(40.7, 41.9), (38.3, 41.9), (36.9, 41.9), (32.3, 45.6), (30.9, 45.6), (28.9, 45.6), (27.5, 45.6)],
       pots=[("cgx_60_12", 34.3, 47.2, 40)],
       shelf=dict(x=26.265, bays=[(41.83, 42.38), (42.42, 42.97), (43.03, 43.58), (43.62, 44.17)], tops=[3.70, 4.02, 4.33, 4.65, 4.97, 5.28]), desk=4.25)}
VIEW, MODE = _A
V = NEW[VIEW]
SPP = {"test": 64, "check": 64, "final": 900}.get(MODE, 16)
W, HT = V["px"] if MODE == "final" else (1600, round(1600 * V["px"][1] / V["px"][0]))
KIT_DIR = os.path.join(ROOT, "cached", "render_library_kit")
Z0 = 0.0
TABLES = []

# class of the Archicad element, surface name -> element; the first row that fits
RULES2 = [
    (".*", "mirror", "mirror"), (".*", "glass", "glass"),
    ("ROOF", ".*", "in_ceiling"), (".*", "tile - floor", "in_floor"), (".*", "stone - finish", "terrace"),
    ("WALL|CEILING|SLAB|BEAM", "stucco|plaster|brick|insulation|titanium", "in_plaster"), ("STAIR", "concrete", "step"), (".*", "screed|concrete", "concrete"),
    (".*", "wood|timber|laminate", "in_timber"), (".*", "iron|anthracite|black|zinc|dark gray", "dark"), (".*", "steel|chrome|aluminium|metal", "steel"),
    (".*", "porcelain|white|light gray", "white"), (".*", "leather", "leather"), (".*", "textile|sand beige", "fabric"), (".*", "green", "green"), (".*", "blue|jade", "blue"), (".*", "vermilion", "red")]
PLAIN = {"dark": ("2E3032", .45, 0), "steel": ("B9BBBC", .28, 1.0), "white": ("E9E8E4", .25, 0), "leather": ("8A5A38", .5, 0), "fabric": ("C9BDA6", .9, 0), "green": ("3C4733", .7, 0), "blue": ("5C7A86", .7, 0), "red": ("8B2D2D", .6, 0),
         "mirror": ("F4F4F4", .02, 1.0), "set_napkin": ("F2F0EA", .9, 0), "set_salt": ("F4F2EC", .8, 0), "set_pepper": ("3A332C", .8, 0), "metal": ("2E3032", .4, .8)}
SWAP = {"Dining Chair 01": "chair", "Chair 05": "chair", "Metal Garden Chair": "chair", "Office Table": "table", "Round Table 01": "round", "Coffee Table 02": "low", "Designer Sofa 03": "cgx_68_07", "Armchair 04": "cgx_78_15",
        "Bar Stool": "cgx_99_11", "Office Chair 05": "cgx_80_05"}


def surf(role):
    """material of an element"""
    if role not in MATS:
        if role == "river":                                 # far away, seen flat: dark, slightly green, mirrors sky and trees
            m, nt, u = BL["tree"]("river")
            u.inputs["Albedo"].default_value, u.inputs["Roughness"].default_value, u.inputs["Dielectric IOR"].default_value = srgb_lin("4A5648"), .06, 1.333
            MATS[role] = m
        elif role == "glass":
            MATS[role] = pane("glass", (0.95, 0.955, 0.95))
        elif role in PLAIN:
            h, r, m = PLAIN[role]
            MATS[role] = BL["plain"]("in_" + role, srgb_lin(h), r, m)
        elif role == "lawn":
            m, nt, u = BL["tree"]("in_lawn")
            k, c = nt.nodes.new("OctaneMultiplyTexture"), nt.nodes.new("OctaneRGBColor")      # darker than the picture; its light on the ceiling is made neutral below
            c.a_value = (.25, .33, .15)                     # olive green like real grass in September; (.19, .35, .22) was a poison green field (Aras 28 Dec: "not looking realistic")
            nt.links.new(BL["pic"](nt, LT.pictures(KIT_DIR, LIB.kit, LT.ROLES["lawn"][0])["col"], False).outputs["Texture out"], k.inputs["Texture 1"]); nt.links.new(c.outputs[0], k.inputs["Texture 2"])
            green = k.outputs[0]
            try:                                            # the eye sees green grass; the light it throws up at the ceiling is neutral (v2 test of 28 Dec: olive ceiling)
                q, g = nt.nodes.new("OctaneRaySwitch"), nt.nodes.new("OctaneRGBColor")
                g.a_value = (.34, .31, .27)
                rays = [s for s in q.inputs if "ray" in s.name.lower()]
                if not any("diffuse" in s.name.lower() for s in rays):
                    raise RuntimeError("no diffuse ray input: %s" % [s.name for s in q.inputs])
                for s in rays:
                    nt.links.new(g.outputs[0] if "diffuse" in s.name.lower() else k.outputs[0], s)
                green = q.outputs[0]
                log("lawn: ray switch %s" % [s.name for s in rays])
            except Exception as e:
                log("FLAG lawn without ray switch, the ceiling turns green: %s" % e)
            nt.links.new(green, u.inputs["Albedo"])
            u.inputs["Specular"].default_value = 0.05
            MATS[role] = m
        else:
            d = os.path.join(KIT_DIR, "gsg", LT.ORBX[role][0])
            if os.path.isdir(d):
                MATS[role] = OX.orbx_load(d, None, 1, lift=0.0, edit=(V["ceiling"], 1.0) if role == "in_ceiling" and V.get("ceiling") else LT.GOAL.get(role), log=log)
                if not role.startswith("in_") and os.environ.get("BGA_FAR", "1") == "1":      # 0 = the surfaces outside keep their 2k pictures
                    LIB.slim_all(MATS[role].node_tree, os.path.basename(d))
                if role == "in_floor":                      # worn smooth: the relief of the trowel looked like broken plaster in the low sun
                    nt = MATS[role].node_tree
                    for l in [l for l in nt.links if l.to_socket.name in ("Normal", "Bump")]:
                        nt.links.remove(l)
            else:
                log("FLAG material %s missing in the kit" % LT.ORBX[role][0])
                MATS[role] = BL["plain"]("in_" + role, srgb_lin(LT.GOAL[role][0]), .7, 0)
    return MATS[role]


def dress(o, role):
    me = o.data
    me.transform(o.matrix_world); o.matrix_world = Matrix()
    me.materials.clear(); me.materials.append(surf(role))
    me.polygons.foreach_set("material_index", np.zeros(len(me.polygons), np.int32))
    if role in LT.ORBX or role == "lawn":                   # river, houses and plain colours need no picture places
        lay(me, LT.ORBX[role][1] if role in LT.ORBX else 2.2, 0 if role == "in_ceiling" else "piece" if role == "in_timber" else None)


def box_of(me):
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    return co.min(0), co.max(0)


def put(me, x, y, z, deg=0.0, scale=(1, 1, 1), name="in"):
    o = bpy.data.objects.new(name, me)
    o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(deg), 4, "Z") @ Matrix.Diagonal((*scale, 1))
    bpy.context.scene.collection.objects.link(o)
    return o


def building(J):
    import bmesh
    gone, used, split = {}, {}, [0, 0]
    halls = [r["poly"] for r in J["rooms"] if abs(r["z0"] - Z0) < .4]
    for o in C1["load"](os.path.join(IFC, V["model"] + ".glb")):
        cls, _, sf = o.name.partition("__")
        cls, sl = cls.split("@")[0], sf.lower().replace("_", " ")
        lib = cls[5:].replace("-", " ") if cls.startswith("FURN") else ""
        if lib in SWAP:
            gone[lib] = 1
            bpy.data.objects.remove(o)
            continue
        role = next((r for c, s, r in RULES2 if re.match("(%s)$" % c, cls) and re.search(s, sl)), None)
        if role is None:
            log("FLAG no surface for %s" % o.name)
            role = "in_plaster"
        used.setdefault(role, set()).add(cls + " " + sf)
        if role == "in_floor":                              # cut along the walls of the rooms, so that the terrace ends where the glass stands
            me = o.data
            me.transform(o.matrix_world); o.matrix_world = Matrix()
            zz = [v.co.z for v in me.vertices]
            if min(zz) < Z0 + .4 and max(zz) > Z0 - .4:
                b = bmesh.new(); b.from_mesh(me)
                for q in halls:
                    for i in range(len(q)):
                        (ax, ay), (bx, by) = q[i][:2], q[i - 1][:2]
                        if math.hypot(bx - ax, by - ay) > .5:
                            f = [f for f in b.faces if f.normal.z > .5]
                            bmesh.ops.bisect_plane(b, geom=f + list({e for g in f for e in g.edges}) + list({v for g in f for v in g.verts}), plane_co=(ax, ay, 0), plane_no=(by - ay, ax - bx, 0))
                b.to_mesh(me); b.free()
        dress(o, role)
        if role == "in_floor":                              # the same tile outside the rooms is the terrace: a material of its own
            me = o.data
            me.materials.append(surf("terrace"))
            out = [int(abs(p.center.z - Z0) < .4 and not any(inside(p.center[:2], q) for q in halls)) for p in me.polygons]
            me.polygons.foreach_set("material_index", out)
            split[0] += len(out) - sum(out); split[1] += sum(out)
    log("floor faces inside %d, on the terrace %d" % tuple(split))
    log("building %s; replaced by library models: %s" % (V["model"], ", ".join(sorted(gone))))
    for r, q in sorted(used.items()):
        log("  %s <- %s" % (r, "; ".join(sorted(q))[:260]))


def brighter(end, goal):
    """a library wood in another tone: a copy of its colour picture brought to the mean colour goal, grain stays"""
    n = 0
    for m in bpy.data.materials:
        for q in (m.node_tree.nodes if m.name.split(".")[0].endswith(end) and m.node_tree else ()):
            if q.bl_idname == "OctaneRGBImage" and q.image and q.inputs["Legacy gamma"].default_value > 1.5:
                a = q.image
                w, h = a.size
                p = np.empty(w * h * 4, np.float32); a.pixels.foreach_get(p)
                p = p.reshape(-1, 4)
                r = np.where(p[:, :3] < .04045, p[:, :3] / 12.92, ((p[:, :3] + .055) / 1.055) ** 2.4)
                y = r @ np.array([.21, .72, .07], np.float32)
                y = 1 + .35 * (np.clip(y / y.mean(), .3, 2.2) - 1)      # a third of the walnut's grain: light oak is calm
                r = y[:, None] * np.array(srgb_lin(goal)[:3], np.float32)
                p[:, :3] = np.clip(np.where(r < .0031308, r * 12.92, 1.055 * np.maximum(r, 1e-6) ** (1 / 2.4) - .055), 0, 1)
                b = bpy.data.images.new("lighter_" + end, w, h)
                b.pixels.foreach_set(p.ravel())
                b.filepath_raw, b.file_format = os.path.join(OUT, "lighter_%s.png" % end), "PNG"
                b.save(); q.image = bpy.data.images.load(b.filepath_raw); n += 1
    log("%slighter colour picture for %s: %d" % ("" if n else "FLAG ", end, n))


def furniture(J, eye):
    """-> tables [(x, y, top, longest side, turn)], chairs {place: (turn, seat height)}"""
    tables, chairs, n, seats = [], {}, {}, {}
    for f in J["furniture"]:
        (x, y), z, s = f["at"], f["z"], f["size"]
        kind = SWAP.get(f["lib"])
        if not kind or abs(z - Z0) > .3 or math.hypot(x - eye[0], y - eye[1]) > 34:
            continue
        key = {"chair": V["chair"], "round": "cgx_68_24", "low": "cgx_68_24", "table": "cgx_99_08" if s[0] < 1.0 else "cgx_99_14"}.get(kind, kind)
        me = LIB.load(key)
        if not me:
            continue
        lo, hi = box_of(me)
        d = hi - lo
        if kind in ("table", "round", "low"):               # stretched to the size in the file
            q = 90 if (d[0] < d[1] * .98) != (s[0] < s[1] * .98) else 0
            a = (s[1], s[0]) if q else (s[0], s[1])
            put(me, x, y, z, f["turn"] + q, (a[0] / d[0], a[1] / d[1], s[2] / d[2]), key)
            if kind == "round":
                ROUND_TOPS.add((x, y))
            if kind != "low":
                tables.append((x, y, z + s[2], max(s[:2]), f["turn"] + (90 if s[1] > s[0] else 0), min(s[:2])))
        else:
            put(me, x, y, z, f["turn"] - 180, name=key)      # a chair looks to turn - 90, the kit models look to +y
            if kind in ("chair", "cgx_80_05"):
                if key not in seats:
                    seats[key] = BE.seat(me)[0] or .45
                chairs[(round(x, 2), round(y, 2))] = (f["turn"], seats[key], z)
        n[key] = n.get(key, 0) + 1
    log("furniture from the library: %s; seat of the chairs %s" % (n, {k: round(v, 2) for k, v in seats.items()}))
    if V.get("lighter"):
        brighter(*V["lighter"])
    for k, x, y, t in V["pots"]:
        me = LIB.load(k)
        if me:
            put(me, x, y, Z0, t, name=k)
    return tables, chairs


def guests(chairs):
    """people of the cast on chosen chairs and walking -> places of the seated ones"""
    f = os.path.join(KIT_DIR, "people_cast.json")
    cast = json.load(open(f, encoding="utf-8"))
    cast = cast["people"] if isinstance(cast, dict) else cast
    used, out = {}, []

    def one(role, want, x, y, z, face, table=False, key=None):
        L = [c for c in cast if c["key"] == key] if key else [c for c in cast if c["role"] == role and c.get("job") in (None, "student") and c.get("act") != "wade"]
        if not L:
            log("FLAG no person for " + role)
            return
        c = min(L, key=lambda c: (used.get(c["key"], 0), role == "sit" and bool(c.get("table")) != table, c["sex"][0].upper() != want, c["key"]))
        used[c["key"]] = used.get(c["key"], 0) + 1
        me = LIB.load(c["key"])
        if me:
            b, f_ = V.get("back", {}).get(c["key"], 0) if role == "sit" else 0, math.radians(face)      # some sit a little further back on the seat
            put(me, x - b * math.cos(f_), y - b * math.sin(f_), z, face - 90, name="person_" + c["key"])
            if role == "sit":
                SIT_AT[(x, y)] = (c["key"], face, z)
    for i, (x, y, *key) in enumerate(V["sit"]):
        k = min(chairs, key=lambda q: math.hypot(q[0] - x, q[1] - y), default=None)
        if k is None or math.hypot(k[0] - x, k[1] - y) > .1:
            log("FLAG no chair at %.2f, %.2f" % (x, y))
            continue
        turn, h, z = chairs[k]
        low = .525 if key and key[0].startswith("job_caf_") else next((c["seat_height"] + .01 for c in cast if c["key"] == key[0]), None) if key and key[0].startswith("job_table_") else next((-c["lowest"] for c in cast if key and c["key"] == key[0]), None)      # .525: seat for which the hands of the cafe people meet a table of .75 m
        if (V.get("study") or V.get("fit") and key and next((c.get("table") for c in cast if c["key"] == key[0]), None) is True) and low and not key[0].startswith(("job_caf_", "job_table_")):
            me = LIB.load(key[0])
            P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", P)
            P, up, deg = flat_hands(P.reshape(-1, 3), Z0 + .75 - z - low)
            me.vertices.foreach_set("co", P.astype(np.float32).ravel()); me.update()
            low += up
            q = P[(P[:, 1] > .22) & (P[:, 2] > Z0 + .75 - z - low - .050) & (P[:, 2] < Z0 + .75 - z - low + .14)]
            g = 1000 * float(q[:, 2].min() - (Z0 + .75 - z - low)) if len(q) else 99
            log("%shands of %s: bent up %.0f degrees, person raised %.0f mm, lowest point %.1f mm over the table" % ("" if -.5 <= g <= 5 else "FLAG ", key[0], deg, 1000 * up, g))
        if (V.get("study") or V.get("fit")) and low:         # the chair is fitted to the legs: soles on the floor, no gap over the seat
            q = [o for o in bpy.context.scene.objects if o.name.startswith((V["chair"], "cgx_80_05")) and math.hypot(o.matrix_world.translation.x - k[0], o.matrix_world.translation.y - k[1]) < .02 and abs(o.matrix_world.translation.z - z) < .1]
            log("%schair of %s: seat %.3f to %.3f m, height x %.2f" % ("" if len(q) == 1 and .92 < low / h < 1.10 else "FLAG %d chairs, " % len(q), key[0], h, low, low / h))
            for o in q:
                o.matrix_world = o.matrix_world @ Matrix.Diagonal((1, 1, low / h, 1))
            h = low
        one("sit", "FM"[i % 2], x, y, z + h, turn - 90, True, key=key[0] if key else None)
        out.append((x, y))
        V.setdefault("turned", {})[(x, y)] = turn - 90
    for i, (x, y, a, *key) in enumerate(V["walk"]):
        one("walk", "MF"[i % 2], x, y, Z0, a, key=key[0] if key else None)
    log("people: %d seated, %d walking, %d of them twice" % (len(out), len(V["walk"]), sum(q - 1 for q in used.values())))
    return out


def flat_hands(P, top):
    """P: points of a sitter (y forward, z from the hip), top: height of the table over the hip -> (points, metres to raise the person, degrees).  The library's poses let the fingertips hang 4 to 7 cm into the table: the hands bend up at the wrist until the lowest point is 2 mm above it"""
    P = P.copy()
    arm = (P[:, 1] > .20) & (P[:, 2] > top - .078) & (P[:, 2] < top + .14) & (abs(P[:, 0]) < .30)
    if not arm.any():
        return P, 0.0, 0.0
    y0 = float(P[arm, 1].max()) - .150                      # wrist
    fore = arm & (P[:, 1] < y0 + .01) & (P[:, 2] > top - .030) & (abs(P[:, 0]) > .08)      # not the thighs, not the belly
    up = float(np.clip(top + .002 - P[fore, 2].min(), 0, .02)) if fore.any() else 0.0
    top -= up                                               # the person goes up by this
    hand = np.flatnonzero(arm & (P[:, 1] >= y0))
    d = P[hand, 1:] - (y0, top + .050)
    w = np.clip(d[:, 0] / .05, 0, 1); w = w * w * (3 - 2 * w)
    for deg in np.arange(0, 45, .5):
        a = np.radians(deg) * w
        y, z = d[:, 0] * np.cos(a) - d[:, 1] * np.sin(a), d[:, 0] * np.sin(a) + d[:, 1] * np.cos(a)
        if (z + .050).min() >= .002:
            break
    P[hand, 1], P[hand, 2] = y0 + y, top + .050 + z
    return P, up, float(deg)
SIT_AT, ROUND_TOPS, SIT_POINTS = {}, set(), {}                         # place of a sitter -> (person, direction faced, height of the hip); round tables; points of a person


def table_place(gx, gy, half, wide, high, disc, book=False):
    """a plate or book on the centre line of the sitter at gx, gy -> (x, y, table top, degrees) or None.  Near rim 6.5 cm inside the table edge (Aras 28 Dec: "plates needs to be in front of the people"); hands beside it are checked on the person's own points"""
    key, face, hip = SIT_AT[(gx, gy)]
    f = math.radians(face)
    c, s = math.cos(f), math.sin(f)
    T_ = min((q for q in TABLES if abs(q[2] - hip) < .6), key=lambda q: math.hypot(q[0] - gx - .5 * c, q[1] - gy - .5 * s))
    tx, ty, top, L, turn, W_ = T_
    t = math.radians(turn)
    on = lambda a: (lambda u, w: math.hypot(u / L, w / W_) < .5 if (tx, ty) in ROUND_TOPS else abs(u) < L / 2 and abs(w) < W_ / 2)(
        (gx + a * c - tx) * math.cos(t) + (gy + a * s - ty) * math.sin(t), -(gx + a * c - tx) * math.sin(t) + (gy + a * s - ty) * math.cos(t))
    edge = next((k * .002 for k in range(400) if on(k * .002)), None)
    if edge is None:
        log("FLAG %s: the table does not lie before this person" % key)
        return None
    if key not in SIT_POINTS:
        me = LIB.load(key)
        SIT_POINTS[key] = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", SIT_POINTS[key])
    P = SIT_POINTS[key].reshape(-1, 3)                            # x to the person's right, y forward, z from the hip
    P = P[(P[:, 1] > edge - .02) & (P[:, 2] > top - hip - .004)]
    low = P[P[:, 2] < top - hip + high + .010]
    def gap(a):
        if not len(low):
            return 9.0
        return float((np.hypot(low[:, 0], low[:, 1] - a) - half if disc else np.maximum(abs(low[:, 0]) - wide, abs(low[:, 1] - a) - half)).min())
    a = edge + V.get("rim", {}).get(key, .065) + half
    while book and gap(a) < .010 and a < edge + .60:        # hands folded in the middle: the book lies just beyond the fingertips
        a += .005
    over = P[(np.hypot(P[:, 0], P[:, 1] - a) < half) & (P[:, 2] >= top - hip + high + .010)]
    far, g = all(on(a + half * q) for q in (-1, 1)), gap(a)
    log("%s%s of %s: side offset 0.0 cm, near rim %.1f cm inside the table edge, gap to hand and arm %s, %s above it" % ("" if far and g >= .010 else "FLAG ", "book" if book else "plate", key, 100 * (a - half - edge),
        "none near" if g > 1 else "%.1f cm" % (100 * g), "nothing" if not len(over) else "lowest thing %.0f cm" % (100 * (over[:, 2].min() + hip - top))))
    r = V.get("aside", {}).get(key, 0)                      # a hand rests beside the plate: the plate lies a little to the right
    return gx + a * c + r * s, gy + a * s - r * c, top, face


FOOD = ("cgx_58_20", "cgx_29_15", "cgx_56_39", "cgx_56_04")


def things(tables, sat):
    """food only where someone sits; napkin holder, salt, pepper on every table (Aras 26 Dec: "dont forget napkin holder pepper, salt and etc on all tables")"""
    M = {o.name.split(".")[0]: o for o in C1["load"](os.path.join(UEC, "table_set", "table_set.glb"))}
    col, r, laid, basket = bpy.context.scene.collection, random.Random(23), 0, []

    def bit(mesh, role, x, y, z, turn=0.0):
        q = bpy.data.objects.new("set_" + mesh, KIT_MESH(M, mesh, role))
        q.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ M[mesh].matrix_world
        col.objects.link(q)
    for x, y, top, L, turn, wide in tables:
        t = math.radians(turn)
        at = lambda a, b: (x + a * math.cos(t) - b * math.sin(t), y + a * math.sin(t) + b * math.cos(t))
        near = [q for q in sat if math.hypot(q[0] - x, q[1] - y) < max(.95, L / 2 + .2) and abs((q[0] - x) * -math.sin(t) + (q[1] - y) * math.cos(t)) < wide / 2 + .5]
        if near and V.get("shared") and (not V.get("plates") or V.get("bread")):      # rolls for both, out of reach of arms and cups
            mx, my = sum(q[0] for q in near) / len(near) - x, sum(q[1] for q in near) / len(near) - y
            d = math.hypot(mx, my)
            ux, uy = (-mx / d, -my / d) if d > .1 else (-math.sin(t), math.cos(t))
            me = LIB.load("cgx_71_12")
            if me:
                lo, hi = box_of(me)
                k = min(1.0, .24 / max(hi[0] - lo[0], hi[1] - lo[1]))
                basket.append((x + ux * .24, y + uy * .24))
                put(me, x + ux * .24, y + uy * .24, top - lo[2] * k, turn, (k, k, k), "bread"); laid += 1
        for i, (px, py) in enumerate([] if V.get("shared") else near):
            u, w = (px - x) * math.cos(t) + (py - y) * math.sin(t), -(px - x) * math.sin(t) + (py - y) * math.cos(t)
            d = math.hypot(u, w)
            if L - wide > .3:                                # long table: the plate lies straight before the guest
                fx, fw = max(-L / 2 + .25, min(L / 2 - .25, u)), math.copysign(wide / 2 - .17, w)
            else:
                k = wide / 2 - .19
                fx, fw = u / d * k, w / d * k
            me = LIB.load(FOOD[laid % len(FOOD)])
            if me:
                lo, hi = box_of(me)
                k = min(1.0, .30 / max(hi[0] - lo[0], hi[1] - lo[1])) if FOOD[laid % len(FOOD)] != "cgx_29_15" else min(1.0, .42 / max(hi[0] - lo[0], hi[1] - lo[1]))
                face = math.degrees(math.atan2(y - py, x - px))
                put(me, *at(fx, fw), top - lo[2] * k, face - 90, (k, k, k), "food")
            side = .20 if i % 2 else -.20
            nx, nw = (-w / d, u / d)
            bit("tumbler", "glass", *at(fx * .93 + nx * side, fw * .93 + nw * side), top)
            laid += 1
        a = turn + r.uniform(-12, 12)
        c = (0, 0)
        bit("napkin_holder", "steel", *at(c[0], .045), top, a)
        for i in range(r.randint(9, 13)):
            bit("napkin", "set_napkin", *at(c[0] + r.uniform(-.002, .002), .045 + (i - 5.5) * .0034), top + .004 + r.uniform(0, .003), a)
        for m, lx in (("set_salt", -.040), ("set_pepper", .012)):
            p = at(c[0] + lx, -.045)
            bit("shaker_glass", "glass", *p, top); bit("shaker_fill", m, *p, top); bit("shaker_cap", "steel", *p, top)
        if near and L > 1.2 and not V.get("shared"):
            me = LIB.load("cgx_71_12")
            if me:
                lo, hi = box_of(me)
                k = min(1.0, .26 / max(hi[0] - lo[0], hi[1] - lo[1]))
                put(me, *at(.27, 0), top - lo[2] * k, a, (k, k, k), "bread")
    for i, (gx, gy, key) in enumerate(q for q in V["sit"] if len(q) == 3 and q[2] in V.get("plates", {})):
        dish = V.get("food", ("cgx_58_20", "cgx_56_39"))
        me = LIB.load(dish[i % len(dish)])
        if me:
            lo, hi = box_of(me)
            k = min(1.0, V.get("plate_of", {}).get(key, V.get("plate", .21)) / max(hi[0] - lo[0], hi[1] - lo[1]))
            at_ = table_place(gx, gy, k * max(hi[0] - lo[0], hi[1] - lo[1]) / 2, 0, k * (hi[2] - lo[2]), True) if (gx, gy) in SIT_AT else None
            if at_:
                put(me, at_[0], at_[1], at_[2] - lo[2] * k, at_[3] - 90, (k, k, k), "food"); laid += 1
                if V.get("glasses"):                        # behind the plate, on the side away from the bread
                    f_ = math.radians(at_[3])
                    P_ = [(at_[0] + .17 * math.cos(f_) - q * math.sin(f_), at_[1] + .17 * math.sin(f_) + q * math.cos(f_)) for q in (-.10, .10)]
                    bit("tumbler", "glass", *max(P_, key=lambda q: min([math.hypot(q[0] - b[0], q[1] - b[1]) for b in basket] + [9])), at_[2])
    for o in M.values():
        bpy.data.objects.remove(o)
    log("tables: %d with napkins, salt, pepper; %d guests with food and a glass" % (len(tables), laid))


def study(J, chairs, sat):
    """library: books on the shelf, a screen on every desk, an open book before every reader at a table; no food here"""
    n, S = [0, 0, 0], V["shelf"]
    rnd = random.Random(7)
    for a, b in S["bays"]:
        for z in S["tops"]:
            me = LIB.load(rnd.choice(("cgx_43_01", "cgx_43_16")))
            if me:
                lo, hi = box_of(me)
                L = (b - a) * rnd.choice((.96, .96, .80, .62))      # some rows are not full
                put(me, S["x"], a + .01 + L / 2, z - lo[2], 90, (L / (hi[0] - lo[0]), 1, 1), "books")      # spines look to +x
                n[0] += 1
    scr = LIB.load("cgx_59_12")
    if scr:
        for i, m in enumerate(scr.materials):               # the cover before the display came in black
            if m and "59_12_05" in m.name:
                scr.materials[i] = surf("glass")
    book = LIB.load("cgx_43_25")
    for f in J["furniture"]:
        (x, y), t = f["at"], math.radians(f["turn"] - 90)
        if SWAP.get(f["lib"]) != "cgx_80_05" or abs(f["z"] - Z0) > .3 or not inside((x, y), next(r["poly"] for r in J["rooms"] if r["name"] == V["hall"])) or not scr:
            continue
        put(scr, x + .66 * math.cos(t), y + .66 * math.sin(t), V["desk"] - box_of(scr)[0][2], f["turn"] - 180, name="screen")      # display looks back to the chair
        n[1] += 1
    for x, y in sat:
        who = SIT_AT.get((x, y), ("", 0, 0))[0]
        size = V.get("books", {}).get(who, 1.0)
        desk = any(SWAP.get(f["lib"]) == "cgx_80_05" and math.hypot(f["at"][0] - x, f["at"][1] - y) < .1 and abs(f["z"] - Z0) < .3 for f in J["furniture"])
        if desk or not size or not book or not who:         # a desk has its screen, straight before the chair
            log("%s: %s" % (who or "nobody", "screen on the centre line, 0.0 cm aside" if desk else "no book"))
            continue
        lo, hi = box_of(book)
        at_ = table_place(x, y, size * (hi[1] - lo[1]) / 2, size * (hi[0] - lo[0]) / 2, size * (hi[2] - lo[2]), False, True)
        if at_:
            put(book, at_[0], at_[1], at_[2] - lo[2] * size, at_[3] - 90 + rnd.uniform(-3, 3), (size,) * 3, "open_book")
            n[2] += 1
    log("library: %d book rows, %d screens, %d open books" % tuple(n))
    if not n[0] or not n[1] or not n[2]:
        log("FLAG library: something is missing")


def hanging():
    """lamps above the tables, 1.35 m over the table top, with a cable up to the ceiling"""
    me, sc, n = LIB.load("cgx_35_49"), bpy.context.scene, 0
    if not me:
        return
    lo, hi = box_of(me)
    import bmesh
    b = bmesh.new(); b.from_mesh(me)                        # only the wooden shade stays: ceiling plate, cable and the bulb holder, which looked like a hook, go
    wood = {i for i, m in enumerate(me.materials) if re.search(r"_0[12]$", m.name.split(".")[0])} if any(re.search(r"35_49_0[12]", m.name) for m in me.materials) else set(range(len(me.materials)))
    if len(wood) == len(me.materials):
        log("FLAG lamp: parts not told apart, materials %s" % [m.name for m in me.materials])
    bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index not in wood or min(v.co.z for v in f.verts) > hi[2] - .03], context="FACES")
    top = max((v.co.z for f in b.faces for v in f.verts), default=hi[2])
    b.to_mesh(me); b.free()
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    for x, y in V["lamps"]:
        z = Z0 + .75 + 1.35
        ok, p, *_ = sc.ray_cast(dg, Vector((x, y, z + .3)), Vector((0, 0, 1)), distance=12)
        if not ok:
            log("FLAG no ceiling above the lamp at %.1f, %.1f" % (x, y))
            continue
        put(me, x, y, z - lo[2], 0, name="lamp")
        end = z + float(top - lo[2]) - .01
        if p.z > end:
            bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=.003, depth=p.z - end, location=(x, y, (p.z + end) / 2))
            bpy.context.object.data.materials.append(surf("dark"))
        if V.get("lamps_on"):
            lamp("lamps", (x, y, z + .10), 700.0, .03)          # inside the shade: below it the panes mirrored a white ball
        n += 1
    log("hanging lamps: %d" % n)


def outside(J, eye):
    """N6 has no site file: level meadow, trees and shrubs of the library (additions)"""
    bpy.ops.mesh.primitive_plane_add(size=900, location=(eye[0], eye[1], J["ground_z"] - .05))
    bpy.context.object.name = "SITE-ADDED__Grass"
    dress(bpy.context.object, "lawn")
    rnd, P, col, n = random.Random(11), BL["PUT"], bpy.data.collections.new("plants"), {}
    bpy.context.scene.collection.children.link(col)
    T = [(me, box_of(me)) for k in ("willow", "ash", "plane") for me in (LIB.load(q) for q in LT.TREES[k]) if me]
    S = [(me, box_of(me)) for me in (LIB.load(q) for q in LT.PLANTS["shrub"]) if me]
    G_ = [(me, box_of(me)) for me in (LIB.load(q) for q in LT.PLANTS["mid"] + LT.PLANTS["tall"]) if me]
    if not (T and S and G_):
        log("FLAG plants of the library missing")
        return

    def place(L, x, y, h, by_height=False):
        me, (lo, hi) = min(L, key=lambda q: abs(math.log((q[1][1][2] - q[1][0][2]) / h)) + .5 * rnd.random()) if by_height else rnd.choice(L)
        k = h / float(hi[2] - lo[2])
        P.setdefault(me.name, []).append(Matrix.Translation((x, y, J["ground_z"] - .06 - float(lo[2]) * k)) @ Matrix.Rotation(rnd.uniform(0, 6.283), 4, "Z") @ Matrix.Scale(k, 4))
    for q in own_places(J, eye):
        tree = q["lib"] == "Tree own"
        place(T if tree else S, *q["at"], q["size"][2], tree)
        n[q["lib"]] = n.get(q["lib"], 0) + 1
    x, y, _z, tx, ty = V["cam"]
    a0, (x0, y0), (x1, y1) = math.atan2(ty - y, tx - x), J["lo"][:2], J["hi"][:2]
    for _ in range(34000):                                   # meadow before the terrace
        d, a = 12 + 58 * rnd.random() ** 1.1, a0 + rnd.uniform(-.95, .95)
        px, py = eye[0] + d * math.cos(a), eye[1] + d * math.sin(a)
        if x0 - .3 < px < x1 + .3 and y0 - .3 < py < y1 + .3:
            continue
        place(G_, px, py, rnd.uniform(.25, .6))
        n["grass"] = n.get("grass", 0) + 1
    for nm, L in P.items():
        BL["spread"](col, bpy.data.meshes[nm], L)
    BL["check_places"]()
    log("outside: %s" % n)


def real_surroundings(J, eye):
    """ground, river, trees, plants and old town at their places in the site file"""
    around()
    lo = min(v.co.z for v in bpy.data.objects["SITE_far_ground"].data.vertices)
    bpy.ops.mesh.primitive_plane_add(size=9000, location=(eye[0], eye[1], lo - .5))      # the land behind the model, pale by distance, so that no sky shows below the horizon
    bpy.context.object.name = "SITE-ADDED__far"
    bpy.context.object.data.materials.append(BL["plain"]("far_land", srgb_lin("8E9A8C"), .95, 0))
    bpy.context.view_layer.update()
    green(eye)


EFFECTS = {"noise": 1, "floor": 1, "thin": 1, "air": 1, "specks": 1, "blur": 1, "mask": 1}      # Aras 29 Dec: "Apply these to all renders"; a view switches one off with effects={"air": 0}


def effects(J, sc):
    """values of the effects of bergama_octane_effects_v1.py for a room; all of them choices, not measurements"""
    import bergama_octane_effects_v1 as FX
    on = dict(EFFECTS, **V.get("effects", {}))
    room = next(r for r in J["rooms"] if r["name"] == V["hall"])
    poly, z = [tuple(p[:2]) for p in room["poly"]], (room["z0"], room["z1"])
    name = lambda *R: "^(%s)$" % "|".join(re.escape(MATS[r].name) for r in R if r in MATS)
    day, D = bool(V.get("sun")), None
    if day:
        a, el = (math.radians(q) for q in V["sun"])
        D = (math.sin(a) * math.cos(el), math.cos(a) * math.cos(el), math.sin(el))
    sc.render.resolution_x, sc.render.resolution_y = W, HT
    step = [q for q in V["walk"] if len(q) > 3 and (q[3].startswith("hg_") or q[3] == "job_caf_guest")]      # who really walks: not the waitress at the table, not people who stand and talk
    move = [(o, (math.cos(math.radians(q[2])), math.sin(math.radians(q[2])), 0), 1.2) for q in step for o in sc.objects if o.name.startswith("person_") and math.hypot(o.location.x - q[0], o.location.y - q[1]) < .01]
    E = {"floor": dict(names=name("in_floor"), rough=.26, relief=.20),
         "noise": [dict(names=name("in_floor", "in_plaster", "in_ceiling"), size=2.0, colour=.04, rough=.06), dict(names=name("dark", "white", "fabric", "leather"), size=.6, rough=.05)],
         "thin": dict(leaves=r"cgx_60|Leaf|leaf|bq_|tree", shades="35_49_0[12]" if V.get("lamps_on") else None, light=.35),
         "specks": dict(number=300, size=(.0005, .0015), distance=(1.5, 9.0), poly=poly, z=z, **(dict(sun=D) if day else dict(lamps=[(x, y, Z0 + 2.1) for x, y in V["lamps"]], near=1.3))),
         "blur": dict(objects=move, shutter=1 / 60) if move else None,
         "mask": dict(path=os.path.join(OUT, "%s_%s_mask.npy" % (VIEW, MODE)), keep=r"^(person_|set_|food|bread|open_book|books|cgx_60|places_|p_)", tone=r"in_|orbx|cgx_(35|68|78|80|99)|lighter|wood|oak"),
         "air": dict(mode="room", per_m=.02, radius=60.0, poly=poly, z=z, light="sun" if day else "lamps") if day or "lamps" in SOCK else None}
    return FX.apply(sc, {k: v for k, v in E.items() if on.get(k)}, log)


def main():
    global Z0, BL, LIB
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.read_homefile(use_empty=True)
    import addon_utils
    if not addon_utils.check("octane")[1]:
        addon_utils.enable("octane")
    BL = borrow("bergama_octane_blocks_v5.py", "\ntry:\n", ("i1_lawn_seats", "build"))
    LIB = LL.Lib(KIT_DIR, BL["tree"], BL["pic"], BL["plain"], log)
    BL["LIB"] = LIB
    for q, f in V.get("dress", {}).items():                 # other clothes in this view only; the kit's table stays
        r = LIB.kit.get(q.split("|")[0], {}).get("materials", {}).get(q)
        if r is None or not os.path.isdir(os.path.join(KIT_DIR, "gsg", f)):
            log("FLAG dress %s: %s" % (q, "no such garment" if r is None else "no fabric " + f))
            continue
        r["fabric"] = f
        log("dress %s: %s" % (q, f))
    sc = bpy.context.scene
    k, eye = camera(sc)
    J = json.load(open(os.path.join(IFC, V["model"] + ".rooms.json"), encoding="utf-8"))
    Z0 = next(r["z0"] for r in J["rooms"] if r["name"] == V["hall"])
    if V.get("pack"):                                       # the outdoor script's functions, with the outside materials it adds
        q = open(os.path.join(_D, "bergama_octane_outdoor_v1.py"), encoding="utf-8").read()
        exec(compile(q[q.index("\nPACK = "):q.index("\ndef crowd")], "bergama_octane_outdoor_v1.py", "exec"), globals())
    building(J)
    real_surroundings(J, eye) if V.get("pack") else outside(J, eye)
    tables, chairs = furniture(J, eye)
    TABLES[:] = tables
    if V.get("study"):
        study(J, chairs, guests(chairs))
    else:
        things(tables, guests(chairs))
    hanging()
    lights(J, eye)
    log("scene: %d objects, %.2f million faces" % (len(sc.objects), sum(len(o.data.polygons) for o in sc.objects if o.type == "MESH") / 1e6))
    for L in SOCK.values():
        for q, v in L:
            q.default_value = v
    fx = effects(J, sc)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, VIEW + ".blend"))
    if MODE == "build":
        return
    for g in [q for q in SOCK if q != "rooms"]:             # each lamp group alone; strength and colour are set in the tone step
        for h, L in SOCK.items():
            for q, v in L:
                q.default_value = v if h == g else 0.0
        R.raw(sc, os.path.join(OUT, "%s_%s_%s" % (VIEW, MODE, g)), W, HT, SPP, k, True, log)
    if fx.E.get("air"):                                     # the light in the air, last: its strength is set in the tone step
        for h, L in SOCK.items():
            for q, v in L:
                q.default_value = v if h == fx.E["air"]["light"] else 0.0
        fx.air_group(lambda: R.raw(sc, os.path.join(OUT, "%s_%s_air" % (VIEW, MODE)), W, HT, 2 * SPP, k, True, log))


try:
    main()
except Exception:
    import traceback
    log("FLAG stopped: " + traceback.format_exc())
finally:
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "%s_%s.txt" % (VIEW, MODE)), "w", encoding="utf-8").write("\n".join(LOG))
