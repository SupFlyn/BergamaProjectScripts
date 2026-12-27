# -*- coding: utf-8 -*-
"""Personal board (Set C, Panel Review III), A0 PORTRAIT 841 x 1189 mm, v1 (13 Dec 2026). N6 first (who = n6).

Archicad + Tapir. Run on a COPY of the building pln (File > Save As ..._board.pln first): it recolours the zone
categories, adds views, 2D figures in sections / elevations and one layout, and saves.
Layout = wireframe v3 (12-column grid, margins 20 mm, gutters 9 mm), personal_boards_2026-12-13/personal_boards_wireframe_v3.png.
Colours = Aras's palette 13 Dec (palette_aras_roles_v1.png); titles + scale text #c8a7a1, body text + linework #4D4D4D.

Stages (py -3 bergama_personal_board_v1.py [colours] [views] [figures] [layout] [pdf] [--port N]; no stage = all):
  colours - zone categories recoloured by role (calm public / quiet / active / controlled / service / circulation)
  views   - pen set, per body (bodies = wall groups more than 30 m apart): section along its long axis through its
            middle, south elevation (model -y side) of the whole building; View Map views 1:200
  figures - 2D silhouette people standing in every zone a section line crosses, on that zone's floor
  layout  - layout "C-<WHO> personal board" A0 portrait: plans 1:200 per body and floor, sections, elevations at 1:200,
            diagram pictures from Downloads\\Bergama\\output\\personal_boards\\<who>\\diagrams\\*.png (diagrams script),
            V1 / V2 / mood board / structure pictures from Downloads\\Bergama\\input\\personal_boards\\<who>\\ when present
            (V1 falls back to the Archicad axonometry); a missing picture leaves a labelled empty box (FLAG)
  pdf     - Downloads\\Bergama\\output\\personal_boards\\<who>\\<who>_personal_board_A0.pdf
Every extent is read live from the model. Log: Downloads\\Bergama\\logs\\personal_board_<who>_<time>.txt
"""
import json, math, os, sys, time, urllib.request

VERSION = "v1.4"   # v1.4 (Aras 14 Dec 00:09 UTC card "v4c"): two-body boards: B/C rows 60 mm lower, bottom row = zone axo | exploded axo per body | mood + V1/V2
ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
LOG_DIR = os.path.join(ROOT, "logs")
PEN_SET = u"13 Bergama personal 200"
SCALE = 200
SHEET = (841.0, 1189.0)                     # A0 portrait, mm
M, G, NCOL = 20.0, 9.0, 12                  # margins, gutter, columns (wireframe v3)
CW = (SHEET[0] - 2 * M - (NCOL - 1) * G) / NCOL
TITLE_HEX, TEXT_HEX = "c8a7a1", "4D4D4D"
# zone role colours (Aras's palette 13 Dec, hex sampled from his photo)
ROLE_HEX = {"calm": "DED9D2", "quiet": "BAC5BF", "active": "D0BFBF", "controlled": "B9C2C9", "service": "CCCAC4", "circ": "E2E1DC",
            "deck": "D6A49A", "green": "A6A69D"}     # v1.3e: outdoor roles from the palette (deck Anjou Pear, green Aventurine)
WHO = {
    "n6": {"match": "n6", "title": u"N6 RESEARCH + EDUCATION CENTRE",
           "person": u"Aras Ozkaymakci   23080004033", "node": u"N6  Industrial Area",
           "idea": u"agricultural water research + education, open to everyone",     # draft 13 Dec, edit here
           # N6 building script categories (bergama_n6_building_v102.py ZCAT) -> role
           "cats": {u"N6 Public + exhibition": "calm", u"N6 Conference": "active", u"N6 Teaching": "quiet",
                    u"N6 Research": "controlled", u"N6 Offices + admin": "controlled", u"N6 Staff": "controlled",
                    u"N6 Services": "service", u"N6 Circulation": "circ"},
           "body_names": [u"lab body", u"public body"],           # fallback order (largest first)
           # v1.1: a body is named by the zones inside it (keyword hits, zone name lower case)
           "body_keys": {u"lab body": [u"lab", u"research", u"greenhouse", u"growth", u"trial"],
                         u"public body": [u"exhibition", u"cafe", u"foyer", u"entrance hall", u"conference", u"auditorium", u"lounge"]}},
    # v1.3 (Aras 13 Dec 13:21 "same ... nil and begum"): their LATEST files nilSon / Begum_community_plan_SON, board on _board copies
    "hub": {"match": "nilson", "title": u"BERGAMA CONNECTION HUB",
            "person": u"Nil Cetin   22080004015", "node": u"N1",
            "idea": u"links the upper and lower neighbourhoods around a social gathering place; quiet and noisy ends",   # Aras 13 Dec 13:45 + rev4 handover sec 1
            "cats": {u"Hub Play & Study": "quiet", u"Hub Daycare": "active", u"Hub Cinema": "active", u"Hub Social": "calm",
                     u"Hub Swap": "active", u"Hub Support": "service", u"Hub Outdoor deck": "deck",
                     u"Hub Outdoor green": "green", u"Hub Outdoor paving": "circ"},   # v1.3e: Nil's extra categories (by name, 13 Dec)
            "body_names": [u"hub"], "body_keys": {}},
    "begum": {"match": "begum", "title": u"BERGAMA COMMUNITY BUILDING",
              "person": u"Begum Arslan", "node": u"N5", "idea": u"",
              "cats": {u"BEG calm public": "calm", u"BEG quiet": "quiet", u"BEG active": "active", u"BEG service": "service",
                       u"BEG circulation": "circ"},
              "body_names": [u"community building"], "body_keys": {}},
}
LOG = []
URL = None
PROJ = ["?"]
K = {}


def log(s):
    LOG.append(s)
    try:
        print(s)
    except Exception:
        print(s.encode("ascii", "replace").decode())


def _post(body, timeout=900.0):
    req = urllib.request.Request(URL, json.dumps(body).encode("utf-8"), {"Content-Type": "application/json"})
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
        log("FLAG %s%s: %s" % (name, (" (" + what + ")") if what else "", str(ex)[:300]))
        return None


def api(name, params=None):
    b = {"command": name}
    if params is not None:
        b["parameters"] = params
    r = _post(b)
    if not r.get("succeeded"):
        raise RuntimeError("%s failed: %s" % (name, json.dumps(r.get("error"))[:300]))
    return r.get("result") or {}


EXACT = sys.argv[sys.argv.index("--project") + 1] if "--project" in sys.argv else ""     # v1.1e: e.g. Bergama_N6_building_v105


def find_port(match):
    if "--port" not in sys.argv:   # no port scan any more: probing hit other open Archicads (Begum SON)
        raise SystemExit("STOP: give --port of the *_board Archicad. Nothing sent.")
    ports = [int(sys.argv[sys.argv.index("--port") + 1])]
    global URL
    for p in ports:
        try:
            URL = "http://127.0.0.1:%d" % p
            if _post({"command": "API.IsAlive"}, 2.0).get("result", {}).get("isAlive"):
                nm = (t("GetProjectInfo").get("projectName") or "").lower()
                ok_ = nm.split(".pln")[0] == EXACT.lower() if EXACT else (match in nm and "_board" in nm)
                if ok_:                                      # v1.1b: ONLY a "_board" copy, or the exact --project name (v1.1e)
                    return p
        except Exception:
            continue
    raise SystemExit("STOP: no open Archicad project with '%s' AND '_board' in its name (ports 19723-19744): open the Save As copy first. Nothing changed." % match)


def sf(kind):
    return os.path.join(LOG_DIR, "personal_board_%s_%s.json" % (PROJ[0], kind))


def tree(kind):
    out = []

    def walk(n, path):
        ni = n.get("navigatorItem", n)
        out.append((path + [ni.get("name")], ni))
        for c in ni.get("children", []) or []:
            walk(c, path + [ni.get("name")])
    walk(api("API.GetNavigatorItemTree", {"navigatorTreeId": {"type": kind}})["navigatorTree"]["rootItem"], [])
    return out


def hex_rgb(h):
    return dict((k, round(int(h[i:i + 2], 16) / 255.0, 4)) for k, i in (("red", 0), ("green", 2), ("blue", 4)))


def els(ty):
    try:
        return t("GetElementsByType", {"elementType": ty}).get("elements") or []
    except Exception as ex:
        log("FLAG GetElementsByType %s: %s" % (ty, str(ex)[:200]))
        return []


