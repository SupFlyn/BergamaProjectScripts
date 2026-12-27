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
LOOKS["soft"].update(wb2=6500.0, glass=0.35)                              # warmer than 5900
CONTRAST["plaster"] = 0.3                                   # Aras: the pattern was too strong
CAMS["hub"] = {"I4": {"pos": (25.2, 18.9, 1.6), "to": (15.5, 18.2), "lens": 20.0, "shift": 0.06, "ev": {"soft": 0.0}, "room": 2.2, "why": "reading room W01: readers at the long tables, shelves, two windows in the back wall"}}


def EXTRA_PLANTS(J, Q, put, rnd, out, dist):
    """trees and bushes on the green ground outside the west windows (additions)"""
    gr, n = GRD[0], [0, 0]
    ok = lambda p: gr.grass(p) and gr.at(p)[0] is not None if gr else out(p)
    T = [m for a in TREE_IDS for m in veg(a, LEAF_TINT)]
    B = [(m, h, lo) for m, h, lo in aras("bush")]
    spots = []
    for _ in range(4000):
        p = (rnd.uniform(-32, 7), rnd.uniform(2, 36))
        if len(spots) < 14 and ok(p) and dist(p) > 3.0 and all(math.hypot(p[0] - q[0], p[1] - q[1]) > 5.0 for q in spots):
            m = rnd.choice(T)
            b = m.get_bounding_box()
            put(m, p, real_scale(m, rnd, dist(p)), -8.0)
            spots.append(p)
            n[0] += 1
        elif n[1] < 420 and B and ok(p) and dist(p) > 0.8 and vn(p[0], p[1], 5.0, 31) > 0.42:
            m, h, lo = rnd.choice(B)
            s = rnd.uniform(0.8, 1.7) * 100.0 / h
            put(m, p, s, -lo * s, None, 1.0, None, tone_at(*p))
            n[1] += 1
    log(u"%soutside the west windows: %d trees, %d bushes (additions, not in Archicad)" % ("" if n[0] and n[1] else "FLAG ", n[0], n[1]))
    return n[1]


IN_VIEW = "I4"
S1_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_site_objects_look_v2.py")
exec(compile(open(S1_, encoding="utf-8-sig").read(), S1_, "exec"), globals())
S2_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_inside_look_v2.py")
exec(compile(open(S2_, encoding="utf-8-sig").read(), S2_, "exec"), globals())
S3_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_finer_v4.py")
exec(compile(open(S3_, encoding="utf-8-sig").read(), S3_, "exec"), globals())
RL_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_figure_looks_v1.py")
exec(compile(open(RL_, encoding="utf-8-sig").read(), RL_, "exec"), globals())
for k_ in list(globals().get("SITE_OF", {})):
    SITE_OF[k_] = str(SITE_OF[k_]).replace("river7", "river7")
CFG.update(only=["hub"], look="soft", views=["I4"], people_of="I4n", px=2277, py=1205, spp=512, tiles=3, overlap=0.1, cv=1, out=os.path.join(OUT_DIR, "nil", "f_n12"))
try:
    main()
finally:
    flush()
