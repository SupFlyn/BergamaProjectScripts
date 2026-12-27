# -*- coding: utf-8 -*-
"""Bergama Group 6: MASTERPLANBASE v1 (14 Nov 2026; v1.7 15 Nov: the 70 % look only on his painted plants, not on his planting-plan tree symbols PLANTING_v13_1 (Aras 17:16 UTC "i just wanted the trees that i have attached in the screenshot"); v1.6 15 Nov: master.svg = his newest masterplan as MasterplanAI v1 writes it (Aras 16:15 UTC "here is the newest and latest masterplan svg use it and replace it where needed"): his renamed layers answer to the keys every page already reads (KEY_ALIAS), our working_area layer is not cached (pages draw it from the Basemap cache, pc_study), trees + bushes drawn at 70 % (Aras 16:20 UTC "reduce these trees and bushes opacity to %70"; the writer has no transparency: their colours mixed 30 % to the paper); v1.5 15 Nov: the source is master.svg, Aras 06:19 UTC "this is the latest masterplan ... use this masterplan for node slides"; v1.4 15 Nov: mp_draw skips picture-area outlines over 0.2 km2, which covered every map in grey): Aras's masterplan SVG read ONCE into a cache in survey metres,
for every slide that shows the proposal.

Aras 14 Nov 15:38 UTC: "please take these from the masterplan that i have given you anything that concerns
masterplans that should use it" (the masterplan = B19_setB_layers259.svg); 12:38 UTC: "don't ever do the same job twice
in two scripts if one scripts does that job cache it and make it usable by the next script" + "we can chain all the
scripts". Chained after MapBase (it reads MapBase's cache for its check).

What it does: reads Data/assets/plan/master.svg (v1.5; before: B19_setB_layers259.svg) (MP_SVG; v1.1: no fallback, a plain stop when it is missing),
walks every group with its transforms (SVG code copied from PlanToRhino v2.1: transforms, paths, arcs, shapes) and
writes cached/bergama_masterplanbase/masterplan.json in SURVEY metres:
  layers   {key: [[kind, fill, stroke, width m, [[x, y], ...]], ...]}; key = the chain of named group ids from the top,
           "/"-joined, Illustrator wrappers (Layer_N, no id) left out, e.g. "yuruyus/iskele_kenari", "kopruler/path",
           "teras_-_canopy/kanopi"; kind "r" closed ring, "l" open line, "a" the outline of a clipped picture area
           (his stamped textures: teras, iskele_kenari, ana_su ...: their footprint IS the clip outline), "s" a
           picture stamp outside any clip (its placed rectangle); fill / stroke = his own hex colours (None = none)
  texts    [[key, text, x, y, size m]]
  matrix   SVG units -> survey m (affine a..f), units_per_m, the SVG frame used, the check
PLACING (PlanToRhino v2.1 world_matrix): the box of his existing roads and buildings (group "ev-yol") is site_alan
turned flat (its long side horizontal, upstream left): site_alan's corners come from the Basemap cache (frame).
CHECK: the share of his existing building outlines whose middle lies inside a MapBase building (FLAG under 60 %), and
review PNGs of the cache drawn over MapBase (output/bergama_masterplanbase/review/), whole page.
Draw it (any page): exec this file's code above "# ==== main" (pages_common pc_mp_data does it) ->
  C = mp_load(log); counts = mp_draw(C, items, T, k, lim, cid, layers=None, style=None)
The cache is rebuilt only when the SVG changes (its size + time), or when the input `rebuild` is True.
"""
import os, re, json, math, time, glob

