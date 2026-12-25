# -*- coding: utf-8 -*-
"""Bergama: finer small things for the renders.  v4, 25 Dec 2026 (v4: TINT_CLOTHES = {figure: (colour, height of its feet in m)}: upper clothes muted red or dark blue; v3: light clothes only on the upper body, less white; trousers and shoes keep their colour).  Executed inside a job, after bergama_ue5_render_v1_96.py (and after the view script).
Skin   heads of the figures: light goes a little into the skin (subsurface profile), by the colour of the map only where it is skin, not hair
Cloth  bodies: rough, hardly any shine
Tables rounded shaker, bottle, glasses, steel napkin holder; soft seat cushions instead of cubes (cached/bergama_ue5/table_set/table_set.glb from make_table_set.py)
All of it additions of the renders or their surface, nothing of the Archicad file is touched."""
import hashlib
_people, _table_sets, _set_table = people, table_sets, set_table
SKIN, CLOTH = {"Rough": 0.50, "Spec": 0.35, "Depth": 0.42}, {"Rough": 0.94, "Spec": 0.18, "Depth": 0.0}
_FIN = {}


def clear_glass():
    """bottles and tumblers: fine random dots (0.2 mm) of a mirror, few seen straight on, many at the rims, as real glass; between the dots one looks through freely (a translucent glass shows the dark light picture behind it)"""
    m, fresh = new_mat("M_TableGlass1")
    if not fresh:
        return m
    P = unreal.MaterialProperty
    sp(m, blend_mode=unreal.BlendMode.BLEND_MASKED, two_sided=True)
    ssp(m, opacity_mask_clip_value=0.5)
    E = lambda cls, y, **kw: sp(ML.create_material_expression(m, cls, -900, y), **kw)
    wp, cv, nv = E(unreal.MaterialExpressionWorldPosition, 0), E(unreal.MaterialExpressionCameraVectorWS, 100), E(unreal.MaterialExpressionVertexNormalWS, 200)
    cu = E(unreal.MaterialExpressionCustom, 300, output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT1, inputs=[sp(unreal.CustomInput(), input_name=q) for q in ("W", "V", "N")], code="""
int3 c = int3(floor(W * 50.0)); uint h = uint(c.x) * 1597334677u ^ uint(c.y) * 3812015801u ^ uint(c.z) * 2798796415u;
h = (h ^ (h >> 15)) * 2654435769u; h ^= h >> 16;
float f = 0.05 + 0.75 * pow(1.0 - saturate(abs(dot(V, N))), 4.0);
return float(h) / 4294967296.0 < f ? 1.0 : 0.0;""")
    ok = [ML.connect_material_expressions(a, "", cu, b) for a, b in ((wp, "W"), (cv, "V"), (nv, "N"))] + [ML.connect_material_property(cu, "", P.MP_OPACITY_MASK)]
    for prop, v in ((P.MP_BASE_COLOR, 0.93), (P.MP_METALLIC, 1.0), (P.MP_ROUGHNESS, 0.06)):
        ok.append(ML.connect_material_property(sp(ML.create_material_expression(m, unreal.MaterialExpressionConstant, -300, 0), r=v), "", prop))
    ML.recompile_material(m)
    EAL.save_loaded_asset(m)
    log(u"%sglass of bottles and tumblers made" % ("" if all(ok) else "FLAG not fully connected: "))
    return m


def no_lamp_spots():
    """the added room lights have no body: their mirror images in the panes were pale spots"""
    n = 0
    for a in actors("BGA_room"):
        for c in a.get_components_by_class(unreal.LightComponent):
            ssp(c, specular_scale=0.0)
            n += 1
    log(u"room lights without mirror image: %d" % n)


TINT = {"red": (0.23, 0.045, 0.04), "navy": (0.03, 0.055, 0.13)}      # linear colours of the clothes, drawing choice


