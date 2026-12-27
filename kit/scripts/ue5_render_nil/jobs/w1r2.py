# minutes 120
import os, json, hashlib, urllib.request
ROOT0 = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
SRC = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_render_v1_96.py")
os.environ["BGA_NORUN"] = "1"
TXT = open(SRC, encoding="utf-8").read().replace("BergamaStudentRender/1.4", "asset-fetch/1.0").replace("NANITE_MODE = 0 if ENGINE >= (5, 9) else 1", "NANITE_MODE = 0")
LIGHT = True 
if LIGHT:                                                   # smaller scans, 1k stand-in models, own asset folder
    for a, b in (('/Game/Bergama/V146', '/Game/Bergama/V146L'), ('CFG["px"] > 1300 else 2048', 'CFG["px"] > 1300 else 1024'), ('["gltf"]["2k"]["gltf"]', '["gltf"]["1k"]["gltf"]'), ('"furniture_polyhaven")', '"furniture_polyhaven_1k")')):
        assert TXT.count(a) >= 1, a
        TXT = TXT.replace(a, b)
exec(compile(TXT, SRC, "exec"), globals())
MAKER["flower_heliophila"] = "Jenelle van Heerden, " + _PH      # Poly Haven, read from its page
RT_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_real_trees_in_views_v2.py")
exec(compile(open(RT_, encoding="utf-8-sig").read(), RT_, "exec"), globals())
bad = 0
for rel, url, md5 in json.load(open(os.path.join(UEC, "plants_list.json"))) + json.load(open(os.path.join(UEC, "plants_list_2.json"))):      # Poly Haven, CC0; checked by md5
    p = os.path.join(UEC, *rel.split("/"))
    if not os.path.isfile(p):
        d = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "asset-fetch/1.0"}), timeout=180).read()
        if hashlib.md5(d).hexdigest() != md5:
            bad += 1
            continue
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "wb").write(d)
print("plants fetched, wrong checksum:", bad)
RIVER_VIEWS = ("T2",)
R_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_river_view_v5.py")
exec(compile(open(R_, encoding="utf-8-sig").read(), R_, "exec"), globals())
R3_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_site_objects_look_v2.py")
exec(compile(open(R3_, encoding="utf-8-sig").read(), R3_, "exec"), globals())
R4_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_finer_v4.py")
exec(compile(open(R4_, encoding="utf-8-sig").read(), R4_, "exec"), globals())
RL_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_figure_looks_v1.py")
exec(compile(open(RL_, encoding="utf-8-sig").read(), RL_, "exec"), globals())
for k_ in list(globals().get("SITE_OF", {})):
    SITE_OF[k_] = str(SITE_OF[k_]).replace("river7", "river7")
CAMS["begum_paved"]["T2"].update({"pos": (67.0, -71.0), "eye": 1.6, "to": (54.4, -22.2), "lens": 31.0, "shift": -0.05})      # camera_free_v1.py: 75 % of the building free (before: 47 %)
MAT["plaster"] = (MAT["plaster"][0], "".join("%02X" % round(int(MAT["plaster"][1][i:i + 2], 16) * 0.93) for i in (0, 2, 4))) + tuple(MAT["plaster"][2:])      # white plaster in the sun a little lower
W_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_water_v1.py")
exec(compile(open(W_, encoding="utf-8-sig").read(), W_, "exec"), globals())
WATER_FLOW = 7.4      # measured in begum_river7_site_bed.glb: the water surface falls towards +x, axis 7.4 degrees in the level
LOOKS_W = [("w1r2_warm", "winter", {}), ("w1r2_winter", "winter", {}), ("w1r2_calm", "calm", {}), ("w1r2_run", "run", {})]
CFG.update(only=["begum_paved"], look="soft", views=["T2"], people=True, people_of="T2f", px=960, py=462, spp=128, cv=1)
_models0 = models_in_scene


def models_in_scene():                                       # called right before the render: every scan surface gets its colour texture set again (first run showed the default check pattern)
    n = 0
    for p in EAL.list_assets(GP + "/MI", recursive=True):
        mi = EAL.load_asset(p)
        if not isinstance(mi, unreal.MaterialInstanceConstant):
            continue
        for q in ("Col", "Nor", "Rough"):
            x = ML.get_material_instance_texture_parameter_value(mi, q)
            if x and "/Tex/" in x.get_path_name():
                ML.set_material_instance_texture_parameter_value(mi, q, x)
                n += 1
                if q == "Col" and mi.get_name().startswith(("MI_plaster", "MI_quay", "MI_timber")):
                    log(u"CHECK %s Col = %s, %s x %s px, cap %s" % (mi.get_name(), x.get_name(), x.blueprint_get_size_x(), x.blueprint_get_size_y(), x.get_editor_property("max_texture_size")))
        ML.update_material_instance(mi)
    log(u"CHECK scan textures set again: %d" % n)
    unreal.SystemLibrary.execute_console_command(world(), "Editor.AsyncAssetCompilationFinishAll")
    return _models0()

_next_w = next_pass


def next_pass():
    """the same view once for every look of the water, each in its own folder"""
    global WATER_USE
    if not globals().get("_w_rows"):
        globals()["_w_rows"] = list(PASSES) * len(LOOKS_W)
        PASSES[:] = _w_rows
    k = len(LOOKS_W) - len(PASSES)
    name, WATER_USE, change = LOOKS_W[k]
    WATER_LOOK[WATER_USE] = dict(WATER_LOOK[WATER_USE], **change)
    CFG.update(px=240, py=135, spp=16) if name.endswith("_warm") else CFG.update(px=960, py=462, spp=128)      # empty warm-up run first
    CFG["out"] = os.path.join(OUT_DIR, "nil", name)
    log(u"water picture %d of %d: %s, look %s, %s, flow %.1f" % (k + 1, len(LOOKS_W), name, WATER_USE, WATER_LOOK[WATER_USE], WATER_FLOW))
    _next_w()


try:
    main()
finally:
    flush()
