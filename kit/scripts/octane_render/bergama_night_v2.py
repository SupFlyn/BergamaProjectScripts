# -*- coding: utf-8 -*-
"""Bergama: the river pictures with the render library and the reworked river, one after another, on Aras's laptop.  v2, 28 Dec 2026.  Start it again and it goes on where it stopped.
Run     "<Blender folder>\\5.3\\python\\bin\\python.exe" bergama_night_v2.py "<Blender folder>\\blender.exe" [names of steps, only these; or one beginning with *, e.g. h*]
Needs   OctaneServer open and signed in; Downloads\\Bergama\\Assets\\cached (edge_blocks, bergama_ue5, render_library_kit); no Archicad beside it (Aras 27 Dec)
Writes  Assets/output/bergama_octane/library_run/ : NIGHT_LOG.txt, one log per step, done/<step>.txt;  finished pictures in output/PNG/
Works when the last line of NIGHT_LOG.txt is "ALL DONE"; a failed step is a FLAG line, the steps that don't need it go on."""
import ctypes, glob, os, shutil, socket, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = (os.environ.get("BGA_ASSETS") or os.path.join(os.path.expanduser("~"), "Downloads", "Bergama", "Assets"))
O = os.path.join(ROOT, "output", "bergama_octane")
N, PNG = os.path.join(O, "library_run"), os.path.join(os.path.dirname(ROOT), "output", "PNG")
UE = os.path.join(os.path.dirname(ROOT), "Unreal", "Project Files", "scripts", "bergama_ue5_edge_blocks_v1.py")
BLENDER, ONLY = sys.argv[1], sys.argv[2:]
WIN = os.name == "nt"
for d in (os.path.join(N, "done"), os.path.join(N, "logs"), PNG):
    os.makedirs(d, exist_ok=True)


def log(x):
    x = time.strftime("%d %b %H:%M:%S ") + str(x)
    print(x, flush=True)
    open(os.path.join(N, "NIGHT_LOG.txt"), "a", encoding="utf-8").write(x + "\n")


