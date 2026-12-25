# -*- coding: utf-8 -*-
"""Bergama: STUDY CORNER of Begum's dining hall (s1) and brick sample (s2): light first, then relief, then better things.  v1, 25 Dec 2026.
Executed in a job AFTER bergama_ue5_render_v1_96.py.  Meshes from make_study_corner_v1.py.  Nothing of the Archicad file changes; the table with two chairs stands here for the study only.
Lights: 1 warm lamp close to the wall, 1 blue area on the side of the glass doors, no light without shadows, no sky.  Strengths are drawing choices.
STUDY = {"relief": bool, "things": bool, "brick": bool}"""
STUDY = {"relief": False, "things": False, "brick": False}
WARM = {"at": (11.50, 12.90, 2.10), "lux": 43.0, "K": 3000.0, "r": 4.0}      # 41 degrees off the wall seen from the plant, left of the picture; same level on the wall behind the plant as in the first s1a; radius in cm
GRAZE = {"at": (10.30, 14.32, 2.55), "share": 0.10, "r": 4.0}                 # only with relief: flat along the wall
BLUE = {"at": (17.5, 9.4, 1.25), "to": (14.2, 14.4, 0.9), "w": 2.0, "h": 1.8, "K": 7500.0, "share": 0.09}
CAM = {"pos": (15.0, 10.62, 1.30), "to": (14.25, 14.62), "lens": 38.0, "shift": -0.22, "fstop": 2.8, "focus": 3.6, "why": "study corner"}
STUDY_EV, STUDY_WB = 5.6, 4000.0
UE = lambda p: (p[0] * 100, -p[1] * 100, p[2] * 100)


def part(name):
    """one mesh of cached/bergama_ue5/study, imported again only when the file changed"""
    src = os.path.join(UEC, "study", name + ".glb")
    dst = "%s/Study/%s_%d" % (GP, name, int(os.path.getmtime(src)))
    get = lambda: [m for m in (EAL.load_asset(p) for p in (EAL.list_assets(dst, recursive=True) if EAL.does_directory_exist(dst) else [])) if isinstance(m, unreal.StaticMesh)]
    if not get():
        pa = unreal.ImportAssetParameters()
        sp(pa, is_automated=True)
        unreal.InterchangeManager.get_interchange_manager_scripted().import_asset(dst, unreal.InterchangeManager.create_source_data(src), pa)
        for m in get():
            nanite_off(m)
        EAL.save_directory(dst, only_if_is_dirty=False, recursive=True)
    ms = get()
    if not ms:
        raise RuntimeError(u"study part %s: no mesh" % name)
    return ms


def put_part(name, role, two=False):
    for m in part(name):
        a = EAS.spawn_actor_from_object(m, unreal.Vector(0, 0, 0))
        a.set_editor_property("tags", [unreal.Name("BGA_rig")])
        a.set_actor_label("study_" + name)
        c = a.get_component_by_class(unreal.StaticMeshComponent)
        for i in range(max(1, c.get_num_materials())):
            c.set_material(i, mat(role, two))
        b = m.get_bounding_box()
        log(u"part %s, %s: x %.2f..%.2f, y %.2f..%.2f, z %.3f..%.3f m" % (name, role, b.min.x / 100, b.max.x / 100, -b.max.y / 100, -b.min.y / 100, b.min.z / 100, b.max.z / 100))


def box(x0, x1, y0, y1, z0, z1, role):
    a = EAS.spawn_actor_from_object(EAL.load_asset("/Engine/BasicShapes/Cube"), unreal.Vector((x0 + x1) * 50, -(y0 + y1) * 50, (z0 + z1) * 50))
    a.set_actor_scale3d(unreal.Vector(x1 - x0, y1 - y0, z1 - z0))
    a.set_editor_property("tags", [unreal.Name("BGA_rig")])
    c = a.get_component_by_class(unreal.StaticMeshComponent)
    nanite_off(c.get_editor_property("static_mesh"))
    c.set_material(0, mat(role))


