# -*- coding: utf-8 -*-
"""Bergama: writes the jobs for KernelOS-PC (Unreal 5.8.4) out of the packed ones.  v1, 25 Dec 2026.  The packed jobs stay as they are; the new ones end in _58.
Every job: Nanite.Mode 0 (Nanite is off on all meshes anyway), neutral name in downloads.  Hall: model begum_glass."""
import os, re
J = os.path.join(os.path.dirname(os.path.abspath(__file__)), "jobs")
rd = lambda n: open(os.path.join(J, n + ".py"), encoding="utf-8").read()
FIX = '.replace("BergamaStudentRender/1.4", "asset-fetch/1.0").replace("NANITE_MODE = 0 if ENGINE >= (5, 9) else 1", "NANITE_MODE = 0")'


def one(t, a, b, name):
    assert t.count(a) == 1, (name, a[:70], t.count(a))
    return t.replace(a, b)


def wr(n, t):
    compile(t, n, "exec")
    open(os.path.join(J, n + ".py"), "w", encoding="utf-8", newline="\n").write(t)
    print(n)


READ = 'TXT = open(SRC, encoding="utf-8").read()'
FIXED = 'for f_ in ("bergama_ue5_inside_wood_v1.py", "bergama_ue5_study_corner_v1.py", "bergama_ue5_inside_fixed_v1.py"):\n    P_ = os.path.join(ROOT0, "ue5_render_nil", f_)\n    exec(compile(open(P_, encoding="utf-8-sig").read(), P_, "exec"), globals())\n'
GLASS = FIXED + 'G_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_begum_glass_v1.py")\nexec(compile(open(G_, encoding="utf-8-sig").read(), G_, "exec"), globals())\n'
for n in ("la0", "la1", "la2"):
    t = one(rd(n), READ, READ + FIX, n)
    t = one(t, 'CFG.update(only=["begum_paved"]', GLASS + 'CFG.update(only=["begum_glass"]', n)
    wr(n + "_58", one(t, '"nil", "%s"' % n, '"nil", "%s_58"' % n, n))

# river: three looks of the water, one Unreal, one picture after the other
t = one(rd("p_n5"), READ, READ + FIX, "p_n5")
i = t.index("CFG.update(only=")
head, tail = t[:i], '''W_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_water_v1.py")
exec(compile(open(W_, encoding="utf-8-sig").read(), W_, "exec"), globals())
WATER_FLOW = 7.4      # measured in begum_river7_site_bed.glb: the water surface falls towards +x, axis 7.4 degrees in the level
LOOKS_W = %s
CFG.update(only=["begum_paved"], look="soft", views=["T2"], people=True, people_of="T2f", px=960, py=462, spp=128, cv=1)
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
    CFG["out"] = os.path.join(OUT_DIR, "nil", name)
    log(u"water picture %%d of %%d: %%s, look %%s, %%s, flow %%.1f" %% (k + 1, len(LOOKS_W), name, WATER_USE, WATER_LOOK[WATER_USE], WATER_FLOW))
    _next_w()


try:
    main()
finally:
    flush()
'''
wr("w1", head + tail % '[("w1_winter", "winter", {}), ("w1_calm", "calm", {}), ("w1_run", "run", {})]')
wr("w1b", head + tail % '[("w1_winter_mirror", "winter", {"Body": "475E65", "Mirror": 0.9})]')

for n in ("wd_t1", "wd_t2"):
    t = one(rd(n), 'open(SRC, encoding="utf-8").read()', 'open(SRC, encoding="utf-8").read()' + FIX, n)
    wr(n + "_58", one(t, '"nil", "%s"' % n, '"nil", "%s_58"' % n, n))

# stream edge block
for n, w, d in (("e2_test9", "own", "test9"), ("e2_test9_water", "shared", "test9_water")):
    wr(n, '''import os
ROOT0 = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
os.environ.update({"BGE_ONLY": "e2_natural_bank", "BGE_PX": "1920", "BGE_PY": "1080", "BGE_SPP": "256", "BGE_WATER": "%s", "BGE_OUT": os.path.join(ROOT0, *(("Assets",) if os.path.isdir(os.path.join(ROOT0, "Assets", "output", "edge_blocks")) else ()), "output", "edge_blocks", "%s"), "BGE_NORUN": "1"})
SRC = os.path.join(ROOT0, "scripts", "bergama_ue5_edge_blocks_v1.py")
T_ = open(SRC, encoding="utf-8").read()
A_ = "exec(compile(f_.read(), LIB, \\"exec\\"), globals())"
assert T_.count(A_) == 1
exec(compile(T_.replace(A_, A_.replace("f_.read()", "f_.read().replace(\\"BergamaStudentRender/1.4\\", \\"asset-fetch/1.0\\")")), SRC, "exec"), globals())
try:
    guarded(main)
finally:
    flush()
''' % (w, d))

