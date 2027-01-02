# Bergama render queue v1: renders one job after another on the render laptop, needs no Claude.
#   python bergama_render_queue_v1.py add <job.json> [more.json]   puts jobs at the back, in this order
#   python bergama_render_queue_v1.py status                       what is running, waiting, done, failed
#   python bergama_render_queue_v1.py remove <picture>             takes a waiting job out (moved to removed\, not deleted)
#   pythonw bergama_render_queue_v1.py run                         the runner (the Windows task "Bergama render queue" starts it)
# RULES: the queue never waits for feedback. The SAME picture comes back only with Aras's feedback, always at the back.
#   Renders of the changed buildings (n6, begum in the picture name, or "last": true) stay last; every other new job comes right before them.
#   A job that fails goes to the back once, then to failed\. Only processes started here are ever ended.
#   PAUSE.txt in the queue folder: the runner ends after the job it is on and stays off until the file is gone.
import sys, os, json, time, glob, shutil, subprocess, re, ctypes, html, traceback
from ctypes import wintypes as W

B = r"C:\Users\Administrator\Downloads\Bergama"
Q = os.environ.get("BGA_QUEUE") or os.path.join(B, "output", "render_queue")
SCRIPTS = os.path.join(B, "Blender_Octane", "blender", "scripts")
TURN = os.path.join(B, "Blender_Octane", "CARD_TURN.txt")
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
PYTHON = r"C:\Users\Administrator\AppData\Local\Python\pythoncore-3.15-64\python.exe"
SERVER = r"C:\Program Files\OctaneServerPrime31.12\OctaneServer.exe"
PORT = 50051
HIDDEN = 0x08000000            # no console window
FREE_MB, BUSY_MB, MAX_MB = 1900, 3500, 7600      # card memory: free below the first, after 30 min below the second is enough, a job is stopped above the third
DIRS = ("waiting", "running", "done", "failed", "removed", "pictures", "logs")
for d in DIRS: os.makedirs(os.path.join(Q, d), exist_ok=True)


def say(t):
    try:
        with open(os.path.join(Q, "logs", "queue.log"), "a", encoding="utf-8") as f: f.write(time.strftime("%d.%m %H:%M:%S  ") + str(t) + "\n")
    except OSError: pass            # a full disk must not end the runner

def write(path, text):
    tmp = f"{path}.{os.getpid()}.tmp"      # "add" and the runner may write the status at the same moment
    with open(tmp, "w", encoding="utf-8") as f: f.write(text)
    for k in range(20):
        try: os.replace(tmp, path); return
        except PermissionError: time.sleep(.3)

def changed_building(j): return bool(j.get("last", re.search(r"(^|_)(n6|begum)(_|$)", j["picture"])))      # Aras, 2 Jan 2027: renders of the changed buildings always stay last, every other new job comes before them

BROKEN = set()
def jobs(where):
    out = []
    for n in sorted(os.listdir(os.path.join(Q, where))):
        p = os.path.join(Q, where, n, "job.json")
        if not n.startswith(".") and os.path.isfile(p):
            try:
                with open(p, encoding="utf-8") as f: j = json.load(f)
                j["picture"] + "", j["ways"][0][0]["run"][0], j["results"][0], [a + "" for w in j["ways"] for s in w for a in s["run"]], [r + "" for r in j["results"]]
            except Exception as e:            # a broken job is left alone and never holds up the others
                if n not in BROKEN: BROKEN.add(n); say(f"FLAG broken job {n}: {type(e).__name__} {e}")
                continue
            for k, v in (("version", 1), ("tries", 0), ("interrupted", 0)): j.setdefault(k, v)
            j["_dir"] = os.path.join(Q, where, n); out.append(j)
    if where == "waiting": out.sort(key=changed_building)      # stable: inside each group the order stays
    return out

def save(j): write(os.path.join(j["_dir"], "job.json"), json.dumps({k: v for k, v in j.items() if k[0] != "_"}, indent=1, ensure_ascii=False))

def move(j, where, back=False):
    name = os.path.basename(j["_dir"])
    if back: name = f"{int(time.time() * 1000)}_{name.split('_', 1)[-1]}"
    new = os.path.join(Q, where, name)
    for k in range(60):
        try: os.rename(j["_dir"], new); j["_dir"] = new; return
        except PermissionError: time.sleep(1)
    raise RuntimeError(f"could not move {name} to {where}")


