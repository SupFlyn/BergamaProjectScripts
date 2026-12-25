# -*- coding: utf-8 -*-
"""Bergama: the whole proposal site with the three buildings in one Unreal scene, seen from the air along the stream.  v4, 25 Dec 2026

v4 (Aras: "the area that we work on needs to bright and eye glazing and the outside context area needs to be more muted"): project and surroundings have their own colours.
    Which is which comes from the layers of the site file (bergama_site_light_to_glb_v4.py), not from a drawn line. Colours are drawing choices. Calmer, paler sky photo.
    Unreal additions: three plaster tones and one roof tone for the town houses; the file gives them no colour of their own.

v3: the ground outside the model reaches the sky tone 2.5 km from its edge

v2: base script v1.92 (clean denoiser, 512 samples); site from the light export (bergama_site_light_to_glb_v4.py, key siteair3) with the town as plain volumes;
N6 is not drawn (the site file holds no volume of it); bushes only within 40 m of the water, one per place.

Built on bergama_ue5_render_v1_92.py (materials, sky, plants, render queue). Reads cached/bergama_ue5/ifc:
  siteair3_site_clean.glb, siteair3_site.json, siteair3_ground.json   (bergama_site_light_to_glb_v4.py)
  hub.glb, begum_paved.glb + .rooms.json                           (bergama_ifc_to_glb_v6.py)
Frame: the Archicad site file (survey = model + (30300, 31800)); heights above sea level. The buildings stand at PLACE / ROT of the render script (node context files).
Left out because it cannot be seen from the air: loose furniture, people, lamps, books, door handles, lawn blades. Reeds: a third of the stems.
Added, not in Archicad: bush groups on the green areas near the stream (counts in the log).
Added, not in Archicad and not survey data: the plain pale ground outside the site model; nothing stands on it.
"""
import os
BASE = os.path.join(os.path.dirname(os.path.abspath(SRC if "SRC" in globals() else __file__)), "bergama_ue5_render_v1_92.py")
os.environ["BGA_NORUN"] = "1"
exec(compile(open(BASE, encoding="utf-8").read(), BASE, "exec"), globals())

ZERO, SITE = (30300.0, 31800.0), "siteair3"
BUILD = ("hub", "begum_paved")
NEAR_FAR = (0xC9, 0xC4, 0xBB), (0x96, 0xA9, 0xBE)            # v3: far tone from the sky just above the horizon in test34, so that no line is left; plain ground outside the site model (bergama_site_light_to_glb_v3.py, NOT survey data): pale neutral, fading to the haze tone of the horizon
for i_ in range(16):
    MAT["around%02d" % i_] = (None, "%02X%02X%02X" % tuple(round(a + (b - a) * i_ / 15) for a, b in zip(*NEAR_FAR)), 1.0, 1.0, 0.95, 0.0, 0, 0.0)
    CONTRAST["around%02d" % i_], JOINT["around%02d" % i_] = 1.0, (0.0, 0.0)
    SITE_RULES.insert(0, (r"Around", r"model %02d" % i_, "around%02d" % i_))
# v4: surroundings, muted and without green: colour, share of the scan's pattern
for r_, scan_, hx_, con_ in (("ctx_ground", "concrete_floor_worn_001", "C9C4BB", 0.25), ("ctx_road", "concrete_floor_worn_001", "B0ACA5", 0.25), ("ctx_stone", "concrete_floor_worn_001", "B9B3A9", 0.4),
                             ("town_a", "painted_plaster_wall", "B4AFA8", 0.4), ("town_b", "painted_plaster_wall", "BCB8B1", 0.4), ("town_c", "painted_plaster_wall", "C3BEB6", 0.4), ("town_roof", None, "AB9D91", 1.0), ("heritage", "painted_plaster_wall", "9C6F63", 0.6)):      # heritage: muted red as in the plan of 25 Dec
    MAT[r_], CONTRAST[r_], JOINT[r_] = (scan_, hx_, 0.92 if scan_ else 1.0, 3.0, 1.0 if scan_ else 0.9, 0.3 if scan_ else 0.0, 0, 0.0), con_, (0.0, 0.0)
