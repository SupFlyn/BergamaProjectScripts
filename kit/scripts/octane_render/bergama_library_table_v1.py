# -*- coding: utf-8 -*-
"""Bergama: which piece of the render library stands for which material and plant.  v1, 28 Dec 2026.  Read by bake v5, blocks v5; no Blender needed.
Kit: Assets/cached/render_library_kit/ (kit.json, tex, gsg, models), packed by bergama_library_kit_v1.py on Aras's laptop.
Pattern sizes: counted on the pictures (tan and rustic pavers 5 x 10 stones, wall about 12 courses, rubble about 5.5 stones, floor 16 planks) x the real stone size; the others have no pattern, their size is our choice."""
import glob, os

# role: (entry of the kit, picture width in metres, share of our board colour laid over the picture, joints of ours stay)
ROLES = {
    "quay": ("gsg_StoneTile_Honed_Travertine_Tile", 2.4, .90, True), "pavers": ("gsg_ConcretePaver_Running_Bond_Tan_Concrete_Pavers", 1.5, .75, False),
    "paving": ("gsg_Concrete_Greige_Smooth_Concrete", 3.0, .75, True), "terrace": ("gsg_Concrete_Greige_Smooth_Concrete", 3.0, .75, True), "step": ("gsg_Concrete_Greige_Smooth_Concrete", 3.0, .75, True),
    "kerb": ("gsg_Concrete_Grey_Smooth_Concrete_01", 2.0, .75, True), "asphalt": ("gsg_Everyday_Asphalt_01", 2.5, .85, True), "cycle": ("gsg_ModernSurface_Concrete_Pastel_Pink", 2.0, .85, True),
    "wall": ("gsg_Concrete_Ash_Worn_Concrete_01", 3.0, .65, True), "concrete": ("gsg_Concrete_Ash_Worn_Concrete_01", 3.0, .65, True), "riverbed": ("gsg_Concrete_Greige_Variable_Surface_Concrete_01", 3.4, .65, True),
    "bridge_road": ("gsg_ConcretePaver_Running_Bond_Rustic_Worn_Concrete_Pavers", 1.0, .60, False), "bridge": ("pbr_ElsiMedievalWall-T_Elsi_Medieval_Wall_10_", 2.6, .45, True),
    "rock": ("rd_ROCK-23", 2.6, .30, True), "rock_warm": ("rd_ROCK-23", 2.6, .30, True), "rock_dark": ("rd_ROCK-23", 2.6, .30, True),
    "soil": ("pbr_GroundTexture_ground_18", 2.0, .40, True), "bank": ("pbr_GroundTexture_ground_08", 2.5, .40, True),
    "ground": ("pbr_GrassTexture_grass_25", 2.2, .70, True), "lawn": ("pbr_GrassTexture_grass_25", 2.2, .85, True), "meadow": ("pbr_GrassTexture_grass_25", 2.6, .85, True),
    "deck": ("gsg_WhiteOakWood_Raw_White_Oak_01", 1.6, .60, True), "path": ("gsg_Gravel_White_Sandy_Gravel", 1.5, .60, True), "timber": ("gsg_UnfinishedWood_White_Oak_Unfinished_01", 1.6, .50, True)}
# complete .orbx materials, not repainted: picture width in metres.  Aras 28 Dec: "Use orbx materials as much as you can", "Use it as original they should be more realistic".  They replace the entries above on the whole surface;
# roles not named here (lawn, soil, bank, deck with its planks) still come from the baked map.  Width = stones counted on the picture x stone size of the drawing; without pattern our choice
ORBX = {
    "quay": ("gsg_StoneTile_Honed_Travertine_Tile", 2.4), "terrace": ("gsg_Concrete_Greige_Smooth_Concrete", 3.0), "stones__quay": ("gsg_StoneTile_Honed_Travertine_Tile", 2.4), "stones__terrace": ("gsg_Concrete_Greige_Smooth_Concrete", 3.0), "paving": ("gsg_StoneTile_Variable_Silver_Honed_Travertine_Tile", 4.0),
    "pavers": ("gsg_ConcretePaver_Running_Bond_Tan_Concrete_Pavers", 1.5), "bridge_road": ("gsg_ConcretePaver_Running_Bond_Rustic_Worn_Concrete_Pavers", 1.5), "step": ("gsg_Concrete_Greige_Smooth_Concrete", 3.0),
    "kerb": ("gsg_Concrete_Grey_Smooth_Concrete_01", 2.0), "asphalt": ("gsg_Everyday_Asphalt_01", 2.5), "cycle": ("gsg_ModernSurface_Concrete_Pastel_Pink", 2.0), "wall": ("gsg_Concrete_Ash_Worn_Concrete_01", 3.0), "concrete": ("gsg_Concrete_Ash_Worn_Concrete_01", 3.0),
    "riverbed": ("gsg_Everyday_Concrete_17", 3.4), "path": ("gsg_Gravel_White_Sandy_Gravel", 1.5), "timber": ("gsg_UnfinishedWood_White_Oak_Unfinished_01", 1.6),
    "bridge": ("gsg_StoneTile_Running_Bond_Tumbled_Travertine_Tile", 2.4), "mortar": ("gsg_Sand_Masonry_Sand", 1.5),      # mortar: the old wall face behind the 3D stones of bergama_stones_3d_v1.py
    "stones__a": ("gsg_Everyday_Rock_01", 2.0), "stones__b": ("gsg_Everyday_Rock_02", 2.0), "stones__c": ("gsg_StoneTile_Tumbled_Travertine_Tile", 2.0), "stones__cap": ("gsg_Everyday_Rock_02", 2.0),
    # ground, every piece a 3D block (Aras 28 Dec: "Make ground 3d on every piece"): the material of its surface; the old bridge road has setts of a dark stone no wall uses (Aras 28 Dec), boards are oak
    "stones__bridge_road": ("gsg_Everyday_Rock_04", 2.0), "stones__deck": ("gsg_WhiteOakWood_Raw_White_Oak_01", 1.6)}