def study_lights():
    # level on the wall behind the plant (13.5, 14.62, 0.9): warm direct, then the blue is set to its share of it
    w, n = (13.5, WALL_AT, 0.9), (0.0, -1.0, 0.0)

    def lux(p, cd):
        d = [p[i] - w[i] for i in range(3)]
        r = math.sqrt(sum(q * q for q in d))
        return cd * max(0.0, sum(d[i] * n[i] for i in range(3)) / r) / (r * r)
    ew = WARM["lux"]
    WARM["cd"] = ew / lux(WARM["at"], 1.0)

    def lamp(at, cd, rad):
        c = spawn(unreal.PointLight, UE(at), None, "BGA_room").get_component_by_class(unreal.PointLightComponent)
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        ssp(c, intensity_units=unreal.LightUnits.CANDELAS, intensity=cd, use_temperature=True, temperature=WARM["K"], source_radius=rad, soft_source_radius=0.0, source_length=0.0, attenuation_radius=2500.0, cast_shadows=True)
    lamp(WARM["at"], WARM["cd"], WARM["r"])
    if STUDY["relief"]:
        g_ = GRAZE["share"] * ew / lux(GRAZE["at"], 1.0)
        lamp(GRAZE["at"], g_, GRAZE["r"])
        log(u"study lights: second warm lamp flat along the wall, %.0f cd at %s: %.0f percent of the first behind the plant" % (g_, GRAZE["at"], 100 * GRAZE["share"]))
    b, t = BLUE["at"], BLUE["to"]
    f = [t[i] - b[i] for i in range(3)]
    r = math.sqrt(sum(q * q for q in f))
    k = max(0.0, sum(f[i] * (w[i] - b[i]) for i in range(3)) / r / math.sqrt(sum((w[i] - b[i]) ** 2 for i in range(3))))
    cd = BLUE["share"] * ew / max(lux(b, k), 1e-9)              # candela along the axis
    a = spawn(unreal.RectLight, UE(b), unreal.MathLibrary.make_rot_from_x(unreal.Vector(f[0], -f[1], f[2])), "BGA_room")
    c = a.get_component_by_class(unreal.RectLightComponent)
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    ssp(c, intensity_units=unreal.LightUnits.LUMENS, intensity=cd * math.pi, use_temperature=True, temperature=BLUE["K"], source_width=BLUE["w"] * 100, source_height=BLUE["h"] * 100, barn_door_length=0.0, attenuation_radius=2500.0, cast_shadows=True)
    log(u"study lights: warm %.0f cd, %.0f K, radius %.1f cm at %s: %.0f lux on the wall behind the plant; blue %.0f lm, %.0f K, %.1f x %.1f m at %s: %.0f percent of it" % (
        WARM["cd"], WARM["K"], WARM["r"], WARM["at"], ew, cd * math.pi, BLUE["K"], BLUE["w"], BLUE["h"], b, 100 * BLUE["share"]))


WALL_AT = 14.62


