# -*- coding: utf-8 -*-
"""Bergama N6 research centre, building script v50 (10 Dec 2026): 6 x 6 m GRID, ONE CORRIDOR, NEW ROOFS, NO STRUCTURE.

v50 (Aras 10 Dec 11:57-11:59 UTC: "try to keep things clustered as much as you can like right now red areas do spread
a lot", "admin office can go to the left side and one of the blue areas can come to the right side and this makes red
areas more tidy more clustered"): research wing = one block per room group on each band. West band: labs 18..-18,
lounge + kitchen + server -18..-30, offices -30..-51 (administration, visiting desks, research office). East band:
changing, sample receiving, cleaning store, link, chemical store, wash-up + drying (moved from the west band, -6..-18),
plant, waste, WCs -18..-30, then meeting, lead researchers, director, office service -30..-51. The room lists of v49
below describe the wall lines before this move. Also: the two entrance hall planes meet 0.2 m south of the hall's
south wall (v47 log: that wall lay under 2 plates and stayed 0.3 m too high).

v49 (Aras 10 Dec 11:56 UTC: "in the lab you pushed common use buildings to the far edge however, they need to be more
centeral because everybody tries to reach them so this includes things like lounge recreation rooms, WC's and etc."):
the COMMON ROOMS of the research wing sit in the MIDDLE of the wing, between the labs (north) and the offices (south):
  west band : labs 18..-24 | staff lounge + recreation -24..-33 | kitchen + server -33..-36 | visiting desks -36..-42 |
              research office -42..-51
  east band : changing 18..12 | sample receiving 12..6 | cleaning 6..3 | link 3..0 | chemical store 0..-6 | plant |
              waste -6..-12 | administration -12..-24 | WC women | WC men -24..-30 (opposite the lounge) | meeting
              room -30..-39 | lead | director -39..-45 | office service -45..-51
The room lists of v48 below describe the wall lines before this move (v48 was not built).

v48 (Aras 10 Dec 11:51-11:53 UTC: "left and right side should match the grid. Like the grid should be applied to the
whole building"; "the left band and right band should match their frequencies can differ however the main thing is
every 6meter try to align them somehow if you can't someplaces that is fine"): CROSS WALLS ON THE 6 m GRID LINES, the
two bands of every corridor lined up where the rooms allow it. Room sizes follow (DESIGN, the log lists the area rows).
  research west band : 18 | 6 | -6 | -12 | -18 | -24 | -30 | -39 | -42 | -51   (visiting desks end on -30, was -31.5)
  research east band : 18 | 15 | 12 | 6 | 3 | 0 | -6 | -9 | -12 | -24 | -27 | -30 | -36 | -45 | -48 | -51
      changing rooms 18..12 at the wing's north door, sample receiving 12..6, cleaning store 6..3, controlled link
      3..0, chemical store 0..-6, plant | waste -6..-12, administration -12..-24, lead | director -24..-30, office
      service -30..-36, meeting -36..-45, WCs -45..-51
  teaching south band: 12 | 15 | 18 | 24 | 33 | 42 | 45 | 51 | 57  against the north band 12 | 24 | 33 | 42 | 57
  public north band  : 258 | 270 | 276 | 282 | 285 | 288 | 291 | 294 | 300 | 312 (play corner 294..300, cafe kitchen
      300..312, the 4.5 m exhibition alcove is gone); south hall zones: exhibition to 300, lounge 300..306, cafe 306..312
Off-grid walls that stay: 3 m subdivisions inside a bay (two small rooms per bay) and -39 / -45 / 33 / 45 / 51.

v47 (Aras 10 Dec 11:49 UTC, 3D picture of a fold joint + Roof Settings "Roof Edge Angle: Vertical 90": "use the
setting i attached and make them match on their section faces"): every roof plate gets VERTICAL edges (Tapir
ModifyRoofs "edgeTrims", four x {"trimType": "Vertical"}, right after the plates are made and before the walls are
trimmed; field read on the laptop 10 Dec, first real use here: FLAG if refused) and neighbouring planes END EXACTLY ON
THE FOLD LINE (no 0.10 m lap any more), so their vertical faces meet flush. Nothing else changed against v46.

v46 (Aras 10 Dec 11:46 UTC: "try to keep the top covers around the same sizes for example RT - 017 is too extreme",
"RT - 019 seems like the target"; RT-017 = the 18 m public plane, RT-019 = a 6 m plane of the hall box): EVERY roof
plane is ONE GRID BAY (6 m) wide, pitch 1 in 6 as before, so every fold is 1.00 m high. Fold lines on every 6 m grid
line across the wing; underside alternates +4.00 / +3.00 on the wings (rooms 3 to 4 m high), +6.20 / +5.20 on the hall
box (unchanged), the lab entrance hall plane rises +4.20 -> +5.20. Research wing 11 planes + a 3 m end piece, teaching
wing 7 + a 3 m end piece, public wing 9, hall box 4. Layout and doors unchanged against v45. Heights are DESIGN values.

v45 (laptop read of the v44 doors, 10 Dec 14:05 local: 64 of 71 doors were the sliding door part, only 7 hinged):
the favorite named in CreateDoors becomes the Door tool default and stays for the doors after it, so the hinged doors
inherited 'Sliding Door'. Every door now names its own favorite (hinged: the "Internal" favorite, else "Generic");
after the doors are made the log counts them by library part (door parts read back: N hinged, N sliding).

v44 (same ask, second half: "when i open a door they should rest against the wall"): SWING SIDE of the hinged doors.
Fields the laptop's Tapir takes in CreateDoors (probed 10 Dec): reflected, oSide. Measured on v43: a door with both
false swings to the RIGHT of its wall's beg -> end direction. Rule: an inner door opens INTO the room it belongs to, an
outer door opens OUTWARD; the hinge is on the jamb next to the corner wall. oSide = True puts the swing on the left of
the wall direction. ASSUMED (not measurable from reads): with reflected false the hinge is at the jamb nearer the
wall's beginning, and oSide keeps the hinge jamb. If the leaves rest on the wrong jamb, run again with --hinge-flip
(all hinged doors) or --hinge-flip-oside (only the doors that swing left).

v43 (Aras 10 Dec 10:42 UTC: "try to fix door opening sides, try to merge them with walls like when i open a door they
should rest against the wall if the space requires enterance from middle than it should be a sliding door"): DOOR RULE.
A single door (up to 1.00 m) stands in a CORNER of its room, its jamb 0.25 m from the wall axis, so the open leaf can
rest against the side wall: doors without a given position take the first corner whose wall run takes them, doors with
a given position move to the corner when it is within 1.5 m. Every other door (given position in the middle of a wall,
and all doors wider than 1.00 m) is a mid-wall door and gets a Sliding Door favorite when the file has one (FLAG if
not; wide doors then keep the double-door favorite). NOT set: the hinge side / swing direction of the hinged doors
(the door command fields for it are not known on the laptop's Tapir; the log lists what a door reports).

v42 (laptop run of v41, 10 Dec 13:39 local): two faults fixed, nothing else changed. (1) four doors stood exactly on a
new roof fold line where the wall run is cut and were left out: a door that finds no wall run is now moved along its
wall by half its width + 0.2 m (or + 0.6 m) and logged. (2) the board data rule texts start with "lab" / "public"
again (the board script picks the wings by that word; v41's texts stopped it).

v41 (Aras 10 Dec 10:33-10:34 UTC, with a 3D picture of the lab: "make the top more sloped like 3-4 slopes are fine",
"right now just 2 wings being looks weird", "like example building that we sent to you has 4-5 wings", "steepness is
not a problem", "it looks really basic", "it looks like a shed"): NEW ROOFS, the butterfly with its long straight eave
is gone. Every wing roof is a FOLDED CHAIN ALONG THE WING (the hub's roof idea): planes tilt along the wing axis and
alternate down / up, fold lines run across the wing on 6 m grid lines, ONE pitch 1 in 6 (9.5 deg) for every plane.
  research wing (y 18..-51): fold lines y 18 / 6 / -6 / -18 / -30 / -42 / -51, underside +5.00 / +3.00 / +5.00 / +3.00
    / +5.00 / +3.00 / +4.50 = 6 planes;
  teaching wing (x 12..57): fold lines x 12 / 24 / 36 / 48 / 57, underside +5.00 / +3.00 / +5.00 / +3.00 / +4.50 = 4
    planes; the entrance hall plane between the wings rises +5.20 -> +6.20;
  public wing: fold lines x 258 / 270 / 282 / 294 / 312, underside +5.00 / +3.00 / +5.00 / +3.00 / +6.00 = 4 planes;
  hall box: fold lines x 312 / 318 / 324 / 330 / 336, underside +6.20 / +5.20 / +6.20 / +5.20 / +6.20 = 4 planes.
Rooms are 3.0 to 5.0 m high under the folds (mean 4.0 m); the 2.70 m ceiling stays in small rooms and goes into a room
only when its whole roof is above 4.05 m. All heights are DESIGN values. Layout unchanged against v40. Older text below
that speaks of the butterfly and of 1 in 10 describes v36-v40.

v40 (Aras 10 Dec 10:14-10:28 UTC):
- "changing room need to be on the lab side or enterance to the lab side": both changing rooms sit in the research wing
  beside the controlled link from the entrance hall (east band y 9..6 women, 6..3 men, link 3..0). Sample receiving is
  9 m long (was 12), the research cleaning store is a 1.5 m strip cut from the chemical store (y -4.5..-6). In the
  teaching wing the freed 6 m go to the teaching lab (33..42), prep room (42..45), teaching store (45..51) and the
  janitor room (51..57).
- "i need all the labels for each zone": every zone gets the framed zone label again, no key numbers (boxes of small
  neighbouring rooms overlap; they are labels, movable by hand).
- "after the build if i dont close and reopen the project i cant do things like opening settings": the script reopens
  the saved file as its last step (Tapir OpenProject; cause of the blocked settings not found).

v39 (10 Dec, seen on the v38 board: the roof plan missed the three low valley plates and the hall box roof): the roof
plates are homed on storey 1 (floorIndex 1, was 2) and asked to show on their home storey only
("isAutoOnStoryVisibility": False, "visibility": {"showOnHome": True}; field names as the laptop read them from the
v38 roofs, UNVERIFIED for CreateRoofs: if the batch is refused the plates are made again without them, FLAG line).
Layout, roofs, labels unchanged against v38.

v38 (Aras 10 Dec 09:38 UTC "The text boxes sit on each other please fix that"; v37 moved boxes aside and they still
touched): a room gets the framed label only when the box FITS INSIDE the room (box at 1/200 measured on the v37 board
PDF: 0.385 m per letter + 1.25 m, at least 3.6 m wide, 3.9 m high). Every other room gets a small key number in the
plan; the board (v6) prints the room key list with name, program code and area. Nothing else changed against v36.

Why (Aras 10 Dec 09:02-09:23 UTC, on the v35 build): "fix the roofs they are so ugly ... it looks like a generic roof";
"dont solve the structure leave the beams and columns out of the drawing i'll be placing them"; "our structural grid
will be 6x6 squares", "try to align the walls to that grid where possible", "making spaces a little larger or smaller
is fine if you gonna hit that grid"; "the lab side is too much diveded if we can merge few spaces and preferably run a
single corridor"; "wtf is a prayer room remove it"; "no need for a direct exit from the conferance hall, makeup and
dressing room is not needed we can have them in backstage", "left bottom dressing room can be technical room like light
management", "we can merge security and control room", "conferance foyers are too big"; "a lot of wasted space";
"baby room needs to be next to the wc's always"; rooms that need it "should be accessed from both sides like
recreation room". Earlier rules kept: one storey of 4.00 m, normal rooms to 4 m, no wells, rooms no thinner than 2.4 m
and no longer than 2 x their width, built from an empty template.

What v36 is (all sizes not from the room program are DESIGN / ASSUMED):
- GRID 6 x 6 m. Every outline and band line is a grid line or a 3 m half line; room walls stand on grid, half (3 m) or
  quarter (1.5 m) lines. Room areas follow the grid, so some program rows are off by more than 10 % (listed in the log).
- LAB wings (research, teaching): ONE section = 9 m band | 3 m corridor | 6 m band (18 m = 3 bays). Research wing
  x -12..6, y 18..-51, one corridor, 22 rooms (labs merged 4 -> 2, support rooms merged). Entrance hall x 6..12 (1 bay),
  teaching wing x 12..57, veranda 3 m on its south face.
- PUBLIC: wing x 258..312, y 0..18 (north band 6 m, open hall 12 m, terrace 3 m); hall box x 312..336, y -9..18
  (atrium 6..18 = the foyer; conference hall 315..333 with the stage; 3 m side strips: cloakroom, chair store,
  technical room | security + control room, backstage).
- ROOFS: ONE pitch for every plane, 1 in 10. LAB = butterfly ACROSS each wing: eave +4.00 on the 9 m band falling to
  +3.10 over the corridor, rising again to the other eave; long level eaves with 1.5 m overhang; the entrance hall is
  one plane 1 m above them. PUBLIC = folds ALONG the wing, each fold line on the grid, rising towards the atrium
  (+3.20 valley .. +5.60), the hall box one V over the atrium and conference hall (+4.60 .. +5.80). The roof form of
  the lab shows in every cross section, the public one in every long section. Plates only (0.20): NO beams, posts or
  rafters (Aras places the structure on the 6 m grid himself).
- WALLS meet the roofs exactly: a wall that runs level under its plane gets the exact height; a wall that runs along
  the slope is raised 0.3 m and trimmed to ONE plate (wall runs are cut at every plate line: the v35 laptop runs showed
  that a wall trimmed by several plates comes out wrong).
- Rooms with more than 4 m of roof over them and small rooms get a 2.70 m ceiling. Furniture, zones, labels as v35.
- SELF-CHECK at the end: roof plates and walls are read back from Archicad and compared; every miss prints a FLAG line.

Frame: file x along the red lines, y across. LAB on the west, PUBLIC on the east, both on floor 0.00 (--site-levels:
public 2.758 m lower). The footprints moved a little against v35 (grid): the site model link must be refitted later.

Run on the PC with Archicad 30 + Tapir, the target file open:  python bergama_n6_building_v50.py --no-open --port N
Target Downloads\\Bergama\\output\\n6_building\\Bergama_N6_building_v50.pln = a fresh copy of the empty template
(--base <file>; nothing is renamed or moved by this script). Log: Downloads\\Bergama\\logs\\n6_building_v50_<date>.txt
"""
import colorsys, json, math, os, shutil, sys, time, urllib.request

