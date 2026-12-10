# -*- coding: utf-8 -*-
"""Bergama N6 research centre, building script v51 (10 Dec 2026): TWO STOREYS, THREE BODIES, DECKS + RAMP, NEW ENGINE.

Why (Aras 10 Dec 13:05-13:55 UTC, his list of 22 points + pins on the plan previews, plan revision 3 approved with
"this is all i guess start the build now"): "divide the building into more pieces and make connections like the example
building ... a ramp goes and connects into the buildings terraces, building is two floored"; "reduce the footprint of
the buildings and make it floored"; "the buildings top cover also works as a cover for the open circulation"; "please
dont end corridors like this. there should be a room at the end"; "dont put any sub enterances"; door widths by what
is carried in ("a 160x240 door at worst"); "the public building can be a single wing", cafe kitchen about 30 m2, cafe
with outdoor seats; "atrium needs be more centeral and circulation should start from atrium"; conference hall 80
seats, its service rooms in ONE strip; classrooms and seminar rooms "mergable with foldable doors", about square;
more storage, one store per lab type and for the classrooms; serving rooms beside the rooms they serve; play corner
away from the exhibition; WCs / baby / first aid off a side corridor, not on the exhibition; exhibition = its own
enclosed room with a controlled entry past security; "draw the walls as a single piece as long as you can"; lift and
stair side by side; low-traffic rooms at the ends; store under every stair; changing rooms straight off the entrance
hall; security room in the education body; ONE exhibition store near the exit; cafe open to the atrium, tables on the
roof terrace over the cafe side (that terrace's roof is HIS design: no roof drawn there); 13:55 "make the building
more 3D like make some differences in the roof according to the function or some kind of rule".

What v51 is (sizes not from the room program are DESIGN / ASSUMED; rooms are rectangles on wall centre lines, 6 m grid
with 3 m and 1.5 m sub lines; storey 4.00 m):
- RESEARCH body x -12..6. Ground floor y 18..-30 (labs, lab stores, wash-up, growth chambers; core lift | stair |
  entrance hall, changing rooms on the hall; riser + server at the north edge, waste + plant at the south end). First
  floor y 18..-18 (offices; staff lounge band y -9..-18 across the wing with the GLASS BOX x 6..12 over the main door).
- EDUCATION body x 12..48, y 0..18, two floors. Ground: conference hall 80 seats + stage at the west end with ONE
  service strip (backstage, technical + control, chair store), entrance core x 24..30 (security at the door, lobby,
  lift, stair, store under the stair with its door to the hall), janitor, farmer workshop + store, WCs, break lounge.
  First: seminar rooms 4.5 x 9 with a folding wall (merged 9 x 9), library + store, coffee bar + lobby at the top of
  the stair, classrooms 9 x 9 with a folding wall, classroom store, prep, teaching lab.
  CHANGED against plan revision 3: the ground floor security room stood between the entrance hall and the stair
  (x 24..27, y 9..12) and closed the stair off; it now sits at the entrance door (x 24..27, y 0..3) and that bay is
  the lobby in front of stair and lift.
- OUTDOOR LINKS at +4.00: deck between the bodies (x 6..12, y -9..0), gallery deck along the education body's south
  face (x 12..30, y -3..0) and the RAMP x 60 -> 12, y -6..-3, rising 0.00 -> +4.00 (1 in 12, ASSUMED, no landings
  drawn, NOT checked against the accessibility rules). The first floor roofs run on over the decks.
- PUBLIC building x 261..312, y 0..18, one wing. Exhibition block x 261..282 on two floors (own stair inside, entry
  control + security + ONE store at the atrium side), ATRIUM x 282..294 in the middle (double height, main entrance,
  lift + stair + store under it, gallery + visitors' lounge on the first floor), east part one storey: cafe open to
  the atrium, cafe kitchen, play corner, side corridor with first aid, baby room, WCs, janitor. Its roof is the CAFE
  TERRACE at +4.00 (tables, guard rail): NO roof drawn over it.
- WALLS: ONE element per straight run (a run only ends where the wall type or the level of what stands on it changes).
  Ground floor walls under the first floor: outer 4.00 m, inner 3.70 m (under the 0.30 slab). Walls under a folded
  roof: the long piece is LEVEL at the lowest roof underside on its line; the triangles between it and the folds are
  closed by separate infill pieces above (one per roof plane, raised and trimmed to that ONE plate: the method the
  laptop runs proved), so the plan shows one wall per run.
- ROOFS: folded chains, fold lines on the 6 m grid, ONE pitch 1 in 6, planes 6 m wide, vertical edges (as v47-v50).
  First floor bodies: underside +7.00 valley / +8.00 ridge. RULE BY FUNCTION (v51): over each body's entrance +
  gathering bays the chain is LIFTED 1.00 m, with a glass strip in the step: research = staff lounge + glass box
  (y -6..-18), education = entrance core with the coffee bar (x 24..30), public = atrium (x 282..294). Work rooms
  keep the low chain; the one-storey research tail (y -18..-30) has its own low chain +3.00 / +4.00.
  SKYLIGHTS (Aras 13:57 UTC "make some skylights into it"): a glass ribbon 2 m wide in the roof follows the first
  floor corridors (research x -2.5..-0.5, education y 6.5..8.5), a 5 m ribbon lies over the atrium void. Glass plates
  with the glass building material of the file (no frames drawn).
- STAIRS: Tapir CreateStairs, flights of 12 risers (0.1667 / 0.28 m, 1.20 m wide), half landing slab at +2.00, a
  store under every half landing (wall to the stair 1.80 m high). Lifts: shaft room + door only (no lift object).
- Folding walls are drawn as 0.08 m walls (the folding door object is not placed). Guard rails = 0.10 m walls 1.10 m.
- No beams, columns or structure (Aras places them). No board in this version (board v8 reads one storey).
- NOT VERIFIED: escape distances / number of exits with one outside door per body, ramp rules, stair rules.

Run on the PC with Archicad 30 + Tapir, the target file open:  python bergama_n6_building_v51.py --no-open --port N
Target Downloads\\Bergama\\output\\n6_building\\Bergama_N6_building_v51.pln = a fresh copy of the empty template
(--base <file>; nothing is renamed or moved by this script). Log: Downloads\\Bergama\\logs\\n6_building_v51_<date>.txt
Keep Archicad free of clicks while it runs (SaveProject fails on "ongoing user input").
"""
import colorsys, json, math, os, shutil, sys, time, urllib.request

