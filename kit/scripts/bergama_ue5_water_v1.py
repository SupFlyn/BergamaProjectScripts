# -*- coding: utf-8 -*-
"""Bergama: one realistic water for every Unreal picture.  v1, 25 Dec 2026 (Aras 25 Dec: "make the waters more realistic", "in all the renders")
Run inside the job, after bergama_ue5_render_v1_96.py (and bergama_ue5_edge_blocks_v1.py if used) has been executed into the same globals, before main().
Then mat("water") of the building and site views is the new water by itself (WATER_USE, WATER_FLOW). Other scripts call
  water_real(name, look, depth=0.15)                                      one depth everywhere, in metres
  water_real(name, look, tex=depth_map(key, S), size_m=S["size_m"])       depth picture 0-2 m, middle at mid_cm
  water_cut(name, look, level_m)                                          the cut side of the water, surface at height level_m
A single value is changed by its name:  water_real("x", "calm", depth=0.15, Foam=0.1)
What is new: colour comes from depth and the length of the view through the water, no painted stripes; eight sizes of waves with calm and ruffled patches; foam; a cut side with a thin bright line.
All numbers of WATER_LOOK are drawing choices, not measurements."""

# Body = colour of the cloudy part, Loss = light lost per metre in red, green, blue, Cloudy = share hidden per metre (1 - exp(-Cloudy * way)),
# Slope = mean steepness of the waves, Len = longest wave in cm, Foam 0-1, Mirror 0.255 = real water (0.9 = stronger mirror, for steep views from above)
WATER_LOOK = {
    "calm":   {"Body": "869CA4", "Loss": (0.60, 0.38, 0.32), "Cloudy": 0.35, "Slope": 0.045, "Len": 70.0, "Foam": 0.0, "Mirror": 0.255},      # 15 cm, bed clearly visible
    "run":    {"Body": "8FA9AE", "Loss": (0.90, 0.35, 0.30), "Cloudy": 1.5, "Slope": 0.180, "Len": 45.0, "Foam": 0.35, "Mirror": 0.255},     # 10 cm, fast over stones
    "winter": {"Body": "566A73", "Loss": (0.90, 0.60, 0.50), "Cloudy": 2.2, "Slope": 0.085, "Len": 220.0, "Foam": 0.0, "Mirror": 0.255},     # 40-100 cm, bed fades
    "flood":  {"Body": "7D7058", "Loss": (1.50, 2.50, 5.00), "Cloudy": 12.0, "Slope": 0.160, "Len": 300.0, "Foam": 0.12, "Mirror": 0.255},   # brown, not see-through
    "store":  {"Body": "4F7480", "Loss": (0.90, 0.35, 0.30), "Cloudy": 1.2, "Slope": 0.010, "Len": 90.0, "Foam": 0.0, "Mirror": 0.255},      # still water in a tank
}
WATER_USE = "winter"      # look of mat("water")
WATER_FLOW = 0.0          # direction of the river in the Unreal level, degrees from the x axis

_W_NORMAL = _NOISE_SKY + """
float e = 0.4, r = Dir * 0.0174533; float2 q = P.xy; float hh[4];
for (int k = 0; k < 4; k++) {
    float2 c = q + (k == 0 ? float2(e, 0) : k == 1 ? float2(-e, 0) : k == 2 ? float2(0, e) : float2(0, -e));
    hh[k] = 0;
    for (int i = 0; i < 8; i++) {
        float l = Len * pow(0.62, i), a = r + 1.1 * sin(i * 2.4 + 0.6);
        hh[k] += l / 6.2832 * sin(6.2832 * dot(c, float2(cos(a), sin(a))) / l + 5.0 * ns.n(c / (l * 3.1) + i * 7.0) + i * 1.7);
    }
}
float2 g = float2(hh[0] - hh[1], hh[2] - hh[3]) / (2 * e);
float patchy = lerp(0.35, 1.2, smoothstep(0.3, 0.7, ns.n(q / 640.0) * 0.65 + ns.n(q / 230.0 + 4.0) * 0.35));
g *= 0.5 * Slope * patchy * saturate(D / 0.04);
return normalize(float3(-g, 1.0));"""
_W_FOAM = _NOISE_SKY + """
float r = Dir * 0.0174533; float2 f = float2(cos(r), sin(r)), q = float2(dot(P.xy, f), dot(P.xy, float2(-f.y, f.x)));
float a = ns.n(q / float2(70.0, 16.0)) * 0.5 + ns.n(q / float2(19.0, 6.0) + 3.0) * 0.3 + ns.n(q / float2(5.0, 2.2) + 8.0) * 0.2;
return smoothstep(1.0 - Foam, 1.25 - Foam, a);"""
_W_CUT = _NOISE_SKY + """
float d = max(Level - P.z, 0.0);
float s = ns.n(float2((P.x + P.y) / 34.0, P.z / 90.0)) * 0.6 + ns.n(float2((P.x - P.y) / 13.0, P.z / 60.0 + 5.0)) * 0.4;
float3 c = lerp(Dark, Light, exp(-d / 28.0)) * (1.0 + 0.22 * (s - 0.5) * exp(-d / 60.0));
return lerp(c, float3(0.80, 0.88, 0.90), 1.0 - smoothstep(0.5, 1.2, d));"""


