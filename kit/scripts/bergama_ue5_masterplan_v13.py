# -*- coding: utf-8 -*-
"""v13, 25 Dec 2026: car bridges with grey asphalt and a dashed centre line, every second real tree mirrored.  Bergama: the whole proposal site with the three buildings in one Unreal scene, seen from the air along the stream.  v11, 25 Dec 2026

v11: sun of 15 Nov about 14:00 (30 degrees high) instead of 16:36: at 16:36 all folds of the hub roof get the same light (spread 3 %), at 14:00 about 20 %; lighter water, paler town, one tone for the ground of the surroundings, groups on the squares

v10: a little more sky in the water, some more people on the squares

v9: town a little paler and neutral warm grey; no slab joints (from more than 100 m they turned into a coarse stripe pattern); copies of the ground 0.25 and 0.6 m lower and as far aside, so that they really lie under the gaps

v8: town darker; streets beside the park warmer and darker than the paving, cycle path a step softer; a second copy of the ground of the surroundings 0.5 m lower closes its narrow gaps
    (the sky showed through as pale blue lines); people mostly on promenade, paths and decks, few on the large squares

v6 (after colour test 2; site file river5, key siteair5): the difference comes from the light too: the sun falls on the park and the stream, the town lies under a soft cloud shadow (tiles outside the picture,
    between the sun and every place that is not project ground or water; CLOUD; drawing choice, not weather data); clear light blue sky; the plain ground outside the model turns step by step into the sky tone at the horizon (haze_ground); warm light paving,
    cycle path EAC6AC stronger than the paving beside it; water less flat; greens of the trees further apart

v5: hills and ground darker, in three close tones by slope; clear light blue sky with few soft clouds; warm paving, cycle path in the plan colour; lawn less neon, more greens

v4 (Aras: "the area that we work on needs to bright and eye glazing and the outside context area needs to be more muted"): project and surroundings have their own colours.
    Which is which comes from the layers of the site file (bergama_site_light_to_glb_v4.py), not from a drawn line. Colours are drawing choices. Calmer, paler sky photo.
    Unreal additions: three plaster tones and one roof tone for the town houses; the file gives them no colour of their own.

v3: the ground outside the model reaches the sky tone 2.5 km from its edge

v2: base script v1.93 (Unreal 5.8 and 5.9) (clean denoiser, 512 samples); site from the light export (bergama_site_light_to_glb_v5.py, key siteair5) with the town as plain volumes;
N6 is not drawn (the site file holds no volume of it); bushes only within 40 m of the water, one per place.

Built on bergama_ue5_render_v1_93.py (materials, sky, plants, render queue). Reads cached/bergama_ue5/ifc:
  siteair5_site_clean.glb, siteair5_site.json, siteair5_ground.json   (bergama_site_light_to_glb_v5.py)
  hub.glb, begum_paved.glb + .rooms.json                           (bergama_ifc_to_glb_v6.py)
Frame: the Archicad site file (survey = model + (30300, 31800)); heights above sea level. The buildings stand at PLACE / ROT of the render script (node context files).
Left out because it cannot be seen from the air: loose furniture, people, lamps, books, door handles, lawn blades. Reeds: a third of the stems.
Added, not in Archicad: bush groups on the green areas near the stream (counts in the log).
Added, not in Archicad and not survey data: the plain pale ground outside the site model; nothing stands on it.
"""
import os
BASE = os.path.join(os.path.dirname(os.path.abspath(SRC if "SRC" in globals() else __file__)), "bergama_ue5_render_v1_93.py")
os.environ["BGA_NORUN"] = "1"
exec(compile(open(BASE, encoding="utf-8").read(), BASE, "exec"), globals())

ZERO, SITE = (30300.0, 31800.0), "siteair5"
BUILD = ("hub", "begum_paved")
NEAR_FAR = (0x86, 0x86, 0x80), (0x84, 0x9F, 0xBD)            # v3: far tone from the sky just above the horizon in test34, so that no line is left; plain ground outside the site model (bergama_site_light_to_glb_v3.py, NOT survey data): pale neutral, fading to the haze tone of the horizon
for i_ in range(16):
    MAT["around%02d" % i_] = (None, "%02X%02X%02X" % tuple(round(a + (b - a) * i_ / 15) for a, b in zip(*NEAR_FAR)), 1.0, 1.0, 0.95, 0.0, 0, 0.0)
    CONTRAST["around%02d" % i_], JOINT["around%02d" % i_] = 1.0, (0.0, 0.0)
    SITE_RULES.insert(0, (r"Around", r"model %02d" % i_, "around%02d" % i_))
