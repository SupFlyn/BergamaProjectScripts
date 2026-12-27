# -*- coding: utf-8 -*-
"""Bergama node sections v1.4 (23 Dec 2026): the 12 Part B node cuts (N1-A ... N6-B) from the FINAL master at 1:500,
exported as vector PDF + SVG for the post-production step (urban board B2).

NEW IN v1.4 (23 Dec 2026, after N1 took 17 to 19 min a cut): every drawing is made once. The section window is zoomed first, onto a
box worked out from the line itself (section-plane x = model point along the cut direction, checked on N1-A and N1-B: -132.4 to
97.6 m and 31.5 to 261.5 m), so the measuring drawing of v1.3 is gone; all drawings are updated in one call before the publish.
All views get the same settings (VIEW below); the layer combination stays the section's own and is written to the log.
Each stage writes its time to the log.

NEW IN v1.3 (Final Review, 23 Dec 2026): section_lines v26 = both cuts of a node cross the Selinos and reach both banks
(brief p2 + p4); N6 still on its old lines, so run --only N1,N2,N3,N4,N5 until Aras has placed N6. The first (measuring)
drawing of each cut goes on one probe layout that is not published, so nothing is deleted before the publish (Archicad 30
crashed once on a publish right after a drawing was deleted). UpdateDrawings runs again on all drawings before the publish.
A copy of the master named Bergama_AC_v2.20ch_final_review.pln is accepted. --out FOLDER writes somewhere else.

Aras 13 Dec 13:54 UTC: "in part B for nodes you will start getting sections and views for final model of masterplan and
do their post production too". Lines = kit/Data/section_lines.json "lines" (v23, his drawn / squared cuts, both cuts of a
node the same length) and "look" (the side each cut faces, read from his hooks).

NEW IN v1.2 (Aras 14 Dec 04:39-04:41 UTC: people = the Archicad humans "we already have in other plns", card
"Archicad silhouettes like other plns", "why are you re cutting" = no re-cut): --figures makes ONLY a figure sheet: one
empty section far off the site (survey origin + 4000 m), the personal boards' Archicad 2D figures in it (library parts
"Silhouette People Standing" / "Moving", the iSymbolType codes of bergama_personal_board_v1_1.py CODES, standing and
walking ones only) 4 m apart on z 0, exported like a cut -> output\\urban_board\\sections\\FIG.pdf + .svg +
figures_v1_2.json. The 12 cuts are not touched; post-production v1.5 pastes these figures onto them.
  py -3 bergama_node_sections_v1_2.py --port N --figures

v1.1 (laptop run of v1, 13 Dec 18:17 local, on a copy of the 17:40 master): 8 of 12 cuts came out empty and the
other 4 showed only earth hatch: each drawing was cut to a ~165 x 44 mm window (the section window's default zoom,
which a cloned view keeps) low in the ground. Now each section window is zoomed onto its content box (+10 m) before
the view used on the layout is cloned; the PDF is cut to the drawing's placed box (not the A3 master frame); a master
layout "A3 Landscape" is used when a layout without one is refused, and the layout's databaseId is found wherever the
reply puts it (laptop patch). Content boxes x like -1443 are section-plane coordinates, not a stray building: every
width matched its cut length (N1 / N6 230 m, N2 / N3 150 m, N4 125 m, N5 98 m).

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

VERSION = "v1.4"
ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
OUT = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(ROOT, *(("Assets",) if os.path.isdir(os.path.join(ROOT, "Assets", "output", "urban_board")) else ()), "output", "urban_board", "sections")
LOGD = os.path.join(ROOT, "logs")
SCALE = 500
VIEW = {"modelViewOptions": "05 Sections and Elevations", "penSetName": "03 Architectural 100", "graphicOverrideCombination": "No Overrides"}   # v1.4: one look for every cut; kit/Data/section_view.json wins (shared with the four-season cut)
Z_BOX = (20.0, 120.0)      # m, levels the window has to show (N1 to N5: bed about 50, highest ground 104); the window adds what its shape needs
DEPTH = float(sys.argv[sys.argv.index("--depth") + 1]) if "--depth" in sys.argv else 100.0
PAGE = (1000.0, 1000.0)         # scratch layout mm (a 230 m cut at 1:500 = 460 mm)
POS = (20.0, 330.0)             # v1.1: drawing at this mm point, above the 297 mm high A3 master frame
FRAME_TOP = 300.0               # mm: the A3 Landscape master frame stays under this
MASTER = re.compile(r"^bergama_ac_v[0-9.]+[a-z]*(_final_review[a-z0-9_]*)?$")
PREFIX = u"ZZ node cut "        # every name this script makes starts with it (found again for the clean-up)
SIL = {29: "Silhouette People Standing", 28: "Silhouette People Moving"}
FIG_CODES = [2903, 2807, 2915, 2811, 2908, 2912, 2801, 2910, 2819, 2917, 2905, 2816]   # personal board CODES, 28xx / 29xx only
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
    for p in (os.path.join(ROOT, "cached", "linked_buildings", "master_links.json"),
              os.path.join(ROOT, "cached", "linked_buildings", "master_links.json")):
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
            vp = os.path.join(os.path.dirname(p), "section_view.json")
            if os.path.exists(vp):
                VIEW.update((k, v) for k, v in json.load(open(vp, encoding="utf-8")).items() if k in VIEW)
            log("view settings from %s: %s" % ("section_view.json" if os.path.exists(vp) else "the script", VIEW))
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


def clone(ni, root):
    try:
        r = t("CloneProjectMapItemToViewMap", {"projectMapNavigatorItemId": ni["navigatorItemId"],
                                               "parentNavigatorItemId": root["navigatorItemId"]})
    except Exception:
        r = api("API.CloneProjectMapItemToViewMap", {"projectMapNavigatorItemId": ni["navigatorItemId"],
                                                     "parentNavigatorItemId": root["navigatorItemId"]})
    v = r.get("createdNavigatorItemId") or r.get("navigatorItemId") or r
    MADE["views"].append(v)
    tf("SetViewSettings", {"navigatorItemIdsWithViewSettings": [{"navigatorItemId": v, "viewSettings": dict(VIEW, drawingScale=SCALE)}]},
       "view settings, scale 1:%d" % SCALE)
    return v


def layout_db(nm):
    ld = {"layoutName": nm, "paperWidth": PAGE[0], "paperHeight": PAGE[1], "position": "last",
          "layoutParameters": {"leftMargin": 0, "rightMargin": 0, "topMargin": 0, "bottomMargin": 0,
                               "doNotIncludeInNumbering": True}}
    r = None
    for mst in (u"A3 Landscape", None):            # v1.1b (laptop 13 Dec): without a master CreateLayout "succeeds" with an inner error
        try:
            r = t("CreateLayout", {"layoutsData": [dict(ld, masterLayoutName=mst) if mst else ld]})
            break
        except Exception as ex:
            log("layout %s%s: %s" % (nm, (" with master " + mst) if mst else "", str(ex)[:160]))
    if r is None:
        return None
    MADE["layouts"].append(nm)

    def _find(o):                                  # v1.1: the databaseId wherever CreateLayout puts it (laptop patch)
        if isinstance(o, dict):
            if o.get("databaseId"):
                return o["databaseId"]
            o = list(o.values())
        if isinstance(o, list):
            for x in o:
                f = _find(x)
                if f:
                    return f
        return None
    return _find(r)


def place(k, v, db):
    t("ChangeWindow", {"databaseId": db})
    r = t("CreateDrawings", {"drawingsData": [{"navigatorItemId": v, "layoutDatabaseId": db, "name": k, "scale": 1.0,
                                               "angle": 0.0, "position": {"x": POS[0] / 1000.0, "y": POS[1] / 1000.0}}]})
    ids = [e.get("elementId") for e in r.get("elements", []) if isinstance(e, dict) and e.get("elementId")]
    if not ids:
        log("FLAG drawing %s refused: %s" % (k, json.dumps(r)[:200]))
        return None
    return ids[0]


def make_drawings(geo):
    """v1.4: zoom the section window onto the cut, clone it once, place it once; one update for all at the end. A cloned view keeps
    the window's zoom (laptop run 13 Dec), so the zoom comes first. The content box read back must be as wide as the cut."""
    pm = dict((ni.get("name"), ni) for p, ni in tree("ProjectMap") if ni.get("type") == "SectionItem")
    root = next(ni for p, ni in tree("ViewMap") if ni.get("type") == "FolderItem" and len(p) == 2)
    put, dbs = {}, {}
    for n, k in enumerate(sorted(geo)):
        t1 = time.time()
        g = geo[k]
        ni = pm.get(g["name"])
        db = layout_db(PREFIX + k) if ni else None
        if not db:
            log("FLAG %s: %s" % (k, "no layout" if ni else "section not in the Project Map"))
            continue
        (ax, ay), (bx, by) = g["model"]
        ux, uy = (bx - ax) / g["length_m"], (by - ay) / g["length_m"]
        g["x_m"] = [ax * ux + ay * uy, bx * ux + by * uy]
        t("ChangeWindow", {"navigatorItemId": ni["navigatorItemId"]})
        t("SetZoom", {"zoomBox": {"xMin": g["x_m"][0] - 10, "yMin": Z_BOX[0], "xMax": g["x_m"][1] + 10, "yMax": Z_BOX[1]}})
        v = clone(ni, root)
        try:
            log("%s view: %s" % (k, json.dumps((t("GetViewSettings", {"navigatorItemIds": [{"navigatorItemId": v}]}).get("viewSettings") or ["?"])[0])[:400]))
        except Exception as ex:
            log("FLAG %s: view settings not read (%s)" % (k, str(ex)[:120]))
        e = place(k, v, db)
        if not e:
            continue
        put[k], dbs[k] = e, db
        t("ChangeWindow", {"databaseId": db})
        tf("CreateTexts", {"textsData": [{"coordinate": {"x": 0.005, "y": 0.005, "z": 0}, "text": u"ZZNS%02d %s" % (n, k),
                                          "height": 3.0, "pen": 1, "style": {"anchor": "LeftBottom"}}], "databaseId": db}, "tag")
        g["layout"], g["tag"] = PREFIX + k, u"ZZNS%02d" % n
        log("%s placed, %.0f s" % (k, time.time() - t1))
    if not put:
        return
    t1 = time.time()
    tf("UpdateDrawings", {"elements": [{"elementId": e} for e in put.values()]}, "update all before the publish")
    log("all %d drawings updated, %.0f s" % (len(put), time.time() - t1))
    for k, e in put.items():
        g = geo[k]
        for key, cmd in (("content_box_m", "GetDrawingContentBoxes"), ("placed_box_paper_m", "Get2DBoundingBoxes")):
            try:
                if cmd == "Get2DBoundingBoxes":
                    t("ChangeWindow", {"databaseId": dbs[k]})
                g[key] = _box(t(cmd, {"elements": [{"elementId": e}]}))
            except Exception as ex:
                g[key] = None
                log("FLAG %s %s: %s" % (cmd, k, str(ex)[:160]))
        cb = g["content_box_m"]
        ok = cb and cb[0] <= g["x_m"][0] + 1 and cb[2] >= g["x_m"][1] - 1
        log("%s%s: content box %s, expected x %.1f to %.1f, placed %s" % ("" if ok else "FLAG ", k, cb, g["x_m"][0], g["x_m"][1], g["placed_box_paper_m"]))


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
            got += [os.path.join(r_, x) for x in fs if x.lower().endswith(".pdf") and not re.match(r"^N\d-[AB]\.pdf$", x)
                    and os.path.getmtime(os.path.join(r_, x)) >= t0 - 5]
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
    MM = 72.0 / 25.4
    for f in got:
        d = fitz.open(f)
        for i, pg in enumerate(d):
            words = pg.get_text("words")
            tag = next((w[4] for w in words if w[4].startswith("ZZNS")), None)
            k = bytag.get(tag)
            if not k:
                continue
            bb = geo[k].get("placed_box_paper_m")
            if bb:          # v1.1: cut to the placed drawing (paper m, y up from the sheet's bottom-left) + 3 mm
                H = pg.rect.height
                clip = fitz.Rect((bb[0] * 1000 - 3) * MM, H - (bb[3] * 1000 + 3) * MM,
                                 (bb[2] * 1000 + 3) * MM, H - (bb[1] * 1000 - 3) * MM)
            else:           # fallback: everything drawn above the master layout's frame
                rects = [dr["rect"] for dr in pg.get_drawings() if dr.get("rect") and dr["rect"].y1 < pg.rect.height - FRAME_TOP * MM]
                if not rects:
                    log("FLAG %s: nothing drawn on its page" % k)
                    continue
                clip = fitz.Rect(rects[0])
                for q in rects[1:]:
                    clip |= q
                log("FLAG %s: no placed box, cut to what is drawn above the frame" % k)
            clip = clip & pg.rect
            n_draw = len([dr for dr in pg.get_drawings() if dr.get("rect") and dr["rect"].intersects(clip)])
            o = fitz.open()
            o.insert_pdf(d, from_page=i, to_page=i)
            o[0].set_cropbox(clip)
            o.save(os.path.join(OUT, "%s.pdf" % k))
            open(os.path.join(OUT, "%s.svg" % k), "w", encoding="utf-8").write(o[0].get_svg_image(text_as_path=False))
            o.close()
            geo[k]["pdf_clip_pt"] = [round(v, 2) for v in clip]
            geo[k]["pdf_mm_per_m"] = 1000.0 / SCALE
            geo[k]["paths_in_cut"] = n_draw
            if n_draw < 150:
                log("FLAG %s: only %d paths in the cut: check it" % (k, n_draw))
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
    log("clean-up: %s" % ("nothing of this script left in the master" if not left else "still there (Tapir cannot delete them; harmless while the file is not saved): " + ", ".join(sorted(set(left)))))