VERSION = "v50"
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
# v36 (Aras 10 Dec 09:13-09:18 UTC): 1.6 prayer room out; 3.5 + 3.6 dressing / make-up rooms out (their use moves into
# the backstage room, no program row); 3.4 control + 9.4 security = one row; merged research rooms carry merged rows
PROG = {"1.1": 330, "1.2": 10, "1.3": 75, "1.4": 80, "1.5": 60, "1.7": 10, "1.8": 30, "1.9": 10, "1.10": 65,
        "2.1": 550, "3.1": 180, "3.2": 60, "3.3": 15, "3.4/9.4": 40,
        "4.1": 170, "4.2": 75, "4.3": 45, "4.4": 15, "4.5": 75, "4.6": 140, "4.7/5.5": 40,
        "5.1": 190, "5.2": 190, "5.3/5.4": 40, "5.5": 20,
        "6.1": 20, "6.2": 65, "6.3": 60, "6.4": 15, "6.5-6.10": 60, "6.9": 15, "6.11": 45, "6.12/6.13": 45,
        "7.1/7.2": 75, "7.3": 10, "7.4": 20, "7.5": 30, "9.1": 10, "9.2": 10, "9.3": 25}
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


# grid frame (all on the 6 m grid or its 3 m half lines; 1.5 m quarter lines only where a room size needs it)
LY1 = 18.0                                   # north face of both buildings
RX0, RXC0, RXC1, RX1 = -12.0, -3.0, 0.0, 6.0 # research wing: 9 m band | 3 m corridor | 6 m band  (3 bays)
RXM = (RX0 + RX1) / 2.0
RY0 = -51.0                                  # research wing south end (69 m long)
LAB_XE = 57.0                                # east end of the teaching wing
PX0, PX1 = 258.0, 312.0                      # public wing (9 bays)
HXE = 336.0                                  # hall box east face (4 bays)
HALL_Y0, HALL_Y1 = -9.0, LY1                 # hall box: atrium 6..18, conference hall + stage 6..-9
SY = -5.25                                   # line between the seats and the stage (no wall on it)


