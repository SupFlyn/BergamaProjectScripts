# -*- coding: utf-8 -*-
"""Bergama N6 research and education centre, building script v122 (25 Dec 2026): the WHOLE building new from zone plan v27.

Method and parts = v121 (history of v66..v121 in the docstring of bergama_n6_building_v121.py). New in v122:
- ROOMS, doors, decks, voids and cores = bergama_n6_layout_v27.py (one building 105 x 48 m, x 12..117, public wing left,
  laboratory right, y = 0 river front, 18 park front), taken over here so that this one file runs alone. No mirror needed.
- outside walls 0.40 (EPS 0.10 instead of 0.06, ASSUMED), inside walls 0.20, wall education / laboratory 0.30 (Aras 24 Dec
  "a little bit thicker than regular inside walls for better insulation").
- three stair cores: education + laboratory open east, public turned 90 degrees and open to the corridor (Aras "turn that core
  90degrees") with 1.60 m flights. Every lift stands in its own shaft (0.20 walls, a lift door on both floors).
- entrance atrium x 57..69 open to the roof (Aras "Open the yard to the roof"), bridge on the first floor.
- main terrace = flat roof at +3.50 over the laboratory rooms y -30..-18 (instead of the low tail roof).
- ONE folded roof over the whole length, highest over the entrance atrium; fold levels, eaves and V columns are DESIGN (Claude).
- timber rails at the foot and the head of every glass wall and posts beside its doors (Aras 25 Dec "Only rails and door
  posts"), single panes kept; glass_frames().
- a wall under a passing slab ends under it; guard rails keep 2 mm off walls and are never used to line up a storey wall.

Run on the PC with Archicad 30 + Tapir (3.1.0 or newer), with the own Archicad on port N:
  python bergama_n6_building_v122.py --port N [--base <file>] [--no-open]
Target Downloads\\Bergama\\Archicad\\04_buildings\\N6\\n6_building\\Bergama_N6_building_v122.pln = a fresh copy of N6_stair_base.pln (Aras's stair
is the Stair default there). It works if: 3 of 3 stairs, 0 doors left out, 0 moved elements, no roof FLAG in the log
Downloads\\Bergama\\logs\\n6_building_v122_<date>.txt.
"""
import colorsys, json, math, os, shutil, sys, time, urllib.request

VERSION = "v122"
HOME = os.path.expanduser("~")
ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(HOME, "Downloads", "Bergama"))
OUT_DIR = os.path.join(ROOT, "Archicad", "04_buildings", "N6", "n6_building")
LOG_DIR = os.path.join(ROOT, "logs")
TARGET = os.path.join(OUT_DIR, "Bergama_N6_building_%s.pln" % VERSION)
BOARD_JSON = os.path.join(ROOT, "cached", "n6_building", "n6_board_data.json")
# v57: the file must carry Aras's stair as its Stair default (see the docstring): a copy of his saved v54
STAIR_BASE = os.path.join(OUT_DIR, "N6_stair_base.pln")
BASES = [STAIR_BASE]
# public floor 46.744 vs lab floor 49.502 (model thread 8 Dec, layers102 ground) = 2.758 m lower on the site. First v35
# run (10 Dec): drawn that much lower, the public wing roof (+3..+4 over its floor) sits at the floor plan cut height of
# the file, so its plan showed the roof instead of the rooms. Default now: both buildings on floor 0.00 (drawings
# right); --site-levels draws the public building 2.758 m lower for the site link.
PUB_DZ = 0.0               # v103: one building, one floor level (was -2.758 with --site-levels)
X_SPLIT = 57.0            # east end of the public wing; only used while PUB_DZ is not 0
SITE_ROT = 310.090        # hotlink rotation of the N6 file in the site model (model thread, 8 Dec)
FLOOR_H = 3.5             # storey height: v75 3.50 as in Nil's hub (Aras 11 Dec 09:58 UTC "story hieght can be 3.5 as nils"); was 4.0
SLAB_T = 0.30
T = 7.5                   # roof module (design)
RISE = 1.0                # every plane rises this much over one module: +3.00 -> +4.00 (Aras: normal rooms to 4 m)
Z_LO, Z_HI = 3.0, 4.0     # roof underside at the low / high edge of a module
HALL_UP = 2.0             # atrium + conference hall: the same fold this much higher (+5.00 / +6.00)
PLATE_T = 0.25            # timber roof plate; v74: 0.25 as in Nil's hub (V2_DESIGN_RECORD.md, section 4), was 0.20
BEAM_D, BEAM_W = 0.40, 0.20       # glulam beams on tooth / fold lines (supports <= 8 m apart)
HALL_BEAM_D, HALL_BEAM_W = 1.10, 0.24   # 15 m clear over the conference hall: L/14
RAFT_D, RAFT_W, RAFT_S = 0.40, 0.12, 1.5   # rafters 7.5 m span: L/19
POST_D = 0.25             # round timber posts (hub WOOD_POST 0.25)
POST_LEAN = 10.0          # public terrace V posts lean this many degrees (hub v2: 10)
MAXRUN = 8.0              # longest beam run without a support before a post is added
WALL_INT = 0.20
GLASS_T = 0.12
FRAME_H, DOOR_POST = 0.10, 0.08   # timber rails at the foot and the head of every glass wall / posts beside its doors (Aras
                          # 25 Dec "Only rails and door posts"; both sizes my choice). The panes stay single, no mullions
FRAME_MAT = u"Bergama timber frame"
CEIL_H = 2.7              # ceiling of small rooms
OV = 0.6                  # eave overhang
LAP = 0.10                # neighbouring roof plates lap this far over each tooth / fold line. First v35 run: plates that
                          # only met on the line left a thin strip of every crossing wall untrimmed (33 walls 0.30 m too high)
TERR = 3.0                # covered terrace depth (public south face) and entrance canopy
VER = 3.0                 # lab veranda depth (teaching south face) = half a grid bay
GRID = 6.0                # structural grid 6 x 6 m (Aras 10 Dec 09:21 UTC); walls on grid or half-grid lines
S10 = 1.0 / 6.0           # v41: ONE pitch for every N6 roof plane: 1 in 6 (9.5 deg); was 1 in 10
EAVE = 1.5                # eave overhang on the long sides of the lab wings
Z_EAVE = 4.0              # lab eave: roof underside on the facade line (normal rooms to 4 m)
Z_VAL = 3.0               # roof underside in every valley (v41; was 3.2, public only)
EXT_COMP = u"Bergama wall - large / public (RC frame, AAC, EPS)"  # v9 (Aras 12:54 UTC "proper composites ... used in
# turkey"): AcBuild's own composite (COMP["wall_large"], ALL ASSUMED common Turkish practice, no source), made in the
# file by make_ext_comp(); skins outside -> in: plaster 0.03 / EPS 0.10 / CORE AAC block 0.25 / plaster 0.02 = 0.40
EXT_SKINS = [("Finish", "plaster", 0.03), ("Other", "eps", 0.10), ("Core", "aac", 0.25), ("Finish", "plaster", 0.02)]
INNER_MAT = u"Bergama inside wall block"      # inside walls, shafts, WC partitions: block with plaster surface (ASSUMED)
EXT_MATS = {"inner": (INNER_MAT, "Lightweight Concrete", "Stucco - White Rough", 590),
            "plaster": (u"Bergama cement plaster", "Plaster", "Stucco - White Rough", 100),
            "eps": (u"Bergama EPS insulation", "Rigid Insulation", "Insulation - Solid Brown", 200),
            "aac": (u"Bergama aerated concrete block", "Lightweight Concrete", "Concrete - 02", 600)}  # AcBuild MAT/CUT_FILL/REAL_SURF/MAT_PRIO
EXT_COMP_GUID = "CD3E1302-B01F-4E8C-BC30-BC39C990D268"  # v7 fallback only: template "215 Block Insulated Cavity Plastered"
EXT_IN, EXT_OUT = 0.40, 0.0     # v58: reference line = OUTSIDE face on the outline, the whole wall inside it;
                                # body LEFT of beg->end (laptop test 7 Dec, measured with CoreOutside)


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




# ====================================================================== v51 data
# zone categories (name, colour, -): one clearly different light hue per function group (Aras 7 Dec 13:09 UTC)
ZCAT = [("N6 Public + exhibition", "F6C85F", ()), ("N6 Conference", "C39BD3", ()), ("N6 Teaching", "9BD08A", ()),
        ("N6 Research", "7FB8E0", ()), ("N6 Offices + admin", "F4A3A3", ()), ("N6 Staff", "8FD3C8", ()),
        ("N6 Services", "BDBDBD", ()), ("N6 Circulation", "FFFFFF", ())]
CATN = {"pub": 0, "conf": 1, "teach": 2, "res": 3, "off": 4, "staff": 5, "serv": 6, "circ": 7}
# net m2 per program code: research/research_center_program_2026-12-04/N6_room_program_FINAL_v5_2026-12-04.md lines 8-80.
# v51 rows changed on Aras's word 10 Dec: conference hall 80 seats -> 3.1 = 96, 3.2 = 30, 3.3 = 7 (calculated with the
# program's own per-seat rates 1.20 / 0.37 / 0.093 m2, file line 131 ff.); cafe kitchen 1.5 = 30 ("30sqm is more than
# enough i guess"); 6.2 + 6.3 one office; 1.2 cloakroom and 6.9 guides' office removed. Stores carry the code "S" and
# security rooms "9.4" (no program row: Aras 13:19 UTC "storage is too little", 13:46 UTC security room).
PROG = {"1.1": 330, "1.3": 75, "1.4": 80, "1.5": 30, "1.7": 10, "1.8": 30, "1.9": 10, "1.10": 65,
        "2.1": 550, "3.1": 96, "3.2": 30, "3.3": 7, "3.4/9.4": 40,
        "4.1": 170, "4.2": 75, "4.3": 45, "4.4": 15, "4.5": 75, "4.6": 140, "4.7/5.5": 40,
        "5.1": 190, "5.2": 190, "5.3/5.4": 40, "5.5": 20,
        "6.1": 20, "6.2+6.3": 125, "6.4": 15, "6.5-6.10": 60, "6.11": 45, "6.12/6.13": 45,
        "7.1/7.2": 75, "7.3": 10, "7.4": 20, "7.5": 30, "9.1": 10, "9.2": 10, "9.3": 25}
FLIGHT_W, TREAD, N_RISE = 1.2, 0.28, 12       # stair flights: 12 risers each, 2R + G = 0.613 m (as v29)
RISER = FLOOR_H / (2.0 * N_RISE)
FLIGHT_L = N_RISE * TREAD                     # 3.36 m (Archicad makes stepNum x tread, measured on the laptop 7 Dec)
ROOF_HOLE = [False]                            # v60: set by the test roof at the start of build()
ARAS_X, ARAS_Z, ARAS_A = 111.0, 4.007, 0.244   # v59 his roof plane: underside ARAS_Z on x = ARAS_X, slope (rad) up to the west
LIFT_S, STAIR_W = 2.24, 2.0                     # v57 Aras's stair: lift shaft side = baseline side, flight width
LIFT = 1.0                                    # v51 roof rule, v53: public atrium only: the chain is this much higher there
LANT_RISE = 3.0                               # v53 lantern over a gathering bay: +7.00 -> +10.00 over one 6 m bay (1 in 2)
RAIL_H = 1.1                                  # guard rails (ASSUMED)
RAIL_GLASS = u"Bergama rail glass"                # v119: copy of the template glass with junction priority 1
RAIL_MAT = u"Bergama rail metal"                # v118: copy of the template metal with junction priority 1
RAIL_SHOE_H, RAIL_CAP_H = 0.10, 0.04          # v116: metal base shoe + metal cap / handrail of every guard rail (DESIGN, Claude)
Z_RDG = Z_VAL + S10 * GRID                    # every plane is one 6 m bay wide: ridge 1.00 m over the valley
Z1V, Z1R = FLOOR_H + Z_VAL, FLOOR_H + Z_RDG   # first floor bodies: roof underside +7.00 valley / +8.00 ridge
ROOMS = []
NOWIN = ("stair", "lift", "ustore", "void", "store", "wc", "change", "waste", "tech0")   # v95: no glass on service rooms
HIGHWIN = ("store", "wc", "change", "waste", "tech0")
# v52 daylight (Aras 10 Dec 14:20 UTC "prioritise about how the light will enter the space"). DESIGN RULE OF THUMB:
# side light is taken to reach DAY_K x the window head height into a room. Source of the figure: K. Mansy, "Daylight
# Rules-of-Thumb Experimentally Examined" (Oklahoma State University, peer.asee.org), citing Allen, The Architect's
# Studio Companion: daylight "for depths up to approximately 2.5 times the height of the window head above the
# work-plane". This script measures the head over the FLOOR (simpler, less strict): ASSUMED variant, not a standard.
DAY_K = 2.5
HEAD_F1, HEAD_ROOF = FLOOR_H - 0.6, 2.7      # highest window head: under the first floor slab (wall 4.00) / under a roof valley (3.00)
BLANK = {"clsA": "E"}              # room key -> sides without windows (classroom A: board wall)
RAISED, DEEP = {}, {}              # log: rooms with raised window heads / rooms deeper than their side light reaches
FOLD_W, FOLD_H = 4.0, 2.4          # folding doors in the folding partitions (size of the laptop probe, 10 Dec)
FOLD_PARTS = ("Sliding Folding Multipanel Door", "Sliding Folding Multipanel Bifold Door", "IFC Double Door - Folding")


def R(b, fl, key, name, x0, y0, x1, y1, cat="circ", code="", doors=(), grp="", kind="", win="", glass="", open_to=(),
      free=False):
    """one room: rectangle on wall centre lines, fl 0 = ground floor, 1 = first floor. doors = [(side N/S/E/W,
    position along that side or None, width[, "slide"])], declared once per door; grp = one open space; open_to = keys
    of rooms it has no wall to; glass = sides that are glass facade; win = std / big / high / none (default by kind);
    kind = furniture + special rules (stair, lift, ustore = store under a half landing, void = no floor)"""
    x0, x1 = min(x0, x1), max(x0, x1)
    y0, y1 = min(y0, y1), max(y0, y1)
    if not win:
        win = "none" if kind in NOWIN else "high" if kind in HIGHWIN else "std"
    name = __import__("re").sub(r"\s*\([^)]*\)", "", name).strip()     # v98: no bracketed notes in zone names
    ROOMS.append({"b": b, "fl": fl, "key": key, "name": name, "x0": x0, "y0": y0, "x1": x1, "y1": y1, "code": code,
                  "cat": cat, "kind": kind, "doors": list(doors), "open": tuple(open_to), "grp": grp, "glass": glass,
                  "win": win, "free": free, "pub": b == "public"})


# frame: x 12..117 along the building, y -30..18
# thicker inside walls: floor, direction, line, from, to, low face, high face
THICK = [(0, "v", 99.0, 0.0, 18.0, 98.90, 99.20)]
# stair round the lift: name, low corner of the lift shaft, open side, shaft side, flight width
CORES = [("public", 52.70, 10.50, "S", 2.30, 1.60), ("education", 71.40, 11.66, "E", LIFT_S, STAIR_W),
         ("laboratory", 101.40, -6.34, "E", LIFT_S, STAIR_W)]
SHAFT_T = 0.20             # lift shaft wall inside the stair's inner line (as in the floor plans)
# first floor slabs without a room on them
DECKS = [("cafe roof terrace", 12.0, 0.0, 22.0, 18.0), ("roof terrace", 93.0, 0.0, 99.0, 18.0), ("gallery deck", 87.0, -3.0, 93.0, 0.0),
         ("deck between the bodies", 93.0, -10.5, 99.0, 0.0), ("main terrace", 99.0, -30.0, 117.0, -18.0), ("bridge", 57.0, 6.0, 69.0, 9.0)]
GFSLAB = [("public floor", 12.0, 0.0, 57.0, 18.0), ("entrance atrium", 57.0, 0.0, 69.0, 18.0), ("education floor", 69.0, 0.0, 99.0, 18.0),
          ("laboratory floor", 99.0, -30.0, 117.0, 18.0), ("laboratory entrance under the glass box", 93.0, -18.0, 99.0, -9.0),
          ("river terrace", 30.0, -3.0, 45.0, 0.0)]
# first floor slabs inside the bodies (stair wells, lift shafts, atrium and entrance hall left open); cut where the wall under an edge changes
F1SLAB = [("cafe + library", 22.0, 0.0, 45.0, 18.0), ("library over the entrance hall", 45.0, 0.0, 51.0, 18.0),
          ("public east part", 51.0, 0.0, 57.0, 9.0), ("public core lobby", 51.0, 9.0, 57.0, 10.5), ("public core store", 51.0, 14.6, 57.0, 18.0),
          ("teaching lab west", 69.0, 0.0, 75.0, 6.0), ("education corridor west", 69.0, 6.0, 75.0, 9.0), ("education core strip", 69.0, 9.0, 75.0, 9.66),
          ("education core lobby", 73.64, 9.66, 75.0, 15.9), ("education core store", 69.0, 16.1, 75.0, 18.0),
          ("education", 75.0, 0.0, 81.0, 18.0), ("education over the foyer", 81.0, 0.0, 87.0, 18.0), ("education east", 87.0, 0.0, 93.0, 18.0),
          ("staff lounge", 99.0, -18.0, 117.0, -9.0), ("laboratory core strip", 99.0, -9.0, 117.0, -8.34),
          ("laboratory core lobby", 103.64, -8.34, 117.0, -2.1), ("laboratory WC", 99.0, -1.9, 105.0, 0.0),
          ("laboratory corridor + wash-up", 105.0, -2.1, 117.0, 0.0), ("laboratory", 99.0, 0.0, 117.0, 18.0)]
# folding partitions (normal walls with folding doors in them): (floor, axis, line, from, to)
FOLDW = [(1, "v", 84.0, 9.0, 18.0)]
# guard rails on the first floor: (axis, line, from, to); G = gap to a wall. Last 5 lines of the list = stair wells
G = 0.002
RAILS = [("h", 18.0, 12.0, 22.0 - G), ("v", 12.0, 0.0, 18.0), ("h", 0.0, 12.0, 22.0 - G), ("h", 18.0, 93.0 + G, 99.0 - G),
         ("h", -3.0, 87.0, 93.0), ("v", 87.0, -3.0, -G), ("v", 93.0, -10.5 + G, -3.0), ("v", 99.0, -30.0, -18.0 - G), ("h", -30.0, 99.0, 117.0),
         ("v", 117.0, -30.0, -18.0 - G), ("h", 6.0, 57.0 + G, 69.0 - G), ("h", 9.0, 57.0 + G, 69.0 - G), ("v", 99.0, -18.0 + GLASS_T + G, -10.5 - G),
         ("h", 10.5, 51.1 + G, 52.7), ("h", 9.66, 69.4 + G, 73.64), ("v", 73.64, 9.66, 11.66), ("h", -8.34, 99.4 + G, 103.64),
         ("v", 103.64, -8.34, -6.34)]
# outdoor seating: (name, floor, x0, y0, x1, y1, furniture kind)
OUTSEAT = [("cafe terrace", 1, 12.4, 0.4, 21.6, 17.6, "terrace"), ("roof terrace", 1, 93.4, 0.4, 98.6, 17.6, "terrace"),
           ("main terrace", 1, 99.4, -29.6, 116.6, -18.4, "terrace")]


def layout():
    W = 1.6   # wide door 1.60 x 2.40
    # ---------------------------------------------------------------- public wing, ground floor
    b = "public"
    R(b, 0, "exh", "Exhibition", 12, 0, 35, 18, "pub", "2.1", [("W", 9.0, W), ("S", 32.5, W)], kind="exh", win="high")
    R(b, 0, "xsto", "Exhibition store", 35, 0, 45, 6, "serv", "S", [("W", 3.0, W)], kind="store")
    R(b, 0, "pcor0", "Corridor", 35, 6, 57, 9, doors=[("W", 7.5, W), ("E", 7.5, 1.8)], grp="pub0", glass="E")
    R(b, 0, "phall", "Entrance hall", 45, 0, 57, 6, "pub", "1.1", grp="pub0", kind="recep", glass="SE")
    R(b, 0, "sec", "Security", 35, 9, 39, 11, "serv", "9.4", [("S", None, 0.9)], kind="guard")
    R(b, 0, "psto", "Storage", 35, 11, 39, 18, "serv", "S", [("W", 14.5, 1.2)], kind="store")
    R(b, 0, "faid", "First aid + baby room", 39, 9, 42, 18, "pub", "1.9", [("S", None, 0.9)], kind="aid")
    R(b, 0, "pwcM", "WC men", 42, 9, 46, 18, "serv", "1.10", [("S", None, 0.9)], kind="wc")
    R(b, 0, "pwcW", "WC women", 46, 9, 51, 18, "serv", "1.10", [("S", None, 0.9)], kind="wc")
    R(b, 0, "pst0", "Stair core", 51, 9, 57, 14.5, grp="pub0", kind="stair")
    R(b, 0, "psb0", "Storage", 51, 14.5, 57, 18, "serv", "S", [("S", 55.8, 0.9)], kind="store")
    # ---------------------------------------------------------------- education, ground floor
    b = "lab"
    R(b, 0, "info", "Info", 69, 3, 72, 6, "serv", "9.4", [("N", None, 0.9)], kind="guard")
    R(b, 0, "wst", "Workshop store", 72, 0, 75, 6, "serv", "S", [("N", None, W)], grp="wst", kind="store")
    R(b, 0, "wst2", "Workshop store", 69, 0, 72, 3, "serv", "S", grp="wst", kind="store", free=True)
    R(b, 0, "ecor0", "Corridor", 69, 6, 87, 9, doors=[("W", 7.5, 1.8)], grp="edu0", glass="W")
    R(b, 0, "est0", "Stair core", 69, 9, 75, 16, grp="edu0", kind="stair")
    R(b, 0, "esb0", "Storage", 69, 16, 75, 18, "serv", "S", [("S", 74.3, 0.9)], kind="store")
    R(b, 0, "wcM2", "WC men", 75, 0, 78, 6, "serv", "4.7/5.5", [("N", None, 0.9)], kind="wc")
    R(b, 0, "wcW2", "WC women", 78, 0, 81, 6, "serv", "4.7/5.5", [("N", None, 0.9)], kind="wc")
    R(b, 0, "foy", "Foyer + break lounge", 81, 0, 87, 6, "staff", "7.1/7.2", grp="edu0", kind="lounge", glass="S")
    R(b, 0, "wshop", "Farmer workshop", 75, 9, 84, 18, "teach", "4.6", [("S", 80, W)], kind="workshop", win="big")
    R(b, 0, "jan", "Janitor room", 84, 9, 87, 13, "serv", "7.4", [("S", None, 0.9)], kind="store")
    R(b, 0, "wst3", "Storage", 84, 13, 87, 18, "serv", "S", [("W", None, 1.0)], kind="store")
    R(b, 0, "seat", "Conference hall", 87, 6, 96, 18, "conf", "3.1", [("W", 7.5, W)], grp="conf", kind="hall", win="high")
    R(b, 0, "stage", "Stage", 96, 6, 99, 18, "conf", "3.2", grp="conf", kind="stage", win="none", free=True)
    R(b, 0, "chst", "Chair store", 87, 0, 90, 6, "conf", "3.3", [("N", None, W)], kind="store")
    R(b, 0, "tech", "Technical + control room", 90, 0, 94, 6, "conf", "3.4/9.4", [("N", None, 0.9)], kind="single")
    R(b, 0, "back", "Backstage", 94, 0, 99, 6, "conf", "", [("N", 98, 0.9)], kind="change")
    # ---------------------------------------------------------------- laboratory, ground floor
    R(b, 0, "hallG", "Entrance hall", 93, -18, 99, -9, doors=[("W", -13.5, 1.8)], grp="rcore0", glass="NWS", win="none")
    R(b, 0, "hall0", "Entrance hall", 99, -18, 105, -9, grp="rcore0", kind="foyer", win="none", free=True)
    R(b, 0, "cor0", "Corridor", 105, -24, 108, 12, grp="rcore0")
    R(b, 0, "pass", "Passage", 108, -14.5, 117, -12.5, doors=[("E", -13.5, W)], grp="rcore0")
    R(b, 0, "chW", "Changing room women", 99, -21, 105, -18, "staff", "7.5", [("E", None, 0.9)], kind="change")
    R(b, 0, "chM", "Changing room men", 99, -24, 105, -21, "staff", "7.5", [("E", None, 0.9)], kind="change")
    R(b, 0, "plant", "Plant room", 99, -30, 108, -24, "serv", "", [("N", 106.5, W)], kind="tech0")
    R(b, 0, "st0", "Stairs", 99, -9, 105, -2, grp="rcore0", kind="stair")
    R(b, 0, "wcM0", "WC men", 99, -2, 105, 2, "serv", "5.5", [("E", None, 0.9)], kind="wc")
    R(b, 0, "wcW0", "WC women", 99, 2, 105, 6, "serv", "5.5", [("E", None, 0.9)], kind="wc")
    R(b, 0, "chem", "Chemical store", 99, 6, 105, 9, "serv", "5.2", [("E", None, 1.0)], kind="store")
    R(b, 0, "ris0", "Riser + server room", 99, 9, 105, 12, "serv", "9.1", [("E", None, 0.9)], kind="tech0", win="none")
    R(b, 0, "samp", "Sample receiving + prep", 99, 12, 108, 18, "res", "5.2", [("S", 106.5, W)], kind="lab")
    R(b, 0, "labB", "Plant + seed lab", 108, -30, 117, -18, "res", "5.1", [("W", -21.0, W)], kind="lab")
    R(b, 0, "waste", "Waste store", 108, -18, 117, -14.5, "serv", "9.2", [("W", None, 1.0)], kind="waste")
    R(b, 0, "grow", "Growth chambers + seed suite", 108, -12.5, 117, -7, "res", "5.3/5.4", [("W", None, W)], kind="store")
    R(b, 0, "wash", "Wash-up + drying room", 108, -7, 117, -1, "res", "5.2", [("W", None, 1.0)], kind="lab")
    R(b, 0, "instr", "Instrument + balance room", 108, -1, 117, 5, "res", "5.2", [("W", None, 1.0)], kind="lab")
    R(b, 0, "labA", "Soil + water lab", 108, 5, 117, 18, "res", "5.1", [("W", 9.0, W)], kind="lab")
    # ---------------------------------------------------------------- public wing, first floor
    b = "public"
    R(b, 1, "cafe", "Cafe", 22, 0, 33, 18, "pub", "1.4", [("E", 7.5, W), ("W", 9.0, W)], kind="cafe", glass="WS")
    R(b, 1, "lib", "Library", 33, 0, 51, 6, "teach", "4.5", [("N", 41, 1.0)], kind="lib", win="big")
    R(b, 1, "libw", "Library working area", 33, 9, 51, 18, "teach", "4.5", [("S", 41, 1.0)], kind="study", win="big")
    R(b, 1, "lsto", "Storage", 51, 0, 57, 6, "serv", "S", [("N", None, 1.0)], kind="store")
    R(b, 1, "pcor1", "Corridor", 33, 6, 57, 9, doors=[("E", 7.5, W)], grp="pub1", glass="E")
    R(b, 1, "pst1", "Stair core", 51, 9, 57, 14.5, grp="pub1", kind="stair")
    R(b, 1, "psb1", "Store", 51, 14.5, 57, 18, "serv", "S", [("W", 16.2, 0.9)], kind="store")
    # ---------------------------------------------------------------- education, first floor
    b = "lab"
    R(b, 1, "ecor1", "Corridor", 69, 6, 93, 9, doors=[("W", 7.5, W), ("E", 7.5, W)], grp="edu1", glass="WE")
    R(b, 1, "tlab", "Teaching lab", 69, 0, 78, 6, "teach", "4.3", [("N", 72, 1.0)], kind="lab")
    R(b, 1, "prep", "Prep room", 78, 0, 81, 6, "teach", "4.4", [("W", None, 0.9)], kind="store")
    R(b, 1, "wcM3", "WC men", 81, 0, 84, 6, "serv", "4.7/5.5", [("N", None, 0.9)], kind="wc")
    R(b, 1, "wcW3", "WC women", 84, 0, 87, 6, "serv", "4.7/5.5", [("N", None, 0.9)], kind="wc")
    R(b, 1, "slng", "Study lounge", 87, 0, 93, 6, "teach", "4.5", [("S", 90, W)], grp="edu1", kind="lounge", glass="S")
    R(b, 1, "est1", "Stair core", 69, 9, 75, 16, grp="edu1", kind="stair")
    R(b, 1, "esb1", "Store", 69, 16, 75, 18, "serv", "S", [("S", 74.3, 0.9)], kind="store")
    R(b, 1, "clsB", "Classroom B", 75, 9, 84, 18, "teach", "4.1", [("S", 81, 1.0)], kind="class", win="big")
    R(b, 1, "clsA", "Classroom A", 84, 9, 93, 18, "teach", "4.1", [("S", 87, 1.0)], kind="class", win="big")
    # ---------------------------------------------------------------- laboratory, first floor
    R(b, 1, "void", "Void over the entrance hall", 93, -18, 99, -10.5, grp="lng", kind="void", glass="NWS", win="none")
    R(b, 1, "lngA", "Staff lounge + recreation", 99, -18, 117, -12, "staff", "7.1/7.2", [("S", 108.0, W)], grp="lng", kind="lounge", glass="S", win="big")
    R(b, 1, "lngC", "Staff lounge + recreation", 99, -12, 113, -10.5, "staff", "7.1/7.2", grp="lng", win="big", free=True)
    R(b, 1, "lngB", "Staff lounge + recreation", 99, -10.5, 113, -9, "staff", "7.1/7.2", [("W", -9.75, 1.0)], grp="lng", win="big", free=True)
    R(b, 1, "kit", "Staff kitchen", 113, -12, 117, -9, "staff", "7.3", [("W", None, 0.9)], kind="kitchen", win="high")
    R(b, 1, "cor1", "Corridor", 105, -9, 108, 12, grp="lng")
    R(b, 1, "st1", "Stairs", 99, -9, 105, -2, grp="lng", kind="stair")
    R(b, 1, "wcM1", "WC men", 99, -2, 105, 2, "serv", "5.5", [("E", None, 0.9)], kind="wc")
    R(b, 1, "wcW1", "WC women", 99, 2, 105, 6, "serv", "5.5", [("E", None, 0.9)], kind="wc")
    R(b, 1, "dir", "Director", 99, 6, 105, 9, "off", "6.4", [("E", None, 0.9)], kind="single")
    R(b, 1, "lead", "Lead researchers' office", 99, 9, 105, 12, "off", "6.1", [("E", None, 0.9)], kind="single")
    R(b, 1, "osrv", "Office service + archive", 99, 12, 108, 18, "off", "6.12/6.13", [("S", 106.5, 1.0)], kind="store", win="std")
    R(b, 1, "meet", "Meeting room 1", 108, -9, 117, -3, "off", "6.11", [("W", None, 1.0)], kind="table")
    R(b, 1, "meet2", "Meeting room 2", 108, -3, 117, 3, "off", "6.11", [("W", None, 1.0)], kind="table")
    R(b, 1, "roff", "Research office", 108, 3, 117, 10.5, "off", "6.2", [("W", 9.0, 1.0)], kind="office")
    R(b, 1, "admin", "Administration", 108, 10.5, 117, 18, "off", "6.5-6.10", [("W", 11.2, 1.0)], kind="office")


