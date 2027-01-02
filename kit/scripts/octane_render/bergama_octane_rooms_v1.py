# -*- coding: utf-8 -*-
"""Bergama: rooms of Begum's building and of the hub with the render library, in Octane.  v1, 29 Dec 2026 (first pictures for Aras's feedback)
Run     blender.exe --background --python bergama_octane_rooms_v1.py -- begum_rest|begum_lounge|begum_cafe|hub_hall_lib|hub_read|hub_cafe|hub_lounge|begum_carpet|cafe_evening_n6|hub_read_evening|begum_dining build|test|480|720        test = 1600 px wide, 480 and 720 = that many px high
Then    python bergama_house_tone_v1.py <view> <mode>
Words   after the mode: 1of2, then 2of2 = one upright strip of the picture, only its own models loaded; then python bergama_join_halves_v1.py <view> <mode> and the tone step with mode "joined"
        plain = without the added people, plants and glasses;  ooc = surface pictures may lie in normal memory
Needs   bergama_octane_house_v2.py and bergama_octane_outdoor_v1.py beside it (all functions and the light come from there), cached/bergama_ue5/ifc/<model>.glb + .rooms.json, cached/render_outdoor/outdoor_begum_hall and outdoor_hub_hall (.npz + .json), the library kit
Works when output/bergama_octane/house/<view>_<mode>.txt has no FLAG line.
Walls, furniture and surroundings stand where the Archicad files have them.  Choices of this script, not in Archicad: people, table things, books, hanging lamps in the evening picture.
Sun: real position of 25 October about 16:15 as in N6, turned into the frame of each building."""
import os, sys
_D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _D)
_B = (sys.argv[sys.argv.index("--") + 1:] + ["begum_rest", "test"])[:2] if "--" in sys.argv else ["begum_rest", "test"]
import re
WORDS = sys.argv[sys.argv.index("--") + 3:] if "--" in sys.argv else []
HALF = next((q for q in WORDS if re.fullmatch(r"\d+of\d+", q)), "")      # names as in bergama_octane_outdoor_v1.py, whose functions use them
STRIP = tuple(int(q) for q in HALF.split("of")) if HALF else (1, 1)
WORD = {q: "" for q in WORDS if q != HALF}
_O, sys.argv = sys.argv, sys.argv[:1] + ["--", "n6_cafe_lib", _B[1]]
_T2 = open(os.path.join(_D, "bergama_octane_house_v2.py"), encoding="utf-8").read()
exec(compile(_T2[:_T2.index("\ntry:\n    main()")], "bergama_octane_house_v2.py", "exec"), globals())
sys.argv = _O

BASE = dict(NEW["n6_cafe_lib"], offset=(0, 0), sit=[], walk=[], lamps=[], pots=[], study=False)
HUB = dict(BASE, model="hub_v08", pack="hub_hall", sun=(183.0, 20.0))
BEG = dict(BASE, model="community_v17", pack="begum_hall", sun=(194.5, 20.0))
# cam: x, y, z of the eye, x, y looked at, in metres of the building;  sit: chair place, person;  walk: x, y, direction, person
ROOMS = {
    "begum_rest": dict(BEG, hall="03", cam=(6.80, 9.60, 1.75, 30.0, 9.0), shift=.0519, sun=None, sky=("qwantani_dusk_2_puresky_4k.hdr", 0.0), seen=("scythian_tombs_puresky", (0.58, 0.82, 1.30), 22.0), lamps_on=True,
                       sit=[(11.26, 7.63, "job_caf_front_w"), (10.06, 8.83, "job_caf_front_m"), (13.59, 11.43, "job_caf_mid_w"), (14.79, 10.23, "job_caf_mid_m"), (17.18, 8.83, "job_caf_out_w"), (18.38, 7.63, "job_caf_out_m"), (20.67, 8.29), (21.88, 7.09)],
                       walk=[(12.0, 9.5, 223.0, "job_caf_tray"), (17.2, 9.6, 180.0, "hg_m04")],
                       lamps=[(9.38, 10.83), (10.66, 8.23), (14.14, 8.23), (14.19, 10.83), (17.78, 8.23), (17.62, 10.83), (21.27, 7.69), (21.27, 10.77), (9.15, 5.78), (14.73, 5.51), (17.89, 5.66)]),
    "begum_lounge": dict(BEG, hall="20", cam=(68.60, 20.60, 1.60, 87.0, 17.0), shift=.05, walk=[(75.2, 19.7, 20.0, "job_talk_1"), (76.3, 20.1, 200.0, "job_talk_2"), (75.6, 20.7, 290.0, "job_talk_3"), (81.0, 20.2, 180.0, "hg_m04")]),
    "begum_cafe": dict(BEG, hall="26", cam=(-1.90, 21.40, 4.65, 3.0, 5.0), shift=.05, sit="auto", walk=[(2.4, 15.9, 100.0, "job_caf_tray")]),
    "hub_hall_lib": dict(HUB, hall="E09", cam=(65.90, 18.30, 1.55, 78.5, 8.0), shift=-.03,
                         sit=[(71.02, 12.13, "job_caf_mid_w"), (69.47, 12.13, "job_caf_mid_m"), (73.43, 12.90, "job_caf_out_w"), (73.43, 11.36, "job_caf_out_m"), (76.61, 9.72), (76.61, 8.17), (70.24, 9.72), (70.24, 8.17)],
                         walk=[(71.6, 15.0, 215.0, "job_caf_guest"), (76.2, 16.4, 180.0, "hg_w01")]),
    "hub_read": dict(HUB, hall="W01", cam=(20.20, 20.30, 1.55, 6.0, 25.2), shift=0.0, study=True, sit=[(17.32, 22.02, "job_researcher_sit"), (14.25, 22.25, "hg_w19"), (13.35, 20.95, "hg_m18"), (11.45, 22.25, "hg_w20"), (10.55, 20.95, "hg_m19"), (7.75, 22.25, "job_caf_out_m")], walk=[(12.4, 24.2, 90.0, "hg_w01")]),
    "hub_cafe": dict(HUB, hall="E03", cam=(57.40, 19.20, 1.55, 51.0, 5.0), shift=0.0,
                     sit=[(55.20, 16.66, "job_caf_front_w"), (56.90, 16.66, "job_caf_front_m"), (52.16, 15.60, "job_caf_mid_w"), (52.16, 13.90, "job_caf_mid_m"), (55.20, 8.48), (56.90, 8.48)],
                     walk=[(54.0, 15.4, 45.0, "job_caf_tray"), (54.2, 10.4, 80.0, "job_caf_guest")]),
    "hub_lounge": dict(HUB, hall="E22", cam=(41.20, 17.60, 5.05, 46.8, 8.0), shift=0.0, study=True, walk=[(43.5, 13.8, 20.0, "job_talk_1"), (44.6, 14.2, 200.0, "job_talk_2"), (43.9, 14.8, 290.0, "job_talk_3"), (48.9, 9.5, 90.0, "hg_m04")]),
    "begum_carpet": dict(BEG, hall="40", cam=(58.50, 9.30, 4.60, 73.0, 6.2), shift=.03, walk=[(61.6, 7.7, 20.0, "job_talk_1"), (62.7, 8.1, 200.0, "job_talk_2"), (62.0, 8.7, 290.0, "job_talk_3"), (66.0, 6.7, 180.0, "hg_w01")])}