VERSION = "v1.25"   # v1.25 (12 Dec 2026; Aras 18:42 UTC "latest masterplan svg is attached", card x64): MP_SVG =
#                    B19_setB_layers123-son.svg (vectors = layers130 within 1e-4 units; 6 new pictures: 2 road-edge shading
#                    strips, drawing only (AcBuild PIC_SKIP), 4 arranged-water pictures in duzenlenmis). Else = v1.24.
#                    v1.24 # v1.24 (12 Dec 2026; Aras 10:39 UTC "Arranged water areas are in the masterplan", card 10:45 UTC
#                    "Read them and rebuild"): su/su_duzenlenmis_kenarlar (5 shapes, 721-1,389 m2 each, 5,149 m2) is READ as his
#                    arranged water, under the key su/su-2/su_texture/duzenlenmis/kenarlar (as the v1.13 road-edge water fix), so
#                    AcBuild builds it as duzenlenmis; until 123.3 his 4 water texture pictures in duzenlenmis carried these
#                    areas (traced), since 123.3 they are gone. Else = v1.23.
#                    v1.23 # v1.23 (12 Dec 2026; Aras 22:31 UTC "then change greenays according to new masterplan and start
#                    working on it", defaults posted 11 Dec ~22:35 UTC): his new layers130 green-edge layers are READ (no
#                    longer skipped) for AcBuild v2.20bu: (1) grass hills: yesil_alan/greenary_topo_image/
#                    grass_hills_south_bank/hill_NN (5 tint rings each) -> key grass_hills/hill_NN, read in the same
#                    place as his green pieces (GREEN_SNAP); (2) yesil_alan/green_edge_sitting/
#                    LAYER_green_edge_kerb_NON_WALKABLE_only -> green_kerb/kerb_lawn_NNN (his 3 bands per kerb: shadow,
#                    stone C9C4B8, top F4F2EE; AcBuild uses the stone band); (3) .../LAYER_edge_seating_in_kerb_walls ->
#                    edge_seat/seat_NN_<kind>/<part> where part = his fill: EAEAEA seat_pave, E8CDB8 seat_low, C9B899
#                    seat_high (SEAT_FILL), else seat_other. Else = v1.22.
#                    v1.22 v1.22 (12 Dec 2026; Aras 22:29 UTC "if its just a paste slip you dont have to chnage anyhing except
#                    there is a big change"): GREEN_SNAP off (0, 0): his green pieces are read where he placed them in
#                    layers130 (about 0.54 m W, 0.34 m S of the 123.3 position relative to the rest; measured). Else = v1.21.
#                    v1.21 v1.21 (11 Dec 2026; Aras 22:19 UTC "this is the new masterplan that you can start revising model"):
#                    MP_SVG = B19_setB_layers130svg.svg (viewBox 7228.382 x 1444.835; card x55). Measured: every layer moved
#                    +11.9258, +0.4387 units from 123.3 (istinaat first points, bboxes of ev-yol, kopruler, su, kanopi,
#                    assets, _hardscape, tarihi) EXCEPT yesil_alan/greenary_topo_image (+10.737, +1.173: the 4 largest
#                    green pieces, areas equal). His yesil_alan/greenary_outline is gone: the green pieces are now only the
#                    clip-path of greenary_topo_image (90 rings, union area = 123.3's greenary_outline). (1) GREEN_CLIP:
#                    those clip rings are read as his green pieces (key yesil_alan/greenary_outline, as before), moved by
#                    GREEN_SNAP (+1.1885, -0.7347 units = 123.3 offset - green offset) onto the rest of the plan (ASSUMED a
#                    paste slip; asked); the topo bands, contour lines and grass hills inside it are not read (drawing
#                    only until his answer). (2) SKIP_IDS + green_edge_sitting (kerbs, edge seats: no builder yet), agac
#                    (the tree picture: trees come from TREE_LAYER, its vector source), topo_labels (level labels picture).
#                    (3) TREE_LAYER = tree_layer_v34_123_3.svg (123.3 artboard), TREE_XF = +11.9258, +0.4387 (the 123.3 ->
#                    130 offset). False / old values = v1.20.
#                    v1.20 (11 Dec 2026): TREE_LAYER = tree_layer_v28_123_3.svg, drawn by the masterplan layers thread v1.20 (11 Dec 2026): TREE_LAYER = tree_layer_v28_123_3.svg, drawn by the masterplan layers thread
#                    on the 123.3 artboard itself (viewBox 7216.457 x 1443.242; its from_layers121 group now translate(0 0)
#                    where v27 had (0 260.626), the same 260.626 units measured between 1222.1 and 123.3): TREE_XF =
#                    identity. Every tree centre on a 123.3 greenary_outline piece (reeds on water; not read).
#                    v1.19 (11 Dec 2026; Aras 17:48 UTC "for trees put trees on green areas you can do it with the
#                    new files"): the trees and shrubs come from the tree layer drawn on his green areas (TREE_LAYER, the
#                    masterplan layers thread's tree_layer_v*; each <use data-species> = one plant, its drawn width = the
#                    crown) instead of the 30 Nov greenary planting and the kept masterplan_Latest trees (KEEP_DROP, as
#                    v1.12); the greenary rocks stay. TREE_XF places the layer on the masterplan read (v27 is drawn on the
#                    1222.1 artboard = 123.3 + (0, 260.626) units, measured on ev-yol / istinaat / kopruler boxes). Species
#                    TREE_SP; reed clumps of the layer are not read (AcBuild makes reeds from his sazlik layer), boxwood
#                    shrub = trees_hedge (ASSUMED). No tree layer file: as v1.18.
#                    v1.18 (11 Dec 2026; Aras 11 Dec 17:34-17:35 UTC new masterplan B19_setB_layers123.3.svg,
#                    168,463,491 bytes, md5 055e7394dd73e480b97213d834c483cd, "run the image trace and etc."): reads
#                    B19_setB_layers123.3.svg. His artboard is 7216.457 x 1443.242 units again; the plan is still placed
#                    by the ev-yol box (v1.17 rule, unchanged). His alanlar group moved under assets: assets/alanlar keeps
#                    the key alanlar (aras_alan, dinlenme and begum_alan are no longer in it); his new assets/sera
#                    (greenhouse drawings) is kept under the short key sera, which nothing builds (drawing only until he
#                    says otherwise). Layers 123.3 no longer has (agaclar, kritik, yesil_alan/greenary,
#                    _proposed_buildings/proposed_revised) simply are not read; trees stay KEEP_KEYS from
#                    masterplan_Latest.svg and planting from greenary_2026-11-30.svg as before.
#                    v1.17 (9 Dec 2026, laptop; Aras 9 Dec 11:35 UTC "This is the latest masterplan please adapt accordingly":
#                    B19_setB_layers103.svg, 250,485,852 bytes, md5 b8869bc8...; card x43): (1) his artboard grew to 8522.128 x
#                    4405.277 units and every layer moved by (+1305.672, +1548.336) units; the plan is still placed by the ev-yol
#                    box (same size), and the add-on files (greenary planting, iskeletas rings) now follow the ev-yol box itself
#                    (_xf_now: shift = box corner now - box corner they were fitted on, XF_BOX0) in place of the artboard height
#                    (general rule: an add-on is registered to the plan, not to the paper); (2) kritik (6 photos laid over the
#                    sheet, 4000 x 3000 / 1600 x 1200 px) and yesil_alan/greenary (now ONE topographic greenery picture, 34264 x
#                    6435 px; its 8 Dec vector content was drawing only already) are drawing only, not read (ASSUMED from the
#                    names, listed for Aras); (3) _proposed_buildings/proposed_revised is a revision wrapper: its groups are read
#                    as building groups (desings/nil/...), as the 8 Dec nil plans were; (4) tarihi/tarihi_bina_hardscape (3 light
#                    grey rings round heritage buildings) reads as paving (yuruyus), not heritage volume (general rule: a layer
#                    named hardscape is paving); (5) yesil_alan/paths (3 rings) read as park paths (master/Layer_49, as his old
#                    yesil_alanlar/path); (6) his new alanlar/tea_area and alanlar/oyun_ve_spor_alani are kept as symbol layers
#                    (KEY_CUT alanlar, as before). v1.16 (8 Dec 2026, Desktop JOB 137 step 4 / 138; his 8 Dec file B19_setB_layers102.svg, 212,109,078 bytes, md5 207B38BF..., artboard 1443.242 units high (was 1435.067: +8.175 at the top; the ev-yol box is unchanged, 6226.64 x 1158.01 units, so every layer lands on the same survey place; the add-on shifts take the new height through _xf_now); Desktop layer comparison logs\\trace_2026-12-02\\newmp102\\layers_102.txt): (1) backgroung_topography (his old Layer_58 renamed: elevation tints + contour strokes) and yesil_alan/greenary/topo_greenery_frame (elevation_bands, contour_lines) are drawing only, not read (v1.15 read them: 43 filled bands of 5.69 km2 under master = 855,142 m2 more green in the working area, and 171 reed / water-plant slab pieces hidden under them); (2) yesil_alan/greenary_edge_mark (80 unfilled rings along his green areas) drawing only, not read (ASSUMED from its name); (3) su/balik_nilufer (2,711 fish and water-lily symbols of 0.1-3 m2) drawing only, not read (v1.15: 73 water slabs of 88 m2; ASSUMED, listed for Aras); (4) begum_su_merdiven/su_olucak (one 112 m2 ring, light water colour, "su olacak" = will be water) not read as a terrace slab (v1.15: a 0.40 m stone slab; ASSUMED, listed for Aras); (5) his new root layer yol_kenari_duzeltme (3 rings, 650 m2, the road grey 928E8D of _hardscape/araba_yolu) reads as araba_yolu/yol_kenari_duzeltme (road; ASSUMED from its name and colour). v1.15 (2 Dec 2026, Desktop first build of the new masterplan: no water on the SE and middle river; the main ring of su_outline, 82,240.6 m2, has no fill and no stroke in the 2 Dec file and was left out): a shape inside a layer whose name holds "outline" is read even with no fill and no stroke; a log line counts them. v1.14 (2 Dec 2026, Desktop check of v1.13: the iskeletas stone paving rings had not moved, 8.1 m off): the iskeletas shift now takes the artboard height too (_xf_now), as the greenary shift does. v1.13 (Aras 2 Dec 2026 20:30 UTC "this is the updated version of masterplan start building its model in pc": B19_setB_layers100.svg of 2 Dec, 177,657,374 bytes, md5 39AA8D1E...; Desktop layer comparison logs\\trace_2026-12-02\\newmp\\step2.txt): (1) his green areas are now vector in the masterplan itself (yesil_alan/greenary_outline, 80 filled rings, 225,531.6 m2), so the 104 green rings of greenary_2026-11-30.svg are no longer laid over them; his planting from that file stays (the new file has no tree layer). (2) a clip outline is a picture area only when its group holds a picture (Layer_58: 2173 clipped contour strokes came in as 15,254 pieces of the key _root). (3) a shape filled with a gradient takes the gradient's first colour (su/su_duzenlenmis_kenarlar and 2 shapes of yol_kenari_ustune_gelen_duzeltme_su were dropped as unfilled). (4) his new water correction yesil_alan/yol_kenari_ustune_gelen_duzeltme_su (6 pieces, all touching his river outline) reads under the arranged-water key (duzenlenmis): ASSUMED from its name and blue fill, listed for Aras. (5) Layer_58 (elevation tints and contour strokes) and su/su_duzenlenmis_kenarlar (gradient bands along the river) are drawing only: not read (ASSUMED, listed for Aras). (6) the add-on files (greenary planting, iskeletas stone rings) follow the artboard, which grew 17.7466 units at the top (they lay 8.11 m off). Before: v1.12 (Aras 30 Nov 2026 11:52-11:55 UTC "i can give you green areas as vectoral drawing", greenary.svg,
#                    "look at the svg as a picture ... from those lines trace a line", v2.17): his green areas are read
#                    from Data\\assets\\plan\\greenary_2026-11-30.svg (GREENARY) as vector rings in place of the B19
#                    Layer_56 grass picture (key master), and his planting there (Layer_4: trees, shrubs, hedges,
#                    perennials, wet-edge grasses, rocks) in place of the planting kept from masterplan_Latest.svg
#                    (agaclar-2/PLANTING_v13_1, agaclar-2/diger_agaclar; tas-2 stones stay kept): one square of its
#                    drawn width (the m in its id) per plant, a hedge as a row of them along its length; GREENARY_XF
#                    places greenary units on B19's (laptop registration check, logs\\greenary_registration_2026-11-30.txt)
# v1.11 (Aras 29 Nov 23:53 UTC "new svg is over here please implement it", C:\Users\Administrator\Downloads\B19_setB_layers100.svg, 247,227,993 bytes, MD5 00DB2AEC77DAE1FC7B6FA5806A2D83BF; laptop layer check logs\svg_B19_layers_2026-11-30.txt: same place and scale, the ev-yol box 6226.644 x 1158.011 units in both files): reads Data\assets\plan\B19_setB_layers100.svg (a copy of his file); his trees group agaclar (PLANTING_v13_1 trees, diger_agaclar, tas-2 stones) is not in it, so those layers are KEPT from masterplan_Latest.svg (KEEP_KEYS, taken once from its cache into masterplan_keep.json; defaults posted to him 30 Nov 00:5x UTC); his new _hardscape/hrdscape_png picture is read as circulation paving, _hardscape/araba_yolu keeps the key araba_yolu; his new merdiven and kotlar layers are drawing only (KEY_CUT); v1.10 (Aras 24 Nov 22:20 UTC (Aras 24 Nov 22:20 UTC "latest svg is here C:\Users\Administrator\Downloads\masterplan_Latest.svg please do whatever you need to do"): reads Data\assets\plan\masterplan_Latest.svg (a copy of his file); his renamed / regrouped layers answer to the keys AcBuild and the pages read (KEY_ALIAS, rows marked v1.10); layers nothing reads yet (alanlar, agaclar/diger_agaclar, su/sazlik, agaclar/tas-2, teras/egim_yonu) are kept under their own short keys only, so a deeper group name inside them can never be taken for a built layer; up to 3,000,000 pieces (MAX_PIECES); v1.9 (AcBuild v1.18 run 15 Nov: no bridge was built): his bridge outlines (kopruler/path-2 polygons, drawn with no fill and no stroke) kept as closed rings without paint (they draw nothing; AcBuild builds the bridges on them); v1.8   # v1.8 (Aras 15 Nov 18:56 UTC masterplan2.svg): his layer yol_kenar is now yol_kenari, aliased back;
GH_LABEL = "MasterplanBase"
OUT_FOLDER = "bergama_masterplanbase"
LOG_NAME = "bergama_masterplanbase_log.txt"
GH_INPUTS = {"rebuild": "bool"}
BERGAMA_ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
OUT_DIR = os.path.join(BERGAMA_ROOT, "output", OUT_FOLDER)
CACHE_DIR = os.path.join(BERGAMA_ROOT, "cached", OUT_FOLDER)
LOG_DIR = os.path.join(BERGAMA_ROOT, "logs")
MP_FILE = "masterplan.json"
MP_SVG = os.path.join("Assets", "plan_sources", "plan", "B19_setB_layers123-son.svg")   # v1.25 (v1.21-v1.24: B19_setB_layers130svg.svg; v1.18-v1.20: B19_setB_layers123.3.svg; v1.17: B19_setB_layers103.svg; v1.16: B19_setB_layers102.svg;v1.11-v1.15: B19_setB_layers100.svg; v1.10: masterplan_Latest.svg; v1.5-v1.9: master.svg)
KEEP_SVG = "masterplan_Latest.svg"           # v1.11: layers his new file no longer has are kept from this file's cache
KEEP_KEYS = ("agaclar-2",)                   # v1.11: his trees, other trees and tas-2 stones (agaclar -> agaclar-2)
GREENARY = os.path.join("Assets", "plan_sources", "plan", "greenary_2026-11-30.svg")   # v1.12: his vector green + planting
GREENARY_XF = (1.0, 0.0, 0.0, 1.0, -294.0, 4.0)   # v1.12: greenary SVG units -> B19 SVG units: a pure shift (laptop
#                    JOB 62, logs\\greenary_registration_2026-11-30.txt: artboards 7086.61 vs 7216.46 units wide; best fit
#                    scale 1.0000, no rotation, x - 294.0, y + 4.0 units; green IoU 0.15 -> 0.84, edge mean 0.68 m)
ISKELE = os.path.join("Assets", "plan_sources", "plan", "iskeletas_rings_2026-11-30.json")   # v1.12: his river-edge stone
#                    paving (Aras 30 Nov 12:09-12:11 UTC iskeletas.svg, "stone pavement at the edge of the river to people
#                    to walk on top"), traced once from his file (Chromium render 4 px/unit, marching squares, 0.02 u)
ISKELE_XF = (1.0, 0.0, 0.0, 1.0, 34.0, 346.0)   # v1.12: iskeletas SVG units -> B19 SVG units: a pure shift (laptop
#                    JOB 64, logs\\iskeletas_registration_2026-11-30.txt: against the traced B19 iskele_kenari picture,
#                    scale 1.0000, no rotation, x + 34.0, y + 346.0 units; IoU 0.000 -> 0.943, edge mean 0.32 m, max 5.4 m)
XF_VBOX_H = 1417.3199538   # v1.13: the artboard height (SVG units) both shifts above were fitted on (30 Nov file). His
#                    2 Dec file's artboard grew at the top by 17.7466 units (viewBox height 1435.0665538; Desktop
#                    newmp\\step2b.txt: every add-on piece lay 8.11 m off, best fits +17.27 / +18.40 units in y), so the
#                    shifts take the change of the artboard height on y (_xf_now)
VBOX_H = [None]
XF_BOX0 = (94.356, 46.457 - (1443.242 - XF_VBOX_H))   # v1.17: the ev-yol box corner (x0, y0, SVG units) the add-on
#                    shifts were fitted on: the 8 Dec layers102 box corner (94.356, 46.457, its cache svg_box) less the
#                    +25.9220 y the v1.13 artboard rule gave there (so layers102 is placed exactly as by v1.16)
BOX0 = [None]                                # v1.17: the ev-yol box corner of the file being read
ISKELE_KEY = "yuruyus/iskele_kenari"          # v1.12: B19 _hardscape/iskele_kenari (KEY_ALIAS) = the same stone edge
GREEN_FILL = "8DC677"                         # v1.12: his green areas' fill in greenary.svg (Layer_1)
GREEN_KEY = "master"                          # v1.12: they replace this key (the B19 Layer_56 grass picture)
PLANT_KEY = "agaclar-2/PLANTING_v13_1/"       # v1.12: his plants under the keys AcBuild reads as planting
PLANT_SP = {"trees_tamarisk": "trees_tamarisk", "trees_willow": "trees_willow",
            "trees_shade_plane_ash": "trees_shade_plane_ash", "trees_screen_evergreen": "trees_screen_evergreen",
            "hedges": "trees_hedge", "flowering_shrubs": "trees_flowering_shrub",
            "large_flowering_shrubs": "trees_large_shrub", "perennials": "trees_perennial",
            "wet_edge_grasses": "trees_wet_grass"}   # v1.12: his Layer_4 group -> AcBuild species
