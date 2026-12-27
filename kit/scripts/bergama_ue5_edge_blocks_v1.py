# -*- coding: utf-8 -*-
"""Bergama Group 6: UE5 render of the stream edge section blocks.   v1, 23 Dec 2026
One picture per block: isometric view from the water corner, black cut ground, white background, path tracer.
Uses the functions, materials and board colours (board2) of bergama_ue5_render_v1_54.py, which must lie in the same folder.
Reads   cached/edge_blocks/<block>/site.glb, water.glb, people.glb, things.glb, scene.json   (made by bergama_edge_blocks_v1.py)
Writes  output/edge_blocks/<block>_iso.png, <block>_labels.json (label text + pixel), <block>_additions.txt, log.txt
Run in the Unreal Editor of the Bergama project: UnrealEditor.exe Bergama.uproject -ExecCmds="py <this file>"
Settings by environment: BGE_ONLY = block names; BGE_PX (1920), BGE_PY (1080); BGE_SPP (256); BGE_DENOISE = 1 | 0; BGE_OUT = folder
Works when the log ends with "done (ok)" and 0 FLAG lines."""
import os, sys, math, json, glob, random, time, struct, zlib

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama", "scripts")
LIB = os.path.join(HERE, "bergama_ue5_render_v1_54.py")
os.environ["BGA_NORUN"] = "1"
with open(LIB, encoding="utf-8") as f_:
    exec(compile(f_.read(), LIB, "exec"), globals())
os.environ.pop("BGA_NORUN", None)

VERSION = "edge blocks v1"
BLK_DIR = os.path.join(ROOT, *(("Assets",) if os.path.isdir(os.path.join(ROOT, "Assets", "cached", "edge_blocks")) else ()), "cached", "edge_blocks")
LOG_FILE = os.path.join(ROOT, "logs", "edge_blocks_ue5_log.txt")
SEQ_DIR = GP + "/Seq"
CFG.update({"look": "edge", "side": "out", "only": [k for k in env("BGE_ONLY", "b1_seating_steps").split(",") if k], "px": int(env("BGE_PX", "1920")), "py": int(env("BGE_PY", "1080")),
            "spp": int(env("BGE_SPP", "256")), "denoise": env("BGE_DENOISE", "1") != "0", "out": env("BGE_OUT", os.path.join(ROOT, *(("Assets",) if os.path.isdir(os.path.join(ROOT, "Assets", "output", "edge_blocks")) else ()), "output", "edge_blocks"))})

# ---- drawing choices, first values (not yet tuned on a picture)
LIGHT = {"sun_lux": 42000.0, "sun_k": 5400.0, "sun_deg": 3.0,      # sun: strength, colour, width in degrees (soft shadow edge)
         "sky_lux": 17000.0, "ev": 13.4, "white": 3.0}   # sky light; exposure (higher = darker); background = this many times paper white (more eats the thin leaves at the edge of the crowns); bergama_edge_white.py makes it pure white afterwards
