# -*- coding: utf-8 -*-
"""Bergama N6 research centre, building script v35 (10 Dec 2026): REWRITE FROM AN EMPTY SHEET.

Why (Aras 10 Dec 08:07-08:39 UTC): v33/v34 "so bad", "everything is floating", "not even close" to Nil's hub; "review
the n6 building really really indepth ... if we need rewrite it from the beginning"; "keep things realistic think about
how a person will experience that space"; "the roofs are awful in terms design language"; "make it more architectural
think about how high the ceilings are", "if a place is too high people gonna feel like they are in a well"; "for normal
rooms we can go till 4m height", "story heights should be the same", "sometimes we will have gallery spaces above the
top like for atrium"; "try to keep every room size reasonable ... impossible to furnish inside"; "build n6 file from an
empty template as always".

What v35 is (all sizes not from the room program are DESIGN / ASSUMED):
- ONE storey. Rooms are rectangles on wall centre lines, written one by one (no automatic strip layout). Walls come
  from the rooms: two rooms -> inner wall, room + outside -> outer composite wall (core outside face on the outline),
  rooms of one open space -> no wall. Program areas from N6_room_program_FINAL_v5 (PROG, checked +-10 %).
- ONE roof module for the whole N6: 7.5 m, every roof plane rises 1.00 m over 7.5 m (7.6 deg), from +3.00 to +4.00
  (storey height 4.00). LAB = north-light saw-tooth (every plane falls to -y, a glass strip + two beams on each tooth
  line). PUBLIC wing = folded chain (valley +3.00 / ridge +4.00, fold lines across the wing, V posts on the terrace).
  Atrium + conference hall = the same fold 2 m higher (+5.00 / +6.00), the only tall rooms. Small rooms get a 2.70 m
  ceiling.
- REAL STRUCTURE, nothing floats: glulam beams on every tooth / fold line (top = roof underside), timber rafters every
  1.5 m between the beams (drawn as narrow roof strips), round posts under every beam run longer than the limit; walls
  on a beam line end under the beam, all other walls are raised over the roof and trimmed to it. Sizing rule (research
  answer A, archicad/research_answers_2026-12-02/unpacked/ANSWER_A_structure_sizing.md lines 28-29: "GLULAM/LVL JOISTS
  8m MAX TYPICAL L/D = 16-20", "GLULAM/LVL BEAMS 18m MAX TYPICAL L/D = 12-16"; line 17 "Cantilevers are typically 1/3
  the length of the backspan."): rafters 7.5 m / 0.40 = L/19; lab + wing beams 0.40 deep with a wall or post at most 8 m apart
  (L/20, posts are added where a run is longer); the hall beams 15 m / 1.10 = L/14.
- Furniture in every room (hub library parts, chairs face their tables), zone + framed label per room.
- SELF-CHECK at the end: bounding boxes of posts, beams, roofs and walls are read back from Archicad and compared
  with the heights they must have; every miss prints a FLAG line. Room sizes: FLAG when a room is thinner than 2.4 m
  or longer than 2 x its width (WCs, stores, circulation excepted) or off its program area by more than 10 %.

Frame: file x along the red lines, y across. LAB on the west (x -10.8..70.75, floor 0.00), PUBLIC on the east
(x 257.5..332.5), both on floor 0.00 (--site-levels: public 2.758 m lower). North = survey +y turned by the site rotation 310.090 (ASSUMED): the lab glass
strips face file +y (about north-east).

Run on the PC with Archicad 30 + Tapir, the target file open:  python bergama_n6_building_v35.py --no-open --port N
Target Downloads\\Bergama\\output\\n6_building\\Bergama_N6_building_v35.pln = a fresh copy of the empty template
(--base <file>; nothing is renamed or moved by this script). Log: Downloads\\Bergama\\logs\\n6_building_v35_<date>.txt
"""
import colorsys, json, math, os, shutil, sys, time, urllib.request

VERSION = "v35"
HOME = os.path.expanduser("~")
ROOT = os.path.join(HOME, "Downloads", "Bergama")
OUT_DIR = os.path.join(ROOT, "output", "n6_building")
LOG_DIR = os.path.join(ROOT, "logs")
TARGET = os.path.join(OUT_DIR, "Bergama_N6_building_%s.pln" % VERSION)
BOARD_JSON = os.path.join(ROOT, "cached", "n6_building", "n6_board_data.json")
BASES = [os.path.join(ROOT, "Project Files", "archicad", "Bergama_empty_2026-11-30_1542.pln"),
         r"C:\Program Files\Graphisoft\Archicad 30\Defaults\Archicad\Aras.tpl"]
# public floor 46.744 vs lab floor 49.502 (model thread 8 Dec, layers102 ground) = 2.758 m lower on the site. First v35
# run (10 Dec): drawn that much lower, the public wing roof (+3..+4 over its floor) sits at the floor plan cut height of
# the file, so its plan showed the roof instead of the rooms. Default now: both buildings on floor 0.00 (drawings
# right); --site-levels draws the public building 2.758 m lower for the site link.
PUB_DZ = -2.758 if "--site-levels" in sys.argv else 0.0
X_SPLIT = 150.0           # elements east of this belong to the public building
SITE_ROT = 310.090        # hotlink rotation of the N6 file in the site model (model thread, 8 Dec)
FLOOR_H = 4.0             # storey height (Aras 10 Dec "story heights should be the same")
SLAB_T = 0.30
T = 7.5                   # roof module (design)
RISE = 1.0                # every plane rises this much over one module: +3.00 -> +4.00 (Aras: normal rooms to 4 m)
Z_LO, Z_HI = 3.0, 4.0     # roof underside at the low / high edge of a module
HALL_UP = 2.0             # atrium + conference hall: the same fold this much higher (+5.00 / +6.00)
PLATE_T = 0.20            # timber roof plate (design)
BEAM_D, BEAM_W = 0.40, 0.20       # glulam beams on tooth / fold lines (supports <= 8 m apart)
HALL_BEAM_D, HALL_BEAM_W = 1.10, 0.24   # 15 m clear over the conference hall: L/14
RAFT_D, RAFT_W, RAFT_S = 0.40, 0.12, 1.5   # rafters 7.5 m span: L/19
POST_D = 0.25             # round timber posts (hub WOOD_POST 0.25)
POST_LEAN = 10.0          # public terrace V posts lean this many degrees (hub v2: 10)
MAXRUN = 8.0              # longest beam run without a support before a post is added
WALL_INT = 0.15
GLASS_T = 0.12
CEIL_H = 2.7              # ceiling of small rooms
OV = 0.6                  # eave overhang
LAP = 0.10                # neighbouring roof plates lap this far over each tooth / fold line. First v35 run: plates that
                          # only met on the line left a thin strip of every crossing wall untrimmed (33 walls 0.30 m too high)
TERR = 3.0                # covered terrace depth (public south face) and entrance canopy
VER = 2.4                 # lab veranda depth (teaching south face)
EXT_COMP = u"Bergama wall - large / public (RC frame, AAC, EPS)"  # v9 (Aras 12:54 UTC "proper composites ... used in
# turkey"): AcBuild's own composite (COMP["wall_large"], ALL ASSUMED common Turkish practice, no source), made in the
# file by make_ext_comp(); skins outside -> in: plaster 0.03 / EPS 0.06 / CORE AAC block 0.25 / plaster 0.02 = 0.36
EXT_SKINS = [("Finish", "plaster", 0.03), ("Other", "eps", 0.06), ("Core", "aac", 0.25), ("Finish", "plaster", 0.02)]
EXT_MATS = {"plaster": (u"Bergama cement plaster", "Plaster", "Stucco - White Rough", 100),
            "eps": (u"Bergama EPS insulation", "Rigid Insulation", "Insulation - Solid Brown", 200),
            "aac": (u"Bergama aerated concrete block", "Lightweight Concrete", "Concrete - 02", 600)}  # AcBuild MAT/CUT_FILL/REAL_SURF/MAT_PRIO
EXT_COMP_GUID = "CD3E1302-B01F-4E8C-BC30-BC39C990D268"  # v7 fallback only: template "215 Block Insulated Cavity Plastered"
EXT_IN, EXT_OUT = 0.27, 0.09    # reference line = core outside face ON the outline: core + plaster inside (0.27),
                                # EPS + plaster outside (0.09); body LEFT of beg->end (laptop test 7 Dec)


LOG = []


def log(s):
    LOG.append(s)
    print(s)


# ------------------------------------------------------------------ Archicad over its JSON port (Tapir)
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


def _tint(h, f=0.5):
    return dict((k, round((int(h[i:i + 2], 16) / 255.0) * (1 - f) + f, 4)) for k, i in (("red", 0), ("green", 2), ("blue", 4)))


def zone_categories(ac):
    """v9: make the ZCAT zone categories (by name) and give each zone of Z its category; returns how many got one"""
    ac.t("CreateZoneCategories", {"overwriteExisting": True, "zoneCategoryDataArray": [
        {"name": n, "categoryCode": "N6-%d" % (i + 1), "color": _tint(h, 0.0)} for i, (n, h, _m) in enumerate(ZCAT)]})
    have = {}
    for ty in ("ZoneCategory", "ZoneCategories"):
        try:
            have = dict((a.get("name"), a.get("attributeId") or {"guid": a.get("guid")}) for a in
                        (ac.t("GetAttributesByType", {"attributeType": ty}).get("attributes") or []))
            break
        except Exception:
            continue
    return have


def _find(o, test):
    """first value in a nested Tapir reply that passes test"""
    if test(o):
        return o
    for v in (o.values() if isinstance(o, dict) else o if isinstance(o, list) else []):
        r = _find(v, test)
        if r is not None:
            return r
    return None


def invert_pens(ac):
    """v9 (Aras 13:22 UTC "fix the pen colours to be visible in the black like invert the colours of the white
    defaults"): the model pen table gets each pen's lightness flipped (HLS L -> 1 - L, hue + saturation kept), as done
    by hand on the laptop 13:2x UTC; layout pens untouched; skipped when pen 1 is already light (file inverted)"""
    try:
        try:
            name = (_find(ac.t("GetCurrentPenTable"), lambda o: isinstance(o, dict) and isinstance(o.get("name"), str))
                    or {}).get("name") or "current"
        except Exception:
            name = "current"
        pens = _find(ac.t("GetPens"), lambda o: isinstance(o, list) and o and isinstance(o[0], dict) and "color" in o[0]) or []
        if not pens:
            log("FLAG pens not inverted: GetPens returned no pens")
            return
        p1 = [p for p in pens if p.get("index") == 1]
        if p1 and colorsys.rgb_to_hls(*(p1[0]["color"][c] for c in ("red", "green", "blue")))[1] > 0.5:
            log("pens: pen 1 already light in '%s': left as is" % name)
            return
        new, dark = [], 0
        for p in pens:
            h, l, s_ = colorsys.rgb_to_hls(*(p["color"][c] for c in ("red", "green", "blue")))
            dark += l < 0.5
            r_, g_, b_ = colorsys.hls_to_rgb(h, 1.0 - l, s_)
            new.append({"index": p["index"], "color": {"red": round(r_, 4), "green": round(g_, 4), "blue": round(b_, 4)}})
        ac.t("ModifyPens", {"pens": new, "target": "model"})
        log("pens inverted for the black plan background: '%s' %d pens (%d were dark)" % (name, len(new), dark))
    except Exception as ex:
        log("FLAG pens not inverted: %s" % ex)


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