VERSION = "v51"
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
VER = 3.0                 # lab veranda depth (teaching south face) = half a grid bay
GRID = 6.0                # structural grid 6 x 6 m (Aras 10 Dec 09:21 UTC); walls on grid or half-grid lines
S10 = 1.0 / 6.0           # v41: ONE pitch for every N6 roof plane: 1 in 6 (9.5 deg); was 1 in 10
EAVE = 1.5                # eave overhang on the long sides of the lab wings
Z_EAVE = 4.0              # lab eave: roof underside on the facade line (normal rooms to 4 m)
Z_VAL = 3.0               # roof underside in every valley (v41; was 3.2, public only)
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
LIFT = 1.0                                    # v51 roof rule: the chain is this much higher over entrance + gathering bays
RAIL_H = 1.1                                  # guard rails (ASSUMED)
Z_RDG = Z_VAL + S10 * GRID                    # every plane is one 6 m bay wide: ridge 1.00 m over the valley
Z1V, Z1R = FLOOR_H + Z_VAL, FLOOR_H + Z_RDG   # first floor bodies: roof underside +7.00 valley / +8.00 ridge
ROOMS = []
NOWIN = ("stair", "lift", "ustore", "void")
HIGHWIN = ("store", "wc", "change")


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
    ROOMS.append({"b": b, "fl": fl, "key": key, "name": name, "x0": x0, "y0": y0, "x1": x1, "y1": y1, "code": code,
                  "cat": cat, "kind": kind, "doors": list(doors), "open": tuple(open_to), "grp": grp, "glass": glass,
                  "win": win, "free": free, "pub": b == "public"})


# frame
RX0, RX1 = -12.0, 6.0          # research body
EX0, EX1 = 12.0, 48.0          # education body
PX0, PXA, PXB, PX1 = 261.0, 282.0, 294.0, 312.0    # public: exhibition | atrium | one-storey east part
LY1 = 18.0
# first floor slabs without a room on them (open decks, under the roofs or under Aras's own roof)
DECKS = [("deck between the bodies", 6.0, -9.0, 12.0, 0.0), ("gallery deck", 12.0, -3.0, 30.0, 0.0),
         ("cafe terrace on the roof", PXB, 0.0, PX1, LY1)]
GFSLAB = [("lab floor research", RX0, -30.0, RX1, LY1), ("lab floor education", EX0, 0.0, EX1, LY1),
          ("lab porch under the glass box", 6.0, -18.0, 12.0, -9.0), ("public floor", PX0, 0.0, PX1, LY1),
          ("public terrace", PXA, -3.0, PX1, 0.0)]
# first floor slabs inside the bodies (stair wells, lift shafts and the atrium void left open)
F1SLAB = [("research west band + corridor", -12.0, -18.0, 0.0, 18.0), ("research east band", 0.0, 0.0, 6.0, 18.0),
          ("research WC store", 3.0, -3.0, 6.0, 0.0), ("research stair arrival", 0.0, -9.0, 1.0, -3.0),
          ("research lounge + glass box", 0.0, -18.0, 12.0, -9.0),
          ("education west", 12.0, 0.0, 24.0, 18.0), ("education coffee bar + lobby", 24.0, 0.0, 30.0, 9.0),
          ("education lift lobby", 24.0, 9.0, 27.0, 12.0), ("education stair arrival", 24.0, 12.0, 30.0, 12.8),
          ("education east", 30.0, 0.0, 48.0, 18.0),
          ("exhibition", 264.0, 0.0, 282.0, 18.0), ("exhibition south-west", 261.0, 0.0, 264.0, 9.0),
          ("exhibition stair arrival", 261.0, 16.92, 264.0, 18.0), ("gallery", 282.0, 9.0, 288.0, 15.0),
          ("gallery north", 282.0, 15.0, 285.0, 18.0), ("gallery east", 288.0, 9.0, 294.0, 12.0),
          ("public stair arrival", 288.0, 12.0, 294.0, 12.8)]
# folding walls (Aras 13:17 + 13:45 UTC): (floor, axis, line, from, to)
FOLDW = [(1, "v", 39.0, 9.0, 18.0), (1, "v", 19.5, 9.0, 18.0)]
# guard rails on the first floor: (axis, line, from, to)
RAILS = [("v", 1.0, -8.9, -4.35), ("h", 0.0, 6.0, 12.0), ("v", 12.0, -9.0, -6.0), ("h", -3.0, 12.0, 30.0),
         ("v", 30.0, -3.0, 0.0), ("h", 12.8, 25.35, 29.85), ("h", 12.8, 289.35, 293.85), ("v", 288.0, 12.8, 15.0),
         ("v", 264.0, 9.0, 16.92), ("h", 9.0, 261.0, 264.0), ("h", 9.0, 282.0, 294.0),
         ("h", 18.0, 294.0, 312.0), ("v", 312.0, 0.0, 18.0), ("h", 0.0, 294.0, 312.0)]
# outdoor seating (Aras 13:14 UTC): (name, floor, x0, y0, x1, y1, furniture kind)
OUTSEAT = [("gallery deck", 1, 12.3, -2.8, 27.0, -0.2, "bench"), ("cafe terrace on the roof", 1, 294.4, 0.4, 311.6, 17.6, "cafe"),
           ("public terrace in front of the cafe", 0, 294.4, -2.8, 311.6, -0.2, "bench")]