# Begum's saved view 3 in her Archicad file, the dining hall: exactly that camera (model metres minus 54, plus 77).  One idea: people eat together here.  Lunch, 25 October about 13:30 (calculated, turned into the frame of the building)
ROOMS["begum_dining"] = dict(BEG, hall="03", cam=(20.8194, 3.8649, 1.8260, 16.6605, 6.5525), tz=1.8448, lens=34.58, shift=0.0, px=(1400, 886), sun=(152.6, 37.0), fit=True, fill=0, soft_fill=True, up=3.0,
    through=(17.3, 21.2, 3.4, 4.3),                         # the camera stands inside the south wall: this piece is not seen by the camera, but still gives shade
    food=("cgx_29_26", "cgx_29_23", "cgx_29_27", "cgx_29_22"), plate=.24, glasses=True, bread=True,
    sit=[(17.29, 6.26, "job_caf_front_w"), (18.49, 6.26, "job_caf_front_m"), (17.29, 5.06, "hg_m19"),
         (17.18, 8.83, "job_caf_mid_w"), (18.38, 7.63, "job_caf_mid_m"), (14.13, 4.91, "job_caf_out_m"), (14.13, 6.12, "job_caf_out_w"),
         (10.06, 7.63, "hg_m09"), (11.26, 8.83, "hg_w20"), (7.02, 8.83, "hg_w09"), (8.22, 7.63, "hg_m18"), (5.91, 11.43, "hg_w10"), (7.11, 10.23, "hg_m08")],      # six groups, free tables between them
    walk=[(16.05, 9.55, 320.0, "job_caf_tray"), (12.4, 9.5, 200.0, "hg_w01")],
    upper=[(7.6, 13.0, 20.0, "job_talk_1"), (8.7, 13.4, 200.0, "job_talk_2")],
    plants=[("cgx_60_12", 15.95, 11.65, 0.0, 30), ("cgx_60_14", 7.95, 11.70, 0.0, 100), ("cgx_60_12", 4.45, 11.55, 0.0, 200), ("cgx_60_14", 3.55, 9.0, 0.0, 10), ("cgx_60_14", 9.6, 12.7, 3.0, 60)],
    hangings=[(15.0, 1.3, "gsg_ArchitecturalCarpet_Deep_Earth_Orange"), (9.0, 1.3, "gsg_ArchitecturalCarpet_Linear_Patch_Green"), (6.4, 1.3, "gsg_ArchitecturalCarpet_Geometric_Patch_Beige")])      # woven pieces on the long wall, as from the building's own carpet workshop: an addition, not in Archicad
ROOMS["begum_dining"]["plates"] = tuple(q[2] for q in ROOMS["begum_dining"]["sit"])
# Nil's hub, version 13: the inside views Aras picked on 31 Dec ("62 63 65 66 67"); cameras of hub_v13_render_views_r5_inside_2026-12-31/cameras.json minus (24, -2), lens = 18 / tan(half the angle)
H13 = dict(HUB, model="hub_v13", px=(3840, 2160))
ROOMS.update({
    "hub13_terrace": dict(H13, pack="hub_hall_river", hall="E22", cam=(39.2, 16.5, 5.1, 42.0, -2.0), lens=15.10, shift=-.06, things=[("hg_w20", 41.41, 11.97, 3.5, -156), ("hg_m19", 42.40, 10.00, 3.5, 24), ("hg_w19", 41.58, 9.63, 3.5, 24), ("hg_w16", 40.14, 9.77, 3.5, 114), ("hg_m15", 40.46, 9.07, 3.5, 114)]),      # three at the bench table, two at the railing who look over the park
    "hub13_yoga": dict(H13, hall="E21", dress={"job_yoga_3|sweater_1_female": "gsg_CottonFabric_Navy_Blue_Jersey_Knit_Cotton_Fabric"}, cam=(58.0, 12.5, 5.5, 58.0, 5.0), lens=13.08, shift=-.09, things=[("job_yoga_1|hg_w12", 56.90, 7.91, 3.5, -90), ("job_yoga_2|hg_m12", 59.61, 7.91, 3.5, 180), ("job_yoga_3", 54.19, 7.91, 3.5, 180)]),      # a small class, each in the middle of a mat with a free mat between, towards the angled windows; hg_ only until job_yoga_ is in the kit
    "hub13_cafe": dict(H13, hall="E03", cam=(55.3, 13.5, 1.7, 54.3, 5.0), lens=13.56, shift=-.08, sit=[(55.20, 8.48, "job_caf_mid_w"), (56.90, 8.48, "job_caf_mid_m"), (49.66, 8.32, "job_caf_out_m"), (48.49, 8.60, "job_caf_out_w"), (56.05, 7.63, "hg_w20")],
                       walk=[(54.0, 10.3, 300.0, "job_caf_tray"), (52.4, 9.2, 200.0, "job_caf_guest")]),
    "hub13_tables": dict(H13, hall="W01", cam=(6.2, 25.6, 1.6, 20.0, 18.0), lens=15.10, shift=-.06, study=True, sit=[(8.65, 20.95, "hg_w19"), (7.75, 20.95, "hg_m18"), (10.55, 22.25, "hg_m19"), (11.45, 20.95, "hg_w20"), (16.12, 22.02, "job_researcher_sit")], walk=[(12.4, 24.2, 90.0, "hg_w01")]),
    "hub13_computers": dict(H13, hall="W01", cam=(20.0, 25.7, 1.6, 7.0, 19.5), lens=15.65, shift=-.06, study=True, sit=[(18.52, 22.02, "hg_m18"), (16.12, 22.02, "hg_w19"), (16.08, 23.98, "hg_w20"), (11.45, 22.25, "hg_m19")], walk=[(12.4, 24.2, 90.0, "hg_w01")])})