# ====================================================================== geometry from the rooms
SEG = []     # wall runs: fl, ax v (along y at x = c) / h (along x at y = c), a..b,
             # k = (ex / gl / in, thickness, inside, mode f1 / roof / low / fixed)
XW = []      # extra walls: roof infill pieces over the long runs, glass strips in the roof steps, guard rails
PL = []      # roof plates (lvl 0 = over the ground floor tail, 1 = over the first floor, 9 = the ramp)
ST = []      # stair flights
LAND = []    # half landings (x0, y0, x1, y1)
DP = []      # door points (x, y, floor): furniture keeps clear
POSTS = {}   # no structure drawn (kept empty)
dz = lambda x: PUB_DZ if x > X_SPLIT else 0.0
P = lambda x, y: {"x": round(x, 4), "y": round(y, 4)}


def room_at(fl, x, y):
    for r in ROOMS:
        if r["fl"] == fl and r["x0"] < x < r["x1"] and r["y0"] < y < r["y1"]:
            return r
    return None


def covered(x, y):
    """a ground floor point with the first floor (a room, the void, or an open deck) over it"""
    if room_at(1, x, y) is not None:
        return True
    return any(x0 < x < x1 and y0 < y < y1 for _t, x0, y0, x1, y1 in DECKS)


def is_open(a, b):
    return a["key"] in b["open"] or b["key"] in a["open"] or bool(a["grp"] and a["grp"] == b["grp"])


def gen_walls():
    """ONE wall run per straight line piece (Aras 10 Dec 13:31 UTC "draw the walls as a single piece as long as you
    can"): a run ends only where the wall type changes or where the ground floor passes from under the first floor to
    under its own roof (the wall height changes there)"""
    e = 0.01
    for fl in (0, 1):
        RS = [r for r in ROOMS if r["fl"] == fl]
        UP = []
        if fl == 0:
            UP = [(r["x0"], r["y0"], r["x1"], r["y1"]) for r in ROOMS if r["fl"] == 1] + [q[1:] for q in DECKS]
        for ax in ("v", "h"):
            lo_k, hi_k, a_k, b_k = ("x0", "x1", "y0", "y1") if ax == "v" else ("y0", "y1", "x0", "x1")
            for c in sorted(set(round(r[k], 3) for r in RS for k in (lo_k, hi_k))):
                bp = sorted(set(round(r[k], 3) for r in RS if r[lo_k] - 1e-6 <= c <= r[hi_k] + 1e-6 for k in (a_k, b_k)))
                if not bp:
                    continue
                more = set()
                for x0, y0, x1, y1 in UP:
                    lo_, hi_, a_, b_ = (x0, x1, y0, y1) if ax == "v" else (y0, y1, x0, x1)
                    if lo_ - 1e-6 <= c <= hi_ + 1e-6:
                        more.update(round(q, 3) for q in (a_, b_) if bp[0] < q < bp[-1])
                bp = sorted(set(bp) | more)
                run = None
                for a, b in zip(bp, bp[1:]):
                    m = (a + b) / 2.0
                    pl_, ph_ = ((c - e, m), (c + e, m)) if ax == "v" else ((m, c - e), (m, c + e))
                    lo, hi = room_at(fl, *pl_), room_at(fl, *ph_)
                    mode = "roof" if fl == 1 or not (covered(*pl_) or covered(*ph_)) else "f1"
                    k = None
                    if lo is not None and hi is not None:
                        if lo is not hi and not is_open(lo, hi):
                            if set((lo["kind"], hi["kind"])) == set(("stair", "ustore")):
                                k = ("in", 0.10, 0, "low")
                            else:
                                k = ("in", WALL_INT, 0, mode)
                    elif lo is not None or hi is not None:
                        r = lo or hi
                        sd = ("E" if lo else "W") if ax == "v" else ("N" if lo else "S")
                        k = ("gl", GLASS_T, -1 if lo else 1, mode) if sd in r["glass"] else ("ex", 0.40, -1 if lo else 1, mode)
                    if k is None:
                        run = None
                    elif run is not None and run["k"] == k and abs(run["b"] - a) < 1e-6:
                        run["b"] = b
                    else:
                        run = {"fl": fl, "ax": ax, "c": c, "a": a, "b": b, "k": k, "ops": []}
                        SEG.append(run)


def thick_walls():
    for fl, ax, c, a, b, lo, hi in THICK:
        q = [s for s in SEG if s["fl"] == fl and s["ax"] == ax and abs(s["c"] - c) < 1e-6 and s["k"][0] == "in" and s["a"] > a - 1e-6 and s["b"] < b + 1e-6]
        for s in q:
            s["c"], s["k"] = (lo + hi) / 2.0, ("in", hi - lo) + s["k"][2:]
        n_ = sum(s["b"] - s["a"] for s in q)
        log("thick wall at %s %.2f: %.2f m, length %.2f of %.2f m%s" % (ax, c, hi - lo, n_, b - a, "" if n_ > b - a - 0.01 else "  FLAG"))


def thick_clear():
    """clear room rectangles end at the faces of the thick walls"""
    for fl, ax, c, a, b, lo, hi in THICK:
        k, o_ = ("x", "y") if ax == "v" else ("y", "x")
        for r in ROOMS:
            if r["fl"] == fl and min(b, r[o_ + "1"]) - max(a, r[o_ + "0"]) > 0.01:
                if abs(r[k + "0"] - c) < 1e-6:
                    r["c" + k + "0"] = max(r["c" + k + "0"], hi)
                if abs(r[k + "1"] - c) < 1e-6:
                    r["c" + k + "1"] = min(r["c" + k + "1"], lo)
        for r in ROOMS:
            r["area"] = (r["cx1"] - r["cx0"]) * (r["cy1"] - r["cy0"])


def glass_posts():
    """v99: a solid square (outer wall, 0.36) at each end of every glass facade run, the glass between"""
    n = 0
    for s in list(SEG):
        if s["k"][0] != "gl" or s["b"] - s["a"] < 0.36 * 2 + 1.5:
            continue
        k_ex = ("ex", 0.40) + s["k"][2:]
        for a_, b_ in ((s["a"], s["a"] + 0.36), (s["b"] - 0.36, s["b"])):
            SEG.append({"fl": s["fl"], "ax": s["ax"], "c": s["c"], "a": a_, "b": b_, "k": k_ex, "ops": [], "post": True})
            n += 1
        s["a"], s["b"] = s["a"] + 0.36, s["b"] - 0.36
    log("glass spans: %d square end posts (0.36) added, one glass between them" % n)


def seg_on(fl, ax, c, p, half=0.0):
    for s in SEG:
        if s["fl"] == fl and s["ax"] == ax and abs(s["c"] - c) < 1e-6 and s["a"] + half - 1e-6 <= p <= s["b"] - half + 1e-6:
            return s
    return None


def side_line(r, sd):
    """(axis, line coordinate, low end, high end) of one side of a room"""
    if sd in "EW":
        return "v", (r["x1"] if sd == "E" else r["x0"]), r["y0"], r["y1"]
    return "h", (r["y1"] if sd == "N" else r["y0"]), r["x0"], r["x1"]


DOORM = {}      # (floor, wall axis, wall line, position) -> (side of its room the door is on, corner at the low end)
SLIDE = set()   # (floor, wall axis, wall line, position) of the mid-wall / wide / lift doors = sliding doors


def mrg(r, sd, c, q, sg):
    v, u = c + (0.5 if sd in "WS" else -0.5), q + sg * 0.05
    return 0.25 if room_at(r["fl"], *((v, u) if sd in "EW" else (u, v))) else 0.5


def gen_openings():
    """door rule of v43-v45 (corner = hinged, mid-wall or wider than 1.00 m = sliding); v51: a 1.60 m door is 2.40 m
    high (Aras 13:12 UTC "a 160x240 door at worst"), the door of a store under a half landing 1.70 m"""
    nd = nw = 0
    for r in ROOMS:
        fl = r["fl"]
        for dd in r["doors"]:
            sd, pos, w = dd[0], dd[1], dd[2]
            ax, c, lo, hi = side_line(r, sd)
            p = (lo + hi) / 2.0 if pos is None else pos
            slide = len(dd) > 3 or w > 1.0 + 1e-6
            if not slide:
                cl, ch = lo + mrg(r, sd, c, lo, -1) + w / 2.0, hi - mrg(r, sd, c, hi, 1) - w / 2.0
                if ch - cl >= 0.6:
                    if pos is None or min(abs(p - cl), abs(p - ch)) <= 1.5:
                        for q in ([cl, ch] if pos is None else sorted((cl, ch), key=lambda q_: abs(q_ - p))):
                            if seg_on(fl, ax, c, q, w / 2.0 + 0.08) is not None:
                                p = q
                                break
                        else:
                            slide = True
                    else:
                        slide = True
            s = seg_on(fl, ax, c, p, w / 2.0 + 0.08)
            if s is None:
                log("FLAG door %.2f m of %s (floor %d, %s side at %.2f) finds no wall run that takes it: left out" % (
                    w, r["name"], fl, sd, p))
                continue
            h = 1.7 if s["k"][3] == "low" else 2.4 if abs(w - 1.6) < 1e-6 else 2.1
            s["ops"].append(("door", p, w, h, 0.0))
            key = (fl, ax, round(c, 3), round(p, 3))
            if slide:
                SLIDE.add(key)
            DOORM[key] = (sd, p - lo <= hi - p)
            DP.append(((c, p) if ax == "v" else (p, c)) + (fl,))
            nd += 1
    # v52 (Aras 10 Dec 14:13 UTC "Folding walls would drawn as a wall than you'd be placing folding doors")
    for f_, ax, c, a, b in FOLDW:
        lo, hi = a + 0.15, b - 0.35
        n = max(1, int((hi - lo) / (FOLD_W + 0.15)))
        for i in range(n):
            p = lo + (hi - lo) * (i + 0.5) / n
            s = seg_on(f_, ax, c, p, FOLD_W / 2.0 + 0.05)
            if s is None:
                log("FLAG folding door at %s %.2f / %.2f (floor %d) finds no wall run: left out" % (ax, c, p, f_))
                continue
            s["ops"].append(("fold", p, FOLD_W, FOLD_H, 0.0))
            DP.append(((c, p) if ax == "v" else (p, c)) + (f_,))
    WIN = {"std": (2.4, 1.5, 0.9, 0.1), "big": (2.4, 1.5, 0.9, 0.1), "high": (2.4, 0.9, 1.5, 0.1)}   # v84 bands: max panel w, h, sill, gap
    for s in SEG:
        if s["k"][0] != "ex" or s["k"][3] == "low":
            continue
        for r in ROOMS:
            if r["fl"] != s["fl"] or r["win"] == "none":
                continue
            for sd in "NSEW":
                ax, c, lo, hi = side_line(r, sd)
                if ax != s["ax"] or abs(c - s["c"]) > 1e-6:
                    continue
                if sd in BLANK.get(r["key"], ""):
                    continue
                w, h, sill, gap = WIN[r["win"]]
                if r["win"] != "high" and min(r["x1"] - r["x0"], r["y1"] - r["y0"]) > 3.9:   # (not under a 2.70 ceiling)
                    # v52 daylight rule: head = room depth / DAY_K where the wall allows it
                    depth = (r["x1"] - r["x0"]) if ax == "v" else (r["y1"] - r["y0"])
                    head = min(HEAD_F1 if s["k"][3] == "f1" else HEAD_ROOF, depth / DAY_K)
                    if depth / DAY_K > max(head, sill + h) + 0.05:
                        DEEP[r["key"]] = (depth, max(head, sill + h))
                u0, u1 = max(s["a"], lo) + 0.40, min(s["b"], hi) - 0.40     # v99: square end posts = wall thickness
                if u1 - u0 < 1.5:
                    continue
                # v85: ONE window over the whole run, split only by the doors in it
                cuts = sorted((o[1] - o[2] / 2.0 - 0.3, o[1] + o[2] / 2.0 + 0.3) for o in s["ops"] if o[0] != "window")
                runs, a_ = [], u0
                for c0_, c1_ in cuts:
                    if c1_ <= a_ or c0_ >= u1:
                        continue
                    if c0_ - a_ >= 1.5:                  # v99: no small panes
                        runs.append((a_, c0_))
                    a_ = max(a_, c1_)
                if u1 - a_ >= 1.5:
                    runs.append((a_, u1))
                for r0_, r1_ in runs:
                    s["ops"].append(("window", (r0_ + r1_) / 2.0, r1_ - r0_, h, sill))
                    nw += 1
    return nd, nw


def clear_rects():
    """inside faces of each room (zone outline): 0.27 inside an outer wall line, half an inner wall, 0.06 at glass"""
    for r in ROOMS:
        ins = {}
        for sd in "NSEW":
            ax, c, lo, hi = side_line(r, sd)
            # v69 (Aras 10 Dec 21:41 UTC "nothing should overlap anywhere only exception is using SEO"): the zone stops
            # at the wall FACE: 0.36 inside an outer wall line (v58: the whole wall lies inside the line; was 0.27), the
            # full thickness of a wall with its outside face on the line (glass), half of a centred wall; the side is
            # read every 1.5 m and the deepest wall counts (the cafe zone ran over the kitchen wall on y 9)
            ins[sd] = 0.0
            n_q = max(1, int(round((hi - lo) / 1.5)))
            for q in [(i + 0.5) / n_q for i in range(n_q)]:
                s = seg_on(r["fl"], ax, c, lo + q * (hi - lo))
                if s is not None:
                    ins[sd] = max(ins[sd], EXT_IN if s["k"][0] == "ex" else s["k"][1] if s["k"][2] else s["k"][1] / 2.0)
        r["cx0"], r["cx1"] = r["x0"] + ins["W"], r["x1"] - ins["E"]
        r["cy0"], r["cy1"] = r["y0"] + ins["S"], r["y1"] - ins["N"]
        r["area"] = (r["cx1"] - r["cx0"]) * (r["cy1"] - r["cy0"])
        lw = sorted((r["cx1"] - r["cx0"], r["cy1"] - r["cy0"]))
        r["minside"], r["ratio"] = lw[0], lw[1] / lw[0]
        r["ceil"] = (r["cat"] != "circ" and r["kind"] not in ("atrium", "hall", "exh", "stair", "lift", "ustore", "void", "")
                     and (lw[0] < 3.6 or r["area"] < 16.0))


# ---------------------------------------------------------------------- roofs: plates only, no structure
def plate(x0, y0, x1, y1, ax, c0, z0, c1, z1, tag, lvl, gl=False, hole=None, poly=None):
    """one roof plane piece over a rectangle: underside z0 on the line ax = c0 and z1 on ax = c1 (ax x: tilts along x);
    v60: hole = a rectangle (x0, y0, x1, y1) cut out of it; v62: poly = its outline when it is not the rectangle"""
    if x1 - x0 > 0.05 and y1 - y0 > 0.05:
        PL.append({"x0": x0, "y0": y0, "x1": x1, "y1": y1, "ax": ax, "c0": c0, "z0": z0, "c1": c1, "z1": z1, "tag": tag,
                   "lvl": lvl, "gl": gl, "hole": hole, "poly": poly})


def plane(x0, y0, x1, y1, ax, c0, z0, c1, z1, tag, lvl, ribs=()):
    """a roof plane; ribs = bands (lo, hi) across the tilt axis that are GLASS plates (skylight ribbons); v52: several"""
    lo_, hi_ = (x0, x1) if ax == "y" else (y0, y1)
    cut = [lo_]
    for r0, r1 in sorted(q for q in ribs if q):
        if cut[-1] + 0.05 < r0 and r1 < hi_ - 0.05:
            cut += [r0, r1]
    cut.append(hi_)
    for i in range(len(cut) - 1):
        gl = i % 2 == 1
        if ax == "y":
            plate(cut[i], y0, cut[i + 1], y1, ax, c0, z0, c1, z1, tag + (" skylight" if gl else ""), lvl, gl)
        else:
            plate(x0, cut[i], x1, cut[i + 1], ax, c0, z0, c1, z1, tag + (" skylight" if gl else ""), lvl, gl)


def facet(pts, tag, lvl, sky=None):
    """v70: one roof plane through three points (x, y, underside z), tilting in ANY direction; its outline is the
    triangle. Stored like a plate, plus "abc" (z = a x + b y + c)"""
    (xa, ya, za), (xb, yb, zb), (xc, yc, zc) = pts[:3]      # v73: any outline, the plane from its first 3 points
    det = (xb - xa) * (yc - ya) - (xc - xa) * (yb - ya)
    a = ((zb - za) * (yc - ya) - (zc - za) * (yb - ya)) / det
    b = ((xb - xa) * (zc - za) - (xc - xa) * (zb - za)) / det
    zs = [q[2] for q in pts]
    PL.append({"x0": min(q[0] for q in pts), "y0": min(q[1] for q in pts), "x1": max(q[0] for q in pts),
               "y1": max(q[1] for q in pts), "ax": "x", "c0": 0.0, "z0": min(zs), "c1": 1.0, "z1": max(zs), "tag": tag,
               "lvl": lvl, "gl": False, "hole": None, "poly": [(q[0], q[1]) for q in pts],
               "abc": (a, b, za - a * xa - b * ya), "zlow": min(pts, key=lambda q: q[2])})
    if isinstance(sky, tuple):      # v72: glass RIBBON along one fold: ("rib", edge index, offset from the fold, width)
        _r, e, off, wid = sky
        A, B, C = pts[e], pts[(e + 1) % 3], pts[(e + 2) % 3]
        h = abs((B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0])) / math.hypot(B[0] - A[0], B[1] - A[1])
        pt = lambda s, t: tuple((1.0 - s) * (A[k] + t * (B[k] - A[k])) + s * C[k] for k in range(3))
        sp = [pt(off / h, 0.12), pt(off / h, 0.88), pt((off + wid) / h, 0.88), pt((off + wid) / h, 0.12)]
        par = PL[-1]
        par["hole_poly"] = [(q[0], q[1]) for q in sp]
        PL.append(dict(par, x0=min(q[0] for q in sp), y0=min(q[1] for q in sp), x1=max(q[0] for q in sp),
                       y1=max(q[1] for q in sp), z0=min(q[2] for q in sp), z1=max(q[2] for q in sp), tag=tag + " glass ribbon",
                       gl=True, poly=par["hole_poly"], zlow=min(sp, key=lambda q: q[2]), hole_poly=None))
    elif sky:   # v71: triangular skylight = the same triangle scaled about its centre: a hole + a glass plate in the plane
        cx, cy, cz = [sum(q[k] for q in pts) / 3.0 for k in range(3)]
        sp = [(cx + sky * (q[0] - cx), cy + sky * (q[1] - cy), cz + sky * (q[2] - cz)) for q in pts]
        PL[-1]["hole_poly"] = [(q[0], q[1]) for q in sp]
        facet(sp, tag + " skylight", lvl)
        PL[-1]["gl"] = True


def in_facet(p, x, y, tol=1e-6):
    """the point lies in the facet's outline (edges count). v73: any outline, also an L (ray casting + edge distance);
    tol > 0.001 = only 'near': inside the outline's box widened by 0.5 m"""
    if tol > 1e-3:
        return p["x0"] - 0.5 <= x <= p["x1"] + 0.5 and p["y0"] - 0.5 <= y <= p["y1"] + 0.5
    q = p["poly"]
    n, ins = len(q), False
    for i in range(n):
        (x1, y1), (x2, y2) = q[i], q[(i + 1) % n]
        dx, dy = x2 - x1, y2 - y1
        t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy)))
        if math.hypot(x - x1 - t * dx, y - y1 - t * dy) < 0.01:
            return True
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * dx / dy:
            ins = not ins
    return ins


def zpl(p, x, y):
    if p.get("abc"):
        return p["abc"][0] * x + p["abc"][1] * y + p["abc"][2]
    c = x if p["ax"] == "x" else y
    return p["z0"] + (p["z1"] - p["z0"]) * (c - p["c0"]) / (p["c1"] - p["c0"])


def under(x, y, lvl):
    """lowest roof underside of that level over a point (floor 0.00 = 0); None where no plate is"""
    zs = [zpl(p, x, y) for p in PL if (p["lvl"] == lvl or (lvl == 0 and p["lvl"] == 1 and p.get("abc"))) and p["x0"] - 1e-6 <= x <= p["x1"] + 1e-6
          and p["y0"] - 1e-6 <= y <= p["y1"] + 1e-6
          and not (p.get("hole") and p["hole"][0] < x < p["hole"][2] and p["hole"][1] < y < p["hole"][3])
          and (not p.get("abc") or in_facet(p, x, y))]
    return min(zs) if zs else None


def _chain(a, b, z_first, zv):
    """fold lines every GRID from a towards b (+ the end b) and the underside on each: alternating ridge / valley"""
    zr = zv + S10 * GRID
    sg = 1.0 if b > a else -1.0
    q = [a + sg * GRID * k for k in range(int(abs(b - a) / GRID + 1e-6) + 1)]
    z = [z_first if k % 2 == 0 else (zv + zr - z_first) for k in range(len(q))]
    if abs(q[-1] - b) > 1e-6:
        z.append(z[-1] + (S10 if z[-1] < zr - 1e-6 else -S10) * abs(b - q[-1]))
        q.append(b)
    return q, z