LOOKS["edge"] = {"wb": 6400.0, "wb2": 6400.0, "ev1": LIGHT["ev"], "ev2": LIGHT["ev"], "glass": 0.35, "haze": 0.0}
DIST = 900.0                                                       # camera distance, m: a long lens from far away = isometric to within 2 %
MAT["step"] = MAT["terrace"]
MAT["lawn"] = MAT["lawn"][:1] + ("606C3B", 0.92) + MAT["lawn"][3:]          # calm green like the trees (coordinator 23 Dec 22:51 UTC: about 7F8C62 in the picture; C1C7BB of the board table looked frosted between the blades)
MAT["meadow"] = MAT["lawn"][:1] + ("5F6A38", 0.92) + MAT["lawn"][3:]        # grass on the river banks, a little deeper than the lawn (Aras 24 Dec: "make over here grass aswell")
MAT["rock"] = ("rock_boulder_dry", "B3B0A8", 0.45, 2.6, 1.0, 1.0, 0, 0.0)     # set boulders: scan of one big stone, not of gravel; three tones so that no two neighbours look cast
MAT["rock_warm"], MAT["rock_dark"] = MAT["rock"][:1] + ("BBB09F",) + MAT["rock"][2:], MAT["rock"][:1] + ("94938E",) + MAT["rock"][2:]
PATCH.update(lawn=0.2, ground=0.3, bank=0.35, meadow=0.35)
CONTRAST.update(lawn=0.35, ground=0.6, meadow=0.4)
MAT["cycle"], CONTRAST["cycle"] = ("concrete_floor_worn_001", "EBC8A8", 0.85, 2.0, 1.0, 0.6, 0, 0.0), 0.35      # no crack lines of the asphalt scan; board colour table kit/Data/element_pens_v7.json, 23 Dec: river and cycle path EBC8A8
MAT["wall"] = MAT["concrete"][:1] + ("C9C3BC", 0.75) + MAT["concrete"][3:]     # walls without slab joints; colour of the check drawing
MAT["bank"] = ("rock_ground_02", "8A7A60", 0.7, 3.5, 1.0, 1.0, 0, 0.0)     # steep parts of the river bed: earth with loose stones, mapped from three sides
# ---- one material per surface (Aras 24 Dec 15:44 UTC: "we cant use same material on every object ... promanade is too dark"); the building renders use the same rows
# role: scan, colour, share of the colour, tile m, roughness, relief, turn, metal | share of the scan's stains | slab cm. Seating steps and low terrace keep their row ("this ground ... look better")
for r_, row_, con_, slab_ in (
        ("quay", ("concrete_floor_worn_001", "FBF0DA", 0.95, 3.0, 1.0, 0.7, 0, 0.0), 0.30, (150.0, 50.0)),          # promenade: pale warm limestone, long slabs (the terrace stone has 120 x 60)
        ("pavers", ("concrete_floor_worn_001", "DEDEDA", 0.85, 2.0, 1.1, 1.0, 0, 0.0), 0.50, (30.0, 15.0)),         # side paths and squares: light grey small pavers
        ("kerb", ("concrete_floor_worn_001", "B4B3AF", 0.85, 2.0, 1.0, 0.8, 0, 0.0), 0.50, (0.0, 0.0)),             # kerbs: mid grey granite, no joints across
        ("asphalt", ("concrete_floor_worn_001", "A3A3A1", 0.85, 2.0, 1.0, 0.8, 0, 0.0), 0.35, (0.0, 0.0)),      # car road; the asphalt scan has long dark crack lines
        ("bridge", ("rock_tile_floor", "BBAE97", 0.65, 2.4, 1.0, 1.0, 0, 0.0), 0.80, (0.0, 0.0)),            # Uc Kemer bridge: arches and parapet, old stone
        ("bridge_road", ("concrete_floor_worn_001", "B9B3A8", 0.80, 2.0, 1.1, 1.2, 0, 0.0), 0.60, (20.0, 10.0)),    # its roadway: stone setts
        ("railing", (None, "565A5E", 1.0, 1.0, 0.45, 0.0, 0, 0.6), 1.0, (0.0, 0.0))):                               # railings: dark grey steel
    MAT[r_], CONTRAST[r_], JOINT[r_] = row_, con_, slab_
MAT["riverbed"] = ("concrete_floor_worn_001", "BFBBB3", 0.72, 3.4, 0.95, 0.8, 0, 0.0)     # Aras 24 Dec 13:51 UTC "we gonna do concrete river bed": fine, light, slightly worn; same row in the river views of the building renders
CONTRAST["riverbed"] = 0.75                                        # share of the scan's stains that stays
MAT["soil"] = ("rock_ground_02", "8E7657", 0.75, 2.5, 1.0, 1.0, 0, 0.0)      # open earth between the plants of a planted bank
MAT["cut"] = (None, "171614", 1.0, 1.0, 0.95, 0.0, 0, 0.0)
MAT["water_side"] = (None, "5F7680", 1.0, 1.0, 0.25, 0.0, 0, 0.0)  # the cut face of the water, darker blue-grey than the surface
WATER = ("475E65", "A9C0C6", "A2B6B5")                             # body colour (dark: the light on it comes from the waves), tint of the bed seen through it, colour of the old light lines
WATER_CLEAR, WATER_DEEP, WATER_REF = 0.15, 0.88, 0.22              # share of the body colour in no water and in deep water; depth (m) at which 63 % of the way is reached
WAVE = 0.55                                                        # steepness of the waves (0.55 = calm river, trial picture of 25 Dec)
RIPPLE = 0.0                                                       # light lines painted on the water: off (Aras 25 Dec: "make the waters more realistic")
# after picture 1: colour gain per plant kind, used on copies of the plant materials (folder EdgeVeg); the shared plant assets keep the values of v1_54
GREY, THROUGH = 0.45, 0.45                                           # board2 draws the greens 80 % to grey: too dull here
TINT = {"grass": (1.65, 1.95, 1.35), "grass2": (2.05, 2.10, 1.25), "grass3": (1.25, 1.65, 1.15), "tall": (1.55, 1.75, 1.10), "straw": (2.60, 2.15, 1.35), "sedge": (1.20, 1.55, 1.05), "reed": (1.45, 1.75, 1.10),
        "bush": (1.20, 1.50, 1.00), "broom": (1.60, 1.75, 1.45), "flower": (1.35, 1.35, 1.35), "fl_blue": (1.35, 1.35, 1.40), "fl_yellow": (1.40, 1.40, 1.20), "fl_white": (1.90, 1.95, 1.85)}