# v4: surroundings, muted and without green: colour, share of the scan's pattern
for r_, scan_, hx_, con_ in (("ctx_ground1", "concrete_floor_worn_001", "B0AAA0", 0.25), ("ctx_ground2", "concrete_floor_worn_001", "A49E94", 0.25), ("ctx_ground3", "concrete_floor_worn_001", "979186", 0.25),
                             ("ctx_road", "concrete_floor_worn_001", "8E8A83", 0.25), ("ctx_stone", "concrete_floor_worn_001", "A29C92", 0.4),
                             ("town_a", "painted_plaster_wall", "ACA79F", 0.4), ("town_b", "painted_plaster_wall", "B4AFA7", 0.4), ("town_c", "painted_plaster_wall", "BCB7AF", 0.4), ("town_roof", None, "9F9389", 1.0), ("heritage", "painted_plaster_wall", "9C6F63", 0.6)):      # heritage: muted red as in the plan of 25 Dec
    MAT[r_], CONTRAST[r_], JOINT[r_] = (scan_, hx_, 0.92 if scan_ else 1.0, 3.0, 1.0 if scan_ else 0.9, 0.3 if scan_ else 0.0, 0, 0.0), con_, (0.0, 0.0)
for q_ in ((r"TerrainContext", r".*", "ctx_road"), (r"TerrainContext", r"bridge stone|terrace", "ctx_stone"), (r"TerrainContext", r"slope 1|grass", "ctx_ground1"), (r"TerrainContext", r"slope 2", "ctx_ground2"), (r"TerrainContext", r"slope 3", "ctx_ground3"), (r"Streets|Stairs", r".*", "ctx_stone"),
           (r"Buildings", r"town plaster a", "town_a"), (r"Buildings", r"town plaster b", "town_b"), (r"Buildings", r"town plaster c", "town_c"), (r"Buildings", r"town roof", "town_roof"), (r"Buildings", r"heritage red", "heritage")):
    SITE_RULES.insert(0, q_)
# v4: project: warm plaster, timber and paving (light but not burnt out), fresh lawn; cycle path = Aras's new plan colour EAC6AC
for r_, hx_, amt_ in (("plaster", "EFE4D3", 0.88), ("paint", "EFE4D3", 0.88), ("facet", "F1E8DA", 1.0), ("timber", "D6A56C", 0.80), ("soffit", "D6A870", 0.85), ("deck", "C4935F", 0.80), ("quay", "EFE0C2", 0.95),
                      ("pavers", "EBDCBE", 0.92), ("terrace", "EBDCC0", 0.88), ("concrete", "D3C9BA", 0.80), ("path", "D8C7A8", 0.80), ("cycle", "EABD9C", 1.0), ("asphalt", "ABA59C", 0.90), ("lawn", "98B062", 0.80), ("ground", "9DAE6A", 0.80)):
    MAT[r_] = (MAT[r_][0], hx_, amt_) + tuple(MAT[r_][3:])
WATER, WATER_CLEAR, WATER_DEEP, WATER_REF = ("3C7F8E", "9CCFCD", "E2F2F3"), 0.12, 0.80, 0.22      # v7: darker body where the water is deep, clearer at the edges
WAVE = 0.5                                                   # v7: calmer surface, more of the sky mirrored
TONES += [((1.10, 1.30, 0.80), 0.18), ((1.95, 1.72, 0.78), 0.18), ((0.62, 0.98, 0.78), 0.22), ((1.75, 1.60, 1.75), 0.92), ((1.50, 1.38, 1.50), 0.92)]      # 4 - 6 project greens, 7 - 8 pale grey-green
BACK["soft"] = ("kloofendal_calm2_puresky", (0.75, 1.07, 1.40), 1.28)      # bergama_sky_calm_v2.py: the same photo, calmer and paler
# v7: surroundings darker and quieter (their shade comes from the cloud shadow, but the sky light alone kept them brighter than the park); project paving clearly warm, cycle path with more colour
TOWN = 0.88                                                  # drawing choice, share of the v6 colour values
for r_ in ("ctx_ground1", "ctx_ground2", "ctx_ground3", "ctx_road", "ctx_stone", "town_a", "town_b", "town_c", "town_roof"):
    MAT[r_] = (MAT[r_][0], "".join("%02X" % round(int(MAT[r_][1][q:q + 2], 16) * TOWN * k_) for q, k_ in ((0, 0.98), (2, 1.0), (4, 1.045)))) + tuple(MAT[r_][2:])
