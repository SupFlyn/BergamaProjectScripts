# -*- coding: utf-8 -*-
"""Bergama Group 6: UE5 pictures of the river bed with stone ramps (diagram river_ramps_explained).   v1, 25 Dec 2026
Executed inside a job after bergama_ue5_render_v1_96.py and bergama_ue5_real_trees_v3.py, into the same globals. Uses their light, sky, materials, trees, figures and render queue; own levels RiverBed_<scene>.
Reads   cached/river_bed_ue5/<scene>.glb + .json, stones.glb, bare.glb   (from GitHub kit/Data/river_bed_ue5, made by bergama_river_ramps_export_v1.py, project files, river_bed_2026-12-25)
Writes  output/bergama_ue5/nil/<job>/<scene>_<view>.png
Scenes: summer (views hero, close), winter, flood (hero), up_ramps, up_pools, up_sills, up_flow (up). Metres, y = downstream, water above the first ramp = 0.
Works when the log ends with "done (ok)" and 0 FLAG lines."""
RB_DIR = os.path.join(ROOT, "cached", "river_bed_ue5")
RB_TURN = {"hero": -94.0, "close": -94.0, "up": 80.0}            # turn of the scene against the survey, so that the sun of the look stands beside the camera (drawing choice)
RB_EV = {"summer": 0.0, "winter": 0.0, "flood": 0.35}            # exposure against the look, higher = darker
LOOKS["rb_summer"] = dict(LOOKS["soft"], haze=0.0)
LOOKS["rb_winter"] = dict(LOOKS["soft"], haze=0.0, sun_share=0.15, wb=5900.0)
LOOKS["rb_flood"] = dict(LOOKS["soft"], haze=0.0, sun_share=0.05, wb=6000.0)
for k_ in ("rb_summer", "rb_winter", "rb_flood"):
    BACK[k_] = BACK["soft"]
# surface name of the scene -> material row (scan rows of the stream edge blocks where they fit)
MAT.update({
    "rb_bed": ("concrete_floor_worn_001", "BFBBB3", 0.72, 3.4, 0.95, 0.8, 0, 0.0), "rb_step": ("concrete_floor_worn_001", "E4DDCF", 0.75, 3.0, 1.0, 0.8, 0, 0.0),
    "rb_face": ("concrete_floor_worn_001", "C9C3BC", 0.75, 3.0, 1.0, 0.8, 0, 0.0), "rb_pave": ("concrete_floor_worn_001", "FBF0DA", 0.95, 3.0, 1.0, 0.7, 0, 0.0),
    "rb_soil": ("rock_ground_02", "5E4836", 0.80, 1.4, 1.0, 1.0, 0, 0.0),
    "rb_rock0": ("rock_boulder_dry", "B3B0A8", 0.45, 2.6, 1.0, 1.0, 0, 0.0), "rb_rock1": ("rock_boulder_dry", "BBB09F", 0.45, 2.6, 1.0, 1.0, 0, 0.0), "rb_rock2": ("rock_boulder_dry", "94938E", 0.45, 2.6, 1.0, 1.0, 0, 0.0)})
CONTRAST.update(rb_bed=0.75, rb_step=0.5, rb_face=0.4, rb_pave=0.30, rb_soil=0.6)
JOINT.update(rb_step=(120.0, 90.0), rb_pave=(90.0, 45.0))
FLAT = {"earth1": "C3B5A0", "earth2": "CDC0AC", "earth3": "D6CAB8", "gravelflat": "A49C8E", "membrane": "1A1918", "concretecut": "8B8A86", "pocketcut": "5A4636", "steel": "565A5E", "hill": "9AA79A", "bk": "6E6254"}      # calm cut, colours of the water diagram (Aras 25 Dec: "the underground is too overrealistic")
ROW = {"concrete": "rb_bed", "stonestep": "rb_step", "stepface": "rb_face", "pave": "rb_pave", "lawn": "lawn", "pocketsoil": "rb_soil", "rock": "rb_rock0"}
# body colour, light seen through, light on the ripples, share of the body colour, wave, ripple
RB_WATER = {"w": ("6C8B95", "DCE8E8", "C5D6D8", 0.30, 0.5, 0.15), "run": ("7F9AA2", "DCE8E8", "F2F6F6", 0.35, 2.6, 0.9), "deep": ("4A6875", "A9C0C6", "A2B6B5", 0.85, 1.6, 0.35), "deep_flood": ("7D7058", "B5A88E", "A3967C", 0.93, 2.6, 0.45)}
RB_SIDE = {"summer": "7F9DA6", "winter": "5F7F8A", "flood": "8A7C62"}
RB_GRASS = {"pocket": (0.95, 1.10, 0.70), "bank": (0.95, 1.05, 0.72), "lawn": (0.92, 1.05, 0.70), "straw": (2.0, 1.55, 0.95), "wintergreen": (0.85, 0.92, 0.70)}