def layout():
    # ---------------------------------------------------------------- LAB, research wing x -12..6, y 18..-51
    # ONE corridor (Aras 10 Dec 09:18 UTC). West band 9 m deep = the big rooms on the facade: two merged labs, lab
    # support, then the office end (visiting desks, open office, kitchen, lounge)
    col(RX0, RXC0, LY1, [
        (6.0, "labA", "Soil + water lab", {"code": "5.1", "kind": "lab", "doors": [("E", 15.0, 1.0), ("E", 9.0, 1.0)]}),
        (-6.0, "labB", "Plant + seed lab", {"code": "5.1", "kind": "lab", "doors": [("E", 3.0, 1.0), ("E", -3.0, 1.0)]}),
        (-12.0, "instr", "Instrument + balance room", {"code": "5.2", "kind": "lab"}),
        (-18.0, "grow", "Growth chambers + seed suite", {"code": "5.3/5.4", "kind": "store", "win": "high"}),
        ], d="E", cat="res")
    # v49 (Aras 10 Dec 11:56 UTC): common rooms in the middle of the wing. Lounge + recreation entered from the corridor
    # and from the garden side (Aras 10 Dec 09:20 UTC); kitchen on the facade, its only door into the lounge (Aras 8 Dec
    # 17:27 UTC); server room behind it on the corridor; the office end south of them
    R("lounge", "Staff lounge + recreation", RX0, -27.0, RXC0, -18.0, code="7.1/7.2", cat="staff", kind="lounge", win="big",
      doors=[("E", None, 1.0), ("W", None, 1.0)])
    R("kit", "Staff kitchen", RX0, -30.0, -7.5, -27.0, code="7.3", cat="staff", kind="kitchen", doors=[("N", None, 0.9)], win="high")
    R("server", "Server room", -7.5, -30.0, RXC0, -27.0, code="9.1", cat="serv", kind="store", doors=[("E", None, 0.9)], win="none")
    # v50: the offices in one block on both bands from y -30 (administration moved here from the east band)
    col(RX0, RXC0, -30.0, [
        (-36.0, "admin", "Administration office", {"code": "6.5-6.10", "cat": "off", "kind": "office"}),
        (-42.0, "visit", "Visiting + graduate desks", {"code": "6.3", "cat": "off", "kind": "office"}),
        (RY0, "roff", "Research office", {"code": "6.2", "cat": "off", "kind": "office", "open_to": ("cor",), "doors": [],
                                          "free": True})], d="E", cat="res")
    R("cor", "Corridor", RXC0, RY0, RXC1, LY1, doors=[("N", None, 1.0), ("S", None, 1.0)])
    # east band 6 m deep. Along the entrance hall (y 0..18, no facade): sample receiving, cleaning store, controlled link
    # v48: cross walls on the grid lines. Changing rooms at the wing's north door (the lab entrance), then sample
    # receiving, cleaning store and the controlled link to the entrance hall
    R("chW", "Changing room women", RXC1, 15.0, RX1, LY1, code="7.5", cat="staff", kind="change", doors=[("W", None, 0.9)], win="none")
    R("chM", "Changing room men", RXC1, 12.0, RX1, 15.0, code="7.5", cat="staff", kind="change", doors=[("W", None, 0.9)], win="none")
    R("samp", "Sample receiving + prep", RXC1, 6.0, RX1, 12.0, code="5.2", cat="res", kind="lab", doors=[("W", None, 0.9), ("E", None, 0.9)], win="none")
    R("cln1", "Cleaning store", RXC1, 3.0, RX1, 6.0, code="9.3", cat="serv", kind="store", doors=[("W", None, 0.9)], win="none")
    R("link", "Controlled link", RXC1, 0.0, RX1, 3.0, open_to=("cor",), doors=[("E", None, 1.8)])
    col(RXC1, RX1, 0.0, [
        (-6.0, "chem", "Chemical store", {"code": "5.2", "kind": "store", "win": "high"}),
        (-18.0, "wash", "Wash-up + drying room", {"code": "5.2", "kind": "lab"}),
        (-21.0, "plant", "Plant room", {"cat": "serv", "kind": "store", "doors": [("W", None, 0.9), ("E", None, 1.0)], "win": "none"}),
        (-24.0, "waste", "Waste store", {"code": "9.2", "cat": "serv", "kind": "store", "doors": [("E", None, 0.9)], "win": "none"}),
        (-27.0, "wcW1", "WC women", {"code": "5.5", "cat": "serv", "kind": "wc", "win": "high"}),
        (-30.0, "wcM1", "WC men", {"code": "5.5", "cat": "serv", "kind": "wc", "win": "high"}),
        (-39.0, "meet", "Meeting room", {"code": "6.11", "cat": "off", "kind": "table"}),
        (-42.0, "lead", "Lead researchers' office", {"code": "6.1", "cat": "off", "kind": "single"}),
        (-45.0, "dir", "Director", {"code": "6.4", "cat": "off", "kind": "single"}),
        (RY0, "osrv", "Office service + archive", {"code": "6.12/6.13", "cat": "off", "kind": "store"})], d="W", cat="res")
    # ---------------------------------------------------------------- LAB, entrance hall (1 bay) + teaching wing
    R("hall", "Entrance hall", RX1, 0.0, RX1 + GRID, LY1, open_to=("tcor",), win="big", doors=[("N", None, 1.8), ("S", None, 1.8)])
    row(9.0, LY1, RX1 + GRID, [   # 9 m band on the north-east face (Aras 8 Dec): classrooms, library, farmer workshop
        (24.0, "clsA", "Classroom", {"code": "4.1", "kind": "class", "doors": [("S", 14.0, 1.0), ("S", 22.0, 1.0)]}),
        (33.0, "clsB", "Classroom", {"code": "4.1", "kind": "class", "doors": [("S", 26.0, 1.0), ("S", 31.0, 1.0)]}),
        (42.0, "lib", "Library", {"code": "4.5", "kind": "lib", "doors": [("S", 37.5, 1.0)]}),
        (LAB_XE, "wshop", "Farmer workshop", {"code": "4.6", "kind": "workshop",
                                              "doors": [("S", 45.0, 1.8), ("S", 54.0, 1.0), ("N", 49.5, 1.8)]})],
        d="S", cat="teach", win="big")
    R("tcor", "Corridor", RX1 + GRID, 6.0, LAB_XE, 9.0, doors=[("E", None, 1.0)])
    row(0.0, 6.0, RX1 + GRID, [   # 6 m band on the veranda: WCs at the hall (they also serve the research wing), seminar
        (15.0, "wcW2", "WC women", {"code": "4.7/5.5", "cat": "serv", "kind": "wc", "win": "high"}),      # rooms, staff
        (18.0, "wcM2", "WC men", {"code": "4.7/5.5", "cat": "serv", "kind": "wc", "win": "high"}),
        (24.0, "sem1", "Seminar room", {"code": "4.2", "kind": "table"}),
        (33.0, "sem2", "Seminar room", {"code": "4.2", "kind": "table"}),
        (42.0, "tlab", "Teaching lab", {"code": "4.3", "kind": "lab", "doors": [("N", 35.0, 1.0), ("E", None, 0.9)]}),
        (45.0, "prep", "Prep room", {"code": "4.4", "kind": "store"}),
        (51.0, "tsto", "Teaching store", {"cat": "serv", "kind": "store", "win": "none"}),
        (LAB_XE, "jan", "Janitor room", {"code": "7.4", "cat": "staff", "kind": "change"})],
        d="N", cat="teach")
    # ---------------------------------------------------------------- PUBLIC wing x 258..312, y 0..18
    # north band (6 m) from the atrium westward; cafe kitchen opens into the cafe (Aras 7 Dec 13:20 UTC); baby room
    # next to the WCs (Aras 10 Dec 09:17 UTC); no prayer room (Aras 10 Dec 09:13 UTC)
    R("pkit", "Cafe kitchen", 300.0, 12.0, PX1, LY1, code="1.5", cat="pub", kind="kitchen", win="high",
      doors=[("S", 309.0, 1.0), ("N", 303.0, 1.0)])
    R("play", "Play corner", 294.0, 12.0, 300.0, LY1, code="1.8", cat="pub", kind="play", grp="phall")
    row(12.0, LY1, 270.0, [
        (276.0, "wcM3", "WC men", {"code": "1.10", "cat": "serv", "kind": "wc", "win": "high"}),
        (282.0, "wcW3", "WC women", {"code": "1.10", "cat": "serv", "kind": "wc", "win": "high"}),
        (285.0, "baby", "Baby room", {"code": "1.7", "kind": "rest"}),
        (288.0, "aid", "First aid", {"code": "1.9", "kind": "single"}),
        (291.0, "guide", "Guides' office", {"code": "6.9", "cat": "off", "kind": "single"}),
        (294.0, "cln3", "Cleaning store", {"code": "9.3", "cat": "serv", "kind": "store", "win": "none"})], d="S", cat="pub")
    R("exB", "Exhibition", PX0, 12.0, 270.0, LY1, code="2.1", cat="pub", kind="exh", grp="phall", win="big")
    # south open hall (2 bays deep) behind the glass facade to the covered terrace: exhibition, lounge, cafe (no walls)
    R("exA", "Exhibition", PX0, 0.0, 300.0, 12.0, code="2.1", cat="pub", kind="exh", grp="phall", glass="S", win="big", free=True)
    R("vlng", "Visitors' lounge", 300.0, 0.0, 306.0, 12.0, code="1.3", cat="pub", kind="lounge", grp="phall", glass="S",
      doors=[("S", 303.0, 1.8)])
    R("cafe", "Cafe", 306.0, 0.0, PX1, 12.0, code="1.4", cat="pub", kind="cafe", grp="phall", glass="S",
      open_to=("atr",), doors=[("S", 309.0, 1.8)])
    # ---------------------------------------------------------------- PUBLIC hall box x 312..336, y -9..18
    # the atrium is the foyer of the conference hall (no foyer rooms, Aras 10 Dec 09:16 UTC); no direct exit, no
    # dressing / make-up rooms (backstage does it), technical room at stage left, security + control in one room
    R("atr", "Atrium", PX1, 6.0, HXE, LY1, code="1.1", cat="pub", kind="atrium", glass="NE", free=True,
      doors=[("N", 321.0, 1.8), ("N", 327.0, 1.8), ("E", 12.0, 1.8)])
    R("seat", "Conference hall", 315.0, SY, 333.0, 6.0, code="3.1", cat="conf", kind="hall", wt=0.25, open_to=("stage",),
      doors=[("N", 318.0, 1.8), ("N", 330.0, 1.8)], win="none")
    R("stage", "Stage", 315.0, HALL_Y0, 333.0, SY, code="3.2", cat="conf", kind="", wt=0.25, win="none", free=True)
    col(PX1, 315.0, 6.0, [
        (1.5, "cloak", "Cloakroom", {"code": "1.2", "cat": "pub", "kind": "store", "doors": [("N", None, 0.9)]}),
        (-4.5, "chst", "Chair store", {"code": "3.3", "kind": "store", "win": "none"}),
        (HALL_Y0, "tech", "Stage technical room (light + sound)", {"code": "3.4/9.4", "kind": "single", "doors": [("E", -7.2, 0.9)],
                                                                   "win": "high"})], d="E", cat="conf")
    col(333.0, HXE, 6.0, [
        (0.75, "secu", "Security + control room", {"code": "3.4/9.4", "cat": "serv", "kind": "single", "doors": [("N", None, 0.9)]}),
        (HALL_Y0, "back", "Backstage (dressing + make-up)", {"kind": "change", "doors": [("W", -7.2, 0.9)], "win": "high",
                                                             "free": True})], d="W", cat="conf")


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
            cuts = set(round(q, 3) for w_ax, q, lo_, hi_ in CUTS if w_ax == ax and lo_ - 1e-6 <= c <= hi_ + 1e-6)
            if bp:
                bp = sorted(set(bp) | set(q for q in cuts if bp[0] < q < bp[-1]))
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
                elif run is not None and run["k"] == k and abs(run["b"] - a) < 1e-6 and round(a, 3) not in cuts:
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