# ---------------------------------------------------------------- add
def add(path):
    j = json.load(open(path, encoding="utf-8-sig")); pic = j.get("picture", "")
    if not re.fullmatch(r"[a-z0-9_]{2,60}", pic): return "REFUSED: picture needs a plain name, a-z 0-9 _"
    if not j.get("ways") or not j.get("results"): return f"REFUSED {pic}: ways and results are needed"
    if "rendered_before" not in j: return f"REFUSED {pic}: say rendered_before true or false (also counts renders from before this queue)"
    same = {w: [o for o in jobs(w) if o["picture"] == pic] for w in DIRS[:4]}
    if same["waiting"]: return f"REFUSED {pic}: it is already waiting, take it out first (remove {pic}) if the job changed"
    old = same["running"] + same["done"]
    fb = j.get("feedback") or {}
    if j.get("kind") != "calculation" and (old or j["rendered_before"]):
        if not str(fb.get("text", "")).strip() or not str(fb.get("id", "")).strip():
            return f"REFUSED {pic}: rendered already, comes back only with Aras's feedback (feedback: id + his exact words)"
        if any((o.get("feedback") or {}).get("id") == fb["id"] for o in old): return f"REFUSED {pic}: this feedback was already used for a render of it"
    known = {o["picture"] for w in DIRS[:4] for o in jobs(w)}
    for a in j.get("after", []):
        if a not in known: return f"REFUSED {pic}: 'after' names {a}, which is not in the queue"
    miss = [n for n in j.get("needs", []) if not glob.glob(n.replace("{B}", B))]
    j["version"] = max([o.get("version", 1) for w in same.values() for o in w], default=0) + 1
    j["tries"] = j["interrupted"] = 0; j["added"] = time.strftime("%Y-%m-%d %H:%M:%S")
    time.sleep(.005); name = f"{int(time.time() * 1000)}_{pic}_v{j['version']}"
    tmp = os.path.join(Q, "waiting", "." + name); os.makedirs(os.path.join(tmp, "scripts"))
    src = j.pop("scripts", SCRIPTS)            # the job keeps its own copy, so later changes cannot break it
    for f in os.listdir(src):
        p = os.path.join(src, f)
        if os.path.isfile(p) and f.lower().endswith((".py", ".json", ".ps1", ".npz")) and os.path.getsize(p) < 20e6: shutil.copy2(p, os.path.join(tmp, "scripts"))
    if os.path.isdir(os.path.join(src, "helpers")): shutil.copytree(os.path.join(src, "helpers"), os.path.join(tmp, "scripts", "helpers"))      # PIL and scipy for Blender's own Python
    for way in j["ways"]:
        for s in way:
            for a in s["run"]:
                if a.startswith("{scripts}") and not os.path.exists(a.replace("{scripts}", os.path.join(tmp, "scripts"))):
                    shutil.rmtree(tmp); return f"REFUSED {pic}: {a} does not exist"
    write(os.path.join(tmp, "job.json"), json.dumps(j, indent=1, ensure_ascii=False))
    os.rename(tmp, os.path.join(Q, "waiting", name)); say(f"added {name}"); return f"ADDED {name}" + (f", waits for files that are not there yet: {miss}" if miss else "")


# ---------------------------------------------------------------- Windows: everything started here ends together with its step, and with the runner
K = ctypes.WinDLL("kernel32", use_last_error=True)
K.CreateJobObjectW.restype = W.HANDLE; K.CreateJobObjectW.argtypes = [ctypes.c_void_p, W.LPCWSTR]
K.SetInformationJobObject.argtypes = [W.HANDLE, ctypes.c_int, ctypes.c_void_p, W.DWORD]
K.AssignProcessToJobObject.argtypes = [W.HANDLE, W.HANDLE]; K.TerminateJobObject.argtypes = [W.HANDLE, W.UINT]; K.CloseHandle.argtypes = [W.HANDLE]

class LIMITS(ctypes.Structure):      # JOBOBJECT_EXTENDED_LIMIT_INFORMATION
    _fields_ = [("t1", ctypes.c_int64), ("t2", ctypes.c_int64), ("flags", W.DWORD), ("mn", ctypes.c_size_t), ("mx", ctypes.c_size_t), ("n", W.DWORD),
                ("aff", ctypes.c_size_t), ("prio", W.DWORD), ("sched", W.DWORD), ("io", ctypes.c_uint64 * 6), ("mem", ctypes.c_size_t * 4)]