# ====================================================================== v35 data
# zone categories (name, colour, -): one clearly different light hue per function group (Aras 7 Dec 13:09 UTC)
ZCAT = [("N6 Public + exhibition", "F6C85F", ()), ("N6 Conference", "C39BD3", ()), ("N6 Teaching", "9BD08A", ()),
        ("N6 Research", "7FB8E0", ()), ("N6 Offices + admin", "F4A3A3", ()), ("N6 Staff", "8FD3C8", ()),
        ("N6 Services", "BDBDBD", ()), ("N6 Circulation", "FFFFFF", ())]
CATN = {"pub": 0, "conf": 1, "teach": 2, "res": 3, "off": 4, "staff": 5, "serv": 6, "circ": 7}
# net m2 per program code: research/research_center_program_2026-12-04/N6_room_program_FINAL_v5_2026-12-04.md lines 8-80
# (group 8 greenhouse is not in this building; 6.5-6.10 without 6.9 = one administration office + the waiting strip;
# 5.5 = two WC blocks of 20 m2 "shared with nearby seminar rooms": one in the research core, the other joined with
# the teaching block 4.7 at the entrance hall = row "4.7/5.5" 40 m2)
PROG = {"1.1": 330, "1.2": 10, "1.3": 75, "1.4": 80, "1.5": 60, "1.6": 15, "1.7": 10, "1.8": 30, "1.9": 10, "1.10": 65,
        "2.1": 550, "3.1": 180, "3.2": 60, "3.3": 15, "3.4": 30, "3.5": 25, "3.6": 10,
        "4.1": 170, "4.2": 75, "4.3": 45, "4.4": 15, "4.5": 75, "4.6": 140, "4.7/5.5": 40,
        "5.1": 190, "5.2": 190, "5.3": 20, "5.4": 20, "5.5": 20,
        "6.1": 20, "6.2": 65, "6.3": 60, "6.4": 15, "6.5-6.10": 60, "6.9": 15, "6.11": 45, "6.12": 15, "6.13": 30,
        "7.1": 45, "7.2": 30, "7.3": 10, "7.4": 20, "7.5": 30, "9.1": 10, "9.2": 10, "9.3": 25, "9.4": 10}
ROOMS = []


def R(key, name, x0, y0, x1, y1, code="", cat="circ", kind="", doors=(), open_to=(), grp="", glass="", win="std",
      wt=WALL_INT, free=False):
    """one room: rectangle on wall centre lines. doors = [(side N/S/E/W, position along that side or None = middle,
    width)], declared once per door; open_to = keys of rooms it has no wall to; grp = one open space; glass = sides
    that are glass facade; win = std / big / high / none; free = not held to the proportion rule"""
    x0, x1 = min(x0, x1), max(x0, x1)
    y0, y1 = min(y0, y1), max(y0, y1)
    ROOMS.append({"key": key, "name": name, "x0": x0, "y0": y0, "x1": x1, "y1": y1, "code": code, "cat": cat,
                  "kind": kind, "doors": list(doors), "open": tuple(open_to), "grp": grp, "glass": glass, "win": win,
                  "wt": wt, "free": free, "pub": x0 > X_SPLIT})


def col(x0, x1, top, items, d=None, **common):
    """rooms one after another going DOWN (-y) from top: items = (y of the room's far edge, key, name, options)"""
    y = top
    for yb, key, name, kw in items:
        k = dict(common)
        k.update(kw)
        if d and "doors" not in k:
            k["doors"] = [(d, None, 0.9)]
        R(key, name, x0, yb, x1, y, **k)
        y = yb


def row(y0, y1, start, items, d=None, **common):
    """rooms one after another along x from start: items = (x of the room's far edge, key, name, options)"""
    x = start
    for xe, key, name, kw in items:
        k = dict(common)
        k.update(kw)
        if d and "doors" not in k:
            k["doors"] = [(d, None, 0.9)]
        R(key, name, x, y0, xe, y1, **k)
        x = xe


