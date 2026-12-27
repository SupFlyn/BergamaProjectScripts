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
M_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_masterplan_v13.py")
T_ = open(M_, encoding="utf-8").read()
K_ = 'exec(compile(open(BASE, encoding="utf-8").read(), BASE, "exec"), globals())'
assert T_.count(K_) == 1
exec(compile(T_.replace(K_, "pass").replace("TOWN = 0.88", "TOWN = 1.056"), M_, "exec"), globals())      # the render script is already loaded above
R2_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_site_objects_look_v2.py")
LAWN_FRESH = (1.0, 1.0, 1.0)      # the masterplan has its own lawn colour
SLAB_STEEP = False
exec(compile(open(R2_, encoding="utf-8").read(), R2_, "exec"), globals())
SITE = "siteair7"                                           # newer site file: its key here, see HANDOVER.md
# places found by n4cam2.py (270 places scored on the simplified site model, best ones refined): share of project area, sky, stream, hub, heritage group, no town house in the lowest quarter
VIEW["A9"] = dict(pos=(-695.1, 933.9, 130.0), to=(-348.9, 573.2, 16.4), lens=33.5, ev=-0.70, why="heritage group and stream bend under the title panel free; further back and lower")
VIEW["B9"] = dict(pos=(-669.9, 921.7, 146.6), to=(-379.9, 514.4, 4.3), lens=30.5, ev=-0.70, why="place of round 5, tilted up")
for k_ in list(globals().get("SITE_OF", {})):
    SITE_OF[k_] = str(SITE_OF[k_]).replace("river7", "river7")
VIEW["A9"] = dict(pos=(408.0, -564.0, 80.0), to=(340.0, -549.0, 56.0), lens=26.0, ev=-0.70, why="check of the middle car bridge")
VIEW["B8"] = dict(pos=(1045.0, -1187.0, 66.0), to=(1108.0, -1161.0, 41.7), lens=26.0, ev=-0.70, why="check of the east car bridge")
VIEW.pop("B9", None)      # the site picture renders every view in the list
CFG.update(only=[SITE], views=["A9", "B8"], px=960, py=551, spp=128, cv=1, out=os.path.join(OUT_DIR, "nil", "b1_bridges"))
try:
    guarded(lambda: plan("soft"))
finally:
    flush()