def put_figures(g):
    """v1.2: the Archicad 2D people in the figure section's own window, 4 m apart, feet on z 0"""
    pm = dict((ni.get("name"), ni) for p, ni in tree("ProjectMap") if ni.get("type") == "SectionItem")
    ni = pm.get(g["name"])
    if not ni:
        raise RuntimeError("figure section not in the Project Map")
    t("ChangeWindow", {"navigatorItemId": ni["navigatorItemId"]})
    x0 = min(g["model"][0][0], g["model"][1][0])
    objs = [{"libraryPartName": SIL[c // 100], "coordinates": {"x": round(x0 + 4.0 * (i + 1), 2), "y": 0.0, "z": 0.0},
             "angle": 0.0, "parameters": [{"name": "iSymbolType", "value": c}]} for i, c in enumerate(FIG_CODES)]
    r = t("CreateObjects", {"objectsData": objs})
    ids = [e.get("elementId") for e in (r or {}).get("elements", []) if isinstance(e, dict) and e.get("elementId")]
    MADE["sections"] += ids
    g["figure_codes"] = FIG_CODES
    log("figures placed: %d of %d (%s)" % (len(ids), len(objs), ", ".join(str(c) for c in FIG_CODES)))
    if len(ids) < len(objs):
        log("FLAG some figures refused: %s" % json.dumps(r)[:300])


def main():
    os.makedirs(LOGD, exist_ok=True)
    log("Bergama node sections %s  %s" % (VERSION, time.strftime("%Y-%m-%d %H:%M:%S")))
    proj = connect()
    O = origin()
    L, LK = lines()
    only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
    cuts = dict((k, (L[k][0], L[k][1], LK[k])) for k in sorted(L) if (not only or k.split("-")[0] in only))
    figs = "--figures" in sys.argv
    if figs:                                       # v1.2: the figure sheet only, far off the site
        a = (O[0] + 4000.0, O[1] + 4000.0)
        cuts = {"FIG": (a, (a[0] + 4.0 * len(FIG_CODES) + 4.0, a[1]), (0.0, 1.0))}
    try:
        t("SetDialogAutoClose", {"enabled": True})
    except Exception:
        pass
    geo = {}
    try:
        geo = make_sections(cuts, O)
        if figs:
            put_figures(geo["FIG"])
        make_drawings(geo)
        publish(geo)
    finally:
        try:
            clean_up()
        except Exception as ex:
            log("FLAG clean-up: %s" % str(ex)[:200])
        os.makedirs(OUT, exist_ok=True)
        json.dump({"version": VERSION, "project": proj, "origin": O, "scale": SCALE, "depth_m": DEPTH, "cuts": geo},
                  open(os.path.join(OUT, "figures_v1_2.json" if figs else "sections_v1_4.json"), "w"), indent=1)
        log("NOT saved (read-only rule). Close this Archicad with Don't Save.")
        with open(os.path.join(LOGD, "node_sections_v1_4_%s.txt" % time.strftime("%Y-%m-%d_%H%M")), "w", encoding="utf-8") as f:
            f.write("\n".join(LOG))


if __name__ == "__main__":
    main()
