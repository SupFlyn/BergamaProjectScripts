# -*- coding: utf-8 -*-
"""Bergama: the project's own tree species with real models instead of stand-ins.  v3, 25 Dec 2026 (v3: plane with a thick common trunk and a crown as broad as high, as in the site file (median 1.05); olive denser, second variant with the trunk sunk for the smaller trees; v2: fuller crowns of plane, ash and tamarisk, built from several copies of the same model round one trunk; needles lighter).  Executed inside a job after bergama_ue5_render_v1_96.py and the view scripts.
Species of each site tree: field "species" written by tree_species_v1.py.  Leaf colours for 15 November (no orange, no red).  Heights and places stay as in the site file."""
TREES_REAL = os.path.join(UEC, "trees_real")
_W = lambda rx, col, tint=(0.9, 0.9, 0.9): (rx, col, None, True, tint, 0.0)
# slot pattern, colour picture, mask (None = solid, "A" = alpha of the colour picture, else a picture), wood, tint (linear), grey (1 = only the brightness of the picture counts, the tint is the colour)
REAL = {
    "pine": dict(file="stone_pine/stone_pine_export.FBX", maker="Stone pine by Tora2097, TurboSquid", kind="exact species", slots=(
        _W(r"stem", "stone_pine/pine_stem_diffuse2.jpg", (1.0, 0.86, 0.74)), (r"needle", "stone_pine/pine_needles.jpg", "stone_pine/pine_needles.jpg", False, (0.105, 0.165, 0.055), 1.0))),
    "ash": dict(file="ash/Green Ash-vray.FBX", maker="Green Ash by PANDORA-Land, CGTrader", kind="same genus", slots=(
        _W(r"bark", "ash/map/Map/GreenAshBark.jpg"), _W(r"cap", "ash/map/Map/Cap.jpg"),
        (r"leaf2", "ash/map/Map/GreenAshLeaf2.jpg", "ash/map/Map/GreenAshLeaf2_Opacity.jpg", False, (2.2, 1.5, 2.0), 0.0), (r"leaf3", "ash/map/Map/GreenAshLeaf3.jpg", "ash/map/Map/GreenAshLeaf3_Opacity.jpg", False, (1.75, 1.42, 3.0), 0.0))),
    "olive": dict(file="olive/source/OliveTree2.glb", maker="Olive Tree Portugal by CeDRI, CC BY 4.0", kind="exact species", slots=(
        (r"singleleaf", "olive/textures/AfricanOliveSingleLeaf_Diffuse-AfricanOliveSingleLeaf_Diffus.png", "A", False, (0.95, 0.85, 1.0), 0.2), (r"leaf", "olive/textures/AfricanOliveLeaf_Diffuse-AfricanOliveLeaf_Diffuse_8.png", "A", False, (0.72, 0.8, 0.85), 0.35),
        _W(r"nodules", "olive/textures/AfricanOliveBark_Nodules_Diffuse_4.png"), _W(r"cap", "olive/textures/Cap_02_Diffuse_1.png"), _W(r"bark", "olive/textures/OliveBark_3.png"))),
    "plane": dict(file="plane/source/Platano-Tree.fbx", maker="Platano Tree by rodrigogelmi, CC BY 4.0", kind="plane bark, leaves of maple shape", slots=(
        _W(r"trunk", "plane/textures/platano-trunk_C.jpg"), (r"treetop", "plane/textures/treetop-platano_C.jpg", "plane/textures/treetop-platano_M.jpg", False, (0.62, 0.74, 0.2), 1.0), (r"leaf", "plane/textures/leafs-platano_C.jpg", "plane/textures/leafs-platano_M.jpg", False, (0.52, 0.62, 0.17), 1.0))),
    "willow": dict(file="willow/model/SilverWillow/SM_SilverWillow.fbx", maker="Silver willow (Salix mucronata) by intice184, CC BY 4.0", kind="same genus", slots=(
        _W(r"bark", "willow/model/SilverWillow/Textures/Bark_SilverWillow_Col.png"), (r"branch", "willow/model/SilverWillow/Textures/Branch_Willow_Col.png", "A", False, (0.75, 0.9, 0.55), 0.0))),
}
MAKER.update({"real_" + k: v["maker"] + " (" + v["kind"] + ")" for k, v in REAL.items()})


