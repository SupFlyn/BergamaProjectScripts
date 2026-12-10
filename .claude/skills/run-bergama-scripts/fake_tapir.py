"""fake_tapir.py: a stand-in Archicad 30 + Tapir JSON port, so an Archicad build script runs headless on Linux.

usage: python3 fake_tapir.py <script.py> <out_dir> [script args ...]
  Starts a fake Archicad on 127.0.0.1:$PORT (default 19723), runs the script with HOME=<out_dir>/home and
  --no-open --port $PORT added, then writes <out_dir>/calls.jsonl (every command + parameters) and prints a
  summary: commands sent, items per Create* call, FLAG lines, the script's exit code.
What it answers: API.IsAlive; Create* -> one fresh guid per item; SetStories/GetStories round-trip;
GetProjectInfo -> the script's TARGET name (so --no-open passes); everything else -> {} (empty answer).
It does NOT check geometry: Archicad may still refuse what this accepts. Use it to see WHAT a script sends."""
import json, os, re, subprocess, sys, threading, uuid, collections
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

script, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
extra = sys.argv[3:]
PORT = int(os.environ.get("PORT", "19723"))
home = os.path.join(out, "home")
os.makedirs(home, exist_ok=True)
calls = open(os.path.join(out, "calls.jsonl"), "w", encoding="utf-8")
stories = []
# project name the script expects (its TARGET .pln) - read VERSION from the file
m = re.search(r'^VERSION\s*=\s*"([^"]+)"', open(script, encoding="utf-8").read(), re.M)
proj = os.path.join(home, "Downloads", "Bergama", "output", "n6_building", "Bergama_N6_building_%s.pln" % (m.group(1) if m else "x"))
proj = os.environ.get("FAKE_PROJECT", proj)
lock = threading.Lock()


def answer(cmd, p):
    if cmd == "API.IsAlive":
        return {"isAlive": True}
    if cmd != "API.ExecuteAddOnCommand":
        return {}
    name = p["addOnCommandId"]["commandName"]
    a = p.get("addOnCommandParameters") or {}
    if name == "SetStories":
        stories[:] = [dict(s, index=i) for i, s in enumerate(a.get("stories") or [])]
        return {}
    if name == "GetStories":
        return {"stories": stories}
    if name == "GetProjectInfo":
        return {"projectPath": proj, "projectName": os.path.basename(proj)}
    if name.startswith("Create"):
        lst = next((v for v in a.values() if isinstance(v, list)), [])
        els = [{"elementId": {"guid": str(uuid.uuid4()).upper()}} for _ in lst]
        return {"elements": els, "attributeIds": [{"attributeId": {"guid": e["elementId"]["guid"]}} for e in els]}
    return {}


class H(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])).decode("utf-8"))
        cmd, p = body.get("command"), body.get("parameters") or {}
        with lock:
            calls.write(json.dumps(body) + "\n")
        res = {"succeeded": True, "result": answer(cmd, p)}
        if cmd == "API.ExecuteAddOnCommand":
            res["result"] = {"addOnCommandResponse": res["result"]}
        b = json.dumps(res).encode("utf-8")
        self.send_response(200); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

    def log_message(self, *a):
        pass


srv = ThreadingHTTPServer(("127.0.0.1", PORT), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
env = dict(os.environ, HOME=home, USERPROFILE=home)
args = [sys.executable, "-I", script] + extra
if "--no-open" not in args: args.append("--no-open")
if "--port" not in args: args += ["--port", str(PORT)]
if "--base" not in args:            # scripts copy an empty template .pln first: give them an empty stand-in file
    open(os.path.join(home, "empty_template.pln"), "wb").close()
    args += ["--base", os.path.join(home, "empty_template.pln")]
r = subprocess.run(args, cwd=out, env=env, capture_output=True, text=True)
open(os.path.join(out, "stdout.txt"), "w", encoding="utf-8").write(r.stdout + "\n--- stderr ---\n" + r.stderr)
srv.shutdown(); calls.close()

cnt, items = collections.Counter(), collections.Counter()
for line in open(os.path.join(out, "calls.jsonl"), encoding="utf-8"):
    b = json.loads(line)
    if b.get("command") != "API.ExecuteAddOnCommand":
        continue
    n = b["parameters"]["addOnCommandId"]["commandName"]; cnt[n] += 1
    a = b["parameters"].get("addOnCommandParameters") or {}
    if n.startswith("Create"):
        items[n] += len(next((v for v in a.values() if isinstance(v, list)), []))
print("commands: " + ", ".join("%s x%d" % kv for kv in sorted(cnt.items())))
print("items:    " + ", ".join("%s %d" % kv for kv in sorted(items.items())))
flags = [l for l in r.stdout.splitlines() if "FLAG" in l]
print("FLAG lines: %d%s" % (len(flags), "".join("\n  " + l[:160] for l in flags[:15])))
print("last stdout: " + " | ".join(r.stdout.strip().splitlines()[-3:])[:400])
if r.returncode:
    print("stderr tail:\n" + "\n".join(r.stderr.strip().splitlines()[-8:]))
print("script exit code %d; files in %s (calls.jsonl, stdout.txt, home/)" % (r.returncode, out))
sys.exit(r.returncode)