ROCK_KEY = "su/kaya/greenary_rocks"           # v1.12: his Layer_4 rocks: boulders (AcBuild: kaya = rock)
TREE_LAYER = os.path.join("Assets", "plan_sources", "plan", "tree_layer_v34_123_3.svg")   # v1.21 (v1.20: v28). v1.19: his trees on the green areas
TREE_XF = (1.0, 0.0, 0.0, 1.0, 11.9258, 0.4387)   # v1.21: v34 is on the 123.3 artboard; 123.3 -> 130 measured (card x55)
GREEN_CLIP = True                              # v1.21: his green pieces = the clip of these groups (see VERSION)
GREEN_CLIP_IDS = ("greenary_topo_image",)
GREEN_CLIP_KEY = "greenary_outline"            # read under this name, as his 123.3 layer
GREEN_SNAP = (0.0, 0.0)                        # v1.22: as he placed it (v1.21: +1.1885, -0.7347 onto the rest of the plan)
GREEN_N = [0, 0, 0]                            # rings, clip groups, hill groups walked (v1.23)
GREEN_HILLS = ("grass_hills_south_bank",)      # v1.23: groups inside GREEN_CLIP_IDS that are read (in the same place)
SEAT_LAYER = "LAYER_edge_seating_in_kerb_walls"   # v1.23
SEAT_FILL = {"EAEAEA": "seat_pave", "E8CDB8": "seat_low", "C9B899": "seat_high"}   # v1.23: his fills -> part
# v1.20 TREE_XF = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0): v28 is on the 123.3 artboard (v1.19: v27, 1222.1 -> 123.3: 0, -260.626)
TREE_SP = {"plane": "trees_shade_plane_ash", "ash": "trees_shade_plane_ash", "willow": "trees_willow",
           "olive": "trees_olive", "stone_pine": "trees_stone_pine", "tamarisk": "trees_tamarisk",
           "shrub": "trees_hedge"}               # v1.19: data-species -> AcBuild species (reed: not read)
KEEP_DROP = ("agaclar-2/PLANTING_v13_1", "agaclar-2/diger_agaclar")   # v1.12: kept layers his greenary replaces
HEDGE_ASPECT = 2.0                            # v1.12: a plant symbol this much longer than wide is a row of plants
KEEP_FILE = "masterplan_keep.json"           # v1.11: those layers, taken once from the masterplan.json of KEEP_SVG
MP_SVG_GLOB = os.path.join("Assets", "plan_sources", "plan", "B19_setB_layers*.svg")
BASEMAP_CACHE = os.path.join("cached", "bergama_basemap", "basemap_layers.json")
PLACE_GROUP = "ev-yol"                       # his existing roads + buildings: their box = site_alan turned flat
CHECK_GROUP = "existing_buildings"
MAX_A_M2 = 200000.0                          # v1.4: a picture-area outline bigger than this (survey m2) is not drawn
MAX_PIECES = 3000000   # v1.10: his 25 Nov file holds ~300,000 drawn pieces (was 400000)                          # v1.2: run 1 read 42,255; more means the SVG loops (memory guard)
CURVE_STEP_M = 0.5                           # m between points on a flattened curve (at most 24 per piece)
SKIP_TAGS = ("defs", "clipPath", "symbol", "style", "metadata", "title", "desc", "mask", "pattern", "linearGradient",
             "radialGradient", "filter")
# fills for the clipped picture areas (his textures are pictures: no fill colour in the file); OUR picks from the
# project palette, a page may pass its own (style["area"])
AREA_FILL = {"teras": "CDBFA3", "iskele_kenari": "BFAE92", "kesin_yesil": "A9B98A", "belki_yesil": "C4CFA8",
             "ana_su": "A2B6B5", "su": "A2B6B5", "bitki2": "9EAF85", "kanopi": "D8D6D2"}
AREA_DEFAULT = "D6D0C4"
# v1.6: his 15 Nov 16:15 file renamed or moved some layers; each new key answers to the key the pages read (the
# first matching row wins, whole key or its start up to a "/"); "master/path" is his unnamed Layer_49 (a pale green
# piece called "path", which the Sections script would take for a bridge): it keeps the layer's own id
KEY_ALIAS = (("su/su_duzenlenmis_kenarlar", "su/su-2/su_texture/duzenlenmis/kenarlar"),   # v1.24: his arranged water
             ("assets/alanlar", "alanlar"), ("assets/sera", "sera"),         # v1.18: his alanlar under assets; greenhouses
             ("_proposed_buildings/proposed_revised", "desings"),            # v1.17 (3): revision wrapper of his groups
             ("tarihi/tarihi_bina_hardscape", "yuruyus/bina_cerceve"),        # v1.17 (4): paving round heritage buildings
             ("yesil_alan/paths", "master/Layer_49"),                         # v1.17 (5): park paths
             ("ev-yol/existing_roads", "ev-yol/aras/existing_roads"),          # v1.10: masterplan_Latest.svg rows
             ("ev-yol/existing_buildings", "ev-yol/aras/existing_buildings"),  # (old file: ev-yol/aras/...)
             ("ev-yol/evler", "builts2"), ("ev-yol/araba_yolu", "araba_yolu"),  # old: Layer_2/builts2, araba_yolu
             ("su/sazlik", "sazlik"),                                         # reed bed: new, not built yet
             ("_hardscape/hardscape_general_circulation", "yuruyus/circulation"),
             ("_hardscape/iskele_kenari", "yuruyus/iskele_kenari"), ("_hardscape/bina_etrafi", "yuruyus/bina_cerceve"),
             ("_hardscape/araba_yolu", "araba_yolu"),                         # v1.11: B19_setB_layers100.svg
             ("yol_kenari_duzeltme", "araba_yolu/yol_kenari_duzeltme"),       # v1.16: his road-edge fix (road grey)
             ("_hardscape/hrdscape_png", "yuruyus/circulation"),              # v1.11: his new paving picture
             ("_hardscape", "yuruyus"),
             ("tarihi/heritage", "heritage"), ("tarihi/kizil_avlu", "kizil_avlu"), ("tarihi", "heritage"),
             ("yesil_alan/yol_kenari_ustune_gelen_duzeltme_su", "su/su-2/su_texture/duzenlenmis/yol_kenari_duzeltme"),   # v1.13
             ("yesil_alan/kesin_yesil_alan", "master/kesin_yesil"), ("yesil_alan/belki_yesil_alan", "master/belki_yesil"),
             ("yesil_alan/begum_yesil_alan", "master/begum_yesil"),
             ("yesil_alan/yesil_alanlar/path", "master/Layer_49"),           # old: master/Layer_49 (unnamed) + path
             ("yesil_alan/ekstra_greenary_alanlar", "doldrurma"),             # old: doldrurma (green)
             ("yesil_alan/greenary_topo_image/grass_hills_south_bank", "grass_hills"),   # v1.23
             ("yesil_alan/green_edge_sitting/LAYER_green_edge_kerb_NON_WALKABLE_only", "green_kerb"),   # v1.23
             ("yesil_alan/green_edge_sitting/LAYER_edge_seating_in_kerb_walls", "edge_seat"),   # v1.23
             ("yesil_alan/green_edge_sitting", "green_edge_other"),   # v1.23
             ("yesil_alan", "master"),   # yesil_alanlar (old Layer_49), yesil_alan_duzeltmeleri (old Layer_50),
                                         # yol_kenari_yesil_alan_eklemeleri: green areas, as the old unnamed master pieces
             ("_proposed_buildings", "desings"), ("teras/egim_yonu", "egim_yonu"), ("bisiklet_yolu", "bisiklet"),
             ("teras", "teras_-_canopy/teras"), ("kanopi", "teras_-_canopy/kanopi"), ("kopruler/path-2", "kopruler/path"),
             ("agaclar", "agaclar-2"), ("circulation", "yuruyus/circulation"), ("master/path", "master/Layer_49"),
             ("master/yol_kenari", "master/yol_kenar"))   # v1.8: his 18:56 file renamed yol_kenar to yol_kenari
KEY_CUT = (("sera", 0), ("alanlar", 1), ("agaclar-2/diger_agaclar", 0), ("sazlik", 0), ("agaclar-2/tas-2", 0), ("egim_yonu", 0),
           ("merdiven", 0), ("kotlar", 0))   # v1.11: his new merdiven / kotlar layers: drawing only
# v1.10: (key start, levels kept below it): his new layers that nothing reads yet
SKIP_IDS = ("working_area", "Layer_58", "agac", "topo_labels",   # v1.24: su_duzenlenmis_kenarlar read (arranged water)
              # v1.21 (v1.23: green_edge_sitting read)
           
            "backgroung_topography", "topo_greenery_frame", "greenary_edge_mark", "balik_nilufer", "su_olucak",
            "kritik", "greenary")   # v1.17 (2): his overlay photos + the topographic greenery picture. v1.16:
#                    + his 8 Dec drawing-only groups (VERSION line (1)-(4)). v1.13: + Layer_58 (his elevation tints and contour
#                    strokes: drawing only) + su/su_duzenlenmis_kenarlar (5 gradient bands of 721-1389 m2 along his river,
#                    only 430 of their 5,149 m2 inside his river outline: read as edge shading, NOT built; ASSUMED, asked)
_SKIP_IDS_V112 = ("working_area",)                 # v1.6: our own dashed line in master.svg (MasterplanAI); pages draw it
SOFT_KEYS, SOFT_MIX = ("agaclar-2", "assets"), 0.3   # v1.6: trees + bushes at 70 %: colour mixed 30 % to white

_NUM = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
SVGNS = "{http://www.w3.org/2000/svg}"
XLINK = "{http://www.w3.org/1999/xlink}href"
ID = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)


# ================================================================ SVG geometry (copied from PlanToRhino v2.1)
def mat_mul(a, b):
    return (a[0] * b[0] + a[2] * b[1], a[1] * b[0] + a[3] * b[1],
            a[0] * b[2] + a[2] * b[3], a[1] * b[2] + a[3] * b[3],
            a[0] * b[4] + a[2] * b[5] + a[4], a[1] * b[4] + a[3] * b[5] + a[5])


def mat_pt(m, p):
    return (m[0] * p[0] + m[2] * p[1] + m[4], m[1] * p[0] + m[3] * p[1] + m[5])


def mat_scale(m):
    return math.sqrt(abs(m[0] * m[3] - m[1] * m[2])) or 1.0