DUSK = {k: ROOMS["begum_rest"][k] for k in ("sun", "sky", "seen", "lamps_on")}      # the evening of begum_rest in two rooms that are also shown by day
# N6, version 30 (furniture approved by Aras on 1 Jan; metres of the .glb = own metres of N6 minus 7, plus 30).  Cameras in the manner of Begum's dining hall (Aras 1 Jan: "look at begums camera angles and try to understand how you should position that camera"):
# 1.83 m over the floor, level, 34.58 mm, format of her picture, standing in a corner of the room and looking along its long side
N30 = dict(NEW["n6_cafe_lib"], model="N6_v30", offset=(0, 0), lens=34.58, shift=0.0, px=(3840, 2430), pack="n6_v30", sit=[], walk=[], lamps=[], pots=[], study=False, desk=4.25)
ROOMS["n6_cafe_lib"] = dict(N30, hall="1.4", shelf_books=.65, cam=(17.90, 30.45, 5.33, 12.56, 41.90),
    sit=[(15.70, 34.60, "job_caf_front_w"), (15.70, 33.70, "job_caf_front_m"), (14.33, 40.50, "job_caf_mid_m"), (14.33, 41.40, "job_caf_mid_w"), (2.198, 45.40, "job_caf_out_w"), (0.402, 45.40, "job_caf_out_m"), (9.77, 43.35, "hg_w20"), (9.77, 44.15, "hg_m19")],
    walk=[(15.85, 39.40, 148.0, "job_caf_tray"), (16.85, 43.20, 0.0, "job_talk_6")],      # the waitress brings the tray to the long table; a guest orders at the counter
    things=[("job_cafe_counter", 18.62, 43.36, 3.5, 90), ("cgx_61_01", 17.80, 45.80, 4.45, 90), ("cgx_70_21", 17.80, 44.30, 4.45, 90), ("cgx_71_12", 17.72, 42.35, 4.70, 20), ("cgx_58_20", 17.72, 41.95, 4.70, 70), ("cgx_56_39", 17.72, 41.55, 4.70, 100)],
    lamps=[(16.00, 34.15), (11.0, 34.15), (12.2, 34.15), (13.4, 34.15), (14.03, 40.95), (15.23, 40.95), (15.23, 43.85), (12.25, 43.85), (9.77, 41.50), (9.77, 43.75), (9.77, 46.00)],
    pots=[("cgx_60_12", 11.60, 47.15, 20), ("cgx_60_14", 16.10, 47.15, 200), ("cgx_60_12", 9.75, 36.60, 110)])
ROOMS["cafe_evening_n6"] = dict(ROOMS["n6_cafe_lib"], **DUSK)
ROOMS["n6_library_lib"] = dict(N30, hall="4.5", cam=(21.20, 39.35, 5.33, 30.00, 44.23), chair="cgx_99_04", study=True, dress=NEW["n6_library_lib"]["dress"], books=NEW["n6_library_lib"]["books"], no_books=(0, 99, 39.0, 40.5),
    sit=[(26.84, 41.95, "job_caf_front_w"), (27.94, 41.95, "job_caf_front_m"), (26.84, 44.65, "hg_w20"), (34.95, 44.69, "hg_m19"), (27.89, 47.06, "hg_w19")],
    walk=[(29.70, 42.50, 0.0, "hg_w06")],
    things=[("cgx_59_04", 23.72, 41.05, 4.25, 270), ("cgx_65_14", 24.02, 41.42, 4.25, 20), ("cgx_65_14", 24.30, 41.90, 4.25, 100), ("cgx_59_04", 27.68, 41.00, 4.25, 90), ("cgx_65_14", 27.10, 41.20, 4.25, 5), ("cgx_23_16", 27.45, 44.70, 4.25, 290), ("cgx_23_14", 24.10, 44.50, 4.25, 250),
            ("cgx_59_04", 25.49, 47.42, 4.25, 0), ("cgx_65_14", 26.60, 47.40, 4.25, 8), ("cgx_23_16", 29.25, 47.45, 4.25, 10)],      # laptops, notebooks and books where people work
    lamps=[(x, y + q) for x, y in ((23.99, 41.5), (23.99, 44.2), (27.39, 41.5), (27.39, 44.2)) for q in (-.45, .45)], pots=[("cgx_60_12", 30.95, 47.15, 40)])
ROOMS["n6_lab_lib"] = dict(N30, hall="5.1", cam=(101.50, 36.20, 1.83, 106.96, 42.05), study=True, lab=True, sun=(96.4, 24.8),      # 25 October, 10 in the morning (calculated): the sun comes through the east windows
    walk=[(105.10, 38.86, 270.0, "job_lab_pipette"), (104.20, 38.95, 340.0, "job_lab_clipboard"), (108.95, 42.20, 265.0, "job_lab_walk")],
    things=[("cgx_59_04", 104.45, 38.02, .90, 180), ("cgx_65_14", 104.75, 37.90, .90, 10)])
ROOMS["hub_read_evening"] = dict(ROOMS["hub_read"], lamps=[(7.6, 21.6), (8.8, 21.6), (10.4, 21.6), (11.6, 21.6), (13.2, 21.6), (14.4, 21.6), (16.3, 23.0), (17.4, 23.0), (18.5, 23.0)], **DUSK)
MORE = {"begum_cafe": 2, "begum_rest": 2, "cafe_evening_n6": 0, "n6_cafe_lib": 0, "n6_library_lib": 0, "n6_lab_lib": 0, "begum_lounge": 0, "begum_carpet": 0, "hub13_cafe": 0, "hub13_tables": 0, "hub13_computers": 0, "hub_hall_lib": 0, "hub_read": 0, "hub_cafe": 0, "hub_lounge": 0, "hub_read_evening": 0}      # few groups with free space between them (Aras 1 Jan: "dont cramp the spaces with people")
VIEW, MODE = _B
V = ROOMS[VIEW]
V.setdefault("no_tree", [])
if "plain" not in WORD and VIEW in MORE:
    V.update(more=MORE[VIEW], corner_plants=3, more_walk=0, fit=True, sit=V["sit"] if V["sit"] == "auto" else list(V["sit"]), walk=list(V["walk"]))
    if not V.get("study"):
        V.update(glasses=True, bread=True, food=("cgx_58_20", "cgx_29_26", "cgx_56_39", "cgx_29_27"), plate=.22)