def layout():
    # ---------------------------------------------------------------- LAB, research wing x -10.8..10.8, y 19.5..-40.5
    # west band (6.0): four labs on the facade, then the office end: open office, meeting room, staff lounge
    col(-10.8, -4.8, 19.5, [
        (10.8, "lab1", "Soil lab", {"code": "5.1", "kind": "lab", "doors": [("E", None, 1.0)]}),
        (2.1, "lab2", "Water + fertigation lab", {"code": "5.1", "kind": "lab", "doors": [("E", None, 1.0)]}),
        (-6.6, "lab3", "Plant tissue lab", {"code": "5.1", "kind": "lab", "doors": [("E", None, 1.0)]}),
        (-15.3, "lab4", "Seed lab", {"code": "5.1", "kind": "lab", "doors": [("E", None, 1.0)]}),
        (-27.5, "roff", "Research office", {"code": "6.2", "cat": "off", "kind": "office", "open_to": ("cW",), "doors": [],
                                             "free": True}),
        (-31.75, "meetA", "Meeting room", {"code": "6.11", "cat": "off", "kind": "table"}),
        (-40.5, "lounge", "Staff lounge", {"code": "7.1", "cat": "staff", "kind": "lounge", "win": "big",
                                           "doors": [("E", -34.5, 1.0)]})], d="E", cat="res")
    R("cW", "Corridor", -4.8, -40.5, -2.7, 19.5, doors=[("N", None, 1.0), ("S", None, 1.0)])
    # core band (5.4, lit by the north-light strips): lab support, WCs side by side, staff rooms, second meeting room
    col(-2.7, 2.7, 19.5, [
        (12.7, "dry", "Drying + grinding", {"code": "5.2", "kind": "lab"}),
        (4.5, "instr", "Instrument room", {"code": "5.2", "kind": "lab", "doors": [("W", None, 0.9), ("E", None, 0.9)]}),
        (2.4, "pass1", "Corridor", {"cat": "circ", "open_to": ("cW", "cE"), "doors": []}),
        (-1.4, "bal", "Balance room", {"code": "5.2", "kind": "lab"}),
        (-7.25, "wash", "Wash-up", {"code": "5.2", "kind": "lab"}),
        (-13.1, "chem", "Chemical store", {"code": "5.2", "kind": "store", "doors": [("E", None, 0.9)]})],
        d="W", cat="res", win="none")
    R("waste", "Waste store", -2.7, -17.15, 0.0, -13.1, code="9.2", cat="serv", kind="store", doors=[("W", None, 0.9)], win="none")
    R("server", "Server room", 0.0, -17.15, 2.7, -13.1, code="9.1", cat="serv", kind="store", doors=[("E", None, 0.9)], win="none")
    R("wcW1", "WC women", -2.7, -21.2, 0.0, -17.15, code="5.5", cat="serv", kind="wc", doors=[("W", None, 0.9)], win="none")
    R("wcM1", "WC men", 0.0, -21.2, 2.7, -17.15, code="5.5", cat="serv", kind="wc", doors=[("E", None, 0.9)], win="none")
    col(-2.7, 2.7, -21.2, [
        (-23.3, "pass2", "Corridor", {"cat": "circ", "open_to": ("cW", "cE"), "doors": []}),
        (-26.3, "arch", "Archive", {"code": "6.12", "cat": "off", "kind": "store", "doors": [("E", None, 0.9)]}),
        (-32.15, "recr", "Recreation room", {"code": "7.2", "cat": "staff", "kind": "lounge"})], d="W", win="none")
    # Aras 8 Dec 17:27 UTC: kitchen next to the recreation room, its only door into it
    R("kit", "Staff kitchen", -2.7, -36.2, 0.0, -32.15, code="7.3", cat="staff", kind="kitchen", doors=[("N", None, 0.9)], win="none")
    R("cln1", "Cleaning store", 0.0, -36.2, 2.7, -32.15, code="9.3", cat="serv", kind="store", doors=[("E", None, 0.9)], win="none")
    R("meetB", "Meeting room", -2.7, -40.5, 2.7, -36.2, code="6.11", cat="off", kind="table", doors=[("E", None, 0.9)])
    R("cE", "Corridor", 2.7, -40.5, 4.8, 19.5, doors=[("N", None, 1.0), ("S", None, 1.0)])
    # east band (6.0): sample receiving by the entrance hall, the two stores flanking the controlled link (Aras 8 Dec
    # 17:28 UTC: keep), plant room next to the stores, growth chambers + seed suite, then the offices
    col(4.8, 10.8, 19.5, [
        (14.05, "samp", "Sample receiving", {"code": "5.2", "kind": "lab", "doors": [("W", None, 0.9), ("N", None, 1.0)]}),
        (10.5, "stoA", "Store", {"cat": "serv", "kind": "store", "win": "none"}),
        (7.5, "link", "Controlled link", {"cat": "circ", "open_to": ("cE",), "doors": [("E", None, 1.8)]}),
        (4.5, "stoB", "Store", {"cat": "serv", "kind": "store", "win": "none"}),
        (1.1, "plant", "Plant room", {"cat": "serv", "kind": "store", "doors": [("W", None, 0.9), ("E", None, 1.0)], "win": "high"}),
        (-2.8, "grow", "Growth chambers", {"code": "5.3", "kind": "store", "win": "high"}),
        (-6.7, "seed", "Seed suite", {"code": "5.4", "kind": "store", "win": "high"}),
        (-16.9, "visit", "Visiting + graduate desks", {"code": "6.3", "cat": "off", "kind": "office"}),
        (-25.4, "admin", "Administration office", {"code": "6.5-6.10", "cat": "off", "kind": "office"})],
        d="W", cat="res")
    # director + two lead researchers on the facade behind an open waiting strip with the secretary's desk
    R("wait", "Secretary + waiting", 4.8, -35.2, 6.75, -25.4, code="6.5-6.10", cat="off", kind="strip", open_to=("cE",), free=True)
    col(6.75, 10.8, -25.4, [
        (-28.25, "lead1", "Lead researcher", {"code": "6.1"}),
        (-31.1, "lead2", "Lead researcher", {"code": "6.1"}),
        (-35.2, "dir", "Director", {"code": "6.4"})], d="W", cat="off", kind="single")
    R("osrv", "Office service", 4.8, -40.5, 10.8, -35.2, code="6.13", cat="off", kind="store", doors=[("W", None, 0.9)])
    # ---------------------------------------------------------------- LAB, entrance hall + teaching wing (15 m deep)
    R("hall", "Entrance hall", 10.8, 4.5, 18.6, 19.5, open_to=("tcor",), win="big",
      doors=[("N", 13.6, 1.8), ("N", 15.8, 1.8), ("S", 13.6, 1.8), ("S", 15.8, 1.8)])
    row(12.0, 19.5, 18.6, [   # classrooms on the north-east face (Aras 8 Dec)
        (31.1, "clsA", "Classroom", {"code": "4.1", "kind": "class", "doors": [("S", 20.0, 1.0), ("S", 30.0, 1.0)]}),
        (43.6, "clsB", "Classroom", {"code": "4.1", "kind": "class", "doors": [("S", 32.5, 1.0), ("S", 42.5, 1.0)]}),
        (49.5, "sem1", "Seminar room", {"code": "4.2", "kind": "table"}),
        (60.9, "lib", "Library", {"code": "4.5", "kind": "lib", "doors": [("S", 51.0, 1.0)]})], d="S", cat="teach", win="big")
    R("tcor", "Corridor", 18.6, 9.6, 60.9, 12.0)
    row(4.5, 9.6, 18.6, [     # WCs side by side at the hall (they also serve the research wing), staff rooms by the workshop
        (22.95, "wcW2", "WC women", {"code": "4.7/5.5", "cat": "serv", "kind": "wc", "win": "high"}),
        (27.3, "wcM2", "WC men", {"code": "4.7/5.5", "cat": "serv", "kind": "wc", "win": "high"}),
        (28.8, "cln2", "Cleaning store", {"code": "9.3", "cat": "serv", "kind": "store", "win": "none"}),
        (36.85, "sem2", "Seminar room", {"code": "4.2", "kind": "table"}),
        (46.45, "tlab", "Teaching lab", {"code": "4.3", "kind": "lab", "doors": [("N", 38.5, 1.0), ("E", None, 0.9)]}),
        (49.75, "prep", "Prep room", {"code": "4.4", "kind": "store"}),
        (54.1, "jan", "Janitor room", {"code": "7.4", "cat": "staff", "kind": "change"}),
        (57.4, "chW", "Changing room women", {"code": "7.5", "cat": "staff", "kind": "change", "win": "high"}),
        (60.9, "chM", "Changing room men", {"code": "7.5", "cat": "staff", "kind": "change", "win": "high"})],
        d="N", cat="teach")
    R("wshop", "Farmer workshop", 60.9, 4.5, LAB_XE, 19.5, code="4.6", cat="teach", kind="workshop", win="big",
      doors=[("W", 10.8, 1.8), ("E", 8.0, 1.8)])
    # ---------------------------------------------------------------- PUBLIC wing x 257.5..310, y 1.5..19.5
    # north service band (6.6) from the atrium westward; cafe kitchen opens only into the cafe (Aras 7 Dec 13:20 UTC)
    R("pkit", "Cafe kitchen", 300.25, 12.9, 310.0, 19.5, code="1.5", cat="pub", kind="kitchen", win="high",
      doors=[("S", 306.5, 1.0), ("N", 302.0, 1.0)])
    R("play", "Play corner", 295.3, 12.9, 300.25, 19.5, code="1.8", cat="pub", kind="play", grp="phall")
    row(15.6, 19.5, 295.3, [
        (293.32, "cln3", "Cleaning store", {"code": "9.3", "cat": "serv", "kind": "store", "win": "none"}),
        (290.36, "baby", "Baby room", {"code": "1.7", "kind": "rest"}),
        (285.99, "mesc", "Prayer room", {"code": "1.6", "kind": "pray"}),
        (283.03, "aid", "First aid", {"code": "1.9", "kind": "single"}),
        (278.66, "guide", "Guides' office", {"code": "6.9", "cat": "off", "kind": "single"})], d="S", cat="pub")
    R("exC", "Exhibition", 278.66, 12.9, 295.3, 15.6, code="2.1", cat="pub", kind="strip", grp="phall", free=True)
    R("wcW3", "WC women", 272.91, 12.9, 278.66, 19.5, code="1.10", cat="serv", kind="wc", win="high", doors=[("S", None, 0.9)])
    R("wcM3", "WC men", 267.96, 12.9, 272.91, 19.5, code="1.10", cat="serv", kind="wc", win="high", doors=[("S", None, 0.9)])
    R("exB", "Exhibition", 257.5, 12.9, 267.96, 19.5, code="2.1", cat="pub", kind="exh", grp="phall", win="big")
    # south open hall (11.4) behind the glass facade to the covered terrace: exhibition, lounge, cafe (no walls)
    R("exA", "Exhibition", 257.5, 1.5, 296.2, 12.9, code="2.1", cat="pub", kind="exh", grp="phall", glass="S", win="big",
      free=True)
    R("vlng", "Visitors' lounge", 296.2, 1.5, 302.9, 12.9, code="1.3", cat="pub", kind="lounge", grp="phall", glass="S",
      doors=[("S", 299.5, 1.8)])
    R("cafe", "Cafe", 302.9, 1.5, 310.0, 12.9, code="1.4", cat="pub", kind="cafe", grp="phall", glass="S",
      open_to=("atr", "lobW"), doors=[("S", 306.5, 1.8)])
    # ---------------------------------------------------------------- PUBLIC hall box x 310..332.5, y -11.7..19.5
    R("atr", "Atrium", 310.0, 7.5, 332.5, 19.5, code="1.1", cat="pub", kind="atrium", glass="NE", free=True,
      open_to=("lobW", "lobE"), doors=[("N", 319.6, 1.8), ("N", 322.9, 1.8), ("E", 13.5, 1.8)])
    R("lobW", "Conference foyer", 310.0, 3.3, 317.5, 7.5, code="1.1", cat="pub", kind="strip", free=True)
    R("proj", "Control room", 317.5, 3.3, 325.0, 7.5, code="3.4", cat="conf", kind="office", doors=[("W", None, 0.9)], win="none")
    R("lobE", "Conference foyer", 325.0, 3.3, 332.5, 7.5, code="1.1", cat="pub", kind="strip", free=True, win="big")
    R("seat", "Conference hall", 313.0, -7.76, 329.5, 3.3, code="3.1", cat="conf", kind="hall", wt=0.25, open_to=("stage",),
      doors=[("N", 315.25, 1.8), ("N", 327.25, 1.8)], win="none")
    R("stage", "Stage", 313.0, -11.7, 329.5, -7.76, code="3.2", cat="conf", kind="", wt=0.25, win="none", free=True)
    col(310.0, 313.0, 3.3, [
        (-0.95, "cloak", "Cloakroom", {"code": "1.2", "cat": "pub", "kind": "store", "doors": [("N", None, 0.9)]}),
        (-6.8, "chst", "Chair store", {"code": "3.3", "kind": "store", "win": "none"}),
        (-11.7, "drA", "Dressing room", {"code": "3.5", "kind": "single", "doors": [("E", -9.7, 0.9)], "win": "high"})],
        d="E", cat="conf")
    col(329.5, 332.5, 3.3, [
        (-0.7, "secu", "Security", {"code": "9.4", "cat": "serv", "kind": "single", "doors": [("N", None, 0.9)]}),
        (-2.8, "exit", "Exit", {"cat": "circ", "doors": [("W", None, 1.0), ("E", None, 1.0)], "win": "none"}),
        (-6.8, "mkup", "Make-up room", {"code": "3.6", "kind": "single"}),
        (-11.7, "drB", "Dressing room", {"code": "3.5", "kind": "single", "doors": [("W", -9.7, 0.9)], "win": "high"})],
        d="W", cat="conf")


# ====================================================================== geometry from the rooms
SEG = []     # wall runs: ax v (along y at x = c) / h (along x at y = c), a..b, k = (ex / gl / in, thickness, inside)
XW = []      # extra walls not standing on the floor (header over the cafe opening, lab glass strips)
PL = []      # roof plates
BEAMS = []
POSTS = {}
DP = []      # door points (furniture keeps clear)
dz = lambda x: PUB_DZ if x > X_SPLIT else 0.0
P = lambda x, y: {"x": round(x, 4), "y": round(y, 4)}


def room_at(x, y):
    for r in ROOMS:
        if r["x0"] < x < r["x1"] and r["y0"] < y < r["y1"]:
            return r
    return None


def is_open(a, b):
    return a["key"] in b["open"] or b["key"] in a["open"] or bool(a["grp"] and a["grp"] == b["grp"])


def gen_walls():
    e = 0.01
    for ax in ("v", "h"):
        lo_k, hi_k, a_k, b_k = ("x0", "x1", "y0", "y1") if ax == "v" else ("y0", "y1", "x0", "x1")
        for c in sorted(set(round(r[k], 3) for r in ROOMS for k in (lo_k, hi_k))):
            bp = sorted(set(round(r[k], 3) for r in ROOMS if r[lo_k] - 1e-6 <= c <= r[hi_k] + 1e-6 for k in (a_k, b_k)))
            run = None
            for a, b in zip(bp, bp[1:]):
                m = (a + b) / 2.0
                lo = room_at(c - e, m) if ax == "v" else room_at(m, c - e)
                hi = room_at(c + e, m) if ax == "v" else room_at(m, c + e)
                k = None
                if lo is not None and hi is not None:
                    if lo is not hi and not is_open(lo, hi):
                        k = ("in", max(lo["wt"], hi["wt"]), 0)
                elif lo is not None or hi is not None:
                    r = lo or hi
                    sd = ("E" if lo else "W") if ax == "v" else ("N" if lo else "S")
                    k = ("gl", GLASS_T, -1 if lo else 1) if sd in r["glass"] else ("ex", 0.36, -1 if lo else 1)
                if k is None:
                    run = None
                elif run is not None and run["k"] == k and abs(run["b"] - a) < 1e-6:
                    run["b"] = b
                else:
                    run = {"ax": ax, "c": c, "a": a, "b": b, "k": k, "ops": [], "pub": (c if ax == "v" else a) > X_SPLIT}
                    SEG.append(run)


def seg_on(ax, c, p, half=0.0):
    for s in SEG:
        if s["ax"] == ax and abs(s["c"] - c) < 1e-6 and s["a"] + half - 1e-6 <= p <= s["b"] - half + 1e-6:
            return s
    return None


def side_line(r, sd):
    """(axis, line coordinate, low end, high end) of one side of a room"""
    if sd in "EW":
        return "v", (r["x1"] if sd == "E" else r["x0"]), r["y0"], r["y1"]
    return "h", (r["y1"] if sd == "N" else r["y0"]), r["x0"], r["x1"]