# ONE MATERIAL PER ELEMENT, in every picture.  Aras 28 Dec: "if a material is linked to a paving that material is gonna be in the just paving nothing else", "every single material shouldn't be too close they need to be distunguishable"
# element: (material, picture width in metres, mean colour it is brought to inside the .orbx or None = the maker's own, roles of the scenes).  Colours are our choice; check() measures how far apart they are
ELEMENT = {
    "road paving": ("gsg_Concrete_Greige_Variable_Surface_Concrete_01", 3.0, "CFC9BF", ("quay", "paving")), "small pavers": ("gsg_Concrete_Tan_Smooth_Concrete", 2.0, "9A7A5C", ("pavers",)),
    "terrace": ("gsg_Concrete_Greige_Smooth_Concrete", 3.0, "6F6A64", ("terrace",)), "steps": ("gsg_Concrete_Grey_Patina_Smooth_Concrete_01", 3.0, "CCD6DE", ("step",)),
    "kerb": ("gsg_Concrete_Grey_Smooth_Concrete_01", 2.0, "54585E", ("kerb",)), "cycle path": ("gsg_ModernSurface_Concrete_Pastel_Pink", 2.0, "C98F78", ("cycle",)),
    "car road": ("gsg_Everyday_Asphalt_01", 2.5, "3A3C3F", ("asphalt",)), "river wall": ("gsg_PatternedConcrete_Boardform_Concrete_01", 3.0, "8C837E", ("wall",)),
    "gravel path": ("gsg_Gravel_White_Sandy_Gravel", 1.5, "B9A965", ("path",)), "concrete": ("gsg_Concrete_Ash_Worn_Concrete_01", 3.0, "A7ACA8", ("concrete",)), "river bed": ("gsg_Gravel_Sandy_Limestone_Pebbles", 3.0, "5E5246", ("riverbed",)),
    "deck": ("gsg_WhiteOakWood_Raw_White_Oak_01", 1.6, "C39B69", ("deck",)), "timber": ("gsg_UnfinishedWood_White_Oak_Unfinished_01", 1.6, "6B4A33", ("timber",)), "bridge road": ("gsg_Everyday_Rock_04", 2.0, "7D6558", ("bridge_road",)),
    # inside the buildings
    "inside floor": ("gsg_Concrete_Ash_Light_Trowel_Concrete", 3.0, "B9A898", ("in_floor",)), "inside walls": ("gsg_TexturedPlaster_Plaster_Light_Stucco", 2.0, "F1EEE8", ("in_plaster",)),
    "inside ceiling": ("gsg_WoodFlooring_Oak_Wood_Planks_Light_02", 2.4, "E3CBA3", ("in_ceiling",)), "inside timber": ("gsg_WhiteOakWood_Raw_White_Oak_02", 1.6, "A37B48", ("in_timber",)),
    # buildings and canopies from outside
    "outside walls": ("gsg_TexturedPlaster_Plaster_Sand", 2.0, "EADFC8", ("out_plaster",)), "canopy timber": ("gsg_ColorwashPine_Natural_Pine_Wood_01", 1.6, "D9A866", ("canopy_wood",))}