# main roof (DESIGN, Claude): underside along x on the line y = 9; N6_CS = rise per m towards the river; west of N6_XK the
# river eave runs on y -4.8, east of it (laboratory) on y -20.4. Highest over the middle of the entrance atrium (x 63).
N6_RP = [(8.0, 8.8), (33.0, 7.2), (63.0, 10.0), (84.0, 7.2), (99.0, 8.7), (108.0, 8.0), (121.0, 8.8)]
N6_CS, N6_XK, N6_VH = 0.04, 90.6, 1.6
VCOL, YPOST = [], []      # V column arms (foot x, y, head x, y, head z) / plain posts (x, y)
# people: (library part, x, y, floor)
N6_PEOPLE = [("Man Walking", 60.5, 5.0, 0), ("Woman Walking", 64.0, 12.0, 0), ("Woman Waiting", 66.5, 3.5, 0), ("Man Hands in Pockets", 59.5, 14.5, 0),
             ("Woman Hurrying", 50.0, -2.0, 0), ("Man Walking", 72.0, -6.5, 0), ("Man Waiting", 41.5, -1.5, 0), ("Woman Waving", 90.0, -13.5, 0),
             ("Woman Walking", 48.0, 21.5, 0), ("Man Hands in Pockets", 66.0, 21.5, 0), ("Man Walking", 101.0, 21.5, 0), ("Man Walking", 120.0, -12.5, 0),
             ("Woman Walking", 60.5, 7.5, 1), ("Man Waiting", 66.0, 7.2, 1), ("Woman Waiting", 91.0, -1.5, 1), ("Man Hands in Pockets", 96.0, -4.0, 1),
             ("Woman Hurrying", 95.5, -7.5, 1)]


def n6_zroof(x, y):
    for (x0, z0), (x1, z1) in zip(N6_RP, N6_RP[1:]):
        if x0 - 1e-9 <= x <= x1 + 1e-9:
            return z0 + (z1 - z0) * (x - x0) / (x1 - x0) + N6_CS * (9.0 - y)
    return None


def roofs():
    """ONE folded roof over the whole building: planes between the fold lines of N6_RP, each one roof element, eaves 2.4 m
    (4.8 m on the river side west of the laboratory), 4 m at both ends; V columns (round timber) about one per 6 m bay"""
    for i in range(len(N6_RP) - 1):
        xa, xb = N6_RP[i][0], N6_RP[i + 1][0]
        if xb <= N6_XK:
            o = [(xa, -4.8), (xb, -4.8), (xb, 20.4), (xa, 20.4)]
        elif xa >= N6_XK:
            o = [(xa, -20.4), (xb, -20.4), (xb, 20.4), (xa, 20.4)]
        else:
            o = [(N6_XK, -20.4), (xb, -20.4), (xb, 20.4), (xa, 20.4), (xa, -4.8), (N6_XK, -4.8)]
        zf = lambda x, y, i=i: N6_RP[i][1] + (N6_RP[i + 1][1] - N6_RP[i][1]) * (x - N6_RP[i][0]) / (N6_RP[i + 1][0] - N6_RP[i][0]) + N6_CS * (9.0 - y)
        facet([(x, y, zf(x, y)) for x, y in o], "main roof plane %d (x %.0f..%.0f)" % (i + 1, xa, xb), 1)

    def vcol(fx, fy, ox, oy, half=N6_VH):
        ax_, ay_ = (1.0, 0.0) if ox == 0 else (0.0, 1.0)             # along the facade
        for sg in (-1.0, 1.0):
            hx, hy = fx + ox + sg * half * ax_, fy + oy + sg * half * ay_
            VCOL.append((fx, fy, hx, hy, n6_zroof(hx, hy)))
    for x in list(range(15, 58, 6)) + list(range(69, 112, 6)):          # park side, none in the atrium entrance (x 63)
        vcol(x, 19.0, 0, 1.0)
    for x in (15, 21, 27, 39, 45, 51, 57, 69, 75, 81, 87):              # river side, none at the exhibition door (x 32.5) and in the atrium
        vcol(x, -3.6, 0, -0.8)
    for y in (15, 9, 3, -3, -9, -16):                                   # laboratory end; the door stands at y -13.5
        vcol(118.0, y, 1.0, 0)
    for y in (3, 15):                                                   # exhibition end; the door stands at y 9
        vcol(11.0, y, -1.0, 0)
    for y in (-8, -16):                                                 # beside the laboratory entrance (door y -13.5)
        vcol(92.0, y, -1.0, 0)
    corner_ws()


# v88 corner W supports (DESIGN sizes, mine)
CW_S, CW_G, CW_IN, CW_MID = 3.6, 1.0, 0.4, 0.25    # outer head along the edge / foot in from the edge / head inset / middle head off the corner


