# minutes 30
# water diagram: test, summer block
import os, json
ROOT0 = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
SRC = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_render_v1_96.py")
os.environ["BGA_NORUN"] = "1"
exec(compile(open(SRC, encoding="utf-8").read().replace("BergamaStudentRender/1.4", "asset-fetch/1.0").replace("NANITE_MODE = 0 if ENGINE >= (5, 9) else 1", "NANITE_MODE = 0"), SRC, "exec"), globals())
for f_ in ("bergama_ue5_real_trees_v3.py", "bergama_ue5_water_diagram_v2.py"):
    if "water" in f_:
        CFG.update(px=780, py=960, spp=128, tiles=1, overlap=0.1, cv=1, out=os.path.join(OUT_DIR, "nil", "wd_t2b_58"))
    p_ = os.path.join(ROOT0, "ue5_render_nil", f_)
    exec(compile(open(p_, encoding="utf-8-sig").read(), p_, "exec"), globals())
for k_ in ("calm", "winter"):                                # second variant for water seen from above: stronger mirror, steeper waves
    WATER_LOOK[k_].update(Mirror=0.9, Slope=0.10)
WD_KEYS = ["summer"]
try:
    main()
finally:
    flush()
