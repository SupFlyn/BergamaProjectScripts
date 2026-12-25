# -*- coding: utf-8 -*-
"""Bergama: N6 v122, the pictures of sheet C-Aras (25 Dec 2026).  v3
Run inside a job, after bergama_ue5_render_v1_95.py has been executed into the same globals and N6_VIEW was set; needs the files of prepare_n6_v2.py.
C9 title, river side | C7 view 1, open way | I8 and I8b view 2, cafe and library | I10 view 3, laboratory | C11 view 4, park side
No site model: the place on the site is not confirmed. Meadow, plants, trees, the two timber benches of C11 are additions of these scripts, not in Archicad.
The turn of the building against north is that of the earlier N6 (ROT "n6") and only sets the direction of the sun; no survey coordinates are written.
v2: new views, one camera at a time, planting in drifts, benches, camera data in the log.
v3 (second round): C9 from further back with 28 mm, the whole length of the building in the picture; no tree before the building; mown strip to the open way; warmer, stronger light in the rooms; C7 with less glare on the floor,
looser planting and the same strip; C11 (in the shade in the afternoon) in the blue hour, rooms lit, from further back; I8 less pale, less ceiling; I8b, I10 calmer plaster, planting before the windows of I10; I10 from the short end of the benches, windows along the right side."""
# v4: panes of I8 mirror the room clearly (18 % seen straight on), so that the glass reads as glass (drawing choice)
KEY = "n6v122"
N6 = {
    "C7": {"pos": (56.0, 46.8, 1.6), "to": (56.0, 20.0), "lens": 20.0, "shift": 0.20, "ev": {"soft": -0.35}, "room": 1.8, "why": "view 1: standing in the open way under the highest fold, looking to the stream side; bridge on the first floor, lounge behind the glass"},
    "C9": {"pos": (52.0, -80.0, 1.7), "to": (61.5, 30.0), "lens": 28.0, "shift": 0.17, "room": 2.2, "why": "title: river side of the building with the open way in the middle, only sky at the upper left"},
    "C11": {"pos": (55.0, 127.0, 1.6), "to": (52.5, 50.0), "lens": 27.0, "shift": 0.20, "ev": {"blue": -1.3}, "room": 0.55, "why": "view 4: long park side with V columns and folded roof, people in the meadow"},
    "I8": {"pos": (22.6, 42.4, 5.1), "to": (9.0, 35.5), "lens": 20.0, "shift": -0.02, "ev": {"soft": 0.05}, "room": 1.6, "why": "view 2: from inside the cafe out to the terrace with the round tables"},
    "I8b": {"pos": (43.3, 40.9, 5.1), "to": (27.0, 44.0), "lens": 20.0, "shift": 0.02, "ev": {"soft": -0.6}, "room": 2.2, "why": "view 2 b: library working area, reading places and book shelves"},
    "I10": {"pos": (108.95, 36.1, 1.85), "to": (105.7, 46.3), "lens": 21.0, "shift": -0.04, "ev": {"soft": -0.4}, "room": 1.9, "why": "view 3: soil + water lab, people at the workstations"},
}
CAMS[KEY] = {N6_VIEW: N6[N6_VIEW]}                                         # one camera: lawn, trees and table sets are placed for this picture only
ROT[KEY], PLACE[KEY], FRAME_OF[KEY] = ROT["n6"], (0.0, 0.0, 0.0), "n6"
BACK["soft"] = ("kloofendal_calm2_puresky", (0.75, 1.07, 1.40), 1.28)      # the calm sky, values of bergama_ue5_masterplan_v6.py
STAND_INS[:] = [q for q in STAND_INS if q[1] != "modern_arm_chair_01"]      # the armchairs of the file stay: people sit on their measured seat
SET_ROOM = r"dining|cafe|^$"                                               # "" = outside every room: the tables of the terrace
CFG["edge_tree"] = False                                                    # no crown in the upper corners
WAY = 56.0                                                                  # middle of the open way (x)
KEEP_FREE = lambda p: {"C7": abs(p[0] - WAY) < 8 and p[1] < 24, "I8": p[0] < 5 and p[0] > -9 and 28 < p[1] < 48,
                       "C9": -14 < p[0] < 128 and p[1] < 25, "C11": -16 < p[0] < 130 and p[1] > 50}.get(N6_VIEW, False)      # the look out stays open
