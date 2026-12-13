# -*- coding: utf-8 -*-
"""Bergama node sections v1 (13 Dec 2026): the 12 Part B node cuts (N1-A ... N6-B) from the FINAL master at 1:500,
exported as vector PDF + SVG for the post-production step (urban board B2).

Aras 13 Dec 13:54 UTC: "in part B for nodes you will start getting sections and views for final model of masterplan and
do their post production too". Lines = kit/Data/section_lines.json "lines" (v23, his drawn / squared cuts, both cuts of a
node the same length) and "look" (the side each cut faces, read from his hooks).

READ-ONLY RULE: the master is never edited. Run it on a SECOND Archicad instance that has Bergama_AC_v2.20ch.pln opened
READ-ONLY (File > Open, "Open read-only" when Archicad says the file is in use). --port of that instance is REQUIRED.
The script never saves; at the end it deletes again everything it made (12 sections, their View Map views, the scratch
layouts), so even an accidental save leaves the master as it was. Close that instance with "Don't Save".

  py -3 bergama_node_sections_v1.py --port N [--depth 100] [--only N1,N4] [--keep]
Steps: sections (Archicad view side = LEFT of start -> end, the same rule as AcBuild frame(); start / end ordered so it
faces his "look") -> View Map clones at 1:500 -> one scratch layout per cut (whole view, tag ZZNSnn) -> publish PDF ->
each tagged page cut to its drawing -> output\\urban_board\\sections\\N1-A.pdf + N1-A.svg ... + sections_v1.json
(survey line, model line, look, page box). Log: logs\\node_sections_v1_<time>.txt
DEPTH 100 m behind the cut = ASSUMED (enough for the grey background houses of his example); --depth changes it.
"""
import json, math, os, re, sys, time, urllib.request

VERSION = "v1"
ROOT = os.path.join(os.path.expanduser("~"), "Downloads", "Bergama")
OUT = os.path.join(ROOT, "output", "urban_board", "sections")
LOGD = os.path.join(ROOT, "logs")
SCALE = 500
DEPTH = float(sys.argv[sys.argv.index("--depth") + 1]) if "--depth" in sys.argv else 100.0
PAGE = (1000.0, 700.0)          # scratch layout mm (a 230 m cut at 1:500 = 460 mm)
MASTER = re.compile(r"^bergama_ac_v[0-9.]+[a-z]*$")
PREFIX = u"ZZ node cut "        # every name this script makes starts with it (found again for the clean-up)
LOG = []
URL = [None]


def log(s):
    LOG.append(s)
    print(s, flush=True)