def layout():
    W = 1.6   # wide door (Aras 13:12 UTC: 1.60 x 2.40 where large units come in)
    # ------------------------------------------------ RESEARCH body x -12..6: west band 9 | corridor 3 | east band 6
    b = "lab"
    R(b, 0, "labA", "Soil + water lab", -12, 6, -3, 18, "res", "5.1", [("E", 9, W)], kind="lab")
    R(b, 0, "stA", "Soil + water lab store", -12, 3, -3, 6, "serv", "S", [("E", None, W)], kind="store")
    R(b, 0, "instr", "Instrument + balance room", -12, -3, -3, 3, "res", "5.2", [("E", None, 1.0)], kind="lab")
    R(b, 0, "wash", "Wash-up + drying room", -12, -9, -3, -3, "res", "5.2", [("E", None, 1.0)], kind="lab")
    R(b, 0, "grow", "Growth chambers + seed suite", -12, -15, -3, -9, "res", "5.3/5.4", [("E", None, W)], kind="store")
    R(b, 0, "stB", "Plant + seed lab store", -12, -18, -3, -15, "serv", "S", [("E", None, W)], kind="store")
    R(b, 0, "labB", "Plant + seed lab", -12, -30, -3, -18, "res", "5.1", [("E", -21, W)], kind="lab")
    R(b, 0, "cor0", "Corridor", -3, -24, 0, 12, grp="rcore0")
    R(b, 0, "samp", "Sample receiving + prep", -3, 12, 6, 18, "res", "5.2", [("S", -1.5, W)], kind="lab")
    R(b, 0, "ris0", "Riser + server room", 0, 9, 6, 12, "serv", "9.1", [("W", None, 0.9)], kind="store", win="none")
    R(b, 0, "chem", "Chemical store", 0, 6, 6, 9, "serv", "5.2", [("W", None, 1.0)], kind="store")
    R(b, 0, "wcW0", "WC women", 0, 3, 6, 6, "serv", "5.5", [("W", None, 0.9)], kind="wc")
    R(b, 0, "wcM0", "WC men", 0, 0, 6, 3, "serv", "5.5", [("W", None, 0.9)], kind="wc")
    R(b, 0, "lift0", "Lift", 0, -3, 3, 0, doors=[("W", -1.5, 1.0, "slide")], kind="lift")
    R(b, 0, "cup0", "WC store", 3, -3, 6, 0, "serv", "9.3", [("N", None, 0.9)], kind="store")
    R(b, 0, "st0", "Stair", 0, -9, 4.5, -3, grp="rcore0", kind="stair")
    R(b, 0, "sst0", "Store under the stair", 4.5, -9, 6, -3, "serv", "S", [("W", -6.0, 0.8)], kind="ustore")
    R(b, 0, "hall0", "Entrance hall", 0, -15, 6, -9, doors=[("E", None, 1.8)], grp="rcore0", win="none")
    R(b, 0, "chW", "Changing room women", 0, -21, 3, -15, "staff", "7.5", [("N", None, 0.9)], kind="change")
    R(b, 0, "chM", "Changing room men", 3, -21, 6, -15, "staff", "7.5", [("N", None, 0.9)], kind="change")
    R(b, 0, "waste", "Waste store", 0, -24, 6, -21, "serv", "9.2", [("W", None, 1.0)], kind="store")
    R(b, 0, "plant", "Plant room", -3, -30, 6, -24, "serv", "", [("N", -1.5, W)], kind="store")
    # first floor y 18..-18: offices; lounge band across the wing with the glass box over the main door
    R(b, 1, "roff", "Research office + visiting desks", -12, 3, -3, 18, "off", "6.2+6.3", [("E", 9, 1.0)], kind="office")
    R(b, 1, "admin", "Administration office", -12, -3, -3, 3, "off", "6.5-6.10", [("E", None, 1.0)], kind="office")
    R(b, 1, "meet", "Meeting room", -12, -9, -3, -3, "off", "6.11", [("E", None, 1.0)], kind="table")
    R(b, 1, "cor1", "Corridor", -3, -9, 0, 12, grp="lng")
    R(b, 1, "osrv", "Office service + archive", -3, 12, 6, 18, "off", "6.12/6.13", [("S", -1.5, 1.0)], kind="store")
    R(b, 1, "lead", "Lead researchers' office", 0, 9, 6, 12, "off", "6.1", [("W", None, 0.9)], kind="single")
    R(b, 1, "dir", "Director", 0, 6, 6, 9, "off", "6.4", [("W", None, 0.9)], kind="single")
    R(b, 1, "wcW1", "WC women", 0, 3, 6, 6, "serv", "5.5", [("W", None, 0.9)], kind="wc")
    R(b, 1, "wcM1", "WC men", 0, 0, 6, 3, "serv", "5.5", [("W", None, 0.9)], kind="wc")
    R(b, 1, "lift1", "Lift", 0, -3, 3, 0, doors=[("W", -1.5, 1.0, "slide")], kind="lift")
    R(b, 1, "cup1", "WC store", 3, -3, 6, 0, "serv", "9.3", [("N", None, 0.9)], kind="store")
    R(b, 1, "st1", "Stair", 0, -9, 6, -3, kind="stair", open_to=("cor1",))
    R(b, 1, "lngA", "Staff lounge + recreation", -12, -15, 6, -9, "staff", "7.1/7.2", grp="lng", kind="lounge", win="big")
    R(b, 1, "lngB", "Staff lounge + recreation", -7.5, -18, 6, -15, "staff", "7.1/7.2", grp="lng", win="big", free=True)
    R(b, 1, "kit", "Staff kitchen", -12, -18, -7.5, -15, "staff", "7.3", [("E", None, 0.9)], kind="kitchen", win="high")
    R(b, 1, "gbox", "Glass sitting area", 6, -18, 12, -9, "staff", "7.1/7.2", [("N", 9, 1.0)], grp="lng", kind="lounge",
      glass="NES", win="none")
    # ------------------------------------------------ EDUCATION body x 12..48, y 0..18: north band 9 | corridor 3 | south 6
    R(b, 0, "stage", "Stage", 12, 6, 15, 18, "conf", "3.2", grp="conf", win="none", free=True)
    R(b, 0, "seat", "Conference hall (80 seats)", 15, 6, 24, 18, "conf", "3.1", [("E", 7.5, W)], grp="conf", kind="hall",
      win="high")
    R(b, 0, "back", "Backstage", 12, 0, 16.5, 6, "conf", "", [("N", 13.5, 0.9)], kind="change")
    R(b, 0, "tech", "Technical + control room", 16.5, 0, 21, 6, "conf", "3.4/9.4", [("N", None, 0.9)], kind="single")
    R(b, 0, "chst", "Chair store", 21, 0, 24, 6, "conf", "3.3", [("N", None, W)], kind="store")
    # v51: security at the entrance door; the bay x 24..27, y 9..12 is the lobby in front of stair + lift (in plan
    # revision 3 the security room stood there and closed the stair off)
    R(b, 0, "esec", "Security", 24, 0, 27, 3, "serv", "9.4", [("E", None, 0.9)], kind="single")
    R(b, 0, "ehA", "Entrance hall", 27, 0, 30, 9, doors=[("S", None, 1.8)], grp="ecore0", win="none")
    R(b, 0, "ehB", "Entrance hall", 24, 3, 27, 9, grp="ecore0")
    R(b, 0, "elB0", "Lobby", 24, 9, 27, 12, grp="ecore0")
    R(b, 0, "elift0", "Lift", 27, 9, 30, 12, doors=[("W", 10.5, 1.0, "slide")], kind="lift")
    R(b, 0, "est0", "Stair", 24, 12, 30, 16.5, grp="ecore0", kind="stair")
    R(b, 0, "esst", "Store under the stair", 24, 16.5, 30, 18, "serv", "S", [("W", 17.25, 0.8)], kind="ustore")
    R(b, 0, "ecor0", "Corridor", 30, 6, 42, 9, grp="ecore0")
    R(b, 0, "jan", "Janitor room", 30, 9, 33, 18, "serv", "7.4", [("S", None, 0.9)], kind="store")
    R(b, 0, "wshop", "Farmer workshop", 33, 9, 48, 18, "teach", "4.6", [("S", 37.5, W)], kind="workshop", win="big")
    R(b, 0, "wcW2", "WC women", 30, 0, 33, 6, "serv", "4.7/5.5", [("N", None, 0.9)], kind="wc")
    R(b, 0, "wcM2", "WC men", 33, 0, 36, 6, "serv", "4.7/5.5", [("N", None, 0.9)], kind="wc")
    R(b, 0, "brk", "Break lounge (workers + conference)", 36, 0, 42, 6, "staff", "7.1/7.2", [("N", 37, 1.0)], kind="lounge")
    R(b, 0, "wst", "Workshop store", 42, 0, 48, 9, "serv", "S", [("W", 7.5, W), ("N", 45, W)], kind="store")
    R(b, 1, "libst", "Library + seminar store", 12, 6, 15, 18, "serv", "S", [("E", 7.5, 1.0)], kind="store")
    R(b, 1, "lib", "Library", 12, 0, 24, 6, "teach", "4.5", [("N", 22, 1.0)], kind="lib", win="big")
    R(b, 1, "ecorW", "Corridor", 15, 6, 24, 9, grp="ecore1")
    R(b, 1, "sem1", "Seminar room 1", 15, 9, 19.5, 18, "teach", "4.2", [("S", 16, 1.0)], kind="table")
    R(b, 1, "sem2", "Seminar room 2", 19.5, 9, 24, 18, "teach", "4.2", [("S", 23, 1.0)], kind="table")
    R(b, 1, "elA", "Coffee bar + lobby", 24, 0, 30, 9, "pub", "1.4", [("S", None, 1.8)], grp="ecore1", kind="cafe", glass="S")
    R(b, 1, "elB", "Lobby", 24, 9, 27, 12, grp="ecore1")
    R(b, 1, "elift1", "Lift", 27, 9, 30, 12, doors=[("W", 10.5, 1.0, "slide")], kind="lift")
    R(b, 1, "est1", "Stair", 24, 12, 30, 18, grp="ecore1", kind="stair")
    R(b, 1, "ecor1", "Corridor", 30, 6, 42, 9, grp="ecore1")
    R(b, 1, "clsA", "Classroom A", 30, 9, 39, 18, "teach", "4.1", [("S", 31.5, 1.0)], kind="class", win="big")
    R(b, 1, "clsB", "Classroom B", 39, 9, 48, 18, "teach", "4.1", [("S", 40.5, 1.0)], kind="class", win="big")
    R(b, 1, "wcW3", "WC women", 30, 0, 33, 6, "serv", "4.7/5.5", [("N", None, 0.9)], kind="wc")
    R(b, 1, "wcM3", "WC men", 33, 0, 36, 6, "serv", "4.7/5.5", [("N", None, 0.9)], kind="wc")
    R(b, 1, "clst", "Classroom store", 36, 0, 39, 6, "serv", "S", [("N", None, 1.0)], kind="store")
    R(b, 1, "prep", "Prep room", 39, 0, 42, 6, "teach", "4.4", [("N", None, 0.9), ("E", None, 0.9)], kind="store")
    R(b, 1, "tlab", "Teaching lab", 42, 0, 48, 9, "teach", "4.3", [("W", 7.5, 1.0)], kind="lab")
    # ------------------------------------------------ PUBLIC building, single wing x 261..312, y 0..18
    b = "public"
    R(b, 0, "xst0", "Exhibition stair (up)", 261, 9, 264, 18, "pub", "2.1", grp="ex0", kind="stair")
    R(b, 0, "ex0b", "Exhibition, ground floor", 261, 0, 264, 9, "pub", "2.1", grp="ex0", win="high", free=True)
    R(b, 0, "ex0", "Exhibition, ground floor", 264, 0, 279, 18, "pub", "2.1", grp="ex0", kind="exh", win="high")
    R(b, 0, "exin", "Entry control", 279, 6, 282, 12, "pub", "2.1", [("E", None, W)], grp="ex0")
    R(b, 0, "sec", "Security", 279, 0, 282, 6, "serv", "9.4", [("E", None, 0.9)], kind="single")
    R(b, 0, "xsto", "Exhibition store", 279, 12, 282, 18, "serv", "S", [("W", None, W), ("E", None, W)], kind="store")
    R(b, 0, "atrA", "Atrium", 282, 0, 294, 12, "pub", "1.1", [("S", None, 1.8)], grp="atr0", kind="atrium", glass="S")
    R(b, 0, "atrB", "Atrium", 282, 12, 285, 18, "pub", "1.1", grp="atr0", free=True)
    R(b, 0, "atrC", "Atrium", 285, 12, 288, 15, "pub", "1.1", grp="atr0", free=True)
    R(b, 0, "plift0", "Lift", 285, 15, 288, 18, doors=[("S", 286.5, 1.0, "slide")], kind="lift")
    R(b, 0, "pst0", "Stair", 288, 12, 294, 16.5, grp="atr0", kind="stair")
    R(b, 0, "psst", "Store under the stair", 288, 16.5, 294, 18, "serv", "S", [("S", 291.0, 0.8)], kind="ustore")
    R(b, 0, "pcor", "Side corridor", 294, 9, 309, 12, grp="atr0")
    R(b, 0, "faid", "First aid", 294, 12, 297, 18, "pub", "1.9", [("S", None, 0.9)], kind="single")
    R(b, 0, "baby", "Baby room", 297, 12, 300, 18, "pub", "1.7", [("S", None, 0.9)], kind="rest")
    R(b, 0, "pwcW", "WC women", 300, 12, 304.5, 18, "serv", "1.10", [("S", None, 0.9)], kind="wc")
    R(b, 0, "pwcM", "WC men", 304.5, 12, 309, 18, "serv", "1.10", [("S", None, 0.9)], kind="wc")
    R(b, 0, "pjan", "Janitor + cleaning store", 309, 9, 312, 18, "serv", "9.3", [("W", 10.5, 0.9)], kind="store")
    R(b, 0, "cafe", "Cafe (open to the atrium)", 294, 0, 303, 9, "pub", "1.4", [("S", None, W)], grp="atr0", kind="cafe",
      glass="S")
    R(b, 0, "pkit", "Cafe kitchen", 303, 0, 307.5, 9, "pub", "1.5", [("N", None, 1.0), ("W", None, 0.9)], kind="kitchen",
      win="high")
    R(b, 0, "play", "Play corner", 307.5, 0, 312, 9, "pub", "1.8", [("N", None, 1.0)], kind="play", win="big")
    R(b, 1, "xst1", "Exhibition stair", 261, 9, 264, 18, "pub", "2.1", grp="ex1", kind="stair")
    R(b, 1, "ex1b", "Exhibition, first floor", 261, 0, 264, 9, "pub", "2.1", grp="ex1", win="high", free=True)
    R(b, 1, "ex1", "Exhibition, first floor", 264, 0, 282, 18, "pub", "2.1", [("E", 13.5, W)], grp="ex1", kind="exh",
      win="high")
    R(b, 1, "void", "Void over the atrium", 282, 0, 294, 9, grp="gal", kind="void", glass="S")
    R(b, 1, "galA", "Gallery + visitors' lounge", 282, 9, 288, 15, "pub", "1.3", grp="gal", kind="lounge")
    R(b, 1, "galB", "Gallery + visitors' lounge", 282, 15, 285, 18, "pub", "1.3", grp="gal", free=True)
    R(b, 1, "galC", "Gallery + visitors' lounge", 288, 9, 294, 12, "pub", "1.3", [("E", None, W)], grp="gal", free=True)
    R(b, 1, "plift1", "Lift", 285, 15, 288, 18, doors=[("S", 286.5, 1.0, "slide")], kind="lift")
    R(b, 1, "pst1", "Stair", 288, 12, 294, 18, grp="gal", kind="stair")