N6 = V["model"].startswith(("Guideline_N6", "N6_"))                  # N6 keeps the surface and furniture tables of house_v2
W, HT = (1600, round(1600 * V["px"][1] / V["px"][0])) if MODE != "final" else V["px"]
if MODE in ("480", "720"):
    W, HT, SPP = 2 * round(int(MODE) * V["px"][0] / V["px"][1] / 2), int(MODE), 256
FULL = W

RULES2[:0] = [] if N6 else [("BEAM|COLUMN", "concrete", "concrete"), (".*", r"^cam\b|roof glass|railing glass", "glass"), ("CEILING", ".*", "in_ceiling"), ("SLAB", ".*", "in_floor"), (".*", "shading facet", "white"), ("BEAM", "canopy timber|yatay", "in_timber"), ("BEAM", ".*", "dark"),
              ("WALL|COLUMN", "aerated|cement plaster|insulation|light gray|açık gri", "in_plaster"), ("STAIR", "beton|concrete|stone", "step"), (".*", "retaining", "concrete"), (".*", "granit", "terrace"),
              (".*", "ahşap|kereste|laminat|wood|timber", "in_timber"), (".*", "krom|çelik|nickel|stainless", "steel"), (".*", "demir|çinko|siyah|koyu|pianokeyblack|pianopedals|pianostrings|buttons|pcdesktop|pictmat", "dark"),
              (".*", "seramik|porselen|beyaz|pianokeywhite", "white"), (".*", "deri", "leather"), (".*", "kum beji|şeftali|peach|yellow", "fabric")]
KIND = {"Chair 02": "chair", "Dining Chair 01": "chair", "Round Table 01": "round", "Dining Table 01": "table", "Office Table": "table", "Coffee Table 02": "low", "Sofa 02": "cgx_68_07", "Sofa": "cgx_68_07", "Armchair 02": "cgx_78_15", "Bar Stool": "cgx_99_11", "Office Chair 02": "cgx_80_05"}
_JF = os.path.join(IFC, V["model"] + ".rooms.json")
_J = json.load(open(_JF, encoding="utf-8"))
ROOM = next(r for r in _J["rooms"] if r["name"] == V["hall"])
for f in _J["furniture"]:                                    # Begum's file has Turkish names, lib_en holds the English one
    k = KIND.get(f.get("lib_en") or f["lib"])
    if k and not N6:
        SWAP[f["lib"]] = k
if N6:                                                      # the empty wheelchair only marks a free place in the model
    SWAP.update({"Sofa 02": "cgx_68_07", "Wheelchair": ""})
BOARDS = []


def clear_seats(J):
    """no chair or stool stands in a table or bench (Aras 1 Jan: "stools shouldnt be going into the furnishings aswell"): each goes back along its own direction; who sits has 20 cm from the middle of the seat to the edge, as at the tables of version 18"""
    n, top = 0, [f for f in J.get("furniture_all", []) if re.search("TABLE|DESK|BENCH_ISLAND|BENCH_WALL_2", f["code"])]
    for f in J["furniture"]:
        kind = SWAP.get(f["lib"])
        if kind not in ("chair", "cgx_80_05", "cgx_99_11"):
            continue
        (x, y), a = f["at"], math.radians(f["turn"] - 90)
        c, s_ = round(math.cos(a), 3), round(math.sin(a), 3)
        who = next((i for i, q in enumerate(_sit) if abs(q[0] - x) < .02 and abs(q[1] - y) < .02), None) if abs(f["z"] - ROOM["z0"]) < .3 else None
        want = .24 if kind == "cgx_99_11" else .22 if kind == "cgx_80_05" else .20 if who is not None else .14
        for t in top:
            x0, y0, x1, y1 = t["box"]
            if abs(t["z"] - f["z"]) > .3 or min(abs(c), abs(s_)) > .05:
                continue
            side, gap = (y0 - .05 < y < y1 + .05, x0 - x if c > 0 else x - x1) if abs(c) > .5 else (x0 - .05 < x < x1 + .05, y0 - y if s_ > 0 else y - y1)
            if side and -.45 < gap < want - .005:
                f["at"] = [x - c * (want - gap), y - s_ * (want - gap)]; n += 1
                if who is not None and J is _J:
                    V["sit"][who] = (*f["at"], *V["sit"][who][2:])
                break
    log("seats moved clear of tables and benches: %d" % n)


if V["model"] == "N6_v30":
    V["sit"], _sit = list(V["sit"]), list(V["sit"])          # _sit: the places in the file
    clear_seats(_J)
_load0 = C1["load"]                                        # not _load: the outdoor script uses that name


def load(path):
    """building without the flower shapes of its file (the surroundings bring real plants); notes the shelf boards of the room"""
    L = _load0(path)
    if N6 and (V["study"] or V.get("shelf_books")) and path.endswith("N6_v30.glb"):      # shelf boards of the library; its top board and the coat rack stay free
        a0, a1, b0, b1 = V.get("no_books", (0, 0, 0, 0))
        for o in L:
            if o.name.startswith("OBJECT") and re.search("Glossy White|Pine Grained Horizontal", o.name):
                M = o.matrix_world
                for p in o.data.polygons:
                    q = [M @ o.data.vertices[i].co for i in p.vertices]
                    a, b, c, d, z = min(v.x for v in q), max(v.x for v in q), min(v.y for v in q), max(v.y for v in q), sum(v.z for v in q) / len(q)
                    if p.normal.z > .9 and inside(((a + b) / 2, (c + d) / 2), ROOM["poly"]) and .1 < z - ROOM["z0"] < 1.5 and .2 < min(b - a, d - c) < .42 and .8 < max(b - a, d - c) < 1.3 and not (a0 < a < a1 and b0 < c < b1):
                        BOARDS.append((a, b, c, d, z))
    if N6 or not path.endswith(V["model"] + ".glb"):
        return L
    for o in list(L):
        if "BGA flower" in o.name:
            L.remove(o); bpy.data.objects.remove(o)
        elif V["study"] and "Pine Grained Vertical" in o.name:
            M = o.matrix_world
            for p in o.data.polygons:
                q = [M @ o.data.vertices[i].co for i in p.vertices]
                a, b, c, d, z = min(v.x for v in q), max(v.x for v in q), min(v.y for v in q), max(v.y for v in q), sum(v.z for v in q) / len(q)
                if (M.to_3x3() @ p.normal).z > .9 and inside(((a + b) / 2, (c + d) / 2), ROOM["poly"]) and .1 < z - ROOM["z0"] < 1.9 and .2 < min(b - a, d - c) < .42 < max(b - a, d - c) < 1.3:
                    BOARDS.append((a, b, c, d, z))
    return L


