# -*- coding: utf-8 -*-
"""Bergama: only the figures in JACKETS get the lighter upper clothes of bergama_ue5_finer_v4.py; everything else of the picture stays as it was.  v2, 25 Dec 2026 (v1 also coloured the hips and thighs).  Executed inside a job just before the picture starts."""
_keep = (people, table_sets, set_table)
LIGHT_CLOTHES = JACKETS
F4_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_finer_v4.py")
_t = open(F4_, encoding="utf-8-sig").read()
for _a, _b in (("float up = smoothstep(58.0, 68.0, W.z - 0.0);", "float up = smoothstep(58.0, 68.0, W.z - 0.0) * smoothstep(0.02, 0.055, dot(C, float3(0.30, 0.59, 0.11)));"), ('"M_Fig3_" if', '"M_Fig5_" if'), ('"_light3" if', '"_light5" if')):      # v2: dark trousers keep their colour, only the light cloth of the jacket changes
    assert _t.count(_a) == 1, _a
    _t = _t.replace(_a, _b)
exec(compile(_t, F4_, "exec"), globals())
_plain_people, table_sets, set_table = _keep


def people(key, views):
    _plain_people(key, views)
    n = 0
    for a in EAS.get_all_level_actors():
        if a.get_actor_label() in ["BGA_person_" + j for j in JACKETS]:
            c = a.get_component_by_class(unreal.InstancedStaticMeshComponent)
            for i in range(c.get_num_materials()):
                s = c.get_material(i).get_name()
                mi = figure_instance(a.get_actor_label()[len("BGA_person_"):], s, "cloth") if s.endswith("_body") else None
                if mi:
                    c.set_material(i, mi)
                    n += 1
    log(u"%slighter jackets: %d of %d" % ("" if n == len(JACKETS) else "FLAG ", n, len(JACKETS)))