def figure_material(kind):
    m, fresh = new_mat(("M_Fig4_" if kind in TINT else "M_Fig3_" if kind == "light" else "M_Fig1_") + kind)
    if not fresh:
        return m
    sp(m, two_sided=True)
    if kind == "skin":
        sp(m, shading_model=unreal.MaterialShadingModel.MSM_SUBSURFACE_PROFILE)
    E = lambda cls, x, y, **kw: sp(ML.create_material_expression(m, cls, x, y), **kw)
    col = E(unreal.MaterialExpressionTextureSampleParameter2D, -900, 0, parameter_name="Col", texture=EAL.load_asset("/Engine/EngineResources/WhiteSquareTexture"))
    nor = E(unreal.MaterialExpressionTextureSampleParameter2D, -900, 300, parameter_name="Nor", texture=EAL.load_asset("/Engine/EngineMaterials/DefaultNormal"), sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    P = {k: E(unreal.MaterialExpressionScalarParameter, -900, 600 + 100 * i, parameter_name=k, default_value=v) for i, (k, v) in enumerate((SKIN if kind == "skin" else CLOTH).items())}
    base = (col, "RGB")
    if kind == "light":                                      # light clothes: the cloth moves towards warm white, skin stays
        lc = E(unreal.MaterialExpressionCustom, -500, 100, code="float w = saturate((C.r - C.b) / max(C.r, 0.02) * 2.5 - 0.5) * saturate(C.r * 6.0 - 0.6); float up = smoothstep(58.0, 68.0, W.z - 0.0); return lerp(C, lerp(lerp(C, float3(0.50, 0.46, 0.39), 0.45), C, w), up);",
               output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3, inputs=[sp(unreal.CustomInput(), input_name=q) for q in ("C", "W")])
        ML.connect_material_expressions(col, "RGB", lc, "C")
        ML.connect_material_expressions(E(unreal.MaterialExpressionWorldPosition, -900, 200), "", lc, "W")
        base = (lc, "")
    if kind in TINT:                                         # only this copy of the figure: a copy that stands lower than its feet height Z0 keeps its colours
        lc = E(unreal.MaterialExpressionCustom, -500, 100, code="float w = saturate((C.r - C.b) / max(C.r, 0.02) * 2.5 - 0.5) * saturate(C.r * 6.0 - 0.6); float up = smoothstep(Z + 78.0, Z + 86.0, W.z); float l = dot(C, float3(0.30, 0.59, 0.11)); return lerp(C, lerp(float3(%s, %s, %s) * (0.6 + 1.6 * l), C, w), up);" % TINT[kind],
               output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3, inputs=[sp(unreal.CustomInput(), input_name=q) for q in ("C", "W", "Z")])
        ML.connect_material_expressions(col, "RGB", lc, "C")
        ML.connect_material_expressions(E(unreal.MaterialExpressionWorldPosition, -900, 200), "", lc, "W")
        ML.connect_material_expressions(E(unreal.MaterialExpressionScalarParameter, -900, 250, parameter_name="Z0", default_value=0.0), "", lc, "Z")
        base = (lc, "")
    links = [base + (unreal.MaterialProperty.MP_BASE_COLOR,), (nor, "RGB", unreal.MaterialProperty.MP_NORMAL), (P["Rough"], "", unreal.MaterialProperty.MP_ROUGHNESS), (P["Spec"], "", unreal.MaterialProperty.MP_SPECULAR)]
    ok = True
    if kind == "skin":                                       # strength of the scattering: skin is clearly redder than blue and not dark
        cu = E(unreal.MaterialExpressionCustom, -500, 500, code="float w = saturate((C.r - C.b) / max(C.r, 0.02) * 2.5 - 0.5) * saturate(C.r * 6.0 - 0.6); return max(D * w, 0.01);",
               output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT1, inputs=[sp(unreal.CustomInput(), input_name=q) for q in ("C", "D")])
        ok = ML.connect_material_expressions(col, "RGB", cu, "C") and ML.connect_material_expressions(P["Depth"], "", cu, "D")
        links.append((cu, "", unreal.MaterialProperty.MP_OPACITY))
    for a, o, p in links:
        ok = ML.connect_material_property(a, o, p) and ok
    ML.recompile_material(m)
    EAL.save_loaded_asset(m)
    log(u"material of the figures, %s: %s" % (kind, "made" if ok else "FLAG not fully connected"))
    return m


def figure_instance(fid, slot, kind):
    if kind == "cloth" and fid in globals().get("LIGHT_CLOTHES", ()):
        kind = "light"
    tint = globals().get("TINT_CLOTHES", {}).get(fid) if kind in ("cloth", "light") else None
    if tint:
        kind = tint[0]
    n = "MI_fig1_%s_%s%s" % (fid, slot, "_light3" if kind == "light" else "_%s_%d" % (tint[0], round(tint[1] * 100)) if tint else "")
    p = GP + "/MI/" + n
    if EAL.does_asset_exist(p):
        return EAL.load_asset(p)
    T = {}
    for q in EAL.list_assets("%s/People/%s" % (GP, fid), recursive=True):
        for k, e in (("Col", "_color"), ("Nor", "_normal")):
            if q.split("/")[-1].split(".")[0] == slot + e:
                T[k] = EAL.load_asset(q)
    if len(T) < 2:
        return None
    mi = AT.create_asset(n, GP + "/MI", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    ML.set_material_instance_parent(mi, figure_material(kind))
    for k, t in T.items():
        ML.set_material_instance_texture_parameter_value(mi, k, t)
    if tint:
        ML.set_material_instance_scalar_parameter_value(mi, "Z0", tint[1] * 100.0)
    ML.update_material_instance(mi)
    EAL.save_loaded_asset(mi)
    return mi


def parts():
    """meshes of table_set.glb by name"""
    if not _FIN:
        src = os.path.join(UEC, "table_set", "table_set.glb")
        dst = "%s/TableSet/%s" % (GP, hashlib.sha256(open(src, "rb").read()).hexdigest()[:10])
        get = lambda: [m for m in (EAL.load_asset(p) for p in (EAL.list_assets(dst, recursive=True) if EAL.does_directory_exist(dst) else [])) if isinstance(m, unreal.StaticMesh)]
        if not get():
            pa = unreal.ImportAssetParameters()
            sp(pa, is_automated=True)
            unreal.InterchangeManager.get_interchange_manager_scripted().import_asset(dst, unreal.InterchangeManager.create_source_data(src), pa)
            for m in get():
                nanite_off(m)
            EAL.save_directory(dst, only_if_is_dirty=False, recursive=True)
        _FIN.update({m.get_name(): m for m in get()})
        log(u"parts for table sets and cushions: %d meshes: %s" % (len(_FIN), u", ".join(sorted(_FIN))))
    return _FIN


def people(key, views):
    no_lamp_spots()
    _people(key, views)
    n, c_ = {"skin": 0, "cloth": 0}, 0
    cube, cu = "/Engine/BasicShapes/Cube.Cube", parts().get("cushion")
    for a in EAS.get_all_level_actors():
        if a.get_actor_label().startswith("BGA_person_"):
            fid, c = a.get_actor_label()[len("BGA_person_"):], a.get_component_by_class(unreal.InstancedStaticMeshComponent)
            for i in range(c.get_num_materials()):
                s = c.get_material(i).get_name()
                kind = "skin" if s.endswith("_head") else "cloth" if s.endswith("_body") else None
                mi = figure_instance(fid, s, kind) if kind else None
                if mi:
                    c.set_material(i, mi)
                    n[kind] += 1
        elif cu and isinstance(a, unreal.StaticMeshActor):
            c, k = a.static_mesh_component, a.get_actor_scale3d()
            m = c.get_editor_property("static_mesh")
            if m and m.get_path_name() == cube and abs(k.x - 0.36) < 1e-3 and abs(k.y - 0.36) < 1e-3:
                c.set_static_mesh(cu)
                c.set_material(0, mat("fabric"))
                a.set_actor_scale3d(unreal.Vector(0.39, 0.39, k.z * 1.10))      # the figure sinks in a little
                c_ += 1
    log(u"%sfiner figures %s: %d heads with skin, %d bodies with rough cloth, %d soft cushions" % ("" if n["skin"] else "FLAG ", key, n["skin"], n["cloth"], c_))


_GLASSES = []


def set_table(x, y, z, rnd, P):
    for q in P:                                              # a glass of water before each person, between the places
        a = math.atan2(q["y"] - y, q["x"] - x) + math.radians(45.0)
        _GLASSES.append((x + 0.36 * math.cos(a), y + 0.36 * math.sin(a), z))
    return _set_table(x, y, z, rnd, P)


def table_sets(J, key, eyes):
    M, X, n = parts(), {}, 0
    if len(M) < 10:
        log(u"FLAG finer table sets: parts missing, simple shapes used")
        return _table_sets(J, key, eyes)
    room = lambda f: next((q["long"] for q in J.get("rooms", []) if abs(q["z0"] - f["z"]) < 0.6 and inside(f["at"], q["poly"])), "")

    def bit(mesh, role, x, y, z, yaw=0.0, pitch=0.0, k=1.0):
        X.setdefault((mesh, role), []).append(unreal.Transform(unreal.Vector(x * 100, -y * 100, z * 100), unreal.Rotator(roll=0, pitch=pitch, yaw=-yaw), unreal.Vector(k, k, k)))
    for f in J.get("furniture", []):
        if not re.search(r"^round table", f["lib"].lower()) or not re.search(SET_ROOM, room(f).lower()) or not any(math.hypot(f["at"][0] - c["pos"][0], f["at"][1] - c["pos"][1]) < 30 for c in eyes):
            continue
        (x, y), top = f["at"], f["z"] + f["size"][2] + 0.002
        rnd = random.Random(int(round(x * 100)) * 7919 + int(round(y * 100)))
        a = rnd.uniform(0, 2 * math.pi)
        at = lambda lx, ly: (x + lx * math.cos(a) - ly * math.sin(a), y + lx * math.sin(a) + ly * math.cos(a))
        t = math.degrees(a) + rnd.uniform(-4, 4)
        bit("napkin_holder", "steel", *at(0.0, 0.045), top, t)
        for i in range(rnd.randint(9, 13)):
            d = 0.045 + (i - 5.5) * 0.0034
            bit("napkin", "set_napkin", *at(rnd.uniform(-0.002, 0.002), d), top + 0.004 + rnd.uniform(0, 0.003), t + rnd.uniform(-1.0, 1.0))
        S = [("set_salt", -0.040), ("set_pepper", 0.008)]
        if rnd.random() < 0.5:
            S = [("set_pepper", -0.040), ("set_salt", 0.008)]
        for m, lx in S:
            p = at(lx, -0.042 + rnd.uniform(-0.010, 0.006))
            bit("shaker_glass", "glass", *p, top)
            bit("shaker_fill", m, *p, top)
            bit("shaker_cap", "steel", *p, top)
        for m, ly in (("set_oil", 0.004), ("set_vinegar", -0.054)):
            p = at(0.106, ly)
            bit("bottle_glass", "glass", *p, top)
            bit("bottle_fill", m, *p, top)
            bit("bottle_pourer", "steel", *p, top)
        n += 1
    for x, y, z in _GLASSES:
        bit("tumbler", "glass", x, y, z)
    for (mesh, role), xf in X.items():
        scatter(M[mesh], xf, "BGA_set_%s_%s" % (mesh, role)).get_component_by_class(unreal.InstancedStaticMeshComponent).set_material(0, clear_glass() if role == "glass" else mat(role))
    log(u"finer table sets %s (additions, not in Archicad; shapes of make_table_set.py): %d dining tables, %d glasses before people" % (key, n, len(_GLASSES)))