def chunked(cmd, e_, key):
    out = []
    for i in range(0, len(e_), 300):
        part = e_[i:i + 300]
        try:
            out += t(cmd, {"elements": part}).get(key) or []
        except Exception as ex:
            log("FLAG %s: %s" % (cmd, str(ex)[:200]))
            out += [{}] * len(part)
    return out


def box3(q):
    q = (q or {}).get("boundingBox3D") or q or {}
    return q if "xMin" in q else None


# ---------------- live model geometry ----------------
def stories():
    if "stories" not in K:
        r = t("GetStories")
        K["stories"] = sorted([(s.get("index", i), float(s.get("level", 0.0)), s.get("uName") or s.get("name") or "")
                               for i, s in enumerate(r.get("stories") or [])], key=lambda x: x[1])
    return K["stories"]


def bodies():
    """wall + slab + roof 3D boxes grouped into bodies (gap > 30 m in plan); largest first:
    [{"x0","x1","y0","y1","z0","z1"}] model m"""
    if "bodies" in K:
        return K["bodies"]
    t("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 0})
    bx = []
    for ty in ("Wall", "Slab", "Roof", "Column"):
        e_ = els(ty)
        bx += [b for b in (box3(q) for q in chunked("Get3DBoundingBoxes", e_, "boundingBoxes3D")) if b]
    groups = []
    for b in sorted(bx, key=lambda q: q["xMin"]):
        for g in groups:
            if b["xMin"] <= g["x1"] + 30 and b["xMax"] >= g["x0"] - 30 and b["yMin"] <= g["y1"] + 30 and b["yMax"] >= g["y0"] - 30:
                g.update(x0=min(g["x0"], b["xMin"]), x1=max(g["x1"], b["xMax"]), y0=min(g["y0"], b["yMin"]),
                         y1=max(g["y1"], b["yMax"]), z0=min(g["z0"], b["zMin"]), z1=max(g["z1"], b["zMax"]), n=g["n"] + 1)
                break
        else:
            groups.append({"x0": b["xMin"], "x1": b["xMax"], "y0": b["yMin"], "y1": b["yMax"], "z0": b["zMin"], "z1": b["zMax"], "n": 1})
    groups = [g for g in groups if g["n"] >= 4]                 # stray single elements are not a body
    # v1.5 (laptop 13 Dec: 13 stray elements 3.8 km east became a 3rd body): a body must hold at least one zone
    zc = [(sum(p[0] for p in z["poly"]) / len(z["poly"]), sum(p[1] for p in z["poly"]) / len(z["poly"])) for z in zones()]
    for g in [g for g in groups if not any(g["x0"] <= x <= g["x1"] and g["y0"] <= y <= g["y1"] for x, y in zc)]:
        log("FLAG element group without zones left off the board: x %.1f..%.1f y %.1f..%.1f (%d elements)" % (g["x0"], g["x1"], g["y0"], g["y1"], g["n"]))
    groups = [g for g in groups if any(g["x0"] <= x <= g["x1"] and g["y0"] <= y <= g["y1"] for x, y in zc)]
    groups.sort(key=lambda g: -(g["x1"] - g["x0"]) * (g["y1"] - g["y0"]))
    keys = CFG.get("body_keys") or {}
    for g in groups:
        sc = {}
        for z in zones():
            cx = sum(p[0] for p in z["poly"]) / len(z["poly"])
            cy = sum(p[1] for p in z["poly"]) / len(z["poly"])
            if g["x0"] <= cx <= g["x1"] and g["y0"] <= cy <= g["y1"]:
                for nm, kw in keys.items():
                    sc[nm] = sc.get(nm, 0) + sum(1 for k_ in kw if k_ in z["name"].lower())
        g["name"] = max(sc, key=sc.get) if sc and max(sc.values()) > 0 else None
    used = [g["name"] for g in groups if g.get("name")]
    if len(set(used)) != len(used):
        log("FLAG two bodies got the same name from their zones (%s): names by size order" % used)
        for g in groups:
            g["name"] = None
    for i, g in enumerate(groups):
        if not g.get("name"):
            g["name"] = CFG["body_names"][i] if i < len(CFG["body_names"]) else u"body %d" % (i + 1)
    for i, g in enumerate(groups):
        log("body %d %s: x %.1f..%.1f  y %.1f..%.1f  z %.1f..%.1f  (%d elements)" % (i + 1, g["name"], g["x0"], g["x1"], g["y0"], g["y1"], g["z0"], g["z1"], g["n"]))
    K["bodies"] = groups
    return groups


def zones():
    if "zones" not in K:
        e_ = els("Zone")
        out = []
        for e, d in zip(e_, chunked("GetDetailsOfElements", e_, "detailsOfElements")):
            dd = d.get("details") or {}
            poly = [(float(p["x"]), float(p["y"])) for p in (dd.get("polygonOutline") or dd.get("polygonCoordinates") or []) if "x" in p]
            if len(poly) >= 3:
                out.append({"name": dd.get("name") or "", "story": d.get("floorIndex", 0), "poly": poly})
        K["zones"] = out
    return K["zones"]


def body_name(i):
    return bodies()[i]["name"]


def sections_plan():
    """one section per body: along its long axis, through its middle, +x or +y direction (view coordinate = model x / y)"""
    out = []
    for i, b in enumerate(bodies()):
        lx, ly = b["x1"] - b["x0"], b["y1"] - b["y0"]
        ch = chr(ord("A") + i)
        if lx >= ly:
            ym = (b["y0"] + b["y1"]) / 2
            out.append({"id": ch, "name": u"Section %s-%s (%s, long)" % (ch, ch, body_name(i)), "a": (b["x0"] - 4, ym), "b": (b["x1"] + 4, ym),
                        "axis": "x", "lo": b["x0"] - 4, "hi": b["x1"] + 4, "depth": ly / 2 + 4, "body": i})
        else:
            xm = (b["x0"] + b["x1"]) / 2
            out.append({"id": ch, "name": u"Section %s-%s (%s, long)" % (ch, ch, body_name(i)), "a": (xm, b["y0"] - 4), "b": (xm, b["y1"] + 4),
                        "axis": "y", "lo": b["y0"] - 4, "hi": b["y1"] + 4, "depth": lx / 2 + 4, "body": i})
    # v1.1d (Aras 13 Dec 12:44 "cross section would be nice"): one CROSS section per body, square to the long one,
    # through the body middle; ids after the long ones (C-C, D-D)
    n = len(out)
    for i, b in enumerate(bodies()):
        lx, ly = b["x1"] - b["x0"], b["y1"] - b["y0"]
        ch = chr(ord("A") + n + i)
        if lx >= ly:
            xm = (b["x0"] + b["x1"]) / 2
            out.append({"id": ch, "name": u"Section %s-%s (%s, cross)" % (ch, ch, body_name(i)), "a": (xm, b["y0"] - 4), "b": (xm, b["y1"] + 4),
                        "axis": "y", "lo": b["y0"] - 4, "hi": b["y1"] + 4, "depth": lx / 2 + 4, "body": i, "cross": True})
        else:
            ym = (b["y0"] + b["y1"]) / 2
            out.append({"id": ch, "name": u"Section %s-%s (%s, cross)" % (ch, ch, body_name(i)), "a": (b["x0"] - 4, ym), "b": (b["x1"] + 4, ym),
                        "axis": "x", "lo": b["x0"] - 4, "hi": b["x1"] + 4, "depth": ly / 2 + 4, "body": i, "cross": True})
    return out


def elev_plan():
    """v1.1 (Aras 13 Dec 12:29 "both building needs to have separated plan and sections"): one south elevation PER BODY,
    its line only as long as that body, depth only through that body"""
    out = []
    for i, b in enumerate(bodies()):
        y0 = b["y0"] - 5
        out.append({"id": "S%d" % (i + 1), "name": u"South elevation (model) %s" % b["name"], "a": (b["x0"] - 5, y0), "b": (b["x1"] + 5, y0),
                    "depth": b["y1"] - y0 + 5, "body": i})
    return out


# ---------------- stage: colours ----------------
def stage_colours():
    have = []
    for ty in ("ZoneCategory", "ZoneCategories"):
        try:
            have = [a.get("name") for a in (t("GetAttributesByType", {"attributeType": ty}).get("attributes") or [])]
            break
        except Exception:
            continue
    log("zone categories in the file: %s" % ", ".join(have))
    rows, miss = [], []
    for i, n in enumerate(have):
        role = CFG["cats"].get(n) or next((r_ for r_, kw in (("calm", "calm"), ("quiet", "quiet"), ("active", "active"),
                                                             ("service", "service"), ("circ", "circulation")) if kw in (n or "").lower()), None)
        if role:
            CFG["cats"][n] = role
            rows.append({"name": n, "categoryCode": "SC-%d" % (i + 1), "color": hex_rgb(ROLE_HEX[role])})
        else:
            miss.append(n)
    if rows:
        tf("CreateZoneCategories", {"overwriteExisting": True, "zoneCategoryDataArray": rows}, "recolour")
    log("zone categories recoloured: %d (%s)" % (len(rows), ", ".join("%s=%s" % (r["name"], CFG["cats"][r["name"]]) for r in rows)))
    if miss:
        log("FLAG categories with no role (colour unchanged): %s" % ", ".join(miss))


# ---------------- stage: views ----------------
# ---- PEN MASTER TABLE v2 (Aras 13 Dec 16:38-16:39 UTC: one pen number = one colour in EVERY file; "dont forget how
# archicad treats pens" = elements store pen NUMBERS). IDENTICAL in bergama_pen_set_only_v1.py and
# bergama_personal_board_v1_1.py. Base = copy of "11 Grayscale"; standard pens keep their grayscale COLOURS (only the
# widths below change, as since the N6 v9 board); the palette lives ONLY on pens 241-254 (PALETTE_FINAL.md):
# 241 calm F5F1EB | 242 quiet D2C4B5 | 243 active EBD5D0 | 244 controlled C8A7A1 | 245 service BFBAB2 | 246 circ FAF9F7
# 247 deck D6A49A | 248 green A6A69D | 249 water A3B1C6 | 250 pedestrian D6A49A | 251 bike C8A7A1 | 252 car BFBAB2
# 253 lines/text 4D4D4D | 254 titles/scale text c8a7a1
PALETTE = ["F5F1EB", "D2C4B5", "EBD5D0", "C8A7A1", "BFBAB2", "FAF9F7", "D6A49A", "A6A69D", "A3B1C6",
           "D6A49A", "C8A7A1", "BFBAB2", "4D4D4D", "c8a7a1"]
PEN_TEXT, PEN_TITLE = 253, 254


# ---- PEN MASTER v6 (kit/inputs/pen_master/pen_master_v6.json, 9-colour palette 13 Dec 17:02 UTC): every pen explicit, one colour per pen number in all files
PEN_V6 = (
    "1:67615B:0.13 2:6B6357:0.13 3:425C80:0.10 4:7C7E44:0.10 5:7E444E:0.13 6:66615C:0.13 7:56514D:0.13 "
    "8:864D3C:0.13 9:806942:0.13 10:44767E:0.13 11:6F4C76:0.10 12:824440:0.13 13:59784A:0.13 "
    "14:7E6F44:0.10 15:7A4869:0.13 16:484C7A:0.13 17:88783A:0.13 18:F5F1EB:0.10 19:FFFFFF:0.10 "
    "20:D6A49A:0.13 21:4C4743:0.25 22:4F4940:0.25 23:31445E:0.18 24:5B5D32:0.13 25:5D3239:0.25 "
    "26:4B4744:0.18 27:3B3835:0.25 28:63392C:0.25 29:5E4D31:0.25 30:32575D:0.25 31:523857:0.18 "
    "32:60322F:0.25 33:425936:0.25 34:5D5232:0.10 35:5A354E:0.18 36:35385A:0.18 37:64592B:0.18 "
    "38:D2C4B5:0.10 39:FAF9F7:0.10 40:A3B1C6:0.13 41:67615B:0.18 42:6B6357:0.18 43:425C80:0.13 "
    "44:7C7E44:0.13 45:7E444E:0.18 46:66615C:0.18 47:56514D:0.18 48:864D3C:0.18 49:806942:0.18 "
    "50:44767E:0.18 51:6F4C76:0.13 52:824440:0.18 53:59784A:0.18 54:7E6F44:0.10 55:7A4869:0.18 "
    "56:484C7A:0.18 57:88783A:0.18 58:EBD5D0:0.10 59:EBD5D0:0.10 60:C8A7A1:0.13 61:8C857D:0.10 "
    "62:918778:0.10 63:5D7EAC:0.10 64:A7A960:0.10 65:A9606C:0.10 66:8B857E:0.13 67:7C746E:0.10 "
    "68:B36C56:0.10 69:AC8F5D:0.10 70:60A0A9:0.10 71:976AA0:0.10 72:AE615B:0.10 73:7BA267:0.10 "
    "74:A99760:0.10 75:A4658F:0.10 76:656AA4:0.10 77:B6A254:0.10 78:BFBAB2:0.10 79:F5F1EB:0.10 "
    "80:BFBAB2:0.13 81:9A948D:0.10 82:9F9689:0.10 83:728EB6:0.10 84:B2B474:0.10 85:B4747E:0.10 "
    "86:99948F:0.13 87:8C837D:0.10 88:BD7E6B:0.10 89:B69D72:0.10 90:74ABB4:0.10 91:A47CAB:0.10 "
    "92:B8746F:0.10 93:8BAE7A:0.10 94:B4A474:0.10 95:B0789D:0.10 96:787DB0:0.10 97:BFAE69:0.10 "
    "98:A3B1C6:0.10 99:D2C4B5:0.10 100:D2C4B5:0.13 101:DDDBD9:0.10 102:DFDCD8:0.10 103:D0D9E7:0.10 "
    "104:E5E6D1:0.10 105:E6D1D4:0.10 106:DDDBDA:0.10 107:CFCBC9:0.10 108:E9D4CE:0.10 109:E7DED0:0.10 "
    "110:D1E3E6:0.10 111:E1D3E3:0.10 112:E7D1CF:0.10 113:D8E4D3:0.10 114:E6E1D1:0.10 115:E5D2DE:0.10 "
    "116:D2D4E5:0.10 117:EAE4CD:0.10 118:C8A7A1:0.10 119:BFBAB2:0.10 120:A6A69D:0.13 121:FFFFFF:0.10 "
    "122:FFFFFF:0.10 123:FFFFFF:0.10 124:FFFFFF:0.10 125:FFFFFF:0.10 126:FFFFFF:0.10 127:FFFFFF:0.10 "
    "128:FFFFFF:0.10 129:FFFFFF:0.10 130:FFFFFF:0.10 131:FFFFFF:0.10 132:FFFFFF:0.10 133:FFFFFF:0.10 "
    "134:FFFFFF:0.10 135:FFFFFF:0.10 136:FFFFFF:0.10 137:FFFFFF:0.10 138:FFFFFF:0.10 139:FFFFFF:0.10 "
    "140:FFFFFF:0.10 141:A6A69D:0.10 142:BFBAB2:0.10 143:C8A7A1:0.10 144:D6A49A:0.10 145:A3B1C6:0.10 "
    "146:A3B1C6:0.10 147:A6A69D:0.10 148:C8A7A1:0.10 149:BFBAB2:0.10 150:A6A69D:0.10 151:D2C4B5:0.10 "
    "152:D6A49A:0.10 153:C8A7A1:0.10 154:D6A49A:0.10 155:C8A7A1:0.10 156:D2C4B5:0.10 157:D2C4B5:0.10 "
    "158:BFBAB2:0.10 159:A3B1C6:0.10 160:D2C4B5:0.10 161:F5F1EB:0.10 162:FAF9F7:0.10 163:EBD5D0:0.10 "
    "164:F5F1EB:0.10 165:A3B1C6:0.10 166:BFBAB2:0.10 167:D2C4B5:0.10 168:EBD5D0:0.10 169:D2C4B5:0.10 "
    "170:BFBAB2:0.10 171:FAF9F7:0.10 172:EBD5D0:0.10 173:D2C4B5:0.10 174:FAF9F7:0.10 175:EBD5D0:0.10 "
    "176:F5F1EB:0.10 177:FAF9F7:0.10 178:D2C4B5:0.10 179:FAF9F7:0.10 180:F5F1EB:0.10 181:F5F1EB:0.10 "
    "182:FAF9F7:0.10 183:EBD5D0:0.10 184:D2C4B5:0.10 185:BFBAB2:0.10 186:F5F1EB:0.10 187:FAF9F7:0.10 "
    "188:EBD5D0:0.10 189:D2C4B5:0.10 190:BFBAB2:0.10 191:F5F1EB:0.10 192:FAF9F7:0.10 193:EBD5D0:0.10 "
    "194:D2C4B5:0.10 195:BFBAB2:0.10 196:F5F1EB:0.10 197:FAF9F7:0.10 198:EBD5D0:0.10 199:D2C4B5:0.10 "
    "200:BFBAB2:0.10 201:F5F1EB:0.10 202:D2C4B5:0.10 203:FAF9F7:0.10 204:EBD5D0:0.10 205:C8A7A1:0.10 "
    "206:D6A49A:0.10 207:A6A69D:0.10 208:BFBAB2:0.10 209:A3B1C6:0.10 210:F5F1EB:0.10 211:D2C4B5:0.10 "
    "212:FAF9F7:0.10 213:EBD5D0:0.10 214:C8A7A1:0.10 215:D6A49A:0.10 216:A6A69D:0.10 217:BFBAB2:0.10 "
    "218:A3B1C6:0.10 219:F5F1EB:0.10 220:D2C4B5:0.10 221:F5F1EB:0.13 222:D2C4B5:0.13 223:FAF9F7:0.13 "
    "224:EBD5D0:0.13 225:C8A7A1:0.13 226:D6A49A:0.13 227:A6A69D:0.13 228:BFBAB2:0.13 229:A3B1C6:0.13 "
    "230:F5F1EB:0.13 231:D2C4B5:0.13 232:FAF9F7:0.13 233:EBD5D0:0.13 234:C8A7A1:0.13 235:D6A49A:0.13 "
    "236:A6A69D:0.13 237:BFBAB2:0.13 238:A3B1C6:0.13 239:F5F1EB:0.13 240:D2C4B5:0.13 241:F5F1EB:0.13 "
    "242:D2C4B5:0.13 243:EBD5D0:0.13 244:C8A7A1:0.13 245:BFBAB2:0.13 246:FAF9F7:0.13 247:D6A49A:0.13 "
    "248:A6A69D:0.13 249:A3B1C6:0.13 250:D6A49A:0.13 251:C8A7A1:0.13 252:BFBAB2:0.13 253:4D4D4D:0.13 "
    "254:C8A7A1:0.13 255:F5F1EB:0.10 "
)


def master_pens():
    P = []
    for tok in PEN_V6.split():
        i, h, w = tok.split(":")
        P.append({"index": int(i), "width": float(w),
                  "color": {"red": int(h[0:2], 16) / 255.0, "green": int(h[2:4], 16) / 255.0, "blue": int(h[4:6], 16) / 255.0}})
    return P
# ---- end PEN MASTER TABLE


def pen_widths():
    return master_pens()


def stage_views():
    pts = dict((a["name"], a) for a in t("GetAttributesByType", {"attributeType": "PenTable"})["attributes"])
    src = pts.get(u"11 Grayscale ◩")
    pd = {"name": PEN_SET, "pens": pen_widths()}
    if src:
        pd["sourceAttributeId"] = {"attributeId": src["attributeId"]}
    t("CreatePenTables", {"overwriteExisting": True, "penTableDataArray": [pd]})
    log("pen set: %s" % PEN_SET)
    t("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 0})
    have = [p[-1] for p, ni in tree("ProjectMap") if ni.get("type") in ("SectionItem", "ElevationItem")]
    det = {"linePenIndex": 25, "textPenIndex": 25, "storyHandleAppearance": "All", "useElementPens": True,
           "effectVectorShadow": False, "transparent": False, "horizontalRange": "Limited"}
    sd = [{"startCoordinate": {"x": s["a"][0], "y": s["a"][1]}, "endCoordinate": {"x": s["b"][0], "y": s["b"][1]},
           "depth": s["depth"], "name": s["name"], "id": s["id"], "floorIndex": 0, "details": det}
          for s in sections_plan() if s["name"] not in have]
    if sd:
        tf("CreateSections", {"sectionsData": sd}, "sections")
    ed = [{"startCoordinate": {"x": e["a"][0], "y": e["a"][1]}, "endCoordinate": {"x": e["b"][0], "y": e["b"][1]}, "depth": e["depth"],
           "name": e["name"], "id": e["id"], "floorIndex": 0, "details": det} for e in elev_plan() if e["name"] not in have]
    if ed:
        r_ = tf("CreateElevations", {"elevationsData": ed}, "elevations")
        if r_ and any(isinstance(x, dict) and x.get("error") for x in r_.get("elements", [])):
            log("FLAG elevation refused: %s" % json.dumps(r_)[:300])
    log("sections made %d, elevations made %d (one each per body)" % (len(sd), len(ed)))
    vm = tree("ViewMap")
    root = next(ni for p, ni in vm if ni.get("type") == "FolderItem" and len(p) == 2)
    want = [ni for p, ni in tree("ProjectMap") if ni.get("type") in ("StoryItem", "SectionItem", "ElevationItem", "Axonometry3DItem")]
    vf = sf("views")
    views = json.load(open(vf)) if os.path.exists(vf) else {}
    jobs = []
    for ni in want:
        if ni.get("type") == "StoryItem":                    # v1.1: own plan view per body (same story, own drawing)
            jobs += [(ni, u"%s || %s" % (ni.get("name"), b["name"]), b) for b in bodies()]
        else:
            jobs.append((ni, ni.get("name"), None))
    # v1.6 (laptop 13 Dec: a cloned section/elevation view keeps its window zoom too -> long cuts came out short):
    # zoom each script-made section/elevation window onto its body before cloning (horizontal = model x or y, vertical = z)
    span = {}
    for q in sections_plan() + elev_plan():
        b_ = bodies()[q["body"]]
        ax = q.get("axis") or "x"
        span[q["name"]] = ((q["a"][0], q["b"][0]) if ax == "x" else (q["a"][1], q["b"][1])) + (b_["z0"], b_["z1"])
    sdb = dict((d.get("name"), d["databaseId"]) for ty in ("Section", "Elevation")
               for d in (t("GetDatabases", {"types": [ty]}).get("databases") or []) if d.get("name"))
    for ni, nm, b in jobs:
        if nm in views:
            continue
        if b is None and nm in span and nm in sdb:
            h0, h1, z0, z1 = span[nm]
            tf("ChangeWindow", {"databaseId": sdb[nm]}, "section window")
            tf("SetZoom", {"zoomBox": {"xMin": min(h0, h1) - 3, "yMin": z0 - 2, "xMax": max(h0, h1) + 3, "yMax": z1 + 2}}, "zoom " + nm)
        if b is not None:                                  # v1.3c (laptop 13 Dec: a cloned plan view keeps the window's zoom):
            si = next((s_[0] for s_ in stories() if s_[2] == ni.get("name")), None)   # zoom onto this body first
            if si is not None:
                tf("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": si}, "plan window")
                tf("SetZoom", {"zoomBox": {"xMin": b["x0"] - 6, "yMin": b["y0"] - 6, "xMax": b["x1"] + 6, "yMax": b["y1"] + 6}}, "zoom " + nm)
        try:
            r = t("CloneProjectMapItemToViewMap", {"projectMapNavigatorItemId": ni["navigatorItemId"], "parentNavigatorItemId": root["navigatorItemId"]})
        except Exception:
            r = api("API.CloneProjectMapItemToViewMap", {"projectMapNavigatorItemId": ni["navigatorItemId"], "parentNavigatorItemId": root["navigatorItemId"]})
        views[nm] = r.get("createdNavigatorItemId") or r.get("navigatorItemId") or r
    t("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 0})
    mvo = sys.argv[sys.argv.index("--mvo") + 1] if "--mvo" in sys.argv else "03 Building Plans"     # v1.6a: per file (Begum: the option showing zone stamps)
    lc = sys.argv[sys.argv.index("--layers") + 1] if "--layers" in sys.argv else "02 Drafting"
    vs = {"penSetName": PEN_SET, "drawingScale": SCALE, "modelViewOptions": mvo,
          "layerCombination": lc, "graphicOverrideCombination": "No Overrides"}
    log("view settings: model view option '%s', layer combination '%s'" % (mvo, lc))
    items = [{"navigatorItemId": v, "viewSettings": vs} for v in views.values() if isinstance(v, dict) and v.get("guid")]
    tf("SetViewSettings", {"navigatorItemIdsWithViewSettings": items}, "view settings")
    log("board views 1:%d: %s" % (SCALE, ", ".join(sorted(views))))
    json.dump(views, open(vf, "w"))


# ---------------- stage: figures ----------------
SIL = {22: "Silhouette People Sitting and Reclining", 29: "Silhouette People Standing", 28: "Silhouette People Moving",
       23: "Silhouette People Interacting"}
CODES = [2903, 2807, 2305, 2915, 2811, 2908, 2912, 2801, 2910, 2819, 2917, 2312, 2905, 2816]     # as N6 board v9


def stage_figures():
    views = json.load(open(sf("views")))
    fp = sf("figures")
    old = json.load(open(fp)) if os.path.exists(fp) else {}
    lv = dict((i, z) for i, z, n in stories())
    made, k = {}, 0
    for s in [q for q in sections_plan() if not q.get("cross")]:          # v1.1d: no figures in cross sections (view frame unverified)
        vn = s["name"]
        if vn not in views:
            log("FLAG figures: view %s missing" % vn)
            continue
        figs = []
        for z in zones():
            xs = [p[0] for p in z["poly"]]
            ys = [p[1] for p in z["poly"]]
            if s["axis"] == "x":
                yv = s["a"][1]
                if not (min(ys) < yv < max(ys)) or max(xs) < s["lo"] or min(xs) > s["hi"]:
                    continue
                u = (min(xs) + max(xs)) / 2
            else:
                xv = s["a"][0]
                if not (min(xs) < xv < max(xs)) or max(ys) < s["lo"] or min(ys) > s["hi"]:
                    continue
                u = (min(ys) + max(ys)) / 2
            if (max(xs) - min(xs)) * (max(ys) - min(ys)) < 12.0:      # no figure in a small room (WC, store)
                continue
            figs.append((round(u, 2), lv.get(z["story"], 0.0), CODES[k % len(CODES)]))
            k += 1
        t("ChangeWindow", {"navigatorItemId": views[vn]})
        if old.get(vn):
            tf("DeleteElements", {"elements": [{"elementId": g} for g in old[vn]]}, "old figures")
        objs = [{"libraryPartName": SIL[c // 100], "coordinates": {"x": u, "y": round(z, 3), "z": 0.0}, "angle": 0.0,
                 "parameters": [{"name": "iSymbolType", "value": c}]} for u, z, c in figs]
        r = tf("CreateObjects", {"objectsData": objs}, vn) if objs else {}
        made[vn] = [e["elementId"] for e in (r or {}).get("elements", []) if isinstance(e, dict) and e.get("elementId")]
        log("figures in %s: %d of %d (one per crossed room over 12 m2)" % (vn, len(made[vn]), len(objs)))
    json.dump(made, open(fp, "w"))


# ---------------- stage: layout ----------------
def _box(o):
    """content box (x0, y0, x1, y1) from a GetDrawingContentBoxes item, whatever its key names (as N6 board v8)"""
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


def _has_cmd(name):
    """True when this Tapir answers the command (an unknown command returns an error naming it)"""
    try:
        r = _post({"command": "API.ExecuteAddOnCommand", "parameters": {"addOnCommandId": {"commandNamespace": "TapirCommand", "commandName": name},
                                                                         "addOnCommandParameters": {}}}, 30.0)
    except Exception:
        return False
    txt = json.dumps(r).lower()
    return not ("not found" in txt or "unknown" in txt or "doesn't exist" in txt or "does not exist" in txt)


def colx(a, b):
    return M + (a - 1) * (CW + G), M + b * CW + (b - 1) * G


def stage_layout():
    who = PROJ[1]
    views = json.load(open(sf("views")))
    ddir = os.path.join(ROOT, *(("Assets",) if os.path.isdir(os.path.join(ROOT, "Assets", "output", "personal_boards")) else ()), "output", "personal_boards", who, "diagrams")
    idir = os.path.join(ROOT, "input", "personal_boards", who)
    odir = os.path.join(ROOT, *(("Assets",) if os.path.isdir(os.path.join(ROOT, "Assets", "output", "personal_boards")) else ()), "output", "personal_boards", who)
    os.makedirs(odir, exist_ok=True)
    LAYOUT = u"C-%s personal board" % who.upper()
    fp = sf("layout")
    st = json.load(open(fp)) if os.path.exists(fp) else {}
    _pts = dict((a_["name"], a_) for a_ in t("GetAttributesByType", {"attributeType": "PenTable"})["attributes"])
    _src = _pts.get(u"11 Grayscale \u25e9") or next((a_ for n_, a_ in _pts.items() if n_.startswith("11 Grayscale")), None)
    _pd = {"name": PEN_SET, "isActiveForLayout": True, "pens": master_pens()}
    if _src:
        _pd["sourceAttributeId"] = {"attributeId": _src["attributeId"]}
    t("CreatePenTables", {"overwriteExisting": True, "penTableDataArray": [_pd]})
    found = [d for d in t("GetDatabases", {"types": ["Layout"]})["databases"] if d.get("name") == LAYOUT]
    if found and not st.get("db"):
        st = {"db": found[0]["databaseId"], "els": []}
    if not st.get("db"):
        r = t("CreateLayout", {"layoutsData": [{"layoutName": LAYOUT, "masterLayoutName": u"Bergama A0 portrait",
                                                "paperWidth": SHEET[0], "paperHeight": SHEET[1], "position": "last",
                                                "layoutParameters": {"leftMargin": 10, "rightMargin": 10, "topMargin": 10,
                                                                     "bottomMargin": 10, "doNotIncludeInNumbering": True}}]})
        lay = (r.get("databases") or r.get("layouts") or [r])[0]
        st = {"db": lay.get("databaseId"), "nav": lay.get("navigatorItemId"), "els": []}
        if not st["db"]:
            raise SystemExit("STOP: layout made but no databaseId returned: %s" % json.dumps(r)[:300])
        log("layout %s A0 portrait %d x %d mm" % (LAYOUT, SHEET[0], SHEET[1]))
    elif st.get("els"):
        t("ChangeWindow", {"databaseId": st["db"]})
        tf("DeleteElements", {"elements": [{"elementId": g} for g in st["els"]]}, "last run's layout items")
        st["els"] = []
    db = st["db"]
    k = 1000.0 / SCALE                                     # model m -> layout mm
    bs = bodies()
    st_ = [s for s in stories() if any(z["story"] == s[0] for z in zones())] or stories()[:2]
    plan_stories = st_[:2]                                 # ground + first (roof shows in the 3D views)
    if len(st_) > 2:
        log("FLAG %d stories hold zones; the board shows the lowest 2 (%s)" % (len(st_), ", ".join(n for i, z, n in plan_stories)))
    LBL = 7.0                                              # mm above each drawing for its title
    MRG = 1.5                                              # m round each body in a plan
    # row heights (mm, from the top): plans = bodies stacked per floor column; sections; elevation
    plan_h = sum((b["y1"] - b["y0"] + 2 * MRG) * k + LBL for b in bs) + G * (len(bs) - 1)
    # v1.3 (hub / Begum): ONE body -> its drawings may use cols 1-9; floors stacked when a floor is wider than half
    SINGLE = len(bs) == 1
    HALFW = colx(1, 6)[1] - colx(1, 6)[0]
    NINE = colx(1, 9)[1] - colx(1, 9)[0]
    STACK = SINGLE and (bs[0]["x1"] - bs[0]["x0"] + 2 * MRG) * k > HALFW
    if STACK:
        plan_h = len(plan_stories) * ((bs[0]["y1"] - bs[0]["y0"] + 2 * MRG) * k + LBL) + G * (len(plan_stories) - 1)
    z0 = min(b["z0"] for b in bs) - 1.5
    z1 = max(b["z1"] for b in bs) + 1.5
    sec_h = (z1 - z0) * k + LBL
    rows = {"A": (20.0, 70.0), "B": (79.0, 199.0), "C": (208.0, 348.0)}     # v1.1d: B, C 30 mm lower each (room for cross sections)
    y = 357.0
    if not SINGLE:                                          # v1.4 layout v4c: B 90 mm, C 120 mm high -> 60 mm more for the bottom row
        rows["B"], rows["C"] = (79.0, 169.0), (178.0, 298.0)
        y = 307.0
    rows["D"] = (y, y + plan_h); y += plan_h + G
    rows["E"] = (y, y + sec_h); y += sec_h + G
    rows["X"] = (y, y + sec_h); y += sec_h + G             # cross sections
    ex = elev_plan()
    rows["F"] = (y, y + sec_h); y += sec_h + G
    rows["G"] = (y, SHEET[1] - M)
    log("rows (mm from top): " + ", ".join("%s %.0f-%.0f" % (r_, a, b) for r_, (a, b) in sorted(rows.items())))
    if rows["G"][1] - rows["G"][0] < 150:
        log("FLAG bottom row only %.0f mm high (plans / sections taller than the wireframe)" % (rows["G"][1] - rows["G"][0]))
    dd, titles, pics, holes = [], [], [], []

    meta = []                                               # (u0, v0, Lm, Bm) per drawing, for the anchor fix
    dbox = []
    auto = set()                                            # drawings framed on their own content box
    HALF = (colx(1, 6)[1] - colx(1, 6)[0]) / k              # m that fit in half the board

    def fit_u(lo, hi, b, cap=None):
        """v1.1: a clip wider than half the board is cut to half, centred on the body's ZONES (decks / canopies outside
        the rooms are what is cut); v1.3: cap = other width in m (one-body boards: 9 columns)"""
        HALF_ = cap or HALF
        if hi - lo <= HALF_:
            return lo, hi
        zx = [p_[0] for z in zones() for p_ in z["poly"]
              if b["x0"] <= sum(q[0] for q in z["poly"]) / len(z["poly"]) <= b["x1"]
              and b["y0"] <= sum(q[1] for q in z["poly"]) / len(z["poly"]) <= b["y1"]]
        c = (min(zx) + max(zx)) / 2 if zx else (lo + hi) / 2
        log("FLAG %s: %.1f m wide, cut to %.1f m round its rooms (1/%d)" % (b["name"], hi - lo, HALF_, SCALE))
        return c - HALF_ / 2, c + HALF_ / 2

    def drawing(vn, clip, L, T, title):
        """clip = (u0, u1, v0, v1) in the view's own coordinates (m); L, T = top-left on the sheet, mm from top-left.
        v1.1: Archicad anchors a drawing at the BOTTOM-LEFT OF ITS CONTENT BOX (laptop check 13 Dec: all 8 v1 drawings
        sat off their clip frames); the position is set again once the content boxes are known (see below)"""
        if vn not in views:
            log("FLAG view %s missing: %s not placed" % (vn, title))
            return
        u0, u1, v0, v1 = clip
        w, h = (u1 - u0) * k, (v1 - v0) * k
        Lm, Bm = L / 1000.0, (SHEET[1] - T - LBL - h) / 1000.0
        dd.append({"navigatorItemId": views[vn], "layoutDatabaseId": db, "name": title, "scale": 1.0, "angle": 0.0,
                   "position": {"x": Lm, "y": Bm},
                   "clipPolygon": [{"x": Lm, "y": Bm}, {"x": Lm + w / 1000.0, "y": Bm}, {"x": Lm + w / 1000.0, "y": Bm + h / 1000.0},
                                   {"x": Lm, "y": Bm + h / 1000.0}]})
        meta.append((u0, v0, Lm, Bm))
        titles.append((L, T, title + u"   1/%d" % SCALE))
        dbox.append({"label": title, "L": L, "T": T + LBL, "R": L + w, "B": T + LBL + h, "view": vn,
                     "u0": u0, "u1": u1, "v0": v0, "v1": v1, "auto": False})          # v1.2: the PDF compose step cuts these
        return w

    # D: plans, own view per body; ground floor cols 1-6, first floor cols 7-12; bodies stacked
    for j, (si, lev, sn) in enumerate(plan_stories):
        L = colx(1, 6)[0] if (j == 0 or STACK) else colx(7, 12)[0]
        T = rows["D"][0]
        if STACK:                                          # one wide body: floors one under the other, cols 1-9
            T += j * ((bs[0]["y1"] - bs[0]["y0"] + 2 * MRG) * k + LBL + G)
        for i, b in enumerate(bs):
            u0, u1 = fit_u(b["x0"] - MRG, b["x1"] + MRG, b, NINE / k if STACK else None)
            drawing(u"%s || %s" % (sn, b["name"]), (u0, u1, b["y0"] - MRG, b["y1"] + MRG), L, T,
                    u"%s  %s  +%.2f" % (sn.upper(), b["name"].upper(), lev))
            T += (b["y1"] - b["y0"] + 2 * MRG) * k + LBL + G
    # E: sections (own view per body), body 1 cols 1-6, body 2 cols 7-12
    longs = [s for s in sections_plan() if not s.get("cross")]
    for i, s in enumerate(longs[:2]):
        L = colx(1, 6)[0] if i == 0 else colx(7, 12)[0]
        u0, u1 = fit_u(s["lo"], s["hi"], bs[s["body"]], NINE / k if SINGLE else None) if s["axis"] == "x" else (s["lo"], s["hi"])
        drawing(s["name"], (u0, u1, z0, z1), L, rows["E"][0], s["name"].split(" (")[0].upper() + u"  " + body_name(s["body"]).upper())
    # X: cross sections, body 1 cols 1-6, body 2 cols 7-12; their frame = their own content box (set after the first make)
    for i, s in enumerate([s for s in sections_plan() if s.get("cross")][:2]):
        L = colx(1, 6)[0] if i == 0 else colx(7, 12)[0]
        drawing(s["name"], (s["lo"], s["hi"], z0, z1), L, rows["X"][0], s["name"].split(" (")[0].upper() + u"  " + body_name(s["body"]).upper() + u"  CROSS")
        auto.add(len(dd) - 1)
        dbox[-1]["auto"] = True
    # F: south elevations, own view per body
    for i, e in enumerate(ex[:2]):
        L = colx(1, 6)[0] if i == 0 else colx(7, 12)[0]
        b = bs[e["body"]]
        u0, u1 = fit_u(b["x0"] - 3, b["x1"] + 3, b, NINE / k if SINGLE else None)
        drawing(e["name"], (u0, u1, z0, z1), L, rows["F"][0], u"SOUTH ELEVATION (model)  " + b["name"].upper())
    if dd:
        scratch_sheets(st, sorted(set(d_["view"] for d_ in dbox)), views)
        log("drawings: %d frames, cut from the scratch sheets by the compose step (v1.2: no Archicad clip frames)" % len(dbox))

    # pictures: diagrams (diagrams script) + Aras's pictures; V1 falls back to the Archicad axonometry
    def slot(path, a, b, T, B, label, LR=None):
        L, R = LR or colx(a, b)
        titles.append((L, T, label))
        if path and os.path.isfile(path):
            pics.append((path, L, T + LBL, R, B, label))
        else:
            holes.append(label)
            pics.append((None, L, T + LBL, R, B, label))
    D = lambda n: os.path.join(ddir, n)
    I = lambda n: next((os.path.join(idir, n + e) for e in (".png", ".jpg", ".jpeg") if os.path.isfile(os.path.join(idir, n + e))), None)
    slot(D("corridor.png"), 9, 12, rows["A"][0], rows["A"][1], u"CORRIDOR CONTEXT")
    slot(I("idea_gpt") or D("idea.png"), 1, 4, rows["B"][0], rows["B"][1], u"IDEA + RULES")
    slot(I("zones_gpt") or D("zones.png"), 5, 8, rows["B"][0], rows["B"][1], u"ABSTRACT ZONES")
    slot(I("users_gpt") or D("users.png"), 9, 12, rows["B"][0], rows["B"][1], u"USERS")
    slot(D("site.png"), 1, 12, rows["C"][0], rows["C"][1], u"SITE PLAN + CIRCULATION   1/500")
    if SINGLE:                                             # wireframe v3: right column beside the plans
        slot(I("programme"), 10, 12, rows["D"][0], rows["F"][1], u"PROGRAMME + VERTICAL CIRCULATION")
    g0, g1 = rows["G"]
    slot(D("zone_axo.png"), 1, 3, g0, g1, u"ZONE AXONOMETRY")
    v1 = I("V1")                                           # v1.7: no Archicad 3D fallback (Aras 20:19 "all wrong"); UE5 render only
    if not SINGLE:
        # v1.4 layout v4c: exploded axo per body (Archicad 3D Documents exported as input\<who>\axo_<key>.png,
        # key = first word of the body name, e.g. axo_lab.png / axo_public.png); materials are labelled on the axos.
        # Neither present -> the script-drawn structure picture spans both slots.
        ax = [(I("axo_" + body_name(b_).split()[0].lower()), body_name(b_)) for b_ in range(2)]
        if any(p_ for p_, _ in ax):
            for i_, (p_, nm) in enumerate(ax):
                slot(p_, 4 + 3 * i_, 6 + 3 * i_, g0, g1, u"EXPLODED AXONOMETRY  " + nm.upper())
        else:
            log("FLAG no axo_<body>.png in %s: structure picture used for both bodies" % idir)
            slot(I("structure"), 4, 9, g0, g1, u"EXPLODED AXONOMETRY + MATERIAL")
        mid = g0 + (g1 - g0) * 0.58
        slot(I("mood"), 10, 12, g0, mid, u"MOOD BOARD")
        L_, R_ = colx(10, 12)
        h_ = (R_ - L_ - G) / 2.0
        slot(v1, 10, 12, mid + G, g1, u"V1", (L_, L_ + h_))
        slot(I("V2"), 10, 12, mid + G, g1, u"V2", (L_ + h_ + G, R_))
    else:
        slot(v1, 4, 6, g0, g1, u"V1  EXTERIOR")
        slot(I("V2"), 7, 9, g0, g1, u"V2  INTERIOR / SECTION PERSPECTIVE")
        mid = g0 + (g1 - g0) * 0.62
        slot(I("mood"), 10, 12, g0, mid, u"MOOD BOARD")
        slot(I("structure"), 10, 12, mid + G, g1, u"STRUCTURE + MATERIAL")
    t("ChangeWindow", {"databaseId": db})
    # boxes for the PDF compose step (bergama_personal_board_compose_v1.py): mm from the sheet's top-left
    json.dump({"sheet_mm": SHEET, "scale": SCALE, "drawings": dbox, "scratch": st.get("scratch", {}), "scratch_pos_mm": [20.0, 20.0],
               "boxes": [{"path": p_, "label": lb, "L": L_, "T": T_, "R": R_, "B": B_} for p_, L_, T_, R_, B_, lb in pics]},
              open(os.path.join(odir, "%s_board_boxes.json" % who), "w"), indent=1)
    has_pic = _has_cmd("CreatePictures")
    if not has_pic:
        log("pictures: this Tapir has no CreatePictures -> boxes written to %s_board_boxes.json for the compose step" % who)
        pics_place = []
    else:
        pics_place = pics
    for path, L, T, R, B, label in pics_place:
        if not path:
            continue
        with open(path, "rb") as f:
            hd = f.read(26)
        if hd[:8] == b"\x89PNG\r\n\x1a\n":
            iw, ih = int.from_bytes(hd[16:20], "big"), int.from_bytes(hd[20:24], "big")
        else:
            iw, ih = 4, 3
            log("FLAG %s is not a PNG: size read as 4:3" % os.path.basename(path))
        w = min(R - L, (B - T) * iw / float(ih))
        h = w * ih / float(iw)
        cxm, cym = (L + w / 2) / 1000.0, (SHEET[1] - T - h / 2) / 1000.0          # top-left aligned in its box
        r = tf("CreatePictures", {"databaseId": db, "picturesData": [{"path": path, "name": label, "position": {"x": cxm, "y": cym},
                                                                         "anchorPoint": "Center", "width": w / 1000.0}]}, label)
        st["els"] += [e["elementId"] for e in (r or {}).get("elements", []) if isinstance(e, dict) and e.get("elementId")]
    log("pictures placed in Archicad: %d; empty boxes: %s" % (len([q for q in pics_place if q[0]]), ", ".join(holes) or "none"))
    if holes:
        log("FLAG empty boxes (picture not found): %s" % ", ".join(holes))
    # texts: title band + one title per drawing / box (title colour pen 6), small body line (pen 5)
    L1 = colx(1, 8)[0]
    tx = [{"coordinate": {"x": L1 / 1000.0, "y": (SHEET[1] - 38.0) / 1000.0, "z": 0}, "text": CFG["title"], "height": 14.0, "pen": PEN_TITLE,
           "style": {"bold": True, "anchor": "LeftBottom"}},
          {"coordinate": {"x": L1 / 1000.0, "y": (SHEET[1] - 52.0) / 1000.0, "z": 0},
           "text": u"%s   |   %s   |   ARCH 4410 Panel Review III" % (CFG["person"], CFG["node"]), "height": 6.0, "pen": PEN_TITLE,
           "style": {"anchor": "LeftBottom"}},
          {"coordinate": {"x": L1 / 1000.0, "y": (SHEET[1] - 64.0) / 1000.0, "z": 0}, "text": CFG["idea"], "height": 5.0, "pen": PEN_TEXT,
           "style": {"anchor": "LeftBottom"}}]
    for L, T, s in titles:
        tx.append({"coordinate": {"x": L / 1000.0, "y": (SHEET[1] - T - 5.0) / 1000.0, "z": 0}, "text": s, "height": 3.5, "pen": PEN_TITLE,
                   "style": {"bold": True, "anchor": "LeftBottom"}})
    r = tf("CreateTexts", {"textsData": tx, "databaseId": db}, "texts")
    st["els"] += [e["elementId"] for e in (r or {}).get("elements", []) if isinstance(e, dict) and e.get("elementId")]
    log("layout texts: %d" % len(tx))
    # v1.4: the texts also go to the boxes json, so compose builds the A0 page itself (Archicad's published
    # board page could not be found reliably: other layouts published too, orientation changed per file)
    bf = os.path.join(odir, "%s_board_boxes.json" % who)
    bj = json.load(open(bf, encoding="utf-8"))
    bj["texts"] = [{"x": q["coordinate"]["x"] * 1000.0, "y_top": SHEET[1] - q["coordinate"]["y"] * 1000.0, "text": q["text"],
                    "h": q["height"], "pen": q["pen"], "bold": bool((q.get("style") or {}).get("bold"))} for q in tx]
    json.dump(bj, open(bf, "w", encoding="utf-8"), indent=1)
    json.dump(st, open(fp, "w"))
    tf("SaveCurrentWindowAsImage", {"imageFilePath": os.path.join(odir, "%s_personal_board_preview.png" % who), "entireDrawing": True}, "preview")


SCR_W0 = 3000                                               # scratch sheet widths 3000, 3001, ... mm (page = view)


def scratch_sheets(st, vnames, views):
    """v1.2 (13 Dec laptop tests: Archicad moves clipped drawings; unclipped ones sit with their bounds' bottom-left
    exactly at the given position): one scratch layout per view, the WHOLE view unclipped at (20, 20) mm, 1/SCALE;
    the compose step cuts each body out of the published PDF. Writes st["scratch"] = {view: {w_mm, cb}}"""
    pti = next(a["index"] for a in t("GetAttributesByType", {"attributeType": "PenTable"})["attributes"] if a["name"] == PEN_SET)
    have = dict((d["name"], d["databaseId"]) for d in t("GetDatabases", {"types": ["Layout"]})["databases"] if d.get("name"))
    for g in st.get("scratch_els", []):
        tf("DeleteElements", {"elements": [{"elementId": g}]}, "old scratch drawing")
    st["scratch_els"], st["scratch"], st["scratch_nav"] = [], {}, st.get("scratch_nav", {})
    # v1.8 (laptop 13 Dec: reused "ZZ scratch2 nn" layouts published at A0 without their ZZSCR tag): FRESH layouts each
    # run, named by the run time; last run's scratch layouts are deleted first
    import time as _time
    rid = _time.strftime("%H%M%S")
    for nm_, nav_ in list(st["scratch_nav"].items()):
        tf("DeleteNavigatorItems", {"navigatorItemIds": [nav_]}, "old scratch layout " + nm_)
    st["scratch_nav"] = {}
    have = dict((d["name"], d["databaseId"]) for d in t("GetDatabases", {"types": ["Layout"]})["databases"] if d.get("name"))
    for n, vn in enumerate(vnames):
        if vn not in views:
            log("FLAG view %s missing: not on a scratch sheet" % vn)
            continue
        nm = u"ZZ scr%s %02d" % (rid, n)    # v1.8: new name every run (never a reused layout)
        if nm in have:
            db = have[nm]
        else:
            r = t("CreateLayout", {"layoutsData": [{"layoutName": nm, "masterLayoutName": u"Bergama A0 portrait",
                                                    "paperWidth": SCR_W0 + n, "paperHeight": 1400.0, "position": "last",
                                                    "layoutParameters": {"leftMargin": 0, "rightMargin": 0, "topMargin": 0,
                                                                         "bottomMargin": 0, "doNotIncludeInNumbering": True}}]})
            lay = (r.get("databases") or r.get("layouts") or [r])[0]
            db = lay.get("databaseId")
            st["scratch_nav"][nm] = lay.get("navigatorItemId")
        t("ChangeWindow", {"databaseId": db})
        r = t("CreateDrawings", {"drawingsData": [{"navigatorItemId": views[vn], "layoutDatabaseId": db, "name": vn, "scale": 1.0,
                                                   "angle": 0.0, "position": {"x": 0.020, "y": 0.020}}]})
        ids = [e.get("elementId") for e in r.get("elements", []) if isinstance(e, dict) and e.get("elementId")]
        if not ids:
            log("FLAG scratch drawing %s refused: %s" % (vn, json.dumps(r)[:200]))
            continue
        tf("SetDetailsOfElements", {"elementsWithDetails": [{"elementId": ids[0], "details": {"typeSpecificDetails": {
            "penTableUsageMode": "OwnPenTable", "penTableIndex": pti, "titleLibraryPartIndex": 0}}}]}, "scratch pens")
        tf("UpdateDrawings", {"elements": [{"elementId": ids[0]}]}, "scratch update")
        cb = None
        try:
            rb = t("GetDrawingContentBoxes", {"elements": [{"elementId": ids[0]}]})
            cb = _box(rb.get("contentBoxes") or rb.get("boxes") or rb.get("drawings") or rb.get("elements") or rb)
        except Exception as ex:
            log("FLAG content box %s: %s" % (vn, str(ex)[:160]))
        # v1.3b (laptop 13 Dec: Archicad gives every scratch page the master's size, so pages are found by a tag text)
        tag = u"ZZSCR%02d" % n
        r2 = tf("CreateTexts", {"textsData": [{"coordinate": {"x": 0.005, "y": 0.005, "z": 0}, "text": tag, "height": 3.0, "pen": 1,
                                               "style": {"anchor": "LeftBottom"}}], "databaseId": db}, "scratch tag")
        ids += [e["elementId"] for e in (r2 or {}).get("elements", []) if isinstance(e, dict) and e.get("elementId")]
        st["scratch_els"] += ids
        st["scratch"][vn] = {"w_mm": SCR_W0 + n, "cb": cb, "layout": nm, "tag": tag}
        log("scratch %s: %s  content box %s" % (nm, vn, cb))


def axo_picture(views, odir):
    vn = next((n for n in views if "axonometry" in n.lower()), None)
    if not vn:
        return None
    try:
        t("ChangeWindow", {"navigatorItemId": views[vn]})
        tf("ShowAllIn3D", None, "3D all")
        t("RebuildView")
        png = os.path.join(odir, "%s_axo.png" % PROJ[1])
        t("SaveCurrentWindowAsImage", {"imageFilePath": png})
        log("V1 = Archicad axonometry (no input V1.png)")
        return png
    except Exception as ex:
        log("FLAG axonometry picture: %s" % str(ex)[:200])
        return None


# ---------------- stage: pdf ----------------
def stage_pdf():
    who = PROJ[1]
    odir = os.path.join(ROOT, *(("Assets",) if os.path.isdir(os.path.join(ROOT, "Assets", "output", "personal_boards")) else ()), "output", "personal_boards", who)
    LAYOUT = u"C-%s personal board" % who.upper()
    st = json.load(open(sf("layout")))
    sets = [s.get("name") for s in t("GetPublisherSets").get("publisherSets", [])]
    ps = next((s for s in sets if any(k in (s or "").lower() for k in ("layout", "pafta"))), sets[0])   # v1.6b: Turkish "Paftalar" sets
    pub = []

    def walk(n):
        ni = n.get("navigatorItem", n)
        pub.append(ni)
        for c in ni.get("children", []) or []:
            walk(c)
    walk(api("API.GetNavigatorItemTree", {"navigatorTreeId": {"type": "PublisherSets", "name": ps}})["navigatorTree"]["rootItem"])
    sel = [ni["navigatorItemId"] for ni in pub if ni.get("name") == LAYOUT or
           (ni.get("sourceNavigatorItemId") or {}).get("guid") == (st.get("nav") or {}).get("guid")]
    if not sel:
        raise SystemExit("STOP: layout %s not in publisher set %r" % (LAYOUT, ps))
    scr_names = set(v["layout"] for v in (st.get("scratch") or {}).values())
    sel += [ni["navigatorItemId"] for ni in pub if ni.get("name") in scr_names]
    r = t("PublishPublisherSet", {"publisherSetName": ps, "outputPath": odir,
                                  "selectedNavigatorItemIds": [{"navigatorItemId": x} for x in sel]}, timeout=1800.0)
    log("published %r -> %s" % (ps, odir))
    try:
        try:
            import pymupdf as fitz
        except ImportError:
            import fitz
        written = [p for p in (r or {}).get("writtenFiles", []) or [] if p.lower().endswith(".pdf")]
        if not written:                                                      # v1 run: Archicad returned no file list
            cand = [os.path.join(odir, f) for f in os.listdir(odir) if f.lower().endswith(".pdf") and not f.startswith(who + "_personal_board")]
            written = sorted(cand, key=os.path.getmtime)[-1:]
            log("published file read from the folder: %s" % (written or "FLAG none"))
        for fpdf in written:
            d = fitz.open(fpdf)
            # v1.3d: pages told apart by the ZZSCRnn tag text, never by order or size alone
            tagged = set(i for i, p_ in enumerate(d) if any(w_[4].startswith("ZZSCR") for w_ in p_.get_text("words")))
            untag = [i for i in range(len(d)) if i not in tagged]
            pg = [i for i in untag if abs(d[i].rect.width / 72 * 25.4 - SHEET[0]) < 5 and abs(d[i].rect.height / 72 * 25.4 - SHEET[1]) < 5]
            if not pg:
                log("FLAG no untagged %d x %d mm page; page sizes (mm): %s" % (SHEET[0], SHEET[1],
                    ["%dx%d%s" % (q.rect.width / 72 * 25.4, q.rect.height / 72 * 25.4, " tag" if i in tagged else "") for i, q in enumerate(d)]))
                pg = [i for i in untag if d[i].rect.height > d[i].rect.width] or untag[:1]
            log("board page %s of %d, scratch pages %d" % (pg[:1], len(d), len(tagged)))
            if pg:
                o = fitz.open()
                o.insert_pdf(d, from_page=pg[0], to_page=pg[0])
                o.save(os.path.join(odir, "%s_personal_board_A0.pdf" % who))
                o.close()
            sp = sorted(tagged)                                                                  # scratch view pages
            if sp:
                o = fitz.open()
                for i in sp:
                    o.insert_pdf(d, from_page=i, to_page=i)
                o.save(os.path.join(odir, "%s_views_1to%d.pdf" % (who, SCALE)))
                o.close()
                log("scratch view pages: %d -> %s_views_1to%d.pdf" % (len(sp), who, SCALE))
            else:
                log("FLAG no scratch view pages in the published PDF")
            d.close()
            if pg:
                os.remove(fpdf)
        log("board PDF: " + os.path.join(odir, "%s_personal_board_A0.pdf" % who))
        comp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bergama_personal_board_compose_v1.py")
        if os.path.isfile(comp):
            import subprocess
            out = subprocess.run([sys.executable, comp, "--who", who], capture_output=True, text=True)
            log("compose: " + (out.stdout.strip().splitlines() or ["no output"])[-1] + ("  FLAG " + out.stderr[-300:] if out.returncode else ""))
        else:
            log("FLAG compose script not beside this one: diagrams not put on the PDF")
    except ImportError:
        log("PyMuPDF missing: the board is the A0 page of the published PDF")


CFG = {}


def main():
    os.makedirs(LOG_DIR, exist_ok=True)
    who = sys.argv[sys.argv.index("--who") + 1].lower() if "--who" in sys.argv else "n6"
    if who not in WHO:
        raise SystemExit("STOP: --who must be one of %s" % ", ".join(WHO))
    CFG.update(WHO[who])
    find_port(CFG["match"])
    stg = [a for a in sys.argv[1:] if a in ("colours", "views", "figures", "layout", "pdf")] or ["colours", "views", "figures", "layout", "pdf"]
    pi = t("GetProjectInfo")
    name = os.path.splitext(pi.get("projectName") or "untitled")[0]
    PROJ[:] = [name, who]
    log("Bergama personal board %s  %s  who %s  project %s  stages %s" % (VERSION, time.strftime("%Y-%m-%d %H:%M:%S"), who, name, stg))
    if "_board" not in name.lower() and name.lower() != EXACT.lower():
        raise SystemExit("STOP: %s is not a _board copy. Nothing changed." % name)
    tf("SetDialogAutoClose", {"enabled": True}, "dialog auto close")
    for s in stg:
        globals()["stage_" + s]()
        tf("SaveProject", None, "save")
        log("saved after %s" % s)
    with open(os.path.join(LOG_DIR, "personal_board_%s_%s.txt" % (who, time.strftime("%Y-%m-%d_%H%M"))), "w", encoding="utf-8") as f:
        f.write("\n".join(LOG))
    print("FLAG lines: %d" % sum(1 for x in LOG if "FLAG" in x))


if __name__ == "__main__":
    main()