GREYS = {"flower": 0.0, "fl_blue": 0.0, "fl_yellow": 0.0, "fl_white": 0.70, "straw": 0.25}      # flowers keep their full colour
REED_TIP = (1.50, 1.20, 0.95)                                       # straw-coloured towards the tip
MORE = {"reed": 3, "grass": 1, "grass2": 1, "grass3": 1, "sedge": 1, "tall": 1}                          # extra turned copies of each plant: fuller crowns, denser reeds and grass
MAT["ground"] = MAT["ground"][:1] + ("8C9A68", 0.85) + MAT["ground"][3:]
PLANK = ("D3BFA9", 14.0, 1.0, 420.0)                               # deck: colour, plank width, joint, plank length (cm); planks run along the bank
_G2, _G12 = ["grass_medium_02"], ["grass_medium_01", "grass_medium_02"]
KINDS = {                                                          # plant kind of scene.json -> models (Poly Haven, aras_ = plant models Aras downloaded), width against height; tree_<species> = models of bergama_ue5_real_trees_v3.py
    "grass": (_G12, 1.0), "grass2": (_G12, 1.0), "grass3": (_G2, 1.0), "tall": (_G12, 0.55), "straw": (["grass_medium_01"], 0.6), "sedge": (_G2, 0.45), "reed": (["aras_reed"], 1.0),
    "bush": (["searsia_lucida", "shrub_02"], 1.15), "broom": (["wild_rooibos_bush"], 1.1), "shrub": (["searsia_lucida"], 1.0),
    "flower": (["periwinkle_plant"], 1.0), "fl_blue": (["flower_heliophila"], 1.0), "fl_yellow": (["celandine_01", "dandelion_01"], 1.0), "fl_white": (["flower_heliophila"], 1.0)}


SHARED_WATER = env("BGE_WATER", "own") == "shared"                   # "shared" = bergama_ue5_water_v1.py beside this script, the water of all renders
KIT_GAIN, KIT_THROUGH = 1.35, 0.5                                   # light of the leaf colours of the meadow kit; light passing through a leaf


def meadow_kit():
    """plants of bergama_meadow_kit_v1.py (written by the scene script): real leaves, one material slot per colour -> {kit_<kind>: [(mesh, height cm)]}"""
    src = os.path.join(BLK_DIR, "meadow_kit.glb")
    dst = "%s/MeadowKit/k%08x" % (GP, zlib.crc32(open(src, "rb").read()) & 0xffffffff)      # a new kit file = a new folder
    get = lambda: [m for m in (EAL.load_asset(p) for p in (EAL.list_assets(dst, recursive=True) if EAL.does_directory_exist(dst) else [])) if isinstance(m, unreal.StaticMesh)]
    if not get():
        pa = unreal.ImportAssetParameters()
        sp(pa, is_automated=True)
        unreal.InterchangeManager.get_interchange_manager_scripted().import_asset(dst, unreal.InterchangeManager.create_source_data(src), pa)
    made, out = {}, {}
    for m in sorted(get(), key=lambda q: q.get_name()):
        nanite_off(m)
        for i, sl in enumerate(m.get_editor_property("static_materials")):
            hx = re.search(r"leaf__([0-9A-Fa-f]{6})", str(sl.get_editor_property("material_slot_name")) + " " + (sl.get_editor_property("material_interface").get_name() if sl.get_editor_property("material_interface") else ""))
            if not hx:
                log(u"FLAG meadow kit %s: slot %d without a colour" % (m.get_name(), i))
                continue
            hx = hx.group(1)
            if hx not in made:
                p = GP + "/EdgeVeg/MI_kit_" + hx
                mi = EAL.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset("MI_kit_" + hx, GP + "/EdgeVeg", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
                ML.set_material_instance_parent(mi, leaf_master())
                c = lin(hx)
                ML.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(*([min(0.9, q * KIT_GAIN) for q in (c.r, c.g, c.b)] + [1.0])))
                ML.set_material_instance_vector_parameter_value(mi, "Mask", unreal.LinearColor(0, 0, 0, 1))
                for k, v in (("Through", KIT_THROUGH), ("Bark", 0.0), ("Grey", 0.0), ("Rough", 0.7), ("Patch", 0.25)):
                    ML.set_material_instance_scalar_parameter_value(mi, k, v)
                ML.update_material_instance(mi)
                EAL.save_loaded_asset(mi)
                made[hx] = mi
            m.set_material(i, made[hx])
        EAL.save_loaded_asset(m)
        b = m.get_bounding_box()
        w = re.search(r"([a-z]+)_\d+$", m.get_name().lower())
        out.setdefault("kit_" + (w.group(1) if w else m.get_name()), []).append((m, b.max.z - b.min.z))
    log(u"meadow kit: %s, %d colours" % ({k: len(v) for k, v in out.items()}, len(made)))
    return out


