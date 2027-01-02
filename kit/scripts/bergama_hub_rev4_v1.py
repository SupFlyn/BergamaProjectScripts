# -*- coding: utf-8 -*-
"""Bergama community hub rev4: draws the new two-building hub (professor critique, 9 Dec 2026) in its own pln.

Shape = Aras's nilpart.svg (bina1 east, bina2 west, teras_outline), 1 unit = 0.457 m, placed in the hub model frame
(model x = (svg + 45.16) / 2.1887, y = (264.07 - svg) / 2.1887, fitted on his context image, +-0.5 m).
Plan = the sheet hub_newshape_proposal_2026-12-09.png: quiet and noisy split by BUILDING END and stacked like over
like (Aras 9 Dec 18:32 UTC); an 8 m core band (stair + lift, corridor, WCs, kitchen / changing) is the sound buffer;
floor to floor 3.5 m (his figure). West building = quiet pavilion (1 storey).
Hub rules kept (6 Dec): fixed walls only round cores, sliding panel walls between activity rooms, glass public
facades, WC entry never looking straight at a cubicle door or urinal (accessible cubicle folded into each WC),
furniture on aligned grids with 1.5 m door circles + 1.8 m routes kept clear, no triangle rooms, no glass roof facets.
ASSUMED (no source, to confirm): terrace ramp 0 -> +3.50 m from its west end to the east chamfer (1:12.6), terrace
strip along the east south face at +3.50, the wrap round the west building at 0.00; canted roof = 3 single planes on
the east building (bays A + C rise south, core bay B rises north, +1.6 m over the depth) and one on the west (+1.0 m);
roof overhang 0.3 m; stair 2 x 10 risers 0.175 / 0.28 m; the drawn south stair (merdiven) is NOT built (1.8 m deep =
about 4 steps, it cannot reach +3.50 m).

Run on the laptop with Archicad 30 + Tapir open and no other Archicad (one licence key):
    python bergama_hub_rev4_v1.py                     (first run copies the newest N6 pln as the base, then redraws)
    python bergama_hub_rev4_v1.py --base "<any .pln>"  /  --no-open (draw into the open project, only if it IS rev4)
Writes Downloads\\Bergama\\output\\community_hub\\Bergama_hub_rev4.pln, log Downloads\\Bergama\\logs\\hub_rev4_v1_<time>.txt
"""
import json, math, os, shutil, sys, time, urllib.request

VERSION = "v1"
HOME = os.path.expanduser("~")
ROOT = os.path.join(HOME, "Downloads", "Bergama")
OUT_DIR = os.path.join(ROOT, "output", "community_hub")
N6_DIR = os.path.join(ROOT, "output", "n6_building")
TARGET = os.path.join(OUT_DIR, "Bergama_hub_rev4.pln")
LOG_DIR = os.path.join(ROOT, "logs")
FH = 3.5
EXT_COMP = u"Bergama wall - large / public (RC frame, AAC, EPS)"
EXT_SKINS = [("Finish", "plaster", 0.03), ("Other", "eps", 0.06), ("Core", "aac", 0.25), ("Finish", "plaster", 0.02)]
EXT_MATS = {"plaster": (u"Bergama cement plaster", "Plaster", "Stucco - White Rough", 100),
            "eps": (u"Bergama EPS insulation", "Rigid Insulation", "Insulation - Solid Brown", 200),
            "aac": (u"Bergama aerated concrete block", "Lightweight Concrete", "Concrete - 02", 600)}
LOG = []


def log(s):
    LOG.append(s)
    print(s)