def thin_leaves(a, mesh):
    """light passes through the leaves: the leaf material of render v1.96 with the leaf pictures of the model itself"""
    c = a.get_component_by_class(unreal.InstancedStaticMeshComponent)
    for i, s in enumerate(mesh.get_editor_property("static_materials")):
        o = s.get_editor_property("material_interface")
        nm = (mesh.get_name() + " " + str(s.get_editor_property("material_slot_name"))).lower()
        if not o or not re.search(r"leaves|calathea", nm):
            continue
        T = ML.get_texture_parameter_names(o) if isinstance(o, unreal.MaterialInstance) else []
        tx = {str(q): ML.get_material_instance_texture_parameter_value(o, q) for q in T}
        col = next((v for k, v in tx.items() if re.search(r"base.?color|diffuse", k, re.I) and v), None)
        log(u"%sleaves %s: textures %s" % ("" if col else "FLAG no colour picture, old material stays: ", nm, {k: v.get_name() for k, v in tx.items() if v}))
        if not col:
            continue
        full = os.path.join(UEC, "study", "potted_plant_01_leaves_filled.png")      # same picture, its black background filled with leaf colour: no dark rim
        if "potted_plant_01" in nm and os.path.isfile(full):
            col = import_tex(full, GP + "/Tex/leaves_filled", "col") or col
        n = "MI_thin_" + mesh.get_name()
        p = GP + "/MI/" + n
        mi = EAL.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(n, GP + "/MI", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        ML.set_material_instance_parent(mi, leaf_master())
        ML.set_material_instance_texture_parameter_value(mi, "Col", col)
        ML.set_material_instance_vector_parameter_value(mi, "Mask", unreal.LinearColor(0, 0, 1, 0) if col.blueprint_get_size_x() and STUDY.get("leaf_alpha") else unreal.LinearColor(0, 0, 0, 1))
        for k, v in (("Through", 0.45), ("Rough", 0.45), ("Bark", 0.0), ("Grey", 0.0), ("Patch", 0.0)):
            ML.set_material_instance_scalar_parameter_value(mi, k, v)
        ML.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(1, 1, 1, 1))
        ML.update_material_instance(mi)
        EAL.save_loaded_asset(mi)
        c.set_material(i, mi)


def study_things():
    _LX.clear()
    if STUDY["brick"] == "near":
        thing("planter_pot_clay", "", 13.42, 14.40, 0.0, 20, 1.0)
        thing("calathea_orbifolia_01", "_b$", 13.42, 14.40, 0.185, 60, 1.15)
    elif STUDY["brick"]:
        thing("potted_plant_01", "", 13.5, 14.2, 0.0, 0, 1.15)
    else:
        thing("potted_plant_01", "", 13.5, 14.25, 0.0, 0, 1.15)
        thing("wooden_display_shelves_01", "", 14.9, 14.40, 0.0, 90, 1.0)
        for q in (("ceramic_vase_04", 14.6, 1.54, 0, .8), ("wicker_basket_02", 15.1, 1.54, 0, .9), ("potted_plant_04", 15.3, 0.79, 0, 1.0), ("ceramic_vase_02", 14.9, 0.79, 0, .8), ("wooden_bowl_01", 14.55, 0.79, 0, .8),      # boards of the shelf model, measured: 0.41, 0.79, 1.16, 1.54 m
                  ("ceramic_vase_04", 15.25, 1.16, 0, .8), ("wicker_basket_01", 14.9, 1.16, 90, .7)):
            thing(q[0], "", q[1], 14.40, q[2], q[3], q[4])
        tx, ty, tz = 15.25, 12.95, 0.752
        for dx, dy in ((-0.22, 0.20), (0.24, 0.18)):
            thing("tea_set_01", "saucer_circular_03", tx + dx, ty + dy, tz, 0, 1.0)
            thing("tea_set_01", "cup_small_01", tx + dx, ty + dy, tz + 0.012, 40, 1.0)
        thing("tea_set_01", "plate_large_circular_03", tx - 0.02, ty - 0.20, tz, 0, 1.0)
        thing("croissant", "", tx - 0.02, ty - 0.20, tz + 0.012, 30, 0.75)
        if STUDY["things"]:                                   # a second, lower plant in a clay pot, teapot and sugar bowl of the same set
            thing("planter_pot_clay", "", 13.02, 14.05, 0.0, 20, 1.0)
            thing("calathea_orbifolia_01", "_b$", 13.02, 14.05, 0.185, 60, 1.15)
            thing("tea_set_01", "teapot_01", tx + 0.16, ty - 0.14, tz, 130, 1.0)
            thing("tea_set_01", "sugar_cup_01", tx - 0.30, ty - 0.04, tz, 20, 1.0)
    for m, xf in list(_LX.items()):
        if xf and isinstance(m, unreal.StaticMesh):
            nanite_off(m)
            a = scatter(m, xf, "BGA_life_" + m.get_name())
            if STUDY["things"]:
                thin_leaves(a, m)
            if "display_shelves" in (m.get_path_name() + m.get_name()).lower():
                shelf_oak(m, a.get_component_by_class(unreal.InstancedStaticMeshComponent))
    log(u"things: %s" % u", ".join(sorted(k for k in _LN)))