def tree_parts(s_):
    """[(mesh, height above the ground line cm, 0)] of one species; the ground line is the zero of the model, roots below it stay in the ground"""
    if s_ == "tamarisk":
        return aras("tamarisk")
    R, dst, out = REAL[s_], GP + "/Veg/real_" + s_, []
    src = os.path.join(TREES_REAL, *R["file"].split("/"))
    get = lambda: [m for m in (EAL.load_asset(p) for p in (EAL.list_assets(dst, recursive=True) if EAL.does_directory_exist(dst) else [])) if isinstance(m, unreal.StaticMesh)]
    if not get():
        if src.endswith(".glb"):
            pa = unreal.ImportAssetParameters()
            sp(pa, is_automated=True)
            unreal.InterchangeManager.get_interchange_manager_scripted().import_asset(dst, unreal.InterchangeManager.create_source_data(src), pa)
        else:
            q = unreal.AssetImportTask()
            ui = unreal.FbxImportUI()                       # the plane file holds an animation: without this it comes in as a moving figure
            sp(ui, import_mesh=True, import_as_skeletal=False, import_animations=False, import_materials=True, import_textures=False, automated_import_should_detect_type=False,
               mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH, original_import_type=unreal.FBXImportType.FBXIT_STATIC_MESH)
            sp(ui.get_editor_property("static_mesh_import_data"), combine_meshes=False, build_nanite=False, generate_lightmap_u_vs=False, auto_generate_collision=False)
            if EAL.does_directory_exist(dst):               # what an earlier try left there (only files of this import)
                EAL.delete_directory(dst)
            sp(q, filename=src, destination_path=dst, automated=True, save=True, replace_existing=True, options=ui, factory=unreal.FbxFactory())
            AT.import_asset_tasks([q])
        EAL.save_directory(dst, only_if_is_dirty=False, recursive=True)
    made = {}
    for m in get():
        nanite_off(m)
        names = [str(s.get_editor_property("material_slot_name")).lower() for s in m.get_editor_property("static_materials")]
        for i, nm in enumerate(names):
            row = next((q for q in R["slots"] if re.search(q[0], nm)), None)
            if not row:
                log(u"FLAG tree %s: no picture for the slot %s of %s" % (s_, nm, m.get_name()))
                continue
            if row[0] not in made:
                an = "MI_real_%s_%s" % (s_, row[0])
                p = GP + "/Veg/" + an
                mi = EAL.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(an, GP + "/Veg", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
                ML.set_material_instance_parent(mi, leaf_master())
                ML.set_material_instance_texture_parameter_value(mi, "Col", veg_tex("real", os.path.join(TREES_REAL, *row[1].split("/")), "col"))
                if row[2] and row[2] != "A":
                    f = os.path.join(TREES_REAL, *row[2].split("/"))
                    ML.set_material_instance_texture_parameter_value(mi, "Alpha", real_mask(f))
                wood = row[3]
                ML.set_material_instance_vector_parameter_value(mi, "Mask", unreal.LinearColor(*((0, 0, 0, 1) if not row[2] else (0, 0, 1, 0) if row[2] == "A" else (1, 0, 0, 0))))
                ML.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(*(row[4] + (1,))))
                for k, v in (("Through", 0.0 if wood else PAL["through"]), ("Bark", 0.0), ("Grey", row[5]), ("Rough", 0.9 if wood else 0.6), ("Patch", 0.0)):
                    ML.set_material_instance_scalar_parameter_value(mi, k, v)
                ML.update_material_instance(mi)
                EAL.save_loaded_asset(mi)
                made[row[0]] = mi
            m.set_material(i, made[row[0]])
        EAL.save_loaded_asset(m)
        b = m.get_bounding_box()
        out.append((m, max(b.max.z, 0.01), 0.0))
        log(u"tree %s: %s, %.2f m above its zero, %.2f m below, crown %.2f x %.2f m, middle at %.1f, %.1f m, %d triangles, slots %s" % (
            s_, m.get_name(), b.max.z / 100, -b.min.z / 100, (b.max.x - b.min.x) / 100, (b.max.y - b.min.y) / 100, (b.max.x + b.min.x) / 200, (b.max.y + b.min.y) / 200, m.get_num_triangles(0), names))
    if not out:
        raise RuntimeError(u"tree %s: no mesh from %s" % (s_, src))
    return out