def rb_import(name, scene=False):
    """static meshes of one file; scene=True puts them into the level under their node names"""
    src = os.path.join(RB_DIR, name + ".glb")
    dst = "%s/RiverBed/%s_%d" % (GP, name, int(os.path.getmtime(src)))
    pa = unreal.ImportAssetParameters()
    sp(pa, is_automated=True)
    im = unreal.InterchangeManager.get_interchange_manager_scripted()
    if scene:
        old = set(a.get_path_name() for a in actors())
        if im.import_scene(dst + "_s%d" % int(time.time()), unreal.InterchangeManager.create_source_data(src), pa) is False:
            raise RuntimeError(u"import of %s failed" % src)
        return [a for a in actors() if a.get_path_name() not in old]
    get = lambda: sorted((m for m in (EAL.load_asset(p) for p in (EAL.list_assets(dst, recursive=True) if EAL.does_directory_exist(dst) else [])) if isinstance(m, unreal.StaticMesh)), key=lambda m: int((re.findall(r"\d+", m.get_name()) or [0])[-1]))      # rock2 before rock10
    if not get():
        im.import_asset(dst, unreal.InterchangeManager.create_source_data(src), pa)
        for m in get():
            nanite_off(m)
        EAL.save_directory(dst, only_if_is_dirty=False, recursive=True)
    return get()


def rb_own(name, parent):
    p = GP + "/MI/" + name
    mi = EAL.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(name, GP + "/MI", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    ML.set_material_instance_parent(mi, parent)
    return mi


def rb_done(mi, two=False):
    if two:
        o = mi.get_editor_property("base_property_overrides")
        sp(o, override_two_sided=True, two_sided=True)
        sp(mi, base_property_overrides=o)
    ML.update_material_instance(mi)
    EAL.save_loaded_asset(mi)
    return mi


def rb_flat(name, hexs, rough=1.0):
    mi = rb_own("MI_rb_" + name, plain_master())
    ML.set_material_instance_vector_parameter_value(mi, "Tint", lin(hexs))
    ML.set_material_instance_scalar_parameter_value(mi, "RoughX", rough)
    return rb_done(mi, True)


def rb_water(kind, water):
    k = "deep_flood" if kind == "deep" and water == "flood" else kind
    body, thr, light, share, wave, rip = RB_WATER[k]
    mi = rb_own("MI_rb_water_" + k, water_material())
    for q, h in (("Body", body), ("Through", thr), ("Light", light)):
        ML.set_material_instance_vector_parameter_value(mi, q, lin(h))
    for q, v in (("Clear", share), ("Deep", share), ("Ref", 1.0), ("Wave", wave), ("Ripple", rip)):      # one depth everywhere, so no depth map
        ML.set_material_instance_scalar_parameter_value(mi, q, v)
    return rb_done(mi)


def rb_grass():
    G = [m for m in veg("grass_medium_02", GRASS["grass_medium_02"]) if not any(q in m.get_name().lower() for q in GRASS_SKIP)]
    if not G:
        raise RuntimeError(u"no grass model")
    return G


def rb_tint(o, tag):
    """copy of a leaf material in the colour of RB_GRASS"""
    if not isinstance(o, unreal.MaterialInstanceConstant) or ML.get_material_instance_scalar_parameter_value(o, "Bark") > 0.5:
        return o
    p = "%s/RiverBed/Leaf/%s_%s" % (GP, tag, o.get_name())
    mi = EAL.load_asset(p) if EAL.does_asset_exist(p) else EAL.duplicate_asset(o.get_path_name().split(".")[0], p)
    ML.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(*(RB_GRASS[tag] + (1,))))
    for q, v in (("Grey", 0.35), ("Through", 0.45), ("Patch", 0.25)):
        ML.set_material_instance_scalar_parameter_value(mi, q, v)
    return rb_done(mi)