C1["load"] = load


_study = study


def study(J, chairs, sat):
    if V.get("lab"):
        return lab(J)
    if V.get("shelf"):
        return _study(J, chairs, sat)
    return study_here(J, chairs, sat)


def shelf_rows(share=1.0):
    """book rows on the shelf boards of the file; share = part of the boards that carries books"""
    rnd, n = random.Random(7), 0
    mx, my = (sum(p[i] for p in ROOM["poly"]) / len(ROOM["poly"]) for i in (0, 1))
    for a, b, c, d, z in sorted(set(tuple(round(q, 3) for q in t) for t in BOARDS)):
        top = share < 1 and not any(q[4] > z + .1 and q[0] - .05 < (a + b) / 2 < q[1] + .05 and q[2] - .05 < (c + d) / 2 < q[3] + .05 for q in BOARDS)      # the top of a low shelf stays free
        if top or share < 1 and rnd.random() > share:
            continue
        me = LIB.load(rnd.choice(("cgx_23_01", "cgx_23_04", "cgx_23_05", "cgx_23_06", "cgx_43_01") if N6 else ("cgx_43_01", "cgx_43_16")))
        if not me:
            continue
        lo, hi = box_of(me)
        x, y, along = (a + b) / 2, (c + d) / 2, b - a > d - c
        L = (max(b - a, d - c) - .03) * rnd.choice((.96, .96, .80, .62))
        put(me, x, y, z + .004 - lo[2], (0 if y > my else 180) if along else (90 if x < mx else 270), (L / (hi[0] - lo[0]), 1, 1), "books"); n += 1      # spines look into the room
    return n


def study_here(J, chairs, sat):
    """reading room: books on the shelf boards of the file, an open book before every reader at a table; no food"""
    n = [shelf_rows(), 0]
    book = LIB.load("cgx_43_25")
    for x, y in sat:
        k = min(chairs, key=lambda q: math.hypot(q[0] - x, q[1] - y))
        t = math.radians(chairs[k][0] - 90)
        px, py = x + .58 * math.cos(t), y + .58 * math.sin(t)
        T_ = next((T for T in TABLES if abs(px - T[0]) < T[3] / 2 and abs(py - T[1]) < T[5] / 2 + .1), None)
        if book and T_:
            lo, hi = box_of(book)                             # the place rule of house_v2: centre line of the reader, just beyond the fingertips
            at_ = table_place(x, y, .62 * (hi[1] - lo[1]) / 2, .62 * (hi[0] - lo[0]) / 2, .62 * (hi[2] - lo[2]), False, True) if (x, y) in SIT_AT else None
            if at_:
                put(book, at_[0], at_[1], at_[2] - lo[2] * .62, at_[3] - 90, (.62,) * 3, "open_book"); n[1] += 1
    log("%sreading room: %d book rows, %d open books" % (("" if all(n) else "FLAG "), *n))


def lab(J):
    """soil and water lab: samples on the tables and shelves, a screen on every desk.  Glass vessels are turned shapes of this script; samples, soil columns and shelf posts are additions, not in Archicad (the model's reagent shelves float)"""
    rnd, col = random.Random(5), bpy.context.scene.collection
    soils = [BL["plain"]("soil_%d" % i, srgb_lin(h), .95, 0) for i, h in enumerate(("6B4A32", "8A6A48", "A58A63", "4F3B2C", "9C5F3C"))]
    sand, cap, lid = BL["plain"]("soil_sand", srgb_lin("C6B48E"), .95, 0), BL["plain"]("cap_blue", srgb_lin("2F5F8A"), .45, 0), BL["plain"]("lid_white", srgb_lin("E9E8E4"), .4, 0)
    river = BL["plain"]("sample_water", srgb_lin("B9B394"), .05, 0)
    made = {}

    def turned(name, prof, mat):
        """a profile of (radius, height) turned round its axis"""
        if name not in made:
            k, V_, F_ = 28, [], []
            for r, z in prof:
                V_ += [(r * math.cos(2 * math.pi * i / k), r * math.sin(2 * math.pi * i / k), z) for i in range(k)]
            for j in range(len(prof) - 1):
                F_ += [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for i in range(k)]
            me = bpy.data.meshes.new(name); me.from_pydata(V_, [], F_); me.update()
            me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(40))
            me.materials.append(mat); made[name] = me
        return made[name]

    def at(name, prof, mat, x, y, z):
        o = bpy.data.objects.new("set_" + name, turned(name, prof, mat)); o.location = (x, y, z); col.objects.link(o)
    solid = lambda r, h, z=0.0: [(0, z), (r, z), (r, z + h), (0, z + h)]
    shell = lambda P, w=.0022: P + [(max(r - w, 0), max(z, P[0][1] + w)) for r, z in reversed(P)]      # glass with an inner side

    def jar(x, y, z):
        i = rnd.randrange(5)
        at("jar", shell([(0, 0), (.036, 0), (.036, .082)]), surf("glass"), x, y, z); at("jar_soil_%d" % i, solid(.0332, .030 + .008 * i, .003), soils[i], x, y, z); at("jar_lid", solid(.038, .012, .082), lid, x, y, z)

    def bottle(x, y, z, full=True):
        at("bottle", shell([(0, 0), (.043, 0), (.043, .100), (.036, .116), (.017, .130), (.017, .150)]), surf("glass"), x, y, z); at("bottle_cap", solid(.022, .022, .150), cap, x, y, z)
        if full:
            at("bottle_water", solid(.0402, .066, .003), river, x, y, z)

    def beaker(x, y, z):
        at("beaker", shell([(0, 0), (.035, 0), (.035, .095)]), surf("glass"), x, y, z); at("beaker_water", solid(.0322, .045, .003), river, x, y, z)

    def column(x, y, z, i):
        """soil column: river water seeps through layers of soil and sand into the vessel below"""
        at("col_foot", solid(.085, .014), surf("steel"), x, y, z)
        for a in (0, 120, 240):
            at("col_rod", solid(.004, .640), surf("steel"), x + .070 * math.cos(math.radians(a)), y + .070 * math.sin(math.radians(a)), z + .014)
        at("col_plate", solid(.078, .008), surf("steel"), x, y, z + .150); at("col_ring", [(.0505, 0), (.078, 0), (.078, .008), (.0505, .008), (.0505, 0)], surf("steel"), x, y, z + .640)
        at("col_tube", [(.050, 0), (.050, .500), (.0468, .500), (.0468, 0)], surf("glass"), x, y, z + .158)
        h = z + .158
        for j, (m, d) in enumerate(((sand, .05), (soils[i % 5], .13), (soils[(i + 2) % 5], .11), (soils[(i + 3) % 5], .06), (river, .07))):
            at("col_%d_%d" % (i, j), solid(.0464, d - .0005), m, x, y, h); h += d
        beaker(x, y, z + .014)
    for q in range(6):                                      # the table before the camera
        jar(104.50 + .095 * q, 38.34 + .012 * (q % 2), .90)
    for q in range(3):
        beaker(105.28 + .09 * q, 38.33, .90); column(105.78 + .23 * q, 38.25, .90, q)
    for q in range(4):
        bottle(105.72 + .11 * q, 37.90, .90)
    for y, side in ((40.75, 1), (44.0, 0)):                 # both islands: posts under the floating shelf, vessels on and in it
        for x in (103.78, 105.2, 106.7, 108.12):
            for b in (-.11, .11):
                at("post", solid(.011, .35), surf("steel"), x, y + b, .90)
        x = 103.85
        while x < 108.05:
            if rnd.random() < .84:
                bottle(x, y + rnd.uniform(-.05, .05), 1.60, rnd.random() < .7)
            if rnd.random() < .84 and min(abs(x - q) for q in (104.85, 105.95, 107.05)) > .07:
                jar(x, y - .06, 1.28)
            x += .115
        for x0 in (104.3, 106.1, 107.5):
            for q in range(4):
                (beaker if q % 2 else jar)(x0 + .10 * q, y - .22 + .02 * (q % 2), .90)
    scr, n = LIB.load("cgx_59_12"), 0
    if scr:
        for i, m in enumerate(scr.materials):
            if m and "59_12_05" in m.name:
                scr.materials[i] = surf("glass")
        for f in J["furniture"]:
            (x, y), t = f["at"], math.radians(f["turn"] - 90)
            if SWAP.get(f["lib"]) == "cgx_80_05" and abs(f["z"] - Z0) < .3 and inside((x, y), ROOM["poly"]):
                put(scr, x + .72 * math.cos(t), y + .72 * math.sin(t), Z0 + .75 - box_of(scr)[0][2], f["turn"] - 180, name="screen"); n += 1
    log("%slab: %d kinds of vessels and samples, %d screens" % ("" if n else "FLAG ", len(made), n))


