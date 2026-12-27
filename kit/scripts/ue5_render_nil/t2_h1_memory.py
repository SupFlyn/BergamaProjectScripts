# minutes 120
import os, json, hashlib, urllib.request
ROOT0 = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
SRC = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_render_v1_96.py")
os.environ["BGA_NORUN"] = "1"
TXT = open(SRC, encoding="utf-8").read()
LIGHT = False
if LIGHT:                                                   # smaller scans, 1k stand-in models, own asset folder
    for a, b in (('/Game/Bergama/V146', '/Game/Bergama/V146L'), ('CFG["px"] > 1300 else 2048', 'CFG["px"] > 1300 else 1024'), ('["gltf"]["2k"]["gltf"]', '["gltf"]["1k"]["gltf"]'), ('"furniture_polyhaven")', '"furniture_polyhaven_1k")')):
        assert TXT.count(a) >= 1, a
        TXT = TXT.replace(a, b)
exec(compile(TXT, SRC, "exec"), globals())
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
R_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_river_view_v1.py")
exec(compile(open(R_, encoding="utf-8-sig").read(), R_, "exec"), globals())
HUB_SITE = "hub_river7"
HUB_VIEWS = ("T1",)
R2_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_hub_outside_v4.py")
exec(compile(open(R2_, encoding="utf-8-sig").read(), R2_, "exec"), globals())
R3_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_site_objects_look_v3.py")
exec(compile(open(R3_, encoding="utf-8-sig").read(), R3_, "exec"), globals())
R4_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_finer_v4.py")
exec(compile(open(R4_, encoding="utf-8-sig").read(), R4_, "exec"), globals())
RL_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_figure_looks_v1.py")
exec(compile(open(RL_, encoding="utf-8-sig").read(), RL_, "exec"), globals())
for k_ in list(globals().get("SITE_OF", {})):
    SITE_OF[k_] = str(SITE_OF[k_]).replace("river7", "river7")
R5_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_hub_glass_v2.py")
exec(compile(open(R5_, encoding="utf-8-sig").read(), R5_, "exec"), globals())
LIGHT_CLOTHES = ()
TINT_CLOTHES = {"rb_walk_f02": ("red", 0.423), "rb_walk_f01": ("red", 1.808), "rb_walk_m04": ("navy", 2.355)}      # people on the ramp; rb_walk_m01 wears dark red of its own
CAMS["hub"]["T1"].update({"pos": (1.5, -32.5), "eye": 1.6, "to": (34.2, 5.3), "lens": 30.0, "shift": 0.27})
CFG.update(only=["hub"], look="soft", views=["T1"], people=True, people_of="T1", px=4095, py=1969, spp=8, tiles=5, overlap=0.1, cv=1, out=os.path.join(OUT_DIR, "nil", "t2_h1_memory"))
try:
    main()
finally:
    flush()