DOORM = {}      # v44: (wall axis, wall line, position) -> (side of its room the door is on, corner at the low end)
SLIDE = set()   # v43: (wall axis, wall line, position) of the mid-wall doors = sliding doors


def gen_openings():
    nd = nw = 0
    for r in ROOMS:
        for sd, pos, w in r["doors"]:
            ax, c, lo, hi = side_line(r, sd)
            p = (lo + hi) / 2.0 if pos is None else pos
            slide = w > 1.0 + 1e-6                     # v43 door rule: corner = hinged, middle of a wall = sliding
            if not slide:
                cl, ch = lo + 0.25 + w / 2.0, hi - 0.25 - w / 2.0
                if ch - cl >= 0.6:
                    if pos is None or min(abs(p - cl), abs(p - ch)) <= 1.5:
                        for q in ([cl, ch] if pos is None else sorted((cl, ch), key=lambda q_: abs(q_ - p))):
                            if seg_on(ax, c, q, w / 2.0 + 0.08) is not None:
                                p = q
                                break
                        else:
                            slide = True
                    else:
                        slide = True
            s = seg_on(ax, c, p, w / 2.0 + 0.08)
            if s is None:      # v42: a door on a roof fold line (wall run cut there) moves aside along its wall
                for d_ in (w / 2.0 + 0.2, -(w / 2.0 + 0.2), w / 2.0 + 0.6, -(w / 2.0 + 0.6)):
                    if lo + w / 2.0 <= p + d_ <= hi - w / 2.0 and seg_on(ax, c, p + d_, w / 2.0 + 0.08) is not None:
                        log("door %.2f m of %s (%s side) moved from %.2f to %.2f, off a wall cut line" % (w, r["name"], sd, p, p + d_))
                        p += d_
                        s = seg_on(ax, c, p, w / 2.0 + 0.08)
                        break
            if s is None:
                log("FLAG door %.2f m of %s (%s side at %.2f) finds no wall run that takes it: left out" % (w, r["name"], sd, p))
                continue
            s["ops"].append(("door", p, w, 2.1, 0.0))
            if slide:
                SLIDE.add((ax, round(c, 3), round(p, 3)))
            DOORM[(ax, round(c, 3), round(p, 3))] = (sd, p - lo <= hi - p)      # v44: room side, hinge at the low end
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


