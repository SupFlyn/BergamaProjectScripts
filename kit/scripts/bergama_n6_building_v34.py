# -*- coding: utf-8 -*-
"""Bergama N6 research + education centre: draws the buildings in their own Archicad files (v13, 8 Dec 2026).

v34 (Aras 10 Dec 07:58-08:02 UTC on v33: "everything is flying in the air fix all of those", "make things realistic",
"examine the other building better", "why do we have a corridor in the end ... useless", "meeting room proportions are
just wrong", "make the WC's next to each other"; laptop float audit of v33):
- PUBLIC roof = Nil's hub rule (V2_DESIGN_RECORD 4): one continuous chain of single-tilt planes along the wing, each
  plane starting at the height where the one before ends, PITCH_DEG alternately up and down, folds every ~FOLD m; no
  height jumps, no glass steps. Water runs along the wing to box gutters in the valleys and at the wing ends (this
  replaces the 2 Dec "falls outward" rule for the public building, allowed by Aras 07:27 UTC; reason: the hub's
  folded chain is the shared "same firm" language and cannot fall outward).
- LAB roof = north-light cascade kept (the different function reads in the cross-section, the public one in the long
  section); the clerestory now stands ON the lower shed (top face), so the two sheds and the glass are one closed roof.
- Nothing floats: every full-height wall (outer + inner, any floor) with a roof plane over it and no slab between goes
  up to the plane over it (exact plane height, +0.2 m into the 0.25 m plane) and is trimmed to it; walls with no roof
  over them keep their storey height (v33 sent first-floor walls to +13 m blindly). Posts stand on the terrace slab
  and end 0.12 m INSIDE the plane over their top (lean counted), not under it.
- Research wing end: exit passage X4 removed (the dead-end corridor); the spine runs straight to a 1.2 m escape door in
  the end wall. Office block: hall side WC women | WC men (next to each other) | recreation | staff kitchen (inner);
  labs side meeting room 4.8 m x ~7.2 m (12 seats, ~1:1.5) | open-plan office at the end corner (meeting next to it).

v33 (10 Dec, board v2 laptop run): every roof plane is homed on the Roof story (floorIndex 2, level stays absolute), so
the roof plan shows all roofs without ModifyRoofs display settings (the laptop's Tapir refuses them). Else = v32.

v32 (10 Dec): v31 + writes Downloads/Bergama/cached/n6_building/n6_board_data.json (wing axes, roof heights, zones in
file coordinates) for the board script bergama_n6_board_v1.py, so the board reads the building live. Layout + roofs = v31.

v31 (Aras 10 Dec 07:17 UTC: same design language as Nil's hub ("same firm") but the functions must read different;
"those slopes on the roofs should have a rule and should follow that rule"; research and public centre each follow a rule).
Layout = v30. The folded triangle roof, glass ribbons and timber beams are replaced by one rule per building:
- shared (firm): flat timber planes FACET_T on the walls, one pitch PITCH_DEG everywhere, every plane drains to an outer
  edge (Aras 2 Dec "roofs fall from the centre outward"); the roof runs OV past the most southern long face over a
  covered terrace on timber posts POST_D (hub language, professor's section); outer walls rise to the roof and are trimmed.
- PUBLIC (grey box, purple): stepped gable chain: one gable per bay (~BAY), every second bay LIFT higher, the steps
  glazed (glass walls trimmed to the higher roof, cut below the lower roof); posts lean POST_LEAN deg, alternating.
- LAB (research, teaching): north-light cascade: two sheds per wing falling to the most northern long face, the
  southern shed STEP_H higher with a glass clerestory over the corridor; posts vertical on the bay grid.
North = survey +y (ASSUMED) turned into the file by the site placement SITE_ROT.

v30 (Aras 9 Dec 06:17 UTC "dont create a new file each modification", "rename and update the most current file"): when
the target does not exist, the NEWEST N6 file in output\n6_building (highest vN of the same part) is RENAMED to the
target (its .bpn backup too) and redrawn inside it; no copy is left behind. Only when no N6 file exists at all is a
new one copied from --base. Layout = v29.

v29 (model thread 8 Dec 19:38 UTC, measured on the layers102 ground after the v26 swap): LAB_DZ -3.105 -> -2.758.
The public part (east, x >= X_SPLIT) needs floor 46.744 against the lab 49.502, by the 0.15 m over 80 % highest ground rule.

v28 (Aras 8 Dec 17:48-17:50 UTC "keep the meeting room and office next to each other", "office area should be as squaer
as possible ... with it's subfunctions ... recreation room, kitchen and etc."): the research office group becomes one
block across the corridor at the south end of the research wing: labs side = WC women | meeting room | open-plan office
(end corner); hall side = WC men | recreation room | staff kitchen (opens only into it) | exit X4. Block about
14.8 x 17.5 m (calc). The plant room moves to the labs side after the seed rooms, with a store between it and the WCs.

v27 (Aras 8 Dec 17:48 UTC "it should be next to storage where the adjacent units doesnt effect from the sound"): the
plant room moves from the office / meeting end to the service cluster: goods-in | waste store | plant room | lab support.

v26 (Aras 8 Dec 17:44-17:45 UTC "no move it to the left building", "we want right building to be more public"): the two
buildings swap sites: the whole plan is mirrored about x = XL / 2 (MIRROR), so the LAB (research wing + entrance hall +
teaching wing) stands on the west (left) site with the teaching wing running east, and the PUBLIC building (grey box +
purple wing) on the east (right) site with the purple wing running west. The U stays (research = west leg, teaching +
purple = top, grey box = east leg); y is not mirrored, so the NE / SW faces keep their rooms. Elements east of
X_SPLIT (now the public building) stay LAB_DZ lower: the floors follow the site (west 49.234, east 46.129), to be
refitted by the model thread for the swapped footprints.

v25 (v24 build check): office end reordered office | WC women | WC men | recreation room | staff kitchen: the
recreation room is a real room (5.6 m wide, ~40 m2, ASSUMED) and the kitchen no longer shares a wall with a WC.

v24 (v22 build check): research staff kitchen 2.4 m wide (was a 1.2 m strip); the two new WCs 2.6 m wide each (one
standard + one accessible cubicle, ASSUMED size) and moved beside the kitchen (wet rooms together, away from the meeting
room and lab support); goods-in + waste store get their own outside doors (1.5 m / 1.0 m) and start where the entrance
hall ends (no wall shared with the hall).

v23 (Aras 8 Dec 17:31 UTC "no i meant U in general look", picture of both buildings): the U is the WHOLE N6: grey box
= west leg, purple wing + teaching wing = top, research wing = east leg. The lab's own U (teaching leg, v19-v22) is
dropped: one straight teaching wing on the WEST side of the research wing again (TEACH_SIDE "west", as v18), NE face =
classrooms, seminars, library, study; SW face = staff lounge (kitchen + rest room), changing, janitor, WC, teaching
lab, workshop + exit X3. All v21-v22 room changes stay. Greenhouse GH2 overlap (v18 ~28 m) to be re-measured.

v22 (Aras 8 Dec 17:29 UTC "add 2person WC for man and women (one of each should be for disabled not make the disabled
wc seperate room fold those into the man/women WCs)"): the research office end gets WC women + WC men, 2 cubicles each,
one of them accessible (12 m2 each, ASSUMED); the public WCs fold the accessible WC into the women's and men's rooms
(1.10c removed, 1.10a 30 / 1.10b 35 m2, ASSUMED split of 1.10 = 65).

v21 (Aras 8 Dec 17:27-17:28 UTC, picture of the research south end: "make this area office specialized, like add a
kitchen recreation room, meeting room etc. remove study area, and shift goods-in room somewhere closer to enterance",
"recreation room and kitchen should be next to each other"; 17:28 "having two storage on two wings of the enterance is
AWSOME" = keep both stores by the controlled link): research GF south end = office 6.2 + recreation room + staff
kitchen (opens only into the recreation room) on the west, meeting room + exit X4 on the east; the study area is
gone; goods-in + waste store right after core C3, near the controlled link to the entrance hall. The duplicate
partition after an escape stair (its stair wall already closes the bay) is no longer drawn.

v20 (v19 shared-wall check): link into the teaching leg beside a study room (not past WCs + changing),
janitor at programme size, WC at the leg head, seminar 4.2b on the top, teaching lab on the leg; courtyard ~20 m wide.

v19 (Aras 8 Dec 16:41-16:47 UTC: U shape + "apply it that way (keep the guidelines) we can run the simulations from
ladybug"): the LAB building itself is a U open to the south (local -y): research wing = west leg (unchanged), entrance
hall + teaching wing = top, a new TEACHING LEG turns south from the teaching wing's east end = east leg. The teaching
rooms are split between top and leg (no new floor area). Orientation (PVGIS TMY wind: summer NE 42 % + NNE 29 %; survey
+y = north ASSUMED, so local +y faces NE): classrooms on the top's NE face, staff / WC / changing / janitor on its SW
(courtyard) face as the buffer; the entrance hall's N + S doors are 4.0 m wide = breezeway for the NE wind into the
courtyard. Shading fins / overhangs and courtyard trees are NOT drawn: Aras sizes them with Ladybug. TEACH_SIDE back to
"east" (v18's west side overlapped greenhouse GH2 by ~28 m).

v18 (Aras 8 Dec 16:41 UTC "Mirror the n6 right wing in vertical way on plan like create a U shape at least"): the lab
building is mirrored on a vertical axis through the research wing: entrance hall + teaching wing on its WEST side,
running west towards the purple wing (TEACH_SIDE "west"). File ..._v18.pln.

v17 (shared-wall check of v16): mescit between the baby room and first aid (v16 put it against the accessible WC);
teaching side B = classrooms by the entrance hall, seminar rooms, library, study (quiet end). File ..._v17.pln.

v16 (Aras 8 Dec 16:16 UTC "also think about all adjacent rooms"; shared-wall check of the built v15): goods-in +
waste store to the service end by exit X4 (away from the entrance hall and WCs); mescit away from the exhibition;
play corner by the cafe; library at the quiet end by the study area. New file Bergama_N6_building_v16.pln (v15 is
hotlinked by the site model and stays untouched).

v13 (Aras 8 Dec 15:40 UTC "try to keep 1 floor as much as you can", "maybe you can add a floor on top however it
should be covering the half as much square at most"): PUBLIC on one floor (the exhibition moves down into a longer
purple wing; atrium + hall stay tall, no gallery floor; only the backstage plant room is upstairs). LAB: labs on the
ground floor, the teaching wing takes the staff rooms, offices + admin upstairs over the first part of the research
wing only. The log prints the upper floor share of each building.

v11 (Aras 8 Dec 14:37 UTC picture placed on the site by the model thread): the red lines are 21.2-21.7 m apart, not
8.75 m; his grey-blue and cyan boxes each cross BOTH bays (about 21 x 40 m), his purple box sits in the upper bay
only (about 26 x 18 m), 312 m apart. So: PUBLIC = grey box across the lines (atrium + conference foyer + conference
hall, 17.5 x 39.5 m, 2 storeys high) + purple wing along the upper bay (GF cloak, WCs, quiet rooms, cafe, lounge;
F1 exhibition opening off the atrium gallery). LAB = cyan box = research + admin wing across the lines (2 storeys),
the controlled entrance hall against its west side and the teaching wing along the upper bay (1 storey). Wing lengths
come from the program (his "you can change the wing sizes"); the log says where they pass his boxes.

v10 (Aras 8 Dec 14:37 UTC, top view with three cherry-red lines): the lines are the GRID (outer lines = facades,
middle line = spine axis, 8.75 m spacing ASSUMED = the v9 section). Two buildings on one straight axis (+X):
PUBLIC (his grey-blue + purple boxes): grey wing west of the atrium (public WCs, exhibition, conference hall at the
tip, 2 storeys), atrium = the only public entrance (3 portals), purple wing east (cloak, quiet rooms, lounge, cafe +
kitchen, 1 storey). LAB (his cyan box + the extra wing he allowed): teaching wing (1 storey), the entrance hall =
the private, controlled entrance, research + admin wing (labs GF, research offices + admin + staff F1). 110 m between
the two (his picture scaled by the grid, ASSUMED). Every v9 rule kept (below).
v9 (7 Dec 2026): v8 + labels with text, walls trimmed by every facet over them, Bergama Turkish outer wall composite.

v6 (Aras 12:31-12:32 UTC): "2story at max" -> no loggia, no stair housings, no left roof terrace: the folded roof
sits on the 8.0 m wall tops of every wing (left + middle), Roof story only carries the roof; admin small-block
terrace (on its 1-storey block, under the admin roof on columns) stays. "add zone label for all the rooms" -> one
text label per zone (name + drawn m2), tied to its zone. "use solid element operations ... stair subtract from the
slab" -> every stair flight cuts the first floor slabs (Subtraction links); the stair-well holes stay for headroom.
"attach the stairs to correct floors" + his plan shot (flights running through the bay walls) -> flights placed
from the measured CreateStairs side rule, both inside the 3.0 m bay, homed on the ground floor, rising 0 -> 4.0.
"build from a completely new file" -> run with --base <the empty pln>.

v7 (Aras 12:43-12:48 UTC): outer walls Composite "215 Block Insulated Cavity Plastered" with the reference line on
the core outside face on the outline (cores meet at corners, partitions end on it), inner walls Basic; zones use
the measured core + plaster depth; default zone labels; short zone names (WC, Lab, Office ...) with the room code
as the zone number; stores under every stair's half landing; no roof-story slabs (space under the folded roof
clear) and no admin ridge posts.

v8 (Aras 12:48 UTC "extend the walls above the roofs and use the roof tool to trim"): every first-floor inner wall
that reaches the ceiling line goes up past the roof (top +10.3 m) and is trimmed to the folded roof with Archicad's
Trim to Roof (Tapir TrimElements, the roof facets in the list do the trimming). Outer walls stay at the eave (+8.0 m:
the roof underside meets their top on the outline; above the eave their brick leaf would stand outside the roof
and not be trimmed).
Aras 12:34-12:35 UTC: "vertical circulations should be in open areas", lift next to the stairs: each stair bay opens
onto the spine (corridor wall stops at the bay, no stair door; F1 well guard 1.1 m ASSUMED); cores keep the lift
beside the stair; end escape stairs E1-E3 are open too (Turkish escape-stair enclosure / distance rules NOT verified).

v5: the ladder takes a ridge step when the eave step would make a flat triangle (v4 left out "left 0" and
"left 17" at the joint, where the joint point sits at the loggia top = eave height).

v4 (Aras 12:09 UTC on the v2 3D view: "those are slated roofs they are not standing on columns ... [admin]
terrace on columns is fine however left side shouldnt"): no parasol and no columns on the main building. Middle
wing + atrium: the folded roof sits on the 8.0 m wall tops. Left wing: outer walls go on LOGGIA_H over the roof
terrace (window bands as openings, ASSUMED) and the folded roof sits on them, so the terrace stays covered with
every other triangle open; a gable wall on the bend line P-R closes the step between the two roofs; stair housings
LOGGIA_H high (under the roof). Admin roofs + admin terrace columns unchanged.

v3 (after the first laptop run of v2): atrium circle kept inside the joint (r 7.60), so the F1 slab, roof slab +
terrace and gallery zone 2.1c are made; zero-length stores dropped (door left out on the long corridor); 7.1 staff
lounge 7.0 -> 6.9 m wide, 9.3 cleaning store 1.65 -> 1.35 m wide (both were over +10 %).

v2 also (Aras 11:50 UTC "a glass ... ribbon over the circulation and wooden beams on that glass to make it look a
little bit more authentic"): the ridge is a glass ribbon over each spine, timber beams across it; the triangles
fall from its two edges; the roof slab under the middle wing and admin spines has a glass strip.
v2 (Aras 7 Dec 11:47-11:48 UTC, top-view roof reference: folded triangle plates, "dont change the forms ... adapt
this roof to our building"; card "Facet all, terraces under it"; "we can remove some of the triangles on the roof
... on the terraces side"): a folded roof of triangle facets on every wing, ridge along the spine axis turning at
the joints, falling outward to the eaves (every roof falls from the centre out). Main building: a parasol roof,
eave over the flat roof / left terrace on columns (v2-v3 only; v4 below). Admin L: eave at the
long block's wall tops, the small block's terrace under it on columns. Over both terraces every other triangle is
left out (open / shaded). Facets over the atrium in glass where the file has a glass material.

Aras 7 Dec 2026 11:22-11:23 UTC: the blue bay between the middle wing and the admin small block is the buffer
zone = main entrance where people walk in and split to the left and right buildings, not forced to be glass.
Aras 7 Dec 2026 11:11-11:13 UTC: three wings from his sketch (left bent wing, long middle wing, admin L on the
right), centred circulation spines 2-3 m, atrium circle at the left / middle joint, roof terrace on the left wing
and on the left (small) part of the admin building, 1-2 storeys, rooms aligned on one edge with m2 within +-10 %
of the program, wing sizes free but his intersections kept, vertical circulation, own .pln to hot-link later.
Program: research/research_center_program_2026-12-04/N6_room_program_FINAL_v5_2026-12-04.md (greenhouse group 8
stays at the greenhouses and is not drawn here).

Run on the PC with Archicad 30 + Tapir open (any project, nothing unsaved):
    python bergama_n6_building_v1.py --base "<any small .pln to copy when the target does not exist yet>"
    (--no-open: draw into the project Archicad already has open, e.g. Archicad started with the target file)
It opens (or first copies) Downloads\\Bergama\\output\\n6_building\\Bergama_N6_building_v1.pln, deletes what is
in it, sets 3 stories, draws, saves. Log: Downloads\\Bergama\\logs\\n6_building_v1_<date>.txt

Local plan: origin = west end of the middle wing on its spine axis, middle wing along +X. ROT_DEG turns the whole
plan (his picture: middle wing at about +16.3 deg; 0 = not turned, set it when it is hot-linked on the site).
Every size not in the program is DESIGN / ASSUMED and marked in the zone names or the log.
"""
import colorsys, json, math, os, shutil, sys, time, urllib.request