# ====================================================================== geometry from the rooms
SEG = []     # wall runs: fl, ax v (along y at x = c) / h (along x at y = c), a..b,
             # k = (ex / gl / in / fo, thickness, inside, mode f1 / roof / low / fixed)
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
                            elif any(f_ == fl and x_ == ax and abs(c_ - c) < 1e-6 and a_ - 1e-6 <= m <= b_ + 1e-6
                                     for f_, x_, c_, a_, b_ in FOLDW):
                                k = ("fo", 0.08, 0, mode)
                            else:
                                k = ("in", WALL_INT, 0, mode)
                    elif lo is not None or hi is not None:
                        r = lo or hi
                        sd = ("E" if lo else "W") if ax == "v" else ("N" if lo else "S")
                        k = ("gl", GLASS_T, -1 if lo else 1, mode) if sd in r["glass"] else ("ex", 0.36, -1 if lo else 1, mode)
                    if k is None:
                        run = None
                    elif run is not None and run["k"] == k and abs(run["b"] - a) < 1e-6:
                        run["b"] = b
                    else:
                        run = {"fl": fl, "ax": ax, "c": c, "a": a, "b": b, "k": k, "ops": []}
                        SEG.append(run)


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
                cl, ch = lo + 0.25 + w / 2.0, hi - 0.25 - w / 2.0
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
    WIN = {"std": (1.5, 1.5, 0.9, 0.9), "big": (2.4, 1.9, 0.5, 0.6), "high": (1.2, 0.5, 1.9, 1.2)}   # w, h, sill, gap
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
            s = seg_on(r["fl"], ax, c, (lo + hi) / 2.0)
            ins[sd] = 0.0 if s is None else 0.27 if s["k"][0] == "ex" else s["k"][1] / 2.0
        r["cx0"], r["cx1"] = r["x0"] + ins["W"], r["x1"] - ins["E"]
        r["cy0"], r["cy1"] = r["y0"] + ins["S"], r["y1"] - ins["N"]
        r["area"] = (r["cx1"] - r["cx0"]) * (r["cy1"] - r["cy0"])
        lw = sorted((r["cx1"] - r["cx0"], r["cy1"] - r["cy0"]))
        r["minside"], r["ratio"] = lw[0], lw[1] / lw[0]
        r["ceil"] = (r["cat"] != "circ" and r["kind"] not in ("atrium", "hall", "exh", "stair", "lift", "ustore", "void", "")
                     and (lw[0] < 3.6 or r["area"] < 16.0))