if V["sit"] == "auto":                                      # both chairs that face each other across a table, for the tables nearest to the camera
    T_ = sorted((f["at"] for f in _J["furniture"] if SWAP.get(f["lib"]) == "round" and abs(f["z"] - ROOM["z0"]) < .3 and inside(f["at"], ROOM["poly"])), key=lambda p: math.hypot(p[0] - V["cam"][0], p[1] - V["cam"][1]))
    WHO, V["sit"] = [("job_caf_front_w", "job_caf_front_m"), ("job_caf_mid_w", "job_caf_mid_m"), ("job_caf_out_w", "job_caf_out_m"), (None, None)], []
    for x, y in T_:
        C_ = [f["at"] for f in _J["furniture"] if SWAP.get(f["lib"]) == "chair" and abs(f["z"] - ROOM["z0"]) < .3 and math.hypot(f["at"][0] - x, f["at"][1] - y) < 1.1]
        P_ = next(((a, b) for a in C_ for b in C_ if math.hypot(a[0] + b[0] - 2 * x, a[1] + b[1] - 2 * y) < .25), None)
        if P_ and WHO and min(math.hypot(p[0] - V["cam"][0], p[1] - V["cam"][1]) for p in P_) > 1.6:
            V["sit"] += [(round(p[0], 2), round(p[1], 2), *([k] if k else [])) for p, k in zip(P_, WHO.pop(0))]
def sees(x, y, near, far=99):
    """does the camera look at this place of the floor plan?"""
    c = V["cam"]; dx, dy = V["offset"]
    a = math.atan2(c[4] - c[1], c[3] - c[0]); u, v = x - (c[0] - dx), y - (c[1] - dy)
    f, s_ = u * math.cos(a) + v * math.sin(a), u * math.sin(a) - v * math.cos(a)
    return near < f < far and abs(s_) < f * 18 / V["lens"] * .97


def edge_gap(p, r):
    """metres to the nearest wall of the room"""
    best = 99.0
    for i in range(len(r)):
        (ax, ay), (bx, by) = r[i - 1][:2], r[i][:2]
        L = max((bx - ax) ** 2 + (by - ay) ** 2, 1e-9)
        t = max(0, min(1, ((p[0] - ax) * (bx - ax) + (p[1] - ay) * (by - ay)) / L))
        best = min(best, math.hypot(p[0] - ax - t * (bx - ax), p[1] - ay - t * (by - ay)))
    return best