# ---------------------------------------------------------------------- roof: plates (no structure drawn in v36)
def plate(x0, y0, x1, y1, ax, c0, z0, c1, z1, tag):
    """one roof plane over a rectangle: underside z0 on the line ax = c0 and z1 on ax = c1 (ax x: tilts along x)"""
    PL.append({"x0": x0, "y0": y0, "x1": x1, "y1": y1, "ax": ax, "c0": c0, "z0": z0, "c1": c1, "z1": z1, "tag": tag})


def zpl(p, x, y):
    c = x if p["ax"] == "x" else y
    return p["z0"] + (p["z1"] - p["z0"]) * (c - p["c0"]) / (p["c1"] - p["c0"])


def under(x, y):
    """roof plate underside over a point (floor = 0), the highest where two plates lap; None outside the roofs"""
    zs = [zpl(p, x, y) for p in PL if p["x0"] - 1e-6 <= x <= p["x1"] + 1e-6 and p["y0"] - 1e-6 <= y <= p["y1"] + 1e-6]
    return max(zs) if zs else None


Z_RDG = Z_VAL + S10 * GRID                  # v46: every plane is one 6 m bay wide, so every ridge is 1.00 m over the valley


def _chain(a, b, z_first):
    """fold lines every GRID from a towards b (+ the end b) and the underside on each: alternating ridge / valley"""
    sg = 1.0 if b > a else -1.0
    q = [a + sg * GRID * k for k in range(int(abs(b - a) / GRID + 1e-6) + 1)]
    z = [z_first if k % 2 == 0 else (Z_VAL + Z_RDG - z_first) for k in range(len(q))]
    if abs(q[-1] - b) > 1e-6:
        z.append(z[-1] + (S10 if z[-1] < Z_RDG - 1e-6 else -S10) * abs(b - q[-1]))
        q.append(b)
    return q, z