# ---------------------------------------------------------------------- roofs: plates only, no structure
def plate(x0, y0, x1, y1, ax, c0, z0, c1, z1, tag, lvl, gl=False):
    """one roof plane piece over a rectangle: underside z0 on the line ax = c0 and z1 on ax = c1 (ax x: tilts along x)"""
    if x1 - x0 > 0.05 and y1 - y0 > 0.05:
        PL.append({"x0": x0, "y0": y0, "x1": x1, "y1": y1, "ax": ax, "c0": c0, "z0": z0, "c1": c1, "z1": z1, "tag": tag,
                   "lvl": lvl, "gl": gl})


def plane(x0, y0, x1, y1, ax, c0, z0, c1, z1, tag, lvl, rib=None):
    """a roof plane; rib = (lo, hi) across the tilt axis: that band of the plane is a GLASS plate (skylight ribbon)"""
    if not rib:
        plate(x0, y0, x1, y1, ax, c0, z0, c1, z1, tag, lvl)
    elif ax == "y":
        plate(x0, y0, rib[0], y1, ax, c0, z0, c1, z1, tag, lvl)
        plate(rib[0], y0, rib[1], y1, ax, c0, z0, c1, z1, tag + " skylight", lvl, True)
        plate(rib[1], y0, x1, y1, ax, c0, z0, c1, z1, tag, lvl)
    else:
        plate(x0, y0, x1, rib[0], ax, c0, z0, c1, z1, tag, lvl)
        plate(x0, rib[0], x1, rib[1], ax, c0, z0, c1, z1, tag + " skylight", lvl, True)
        plate(x0, rib[1], x1, y1, ax, c0, z0, c1, z1, tag, lvl)


def zpl(p, x, y):
    c = x if p["ax"] == "x" else y
    return p["z0"] + (p["z1"] - p["z0"]) * (c - p["c0"]) / (p["c1"] - p["c0"])


def under(x, y, lvl):
    """lowest roof underside of that level over a point (floor 0.00 = 0); None where no plate is"""
    zs = [zpl(p, x, y) for p in PL if p["lvl"] == lvl and p["x0"] - 1e-6 <= x <= p["x1"] + 1e-6
          and p["y0"] - 1e-6 <= y <= p["y1"] + 1e-6]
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


def step_strip(ax, c, a, b, z_low, z_high):
    """glass strip that closes the step between a low plane and a lifted plane on a fold line"""
    XW.append({"fl": 1, "ax": ax, "c": c, "a": a, "b": b, "k": ("gl", GLASS_T, 0, "fixed"), "ops": [],
               "z0": z_low + PLATE_T, "top": z_high, "tag": "roof step glass strip"})