def gen_openings():
    nd = nw = 0
    for r in ROOMS:
        for sd, pos, w in r["doors"]:
            ax, c, lo, hi = side_line(r, sd)
            p = (lo + hi) / 2.0 if pos is None else pos
            s = seg_on(ax, c, p, w / 2.0 + 0.08)
            if s is None:
                log("FLAG door %.2f m of %s (%s side at %.2f) finds no wall run that takes it: left out" % (w, r["name"], sd, p))
                continue
            s["ops"].append(("door", p, w, 2.1, 0.0))
            DP.append((c, p) if ax == "v" else (p, c))
            nd += 1
    WIN = {"std": (1.5, 1.5, 0.9, 0.9), "big": (2.4, 1.9, 0.5, 0.6), "high": (1.2, 0.5, 1.9, 1.2)}   # w, h, sill, gap
    for s in SEG:
        if s["k"][0] != "ex":
            continue
        for r in ROOMS:
            if r["win"] == "none":
                continue
            for sd in "NSEW":
                ax, c, lo, hi = side_line(r, sd)
                if ax != s["ax"] or abs(c - s["c"]) > 1e-6:
                    continue
                w, h, sill, gap = WIN[r["win"]]
                u0, u1 = max(s["a"], lo) + 0.6, min(s["b"], hi) - 0.6
                n = int((u1 - u0 + gap) / (w + gap))
                if n < 1:
                    continue
                p = u0 + (u1 - u0 - (n * w + (n - 1) * gap)) / 2.0 + w / 2.0
                for _i in range(n):
                    if not any(o[0] == "door" and abs(o[1] - p) < (o[2] + w) / 2.0 + 0.3 for o in s["ops"]):
                        s["ops"].append(("window", p, w, h, sill))
                        nw += 1
                    p += w + gap
    return nd, nw


def clear_rects():
    """inside faces of each room (zone outline): 0.27 inside an outer wall line, half an inner wall, 0.06 at glass"""
    for r in ROOMS:
        ins = {}
        for sd in "NSEW":
            ax, c, lo, hi = side_line(r, sd)
            s = seg_on(ax, c, (lo + hi) / 2.0)
            ins[sd] = 0.0 if s is None else 0.27 if s["k"][0] == "ex" else s["k"][1] / 2.0
        r["cx0"], r["cx1"] = r["x0"] + ins["W"], r["x1"] - ins["E"]
        r["cy0"], r["cy1"] = r["y0"] + ins["S"], r["y1"] - ins["N"]
        r["area"] = (r["cx1"] - r["cx0"]) * (r["cy1"] - r["cy0"])
        lw = sorted((r["cx1"] - r["cx0"], r["cy1"] - r["cy0"]))
        r["minside"], r["ratio"] = lw[0], lw[1] / lw[0]
        r["ceil"] = r["cat"] != "circ" and r["kind"] not in ("strip", "atrium", "hall", "exh", "") and (lw[0] < 3.6 or r["area"] < 16.0)


# ---------------------------------------------------------------------- roof: plates, beams, posts
def plate(x0, y0, x1, y1, ax, c0, z0, c1, z1, tag):
    PL.append({"x0": x0, "y0": y0, "x1": x1, "y1": y1, "ax": ax, "c0": c0, "z0": z0, "c1": c1, "z1": z1, "tag": tag})


def zpl(p, x, y):
    c = x if p["ax"] == "x" else y
    return p["z0"] + (p["z1"] - p["z0"]) * (c - p["c0"]) / (p["c1"] - p["c0"])


def under(x, y):
    """roof plate underside over a point (floor = 0), the highest where two plates lap; None outside the roofs"""
    zs = [zpl(p, x, y) for p in PL if p["x0"] - 1e-6 <= x <= p["x1"] + 1e-6 and p["y0"] - 1e-6 <= y <= p["y1"] + 1e-6]
    return max(zs) if zs else None


def under_lo(x, y):
    """the lowest plate underside over a point (where two plates lap the lower one cuts a trimmed wall)"""
    zs = [zpl(p, x, y) for p in PL if p["x0"] - 1e-6 <= x <= p["x1"] + 1e-6 and p["y0"] - 1e-6 <= y <= p["y1"] + 1e-6]
    return min(zs) if zs else None


def beam(ax, c, a, b, top, d=BEAM_D, w=BEAM_W, cap=True, posts=(), maxrun=MAXRUN, vpair=None, tag=""):
    """level glulam beam: ax x = runs along x at y = c (y = along y at x = c); top = roof underside on its line;
    cap = walls on its line end under it; posts = explicit post positions; vpair = V of leaning posts at that position"""
    BEAMS.append({"ax": ax, "c": c, "a": a, "b": b, "top": top, "d": d, "w": w, "cap": cap, "posts": tuple(posts),
                  "maxrun": maxrun, "vpair": vpair, "tag": tag})


LAB_Y = [19.5 - T * k for k in range(9)]            # tooth lines 19.5 .. -40.5
LAB_XE = 70.75                                       # east end of the teaching wing
WING_X = [257.5 + T * i for i in range(8)]           # public wing fold lines 257.5 (valley) .. 310 (ridge)
HALL_X = [310.0, 317.5, 325.0, 332.5]                # hall box fold lines: ridge, valley, ridge, valley
HALL_Y0, HALL_Y1 = -11.7, 19.5


def roofs():
    # LAB: saw-tooth, every plane falls to -y from +4.00 on its tooth line to +3.00 on the next
    for k in range(8):
        yh, yl = LAB_Y[k], LAB_Y[k + 1]
        if k < 2:
            plate(-10.8 - OV, yl - LAP, LAB_XE + OV, yh + (OV if k == 0 else LAP), "y", yl, Z_LO, yh, Z_HI, "lab tooth %d" % (k + 1))
        else:
            plate(-10.8 - OV, yl - (OV if k == 7 else LAP), 10.8 + OV, yh + LAP, "y", yl, Z_LO, yh, Z_HI, "lab tooth %d" % (k + 1))
    yv = LAB_Y[2] - VER
    plate(10.8 + OV, yv - 0.3, LAB_XE + OV, LAB_Y[2] + LAP, "y", LAB_Y[2], Z_LO, LAB_Y[1], Z_HI, "lab veranda (tooth 2 goes on)")
    for k, y in enumerate(LAB_Y):
        xe = LAB_XE if k < 2 else 10.8
        if k < 8:
            beam("x", y, -10.8, xe, Z_HI, tag="lab tooth line %d high beam" % (k + 1))
        if k > 0:
            xe2 = LAB_XE if k == 1 else 10.8
            beam("x", y, -10.8, xe2, Z_LO, tag="lab tooth line %d low beam" % (k + 1))
            if k < 8:   # north light: glass strip between the low roof and the high beam
                XW.append({"ax": "h", "c": y, "a": -10.8, "b": xe2, "k": ("gl", 0.08, 0), "z0": Z_LO + PLATE_T,
                           "top": Z_HI - BEAM_D, "trim": [], "fixed": True, "pub": False, "ops": [], "tag": "north-light strip"})
    zv = Z_LO - VER * RISE / T
    beam("x", yv, 10.8, LAB_XE, zv, d=0.30, maxrun=4.5, posts=(LAB_XE - 0.15,), tag="lab veranda edge beam")
    # PUBLIC wing: folded chain, fold lines across the wing; valley +3.00, ridge +4.00; terrace under the same planes
    for i in range(7):
        xa, xb = WING_X[i], WING_X[i + 1]
        za, zb = (Z_LO, Z_HI) if i % 2 == 0 else (Z_HI, Z_LO)
        plate(xa - (OV if i == 0 else LAP), 1.5 - TERR - 0.3, xb - (0.15 if i == 6 else -LAP), 19.5 + OV, "x", xa, za, xb, zb,
              "public fold %d" % (i + 1))
        beam("y", xa, 1.5 - TERR, 19.5, za, posts=(1.5, 12.9), vpair=0.0, tag="public fold line %d beam" % (i + 1))
    beam("y", 310.0, 1.5, 12.9, Z_HI, cap=False, tag="public fold line 8 beam (cafe opening)")
    XW.append({"ax": "v", "c": 310.0, "a": 3.3, "b": 12.9, "k": ("in", 0.25, 0), "z0": Z_HI, "pub": True, "ops": [],
               "tag": "header wall over the cafe opening"})
    # PUBLIC hall box: the same fold HALL_UP higher (atrium + conference hall); north canopy = 3 m cantilever
    for i in range(3):
        xa, xb = HALL_X[i], HALL_X[i + 1]
        za, zb = (Z_HI, Z_LO) if i % 2 == 0 else (Z_LO, Z_HI)
        plate(xa - (0.3 if i == 0 else LAP), HALL_Y0 - OV, xb + (OV if i == 2 else LAP), HALL_Y1 + TERR, "x",
              xa, za + HALL_UP, xb, zb + HALL_UP, "hall fold %d" % (i + 1))
    beam("y", 317.5, HALL_Y0 - OV, HALL_Y1 + TERR, Z_LO + HALL_UP, d=HALL_BEAM_D, w=HALL_BEAM_W, posts=(19.5,), maxrun=16.0,
         tag="hall valley beam")
    beam("y", 325.0, HALL_Y0 - OV, HALL_Y1 + TERR, Z_HI + HALL_UP, d=HALL_BEAM_D, w=HALL_BEAM_W, posts=(19.5,), maxrun=16.0,
         tag="hall ridge beam")
    beam("y", 332.5, HALL_Y0, HALL_Y1 + TERR, Z_LO + HALL_UP, d=0.50, posts=(19.5,), maxrun=4.5, tag="hall east eave beam")


def rafters():
    """(x0, y0, x1, y1, axis of the slope, plate it hangs under, tag) narrow strips between the beams, every RAFT_S"""
    out = []
    def along_y(xa, xb, ya, yb, pl):
        x = xa + RAFT_S / 2.0
        while x < xb - 0.2:
            out.append((x - RAFT_W / 2.0, ya, x + RAFT_W / 2.0, yb, pl))
            x += RAFT_S
    def along_x(ya, yb, xa, xb, pl):
        y = ya + RAFT_S / 2.0
        while y < yb - 0.2:
            out.append((xa, y - RAFT_W / 2.0, xb, y + RAFT_W / 2.0, pl))
            y += RAFT_S
    h = BEAM_W / 2.0
    for k in range(8):
        pl = PL[k]
        if k == 0:
            along_y(-10.8, LAB_XE, LAB_Y[1] + h, LAB_Y[0] - h, pl)
        elif k == 1:
            along_y(-10.8, 10.8, LAB_Y[2] + h, LAB_Y[1] - h, pl)
            along_y(10.8, LAB_XE, LAB_Y[2] - VER + h, LAB_Y[1] - h, pl)     # over the facade wall out to the veranda beam
        else:
            along_y(-10.8, 10.8, LAB_Y[k + 1] + h, LAB_Y[k] - h, pl)
    for i in range(7):
        along_x(1.5 - TERR, 19.5, WING_X[i] + h, WING_X[i + 1] - h, PL[9 + i])
    for i in range(3):
        along_x(HALL_Y0, HALL_Y1 + TERR, HALL_X[i] + HALL_BEAM_W / 2.0, HALL_X[i + 1] - HALL_BEAM_W / 2.0, PL[16 + i])
    return out