def real_models():
    """the project's own tree species and the reed: functions of the building renders, read from their scripts beside this one"""
    global MAKER, _TONE, toned, shutil
    import shutil
    MAKER, _TONE, toned = {}, {}, (lambda mi, k: mi)
    t = open(os.path.join(HERE, "bergama_ue5_render_v1_96.py"), encoding="utf-8-sig").read().replace("\r\n", "\n")
    a = t.index("\nGREEN = {") + 1
    exec(compile(t[a:t.index("\n}\n", a) + 3], "GREEN", "exec"), globals())
    a = t.index("\ndef aras(") + 1
    exec(compile(t[a:t.index("\n\n\n", a) + 1], "aras", "exec"), globals())
    exec(compile(open(os.path.join(HERE, "bergama_ue5_real_trees_v3.py"), encoding="utf-8-sig").read(), "real trees", "exec"), globals())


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


def plank_mat():
    """timber deck: straight planks drawn by position (world y = along the bank), thin dark joints, a light tone per plank, faint grain"""
    m, fresh = new_mat("M_EdgePlank1")
    if fresh:
        sp(m, two_sided=True)
        E = lambda cls, x, y, **kw: sp(ML.create_material_expression(m, cls, x, y), **kw)
        F = lambda n, y: E(unreal.MaterialExpressionScalarParameter, -900, y, parameter_name=n, default_value=1.0)
        cu = E(unreal.MaterialExpressionCustom, -400, 0, output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3, inputs=[sp(unreal.CustomInput(), input_name=q) for q in ("P", "N", "T", "W", "J", "L")], code=_NOISE + """
float a = P.x / W, i = floor(a), f = (a - i) * W;
float b = (P.y + ns.h(float2(i, 3.0)) * L) / L, j = floor(b), g = (b - j) * L;
float tone = 1.0 + (ns.h(float2(i, j)) - 0.5) * 0.16;
float grain = 1.0 + (ns.n(float2(P.x / 1.6, P.y / 45.0)) - 0.5) * 0.10;
float joint = (f < J || g < J * 0.7) ? 0.28 : 1.0;
return T.rgb * (abs(N.z) > 0.6 ? tone * grain * joint : 0.85);""")
        c = ML.connect_material_expressions
        ok = [c(E(unreal.MaterialExpressionWorldPosition, -900, 0), "", cu, "P"), c(E(unreal.MaterialExpressionVertexNormalWS, -900, 100), "", cu, "N"),
              c(E(unreal.MaterialExpressionVectorParameter, -900, 200, parameter_name="Tint"), "", cu, "T"), c(F("Width", 350), "", cu, "W"), c(F("Joint", 400), "", cu, "J"), c(F("Length", 450), "", cu, "L"),
              ML.connect_material_property(cu, "", unreal.MaterialProperty.MP_BASE_COLOR),
              ML.connect_material_property(E(unreal.MaterialExpressionConstant, -400, 300, r=0.75), "", unreal.MaterialProperty.MP_ROUGHNESS)]
        log(u"plank material made" if all(ok) else u"FLAG plank material: not connected %s" % ok)
        ML.recompile_material(m)
        EAL.save_loaded_asset(m)
    p = GP + "/MI/MI_EdgePlank"
    mi = EAL.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset("MI_EdgePlank", GP + "/MI", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    ML.set_material_instance_parent(mi, m)
    ML.set_material_instance_vector_parameter_value(mi, "Tint", lin(PLANK[0]))
    for q, v in zip(("Width", "Joint", "Length"), PLANK[1:]):
        ML.set_material_instance_scalar_parameter_value(mi, q, v)
    ML.update_material_instance(mi)
    EAL.save_loaded_asset(mi)
    return mi


def depth_map(key, S):
    """water depth of the block (m, 0-2 -> 0-255), from its own site.glb: highest surface under the water level per 15 cm cell -> texture"""
    with open(os.path.join(BLK_DIR, key, "site.glb"), "rb") as f:
        b = f.read()
    n = struct.unpack("<I", b[12:16])[0]
    J, o0 = json.loads(b[20:20 + n]), 28 + n
    N, size, lv = 160, S["size_m"], S["water_level"]
    Z = [[None] * N for _ in range(N)]

    def acc(i):
        a = J["accessors"][i]
        v = J["bufferViews"][a["bufferView"]]
        c = a["count"] * {"VEC3": 3, "SCALAR": 1}[a["type"]]
        return struct.unpack_from("<%d%s" % (c, {5126: "f", 5125: "I", 5123: "H", 5121: "B"}[a["componentType"]]), b, o0 + v.get("byteOffset", 0) + a.get("byteOffset", 0))
    for nd in J["nodes"]:
        if "mesh" not in nd or not re.match(r"site__(riverbed|bank|ground|lawn|rock)", nd["name"]):      # the bed, not what is built in the water
            continue
        for pr in J["meshes"][nd["mesh"]]["primitives"]:
            q = acc(pr["attributes"]["POSITION"])
            t = acc(pr["indices"])
            for i in range(0, len(t), 3):
                A, B, C = (tuple(q[3 * k:3 * k + 3]) for k in t[i:i + 3])
                d = (B[0] - A[0]) * (C[2] - A[2]) - (C[0] - A[0]) * (B[2] - A[2])
                if d > -1e-9 or min(A[1], B[1], C[1]) > lv:      # only faces that look up (not the undersides of the land)
                    continue
                g = lambda k, f: f(int((p[k] / size + 0.5) * N) for p in (A, B, C))
                for y in range(max(0, g(2, min)), min(N - 1, g(2, max)) + 1):
                    for x in range(max(0, g(0, min)), min(N - 1, g(0, max)) + 1):
                        px, pz = ((x + 0.5) / N - 0.5) * size, ((y + 0.5) / N - 0.5) * size
                        u = ((px - A[0]) * (C[2] - A[2]) - (C[0] - A[0]) * (pz - A[2])) / d
                        w = ((B[0] - A[0]) * (pz - A[2]) - (px - A[0]) * (B[2] - A[2])) / d
                        if u >= -1e-6 and w >= -1e-6 and u + w <= 1.000001:
                            h = A[1] + u * (B[1] - A[1]) + w * (C[1] - A[1])
                            if h <= lv + 0.02 and (Z[y][x] is None or h > Z[y][x]):
                                Z[y][x] = h
    D = [[None if h is None else max(0.0, lv - h) for h in row] for row in Z]
    top = max((v for r in D for v in r if v is not None), default=0.0)
    for _ in range(2):                                      # soft steps
        Q = [[[v for j in (-1, 0, 1) for i in (-1, 0, 1) for v in (D[min(N - 1, max(0, y + j))][min(N - 1, max(0, x + i))],) if v is not None] for x in range(N)] for y in range(N)]
        D = [[sum(q) / len(q) if q else None for q in row] for row in Q]
    raw = b"".join(b"\0" + bytes(min(255, int((v or 0.0) / 2.0 * 255 + 0.5)) for v in row) for row in D)
    ch = lambda k, x: struct.pack(">I", len(x)) + k + x + struct.pack(">I", zlib.crc32(k + x) & 0xffffffff)
    fp = os.path.join(BLK_DIR, key, "depth_%s.png" % key)
    with open(fp, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", N, N, 8, 0, 0, 0, 0)) + ch(b"IDAT", zlib.compress(raw)) + ch(b"IEND", b""))
    x = import_tex(fp, GP + "/EdgeVeg/Depth", "depth")
    ssp(x, compression_settings=unreal.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP, never_stream=True, mip_gen_settings=unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS,
        address_x=unreal.TextureAddress.TA_CLAMP, address_y=unreal.TextureAddress.TA_CLAMP)
    EAL.save_loaded_asset(x)
    log(u"water %s: deepest %.2f m" % (key, top))
    return x


def water_master():
    """clear water: the body colour grows with the real depth, small gentle waves"""
    m, fresh = new_mat("M_EdgeWater5")
    if not fresh:
        return m
    P = unreal.MaterialProperty
    sp(m, blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT, two_sided=True, tangent_space_normal=False)
    ssp(m, shading_model=unreal.MaterialShadingModel.MSM_THIN_TRANSLUCENT, translucency_lighting_mode=unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
    E = lambda cls, x, y, **kw: sp(ML.create_material_expression(m, cls, x, y), **kw)
    V = lambda n, h, y: E(unreal.MaterialExpressionVectorParameter, -900, y, parameter_name=n, default_value=lin(h))
    F = lambda n, v, y: E(unreal.MaterialExpressionScalarParameter, -900, y, parameter_name=n, default_value=v)
    wp = E(unreal.MaterialExpressionWorldPosition, -900, 300)
    tx = E(unreal.MaterialExpressionTextureObjectParameter, -900, 400, parameter_name="Depth", texture=EAL.load_asset("/Engine/EngineResources/WhiteSquareTexture"))
    ssp(tx, sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    cust = lambda y, ot, names, code: E(unreal.MaterialExpressionCustom, -500, y, output_type=ot, code=code, inputs=[sp(unreal.CustomInput(), input_name=q) for q in names])
    op = cust(400, unreal.CustomMaterialOutputType.CMOT_FLOAT1, ("P", "Size", "A", "B", "R", "Tex"),
              "float d = Texture2DSampleLevel(Tex, TexSampler, P.xy / Size + 0.5, 0).r * 2.0; return lerp(A, B, 1.0 - exp(-d / R));")
    no = cust(700, unreal.CustomMaterialOutputType.CMOT_FLOAT3, ("P", "K"), _NOISE + """
#define HH(q) (ns.n((q) / float2(110.0, 165.0)) * 14.0 + ns.n((q) / float2(33.0, 50.0) + 5.0) * 4.8 + ns.n((q) / float2(12.5, 18.0) + 11.0) * 1.6)
float2 q = P.xy + 18.0 * float2(ns.n(P.xy / 90.0 + 3.0), ns.n(P.xy / 90.0 + 13.0)); float e = 1.2;
float gx = (HH(q + float2(e, 0)) - HH(q - float2(e, 0))) / (2 * e), gy = (HH(q + float2(0, e)) - HH(q - float2(0, e))) / (2 * e);
return normalize(float3(-gx * K, -gy * K, 1.0));""")
    bo = cust(0, unreal.CustomMaterialOutputType.CMOT_FLOAT3, ("P", "C", "L", "K"), _NOISE + """
float w = ns.n(P.xy / float2(420.0, 520.0)) * 2.0;
float a = 0.5 + 0.5 * cos(6.2832 * (P.x / 38.0 + w + ns.n(P.xy / float2(130.0, 210.0))));
float b = 0.5 + 0.5 * cos(6.2832 * (P.x / 21.0 - w + ns.n(P.xy / float2(80.0, 120.0) + 9.0) * 0.9));
float s = pow(a, 12.0) * smoothstep(0.45, 0.95, ns.n(P.xy / float2(40.0, 85.0) + 3.0)) + 0.8 * pow(b, 8.0) * smoothstep(0.45, 0.95, ns.n(P.xy / float2(24.0, 50.0) + 17.0));
return lerp(C, L, saturate(K * s * smoothstep(0.2, 0.7, ns.n(P.xy / 420.0))));""")      # short broken crests along the river, no closed rings, in calm patches
    o = E(unreal.MaterialExpressionThinTranslucentMaterialOutput, -100, 900)
    c = ML.connect_material_expressions
    ok = [c(wp, "", op, "P"), c(F("Size", 2400.0, 450), "", op, "Size"), c(F("Clear", 0.1, 500), "", op, "A"), c(F("Deep", 0.6, 550), "", op, "B"), c(F("Ref", 0.3, 600), "", op, "R"), c(tx, "", op, "Tex"),
          c(wp, "", no, "P"), c(F("Wave", 0.5, 750), "", no, "K"), c(V("Through", "BDCDD2", 900), "", o, ""),
          c(wp, "", bo, "P"), c(V("Body", "5C7A86", 0), "", bo, "C"), c(V("Light", "A2B6B5", 100), "", bo, "L"), c(F("Ripple", 0.35, 200), "", bo, "K"), ML.connect_material_property(bo, "", P.MP_BASE_COLOR), ML.connect_material_property(op, "", P.MP_OPACITY), ML.connect_material_property(no, "", P.MP_NORMAL)]
    for prop, v in ((P.MP_ROUGHNESS, 0.05), (P.MP_SPECULAR, 0.9)):
        ok.append(ML.connect_material_property(E(unreal.MaterialExpressionConstant, -400, 100, r=v), "", prop))
    log(u"edge water material made" if all(ok) else u"FLAG edge water: not connected: %s" % [i for i, q in enumerate(ok) if not q])
    ML.recompile_material(m)
    EAL.save_loaded_asset(m)
    return m


def water_mat(key, S):
    n = "MI_water_" + key
    p = GP + "/MI/" + n
    mi = EAL.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(n, GP + "/MI", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    ML.set_material_instance_parent(mi, water_master())
    for q, h in zip(("Body", "Through", "Light"), WATER):
        ML.set_material_instance_vector_parameter_value(mi, q, lin(h))
    ML.set_material_instance_texture_parameter_value(mi, "Depth", depth_map(key, S))
    for q, v in (("Size", S["size_m"] * 100.0), ("Clear", WATER_CLEAR), ("Deep", WATER_DEEP), ("Ref", WATER_REF), ("Wave", WAVE), ("Ripple", RIPPLE)):
        ML.set_material_instance_scalar_parameter_value(mi, q, v)
    ML.update_material_instance(mi)
    EAL.save_loaded_asset(mi)
    return mi


def reed_master():
    """the leaf material with a second colour towards the tip (height above the water level)"""
    p = GP + "/M_EdgeReed1"
    if EAL.does_asset_exist(p):
        return EAL.load_asset(p)
    m = EAL.duplicate_asset(leaf_master().get_path_name().split(".")[0], p)
    E = lambda cls, y, **kw: sp(ML.create_material_expression(m, cls, 200, y), **kw)
    old = ML.get_material_property_input_node(m, unreal.MaterialProperty.MP_BASE_COLOR)
    cu = E(unreal.MaterialExpressionCustom, -200, output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3, code="return C * lerp(float3(1, 1, 1), T.rgb, smoothstep(0.15, 1.0, (P.z - Foot) / Span));",
           inputs=[sp(unreal.CustomInput(), input_name=q) for q in ("C", "P", "T", "Foot", "Span")])
    c = ML.connect_material_expressions
    ok = [old is not None and c(old, "", cu, "C"), c(E(unreal.MaterialExpressionWorldPosition, 0), "", cu, "P"), c(E(unreal.MaterialExpressionVectorParameter, 100, parameter_name="Tip"), "", cu, "T"),
          c(E(unreal.MaterialExpressionScalarParameter, 200, parameter_name="Foot"), "", cu, "Foot"), c(E(unreal.MaterialExpressionScalarParameter, 300, parameter_name="Span", default_value=130.0), "", cu, "Span"),
          ML.connect_material_property(cu, "", unreal.MaterialProperty.MP_BASE_COLOR)]
    log(u"reed material made" if all(ok) else u"FLAG reed material: not connected %s" % ok)
    ML.recompile_material(m)
    EAL.save_loaded_asset(m)
    return m


def own_plant(o, kind, aid, S):
    """copy of one shared plant material for the edge blocks, in the colours of TINT; wood stays as it is"""
    if ML.get_material_instance_scalar_parameter_value(o, "Bark") > 0.5:
        return o
    p = "%s/EdgeVeg/%s_%s" % (GP, kind, o.get_name())
    if EAL.does_asset_exist(p):
        EAL.delete_asset(p)
    mi = EAL.duplicate_asset(o.get_path_name().split(".")[0], p)
    if kind == "reed":
        ML.set_material_instance_parent(mi, reed_master())
        ML.set_material_instance_vector_parameter_value(mi, "Tip", unreal.LinearColor(*(REED_TIP + (1,))))
        ML.set_material_instance_scalar_parameter_value(mi, "Foot", S["water_level"] * 100.0)
    t = TINT.get(kind, (1.0, 1.1, 0.9))
    ML.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(t[0], t[1], t[2], 1))
    for q, v in (("Grey", GREYS.get(kind, GREY)), ("Through", THROUGH), ("Patch", {"grass": 0.2, "grass2": 0.2, "grass3": 0.2, "tall": 0.2, "reed": 0.3}.get(kind, 0.0))):
        ML.set_material_instance_scalar_parameter_value(mi, q, v)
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
    """every plant of scene.json at its place and height, drawn as a real plant model"""
    M, X, n, own = {}, {}, {}, {}
    real_models()
    kit = meadow_kit()
    for k in sorted(set(p[0] for p in S["plants"])):
        if k.startswith("tree_"):                           # mesh, height and ground line in cm
            M[k] = [(m, None, h, lo) for m, h, lo in real_tree(k[5:])]
            continue
        if k.startswith("kit_"):
            M[k] = [(m, "kit", h, 0.0) for m, h in kit.get(k, [])]
            if not M[k]:
                log(u"FLAG plant kind %s: not in the meadow kit" % k)
            continue
        M[k] = []
        for aid in KINDS[k][0]:
            if aid.startswith("aras_"):
                L = [m for m, _h, _lo in aras(aid[5:])]
            else:
                fetch_plant(aid)
                L = [m for m in veg(aid, GRASS.get(aid) or (1.0, 1.0, 1.0)) if not any(q in m.get_name().lower() for q in GRASS_SKIP)]
            # the same model in another colour (grass tones, reeds, tall grass): own material instances per kind
            M[k] += [(m, aid, m.get_bounding_box().max.z - m.get_bounding_box().min.z, 0.0) for m in L]
        top = max([q[2] for q in M[k]] or [0])
        M[k] = [q for q in M[k] if q[2] > 0.3 * top]        # no seedlings blown up to full size
        if not M[k]:
            log(u"FLAG plant kind %s: no model" % k)
    rnd = random.Random(5)
    for k, x, y, z, h, yaw, w in S["plants"]:
        if not M[k]:
            continue
        i = rnd.randrange(len(M[k])) if not k.startswith("tree_") else n.get(k, 0) % len(M[k])
        m, aid, hm, lo = M[k][i]
        b = m.get_bounding_box()
        if aid is None:                                     # tree: roots under the ground, every second one mirrored
            s = h * 100.0 / hm
            X.setdefault((k, i), []).append(unreal.Transform(unreal.Vector(x * 100, -y * 100, z * 100 - lo * s), unreal.Rotator(roll=0, pitch=0, yaw=yaw), unreal.Vector(s, -s if n.get(k, 0) % 2 else s, s)))
            n[k] = n.get(k, 0) + 1
            continue
        s = h * 100.0 / max(hm, 1.0)
        sw = s * w * (KINDS[k][1] if k in KINDS else 1.0)
        cx, cy = (b.min.x + b.max.x) / 2, (b.min.y + b.max.y) / 2
        if max(abs(cx), abs(cy)) <= 0.5 * max(b.max.x - b.min.x, b.max.y - b.min.y):
            cx = cy = 0.0                                   # stands on its own zero point
        for j in range(1 + MORE.get(k, 0)):                 # extra copies: turned, a little smaller and beside
            yw, f = yaw + 140 * j, 1.0 - 0.07 * j
            a, r = math.radians(yw), {"reed": 9.0}.get(k, 5.0) * j
            dx, dy = rnd.uniform(-r, r), rnd.uniform(-r, r)
            X.setdefault((k, i), []).append(unreal.Transform(unreal.Vector(x * 100 + dx - (cx * math.cos(a) - cy * math.sin(a)) * sw * f, -y * 100 + dy - (cx * math.sin(a) + cy * math.cos(a)) * sw * f, z * 100 - b.min.z * s * f - 1),
                                                              unreal.Rotator(roll=0, pitch=0, yaw=yw), unreal.Vector(sw * f, sw * f, s * f)))
        n[k] = n.get(k, 0) + 1
    for (k, i), xf in X.items():
        m, aid = M[k][i][:2]
        a = scatter(m, xf, "BGE_%s_%s" % (k, m.get_name()))
        if aid in (None, "kit"):
            continue
        c = a.get_components_by_class(unreal.InstancedStaticMeshComponent)[0]
        for j in range(c.get_num_materials()):
            o = c.get_material(j)
            if (k, o.get_name()) not in own:
                own[(k, o.get_name())] = own_plant(o, k, aid, S)
            c.set_material(j, own[(k, o.get_name())])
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
                    m = water_real(key, "winter", tex=depth_map(key, S), size_m=S["size_m"], Body="475E65", Mirror=0.9) if SHARED_WATER else water_mat(key, S)
                    ssp(c, cast_shadow=False)
                elif n.startswith("water__side"):
                    m = water_cut(key, "winter", S["water_level"]) if SHARED_WATER else mat("water_side")
                elif r.startswith("deck"):
                    m = plank_mat()
                elif r.startswith("glass"):                 # glass panels of the canopies
                    m = mat("glass")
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
        f.write(u"Added for the picture, not in the Archicad files:\n" + u"\n".join(u"- " + q for q in S["additions"]) + u"\nGrasses, herbs, flowers, reeds and shrubs are own models (bergama_meadow_kit_v1.py).\n")
    seq = make_seq("S_%s_iso" % key, cam)
    LES.save_current_level()
    return [(key, "iso", seq, lv)]


def main():
    del LOG[:], PASSES[:], CAM_ROWS[:]
    unreal._bga_busy = True
    log(u"UE %s, %s, colours %s, %d x %d px, %d samples, denoiser %s" % (unreal.SystemLibrary.get_engine_version(), VERSION, PAL_KEY, CFG["px"], CFG["py"], CFG["spp"], "on" if CFG["denoise"] else "off"))
    if int(unreal.SystemLibrary.get_engine_version().split(".")[1]) >= 9:       # 5.9 closes itself with Nanite ray tracing on; every mesh here has Nanite off, so the picture stays the same
        CFG["cvars"] = tuple(CFG.get("cvars", ())) + (("r.RayTracing.Nanite.Mode", 0),)
    if unreal.SystemLibrary.get_console_variable_int_value("r.RayTracing") != 1:
        raise RuntimeError(u"ray tracing is off in this project: the path tracer cannot run")
    for k in CFG["only"]:
        if os.path.isfile(os.path.join(BLK_DIR, k, "scene.json")):
            PASSES.append((k, "out", ["iso"]))
        else:
            log(u"FLAG block %s: no scene.json in %s: left out" % (k, os.path.join(BLK_DIR, k)))
    next_pass()


if SHARED_WATER:
    _t = open(os.path.join(HERE, "bergama_ue5_render_v1_96.py"), encoding="utf-8-sig").read().replace("\r\n", "\n")
    _a = _t.index("\n_NOISE_SKY = ") + 1
    exec(compile(_t[_a:min(i for i in (_t.find("\n" + q, _a) for q in ("def ", "_", "\n", "#")) if i > 0) + 1], "noise", "exec"), globals())
    exec(compile(open(os.path.join(HERE, "bergama_ue5_water_v1.py"), encoding="utf-8-sig").read(), "shared water", "exec"), globals())
if __name__ == "__main__" and not os.environ.get("BGE_NORUN"):
    guarded(main)
