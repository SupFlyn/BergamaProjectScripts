# -*- coding: utf-8 -*-
"""Dev helper: keeps one Unreal Editor open and runs every job .py dropped in cached/bergama_ue5/dev/in (shared namespace NS).
Output of each job -> cached/bergama_ue5/dev/out/<name>.txt"""
import glob, io, os, sys, time, traceback, contextlib
import unreal
DEV = os.path.join(("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama")), *(("Assets",) if os.path.isdir(os.path.join(("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama")), "Assets", "cached", "bergama_ue5")) else ()), "cached", "bergama_ue5", "dev")
for _d in ("in", "out", "ran"):
    os.makedirs(os.path.join(DEV, _d), exist_ok=True)
NS = {"__name__": "dev"}
_T = [0.0]
_BUSY = [False]
_N, _E = [0], [0.0]


def _tick(dt):
    if _BUSY[0] or time.time() - _T[0] < 1.0:      # progress windows tick Slate inside a running job: without the flag the next job starts in it
        return
    _T[0] = time.time()
    if getattr(unreal, "_bga_busy", False) or unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem).is_rendering():
        return
    if os.environ.get("BGA_ONE") and _N[0] >= int(os.environ["BGA_ONE"]):      # a fresh Unreal for every job: graphics memory starts empty
        if time.time() - _E[0] > 12:
            unreal.SystemLibrary.quit_editor()
        return
    for f in sorted(glob.glob(os.path.join(DEV, "in", "*.py")))[:1]:
        b = os.path.basename(f)
        dst = os.path.join(DEV, "ran", b)
        os.replace(f, dst)
        o = io.StringIO()
        _BUSY[0] = True
        try:
            with contextlib.redirect_stdout(o):
                exec(compile(open(dst, encoding="utf-8-sig").read(), dst, "exec"), NS)
            o.write("\nOK\n")
        except Exception:
            o.write("\n" + traceback.format_exc())
        finally:
            _BUSY[0] = False
        with open(os.path.join(DEV, "out", b[:-3] + ".txt"), "w", encoding="utf-8") as g:
            g.write(o.getvalue())
        _T[0] = _E[0] = time.time()
        _N[0] += 1


_H = unreal.register_slate_post_tick_callback(_tick)
unreal.log("[Bergama UE5] watcher on")
