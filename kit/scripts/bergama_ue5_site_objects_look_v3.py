# -*- coding: utf-8 -*-
"""Bergama: surfaces of the site objects joined by bergama_site_objects_join_v2.py.  v3, 25 Dec 2026 (v3: tone differences of the stone courses halved).  Executed inside a job, after bergama_ue5_render_v1_96.py (and after the masterplan or view script).
Railings light warm metal, heritage muted red, benches and tables wood (by the general rules), stones stone. Colours are drawing choices."""
MAT.update({"rail_warm": (None, "D3C8B6", 1.0, 1.0, 0.62, 0.0, 0, 0.0), "pond": (None, "5F7F86", 1.0, 1.0, 0.05, 0.0, 0, 0.0)})
if "heritage" not in MAT:
    MAT["heritage"], CONTRAST["heritage"], JOINT["heritage"] = ("painted_plaster_wall", "9C6F63", 0.92, 3.0, 1.0, 0.3, 0, 0.0), 0.6, (0.0, 0.0)
MAT["heritage_roof"] = (None, "8A5E54", 1.0, 1.0, 0.9, 0.0, 0, 0.0)
MAT["heritage_light"], CONTRAST["heritage_light"], JOINT["heritage_light"] = ("painted_plaster_wall", "AE8577", 0.92, 3.0, 1.0, 0.3, 0, 0.0), 0.6, (0.0, 0.0)
for q_ in ((r"Objects", r"heritage", "heritage"), (r"Objects", r"heritage.*(roof|metal|timber)", "heritage_roof"), (r"Objects", r"heritage.*(minaret|yellow|grille|dressed)", "heritage_light"), (r"Objects", r"heritage dark opening", "dark"),
           (r"Objects", r"heritage bridge stone", "bridge"), (r"Objects", r"railing steel", "rail_warm"), (r"Objects", r"granite gray", "rock"), (r"Objects", r"marble", "facet"), (r"Objects", r"water.*pond", "pond"),
           (r"Objects", r"umbrella", "canvas"), (r"Objects", r"^m 91818dcb", "terrace"), (r"Objects", r"shading frame grey", "rail_warm")):
    SITE_RULES.insert(0, q_)
# v2: stone courses 1.20 x 0.40 m on the steep faces of the stepped terrace stone (drawing choice; before, joints lay only on level faces and the quay wall read as flat grey)
if "_HL" in globals() and "SLAB_STEEP" not in globals():
    SLAB_STEEP = True
    JOINT["terrace"] = (120.5, 60.0)                         # 120.5 = the sign for the shader: this surface has courses on steep faces too
    assert _HL["col"].count("return saturate(o);") == 1
    _HL["col"] = _HL["col"].replace("return saturate(o);", """if (abs(SlabX - 120.5) < 0.1 && abs(N.z) <= 0.7) {
float2 s4 = float2(120.0, 40.0); float2 g4 = float2(abs(N.x) > abs(N.y) ? P.y : P.x, P.z) / s4; g4.x += 0.5 * fmod(abs(floor(g4.y)), 2.0);
float2 e4 = (0.5 - abs(frac(g4) - 0.5)) * s4; float d4 = min(e4.x, e4.y); float k4 = ns.h(floor(g4)), q4 = ns.h(floor(g4) + 17.0);
o *= lerp(0.40, 1.0, smoothstep(0.4, 1.1, d4)) * lerp(0.91, 1.06, k4) * lerp(float3(1, 1, 1), float3(1.025, 1.0, 0.96), q4);
}
return saturate(o);""")
    _new_mat0 = new_mat
    new_mat = lambda name: _new_mat0("M_Scan5" if name == "M_Scan3" else name)
if "LAWN_FRESH" not in globals():                             # fresher green, less olive (coordinator 25 Dec)
    LAWN_FRESH = (0.90, 1.10, 0.92)
    for r_ in ("lawn", "meadow"):
        if r_ in MAT:
            MAT[r_] = (MAT[r_][0], "".join("%02X" % min(255, round(int(MAT[r_][1][q:q + 2], 16) * k)) for q, k in zip((0, 2, 4), LAWN_FRESH))) + tuple(MAT[r_][2:])
    GRASS = {a: (tuple(v * k for v, k in zip(g, LAWN_FRESH)) if isinstance(g, (tuple, list)) else g) for a, g in GRASS.items()}
