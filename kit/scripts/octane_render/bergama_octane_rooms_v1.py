# -*- coding: utf-8 -*-
"""Bergama: rooms of Begum's building and of the hub with the render library, in Octane.  v1, 29 Dec 2026 (first pictures for Aras's feedback)
Run     blender.exe --background --python bergama_octane_rooms_v1.py -- begum_rest|begum_lounge|begum_cafe|hub_hall_lib|hub_read|hub_cafe|hub_lounge|begum_carpet|cafe_evening_n6|hub_read_evening build|test        test = 1600 px wide
Then    python bergama_house_tone_v1.py <view> <mode>
Needs   bergama_octane_house_v2.py and bergama_octane_outdoor_v1.py beside it (all functions and the light come from there), cached/bergama_ue5/ifc/<model>.glb + .rooms.json, cached/render_outdoor/outdoor_begum_hall and outdoor_hub_hall (.npz + .json), the library kit
Works when output/bergama_octane/house/<view>_<mode>.txt has no FLAG line.
Walls, furniture and surroundings stand where the Archicad files have them.  Choices of this script, not in Archicad: people, table things, books, hanging lamps in the evening picture.
Sun: real position of 25 October about 16:15 as in N6, turned into the frame of each building."""
import os, sys
_D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _D)
_B = (sys.argv[sys.argv.index("--") + 1:] + ["begum_rest", "test"])[:2] if "--" in sys.argv else ["begum_rest", "test"]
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
DUSK = {k: ROOMS["begum_rest"][k] for k in ("sun", "sky", "seen", "lamps_on")}      # the evening of begum_rest in two rooms that are also shown by day
ROOMS["cafe_evening_n6"] = dict(NEW["n6_cafe_lib"], **DUSK)
ROOMS["hub_read_evening"] = dict(ROOMS["hub_read"], lamps=[(7.6, 21.6), (8.8, 21.6), (10.4, 21.6), (11.6, 21.6), (13.2, 21.6), (14.4, 21.6), (16.3, 23.0), (17.4, 23.0), (18.5, 23.0)], **DUSK)
VIEW, MODE = _B
V = ROOMS[VIEW]
N6 = V["model"].startswith("Guideline_N6")                  # N6 keeps the surface and furniture tables of house_v2
W, HT = (1600, round(1600 * V["px"][1] / V["px"][0])) if MODE != "final" else V["px"]

RULES2[:0] = [] if N6 else [(".*", r"^cam\b|roof glass|railing glass", "glass"), ("CEILING", ".*", "in_ceiling"), ("SLAB", ".*", "in_floor"), (".*", "shading facet", "white"), ("BEAM", "canopy timber|yatay", "in_timber"), ("BEAM", ".*", "dark"),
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
_load = C1["load"]


def load(path):
    """building without the flower shapes of its file (the surroundings bring real plants); notes the shelf boards of the room"""
    L = _load(path)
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


def study(J, chairs, sat):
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
if __name__ == "__main__":
    try:
        main()
    except Exception:
        import traceback
        log("FLAG stopped: " + traceback.format_exc())
    finally:
        os.makedirs(OUT, exist_ok=True)
        open(os.path.join(OUT, "%s_%s.txt" % (VIEW, MODE)), "w", encoding="utf-8").write("\n".join(LOG))