def parse_transform(s):
    m = ID
    for name, args in re.findall(r"(\w+)\s*\(([^)]*)\)", s or ""):
        v = [float(x) for x in _NUM.findall(args)]
        if name == "matrix" and len(v) == 6:
            t = tuple(v)
        elif name == "translate":
            t = (1.0, 0.0, 0.0, 1.0, v[0], v[1] if len(v) > 1 else 0.0)
        elif name == "scale":
            t = (v[0], 0.0, 0.0, v[1] if len(v) > 1 else v[0], 0.0, 0.0)
        elif name == "rotate":
            a = math.radians(v[0])
            r = (math.cos(a), math.sin(a), -math.sin(a), math.cos(a), 0.0, 0.0)
            if len(v) == 3:
                t = mat_mul((1.0, 0.0, 0.0, 1.0, v[1], v[2]), mat_mul(r, (1.0, 0.0, 0.0, 1.0, -v[1], -v[2])))
            else:
                t = r
        elif name == "skewX":
            t = (1.0, 0.0, math.tan(math.radians(v[0])), 1.0, 0.0, 0.0)
        elif name == "skewY":
            t = (1.0, math.tan(math.radians(v[0])), 0.0, 1.0, 0.0, 0.0)
        else:
            continue
        m = mat_mul(m, t)
    return m


def parse_css(text):
    out = {}
    text = re.sub(r"/\*.*?\*/", "", text or "", flags=re.S)
    for sel, body in re.findall(r"([^{}]+)\{([^}]*)\}", text):
        decl = {}
        for part in body.split(";"):
            if ":" in part:
                k, v = part.split(":", 1)
                decl[k.strip().lower()] = v.strip()
        for s_ in sel.split(","):
            s_ = s_.strip()
            if s_.startswith("."):
                out.setdefault(s_[1:], {}).update(decl)
    return out


def hex_of(v):
    """an SVG paint -> 'RRGGBB' or None (none, url(...), unknown)"""
    if not v:
        return None
    v = v.strip().lower()
    if v in ("none", "transparent") or v.startswith("url("):
        return None
    if v.startswith("#"):
        h = v[1:]
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        return h[:6].upper() if len(h) >= 6 else None
    if v.startswith("rgb"):
        n = [float(x) for x in _NUM.findall(v)[:3]]
        if "%" in v:
            n = [x * 2.55 for x in n]
        return "%02X%02X%02X" % tuple(int(round(max(0, min(255, x)))) for x in n) if len(n) == 3 else None
    return {"black": "000000", "white": "FFFFFF", "red": "FF0000", "green": "008000", "blue": "0000FF",
            "gray": "808080", "grey": "808080"}.get(v)


def path_segments(d):
    """SVG path data -> [(closed, [start, ('L', p) | ('C', c1, c2, p), ...])] (PlanToRhino v2.1)"""
    toks = re.findall(r"[MmZzLlHhVvCcSsQqTtAa]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?", d or "")
    subs, cur, pos, start = [], None, (0.0, 0.0), (0.0, 0.0)
    i, cmd, last_c, last_q = 0, None, None, None

    def num():
        nonlocal i
        v = float(toks[i])
        i += 1
        return v
    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            cmd = t
            i += 1
            if cmd in "Zz":
                if cur is not None:
                    subs.append((True, cur))
                    cur = None
                pos = start
                last_c = last_q = None
                continue
        elif cmd is None:
            i += 1
            continue
        rel = cmd.islower()
        c = cmd.upper()
        ox, oy = pos if rel else (0.0, 0.0)
        if c == "M":
            p = (num() + ox, num() + oy)
            if cur is not None:
                subs.append((False, cur))
            cur, pos, start = [p], p, p
            cmd = "l" if rel else "L"
            last_c = last_q = None
            continue
        if cur is None:
            cur = [pos]
        if c == "L":
            p = (num() + ox, num() + oy)
            cur.append(("L", p))
            last_c = last_q = None
        elif c == "H":
            p = (num() + ox, pos[1])
            cur.append(("L", p))
            last_c = last_q = None
        elif c == "V":
            p = (pos[0], num() + oy)
            cur.append(("L", p))
            last_c = last_q = None
        elif c == "C":
            c1 = (num() + ox, num() + oy)
            c2 = (num() + ox, num() + oy)
            p = (num() + ox, num() + oy)
            cur.append(("C", c1, c2, p))
            last_c, last_q = c2, None
        elif c == "S":
            c1 = (2 * pos[0] - last_c[0], 2 * pos[1] - last_c[1]) if last_c else pos
            c2 = (num() + ox, num() + oy)
            p = (num() + ox, num() + oy)
            cur.append(("C", c1, c2, p))
            last_c, last_q = c2, None
        elif c in "QT":
            if c == "Q":
                q = (num() + ox, num() + oy)
            else:
                q = (2 * pos[0] - last_q[0], 2 * pos[1] - last_q[1]) if last_q else pos
            p = (num() + ox, num() + oy)
            c1 = (pos[0] + 2.0 / 3.0 * (q[0] - pos[0]), pos[1] + 2.0 / 3.0 * (q[1] - pos[1]))
            c2 = (p[0] + 2.0 / 3.0 * (q[0] - p[0]), p[1] + 2.0 / 3.0 * (q[1] - p[1]))
            cur.append(("C", c1, c2, p))
            last_q, last_c = q, None
        elif c == "A":
            rx, ry, phi = abs(num()), abs(num()), num()
            fa, fs = num(), num()
            p = (num() + ox, num() + oy)
            cur.extend(arc_to_cubics(pos, rx, ry, phi, fa != 0, fs != 0, p))
            last_c = last_q = None
        else:
            i += 1
            continue
        pos = p
    if cur is not None and len(cur) > 1:
        subs.append((False, cur))
    return [(cl, s) for cl, s in subs if len(s) > 1]


def arc_to_cubics(p0, rx, ry, phi, large, sweep, p1):
    """SVG elliptical arc -> cubic pieces (W3C implementation notes F.6; PlanToRhino v2.1)"""
    if rx == 0 or ry == 0 or p0 == p1:
        return [("L", p1)]
    ph = math.radians(phi)
    cp, sp = math.cos(ph), math.sin(ph)
    dx, dy = (p0[0] - p1[0]) / 2.0, (p0[1] - p1[1]) / 2.0
    x1, y1 = cp * dx + sp * dy, -sp * dx + cp * dy
    lam = (x1 * x1) / (rx * rx) + (y1 * y1) / (ry * ry)
    if lam > 1:
        rx, ry = rx * math.sqrt(lam), ry * math.sqrt(lam)
    num_ = rx * rx * ry * ry - rx * rx * y1 * y1 - ry * ry * x1 * x1
    den = rx * rx * y1 * y1 + ry * ry * x1 * x1
    co = math.sqrt(max(0.0, num_ / den)) if den else 0.0
    if large == sweep:
        co = -co
    cx1, cy1 = co * rx * y1 / ry, -co * ry * x1 / rx
    cx, cy = cp * cx1 - sp * cy1 + (p0[0] + p1[0]) / 2.0, sp * cx1 + cp * cy1 + (p0[1] + p1[1]) / 2.0
    ang = lambda ux, uy, vx, vy: math.atan2(ux * vy - uy * vx, ux * vx + uy * vy)
    t1 = ang(1, 0, (x1 - cx1) / rx, (y1 - cy1) / ry)
    dt = ang((x1 - cx1) / rx, (y1 - cy1) / ry, (-x1 - cx1) / rx, (-y1 - cy1) / ry)
    if not sweep and dt > 0:
        dt -= 2 * math.pi
    elif sweep and dt < 0:
        dt += 2 * math.pi
    n = max(1, int(math.ceil(abs(dt) / (math.pi / 2))))
    out, h = [], dt / n
    k = 4.0 / 3.0 * math.tan(h / 4.0)
    E = lambda t: (cx + rx * math.cos(t) * cp - ry * math.sin(t) * sp, cy + rx * math.cos(t) * sp + ry * math.sin(t) * cp)
    D = lambda t: (-rx * math.sin(t) * cp - ry * math.cos(t) * sp, -rx * math.sin(t) * sp + ry * math.cos(t) * cp)
    for j in range(n):
        a, b = t1 + j * h, t1 + (j + 1) * h
        pa, pb, da, db = E(a), E(b), D(a), D(b)
        out.append(("C", (pa[0] + k * da[0], pa[1] + k * da[1]), (pb[0] - k * db[0], pb[1] - k * db[1]),
                    p1 if j == n - 1 else pb))
    return out


def shape_subpaths(tag, el):
    """rect / circle / ellipse / line / polygon / polyline -> the form of path_segments (PlanToRhino v2.1)"""
    f = lambda k, dflt=0.0: float(_NUM.findall(el.get(k, "") or "")[0]) if _NUM.findall(el.get(k, "") or "") else dflt
    if tag == "rect":
        x, y, w, h = f("x"), f("y"), f("width"), f("height")
        if w <= 0 or h <= 0:
            return []
        return [(True, [(x, y), ("L", (x + w, y)), ("L", (x + w, y + h)), ("L", (x, y + h))])]
    if tag in ("circle", "ellipse"):
        cx, cy = f("cx"), f("cy")
        rx = f("r") if tag == "circle" else f("rx")
        ry = f("r") if tag == "circle" else f("ry")
        if rx <= 0 or ry <= 0:
            return []
        k = 0.5522847498
        P = [(cx + rx, cy), ("C", (cx + rx, cy + k * ry), (cx + k * rx, cy + ry), (cx, cy + ry)),
             ("C", (cx - k * rx, cy + ry), (cx - rx, cy + k * ry), (cx - rx, cy)),
             ("C", (cx - rx, cy - k * ry), (cx - k * rx, cy - ry), (cx, cy - ry)),
             ("C", (cx + k * rx, cy - ry), (cx + rx, cy - k * ry), (cx + rx, cy))]
        return [(True, P)]
    if tag == "line":
        return [(False, [(f("x1"), f("y1")), ("L", (f("x2"), f("y2")))])]
    if tag in ("polygon", "polyline"):
        v = [float(x) for x in _NUM.findall(el.get("points", ""))]
        pts = list(zip(v[0::2], v[1::2]))
        if len(pts) < 2:
            return []
        return [(tag == "polygon", [pts[0]] + [("L", p) for p in pts[1:]])]
    return []


def flat(m, s, upm):
    """one subpath through m, its curves as points about CURVE_STEP_M apart (upm = SVG units per m)"""
    P = [mat_pt(m, s[0])]
    for seg in s[1:]:
        if seg[0] == "L":
            P.append(mat_pt(m, seg[1]))
            continue
        a, c1, c2, b = P[-1], mat_pt(m, seg[1]), mat_pt(m, seg[2]), mat_pt(m, seg[3])
        L = math.hypot(c1[0] - a[0], c1[1] - a[1]) + math.hypot(c2[0] - c1[0], c2[1] - c1[1]) + \
            math.hypot(b[0] - c2[0], b[1] - c2[1])
        n = max(1, min(24, int(L / (CURVE_STEP_M * upm))))
        for j in range(1, n + 1):
            t = j / float(n)
            u = 1 - t
            P.append((u * u * u * a[0] + 3 * u * u * t * c1[0] + 3 * u * t * t * c2[0] + t * t * t * b[0],
                      u * u * u * a[1] + 3 * u * u * t * c1[1] + 3 * u * t * t * c2[1] + t * t * t * b[1]))
    return P