t = one(rd("s1c"), 'study_main("s1c")', 'study_main("s1d")', "s1c")
t = one(t, "STUDY.update(things=True)\n", 'STUDY.update(things=True)\nCFG.update(px=1600, py=900)\nQ_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_interniq_corner_v1.py")\nexec(compile(open(Q_, encoding="utf-8-sig").read(), Q_, "exec"), globals())\n', "s1c")
wr("s1d", t)

# close cameras in the hall: I21 = C1 laid table along the glass doors, I22 = C2 glass railing on the gallery, I23 = C3 folding doors and one person from behind, I24 = C4 shelf corner
src = rd("la1_58")
src = src[:src.index("CFG.update(only=")]
CLOSE = '''CAMS["begum_glass"] = dict(CAMS["begum_glass"])
_b = CAMS["begum_glass"]["I1"]
for k_, v_ in {
        "I21": {"pos": (20.5, 7.9, 1.20), "to": (12.0, 7.5), "lens": 50.0, "shift": -0.25, "fstop": 2.0, "focus": 1.8, "why": "C1: laid table at the glass doors, looking along them"},
        "I22": {"pos": (8.6, 13.4, 4.50), "to": (14.5, 11.6), "lens": 35.0, "shift": -0.10, "fstop": 4.0, "focus": 2.5, "why": "C2: glass railing of the gallery"},
        "I23": {"pos": (14.6, 10.3, 1.45), "to": (13.3, 6.3), "lens": 40.0, "shift": -0.12, "fstop": 2.8, "focus": 2.6, "why": "C3: folding glass doors, one seated person from behind"},
        "I24": {"pos": (14.9, 10.6, 1.35), "to": (14.2, 14.5), "lens": 50.0, "shift": -0.10, "fstop": 2.0, "focus": 3.8, "why": "C4: shelf corner with the plant"}}.items():
    CAMS["begum_glass"][k_] = dict({q: _b[q] for q in ("ev", "room") if q in _b}, **v_)
_ts = table_sets


def table_sets(J, key, eyes):
    """three places laid at the table of C1 (no person sits there)"""
    _ts(J, key, eyes)
    set_table(18.70, 8.23, 0.752, random.Random(3), [{"x": 18.70 + a, "y": 8.23 + b} for a, b in ((0.6, 0.6), (0.6, -0.6), (-0.6, 0.6))])


'''
for n, v, who, px, py, spp in (("close_t", ["I21", "I22", "I24"], "I1", 640, 360, 32), ("close3_t", ["I23"], "C3", 640, 360, 32),
                               ("close", ["I21", "I22", "I24"], "I1", 1600, 900, 256), ("close3", ["I23"], "C3", 1600, 900, 256)):
    wr(n, src + CLOSE + 'CFG.update(only=["begum_glass"], look="blue", views=%r, people_of="%s", px=%d, py=%d, spp=%d, cv=1, out=os.path.join(OUT_DIR, "nil", "%s"))\ntry:\n    main()\nfinally:\n    flush()\n' % (v, who, px, py, spp, n))
# inside views of the hub and N6 (day): lamps' fill with shadows, oak, plaster, floor and leaves of the fixed look; their own light and white stay
for n in ("n3_r13_hub_hall", "n12_r5_hub_reading_room", "n10_r4_n6_lab", "n8b_r4_n6_library", "n8_r4_n6_cafe"):
    t = one(rd(n), READ, READ + FIX, n)
    o = re.search(r'OUT_DIR, "nil", "(\w+)"', t).group(1)
    sh = 'P_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_shadow_light_v1.py")\nexec(compile(open(P_, encoding="utf-8-sig").read(), P_, "exec"), globals())\nHALL = False\n'
    t = one(t, "CFG.update(only=", sh + FIXED + "FILL_KEEP = 1.8      # day views: EV100 about 9.5 needs about 450 lux of fill; 0.35 is for the evening hall (87 lux, far too dark, 25 Dec)\n" + "CFG.update(only=", n)
    wr(n + "_58", one(t, '"nil", "%s"' % o, '"nil", "%s_58"' % o, n))