TONES = {"quay", "terrace", "paving", "pavers"}             # single slabs in three tones of the same material
GOAL = {}                                                   # role -> (mean colour, brightness factor)
for _m, _w, _h, _roles in ELEMENT.values():
    for _r in _roles:
        ORBX.pop(_r, None) if _r == "deck" else ORBX.__setitem__(_r, (_m, _w))      # the deck has its dark gaps from the bake, its boards are stones__deck
        ORBX["stones__" + _r], GOAL[_r] = (_m, _w), (_h, 1.0)
        for _q, _k in (("", 1.0),) + ((("_2", .79), ("_3", 1.11)) if _r in ("quay", "paving") else (("_2", .76), ("_3", 1.13)) if _r in TONES else ()):
            ORBX["stones__" + _r + _q], GOAL["stones__" + _r + _q] = (_m, _w), (_h, _k)
# the light of the river pictures lightens and greys every colour (measured on lawn seats version 1, 28 Dec): these means inside the .orbx give the colour of the table IN THE PICTURE
SEEN = {"quay": "DCC8AF", "paving": "DCC8AF", "cycle": "9A6450", "pavers": "74583B", "deck": "AA8048"}
for _k, (_h, _f) in list(GOAL.items()):
    _r = _k.replace("stones__", "").rsplit("_", 1)[0] if _k[-2:] in ("_2", "_3") else _k.replace("stones__", "")
    GOAL[_k] = (SEEN.get(_r, _h), _f)
TREE_AS = {"i1_lawn_seats": {"tree_willow": "plane"}}      # the library's willow looks like a conifer from above; on the lawn a plane tree
EDIT = GOAL                                                 # orbx_load brings the material's own colour picture to this mean


def check():
    """no material on two elements; colour distance (CIE76) between elements, the closest pairs first"""
    m = [v[0] for v in ELEMENT.values()] + [ORBX[q][0] for q in ("stones__a", "stones__b", "stones__c", "mortar")]
    print("FLAG one material on two elements" if len(m) != len(set(m)) else "%d elements, each with its own material" % len(ELEMENT))
    def lab(h):
        r, g, b = [(q / 12.92 if q <= .04045 else ((q + .055) / 1.055) ** 2.4) for q in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))]
        x, y, z = [q ** (1 / 3) if q > .008856 else 7.787 * q + 16 / 116 for q in ((.4124 * r + .3576 * g + .1805 * b) / .9505, .2126 * r + .7152 * g + .0722 * b, (.0193 * r + .1192 * g + .9505 * b) / 1.089)]
        return 116 * y - 16, 500 * (x - y), 200 * (y - z)
    L = {k: lab(v[2]) for k, v in ELEMENT.items()}
    P = sorted((round(sum((a - b) ** 2 for a, b in zip(L[p], L[q])) ** .5, 1), p, q) for p in L for q in L if p < q)
    print("\n".join("%5.1f  %s / %s" % q for q in P[:14]))


_S, _A = "_spring-summer", "_spring-summer-autumn"
_L, _P, _T = "btq_Grass_Lolium-perenne_", "btq_Grass_Poa-trivialis_", "btq_Weed_Taraxacum-officinale_"
# plant kind of scene.json: models.  Aras 27 Dec: "you shouldnt be using any of the older assets" = library only.  Not in the library, so the nearest look stands in for the species of the plant list:
# reed -> reed canary grass + feather reed grass, oleander -> sagebrush (grey-green) and now and then a rhododendron in flower, rockrose -> lavender (low grey-green mound), tamarisk -> crack willow (dense, feathery, leaves down to the ground; the sagebrush at 3 to 5 m looked like a dead bush, 28 Dec)
PLANTS = {
    "short": ["btq_Grass-Cut_Lolium-perenne_A" + _S, "btq_Grass-Cut_Lolium-perenne_D" + _S, "btq_Grass-Cut-Grid_Lolium-perenne_B" + _S, "btq_Grass-Cut-Grid_Lolium-perenne_C" + _S],
    "mid": [_L + "A" + _S, _L + "D" + _S, _P + "A" + _S, _P + "B" + _S, _P + "C" + _S, "btq_Grass_Lolium-arundinaceum_A" + _S],
    "tall": ["btq_Grass_Bromus-erectus_A_summer", "btq_Grass_Bromus-erectus_A_spring", "btq_Grass_Lolium-arundinaceum_A" + _S],
    "dry": ["btq_Grass-Dry_Lolium-perenne_A" + _S, "btq_Grass-Dry_Lolium-perenne_D" + _S, "btq_Grass_Bromus-erectus_A_autumn"],
    "herb": ["btq_Weed_Trifolium-repens_A" + _S, _T + "D" + _S, "btq_Grass_Digitaria-sanguinalis_A_summer"],
    "white": ["btq_Flower_Achillea-millefolium_%s%s" % (q, _S) for q in "ABC"] + ["btq_Flower_Bellis-perennis_A" + _S],
    "yellow": [_T + "A" + _S], "blue": ["btq_Flower_Centaurea-cyanus_%s%s" % (q, _S) for q in "BCE"], "purple": ["btq_Flower_Lavandula-angustifolia_%s%s" % (q, _S) for q in "BC"],
    "mound": ["btq_Flower_Lavandula-angustifolia_%s%s" % (q, _S) for q in "BC"], "shrub": ["btq_Shrub_Artemisia-tridentata_%s_summer" % q for q in "ABC"] + ["btq_Shrub_Rhododendron-ponticum_B" + _S],
    "reed": ["btq_Grass_Phalaris-arundinacea_%s_summer-autumn" % q for q in "ABC"] + ["btq_Grass_Calamagrostis-acutiflora_%s%s" % (q, _S) for q in "BC"]}