def fuller():
    """more people on free chairs that face a table, two more walkers, plants in free corners; places by rule, the same in every strip"""
    rnd, F, poly, z = random.Random(VIEW), [f for f in _J["furniture"] if abs(f["z"] - ROOM["z0"]) < .3], ROOM["poly"], ROOM["z0"]
    here = [f for f in F if inside(f["at"], poly)]
    chairs = [f for f in here if SWAP.get(f["lib"]) == "chair"]
    tables = [f for f in here if SWAP.get(f["lib"]) in ("round", "table")]
    taken = {(round(q[0], 1), round(q[1], 1)) for q in V["sit"]}
    who = [k for k in ("hg_w10", "hg_m09", "hg_w20", "hg_m19", "hg_w11", "hg_m20", "hg_w19", "hg_m18", "hg_w09", "hg_m08", "hg_m11") if k not in [q[2] for q in V["sit"] if len(q) == 3]]
    free = []
    for c in chairs:
        (x, y), a = c["at"], math.radians(c["turn"] - 90)
        if any(math.hypot(x - q[0], y - q[1]) < .2 for q in taken) or not sees(x, y, 3.6):
            continue
        px, py = x + .62 * math.cos(a), y + .62 * math.sin(a)      # the table must lie before the chair
        if not any(abs(px - t["at"][0]) < max(t["size"][:2]) / 2 and abs(py - t["at"][1]) < max(t["size"][:2]) / 2 for t in tables):
            continue
        company = min([math.hypot(x - q[0], y - q[1]) for q in V["sit"]] + [9])
        free.append((company > 2.0, math.hypot(x - V["cam"][0] + V["offset"][0], y - V["cam"][1] + V["offset"][1]), round(x, 2), round(y, 2)))
    new = [(x, y, k) for (_a, _b, x, y), k in zip(sorted(free), who[:V["more"]])]
    V["sit"] = list(V["sit"]) + new
    if not V.get("study"):
        V["plates"] = tuple(V.get("plates", ())) + tuple(q[2] for q in new)
    clear = lambda x, y, r: all(math.hypot(x - f["at"][0], y - f["at"][1]) > max(f["size"][:2]) / 2 + r for f in F) and all(math.hypot(x - q[0], y - q[1]) > r + .6 for q in V["walk"])
    xs, ys, steps, tries = [p[0] for p in poly], [p[1] for p in poly], [k for k in ("hg_w13", "hg_m13", "hg_w01", "hg_m04") if k not in [q[3] for q in V["walk"] if len(q) > 3]], 0
    base = math.degrees(math.atan2(V["cam"][4] - V["cam"][1], V["cam"][3] - V["cam"][0]))
    while steps and V["more_walk"] and tries < 4000:
        tries += 1
        x, y = rnd.uniform(min(xs), max(xs)), rnd.uniform(min(ys), max(ys))
        if inside((x, y), poly) and edge_gap((x, y), poly) > .9 and sees(x, y, 6.0, 16.0) and clear(x, y, .55):
            V["walk"].append((round(x, 2), round(y, 2), base + rnd.choice((-65, 65, 150, 30)), steps.pop(0))); V["more_walk"] -= 1
    pots = []
    for i in range(len(poly)):
        (ax, ay), (bx, by), (cx, cy) = poly[i - 2][:2], poly[i - 1][:2], poly[i][:2]
        u, v = Vector((ax - bx, ay - by)), Vector((cx - bx, cy - by))
        if min(u.length, v.length) < 1.5:
            continue
        q = Vector((bx, by)) + (u.normalized() + v.normalized()) * .6
        if inside(q, poly) and sees(q.x, q.y, 3.0) and clear(q.x, q.y, .45) and len(pots) < V["corner_plants"]:
            pots.append((("cgx_60_12", "cgx_60_14")[len(pots) % 2], q.x, q.y, z, rnd.uniform(0, 360)))
    V["plants"] = list(V.get("plants", [])) + pots
    log("fuller scene: %d more seated, %d walking now, %d plants in corners" % (len(new), len(V["walk"]), len(pots)))


if V.get("more") is not None:
    fuller()
if V["pack"] == "n6_v30" and not all(os.path.isfile(os.path.join(ROOT, "cached", "render_outdoor", "outdoor_n6_v30" + q)) for q in (".npz", "_water.npz", ".json")):
    log("FLAG older surroundings: pack n6_v30 is missing"); V["pack"] = "n6_cafe"
if V["pack"] == "hub_hall_river" and not all(os.path.isfile(os.path.join(ROOT, "cached", "render_outdoor", "outdoor_hub_hall_river" + q)) for q in (".npz", "_water.npz", ".json")):      # surroundings of hub_hall, the river as the one water of all renders
    log("FLAG older flat river: pack hub_hall_river is missing"); V["pack"] = "hub_hall"
if VIEW == "begum_dining" and "plain" not in WORD:          # a sideboard with bread and vases
    V["things"] = [("cgx_96_16", 3.27, 7.3, 0.0, 90), ("cgx_65_24", 3.27, 7.62, .772, 90), ("cgx_71_12", 3.27, 7.12, .772, 0)]
if VIEW == "begum_dining":                                  # the three people made for the table before the camera (own clothes, hair, recorded poses), once they are in the kit; the side towards the camera stays free
    _f = os.path.join(KIT_DIR, "people_cast.json")
    _c = json.load(open(_f, encoding="utf-8")) if os.path.isfile(_f) else []
    _T = {(17.29, 5.06): "job_table_1", (17.29, 6.26): "job_table_2", (18.49, 6.26): "job_table_3"}
    if set(_T.values()) <= {c["key"] for c in (_c["people"] if isinstance(_c, dict) else _c)}:
        V["sit"] = [(q[0], q[1], _T.get(q[:2], q[2])) for q in V["sit"]]
        V.update(back={k: .05 for k in _T.values()}, rim={"job_table_2": .04}, plate_of={"job_table_2": .26}, aside={"job_table_2": .11}, plates=("job_table_2",) + tuple(q[2] for q in V["sit"] if not q[2].startswith("job_table_")))
    log("people at the front table: " + ", ".join(q[2] for q in V["sit"][:3]))


_camera, _building, _furniture, _lights, _effects = camera, building, furniture, lights, effects


def effects(J, sc):
    """as in house_v2; the picture of walls and people is made for the whole picture, then the camera is cut to the strip"""
    global MODE, W
    mode = MODE
    if HALF:
        MODE = "joined"
    T = [o for o in sc.objects if o.name.startswith("THROUGH_")]      # the camera stands in a wall: this piece must not hide the room from the mask of walls and people ...
    for o in T:
        o.hide_viewport = True
    if T:                                                   # ... and the dark shell for the light rays in the air goes round the camera too
        room = next(r for r in J["rooms"] if r["name"] == V["hall"])
        _x0, _x1, y0, y1 = V["through"]
        room["poly"] = [[q[0], y0 - .3 if q[1] < y1 + .6 else q[1], *q[2:]] for q in room["poly"]]
    fx = _effects(J, sc)
    for o in T:
        o.hide_viewport = False
    MODE = mode
    if "ooc" in WORD:
        sc.octane.out_of_core_enable, sc.octane.out_of_core_limit, sc.octane.out_of_core_gpu_headroom = True, 24576, 600
    if HALF:
        halve_people(sc)
        W, MODE = half_camera(sc.camera.data), MODE + "_" + HALF
        log("strip %s: %d x %d pixels" % (HALF, W, HT))
    return fx


def halve_people(sc):
    """people outside the strip only throw shadow: they wear the body of somebody inside it, so that their own model is not loaded"""
    sitters = {q[0] for q in SIT_AT.values()}
    who = [o for o in sc.objects if o.name.startswith("person_")]
    key = lambda o: o.data.name[4:] in sitters
    seen = {o: in_half(o.matrix_world.translation.x, o.matrix_world.translation.y, 1.2) for o in who}
    n = 0
    for kind in (True, False):
        L = sorted({o.data.name for o in who if seen[o] and key(o) == kind})
        have = set(L)
        todo = [o for o in who if not seen[o] and key(o) == kind and o.data.name not in have]
        for i, o in enumerate(todo):
            if L:
                o.data = bpy.data.meshes[L[i % len(L)]]; n += 1
    log("strip %s: %d people outside it wear another body" % (HALF, n))


