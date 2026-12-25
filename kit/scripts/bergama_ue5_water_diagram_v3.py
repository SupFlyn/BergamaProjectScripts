# -*- coding: utf-8 -*-
"""Bergama: the renders of the water diagram (concept sheet A0-2) in Unreal.  v3, 25 Dec 2026 (Aras 25 Dec, 10:38 UTC: "make all in UE5"; 11:21 UTC: "make the waters more realistic")
Executed inside a job after bergama_ue5_render_v1_96.py and bergama_ue5_real_trees_v3.py; takes camera, light, white background and stone rows from bergama_ue5_edge_blocks_v1.py.
Reads   cached/water_diagram/<key>/model.glb, scene.json      (made by bergama_water_ue_export_v2.py; keys long, winter, spring, summer, autumn)
Job     WD_KEYS = [...], then main()
The look of a surface is in the name of its mesh, so any cut model can use this: hex__RRGGBB_rough, role__<row of MAT>, grad__C0_C1_xa_xb (water in the cut, colour along x in cm), surf__C_alpha (open water), soil__lift, glass__,
cutw__C0_C1_xa_xb_z0_z1 (cut water with light from above, cm), paper__ (earth and walls: white like the background, the drawing script sets them in the section style)."""
_p = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_edge_blocks_v1.py")
_t = open(_p, encoding="utf-8-sig").read().replace("\r\n", "\n")
_look = CFG["out"], CFG["px"], CFG["py"], CFG["spp"]
exec(compile(_t[:_t.index("HERE = ")] + _t[_t.index("VERSION = "):_t.index('\nif __name__ == "__main__"')], _p, "exec"), globals())      # its functions on top of the newer render script
_p = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_water_v1.py")
exec(compile(open(_p, encoding="utf-8-sig").read(), _p, "exec"), globals())      # one water for every picture
CFG.update(out=_look[0], px=_look[1], py=_look[2], spp=_look[3])
VERSION = "water diagram v3"
WD_DIR = os.path.join(ROOT, "cached", "water_diagram")
DIST = 10000.0                                                     # camera distance, m: lines stay parallel to within 1 degree
MAT["ground_bare"] = ("rock_ground_02", "C2AD90", 0.75, 3.0, 1.0, 0.6, 0, 0.0)      # field between the plants
SOIL = ("C3B5A0", "CDC0AC", "D6CAB8")                              # calm earth in three plain layers, no stones (Aras 25 Dec, 10:22 UTC)
# water where it is cut: colour along the flow, light from above that fades with the depth, soft beams; without a surface (pipes) only slow clouds
CUT_WATER = """float3 c = lerp(C0.rgb, C1.rgb, saturate((P.x - A) / max(B - A, 1.0)));
float2 h = float2((P.x + 0.7 * P.y) / 125.0, P.z / 625.0);
float cloud = lerp(0.88, 1.12, smoothstep(0.3, 0.7, ns.n(float2(P.x + P.y, P.z) / 200.0)));
if (Z1 - Z0 < 1.0) return c * cloud;
float up = saturate((P.z - Z0) / (Z1 - Z0));
return c * cloud * (0.55 + 1.25 * pow(up, 1.6) + 0.42 * up * smoothstep(0.36, 0.74, ns.n(h)));"""
SEASON = {"spring": (0.60, 0.80, 0.22), "summer": None, "autumn": (1.05, 0.42, 0.10), "winter": "bare", "long": None}      # tint of the plane leaves; None = as in the board renders