for q_ in ((r"TerrainContext", r".*", "ctx_road"), (r"TerrainContext", r"bridge stone|terrace", "ctx_stone"), (r"TerrainContext", r"grass|ground", "ctx_ground"), (r"Streets|Stairs", r".*", "ctx_stone"),
           (r"Buildings", r"town plaster a", "town_a"), (r"Buildings", r"town plaster b", "town_b"), (r"Buildings", r"town plaster c", "town_c"), (r"Buildings", r"town roof", "town_roof"), (r"Buildings", r"heritage red", "heritage")):
    SITE_RULES.insert(0, q_)
# v4: project: warm plaster, timber and paving (light but not burnt out), fresh lawn; cycle path = Aras's new plan colour EAC6AC
for r_, hx_, amt_ in (("plaster", "EFE4D3", 0.88), ("paint", "EFE4D3", 0.88), ("facet", "F1E8DA", 1.0), ("timber", "D6A56C", 0.80), ("soffit", "D6A870", 0.85), ("deck", "C4935F", 0.80), ("quay", "E3D4BA", 0.95),
                      ("pavers", "D5C8B4", 0.90), ("terrace", "DACDB9", 0.85), ("concrete", "D3C9BA", 0.80), ("path", "D8C7A8", 0.80), ("cycle", "EAC6AC", 0.92), ("asphalt", "ABA59C", 0.90), ("lawn", "86AE50", 0.85), ("ground", "93AA58", 0.80)):
    MAT[r_] = (MAT[r_][0], hx_, amt_) + tuple(MAT[r_][3:])
WATER, WATER_CLEAR, WATER_DEEP, WATER_REF = ("2A8A92", "93D0CB", "C4E6E2"), 0.35, 0.90, 0.15
TONES += [((1.10, 1.45, 0.75), 0.10), ((1.75, 1.75, 0.65), 0.05), ((0.75, 1.30, 0.80), 0.10), ((1.75, 1.60, 1.75), 0.92), ((1.50, 1.38, 1.50), 0.92)]      # 4 - 6 project greens, 7 - 8 pale grey-green
BACK["soft"] = ("kloofendal_calm_puresky", (0.96, 1.02, 1.0), 1.45)      # bergama_sky_calm_v1.py: the same photo, calmer and paler
SITE_RULES.insert(0, (r"Proposal", r"play rubber", "cycle"))
SITE_RULES.insert(0, (r"Stairs", r"granite gray", "kerb"))
NEAR_WATER = 40.0                                           # m: bushes added only this close to the water (drawing choice)
VIEW = {}                                                   # name -> pos (x, y, z above sea), to (x, y, z), lens; filled by the job file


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
                                                            unreal.Rotator(roll=0, pitch=0, yaw=math.degrees(a)), unreal.Vector(s * w, s * w, s)))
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


def plan(look="soft"):
    t0 = time.time()
    del LOG[:], PASSES[:], CAM_ROWS[:]
    unreal._bga_busy = True
    CFG.update(key=SITE, side="out", look=look)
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
    planting()
    W, H = CFG["px"], CFG["py"]
    jobs = []
    for v, c in VIEW.items():
        cam = camera(SITE, v, dict(c, to=c["to"][:2]), W, H, LOOKS[look]["ev1"] + c.get("ev", 0.0))
        p, q = c["pos"], c["to"]
        cam.set_actor_rotation(unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(q[2] - p[2], math.hypot(q[0] - p[0], q[1] - p[1]))), yaw=math.degrees(math.atan2(-(q[1] - p[1]), q[0] - p[0]))), False)
        jobs.append((SITE, v, make_seq("S_%s_%s" % (SITE, v), cam), lv))
    LES.save_current_level()
    render(jobs, look, t0)
