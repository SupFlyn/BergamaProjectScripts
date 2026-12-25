# -*- coding: utf-8 -*-
"""Bergama: oak of the furniture indoors: grain along each piece, also where the piece stands turned.  v1, 25 Dec 2026.  Executed after bergama_ue5_render_v1_96.py.
The scan is laid on by the place in the room; for a piece turned by 45 degrees the place is turned with it (own master material M_Scan3_p45 / _m45).
WOOD: pattern 0.8 m (half of the hall's 1.6 m; the real veneer is 1.83 m wide), contrast 0.75, relief 1.0: drawing choices."""
WOOD = {"tile": 0.8, "con": 0.75, "relief": 1.0, "rough": 0.90, "tint": "D9C08F"}      # roughness of the scan 0.53 +- 0.12 x 0.90 = about 0.37 to 0.58; colour less pink


def turned_scan(deg):
    """copy of the scan material that sees the room turned by deg around the upright axis (Unreal axes)"""
    global _HL, new_mat
    name = "M_Scan3_%s%d" % ("p" if deg > 0 else "m", abs(deg))
    keep, old = _HL, new_mat
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    pre = "float3 N0 = N; P = float3(P.x * %.6f + P.y * %.6f, -P.x * %.6f + P.y * %.6f, P.z); N = float3(N.x * %.6f + N.y * %.6f, -N.x * %.6f + N.y * %.6f, N.z);\n" % (c, s, s, c, c, s, s, c)
    _HL = {k: pre + v for k, v in keep.items()}
    end = "return normalize(N + d * NorX);"
    assert keep["nor"].count(end) == 1
    _HL["nor"] = _HL["nor"].replace(end, "return normalize(N0 + float3(d.x * %.6f - d.y * %.6f, d.x * %.6f + d.y * %.6f, d.z) * NorX);" % (c, s, s, c))
    new_mat = lambda n: old(name)
    try:
        return scan_master()
    finally:
        _HL, new_mat = keep, old


_mat_wood = mat


def mat(role, two=False):
    mi = _mat_wood(role, two)
    if role.startswith("oak_") and role[-3:] in ("p45", "m45") and not mi.get_name().endswith("done"):
        ML.set_material_instance_parent(mi, turned_scan(45 if role.endswith("p45") else -45))
        ML.update_material_instance(mi)
        EAL.save_loaded_asset(mi)
    return mi


for n_, t_ in (("oak_up", 0), ("oak_level", 1), ("oak_up_p45", 0), ("oak_level_p45", 1), ("oak_level_m45", 1)):
    MAT[n_], CONTRAST[n_] = (MAT["timber"][0], WOOD["tint"], MAT["timber"][2]) + (WOOD["tile"], WOOD["rough"], WOOD["relief"], t_, 0.0), WOOD["con"]
MAKER["planter_pot_clay"] = "Amal Kumar, " + _PH      # Poly Haven, read from its page


def shelf_oak(mesh, c):
    """the shelf model of Poly Haven is red orange: its own picture, less red and one step darker"""
    b, n = mesh.get_bounding_box(), 0
    if max(b.max.x - b.min.x, b.max.y - b.min.y) < 90:        # the white door panels keep their colour
        return
    for i, s in enumerate(mesh.get_editor_property("static_materials")):
        o = s.get_editor_property("material_interface")
        if not isinstance(o, unreal.MaterialInstanceConstant):
            continue
        p = GP + "/MI/MI_shelf_oak_%d" % i
        mi = EAL.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset("MI_shelf_oak_%d" % i, GP + "/MI", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        ML.set_material_instance_parent(mi, o)
        for q in ML.get_vector_parameter_names(mi):
            if re.search(r"base.?color", str(q), re.I) and not re.search(r"uv|offset|scale|tex", str(q), re.I):
                ML.set_material_instance_vector_parameter_value(mi, q, unreal.LinearColor(0.50, 0.72, 0.95, 1.0))
                n += 1
        ML.update_material_instance(mi)
        EAL.save_loaded_asset(mi)
        c.set_material(i, mi)
    log(u"%sshelf wood less red, %d colour values set" % ("" if n else "FLAG no colour value found: ", n))