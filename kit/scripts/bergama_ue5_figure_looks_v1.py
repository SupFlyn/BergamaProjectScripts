# -*- coding: utf-8 -*-
"""Bergama: a figure that stands more than once in a picture wears other clothes from the second copy on (jacket and trousers, muted; drawing choice).  v1, 25 Dec 2026.  Executed inside a job just before the picture starts, after bergama_ue5_finer_v4.py."""
LOOK = (((0.10, 0.135, 0.09), (0.03, 0.038, 0.065)), ((0.27, 0.215, 0.14), (0.085, 0.07, 0.058)), ((0.065, 0.105, 0.155), (0.17, 0.145, 0.105)))      # (jacket, trousers), linear
_people_before_looks = people


def look_material():
    m, fresh = new_mat("M_FigLook1")
    if not fresh:
        return m
    sp(m, two_sided=True)
    P = unreal.MaterialProperty
    E = lambda cls, y, **kw: sp(ML.create_material_expression(m, cls, -900, y), **kw)
    col = E(unreal.MaterialExpressionTextureSampleParameter2D, 0, parameter_name="Col", texture=EAL.load_asset("/Engine/EngineResources/WhiteSquareTexture"))
    nor = E(unreal.MaterialExpressionTextureSampleParameter2D, 250, parameter_name="Nor", texture=EAL.load_asset("/Engine/EngineMaterials/DefaultNormal"), sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    cu = E(unreal.MaterialExpressionCustom, 500, output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3, inputs=[sp(unreal.CustomInput(), input_name=q) for q in ("C", "W", "Z", "T", "L")], code="""
float w = saturate((C.r - C.b) / max(C.r, 0.02) * 2.5 - 0.5) * saturate(C.r * 6.0 - 0.6); float up = smoothstep(Z + 82.0, Z + 88.0, W.z), shoe = 1.0 - smoothstep(Z + 7.0, Z + 11.0, W.z);
float l = dot(C, float3(0.30, 0.59, 0.11)); float3 k = lerp(L.rgb, T.rgb, up) * (0.6 + 1.6 * l); return lerp(lerp(k, C, w * up), C, shoe);""")
    ok = [ML.connect_material_expressions(col, "RGB", cu, "C"), ML.connect_material_expressions(E(unreal.MaterialExpressionWorldPosition, 700), "", cu, "W"),
          ML.connect_material_expressions(E(unreal.MaterialExpressionScalarParameter, 800, parameter_name="Z0", default_value=0.0), "", cu, "Z")]
    for i, n in enumerate(("Top", "Legs")):
        ok.append(ML.connect_material_expressions(E(unreal.MaterialExpressionVectorParameter, 900 + 200 * i, parameter_name=n, default_value=unreal.LinearColor(0.1, 0.1, 0.1, 1)), "", cu, "TL"[i]))
    ok += [ML.connect_material_property(cu, "", P.MP_BASE_COLOR), ML.connect_material_property(nor, "RGB", P.MP_NORMAL)]
    for prop, v in ((P.MP_ROUGHNESS, CLOTH["Rough"]), (P.MP_SPECULAR, CLOTH["Spec"])):
        ok.append(ML.connect_material_property(E(unreal.MaterialExpressionConstant, 1300, r=v), "", prop))
    ML.recompile_material(m)
    EAL.save_loaded_asset(m)
    log(u"%smaterial for the clothes of repeated figures made" % ("" if all(ok) else "FLAG not fully connected: "))
    return m


def people(key, views):
    _people_before_looks(key, views)
    seen, n = {}, 0
    L = json.load(open(os.path.join(IFC_DIR, key + "_people.json"), encoding="utf-8"))["views"]
    order = [(q["id"], round(q["x"] * 100), round(-q["y"] * 100)) for q in L.get(next((v for v in [CFG.get("people_of")] + list(views) if L.get(v)), None), [])]
    A = {}
    for a in EAS.get_all_level_actors():
        if a.get_actor_label().startswith("BGA_person_"):
            c = a.get_component_by_class(unreal.InstancedStaticMeshComponent)
            T = c.get_instance_transform(0, True)
            p = (T[1] if isinstance(T, tuple) else T).translation
            A[(a.get_actor_label()[len("BGA_person_"):], round(p.x), round(p.y))] = (c, p.z)
    for q in order:
        k = seen[q[0]] = seen.get(q[0], 0) + 1
        if k == 1:
            continue
        if q not in A:
            log(u"FLAG clothes: copy %d of %s not found" % (k, q[0]))
            continue
        c, z = A[q]
        for i in range(c.get_num_materials()):
            o = c.get_material(i)
            if "_body" not in o.get_name():
                continue
            j = (k - 2 + sum(map(ord, q[0]))) % len(LOOK)
            nm = "MI_look1_%s_%d_%d" % (q[0], j, round(z))
            mp = GP + "/MI/" + nm
            if EAL.does_asset_exist(mp):
                mi = EAL.load_asset(mp)
            else:
                mi = AT.create_asset(nm, GP + "/MI", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
                ML.set_material_instance_parent(mi, look_material())
            for t in ("Col", "Nor"):
                ML.set_material_instance_texture_parameter_value(mi, t, ML.get_material_instance_texture_parameter_value(o, t))
            for t, w in zip(("Top", "Legs"), LOOK[j]):
                ML.set_material_instance_vector_parameter_value(mi, t, unreal.LinearColor(*(w + (1,))))
            ML.set_material_instance_scalar_parameter_value(mi, "Z0", z)
            ML.update_material_instance(mi)
            EAL.save_loaded_asset(mi)
            c.set_material(i, mi)
            n += 1
    want = sum(v - 1 for v in seen.values())
    log(u"%sother clothes for repeated figures: %d of %d copies" % ("" if n >= want else "FLAG ", n, want))