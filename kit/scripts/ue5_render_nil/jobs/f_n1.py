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
for rel, url, md5 in json.load(open(os.path.join(UEC, "plants_list.json"))):      # Poly Haven, CC0; checked by md5
    p = os.path.join(UEC, *rel.split("/"))
    if not os.path.isfile(p):
        d = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "asset-fetch/1.0"}), timeout=180).read()
        if hashlib.md5(d).hexdigest() != md5:
            bad += 1
            continue
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "wb").write(d)
print("plants fetched, wrong checksum:", bad)
IN_VIEW = "I1"
S1_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_site_objects_look_v2.py")
exec(compile(open(S1_, encoding="utf-8-sig").read(), S1_, "exec"), globals())
S2_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_inside_look_v2.py")
exec(compile(open(S2_, encoding="utf-8-sig").read(), S2_, "exec"), globals())
S3_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_finer_v4.py")
exec(compile(open(S3_, encoding="utf-8-sig").read(), S3_, "exec"), globals())
LIGHT_CLOTHES = ("rb_chair_m01",)
RL_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_figure_looks_v1.py")
exec(compile(open(RL_, encoding="utf-8-sig").read(), RL_, "exec"), globals())
for k_ in list(globals().get("SITE_OF", {})):
    SITE_OF[k_] = str(SITE_OF[k_]).replace("river7", "river7")
HERO_4K = ()      # 2k scans as in the test: graphics memory
CFG.update(only=["begum_paved"], look="blue", views=["I1"], people_of="I1", px=2277, py=1181, spp=512, tiles=3, overlap=0.1, cv=1, out=os.path.join(OUT_DIR, "nil", "f_n1"))
try:
    main()
finally:
    flush()
