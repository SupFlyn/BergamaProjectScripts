# minutes 120
import os, json, hashlib, urllib.request
ROOT0 = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
SRC = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_render_v1_96.py")
os.environ["BGA_NORUN"] = "1"
TXT = open(SRC, encoding="utf-8").read()
LIGHT = False
if LIGHT:                                                   # smaller scans, 1k stand-in models, own asset folder
    for a, b in (('/Game/Bergama/V146', '/Game/Bergama/V146L'), ('CFG["px"] > 1300 else 2048', 'CFG["px"] > 1300 else 1024'), ('["gltf"]["2k"]["gltf"]', '["gltf"]["1k"]["gltf"]'), ('"furniture_polyhaven")', '"furniture_polyhaven_1k")')):
        assert TXT.count(a) >= 1, a
        TXT = TXT.replace(a, b)
exec(compile(TXT, SRC, "exec"), globals())
RT_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_real_trees_in_views_v2.py")
exec(compile(open(RT_, encoding="utf-8-sig").read(), RT_, "exec"), globals())
bad = 0
for rel, url, md5 in json.load(open(os.path.join(UEC, "plants_list.json"))) + json.load(open(os.path.join(UEC, "plants_list_2.json"))):      # Poly Haven, CC0; checked by md5
    p = os.path.join(UEC, *rel.split("/"))
    if not os.path.isfile(p):
        d = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "asset-fetch/1.0"}), timeout=180).read()
        if hashlib.md5(d).hexdigest() != md5:
            bad += 1
            continue
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "wb").write(d)
print("plants fetched, wrong checksum:", bad)
# fifth hub hall (as the fourth, brighter): low morning sun through the glazed south-east side (calculated: an afternoon sun does not reach this room; the hub file has no lamps)
SET_ROOM = r"dining|cafe|multipurpose"
CONTRAST["floor_stone"] = 0.7                                    # screed surface without joints, as in the file
MAT["floor_stone"] = MAT["floor_stone"][:4] + (0.45,) + MAT["floor_stone"][5:]    # a soft reflection
for r_, h_ in (("paint", "F4EEE3"), ("plaster", "F4EEE3"), ("concrete", "B9B6AF"), ("pavers", "7F7C76"), ("paving", "7F7C76")):                        # warm, not white
    MAT[r_] = (MAT[r_][0], h_) + MAT[r_][2:]
RULES.insert(0, (r"CEILING", r"concrete", "concrete"))                          # bare concrete, as the file names it (before: painted)
LOOKS["soft"].update(date=(2026, 10, 21), elev=12.0)
_sun, _rl = sun_dir_enu, room_lights
sun_dir_enu = lambda h: _sun(24.0 - h)                                             # the search of the script runs over the evening: turned round for the morning
SUN_LUX = 16000.0


def room_lights(J, look, more=1.0):
    _rl(J, look, more)
    el, a = math.radians(LOOKS[look]["elev"]), SUN["az"]
    c = spawn(unreal.DirectionalLight, (8000, -1900, 3000), unreal.Rotator(roll=0, pitch=-LOOKS[look]["elev"], yaw=math.degrees(math.atan2(math.cos(a), -math.sin(a)))), "BGA_room").get_component_by_class(unreal.DirectionalLightComponent)
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    ssp(c, intensity=SUN_LUX, use_temperature=True, temperature=4000.0, light_source_angle=0.8, cast_shadows=True)
    log(u"morning sun: 21 October, %.0f deg high, %.0f deg from the building's y axis, %.0f lx across the beam (strength is a drawing choice)" % (LOOKS[look]["elev"], math.degrees(a) % 360, SUN_LUX))


CAMS["hub"] = {"I6": dict(CAMS["hub"]["I2"], pos=(76.1, 24.2, 1.55), to=(88.5, 14.6), lens=23.0, shift=-0.10, room=0.85, ev={"soft": -0.7}, why="sheet view 3: multipurpose hall in use, morning sun from the side: windows run away at the left, timber wall at the right")}
CAMS["hub"]["P1"] = dict(CAMS["hub"]["I6"], pos=(79.75, 24.45, 1.25), to=(79.2, 22.45), lens=24.0, shift=-0.15, why="side view of the front man, only to check his seat")
IN_VIEW = "I6"
S1_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_site_objects_look_v2.py")
exec(compile(open(S1_, encoding="utf-8-sig").read(), S1_, "exec"), globals())
S2_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_inside_look_v2.py")
exec(compile(open(S2_, encoding="utf-8-sig").read(), S2_, "exec"), globals())
_people0 = people


def people(key, views):
    """the cushion on the empty chair at the left of the front table stays (r7 was accepted with them); additions"""
    _people0(key, views)
    for x, y, h in ((78.809, 23.292, 0.063),):
        a = spawn(unreal.StaticMeshActor, (x * 100, -y * 100, (0.4 + h / 2) * 100), unreal.Rotator(roll=0, pitch=0, yaw=0), "BGA_env")
        c = a.get_component_by_class(unreal.StaticMeshComponent)
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        c.set_static_mesh(EAL.load_asset("/Engine/BasicShapes/Cube"))
        c.set_material(0, mat("fabric"))
        a.set_actor_scale3d(unreal.Vector(0.36, 0.36, h))


S3_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_finer_v4.py")
exec(compile(open(S3_, encoding="utf-8-sig").read(), S3_, "exec"), globals())
LIGHT_CLOTHES = ("rb_table_m02",)
RL_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_figure_looks_v1.py")
exec(compile(open(RL_, encoding="utf-8-sig").read(), RL_, "exec"), globals())
for k_ in list(globals().get("SITE_OF", {})):
    SITE_OF[k_] = str(SITE_OF[k_]).replace("river7", "river7")
CFG.update(only=["hub"], look="soft", views=["I6"], people_of="I6n", px=2277, py=1205, spp=512, tiles=3, overlap=0.1, cv=1, out=os.path.join(OUT_DIR, "nil", "f_n3"))
try:
    main()
finally:
    flush()