def solid_at(x, y):
    """a floor-standing solid wall (not glass) runs through or along this point"""
    for s in SEG:
        if s["k"][0] == "gl":
            continue
        if s["ax"] == "v":
            if abs(x - s["c"]) < 0.1 and s["a"] - 0.05 <= y <= s["b"] + 0.05:
                return True
        elif abs(y - s["c"]) < 0.1 and s["a"] - 0.05 <= x <= s["b"] + 0.05:
            return True
    return False


def add_post(x, y, h, lean=None, tag=""):
    k = (round(x, 2), round(y, 2), lean)
    if k not in POSTS or POSTS[k]["h"] < h:
        POSTS[k] = {"x": x, "y": y, "h": h, "lean": lean, "tag": tag}


def beam_posts():
    """posts where a beam run between two supports (walls or posts) is longer than its limit; log the worst run"""
    for bm in BEAMS:
        pt = (lambda p: (p, bm["c"])) if bm["ax"] == "x" else (lambda p: (bm["c"], p))
        h = bm["top"] - bm["d"]
        n = max(1, int(round((bm["b"] - bm["a"]) / 0.25)))
        sup = [bm["a"] + (bm["b"] - bm["a"]) * i / n for i in range(n + 1)]
        sup = [p for p in sup if solid_at(*pt(p))]
        for p in bm["posts"]:
            if not solid_at(*pt(p)):
                add_post(pt(p)[0], pt(p)[1], h, tag=bm["tag"])
            sup.append(p)
        if bm["vpair"] is not None:
            for sg in (1.0, -1.0):
                add_post(pt(bm["vpair"])[0], pt(bm["vpair"])[1], h, lean=sg, tag=bm["tag"] + " V post")
            sup.append(bm["vpair"])
        sup.sort()
        worst = 0.0
        for u, v in zip(sup, sup[1:]):
            g = v - u
            if g > bm["maxrun"] + 1e-6:
                m = int(math.ceil(g / bm["maxrun"])) - 1
                for j in range(m):
                    p = u + g * (j + 1) / (m + 1)
                    add_post(pt(p)[0], pt(p)[1], h, tag=bm["tag"])
                g = g / (m + 1)
            worst = max(worst, g)
        bm["run"] = worst
        if not sup:
            log("FLAG %s: no support found under it" % bm["tag"])
        elif worst / bm["d"] > 20.0:
            log("FLAG %s: run %.1f m on %.2f m depth = L/%.0f (rule L/12-16)" % (bm["tag"], worst, bm["d"], worst / bm["d"]))


def wall_tops():
    """walls on a beam line end under the beam; all others go 0.3 m over the highest roof above them and are trimmed"""
    n_cap = n_trim = 0
    for s in SEG + XW:
        if s.get("fixed"):
            continue
        bax = "y" if s["ax"] == "v" else "x"
        L = s["b"] - s["a"]
        caps = [bm["top"] - bm["d"] for bm in BEAMS if bm["cap"] and bm["ax"] == bax and abs(bm["c"] - s["c"]) < 0.02
                and min(bm["b"], s["b"]) - max(bm["a"], s["a"]) > 0.5 * L]
        if caps and "z0" not in s:
            s["top"], s["trim"], s["exp"], s["exp_lo"] = min(caps), [], min(caps), min(caps)
            n_cap += 1
            continue
        zs, n = [], max(1, int(L / 0.5))
        for i in range(n + 1):
            p = s["a"] + L * i / n
            for o in (-0.2, 0.0, 0.2):
                z = under(s["c"] + o, p) if s["ax"] == "v" else under(p, s["c"] + o)
                if z is not None:
                    zs.append(z)
        if not zs:
            log("FLAG wall run %s at %.2f (%.2f..%.2f) has no roof over it: 3.0 m high, not trimmed" % (s["ax"], s["c"], s["a"], s["b"]))
            s["top"], s["trim"], s["exp"], s["exp_lo"] = 3.0, [], 3.0, 3.0
            continue
        s["top"], s["exp"] = max(zs) + 0.3, max(zs)
        zl = [under_lo(s["c"], s["a"] + L * i / n) if s["ax"] == "v" else under_lo(s["a"] + L * i / n, s["c"]) for i in range(n + 1)]
        s["exp_lo"] = max([z for z in zl if z is not None] or [s["exp"]])
        s["trim"] = []
        for i, p in enumerate(PL):
            lo, hi, c0, c1 = (p["y0"], p["y1"], p["x0"], p["x1"]) if s["ax"] == "v" else (p["x0"], p["x1"], p["y0"], p["y1"])
            if c0 - 0.2 <= s["c"] <= c1 + 0.2 and min(hi, s["b"]) - max(lo, s["a"]) > 0.05:
                s["trim"].append(i)
        n_trim += 1
    return n_cap, n_trim


# ---------------------------------------------------------------------- furniture (hub library parts, front = local -y)
# footprints measured on the laptop 9 Dec (hub rev4 v2): k = corner, c = centred, b = back-centre, s = (0..A, -B..0)
PART_FP = {"Armchair 02": ("k", 0.6, 0.6, 0.8), "Basin": ("b", 0.6, 0.45, 0.14), "Bean Bag": ("k", 0.95, 1.0, 0.8),
           "Bookshelf 02": ("k", 1.2, 0.35, 1.8), "Carpet": ("k", 1.4, 0.6, 0.01), "Chair 02": ("k", 0.4, 0.4, 0.8),
           "Coffee Table 02": ("k", 1.2, 0.7, 0.45), "Cupboard": ("k", 1.2, 0.6, 2.1), "Desk": ("k", 1.2, 0.6, 0.72),
           "Dining Table 01": ("k", 1.8, 0.8, 0.75), "Lockers": ("k", 0.9, 0.3, 2.0), "Office Chair 02": ("k", 0.7, 0.7, 1.0),
           "Ottoman 01": ("c", 0.45, 0.45, 0.3), "Round Table 01": ("c", 1.2, 1.2, 0.75), "Sofa 02": ("s", 1.8, 0.842, 0.8),
           "Urinal": ("b", 0.33, 0.33, 0.59), "WC": ("b", 0.35, 0.64, 0.4), "Flexible Shelf": ("k", 1.24, 0.4, 1.24)}
OBJ = []


def put(name, cx, cy, face, z):
    """object whose footprint centre is (cx, cy) and whose front faces the world direction face (deg); hub v2 put()"""
    conv, A, B, H = PART_FP[name]
    th = math.atan2(math.cos(math.radians(face)), -math.sin(math.radians(face)))
    lc = {"k": (A / 2, B / 2), "c": (0.0, 0.0), "b": (0.0, -B / 2), "s": (A / 2, -B / 2)}[conv]
    ox = cx - (lc[0] * math.cos(th) - lc[1] * math.sin(th))
    oy = cy - (lc[0] * math.sin(th) + lc[1] * math.cos(th))
    return {"libraryPartName": name, "coordinates": {"x": round(ox, 4), "y": round(oy, 4), "z": z},
            "angle": round(th % (2 * math.pi), 5), "dimensions": {"x": A, "y": B, "z": H}}