def free_gb():
    if not WIN:
        return 99.0
    class M(ctypes.Structure):
        _fields_ = [("n", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(q, ctypes.c_ulonglong) for q in "abcdefg"]
    m = M(); m.n = ctypes.sizeof(M)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.b / 2 ** 30


def cpu_s(p):
    """processor seconds used by a running step"""
    if not WIN:
        return time.time()
    t = [ctypes.c_ulonglong() for _ in range(4)]
    ctypes.windll.kernel32.GetProcessTimes(ctypes.c_void_p(int(p._handle)), *[ctypes.byref(q) for q in t])
    return (t[2].value + t[3].value) / 1e7


def card():
    """use of the graphics card in per cent, 100 when it can't be read"""
    try:
        r = subprocess.run(["nvidia-smi", "--query-gpu=utilization.gpu", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=20, creationflags=0x08000000 if WIN else 0)
        return int(r.stdout.split()[0])
    except Exception:
        return 100


def server():
    try:
        socket.create_connection(("127.0.0.1", 50051), 3).close()
        return True
    except OSError:
        return "BGA_NO_SERVER" in os.environ


def plain(script, *a):
    return ["--background", "--factory-startup", "--python", os.path.join(HERE, "bergama_run_in_blender_v1.py"), "--", script, *a]


def octane(script, *a):
    return ["--background", "--python", os.path.join(HERE, script), "--", *a]


# name, needs, kind, arguments, result file (must be new), most minutes, picture for the project
STEPS = []


def step(name, needs, kind, args, result, minutes, picture=False):
    STEPS.append(dict(name=name, needs=needs, kind=kind, args=args, result=os.path.join(O, result) if not os.path.isabs(result) else result, minutes=minutes, picture=picture))


def block(b, s, liquid=None, redo=False, x1="14"):
    W, B = "water/" + b, "blocks/" + b
    step(s + "_bake", [], "plain", plain("bergama_block_bake_v5.py", b, UE), os.path.join(ROOT, "cached", "bergama_octane", "blocks", b, "bake.json"), 30)
    slabs = os.path.join(ROOT, "cached", "edge_blocks", b)
    step(s + "_stones", [], "system", [os.path.join(HERE, "bergama_stones_3d_v1.py"), slabs], os.path.join(slabs, "stones.glb"), 10)      # masonry and slabs as 3D blocks; the Python of the computer, because shapely is missing in Blender's
    if s == "b1":
        step(s + "_test", [s + "_bake"], "octane", octane("bergama_octane_blocks_v5.py", b, "test"), B + "_test.npy", 40)
        step(s + "_test_picture", [s + "_test"], "plain", plain("bergama_block_tone_v4.py", b, "test"), B + "_test.png", 10, True)
    step(s + "_final", [s + "_bake", s + "_stones"], "octane", octane("bergama_octane_blocks_v5.py", b, "final"), B + "_final.npy", 90)
    step(s + "_final_picture", [s + "_final"], "plain", plain("bergama_block_tone_v4.py", b, "final"), B + "_final.png", 10)
    w = "_water"
    if redo or liquid:                                     # corrected ground data, 27 Dec
        step(s + "_prep", [], "direct", ["--background", "--factory-startup", "--python", os.path.join(HERE, "bergama_water_v7_prep_v1.py"), "--", b], W + "_bed.npy", 20)
    if redo:
        w = "_water2"
        step(s + "_even", [s + "_prep"], "plain", plain("bergama_water_even_current_v1.py", b), os.path.join(ROOT, "cached", "bergama_octane", "liquid", b + "_even.npz"), 20)
        step(s + "_waves", [s + "_even"], "plain", plain("bergama_water_waves_v1.py", b, "even", "10"), W + "_V7_surface.npz", 90)
    if liquid:
        step(s + "_liquid", [s + "_prep"], "liquid", ["--background", "--factory-startup", "--python", os.path.join(HERE, "bergama_water_liquid_v1.py"), "--", b, "fine", ".055", "150"], os.path.join(ROOT, "cached", "bergama_octane", "liquid", b + "_fine.npz"), 240)
        STEPS[-1]["env"] = {"LIQ_X0": liquid, "LIQ_X1": x1, "LIQ_NOMESH": "1"}
        step(s + "_waves", [s + "_liquid"], "plain", plain("bergama_water_waves_v1.py", b, "fine", "10"), W + "_V7_surface.npz", 90)
    step(s + w, [s + "_final"] + ([s + "_waves"] if liquid or redo else []), "octane", octane("bergama_octane_water_v4.py", b, "V7-full"), W + "_V7-full_mask.npy", 120)
    step(s + w + "_picture", [s + w, s + "_final_picture"], "plain", plain("bergama_water_tone_v2.py", b, "V7-full", "0.6"), W + "_V7-full.png", 10, True)


block("h_old_bridge", "h", "-11.22", x1="8.8")          # first test of 28 Dec: old bridge
block("e2_natural_bank", "e2", "-6.46")
block("e1_reed_bank", "e1", "-1.015")
block("a_low_terrace", "a", "-2.005")
block("f1_timber_deck", "f1", "2.505")
block("d1_gravel_promenade", "d1", "-1.51")
block("b1_seating_steps", "b1", redo=True)
block("d2_high_seating", "d2", redo=True)
block("i2_seat_reeds", "i2", redo=True)
block("i1_lawn_seats", "i1", redo=True)
block("c1_quay_promenade", "c1", redo=True)
block("j_road_wall", "j", redo=True)
block("g_inlet", "g", redo=True)
for s_, b_ in (("c1", "c1_quay_promenade"), ("j", "j_road_wall")):      # ripples also in the mirror of the deck and the wall
    step(s_ + "_open", [s_ + "_water2"], "octane", octane("bergama_octane_water_v4.py", b_, "V7-full", "open"), "water/%s_V7-full_open.npy" % b_, 60)
    step(s_ + "_open_picture", [s_ + "_open", s_ + "_final_picture"], "plain", plain("bergama_water_tone_v2.py", b_, "V7-full", "0.6"), "water/%s_V7-full.png" % b_, 10, True)


def prune(b, keep=46):
    """the simulation needs only its last frames; the older ones fill the disk"""
    f = sorted(glob.glob(os.path.join(ROOT, "cached", "bergama_octane", "liquid", b + "_fine", "data", "fluid_data_*.vdb")))
    for x in f[:len(f) - keep]:
        try:
            os.remove(x)
        except OSError:
            pass


def run(s):
    L = os.path.join(N, "logs", s["name"] + ".log")
    if s["kind"] == "octane" and not server():
        return "the Octane server does not answer (port 50051)"
    need = {"octane": 9, "liquid": 10, "plain": 5, "direct": 5, "system": 3}[s["kind"]]
    end = time.time() + 1800
    while free_gb() < need:                                # other programs are never closed: wait up to 30 minutes
        if time.time() > end:
            return "only %.1f GB of memory free, %d needed" % (free_gb(), need)
        time.sleep(20)
    if s["kind"] == "liquid" and shutil.disk_usage(ROOT).free < 19e9:
        return "less than 19 GB free on the disk"
    t0, low = time.time(), 999
    with open(L, "w", encoding="utf-8", errors="replace") as f:
        p = subprocess.Popen(([os.environ.get("BGA_PYTHON") or shutil.which("python") or "py"] if s["kind"] == "system" else [BLENDER]) + s["args"], stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, env={**os.environ, "PYTHONIOENCODING": "utf-8", **s.get("env", {})}, creationflags=(0x4000 | 0x08000000) if WIN else 0)       # below normal priority, no window
        alive, last, why = time.time(), 0.0, ""
        while p.poll() is None:
            time.sleep(5)
            c, m = cpu_s(p), free_gb()
            low = min(low, m)
            if c - last > 1 or s["kind"] == "octane" and card() > 15:
                alive = time.time()
            last = c
            if s["kind"] == "liquid":
                prune(s["args"][5])
            why = "less than 1.5 GB of memory left" if m < 1.5 else "no work for 8 minutes" if time.time() - alive > 480 else "longer than %d minutes" % s["minutes"] if time.time() - t0 > s["minutes"] * 60 else ""
            if why:
                p.kill(); p.wait()
                break
    text = open(L, encoding="utf-8", errors="replace").read()
    flags = [x.strip() for x in text.splitlines() if "FLAG" in x]
    log("  %s: %d s, exit %s, lowest free memory %.1f GB" % (s["name"], time.time() - t0, p.returncode, low))
    for x in flags[:6]:
        log("  " + x[:300])
    if why:
        return why
    if any("FLAG stopped" in x for x in flags) or (s["args"][1] == "--factory-startup" and s["kind"] == "plain" and "RUN ok" not in text):
        return "stopped with an error, see logs/%s.log" % s["name"]
    if not os.path.isfile(s["result"]) or os.path.getmtime(s["result"]) < t0 - 2:
        return "no new " + s["result"]
    return ""


def main():
    if WIN:                                                # asks Windows to stay awake while this runs; no setting is changed
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    done = lambda n: os.path.isfile(os.path.join(N, "done", n + ".txt"))
    log("START, %.1f GB of memory free, %.0f GB of disk free" % (free_gb(), shutil.disk_usage(ROOT).free / 1e9))
    bad = []
    for s in STEPS:
        if done(s["name"]) or ONLY and not any(s["name"] == q or q.endswith("*") and s["name"].split("_")[0] == q[:-1] for q in ONLY):
            continue
        miss = [n for n in s["needs"] if not done(n)]
        if miss:
            log("FLAG %s left out, it needs %s" % (s["name"], ", ".join(miss))); bad.append(s["name"])
            continue
        log("== " + s["name"])
        why = run(s)
        if why:
            log("  first try: %s; again in 60 s" % why)
            time.sleep(60 if WIN else 1)
            why = run(s)
        if why:
            log("FLAG %s failed twice: %s" % (s["name"], why)); bad.append(s["name"])
            continue
        if s["kind"] == "liquid":
            prune(s["args"][5], 0)                         # its result is saved, the frames only fill the disk
        open(os.path.join(N, "done", s["name"] + ".txt"), "w").write(time.ctime())
        if s["picture"]:
            q = os.path.join(PNG, os.path.basename(s["result"]).replace("_V7-full", "_library"))
            shutil.copyfile(s["result"], q)
            log("PICTURE " + q)
    log("ALL DONE" if not bad else "END, not done: " + ", ".join(bad))


main()