def roofs():
    """ONE pitch 1 in 6, planes one 6 m bay wide, fold lines on the grid (Aras 10 Dec 10:33 + 11:46 UTC). v51 rules
    (Aras 13:55-13:58 UTC "make some differences in the roof according to the function or some kind of rule", "make
    some skylights into it", "be creative with the roof"):
      1 LIFT  : over each body's entrance + gathering bays the chain is 1.00 m higher, a glass strip closes the step;
      2 LIGHT : a glass ribbon 2 m wide in the roof follows the first floor corridors, a 5 m one lies over the atrium;
      3 COVER : the planes run on over the decks, the gallery and the upper part of the ramp (Aras 13:07 UTC)."""
    # RESEARCH first floor, chain along y 18 -> -18. Lounge + glass box bays (y -6..-18) lifted. South of y 0 the
    # planes run on to x 12.6 over the deck and the glass box
    q, z = _chain(LY1, -18.0, Z1R, Z1V)
    for i in range(len(q) - 1):
        ya, yb = q[i], q[i + 1]
        up = LIFT if ya <= -6.0 + 1e-6 else 0.0
        top = ya + (OV if i == 0 else 0.0)
        bot = yb - (OV if i == len(q) - 2 else 0.0)
        rib = (-2.5, -0.5) if (-6.0 - 1e-6 <= yb and ya <= 12.0 + 1e-6) else None
        plane(RX0 - EAVE, bot, RX1 + EAVE, top, "y", yb, z[i + 1] + up, ya, z[i] + up, "research fold %d" % (i + 1), 1, rib)
        if ya <= 1e-6:
            plate(RX1 + EAVE, bot, 12.0 + OV, min(top, -0.3), "y", yb, z[i + 1] + up, ya, z[i] + up,
                  "research fold %d (over the deck + glass box)" % (i + 1), 1)
        if abs(ya + 6.0) < 1e-6:
            step_strip("h", ya, RX0, RX1, z[i], z[i] + LIFT)
    # RESEARCH ground floor tail y -18..-30: its own low chain
    q, z = _chain(-18.0, -30.0, Z_RDG, Z_VAL)
    for i in range(len(q) - 1):
        ya, yb = q[i], q[i + 1]
        plate(RX0 - EAVE, yb - (OV if i == len(q) - 2 else 0.0), RX1 + EAVE, ya, "y", yb, z[i + 1], ya, z[i],
              "research tail fold %d" % (i + 1), 0)
    # EDUCATION first floor, chain along x 12 -> 48, running on over the gallery deck and the ramp (to y -6.6). The
    # entrance core bay x 24..30 (coffee bar, lobby, stair) lifted
    q, z = _chain(EX0, EX1, Z1R, Z1V)
    for i in range(len(q) - 1):
        xa, xb = q[i], q[i + 1]
        core = abs(xa - 24.0) < 1e-6
        up = LIFT if core else 0.0
        x_hi = xb + (OV if i == len(q) - 2 else 0.0)
        rib = (6.5, 8.5) if (xa >= 18.0 - 1e-6 and not core) and xb <= 42.0 + 1e-6 else None
        tag = "education fold %d" % (i + 1)
        if i == 0:      # west overhang only north of the deck (the research planes cover the deck)
            plane(xa - OV, -0.3, x_hi, LY1 + EAVE, "x", xa, z[i] + up, xb, z[i + 1] + up, tag, 1, rib)
            plate(xa + OV, -6.6, x_hi, -0.3, "x", xa, z[i] + up, xb, z[i + 1] + up, tag + " (over the gallery + ramp)", 1)
        else:
            plane(xa, -6.6, x_hi, LY1 + EAVE, "x", xa, z[i] + up, xb, z[i + 1] + up, tag, 1, rib)
        if core:
            step_strip("v", xa, 0.0, LY1, z[i], z[i] + LIFT)
            step_strip("v", xb, 0.0, LY1, z[i + 1], z[i + 1] + LIFT)
    # PUBLIC: chain along x from the atrium's east face (294) westwards over atrium + exhibition; the two atrium bays
    # lifted, with the skylight over the void. NO roof over the cafe terrace x 294..312 (Aras's own design)
    q, z = _chain(PXB, PX0, Z1R, Z1V)
    for i in range(len(q) - 1):
        xa, xb = q[i], q[i + 1]                       # xa > xb
        atr = xb >= PXA - 1e-6
        up = LIFT if atr else 0.0
        plane(xb - (OV if i == len(q) - 2 else 0.0), (-3.3 if atr else -OV), xa + (OV if i == 0 else 0.0), LY1 + OV, "x",
              xb, z[i + 1] + up, xa, z[i] + up, "public fold %d" % (i + 1), 1, (2.0, 7.0) if atr else None)
        if abs(xb - PXA) < 1e-6:
            step_strip("v", xb, 0.0, LY1, z[i + 1], z[i + 1] + LIFT)
    # RAMP x 60 -> 12, y -6..-3: a sloped plate, top 0.00 -> +4.00 (1 in 12, ASSUMED)
    plate(12.0, -6.0, 60.0, -3.0, "x", 60.0, -PLATE_T, 12.0, FLOOR_H - PLATE_T, "ramp 1 in 12", 9)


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
            s["top"] = FLOOR_H if s["k"][0] in ("ex", "gl") else FLOOR_H - SLAB_T
            n_f1 += 1
            continue
        n_roof += 1
        over = []
        for i, p in enumerate(PL):
            if p["lvl"] != fl:
                continue
            lo, hi, c0, c1 = (p["y0"], p["y1"], p["x0"], p["x1"]) if s["ax"] == "v" else (p["x0"], p["x1"], p["y0"], p["y1"])
            if c0 - 0.05 <= s["c"] <= c1 + 0.05 and min(hi, s["b"]) - max(lo, s["a"]) > 0.05:
                over.append((i, max(lo, s["a"]), min(hi, s["b"])))
        pts = set([s["a"] + 0.02, s["b"] - 0.02, (s["a"] + s["b"]) / 2.0])
        for _i, lo, hi in over:
            pts.update((lo + 0.001, hi - 0.001))
        zs = [under(s["c"], t, fl) if s["ax"] == "v" else under(t, s["c"], fl) for t in sorted(pts)]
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
                XW.append({"fl": fl, "ax": s["ax"], "c": s["c"], "a": lo, "b": hi, "k": s["k"][:3] + ("infill",), "ops": [],
                           "z0": s["top"], "top": zmax + 0.3, "exp": zmax, "trim": [i], "tag": "roof infill"})
    for ax, c, a, b in RAILS:
        XW.append({"fl": 1, "ax": ax, "c": c, "a": a, "b": b, "k": ("in", 0.10, 0, "fixed"), "ops": [],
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


def stairs():
    h = FLOOR_H / 2.0
    # research: flights along x from x 1.0, half landing over the store at the east wall
    flight("research flight 1", "x", -8.25, 1.0, 1.0 + FLIGHT_L, 0.0)
    flight("research flight 2", "x", -3.75, 1.0 + FLIGHT_L, 1.0, h)
    LAND.append((1.0 + FLIGHT_L, -8.85, 5.73, -3.15))
    # education: flights along y from y 12.8, half landing over the store at the north wall
    flight("education flight 1", "y", 29.25, 12.8, 12.8 + FLIGHT_L, 0.0)
    flight("education flight 2", "y", 24.75, 12.8 + FLIGHT_L, 12.8, h)
    LAND.append((24.15, 12.8 + FLIGHT_L, 29.85, 17.73))
    # public atrium stair: the same
    flight("public flight 1", "y", 293.25, 12.8, 12.8 + FLIGHT_L, 0.0)
    flight("public flight 2", "y", 288.75, 12.8 + FLIGHT_L, 12.8, h)
    LAND.append((288.15, 12.8 + FLIGHT_L, 293.85, 17.73))
    # exhibition: straight, two flights in line with a 1.2 m landing between them, arrival at the north wall
    flight("exhibition flight 1", "y", 261.9, 9.0, 9.0 + FLIGHT_L, 0.0)
    flight("exhibition flight 2", "y", 261.9, 10.2 + FLIGHT_L, 10.2 + 2 * FLIGHT_L, h)
    LAND.append((261.3, 9.0 + FLIGHT_L, 262.5, 10.2 + FLIGHT_L))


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
        if any(df == r["fl"] and math.hypot(x - dx, y - dy) < 1.1 for dx, dy, df in DP):
            return
        if any(math.hypot(x - q["x"], y - q["y"]) < 0.5 for q in POSTS.values()):
            return
        e_ = put(name, x, y, face, round(dz(x) + r["fl"] * FLOOR_H, 4))
        e_["floorIndex"] = r["fl"]
        OBJ.append(e_)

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
    elif k == "hall":                            # 80 seats in rows facing the stage (west), a middle aisle
        n, x = 0, x0 + 1.4
        while x <= x1 - 1.0 and n < 80:
            y = y0 + 1.0
            while y <= y1 - 1.0 and n < 80:
                if abs(y - (y0 + y1) / 2.0) > 0.7:
                    o("Chair 02", (x - x0) if fu == 0.0 else (y - y0), (y - y0) if fu == 0.0 else (x - x0), 180.0)
                    n += 1
                y += 0.55
            x += 0.95
    elif k == "bench":                           # outdoor tables in one line, chairs on the far side only
        u = 1.5
        while u <= L - 1.2:
            o("Dining Table 01", u, 0.7, fv)
            for du_ in (-0.45, 0.45):
                o("Chair 02", u + du_, 1.45, fv + 180.0)
            u += 3.0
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
    roofs()
    stairs()
    gen_walls()
    nd, nw = gen_openings()
    clear_rects()
    n_f1, n_roof = wall_tops()
    ZR = [r for r in ROOMS if r["kind"] != "void"]          # rooms that get a zone
    n_inf = sum(1 for s in XW if s.get("tag") == "roof infill")
    log("layout: %d rooms (%d ground floor, %d first floor), %d wall runs, each ONE piece (%d outer, %d glass, %d inner, "
        "%d folding), %d doors, %d windows" % (
            len(ZR), sum(1 for r in ZR if r["fl"] == 0), sum(1 for r in ZR if r["fl"] == 1), len(SEG),
            sum(1 for s in SEG if s["k"][0] == "ex"), sum(1 for s in SEG if s["k"][0] == "gl"),
            sum(1 for s in SEG if s["k"][0] == "in"), sum(1 for s in SEG if s["k"][0] == "fo"), nd, nw))
    log("folding walls: %d runs drawn as 0.08 m walls (the folding door object is not placed)" % sum(1 for s in SEG if s["k"][0] == "fo"))
    log("walls: %d runs under the first floor (outer 4.00 / inner 3.70 m), %d runs level under a roof + %d infill pieces "
        "up to the folds (one per roof plane, trimmed to ONE plate), %d roof step glass strips, %d guard rails" % (
            n_f1, n_roof, n_inf, sum(1 for s in XW if s.get("tag") == "roof step glass strip"),
            sum(1 for s in XW if s.get("tag") == "guard rail")))
    log("roof rule: every plane 1 in %.0f (%.1f deg), fold lines on the 6 m grid; %d plate pieces (%d glass skylight "
        "pieces); lifted %.2f m over lounge + glass box, education core, atrium; NO roof over the cafe terrace (Aras's own "
        "design); NO beams, posts or rafters drawn" % (
            1.0 / S10, math.degrees(math.atan(S10)), len(PL), sum(1 for p in PL if p["gl"]), LIFT))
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

    # ---- walls (zCoordinate = height over the wall's HOME storey, proven on v29; tops in this script are absolute)
    W, WS = [], []
    for s in SEG + XW:
        typ, t_, inside = s["k"][:3]
        fl = s["fl"]
        p0, p1 = ((s["c"], s["a"]), (s["c"], s["b"])) if s["ax"] == "v" else ((s["a"], s["c"]), (s["b"], s["c"]))
        s["rev"] = (s["ax"] == "v" and inside == 1) or (s["ax"] == "h" and inside == -1)   # interior on the LEFT of beg->end
        if s["rev"]:
            p0, p1 = p1, p0
        z0 = s.get("z0", fl * FLOOR_H)
        d = {"begCoordinate": P(*p0), "endCoordinate": P(*p1), "floorIndex": fl,
             "zCoordinate": round(z0 - fl * FLOOR_H + dz(p0[0]), 4), "height": round(s["top"] - z0, 4)}
        if typ == "ex":
            d.update({"structureType": "Composite", "compositeId": comp, "referenceLineLocation": "CoreOutside"})
        else:
            d.update({"structureType": "Basic", "thickness": t_, "referenceLineLocation": "Center"})
            if typ == "gl" and glass:
                d["buildingMaterialId"] = glass
            if typ == "fo" and wood:
                d["buildingMaterialId"] = wood
        W.append(d)
        WS.append(s)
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
    for _t, x0, y0, x1, y1 in F1SLAB + DECKS:
        slab(x0, y0, x1, y1, FLOOR_H, 1)
    for x0, y0, x1, y1 in LAND:
        slab(x0, y0, x1, y1, FLOOR_H / 2.0, 0, 0.2)
    n_floor = len(SL)
    ceil = [r for r in ZR if r["ceil"]]
    for r in ceil:
        slab(r["cx0"], r["cy0"], r["cx1"], r["cy1"], r["fl"] * FLOOR_H + CEIL_H + 0.1, r["fl"], 0.10)
    sg = ac.create("CreateSlabs", "slabsData", SL, "slabs (%d ground floor, %d first floor + decks, %d half landings, %d ceilings at %.2f m)" % (
        len(GFSLAB), len(F1SLAB) + len(DECKS), len(LAND), len(ceil), CEIL_H))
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
    stg = ac.create("CreateStairs", "stairsData", [dict((k_, v_) for k_, v_ in q.items() if k_ != "_tag") for q in ST],
                    "stair flights (%d risers of %.4f m, tread %.2f, width %.2f)" % (N_RISE, RISER, TREAD, FLIGHT_W))
    for q, g in zip(ST, stg):
        if not g:
            log("FLAG stair flight not made: %s" % q["_tag"])
    # ---- doors + windows
    doors, wins = [], []
    for s in WS:
        if not s.get("guid"):
            continue
        for kind, p, w, h, sill in s["ops"]:
            e = {"ownerWallId": {"guid": s["guid"]}, "centerOffset": round((s["b"] - p) if s["rev"] else (p - s["a"]), 3),
                 "width": round(w, 3), "height": h, "sillHeight": sill}
            key = (s["fl"], s["ax"], round(s["c"], 3), round(p, 3))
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
    ac.create("CreateWindows", "windowsData", wins, "windows")

    # ---- roofs: plates only (level = absolute underside at the low edge; home storey 1 for the upper roofs)
    def roof_el(pl):
        x0, y0, x1, y1 = pl["x0"], pl["y0"], pl["x1"], pl["y1"]
        a, b = (x0, x1) if pl["ax"] == "x" else (y0, y1)
        fz = lambda c: pl["z0"] + (pl["z1"] - pl["z0"]) * (c - pl["c0"]) / (pl["c1"] - pl["c0"])
        za, zb = fz(a), fz(b)
        if pl["ax"] == "x":
            piv = ((x0, y1), (x0, y0)) if za <= zb else ((x1, y0), (x1, y1))    # the plane rises on the LEFT of the pivot line
        else:
            piv = ((x0, y0), (x1, y0)) if za <= zb else ((x1, y1), (x0, y1))
        d = {"level": round(min(za, zb) + dz(x0), 4), "thickness": PLATE_T, "structureType": "Basic",
             "floorIndex": 1 if pl["lvl"] == 1 else 0, "polygonCoordinates": rect(x0, y0, x1, y1),
             "pivotLine": {"begCoordinate": P(*piv[0]), "endCoordinate": P(*piv[1])},
             "angle": math.atan(abs(zb - za) / (b - a))}
        mat = glass if pl["gl"] else wood
        if mat:
            d["buildingMaterialId"] = mat
        return d
    RF = [roof_el(p) for p in PL]
    rg = retry("CreateRoofs", "roofsData", RF, "roof plates + skylights + ramp", ("buildingMaterialId",))
    try:        # v47 (Aras 10 Dec 11:49 UTC): vertical plate edges, set before the walls are trimmed to the plates
        ac.t("ModifyRoofs", {"roofsWithDetails": [{"elementId": {"guid": g}, "edgeTrims": [{"trimType": "Vertical"}] * 4}
                                                  for g in rg if g]})
        d0 = ac.t("GetDetailsOfElements", {"elements": [{"elementId": {"guid": g}} for g in rg if g]}).get("detailsOfElements") or []
        n_v = sum(1 for q in d0 if all(t_.get("trimType") == "Vertical"
                                       for t_ in (((q or {}).get("details") or {}).get("edgeTrims") or [{}])))
        log("roof plate edges vertical (read back): %d of %d plates" % (n_v, sum(1 for g in rg if g))
            + ("" if n_v == sum(1 for g in rg if g) else "  FLAG"))
    except Exception as ex:
        log("FLAG roof plate edges not set vertical: %s" % str(ex)[:300])
    # ---- trim the infill pieces to the ONE plate over each (one call per plate), read back, link fallback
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
    log("trim to roof: %d infill pieces, %d piece-plate pairs" % (len(need), sum(len(v) for v in need.values())))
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
    # ---- zones + framed labels, both floors
    Z = []
    for r in ZR:
        Z.append({"name": r["name"], "numberStr": r["code"], "floorIndex": r["fl"],
                  "geometry": {"polygonCoordinates": rect(r["cx0"], r["cy0"], r["cx1"], r["cy1"])},
                  "stampPosition": P((r["cx0"] + r["cx1"]) / 2.0, (r["cy0"] + r["cy1"]) / 2.0)})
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
    zg = ac.create("CreateZones", "zonesData", Z, "zones (%d ground floor, %d first floor)" % (
        sum(1 for r in ZR if r["fl"] == 0), sum(1 for r in ZR if r["fl"] == 1)))
    ZFAV = "Zone Label - Framed"
    LB = [{"favoriteName": ZFAV, "parentElementId": {"guid": g}, "begCoordinate": z_["stampPosition"],
           "endCoordinate": z_["stampPosition"], "floorInd": r["fl"], "labelClass": "Symbol", "leaderLine": {"hasLeaderLine": False}}
          for g, z_, r in zip(zg, Z, ZR) if g]
    lb = ac.create("CreateLabels", "labelsData", LB, "zone labels (%s)" % ZFAV)
    if LB and not any(lb):
        for e in LB:
            e.pop("labelClass", None)
        ac.create("CreateLabels", "labelsData", LB, "zone labels (%s, favorite class)" % ZFAV)
    # ---- furniture (first floor objects: absolute height first; one probe object shows how Tapir reads z on floor 1)
    empty = []
    for r in ZR:
        if r["kind"] and r["kind"] not in ("stair", "lift", "ustore") and furnish(r) == 0:
            empty.append(r["name"])
    for nm, fl, x0, y0, x1, y1, kd in OUTSEAT:
        if furnish({"fl": fl, "kind": kd, "key": nm, "name": nm, "cx0": x0, "cy0": y0, "cx1": x1, "cy1": y1}) == 0:
            empty.append(nm)
    up = [e for e in OBJ if e["floorIndex"] == 1]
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

    # ---- SELF-CHECK: read the built heights back (nothing may float or poke through)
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
    check("roof plates (lowest underside)", [(g, p["tag"], [("zMin", min(zpl(p, p["x0"], p["y0"]), zpl(p, p["x1"], p["y1"])) + dz(p["x0"]), 0.08)])
                                            for g, p in zip(rg, PL)])
    wx = lambda s: dz(s["c"] if s["ax"] == "v" else s["a"])
    check("wall runs (foot on their floor, top as designed)",
          [(s.get("guid"), "floor %d %s wall at %.2f (%.2f..%.2f)" % (s["fl"], s["ax"], s["c"], s["a"], s["b"]),
            [("zMin", s["fl"] * FLOOR_H + wx(s), 0.05), ("zMax", s["top"] + wx(s), 0.12)]) for s in SEG])
    check("roof infill pieces (top = highest underside of their plane)",
          [(s.get("guid"), "floor %d %s infill at %.2f (%.2f..%.2f)" % (s["fl"], s["ax"], s["c"], s["a"], s["b"]),
            [("zMax", s["exp"] + wx(s), 0.15)]) for s in XW if "exp" in s])
    check("stair flights (rise %.2f m each)" % (FLOOR_H / 2.0),
          [(g, q["_tag"], [("zMin", q["zCoordinate"], 0.25), ("zMax", q["zCoordinate"] + FLOOR_H / 2.0, 0.25)]) for g, q in zip(stg, ST)])
    check("first floor furniture (stands on +%.2f)" % FLOOR_H,
          [(g, e["libraryPartName"], [("zMin", FLOOR_H + dz(e["coordinates"]["x"]), 0.1)]) for g, e in zip(og, OBJ) if e.get("floorIndex") == 1][:60])
    # ---- board data (zones only; the board script v8 reads one storey and is NOT run on v51)
    try:
        os.makedirs(os.path.dirname(BOARD_JSON), exist_ok=True)
        with open(BOARD_JSON, "w", encoding="utf-8") as f_:
            json.dump({"version": VERSION, "x_split": X_SPLIT, "dz_x_split": PUB_DZ, "floor_h": FLOOR_H, "wings": [],
                       "zones": [{"name": z_["name"], "fi": r["fl"], "poly": z_["geometry"]["polygonCoordinates"], "no": 0,
                                  "code": r["code"], "area": round(r["area"], 1)} for z_, r in zip(Z, ZR)]}, f_, indent=1)
        log("board data: %s (%d zones, no wings: board v8 does not fit two storeys)" % (BOARD_JSON, len(Z)))
    except Exception as ex:
        log("FLAG board data not written: %s" % ex)
    # ---- room report: program area, proportion, height
    log("")
    log("ROOMS (clear size inside the walls; ceiling = %.2f m in small rooms, else the slab or roof underside):" % CEIL_H)
    by_code, n_bad = {}, 0
    for r in ZR:
        w_, h_ = r["cx1"] - r["cx0"], r["cy1"] - r["cy0"]
        if r["ceil"]:
            ht = "%.2f" % CEIL_H
        elif r["fl"] == 0 and covered((r["x0"] + r["x1"]) / 2.0, (r["y0"] + r["y1"]) / 2.0) and r["kind"] != "atrium":
            ht = "%.2f" % (FLOOR_H - SLAB_T)
        else:
            lv = 1 if (r["fl"] == 1 or r["kind"] == "atrium") else 0
            zc = [under(x, y, lv) for x in (r["cx0"], r["cx1"]) for y in (r["cy0"], r["cy1"])]
            zc = [z - r["fl"] * FLOOR_H for z in zc if z is not None] or [0.0]
            ht = "%.2f-%.2f" % (min(zc), max(zc))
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