def rb_plants(rows, tag, label, rnd):
    """rows = (x, y, z, height m, width against height, yaw)"""
    G, X = rb_grass(), {}
    for x, y, z, h, w, yaw in rows:
        i = rnd.randrange(len(G))
        b = G[i].get_bounding_box()
        s = h * 100.0 / max(b.max.z - b.min.z, 1.0)
        X.setdefault(i, []).append(unreal.Transform(unreal.Vector(x * 100, -y * 100, z * 100 - b.min.z * s - 1.0), unreal.Rotator(roll=0, pitch=0, yaw=yaw), unreal.Vector(s * w, s * w, s)))
    for i, xf in X.items():
        c = scatter(G[i], xf, "RB_%s_%d" % (label, i)).get_component_by_class(unreal.InstancedStaticMeshComponent)
        for j in range(c.get_num_materials()):
            c.set_material(j, rb_tint(c.get_material(j), tag))
    log(u"plants %s: %d tufts, colour %s" % (label, len(rows), tag))


def rb_things(J, rnd):
    P = rb_import("stones")
    if len(P) != 14:
        log(u"FLAG stones: %d shapes instead of 14" % len(P))
    X = {}
    for i, x, y, z, qw, qx, qy, qz, sx, sy, sz in J["stones"]:
        X.setdefault(i, []).append(unreal.Transform(unreal.Vector(x * 100, -y * 100, z * 100), unreal.Quat(-qx, qy, -qz, qw).rotator(), unreal.Vector(sx, sy, sz)))
    for i, xf in X.items():
        scatter(P[i % len(P)], xf, "RB_stone_%d" % i).get_component_by_class(unreal.InstancedStaticMeshComponent).set_material(0, mat("rb_rock%d" % (i % 3)))
    log(u"stones: %d of %d shapes" % (len(J["stones"]), len(X)))
    cold = J["water"] == "winter"
    rb_plants([(x, y, z, J["tuft_h"][k] * s, 0.62, yaw) for k, x, y, z, s, yaw in J["tufts"]], "straw" if cold else "pocket", "tufts", rnd)
    L = []
    for q in J["lawn"]:
        (x0, x1), (y0, y1), (za, zb) = q["x"], q["y"], q["z"]
        for _ in range(int((x1 - x0) * (y1 - y0) * q["per_m2"])):
            u, v = rnd.random(), rnd.random()
            y = y0 + v * (y1 - y0)
            L.append((x0 + u * (x1 - x0), y, za + u * (zb - za) + (y - y0) * q["slope"], q["h"] * rnd.uniform(0.6, 1.25), 1.6, rnd.uniform(0, 360)))
    rb_plants(L, "wintergreen" if cold else "lawn", "lawn", rnd)
    X, B = {}, None
    for s_, x, y, z, h, yaw in J["trees"]:
        if s_.startswith("bare"):
            B = B or rb_import("bare")
            m, k = B[int(s_[4:]) % len(B)], h / 10.0
            t, flip = z * 100 - 5, 1
        else:
            if s_ == "plane" and rnd.random() < 0.35:
                s_ = "ash"
            m, hm, lo = rnd.choice(real_tree(s_))
            k = h * 100.0 / hm
            t, flip = z * 100 - lo * k - 5, rnd.choice((1, -1))
        X.setdefault(m.get_path_name(), (m, []))[1].append(unreal.Transform(unreal.Vector(x * 100, -y * 100, t), unreal.Rotator(roll=0, pitch=0, yaw=yaw), unreal.Vector(k, k * flip, k)))
    for n, (m, xf) in enumerate(X.values()):
        c = scatter(m, xf, "RB_tree_%d" % n).get_component_by_class(unreal.InstancedStaticMeshComponent)
        if B and m in B:
            c.set_material(0, rb_flat("bk", FLAT["bk"]))
    log(u"trees: %d in %d models" % (len(J["trees"]), len(X)))
    n = 0
    for q in J["people"]:
        m = person(q["id"])
        if not m:
            log(u"FLAG person %s: no mesh" % q["id"])
            continue
        scatter(m, [unreal.Transform(unreal.Vector(q["x"] * 100, -q["y"] * 100, q["z"] * 100), unreal.Rotator(roll=0, pitch=0, yaw=-q["face"] - 90.0), unreal.Vector(1, 1, 1))], "BGA_person_" + q["id"])
        n += 1
    log(u"people: %d of %d (Microsoft Rocketbox, MIT)" % (n, len(J["people"])))