def _wd_inst(name, parent):
    p = GP + "/MI/" + name
    mi = EAL.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(name, GP + "/MI", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    ML.set_material_instance_parent(mi, parent)
    return mi


def _wd_master(name, code, cols, nums, rough):
    """matt surface whose colour comes from the place in the world"""
    m, fresh = new_mat(name)
    if fresh:
        sp(m, two_sided=True)
        E = lambda cls, y, **kw: sp(ML.create_material_expression(m, cls, -900, y), **kw)
        names = ["P"] + list(cols) + list(nums)
        cu = sp(ML.create_material_expression(m, unreal.MaterialExpressionCustom, -400, 0), output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3, code=_NOISE + code,
                inputs=[sp(unreal.CustomInput(), input_name=q) for q in names])
        c = ML.connect_material_expressions
        ok = [c(E(unreal.MaterialExpressionWorldPosition, 0), "", cu, "P")]
        ok += [c(E(unreal.MaterialExpressionVectorParameter, 100 * i + 100, parameter_name=q), "", cu, q) for i, q in enumerate(cols)]
        ok += [c(E(unreal.MaterialExpressionScalarParameter, 100 * i + 600, parameter_name=q), "", cu, q) for i, q in enumerate(nums)]
        k = lambda v, y: sp(ML.create_material_expression(m, unreal.MaterialExpressionConstant, -400, y), r=v)
        ok += [ML.connect_material_property(cu, "", unreal.MaterialProperty.MP_BASE_COLOR), ML.connect_material_property(k(rough, 300), "", unreal.MaterialProperty.MP_ROUGHNESS),
               ML.connect_material_property(k(0.15, 400), "", unreal.MaterialProperty.MP_SPECULAR)]
        log(u"%s made" % name if all(ok) else u"FLAG %s: not connected %s" % (name, ok))
        ML.recompile_material(m)
        EAL.save_loaded_asset(m)
    return m


def wd_mat(n):
    """material from the name of a mesh"""
    kind, _, r = n.partition("__")
    if n.startswith("hex__D9C2A4"):                                # roof of the lab: timber boards as in the building renders
        return mat("soffit", two=True)
    if n.startswith("hex__D3BFA9"):
        return mat("timber", two=True)
    if kind == "hex":
        return hex_mat(re.match(r"hex__[0-9A-Fa-f]{6}_\d+", n).group(0))
    if kind == "role":
        r = next((q for q in sorted(MAT, key=len, reverse=True) if r.startswith(q)), None)
        if not r:
            log(u"FLAG no material row for %s" % n)
        return mat(r or "terrace", two=True)
    if kind == "paper":
        return white_material()
    if kind == "glass":
        return mat("glass")
    if kind == "grad":
        q = re.match(r"([0-9A-Fa-f]{6})_([0-9A-Fa-f]{6})_([mp]\d+)_([mp]\d+)", r).groups()
        v = [float(w[1:]) * (-1 if w[0] == "m" else 1) for w in q[2:]]
        mi = _wd_inst("MI_wd_" + "_".join(("grad",) + q), _wd_master("M_WdGrad1", "return lerp(C0.rgb, C1.rgb, saturate((P.x - A) / max(B - A, 1.0)));", ("C0", "C1"), ("A", "B"), 0.5))
        for k, h in zip(("C0", "C1"), q[:2]):
            ML.set_material_instance_vector_parameter_value(mi, k, lin(h))
        for k, w in zip(("A", "B"), v):
            ML.set_material_instance_scalar_parameter_value(mi, k, w)
    elif kind == "cutw":
        q = re.match(r"([0-9A-Fa-f]{6})_([0-9A-Fa-f]{6})" + r"_([mp]\d+)" * 4, r).groups()
        v = [float(w[1:]) * (-1 if w[0] == "m" else 1) for w in q[2:]]
        if q[0] == q[1] and v[3] - v[2] >= 1:                      # a store: the shared cut water
            WATER_LOOK["store"]["Body"] = "5C7F8C"               # closer to the blue of the board
            return water_cut("wd3_" + "_".join(q[2:]), "store", v[3] / 100.0)
        mi = _wd_inst("MI_wd_" + "_".join(("cutw",) + q), _wd_master("M_WdCut1", CUT_WATER, ("C0", "C1"), ("A", "B", "Z0", "Z1"), 0.22))
        for k, h in zip(("C0", "C1"), q[:2]):
            ML.set_material_instance_vector_parameter_value(mi, k, lin(h))
        for k, w in zip(("A", "B", "Z0", "Z1"), v):
            ML.set_material_instance_scalar_parameter_value(mi, k, w)
    elif kind == "soil":
        lift = float(re.match(r"m?\d+", r).group(0).replace("m", "-"))
        mi = _wd_inst("MI_wd_soil_%d" % lift, _wd_master("M_WdSoil1", "float t = (P.z - Lift + 1300.0 + 110.0 * (ns.n(P.xy / 1400.0) - 0.5)) / 1400.0; return t < 0.36 ? C0.rgb : t < 0.72 ? C1.rgb : C2.rgb;", ("C0", "C1", "C2"), ("Lift",), 0.95))
        for k, h in zip(("C0", "C1", "C2"), SOIL):
            ML.set_material_instance_vector_parameter_value(mi, k, lin(h))
        ML.set_material_instance_scalar_parameter_value(mi, "Lift", lift)
    elif kind == "surf":
        h, a = re.match(r"([0-9A-Fa-f]{6})_(\d+)", r).groups()      # open water, the shared look: 15 cm on the bed, 40 cm in winter, still water in the stores
        k, d = ("calm", 0.15) if int(a) <= 40 else ("winter", 0.40) if int(a) <= 50 else ("store", 5.0)
        c = {"calm": dict(Mirror=0.9, Slope=0.10, Len=120.0, Body="7FA3AE"), "winter": dict(Mirror=0.9, Slope=0.10, Len=160.0, Body="5C8494"), "store": dict(Body="5C7F8C")}[k]
        return water_real("wd3_%s_%s" % (h, a), k, depth=d, **c)      # stronger mirror and waves: from 35 degrees above real water looked like a flat sheet (test119)
    else:
        log(u"FLAG unknown surface %s" % n)
        return mat("terrace", two=True)
    ML.update_material_instance(mi)
    EAL.save_loaded_asset(mi)
    return mi


def _bare():
    """nothing: what is left of the leaves in winter"""
    m, fresh = new_mat("M_WdNone1")
    if fresh:
        sp(m, blend_mode=unreal.BlendMode.BLEND_MASKED, two_sided=True)
        ML.connect_material_property(sp(ML.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 0), r=0.0), "", unreal.MaterialProperty.MP_OPACITY_MASK)
        ML.recompile_material(m)
        EAL.save_loaded_asset(m)
    return m