def study_main(out):
    """level, lights, camera, render"""
    unreal._bga_busy = True
    t0 = time.time()
    del LOG[:]
    log(u"UE %s, study corner, %s" % (unreal.SystemLibrary.get_engine_version(), STUDY))
    CFG.update(look="blue", views=["I1"], side="in", key="study", out=os.path.join(OUT_DIR, "nil", out))
    LOOKS["blue"]["wb2"] = STUDY_WB
    lv = GP + "/B_study"
    if EAL.does_asset_exist(lv):
        LES.load_level(lv)
        for a in actors():
            if type(a).__name__ not in ("WorldSettings", "Brush"):
                EAS.destroy_actor(a)
    else:
        LES.new_level(lv)
    r = STUDY["relief"]
    MAT["plaster"] = (MAT["plaster"][0], "F3EDDC", 0.45) + tuple(MAT["plaster"][3:])      # warm off-white, not pink (drawing choice)
    if STUDY["brick"] == "near":                              # second brick picture: joints 9 mm behind the brick faces, no end of the sample in the frame
        put_part("brick_near", "brick")
        box(9.0, 12.9, 14.63, 14.8, 0.0, 2.8, "plaster")
        box(15.1, 18.0, 14.63, 14.8, 0.0, 2.8, "plaster")
        box(12.9, 15.1, 14.63, 14.8, 1.2, 2.8, "plaster")
    elif STUDY["brick"]:
        put_part("brick", "brick")
        box(9.0, 12.4, 14.63, 14.8, 0.0, 2.8, "plaster")
        box(15.4, 18.0, 14.63, 14.8, 0.0, 2.8, "plaster")
        box(12.4, 15.4, 14.63, 14.8, 2.0, 2.8, "plaster")
    else:
        put_part("wall_relief" if r else "wall_flat", "plaster")
        if r:
            box(9.0, 11.6, 14.62, 14.8, 0.0, 2.8, "plaster")
            box(16.6, 18.0, 14.62, 14.8, 0.0, 2.8, "plaster")
            box(11.6, 16.6, 14.62, 14.8, 2.4, 2.8, "plaster")
        for n_, up, level in (("table", "oak_up", "oak_level"), ("table_top", "oak_up", "oak_level"), ("chair_one", "oak_up_p45", "oak_level_p45"), ("chair_two", "oak_up_p45", "oak_level_m45")):      # edges rounded 2.5 mm; grain along each piece
            for q_, role in (("_round_up", up), ("_round_along", level)):
                if os.path.isfile(os.path.join(UEC, "study", n_ + q_ + ".glb")):
                    put_part(n_ + q_, role, True)
    if r and not STUDY["brick"]:
        put_part("floor_relief", "floor_stone")
        box(9.0, 18.0, 7.0, 14.8, -0.10, -0.004, "floor_stone")
    else:
        put_part("floor_flat", "floor_stone")
    box(9.0, 18.0, 7.0, 14.8, 2.80, 2.90, "plaster")           # underside of the gallery: only bounced light
    post(0.0)
    study_lights()
    study_things()
    CAMS["study"] = {"I1": CAM}
    W, H = CFG["px"], CFG["py"]
    ev = STUDY_EV
    jobs = [("study", "I1", make_seq("S_study_I1", camera("study", "I1", CAM, W, H, ev)), lv)]
    LES.save_current_level()
    globals()["camera_table"] = lambda out_: None
    render(jobs, "blue", t0)
