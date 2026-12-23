# -*- coding: utf-8 -*-
"""Bergama Group 6: UE5 render of the stream edge section blocks.   v1, 23 Dec 2026
One picture per block: isometric view from the water corner, black cut ground, white background, path tracer.
Uses the functions, materials and board colours (board2) of bergama_ue5_render_v1_54.py, which must lie in the same folder.
Reads   cached/edge_blocks/<block>/site.glb, water.glb, people.glb, things.glb, scene.json   (made by bergama_edge_blocks_v1.py)
Writes  output/edge_blocks/<block>_iso.png, <block>_labels.json (label text + pixel), <block>_additions.txt, log.txt
Run in the Unreal Editor of the Bergama project: UnrealEditor.exe Bergama.uproject -ExecCmds="py <this file>"
Settings by environment: BGE_ONLY = block names; BGE_PX (1920), BGE_PY (1080); BGE_SPP (256); BGE_DENOISE = 1 | 0; BGE_OUT = folder
Works when the log ends with "done (ok)" and 0 FLAG lines."""
import os, sys, math, json, glob, random, time

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama", "scripts")
LIB = os.path.join(HERE, "bergama_ue5_render_v1_54.py")
os.environ["BGA_NORUN"] = "1"
with open(LIB, encoding="utf-8") as f_:
    exec(compile(f_.read(), LIB, "exec"), globals())
os.environ.pop("BGA_NORUN", None)

VERSION = "edge blocks v1"
BLK_DIR = os.path.join(ROOT, "cached", "edge_blocks")
LOG_FILE = os.path.join(ROOT, "logs", "edge_blocks_ue5_log.txt")
SEQ_DIR = GP + "/Seq"
CFG.update({"look": "edge", "side": "out", "only": [k for k in env("BGE_ONLY", "b1_seating_steps").split(",") if k], "px": int(env("BGE_PX", "1920")), "py": int(env("BGE_PY", "1080")),
            "spp": int(env("BGE_SPP", "256")), "denoise": env("BGE_DENOISE", "1") != "0", "out": env("BGE_OUT", os.path.join(ROOT, "output", "edge_blocks"))})

# ---- drawing choices, first values (not yet tuned on a picture)
LIGHT = {"sun_lux": 42000.0, "sun_k": 5400.0, "sun_deg": 3.0,      # sun: strength, colour, width in degrees (soft shadow edge)
         "sky_lux": 17000.0, "ev": 13.4, "white": 6.0}             # sky light; exposure (higher = darker); background = this many times paper white
LOOKS["edge"] = {"wb": 6400.0, "wb2": 6400.0, "ev1": LIGHT["ev"], "ev2": LIGHT["ev"], "glass": 0.35, "haze": 0.0}
DIST = 900.0                                                       # camera distance, m: a long lens from far away = isometric to within 2 %
MAT["step"] = MAT["terrace"]
MAT["lawn"] = MAT["lawn"][:1] + ("C1C7BB", 0.8) + MAT["lawn"][3:]          # board colour table kit/Data/element_pens_v7.json, 23 Dec: lawn C1C7BB, river and cycle path EBC8A8
MAT["cycle"] = MAT["cycle"][:1] + ("EBC8A8", 0.85) + MAT["cycle"][3:]
MAT["cut"] = (None, "171614", 1.0, 1.0, 0.95, 0.0, 0, 0.0)
MAT["water_side"] = (None, "6F838C", 1.0, 1.0, 0.25, 0.0, 0, 0.0)  # the cut face of the water, darker blue-grey than the surface
WATER = ("7F98A3", "B4C6CD")                                       # body colour, tint of the bed seen through it
KINDS = {                                                          # plant kind of scene.json -> free Poly Haven models, colour gain, width against height
    "grass": (list(GRASS), PAL["grass"], 1.0), "tall": (list(GRASS), (0.72, 0.70, 0.60), 0.55), "reed": (list(GRASS), (0.80, 0.76, 0.58), 0.33),
    "shrub": (list(SHRUBS), None, 1.0), "low": (list(LOW), None, 1.0), "flower": (["periwinkle_plant"], None, 1.0), "tree": (["tree_small_02", "jacaranda_tree"], LEAF_TINT, 1.0)}


def fetch_plant(aid):
    """v1: a plant model that is not in the cache is downloaded once from Poly Haven (CC0, no account)"""
    if glob.glob(os.path.join(VEG_DIR, aid, "*.fbx")):
        return
    q = _get(PH_API + "/files/" + aid)["fbx"]
    q = (q.get("2k") or q.get("1k"))["fbx"]
    for k, x in (q.get("include") or {}).items():
        _get(x["url"], os.path.join(VEG_DIR, aid, *k.split("/")))
    _get(q["url"], os.path.join(VEG_DIR, aid, os.path.basename(q["url"])))
    log(u"plant %s downloaded" % aid)