VERSION = "v34"
HOME = os.path.expanduser("~")
ROOT = os.path.join(HOME, "Downloads", "Bergama")
OUT_DIR = os.path.join(ROOT, "output", "n6_building")
# v12 (model thread 8 Dec 15:27 UTC: ground under the public building 48.52-49.46 m, under the lab 45.72-46.68 m; one
# hotlink has one floor level): ONE FILE PER BUILDING. --part public | lab; both files keep the same local
# coordinates (same origin + rotation on the site), only the hotlink floor level differs.
# v14 (Aras 8 Dec 15:57 UTC "no merge the, keep them in the same file"): both buildings in ONE file again (--part all,
# the default); the lab is drawn LAB_DZ lower so the single hotlink (floor = the public floor) sets each on its ground
PART = sys.argv[sys.argv.index("--part") + 1].lower() if "--part" in sys.argv else "all"
if PART not in ("public", "lab", "all"):
    raise SystemExit("--part must be all, public or lab")
LAB_DZ = -2.758   # v29: public east 46.744 vs lab west 49.502 (layers102 ground); was -3.105. v14: lab floor 46.129 - public floor 49.234 (model thread, v13 footprints on the 8 Dec
                          # masterplan, 80th percentile ground + 0.15, MEASURED 15:57 UTC)
X_SPLIT = 150.0           # v12: elements with x below this belong to the public building, above to the lab (calc)
TARGET = os.path.join(OUT_DIR, "Bergama_N6_building_%s.pln" % VERSION if PART == "all" else "Bergama_N6_%s_%s.pln" % (PART, VERSION))   # v34: from VERSION
PREV = os.path.join(OUT_DIR, "Bergama_N6_building_v6_base_missing.pln")   # v6: give --base <empty pln> not exist and no --base is given
LOG_DIR = os.path.join(ROOT, "logs")

ROT_DEG = 0.0             # whole-plan turn (deg); his sketch shows the middle wing at ~+16.3 deg
BEND_DEG = 34.4           # left wing bend from the middle wing axis, measured on his picture 3 (edge directions)
FLOOR_H = 4.0             # floor to floor (ASSUMED: labs need ducts)
SLAB_T = 0.30             # floor / roof slab
WALL_EXT = 0.30           # outer walls
WALL_INT = 0.15           # corridor walls + partitions
HALF_D = 8.75             # half wing depth: 7.5 room strip + 1.25 half spine (wall centre lines)
SPINE = 1.25              # half spine width (2.5 m between wall centres, 2.35 clear)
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
STRIP_CLR = 7.5 - WALL_INT / 2 - EXT_IN   # v7: clear room depth 7.198 (7.5 - half corridor wall - core + plaster)
HALF_CLR = 8.75 - EXT_IN - 5.0 - 0.05   # v7: clear depth of a facade-half room (h rooms), 3.473
H_WALL_T = 5.0            # line between the front lobby and the facade-half rooms of an h run
FOYER_S = 13.0            # foyer reach into each wing from the joint
ATR_C = (2.76, -0.20)     # atrium centre: his picture 3 point (2.84, -1.13) moved 0.93 m to the centre of the joint (v3)
ATR_R = 7.25              # atrium radius (v3: 8.70 ran 1.1 m out of the facade at the inner corner, so Archicad
                          # refused the F1 slab, roof slab and gallery zone; 7.60 leaves 1.14 m clear gallery there,
                          # Yangin Yonetmeligi Art.33(1) corridor >= 1.10 m)
FOY = 9.8                 # v10: atrium half length: (2 x 9.8 - 0.15) x 16.96 m clear = 330 m2 (program 1.1, calc)
YN, YS = 19.5, -20.0      # v11: his grey + cyan box edges across the red lines (t, m; model thread site fit 8 Dec)
PUB_S, LAB_S = 91.65, 412.45   # v11: grey + cyan box centres along the middle red line (s from its start, m)
FOYER_B = 4.0             # v11: conference foyer band between the atrium and the hall (design; projection room over it)
GAP_PUB_LAB = 110.0       # v10: public building east end -> lab building west end, his picture scaled by the 8.75 m grid (calc, ASSUMED)
LINK_GAP = 7.8            # middle wing end -> admin small block, from his picture 3
HALL_LEN = 14.1           # conference hall: 150 seats 180 + stage 60 = 240 m2 over 17.2 m clear width
BACKSTAGE = 3.25          # band behind the stage: chair store, 2 dressing rooms, make-up
CORE_W, ESC_W, PASS_W = 5.6, 3.0, 2.5
RISER = FLOOR_H / 24.0    # 24 risers per floor, 2 flights of 12: 0.1667 m
TREAD = 0.28              # 2R + G = 0.613 m (Neufert 0.59-0.65)
FLIGHT_W = 1.2

BAY = 7.5                 # ridge point spacing along each wing (ASSUMED, ~ the reference's facet size)
LABEL_H = 2.5            # v6: label text height (mm on paper, ASSUMED)
FACET_T = 0.25            # v31: timber roof plane thickness (hub v2: 0.25)
PITCH_DEG = 10.0          # v31: ONE pitch for every N6 roof plane (design; hub east folds ~9-10 deg, calc)
LIFT = 1.5                # v31 public: every second bay of the gable chain sits this much higher (design)
STEP_H = 1.2              # v31 lab: clerestory step between the two sheds over the corridor (design)
DRIP = 0.4                # v31 lab: the higher shed runs this far past the step over the lower one (cascade)
OV = 3.0                  # v31: roof overhang over the covered terrace on the most southern long face (design)
EAVE_OV = 0.6             # v31: overhang on the other long face (design)
POST_D = 0.25             # v31: round timber posts (hub WOOD_POST 0.25)
POST_LEAN = 10.0          # v31 public: posts lean this many degrees off vertical (hub v2: 10)
FOLD = 12.0               # v34 public: fold spacing of the roof chain (design; hub planes 5-14 m, V2_DESIGN_RECORD 4)
POST_IN = 0.12            # v34: posts end this far inside the 0.25 m roof plane over them (no gap, no poke-through)
BOARD_JSON = os.path.join(ROOT, "cached", "n6_building", "n6_board_data.json")   # v32: read by the board script
SITE_ROT = 310.090        # v31: hotlink rotation of the N6 file in the site model (model thread, 8 Dec); north = survey +y ASSUMED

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


# ------------------------------------------------------------------ plan geometry
def rot(x, y):
    a = math.radians(ROT_DEG)
    return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)


MIRROR = True   # v26: buildings swap sites (mirror about x = MIRROR_X / 2)
MIRROR_X = LAB_S - PUB_S   # lab box centre (local x of the east site) = 320.8


def mir(x, y):
    return (MIRROR_X - x, y) if MIRROR else (x, y)


def C(x, y):
    x2, y2 = rot(*mir(x, y))
    return {"x": round(x2, 4), "y": round(y2, 4)}


class Wing(object):
    """frame: point(s, t) = o + s u + t n; +t = strip A, -t = strip B"""
    def __init__(self, name, o, u, n):
        self.name, self.o, self.u, self.n = name, o, u, n

    def p(self, s, t):
        return (self.o[0] + s * self.u[0] + t * self.n[0], self.o[1] + s * self.u[1] + t * self.n[1])

    def st(self, x, y):
        dx, dy = x - self.o[0], y - self.o[1]
        return dx * self.u[0] + dy * self.u[1], dx * self.n[0] + dy * self.n[1]

    def rect(self, s0, s1, t0, t1):
        return [self.p(s0, t0), self.p(s1, t0), self.p(s1, t1), self.p(s0, t1)]


def poly_area(pts):
    a = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        a += x0 * y1 - x1 * y0
    return abs(a) / 2.0


SIMPLE = [  # v7 (Aras 12:45 UTC "name it like WC for WC keep it simple"): zone name = first match, room code = number
    ("Conference foyer", "Foyer"), ("Controlled link", "Controlled link"),   # v11
    ("waiting area", "Waiting area"), ("Goods-in", "Goods-in"), ("team room", "Team room"),   # v15
    ("work room", "Work room"), ("Staff lounge", "Staff lounge"), ("Janitor", "Janitor room"),
    ("WC", "WC"), ("Stair", "Stair"), ("Lift", "Lift"), ("shaft", "Shaft"), ("Circulation spine", "Corridor"),
    ("lobby", "Lobby"), ("Plant room", "Plant room"), ("Cleaning store", "Cleaning store"),
    ("waste store", "Waste store"), ("Store", "Store"), ("Classroom", "Classroom"), ("Seminar", "Seminar room"),
    ("Teaching lab", "Teaching lab"), ("Research labs", "Lab"), ("prep room", "Prep room"), ("Growth", "Growth chambers"), ("Seed", "Seed store"), ("Lab support", "Lab support"), ("lab", "Lab"),
    ("Meeting", "Meeting room"), ("Library", "Library"), ("dining", "Cafe"), ("kitchen", "Kitchen"),
    ("Conference hall", "Conference hall"), ("Stage", "Stage"), ("Dressing", "Dressing room"),
    ("Make-up", "Make-up room"), ("Projection", "Control room"), ("gallery", "Gallery"), ("Exhibition (", "Exhibition"),
    ("Atrium", "Atrium"), ("Main entrance", "Entrance"), ("entrance", "Entrance"), ("Staff lounge", "Staff lounge"), ("lounge", "Lounge"),
    ("Roof terrace", "Terrace"), ("changing", "Changing room"), ("rest room", "Rest room"), ("lunch", "Staff lunch room"), ("Mescit", "Prayer room"),
    ("First-aid", "First aid"), ("Baby", "Baby room"), ("play", "Play corner"), ("Cloakroom", "Cloakroom"),
    ("workshop", "Workshop"), ("Archive", "Archive"), ("Server", "Server room"), ("Security", "Security"),
    ("Janitor", "Janitor room"), ("break-out", "Study area"), ("Copy", "Copy room"), ("service", "Office service"),
    ("Recreation", "Recreation room"), ("group work", "Study area"),   # v21
    ("Exit bay", "Exit"), ("bay", "Open bay"), ("desks", "Office"), ("office", "Office"), ("Office", "Office"),
    ("Director", "Office"), ("secretary", "Office"), ("Accounting", "Office"), ("Human resources", "Office")]


# v9 (Aras 13:07 UTC "remove the zone infills and you can group them with colours"): one zone category per function
# group; 13:09 UTC "the colours are so close": one clearly different light hue per group (contrast scheme, allowed by
# the colour rule where it improves clarity), black text stays readable on all
ZCAT = [("N6 Public + exhibition", "F6C85F", ("Entrance", "Atrium", "Lobby", "Cloakroom", "Exhibition", "Gallery",
                                            "Cafe", "Kitchen", "Lounge", "Play corner", "Prayer room", "First aid",
                                            "Baby room", "Security", "Waiting area")),
        ("N6 Conference", "C39BD3", ("Foyer", "Conference hall", "Stage", "Dressing room", "Make-up room", "Control room")),
        ("N6 Teaching", "9BD08A", ("Classroom", "Seminar room", "Library", "Study area", "Workshop", "Teaching lab")),
        ("N6 Research", "7FB8E0", ("Goods-in", "Lab", "Prep room", "Growth chambers", "Seed store", "Lab support")),
        ("N6 Offices + admin", "F4A3A3", ("Team room", "Work room", "Office", "Meeting room", "Recreation room", "Copy room", "Office service", "Archive",
                                          "Server room")),
        ("N6 Staff", "8FD3C8", ("Rest room", "Changing room", "Janitor room", "Staff lunch room", "Staff lounge")),
        ("N6 Services", "BDBDBD", ("WC", "Store", "Plant room", "Cleaning store", "Waste store", "Shaft")),
        ("N6 Terrace", "C7A27A", ("Terrace",)),
        ("N6 Circulation", "FFFFFF", ("Corridor", "Stair", "Lift", "Exit", "Open bay", "Link from the small block",
                                           "Controlled link"))]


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


def simple_name(name):
    lo = name.lower()
    for k, v in SIMPLE:
        if k.lower() in lo:
            return v
    return name


