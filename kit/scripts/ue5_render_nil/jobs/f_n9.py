# minutes 120
import os, json, hashlib, urllib.request
ROOT0 = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
SRC = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_render_v1_95.py")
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
N6_VIEW = "C9"
R_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_n6_view_v3.py")
exec(compile(open(R_, encoding="utf-8").read(), R_, "exec"), globals())
RL_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_figure_looks_v1.py")
exec(compile(open(RL_, encoding="utf-8-sig").read(), RL_, "exec"), globals())
for k_ in list(globals().get("SITE_OF", {})):
    SITE_OF[k_] = str(SITE_OF[k_]).replace("river7", "river7")
CAMS["n6v122"]["C9"]["room"] = 2.9      # rooms glow a little more
FINAL = "n9"
R6_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_final_extras_v2.py")
exec(compile(open(R6_, encoding="utf-8-sig").read(), R6_, "exec"), globals())
R7_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_timber_along_v1.py")
exec(compile(open(R7_, encoding="utf-8-sig").read(), R7_, "exec"), globals())
DOTS = 25
R9_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_fine_pane_v2.py")
exec(compile(open(R9_, encoding="utf-8-sig").read(), R9_, "exec"), globals())
HERO_4K = ()      # 2k scans as in the test: graphics memory
CFG.update(only=["n6v122"], look="soft", views=["C9"], people=True, people_of="C9", px=4095, py=1247, spp=512, tiles=5, overlap=0.1, cv=1, out=os.path.join(OUT_DIR, "nil", "f_n9"))
try:
    main()
finally:
    flush()