# fuller crowns (drawing choice): variants of a tree, each a list of (part number, size, turn deg, lean deg, start above the ground as a share of the part's height)
TREE_FULL = {
    "plane": ((("T", 1.0, 0, 0, 0.0), (0, 0.74, 20, 2, 0.18), (0, 0.78, 75, 25, 0.17), (0, 0.72, 147, 30, 0.15), (0, 0.76, 219, 26, 0.18), (0, 0.73, 291, 31, 0.16), (0, 0.75, 3, 28, 0.15)),
              (("T", 1.0, 130, 0, 0.0), (0, 0.73, 200, 4, 0.18), (0, 0.74, 40, 29, 0.16), (0, 0.78, 112, 24, 0.18), (0, 0.71, 184, 32, 0.15), (0, 0.76, 256, 26, 0.17), (0, 0.73, 328, 30, 0.16))),
    "olive": (((0, 1.0, 0, 0, 0.0), (0, 0.94, 137, 0, 0.0)), ((0, 1.0, 60, 0, -0.21), (0, 0.95, 205, 0, -0.20))),
    "ash": (((0, 1.0, 0, 0, 0.0), (2, 0.95, 90, 0, 0.0)), ((4, 1.0, 0, 0, 0.0), (3, 0.98, 130, 0, 0.0))),
    "tamarisk": (((0, 1.0, 0, 0, 0.0), (0, 0.92, 125, 10, 0.0), (0, 0.85, 245, 13, 0.0)),),
}
MAKER["real_tamarisk_full"] = "French tamarisk by PlantCatalog, CC BY 4.0 (same genus)"
for k_ in ("plane", "ash", "olive"):
    MAKER["real_%s_full" % k_] = MAKER["real_" + k_] + ", several copies in one crown"


def tree_foot(m):
    """middle of the trunk at the ground (cm), from the lowest points of the wood"""
    names = [str(s.get_editor_property("material_slot_name")).lower() for s in m.get_editor_property("static_materials")]
    b, P = m.get_bounding_box(), []
    for k in range(m.get_num_sections(0)):
        if k < len(names) and re.search(r"bark|trunk|stem", names[k]):
            V = unreal.ProceduralMeshLibrary.get_section_from_static_mesh(m, 0, k)[0]
            P += [(v.x, v.y) for v in V if v.z < b.min.z + 0.04 * (b.max.z - b.min.z)]
    if not P:
        log(u"FLAG foot of %s not found: its zero point is used" % m.get_name())
        return 0.0, 0.0
    return (min(p[0] for p in P) + max(p[0] for p in P)) / 2, (min(p[1] for p in P) + max(p[1] for p in P)) / 2


def plane_trunk():
    dst = GP + "/Veg/real_plane_trunk"
    get = lambda: [m for m in (EAL.load_asset(p) for p in (EAL.list_assets(dst, recursive=True) if EAL.does_directory_exist(dst) else [])) if isinstance(m, unreal.StaticMesh)]
    if not get():
        pa = unreal.ImportAssetParameters()
        sp(pa, is_automated=True)
        unreal.InterchangeManager.get_interchange_manager_scripted().import_asset(dst, unreal.InterchangeManager.create_source_data(os.path.join(TREES_REAL, "plane_trunk", "plane_trunk.glb")), pa)
    m = get()[0]
    nanite_off(m)
    m.set_material(0, EAL.load_asset(GP + "/Veg/MI_real_plane_trunk"))
    EAL.save_loaded_asset(m)
    return m