def circle_pts(c, r, n=32):
    return [(c[0] + r * math.cos(2 * math.pi * k / n), c[1] + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


# ------------------------------------------------------------------ the room lists (program FINAL v5 codes)
# kinds: r = full-depth room, h = facade-half room inside an hrun, hrun = (front lobby name, [h rooms]),
# core = stair + lift, esc = escape stair, pass = open bay, exit = exit bay with an outer door, fill = stretches.
# keys: a = program m2 (None = unprogrammed), w = fixed width, win = wide / high / None, fdoor = outer door width
def R(code, name, a, **k):
    d = dict(kind="r", code=code, name=name, a=a)
    d.update(k)
    return d


def H(code, name, a, **k):
    d = dict(kind="h", code=code, name=name, a=a)
    d.update(k)
    return d


def HRUN(front, rooms):
    return dict(kind="hrun", name=front, rooms=rooms)


def CORE(tag, roof=False):
    return dict(kind="core", tag=tag, roof=roof)


def ESC(tag, roof=False):
    return dict(kind="esc", tag=tag, roof=roof)


def PASS(name="Open bay off the spine"):
    return dict(kind="pass", name=name)


EXIT_W = 1.8   # v9 (Aras 13:18 UTC "30sqm for exit huh ? that is useless"): an exit is a 1.8 m spine passage to the
               # outer door, not a room-deep bay (was PASS_W / 4.27 m = ~30 m2)


def EXIT(tag, w=None):
    return dict(kind="exit", tag=tag, w=EXIT_W)


def FILL(code, name, a=None, win="wide"):
    return dict(kind="fill", code=code, name=name, a=a, win=win)


END = "END"

# v11 (Aras 8 Dec 14:37 UTC picture, placed on the site by the model thread: the cherry-red lines are 21.2-21.7 m
# apart; his grey-blue box and his cyan lab box each cross BOTH bays (about 21 x 40 m, t -20.0..19.5); the purple box
# sits in the upper bay only (about 26 x 18 m); the two boxes are 312 m apart centre to centre). "take those lines as
# a grid ... You can change the wing sizes as long as you are sticking to the guidelines".
# PUBLIC building = his grey box (atrium + conference foyer + conference hall, 2 storeys high, across the lines) and
# his purple box = a wing along the upper bay (GF public services + cafe, F1 exhibition).
# LAB building = his cyan box = the research + admin wing across the lines (2 storeys), the controlled entrance hall
# on its west side and the teaching wing he allowed, along the upper bay (1 storey).
PASS_AT = 12.1            # v13: research GF hall-side strip: controlled link to the entrance hall starts here (design;
                          # escape stair E3 + WC + service rooms before it)
PURPLE = {  # v13 (Aras 8 Dec 15:40 UTC "try to keep 1 floor as much as you can"): 1 storey, the exhibition moves down
    (0, "A"): [HRUN("Cloak + security counter (front)", [H("9.4", "Security / control room", 10),
                                                          H("1.2", "Cloakroom", 10)]),
               # v9 (Aras 13:21-13:22 UTC, card "Split into women / men / accessible"): 1.10 = 65 m2 in 3 rooms;
               # split 24 / 29 / ~12 m2 ASSUMED (accessible 1.85 m bay = 1.70 m clear x 7.2 m)
               # v22 (Aras 17:29 UTC): no separate accessible WC; one accessible cubicle inside each room
               R("1.10a", "WC women (7 WC incl. 1 accessible, 7 basins)", 30, win="high"),
               R("1.10b", "WC men (5 WC incl. 1 accessible, 7 urinals, 5 basins)", 35, win="high"),
               # v16 (shared-wall check of v15): the mescit no longer shares a wall with the exhibition;
               # first aid takes that end, the mescit + ablution sits by the WC plumbing
               HRUN("Quiet waiting area", [H("1.7", "Baby-feeding room", 10), H("1.6", "Mescit + ablution", 15),
                                          H("1.9", "First-aid room", 10)]),   # v17: mescit between quiet rooms, not by a WC
               FILL("2.1a", "Exhibition (permanent)"), END, EXIT("X2")],
    # v16: the play corner leaves the exhibition (7.2 m shared wall in v15): front end, by the cafe and across
    # the corridor from the WCs + baby room; the kitchen stays right after the cafe (it opens only into it)
    (0, "B"): [R("1.8", "Children's play / care corner", 30), R("1.4", "Cafe dining (60 seats)", 80),
               R("1.5", "Cafe kitchen", 60, inner=True), R("1.3", "Visitors' lounge", 75),
               FILL("2.1b", "Exhibition (temporary)")],
}
TEACH_V18 = {  # lab building, teaching wing, 1 storey, frame runs from the entrance hall; v13: staff rooms at the hall end
    # v15 (Aras 16:15 UTC "lobby infront of a kitchen is useless unless you mean recreation area for workers",
    # "cleaning storage is the janitors room"): the staff kitchen + rest room open off the staff lounge (the workers'
    # recreation + eating area); the cleaning store is the janitor's room (one room)
    # v15 (Aras 16:16 UTC "also think about all adjacent rooms ... the room on the left of that room needs to make
    # sense"): neighbours in order of use: staff lounge (kitchen + rest room) by the hall -> worker changing rooms ->
    # janitor + cleaning -> WCs (cleaned from the janitor room) -> teaching lab -> workshop (exit to the fields)
    (0, "A"): [HRUN("Staff lounge + eating area (workers' recreation, 7.1)", [H("7.3", "Internal staff kitchen", 10),
                                                                            H("7.2", "Worker rest room", 30)]),
               R("7.5", "Worker changing rooms F + M", 30, w=4.45, win=None),
               R("7.4+9.3", "Janitor + cleaning staff room (cleaning supplies kept here)", 24),
               R("4.7", "Teaching WC block (lobby, no view in)", 20, win="high"),
               R("4.3+4.4", "Teaching lab (with its prep room)", 60), R("4.6", "Farmer practical workshop", 140),
               END, EXIT("X3")],
    # v16: the library moves to the quiet end beside the study area (v15 had it between a seminar room and a classroom)
    # v17: classrooms by the entrance hall, seminar rooms then the library + study at the quiet end
    (0, "B"): [R("4.1a", "Classroom (45)", 85), R("4.1b", "Classroom (45)", 85),
               R("4.2b", "Seminar room", 37.5), R("4.2a", "Seminar room", 37.5), R("4.5", "Library + documentation", 75),
               FILL("-", "Study / break-out (unprogrammed)")],
}
# v19: the teaching wing = TOP of the lab U (A = NE face: classrooms; B = SW / courtyard face: staff + services, its
# last 7.5 m after the link bay into the leg) + LEG running south from its east end (A = SE face: teaching lab +
# workshop + exit X3; B = NW / courtyard face: seminars, library, study)
# v20 (v19 shared-wall check): the link into the leg opens between a study room and the top's end, not past the WCs
# and changing rooms; janitor at its programme size; WC at the leg head; the top grows, so the courtyard widens
TEACH = {
    (0, "A"): [R("4.1a", "Classroom (45)", 85), R("4.1b", "Classroom (45)", 85), R("4.2b", "Seminar room", 37.5),
               FILL("-", "Study / break-out (unprogrammed)")],
    (0, "B"): [HRUN("Staff lounge + eating area (workers' recreation, 7.1)", [H("7.3", "Internal staff kitchen", 10),
                                                                            H("7.2", "Worker rest room", 30)]),
               R("7.5", "Worker changing rooms F + M", 30, w=4.45, win=None),
               R("7.4+9.3", "Janitor + cleaning staff room (cleaning supplies kept here)", 24),
               END, PASS("Link to the teaching leg"),
               R("-", "Study + group work area (unprogrammed)", None, w=HALF_D - PASS_W / 2.0)],
}
LEG = False   # v23: no teaching leg; one straight teaching wing
TEACH_ONE = {
    (0, "A"): [R("4.1a", "Classroom (45)", 85), R("4.1b", "Classroom (45)", 85), R("4.2b", "Seminar room", 37.5),
               R("4.2a", "Seminar room", 37.5), R("4.5", "Library + documentation", 75),
               FILL("-", "Study / break-out (unprogrammed)")],
    (0, "B"): [HRUN("Staff lounge + eating area (workers' recreation, 7.1)", [H("7.3", "Internal staff kitchen", 10),
                                                                            H("7.2", "Worker rest room", 30)]),
               R("7.5", "Worker changing rooms F + M", 30, w=4.45, win=None),
               R("7.4+9.3", "Janitor + cleaning staff room (cleaning supplies kept here)", 24),
               R("4.7", "Teaching WC block (lobby, no view in)", 20, win="high"),
               R("4.3+4.4", "Teaching lab (with its prep room)", 60), R("4.6", "Farmer practical workshop", 140),
               END, EXIT("X3")],
}
TEACH_LEG = {
    (0, "A"): [R("4.7", "Teaching WC block (lobby, no view in)", 20, win="high"),
               R("4.6", "Farmer practical workshop", 140), END, EXIT("X3")],
    (0, "B"): [R("4.2a", "Seminar room", 37.5), R("4.5", "Library + documentation", 75),
               R("4.3+4.4", "Teaching lab (with its prep room)", 60),
               FILL("-", "Study / break-out + reading (unprogrammed)")],
}
if not LEG:
    TEACH = TEACH_ONE
RES = {  # lab building, research + admin wing across the lines; A = the entrance hall side (moved east below);
         # v13: GF = labs (whole length), F1 = offices + admin over the first Lf m only (at most half the lab footprint)
    # v16 (shared-wall check of v15): goods-in + the waste store leave the entrance hall side and go to the service
    # end beside exit X4 (outside door for deliveries + waste collection, ASSUMED via the X4 passage); the space they
    # leave before the controlled link becomes a store (lay_strip gap rule)
    (0, "A"): [ESC("E3"), R("5.5a", "Lab + office WC block", 20, win="high"),
               dict(PASS("Controlled link (card reader) to the entrance hall"), at=PASS_AT),
               dict(CORE("C3"), at=PASS_AT + PASS_W),
               # v21 (Aras 17:27 UTC "shift goods-in room somewhere closer to enterance"): right after core C3
               # v24: goods-in + waste with their own outside doors, from the end of the entrance hall on
               dict(R("-", "Goods-in + sample receiving (delivery door)", None, w=3.0, fdoor=1.5, win=None),
                    at=PASS_AT + PASS_W / 2.0 + HALF_D),
               R("9.2", "Chemical + biological waste store (collection door)", 10, w=1.5, fdoor=1.0, win=None),
               R("5.2", "Lab support (receiving, drying, instruments, wash-up)", 190),
               # v28 (Aras 17:48-17:50 UTC): office group = one square block across the corridor at the wing end;
               # hall side: WC men | recreation | staff kitchen (opens only into the recreation room) | exit X4
               # v34 (Aras 08:00 UTC "make the WC's next to each other", "useless corridor"): both WCs side by side
               # here, no exit passage X4 (the spine runs to an escape door in the end wall)
               END, R("-", "WC women (2 WC, 1 of them accessible)", None, w=2.6, win="high"),
               R("-", "WC men (2 WC, 1 of them accessible)", None, w=2.6, win="high"),
               R("-", "Recreation room (research staff, unprogrammed)", None, w=5.6),
               R("-", "Staff kitchen (research)", None, w=2.4, inner=True, win="high")],
    (0, "B"): [R("5.1", "Research labs (soil, water, tissue, seed)", 190),
               HRUN("Seed + growth-chamber prep room", [H("5.3", "Growth-chamber room", 20, win=None),
                                             H("5.4", "Seed suite (3 rooms)", 20, win=None)]),
               # v28: plant room (2.9 m as v27, ASSUMED) beside the seed rooms + a store, away from occupied rooms;
               # the gap before the office block becomes a store (lay_strip gap rule)
               R("-", "Plant room (HVAC, ASSUMED)", None, w=2.9, win=None),
               # labs side of the office block: WC women | meeting room | open-plan office at the end corner
               # v34 (Aras 08:00 UTC "meeting room proportions are just wrong"): 4.8 m wide x ~7.2 m deep (~1:1.5,
               # 12 seats ASSUMED) beside the office (his 17:48 rule)
               END, R("-", "Meeting room (12, research)", None, w=4.8),
               R("6.2", "Research open-plan office", 65)],
    # v21 (Aras 17:27-17:28 UTC): office end = recreation room + staff kitchen next to each other (the
               # kitchen opens only into the recreation room); the study / write-up area is removed
               # v24: 2-person WCs (2.6 m wide: 1 standard + 1 accessible cubicle, ASSUMED); v25: before the
               # recreation room, so the kitchen (last, opening only into the recreation room) touches no WC
    (1, "A"): [ESC("E3"), R("5.5d", "WC block, admin floor (ASSUMED, +20 m2 to v5)", 20, win="high"),
               R("6.3", "Visiting + graduate desks", 60),
               dict(CORE("C3"), at=PASS_AT + PASS_W),
               HRUN("Research team room (shared desks)", [H("6.1a", "Lead researcher office", 10),
                                           H("6.1b", "Lead researcher office", 10)]),
               R("6.11a", "Meeting room (12)", 22.5), R("6.11b", "Meeting room (12)", 22.5),
               R("6.13", "Office service (copy, post, storage)", 30)],
    (1, "B"): [HRUN("Director's suite lobby + waiting", [H("6.4", "Director (CEO)", 15),
                                                         H("6.5", "Director's secretary", 10),
                                                         H("6.6", "Accounting + finance", 15),
                                                         H("6.7", "Human resources + administration", 10)]),
               HRUN("Programme team room + visitor waiting", [H("6.8", "Education + outreach office", 15),
                                               H("6.9", "Exhibition guides' office", 15)]),
               HRUN("Records + IT work room", [H("6.12", "Archive", 15, win=None), H("6.10", "IT office", 10),
                                               H("9.1", "Server room (next to IT)", 10, win=None)]),
               FILL("-", "Store (unprogrammed)", win="high")],
}
# v12 (model thread 8 Dec 15:27 UTC: the teaching wing ran 14.83 m into greenhouse GH2 west of the lab): the entrance
# hall + teaching wing stand on the EAST side of the research wing ("west" = v11 layout); the research link + core C3
# move to the east strip with them
TEACH_SIDE = "west"   # v23 (Aras 17:31 UTC "U in general look"): west again, as v18
# v19: east again (U of the lab itself); v18 was "west"
# v18 (Aras 8 Dec 16:41 UTC "Mirror the n6 right wing in vertical way on plan like create a U shape
                      # at least"): teaching wing + entrance hall mirrored to the west of the research wing, so purple
                      # (east from the grey box) and teaching (west from research) face each other = U open to the south
if TEACH_SIDE == "east":
    RES = dict(((fi_, "B" if sd_ == "A" else "A"), v_) for (fi_, sd_), v_ in RES.items())
PROGRAM_EXTRA = {"1.1": 330, "3.1+3.2": 240, "3.3": 15, "3.5a": 12.5, "3.5b": 12.5, "3.6": 10, "2.1": 550}


def width_of(it):
    k = it["kind"]
    if it.get("w"):
        return it["w"]
    if k == "r":
        return it["a"] / STRIP_CLR + WALL_INT
    if k == "h":
        return max(it["a"] / HALF_CLR + WALL_INT, 1.5)
    if k == "hrun":
        return sum(width_of(h) for h in it["rooms"])
    return {"core": CORE_W, "esc": ESC_W, "pass": PASS_W, "exit": EXIT_W, "fill": 0.0}[k]


def lay_strip(items, length):
    """positions: items before END flow from 0, after END back from length; 'at' pins a start; a fill (or the last
    flowing room for a gap under 1 m) takes the gap; a bigger gap becomes a store zone"""
    pre, post = [], []
    cur = pre
    for it in items:
        if it == END:
            cur = post
            continue
        cur.append(dict(it))
    out, s = [], 0.0
    for it in pre:
        if it.get("at") is not None:
            gap = it["at"] - s
            if gap > 1e-6:
                if out and gap < 1.0 and out[-1]["kind"] in ("r", "hrun", "fill"):
                    out[-1]["s1"] += gap
                else:
                    out.append(dict(kind="fill", code="-", name="Store (unprogrammed)", a=None, win=None,
                                    s0=s, s1=it["at"]))
            elif gap < -1e-3:
                log("FLAG layout: %s pinned at %.2f but the rooms before it reach %.2f" % (
                    it.get("tag") or it.get("name"), it["at"], s))
            s = max(s, it["at"])
        w = width_of(it)
        it["s0"], it["s1"] = s, s + w
        out.append(it)
        s += w
    e = length
    tail = []
    for it in reversed(post):
        w = width_of(it)
        it["s0"], it["s1"] = e - w, e
        tail.insert(0, it)
        e -= w
    gap = e - s
    fills = [it for it in out if it["kind"] == "fill"]
    if fills and gap > -1e-6:
        f = fills[-1]
        i = out.index(f)
        f["s1"] = f["s0"] + gap
        for it in out[i + 1:]:
            it["s0"] += gap
            it["s1"] += gap
    elif gap > 1e-6:
        if gap < 1.0 and out and out[-1]["kind"] in ("r", "hrun"):
            out[-1]["s1"] += gap
        else:
            out.append(dict(kind="fill", code="-", name="Store (unprogrammed)", a=None, win=None, s0=s, s1=e))
    elif gap < -1e-3:
        log("FLAG layout: strip over its length by %.2f m" % -gap)
    # widths of the rooms inside an hrun (v16: also after END, e.g. goods-in at the research service end)
    for it in out + tail:
        if it["kind"] == "hrun":
            x = it["s0"]
            for h in it["rooms"]:
                h["s0"], h["s1"] = x, x + width_of(h)
                x = h["s1"]
            it["rooms"][-1]["s1"] = it["s1"]
    # v10 (desktop run 8 Dec: a 0.9 m write-up fill at the research GF end got a door that did not fit): a fill
    # narrower than 1.2 m (v12: 2.0 m for a non-store strip, e.g. the 1.55 m study strip at the teaching end; stores keep 1.2 m) is no room; its width goes to the room before it
    for k in range(len(out) - 1, 0, -1):
        it = out[k]
        if it["kind"] == "fill" and 0.3 <= it["s1"] - it["s0"] < (1.2 if "Store" in it["name"] else 2.0) and out[k - 1]["kind"] in ("r", "hrun", "fill"):
            out[k - 1]["s1"] = it["s1"]
            it["s1"] = it["s0"]
    out = [it for it in out if not (it["kind"] == "fill" and it["s1"] - it["s0"] < 0.3)]   # v3: no empty stores
    return out + tail


def strip_len(items):
    s = 0.0
    for it in items:
        if it == END:
            continue
        if it.get("at") is not None:
            s = max(s, it["at"])
        s += width_of(it)
    return s




# ------------------------------------------------------------------ build
def build(ac):
    ZL = []                                            # v6: (x, y, label text, floor) per zone
    W, Z, D, WI, SL, ST = [], [], [], [], [], []      # walls, zones, doors, windows, slabs, stairs (data)
    wall_ops = []                                     # (wall index, kind, offset, width, height, sill)
    area_rows = []

    def wall(a, b, fi, h, t=WALL_INT, z=0.0, tag=""):
        trim = False   # v34: walls go up to the roof in one pass after the roofs (raise_to_roof), not to a fixed +9 m
        W.append({"begCoordinate": C(*a), "endCoordinate": C(*b), "floorIndex": fi, "zCoordinate": z,
                  "height": h, "thickness": t, "structureType": "Basic", "referenceLineLocation": "Center",
                  "_tag": tag, "_trim": trim})
        return len(W) - 1

    def op(wi, kind, off, w, h, sill=0.0):
        if isinstance(wi, list):                       # v6: a corridor wall split round the open stair bays
            for (a_, b_, wid_) in wi:
                if a_ - 1e-6 <= off <= b_ + 1e-6:
                    return op(wid_, kind, off - a_, w, h, sill)
            log("FLAG %s at %.2f falls in an open stair bay: left out" % (kind, off))
            return
        L = math.hypot(W[wi]["endCoordinate"]["x"] - W[wi]["begCoordinate"]["x"],
                       W[wi]["endCoordinate"]["y"] - W[wi]["begCoordinate"]["y"])
        if off - w / 2.0 < 0.05 or off + w / 2.0 > L - 0.05:
            log("FLAG %s %.2f m at %.2f does not fit wall %s (%.2f m): left out" % (kind, w, off, W[wi]["_tag"], L))
            return
        wall_ops.append((wi, kind, off, w, h, sill))

    def zone(code, name, pts, fi, prog=None, holes=None):
        a = poly_area(pts) - sum(poly_area(hh) for hh in (holes or []))
        nm = simple_name(name)                                     # v7: simple names, code as the zone number
        g = {"name": nm, "numberStr": code if code and code != "-" else "", "floorIndex": fi,
             "geometry": {"polygonCoordinates": [C(*p) for p in pts]}}
        if holes:
            g["geometry"]["holes"] = [{"polygonOutline": [C(*p) for p in hh]} for hh in holes]
        cx_ = sum(q[0] for q in pts) / len(pts)
        cy_ = sum(q[1] for q in pts) / len(pts)
        g["stampPosition"] = C(cx_, cy_)           # v9 (Aras 12:57 UTC): the zone's own stamp (box), no pointer labels
        Z.append(g)
        ZL.append((cx_, cy_, u"%s\n%.1f m2" % (nm, a), fi))      # v6: label text = zone name + drawn area
        flag = ""
        if prog:
            d = 100.0 * (a - prog) / prog
            flag = "" if abs(d) <= 10.0 else "  FLAG over +-10 %"
            area_rows.append(u"%-8s %-55s prog %7.1f  drawn %7.1f  %+6.1f %%%s" % (code, name[:55], prog, a, d, flag))
        else:
            area_rows.append(u"%-8s %-55s prog    -    drawn %7.1f" % (code, name[:55], a))
        return a

    def windows_over(wi, a, b, kind):
        """kind wide: strip windows (<= 5 m each) over the span; high: one high window"""
        span = b - a - 0.9
        if kind is None or span < 0.6:
            return
        if kind == "high":
            w = min(span, 2.0)
            op(wi, "window", (a + b) / 2.0, w, 0.9, 1.8)
            return
        n = int(math.ceil(span / 5.0))
        gap = 0.6
        w = (span - (n - 1) * gap) / n
        x = a + 0.45 + w / 2.0
        for _ in range(n):
            op(wi, "window", x, w, 2.4, 0.9)
            x += w + gap

    # ---- v11 frames. Local plan: +x along the red lines towards the lab, +y across them towards the purple bay
    # (his t); origin = the middle red line at the centre of his grey box (site: s = PUB_S along the line).
    yPs = YN - HALF_D                         # purple spine (upper bay), 10.75
    pu = Wing("purple", (HALF_D, yPs), (1.0, 0.0), (0.0, 1.0))           # A = north
    # v13: purple length = the exhibition (2.1, 550 m2) in the two strip ends after the fixed rooms (calc)
    fixP = [strip_len([it for it in PURPLE[(0, sd)] if it == END or it["kind"] != "fill"]) for sd in ("A", "B")]
    Lp = (550.0 / STRIP_CLR + sum(fixP)) / 2.0
    xP1 = HALF_D + Lp
    yH0 = YS + BACKSTAGE + HALL_LEN           # hall front wall (-2.65)
    yH1 = yH0 - HALL_LEN                      # stage back wall (-16.75)
    yA0 = yH0 + FOYER_B                       # atrium south edge, open to the conference foyer (1.35)
    acc = (0.0, (yA0 + YN) / 2.0)             # atrium circle centre
    XL = LAB_S - PUB_S                        # lab box centre line, 320.8 m east (site measurement, calc)
    res = Wing("research", (XL, YN), (0.0, -1.0), (-1.0, 0.0))           # runs south, A = west (hall side)
    Lr = max(strip_len(v) for (fi_, sd_), v in RES.items() if fi_ == 0)
    Lf = max(strip_len(v) for (fi_, sd_), v in RES.items() if fi_ == 1)   # v13: offices upstairs over 0..Lf
    sHc = PASS_AT + PASS_W / 2.0              # entrance hall centred on the controlled link
    sHa, sHb = sHc - HALF_D, sHc + HALF_D     # hall stretch along the research west wall
    yHc = YN - sHc
    tH = HALF_D if TEACH_SIDE == "west" else -HALF_D   # research strip side the hall stands against (t)
    hS = "A" if TEACH_SIDE == "west" else "B"
    if TEACH_SIDE == "west":
        xH1 = XL - HALF_D                     # research west wall
        xH0 = xH1 - LINK_GAP                  # entrance hall west side = teaching wing start
        teach = Wing("teaching", (xH0, yHc), (-1.0, 0.0), (0.0, 1.0))   # runs west, A = north
    else:
        xH0 = XL + HALF_D                     # research east wall
        xH1 = xH0 + LINK_GAP                  # entrance hall east side = teaching wing start
        teach = Wing("teaching", (xH1, yHc), (1.0, 0.0), (0.0, 1.0))    # runs east, A = north
    Lt = max(strip_len(v) for v in TEACH.values())
    Lg = max(strip_len(v) for v in TEACH_LEG.values())
    # v19: leg spine on the top's link bay (centre Lt - HALF_D), starts at the top's south (courtyard) face
    leg = Wing("teaching leg", teach.p(Lt - HALF_D, -HALF_D), (0.0, -1.0), (1.0, 0.0))   # runs south, A = east
    if LEG:
      log("lab U: teaching top %.1f m + leg %.1f m (x %.1f..%.1f, y %.1f..%.1f); courtyard %.1f m wide (research "
        "east wall to leg west wall) x %.1f m deep (to the research south end)" % (
            Lt, Lg, leg.o[0] - HALF_D, leg.o[0] + HALF_D, leg.o[1] - Lg, leg.o[1],
            (leg.o[0] - HALF_D) - (XL + HALF_D), leg.o[1] - (YN - Lr)))
    log("sizes: PUBLIC grey box %.1f x %.1f m (atrium %.1f + conference foyer %.1f + hall %.1f + backstage %.2f), "
        "purple wing %.1f x %.1f m along the upper bay (1 storey); LAB research wing %.1f x %.1f m across the lines "
        "(GF + offices upstairs over part, box measured %.1f m: %+.1f m), entrance hall %.1f x %.1f m, teaching wing %.1f x %.1f m (1 storey)"
        % (2 * HALF_D, YN - YS, YN - yA0, FOYER_B, HALL_LEN, BACKSTAGE, Lp, 2 * HALF_D, 2 * HALF_D, Lr, YN - YS,
           Lr - (YN - YS), LINK_GAP, 2 * HALF_D, Lt, 2 * HALF_D))
    log("site: local (0,0) = middle red line at s %.2f m from its start (30970.76, 31218.97) towards (31253.42, "
        "30883.18); +x along that line; lab box centre at local x %.1f (model thread measurement, 8 Dec)" % (PUB_S, XL))
    if YN - Lr < YS - 0.5:
        log("NOTE research wing runs %.1f m past the lower red line edge of his box (program needs %.1f m with "
            "storeys)" % (YS - (YN - Lr), Lr))
    def wo(ow, e0, e1, a, b, kind):
        """v11: windows only on the part of a room that lies along its outer wall (the research GF west wall stops
        where the entrance hall stands against it)"""
        a, b = max(a, 0.0), min(b, e1 - e0)
        if b - a >= 1.0:
            windows_over(ow, a, b, kind)

    # ---- wings: rooms, partitions, corridor walls, outer walls per floor
    def do_wing(wg, rooms, s_start, s_len, floors, ext, c0=0.075, c1=0.075):
        """ext: dict side -> (s_begin of the outer wall line, s_end) or None (no outer wall on that side);
        c0 / c1 (v7): zone clearance at the strip start / end (outer wall core or brick leaf there)"""
        res = {}
        lo = lambda x: x + (c0 if abs(x - s_start) < 1e-6 else 0.075)
        hi = lambda x: x - (c1 if abs(x - s_start - s_len) < 1e-6 else 0.075)
        for fi in floors:
            z_h = FLOOR_H
            cw = {}
            for side, sg in (("A", 1.0), ("B", -1.0)):
                items = rooms.get((fi, side), [])
                lay = lay_strip(items, s_len)
                res[(fi, side)] = lay
                # v6 (Aras 12:34 UTC "vertical circulations should be in open areas"): the corridor wall stops at
                # every stair bay, so each stair opens onto the public spine; lifts keep their shaft walls
                opn = sorted((it["s0"], it["s0"] + ESC_W) for it in lay if it["kind"] in ("core", "esc"))
                pieces, a_ = [], 0.0
                for (o0, o1) in opn + [(s_len, s_len)]:
                    if o0 - a_ > 0.05:
                        pieces.append((a_, o0, wall(wg.p(s_start + a_, sg * SPINE), wg.p(s_start + o0, sg * SPINE),
                                                    fi, FLOOR_H - SLAB_T,
                                                    tag="%s corridor %s F%d" % (wg.name, side, fi))))
                    a_ = max(a_, o1)
                cw[side] = pieces
                if ext.get(side):
                    e0, e1 = ext[side]
                    ow = wall(wg.p(e0, sg * HALF_D), wg.p(e1, sg * HALF_D), fi, z_h, t=WALL_EXT,
                              tag="%s outer %s F%d" % (wg.name, side, fi))
                else:
                    e0, ow = None, None
                t_in, t_out = sg * (SPINE + WALL_INT / 2), sg * (HALF_D - EXT_IN)
                for it in lay:
                    s0, s1 = s_start + it["s0"], s_start + it["s1"]
                    k = it["kind"]
                    # partition at the start of every bay (the first one is the foyer / end wall)
                    # v21: no partition right after an escape stair bay (its full-depth stair wall is already there)
                    prev_ = lay[lay.index(it) - 1] if lay.index(it) > 0 else None
                    if it["s0"] > 1e-6 and not (prev_ is not None and prev_["kind"] == "esc"
                                                and abs(prev_["s1"] - it["s0"]) < 1e-6):
                        pw_ = wall(wg.p(s0, sg * SPINE), wg.p(s0, sg * HALF_D), fi, FLOOR_H - SLAB_T,
                                   tag="%s part %s F%d" % (wg.name, side, fi))
                        if it.get("inner"):   # v9 (Aras 13:22 UTC "cafe should have a kitchen in itself"): the
                            # kitchen opens straight into the room before it (door in their shared wall), not the spine
                            op(pw_, "door", (HALF_D - SPINE) / 2.0, 1.0, 2.1)
                    if k in ("r", "fill"):
                        zone(it.get("code"), it["name"], wg.rect(lo(s0), hi(s1), t_in, t_out), fi,
                             it.get("a") if k == "r" else None)
                        if it.get("inner"):
                            pass                                                 # reached from the room before it
                        elif "WC" in it["name"]:
                            op(cw[side], "door", s0 + 0.8 - s_start, 1.0, 2.1)    # WC: door at the edge, lobby inside
                        else:
                            op(cw[side], "door", (s0 + s1) / 2.0 - s_start, 1.2 if (it.get("a") or 0) >= 60 else 1.0,
                               2.1)
                        if ow is not None:
                            a0, a1 = s0 - e0, s1 - e0
                            if it.get("fdoor"):
                                op(ow, "door", a0 + 0.3 + it["fdoor"] / 2.0, it["fdoor"], 2.4)
                                wo(ow, e0, e1, a0 + it["fdoor"] + 0.6, a1, it.get("win", "wide"))
                            else:
                                wo(ow, e0, e1, a0, a1, it.get("win", "wide"))
                    elif k == "hrun":
                        t_h = sg * H_WALL_T
                        hw = wall(wg.p(s0, t_h), wg.p(s1, t_h), fi, FLOOR_H - SLAB_T,
                                  tag="%s hrun %s F%d" % (wg.name, side, fi))
                        zone("-", it["name"], wg.rect(lo(s0), hi(s1), t_in, t_h - sg * 0.075), fi)
                        op(cw[side], "door", (s0 + s1) / 2.0 - s_start, 1.2, 2.1)
                        for h in it["rooms"]:
                            h0, h1 = s_start + h["s0"], s_start + h["s1"]
                            if h is not it["rooms"][0]:
                                wall(wg.p(h0, t_h), wg.p(h0, sg * HALF_D), fi, FLOOR_H - SLAB_T,
                                     tag="%s hpart %s F%d" % (wg.name, side, fi))
                            zone(h["code"], h["name"], wg.rect(lo(h0), hi(h1), t_h + sg * 0.075, t_out), fi,
                                 h["a"])
                            op(hw, "door", (h0 + h1) / 2.0 - s0, 0.9 if (h1 - h0) < 2.2 else 1.0, 2.1)
                            if ow is not None:
                                wo(ow, e0, e1, h0 - e0, h1 - e0, h.get("win", "wide"))
                    elif k in ("core", "esc"):
                        stair_bay(wg, sg, s0, fi, it, cw[side], s_start)
                        if k == "core":
                            lift(wg, sg, s0 + ESC_W, fi, cw[side], s_start, it["tag"], it.get("roof"))
                        if ow is not None and 0.7 < s0 + 1.5 - e0 < e1 - e0 - 0.7:
                            op(ow, "window", s0 + 1.5 - e0, 1.2, 1.2, 2.2)        # v7: over the half landing
                    elif k in ("pass", "exit"):
                        zone("-", it.get("name") or (("Circulation spine exit " if k == "exit" else "Exit bay ") + it["tag"]),
                             wg.rect(lo(s0), hi(s1), t_in, t_out), fi)
                        op(cw[side], "door", (s0 + s1) / 2.0 - s_start, min(1.8, s1 - s0 - 0.4), 2.1)
                        if ow is not None and s0 >= e0 - 1e-6:
                            if k == "exit":
                                op(ow, "door", (s0 + s1) / 2.0 - e0, min(1.2, s1 - s0 - 0.4), 2.4)
                            else:
                                wo(ow, e0, e1, s0 - e0, s1 - e0, "wide")
                # spine zone
                if side == "A":
                    zone("-", "Circulation spine (2.35 m clear)",
                         wg.rect(s_start, s_start + s_len, -SPINE + WALL_INT / 2, SPINE - WALL_INT / 2), fi)
        return res
    def flight_base(a, b):
        """v6: CreateStairs keeps point 1, lays the flight to the RIGHT of the baseline (baseline = left edge) and
        sets its length from stepNum x tread (laptop measurement of v5, 7 Dec 12:4x UTC); a, b = centre line ->
        the baseline is the centre line moved FLIGHT_W / 2 to the left of a->b (global axes, any wing frame)"""
        ax, ay = C(*a)["x"], C(*a)["y"]
        bx, by = C(*b)["x"], C(*b)["y"]
        L = math.hypot(bx - ax, by - ay)
        lx, ly = -(by - ay) / L * FLIGHT_W / 2.0, (bx - ax) / L * FLIGHT_W / 2.0
        return [{"x": round(ax + lx, 4), "y": round(ay + ly, 4)}, {"x": round(bx + lx, 4), "y": round(by + ly, 4)}]

    def stair_bay(wg, sg, s0, fi, it, cwi, s_start):
        """U stair: 2 flights of 12 risers, 1.2 m wide, landing at the spine and at the facade"""
        t0 = sg * (SPINE + WALL_INT / 2)          # inner face
        tl = sg * (SPINE + WALL_INT / 2 + 1.4)    # end of the lower landing
        tf = tl + sg * 12 * TREAD                 # v6: end of the flights (Archicad makes 12 x tread = 3.36 m, measured)
        t_end = tf if fi == 0 else sg * (HALF_D - EXT_IN)  # v7: GF stair zone stops at the storage under the landing
        zone("-", "Stair %s (2 x 12 risers %.3f / %.2f m, flights %.1f m)" % (it["tag"], RISER, TREAD, FLIGHT_W),
             wg.rect(s0 + 0.075, s0 + ESC_W - 0.075, t0, t_end - sg * 0.05), fi)
        if fi == 0:   # v7 (Aras 12:46 UTC "leftover space behind the stairs ... storage units"): store under the half
            # landing (+2.0 m, 1.8 m clear), reached under flight 2 (headroom >= 1.8 m at its door, ASSUMED ok for a store)
            sw_ = wall(wg.p(s0, tf), wg.p(s0 + ESC_W, tf), 0, FLOOR_H / 2.0 - 0.2, t=0.10, tag="stair %s store" % it["tag"])
            op(sw_, "door", ESC_W - 0.15 - FLIGHT_W / 2.0, 0.8, 1.7)
            if it.get("kind") != "core":      # escape stairs: store on its own; cores: merged with the riser (lift())
                zone("-", "Store under the landing %s" % it["tag"],
                     wg.rect(s0 + 0.075, s0 + ESC_W - 0.075, tf + sg * 0.05, sg * (HALF_D - EXT_IN)), 0)
        # v9 (Aras 13:20-13:21 UTC "merge the rooms shaft and stair [store] ... into a storage", "for everywhere"):
        # at a core the GF stair wall stops at the store wall, so the under-landing store and the riser are one room
        t_sw = tf if (fi == 0 and it.get("kind") == "core") else sg * HALF_D
        wall(wg.p(s0 + ESC_W, sg * SPINE), wg.p(s0 + ESC_W, t_sw), fi, FLOOR_H - SLAB_T,
             tag="stair wall %s F%d" % (it["tag"], fi))
        if fi == 1:                               # v6: guard over the open well at the arrival landing (1.1 m ASSUMED)
            wall(wg.p(s0 + 0.15, tl), wg.p(s0 + 0.15 + FLIGHT_W, tl), 1, 1.1, t=0.1,
                 tag="stair %s well guard" % it["tag"])
        for (f, z) in [(fi, fi * FLOOR_H)]:
            if f == 0 or (f == 1 and it.get("roof")):
                xa, xb = s0 + 0.15 + FLIGHT_W / 2.0, s0 + ESC_W - 0.15 - FLIGHT_W / 2.0
                ST.append({"baseLinePoints": flight_base(wg.p(xa, tl), wg.p(xa, tf)), "zCoordinate": z,
                           "floorIndex": f, "totalHeight": FLOOR_H / 2.0, "flightWidth": FLIGHT_W, "stepNum": 12,
                           "riserHeight": RISER, "treadDepth": TREAD, "_tag": "%s F%d flight 1" % (it["tag"], f)})
                ST.append({"baseLinePoints": flight_base(wg.p(xb, tf), wg.p(xb, tl)), "zCoordinate": z + FLOOR_H / 2.0,
                           "floorIndex": f, "totalHeight": FLOOR_H / 2.0, "flightWidth": FLIGHT_W, "stepNum": 12,
                           "riserHeight": RISER, "treadDepth": TREAD, "_tag": "%s F%d flight 2" % (it["tag"], f)})
                SL.append({"level": z + FLOOR_H / 2.0, "floorIndex": f, "thickness": 0.2,
                           "structureType": "Basic", "referencePlaneLocation": "Top",
                           "polygonCoordinates": [C(*p) for p in wg.rect(s0 + 0.15, s0 + ESC_W - 0.15, tf,
                                                                         sg * (HALF_D - EXT_IN))],
                           "_tag": "%s F%d mid landing" % (it["tag"], f)})
        STAIR_HOLES.append(wg.rect(s0 + 0.15, s0 + ESC_W - 0.15, tl, sg * (HALF_D - EXT_IN)))
        if it.get("roof"):
            ROOF_HOLES.append(wg.rect(s0 + 0.15, s0 + ESC_W - 0.15, tl, sg * (HALF_D - EXT_IN)))
            if fi == 1:
                HOUSINGS.append((wg, sg, s0, ESC_W, it["tag"]))

    def lift(wg, sg, s0, fi, cwi, s_start, tag, roof=False):
        tb = sg * (SPINE + 2.6)
        wall(wg.p(s0, tb), wg.p(s0 + CORE_W - ESC_W, tb), fi, FLOOR_H - SLAB_T, tag="lift back %s" % tag)
        zone("-", "Lift %s (car 1.10 x 1.40 m, EN 81-70 type 2)" % tag,
             wg.rect(s0 + 0.075, s0 + CORE_W - ESC_W - 0.075, sg * (SPINE + 0.075), tb - sg * 0.075), fi)
        fa = sg * (HALF_D - EXT_IN)
        if fi == 0:   # v9: riser + store under the landing = one Store (L shape: lift column beyond the lift back
            # wall + stair column beyond the store wall at tf); tf as in stair_bay()
            tf = sg * (SPINE + WALL_INT / 2 + 1.4) + sg * 12 * TREAD
            sa = s0 - ESC_W                       # start of the stair column
            pts = [wg.p(sa + 0.075, tf + sg * 0.05), wg.p(s0 + 0.075, tf + sg * 0.05), wg.p(s0 + 0.075, tb + sg * 0.075),
                   wg.p(s0 + CORE_W - ESC_W - 0.075, tb + sg * 0.075), wg.p(s0 + CORE_W - ESC_W - 0.075, fa),
                   wg.p(sa + 0.075, fa)]
            zone("-", "Store %s (riser + under the landing)" % tag, pts, 0)
        else:         # first floor: no store under a landing here (stair well beside it), riser stays a shaft
            zone("-", "Riser / shaft %s" % tag,
                 wg.rect(s0 + 0.075, s0 + CORE_W - ESC_W - 0.075, tb + sg * 0.075, fa), fi)
        op(cwi, "door", s0 + 1.3 - s_start, 0.9, 2.1)
        STAIR_HOLES.append(wg.rect(s0 + 0.15, s0 + CORE_W - ESC_W - 0.15, sg * (SPINE + 0.15), tb - sg * 0.15))
        if roof:
            ROOF_HOLES.append(STAIR_HOLES[-1])

    STAIR_HOLES, ROOF_HOLES, HOUSINGS = [], [], []
    do_wing(pu, PURPLE, 0.0, Lp, (0,), {"A": (0.0, Lp), "B": (0.0, Lp)}, c1=EXT_IN)
    do_wing(teach, TEACH, 0.0, Lt, (0,), {"A": (0.0, Lt), "B": (0.0, Lt - 2 * HALF_D if LEG else Lt)}, c1=EXT_IN)
    if LEG:
        do_wing(leg, TEACH_LEG, 0.0, Lg, (0,), {"A": (0.0, Lg), "B": (0.0, Lg)}, c1=EXT_IN)
    # research GF: the west outer wall starts where the entrance hall ends (the hall wall is drawn below)
    do_wing(res, RES, 0.0, Lr, (0,), {hS: (sHb, Lr), ("B" if hS == "A" else "A"): (0.0, Lr)}, c0=EXT_IN, c1=EXT_IN)
    do_wing(res, RES, 0.0, Lf, (1,), {"A": (0.0, Lf), "B": (0.0, Lf)}, c0=EXT_IN, c1=EXT_IN)
    log("rooms: %d zones so far, %d walls, %d openings" % (len(Z), len(W), len(wall_ops)))
    def wtag(tag):
        for i, w_ in enumerate(W):
            if w_["_tag"] == tag:
                return i
        return None

    # ---- grey box (v13: ONE floor, tall): atrium (the only public entrance, Aras 7 Dec 13:34 UTC) | conference foyer
    # + projection room | hall + backstage; the atrium and the hall are open to the roof, no gallery floor
    xi = HALF_D - EXT_IN
    zone("1.1", "Atrium: entrance, gathering + conference foyer",
         [(-xi, yA0), (xi, yA0), (xi, YN - EXT_IN), (-xi, YN - EXT_IN)], 0, 330)
    dep = (yA0 - 0.075) - (yH0 + 0.075)
    xp = -xi + 30.0 / dep
    zone("3.4", "Projection / light / control room", [(-xi, yH0 + 0.075), (xp - 0.075, yH0 + 0.075),
                                                      (xp - 0.075, yA0 - 0.075), (-xi, yA0 - 0.075)], 0, 30)
    zone("-", "Conference foyer (open to the atrium)", [(xp + 0.075, yH0 + 0.075), (xi, yH0 + 0.075), (xi, yA0),
                                                       (xp + 0.075, yA0)], 0)
    pw = wall((-HALF_D, yA0), (xp, yA0), 0, FLOOR_H - SLAB_T, tag="projection north wall")
    pp = wall((xp, yH0), (xp, yA0), 0, FLOOR_H - SLAB_T, tag="projection part")
    op(pp, "door", dep / 2.0 + 0.075, 1.0, 2.1)
    # outer walls of the grey box; offsets along the west / east walls = y - YS
    oy = lambda y: y - YS
    for fi in (0, 1):
        ww = wall((-HALF_D, YS), (-HALF_D, YN), fi, FLOOR_H, t=WALL_EXT, tag="grey west F%d" % fi)
        # GF: the east wall stops at the purple wing; F1: it closes the grey box above the purple roof (gable)
        ew = wall((HALF_D, YS), (HALF_D, YN - 2 * HALF_D if fi == 0 else YN), fi, FLOOR_H, t=WALL_EXT,
                  tag="grey east F%d" % fi)
        nw = wall((-HALF_D, YN), (HALF_D, YN), fi, FLOOR_H, t=WALL_EXT, tag="atrium north F%d" % fi)
        wall((-HALF_D, YS), (HALF_D, YS), fi, FLOOR_H, t=WALL_EXT, tag="grey tip F%d" % fi)
        if fi == 0:
            for wi_ in (ww, ew):           # hall EMERGENCY exits (not entrances), both sides
                op(wi_, "door", oy(yH1 + 3.0), 1.8, 2.4)
                op(wi_, "door", oy(yH0 - 3.0), 1.8, 2.4)
                windows_over(wi_, oy(yH0), oy(yA0), "wide")                     # projection room / foyer
            # v9 (Aras 13:25-13:26 UTC "more monumental"): portals = two 3.0 m double doors 3.4 m high (ASSUMED)
            for d_ in (-1.7, 1.7):
                op(ww, "door", oy(acc[1]) + d_, 3.0, 3.4)
                op(nw, "door", HALF_D + d_, 3.0, 3.4)
            windows_over(ww, oy(yA0), oy(acc[1]) - 3.5, "wide")
            windows_over(ww, oy(acc[1]) + 3.5, oy(YN), "wide")
            windows_over(nw, 0.0, HALF_D - 3.5, "wide")
            windows_over(nw, HALF_D + 3.5, 2 * HALF_D, "wide")
        else:
            for wi_ in (ww, ew):           # clerestory over the seats
                for k in (-1, 1):
                    op(wi_, "window", oy((yH0 + yH1) / 2.0) + k * 3.0, 4.0, 1.0, 1.6)
            windows_over(ww, oy(yA0), oy(YN), "wide")                            # high light into the atrium
            windows_over(nw, 0.0, 2 * HALF_D, "wide")
    # conference hall (double height) + backstage
    zone("3.1+3.2", "Conference hall, 150 seats + stage (double height)",
         [(-xi, yH1 + 0.075), (xi, yH1 + 0.075), (xi, yH0 - 0.075), (-xi, yH0 - 0.075)], 0, 240)
    hw0 = wall((-HALF_D, yH0), (HALF_D, yH0), 0, 2 * FLOOR_H - SLAB_T, tag="hall front wall")
    for d_ in (0.0, 5.5):
        op(hw0, "door", HALF_D + d_, 1.8, 2.4)
    op(hw0, "window", (-xi + xp) / 2.0 + HALF_D, 1.6, 0.6, 1.2)                # projection port to the hall
    hw1 = wall((-HALF_D, yH1), (HALF_D, yH1), 0, FLOOR_H - SLAB_T, tag="stage back wall")
    bs = [("3.3", "Chair + equipment store", 15), ("3.5a", "Dressing room + shower + WC", 12.5),
          ("3.5b", "Dressing room + shower + WC", 12.5), ("3.6", "Make-up / speaker preparation", 10)]
    tot_a = sum(b[2] for b in bs)
    x = -xi
    for i, (code, nm, ar) in enumerate(bs):
        x1 = x + 2 * xi * ar / tot_a
        zone(code, nm, [(x + 0.06, YS + EXT_IN), (x1 - 0.06, YS + EXT_IN), (x1 - 0.06, yH1 - 0.075),
                        (x + 0.06, yH1 - 0.075)], 0, ar)
        op(hw1, "door", (x + x1) / 2.0 + HALF_D, 0.9, 2.1)
        if i < len(bs) - 1:
            wall((x1, YS), (x1, yH1), 0, FLOOR_H - SLAB_T, t=0.12, tag="backstage part")
        x = x1
    # v13: no plant room over the backstage (it had no stair): the public building is one floor; the backstage gets a
    # ceiling slab only
    # purple wing (v13: 1 storey): strip ends at the atrium (spine open): cloak lobby + cafe off it
    for sg in (1.0, -1.0):
        fe_ = wall(pu.p(0.0, sg * SPINE), pu.p(0.0, sg * HALF_D), 0, FLOOR_H - SLAB_T, tag="purple atrium end")
        op(fe_, "door", (H_WALL_T - SPINE) / 2.0 if sg > 0 else (HALF_D - SPINE) / 2.0, 1.8, 2.4)
    wall(pu.p(Lp, HALF_D), pu.p(Lp, -HALF_D), 0, FLOOR_H, t=WALL_EXT, tag="purple end wall")

    # ---- lab building: teaching wing | entrance hall (the private entrance, Aras 7 Dec 13:34 UTC) | research wing
    wall(teach.p(Lt, HALF_D), teach.p(Lt, -HALF_D), 0, FLOOR_H, t=WALL_EXT, tag="teaching west wall")
    # v19: teaching leg: far (south) end wall; its strips start at the top's south face (spine open into the link bay)
    for sg in ((1.0, -1.0) if LEG else ()):
        if sg > 0:
            wall(leg.p(Lg, HALF_D), leg.p(Lg, -HALF_D), 0, FLOOR_H, t=WALL_EXT, tag="teaching leg end wall")
        wall(leg.p(0.0, sg * SPINE), leg.p(0.0, sg * HALF_D), 0, FLOOR_H, t=WALL_EXT, tag="teaching top / leg wall")
    for sg in (1.0, -1.0):                 # teaching strip ends at the hall, spine open
        wall(teach.p(0.0, sg * SPINE), teach.p(0.0, sg * HALF_D), 0, FLOOR_H - SLAB_T, tag="teaching hall end")
    for fi in (0, 1):
        wall(res.p(0.0, HALF_D), res.p(0.0, -HALF_D), fi, FLOOR_H, t=WALL_EXT, tag="research north wall F%d" % fi)
        Le_ = Lr if fi == 0 else Lf
        ee = wall(res.p(Le_, HALF_D), res.p(Le_, -HALF_D), fi, FLOOR_H, t=WALL_EXT, tag="research south wall F%d" % fi)
        if fi == 1:
            op(ee, "window", HALF_D, 2.2, 2.4, 0.9)
        else:   # v34: the spine ends in the escape door (X4 passage removed)
            op(ee, "door", HALF_D, 1.2, 2.4)
    wall(res.p(0.0, tH), res.p(sHa, tH), 0, FLOOR_H, t=WALL_EXT, tag="research hall-side wall north end")
    # v9 (Aras 13:31 + 13:34 UTC "explicitly private with no easy access"): research + admin are reached from the hall
    # through ONE controlled 1.8 m door (card reader ASSUMED) at the link bay
    hr = wall(res.p(sHa, tH), res.p(sHb, tH), 0, FLOOR_H - SLAB_T, t=0.25, tag="entrance hall / research wall")
    op(hr, "door", sHc - sHa, 1.8, 2.4)
    for sg, tg in ((1.0, "N"), (-1.0, "S")):
        bw = wall((xH0, yHc + sg * HALF_D), (xH1, yHc + sg * HALF_D), 0, FLOOR_H, t=WALL_EXT, tag="entrance hall " + tg)
        # v19: 4.0 m doors on both sides = breezeway (NE summer wind through the hall into the courtyard)
        op(bw, "door", LINK_GAP / 2.0, 4.0, 2.6)
        windows_over(bw, 0.0, LINK_GAP / 2.0 - 2.3, "wide")
        windows_over(bw, LINK_GAP / 2.0 + 2.3, LINK_GAP, "wide")
    xa_, xb_ = (xH0 + 0.075, xH1 - 0.125) if TEACH_SIDE == "west" else (xH0 + 0.125, xH1 - 0.075)
    zone("-", "Entrance hall (staff, teaching + research, controlled)",
         [(xa_, yHc - HALF_D + EXT_IN), (xb_, yHc - HALF_D + EXT_IN),
          (xb_, yHc + HALF_D - EXT_IN), (xa_, yHc + HALF_D - EXT_IN)], 0)

    # ---- slabs
    pubR = [(-HALF_D, YN), (HALF_D, YN), (HALF_D, YS), (-HALF_D, YS)]          # grey box (2 storeys)
    purR = [(HALF_D, YN), (xP1, YN), (xP1, YN - 2 * HALF_D), (HALF_D, YN - 2 * HALF_D)]
    teaR = [teach.p(0.0, HALF_D), teach.p(Lt, HALF_D), teach.p(Lt, -HALF_D), teach.p(0.0, -HALF_D)]
    legR = [leg.p(0.0, HALF_D), leg.p(Lg, HALF_D), leg.p(Lg, -HALF_D), leg.p(0.0, -HALF_D)] if LEG else []   # v19
    hallR = [(xH0, yHc + HALF_D), (xH1, yHc + HALF_D), (xH1, yHc - HALF_D), (xH0, yHc - HALF_D)]
    resR = [res.p(0.0, HALF_D), res.p(0.0, -HALF_D), res.p(Lr, -HALF_D), res.p(Lr, HALF_D)]
    hall_hole = [(-HALF_D + 0.15, yH0 - 0.15), (HALF_D - 0.15, yH0 - 0.15), (HALF_D - 0.15, yH1 + 0.15),
                 (-HALF_D + 0.15, yH1 + 0.15)]
    log("areas: public footprint %.0f m2 (grey box %.0f, purple %.0f), lab %.0f m2 (teaching %.0f, hall %.0f, "
        "research %.0f)" % (poly_area(pubR) + poly_area(purR), poly_area(pubR), poly_area(purR),
                            poly_area(teaR) + poly_area(legR) + poly_area(hallR) + poly_area(resR), poly_area(teaR), poly_area(hallR),
                            poly_area(resR)))
    def slab(pts, level, fi, tag, holes=None, t=SLAB_T):
        d = {"level": level, "floorIndex": fi, "thickness": t, "structureType": "Basic",
             "referencePlaneLocation": "Top", "polygonCoordinates": [C(*p) for p in pts], "_tag": tag}
        if holes:
            d["holes"] = [{"polygonOutline": [C(*p) for p in hh]} for hh in holes]
        SL.append(d)

    for pts, tg in ((pubR, "public"), (purR, "purple"), (teaR, "teaching"), (hallR, "entrance hall"),
                    (resR, "research"), (legR, "teaching leg")):
        if pts:
            slab(pts, 0.0, 0, "ground slab " + tg)

    def dedupe(hs):
        seen, out = set(), []
        for h in hs:
            k = tuple((round(x, 2), round(y, 2)) for x, y in h)
            if k not in seen:
                seen.add(k)
                out.append(h)
        return out
    main_st = dedupe(STAIR_HOLES)
    # v13: public = one floor (only the plant room over the backstage); research F1 over 0..Lf only
    slab([(-HALF_D, yH1), (HALF_D, yH1), (HALF_D, YS), (-HALF_D, YS)], FLOOR_H, 1, "backstage ceiling (no room above)")
    resR1 = [res.p(0.0, HALF_D), res.p(0.0, -HALF_D), res.p(Lf, -HALF_D), res.p(Lf, HALF_D)]
    slab(resR1, FLOOR_H, 1, "F1 slab research", holes=[h for h in main_st if _inside(h, resR1)])
    f1_pub = 0.0
    log("v13 upper floors (Aras 15:40 UTC: at most half of the ground floor): public %.0f of %.0f m2 (%.0f %%), lab "
        "%.0f of %.0f m2 (%.0f %%)" % (f1_pub, poly_area(pubR) + poly_area(purR),
                                      100.0 * f1_pub / (poly_area(pubR) + poly_area(purR)), poly_area(resR1),
                                      poly_area(teaR) + poly_area(legR) + poly_area(hallR) + poly_area(resR),
                                      100.0 * poly_area(resR1) / (poly_area(teaR) + poly_area(legR) + poly_area(hallR) + poly_area(resR))))
    slab(hallR, FLOOR_H, 1, "entrance hall roof (flat, falls outward ASSUMED 2 %)")
    # v7 (Aras 12:47 UTC): no slabs at the roof story; the folded roof is the only roof
    # ---- v31 roofs: one pitch, one rule per building (see the v31 note at the top)
    RF, CL, BM = [], [], []

    def facet(p1, p2, p3, tag, glass=False, more=()):
        (x1, y1, z1), (x2, y2, z2), (x3, y3, z3) = p1, p2, p3
        det = (x2 - x1) * (y3 - y1) - (x3 - x1) * (y2 - y1)
        if abs(det) < 1e-6:
            log("FLAG facet %s: no area, left out" % tag)
            return
        a = ((z2 - z1) * (y3 - y1) - (z3 - z1) * (y2 - y1)) / det
        b = ((x2 - x1) * (z3 - z1) - (x3 - x1) * (z2 - z1)) / det
        g = math.hypot(a, b)
        allp = (p1, p2, p3) + tuple(more)
        lo = min(allp, key=lambda q: q[2])
        d = {"level": round(lo[2], 4), "thickness": FACET_T, "structureType": "Basic", "floorIndex": 2,
             "polygonCoordinates": [C(q[0], q[1]) for q in allp], "_tag": tag, "_glass": glass,
             "_zmax": max(q[2] for q in allp)}
        if g < 1e-4:
            log("FLAG facet %s is flat: left out" % tag)
            return
        hx, hy = b / g, -a / g                    # level direction; the plane rises on its left (= along the fall)
        if MIRROR:   # v26: a mirror turns the rise side over: run the pivot line the other way
            hx, hy = -hx, -hy
        d["pivotLine"] = {"begCoordinate": C(lo[0], lo[1]), "endCoordinate": C(lo[0] + hx, lo[1] + hy)}
        d["angle"] = math.atan(g)
        q1, q2, q3 = [(C(q[0], q[1])["x"], C(q[0], q[1])["y"], q[2]) for q in (p1, p2, p3)]   # v34: file-frame plane
        dt_ = (q2[0] - q1[0]) * (q3[1] - q1[1]) - (q3[0] - q1[0]) * (q2[1] - q1[1])
        d["_pl"] = (q1, ((q2[2] - q1[2]) * (q3[1] - q1[1]) - (q3[2] - q1[2]) * (q2[1] - q1[1])) / dt_,
                    ((q2[0] - q1[0]) * (q3[2] - q1[2]) - (q3[0] - q1[0]) * (q2[2] - q1[2])) / dt_)
        RF.append(d)

    def under_z(d, x, y):
        """v34: underside height of roof plane d at file point (x, y)"""
        q1, a, b = d["_pl"]
        return q1[2] + a * (x - q1[0]) + b * (y - q1[1])
    TANP = math.tan(math.radians(PITCH_DEG))
    NORTH = (math.sin(math.radians(SITE_ROT)), math.cos(math.radians(SITE_ROT)))   # survey +y seen in the file

    def fvec(wg, du, dt):
        a, b = C(*wg.p(0.0, 0.0)), C(*wg.p(du, dt))
        return b["x"] - a["x"], b["y"] - a["y"]

    def north_sign(wg):
        nx, ny = fvec(wg, 0.0, 1.0)
        return 1.0 if nx * NORTH[0] + ny * NORTH[1] >= 0 else -1.0

    def posts(name, wg, ss_, t_edge, z_of, lean, skip=None):
        """timber posts on the terrace slab under the overhang at the given s; z_of(s) = roof underside over s at
        t_edge; a leaning post's top moves along the wing, so its height is solved for the plane over its TOP and it
        ends POST_IN inside that plane (v34); skip = (s0, s1) where another wing abuts"""
        ux, uy = fvec(wg, 1.0, 0.0)
        ang = math.atan2(uy, ux)
        tl = math.tan(math.radians(POST_LEAN)) if lean else 0.0
        n = 0
        for k, s_ in enumerate(ss_):
            if skip and skip[0] <= s_ <= skip[1]:
                continue
            dr = (1.0 if k % 2 else -1.0) if 0 < k < len(ss_) - 1 else (1.0 if k == 0 else -1.0)
            h = z_of(s_) + POST_IN
            for _i in range(6):
                h = z_of(s_ + dr * tl * h) + POST_IN
            c = C(*wg.p(s_, t_edge))
            e = {"coordinates": {"x": c["x"], "y": c["y"], "z": 0.0}, "height": round(h, 4),
                 "width": POST_D, "circleBased": True, "floorIndex": 0, "_x": c["x"], "_tag": "%s post %d" % (name, k)}
            if lean:
                e.update({"slantAngle": math.radians(90.0 - POST_LEAN),
                          "slantDirectionAngle": ang + (0.0 if dr > 0 else math.pi)})
            CL.append(e)
            n += 1
        return n

    def terrace(name, wg, s0, s1, ss, skip=None):
        """covered terrace slab under the OV overhang at floor level (ASSUMED: ground at the floor level)"""
        parts = [(s0, s1)] if not skip else [(s0, max(s0, skip[0])), (min(s1, skip[1]), s1)]
        for a_, b_ in parts:
            if b_ - a_ > 1.0:
                slab(wg.rect(a_, b_, ss * HALF_D, ss * (HALF_D + OV)), 0.0, 0, "covered terrace " + name)

    def fold_chain(name, wg, L, z_e, ext0=EAVE_OV, ext1=EAVE_OV, glass_c=None):
        """PUBLIC rule (v34, Nil's hub language): one continuous chain of single-tilt planes along the wing, PITCH_DEG
        alternately up and down, each plane starting at the height where the one before ends (folds every ~FOLD m);
        a plane spans the whole depth from the eave (EAVE_OV) to the terrace edge (OV, southern face); valleys sit on
        the wall tops at z_e, ridges z_e + FOLD x tan(pitch)"""
        sn = north_sign(wg)
        ss = -sn
        n = max(2, int(round(L / FOLD)))
        b = L / n
        rise = b * TANP
        zk = [z_e + (rise if k % 2 else 0.0) for k in range(n + 1)]

        def z_of(s_):
            k = min(max(int(math.floor(s_ / b)), 0), n - 1)
            return zk[k] + (zk[k + 1] - zk[k]) * (s_ - k * b) / b
        tN, tS = sn * (HALF_D + EAVE_OV), ss * (HALF_D + OV)
        for k in range(n):
            s0 = k * b - (ext0 if k == 0 else 0.0)
            s1 = (k + 1) * b + (ext1 if k == n - 1 else 0.0)
            mx, my = wg.p((s0 + s1) / 2.0, 0.0)
            gl = bool(glass_c and math.hypot(mx - glass_c[0], my - glass_c[1]) < ATR_R)
            facet(wg.p(s0, tN) + (z_of(s0),), wg.p(s1, tN) + (z_of(s1),), wg.p(s1, tS) + (z_of(s1),),
                  "%s fold %d" % (name, k), gl, more=(wg.p(s0, tS) + (z_of(s0),),))
        t_p = ss * (HALF_D + OV - 0.3)
        n_p = posts(name, wg, [min(max(k * b, 0.3), L - 0.3) for k in range(n + 1)], t_p, z_of, True)
        terrace(name, wg, 0.0, L, ss)
        WINGS.append({"name": name, "rule": "public folded chain", "p0": C(*wg.p(0.0, 0.0)), "p1": C(*wg.p(L, 0.0)),
                      "south": C(*wg.p(L / 2.0, ss * (HALF_D + OV))), "z_eave": z_e, "z_top": z_e + rise})
        log("roof %s (public folded chain): %d planes of %.2f m, pitch %.1f deg alternating, valleys %.2f, ridges "
            "%.2f, box gutters in %d valleys + the ends, terrace + %d leaning posts on the %s side" % (
                name, n, b, PITCH_DEG, z_e, z_e + rise, (n - 1) // 2, n_p, "A" if ss > 0 else "B"))

    def cascade(name, wg, L, z_e, ext0=EAVE_OV, ext1=EAVE_OV, skip=None):
        """LAB rule: two sheds at PITCH_DEG falling to the northern long face; the southern shed STEP_H higher,
        DRIP past the spine over the northern one; glass clerestory on the spine faces north"""
        sn = north_sign(wg)
        ss = -sn
        rise = HALF_D * TANP
        a_, b_ = -ext0, L + ext1
        zn_o, zn_s = z_e - EAVE_OV * TANP, z_e + rise
        facet(wg.p(a_, sn * (HALF_D + EAVE_OV)) + (zn_o,), wg.p(b_, sn * (HALF_D + EAVE_OV)) + (zn_o,),
              wg.p(b_, 0.0) + (zn_s,), name + " north shed", more=(wg.p(a_, 0.0) + (zn_s,),))
        z0 = zn_s + STEP_H
        zd, zs_o = z0 - DRIP * TANP, z0 + (HALF_D + OV) * TANP
        facet(wg.p(a_, sn * DRIP) + (zd,), wg.p(b_, sn * DRIP) + (zd,), wg.p(b_, ss * (HALF_D + OV)) + (zs_o,),
              name + " south shed", more=(wg.p(a_, ss * (HALF_D + OV)) + (zs_o,),))
        ft = FACET_T / math.cos(math.radians(PITCH_DEG))   # v34: stands on the lower shed's top face
        wi = wall(wg.p(0.0, 0.0), wg.p(L, 0.0), 0, round(STEP_H - ft, 4), t=0.12, z=round(zn_s + ft, 4),
                  tag="%s clerestory" % name)
        W[wi]["_glass"] = True
        n_g = max(1, int(round(L / BAY)))
        t_p = ss * (HALF_D + OV - 0.3)
        n_p = posts(name, wg, [min(max(L * k / n_g, 0.3), L - 0.3) for k in range(n_g + 1)], t_p,
                    lambda s_: z0 + (HALF_D + OV - 0.3) * TANP, False, skip)
        terrace(name, wg, 0.0, L, ss, skip)
        WINGS.append({"name": name, "rule": "lab north-light cascade", "p0": C(*wg.p(0.0, 0.0)), "p1": C(*wg.p(L, 0.0)),
                      "south": C(*wg.p(L / 2.0, ss * (HALF_D + OV))), "z_eave": z_e, "z_top": zs_o})
        log("roof %s (lab north-light cascade): eave %.2f, spine %.2f / %.2f, south edge %.2f, pitch %.1f deg, "
            "clerestory %.2f m, terrace + %d posts on the %s side" % (name, z_e, zn_s, z0, zs_o, PITCH_DEG,
                                                                      STEP_H - FACET_T, n_p, "A" if ss > 0 else "B"))

    WINGS = []
    zM = 2 * FLOOR_H                      # 2-storey parts: roof on the 8.0 m wall tops
    fold_chain("grey", Wing("grey roof", (0.0, YN), (0.0, -1.0), (1.0, 0.0)), YN - YS, zM, glass_c=ATR_C)
    fold_chain("purple", pu, Lp, FLOOR_H, ext0=0.0)
    hall_s = (sHc - HALF_D - 0.5, sHc + HALF_D + 0.5)   # entrance hall on the research A side: no posts / terrace
    cascade("teaching", teach, Lt, FLOOR_H, ext0=0.0)
    if LEG:
        cascade("teaching leg", leg, Lg, FLOOR_H)
    cascade("research", res, Lf, zM, skip=hall_s)
    cascade("research low", Wing("research low", res.p(Lf, 0.0), res.u, res.n), Lr - Lf, FLOOR_H, ext0=0.0,
            skip=(hall_s[0] - Lf, hall_s[1] - Lf))
    log("roof: %d planes (%d glass), %d posts; one pitch %.1f deg; roofs sit on the walls, posts only under "
        "the terrace overhangs" % (len(RF), sum(1 for d in RF if d["_glass"]), len(CL), PITCH_DEG))

    # v34: every full-height wall (outer + inner, any floor) with a roof plane over it and no slab between goes up to
    # that plane (its highest point over the wall + 0.2 m, inside the 0.25 m plane) and is trimmed to it, so no wall
    # stops short of the roof and none stands past it; walls with no roof over them keep their storey height
    n_up, n_slab = 0, 0
    for d in W:
        if d.get("_trim") or d.get("_glass") or d["zCoordinate"] != 0.0:
            continue
        top = d["floorIndex"] * FLOOR_H + d["height"]
        if d["height"] < FLOOR_H - SLAB_T - 1e-6:
            continue                                   # low walls (stores under landings, WC cubicles) stay
        a_, b_ = d["begCoordinate"], d["endCoordinate"]
        if any(top - 0.5 < s_["level"] < top + 1.0 and _seg_poly(a_, b_, [(q["x"], q["y"]) for q in s_["polygonCoordinates"]])
               for s_ in SL):
            n_slab += 1
            continue                                   # a slab sits on it (upper floor or flat roof)
        over = [r for r in RF if _seg_poly(a_, b_, [(q["x"], q["y"]) for q in r["polygonCoordinates"]])]
        if not over:
            continue
        zt = None
        m_ = max(2, int(math.hypot(b_["x"] - a_["x"], b_["y"] - a_["y"]) / 0.5))
        for k in range(m_ + 1):
            x_, y_ = a_["x"] + (b_["x"] - a_["x"]) * k / m_, a_["y"] + (b_["y"] - a_["y"]) * k / m_
            for r in over:
                if _pin(x_, y_, [(q["x"], q["y"]) for q in r["polygonCoordinates"]]):
                    zt = max(zt if zt is not None else -1e9, under_z(r, x_, y_))
        if zt is None or zt + 0.2 <= top + 1e-3:
            continue
        d["height"] = round(zt + 0.2 - d["floorIndex"] * FLOOR_H, 3)
        d["_trim"] = True
        n_up += 1
    log("walls raised to the roof plane over them for Trim to Roof: %d (%d stop under a slab)" % (n_up, n_slab))

    # ---- v12: keep only the elements of this file's building (--part); openings follow their walls
    def _x0(d):
        if "_x" in d:
            return d["_x"]
        for k in ("begCoordinate", "polygonCoordinates", "baseLinePoints", "geometry"):
            v = d.get(k)
            if v is None:
                continue
            if k == "geometry":
                v = v["polygonCoordinates"]
            return (v if isinstance(v, dict) else v[0])["x"]
        return 0.0
    keep = lambda d: PART == "all" or (_x0(d) < X_SPLIT) == (PART == "public")
    wmap, W2 = {}, []
    for i, d in enumerate(W):
        if keep(d):
            wmap[i] = len(W2)
            W2.append(d)
    wall_ops[:] = [(wmap[o[0]],) + tuple(o[1:]) for o in wall_ops if o[0] in wmap]
    W[:] = W2
    zz = [(z_, l_) for z_, l_ in zip(Z, ZL) if keep(z_)]
    Z[:] = [a for a, b in zz]
    ZL[:] = [b for a, b in zz]
    area_rows[:] = [r_ for r_ in area_rows if r_.split()[0] in set(z_.get("numberStr") or "-" for z_ in Z)
                    or r_.split()[0] == "-"]
    for L_ in (SL, ST, RF, BM, CL):
        L_[:] = [d for d in L_ if keep(d)]
    # v14: the lab stands LAB_DZ lower (walls: z over the home story; slabs, roofs, stairs, beams: absolute)
    n_dz = 0
    for L_, k_ in ((W, "zCoordinate"), (SL, "level"), (RF, "level"), (ST, "zCoordinate"), (BM, "zCoordinate")):
        for d in L_:
            if _x0(d) >= X_SPLIT:
                d[k_] = round(d[k_] + LAB_DZ, 4)
                n_dz += 1
    for d in CL:   # v31: terrace posts (z inside "coordinates")
        if _x0(d) >= X_SPLIT:
            d["coordinates"]["z"] = round(d["coordinates"]["z"] + LAB_DZ, 4)
            n_dz += 1
    log("v14 lab elements lowered by %.3f m: %d" % (LAB_DZ, n_dz))
    log("%s part %s: %d walls, %d openings, %d zones, %d slabs, %d stair flights, %d roof facets, %d beams" % (
        VERSION, PART, len(W), len(wall_ops), len(Z), len(SL), len(ST), len(RF), len(BM)))

    # ---- v32: board data (file coordinates; elements with x >= X_SPLIT stand LAB_DZ lower)
    try:
        os.makedirs(os.path.dirname(BOARD_JSON), exist_ok=True)
        with open(BOARD_JSON, "w", encoding="utf-8") as f:
            json.dump({"version": VERSION, "x_split": X_SPLIT, "dz_x_split": LAB_DZ, "floor_h": FLOOR_H,
                       "half_d": HALF_D, "ov": OV, "wings": WINGS,
                       "zones": [{"name": z_["name"], "fi": z_["floorIndex"],
                                  "poly": z_["geometry"]["polygonCoordinates"]} for z_ in Z]}, f, indent=1)
        log("board data: %s (%d wings, %d zones)" % (BOARD_JSON, len(WINGS), len(Z)))
    except Exception as ex:
        log("FLAG board data not written: %s" % ex)
    # ---- send
    plain = lambda L: [dict((k, v) for k, v in d.items() if not k.startswith("_")) for d in L]
    try:
        ac.t("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 0})
    except Exception as ex:
        log("ChangeWindow: %s (going on)" % ex)
    # v7 (Aras 12:43-12:44 UTC): outer walls = Composite EXT_COMP, reference line on the CORE OUTSIDE face on the
    # outline (cores meet at every corner, partitions end on that line); inner walls Basic, centre line.
    # Body (core) lies LEFT of beg->end (laptop test 7 Dec): the interior side is found from the footprints, in
    # priority main > long > small > buffer (walls between two parts face the higher one); a wall is turned round
    # when needed and its openings re-measured from the new start.
    comp = None
    try:
        comp = make_ext_comp(ac)
        log("outer wall composite made (ASSUMED, common Turkish practice): %s, %.2f m" % (
            EXT_COMP, sum(d_ for _t, _m, d_ in EXT_SKINS)))
    except Exception as ex:
        log("FLAG outer wall composite not made (%s)" % ex)
    if comp is None:
        comp = {"guid": EXT_COMP_GUID}
        log("FLAG composite %s missing: template guid %s used (room depths then off by 4 cm)" % (EXT_COMP, EXT_COMP_GUID))
    prio = [[mir(*q) for q in pg] for pg in (pubR, purR, resR, teaR, hallR, legR)]   # v26: global (mirrored) frame
    def rank(x, y):
        for i, pg in enumerate(prio):
            if _pin(x, y, pg):
                return i
        return 99
    n_ext = n_rev = 0
    for wi, d in enumerate(W):
        if abs(d["thickness"] - WALL_EXT) > 1e-6 or d["height"] < 2.0:
            continue
        ax, ay = d["begCoordinate"]["x"], d["begCoordinate"]["y"]
        bx, by = d["endCoordinate"]["x"], d["endCoordinate"]["y"]
        L = math.hypot(bx - ax, by - ay)
        mx, my = (ax + bx) / 2.0, (ay + by) / 2.0
        nx, ny = -(by - ay) / L, (bx - ax) / L              # left normal
        if rank(mx + 0.5 * nx, my + 0.5 * ny) > rank(mx - 0.5 * nx, my - 0.5 * ny):
            d["begCoordinate"], d["endCoordinate"] = d["endCoordinate"], d["begCoordinate"]
            for k_, o_ in enumerate(wall_ops):
                if o_[0] == wi:
                    wall_ops[k_] = (o_[0], o_[1], L - o_[2]) + tuple(o_[3:])
            n_rev += 1
        d["structureType"] = "Composite"
        d["compositeId"] = comp
        d["referenceLineLocation"] = "CoreOutside"
        d.pop("thickness", None)
        n_ext += 1
    log("outer walls: %d composite (%s, core outside on the outline), %d turned round; inner walls Basic" % (
        n_ext, EXT_COMP, n_rev))
    glass = wood = None
    try:
        for at in ac.t("GetAttributesByType", {"attributeType": "BuildingMaterial"}).get("attributes") or []:
            nm_ = (at.get("name") or "").lower()
            aid = at.get("attributeId") or {"guid": at.get("guid")}
            if glass is None and "glass" in nm_:
                glass = aid
                log("glass parts: building material %s" % at.get("name"))
            if wood is None and ("timber" in nm_ or "wood" in nm_):
                wood = aid
                log("timber beams: building material %s" % at.get("name"))
    except Exception as ex:
        log("materials not read (%s): defaults" % ex)
    w_ = plain(W)
    n_gw = 0
    for d, e in zip(W, w_):
        if d.get("_glass") and glass:
            e["buildingMaterialId"] = glass
            n_gw += 1
    wg_ = ac.create("CreateWalls", "wallsData", w_, "walls")
    log("v31 glass walls (public steps, lab clerestories): %d of %d" % (n_gw, sum(1 for d in W if d.get("_glass")))
        + ("" if n_gw or not any(d.get("_glass") for d in W) else "  FLAG no glass material"))
    sl_ = plain(SL)
    for d, e in zip(SL, sl_):
        if d.get("_glass") and glass:
            e["buildingMaterialId"] = glass
    sg_ = ac.create("CreateSlabs", "slabsData", sl_, "slabs")
    # v9 (Aras 13:05 UTC "remove their infills on the plans so we can read the plans"): slab cover fill off
    try:
        fl = ac.t("GetAttributesByType", {"attributeType": "Fill"}).get("attributes") or []
        fid = fl[0].get("attributeId") or {"guid": fl[0].get("guid")}
        ff = {"use": False, "foregroundPen": 1, "backgroundPen": 0, "fillId": fid, "use3DHatching": False,
              "orientation": {"type": "Global", "origin": {"x": 0.0, "y": 0.0}, "matrix00": 1.0, "matrix10": 0.0,
                              "matrix01": 0.0, "matrix11": 1.0, "innerRadius": 0.0}}
        ac.t("ModifySlabs", {"slabsWithDetails": [{"elementId": {"guid": g}, "floorFill": ff} for g in sg_ if g]})
        log("slab cover fills off on the plan: %d slabs" % sum(1 for g in sg_ if g))
    except Exception as ex:
        log("FLAG slab cover fills not switched off: %s" % ex)
    # v9 (dee15258 run: "F1 slab main" + "F1 slab long" refused, so their stair links were missing too; 1c4b3e32 run:
    # dropping one hole at a time did not save "F1 slab main"): rebuild a refused slab hole by hole - start from the
    # bare outline, add each hole in turn, keep it only when Archicad still takes the slab; dropped holes are named
    def _one(e):
        try:
            r = ac.t("CreateSlabs", {"slabsData": [e]})
            el = (r.get("elements") or r.get("elementIds") or [{}])[0] or {}
            return (el.get("elementId") or {}).get("guid") or el.get("guid")
        except Exception:
            return None

    def _drop(g):
        try:
            ac.t("DeleteElements", {"elements": [{"elementId": {"guid": g}}]})
        except Exception as ex:
            log("FLAG trial slab not deleted: %s" % ex)
    for i, g in enumerate(sg_):
        hl = sl_[i].get("holes") or []
        if g or not hl:
            continue
        e = dict(sl_[i])
        e.pop("holes", None)
        best, kept = _one(e), []
        if not best:
            log("FLAG slab %s refused even without holes: its outline is the problem" % SL[i]["_tag"])
            continue
        for j, h in enumerate(hl):
            e = dict(sl_[i])
            e["holes"] = kept + [h]
            g2 = _one(e)
            if g2:
                _drop(best)
                best = g2
                kept.append(h)
            else:
                bb = h["polygonOutline"]
                log("FLAG slab %s: hole %d of %d left out (x %.2f..%.2f, y %.2f..%.2f): Archicad refused it" % (
                    SL[i]["_tag"], j + 1, len(hl), min(p["x"] for p in bb), max(p["x"] for p in bb),
                    min(p["y"] for p in bb), max(p["y"] for p in bb)))
        sg_[i] = best
        log("slab %s made with %d of %d holes" % (SL[i]["_tag"], len(kept), len(hl)))
    for i, g in enumerate(sg_):
        if not g:
            log("FLAG slab not made: %s" % SL[i]["_tag"])
    doors = [{"ownerWallId": {"guid": wg_[wi]}, "centerOffset": round(off, 3), "width": round(w, 3),
              "height": h, "sillHeight": sill} for (wi, k, off, w, h, sill) in wall_ops if k == "door" and wg_[wi]]
    wins = [{"ownerWallId": {"guid": wg_[wi]}, "centerOffset": round(off, 3), "width": round(w, 3),
             "height": h, "sillHeight": sill} for (wi, k, off, w, h, sill) in wall_ops if k == "window" and wg_[wi]]
    # v9 (Aras 13:01 UTC "make the doors that are bigger than the 100cm use double doors"): Tapir CreateDoors takes
    # only a favorite, so doors wider than 1.00 m use the first Door favorite whose name says double
    dbl = None
    try:
        fv = ac.t("GetFavoritesByType", {"elementType": "Door"})
        names = fv.get("favorites") or fv.get("favoriteNames") or (fv if isinstance(fv, list) else [])
        names = [n if isinstance(n, str) else (n.get("name") or "") for n in names]
        dbl = next((n for n in names if "double" in n.lower() or "2-wing" in n.lower() or "2 wing" in n.lower()), None)
        log("door favorites: %s" % ", ".join(names[:30]))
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
    rf_ = []
    for d in RF:
        e = dict((k, v) for k, v in d.items() if not k.startswith("_"))
        if d["_glass"] and glass:
            e["buildingMaterialId"] = glass
        rf_.append(e)
    rg_ = ac.create("CreateRoofs", "roofsData", rf_, "roof facets")
    # v9: trim the raised first-floor inner walls to EVERY facet over them (v8 one call paired each wall with one
    # facet only): one TrimElements call per facet, trimming element = that facet, elements = the walls under it
    tw = [(g, d) for g, d in zip(wg_, W) if g and d.get("_trim")]
    need = {}
    for rg, d in zip(rg_, RF):
        if not rg:
            continue
        poly = [(q["x"], q["y"]) for q in d["polygonCoordinates"]]
        under = [g for g, w in tw if _seg_poly(w["begCoordinate"], w["endCoordinate"], poly)]
        if not under:
            continue
        for g in under:
            need.setdefault(g, []).append(rg)
        try:
            ac.t("TrimElements", {"elements": [{"elementId": {"guid": g}} for g in under],
                                  "trimmingElement": {"guid": rg}, "trimType": "KeepInside"})
        except Exception as ex:
            log("FLAG trim by facet %s refused: %s" % (d["_tag"], ex))
    log("trim to roof: %d first-floor walls, %d wall-facet pairs" % (len(need), sum(len(v) for v in need.values())))
    # read back: walls trimmed by fewer facets than lie over them get SubtractionUpwards links to the missing ones
    short = []
    try:
        r = ac.t("GetElementTrims", {"elements": [{"elementId": {"guid": g}} for g in need]})
        res = r.get("elementTrims") or r.get("elements") or r.get("results") or []
        for g, it in zip(need, res):
            got = set()
            for e in (it.get("trimmedBy") or []) if isinstance(it, dict) else []:
                got.add(((e.get("elementId") or e).get("guid") or "").upper())
            miss = [f for f in need[g] if f.upper() not in got]
            if miss:
                short.append((g, miss))
        log("trim read-back: %d of %d walls trimmed by all facets over them" % (len(need) - len(short), len(need)))
    except Exception as ex:
        log("FLAG trim read-back failed: %s" % ex)
    if short:
        links = [{"targetId": {"guid": g}, "operatorId": {"guid": f}, "operation": "SubtractionUpwards"}
                 for g, miss in short for f in miss]
        try:
            ac.t("CreateSolidElementLinks", {"solidLinks": links})
            log("FLAG %d walls not fully trimmed: %d SubtractionUpwards links added instead" % (len(short), len(links)))
        except Exception as ex:
            log("FLAG %d walls not fully trimmed and links refused: %s" % (len(short), ex))
    # v31: glass steps keep only their part above the lower bay roof (Subtraction with downward extrusion)
    tagg = dict((d["_tag"], g) for g, d in zip(rg_, RF) if g)
    dl = [{"targetId": {"guid": g}, "operatorId": {"guid": tagg[t_]}, "operation": "SubtractionDownwards"}
          for g, d in zip(wg_, W) if g and d.get("_sub_down") for t_ in d["_sub_down"] if t_ in tagg]
    if dl:
        try:
            ac.t("CreateSolidElementLinks", {"solidLinks": dl})
            log("glass steps cut below the lower roofs: %d SubtractionDownwards links" % len(dl))
        except Exception as ex:
            log("FLAG glass steps not cut below the lower roofs (%d links refused): %s" % (len(dl), ex))
    # v8 (Aras 12:49 UTC "use vertical angle for roof edges"): Tapir has no roof edge-trim setting, so the script
    # leaves every roof facet SELECTED: Roof Selection Settings (Ctrl+T) -> Vertical edge button, OK = all at once
    try:
        ac.t("ChangeSelectionOfElements", {"addElementsToSelection": [{"elementId": {"guid": g}} for g in rg_ if g]})
        log("roof facets left selected for the vertical edge setting: %d" % sum(1 for g in rg_ if g))
    except Exception as ex:
        log("FLAG roof facets not selected: %s" % ex)
    for i, g in enumerate(rg_):
        if not g:
            log("FLAG roof facet not made: %s" % RF[i]["_tag"])
    ac.create("CreateColumns", "columnsData", plain(CL), "terrace posts")
    bm_ = plain(BM)
    if wood:
        for e in bm_:
            e["buildingMaterialId"] = wood
    ac.create("CreateBeams", "beamsData", bm_, "timber beams on the glass ribbons")
    stg = ac.create("CreateStairs", "stairsData", plain(ST), "stair flights")
    for i, g in enumerate(stg):
        if not g:
            log("FLAG stair flight not made: %s" % ST[i]["_tag"])
    try:
        have = zone_categories(ac)
        n_c = 0
        for z_ in Z:
            for n, h, members in ZCAT:
                if z_["name"] in members and n in have:
                    z_["categoryAttributeId"] = have[n]
                    n_c += 1
                    break
        log("zone categories: %d groups, %d of %d zones coloured by group (%s)" % (
            sum(1 for n, _h, _m in ZCAT if n in have), n_c, len(Z),
            ", ".join(sorted(set(z_["name"] for z_ in Z if "categoryAttributeId" not in z_)))[:300] or "all"))
    except Exception as ex:
        log("FLAG zone categories not made: %s" % ex)
    zg_ = ac.create("CreateZones", "zonesData", Z, "zones")
    # v7 (Aras 12:45 UTC "use zone labels with default values"): one Label per zone with the Label tool defaults,
    # tied to its zone, placed at the zone's middle
    # v9 (Aras 12:57 + 13:10 UTC "use zone labels ... as a box"): the template hides zone stamps in every Model View
    # Option and labels zones with its favorite "Zone Label - Framed" (laptop read 7 Dec): one such label per zone,
    # tied to the zone, at its middle, no pointer; Symbol class first, refused -> favorite as is
    ZFAV = "Zone Label - Framed"
    LB = [{"favoriteName": ZFAV, "parentElementId": {"guid": g}, "begCoordinate": C(x_, y_), "endCoordinate": C(x_, y_),
           "floorInd": fi_, "labelClass": "Symbol", "leaderLine": {"hasLeaderLine": False}}
          for g, (x_, y_, txt, fi_) in zip(zg_, ZL) if g]
    lb_ = ac.create("CreateLabels", "labelsData", LB, "zone labels (%s)" % ZFAV)
    if LB and not any(lb_):
        for e in LB:
            e.pop("labelClass", None)
        lb_ = ac.create("CreateLabels", "labelsData", LB, "zone labels (%s, favorite class)" % ZFAV)
    log("zone labels: %d of %d made from favorite %s" % (sum(1 for g in lb_ if g), len(LB), ZFAV))
    # v6: solid element operations: every stair flight cuts the first floor slabs it reaches
    f1 = [g for g, d in zip(sg_, SL) if g and d["_tag"] in ("F1 slab public", "F1 slab purple", "F1 slab research")]
    links = [{"targetId": {"guid": t_}, "operatorId": {"guid": o_}, "operation": "Subtraction"}
             for o_ in stg if o_ for t_ in f1]
    if links:
        try:
            rr = ac.t("CreateSolidElementLinks", {"solidLinks": links})
            res_ = rr.get("executionResults") or []
            ok_ = sum(1 for e in res_ if isinstance(e, dict) and e.get("success"))
            log("solid element operations: %d of %d stair -> first floor slab links made" % (ok_, len(links))
                + ("" if ok_ == len(links) else "  FLAG"))
        except Exception as ex:
            log("FLAG solid element operations refused: %s" % ex)
    log("")
    log("AREA CHECK (zone m2 inside the walls vs program FINAL v5):")
    for r_ in area_rows:
        log(r_)
    a11 = sum(float(r_.split("drawn")[1].split()[0]) for r_ in area_rows if r_.split()[0] == "1.1")
    a21 = sum(float(r_.split("drawn")[1].split()[0]) for r_ in area_rows if r_.startswith("2.1"))
    log("2.1 exhibition (temporary + permanent + gallery) %.0f m2 vs program 550 (%+.0f %%)" % (a21, 100.0 * (a21 - 550) / 550))
    log("1.1 entrance (atrium) %.0f m2 vs program 330 (%+.0f %%)" % (a11, 100.0 * (a11 - 330) / 330))
    n_flag = sum(1 for r_ in area_rows if "FLAG" in r_)
    log("area check: %d rooms over +-10 %%" % n_flag)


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


def _inside(hole, outline):
    """every hole corner inside the outline (ray cast)"""
    def pin(x, y, pts):
        c = False
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
                c = not c
        return c
    return all(pin(x, y, outline) for x, y in hole)


def newest_n6():
    """v30: the newest N6 pln of this part in OUT_DIR (highest version number), or None"""
    import re
    stem = "Bergama_N6_building_v" if PART == "all" else "Bergama_N6_%s_v" % PART
    best = None
    for fn in os.listdir(OUT_DIR):
        m = re.fullmatch(re.escape(stem) + r"(\d+)\.pln", fn, flags=re.I)
        if m and (best is None or int(m.group(1)) > best[0]):
            best = (int(m.group(1)), os.path.join(OUT_DIR, fn))
    return best[1] if best else None


def main():
    base = None
    if "--base" in sys.argv:
        base = sys.argv[sys.argv.index("--base") + 1]
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(LOG_DIR, exist_ok=True)
    t0 = time.time()
    log("Bergama N6 building %s %s  %s" % (VERSION, PART, time.strftime("%Y-%m-%d %H:%M:%S")))
    ac = AC()
    log("Archicad at %s" % ac.url)
    if not os.path.exists(TARGET):
        cur = newest_n6()
        if cur:
            # v30 (Aras 9 Dec 06:17 UTC "rename and update the most current file")
            try:
                os.rename(cur, TARGET)
            except OSError as e:
                raise RuntimeError("STOP: cannot rename %s -> %s (open in Archicad? close it first): %s; nothing "
                                   "changed" % (cur, TARGET, e))
            for ext in (".bpn",):
                b0, b1 = cur[:-4] + ext, TARGET[:-4] + ext
                if os.path.exists(b0) and not os.path.exists(b1):
                    os.rename(b0, b1)
            log("renamed the current file %s -> %s (no new file)" % (os.path.basename(cur), os.path.basename(TARGET)))
    if not os.path.exists(TARGET):
        if not base and os.path.exists(PREV):
            base = PREV
        if not base or not os.path.exists(base):
            raise RuntimeError("target %s does not exist yet: give --base <a .pln to copy>" % TARGET)
        shutil.copy2(base, TARGET)
        log("new file: copied %s -> %s" % (base, TARGET))
    if "--no-open" in sys.argv:
        log("--no-open: drawing into the project Archicad has open now (start Archicad with %s)" % TARGET)
        # guard: never clear a project that is not the N6 target (the hub file is open in another Archicad)
        pi = ac.t("GetProjectInfo")
        pp = (pi.get("projectPath") or pi.get("projectLocation") or pi.get("projectName") or "")
        if os.path.basename(TARGET).lower().replace(".pln", "") not in os.path.basename(pp).lower():
            raise RuntimeError("STOP: the open project is %r, not %s; nothing changed" % (pp, TARGET))
    else:
        ac.t("OpenProject", {"projectFilePath": TARGET})
        log("opened %s" % TARGET)
    els = ac.t("GetAllElements").get("elements") or []
    if els:
        r = ac.t("DeleteElements", {"elements": els})
        log("cleared: %d elements deleted (the file is drawn from scratch every run)" % len(els))
    ac.t("SetStories", {"stories": [
        {"name": "Ground floor", "level": 0.0, "dispOnSections": True},
        {"name": "First floor", "level": FLOOR_H, "dispOnSections": True},
        {"name": "Roof", "level": 2 * FLOOR_H, "dispOnSections": True}]})
    st = sorted(ac.t("GetStories").get("stories") or [], key=lambda s: s.get("index", 0))
    log("stories: " + ", ".join("%s %.2f" % (s.get("name"), s.get("level", 0.0)) for s in st))
    if len(st) != 3:
        log("FLAG stories: %d instead of 3" % len(st))
    build(ac)
    invert_pens(ac)
    ac.t("SaveProject")
    log("saved %s" % TARGET)
    log("done in %.0f s" % (time.time() - t0))
    with open(os.path.join(LOG_DIR, "n6_building_%s_%s_%s.txt" % (VERSION, PART, time.strftime("%Y-%m-%d_%H%M"))), "w",
              encoding="utf-8") as f:
        f.write("\n".join(LOG))


if __name__ == "__main__":
    main()