def camera(sc):
    """the saved Archicad camera is not quite level"""
    k, eye = _camera(sc)
    c, (dx, dy) = V["cam"], V["offset"]
    V.update(cam=(c[0] - dx, c[1] - dy, c[2], c[3] - dx, c[4] - dy), offset=(0, 0), z=c[2])      # from here on metres of the model file, as the outdoor functions want them
    if V.get("tz"):
        c = V["cam"]
        sc.camera.rotation_euler = Vector((c[3] - c[0], c[4] - c[1], V["tz"] - c[2])).to_track_quat("-Z", "Y").to_euler()
    return k, eye


def building(J):
    """a camera inside a wall looks through it: that piece becomes objects of its own, unseen by the camera, still there for light and mirrors"""
    if V.get("furn"):
        f = os.path.join(IFC, V["furn"])
        if os.path.isfile(f):
            J["furniture"] = json.load(open(f, encoding="utf-8"))["furniture"]
            for q in J["furniture"]:
                if KIND.get(q.get("lib_en") or q["lib"]):
                    SWAP[q["lib"]] = KIND[q.get("lib_en") or q["lib"]]
        log("%sfurniture list %s: %d pieces" % ("" if os.path.isfile(f) else "FLAG missing ", V["furn"], len(J["furniture"])))
    if V["model"] == "N6_v30":
        clear_seats(J)
    old = set(bpy.context.scene.objects)
    _building(J)
    if not V.get("through"):
        return
    import bmesh
    x0, x1, y0, y1 = V["through"]
    n = 0
    for o in [q for q in bpy.context.scene.objects if q not in old and q.type == "MESH"]:
        M, b = o.matrix_world, bmesh.new()
        b.from_mesh(o.data); b.transform(M)
        for co, no in (((x0, 0, 0), (1, 0, 0)), ((x1, 0, 0), (1, 0, 0)), ((0, y0, 0), (0, 1, 0)), ((0, y1, 0), (0, 1, 0))):
            bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=co, plane_no=no)
        b.faces.index_update()
        In = {f.index for f in b.faces if x0 < f.calc_center_median().x < x1 and y0 < f.calc_center_median().y < y1}
        if In:
            c = b.copy()
            bmesh.ops.delete(c, geom=[f for f in c.faces if f.index not in In], context="FACES")
            bmesh.ops.delete(b, geom=[f for f in b.faces if f.index in In], context="FACES")
            me = o.data.copy()
            c.to_mesh(me); c.free()
            b.to_mesh(o.data); o.matrix_world = Matrix()
            q = bpy.data.objects.new("THROUGH_" + o.name, me)
            bpy.context.scene.collection.objects.link(q)
            q.octane.camera_visibility = False
            n += 1
        b.free()
    log("%sunseen by the camera: %d pieces of the wall it stands in" % ("" if n else "FLAG ", n))


def furniture(J, eye):
    """also the upper floor that is seen from the hall; plants, wall pieces and people there"""
    global Z0
    out = _furniture(J, eye)
    if V.get("up") is not None:
        z, keep = Z0, {k: V[k] for k in ("lighter", "pots") if k in V}
        Z0 = V["up"]; V.update(lighter=None, pots=[])
        _furniture(J, eye)
        Z0 = z; V.update(keep)
    if VIEW in ("n6_cafe_lib", "cafe_evening_n6", "n6_library_lib", "n6_lab_lib"):
        log("seats of the sitters moved back: " + ", ".join("%.2f" % math.hypot(a[0] - b[0], a[1] - b[1]) for a, b in zip(_sit, V["sit"])))
    if V.get("shelf_books"):
        k = shelf_rows(V["shelf_books"])
        log("%sbook rows on the shelves: %d of %d boards" % ("" if k else "FLAG ", k, len(BOARDS)))
    for k, x, y, z, t in V.get("plants", []) + V.get("things", []):
        k, me = next(((q, m) for q in k.split("|") for m in [LIB.load(q)] if m), (k, None))      # the first one that is in the kit
        if me:
            put(me, x, y, z - box_of(me)[0][2], t, name=("person_" if k.startswith(("hg_", "job_")) else "") + k)
    for x, y, a, k in V.get("upper", []):
        me = LIB.load(k)
        if me:
            put(me, x, y, V["up"], a - 90, name="person_" + k)
    wall = max(p[1] for p in ROOM["poly"])
    for x, w, g in V.get("hangings", []):                   # 1.9 m high, lower edge .85 m over the floor, 2 cm before the wall
        d = os.path.join(KIT_DIR, "gsg", g)
        if not os.path.isdir(d):
            log("FLAG hanging: %s is not in the kit" % g)
            continue
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, wall - .03, 1.80))
        o = bpy.context.object
        o.name, o.scale = "hanging", (w, .012, 1.9)
        bpy.context.view_layer.update()
        o.data.transform(o.matrix_world); o.matrix_world = Matrix()
        o.data.materials.append(OX.orbx_load(d, None, 1, lift=0.0, log=log))
        lay(o.data, 1.0, None)
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=.012, depth=w + .12, location=(x, wall - .03, 2.76), rotation=(0, math.pi / 2, 0))
        bpy.context.object.data.materials.append(surf("in_timber"))
    return out


def lights(J, eye):
    """fill light of a high hall from four wide soft disks over its middle line: 25 small ones left bright spots high on the walls"""
    _lights(J, eye)
    if V.get("soft_fill"):
        xs, ys = [p[0] for p in ROOM["poly"]], [p[1] for p in ROOM["poly"]]
        for i in range(4):
            x, y = min(xs) + (i + .5) * (max(xs) - min(xs)) / 4, (min(ys) + max(ys)) / 2
            hit, q, *_ = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector((x, y, ROOM["z0"] + 2.5)), Vector((0, 0, 1)), distance=12)
            pool((x, y, (q.z if hit else ROOM["z0"] + 6.0) - 1.4), 1.1, "fill", 1.0)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        import traceback
        log("FLAG stopped: " + traceback.format_exc())
    finally:
        os.makedirs(OUT, exist_ok=True)
        open(os.path.join(OUT, "%s_%s%s.txt" % (VIEW, MODE, "_plain" if "plain" in WORD else "")), "w", encoding="utf-8").write("\n".join(LOG))