class Proc:
    def __init__(self, cmd, cwd, out, env=None, minimized=False):
        self.job = K.CreateJobObjectW(None, None); l = LIMITS(); l.flags = 0x2000      # ends its processes when the handle closes
        K.SetInformationJobObject(self.job, 9, ctypes.byref(l), ctypes.sizeof(l))
        si = subprocess.STARTUPINFO(); si.dwFlags = 1; si.wShowWindow = 7 if minimized else 0
        self.p = subprocess.Popen(cmd, cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT, startupinfo=si, creationflags=0 if minimized else HIDDEN)
        if not K.AssignProcessToJobObject(self.job, W.HANDLE(int(self.p._handle))): say(f"FLAG no job object for {self.p.pid}")
    def end(self):
        if self.job:
            K.TerminateJobObject(self.job, 1); K.CloseHandle(self.job); self.job = None
            if self.p.poll() is None: self.p.kill()
            try: self.p.wait(30)
            except subprocess.TimeoutExpired: say(f"FLAG process {self.p.pid} does not end")

def tool(*cmd):
    try: return subprocess.run(cmd, capture_output=True, text=True, errors="replace", timeout=30, creationflags=HIDDEN).stdout
    except Exception: return ""

def card_mb():
    try: return int(tool("nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits").split()[0])
    except Exception: return -1

def listener():
    for l in tool("netstat", "-ano", "-p", "tcp").splitlines():
        c = l.split()
        if len(c) >= 5 and c[1].endswith(f":{PORT}") and c[2].endswith(":0"): return int(c[-1])      # a listening line, in any Windows language
    return 0

busy_since = 0
def card_free():
    """'' = free, else the reason. After 30 minutes a half free card is good enough."""
    global busy_since
    mb, who = card_mb(), listener(); why = ""
    if mb < 0: why = "the graphics card does not answer"
    elif mb > FREE_MB: why = f"the card is in use by another program ({mb} MB)"
    elif who: why = f"another Octane server is open (process {who})"
    elif "archicad" in tool("tasklist").lower(): why = "Archicad is open"
    if not why: busy_since = 0; return ""
    busy_since = busy_since or time.time()
    return "" if time.time() - busy_since > 1800 and 0 <= mb < BUSY_MB else why

def start_server():
    """A fresh Octane server of our own, or the foreign one that is still open after the waiting time. None = it does not start."""
    if listener(): return "foreign"
    for k in range(3):
        s = Proc([SERVER], os.path.dirname(SERVER), subprocess.DEVNULL, minimized=True); t = time.time()
        while time.time() - t < 90 and s.p.poll() is None:
            if listener(): time.sleep(5); return s
            time.sleep(3)
        s.end(); time.sleep(8)
    return None


# ---------------------------------------------------------------- one job
class NoServer(Exception): pass
class Later(Exception): pass

def fill(t, d): return t.replace("{scripts}", os.path.join(d, "scripts")).replace("{blender}", BLENDER).replace("{python}", PYTHON).replace("{B}", B)

def step(j, s, log):
    srv = None; t0 = time.time(); top = 0
    try:
        if s.get("octane"):
            srv = start_server()
            if srv is None: raise NoServer()
        log.write(f"\n=== {time.strftime('%H:%M:%S')} {' '.join(s['run'])}\n"); log.flush()
        env = {**os.environ, "PYTHONIOENCODING": "utf-8", "BGA_ASSETS": os.path.join(B, "Assets"), **{k: str(v) for k, v in s.get("env", {}).items()}}      # the scripts run from a copy, so the assets folder is given
        p = Proc([fill(a, j["_dir"]) for a in s["run"]], os.path.join(j["_dir"], "scripts"), log, env)
        try:
            lim = float(s.get("minutes", 20)) * 60; t0 = time.time(); fin = s.get("ends_when"); closed = False      # ends_when: the file that means finished, for a Blender that stays open by itself
            while p.p.poll() is None:
                if time.time() - t0 > lim: return f"over its time limit of {s.get('minutes', 20)} min"
                if j.get("card", True):
                    top = max(top, card_mb())
                    if top > j.get("card_mb", MAX_MB): return f"card memory full ({top} MB)"
                if fin and any(t0 - 2 <= os.path.getmtime(f) < time.time() - 15 for f in glob.glob(fill(fin, j["_dir"]))): closed = True; break
                time.sleep(2)
            if p.p.returncode in s.get("try_later", []): raise Later(f"code {p.p.returncode}")      # the step says "not now", e.g. card not free
            if not closed and p.p.returncode != 0: return f"ended with code {p.p.returncode}"
        finally: p.end()
        pr = s.get("proof")
        if pr and not any(os.path.getmtime(f) >= t0 - 2 for f in glob.glob(fill(pr, j["_dir"]))): return f"left no new {os.path.basename(pr)}"
        return ""
    finally:
        if isinstance(srv, Proc): srv.end(); time.sleep(5)
        log.write(f"=== {int(time.time() - t0)} s, card at most {top} MB\n"); log.flush()