BENCH = {"C11": [(50.0, 108.0, 90.0), (75.0, 111.0, 60.0)], "C9": [(70.0, -44.0, 70.0)]}                   # x, y, direction people look (deg from east)
STRIP = {"C7": 1.7, "C9": 1.7}                                               # half width (m) of a mown strip of lawn from the open way to the stream side: addition, not in Archicad
_life, _row, _shade, _meadow = life, camera_row, shade_trees, meadow
LOOKS["soft"]["glass"] = 0.35                                               # outside views by day: glass reflects a little more (was 0.22)


def pane_material():
    """N6: as pane_material of the render script, with more reflection (0.09 instead of 0.04) and a slight green-grey tint, so that the glass can be seen; drawing choices, no profile is added"""
    m, fresh = new_mat("M_PaneN6" + ("c" if N6_VIEW == "I10" else "e" if N6_VIEW == "I8" else "a"))
    if not fresh:
        return m
    sp(m, blend_mode=unreal.BlendMode.BLEND_MASKED, two_sided=True)
    ssp(m, opacity_mask_clip_value=0.5)
    P = unreal.MaterialProperty
    E = lambda cls, y, **kw: sp(ML.create_material_expression(m, cls, -900, y), **kw)
    wp, cv, nv = E(unreal.MaterialExpressionWorldPosition, 0), E(unreal.MaterialExpressionCameraVectorWS, 100), E(unreal.MaterialExpressionVertexNormalWS, 200)
    cu = E(unreal.MaterialExpressionCustom, 300, output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT1, inputs=[sp(unreal.CustomInput(), input_name=q) for q in ("W", "V", "N")], code="""
int3 c = int3(floor(W * 10.0)); uint h = uint(c.x) * 1597334677u ^ uint(c.y) * 3812015801u ^ uint(c.z) * 2798796415u;
h = (h ^ (h >> 15)) * 2654435769u; h ^= h >> 16;
float f = 0.09 + 0.45 * pow(1.0 - saturate(abs(dot(V, N))), 5.0);
return float(h) / 4294967296.0 < f ? 1.0 : 0.0;""".replace("0.09 + 0.45", "0.01 + 0.04" if N6_VIEW == "I10" else "0.18 + 0.50" if N6_VIEW == "I8" else "0.09 + 0.45"))
    ok = [ML.connect_material_expressions(a, "", cu, b) for a, b in ((wp, "W"), (cv, "V"), (nv, "N"))] + [ML.connect_material_property(cu, "", P.MP_OPACITY_MASK)]
    for prop, v in ((P.MP_METALLIC, 1.0), (P.MP_ROUGHNESS, 0.05 if N6_VIEW == "I8" else 0.18)):
        ok.append(ML.connect_material_property(sp(ML.create_material_expression(m, unreal.MaterialExpressionConstant, -300, 0), r=v), "", prop))
    ok.append(ML.connect_material_property(sp(ML.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -300, 100), constant=lin("C3D2CB")), "", P.MP_BASE_COLOR))
    log(u"pane material made" if all(ok) else u"FLAG pane material: connections %s" % ok)
    ML.recompile_material(m)
    EAL.save_loaded_asset(m)
    return m


if N6_VIEW.startswith("I"):
    MAT["plaster"] = MAT["plaster"][:1] + ("F6EFE4",) + MAT["plaster"][2:]         # a little warmer inside (drawing choice)
    CONTRAST["plaster"], CONTRAST["concrete"] = 0.30, 0.45                    # calmer new plaster and ceiling: less of the scan's stains (drawing choice)