def _post(body, timeout=900.0):
    req = urllib.request.Request(URL[0], json.dumps(body).encode("utf-8"), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as f:
        return json.loads(f.read().decode("utf-8"))


def t(name, params=None, timeout=900.0):
    p = {"addOnCommandId": {"commandNamespace": "TapirCommand", "commandName": name}}
    if params is not None:
        p["addOnCommandParameters"] = params
    r = _post({"command": "API.ExecuteAddOnCommand", "parameters": p}, timeout)
    if not r.get("succeeded"):
        raise RuntimeError("%s failed: %s" % (name, json.dumps(r.get("error"))[:300]))
    rr = (r.get("result") or {}).get("addOnCommandResponse") or {}
    if isinstance(rr, dict) and rr.get("error"):
        raise RuntimeError("Tapir %s: %s" % (name, json.dumps(rr["error"])[:300]))
    return rr


def tf(name, params=None, what=""):
    try:
        return t(name, params)
    except Exception as ex:
        log("FLAG %s (%s): %s" % (what or name, name, str(ex)[:200]))
        return None


def api(name, params=None):
    b = {"command": name}
    if params is not None:
        b["parameters"] = params
    r = _post(b)
    if not r.get("succeeded"):
        raise RuntimeError("%s failed: %s" % (name, json.dumps(r.get("error"))[:300]))
    return r.get("result") or {}


def tree(kind, name=None):
    out = []
    nt = {"type": kind}
    if name:
        nt["name"] = name

    def walk(n, path):
        ni = n.get("navigatorItem", n)
        out.append((path + [ni.get("name")], ni))
        for c in ni.get("children", []) or []:
            walk(c, path + [ni.get("name")])
    walk(api("API.GetNavigatorItemTree", {"navigatorTreeId": nt})["navigatorTree"]["rootItem"], [])
    return out


def connect():
    if "--port" not in sys.argv:
        raise SystemExit("STOP: give --port of the READ-ONLY master instance (the script never picks a port itself)")
    p = int(sys.argv[sys.argv.index("--port") + 1])
    URL[0] = "http://127.0.0.1:%d" % p
    nm = (t("GetProjectInfo").get("projectName") or "").strip()
    log("port %d: %s" % (p, nm))
    if not MASTER.match(nm.lower()):
        raise SystemExit("STOP: port %d has %r open, not the master Bergama_AC_v<version>" % (p, nm))
    return nm


def origin():
    for p in (os.path.join(ROOT, "Project Files", "output", "linked_buildings", "master_links.json"),
              os.path.join(ROOT, "output", "linked_buildings", "master_links.json")):
        if os.path.exists(p):
            o = json.load(open(p, encoding="utf-8")).get("origin")
            if o:
                log("origin %s from %s" % (o, p))
                return tuple(o)
    log("FLAG master_links.json not found: origin 30300, 31800 (AcBuild default)")
    return (30300.0, 31800.0)


def lines():
    here = os.path.dirname(os.path.abspath(__file__))
    for p in (os.path.join(here, "..", "Data", "section_lines.json"), os.path.join(here, "section_lines.json"),
              os.path.join(ROOT, "kit", "Data", "section_lines.json")):
        if os.path.exists(p):
            d = json.load(open(p, encoding="utf-8"))
            log("section lines from %s (%d cuts)" % (os.path.abspath(p), len(d["lines"])))
            return d["lines"], d["look"]
    raise SystemExit("STOP: kit/Data/section_lines.json not found beside the script")


def oriented(a, b, look):
    """start / end so that Archicad's view side (left of start -> end, n = (-uy, ux)) faces look"""
    ux, uy = b[0] - a[0], b[1] - a[1]
    return (a, b) if (-uy * look[0] + ux * look[1]) > 0 else (b, a)


def _box(o):
    if isinstance(o, dict):
        ks = dict((k_.lower(), v) for k_, v in o.items())
        for a, b, c, d in (("xmin", "ymin", "xmax", "ymax"), ("left", "bottom", "right", "top")):
            if all(isinstance(ks.get(q), (int, float)) for q in (a, b, c, d)):
                return ks[a], ks[b], ks[c], ks[d]
        lo = ks.get("min") or ks.get("mincoordinate") or ks.get("bottomleft")
        hi = ks.get("max") or ks.get("maxcoordinate") or ks.get("topright")
        if isinstance(lo, dict) and isinstance(hi, dict) and "x" in lo and "x" in hi:
            return lo["x"], lo["y"], hi["x"], hi["y"]
        for v in o.values():
            r = _box(v)
            if r:
                return r
    elif isinstance(o, list):
        for v in o:
            r = _box(v)
            if r:
                return r
    return None


MADE = {"sections": [], "views": [], "layouts": []}


def make_sections(cuts, O):
    det = {"linePenIndex": 25, "textPenIndex": 25, "storyHandleAppearance": "All", "useElementPens": True,
           "effectVectorShadow": False, "transparent": False, "horizontalRange": "Limited"}
    t("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 0})
    sd, geo = [], {}
    for k, (a, b, lk) in cuts.items():
        s, e = oriented(a, b, lk)
        ms, me = (s[0] - O[0], s[1] - O[1]), (e[0] - O[0], e[1] - O[1])
        nm = PREFIX + k
        geo[k] = {"survey": [s, e], "model": [ms, me], "look": lk, "length_m": round(math.hypot(e[0] - s[0], e[1] - s[1]), 2),
                  "name": nm}
        sd.append({"startCoordinate": {"x": ms[0], "y": ms[1]}, "endCoordinate": {"x": me[0], "y": me[1]}, "depth": DEPTH,
                   "name": nm, "id": k, "floorIndex": 0, "details": det})
    r = t("CreateSections", {"sectionsData": sd})
    els = [e.get("elementId") for e in (r.get("elements") or []) if isinstance(e, dict) and e.get("elementId")]
    MADE["sections"] += els
    log("sections made: %d of %d (depth %.0f m, view side faces his look)" % (len(els), len(sd), DEPTH))
    return geo


def make_views(geo):
    pm = dict((ni.get("name"), ni) for p, ni in tree("ProjectMap") if ni.get("type") == "SectionItem")
    root = next(ni for p, ni in tree("ViewMap") if ni.get("type") == "FolderItem" and len(p) == 2)
    views = {}
    for k, g in geo.items():
        ni = pm.get(g["name"])
        if not ni:
            log("FLAG %s: section not in the Project Map" % k)
            continue
        try:
            r = t("CloneProjectMapItemToViewMap", {"projectMapNavigatorItemId": ni["navigatorItemId"],
                                                   "parentNavigatorItemId": root["navigatorItemId"]})
        except Exception:
            r = api("API.CloneProjectMapItemToViewMap", {"projectMapNavigatorItemId": ni["navigatorItemId"],
                                                         "parentNavigatorItemId": root["navigatorItemId"]})
        v = r.get("createdNavigatorItemId") or r.get("navigatorItemId") or r
        views[k] = v
        MADE["views"].append(v)
    # only the scale changes: pen set, model view options and layers stay as the master has them
    tf("SetViewSettings", {"navigatorItemIdsWithViewSettings": [{"navigatorItemId": v, "viewSettings": {"drawingScale": SCALE}}
                                                                 for v in views.values() if isinstance(v, dict)]}, "scale 1:%d" % SCALE)
    log("View Map views 1:%d: %d" % (SCALE, len(views)))
    return views


def make_layouts(geo, views):
    for n, k in enumerate(sorted(views)):
        nm = PREFIX + k
        ld = {"layoutName": nm, "paperWidth": PAGE[0], "paperHeight": PAGE[1], "position": "last",
              "layoutParameters": {"leftMargin": 0, "rightMargin": 0, "topMargin": 0, "bottomMargin": 0,
                                   "doNotIncludeInNumbering": True}}
        try:
            r = t("CreateLayout", {"layoutsData": [ld]})
        except Exception as ex:
            log("FLAG layout %s: %s" % (nm, str(ex)[:200]))
            continue
        lay = (r.get("databases") or r.get("layouts") or [r])[0]
        db = lay.get("databaseId")
        MADE["layouts"].append(nm)
        t("ChangeWindow", {"databaseId": db})
        r = t("CreateDrawings", {"drawingsData": [{"navigatorItemId": views[k], "layoutDatabaseId": db, "name": k, "scale": 1.0,
                                                   "angle": 0.0, "position": {"x": 0.020, "y": 0.040}}]})
        ids = [e.get("elementId") for e in r.get("elements", []) if isinstance(e, dict) and e.get("elementId")]
        if not ids:
            log("FLAG drawing %s refused: %s" % (k, json.dumps(r)[:200]))
            continue
        tf("UpdateDrawings", {"elements": [{"elementId": ids[0]}]}, "update " + k)
        cb = None
        try:
            cb = _box(t("GetDrawingContentBoxes", {"elements": [{"elementId": ids[0]}]}))
        except Exception as ex:
            log("FLAG content box %s: %s" % (k, str(ex)[:160]))
        tf("CreateTexts", {"textsData": [{"coordinate": {"x": 0.005, "y": 0.005, "z": 0}, "text": u"ZZNS%02d %s" % (n, k),
                                          "height": 3.0, "pen": 1, "style": {"anchor": "LeftBottom"}}], "databaseId": db}, "tag")
        geo[k]["layout"] = nm
        geo[k]["tag"] = u"ZZNS%02d" % n
        geo[k]["content_box_m"] = cb
        log("layout %s: content box %s" % (nm, cb))


def publish(geo):
    os.makedirs(OUT, exist_ok=True)
    sets = [s.get("name") for s in t("GetPublisherSets").get("publisherSets", [])]
    ps = next((s for s in sets if "layout" in (s or "").lower()), sets[0] if sets else None)
    if not ps:
        raise RuntimeError("no publisher set in the master")
    names = set(g.get("layout") for g in geo.values() if g.get("layout"))
    sel = [ni["navigatorItemId"] for p, ni in tree("PublisherSets", ps) if ni.get("name") in names]
    if not sel:
        raise RuntimeError("the scratch layouts are not in publisher set %r (its items follow the Layout Book?)" % ps)
    t0 = time.time()
    r = t("PublishPublisherSet", {"publisherSetName": ps, "outputPath": OUT,
                                  "selectedNavigatorItemIds": [{"navigatorItemId": x} for x in sel]}, timeout=3600.0)
    got = [p for p in (r or {}).get("writtenFiles", []) or [] if p.lower().endswith(".pdf")]
    if not got:
        for r_, _d, fs in os.walk(OUT):
            got += [os.path.join(r_, x) for x in fs if x.lower().endswith(".pdf") and os.path.getmtime(os.path.join(r_, x)) >= t0 - 5]
    log("published %r: %d layouts -> %s" % (ps, len(sel), ", ".join(os.path.basename(x) for x in got) or "FLAG no PDF found"))
    try:
        try:
            import pymupdf as fitz
        except ImportError:
            import fitz
    except ImportError:
        log("FLAG PyMuPDF missing: the published PDF holds all cuts, one per page")
        return
    bytag = dict((g["tag"], k) for k, g in geo.items() if g.get("tag"))
    done = set()
    for f in got:
        d = fitz.open(f)
        for i, pg in enumerate(d):
            words = pg.get_text("words")
            tag = next((w[4] for w in words if w[4].startswith("ZZNS")), None)
            k = bytag.get(tag)
            if not k:
                continue
            # page area of the drawing: everything drawn except the tag text
            rects = [dr["rect"] for dr in pg.get_drawings() if dr.get("rect")]
            tagr = [fitz.Rect(w[:4]) for w in words if w[4].startswith("ZZNS") or w[4] == k]
            rects = [q for q in rects if not any(q.intersects(tr) for tr in tagr) and q.width < pg.rect.width * 0.98]
            clip = fitz.Rect(rects[0])
            for q in rects[1:]:
                clip |= q
            clip = (clip + (-2, -2, 2, 2)) & pg.rect
            o = fitz.open()
            o.insert_pdf(d, from_page=i, to_page=i)
            o[0].set_cropbox(clip)
            o.save(os.path.join(OUT, "%s.pdf" % k))
            open(os.path.join(OUT, "%s.svg" % k), "w", encoding="utf-8").write(o[0].get_svg_image(text_as_path=False))
            o.close()
            geo[k]["pdf_clip_pt"] = [round(v, 2) for v in clip]
            geo[k]["pdf_mm_per_m"] = 1000.0 / SCALE
            done.add(k)
        d.close()
        os.remove(f)
    miss = sorted(set(geo) - done)
    log("cuts written: %s%s" % (", ".join(sorted(done)), ("  FLAG missing " + ", ".join(miss)) if miss else ""))


def clean_up():
    if "--keep" in sys.argv:
        log("--keep: the cuts, views and layouts stay in the open (unsaved, read-only) master")
        return
    if MADE["sections"]:
        tf("DeleteElements", {"elements": [{"elementId": e} for e in MADE["sections"]]}, "delete sections")
    ids = [ni["navigatorItemId"] for kind in ("ViewMap", "LayoutBook") for p, ni in tree(kind)
           if (ni.get("name") or "").startswith(PREFIX) or (p and any((x or "").startswith(PREFIX) for x in p[-1:]))]
    ids += [v for v in MADE["views"] if isinstance(v, dict) and v.get("guid")]
    seen, uniq = set(), []
    for x in ids:
        if x.get("guid") not in seen:
            seen.add(x.get("guid"))
            uniq.append(x)
    if uniq:
        tf("DeleteNavigatorItems", {"navigatorItemIds": [{"navigatorItemId": x} for x in uniq]}, "delete views + layouts")
    left = [p[-1] for kind in ("ProjectMap", "ViewMap", "LayoutBook") for p, ni in tree(kind) if (p[-1] or "").startswith(PREFIX)]
    log("clean-up: %s" % ("nothing of this script left in the master" if not left else "FLAG still there: " + ", ".join(left)))


def main():
    os.makedirs(LOGD, exist_ok=True)
    log("Bergama node sections %s  %s" % (VERSION, time.strftime("%Y-%m-%d %H:%M:%S")))
    proj = connect()
    O = origin()
    L, LK = lines()
    only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
    cuts = dict((k, (L[k][0], L[k][1], LK[k])) for k in sorted(L) if (not only or k.split("-")[0] in only))
    try:
        t("SetDialogAutoClose", {"enabled": True})
    except Exception:
        pass
    geo = {}
    try:
        geo = make_sections(cuts, O)
        views = make_views(geo)
        make_layouts(geo, views)
        publish(geo)
    finally:
        try:
            clean_up()
        except Exception as ex:
            log("FLAG clean-up: %s" % str(ex)[:200])
        os.makedirs(OUT, exist_ok=True)
        json.dump({"version": VERSION, "project": proj, "origin": O, "scale": SCALE, "depth_m": DEPTH, "cuts": geo},
                  open(os.path.join(OUT, "sections_v1.json"), "w"), indent=1)
        log("NOT saved (read-only rule). Close this Archicad with Don't Save.")
        with open(os.path.join(LOGD, "node_sections_v1_%s.txt" % time.strftime("%Y-%m-%d_%H%M")), "w", encoding="utf-8") as f:
            f.write("\n".join(LOG))


if __name__ == "__main__":
    main()