def corner_ws():
    """v88 (Aras 12 Dec 18:46-18:47 UTC): a W (two V columns, middle arms meeting under the corner) on every outer
    roof corner. See the header. Adds to VCOL; one log line per corner + a total"""
    def pip(x, y, poly):
        c = False
        for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
            if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
                c = not c
        return c

    def inside(x, y, poly, m):
        return pip(x, y, poly) and all(pip(x + dx, y + dy, poly) for dx, dy in ((m, 0), (-m, 0), (0, m), (0, -m)))
    xk, xa, xb = N6_XK, N6_RP[0][0], N6_RP[-1][0]
    MAIN = [(xk, -20.4), (xb, -20.4), (xb, 20.4), (xa, 20.4), (xa, -4.8), (xk, -4.8)]
    big = [(CW_S, CW_G), (CW_S * 2.0 / 3.0, CW_G * 0.8)]
    # (name, corner, u = along edge A into the roof, v = along edge B into the roof, roof outline, z of the underside,
    #  lower roofs the arms must not pass through, sizes)
    CORN = [("NW", (xa, 20.4), (0, -1), (1, 0), MAIN, n6_zroof, [], big),
            ("SW", (xa, -4.8), (0, 1), (1, 0), MAIN, n6_zroof, [], big),
            ("S knee", (xk, -20.4), (0, 1), (1, 0), MAIN, n6_zroof, [], big),
            ("SE", (xb, -20.4), (0, 1), (-1, 0), MAIN, n6_zroof, [], big),
            ("NE", (xb, 20.4), (0, -1), (-1, 0), MAIN, n6_zroof, [], big)]
    ground = [(r["fl"], (r["x0"], r["y0"], r["x1"], r["y1"])) for r in ROOMS]
    ground += [(f_, (x0, y0, x1, y1)) for _n, f_, x0, y0, x1, y1, _k in OUTSEAT]
    decks = [(x0, y0, x1, y1) for _n, x0, y0, x1, y1 in DECKS + F1SLAB]

    def inr(x, y, rc, m):
        return rc[0] - m < x < rc[2] + m and rc[1] - m < y < rc[3] + m

    def pts(a):
        (fx, fy, hx, hy, hz) = a
        return [(fx + (hx - fx) * k / 30.0, fy + (hy - fy) * k / 30.0, hz * k / 30.0) for k in range(31)]

    def dist(a, b):
        return min(math.sqrt((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 + (p[2] - q[2]) ** 2) for p in pts(a) for q in pts(b))
    others = list(VCOL) + [(x_, y_, x_, y_, FLOOR_H - SLAB_T) for x_, y_ in YPOST]
    clr = POST_D + 0.10
    n_ok = 0
    for name, (kx, ky), u, v, poly, zf, below, sizes in CORN:
        hm = (kx + CW_IN * (u[0] + v[0]), ky + CW_IN * (u[1] + v[1]))
        add = lambda p, d, t: (p[0] + d[0] * t, p[1] + d[1] * t)
        tries = []
        for s_, g_ in sizes:
            f1 = add(add(hm, u, s_ / 2.0), v, g_)
            f2 = add(add(hm, v, s_ / 2.0), u, g_)
            tries.append(("corner W %.1f m" % s_, [(f1, add(hm, u, s_)), (f1, add(hm, u, CW_MID)), (f2, add(hm, v, CW_MID)), (f2, add(hm, v, s_))]))
        s_, g_ = sizes[0]
        for lab, e, n in (("W along edge A", u, v), ("W along edge B", v, u)):
            f1 = add(add(hm, e, s_ / 2.0), n, g_)
            f2 = add(add(hm, e, 1.5 * s_), n, g_)
            tries.append((lab, [(f1, hm), (f1, add(hm, e, s_ - CW_MID)), (f2, add(hm, e, s_ + CW_MID)), (f2, add(hm, e, 2.0 * s_))]))
        done, why = None, []
        for lab, arms in tries:
            arm5 = []
            bad = ""
            for (fx, fy), (hx, hy) in arms:
                hz = zf(hx, hy)
                if hz is None or not inside(hx, hy, poly, 0.25):
                    bad = "head off the roof"
                    break
                arm5.append((fx, fy, hx, hy, hz))
            for a in arm5:
                if bad:
                    break
                for x, y, z in pts(a):
                    fl = 0 if z < FLOOR_H - 0.3 else 1
                    if any(f_ == fl and inr(x, y, rc, 0.20) for f_, rc in ground):
                        bad = "in a room or seating area"
                    elif FLOOR_H - 0.6 < z < FLOOR_H + 0.3 and any(inr(x, y, rc, 0.15) for rc in decks):
                        bad = "through a deck"
                    elif z > 2.0 and any(pip(x, y, b_) for b_ in below):
                        bad = "through a lower roof"
                    if bad:
                        break
            if not bad:
                for i, a in enumerate(arm5):
                    for b in others + arm5[i + 1:]:
                        if (b[0], b[1]) == (a[0], a[1]):
                            continue                  # two arms of one V share their foot
                        if dist(a, b) < clr:
                            bad = "too close to another column"
                            break
                    if bad:
                        break
            if bad:
                why.append("%s: %s" % (lab, bad))
                continue
            done = (lab, arm5)
            break
        if done:
            VCOL.extend(done[1])
            others.extend(done[1])
            n_ok += 1
            log("corner W %s: %s, feet (%.2f, %.2f) + (%.2f, %.2f), heads z %.2f..%.2f" % (
                name, done[0], done[1][0][0], done[1][0][1], done[1][2][0], done[1][2][1],
                min(a[4] for a in done[1]), max(a[4] for a in done[1])))
        else:
            log("FLAG corner W %s not made (%s)" % (name, "; ".join(why)))
    log("corner W supports: %d of %d roof corners%s" % (n_ok, len(CORN), "" if n_ok == len(CORN) else "  FLAG"))


def wall_tops():
    """heights (absolute, floor 0.00 = 0). Under the first floor: outer + glass walls 4.00, inner 3.70. Under a roof:
    the long run is LEVEL at the lowest underside on its line; over it one infill piece per roof plane that rises
    along the run (raised 0.3 m over the plane and trimmed to that ONE plate)"""
    n_f1 = n_roof = 0
    for s in SEG:
        fl, mode = s["fl"], s["k"][3]
        s["trim"] = []
        if mode == "low":
            s["top"] = FLOOR_H / 2.0 - 0.2
            continue
        if mode == "f1":
            over_ = any((x0 + 0.01 < s["c"] < x1 - 0.01 and y0 < (s["a"] + s["b"]) / 2.0 < y1) if s["ax"] == "v" else
                        (y0 + 0.01 < s["c"] < y1 - 0.01 and x0 < (s["a"] + s["b"]) / 2.0 < x1) for _t, x0, y0, x1, y1 in F1SLAB + DECKS)
            # v122: 3.70 only under a passing slab; full height for the inner back wall of a stair well (the slab stops behind it)
            m_ = (s["a"] + s["b"]) / 2.0
            near_ = any((x0 - 0.05 < s["c"] < x1 + 0.05 and y0 <= m_ <= y1) if s["ax"] == "v" else
                        (y0 - 0.05 < s["c"] < y1 + 0.05 and x0 <= m_ <= x1) for _t, x0, y0, x1, y1 in F1SLAB + DECKS)
            s["top"] = FLOOR_H if not over_ and (s["k"][0] in ("ex", "gl") or not near_) else FLOOR_H - SLAB_T
            n_f1 += 1
            continue
        n_roof += 1
        # v70: a run under the FACETED roof: level at the lowest underside on its line, over it ONE piece up to the
        # highest, cut by a SubtractionUpwards link to every facet over it (glass on the outer walls: a zig-zag band
        # of glass between the level wall and the folded roof edge)
        xy = (lambda t: (s["c"], t)) if s["ax"] == "v" else (lambda t: (t, s["c"]))
        # v111: the lowest underside over the whole wall thickness, not only over the line
        offs = (0.0, s["k"][2] * s["k"][1]) if s["k"][2] else (-s["k"][1] / 2.0, 0.0, s["k"][1] / 2.0)
        def und(t, s=s, offs=offs, fl=fl):
            q = [under(s["c"] + o_, t, fl) if s["ax"] == "v" else under(t, s["c"] + o_, fl) for o_ in offs]
            q = [z_ for z_ in q if z_ is not None]
            return min(q) if q else None
        n_t = max(2, int((s["b"] - s["a"]) / 0.25))
        ts = [s["a"] + 0.02 + (s["b"] - s["a"] - 0.04) * k / n_t for k in range(n_t + 1)]
        fac = [i for i, p in enumerate(PL) if fl <= p["lvl"] <= 1 and p.get("abc")]
        hit = [t for t in ts if any(in_facet(PL[i], *xy(t)) for i in fac)]
        if len(hit) > 0.5 * len(ts):
            zs = [und(t) for t in ts]
            if any(z_ is None for z_ in zs):
                log("FLAG wall run %s at %.2f (%.2f..%.2f, floor %d) has only partly a roof over it" % (
                    s["ax"], s["c"], s["a"], s["b"], fl))
            zs = [z_ for z_ in zs if z_ is not None]
            s["top"] = min(zs)
            if max(zs) > s["top"] + 0.03:
                near = [i for i in fac if any(in_facet(PL[i], *xy(t), tol=0.5 * math.hypot(PL[i]["x1"] - PL[i]["x0"],
                                                                                           PL[i]["y1"] - PL[i]["y0"])) for t in ts)]
                XW.append({"fl": fl, "ax": s["ax"], "c": s["c"], "a": s["a"], "b": s["b"],
                           "k": s["k"][:3] + ("infill",), "ops": [],      # v74: SOLID, the walls rise to the roof
                           # the tail pieces end inside the body wall on y -18, where no facet lies over them: they
                           # stop at the highest underside (first run: the uncut ends stood 0.3 m into the floor above)
                           "z0": s["top"], "top": max(zs), "exp": max(zs), "seo": near, "tag": "roof infill"})
            continue
        over = []
        for i, p in enumerate(PL):
            if p["lvl"] != fl or p.get("abc"):
                continue
            lo, hi, c0, c1 = (p["y0"], p["y1"], p["x0"], p["x1"]) if s["ax"] == "v" else (p["x0"], p["x1"], p["y0"], p["y1"])
            if c0 - 0.05 <= s["c"] <= c1 + 0.05 and min(hi, s["b"]) - max(lo, s["a"]) > 0.05:
                over.append((i, max(lo, s["a"]), min(hi, s["b"])))
        pts = set([s["a"] + 0.02, s["b"] - 0.02, (s["a"] + s["b"]) / 2.0])
        for _i, lo, hi in over:
            pts.update((lo + 0.001, hi - 0.001))
        zs = [und(t) for t in sorted(pts)]
        if any(z_ is None for z_ in zs):
            log("FLAG wall run %s at %.2f (%.2f..%.2f, floor %d) has %s roof over it" % (
                s["ax"], s["c"], s["a"], s["b"], fl, "no" if all(z_ is None for z_ in zs) else "only partly a"))
        zs = [z_ for z_ in zs if z_ is not None]
        s["top"] = min(zs) if zs else fl * FLOOR_H + 3.0
        for i, lo, hi in over:
            p = PL[i]
            if (p["ax"] == "y") != (s["ax"] == "v") or hi - lo < 0.25:
                continue                                  # the plane does not rise along this run
            zmax = max(zpl(p, lo, lo), zpl(p, hi, hi))
            if zmax > s["top"] + 0.03:
                # v53 R8: on the public body the triangles over the outer walls are glass
                pub_gl = s["k"][0] == "ex" and (s["c"] if s["ax"] == "v" else s["a"]) > X_SPLIT
                if pub_gl:      # v93: glass only over public rooms, solid over WCs, stores, kitchen, first aid, staff
                    m_ = (lo + hi) / 2.0
                    q_ = (s["c"] + s["k"][2] * 0.05, m_) if s["ax"] == "v" else (m_, s["c"] + s["k"][2] * 0.05)
                    rq_ = room_at(fl, *q_)
                    sd_ = ("E" if s["k"][2] < 0 else "W") if s["ax"] == "v" else ("N" if s["k"][2] < 0 else "S")
                    pub_gl = bool(rq_) and sd_ in rq_["glass"]     # v95: glass only over a glass facade side
                XW.append({"fl": fl, "ax": s["ax"], "c": s["c"], "a": lo, "b": hi,
                           "k": (("gl", GLASS_T, s["k"][2]) if pub_gl else s["k"][:3]) + ("infill",), "ops": [],
                           "z0": s["top"], "top": zmax + 0.3, "exp": zmax, "trim": [i], "tag": "roof infill"})
    def floor1(x, y):
        return any(x0 < x < x1 and y0 < y < y1 for _t, x0, y0, x1, y1 in F1SLAB + DECKS)
    for ax, c, a, b in RAILS:
        # v59 (Aras 19:28 UTC "this goes for everything"): a rail on a floor edge keeps its outside face on the edge
        m_ = (a + b) / 2.0
        lo_, hi_ = (floor1(c - 0.05, m_), floor1(c + 0.05, m_)) if ax == "v" else (floor1(m_, c - 0.05), floor1(m_, c + 0.05))
        XW.append({"fl": 1, "ax": ax, "c": c, "a": a, "b": b, "k": ("in", 0.10, 0 if lo_ == hi_ else (-1 if lo_ else 1), "fixed"), "ops": [],
                   "z0": FLOOR_H, "top": FLOOR_H + RAIL_H, "tag": "guard rail"})
    return n_f1, n_roof


# ---------------------------------------------------------------------- stairs
def flight(tag, ax, lat, s_a, s_b, z):
    """one flight of N_RISE risers from s_a to s_b along ax at the lateral coordinate lat (its centre line), starting
    at the absolute height z. CreateStairs lays the flight to the RIGHT of the baseline (laptop, 7 Dec): the baseline
    is the centre line moved FLIGHT_W / 2 to the left of a -> b"""
    a = (s_a, lat) if ax == "x" else (lat, s_a)
    b = (s_b, lat) if ax == "x" else (lat, s_b)
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    lx, ly = -(b[1] - a[1]) / L * FLIGHT_W / 2.0, (b[0] - a[0]) / L * FLIGHT_W / 2.0
    ST.append({"baseLinePoints": [P(a[0] + lx, a[1] + ly), P(b[0] + lx, b[1] + ly)], "zCoordinate": round(z + dz(a[0]), 4),
               "floorIndex": 0, "totalHeight": FLOOR_H / 2.0, "flightWidth": FLIGHT_W, "stepNum": N_RISE,
               "riserHeight": RISER, "treadDepth": TREAD, "_tag": tag})


def ustair(tag, lx0, ly0, opens, side, fw):
    """Aras's stair round a lift shaft (low corner lx0, ly0): U baseline = three sides of the shaft, walked clockwise, the
    open side (lift door, first and last step) facing opens; the flights (width fw) lie outside the baseline. Riser count and
    landings come from the Stair defaults of the file (his stair)"""
    x1, y1 = lx0 + side, ly0 + side
    pts = {"S": [(lx0, ly0), (lx0, y1), (x1, y1), (x1, ly0)], "E": [(x1, ly0), (lx0, ly0), (lx0, y1), (x1, y1)]}[opens]
    ST.append({"baseLinePoints": [P(*q) for q in pts], "zCoordinate": round(dz(lx0), 4), "floorIndex": 0,
               "totalHeight": FLOOR_H, "flightWidth": fw, "_tag": tag,
               "_box": (lx0 - fw, ly0 if opens == "S" else ly0 - fw, x1 if opens == "E" else x1 + fw, y1 + fw)})


def stairs():
    for tag, lx0, ly0, opens, side, fw in CORES:
        ustair(tag + " stair", lx0, ly0, opens, side, fw)
        x1, y1, h_ = lx0 + side, ly0 + side, SHAFT_T / 2.0
        W_, E_, S_, N_ = ("v", lx0 + h_, ly0, y1), ("v", x1 - h_, ly0, y1), ("h", ly0 + h_, lx0, x1), ("h", y1 - h_, lx0, x1)
        front = S_ if opens == "S" else E_
        for fl in (0, 1):
            for w_ in (W_, E_, S_, N_):
                mid = (w_[2] + w_[3]) / 2.0
                ops = []
                if w_ is front:
                    ops = [("door", mid, 1.0, 2.1, 0.0)]
                    SLIDE.add((fl, w_[0], round(w_[1], 3), round(mid, 3)))
                    DP.append(((w_[1], mid) if w_[0] == "v" else (mid, w_[1])) + (fl,))
                XW.append({"fl": fl, "ax": w_[0], "c": w_[1], "a": w_[2], "b": w_[3], "k": ("in", SHAFT_T, 0, "fixed"), "ops": ops,
                           "z0": fl * FLOOR_H, "top": (fl + 1) * FLOOR_H, "tag": "lift shaft wall"})
        # the library lift, as large as the inside of the shaft
        a_ = side - 2 * SHAFT_T - 0.02
        keep, PART_FP["Elevator"] = PART_FP["Elevator"], ("k", a_, a_, PART_FP["Elevator"][3])
        e_ = put("Elevator", (lx0 + x1) / 2.0, (ly0 + y1) / 2.0, 270.0 if opens == "S" else 0.0, round(dz(lx0), 4))
        PART_FP["Elevator"] = keep
        e_["floorIndex"] = 0
        OBJ.append(e_)


# ---------------------------------------------------------------------- furniture (Archicad 30 library parts)
# footprints A x B x height and insertion codes read on the laptop 10 Dec 2026 (/mnt/project-files/
# n6_library_parts_2026-12-10.txt): k = corner, c = centred, b = back-centre, s = (0..A, -B..0). Front = local -y (hub
# measurement 9 Dec): for seats the way the sitter looks, for wall furniture the open side, for desks and benches the
# side of the user. NOT measured for the new parts: which side of "Laboratory Workstation" carries its shelf.
PART_FP = {"Armchair 04": ("k", 0.70, 0.60, 0.80), "Bar Stool": ("c", 0.40, 0.40, 0.81), "Base Cabinet Block": ("s", 0.60, 0.62, 0.90),
           "Basin": ("b", 0.60, 0.47, 0.14), "Bean Bag": ("k", 0.95, 1.00, 0.80), "Bookshelf 01": ("k", 1.20, 0.40, 2.10),
           "Bookshelf 02": ("k", 1.20, 0.35, 1.80), "Chair 05": ("k", 0.52, 0.50, 0.80), "Coffee Table 02": ("k", 1.20, 0.70, 0.45),
           "Cooktop + Oven Built-in": ("k", 0.60, 0.60, 0.90), "Cupboard": ("k", 1.20, 0.60, 2.10),
           "Designer Sofa 03": ("k", 2.00, 0.80, 0.80), "Dining Chair 01": ("k", 0.40, 0.40, 0.80),
           "Dining Table 03": ("k", 1.30, 0.75, 0.74), "Dishwasher Built-in": ("k", 0.60, 0.62, 0.90), "Elevator": ("k", 2.50, 2.00, 6.60),
           "Hospital Bed": ("k", 0.90, 2.00, 1.00), "Houseplant Model": ("c", 0.40, 0.40, 0.80), "Kiddie Chair": ("k", 0.32, 0.30, 0.53),
           "Laboratory Workstation": ("k", 1.40, 0.82, 1.50), "Lockers": ("k", 0.90, 0.30, 2.00),
           "Metal Garden Chair": ("k", 0.40, 0.40, 0.80), "Office Cabinet": ("k", 0.80, 0.60, 2.00),
           "Office Chair 04": ("k", 0.72, 0.69, 0.95), "Office Chair 05": ("c", 0.54, 0.56, 0.86),
           "Office Desk Rect": ("k", 1.40, 0.60, 0.75), "Office Partition Panel": ("k", 0.80, 0.08, 1.81),
           "Office Table": ("k", 1.20, 0.60, 0.75), "Outdoor Bench": ("s", 1.80, 0.65, 0.90), "Partition Panel": ("k", 0.70, 0.03, 1.50),
           "Projector Screen": ("b", 1.00, 0.29, 1.60), "Refrigerator": ("k", 0.60, 0.60, 1.50),
           "Refrigerator Side by Side": ("k", 0.90, 0.75, 1.93), "Round Table 01": ("c", 1.20, 1.20, 0.75),
           "Round Table 02": ("c", 1.00, 1.00, 0.60), "School Board": ("s", 2.00, 0.03, 1.00), "School Chair": ("k", 0.40, 0.41, 0.75),
           "School Desk": ("k", 0.60, 0.40, 0.70), "Slide": ("k", 0.90, 1.70, 2.63), "Standing Cabinet Block": ("s", 0.60, 0.60, 2.10),
           "Trash Can 01": ("c", 0.49, 0.51, 0.93), "Urinal": ("b", 0.33, 0.35, 0.59), "Utility Sink": ("k", 0.70, 0.48, 0.90),
           "WC": ("b", 0.44, 0.66, 0.40), "WC Disabled": ("b", 0.77, 1.40, 0.43), "Wheelchair": ("k", 0.65, 1.10, 0.91)}
FLOOR_PARTS = ("Office Desk Rect", "Office Chair 04", "School Desk", "Chair 05", "Office Table", "Designer Sofa 03")
OBJ = []
CUB = []     # v93: WC cubicle walls (thin generic walls) + the door offsets on the front wall
NO_WIN = []  # tall parts that would hide a window: low cupboards there, or (screen) the other end
SEATS = {}   # room key -> seats / workplaces placed (log)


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
    """v52 (Aras 10 Dec 14:15-14:16 UTC "Please revise your furnishing", "research on how to furnish spaces", "higher
    detail ... closer to real life furnishings"): layouts by room kind from the rules in research/
    n6_furnishing_2026-12-10/N6_furnishing_rules_2026-12-10.md (source per rule there), drawn with the detailed parts of
    the Archicad library. Frame: u along the room's long side, v across; "lo" / "hi" = the wall at 0 / at the far
    side. Nothing within 1.1 m of a door."""
    m = 0.1
    x0, y0, x1, y1 = r["cx0"] + m, r["cy0"] + m, r["cx1"] - m, r["cy1"] - m
    if x1 - x0 >= y1 - y0:
        L, Wd, f, fu, fv = x1 - x0, y1 - y0, (lambda u, v: (x0 + u, y0 + v)), 0.0, 90.0
    else:
        L, Wd, f, fu, fv = y1 - y0, x1 - x0, (lambda u, v: (x0 + v, y0 + u)), 90.0, 0.0
    n0 = len(OBJ)
    fl = r["fl"]
    VP, VM, UPL, UM = fv, fv + 180.0, fu, fu + 180.0
    A = lambda nm: PART_FP[nm][1]
    B = lambda nm: PART_FP[nm][2]
    drs = []
    for dx, dy, df in DP:
        if df == fl and r["cx0"] - 0.5 <= dx <= r["cx1"] + 0.5 and r["cy0"] - 0.5 <= dy <= r["cy1"] + 0.5:
            drs.append((dx - x0, dy - y0) if fu == 0.0 else (dy - y0, dx - x0))
    d_lo = (not drs) or drs[0][0] < L / 2.0            # the first door lies in the low-u half of the room
    mu = lambda u: u if d_lo else L - u                # u measured from the door end of the room
    f_in = UPL if d_lo else UM                         # looking from the door end into the room
    f_out = UM if d_lo else UPL
    near, far = ("lo", "hi") if d_lo else ("hi", "lo")
    d_side = "hi" if (drs and drs[0][1] > Wd / 2.0) else "lo"     # long wall nearer the first door
    seats = [0]
    # Aras 24 Dec, "bookshelves in frront of a window doesnt makes much sense": windows of this floor (axis, wall line, from, to, sill)
    wins_ = [(s["ax"], s["c"], q[1] - q[2] / 2.0, q[1] + q[2] / 2.0, q[4]) for s in SEG if s["fl"] == fl for q in s["ops"] if q[0] == "window"]

    def hides_window(name, x, y, hx, hy, up):
        """a tall part (lab benches excepted) standing within 0.45 m of the inside face of a wall in front of its window"""
        return name != "Laboratory Workstation" and any(
            PART_FP[name][3] + up > sl + 0.15 and (min(b_, y + hy) - max(a_, y - hy) > 0.05 and abs(x - c_) - hx < 0.85 if ax_ == "v" else
                                                   min(b_, x + hx) - max(a_, x - hx) > 0.05 and abs(y - c_) - hy < 0.85)
            for ax_, c_, a_, b_, sl in wins_)

    def low(u, v, a, b, face):
        """low cupboards (0.90 m = the sill) in the place of a tall part; u, v = its middle, a x b = its size, back kept in line"""
        dn, bl, n = (B("Base Cabinet Block") - b) / 2.0, A("Base Cabinet Block"), 0
        du, dv = dict([(VP, (0.0, dn)), (VM, (0.0, -dn)), (UPL, (dn, 0.0)), (UM, (-dn, 0.0))])[face]
        for i in range(int(a / bl + 1e-6)):
            t = (i - (int(a / bl + 1e-6) - 1) / 2.0) * bl
            n += o("Base Cabinet Block", u + du + (t if du == 0.0 else 0.0), v + dv + (t if du != 0.0 else 0.0), face)
        return 1 if n else 0

    def o(name, u, v, face, up=0.0, seat=0):
        if not (-1e-6 <= u <= L + 1e-6 and -1e-6 <= v <= Wd + 1e-6):
            return False
        x, y = f(u, v)
        # v68: besides its centre (1.1 m), the BODY of the part keeps 0.75 m from every door point (the v67 overlap
        # check found 7 shelves 1.2 m long standing in a door swing; a first try with 1.1 m for the body cost 55 parts
        # and one conference seat). Footprint: A along x when the part faces +-y, else along y
        hx, hy = (A(name) / 2.0, B(name) / 2.0) if abs(face % 180.0 - 90.0) < 1.0 else (B(name) / 2.0, A(name) / 2.0)
        if any(df == fl and (math.hypot(x - dx, y - dy) < 1.1 or
                             math.hypot(max(abs(x - dx) - hx, 0.0), max(abs(y - dy) - hy, 0.0)) < 0.75) for dx, dy, df in DP):
            return False
        if hides_window(name, x, y, hx, hy, up):
            NO_WIN.append("%s (%s)" % (name, r["name"]))
            return low(u, v, A(name), B(name), face) if name in ("Bookshelf 01", "Bookshelf 02", "Office Cabinet", "Refrigerator", "Standing Cabinet Block") else False
        e_ = put(name, x, y, face, round(dz(x) + fl * FLOOR_H + up, 4))
        e_["floorIndex"] = fl
        e_["_fp"] = (x, y, hx, hy)    # v87: footprint for the clash pass (taken off before the objects are sent)
        OBJ.append(e_)
        seats[0] += seat
        return True

    def along(name, side, u0, u1, gap=0.0, cap=999, off=0.03, up=0.0, seat=0):
        """a row of parts along a long wall (or off it by off), fronts to the room"""
        a, b = A(name), B(name)
        v = b / 2.0 + off if side == "lo" else Wd - b / 2.0 - off
        n, u = 0, u0 + a / 2.0
        while u + a / 2.0 <= u1 + 1e-6 and n < cap:
            n += o(name, u, v, VP if side == "lo" else VM, up, seat)
            u += a + gap
        return n

    def across(name, side, v0, v1, gap=0.0, cap=999, off=0.03, up=0.0, seat=0):
        """a row of parts along an end wall, fronts to the room"""
        a, b = A(name), B(name)
        u = b / 2.0 + off if side == "lo" else L - b / 2.0 - off
        n, v = 0, v0 + a / 2.0
        while v + a / 2.0 <= v1 + 1e-6 and n < cap:
            n += o(name, u, v, UPL if side == "lo" else UM, up, seat)
            v += a + gap
        return n

    def table_block(uc, vc, nt, chair="Office Chair 05", pitch=0.8):
        """nt double tables (1.2 x 1.2 each) in a line along u, chairs every pitch on both long sides + the ends"""
        t = "Office Table"
        for i in range(nt):
            u = uc - nt * 0.6 + 0.6 + i * 1.2
            o(t, u, vc - 0.3, VP)
            o(t, u, vc + 0.3, VP)
        n = max(1, int(nt * 1.2 / pitch))
        for i in range(n):
            u = uc - (n - 1) * pitch / 2.0 + i * pitch
            o(chair, u, vc - 1.0, VP, seat=1)
            o(chair, u, vc + 1.0, VM, seat=1)
        o(chair, uc - nt * 0.6 - 0.45, vc, UPL, seat=1)
        o(chair, uc + nt * 0.6 + 0.45, vc, UM, seat=1)

    def sofa_group(uc, vc):
        o("Designer Sofa 03", uc, vc + 1.25, VM, seat=3)
        o("Coffee Table 02", uc, vc, VP)
        o("Armchair 04", uc - 0.75, vc - 1.15, VP, seat=1)
        o("Armchair 04", uc + 0.75, vc - 1.15, VP, seat=1)

    def round_set(uc, vc, chair="Dining Chair 01"):
        o("Round Table 01", uc, vc, VP)
        o(chair, uc + 0.9, vc, UM, seat=1)
        o(chair, uc - 0.9, vc, UPL, seat=1)
        o(chair, uc, vc + 0.9, VM, seat=1)
        o(chair, uc, vc - 0.9, VP, seat=1)

    k = r["kind"]
    if k == "lab" and r["key"] in ("labA", "labB"):
        # v87 research labs 9 x 15: benches ACROSS the room in modules of 3.20 m (bench 0.762 + aisle 1.524 + bench
        # 0.762 + 0.152, WBDG, rule sheet 4.1), starting at the door end; a 1.6 m clear aisle along the corridor wall
        # (ghost corridor >= 1.524, NIH); shelving on the far end wall; hand-wash sink by the door
        LW, bw, bl = "Laboratory Workstation", B("Laboratory Workstation"), A("Laboratory Workstation")
        win_lo = False            # the window (west facade) is the low-v side when v runs along x
        v_a, v_b = (0.4, Wd - 1.6) if win_lo else (1.6, Wd - 0.4)
        MOD = 2.0 * bw + 1.524 + 0.152     # the module with the library part's own bench depth (aisle kept at 1.524)
        nm_ = int((L - 0.3) / MOD)
        for j in range(nm_):
            u0 = 0.3 + j * MOD
            for uu, fc in ((u0 + bw / 2.0, f_in), (u0 + MOD - 0.152 - bw / 2.0, f_out)):
                v = v_a + bl / 2.0
                while v + bl / 2.0 <= v_b + 1e-6:
                    if o(LW, mu(uu), v, fc, seat=1):
                        o("Bar Stool", mu(uu + (0.75 if fc == f_in else -0.75)), v, f_out if fc == f_in else f_in)
                    v += bl
        sb = B("Bookshelf 01")
        if L - (0.3 + nm_ * MOD) >= sb + 0.85:      # shelf end only where 0.80 m stays free in front (DGUV 215-441)
            v = v_a + A("Bookshelf 01") / 2.0
            while v + A("Bookshelf 01") / 2.0 <= v_b + 1e-6:
                o("Bookshelf 01", mu(L - sb / 2.0 - 0.03), v, f_out)
                v += A("Bookshelf 01")
        log("  %s: %d bench modules of %.3f m, shelf end %s" % (r["name"], nm_, MOD, "yes" if L - (0.3 + nm_ * MOD) >= sb + 0.85 else "no (no room)"))
        o("Utility Sink", mu(0.3), (Wd - 0.42) if d_side == "hi" else 0.42, f_in)
    elif k == "lab":
        # benches 0.82 deep on both long walls + double islands, aisles >= 1.5 m (teaching lab 1.8 m), stools, a
        # hand-wash sink in the corner by the door
        LW, bw = "Laboratory Workstation", B("Laboratory Workstation")
        ais = 1.8 if r["key"] == "tlab" else 1.5
        along(LW, "lo", 1.0, L - 1.0, seat=1)
        along(LW, "hi", 1.0, L - 1.0, seat=1)
        along("Bar Stool", "lo", 1.5, L - 1.0, gap=1.0, off=bw + 0.35)
        along("Bar Stool", "hi", 1.5, L - 1.0, gap=1.0, off=bw + 0.35)
        S = Wd - 2.0 * bw - 0.06
        n = int((S - ais) / (2.0 * bw + ais))
        if n >= 1 and L > 6.5:
            g = (S - n * 2.0 * bw) / (n + 1)
            for i in range(n):
                c = bw + 0.03 + g * (i + 1) + 2.0 * bw * i + bw
                u = 2.2 + 0.7
                while u + 0.7 <= L - 2.2:
                    o(LW, u, c - bw / 2.0, VM, seat=1)
                    o(LW, u, c + bw / 2.0, VP, seat=1)
                    o("Bar Stool", u, c - bw - 0.35, VP)
                    o("Bar Stool", u, c + bw + 0.35, VM)
                    u += 1.4
        o("Utility Sink", mu(0.3), (Wd - 0.42) if d_side == "hi" else 0.42, f_in)
    elif k == "store":
        # shelving on both long walls, a double row in the middle when two 1.5 m aisles still fit
        if r["key"] == "grow":
            along("Refrigerator Side by Side", "lo", 0.4, L - 0.4, gap=0.3)
        else:
            along("Bookshelf 01", "lo", 0.3, L - 0.3)
        if Wd >= 2.2:
            along("Bookshelf 01", "hi", 0.3, L - 0.3)
        if Wd >= 4.7:
            along("Bookshelf 01", "lo", 1.5, L - 1.5, off=Wd / 2.0 - 0.4)
            along("Bookshelf 01", "hi", 1.5, L - 1.5, off=Wd / 2.0 - 0.4)
    elif k == "waste":
        along("Trash Can 01", "lo", 0.4, L - 0.4, gap=0.35)
    elif k == "office":
        # ASR A1.2: 8 m2 for the first desk + 6 m2 for each further one; desks in facing pairs, 1.0 m behind each chair
        n_d = max(1, 1 + int((r["area"] - 8.0) / 6.0))
        nr = max(1, int((Wd - 0.6) / 3.4))
        u, n = 1.3, 0
        while u + 0.7 <= L - 1.2 and n < n_d:
            for j in range(nr):
                vc = Wd * (j + 0.5) / nr
                for sg, fd, fc in ((-1.0, VM, VP), (1.0, VP, VM)):
                    if n < n_d and o("Office Desk Rect", mu(u), vc + sg * 0.31, fd):
                        o("Office Chair 04", mu(u), vc + sg * 1.05, fc, seat=1)
                        n += 1
            u += 1.5
        across("Office Cabinet", far, 0.3, Wd - 0.3, cap=4)
        o("Houseplant Model", mu(0.4), 0.4 if d_side == "hi" else Wd - 0.4, VP)
    elif k == "single":
        uc = min(L - 1.3, max(1.6, L * 0.6))
        o("Office Desk Rect", mu(uc), Wd / 2.0, f_in)
        o("Office Chair 04", mu(uc + 0.75), Wd / 2.0, f_out, seat=1)
        o("Chair 05", mu(uc - 0.8), Wd / 2.0 - 0.35, f_in, seat=1)
        if Wd >= 3.0:
            o("Chair 05", mu(uc - 0.8), Wd / 2.0 + 0.35, f_in, seat=1)
        along("Office Cabinet", "hi" if d_side == "lo" else "lo", L - 1.0 if d_lo else 0.1, L - 0.1 if d_lo else 1.0, cap=1)
    elif k == "aid":
        o("Hospital Bed", mu(L - 1.1), 0.55, f_out)
        o("Office Desk Rect", mu(L - 0.45), Wd - 0.85, f_out)
        o("Office Chair 04", mu(L - 1.2), Wd - 0.85, f_in, seat=1)
        along("Office Cabinet", "hi", 0.1 if d_lo else L - 1.0, 1.0 if d_lo else L - 0.1, cap=1)
    elif k == "rest":
        o("Office Table", mu(L - 0.4), Wd / 2.0, f_out)
        o("Armchair 04", mu(L / 2.0), 0.45, VP, seat=1)
        o("Armchair 04", mu(L / 2.0), Wd - 0.45, VM, seat=1)
        o("Trash Can 01", mu(L - 0.4), 0.35, VP)
    elif k == "table":
        # meeting / seminar: 0.8 m of table edge per person, 0.8 m free behind the chairs (DGUV 115-401, 3.5)
        nt = max(1, int((L - 3.4) / 1.2))
        table_block(L / 2.0, Wd / 2.0, nt)
        if not o("Projector Screen", mu(L - 0.2), Wd / 2.0, f_out) and not o("Projector Screen", mu(0.2), Wd / 2.0, f_in):
            log("FLAG %s: no wall free for the screen" % r["name"])
    elif k == "class":
        # movable tables 0.4 deep in pairs facing the board, teacher's desk at the front (Pittsburgh Division N). The
        # front is the end wall that is NOT a folding partition (else the end by the door)
        lo_c, hi_c, fax = (r["x0"], r["x1"], "v") if fu == 0.0 else (r["y0"], r["y1"], "h")
        isf = lambda c_: any(q[0] == fl and q[1] == fax and abs(q[2] - c_) < 1e-6 for q in FOLDW)
        front_lo = isf(hi_c) if (isf(lo_c) or isf(hi_c)) else d_lo
        cu = lambda u: u if front_lo else L - u
        c_in, c_out = (UPL, UM) if front_lo else (UM, UPL)
        o("School Board", cu(0.06), Wd / 2.0, c_in, up=0.9)
        o("Office Desk Rect", cu(1.3), Wd / 2.0, c_out)
        o("Office Chair 04", cu(0.6), Wd / 2.0, c_in, seat=1)
        u = 3.0
        while u <= L - 0.9:
            v = 0.7 + 0.6
            while v + 0.6 <= Wd - 0.6:
                for dv in (-0.3, 0.3):
                    if o("School Desk", cu(u), v + dv, c_in):
                        o("School Chair", cu(u + 0.5), v + dv, c_out, seat=1)
                v += 2.1
            u += 1.1
    elif k == "hall":
        # conference hall, 80 places (Aras 10 Dec 13:17 UTC): rows 0.9 m apart (>= 0.85), seats at 0.55 m (>= 0.525),
        # 14 seats per row = 7 each side of a 1.2 m middle aisle (<= 22 per row), facing the stage on the west; 77
        # seats (the last row is the short one, filled from the aisle) + 3 wheelchair places at the back (4 % of 80)
        hp = lambda x, y, nm: o(nm, (x - x0) if fu == 0.0 else (y - y0), (y - y0) if fu == 0.0 else (x - x0), 0.0, seat=1)
        ym, n, i = (y0 + y1) / 2.0, 0, 0
        while x0 + 1.8 + 0.9 * i <= x1 - 2.2 and n < 77:
            for j in range(7):
                for sg in (-1.0, 1.0):
                    y = ym + sg * (0.875 + 0.55 * j)
                    if n < 77 and y0 + 1.0 <= y <= y1 - 1.0:
                        n += hp(x1 - 1.8 - 0.9 * i, y, "Chair 05")
            i += 1
        for dy in (-3.3, 0.0, 3.3):
            hp(x0 + 0.9, ym + dy, "Wheelchair")
    elif k == "stage":
        o("Office Table", L / 2.0 - 0.6, Wd / 2.0, VP)
        o("Office Table", L / 2.0 + 0.6, Wd / 2.0, VP)
        for du in (-0.8, 0.0, 0.8):
            o("Chair 05", L / 2.0 + du, Wd / 2.0 - 0.75, VP)
        for du in (-1.5, -0.5, 0.5, 1.5):
            o("Projector Screen", L / 2.0 + du, 0.2, VP)      # the part has its own floor stand
    elif k == "terrace":
        # v55 (Aras 18:59 UTC "the terrace furnishing is too overkill", "there is no circulattion path or anything this is
        # too unrealistic"): a 2.4 m route runs from the door along the terrace, a 2.0 m cross route at mid length; table
        # groups of four 3.6 m apart sit in the fields between, 1.8 m off every edge; planters mark the crossing. A
        # narrow terrace (under 8 m) gets ONE row of tables on the far side, the rest is the route
        ch = "Metal Garden Chair"
        if Wd < 8.0:
            u = 1.8
            while u + 1.5 <= L + 1e-6:
                round_set(u, Wd - 1.6, ch)
                u += 3.6
        else:
            vd = min(max(drs[0][1], 3.5), Wd - 3.5) if drs else Wd / 2.0
            f_u = [(0.0, L / 2.0 - 1.0), (L / 2.0 + 1.0, L)] if L > 10.0 else [(0.0, L)]
            for a_, b_ in f_u:
                for c_, d_ in ((0.0, vd - 1.2), (vd + 1.2, Wd)):
                    u = a_ + 1.8
                    while u + 1.5 <= b_ + 1e-6:
                        v = c_ + 1.8
                        while v + 1.5 <= d_ + 1e-6:
                            round_set(u, v, ch)
                            v += 3.6
                        u += 3.6
            for du in (-1.3, 1.3):
                for dv in (-1.5, 1.5):
                    o("Houseplant Model", L / 2.0 + du, vd + dv, VP)
    elif k in ("cafe", "terrace"):
        # about 1.4 m2 per seat; tables of four; the cafe has a serving counter with stools 0.6 m apart
        chair = "Metal Garden Chair" if k == "terrace" else "Dining Chair 01"
        u_end = L - 1.5
        if k == "cafe" and L > 6.0:
            u_end = L - 3.6
            v = max(0.8, Wd / 2.0 - 1.8)
            while v + 0.6 <= min(Wd - 0.8, Wd / 2.0 + 1.8):
                o("Base Cabinet Block", mu(L - 1.3), v + 0.3, f_out)
                o("Bar Stool", mu(L - 2.2), v + 0.3, f_in, seat=1)
                v += 0.6
            across("Refrigerator", far, 0.3, 1.6)
        # v55 (Aras 18:59 UTC "there is no circulattion path"): tables in rows along the long walls only, 3.0 m apart;
        # the middle of the room stays free as the route (one row when the room is under 7.5 m wide)
        cap, n = int(r.get("area", L * Wd) / 1.4), 0
        u = 1.6
        while u <= u_end:
            for v in ([1.5, Wd - 1.5] if Wd >= 7.5 else [Wd - 1.5]):
                if (n + 1) * 4 <= cap:
                    round_set(mu(u), v, chair)
                    n += 1
            u += 3.0
        o("Houseplant Model", mu(0.4), 0.4, VP)
    elif k == "bench":
        # outdoor: benches against the wall side, small tables with two chairs along the rail side
        along("Outdoor Bench", "hi", 0.8, L - 0.8, gap=1.8, seat=3)
        u = 1.5
        while u <= L - 1.2:
            o("Dining Table 03", u, 0.6, VP)
            o("Metal Garden Chair", u - 0.95, 0.6, UPL, seat=1)
            o("Metal Garden Chair", u + 0.95, 0.6, UM, seat=1)
            u += 3.6
    elif k == "lounge":
        wide = Wd > 5.0
        u = 2.0
        while u <= L - 1.8:
            sofa_group(u, Wd * 0.3 if wide else Wd / 2.0)
            u += 4.6
        if wide:
            u = 1.6
            while u <= L - 1.5:
                o("Dining Table 03", u, Wd * 0.78, VP)
                for du in (-0.35, 0.35):
                    o("Dining Chair 01", u + du, Wd * 0.78 + 0.65, VM, seat=1)
                    o("Dining Chair 01", u + du, Wd * 0.78 - 0.65, VP, seat=1)
                u += 2.6
        o("Houseplant Model", 0.4, 0.4, VP)
        o("Houseplant Model", L - 0.4, Wd - 0.4, VP)
    elif k == "foyer":
        along("Outdoor Bench", "lo", 0.6, L - 0.6, gap=1.2, cap=2, seat=3)
        o("Houseplant Model", 0.4, Wd - 0.4, VP)
    elif k == "kitchen":
        seq = ["Refrigerator", "Base Cabinet Block", "Base Cabinet Block", "Cooktop + Oven Built-in", "Base Cabinet Block",
               "Dishwasher Built-in", "Base Cabinet Block", "Base Cabinet Block", "Base Cabinet Block", "Base Cabinet Block"]
        u = 0.15
        for nm in seq:
            if u + A(nm) > L - 0.15:
                break
            o(nm, u + A(nm) / 2.0, B(nm) / 2.0 + 0.03, VP)
            u += A(nm)
        if Wd >= 2.6:
            along("Standing Cabinet Block", "hi", 0.15, L - 0.15, cap=4)
        if Wd >= 4.0:
            table_block(L / 2.0, Wd / 2.0 + 0.2, 1, chair="Dining Chair 01", pitch=0.6)
    elif k == "change":
        along("Lockers", "lo", 0.2, L - 0.2)
        if Wd >= 3.4:
            along("Lockers", "hi", 0.2, L - 0.2)
            along("Outdoor Bench", "lo", 0.6, L - 0.6, gap=0.6, off=Wd / 2.0 - 0.33, seat=3)
        else:
            along("Outdoor Bench", "hi", 0.6, L - 0.6, gap=0.6, off=0.25, seat=3)
    elif k == "wc":
        # v98: far end = accessible WC ("WC Disabled") 1.60 deep x room width; cubicles 0.75 x 1.46 (Aras's board) up to
        # 1.20 m from the entrance wall; 2 basins on the entrance wall in the plumbing corner
        CW, CD, PT = 0.75, 1.46, 0.10
        ps = "hi" if d_side == "lo" else "lo"
        D = (lambda d: -0.1 + d) if ps == "lo" else (lambda d: Wd + 0.1 - d)
        f_pl = VP if ps == "lo" else VM                  # fronts away from the plumbing wall
        f_end = UM if d_lo else UPL                      # fronts toward the entrance end
        U = lambda d: mu(L + 0.1 - d)                    # d = distance from the far end wall face toward the entrance
        LL, WW = L + 0.2, Wd + 0.2                       # clear room length / width
        AC = 1.60 + PT if WW >= 2.2 else 0.0
        n = max(0, min(8, int((LL - AC - 1.20) / (CW + PT))))
        aisle = WW - CD - PT
        if aisle < 1.0 or (n == 0 and not AC):
            log("FLAG WC module does not fit %s (floor %d): %d cubicles, aisle %.2f m" % (r["name"], fl, n, aisle))
        wl = lambda d0, v0, d1, v1: (f(U(d0), v0), f(U(d1), v1))
        if AC and aisle >= 1.0:
            p0_, p1_ = wl(AC - PT / 2.0, D(0.0), AC - PT / 2.0, D(WW))
            q_ = f(U(0.8), D(WW / 2.0))
            off_ = CD + PT + aisle / 2.0
            if (p1_[0] - p0_[0]) * (q_[1] - p0_[1]) - (p1_[1] - p0_[1]) * (q_[0] - p0_[0]) < 0:
                p0_, p1_, off_ = p1_, p0_, WW - off_
            CUB.append({"fl": fl, "p0": p0_, "p1": p1_, "doors": [(off_, 0.9)], "q": q_})
            # accessible WC: back on the plumbing wall, side on the far end wall (snapped after it is built)
            if o("WC Disabled", U(0.1 + PART_FP["WC Disabled"][1] / 2.0), D(0.03 + PART_FP["WC Disabled"][2] / 2.0), f_pl, seat=1):
                xa_, ya_ = f(U(0.0), D(0.0))
                OBJ[-1]["_snap"] = ((ps, d_lo, fu), (xa_, ya_))
            o("Basin", U(0.03 + PART_FP["Basin"][2] / 2.0), D(WW - 0.15 - PART_FP["Basin"][1] / 2.0), f_end)
        offs = []
        for i in range(n):
            dc = AC + i * (CW + PT) + CW + PT / 2.0
            p0_, p1_ = wl(dc, D(0.0), dc, D(CD + PT))
            CUB.append({"fl": fl, "p0": p0_, "p1": p1_, "doors": []})
            o("WC", U(AC + i * (CW + PT) + CW / 2.0), D(0.03 + PART_FP["WC"][2] / 2.0), f_pl, seat=1)
        if n:
            p0_, p1_ = wl(AC, D(CD + PT / 2.0), AC + n * (CW + PT), D(CD + PT / 2.0))
            q_ = f(U(AC + CW / 2.0), D(CD / 2.0))
            offs = [i * (CW + PT) + CW / 2.0 for i in range(n)]
            ln_ = n * (CW + PT)
            if (p1_[0] - p0_[0]) * (q_[1] - p0_[1]) - (p1_[1] - p0_[1]) * (q_[0] - p0_[0]) < 0:
                p0_, p1_, offs = p1_, p0_, [ln_ - x_ for x_ in offs]
            CUB.append({"fl": fl, "p0": p0_, "p1": p1_, "doors": [(x_, 0.6) for x_ in offs], "q": q_})
        nb = 0
        for kb in range(2):        # basins on the entrance wall, from the plumbing corner
            nb += o("Basin", U(LL - 0.03 - PART_FP["Basin"][2] / 2.0), D(0.15 + PART_FP["Basin"][1] / 2.0 + kb * 0.65), f_end)
        log("WC module %s (floor %d): %s%d cubicles 0.75 x 1.46, aisle %.2f m, %d basins on the entrance wall" % (
            r["name"], fl, "accessible WC 1.60 x %.2f + " % WW if AC else "FLAG no accessible WC (room under 2.20 wide) + ",
            n, aisle, nb))
    elif k == "exh":
        # islands = a 2.4 m panel wall + two plinths 0.9 m high (case tops <= 0.915) + a bench in front; routes of at
        # least 1.525 m between the islands and along the walls (Smithsonian accessible exhibition design)
        u = 3.2
        while u <= L - 3.2:
            v = 3.9
            while v + 1.6 <= Wd - 1.6:
                for du in (-0.8, 0.0, 0.8):
                    o("Office Partition Panel", u + du, v, VM)
                o("Base Cabinet Block", u - 0.6, v + 1.1, VP)
                o("Base Cabinet Block", u + 0.6, v + 1.1, VP)
                o("Outdoor Bench", u, v - 1.9, VP, seat=3)
                v += 5.5
            u += 4.4
    elif k == "lib":
        # double-sided shelf rows 1.5 m apart at the far end, reading tables at the door end (State Library of NSW)
        u = 0.8
        while u <= L * 0.5:
            v = 0.6
            while v + 1.2 <= Wd - 1.5:
                o("Bookshelf 02", mu(L - u + 0.18), v + 0.6, f_in)
                o("Bookshelf 02", mu(L - u - 0.18), v + 0.6, f_out)
                v += 1.2
            u += 2.2
        u = 2.0
        while u <= L * 0.5 - 1.2:
            v = 1.6
            while v <= Wd - 1.5:
                table_block(mu(u), v, 1, chair="Chair 05", pitch=0.6)
                v += 2.9
            u += 3.2
    elif k == "workshop":
        along("Cupboard", "lo", 0.4, L - 0.4, gap=0.1, cap=6)
        u = 2.4
        while u <= L - 2.2:
            v = 2.6
            while v <= Wd - 1.8:
                table_block(u, v, 2, chair="Chair 05", pitch=0.8)
                v += 3.4
            u += 4.4
    elif k == "recep":
        o("Office Desk Rect", 1.6, Wd / 2.0 - 0.7, UPL)
        o("Office Desk Rect", 1.6, Wd / 2.0 + 0.7, UPL)
        o("Office Chair 04", 0.75, Wd / 2.0, UPL, seat=1)
        for u in (5.6, 9.2):
            sofa_group(u, 1.9)
        o("Houseplant Model", L - 0.4, 0.4, VP)
    elif k == "guard":
        for u in (L - 0.9, 0.9, L / 2.0):
            if o("Office Desk Rect", u, Wd - 0.35, VM):
                o("Office Chair 04", u, Wd - 1.1, VP, seat=1)
                break
    elif k == "study":
        along("Bookshelf 02", "lo", 0.3, L - 0.3)
        u = 2.6
        while u <= L - 1.8:
            for v in (3.2, 6.4):
                table_block(u, v, 2, chair="Chair 05", pitch=0.8)
            u += 4.1
    elif k == "play":
        o("Slide", L - 1.3, Wd / 2.0, UM)
        o("Round Table 02", 1.6, Wd / 2.0, VP)
        for du, dv, fc in ((0.75, 0.0, UM), (-0.75, 0.0, UPL), (0.0, 0.75, VM), (0.0, -0.75, VP)):
            o("Kiddie Chair", 1.6 + du, Wd / 2.0 + dv, fc, seat=1)
        o("Bean Bag", L / 2.0, 0.8, VP, seat=1)
        o("Bean Bag", L / 2.0, Wd - 0.8, VM, seat=1)
        along("Bookshelf 02", "lo", 0.2, 1.5, cap=1)
    elif k == "atrium":
        # reception desk beside the entrance, two seating groups at the sides, the middle kept free as the route
        dv_ = drs[0][1] if drs else 0.0
        vs = 1.0 if dv_ < Wd / 2.0 else -1.0
        vb = 0.0 if vs > 0 else Wd
        o("Office Desk Rect", L * 0.22, vb + vs * 2.4, VM if vs > 0 else VP)
        o("Office Desk Rect", L * 0.22 + 1.4, vb + vs * 2.4, VM if vs > 0 else VP)
        o("Office Chair 04", L * 0.22 + 0.7, vb + vs * 3.2, VM if vs > 0 else VP, seat=1)
        sofa_group(L * 0.82, vb + vs * 3.0)
        sofa_group(L * 0.82, vb + vs * 7.6)
        for u_, v_ in ((0.5, 0.5), (L - 0.5, 0.5), (0.5, Wd - 0.5), (L - 0.5, Wd - 0.5)):
            o("Houseplant Model", u_, v_, VP)
    if seats[0]:
        SEATS[r["key"]] = SEATS.get(r["key"], 0) + seats[0]
    return len(OBJ) - n0


# ====================================================================== build + send
def clash_pass():
    """v87 (Aras 12 Dec 15:20 UTC "make sure furnishings doesnt clash with any other things"): every furniture part
    with a footprint is checked in placing order against (1) the parts kept before it, (2) the inner walls (SEG kind
    "in", band = half the thickness), (3) the stair, lift, store-under-landing and void rooms, (4) the V column arms
    (xy line of each arm, 0.15 m clear, on the floors the arm passes). A part that clashes is left out; one log line
    with the counts per reason, FLAG when any part was left out."""
    tol = 0.01
    keep, why = [], {"part": 0, "wall": 0, "stair/void": 0, "column": 0}
    walls = []
    for s_ in SEG:
        if s_["k"][0] != "in":
            continue
        h = s_["k"][1] / 2.0
        walls.append((s_["fl"], (s_["c"] - h, s_["a"], s_["c"] + h, s_["b"]) if s_["ax"] == "v" else (s_["a"], s_["c"] - h, s_["b"], s_["c"] + h)))
    holes = [(r["fl"], (r["x0"], r["y0"], r["x1"], r["y1"])) for r in ROOMS if r["kind"] in ("stair", "lift", "ustore", "void")]
    arms = []
    for fx, fy, hx, hy, hz in VCOL:
        for fl_ in (0, 1):
            z0, z1 = fl_ * FLOOR_H, fl_ * FLOOR_H + 2.2
            if hz <= z0 or hz <= 0:
                continue
            t0, t1 = max(0.0, z0 / hz), min(1.0, z1 / hz)
            if t0 < t1:
                arms.append((fl_, (fx + (hx - fx) * t0, fy + (hy - fy) * t0), (fx + (hx - fx) * t1, fy + (hy - fy) * t1)))

    def ov(a, b):
        return a[0] < b[2] - tol and b[0] < a[2] - tol and a[1] < b[3] - tol and b[1] < a[3] - tol

    def seg_rect(p, q, rc, clr):
        for i in range(21):
            t = i / 20.0
            x, y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
            if rc[0] - clr < x < rc[2] + clr and rc[1] - clr < y < rc[3] + clr:
                return True
        return False
    out = []
    for e in OBJ:
        fp = e.pop("_fp", None)
        if fp is None:
            out.append(e)
            continue
        x, y, hx, hy = fp
        rc = (x - hx, y - hy, x + hx, y + hy)
        fl = e["floorIndex"]
        w_ = None
        if any(f_ == fl and ov(rc, k_) for f_, k_ in keep):
            w_ = "part"
        elif any(f_ == fl and ov(rc, k_) for f_, k_ in walls):
            w_ = "wall"
        elif any(f_ == fl and ov(rc, k_) for f_, k_ in holes):
            w_ = "stair/void"
        elif any(f_ == fl and seg_rect(p, q, rc, 0.15) for f_, p, q in arms):
            w_ = "column"
        if w_:
            why[w_] += 1
            continue
        keep.append((fl, rc))
        e["_rc"] = rc          # v98: footprint for the table groups (taken off before the objects are sent)
        out.append(e)
    n_out = len(OBJ) - len(out)
    OBJ[:] = out
    log("clash pass: %d parts kept, %d left out (%s)%s" % (len(keep), n_out, ", ".join("%s %d" % kv for kv in why.items()),
        "  FLAG" if n_out else ""))


def roof_hole_test(ac):
    """v60: can this Archicad + Tapir make a roof with a hole? A 4 x 4 m test roof with a 2 x 2 m hole, 900 m from the
    building, is made, read back and deleted"""
    g = None
    try:
        sq = lambda a, b: [P(900.0 + a, 900.0 + a), P(900.0 + b, 900.0 + a), P(900.0 + b, 900.0 + b), P(900.0 + a, 900.0 + b)]
        r = ac.t("CreateRoofs", {"roofsData": [{"level": 0.0, "thickness": PLATE_T, "structureType": "Basic", "floorIndex": 0,
                                                "polygonCoordinates": sq(0.0, 4.0), "holes": [{"polygonCoordinates": sq(1.0, 3.0)}],
                                                "pivotLine": {"begCoordinate": P(900.0, 904.0), "endCoordinate": P(900.0, 900.0)},
                                                "angle": 0.1}]})
        e = (r.get("elements") or r.get("elementIds") or [None])[0] or {}
        g = (e.get("elementId") or {}).get("guid") or e.get("guid")
        if not g:
            log("FLAG single roof: the test roof with a hole was refused (%s): Aras's roof is drawn as four plates" % json.dumps(e)[:160])
            return False
        det = ac.t("GetDetailsOfElements", {"elements": [{"elementId": {"guid": g}}]})
        hs = _find(det, lambda o: isinstance(o, dict) and any("hole" in str(k_).lower() and v_ for k_, v_ in o.items()))
        if hs is None:
            log("FLAG single roof: the test roof was made but reads back without a hole: Aras's roof is drawn as four plates")
            return False
        log("single roof: the test roof with a hole was made and reads back with its hole")
        return True
    except Exception as ex:
        log("FLAG single roof: test failed (%s): Aras's roof is drawn as four plates" % str(ex)[:160])
        return False
    finally:
        if g:
            try:
                ac.t("DeleteElements", {"elements": [{"elementId": {"guid": g}}]})
            except Exception as ex:
                log("FLAG single roof: the test roof at (900, 900) could not be deleted: %s" % str(ex)[:120])


def build(ac):
    ROOF_HOLE[0] = roof_hole_test(ac)
    layout()
    roofs()
    stairs()
    gen_walls()
    thick_walls()
    nd, nw = gen_openings()
    clear_rects()
    thick_clear()
    n_f1, n_roof = wall_tops()
    ZR = [r for r in ROOMS if r["kind"] != "void"]          # rooms that get a zone
    n_inf = sum(1 for s in XW if s.get("tag") == "roof infill")
    log("layout: %d rooms (%d ground floor, %d first floor), %d wall runs, each ONE piece (%d outer, %d glass, %d inner), "
        "%d doors, %d folding doors, %d windows" % (
            len(ZR), sum(1 for r in ZR if r["fl"] == 0), sum(1 for r in ZR if r["fl"] == 1), len(SEG),
            sum(1 for s in SEG if s["k"][0] == "ex"), sum(1 for s in SEG if s["k"][0] == "gl"),
            sum(1 for s in SEG if s["k"][0] == "in"), nd,
            sum(1 for s in SEG for o_ in s["ops"] if o_[0] == "fold"), nw))
    log("daylight rule: window head = room depth / %.1f, up to %.2f m under the first floor and %.2f m under a roof; heads "
        "raised in %d rooms (%s); %d rooms are deeper than their side light reaches (%s): on the first floor the glass steps of "
        "the sawtooth roof light them from above, ground floor rooms keep the highest head" % (
            DAY_K, HEAD_F1, HEAD_ROOF, len(RAISED), ", ".join("%s %.2f" % kv for kv in sorted(RAISED.items())), len(DEEP),
            ", ".join("%s %.1f m deep / head %.2f" % (k_, v_[0], v_[1]) for k_, v_ in sorted(DEEP.items()))))
    log("walls: %d runs under the first floor (outer %.2f / inner %.2f m), %d runs level under a roof + %d infill pieces "
        "up to the folds (one per roof plane, trimmed to ONE plate), %d roof step glass strips, %d guard rails" % (
            n_f1, FLOOR_H, FLOOR_H - SLAB_T, n_roof, n_inf, sum(1 for s in XW if s.get("tag") == "roof step glass strip"),
            sum(1 for s in XW if s.get("tag") == "guard rail")))
    log("roof profile on y = 9 (x underside): " + " | ".join("%.0f %+.2f" % q for q in N6_RP))
    log("roof: %d planes, undersides %.2f .. %.2f, %d V column arms" % (
        len(PL), min(min(p["z0"], p["z1"]) for p in PL), max(max(p["z0"], p["z1"]) for p in PL), len(VCOL)))
    try:
        ac.t("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 0})
    except Exception as ex:
        log("ChangeWindow: %s (going on)" % ex)
    comp = None
    try:
        comp = make_ext_comp(ac)
        log("outer wall composite made (ASSUMED, common Turkish practice): %s, 0.40 m" % EXT_COMP)
    except Exception as ex:
        log("FLAG outer wall composite not made (%s)" % ex)
    if comp is None:
        comp = {"guid": EXT_COMP_GUID}
        log("FLAG composite missing: template guid %s used" % EXT_COMP_GUID)
    glass = wood = metal = inner = None
    try:
        for at in ac.t("GetAttributesByType", {"attributeType": "BuildingMaterial"}).get("attributes") or []:
            nm_ = (at.get("name") or "").lower()
            aid = at.get("attributeId") or {"guid": at.get("guid")}
            if at.get("name") == INNER_MAT:
                inner = aid
            if glass is None and "glass" in nm_:
                glass = aid
                log("glass: building material %s" % at.get("name"))
            if wood is None and ("timber" in nm_ or "wood" in nm_):
                wood = aid
                log("timber: building material %s" % at.get("name"))
            if metal is None and ("steel" in nm_ or "metal" in nm_ or "alumin" in nm_):
                metal = aid
                log("rail shoe + cap: building material %s" % at.get("name"))
    except Exception as ex:
        log("materials not read (%s): defaults" % ex)
    # ---- v118: rail shoe + cap get their own building material = a copy of the metal found above with the LOWEST
    # junction priority, so every wall a rail end runs into cuts the metal exactly as it cuts the glass pane
    rail_glass = glass                                  # v119: the rail panes get a low-priority copy of the glass too
    def low_copy(src, name, prio=1):
        """v118/v119: building material name = copy of src (fill, pens, surface) with its own junction priority; its id or None"""
        try:
            row = None
            for fields_ in (["cutFillIndex", "cutFillPen", "cutFillBackgroundPen", "cutSurfaceIndex"], ["cutFillIndex", "cutFillPen", "cutFillBackgroundPen"]):
                try:
                    det_ = ac.t("GetBuildingMaterials", {"attributeIds": [{"attributeId": src}], "fields": fields_})
                    rows_ = det_.get("attributes") or det_.get("buildingMaterials") or []
                    row = (rows_[0].get("buildingMaterial") or rows_[0]) if rows_ else None
                    if row:
                        break
                except Exception:
                    row = None
            bm_ = {"name": name, "connPriority": prio}
            for k_ in ("cutFillIndex", "cutFillPen", "cutFillBackgroundPen", "cutSurfaceIndex"):
                if row and row.get(k_) is not None:
                    bm_[k_] = row[k_]
            ac.t("CreateBuildingMaterials", {"overwriteExisting": True, "buildingMaterialDataArray": [bm_]})
            got_ = next((at for at in ac.t("GetAttributesByType", {"attributeType": "BuildingMaterial"}).get("attributes") or []
                         if at.get("name") == name), None)
            if got_:
                log("own building material %s, junction priority %d (%s)" % (name, prio, ", ".join(sorted(k for k in bm_ if k not in ("name", "connPriority"))) or "no fill / surface copied  FLAG"))
                return got_.get("attributeId") or {"guid": got_.get("guid")}
            log("FLAG %s not found after creating it: the template material stays (rail ends may run into walls)" % name)
        except Exception as ex:
            log("FLAG %s not made (%s): the template material stays (rail ends may run into walls)" % (name, str(ex)[:160]))
        return None
    if metal:
        metal = low_copy(metal, RAIL_MAT) or metal
    if glass:
        rail_glass = low_copy(glass, RAIL_GLASS) or glass
    frame = (low_copy(wood, FRAME_MAT, 800) or wood) if wood else None      # above the glass, so a joint never cuts the timber
    if not inner:
        log("FLAG material %s not found: inside walls keep the wall default" % INNER_MAT)
    if not glass:
        log("FLAG no glass building material in the file: glass walls + skylights take the defaults")
    if not wood:
        log("FLAG no timber building material in the file: roofs take their default")

    def retry(name, key, items, what, drop):
        """create; when the whole batch is refused, once more without the optional fields in drop"""
        g = ac.create(name, key, items, what)
        if items and not any(g):
            items = [dict((k, v) for k, v in d.items() if k not in drop) for d in items]
            g = ac.create(name, key, items, what + " (again without %s)" % ", ".join(drop))
        return g

    def boxes(guids):
        out = []
        for i in range(0, len(guids), 400):
            r = ac.t("Get3DBoundingBoxes", {"elements": [{"elementId": {"guid": g}} for g in guids[i:i + 400]]})
            lst = r.get("boundingBoxes3D") or r.get("boundingBoxes") or []
            out += [_find(e, lambda o_: isinstance(o_, dict) and "zMax" in o_) for e in lst]
        return out

    def rect(x0, y0, x1, y1):
        return [P(x0, y0), P(x1, y0), P(x1, y1), P(x0, y1)]

    def room_h(r):
        """clear height of a room over its floor (lowest, highest): 2.70 ceiling in small rooms; under the first floor
        (a room or a deck over any part of it) to the slab underside; else to the roof underside over the room, sampled
        on a 1.5 m lattice (fold lines lie on the grid). v52: no test at the room centre (it could lie on a wall line)"""
        if r["ceil"]:
            return CEIL_H, CEIL_H
        x0, y0, x1, y1 = r["cx0"], r["cy0"], r["cx1"], r["cy1"]
        if r["fl"] == 0:
            UPR = [(q["x0"], q["y0"], q["x1"], q["y1"]) for q in ROOMS if q["fl"] == 1 and q["kind"] != "void"]
            UPR += [q[1:] for q in DECKS]
            if any(min(x1, b1) - max(x0, a0) > 0.05 and min(y1, d1) - max(y0, c0) > 0.05 for a0, c0, b1, d1 in UPR):
                return FLOOR_H - SLAB_T, FLOOR_H - SLAB_T
        xs = [x0, x1] + [1.5 * i for i in range(int(math.ceil(x0 / 1.5)), int(math.floor(x1 / 1.5)) + 1)]
        ys = [y0, y1] + [1.5 * i for i in range(int(math.ceil(y0 / 1.5)), int(math.floor(y1 / 1.5)) + 1)]
        zc = []
        for lv in ((1,) if r["fl"] == 1 else (0, 1)):
            zc = [z_ - r["fl"] * FLOOR_H for z_ in (under(x, y, lv) for x in xs for y in ys) if z_ is not None]
            if zc:
                break
        if not zc:
            log("FLAG %s (floor %d) has no slab and no roof over it: zone height %.2f taken" % (r["name"], r["fl"], FLOOR_H - SLAB_T))
            return FLOOR_H - SLAB_T, FLOOR_H - SLAB_T
        return min(zc), max(zc)

    def off_right(p0, p1, h):
        dx_, dy_ = p1[0] - p0[0], p1[1] - p0[1]
        n_ = math.hypot(dx_, dy_) or 1.0
        ox_, oy_ = dy_ / n_ * h, -dx_ / n_ * h
        return P(p0[0] + ox_, p0[1] + oy_), P(p1[0] + ox_, p1[1] + oy_)

    # ---- v95: which side of an Outside line the body takes, MEASURED per structure type (probe wall, deleted again)
    def probe_side(struct):
        d_ = {"begCoordinate": P(-900.0, -900.0), "endCoordinate": P(-898.0, -900.0), "floorIndex": 0, "zCoordinate": 0.0,
              "height": 1.0, "referenceLineLocation": "Outside", "structureType": struct}
        if struct == "Composite":
            d_["compositeId"] = comp
        else:
            d_["thickness"] = 0.2
        try:
            g_ = [g for g in ac.create("CreateWalls", "wallsData", [d_], "probe wall (%s, Outside)" % struct) if g]
            bx_ = boxes(g_) if g_ else []
            if g_:
                ac.t("DeleteElements", {"elements": [{"elementId": {"guid": g}} for g in g_]})
            if bx_ and bx_[0]:
                side_ = "right" if bx_[0]["yMin"] < -900.05 else "left"
                log("Outside line probe %s: body %s of begin -> end (y %.2f..%.2f)" % (struct, side_, bx_[0]["yMin"], bx_[0]["yMax"]))
                return side_
        except Exception as ex:
            log("FLAG Outside line probe %s failed: %s" % (struct, str(ex)[:160]))
        log("FLAG Outside line probe %s not read: body taken as LEFT (as up to v94)" % struct)
        return "left"
    BODY = {"Composite": probe_side("Composite") if comp else "left", "Basic": probe_side("Basic")}

    # ---- walls (zCoordinate = height over the wall's HOME storey, proven on v29; tops in this script are absolute)
    W, WS = [], []
    for s in SEG + XW:
        typ, t_, inside = s["k"][:3]
        fl = s["fl"]
        st_ = "Composite" if typ == "ex" else "Basic"
        p0, p1 = ((s["c"], s["a"]), (s["c"], s["b"])) if s["ax"] == "v" else ((s["a"], s["c"]), (s["b"], s["c"]))
        s["rev"] = (s["ax"] == "v" and inside == 1) or (s["ax"] == "h" and inside == -1)   # interior on the LEFT of beg->end
        if inside and BODY[st_] == "right":
            s["rev"] = not s["rev"]                     # v95: the body goes right in this file: walk the other way
        if typ == "in" and not inside and s.get("tag") is None:
            # where an outer wall turns into glass at this wall, its reference line lies on the glass side, so the outer wall
            # covers its whole end (first v122 build: notch 0.1 x 0.3 m under the bridge at x 69, y 6)
            for e_ in (s["a"], s["b"]):
                q = [w_ for w_ in SEG if w_["fl"] == fl and w_["ax"] != s["ax"] and abs(w_["c"] - e_) < 1e-6]
                g_hi = any(w_["k"][0] == "gl" and abs(w_["a"] - s["c"]) < 1e-6 for w_ in q) and any(w_["k"][0] == "ex" and abs(w_["b"] - s["c"]) < 1e-6 for w_ in q)
                g_lo = any(w_["k"][0] == "gl" and abs(w_["b"] - s["c"]) < 1e-6 for w_ in q) and any(w_["k"][0] == "ex" and abs(w_["a"] - s["c"]) < 1e-6 for w_ in q)
                if g_hi or g_lo:
                    s["rev"] = g_hi != ((s["ax"] == "v") == (BODY[st_] == "left"))
                    break
        if s["rev"]:
            p0, p1 = p1, p0
        z0 = s.get("z0", fl * FLOOR_H)
        d = {"begCoordinate": P(*p0), "endCoordinate": P(*p1), "floorIndex": fl,
             "zCoordinate": round(z0 - fl * FLOOR_H + dz(p0[0]), 4), "height": round(s["top"] - z0, 4)}
        if typ == "ex":
            d.update({"structureType": "Composite", "compositeId": comp, "referenceLineLocation": "Outside"})
        else:   # v59: every wall on an outline or floor edge (glass, infill, rail) has its outside face on that line
            d.update({"structureType": "Basic", "thickness": t_, "referenceLineLocation": "Outside"})
            if not inside:      # v93/v95: a wall between two rooms keeps its body centred on its line: the Outside line
                                # moves half the thickness away from the measured body side
                d["begCoordinate"], d["endCoordinate"] = off_right(p0, p1, t_ / 2.0 if BODY["Basic"] == "left" else -t_ / 2.0)
            if typ == "in" and inner:
                d["buildingMaterialId"] = inner
            if typ == "gl" and glass:
                d["buildingMaterialId"] = glass
            if typ == "tw" and wood:
                d["buildingMaterialId"] = wood
        W.append(d)
        WS.append(s)
    # ---- v95 (Aras 21:15 UTC "referance lines are not matching"): main wall ends within 0.40 m of a crossing wall's
    # line go to the crossing point of the two lines; doors / windows keep their place (offset corrected)
    def snap_ends(ws_, lines_, tol=0.40):
        """v95/v99: each wall end within tol of the crossing of its line with a non-parallel wall line (same floor,
        crossing within that wall's length + tol) moves to that crossing; returns the begin shift per wall"""
        shifts, n_ = [0.0] * len(ws_), 0
        for i_, d_i in enumerate(ws_):
            if id(d_i) in RAIL_IDS:
                continue                                # rails keep their drawn ends (2 mm off the walls)
            for end_ in ("begCoordinate", "endCoordinate"):
                b_, e_ = d_i["begCoordinate"], d_i["endCoordinate"]
                ux, uy = e_["x"] - b_["x"], e_["y"] - b_["y"]
                ln = math.hypot(ux, uy) or 1.0
                ux, uy = ux / ln, uy / ln
                E_ = d_i[end_]
                best = None
                for d_j in lines_:
                    if d_j is d_i or d_j["floorIndex"] != d_i["floorIndex"]:
                        continue
                    if id(d_j) in RAIL_IDS:
                        continue                        # a storey wall end never moves to the line of a rail
                    bj, ej = d_j["begCoordinate"], d_j["endCoordinate"]
                    vx, vy = ej["x"] - bj["x"], ej["y"] - bj["y"]
                    lj = math.hypot(vx, vy) or 1.0
                    vx, vy = vx / lj, vy / lj
                    den = ux * vy - uy * vx
                    if abs(den) < 0.5:
                        continue
                    t = ((bj["x"] - b_["x"]) * vy - (bj["y"] - b_["y"]) * vx) / den
                    X = (b_["x"] + ux * t, b_["y"] + uy * t)
                    dist = math.hypot(X[0] - E_["x"], X[1] - E_["y"])
                    sj = (X[0] - bj["x"]) * vx + (X[1] - bj["y"]) * vy
                    if dist <= tol and -tol <= sj <= lj + tol and (best is None or dist < best[0]):
                        best = (dist, X)
                if best and best[0] > 1e-4:
                    if end_ == "begCoordinate":
                        shifts[i_] += (E_["x"] - best[1][0]) * ux + (E_["y"] - best[1][1]) * uy
                    d_i[end_] = P(*best[1])
                    n_ += 1
        return shifts, n_
    RAIL_IDS = set(id(d_) for d_, s_ in zip(W, WS) if s_.get("tag") == "guard rail")
    sh_, n_snap = snap_ends(W, W)                       # v99: ALL walls (runs, roof infill, rails, lift core)
    # ---- v101 (Aras 22:03 UTC): a glass end on another (solid) wall's line stops at that wall's near face
    def body_band(d_j, s_j):
        """unit normal pointing to the body side of wall d_j and its thickness"""
        bj, ej = d_j["begCoordinate"], d_j["endCoordinate"]
        vx, vy = ej["x"] - bj["x"], ej["y"] - bj["y"]
        lj = math.hypot(vx, vy) or 1.0
        vx, vy = vx / lj, vy / lj
        st_j = "Composite" if s_j["k"][0] == "ex" else "Basic"
        nx, ny = (vy, -vx) if BODY[st_j] == "right" else (-vy, vx)
        return bj, (vx, vy), lj, (nx, ny), s_j["k"][1]
    n_gl = 0
    for i_, (d_i, s_i) in enumerate(zip(W, WS)):
        if s_i["k"][0] != "gl":        # v118: glass walls only again (the v117 rail pull-back is taken out)
            continue
        for end_, oth_ in (("begCoordinate", "endCoordinate"), ("endCoordinate", "begCoordinate")):
            E_, O_ = d_i[end_], d_i[oth_]
            ux, uy = E_["x"] - O_["x"], E_["y"] - O_["y"]
            ln = math.hypot(ux, uy) or 1.0
            ux, uy = ux / ln, uy / ln
            cut = 0.0
            for d_j, s_j in zip(W, WS):
                if d_j is d_i or s_j["k"][0] == "gl" or d_j["floorIndex"] != d_i["floorIndex"]:
                    continue
                bj, v_, lj, n_, t_j = body_band(d_j, s_j)
                if abs(ux * v_[1] - uy * v_[0]) < 0.5:
                    continue
                off = (E_["x"] - bj["x"]) * n_[0] + (E_["y"] - bj["y"]) * n_[1]     # end across the other line
                along = (E_["x"] - bj["x"]) * v_[0] + (E_["y"] - bj["y"]) * v_[1]
                if abs(off) > 1e-3 or not (-1e-3 <= along <= lj + 1e-3):
                    continue
                cos_ = ux * n_[0] + uy * n_[1]          # < 0: the glass comes from the body side
                if cos_ < -0.5:
                    cut = max(cut, t_j / -cos_)
            # end to end with an outer wall on the same line: 3 mm gap, or Archicad joins them and the glass runs into its insulation
            if any(s_j["k"][0] == "ex" and d_j["floorIndex"] == d_i["floorIndex"] and s_j["ax"] == s_i["ax"] and
                   any(math.hypot(d_j[q]["x"] - E_["x"], d_j[q]["y"] - E_["y"]) < 0.002 for q in ("begCoordinate", "endCoordinate")) for d_j, s_j in zip(W, WS)):
                cut = max(cut, 0.003)
            if cut > 1e-4 and cut < ln - 0.3:
                d_i[end_] = P(E_["x"] - ux * cut, E_["y"] - uy * cut)
                if end_ == "begCoordinate":
                    sh_[i_] -= cut
                n_gl += 1
    log("glass ends pulled back to the face of the wall they meet: %d" % n_gl)
    for s_, d_ in zip(WS, sh_):
        if d_:
            s_["_db"] = s_.get("_db", 0.0) + d_
    log("reference lines: %d wall ends moved to the crossing of their lines (Outside body: composite %s, basic %s)" % (
        n_snap, BODY["Composite"], BODY["Basic"]))
    # ---- v116 (Aras's render pins 24 Dec: "railings needs to be more like railings", glass needs covers): every guard
    # rail = base shoe (metal) + glass pane + cap / handrail (metal), three walls stacked on the same line, no overlap
    n_rp = 0
    for d_, s_ in list(zip(W, WS)):
        if s_.get("tag") != "guard rail":
            continue
        z_, h_ = d_["zCoordinate"], d_["height"]
        for zz_, hh_, part_ in ((z_, RAIL_SHOE_H, "shoe"), (z_ + h_ - RAIL_CAP_H, RAIL_CAP_H, "cap")):
            e_ = dict(d_)
            e_["zCoordinate"], e_["height"] = round(zz_, 4), hh_
            if metal:
                e_["buildingMaterialId"] = metal
            q_ = dict(s_)
            q_["ops"], q_["part"] = [], part_
            W.append(e_)
            WS.append(q_)
            n_rp += 2 if part_ == "cap" else 0
        d_["zCoordinate"], d_["height"] = round(z_ + RAIL_SHOE_H, 4), round(h_ - RAIL_SHOE_H - RAIL_CAP_H, 4)
        if rail_glass:
            d_["buildingMaterialId"] = rail_glass
    log("guard rails: %d rails = shoe %.2f m + glass %.2f m + cap %.2f m (%d extra walls)%s" % (
        n_rp // 2, RAIL_SHOE_H, RAIL_H - RAIL_SHOE_H - RAIL_CAP_H, RAIL_CAP_H, n_rp, "" if metal else "  FLAG no steel / metal / aluminium building material found: shoe + cap keep the default material"))
    wg = ac.create("CreateWalls", "wallsData", W, "walls (%d runs + %d upper pieces and rails)" % (len(SEG), len(XW)))
    for s, g in zip(WS, wg):
        s["guid"] = g
    # ---- slabs: ground floors, first floor (wells, shafts, void left open), decks, half landings, ceilings
    SL = []

    def slab(x0, y0, x1, y1, level, fl, t=SLAB_T):
        SL.append({"level": round(level + dz(x0), 4), "floorIndex": fl, "thickness": t, "structureType": "Basic",
                   "referencePlaneLocation": "Top", "polygonCoordinates": rect(x0, y0, x1, y1)})
    for _t, x0, y0, x1, y1 in GFSLAB:
        slab(x0, y0, x1, y1, 0.0, 0)
        pit = [rect(a_ + SHAFT_T, b_ + SHAFT_T, a_ + d_ - SHAFT_T, b_ + d_ - SHAFT_T) for _n, a_, b_, _o, d_, _f in CORES if x0 < a_ < x1 and y0 < b_ < y1]
        if pit:                                          # the lift part goes 1.30 m down through the floor
            SL[-1]["holes"] = [{"polygonCoordinates": q_} for q_ in pit]
    def wall_under(ax, c, a, b, side):
        """thickness of the ground floor outer wall (composite or glass) under more than half of a slab edge, or 0.
        v104: side = where the slab lies from the line (1 = higher x / y, -1 = lower); only a wall whose body is on
        that side counts (k[2]: 1 = room and wall body on the higher side)"""
        for typ_, th_ in (("ex", 0.40), ("gl", GLASS_T)):
            if sum(max(0.0, min(b, s_["b"]) - max(a, s_["a"])) for s_ in SEG if s_["fl"] == 0 and s_["ax"] == ax
                   and abs(s_["c"] - c) < 1e-6 and s_["k"][0] == typ_ and s_["k"][3] == "f1" and s_["k"][2] == side) > 0.5 * (b - a):
                return th_
        return 0.0
    n_in = 0
    for _t, x0, y0, x1, y1 in F1SLAB + DECKS:
        # v59: with the outer walls inside the outline (v58) the slab cut them at 3.70: the slab stops at their inner face
        ins = (wall_under("v", x0, y0, y1, 1), wall_under("h", y0, x0, x1, 1), wall_under("v", x1, y0, y1, -1), wall_under("h", y1, x0, x1, -1))
        n_in += sum(1 for q in ins if q)
        slab(x0 + ins[0], y0 + ins[1], x1 - ins[2], y1 - ins[3], FLOOR_H, 1)
    log("first floor slabs + decks: %d edges stop at the inner face of the ground floor outer wall under them" % n_in)
    for _n, a_, b_, _o, d_, _f in CORES:                # cover of the lift shafts
        slab(a_, b_, a_ + d_, b_ + d_, 2 * FLOOR_H + 0.2, 1, 0.2)
    for x0, y0, x1, y1 in LAND:
        slab(x0, y0, x1, y1, FLOOR_H / 2.0, 0, 0.2)
    n_floor = len(SL)
    ceil = [r for r in ZR if r["ceil"]]
    for r in ceil:
        slab(r["cx0"], r["cy0"], r["cx1"], r["cy1"], r["fl"] * FLOOR_H + CEIL_H + 0.1, r["fl"], 0.10)
    sg = ac.create("CreateSlabs", "slabsData", SL, "slabs (%d ground floor, %d first floor + decks, %d half landings, %d ceilings at %.2f m)" % (
        len(GFSLAB), len(F1SLAB) + len(DECKS), len(LAND), len(ceil), CEIL_H))
    # v90 (Aras 12 Dec 18:56 UTC "push the slabs to the most bottom layer"): slabs to the back of the Display Order
    # (drawIndex 1 = Edit > Display Order > Send to Back) so zones, furniture, stairs and walls draw over them
    try:
        gs = [g for g in sg if g]
        n_bad = 0
        for i in range(0, len(gs), 200):
            r = ac.t("SetDetailsOfElements", {"elementsWithDetails": [{"elementId": {"guid": g}, "details": {"drawIndex": 1}} for g in gs[i:i + 200]]})
            n_bad += sum(1 for e in (r.get("executionResults") or []) if isinstance(e, dict) and e.get("success") is False)
        log("slabs sent to back (display order 1): %d of %d%s" % (len(gs) - n_bad, len(gs), "  FLAG" if n_bad else ""))
    except Exception as ex:
        log("FLAG slabs not sent to back (this Tapir may not take drawIndex): %s" % ex)
    try:
        fl_ = ac.t("GetAttributesByType", {"attributeType": "Fill"}).get("attributes") or []
        fid = fl_[0].get("attributeId") or {"guid": fl_[0].get("guid")}
        ff = {"use": False, "foregroundPen": 1, "backgroundPen": 0, "fillId": fid, "use3DHatching": False,
              "orientation": {"type": "Global", "origin": {"x": 0.0, "y": 0.0}, "matrix00": 1.0, "matrix10": 0.0,
                              "matrix01": 0.0, "matrix11": 1.0, "innerRadius": 0.0}}
        ac.t("ModifySlabs", {"slabsWithDetails": [{"elementId": {"guid": g}, "floorFill": ff} for g in sg if g]})
        log("slab cover fills off on the plan: %d slabs" % sum(1 for g in sg if g))
    except Exception as ex:
        log("FLAG slab cover fills not switched off: %s" % ex)
    # ---- stairs (flights homed on the ground floor, absolute heights, as v29)
    stg = ac.create("CreateStairs", "stairsData", [dict((k_, v_) for k_, v_ in q.items() if not k_.startswith("_")) for q in ST],
                    "single U stairs round the lifts (Aras's stair from the file defaults)")
    for q, g in zip(ST, stg):
        if not g:
            log("FLAG stair not made: %s (is the file a copy of N6_stair_base.pln with his Stair defaults?)" % q["_tag"])
    try:        # self-check: one element per core, on its planned footprint, from the floor to the first floor
        sgs = [(q, g) for q, g in zip(ST, stg) if g]
        for (q, g), bx in zip(sgs, boxes([g for _q, g in sgs])):
            w_ = (q["_box"][0], q["_box"][1], q["_box"][2], q["_box"][3], dz(q["_box"][0]) + FLOOR_H)
            g_ = (bx["xMin"], bx["yMin"], bx["xMax"], bx["yMax"], bx["zMax"])
            ok_ = all(abs(a_ - b_) < 0.06 for a_, b_ in zip(w_, g_))
            log("%sstair %s: x %.2f..%.2f, y %.2f..%.2f, top %.2f (planned x %.2f..%.2f, y %.2f..%.2f, top %.2f)" % (
                "" if ok_ else "FLAG ", q["_tag"], g_[0], g_[2], g_[1], g_[3], g_[4], w_[0], w_[2], w_[1], w_[3], w_[4]))
    except Exception as ex:
        log("FLAG stair self-check failed: %s" % ex)
    RD = []
    for (_n, lx_, ly_, op_, sd_, fw_), g in zip(CORES, stg):
        if op_ != "E" or not g:
            continue
        zl = 1.2                                        # height of the first landing: read from the treads, else about 1.2 m
        try:
            tr = (ac.t("GetSubelementsOfHierarchicalElements", {"elements": [{"elementId": {"guid": g}}]}).get("subelements") or [{}])[0].get("stairTreads") or []
            zz = [q["zMax"] for q in boxes([(t_.get("elementId") or t_).get("guid") for t_ in tr])
                  if q and q["xMin"] - 0.05 < lx_ - fw_ / 2.0 < q["xMax"] + 0.05 and q["yMin"] - 0.05 < ly_ - fw_ / 2.0 < q["yMax"] + 0.05]
            if zz and 0.8 < min(zz) < 1.6:
                zl = min(zz)
            else:
                log("FLAG stair railing: landing height not read, 1.20 m taken")
        except Exception as ex:
            log("FLAG stair railing: landing height not read (%s), 1.20 m taken" % str(ex)[:120])
        y_ = ly_ - fw_ + 0.05
        RD.append({"floorIndex": 0, "height": RAIL_H, "polylineCoordinates": [
            {"x": lx_ - fw_ + 0.22, "y": y_, "z": round(zl, 3)}, {"x": lx_, "y": y_, "z": round(zl, 3)}, {"x": lx_ + sd_, "y": y_, "z": 0.0}]})   # from the top: handrail on the stair side
        log("stair railing %s: first landing at +%.2f" % (_n, zl))
    ac.create("CreateRailingsFromPolyline", "railingsData", RD, "stair railings along the open first flight (Railing defaults of the file)")
    # ---- doors + windows
    doors, wins, folds = [], [], []
    for s in WS:
        if not s.get("guid"):
            continue
        for kind, p, w, h, sill in s["ops"]:
            e = {"ownerWallId": {"guid": s["guid"]}, "centerOffset": round(((s["b"] - p) if s["rev"] else (p - s["a"])) + s.get("_db", 0.0), 3),
                 "width": round(w, 3), "height": h, "sillHeight": sill}
            key = (s["fl"], s["ax"], round(s["c"], 3), round(p, 3))
            if kind == "fold":
                folds.append(e)
                continue
            if kind == "door" and key in SLIDE:
                e["_slide"] = True
            elif kind == "door" and w <= 1.0 + 1e-6 and key in DOORM:
                sd_, at_lo = DOORM[key]
                room_left = ((sd_ == "E") == (not s["rev"])) if s["ax"] == "v" else ((sd_ == "S") == (not s["rev"]))
                e["oSide"] = bool(room_left and s["k"][0] == "in")        # inner door into its room, outer door outward
                refl = at_lo != (not s["rev"])                             # hinge wanted at the jamb away from the wall's beginning
                if "--hinge-flip" in sys.argv:
                    refl = not refl
                if e["oSide"] and "--hinge-flip-oside" in sys.argv:
                    refl = not refl
                e["reflected"] = bool(refl)
            (doors if kind == "door" else wins).append(e)
    names = []
    try:
        fv_ = ac.t("GetFavoritesByType", {"elementType": "Door"})
        names = fv_.get("favorites") or fv_.get("favoriteNames") or (fv_ if isinstance(fv_, list) else [])
        names = [n if isinstance(n, str) else (n.get("name") or "") for n in names]
    except Exception as ex:
        log("door favorites not read: %s" % ex)
    sld = next((n for n in names if "sliding" in n.lower()), None)
    n_sl = sum(1 for e in doors if e.get("_slide"))
    for e in doors:
        if e.pop("_slide", False) and sld:
            e["favoriteName"] = sld
    log("door rule: %d hinged doors in room corners, %d mid-wall / wide / lift doors%s; %d doors 1.60 x 2.40 m" % (
        len(doors) - n_sl, n_sl, (" use the sliding favorite '%s'" % sld) if sld else
        ("  FLAG no Sliding Door favorite in the file: they stay hinged" if n_sl else ""),
        sum(1 for e in doors if abs(e["height"] - 2.4) < 1e-6)))
    hin = next((n for n in names if "internal" in n.lower()), None) or next((n for n in names if "generic" in n.lower()), None)
    n_h = 0
    for e in doors:        # v45: a favorite stays the tool default for the doors after it, so every door names its own
        if "favoriteName" not in e and hin:
            e["favoriteName"] = hin
            n_h += 1
    log("hinged doors: %d use favorite '%s'" % (n_h, hin) if hin else
        "FLAG hinged doors: no Internal / Generic Door favorite in the file: they take the tool default")
    log("door swing: %d hinged doors set (%d swing left of the wall direction, %d reflected)%s" % (
        sum(1 for e in doors if "oSide" in e), sum(1 for e in doors if e.get("oSide")), sum(1 for e in doors if e.get("reflected")),
        "".join("  [%s]" % f for f in ("--hinge-flip", "--hinge-flip-oside") if f in sys.argv)))
    dg = retry("CreateDoors", "doorsData", doors, "doors", ("oSide", "reflected"))
    try:        # proof line: door parts as Archicad reports them
        dd_ = ac.t("GetDetailsOfElements", {"elements": [{"elementId": {"guid": g}} for g in dg if g]}).get("detailsOfElements") or []
        cnt = {}
        for q in dd_:
            nm_ = (((q or {}).get("details") or {}).get("libPart") or {}).get("name") or "?"
            cnt[nm_] = cnt.get(nm_, 0) + 1
        n_slp = sum(v for k_, v in cnt.items() if "sliding" in k_.lower())
        log("door parts read back: %s" % ", ".join("%d x %s" % (v, k_) for k_, v in sorted(cnt.items()))
            + ("" if n_slp == (n_sl if sld else 0) else "  FLAG %d sliding parts, %d expected" % (n_slp, n_sl if sld else 0)))
    except Exception as ex:
        log("door parts not read back: %s" % str(ex)[:160])
    # v52: folding doors in the folding partitions, made AFTER the other doors (a part name per door, no favorite)
    fg, f_nm = [], None
    for f_nm in FOLD_PARTS:
        for e in folds:
            e["libraryPartName"] = f_nm
        fg = ac.create("CreateDoors", "doorsData", folds, "folding doors %.2f x %.2f m (%s)" % (FOLD_W, FOLD_H, f_nm))
        if any(fg):
            break
    try:
        dd_ = ac.t("GetDetailsOfElements", {"elements": [{"elementId": {"guid": g}} for g in fg if g]}).get("detailsOfElements") or []
        got_ = [(((q or {}).get("details") or {}).get("libPart") or {}).get("name") or "?" for q in dd_]
        n_ok = sum(1 for n_ in got_ if "fold" in n_.lower())
        log("folding doors read back: %d of %d are folding parts (%s)%s" % (
            n_ok, len(folds), ", ".join(sorted(set(got_))) or "none made", "" if n_ok == len(folds) else "  FLAG"))
    except Exception as ex:
        log("FLAG folding doors not read back: %s" % str(ex)[:160])
    ac.create("CreateWindows", "windowsData", wins, "windows")

    # ---- roofs: plates only (level = absolute underside at the low edge; home storey 1 for the upper roofs)
    def roof_el(pl):
        x0, y0, x1, y1 = pl["x0"], pl["y0"], pl["x1"], pl["y1"]
        if pl.get("abc"):       # v70 facet: pivot = the level line of the plane through its lowest corner, rising on its LEFT
            ga, gb = pl["abc"][0], pl["abc"][1]
            g_ = math.hypot(ga, gb)
            ux, uy = ((gb / g_, -ga / g_) if g_ > 1e-9 else (1.0, 0.0))
            lx, ly, lz = pl["zlow"]
            d = {"level": round(lz + dz(x0), 4), "thickness": PLATE_T, "structureType": "Basic",
                 "floorIndex": 1 if pl["lvl"] == 1 else 0, "polygonCoordinates": [P(*q) for q in pl["poly"]],
                 "pivotLine": {"begCoordinate": P(lx - 5.0 * ux, ly - 5.0 * uy), "endCoordinate": P(lx + 5.0 * ux, ly + 5.0 * uy)},
                 "angle": math.atan(g_)}
            if pl.get("hole_poly"):
                d["holes"] = [{"polygonCoordinates": [P(*q) for q in pl["hole_poly"]]}]
            mat = glass if pl["gl"] else wood
            if mat:
                d["buildingMaterialId"] = mat
            return d
        a, b = (x0, x1) if pl["ax"] == "x" else (y0, y1)
        fz = lambda c: pl["z0"] + (pl["z1"] - pl["z0"]) * (c - pl["c0"]) / (pl["c1"] - pl["c0"])
        za, zb = fz(a), fz(b)
        if pl["ax"] == "x":
            piv = ((x0, y1), (x0, y0)) if za <= zb else ((x1, y0), (x1, y1))    # the plane rises on the LEFT of the pivot line
        else:
            piv = ((x0, y0), (x1, y0)) if za <= zb else ((x1, y1), (x0, y1))
        ang = math.atan(abs(zb - za) / (b - a))
        # v67: a plate steeper than 0.75 rad (the glass north faces) is thinner, so that it is PLATE_T tall in a vertical cut
        # (v67 first run: the 0.20 m faces stood 0.4 m over the ridge line of the slopes)
        d = {"level": round(min(za, zb) + dz(x0), 4), "thickness": PLATE_T if ang < 0.75 else round(PLATE_T * math.cos(ang), 3), "structureType": "Basic",
             "floorIndex": 1 if pl["lvl"] == 1 else 0,
             "polygonCoordinates": [P(*q) for q in pl["poly"]] if pl.get("poly") else rect(x0, y0, x1, y1),
             "pivotLine": {"begCoordinate": P(*piv[0]), "endCoordinate": P(*piv[1])},
             "angle": math.atan(abs(zb - za) / (b - a))}
        if pl.get("hole"):
            d["holes"] = [{"polygonCoordinates": rect(*pl["hole"])}]
        mat = glass if pl["gl"] else wood
        if mat:
            d["buildingMaterialId"] = mat
        return d
    RF = [roof_el(p) for p in PL]
    rg = retry("CreateRoofs", "roofsData", RF, "roof plates + skylights + ramp", ("buildingMaterialId",))
    # ---- v75 columns: V arms (slanted round timber) + yard posts. CreateColumns makes them upright, ModifyColumns slants
    col_g = []            # v108: column guids kept for the story links (the name cg is used again for the WC walls)
    try:
        CD = [{"coordinates": {"x": round(fx, 4), "y": round(fy, 4), "z": 0.0}, "height": round(hz, 4), "width": POST_D, "circleBased": True,
               "floorIndex": 0} for fx, fy, _hx, _hy, hz in VCOL]
        CD += [{"coordinates": {"x": x_, "y": y_, "z": 0.0}, "height": FLOOR_H - SLAB_T, "width": 0.30, "circleBased": True, "floorIndex": 0}
               for x_, y_ in YPOST]
        if wood:
            for d_ in CD:
                d_["buildingMaterialId"] = wood
        cg = retry("CreateColumns", "columnsData", CD, "columns (%d V arms of %d V columns, %d yard posts)" % (len(VCOL), len(VCOL) // 2, len(YPOST)),
                   ("buildingMaterialId",))
        col_g = list(cg)
        MD = [{"elementId": {"guid": g}, "isSlanted": True, "slantAngle": round(math.atan2(hz, math.hypot(hx - fx, hy - fy)), 6),
               "slantDirectionAngle": round(math.atan2(hy - fy, hx - fx) - math.pi / 2.0, 6)} for g, (fx, fy, hx, hy, hz) in zip(cg, VCOL) if g]
        # slantDirectionAngle: measured on the first v75 build, Archicad leans the column 90 deg left of the angle given, so pi/2 is taken off
        ac.t("ModifyColumns", {"columnsWithDetails": MD})
        bb = boxes([g for g in cg[:len(VCOL)] if g])
        n_ok = 0
        for (fx, fy, hx, hy, hz), q in zip([v for v, g in zip(VCOL, cg) if g], bb):
            ok = q and abs(q["zMax"] - hz) < 0.35 and abs((q["xMin"] + q["xMax"]) / 2.0 - (fx + hx) / 2.0) < 0.3 and abs((q["yMin"] + q["yMax"]) / 2.0 - (fy + hy) / 2.0) < 0.3
            n_ok += 1 if ok else 0
        log("self-check V column arms (box centre between foot and head, top at the roof underside): %d of %d as designed%s" % (
            n_ok, len(VCOL), "" if n_ok == len(VCOL) else "  FLAG %d misses" % (len(VCOL) - n_ok)))
        if bb and bb[0]:
            log("  first arm: foot (%.2f, %.2f) head (%.2f, %.2f, %.2f) -> box x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f" % (
                VCOL[0][0], VCOL[0][1], VCOL[0][2], VCOL[0][3], VCOL[0][4], bb[0]["xMin"], bb[0]["xMax"], bb[0]["yMin"], bb[0]["yMax"], bb[0]["zMin"], bb[0]["zMax"]))
    except Exception as ex:
        log("FLAG columns: %s" % str(ex)[:300])
    try:        # v47 (Aras 10 Dec 11:49 UTC): vertical plate edges, set before the walls are trimmed to the plates
        # v66: one trim per edge of the outline and of the hole (the L roof has 6 edges, the roof with a hole 4 + 4)
        ac.t("ModifyRoofs", {"roofsWithDetails": [
            {"elementId": {"guid": g}, "edgeTrims": [{"trimType": "Vertical"}] * (len(p_.get("poly") or [0] * 4) + (4 if p_.get("hole") else 0) + len(p_.get("hole_poly") or []))}
            for g, p_ in zip(rg, PL) if g]})
        d0 = ac.t("GetDetailsOfElements", {"elements": [{"elementId": {"guid": g}} for g in rg if g]}).get("detailsOfElements") or []
        n_v = sum(1 for q in d0 if all(t_.get("trimType") == "Vertical"
                                       for t_ in (((q or {}).get("details") or {}).get("edgeTrims") or [{}])))
        log("roof plate edges vertical (read back): %d of %d plates" % (n_v, sum(1 for g in rg if g))
            + ("" if n_v == sum(1 for g in rg if g) else "  FLAG"))
    except Exception as ex:
        log("FLAG roof plate edges not set vertical: %s" % str(ex)[:300])
    # ---- trim the infill pieces to the ONE plate over each (one call per plate), read back, link fallback
    need, steep = {}, []
    for i, g in enumerate(rg):
        if not g:
            log("FLAG roof plate not made: %s" % PL[i]["tag"])
            continue
        un = [s["guid"] for s in WS if s.get("guid") and i in s.get("trim", [])]
        if not un:
            continue
        if abs(PL[i]["z1"] - PL[i]["z0"]) / abs(PL[i]["c1"] - PL[i]["c0"]) > 0.93:
            # v67: under a plate steeper than 0.75 rad the trim removed the whole piece (first v67 runs: open triangles
            # under the glass north faces); these pieces are cut by a SubtractionUpwards link to their plate instead
            steep += [{"targetId": {"guid": w_}, "operatorId": {"guid": g}, "operation": "SubtractionUpwards"} for w_ in un]
            continue
        for w_ in un:
            need.setdefault(w_, []).append(g)
        try:
            ac.t("TrimElements", {"elements": [{"elementId": {"guid": w_}} for w_ in un],
                                  "trimmingElement": {"guid": g}, "trimType": "KeepInside"})
        except Exception as ex:
            log("FLAG trim by %s refused: %s" % (PL[i]["tag"], ex))
    for s_ in WS:       # v70: the pieces under the faceted roof are cut by every facet over them
        if s_.get("guid") and s_.get("seo"):
            steep += [{"targetId": {"guid": s_["guid"]}, "operatorId": {"guid": rg[i]}, "operation": "SubtractionUpwards"}
                      for i in s_["seo"] if rg[i]]
    log("trim to roof: %d infill pieces, %d piece-plate pairs" % (len(need), sum(len(v) for v in need.values())))
    if steep:
        try:
            ac.t("CreateSolidElementLinks", {"solidLinks": steep})
            log("steep plates: %d infill pieces cut by a SubtractionUpwards link to their plate" % len(steep))
        except Exception as ex:
            log("FLAG steep plates: %d SubtractionUpwards links refused: %s" % (len(steep), str(ex)[:200]))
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
        log("trim read-back: %d of %d infill pieces trimmed by their plate" % (len(need) - len(short), len(need)))
    except Exception as ex:
        log("FLAG trim read-back failed: %s" % ex)
    if short:
        links = [{"targetId": {"guid": g}, "operatorId": {"guid": f_}, "operation": "SubtractionUpwards"}
                 for g, miss in short for f_ in miss]
        try:
            ac.t("CreateSolidElementLinks", {"solidLinks": links})
            log("FLAG %d infill pieces not trimmed: %d SubtractionUpwards links added instead" % (len(short), len(links)))
        except Exception as ex:
            log("FLAG %d infill pieces not trimmed and links refused: %s" % (len(short), ex))
    # ---- timber rails and door posts of the glass walls (Aras 25 Dec "Only rails and door posts"): beams at the foot (left
    # out at the doors) and at the head (along the roof underside), upright posts beside the doors, all inside the thickness
    # of the glass and cut out of it by links. Their plan lines are off: the plans keep the plain glass line
    def glass_frames():
        ok_w = [(s_, d_) for s_, d_ in zip(WS, W) if s_.get("guid") and s_.get("tag") != "guard rail"]
        bx_ = [(s_, q) for (s_, _d), q in zip(ok_w, boxes([s_["guid"] for s_, _d in ok_w])) if q]
        glz = [(s_, q) for s_, q in bx_ if s_["k"][0] == "gl"]
        BM, PO = [], []                                  # beams: (data, z low, z high, roof facets, run) / posts: (data, top z, run)
        n_run, n_door = 0, 0
        for s_, q in glz:
            if s_.get("tag") == "roof infill":
                continue
            v = s_["ax"] == "v"
            c0, c1, lo, hi = (q["xMin"], q["xMax"], q["yMin"], q["yMax"]) if v else (q["yMin"], q["yMax"], q["xMin"], q["xMax"])
            for o_, b_ in bx_:                           # an end inside a crossing wall stops at that wall's face
                if o_["ax"] == s_["ax"] or o_["fl"] != s_["fl"] or (v and o_["k"][0] == "gl"):
                    continue
                e0, e1, a0, a1 = (b_["yMin"], b_["yMax"], b_["xMin"], b_["xMax"]) if v else (b_["xMin"], b_["xMax"], b_["yMin"], b_["yMax"])
                if not (a0 - 0.01 <= (c0 + c1) / 2.0 <= a1 + 0.01):
                    continue
                if e0 - 0.005 <= lo < e1:
                    lo = e1
                if e0 < hi <= e1 + 0.005:
                    hi = e0
            n_run += 1
            mid, wd, z0 = (c0 + c1) / 2.0, c1 - c0, q["zMin"]
            pt = (lambda t: P(mid, t)) if v else (lambda t: P(t, mid))
            zr = lambda t: [under(c_, t, s_["fl"]) if v else under(t, c_, s_["fl"]) for c_ in (c0, c1)]
            base = {"floorIndex": s_["fl"], "width": round(wd, 4), "anchorPoint": "TopCenter", "circleBased": False,
                    "isWidthAndHeightLinked": False}
            if frame:
                base["buildingMaterialId"] = frame
            def beam(a, b, za, zb, h, fac=()):
                if b - a < 0.05:
                    return
                if za > zb:
                    a, b, za, zb = b, a, zb, za          # always from the low end up
                d = dict(base, begCoordinate=pt(a), endCoordinate=pt(b), zCoordinate=round(za, 4), height=round(h, 4))
                if zb - za > 1e-3:
                    d.update({"isSlanted": True, "slantAngle": round(math.atan((zb - za) / abs(b - a)), 6)})
                BM.append((d, za - h, zb, list(fac), (s_["fl"], s_["ax"], c0, c1, min(a, b), max(a, b))))
            # foot rail, open at the doors; posts 0.04 beside the opening = at the edge of the door frame
            cuts = []
            for kind, p, w, h, _sill in s_["ops"]:
                if kind != "door":
                    log("FLAG glass frame: a %s in the glass wall at %.2f is not framed" % (kind, s_["c"]))
                    continue
                n_door += 1
                for sg in (-1.0, 1.0):
                    e_ = p + sg * (w / 2.0 + 0.04 + DOOR_POST / 2.0)
                    if not (lo + DOOR_POST / 2.0 - 0.001 <= e_ <= hi - DOOR_POST / 2.0 + 0.001):
                        log("FLAG glass frame: no room for a post beside the door at %.2f / %.2f (floor %d)" % (s_["c"], p, s_["fl"]))
                        continue
                    zt = min(zr(e_)) - 0.06 if s_["k"][3] == "roof" else q["zMax"] - FRAME_H
                    d = {"coordinates": dict(pt(e_), z=round(z0, 4)), "height": round(zt - z0, 4),
                         "width": round(wd if v else DOOR_POST, 4), "depth": round(DOOR_POST if v else wd, 4), "coreAnchor": "Center",
                         "circleBased": False, "isWidthAndHeightLinked": False, "isSlanted": False}
                    if frame:
                        d["buildingMaterialId"] = frame
                    PO.append((d, zt, (s_["fl"], s_["ax"], c0, c1, e_, e_)))
                cuts.append((p - w / 2.0 - 0.04 - DOOR_POST, p + w / 2.0 + 0.04 + DOOR_POST))
            t = lo
            for a_, b_ in sorted(cuts) + [(hi, hi)]:
                beam(t, a_, z0 + FRAME_H, z0 + FRAME_H, FRAME_H)
                t = max(t, b_)
            # head rail: level under a floor; under the roof it follows each roof plane, 0.03 into it and cut by it
            if s_["k"][3] != "roof":
                beam(lo, hi, q["zMax"], q["zMax"], FRAME_H)
                continue
            br = [lo] + [x_ for x_, _z in N6_RP if not v and lo + 0.05 < x_ < hi - 0.05] + [hi]
            for a_, b_ in zip(br, br[1:]):
                za, zb = zr(a_ + 1e-4), zr(b_ - 1e-4)
                if None in za + zb:
                    log("FLAG glass frame: no roof over the head rail at %.2f (%.2f..%.2f)" % (s_["c"], a_, b_))
                    continue
                m_ = (mid, (a_ + b_) / 2.0) if v else ((a_ + b_) / 2.0, mid)
                fac = [i for i, p_ in enumerate(PL) if rg[i] and p_["lvl"] == s_["fl"] and p_.get("abc") and in_facet(p_, *m_)]
                beam(a_, b_, max(za) + 0.03, max(zb) + 0.03, FRAME_H + 0.03 + max(za) - min(za), fac)

        def off(guids, want):
            """how many boxes miss the wanted lowest / highest point by more than 0.02, and the first of them"""
            bad = [(w_, b_) for w_, b_ in zip(want, boxes(guids)) if not b_ or abs(b_["zMin"] - w_[0]) > 0.02 or abs(b_["zMax"] - w_[1]) > 0.02]
            return len(bad), (" e.g. wanted z %.2f..%.2f, got %s" % (bad[0][0][0], bad[0][0][1], "no box" if not bad[0][1] else
                              "%.2f..%.2f" % (bad[0][1]["zMin"], bad[0][1]["zMax"]))) if bad else ""
        bg = ac.create("CreateBeams", "beamsData", [b_[0] for b_ in BM], "timber rails of the glass walls")
        pg = ac.create("CreateColumns", "columnsData", [p_[0] for p_ in PO], "timber posts beside the doors in glass walls")
        for what, gs, want in (("rails", bg, [(b_[1], b_[2]) for b_ in BM]), ("door posts", pg, [(p_[0]["coordinates"]["z"], p_[1]) for p_ in PO])):
            pr = [(g, w_) for g, w_ in zip(gs, want) if g]
            n_b, eg = off([g for g, _w in pr], [w_ for _g, w_ in pr])
            log("glass frames, %s: %d of %d made, %d at another height than planned%s%s" % (
                what, len(pr), len(want), n_b, eg, "" if len(pr) == len(want) and not n_b else "  FLAG"))
        try:
            # "cut only": the rails lie above and below the plan's cut height, so the plan draws nothing of them
            r = [ac.t("ModifyBeams", {"beamsWithDetails": [{"elementId": {"guid": g}, "uncutProjectionMode": "Projected", "overheadProjectionMode": "Projected",
                                                            "displayOption": "CutOnly", "showReferenceAxis": "HideAlways"} for g in bg if g]}),
                 ac.t("ModifyColumns", {"columnsWithDetails": [{"elementId": {"guid": g}, "coreSymbolType": "Plain"} for g in pg if g]})]
            n_b = sum(1 for q in r for e in (q.get("executionResults") or []) if isinstance(e, dict) and e.get("success") is False)
            log("rails: plan lines off, posts without core cross%s" % ("  FLAG %d refused" % n_b if n_b else ""))
        except Exception as ex:
            log("FLAG rails: plan lines not switched off: %s" % str(ex)[:200])
        links = []
        L_ = lambda t_, o_, op: links.append({"targetId": {"guid": t_}, "operatorId": {"guid": o_}, "operation": op})
        def on(r_, s_, q):
            fl, ax, c0, c1, a, b = r_
            l0, l1, a0, a1 = (q["xMin"], q["xMax"], q["yMin"], q["yMax"]) if ax == "v" else (q["yMin"], q["yMax"], q["xMin"], q["xMax"])
            return s_["fl"] == fl and s_["ax"] == ax and abs(l0 - c0) < 0.01 and abs(l1 - c1) < 0.01 and min(a1, b) - max(a0, a) > -1e-6
        for g, (_d, z_, _t, fac, r_) in zip(bg, BM):
            if not g:
                continue
            for i in fac:
                L_(g, rg[i], "SubtractionUpwards")
            for s_, q in glz:
                if on(r_, s_, q):
                    L_(s_["guid"], g, "SubtractionUpwards" if fac else "Subtraction")
        for g, (_d, _t, r_) in zip(pg, PO):
            if not g:
                continue
            for g2, (_e, _z, _t2, fac, q_) in zip(bg, BM):
                if g2 and fac and q_[:4] == r_[:4] and q_[4] <= r_[4] <= q_[5]:
                    L_(g, g2, "SubtractionUpwards")
            for s_, q in glz:
                if on(r_, s_, q):
                    L_(s_["guid"], g, "Subtraction")
        n_b = 0
        for i in range(0, len(links), 200):
            r = ac.t("CreateSolidElementLinks", {"solidLinks": links[i:i + 200]})
            n_b += sum(1 for e in (r.get("executionResults") or []) if isinstance(e, dict) and e.get("success") is False)
        log("glass frames: %d glass walls, %d doors, %d rails, %d posts, %d links%s" % (
            n_run, n_door, len(BM), len(PO), len(links), "  FLAG %d links refused" % n_b if n_b else ""))
    try:
        glass_frames()
    except Exception as ex:
        log("FLAG glass frames not finished: %s" % str(ex)[:300])
    # ---- zones + framed labels, both floors. v52 (Aras 10 Dec 14:14 UTC "reshape the zones on the sections aswell to
    # not float outside of rooms"): each zone is as high as its room is clear (room_h), stands on the floor finish
    # (floor thickness 0) and is not linked to the storey above. Fields from the laptop probe of 10 Dec.
    # v91 (Aras 18:59 UTC "dont draw zones, next to each other like this, merge them"): pieces of one open space
    # (same floor + grp + name, touching) -> ONE zone with the union outline
    def touch(a, b):
        ox = min(a["cx1"], b["cx1"]) - max(a["cx0"], b["cx0"])
        oy = min(a["cy1"], b["cy1"]) - max(a["cy0"], b["cy0"])
        return (ox > 0.05 and oy > -0.25) or (oy > 0.05 and ox > -0.25)   # v102: a wall elsewhere on the shared line
                                                                          # pulls one clear edge back (staff lounge 0.07)

    def bridges(rs):
        """v102 (Aras 22:13 UTC "dont divide same functions that are next to each other"): the strip between two
        touching pieces whose clear edges stop short of each other (<= 0.25), over their common length"""
        out = []
        for i, a in enumerate(rs):
            for b in rs[i + 1:]:
                for lo, hi in ((a, b), (b, a)):
                    gx = hi["cx0"] - lo["cx1"]
                    oy0, oy1 = max(lo["cy0"], hi["cy0"]), min(lo["cy1"], hi["cy1"])
                    if 1e-4 < gx <= 0.25 and oy1 - oy0 > 0.05:
                        out.append({"cx0": lo["cx1"], "cx1": hi["cx0"], "cy0": oy0, "cy1": oy1})
                    gy = hi["cy0"] - lo["cy1"]
                    ox0, ox1 = max(lo["cx0"], hi["cx0"]), min(lo["cx1"], hi["cx1"])
                    if 1e-4 < gy <= 0.25 and ox1 - ox0 > 0.05:
                        out.append({"cx0": ox0, "cx1": ox1, "cy0": lo["cy1"], "cy1": hi["cy0"]})
        return out

    def outline(rs):
        """union of axis-aligned rectangles -> one loop of corner points (counter-clockwise), or None"""
        xs = sorted(set(round(v, 4) for r in rs for v in (r["cx0"], r["cx1"])))
        ys = sorted(set(round(v, 4) for r in rs for v in (r["cy0"], r["cy1"])))
        cov = set()
        for i in range(len(xs) - 1):
            for j in range(len(ys) - 1):
                mx, my = (xs[i] + xs[i + 1]) / 2.0, (ys[j] + ys[j + 1]) / 2.0
                if any(r["cx0"] < mx < r["cx1"] and r["cy0"] < my < r["cy1"] for r in rs):
                    cov.add((i, j))
        nxt = {}
        for i, j in cov:
            for (di, dj), a, b in (((0, -1), (i, j), (i + 1, j)), ((1, 0), (i + 1, j), (i + 1, j + 1)),
                                   ((0, 1), (i + 1, j + 1), (i, j + 1)), ((-1, 0), (i, j + 1), (i, j))):
                if (i + di, j + dj) not in cov:
                    if a in nxt:
                        return None                       # two spaces touch at a corner only
                    nxt[a] = b
        if not nxt:
            return None
        st = min(nxt)
        loop, c = [st], nxt[st]
        while c != st:
            loop.append(c)
            c = nxt.get(c)
            if c is None or len(loop) > len(nxt):
                return None
        if len(loop) != len(nxt):
            return None                                   # a hole or a second piece
        pts = [(xs[i], ys[j]) for i, j in loop]
        out = []
        for k, q in enumerate(pts):
            a_, b_ = pts[k - 1], pts[(k + 1) % len(pts)]
            if (a_[0] == q[0] == b_[0]) or (a_[1] == q[1] == b_[1]):
                continue
            out.append(q)
        return out
    # ---- furniture is laid out before the zones, so that each room name finds the emptiest place in its room
    empty = []
    for r in ZR:
        if r["kind"] and r["kind"] not in ("stair", "lift", "ustore", "tech0") and furnish(r) == 0:
            empty.append(r["name"])
    for nm, fl, x0, y0, x1, y1, kd in OUTSEAT:
        if furnish({"fl": fl, "kind": kd, "key": nm, "name": nm, "cx0": x0, "cy0": y0, "cx1": x1, "cy1": y1,
                    "x0": x0, "y0": y0, "x1": x1, "y1": y1}) == 0:
            empty.append(nm)
    for n_, x_, y_, fl_ in N6_PEOPLE:
        OBJ.append({"libraryPartName": n_, "coordinates": {"x": x_, "y": y_, "z": fl_ * FLOOR_H}, "angle": 0.0, "floorIndex": fl_})
    log("people: %d 3D figures (%d ground, %d first floor)" % (len(N6_PEOPLE), sum(1 for q in N6_PEOPLE if q[3] == 0), sum(1 for q in N6_PEOPLE if q[3] == 1)))
    log("tall parts kept off the windows: %d (%s)" % (len(NO_WIN), ", ".join(sorted(set(NO_WIN)))))
    clash_pass()
    META = [(e.pop("_rc", None), e.pop("_snap", None)) for e in OBJ]     # v98: private keys off before sending
    FREE = [(e["floorIndex"], m_[0]) for e, m_ in zip(OBJ, META) if m_[0]]

    def name_spot(r, w=None, h=2.3, taken=()):
        """middle of the name block (w x h; without w about 0.20 m per letter) where it covers the least furniture, wall and names"""
        w_, h_ = (w or max(2.0, 0.20 * len(r["name"]))) / 2.0, h / 2.0
        cx_, cy_ = (r["cx0"] + r["cx1"]) / 2.0, (r["cy0"] + r["cy1"]) / 2.0
        near = [(1.0, q) for f_, q in FREE if f_ == r["fl"]] + [(5.0, q) for q in taken]
        if r["kind"] == "stair":                         # beside the lift shaft
            near += [(3.0, (a_, b_, a_ + d_, b_ + d_)) for _n, a_, b_, _o, d_, _f in CORES]           # the shaft, then the flights round it (none on the door side)
            near += [(1.0, (a_ - f_ * (o_ != "W"), b_ - f_ * (o_ != "S"), a_ + d_ + f_ * (o_ != "E"), b_ + d_ + f_ * (o_ != "N"))) for _n, a_, b_, o_, d_, f_ in CORES]
        near += [(2.0, (min(c["p0"][0], c["p1"][0]) - 0.05, min(c["p0"][1], c["p1"][1]) - 0.05, max(c["p0"][0], c["p1"][0]) + 0.05,
                        max(c["p0"][1], c["p1"][1]) + 0.05)) for c in CUB if c["fl"] == r["fl"]]      # WC cubicle walls
        near = [(c_, q) for c_, q in near if q[0] < r["cx1"] + w_ and q[2] > r["cx0"] - w_ and q[1] < r["cy1"] + h_ and q[3] > r["cy0"] - h_]
        best = None
        nx, ny = int((r["cx1"] - r["cx0"]) / 0.25), int((r["cy1"] - r["cy0"]) / 0.25)
        for i_ in range(nx + 1):
            for k_ in range(ny + 1):
                x_, y_ = r["cx0"] + i_ * 0.25, r["cy0"] + k_ * 0.25
                b0, b1, b2, b3 = x_ - w_, y_ - h_, x_ + w_, y_ + h_
                inside_ = max(0.0, min(b2, r["cx1"]) - max(b0, r["cx0"])) * max(0.0, min(b3, r["cy1"]) - max(b1, r["cy0"]))
                c_ = 2.0 * (4.0 * w_ * h_ - inside_) + 0.01 * (abs(x_ - cx_) + abs(y_ - cy_))
                c_ += sum(k * max(0.0, min(b2, q[2]) - max(b0, q[0])) * max(0.0, min(b3, q[3]) - max(b1, q[1])) for k, q in near)
                if best is None or c_ < best[0] - 1e-9:
                    best = (c_, x_, y_)
        return best[1], best[2]
    for r in ZR:
        r["zh"], r["zh_max"] = room_h(r)
    groups, used = [], set()
    for k, r in enumerate(ZR):
        if k in used:
            continue
        g_ = [k]
        used.add(k)
        if r["grp"]:
            q = [k]
            while q:
                a = ZR[q.pop()]
                for m, b in enumerate(ZR):
                    if m not in used and b["fl"] == a["fl"] and b["grp"] == a["grp"] and b["name"] == a["name"] and touch(a, b):
                        used.add(m)
                        g_.append(m)
                        q.append(m)
        groups.append(g_)
    Z, ZR_ = [], []
    n_mg, n_split = 0, 0
    for g_ in groups:
        rs = [ZR[k] for k in g_]
        big_ = max(rs, key=lambda r: (r["cx1"] - r["cx0"]) * (r["cy1"] - r["cy0"]))
        poly = outline(rs + bridges(rs)) if len(rs) > 1 else None
        if len(rs) > 1 and poly is None:
            n_split += 1
            log("FLAG zones of %s (floor %d) not merged: their outline is not one loop" % (big_["name"], big_["fl"]))
        parts = [(big_, [P(x, y) for x, y in poly])] if poly else [(r, rect(r["cx0"], r["cy0"], r["cx1"], r["cy1"])) for r in rs]
        if poly:
            n_mg += len(rs) - 1
        for r, pc in parts:
            Z.append({"name": r["name"], "numberStr": r["code"], "floorIndex": r["fl"],
                      "height": round(r["zh"], 3), "floorThickness": 0.0, "relativeTopStory": 0, "topOffset": 0.0,
                      "bottomOffset": 0.0,
                      "geometry": {"polygonCoordinates": pc},
                      "stampPosition": P(*name_spot(r))})
            ZR_.append(r)
    log("zones merged: %d pieces joined into their open space, %d zones for %d rooms%s" % (
        n_mg, len(Z), len(ZR), "  FLAG %d groups left split" % n_split if n_split else ""))
    ZR0 = ZR
    ZR = ZRZ = ZR_
    try:
        have = zone_categories(ac)
        n_c = 0
        for z_, r in zip(Z, ZR):
            nm = ZCAT[CATN[r["cat"]]][0]
            if nm in have:
                z_["categoryAttributeId"] = have[nm]
                n_c += 1
        log("zone categories: %d of %d zones coloured by function group" % (n_c, len(Z)))
    except Exception as ex:
        log("FLAG zone categories not made: %s" % ex)
    zg = retry("CreateZones", "zonesData", Z, "zones (%d ground floor, %d first floor)" % (
        sum(1 for r in ZR if r["fl"] == 0), sum(1 for r in ZR if r["fl"] == 1)),
        ("height", "floorThickness", "relativeTopStory", "topOffset", "bottomOffset"))
    ZFAV = "Zone Label - Framed"
    LR = [(g, r, z_["stampPosition"]) for g, z_, r in zip(zg, Z, ZR) if g]

    def make_labels(at, cls):
        """framed name labels with their leader points at the given places (all three points: else Archicad takes its default place)"""
        return ac.create("CreateLabels", "labelsData", [dict({"favoriteName": ZFAV, "parentElementId": {"guid": g}, "begCoordinate": q,
                         "midCoordinate": q, "endCoordinate": q, "floorInd": r["fl"], "leaderLine": {"hasLeaderLine": False}}, **cls)
                         for (g, r, _q), q in zip(LR, at)], "zone labels (%s)" % ZFAV)

    def label_boxes(lb_):
        bx_ = ac.t("Get2DBoundingBoxes", {"elements": [{"elementId": {"guid": g}} for g in lb_]})
        bx_ = [_find(e, lambda o_: isinstance(o_, dict) and "xMax" in o_) for e in bx_.get("boundingBoxes2D") or bx_.get("boundingBoxes") or []]
        # Archicad's box always reaches 2.0 m right of the middle of the name: a frame narrower than 4 m is really 2 w - 4 wide
        return [(b["xMin"], b["yMin"], b["xMin"] + min(b["xMax"] - b["xMin"], 2.0 * (b["xMax"] - b["xMin"]) - 4.0), b["yMax"]) for b in bx_]
    AT, CLS = [q for _g, _r, q in LR], {"labelClass": "Symbol"}
    lb = make_labels(AT, CLS)
    if LR and not any(lb):
        CLS = {}
        lb = make_labels(AT, CLS)
    try:                                                   # the real size of every label is read, then it is made again on the best spot
        bx = label_boxes(lb)
        TK, new = {0: [], 1: []}, [None] * len(LR)
        for k in sorted(range(len(LR)), key=lambda k: (LR[k][1]["cx1"] - LR[k][1]["cx0"]) * (LR[k][1]["cy1"] - LR[k][1]["cy0"])):   # small rooms first
            b, r = bx[k], LR[k][1]
            w_, h_ = b[2] - b[0], b[3] - b[1]
            x_, y_ = name_spot(r, w_, h_, TK[r["fl"]])
            TK[r["fl"]].append((x_ - w_ / 2.0, y_ - h_ / 2.0, x_ + w_ / 2.0, y_ + h_ / 2.0))
            new[k] = P(AT[k]["x"] + x_ - (b[0] + b[2]) / 2.0, AT[k]["y"] + y_ - (b[1] + b[3]) / 2.0)
        lb2 = make_labels(new, CLS)
        if all(lb2):
            ac.t("DeleteElements", {"elements": [{"elementId": {"guid": g}} for g in lb]})
            bx = label_boxes(lb2)
        else:
            ac.t("DeleteElements", {"elements": [{"elementId": {"guid": g}} for g in lb2 if g]})
            log("FLAG zone labels stay on their first places")
        hit = lambda p, q: min(p[2], q[2]) - max(p[0], q[0]) > 0.05 and min(p[3], q[3]) - max(p[1], q[1]) > 0.05
        fl_ = [r["fl"] for _g, r, _q in LR]
        log("zone labels: %d, on another name %d, touching furniture %d" % (len(bx),
            sum(1 for a in range(len(bx)) if any(a != b and fl_[a] == fl_[b] and hit(bx[a], bx[b]) for b in range(len(bx)))),
            sum(1 for a in range(len(bx)) if any(f_ == fl_[a] and hit(bx[a], q) for f_, q in FREE))))
    except Exception as ex:
        log("FLAG zone labels not placed by their real size: %s" % str(ex)[:200])
    ZR = ZR0                                               # v91: furniture + checks per room again
    # ---- furniture (first floor objects: absolute height first; one probe object shows how Tapir reads z on floor 1)
    up = [e for e in OBJ if e["floorIndex"] == 1 and e.get("dimensions")]
    up += [e for e in OBJ if e["floorIndex"] == 1 and not e.get("dimensions")]
    if up:
        try:
            pr = json.loads(json.dumps(up[0]))
            pg_ = [g for g in ac.create("CreateObjects", "objectsData", [pr], "probe object on the first floor") if g]
            bx = boxes(pg_) if pg_ else []
            if bx and bx[0]:
                rel = bx[0]["zMin"] > pr["coordinates"]["z"] + FLOOR_H / 2.0
                log("first floor objects: probe at z %.2f came out at %.2f -> Tapir reads z %s" % (
                    pr["coordinates"]["z"], bx[0]["zMin"], "over the home storey: heights corrected" if rel else "as absolute"))
                if rel:
                    for e in up:
                        e["coordinates"]["z"] = round(e["coordinates"]["z"] - FLOOR_H, 4)
            else:
                log("FLAG first floor objects: the probe object was not made or not read; absolute heights kept")
            if pg_:
                ac.t("DeleteElements", {"elements": [{"elementId": {"guid": g}} for g in pg_]})
        except Exception as ex:
            log("FLAG first floor objects: probe failed (%s); absolute heights kept" % str(ex)[:200])
    og = retry("CreateObjects", "objectsData", OBJ, "furniture (%d ground floor, %d first floor)" % (len(OBJ) - len(up), len(up)),
               ("floorIndex",))
    if empty:
        log("FLAG rooms left without furniture: %s" % ", ".join(empty))
    # ---- lifts: the part ignores "dimensions", so A and B are set as parameters and the part moves to the middle of its shaft
    try:
        LF = [(g, c_) for g, c_ in zip([g for g, e in zip(og, OBJ) if e["libraryPartName"] == "Elevator"], CORES) if g]
        r_ = ac.t("SetGDLParametersOfElements", {"elementsWithGDLParameters": [
            {"elementId": {"guid": g}, "gdlParameters": [{"name": q, "value": round(c_[4] - 2 * SHAFT_T - 0.02, 3)} for q in ("A", "B")]} for g, c_ in LF]})
        bad_ = [q for q in r_.get("executionResults") or [] if isinstance(q, dict) and q.get("success") is False]
        if bad_:
            log("FLAG lift size: %s" % json.dumps(bad_)[:200])
        mv_ = []
        for (g, (_n, lx_, ly_, _o, sd_, _f)), q in zip(LF, boxes([g for g, _c in LF])):
            mv_.append({"elementId": {"guid": g}, "moveVector": {"x": round(lx_ + sd_ / 2.0 - (q["xMin"] + q["xMax"]) / 2.0, 4),
                                                                   "y": round(ly_ + sd_ / 2.0 - (q["yMin"] + q["yMax"]) / 2.0, 4), "z": 0.0}})
            in_ = sd_ - 2 * SHAFT_T
            log("lift %s: box %.2f x %.2f m, shaft inside %.2f m%s" % (_n, q["xMax"] - q["xMin"], q["yMax"] - q["yMin"], in_,
                "" if max(q["xMax"] - q["xMin"], q["yMax"] - q["yMin"]) <= in_ + 0.005 else "  FLAG"))
        ac.t("MoveElements", {"elementsWithMoveVectors": mv_})
    except Exception as ex:
        log("FLAG lifts not fitted to their shafts: %s" % str(ex)[:200])
    # ---- v98: accessible WC snapped by its built box (back on the plumbing wall, side on the end wall)
    sn_ = [(g, m_[1]) for g, m_ in zip(og, META) if g and m_[1]]
    if sn_:
        mv_ = []
        for (g, ((ps_, dlo_, fu_), (xa_, ya_))), bx in zip(sn_, boxes([g for g, _m in sn_])):
            if not bx:
                continue
            ua_, va_ = ("x", "y") if fu_ == 0.0 else ("y", "x")
            far_ = xa_ if ua_ == "x" else ya_
            pl_ = ya_ if va_ == "y" else xa_
            du = (far_ - bx[ua_ + "Max"]) if dlo_ else (far_ - bx[ua_ + "Min"])
            dv = (pl_ - bx[va_ + "Min"]) if ps_ == "lo" else (pl_ - bx[va_ + "Max"])
            mvx, mvy = (du, dv) if ua_ == "x" else (dv, du)
            mv_.append({"elementId": {"guid": g}, "moveVector": {"x": round(mvx, 4), "y": round(mvy, 4), "z": 0.0}})
        try:
            if mv_:
                ac.t("MoveElements", {"elementsWithMoveVectors": mv_})
            log("accessible WCs: %d 'WC Disabled' parts snapped to the plumbing + end wall (moves %s)" % (
                len(mv_), ", ".join("%.2f/%.2f" % (m["moveVector"]["x"], m["moveVector"]["y"]) for m in mv_)))
        except Exception as ex:
            log("FLAG accessible WC snap failed: %s" % str(ex)[:160])
    elif not any(e["libraryPartName"] == "WC Disabled" for e in OBJ):
        log("FLAG no 'WC Disabled' part placed")
    # ---- v98: tables / desks + the chairs and stools within 0.6 m = one group per set (Aras 21:57 UTC)
    import re as _re
    TB_ = _re.compile(r"(table|desk|workstation)", _re.I)
    CH_ = _re.compile(r"(chair|stool)", _re.I)
    items_ = [(g, e["libraryPartName"], e["floorIndex"], m_[0]) for g, e, m_ in zip(og, OBJ, META) if g and m_[0]]
    tabs_ = [i for i, it in enumerate(items_) if TB_.search(it[1])]
    near_ = lambda a, b, c: a[2] == b[2] and a[3][0] - c < b[3][2] and b[3][0] - c < a[3][2] and a[3][1] - c < b[3][3] and b[3][1] - c < a[3][3]
    par_ = {i: i for i in tabs_}
    def root_(i):
        while par_[i] != i:
            par_[i] = par_[par_[i]]
            i = par_[i]
        return i
    for a in tabs_:
        for b in tabs_:
            if a < b and near_(items_[a], items_[b], 0.05):
                par_[root_(a)] = root_(b)
    sets_ = {}
    for i in tabs_:
        sets_.setdefault(root_(i), []).append(items_[i][0])
    for i, it in enumerate(items_):
        if CH_.search(it[1]):
            best = None
            for t in tabs_:
                if near_(it, items_[t], 0.6):
                    best = root_(t)
                    break
            if best is not None:
                sets_[best].append(it[0])
    grp_ = [gs for gs in sets_.values() if len(gs) > 1]
    n_g = 0
    for i in range(0, len(grp_), 200):
        try:
            r_ = ac.t("CreateGroups", {"elementGroups": [{"elements": [{"elementId": {"guid": g}} for g in gs]} for gs in grp_[i:i + 200]]})
            n_g += sum(1 for e in (r_.get("groupGuids") or []) if isinstance(e, dict) and not e.get("error"))
        except Exception as ex:
            log("FLAG table groups not made: %s" % str(ex)[:160])
            break
    log("table groups: %d of %d sets grouped (%d parts)" % (n_g, len(grp_), sum(len(gs) for gs in grp_)))
    # ---- v93/v98: WC cubicles = thin generic walls (0.10, 2.40 m ASSUMED) + doors (2.00 m ASSUMED); v98: walls of two
    # rooms on one line with a gap <= 0.40 m (the wall between the rooms) become ONE wall through
    if CUB:
        def _pt(c_, off):
            L_ = math.hypot(c_["p1"][0] - c_["p0"][0], c_["p1"][1] - c_["p0"][1]) or 1.0
            return (c_["p0"][0] + (c_["p1"][0] - c_["p0"][0]) * off / L_, c_["p0"][1] + (c_["p1"][1] - c_["p0"][1]) * off / L_)
        CB = [dict(c_, dw=[(_pt(c_, o_), w_, c_.get("q")) for o_, w_ in c_["doors"]]) for c_ in CUB]
        n_join = 0
        merged = True
        while merged:
            merged = False
            for a_ in range(len(CB)):
                for b_ in range(a_ + 1, len(CB)):
                    A_, B_ = CB[a_], CB[b_]
                    if A_["fl"] != B_["fl"]:
                        continue
                    va = (A_["p1"][0] - A_["p0"][0], A_["p1"][1] - A_["p0"][1])
                    la = math.hypot(*va) or 1.0
                    ua = (va[0] / la, va[1] / la)
                    vb = (B_["p1"][0] - B_["p0"][0], B_["p1"][1] - B_["p0"][1])
                    lb = math.hypot(*vb) or 1.0
                    if abs(ua[0] * vb[1] / lb - ua[1] * vb[0] / lb) > 1e-3:
                        continue
                    if any(abs((q[0] - A_["p0"][0]) * ua[1] - (q[1] - A_["p0"][1]) * ua[0]) > 0.01 for q in (B_["p0"], B_["p1"])):
                        continue
                    ts = sorted([(0.0, 0), (la, 0)] + [(((q[0] - A_["p0"][0]) * ua[0] + (q[1] - A_["p0"][1]) * ua[1]), 1)
                                                       for q in (B_["p0"], B_["p1"])])
                    tb = sorted(t_ for t_, k_ in ts if k_ == 1)
                    gap = max(tb[0] - la, 0.0 - tb[1])
                    if gap > 0.40 or gap < -1e-6:
                        continue
                    t0, t1 = min(0.0, tb[0]), max(la, tb[1])
                    new_ = {"fl": A_["fl"], "p0": (A_["p0"][0] + ua[0] * t0, A_["p0"][1] + ua[1] * t0),
                            "p1": (A_["p0"][0] + ua[0] * t1, A_["p0"][1] + ua[1] * t1), "dw": A_["dw"] + B_["dw"]}
                    CB[a_] = new_
                    del CB[b_]
                    n_join += 1
                    merged = True
                    break
                if merged:
                    break
        CW_ = []
        for c_ in CB:
            b_, e_ = off_right(c_["p0"], c_["p1"], 0.05 if BODY["Basic"] == "left" else -0.05)
            CW_.append({"begCoordinate": b_, "endCoordinate": e_, "floorIndex": c_["fl"],
                        "zCoordinate": round(dz(c_["p0"][0]), 4), "height": 2.4, "structureType": "Basic",
                        "thickness": 0.10, "referenceLineLocation": "Outside"})
        if inner:
            for w_ in CW_:
                w_["buildingMaterialId"] = inner
        _sh, n_cs = snap_ends(CW_, W + CW_)              # v99: cubicle walls meet the room walls / each other
        cg = ac.create("CreateWalls", "wallsData", CW_, "WC cubicle walls (%d, %d joined through, %d ends to line crossings)" % (
            len(CW_), n_join, n_cs))
        cd_ = []
        for c_, g, w_d in zip(CB, cg, CW_):
            fb_, fe_ = w_d["begCoordinate"], w_d["endCoordinate"]     # v99: offsets on the FINAL (snapped) line
            for (qx, qy), w_, qi in c_["dw"]:
                if g:
                    off = (qx - fb_["x"]) * (fe_["x"] - fb_["x"]) + (qy - fb_["y"]) * (fe_["y"] - fb_["y"])
                    off /= math.hypot(fe_["x"] - fb_["x"], fe_["y"] - fb_["y"]) or 1.0
                    left_ = True if qi is None else ((fe_["x"] - fb_["x"]) * (qi[1] - fb_["y"]) -
                                                     (fe_["y"] - fb_["y"]) * (qi[0] - fb_["x"]) > 0)
                    e = {"ownerWallId": {"guid": g}, "centerOffset": round(off, 3), "width": w_, "height": 2.0,
                         "sillHeight": 0.0, "oSide": bool(left_), "reflected": False}     # opens into its cubicle
                    if hin:
                        e["favoriteName"] = hin
                    cd_.append(e)
        dgc = retry("CreateDoors", "doorsData", cd_, "WC cubicle doors", ("oSide", "reflected"))
        log("WC cubicles: %d of %d walls, %d of %d doors%s" % (sum(1 for g in cg if g), len(CW_), sum(1 for g in dgc if g),
            len(cd_), "" if all(cg) and all(dgc) else "  FLAG"))
    cnt_p = {}
    for e in OBJ:
        cnt_p[e["libraryPartName"]] = cnt_p.get(e["libraryPartName"], 0) + 1
    log("furniture parts: %s" % ", ".join("%d x %s" % (v_, k_) for k_, v_ in sorted(cnt_p.items())))
    log("seats / workplaces placed: %s" % ", ".join("%s %d" % kv for kv in sorted(SEATS.items())))
    if SEATS.get("seat", 0) != 80:
        log("FLAG conference hall: %d seats placed, 80 wanted (Aras 10 Dec 13:17 UTC)" % SEATS.get("seat", 0))

    # ---- SELF-CHECK: read the built heights back (nothing may float or poke through)
    # ---- v108 story links: top of walls, yard posts and zones linked to the story above (Home + 1), tops unchanged
    def link_tops(cmd, key, rows, what):
        """rows = (guid, stories up, top offset from that story)"""
        rows = [x for x in rows if x[0]]
        if not rows:
            log("story links %s: nothing to link" % what)
            return
        try:
            b0 = boxes([x[0] for x in rows])
        except Exception as ex:
            b0 = []
            log("FLAG story links %s: boxes not read before linking: %s" % (what, str(ex)[:160]))
        n = 0
        for i in range(0, len(rows), 200):
            part = [{"elementId": {"guid": g}, "relativeTopStory": up, "topOffset": round(off, 4)} for g, up, off in rows[i:i + 200]]
            try:
                ac.t(cmd, {key: part})
                n += len(part)
            except Exception as ex:
                log("FLAG story links %s: %s refused a batch of %d: %s" % (what, cmd, len(part), str(ex)[:200]))
        moved = 0
        try:
            b1 = boxes([x[0] for x in rows]) if b0 else []
            for (g, _up, _off), q0, q1 in zip(rows, b0, b1):
                if q0 and q1 and (abs(q0["zMax"] - q1["zMax"]) > 0.02 or abs(q0["zMin"] - q1["zMin"]) > 0.02):
                    moved += 1
                    if moved <= 8:
                        log("FLAG story links %s: %s moved: z %.3f..%.3f -> %.3f..%.3f" % (what, g, q0["zMin"], q0["zMax"], q1["zMin"], q1["zMax"]))
        except Exception as ex:
            log("FLAG story links %s: boxes not read after linking: %s" % (what, str(ex)[:160]))
        log("story links %s: %d of %d top-linked to the story above, %d moved%s" % (what, n, len(rows), moved, "  FLAG" if moved or n < len(rows) else ""))
    try:
        link_tops("ModifyWalls", "wallsWithDetails",
                  [(g, 1, d["zCoordinate"] + d["height"] - FLOOR_H) for g, d, s_ in zip(wg, W, WS) if s_.get("tag") != "guard rail"],
                  "walls (Home + 1)")
        link_tops("ModifyColumns", "columnsWithDetails", [(g, 1, -SLAB_T) for g in col_g[len(VCOL):]], "yard posts (Home + 1)")
        link_tops("ModifyZones", "zonesWithDetails", [(g, 1, r["zh"] - FLOOR_H) for g, r in zip(zg, ZRZ)], "zones (Home + 1)")
        arms_ = [(g, 2 if hz >= 2 * FLOOR_H - 0.5 else 1, hz) for g, (_fx, _fy, _hx, _hy, hz) in zip(col_g, VCOL)]
        link_tops("ModifyColumns", "columnsWithDetails", [(g, up, hz - up * FLOOR_H) for g, up, hz in arms_ if up == 2], "V arms to the main roof (Home + 2)")
        link_tops("ModifyColumns", "columnsWithDetails", [(g, up, hz - up * FLOOR_H) for g, up, hz in arms_ if up == 1], "low V arms (Home + 1)")
        link_tops("ModifyStairs", "stairsWithDetails", [(g, 1, q["zCoordinate"] + q["totalHeight"] - FLOOR_H) for g, q in zip(stg, ST)
                                                         if abs(q["totalHeight"] - FLOOR_H) < 0.01], "stairs (Home + 1)")
        log("story links NOT set: guard rails, WC cubicle walls (see the header)")
    except Exception as ex:
        log("FLAG story links not set: %s" % str(ex)[:300])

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
                    if bad <= 12:
                        log("FLAG self-check %s: %s %s = %.3f, must be %.3f" % (what, tag, key, b[key], want))
        log("self-check %s: %d of %d as designed" % (what, len(rows) - min(bad, len(rows)), len(rows)) + ("" if not bad else "  FLAG %d misses" % bad))
    check("roof plates (lowest underside)", [(g, p["tag"], [("zMin", (p["zlow"][2] if p.get("abc") else min(zpl(p, p["x0"], p["y0"]), zpl(p, p["x1"], p["y1"]))) + dz(p["x0"]), 0.08)])
                                            for g, p in zip(rg, PL)])
    wx = lambda s: dz(s["c"] if s["ax"] == "v" else s["a"])
    check("wall runs (foot on their floor, top as designed)",
          [(s.get("guid"), "floor %d %s wall at %.2f (%.2f..%.2f)" % (s["fl"], s["ax"], s["c"], s["a"], s["b"]),
            [("zMin", s["fl"] * FLOOR_H + wx(s), 0.05 + (FRAME_H if s["k"][0] == "gl" else 0.0)),     # glass stands on its foot rail
             ("zMax", s["top"] + wx(s), 0.12)]) for s in SEG])
    check("roof infill pieces (top = highest underside of their plane)",
          [(s.get("guid"), "floor %d %s infill at %.2f (%.2f..%.2f)" % (s["fl"], s["ax"], s["c"], s["a"], s["b"]),
            [("zMax", s["exp"] + wx(s), 0.15)]) for s in XW if "exp" in s])
    check("stair flights (rise %.2f m each)" % (FLOOR_H / 2.0),
          [(g, q["_tag"], [("zMin", q["zCoordinate"], 0.25), ("zMax", q["zCoordinate"] + FLOOR_H, 0.25)]) for g, q in zip(stg, ST)])
    check("first floor furniture (stands on +%.2f)" % FLOOR_H,
          [(g, e["libraryPartName"], [("zMin", FLOOR_H + dz(e["coordinates"]["x"]), 0.1)]) for g, e in zip(og, OBJ) if e.get("floorIndex") == 1 and e["libraryPartName"] in FLOOR_PARTS][:60])
    check("zones (stand on their floor, top = the room's clear height: nothing above the slab, ceiling or roof underside)",
          [(g, "F%d %s" % (r["fl"], r["name"]), [("zMin", r["fl"] * FLOOR_H + dz(r["x0"]), 0.06),
                                                  ("zMax", r["fl"] * FLOOR_H + r["zh"] + dz(r["x0"]), 0.06)]) for g, r in zip(zg, ZRZ)])
    # ---- board data (zones only; the board script v8 reads one storey and is NOT run on this version)
    try:
        os.makedirs(os.path.dirname(BOARD_JSON), exist_ok=True)
        with open(BOARD_JSON, "w", encoding="utf-8") as f_:
            json.dump({"version": VERSION, "x_split": X_SPLIT, "dz_x_split": PUB_DZ, "floor_h": FLOOR_H, "wings": [],
                       "zones": [{"name": z_["name"], "fi": r["fl"], "poly": z_["geometry"]["polygonCoordinates"], "no": 0,
                                  "code": r["code"], "area": round(r["area"], 1)} for z_, r in zip(Z, ZRZ)]}, f_, indent=1)
        log("board data: %s (%d zones, no wings: board v8 does not fit two storeys)" % (BOARD_JSON, len(Z)))
    except Exception as ex:
        log("FLAG board data not written: %s" % ex)
    # ---- room report: program area, proportion, height
    log("")
    log("ROOMS (clear size inside the walls; height = %.2f m ceiling in small rooms, else to the slab or the roof "
        "underside, lowest-highest; the zone is as high as the lowest):" % CEIL_H)
    by_code, n_bad = {}, 0
    for r in ZR:
        w_, h_ = r["cx1"] - r["cx0"], r["cy1"] - r["cy0"]
        ht = "%.2f" % r["zh"] if r["zh_max"] - r["zh"] < 0.01 else "%.2f-%.2f" % (r["zh"], r["zh_max"])
        flag = ""
        if r["cat"] != "circ" and not r["free"] and r["kind"] not in ("wc", "store", "ustore", "stair", "lift"):
            if r["minside"] < 2.4 - 1e-6 or r["ratio"] > 2.05:
                flag = "  FLAG proportion"
                n_bad += 1
        log("  F%d %-9s %-36s %5.2f x %5.2f m = %6.1f m2  height %s%s" % (r["fl"], r["code"] or "-", r["name"], w_, h_, r["area"], ht, flag))
        if r["code"]:
            by_code[r["code"]] = by_code.get(r["code"], 0.0) + r["area"]
    log("")
    log("AREA CHECK against the room program FINAL v5 with Aras's changes of 10 Dec (+-10 %; rooms sized to the 6 m grid):")
    n_off = 0
    for code in sorted(PROG, key=lambda c: [float(x) if x.isdigit() else 0.0 for x in c.replace("/", ".").replace("+", ".").replace("-", ".").split(".")]):
        a = by_code.get(code)
        if a is None:
            log("  %-9s not drawn (program %d m2)  FLAG" % (code, PROG[code]))
            n_off += 1
            continue
        d_ = 100.0 * (a - PROG[code]) / PROG[code]
        if abs(d_) > 10.0:
            n_off += 1
        log("  %-9s drawn %6.1f  program %4d  %+5.1f %%%s" % (code, a, PROG[code], d_, "" if abs(d_) <= 10.0 else "  FLAG"))
    for code in ("S", "9.4"):
        log("  %-9s drawn %6.1f  (no program row: stores / security rooms asked for on 10 Dec)" % (code, by_code.get(code, 0.0)))
    log("area check: %d program rows off by more than 10 %%; proportion check: %d rooms flagged" % (n_off, n_bad))
    # totals (Aras 10 Dec 09:30 UTC "total closed space" counts every floor; cap 4,000 m2 net, 09:33 UTC)
    net = dict(((b_, f_), sum(r["area"] for r in ZR if r["b"] == b_ and r["fl"] == f_)) for b_ in ("lab", "public") for f_ in (0, 1))
    gross = dict((b_, sum((r["x1"] - r["x0"]) * (r["y1"] - r["y0"]) for r in ZR if r["b"] == b_)) for b_ in ("lab", "public"))
    n_all, g_all = sum(net.values()), sum(gross.values())
    log("TOTALS, two storeys: net room area (inside the walls, corridors, halls, stairs included) research + education "
        "ground %.0f + first %.0f, public ground %.0f + first %.0f = %.0f m2%s; gross on the wall centre lines research + "
        "education %.0f + public %.0f = %.0f m2 (decks, terraces, ramp, atrium void not counted); net / gross %.0f %%" % (
            net[("lab", 0)], net[("lab", 1)], net[("public", 0)], net[("public", 1)], n_all,
            "" if n_all <= 4000.0 else "  FLAG over the 4,000 m2 cap", gross["lab"], gross["public"], g_all, 100.0 * n_all / g_all))
    log("%s built: %d walls, %d doors, %d windows, %d slabs, %d stair flights, %d roof plates, %d zones, %d furniture objects" % (
        VERSION, len(W), len(doors), len(wins), len(SL), len(ST), len(RF), len(Z), len(OBJ)))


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
            raise RuntimeError("STOP: %s does not exist and the stair base %s was not found (a copy of Aras's saved v54 with the template pens): make it or give --base <file>" % (TARGET, STAIR_BASE))
        shutil.copy2(base, TARGET)
        log("new file from the stair base: %s -> %s" % (base, TARGET))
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
    log("pens: template defaults kept (v56: no inversion; white background)")
    ac.t("SaveProject")
    log("saved %s" % TARGET)
    try:        # v40 (Aras 10 Dec 10:20 UTC): settings windows stay blocked after a build until the project is reopened
        ac.t("OpenProject", {"projectFilePath": TARGET})
        log("reopened %s" % TARGET)
    except Exception as ex:
        log("FLAG reopen refused (%s): close and reopen the project by hand" % str(ex)[:160])
    n_flag = sum(1 for s in LOG if "FLAG" in s)
    log("done in %.0f s, %d FLAG lines" % (time.time() - t0, n_flag))
    with open(os.path.join(LOG_DIR, "n6_building_%s_%s.txt" % (VERSION, time.strftime("%Y-%m-%d_%H%M"))), "w",
              encoding="utf-8") as f:
        f.write("\n".join(LOG))


if __name__ == "__main__":
    main()