for r_, hx_ in (("quay", "F2D5A4"), ("pavers", "EFD1A0"), ("terrace", "EFD3A8"), ("path", "DDBF8C"), ("cycle", "DD9F78"), ("asphalt", "9A8C79")):      # cycle: colour of the material; in the light of the picture it nears EAC6AC
    MAT[r_] = (MAT[r_][0], hx_, 1.0) + tuple(MAT[r_][3:])
for r_ in ("ctx_ground2", "ctx_ground3"):                    # v11: one tone, the many small faces of the existing ground no longer show
    MAT[r_] = MAT["ctx_ground1"]
SITE_RULES.insert(0, (r"Proposal", r"play rubber", "cycle"))
SITE_RULES.insert(0, (r"Stairs", r"granite gray", "kerb"))
MAT["bridge_road"] = ("concrete_floor_worn_001", "77756F", 0.92, 3.0, 1.0, 0.3, 0, 0.0)      # v13: car bridges: grey asphalt, a little darker than the paving
CONTRAST["bridge_road"], JOINT["bridge_road"] = 0.25, (0.0, 0.0)
MAT["road_line"] = (None, "F4F2EC", 1.0, 1.0, 0.9, 0.0, 0, 0.0)
CONTRAST["road_line"], JOINT["road_line"] = 1.0, (0.0, 0.0)


HIGH_SUN = 30.0                                             # v11: degrees; the light picture gets its soft sun there, the photo's own low sun is calmed to sky brightness
LOOKS["soft"].update(elev=HIGH_SUN, sun_share=0.53)          # own share = own light picture in the cache
_src = open(SRC, encoding="utf-8").read()
_a = _src.index("def pale_hdr(")
_t = _src[_a:_src.index("\ndef ", _a + 10)].replace("if y > 12 * mid or y <= 0:", "if y <= 0:").replace("mid * (y / mid) ** 0.45 if 0 < y <= 12 * mid else y ", "mid * (min(y, 12 * mid) / mid) ** 0.45 if y > 0 else y ")
exec(compile(_t.replace("def pale_hdr(", "def _pale_high("), "pale_high", "exec"), globals())
pale_hdr = lambda src, dst, share, sun=0.0, az=0.0, el=0.0: _pale_high(src, dst, share, sun, az, HIGH_SUN)
CLOUD = {"share": 0.95, "tile": 20.0, "keep": 45.0}         # share of the town blocks that get a tile, tile size, sunny strip round project ground and water (m)
HORIZON = (0.918, 0.978, 1.17)                             # kloofendal_calm2 just above its horizon against its median (measured in the 1k file, the same in every direction within 3 %)
NEAR_WATER = 40.0                                           # m: bushes added only this close to the water (drawing choice)
VIEW = {}                                                   # name -> pos (x, y, z above sea), to (x, y, z), lens; filled by the job file


def under_ground():
    """the same meshes of the existing ground once more, 0.5 m lower: closes the gaps between their pieces; seen only through them"""
    n = 0
    for a, low_ in [(q, w) for q in actors("BGA_site") for w in (25.0, 60.0)]:
        if "TerrainContext" not in a.get_actor_label() or "ground_slope" not in a.get_actor_label().replace(" ", "_").replace("-", "_"):
            continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            p, m = c.get_world_location(), c.get_editor_property("static_mesh")
            if not m:
                continue
            b = spawn(unreal.StaticMeshActor, (p.x + low_, p.y + low_, p.z - low_), c.get_world_rotation(), "BGA_env").get_component_by_class(unreal.StaticMeshComponent)
            b.set_mobility(unreal.ComponentMobility.MOVABLE)
            b.set_static_mesh(m)
            b.set_world_scale3d(c.get_world_scale())
            b.set_material(0, c.get_material(0))
            b.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
            n += 1
    log(u"%sground of the surroundings, copies 0.25 and 0.6 m lower and as far aside: %d meshes" % ("" if n else "FLAG ", n))