def furnish(r):
    """furniture by room kind in the room's own frame: u along its long side, v across; nothing within 1.1 m of a
    door or 0.5 m of a post; chairs face their table / the front"""
    m = 0.2
    x0, y0, x1, y1 = r["cx0"] + m, r["cy0"] + m, r["cx1"] - m, r["cy1"] - m
    if x1 - x0 >= y1 - y0:
        L, Wd, f, fu, fv = x1 - x0, y1 - y0, (lambda u, v: (x0 + u, y0 + v)), 0.0, 90.0
    else:
        L, Wd, f, fu, fv = y1 - y0, x1 - x0, (lambda u, v: (x0 + v, y0 + u)), 90.0, 0.0
    n0 = len(OBJ)

    def o(name, u, v, face):
        if not (0.0 <= u <= L and 0.0 <= v <= Wd):
            return
        x, y = f(u, v)
        if any(math.hypot(x - dx, y - dy) < 1.1 for dx, dy in DP):
            return
        if any(math.hypot(x - q["x"], y - q["y"]) < 0.5 for q in POSTS.values()):
            return
        OBJ.append(put(name, x, y, face, dz(x)))

    def desks(chair, du, dv, u0, cap):          # rows of desks, everybody faces -u (the front wall)
        n, u = 0, u0
        while u <= L - 1.0 and n < cap:
            v = 0.8
            while v <= Wd - 0.8 and n < cap:
                o("Desk", u, v, fu + 180.0)
                o(chair, u + 0.6, v, fu + 180.0)
                n += 1
                v += dv
            u += du

    def tables(v0):                              # one line of tables along u with chairs on both sides, facing it
        n = max(1, int((L - 1.4) / 1.8))
        u = (L - n * 1.8) / 2.0 + 0.9
        for _i in range(n):
            o("Dining Table 01", u, v0, fv)
            for du_ in (-0.45, 0.45):
                o("Chair 02", u + du_, v0 + 0.75, fv + 180.0)
                o("Chair 02", u + du_, v0 - 0.75, fv)
            u += 1.8

    def rounds(step, cap=99):
        n, u = 0, 1.6
        while u <= L - 1.5:
            v = 1.6
            while v <= Wd - 1.5 and n < cap:
                o("Round Table 01", u, v, fv)
                o("Chair 02", u + 0.9, v, fu + 180.0)
                o("Chair 02", u - 0.9, v, fu)
                o("Chair 02", u, v + 0.9, fv + 180.0)
                o("Chair 02", u, v - 0.9, fv)
                n += 1
                v += step
            u += step

    def sofas(step):
        u = 1.8
        while u <= L - 1.6:
            v = Wd / 2.0
            o("Sofa 02", u, v + 1.15, fv + 180.0)
            o("Coffee Table 02", u, v, fv)
            o("Armchair 02", u - 0.6, v - 1.1, fv)
            o("Armchair 02", u + 0.6, v - 1.1, fv)
            u += step

    def wall_run(name, step, v, face, u0=0.7, cap=99):
        n, u = 0, u0
        while u <= L - 0.6 and n < cap:
            o(name, u, v, face)
            n += 1
            u += step

    k = r["kind"]
    if k == "class":
        o("Desk", 0.9, Wd / 2.0, fu)
        o("Chair 02", 0.3, Wd / 2.0, fu)
        desks("Chair 02", 1.2, 1.25, 2.6, 45)
    elif k == "office":
        desks("Office Chair 02", 2.2, 1.9, 1.0, 16)
        wall_run("Cupboard", 1.3, Wd - 0.3, fv + 180.0, cap=3)
    elif k == "single":
        o("Desk", L / 2.0, Wd / 2.0, fu + 180.0)
        o("Office Chair 02", L / 2.0 + 0.65, Wd / 2.0, fu + 180.0)
        o("Chair 02", L / 2.0 - 0.6, Wd / 2.0, fu)
        wall_run("Cupboard", 1.3, Wd - 0.3, fv + 180.0, cap=1)
    elif k == "rest":
        o("Armchair 02", L / 2.0 - 0.6, Wd / 2.0, fu)
        o("Armchair 02", L / 2.0 + 0.6, Wd / 2.0, fu + 180.0)
        wall_run("Cupboard", 1.3, Wd - 0.3, fv + 180.0, cap=1)
    elif k == "pray":
        u = 0.9
        while u <= L - 0.5:
            o("Carpet", u, Wd / 2.0, fu)
            u += 0.75
    elif k == "table":
        tables(Wd / 2.0)
    elif k == "lab":                             # two bench lines along the room, storage on one wall
        for v in (Wd * 0.3, Wd * 0.7):
            wall_run("Desk", 1.2, v, fv, u0=1.6)
        wall_run("Cupboard", 1.3, 0.3, fv, cap=4)
    elif k == "workshop":
        for v in (Wd * 0.25, Wd * 0.5, Wd * 0.75):
            wall_run("Desk", 2.4, v, fv, u0=2.5)
        wall_run("Cupboard", 1.3, 0.3, fv, cap=6)
    elif k == "lib":
        u = 1.0
        while u <= L / 2.0:
            wall_run_v = 1.0
            while wall_run_v <= Wd - 1.0:
                o("Bookshelf 02", u, wall_run_v, fu)
                wall_run_v += 1.3
            u += 1.6
        for v in (Wd * 0.3, Wd * 0.7):
            for u in (L * 0.62, L * 0.85):
                o("Dining Table 01", u, v, fv)
                for du_ in (-0.45, 0.45):
                    o("Chair 02", u + du_, v + 0.75, fv + 180.0)
                    o("Chair 02", u + du_, v - 0.75, fv)
    elif k == "cafe":
        rounds(2.9, 15)
    elif k == "lounge":
        sofas(4.2)
    elif k == "play":
        for u, v in ((1.2, 1.2), (L - 1.4, 1.4), (L / 2.0, Wd - 1.4), (1.3, Wd - 1.3)):
            o("Bean Bag", u, v, fv)
        o("Carpet", L / 2.0, Wd / 2.0, fv)
    elif k == "wc":
        wall_run("WC", 0.95, Wd - 0.32, fv + 180.0, u0=0.6)
        wall_run("Basin", 0.85, 0.23, fv, u0=0.6)
    elif k == "store":
        wall_run("Cupboard", 1.3, Wd - 0.3, fv + 180.0)
    elif k == "kitchen":
        wall_run("Cupboard", 1.3, Wd - 0.3, fv + 180.0)
        wall_run("Desk", 2.4, Wd / 2.0, fv, u0=1.5)
    elif k == "change":
        wall_run("Lockers", 0.95, Wd - 0.15, fv + 180.0)
        o("Ottoman 01", L / 2.0, Wd / 2.0, fv)
    elif k == "hall":                            # 150 seats facing the stage (south)
        n, y = 0, y1 - 1.6
        while y >= y0 + 1.2 and n < 150:
            x = x0 + 1.0
            while x <= x1 - 1.0 and n < 150:
                if abs(x - (x0 + x1) / 2.0) > 0.7:
                    o("Chair 02", x - x0, y - y0, 270.0)
                    n += 1
                x += 0.55
            y -= 0.95
    elif k == "exh":                             # display islands with seats
        u = 3.0
        while u <= L - 2.5:
            v = 2.6
            while v <= Wd - 2.2:
                o("Flexible Shelf", u, v, fv)
                o("Ottoman 01", u - 1.2, v + 1.2, fv)
                o("Ottoman 01", u + 1.2, v + 1.2, fv)
                v += 5.5
            u += 6.0
    elif k == "atrium":
        o("Desk", L / 2.0 - 0.6, 1.6, fv + 180.0)
        o("Desk", L / 2.0 + 0.6, 1.6, fv + 180.0)
        o("Office Chair 02", L / 2.0, 0.9, fv)
        for u in (L * 0.2, L * 0.8):
            o("Sofa 02", u, Wd / 2.0 + 1.15, fv + 180.0)
            o("Coffee Table 02", u, Wd / 2.0, fv)
            o("Armchair 02", u - 0.6, Wd / 2.0 - 1.1, fv)
            o("Armchair 02", u + 0.6, Wd / 2.0 - 1.1, fv)
    elif k == "strip" and r["key"] == "wait":
        o("Desk", 1.2, Wd / 2.0, fu + 180.0)
        o("Office Chair 02", 1.85, Wd / 2.0, fu + 180.0)
        wall_run("Chair 02", 0.6, Wd - 0.3, fv + 180.0, u0=4.0, cap=6)
    return len(OBJ) - n0


