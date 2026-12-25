# -*- coding: utf-8 -*-
"""Bergama: the fixed inside look, taken from the study corner (s1c, second version).  v1, 25 Dec 2026.
Executed after shadow_light, blue_share, inside_wood and study_corner, before begum_glass and main().
Every inside view   plaster and floor with the whole pattern of the scan and little colour over it, warm off-white; oak 0.8 m, contrast 0.75, relief 1.0; warm light 3,000 K, blue 7,500 K, white 4,000 K;
                    less soft fill (FILL_KEEP 0.35), so the shadows of the lamps can be read; light passes through leaves; browner shelf
HALL = True         Begum's dining hall: rounded tables and chairs with the grain along each piece (make_hall_oak_v1.py, places as drawn), relief on the closed wall, warm lamp left of the plant (41 degrees off the wall) and a weak one flat along the wall
The added lights have no body; strengths and colours are drawing choices."""
HALL = globals().get("HALL", True)
MAT["plaster"], CONTRAST["plaster"] = ("painted_plaster_wall", "F3EDDC", 0.45, 2.0, 1.0, 0.5, 0, 0.0), 1.0
MAT["paint"], CONTRAST["paint"] = ("painted_plaster_wall", "F3EDDC", 0.55, 2.0, 0.95, 0.4, 0, 0.0), 0.8
MAT["floor_stone"], CONTRAST["floor_stone"] = ("concrete_floor_worn_001", "DAD7D2", 0.30, 3.0, 0.85, 0.5, 0, 0.0), 1.0
for n_ in ("timber", "timber_dark"):
    MAT[n_], CONTRAST[n_] = tuple(MAT[n_][:3]) + (WOOD["tile"], WOOD["rough"], WOOD["relief"]) + tuple(MAT[n_][6:]), WOOD["con"]
LOOKS["blue"].update(wb2=4000.0, room_k=3000.0)
LAMP["K"] = 3000.0
BLUE_K, FILL_KEEP = 7500.0, 0.35
STUDY.update(relief=True, things=True)
_room_fixed, _life_fixed = room_lights, life


def oak_at(angle):
    """role of a level board whose grain runs at this angle in the file (from x towards north); Unreal turns the other way round"""
    a = -angle % 180
    a = a - 180 if a > 90 else a
    n = "oak_level_%s%d" % ("p" if a > 0 else "m", abs(a)) if a else "oak_level"
    MAT[n], CONTRAST[n] = MAT["oak_level"], CONTRAST["oak_level"]
    mi = mat(n, True)
    if a:
        ML.set_material_instance_parent(mi, turned_scan(a))
        ML.update_material_instance(mi)
        EAL.save_loaded_asset(mi)
    return n


def room_lights(J, look, more=1.0):
    _room_fixed(J, look, more)
    if not HALL:
        return
    w, up = (13.5, WALL_AT, 0.9), 2.0 ** (LOOKS[look]["ev2"] - STUDY_EV)      # the same brightness in the picture as in the corner

    def lamp(at, lx, rad):
        d = [at[i] - w[i] for i in range(3)]
        cd = lx * math.sqrt(sum(q * q for q in d)) ** 3 / -d[1]
        c = spawn(unreal.PointLight, UE(at), None, "BGA_room").get_component_by_class(unreal.PointLightComponent)
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        ssp(c, intensity_units=unreal.LightUnits.CANDELAS, intensity=cd, use_temperature=True, temperature=WARM["K"], source_radius=rad, soft_source_radius=0.0, source_length=0.0, attenuation_radius=2500.0, cast_shadows=True)
        return cd
    a, b = lamp(WARM["at"], WARM["lux"] * up, WARM["r"]), lamp(GRAZE["at"], GRAZE["share"] * WARM["lux"] * up, GRAZE["r"])
    log(u"fixed look: warm lamp %.0f cd at %s, flat lamp %.0f cd at %s (additions)" % (a, WARM["at"], b, GRAZE["at"]))


def life(J, key, C):
    _life_fixed(J, key, C)
    n = 0
    for a in actors("BGA_env"):
        if a.get_actor_label().startswith("BGA_life_"):
            c = a.get_component_by_class(unreal.InstancedStaticMeshComponent)
            m = c.get_editor_property("static_mesh") if c else None
            if not m:
                continue
            thin_leaves(a, m)
            if "display_shelves" in (m.get_path_name() + m.get_name()).lower():
                shelf_oak(m, c)
            n += 1
    log(u"fixed look: %d kinds of added things looked through" % n)
    if HALL:
        for q in json.load(open(os.path.join(UEC, "study", "hall_oak.json"))):
            put_part(q["name"], "oak_up_p45" if q["angle"] is None else oak_at(q["angle"]), True)
        put_part("hall_wall_relief", "plaster")