def bridge_lines():
    """v13: grey asphalt on the car bridges, 0.3 m free at each edge, and a dashed white centre line (3 m line, 3 m gap, 0.15 m wide: drawing choice), along the slabs of the site file (bridge_lines_v1.py); footbridges keep their stone"""
    road, dash = [], []
    B_ = json.load(open(os.path.join(IFC_DIR, "bridge_lines.json")))

    def box(a, b, yaw, wide, up, to):
        d = math.dist(a[:3], b[:3])
        to.append(unreal.Transform(unreal.Vector((a[0] + b[0]) * 50, -(a[1] + b[1]) * 50, (a[2] + b[2]) * 50 + up), unreal.Rotator(roll=0, pitch=math.degrees(math.asin((b[2] - a[2]) / d)), yaw=-yaw), unreal.Vector(d + (0.04 if wide > 1 else 0), wide, 0.03)))
    for q in B_:
        P = q["p"]
        for a, b in zip(P, P[1:]):
            if min(a[3], b[3]) > 1.5:
                box(a, b, q["yaw"], min(a[3], b[3]) - 0.6, 1.0, road)
        for i in range(2, len(P) - 5, 6):
            a, b = P[i], P[i + 3]
            box(a, b, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), 0.15, 3.0, dash)
    for xf, role in ((road, "bridge_road"), (dash, "road_line")):
        scatter(EAL.load_asset("/Engine/BasicShapes/Cube"), xf, "BGA_" + role).get_component_by_class(unreal.InstancedStaticMeshComponent).set_material(0, mat(role))
    log(u"car bridges: %d with asphalt, %d dashes" % (len(B_), len(dash)))

def place_building(key):
    """one building model at its survey place; tag BGA_b_<key>; imported once per file"""
    src, tag = os.path.join(IFC_DIR, key + ".glb"), "BGA_b_" + key
    mark = "src_%d_%d" % (os.path.getmtime(src), os.path.getsize(src))
    have = actors(tag)
    solid = [c for a in have for c in a.get_components_by_class(unreal.StaticMeshComponent)]
    if not (have and mark in [str(q) for q in have[0].get_editor_property("tags")] and all(c.get_editor_property("static_mesh") for c in solid)):
        for a in have:
            EAS.destroy_actor(a)
        dest, before = "%s/Plan_%s_%d" % (GP, key, int(time.time())), set(a.get_path_name() for a in actors())
        pa = unreal.ImportAssetParameters()
        sp(pa, is_automated=True)
        if unreal.InterchangeManager.get_interchange_manager_scripted().import_scene(dest, unreal.InterchangeManager.create_source_data(src), pa) is False:
            raise RuntimeError(u"GLB import of %s failed" % src)
        have = [a for a in actors() if a.get_path_name() not in before]
        for a in have:
            a.set_editor_property("tags", [unreal.Name(tag), unreal.Name(mark)])
        EAL.save_directory(dest, only_if_is_dirty=False, recursive=True)
    off = json.load(open(os.path.join(IFC_DIR, key + ".rooms.json"), encoding="utf-8"))["offset"]
    th = math.radians(ROT[key])
    x = PLACE[key][0] - ZERO[0] + off[0] * math.cos(th) - off[1] * math.sin(th)
    y = PLACE[key][1] - ZERO[1] + off[0] * math.sin(th) + off[1] * math.cos(th)
    n = tri = gone = 0
    miss = set()
    for a in have:
        cls, _, sf = a.get_actor_label().partition("__")
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            sm = c.get_editor_property("static_mesh")
            if not sm:
                continue
            if cls.startswith("FURN") or cls == "SITE":       # loose furniture and the paved strip of the building file
                EAS.destroy_actor(a)
                gone += 1
                break
            nanite_off(sm)
            role = next((r for cp, spat, r in RULES if re.match(cp + "$", cls) and re.search(spat, sf.lower().replace("_", " "))), None)
            if role is None:
                miss.add(a.get_actor_label())
            c.set_material(0, mat(role or "plaster", two=cls == "OBJECT"))
            a.set_actor_location_and_rotation(unreal.Vector(x * 100, -y * 100, PLACE[key][2] * 100), unreal.Rotator(roll=0, pitch=0, yaw=-ROT[key]), False, True)
            n += 1
            tri += sm.get_num_triangles(0)
    log(u"building %s: %d meshes, %d triangles, at site file %.1f, %.1f, floor %.2f m, turned %.3f deg; %d furniture / strip meshes left out%s" % (
        key, n, tri, x, y, PLACE[key][2], ROT[key], gone, u" (place provisional)" if key.startswith("n6") else ""))
    if miss:
        log(u"FLAG %s: surfaces without a rule, given plaster: %s" % (key, u", ".join(sorted(miss))))
    return x, y