class AC(object):
    def __init__(self):
        self.url = None
        # --port N: talk to that Archicad only (Desktop 8 Dec: a second Archicad keeps the hub file open)
        ports = [int(sys.argv[sys.argv.index("--port") + 1])] if "--port" in sys.argv else range(19723, 19744)
        for p in ports:
            try:
                r = self._post("http://127.0.0.1:%d" % p, {"command": "API.IsAlive"}, 2.0)
                if r.get("result", {}).get("isAlive"):
                    self.url = "http://127.0.0.1:%d" % p
                    break
            except Exception:
                continue
        if not self.url:
            raise RuntimeError("no Archicad on ports 19723-19743: open Archicad 30 with Tapir first")

    def _post(self, url, body, timeout=600.0):
        req = urllib.request.Request(url, json.dumps(body).encode("utf-8"), {"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=timeout) as f:
            return json.loads(f.read().decode("utf-8"))

    def t(self, name, params=None, timeout=600.0):
        p = {"addOnCommandId": {"commandNamespace": "TapirCommand", "commandName": name}}
        if params is not None:
            p["addOnCommandParameters"] = params
        r = self._post(self.url, {"command": "API.ExecuteAddOnCommand", "parameters": p}, timeout)
        if not r.get("succeeded"):
            raise RuntimeError("%s failed: %s" % (name, json.dumps(r.get("error"))[:300]))
        rr = (r.get("result") or {}).get("addOnCommandResponse") or {}
        if isinstance(rr, dict) and rr.get("error"):
            raise RuntimeError("Tapir %s: %s" % (name, json.dumps(rr["error"])[:300]))
        return rr

    def create(self, name, key, items, what):
        """[guid or None] in input order; refusals logged as FLAG"""
        out = []
        for i in range(0, len(items), 200):
            part = items[i:i + 200]
            try:
                r = self.t(name, {key: part})
                lst = r.get("elements") or r.get("elementIds") or []
            except Exception as ex:
                log("FLAG %s: %s refused the batch: %s" % (what, name, ex))
                lst = [None] * len(part)
            for k, e in enumerate(lst):
                g = None
                if isinstance(e, dict):
                    g = (e.get("elementId") or {}).get("guid") or e.get("guid")
                    if not g and e.get("error"):
                        log("FLAG %s: item %d refused: %s" % (what, i + k, json.dumps(e["error"])[:200]))
                out.append(g)
        n_ok = sum(1 for g in out if g)
        log("%s: %d of %d made" % (what, n_ok, len(items)) + ("" if n_ok == len(items) else "  FLAG"))
        return out



def _find(o, test):
    """first value in a nested Tapir reply that passes test"""
    if test(o):
        return o
    for v in (o.values() if isinstance(o, dict) else o if isinstance(o, list) else []):
        r = _find(v, test)
        if r is not None:
            return r
    return None


def make_ext_comp(ac):
    """v9: the Bergama materials + outer wall composite (made or overwritten by name); its attributeId or None"""
    def heads(ty):
        return dict((a.get("name"), a) for a in (ac.t("GetAttributesByType", {"attributeType": ty}).get("attributes") or []))
    fl, sf = heads("Fill"), heads("Surface")
    bm = []
    for k, (nm, fill, surf, prio) in EXT_MATS.items():
        # v9 (Aras 13:06 UTC: outer walls drawn solid black): cut fill pens were left to the defaults (black on a
        # black window background); now AcBuild's CUT_FILL_PEN 1 on background pen 0 (transparent)
        d = {"name": nm, "connPriority": prio, "cutFillPen": 1, "cutFillBackgroundPen": 0}
        if fill in fl and fl[fill].get("index") is not None:
            d["cutFillIndex"] = int(fl[fill]["index"])
        if surf in sf and sf[surf].get("index") is not None:
            d["cutSurfaceIndex"] = int(sf[surf]["index"])
        bm.append(d)
    # v9 (13:09 UTC walls still black): take cut fill pens from a template material with the same cut fill
    # (template: pens 163-177, background -1); pen 1 on bg 0 drew the dense hatches nearly solid black
    try:
        tm = heads("BuildingMaterial")
        det = ac.t("GetBuildingMaterials", {"attributeIds": [{"attributeId": a.get("attributeId")}
                                                             for n, a in tm.items() if n and not n.startswith("Bergama")],
                                            "fields": ["cutFillIndex", "cutFillPen", "cutFillBackgroundPen"]})
        rows = det.get("attributes") or det.get("buildingMaterials") or []
        by_fill = {}
        for r in rows:
            r = r.get("buildingMaterial") or r
            if r.get("cutFillIndex") is not None and r.get("cutFillPen") is not None:
                by_fill.setdefault(int(r["cutFillIndex"]), (r["cutFillPen"], r.get("cutFillBackgroundPen", -1)))
        for d in bm:
            if d.get("cutFillIndex") in by_fill:
                d["cutFillPen"], d["cutFillBackgroundPen"] = by_fill[d["cutFillIndex"]]
            else:   # no template material with that fill (EPS): pen 174 / bg -1 like the template insulations (laptop read)
                d["cutFillPen"], d["cutFillBackgroundPen"] = 174, -1
        log("wall material cut pens from the template: %s" % ", ".join(
            "%s %s/%s" % (d["name"], d["cutFillPen"], d["cutFillBackgroundPen"]) for d in bm))
    except Exception as ex:
        log("wall material pens not read from the template (%s): pen 1 / bg 0 kept" % ex)
    ac.t("CreateBuildingMaterials", {"overwriteExisting": True, "buildingMaterialDataArray": bm})
    bh = heads("BuildingMaterial")
    lt = list((ac.t("GetAttributesByType", {"attributeType": "Line"}).get("attributes") or []))
    sol = next((a for a in lt if (a.get("name") or "").lower().startswith("solid")), lt[0] if lt else None)
    skins = [{"type": t_, "buildingMaterialId": {"attributeId": bh[EXT_MATS[m_][0]]["attributeId"]}, "framePen": 1,
              "thickness": d_} for t_, m_, d_ in EXT_SKINS]
    seps = [{"lineTypeId": {"attributeId": sol["attributeId"]}, "linePen": 1} for _ in range(len(skins) + 1)]
    ac.t("CreateComposites", {"overwriteExisting": True, "compositeDataArray": [
        {"name": EXT_COMP, "useWith": ["Wall"], "skins": skins, "separators": seps}]})
    c = heads("Composite").get(EXT_COMP)
    return (c.get("attributeId") or {"guid": c.get("guid")}) if c else None


def _seg_poly(a, b, poly):
    """v9: wall line a-b runs under the facet footprint (a sample point every 0.2 m inside it)"""
    ax, ay, bx, by = a["x"], a["y"], b["x"], b["y"]
    n = max(2, int(math.hypot(bx - ax, by - ay) / 0.2) + 1)
    for k in range(n + 1):
        x, y = ax + (bx - ax) * k / n, ay + (by - ay) * k / n
        if 0 < k < n and _pin(x, y, poly):
            return True
    return False


def _pin(x, y, pts):
    c = False
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            c = not c
    return c



DATA = json.loads(r'''{"EXT":[{"a":[68.253,8.041],"b":[68.253,2.635],"kind":"glass","bld":"E","fi":0,"z":0.0,"h":3.5,"trim":false},{"a":[68.253,2.635],"b":[73.566,4.375],"kind":"glass","bld":"E","fi":0,"z":0.0,"h":3.5,"trim":false},{"a":[73.566,4.375],"b":[76.187,4.375],"kind":"glass","bld":"E","fi":0,"z":0.0,"h":3.5,"trim":false,"doors":[{"s":1.254,"w":1.8,"h":2.4,"tag":"cafe -> covered south"}]},{"a":[76.187,4.375],"b":[76.187,2.519],"kind":"solid","bld":"E","fi":0,"z":0.0,"h":3.5,"trim":false,"wins":[{"s":0.928,"w":0.96,"h":1.6,"sill":0.9}]},{"a":[76.187,2.519],"b":[81.429,4.422],"kind":"glass","bld":"E","fi":0,"z":0.0,"h":3.5,"trim":false},{"a":[81.429,4.422],"b":[84.104,4.422],"kind":"glass","bld":"E","fi":0,"z":0.0,"h":3.5,"trim":false},{"a":[84.104,4.422],"b":[84.104,2.635],"kind":"solid","bld":"E","fi":0,"z":0.0,"h":3.5,"trim":false,"wins":[{"s":0.893,"w":0.89,"h":1.6,"sill":0.9}]},{"a":[84.104,2.635],"b":[89.257,4.445],"kind":"glass","bld":"E","fi":0,"z":0.0,"h":3.5,"trim":false},{"a":[89.257,4.445],"b":[91.967,4.445],"kind":"glass","bld":"E","fi":0,"z":0.0,"h":3.5,"trim":false},{"a":[91.967,4.445],"b":[91.967,2.519],"kind":"solid","bld":"E","fi":0,"z":0.0,"h":3.5,"trim":false,"wins":[{"s":0.963,"w":1.03,"h":1.6,"sill":0.9}]},{"a":[91.967,2.519],"b":[97.387,4.468],"kind":"glass","bld":"E","fi":0,"z":0.0,"h":3.5,"trim":false},{"a":[97.387,4.468],"b":[104.234,4.468],"kind":"glass","bld":"E","fi":0,"z":0.0,"h":3.5,"trim":false,"doors":[{"s":1.827,"w":1.8,"h":2.4,"tag":"swap -> covered south"}]},{"a":[104.234,4.468],"b":[104.234,26.197],"kind":"solid","bld":"E","fi":0,"z":0.0,"h":3.5,"trim":false,"doors":[{"s":16.207,"w":2.0,"h":2.4,"tag":"hall east exit"},{"s":5.21,"w":1.2,"h":2.1,"tag":"store service door"}],"wins":[{"s":12.008,"w":5.8,"h":1.6,"sill":0.9}]},{"a":[104.234,26.197],"b":[63.819,26.197],"kind":"solid","bld":"E","fi":0,"z":0.0,"h":3.5,"trim":false,"wins":[{"s":25.323,"w":5.62,"h":1.6,"sill":0.9},{"s":31.24,"w":5.62,"h":1.6,"sill":0.9},{"s":37.156,"w":5.62,"h":1.6,"sill":0.9},{"s":16.242,"w":3.45,"h":1.6,"sill":0.9},{"s":19.991,"w":3.45,"h":1.6,"sill":0.9},{"s":2.561,"w":4.22,"h":1.6,"sill":0.9},{"s":7.084,"w":4.22,"h":1.6,"sill":0.9},{"s":11.606,"w":4.22,"h":1.6,"sill":0.9}]},{"a":[63.819,26.197],"b":[63.819,17.908],"kind":"glass","bld":"E","fi":0,"z":0.0,"h":3.5,"trim":false,"doors":[{"s":2.523,"w":2.0,"h":2.4,"tag":"exhibition -> plaza"}]},{"a":[63.819,17.908],"b":[68.253,8.041],"kind":"glass","bld":"E","fi":0,"z":0.0,"h":3.5,"trim":false,"doors":[{"s":5.401,"w":2.4,"h":2.4,"tag":"main entrance (plaza)"}]},{"a":[68.253,8.041],"b":[68.253,2.635],"kind":"glass","bld":"E","fi":1,"z":0.0,"h":6.5,"trim":true},{"a":[68.253,2.635],"b":[73.566,4.375],"kind":"glass","bld":"E","fi":1,"z":0.0,"h":6.5,"trim":true},{"a":[73.566,4.375],"b":[76.187,4.375],"kind":"glass","bld":"E","fi":1,"z":0.0,"h":6.5,"trim":true,"doors":[{"s":1.254,"w":1.2,"h":2.1,"tag":"co-working -> terrace"}]},{"a":[76.187,4.375],"b":[76.187,2.519],"kind":"solid","bld":"E","fi":1,"z":0.0,"h":6.5,"trim":true,"wins":[{"s":0.928,"w":0.96,"h":1.6,"sill":0.9}]},{"a":[76.187,2.519],"b":[81.429,4.422],"kind":"glass","bld":"E","fi":1,"z":0.0,"h":6.5,"trim":true},{"a":[81.429,4.422],"b":[84.104,4.422],"kind":"glass","bld":"E","fi":1,"z":0.0,"h":6.5,"trim":true},{"a":[84.104,4.422],"b":[84.104,2.635],"kind":"solid","bld":"E","fi":1,"z":0.0,"h":6.5,"trim":true,"wins":[{"s":0.893,"w":0.89,"h":0.6,"sill":1.8}]},{"a":[84.104,2.635],"b":[89.257,4.445],"kind":"glass","bld":"E","fi":1,"z":0.0,"h":6.5,"trim":true},{"a":[89.257,4.445],"b":[91.967,4.445],"kind":"glass","bld":"E","fi":1,"z":0.0,"h":6.5,"trim":true,"doors":[{"s":1.76,"w":1.2,"h":2.1,"tag":"landing -> terrace (2nd exit)"}]},{"a":[91.967,4.445],"b":[91.967,2.519],"kind":"solid","bld":"E","fi":1,"z":0.0,"h":6.5,"trim":true,"wins":[{"s":0.963,"w":1.03,"h":1.6,"sill":0.9}]},{"a":[91.967,2.519],"b":[97.387,4.468],"kind":"glass","bld":"E","fi":1,"z":0.0,"h":6.5,"trim":true},{"a":[97.387,4.468],"b":[104.234,4.468],"kind":"glass","bld":"E","fi":1,"z":0.0,"h":6.5,"trim":true,"doors":[{"s":3.227,"w":1.5,"h":2.1,"tag":"kids -> terrace"}]},{"a":[104.234,4.468],"b":[104.234,26.197],"kind":"solid","bld":"E","fi":1,"z":0.0,"h":6.5,"trim":true,"wins":[{"s":13.951,"w":4.69,"h":1.6,"sill":0.9},{"s":18.936,"w":4.69,"h":1.6,"sill":0.9},{"s":2.965,"w":5.03,"h":1.6,"sill":0.9},{"s":8.294,"w":5.03,"h":1.6,"sill":0.9}]},{"a":[104.234,26.197],"b":[63.819,26.197],"kind":"solid","bld":"E","fi":1,"z":0.0,"h":6.5,"trim":true,"wins":[{"s":25.323,"w":5.62,"h":1.6,"sill":0.9},{"s":31.24,"w":5.62,"h":1.6,"sill":0.9},{"s":37.156,"w":5.62,"h":1.6,"sill":0.9},{"s":16.242,"w":3.45,"h":1.6,"sill":0.9},{"s":19.991,"w":3.45,"h":1.6,"sill":0.9},{"s":13.217,"w":1.0,"h":1.6,"sill":0.9},{"s":3.242,"w":5.58,"h":1.6,"sill":0.9},{"s":9.126,"w":5.58,"h":1.6,"sill":0.9}]},{"a":[63.819,26.197],"b":[63.819,17.908],"kind":"glass","bld":"E","fi":1,"z":0.0,"h":6.5,"trim":true},{"a":[63.819,17.908],"b":[68.253,8.041],"kind":"glass","bld":"E","fi":1,"z":0.0,"h":6.5,"trim":true,"doors":[{"s":5.401,"w":2.4,"h":2.4,"tag":"terrace lobby <- ramp"}]},{"a":[53.347,25.405],"b":[48.607,29.335],"kind":"solid","bld":"W","fi":0,"z":0.0,"h":6.5,"trim":true,"wins":[{"s":3.078,"w":5.26,"h":1.6,"sill":0.9}]},{"a":[48.607,29.335],"b":[29.095,29.395],"kind":"solid","bld":"W","fi":0,"z":0.0,"h":6.5,"trim":true,"wins":[{"s":13.824,"w":3.29,"h":1.6,"sill":0.9},{"s":17.416,"w":3.29,"h":1.6,"sill":0.9},{"s":6.054,"w":3.35,"h":1.6,"sill":0.9},{"s":9.704,"w":3.35,"h":1.6,"sill":0.9},{"s":2.015,"w":3.13,"h":0.6,"sill":1.8}]},{"a":[29.095,29.395],"b":[29.087,17.456],"kind":"solid","bld":"W","fi":0,"z":0.0,"h":6.5,"trim":true,"wins":[{"s":6.638,"w":3.03,"h":1.6,"sill":0.9},{"s":9.972,"w":3.03,"h":1.6,"sill":0.9},{"s":2.386,"w":3.87,"h":1.6,"sill":0.9}]},{"a":[29.087,17.456],"b":[31.853,17.456],"kind":"glass","bld":"W","fi":0,"z":0.0,"h":6.5,"trim":true,"doors":[{"s":1.344,"w":1.8,"h":2.4,"tag":"reading -> terrace"}]},{"a":[31.853,17.456],"b":[31.853,16.015],"kind":"solid","bld":"W","fi":0,"z":0.0,"h":6.5,"trim":true,"wins":[]},{"a":[31.853,16.015],"b":[36.732,17.493],"kind":"glass","bld":"W","fi":0,"z":0.0,"h":6.5,"trim":true},{"a":[36.732,17.493],"b":[39.28,17.493],"kind":"glass","bld":"W","fi":0,"z":0.0,"h":6.5,"trim":true},{"a":[39.28,17.493],"b":[39.28,16.071],"kind":"solid","bld":"W","fi":0,"z":0.0,"h":6.5,"trim":true,"wins":[]},{"a":[39.28,16.071],"b":[44.059,17.493],"kind":"glass","bld":"W","fi":0,"z":0.0,"h":6.5,"trim":true},{"a":[44.059,17.493],"b":[46.477,17.493],"kind":"glass","bld":"W","fi":0,"z":0.0,"h":6.5,"trim":true},{"a":[46.477,17.493],"b":[46.473,15.886],"kind":"solid","bld":"W","fi":0,"z":0.0,"h":6.5,"trim":true,"wins":[]},{"a":[46.473,15.886],"b":[51.721,17.548],"kind":"glass","bld":"W","fi":0,"z":0.0,"h":6.5,"trim":true},{"a":[51.721,17.548],"b":[53.425,17.548],"kind":"glass","bld":"W","fi":0,"z":0.0,"h":6.5,"trim":true},{"a":[53.425,17.548],"b":[53.347,25.405],"kind":"glass","bld":"W","fi":0,"z":0.0,"h":6.5,"trim":true,"doors":[{"s":3.127,"w":2.4,"h":2.4,"tag":"west entry (plaza)"}]}],"IW":[{"a":[82.119,19.885],"b":[82.099,26.197],"kind":"fixed","fi":0,"za":"E01","zb":"E04","doors":[]},{"a":[82.119,11.157],"b":[82.099,17.906],"kind":"fixed","fi":0,"za":"E03","zb":"E06","doors":[]},{"a":[82.099,4.422],"b":[82.119,11.197],"kind":"fixed","fi":0,"za":"E03","zb":"E08","doors":[{"s":5.756,"w":1.2,"h":2.1,"tag":"kitchen -> cafe"}]},{"a":[90.097,19.905],"b":[90.097,26.197],"kind":"fixed","fi":0,"za":"E04","zb":"E09","doors":[]},{"a":[82.119,17.926],"b":[86.138,17.906],"kind":"fixed","fi":0,"za":"E05","zb":"E06","doors":[{"s":0.7,"w":0.9,"h":2.1,"tag":"WC women"}]},{"a":[86.098,17.906],"b":[90.117,17.926],"kind":"fixed","fi":0,"za":"E05","zb":"E07","doors":[{"s":0.72,"w":0.9,"h":2.1,"tag":"WC men"}]},{"a":[90.097,17.906],"b":[90.097,19.905],"kind":"fixed","fi":0,"za":"E05","zb":"E09","doors":[{"s":1.0,"w":1.2,"h":2.1,"tag":"corridor -> hall (acoustic)"}]},{"a":[86.098,11.177],"b":[86.098,17.906],"kind":"fixed","fi":0,"za":"E06","zb":"E07","doors":[]},{"a":[82.119,11.197],"b":[86.118,11.197],"kind":"fixed","fi":0,"za":"E06","zb":"E08","doors":[]},{"a":[86.118,11.197],"b":[90.117,11.197],"kind":"fixed","fi":0,"za":"E07","zb":"E08","doors":[]},{"a":[90.117,13.157],"b":[90.097,17.906],"kind":"fixed","fi":0,"za":"E07","zb":"E09","doors":[]},{"a":[90.097,11.177],"b":[90.117,13.197],"kind":"fixed","fi":0,"za":"E07","zb":"E10","doors":[]},{"a":[90.097,4.445],"b":[90.097,11.177],"kind":"fixed","fi":0,"za":"E08","zb":"E10","doors":[]},{"a":[90.117,13.197],"b":[101.134,13.177],"kind":"slide","fi":0,"za":"E09","zb":"E10","doors":[{"s":5.509,"w":1.2,"h":2.1,"tag":"hall <-> swap (panels open)"}]},{"a":[101.094,13.177],"b":[104.234,13.197],"kind":"fixed","fi":0,"za":"E09","zb":"E11","doors":[{"s":1.57,"w":1.2,"h":2.1,"tag":"hall -> store"}]},{"a":[101.094,4.468],"b":[101.094,13.177],"kind":"fixed","fi":0,"za":"E10","zb":"E11","doors":[{"s":4.354,"w":0.9,"h":2.1,"tag":"swap -> store"}]},{"a":[36.849,24.674],"b":[29.092,24.654],"kind":"slide","fi":0,"za":"W01","zb":"W02","doors":[{"s":3.879,"w":1.0,"h":2.1,"tag":"W01/W02"}]},{"a":[44.628,24.654],"b":[36.809,24.674],"kind":"slide","fi":0,"za":"W01","zb":"W03","doors":[{"s":3.909,"w":1.0,"h":2.1,"tag":"W01/W03"}]},{"a":[44.628,21.355],"b":[44.608,24.674],"kind":"fixed","fi":0,"za":"W01","zb":"W05","doors":[]},{"a":[44.608,17.493],"b":[44.628,21.395],"kind":"slide","fi":0,"za":"W01","zb":"W06","doors":[{"s":1.951,"w":1.5,"h":2.1,"tag":"entry -> reading"}]},{"a":[36.809,24.674],"b":[36.809,29.372],"kind":"slide","fi":0,"za":"W02","zb":"W03","doors":[]},{"a":[44.628,25.354],"b":[44.608,29.347],"kind":"fixed","fi":0,"za":"W03","zb":"W04","doors":[]},{"a":[44.608,24.674],"b":[44.628,25.394],"kind":"fixed","fi":0,"za":"W03","zb":"W05","doors":[]},{"a":[44.628,25.394],"b":[48.607,25.394],"kind":"fixed","fi":0,"za":"W04","zb":"W05","doors":[]},{"a":[48.587,25.374],"b":[48.587,29.335],"kind":"fixed","fi":0,"za":"W04","zb":"W06","doors":[{"s":0.7,"w":0.9,"h":2.1,"tag":"WC women"}]},{"a":[44.628,21.395],"b":[48.607,21.375],"kind":"fixed","fi":0,"za":"W05","zb":"W06","doors":[]},{"a":[48.607,21.375],"b":[48.587,25.374],"kind":"fixed","fi":0,"za":"W05","zb":"W06","doors":[{"s":0.7,"w":0.9,"h":2.1,"tag":"WC men"}]},{"a":[82.099,19.905],"b":[82.099,26.197],"kind":"fixed","fi":1,"za":"E21","zb":"E24","doors":[]},{"a":[74.101,19.905],"b":[82.119,19.925],"kind":"slide","fi":1,"za":"E21","zb":"E25","doors":[{"s":4.009,"w":1.2,"h":2.1,"tag":"corridor -> yoga"}]},{"a":[63.819,19.925],"b":[74.141,19.905],"kind":"slide","fi":1,"za":"E21","zb":"E22","doors":[]},{"a":[82.119,17.886],"b":[74.121,17.886],"kind":"slide","fi":1,"za":"E23","zb":"E25","doors":[{"s":3.999,"w":1.2,"h":2.1,"tag":"corridor -> co-working"}]},{"a":[82.119,11.157],"b":[82.099,17.906],"kind":"fixed","fi":1,"za":"E23","zb":"E26","doors":[]},{"a":[82.099,4.422],"b":[82.119,11.197],"kind":"fixed","fi":1,"za":"E23","zb":"E28","doors":[]},{"a":[74.141,17.906],"b":[74.141,4.375],"kind":"slide","fi":1,"za":"E23","zb":"E22","doors":[]},{"a":[90.097,19.905],"b":[90.097,26.197],"kind":"fixed","fi":1,"za":"E24","zb":"E29","doors":[]},{"a":[82.099,17.906],"b":[86.138,17.906],"kind":"fixed","fi":1,"za":"E25","zb":"E26","doors":[{"s":0.72,"w":0.9,"h":2.1,"tag":"WC women"}]},{"a":[86.098,17.906],"b":[90.117,17.926],"kind":"fixed","fi":1,"za":"E25","zb":"E27","doors":[{"s":0.72,"w":0.9,"h":2.1,"tag":"WC men"}]},{"a":[90.097,17.906],"b":[90.097,19.905],"kind":"fixed","fi":1,"za":"E25","zb":"E29","doors":[{"s":1.0,"w":1.2,"h":2.1,"tag":"corridor -> east landing (acoustic)"}]},{"a":[86.098,11.177],"b":[86.098,17.906],"kind":"fixed","fi":1,"za":"E26","zb":"E27","doors":[]},{"a":[82.119,11.197],"b":[86.118,11.197],"kind":"fixed","fi":1,"za":"E26","zb":"E28","doors":[]},{"a":[86.118,11.197],"b":[90.117,11.197],"kind":"fixed","fi":1,"za":"E27","zb":"E28","doors":[]},{"a":[90.097,11.177],"b":[90.097,17.906],"kind":"fixed","fi":1,"za":"E27","zb":"E29","doors":[]},{"a":[90.097,4.445],"b":[90.097,11.177],"kind":"fixed","fi":1,"za":"E28","zb":"E29","doors":[{"s":3.366,"w":0.9,"h":2.1,"tag":"changing -> landing"}]},{"a":[91.916,15.656],"b":[91.896,26.197],"kind":"slide","fi":1,"za":"E29","zb":"E30","doors":[{"s":5.27,"w":1.2,"h":2.1,"tag":"landing -> dance"}]},{"a":[91.896,4.445],"b":[91.916,15.696],"kind":"slide","fi":1,"za":"E29","zb":"E31","doors":[{"s":5.626,"w":1.2,"h":2.1,"tag":"landing -> youth"}]},{"a":[91.916,15.696],"b":[99.135,15.676],"kind":"slide","fi":1,"za":"E30","zb":"E31","doors":[]},{"a":[99.095,15.676],"b":[104.234,15.696],"kind":"slide","fi":1,"za":"E30","zb":"E32","doors":[]},{"a":[99.095,4.468],"b":[99.095,15.676],"kind":"slide","fi":1,"za":"E31","zb":"E32","doors":[{"s":5.604,"w":1.2,"h":2.1,"tag":"youth <-> kids"}]}],"SLABS":[{"poly":[[68.253,8.041],[68.253,2.635],[73.566,4.375],[76.187,4.375],[76.187,2.519],[81.429,4.422],[84.104,4.422],[84.104,2.635],[89.257,4.445],[91.967,4.445],[91.967,2.519],[97.387,4.468],[104.234,4.468],[104.234,26.197],[63.819,26.197],[63.819,17.908]],"level":0.0,"fi":0,"tag":"GF slab east"},{"poly":[[53.347,25.405],[48.607,29.335],[29.095,29.395],[29.087,17.456],[31.853,17.456],[31.853,16.015],[36.732,17.493],[39.28,17.493],[39.28,16.071],[44.059,17.493],[46.477,17.493],[46.473,15.886],[51.721,17.548],[53.425,17.548]],"level":0.0,"fi":0,"tag":"GF slab west"},{"poly":[[68.253,8.041],[68.253,2.635],[73.566,4.375],[76.187,4.375],[76.187,2.519],[81.429,4.422],[84.104,4.422],[84.104,2.635],[89.257,4.445],[91.967,4.445],[91.967,2.519],[97.387,4.468],[104.234,4.468],[104.234,26.197],[63.819,26.197],[63.819,17.908]],"level":3.5,"fi":1,"tag":"F1 slab east","holes":[[[82.219,24.774],[82.219,20.075],[84.918,20.075],[84.918,24.774]],[[85.618,24.674],[85.618,22.175],[88.117,22.175],[88.117,24.674]]]},{"poly":[[24.256,18.005],[24.256,17.676],[29.062,17.676],[29.062,29.37],[29.075,29.37],[29.075,29.416],[48.55,29.355],[46.474,31.448],[24.28,31.346],[24.304,20.615]],"level":0.0,"fi":0,"tag":"terrace wrap (level 0, ASSUMED)"},{"poly":[[53.444,17.705],[53.444,17.676],[63.902,17.676],[63.841,17.812]],"level":0.0,"fi":0,"tag":"terrace wrap (level 0, ASSUMED)"},{"poly":[[73.57,4.355],[68.492,2.693],[68.492,1.37],[104.234,1.37],[104.234,4.448],[97.391,4.448],[91.947,2.491],[91.947,4.425],[89.26,4.425],[84.084,2.607],[84.084,4.402],[81.433,4.402],[76.167,2.491],[76.167,4.355]],"level":3.5,"fi":1,"tag":"terrace strip +3.50 (ASSUMED)"},{"poly":[[82.269,22.975],[84.868,22.975],[84.868,24.674],[82.269,24.674]],"level":1.75,"fi":0,"tag":"stair mid landing","t":0.2}],"ROOFS":[{"pts":[[63.519,17.843,7.637],[67.953,7.976,8.364],[67.953,2.222,8.788],[73.614,4.075,8.651],[75.887,4.075,8.651],[75.887,2.091,8.797],[81.482,4.122,8.648],[82.119,4.122,8.648],[82.119,26.497,7.0],[63.519,26.497,7.0]],"tag":"roof bay A (rises south)"},{"pts":[[90.117,26.497,8.644],[82.119,26.497,8.644],[82.119,4.122,6.997],[83.804,4.122,6.997],[83.804,2.212,6.856],[89.308,4.145,6.998],[90.117,4.145,6.998]],"tag":"roof bay B core (rises north)"},{"pts":[[104.534,26.497,7.0],[90.117,26.497,7.0],[90.117,4.145,8.646],[91.667,4.145,8.646],[91.667,2.093,8.797],[97.44,4.168,8.644],[104.534,4.168,8.644]],"tag":"roof bay C (rises south)"},{"pts":[[53.646,25.548,4.35],[48.716,29.634,4.003],[28.795,29.696,3.998],[28.787,17.156,5.061],[31.553,17.156,5.061],[31.553,15.611,5.192],[36.777,17.193,5.058],[38.98,17.193,5.058],[38.98,15.668,5.187],[44.102,17.193,5.058],[46.176,17.193,5.058],[46.172,15.476,5.203],[51.767,17.248,5.053],[53.728,17.248,5.053]],"tag":"west roof (rises south)"},{"pts":[[63.129,14.605,3.076],[66.357,7.533,3.331],[66.434,1.37,3.337],[68.492,1.37,3.5],[68.492,2.693,3.5],[68.233,2.608,3.479],[68.233,8.036,3.479],[63.902,17.676,3.137],[53.444,17.676,2.309],[53.445,17.528,2.31],[51.724,17.528,2.173],[46.453,15.859,1.756],[46.457,17.473,1.757],[44.062,17.473,1.567],[39.26,16.044,1.187],[39.26,17.473,1.187],[36.735,17.473,0.988],[31.833,15.988,0.6],[31.833,17.436,0.6],[29.067,17.436,0.381],[29.067,17.456,0.381],[29.062,17.456,0.381],[29.062,17.676,0.381],[24.256,17.676,0.0],[24.256,14.406,0.0]],"tag":"terrace ramp (1:13)"}],"GAB":[{"a":[82.019,4.469],"b":[82.019,15.331],"tag":"gable A/B south"},{"a":[82.219,15.331],"b":[82.219,26.194],"tag":"gable A/B north"},{"a":[90.217,4.469],"b":[90.217,15.331],"tag":"gable B/C south"},{"a":[90.017,15.331],"b":[90.017,26.194],"tag":"gable B/C north"}],"STAIRS":[{"baseLinePoints":[{"x":82.319,"y":20.175},{"x":82.319,"y":22.975}],"zCoordinate":0.0,"floorIndex":0,"totalHeight":1.75,"flightWidth":1.2,"stepNum":10,"riserHeight":0.175,"treadDepth":0.28,"_tag":"flight 1"},{"baseLinePoints":[{"x":84.818,"y":22.975},{"x":84.818,"y":20.175}],"zCoordinate":1.75,"floorIndex":0,"totalHeight":1.75,"flightWidth":1.2,"stepNum":10,"riserHeight":0.175,"treadDepth":0.28,"_tag":"flight 2"}],"ZONES":[{"no":"E01","name":"Exhibition hall","cat":"Hub calm public","fi":0,"poly":[[82.044,17.981],[82.044,25.947],[64.069,25.947],[64.069,17.981]],"area":143.2,"stamp":[73.057,21.964]},{"no":"E02","name":"Foyer + info","cat":"Hub calm public","fi":0,"poly":[[74.046,4.625],[74.046,17.831],[64.128,17.831],[68.503,8.094],[68.503,2.98],[73.526,4.625]],"area":98.6,"stamp":[70.181,12.962]},{"no":"E03","name":"Cafe + lounge","cat":"Hub calm public","fi":0,"poly":[[82.044,4.672],[82.044,17.831],[74.196,17.831],[74.196,4.625],[76.437,4.625],[76.437,2.876],[81.385,4.672]],"area":107.8,"stamp":[78.12,11.251]},{"no":"E04","name":"Stair + lift","cat":"Hub core + service","fi":0,"poly":[[82.194,25.947],[82.194,19.98],[90.042,19.98],[90.042,25.947]],"area":46.8,"stamp":[86.118,22.964]},{"no":"E05","name":"Core corridor","cat":"Hub circulation","fi":0,"poly":[[90.042,19.83],[82.194,19.83],[82.194,17.981],[90.042,17.981]],"area":14.5,"stamp":[86.118,18.906]},{"no":"E06","name":"WC women","cat":"Hub core + service","fi":0,"poly":[[86.043,17.831],[82.194,17.831],[82.194,11.252],[86.043,11.252]],"area":25.3,"stamp":[84.118,14.542]},{"no":"E07","name":"WC men","cat":"Hub core + service","fi":0,"poly":[[90.042,17.831],[86.193,17.831],[86.193,11.252],[90.042,11.252]],"area":25.3,"stamp":[88.117,14.542]},{"no":"E08","name":"Cafe kitchen + store","cat":"Hub core + service","fi":0,"poly":[[90.042,4.695],[90.042,11.102],[82.194,11.102],[82.194,4.672],[84.354,4.672],[84.354,2.988],[89.214,4.695]],"area":54.5,"stamp":[86.118,7.899]},{"no":"E09","name":"Multipurpose hall","cat":"Hub noisy / active","fi":0,"poly":[[90.192,25.947],[90.192,13.252],[103.984,13.252],[103.984,25.947]],"area":175.1,"stamp":[97.088,19.599]},{"no":"E10","name":"Swap + repair","cat":"Hub noisy / active","fi":0,"poly":[[101.039,4.718],[101.039,13.102],[90.192,13.102],[90.192,4.695],[92.217,4.695],[92.217,2.875],[97.344,4.718]],"area":95.7,"stamp":[95.616,8.91]},{"no":"E11","name":"Hall store","cat":"Hub core + service","fi":0,"poly":[[103.984,13.102],[101.189,13.102],[101.189,4.718],[103.984,4.718]],"area":23.4,"stamp":[102.587,8.91]},{"no":"W01","name":"Reading room + library","cat":"Hub quiet","fi":0,"poly":[[44.553,17.743],[44.553,24.599],[29.342,24.599],[29.337,17.706],[32.103,17.706],[32.103,16.352],[36.695,17.743],[39.53,17.743],[39.53,16.406],[44.022,17.743]],"area":110.6,"stamp":[36.946,21.171]},{"no":"W02","name":"Quiet study room 1","cat":"Hub quiet","fi":0,"poly":[[29.342,24.749],[36.754,24.749],[36.754,29.122],[29.345,29.145]],"area":32.5,"stamp":[33.049,26.935]},{"no":"W03","name":"Quiet study room 2","cat":"Hub quiet","fi":0,"poly":[[36.904,29.121],[36.904,24.749],[44.553,24.749],[44.553,29.097]],"area":33.3,"stamp":[40.729,26.923]},{"no":"W04","name":"WC women","cat":"Hub core + service","fi":0,"poly":[[44.703,29.097],[44.703,25.449],[48.532,25.449],[48.532,29.073],[48.517,29.085]],"area":13.9,"stamp":[46.617,27.261]},{"no":"W05","name":"WC men","cat":"Hub core + service","fi":0,"poly":[[48.532,25.299],[44.703,25.299],[44.703,21.45],[48.532,21.45]],"area":14.7,"stamp":[46.617,23.374]},{"no":"W06","name":"Entry + info","cat":"Hub calm public","fi":0,"poly":[[44.703,21.3],[44.703,17.743],[46.728,17.743],[46.724,16.228],[51.682,17.798],[53.173,17.798],[53.098,25.287],[48.682,28.949],[48.682,21.3]],"area":59.4,"stamp":[50.9,23.293]},{"no":"E21","name":"Yoga studio","cat":"Hub quiet","fi":1,"poly":[[64.069,19.98],[82.044,19.98],[82.044,25.947],[64.069,25.947]],"area":107.2,"stamp":[73.057,22.964]},{"no":"E23","name":"Co-working","cat":"Hub quiet","fi":1,"poly":[[82.044,4.672],[82.044,17.831],[74.196,17.831],[74.196,4.625],[76.437,4.625],[76.437,2.876],[81.385,4.672]],"area":107.8,"stamp":[78.12,11.251]},{"no":"E24","name":"Stair + lift","cat":"Hub core + service","fi":1,"poly":[[82.194,25.947],[82.194,19.98],[90.042,19.98],[90.042,25.947]],"area":46.8,"stamp":[86.118,22.964]},{"no":"E25","name":"Core corridor","cat":"Hub circulation","fi":1,"poly":[[90.042,19.83],[74.196,19.83],[74.196,17.981],[90.042,17.981]],"area":29.3,"stamp":[82.119,18.906]},{"no":"E26","name":"WC women","cat":"Hub core + service","fi":1,"poly":[[86.043,17.831],[82.194,17.831],[82.194,11.252],[86.043,11.252]],"area":25.3,"stamp":[84.118,14.542]},{"no":"E27","name":"WC men","cat":"Hub core + service","fi":1,"poly":[[90.042,17.831],[86.193,17.831],[86.193,11.252],[90.042,11.252]],"area":25.3,"stamp":[88.117,14.542]},{"no":"E28","name":"Changing + lockers","cat":"Hub core + service","fi":1,"poly":[[90.042,4.695],[90.042,11.102],[82.194,11.102],[82.194,4.672],[84.354,4.672],[84.354,2.988],[89.214,4.695]],"area":54.5,"stamp":[86.118,7.899]},{"no":"E29","name":"East landing","cat":"Hub circulation","fi":1,"poly":[[91.841,4.695],[91.841,25.947],[90.192,25.947],[90.192,4.695]],"area":35.1,"stamp":[91.017,15.321]},{"no":"E30","name":"Dance / movement studio","cat":"Hub noisy / active","fi":1,"poly":[[91.991,25.947],[91.991,15.751],[103.984,15.751],[103.984,25.947]],"area":122.3,"stamp":[97.988,20.849]},{"no":"E31","name":"Youth + gaming lounge","cat":"Hub noisy / active","fi":1,"poly":[[91.991,15.601],[91.991,4.695],[92.217,4.695],[92.217,2.875],[97.344,4.718],[99.04,4.718],[99.04,15.601]],"area":81.4,"stamp":[95.516,10.16]},{"no":"E32","name":"Kids play room","cat":"Hub noisy / active","fi":1,"poly":[[103.984,15.601],[99.19,15.601],[99.19,4.718],[103.984,4.718]],"area":52.2,"stamp":[101.587,10.16]},{"no":"E22","name":"Terrace lobby + reading lounge","cat":"Hub calm public","fi":1,"poly":[[74.046,4.625],[74.046,19.83],[64.069,19.83],[64.069,17.961],[68.503,8.094],[68.503,2.98],[73.526,4.625]],"area":118.6,"stamp":[70.166,13.028]}],"ZCAT":[["Hub quiet","A2C3C9"],["Hub calm public","E8DDB5"],["Hub noisy / active","E3A497"],["Hub core + service","C9C7C8"],["Hub circulation","FFFFFF"]],"OBJ":[{"libraryPartName":"Desk","coordinates":{"x":68.779,"y":12.755,"z":0.0},"angle":4.413},{"libraryPartName":"Office Chair 02","coordinates":{"x":69.279,"y":12.339,"z":0.0},"angle":4.413},{"libraryPartName":"Lockers","coordinates":{"x":64.921,"y":16.871,"z":0.0},"angle":1.993},{"libraryPartName":"Lockers","coordinates":{"x":67.872,"y":10.304,"z":0.0},"angle":1.993},{"libraryPartName":"Ottoman 01","coordinates":{"x":73.421,"y":6.63,"z":0.0},"angle":4.712},{"libraryPartName":"Ottoman 01","coordinates":{"x":73.421,"y":7.13,"z":0.0},"angle":4.712},{"libraryPartName":"Ottoman 01","coordinates":{"x":73.421,"y":9.63,"z":0.0},"angle":4.712},{"libraryPartName":"Ottoman 01","coordinates":{"x":73.421,"y":10.13,"z":0.0},"angle":4.712},{"libraryPartName":"Ottoman 01","coordinates":{"x":73.421,"y":12.63,"z":0.0},"angle":4.712},{"libraryPartName":"Ottoman 01","coordinates":{"x":73.421,"y":13.13,"z":0.0},"angle":4.712},{"libraryPartName":"Cupboard","coordinates":{"x":78.296,"y":7.031,"z":0.0},"angle":1.571},{"libraryPartName":"Cupboard","coordinates":{"x":78.296,"y":5.831,"z":0.0},"angle":1.571},{"libraryPartName":"Cupboard","coordinates":{"x":78.296,"y":4.631,"z":0.0},"angle":1.571},{"libraryPartName":"Bar Stool","coordinates":{"x":77.346,"y":7.781,"z":0.0},"angle":1.571},{"libraryPartName":"Bar Stool","coordinates":{"x":77.346,"y":6.881,"z":0.0},"angle":1.571},{"libraryPartName":"Bar Stool","coordinates":{"x":77.346,"y":5.981,"z":0.0},"angle":1.571},{"libraryPartName":"Bar Stool","coordinates":{"x":77.346,"y":5.081,"z":0.0},"angle":1.571},{"libraryPartName":"Round Table 01","coordinates":{"x":80.046,"y":16.381,"z":0.0},"angle":1.571},{"libraryPartName":"Chair 02","coordinates":{"x":80.246,"y":15.731,"z":0.0},"angle":3.142},{"libraryPartName":"Chair 02","coordinates":{"x":79.846,"y":17.031,"z":0.0},"angle":0.0},{"libraryPartName":"Chair 02","coordinates":{"x":80.696,"y":16.581,"z":0.0},"angle":4.712},{"libraryPartName":"Chair 02","coordinates":{"x":79.396,"y":16.181,"z":0.0},"angle":1.571},{"libraryPartName":"Round Table 01","coordinates":{"x":80.046,"y":13.081,"z":0.0},"angle":1.571},{"libraryPartName":"Chair 02","coordinates":{"x":80.246,"y":12.431,"z":0.0},"angle":3.142},{"libraryPartName":"Chair 02","coordinates":{"x":79.846,"y":13.731,"z":0.0},"angle":0.0},{"libraryPartName":"Chair 02","coordinates":{"x":80.696,"y":13.281,"z":0.0},"angle":4.712},{"libraryPartName":"Chair 02","coordinates":{"x":79.396,"y":12.881,"z":0.0},"angle":1.571},{"libraryPartName":"Round Table 01","coordinates":{"x":80.046,"y":6.481,"z":0.0},"angle":1.571},{"libraryPartName":"Chair 02","coordinates":{"x":80.246,"y":5.831,"z":0.0},"angle":3.142},{"libraryPartName":"Chair 02","coordinates":{"x":79.846,"y":7.131,"z":0.0},"angle":0.0},{"libraryPartName":"Chair 02","coordinates":{"x":80.696,"y":6.681,"z":0.0},"angle":4.712},{"libraryPartName":"Chair 02","coordinates":{"x":79.396,"y":6.281,"z":0.0},"angle":1.571},{"libraryPartName":"Cupboard","coordinates":{"x":88.542,"y":10.472,"z":0.0},"angle":0.0},{"libraryPartName":"Cupboard","coordinates":{"x":86.142,"y":10.472,"z":0.0},"angle":0.0},{"libraryPartName":"Cupboard","coordinates":{"x":83.742,"y":10.472,"z":0.0},"angle":0.0},{"libraryPartName":"Refrigerator","coordinates":{"x":82.824,"y":7.602,"z":0.0},"angle":1.571},{"libraryPartName":"Refrigerator","coordinates":{"x":82.824,"y":5.652,"z":0.0},"angle":1.571},{"libraryPartName":"Cupboard","coordinates":{"x":89.412,"y":6.195,"z":0.0},"angle":4.712},{"libraryPartName":"Cupboard","coordinates":{"x":89.412,"y":8.595,"z":0.0},"angle":4.712},{"libraryPartName":"Round Table 01","coordinates":{"x":96.309,"y":16.452,"z":0.0},"angle":3.142},{"libraryPartName":"Chair 02","coordinates":{"x":96.959,"y":16.652,"z":0.0},"angle":4.712},{"libraryPartName":"Chair 02","coordinates":{"x":95.659,"y":16.252,"z":0.0},"angle":1.571},{"libraryPartName":"Chair 02","coordinates":{"x":96.109,"y":17.102,"z":0.0},"angle":0.0},{"libraryPartName":"Chair 02","coordinates":{"x":96.509,"y":15.802,"z":0.0},"angle":3.142},{"libraryPartName":"Round Table 01","coordinates":{"x":99.809,"y":16.452,"z":0.0},"angle":3.142},{"libraryPartName":"Chair 02","coordinates":{"x":100.459,"y":16.652,"z":0.0},"angle":4.712},{"libraryPartName":"Chair 02","coordinates":{"x":99.159,"y":16.252,"z":0.0},"angle":1.571},{"libraryPartName":"Chair 02","coordinates":{"x":99.609,"y":17.102,"z":0.0},"angle":0.0},{"libraryPartName":"Chair 02","coordinates":{"x":100.009,"y":15.802,"z":0.0},"angle":3.142},{"libraryPartName":"Round Table 01","coordinates":{"x":92.809,"y":19.952,"z":0.0},"angle":3.142},{"libraryPartName":"Chair 02","coordinates":{"x":93.459,"y":20.152,"z":0.0},"angle":4.712},{"libraryPartName":"Chair 02","coordinates":{"x":92.159,"y":19.752,"z":0.0},"angle":1.571},{"libraryPartName":"Chair 02","coordinates":{"x":92.609,"y":20.602,"z":0.0},"angle":0.0},{"libraryPartName":"Chair 02","coordinates":{"x":93.009,"y":19.302,"z":0.0},"angle":3.142},{"libraryPartName":"Round Table 01","coordinates":{"x":96.309,"y":19.952,"z":0.0},"angle":3.142},{"libraryPartName":"Chair 02","coordinates":{"x":96.959,"y":20.152,"z":0.0},"angle":4.712},{"libraryPartName":"Chair 02","coordinates":{"x":95.659,"y":19.752,"z":0.0},"angle":1.571},{"libraryPartName":"Chair 02","coordinates":{"x":96.109,"y":20.602,"z":0.0},"angle":0.0},{"libraryPartName":"Chair 02","coordinates":{"x":96.509,"y":19.302,"z":0.0},"angle":3.142},{"libraryPartName":"Round Table 01","coordinates":{"x":99.809,"y":19.952,"z":0.0},"angle":3.142},{"libraryPartName":"Chair 02","coordinates":{"x":100.459,"y":20.152,"z":0.0},"angle":4.712},{"libraryPartName":"Chair 02","coordinates":{"x":99.159,"y":19.752,"z":0.0},"angle":1.571},{"libraryPartName":"Chair 02","coordinates":{"x":99.609,"y":20.602,"z":0.0},"angle":0.0},{"libraryPartName":"Chair 02","coordinates":{"x":100.009,"y":19.302,"z":0.0},"angle":3.142},{"libraryPartName":"Round Table 01","coordinates":{"x":92.809,"y":23.452,"z":0.0},"angle":3.142},{"libraryPartName":"Chair 02","coordinates":{"x":93.459,"y":23.652,"z":0.0},"angle":4.712},{"libraryPartName":"Chair 02","coordinates":{"x":92.159,"y":23.252,"z":0.0},"angle":1.571},{"libraryPartName":"Chair 02","coordinates":{"x":92.609,"y":24.102,"z":0.0},"angle":0.0},{"libraryPartName":"Chair 02","coordinates":{"x":93.009,"y":22.802,"z":0.0},"angle":3.142},{"libraryPartName":"Round Table 01","coordinates":{"x":96.309,"y":23.452,"z":0.0},"angle":3.142},{"libraryPartName":"Chair 02","coordinates":{"x":96.959,"y":23.652,"z":0.0},"angle":4.712},{"libraryPartName":"Chair 02","coordinates":{"x":95.659,"y":23.252,"z":0.0},"angle":1.571},{"libraryPartName":"Chair 02","coordinates":{"x":96.109,"y":24.102,"z":0.0},"angle":0.0},{"libraryPartName":"Chair 02","coordinates":{"x":96.509,"y":22.802,"z":0.0},"angle":3.142},{"libraryPartName":"Round Table 01","coordinates":{"x":99.809,"y":23.452,"z":0.0},"angle":3.142},{"libraryPartName":"Chair 02","coordinates":{"x":100.459,"y":23.652,"z":0.0},"angle":4.712},{"libraryPartName":"Chair 02","coordinates":{"x":99.159,"y":23.252,"z":0.0},"angle":1.571},{"libraryPartName":"Chair 02","coordinates":{"x":99.609,"y":24.102,"z":0.0},"angle":0.0},{"libraryPartName":"Chair 02","coordinates":{"x":100.009,"y":22.802,"z":0.0},"angle":3.142},{"libraryPartName":"Desk","coordinates":{"x":99.539,"y":12.472,"z":0.0},"angle":0.0},{"libraryPartName":"Desk","coordinates":{"x":92.739,"y":12.472,"z":0.0},"angle":0.0},{"libraryPartName":"Dining Table 01","coordinates":{"x":94.339,"y":10.602,"z":0.0},"angle":0.0,"dimensions":{"x":1.8,"y":0.8,"z":0.75}},{"libraryPartName":"Dining Table 01","coordinates":{"x":91.339,"y":10.602,"z":0.0},"angle":0.0,"dimensions":{"x":1.8,"y":0.8,"z":0.75}},{"libraryPartName":"Dining Table 01","coordinates":{"x":97.339,"y":8.002,"z":0.0},"angle":0.0,"dimensions":{"x":1.8,"y":0.8,"z":0.75}},{"libraryPartName":"Dining Table 01","coordinates":{"x":94.339,"y":8.002,"z":0.0},"angle":0.0,"dimensions":{"x":1.8,"y":0.8,"z":0.75}},{"libraryPartName":"Dining Table 01","coordinates":{"x":91.339,"y":8.002,"z":0.0},"angle":0.0,"dimensions":{"x":1.8,"y":0.8,"z":0.75}},{"libraryPartName":"Dining Table 01","coordinates":{"x":94.339,"y":5.402,"z":0.0},"angle":0.0,"dimensions":{"x":1.8,"y":0.8,"z":0.75}},{"libraryPartName":"Cupboard","coordinates":{"x":101.819,"y":5.602,"z":0.0},"angle":1.571},{"libraryPartName":"Cupboard","coordinates":{"x":103.354,"y":6.218,"z":0.0},"angle":4.712},{"libraryPartName":"Ottoman 01","coordinates":{"x":81.394,"y":25.322,"z":0.0},"angle":0.0},{"libraryPartName":"Ottoman 01","coordinates":{"x":80.894,"y":25.322,"z":0.0},"angle":0.0},{"libraryPartName":"Ottoman 01","coordinates":{"x":76.894,"y":25.322,"z":0.0},"angle":0.0},{"libraryPartName":"Ottoman 01","coordinates":{"x":76.394,"y":25.322,"z":0.0},"angle":0.0},{"libraryPartName":"Ottoman 01","coordinates":{"x":72.394,"y":25.322,"z":0.0},"angle":0.0},{"libraryPartName":"Ottoman 01","coordinates":{"x":71.894,"y":25.322,"z":0.0},"angle":0.0},{"libraryPartName":"Ottoman 01","coordinates":{"x":67.894,"y":25.322,"z":0.0},"angle":0.0},{"libraryPartName":"Ottoman 01","coordinates":{"x":67.394,"y":25.322,"z":0.0},"angle":0.0},{"libraryPartName":"Ottoman 01","coordinates":{"x":81.394,"y":21.372,"z":0.0},"angle":0.0},{"libraryPartName":"Ottoman 01","coordinates":{"x":80.894,"y":21.372,"z":0.0},"angle":0.0},{"libraryPartName":"Carpet","coordinates":{"x":66.203,"y":20.98,"z":3.5},"angle":3.142},{"libraryPartName":"Carpet","coordinates":{"x":68.203,"y":20.98,"z":3.5},"angle":3.142},{"libraryPartName":"Carpet","coordinates":{"x":70.203,"y":20.98,"z":3.5},"angle":3.142},{"libraryPartName":"Carpet","coordinates":{"x":72.203,"y":20.98,"z":3.5},"angle":3.142},{"libraryPartName":"Carpet","coordinates":{"x":74.203,"y":20.98,"z":3.5},"angle":3.142},{"libraryPartName":"Carpet","coordinates":{"x":76.203,"y":20.98,"z":3.5},"angle":3.142},{"libraryPartName":"Carpet","coordinates":{"x":66.203,"y":22.18,"z":3.5},"angle":3.142},{"libraryPartName":"Carpet","coordinates":{"x":68.203,"y":22.18,"z":3.5},"angle":3.142},{"libraryPartName":"Carpet","coordinates":{"x":70.203,"y":22.18,"z":3.5},"angle":3.142},{"libraryPartName":"Carpet","coordinates":{"x":72.203,"y":22.18,"z":3.5},"angle":3.142},{"libraryPartName":"Carpet","coordinates":{"x":74.203,"y":22.18,"z":3.5},"angle":3.142},{"libraryPartName":"Carpet","coordinates":{"x":76.203,"y":22.18,"z":3.5},"angle":3.142},{"libraryPartName":"Carpet","coordinates":{"x":78.203,"y":22.18,"z":3.5},"angle":3.142},{"libraryPartName":"Carpet","coordinates":{"x":80.203,"y":22.18,"z":3.5},"angle":3.142},{"libraryPartName":"Carpet","coordinates":{"x":66.203,"y":23.38,"z":3.5},"angle":3.142},{"libraryPartName":"Carpet","coordinates":{"x":68.203,"y":23.38,"z":3.5},"angle":3.142},{"libraryPartName":"Carpet","coordinates":{"x":70.203,"y":23.38,"z":3.5},"angle":3.142},{"libraryPartName":"Carpet","coordinates":{"x":72.203,"y":23.38,"z":3.5},"angle":3.142},{"libraryPartName":"Carpet","coordinates":{"x":74.203,"y":23.38,"z":3.5},"angle":3.142},{"libraryPartName":"Carpet","coordinates":{"x":76.203,"y":23.38,"z":3.5},"angle":3.142},{"libraryPartName":"Carpet","coordinates":{"x":78.203,"y":23.38,"z":3.5},"angle":3.142},{"libraryPartName":"Carpet","coordinates":{"x":80.203,"y":23.38,"z":3.5},"angle":3.142},{"libraryPartName":"Carpet","coordinates":{"x":66.203,"y":24.58,"z":3.5},"angle":3.142},{"libraryPartName":"Carpet","coordinates":{"x":68.203,"y":24.58,"z":3.5},"angle":3.142},{"libraryPartName":"Carpet","coordinates":{"x":70.203,"y":24.58,"z":3.5},"angle":3.142},{"libraryPartName":"Carpet","coordinates":{"x":72.203,"y":24.58,"z":3.5},"angle":3.142},{"libraryPartName":"Carpet","coordinates":{"x":74.203,"y":24.58,"z":3.5},"angle":3.142},{"libraryPartName":"Carpet","coordinates":{"x":76.203,"y":24.58,"z":3.5},"angle":3.142},{"libraryPartName":"Carpet","coordinates":{"x":78.203,"y":24.58,"z":3.5},"angle":3.142},{"libraryPartName":"Carpet","coordinates":{"x":80.203,"y":24.58,"z":3.5},"angle":3.142},{"libraryPartName":"Bookshelf 02","coordinates":{"x":73.666,"y":6.125,"z":3.5},"angle":4.712},{"libraryPartName":"Bookshelf 02","coordinates":{"x":73.666,"y":8.565,"z":3.5},"angle":4.712},{"libraryPartName":"Bookshelf 02","coordinates":{"x":73.666,"y":11.005,"z":3.5},"angle":4.712},{"libraryPartName":"Bookshelf 02","coordinates":{"x":73.666,"y":13.445,"z":3.5},"angle":4.712},{"libraryPartName":"Bookshelf 02","coordinates":{"x":73.666,"y":15.885,"z":3.5},"angle":4.712},{"libraryPartName":"Sofa 02","coordinates":{"x":72.167,"y":9.547,"z":3.5},"angle":4.712},{"libraryPartName":"Coffee Table 02","coordinates":{"x":70.346,"y":9.247,"z":3.5},"angle":4.712},{"libraryPartName":"Armchair 02","coordinates":{"x":69.996,"y":7.847,"z":3.5},"angle":1.571},{"libraryPartName":"Armchair 02","coordinates":{"x":69.996,"y":8.847,"z":3.5},"angle":1.571},{"libraryPartName":"Sofa 02","coordinates":{"x":72.167,"y":12.747,"z":3.5},"angle":4.712},{"libraryPartName":"Coffee Table 02","coordinates":{"x":70.346,"y":12.447,"z":3.5},"angle":4.712},{"libraryPartName":"Armchair 02","coordinates":{"x":69.996,"y":11.047,"z":3.5},"angle":1.571},{"libraryPartName":"Armchair 02","coordinates":{"x":69.996,"y":12.047,"z":3.5},"angle":1.571},{"libraryPartName":"Sofa 02","coordinates":{"x":67.967,"y":19.147,"z":3.5},"angle":4.712},{"libraryPartName":"Coffee Table 02","coordinates":{"x":66.146,"y":18.847,"z":3.5},"angle":4.712},{"libraryPartName":"Armchair 02","coordinates":{"x":65.796,"y":17.447,"z":3.5},"angle":1.571},{"libraryPartName":"Armchair 02","coordinates":{"x":65.796,"y":18.447,"z":3.5},"angle":1.571},{"libraryPartName":"Bookshelf 02","coordinates":{"x":74.576,"y":16.331,"z":3.5},"angle":1.571},{"libraryPartName":"Bookshelf 02","coordinates":{"x":74.576,"y":13.891,"z":3.5},"angle":1.571},{"libraryPartName":"Bookshelf 02","coordinates":{"x":74.576,"y":11.451,"z":3.5},"angle":1.571},{"libraryPartName":"Desk","coordinates":{"x":79.246,"y":15.164,"z":3.5},"angle":4.712},{"libraryPartName":"Desk","coordinates":{"x":80.446,"y":13.964,"z":3.5},"angle":1.571},{"libraryPartName":"Desk","coordinates":{"x":79.246,"y":13.964,"z":3.5},"angle":4.712},{"libraryPartName":"Desk","coordinates":{"x":80.446,"y":12.764,"z":3.5},"angle":1.571},{"libraryPartName":"Office Chair 02","coordinates":{"x":79.196,"y":14.214,"z":3.5},"angle":1.571},{"libraryPartName":"Office Chair 02","coordinates":{"x":80.496,"y":14.914,"z":3.5},"angle":4.712},{"libraryPartName":"Office Chair 02","coordinates":{"x":79.196,"y":13.014,"z":3.5},"angle":1.571},{"libraryPartName":"Office Chair 02","coordinates":{"x":80.496,"y":13.714,"z":3.5},"angle":4.712},{"libraryPartName":"Desk","coordinates":{"x":79.246,"y":11.764,"z":3.5},"angle":4.712},{"libraryPartName":"Desk","coordinates":{"x":80.446,"y":10.564,"z":3.5},"angle":1.571},{"libraryPartName":"Desk","coordinates":{"x":79.246,"y":10.564,"z":3.5},"angle":4.712},{"libraryPartName":"Desk","coordinates":{"x":80.446,"y":9.364,"z":3.5},"angle":1.571},{"libraryPartName":"Office Chair 02","coordinates":{"x":79.196,"y":10.814,"z":3.5},"angle":1.571},{"libraryPartName":"Office Chair 02","coordinates":{"x":80.496,"y":11.514,"z":3.5},"angle":4.712},{"libraryPartName":"Office Chair 02","coordinates":{"x":79.196,"y":9.614,"z":3.5},"angle":1.571},{"libraryPartName":"Office Chair 02","coordinates":{"x":80.496,"y":10.314,"z":3.5},"angle":4.712},{"libraryPartName":"Desk","coordinates":{"x":79.246,"y":8.364,"z":3.5},"angle":4.712},{"libraryPartName":"Desk","coordinates":{"x":80.446,"y":7.164,"z":3.5},"angle":1.571},{"libraryPartName":"Desk","coordinates":{"x":79.246,"y":7.164,"z":3.5},"angle":4.712},{"libraryPartName":"Desk","coordinates":{"x":80.446,"y":5.964,"z":3.5},"angle":1.571},{"libraryPartName":"Office Chair 02","coordinates":{"x":79.196,"y":7.414,"z":3.5},"angle":1.571},{"libraryPartName":"Office Chair 02","coordinates":{"x":80.496,"y":8.114,"z":3.5},"angle":4.712},{"libraryPartName":"Office Chair 02","coordinates":{"x":79.196,"y":6.214,"z":3.5},"angle":1.571},{"libraryPartName":"Office Chair 02","coordinates":{"x":80.496,"y":6.914,"z":3.5},"angle":4.712},{"libraryPartName":"Lockers","coordinates":{"x":88.842,"y":10.772,"z":3.5},"angle":0.0},{"libraryPartName":"Lockers","coordinates":{"x":86.142,"y":10.772,"z":3.5},"angle":0.0},{"libraryPartName":"Lockers","coordinates":{"x":83.442,"y":10.772,"z":3.5},"angle":0.0},{"libraryPartName":"Lockers","coordinates":{"x":82.524,"y":9.902,"z":3.5},"angle":1.571},{"libraryPartName":"Lockers","coordinates":{"x":82.524,"y":8.102,"z":3.5},"angle":1.571},{"libraryPartName":"Lockers","coordinates":{"x":82.524,"y":5.402,"z":3.5},"angle":1.571},{"libraryPartName":"Ottoman 01","coordinates":{"x":87.192,"y":8.827,"z":3.5},"angle":0.0},{"libraryPartName":"Ottoman 01","coordinates":{"x":86.692,"y":8.827,"z":3.5},"angle":0.0},{"libraryPartName":"Ottoman 01","coordinates":{"x":84.992,"y":8.827,"z":3.5},"angle":0.0},{"libraryPartName":"Ottoman 01","coordinates":{"x":84.492,"y":8.827,"z":3.5},"angle":0.0},{"libraryPartName":"Ottoman 01","coordinates":{"x":87.192,"y":7.177,"z":3.5},"angle":0.0},{"libraryPartName":"Ottoman 01","coordinates":{"x":86.692,"y":7.177,"z":3.5},"angle":0.0},{"libraryPartName":"Ottoman 01","coordinates":{"x":84.992,"y":7.177,"z":3.5},"angle":0.0},{"libraryPartName":"Ottoman 01","coordinates":{"x":84.492,"y":7.177,"z":3.5},"angle":0.0},{"libraryPartName":"Mirror","coordinates":{"x":92.791,"y":15.811,"z":3.8},"angle":3.142},{"libraryPartName":"Mirror","coordinates":{"x":94.791,"y":15.811,"z":3.8},"angle":3.142},{"libraryPartName":"Mirror","coordinates":{"x":96.791,"y":15.811,"z":3.8},"angle":3.142},{"libraryPartName":"Mirror","coordinates":{"x":98.791,"y":15.811,"z":3.8},"angle":3.142},{"libraryPartName":"Mirror","coordinates":{"x":100.791,"y":15.811,"z":3.8},"angle":3.142},{"libraryPartName":"Mirror","coordinates":{"x":102.791,"y":15.811,"z":3.8},"angle":3.142},{"libraryPartName":"Cupboard","coordinates":{"x":92.621,"y":24.447,"z":3.5},"angle":1.571},{"libraryPartName":"Cupboard","coordinates":{"x":92.621,"y":18.197,"z":3.5},"angle":1.571},{"libraryPartName":"Sofa 02","coordinates":{"x":93.17,"y":13.301,"z":3.5},"angle":1.571},{"libraryPartName":"Coffee Table 02","coordinates":{"x":94.991,"y":13.601,"z":3.5},"angle":1.571},{"libraryPartName":"Armchair 02","coordinates":{"x":95.341,"y":15.001,"z":3.5},"angle":4.712},{"libraryPartName":"Armchair 02","coordinates":{"x":95.341,"y":14.001,"z":3.5},"angle":4.712},{"libraryPartName":"Sofa 02","coordinates":{"x":93.17,"y":6.901,"z":3.5},"angle":1.571},{"libraryPartName":"Coffee Table 02","coordinates":{"x":94.991,"y":7.201,"z":3.5},"angle":1.571},{"libraryPartName":"Armchair 02","coordinates":{"x":95.341,"y":8.601,"z":3.5},"angle":4.712},{"libraryPartName":"Armchair 02","coordinates":{"x":95.341,"y":7.601,"z":3.5},"angle":4.712},{"libraryPartName":"Bean Bag","coordinates":{"x":94.891,"y":11.351,"z":3.5},"angle":1.571},{"libraryPartName":"Bean Bag","coordinates":{"x":96.391,"y":11.351,"z":3.5},"angle":1.571},{"libraryPartName":"Bean Bag","coordinates":{"x":97.891,"y":14.251,"z":3.5},"angle":1.571},{"libraryPartName":"Bean Bag","coordinates":{"x":97.891,"y":12.801,"z":3.5},"angle":1.571},{"libraryPartName":"Bean Bag","coordinates":{"x":97.891,"y":11.351,"z":3.5},"angle":1.571},{"libraryPartName":"Bean Bag","coordinates":{"x":97.891,"y":7.001,"z":3.5},"angle":1.571},{"libraryPartName":"Slide","coordinates":{"x":99.59,"y":15.201,"z":3.5},"angle":4.712},{"libraryPartName":"Carpet","coordinates":{"x":100.19,"y":12.001,"z":3.5},"angle":1.571},{"libraryPartName":"Carpet","coordinates":{"x":101.19,"y":12.001,"z":3.5},"angle":1.571},{"libraryPartName":"Carpet","coordinates":{"x":101.19,"y":10.201,"z":3.5},"angle":1.571},{"libraryPartName":"Carpet","coordinates":{"x":101.19,"y":8.401,"z":3.5},"angle":1.571},{"libraryPartName":"Carpet","coordinates":{"x":102.19,"y":12.001,"z":3.5},"angle":1.571},{"libraryPartName":"Carpet","coordinates":{"x":102.19,"y":10.201,"z":3.5},"angle":1.571},{"libraryPartName":"Bean Bag","coordinates":{"x":103.09,"y":14.251,"z":3.5},"angle":1.571},{"libraryPartName":"Bean Bag","coordinates":{"x":103.09,"y":8.451,"z":3.5},"angle":1.571},{"libraryPartName":"Bean Bag","coordinates":{"x":103.09,"y":7.001,"z":3.5},"angle":1.571},{"libraryPartName":"Bean Bag","coordinates":{"x":103.09,"y":5.551,"z":3.5},"angle":1.571},{"libraryPartName":"Desk","coordinates":{"x":50.61,"y":20.642,"z":0.0},"angle":1.364},{"libraryPartName":"Office Chair 02","coordinates":{"x":50.074,"y":21.01,"z":0.0},"angle":1.364},{"libraryPartName":"Ottoman 01","coordinates":{"x":47.778,"y":19.299,"z":0.0},"angle":1.571},{"libraryPartName":"Ottoman 01","coordinates":{"x":47.778,"y":18.799,"z":0.0},"angle":1.571},{"libraryPartName":"Ottoman 01","coordinates":{"x":50.228,"y":25.299,"z":0.0},"angle":1.571},{"libraryPartName":"Ottoman 01","coordinates":{"x":50.228,"y":24.799,"z":0.0},"angle":1.571},{"libraryPartName":"Bookshelf 02","coordinates":{"x":43.053,"y":24.219,"z":0.0},"angle":0.0},{"libraryPartName":"Bookshelf 02","coordinates":{"x":29.633,"y":24.219,"z":0.0},"angle":0.0},{"libraryPartName":"Bookshelf 02","coordinates":{"x":29.72,"y":21.879,"z":0.0},"angle":1.57},{"libraryPartName":"Dining Table 01","coordinates":{"x":38.653,"y":21.949,"z":0.0},"angle":0.0,"dimensions":{"x":1.6,"y":0.8,"z":0.75}},{"libraryPartName":"Chair 02","coordinates":{"x":39.653,"y":22.799,"z":0.0},"angle":0.0},{"libraryPartName":"Chair 02","coordinates":{"x":40.053,"y":21.899,"z":0.0},"angle":3.142},{"libraryPartName":"Chair 02","coordinates":{"x":38.853,"y":22.799,"z":0.0},"angle":0.0},{"libraryPartName":"Chair 02","coordinates":{"x":39.253,"y":21.899,"z":0.0},"angle":3.142},{"libraryPartName":"Dining Table 01","coordinates":{"x":36.053,"y":21.949,"z":0.0},"angle":0.0,"dimensions":{"x":1.6,"y":0.8,"z":0.75}},{"libraryPartName":"Chair 02","coordinates":{"x":37.053,"y":22.799,"z":0.0},"angle":0.0},{"libraryPartName":"Chair 02","coordinates":{"x":37.453,"y":21.899,"z":0.0},"angle":3.142},{"libraryPartName":"Chair 02","coordinates":{"x":36.253,"y":22.799,"z":0.0},"angle":0.0},{"libraryPartName":"Chair 02","coordinates":{"x":36.653,"y":21.899,"z":0.0},"angle":3.142},{"libraryPartName":"Dining Table 01","coordinates":{"x":33.453,"y":21.949,"z":0.0},"angle":0.0,"dimensions":{"x":1.6,"y":0.8,"z":0.75}},{"libraryPartName":"Chair 02","coordinates":{"x":34.453,"y":22.799,"z":0.0},"angle":0.0},{"libraryPartName":"Chair 02","coordinates":{"x":34.853,"y":21.899,"z":0.0},"angle":3.142},{"libraryPartName":"Chair 02","coordinates":{"x":33.653,"y":22.799,"z":0.0},"angle":0.0},{"libraryPartName":"Chair 02","coordinates":{"x":34.053,"y":21.899,"z":0.0},"angle":3.142},{"libraryPartName":"Dining Table 01","coordinates":{"x":41.253,"y":18.949,"z":0.0},"angle":0.0,"dimensions":{"x":1.6,"y":0.8,"z":0.75}},{"libraryPartName":"Chair 02","coordinates":{"x":42.253,"y":19.799,"z":0.0},"angle":0.0},{"libraryPartName":"Chair 02","coordinates":{"x":42.653,"y":18.899,"z":0.0},"angle":3.142},{"libraryPartName":"Chair 02","coordinates":{"x":41.453,"y":19.799,"z":0.0},"angle":0.0},{"libraryPartName":"Chair 02","coordinates":{"x":41.853,"y":18.899,"z":0.0},"angle":3.142},{"libraryPartName":"Dining Table 01","coordinates":{"x":38.653,"y":18.949,"z":0.0},"angle":0.0,"dimensions":{"x":1.6,"y":0.8,"z":0.75}},{"libraryPartName":"Chair 02","coordinates":{"x":39.653,"y":19.799,"z":0.0},"angle":0.0},{"libraryPartName":"Chair 02","coordinates":{"x":40.053,"y":18.899,"z":0.0},"angle":3.142},{"libraryPartName":"Chair 02","coordinates":{"x":38.853,"y":19.799,"z":0.0},"angle":0.0},{"libraryPartName":"Chair 02","coordinates":{"x":39.253,"y":18.899,"z":0.0},"angle":3.142},{"libraryPartName":"Dining Table 01","coordinates":{"x":36.053,"y":18.949,"z":0.0},"angle":0.0,"dimensions":{"x":1.6,"y":0.8,"z":0.75}},{"libraryPartName":"Chair 02","coordinates":{"x":37.053,"y":19.799,"z":0.0},"angle":0.0},{"libraryPartName":"Chair 02","coordinates":{"x":37.453,"y":18.899,"z":0.0},"angle":3.142},{"libraryPartName":"Chair 02","coordinates":{"x":36.253,"y":19.799,"z":0.0},"angle":0.0},{"libraryPartName":"Chair 02","coordinates":{"x":36.653,"y":18.899,"z":0.0},"angle":3.142},{"libraryPartName":"Dining Table 01","coordinates":{"x":33.453,"y":18.949,"z":0.0},"angle":0.0,"dimensions":{"x":1.6,"y":0.8,"z":0.75}},{"libraryPartName":"Chair 02","coordinates":{"x":34.453,"y":19.799,"z":0.0},"angle":0.0},{"libraryPartName":"Chair 02","coordinates":{"x":34.853,"y":18.899,"z":0.0},"angle":3.142},{"libraryPartName":"Chair 02","coordinates":{"x":33.653,"y":19.799,"z":0.0},"angle":0.0},{"libraryPartName":"Chair 02","coordinates":{"x":34.053,"y":18.899,"z":0.0},"angle":3.142},{"libraryPartName":"Desk","coordinates":{"x":30.075,"y":26.649,"z":0.0},"angle":0.0},{"libraryPartName":"Office Chair 02","coordinates":{"x":30.325,"y":27.299,"z":0.0},"angle":0.0},{"libraryPartName":"Desk","coordinates":{"x":32.075,"y":26.649,"z":0.0},"angle":0.0},{"libraryPartName":"Office Chair 02","coordinates":{"x":32.325,"y":27.299,"z":0.0},"angle":0.0},{"libraryPartName":"Desk","coordinates":{"x":34.075,"y":26.649,"z":0.0},"angle":0.0},{"libraryPartName":"Office Chair 02","coordinates":{"x":34.325,"y":27.299,"z":0.0},"angle":0.0},{"libraryPartName":"Desk","coordinates":{"x":43.831,"y":28.5,"z":0.0},"angle":3.139},{"libraryPartName":"Office Chair 02","coordinates":{"x":43.579,"y":27.85,"z":0.0},"angle":3.139},{"libraryPartName":"Desk","coordinates":{"x":41.831,"y":28.506,"z":0.0},"angle":3.139},{"libraryPartName":"Office Chair 02","coordinates":{"x":41.579,"y":27.857,"z":0.0},"angle":3.139},{"libraryPartName":"Desk","coordinates":{"x":39.831,"y":28.512,"z":0.0},"angle":3.139},{"libraryPartName":"Office Chair 02","coordinates":{"x":39.579,"y":27.863,"z":0.0},"angle":3.139},{"libraryPartName":"WC","coordinates":{"x":86.378,"y":16.476,"z":0.0},"angle":4.712},{"libraryPartName":"WC","coordinates":{"x":86.378,"y":15.276,"z":0.0},"angle":4.712},{"libraryPartName":"WC","coordinates":{"x":86.378,"y":14.077,"z":0.0},"angle":4.712},{"libraryPartName":"Basin","coordinates":{"x":81.934,"y":16.676,"z":0.0},"angle":1.571},{"libraryPartName":"Basin","coordinates":{"x":81.934,"y":15.876,"z":0.0},"angle":1.571},{"libraryPartName":"Basin","coordinates":{"x":81.934,"y":15.076,"z":0.0},"angle":1.571},{"libraryPartName":"Hand Dryer","coordinates":{"x":82.064,"y":14.177,"z":0.0},"angle":1.571},{"libraryPartName":"WC","coordinates":{"x":85.518,"y":10.917,"z":0.0},"angle":3.142},{"libraryPartName":"Grab Bar","coordinates":{"x":86.133,"y":11.877,"z":0.0},"angle":4.712},{"libraryPartName":"Basin","coordinates":{"x":82.719,"y":11.012,"z":0.0},"angle":3.142},{"libraryPartName":"WC","coordinates":{"x":90.377,"y":16.476,"z":0.0},"angle":4.712},{"libraryPartName":"WC","coordinates":{"x":90.377,"y":15.276,"z":0.0},"angle":4.712},{"libraryPartName":"Urinal","coordinates":{"x":90.242,"y":14.177,"z":0.0},"angle":4.712},{"libraryPartName":"Urinal","coordinates":{"x":90.242,"y":13.477,"z":0.0},"angle":4.712},{"libraryPartName":"Basin","coordinates":{"x":85.933,"y":16.676,"z":0.0},"angle":1.571},{"libraryPartName":"Basin","coordinates":{"x":85.933,"y":15.876,"z":0.0},"angle":1.571},{"libraryPartName":"Basin","coordinates":{"x":85.933,"y":15.076,"z":0.0},"angle":1.571},{"libraryPartName":"Hand Dryer","coordinates":{"x":86.063,"y":14.177,"z":0.0},"angle":1.571},{"libraryPartName":"WC","coordinates":{"x":89.517,"y":10.917,"z":0.0},"angle":3.142},{"libraryPartName":"Grab Bar","coordinates":{"x":90.132,"y":11.877,"z":0.0},"angle":4.712},{"libraryPartName":"Basin","coordinates":{"x":86.718,"y":11.012,"z":0.0},"angle":3.142},{"libraryPartName":"WC","coordinates":{"x":86.378,"y":16.476,"z":3.5},"angle":4.712},{"libraryPartName":"WC","coordinates":{"x":86.378,"y":15.276,"z":3.5},"angle":4.712},{"libraryPartName":"WC","coordinates":{"x":86.378,"y":14.077,"z":3.5},"angle":4.712},{"libraryPartName":"Basin","coordinates":{"x":81.934,"y":16.676,"z":3.5},"angle":1.571},{"libraryPartName":"Basin","coordinates":{"x":81.934,"y":15.876,"z":3.5},"angle":1.571},{"libraryPartName":"Basin","coordinates":{"x":81.934,"y":15.076,"z":3.5},"angle":1.571},{"libraryPartName":"Hand Dryer","coordinates":{"x":82.064,"y":14.177,"z":3.5},"angle":1.571},{"libraryPartName":"WC","coordinates":{"x":85.518,"y":10.917,"z":3.5},"angle":3.142},{"libraryPartName":"Grab Bar","coordinates":{"x":86.133,"y":11.877,"z":3.5},"angle":4.712},{"libraryPartName":"Basin","coordinates":{"x":82.719,"y":11.012,"z":3.5},"angle":3.142},{"libraryPartName":"WC","coordinates":{"x":90.377,"y":16.476,"z":3.5},"angle":4.712},{"libraryPartName":"WC","coordinates":{"x":90.377,"y":15.276,"z":3.5},"angle":4.712},{"libraryPartName":"Urinal","coordinates":{"x":90.242,"y":14.177,"z":3.5},"angle":4.712},{"libraryPartName":"Urinal","coordinates":{"x":90.242,"y":13.477,"z":3.5},"angle":4.712},{"libraryPartName":"Basin","coordinates":{"x":85.933,"y":16.676,"z":3.5},"angle":1.571},{"libraryPartName":"Basin","coordinates":{"x":85.933,"y":15.876,"z":3.5},"angle":1.571},{"libraryPartName":"Basin","coordinates":{"x":85.933,"y":15.076,"z":3.5},"angle":1.571},{"libraryPartName":"Hand Dryer","coordinates":{"x":86.063,"y":14.177,"z":3.5},"angle":1.571},{"libraryPartName":"WC","coordinates":{"x":89.517,"y":10.917,"z":3.5},"angle":3.142},{"libraryPartName":"Grab Bar","coordinates":{"x":90.132,"y":11.877,"z":3.5},"angle":4.712},{"libraryPartName":"Basin","coordinates":{"x":86.718,"y":11.012,"z":3.5},"angle":3.142},{"libraryPartName":"WC","coordinates":{"x":45.227,"y":29.633,"z":0.0},"angle":0.0},{"libraryPartName":"Grab Bar","coordinates":{"x":44.613,"y":28.573,"z":0.0},"angle":1.571},{"libraryPartName":"Basin","coordinates":{"x":44.443,"y":26.774,"z":0.0},"angle":1.571},{"libraryPartName":"WC","coordinates":{"x":45.227,"y":25.634,"z":0.0},"angle":0.0},{"libraryPartName":"Grab Bar","coordinates":{"x":44.613,"y":24.574,"z":0.0},"angle":1.571},{"libraryPartName":"Basin","coordinates":{"x":44.443,"y":22.775,"z":0.0},"angle":1.571}],"PART":[{"fi":0,"a":[84.618,17.076],"b":[86.118,17.076],"doors":[]},{"fi":0,"a":[84.618,15.876],"b":[86.118,15.876],"doors":[]},{"fi":0,"a":[84.618,14.677],"b":[86.118,14.677],"doors":[]},{"fi":0,"a":[84.618,13.477],"b":[86.118,13.477],"doors":[]},{"fi":0,"a":[84.618,17.076],"b":[84.618,13.477],"doors":[{"s":0.6,"w":0.7,"h":2.0},{"s":1.8,"w":0.7,"h":2.0},{"s":3.0,"w":0.7,"h":2.0}]},{"fi":0,"a":[82.119,13.077],"b":[86.118,13.077],"doors":[{"s":1.6,"w":0.9,"h":2.0}]},{"fi":0,"a":[88.617,17.076],"b":[90.117,17.076],"doors":[]},{"fi":0,"a":[88.617,15.876],"b":[90.117,15.876],"doors":[]},{"fi":0,"a":[88.617,14.677],"b":[90.117,14.677],"doors":[]},{"fi":0,"a":[88.617,17.076],"b":[88.617,14.677],"doors":[{"s":0.6,"w":0.7,"h":2.0},{"s":1.8,"w":0.7,"h":2.0}]},{"fi":0,"a":[86.118,13.077],"b":[90.117,13.077],"doors":[{"s":1.6,"w":0.9,"h":2.0}]},{"fi":1,"a":[84.618,17.076],"b":[86.118,17.076],"doors":[]},{"fi":1,"a":[84.618,15.876],"b":[86.118,15.876],"doors":[]},{"fi":1,"a":[84.618,14.677],"b":[86.118,14.677],"doors":[]},{"fi":1,"a":[84.618,13.477],"b":[86.118,13.477],"doors":[]},{"fi":1,"a":[84.618,17.076],"b":[84.618,13.477],"doors":[{"s":0.6,"w":0.7,"h":2.0},{"s":1.8,"w":0.7,"h":2.0},{"s":3.0,"w":0.7,"h":2.0}]},{"fi":1,"a":[82.119,13.077],"b":[86.118,13.077],"doors":[{"s":1.6,"w":0.9,"h":2.0}]},{"fi":1,"a":[88.617,17.076],"b":[90.117,17.076],"doors":[]},{"fi":1,"a":[88.617,15.876],"b":[90.117,15.876],"doors":[]},{"fi":1,"a":[88.617,14.677],"b":[90.117,14.677],"doors":[]},{"fi":1,"a":[88.617,17.076],"b":[88.617,14.677],"doors":[{"s":0.6,"w":0.7,"h":2.0},{"s":1.8,"w":0.7,"h":2.0}]},{"fi":1,"a":[86.118,13.077],"b":[90.117,13.077],"doors":[{"s":1.6,"w":0.9,"h":2.0}]}],"PAN":[{"a":[80.044,23.347],"b":[78.644,23.347]},{"a":[77.844,23.347],"b":[76.444,23.347]},{"a":[75.644,23.347],"b":[74.244,23.347]},{"a":[73.444,23.347],"b":[72.044,23.347]},{"a":[71.244,23.347],"b":[69.844,23.347]},{"a":[69.044,23.347],"b":[67.644,23.347]},{"a":[78.944,20.547],"b":[77.544,20.547]},{"a":[76.744,20.547],"b":[75.344,20.547]},{"a":[74.544,20.547],"b":[73.144,20.547]},{"a":[72.344,20.547],"b":[70.944,20.547]},{"a":[70.144,20.547],"b":[68.744,20.547]}]}''')


def P2(p):
    return {"x": round(p[0], 4), "y": round(p[1], 4)}


def inset(a, b, d):
    """segment a-b moved d to its left (CCW outline: left = inside)"""
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
    return (a[0] + nx * d, a[1] + ny * d), (b[0] + nx * d, b[1] + ny * d)


def newest_pln(folder):
    best = None
    if os.path.isdir(folder):
        for fn in os.listdir(folder):
            if fn.lower().endswith(".pln"):
                p = os.path.join(folder, fn)
                if best is None or os.path.getmtime(p) > os.path.getmtime(best):
                    best = p
    return best


def favorite(ac, ty, words):
    try:
        fv = ac.t("GetFavoritesByType", {"elementType": ty})
        names = fv.get("favorites") or fv.get("favoriteNames") or (fv if isinstance(fv, list) else [])
        names = [n if isinstance(n, str) else (n.get("name") or "") for n in names]
        for w in words:
            for n in names:
                if w in n.lower():
                    return n
    except Exception as ex:
        log("%s favorites not read: %s" % (ty, ex))
    return None


def build(ac):
    D = DATA
    try:
        comp = make_ext_comp(ac)
    except Exception as ex:
        comp = None
        log("FLAG outer wall composite not made (%s): solid outer walls drawn Basic 0.36" % ex)
    glass = wood = None
    for at in ac.t("GetAttributesByType", {"attributeType": "BuildingMaterial"}).get("attributes") or []:
        nm_ = (at.get("name") or "").lower()
        aid = at.get("attributeId") or {"guid": at.get("guid")}
        if glass is None and "glass" in nm_:
            glass = aid
            log("glass facades: building material %s" % at.get("name"))
        if wood is None and ("timber" in nm_ or "wood" in nm_):
            wood = aid
    W, OPS = [], []        # wall data, (wall index, kind, offset, width, height, sill)

    def wall(a, b, fi, h, t, z=0.0, tag="", trim=False, kind="basic", mat=None):
        d = {"begCoordinate": P2(a), "endCoordinate": P2(b), "floorIndex": fi, "zCoordinate": z, "height": h,
             "_tag": tag, "_trim": trim}
        if kind == "comp" and comp:
            d.update({"structureType": "Composite", "compositeId": comp, "referenceLineLocation": "CoreOutside"})
        else:
            d.update({"structureType": "Basic", "thickness": t, "referenceLineLocation": "Center"})
            if mat:
                d["buildingMaterialId"] = mat
        W.append(d)
        return len(W) - 1
    for e in D["EXT"]:
        if e["kind"] == "solid":
            if comp:
                wi = wall(e["a"], e["b"], e["fi"], e["h"], 0.36, tag="outer solid", trim=e["trim"], kind="comp")
            else:
                a, b = inset(e["a"], e["b"], 0.18)
                wi = wall(a, b, e["fi"], e["h"], 0.36, tag="outer solid", trim=e["trim"])
        else:
            a, b = inset(e["a"], e["b"], 0.06)
            wi = wall(a, b, e["fi"], e["h"], 0.12, tag="glass facade", trim=e["trim"], mat=glass)
        for d in e.get("doors", []):
            OPS.append((wi, "door", d["s"], d["w"], d["h"], 0.0, "glass" if e["kind"] == "glass" else "solid"))
        for d in e.get("wins", []):
            OPS.append((wi, "window", d["s"], d["w"], d["h"], d["sill"], ""))
    n_ext = len(W)
    for e in D["IW"]:
        fixed = e["kind"] == "fixed"
        h = (FH - 0.30 if e["fi"] == 0 else FH) if fixed else 3.0
        wi = wall(e["a"], e["b"], e["fi"], h, 0.15 if fixed else 0.10,
                  tag="core wall %s/%s" % (e["za"], e["zb"]) if fixed else "sliding panels %s/%s" % (e["za"], e["zb"]),
                  mat=None if fixed else wood)
        for d in e["doors"]:
            OPS.append((wi, "door", d["s"], d["w"], d["h"], 0.0, "slide" if not fixed else "solid"))
    for e in D["PART"]:
        wi = wall(e["a"], e["b"], e["fi"], 2.1, 0.04, tag="WC partition")
        for d in e["doors"]:
            OPS.append((wi, "door", d["s"], d["w"], d["h"], 0.0, "solid"))
    for e in D["PAN"]:
        wall(e["a"], e["b"], 0, 2.4, 0.10, tag="exhibition panel", mat=wood)
    for e in D["GAB"]:
        wall(e["a"], e["b"], 1, 6.5, 0.20, tag=e["tag"], trim=True)
    log("walls: %d outer (%s), %d inner / partitions / panels / gables" % (
        n_ext, "composite " + EXT_COMP if comp else "Basic", len(W) - n_ext))
    wg = ac.create("CreateWalls", "wallsData", [dict((k, v) for k, v in d.items() if not k.startswith("_")) for d in W],
                   "walls")
    # slabs
    SL = []
    for s in D["SLABS"]:
        e = {"level": s["level"], "floorIndex": s["fi"], "thickness": s.get("t", 0.30), "structureType": "Basic",
             "referencePlaneLocation": "Top", "polygonCoordinates": [P2(p) for p in s["poly"]]}
        if s.get("holes"):
            e["holes"] = [{"polygonOutline": [P2(p) for p in h]} for h in s["holes"]]
        SL.append(e)
    sg = ac.create("CreateSlabs", "slabsData", SL, "slabs")
    for g, s in zip(sg, D["SLABS"]):
        if not g:
            log("FLAG slab not made: %s" % s["tag"])
    try:
        fl = ac.t("GetAttributesByType", {"attributeType": "Fill"}).get("attributes") or []
        fid = fl[0].get("attributeId") or {"guid": fl[0].get("guid")}
        ff = {"use": False, "foregroundPen": 1, "backgroundPen": 0, "fillId": fid, "use3DHatching": False,
              "orientation": {"type": "Global", "origin": {"x": 0.0, "y": 0.0}, "matrix00": 1.0, "matrix10": 0.0,
                              "matrix01": 0.0, "matrix11": 1.0, "innerRadius": 0.0}}
        ac.t("ModifySlabs", {"slabsWithDetails": [{"elementId": {"guid": g}, "floorFill": ff} for g in sg if g]})
    except Exception as ex:
        log("FLAG slab cover fills not switched off: %s" % ex)
    # doors + windows
    slide = favorite(ac, "Door", ["slid"])
    dbl = favorite(ac, "Door", ["double", "2-wing", "2 wing"])
    log("door favorites used: sliding %r, double %r" % (slide, dbl))
    doors, wins = [], []
    for (wi, kind, off, w, h, sill, how) in OPS:
        if not wg[wi]:
            continue
        e = {"ownerWallId": {"guid": wg[wi]}, "centerOffset": round(off, 3), "width": round(w, 3), "height": h,
             "sillHeight": sill}
        if kind == "door":
            if how in ("glass", "slide") and slide:
                e["favoriteName"] = slide
            elif w > 1.0 + 1e-6 and dbl:
                e["favoriteName"] = dbl
            doors.append(e)
        else:
            wins.append(e)
    ac.create("CreateDoors", "doorsData", doors, "doors")
    ac.create("CreateWindows", "windowsData", wins, "windows")
    # roofs + ramp: single planes through their vertex heights
    RF = []
    for r in D["ROOFS"]:
        pts = r["pts"]
        (x1, y1, z1), (x2, y2, z2), (x3, y3, z3) = pts[0], pts[1], pts[2]
        best = None
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                for k2 in range(j + 1, len(pts)):
                    (a1, b1, _), (a2, b2, _), (a3, b3, _) = pts[i], pts[j], pts[k2]
                    det = (a2 - a1) * (b3 - b1) - (a3 - a1) * (b2 - b1)
                    if best is None or abs(det) > abs(best[0]):
                        best = (det, i, j, k2)
        det, i, j, k2 = best
        (x1, y1, z1), (x2, y2, z2), (x3, y3, z3) = pts[i], pts[j], pts[k2]
        a = ((z2 - z1) * (y3 - y1) - (z3 - z1) * (y2 - y1)) / det
        b = ((x2 - x1) * (z3 - z1) - (x3 - x1) * (z2 - z1)) / det
        g = math.hypot(a, b)
        lo = min(pts, key=lambda q: q[2])
        ramp = r["tag"].startswith("terrace")
        d = {"level": round(lo[2], 4), "thickness": 0.30 if ramp else 0.25, "structureType": "Basic",
             "polygonCoordinates": [P2(q) for q in pts]}
        if wood and not ramp:
            d["buildingMaterialId"] = wood
        hx, hy = b / g, -a / g
        d["pivotLine"] = {"begCoordinate": P2(lo), "endCoordinate": P2((lo[0] + hx, lo[1] + hy))}
        d["angle"] = math.atan(g)
        RF.append(d)
    rg = ac.create("CreateRoofs", "roofsData", RF, "roof planes + terrace ramp")
    for g_, r in zip(rg, D["ROOFS"]):
        if not g_:
            log("FLAG not made: %s" % r["tag"])
    # trim the raised outer walls + gables to every roof plane over them
    tw = [(g_, d) for g_, d in zip(wg, W) if g_ and d.get("_trim")]
    pairs = 0
    for g_, r in zip(rg, D["ROOFS"]):
        if not g_ or r["tag"].startswith("terrace"):
            continue
        poly = [(q[0], q[1]) for q in r["pts"]]
        under = [w for w, d in tw if _seg_poly(d["begCoordinate"], d["endCoordinate"], poly)]
        if not under:
            continue
        pairs += len(under)
        try:
            ac.t("TrimElements", {"elements": [{"elementId": {"guid": w}} for w in under],
                                  "trimmingElement": {"guid": g_}, "trimType": "KeepInside"})
        except Exception as ex:
            log("FLAG trim by %s refused: %s" % (r["tag"], ex))
    log("trim to roof: %d raised walls, %d wall-plane pairs" % (len(tw), pairs))
    # stairs
    ST = [dict((k, v) for k, v in s.items() if not k.startswith("_")) for s in D["STAIRS"]]
    stg = ac.create("CreateStairs", "stairsData", ST, "stair flights")
    f1 = [g_ for g_, s in zip(sg, D["SLABS"]) if g_ and s["tag"] == "F1 slab east"]
    links = [{"targetId": {"guid": t_}, "operatorId": {"guid": o_}, "operation": "Subtraction"}
             for o_ in stg if o_ for t_ in f1]
    if links:
        try:
            ac.t("CreateSolidElementLinks", {"solidLinks": links})
        except Exception as ex:
            log("FLAG stair -> slab subtraction refused: %s" % ex)
    # zones (coloured by quiet / calm / noisy / core / circulation) + labels
    have = {}
    try:
        ac.t("CreateZoneCategories", {"overwriteExisting": True, "zoneCategoryDataArray": [
            {"name": n, "categoryCode": "HUB-%d" % (i + 1),
             "color": dict((c, round(int(h[j:j + 2], 16) / 255.0, 4)) for c, j in (("red", 0), ("green", 2), ("blue", 4)))}
            for i, (n, h) in enumerate(D["ZCAT"])]})
        for ty in ("ZoneCategory", "ZoneCategories"):
            try:
                have = dict((a.get("name"), a.get("attributeId") or {"guid": a.get("guid")}) for a in
                            (ac.t("GetAttributesByType", {"attributeType": ty}).get("attributes") or []))
                break
            except Exception:
                continue
    except Exception as ex:
        log("FLAG zone categories not made: %s" % ex)
    ZD = []
    for z in D["ZONES"]:
        e = {"name": z["name"], "numberStr": z["no"], "floorIndex": z["fi"],
             "geometry": {"polygonCoordinates": [P2(p) for p in z["poly"]]}, "stampPosition": P2(z["stamp"])}
        if z["cat"] in have:
            e["categoryAttributeId"] = have[z["cat"]]
        ZD.append(e)
    zg = ac.create("CreateZones", "zonesData", ZD, "zones")
    LB = [{"favoriteName": "Zone Label - Framed", "parentElementId": {"guid": g_}, "begCoordinate": P2(z["stamp"]),
           "endCoordinate": P2(z["stamp"]), "floorInd": z["fi"], "labelClass": "Symbol",
           "leaderLine": {"hasLeaderLine": False}} for g_, z in zip(zg, D["ZONES"]) if g_]
    lb = ac.create("CreateLabels", "labelsData", LB, "zone labels")
    if LB and not any(lb):
        for e in LB:
            e.pop("labelClass", None)
        ac.create("CreateLabels", "labelsData", LB, "zone labels (favorite class)")
    # furniture + WC fixtures
    ac.create("CreateObjects", "objectsData", D["OBJ"], "furniture + WC fixtures")
    log("")
    log("AREAS (zone m2 inside the walls):")
    tot = {}
    for z in D["ZONES"]:
        log(u"  %s %-4s %-34s %-20s %7.1f" % ("GF" if z["fi"] == 0 else "F1", z["no"], z["name"], z["cat"], z["area"]))
        k3 = ("West" if z["no"][0] == "W" else "East") + (" GF" if z["fi"] == 0 else " F1")
        tot[k3] = tot.get(k3, 0.0) + z["area"]
    for k3 in sorted(tot):
        log("  total %-8s %7.1f" % (k3, tot[k3]))
    log("  total all      %7.1f" % sum(tot.values()))


def main():
    base = sys.argv[sys.argv.index("--base") + 1] if "--base" in sys.argv else None
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(LOG_DIR, exist_ok=True)
    t0 = time.time()
    log("Bergama hub rev4 %s  %s" % (VERSION, time.strftime("%Y-%m-%d %H:%M:%S")))
    ac = AC()
    log("Archicad at %s" % ac.url)
    if not os.path.exists(TARGET):
        base = base or newest_pln(N6_DIR)
        if not base or not os.path.exists(base):
            raise RuntimeError("STOP: %s does not exist yet: give --base <a .pln to copy>" % TARGET)
        shutil.copy2(base, TARGET)
        log("new file: copied %s -> %s (its contents are deleted below)" % (base, TARGET))
    if "--no-open" not in sys.argv:
        ac.t("OpenProject", {"projectFilePath": TARGET})
        log("opened %s" % TARGET)
    pi = ac.t("GetProjectInfo")
    pp = (pi.get("projectPath") or pi.get("projectLocation") or pi.get("projectName") or "")
    if "hub_rev4" not in os.path.basename(pp).lower():
        raise RuntimeError("STOP: the open project is %r, not %s; nothing changed" % (pp, TARGET))
    els = ac.t("GetAllElements").get("elements") or []
    if els:
        ac.t("DeleteElements", {"elements": els})
        log("cleared: %d elements deleted" % len(els))
    ac.t("SetStories", {"stories": [
        {"name": "Ground floor", "level": 0.0, "dispOnSections": True},
        {"name": "First floor", "level": FH, "dispOnSections": True},
        {"name": "Roof", "level": 2 * FH, "dispOnSections": True}]})
    st = sorted(ac.t("GetStories").get("stories") or [], key=lambda s: s.get("index", 0))
    log("stories: " + ", ".join("%s %.2f" % (s.get("name"), s.get("level", 0.0)) for s in st))
    build(ac)
    ac.t("SaveProject")
    log("saved %s" % TARGET)
    log("done in %.0f s" % (time.time() - t0))
    with open(os.path.join(LOG_DIR, "hub_rev4_%s_%s.txt" % (VERSION, time.strftime("%Y-%m-%d_%H%M"))), "w",
              encoding="utf-8") as f:
        f.write("\n".join(LOG))


if __name__ == "__main__":
    main()