def wd_trees(key, S):
    rnd, look = random.Random(4), SEASON.get(key)
    for n, (s_, x, y, z, h, yaw, wide) in enumerate(S["trees"]):
        M = real_tree(s_)
        m, hm, lo = M[n % len(M)] if s_ != "olive" else M[-1]
        s, b = h * 100.0 / hm, m.get_bounding_box()
        h, yaw = h * (1.0, 0.88, 0.95)[n % 3], yaw + 137.0 * n        # same model, never the same view
        s = h * 100.0 / hm
        w = (1.0, 1.1, 0.92)[n % 3] * max(0.8, min(1.3, h * 100.0 * (0.95 if s_ != "willow" else 0.8) / max((b.max.x - b.min.x + b.max.y - b.min.y) / 2 * s, 1.0)))
        a = scatter(m, [unreal.Transform(unreal.Vector(x * 100, -y * 100, z * 100 - lo * s - 4.0), unreal.Rotator(roll=0, pitch=0, yaw=yaw), unreal.Vector(s * w, s * w * (-1 if n % 2 else 1), s))], "WD_tree_%s_%d" % (s_, n))
        c = a.get_components_by_class(unreal.InstancedStaticMeshComponent)[0]
        for j in range(c.get_num_materials() if look and s_ == "plane" else 0):
            o = c.get_material(j)
            if not re.search(r"treetop|leaf", o.get_name()):
                continue
            if look == "bare":
                c.set_material(j, _bare())
                continue
            p = "%s/Veg/%s_wd_%s" % (GP, o.get_name(), key)
            q = EAL.load_asset(p) if EAL.does_asset_exist(p) else EAL.duplicate_asset(o.get_path_name().split(".")[0], p)
            f = 1.0 if "treetop" in o.get_name() else 0.84
            ML.set_material_instance_vector_parameter_value(q, "Tint", unreal.LinearColor(*([f * v for v in look] + [1])))
            ML.update_material_instance(q)
            EAL.save_loaded_asset(q)
            c.set_material(j, q)
    log(u"trees of %s: %d" % (key, len(S["trees"])))