def hex_mat(name):
    """material of a node named hex__RRGGBB_roughness"""
    if name in _MI:
        return _MI[name]
    _, _, q = name.partition("hex__")
    hx, _, r = q.partition("_")
    p = GP + "/MI/MI_" + name
    mi = EAL.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset("MI_" + name, GP + "/MI", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    ML.set_material_instance_parent(mi, plain_master())
    ML.set_material_instance_vector_parameter_value(mi, "Tint", lin(hx))
    ML.set_material_instance_scalar_parameter_value(mi, "RoughX", float(re.match(r"\d+", r).group(0)) / 100.0)
    o = mi.get_editor_property("base_property_overrides")
    sp(o, override_two_sided=True, two_sided=True)
    sp(mi, base_property_overrides=o)
    ML.update_material_instance(mi)
    EAL.save_loaded_asset(mi)
    _MI[name] = mi
    return mi


def water_mat():
    p = GP + "/MI/MI_water_edge"
    mi = EAL.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset("MI_water_edge", GP + "/MI", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    ML.set_material_instance_parent(mi, water_material())
    for n, h in zip(("Body", "Through"), WATER):
        ML.set_material_instance_vector_parameter_value(mi, n, lin(h))
    ML.update_material_instance(mi)
    EAL.save_loaded_asset(mi)
    return mi


def soft_sky():
    """a drawn sky, no photo and no sun in it: brighter towards the horizon, faint clouds for the mirror picture in the water -> (cube map, lux on flat ground at intensity 1)"""
    w, h, rnd = 512, 256, random.Random(3)
    wav = [(rnd.randint(1, 7), rnd.uniform(2, 11), rnd.uniform(0, 6.283), rnd.uniform(0.3, 1.0)) for _ in range(9)]
    out, E = bytearray(b"#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y %d +X %d\n" % (h, w)), 0.0
    for y in range(h):
        el = math.pi * (0.5 - (y + 0.5) / h)
        s = max(0.0, math.sin(el))
        row = [bytearray(w) for _ in range(4)]
        for x in range(w):
            a = 2 * math.pi * x / w
            c = sum(k * math.sin(n * a + m * el * 2 + f) for n, m, f, k in wav) / 4.0
            c = 1.0 + 0.30 * max(-1.0, min(1.0, c)) * min(1.0, 3 * s)
            v = 1.25 - 0.45 * s
            rgb = [q * v * c for q in ((0.86, 0.95, 1.06) if el > 0 else (0.50, 0.49, 0.46))]
            if el > 0:
                E += sum(k * q for k, q in zip((0.2126, 0.7152, 0.0722), rgb)) * math.sin(el) * math.cos(el) * (2 * math.pi / w) * (math.pi / h)
            _, e = math.frexp(max(rgb))
            for k in range(3):
                row[k][x] = min(255, int(rgb[k] / 2.0 ** (e - 8)))
            row[3][x] = e + 128
        out += bytes([2, 2, w >> 8, w & 255])
        for k in range(4):
            for x in range(0, w, 128):
                out += bytes([128]) + row[k][x:x + 128]
    fp = os.path.join(BLK_DIR, "edge_soft_sky.hdr")
    with open(fp, "wb") as f:
        f.write(out)
    p = GP + "/Sky/edge_soft_sky"
    cube = EAL.load_asset(p) if EAL.does_asset_exist(p) else None
    if not isinstance(cube, unreal.TextureCube):
        t = unreal.AssetImportTask()
        sp(t, filename=fp, destination_path=GP + "/Sky", automated=True, save=True, replace_existing=True)
        AT.import_asset_tasks([t])
        cube = next((o for o in (EAL.load_asset(str(z)) for z in t.get_editor_property("imported_object_paths")) if isinstance(o, unreal.TextureCube)), None)
        if cube is None:
            raise RuntimeError(u"the drawn sky did not come in as a cube map")
        ssp(cube, compression_settings=unreal.TextureCompressionSettings.TC_HDR)
        EAL.save_loaded_asset(cube)
    return cube, E


def white_material():
    """background: seen by the camera only, throws no light (Is Sky)"""
    m, fresh = new_mat("M_EdgeWhite")
    if fresh:
        sp(m, two_sided=True)
        ssp(m, shading_model=unreal.MaterialShadingModel.MSM_UNLIT, is_sky=True)
        c = sp(ML.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -300, 0), parameter_name="Level", default_value=1.0)
        if not ML.connect_material_property(c, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR):
            log(u"FLAG background material not connected")
        ML.recompile_material(m)
        EAL.save_loaded_asset(m)
    p = GP + "/MI/MI_EdgeWhite"
    mi = EAL.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset("MI_EdgeWhite", GP + "/MI", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    ML.set_material_instance_parent(mi, m)
    ML.set_material_instance_scalar_parameter_value(mi, "Level", LIGHT["white"] * 1.2 * 2.0 ** LIGHT["ev"])
    ML.update_material_instance(mi)
    EAL.save_loaded_asset(mi)
    return mi


def light_and_background(S, mid):
    x, y, z = S["sun"]["to_sun_local"]
    a = spawn(unreal.DirectionalLight, (0, 0, 10000), unreal.MathLibrary.make_rot_from_x(unreal.Vector(-x, y, -z)))
    c = a.get_component_by_class(unreal.DirectionalLightComponent)
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    ssp(c, intensity=LIGHT["sun_lux"], use_temperature=True, temperature=LIGHT["sun_k"], light_source_angle=LIGHT["sun_deg"], atmosphere_sun_light=False)
    cube, E = soft_sky()
    s = spawn(unreal.SkyLight, (0, 0, 10000)).get_component_by_class(unreal.SkyLightComponent)
    s.set_mobility(unreal.ComponentMobility.MOVABLE)
    ssp(s, source_type=unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP, cubemap=cube, cubemap_resolution=256, intensity=LIGHT["sky_lux"] / E, lower_hemisphere_is_black=False)
    try:
        s.recapture_sky()
    except Exception:
        pass
    d = EAS.spawn_actor_from_object(EAL.load_asset("/Engine/BasicShapes/Sphere"), mid)
    d.set_actor_scale3d(unreal.Vector(8000, 8000, 8000))
    d.set_editor_property("tags", [unreal.Name("BGA_rig")])
    dc = d.get_component_by_class(unreal.StaticMeshComponent)
    nanite_off(dc.get_editor_property("static_mesh"))
    dc.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    ssp(dc, cast_shadow=False)
    dc.set_material(0, white_material())
    pp = spawn(unreal.PostProcessVolume)
    sp(pp, unbound=True)
    q = pp.get_editor_property("settings")
    for k, v in (("path_tracing_enable_denoiser", CFG["denoise"]), ("path_tracing_max_bounces", 16), ("path_tracing_samples_per_pixel", CFG["spp"]), ("bloom_intensity", 0.0),
                 ("vignette_intensity", 0.0), ("lens_flare_intensity", 0.0), ("film_grain_intensity", 0.0)):
        try:
            q.set_editor_property("override_" + k, True)
            q.set_editor_property(k, v)
        except Exception as ex:
            log(u"FLAG post %s: %s" % (k, str(ex)[:80]))
    sp(pp, settings=q)
    log(u"light: sun %.0f lux at %.0f deg, sky %.0f lux, EV100 %.1f" % (LIGHT["sun_lux"], S["sun"]["height_deg"], LIGHT["sky_lux"], LIGHT["ev"]))


def plants(S):
    """every plant of scene.json at its place and height, drawn as a Poly Haven model"""
    M, X, n = {}, {}, {}
    for k in sorted(set(p[0] for p in S["plants"])):
        ids, tint, w = KINDS[k]
        M[k] = []
        for aid in ids:
            fetch_plant(aid)
            t = tint or (SHRUBS.get(aid) or LOW.get(aid))[0]
            # the same model in another colour (reeds, tall grass, lawn all come from one grass model): own material instances per kind
            M[k] += [(m, aid, t) for m in veg(aid, GRASS.get(aid) or t) if not any(q in m.get_name().lower() for q in GRASS_SKIP)]
        if not M[k]:
            log(u"FLAG plant kind %s: no model" % k)
    rnd = random.Random(5)
    for k, x, y, z, h, yaw, w in S["plants"]:
        if not M[k]:
            continue
        i = rnd.randrange(len(M[k])) if k != "tree" else n.get(k, 0) % len(M[k])
        m = M[k][i][0]
        b = m.get_bounding_box()
        s = h * 100.0 / max(b.max.z - b.min.z, 1.0)
        sw = s * w * KINDS[k][2]
        cx, cy = (b.min.x + b.max.x) / 2, (b.min.y + b.max.y) / 2
        if max(abs(cx), abs(cy)) <= 0.5 * max(b.max.x - b.min.x, b.max.y - b.min.y):
            cx = cy = 0.0                                   # stands on its own zero point
        a = math.radians(yaw)
        X.setdefault((k, i), []).append(unreal.Transform(unreal.Vector(x * 100 - (cx * math.cos(a) - cy * math.sin(a)) * sw, -y * 100 - (cx * math.sin(a) + cy * math.cos(a)) * sw, z * 100 - b.min.z * s - (1 if k != "tree" else 6)),
                                                          unreal.Rotator(roll=0, pitch=0, yaw=yaw), unreal.Vector(sw, sw, s)))
        n[k] = n.get(k, 0) + 1
    for (k, i), xf in X.items():
        m, aid, t = M[k][i]
        a = scatter(m, xf, "BGE_%s_%s" % (k, m.get_name()))
        if k in ("tall", "reed"):                           # straw-green instead of lawn green
            c = a.get_components_by_class(unreal.InstancedStaticMeshComponent)[0]
            for j in range(c.get_num_materials()):
                o = c.get_material(j)
                p = "%s/Veg/MI_edge_%s_%s" % (GP, k, o.get_name())
                mi = EAL.load_asset(p) if EAL.does_asset_exist(p) else EAL.duplicate_asset(o.get_path_name().split(".")[0], p)
                ML.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(t[0], t[1], t[2], 1))
                ML.set_material_instance_scalar_parameter_value(mi, "Patch", 0.3)
                ML.update_material_instance(mi)
                EAL.save_loaded_asset(mi)
                c.set_material(j, mi)
    log(u"plants: %s" % n)


def long_lens(key, S, W, H):
    """isometric view: a very long lens from DIST metres -> (camera actor, function local point -> pixel)"""
    v = [float(q) for q in S["camera"]["view_direction_local"]]
    l = math.sqrt(sum(q * q for q in v))
    v = [q / l for q in v]
    t = S["camera"]["target_local"]
    mid = (0.0, 0.0, S["water_level"] + 0.8)                # width is true at the depth of the block's middle
    d = sum((m - q) * k for m, q, k in zip(mid, t, v))
    t = [q + d * k for q, k in zip(t, v)]
    pos = [q - DIST * k for q, k in zip(t, v)]
    f = 36.0 * DIST / S["camera"]["width_m"]
    cam = camera(key, "iso", {"pos": tuple(pos), "to": (t[0], t[1]), "lens": 100.0, "why": "section block of one river edge type"}, W, H, LIGHT["ev"])
    cam.set_actor_location_and_rotation(unreal.Vector(pos[0] * 100, -pos[1] * 100, pos[2] * 100), unreal.MathLibrary.make_rot_from_x(unreal.Vector(v[0], -v[1], v[2])), False, True)
    cc = cam.get_cine_camera_component()
    ls = cc.get_editor_property("lens_settings")
    sp(ls, min_focal_length=4.0, max_focal_length=5000.0)
    sp(cc, lens_settings=ls)
    sp(cc, current_focal_length=f)
    if abs(cc.get_editor_property("current_focal_length") - f) > 1:
        log(u"FLAG lens: asked %.0f mm, got %.0f mm" % (f, cc.get_editor_property("current_focal_length")))
    r = (v[1], -v[0], 0.0)                                  # right = view x up
    n = math.hypot(r[0], r[1])
    r = (r[0] / n, r[1] / n, 0.0)
    u = (r[1] * v[2] - r[2] * v[1], r[2] * v[0] - r[0] * v[2], r[0] * v[1] - r[1] * v[0])
    dot = lambda a, b: sum(p * q for p, q in zip(a, b))

    def pixel(p):
        q = [a - b for a, b in zip(p, pos)]
        z = dot(q, v)
        k = f / 36.0 * W / z
        return [round(W / 2 + dot(q, r) * k, 1), round(H / 2 - dot(q, u) * k, 1)]
    log(u"view %s: %.0f mm from %.0f m, picture %.1f m wide" % (key, f, DIST, S["camera"]["width_m"]))
    return cam, pixel


def build(key, look, views):
    """level of one block -> the render job (called by next_pass of the shared script)"""
    src = os.path.join(BLK_DIR, key)
    S = json.load(open(os.path.join(src, "scene.json"), encoding="utf-8"))
    lv = GP + "/Edge_" + key
    if EAL.does_asset_exist(lv):
        LES.load_level(lv)
        for a in actors():
            if type(a).__name__ not in ("WorldSettings", "Brush"):
                EAS.destroy_actor(a)
    else:
        LES.new_level(lv)
    top = GP + "/EdgeBlocks/" + key
    if EAL.does_directory_exist(top):
        EAL.delete_directory(top)
    count, miss = {}, set()
    for part in ("site", "water", "people", "things"):
        before = set(a.get_path_name() for a in actors())
        pa = unreal.ImportAssetParameters()
        sp(pa, is_automated=True)
        dest = "%s/%s_%d" % (top, part, int(time.time()))
        if unreal.InterchangeManager.get_interchange_manager_scripted().import_scene(dest, unreal.InterchangeManager.create_source_data(os.path.join(src, part + ".glb")), pa) is False:
            raise RuntimeError(u"import of %s/%s.glb failed" % (key, part))
        for a in [a for a in actors() if a.get_path_name() not in before]:
            a.set_editor_property("tags", [unreal.Name("BGE")])
            for c in a.get_components_by_class(unreal.StaticMeshComponent):
                sm = c.get_editor_property("static_mesh")
                if not sm:
                    continue
                nanite_off(sm)
                n = a.get_actor_label()
                kind, _, r = n.partition("__")
                if kind == "hex":
                    m = hex_mat(re.match(r"hex__[0-9A-Fa-f]{6}_\d+", n).group(0))
                elif n.startswith("water__top"):
                    m = water_mat()
                    ssp(c, cast_shadow=False)
                elif n.startswith("water__side"):
                    m = mat("water_side")
                else:
                    r = next((q for q in sorted(MAT, key=len, reverse=True) if r.startswith(q)), None)
                    if not r:
                        miss.add(n)
                    m = mat(r or "terrace", two=True)
                c.set_material(0, m)
                count[part] = count.get(part, 0) + 1
        EAL.save_directory(dest, only_if_is_dirty=False, recursive=True)
    if miss:
        log(u"FLAG surfaces without a material row, given terrace stone: %s" % u", ".join(sorted(miss)))
    if set(count) != {"site", "water", "people", "things"}:
        log(u"FLAG %s: parts without a mesh: %s" % (key, count))
    o, e = unreal.GameplayStatics.get_actor_array_bounds([a for a in actors("BGE") if a.get_actor_label().startswith("site__")], False)
    log(u"block %s: meshes %s; in Unreal %.2f x %.2f m, z %.2f to %.2f m" % (key, count, e.x / 50, e.y / 50, (o.z - e.z) / 100, (o.z + e.z) / 100))
    if abs(e.x / 50 - S["size_m"]) > 0.1 or abs(e.y / 50 - S["size_m"]) > 0.1 or abs((o.z - e.z) / 100 - S["base_level"]) > 0.1:
        log(u"FLAG %s: size or place in Unreal differs from scene.json (%.1f m, base %.2f)" % (key, S["size_m"], S["base_level"]))
    light_and_background(S, unreal.Vector(0, 0, S["water_level"] * 100))
    plants(S)
    W, H = CFG["px"], CFG["py"]
    cam, pixel = long_lens(key, S, W, H)
    out = CFG["out"]
    os.makedirs(out, exist_ok=True)
    json.dump({"block": key, "picture": [W, H], "season": S["season"], "centre_survey": S["centre_survey"], "labels": {k: {"text": q["text"], "pixel": pixel(q["local"]), "survey": q["survey"]} for k, q in S["labels"].items()}},
              open(os.path.join(out, key + "_labels.json"), "w", encoding="utf-8"), indent=1)
    with open(os.path.join(out, key + "_additions.txt"), "w", encoding="utf-8") as f:
        f.write(u"Added for the picture, not in the Archicad files:\n" + u"\n".join(u"- " + q for q in S["additions"]) + u"\nPlants are drawn with free Poly Haven models (CC0).\n")
    seq = make_seq("S_%s_iso" % key, cam)
    LES.save_current_level()
    return [(key, "iso", seq, lv)]


def main():
    del LOG[:], PASSES[:], CAM_ROWS[:]
    unreal._bga_busy = True
    log(u"UE %s, %s, colours %s, %d x %d px, %d samples, denoiser %s" % (unreal.SystemLibrary.get_engine_version(), VERSION, PAL_KEY, CFG["px"], CFG["py"], CFG["spp"], "on" if CFG["denoise"] else "off"))
    if unreal.SystemLibrary.get_console_variable_int_value("r.RayTracing") != 1:
        raise RuntimeError(u"ray tracing is off in this project: the path tracer cannot run")
    for k in CFG["only"]:
        if os.path.isfile(os.path.join(BLK_DIR, k, "scene.json")):
            PASSES.append((k, "out", ["iso"]))
        else:
            log(u"FLAG block %s: no scene.json in %s: left out" % (k, os.path.join(BLK_DIR, k)))
    next_pass()


if __name__ == "__main__" and not os.environ.get("BGE_NORUN"):
    guarded(main)