def _w_nodes(m):
    """short names to make the nodes of material m"""
    E = lambda cls, y, **kw: sp(ML.create_material_expression(m, cls, -900, y), **kw)
    V = lambda n, y: E(unreal.MaterialExpressionVectorParameter, y, parameter_name=n)
    F = lambda n, v, y: E(unreal.MaterialExpressionScalarParameter, y, parameter_name=n, default_value=v)

    def C(y, dim, code, **src):
        ot = unreal.CustomMaterialOutputType.CMOT_FLOAT3 if dim == 3 else unreal.CustomMaterialOutputType.CMOT_FLOAT1
        cu = sp(ML.create_material_expression(m, unreal.MaterialExpressionCustom, -450, y), output_type=ot, code=code, inputs=[sp(unreal.CustomInput(), input_name=q) for q in src])
        for q, node in src.items():
            if not ML.connect_material_expressions(node, "", cu, q):
                log(u"FLAG water: %s not connected" % q)
        return cu
    return E, V, F, C


def _w_out(m, rows):
    for node, prop in rows:
        if not ML.connect_material_property(node, "", prop):
            log(u"FLAG water: %s not connected" % prop)
    ML.recompile_material(m)
    EAL.save_loaded_asset(m)
    return m


def water_top_master():
    m, fresh = new_mat("M_RealWater1")
    if not fresh:
        return m
    P = unreal.MaterialProperty
    sp(m, blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT, two_sided=True, tangent_space_normal=False)
    ssp(m, shading_model=unreal.MaterialShadingModel.MSM_THIN_TRANSLUCENT, translucency_lighting_mode=unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
    E, V, F, C = _w_nodes(m)
    pos, cam = E(unreal.MaterialExpressionWorldPosition, 0), E(unreal.MaterialExpressionCameraVectorWS, 100)
    tx = E(unreal.MaterialExpressionTextureObjectParameter, 200, parameter_name="Depth", texture=EAL.load_asset("/Engine/EngineResources/WhiteSquareTexture"))
    ssp(tx, sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    flow = F("Flow", 0.0, 300)
    dep = C(200, 1, "return One > 0.0 ? One : Texture2DSampleLevel(Tex, TexSampler, (P.xy - Mid.xy) / Size + 0.5, 0).r * 2.0;",
            P=pos, Tex=tx, Mid=V("Mid", 400), Size=F("Size", 2400.0, 500), One=F("OneDepth", 0.0, 600))
    foam = C(400, 1, _W_FOAM, P=pos, Dir=flow, Foam=F("Foam", 0.0, 700))
    body = C(500, 3, "return lerp(B, float3(0.82, 0.86, 0.87), Fo);", B=V("Body", 800), Fo=foam)
    # Snell: the way through the water is longer at flat angles (water 1.33)
    hide = C(600, 1, "float c = saturate(abs(dot(W, float3(0, 0, 1)))); float way = D / sqrt(1.0 - (1.0 - c * c) / 1.7689); return max(1.0 - exp(-Cl * way), Fo * 0.9);",
             W=cam, D=dep, Cl=F("Cloudy", 1.0, 900), Fo=foam)
    wave = C(700, 3, _W_NORMAL, P=pos, D=dep, Len=F("Len", 100.0, 1000), Slope=F("Slope", 0.05, 1100), Dir=flow)
    rough = C(800, 1, "return lerp(0.03, 0.6, Fo);", Fo=foam)
    through = C(900, 3, "return exp(-Loss.xyz * D);", Loss=V("Loss", 1200), D=dep)
    o = E(unreal.MaterialExpressionThinTranslucentMaterialOutput, 1300)
    if not ML.connect_material_expressions(through, "", o, ""):
        log(u"FLAG water: colour of the light through it not connected")
    spec = F("Mirror", 0.255, 1400)      # 0.255 = 2 % mirror straight on (water 1.33), more at flat angles by itself
    return _w_out(m, ((body, P.MP_BASE_COLOR), (hide, P.MP_OPACITY), (wave, P.MP_NORMAL), (rough, P.MP_ROUGHNESS), (spec, P.MP_SPECULAR)))


def water_cut_master():
    m, fresh = new_mat("M_RealWaterCut1")
    if not fresh:
        return m
    P = unreal.MaterialProperty
    sp(m, two_sided=True)
    E, V, F, C = _w_nodes(m)
    col = C(0, 3, _W_CUT, P=E(unreal.MaterialExpressionWorldPosition, 0), Level=F("Level", 0.0, 100), Light=V("Light", 200), Dark=V("Dark", 300))
    return _w_out(m, ((col, P.MP_BASE_COLOR), (E(unreal.MaterialExpressionConstant, 400, r=0.12), P.MP_ROUGHNESS), (E(unreal.MaterialExpressionConstant, 500, r=0.255), P.MP_SPECULAR)))


def _w_inst(name, master, vec, num, tex=None):
    n = "MI_rw_" + name
    p = GP + "/MI/" + n
    mi = EAL.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(n, GP + "/MI", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    ML.set_material_instance_parent(mi, master)
    for q, v in vec.items():
        ML.set_material_instance_vector_parameter_value(mi, q, v)
    for q, v in num.items():
        ML.set_material_instance_scalar_parameter_value(mi, q, float(v))
    if tex:
        ML.set_material_instance_texture_parameter_value(mi, "Depth", tex)
    ML.update_material_instance(mi)
    EAL.save_loaded_asset(mi)
    return mi


def water_real(name, look="calm", depth=0.0, tex=None, size_m=24.0, mid_cm=(0.0, 0.0), flow=None, **change):
    L = dict(WATER_LOOK[look], **change)
    if not depth and tex is None:
        log(u"FLAG water %s: no depth given, drawn 2 m deep" % name)
    mi = _w_inst(name, water_top_master(), {"Body": lin(L["Body"]), "Loss": unreal.LinearColor(*(tuple(L["Loss"]) + (1.0,))), "Mid": unreal.LinearColor(mid_cm[0], mid_cm[1], 0.0, 1.0)},
                 {"Cloudy": L["Cloudy"], "Slope": L["Slope"], "Len": L["Len"], "Foam": L["Foam"], "Mirror": L["Mirror"], "OneDepth": depth, "Size": size_m * 100.0, "Flow": WATER_FLOW if flow is None else flow}, tex)
    log(u"water %s: look %s, %s" % (name, look, u"%.2f m deep" % depth if depth else u"depth from the picture"))
    return mi


def water_cut(name, look, level_m):
    b = lin(WATER_LOOK[look]["Body"])
    return _w_inst(name, water_cut_master(), {"Light": unreal.LinearColor(b.r * 1.6, b.g * 1.6, b.b * 1.6, 1.0), "Dark": unreal.LinearColor(b.r * 0.55, b.g * 0.55, b.b * 0.55, 1.0)}, {"Level": level_m * 100.0})


_mat_before_water = mat


def mat(role, two=False):
    if role != "water":
        return _mat_before_water(role, two)
    key = CFG.get("site_key", "x")
    mi = water_real("site_%s_%s" % (key, WATER_USE), WATER_USE, depth=0.0 if CFG.get("site_key") else 0.7, tex="")      # "" = the picture is set below
    if CFG.get("site_key"):
        water_depth(mi, key)      # depth picture, its middle and size, from the site model
        ML.update_material_instance(mi)
        EAL.save_loaded_asset(mi)
    return mi


log(u"real water v1 loaded: look %s" % WATER_USE)
