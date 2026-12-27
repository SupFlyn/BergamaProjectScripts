# minutes 60
import hashlib, os
ROOT0 = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
os.environ["BGA_NORUN"] = "1"
for f_ in ("bergama_ue5_render_v1_96.py", "bergama_ue5_real_trees_v3.py", "bergama_ue5_river_bed_v1.py"):
    SRC = os.path.join(ROOT0, "ue5_render_nil", f_)
    exec(compile(open(SRC, encoding="utf-8-sig").read(), SRC, "exec"), globals())
try:
    rb_run([("up_ramps", "up", 960, 538), ("up_pools", "up", 960, 538), ("up_sills", "up", 960, 538), ("up_flow", "up", 960, 538)], "rb3_options", 128)
finally:
    flush()
