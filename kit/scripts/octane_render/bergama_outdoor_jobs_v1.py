"""Bergama: writes the jobs of the outdoor views for the render queue (bergama_render_queue_v1.py), one file per picture.
python bergama_outdoor_jobs_v1.py <folder for the job files> [plants] [n6 | steps]          plants = the converted tamarisk and rockrose
Every river view waits for a shared water calculated after WATER_SINCE; each job is complete: two strips, join, tone; second way = the plain scene in one piece."""
import json, os, sys
OUT, PLANTS = sys.argv[1], ["plants"] if "plants" in sys.argv[2:] else []
H, WATER_SINCE = "{B}/Assets/output/bergama_octane/house/", "2027-01-02 02:10"
SAID = {"id": "cmsg_01UhoHVw9RenM2RBg8pCTn4qBezk5zetVhJwcQphLpYsCV", "text": "no in every render please"}      # Aras, 1 Jan 22:56 UTC: the new water in every render
WATER = [{"file": "D:/Bergama/cached/water_pair/result/pro_water.json", "key": "use", "is": True, "newer_than": WATER_SINCE}]
PLACES = [("heritage_steps", "Heritage steps"), ("bazaar_walk", "Bazaar, river walk"), ("heritage_quay", "Heritage quay"), ("heritage_canopy", "Heritage canopy"), ("bazaar_canopy", "Bazaar, under the canopy"), ("archaeology_canopy", "Archaeology, canopy"), ("archaeology_square", "Archaeology, square")]
RIVER = [("river_test", "river_day", "River, normal day"), ("river_evening", "river_evening", "River, evening"), ("river_evening_high", "river_evening_high", "River, evening, high water")]


def ways(view):
    both = []
    for words, parts in ((["720p", "full", "ooc", "pro"] + PLANTS, ("1of2", "2of2")), (["720p", "ooc", "pro"], ("",))):
        tag = "_".join(sorted(words)); way = []
        for p in parts:
            way.append({"run": ["{blender}", "--background", "--python", "{scripts}/bergama_octane_outdoor_v1.py", "--", view, "test"] + words + [q for q in (p,) if q], "octane": True, "minutes": 25, "proof": H + "%s_test_%s%s_sun.npy" % (view, tag, "_" + p if p else "")})
        if parts[0]:
            way.append({"run": ["{python}", "{scripts}/bergama_join_halves_v1.py", view, "test"] + words, "minutes": 5, "card": False, "proof": H + "%s_joined_%s_sun.npy" % (view, tag)})
        way.append({"run": ["{python}", "{scripts}/bergama_house_tone_v1.py", view, ("joined_" if parts[0] else "test_") + tag], "minutes": 5, "card": False, "proof": H + "%s_%s_%s.png" % (view, "joined" if parts[0] else "test", tag)})
        both.append(way)
    return both


J = [{"picture": v, "title": t, "rendered_before": True, "feedback": SAID, "only_if": WATER, "needs": ["C:/Users/Administrator/Downloads/Bergama/Assets/cached/render_outdoor/outdoor_%s%s" % (v, e) for e in (".npz", "_water.npz", ".json")], "ways": ways(v), "results": [H + v + "_*_ooc*_pro.png"]} for v, t in PLACES]
J += [{"picture": p, "title": t, "rendered_before": True, "feedback": SAID, "only_if": WATER, "results": [H + v + "_plantsnofoam_test.png"],
       "ways": [[{"run": ["{blender}", "--background", "--python", "{scripts}/bergama_new_plants_picture_v1.py", "--", v, "test"], "octane": True, "minutes": 40, "proof": H + v + "_plantsnofoam_test_sun.npy"},
                 {"run": ["{python}", "{scripts}/bergama_house_tone_v1.py", v, "plantsnofoam_test"], "minutes": 5, "card": False, "proof": H + v + "_plantsnofoam_test.png"}]]} for v, p, t in RIVER]