if N6_VIEW == "C7":
    MAT["floor_stone"] = MAT["floor_stone"][:4] + (1.6,) + MAT["floor_stone"][5:]      # duller floor: no burnt-out patch under the low sun


def strip_x(y):
    return WAY + 5.0 * math.sin(max(0.0, 20.0 - y) / 34.0) if N6_VIEW == "C9" else WAY


def meadow(p, J, r):
    if N6_VIEW in STRIP and p[1] < 26.0 and abs(p[0] - strip_x(p[1])) < STRIP[N6_VIEW]:
        return 0.55
    return _meadow(p, J, r)


def shade_trees(J, cams, T, put, rnd, dist):
    """C9, C11: no tree before the building; two trees beside its ends"""
    if N6_VIEW not in ("C9", "C11"):
        return _shade(J, cams, T, put, rnd, dist)
    P = [(-9.0, 21.0, 780.0), (124.0, -4.0, 720.0)] if N6_VIEW == "C9" else [(-9.0, 58.0, 800.0), (123.0, 60.0, 760.0)]
    for i, (x, y, h) in enumerate(P if T else []):
        m = T[i % len(T)]
        put(m, (x, y), h / max(m.get_bounding_box().max.z - m.get_bounding_box().min.z, 1.0), -25.0)
    log(u"trees %s: %d beside the ends of the building, none before it (additions)" % (N6_VIEW, len(P)))
    return [(x, y) for x, y, _h in P]


