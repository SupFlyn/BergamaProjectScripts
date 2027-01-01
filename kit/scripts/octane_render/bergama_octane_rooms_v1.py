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
BEG = dict(BASE, model="community_v11_context", pack="begum_hall", sun=(194.5, 20.0))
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
    furn="begum_dining_furniture.json",                     # the furniture of version 15, when the file lies beside the building export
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
    "hub13_yoga": dict(H13, hall="E21", cam=(58.0, 12.5, 5.5, 58.0, 5.0), lens=13.08, shift=-.09, things=[("job_yoga_1|hg_w12", 56.90, 7.91, 3.5, -90), ("job_yoga_2|hg_m12", 59.61, 7.91, 3.5, 180), ("job_yoga_3", 54.19, 7.91, 3.5, 180)]),      # a small class, each in the middle of a mat with a free mat between, towards the angled windows; hg_ only until job_yoga_ is in the kit
    "hub13_cafe": dict(H13, hall="E03", cam=(55.3, 13.5, 1.7, 54.3, 5.0), lens=13.56, shift=-.08, sit=[(55.20, 8.48, "job_caf_mid_w"), (56.90, 8.48, "job_caf_mid_m"), (49.66, 8.32, "job_caf_out_m"), (48.49, 8.60, "job_caf_out_w"), (56.05, 7.63, "hg_w20")],
                       walk=[(54.0, 10.3, 300.0, "job_caf_tray"), (52.4, 9.2, 200.0, "job_caf_guest")]),
    "hub13_tables": dict(H13, hall="W01", cam=(6.2, 25.6, 1.6, 20.0, 18.0), lens=15.10, shift=-.06, study=True, sit=[(8.65, 20.95, "hg_w19"), (7.75, 20.95, "hg_m18"), (10.55, 22.25, "hg_m19"), (11.45, 20.95, "hg_w20"), (16.12, 22.02, "job_researcher_sit")], walk=[(12.4, 24.2, 90.0, "hg_w01")]),
    "hub13_computers": dict(H13, hall="W01", cam=(20.0, 25.7, 1.6, 7.0, 19.5), lens=15.65, shift=-.06, study=True, sit=[(18.52, 22.02, "hg_m18"), (16.12, 22.02, "hg_w19"), (16.08, 23.98, "hg_w20"), (11.45, 22.25, "hg_m19")], walk=[(12.4, 24.2, 90.0, "hg_w01")])})
DUSK = {k: ROOMS["begum_rest"][k] for k in ("sun", "sky", "seen", "lamps_on")}      # the evening of begum_rest in two rooms that are also shown by day
for _k in ("n6_cafe_lib", "n6_library_lib"):                # the two day views of house_v2, here for the strips
    ROOMS[_k] = dict(NEW[_k])
ROOMS["cafe_evening_n6"] = dict(NEW["n6_cafe_lib"], **DUSK)
ROOMS["hub_read_evening"] = dict(ROOMS["hub_read"], lamps=[(7.6, 21.6), (8.8, 21.6), (10.4, 21.6), (11.6, 21.6), (13.2, 21.6), (14.4, 21.6), (16.3, 23.0), (17.4, 23.0), (18.5, 23.0)], **DUSK)
MORE = {"begum_cafe": 2, "begum_rest": 2, "cafe_evening_n6": 2, "n6_cafe_lib": 2, "n6_library_lib": 0, "begum_lounge": 0, "begum_carpet": 0, "hub13_cafe": 0, "hub13_tables": 0, "hub13_computers": 0, "hub_hall_lib": 0, "hub_read": 0, "hub_cafe": 0, "hub_lounge": 0, "hub_read_evening": 0}      # few groups with free space between them (Aras 1 Jan: "dont cramp the spaces with people")
VIEW, MODE = _B
V = ROOMS[VIEW]
V.setdefault("no_tree", [])
if "plain" not in WORD and VIEW in MORE:
    V.update(more=MORE[VIEW], corner_plants=3, more_walk=0, fit=True, sit=V["sit"] if V["sit"] == "auto" else list(V["sit"]), walk=list(V["walk"]))
    if not V.get("study"):
        V.update(glasses=True, bread=True, food=("cgx_58_20", "cgx_29_26", "cgx_56_39", "cgx_29_27"), plate=.22)
N6 = V["model"].startswith("Guideline_N6")                  # N6 keeps the surface and furniture tables of house_v2
W, HT = (1600, round(1600 * V["px"][1] / V["px"][0])) if MODE != "final" else V["px"]
if MODE in ("480", "720"):
    W, HT, SPP = 2 * round(int(MODE) * V["px"][0] / V["px"][1] / 2), int(MODE), 256
FULL = W

RULES2[:0] = [] if N6 else [("BEAM|COLUMN", "concrete", "concrete"), (".*", r"^cam\b|roof glass|railing glass", "glass"), ("CEILING", ".*", "in_ceiling"), ("SLAB", ".*", "in_floor"), (".*", "shading facet", "white"), ("BEAM", "canopy timber|yatay", "in_timber"), ("BEAM", ".*", "dark"),
              ("WALL|COLUMN", "aerated|cement plaster|insulation|light gray|açık gri", "in_plaster"), ("STAIR", "beton|concrete|stone", "step"), (".*", "retaining", "concrete"), (".*", "granite", "terrace"),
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
BOARDS = []
_load0 = C1["load"]                                        # not _load: the outdoor script uses that name


def load(path):
    """building without the flower shapes of its file (the surroundings bring real plants); notes the shelf boards of the room"""
    L = _load0(path)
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
    if V.get("shelf"):
        return _study(J, chairs, sat)
    return study_here(J, chairs, sat)


def study_here(J, chairs, sat):
    """reading room: books on the shelf boards of the file, an open book before every reader at a table; no food"""
    rnd, n = random.Random(7), [0, 0]
    mx, my = (sum(p[i] for p in ROOM["poly"]) / len(ROOM["poly"]) for i in (0, 1))
    for a, b, c, d, z in sorted(set(tuple(round(q, 3) for q in t) for t in BOARDS)):
        me = LIB.load(rnd.choice(("cgx_43_01", "cgx_43_16")))
        if not me:
            continue
        lo, hi = box_of(me)
        x, y, along = (a + b) / 2, (c + d) / 2, b - a > d - c
        L = (max(b - a, d - c) - .03) * rnd.choice((.96, .96, .80, .62))
        put(me, x, y, z + .004 - lo[2], (0 if y > my else 180) if along else (90 if x < mx else 270), (L / (hi[0] - lo[0]), 1, 1), "books"); n[0] += 1      # spines look into the room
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