def real_tree(s_):
    """meshes of one species, ready to plant: [(mesh, height cm above the ground, height of the ground line in the mesh cm)]"""
    if "real_" + s_ in _VEG:
        return _VEG["real_" + s_]
    P = tree_parts(s_)
    if s_ not in TREE_FULL:
        _VEG["real_" + s_] = P
        return P
    dst, out = "%s/Veg/real_%s_full" % (GP, s_), []
    P = sorted(P, key=lambda q: q[0].get_name())
    ES = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    for n, V in enumerate(TREE_FULL[s_]):
        p = "%s/SM_T4_%s_%d" % (dst, s_, n + 1)      # Unreal puts SM_ before the name of a merged mesh
        if not EAL.does_asset_exist(p):
            A = []
            for i, size, yaw, lean, up in V:
                m, h, lo = (plane_trunk(), 639.0, 0.0) if i == "T" else P[i % len(P)]
                a = spawn(unreal.StaticMeshActor, (0, 0, 0), None, "BGA_env")
                a.get_component_by_class(unreal.StaticMeshComponent).set_mobility(unreal.ComponentMobility.MOVABLE)
                a.get_component_by_class(unreal.StaticMeshComponent).set_static_mesh(m)
                R = unreal.MathLibrary.compose_rotators(unreal.Rotator(roll=0, pitch=0, yaw=yaw), unreal.Rotator(roll=lean * math.cos(math.radians(yaw)), pitch=lean * math.sin(math.radians(yaw)), yaw=0))
                fx, fy = (0.0, 0.0) if i == "T" else tree_foot(m)
                q = unreal.MathLibrary.greater_greater_vector_rotator(unreal.Vector(fx * size, fy * size, lo * size), R)
                a.set_actor_rotation(R, False)
                a.set_actor_scale3d(unreal.Vector(size, size, size))
                a.set_actor_location(unreal.Vector(-q.x, -q.y, up * h - q.z), False, True)
                A.append(a)
            o = unreal.MergeStaticMeshActorsOptions()
            sp(o, base_package_name=p.replace("SM_T4_", "T4_"), destroy_source_actors=False, spawn_merged_actor=False)
            ms = o.get_editor_property("mesh_merging_settings")
            sp(ms, merge_materials=False)
            piv = [q for q in dir(ms) if "pivot" in q.lower()]
            log(u"merge settings about the pivot: %s" % [(q, str(ms.get_editor_property(q))) for q in piv])
            for q in piv:
                v = ms.get_editor_property(q)
                if isinstance(v, bool):
                    ms.set_editor_property(q, "zero" in q.lower() or v)
                elif isinstance(v, unreal.EnumBase):
                    z = [e for e in type(v) if re.search(r"zero|origin", e.name.lower())]
                    log(u"  %s: choices %s" % (q, [e.name for e in type(v)]))
                    if z:
                        ms.set_editor_property(q, z[0])
            sp(o, mesh_merging_settings=ms)
            ES.merge_static_mesh_actors(A, o)
            for a in A:
                EAS.destroy_actor(a)
        m = EAL.load_asset(p)
        if not m:
            raise RuntimeError(u"full crown %s not made" % p)
        nanite_off(m)
        EAL.save_loaded_asset(m)
        b = m.get_bounding_box()
        out.append((m, b.max.z, 0.0))
        log(u"full crown %s %d: %d copies, %.2f m high, %.2f x %.2f m wide, %d triangles" % (s_, n + 1, len(V), b.max.z / 100, (b.max.x - b.min.x) / 100, (b.max.y - b.min.y) / 100, m.get_num_triangles(0)))
    _VEG["real_" + s_] = out
    return out

def real_mask(f):
    """mask picture under its own name: the needles use one file as colour and as mask"""
    n = "mask_" + re.sub(r"\W", "_", os.path.splitext(os.path.basename(f))[0])
    p = "%s/Veg/Tex/%s" % (GP, n)
    if not EAL.does_asset_exist(p):
        g = os.path.join(TREES_REAL, "masks", n + os.path.splitext(f)[1])
        os.makedirs(os.path.dirname(g), exist_ok=True)
        shutil.copy2(f, g)
        return veg_tex("real", g, "alpha")
    return EAL.load_asset(p)


_toned0 = toned


def toned(mi, k):
    if not mi or not mi.get_name().startswith("MI_real_"):
        return _toned0(mi, k)
    if ML.get_material_instance_scalar_parameter_value(mi, "Through") <= 0:
        return mi
    n = "%s_t%d" % (mi.get_name(), k)
    if n not in _TONE:
        p = GP + "/Veg/" + n
        q = EAL.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(n, GP + "/Veg", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        ML.set_material_instance_parent(q, mi)
        w, g = ML.get_material_instance_vector_parameter_value(mi, "Tint"), ((1, 1, 1), (1.10, 1.02, 0.95), (0.88, 0.94, 0.98))[k % 3]
        ML.set_material_instance_vector_parameter_value(q, "Tint", unreal.LinearColor(w.r * g[0], w.g * g[1], w.b * g[2], 1))
        ML.update_material_instance(q)
        EAL.save_loaded_asset(q)
        _TONE[n] = q
    return _TONE[n]