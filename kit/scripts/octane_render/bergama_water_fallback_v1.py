# -*- coding: utf-8 -*-
"""open river water for all views, fallback: the first of these that passes every check (straight lines included) is in use afterwards.  Processor only, never the card.
1 the water in use now;  2 the 3 cm calculation (open30b);  3 the finer 2 cm calculation of 2 January (day20c);  4 our own calm waves (pro_water.json with use = false)
python bergama_water_fallback_v1.py [trial]     trial = tries every way, puts nothing in use.   exit 0 = a checked water is in use, 1 = none, 2 = the calculation is running"""
import ctypes, datetime, json, os, re, shutil, subprocess, sys, time
S = os.path.dirname(os.path.abspath(__file__)); C = "D:/Bergama/cached/water_pair/"; LIVE = C + "result/pro_water.json"; OUT = C + "result_fallback/"; os.makedirs(OUT, exist_ok=True)
TRIAL = "trial" in sys.argv[1:]; NAME = OUT + ("trial" if TRIAL else "fallback"); T0 = time.time()
LOG = open(NAME + ".txt", "a", encoding="utf-8")


def say(t):
    t = "%s  %s" % (datetime.datetime.now().strftime("%d.%m %H:%M:%S"), t); print(t, flush=True); LOG.write(t + "\n"); LOG.flush()


CODE = """import sys, numpy as np
sys.path.insert(0, r'%s'); import bergama_river_piece_v1 as RP
bad = []; most = 0
for a in (((1000, 1000), .025), ((800, 800), .02), ((800, 800), .035, (.6, .8)), ((700, 700), .05, (.95, -.31)), ((900, 900), .025, (.98, -.21)), ((1200, 1200), .02, (1.0, -.08))):
    h = np.asarray(RP.open_water(*a), float); s = RP.straight_lines(h, a[1]); r = 100 * float(np.ptp(h)); most = max(most, r)
    if not np.isfinite(h).all() or r > 6.1 or s[0] > .32 or s[1] > 1.6: bad.append('%%.1f cm, lines %%.2f / %%.2f at %%s' %% (r, *s, a[1]))
print('CHECK', bool(RP.PRO), round(most, 1), '; '.join(bad) or 'good')""" % S


def check(j, pro):      # lays the water at six sizes as the renders do -> "" when good
    try: r = subprocess.run([sys.executable, "-c", CODE], capture_output=True, text=True, timeout=300, env=dict(os.environ, BGA_PRO_WATER=j))
    except subprocess.TimeoutExpired: return "check took over 5 minutes"
    m = re.search(r"CHECK (\w+) ([\d.]+) (.+)", r.stdout)
    if not m: return "check did not run: " + r.stderr[-200:]
    if (m[1] == "True") != pro: return "the shared file did not take this water"
    say("   laid at six sizes: most %s cm, %s" % (m[2], m[3])); return "" if m[3].strip() == "good" else m[3].strip()


def put(info, npz=None):      # backup, heights first, json last with a fresh date
    if TRIAL: say("   trial: passes, nothing put in use"); return
    t = time.strftime("%Y%m%d_%H%M%S"); shutil.copy2(LIVE, C + "result/pro_water_before_fallback_%s.json" % t)
    if npz: f = C + "result/pro_water_fallback_%s.npz" % t; shutil.copyfile(npz, f); info["file"] = f
    with open(LIVE + ".new", "w", encoding="utf-8") as q: json.dump(info, q, indent=1)
    os.replace(LIVE + ".new", LIVE); say("   in use now: " + info["why"])


def calculated(tag, cell, box, dry):
    R = OUT + tag; t = time.time(); j = R + "/pro_water.json"
    r = subprocess.run([sys.executable, S + "/bergama_water_open_result2_v1.py", tag, str(cell), box, R, "0", "way=fallback " + tag, "dry=%s" % dry], capture_output=True, text=True, timeout=600)
    if r.returncode or not os.path.isfile(j) or os.path.getmtime(j) < t - 2: return "no result: " + r.stderr[-200:]
    info = json.load(open(j, encoding="utf-8"))
    if info["use"] is not True: return info["why"]
    w = check(j, True)
    if not w: put(info, R + "/pro_water.npz")
    return w


def now():
    info = json.load(open(LIVE, encoding="utf-8"))
    if info.get("use") is not True or os.path.getmtime(LIVE) < datetime.datetime(2027, 1, 2, 2, 10).timestamp(): return "not the new water"
    return check(LIVE, True)


def own():
    w = check("0", False)
    if not w: put(dict(use=False, why="fallback: our own calm waves, no calculated water passed"))
    return w


k = ctypes.windll.kernel32; h = k.OpenMutexW(0x100000, False, "Local\\bergama_water_job_open")
if h: k.CloseHandle(h); say("the calculation is running, nothing done"); sys.exit(2)
say("=== fallback starts" + (" (trial)" if TRIAL else "")); taken = None
for name, f in (("water in use now", now), ("3 cm calculation", lambda: calculated("open30b", .03, "-12.5,-4.5,4,9", .15)), *(("2 cm calculation, %s m clear of dry places" % q, lambda q=q: calculated("day20c", .02, "9.2,13.9,8.4,12.4", q)) for q in (.25, .20, .15)), ("our own calm waves", own)):
    say(name)
    try: w = f()
    except Exception as e: w = "%s: %s" % (type(e).__name__, e)
    if w: say("   not used: " + w); continue
    taken = taken or name
    if not TRIAL: break
say("=== result: %s, %.0f s" % (taken or "FLAG nothing passes", time.time() - T0))
json.dump(dict(taken=taken, trial=TRIAL, at=time.strftime("%d.%m.%Y %H:%M")), open(NAME + ".json", "w", encoding="utf-8"), indent=1); sys.exit(0 if taken else 1)