def planting():
    gr = GRD[0] = Ground(SITE)
    X, rnd = {}, random.Random(41)
    T, reeds = [m for a in TREE_IDS for m in veg(a, LEAF_TINT)], set(w[0].get_name() for w in aras("reed"))

    side_ = {True: 0, False: 0}

    def name_at(p):
        i, j = int((p[0] - gr.x0) / gr.c), int((p[1] - gr.y0) / gr.c)
        return gr.names[gr.k[i][j]] if 0 <= i < gr.n and 0 <= j < gr.n and gr.k[i][j] >= 0 else "(context)"

    def put(m, p, s, dz=0.0, z=None, w=1.0, yaw=None, tone=0):
        if m.get_name() in reeds and rnd.random() > 0.33:
            return
        if z is None:
            z = gr.at(p)[0]
        if z is None:
            return
        a, b = math.radians(rnd.uniform(0, 360) if yaw is None else yaw), m.get_bounding_box()
        c = ((b.min.x + b.max.x) / 2, (b.min.y + b.max.y) / 2)
        out_ = "(context)" in name_at(p)                     # v4: on existing ground = surroundings
        side_[out_] += 1
        tone = 7 + tone % 2 if out_ else 4 + tone % 3
        ox, oy = c if max(abs(c[0]), abs(c[1])) > 0.5 * max(b.max.x - b.min.x, b.max.y - b.min.y) else (0.0, 0.0)
        X.setdefault((m, tone), []).append(unreal.Transform(unreal.Vector(p[0] * 100 - (ox * math.cos(a) - oy * math.sin(a)) * s * w, -p[1] * 100 - (ox * math.sin(a) + oy * math.cos(a)) * s * w, z * 100 - 3 + dz),
                                                            unreal.Rotator(roll=0, pitch=0, yaw=math.degrees(a)), unreal.Vector(s * w, s * w * (-1 if m.get_name() in globals().get("REAL_H", {}) and not (ox or oy) and int(round(p[0] * 100) + round(p[1] * 100)) % 2 else 1), s)))      # v13: every second tree mirrored
    spots = []
    nt, no = site_plants(SITE, T, put, rnd, spots)
    # bush groups, 2 m cells, denser towards the water
    n, c = gr.n, gr.c
    green, wet = [bool(re.search(GRASSY, q.lower())) and "(context)" not in q for q in gr.names], ["water" in q.lower() for q in gr.names]
    far, ring = {(i, j): 0.0 for i in range(n) for j in range(n) if gr.k[i][j] >= 0 and wet[gr.k[i][j]]}, []
    ring = list(far)
    for step in range(1, int(NEAR_WATER / c)):
        nxt = []
        for i, j in ring:
            for q in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if q not in far and 0 <= q[0] < n and 0 <= q[1] < n:
                    far[q] = step * c
                    nxt.append(q)
        ring = nxt
    S = [w for w in aras("bush")] + [(m, m.get_bounding_box().max.z - m.get_bounding_box().min.z, m.get_bounding_box().min.z) for a_, v in SHRUBS.items() for m in veg(a_, v[0])]
    nb = 0
    ok = lambda i, j: 0 <= i < n and 0 <= j < n and gr.k[i][j] >= 0 and green[gr.k[i][j]]
    for (i, j), dw in sorted(far.items()):
        x, y = gr.x0 + (i + 0.5) * c, gr.y0 + (j + 0.5) * c
        if dw <= 0 or not S or 0.65 * vn(x, y, 14.0, 1) + 0.35 * vn(x, y, 6.0, 2) < (0.42 if dw < 25 else 0.52) or not all(ok(i + a, j + b) for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))):
            continue
        for _ in range(1):
            m, hm, lo = rnd.choice(S)
            h = rnd.uniform(0.7, 2.2) * 100 / hm
            put(m, (x + rnd.uniform(-1, 1), y + rnd.uniform(-1, 1)), h, -lo * h, tone=tone_at(x, y))
            nb += 1
    for (m, tone), xf in X.items():
        a = scatter(m, xf, "BGA_%s_%d" % (m.get_name(), tone))
        if tone:
            q = a.get_component_by_class(unreal.InstancedStaticMeshComponent)
            for i in range(q.get_num_materials()):
                q.set_material(i, toned(m.get_material(i), tone))
    log(u"plants on project ground %d, on existing ground (muted) %d" % (side_[False], side_[True]))
    log(u"planting: %d trees and %d shrubs / reed clumps of the site file, %d bushes added; %d instances of %d models" % (nt, no, nb, sum(len(v) for v in X.values()), len(X)))