FOLD, ZF = _chain(PX0, PX1, Z_VAL)          # public fold lines (x): valley on the west end, ridge at the atrium
HXM = (PX1 + HXE) / 2.0                     # valley of the hall box
RFY, RFZ = _chain(LY1, RY0, Z_RDG)          # research wing fold lines (y), north -> south, ridge at the north end
TFX, TFZ = _chain(RX1 + GRID, LAB_XE, Z_RDG)   # teaching wing fold lines (x), hall -> east end
HFX = [PX1, 318.0, HXM, 330.0, HXE]         # hall box fold lines (x)
H_TOP = 6.2                                 # hall box ridge underside (v41 value kept)
# wall runs are cut where the plate over them changes: (axis of the wall run, cut position along it, range of the
# wall's own line it applies to)
CUTS = ([("v", q, RX0, RX1) for q in sorted(set(RFY[1:-1] + [-VER]))]
        + [("h", RX1, 0.0, LY1), ("h", RX1 + GRID, 0.0, LY1)]
        + [("h", q, -VER - 0.5, LY1) for q in TFX[1:-1]]
        + [("h", q, 0.0, LY1) for q in FOLD[1:-1]]
        + [("h", q, HALL_Y0, LY1) for q in HFX[:-1]])


FLAP = 0.0                # v47: planes end exactly on the fold lines (vertical edges meet flush); was LAP


def roofs():
    # LAB research wing: folded chain along the wing (planes tilt along y). North of the veranda line the east edge
    # stops at the entrance hall, south of it the plane has its eave overhang
    for i in range(len(RFY) - 1):
        ya, yb = RFY[i], RFY[i + 1]                           # ya > yb
        top = ya + (OV if i == 0 else FLAP)
        bot = yb - (OV if i == len(RFY) - 2 else 0.0)
        for j, (y_hi, y_lo, xe) in enumerate(((top, max(bot, -VER), RX1 + 0.1), (min(top, -VER), bot, RX1 + EAVE))):
            if y_hi - y_lo > 0.05:
                plate(RX0 - EAVE, y_lo, xe, y_hi, "y", yb, RFZ[i + 1], ya, RFZ[i],
                      "research fold %d%s" % (i + 1, "" if xe > RX1 + 0.2 else " (hall side)"))
    # LAB entrance hall: one plane above both wings, canopy to the north, over the veranda to the south
    hx = RX1 + GRID
    zh0 = RFZ[0] + PLATE_T
    zh1 = zh0 + S10 * GRID
    plate(RX1 - 0.1, -0.2, hx + 0.1, LY1 + TERR, "x", RX1, zh0, hx, zh1, "lab entrance hall plane")
    plate(RX1 + 0.15, -VER - 0.3, hx + 0.1, -0.2, "x", RX1, zh0, hx, zh1, "lab entrance hall plane over the veranda")
    # LAB teaching wing: the same chain along x, every plane runs on over the veranda
    for i in range(len(TFX) - 1):
        xa, xb = TFX[i], TFX[i + 1]
        plate(xa - (0.07 if i == 0 else 0.0), -VER - 0.3, xb + (OV if i == len(TFX) - 2 else FLAP), LY1 + EAVE, "x",
              xa, TFZ[i], xb, TFZ[i + 1], "teaching fold %d" % (i + 1))
    # PUBLIC wing: folds along the wing, the last one rises to the atrium; the terrace is under the same planes
    for i in range(len(FOLD) - 1):
        plate(FOLD[i] - (OV if i == 0 else FLAP), -TERR - 0.3, FOLD[i + 1] + (FLAP if i < len(FOLD) - 2 else 0.05), LY1 + OV, "x",
              FOLD[i], ZF[i], FOLD[i + 1], ZF[i + 1], "public fold %d" % (i + 1))
    # PUBLIC hall box: four planes over the atrium and the conference hall, one plate above the wing ridge
    h0 = H_TOP
    hz = [h0, h0 - S10 * GRID, h0, h0 - S10 * GRID, h0]
    for i in range(4):
        plate(HFX[i] - (0.12 if i == 0 else FLAP), HALL_Y0 - OV, HFX[i + 1] + (OV if i == 3 else 0.0), HALL_Y1 + TERR, "x",
              HFX[i], hz[i], HFX[i + 1], hz[i + 1], "hall fold %d" % (i + 1))