def local(tag):
    return tag.split("}", 1)[-1] if isinstance(tag, str) else ""


# ================================================================ placing (PlanToRhino v2.1 site_turn, world_matrix)
def site_turn(site):
    best = None
    for a, b in zip(site, site[1:] + site[:1]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if best is None or L > best[0]:
            best = (L, b[0] - a[0], b[1] - a[1])
    _, vx, vy = best
    if vx < 0:
        vx, vy = -vx, -vy
    return -math.atan2(vy, vx)


def world_matrix(site, rect, notes):
    """SVG units -> survey m: the SVG box rect (x, y, w, h) IS site_alan turned flat (long side horizontal)"""
    rot = site_turn(site)
    ca, sa = math.cos(rot), math.sin(rot)
    ox, oy = site[0]
    turned = [(ox + ca * (p[0] - ox) - sa * (p[1] - oy), oy + sa * (p[0] - ox) + ca * (p[1] - oy)) for p in site]
    x0, y0 = min(p[0] for p in turned), min(p[1] for p in turned)
    x1, y1 = max(p[0] for p in turned), max(p[1] for p in turned)
    rx, ry, rw, rh = rect
    sx, sy = rw / (x1 - x0), rh / (y1 - y0)
    s = (sx + sy) / 2.0
    notes.append(u"placing: the SVG box %.2f x %.2f units = site_alan %.1f x %.1f m turned flat (%.4f units per m; "
                 u"width and height agree to %.2f %%)" % (rw, rh, x1 - x0, y1 - y0, s, abs(sx - sy) / s * 100.0))
    if abs(sx - sy) / s > 0.01:
        notes.append(u"FLAG placing: the box's width and height scales differ by %.1f %%: is %s still cut at "
                     u"site_alan?" % (abs(sx - sy) / s * 100.0, PLACE_GROUP))
    A = (1.0 / s, 0.0, 0.0, -1.0 / s, x0 - rx / s, y0 + (ry + rh) / s)
    Ri = (ca, -sa, sa, ca, ox - ca * ox - sa * oy, oy + sa * ox - ca * oy)
    return mat_mul(Ri, A), s


# ================================================================ read the SVG
def read_svg(path, log):
    """every piece in SVG units: (layers {key: [[kind, fill, stroke, width units, pts]]}, texts, box of PLACE_GROUP)"""
    import xml.etree.ElementTree as ET
    tree_ = []
    for ev, el in ET.iterparse(path, events=("end",)):  # the pictures' data dropped as read (the file is mostly them)
        if local(el.tag) == "image":
            for k_ in list(el.attrib):
                if k_.endswith("href"):
                    el.attrib[k_] = ""
        tree_.append(el) if local(el.tag) == "svg" else None
    root = tree_[-1]
    try:                                                  # v1.13: the artboard height (his add-on files are placed
        VBOX_H[0] = float(_NUM.findall(root.get("viewBox") or "")[3])   # by a shift fitted to the 30 Nov artboard)
    except Exception:
        VBOX_H[0] = None
    ids, css = {}, {}
    for el in root.iter():
        i_ = el.get("id")
        if i_:
            ids[i_] = el
        if local(el.tag) == "style":
            css.update(parse_css(el.text or ""))
    layers, texts, box = {}, [], [1e18, 1e18, -1e18, -1e18]
    n = {"pieces": 0, "areas": 0, "stamps": 0, "texts": 0}

    def style_of(el, st):
        s = dict(st)
        for c in (el.get("class") or "").split():
            s.update(css.get(c, {}))
        for part in (el.get("style") or "").split(";"):
            if ":" in part:
                k, v = part.split(":", 1)
                s[k.strip().lower()] = v.strip()
        for k in ("fill", "stroke", "stroke-width", "display", "visibility"):
            if el.get(k) is not None:
                s[k] = el.get(k)
        return s

    def named(i_):
        return bool(i_) and not re.match(r"^(Layer_\d+|g\d*|_?x?\d.*)$", i_)

    def add(key, rec, m):
        key = alias(key)
        tot[0] += 1
        if tot[0] > MAX_PIECES:                         # v1.2: a hard stop instead of filling the PC's memory
            raise RuntimeError(u"more than %d pieces read: the SVG repeats itself (a <use> loop?); stopped" % MAX_PIECES)
        layers.setdefault(key, []).append(rec)
        if key.split("/")[0] == PLACE_GROUP:
            for p in rec[4]:
                box[0], box[1] = min(box[0], p[0]), min(box[1], p[1])
                box[2], box[3] = max(box[2], p[0]), max(box[3], p[1])

    def alias(key):
        for new, old in KEY_ALIAS:
            if key == new or key.startswith(new + "/"):
                key = old + key[len(new):]
                break
        for t_, n_ in KEY_CUT:                          # v1.10: layers nothing builds: short keys only
            if key == t_ or key.startswith(t_ + "/"):
                return u"/".join(key.split("/")[:len(t_.split("/")) + n_])
        return key

    def quad(m, w, h):
        return [mat_pt(m, q) for q in ((0, 0), (w, 0), (w, h), (0, h))]

    tot = [0]

    def walk(el, m, chain, st, clipped, depth=0, via=()):
        for ch in el:
            tag = local(ch.tag)
            if tag in SKIP_TAGS or depth > 60 or ch.get("id") in SKIP_IDS:
                continue
            s = style_of(ch, st)
            if s.get("display") == "none" or s.get("visibility") == "hidden":
                continue
            mm = mat_mul(m, parse_transform(ch.get("transform")))
            key = u"/".join(chain) or u"_root"
            if GREEN_CLIP and tag == "g" and ch.get("id") in GREEN_CLIP_IDS:   # v1.21: his green pieces = the clip
                mg_ = mat_mul(mm, (1.0, 0.0, 0.0, 1.0, GREEN_SNAP[0], GREEN_SNAP[1]))
                kg_ = u"/".join(chain + [GREEN_CLIP_KEY])
                for d_ in ch.iter():
                    cpg_ = re.search(r"url\(\s*#([^)\s]+)\s*\)", d_.get("clip-path") or "")
                    if not cpg_ or cpg_.group(1) not in ids:
                        continue
                    GREEN_N[1] += 1
                    mgd_ = mat_mul(mg_, parse_transform(d_.get("transform"))) if d_ is not ch else mg_
                    for sh in ids[cpg_.group(1)]:
                        t_ = local(sh.tag)
                        subs = path_segments(sh.get("d")) if t_ == "path" else shape_subpaths(t_, sh)
                        m2 = mat_mul(mgd_, parse_transform(sh.get("transform")))
                        for cl_, sp in subs:
                            P = flat(m2, sp, UPM[0])
                            if len(P) >= 3:
                                add(kg_, ["r", "F3FCE6", None, 0.0, P], m2)
                                n["pieces"] += 1
                                GREEN_N[0] += 1
                for hg_ in ch.iter():                     # v1.23: his grass hills, read where he placed them
                    if local(hg_.tag) == "g" and hg_.get("id") in GREEN_HILLS:
                        GREEN_N[2] += 1
                        wr_ = ET.Element("g", {"id": ch.get("id")})
                        wr_.append(hg_)
                        walk(wr_, mg_, chain + [ch.get("id")], s, clipped, depth + 1, via)
                continue
            if tag in ("g", "a", "switch"):
                i_ = ch.get("id")
                c2 = chain + [i_] if named(i_) else chain
                cp = re.search(r"url\(\s*#([^)\s]+)\s*\)", ch.get("clip-path") or s.get("clip-path") or "")
                cl2 = clipped
                if cp and cp.group(1) in ids and any(local(d_.tag) in ("image", "use") for d_ in ch.iter()):   # the
                    # clip outline = the area of the pictures inside it (v1.13: only when the group holds a picture)
                    k2 = u"/".join(c2) or u"_root"
                    for sh in ids[cp.group(1)]:
                        t_ = local(sh.tag)
                        subs = path_segments(sh.get("d")) if t_ == "path" else shape_subpaths(t_, sh)
                        m2 = mat_mul(mm, parse_transform(sh.get("transform")))
                        for cl_, sp in subs:
                            add(k2, ["a", None, None, 0.0, flat(m2, sp, UPM[0])], m2)
                            n["areas"] += 1
                    cl2 = True
                walk(ch, mm, c2, s, cl2, depth + 1, via)
            elif tag in ("use", "image"):
                x, y = float(ch.get("x") or 0), float(ch.get("y") or 0)
                m2 = mat_mul(mm, (1.0, 0.0, 0.0, 1.0, x, y))
                tgt = ch
                if tag == "use":
                    href = ch.get(XLINK) or ch.get("href") or ""
                    tgt = ids.get(href.lstrip("#"))
                    if tgt is None or href in via:      # v1.2: a <use> that leads back to itself is skipped
                        continue
                    if local(tgt.tag) != "image":       # a group / shape: drawn in place
                        wrap_ = ET.Element("g")
                        wrap_.append(tgt)
                        walk(wrap_, m2, chain, s, clipped, depth + 1, via + (href,))
                        continue
                if not clipped:
                    w_, h_ = float(tgt.get("width") or 0), float(tgt.get("height") or 0)
                    if w_ > 0 and h_ > 0:
                        mt = mat_mul(m2, parse_transform(tgt.get("transform")) if tgt is not ch else ID)
                        add(key, ["s", None, None, 0.0, quad(mt, w_, h_)], m2)
                        n["stamps"] += 1
            elif tag == "text":
                t_ = u"".join(ch.itertext()).strip()
                if t_:
                    sz = float((_NUM.findall(s.get("font-size", "") or "") or [10])[0]) * mat_scale(mm)
                    q = mat_pt(mm, (float(ch.get("x") or 0), float(ch.get("y") or 0)))
                    texts.append([key, t_, q[0], q[1], sz])
                    n["texts"] += 1
            elif tag in ("path", "rect", "circle", "ellipse", "line", "polygon", "polyline"):
                subs = path_segments(ch.get("d")) if tag == "path" else shape_subpaths(tag, ch)
                fill = hex_of(s.get("fill", "#000000"))
                if fill is None:                        # v1.13: a gradient fill takes its first stop colour
                    gm_ = re.search(r"url\(\s*#([^)\s]+)\s*\)", s.get("fill") or "")
                    g_el = ids.get(gm_.group(1)) if gm_ else None
                    for _hop in range(4):               # a gradient may point at another one for its stops
                        if g_el is None or any(local(d_.tag) == "stop" for d_ in g_el):
                            break
                        g_el = ids.get(((g_el.get(XLINK) or g_el.get("href") or "")).lstrip("#"))
                    if g_el is not None and local(g_el.tag) in ("linearGradient", "radialGradient"):
                        for d_ in g_el:
                            if local(d_.tag) == "stop":
                                sc_ = d_.get("stop-color") or (re.search(r"stop-color\s*:\s*([^;]+)", d_.get("style") or "")
                                                               or [None, None])[1]
                                fill = hex_of(sc_)
                                if fill is not None:
                                    n["gradients"] = n.get("gradients", 0) + 1
                                    break
                stroke = hex_of(s.get("stroke"))
                if fill is None and stroke is None and "kopruler" not in chain:   # v1.9: bridge outlines kept
                    if not any("outline" in (c_ or "") for c_ in chain):
                        continue
                    n["unstroked"] = n.get("unstroked", 0) + 1   # v1.15: a shape in an outline layer counts without stroke
                sw = float((_NUM.findall(s.get("stroke-width", "1") or "1") or [1])[0]) * mat_scale(mm)
                if SEAT_LAYER in chain:                   # v1.23: an edge seat part by his fill
                    key = key + u"/" + SEAT_FILL.get(fill or u"", u"seat_other")
                for cl_, sp in subs:
                    P = flat(mm, sp, UPM[0])
                    closed_ = cl_ or (fill is not None and len(P) >= 3)
                    add(key, ["r" if closed_ else "l", fill if closed_ else None, stroke, sw if stroke else 0.0, P],
                        mm)
                    n["pieces"] += 1
    UPM = [2.2]                                          # rough units per m for curve steps (refined after placing)
    walk(root, parse_transform(root.get("transform")), [], {}, False)
    if GREEN_CLIP:
        log.append(u"green pieces (v1.21 GREEN_CLIP): %d ring(s) from the clip of %d group(s) in %s, moved %+.4f, %+.4f "
                   u"SVG units onto the plan; topo bands and contour lines not read; %d hill group(s) read (v1.23)%s" % (
                       GREEN_N[0], GREEN_N[1], u", ".join(GREEN_CLIP_IDS), GREEN_SNAP[0], GREEN_SNAP[1], GREEN_N[2],
                       u"" if GREEN_N[0] else u"; FLAG none found"))
    log.append(u"outline layers (v1.15): %d shape(s) with no fill and no stroke kept (his river ring lost its stroke in the "
               u"2 Dec file)" % n.get("unstroked", 0))
    log.append(u"SVG read: %d pieces, %d clipped picture areas, %d picture stamps, %d texts in %d layers" % (
        n["pieces"], n["areas"], n["stamps"], n["texts"], len(layers)))
    return layers, texts, box


def _xf_now(xf, log, what):
    """v1.17: an add-on shift fitted on the 30 Nov plan, moved with the ev-yol box (v1.13-v1.16: with the artboard
    height, which held only while his plan grew at the top)"""
    if BOX0[0]:
        dx_, dy_ = BOX0[0][0] - XF_BOX0[0], BOX0[0][1] - XF_BOX0[1]
        log.append(u"%s (v1.17): placed %+.4f, %+.4f SVG units with the ev-yol box corner (%.3f, %.3f; fitted on %.3f, "
                   u"%.3f)" % (what, dx_, dy_, BOX0[0][0], BOX0[0][1], XF_BOX0[0], XF_BOX0[1]))
        return (xf[0], xf[1], xf[2], xf[3], xf[4] + dx_, xf[5] + dy_)
    dy_ = (VBOX_H[0] - XF_VBOX_H) if VBOX_H[0] else 0.0
    if abs(dy_) > 1e-6:
        log.append(u"%s (v1.13): placed %+.4f SVG units in y for the artboard height %.4f (fitted on %.4f)" % (
            what, dy_, VBOX_H[0], XF_VBOX_H))
    return (xf[0], xf[1], xf[2], xf[3], xf[4], xf[5] + dy_)


def read_greenary(path, log):
    """v1.12: (green rings in greenary SVG units, plants [(group id, centre, long axis unit, long length units,
    drawn width m)]) from his greenary.svg"""
    import xml.etree.ElementTree as ET
    root = ET.parse(path).getroot()
    rings, plants = [], []
    rx_ = re.compile(r"_([0-9.]+)m$")

    def fill_of(el):
        f_ = el.get("fill")
        if f_ is None:
            m_ = re.search(r"fill\s*:\s*([^;]+)", el.get("style") or "")
            f_ = m_.group(1) if m_ else None
        return hex_of(f_) if f_ else None

    def walk(el, m, top):
        for ch in el:
            tag = local(ch.tag)
            if tag in ("defs", "metadata", "clipPath", "symbol", "style"):
                continue
            mm = mat_mul(m, parse_transform(ch.get("transform")))
            if tag == "g":
                walk(ch, mm, top)
            elif tag == "use" and top is not None and top != "Layer_1":
                i_ = ch.get("id") or u""
                d_ = rx_.search(i_)
                w_, h_ = float(ch.get("width") or 0), float(ch.get("height") or 0)
                if not d_ or w_ <= 0 or h_ <= 0:
                    continue
                m2 = mat_mul(mm, (1.0, 0.0, 0.0, 1.0, float(ch.get("x") or 0), float(ch.get("y") or 0)))
                c_ = mat_pt(m2, (w_ / 2.0, h_ / 2.0))
                o_ = mat_pt(m2, (0.0, 0.0))
                ax_, ay_ = mat_pt(m2, (w_, 0.0)), mat_pt(m2, (0.0, h_))
                lw_ = math.hypot(ax_[0] - o_[0], ax_[1] - o_[1])
                lh_ = math.hypot(ay_[0] - o_[0], ay_[1] - o_[1])
                if lw_ >= lh_:
                    u_, L_, S_ = ((ax_[0] - o_[0]) / (lw_ or 1), (ax_[1] - o_[1]) / (lw_ or 1)), lw_, lh_
                else:
                    u_, L_, S_ = ((ay_[0] - o_[0]) / (lh_ or 1), (ay_[1] - o_[1]) / (lh_ or 1)), lh_, lw_
                plants.append((top, c_, u_, L_ if L_ >= HEDGE_ASPECT * max(S_, 1e-9) else 0.0, float(d_.group(1))))
            elif tag in ("path", "polygon", "rect") and top == "Layer_1":
                if fill_of(ch) != GREEN_FILL:
                    continue
                subs = path_segments(ch.get("d")) if tag == "path" else shape_subpaths(tag, ch)
                for cl_, sp in subs:
                    P = flat(mm, sp, 2.2)
                    if len(P) >= 3:
                        rings.append(P)
    for ch in root:
        if local(ch.tag) != "g":
            continue
        gid = ch.get("id")
        if gid == "Layer_1":
            walk(ch, parse_transform(ch.get("transform")), "Layer_1")
        else:
            m0 = parse_transform(ch.get("transform"))
            for fam in ch:
                if local(fam.tag) == "g":
                    walk(fam, mat_mul(m0, parse_transform(fam.get("transform"))), fam.get("id"))
    log.append(u"greenary (v1.12): %s: %d green ring(s) (fill #%s), %d plant(s): %s" % (
        os.path.basename(path), len(rings), GREEN_FILL, len(plants), u", ".join(
            u"%s %d" % (k_, sum(1 for p_ in plants if p_[0] == k_)) for k_ in sorted(set(p_[0] for p_ in plants)))))
    return rings, plants


def read_tree_layer(path, log):
    """v1.19: [(species, centre, crown edge point)] in the tree layer's own units, one per <use data-species>"""
    import xml.etree.ElementTree as ET
    root = ET.parse(path).getroot()
    out, n_ = [], {}

    def walk(el, m):
        for ch in el:
            tag = local(ch.tag)
            if tag in ("defs", "metadata", "clipPath", "symbol", "style"):
                continue
            mm = mat_mul(m, parse_transform(ch.get("transform")))
            if tag == "g":
                walk(ch, mm)
            elif tag == "use":
                sp_ = ch.get("data-species")
                w_, h_ = float(ch.get("width") or 0), float(ch.get("height") or 0)
                if not sp_ or w_ <= 0 or h_ <= 0:
                    continue
                x_, y_ = float(ch.get("x") or 0), float(ch.get("y") or 0)
                out.append((sp_, mat_pt(mm, (x_ + w_ / 2.0, y_ + h_ / 2.0)), mat_pt(mm, (x_ + w_, y_ + h_ / 2.0))))
                n_[sp_] = n_.get(sp_, 0) + 1
    walk(root, parse_transform(root.get("transform")))
    log.append(u"tree layer (v1.19): %s: %d plant(s): %s" % (os.path.basename(path), len(out), u", ".join(
        u"%s %d" % kv for kv in sorted(n_.items()))))
    return out


def site_alan(log):
    p = os.path.join(BERGAMA_ROOT, BASEMAP_CACHE)
    if not os.path.isfile(p):
        raise RuntimeError(u"%s missing: press Basemap once (it caches site_alan), then this" % p)
    with open(p, encoding="utf-8") as f:
        fr = json.load(f).get("frame")
    if not fr or len(fr) < 4:
        raise RuntimeError(u"no site_alan frame in %s" % p)
    log.append(u"site_alan from the Basemap cache: %s" % u", ".join(u"(%.1f, %.1f)" % tuple(q[:2]) for q in fr[:4]))
    return [tuple(q[:2]) for q in fr[:4]]


def svg_file(log):
    """only Aras's masterplan (master.svg since v1.5); no fallback to another SVG"""
    p = os.path.join(BERGAMA_ROOT, MP_SVG)
    if not os.path.isfile(p):
        others = sorted(os.path.basename(f) for f in glob.glob(os.path.join(BERGAMA_ROOT, MP_SVG_GLOB)))
        raise RuntimeError(u"Aras's masterplan SVG is missing: press MasterplanAI first (it writes master.svg into %s "
                           u"from his newest masterplan.svg), then MasterplanBase (other SVGs there, not used: %s)"
                           % (os.path.dirname(p), u", ".join(others) or u"none"))
    log.append(u"SVG opened: %s (%.1f MB)" % (p, os.path.getsize(p) / 1048576.0))
    return p


# ================================================================ the library for pages (load + draw)
def mp_load(log):
    """the MasterplanBase cache (survey m) or None (FLAG)"""
    p = os.path.join(BERGAMA_ROOT, "cached", OUT_FOLDER, MP_FILE)
    if not os.path.isfile(p):
        log.append(u"FLAG MasterplanBase: %s not found: press MasterplanBase once first" % p)
        return None
    with open(p, encoding="utf-8") as f:
        C = json.load(f)
    log.append(u"MasterplanBase %s of %s: %s, %d layers" % (C.get("version"), C.get("made"), C.get("svg"),
                                                          len(C["layers"])))
    return C


def mp_keys(C, prefix):
    """the cache's layer keys that start with prefix ("yuruyus" -> "yuruyus", "yuruyus/iskele_kenari", ...)"""
    return [k for k in C["layers"] if k == prefix or k.startswith(prefix + "/")]


def soft(h):
    """v1.6: a hex colour 30 % of the way to white (70 % opacity over white paper); None stays None"""
    if not h or len(h) != 6:
        return h
    return u"".join(u"%02X" % int(round(int(h[i:i + 2], 16) + (255 - int(h[i:i + 2], 16)) * SOFT_MIX)) for i in (0, 2, 4))


def mp_draw(C, items, T, k, lim, cid, layers=None, style=None):
    """the cache through the page transform T (survey m -> page mm, k = mm per m), into Basemap-writer items cut to
    clip id cid; layers = a set of key prefixes (None = all but the existing ones: PLACE_GROUP); style keys:
    "area" {key word: hex} for the clipped picture areas, "stamps" True to draw stamp outlines, "lw_min" mm,
    "fill" / "stroke" {key word: hex} to restyle. Returns {key: pieces drawn}"""
    st = style or {}
    pick = (lambda key: any(key == p or key.startswith(p + "/") for p in layers)) if layers else \
        (lambda key: key.split("/")[0] != PLACE_GROUP)
    word = lambda key, d_: next((v for w, v in d_.items() if w in key.split("/")), None)
    x0, y0, x1, y1 = lim
    cnt = {}
    for key, recs in C["layers"].items():
        if not pick(key):
            continue
        for kind, fill, stroke, w, P in recs:
            if kind == "s" and not st.get("stamps"):
                continue
            if kind == "a" and (max(p[0] for p in P) - min(p[0] for p in P)) * \
                    (max(p[1] for p in P) - min(p[1] for p in P)) > MAX_A_M2:
                continue                                 # v1.4 (Aras 15 Nov 05:53 UTC "why is buildings etc. is not
                # showing"): 42 kopruler/texture picture areas are about 2 km2 each and drew a grey sheet over the map
            Q = [T(p) for p in P]
            if len(Q) < 2 or max(q[0] for q in Q) < x0 or min(q[0] for q in Q) > x1 or \
                    max(q[1] for q in Q) < y0 or min(q[1] for q in Q) > y1:
                continue
            if kind == "a":
                fill = word(key, st.get("area") or {}) or word(key, AREA_FILL) or AREA_DEFAULT
            fill = word(key, st.get("fill") or {}) or fill
            stroke = word(key, st.get("stroke") or {}) or stroke
            if key.split("/")[0] in SOFT_KEYS and "PLANTING_v13_1" not in key.split("/"):   # v1.7            # v1.6: trees + bushes at 70 % (mixed to the paper)
                fill, stroke = soft(fill), soft(stroke)
            lw = max(st.get("lw_min", 0.05), (w or 0.0) * k)
            if kind in ("r", "a", "s") and len(Q) >= 3:
                items.append(("poly", [Q], fill, stroke, lw if stroke else 0.0, None, "mp/" + key, 1, None, cid))
            elif stroke:
                items.append(("line", Q, stroke, lw, cid, "mp/" + key, 1))      # v1.3: the writer reads a line's clip at [4]
            else:
                continue
            cnt[key] = cnt.get(key, 0) + 1
    return cnt


# ================================================================ main
def build():
    t0 = time.time()
    log = []
    src = svg_file(log)
    stamp = u"%d/%d" % (os.path.getsize(src), int(os.path.getmtime(src)))
    out = os.path.join(CACHE_DIR, MP_FILE)
    if os.path.isfile(out) and not globals().get("rebuild"):
        try:
            with open(out, encoding="utf-8") as f:
                old = json.load(f)
            if old.get("svg_stamp") == stamp:                # v1.2: the same SVG = no rebuild (any version)
                return u"cache up to date (%s, %s): nothing rebuilt (set rebuild to True to force)\n%s %s, 0 FLAG " \
                       u"line(s), %.1f s" % (out, os.path.basename(src), GH_LABEL, VERSION, time.time() - t0)
        except Exception:
            pass
    log.append(u"SVG: %s (%.1f MB)" % (src, os.path.getsize(src) / 1e6))
    site = site_alan(log)
    layers, texts, box = read_svg(src, log)
    if box[0] > box[2]:
        raise RuntimeError(u"no group %s in the SVG: it places the plan" % PLACE_GROUP)
    W, upm = world_matrix(site, (box[0], box[1], box[2] - box[0], box[3] - box[1]), log)
    BOX0[0] = (box[0], box[1])                            # v1.17: the add-ons follow this corner (_xf_now)
    log.append(u"ev-yol box (v1.17): corner %.3f, %.3f, size %.3f x %.3f units" % (
        box[0], box[1], box[2] - box[0], box[3] - box[1]))
    sw = 1.0 / upm
    rd = lambda p: [round(c, 2) for c in mat_pt(W, p)]
    L = {}
    for key, recs in layers.items():
        L[key] = [[kind, fill, stroke, round(w * sw, 3), [rd(p) for p in P]] for kind, fill, stroke, w, P in recs]
    T_ = [[key, s_, round(mat_pt(W, (x, y))[0], 2), round(mat_pt(W, (x, y))[1], 2), round(sz * sw, 2)]
          for key, s_, x, y, sz in texts]
    gp_ = os.path.join(BERGAMA_ROOT, GREENARY)            # v1.12: his vector green areas + planting
    green_on = False
    if os.path.isfile(gp_):
        try:
            G_, PL_ = read_greenary(gp_, log)
            XW = mat_mul(W, _xf_now(GREENARY_XF, log, u"greenary"))
            own_g_ = sorted(k_ for k_ in L if k_.startswith(GREEN_KEY + "/greenary_outline"))   # v1.13
            if G_ and own_g_:
                log.append(u"greenary (v1.13): his masterplan has its own vector green areas (%s: %d ring(s)): the %d green "
                           u"ring(s) of %s are not used; its planting is" % (
                               u", ".join(own_g_), sum(len(L[k_]) for k_ in own_g_), len(G_), os.path.basename(gp_)))
                G_ = []
            if G_:
                old_ = L.get(GREEN_KEY) or []
                L[GREEN_KEY] = [["r", GREEN_FILL, None, 0.0, [[round(c, 2) for c in mat_pt(XW, q)] for q in P]] for P in G_]
                log.append(u"greenary (v1.12): key %s: %d piece(s) of B19 (%s) replaced by his %d green ring(s)" % (
                    GREEN_KEY, len(old_), u", ".join(u"%s %d" % (k_, sum(1 for r_ in old_ if r_[0] == k_))
                                                     for k_ in sorted(set(r_[0] for r_ in old_))) or u"none", len(G_)))
                green_on = True
            n_pl = {}
            tp_ = os.path.join(BERGAMA_ROOT, TREE_LAYER)          # v1.19: his trees on the green areas
            TL_ = []
            if os.path.isfile(tp_):
                try:
                    TL_ = read_tree_layer(tp_, log)
                except Exception as ex:
                    log.append(u"FLAG tree layer (v1.19) not read (%s: %s): the greenary planting is used" % (
                        type(ex).__name__, ex))
                    TL_ = []
            else:
                log.append(u"tree layer (v1.19): %s not found: the greenary planting is used" % tp_)
            if TL_:
                XT = mat_mul(W, TREE_XF)
                PL_ = [p_ for p_ in PL_ if p_[0] == "rocks"]
                n_skip = {}
                for sp0_, c_, e_ in TL_:
                    sp_ = TREE_SP.get(sp0_)
                    if sp_ is None:
                        n_skip[sp0_] = n_skip.get(sp0_, 0) + 1
                        continue
                    cs_, es_ = mat_pt(XT, c_), mat_pt(XT, e_)
                    h_ = max(0.15, math.hypot(es_[0] - cs_[0], es_[1] - cs_[1]))
                    L.setdefault(PLANT_KEY + sp_, []).append(["s", None, None, 0.0, [
                        [round(cs_[0] - h_, 2), round(cs_[1] - h_, 2)], [round(cs_[0] + h_, 2), round(cs_[1] - h_, 2)],
                        [round(cs_[0] + h_, 2), round(cs_[1] + h_, 2)], [round(cs_[0] - h_, 2), round(cs_[1] + h_, 2)]]])
                    n_pl[sp_] = n_pl.get(sp_, 0) + 1
                log.append(u"tree layer (v1.19): %d plant(s) placed from %s (%s); not read: %s; the greenary planting "
                           u"is not used (its rocks are)" % (sum(n_pl.values()), os.path.basename(tp_), u", ".join(
                               u"%s %d" % kv for kv in sorted(n_pl.items())), u", ".join(
                               u"%s %d" % kv for kv in sorted(n_skip.items())) or u"none"))
            for fam, c_, u_, L_, D_ in PL_:
                cs_ = mat_pt(XW, c_)
                if fam == "rocks":
                    r_ = D_ / 2.0
                    L.setdefault(ROCK_KEY, []).append(["r", "9E9E9E", None, 0.0, [
                        [round(cs_[0] + r_ * math.cos(math.radians(22.5 + 45 * k)), 2),
                         round(cs_[1] + r_ * math.sin(math.radians(22.5 + 45 * k)), 2)] for k in range(8)]])
                    n_pl["rocks"] = n_pl.get("rocks", 0) + 1
                    continue
                sp_ = PLANT_SP.get(fam)
                if sp_ is None:
                    continue
                cc_ = [cs_]
                if L_ > 0:                                # a hedge: a row of plants of its drawn width along it
                    e_ = mat_pt(XW, (c_[0] + u_[0] * L_ / 2.0, c_[1] + u_[1] * L_ / 2.0))
                    Lm_ = 2.0 * math.hypot(e_[0] - cs_[0], e_[1] - cs_[1])
                    n_ = max(1, int(round(Lm_ / max(D_, 0.3))))
                    v_ = ((e_[0] - cs_[0]) * 2.0 / (Lm_ or 1), (e_[1] - cs_[1]) * 2.0 / (Lm_ or 1))
                    cc_ = [(cs_[0] + v_[0] * Lm_ * ((i_ + 0.5) / n_ - 0.5), cs_[1] + v_[1] * Lm_ * ((i_ + 0.5) / n_ - 0.5))
                           for i_ in range(n_)]
                h_ = D_ / 2.0
                for q_ in cc_:
                    L.setdefault(PLANT_KEY + sp_, []).append(["s", None, None, 0.0, [
                        [round(q_[0] - h_, 2), round(q_[1] - h_, 2)], [round(q_[0] + h_, 2), round(q_[1] - h_, 2)],
                        [round(q_[0] + h_, 2), round(q_[1] + h_, 2)], [round(q_[0] - h_, 2), round(q_[1] + h_, 2)]]])
                    n_pl[sp_] = n_pl.get(sp_, 0) + 1
            if n_pl:
                log.append(u"greenary (v1.12): his planting as %s" % u", ".join(u"%s %d" % kv for kv in sorted(n_pl.items())))
        except Exception as ex:
            import traceback
            log.append(u"FLAG greenary (v1.12) not read (%s: %s): B19 grass picture and kept planting used\n%s" % (
                type(ex).__name__, ex, traceback.format_exc()))
    else:
        log.append(u"greenary (v1.12): %s not found: B19 grass picture and kept planting used" % gp_)
    ip_ = os.path.join(BERGAMA_ROOT, ISKELE)              # v1.12: his river-edge stone paving as vector rings
    isk_on = False
    if os.path.isfile(ip_):
        try:
            with open(ip_, encoding="utf-8") as f_:
                IR_ = json.load(f_).get("rings") or []
            XI = mat_mul(W, _xf_now(ISKELE_XF, log, u"iskeletas"))   # v1.14: was left on the old artboard in v1.13
            if IR_:
                old_ = L.get(ISKELE_KEY) or []
                L[ISKELE_KEY] = [["r", AREA_FILL.get("iskele_kenari"), None, 0.0,
                                  [[round(c, 2) for c in mat_pt(XI, q)] for q in r_["ext"]]] for r_ in IR_]
                nh_ = sum(len(r_.get("holes") or []) for r_ in IR_)
                log.append(u"iskeletas (v1.12): key %s: %d piece(s) of B19 replaced by his %d stone paving ring(s)%s" % (
                    ISKELE_KEY, len(old_), len(IR_), (u" (%d small hole(s) left out)" % nh_) if nh_ else u""))
                isk_on = True
        except Exception as ex:
            log.append(u"FLAG iskeletas (v1.12) not read (%s: %s): B19 stone edge used" % (type(ex).__name__, ex))
    else:
        log.append(u"iskeletas (v1.12): %s not found: B19 stone edge used" % ip_)
    # check: his existing building outlines against MapBase's buildings
    chk = u"not checked (no MapBase cache)"
    try:
        ns = {"__name__": "bergama_mapbase_lib"}
        mbp = max(glob.glob(os.path.join(BERGAMA_ROOT, "scripts", "bergama_mapbase_v*.py")),
                  key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])
        with open(mbp, encoding="utf-8") as f:
            code = f.read()
        exec(compile(code[:code.index("\n# ================================================================ main\n")], mbp,
                     "exec"), ns)
        ns["BERGAMA_ROOT"] = BERGAMA_ROOT
        MB = ns["mb_load"](log)
        if MB:
            grid = {}
            for R, *_ in MB["bld"]:
                xs, ys = [p[0] for p in R], [p[1] for p in R]
                for i in range(int(min(xs) // 20), int(max(xs) // 20) + 1):
                    for j in range(int(min(ys) // 20), int(max(ys) // 20) + 1):
                        grid.setdefault((i, j), []).append(R)

            def inside(x, y, R):
                c = False
                for (x1_, y1_), (x2_, y2_) in zip(R, R[1:] + R[:1]):
                    if (y1_ > y) != (y2_ > y) and x < x1_ + (y - y1_) * (x2_ - x1_) / (y2_ - y1_):
                        c = not c
                return c
            mine = [r for key, recs in L.items() if CHECK_GROUP in key.split("/") for r in recs if r[0] == "r"]
            hit = 0
            for r in mine:
                cx = sum(p[0] for p in r[4]) / len(r[4])
                cy = sum(p[1] for p in r[4]) / len(r[4])
                if any(inside(cx, cy, R) for R in grid.get((int(cx // 20), int(cy // 20)), [])):
                    hit += 1
            pct = 100.0 * hit / len(mine) if mine else 0.0
            chk = u"%d of %d of his existing building outlines (%.0f %%) have their middle inside a MapBase building" % (
                hit, len(mine), pct)
            log.append(u"check: " + chk)
            if pct < 60.0:
                log.append(u"FLAG check: under 60 %%: the placing is off; look at the review PNGs")
    except Exception as ex:
        log.append(u"FLAG check not done (%s: %s)" % (type(ex).__name__, ex))
    os.makedirs(CACHE_DIR, exist_ok=True)
    kp_ = os.path.join(CACHE_DIR, KEEP_FILE)              # v1.11: layers his new file no longer has
    if KEEP_KEYS and not os.path.isfile(kp_) and os.path.isfile(out):
        try:
            with open(out, encoding="utf-8") as f:
                old_ = json.load(f)
            if old_.get("svg") == KEEP_SVG:
                K_ = {k_: v_ for k_, v_ in old_["layers"].items() if k_.split("/")[0] in KEEP_KEYS}
                with open(kp_, "w", encoding="utf-8") as f:
                    json.dump({"svg": KEEP_SVG, "svg_stamp": old_.get("svg_stamp"), "matrix": old_.get("matrix"),
                               "layers": K_}, f, ensure_ascii=False)
                log.append(u"keep (v1.11): %d layer(s) of %s saved to %s" % (len(K_), KEEP_SVG, kp_))
        except Exception as ex:
            log.append(u"FLAG keep (v1.11): %s not saved (%s: %s)" % (KEEP_FILE, type(ex).__name__, ex))
    own_pl_ = any(k_.startswith(PLANT_KEY) for k_ in L)   # v1.12: his greenary planting read
    if KEEP_KEYS and (own_pl_ or not any(k_.split("/")[0] in KEEP_KEYS for k_ in L)):
        try:
            with open(kp_, encoding="utf-8") as f:
                K_ = json.load(f)
            if own_pl_:
                dr_ = [k_ for k_ in K_["layers"] if k_.startswith(KEEP_DROP)]
                K_["layers"] = {k_: v_ for k_, v_ in K_["layers"].items() if not k_.startswith(KEEP_DROP)}
                log.append(u"keep (v1.12): his greenary planting replaces %d kept layer(s): %s" % (
                    len(dr_), u", ".join(sorted(dr_))))
            L.update(K_["layers"])
            log.append(u"keep (v1.11): his new file has no %s layer: %d layer(s), %d piece(s) kept from %s (%s)" % (
                u", ".join(KEEP_KEYS), len(K_["layers"]), sum(len(v_) for v_ in K_["layers"].values()), K_.get("svg"),
                u", ".join(sorted(K_["layers"]))))
        except Exception as ex:
            log.append(u"FLAG keep (v1.11): no %s layers in the new file and none kept (%s: %s): no trees / stones" % (
                u", ".join(KEEP_KEYS), type(ex).__name__, ex))
    C = {"what": u"Aras's masterplan SVG in survey metres, read once by MasterplanBase (see the script's notes); "
                 u"kinds: r ring, l line, a clipped picture area, s picture stamp; fill / stroke hex, width m",
         "version": VERSION, "made": time.strftime("%Y-%m-%d %H:%M"), "svg": os.path.basename(src),
         "svg_stamp": stamp, "matrix": list(W), "units_per_m": upm, "svg_box": box, "check": chk,
         "layers": L, "texts": T_, "greenary": green_on, "iskele": isk_on}
    with open(out, "w", encoding="utf-8") as f:
        json.dump(C, f, ensure_ascii=False)
    log.append(u"cache: %s (%.1f MB)" % (out, os.path.getsize(out) / 1e6))
    log.append(u"layers: " + u", ".join(u"%s %d" % (k_, len(v)) for k_, v in sorted(L.items())))
    try:
        review(C, box, W, upm, log)
    except Exception as ex:
        log.append(u"FLAG review PNGs not made (%s: %s)" % (type(ex).__name__, ex))
    flags = [l for l in log if l.startswith(u"FLAG")]
    return u"%s\n%s %s, %d FLAG line(s), %.1f s" % (u"\n".join(log), GH_LABEL, VERSION, len(flags), time.time() - t0)


def review(C, box, W, upm, log):
    """the cache over MapBase on one A3-wide sheet, site_alan turned flat as in his file (pages_common pc_write ->
    PDF + review PNGs, whole page)"""
    p = os.path.join(BERGAMA_ROOT, "Data", "bergama_pages_common.py")
    G = {"__name__": "bergama_pages_common"}
    with open(p, encoding="utf-8") as f:
        exec(compile(f.read(), p, "exec"), G)
    lib = G["pc_lib"](log)
    D = G["pc_data"](log)
    K = D["key"]
    a, b, c, d, e, f_ = W                                # survey -> SVG units: the inverse of W
    det = a * d - b * c
    inv = lambda q: ((d * (q[0] - e) - c * (q[1] - f_)) / det, (-b * (q[0] - e) + a * (q[1] - f_)) / det)
    sc = 396.0 / (box[2] - box[0])
    k = sc * upm

    class RM(G["Map"]):
        def __init__(self):
            self.den, self.k = 1000.0 / k, k
            self.mw, self.mh = 396.0, (box[3] - box[1]) * sc
            self.x0, self.y0 = 12.0, 12.0
            self.w, self.h = 420.0, self.mh + 24.0
            self.box = (12.0, 12.0, 408.0, 12.0 + self.mh)
            self.b = None

        def T(self, p):
            u, v = inv(p)
            return (12.0 + (u - box[0]) * sc, 12.0 + (box[3] - v) * sc)
    M = RM()
    items = G["pc_mapbase"](M, K, log, {"buildings", "water", "streets"}, {"lc_light": 0.9})[0]
    cnt = mp_draw(C, items, M.T, M.k, M.box, "map")
    items.append(("poly", [[(M.box[0], M.box[1]), (M.box[2], M.box[1]), (M.box[2], M.box[3]), (M.box[0], M.box[3])]],
                  None, "2B2B2B", 0.25, None, "frame", 1, None, None))
    log.append(u"review drawn: " + u", ".join(u"%s %d" % kv for kv in sorted(cnt.items())))
    G["pc_write"](lib, M, items, OUT_DIR, "MasterplanBase_check", u"MasterplanBase over MapBase", log)


main = build


# ---- Grasshopper wiring (same in every script) ----
def chain_fire(v, key):
    if isinstance(v, (list, tuple)):
        v = next((x for x in v if x is not None), None)
    s = str(v) if v is not None else ""
    if not s.startswith("done "):
        return False
    try:
        import scriptcontext as _scx
        try:
            key = key + ":" + str(ghenv.Component.InstanceGuid)              # noqa: F821
        except Exception:
            pass
        if _scx.sticky.get(key) == s:
            return False
        _scx.sticky[key] = s
        return True
    except Exception:
        return False


def done_text(ran, ok, secs):
    return ("done " if ok else "ERROR ") + time.strftime("%H:%M:%S") + ".%02d" % int((time.time() % 1) * 100) + \
        " · %.0f s" % secs if ran else None


def write_log(text):
    try:
        os.makedirs(LOG_DIR, exist_ok=True)
        with open(os.path.join(LOG_DIR, LOG_NAME), "w", encoding="utf-8") as f:
            f.write(text)
    except Exception:
        pass
    return text


if "ghenv" in globals():
    import scriptcontext as _sc
    _k = "bergama_" + OUT_FOLDER
    try:
        _k += ":" + str(ghenv.Component.InstanceGuid)   # noqa: F821
    except Exception:
        pass
    _pressed = any(v is True for k, v in list(globals().items())
                   if not k.startswith("_") and isinstance(v, bool) and k not in ("True", "False", "done")) or \
        any(chain_fire(v, _k + "_chain") for k, v in list(globals().items()) if not k.startswith("_") and k != "done" and isinstance(v, str))
    if _pressed:
        _t0 = time.time()
        try:
            _res = main()
        except Exception as _ex:
            import traceback as _tb
            _res = "ERROR: %s: %s\n%s" % (type(_ex).__name__, _ex, _tb.format_exc()[-900:])
        _sc.sticky[_k + "_log"] = write_log(_res)
        _sc.sticky[_k + "_status"] = ("ERROR" if _res.startswith("ERROR") else
                                      time.strftime("%H:%M") + " · %.0f s" % (time.time() - _t0))
        _sc.sticky[_k + "_done"] = done_text(True, not _res.startswith("ERROR"), time.time() - _t0)
