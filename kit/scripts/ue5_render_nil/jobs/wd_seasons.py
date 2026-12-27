# minutes 120
# water diagram: final, four season blocks
import os, json
ROOT0 = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
SRC = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_render_v1_96.py")
os.environ["BGA_NORUN"] = "1"
exec(compile(open(SRC, encoding="utf-8").read(), SRC, "exec"), globals())
for f_ in ("bergama_ue5_real_trees_v3.py", "bergama_ue5_water_diagram_v3.py"):
    if "water" in f_:
        CFG.update(px=1560, py=1920, spp=512, tiles=1, overlap=0.1, cv=1, out=os.path.join(OUT_DIR, "nil", "wd_seasons"))
    p_ = os.path.join(ROOT0, "ue5_render_nil", f_)
    exec(compile(open(p_, encoding="utf-8-sig").read(), p_, "exec"), globals())
WD_KEYS = ['winter', 'spring', 'summer', 'autumn']
try:
    main()
finally:
    flush()