CROWD = {"walk": 140, "groups": 26, "reach": 750.0}          # v7: people (addition, not in Archicad): single walkers and pairs, standing groups on decks and terraces, distance from the camera (m)


def crowd():
    """people on the project's own paving, paths, decks and terraces; at least one cell (2 m) from every edge; walkers follow the run of the paving"""
    gr, rnd, cam = GRD[0], random.Random(77), next(iter(VIEW.values()))["pos"]
    walk_ = [m for m in (person(q) for q in ("rb_walk_f01", "rb_walk_f02", "rb_walk_m01", "rb_walk_m02", "rb_child_walk_f01")) if m]
    stand_ = [m for m in (person(q) for q in ("rb_stand_f01", "rb_stand_f03", "rb_stand_m01")) if m]
    if not walk_ or not stand_:
        log(u"FLAG crowd: figures missing, none set")
        return
    kind = [None if "(context)" in q or "Town" in q else "w" if re.search(r"quay|park path|Stonework", q) else "s" if re.search(r"timber deck|terrace", q) else None for q in gr.names]
    K = lambda i, j: kind[gr.k[i][j]] if 0 <= i < gr.n and 0 <= j < gr.n and gr.k[i][j] >= 0 else None
    C, X, taken = {"w": [], "s": []}, {}, []
    for i in range(1, gr.n - 1):
        for j in range(1, gr.n - 1):
            k = K(i, j)
            if k and math.hypot(gr.x0 + (i + 0.5) * gr.c - cam[0], gr.y0 + (j + 0.5) * gr.c - cam[1]) < CROWD["reach"] and all(K(i + a, j + b) == k for a in (-1, 0, 1) for b in (-1, 0, 1)):
                C[k].append((i, j))

    def put(m, x, y, face):
        z = gr.at((x, y))[0]
        if z is not None and z > -900:
            X.setdefault(m, []).append(unreal.Transform(unreal.Vector(x * 100, -y * 100, z * 100), unreal.Rotator(roll=0, pitch=0, yaw=-face - 90.0), unreal.Vector(1, 1, 1)))
            return 1
        return 0
    wide = [(i, j) for i, j in C["w"] if math.hypot(gr.x0 + (i + 0.5) * gr.c - cam[0], gr.y0 + (j + 0.5) * gr.c - cam[1]) < 300 and all(K(i + a, j + b) == "w" for a in (-3, 0, 3) for b in (-3, 0, 3))]      # v11: squares
    n = g = 0
    for _ in range(4 * CROWD["walk"] if C["w"] else 0):
        if n >= CROWD["walk"]:
            break
        i, j = rnd.choice(C["w"])
        x, y = gr.x0 + (i + 0.5) * gr.c, gr.y0 + (j + 0.5) * gr.c
        if any(math.hypot(x - a, y - b) < 5 for a, b in taken):
            continue
        if all(K(i + a, j + b) == "w" for a in (-4, 0, 4) for b in (-4, 0, 4)) and rnd.random() < 0.55:      # v8: more than 16 m wide = a square
            continue
        taken.append((x, y))
        N = [(a, b) for a in range(-8, 9) for b in range(-8, 9) if K(i + a, j + b) == "w"]
        r = 0.5 * math.degrees(math.atan2(2.0 * sum(a * b for a, b in N), sum(a * a - b * b for a, b in N))) + rnd.choice((0, 180)) + rnd.uniform(-12, 12)
        n += put(rnd.choice(walk_), x, y, r)
        if rnd.random() < 0.35:
            n += put(rnd.choice(walk_), x - 0.8 * math.sin(math.radians(r)), y + 0.8 * math.cos(math.radians(r)), r)
    for _ in range(400 if C["s"] else 0):
        i, j = rnd.choice(wide if wide and rnd.random() < 0.45 else C["s"])
        x, y = gr.x0 + (i + 0.5) * gr.c, gr.y0 + (j + 0.5) * gr.c
        if g >= CROWD["groups"] or any(math.hypot(x - a, y - b) < 14 for a, b in taken):
            continue
        taken.append((x, y))
        m, r0 = rnd.randint(2, 4), rnd.uniform(0, 360)
        for q in range(m):
            r = math.radians(r0 + 360.0 / m * q)
            n += put(rnd.choice(stand_), x + 0.8 * math.cos(r), y + 0.8 * math.sin(r), math.degrees(r) + 180.0)
        g += 1
    for m, xf in X.items():
        scatter(m, xf, "BGA_crowd_" + m.get_name())
    log(u"people: %d figures, %d of the groups on decks and terraces, within %.0f m of the camera; Microsoft Rocketbox (MIT), additions in Unreal, not in Archicad" % (n, g, CROWD["reach"]))
    if not n:
        log(u"FLAG crowd: no place found")