def lab_things():
    """I10: additions, not in Archicad: boxes, folders and sample jars on the low cupboards under the back window, in a loose row;
    sample trays, jars and notebooks on the free parts of the bench tops (0.90 m), never on a sink"""
    rnd, X = random.Random(1010), {}
    cube, cyl = (EAL.load_asset("/Engine/BasicShapes/" + q) for q in ("Cube", "Cylinder"))

    def add(kind, role, x, y, z, w, d, h, yaw=0.0):          # x, y = middle, z = underside, metres
        X.setdefault((kind, role), []).append(unreal.Transform(unreal.Vector(x * 100, -y * 100, (z + h / 2) * 100), unreal.Rotator(roll=0, pitch=0, yaw=yaw), unreal.Vector(w, d, h)))
    x, end = 102.95, 108.65                                  # tops of the ten low cupboards under the back window: 0.90 m high, 0.62 m deep (build 4 of the export); things stay low, the window stays free
    while x < end - 0.40:
        q = rnd.random()
        if q < 0.30:                                         # a gap
            x += rnd.uniform(0.25, 0.60)
        elif q < 0.50:                                       # one or two storage boxes
            for _ in range(rnd.randint(1, 2)):
                w = rnd.uniform(0.26, 0.34)
                if x + w < end:
                    add("cube", rnd.choice(("book7", "book4", "book6")), x + w / 2, 47.24, 0.902, w - 0.01, 0.30, rnd.uniform(0.13, 0.19))
                    x += w + 0.02
        elif q < 0.72:                                       # a short row of folders
            role = rnd.choice(("book5", "book1", "book3", "book0"))
            for _ in range(rnd.randint(4, 7)):
                add("cube", role, x + 0.03, 47.28, 0.902, 0.055, 0.25, 0.27)
                x += 0.06
            x += 0.08
        else:                                                # sample jars
            for _ in range(rnd.randint(3, 6)):
                h = rnd.uniform(0.10, 0.17)
                add("cyl", rnd.choice(("book2", "book6", "ceramic")), x + 0.05, rnd.uniform(47.05, 47.25), 0.902, 0.085, 0.085, h)
                x += 0.12
            x += 0.05
    n = 0
    for y, side in ((38.24, -1), (39.24, 1), (41.56, -1), (42.55, 1)):      # middle of the bench top, side people work on
        for k in range(4):
            for x0 in (103.05 + 1.4 * k, 103.98 + 1.4 * k):  # left and right of the sink
                q = rnd.random()
                if q < 0.40:
                    continue
                n += 1
                if q < 0.60:                                 # an open notebook
                    add("cube", "book_page", x0, y + side * 0.12, 0.902, 0.30, 0.21, 0.012, rnd.uniform(-12, 12))
                elif q < 0.80:                               # a tray with six soil samples
                    add("cube", "ceramic", x0, y + side * 0.08, 0.902, 0.32, 0.22, 0.02)
                    for i in range(6):
                        add("cyl", rnd.choice(("book0", "book2", "book6")), x0 - 0.10 + 0.10 * (i % 3), y + side * 0.08 - 0.05 + 0.10 * (i // 3), 0.922, 0.065, 0.065, 0.03)
                else:                                        # jars
                    for i in range(3):
                        h = rnd.uniform(0.10, 0.16)
                        add("cyl", rnd.choice(("book2", "book6", "ceramic")), x0 - 0.10 + 0.10 * i, y, 0.902, 0.08, 0.08, h)
                        add("cyl", "dark", x0 - 0.10 + 0.10 * i, y, 0.902 + h, 0.083, 0.083, 0.015)
    for (kind, role), xf in X.items():
        scatter(cube if kind == "cube" else cyl, xf, "BGA_lab_%s_%s" % (kind, role)).get_component_by_class(unreal.InstancedStaticMeshComponent).set_material(0, mat(role))
    log(u"laboratory things (additions, not in Archicad): %d shapes on the low cupboards and at %d places on the benches" % (sum(len(v) for v in X.values()), n))


def life(J, key, C):
    _life(J, key, C)
    if N6_VIEW == "I10":
        lab_things()
    for x, y, f in BENCH.get(N6_VIEW, ()):
        a = spawn(unreal.StaticMeshActor, (x * 100, -y * 100, J["ground_z"] * 100 + 17), unreal.Rotator(roll=0, pitch=0, yaw=-f - 90.0), "BGA_env")
        c = a.get_component_by_class(unreal.StaticMeshComponent)
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        c.set_static_mesh(EAL.load_asset("/Engine/BasicShapes/Cube"))
        c.set_material(0, mat("timber"))
        a.set_actor_scale3d(unreal.Vector(1.8, 0.42, 0.50))                 # top 0.42 m over floor 0 = 0.46 m over the lawn
    if BENCH.get(N6_VIEW):
        log(u"timber benches: %d in the meadow (additions, not in Archicad)" % len(BENCH[N6_VIEW]))


def EXTRA_PLANTS(J, Q, put, rnd, out, dist):
    """planting in drifts between camera and building: a closed belt along the paving, loose groups in the meadow; the axis of the open way, the people and the near ground stay free"""
    if N6_VIEW not in ("C7", "C9", "C11", "I10"):
        return 0
    folk = json.load(open(os.path.join(IFC_DIR, KEY + "_people.json"), encoding="utf-8"))["views"].get(N6_VIEW, [])
    if Q:
        ex, ey, vx, vy, half = Q[0]
    else:                                                    # inside picture: its camera is not in the list of the outside cameras
        c = N6[N6_VIEW]
        ex, ey = c["pos"][:2]
        vl = math.hypot(c["to"][0] - ex, c["to"][1] - ey)
        vx, vy, half = (c["to"][0] - ex) / vl, (c["to"][1] - ey) / vl, math.degrees(math.atan(18.0 / c["lens"]))
    kinds = {}
    for name, D in (("shrub", SHRUBS), ("low", LOW)):
        kinds[name] = [(m, a, b, max(m.get_bounding_box().max.z - m.get_bounding_box().min.z, 1.0), m.get_bounding_box().min.z) for aid, (tint, a, b, _w) in D.items() for m in veg(aid, tint)
                       if not any(q in m.get_name().lower() for q in ("single", "dead", "seedling", "tiny"))]
    kinds["bush"] = [(m, 0.9, 1.7, h, lo) for m, h, lo in aras("bush")] or kinds["shrub"]
    y0, y1 = (51.0, 124.0) if N6_VIEW == "C11" else (16.0, 60.0) if N6_VIEW == "I10" else (-72.0, 24.4)
    n, count, y = 0, {}, y0
    while y < y1:
        x = 110.2 if N6_VIEW == "I10" else -12.0
        while x < (140.0 if N6_VIEW == "I10" else 126.0):
            p = (x + rnd.uniform(-0.28, 0.28), y + rnd.uniform(-0.28, 0.28))
            x += 0.6
            r = math.hypot(p[0] - ex, p[1] - ey)
            a = abs(math.degrees(math.atan2((p[0] - ex) * vy - (p[1] - ey) * vx, (p[0] - ex) * vx + (p[1] - ey) * vy)))
            if a > half + 5 or r < 4.0:
                continue
            f = 0.6 * vn(p[0], p[1], 8.0, 21) + 0.4 * vn(p[0], p[1], 2.6, 22)
            near_way = abs(p[0] - (strip_x(p[1]) if N6_VIEW in STRIP else WAY)) < {"C7": 2.4, "C9": 2.6}.get(N6_VIEW, 6.5) + 2.0 * vn(p[0], p[1], 5.0, 24)
            d = dist(p) if f > 0.30 else 0.0
            if d < 0.35 or near_way:
                continue
            if f < ((0.36 if d < 6.0 else 0.60) if N6_VIEW == "C11" else (0.40 if d < 6.0 else 0.50 if N6_VIEW == "C9" else 0.52)) or rnd.random() > 0.8:
                continue
            if any(math.hypot(p[0] - q["x"], p[1] - q["y"]) < 1.3 for q in folk) or any(math.hypot(p[0] - q[0], p[1] - q[1]) < 1.8 for q in BENCH.get(N6_VIEW, ())):
                continue
            t = vn(p[0], p[1], 5.0, 23)
            kind = "low" if t < 0.40 or r < 12 or d < 0.9 else "shrub" if t < 0.68 or d < 2.0 else "bush"
            if not kinds[kind]:
                continue
            m, h0, h1, h, lo = rnd.choice(kinds[kind])
            hh = min(rnd.uniform(h0, h1), (0.45 if r < 30 else 0.8 if r < 75 else 1.25) if N6_VIEW == "C9" else (0.45 if r < 35 else 0.9) if N6_VIEW == "C11" else 0.45 if r < 12 else 0.8 if r < 25 else 1.7)      # the building stays in sight
            s = hh * 100.0 / h
            put(m, p, s, -lo * s if kind == "bush" else 0.0, None, 1.0, None, tone_at(*p))
            count[kind] = count.get(kind, 0) + 1
            n += 1
        y += 0.6
    log(u"%splanting in drifts %s (additions, not in Archicad): %s" % ("" if n > 100 else "FLAG few plants, ", N6_VIEW, u", ".join("%d %s" % (v, k) for k, v in sorted(count.items()))))
    return n


def camera_row(key, view, v, J):
    r = _row(key, view, v, J)
    x, y, z = v["pos"]
    floor = 3.5 if z > 3.5 else 0.0
    log(u"camera data N6 %s: position %.2f, %.2f, %.2f m in the model = Archicad %.2f, %.2f; looks %.1f deg counter-clockwise from Archicad +x, level, picture shifted up by %.2f of its height; lens %.0f mm on 36 mm; eye %.2f m over the floor at +%.2f; place on the site not confirmed" % (
        view, x, y, z, x + J["offset"][0], y + J["offset"][1], math.degrees(math.atan2(v["to"][1] - y, v["to"][0] - x)) % 360, v.get("shift", 0), v["lens"], z - floor, floor))
    for i in (8, 9, 10, 11, 12, 13):
        r[i] = "place not confirmed"
    return r