def empty_picture(f):
    if not f.lower().endswith((".png", ".jpg", ".jpeg")): return ""
    try:
        from PIL import Image, ImageStat
        Image.MAX_IMAGE_PIXELS = None; st = ImageStat.Stat(Image.open(f).convert("L"))
        return f"{os.path.basename(f)} is black or empty" if st.stddev[0] < 2 else ""
    except ImportError: return ""
    except Exception as e: return f"{os.path.basename(f)} cannot be opened ({e})"

def run_job(j):
    """'' = done, else what went wrong"""
    name = os.path.basename(j["_dir"]); pics = os.path.join(Q, "pictures"); old = os.path.join(pics, "older"); why = ""
    for r in j["results"]:            # keep the earlier pictures that this job is going to write over
        for f in glob.glob(fill(r, j["_dir"])):
            os.makedirs(old, exist_ok=True); k = os.path.join(old, time.strftime("%Y%m%d_%H%M%S_", time.localtime(os.path.getmtime(f))) + os.path.basename(f))
            if not os.path.exists(k): shutil.copy2(f, k)
    with open(os.path.join(Q, "logs", name + ".log"), "a", encoding="utf-8") as log:
        for n, way in enumerate(j["ways"]):      # the second way is the fallback of the first
            t0 = time.time(); why = ""
            for s in way:
                try: why = step(j, s, log)
                except (NoServer, Later): raise
                except Exception as e: why = f"{type(e).__name__}: {e}"            # e.g. a program that is not there: the fallback still gets its turn
                if why: break
            new = []
            if not why:
                for r in j["results"]:
                    m = [f for f in glob.glob(fill(r, j["_dir"])) if os.path.getmtime(f) >= t0 - 2 and os.path.getsize(f) > 0]
                    if not m: why = f"no new result {os.path.basename(r)}"; break
                    new += m
                why = why or next((e for e in map(empty_picture, new) if e), "")
            if not why:
                j["files"] = []
                for f in new:
                    if f.lower().endswith((".png", ".jpg", ".jpeg")):
                        k = f"{time.strftime('%Y%m%d_%H%M')}_{j['picture']}_v{j['version']}" + (f"_{len(j['files']) + 1}" if j["files"] else "") + os.path.splitext(f)[1]
                        shutil.copy2(f, os.path.join(pics, k)); j["files"].append(k)
                j["way"] = n + 1; return ""
            say(f"   {name}, way {n + 1}: {why}"); log.write(f"=== way {n + 1}: {why}\n")
    return why


# ---------------------------------------------------------------- order
def blocked(j, done, failed):
    try: return _blocked(j, done, failed)
    except Exception as e: return f"broken job: {type(e).__name__} {e}"

