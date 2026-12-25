# -*- coding: utf-8 -*-
"""Bergama: open notes of the chosen inside pictures.  v2, 25 Dec 2026 (v2: garden lights stronger, library brighter, hub hall a little brighter; all trees of the site file stay).  Executed in a job after the view set-up, before bergama_ue5_finer_v3.py; IN_VIEW = I1 (Begum hall, dusk), I4 (hub reading room), I6 (hub hall), I8, I8b, I10 (N6).
Cameras stay. Site river7 outside the windows of Begum and the hub. Lights, clothes, tones are drawing choices; the added lights have no body."""
if IN_VIEW in ("I1", "I4", "I6"):
    SITE_OF["begum_paved" if IN_VIEW == "I1" else "hub"] = "begum_river7" if IN_VIEW == "I1" else "hub_river7"
    MAT["rock_moss"] = (MAT["rock"][0], "6E7358", 0.62) + tuple(MAT["rock"][3:])
    for T_ in (CONTRAST, JOINT):
        if "rock" in T_:
            T_["rock_moss"] = T_["rock"]
    SITE_RULES.insert(0, (r"Boulder", r"moss", "rock_moss"))
if IN_VIEW == "I1":
    _rl_in = room_lights

    def room_lights(J, look, more=1.0):
        """dusk: warm light on the paving before the glass doors and on the first plants, one soft lamp over the front table"""
        _rl_in(J, look, more)
        L_ = [(x, 3.0, 2.5, 1200.0) for x in (11.0, 16.0, 21.0)] + [(x, -4.6, 0.5, 2600.0) for x in (10.0, 14.0, 18.0, 23.0)] + [(10.4, 10.6, 2.3, 900.0)]
        for x, y, z, lm in L_:
            c = spawn(unreal.PointLight, (x * 100, -y * 100, z * 100), None, "BGA_room").get_component_by_class(unreal.PointLightComponent)
            c.set_mobility(unreal.ComponentMobility.MOVABLE)
            ssp(c, intensity_units=unreal.LightUnits.LUMENS, intensity=lm, use_temperature=True, temperature=2900.0, source_radius=12.0, attenuation_radius=1500.0, cast_shadows=True)
        log(u"dusk lights (additions): 3 over the paving, 4 at the first plants, 1 over the front table")
if IN_VIEW == "I4":
    _mat_in = mat

    def mat(role, two=False):
        """the blue glass wall right beside the camera keeps no mirror picture (pale upright shape at the left)"""
        mi = _mat_in(role, two)
        if role == "glass_wall":
            ML.set_material_instance_scalar_parameter_value(mi, "NearClear", 1.0)
            ML.update_material_instance(mi)
            EAL.save_loaded_asset(mi)
        return mi
    for r_, h_ in (("canvas", "C9C4B8"), ("facet", "C9C4B8"), ("rail_warm", "BDB4A4")):      # canopies outside not burnt out
        if r_ in MAT:
            MAT[r_] = (MAT[r_][0], h_) + tuple(MAT[r_][2:])
if IN_VIEW == "I6":
    MAT["ceil_smooth"], CONTRAST["ceil_smooth"], JOINT["ceil_smooth"] = ("painted_plaster_wall", "C4C1BA", 0.92, 3.0, 1.0, 0.2, 0, 0.0), 0.18, (0.0, 0.0)      # smooth cast concrete
    RULES.insert(0, (r"CEILING", r"concrete", "ceil_smooth"))
if IN_VIEW == "I10":
    N6["I10"]["ev"]["soft"] = CAMS[KEY]["I10"]["ev"]["soft"] = -0.70                   # one step brighter
if IN_VIEW == "I8b":
    N6["I8b"]["ev"]["soft"] = CAMS[KEY]["I8b"]["ev"]["soft"] = -0.95                   # one step brighter