# ====================================================================== build + send
def build(ac):
    layout()
    gen_walls()
    nd, nw = gen_openings()
    clear_rects()
    roofs()
    beam_posts()
    n_cap, n_trim = wall_tops()
    for r in ROOMS:   # no wells: a room of normal size under the tall hall roof gets the 2.70 m ceiling too
        zc = under((r["cx0"] + r["cx1"]) / 2.0, (r["cy0"] + r["cy1"]) / 2.0)
        if zc is not None and zc > FLOOR_H + 0.3 and r["area"] < 60.0 and r["kind"] not in ("strip", "atrium", "hall") and r["key"] != "stage":
            r["ceil"] = True
    pitch = math.atan(RISE / T)
    log("layout: %d rooms, %d wall runs (%d outer, %d glass, %d inner), %d doors, %d windows" % (
        len(ROOMS), len(SEG), sum(1 for s in SEG if s["k"][0] == "ex"), sum(1 for s in SEG if s["k"][0] == "gl"),
        sum(1 for s in SEG if s["k"][0] == "in"), nd, nw))
    log("roof rule: module %.1f m, rise %.2f m per module = %.2f deg; %d plates, %d beams, %d posts; walls: %d end "
        "under a beam, %d raised + trimmed" % (T, RISE, math.degrees(pitch), len(PL), len(BEAMS), len(POSTS), n_cap, n_trim))
    try:
        ac.t("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 0})
    except Exception as ex:
        log("ChangeWindow: %s (going on)" % ex)
    comp = None
    try:
        comp = make_ext_comp(ac)
        log("outer wall composite made (ASSUMED, common Turkish practice): %s, 0.36 m" % EXT_COMP)
    except Exception as ex:
        log("FLAG outer wall composite not made (%s)" % ex)
    if comp is None:
        comp = {"guid": EXT_COMP_GUID}
        log("FLAG composite missing: template guid %s used" % EXT_COMP_GUID)
    glass = wood = None
    try:
        for at in ac.t("GetAttributesByType", {"attributeType": "BuildingMaterial"}).get("attributes") or []:
            nm_ = (at.get("name") or "").lower()
            aid = at.get("attributeId") or {"guid": at.get("guid")}
            if glass is None and "glass" in nm_:
                glass = aid
                log("glass: building material %s" % at.get("name"))
            if wood is None and ("timber" in nm_ or "wood" in nm_):
                wood = aid
                log("timber: building material %s" % at.get("name"))
    except Exception as ex:
        log("materials not read (%s): defaults" % ex)
    if not glass:
        log("FLAG no glass building material in the file: glass walls take the wall default")
    if not wood:
        log("FLAG no timber building material in the file: beams, posts and roofs take their defaults")

    def retry(name, key, items, what, drop):
        """create; when the whole batch is refused, once more without the optional fields in drop"""
        g = ac.create(name, key, items, what)
        if items and not any(g):
            items = [dict((k, v) for k, v in d.items() if k not in drop) for d in items]
            g = ac.create(name, key, items, what + " (again without %s)" % ", ".join(drop))
        return g

    # ---- walls
    W, WS = [], []
    for s in SEG + XW:
        typ, t_, inside = s["k"]
        p0, p1 = ((s["c"], s["a"]), (s["c"], s["b"])) if s["ax"] == "v" else ((s["a"], s["c"]), (s["b"], s["c"]))
        s["rev"] = (s["ax"] == "v" and inside == 1) or (s["ax"] == "h" and inside == -1)   # interior on the LEFT of beg->end
        if s["rev"]:
            p0, p1 = p1, p0
        z0 = s.get("z0", 0.0)
        d = {"begCoordinate": P(*p0), "endCoordinate": P(*p1), "floorIndex": 0, "zCoordinate": round(z0 + dz(p0[0]), 4),
             "height": round(s["top"] - z0, 4)}
        if typ == "ex":
            d.update({"structureType": "Composite", "compositeId": comp, "referenceLineLocation": "CoreOutside"})
        else:
            d.update({"structureType": "Basic", "thickness": t_, "referenceLineLocation": "Center"})
            if typ == "gl" and glass:
                d["buildingMaterialId"] = glass
        W.append(d)
        WS.append(s)
    wg = ac.create("CreateWalls", "wallsData", W, "walls")
    for s, g in zip(WS, wg):
        s["guid"] = g
    # ---- slabs: floors, terraces, ceilings of the small rooms
    SLB = [("lab floor research", -10.8, -40.5, 10.8, 19.5), ("lab floor hall + teaching", 10.8, 4.5, LAB_XE, 19.5),
           ("lab veranda", 10.8, 4.5 - VER, LAB_XE, 4.5), ("public floor wing", 257.5, 1.5, 310.0, 19.5),
           ("public floor hall box", 310.0, HALL_Y0, 332.5, HALL_Y1), ("public terrace", 257.5, 1.5 - TERR, 310.0, 1.5),
           ("public entrance canopy floor", 310.0, HALL_Y1, 332.5, HALL_Y1 + TERR)]
    SL = [{"level": round(dz(x0), 4), "floorIndex": 0, "thickness": SLAB_T, "structureType": "Basic",
           "referencePlaneLocation": "Top", "polygonCoordinates": [P(x0, y0), P(x1, y0), P(x1, y1), P(x0, y1)]}
          for _t, x0, y0, x1, y1 in SLB]
    n_floor = len(SL)
    ceil = [r for r in ROOMS if r["ceil"]]
    for r in ceil:
        SL.append({"level": round(CEIL_H + 0.1 + dz(r["x0"]), 4), "floorIndex": 0, "thickness": 0.10, "structureType": "Basic",
                   "referencePlaneLocation": "Top", "polygonCoordinates": [P(r["cx0"], r["cy0"]), P(r["cx1"], r["cy0"]),
                                                                            P(r["cx1"], r["cy1"]), P(r["cx0"], r["cy1"])]})
    sg = ac.create("CreateSlabs", "slabsData", SL, "slabs (%d floors + terraces, %d ceilings at %.2f m)" % (n_floor, len(ceil), CEIL_H))
    try:
        fl = ac.t("GetAttributesByType", {"attributeType": "Fill"}).get("attributes") or []
        fid = fl[0].get("attributeId") or {"guid": fl[0].get("guid")}
        ff = {"use": False, "foregroundPen": 1, "backgroundPen": 0, "fillId": fid, "use3DHatching": False,
              "orientation": {"type": "Global", "origin": {"x": 0.0, "y": 0.0}, "matrix00": 1.0, "matrix10": 0.0,
                              "matrix01": 0.0, "matrix11": 1.0, "innerRadius": 0.0}}
        ac.t("ModifySlabs", {"slabsWithDetails": [{"elementId": {"guid": g}, "floorFill": ff} for g in sg if g]})
        log("slab cover fills off on the plan: %d slabs" % sum(1 for g in sg if g))
    except Exception as ex:
        log("FLAG slab cover fills not switched off: %s" % ex)
    # ---- doors + windows (doors wider than 1.00 m = double door favorite, Aras 7 Dec 13:01 UTC)
    doors, wins = [], []
    for s in WS:
        if not s.get("guid"):
            continue
        for kind, p, w, h, sill in s["ops"]:
            e = {"ownerWallId": {"guid": s["guid"]}, "centerOffset": round((s["b"] - p) if s["rev"] else (p - s["a"]), 3),
                 "width": round(w, 3), "height": h, "sillHeight": sill}
            (doors if kind == "door" else wins).append(e)
    dbl = None
    try:
        fv_ = ac.t("GetFavoritesByType", {"elementType": "Door"})
        names = fv_.get("favorites") or fv_.get("favoriteNames") or (fv_ if isinstance(fv_, list) else [])
        names = [n if isinstance(n, str) else (n.get("name") or "") for n in names]
        dbl = next((n for n in names if "double" in n.lower() or "2-wing" in n.lower() or "2 wing" in n.lower()), None)
    except Exception as ex:
        log("door favorites not read: %s" % ex)
    n_dbl = sum(1 for e in doors if e["width"] > 1.0 + 1e-6)
    if dbl:
        for e in doors:
            if e["width"] > 1.0 + 1e-6:
                e["favoriteName"] = dbl
        log("double doors: %d doors wider than 1.00 m use favorite '%s'" % (n_dbl, dbl))
    elif n_dbl:
        log("FLAG double doors: no double Door favorite in the file: %d doors wider than 1.00 m stay single" % n_dbl)
    ac.create("CreateDoors", "doorsData", doors, "doors")
    ac.create("CreateWindows", "windowsData", wins, "windows")

    # ---- roofs: plates, then the rafters under them
    def roof_el(x0, y0, x1, y1, pl, thick, drop):
        a, b = (x0, x1) if pl["ax"] == "x" else (y0, y1)
        fz = lambda c: pl["z0"] + (pl["z1"] - pl["z0"]) * (c - pl["c0"]) / (pl["c1"] - pl["c0"]) - drop
        za, zb = fz(a), fz(b)
        if pl["ax"] == "x":
            piv = ((x0, y1), (x0, y0)) if za <= zb else ((x1, y0), (x1, y1))    # the plane rises on the LEFT of the pivot line
        else:
            piv = ((x0, y0), (x1, y0)) if za <= zb else ((x1, y1), (x0, y1))
        d = {"level": round(min(za, zb) + dz(x0), 4), "thickness": thick, "structureType": "Basic", "floorIndex": 2,
             "polygonCoordinates": [P(x0, y0), P(x1, y0), P(x1, y1), P(x0, y1)],
             "pivotLine": {"begCoordinate": P(*piv[0]), "endCoordinate": P(*piv[1])},
             "angle": math.atan(abs(zb - za) / (b - a))}
        if wood:
            d["buildingMaterialId"] = wood
        return d
    RF = [roof_el(p["x0"], p["y0"], p["x1"], p["y1"], p, PLATE_T, 0.0) for p in PL]
    rg = retry("CreateRoofs", "roofsData", RF, "roof plates", ("buildingMaterialId",))
    RA = rafters()
    RR = [roof_el(x0, y0, x1, y1, pl, RAFT_D, RAFT_D / math.cos(pitch)) for x0, y0, x1, y1, pl in RA]
    rrg = retry("CreateRoofs", "roofsData", RR, "rafters %.2f x %.2f every %.1f m" % (RAFT_W, RAFT_D, RAFT_S), ("buildingMaterialId",))
    # ---- trim the raised walls to every plate over them (one call per plate), read back, link fallback
    need = {}
    for i, g in enumerate(rg):
        if not g:
            log("FLAG roof plate not made: %s" % PL[i]["tag"])
            continue
        un = [s["guid"] for s in WS if s.get("guid") and i in s.get("trim", [])]
        if not un:
            continue
        for w_ in un:
            need.setdefault(w_, []).append(g)
        try:
            ac.t("TrimElements", {"elements": [{"elementId": {"guid": w_}} for w_ in un],
                                  "trimmingElement": {"guid": g}, "trimType": "KeepInside"})
        except Exception as ex:
            log("FLAG trim by %s refused: %s" % (PL[i]["tag"], ex))
    log("trim to roof: %d walls, %d wall-plate pairs" % (len(need), sum(len(v) for v in need.values())))
    short = []
    try:
        r = ac.t("GetElementTrims", {"elements": [{"elementId": {"guid": g}} for g in need]})
        res = r.get("elementTrims") or r.get("elements") or r.get("results") or []
        for g, it in zip(need, res):
            got = set()
            for e in (it.get("trimmedBy") or []) if isinstance(it, dict) else []:
                got.add(((e.get("elementId") or e).get("guid") or "").upper())
            miss = [f_ for f_ in need[g] if f_.upper() not in got]
            if miss:
                short.append((g, miss))
        log("trim read-back: %d of %d walls trimmed by all plates over them" % (len(need) - len(short), len(need)))
    except Exception as ex:
        log("FLAG trim read-back failed: %s" % ex)
    if short:
        links = [{"targetId": {"guid": g}, "operatorId": {"guid": f_}, "operation": "SubtractionUpwards"}
                 for g, miss in short for f_ in miss]
        try:
            ac.t("CreateSolidElementLinks", {"solidLinks": links})
            log("FLAG %d walls not fully trimmed: %d SubtractionUpwards links added instead" % (len(short), len(links)))
        except Exception as ex:
            log("FLAG %d walls not fully trimmed and links refused: %s" % (len(short), ex))
    try:   # Aras 7 Dec 12:49 UTC: roof edges vertical = Roof Settings (Ctrl+T) on the selection; Tapir has no field
        ac.t("ChangeSelectionOfElements", {"addElementsToSelection": [{"elementId": {"guid": g}} for g in rg if g]})
        log("roof plates left selected for the vertical edge setting: %d" % sum(1 for g in rg if g))
    except Exception as ex:
        log("FLAG roof plates not selected: %s" % ex)
    # ---- beams + posts
    BM = []
    for bm in BEAMS:
        p0, p1 = ((bm["a"], bm["c"]), (bm["b"], bm["c"])) if bm["ax"] == "x" else ((bm["c"], bm["a"]), (bm["c"], bm["b"]))
        e = {"begCoordinate": P(*p0), "endCoordinate": P(*p1), "zCoordinate": round(bm["top"] + dz(p0[0]), 4),
             "width": bm["w"], "height": bm["d"], "isWidthAndHeightLinked": False}
        if wood:
            e["buildingMaterialId"] = wood
        BM.append(e)
    bg = retry("CreateBeams", "beamsData", BM, "glulam beams", ("buildingMaterialId",))
    PO = list(POSTS.values())
    CL = []
    for q in PO:
        e = {"coordinates": {"x": round(q["x"], 4), "y": round(q["y"], 4), "z": round(dz(q["x"]), 4)},
             "height": round(q["h"], 4), "width": POST_D, "circleBased": True, "floorIndex": 0}
        if q["lean"]:
            # measured on the laptop 10 Dec (first v35 run): slantDirectionAngle +pi/2 leans to -x, -pi/2 to +x, so the
            # lean direction is the angle turned a quarter on: 0 leans to +y, pi to -y (the fold beams run along y)
            e.update({"slantAngle": math.radians(90.0 - POST_LEAN), "slantDirectionAngle": 0.0 if q["lean"] > 0 else math.pi})
        CL.append(e)
    pg = ac.create("CreateColumns", "columnsData", CL, "timber posts (%d of them leaning V posts)" % sum(1 for q in PO if q["lean"]))
    # ---- zones + framed labels
    Z = []
    for r in ROOMS:
        Z.append({"name": r["name"], "numberStr": r["code"], "floorIndex": 0,
                  "geometry": {"polygonCoordinates": [P(r["cx0"], r["cy0"]), P(r["cx1"], r["cy0"]), P(r["cx1"], r["cy1"]),
                                                      P(r["cx0"], r["cy1"])]},
                  "stampPosition": P((r["cx0"] + r["cx1"]) / 2.0, (r["cy0"] + r["cy1"]) / 2.0)})
    try:
        have = zone_categories(ac)
        n_c = 0
        for z_, r in zip(Z, ROOMS):
            nm = ZCAT[CATN[r["cat"]]][0]
            if nm in have:
                z_["categoryAttributeId"] = have[nm]
                n_c += 1
        log("zone categories: %d of %d zones coloured by function group" % (n_c, len(Z)))
    except Exception as ex:
        log("FLAG zone categories not made: %s" % ex)
    zg = ac.create("CreateZones", "zonesData", Z, "zones")
    ZFAV = "Zone Label - Framed"
    LB = [{"favoriteName": ZFAV, "parentElementId": {"guid": g}, "begCoordinate": z_["stampPosition"],
           "endCoordinate": z_["stampPosition"], "floorInd": 0, "labelClass": "Symbol", "leaderLine": {"hasLeaderLine": False}}
          for g, z_ in zip(zg, Z) if g]
    lb = ac.create("CreateLabels", "labelsData", LB, "zone labels (%s)" % ZFAV)
    if LB and not any(lb):
        for e in LB:
            e.pop("labelClass", None)
        ac.create("CreateLabels", "labelsData", LB, "zone labels (%s, favorite class)" % ZFAV)
    # ---- furniture
    empty = []
    for r in ROOMS:
        if r["kind"] and furnish(r) == 0 and r["kind"] not in ("strip",):
            empty.append(r["name"])
    for e in OBJ:
        e["floorIndex"] = 0
    retry("CreateObjects", "objectsData", OBJ, "furniture", ("floorIndex",))
    if empty:
        log("FLAG rooms left without furniture: %s" % ", ".join(empty))

    # ---- SELF-CHECK: read the built heights back (nothing may float or poke through)
    def boxes(guids):
        out = []
        for i in range(0, len(guids), 400):
            r = ac.t("Get3DBoundingBoxes", {"elements": [{"elementId": {"guid": g}} for g in guids[i:i + 400]]})
            lst = r.get("boundingBoxes3D") or r.get("boundingBoxes") or []
            out += [_find(e, lambda o_: isinstance(o_, dict) and "zMax" in o_) for e in lst]
        return out

    def check(what, rows):
        """rows = (guid, tag, [(box key, expected, tolerance)])"""
        rows = [x for x in rows if x[0]]
        bad = 0
        try:
            bb = boxes([x[0] for x in rows])
        except Exception as ex:
            log("FLAG self-check %s not read: %s" % (what, ex))
            return
        for (g, tag, tests), b in zip(rows, bb):
            if not b:
                continue
            for key, want, tol in tests:
                if abs(b[key] - want) > tol:
                    bad += 1
                    if bad <= 10:
                        log("FLAG self-check %s: %s %s = %.3f, must be %.3f" % (what, tag, key, b[key], want))
        log("self-check %s: %d of %d as designed" % (what, len(rows) - min(bad, len(rows)), len(rows)) + ("" if not bad else "  FLAG %d misses" % bad))
    check("beams (top on the roof underside)", [(g, bm["tag"], [("zMax", bm["top"] + dz(bm["c"] if bm["ax"] == "y" else bm["a"]), 0.03),
                                                              ("zMin", bm["top"] - bm["d"] + dz(bm["c"] if bm["ax"] == "y" else bm["a"]), 0.03)])
                                              for g, bm in zip(bg, BEAMS)])
    check("posts (floor to beam underside)", [(g, q["tag"], [("zMin", dz(q["x"]), 0.03), ("zMax", q["h"] + dz(q["x"]), 0.06)])
                                             for g, q in zip(pg, PO)])
    lean = [(g, q) for g, q in zip(pg, PO) if g and q["lean"]]
    if lean:
        try:
            bad = 0
            for (g, q), b in zip(lean, boxes([g for g, _q in lean])):
                if b and (b["yMax"] - b["yMin"]) < q["h"] * math.tan(math.radians(POST_LEAN)) - 0.1:
                    bad += 1
            log("self-check V posts lean along their beam: %d of %d" % (len(lean) - bad, len(lean)) + ("" if not bad else "  FLAG slant direction"))
        except Exception as ex:
            log("FLAG self-check V posts not read: %s" % ex)
    check("roof plates (lowest underside)", [(g, p["tag"], [("zMin", min(zpl(p, p["x0"], p["y0"]), zpl(p, p["x1"], p["y1"])) + dz(p["x0"]), 0.08)])
                                            for g, p in zip(rg, PL)])
    check("walls (top = beam underside or roof underside)",
          [(s.get("guid"), "%s wall at %.2f (%.2f..%.2f)" % (s["ax"], s["c"], s["a"], s["b"]),
            [("zMax", (s["exp"] + s["exp_lo"]) / 2.0 + dz(s["c"] if s["ax"] == "v" else s["a"]),
              (s["exp"] - s["exp_lo"]) / 2.0 + 0.12)]) for s in WS if "exp" in s])
    # ---- board data (file coordinates; keys as board v4 reads them; one storey: every zone on floor 0)
    try:
        # (name, rule, start, end of the wing axis, +1/-1 = side of the axis the cross sections start from, eave, top);
        # the "south" point is put EXACTLY square to the axis at its middle (Aras 10 Dec 09:02 UTC "run the sections
        # perpendecular to building always": the first run gave the board a point 1.2 m off, section N2 came out diagonal)
        wings = []
        for n, ru, a, b_, sg, ze, zt in (
                ("research", "lab saw-tooth", (0.0, 19.5), (0.0, -40.5), 1.0, Z_LO, Z_HI + 0.2),
                ("teaching", "lab saw-tooth", (18.6, 12.0), (LAB_XE, 12.0), 1.0, Z_LO, Z_HI + 0.2),
                ("purple", "public folded chain", (257.5, 10.5), (310.0, 10.5), 1.0, Z_LO, Z_HI + 0.2),
                ("grey", "public folded chain (hall box)", (321.25, 19.5), (321.25, HALL_Y0), -1.0, Z_LO + HALL_UP, Z_HI + HALL_UP + 0.2)):
            L_ = math.hypot(b_[0] - a[0], b_[1] - a[1])
            ux, uy = (b_[0] - a[0]) / L_, (b_[1] - a[1]) / L_
            mx, my = (a[0] + b_[0]) / 2.0, (a[1] + b_[1]) / 2.0
            wings.append((n, ru, a, b_, (mx + sg * uy, my - sg * ux), ze, zt))
        os.makedirs(os.path.dirname(BOARD_JSON), exist_ok=True)
        with open(BOARD_JSON, "w", encoding="utf-8") as f_:
            json.dump({"version": VERSION, "x_split": X_SPLIT, "dz_x_split": PUB_DZ, "floor_h": FLOOR_H, "half_d": 11.25,
                       "ov": TERR,
                       "wings": [{"name": n, "rule": ru, "p0": P(*a), "p1": P(*b), "south": P(*s_), "z_eave": ze, "z_top": zt}
                                 for n, ru, a, b, s_, ze, zt in wings],
                       "zones": [{"name": z_["name"], "fi": 0, "poly": z_["geometry"]["polygonCoordinates"]} for z_ in Z]},
                      f_, indent=1)
        log("board data: %s (%d wings, %d zones)" % (BOARD_JSON, len(wings), len(Z)))
    except Exception as ex:
        log("FLAG board data not written: %s" % ex)
    # ---- room report: program area, proportion, ceiling
    log("")
    log("ROOMS (clear size inside the walls; ceiling = %.2f m in small rooms, else the roof underside):" % CEIL_H)
    by_code, n_bad = {}, 0
    for r in ROOMS:
        w_, h_ = r["cx1"] - r["cx0"], r["cy1"] - r["cy0"]
        zc = [under(x, y) for x in (r["cx0"], r["cx1"]) for y in (r["cy0"], r["cy1"])]
        zc = [z for z in zc if z is not None] or [0.0]
        ht = "%.2f" % CEIL_H if r["ceil"] else "%.2f-%.2f" % (min(zc), max(zc))
        flag = ""
        if r["cat"] != "circ" and not r["free"] and r["kind"] not in ("wc", "store", "strip"):
            if r["minside"] < 2.4 - 1e-6 or r["ratio"] > 2.05:
                flag = "  FLAG proportion"
                n_bad += 1
        log("  %-9s %-26s %5.2f x %5.2f m = %6.1f m2  height %s%s" % (r["code"] or "-", r["name"], w_, h_, r["area"], ht, flag))
        if r["code"]:
            by_code[r["code"]] = by_code.get(r["code"], 0.0) + r["area"]
    log("")
    log("AREA CHECK against the room program FINAL v5 (+-10 %):")
    n_off = 0
    for code in sorted(PROG, key=lambda c: [float(x) if x.replace(".", "").isdigit() else 0.0 for x in c.split("-")[0].split(".")]):
        a = by_code.get(code)
        if a is None:
            log("  %-9s not drawn (program %d m2)  FLAG" % (code, PROG[code]))
            n_off += 1
            continue
        d_ = 100.0 * (a - PROG[code]) / PROG[code]
        if abs(d_) > 10.0:
            n_off += 1
        log("  %-9s drawn %6.1f  program %4d  %+5.1f %%%s" % (code, a, PROG[code], d_, "" if abs(d_) <= 10.0 else "  FLAG"))
    log("area check: %d program rows off by more than 10 %%; proportion check: %d rooms flagged" % (n_off, n_bad))
    log("%s built: %d walls, %d doors, %d windows, %d slabs, %d roof plates, %d rafters, %d beams, %d posts, %d zones, "
        "%d furniture objects" % (VERSION, len(W), len(doors), len(wins), len(SL), len(RF), len(RR), len(BM), len(CL), len(Z), len(OBJ)))


def main():
    base = sys.argv[sys.argv.index("--base") + 1] if "--base" in sys.argv else None
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(LOG_DIR, exist_ok=True)
    t0 = time.time()
    log("Bergama N6 building %s  %s" % (VERSION, time.strftime("%Y-%m-%d %H:%M:%S")))
    ac = AC()
    log("Archicad at %s" % ac.url)
    if not os.path.exists(TARGET):
        # Aras 10 Dec 08:23 UTC "build n6 file from an empty template as always"
        base = base or next((b for b in BASES if os.path.exists(b)), None)
        if not base or not os.path.exists(base):
            raise RuntimeError("STOP: %s does not exist and no empty template was found: give --base <empty file>" % TARGET)
        shutil.copy2(base, TARGET)
        log("new file from the empty template: %s -> %s" % (base, TARGET))
    else:
        log("target exists already (drawn from scratch inside it): %s" % TARGET)
    if "--no-open" in sys.argv:
        pi = ac.t("GetProjectInfo")
        pp = (pi.get("projectPath") or pi.get("projectLocation") or pi.get("projectName") or "")
        if os.path.basename(TARGET).lower().replace(".pln", "") not in os.path.basename(pp).lower():
            raise RuntimeError("STOP: the open project is %r, not %s; nothing changed" % (pp, TARGET))
        log("--no-open: drawing into the open project %s" % pp)
    else:
        ac.t("OpenProject", {"projectFilePath": TARGET})
        log("opened %s" % TARGET)
    els = ac.t("GetAllElements").get("elements") or []
    if els:
        ac.t("DeleteElements", {"elements": els})
        log("cleared: %d elements deleted (the file is drawn from scratch every run)" % len(els))
    try:
        ac.t("SetStories", {"stories": [
            {"name": "Ground floor", "level": 0.0, "dispOnSections": True},
            {"name": "First floor", "level": FLOOR_H, "dispOnSections": True},
            {"name": "Roof", "level": 2 * FLOOR_H, "dispOnSections": True}]})
    except Exception as ex:
        log("SetStories refused (%s): checking the stories the file has" % ex)
    st = sorted(ac.t("GetStories").get("stories") or [], key=lambda s: s.get("index", 0))
    log("stories: " + ", ".join("%s %.2f" % (s.get("name"), s.get("level", 0.0)) for s in st))
    if len(st) != 3 or abs(st[1].get("level", 0.0) - FLOOR_H) > 1e-3 or abs(st[2].get("level", 0.0) - 2 * FLOOR_H) > 1e-3:
        raise RuntimeError("STOP: the file needs 3 stories at 0 / %.1f / %.1f; start from a fresh empty template" % (FLOOR_H, 2 * FLOOR_H))
    build(ac)
    invert_pens(ac)
    ac.t("SaveProject")
    log("saved %s" % TARGET)
    n_flag = sum(1 for s in LOG if "FLAG" in s)
    log("done in %.0f s, %d FLAG lines" % (time.time() - t0, n_flag))
    with open(os.path.join(LOG_DIR, "n6_building_%s_%s.txt" % (VERSION, time.strftime("%Y-%m-%d_%H%M"))), "w",
              encoding="utf-8") as f:
        f.write("\n".join(LOG))


if __name__ == "__main__":
    main()
