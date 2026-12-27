import os
ROOT0 = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
os.environ["BGA_NORUN"] = "1"
for f_ in ("bergama_ue5_render_v1_96.py", "bergama_ue5_inside_wood_v1.py", "bergama_ue5_study_corner_v1.py"):
    SRC = os.path.join(ROOT0, "ue5_render_nil", f_)
    T_ = open(SRC, encoding="utf-8-sig").read().replace("BergamaStudentRender/1.4", "asset-fetch/1.0").replace("NANITE_MODE = 0 if ENGINE >= (5, 9) else 1", "NANITE_MODE = 0")
    exec(compile(T_, SRC, "exec"), globals())
CFG.update(px=1600, py=900, spp=256)
STUDY.update(relief=True)
STUDY.update(brick="near", relief=False)
WARM.update(at=(10.60, 13.72, 2.60), lux=60.0, r=2.5)      # 12.5 degrees off the wall seen from the middle of the picture, upper left
BLUE.update(share=0.06)
CAM.update(pos=(14.0, 12.42, 0.60), to=(14.0, 14.62), lens=50.0, shift=-0.28, fstop=5.6, focus=2.2, why="brick sample, light flat along the wall")
MAT["plaster"], CONTRAST["plaster"] = ("painted_plaster_wall", "F6F4F1", 0.30, 2.0, 1.0, 0.5, 0, 0.0), 1.0      # tint 0.85 -> 0.30, repeat 2.0 m = real size of the scan
MAT["floor_stone"], CONTRAST["floor_stone"] = ("concrete_floor_worn_001", "DAD7D2", 0.30, 3.0, 0.85, 0.5, 0, 0.0), 1.0
STUDY.update(brick=True)
STUDY.update(brick="near", relief=False)
WARM.update(at=(10.60, 13.72, 2.60), lux=60.0, r=2.5)      # 12.5 degrees off the wall seen from the middle of the picture, upper left
BLUE.update(share=0.06)
CAM.update(pos=(14.0, 12.42, 0.60), to=(14.0, 14.62), lens=50.0, shift=-0.28, fstop=5.6, focus=2.2, why="brick sample, light flat along the wall")
MAT["brick"], CONTRAST["brick"] = ("medieval_red_brick", "FFFFFF", 0.0, 2.0, 1.0, 0.5, 0, 0.0), 0.0


try:
    study_main("s2b")
except Exception as ex:
    unreal._bga_busy = False
    log(u"FLAG stopped: %s" % ex)
    raise
finally:
    flush()