def rb_build(key, look, views):
    J = json.load(open(os.path.join(RB_DIR, key + ".json"), encoding="utf-8"))
    lv = GP + "/RiverBed_" + key
    if EAL.does_asset_exist(lv):
        LES.load_level(lv)
        for a in actors():
            if type(a).__name__ not in ("WorldSettings", "Brush"):
                EAS.destroy_actor(a)
    else:
        LES.new_level(lv)
    rnd, n = random.Random(7), 0
    for a in rb_import(key, True):
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            sm = c.get_editor_property("static_mesh")
            if not sm:
                continue
            nanite_off(sm)
            r = re.sub(r"[._]\d+$", "", a.get_actor_label().split("__")[-1])
            if r in ("w", "run", "deep"):
                m = rb_water(r, J["water"])
                ssp(c, cast_shadow=False)
            elif r == "side":
                m = rb_flat("side_" + J["water"], RB_SIDE[J["water"]], 0.25)
                ssp(c, cast_shadow=False)
            elif r in FLAT:
                m = rb_flat(r, FLAT[r])
            elif r in ROW:
                m = mat(ROW[r], two=True)
            else:
                log(u"FLAG surface %s has no material row" % a.get_actor_label())
                m = mat("rb_bed", two=True)
            c.set_material(0, m)
            n += 1
    log(u"scene %s: %d surfaces" % (key, n))
    v0 = views[0]
    CFG["look"] = "rb_" + J["water"]
    CFG["key"], ROT[key] = key, RB_TURN[v0]
    CAMS[key] = {v: {} for v in views}
    sky(CFG["look"], -300.0)
    post(-300.0)
    rb_things(J, rnd)
    out = []
    for v in views:
        C = J["cameras"][v]
        cam = camera(key, v, {"pos": tuple(C["pos"]), "to": tuple(C["to"][:2]), "lens": float(C["lens"]), "why": "river bed diagram, %s" % key}, CFG["px"], CFG["py"], LOOKS[CFG["look"]]["ev1"] + RB_EV[J["water"]] + CFG.get("rb_ev", 0.0))
        d = [b - a for a, b in zip(C["pos"], C["to"])]
        cam.set_actor_rotation(unreal.MathLibrary.make_rot_from_x(unreal.Vector(d[0], -d[1], d[2])), False)
        out.append((key, v, make_seq("S_%s_%s" % (key, v), cam), lv))
    LES.save_current_level()
    return out


def rb_run(rows, out, spp, tiles=1):
    """rows = (scene, view, width, height); one picture after the other, each with its own size"""
    del LOG[:], PASSES[:], CAM_ROWS[:]
    global build
    unreal._bga_busy = True
    size = {(k, v): (w, h) for k, v, w, h in rows}

    def build(key, look, views):
        CFG["px"], CFG["py"] = size[(key, views[0])]
        CFG["tiles"] = tiles if CFG["px"] > 2300 else 1
        return rb_build(key, look, views)
    CFG.update(spp=spp, look="rb_summer", side="out", people=True, out=os.path.join(OUT_DIR, "nil", out))
    log(u"UE %s, river bed v1, %d pictures, %d samples" % (unreal.SystemLibrary.get_engine_version(), len(rows), spp))
    if unreal.SystemLibrary.get_console_variable_int_value("r.RayTracing") != 1:
        raise RuntimeError(u"ray tracing is off in this project: the path tracer cannot run")
    for k, v, w, h in rows:
        PASSES.append((k, "out", [v]))
    guarded(next_pass)