def cloud_shadow(look):
    """thin tiles outside the picture between the low sun and the surroundings; each stands on the sun ray of its block, as near as the picture allows: the sun is 5 degrees wide, so a far
    tile gives a soft shadow. Calculated for view A4: 94 % of the sun reaches the project, 46 % the town"""
    gr, el, rnd = GRD[0], math.radians(LOOKS[look]["elev"]), random.Random(9)
    s, k, t = int(CLOUD["tile"] / gr.c), int(CLOUD["keep"] / CLOUD["tile"]), CLOUD["tile"]
    m = gr.n // s
    ours = ["(context)" not in q for q in gr.names]
    own = {(i, j) for i in range(m) for j in range(m) if any(gr.k[i * s + a][j * s + b] >= 0 and ours[gr.k[i * s + a][j * s + b]] for a in range(s) for b in range(s))}
    lit = {(i + a, j + b) for i, j in own for a in range(-k, k + 1) for b in range(-k, k + 1) if math.hypot(a, b) * t <= CLOUD["keep"]}
    ux, uy, eyes, xf, stay = math.sin(SUN["az"]), math.cos(SUN["az"]), [], [], 0
    for c in VIEW.values():
        eyes.append((c["pos"][0], c["pos"][1], math.atan2(c["to"][1] - c["pos"][1], c["to"][0] - c["pos"][0]), math.atan(18.0 / c["lens"]) + math.radians(3)))
    inside_ = lambda x, y: any(abs((math.atan2(y - ey, x - ex) - h + math.pi) % (2 * math.pi) - math.pi) < half or math.hypot(x - ex, y - ey) < 60 for ex, ey, h, half in eyes)
    for i in range(m):
        for j in range(m):
            x, y = gr.x0 + (i + 0.5) * s * gr.c, gr.y0 + (j + 0.5) * s * gr.c
            z = gr.at((x, y))[0]
            if (i, j) in lit or z is None or z < -900 or rnd.random() > CLOUD["share"]:
                continue
            d = next((q for q in range(100, 2600, 50) if not inside_(x + q * ux, y + q * uy)), None)
            if d is None:
                stay += 1
                continue
            d *= 1.05
            xf.append(unreal.Transform(unreal.Vector((x + d * ux) * 100, -(y + d * uy) * 100, (z + d * math.tan(el)) * 100), unreal.Rotator(roll=0, pitch=0, yaw=0), unreal.Vector(t, t, 0.5)))
    if xf:
        a = scatter(EAL.load_asset("/Engine/BasicShapes/Cube"), xf, "BGA_cloud")
        a.get_component_by_class(unreal.InstancedStaticMeshComponent).set_material(0, mat("kerb"))
    log(u"cloud shadow: %d tiles, %d blocks with project ground or water, %d with the strip round them (drawing choice)" % (len(xf), len(own), len(lit)))
    if stay or not xf:
        log(u"FLAG cloud shadow: %d tiles set, %d blocks stay in the sun because their tile would stand in the picture" % (len(xf), stay))