def _blocked(j, done, failed):
    if j.get("not_before", 0) > time.time(): return "tried again at " + time.strftime("%H:%M", time.localtime(j["not_before"])) + f" ({j.get('problem', '')})"
    for a in j.get("after", []):
        if a not in done: return f"waits for {a}" + (", which FAILED" if a in failed else "")
    for c in j.get("only_if", []):
        try:
            c = dict(c, file=c["file"].replace("{B}", B)); v = json.load(open(c["file"], encoding="utf-8-sig")).get(c["key"])
            if v != c.get("is", True): return f"waits: {os.path.basename(c['file'])} says {c['key']} = {v}"
            n = c.get("newer_than"); since = 0 if not n else done[n]["started"] if n in done else time.mktime(time.strptime(n, "%Y-%m-%d %H:%M"))      # a job, or a laptop time
            o = c.get("older_than")
            if o and os.path.getmtime(c["file"]) >= time.mktime(time.strptime(o, "%Y-%m-%d %H:%M")): return f"not needed, {os.path.basename(c['file'])} is new already"      # a safety net job
            if os.path.getmtime(c["file"]) < since: return f"waits for a newer {os.path.basename(c['file'])}"
        except Exception as e: return f"waits: {os.path.basename(c['file'])} not readable ({type(e).__name__})"
    miss = [n for n in j.get("needs", []) if not glob.glob(n.replace("{B}", B))]
    if miss: return f"waits for the file {os.path.basename(miss[0])}"
    for drv in ("C:\\", "D:\\"):
        if os.path.exists(drv) and shutil.disk_usage(drv).free < j.get("needs_gb", 10) * 1e9: return f"waits: {drv[:2]} has under {j.get('needs_gb', 10)} GB free"
    return ""

def status(note=""):
    try: return _status(note)
    except Exception as e:            # a status page that cannot be written must not hold up the renders
        if str(e) not in BROKEN: BROKEN.add(str(e)); say(f"FLAG status: {type(e).__name__} {e}")
        return ""

def _status(note):
    done, failed, run, wait = jobs("done"), jobs("failed"), jobs("running"), jobs("waiting")
    dd = {d["picture"]: d for d in done}; ff = {d["picture"] for d in failed}
    done.sort(key=lambda d: d.get("ended", 0))
    row = [(j, "done", time.strftime("%H:%M", time.localtime(j.get("ended", 0)))) for j in done] + [(j, "failed", j.get("problem", "")) for j in failed] + \
          [(j, "running", "since " + time.strftime("%H:%M", time.localtime(j.get("started", 0)))) for j in run] + [(j, "waiting", blocked(j, dd, ff)) for j in wait]
    txt = f"{time.strftime('%d.%m.%Y %H:%M')}  {note}\n{len(done)} done, {len(run)} running, {len(wait)} waiting, {len(failed)} failed\n" + \
          "\n".join(f"{k:8} {j['picture']} v{j['version']}  {t}" for j, k, t in row)
    write(os.path.join(Q, "STATUS.txt"), txt)
    col = {"done": "#70754C", "failed": "#8B2D2D", "running": "#5C7A86", "waiting": "#fff"}; box = []
    for n, (j, k, t) in enumerate(row, 1):
        im = f"<a href='pictures/{j['files'][0]}'><img src='pictures/{j['files'][0]}' loading=lazy></a>" if k == "done" and j.get("files") else f"<b>{n}</b>"
        box.append(f"<div class=c><div class=s style='border-color:{col[k] if k != 'waiting' else '#8E8F8A'}'>{im}</div><i style='background:{col[k]}'></i>{html.escape(str(j.get('title') or j['picture']))} v{j['version']}<small>{k} {html.escape(t)}</small></div>")
    write(os.path.join(Q, "STATUS.html"), "<!doctype html><meta charset=utf-8><meta http-equiv=refresh content=30><title>Render queue</title><style>body{font:14px Montserrat,Segoe UI,sans-serif;margin:24px;color:#333}"
          ".q{display:flex;flex-wrap:wrap;gap:20px}.c{width:190px}.s{height:120px;border:4px solid;display:flex;align-items:center;justify-content:center;font-size:44px;margin-bottom:6px}.s a,.s img{width:100%;height:100%;object-fit:cover}"
          "i{display:inline-block;width:10px;height:10px;border:1px solid #8E8F8A;margin-right:6px}small{display:block;color:#777}</style>" + f"<p>{html.escape(txt.splitlines()[0])}</p><div class=q>{''.join(box)}</div>")
    return txt