def wall_tops():
    """a wall that runs level under its roof plane (across the slope) gets the exact height of the highest plane on
    its line; a wall that runs along the slope goes 0.3 m over the plate above it and is trimmed to that ONE plate"""
    n_cap = n_trim = 0
    for s in SEG + XW:
        if s.get("fixed"):
            continue
        L = s["b"] - s["a"]
        perp, along = [], []
        for i, p in enumerate(PL):
            lo, hi, c0, c1 = (p["y0"], p["y1"], p["x0"], p["x1"]) if s["ax"] == "v" else (p["x0"], p["x1"], p["y0"], p["y1"])
            if not (c0 - 0.05 <= s["c"] <= c1 + 0.05) or min(hi, s["b"]) - max(lo, s["a"]) < min(0.25, 0.5 * L):
                continue
            (perp if (p["ax"] == "x") == (s["ax"] == "v") else along).append(i)
        zp = max(zpl(PL[i], s["c"], s["c"]) for i in perp) if perp else None
        za = None
        for i in along:
            p = PL[i]
            lo, hi = (p["y0"], p["y1"]) if s["ax"] == "v" else (p["x0"], p["x1"])
            for t in (max(s["a"], lo), min(s["b"], hi)):
                z = zpl(p, t, t)
                za = z if za is None else max(za, z)
        s["trim"] = []
        if zp is None and za is None:
            log("FLAG wall run %s at %.2f (%.2f..%.2f) has no roof over it: 3.0 m high" % (s["ax"], s["c"], s["a"], s["b"]))
            s["top"] = s["exp"] = s["exp_lo"] = 3.0
        elif za is None or (zp is not None and zp >= za - 1e-6):
            s["top"] = s["exp"] = s["exp_lo"] = zp
            n_cap += 1
        else:
            if len(along) > 1:
                log("FLAG wall run %s at %.2f (%.2f..%.2f) lies under %d plates: its trim may come out wrong" % (
                    s["ax"], s["c"], s["a"], s["b"], len(along)))
            s["top"], s["exp"], s["exp_lo"], s["trim"] = za + 0.3, za, za, along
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
    roofs()
    gen_walls()
    nd, nw = gen_openings()
    clear_rects()
    n_cap, n_trim = wall_tops()
    for r in ROOMS:   # no wells: a walled room with more than 4 m of roof over it gets the 2.70 m ceiling too
        zc = [under(x, y) for x in (r["cx0"], r["cx1"]) for y in (r["cy0"], r["cy1"])]
        zc = [z for z in zc if z is not None]
        if zc and min(zc) > FLOOR_H + 0.05 and r["cat"] != "circ" and not r["grp"] and r["kind"] not in ("strip", "atrium", "hall", "exh", ""):
            r["ceil"] = True
    log("layout: %d rooms, %d wall runs (%d outer, %d glass, %d inner), %d doors, %d windows" % (
        len(ROOMS), len(SEG), sum(1 for s in SEG if s["k"][0] == "ex"), sum(1 for s in SEG if s["k"][0] == "gl"),
        sum(1 for s in SEG if s["k"][0] == "in"), nd, nw))
    log("roof rule: every plane 1 in %.0f (%.1f deg); %d plates; walls: %d level under the roof (exact height), %d along the "
        "slope raised + trimmed; NO beams, posts or rafters drawn (Aras 10 Dec 09:20 UTC)" % (
            1.0 / S10, math.degrees(math.atan(S10)), len(PL), n_cap, n_trim))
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
    SLB = [("lab floor research", RX0, RY0, RX1, LY1), ("lab floor hall + teaching", RX1, 0.0, LAB_XE, LY1),
           ("lab veranda", RX1, -VER, LAB_XE, 0.0), ("public floor wing", PX0, 0.0, PX1, LY1),
           ("public floor hall box", PX1, HALL_Y0, HXE, HALL_Y1), ("public terrace", PX0, -TERR, PX1, 0.0),
           ("public entrance canopy floor", PX1, HALL_Y1, HXE, HALL_Y1 + TERR)]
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
            if kind == "door" and (s["ax"], round(s["c"], 3), round(p, 3)) in SLIDE:
                e["_slide"] = True
            elif kind == "door" and w <= 1.0 + 1e-6 and (s["ax"], round(s["c"], 3), round(p, 3)) in DOORM:
                sd_, at_lo = DOORM[(s["ax"], round(s["c"], 3), round(p, 3))]
                room_left = ((sd_ == "E") == (not s["rev"])) if s["ax"] == "v" else ((sd_ == "S") == (not s["rev"]))
                e["oSide"] = bool(room_left and s["k"][0] == "in")        # inner door into its room, outer door outward
                refl = at_lo != (not s["rev"])                             # hinge wanted at the jamb away from the wall's beginning
                if "--hinge-flip" in sys.argv:
                    refl = not refl
                if e["oSide"] and "--hinge-flip-oside" in sys.argv:
                    refl = not refl
                e["reflected"] = bool(refl)
            (doors if kind == "door" else wins).append(e)
    dbl, names = None, []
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
    sld = next((n for n in names if "sliding" in n.lower()), None)
    n_sl = sum(1 for e in doors if e.get("_slide"))
    for e in doors:
        if e.pop("_slide", False) and sld:
            e["favoriteName"] = sld
    log("door rule: %d hinged doors in room corners, %d mid-wall doors%s" % (
        len(doors) - n_sl, n_sl, (" use the sliding favorite '%s'" % sld) if sld else
        ("  FLAG no Sliding Door favorite in the file: they stay hinged / double" if n_sl else "")))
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
    try:        # v45 proof line: door parts as Archicad reports them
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
    try:        # what a door reports (for setting the swing side in a later version)
        g0 = next((g for g in dg if g), None)
        if g0:
            log("door details sample: %s" % json.dumps(ac.t("GetDetailsOfElements", {"elements": [{"elementId": {"guid": g0}}]}))[:900])
    except Exception as ex:
        log("door details not read: %s" % str(ex)[:160])
    ac.create("CreateWindows", "windowsData", wins, "windows")

    # ---- roofs: plates only
    def roof_el(x0, y0, x1, y1, pl, thick, drop):
        a, b = (x0, x1) if pl["ax"] == "x" else (y0, y1)
        fz = lambda c: pl["z0"] + (pl["z1"] - pl["z0"]) * (c - pl["c0"]) / (pl["c1"] - pl["c0"]) - drop
        za, zb = fz(a), fz(b)
        if pl["ax"] == "x":
            piv = ((x0, y1), (x0, y0)) if za <= zb else ((x1, y0), (x1, y1))    # the plane rises on the LEFT of the pivot line
        else:
            piv = ((x0, y0), (x1, y0)) if za <= zb else ((x1, y1), (x0, y1))
        d = {"level": round(min(za, zb) + dz(x0), 4), "thickness": thick, "structureType": "Basic", "floorIndex": 1,
             "isAutoOnStoryVisibility": False, "visibility": {"showOnHome": True},
             "polygonCoordinates": [P(x0, y0), P(x1, y0), P(x1, y1), P(x0, y1)],
             "pivotLine": {"begCoordinate": P(*piv[0]), "endCoordinate": P(*piv[1])},
             "angle": math.atan(abs(zb - za) / (b - a))}
        if wood:
            d["buildingMaterialId"] = wood
        return d
    RF = [roof_el(p["x0"], p["y0"], p["x1"], p["y1"], p, PLATE_T, 0.0) for p in PL]
    rg = ac.create("CreateRoofs", "roofsData", RF, "roof plates (shown on storey 1)")
    if RF and not any(rg):
        log("FLAG roof plates: the storey visibility fields were refused, plates made without them (roof plan stays incomplete)")
        RF = [dict((k_, v_) for k_, v_ in q.items() if k_ not in ("isAutoOnStoryVisibility", "visibility")) for q in RF]
        rg = retry("CreateRoofs", "roofsData", RF, "roof plates", ("buildingMaterialId",))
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
    RR = []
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
    bg = retry("CreateBeams", "beamsData", BM, "glulam beams", ("buildingMaterialId",)) if BM else []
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
    pg = ac.create("CreateColumns", "columnsData", CL, "timber posts") if CL else []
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
    # label boxes must not sit on each other (Aras 10 Dec 09:38 UTC): the framed label only where its box fits inside
    # the room (box at 1/200 measured on the v37 board PDF); every other room carries a key number, the board lists them
    LBH = 3.9
    lbw = lambda nm: max(3.6, 0.385 * len(nm) + 1.25)
    n_key = 0
    for r in ROOMS:
        r["no"] = 0
        if False and (lbw(r["name"]) > (r["cx1"] - r["cx0"]) - 0.1 or LBH > (r["cy1"] - r["cy0"]) - 0.1):   # v40: every zone labelled
            n_key += 1
            r["no"] = n_key
    TX = [{"coordinate": {"x": round((r["cx0"] + r["cx1"]) / 2.0, 4), "y": round((r["cy0"] + r["cy1"]) / 2.0, 4), "z": 0},
           "text": str(r["no"]), "height": 3.0, "pen": 1, "style": {"bold": True, "anchor": "MiddleMiddle"}}
          for r in ROOMS if r["no"]]
    key_ok = False
    try:
        rt = ac.t("CreateTexts", {"textsData": TX}) if TX else {}
        n_tx = sum(1 for e in (rt.get("elements") or []) if isinstance(e, dict) and e.get("elementId"))
        key_ok = n_tx == len(TX)
        log("room key numbers in the plan: %d of %d" % (n_tx, len(TX)) + ("" if key_ok else "  FLAG"))
    except Exception as ex:
        log("FLAG room key numbers refused (%s): those rooms get the framed label after all" % str(ex)[:160])
    log("room labels: %d framed labels fit inside their room, %d rooms carry a key number" % (len(ROOMS) - n_key, n_key))
    LB = [{"favoriteName": ZFAV, "parentElementId": {"guid": g}, "begCoordinate": z_["stampPosition"],
           "endCoordinate": z_["stampPosition"], "floorInd": 0, "labelClass": "Symbol", "leaderLine": {"hasLeaderLine": False}}
          for g, z_, r in zip(zg, Z, ROOMS) if g and (not r["no"] or not key_ok)]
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
                ("research", "lab folded chain along the wing 1:6", (RXM, LY1), (RXM, RY0), 1.0, Z_VAL, Z_RDG + 0.2),
                ("teaching", "lab folded chain along the wing 1:6", (RX1 + GRID, 9.0), (LAB_XE, 9.0), 1.0, Z_VAL, Z_RDG + 0.2),
                ("purple", "public folded chain along the wing 1:6", (PX0, 9.0), (PX1, 9.0), 1.0, Z_VAL, Z_RDG + 0.2),
                ("grey", "public folded chain 1:6 (hall box)", ((PX1 + HXE) / 2.0, HALL_Y1), ((PX1 + HXE) / 2.0, HALL_Y0), -1.0,
                 H_TOP - S10 * GRID, H_TOP + 0.2)):
            L_ = math.hypot(b_[0] - a[0], b_[1] - a[1])
            ux, uy = (b_[0] - a[0]) / L_, (b_[1] - a[1]) / L_
            mx, my = (a[0] + b_[0]) / 2.0, (a[1] + b_[1]) / 2.0
            wings.append((n, ru, a, b_, (mx + sg * uy, my - sg * ux), ze, zt))
        os.makedirs(os.path.dirname(BOARD_JSON), exist_ok=True)
        with open(BOARD_JSON, "w", encoding="utf-8") as f_:
            json.dump({"version": VERSION, "x_split": X_SPLIT, "dz_x_split": PUB_DZ, "floor_h": FLOOR_H, "half_d": 9.0,
                       "ov": TERR,
                       "wings": [{"name": n, "rule": ru, "p0": P(*a), "p1": P(*b), "south": P(*s_), "z_eave": ze, "z_top": zt}
                                 for n, ru, a, b, s_, ze, zt in wings],
                       "zones": [{"name": z_["name"], "fi": 0, "poly": z_["geometry"]["polygonCoordinates"], "no": r.get("no", 0),
                                  "code": r["code"], "area": round(r["area"], 1)} for z_, r in zip(Z, ROOMS)]},
                      f_, indent=1)
        log("board data: %s (%d wings, %d zones)" % (BOARD_JSON, len(wings), len(Z)))
    except Exception as ex:
        log("FLAG board data not written: %s" % ex)
    # ---- room report: program area, proportion, ceiling
    log("")
    log("ROOMS (clear size inside the walls; ceiling = %.2f m in small rooms and under roofs over 4 m, else the roof underside):" % CEIL_H)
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
    log("AREA CHECK against the room program FINAL v5 (+-10 %; rooms sized to the 6 m grid, Aras 10 Dec 09:22 UTC \"making spaces a little larger or smaller is fine\"):")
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
    # totals (Aras 10 Dec 09:30 UTC "total closed space": every floor counted; v36 is one storey)
    net_l, net_p = sum(r["area"] for r in ROOMS if not r["pub"]), sum(r["area"] for r in ROOMS if r["pub"])
    g_l = sum((x1 - x0) * (y1 - y0) for t_, x0, y0, x1, y1 in SLB if t_.startswith("lab floor"))
    g_p = sum((x1 - x0) * (y1 - y0) for t_, x0, y0, x1, y1 in SLB if t_.startswith("public floor"))
    log("TOTALS, one storey: net room area (inside the walls, corridors and halls included) lab %.0f + public %.0f = %.0f m2; "
        "gross on the outer wall line lab %.0f + public %.0f = %.0f m2 (veranda, terrace, canopy not counted); net / gross "
        "%.0f %%. Program FINAL v5 (file lines 82-83): total net 3,495 m2 with the greenhouse group, gross 6,350 at 55 %% usable"
        % (net_l, net_p, net_l + net_p, g_l, g_p, g_l + g_p, 100.0 * (net_l + net_p) / (g_l + g_p)))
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