if "n6" in sys.argv[2:]:                                     # four outside views of N6, never rendered before, whole building first
    C_ = "C:/Users/Administrator/Downloads/Bergama/Assets/cached/"
    J = [{"picture": v, "title": t, "rendered_before": False, "only_if": WATER, "needs": [C_ + "render_outdoor/outdoor_%s%s" % (v, e) for e in (".npz", "_water.npz", "_deck.npz", ".json")] + [C_ + "bergama_ue5/ifc/N6_v30" + e for e in (".glb", ".rooms.json")], "ways": ways(v), "results": [H + v + "_*_ooc*_pro.png"]}
         for v, t in (("n6_whole", "N6, whole building"), ("n6_entrance", "N6, yard and public entrance"), ("n6_terrace", "N6, roof terrace"), ("n6_fields", "N6, fields and greenhouses"))]
if "steps" in sys.argv[2:]:                                  # heritage_steps ran with the older water on 2 Jan, a technical fault: once more, only with Aras's own yes: ... steps <message id> "<exact words>"
    J = [dict(q, feedback={"id": sys.argv[-2], "text": sys.argv[-1]}) for q in J if q["picture"] == "heritage_steps"]
if "again" in sys.argv[2:]:                                  # ... again <message id> "<Aras's exact words>" <view> <view> ...: a second round, only with Aras's own words
    _i = sys.argv.index("again"); _id, _text, _views = sys.argv[_i + 1], sys.argv[_i + 2], sys.argv[_i + 3:]
    _t = dict(PLACES, hub_v51_south="Hub from the south", hub_v53_west="Hub from the west", hub_v55_path="Hub from the path", hub_v56_north="Hub from the north", n6_whole="N6, whole building", n6_entrance="N6, yard and public entrance", n6_terrace="N6, roof terrace", n6_fields="N6, fields and greenhouses", begum_outside="Community building, outside", begum_over_yard="Community building, over the yard", begum_deck="Community building, deck", begum_southeast="Community building, south-east", begum_yard="Community building, yard")
    C_ = "C:/Users/Administrator/Downloads/Bergama/Assets/cached/render_outdoor/outdoor_"
    J = [{"picture": v, "title": _t[v], "rendered_before": True, "feedback": {"id": _id, "text": _text}, "only_if": WATER, "needs": [C_ + v + e for e in (".npz", ".json")] + (["C:/Users/Administrator/Downloads/Bergama/Assets/cached/bergama_ue5/ifc/community_v20_outside" + e for e in (".glb", ".rooms.json")] if v.startswith("begum") else []), "ways": ways(v), "results": [H + v + "_*_ooc*_pro.png"]} for v in _views]
if "n6new" in sys.argv[2:]:                                  # ... n6new <message id> "<Aras's exact words>" [view ...]: the eight cameras Aras picked on 2 Jan 2027, version 33 of the building
    _i = sys.argv.index("n6new"); _w = {"id": sys.argv[_i + 1], "text": sys.argv[_i + 2]}
    C_ = "C:/Users/Administrator/Downloads/Bergama/Assets/cached/"
    _t = dict(n6_air="N6, whole building from above", n6_court="N6, both entrances", n6_corner="N6, south and east facade", n6_from_river="N6, from across the river", n6_greenhouse="N6, path to the greenhouses", n6_terrace_river="N6, roof terrace and river", n6_west="N6, arriving from the west", n6_north="N6, north side")
    J = [{"picture": v, "title": _t[v], "rendered_before": False, "feedback": _w, "last": True, "only_if": WATER, "needs": [C_ + "render_outdoor/outdoor_%s%s" % (v, e) for e in (".npz", "_water.npz", "_deck.npz", "_farm.npz", ".json")] + [C_ + "bergama_ue5/ifc/N6_v33" + e for e in (".glb", ".rooms.json")], "ways": ways(v), "results": [H + v + "_*_ooc*_pro.png"]} for v in (sys.argv[_i + 3:] or _t)]
os.makedirs(OUT, exist_ok=True)
for i, j in enumerate(J):
    json.dump(j, open(os.path.join(OUT, "%02d_%s.json" % (i + 1, j["picture"])), "w"), indent=1)
print(len(J), "jobs in", OUT)