def haze_ground():
    """v6: ring by ring the plain ground outside the model takes the tone of the sky just above the horizon; the last ring has it fully, so no line is left"""
    m, fresh = new_mat("M_HazeGround1")
    if fresh:
        E = lambda cls, y, n, v: sp(ML.create_material_expression(m, cls, -500, y), parameter_name=n, default_value=v)
        c, e = (E(unreal.MaterialExpressionVectorParameter, y, n, unreal.LinearColor(0, 0, 0, 1)) for y, n in ((0, "Tint"), (300, "Glow")))
        r = E(unreal.MaterialExpressionScalarParameter, 600, "Zero", 0.0)
        ok = [ML.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR), ML.connect_material_property(e, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR),
              ML.connect_material_property(r, "", unreal.MaterialProperty.MP_SPECULAR)]
        if not all(ok):
            log(u"FLAG haze material: connections %s" % ok)
        sp(m, two_sided=True)
        ML.recompile_material(m)
        EAL.save_loaded_asset(m)
    sky_ = next((c.get_material(0) for a in actors("BGA_rig") for c in a.get_components_by_class(unreal.StaticMeshComponent) if c.get_material(0) and c.get_material(0).get_name().startswith("MI_Sky")), None)
    if sky_ is None:
        log(u"FLAG haze: no sky found, far ground keeps its plain colours")
        return
    v = lambda n: ML.get_material_instance_scalar_parameter_value(sky_, n)
    w, y = ML.get_material_instance_vector_parameter_value(sky_, "SkyTint"), 0.2126 * HORIZON[0] + 0.7152 * HORIZON[1] + 0.0722 * HORIZON[2]
    g = [h * q * v("Gain") * v("SkyLevel") / (1.0 + y / 9.0) for h, q in zip(HORIZON, (w.r, w.g, w.b))]      # same sum as in sky_master
    n = 0
    for a in actors("BGA_site"):
        q = re.search(r"Outside.the.model.(\d+)", a.get_actor_label())
        if not q:
            continue
        i = int(q.group(1))
        k = max(0.0, (i - 4) / 11.0) ** 1.3
        c = lin(MAT["around%02d" % min(i, 15)][1])
        p = "MI_haze_%02d" % i
        mi = EAL.load_asset(GP + "/MI/" + p) if EAL.does_asset_exist(GP + "/MI/" + p) else AT.create_asset(p, GP + "/MI", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        ML.set_material_instance_parent(mi, m)
        ML.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(c.r * (1 - k), c.g * (1 - k), c.b * (1 - k), 1))
        ML.set_material_instance_vector_parameter_value(mi, "Glow", unreal.LinearColor(g[0] * k, g[1] * k, g[2] * k, 1))
        ML.update_material_instance(mi)
        for u in a.get_components_by_class(unreal.StaticMeshComponent):
            u.set_material(0, mi)
            n += 1
    log(u"haze: %d rings of the plain outer ground turn into the sky tone %.0f, %.0f, %.0f cd/m2" % ((n,) + tuple(g)))
    if not n:
        log(u"FLAG haze: no ring of the outer ground found")


def plan(look="soft"):
    t0 = time.time()
    del LOG[:], PASSES[:], CAM_ROWS[:]
    unreal._bga_busy = True
    CFG.update(key=SITE, side="out", look=look)
    for r_ in ("quay", "pavers", "terrace", "paving"):
        JOINT[r_] = (0.0, 0.0)
    CAMS[SITE] = VIEW                                       # v2: the render queue reads the camera rows here
    lv = GP + "/B_plan"
    if EAL.does_asset_exist(lv):
        LES.load_level(lv)
    else:
        LES.new_level(lv)
    for q in ("BGA_rig", "BGA_room", "BGA_cam", "BGA_env"):
        for a in actors(q):
            EAS.destroy_actor(a)
    CFG["site"] = import_site(SITE)
    if not CFG["site"]:
        raise RuntimeError(u"no site model")
    log(u"site model: %d triangles" % sum(c.get_editor_property("static_mesh").get_num_triangles(0) for a in actors("BGA_site") for c in a.get_components_by_class(unreal.StaticMeshComponent) if c.get_editor_property("static_mesh")))
    for k in BUILD:
        place_building(k)
    sky(look, 5000.0)
    post(5000.0)
    haze_ground()
    under_ground()
    bridge_lines()
    planting()
    crowd()
    cloud_shadow(look)
    W, H = CFG["px"], CFG["py"]
    jobs = []
    for v, c in VIEW.items():
        cam = camera(SITE, v, dict(c, to=c["to"][:2]), W, H, LOOKS[look]["ev1"] + c.get("ev", 0.0))
        p, q = c["pos"], c["to"]
        cam.set_actor_rotation(unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(q[2] - p[2], math.hypot(q[0] - p[0], q[1] - p[1]))), yaw=math.degrees(math.atan2(-(q[1] - p[1]), q[0] - p[0]))), False)
        jobs.append((SITE, v, make_seq("S_%s_%s" % (SITE, v), cam), lv))
    LES.save_current_level()
    render(jobs, look, t0)