def main():
    import msvcrt
    lock = open(os.path.join(Q, "runner.lock"), "a+")
    try: lock.seek(0); msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError: return            # a runner is already on
    say(f"=== runner on, process {os.getpid()}"); server_again = 0; last = ""; idle = 0
    while True:
        try:
            if os.path.exists(os.path.join(Q, "PAUSE.txt")): status("paused by PAUSE.txt"); say("=== paused, runner off"); return
            for j in jobs("running"):            # nothing runs at this point: the laptop or the runner went off in the middle of it
                try:
                    if "way" in j: move(j, "done"); say(f"DONE {j['picture']} v{j['version']}, moved late"); continue      # it was ready, only its folder was locked
                    j["interrupted"] += 1; why = "interrupted by a restart or crash"; say(f"{j['picture']}: {why}"); j["problem"] = why; save(j)
                    move(j, "waiting" if j["interrupted"] < 3 else "failed", back=j["interrupted"] < 3)
                except Exception as e: say(f"FLAG {j['picture']} stays in running: {e}")      # one locked folder must not hold up the others
            on = os.path.join(Q, "switched_on.txt"); note = ""
            if not os.path.exists(on):            # the old turn file still rules until it says "queue" once
                word = open(TURN, encoding="utf-8-sig", errors="replace").read().strip() if os.path.exists(TURN) else "queue"
                idle = (idle or time.time()) if 0 <= card_mb() <= FREE_MB and not listener() and "archicad" not in tool("tasklist").lower() else 0      # an older script died with the turn: word 75 min old and the card idle for 30
                if word != "queue" and idle and time.time() - idle > 1800 and time.time() - os.path.getmtime(TURN) > 4500: say(f"the word {word} is stuck, the queue takes over"); word = "queue"
                if word == "queue": write(on, time.ctime()); say("the card belongs to the queue now")
                else: note = f"waits for the turn, CARD_TURN.txt says {word}"
            wait = jobs("waiting"); dd = {d["picture"]: d for d in jobs("done")}; ff = {d["picture"] for d in jobs("failed")}
            K.SetThreadExecutionState(0x80000001 if wait else 0x80000000)      # no sleep while jobs wait; no Windows setting is changed
            go = None
            if not note:
                ready = [j for j in wait if not blocked(j, dd, ff)]
                why = card_free() if any(j.get("card", True) for j in ready) else ""
                for j in ready:
                    octane = any(s.get("octane") for w in j["ways"] for s in w)
                    if why and j.get("card", True): note = "waits: " + why; continue
                    if octane and time.time() < server_again: note = "Octane server does not start, tried again every 10 min. Is it signed in?"; continue
                    go = j; break
                if not note and not go: note = "nothing to render" if not wait else "the waiting jobs all wait for something"
            if note != last: say(note or "on"); last = note
            if not go: status(note); time.sleep(20); continue
            j = go
            try: move(j, "running")
            except Exception as e: say(f"FLAG {e}, tried again in 10 min"); j["problem"] = "its folder is locked"; j["not_before"] = time.time() + 600; save(j); continue
            j["started"] = time.time(); j.pop("problem", None); save(j); status(); say(f"start {os.path.basename(j['_dir'])}")
            try: why = run_job(j)
            except NoServer:            # not the fault of the picture: same place in the queue, no try counted
                say("FLAG Octane server does not open its port"); server_again = time.time() + 600; move(j, "waiting"); continue
            except Later as e: say(f"{j['picture']} later: {e}"); j["problem"] = str(e); j["not_before"] = time.time() + 600; save(j); move(j, "waiting"); continue
            except Exception as e: why = f"queue error {type(e).__name__}: {e}"; say(traceback.format_exc())
            j["ended"] = time.time(); mins = (j["ended"] - j["started"]) / 60
            if not why: save(j); move(j, "done"); say(f"DONE {j['picture']} v{j['version']}, {mins:.1f} min, way {j['way']}")
            else:
                j["tries"] += 1; j["problem"] = why; save(j); again = j["tries"] < 2
                move(j, "waiting" if again else "failed", back=again); say(f"FAILED {j['picture']} v{j['version']}, {mins:.1f} min: {why}" + (" -> once more at the back" if again else ""))
            status()
        except Exception: say("FLAG " + traceback.format_exc()); time.sleep(30)


if __name__ == "__main__":
    a = sys.argv[1:] or ["status"]
    if a[0] == "run": main()
    elif a[0] == "add":
        for p in a[1:]:
            try: print(add(p))
            except Exception as e: print(f"REFUSED {p}: {type(e).__name__} {e}")
        status()
    elif a[0] == "remove":
        for j in jobs("waiting"):
            if j["picture"] == a[1]: move(j, "removed"); say(f"removed {a[1]}"); print("removed", a[1])
    else: print(status())
