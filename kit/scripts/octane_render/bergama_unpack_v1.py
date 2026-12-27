# -*- coding: utf-8 -*-
"""Bergama: joins the downloaded parts, checks them against UNPACK_LIST.json and unpacks them.  v1, 26 Dec 2026
Run     python.exe bergama_unpack_v1.py <folder with the parts and UNPACK_LIST.json>          Blender's own python.exe is enough; start again after a missing part: finished packs are skipped
Works when the last line is "ALL PACKS READY"."""
import hashlib, json, os, sys, tarfile, zipfile
D = sys.argv[1]
ROOT = os.path.join(os.path.expanduser("~"), "Downloads", "Bergama")


def place(p, above=False):
    """folder of a pack, or the folder above it, as sorted on 27 Dec 2026"""
    a = p.split("/")[0]
    return os.path.join(ROOT, {"blender": "Blender_Octane", "incoming": "Blender_Octane", "Project Files": "Unreal"}.get(a, "Assets"), *([] if above else p.split("/")))


bad = 0
for p in json.load(open(os.path.join(D, "UNPACK_LIST.json"), encoding="utf-8")):
    mark = os.path.join(D, p["name"] + ".ready")
    if os.path.isfile(mark):
        continue
    parts = [os.path.join(D, x["name"]) for x in p["parts"]]
    miss = [os.path.basename(x) for x in parts if not os.path.isfile(x)]
    if miss:
        print("FLAG %s: missing %s" % (p["name"], ", ".join(miss))); bad += 1
        continue
    h, f = hashlib.sha256(), os.path.join(D, p["name"])
    with open(f + ".tmp", "wb") as o:
        for x in parts:
            b = open(x, "rb").read()
            h.update(b); o.write(b)
    if h.hexdigest() != p["sha256"]:
        print("FLAG %s: wrong checksum, download its parts again" % p["name"]); bad += 1
        continue
    os.replace(f + ".tmp", f)
    t = place(p["into"])
    os.makedirs(t, exist_ok=True)
    if p["name"].endswith(".zip"):
        with zipfile.ZipFile(f) as z:
            for m in z.infolist():
                for a, b in p.get("move", {}).items():       # a folder of the pack that belongs somewhere else
                    if m.filename.startswith(a):
                        m.filename = b + m.filename[len(a):]
                z.extract(m, t if p["into"] else place(m.filename, True))
    else:
        with tarfile.open(f) as z:
            for m in z:
                z.extract(m, t if p["into"] else place(m.name, True), filter="data")
    open(mark, "w").write("ok")
    print("ready: %s into %s" % (p["name"], t))
print("ALL PACKS READY" if not bad else "FLAG %d packs not ready" % bad)