# ground one plant of the older scenes covers at height 1 (measured on those models): the scene lists were laid out for these widths, so fewer of the wider library clumps are needed
WIDTH = {"short": 13.03, "mid": 4.15, "tall": 4.18, "dry": 2.49, "herb": 3.36, "white": .88, "yellow": .86, "blue": .67, "purple": .17}
# start of a material name (with a mask or not): mean colour the picture is drawn to, how far.  Without it the CGAxis crowns are poison green, the grass black-olive and the sandstone orange (first picture, 28 Dec)
TONE = {"cgx_54_41": ("6C7D57", .9), "cgx_54": ("71874A", .85), "cgx_67": ("75885A", .85), "cgx_72": ("6F8748", .85), "btq_Grass-Dry": (None, 0), "btq_Grass_Bromus-erectus_A_autumn": (None, 0), "btq_Grass-Cut": ("7F9A45", .9), "btq_Grass": ("8A9A4E", .8), "btq_Rock_Sandstone": ("A3988A", .65), "btq_Shrub_Artemisia": ("8A9678", .85), "btq_Tree_Olea": ("9EA08C", 1.0)}      # sagebrush came out almost black, the olive trees poison green (night renders of 1 Jan; same tone as in the long section)
BOULDER = ("rd_ROCKGROUND-04", 2.3)                        # surface of the big stones: ROCKS-N-MOSS-01 of World Creator RockPack3, 230 cm by its file name (Aras 28 Dec: "a direct boulder material ... mixed with moss", "you can use that")
MOSS = ("4F5A2B", .9)                                      # as dark as the moss in the rock picture
RUSH = ["btq_Grass_Juncus-acutus_%s%s" % (q, _A) for q in "BCE"]
TREES = {"plane": ["cgx_54_31", "cgx_54_32"], "willow": ["cgx_67_37", "cgx_67_39", "cgx_67_40"], "ash": ["cgx_72_29"], "tamarisk": ["cgx_54_41"], "olive": ["btq_Tree_Olea-europaea_%s_summer" % q for q in "ABCDE"]}
STONES = ["btq_Rock_Sandstone-Photoscan_%s%s" % (q, _A) for q in "ACDEF"] + ["btq_Rock_Granite-Photoscan_%s%s" % (q, _A) for q in "D"]      # left out, moss or green in their own picture: Sandstone B, Granite A C F (Aras 28 Dec: "dry areas cant be covered with moss")
PEBBLES = ["btq_Rock_Pebble_%s%s" % (q, _A) for q in "ABCDE"]


def full(kit, key):
    """the kit's own spelling of a model name (some models serve one season more or less)"""
    if key in kit:
        return key
    q = [k for k in kit if k.startswith(key.rsplit("_", 1)[0] + "_")]
    return q[0] if len(q) == 1 else None


def pictures(folder, kit, key):
    """{col, nor, rough: path} of a surface; rough is None where the library has no picture of it"""
    if key.startswith("gsg_"):
        d = os.path.join(folder, "gsg", key, "assets")
        p = {a: glob.glob(os.path.join(glob.escape(d), "*_%s.png" % b)) for a, b in (("col", "basecolor"), ("nor", "normal"), ("rough", "roughness"))}
        return {a: b[0] if b else None for a, b in p.items()}
    e = kit.get(key) or {q: "tex/%s__%s.jpg" % (key, q) for q in ("col", "nor", "rough")}      # ROCK-23 was added after the packing and is not in kit.json
    return {q: os.path.join(folder, e[q]) if e.get(q) and os.path.isfile(os.path.join(folder, e[q])) else None for q in ("col", "nor", "rough")}


if __name__ == "__main__":
    check()