def build(key, look, views):
    """one cut model -> the render job (called by next_pass of the render script)"""
    src = os.path.join(WD_DIR, key)
    S = json.load(open(os.path.join(src, "scene.json"), encoding="utf-8"))
    S["camera"] = {"view_direction_local": S["view"], "target_local": list(S["target"]), "width_m": S["width_m"]}
    S["water_level"] = S["target"][2] - 0.8
    h = math.degrees(math.asin(S["sun"][2]))
    S["sun"] = {"to_sun_local": S["sun"], "height_deg": h}
    CAMS[key] = {"iso": {}}
    lv = GP + "/Wd_" + key
    if EAL.does_asset_exist(lv):
        LES.load_level(lv)
        for a in actors():
            if type(a).__name__ not in ("WorldSettings", "Brush"):
                EAS.destroy_actor(a)
    else:
        LES.new_level(lv)
    top = GP + "/WaterDiagram/" + key
    if EAL.does_directory_exist(top):
        EAL.delete_directory(top)
    before = set(a.get_path_name() for a in actors())
    pa = unreal.ImportAssetParameters()
    sp(pa, is_automated=True)
    dest = "%s/m_%d" % (top, int(time.time()))
    if unreal.InterchangeManager.get_interchange_manager_scripted().import_scene(dest, unreal.InterchangeManager.create_source_data(os.path.join(src, "model.glb")), pa) is False:
        raise RuntimeError(u"import of %s failed" % key)
    n, mine = 0, []
    for a in [a for a in actors() if a.get_path_name() not in before]:
        a.set_editor_property("tags", [unreal.Name("BGE")])
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            sm = c.get_editor_property("static_mesh")
            if not sm:
                continue
            nanite_off(sm)
            c.set_material(0, wd_mat(a.get_actor_label()))
            if a.get_actor_label().startswith("surf__"):
                ssp(c, cast_shadow=False)
            n += 1
            mine.append(a)
    EAL.save_directory(dest, only_if_is_dirty=False, recursive=True)
    o, e = unreal.GameplayStatics.get_actor_array_bounds(mine, False)
    lo, hi = S["lo"], S["hi"]
    log(u"%s: %d surfaces, %.2f x %.2f m, z %.2f to %.2f" % (key, n, e.x / 50, e.y / 50, (o.z - e.z) / 100, (o.z + e.z) / 100))
    if max(abs(e.x / 50 - hi[0] + lo[0]), abs(e.y / 50 - hi[1] + lo[1]), abs((o.z - e.z) / 100 - lo[2])) > 0.1:
        log(u"FLAG %s: size or place in Unreal differs from scene.json: %s %s" % (key, lo, hi))
    light_and_background(S, unreal.Vector(S["target"][0] * 100, -S["target"][1] * 100, S["target"][2] * 100))
    for a in actors("BGA_rig"):                                    # the white background has to stand behind the far camera
        c = a.get_component_by_class(unreal.StaticMeshComponent)
        if c and c.get_editor_property("static_mesh") and c.get_editor_property("static_mesh").get_name() == "Sphere":
            a.set_actor_scale3d(unreal.Vector(24000, 24000, 24000))
    wd_trees(key, S)
    cam, _ = long_lens(key, S, CFG["px"], CFG["py"])
    cc = cam.get_cine_camera_component()
    f = 36.0 * DIST / S["width_m"]
    ls = cc.get_editor_property("lens_settings")
    sp(ls, min_focal_length=4.0, max_focal_length=20000.0)
    sp(cc, lens_settings=ls)
    sp(cc, current_focal_length=f)
    log(u"lens %.0f mm" % cc.get_editor_property("current_focal_length"))
    os.makedirs(CFG["out"], exist_ok=True)
    seq = make_seq("S_%s_iso" % key, cam)
    LES.save_current_level()
    return [(key, "iso", seq, lv)]


def main():
    del LOG[:], PASSES[:], CAM_ROWS[:]
    unreal._bga_busy = True
    log(u"%s, %d x %d px, %d samples" % (VERSION, CFG["px"], CFG["py"], CFG["spp"]))
    CFG["cvars"] = tuple(CFG.get("cvars", ())) + (("r.RayTracing.Nanite.Mode", 0),)
    for k in WD_KEYS:
        if os.path.isfile(os.path.join(WD_DIR, k, "scene.json")):
            PASSES.append((k, "out", ["iso"]))
        else:
            log(u"FLAG %s: no scene.json" % k)
    next_pass()
