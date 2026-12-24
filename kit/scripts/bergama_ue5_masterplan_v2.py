# -*- coding: utf-8 -*-
"""Bergama: the whole proposal site with the three buildings in one Unreal scene, seen from the air along the stream.  v2, 24 Dec 2026

v2: base script v1.92 (clean denoiser, 512 samples); site from the light export (bergama_site_light_to_glb_v2.py, key siteair2) with the town as plain volumes;
N6 is not drawn (the site file holds no volume of it); bushes only within 40 m of the water, one per place.

Built on bergama_ue5_render_v1_92.py (materials, sky, plants, render queue). Reads cached/bergama_ue5/ifc:
  siteair2_site_clean.glb, siteair2_site.json, siteair2_ground.json   (bergama_site_light_to_glb_v2.py)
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

ZERO, SITE = (30300.0, 31800.0), "siteair2"
BUILD = ("hub", "begum_paved")
NEAR_FAR = (0xDC, 0xD8, 0xCF), (0xB2, 0xBB, 0xC3)            # plain ground outside the site model (bergama_site_light_to_glb_v2.py, NOT survey data): pale neutral, fading to the haze tone of the horizon
for i_ in range(16):
    MAT["around%02d" % i_] = (None, "%02X%02X%02X" % tuple(round(a + (b - a) * i_ / 15) for a, b in zip(*NEAR_FAR)), 1.0, 1.0, 0.95, 0.0, 0, 0.0)
    CONTRAST["around%02d" % i_], JOINT["around%02d" % i_] = 1.0, (0.0, 0.0)
    SITE_RULES.insert(0, (r"Around", r"model %02d" % i_, "around%02d" % i_))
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

    def put(m, p, s, dz=0.0, z=None, w=1.0, yaw=None, tone=0):
        if m.get_name() in reeds and rnd.random() > 0.33:
            return
        if z is None:
            z = gr.at(p)[0]
        if z is None:
            return
        a, b = math.radians(rnd.uniform(0, 360) if yaw is None else yaw), m.get_bounding_box()
        c = ((b.min.x + b.max.x) / 2, (b.min.y + b.max.y) / 2)
        ox, oy = c if max(abs(c[0]), abs(c[1])) > 0.5 * max(b.max.x - b.min.x, b.max.y - b.min.y) else (0.0, 0.0)
        X.setdefault((m, tone), []).append(unreal.Transform(unreal.Vector(p[0] * 100 - (ox * math.cos(a) - oy * math.sin(a)) * s * w, -p[1] * 100 - (ox * math.sin(a) + oy * math.cos(a)) * s * w, z * 100 - 3 + dz),
                                                            unreal.Rotator(roll=0, pitch=0, yaw=math.degrees(a)), unreal.Vector(s * w, s * w, s)))
    spots = []
    nt, no = site_plants(SITE, T, put, rnd, spots)
    # bush groups, 2 m cells, denser towards the water
    n, c = gr.n, gr.c
    green, wet = [bool(re.search(GRASSY, q.lower())) for q in gr.names], ["water" in q.lower() for q in gr.names]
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
