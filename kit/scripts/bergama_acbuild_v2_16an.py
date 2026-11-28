# -*- coding: utf-8 -*-
"""Bergama Group 6: ACBUILD v1 (14 Nov 2026): the node sections' 3D context built in Archicad through Tapir.

What Aras asked (14 Nov 2026, 15:41-15:43 UTC): "maybe redrawing them in archicad via tapir and taking elevations etc
there would make much more sense"; "i want the background to be taken from archicad cuz your sections etc. look really
really undetailed and add our sauce on it like ground hatches etc. lets try both"; "our scripts should be connected
nontheless like tapir should take the latest info from grasshopper".

What it does (run in Rhino 8, in Bergama_Altlik.3dm, with Archicad open on a project and the Tapir add-on loaded):
  1. reads the LATEST caches, nothing re-derived: Sections (cached/bergama_sections/sections.json: every cut's line
     A -> B), MapBase (cached/bergama_mapbase/mapbase.json: buildings, fabric, floors as bld_x), and the survey heights
     of the open Rhino model through the Sections script's own read_survey / Tin (loaded as a library);
  2. sends to Archicad over its JSON port (no pip installs): per cut a rectangle A -> B x BACK_M behind it (the side
     the section looks at, as the Sections script draws its houses behind) and every building in it:
       terrain   one Mesh per cut from the survey contours and spot heights        layer "BG terrain"
       walls     one wall per footprint edge, floors x storey height + plinth      layer "BG buildings"
       windows   a row per floor on walls that face a cut (WIN_* = the Sections drawing rule, not surveyed)
       roofs     hipped 30 deg below FLAT_FLOORS floors, else a flat slab + parapet  layer "BG buildings"
       slabs     a floor slab per storey in the buildings a cut line crosses         layer "BG buildings"
       markers   two registration blocks per cut at A (0.4 m) and B (0.8 m)        layer "BG reg"
       sections  N1-A ... N6-B (kept between runs), depth BACK_M, vector shadows, shaded materials, distant area
       views     View Map folder "Bergama sections" with one view per section
  3. publishes the publisher set PUB_SET (made once by hand, see FLAG text) to cached/bergama_archicad/dwg/ as DWG,
     read next by the SectionsAC page script.
Each run deletes the elements of the previous run first (their ids are in cached/bergama_archicad/acbuild.json); the
sections and views are kept so the publisher set stays valid.

Storey heights (typical values, not measured; the project's rule): 3.0 m; civic 3.5; sacred and heritage 5.0;
industry 4.5. A building without a recorded floor count is left out (as the Sections script does), logged.
Proposed buildings and canopies: v2, from the MasterplanBase cache once the slide 2 thread writes it.

Reads  ~/Downloads/Bergama/cached/bergama_sections/sections.json, cached/bergama_mapbase/mapbase.json,
       scripts/bergama_sections_v*.py (newest, as a library), the open Rhino model's survey layers
Writes ~/Downloads/Bergama/cached/bergama_archicad/acbuild.json (+ dwg/ via the publisher set),
       logs/bergama_acbuild_log.txt
Works when: the log's first line is "TAPIR OK <version>" and Archicad's Navigator shows the 12 sections.
"""
import os, re, json, math, time, glob

VERSION = "v2.16an"   # v2.16an (28 Nov 2026; Aras 17:48 UTC "Add paths and such everything you are missing manythings from the masterplan"; Desktop coverage check of the v2.16am build, logs\check_v2_16am_masterplan_coverage_2026-11-28.txt; lettered: he has not seen the 3D yet): (1) his green layers (COVER_LAYERS park: master/yesil_alanlar, belki_yesil, doldrurma ...) drawn as picture clips or rings with NO fill colour were dropped by site_pieces (about 26,000 m2 in the working area); they now count like an outline layer. (2) a surface piece clipped to the working area (his one cycle path ring) kept only each part's outer ring, so the blocks it runs round were built as cycle path (35,685 m2 built for 8,177 m2 drawn); a part with holes is now cut through each hole (shapely split, up to 3 passes) into parts without one, FLAG for any hole left. v2.16am v2.16am (28 Nov 2026; Aras 14:40 UTC "Update the model accordingly to that svg", masterplan_Latest.svg): _hardscape/bina_etrafi (key bina_cerceve) is paving like the rest of _hardscape: a pavement cover piece (COVER_LAYERS), no longer a 15 cm slab of its own (COVER_SOLID, MP_CLIP); MP_UNSURE keeps only "yeni": the new file names araba_yolu (ev-yol = road), circulation and bina_etrafi (_hardscape = paving), kesin_yesil and begum_yesil (yesil_alan = green), so they leave the "BGA ? unsure" layers. TERRACES (Aras 16:41 UTC "Egim yonu i dont think that you need to draw even you can ignore it and apply accordingly to the real soil height"): teras is a timber ground cover (COVER_LAYERS "timber", Mesh) whose top follows the surveyed soil, 5 cm over it like the hard covers (COVER_UP "timber" 0.05, ASSUMED); before it was one LEVEL slab at the ground of its middle, filled down to the lowest ground on its outline (COVER_SOLID, MP_CLIP); teras/egim_yonu stays unread. OBJECTS ON THE BUILT GROUND (Desktop check of v2.16al, logs\check_v2_16al_causes_2026-11-28.txt; Aras "solve the problems on the root cause"): build_objects took the SURVEYED ground (tin.z) for every object on bare ground, but the built ground is lower in two places: inside his river outline the river bed (_seat_ground / SEAT_GZ, within -0.05..+0.10 m of the built mesh; 6 benches, 1 lounger, 6 people stood 0.03-1.43 m over it) and up to REED_BLEND_M round the reed beds (_reed_dig_pts lowers the ground up to 0.59 m; 13 benches / loungers and a person floated). Now gz0 = reed_dig_z(SEAT_GZ or survey), the same ground the Terrain tiles and river bed are built from; on a ground cover or his slab the object still stands on its top (survey + COVER_UP, slab top), trees too; _cover_up returns None where no cover lies. sym_objects: no spot whose 9 footprint points touch a house or a node building (_bld_clash; a bench stood half on a 1.10 m node plinth). Park furniture goes in by its part origin: the middle on the planned point (PART_OFF from SYM_LIB / SYM_OFF; Outdoor Bench 0.90, -0.325). OTHER TREES (masterplan_Latest.svg agaclar/diger_agaclar, a traced picture: 186,392 rings; Desktop check logs\check_diger_agaclar_2026-11-28.txt: 228 patches of touching rings in the working area, median 21.6 m2, none holding a planting-plan or survey tree): build_selinos joins the rings into patches and adds GDL trees (OTHER_TREE deciduous 8 m as the survey single tree): one per patch up to OTHER_ONE_D 10 m across (crown = the patch's equal-area circle, at least OTHER_MIN_D 3 m), a OTHER_GRID_M 6 m grid inside a larger patch (tree rows); slivers under OTHER_MIN_M2 3 m2 left out; all sizes ASSUMED; build_objects then keeps them clear of canopies, buildings and other trees as every tree. v2.16al v2.16al (27 Nov 2026; own fix from the v2.16aj build log on the Desktop: the KIOSK was not built, "Not found library part with name 'food_kiosk'"): _lib_sym looked for his objects by words in ALL library names and took the shortest; the kiosk's texture picture food_kiosk is as long as the part Food Kiosk, and the names come as a set, so which one won was chance (v2.16ai happened to get the part). His own objects are now taken by the kind objects.json gives them (OBJ_KIND); the word search is left only for kinds not listed there, never takes a picture file and breaks a tie by name. The rest is v2.16ak.
# v2.16ak (27 Nov 2026; Aras 18:24 UTC chose "Keep all, set into the ground" on the card "Choose how furniture stands where your ground slopes steeply"; lettered: he has not seen the 3D yet): NO object is left out for the slope any more: every object stands on the lowest surface under what it stands on, its uphill side in the ground; SYM_FALL_M (0.20 m) now only counts in the log how many sit deeper than that and the deepest per kind. The rest is v2.16aj.
# v2.16aj (27 Nov 2026; own fixes from the Desktop checks of the v2.16ai build, logs\check_v2_16ai_ground_2026-11-27.txt + check_v2_16ai_slope_2026-11-27.txt; lettered: he has not seen the 3D yet). (1) HEIGHT OF EVERY PLACED OBJECT: an object took ONE height, the surveyed ground at its middle, so on sloping ground it stood level with corners in the air and in the ground (stalls up to 0.63 m up and 0.50 m down, 100 of his 132 objects over 5 cm; benches, tables, loungers the same since v2.16af): the height is now the LOWEST surface under what the object stands on (_stand: its footprint, a parasol its foot), so nothing floats; where the surface falls more than SYM_FALL_M (0.20 m, ASSUMED) under it a level object cannot stand: left out and counted per kind (a stall's parasol with it). The surface is the built one: a hard ground cover stands COVER_UP (5 cm) over the surveyed ground, the objects stood that much in it (_cover_up, on_slab). (2) THE 4 BENCHES beside the 4 single parasols were refused: the free-spot test (_Spread.free) registers the parasol first and its bench stands 0.67 m from it: a bench is now tested against everything but its own parasol. (3) Where the middle of a library part's box lies from its origin, measured in the built v2.16ai file: Metal Garden Table 0.27, 0.27, Bicycle Holder 01 0, -0.07, Pick-up 1.96, 0 (they stood that far off their spot); the parts' own sizes (SYM_BOX) from the same measure.
# v2.16ai (27 Nov 2026; own fixes for what the v2.16ah check left open, each cause measured on the Desktop first, logs\check_v2_16ah_2026-11-27.txt M1-M7, R1-R2; lettered: he has not seen the 3D yet). (1) CANOPY BASE PLATES (20 of 28 plates lay over two decks, 16 of them 3 cm and more into the higher one: the column lines are the deck cut lines; 19 reached past the deck edge: the column stood 1.20 m from a corner of 24 to 32 degrees of his outline, 0.06 to 0.33 m from its edge): the decks, rooms and planters stay as they are and each COLUMN takes the nearest place where its whole plate stands on one deck inside the outline: CAN_PLATE_CLR beside its cut line, the lower deck first, or the nearest place clear of the outline at a sharp corner (three earlier v2.16ai tries, never built, moved the deck cuts instead: their dry runs lost the one glazed room); a Y arm keeps its reach past the column: its end lies CAN_Y_ARM_M - CAN_COL_IN beyond the column's foot on the edge (4 columns moved in along a sharp corner stood level with their arm ends and had no arm). (2) BOULDERS (two refused as drawn in v2.16ah: one whose spike tip lies on another side, one that crosses itself and came back from the 4 cm simplify with a part folded flat): _spikes_out sends an outline that neither crosses nor touches itself as drawn (_ring_touch, ROCK_TOUCH_M) and any other without its parts and notches under 1 cm, then 2, 4, 10 cm, the finest that leaves it clear (shrunk, grown, shrunk back with sharp corners; no simplify), every piece of ROCK_PIECE_M2 and more kept; the 4 cm versions of the two were accepted in a scratch test. Of two pairs of the same stone drawing with a corner ON another side Archicad accepted one and refused the other, so such an outline is made or not by chance: all 81 that touch or cross themselves as drawn are sent clean. (3) HOUSE OUTLINES: "still changing after 4 rounds" was one 6.7 m2 wedge: growing a shrunk outline back cuts corners sharper than about 23 degrees flat, the join put the 5 to 13 cm back; _house_thin does not make a cut shallower than the snap distance where growing back with sharp corners whole (HOUSE_MITRE) returns the whole outline. (4) PARK FURNITURE LOG: an item built in the other file is no longer counted as refused (8 / 35 / 43 "refused" were 0). (5) ARAS'S OWN OBJECTS (27 Nov 2026 12:35 UTC "please also apply those items directly into the archicad file", 11:52 "only in proposal file", 14:42 "mix and match the file types to maximise the quality"; files kit/objects on main, read from <Project Files>\\objects): _setup_objects puts them into the proposal file's embedded library: his planter .gsm as it is (AddFilesToEmbeddedLibrary), his parasol (.fbx), market stall (the solids of the 3D .dwg) and kiosk (.glb, thinned from 232,187 to 30,855 triangles) as GDL mesh parts (CreateLibraryParts) at their true size, the parasol and the kiosk with their texture picture (a Pict file in the same library folder, per-triangle texture coordinates); _lib_sym finds them by name. sym_objects places them at their real size: the grid of a picture is at least the object + SYM_GAP_M, a stall stands with its parasol BESIDE it (v2.16af put both on one spot, 63 pairs), a bench beside the foot of its parasol, and none of his objects stands closer than SYM_GAP_M / 2 to another. KNOWN, NOT FIXED: _house_thin does not cut a narrow strip or tooth when the shrunk outline keeps a sliver at its mouth (the sliver grows back over it): rings 206, 892, 1603 of the v2.16ah dry run; 10 of the 11 double wall rows are sharp corners of ONE surveyed outline (15 to 43 degrees), not faults.
# v2.16ah (27 Nov 2026; Aras 11:40 UTC "fold in other fixes", 11:43 "solve the problems on the root cause dont implement band aid fixes"; every cause measured on the Desktop first, logs\check_v2_16ah_pre_2026-11-27.txt; lettered: he has not seen the 3D yet). (1) PLANS: ONE story per file (_one_story, set_stories): a plan draws walls, slabs, roofs, beams, columns and stairs on the story whose height range holds them and objects, lamps and meshes only on their home story, so none of the 18 stories showed the town; SetStories with story 0 alone before the model is listed (Archicad removes the other stories' elements, this pass makes them again); the node plans are views of the one plan; the plan views get the "BGA - all" layer combination (the template's "01 Site" hides every BGA layer, the node views had a layer state of their own) and each node plan its own frame on its building. (2) HOUSE OUTLINES: _snap_houses written anew (every corner ONE point shared by the outlines it belongs to; the 5 % area guard that kept small outlines apart is gone; no corner beside a corner); _ring_keep drops a computed corner under HOUSE_PT_M from a kept one; the cut / join rounds repeat until nothing changes; _house_check logs the outlines as they go to the walls (FLAG on any short side, overlap, near miss or spike); _party_skip takes sides from 2 cm; _wall_drop FLAGs what it still has to leave out. (3) LOCKS: a beam or column whose box differs up to EDIT_TOL_WALL_M (Archicad trims them where they meet) is not "hand-edited"; an element not made because a locked one stands there is no longer reported as refused. (4) MASTER: only its own elements are listed (FilterElements IsEditable; it took the 58,948 hotlinked ones as its own and spent 134 s on deletes Archicad refused). (5) BOULDERS: spikes and notches under 4 cm leave the outline before it is sent (_spikes_out; one boulder was refused as drawn in every build). (6) SLAB OVERLAPS (49 in v2.16ag): what _create adds ("Basic", "Top") is part of the fingerprint, so the canopy decks kept from before v2.16 (level = core top, 12 cm too high: 41 overlaps with base plates and planters) are made again; corners of two of his canopy outlines drawn within CAN_WELD_M are one corner (canopy_groups: two triangles lay 9 cm in each other); a building outline of his lying partly in a bigger one is cut back to it (design_roofs: N1 / N1b, 0.19 m along 13 m); a node box stands clear of his canopies and of the buildings he drew, as of the streets (_nb_off_streets: the N2 box stood 118 m2 under a canopy). (7) PARKS: no shrub where a bench, its bin or a lamp stands (2 of 46 benches were placed: the shrub line stood on their places); left-out furniture counted per kind and reason. (8) LIBRARY PARTS: the balcony railing and the two bridge parts are sent only when new or changed (_part_same; 52 s per context build).
# v2.16ag (own fix, 27 Nov 2026, from the Desktop check of the v2.16af build and its dry check on the survey): (1) house outlines lying partly IN each other (30 of the 32 double wall pairs of two houses, 0.02 to 43.7 m2) are cut apart: the lower one (same height: the smaller) is cut back to the other's outline (_house_overlaps), outlines that cross or touch themselves are made valid first; (2) narrow parts from 0.05 m2 (was 0.30: 8 spikes stayed); (3) one-house outlines: a long side of a small outline may move (area guard half the outline x 0.46 m), a corner beside a side's end goes onto the side from RING_MIN_M; (4) the half-round is never dug under the river-bed level beside it (v2.16af: 0.23 m under); (5) "Shower Stall" is no market stall (94 wrong objects in v2.16af): only "market stall" / "market stand" parts are taken; (6) wall pieces under 0.10 m left out (one 0.02 m long was built); (7) the FLAG "stepped terraces built flat" only when no rows are built; the stairs line no longer flags the stairs of the other file
# v2.16af (27 Nov 2026; Aras 06:25-06:58 UTC "Find fixes for all", "And push at once", his symbol layers, "Both places"; lettered: he has not seen the 3D yet). SYMBOL LAYERS (alanlar/*, agaclar-2/tas-2; sym_plan, sym_objects): one drawn symbol = real-size Archicad library objects filling its footprint (benches, tables with benches, loungers, bicycle holders, garden tables; shrubs on beds), decks / planting beds / courts ONE slab each, courts as the Basketball Court part sized to his box, his stones as boulders, people on their own layer shown only in section / elevation views (BGA - sections + elevations, BGA - section *); kinds with no library part (3D umbrella, market stall, kiosk, planter, truck) left out and logged until Aras adds the objects. SEATING (_seat_plan): his river steps (begum_su_merdiven) and his half-round (aras_alan) as rows 0.90 x 0.45 m (slabs) from the river bed up to the bank top, the half-round dug down to the bed level beside it, Stair-tool stairs 30 x 15 cm at both ends and the middle (CreateStairs; 1.50 m wide ASSUMED). FIXES: master hotlinks repointed (ChangeHotlinkNodes), not deleted and placed again (the v2.16ae master held the town twice); reed clumps capped at REED_MAX_M; bare strips between covers (COVER_SLIT_M 0.50); street lamps through the Lamp tool (CreateLamps, Street Lamp 02, pole 6 m); two outlines with the same floors and height read as one house and closed up to HOUSE_SAME_M; house outline parts narrower than HOUSE_MIN_W cut off (the double walls); twin and short loose wall pieces left out; the top story set again when it alone is off; a refused beam sent once more alone (the one glass roof mullion)
# v2.16ae (own fix, 27 Nov 2026 night; the version of the final build from an empty file): v2.16ad as checked on the Desktop (round 5: no mesh refused, no house side without a wall, the 12 m reed water block gone) plus one thing: a boulder Archicad refuses as drawn (one left, at 114.7,-231.8: a valid outline full of spikes 1 to 4 cm wide) is sent again with spikes and notches under 4 cm, then under 10 cm, taken out of its outline (guarded: a failure there only writes a FLAG line)
# v2.16ad (own fix, 27 Nov 2026 night, from the Desktop checks of v2.16ac, rounds 4 and 4b): (1) meshes: the two remaining causes of "Failed to create new Mesh" are taken out before a mesh is sent: a fold-back needle in the outline (its tip left out, _ring_needle; 8 of the 9 first-try refusals) and a hole that touches the outline (cut back 1 cm, _holes_off; the park at -371.86,620.90, whose retry without the hole laid a second surface over 10.81 m2); (2) reed beds: a joined bed area took ONE water level from its HIGHEST ground, so the area at -330,445 running from the river up the bank stood under a 12.2 m thick water slab and 4,638 clumps were over 3 m tall (tallest 13.7 m): a bed area whose ground differs by more than REED_DIG_MAX is now cut in halves down to REED_SPLIT_M, each part with its own level, and no part holds water more than REED_DIG_MAX + REED_DIG_D over its lowest ground unless the river stands higher (ASSUMED); (3) house walls: an open part of a shared side is built from 2 cm (was 0.30 m: 57 gaps of up to 29.6 cm in a house's own walls); a shared side left to a neighbour standing higher or ending lower gets this house's own wall under the neighbour's wall foot / above its top from PARTY_GAP_M of open height (the one open side at -696.6,915.4: 2.53 m under the neighbour's foot); a corner within HOUSE_SNAP_M of the side of one of the 28 outlines the snap keeps as they were goes onto that side (the kept outline could not bend to it: wedge slits of 15-30 cm); (4) logs: the first refused node-building piece and boulder as sent, the tallest reed clump, no stale version in the time split line
# v2.16ac (own fix, 27 Nov 2026 night, from the Desktop check of v2.16ab): (1) speed: Tapir is asked once per command name whether it has the command (was about 10,900 calls per file, 96-168 s); (2) ground covers: square corners where a leftover joins its neighbour piece (round ones put 1 mm arc steps into the outlines: 75 pieces refused on their first try, v2.16aa 13); slits up to 0.8 m between covered areas are closed (the largest gaps left were strips 0.5-0.7 m wide); every mesh refused on its first try is written as sent to cached\\bergama_refused_first_<file>.json; (3) house walls: a side is only shared with a neighbour when it lies ON the neighbour's side or inside its outline (4 of the 6 sides left without a wall had been given up for a wall 0.3-0.4 m away); both open parts of a shared side are built; (4) his slabs on sloping ground (terraces, building frames) are solid down to the cut ground under them (up to 1.3 m of air stood beside them); (5) outline cleaner: 100 of 100 bad boulder outlines of the cached drawing now come out clean (was 80; 16 boulders were still refused); (6) a flat roof facet has its pivot through its middle (a 30 m facet hung 3.2 cm low at its far end)
# v2.16ab (own fix, 27 Nov 2026 night; Aras 26 Nov "check for road edges meeting properly", "i dont see a reason ... why it wouldnt close the edges", "nothing floats"; Desktop checks of v2.15 / v2.16aa and tests F1-F3): (1) house walls: reference line = the house outline itself (outside face), so the walls of two houses that share a corner end on one point (284 spots 3-18 cm apart: each house had its own inset line); sides from 2 cm up are built (was 30 cm: 147 open spots); a shared side is only left out for a wall that really stands there (32 sides had no wall); a house is whole in one file of the split; (2) ground covers: under a piece the ground follows the surveyed ground 12 cm below it (was one flat platform 0.3-1.3 m down: real ditches along the edges, 8 of 10 tested in Archicad); leftovers under 2 m2 or thinner than 0.5 m and slits up to 25 cm between his pieces go to the piece beside them (205 + 87 bare gaps); ground tile grid points under a piece are left out; (3) refused elements: a mesh outline never has two points on one spot (test F2: the one reason Archicad refuses a mesh; 1 mm rounding made them), slab / roof outlines that cross themselves are cleaned before they are sent (78 boulders, 7 of his slabs), elements of the other file are no longer counted as refused; (4) canopy Y arms end in the frame member that really runs there (6 of 54 stopped 11-14 cm short); (5) trees, furniture, people and cars inside one of his slabs stand on its top (45 of 300 sampled trees were up to 4 m under a terrace); (6) log: time split by command
# v2.16aa (own fix, 26 Nov 2026 night; Aras 26 Nov 20:01 UTC "i dont see a reason when their height is exactly the same, floor height is exactly the same why it wouldnt close the edges"): the Desktop check of v2.15 found the reason: the BGA layers were made without an intersection group, Tapir gave them group 0 and Archicad joins nothing on a group 0 layer (0 of 20,275 house walls had a connection; 11 of 12 square corners open; with group 1 on the layer 12 of 12 closed). The layers of the houses, their structure and our buildings / canopies (LAYER_JOIN) now get intersection group 1, also in files that already have them; every other BGA layer states group 0 as before (hidden cutters and season waters must not cut anything)
# v2.16 (Aras 26 Nov 20:06-21:03 UTC: "beams were not touching to canopy top cover also they werent touching to columns or other beams", "foundation ... connects the columns really", roof facets must share edges, "blue triangles" = glass with mullions, the proposal "in more detail" like his published drawings; 20:23 "You'll check every entity that comes out of the script for realism and correctness"; 21:02 "script waits a lot between sending commands"): (1) Desktop probe D of 26 Nov measured Archicad's rules: Beam z = top at the start, Roof level = underside at the pivot rising on its left, Column z = bottom, and an element sent without structureType took the template's COMPOSITE 0.30 m with its own thickness ignored: every wall, slab and roof now states its structure (Basic unless composite) and a slab's level is its top; (2) canopies: skin on louvres on a steel frame member under EVERY facet edge, Y arms ending in the frame, trunks on base plates on the deck (concrete piers where there is none), glazed rooms get a roof slab; (3) his drawn buildings (masterplan layer desings) are built as drawn: walls on his outline, the roof cut into facets along his lines on one shared point set, steel frame, glass facets with his mullion lines, steel columns on base plates (heights ASSUMED); the nodes he did not draw keep their box, now with joined corners and the folded roof standing on its slab; (4) houses: raft, floors and flat roofs run to the outside face of the wall core, so walls stand on the raft; (5) built = designed: every new canopy / node element is read back and compared with its designed bottom and top (one log line per family); (6) speed: ChangeWindow once per create step (CW_ONCE), the masterplan cache read once, the log's "time split" line (inside Archicad calls / own work), BERGAMA_AC_PORT for two builds side by side (build_next v9 --parallel); "refused" counts no longer include the elements built in the other file.
# v2.15 (Aras 26 Nov 20:01 UTC "Dont do extra pieces it slows down the 3d and more objects is always worse find a proper fix, i dont see a reason when their height is exactly the same, floor height is exactly the same why it wouldnt close the edges"): root cause: Archicad joins two walls only where their reference lines meet; neighbouring survey outlines did not share their corners (the v2.13aa snap moved each house onto its neighbours' OLD corners, so two near corners swapped places instead of meeting); now all house outlines are snapped together as one plan: corners of all houses within HOUSE_SNAP_M are clustered onto one shared point, then every corner lying within HOUSE_SNAP_M of another house's side is added to that side, so neighbours share exact points and sides and Archicad's own junctions close the corners; NO extra wall pieces any more (WALL_PIECES False: no v2.10 step walls, no v2.14 connector / filler / face / slot pieces); log: house wall ends not on another wall within 1 mm; v2.14ag (own fix, Aras 26 Nov 15:49 UTC "Revise till you perfect it"; Desktop v2.14af: 411 visible steps 0.7-1.3 m deep along cover edges, 298 of them round 13 cover pieces Archicad refused even with their outline only, so the ground lowered under them was left as an open pit): a refused cover piece is tried again as the refused ground tiles are (v2.13ae): outline and hole points 3 cm or closer merged, then only where they turn, then without its holes; the step that made it is logged; v2.14af (own fix, Aras 26 Nov 18:53 UTC chose "Close them (fill slots up to 30 cm)"; Desktop v2.14ae was worse and the Desktop checks had the wall body on the wrong side: Archicad 3D boxes show CoreOutside + flipped = body LEFT, into its house; with that, v2.14ad has 23 slot spots, all inside 4 thin house outlines that fold back on themselves, 1.5-25 cm between the facing walls): v2.14ad plus SLOT_FILL only (the v2.14ae hairline pieces are dropped): a slot of 0.3-30 cm between the facing bodies of two parallel walls (within 5 deg), of the same house or of two houses, gets a centre-line piece of the wall's thickness along their common length, over their common height; v2.14ad (own fix, Aras 26 Nov 15:49 UTC "Revise till you perfect it"; Desktop v2.14ac: 32 of 34 gap points closed; the last 2 are face midpoints within 2 cm of a wall end that the plain wall box called covered, but Archicad trims wall ends at corners, so they are open): a wall body counts as covering a face midpoint only 10 cm or more back from its own ends (FACE_END_TRIM); v2.14ac (own fix, Aras 26 Nov 15:49 UTC "Revise till you perfect it"; Desktop v2.14ab: 31 of 34 gap points closed, the last 3 open over their full height, each at the outer face midway between two wall ends 2-4 cm apart at an angled corner, two where a taller house stands on / against a lower one): a face piece of the wall's thickness along the line between such two ends (5 cm past each, body on the side of the wall that reaches higher, 1 cm out over the face), from the lower foot to the higher top, where that midpoint is open at some height; walls that only touch in height count; v2.14ab (own fix, Aras 26 Nov 15:49 UTC "Revise till you perfect it"; Desktop v2.14aa: 7 of 34 gap points still open, thin bands where the piece stopped at its own wall's top / foot): every connector / filler piece now runs from the lower of the two walls' feet to the higher of their tops; v2.14aa (own fix; Desktop v2.14 check: 5 of the 8 spots closed but 3,220 ends run on, slit ends 805 -> 2,377, shared-side holes 823 -> 1,327): no wall is changed any more: a short filler piece of the same wall closes a real gap (0.3-30 cm) between a house wall end and the neighbouring house's wall straight ahead; body sides from the house ring; the v2.14 upper parts are off (PARTY_UP_ON) so the fillers are tested alone; v2.14 (Aras 26 Nov 04:23 UTC "Fix the house gaps"; Desktop v2.13ae: 34 open spots, every one where a house wall end stops 0.02-0.25 m short of a neighbouring house of different base, top or thickness, which Archicad never joins): new method, nothing moved or re-owned: (1) such a wall end is run on along its own line into the neighbour's wall body (to its far face where the neighbour does not cover the full height, else 5 cm in), at most WALL_EXT_MAX; (2) a shared side left to a neighbour whose wall ends lower gets this house's wall above it, up to this house's top; v2.13ag (= v2.13ae: the v2.13af shared-side rule is taken back; Desktop v2.13af check: 539 extra lower wall pieces made 1,312 slit ends and 3x the uncovered shared-side samples against v2.13ae); v2.13ae (own fix overnight; Desktop v2.13ad: the 8 refused ground tiles were NOT under their level): a refused tile is retried with its outline points merged within 3 cm, then with its outline corners only (no hole in the ground), and written as sent to cached\\bergama_refused_tiles_<file>.json; a tile the other file builds is not retried (the retry line counted all of them as missing), and a tile still refused is described in the log; v2.13ad (own fix overnight; Desktop v2.13ab check: 8 ground tiles refused even with the outline alone, 12,200 m2 of holes): a ground tile whose cover / reed bed lowering takes a height under the mesh level gets its level lowered (surface unchanged); v2.13ac (own fixes overnight; Desktop v2.13ab checks): (1) reed beds: every single reed clump piece (sazlik) gets the disc its clump stands in, so even the tiniest stamps are in the bed plan and under water (the 604 dry beds); a refused bed water slab is made again from a cleaned outline (the 70 x 25 m bed by 1,350 dry clumps); (2) a refused ground tile is made again with its heights cleaned, then thinned, down to its outline alone, so no tile is left as a hole; v2.13ab (own fixes overnight; Desktop v2.13aa checks): (1) reed beds: a self-crossing bed ring keeps every lobe (shapely make_valid; buffer(0) dropped lobes, so 604 beds had clumps standing dry where no water was planned) and any bed part still without water gets its own; (2) house wall pieces under 2 cm left out (1 zero-length wall refused); (3) every refused element is logged with where it stands (model x,y); v2.13aa (own fixes overnight, Aras 25 Nov 18:29 UTC "make the file perfect till morning dont wait anything from me"; Desktop v2.13 build): (1) stories: a story the file already has cannot be lifted past the one above it, new stories added in the same call can (v2.13: "requested 6.28, got 3.00"; appended stories landed exactly), so the template's stories stay where they are as the first spacers and the rest is added above them; (2) reed beds inside the river outline: the clumps stand on the river bed (they stood on the survey ground up to 1.5 m higher: 604 beds "dry"); (3) neighbouring houses share their walls' lines: each house outline snapped onto its neighbours' corners and edges within HOUSE_SNAP_M (the 1 mm-30 cm slits); v2.13 (Aras 25 Nov 17:21-17:30 UTC, v2.12 review: "draw everything in proposal file according to the masterplan", "smooth out the terrain as much as you can", "fix the story problem", "water should be above the reed beds", "the terrain around reed beds ... smooth them out"): (1) in the working area a survey house, survey wall / kerb line or survey tree is built only where his masterplan drawing shows it (the top-most piece he painted there, not the layer names): under his paving, green, water or buildings it is left out; (2) the survey ground smoothed (Gaussian, SMOOTH_SIGMA_M, change capped at SMOOTH_MAX_DZ) and every height, cover and tolerance check follows the smoothed ground; (3) stories (Desktop probe 25 Nov: Archicad refuses a story 9 m or more tall, so story 1 at +50.23 over story 0 could never be set): spacer stories at most STORY_GAP_MAX apart fill the gaps, all set in one call; (5) every Morph wall network joined into one plan outline and one Morph (joints closed by construction); (6) every wall's reference line on its outside face (core outside on composite walls), body kept in place; (4) every reed bed under water: the water over a bed stands at the river level or higher, the bed floor REED_DIG_D under it, dug at most REED_DIG_MAX, the dig fading out over REED_BLEND_M round the bed; v2.12 (one batch: Aras 25 Nov 16:19-16:33 UTC review of v2.11ag, "gather them all and fix in one go", "please fix all"): (a) "make the terrain more smoother ... looks like a bumpy road ride": ground tolerance 0.30 -> 0.15 m and every grid height averaged over its grid cell (no facet bumps); (b) "road connections are fucked up": road / path / green covers get inner heights every 2 m (was 4 m: narrow strips folded), and the edge groove fix below; (c) "these walls and their connections": a survey wall line built as Morphs is one Morph, mitred at its bends, top following the ground (was one block per straight run, square ends); (d) "all reed beds needs to be in water": the ground in every reed bed is dug to 0.30 m (ASSUMED) under the winter water there and water is laid over the beds outside the river outline; (1) no groove along road / path / green edges: on a free edge (no other piece beyond it) the ground keeps the surveyed height ON the outline and drops to the piece bottom 3 cm inside, under the piece (Desktop v2.11ag check: cover top a median 0.81 m over the ground vertex on the outline); (2) node stories: story 0 alone first, then the node floors added as new stories, each way read back (one go and top-down were refused); (3) log detail for refused cover pieces and dry reed beds; plus v2.11ah. v2.11ah (own fixes from the Desktop v2.11af logs, Aras 25 Nov 15:37 UTC "dont ask me and do this loop for 1 hour or so"): flat roofs and floor slabs Archicad refused (86 in the context file) are made again from a cleaned outline (self-crossings, slivers); in ground tiles that stay over the +-0.30 m tolerance even at the 1 m grid (27), the survey heights themselves become control points. v2.11ag (Aras 25 Nov 15:24 UTC "look at those kinda issues dont wait for my input"; Desktop v2.11af empty build): the master's node stories are set again (the empty file from Aras.tpl has 7 stories 3 m apart and Archicad refused to lift story 1 to 50.23 m past story 2: they are now lifted one at a time from the top); the ground is smoother (Aras 25 Nov 09:20 UTC "ground needs to be smoother"): a flat triangle of the survey triangulation (three corners on one contour: the terraces) gets a middle height from the slope across its open side, every survey height unchanged. v2.11af (Aras 25 Nov 12:30 UTC cycle path screenshot "we dont want these jagged edges and they should finish smoothly and there should be 5cm difference in height"): the ground just outside every road / path / green area now takes exactly the same edge stations as the area itself (it took its own 2 m spacing and zig-zagged against the area edge: the saw teeth), and roads, paving, the quay, the cycle path and park paths stand 5 cm over the ground beside them (a clean edge; green areas flush). v2.11ae (Aras 25 Nov 12:25 UTC "the connections in the roads are fucked", "road and buildings clashes it shouldnt"): road / green / paving areas are cut AT the working-area border, so the proposal file runs up to it and the context file goes on from it (a 50 m tile whose middle lay outside went whole to the context file and left the strip ending short in the proposal); survey kerbs and walls stop at a house wall (the parts within half their thickness of a house come out; before only a piece whose middle was in a house was left out). v2.11ad (laptop v2.11ac run 25 Nov): the master, now a copy of the last master, kept the old hotlinks to the previous parts and got the new ones on top (120,211 elements, every element twice): the old hotlink instances are removed first; his cycle path (one long ring whose middle lies outside the working area) keeps its part inside the working area (was not built); shrubs every 4 m along green edges and groups every 5 m inside (35 in all before). v2.11ac (laptop v2.11ab run 25 Nov: "FLAG Selinos not built (ValueError: too many values to unpack)"): the boulder list lost its trailing comma when the reed slabs left it, so the whole river (bed, water, reeds, boulders, bank walls, historic bridges) was skipped in the proposal file; fixed. v2.11ab (Aras 25 Nov 09:07-09:20 UTC, screenshots; "please fix all accordingly"): (h) "fix terrain + road collisions": the ground under every road / green / paving piece is now held down at its bottom by ALL the height points on the piece outline (the straight-run thinning left only the corners, so ground triangles ran across the road at the surveyed height: the saw teeth) and by points every 4 m inside it; a sliver too small to build no longer leaves a hole in the piece under it; (i) "roads doesnt align on the edges": a piece edge takes its height points where it crosses the fixed 2 m site grid plus every corner of its neighbours lying on it, all kept, so two pieces sharing an edge have the same points and heights; (j) his bridge picture areas (kopruler texture: a 1,829 m2 clip stood as a flat 0.5 m deck over the bank) are no decks; (k) "red road is bicycle road" / "roads should be drawn according to their types": his bisiklet layer is a red cycle path (his B56D61), his yesil_alanlar/path a park path (his E6EFDA), each with its own material, besides the grey car roads, the paving and the quay; (l) thin green strips of his (under 1.5 m) give way where they cross a street; (m) "use outside core whenever you can": the survey walls take the survey line as their outside face (body away from the street), one foot per segment, a line all Wall or all Morph; (n) "reed beds ... more detailed and in the water": reed clumps (GDL, thin stems, seed heads) standing on the river bed and rising through the water, one per piece of his sazlik layer and every 2 m in his su_bitkii rings, instead of 1.5 m green blocks; (o) "we need bushes and such": shrub groups in every park and in his own green areas, which also get benches and lamps (his trees stay his planting layer). (f) "the most top layer being green area so we view it as green area however in archicad you draw both": his slab layers (teras, bina_cerceve, begum_su_merdiven, su_bitkii) keep only the part no later layer of his drawing covers (the ground covers did this already); (g) the ground covers built in the other file of the split are no longer counted as refused; (d) "this is fucked": his su_texture water picture areas (duzenlenmis: a 1,553 m2 ring) are no longer built as one flat slab over the grass; (e) "these should meet": gaps up to 2 m between his green pieces are filled as green ground cover (under everything else); (a) "walls blue line is core outside however referance line is inside fix it, walls meeting is broken in proposal file": the test wall that finds which side Archicad puts a wall body on went through the file split and was dropped in the proposal file, whose fallback (clockwise) put every house wall outside its survey outline; the test wall is now made directly (no split, no record, so it is never "made again" either) and the fallback is counter-clockwise; (b) "dont split houses into two files keep them on one": every house and node building, with everything within 2.5 m of its outline, goes whole into the file its outline middle falls in; (c) "canopy structure is not meeting it is problematic these are not realistic"): the Y column arms stopped short of the canopy roof: their top end was set from the column's own outline vertex height less the 0.30 m louvre layer, not from the roof right above the arm end (the facets slope, up to 0.6 m); now each arm's top end meets the roof skin's underside right above it (facet plane), and the fork sits at 60 % of the height up to the slats' underside above the column. v2.11aa (Aras 25 Nov 07:28 UTC "so fix those and start the run on laptop", 07:28 "that is v2.11aa"; from the v2.11 Desktop cold run): (a) node buildings still on a street after the 20 m search (v2.11: N4 101 m2, N6 16 m2) are tried turned up to 15 deg and moved up to 30 m; failing that, the spot with the least street under them if it halves the overlap (FLAG); (b) parks from 30 m2 (was 100: 4 of 31 got anything); a park with no tree from the grid gets one at its most inner point (1.5 m or more inside), one with no bench gets one mid its longest side; (c) after a SetStories timeout the stories are read back (that waits for Archicad) and compared, so the log says whether they are right; (d) the run time in the last line was the clock (a registration loop reused t0). v2.11 (Aras 24 Nov 22:24 UTC "implement the fixes", "do whatever you need to do troughout the night i want to see a working file when i wake up"; from the v2.10 cold run 24-25 Nov): (a) Morphs are listed in the model check (CLEAR_TYPES): v2.10 took all 2,664 survey-wall Morphs as vanished and made them twice more; (b) every Railing without a BGA Element ID is deleted in every file (RAIL_PURGE: all 4,958 were old Railing-tool balcony railings, only 2,601 were caught); (c) stories: not set in the proposal / context files (every element is on story 0), set in the master after its old elements are deleted, skipped when already right, 300 s limit (SetStories took 600 s in each file); (d) survey park pieces within 1 m joined into one park before furnishing, parks from 100 m2 (v2.10 furnished none); (e) his masterplan_Latest.svg read through MasterplanBase v1.10 (its new layer names answer to the old ones). v2.10 = all of Aras's v2.02 review, 24 Nov 17:29-17:51 UTC, in one version ("keep them together and push them together into a single change"): (a) three files: ..._proposal.pln (everything whose middle lies in his working area), ..._context.pln (the rest), the master (any other name: section helpers, sections, views, publishing, both files as Archicad hotlinks at 0,0) (SPLIT_FILES); (b) survey walls outside the working area and 5 m or more from every section line as one Morph per straight run whose top follows the ground (MORPH_WALLS); (c) survey walls: none inside a street (cut back to the part outside it), stand-alone lines (touching no house, lining no street, meeting no such wall) left out, one wall per straight run up to 0.60 m rise (was a step every 0.30 m); (d) node buildings moved whole off the streets (nearest clear spot within 20 m); (e) the grass is held at the surveyed height every 2 m along every cover edge (roads / paths no longer float or sink at their edges); (f) water: four season water bodies (winter, spring, summer = the 4.0 x 0.30 m strip held full, autumn), each on its own layer, levels = thalweg + that season's depth along the bed, never under the thalweg (it no longer breaks off), winter on; the summer strip is cut into the bed; (g) house walls: an open end runs onto another wall's end within 0.50 m (turning at most 10 degrees) or a short wall closes a 5-50 cm step to a parallel wall; (h) the survey parks get trees, benches, litter bins, lamps and picnic tables (Archicad library parts by name; all sizes and spacings ASSUMED); (i) "sometimes trees are created inside the buildings it should not happen, like they shouldnt collide"): a tree was checked only by its trunk point (0.5 m) and only against the surveyed houses; now its whole crown (radius 0.575 x its width, the +15 % size jitter included) must stay clear of every house wall and of the node buildings' footprints (buildings.json), else the tree is left out and counted in the log. v2.09 (Aras 24 Nov 17:16 UTC: "istinat duvarlari isaretli yerlerin hepsinde olmamali cunku onu gerektiren kot yok" = the retaining walls should not stand at every marked place, because the levels do not call for one there): along his istinaat lines a bank-wall piece is built only where the surveyed ground either side differs by RET_MIN_M (0.60 m, ASSUMED, the same rule as the other retaining walls) or more; level stretches get no wall (they got a 1.0 m wall before). v2.08 (Aras 24 Nov 16:53-16:54 UTC, his masterplan.svg layers: "doldurma is the generic green areas as before", "doldurma renk is fills and such to hide imperfections of drawings", "layer 50 is visual fixes for some green areas", "belki yesil ... decided to be all green areas"; asked whether to leave the fix layers out: "you can include them off with the green areas"): doldurma, Layer 49 and belki yesil are built as green (park) and no longer on "unsure" layers; Doldurma renk and Layer 50 are built as green pieces with the other green areas (top layer wins where pieces overlap, as before). v2.07 (24 Nov night, the v2.06 Desktop run: 169 house wall ends still meet no wall, 121 of them 5-50 cm short; 8 Element IDs not stamped with no reason given): (1) the wall-end snap also closes two more cases: a wall that stops short of a wall in line with it (parallel, same line within 5 cm) is run on to that wall's end, and two walls that both stop short of the corner where their lines cross (within 0.60 m) are both run on to that corner, the other end only when it meets no wall either. (2) when only part of a batch of Element IDs fails to stamp, the failed ones are tried again through the Archicad API and the first refusal is logged. (3) the QA report sorts the 5-50 cm wall ends further: parallel in line, parallel side by side, lines cross beyond the other wall, other. v2.06 (24 Nov night, the v2.05 Desktop run): (1) the 1,650 balcony railing objects were still taken as hand-edited (their stored box is off by more than 0.60 m, so v2.05's tolerance did not help) and made again each run; AcBuild's balcony railing objects (Object, part "houses") are now never locked: kept when their data is the same, and the v2.00 cleanup removes the doubled set. (2) 161 house wall ends stopped 5-50 cm short of another wall: before the walls are made, an end that meets no wall is moved onto the nearest non-parallel wall of the same height range within 0.50 m (a T-junction; move at most 0.60 m, ASSUMED), so the house is closed. (3) the "duplicate copies" log line counts per element type correctly. v2.05 (24 Nov night, the v2.04 Desktop run: all 1,650 balcony railing objects were taken as hand-edited, because their 3D box had moved more than 2 cm between runs without anyone touching them, so 1,650 new ones were made on top: Objects 2,119 -> 3,769): AcBuild's own GDL objects (railings, trees, furniture, lamps, people, cars) now count as hand-edited only when their box moved more than EDIT_TOL_OBJ_M 0.60 m (ASSUMED, as for walls); the doubled railings are removed by the v2.00 same-fingerprint cleanup on the next run. The QA report also sorts the wall ends that meet no wall by cause: another wall within 5 cm in plan but at another height, or the nearest wall 5-50 cm away, or farther. v2.04 (24 Nov night, the v2.03 QA report: 158 house wall ends meet no other wall): a side shared with a taller neighbour was left out whole when the neighbour's wall covered 80 % or more of it, so up to 20 % of the side stayed open (a hole in the house); now the part of the side the neighbour's wall does not cover (0.30 m or longer) is built as its own wall, storey by storey, without openings. v2.03 (24 Nov night, Aras 23 Nov 21:12 UTC "apply the fixes back to back"; v2.02 Desktop run on the v1.90 backup): (1) the 4,958 old Railing-tool railings were still not deleted ("0 ... deleted"): Archicad's Get3DBoundingBoxes gives no box for a Railing (it has no 3D body of its own, only its posts and rails do), so v1.98 never found one on a balcony; v2.03 takes the plan box from Tapir Get2DBoundingBoxes for every Railing without a 3D box and matches its centre to the balconies of this pass as before (height test skipped for those); the log counts both. (2) 1,282 solid links refused as "already linked" each run: such a refusal now counts as made (recorded, not retried, no FLAG). v2.02 (Aras 23 Nov 21:02 UTC research v2 archicad_3d_speed_v2.md + "also do fold in other fixes that you have found"): at the end of the run, before the save, a read-only QA report goes into the log and cached/bergama_archicad_site/qa_v2_02.json: (1) terrain-layer meshes of this pass that overlap in plan, counted by label pair with their area, so the 1,004 pairs of the v1.96 check can be told apart (expected: bank-zone covers and section ground strips over the 50 m tiles, by design); (2) house wall ends of this pass that meet no other wall (within 5 cm in plan, overlapping in height), with their place; (3) the GDL parameters of one placed tree of each library part, one house window and one door (research v2 Q3/Q16: the detail parameter names are NOT FOUND in the docs, so they are read from the model for the next version to set). Nothing in the model changes. v2.01 (Aras 23 Nov 20:50 UTC "i dont know that keeping the ram guard makes sense now after we found out that the problem was a unstable overclock"; v1.97 had stopped on the Desktop at 2.3 GB free before ground view N1-B): low free RAM no longer stops the run; it is logged once per step as a FLAG and the build goes on (Windows pages to disk: slower, not stopped). v2.00 (23 Nov read-only check of the v1.96 model: each section ground view and two historic bridges stood twice with the same fingerprint): before the build, AcBuild elements of the same kind with the same fingerprint (the same data) are reduced to one, the copies deleted; within a pass, the same data asked for twice gives one element, not two. The 1,004 overlapping terrain mesh pairs the check also found are not touched yet: their cause is not known. v1.99 (Aras 23 Nov "Also these could have happened on other places please do it"): after the build, every element without a BGA ID that is an exact twin of an element of this pass (same kind, 3D box within 5 cm on every side) is deleted as a leftover copy, for every element kind AcBuild makes (walls, slabs, meshes, roofs, objects, windows, doors, columns, beams, railings); elements without a twin are Aras's and stay; the log counts both. v1.98 (23 Nov read-only check of the v1.96 model: 4,958 Railing-tool balcony railings of earlier passes still stood next to the 1,650 new railing objects): the Railing tool never took the BGA Element ID, so AcBuild treated those railings as Aras's own and never removed them; a Railing without a BGA ID, about one railing high and centred within 0.6 m of a balcony of this pass, is now deleted as an old AcBuild balcony railing; every other Railing is left alone. v1.97 (Aras 23 Nov "Also like we need to optimize the model everywhere we can"): ground-cover pieces start from a 200 m grid (was 100 m); where the ground under a piece rises more than 1 m it is still quartered, to the same 100 / 50 / 25 m boxes as before, so only flat areas change: up to four pieces become one, with fewer seams and fewer meshes, the same top surface and the same body depth limit. v1.96 (Aras 23 Nov "And improve 3D viewing speed", "Yes without losing too much quality please"; the Desktop ran out of memory on ~1,650 Railing-tool balcony railings, which were also rebuilt on every pass): each balcony railing is one light GDL object "BGA Balcony Railing" (top and bottom rail, corner posts, bars every 0.12 m, 1.10 m high, same place and height), kept between passes like other objects; the Railing tool is used only if the object cannot be made. v1.95 (Aras 23 Nov "And improve 3D viewing speed", "Yes without losing too much quality please"): the ground tiles (50 m) carried a height every 1 m along every tile edge, far more than inside a tile; an edge now keeps a height only where the ground bends more than GROUND_EDGE_TOL_M (1 cm) away from a straight line, plus every cover crossing; both tiles of a shared edge test it in one fixed direction, so they keep the same points and no gap opens. v1.94 (Aras 23 Nov "try to those optimizations where you can like improve the file in overall"): the ground mesh under and around the covers (about 188,000 pinned heights in v1.88) keeps, along each straight outline edge, only the heights the shape needs: just outside an outline where the survey ground bends more than 2 cm, on the outline (the lowered ground under a piece) where it bends more than 1 cm, half the 2 cm gap under every piece, so the ground still never touches a cover; fewer ground triangles, smaller file, same look. v1.93 (Aras 23 Nov "The 3D was so lagging can you do some improvements on that please ?"; no quality loss, Aras 19 Nov): the ground-cover meshes (roads, pavements, parks, bank zones; about 5,200 pieces) carry only the heights that change their shape: along each outline edge a height point is kept only where the ground bends more than COVER_TOL_M (2 cm) away from a straight line (was every 2 m), and the inner height points (every 4 m) are left out where the whole piece lies within 2 cm of one plane; the drawn surface stays within 2 cm of the survey everywhere, with far fewer triangles in 3D. v1.92 (22 Nov laptop run: the save before the solid element operations ran past its 30 min wait, the build went on sending operations to a still-busy Archicad and it crashed, so nothing was saved): when a save runs past its wait, the build waits until Archicad answers again (up to 60 min) and saves once more; if the model is still not saved, no solid element operations this run (they stay in the pending list) and the run ends cleanly. v1.91 (Aras 22 Nov "I am pretty sure connection between walls are still bugged"): where a house leaves a shared side to its taller neighbour (v1.88), its two walls meeting that side ended in the air on its own reference line, short of the neighbour's wall (a gap of its outer skins, no junction); they now run on to the neighbour's wall reference line, so Archicad joins them as T-junctions; every house wall's foot and top are rounded to the millimetre first and its height is their difference (two separate roundings could leave a 1 mm step between sides or storeys). v1.90 (Aras 21 Nov 16:37 UTC card "Keep, lower to 1.0 m"): the survey boundary walls along the streets (SINIR_DUVAR, SINIR_HARAP_DUVAR) 1.0 m high (was 1.5 m), still ASSUMED. v1.89 (21 Nov, QA of the v1.88 Desktop run: only 25 of 63 lamps, Street Lamp 01 refused): a lamp is kept unless it stands inside a house (was: within its 1.2 m box of a wall or another object; the pole needs only 0.15 m) and the library lamp, when refused without a size, is tried again with the lamp size before AcBuild's own lamp; lamps left out are counted by reason; no tree whose crown reaches under or into a canopy (tree crowns cut through the canopy roofs). v1.88 (Aras 20 Nov 09:50-10:03, effort High: "fix roads and streets ... retry with a different approach", "just draw the landscape underneath it ... both are constructed in the same space it shouldnt", "same two object shouldn't be constructed in the same area", "you are mixing a lot of areas for what they are in the masterplan", "you are drawing road outlines as walls", "two walls in the same place", "slab extends to the outer face of the walls", "these lamps are wrong", canopy "walls are everywhere"): GROUND COVERS: every surface area (his masterplan surface layers in his drawing order, the survey roads + parks, the bank zones) is one set of non-overlapping pieces (the one he drew on top wins), each a Mesh body draped on the surveyed ground, and the ground mesh is lowered under every piece (no overlap, no solid element operation; needs shapely); his surface layers are no longer flat thin slabs; no kerb walls on the road edges; survey walls step with the slope (were metres-high flat-topped walls); a side shared by two houses gets one wall (the taller house's); the house ground slab ends at the inner wall face; canopy louvre slats fixed to the roof underside; survey lamp points within 3.2 m merged into one lamp, Archicad's Street Lamp turned to the nearest road; rosemary as Shrubs. v1.87 (Aras 19 Nov 09:21-09:22 "you need to have a slab and you should use it in core top and with core outside you need to turn those walls into house walls ... every wall should go from bottom link to top link core top's"): house walls are composite with their reference line on the core's outside face (the footprint pulled in by the outer skins, so the plaster face stays on the outline and the core lines meet at the corners), drawn so the body lies inside (side read from one test wall); floor slabs are composite with their reference plane on the core top; every storey wall runs from the core top of the slab below to the core top of the slab above. v1.86 (Aras 19 Nov 09:20 "run intersact command for every intersection": Archicad's Auto-Intersection is switched on at the start, so every junction is intersected as it is made; "their height changes ever so slightly so intersect command doest works"): every ground-floor wall of a house starts at the same height, the lowest ground under any of its sides (was each side at its own ground), so all walls of a storey share base and top and Archicad intersects them. v1.85 (Aras 19 Nov 09:16 "something is wrong with house drawings aswell please fix those aswell": wall layers showing at every corner, a line at every floor, a loose band at the roof): house walls on centre reference lines pulled in half a wall from the footprint, so they lie inside it and their lines meet at the corners (were outside-face lines); floor slabs and the flat roof inside the walls (were on the footprint, their edges on the facade); no cornice band. v1.84 (Aras 19 Nov 09:12-09:13 "respect the site_alan everywhere ... if something is half out half in dont draw it. It needs to be in the area +%90 so you can draw it with the cutted plane"): every element sent to Archicad is measured against site_alan: under 90 % inside (area, length or point) it is not made; 90 % or more, slabs / meshes are cut and walls / beams trimmed at the edge; houses the same on their footprint. v1.83 (Aras 19 Nov 09:00-09:06): ground heights only where the drawn ground would otherwise be more than +-0.30 m off the survey ("+-30 or even 40 should be fine"); road + park skins raised by the most the ground mesh can fold between its points, so the ground no longer covers them ("roads still dissappear under ground"), on the ground's own heights, in cells of 200 m that are quartered only where Archicad refuses one ("make the road parking surfaces larger"), cut to site_alan; one Railing per balcony ("balcony rails as one railing per balcony"; windows as they are); the real 3D library trees Tree Model Detailed / Pine Tree Model / Fronded Tree variable ("use rather high poly real 3d trees"); our node buildings + canopies built in the site file ("buildings and areas from our masterplan is not built": Bergama_buildings.pln never existed); houses off the modelled ground left out ("goes out of the topography"); road, park and pavement bodies, steep / thin / tiny road pieces handled ("with real thickness"). v1.82 (Aras 19 Nov 08:49 "can we do anything to make scripts run faster", "i dont want any quality loss with the changes"): the same model, faster: Archicad's Suspend Groups is on while old elements are deleted (v1.78 lost and rebuilt 3953 kept walls, 1666 windows and 26 doors when house-group members were deleted), and a "time by step" log line shows where the minutes go. (v1.80 / v1.81 withdrawn by Aras.) v1.79 (v1.78 run 19 Nov: the embedded GDL library call timed out after 15 min and all 803 trees were left out): Archicad's own library trees are now picked in every case (a plant word required, the species word at a word start, else the most detailed generic broadleaf / conifer / shrub of its group); the embedded AcBuild parts are not sent again when the project already holds them with the same scripts, and are used after a timed-out call if they arrived; a wall whose 3D box moved less than 0.60 m (Archicad trims walls at junctions with remade neighbours) is no longer locked as hand-edited (v1.78 locked 548 elements). v1.78 (Aras 19 Nov 07:22-07:25 "dont draw roads like this", "just draw them from outlines not like whole ground and just elevated where the part of the road is", "draw the roads properly", not slabs: they might collide with the houses' slabs): roads + parks are ONE Mesh-tool skin per outline (town blocks as holes) lying on the ground AS ARCHICAD BUILT IT (were 50 m cells lifted by the tile error, up to 0.6 m); no slab, no SEO. (07:20 "many of the houses are not closed off", 07:26 "Many of those houses misses walls and etc."; v1.77 kept 1551 roofs but only 588 were in the model): every element of the pass is looked up in the model after the old ones are deleted and again at the end; any that vanished is made again and FLAGged by type. (07:29 "Check the script for such gaps aswell"): house outlines tidied before anything is built: an edge under 0.30 m used to be skipped (a gap in the walls), now it is merged into its neighbours; spikes removed; a v1.76 corner move that would make the outline cross itself (Archicad then refused its roof / slabs) is not made. (07:20 07:21 "tree's are really bad as assets find something more detailed more proper looking"): walls (kerbs, survey walls, bank walls, retaining walls) are no longer broken where the ground under them changes height (LINE_RISE_M off): one wall per straight run; trees: the most detailed tree / shrub of Archicad's own loaded library matching each species (by name) is placed instead of AcBuild's simple GDL tree, which stays only where no library part matches. v1.77 (Aras 19 Nov 06:43 "join them aswell as long as lines are connected archicad does to connection itself"): T-junctions too: a kerb / survey wall line end that stops within SNAP_M of another such line (not at its end) is moved onto that line, so the reference lines touch and Archicad makes the joint. v1.76 (Aras 19 Nov 05:52 "make sure that script doesnt constructs items on top of each other", "items shouldn't collide", "their construction line (like the blue line) must always connect each other"): no collisions: overlapping survey houses no longer kept as they are (the smaller one's corners that lie inside its neighbour are moved onto the neighbour's wall line), no tree / furniture / person / car inside a house or on top of another object (trunks at least TREE_GAP_M apart, other objects by their own size), no kerb / survey wall / retaining wall piece through a house, no kerb on a bank wall line; reference lines meet: retaining walls mitred at their corners (were offset edge by edge, leaving gaps), kerb / survey wall ends within SNAP_M of another end joined to one point. v1.75 (Aras 18 Nov 13:23 UTC "also check other drawing rules such as these and make them correctly drawn", "like everything"): each historic bridge (Ulucami, Üç Kemer) is ONE element, a GDL object made for it with its real arch curves, piers and deck in one stone body (was up to 36 stacked slabs per arch + pier walls; the old way stays only as a fallback); road / park ground skins in 50 m cells, the ground tile size (were 20 m cells: about 6x fewer meshes). v1.74 (Aras 18 Nov 13:22 UTC, decision card: "Yes, wall down to ground"): on a slope the ground-floor wall of each house side now runs down to 5 cm under the surveyed ground at that side (its ends and middle), covering the grey raft edge, so the facade reads as one composite wall down to the ground; its door and windows keep their heights above the floor. v1.73 (Aras 18 Nov 13:20 UTC "multiple stacks on the walls should be it's own composite instead of different walls stacked", "these goes for anything that is composite"): the canopy stone plinth and timber deck, two slabs stacked on the same outline, are now ONE composite slab (Bergama floor - canopy: timber deck on stone plinth); walls, floors and roofs were composites already. v1.72 (Aras 18 Nov 13:17 UTC "this applies per story like if a object is divided into two different stories they should be divided"): one element per straight run WITHIN each storey: house walls one per side per storey again (v1.70 had them raft to eaves), frame columns one per storey again (v1.71 had them raft to roof), node building walls (long sides with their glass bays as windows, and ends) now one per side per storey (were full height). v1.71 (Aras 18 Nov 13:15 UTC "not just for that house for every single drawing"): the one-wall-per-straight-run rule also for the bank walls on his istinaat lines and the retaining walls along plinths / terraces / masterplan slabs, node building long walls (one wall per side, the glass bays as windows in it), house frame beams (one beam per grid line, not per span) and columns (one per grid point, raft to roof, not per storey); 13:16 "these apply for slabs, walls, beams and etc.": their 4 m test pieces next to each other become ONE wall (new wall only where its top would change by more than LINE_RISE_M or where a piece is not needed). v1.70 (Aras 18 Nov 13:12 UTC "draw a single wall or slab where you can", "there are a million walls"): one wall per straight side: house footprints drop survey points that lie within STRAIGHT_TOL_M of the line between their neighbours (the same footprint for walls, slabs, raft and roof), and each side is ONE wall from the raft to the eaves (was one wall per storey; windows stay per storey); survey kerbs / walls: straight runs merged the same way, no 6 m chopping (LINE_SEG_M off), new piece only where the ground rises more than 0.30 m along it (was 0.10 m). v1.69 (Aras 18 Nov 13:09-13:11 UTC "roads and bridges are fucked", "look at these roads"): roads were flat black (Archicad surface "Pavement - Asphalt Dark") with the ground poking through: roads now take the plain road grey 8C8B87 (no texture), and each road / park skin sits over the 50 m ground tile by that tile's own measured deviation from the survey (+3 cm), so the tile no longer shows through; bridges: arch soffits in 36 steps (was 12), and his bridge outline over a historic bridge (Ulucami, Üç Kemer) is no longer built as a second flat deck on top of the arches (it floated at the highest bank height). v1.68 (Aras 18 Nov 13:07 UTC "please add all the objects back trees and all and dont do the trees with slabs"): GDL objects on again (GDL_OBJECTS True: trees per species, street furniture, people, cars, made in the embedded library as in v1.62); trees are ONLY GDL objects: a tree whose object could not be made is left out and flagged, never built as trunk + crown slabs, and the old slab trees are deleted as leftovers. v1.67 (Aras 18 Nov 13:02 UTC "you'll also add everything that has been removed troughout the process right ?"): the per-section ground meshes are back (SECTION_BANDS True): the v1.65 test showed they were not why 3D hung (the solid links were), so the sections get their seamless ground again; their kerb / wall cuts follow the v1.66 rule (only near the section line). v1.66 (Aras 18 Nov 12:57-12:58 UTC: with all ~29,400 solid links removed the whole-site 3D opens after reopening; "seo off was the way to go", "keep that in mind troughout the next edits", "it is as little as possible"): solid element operations ONLY where they show: within SEO_CORR_M of a section line (the cut faces), the river bed bodies opening the ground into the channel, the river water cut by its bed, and the section slots; all other links (buried feet, plinths, kerbs, trunks, pavements away from the cuts: hidden inside the ground in 3D) are not made, and AcBuild's own older ones are removed. v1.65 (Aras 18 Nov 12:34 UTC: 3D stuck "Processing Elements" even with every BGA layer hidden; 12:35 "we can redraw it if needed"): TEST: no per-section ground meshes (SECTION_BANDS False): the 13 meshes (120,923 heights) and their cuts are deleted by this run, the v1.56 ground strips + slots come back on the section lines, section views go back to "BGA - all". v1.64: solid links that AcBuild made earlier but no longer wants (e.g. the v1.44-v1.60 kerb / wall cuts in the 50 m tiles, which v1.61 moved to the section grounds) are removed from the model; before, they stayed and kept the reopened 3D heavy. v1.63 (Aras 18 Nov 12:11 UTC "no dont bake objects the file is heavy enough"): no GDL objects at all (GDL_OBJECTS False): trees stay trunk + crown slabs as built so far, no street furniture, people or cars. v1.62 (Aras 18 Nov 11:50 UTC "what about the objects ?"): on 18 Nov every GDL object was refused ("The library part 'Bergama Olive.gsm' is not editable ... only a library part loaded from a writable file can be modified"), so trees stayed slab trees and there was no street furniture, people or cars; the objects are now made inside the project's embedded library with their scripts in one step (Tapir CreateLibraryParts, named "BGA <kind>"), the old folder route only as a fallback. v1.61 (Aras 18 Nov 11:42 UTC "i want to inspect whole 3d model"; full 3D ran 30+ min on one core): the ~16,000 survey kerb / wall pieces cut only the section views' own ground meshes (hidden in 3D), no longer the 50 m tiles that 3D shows, so most of the ~50,000 solid element operations drop out of 3D while the sections stay clean (no edge lines, Aras 11:43); in 3D their buried foot is inside the ground and unseen. v1.60 (Aras 18 Nov 10:27 UTC: only .bat files stay in Downloads\Bergama, everything else moves to Downloads\Bergama\Project Files): the root is "Project Files" when it holds scripts\, else Downloads\Bergama as before. v1.59 (Aras 18 Nov 09:56-09:58 UTC, N1-A PDF "this is fucked", "shaded is drawn semi properly", "thise vertical lines is still there"): uncut fill back to material colour, shaded (with the uniform pen colour fill Archicad drew the uncut walls and hills as white with no outlines, so only the window frames showed); the section views' own layer combination ("BGA - section <name>", tiles hidden) and override combination are now set on every run on every section view already in the View Map (v1.58 set them only on views it made, so a file with views from an earlier run kept the tiles and their seams). v1.58 (Aras 18 Nov 08:44 UTC "sections do draw each line between ground cells why is that ? Cant we fix that ? While keeping the file workable"): every 50 m ground tile is its own mesh and Archicad draws each mesh's outline, so the sections showed the tile grid on the ground behind the cut. Each of the 12 site sections now gets one ground mesh of its own over everything it sees (the cut line to 200 m behind, with the tiles' own heights inside it, so the same accuracy), on a hidden layer "BGA Ground view <name>"; its view uses the layer combination "BGA - section <name>" (tiles and the other views' ground hidden), so the section sees one seamless ground; plan, 3D and the other views keep the tiles; the v1.56 strips + slots are only made where a view mesh could not be. v1.57 (Aras 18 Nov 08:17 UTC: his Model Appearance screenshot; "use tree objects as 3D object according to the tree type"; "can we decrease both drawing time"; "i dont want some detail to get lost"): section uncut fill = uniform pen colour fill, non-shaded, window background, uncut pen 81 (also ends Illustrator's "unknown shading type"); fade distant = uncut fill on, uniform pen 102, window background; willow and tamarisk get their own 3D tree objects (were the general deciduous one); on a PC with more than 64 GB RAM the solid element operations go 200 per call (was 50) and the Element ID / layer calls 2000 per call; progress lines in the labelling step; nothing is left out. v1.56 (Aras 18 Nov 07:48 UTC "please make tree's out of objects also there are a lot of section drawing errors ... unkown shading type error when opening with illustrator"): the GDL objects are made, then the libraries reloaded and their scripts set again (18 Nov: "No loaded library part 'Bergama Olive.gsm'"); a section record from another project (0 sections listed and 0 AcBuild elements found in the open file) is dropped, so the sections and their View Map items are made fresh (18 Nov: 25 old sections looked for, View Map "Failed to clone"); the section settings stay Aras's own (16 Nov 11:22 screenshot: uncut Surface - Color Fill, Shaded); section stray lines (his N1-A PDF, 18 Nov): one ground strip per section line in a slot cut out of the 50 m tiles by a hidden slab (no tile seams), kerb / wall pieces short enough on slopes to rise at most 0.10 m (no tall posts), road / park cells and pavements as skins on the ground (no flat-bottomed boxes), cut survey houses drawn as one grey fill with pen 81 by the override combination "Bergama - sections" set on the section views. v1.55 (Aras 18 Nov 06:00 UTC "is there any patch have been missed ... optimizing the file for lower resource usage"): Element IDs are written with Tapir's own command first (the Archicad API call wants a typed value and refused all 23,052 on 17 Nov; it is now only the fallback, with its typed value), a GDL object that is not made logs Archicad's reason, the house frame line no longer calls every context house "masonry". v1.54 (Aras 17 Nov 13:55 UTC "yes please"): survey houses back in the site file (part "houses"), parts left to the other file logged as such (not "kept"), Element ID stamping falls back to Tapir and logs its error, the bridge loop no longer shadows bed(), the ground grid thinned to the heights the 8 m grid cannot give within the tile tolerance. v1.53 (Aras 17 Nov 12:33 UTC "auto save of the file"): the project is saved at the end of every run. v1.52 (Aras 17 Nov 12:16 UTC "make this bergama_Site file as the site file only, our canopies and our own buildings should be linked to it that way it would be easier to edit the buildings by hand and take drawings out of these"): two Archicad files from one script, chosen by the open project's name: Bergama_site.pln = the site (terrain, river, streets, survey houses, trees, furniture, his masterplan landscape pieces: terraces, seating tiers, bridges, bank walls) WITHOUT our canopies and node buildings; Bergama_buildings.pln (any name with "building") = ONLY our canopies + node buildings, same origin (taken from the site file's record), to be hotlinked into the site file at 0,0 (File > External Content > Place Hotlink, once by hand); each file has its own cache folder; solid element operations only between elements of the same file (the canopy plinths no longer cut the site ground); v1.51 (17 Nov 15:07-15:11 local: the v1.50 run built every element, then Archicad crashed in the solid element operations with 4.4 GB RAM free, before anything was labelled): the elements are labelled (BGA Element IDs), put on their layers and grouped FIRST, the project is saved (Tapir SaveProject; Aras gives the project a file name once), and only then the solid element operations are made, 50 per call with the RAM guard and a progress line each; the ones not made are kept in cached/bergama_archicad_site/seo_pending.json and the next run (in the reopened saved pln) makes them; the cut elements are labelled again and the project saved again at the end; v1.50 (17 Nov 14:56 local: Archicad 30 crashed at walls 7951-8100 while its 3D window was regenerating, and v1.49 then retried every chunk for minutes): when Archicad stops answering (connection refused / reset) the run stops at once with an ERROR (the launcher's red window), naming the step; v1.49 (option A for the Desktop's 24 GB, the v1.48 run stopped by its RAM guard at 14:44 with Archicad at 12 GB): CONTEXT_FRAMES = False: the existing survey houses get no RC columns / beams (inside their walls, invisible at site scale; about half of all elements); every house keeps its raft; the frames made so far are deleted as no longer wanted; a RAM-guard stop now stamps the elements made so far with their BGA Element ID before it ends (v1.48 stamped only at the end of a full pass, so its stopped run left its elements unlabelled: start that project fresh); v1.48 (Aras 17 Nov 11:10 UTC: Claude app, Rhino and Archicad crashed on the Desktop, 24 GB RAM; "something wrong with MCP connection"): run it standalone with only Archicad open (run_acbuild.bat: plain Python, survey from cached/bergama_survey/survey.json, no Rhino, no MCP); Tapir chunks 150 elements (was 400) and ground tiles 15 per call (was 40); a RAM guard before every Tapir call: under MIN_FREE_GB = 3 GB free it waits 120 s, then stops cleanly (FLAG; the next run resumes through the BGA IDs); logs/bergama_acbuild_progress.txt gets one line per call as it happens (the main log is only written at the end), so a crash leaves its last step on disk; v1.47 (Aras 17 Nov 09:58-10:37 UTC "just use latest masterplan version", "base of off that masterplan only": his laptop-Desktop masterplan.svg of 15 Nov 19:06, md5 9a344ff22724396ed846b31b9d2d633e, placed as Data/assets/plan/masterplan.svg -> MasterplanAI -> master.svg -> MasterplanBase -> masterplan.json, the only masterplan AcBuild reads): its layers checked against AcBuild: araba_yolu and doldrurma (were not built) now built on "BGA ? unsure" layers; his planting willows, olives and tamarisks (were skipped: no size) built as GDL trees (olive 5 m sourced; willow 10 m, tamarisk 4 m ASSUMED, FLAG); "normal" unsure layer dropped (not in the file); v1.46 (Aras 17 Nov 09:54 UTC "do the things that you need to do": research pack v3 R1-R10 folded in, Data/research_pack_v3_combined_2026-11-16.md): beams 0.25 x 0.54 m (TBDY 7.4.1.1, 3 x slab; was 0.40), columns 0.30 m confirmed (TBDY 7.3.1.1); pitched roofs 18.3 deg = 33 % (Bergama KAIP 6.5.16; was 30 deg); traditional houses get KAIP windows 0.80 x 1.60 m and doors 1.20 x 2.20 m; balcony rail 1.10 m (Planli Alanlar Md. 38(1)); pavement build-up 0.27 m (SECONDARY); ancient walls 4.0 m (press); plane 30 m, stone pine 15 m (vdberk lower end); kerb, garden wall, olive height, seating 12 x 30 now sourced; everything NOT FOUND stays ASSUMED; v1.45 (Aras 16 Nov 11:46-12:06 UTC): ONLY the site_alan square is built (MapBase frame; "i dont want anything that would be a burden to the pc and process out of the site_alan"): ground tiles clipped to it, buildings, streets, river, trees and objects inside it, everything AcBuild made outside it deleted; the ground per tile as coarse as the survey allows within +-2 % of the tile's height range (never under 0.05 m) on a 8 / 4 / 2 / 1 m grid of survey-TIN heights, every deviation logged ("keep it at the sweet spot"); pavements are Mesh-tool skins sewn to the road meshes at the kerb ("multiple meshes sewed together"); bank zones: grass skins between the survey top- and toe-of-slope lines (SEV_UST / SEV_ALT), cutting the ground; every tree (his planting, the survey trees, every survey olive symbol) a simplified real-life GDL object per species ("not cartoon ... sweet spot"); street furniture in 3D from the survey symbols (lamps, fountains, bus stops, statues, monuments, flag poles, minarets) as GDL objects; people and cars from his assets layer (shapes grouped and sorted by size); every element on a BGA layer of its part, layer combinations, one group per house, a per-part rebuild switch (cached/bergama_archicad_site/parts.txt); survey stairs on "BGA Stairs * existing (survey)"; sizes of objects ASSUMED; v1.44 (Aras 16 Nov 11:37-11:40 "columns should be travelling two floors they should be linked by the upper floor", "single beam travelling all across the grid"): house walls and frame columns one per storey (floor slab top to the next slab / roof), beams one per span between columns; windows, doors and balconies on their own storey's wall; (Aras 16 Nov 11:37 "proper ways of drawing ... to give the calculations right in the end and make it more properly displayed"): every Bergama building material gets an Archicad connection priority (MAT_PRIO: structure over masonry over screed over insulation over finishes; ground and water lowest), so junctions of walls, slabs, columns, beams and the ground clean up by material; (Aras 16 Nov 11:36 "why not meshes for bodies like water and such ?"): the river water is one Mesh body per river outline (was 5 m slab cells stepping down the river): its top = the season water level down the river, points every WATER_CELL_M, its body down to under the bed; the river bed body cuts it, so water stands only above the bed; (Aras 16 Nov 11:35 "you do have the real floor count information of somekind"): the survey's own floor-count labels (YAZI_KAT_ADEDI, 11,261 texts) give each footprint they stand in its floor count (was: the MapBase count, 7,131 houses without one); (Aras 11:25 "the stairs should follow the real survey data where possible") the survey building stairs (BINA_MERDIVEN, 17,392 step-edge lines with their heights) are grouped into flights and built tread by tread (Slab tool, top = the surveyed step height, down to the ground, cutting it); (Aras 16 Nov 11:33 "nothing should sink into ground if something is in ground it MUST use solid element operations"): every element that reaches below the surveyed ground cuts it: house walls whose foot is under the ground (uphill sides), survey kerbs and walls (dropped in v1.32 for speed; the tile index makes them cheap now), boulders and reed beds (ground and river bed), tree trunks; the log counts every kind; (Aras 16 Nov 11:32 "also roads should be the same way so does the pavement around it"): road and park cells are Mesh-tool bodies whose top is the surveyed ground (points every TOWN_PT_M, town blocks as holes), 0.30 m under its lowest point, and they cut the ground (SEO; was a slab shaped by the terrain); pavements from the survey kerb lines: a Slab-tool strip from each kerb piece to the nearest building face on its side (at most PAV_MAX_M, ASSUMED), top = kerb top, PAV_T_M build-up (ASSUMED); it cuts the ground and the road under it; (Aras 16 Nov 11:31 "3D should look like a real life site"): the materials outside his legend take the textured Archicad surfaces of the project (REAL_SURF: stucco, brick, concrete, clay roof tiles, asphalt, grass, earth, gravel, foliage, bark, water); his legend materials keep his colours; tree crowns foliage, trunks bark, water cells water; (Aras 16 Nov 11:31 "river sohuld be a proper river bed drawing with solid element operations rather than setting a slab and calling it a day"): a river bed body per river outline (Mesh tool, gravel): its top = the channel: the thalweg of each river section line (Sections cache z_th, linear between them down the river) at the centreline (Data/selinos_centreline.json), rising to the surveyed ground at his outline (parabolic cross-section ASSUMED), never above the surveyed ground; it cuts every ground tile upwards (SEO), so the ground opens into a real channel; plinths and terraces cut it, it cuts the water; the water cells reach down to the bed; (Aras 16 Nov 11:21 "sections dont cut trough the meshes"; found 11:31: v1.41 gave every Bergama material the cut fill "Solid + Dot & Dashed" in pen 1 (the first fill named "solid"), so cuts drew a pattern, not a hatch): each material gets the Archicad fill of what it is (ground Earth, concrete Structural Concrete, brick Common Brick, stone Rubble / Cut Stone, insulation Rigid Insulation, timber Wood ...), others the solid Foreground fill; (Aras 11:30 "give me a override that show those walls as a single solid hatch") the graphic override rule "Bergama - walls as one solid poche" (walls: cut fill Foreground solid, pen 21, no skin separators) in the combination "Bergama - solid walls"; (Aras 16 Nov 11:30 UTC "try to use generic composites like slum houses should have a one slum house composite, planned low rise need a composite that is for itself ... do good educated guesses accordingly what is highly used in turkey"): Archicad composites per MapBase fabric (regular = planned low-rise RC frame + hollow brick + EPS, block = apartment RC frame + AAC + EPS, selfbuilt = gecekondu pumice block, traditional = rubble stone + lime plaster (masonry: no RC frame), large = public RC frame + AAC + EPS), RC floor, clay-tile pitched roof and gravel flat roof composites; rafts, columns and beams in reinforced concrete; every layer thickness ASSUMED (educated guess of common Turkish practice, no source); the survey trees (SEMBOL_TEK_AGAC single trees, SEMBOL_YPDKN_AGAC / SEMBOL_YAP_DOKMEYEN evergreens) built as trunk + crown (heights ASSUMED); Aras 16 Nov 11:18 UTC "those rafts should connect columns and that columns should be connected by beams and etc.", "so the structures would be realistic"): every framed survey house (not the sacred / monument / Kizil Avlu masonry) gets a reinforced-concrete frame: Column-tool columns standing on its raft at every footprint corner, where a FRAME_SP_M grid line meets the footprint and at the grid crossings inside, full house height; Beam-tool beams under every floor slab and the roof along every footprint edge and every grid line inside (sizes and grid ASSUMED); centred in the wall thickness (ASSUMED: the walls lie inside the footprint line); Aras 16 Nov 11:16 UTC "the houses should sit on the ground they need to use solid element operations for cleaner looks and their foundation should be simplified raft foundation", "so the structures would be realistic"): every survey house stands on a raft (mat) foundation: one Slab-tool slab on its footprint, top = ground floor (survey ground at the centroid), bottom RAFT_T_M (ASSUMED) under the lowest survey ground under the footprint, so no side floats; it cuts the ground upwards (SEO, no ground inside the house); the walls start on the raft (were 1 m into the ground), the raft is the ground-floor slab; Aras 16 Nov 11:12 UTC "i dont want any gaps in the topography": ground tiles with no survey point of their own are filled from the survey triangulation; Aras 16 Nov 11:05-11:08 UTC "is it foolproof ?", "i do switch a lot between pc's", "i dont want to run two apps at the same time", "i'll be doing hand edits it needs to be safe from them"): the record of what AcBuild made lives in the pln itself: every element it makes carries Element ID "BGA-<fingerprint>@<3D box in cm>", so any PC, copy or recovery file finds its elements without the local cache; only elements with a BGA- Element ID are ever deleted (elements Aras draws are never touched; v1.34-v1.43 deleted every unrecorded wall, slab, roof ...); an element whose 3D box moved more than EDIT_TOL_M since AcBuild made it is hand-edited: locked, never deleted or replaced, and nothing new of its kind is made on it (FLAG count); the first v1.44 pass stamps the elements this PC's cache records; the survey is read from Rhino once and cached (cached/bergama_survey/survey.json with the ground triangles), so without Rhino AcBuild runs as plain Python with only Archicad open (python bergama_acbuild_v1_44.py); a Rhino model not in metres or a survey extent over 50 km stops the run; v1.43 (Aras 16 Nov 10:57 UTC "every slab should be drawn with slab tool, every column with column tool every roof is with roof tool"): the node buildings' folded roof facets are single-plane Roof-tool roofs (were meshes; a mesh only where Archicad refuses the roof, FLAG); a house roof Archicad refuses as a hipped roof is tried again as a single-plane Roof-tool roof before the slab fallback; bridge piers (Ulucami, Uc Kemer, new bridges) are Wall-tool piers (were stacked slabs), still cutting the ground; v1.42 (coordinator for Aras 16 Nov 09:50 UTC "build the whole site through Tapir at real 1:1", new empty Archicad file): WHOLE_SITE: everything inside the survey contour extent is built (was: the cut rectangles only): the ground as one gap-free surface of SITE_TILE_M tiles (shared edge points, control point every 10 m where no survey height) wherever the survey has heights, every survey building, the whole town ground, kerbs and walls; windows stay on the walls a section sees; ground tiles made in batches; solid element operations found through a tile index; its own cache folder (bergama_archicad_site, origin taken from bergama_archicad) and log; the project is neither saved nor published (Aras saves); v1.41 (Aras 15 Nov 23:50 section window: houses float, ground only a thin line): the ground is modelled again the full BACK_M behind each cut (GROUND_BEHIND_M = BACK_M) so the houses behind stand on their hillside; uncut surfaces filled in their own material colour, shaded (the hills read as a tone, not white blobs); the Bergama building materials get an explicit cut fill (solid fill, pen CUT_FILL_PEN, ASSUMED) as they were made with a cut surface only, so cut ground and cut walls drew no fill; v1.40 (runner 15 Nov 23:31: v1.38 said "model unchanged" and skipped its changes; its PDFs held almost nothing): the script version is part of the model fingerprint (a new version always goes through the element-by-element check, which keeps unchanged elements), and the distant area is off (everything in it is drawn with one fill and one pen); v1.39 (Aras 15 Nov 23:30 "why the outlines of the walls are not there for most"): uncut and distant elements draw with their own pens (the one uniform pen 81 / 102 is off), so every wall and roof edge keeps its own visible contour; v1.38 (Aras 15 Nov 23:13 "it is foreground/background issue ig. like get rid of those areas."): the ground is built only where a cut sees it cut (a strip from SIDE_M in front to GROUND_BEHIND_M behind each cut line) and under the river, in GROUND_TILE_M = 25 m tiles that still share their edge points; the hills behind a cut are no longer modelled, so nothing hides the buildings behind; his own section settings of 20:01 are back (uniform window-background fill, fade distant elements); v1.37 (Aras 15 Nov 23:10 "why these drawings look like this with white blobs over"): the ground behind a cut was filled with the window background (white) and, being a smooth mesh, had no outline, so the hills behind showed as white shapes hiding the houses; now uncut surfaces are filled with their own material colour, shaded, the distant-area option (always white in Archicad) is off, and the ground tiles carry the Sections ground colour; v1.36 (runner 15 Nov 23:05: partway through the v1.34 pass Archicad refused every new element, -2130312311 "Failed to create new ...", and every solid element operation): before each chunk the floor plan (story 0) is made the active window again, and a chunk Archicad refuses whole is tried once more after that; v1.35 (Aras 15 Nov 22:46 "get them as pdf", "dwg looks awful"): the Organizer / setup steps in the log say PDF; v1.34 (Aras 15 Nov 22:33 "archicad redraws take a lot of time can we have something faster ... not redrawing everything every single time"): every model element is kept by the hash of what it is made from; a pass makes only the elements whose data changed, deletes only the ones no longer wanted, makes solid element operations only for new elements and publishes only the sections whose line moved or that see a changed element; v1.33 (Aras 15 Nov 22:10 "move the node 6 to the building that is across the river": N6 now stands on an existing survey building): a survey building whose footprint lies more than COL_HALL_F inside a node building foot is left out (the node building takes its place); v1.32 (runner: the v1.31 publish stalled on its first section, Archicad 13 -> 21 GB in 10 min: one 2 km mesh with every survey point as the target of ~6000 solid element operations): the ground is the same one surface cut into GROUND_TILE_M tiles that share their edge points exactly (no gaps, one block to the eye), only tiles that touch a cut rectangle or the river; survey heights one per GROUND_SPOT_M m cell, control points every GROUND_GRID_M m where none; each solid element operation links an element only to the tile(s) it stands in; kerbs and survey walls no longer cut the ground (thousands of tiny operations)   # v1.31: v1.31 (Aras 15 Nov 21:19-21:20 "as you havent done solid element operations in archicad many of the drawings look weird. and ground has gaps in between", "it all should be one large block", "with many control points on it"): the ground is ONE terrain mesh over the whole survey box (every cut rectangle and the river; was 13 meshes per cut + 3 river meshes with gaps between them), its points every survey contour + spot height (one per 2 m cell) + a control point every GROUND_GRID_M m where the survey has none, a solid block GROUND_BASE_M m under its lowest point (was down to -5 m above sea level); solid element operations on that one ground for everything that stands in it: plinths, terraces, masterplan slabs, retaining walls (subtraction, as before), every building's ground slab (subtraction with upward extrusion: no ground inside a house), the Kızıl Avlu walls, bridge arches and piers, bank walls, kerbs and walls (subtraction), water (cut by the ground), road and park cells (shaped by the ground)   # v1.30: v1.30 (Aras 15 Nov 20:41 "what about roads ?", "and etc."): the existing town ground in the cut rectangles (where the terrain is): the MapBase street region (one region, the town blocks cut out as slab holes) and the parks as slabs in 20 m cells whose top the terrain shapes (SEO intersection), so they lie on the survey ground; survey kerbs, walls and ancient walls as Walls on the ground (heights ASSUMED); what the base map holds but is not built listed in the log   # v1.29: v1.29 (Aras 15 Nov 20:14-20:15 "build the selinos with everything in archicad like river bed, reed bed and everything like not a single beat skipped", "bridges and etc."): river bed mesh over his river outline (survey), water at each section line's own season level interpolated along the river (5 m cells, the ground cuts them by SEO), reed masses on his yosun rings (1.5 m ASSUMED), his stones and rocks of 1 m2 and more as boulders, his PLANTING_v13_1 trees as trunk Column + three crown slabs (heights ASSUMED), bank walls on his istinaat lines, his kopruler bridge outlines (picture-clip shapes too) as decks, the Ulucami and Üç Kemer bridges on their survey footprints with arches and piers (arch count / pier sizes ASSUMED, logged), piers under new bridges longer than 25 m; a layer audit of master.svg in the log; bridges / reeds / boulders no longer cut the terrain or get retaining walls; (runner, v1.18 rerun: 0 sections listed while 15 recorded, so all were remade and the Organizer step was undone) the floor plan is made the current window before the sections are listed, and 0 listed while some are recorded is treated as a listing failure (FLAG, recorded ones kept)   # v1.28: v1.28 (Aras 15 Nov 20:10 "also please solve these kinda collisions", his view: a hipped house inside the Kızıl Avlu walls): survey buildings overlapping the Kızıl Avlu hall by more than 10%% are left out (the hall stays), a footprint more than 50%% inside a bigger one is a duplicate and left out; counts logged; (Aras 20:10 "give both slabs and roofs to every building ... 3 storey ... 3 slabs") a floor slab per storey in every building (was: only the buildings a line cuts), flat roofs as 2 deg single-plane Roof-tool roofs   # v1.27 (Aras 15 Nov 20:07 "use solid element operations where necceseary"): every canopy plinth, node plinth and masterplan slab (terraces included) cuts the terrain mesh of each cut it stands in (Tapir CreateSolidElementLinks, subtraction); (Aras 20:08 "use retaining walls where neccesery") stone retaining walls along slab edges where the ground outside differs from the slab top by more than 0.60 m (ASSUMED)   # v1.26 (Aras 15 Nov 20:06 "dont do these kinda extereme angles keep it minimal like the second image"): fold rise 0.6 m (was 1.8 m), and no facet edge steeper than 8 deg (low corners on falling ground are raised to it, so every clearance still holds)   # v1.25 (Aras 15 Nov 20:05 "draw their roofs with roof tool columns with column tool, beams with beam tool etc. so intersections would look proper"): canopy facets = single-plane Roofs (pivot line through the low corner, slope of the facet plane), louvres = timber Beams (horizontal slats every 0.6 m under each facet); columns (Column tool), arms (Beam tool), plinths/decks/planters (Slab tool), glazed rooms (Wall + Window) as before; a facet Archicad refuses as a roof falls back to a mesh (FLAG)   # v1.24 (Aras 15 Nov 20:01 "use these settings for archicad sections"): his Section Selection Settings on every section (cut elements in their pens, uncut = uniform pen colour fill + line pen 81, fade distant elements on with line pen 102, no boundary contours); publishes once for the new settings   # v1.23 (Aras 15 Nov 20:00 "archicad is missing the ground in sections ... i want real 1:1 drawing in archicad"): the survey terrain mesh is built again, one per cut rectangle (10 m in front of the line to 200 m behind, survey contours + spot heights, solid with skirt), so every Archicad section has a cut ground and the hillside under its houses   # v1.22 (Aras 15 Nov 19:48 UTC "optimize the scripts to be much much faster", item 3 "run the Rhino-only slides alongside the Archicad steps"): run from the chain (__main__), the Rhino part (survey read, TIN) runs as before, then the Archicad part (pure Python + Tapir, no Rhino call) goes on in a background thread so Rhino is free for the next page script; the log reads "RUNNING ..." until it ends (same lines as before); a file cached/_chain/acbuild_foreground.txt keeps the old one-piece run; the Grasshopper button runs in one piece as before; v1.21 (v1.18 run 15 Nov 19:23 UTC: no bridge and no stepped terrace was built: his bridge outlines (kopruler path) and stepped-terrace outlines (begum su merdiven outline) are drawn without fill): those layers are built from their closed outlines (the outermost rings only, MasterplanBase v1.9 keeps the paint-less bridge rings); a bridge as a 0.50 m stone deck whose top is the highest survey ground under its outline (the banks it spans, not the river bed); BUILD_SIG geometry-9; v1.20   # v1.20 (Aras 15 Nov 19:18: the publisher set may be PDF): published PDFs count as the kept output   # v1.19 (Aras 15 Nov 19:09-19:11 UTC "1.2meter depth is fine however think it like 15x30 steps merge into single seating", "circulation wise"): his stepped terraces (begum su merdiven, the light stone picture) built as seating tiers stepping down to the river: each tier 1.20 m deep = four 30 cm treads merged, 0.48 m high = four 12 cm risers (Aras 19:13 "make the height of the steps is 12"; the 12 x 30 stair pitch kept), tiers cut from his own outline across the direction to the nearest point of his river outline (su_outline), lowest tier on the lowest survey ground of the piece, none above the highest; the stair aisles themselves are not placed (no aisle drawn in his masterplan); materials by each layer's own picture colour: teras = wood deck ("decks are wooden"), iskele kenari = grey paving CECFCE; v1.18 (Aras 15 Nov 18:12-18:17 UTC texture legend: "this stands for regular bridges", "historic buildings are in a shade of red", "our buildings are white blues are glasses", "these are decksn", "this is shading", "these are reed beds", "this is stepped terrace that goes into the river"): Archicad surfaces + building materials named "Bergama ..." in his legend colours (median colours sampled from his legend pictures), given to the elements as they are made: bridges (kopruler pieces) stone, stepped terraces (teras, begum su merdiven) light stone, decks (iskele kenari, canopy decks, planters, louvres) timber, reed beds (su bitkii) reed green, canopy facets white, Y columns grey frame, our buildings (node buildings, glazed rooms) white, historic buildings (sacred / monument houses, Kızıl Avlu) red; every glass surface of the project in his glass blue; an element Tapir refuses with a material is made again without it (FLAG); BUILD_SIG geometry-7 (one rebuild); v1.17 (Aras 15 Nov 17:24 UTC "any drawing that has building in it you should use the drawing that comes out of archicad"): the node building FLOOR PLANS from Archicad too: one Archicad story per floor of each node building (Tapir SetStories; story 0 kept, story level lines off in the sections), so each floor plan cuts its own building; a View Map view <N>-P<floor> per story, published with the sections (one-time Organizer step again), two registration squares (1.0 m and 0.5 m) 6 m off opposite corners of the building on every floor; BUILD_SIG geometry-6 (one rebuild); v1.16 (Aras 15 Nov 17:32 UTC "make sure archicad drawing is %100 pinpoint accurate to our masterplan"): his master.svg pieces inside the working area built in Archicad on his own points (slabs per layer, on the survey ground), canopies held within 0.05 m of his kanopi line, and an accuracy check after every build: each piece read back from Archicad and compared with master.svg, any point more than 5 cm off FLAGged, report in mp_accuracy.json; BUILD_SIG geometry-5 (one rebuild); v1.15 (Aras 15 Nov 17:27 UTC "draw these buildings in archicad and insert that drawing into all sections ... archicad is hella lot more detailed"): the context houses get more detail for the section elevations: a door on the ground floor of the longest wall a cut sees, windows on every wall a cut sees at any angle, balconies (slab + rail) on every other window bay of blocks of 3+ floors, a cornice band under every flat roof; a house with no recorded floor count is built as 1 floor (ASSUMED, logged) instead of left out; sizes are drawing rules, not surveyed; BUILD_SIG geometry-4 (one rebuild); v1.14 (Aras 15 Nov 17:24 UTC "any drawing that has building in it you should use the drawing that comes out of archicad"): the six node buildings built in Archicad as the node slides design them (placed by Perspectives, rooms from nodes common BUILD), each with a cut view <N>-BX and an elevation view <N>-BE in the "Bergama sections" folder (published with the sections); v1.13 = v1.13 (Aras 15 Nov 16:31-16:32 UTC "Make canopies top view match with masterplan", "Get structrual idea from the photo i have sent you and invent from there"): every canopy built on his own filled kanopi ring (no hull, no merging, outline within 0.25 m), facets by ear clipping with his fold ends on the outline, low / high vertices alternating round it, Y columns under the low vertices 1.2 m inside (4-10 m apart, arms toward the neighbouring vertices), plinth + deck bays between the columns; rooms and planters only where they fit inside; v1.12 (v1.11 publish run: 10.5 min for 13 DWGs): no vector sun shadows in the section views; a change of the view settings (SEC_SIG) publishes once even when the model is unchanged   # v1.11 (run of v1.10: the Archicad 29 API refused "CutPlane" too): sections listed through Tapir GetElementsByType (CutPlane)   # v1.10 (Aras 15 Nov 15:00 "you need to make archicad runs faster"): the model is rebuilt only when its inputs changed (buildings from MapBase, cut lines, masterplan canopies, Sections levels, BUILD_SIG) or Archicad holds other element counts; with the model and sections unchanged nothing is published either (the last DWGs are kept); model time logged; sections listed as element type CutPlane (v1.9 run: "Section" is not an API type)   # v1.9 (15 Nov: Archicad reopened from a recovery file: new GUIDs, the build doubled, 9 section views twice): the previous model is cleared by element type (windows, walls, slabs, roofs, meshes, columns, beams), not by recorded GUIDs; when the project\'s sections differ from the recorded ones, all sections and the "Bergama sections" View Map folder are made again (FLAG: refresh the publisher set)   # v1.8 (15 Nov: a refreshed publisher set held the whole project as PDF + DWG and Archicad hung an hour; the pln reopened without the build after a restart): the project is saved (Tapir SaveProject) before publishing, and only the set's items of our sections are published (selectedNavigatorItemIds); a set holding other items is not published whole   # v1.7 (Sections thread, run of v1.28.2: houses up the hill float, the survey TIN does not reach that hill): the ground behind each cut in depth bands (10-50, 50-100, 100-200, 200-400 m, 400 m to the farthest building), each the highest survey ground of the band raised to the base of every building standing in it, so every house has ground under it; written to acbuild.json cuts[].bands   # v1.6 (also: the ground-behind profile reaches 1000 m, as houses of other cuts beyond 200 m show in the sections); v1.6 (Aras 15 Nov 09:52-10:29 "draw our canopies much better like designed ones" / "Some closed areas underneath" / canopies in Archicad "yes please"): his master.svg canopies (kanopi layer) built as his reference: folded triangle-facet roof (meshes) with a timber louvre layer under it, Y steel columns (trunk + 2 arms) under the valleys on a 12 m bay, timber deck on a stone plinth bay by bay, a glazed room in every other bay where the floor is >= Q500 + 0.60 m, timber planters in the open bays; heights as Sections v1.28.2 (DfT 2.30 m clear, EA 0.60 m over Q500, ridge +1.8 m ASSUMED)   # v1.5 + Kızıl Avlu: the main hall outline(s) from the MasterplanBase cache (Sections library red_hall_load), roofless walls 19 m (Wikipedia, Red Basilica: "Its walls still survive up to a height of 19 metres"), no windows, no roof; v1.5 (15 Nov run 7: houses beyond the 200 m depth drawn as floating outlines): no marked distant area (only the 200 m behind each cut is drawn); publishing may take 30 min (the set grew)   # v1.4 v1.4 (15 Nov: Sections v1.18 moved the N4 lines): the Archicad origin is kept from the first run; a section whose line moved is deleted and made again on the new line (its view too), with a FLAG to refresh the publisher set   # v1.3 (run 4: houses 200 m behind stood in the sky, the hill under them was not drawn): per cut the ground behind (highest survey ground 10-200 m behind, every 2 m) written to acbuild.json for SectionsAC   # v1.2 (SectionsAC run 3: the DWGs held only the roofs = the one element type without a BG layer, so the BG layers are not shown in the views): every element on the tool default layers; registration blocks at -50 m (found by geometry); no terrain mesh (our ground is drawn instead)   # v1.1 (14 Nov run 1): mesh without layerIndex (Tapir schema), hipped roofs as one-level polyroofs, footprints cleaned (slab failures)
GH_LABEL = "AcBuild"
OUT_FOLDER = "bergama_archicad_site"   # v1.42: own cache (the sections project keeps bergama_archicad)
LOG_NAME = "bergama_acbuild_site_log.txt"
GH_INPUTS = {}
_BG = os.path.join(os.path.expanduser("~"), "Downloads", "Bergama")
BERGAMA_ROOT = os.path.join(_BG, "Project Files") if os.path.isdir(os.path.join(_BG, "Project Files", "scripts")) else _BG   # v1.60
CACHE_DIR = os.path.join(BERGAMA_ROOT, "cached", OUT_FOLDER)
OUT_DIR = CACHE_DIR
DWG_DIR = os.path.join(CACHE_DIR, "dwg")
LOG_DIR = os.path.join(BERGAMA_ROOT, "logs")
LIB_GLOB = os.path.join(BERGAMA_ROOT, "scripts", "bergama_sections_v*.py")

PORTS = range(19723, 19744)        # Archicad's JSON API ports (the first Archicad opened takes 19723)
AC_PORT = os.environ.get("BERGAMA_AC_PORT", "").strip()   # v2.16 (Aras 26 Nov 20:39 UTC "you can run as many archicads as
if AC_PORT.isdigit():                                     # you want in the same computer"): the launcher names the port of
    PORTS = (int(AC_PORT),)                               # THIS run's Archicad; its progress and log files carry the port
    LOG_NAME = LOG_NAME[:-4] + "_" + AC_PORT + ".txt"
SHADOWS = False                    # v1.12: vector sun shadows off in the section views (publish took 10.5 min)
SEC_SIG = "sections-aras-2026-11-15-pdf-strip-ownpens-nodistant"    # v1.12: change with the section view settings (forces one publish)
BUILD_SIG = "acbuild-geometry-tiles-1"   # v1.32: ground tiles; v1.31: one ground + SEO; v1.30: town ground; v1.29: the whole Selinos; v1.28: collisions; v1.27: SEO terrain cuts + retaining walls; v1.26: minimal folds; v1.25: canopies with Roof/Beam tools; v1.21: bridges + stepped terraces from outlines; v1.19: seating tiers; v1.18: materials; v1.17: building stories; v1.16: masterplan pieces; v1.15: house detail;   # v1.14: node buildings; v1.13 = v1.13: canopies on his outlines; v1.10: change when the element-making code changes (forces a rebuild)
CLEAR_TYPES = ["Window", "Door", "Wall", "Slab", "Roof", "Mesh", "Column", "Beam", "Object", "Railing", "Morph", "Stair", "Lamp"]   # v2.16af: + Stair (seating stairs), Lamp (CreateLamps)   # v2.11: + Morph (v2.10 cold run: never listed, so all 2,664 survey-wall Morphs were taken as vanished and made twice more)
OPT_TYPES = ("Morph", "Stair", "Lamp")     # v2.11: a type whose listing may fail without stopping the run   # v1.83: + Railing   # v1.9: what AcBuild makes
PUB_SET = "Bergama_Sections"       # publisher set name (made once by hand: DWG, the "Bergama sections" views)
VIEW_FOLDER = "Bergama sections"
BACK_M = 200.0                     # m behind the cut: the Sections script's BACK_M (v1.7)
VIEW_M = 1000.0                    # v1.6: the ground-behind profile reaches this far (run 9: houses of the other cuts
                                   # seen beyond 200 m floated over a 200 m profile in N1-B)
SIDE_M = 10.0                      # m in front of the line still modelled (the buildings the line cuts)
STOREY = {"sacred": 5.0, "monument": 5.0, "civic": 3.5, "industry": 4.5}   # else STOREY_M
STOREY_M = 3.0
INDUSTRY_TAGS = ("industrial", "warehouse", "factory", "manufacture")
FLAT_FLOORS = 4                    # Sections FLAT_ROOF_FLOORS: from 4 floors a flat roof with a 0.6 m parapet
ROOF_DEG, EAVE_M = 18.3, 0.4       # v1.46: 18.3 deg = 33 %, the Bergama KAIP 6.5.16 cap for the historic core, inside
                                   # Marsilya tile 30-35 % (Ozyigit) (research pack v3 R9; was 30 deg = 58 %, steeper
                                   # than every source); eave 0.40 m still ASSUMED (R9: NOT FOUND)
WIN_W, WIN_H, WIN_SILL, WIN_STEP = 1.2, 1.4, 0.9, 3.0   # Sections drawing rule (not surveyed; R9: NOT FOUND outside the core)
DOOR_W, DOOR_H = 1.0, 2.2          # v1.14: m, ground-floor door (drawing rule; R9: exit door clear width 0.80-1.20 m, fire reg. Md. 33(5)(b))
# v1.46 traditional houses (historic core, Bergama KAIP, research pack v3 R9): window narrow side >= 0.80 m, long side
# <= 1.60 m, ratio 1/1.7-1/2 (6.5.14) -> 0.80 x 1.60 (ratio 1/2, chosen within the limits; height still capped at half
# the storey); door width >= 1.20 m, height <= 2.40 m (6.5.13) -> 1.20 x 2.20
WIN_W_TRAD, WIN_H_TRAD, DOOR_W_TRAD, DOOR_H_TRAD = 0.80, 1.60, 1.20, 2.20
BAL_D, BAL_W, BAL_T, RAIL_H = 1.2, 1.8, 0.18, 1.10  # v1.14: m, balcony depth / width / slab / rail; v1.46: rail 1.10 m
                                   # (Planli Alanlar Md. 38(1) railing >= 1.10 m, research pack v3 R4 / R9); depth,
                                   # width ASSUMED (national limits NOT FOUND; balconies are on blocks, not the core)
BAL_FLOORS = 3                     # v1.14: balconies on blocks from 3 floors
HOUSE_CORNICE = False   # v1.85
CORNICE_M, CORNICE_T = 0.25, 0.3   # v1.14: m, cornice projection / depth under a flat roof (drawing rule)
FRAME_SP_M = 5.0                   # v1.44: m, column grid of the house frames: ASSUMED (typical RC span, no source)
FRAME_COL_M = 0.30                 # v1.44: m, square column side; v1.46: = TBDY 7.3.1.1 minimum side 300 mm (via ideCAD, SECONDARY, research pack v3 R2)
FRAME_BEAM_W, FRAME_BEAM_H = 0.25, 0.54   # v1.46: width = TBDY 7.4.1.1 minimum 250 mm; depth = 3 x the 0.18 m floor
                                   # slab (TBDY 7.4.1.1: >= 300 mm and >= 3 x slab, <= 3.5 x width = 0.875 m; via ideCAD,
                                   # SECONDARY, R2); was 0.40 (below the rule). The 0.18 m slab itself stays ASSUMED
RAFT_T_M = 0.40                    # v1.44: m, raft foundation thickness under the lowest ground: ASSUMED (no source)
WALL_T, PLINTH = 0.3, 1.0          # m wall thickness; m the walls start below the ground at the centroid
GRID_M = 2.0                       # m: spot heights thinned to one per cell for the terrain mesh
REG_Z = -50.0                       # m above sea level: the registration blocks sit here (below every survey height)
SUN = (135.0, 35.0)                # deg azimuth to the cut plane, altitude: the shadow light (a drawing choice)
CHUNK = 150                        # elements per Tapir call (v1.48: was 400; the Desktop has 24 GB RAM, the laptop 96 GB)
MIN_FREE_GB = 3.0                  # v1.48: free RAM below this before a Tapir call = wait, then a clean stop (FLAG); v2.01: FLAG only
WAIT_FREE_S = 120                  # v1.48: s to wait for RAM to come back before stopping
PROGRESS_FILE = os.path.join(BERGAMA_ROOT, "logs", "bergama_acbuild_progress%s.txt"   # v1.60; v2.16: one per port
                             % ((u"_" + AC_PORT) if AC_PORT.isdigit() else u""))


CW_ONCE = True                     # v2.16: ChangeWindow once per create step (False = before every chunk, as up to v2.15)
NET_T = [0.0, 0, None]             # v2.16: s inside Archicad calls, calls, clock when the last call came back
GAPS = []                          # v2.16: (s of the script's own work, clock, the call that followed, the step named last)
NET_C = {}                         # v2.16ab: command -> [calls, s inside them], for the "time split" line
LAST_STEP = [u""]                  # v2.16: the last progress line's text
RUN_T0 = [0.0]


class ArchicadGone(RuntimeError):
    """v1.50: Archicad no longer answers on its port (crashed or closed)"""


def _ac_gone(ex):
    """v1.50: True when the error means nothing listens on Archicad's port any more"""
    s = (u"%s %s" % (type(ex).__name__, ex)).lower()
    return any(k in s for k in (u"connectionrefused", u"connection refused", u"actively refused", u"winerror 10061",
                                u"connectionreset", u"forcibly closed", u"winerror 10054", u"remotedisconnected"))


class LowMemoryStop(RuntimeError):
    """v1.48: raised when free RAM stays under MIN_FREE_GB; a rerun picks up where this one stopped"""


def _free_gb():
    """v1.48: free physical RAM in GB (Windows GlobalMemoryStatusEx; None elsewhere)"""
    try:
        import ctypes

        class _MS(ctypes.Structure):
            _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                        ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                        ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                        ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                        ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
        m = _MS()
        m.dwLength = ctypes.sizeof(_MS)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        return m.ullAvailPhys / 1073741824.0
    except Exception:
        return None


def _total_gb():
    """v1.57: total physical RAM in GB (Windows; None elsewhere)"""
    try:
        import ctypes

        class _MS(ctypes.Structure):
            _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                        ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                        ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                        ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                        ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
        m = _MS()
        m.dwLength = ctypes.sizeof(_MS)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        return m.ullTotalPhys / 1073741824.0
    except Exception:
        return None


BIG_RAM = (_total_gb() or 0) > 64.0               # v1.57: the laptop (96 GB) takes bigger batches; the Desktop (24 GB) not
LABEL_CHUNK = 2000 if BIG_RAM else 500            # v1.57: Element ID values per call (was 500)
LAYER_CHUNK = 2000 if BIG_RAM else 1000           # v1.57: layer changes per call (was 1000)


def _progress(text):
    """v1.48: one line per Tapir chunk, written at once, so a crash still leaves the last step on disk"""
    LAST_STEP[0] = text[:70]
    try:
        with open(PROGRESS_FILE, "a", encoding="utf-8") as f:
            f.write(u"%s  %s\n" % (time.strftime("%H:%M:%S"), text))
    except Exception:
        pass


def _ram_guard(what):
    """v1.48: wait for free RAM, else stop; v2.01 (Aras 23 Nov: the old crashes were an unstable overclock): never
    stops, only notes low free RAM once per step (FLAG in the progress file and the log)"""
    fr = _free_gb()
    if fr is not None and fr < MIN_FREE_GB and what not in _LOW_SEEN:
        _LOW_SEEN.add(what)
        _progress(u"FLAG low RAM %.1f GB free before %s: going on (v2.01, no stop)" % (fr, what))
    return fr


_LOW_SEEN = set()                          # v2.01: steps already noted as low on RAM
_STOPPED = []                              # v1.48: the low-RAM stop message, once it happened
_AC = []                                   # v1.49: the Archicad connection (for the stamp at a stop)
CACHE_CMDS = ("CreateSlabs", "CreateWalls", "CreateMeshes", "CreateColumns", "CreateBeams", "CreateRoofs",
              "CreateWindows", "CreateDoors", "CreateObjects", "CreateMorphs", "CreateStairs", "CreateLamps")   # v2.10: + Morphs; v1.34: model elements kept between passes by the hash of their data
KEEP = {}                          # v1.34: hash -> [guid] of the last pass, still in the model (main fills it)
ITEMS = []                         # v1.34: this pass [hash, guid, bbox Archicad m]
PASS_H = {}                        # v2.00: data hash -> guid made or kept in this pass
ITEM_G = set()                     # v2.00: guids already in ITEMS
NEW_G = set()                      # v1.34: guids made in this pass
STEP_T = {}                        # v1.82: step / Tapir command -> seconds spent (log only)
SRC_OF = {}                        # v1.78: guid -> (command, key, item, what) of this pass (to make a vanished element again)
N_KEPT = [0]
LAYERS = ("BG terrain", "BG buildings", "BG reg")
MESH = True                        # v1.23 (Aras 15 Nov 20:00 "archicad is missing the ground"): the survey terrain is built
                                   # (v1.2-v1.22: off; SectionsAC colours it as ground and draws it under everything)


# ================================================================ Archicad over its JSON port
class AC(object):
    def __init__(self, log):
        import urllib.request
        self.rq, self.log, self.url = urllib.request, log, None
        for p in PORTS:
            try:
                r = self._post("http://127.0.0.1:%d" % p, {"command": "API.IsAlive"}, 2.0)
                if r.get("result", {}).get("isAlive"):
                    self.url = "http://127.0.0.1:%d" % p
                    break
            except Exception:
                continue
        if not self.url:
            raise RuntimeError(u"no Archicad found on ports 19723-19743: open Archicad with a project, then press again")
        _AC[:] = [self]                                   # v1.49

    def _post(self, url, body, timeout=600.0):
        t0_ = time.time()                                 # v2.16: the time split (inside Archicad calls / the script's own
        c_ = body.get("command")                          # work between two calls), log only
        if c_ == "API.ExecuteAddOnCommand":
            c_ = ((body.get("parameters") or {}).get("addOnCommandId") or {}).get("commandName")
        if NET_T[2] is not None and t0_ - NET_T[2] >= 1.0:
            GAPS.append((t0_ - NET_T[2], time.strftime("%H:%M:%S"), u"%s" % c_, LAST_STEP[0]))
        try:
            req = self.rq.Request(url, json.dumps(body).encode("utf-8"), {"Content-Type": "application/json"})
            with self.rq.urlopen(req, timeout=timeout) as f:
                return json.loads(f.read().decode("utf-8"))
        finally:
            t1_ = time.time()
            NET_T[0] += t1_ - t0_
            NET_T[1] += 1
            NET_T[2] = t1_
            n_ = NET_C.setdefault(u"%s" % c_, [0, 0.0])   # v2.16ab: per command
            n_[0] += 1
            n_[1] += t1_ - t0_

    def api(self, cmd, params=None, timeout=600.0):
        b = {"command": cmd}
        if params is not None:
            b["parameters"] = params
        r = self._post(self.url, b, timeout)
        if not r.get("succeeded"):
            raise RuntimeError(u"%s failed: %s" % (cmd, json.dumps(r.get("error"))[:300]))
        return r.get("result") or {}

    def t(self, name, params=None, timeout=600.0):
        t0_ = time.time()                                 # v1.82: time per Tapir command (log only)
        try:
            return self._t(name, params, timeout)
        finally:
            if not name.startswith("Create"):
                k_ = u"Tapir " + name
                STEP_T[k_] = STEP_T.get(k_, 0.0) + time.time() - t0_

    def _t(self, name, params=None, timeout=600.0):
        p = {"addOnCommandId": {"commandNamespace": "TapirCommand", "commandName": name}}
        if params is not None:
            p["addOnCommandParameters"] = params
        r = self.api("API.ExecuteAddOnCommand", p, timeout).get("addOnCommandResponse") or {}
        if isinstance(r, dict) and r.get("error"):
            raise RuntimeError(u"Tapir %s: %s" % (name, json.dumps(r["error"])[:300]))
        return r

    def has(self, name):
        c_ = self.__dict__.setdefault("_has_c", {})       # v2.16ac: asked once per command name (the v2.16ab logs: about
        if name in c_:                                    # 10,900 of these calls per file, 96 to 168 s)
            return c_[name]
        try:
            c_[name] = bool(self.api("API.IsAddOnCommandAvailable", {"addOnCommandId": {
                "commandNamespace": "TapirCommand", "commandName": name}}).get("available"))
            return c_[name]
        except Exception:
            return False

    def create(self, name, key, items, what):
        """v1.82: timed per step (log only); v1.83: the site_alan rule (_in_site) on every element first"""
        t0_ = time.time()
        if name == "CreateWalls" and REF_OUTSIDE:         # v2.13: every wall's reference line on a face
            for d_ in items:
                _ref_outside(d_)
        try:
            keep_ix, items2 = _in_site(name, items, what, self.log)
            self.last_drop = set()
            self._lock_ix = set()                         # v2.16ah: items not made because a locked element stands there
            if SCOPE[0] in ("proposal", "context", "master"):   # v2.10: which file builds it
                k2_ = _in_scope(items2, what)
                self.last_drop = set(keep_ix[i] for i in range(len(keep_ix))) - set(keep_ix[i] for i in k2_)   # v2.11ab
                keep_ix, items2 = [keep_ix[i] for i in k2_], [items2[i] for i in k2_]
            if len(keep_ix) == len(items):
                res_ = self._create_kept(name, key, items2, what)
                self.last_drop |= self._lock_ix           # v2.16ah (Desktop 27 Nov 2026: the glass roof stud that
                return res_                               # "Archicad refused" in every build stood in the model: it
            res_ = self._create_kept(name, key, items2, what) if items2 else []   # was locked, the new one not made, and
            self.last_drop |= set(keep_ix[i] for i in self._lock_ix)             # that was reported as a refusal)
            out_ = [None] * len(items)                    # refused-like None for the ones left out
            for k_, g_ in zip(keep_ix, res_):
                out_[k_] = g_
            return out_
        finally:
            STEP_T[what] = STEP_T.get(what, 0.0) + time.time() - t0_

    def _create_kept(self, name, key, items, what):
        """v1.34: an element whose data is the same as one of the last pass that is still in the model is kept (its
        guid returned, nothing sent to Archicad); only the others are made"""
        if name not in CACHE_CMDS:
            return self._create(name, key, items, what)
        import hashlib
        # v2.16ah (v2.16ag model: 41 slab overlaps on the canopies; the decks were kept from before v2.16, when a
        # composite slab's level was its core top, because _create adds "Basic" / "Top" AFTER the fingerprint was
        # taken and the data sent looked unchanged): what _create adds is part of the fingerprint
        dflt_ = (u"|Basic|Top" if name == "CreateSlabs" else u"|Basic") if name in ("CreateWalls", "CreateSlabs",
                                                                                     "CreateRoofs") else u""
        hs = [hashlib.sha1((name + json.dumps(it, sort_keys=True, default=str) + dflt_).encode("utf-8")).hexdigest()
              for it in items]
        out, todo, n_out = [], [], 0
        prt = part_of(what)                               # v1.45
        n_same, first_, twin_ = 0, {}, []
        n_lock = 0
        for i, h in enumerate(hs):
            if h in PASS_H:                               # v2.00: the same data asked for twice in one pass: one element
                out.append(PASS_H[h])
                n_same += 1
                continue
            if h in first_:                               # v2.00: ... or twice in this call
                out.append(None)
                twin_.append((i, first_[h]))
                n_same += 1
                continue
            first_[h] = i
            g = KEEP[h[:16]].pop() if KEEP.get(h[:16]) else None   # v1.44: the fingerprint in the Element ID
            out.append(g)
            if not g and ((PARTS and prt not in PARTS and not (prt.startswith("water_") and "river" in PARTS)) or (SCOPE[0] == "site" and prt == "buildings" and not SITE_BUILDINGS)):
                # v1.45: this part is not rebuilt in this pass; v1.52: our buildings live in their own file
                n_out += 1                                # v1.54: not built here, so not "kept"
                continue
            if not g:
                bb_ = _bbox(items[i]) if LOCKED_BB else None
                if bb_:                                   # v1.44: a hand-edited element of this kind stands here
                    cx_, cy_ = (bb_[0] + bb_[2]) / 2.0, (bb_[1] + bb_[3]) / 2.0
                    if any(t_ == TYPE_OF.get(name) and b_[0] <= cx_ <= b_[2] and b_[1] <= cy_ <= b_[3]
                           for t_, b_ in LOCKED_BB):
                        N_LOCKSKIP[0] += 1
                        n_lock += 1
                        self._lock_ix.add(i)
                        continue
                todo.append(i)
        kept = len(items) - len(todo) - n_out - n_same - n_lock   # v1.54: only elements found in the model by Element ID
        N_KEPT[0] += kept
        if todo:
            new = self._create(name, key, [items[i] for i in todo], what)
            for i, g in zip(todo, new):
                out[i] = g
                if g:
                    NEW_G.add(g)
        if kept:
            self.log.append(u"%s: %d kept from the last pass (same data, found in the model by Element ID)" % (what, kept))
        if n_out:                                         # v1.54
            self.log.append(u"%s: %d not built in this file (part \"%s\" %s)" % (
                what, n_out, prt, u"lives in Bergama_buildings.pln" if SCOPE[0] == "site" and prt == "buildings"
                else u"not rebuilt in this pass (rebuild switch)"))
        for i, j in twin_:
            out[i] = out[j]
        if n_same:
            self.log.append(u"%s: %d asked for twice with the same data, made once (v2.00)" % (what, n_same))
        for h, g, it in zip(hs, out, items):
            if g and h not in PASS_H:
                PASS_H[h] = g
            if g and g not in ITEM_G:                     # v2.00: one record per element
                ITEM_G.add(g)
                ITEMS.append([h, g, _bbox(it)])
                PART_G[g] = prt                           # v1.45
                SRC_OF[g] = (name, key, it, what)         # v1.78
        return out

    def _create(self, name, key, items, what):
        """items in chunks; [(guid or None)] in input order; errors counted and logged once"""
        out, err, where_ = [], [], []
        lab = next((m for w, m in LABEL_MAT if what.startswith(w)), None)      # v1.18: his legend material
        plain = [dict((k, v) for k, v in it.items() if not str(k).startswith("_")) if isinstance(it, dict) else it
                 for it in items]                         # v2.13: every own "_" key stays here (_mat, _rev, _inside)
        if name in ("CreateWalls", "CreateSlabs", "CreateRoofs"):   # v2.16 (Desktop probe D, 26 Nov 2026: an element sent
            for p_ in plain:                                         # without structureType took the template's default
                if not isinstance(p_, dict):                         # COMPOSITE, 0.30 m, and its own thickness was
                    continue                                         # ignored; a composite slab's level was its core top):
                p_.setdefault("structureType", "Basic")              # so every element says what it is, and a slab's level
                if name == "CreateSlabs":                            # is its TOP unless it asks for something else
                    p_.setdefault("referencePlaneLocation", "Top")
        n_unq = n_ndl = n_hol = 0
        if name == "CreateMeshes":                       # v2.16ab / v2.16ad: outlines Archicad takes (see _mesh_clean)
            for p_ in plain:
                if isinstance(p_, dict):
                    u_, d_, h_ = _mesh_clean(p_)
                    n_unq, n_ndl, n_hol = n_unq + u_, n_ndl + d_, n_hol + h_
        if n_unq:
            self.log.append(u"%s (v2.16ab): %d outline(s) had two points on one spot (the reason Archicad refuses a "
                            u"mesh): the doubled point left out or moved 1 mm before it was sent" % (what, n_unq))
        if n_ndl or n_hol:
            self.log.append(u"%s (v2.16ad): %d needle point(s) left out of outlines that fold back on themselves, %d "
                            u"hole(s) touching their outline cut back %.0f mm (both refused by Archicad as they were)" % (
                                what, n_ndl, n_hol, 1000.0 * HOLE_OFF_M))
        n_cln = 0
        if name in ("CreateSlabs", "CreateRoofs"):       # v2.16ab: an outline that crosses itself or has two points on
            for p_ in plain:                             # one spot is cleaned BEFORE it is sent (78 of his boulders and
                pc_ = p_.get("polygonCoordinates") if isinstance(p_, dict) else None   # 7 of his slabs were refused in
                if not pc_ or len(pc_) < 3 or "z" in pc_[0] or p_.get("holes"):        # every build: "Failed to create
                    continue                                                           # new Slab"; their outlines in
                if _ring_bad(pc_):                                                     # his drawing cross themselves)
                    c_ = _clean_ring_dicts(pc_)
                    if c_:
                        p_["polygonCoordinates"] = c_
                        n_cln += 1
        if name in MAT_CMDS and MAT_ID:
            items = [dict(p_, buildingMaterialId=MAT_ID[m_]) if (m_ in MAT_ID and "buildingMaterialId" not in p_) else p_
                     for p_, m_ in zip(plain, [(it.get("_mat") or lab) if isinstance(it, dict) else None for it in items])]
        else:
            items = plain
        n_matfail = 0
        for i in range(0, len(items), CHUNK):
            part = items[i:i + CHUNK]
            fr_ = _ram_guard(what)                   # v1.48
            _progress(u"%s: %s %d-%d of %d (free RAM %s GB)" % (what, name, i + 1, i + len(part), len(items),
                                                                 u"?" if fr_ is None else u"%.1f" % fr_))
            for k_try in (0, 1):                     # v1.36: new elements go into the floor plan's database
                try:                                 # v2.16: the switch once per step (and before a second try), not
                    if i == 0 or k_try or not CW_ONCE:   # before every chunk: 52 s of the 937 s context build
                        self.t("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 0})
                except Exception:
                    pass
                try:
                    r = self.t(name, {key: part})
                    lst = r.get("elements") or r.get("elementIds") or []
                except Exception as ex:
                    if _ac_gone(ex):                  # v1.50: Archicad closed / crashed: stop now, no futile retries
                        _progress(u"FLAG Archicad stopped answering during %s (%s)" % (what, ex))
                        raise ArchicadGone(u"Archicad stopped answering during %s, %s %d-%d of %d (%s). It has "
                                           u"most likely crashed: restart it with a new empty project and run "
                                           u"again" % (what, name, i + 1, i + len(part), len(items), ex))
                    lst = [{"error": {"message": u"%s" % ex}}] * len(part)
                if any(isinstance(e, dict) and (e.get("elementId") or {}).get("guid") for e in lst) or k_try:
                    break
                time.sleep(2.0)                      # v1.36: all refused: once more after the switch
            bad = [j for j, e in enumerate(lst) if not (isinstance(e, dict) and (e.get("elementId") or {}).get("guid"))]
            cb_ = [j for j in bad if isinstance(part[j], dict) and "compositeId" in part[j]]
            if cb_:                                   # v1.44: a composite refused: the same element, basic
                try:
                    r3 = self.t(name, {key: [dict(((k_, v_) for k_, v_ in part[j].items() if k_ != "compositeId"),
                                                  structureType="Basic") for j in cb_]})
                    for j, e in zip(cb_, r3.get("elements") or r3.get("elementIds") or []):
                        lst[j] = e
                    self.log.append(u"FLAG %s: %d refused with their composite, made basic" % (what, len(cb_)))
                except Exception:
                    pass
                bad = [j for j, e in enumerate(lst) if not (isinstance(e, dict) and (e.get("elementId") or {}).get("guid"))]
            if bad and any("buildingMaterialId" in part[j] for j in bad):            # v1.18: again without it
                try:
                    r2 = self.t(name, {key: [plain[i + j] for j in bad]})
                    l2 = r2.get("elements") or r2.get("elementIds") or []
                    for j, e in zip(bad, l2):
                        lst[j] = e
                        n_matfail += int(bool(isinstance(e, dict) and (e.get("elementId") or {}).get("guid")))   # v2.16ab:
                except Exception:                                                # only those it really made (the line
                    pass                                                         # also counted the ones still refused)
            bad = [j for j, e in enumerate(lst) if not (isinstance(e, dict) and (e.get("elementId") or {}).get("guid"))]
            if bad and name == "CreateBeams" and len(bad) <= 5:   # v2.16af (Desktop 27 Nov 2026: the one glass roof
                n1_ = 0                                          # mullion refused in every build is accepted when it
                for j in bad:                                    # is sent alone, 7 ways): a refused beam once more, alone
                    try:
                        r4 = self.t(name, {key: [part[j]]})
                        e = (r4.get("elements") or r4.get("elementIds") or [None])[0]
                    except Exception:
                        e = None
                    if isinstance(e, dict) and (e.get("elementId") or {}).get("guid"):
                        lst[j] = e
                        n1_ += 1
                self.log.append(u"%s (v2.16af): %d refused beam(s) sent again one by one: %d made" % (what, len(bad), n1_))
            for j, e in enumerate(lst):
                g = (e.get("elementId") or {}).get("guid") if isinstance(e, dict) else None
                out.append(g)
                if not g:
                    err.append(json.dumps(e)[:200])
                    if len(where_) < 5 and j < len(part):  # v2.13ab: where the refused ones stand (model x,y)
                        bb_ = _bbox(part[j])
                        if bb_:
                            where_.append(u"%.1f,%.1f (%.1f x %.1f m)" % ((bb_[0] + bb_[2]) / 2.0, (bb_[1] + bb_[3]) / 2.0,
                                                                         bb_[2] - bb_[0], bb_[3] - bb_[1]))
        self.log.append(u"%s: %d made%s" % (what, sum(1 for g in out if g), u"" if not err else
                                                u"; FLAG %d failed, first: %s%s" % (len(err), err[0], (
                                                    u"; at " + u"; ".join(where_)) if where_ else u"")))
        if n_matfail:
            self.log.append(u"FLAG %s: %d refused with the legend material, made again without it" % (what, n_matfail))
        if n_cln:
            self.log.append(u"%s (v2.16ab): %d outline(s) that crossed themselves or had doubled points cleaned before "
                            u"they were sent" % (what, n_cln))
        return out


def _bbox(o):
    """v1.34: the plan box of every x, y in an element's data (Archicad m), or None"""
    xs, ys = [], []

    def w(v):
        if isinstance(v, dict):
            if isinstance(v.get("x"), (int, float)) and isinstance(v.get("y"), (int, float)):
                xs.append(v["x"])
                ys.append(v["y"])
            for u_ in v.values():
                w(u_)
        elif isinstance(v, list):
            for u_ in v:
                w(u_)
    w(o)
    return [round(min(xs), 1), round(min(ys), 1), round(max(xs), 1), round(max(ys), 1)] if xs else None


# ================================================================ v1.18: his texture legend as Archicad materials
# (Aras 15 Nov 18:12-18:17 UTC); colours = median colour of each legend picture he sent (or of its named part), hex
MAT = {"bridge_stone": ("Bergama bridge stone", "928D8B", "Matte", 0),       # 18:12 bridges (stone paving)
       "terrace_stone": ("Bergama stepped terrace stone", "E5DFD7", "Matte", 0),   # 18:15 stepped terrace
       "timber": ("Bergama timber deck", "BAA89A", "Matte", 0),             # 18:13 decks
       "rc": ("Bergama reinforced concrete", "A7A6A1", "Matte", 0),          # v1.44: composites (colours ASSUMED)
       "brick": ("Bergama hollow clay brick", "B0674F", "Matte", 0),
       "aac": ("Bergama aerated concrete block", "D9D6CE", "Matte", 0),
       "bims": ("Bergama pumice block", "9E9B94", "Matte", 0),
       "plaster": ("Bergama cement plaster", "ECE7DE", "Matte", 0),
       "lime": ("Bergama lime plaster", "E6DECF", "Matte", 0),
       "rubble": ("Bergama rubble stone", "8E8577", "Matte", 0),
       "eps": ("Bergama EPS insulation", "F1F1EC", "Matte", 0),
       "xps": ("Bergama XPS insulation", "A9C6D3", "Matte", 0),
       "rooftile": ("Bergama clay roof tile", "A0523A", "Matte", 0),
       "gravel": ("Bergama roof gravel", "B3ADA3", "Matte", 0),
       "screed": ("Bergama screed and floor finish", "C9C5BC", "Matte", 0),
       "rooftimber": ("Bergama roof timber", "9C7A55", "Matte", 0),
       "riverbed": ("Bergama river bed gravel", "9A9384", "Matte", 0),      # v1.44: colour ASSUMED
       "pavement": ("Bergama pavement (concrete pavers)", "B9B4AA", "Matte", 0),   # v1.44: colour ASSUMED
       "stair": ("Bergama stair (concrete, stone treads)", "A9A7A2", "Matte", 0),  # v1.44: colour ASSUMED
       "foliage": ("Bergama foliage", "5E7046", "Matte", 0),               # v1.44: tree crowns
       "bark": ("Bergama bark", "5B4A3A", "Matte", 0),                      # v1.44: tree trunks
       "water": ("Bergama water", "5C7A86", "Glass", 30),                   # v1.44: river water (palette 5C7A86)
       "reed": ("Bergama reed bed", "707D56", "Matte", 0),                  # 18:14 reed beds (the green blades)
       "shade_white": ("Bergama shading facet white", "F4F4F4", "Matte", 0),   # 18:14 shading facets
       "frame_grey": ("Bergama shading frame grey", "818282", "Matte", 0),     # 18:14 shading frame lines
       "our_white": ("Bergama our building white", "F7F7F7", "Matte", 0),     # 18:13 our buildings
       "roof_glass": ("Bergama roof glass", "BAD5E2", "Glass", 60),          # v2.16: his biggest glass area's blue (desings layer), 60 % clear as GLASS
       "heritage_red": ("Bergama historic red", "B56D61", "Matte", 0),       # 18:13 historic buildings (red roof)
       "quay_grey": ("Bergama quay paving grey", "CECFCE", "Matte", 0),
       "road": ("Bergama road surface", "8C8B87", "Matte", 0),             # v1.30: design colour (not in his legend)
       "bike": ("Bergama cycle path", "B56D61", "Matte", 0),             # v2.11ab: his bisiklet layer's own fill (masterplan_Latest.svg)
       "path": ("Bergama park path", "E6EFDA", "Matte", 0),              # v2.11ab: his yesil_alanlar/path fill (masterplan_Latest.svg)
       "park": ("Bergama park green", "A3B48C", "Matte", 0),             # v1.30: design colour (not in his legend)
       "court": ("Bergama sport court", "8DA396", "Matte", 0),            # v2.16af: sport court surface (colour ASSUMED)
       "ground": ("Bergama ground", "E4E0CF", "Matte", 0)}               # v1.37: the Sections ground fill (E4E0CF)               # v1.30: design colour (not in his legend)     # v1.19: iskele kenari's own picture        # 18:13 historic buildings (red roof)
CUT_FILL = {"bridge_stone": "Cut Stone", "terrace_stone": "Cut Stone", "timber": "Wood", "rc": "Structural Concrete",
            "brick": "Common Brick", "aac": "Lightweight Concrete", "bims": "Concrete Block", "plaster": "Plaster",
            "lime": "Plaster", "rubble": "Rubble", "eps": "Rigid Insulation", "xps": "Rigid Insulation",
            "rooftile": "Roof Tile", "gravel": "Gravel", "screed": "Lightweight Concrete", "rooftimber": "Wood",
            "reed": "Grass", "court": "Gravel", "heritage_red": "Rubble", "quay_grey": "Cut Stone", "road": "Gravel", "park": "Grass", "bike": "Gravel", "path": "Gravel",
            "ground": "Earth", "riverbed": "Gravel", "pavement": "Concrete Block", "stair": "Structural Concrete"}   # v1.44: material -> Archicad fill of its cut (the rest: solid Foreground)
REAL_SURF = {"plaster": "Stucco - White Rough", "lime": "Stucco - Beige Rough", "brick": "Brick - Red",
             "aac": "Concrete - 02", "bims": "Concrete - 04", "rc": "Concrete - 10", "rubble": "Stonework - 02",
             "rooftile": "Roof Tiles - Spanish 01", "gravel": "Concrete - 04", "screed": "Concrete - 02",
             "park": "Grass - Green", "ground": "Grass - Brown",
             "riverbed": "Stonework - 13", "foliage": "Foliage - Leaves Tree Small", "bark": "Bark - Deciduous",
             "water": "Water - Wavy", "pavement": "Stonework - 12", "stair": "Stone - Granite Gray", "eps": "Insulation - Solid Brown", "xps": "Insulation - Solid Brown",
             "rooftimber": "Wood - Pine Grained Horizontal"}   # v1.44: textured project surfaces (else the colour)
MAT_PRIO = {"rc": 900, "rubble": 850, "heritage_red": 850, "bridge_stone": 850, "brick": 600, "aac": 600, "bims": 600,
            "stair": 700, "terrace_stone": 700, "our_white": 700, "frame_grey": 900, "shade_white": 700, "timber": 500,
            "rooftimber": 500, "screed": 400, "pavement": 400, "quay_grey": 400, "road": 350, "court": 360, "bike": 360, "path": 360, "rooftile": 300,
            "gravel": 300, "eps": 200, "xps": 200, "plaster": 100, "lime": 100, "riverbed": 80, "park": 60, "ground": 50,
            "reed": 40, "foliage": 30, "bark": 500, "water": 10}   # v1.44: Archicad connection priority (0-999)
SOLID_FILL = "Foreground"         # v1.44: Archicad's solid fill (Solid Fills folder)
GLASS = ("989BAD", 60)                         # 18:13 "blues are glasses": his glass blue, 60 % transparent (ours)
MAT_CMDS = ("CreateSlabs", "CreateWalls", "CreateMeshes", "CreateColumns", "CreateBeams", "CreateRoofs", "CreateMorphs")
LABEL_MAT = (("canopy stone plinths", "terrace_stone"), ("canopy timber decks", "timber"), ("canopy planters", "timber"),
             ("canopy louvre layer", "timber"), ("canopy facet test", "shade_white"), ("canopy roof facets", "shade_white"),
             ("canopy Y column", "frame_grey"), ("canopy glazed rooms", "our_white"),
             ("canopy steel frame", "frame_grey"), ("canopy column base plates", "frame_grey"),   # v2.16
             ("canopy column piers", "rc"), ("canopy glazed room roofs", "our_white"), ("canopy timber louvres", "timber"),
             ("node buildings: stone plinths", "terrace_stone"),
             ("node buildings: column base plates", "frame_grey"), ("node buildings: steel", "frame_grey"),   # v2.16
             ("node buildings: glass roof mullions", "frame_grey"), ("node buildings", "our_white"),
             ("node roof facet test", "our_white"), ("node N4 platform columns", "our_white"))
PIECE_MAT = (("kopruler", "bridge_stone"), ("begum_su_merdiven", "terrace_stone"), ("teras", "timber"),
             ("iskele_kenari", "quay_grey"), ("su_bitkii", "reed"))   # v1.19: by the median colour of each layer's
# own picture in master.svg: teras BDAA9B = his wood (Aras 19:11 "decks are wooden"), begum su merdiven E8E2DA = the
# stepped-terrace stone, iskele kenari CECFCE = grey paving (not in his legend: his own picture colour), kopruler 898582    # his layer (any part of the key) -> material
TIER_D, TIER_H = 1.20, 0.48                    # v1.19: Aras 19:09 UTC 1.2 m deep; 19:13 "make the height of the steps is 12": 4 steps of 12 x 30 cm merged
TIER_KEYS = ("begum_su_merdiven",)            # v1.19: his stepped terraces into the river (light stone picture)
OUTLINE_LAYERS = ("kopruler", "begum_su_merdiven")   # v1.21: drawn as unfilled outlines in his file
TIER_N = [0, 0]                                # v1.19: tiers made, pieces stepped
RIVER_PTS = []                                 # v1.19: points of his river outline (su_outline), survey m
HERITAGE_FABS = ("sacred", "monument", u"Kızıl Avlu")
MAT_ID = {}                                    # material key -> building material guid (filled by setup_materials)
PIECE_KEY = {}                                 # id(piece outline) -> material key (site_pieces)


def _pid(ac):
    """v1.44: guid of the built-in Element ID property"""
    r = ac.api("API.GetPropertyIds", {"properties": [{"type": "BuiltIn", "nonLocalizedName": "General_ElementID"}]})
    return r["properties"][0]["propertyId"]["guid"]


def read_ids(ac, gs, pid):
    """v1.44: guid -> Element ID text"""
    out = {}
    for i in range(0, len(gs), 2000):
        part = gs[i:i + 2000]
        r = ac.api("API.GetPropertyValuesOfElements", {"elements": [{"elementId": {"guid": g}} for g in part],
                                                       "properties": [{"propertyId": {"guid": pid}}]}, 900.0)
        for g, e in zip(part, r.get("propertyValuesForElements") or []):
            try:
                out[g] = u"%s" % e["propertyValues"][0]["propertyValue"]["value"]
            except Exception:
                pass
    return out


def read_bb(ac, gs):
    """v1.44: guid -> 3D box (x0, y0, z0, x1, y1, z1), Archicad m"""
    out = {}
    for i in range(0, len(gs), 2000):
        part = gs[i:i + 2000]
        r = ac.api("API.Get3DBoundingBoxes", {"elements": [{"elementId": {"guid": g}} for g in part]}, 900.0)
        for g, e in zip(part, r.get("boundingBoxes3D") or []):
            b = (e or {}).get("boundingBox3D") if isinstance(e, dict) else None
            if b:
                out[g] = (b["xMin"], b["yMin"], b["zMin"], b["xMax"], b["yMax"], b["zMax"])
    return out


CHK_TOL = 0.03                                    # v2.16: m, built = designed tolerance of a new element's bottom / top
CHK_SUM = []                                      # v2.16: (label, checked, off) per element family, for the summary


def _chk(ac, log, what, items, guids, tol=CHK_TOL):
    """v2.16 (Aras 26 Nov 20:23 UTC "You'll check every entity that comes out of the script for realism and
    correctness"): built = designed. Every new element that carries its designed bottom / top (_zz, Archicad m) is
    read back (3D box) and compared; one log line per family, a FLAG line when any is off by more than tol"""
    pr = [(g, it["_zz"]) for it, g in zip(items, guids or []) if g and isinstance(it, dict) and it.get("_zz")]
    if not pr:
        return
    try:
        bb = read_bb(ac, [g for g, _z in pr])
    except Exception as ex:
        log.append(u"FLAG built = designed, %s: boxes not read (%s)" % (what, ex))
        return
    n, off, worst = 0, 0, None
    for g, zz in pr:
        b = bb.get(g)
        if not b:
            continue
        n += 1
        dl, dh = b[2] - zz[0], b[5] - zz[1]
        d = max(abs(dl), abs(dh))
        off += d > tol
        if worst is None or d > worst[0]:
            worst = (d, dl, dh, (b[0] + b[3]) / 2.0, (b[1] + b[4]) / 2.0)
    if not n:
        return
    CHK_SUM.append((what, n, off))
    log.append(u"%sbuilt = designed, %s: %d of %d within %.0f mm of the designed bottom and top (worst: bottom %+.3f m, "
               u"top %+.3f m at %.1f,%.1f)" % (u"FLAG " if off else u"", what, n - off, n, tol * 1000.0, worst[1],
                                               worst[2], worst[3], worst[4]))


def _refused(ac, items, guids):
    """v2.16: the items Archicad itself refused: no guid AND not left to the other file of the split (the Desktop
    probe of 26 Nov: "FLAG 368 node roof facet(s) refused" had counted the 368 facets built in the other files)"""
    drop = getattr(ac, "last_drop", None) or set()
    return [it for i, (it, g) in enumerate(zip(items, guids or [])) if not g and i not in drop]


def _beam(xy, z0, a, b, za, zb, w, h, **kw):
    """v2.16: a Beam whose TOP runs from za over plan point a to zb over b (survey m). Desktop probe D, 26 Nov 2026:
    zCoordinate = the top at the start (anchor TopCenter), a positive slantAngle lifts the end, the plan length
    stays, the ends are plumb and the height is measured square to the axis (bottom = top - height / cos)"""
    ln = math.hypot(b[0] - a[0], b[1] - a[1])
    sl = math.atan2(zb - za, ln) if ln > 1e-9 else 0.0
    d = dict(begCoordinate=xy(a), endCoordinate=xy(b), zCoordinate=round(za - z0, 3), width=w, height=h,
             _zz=(round(min(za, zb) - h / max(math.cos(sl), 0.2) - z0, 3), round(max(za, zb) - z0, 3)), **kw)
    if abs(sl) > 1e-4:
        d["slantAngle"] = round(sl, 5)
    return d


def _roof(xy, z0, P3, Zs, fr, th, **kw):
    """v2.16: one single-plane Roof facet from its plan corners, their UNDERSIDE heights Zs (survey m) and its
    _facet_roof data. Desktop probe D, 26 Nov 2026: level = the underside at the pivot line, the plane rises on the
    pivot's left, the thickness is measured square to the plane"""
    return dict(level=round(fr[2] - z0, 3), thickness=th, structureType="Basic", polygonCoordinates=[xy(q) for q in P3],
                pivotLine=dict(begCoordinate=xy(fr[0]), endCoordinate=xy(fr[1])), angle=round(fr[3], 5),
                _zz=(round(min(Zs) - z0, 3), round(max(Zs) + th / math.cos(fr[3]) - z0, 3)), **kw)


def parse_id(t):
    """v1.44: "BGA-<fingerprint 16>@<box in cm>" -> (fingerprint, box or None), else None"""
    if not t or not t.startswith(ID_PREFIX):
        return None
    h, _, b = t[len(ID_PREFIX):].partition("@")
    try:
        bb = tuple(int(x) / 100.0 for x in b.split(","))
    except Exception:
        bb = None
    prt = None
    if "-" in h:                                          # v1.45: "BGA-<part>-<fingerprint>@<box>"
        prt, h = h.rsplit("-", 1)
    return h[:16], (bb if bb and len(bb) == 6 else None), prt


def stamp(ac, pid, pairs):
    """v1.44: write "BGA-<fingerprint>@<its 3D box now>" into each element's Element ID; returns how many"""
    _progress(u"Element IDs: reading %d 3D boxes" % len(pairs))   # v1.57
    bbs = read_bb(ac, [g for g, h in pairs])
    vals = [{"elementId": {"guid": g}, "propertyId": {"guid": pid},
             "propertyValue": {"value": ID_PREFIX + (PART_G[g] + u"-" if PART_G.get(g) else u"") + h[:16] + (u"@" + u",".join(str(int(round(v * 100))) for v in bbs[g])
                                                              if g in bbs else u"")}} for g, h in pairs]
    n = 0
    for i in range(0, len(vals), LABEL_CHUNK):
        part, ok = vals[i:i + LABEL_CHUNK], 0
        _progress(u"Element IDs %d-%d of %d" % (i + 1, i + len(part), len(vals)))   # v1.57
        try:                                              # v1.55: Tapir first (it takes {"value": text})
            r = ac.t("SetPropertyValuesOfElements", {"elementPropertyValues": part}, 900.0)
            res = r.get("executionResults") or []
            ok = sum(1 for e in res if isinstance(e, dict) and e.get("success"))
            if not ok and not STAMP_ERR[0]:
                STAMP_ERR[0] = u"Tapir: %s" % json.dumps(res[:1] or r)[:300]
            if 0 < ok < len(part) and len(res) == len(part):   # v2.07: only some failed: those again via the API
                bad = [(v_, e) for v_, e in zip(part, res) if not (isinstance(e, dict) and e.get("success"))]
                if not STAMP_ERR[0]:
                    STAMP_ERR[0] = u"Tapir (some): %s" % json.dumps(bad[0][1])[:300]
                try:
                    r2 = ac.api("API.SetPropertyValuesOfElements", {"elementPropertyValues": [
                        dict(v_, propertyValue=dict(type="string", status="normal", value=v_["propertyValue"]["value"]))
                        for v_, e in bad]}, 900.0)
                    res2 = r2.get("executionResults") or []
                    ok += sum(1 for e in res2 if isinstance(e, dict) and e.get("success"))
                    bad2 = [e for e in res2 if not (isinstance(e, dict) and e.get("success"))]
                    if bad2 and u"API" not in STAMP_ERR[0]:
                        STAMP_ERR[0] += u" | API: %s" % json.dumps(bad2[0])[:300]
                except Exception as ex:
                    if u"API" not in STAMP_ERR[0]:
                        STAMP_ERR[0] += u" | API: %s" % ex
        except Exception as ex:
            STAMP_ERR[0] = STAMP_ERR[0] or u"Tapir: %s" % ex
        if not ok:                                        # v1.55: the Archicad API wants a typed string value
            try:
                pt_ = [dict(v_, propertyValue=dict(type="string", status="normal", value=v_["propertyValue"]["value"]))
                       for v_ in part]
                r = ac.api("API.SetPropertyValuesOfElements", {"elementPropertyValues": pt_}, 900.0)
                res = r.get("executionResults") or []
                ok = sum(1 for e in res if isinstance(e, dict) and e.get("success"))
                if not ok and u"API" not in STAMP_ERR[0]:
                    STAMP_ERR[0] += u" | API: %s" % json.dumps(res[:1] or r)[:300]
            except Exception as ex:
                if u"API" not in STAMP_ERR[0]:
                    STAMP_ERR[0] += u" | API: %s" % ex
        n += ok
    return n


STAMP_ERR = [u""]                                 # v1.54: first reason a stamp failed (logged as a FLAG)


def stamp_log(log, n, total, what):
    """v1.54: the stamp count, plus a FLAG with the reason when some failed"""
    log.append(u"Element IDs: %d of %d %s" % (n, total, what))
    if n < total:
        log.append(u"FLAG Element IDs: %d not stamped (%s): the next run cannot recognise them and makes them "
                   u"again" % (total - n, STAMP_ERR[0] or u"no reason given"))


SYM_LAYERS = ("SEMBOL_ZEYTINLIK", "SEMBOL_CAD_SOKAK_LAM", "SEMBOL_CESME", "HIDRO_CESME", "SEMBOL_DURAK",
              "SEMBOL_HEYKEL", "SEMBOL_ABIDE", "SEMBOL_BAYRAK_DIREGI", "SEMBOL_MINARE", "HIDRO_HAVUZ")
SYM_POLY = ("HIDRO_HAVUZ",)                         # v1.45: read as outlines
SYM_READ = [None]


def _read_extra(log):
    """v1.44: from the open Rhino survey: floor-count labels [value, x, y] (YAZI_KAT_ADEDI texts) and stair step edges
    [x0, y0, z0, x1, y1, z1] (BINA_MERDIVEN lines)"""
    import Rhino
    d = Rhino.RhinoDoc.ActiveDoc
    lab, st = [], []
    for nm, out in (("YAZI_KAT_ADEDI", lab), ("BINA_MERDIVEN", st)):
        li = d.Layers.FindByFullPath(nm, -1)
        if li < 0:
            log.append(u"FLAG survey layer %s not found" % nm)
            continue
        for o in d.Objects.FindByLayer(d.Layers[li]):
            g = o.Geometry
            if nm == "YAZI_KAT_ADEDI" and isinstance(g, Rhino.Geometry.TextEntity):
                t = (g.PlainText or u"").strip()
                if t.isdigit():
                    c = g.GetBoundingBox(True).Center
                    out.append([int(t), round(c.X, 3), round(c.Y, 3)])
            elif nm == "BINA_MERDIVEN" and isinstance(g, Rhino.Geometry.Curve):
                a, b = g.PointAtStart, g.PointAtEnd
                out.append([round(a.X, 3), round(a.Y, 3), round(a.Z, 3), round(b.X, 3), round(b.Y, 3), round(b.Z, 3)])
    log.append(u"survey extras: %d floor-count labels, %d stair step edges" % (len(lab), len(st)))
    sym = {}                                              # v1.45: symbol positions [x, y, angle] per layer
    for nm in SYM_LAYERS:
        li = d.Layers.FindByFullPath(nm, -1)
        if li < 0:
            continue
        out = sym.setdefault(nm, [])
        for o in d.Objects.FindByLayer(d.Layers[li]):
            g = o.Geometry
            if isinstance(g, Rhino.Geometry.InstanceReferenceGeometry):
                p = g.Xform * Rhino.Geometry.Point3d(0.0, 0.0, 0.0)
                out.append([round(p.X, 3), round(p.Y, 3), round(math.atan2(g.Xform.M10, g.Xform.M00), 4)])
            elif isinstance(g, Rhino.Geometry.Point):
                out.append([round(g.Location.X, 3), round(g.Location.Y, 3), 0.0])
            elif isinstance(g, Rhino.Geometry.Curve) and nm in SYM_POLY:
                pl = [g.PointAt(g.Domain.T0 + (g.Domain.T1 - g.Domain.T0) * k / 24.0) for k in range(25)]
                out.append([[round(q.X, 3), round(q.Y, 3)] for q in pl])
            elif isinstance(g, Rhino.Geometry.Curve):
                c = g.GetBoundingBox(True).Center
                out.append([round(c.X, 3), round(c.Y, 3), 0.0])
    log.append(u"survey symbols: %s" % u", ".join(u"%s %d" % (k, len(v)) for k, v in sorted(sym.items())))
    SYM_READ[0] = sym
    return lab, st


def _in_rhino():
    """v1.44: True inside Rhino with a document open"""
    try:
        import Rhino
        return Rhino.RhinoDoc.ActiveDoc is not None
    except Exception:
        return False


def _tin_from(L_, pts, tri):
    """v1.44: the library's Tin from cached triangles (no Grasshopper needed)"""
    T = L_["Tin"].__new__(L_["Tin"])
    T.p, T.t, T.cell = pts, [tuple(t) for t in tri], {}
    for t in T.t:
        xs = [pts[i][0] for i in t]
        ys = [pts[i][1] for i in t]
        for i in range(int(min(xs) // 5), int(max(xs) // 5) + 1):
            for j in range(int(min(ys) // 5), int(max(ys) // 5) + 1):
                T.cell.setdefault((i, j), []).append(t)
    return T


def _clip_convex(P, C):
    """v1.45: polygon P clipped to the convex polygon C (Sutherland-Hodgman)"""
    if not P or len(C) < 3:
        return list(P)
    sg = 1.0 if area(C) > 0 else -1.0
    out = list(P)
    for a, b in zip(C, C[1:] + C[:1]):
        inp, out = out, []
        if not inp:
            break
        side = lambda p: sg * ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) >= -1e-9
        for p, q in zip(inp, inp[1:] + inp[:1]):
            sp_, sq_ = side(p), side(q)
            if sp_:
                out.append(p)
            if sp_ != sq_:
                dx, dy = q[0] - p[0], q[1] - p[1]
                den = (b[0] - a[0]) * dy - (b[1] - a[1]) * dx
                if abs(den) > 1e-12:
                    t = ((b[0] - a[0]) * (a[1] - p[1]) - (b[1] - a[1]) * (a[0] - p[0])) / den
                    out.append((p[0] + dx * t, p[1] + dy * t))
    return out


def _rgb(h):
    return {"red": int(h[0:2], 16) / 255.0, "green": int(h[2:4], 16) / 255.0, "blue": int(h[4:6], 16) / 255.0}


# v1.44 (Aras 11:30 "generic composites ... educated guesses accordingly what is highly used in turkey"): skins from the
# outside / top in, thickness m: ALL ASSUMED (common Turkish practice, not surveyed, no source)
COMP = {
    "wall_regular": (u"Bergama wall - planned low-rise (RC frame, hollow brick, EPS)", "Wall",
                     [("Finish", "plaster", 0.03), ("Other", "eps", 0.05), ("Core", "brick", 0.19), ("Finish", "plaster", 0.02)]),
    "wall_block": (u"Bergama wall - apartment block (RC frame, AAC, EPS)", "Wall",
                   [("Finish", "plaster", 0.03), ("Other", "eps", 0.05), ("Core", "aac", 0.20), ("Finish", "plaster", 0.02)]),
    "wall_selfbuilt": (u"Bergama wall - self-built / gecekondu (pumice block)", "Wall",
                       [("Finish", "plaster", 0.02), ("Core", "bims", 0.15), ("Finish", "plaster", 0.02)]),
    "wall_traditional": (u"Bergama wall - traditional (rubble stone, lime plaster)", "Wall",
                         [("Finish", "lime", 0.03), ("Core", "rubble", 0.50), ("Finish", "lime", 0.02)]),
    "wall_large": (u"Bergama wall - large / public (RC frame, AAC, EPS)", "Wall",
                   [("Finish", "plaster", 0.03), ("Other", "eps", 0.06), ("Core", "aac", 0.25), ("Finish", "plaster", 0.02)]),
    "floor_canopy": (u"Bergama floor - canopy: timber deck on stone plinth", "Slab",   # v1.73: was two slabs
                     [("Finish", "timber", 0.12), ("Core", "terrace_stone", 0.95)]),   # = CAN_DECK_M, CAN_PLINTH_M + 0.5
    "floor_rc": (u"Bergama floor - RC slab, screed", "Slab",
                 [("Finish", "screed", 0.05), ("Core", "rc", 0.18), ("Finish", "plaster", 0.02)]),
    "roof_tile": (u"Bergama roof - clay tile on timber", "Roof",
                  [("Finish", "rooftile", 0.03), ("Core", "rooftimber", 0.20), ("Finish", "plaster", 0.02)]),
    "roof_flat": (u"Bergama roof - gravel, XPS, RC", "Roof",
                  [("Finish", "gravel", 0.05), ("Other", "xps", 0.08), ("Finish", "screed", 0.05), ("Core", "rc", 0.12)]),
}
WALL_COMP = {"regular": "wall_regular", "block": "wall_block", "selfbuilt": "wall_selfbuilt",
             "traditional": "wall_traditional", "large": "wall_large"}   # MapBase fabric -> wall composite
CONTEXT_FRAMES = False   # v1.49 (Desktop 24 GB: the v1.48 run hit 12 GB at 9,600 of 45,853 columns): no RC columns /
                         # beams inside the existing survey houses (hidden in their walls); rafts stay; True = v1.48
FRAME_SKIP_FABS = ("traditional",)   # v1.44: traditional houses are load-bearing masonry: no RC frame (ASSUMED)
COMP_ID, COMP_T = {}, {}


def setup_composites(ac, log):
    """v1.44: the COMP composites (made or overwritten by name) from the Bergama building materials"""
    COMP_ID.clear(); COMP_T.clear()
    if not MAT_ID or not ac.has("CreateComposites"):
        log.append(u"FLAG composites not made (no materials or Tapir lacks CreateComposites): basic walls / slabs / roofs")
        return
    try:
        lt = ac.t("GetAttributesByType", {"attributeType": "Line"}).get("attributes") or []
        sol = next((a for a in lt if (a.get("name") or u"").lower().startswith("solid")), lt[0] if lt else None)
        data = []
        for k, (nm, use, sk) in COMP.items():
            if not all(m_ in MAT_ID for _t, m_, _d in sk):
                continue
            data.append(dict(name=nm, useWith=[use], skins=[dict(type=t_, buildingMaterialId={"attributeId": MAT_ID[m_]},
                                                                 framePen=1, thickness=d_) for t_, m_, d_ in sk],
                             separators=[dict(lineTypeId={"attributeId": sol["attributeId"]}, linePen=1)
                                         for _i in range(len(sk) + 1)]))
        ac.t("CreateComposites", {"overwriteExisting": True, "compositeDataArray": data})
        have = dict((a.get("name"), a) for a in (ac.t("GetAttributesByType", {"attributeType": "Composite"}).get(
            "attributes") or []))
        for k, (nm, use, sk) in COMP.items():
            if nm in have:
                COMP_ID[k] = have[nm]["attributeId"]
                COMP_T[k] = round(sum(d_ for _t, _m, d_ in sk), 3)
        log.append(u"composites (ASSUMED, common Turkish practice): %d of %d made: %s" % (
            len(COMP_ID), len(COMP), u"; ".join(u"%s %.2f m" % (COMP[k][0], COMP_T[k]) for k in COMP_ID)))
    except Exception as ex:
        log.append(u"FLAG composites not made (%s): basic walls / slabs / roofs" % ex)


def setup_override(ac, log):
    """v1.44 (Aras 11:30 "give me a override that show those walls as a single solid hatch"): rule + combination,
    made once (kept when they exist by name)"""
    try:
        have = ac.t("GetGraphicOverrideRules", {}).get("graphicOverrideRules") or []
        rid = next((r["graphicOverrideRuleId"] for r in have if r.get("name") == u"Bergama - walls as one solid poche"), None)
        if rid is None:
            fl_ = dict((a.get("name"), a) for a in (ac.t("GetAttributesByType", {"attributeType": "Fill"}).get(
                "attributes") or []))
            ft = {"cutFill": True, "coverFill": False, "draftingFill": False}
            r = ac.t("CreateGraphicOverrideRules", {"graphicOverrideRules": [dict(
                name=u"Bergama - walls as one solid poche", ruleGroupName=u"Bergama", criterion={"elementType": "Wall"},
                style=dict(fillType=fl_[SOLID_FILL]["attributeId"], fillTypeAppliesTo=ft, fillForegroundPen=21,
                           fillForegroundPenAppliesTo=ft, showSkinSeparators=False))]})
            rid = r["graphicOverrideRuleIds"][0]["graphicOverrideRuleId"]
            ac.t("CreateGraphicOverrideCombinations", {"graphicOverrideCombinations": [dict(
                name=u"Bergama - solid walls", graphicOverrideRuleIds=[{"graphicOverrideRuleId": rid}])]})
            log.append(u"graphic override: rule \"Bergama - walls as one solid poche\" in combination \"Bergama - solid "
                       u"walls\" made (walls cut as one solid fill, pen 21, no skin separators)")
    except Exception as ex:
        log.append(u"FLAG graphic override not made (%s)" % ex)


CUT_HOUSE_GREY = 0.68             # v1.56: the background house walls in Aras's N1-A PDF (18 Nov) read #AAAAAA-#B1B1B1
SEC_COMBO = u"Bergama - sections"  # v1.56: graphic override combination set on every section view


def setup_cut_house_override(ac, log):
    """v1.56 (Aras 18 Nov 07:59 "sectioning the houses look weird"; standing rule: cut houses drawn like the background
    houses): in the section views the cut survey houses (envelope + structure layers, rafts included) get one grey
    "Background" fill and the thin uncut line pen 81, so they read as grey silhouettes, not as cut construction"""
    try:
        have = ac.t("GetGraphicOverrideRules", {}).get("graphicOverrideRules") or []
        nm_ = u"Bergama - cut houses as background"
        rid = next((r["graphicOverrideRuleId"] for r in have if r.get("name") == nm_), None)
        if rid is None:
            fl_ = dict((a.get("name"), a) for a in (ac.t("GetAttributesByType", {"attributeType": "Fill"}).get(
                "attributes") or []))
            ft = {"cutFill": True, "coverFill": False, "draftingFill": False}
            r = ac.t("CreateGraphicOverrideRules", {"graphicOverrideRules": [dict(
                name=nm_, ruleGroupName=u"Bergama",
                criterion={"or": [{"layer": LAYER_NAME["houses"]}, {"layer": LAYER_NAME["structure"]}]},
                style=dict(fillType=fl_[u"Background"]["attributeId"], fillTypeAppliesTo=ft,
                           fillBackgroundColor=dict(red=CUT_HOUSE_GREY, green=CUT_HOUSE_GREY, blue=CUT_HOUSE_GREY),
                           fillBackgroundPenAppliesTo=ft, lineMarkerTextPen=81, showSkinSeparators=False))]})
            rid = r["graphicOverrideRuleIds"][0]["graphicOverrideRuleId"]
        cb_ = [c_ for c_ in (ac.t("GetGraphicOverrideCombinations", {}).get("graphicOverrideCombinations") or [])
               if c_.get("name") == SEC_COMBO] if ac.has("GetGraphicOverrideCombinations") else []
        if not cb_:
            ac.t("CreateGraphicOverrideCombinations", {"graphicOverrideCombinations": [dict(
                name=SEC_COMBO, graphicOverrideRuleIds=[{"graphicOverrideRuleId": rid}])]})
        log.append(u"graphic override (v1.56): rule \"%s\" (cut houses: one grey fill, pen 81) in combination \"%s\"" % (
            nm_, SEC_COMBO))
        return True
    except Exception as ex:
        log.append(u"FLAG cut-house override not made (%s): the cut houses keep their cut fills" % ex)
        return False


def _wt(b):
    """v1.44: wall thickness of a house: its composite's, else WALL_T"""
    k = WALL_COMP.get(b.get("fab"))
    return COMP_T.get(k, WALL_T) if b.get("fab") not in HERITAGE_FABS else WALL_T


def _inset(R, d):
    """v1.85: the counter-clockwise ring R pulled in by d (mitred corners, as the frame's centre line)"""
    out = []
    n = len(R)
    for k in range(n):
        a, v, c = R[k - 1], R[k], R[(k + 1) % n]
        l1 = math.hypot(v[0] - a[0], v[1] - a[1]) or 1e-9
        l2 = math.hypot(c[0] - v[0], c[1] - v[1]) or 1e-9
        n1 = ((v[1] - a[1]) / l1, -(v[0] - a[0]) / l1)
        n2 = ((c[1] - v[1]) / l2, -(c[0] - v[0]) / l2)
        nx, ny = n1[0] + n2[0], n1[1] + n2[1]
        dd = nx * n1[0] + ny * n1[1]
        f = d / dd if dd > 0.3 else d
        out.append((v[0] - nx * f, v[1] - ny * f))
    return out


def _wcomp(b):
    k = WALL_COMP.get(b.get("fab"))
    if b.get("fab") in HERITAGE_FABS or k not in COMP_ID:
        return {}
    return dict(structureType="Composite", compositeId=COMP_ID[k])


REF_OUTSIDE = True       # v2.13 (Aras 25 Nov 17:38 UTC "the referance line should be consistent please look back at older
# note"; 09:18 UTC "use outside core whenever you can where you can use outside face"): no wall keeps a Center reference
# line: it moves to the outside face (the core's outside face on a composite wall), the body staying where it was
REF_N = [0, 0, 0, 0]     # v2.13: walls moved from Center, of them drawn the other way round, outside side by the ground;
# v2.13aa: house walls left on their centre line


def _ref_outside(d):
    """v2.13: a Center wall's reference line moved onto its outside face (body unchanged): outside = away from d's
    "_inside" point (a building's middle) if it has one, else the lower ground side (a bank / retaining wall's open face),
    else the right of beg->end; the line is drawn so that Archicad puts the body on the inner side (WALL_SIDE); "_rev" is
    set when the wall now runs the other way (window offsets from its start must be mirrored)"""
    if d.pop("_house", None):                             # v2.13aa: house walls keep the v1.85 centre lines that
        REF_N[3] += 1                                     # meet at the corners (moving each side on its own opened
        return d                                          # 869 corner slits in v2.13)
    if d.get("referenceLineLocation") != "Center" or "begCoordinate" not in d or not d.get("thickness"):
        return d
    a, b = d["begCoordinate"], d["endCoordinate"]
    dx_, dy_ = b["x"] - a["x"], b["y"] - a["y"]
    L_ = math.hypot(dx_, dy_)
    if L_ < 1e-6:
        return d
    t2 = float(d["thickness"]) / 2.0
    rx, ry = dy_ / L_, -dx_ / L_                          # the right of a->b
    mx, my = (a["x"] + b["x"]) / 2.0, (a["y"] + b["y"]) / 2.0
    side = 1.0                                            # +1: outside on the right
    ins = d.pop("_inside", None)
    if ins is not None:
        side = -1.0 if (ins[0] - mx) * rx + (ins[1] - my) * ry > 0 else 1.0
    elif GZ_AC[0] is not None:
        zr_ = GZ_AC[0]((mx + rx * (t2 + 0.6), my + ry * (t2 + 0.6)))
        zl_ = GZ_AC[0]((mx - rx * (t2 + 0.6), my - ry * (t2 + 0.6)))
        if zr_ is not None and zl_ is not None and abs(zr_ - zl_) > 0.05:
            side = 1.0 if zr_ < zl_ else -1.0
            REF_N[2] += 1
    ox_, oy_ = rx * side * t2, ry * side * t2
    A_ = dict(a, x=round(a["x"] + ox_, 4), y=round(a["y"] + oy_, 4))
    B_ = dict(b, x=round(b["x"] + ox_, 4), y=round(b["y"] + oy_, 4))
    body_left = WALL_SIDE[0] != "rev"                     # Archicad 30: the body left of beg->end (_wall_side)
    rev = (side > 0) != body_left                         # outside on the right needs the body left of the line
    d["begCoordinate"], d["endCoordinate"] = (B_, A_) if rev else (A_, B_)
    d["referenceLineLocation"] = "CoreOutside" if d.get("structureType") == "Composite" else "Outside"
    if rev:
        d["_rev"] = True
        REF_N[1] += 1
    REF_N[0] += 1
    return d


GZ_AC = [None]           # v2.13: the ground height at an Archicad plan point (set in main)


N_WACUT = [0]                                       # v2.11ae: cover areas cut at the working-area border
N_CLIPWA = [0]                                      # v2.11ad: surface pieces cut to the working area
N_HOLES = [0]                                       # v2.16am: holes left in clipped surface pieces after the cuts
SW_SIDE = [0, 0]                                    # v2.11ab: survey wall lines with the body on the left / right
WALL_SIDE = [None]                                  # v1.87: "fwd" / "rev": which way a CoreOutside wall is drawn


def _core_out(b):
    """v1.87: a composite house wall: thickness of its skins outside the core (m), else None"""
    k = WALL_COMP.get(b.get("fab"))
    if b.get("fab") in HERITAGE_FABS or k not in COMP_ID or k not in COMP:
        return None
    t = 0.0
    for typ, _m, th in COMP[k][2]:
        if typ == "Core":
            return t
        t += th
    return None


def _scr_t():
    """v1.87: the floor slab's skins over its core (m): 0 for a basic slab"""
    if "floor_rc" not in COMP_ID:
        return 0.0
    t = 0.0
    for typ, _m, th in COMP["floor_rc"][2]:
        if typ == "Core":
            return t
        t += th
    return 0.0


PARTY_ON_M = 0.05      # v2.16ac: m, a side counts as lying ON the neighbour's side when both its ends are this close to it
PARTY_D_M, PARTY_OVER = 0.45, 0.80   # v1.88: sides closer than this, overlapping this share of the shorter: one wall


SNAP_END_M, SNAP_MOVE_M = 0.50, 0.60                # v2.06: ASSUMED


FILL_W = []               # v2.10: short walls that close a step between two parallel house walls
WALL_PIECES = False      # v2.15 (Aras 26 Nov 20:01 UTC "Dont do extra pieces"): no step / connector / filler / face / slot
#                          pieces; the outlines are snapped together instead (True = the v2.10-v2.14ag pieces)


def _snap_wall_ends(walls):
    """v2.06: a house wall end that meets no wall (5 cm, overlapping height) is moved along its own line onto the
    nearest non-parallel wall of the same height range within SNAP_END_M (at most SNAP_MOVE_M); v2.07: or to the
    corner where both walls' lines cross (the other end moved too), or to the end of a wall in line; returns how many
    ends moved"""
    W = []
    for w in walls:
        a, b = w["begCoordinate"], w["endCoordinate"]
        z0_ = float(w.get("zCoordinate") or 0.0)
        W.append([(a["x"], a["y"]), (b["x"], b["y"]), z0_, z0_ + float(w.get("height") or 0.0)])
    ix = {}
    for k, (a, b, _z0, _z1) in enumerate(W):
        for cx in range(int(min(a[0], b[0]) // 5) - 1, int(max(a[0], b[0]) // 5) + 2):
            for cy in range(int(min(a[1], b[1]) // 5) - 1, int(max(a[1], b[1]) // 5) + 2):
                ix.setdefault((cx, cy), []).append(k)
    def free(k2, e2):                                   # v2.07: end meets no wall (5 cm, overlapping height)
        p2 = W[k2][e2]
        return not any(m2 != k2 and W[m2][2] < W[k2][3] - 0.01 and W[m2][3] > W[k2][2] + 0.01 and
                       _seg_dist(p2, W[m2][0], W[m2][1]) <= 0.05 for m2 in ix.get((int(p2[0] // 5), int(p2[1] // 5)), []))
    n = 0
    for k, w in enumerate(W):
        for e in (0, 1):
            p, q = w[e], w[1 - e]
            near = [m for m in ix.get((int(p[0] // 5), int(p[1] // 5)), []) if m != k and
                    W[m][2] < w[3] - 0.01 and W[m][3] > w[2] + 0.01]
            if any(_seg_dist(p, W[m][0], W[m][1]) <= 0.05 for m in near):
                continue
            L_ = math.hypot(p[0] - q[0], p[1] - q[1])
            if L_ < 0.3:
                continue
            u = ((p[0] - q[0]) / L_, (p[1] - q[1]) / L_)
            best = None
            for m in near:
                a2, b2 = W[m][0], W[m][1]
                if _seg_dist(p, a2, b2) > SNAP_END_M:
                    continue
                d2 = (b2[0] - a2[0], b2[1] - a2[1])
                L2 = math.hypot(d2[0], d2[1])
                den = u[0] * d2[1] - u[1] * d2[0]
                if L2 < 0.3 or abs(den) / L2 < 0.17:      # parallel (10 degrees): no junction
                    continue
                t = ((a2[0] - p[0]) * d2[1] - (a2[1] - p[1]) * d2[0]) / den    # along u from p
                s_ = ((p[0] + u[0] * t - a2[0]) * d2[0] + (p[1] + u[1] * t - a2[1]) * d2[1]) / (L2 * L2)
                if abs(t) > SNAP_MOVE_M or L_ + t < 0.3:
                    continue
                oth = None
                if not -0.02 <= s_ <= 1.02:               # v2.07: L corner, both walls stop short of it
                    eo = 0 if s_ < 0 else 1
                    X = (p[0] + u[0] * t, p[1] + u[1] * t)
                    E = W[m][eo]
                    if math.hypot(X[0] - E[0], X[1] - E[1]) > SNAP_MOVE_M or not free(m, eo) or \
                            L2 + math.hypot(X[0] - E[0], X[1] - E[1]) * (1 if (s_ < 0) == (eo == 0) else -1) < 0.3:
                        continue
                    oth = (m, eo)
                if best is None or abs(t) < abs(best[0]):
                    best = (t, oth)
            if best is None:                              # v2.07: a wall in line, its end ahead within SNAP_END_M
                for m in near:
                    a2, b2 = W[m][0], W[m][1]
                    d2 = (b2[0] - a2[0], b2[1] - a2[1])
                    L2 = math.hypot(d2[0], d2[1])
                    if L2 < 0.3 or abs(u[0] * d2[1] - u[1] * d2[0]) / L2 >= 0.17:
                        continue
                    for E in (a2, b2):
                        t = (E[0] - p[0]) * u[0] + (E[1] - p[1]) * u[1]
                        off = abs((E[0] - p[0]) * u[1] - (E[1] - p[1]) * u[0])
                        if 0 < t <= SNAP_END_M and off <= 0.05 and (best is None or t < best[0]):
                            best = (t, None)
            if best is None:                              # v2.10: another wall's end within SNAP_END_M, reached by turning
                ce_ = []                                  # this wall by at most 10 degrees: this end onto that end
                for m in near:
                    for e2 in (0, 1):
                        E = W[m][e2]
                        d_ = math.hypot(E[0] - p[0], E[1] - p[1])
                        if 0.05 < d_ <= SNAP_END_M:
                            L3 = math.hypot(E[0] - q[0], E[1] - q[1])
                            if L3 >= 0.3 and abs((E[0] - q[0]) * u[1] - (E[1] - q[1]) * u[0]) / L3 <= 0.17:
                                ce_.append((d_, E))
                if ce_:
                    E = min(ce_)[1]
                    W[k][e] = (round(E[0], 4), round(E[1], 4))
                    key = "endCoordinate" if e == 1 else "begCoordinate"
                    walls[k][key] = dict(walls[k][key], x=W[k][e][0], y=W[k][e][1])
                    n += 1
                    continue
            if best is None and not WALL_PIECES:          # v2.15: no step walls
                continue
            if best is None:                              # v2.10: a parallel wall 5-50 cm to the side: a short wall
                for m in near:                            # closes the step between them
                    a2, b2 = W[m][0], W[m][1]
                    d2 = (b2[0] - a2[0], b2[1] - a2[1])
                    L2 = math.hypot(d2[0], d2[1])
                    if L2 < 0.3 or abs(u[0] * d2[1] - u[1] * d2[0]) / L2 >= 0.17:
                        continue
                    s_ = ((p[0] - a2[0]) * d2[0] + (p[1] - a2[1]) * d2[1]) / (L2 * L2)
                    if not 0.0 <= s_ <= 1.0:
                        continue
                    F = (a2[0] + d2[0] * s_, a2[1] + d2[1] * s_)
                    if 0.05 < math.hypot(F[0] - p[0], F[1] - p[1]) <= SNAP_END_M:
                        z_lo, z_hi = max(w[2], W[m][2]), min(w[3], W[m][3])
                        if z_hi - z_lo < 0.3:
                            continue
                        f_ = dict(walls[k], begCoordinate=dict(walls[k]["begCoordinate"], x=round(p[0], 4), y=round(p[1], 4)),
                                  endCoordinate=dict(walls[k]["endCoordinate"], x=round(F[0], 4), y=round(F[1], 4)),
                                  zCoordinate=round(z_lo, 3), height=round(z_hi - z_lo, 3), referenceLineLocation="Center")
                        FILL_W.append(f_)
                        n += 1
                        break
                continue
            if best is not None:
                t, oth = best
                np_ = (round(p[0] + u[0] * t, 4), round(p[1] + u[1] * t, 4))
                moves = [(k, e)] + ([oth] if oth else [])
                for k2, e2 in moves:
                    W[k2][e2] = np_
                    key = "endCoordinate" if e2 == 1 else "begCoordinate"
                    walls[k2][key] = dict(walls[k2][key], x=np_[0], y=np_[1])
                n += len(moves)
    return n


def _party_skip(bld):
    """v1.88: {(house, side)} whose wall is left out: a neighbour has a parallel side within PARTY_D_M along at least
    PARTY_OVER of its length, and the neighbour is taller (or as tall and listed first), so the shared side is built once"""
    E, ix = [], {}
    for bi, b in enumerate(bld):
        if b["fl"] < 0:
            continue
        R = b["ring"]
        for ei, (a, c) in enumerate(zip(R, R[1:] + R[:1])):
            L_ = math.hypot(c[0] - a[0], c[1] - a[1])
            if L_ < 0.02:                                 # v2.16ah: was 0.3, but a side gets its wall from 2 cm
                continue                                  # (v2.16ab): a shared side of 2 to 30 cm was built by both
            k = len(E)                                    # houses (the "exact twin" walls _wall_drop left out)
            E.append((bi, ei, a, c, L_, ((c[0] - a[0]) / L_, (c[1] - a[1]) / L_)))
            m = ((a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0)
            ix.setdefault((int(m[0] // 10.0), int(m[1] // 10.0)), []).append(k)
    skip = set()
    # v2.16ab (Desktop check of v2.16aa, 27 Nov 2026: 32 house sides, 4 to 28 m, had no wall at all): a side was left
    # out for a neighbour's side that was itself left out for a third house, so nobody built it. The sides are now
    # decided from the tallest house down, and a side is only left out when the wall it relies on really stands there:
    # the neighbour's side is built in full, or the part of it that is built covers this side
    order = sorted(range(len(E)), key=lambda k_: (-bld[E[k_][0]]["h"], E[k_][0], E[k_][1]))
    for k in order:
        bi, ei, a, c, L_, u = E[k]
        m = ((a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0)
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                for k2 in ix.get((int(m[0] // 10.0) + di, int(m[1] // 10.0) + dj), ()):
                    bj, ej, a2, c2, L2, u2 = E[k2]
                    if (bi, ei) in skip:
                        break
                    if bj == bi or abs(u[0] * u2[1] - u[1] * u2[0]) > 0.17:
                        continue                          # same house, or not parallel (10 degrees)
                    if abs((m[0] - a2[0]) * u2[1] - (m[1] - a2[1]) * u2[0]) > PARTY_D_M:
                        continue
                    t0 = (a[0] - a2[0]) * u2[0] + (a[1] - a2[1]) * u2[1]
                    t1 = (c[0] - a2[0]) * u2[0] + (c[1] - a2[1]) * u2[1]
                    ov = min(max(t0, t1), L2) - max(min(t0, t1), 0.0)
                    if ov < PARTY_OVER * L_:                 # of its own length (a longer side keeps its wall)
                        continue
                    hi, hj = bld[bi]["h"], bld[bj]["h"]
                    if not (hj > hi + 0.01 or (abs(hj - hi) <= 0.01 and bj < bi)):
                        continue
                    # v2.16ac (Desktop check of v2.16ab, 27 Nov 2026: of 6 house sides without a wall, 4 had been left
                    # out for a neighbour wall 0.30 to 0.40 m away): a side is only shared when it lies ON the
                    # neighbour's side (both ends within PARTY_ON_M) or inside the neighbour's outline (the two
                    # outlines overlap). A slit between two houses stays a slit: each house keeps its own wall
                    if max(abs((a[0] - a2[0]) * u2[1] - (a[1] - a2[1]) * u2[0]),
                           abs((c[0] - a2[0]) * u2[1] - (c[1] - a2[1]) * u2[0])) > PARTY_ON_M and \
                            not _inpoly(m, bld[bj]["ring"]):
                        continue
                    if (bj, ej) in skip:                  # v2.16ab: the neighbour's side is left out itself: only the
                        r2_ = PARTY_REST.get((bj, ej))    # part of it that is built counts
                        if not r2_ or min(max(t0, t1), r2_[1]) - max(min(t0, t1), r2_[0]) < PARTY_OVER * L_:
                            continue
                        lo2_, hi2_ = r2_
                    else:
                        lo2_, hi2_ = 0.0, L2
                    skip.add((bi, ei))
                    PARTY_TO[(bi, ei)] = (bj, ej)     # v1.91: whose wall stands there
                    p0_ = (a2[0] + u2[0] * lo2_, a2[1] + u2[1] * lo2_)        # v2.04: the part the neighbour's
                    p1_ = (a2[0] + u2[0] * hi2_, a2[1] + u2[1] * hi2_)        # wall leaves open
                    sa_ = (p0_[0] - a[0]) * u[0] + (p0_[1] - a[1]) * u[1]
                    sc_ = (p1_[0] - a[0]) * u[0] + (p1_[1] - a[1]) * u[1]
                    lo_, hi_ = max(0.0, min(sa_, sc_)), min(L_, max(sa_, sc_))
                    rest_ = max([(0.0, lo_), (hi_, L_)], key=lambda r_: r_[1] - r_[0])
                    oth_ = min([(0.0, lo_), (hi_, L_)], key=lambda r_: r_[1] - r_[0])
                    # v2.16ad (Desktop check of v2.16ac, 27 Nov 2026: 57 gaps in a house's own walls with no wall of any
                    # house in them, the widest 28.4 to 29.6 cm): an open part under 0.30 m was not built at all. It is
                    # built from 2 cm, as every other house side since v2.16ab
                    if rest_[1] - rest_[0] >= 0.02:
                        PARTY_REST[(bi, ei)] = rest_
                    else:
                        PARTY_REST.pop((bi, ei), None)
                    if oth_[1] - oth_[0] >= 0.02:         # v2.16ac: the open part at the other end is built too (it
                        PARTY_REST2[(bi, ei)] = oth_      # stayed a hole of up to a tenth of the side)
                    else:
                        PARTY_REST2.pop((bi, ei), None)
    return skip


PARTY_TO = {}                                         # v1.91: (house, side) left out -> (neighbour, its side)
PARTY_REST = {}                                       # v2.04: (house, side) left out -> (s0, s1) m still to build
PARTY_REST2 = {}                                      # v2.16ac: the shorter open part at the other end, if 0.3 m or more
N_PARTY_UP = [0]                                      # v2.14: shared sides built above a lower neighbour's wall
N_CONN = [0]                                          # v2.14aa: end-to-end connector pieces
N_FACE = [0]                                          # v2.14ac: face pieces between two wall ends
N_SLOT = [0]                                          # v2.14ae: slot pieces between two parallel house walls
SLOT_FILL = True        # v2.14ae: close slots of 0.3-30 cm between neighbouring houses' parallel walls (False = as surveyed)
SLOT_MAX = 0.30                                       # v2.14ae: m, the widest slot closed
FACE_END_TRIM = 0.10                                  # v2.14ad: m, a wall end's last part that never counts as covering
PARTY_GAP_M = 0.30                                    # v2.16ad: m, a shared side open by more than this above the neighbour's
#                                                       wall top or under its foot gets this house's own wall there (ASSUMED)
PARTY_UP_ON = False                                   # v2.14aa: the v2.14 upper parts off (v2.14 check worse; to test alone)
WALL_FILL_GAP = 0.30                                  # v2.14aa: m, the widest gap a filler piece closes
WALL_FILL_MAX = 0.40                                  # v2.14aa: m, how far ahead of a wall end a neighbour is looked for


def _house_top(b):
    """v2.14: a house's wall top (m): base + height (+ the parapet of a flat roof)"""
    return b["z"] + b["h"] + (0.6 if b["fl"] >= FLAT_FLOORS else 0.0)


def _wall_fill(walls, wmeta, others, co_of, ring_of, log):
    """v2.14aa (Aras 26 Nov 04:23 UTC "Fix the house gaps"; Desktop v2.14: running the wall ends on changed 3,220 ends,
    broke their own corner joins and opened more slits than it closed): NO wall is changed; where a house wall end stops
    with a real gap (0.3-30 cm) before another house's wall body straight ahead, a short filler piece of the same wall
    (same type, thickness, reference line, height) is added from 5 cm inside this wall's end across the gap to 5 cm into
    the neighbour's body. Body sides from the house ring (inside = the house), not from the drawing direction"""
    S_ = _shp()
    if not S_:
        return []
    sg_, st_ = S_[1], S_[3]
    B, Z, H, P, BC = [], [], [], [], []
    allw = [(w_, wmeta[k_] if k_ < len(wmeta) else None) for k_, w_ in enumerate(walls)] + [(w_, None) for w_ in others]
    for w_, mt_ in allw:
        a_ = (w_["begCoordinate"]["x"], w_["begCoordinate"]["y"])
        c_ = (w_["endCoordinate"]["x"], w_["endCoordinate"]["y"])
        L_ = math.hypot(c_[0] - a_[0], c_[1] - a_[1])
        t_ = float(w_.get("thickness") or 0.0)
        if L_ < 0.02 or t_ <= 0.0:
            P.append(None)
            B.append(sg_.Point(a_).buffer(0.001))
            BC.append(None)
            Z.append((0.0, 0.0))
            H.append(-2)
            continue
        u_ = ((c_[0] - a_[0]) / L_, (c_[1] - a_[1]) / L_)
        on_ = (-u_[1], u_[0])
        lo_, hi_ = -t_ / 2.0, t_ / 2.0
        if mt_ is not None and w_.get("referenceLineLocation") == "CoreOutside":
            sa_, sc_ = mt_[3], mt_[4]                     # the side in survey m; its middle a little to the left of
            mx_, my_ = (sa_[0] + sc_[0]) / 2.0, (sa_[1] + sc_[1]) / 2.0   # the wall line: inside the house?
            R_ = ring_of(mt_[0])
            ins_ = 1.0 if (R_ and _inpoly((mx_ + on_[0] * 0.05, my_ + on_[1] * 0.05), R_)) else -1.0
            co_ = co_of(mt_[0]) or 0.0
            lo_, hi_ = (-co_, t_ - co_) if ins_ > 0 else (-(t_ - co_), co_)   # the body inside, its outer skins out
        P.append((a_, c_, u_, on_, lo_, hi_, L_))
        if L_ > 2.0 * FACE_END_TRIM + 0.01:                # v2.14ad: the body without its last 10 cm at each end
            a9_ = (a_[0] + u_[0] * FACE_END_TRIM, a_[1] + u_[1] * FACE_END_TRIM)
            c9_ = (c_[0] - u_[0] * FACE_END_TRIM, c_[1] - u_[1] * FACE_END_TRIM)
            BC.append(sg_.Polygon([(a9_[0] + on_[0] * lo_, a9_[1] + on_[1] * lo_), (c9_[0] + on_[0] * lo_, c9_[1] + on_[1] * lo_),
                                   (c9_[0] + on_[0] * hi_, c9_[1] + on_[1] * hi_), (a9_[0] + on_[0] * hi_, a9_[1] + on_[1] * hi_)]))
        else:
            BC.append(None)
        B.append(sg_.Polygon([(a_[0] + on_[0] * lo_, a_[1] + on_[1] * lo_), (c_[0] + on_[0] * lo_, c_[1] + on_[1] * lo_),
                              (c_[0] + on_[0] * hi_, c_[1] + on_[1] * hi_), (a_[0] + on_[0] * hi_, a_[1] + on_[1] * hi_)]))
        z_ = float(w_.get("zCoordinate") or 0.0)
        Z.append((z_, z_ + float(w_.get("height") or 0.0)))
        H.append(mt_[0] if mt_ is not None else -1)
    tree_ = st_.STRtree(B)
    out_, dmax_ = [], 0.0
    N_CONN[0] = 0
    N_FACE[0] = 0
    N_SLOT[0] = 0
    seen_face_ = set()
    for k_ in range(len(wmeta)):
        if P[k_] is None:
            continue
        a_, c_, u_, on_, lo_, hi_, L_ = P[k_]
        z0_, z1_ = Z[k_]
        for at_end_ in (True, False):
            E_ = c_ if at_end_ else a_
            d_ = u_ if at_end_ else (-u_[0], -u_[1])
            rays_ = []
            for off_ in ((lo_ + hi_) / 2.0, lo_ + 0.01, hi_ - 0.01):
                o_ = (E_[0] + on_[0] * off_, E_[1] + on_[1] * off_)
                rays_.append((o_, sg_.LineString([o_, (o_[0] + d_[0] * WALL_FILL_MAX, o_[1] + d_[1] * WALL_FILL_MAX)])))
            need_ = 0.0
            zf_ = [z0_, z1_]
            for j_ in tree_.query(sg_.Point(E_).buffer(WALL_FILL_MAX + 0.6)):
                j_ = int(j_)
                if j_ == k_ or P[j_] is None or (H[j_] == H[k_] and H[k_] >= 0):
                    continue
                zj0_, zj1_ = Z[j_]
                if min(z1_, zj1_) - max(z0_, zj0_) < 0.3:   # the neighbour is not beside this wall's height
                    continue
                fs_, xs_ = [], []
                for o_, r_ in rays_:
                    g_ = r_.intersection(B[j_])
                    if g_.is_empty:
                        continue
                    cs_ = []
                    for gg_ in getattr(g_, "geoms", [g_]):
                        cs_ += list(getattr(gg_, "coords", []))
                    if cs_:
                        ds_ = [(q_[0] - o_[0]) * d_[0] + (q_[1] - o_[1]) * d_[1] for q_ in cs_]
                        fs_.append(max(0.0, min(ds_)))
                        xs_.append(max(ds_))
                if len(fs_) < 2:                          # the neighbour must be straight ahead (2 of the 3 rays)
                    continue
                f_ = max(fs_)
                if 0.003 < f_ <= WALL_FILL_GAP:
                    need_ = max(need_, f_ + min(0.05, min(x_ - g_ for g_, x_ in zip(fs_, xs_))))
                    zf_[0], zf_[1] = min(zf_[0], zj0_), max(zf_[1], zj1_)   # v2.14ab: both walls' heights
            # v2.14aa: the end of another house's wall within WALL_FILL_GAP (end to end, the open corner Desktop v2.13ae
            # showed at every spot): a connector piece between the two bodies' middles, 5 cm into each, this wall's
            # height range and thickness, centre line
            Mk_ = (E_[0] + on_[0] * (lo_ + hi_) / 2.0, E_[1] + on_[1] * (lo_ + hi_) / 2.0)
            best_ = None
            for j_ in tree_.query(sg_.Point(E_).buffer(WALL_FILL_GAP + 0.6)):
                j_ = int(j_)
                if j_ == k_ or P[j_] is None or (H[j_] == H[k_] and H[k_] >= 0):
                    continue
                zj0_, zj1_ = Z[j_]
                if min(z1_, zj1_) - max(z0_, zj0_) < 0.3:
                    continue
                aj_, cj_, uj_, onj_, loj_, hij_, Lj_ = P[j_]
                for Ej_ in (aj_, cj_):
                    dd_ = math.hypot(Ej_[0] - E_[0], Ej_[1] - E_[1])
                    if 0.003 < dd_ <= WALL_FILL_GAP and (best_ is None or dd_ < best_[0]):
                        best_ = (dd_, (Ej_[0] + onj_[0] * (loj_ + hij_) / 2.0, Ej_[1] + onj_[1] * (loj_ + hij_) / 2.0), j_)
            if best_ is not None:
                Mj_ = best_[1]
                dl_ = math.hypot(Mj_[0] - Mk_[0], Mj_[1] - Mk_[1])
                mid_ = sg_.Point((Mk_[0] + Mj_[0]) / 2.0, (Mk_[1] + Mj_[1]) / 2.0)
                if any(int(q_) not in (k_, best_[2]) and P[int(q_)] is not None and B[int(q_)].contains(mid_) and
                       min(z1_, Z[int(q_)][1]) - max(z0_, Z[int(q_)][0]) >= z1_ - z0_ - 0.05
                       for q_ in tree_.query(mid_)):
                    dl_ = 0.0                             # a wall already covers the spot between them at this height
                if dl_ > 0.003:
                    v_ = ((Mj_[0] - Mk_[0]) / dl_, (Mj_[1] - Mk_[1]) / dl_)
                    A2_ = (Mk_[0] - v_[0] * 0.05, Mk_[1] - v_[1] * 0.05)
                    C2_ = (Mj_[0] + v_[0] * 0.05, Mj_[1] + v_[1] * 0.05)
                    zu0_, zu1_ = min(z0_, Z[best_[2]][0]), max(z1_, Z[best_[2]][1])   # v2.14ab: both walls' heights
                    out_.append(dict(walls[k_], referenceLineLocation="Center", zCoordinate=round(zu0_, 3),
                                     height=round(zu1_ - zu0_, 3),
                                     begCoordinate=dict(walls[k_]["begCoordinate"], x=round(A2_[0], 3), y=round(A2_[1], 3)),
                                     endCoordinate=dict(walls[k_]["endCoordinate"], x=round(C2_[0], 3), y=round(C2_[1], 3))))
                    N_CONN[0] += 1
            # v2.14ac: the outer face between this end and any wall end 0.3-30 cm away (this or another house; walls that
            # only touch in height count): where the midpoint of the two ends is open at some height (no wall body there
            # at that height), a face piece of this wall's thickness along the line between the ends, 5 cm past each, its
            # body on the side of the wall that reaches higher and 1 cm out over the face, from the lower foot to the higher top
            for j_ in tree_.query(sg_.Point(E_).buffer(WALL_FILL_GAP + 0.01)):
                j_ = int(j_)
                if j_ == k_ or P[j_] is None:
                    continue
                zj0_, zj1_ = Z[j_]
                if min(z1_, zj1_) - max(z0_, zj0_) < -0.05:
                    continue
                aj_, cj_, uj_, onj_, loj_, hij_, Lj_ = P[j_]
                for Ej_ in (aj_, cj_):
                    dd_ = math.hypot(Ej_[0] - E_[0], Ej_[1] - E_[1])
                    if not 0.003 < dd_ <= WALL_FILL_GAP:
                        continue
                    key_ = tuple(sorted([(round(E_[0], 2), round(E_[1], 2)), (round(Ej_[0], 2), round(Ej_[1], 2))]))
                    if key_ in seen_face_:
                        continue
                    zu0_, zu1_ = min(z0_, zj0_), max(z1_, zj1_)
                    mp_ = sg_.Point((E_[0] + Ej_[0]) / 2.0, (E_[1] + Ej_[1]) / 2.0)
                    near_ = [int(q_) for q_ in tree_.query(mp_.buffer(0.01)) if P[int(q_)] is not None]
                    open_ = False
                    for fr_ in (0.1, 0.3, 0.5, 0.7, 0.9):
                        zz_ = zu0_ + (zu1_ - zu0_) * fr_
                        if not any(Z[q_][0] <= zz_ <= Z[q_][1] and BC[q_] is not None and BC[q_].distance(mp_) < 0.002
                                   for q_ in near_):      # v2.14ad: not within 10 cm of that wall's own ends
                            open_ = True
                            break
                    if not open_:
                        continue
                    v_ = ((Ej_[0] - E_[0]) / dd_, (Ej_[1] - E_[1]) / dd_)
                    onv_ = (-v_[1], v_[0])
                    Mj_ = (Ej_[0] + onj_[0] * (loj_ + hij_) / 2.0, Ej_[1] + onj_[1] * (loj_ + hij_) / 2.0)
                    sk_ = (Mk_[0] - E_[0]) * onv_[0] + (Mk_[1] - E_[1]) * onv_[1]
                    sj_ = (Mj_[0] - E_[0]) * onv_[0] + (Mj_[1] - E_[1]) * onv_[1]
                    if zj1_ > z1_ + 0.05 or (abs(zj1_ - z1_) <= 0.05 and zj0_ < z0_ - 0.05):   # the other wall reaches
                        # higher (or lower): its body side, so
                        s_ = sj_ if abs(sj_) > 0.01 else sk_   # the piece stands in it, not as a post on a roof
                    else:
                        s_ = sk_ if abs(sk_) > 0.01 else sj_
                    if abs(s_) <= 0.01:
                        continue                          # both bodies on the line itself: straight on, the fillers' job
                    tk_ = hi_ - lo_
                    of_ = math.copysign(tk_ / 2.0 - 0.01, s_)
                    A3_ = (E_[0] - v_[0] * 0.05 + onv_[0] * of_, E_[1] - v_[1] * 0.05 + onv_[1] * of_)
                    C3_ = (Ej_[0] + v_[0] * 0.05 + onv_[0] * of_, Ej_[1] + v_[1] * 0.05 + onv_[1] * of_)
                    seen_face_.add(key_)
                    out_.append(dict(walls[k_], referenceLineLocation="Center", zCoordinate=round(zu0_, 3),
                                     height=round(zu1_ - zu0_, 3),
                                     begCoordinate=dict(walls[k_]["begCoordinate"], x=round(A3_[0], 3), y=round(A3_[1], 3)),
                                     endCoordinate=dict(walls[k_]["endCoordinate"], x=round(C3_[0], 3), y=round(C3_[1], 3))))
                    N_FACE[0] += 1
            if need_ <= 0.003:
                continue
            A_ = (E_[0] - d_[0] * 0.05, E_[1] - d_[1] * 0.05)   # 5 cm back inside this wall
            C_ = (E_[0] + d_[0] * need_, E_[1] + d_[1] * need_)
            if not at_end_:
                A_, C_ = C_, A_                           # the same drawing direction as the wall (its body side)
            f_w = dict(walls[k_], zCoordinate=round(zf_[0], 3), height=round(zf_[1] - zf_[0], 3),
                       begCoordinate=dict(walls[k_]["begCoordinate"], x=round(A_[0], 3), y=round(A_[1], 3)),
                       endCoordinate=dict(walls[k_]["endCoordinate"], x=round(C_[0], 3), y=round(C_[1], 3)))
            out_.append(f_w)
            dmax_ = max(dmax_, need_)
    # v2.14ae/af: SLOT_FILL: two parallel walls (within 5 deg), of the same house (v2.14af) or two, whose facing bodies stand 0.3-30 cm
    # apart along a common length of 0.3 m or more: a centre-line piece of this wall's thickness in the middle of the
    # slot (it reaches into both bodies), along the common length, over the common height
    if SLOT_FILL:
        for k_ in range(len(wmeta)):
            if P[k_] is None or H[k_] < 0:
                continue
            a_, c_, u_, on_, lo_, hi_, L_ = P[k_]
            z0_, z1_ = Z[k_]
            tk_ = hi_ - lo_
            for j_ in tree_.query(B[k_].buffer(SLOT_MAX)):
                j_ = int(j_)
                if j_ <= k_ or j_ >= len(wmeta) or P[j_] is None or H[j_] < 0:
                    continue
                aj_, cj_, uj_, onj_, loj_, hij_, Lj_ = P[j_]
                if abs(u_[0] * uj_[1] - u_[1] * uj_[0]) > 0.087:
                    continue
                g_ = B[k_].distance(B[j_])
                if not 0.003 < g_ <= SLOT_MAX:
                    continue
                zz0_, zz1_ = max(z0_, Z[j_][0]), min(z1_, Z[j_][1])
                if zz1_ - zz0_ < 0.3:
                    continue
                cs_ = list(B[j_].exterior.coords)[:4]
                ss_ = [(q_[0] - a_[0]) * u_[0] + (q_[1] - a_[1]) * u_[1] for q_ in cs_]
                pp_ = [(q_[0] - a_[0]) * on_[0] + (q_[1] - a_[1]) * on_[1] for q_ in cs_]
                s0_, s1_ = max(0.0, min(ss_)), min(L_, max(ss_))
                if s1_ - s0_ < 0.3:
                    continue
                if min(pp_) >= hi_ - 0.001:               # j on this wall's body side: its face = its 2 nearest corners
                    sd_, m0_ = 1.0, hi_
                elif max(pp_) <= lo_ + 0.001:
                    sd_, m0_ = -1.0, lo_
                else:
                    continue                              # the bodies overlap in plan: no slot
                fc_ = sorted(zip(pp_, ss_), key=lambda r_: r_[0] * sd_)[:2]   # v2.14af: j's facing face, which need
                if abs(fc_[1][1] - fc_[0][1]) < 1e-6:     # not be parallel: the slot's far side at each end
                    continue
                fs_ = lambda x_: fc_[0][0] + (fc_[1][0] - fc_[0][0]) * (x_ - fc_[0][1]) / (fc_[1][1] - fc_[0][1])
                ws_ = [(fs_(x_) - m0_) * sd_ for x_ in (s0_, s1_)]   # the slot width at both ends
                if min(ws_) < -0.001 or max(ws_) > SLOT_MAX + 0.01:
                    continue
                if max(ws_) <= tk_ - 0.04:                # one piece in the middle reaches 2 cm into both bodies
                    cms_ = [lambda x_: (m0_ + fs_(x_)) / 2.0]
                elif max(ws_) <= 2.0 * tk_ - 0.08:        # v2.14af: a slot wider than the wall: two pieces, each 2 cm
                    cms_ = [lambda x_: m0_ + sd_ * (tk_ / 2.0 - 0.02),   # into its own body, overlapping in between
                            lambda x_: fs_(x_) - sd_ * (tk_ / 2.0 - 0.02)]
                else:
                    continue
                for cm_ in cms_:
                    A5_ = (a_[0] + u_[0] * s0_ + on_[0] * cm_(s0_), a_[1] + u_[1] * s0_ + on_[1] * cm_(s0_))
                    C5_ = (a_[0] + u_[0] * s1_ + on_[0] * cm_(s1_), a_[1] + u_[1] * s1_ + on_[1] * cm_(s1_))
                    out_.append(dict(walls[k_], referenceLineLocation="Center", zCoordinate=round(zz0_, 3),
                                     height=round(zz1_ - zz0_, 3),
                                     begCoordinate=dict(walls[k_]["begCoordinate"], x=round(A5_[0], 3), y=round(A5_[1], 3)),
                                     endCoordinate=dict(walls[k_]["endCoordinate"], x=round(C5_[0], 3), y=round(C5_[1], 3))))
                    N_SLOT[0] += 1
    log.append(u"house walls (v2.15): %d slot piece(s) between two parallel house walls whose facing bodies stand "
               u"0.3-%.0f cm apart (SLOT_FILL %s)" % (N_SLOT[0], SLOT_MAX * 100, SLOT_FILL))
    log.append(u"house walls (v2.15): %d face piece(s) where the outer face midway between two wall ends 0.3-%.0f cm "
               u"apart was open" % (N_FACE[0], WALL_FILL_GAP * 100))
    log.append(u"house walls (v2.15): %d connector piece(s) between a house wall end and another house's wall end "
               u"0.3-%.0f cm away" % (N_CONN[0], WALL_FILL_GAP * 100))
    log.append(u"house walls (v2.15): %d filler piece(s) across a gap (0.3-%.0f cm) between a house wall end and the "
               u"neighbouring house's wall straight ahead (no wall changed; up to %.2f m)" % (len(out_) - N_CONN[0] - N_FACE[0] - N_SLOT[0], WALL_FILL_GAP * 100,
                                                                                         dmax_))
    return out_


def _ref_ring(b):
    """v1.91: the ring of a house's wall reference lines (as the wall loop draws them)"""
    return list(b["ring"])                                # v2.16ab: the outline itself (outside-face reference lines)


def _meet(p, q, a2, c2, far=1.5):
    """v1.91: the point where line p->q meets line a2->c2, or None (parallel, or farther than far from q)"""
    d1 = (q[0] - p[0], q[1] - p[1])
    d2 = (c2[0] - a2[0], c2[1] - a2[1])
    den = d1[0] * d2[1] - d1[1] * d2[0]
    if abs(den) < 1e-9:
        return None
    t = ((a2[0] - p[0]) * d2[1] - (a2[1] - p[1]) * d2[0]) / den
    m = (p[0] + d1[0] * t, p[1] + d1[1] * t)
    return m if math.hypot(m[0] - q[0], m[1] - q[1]) <= far else None


def _wall_side(ac, xy, a, c, on, b, log):
    """v1.87: one test wall a->c (counter-clockwise ring) with its reference line on its outside face (v2.16ab): its 3D box
    says on which side Archicad puts the body; "fwd" when inside the house, else "rev" (drawn c->a); deleted again"""
    side = "fwd"                                      # v2.11ab: was "rev": the v2.11 proposal file (test wall not
    # read) got every house wall with its body OUTSIDE the survey outline (Aras 25 Nov 09:08 UTC "walls blue line is core
    # outside however referance line is inside fix it"), so with a core-outside reference line Archicad 30 puts the body
    # LEFT of a->c: counter-clockwise ("fwd") keeps it inside
    try:
        g = (ac._create("CreateWalls", "wallsData", [dict(begCoordinate=xy(a), endCoordinate=xy(c), zCoordinate=0.0,
                                                         height=1.0, thickness=_wt(b), referenceLineLocation="Outside",
                                                         **_wcomp(b))], u"test wall side") or [None])[0]
        if g:
            bb = read_bb(ac, [g]).get(g)
            if not bb:                                # v2.11ab: no 3D box (its layer hidden in his template): the plan box
                try:
                    r2_ = ac.t("Get2DBoundingBoxes", {"elements": [{"elementId": {"guid": g}}]})
                    b2 = ((r2_ or {}).get("boundingBoxes2D") or [{}])[0].get("boundingBox2D")
                    if b2:
                        bb = (b2["xMin"], b2["yMin"], 0.0, b2["xMax"], b2["yMax"], 1.0)
                except Exception:
                    pass
            ac.t("DeleteElements", {"elements": [{"elementId": {"guid": g}}]})
            if bb:
                m_ = xy(((a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0))
                d_ = ((bb[0] + bb[3]) / 2.0 - m_["x"]) * -on[0] + ((bb[1] + bb[4]) / 2.0 - m_["y"]) * -on[1]
                side = "fwd" if d_ > 0 else "rev"
                log.append(u"house walls: reference line on the outside face (v2.16ab), body %s of the line when drawn "
                           u"counter-clockwise (test wall, %.3f m inward): drawn %s" % (
                               "inside" if d_ > 0 else "outside", d_, "counter-clockwise" if side == "fwd" else "clockwise"))
                return side
        log.append(u"FLAG house walls: test wall not read, drawn counter-clockwise (v2.11ab: Archicad 30 puts the body "
                   u"left of the reference line)")
    except Exception as e:
        log.append(u"FLAG house walls: test wall failed (%s), drawn counter-clockwise" % e)
    return side


def _ccomp(k, t, basic=None):
    """v1.44: composite fields for a slab / roof, else a basic one of thickness t"""
    if k in COMP_ID:
        return dict(thickness=COMP_T[k], structureType="Composite", compositeId=COMP_ID[k])
    return dict(thickness=t, **({"structureType": basic} if basic else {}))


def setup_materials(ac, log):
    """v1.18: one surface + one building material per legend entry (made or overwritten by name), the project's glass
    surfaces turned to his glass blue; MAT_ID filled with the building material guids"""
    MAT_ID.clear()
    need = ("GetAttributesByType", "CreateSurfaces", "CreateBuildingMaterials")
    if not all(ac.has(c) for c in need):
        log.append(u"FLAG materials: Tapir lacks %s: elements keep the Archicad defaults" % u", ".join(
            c for c in need if not ac.has(c)))
        return

    def heads(ty):
        return dict((a.get("name"), a) for a in (ac.t("GetAttributesByType", {"attributeType": ty}).get("attributes") or []))
    try:
        ac.t("CreateSurfaces", {"overwriteExisting": True, "surfaceDataArray": [
            dict(name=nm, materialType=ty, surfaceColor=_rgb(h), transparency=tr, ambientReflection=60,
                 diffuseReflection=80, specularReflection=5) for nm, h, ty, tr in MAT.values()]})
        sf = heads("Surface")
        glass = [(n, a) for n, a in sf.items() if n and "glass" in n.lower()]
        if glass:
            ac.t("CreateSurfaces", {"overwriteExisting": True, "surfaceDataArray": [
                dict(attributeId=a["attributeId"], name=n, materialType="Glass", surfaceColor=_rgb(GLASS[0]),
                     transparency=GLASS[1]) for n, a in glass]})
        sn_ = lambda k, nm: REAL_SURF[k] if REAL_SURF.get(k) in sf else nm          # v1.44: textured where there is one
        bm = [dict(name=nm, cutSurfaceIndex=int(sf[sn_(k, nm)]["index"]), _k=k) for k, (nm, h, ty, tr) in MAT.items()
              if nm in sf]
        log.append(u"surfaces (v1.44, real look): %s" % u", ".join(u"%s -> %s" % (MAT[k][0], REAL_SURF[k])
                                                                    for k in MAT if REAL_SURF.get(k) in sf))
        fl_ = heads("Fill")                            # v1.41: an explicit cut fill (was: none, so cuts drew no fill)
        sol = fl_.get(SOLID_FILL) or next((a for n, a in fl_.items() if n and n.lower() == "solid fill"), None)
        try:
            if sol is None:
                raise ValueError("no solid fill attribute found")
            fi_ = lambda b_: fl_.get(CUT_FILL.get(b_["_k"])) or sol     # v1.44: the fill of what it is
            ac.t("CreateBuildingMaterials", {"overwriteExisting": True, "buildingMaterialDataArray": [
                dict(((k_, v_) for k_, v_ in b_.items() if k_ != "_k"), cutFillIndex=int(fi_(b_)["index"]),
                     cutFillPen=CUT_FILL_PEN, cutFillBackgroundPen=0, connPriority=MAT_PRIO.get(b_["_k"], 500))
                for b_ in bm]})
            log.append(u"materials: cut fills by material (%s), else %s, pen %d (v1.44)" % (
                u", ".join(u"%s %s" % (MAT[b_["_k"]][0], fi_(b_).get("name")) for b_ in bm), sol.get("name"), CUT_FILL_PEN))
        except Exception as ex:
            log.append(u"FLAG materials: cut fill not set (%s): cuts may draw no fill" % ex)
            ac.t("CreateBuildingMaterials", {"overwriteExisting": True, "buildingMaterialDataArray": [
                dict((k_, v_) for k_, v_ in b_.items() if k_ != "_k") for b_ in bm]})
        bh = heads("BuildingMaterial")
        for k, (nm, h, ty, tr) in MAT.items():
            if nm in bh:
                MAT_ID[k] = bh[nm]["attributeId"]
        log.append(u"materials (his legend): %d of %d made (%s); glass surfaces in his blue #%s: %s" % (
            len(MAT_ID), len(MAT), u", ".join(u"%s #%s" % (MAT[k][0], MAT[k][1]) for k in MAT_ID), GLASS[0],
            u", ".join(n for n, a in glass) or u"none found"))
        if len(MAT_ID) < len(MAT):
            log.append(u"FLAG materials: %s not made" % u", ".join(MAT[k][0] for k in MAT if k not in MAT_ID))
    except Exception as ex:
        log.append(u"FLAG materials not made (%s): elements keep the Archicad defaults" % ex)


# ================================================================ the data (caches + survey)
def load_lib(log):
    fs = sorted(glob.glob(LIB_GLOB), key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])
    if not fs:
        raise RuntimeError(u"%s missing: refresh the kit" % LIB_GLOB)
    ns = {"__name__": "bergama_sections_lib"}
    with open(fs[-1], encoding="utf-8") as f:
        exec(compile(f.read(), fs[-1], "exec"), ns)
    log.append(u"library: %s (%s)" % (fs[-1], ns.get("VERSION")))
    return ns


def read_json(path, what, log):
    if not os.path.isfile(path):
        raise RuntimeError(u"%s not found: press %s first" % (path, what))
    with open(path, encoding="utf-8") as f:
        J = json.load(f)
    log.append(u"%s: %s (%s %s)" % (what, path, J.get("version"), J.get("run") or J.get("made")))
    return J


def storey(fab, btag):
    if fab in ("sacred", "monument"):
        return STOREY[fab]
    if btag in INDUSTRY_TAGS:
        return STOREY["industry"]
    if fab == "large":
        return STOREY["civic"]
    return STOREY_M


def frame(A, B):
    L = math.hypot(B[0] - A[0], B[1] - A[1])
    u = ((B[0] - A[0]) / L, (B[1] - A[1]) / L)
    n = (-u[1], u[0])                       # the side the cut looks at (Sections context_for: behind = +n)
    return L, u, n


def so(p, A, u, n):
    dx, dy = p[0] - A[0], p[1] - A[1]
    return dx * u[0] + dy * u[1], dx * n[0] + dy * n[1]


def area(P):
    return 0.5 * sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1]))


def clean(R):
    """footprint without repeated (< 5 cm) and straight-through (< 1 deg) points: Archicad refused such slabs (run 1)"""
    Q = []
    for p in R:
        if not Q or math.hypot(p[0] - Q[-1][0], p[1] - Q[-1][1]) >= 0.05:
            Q.append(p)
    while len(Q) > 3 and math.hypot(Q[0][0] - Q[-1][0], Q[0][1] - Q[-1][1]) < 0.05:
        Q.pop()
    k = True
    while k and len(Q) > 3:
        k = False
        for i in range(len(Q)):
            a, b, c = Q[i - 1], Q[i], Q[(i + 1) % len(Q)]
            cr = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
            la, lb = math.hypot(b[0] - a[0], b[1] - a[1]), math.hypot(c[0] - b[0], c[1] - b[1])
            if abs(cr) <= math.sin(math.radians(1.0)) * la * lb:
                Q.pop(i)
                k = True
                break
    return Q


# ================================================================ v1.6 canopies (Aras 15 Nov 09:52-10:29)
# "draw our canopies much better like designed ones ... implement this kind of desing with it's rules" (his reference:
# folded triangle-facet roof skin, timber louvre layer, Y-shaped steel columns, timber deck on a stone plinth);
# "Some closed areas underneath" (glazed rooms); "are those canopies gonna be implemented into archicad ?" / "yes please".
# Footprints: his master.svg kanopi layer (MasterplanBase cache); rules and heights = the Sections script's (v1.28.2):
CAN_KEYS = (u"kanopi", u"teras_-_canopy")
CAN_CLEAR_M = 2.30     # DfT Inclusive Mobility 2021 s.3.2 "Generally, this should be a minimum of 2300mm" (Sections v1.26)
CAN_Q500_M = 0.60      # EA: floors "at least 600 millimetres ... above the estimated flood level", applied to Q500 (v1.26)
CAN_RISE_M = 0.6      # ridge above valley: DESIGN ASSUMPTION, UNVERIFIED (Sections v1.26)
CAN_T, CAN_LOUVRE_M = 0.15, 0.45                  # skin plate; under it the louvre slats 0.15 + the steel frame 0.30 (v2.16; was 0.30)
CAN_Y_FORK, CAN_Y_ARM_M = 0.6, 2.5                # Y fork at 60 % of the column, arm reach (design intent, v1.28)
CAN_PLINTH_M, CAN_DECK_M = 0.45, 0.12             # stone plinth, timber deck (design intent, v1.28.2)
CAN_PLANTER_M = 2.4                               # planter length (design intent, v1.28.2)
CAN_BAY_M = 0.0                                   # v1.13: no fixed bay; the columns follow each outline (below)
CAN_OUT_TOL = 0.05                                # v1.16: 0.05 (pinpoint); v1.13: m, the built outline within this of his drawn kanopi line
CAN_COL_IN = 1.2                                  # v1.13: m, a column stands this far inside the outline (ours)
CAN_COL_MIN, CAN_COL_MAX = 4.0, 10.0              # v1.13: m, columns at least / a high vertex at most this far apart
CAN_EAVE_F = 0.6                                  # outline edge at valley + 0.6 x rise: folds to knife edges (ours)
CAN_GLASS_W, CAN_GLASS_STEP = 1.4, 1.5            # glazing panes, mullion step (design intent, v1.28.2 1.5 m)
SEO_OPS, SEO_TERR = [], []                        # v1.27: slabs that cut the terrain; terrain meshes (guid, cut)
EXTRA_OPS = []                                    # v1.31: (guid, operation, point Archicad m) more elements that cut the ground
GROUND_TILE_M = 25.0                              # v1.38: 25 m (v1.32: 150 m) so the ground can follow the cut strips
GROUND_BEHIND_M = 200.0                           # v1.38: m of ground kept behind each cut line (ASSUMED: enough for the cut face)
GROUND_SPOT_M = 4.0                               # v1.32: one survey height per this many m cell in the ground
WA_GRID_M = 2.0          # v2.13: m, ONE even ground grid in the working area, not thinned (mixed 8 m / 1 m facets read as
N_WAGRID = [0]           # bumps; the smoothed ground needs no finer grid); outside it the coarsest grid within tolerance
SMOOTH_GROUND = True     # v2.13 (Aras 25 Nov 17:25 UTC "smooth out the terrain as much as you can ... you can change settings"):
SMOOTH_STEP_M = 2.0      # the survey ground sampled on this grid (m), blurred with a Gaussian of SMOOTH_SIGMA_M, each
SMOOTH_SIGMA_M = 3.0     # height moved at most SMOOTH_MAX_DZ: the contour terraces and the triangle facets go, banks and
SMOOTH_MAX_DZ = 0.50     # streets stay within 0.50 m of the survey (sigma and cap ASSUMED: a look setting, no source)
GROUND_AA = True         # v2.12: grid heights averaged over their cell (smoother ground, no facet bumps)
ADAPTIVE_GROUND = True                            # v1.45: grid by the accuracy (Aras 11:55 "-%2 +%2")
GROUND_GRIDS = (8.0, 4.0, 2.0, 1.0)               # v1.45: m, tried coarse to fine
GROUND_TOL_F = 0.0                                # v1.83: 0 (was +-2 % of the tile's height range, up to 0.6 m on steep tiles): one tolerance everywhere
GROUND_TOL_MIN = 0.15    # v2.12 (Aras 25 Nov 16:33 UTC "make the terrain more smoother more real world like this looks like a bumpy road ride"): was 0.30; 0.15 not 0.10: v2.11ag sent 358,838 ground heights at 0.30 and the Desktop 3D failed near 800k (v1.54)
GROUND_TOL_V183 = 0.30                             # v1.83 (Aras 19 Nov 09:01 "you can go even further than +-10cm", "+-30 or even 40 should be fine ig"): m, every ground height within +-0.30 m of the survey (one figure; 0.40 is a one-line change)
SEO_CORR_M = 3.0   # v1.66: m each side of a section line where solid links are kept (ASSUMED: covers the cut face)
SEC_R = []         # v1.66: section lines (A, B) in survey m
OP_PTS = {}        # v1.66: operator guid -> footprint points (survey m) for links that carry none
SECTION_BANDS = True   # v1.67 back on (v1.65 TEST had it off) (was True in v1.58-v1.64)                              # v1.58: one ground mesh per site section view (no tile grid behind the cut)
BAND_EDGE_M = 2.0                                 # v1.58: m between the edge heights of a view mesh
BAND_OK = {}                                      # v1.58: section name -> its view ground mesh guid
SECTION_STRIPS = True                             # v1.56: one ground strip per section line (no tile seams in the cut)
STRIP_W_M, STRIP_STEP_M = 1.0, 1.0                # v1.56: strip width; height points along it every 1 m
GROUND_THIN = True                                # v1.54: keep a finer grid height only where the 8 m grid misses it
GROUND_EDGE_M = 1.0                               # v1.32: tile edge points every this many m (the same on both tiles)
GROUND_EDGE_TOL_M = 0.01                          # v1.95: m, a tile-edge height is kept only where the ground bends more than this
N_EDGE95 = [0, 0]                                 # v1.95: tile-edge heights looked at, kept
GROUND_GRID_M = 10.0                              # v1.31: a ground control point every this many m where no survey height
CUT_FILL_PEN = 1                                  # v1.41: pen of the cut fills (ASSUMED: pen 1 of his pen set)
GROUND_BASE_M = 3.0                               # v1.31: the ground block reaches this far under its lowest point
WHOLE_SITE = True                                 # v1.42: the whole survey extent, not only the cut rectangles
SITE_TILE_M = 50.0                                # v1.42: ground tile size in the whole-site build (fewer meshes)
SEO_TODO = []                                     # v1.51: solid element operations of this pass (made after the save)
LINKS_OK = set()                                  # v1.59: "target|operator|operation" of every link made
N_ALREADY = [0]                                   # v2.03: links refused as already linked (they exist)
SEO_ERR = [u""]                                   # v1.59: Archicad's first reason a link was not made
SEO_CHUNK = 200 if BIG_RAM else 50   # v1.57;                                    # v1.51: links per Tapir call (was CHUNK 400 / 150 in one go)
SEO_PENDING = os.path.join(BERGAMA_ROOT, "cached", "bergama_archicad_site", "seo_pending.json")   # v1.51: left over


FOUND_OWN = [-1]                                  # v1.56: AcBuild elements found in the open file at the start
SCOPE = ["site"]                                  # v1.52: "site" or "buildings" (set from the open project's name)
SPLIT_FILES = True        # v2.10 (Aras 24 Nov 17:42-17:45 UTC: "lets keep all of our proposals and working area in a one
                          # archicad file, keep all background contexts in other file", "and link those two into a one
                          # master file", "yes i mean archicad hotlink", "working area is the border of split", "All
                          # drawings we should get should be in the master"): a project named ..._proposal.pln builds what
                          # lies inside his working area, ..._context.pln what lies outside, any other name is the master:
                          # section helpers, sections, views, publishing, and both files as hotlinks. False = one file
MASTER_WORDS = ("registration", "section", "ground view", "ground strips")   # v2.10: labels built only in the master
SITE_BUILDINGS = True                             # v1.83 (Aras 19 Nov 09:05 "buildings and areas from our masterplan is not
                                                  # built"): our node buildings + canopies are built in the site file too
                                                  # (Bergama_buildings.pln was never made, so they were built nowhere)


def _set_scope(ac, log):
    """v1.52 (Aras 17 Nov 12:16 UTC "make this bergama_Site file as the site file only, our canopies and our own
    buildings should be linked to it"): a project whose name holds "building" builds ONLY our canopies and node
    buildings (Bergama_buildings.pln, hotlinked into the site file); any other name builds the site WITHOUT them.
    Each file keeps its own cache folder (its own record, sections, leftovers)"""
    global CACHE_DIR, SEO_PENDING
    nm_ = u""
    try:
        r_ = ac.t("GetProjectInfo")
        nm_ = (r_.get("projectName") or r_.get("projectPath") or u"") if isinstance(r_, dict) else u""
    except Exception as ex:
        log.append(u"FLAG project name not read (%s): built as the site file" % ex)
    low_ = nm_.lower()
    SCOPE[0] = "proposal" if u"_proposal" in low_ else "context" if u"_context" in low_ else \
        "buildings" if u"building" in low_ else ("master" if SPLIT_FILES else "site")   # v2.10: three files
    if SCOPE[0] in ("buildings", "proposal", "context"):
        CACHE_DIR = os.path.join(BERGAMA_ROOT, "cached", "bergama_archicad_" + SCOPE[0])
        SEO_PENDING = os.path.join(CACHE_DIR, "seo_pending.json")
    os.makedirs(CACHE_DIR, exist_ok=True)
    log.append(u"scope (v1.52, v2.10): %s file (project \"%s\"): %s; cache %s" % (
        SCOPE[0], nm_ or u"untitled", {
            "buildings": u"only our canopies + node buildings (hotlink this file into the site file)",
            "proposal": u"everything whose middle lies inside the working area (hotlinked into the master file)",
            "context": u"everything whose middle lies outside the working area (hotlinked into the master file)",
            "master": u"the sections, their helpers and the views; the proposal and context files as hotlinks",
            "site": u"the whole site in one file"}[SCOPE[0]], CACHE_DIR))
    _progress(u"scope: %s (project %s)" % (SCOPE[0], nm_ or u"untitled"))


def _ac_wait(ac, minutes):
    """v1.92: True once Archicad answers API.IsAlive again (polled every 30 s for up to minutes)"""
    t_end = time.time() + 60.0 * minutes
    while time.time() < t_end:
        try:
            if ac._post(ac.url, {"command": "API.IsAlive"}, 20.0).get("result", {}).get("isAlive"):
                return True
        except Exception:
            pass
        time.sleep(30.0)
    return False


def _save(ac, log, when):
    """v1.51: save the open project (it needs a file name: Aras saves the empty project once with Save As);
    v1.92: a save that runs past its wait is waited out (Archicad answering again), then tried once more"""
    try:
        ac.t("SaveProject", {}, 1800.0)
        log.append(u"Archicad project saved (%s)" % when)
        _progress(u"project saved (%s)" % when)
        return True
    except Exception as ex:
        if _ac_gone(ex):
            raise ArchicadGone(u"Archicad stopped answering while saving (%s): %s" % (when, ex))
        if "timed out" in (u"%s %s" % (type(ex).__name__, ex)).lower() or "timeout" in type(ex).__name__.lower():           # v1.92: still saving: wait, then once more
            _progress(u"save still running after 30 min (%s): waiting for Archicad" % when)
            if _ac_wait(ac, 60.0):
                try:
                    ac.t("SaveProject", {}, 3600.0)
                    log.append(u"Archicad project saved (%s, second try after a long save)" % when)
                    _progress(u"project saved (%s, second try)" % when)
                    return True
                except Exception as ex2:
                    ex = ex2
            else:
                ex = u"Archicad did not answer for 60 min after the save"
        log.append(u"FLAG Archicad project not saved (%s: %s): give the project a file name once (File > Save As), "
                   u"then the build saves it itself" % (when, ex))
        _progress(u"FLAG project not saved (%s)" % when)
        return False


SITE_BATCH = 15                                  # v1.42: ground tiles per Tapir call (v1.48: was 40, 24 GB Desktop)
SITE_BOX = []                                     # v1.42: survey extent (x0, y0, x1, y1), survey m
NO_SAVE_PUBLISH = True                            # v1.42: Aras saves the pln himself; nothing published
OLD_CACHE = os.path.join(BERGAMA_ROOT, "cached", "bergama_archicad", "acbuild.json")   # v1.42: origin from here
HOUSE_ALL_IN = True                               # v1.83 (Aras 19 Nov 09:06 "some roads buildings and etc. goes out of the
                                                  # topography"): a house is built only when every corner is on the ground
N_OFFGROUND = [0]                                 # v1.83: houses left out for that
SITE_POLY = []                                    # v1.45: the site_alan square (survey m), everything is clipped to it
LIB_DIR = os.path.join(BERGAMA_ROOT, "archicad", "BergamaLib")    # v1.45: AcBuild's own GDL objects
LIBN = {}                                         # v1.45: object kind -> library part name (empty: no objects)
N_NOTREE = [0]                                    # v1.68: trees left out (no GDL object of their kind)
TILE_ERR = {}                                     # v1.69: ground tile (i, j) -> its max deviation from the survey (m)
TILE_G = [0.0, 0.0, 50.0]                         # v1.69: tile grid origin x, y and size
BUILT_PICK = {}                                   # v1.78: ground tile (i, j) -> the grid step it was built from (m)
BUILT_KEPT = set()                                # v1.78: (step, ix, iy) finer-grid heights sent to Archicad
BUILT_ZG = [None]                                 # v1.78: the grid-height function of the ground pass


def _zb(q, tin, ox, oy):
    """v1.78 (Aras 19 Nov 07:22 "dont draw roads like this", "just draw them from outlines not like whole ground and
    just elevated where the part of the road is"): the height of the ground AS ARCHICAD BUILT IT at q (the tile's grid,
    thinned heights replaced by the 8 m grid as in the ground pass), so a road lies on the ground that is drawn, not on
    the finer survey (the v1.69-v1.77 skins floated up to the tile's error, 0.6 m)"""
    zg = BUILT_ZG[0]
    k = (int((q[0] - TILE_G[0]) // TILE_G[2]), int((q[1] - TILE_G[1]) // TILE_G[2]))
    s_ = BUILT_PICK.get(k)
    if zg is None or s_ is None:
        return tin.z(q[0] - ox, q[1] - oy)
    g8 = GROUND_GRIDS[0]

    def node(ix, iy):
        z = zg(s_, ix, iy)
        if z is None or s_ >= g8 or not GROUND_THIN or (s_, ix, iy) in BUILT_KEPT:
            return z
        fx8, fy8 = ix * s_ / g8, iy * s_ / g8
        jx, jy = int(math.floor(fx8)), int(math.floor(fy8))
        zc = [zg(g8, jx, jy), zg(g8, jx + 1, jy), zg(g8, jx, jy + 1), zg(g8, jx + 1, jy + 1)]
        if any(v is None for v in zc):
            return z
        u, v = fx8 - jx, fy8 - jy
        return zc[0] * (1 - u) * (1 - v) + zc[1] * u * (1 - v) + zc[2] * (1 - u) * v + zc[3] * u * v
    fx, fy = (q[0] - TILE_G[0]) / s_, (q[1] - TILE_G[1]) / s_
    ix, iy = int(math.floor(fx)), int(math.floor(fy))
    zc = [node(ix, iy), node(ix + 1, iy), node(ix, iy + 1), node(ix + 1, iy + 1)]
    if any(v is None for v in zc):
        return tin.z(q[0] - ox, q[1] - oy)
    u, v = fx - ix, fy - iy
    return zc[0] * (1 - u) * (1 - v) + zc[1] * u * (1 - v) + zc[2] * (1 - u) * v + zc[3] * u * v
# v1.83 (Aras 19 Nov 09:12 "respect the site_alan everywhere like dont draw anything outside it ... if something is half
# out half in dont draw it. It needs to be in the area +%90 so you can draw it with the cutted plane"): every element sent
# to Archicad is measured against site_alan: its share inside (area for slabs / meshes, length for walls / beams, the
# point for objects / columns); under SITE_SHARE_MIN it is not made, at or over it, slabs and meshes are cut at the
# site_alan edge and walls / beams trimmed to it. Section helpers (registration blocks, slots, strips, view grounds)
# and elements with no plan points (windows, doors) are not touched.
SITE_SHARE_MIN = 0.90
SITE_TOL_M = 0.05                                 # m, a point this close outside the site_alan edge counts as inside
ORIGIN = [0.0, 0.0]
SITE_EXEMPT = ("registration", "section", "ground view", "ground strips", "ground tile", "test")
SITE_DROP = {}                                    # what -> elements left out by the rule


SCOPE_DROP = {}            # v2.10: what -> elements left to the other file(s)


def _hotlinks(ac, log):
    """v2.10: in the master file, the proposal and context files (same folder, same name + _proposal / _context) as
    hotlinks at the project origin, all stories, one instance each; existing ones re-read (UpdateHotlinks)"""
    if SCOPE[0] != "master":
        return
    need = [c_ for c_ in ("CreateHotlinkNodes", "CreateHotlinkInstances", "UpdateHotlinks", "GetHotlinks") if not ac.has(c_)]
    if need:
        log.append(u"FLAG hotlinks (v2.10): Tapir lacks %s: place the _proposal and _context files by hand (File > "
                   u"External Content > Place Hotlink, at 0,0, all stories)" % u", ".join(need))
        return
    try:
        r_ = ac.t("GetProjectInfo")
        pth = (r_.get("projectPath") or u"") if isinstance(r_, dict) else u""
        if not pth.lower().endswith(u".pln"):
            raise RuntimeError(u"project path not known (%s)" % pth)
        srcs = [pth[:-4] + u"_proposal.pln", pth[:-4] + u"_context.pln"]
        miss_ = [x for x in srcs if not os.path.isfile(x)]
        if miss_:
            log.append(u"FLAG hotlinks (v2.10): %s not found: build those files first (build_next does)" % u", ".join(
                os.path.basename(x) for x in miss_))
            srcs = [x for x in srcs if x not in miss_]
        if not srcs:
            return
        def nodes_():                                     # [(node guid, file path, file name, instances)]
            out_ = []

            def walk(o):
                if isinstance(o, dict):
                    g_ = (o.get("hotlinkNodeId") or {}).get("guid") if isinstance(o.get("hotlinkNodeId"), dict) else None
                    if g_:
                        out_.append((g_, o.get("location") or u"", o.get("name") or os.path.basename(o.get("location") or u""),
                                     len(o.get("instances") or [])))
                    for v in o.values():
                        walk(v)
                elif isinstance(o, list):
                    for v in o:
                        walk(v)
            walk(ac.t("GetHotlinks"))
            return out_
        same_ = lambda a, b: os.path.normcase(os.path.normpath(a)) == os.path.normcase(os.path.normpath(b))
        # v2.16af (Desktop check of the v2.16ae master, 27 Nov 2026: it was a copy of the v2.14ag master and held the
        # v2.14ag AND the v2.16ae files, 119,153 elements, the town twice. v2.11ad deleted the old hotlink instances
        # with DeleteElements and logged them as removed without reading the answer: Tapir 2.0.0 answers "Failed to
        # delete the element" for a hotlink instance, also unlocked and with groups suspended; no Tapir command removes
        # one): the old instance is KEPT and its node pointed at this version's file (ChangeHotlinkNodes = the Hotlink
        # Manager's Relink), then re-read; a node + instance is made only where the master has none for that part
        new_, upd_, rep_ = [], [], []
        N0 = nodes_()
        used_ = set()
        for x in srcs:
            sfx = x[-len(u"_proposal.pln"):].lower() if x.lower().endswith(u"_proposal.pln") else u"_context.pln"
            cur_ = [n_ for n_ in N0 if n_[3] and same_(n_[1], x)]
            old_ = [n_ for n_ in N0 if n_[3] and n_[0] not in used_ and not same_(n_[1], x) and n_[2].lower().endswith(sfx)]
            if cur_:
                used_.add(cur_[0][0])
                upd_.append(x)
            elif old_ and ac.has("ChangeHotlinkNodes"):
                r_ = ac.t("ChangeHotlinkNodes", {"hotlinkNodes": [{"hotlinkNodeId": {"guid": old_[0][0]},
                                                                   "sourceLocation": x}]}, 3600.0)
                e_ = ((r_ or {}).get("executionResults") or [{}])[0] if isinstance(r_, dict) else {}
                if isinstance(e_, dict) and e_.get("success"):
                    used_.add(old_[0][0])
                    rep_.append((old_[0][2], x))
                    upd_.append(x)
                else:
                    log.append(u"FLAG hotlinks (v2.16af): %s not pointed at %s (%s): the old file stays placed" % (
                        old_[0][2], os.path.basename(x), json.dumps(r_)[:200]))
            else:
                new_.append(x)
        if new_:
            res = ac.t("CreateHotlinkNodes", {"hotlinkNodes": [dict(sourceLocation=x, storyRangeType="AllStories")
                                                               for x in new_]}, 3600.0).get("hotlinkNodes") or []
            ng_ = []
            for x, e in zip(new_, res):
                g = ((e or {}).get("hotlinkNodeId") or {}).get("guid") if isinstance(e, dict) else None
                if not g:
                    log.append(u"FLAG hotlink node for %s not made (%s)" % (os.path.basename(x), json.dumps(e)[:200]))
                else:
                    ng_.append(g)
            if ng_:
                ri = ac.t("CreateHotlinkInstances", {"hotlinkInstances": [dict(hotlinkNodeId={"guid": g}, origin=dict(
                    x=0.0, y=0.0, z=0.0), floorIndex=0, floorDifference=0) for g in ng_]}, 3600.0)
                bad = [json.dumps(e)[:200] for e in (ri.get("elements") or [])
                       if not (isinstance(e, dict) and e.get("elementId"))]
                if bad:
                    log.append(u"FLAG hotlink instance(s) not placed: %s" % u"; ".join(bad))
        N1 = nodes_()
        ug_ = [n_[0] for n_ in N1 if n_[3] and any(same_(n_[1], x) for x in upd_)]
        if ug_:
            ac.t("UpdateHotlinks", {"hotlinkNodes": [{"hotlinkNodeId": {"guid": g}} for g in ug_]}, 3600.0)
        log.append(u"hotlinks (v2.10 / v2.16af): %s newly placed at 0,0 (all stories); %s; %d re-read from their files" % (
            u", ".join(os.path.basename(x) for x in new_) or u"none",
            (u"kept instance(s) pointed at this version's file: " + u", ".join(
                u"%s -> %s" % (a_, os.path.basename(b_)) for a_, b_ in rep_)) if rep_ else u"no old instance to re-point",
            len(ug_)))
        bad_ = [u"%s x%d" % (n_[2], n_[3]) for n_ in N1 if n_[3] and (
            not any(same_(n_[1], x) for x in srcs) or n_[3] > 1)]
        miss2_ = [os.path.basename(x) for x in srcs if not any(n_[3] and same_(n_[1], x) for n_ in N1)]
        if bad_ or miss2_:
            log.append(u"FLAG hotlinks (v2.16af): the master does not hold exactly one instance of each of this version's "
                       u"two files: extra or double: %s; missing: %s. Tapir cannot delete a hotlink instance: remove the "
                       u"extra ones in File > External Content > Hotlink Manager, or build the master from a master "
                       u"without them (build_next: build --only master --from <that file>)" % (
                           u", ".join(bad_) or u"none", u", ".join(miss2_) or u"none"))
    except Exception as ex:
        if _ac_gone(ex):
            raise
        log.append(u"FLAG hotlinks (v2.10) not made (%s): place the _proposal and _context files by hand (File > External "
                   u"Content > Place Hotlink, at 0,0, all stories)" % ex)


def _item_c(it):
    """v2.10: the plan middle of an element's data (Archicad m), or None"""
    if not isinstance(it, dict):
        return None
    for k_ in ("polygonCoordinates",):
        pc = it.get(k_)
        if isinstance(pc, list) and pc and all(isinstance(v, dict) and "x" in v for v in pc):
            return (sum(v["x"] for v in pc) / len(pc), sum(v["y"] for v in pc) / len(pc))
    bc, ec = it.get("begCoordinate"), it.get("endCoordinate")
    if isinstance(bc, dict) and isinstance(ec, dict) and "x" in bc and "x" in ec:
        return ((bc["x"] + ec["x"]) / 2.0, (bc["y"] + ec["y"]) / 2.0)
    for k_ in ("coordinates", "basePoint", "startCoordinate", "baseLinePoints"):   # v2.16af: + a stair's baseline
        cd = it.get(k_)
        pts = [cd] if isinstance(cd, dict) else (cd if isinstance(cd, list) else [])
        pts = [v for v in pts if isinstance(v, dict) and "x" in v and "y" in v]
        if pts:
            return (sum(v["x"] for v in pts) / len(pts), sum(v["y"] for v in pts) / len(pts))
    return None


def _in_work(c):
    """v2.10: True when an Archicad point lies in his working area (no working area read: everything is inside)"""
    if not WORK_RINGS:
        return True
    q = (c[0] + ORIGIN[0], c[1] + ORIGIN[1])
    return any(_inpoly(q, R) for R in WORK_RINGS)


WHOLE_M = 2.5            # v2.11ab: m, an element this close to a house / node building outline belongs to that building
WHOLE = {"rings": [], "side": [], "grid": {}}   # v2.11ab: survey rings, their file (True = proposal), 20 m grid


def _whole_add(R):
    """v2.11ab: one more whole object (survey ring); returns its file (True = proposal)"""
    R = [tuple(q[:2]) for q in R]
    c = (sum(q[0] for q in R) / len(R), sum(q[1] for q in R) / len(R))
    side = (not WORK_RINGS) or any(_inpoly(c, W) for W in WORK_RINGS)
    i = len(WHOLE["rings"])
    WHOLE["rings"].append(R)
    WHOLE["side"].append(side)
    xs, ys = [q[0] for q in R], [q[1] for q in R]
    for gx in range(int((min(xs) - WHOLE_M) // 20), int((max(xs) + WHOLE_M) // 20) + 1):
        for gy in range(int((min(ys) - WHOLE_M) // 20), int((max(ys) + WHOLE_M) // 20) + 1):
            WHOLE["grid"].setdefault((gx, gy), []).append(i)
    return side


def _whole_set(rings, log):
    """v2.11ab (Aras 25 Nov 09:08 UTC "dont split houses into two files keep them on one"): every house and node
    building goes whole into the file its outline's middle falls in"""
    WHOLE["rings"], WHOLE["side"], WHOLE["grid"] = [], [], {}
    n_ = [0, 0]
    for R in rings:
        R = [tuple(q[:2]) for q in R]
        c = (sum(q[0] for q in R) / len(R), sum(q[1] for q in R) / len(R))
        side = (not WORK_RINGS) or any(_inpoly(c, W) for W in WORK_RINGS)
        i = len(WHOLE["rings"])
        WHOLE["rings"].append(R)
        WHOLE["side"].append(side)
        n_[0 if side else 1] += 1
        xs, ys = [q[0] for q in R], [q[1] for q in R]
        for gx in range(int((min(xs) - WHOLE_M) // 20), int((max(xs) + WHOLE_M) // 20) + 1):
            for gy in range(int((min(ys) - WHOLE_M) // 20), int((max(ys) + WHOLE_M) // 20) + 1):
                WHOLE["grid"].setdefault((gx, gy), []).append(i)
    log.append(u"file split (v2.11ab): %d house(s) / node building(s) kept whole: %d in the proposal file, %d in the "
               u"context file (each by its outline's middle; its elements within %.1f m of it go with it)" % (
                   len(rings), n_[0], n_[1], WHOLE_M))


def _whole_side(q):
    """v2.11ab: the file (True = proposal) of the house / node building whose outline holds survey point q, or None"""
    ix_ = WHOLE["grid"].get((int(q[0] // 20), int(q[1] // 20)), [])
    for i in ix_:                                         # v2.16ab: the building that holds the point first, then the
        if _inpoly(q, WHOLE["rings"][i]):                 # nearest one (the first one within WHOLE_M won, so parts
            return WHOLE["side"][i]                       # of a house at the border went with its neighbour)
    best = None
    for i in ix_:
        R = WHOLE["rings"][i]
        d_ = min(_seg_d(q, a, b) for a, b in zip(R, R[1:] + R[:1]))
        if d_ <= WHOLE_M and (best is None or d_ < best[0]):
            best = (d_, WHOLE["side"][i])
    return None if best is None else best[1]


def _in_scope(items, what):
    """v2.10: indices of the items this file builds: the master only the section helpers; the proposal file the
    others whose middle lies in the working area, the context file the rest. An item with no position (a window,
    a door: they follow their wall) is built wherever it is asked for"""
    w_ = (what or u"").lower()
    sec_ = w_.startswith(MASTER_WORDS)
    out = []
    for k, it in enumerate(items):
        if SCOPE[0] == "master":
            ok = sec_
        elif sec_:
            ok = False
        else:
            c = _item_c(it)
            if c is None:
                ok = True
            else:
                wh_ = _whole_side((c[0] + ORIGIN[0], c[1] + ORIGIN[1])) if WHOLE["rings"] else None   # v2.11ab
                if it.get("_wh") is not None:             # v2.16ab: a house wall says which house it belongs to (a
                    wh_ = bool(it["_wh"])                 # wall on a shared side lies on both outlines)
                ok = (_in_work(c) if wh_ is None else wh_) == (SCOPE[0] == "proposal")
        if ok:
            out.append(k)
        else:
            SCOPE_DROP[what] = SCOPE_DROP.get(what, 0) + 1
    return out


def _clip_z(P, C):
    """P [(x, y, z|None)] clipped to the convex CCW polygon C [(x, y)], z interpolated along the cut edges"""
    out = list(P)
    n = len(C)
    sgn = 1.0 if area(C) > 0 else -1.0
    for i in range(n):
        a, b = C[i], C[(i + 1) % n]
        f = lambda p: sgn * ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]))
        inp, out = out, []
        for j in range(len(inp)):
            p, q = inp[j], inp[(j + 1) % len(inp)]
            fp, fq = f(p), f(q)
            if fp >= 0:
                out.append(p)
            if (fp >= 0) != (fq >= 0):
                t = fp / (fp - fq)
                z = None if p[2] is None or q[2] is None else p[2] + (q[2] - p[2]) * t
                out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, z))
        if not out:
            return []
    return out


def _seg_clip(a, b, C):
    """the part of segment a-b inside the convex polygon C, or None"""
    t0, t1 = 0.0, 1.0
    sgn = 1.0 if area(C) > 0 else -1.0
    for i in range(len(C)):
        p, q = C[i], C[(i + 1) % len(C)]
        f = lambda r: sgn * ((q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]))
        fa, fb = f(a), f(b)
        if fa < 0 and fb < 0:
            return None
        if fa < 0:
            t0 = max(t0, fa / (fa - fb))
        elif fb < 0:
            t1 = min(t1, fa / (fa - fb))
    if t1 <= t0:
        return None
    return ((a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0), (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1))


def _in_site(name, items, what, log):
    """v1.83: (indices kept, items as sent) under the site_alan rule"""
    if not SITE_POLY or not items or any(w_ in (what or u"").lower() for w_ in SITE_EXEMPT):
        return list(range(len(items))), items
    C = [(q[0] - ORIGIN[0], q[1] - ORIGIN[1]) for q in SITE_POLY]
    cx_, cy_ = sum(q[0] for q in C) / len(C), sum(q[1] for q in C) / len(C)
    d_ = min(abs((b[0] - a[0]) * (cy_ - a[1]) - (b[1] - a[1]) * (cx_ - a[0])) / max(1e-9, math.hypot(b[0] - a[0], b[1] - a[1]))
             for a, b in zip(C, C[1:] + C[:1]))
    f_ = 1.0 + SITE_TOL_M / max(d_, 1.0)                 # site_alan grown by about SITE_TOL_M: points on its edge count in
    C = [(cx_ + (q[0] - cx_) * f_, cy_ + (q[1] - cy_) * f_) for q in C]
    ins = lambda p: _inpoly(p, C)
    keep, out = [], []
    for k, it in enumerate(items):
        if not isinstance(it, dict):
            keep.append(k)
            out.append(it)
            continue
        pc = it.get("polygonCoordinates")
        if isinstance(pc, list) and len(pc) >= 3 and all(isinstance(v, dict) and "x" in v for v in pc):
            P = [(v["x"], v["y"], v.get("z")) for v in pc]
            a0 = abs(area([p[:2] for p in P]))
            if all(ins(p[:2]) for p in P):
                keep.append(k)
                out.append(it)
                continue
            Q = _clip_z(P, C)
            a1 = abs(area([p[:2] for p in Q])) if len(Q) >= 3 else 0.0
            if a0 <= 0 or a1 / a0 < SITE_SHARE_MIN:
                SITE_DROP[what] = SITE_DROP.get(what, 0) + 1
                continue
            it2 = dict(it)
            it2["polygonCoordinates"] = [dict(x=round(p[0], 3), y=round(p[1], 3), **({"z": round(p[2], 3)} if p[2] is not None else {}))
                                         for p in Q]
            Qx = [p[:2] for p in Q]
            if it.get("holes"):
                it2["holes"] = [h for h in it["holes"] if all(_inpoly((v["x"], v["y"]), Qx)
                                                               for v in (h.get("polygonCoordinates") or []))]
            if it.get("sublines"):
                it2["sublines"] = [sl for sl in it["sublines"] if all(_inpoly((v["x"], v["y"]), Qx)
                                                                       for v in (sl.get("coordinates") or []))]
            keep.append(k)
            out.append(it2)
            continue
        bc, ec = it.get("begCoordinate"), it.get("endCoordinate")
        if isinstance(bc, dict) and isinstance(ec, dict) and "x" in bc and "x" in ec:
            a_, b_ = (bc["x"], bc["y"]), (ec["x"], ec["y"])
            if ins(a_) and ins(b_):
                keep.append(k)
                out.append(it)
                continue
            L0 = math.hypot(b_[0] - a_[0], b_[1] - a_[1])
            sg = _seg_clip(a_, b_, C)
            L1 = math.hypot(sg[1][0] - sg[0][0], sg[1][1] - sg[0][1]) if sg else 0.0
            if L0 <= 0 or L1 / L0 < SITE_SHARE_MIN:
                SITE_DROP[what] = SITE_DROP.get(what, 0) + 1
                continue
            it2 = dict(it)
            it2["begCoordinate"] = dict(bc, x=round(sg[0][0], 3), y=round(sg[0][1], 3))
            it2["endCoordinate"] = dict(ec, x=round(sg[1][0], 3), y=round(sg[1][1], 3))
            keep.append(k)
            out.append(it2)
            continue
        cd = it.get("coordinates")
        pts = [cd] if isinstance(cd, dict) else (cd if isinstance(cd, list) else [])
        pts = [(v["x"], v["y"]) for v in pts if isinstance(v, dict) and "x" in v and "y" in v]
        if pts and sum(1 for p in pts if ins(p)) < SITE_SHARE_MIN * len(pts):
            SITE_DROP[what] = SITE_DROP.get(what, 0) + 1
            continue
        keep.append(k)
        out.append(it)
    return keep, out


def _zup(q, tin, ox, oy):
    """v1.83 (Aras 19 Nov 09:04 "roads still dissappear under ground fix that"): the built-ground height at q raised by
    the most the ground mesh can bend away from it: Archicad splits each grid square of the ground along one of its two
    diagonals, and the two choices differ by half the square's twist |z00 + z11 - z10 - z01| / 2; a road point that
    high (plus TOWN_LIFT_M) stays over the ground whichever diagonal Archicad takes (v1.78-v1.82 used 3 cm, which a
    twisted square beats on every ridge)"""
    z = _zb(q, tin, ox, oy)
    if z is None or BUILT_ZG[0] is None:
        return z
    k = (int((q[0] - TILE_G[0]) // TILE_G[2]), int((q[1] - TILE_G[1]) // TILE_G[2]))
    s_ = BUILT_PICK.get(k)
    if s_ is None:
        return z
    tw = 0.0
    for st in set((s_, GROUND_GRIDS[0])):
        for dx in (-1e-3, 1e-3):
            for dy in (-1e-3, 1e-3):
                ix = math.floor((q[0] + dx - TILE_G[0]) / st)
                iy = math.floor((q[1] + dy - TILE_G[1]) / st)
                c_ = [_zb((TILE_G[0] + (ix + a) * st, TILE_G[1] + (iy + b) * st), tin, ox, oy)
                      for a, b in ((0, 0), (1, 0), (0, 1), (1, 1))]
                if all(v is not None for v in c_):
                    tw = max(tw, abs(c_[0] + c_[3] - c_[1] - c_[2]) / 2.0)
    return z + min(tw, TOWN_TWIST_MAX_M)


TOWN_TWIST_MAX_M = 1.0                            # v1.83: m, cap on that raise (a square twisted more is a wall, FLAG-free)
TREE_GAP_M = 1.0                                  # v1.76: m, two tree trunks never closer (ASSUMED)
OTHER_TREE = ("deciduous", 8.0)                   # v2.16am: his other trees: kind + height m, as the survey single tree
OTHER_MIN_M2, OTHER_MIN_D = 3.0, 3.0              # v2.16am: patches under this area are slivers; smallest crown m (ASSUMED)
OTHER_ONE_D, OTHER_GRID_M = 10.0, 6.0             # v2.16am: m, a patch up to this across is one tree; tree spacing in a
#                                                   larger patch (a row of trees): ASSUMED
SNAP_M = 0.30                                     # v1.76: m, kerb / wall ends this close become one point (ASSUMED)
BLD_IX = {}                                       # v1.76: 20 m cell -> house rings (survey m) for the clash checks
BLD_SNAP = [0]                                    # v1.76: house corners moved out of a neighbour
BLD_XSKIP = [0]                                   # v1.78: corner moves not made (the outline would cross itself)
RING_MIN_M = 0.30                                 # v1.78: shortest house wall; a shorter edge is merged away


def _selfx(R):
    """v1.78: True if the closed outline R crosses itself"""
    n = len(R)
    E = [(R[i], R[(i + 1) % n]) for i in range(n)]

    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    for i in range(n):
        a, b = E[i]
        for j in range(i + 2, n):
            if i == 0 and j == n - 1:
                continue
            c, d = E[j]
            if max(a[0], b[0]) < min(c[0], d[0]) or max(c[0], d[0]) < min(a[0], b[0]) or \
                    max(a[1], b[1]) < min(c[1], d[1]) or max(c[1], d[1]) < min(a[1], b[1]):
                continue
            d1, d2, d3, d4 = cr(c, d, a), cr(c, d, b), cr(a, b, c), cr(a, b, d)
            if ((d1 > 0) != (d2 > 0)) and ((d3 > 0) != (d4 > 0)) and d1 and d2 and d3 and d4:
                return True
    return False


def _tidy_ring(R):
    """v1.78: outline without edges under RING_MIN_M and without spikes (a corner that turns back on itself), each
    merged into its neighbours, counter-clockwise; the outline as it was if too little would be left"""
    Q = clean(list(R))
    ch = True
    while ch and len(Q) > 3:
        ch = False
        for i in range(len(Q)):
            a, b, c = Q[i - 1], Q[i], Q[(i + 1) % len(Q)]
            la, lb = math.hypot(b[0] - a[0], b[1] - a[1]), math.hypot(c[0] - b[0], c[1] - b[1])
            back = la > 1e-9 and lb > 1e-9 and ((b[0] - a[0]) * (c[0] - b[0]) + (b[1] - a[1]) * (c[1] - b[1])) / (la * lb) < -0.95
            if lb < RING_MIN_M or back:
                del Q[i]
                ch = True
                break
    if len(Q) < 3 or abs(area(Q)) < 1.0:
        return list(R)
    return Q if area(Q) > 0 else Q[::-1]


def _bld_set(rings):
    """v1.76: index the house footprints for the clash checks"""
    BLD_IX.clear()
    for R in rings:
        bx = (min(q[0] for q in R), min(q[1] for q in R), max(q[0] for q in R), max(q[1] for q in R))
        for i in range(int(bx[0] // 20), int(bx[2] // 20) + 1):
            for j in range(int(bx[1] // 20), int(bx[3] // 20) + 1):
                BLD_IX.setdefault((i, j), []).append((bx, R))


NB_RINGS = []                                     # v2.10: node building footprints (survey m) for the tree check


def _bld_clash(c, r):
    """v2.10: True when a circle (centre c, radius r) reaches into a house or a node building"""
    for i in range(int((c[0] - r) // 20), int((c[0] + r) // 20) + 1):
        for j in range(int((c[1] - r) // 20), int((c[1] + r) // 20) + 1):
            for bx, R in BLD_IX.get((i, j), []):
                if bx[0] - r <= c[0] <= bx[2] + r and bx[1] - r <= c[1] <= bx[3] + r and (
                        _inpoly(c, R) or min(_seg_d(c, a, b) for a, b in zip(R, R[1:] + R[:1])) < r):
                    return True
    for R in NB_RINGS:
        if _inpoly(c, R) or min(_seg_d(c, a, b) for a, b in zip(R, R[1:] + R[:1])) < r:
            return True
    return False


def _in_bld(p, pad=0.0):
    """v1.76: True when p is inside a house footprint or within pad of its walls"""
    for bx, R in BLD_IX.get((int(p[0] // 20), int(p[1] // 20)), []):
        if bx[0] - pad <= p[0] <= bx[2] + pad and bx[1] - pad <= p[1] <= bx[3] + pad:
            if _inpoly(p, R) or (pad > 0 and min(_seg_d(p, a, b) for a, b in zip(R, R[1:] + R[:1])) < pad):
                return True
    return False


class _Spread(object):
    """v1.76: placed objects (centre, radius) on a 5 m grid: a new one may not overlap an earlier one"""
    def __init__(self):
        self.g = {}

    def free(self, c, r, skip=None):
        """skip (v2.16aj): the centre of one placed object that does not count (a bench beside its own parasol)"""
        i, j = int(c[0] // 5), int(c[1] // 5)
        for a in range(i - 1, i + 2):
            for b in range(j - 1, j + 2):
                for q, rq in self.g.get((a, b), []):
                    if q is not skip and math.hypot(c[0] - q[0], c[1] - q[1]) < r + rq:
                        return False
        self.g.setdefault((i, j), []).append((c, r))
        return True


LIB_PAR = [u""]                                   # v1.75: the embedded library's parent part ("" = none)
TREE_OBJ = []                                     # v1.45: (kind, centre survey m, ground z, height, crown width)
CLEANUP_FILE = os.path.join(BERGAMA_ROOT, "cached", "bergama_archicad_site", "cleanup_unlabeled.txt")   # v1.45: one-time
PARTS_FILE = os.path.join(BERGAMA_ROOT, "cached", "bergama_archicad_site", "parts.txt")   # v1.45: rebuild switch
PARTS = set()                                     # v1.45: parts to rebuild (empty = all)
PART_G = {}                                       # v1.45: guid -> part (this pass)
OWN_PART = {}                                     # v1.45: guid -> part (from the Element ID)
RAIL_PURGE = True   # v2.11 (v2.10 cold run: 4,958 elements without a BGA ID in every file, all of them Railing-tool
                    # railings of the passes before v1.96, only 2,601 near a balcony of the same file; Aras 24 Nov "the
                    # railings in this building is fucked"): every Railing without a BGA ID is deleted
RAIL_CTR = []                                     # v1.98: plan centre (Archicad m) of every balcony railing this pass
BGRP = {}                                         # v1.45: house index -> [guids] (one group per house)
# v1.46 (Aras 17 Nov 09:57 UTC "build everything and give me something like the unsure areas kind of different layer or
# something and build accordingly that i can check those in archicad"): his masterplan layers whose meaning Claude could
# not confirm are built with the best guess below (MP_SLABS thickness) each on its own "BGA ? unsure" layer
MP_UNSURE = {"yeni": u"new surface 10 cm"}   # v2.16am: masterplan_Latest.svg's own names settle the rest (MasterplanBase
# v1.10 KEY_ALIAS): ev-yol/araba_yolu = road, _hardscape/* (circulation, bina_etrafi) = paving, yesil_alan/* = green   # teras_-_canopy is not unsure: the canopies are built from it (CAN_KEYS)
PART_RULES = tuple((u"masterplan unsure " + k_ + u":", u"unsure_" + k_) for k_ in MP_UNSURE) + (("ground tile", "terrain"), ("ground strips", "terrain"), ("ground view", "terrain"), ("section slots", "seo_ops"), ("bank zones", "terrain"), ("river", "river"), ("water", "river"),
              ("reed", "river"), ("boulders", "river"), ("town ground", "streets"), ("pavements", "streets"),
              ("kerbs", "streets"), ("survey stairs", "stairs"), ("house frame", "structure"), ("flat roofs", "structure"),
              ("walls", "houses"), ("windows", "houses"), ("ground-floor doors", "houses"),   # v1.54: the survey
              ("balcony", "houses"), ("roofs", "houses"),   # houses stay in the site file (v1.52 sent them to "buildings")
              ("tree", "greenery"), ("survey tree", "greenery"),
              ("olive", "greenery"), ("street furniture", "furniture"), ("people", "people"), ("cars", "people"),
              ("canopy", "buildings"), ("node", "buildings"),   # v1.52: our canopies + node buildings: own file
              ("masterplan", "proposal"), ("stepped", "proposal"),   # v1.54: were inside the comment above
              ("seating", "proposal"), ("bank walls", "proposal"), ("new bridge", "proposal"), ("retaining", "proposal"),
              (u"Ulucami", "bridges"), (u"\u00dc\u00e7 Kemer", "bridges"), ("registration", "reg"))
LAYER_NAME = {"terrain": u"BGA Terrain", "river": u"BGA River + water", "streets": u"BGA Streets",
              "stairs": u"BGA Stairs * existing (survey)", "buildings": u"BGA Buildings - envelope",
              "structure": u"BGA Buildings - structure", "greenery": u"BGA Greenery", "furniture": u"BGA Street furniture",
              "people": u"BGA People + cars", "proposal": u"BGA Proposal", "bridges": u"BGA Bridges (existing)",
              "reg": u"BG reg", "other": u"BGA Other"}
LAYER_NAME["buildings"] = u"BGA Proposal - canopies + our buildings"   # v1.52 (in Bergama_buildings.pln)
SEASONS_W = ("winter", "spring", "summer", "autumn")   # v2.10: one water body per season, each on its own layer
WATER_SHOW = "winter"     # v2.10: the season whose water layer is on in new files and in the BGA layer combinations
LAYER_NAME.update(("water_" + s_, u"BGA Water - %d %s" % (i_ + 1, s_)) for i_, s_ in enumerate(SEASONS_W))
PART_RULES = tuple((u"season water " + s_, u"water_" + s_) for s_ in SEASONS_W) + PART_RULES
LAYER_NAME["people_sec"] = u"BGA People (sections + elevations only)"   # v2.16af (Aras 27 Nov 2026 "people we need just in sections and elevations in plan they are not needed"): the people of his symbol layers; hidden in every combination but the section ones
PART_RULES = ((u"symbol people", "people_sec"),) + PART_RULES
SEC_ALL = u"BGA - sections + elevations"            # v2.16af: "BGA - all" + the people layer, for section / elevation views without an own ground
LAYER_NAME["seo_ops"] = u"BGA SEO operators (hidden)"   # v1.56: hidden slabs that only cut (section slots)
LAYER_NAME["houses"] = u"BGA Buildings - envelope"   # v1.54: the survey houses' walls, roofs, windows, doors, balconies
LAYER_NAME.update((u"unsure_" + k_, u"BGA ? unsure - %s (guess: %s)" % (k_, v_)) for k_, v_ in MP_UNSURE.items())   # v1.46
LAYER_JOIN = ("houses", "structure", "buildings")   # v2.16aa: layers whose elements join (intersection group 1)
LAYER_ID = {}


def part_of(what):
    """v1.45: the part (layer, rebuild switch) of an element from the label it was made with"""
    w = (what or u"").lower()
    for k, p in PART_RULES:
        if w.startswith(k.lower()):
            return p
    return "other"


ID_PREFIX = "BGA-"                                # v1.44: Element ID of every element AcBuild makes
EDIT_TOL_M = 0.02                                 # v1.44: a 3D box moved more than this = hand-edited (locked)
EDIT_TOL_OBJ_M = 0.60                             # v2.05: AcBuild's GDL objects (their 3D box shifts between runs): ASSUMED
EDIT_TOL_WALL_M = 0.60                            # v1.79: a wall's box also changes when Archicad trims it at a junction with a
                                                  # remade neighbour (v1.78 locked 548 such walls as "hand-edited")
SURVEY_CACHE = os.path.join(BERGAMA_ROOT, "cached", "bergama_survey", "survey.json")   # v1.44: survey without Rhino
PID = [None]                                      # v1.44: guid of the Element ID property
LOCKED_BB = []                                    # v1.44: (type, plan box) of the hand-edited elements
N_LOCKSKIP = [0]
N_RAFT = [0, 0.0]                                 # v1.44: rafts made, deepest raft below the floor (m)
N_TINONLY = [0]                                   # v1.44: ground tiles filled from the triangulation only
LINK_T = set()                                    # v1.44: targets of the solid element operations made this pass
TYPE_OF = {"CreateObjects": "Object", "CreateSlabs": "Slab", "CreateWalls": "Wall", "CreateMeshes": "Mesh", "CreateColumns": "Column",
           "CreateBeams": "Beam", "CreateRoofs": "Roof", "CreateWindows": "Window", "CreateDoors": "Door",
           "CreateMorphs": "Morph", "CreateStairs": "Stair", "CreateLamps": "Lamp"}
ONE_GROUND = True                                 # v1.31: one terrain mesh (no per-cut / river meshes)


RET_MIN_M, RET_T_M, RET_FOOT_M, RET_SEG_M = 0.60, 0.30, 0.50, 4.0   # v1.27: retaining walls (threshold ASSUMED)


FLAT_ROOF_DEG = 2.0   # v1.28: fall of a "flat" roof built with the Roof tool (design intent)
COL_HALL_F, COL_DUP_F = 0.10, 0.50   # v1.28: footprint overlap shares that count as a collision (design rule)


def _overlap_frac(A, B, bxA, n=10):
    """v1.28: share of footprint A (sampled on an n x n grid in its box) that lies inside footprint B"""
    x0, y0, x1, y1 = bxA
    tot = hit = 0
    for i in range(n):
        for j in range(n):
            p = (x0 + (i + 0.5) * (x1 - x0) / n, y0 + (j + 0.5) * (y1 - y0) / n)
            if _inpoly(p, A):
                tot += 1
                hit += _inpoly(p, B)
    return float(hit) / tot if tot else 0.0


def _reg_ops(gs, data):
    """v1.27: remember the slabs made from data (guids gs) as operators that cut the terrain"""
    for g, d in zip(gs, data):
        if g:
            SEO_OPS.append((g, [(q["x"], q["y"]) for q in d.get("polygonCoordinates", [])], d.get("level")))
    return gs


CANOPY_REC = []                                   # per canopy: outline + heights, written to acbuild.json (SectionsAC colours)


def _dp(P, tol):
    """Douglas-Peucker on an open polyline"""
    if len(P) < 3:
        return list(P)
    a, b = P[0], P[-1]
    L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1e-9
    d = [abs((b[0] - a[0]) * (a[1] - p[1]) - (a[0] - p[0]) * (b[1] - a[1])) / L for p in P]
    i = max(range(1, len(P) - 1), key=lambda j: d[j])
    if d[i] <= tol:
        return [a, b]
    return _dp(P[:i + 1], tol)[:-1] + _dp(P[i:], tol)


def _clip(P, u, t0, t1):
    """polygon P clipped to t0 <= p.u <= t1 (Sutherland-Hodgman, two half-planes)"""
    for sgn, t in ((1.0, t0), (-1.0, -t1)):
        Q = []
        for i in range(len(P)):
            a, b = P[i - 1], P[i]
            fa = sgn * (a[0] * u[0] + a[1] * u[1]) - t
            fb = sgn * (b[0] * u[0] + b[1] * u[1]) - t
            if fa >= 0:
                Q.append(a)
            if (fa >= 0) != (fb >= 0):
                f = fa / (fa - fb)
                Q.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
        P = Q
        if len(P) < 3:
            return []
    return P


def _inpoly(p, P):
    c = False
    for a, b in zip(P, P[1:] + P[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < a[0] + (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]):
            c = not c
    return c


CAN_WELD_M = 0.15       # v2.16ah: m, corners of two of his canopy outlines drawn this close are one corner (as NR_OUT_TOL)


def canopy_groups(log):
    """v1.13 (Aras 15 Nov 16:31 UTC "Make canopies top view match with masterplan"): one canopy per FILLED ring of his
    kanopi layer (MasterplanBase cache), the ring itself as the outline (no hull, no merging); his fold lines and
    facet edges inside it (unfilled rings, lines) kept with it: their ends on the outline become fold points.
    Returns [(outline ring, [fold points on the outline])]"""
    mp = os.path.join(BERGAMA_ROOT, "cached", "bergama_masterplanbase", "masterplan.json")
    if not os.path.isfile(mp):
        log.append(u"FLAG canopies: %s missing (press MasterplanBase): no canopies built" % mp)
        return []
    J = _mp_json()                                        # v2.16: read once per run
    outl, inner = [], []
    for key, pieces in J.get("layers", {}).items():
        if key.split("/")[-1] not in CAN_KEYS:
            continue
        for p in pieces:
            q = [tuple(v) for v in p[4]]
            if p[0] == "r" and p[1] and len(q) >= 3 and abs(area(q)) >= 20.0:
                outl.append(q)
            elif p[0] in ("r", "l") and len(q) >= 2:
                inner.append(q)
    outl.sort(key=lambda R: -abs(area(R)))
    keep = []
    for R in outl:                                         # a filled ring inside a bigger one is a part of it
        if not any(all(_inpoly(v, K) for v in R[::max(1, len(R) // 8)]) for K in keep):
            keep.append(R)
    out = []
    for R in keep:
        H = clean(R[:-1] if R[0] == R[-1] else R)
        if area(H) < 0:
            H = H[::-1]
        folds = []
        for L in inner:
            for v in (L[0], L[-1]) + tuple(L[1:-1]):
                d = min(_seg_d(v, a, b) for a, b in zip(H, H[1:] + H[:1]))
                if d <= 0.6:
                    folds.append(v)
        out.append((H, folds))
    n_w = 0
    for k_ in range(1, len(out)):                         # v2.16ah (masterplan cache, 27 Nov 2026: two of his canopy
        H = out[k_][0]                                    # triangles share an edge whose ends he drew 9 cm apart, so
        for i_, v in enumerate(H):                        # the two lay 0.09 m in each other along 11.8 m and their
            for H0, _f in out[:k_]:                       # decks overlapped): a corner within CAN_WELD_M of a corner
                q = min(H0, key=lambda p_: math.hypot(p_[0] - v[0], p_[1] - v[1]))   # of a bigger outline IS that corner
                d_ = math.hypot(q[0] - v[0], q[1] - v[1])
                if 1e-9 < d_ <= CAN_WELD_M:
                    H[i_] = tuple(q[:2]) + tuple(v[2:])
                    n_w += 1
                    break
    log.append(u"canopies: %d outlines = his filled kanopi rings as drawn (%d inner fold / facet lines); v2.16ah: %d "
               u"corner(s) drawn within %.2f m of a neighbouring canopy's corner put on it (one shared edge)" % (
                   len(out), len(inner), n_w, CAN_WELD_M))
    return out


TILE_RETRY = {}          # v2.13ab: refused ground tiles made at the retry step named
TILE_BAD = []            # v2.13ae: refused ground tiles described for the log
TILE_DUMP = []           # v2.13ae: refused ground tiles as sent (written to cached\bergama_refused_tiles_<file>.json)
MESH_DUMP = []           # v2.16ac: every mesh refused on its FIRST try, as sent (cached\bergama_refused_first_<file>.json)


def _mesh_as_sent(m):
    """v2.16ac: a mesh request as _create sends it (own "_" keys out, doubled outline points out), for MESH_DUMP"""
    d = dict((k, v) for k, v in m.items() if not str(k).startswith("_"))
    _mesh_clean(d)                                        # v2.16ad: the same cleaning as _create
    return json.loads(json.dumps(d))


def _outline_clean(pc, tol=0.03):
    """v2.13ae: an outline with points closer than tol (m) to the last kept one merged (the first kept)"""
    out_ = []
    for c in pc:
        if out_ and math.hypot(c["x"] - out_[-1]["x"], c["y"] - out_[-1]["y"]) < tol:
            continue
        out_.append(c)
    while len(out_) > 3 and math.hypot(out_[0]["x"] - out_[-1]["x"], out_[0]["y"] - out_[-1]["y"]) < tol:
        out_.pop()
    return out_


def _outline_turns(pc):
    """v2.13ae: the outline points where it turns in plan (a square tile: its 4 corners)"""
    n_ = len(pc)
    out_ = []
    for k_ in range(n_):
        a_, b_, c_ = pc[k_ - 1], pc[k_], pc[(k_ + 1) % n_]
        ux, uy = b_["x"] - a_["x"], b_["y"] - a_["y"]
        vx, vy = c_["x"] - b_["x"], c_["y"] - b_["y"]
        lu, lv = math.hypot(ux, uy), math.hypot(vx, vy)
        if lu < 1e-9 or lv < 1e-9:
            continue
        if abs(ux * vy - uy * vx) / (lu * lv) > 0.02:
            out_.append(b_)
    return out_
TILE_LIFT = [0, 0.0]     # v2.13ad: ground tiles whose level was lowered, the most (m)


def _mesh_lift(m, sub=None):
    """v2.13ad: a ground tile whose lowest height (relative to its level) falls under MESH_MIN_REL_M (the cover and reed
    bed lowering, up to 2.4 m, took points under the level: Archicad refused 8 tiles, 12,200 m2 of holes, one with a
    JSON-schema error) gets its level lowered so every height stays MESH_MIN_REL_M over it; the surface is unchanged.
    Returns (mesh, sub) as new copies when lifted (the shared height lists stay as they were), else unchanged"""
    zs_ = [c.get("z") for c in m.get("polygonCoordinates", [])]
    for s_ in (m.get("sublines") or []) + (sub or []):
        zs_ += [c.get("z") for c in s_.get("coordinates", [])]
    zs_ = [z for z in zs_ if isinstance(z, (int, float)) and math.isfinite(z)]
    if not zs_ or min(zs_) >= MESH_MIN_REL_M:
        return m, sub
    d_ = round(MESH_MIN_REL_M - min(zs_), 3)
    up_ = lambda c: dict(c, z=round(c["z"] + d_, 3)) if isinstance(c.get("z"), (int, float)) else dict(c)
    sl_ = lambda L: [dict(s_, coordinates=[up_(c) for c in s_.get("coordinates", [])]) for s_ in L]
    m2 = dict(m, level=round(m["level"] - d_, 3), polygonCoordinates=[up_(c) for c in m.get("polygonCoordinates", [])],
              sublines=sl_(m.get("sublines") or []))
    TILE_LIFT[0] += 1
    TILE_LIFT[1] = max(TILE_LIFT[1], d_)
    return m2, (sl_(sub) if sub is not None else None)


MESH_MIN_REL_M = 0.5     # v2.13ad: m, the lowest ground height over its mesh's level


def _mesh_clean_subs(m):
    """v2.13ab: a refused ground tile's inner heights cleaned: finite z only, none within 2 cm of another or of the
    outline, none outside it (Archicad refused tiles with such points; one with a JSON-schema error, a NaN z)"""
    pc_ = m.get("polygonCoordinates", [])
    zf_ = [c.get("z") for c in pc_ if isinstance(c.get("z"), (int, float)) and math.isfinite(c["z"])]
    for c in pc_:                                         # a missing / NaN outline height: the outline's mean
        if not (isinstance(c.get("z"), (int, float)) and math.isfinite(c["z"])) and zf_:
            c["z"] = round(sum(zf_) / len(zf_), 3)
    P_ = [(c["x"], c["y"]) for c in pc_]
    out_, seen_ = [], set()
    for s_ in m.get("sublines") or []:
        cs_ = []
        for c in s_.get("coordinates", []):
            try:
                x_, y_, z_ = float(c["x"]), float(c["y"]), float(c["z"])
            except Exception:
                continue
            if not all(math.isfinite(v) for v in (x_, y_, z_)):
                continue
            k_ = (int(round(x_ / 0.02)), int(round(y_ / 0.02)))
            if k_ in seen_ or not _inpoly((x_, y_), P_):
                continue
            if min(_seg_d((x_, y_), a_, b_) for a_, b_ in zip(P_, P_[1:] + P_[:1])) < 0.02:
                continue
            seen_.add(k_)
            cs_.append(dict(c, x=x_, y=y_, z=z_))
        if cs_:
            out_.append({"coordinates": cs_})
    return out_


def _seg_d(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L2 = dx * dx + dy * dy
    f = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L2))
    return math.hypot(p[0] - a[0] - f * dx, p[1] - a[1] - f * dy)


def _with_folds(H, folds, tol=0.6):
    """the outline (CCW) simplified to CAN_OUT_TOL, his fold ends inserted as vertices where they meet it"""
    R = _dp(H + [H[0]], CAN_OUT_TOL)[:-1] if len(H) > 4 else list(H)
    for v in folds:
        k = min(range(len(R)), key=lambda i: _seg_d(v, R[i], R[(i + 1) % len(R)]))
        a, b = R[k], R[(k + 1) % len(R)]
        if _seg_d(v, a, b) > tol or min(math.hypot(v[0] - q[0], v[1] - q[1]) for q in (a, b)) < 1.0:
            continue
        dx, dy = b[0] - a[0], b[1] - a[1]
        f = max(0.0, min(1.0, ((v[0] - a[0]) * dx + (v[1] - a[1]) * dy) / (dx * dx + dy * dy)))
        R.insert(k + 1, (a[0] + f * dx, a[1] + f * dy))
    return R


def _ears(R):
    """ear clipping of a simple CCW ring -> triangles (index triples); each step takes the ear with the widest
    smallest angle (no slivers), so a long strip folds across in zigzag triangles"""
    idx = list(range(len(R)))
    tris = []

    def ang(a, b, c):
        u, v = (a[0] - b[0], a[1] - b[1]), (c[0] - b[0], c[1] - b[1])
        n = math.hypot(*u) * math.hypot(*v)
        return math.acos(max(-1.0, min(1.0, (u[0] * v[0] + u[1] * v[1]) / n))) if n > 1e-12 else 0.0
    while len(idx) > 3:
        best = None
        for j in range(len(idx)):
            i0, i1, i2 = idx[j - 1], idx[j], idx[(j + 1) % len(idx)]
            a, b, c = R[i0], R[i1], R[i2]
            if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) <= 1e-9:
                continue
            if any(_inpoly(R[k], [a, b, c]) for k in idx if k not in (i0, i1, i2)):
                continue
            q = min(ang(c, a, b), ang(a, b, c), ang(b, c, a))
            if best is None or q > best[0]:
                best = (q, j)
        if best is None:
            break
        j = best[1]
        tris.append((idx[j - 1], idx[j], idx[(j + 1) % len(idx)]))
        idx.pop(j)
    if len(idx) == 3:
        tris.append(tuple(idx))
    return tris


CAN_MAX_DEG = 8.0      # v1.26 (Aras 20:06 "dont do these kinda extereme angles keep it minimal"): steepest facet edge, deg (design intent)
CAN_SLAT_SP, CAN_SLAT_W, CAN_SLAT_H = 0.6, 0.05, 0.15   # v1.25: louvre slats every 0.6 m, 50 x 150 mm timber (design intent)
CAN_MIN_FACET = 0.05                              # v2.16: m2, a smaller facet is a sliver of the outline: no roof piece
CAN_FR_W, CAN_FR_H = 0.16, 0.30                   # v2.16: steel frame member on every facet edge (ASSUMED size)
CAN_TRUNK_W, CAN_ARM_W = 0.35, 0.22               # v2.16: round Y trunk, square arm (ASSUMED sizes)
CAN_PLATE_W, CAN_PLATE_T = 0.6, 0.03              # v2.16: steel base plate under every trunk (ASSUMED size)
CAN_PLATE_CLR = CAN_PLATE_W * 0.7072 + 0.05       # v2.16ai: m, a deck cut stays this far from a column (half the plate's diagonal + 5 cm)
CAN_PIER_W, CAN_PIER_D = 0.6, 0.8                 # v2.16: concrete pier under a trunk with no deck (ASSUMED size)
CAN_ROOM_GAP, CAN_ROOM_T = 0.05, 0.20             # v2.16: gap under the frame, roof slab of a glazed room (ASSUMED)


def _facet_roof(P, Z, axis):
    """v1.25: a triangle facet (plan points P, heights Z) as one single-plane Archicad roof: (pivot beg, pivot end,
    pivot height, slope angle rad, uphill unit vector, horizontal unit vector)"""
    (x1, y1), (x2, y2), (x3, y3) = P
    z1, z2, z3 = Z
    det = (x2 - x1) * (y3 - y1) - (x3 - x1) * (y2 - y1)
    if abs(det) < 1e-9:
        return None
    a = ((z2 - z1) * (y3 - y1) - (z3 - z1) * (y2 - y1)) / det
    b = ((x2 - x1) * (z3 - z1) - (x3 - x1) * (z2 - z1)) / det
    gl = math.hypot(a, b)
    if gl < 1e-4:                                     # flat facet: a minimal slope along the canopy axis
        gx, gy, ang = axis[0], axis[1], 1e-3
    else:
        gx, gy, ang = a / gl, b / gl, math.atan(gl)
    d = (gy, -gx)                                     # pivot direction: the plane rises on its left (Tapir)
    k = min(range(3), key=lambda i: Z[i])             # the pivot line through the lowest corner
    p0 = P[k]
    zp = Z[k]
    if gl < 1e-4:                                     # v2.16ac: a flat facet: the pivot through its middle, so the
        p0 = (sum(q[0] for q in P) / 3.0, sum(q[1] for q in P) / 3.0)   # minimal slope lifts one half and lowers the
        zp = sum(Z) / 3.0                             # other by the same little (a 30 m facet hung 3.2 cm low at its
        #                                               far end with the pivot at one corner, Desktop check 27 Nov)
    ts_ = [(q[0] - p0[0]) * d[0] + (q[1] - p0[1]) * d[1] for q in P]   # v2.16: the pivot only as long as the facet
    t0_, t1_ = min(ts_), max(ts_)                     # (probe D: a roof's 3D box spans its pivot line; was 10 m)
    if t1_ - t0_ < 0.1:
        t1_ = t0_ + 0.1
    return ((p0[0] + d[0] * t0_, p0[1] + d[1] * t0_), (p0[0] + d[0] * t1_, p0[1] + d[1] * t1_), zp, ang, (gx, gy), d)


def _slats(P, Z, fr, sp):
    """v1.25: horizontal louvre slats under a facet: [(plan a, plan b, z)] every sp m (plan) up the slope"""
    p0, _p1, zk, ang, g, d = fr
    up = [(q[0] - p0[0]) * g[0] + (q[1] - p0[1]) * g[1] for q in P]
    out = []
    t = sp / 2.0
    while t < max(up) - 1e-6:
        pts = []
        for i in range(3):
            a, b = P[i], P[(i + 1) % 3]
            ua, ub = up[i], up[(i + 1) % 3]
            if (ua - t) * (ub - t) < 0:
                f = (t - ua) / (ub - ua)
                pts.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
        if len(pts) == 2 and math.hypot(pts[0][0] - pts[1][0], pts[0][1] - pts[1][1]) > 0.3:
            out.append((pts[0], pts[1], zk + t * math.tan(ang)))
        t += sp
    return out


def build_canopies(ac, miss, log, rects, inside, tin, ox, oy, z0, xy, q500_at, wet_at):
    """v1.13 (Aras 15 Nov 16:31-16:32 UTC "Make canopies top view match with masterplan", "Get structrual idea from the
    photo i have sent you and invent from there"): each canopy is built ON his drawn outline, so its top view is the
    masterplan's: the outline (simplified CAN_OUT_TOL m) with his fold ends on it is cut into triangle facets (ear
    clipping, widest angles), the vertices alternate low / high round the outline, so the skin folds across the
    strip like his reference; the structure follows that shape, no fixed bay: a Y steel column under every low
    vertex, CAN_COL_IN m inside the outline (none closer than CAN_COL_MIN m to another; a high vertex farther than
    CAN_COL_MAX m from every column gets one too), its two arms reaching toward the neighbouring outline vertices; the
    timber louvre layer under the same facets; stone plinth + timber deck = the outline cut into bays between the
    columns along the canopy's long axis (stepping with the ground); a glazed room in every other bay where the floor
    is >= Q500 + 0.60 and the room fits inside the outline, a timber planter in the others. Heights: low vertex
    underside >= deck + 2.30 (DfT) and >= Q500 + 0.60 (EA); high vertex + CAN_RISE_M (ASSUMED). Returns the new
    element guids."""
    made = []
    roofs, trunks, arms, plinths, walls, rooms, planters = [], [], [], [], [], [], []
    roofs_r, roofs_m, slats = [], [], []                                    # v1.25: Roof-tool facets, Beam-tool louvres
    frame, plates, piers, room_roofs = [], [], [], []                       # v2.16: steel frame, base plates, piers
    n_x = dict(tiny=0, low=0)                                               # v2.16: slivers left out, columns too low
    n_c = 0
    n_dev = []
    for H0, folds in canopy_groups(log):
        if not any(inside(q, r) for q in H0 for r in rects):
            continue
        H = _with_folds(H0, folds)
        if len(H) < 3:
            continue
        n_c += 1
        n_dev.append(max(min(_seg_d(p, a, b) for a, b in zip(H, H[1:] + H[:1])) for p in H0))
        cx, cy = sum(p[0] for p in H) / len(H), sum(p[1] for p in H) / len(H)
        sxx = sum((p[0] - cx) ** 2 for p in H); syy = sum((p[1] - cy) ** 2 for p in H)
        sxy = sum((p[0] - cx) * (p[1] - cy) for p in H)
        ang = 0.5 * math.atan2(2 * sxy, sxx - syy)
        u = (math.cos(ang), math.sin(ang))
        v = (-u[1], u[0])
        T = lambda p: (p[0] - cx) * u[0] + (p[1] - cy) * u[1]
        W = lambda p: (p[0] - cx) * v[0] + (p[1] - cy) * v[1]
        q5 = q500_at(cx, cy)
        gz = [tin.z(p[0] - ox, p[1] - oy) for p in H]
        gs = [g for g in gz if g is not None]
        if not gs:
            log.append(u"canopy %d: no survey ground under it: left out" % n_c)
            continue
        gz = [g if g is not None else min(gs) for g in gz]
        floor0 = lambda g: g + CAN_PLINTH_M + CAN_DECK_M
        low = [max(floor0(g) + CAN_CLEAR_M, (q5 + CAN_Q500_M) if q5 is not None else -1e9) + CAN_LOUVRE_M + CAN_T
               for g in gz]                                    # skin top at a low vertex
        hi_ = [k % 2 == 1 for k in range(len(H))]
        if len(H) % 2 == 1:
            hi_[-1] = False                                    # odd count: two low vertices meet at the start
        zv = [low[k] + (CAN_RISE_M if hi_[k] else 0.0) for k in range(len(H))]
        tris = list(_ears(H))
        tmax = math.tan(math.radians(CAN_MAX_DEG))      # v1.26 (Aras 20:06 "keep it minimal"): no facet edge steeper
        for _it in range(60):                           # than CAN_MAX_DEG; only raised, so every clearance holds
            ch = False
            for t3 in tris:
                for i_, j_ in ((t3[0], t3[1]), (t3[1], t3[2]), (t3[2], t3[0])):
                    dd = math.hypot(H[i_][0] - H[j_][0], H[i_][1] - H[j_][1]) * tmax
                    for a_, b_ in ((i_, j_), (j_, i_)):
                        if zv[a_] < zv[b_] - dd - 1e-4:
                            zv[a_] = zv[b_] - dd
                            ch = True
            if not ch:
                break
        try:
            _whole_add(H0)                               # v2.11ab: a canopy stays whole in one file
        except Exception:
            pass
        CANOPY_REC.append(dict(ring=[[round(p[0], 2), round(p[1], 2)] for p in H0], ground=round(min(gs), 3),
                               floor=round(min(floor0(g) for g in gz), 3),
                               under=round(min(low) - CAN_T - CAN_LOUVRE_M, 3), top=round(max(zv), 3)))
        # v2.16 (Aras 26 Nov 20:09-20:20 UTC "beams were not touching to canopy top cover also they werent touching to
        # columns or other beams", "foundation ... connects the columns really"; his reference axonometric of 15 Nov
        # 09:52: roof skin / timber louvres / steel frame / Y columns / deck): ONE point set per canopy, each layer
        # resting on the one under it: skin underside = louvre tops; louvre bottoms = steel frame top, a frame member on
        # EVERY facet edge (members meet at the facet corners); Y arms end inside the frame members; trunks stand on a
        # steel base plate on the deck (on a concrete pier where there is no deck). Sizes ASSUMED.
        zu = [z_ - CAN_T for z_ in zv]                             # skin underside at each corner
        zf = [z_ - CAN_SLAT_H for z_ in zu]                        # frame top at each corner (louvres rest on it)
        fedge = {}
        for t3 in tris:
            P3 = [H[k] for k in t3]
            if abs(area(P3)) < CAN_MIN_FACET:
                n_x["tiny"] += 1
                continue
            for i_, j_ in ((t3[0], t3[1]), (t3[1], t3[2]), (t3[2], t3[0])):
                fedge[(min(i_, j_), max(i_, j_))] = True
            roofs.append(dict(level=0.0, polygonCoordinates=[dict(xy(H[k]), z=round(zv[k] - z0, 3)) for k in t3]))
            Zs_ = [zu[k] for k in t3]
            fr = _facet_roof(P3, Zs_, u)                        # the facet's underside plane
            if fr:
                roofs_r.append(_roof(xy, z0, P3, Zs_, fr, CAN_T))
                roofs_m.append(roofs[-1])
                for a_, b_, zs_ in _slats(P3, Zs_, fr, CAN_SLAT_SP):   # horizontal louvres: top on the skin
                    slats.append(_beam(xy, z0, a_, b_, zs_, zs_, CAN_SLAT_W, CAN_SLAT_H))   # underside, ends on two
        for (i_, j_) in sorted(fedge):                          # frame members; the steel frame: one member per facet
            a_, b_ = H[i_], H[j_]                               # edge, top on the louvre bottoms, corner to corner
            if math.hypot(b_[0] - a_[0], b_[1] - a_[1]) < 0.05:
                continue
            frame.append(_beam(xy, z0, a_, b_, zf[i_], zf[j_], CAN_FR_W, CAN_FR_H))

        def frame_top(p):
            """v2.16: the frame top right above plan point p (the skin underside plane there - louvre depth)"""
            best_ = None
            for t3 in tris:
                P3 = [H[k] for k in t3]
                d_ = (P3[1][1] - P3[2][1]) * (P3[0][0] - P3[2][0]) + (P3[2][0] - P3[1][0]) * (P3[0][1] - P3[2][1])
                if abs(d_) < 1e-9:
                    continue
                l1 = ((P3[1][1] - P3[2][1]) * (p[0] - P3[2][0]) + (P3[2][0] - P3[1][0]) * (p[1] - P3[2][1])) / d_
                l2 = ((P3[2][1] - P3[0][1]) * (p[0] - P3[2][0]) + (P3[0][0] - P3[2][0]) * (p[1] - P3[2][1])) / d_
                l3 = 1.0 - l1 - l2
                z_ = l1 * zf[t3[0]] + l2 * zf[t3[1]] + l3 * zf[t3[2]]
                out_ = -min(l1, l2, l3)                          # 0 or less: inside this facet
                if best_ is None or out_ < best_[0]:
                    best_ = (out_, z_)
                if out_ <= 1e-9:
                    break
            return best_[1] if best_ else None
        # the column places: under the low vertices, pulled inside; then under high vertices left too far from any
        cols = []
        dir_ = {}                                               # corner -> the direction its column is pulled in (v2.16ai)

        def pull_in(k):
            a, b, c = H[k - 1], H[k], H[(k + 1) % len(H)]
            n1 = (-(b[1] - a[1]), b[0] - a[0]); n2 = (-(c[1] - b[1]), c[0] - b[0])   # inward normals (CCW ring)
            l1, l2 = math.hypot(*n1) or 1.0, math.hypot(*n2) or 1.0
            d = (n1[0] / l1 + n2[0] / l2, n1[1] / l1 + n2[1] / l2)
            ld = math.hypot(*d)
            if ld < 1e-6:
                return None
            dir_[k] = (d[0] / ld, d[1] / ld)
            p = (b[0] + d[0] / ld * CAN_COL_IN, b[1] + d[1] / ld * CAN_COL_IN)
            return p if _inpoly(p, H) else None
        for want_hi in (False, True):
            for k in range(len(H)):
                if hi_[k] != want_hi:
                    continue
                p = pull_in(k)
                if p is None:
                    continue
                dmin = min([math.hypot(p[0] - c[1][0], p[1] - c[1][1]) for c in cols] or [1e9])
                if (not want_hi and dmin >= CAN_COL_MIN) or (want_hi and dmin > CAN_COL_MAX):
                    cols.append((k, p))
        # bays between the column lines along the long axis: plinth + deck = the outline cut there (the columns step
        # off these lines afterwards, v2.16ai below)
        ts = sorted(T(p) for _k, p in cols)
        cuts = []
        for t in ts:
            if not cuts or t - cuts[-1] >= 3.0:
                cuts.append(t)
        ta, tb = min(T(p) for p in H), max(T(p) for p in H)
        edges = [ta - 1.0] + [t for t in cuts if ta + 2.0 < t < tb - 2.0] + [tb + 1.0]
        HT = [(T(p), W(p)) for p in H]
        bays = []                                               # (ring, deck top) of every dry bay
        for b_ in range(len(edges) - 1):
            poly = _clip(HT, (1.0, 0.0), edges[b_], edges[b_ + 1])
            if len(poly) < 3:
                continue
            ring = [(cx + u[0] * t_ + v[0] * w_, cy + u[1] * t_ + v[1] * w_) for t_, w_ in poly]
            if area(ring) < 0:
                ring = ring[::-1]
            bx, by = sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring)
            gb = [tin.z(p[0] - ox, p[1] - oy) for p in ring]
            g = max([x for x in gb if x is not None] or gs)
            if wet_at(bx, by, g):
                continue                                       # in the water: no deck (Sections: plinth only where dry)
            pc = [xy(p) for p in clean(ring)]
            if len(pc) < 3:
                continue
            fl = floor0(g)
            bays.append((ring, fl))
            plinths.append(dict(level=round(fl - z0, 3), polygonCoordinates=pc,   # v1.73: one composite slab
                                **(_ccomp("floor_canopy", CAN_PLINTH_M + 0.5 + CAN_DECK_M) if "floor_canopy" in COMP_ID
                                   else dict(thickness=CAN_PLINTH_M + 0.5 + CAN_DECK_M, _mat="terrace_stone"))))
            t0_, t1_ = max(edges[b_], ta), min(edges[b_ + 1], tb)
            tm, wm = T((bx, by)), W((bx, by))
            P_ = lambda t, w: (cx + u[0] * t + v[0] * w, cy + u[1] * t + v[1] * w)
            hw = 0.0
            for s_ in (2.0, 1.6, 1.2, 0.8):                    # the widest room / planter that fits inside
                C4 = [P_(tm - 0.3 * (t1_ - t0_), wm - s_), P_(tm + 0.3 * (t1_ - t0_), wm - s_),
                      P_(tm + 0.3 * (t1_ - t0_), wm + s_), P_(tm - 0.3 * (t1_ - t0_), wm + s_)]
                if all(_inpoly(c, H) for c in C4):
                    hw = s_
                    break
            ft_ = [frame_top(c) for c in C4] if hw else []
            under_b = (min(ft_) if ft_ and None not in ft_ else min(zf)) - CAN_FR_H - CAN_ROOM_GAP   # under the frame
            if b_ % 2 == 0 and q5 is not None and fl >= q5 + CAN_Q500_M and t1_ - t0_ > 4.0 and hw >= 1.6:
                hr_ = under_b - CAN_ROOM_T - fl                # glazed room: every other bay, above Q500 + 0.60; its
                for a, c in zip(C4, C4[1:] + C4[:1]):          # own roof slab on its walls (v2.16)
                    walls.append(dict(begCoordinate=xy(a), endCoordinate=xy(c), zCoordinate=round(fl - z0, 3),
                                      height=round(hr_, 3), thickness=0.08, referenceLineLocation="Center",
                                      _zz=(round(fl - z0, 3), round(fl + hr_ - z0, 3))))
                    rooms.append((math.hypot(c[0] - a[0], c[1] - a[1]), hr_))
                room_roofs.append(dict(level=round(under_b - z0, 3), thickness=CAN_ROOM_T,
                                       polygonCoordinates=[xy(p) for p in C4],
                                       _zz=(round(under_b - CAN_ROOM_T - z0, 3), round(under_b - z0, 3))))
            elif hw >= 0.8:                                    # timber planter in the open bay, on the deck
                L_p = min(CAN_PLANTER_M, 0.4 * (t1_ - t0_))
                C4 = [P_(tm - L_p / 2, wm - 0.5), P_(tm + L_p / 2, wm - 0.5), P_(tm + L_p / 2, wm + 0.5), P_(tm - L_p / 2, wm + 0.5)]
                if all(_inpoly(c, H) for c in C4):
                    planters.append(dict(level=round(fl + 0.6 - z0, 3), thickness=0.6, polygonCoordinates=[xy(p) for p in C4],
                                         _zz=(round(fl - z0, 3), round(fl + 0.6 - z0, 3))))
        # v2.16ai (Desktop 27 Nov 2026: 20 of 28 base plates lay over two decks, 16 of them 3 cm and more into the
        # higher one, because the column lines ARE the deck cut lines; 19 reached past the deck edge because the
        # column stood 1.20 m from a corner of 24 to 32 degrees, 0.06 to 0.33 m from the outline). The decks, rooms
        # and planters stay as they are; each COLUMN takes the nearest place where its whole plate stands on one
        # deck inside the outline: CAN_PLATE_CLR beside the cut line it stood on (the lower deck of the two first),
        # or the nearest place clear of the outline at a sharp corner. No such place within 3.6 m: no column
        cl_ = edges[1:-1]

        def _deck(p):
            return next((fl_ for R_, fl_ in bays if _inpoly(p, R_)), None)

        def _fits(p):
            return (_inpoly(p, H) and all(abs(T(p) - c_) >= CAN_PLATE_CLR - 1e-6 for c_ in cl_)
                    and min(_seg_d(p, H[i_ - 1], H[i_]) for i_ in range(len(H))) >= CAN_PLATE_CLR)
        cols0, cols = cols, []
        ang_ = [math.radians(10.0 * i_) for i_ in range(36)]
        for k, p0 in cols0:                                     # the nearest place: rings of 0.1 m round the old one,
            best = None                                         # every 10 degrees from the long axis and along its
            for r_ in [0.0, CAN_PLATE_CLR + 0.001] + [0.1 * i_ for i_ in range(5, 37)]:   # own corner line
                cand = [(p0[0] + r_ * (u[0] * math.cos(a_) + v[0] * math.sin(a_)),
                         p0[1] + r_ * (u[1] * math.cos(a_) + v[1] * math.sin(a_))) for a_ in (ang_ if r_ else ang_[:1])]
                cand.append((p0[0] + dir_[k][0] * r_, p0[1] + dir_[k][1] * r_))
                cand = [c_ for c_ in cand if _fits(c_)]
                if cand:
                    best = min(cand, key=lambda c_: (_deck(c_) is None, _deck(c_) or 0.0))
                    break
            if best is None:
                n_x["nofit"] = n_x.get("nofit", 0) + 1
                continue
            mv_ = math.hypot(best[0] - p0[0], best[1] - p0[1])
            if mv_ > 1e-6:
                n_x["moved"] = n_x.get("moved", 0) + 1
                n_x["far"] = max(n_x.get("far", 0.0), mv_)
            cols.append((k, best))
        # Y columns: base plate on the deck of its bay (or a concrete pier in the ground), trunk to the fork, two arms
        # ending inside the frame members of the two outline edges at its corner
        for k, base in cols:
            bay_ = next((fl_ for R_, fl_ in bays if _inpoly(base, R_)), None)
            if bay_ is None:                                   # no deck here: a concrete pier, its top 0.25 m above
                g = tin.z(base[0] - ox, base[1] - oy)          # the ground (ASSUMED), its foot CAN_PIER_D below
                g = gz[k] if g is None else g
                top0 = g + 0.25
            else:
                top0 = bay_
            top_ = frame_top(base)
            if top_ is None:
                continue
            fb_ = top_ - CAN_FR_H                              # frame bottom above the column
            if fb_ - top0 < 1.5:
                n_x["low"] += 1
                continue
            if bay_ is None:
                piers.append(dict(coordinates=dict(xy(base), z=round(top0 - 0.25 - CAN_PIER_D - z0, 3)),
                                  height=round(CAN_PIER_D + 0.25, 3), circleBased=False, width=CAN_PIER_W,
                                  depth=CAN_PIER_W, _zz=(round(top0 - 0.25 - CAN_PIER_D - z0, 3), round(top0 - z0, 3))))
            plates.append(dict(level=round(top0 + CAN_PLATE_T - z0, 3), thickness=CAN_PLATE_T, polygonCoordinates=[
                xy((base[0] + sx_ * CAN_PLATE_W / 2.0, base[1] + sy_ * CAN_PLATE_W / 2.0))
                for sx_, sy_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                _zz=(round(top0 - z0, 3), round(top0 + CAN_PLATE_T - z0, 3))))
            zb_ = top0 + CAN_PLATE_T
            fork = zb_ + CAN_Y_FORK * (fb_ - zb_)
            trunks.append(dict(coordinates=dict(xy(base), z=round(zb_ - z0, 3)), height=round(fork - zb_, 3),
                               circleBased=True, width=CAN_TRUNK_W, _zz=(round(zb_ - z0, 3), round(fork - z0, 3))))
            na_ = len(arms)
            for j_ in ((k - 1) % len(H), (k + 1) % len(H)):    # each arm ends ON the outline edge at its corner
                dx, dy = H[j_][0] - H[k][0], H[j_][1] - H[k][1]
                L = math.hypot(dx, dy)
                if L < 0.5:
                    continue
                # v2.16ai (dry check 27 Nov 2026: 4 columns moved 0.8 to 1.3 m in along a 23 to 25 degree corner
                # stood level with their own arm ends, 0.49 to 0.55 m away: a trunk with no arm): the arm keeps its
                # reach past the COLUMN: its end lies CAN_Y_ARM_M - CAN_COL_IN beyond the column's foot on the edge,
                # never nearer to the corner than CAN_Y_ARM_M (a column that did not move: as before)
                s0_ = ((base[0] - H[k][0]) * dx + (base[1] - H[k][1]) * dy) / L
                r_ = min(max(CAN_Y_ARM_M, s0_ + CAN_Y_ARM_M - CAN_COL_IN), 0.45 * L)
                end = (H[k][0] + dx / L * r_, H[k][1] + dy / L * r_)
                # v2.16ab (Desktop check of v2.16aa, 27 Nov 2026: 6 of 54 arm ends stopped 11 to 14 cm under the
                # frame): the arm ends in the frame member that really runs there: the member nearest to the arm end
                # in plan, its top at that point (it runs straight from corner to corner). Where the outline edge is
                # the side of a left-out sliver there is no member on it, and the facet plane looked up before lay
                # lower than the member beside it. No member within 0.5 m: no arm
                mb_ = None
                for (i2_, j2_) in fedge:
                    a2_, b2_ = H[i2_], H[j2_]
                    l2_ = (b2_[0] - a2_[0]) ** 2 + (b2_[1] - a2_[1]) ** 2
                    if l2_ < 0.0025:
                        continue
                    t2_ = max(0.0, min(1.0, ((end[0] - a2_[0]) * (b2_[0] - a2_[0]) + (end[1] - a2_[1]) * (b2_[1] - a2_[1])) / l2_))
                    q2_ = (a2_[0] + (b2_[0] - a2_[0]) * t2_, a2_[1] + (b2_[1] - a2_[1]) * t2_)
                    d2_ = math.hypot(q2_[0] - end[0], q2_[1] - end[1])
                    if mb_ is None or d2_ < mb_[0] - 1e-9:
                        mb_ = (d2_, q2_, zf[i2_] + (zf[j2_] - zf[i2_]) * t2_)
                if mb_ is None or mb_[0] > 0.5:
                    n_x["noarm"] = n_x.get("noarm", 0) + 1
                    continue
                end = mb_[1]
                ze_ = mb_[2] - CAN_FR_H / 2.0                  # arm top half into the member
                if math.hypot(end[0] - base[0], end[1] - base[1]) < 0.6:
                    continue                                   # no stub arm under 0.6 m
                arms.append(_beam(xy, z0, base, end, fork + CAN_ARM_W / 2.0, ze_, CAN_ARM_W, CAN_ARM_W))
            if len(arms) == na_:
                n_x["armless"] = n_x.get("armless", 0) + 1
    if n_dev:
        log.append(u"canopy top view = his kanopi outlines: %d canopies, the built outline is at most %.2f m off his "
                   u"drawn line (simplified to %.2f m)" % (len(n_dev), max(n_dev), CAN_OUT_TOL))
    if not n_c:
        log.append(u"canopies: none inside the cut rectangles")
        return made
    # ---- to Archicad (each kind on its own, a refusal is logged and the rest goes on)
    # v1.25 (Aras 15 Nov 20:05 "draw their roofs with roof tool columns with column tool, beams with beam tool"):
    # each facet a single-plane Roof, the louvres timber Beams; meshes only where Archicad refuses a roof
    rg = ac.create("CreateRoofs", "roofsData", roofs_r, u"canopy roof facets (Roof tool, single-plane)") \
        if roofs_r and "CreateRoofs" not in miss else []
    made += [g for g in rg if g]
    _chk(ac, log, u"canopy roof facets", roofs_r, rg)
    bad = _refused(ac, roofs_m, rg) if rg else list(roofs_m)     # v2.16: not the ones left to the other file
    bad += [m for m in roofs if not any(m is x for x in roofs_m)]
    if bad and "CreateMeshes" not in miss:
        made += [g for g in ac.create("CreateMeshes", "meshesData", [dict(m, skirtType="SurfaceOnlyWithoutSkirt",
                                                                         skirtLevel=CAN_T) for m in bad],
                                      u"canopy facets Archicad refused as roofs (meshes instead)") if g]
        log.append(u"FLAG %d canopy facet(s) refused as roofs: built as meshes" % len(bad))
    for lst_, lab_, tol_ in ((frame, u"canopy steel frame (Beam tool, one member per facet edge)", CHK_TOL),
                             (slats, u"canopy timber louvres (Beam tool)", CHK_TOL),
                             (arms, u"canopy Y column arms", 0.10)):
        try:
            bg = ac.create("CreateBeams", "beamsData", lst_, lab_) if lst_ else []
            made += [g for g in bg if g]
            _chk(ac, log, lab_, lst_, bg, tol_)
            if _refused(ac, lst_, bg):
                log.append(u"FLAG %s: %d refused by Archicad" % (lab_, len(_refused(ac, lst_, bg))))
        except Exception as ex:
            log.append(u"FLAG %s not made (%s)" % (lab_, ex))
    if "CreateSlabs" not in miss:
        made += [g for g in _reg_ops(ac.create("CreateSlabs", "slabsData", plinths,
                                               u"canopy floors (timber deck on stone plinth, one composite slab)"), plinths) if g]
        for lst_, lab_ in ((planters, u"canopy planters"), (plates, u"canopy column base plates (steel)"),
                           (room_roofs, u"canopy glazed room roofs")):
            sg = ac.create("CreateSlabs", "slabsData", lst_, lab_) if lst_ else []
            made += [g for g in sg if g]
            _chk(ac, log, lab_, lst_, sg)
    for lst_, lab_ in ((piers, u"canopy column piers (concrete, where there is no deck)"), (trunks, u"canopy Y column trunks")):
        try:
            cg = ac.create("CreateColumns", "columnsData", lst_, lab_) if lst_ else []
            made += [g for g in cg if g]
            _chk(ac, log, lab_, lst_, cg)
        except Exception as ex:
            log.append(u"FLAG %s not made (%s)" % (lab_, ex))
    if "CreateWalls" not in miss and walls:
        wg = ac.create("CreateWalls", "wallsData", walls, u"canopy glazed rooms (walls)")
        made += [g for g in wg if g]
        _chk(ac, log, u"canopy glazed rooms (walls)", walls, wg)
        wins = []
        for g, (ln, h) in zip(wg, rooms):
            if not g or ln < CAN_GLASS_W + 0.4:
                continue
            nw = max(1, int((ln - 0.2) // CAN_GLASS_STEP))
            x0 = (ln - (nw - 1) * CAN_GLASS_STEP) / 2.0
            wins += [dict(ownerWallId={"guid": g}, width=CAN_GLASS_W, height=round(h - 0.25, 2), sillHeight=0.1,
                          centerOffset=round(x0 + j * CAN_GLASS_STEP, 2)) for j in range(nw)]
        if wins and "CreateWindows" not in miss:
            made += [g for g in ac.create("CreateWindows", "windowsData", wins, u"canopy glazing") if g]
    log.append(u"canopies built: %d (%d facets, %d steel frame members, %d louvres, %d Y columns on %d base plates and "
               u"%d piers, %d arms, %d deck bays, %d glazed rooms with a roof slab, %d planters); %d sliver facet(s) under "
               u"%.2f m2 left out, %d column place(s) with under 1.5 m to the frame left out; valley underside >= deck + "
               u"%.2f m (DfT) and >= Q500 + %.2f m (EA), ridge + %.1f m ASSUMED; skin %.2f, louvres %.2f, frame %.2f x "
               u"%.2f m (ASSUMED); plinth %.2f m, deck %.2f m (design intent)"
               % (n_c, len(roofs), len(frame), len(slats), len(trunks), len(plates), len(piers), len(arms), len(plinths),
                  len(room_roofs), len(planters), n_x["tiny"], CAN_MIN_FACET, n_x["low"], CAN_CLEAR_M, CAN_Q500_M,
                  CAN_RISE_M, CAN_T, CAN_SLAT_H, CAN_FR_W, CAN_FR_H, CAN_PLINTH_M, CAN_DECK_M))
    log.append(u"canopy columns (v2.16ai): every base plate stands whole inside its canopy outline and on one deck bay: "
               u"%d column(s) moved %.2f m off a deck cut line or further in from a sharp corner (at most %.2f m from "
               u"the old place), %d column(s) with no place for a whole plate left out; decks, rooms and planters unchanged"
               % (n_x.get("moved", 0), CAN_PLATE_CLR, n_x.get("far", 0.0), n_x.get("nofit", 0)))
    if n_x.get("armless"):
        log.append(u"FLAG canopies (v2.16ai): %d Y column(s) stand with a trunk and no arm (both arm ends under 0.6 m "
                   u"from the column, or no frame member there)" % n_x["armless"])
    if n_x.get("noarm"):
        log.append(u"canopies (v2.16ab): %d Y arm(s) left out: no frame member within 0.5 m of where they would end"
                   % n_x["noarm"])
    return made


# ================================================================ v1.14: the node buildings (Aras 15 Nov 17:24 UTC
# "any drawing that has building in it you should use the drawing that comes out of archicad")
NB_FILE = os.path.join(BERGAMA_ROOT, "cached", "bergama_perspectives", "buildings.json")   # placement: Perspectives
NC_FILE = os.path.join(BERGAMA_ROOT, "Data", "bergama_nodes_common.py")                     # rooms: nodes common BUILD
NB_WALL_M, NB_PART_M, NB_SLAB_M = 0.30, 0.12, 0.30   # wall, partition, slab thickness (design intent)
NB_GLASS_SILL_M, NB_GLASS_HEAD_M = 0.10, 0.50        # glazed bays: sill above the floor, head below the next floor
NB_REG_IN, NB_REG_H, NB_REG_DZ = 0.5, 1.0, 3.0   # building-view registration blocks: centre in from the ends, height, above REG_Z
NB_PREG_M, NB_PREG_A = 6.0, (1.0, 0.5)              # v1.17: plan registration squares: m off the corners, sides (m)
NB_STORY_MIN = 0.5                                   # v1.17: m, a story this close above the one below is merged into it
NB_GAP_M = 3.0                                       # m: section / elevation lines start this far outside the building


def node_buildings(log):
    """the node buildings as the Perspectives script placed them (cached/bergama_perspectives/buildings.json: foot,
    centre, long axis u, cross axis w, L, D, bays, floors, storey, plinth, rise, ground, canopy) with their rooms from
    nodes common BUILD (read live). [] + FLAG when the placement is missing"""
    if not os.path.isfile(NB_FILE):
        log.append(u"FLAG node buildings: %s missing (press Perspectives first): no node buildings, no building views"
                   % NB_FILE)
        return []
    with open(NB_FILE, encoding="utf-8") as f:
        J = json.load(f).get("buildings") or {}
    NC = {"__name__": "bergama_nodes_common"}
    try:
        with open(NC_FILE, encoding="utf-8") as f:
            exec(compile(f.read(), NC_FILE, "exec"), NC)
    except Exception as ex:
        log.append(u"FLAG nodes common not read (%s): node buildings without rooms" % ex)
    BUILD = NC.get("BUILD") or {}
    out = []
    for nd in sorted(J):
        b = dict(J[nd], node=nd)
        b["floors"] = (BUILD.get(nd) or {}).get("floors") or []
        out.append(b)
    log.append(u"node buildings: %d placed by Perspectives (%s), rooms from nodes common %s" % (
        len(out), u", ".join(b["node"] for b in out), NC.get("NC_VERSION")))
    return out


NB_SHIFT_MAX_M = 20.0     # v2.10: m, the farthest a node building is moved to stand clear of the streets (ASSUMED)
NB_SHIFT_STEP_M = 0.5     # v2.10: m, the grid of trial positions
NB_SHIFT_MAX2_M = 30.0    # v2.11aa (v2.11 run: N4 stayed 101 m2 and N6 16 m2 on a street): then up to this far, ...
NB_SHIFT_STEP2_M = 1.0    # ... on a 1 m grid, ...
NB_TURNS = (0.0, 5.0, -5.0, 10.0, -10.0, 15.0, -15.0)   # ... turned this much (deg) about its centre (all ASSUMED)
STREET_IN_M = 0.5         # v2.10: m, a survey wall piece this far inside a street (not along its edge) is not built
WALL_SENSE = True         # v2.10: survey wall lines that touch no house, line no street and meet no such wall are left out
WALL_HOUSE_M = 1.0        # v2.10: m, a wall this close to a house (or node building) belongs to its garden (ASSUMED)
WALL_EDGE_M = 1.0         # v2.10: m, a wall this close to a street edge ...
WALL_EDGE_F = 0.5         # v2.10: ... along at least this share of its length lines the street (ASSUMED)
WALL_JOIN_M = 0.5         # v2.10: m, a wall whose end is this close to a kept wall is kept too (ASSUMED)
STREET_NET = [None]       # v2.10: the survey street net (MapBase street_net, even-odd: town blocks are holes)


def _street_geom(extra):
    """v2.10: the streets as one shapely geometry: the survey street net plus the given masterplan pieces; None
    when shapely or the MapBase cache is missing"""
    S_ = _shp()
    if not S_:
        return None
    sg_, so_ = S_[1], S_[2]

    def mk(R):
        try:
            g = sg_.Polygon(R).buffer(0)
            return g if not g.is_empty else None
        except Exception:
            return None
    if STREET_NET[0] is None:
        try:
            M = read_json(MB_FILE, "MapBase", [])
        except Exception:
            M = None
        g = None
        for R in ((M or {}).get("polys") or {}).get("street_net") or []:
            p_ = mk([tuple(q[:2]) for q in R]) if len(R) >= 3 else None
            if p_ is not None:
                g = p_ if g is None else g.symmetric_difference(p_)
        STREET_NET[0] = g if g is not None else False
    gs = ([STREET_NET[0]] if STREET_NET[0] else []) + [g for g in extra if g is not None and not g.is_empty]
    return so_.unary_union(gs) if gs else None


def _nb_off_streets(NB, SP, tin, ox, oy, bld, log):
    """v2.10 (Aras 24 Nov 17:39 UTC: "some buildings do flow onto street buildings shouldnt collide with streets like
    never however some houses can be closer to street than some other"): a node building whose footprint stands on a
    street (survey street net or his masterplan road layer) is moved, whole and unturned, to the nearest spot within
    NB_SHIFT_MAX_M where it touches no street, does not reach further into his river and covers no more survey houses
    than before; its ground height moves with the survey. Left where it is (FLAG) when no such spot exists"""
    S_ = _shp()
    if not NB or not S_:
        return
    sg_ = S_[1]
    from shapely import affinity as af_
    from shapely.prepared import prep as prep_

    def mk(R):
        try:
            g = sg_.Polygon(R).buffer(0)
            return g if not g.is_empty else None
        except Exception:
            return None
    mp_ = [mk(list(H)) for nm, R, H in SP if (PIECE_KEY.get(id(H)) or COVER_LAYERS.get(nm)) == "road"]
    G = _street_geom(mp_)
    if G is None:
        log.append(u"FLAG node buildings vs streets (v2.10): no street outlines (MapBase cache or shapely missing): "
                   u"not checked")
        return
    riv = [g for g in (mk(R) for R in SEL.get("river") or [] if len(R) >= 3) if g is not None]
    hs = [g for g in (mk(b["ring"]) for b in bld if b.get("ring") and len(b["ring"]) >= 3) if g is not None]
    # v2.16ah (v2.16ag model: the N2 box stood with 13 x 10 m of its 37 x 10 m under one of his canopies; 5 canopy
    # deck pieces lay in its plinth and 4 canopy columns stood inside it): his canopies and the buildings he drew
    # are taken ground like a street: a box (a node without a drawing of his) is placed clear of them. A node that
    # is itself a canopy (canopy = true) is judged against the streets only, as before
    Gc = G
    try:
        tk_ = [g for g in (mk(list(H)) for H, _f in canopy_groups([])) if g is not None] + [
            g for g in (mk([tuple(q[:2]) for q in b_.get("foot") or []]) for b_ in NB if b_.get("mesh")) if g is not None]
        if tk_:
            Gc = G.union(S_[2].unary_union(tk_))
    except Exception as ex:
        log.append(u"FLAG node buildings (v2.16ah): his canopies / buildings not read (%s): boxes checked against the "
                   u"streets only" % ex)
    msg = []
    for b in NB:
        F = [tuple(q[:2]) for q in b.get("foot") or []]
        f0 = mk(F) if len(F) >= 3 else None
        if f0 is None or b.get("mesh"):                   # v2.16: a building he drew stays where he drew it
            continue
        zone = f0.buffer(max(NB_SHIFT_MAX_M, NB_SHIFT_MAX2_M) + 15.0)   # v2.11aa: room for the turned trials
        st_ = (G if b.get("canopy") else Gc).intersection(zone)
        rv_ = [g.intersection(zone) for g in riv if g.intersects(zone)]
        hs_ = [g for g in hs if g.intersects(zone)]
        pst, prv = prep_(st_), [prep_(g) for g in rv_]

        c0_ = (b["c"][0], b["c"][1])

        def cost(dx, dy, ang=0.0):
            f_ = af_.translate(af_.rotate(f0, ang, origin=c0_) if ang else f0, dx, dy)
            a_s = st_.intersection(f_).area if pst.intersects(f_) else 0.0
            a_r = sum(g.intersection(f_).area for g, p in zip(rv_, prv) if p.intersects(f_))
            a_h = sum(g.intersection(f_).area for g in hs_ if g.intersects(f_))
            return a_s, a_r, a_h
        s0, r0, h0 = cost(0.0, 0.0)
        if s0 < 0.5:
            continue
        n_ = int(NB_SHIFT_MAX_M / NB_SHIFT_STEP_M)
        cand = sorted(((i * NB_SHIFT_STEP_M, j * NB_SHIFT_STEP_M) for i in range(-n_, n_ + 1) for j in range(-n_, n_ + 1)
                       if 0 < math.hypot(i, j) * NB_SHIFT_STEP_M <= NB_SHIFT_MAX_M), key=lambda d: math.hypot(*d))
        hit, best = None, None
        for dx, dy in cand:
            s_, r_, h_ = cost(dx, dy)
            if s_ < 0.5 and r_ <= r0 + 0.5 and h_ <= h0 + 1.0:
                hit = (dx, dy, 0.0)
                break
        if hit is None:                                   # v2.11aa: turned a little, then up to NB_SHIFT_MAX2_M
            n2_ = int(NB_SHIFT_MAX2_M / NB_SHIFT_STEP2_M)
            cand2 = sorted(((i * NB_SHIFT_STEP2_M, j * NB_SHIFT_STEP2_M) for i in range(-n2_, n2_ + 1)
                            for j in range(-n2_, n2_ + 1) if math.hypot(i, j) * NB_SHIFT_STEP2_M <= NB_SHIFT_MAX2_M),
                           key=lambda d: math.hypot(*d))
            for ang in NB_TURNS:
                for dx, dy in cand2:
                    if not ang and math.hypot(dx, dy) <= NB_SHIFT_MAX_M:
                        continue                          # tried above
                    s_, r_, h_ = cost(dx, dy, ang)
                    if r_ > r0 + 0.5 or h_ > h0 + 1.0:
                        continue
                    k_ = (s_, abs(ang), math.hypot(dx, dy))
                    if best is None or k_ < best[0]:
                        best = (k_, (dx, dy, ang))
                    if s_ < 0.5:
                        hit = (dx, dy, ang)
                        break
                if hit:
                    break
        part_ = False
        if hit is None and best is not None and best[0][0] < s0 * 0.5:
            hit, part_ = best[1], True                    # v2.11aa: at least the spot with the least street under it
        if hit is None:
            msg.append(u"%s FLAG stays (%.0f m2 on a street, a canopy or a building of his, no clear spot within "
                       u"%.0f m, turned up to %.0f deg)" % (
                b["node"], s0, NB_SHIFT_MAX2_M, max(abs(a_) for a_ in NB_TURNS)))
            continue
        dx, dy, ang = hit
        c0 = b["c"]
        za, zb = tin.z(c0[0] - ox, c0[1] - oy), tin.z(c0[0] + dx - ox, c0[1] + dy - oy)
        if ang:                                           # v2.11aa: turned about its centre
            ca_, sa_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            rot = lambda v: [v[0] * ca_ - v[1] * sa_, v[0] * sa_ + v[1] * ca_]
            b["foot"] = [[c0[0] + rot((q[0] - c0[0], q[1] - c0[1]))[0], c0[1] + rot((q[0] - c0[0], q[1] - c0[1]))[1]]
                         + list(q[2:]) for q in b["foot"]]
            for k_ in ("u", "w"):
                if b.get(k_) is not None:
                    b[k_] = type(b[k_])(rot(b[k_]))
        b["c"] = [c0[0] + dx, c0[1] + dy]
        b["foot"] = [[q[0] + dx, q[1] + dy] + list(q[2:]) for q in b["foot"]]
        if za is not None and zb is not None:
            b["ground"] = b["ground"] + (zb - za)
        msg.append(u"%s moved %.1f m%s (stood %.0f m2 on a street, a canopy or a building of his%s)" % (
            b["node"], math.hypot(dx, dy), u", turned %+.0f deg" % ang if ang else u"", s0,
            u"; FLAG still %.0f m2 on one: the least found" % best[0][0] if part_ else u""))
    log.append(u"node buildings off the streets, his canopies and his buildings (v2.10, v2.16ah): " + (
        u"; ".join(msg) if msg else u"none stood on one"))


def node_secs(NB):
    """per node building: <N>-BX = a cut across its depth at the middle looking along it, <N>-BE = its long
    elevation (a section line outside the long side looking at it): [(name, A, B, depth)]"""
    out = []
    for b in NB:
        if b.get("extra"):                                # v2.16: his second building at a node: no views of its own
            continue
        c, u, w, L, D = b["c"], b["u"], b["w"], b["L"], b["D"]
        P = lambda t, s: (c[0] + u[0] * t + w[0] * s, c[1] + u[1] * t + w[1] * s)

        def look(A, B, want):                              # the order whose Archicad view side (+n) faces want
            _L, _u, n = frame(A, B)
            return (A, B) if n[0] * want[0] + n[1] * want[1] > 0 else (B, A)
        A, B = look(P(0.0, -D / 2 - NB_GAP_M), P(0.0, D / 2 + NB_GAP_M), u)
        out.append((u"%s-BX" % b["node"], A, B, round(L / 2.0 + NB_GAP_M, 2)))
        A, B = look(P(-L / 2 - NB_GAP_M, -D / 2 - NB_GAP_M), P(L / 2 + NB_GAP_M, -D / 2 - NB_GAP_M), w)
        out.append((u"%s-BE" % b["node"], A, B, round(D + 2 * NB_GAP_M, 2)))
    return out


def node_stories(NB, z0):
    """v1.17: one story per floor of every node building (level = its floor, as the elements are given) and its plan
    view: [(story name, level, node, floor j, view name)], sorted by level"""
    out = []
    for b in NB:
        if b.get("extra"):                                # v2.16: no story of its own
            continue
        zp = b["ground"] + b["plinth"]
        for j in range(1 if b.get("canopy") else max(1, int(b["nf"]))):
            out.append((u"%s floor %d" % (b["node"], j), round(zp + j * b["storey"] - z0, 3), b["node"], j,
                        u"%s-P%d" % (b["node"], j)))
    return sorted(out, key=lambda r: r[1])


def set_stories(ac, log, z0, ST):
    """v2.16ah (Desktop 27 Nov 2026; before: story 0 + one story per node building floor + spacers): a plan draws a
    wall, slab, roof, beam, column or stair on the story whose height range holds it, and an object, lamp or mesh
    only on its home story, so no story of the 18 showed the town: "Site" (story 0, 0 to +3 m) held the ground alone,
    a node story walls and slabs of its own height band without ground, trees or furniture. With ONE story
    (_one_story) everything is drawn in the one plan; the node plans are views of that plan. Returns the plan views
    [(view, story name, floor level, node, j)]"""
    if not ST:
        return []
    st = (ac.t("GetStories").get("stories") or [])
    s0 = next((s_ for s_ in st if s_.get("index") == 0), None)
    nm0 = (s0 or {}).get("name") or u"Ground Floor"
    STORY_KEEP[:] = []
    views = [(vn, nm0, lv, nd, j) for _nm, lv, nd, j, vn in ST]
    log.append(u"plans (v2.16ah): %d node plan view(s) are views of the one story \"%s\" (no story per node floor "
               u"any more)" % (len(views), nm0))
    return views


def _one_story(ac, log):
    """v2.16ah (see set_stories; Desktop 27 Nov 2026: SetStories with story 0 alone answers success, 3.3 s in the
    proposal file, 137.7 s in the master, and Archicad deletes the elements of the removed stories with them; new
    elements then land on story 0 at their true height): the file is brought to one story BEFORE the model is listed,
    so everything that stood on another story is simply made again in this pass"""
    if not ac.has("SetStories"):
        log.append(u"FLAG stories (v2.16ah): Tapir has no SetStories: the stories stay, the plans show only part of the "
                   u"model")
        return
    rd_ = lambda w_=None: sorted((ac.t("GetStories", None, w_).get("stories") or [])
                                 if w_ else (ac.t("GetStories").get("stories") or []), key=lambda s_: s_.get("index", 0))
    st = rd_()
    if len(st) <= 1:
        log.append(u"stories (v2.16ah): the file has one story: nothing to change")
        return
    s0 = next((s_ for s_ in st if s_.get("index") == 0), st[0])
    t0_ = time.time()
    try:
        ac.t("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 0})
    except Exception:
        pass
    try:
        ac.t("SetStories", {"stories": [dict(name=s0.get("name") or u"Ground Floor",
                                              level=round(float(s0.get("level", 0.0)), 3), dispOnSections=False)]},
             STORY_TIMEOUT_S)
    except Exception as ex:
        if _ac_gone(ex):
            raise
        log.append(u"stories (v2.16ah): SetStories gave no answer in time (%s): reading the stories back" % ex)
    st2 = rd_(STORY_WAIT_S)
    if len(st2) == 1:
        log.append(u"stories (v2.16ah): %d stories made ONE (\"%s\" at %+.2f m) in %.0f s; Archicad removed the "
                   u"elements of the other stories with them, they are made again in this pass, on the one story" % (
                       len(st), st2[0].get("name"), float(st2[0].get("level", 0.0)), time.time() - t0_))
    else:
        log.append(u"FLAG stories (v2.16ah): still %d stories after SetStories (%.0f s): the plans show only part of "
                   u"the model" % (len(st2), time.time() - t0_))


N_SURVPTS = [0, 0]       # v2.11ah: survey heights added as control points, tiles


def _ring_uniq(pc):
    """v2.16ab (Desktop test F2, 27 Nov 2026: Archicad refuses a mesh, "Failed to create new Mesh", exactly when two
    points of one outline stand on the same x,y; points 0.01 mm apart, points in line, spikes and even crossings are
    accepted. AcBuild rounds to 1 mm, so two points closer than that became one spot): the outline [{x, y, ..}] with a
    point on the spot of the one before it left out, and a point on the spot of an earlier one moved 1 mm along its own
    edge. A closing point equal to the first stays. Returns (ring, changed points)"""
    if not pc or len(pc) < 4 or not isinstance(pc[0], dict):
        return pc, 0
    closed = abs(pc[0]["x"] - pc[-1]["x"]) < 0.0005 and abs(pc[0]["y"] - pc[-1]["y"]) < 0.0005
    body = pc[:-1] if closed else pc
    out, seen, n = [], set(), 0
    for k, q in enumerate(body):
        key = (int(round(q["x"] * 1000.0)), int(round(q["y"] * 1000.0)))
        if key in seen:
            if out and (int(round(out[-1]["x"] * 1000.0)), int(round(out[-1]["y"] * 1000.0))) == key:
                n += 1                                    # the same spot twice in a row: once is enough
                continue
            nx = body[(k + 1) % len(body)]
            d = math.hypot(nx["x"] - q["x"], nx["y"] - q["y"])
            q2 = None
            for st in (0.001, 0.002, 0.003):              # 1 mm along the edge to the next point
                if d > st + 0.001:
                    c_ = dict(q, x=round(q["x"] + (nx["x"] - q["x"]) / d * st, 3), y=round(q["y"] + (nx["y"] - q["y"]) / d * st, 3))
                    k2 = (int(round(c_["x"] * 1000.0)), int(round(c_["y"] * 1000.0)))
                    if k2 not in seen:
                        q2, key = c_, k2
                        break
            n += 1
            if q2 is None:
                continue
            q = q2
        seen.add(key)
        out.append(q)
    if not n or len(out) < 3:
        return pc, 0
    return (out + [dict(pc[-1])] if closed else out), n


NEEDLE_DEG = 3.0            # v2.16ad: deg, a mesh outline point whose two edges fold back under this angle ...
NEEDLE_W_M = 0.002          # ... with a neighbour within this of the other edge is a needle tip (measured: 0-2 deg, 0-0.45 mm)
HOLE_OFF_M = 0.01           # v2.16ad: m, a mesh hole that touches its outline is kept this far inside it


def _ring_needle(pc):
    """v2.16ad (Desktop bisect of the v2.16ac build, 27 Nov 2026: 8 of the 9 meshes still refused on their first try had
    a fold-back needle: the outline runs out and comes back over itself at 0-2 deg, a point within 0-0.45 mm of the edge
    after the tip; with the tip left out Archicad made the mesh, with the point moved up to 2 cm it still refused): the
    outline [{x, y, ..}] with every needle tip left out (edges meeting under NEEDLE_DEG and a neighbour within NEEDLE_W_M
    of the other edge; again until none is left), and, when the outline still touches itself, with every point lying on
    an edge it does not belong to left out. A closing point equal to the first stays. Returns (ring, points left out)"""
    if not pc or len(pc) < 5 or not isinstance(pc[0], dict):
        return pc, 0
    closed = abs(pc[0]["x"] - pc[-1]["x"]) < 0.0005 and abs(pc[0]["y"] - pc[-1]["y"]) < 0.0005
    body = list(pc[:-1] if closed else pc)
    n0 = len(body)

    def dseg(p, a, b):
        ax, ay = b["x"] - a["x"], b["y"] - a["y"]
        l2 = ax * ax + ay * ay
        t = 0.0 if l2 <= 0.0 else max(0.0, min(1.0, ((p["x"] - a["x"]) * ax + (p["y"] - a["y"]) * ay) / l2))
        return math.hypot(p["x"] - a["x"] - ax * t, p["y"] - a["y"] - ay * t)
    cmin = math.cos(math.radians(NEEDLE_DEG))
    again = True
    while again and len(body) > 3:
        again = False
        k = 0
        while k < len(body) and len(body) > 3:
            p, v, q = body[k - 1], body[k], body[(k + 1) % len(body)]
            ux, uy, wx, wy = p["x"] - v["x"], p["y"] - v["y"], q["x"] - v["x"], q["y"] - v["y"]
            lu, lw = math.hypot(ux, uy), math.hypot(wx, wy)
            if lu < 0.0005 or ((ux * wx + uy * wy) > cmin * lu * lw and min(dseg(p, v, q), dseg(q, v, p)) < NEEDLE_W_M):
                del body[k]
                again = True
                continue
            k += 1
    m_ = _shp()
    if m_ is not None and len(body) > 3:
        try:
            touch = not m_[1].Polygon([(c["x"], c["y"]) for c in body]).is_valid
        except Exception:
            touch = False
        k = 0
        while touch and k < len(body) and len(body) > 3:
            m, v = len(body), body[k]
            if any(dseg(v, body[j], body[(j + 1) % m]) < 0.0008 for j in range(m) if j != k and (j + 1) % m != k):
                del body[k]
                continue
            k += 1
    if len(body) == n0 or len(body) < 3:
        return pc, 0
    return (body + [dict(body[0])] if closed else body), n0 - len(body)


def _holes_off(pc, holes):
    """v2.16ad (Desktop bisect, 27 Nov 2026: the park at -371.86,620.90 was refused because one point of its hole lies ON
    its outline; without the hole Archicad made it, and that retry covered the hole with a second surface, 10.81 m2): a
    hole with a point within 2 mm of the outline is cut back to HOLE_OFF_M inside it (new points take their height from
    the hole's own edge); a hole with under 0.05 m2 left is left out. Returns (holes, holes changed)"""
    m_ = _shp()
    if m_ is None or not holes or not pc or len(pc) < 3:
        return holes, 0
    sg_ = m_[1]
    try:
        body = [(c["x"], c["y"]) for c in pc]
        edge = sg_.LinearRing(body)
        S, out, n = None, [], 0
        for h_ in holes:
            hc = h_.get("polygonCoordinates") if isinstance(h_, dict) else None
            if not hc or len(hc) < 3 or sg_.LinearRing([(c["x"], c["y"]) for c in hc]).distance(edge) >= 0.002:
                out.append(h_)
                continue
            if S is None:
                S = sg_.Polygon(body).buffer(0).buffer(-HOLE_OFF_M, join_style=2)
            G = sg_.Polygon([(c["x"], c["y"]) for c in hc]).buffer(0).intersection(S)
            n += 1
            for P in getattr(G, "geoms", [G]):
                if P.geom_type != "Polygon" or P.area < 0.05:
                    continue
                ring = []
                for x, y in list(P.exterior.coords)[:-1]:
                    c2 = dict(x=round(x, 3), y=round(y, 3))
                    if "z" in hc[0]:                      # the height of the hole's own edge at the nearest point
                        b_ = None
                        for a, b in zip(hc, hc[1:] + hc[:1]):
                            ax, ay = b["x"] - a["x"], b["y"] - a["y"]
                            l2 = ax * ax + ay * ay
                            t = 0.0 if l2 <= 0.0 else max(0.0, min(1.0, ((x - a["x"]) * ax + (y - a["y"]) * ay) / l2))
                            d = math.hypot(x - a["x"] - ax * t, y - a["y"] - ay * t)
                            if b_ is None or d < b_[0]:
                                b_ = (d, a["z"] + (b["z"] - a["z"]) * t)
                        c2["z"] = round(b_[1], 3)
                    if not ring or abs(ring[-1]["x"] - c2["x"]) >= 0.001 or abs(ring[-1]["y"] - c2["y"]) >= 0.001:
                        ring.append(c2)
                if len(ring) >= 3:
                    sa_ = lambda r_: sum(a["x"] * b["y"] - b["x"] * a["y"] for a, b in zip(r_, r_[1:] + r_[:1]))
                    if sa_(ring) * sa_(hc) < 0:           # the hole keeps the direction it had
                        ring.reverse()
                    out.append(dict(h_, polygonCoordinates=_ring_uniq(ring)[0]))
        return (out, n) if n else (holes, 0)
    except Exception:
        return holes, 0


def _mesh_clean(d):
    """v2.16ad: a mesh request made fit to send, in place: no two outline points on one spot (_ring_uniq), no needle
    (_ring_needle), no hole touching the outline (_holes_off). Returns (outlines with a doubled point, needle points
    left out, holes cut back)"""
    n_u = n_n = 0
    r_, k_ = _ring_uniq(d.get("polygonCoordinates"))
    n_u += 1 if k_ else 0
    r_, k_ = _ring_needle(r_)
    n_n += k_
    d["polygonCoordinates"] = r_
    n_h = 0
    if d.get("holes"):
        hs_ = []
        for h_ in d["holes"]:
            if not isinstance(h_, dict):
                hs_.append(h_)
                continue
            r_, k_ = _ring_uniq(h_.get("polygonCoordinates"))
            n_u += 1 if k_ else 0
            r_, k2_ = _ring_needle(r_)
            n_n += k2_
            hs_.append(dict(h_, polygonCoordinates=r_) if (k_ or k2_) else h_)
        hs_, n_h = _holes_off(d["polygonCoordinates"], hs_)
        if hs_:
            d["holes"] = hs_
        else:
            d.pop("holes", None)
    return n_u, n_n, n_h


def _ring_bad(pc):
    """v2.16ab: True when the outline [{x, y}] has two neighbouring points within 1 mm of each other (the closing point
    too) or is not a valid polygon (crosses or touches itself)"""
    n = len(pc)
    for k in range(n):
        a, b = pc[k], pc[(k + 1) % n]
        if abs(a["x"] - b["x"]) < 0.001 and abs(a["y"] - b["y"]) < 0.001:
            return True
    m_ = _shp()
    if m_ is None:
        return False
    try:
        return not m_[1].Polygon([(q["x"], q["y"]) for q in pc]).is_valid
    except Exception:
        return True


ROCK_SPIKES = [0, 0, 0]    # v2.16ah / v2.16ai: boulder outlines cleaned before they were sent; outlines no cleaning made clear; extra pieces
ROCK_PIECE_M2 = 0.1        # v2.16ai: m2, a piece of a cleaned boulder outline from this size is built (smaller: a crumb of a spike)
ROCK_TOUCH_M = 0.001       # v2.16ai (Desktop 27 Nov 2026): m, a corner this close to a side it does not belong to = the
#                            outline touches itself (all 803 boulder outlines with 1 mm or more were accepted as drawn)
ROCK_PT_M = 0.01           # v2.16ai: m, points of a cleaned boulder outline closer than this are one point


def _ring_touch(pc):
    """v2.16ai: the smallest distance (m) from a corner of the outline [{x, y}] to a side it is not an end of; None
    when it cannot be measured (no numpy, under 4 corners)"""
    n = len(pc)
    if n < 4:
        return None
    try:
        import numpy as np
        P = np.array([(q["x"], q["y"]) for q in pc], dtype=float)
        A, B = P, np.roll(P, -1, axis=0)                   # side k = corner k -> corner k + 1
        D = B - A
        L2 = np.maximum((D * D).sum(axis=1), 1e-18)
        V = P[:, None, :] - A[None, :, :]                  # corner i against side k
        t = np.clip((V * D[None, :, :]).sum(axis=2) / L2[None, :], 0.0, 1.0)
        d = np.hypot(V[:, :, 0] - t * D[None, :, 0], V[:, :, 1] - t * D[None, :, 1])
        i = np.arange(n)
        d[i, i] = 1e9                                      # its own two sides
        d[i, (i - 1) % n] = 1e9
        return float(d.min())
    except Exception:
        return None


def _spikes_out(pc):
    """v2.16ai (Desktop 27 Nov 2026: of two pairs of the same stone drawing, each with a corner lying ON another
    side, Archicad accepted one and refused the other, so an outline that touches or crosses itself is made or not
    by chance; v2.16ah tested by the area lost and its 4 cm simplify folded a part of one outline flat): returns the
    outline(s) to send. One that neither crosses nor touches itself goes out as drawn; any other without its parts
    and notches narrower than 1 cm (shrunk, grown and shrunk back with sharp corners, no simplify, points within
    ROCK_PT_M made one), then 2, 4, 10 cm: the finest that leaves it clear. Every piece of ROCK_PIECE_M2 and more is
    kept (two lobes joined at a point are two stones)"""
    m_ = _shp()
    if m_ is None or len(pc) < 4:
        return [pc]
    t0_ = _ring_touch(pc)
    if not _ring_bad(pc) and t0_ is not None and t0_ >= ROCK_TOUCH_M:
        return [pc]
    try:
        P = m_[0].make_valid(m_[1].Polygon([(q["x"], q["y"]) for q in pc]))
        for w_ in (0.005, 0.01, 0.02, 0.05):
            g = P.buffer(-w_, join_style=2).buffer(2.0 * w_, join_style=2).buffer(-w_, join_style=2)
            res = []
            for x_ in getattr(g, "geoms", [g]):
                if x_.geom_type != "Polygon" or x_.area < ROCK_PIECE_M2:
                    continue
                out = []
                for x, y in list(x_.exterior.coords)[:-1]:
                    q = dict(x=round(x, 3), y=round(y, 3))
                    if out and math.hypot(out[-1]["x"] - q["x"], out[-1]["y"] - q["y"]) < ROCK_PT_M:
                        continue
                    out.append(q)
                while len(out) > 3 and math.hypot(out[0]["x"] - out[-1]["x"], out[0]["y"] - out[-1]["y"]) < ROCK_PT_M:
                    out.pop()
                t1_ = _ring_touch(out)
                if _ring_bad(out) or t1_ is None or t1_ < ROCK_TOUCH_M:
                    res = []
                    break
                res.append(out)
            if res:
                ROCK_SPIKES[0] += 1
                ROCK_SPIKES[2] += len(res) - 1
                return res
    except Exception:
        pass
    ROCK_SPIKES[1] += 1
    return [pc]


def _clean_ring_dicts(pc, ws=(0.005, 0.02, 0.05)):
    """v2.11ah: a slab / roof outline Archicad refused, made valid (shapely make_valid, the largest piece, points closer
    than 1 cm merged, slivers under 1 cm taken out); None when nothing usable is left. v2.16ac: when the result still has
    a doubled point or touches itself after the 1 mm rounding, the same again with necks up to 4 cm, then 10 cm, taken out"""
    m_ = _shp()
    if m_ is None or len(pc) < 3:
        return None
    sh_, sg_ = m_[0], m_[1]
    try:
        g0 = sh_.make_valid(sg_.Polygon([(q["x"], q["y"]) for q in pc]))
    except Exception:
        return None
    for w_ in ws:
        try:
            g = g0.buffer(-w_, join_style=2).buffer(w_, join_style=2)
            ps = [x for x in getattr(g, "geoms", [g]) if x.geom_type == "Polygon" and not x.is_empty]
            if not ps:
                return None
            P_ = max(ps, key=lambda x: x.area).simplify(2.0 * w_)
            if P_.area < 0.5:
                return None
            out = []
            for x, y in list(P_.exterior.coords)[:-1]:       # v2.16ab: no two neighbouring points within 1 mm
                q = dict(x=round(x, 3), y=round(y, 3))
                if out and abs(out[-1]["x"] - q["x"]) < 0.001 and abs(out[-1]["y"] - q["y"]) < 0.001:
                    continue
                out.append(q)
            while len(out) > 3 and abs(out[0]["x"] - out[-1]["x"]) < 0.001 and abs(out[0]["y"] - out[-1]["y"]) < 0.001:
                out.pop()
            if len(out) >= 3 and not _ring_bad(out):
                return out
        except Exception:
            return None
    return None                                           # still not clean: the caller keeps what it had


def _stories_now(ac):
    """v2.12: the project's story levels now, bottom up (from story 0), rounded to 1 cm; [] when not read"""
    try:
        return [round(float(s_.get("level", 0.0)), 2) for s_ in sorted((ac.t("GetStories", None, STORY_WAIT_S).get(
            "stories") or []), key=lambda s_: s_.get("index", 0)) if s_.get("index", 0) >= 0]
    except Exception as ex:
        if _ac_gone(ex):
            raise
        return []


def _story_steps(cur_lv, keep):
    """v2.11ag (Desktop v2.11af empty build: "Failed to set the level of story 1: requested 50.2290, got 3.0000"): the
    empty file from Aras.tpl has 7 stories about 3 m apart, and SetStories lifts them in index order, so story 1 cannot
    pass story 2: when a wanted level lies above the next story's current level, the stories are lifted one at a time
    from the top (each list keeps the lower stories where they are); the last list is the wanted one"""
    n_ = len(keep)
    if len(cur_lv) < 2 or n_ < 2:
        return [keep]
    if all(keep[i]["level"] < cur_lv[i + 1] - 0.005 for i in range(1, min(n_, len(cur_lv) - 1))):
        return [keep]
    out_ = []
    for i in range(n_ - 1, 0, -1):
        lv_ = [cur_lv[j] if j < i and j < len(cur_lv) else keep[j]["level"] for j in range(n_)]
        if any(b_ <= a_ + 0.005 for a_, b_ in zip(lv_, lv_[1:])):
            return [keep]                                 # not in ascending order: one go, as before
        out_.append([dict(k_, level=lv_[j]) for j, k_ in enumerate(keep)])
    return out_ + [keep]


STORY_KEEP = []          # v2.11: the stories set_stories asks for
PLAN_SITE = u"Site"      # v2.16ah: the template's plan view of story 0 in the View Map
STORY_WAIT_S = 1800.0    # v2.11aa: s, the read-back after a SetStories timeout may wait this long
STORY_TIMEOUT_S = 300.0  # v2.11: SetStories took the whole 600 s Tapir timeout in each file of the v2.10 cold run


STORY_ONE_BY_ONE = False  # v2.13 first draft (the probe showed the active story is not the cause)
STORY_SPACERS = True      # v2.13: see _stories_spaced
STORY_GAP_MAX = 6.5       # m: Desktop probe 25 Nov: story heights up to 6.85 m set, 9 m and more refused
STORY_SPACER = u"- (spacer %d)"   # name of a spacer story (no elements, no plan)


def _stories_spaced(ac, log, keep, t0_):
    """v2.13 (Desktop probe 25 Nov on a file from Aras.tpl: SetStories sets every level in one call when no story is
    taller than about 6.8 m: 0/4/8/.../24 set in 3 s; a story 9 m or more tall is refused whatever the order or the
    window, so story 1 at +50.23 over story 0 at +0.00 could never be set; SetStories adds stories beyond the
    template's 3): spacer stories at most STORY_GAP_MAX apart fill every taller gap, all set in ONE call, read back"""
    full = [dict(name=keep[0]["name"], level=round(float(keep[0]["level"]), 3), dispOnSections=False)]
    n_sp = 0
    try:                                                  # v2.13aa: the file's own stories stay where they are (a
        cur0_, _a0 = _story_list(ac)                      # story already there cannot pass the one above it): they
    except Exception as ex:                               # become the first spacers below the node floors
        if _ac_gone(ex):
            raise
        cur0_ = []
    if cur0_ and abs(cur0_[0][1] - full[0]["level"]) <= 0.005 and len(keep) > 1:
        for nm_, lv_, _ds in cur0_[1:]:
            if lv_ < float(keep[1]["level"]) - 0.5 and lv_ > full[-1]["level"] + 0.05:
                n_sp += 1
                full.append(dict(name=STORY_SPACER % n_sp, level=round(lv_, 3), dispOnSections=False))
            else:
                break
    for k in keep[1:]:
        lv = round(float(k["level"]), 3)
        last = full[-1]["level"]
        n_ = int(math.ceil((lv - last) / STORY_GAP_MAX - 1e-9))
        for i in range(1, max(1, n_)):
            n_sp += 1
            full.append(dict(name=STORY_SPACER % n_sp, level=round(last + (lv - last) * i / n_, 3), dispOnSections=False))
        full.append(dict(name=k["name"], level=lv, dispOnSections=False))
    try:
        cur, _act = _story_list(ac)
        if len(cur) >= len(full) and all(abs(c[1] - f["level"]) <= 0.005 and c[0] == f["name"]
                                         for c, f in zip(cur, full)):
            log.append(u"stories (v2.13): already as wanted (story 0 + %d node floor(s) + %d spacer(s)): SetStories "
                       u"skipped" % (len(keep) - 1, n_sp))
            return True
        r0_ = ac.t("SetStories", {"stories": full}, STORY_TIMEOUT_S)
        err_ = json.dumps(r0_)[:200] if isinstance(r0_, dict) and r0_.get("success") is False else u""
    except Exception as ex:
        if _ac_gone(ex):
            raise
        err_ = (u"%s" % ex)[:200]
    try:
        cur, _act = _story_list(ac)
    except Exception as ex:
        if _ac_gone(ex):
            raise
        cur = []
    ok_ = len(cur) >= len(full) and all(abs(c[1] - f["level"]) <= 0.005 for c, f in zip(cur, full))
    if ok_:
        log.append(u"stories (v2.13): set in one call: story 0 + %d node building floor(s) (%s) + %d spacer stories named "
                   u"'- (spacer n)' so no story is over %.1f m tall (Archicad refused taller ones in the Desktop probe); "
                   u"%.0f s" % (len(keep) - 1, u", ".join(u"%s %+.2f" % (k["name"], k["level"]) for k in keep[1:]), n_sp,
                                 STORY_GAP_MAX, time.time() - t0_))
        return True
    off_ = [i for i, (c, f) in enumerate(zip(cur, full)) if abs(c[1] - f["level"]) > 0.005]
    if len(cur) >= len(full) and off_ and min(off_) >= len(full) - 2:   # v2.16af (v2.16ae master: only story 16, the
        top_ = full + [dict(name=STORY_SPACER % (n_sp + 1), level=round(full[-1]["level"] + 3.0, 3),   # top one, stayed
                            dispOnSections=False)]                      # at +78.595 instead of +80.71): only the top
        for how_, pay_ in ((u"the same call again", full), (u"one spacer story added above the top one", top_)):
            try:                                          # story / stories off: two more tries, each read back
                ac.t("SetStories", {"stories": pay_}, STORY_TIMEOUT_S)
            except Exception as ex:
                if _ac_gone(ex):
                    raise
                err_ = (u"%s" % ex)[:200]
            try:
                cur, _act = _story_list(ac)
            except Exception as ex:
                if _ac_gone(ex):
                    raise
                cur = []
            ok_ = len(cur) >= len(full) and all(abs(c[1] - f["level"]) <= 0.005 for c, f in zip(cur, full))
            log.append(u"stories (v2.16af): top story off after the first call (story %s); %s: %s" % (
                u", ".join(u"%d" % i for i in off_), how_, u"all levels as wanted now" if ok_ else u"still off"))
            if ok_:
                return True
    log.append(u"FLAG stories (v2.13) not as wanted after %.0f s: levels read %s (wanted %s)%s" % (
        time.time() - t0_, u", ".join(u"%+.2f" % c[1] for c in cur), u", ".join(u"%+.2f" % f["level"] for f in full),
        (u"; error: " + err_) if err_ else u""))
    return False


def _story_list(ac):
    """v2.13: [(name, level, dispOnSections)] by index from story 0 up, and the active story index"""
    r_ = ac.t("GetStories", None, STORY_WAIT_S) or {}
    st_ = sorted([s_ for s_ in (r_.get("stories") or []) if s_.get("index", 0) >= 0], key=lambda s_: s_.get("index", 0))
    return ([(s_.get("name") or u"", round(float(s_.get("level", 0.0)), 3), bool(s_.get("dispOnSections", False)))
             for s_ in st_], r_.get("actStory"))


def _stories_one_by_one(ac, log, keep, t0_):
    """v2.13 (v2.10-v2.12: one go, top-down and story-0-first were all refused, each time "Failed to set the level of
    story k ... (active story: k)": Archicad does not move the story open in the plan window): one story level changed
    per SetStories call, the plan window first switched to another story (ChangeWindow), the levels read back after
    every call (if moving one story carries the stories above it, the next step sees that); a story whose wanted level
    fits between its neighbours goes first, lowest first; else the highest one that is off (nothing above blocks it)"""
    try:
        cur, act = _story_list(ac)
    except Exception as ex:
        if _ac_gone(ex):
            raise
        log.append(u"FLAG stories (v2.13) not read (%s)" % ex)
        return False
    n_ = max(len(cur), len(keep))
    want = []
    for i in range(n_):
        if i < len(keep):
            want.append((keep[i]["name"], round(float(keep[i]["level"]), 3)))
        else:                                             # a template story beyond the wanted ones: stacked above
            want.append((cur[i][0], round(float(keep[-1]["level"]) + 3.0 * (i - len(keep) + 1), 3)))
    steps, errs = 0, []
    for _it in range(3 * n_ + 2):
        off = [i for i in range(min(len(cur), n_)) if abs(cur[i][1] - want[i][1]) > 0.005]
        if not off:
            break
        fit = [i for i in off if (i == 0 or cur[i - 1][1] < want[i][1] - 0.005) and
               (i + 1 >= len(cur) or want[i][1] < cur[i + 1][1] - 0.005)]
        i = fit[0] if fit else max(off)
        lst = [dict(name=nm_, level=(want[k][1] if k == i else lv_), dispOnSections=ds_)
               for k, (nm_, lv_, ds_) in enumerate(cur)]
        try:
            if ac.has("ChangeWindow"):
                ac.t("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 0 if i != 0 else 1})
            r0_ = ac.t("SetStories", {"stories": lst}, STORY_TIMEOUT_S)
            if isinstance(r0_, dict) and r0_.get("success") is False:
                raise RuntimeError(json.dumps(r0_)[:200])
        except Exception as ex:
            if _ac_gone(ex):
                raise
            errs.append((u"story %d: %s" % (i, ex))[:200])
        steps += 1
        try:
            cur2, act = _story_list(ac)
        except Exception as ex:
            if _ac_gone(ex):
                raise
            break
        if cur2 == cur:
            log.append(u"FLAG stories (v2.13): story %d did not move (%s)" % (
                i, errs[-1] if errs and errs[-1].startswith(u"story %d:" % i) else u"no error given"))
            break
        cur = cur2
    ok_ = all(abs(cur[i][1] - want[i][1]) <= 0.005 for i in range(min(len(cur), n_)))
    if ok_:
        try:                                              # the names last (levels unchanged)
            if ac.has("ChangeWindow"):
                ac.t("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 0})
            ac.t("SetStories", {"stories": [dict(name=want[i][0], level=want[i][1], dispOnSections=False)
                                            for i in range(len(cur))]}, STORY_TIMEOUT_S)
        except Exception as ex:
            if _ac_gone(ex):
                raise
            log.append(u"FLAG stories (v2.13): levels set but the names not (%s)" % ex)
        log.append(u"stories (v2.13): set one story per call with the plan window on another story: story 0 + %d node "
                   u"building floor(s) (%s); %d call(s), %.0f s" % (
                       len(keep) - 1, u", ".join(u"%s %+.2f" % (k["name"], k["level"]) for k in keep[1:]), steps,
                       time.time() - t0_))
        return True
    log.append(u"FLAG stories (v2.13) not as wanted after %d call(s), %.0f s: levels read %s (wanted %s)%s" % (
        steps, time.time() - t0_, u", ".join(u"%+.2f" % c[1] for c in cur), u", ".join(u"%+.2f" % w[1] for w in want),
        (u"; last error: " + errs[-1]) if errs else u""))
    return False


def _apply_stories(ac, log):
    """v2.11: SetStories only when the project's stories differ from the wanted ones (names and levels within 1 cm)"""
    keep = STORY_KEEP
    if not keep:
        return False
    try:
        st = sorted((ac.t("GetStories").get("stories") or []), key=lambda s_: s_.get("index", 0))
        cur = [(s_.get("name"), round(float(s_.get("level", 0.0)), 2)) for s_ in st if s_.get("index", 0) >= 0]
        if cur == [(k["name"], round(k["level"], 2)) for k in keep]:
            log.append(u"stories (v2.11): already as wanted (story 0 + %d node building floor(s)): SetStories skipped"
                       % (len(keep) - 1))
            return True
    except Exception as ex:
        log.append(u"stories not read before setting them (%s)" % ex)
    t0_ = time.time()
    if STORY_SPACERS:                                     # v2.13: no story taller than STORY_GAP_MAX (Desktop probe)
        return _stories_spaced(ac, log, keep, t0_)
    try:
        cur_lv_ = [round(float(s_.get("level", 0.0)), 3) for s_ in sorted((ac.t("GetStories").get("stories") or []),
                   key=lambda s_: s_.get("index", 0)) if s_.get("index", 0) >= 0]
    except Exception:
        cur_lv_ = []
    if len(cur_lv_) > 1 and len(_story_steps(cur_lv_, keep)) > 1:
        # v2.12 (Desktop v2.11ag: one go and top-down both refused, "Failed to set the level of story 3: requested
        # 62.8630, got 11.3800 (active story: 3)"; the template's levels follow their story heights): ways tried in
        # turn, each read back: first only story 0 (Tapir removes the stories the list leaves out, if it does), then
        # the node floors added above it as new stories; then one at a time from the top
        for nm_, seq_ in ((u"story 0 alone first, then the node floors added as new stories", [keep[:1], keep]),
                          (u"one at a time from the top", _story_steps(cur_lv_, keep))):
            try:
                for st_ in seq_:
                    r0_ = ac.t("SetStories", {"stories": st_}, STORY_TIMEOUT_S)
                    if isinstance(r0_, dict) and r0_.get("success") is False:
                        raise RuntimeError(json.dumps(r0_)[:200])
            except Exception as ex:
                if _ac_gone(ex):
                    raise
                log.append((u"stories (v2.12): %s: refused (%s)" % (nm_, ex))[:400])
            got_ = _stories_now(ac)
            if got_ == [round(k["level"], 2) for k in keep]:
                log.append(u"stories (v2.12): set (%s): story 0 + %d node building floor(s) (%s); %.0f s" % (
                    nm_, len(keep) - 1, u", ".join(u"%s %+.2f" % (k["name"], k["level"]) for k in keep[1:]),
                    time.time() - t0_))
                return True
            log.append(u"stories (v2.12): after '%s' the levels read %s" % (nm_, u", ".join(u"%+.2f" % v for v in got_)))
            cur_lv_ = got_ or cur_lv_
    steps_ = [keep]                                       # v2.12: the top-down way ran above
    if len(steps_) > 1:                                   # v2.11ag: the template's stories stand in the way
        try:
            for st_ in steps_[:-1]:
                r0_ = ac.t("SetStories", {"stories": st_}, STORY_TIMEOUT_S)
                if isinstance(r0_, dict) and r0_.get("success") is False:
                    raise RuntimeError(json.dumps(r0_)[:160])
            log.append(u"stories (v2.11ag): the file's own stories (%s) lay below the node floors, so they were moved "
                       u"up one at a time from the top (%d step(s)); Archicad refused to lift story 1 past the stories "
                       u"above it" % (u", ".join(u"%+.2f" % v for v in cur_lv_[1:]) or u"-", len(steps_) - 1))
        except Exception as ex:
            if _ac_gone(ex):
                raise
            log.append(u"stories (v2.11ag): moving the stories up from the top stopped (%s): set in one go" % ex)
    try:
        r = ac.t("SetStories", {"stories": keep}, STORY_TIMEOUT_S)
    except Exception as ex:
        if _ac_gone(ex):
            raise
        # v2.11aa (v2.11 master: timed out at 300 s, yet every later command ran): Archicad goes on with the command
        # after Tapir stops waiting; the next command waits for it, so the stories are read back and compared
        try:
            st = sorted((ac.t("GetStories", None, STORY_WAIT_S).get("stories") or []), key=lambda s_: s_.get("index", 0))
            cur = [(s_.get("name"), round(float(s_.get("level", 0.0)), 2)) for s_ in st if s_.get("index", 0) >= 0]
            if cur == [(k["name"], round(k["level"], 2)) for k in keep]:
                log.append(u"stories (v2.11aa): SetStories outran Tapir's %.0f s wait but finished: read back as "
                           u"wanted (story 0 + %d node building floor(s)) after %.0f s in all" % (
                               STORY_TIMEOUT_S, len(keep) - 1, time.time() - t0_))
                return True
            log.append(u"FLAG stories not as wanted after %.0f s (%s; read back %d, wanted %d): the node plans may sit "
                       u"on the wrong story" % (time.time() - t0_, u"%s" % ex, len(cur), len(keep)))
        except Exception as ex2:
            if _ac_gone(ex2):
                raise
            log.append(u"FLAG stories not set in %.0f s (%s; not read back: %s): the node plans may sit on the wrong "
                       u"story" % (time.time() - t0_, u"%s" % ex, ex2))
        return False
    if isinstance(r, dict) and r.get("success") is False:
        log.append(u"FLAG stories not set (%s): plans drawn by the node scripts" % json.dumps(r)[:160])
        return False
    log.append(u"stories: story 0 + %d node building floor(s) (%s), level lines off in the sections; %.0f s" % (
        len(keep) - 1, u", ".join(u"%s %+.2f" % (k["name"], k["level"]) for k in keep[1:]), time.time() - t0_))
    return True


NB_ROOF_T = 0.25                                     # v1.43: m, node roof facet thickness (the old mesh skirt)


def build_nodes(ac, miss, log, xy, z0, NB):
    """the node buildings in Archicad (DESIGN, as the node slides and the perspectives): stone plinth, floor slabs,
    walls bay by bay (glazed every other bay, a window per storey), room partitions by area along the length, folded
    roof facets (meshes, as the canopies); N4 = the raised canopy platform (deck on columns, folded roof)"""
    made, plin, slabs, walls, parts, facets, cols = [], [], [], [], [], [], []
    n_fac = 0
    ffr = []                                          # v1.43: (plan points, heights) per facet, for the Roof tool
    NB = [b for b in NB if not b.get("mesh")]         # v2.16: the buildings he drew are built by build_design_nodes
    for b in NB:
        c, u, w, L, D = b["c"], b["u"], b["w"], b["L"], b["D"]
        nb, nf, hs, PL, RISE = int(b["nb"]), max(1, int(b["nf"])), b["storey"], b["plinth"], b["rise"]
        P = lambda t, s: (c[0] + u[0] * t + w[0] * s, c[1] + u[1] * t + w[1] * s)
        zp = b["ground"] + PL
        foot = [P(-L / 2, -D / 2), P(L / 2, -D / 2), P(L / 2, D / 2), P(-L / 2, D / 2)]
        plin.append(dict(level=round(zp - z0, 3), thickness=round(PL + 0.5, 3), polygonCoordinates=[xy(q) for q in foot]))
        if b.get("canopy"):
            top = zp + hs
            slabs.append(dict(level=round(top - z0, 3), thickness=NB_SLAB_M, polygonCoordinates=[xy(q) for q in foot]))
            for k in range(nb + 1):
                for s in (-D / 2 + 0.4, D / 2 - 0.4):
                    q = P(-L / 2 + k * L / nb, s)
                    cols.append(dict(coordinates=dict(xy(q), z=round(zp - z0, 3)), height=round(top - NB_SLAB_M - zp, 3),
                                     circleBased=True, width=0.30))
                    cols.append(dict(coordinates=dict(xy(q), z=round(top - z0, 3)), height=2.3, circleBased=True,
                                     width=0.24))
            rz = top + 2.3
        else:
            top = zp + nf * hs
            for j in range(1, nf + 1):
                slabs.append(dict(level=round(zp + j * hs - z0, 3), thickness=NB_SLAB_M,
                                  polygonCoordinates=[xy(q) for q in foot]))
            gl_ = [(((k + 0.5) * L / nb), L / nb, 1, hs) for k in range(nb) if k % 2]   # v1.71: glass bays
            for j_ in range(nf):                          # v1.72: one wall per side per storey
                for s in (-D / 2, D / 2):                 # v1.71: one wall per long side (was one per bay)
                    walls.append((dict(begCoordinate=xy(P(-L / 2, s)), endCoordinate=xy(P(L / 2, s)),
                                       zCoordinate=round(zp + j_ * hs - z0, 3), height=round(hs, 3), thickness=NB_WALL_M,
                                       referenceLineLocation="Center", _house=True),   # v2.16: centre lines that meet
                                  gl_ or None))                                          # at the corners, so Archicad joins them
                for t_ in (-L / 2, L / 2):
                    walls.append((dict(begCoordinate=xy(P(t_, -D / 2)), endCoordinate=xy(P(t_, D / 2)),
                                       zCoordinate=round(zp + j_ * hs - z0, 3), height=round(hs, 3), thickness=NB_WALL_M,
                                       referenceLineLocation="Center", _house=True),
                                  None))
            for j, fl in enumerate(b.get("floors") or []):
                t_ = -L / 2
                for _n, a_ in fl[:-1]:
                    t_ += a_ / D
                    if t_ < L / 2 - 0.5:
                        parts.append(dict(begCoordinate=xy(P(t_, -D / 2)), endCoordinate=xy(P(t_, D / 2)),
                                          zCoordinate=round(zp + j * hs - z0, 3), height=round(hs - NB_SLAB_M, 3),
                                          thickness=NB_PART_M, referenceLineLocation="Center"))
            rz = top
        ax = [(-L / 2 + L * kk / (2.0 * nb), rz + (RISE if kk % 2 else 0.0)) for kk in range(2 * nb + 1)]
        for kk in range(2 * nb):                          # folded roof: valleys at bay ends, ridges at bay middles
            (ta, za), (tb, zb) = ax[kk], ax[kk + 1]
            for s in (-D / 2, D / 2):
                pa, pb, ma, mb = P(ta, s), P(tb, s), P(ta, 0.0), P(tb, 0.0)
                ffr.append(([pa, pb, mb], [rz, rz, zb]))      # v1.43: for the Roof tool
                ffr.append(([pa, mb, ma], [rz, zb, za]))
                facets.append(dict(level=0.0, polygonCoordinates=[dict(xy(pa), z=round(rz - z0, 3)),
                                                                   dict(xy(pb), z=round(rz - z0, 3)),
                                                                   dict(xy(mb), z=round(zb - z0, 3))]))
                facets.append(dict(level=0.0, polygonCoordinates=[dict(xy(pa), z=round(rz - z0, 3)),
                                                                   dict(xy(mb), z=round(zb - z0, 3)),
                                                                   dict(xy(ma), z=round(za - z0, 3))]))
    if not NB:
        return made
    if "CreateSlabs" not in miss:
        made += [g for g in _reg_ops(ac.create("CreateSlabs", "slabsData", plin, u"node buildings: stone plinths"), plin) if g]
        made += [g for g in ac.create("CreateSlabs", "slabsData", slabs, u"node buildings: floor and roof slabs") if g]
    if "CreateWalls" not in miss and walls:
        wg = ac.create("CreateWalls", "wallsData", [w_ for w_, _g in walls], u"node buildings: walls")
        made += [g for g in wg if g]
        wins = []
        for g, (_w, gl) in zip(wg, walls):
            if not g or not gl:
                continue
            Lw_ = math.hypot(_w["endCoordinate"]["x"] - _w["begCoordinate"]["x"],
                             _w["endCoordinate"]["y"] - _w["begCoordinate"]["y"])
            wins += [dict(ownerWallId={"guid": g}, width=round(max(1.0, ln - 0.8), 2),   # v1.71: each glass bay
                          height=round(hs_ - NB_GLASS_SILL_M - NB_GLASS_HEAD_M, 2),
                          sillHeight=round(j * hs_ + NB_GLASS_SILL_M, 2),
                          centerOffset=round((Lw_ - co_) if _w.get("_rev") else co_, 2))   # v2.13: drawn the other way
                     for co_, ln, nf_, hs_ in gl for j in range(nf_)]
        if wins and "CreateWindows" not in miss:
            made += [g for g in ac.create("CreateWindows", "windowsData", wins, u"node buildings: glazed bays") if g]
        if parts:
            made += [g for g in ac.create("CreateWalls", "wallsData", parts, u"node buildings: room partitions") if g]
    try:
        if cols:
            made += [g for g in ac.create("CreateColumns", "columnsData", cols, u"node N4 platform columns") if g]
    except Exception as ex:
        log.append(u"FLAG N4 platform columns not made (%s)" % ex)
    if facets and "CreateRoofs" not in miss:          # v1.43: Roof tool, one single-plane roof per facet
        rr_, mm_ = [], []
        for (P3, Z3), m_ in zip(ffr, facets):
            fr = _facet_roof(P3, Z3, (1.0, 0.0))      # v2.16: Z3 = the facet's UNDERSIDE, so the folded roof stands ON
            if fr and abs(area(P3)) >= 0.05:          # the top slab / the N4 posts (it was sunk NB_ROOF_T into them)
                rr_.append(_roof(xy, z0, P3, Z3, fr, NB_ROOF_T))
                mm_.append(m_)
        rg_ = ac.create("CreateRoofs", "roofsData", rr_, u"node buildings: folded roof facets (Roof tool, single-plane)") \
            if rr_ else []
        made += [g for g in rg_ if g]
        _chk(ac, log, u"node buildings: folded roof facets", rr_, rg_)
        n_fac = len(facets)
        facets = (_refused(ac, mm_, rg_) if rg_ else list(mm_)) + [m_ for m_ in facets if not any(m_ is x for x in mm_)]
        if facets:
            log.append(u"FLAG %d node roof facet(s) refused as roofs: built as meshes" % len(facets))
    if "CreateMeshes" not in miss and facets:
        ok = False
        for st in ("SurfaceOnlyWithoutSkirt", "SurfaceOnly", "SolidBodyWithSkirt"):
            g = ac.create("CreateMeshes", "meshesData", [dict(facets[0], skirtType=st, skirtLevel=0.25)],
                          u"node roof facet test (%s)" % st)
            if g and g[0]:
                made += g
                made += [g_ for g_ in ac.create("CreateMeshes", "meshesData",
                                                [dict(m, skirtType=st, skirtLevel=0.25) for m in facets[1:]],
                                                u"node buildings: folded roof facets") if g_]
                ok = True
                break
        if not ok:
            log.append(u"FLAG node roof facets refused by Archicad (meshes): flat roof slabs only")
    log.append(u"node buildings built (DESIGN): %s; %d plinths, %d slabs, %d walls, %d partitions, %d roof facets, "
               u"%d columns" % (u", ".join(u"%s %.0fx%.0f m" % (b["node"], b["L"], b["D"]) for b in NB), len(plin),
                                len(slabs), len(walls), len(parts), n_fac, len(cols)))
    return made


# ================================================================ v1.16: his masterplan in Archicad (Aras 15 Nov 17:32
# UTC "make sure archicad drawing is %100 pinpoint accurate to our masterplan"): every master.svg piece inside the
# working area as an Archicad slab on his own points (MasterplanBase cache, survey m), then read back and measured
# ================================================================ v2.16: his drawn buildings (masterplan layer "desings")
# Aras 26 Nov 20:06-20:09 UTC: "model the proposal in more detail, close to the published drawings", "roof facets must
# share edges", "blue triangles = glass with studs / mullions", "columns more detailed". His desings layer holds the roof
# plans of his buildings: a filled outline, fold lines, facet outlines, blue glass areas with mullion lines. v2.16 builds
# each of them as drawn: walls on the outline, the roof cut into triangle facets along his lines (one shared point
# set, so the facets share their edges), a steel frame member under every facet edge, glass facets with his mullion
# lines as mullions, steel columns under the frame. Heights are NOT in the drawing: ALL ASSUMED (below).
NR_KEY = u"desings"
NR_OUT_TOL = 0.15                                 # m, the built outline within this of his drawn line (curves as chords)
NR_WELD = 0.7                                     # m, drawn points closer than this to another / to the outline are one point
NR_MIN_OUT, NR_MIN_GLASS, NR_MIN_FOLD = 200.0, 20.0, 6.0   # m2 a building outline, m2 a glass / facet area, m a fold line
NR_SLOPE_DEG, NR_RISE_MAX = 8.0, 3.0              # ASSUMED: every facet falls to the eave, at most 8 deg (as the canopies), ridge at most 3 m up
NR_T, NR_GL_T = 0.20, 0.03                        # ASSUMED: roof skin, glass
NR_FR_W, NR_FR_H = 0.20, 0.40                     # ASSUMED: steel frame member under every facet edge
NR_MULL_W = 0.06                                  # ASSUMED: glass roof mullion width (its depth = skin - glass)
NR_COL_W, NR_COL_SP, NR_COL_IN, NR_COL_MAX = 0.40, 6.0, 3.0, 12.0   # ASSUMED: round steel column; m apart at least; m inside the outline; m of frame between two
NR_PLATE_W, NR_PLATE_T = 0.7, 0.03                # ASSUMED: steel base plate under every column
NR_FLOOR_UP = 0.15                                # ASSUMED: floor this far over the ground it stands on (its 80 % highest point)
NR_BAY, NR_DOOR_W, NR_DOOR_H = 3.0, 1.8, 2.3      # ASSUMED: facade bay (every other one glazed), entrance door
_MPJ = []


def _mp_json():
    """v2.16: the MasterplanBase cache, read once per run (it is 70 MB; three steps each read it before)"""
    if not _MPJ:
        with open(os.path.join(BERGAMA_ROOT, "cached", "bergama_masterplanbase", "masterplan.json"), encoding="utf-8") as f:
            _MPJ.append(json.load(f))
    return _MPJ[0]


def _bluish(h):
    """v2.16: one of his glass blues (clearly more blue than red, not green)"""
    try:
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    except Exception:
        return False
    return b - r >= 15 and b >= g - 8


def _bary_z(P3, Z3, p):
    """v2.16: the height of the plane through the triangle (plan P3, heights Z3) at plan point p"""
    (x1, y1), (x2, y2), (x3, y3) = P3
    d = (y2 - y3) * (x1 - x3) + (x3 - x2) * (y1 - y3)
    if abs(d) < 1e-12:
        return Z3[0]
    l1 = ((y2 - y3) * (p[0] - x3) + (x3 - x2) * (p[1] - y3)) / d
    l2 = ((y3 - y1) * (p[0] - x3) + (x1 - x3) * (p[1] - y3)) / d
    return l1 * Z3[0] + l2 * Z3[1] + (1.0 - l1 - l2) * Z3[2]


def design_roofs(log, S_):
    """v2.16: his drawn buildings: [dict(poly outline, glass [polygons], facet [polygons], folds [lines], mull
    [lines])] (shapely, survey m). Outline = a filled, not blue ring of NR_MIN_OUT m2 or more that lies in no bigger
    one; glass = the blue filled rings in it; facet = his other rings in it; mullions = his lines inside a glass
    area; folds = his other lines of NR_MIN_FOLD m or more"""
    sg_ = S_[1]
    P = []
    for key, pieces in (_mp_json().get("layers") or {}).items():
        if key.split("/")[-1] == NR_KEY:
            P += pieces
    rings, lines = [], []
    for p in P:
        q = [tuple(v[:2]) for v in p[4]]
        if p[0] == "r" and len(q) >= 3:
            try:
                g = sg_.Polygon(q).buffer(0)
            except Exception:
                continue
            if not g.is_empty and g.geom_type == "Polygon":
                rings.append((g.area, g, p[1]))
        elif p[0] == "l" and len(q) >= 2:
            lines.append(sg_.LineString(q))
    rings.sort(key=lambda r: -r[0])
    outl = []
    for a, g, f in rings:
        if a >= NR_MIN_OUT and f and not _bluish(f) and not any(o.contains(g.representative_point()) for o in outl):
            outl.append(g)
    n_cut_, a_cut_ = 0, 0.0
    org_ = list(outl)                                     # the rings as he drew them (not pieces of themselves below)
    for k_, g in enumerate(outl):                         # each outline as it is built (curves as chords), so the cut
        g2_ = g.simplify(NR_OUT_TOL)                      # below is made on the very lines the walls stand on
        if g2_.geom_type == "Polygon" and not g2_.is_empty:
            outl[k_] = g2_
    for k_ in range(1, len(outl)):                        # v2.16ah (v2.16ag model: the N1 / N1b outlines lie 0.19 m
        for o_ in outl[:k_]:                              # in each other along 13 m, so their plinths overlapped
            a_ = outl[k_].intersection(o_).area           # 1.63 m2): a smaller outline lying partly in a bigger one
            if a_ <= HOUSE_OVER_M2:                       # is cut back to its outline; they share that line
                continue
            g_ = outl[k_].difference(o_)
            gs_ = [x_ for x_ in getattr(g_, "geoms", [g_]) if x_.geom_type == "Polygon" and x_.area >= NR_MIN_OUT]
            if gs_:
                outl[k_] = max(gs_, key=lambda x_: x_.area)
                n_cut_ += 1
                a_cut_ += a_
    if n_cut_:
        log.append(u"his buildings (v2.16ah): %d outline(s) lying partly in a bigger one cut back to its outline "
                   u"(%.2f m2 no longer built twice)" % (n_cut_, a_cut_))
    out = []
    for O, O0_ in zip(outl, org_):
        Ob = O.buffer(1.0)
        ins = [(a, g, f) for a, g, f in rings if g is not O0_ and a >= NR_MIN_GLASS and Ob.contains(g)]
        glass = [g for a, g, f in ins if f and _bluish(f)]
        ln = [l for l in lines if Ob.contains(l)]
        mull = [l for l in ln if any(g.buffer(0.5).contains(l) for g in glass)]
        out.append(dict(poly=O, simple=True, glass=glass, facet=[g for a, g, f in ins if not (f and _bluish(f))], mull=mull,
                        folds=[l for l in ln if l.length >= NR_MIN_FOLD and not any(l is m for m in mull)]))
    log.append(u"his buildings (v2.16, masterplan layer %s): %d piece(s) read, %d building outline(s): %s" % (
        NR_KEY, len(P), len(out), u"; ".join(u"%.0f m2 with %d fold line(s), %d facet outline(s), %d glass area(s) of %.0f "
                                             u"m2, %d mullion line(s)" % (d["poly"].area, len(d["folds"]), len(d["facet"]),
                                                                          len(d["glass"]), sum(g.area for g in d["glass"]),
                                                                          len(d["mull"])) for d in out) or u"none"))
    return out


def _weld(segs, fixed, ext, sg_, tol):
    """v2.16: 2-point segments with every end that lies within tol of an earlier end moved onto it (the outline
    corners come first and never move; an end within tol of the outline moves onto it): (segments, anything moved)"""
    reps = list(fixed)
    mp = dict((p, p) for p in fixed)
    ch = False
    for s in segs:
        for p in s:
            if p in mp:
                continue
            q = min(reps, key=lambda r: (r[0] - p[0]) ** 2 + (r[1] - p[1]) ** 2) if reps else None
            if q is not None and math.hypot(q[0] - p[0], q[1] - p[1]) < tol:
                mp[p] = q
                ch = True
                continue
            e = ext.interpolate(ext.project(sg_.Point(p)))
            if 1e-9 < math.hypot(e.x - p[0], e.y - p[1]) < tol:
                mp[p] = (e.x, e.y)
                ch = True
            else:
                mp[p] = p
            reps.append(mp[p])
    return [(mp[a], mp[b]) for a, b in segs if mp[a] != mp[b]], ch


def _fold_mesh(S_, d):
    """v2.16: his roof outline cut into triangle facets along his fold lines and his glass / facet outlines, all on
    ONE point set (every facet edge is shared by the two facets beside it): dict(ring outline CCW, V [(x, y)],
    T [(i, j, k, glass?)] CCW, rise [m over the eave per point: 0 on the outline, rising NR_SLOPE_DEG inwards, at
    most NR_RISE_MAX], cells); None when it cannot be made"""
    shapely, sg_, so_ = S_[0], S_[1], S_[2]
    O = d["poly"] if d.get("simple") else d["poly"].simplify(NR_OUT_TOL)   # v2.16ah: design_roofs has done it
    if O.geom_type != "Polygon" or O.is_empty or not hasattr(shapely, "constrained_delaunay_triangles"):
        return None
    O = sg_.polygon.orient(sg_.Polygon(O.exterior), 1.0)
    ext = O.exterior
    fixed = [tuple(p) for p in ext.coords[:-1]]
    lw = []
    for l in d["folds"]:
        c = list(l.simplify(NR_OUT_TOL).coords)
        for a, b, at in ((c[-2], c[-1], len(c)), (c[1], c[0], 0)):   # both ends run 0.8 m on, to reach what they meet
            L = math.hypot(b[0] - a[0], b[1] - a[1])                 # (the far end first, so its index still holds)
            if L > 1e-6:
                c.insert(at, (b[0] + (b[0] - a[0]) / L * 0.8, b[1] + (b[1] - a[1]) / L * 0.8))
        lw.append(sg_.LineString(c))
    lw += [g.simplify(NR_OUT_TOL).exterior for g in d["glass"] + d["facet"]]
    Oi = O.buffer(0.01)
    segs = [(fixed[i], fixed[(i + 1) % len(fixed)]) for i in range(len(fixed))]
    for x in lw:
        y = x.intersection(Oi)
        for g in (getattr(y, "geoms", None) or [y]):
            if g.geom_type in ("LineString", "LinearRing") and not g.is_empty:
                c = [tuple(p) for p in g.coords]
                segs += list(zip(c, c[1:]))
    for _it in range(5):                                  # weld, cut every line at every crossing, weld the new points
        segs, _ch = _weld(segs, fixed, ext, sg_, NR_WELD)
        U = so_.unary_union([sg_.LineString(s) for s in segs])
        s2 = []
        for g in (getattr(U, "geoms", None) or [U]):
            c = [tuple(p) for p in g.coords]
            s2 += list(zip(c, c[1:]))
        segs, ch = _weld(s2, fixed, ext, sg_, NR_WELD)
        if not ch:
            break
    U = so_.unary_union([sg_.LineString(s) for s in segs])
    cells = [c for c in so_.polygonize(U) if Oi.contains(c.representative_point()) and c.area > 0.02]
    V, ix, T = [], {}, []

    def vid(p):
        k = (round(p[0], 3), round(p[1], 3))
        if k not in ix:
            ix[k] = len(V)
            V.append(k)
        return ix[k]
    for c in cells:
        for t in shapely.constrained_delaunay_triangles(c).geoms:
            q = list(t.exterior.coords)[:3]
            a2 = (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0])
            if abs(a2) < 0.04:
                continue
            if a2 < 0:
                q = q[::-1]
            m = sg_.Point((q[0][0] + q[1][0] + q[2][0]) / 3.0, (q[0][1] + q[1][1] + q[2][1]) / 3.0)
            T.append((vid(q[0]), vid(q[1]), vid(q[2]), any(g.contains(m) for g in d["glass"])))
    if not T:
        return None
    tn = math.tan(math.radians(NR_SLOPE_DEG))
    rise = [min(NR_RISE_MAX, tn * ext.distance(sg_.Point(v))) for v in V]
    return dict(ring=fixed, V=V, T=T, rise=[0.0 if z < 0.02 else round(z, 3) for z in rise], cells=len(cells))


def _nb_take_roofs(NB, tin, ox, oy, log):
    """v2.16: each of his drawn buildings (design_roofs) goes to the nearest node; the biggest one of a node IS that
    node's building from now on (its outline, long axis and ground replace the box the Perspectives script had
    placed; rooms, floors and storey height stay the node's), any further one is built beside it as "<node>b" (one
    storey, no rooms). Ground = the smoothed survey under it; floor = NR_FLOOR_UP over its 80 % highest ground"""
    S_ = _shp()
    if not NB or not S_:
        return
    sg_ = S_[1]
    try:
        DR = design_roofs(log, S_)
    except Exception as ex:
        log.append(u"FLAG his buildings (v2.16) not read (%s: %s): the node buildings stay boxes" % (type(ex).__name__, ex))
        return
    msg = []
    for d in sorted(DR, key=lambda d_: -d_["poly"].area):
        m = _fold_mesh(S_, d)
        if not m:
            log.append(u"FLAG his building of %.0f m2 at %.0f,%.0f: its roof could not be cut into facets (shapely 2.1+ "
                       u"needed): not built" % (d["poly"].area, d["poly"].centroid.x, d["poly"].centroid.y))
            continue
        O = sg_.Polygon(m["ring"])
        b0 = min(NB, key=lambda b_: O.distance(sg_.Point(b_["c"][0], b_["c"][1])) if not b_.get("extra") else 1e18)
        if b0.get("mesh"):
            b = dict(node=b0["node"] + u"b", extra=True, canopy=False, nf=1, nb=1, storey=b0["storey"], rise=0.0,
                     floors=[])
            NB.append(b)
        else:
            b = b0
        R4 = list(O.minimum_rotated_rectangle.exterior.coords)[:4]
        e1 = (R4[1][0] - R4[0][0], R4[1][1] - R4[0][1])
        e2 = (R4[2][0] - R4[1][0], R4[2][1] - R4[1][1])
        l1, l2 = math.hypot(*e1), math.hypot(*e2)
        (eu, L_), (ew, D_) = ((e1, l1), (e2, l2)) if l1 >= l2 else ((e2, l2), (e1, l1))
        gs = [g for g in (tin.z(q[0] - ox, q[1] - oy) for q in _bed_samples(O, 4.0)) if g is not None]
        if not gs:
            log.append(u"FLAG his building %s: no survey ground under it: not built" % b["node"])
            if b is not b0:
                NB.remove(b)
            continue
        gs.sort()
        b.update(mesh=dict(V=m["V"], T=m["T"], rise=m["rise"]),
                 glass=[[tuple(p) for p in g.exterior.coords] for g in d["glass"]],
                 mull=[[tuple(p) for p in l.coords] for l in d["mull"]],
                 foot=[[p[0], p[1]] for p in m["ring"]],
                 c=[(R4[0][0] + R4[2][0]) / 2.0, (R4[0][1] + R4[2][1]) / 2.0],
                 u=[eu[0] / L_, eu[1] / L_], w=[ew[0] / D_, ew[1] / D_], L=L_, D=D_,
                 ground=gs[int(0.8 * (len(gs) - 1))], gmin=gs[0], plinth=NR_FLOOR_UP)
        msg.append(u"%s %.0f m2 (%d outline points, %d facets of which %d glass, floor %.2f, ground under it %.2f to "
                   u"%.2f)" % (b["node"], O.area, len(m["ring"]), len(m["T"]), sum(1 for t in m["T"] if t[3]),
                               b["ground"] + b["plinth"], gs[0], gs[-1]))
    if msg:
        log.append(u"his buildings (v2.16): built as he drew them, each on its own outline: %s; the nodes without a "
                   u"drawing of his keep their box: %s" % (u"; ".join(msg), u", ".join(
                       b["node"] for b in NB if not b.get("mesh")) or u"none"))


def build_design_nodes(ac, miss, log, xy, z0, NB):
    """v2.16: his drawn buildings in Archicad, bottom up, every part standing on the one under it: stone plinth (top =
    floor) cutting the ground; walls on his outline (centre lines meeting at the corners, so Archicad joins them),
    one per side per storey, every other NR_BAY bay glazed, one entrance door; floor slabs bearing half into the
    walls; room partitions across the long axis by the node's room areas; steel columns on base plates on the
    plinth; a steel frame member under EVERY facet edge (the eave members on the wall tops, the inner ones on the
    columns); the roof skin facets on the frame; his blue areas as glass facets, flush with the skin top, on his
    mullion lines as mullions that rest on the frame. Returns the new element guids"""
    S_ = _shp()
    DN = [b for b in NB if b.get("mesh")]
    if not DN or not S_:
        return []
    sg_ = S_[1]
    made = []
    plin, slabs, walls, parts, skin, glass, frame, mulls, cols, plates = [], [], [], [], [], [], [], [], [], []
    wwin, door = [], {}                                   # per wall: its glazed bays [(centre offset, width)]; wall index -> door offset
    info = []
    for b in DN:
        V, T, rise = b["mesh"]["V"], b["mesh"]["T"], b["mesh"]["rise"]
        R = [tuple(q[:2]) for q in b["foot"]]
        O = sg_.Polygon(R)
        ext = O.exterior
        nf, hs = max(1, int(b["nf"])), float(b["storey"])
        zp = b["ground"] + b["plinth"]                    # floor
        zw = zp + nf * hs                                 # wall top
        ze = zw + NR_FR_H                                 # frame top = skin underside at the eave
        zv = [ze + r for r in rise]
        A = lambda z: round(z - z0, 3)
        plin.append(dict(level=A(zp), thickness=round(zp - b["gmin"] + 0.5, 3), polygonCoordinates=[xy(q) for q in R],
                         _zz=(A(b["gmin"] - 0.5), A(zp))))

        def ring_in(dist):                                # the outline pulled in (mitred), biggest piece, CCW
            g = O.buffer(-dist, join_style=2)
            g = max(getattr(g, "geoms", None) or [g], key=lambda x: x.area)
            return [tuple(p) for p in sg_.polygon.orient(g, 1.0).exterior.coords[:-1]] if not g.is_empty else []
        Rc = ring_in(NB_WALL_M / 2.0)                     # wall centre line = floor slab edge (bearing half in)
        for j in range(1, nf):
            slabs.append(dict(level=A(zp + j * hs), thickness=NB_SLAB_M, polygonCoordinates=[xy(q) for q in Rc],
                              _zz=(A(zp + j * hs - NB_SLAB_M), A(zp + j * hs))))
        w0 = len(walls)
        for j in range(nf):
            for a, c in zip(Rc, Rc[1:] + Rc[:1]):
                Lw = math.hypot(c[0] - a[0], c[1] - a[1])
                if Lw < 0.3:
                    continue
                walls.append(dict(begCoordinate=xy(a), endCoordinate=xy(c), zCoordinate=A(zp + j * hs), height=round(hs, 3),
                                  thickness=NB_WALL_M, referenceLineLocation="Center", _house=True,
                                  _zz=(A(zp + j * hs), A(zp + (j + 1) * hs))))
                nb_ = int(Lw // NR_BAY)
                wwin.append([((k + 0.5) * Lw / nb_, Lw / nb_ - 0.8) for k in range(0, nb_, 2)] if nb_ else [])
        g0 = [i for i in range(w0, len(walls)) if walls[i]["zCoordinate"] == A(zp) and wwin[i]]
        if g0:                                            # the entrance: the first glazed bay of the longest ground-floor wall
            i_ = max(g0, key=lambda i: math.hypot(walls[i]["endCoordinate"]["x"] - walls[i]["begCoordinate"]["x"],
                                                  walls[i]["endCoordinate"]["y"] - walls[i]["begCoordinate"]["y"]))
            door[i_] = wwin[i_].pop(0)[0]
        Pin = O.buffer(-NB_WALL_M, join_style=2)          # the rooms: the floor cut across the long axis by room area
        u_, c_ = b["u"], b["c"]
        for j, fl in enumerate((b.get("floors") or [])[:nf]):
            tot = sum(a_ for _n, a_ in fl) or 1.0
            acc = 0.0
            for _n, a_ in fl[:-1]:
                acc += a_
                lo, hi = -b["L"], b["L"]
                for _i in range(40):                      # the cut where the floor area before it = the rooms before it
                    t_ = (lo + hi) / 2.0
                    hp = sg_.Polygon([(c_[0] + u_[0] * tt + b["w"][0] * ss, c_[1] + u_[1] * tt + b["w"][1] * ss)
                                      for tt, ss in ((-2 * b["L"], -2 * b["L"]), (t_, -2 * b["L"]), (t_, 2 * b["L"]),
                                                     (-2 * b["L"], 2 * b["L"]))])
                    if Pin.intersection(hp).area < acc / tot * Pin.area:
                        lo = t_
                    else:
                        hi = t_
                cut = Pin.intersection(sg_.LineString([
                    (c_[0] + u_[0] * t_ - b["w"][0] * 2 * b["L"], c_[1] + u_[1] * t_ - b["w"][1] * 2 * b["L"]),
                    (c_[0] + u_[0] * t_ + b["w"][0] * 2 * b["L"], c_[1] + u_[1] * t_ + b["w"][1] * 2 * b["L"])]))
                for g in (getattr(cut, "geoms", None) or [cut]):
                    if g.geom_type == "LineString" and g.length >= 1.0:
                        hp_ = hs - (NB_SLAB_M if j < nf - 1 else 0.0)
                        parts.append(dict(begCoordinate=xy(g.coords[0]), endCoordinate=xy(g.coords[-1]),
                                          zCoordinate=A(zp + j * hs), height=round(hp_, 3), thickness=NB_PART_M,
                                          referenceLineLocation="Center", _house=True,
                                          _zz=(A(zp + j * hs), A(zp + j * hs + hp_))))
        # the roof: skin and glass facets, the frame under every facet edge, mullions
        ML = [sg_.LineString(l) for l in b.get("mull") or []]
        edges, thin, n_gl0 = {}, set(), len(glass)
        for i, j, k, gl in T:
            P3 = [V[i], V[j], V[k]]
            Ls = sorted((math.hypot(V[q][0] - V[p][0], V[q][1] - V[p][1]), min(p, q), max(p, q))
                        for p, q in ((i, j), (j, k), (k, i)))
            for _l, p, q in Ls:
                edges[(p, q)] = edges.get((p, q), False) or gl
            if abs(area(P3)) * 2.0 / Ls[2][0] < 2.0 * NR_FR_W:   # a sliver: its two short sides carry it, no third
                thin.add((Ls[2][1], Ls[2][2]))                   # member a hand's width beside them
            up = (NR_T - NR_GL_T) if gl else 0.0
            Zs = [zv[i] + up, zv[j] + up, zv[k] + up]
            fr = _facet_roof(P3, Zs, u_)
            if not fr:
                continue
            if not gl:
                skin.append(_roof(xy, z0, P3, Zs, fr, NR_T))
                continue
            glass.append(_roof(xy, z0, P3, Zs, fr, NR_GL_T, _mat="roof_glass"))
            tri = sg_.Polygon(P3)
            for l in ML:                                  # his mullion lines, cut at this facet: top = glass underside
                x = l.intersection(tri)
                for g in (getattr(x, "geoms", None) or [x]):
                    if g.geom_type == "LineString" and g.length >= 0.3:
                        a_, c2 = g.coords[0], g.coords[-1]
                        mulls.append(_beam(xy, z0, a_, c2, _bary_z(P3, Zs, a_), _bary_z(P3, Zs, c2), NR_MULL_W,
                                           round(NR_T - NR_GL_T, 3)))
        for (p, q) in sorted(edges):
            a, c = V[p], V[q]
            Le = math.hypot(c[0] - a[0], c[1] - a[1])
            on_out = rise[p] == 0.0 and rise[q] == 0.0 and ext.distance(sg_.Point((a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0)) < 0.05
            if Le < 0.5 or (p, q) in thin:
                continue
            if edges[(p, q)]:                             # an edge of a glass facet: a glazing bar on the frame member
                up = NR_T - NR_GL_T                       # carries the glass edge (same depth as the mullions)
                mulls.append(_beam(xy, z0, a, c, zv[p] + up, zv[q] + up, NR_MULL_W, round(up, 3)))
            if not on_out:
                frame.append(_beam(xy, z0, a, c, zv[p], zv[q], NR_FR_W, NR_FR_H))
        Rf = ring_in(NR_FR_W / 2.0)                       # the eave members: on the wall tops, outer face = wall face
        for a, c in zip(Rf, Rf[1:] + Rf[:1]):
            if math.hypot(c[0] - a[0], c[1] - a[1]) >= 0.3:
                frame.append(_beam(xy, z0, a, c, ze, ze, NR_FR_W, NR_FR_H))
        # columns: under the inner frame points, then along long inner members; each on a base plate on the plinth
        cand = sorted(((ext.distance(sg_.Point(V[i])), V[i], zv[i]) for i in range(len(V)) if rise[i] > 0.0),
                      key=lambda r: -r[0])
        for (p, q) in sorted(edges):
            a, c = V[p], V[q]
            Le = math.hypot(c[0] - a[0], c[1] - a[1])
            n_ = 0 if (p, q) in thin else int(math.ceil(Le / NR_COL_MAX))
            for k in range(1, n_):
                f = k / float(n_)
                pt = (a[0] + (c[0] - a[0]) * f, a[1] + (c[1] - a[1]) * f)
                cand.append((ext.distance(sg_.Point(pt)), pt, zv[p] + (zv[q] - zv[p]) * f))
        put = []
        for dd, pt, zt in cand:
            if dd < NR_COL_IN or not O.contains(sg_.Point(pt)) or any(math.hypot(pt[0] - o[0], pt[1] - o[1]) < NR_COL_SP for o in put):
                continue
            put.append(pt)
            zb, zc = zp + NR_PLATE_T, zt - NR_FR_H        # plate top, frame underside
            plates.append(dict(level=A(zb), thickness=NR_PLATE_T, polygonCoordinates=[
                xy((pt[0] + sx * NR_PLATE_W / 2.0, pt[1] + sy * NR_PLATE_W / 2.0)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                _zz=(A(zp), A(zb))))
            cols.append(dict(coordinates=dict(xy(pt), z=A(zb)), height=round(zc - zb, 3), circleBased=True, width=NR_COL_W,
                             _zz=(A(zb), A(zc))))
        if b.get("glass") and len(glass) == n_gl0:
            log.append(u"FLAG his building %s: none of its %d glass area(s) became a glass facet" % (b["node"], len(b["glass"])))
        info.append(u"%s: floor %.2f, %d storey(s) of %.1f m, wall top %.2f, eave %.2f, ridge %.2f, plinth %.2f to %.2f m "
                    u"deep%s" % (b["node"], zp, nf, hs, zw, ze + NR_T, max(zv) + NR_T, zp - b["ground"] + 0.5,
                                 zp - b["gmin"] + 0.5, u" (FLAG: over 3 m, the ground falls away under it)"
                                 if zp - b["gmin"] > 3.0 else u""))

    def put_(cmd, key, items, lab, tol=CHK_TOL):
        if not items or cmd in miss:
            return []
        try:
            gs = ac.create(cmd, key, items, lab)
        except Exception as ex:
            log.append(u"FLAG %s not made (%s)" % (lab, ex))
            return []
        made.extend(g for g in gs if g)
        _chk(ac, log, lab, items, gs, tol)
        rf_ = _refused(ac, items, gs)
        if rf_:                                           # v2.16ad: with the first refused one as sent (to find its cause)
            log.append(u"FLAG %s: %d of %d refused by Archicad; the first as sent: %s" % (lab, len(rf_), len(items), json.dumps(
                dict((k_, v_) for k_, v_ in rf_[0].items() if not str(k_).startswith("_")), default=str)[:500]))
        return gs
    _reg_ops(put_("CreateSlabs", "slabsData", plin, u"node buildings: stone plinths (his buildings)"), plin)
    put_("CreateSlabs", "slabsData", slabs, u"node buildings: floor slabs (his buildings)")
    wg = put_("CreateWalls", "wallsData", walls, u"node buildings: walls on his outlines")
    wins, drs = [], []
    for i, g in enumerate(wg):
        if not g:
            continue
        hs_ = walls[i]["height"]
        wins += [dict(ownerWallId={"guid": g}, width=round(wd, 2), height=round(hs_ - NB_GLASS_SILL_M - NB_GLASS_HEAD_M, 2),
                      sillHeight=NB_GLASS_SILL_M, centerOffset=round(co, 2)) for co, wd in wwin[i]]
        if i in door:
            drs.append(dict(ownerWallId={"guid": g}, width=NR_DOOR_W, height=NR_DOOR_H, sillHeight=0.0,
                            centerOffset=round(door[i], 2)))
    put_("CreateWindows", "windowsData", wins, u"node buildings: glazed bays (his buildings)")
    if drs and ac.has("CreateDoors"):
        put_("CreateDoors", "doorsData", drs, u"node buildings: entrance doors")
    put_("CreateWalls", "wallsData", parts, u"node buildings: room partitions (his buildings)")
    put_("CreateSlabs", "slabsData", plates, u"node buildings: column base plates (steel)")
    put_("CreateColumns", "columnsData", cols, u"node buildings: steel columns")
    put_("CreateBeams", "beamsData", frame, u"node buildings: steel roof frame (one member per facet edge)")
    put_("CreateRoofs", "roofsData", skin, u"node buildings: roof skin facets (his drawing, Roof tool)")
    put_("CreateRoofs", "roofsData", glass, u"node buildings: glass roof facets (his blue areas)")
    put_("CreateBeams", "beamsData", mulls, u"node buildings: glass roof mullions (his lines)")
    log.append(u"his buildings built (v2.16): %s. In all %d walls, %d glazed bays, %d entrance door(s), %d partitions, "
               u"%d floor slabs, %d columns on base plates, %d frame members, %d skin facets, %d glass facets, %d "
               u"mullions. ASSUMED (no heights in his drawing): eave on the wall tops, every facet rising %.0f deg "
               u"inwards to at most %.1f m; skin %.2f, glass %.2f, frame %.2f x %.2f, columns %.2f m"
               % (u"; ".join(info), len(walls), len(wins), len(drs), len(parts), len(slabs), len(cols), len(frame),
                  len(skin), len(glass), len(mulls), NR_SLOPE_DEG, NR_RISE_MAX, NR_T, NR_GL_T, NR_FR_W, NR_FR_H, NR_COL_W))
    return made


MP_FILE = os.path.join(BERGAMA_ROOT, "cached", "bergama_masterplanbase", "masterplan.json")
WA_FILE = os.path.join(BERGAMA_ROOT, "cached", "bergama_basemap", "basemap_layers.json")   # calisma = working area
# his layer -> (slab thickness m, top above the ground m): DESIGN values for the model, the outline is his
MP_SLABS = {"teras": (0.40, 0.0), "begum_su_merdiven": (0.40, 0.0), "iskele_kenari": (0.25, 0.0),
            "normal": (0.15, 0.0), "path": (0.15, 0.0), "yeni": (0.10, 0.0), "yol_kenar": (0.15, 0.0),
            "kopruler": (0.50, 0.0), "istinaat": (0.40, 1.0), "kesin_yesil": (0.05, 0.0), "belki_yesil": (0.05, 0.0),
            "su_bitkii": (0.05, 0.0), "su": (0.05, 0.0), "ana_su": (0.05, 0.0),
            "begum_yesil": (0.05, 0.0), "Layer_49": (0.05, 0.0), "master": (0.05, 0.0), "bina_cerceve": (0.15, 0.0),
            "circulation": (0.15, 0.0), "rock": (0.30, 0.0),   # v1.29: his other painted layers; rock = boulders (build_selinos)
            "araba_yolu": (0.15, 0.0), "doldrurma": (0.05, 0.0), "bisiklet": (0.10, 0.0), "sazlik": (0.05, 0.0),
            "Doldurma_renk": (0.05, 0.0), "Layer_50": (0.05, 0.0),
            "sym_deck": (0.15, 0.15), "sym_bed": (0.40, 0.40), "sym_court": (0.10, 0.05), "sym_amphi": (0.40, 0.0)}   # v2.16af: his symbol layers (sizes ASSUMED: SYM_DECK_T, SYM_BED_H, SYM_COURT_T)   # v2.08: drawing-fix fills, built as green   # v1.47: in his 15 Nov masterplan.svg, built as unsure
MP_SKIP = ("kanopi", "teras_-_canopy", "desings", "existing_buildings", "builts2", "existing_roads", "heritage",
           "kizil_avlu", "PLANTING_v13_1", "su_texture")   # v2.11ab: su_texture (his water picture areas: ana_su,
# duzenlenmis) not built as flat slabs any more: the season water bodies are the water (Aras 25 Nov 09:09 UTC "this is
# fucked": a 1,553 m2 duzenlenmis ring stood as one flat slab at 45.5 m over the grass by the river)        # canopies + node buildings built above; context and trees not his
MP_TOL_M = 0.05                                    # FLAG a piece whose Archicad outline is further off than this
MP_MAX_M2 = 100000.0                               # his sheet / picture frames (pages common PC_MP_MAX_M2 order)
SITE_REC = []                                      # (guid, layer, ring) for the read-back
SITE_TOP = []                                      # v2.16ab: (x0, y0, x1, y1, ring, top m, ground cut under it) of his slabs


# ================================================================ v1.29 the whole Selinos (Aras 15 Nov 20:14-20:15 "build
# the selinos with everything in archicad like river bed, reed bed and everything like not a single beat skipped",
# "bridges and etc.")
WATER_CELL_M = 5.0          # m: the water surface is built in cells this size, each at the level interpolated along the river
REED_H_M = 1.5              # m: reed height above the water (or the ground where dry): ASSUMED, no source
REED_MAX_M = 3.66           # v2.16af: m, a reed is at most this tall from its bed (12 ft: USDA NRCS Plant Fact Sheet "Common
#                             reed, Phragmites australis", Description: "The height ranges from 6 to 12 feet."); where the
#                             winter water is deeper, the clump ends under it and shows in the other seasons' water
REED_GRID_M = 2.0           # v2.11ab: m, reed clump spacing inside his su_bitkii rings (ASSUMED)
REED_DRY = []            # v2.12: a few beds with no wet spot (location, ground, water level)
REED_N = [0, 0, 0, 0]       # v2.11ab: beds, clumps, dry spots left out, beds with no wet spot
REED_TALL = [0, 0.0, None]  # v2.16ad: clumps taller than 3 m, the tallest (m), where
REED_CAP = [0, 0]           # v2.16af: clumps kept to REED_MAX_M, those of them ending under the shown water
ROCK_MIN_M2 = 1.0           # m2: his stone / rock pieces from this size are boulders; smaller ones are drawn texture
ROCK_H_MAX = 0.8            # m: boulder height = half the square root of its area, at most this: ASSUMED
TREE_SP = {"trees_plane": (30.0, 0.30, 0.50), "trees_ash": (15.0, 0.35, 0.40),        # (height m, crown bottom as a share
           "trees_stone_pine": (15.0, 0.60, 0.40), "trees_rosemary": (1.0, 0.0, 0.0),  # of the height, trunk m)
           "trees_olive": (5.0, 0.30, 0.30),        # v1.47: his planting olives; 5 m inside 4-8 m (RHS) / 5-10 m (vdberk), R5
           "trees_willow": (10.0, 0.25, 0.40),      # v1.47: his planting willows: height ASSUMED (no research yet), FLAG
           "trees_tamarisk": (4.0, 0.30, 0.20)}     # v1.47: his planting tamarisks: height ASSUMED (no research yet), FLAG
TREE_UNSOURCED = ("trees_willow", "trees_tamarisk", "trees_rosemary")   # v1.47: heights with no source (FLAG in the log)
# v1.46 heights = the lower end of the vdberk mature-height range (research pack v3 R5, one source for all three):
# plane 30-35 m (was 18), ash 15-20 m (15 kept), stone pine 15-25 m (was 14); other sources: plane "to c. 40 m" (TSO),
# ash 20-30 m (EUFORGEN), stone pine 25-30 m (JRC). Crown bottom shares and trunks stay ASSUMED; rosemary ASSUMED
HIST_BRIDGES = (                                     # survey bridge (pair of deck edge lines) nearest to the point
    (u"Ulucami bridge (Roman)", (29846.0, 32277.0), 2,
     u"2 arches ASSUMED: the survey length fits the 'Selinus bridge, 2 x 11.4 m' row of Wikipedia's "
     u"List of Roman bridges, but that row is not confirmed to be this bridge"),
    (u"Üç Kemer bridge", (30294.0, 31792.0), 3, u"3 arches from its name ('three arches')"))
BR_PIER_M = 1.5             # m: pier thickness between arches: ASSUMED
BR_DECK_M = 0.8             # m: deck + fill over the arch crown: ASSUMED
BR_SEG = 36                 # slabs per arch (the arch soffit in steps); v1.69: 36 (was 12, visibly stepped)
BR_SPAN_MAX = 25.0          # m: a new bridge longer than this gets piers at most this far apart: ASSUMED
BR_NEW_PIER_M = 1.0         # m: new bridge pier thickness: ASSUMED
BANK_WALL_T = 0.40          # m: bank wall (istinaat) thickness (his MP_SLABS value)
BANK_WALL_UP = 1.0          # m: bank wall top above the higher side where the two sides are level (MP_SLABS value)
SEL = {}                    # raw pieces kept by site_pieces for build_selinos
AUDIT = {}                  # layer -> [pieces, taken, status]
RIVER_MESH, WATER_OPS = [], []   # (guid, ring survey m); (guid, polygon Archicad m) water slabs cut by the ground


def _pip_fast(H, cell=5.0):
    """v1.29: point-in-polygon for a big ring: its edges bucketed in rows of cell m (ray to +x)"""
    y0 = min(q[1] for q in H)
    rows = {}
    for i in range(len(H)):
        a, b = H[i - 1], H[i]
        for r in range(int((min(a[1], b[1]) - y0) // cell), int((max(a[1], b[1]) - y0) // cell) + 1):
            rows.setdefault(r, []).append((a, b))

    def f(p):
        x, y = p[0], p[1]
        c = False
        for a, b in rows.get(int((y - y0) // cell), ()):
            if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]:
                c = not c
        return c
    return f


def _audit_status(key):
    parts = key.split("/")
    for w, s in ((u"tas-2", u"built: stones of 0.3 m2 and more as boulders (v2.16af)"),
                 (u"alanlar", u"built: his symbols as real-size library objects, decks / beds / courts as slabs, the "
                              u"half-round as seating rows (v2.16af)"),
                 (u"assets", u"not built: people, cars and pictures for the plan"),
                 (u"PLANTING_v13_1", u"built: trees (trunk + crown)"),
                 (u"diger_agaclar", u"built: one deciduous tree per drawn patch, a grid of trees in a large one (v2.16am)"),
                 (u"agaclar-2", u"not built: drawn tree texture (the trees come from PLANTING_v13_1)"),
                 (u"Doldurma_renk", u"built: green (v2.08, drawing-fix fills)"),
                 (u"existing_roads", u"not built: roads come from the survey (MapBase)"),
                 (u"existing_buildings", u"built from the MapBase survey footprints, not from this layer"),
                 (u"building_shadow", u"not built: drawn shadows"),
                 (u"builts2", u"built from the MapBase survey footprints, not from this layer"),
                 (u"Kizil_Avlu_outline_popped_the_reason_for_the_red_area", u"built: Kızıl Avlu hall walls"),
                 (u"heritage1", u"built from the MapBase survey footprints (historic red)"),
                 (u"kizil_avlu", u"built: Kızıl Avlu hall walls"),
                 (u"kanopi", u"built: canopies"), (u"desings", u"built: node buildings"),
                 (u"su_outline", u"built: river bed mesh + water at the section season's level"),
                 (u"ana_su", u"built: the same outline as su_outline (river bed + water)"),
                 (u"duzenlenmis", u"built: its filled ring as a 5 cm channel slab; its pictures are texture"),
                 (u"yosun", u"built: reed masses"), (u"bitki2", u"not built: one symbol, no outline"),
                 (u"tas", u"built: pieces of 1 m2 and more as boulders, smaller ones are texture"),
                 (u"kaya", u"built: pieces of 1 m2 and more as boulders, smaller ones are texture"),
                 (u"istinaat", u"built: bank walls along his lines"),
                 (u"png-2", u"not built: texture picture (its outline is built)"),
                 (u"png", u"not built: texture picture (its outline is built)"),
                 (u"begum_su_merdiven", u"built: seating rows (slabs) + Stair-tool stairs (v2.16af)"),
                 (u"kopruler", u"built: bridge decks (+ arches or piers)")):
        if w in parts:
            return s
    return None


def _water_level_fn(rects, CJ, rings, log, bed=None):
    """v2.10 (Aras 24 Nov 17:37 UTC: "water is too low and disappears in some places remember we have 4 seasonal flow in
    the river thats our idea a living stream in 4 seasons"): wl(x, y, season) = the thalweg there (the bed's own,
    chainage on the centreline) + that season's water depth over the thalweg, linear by chainage between the section
    lines that cross his river. A line's depth = its Sections level for the season (the season's lowest flow: winter
    Jan-Feb mean, spring Mar-Apr low end, autumn Oct-Dec high end) minus its thalweg z_th; summer = the strip held full
    (level = thalweg, Sections STRIP_HELD). The level never drops under the thalweg, so the water never breaks off along
    the stream. Before v2.10: each line's own season (mostly autumn, the lowest flow), interpolated by distance between
    line centres, not along the bed, so it fell under the bed in places"""
    PIPS = [_pip_fast(R) for R in rings]
    st = []                                               # (chainage, {season: depth}, name)
    for name, A, B, Ln, u, n in rects:
        c = CJ.get(name) or {}
        lv, zt = c.get("levels") or {}, c.get("z_th")
        if zt is None or not rings:
            continue
        P = [(A[0] + u[0] * s, A[1] + u[1] * s) for s in [i * 1.0 for i in range(int(Ln) + 1)]]
        P = [p for p in P if any(f_(p) for f_ in PIPS)]
        if not P:
            continue
        dep = {"summer": 0.0}
        for sea in SEASONS_W:
            ks = [k for k in lv if k.startswith(sea + u"|") and lv[k] and lv[k][0] is not None]
            if ks:
                k = min(ks, key=lambda k_: float(k_.split(u"|")[1]))
                dep[sea] = max(WATER_MIN_D, float(lv[k][0]) - float(zt))
        cen = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P))
        ch_ = bed.proj(cen)[0] if bed is not None and hasattr(bed, "proj") else None
        st.append((ch_, dep, name, cen, float(zt)))
    if not st:
        log.append(u"FLAG water: no section line with levels crosses the river outline: no water built")
        return None
    if bed is None or not hasattr(bed, "zth") or any(s_[0] is None for s_ in st):
        log.append(u"FLAG water: no river bed thalweg: water at each nearest section line's level")
    else:
        st.sort(key=lambda s_: s_[0])
    for sea in SEASONS_W:
        have = [s_ for s_ in st if sea in s_[1]]
        log.append(u"water %s (v2.10): %s" % (sea, u", ".join(u"%s %.2f m deep" % (s_[2], s_[1][sea]) for s_ in have)
                                               if have else u"FLAG no line has a level: that season's water not built"))

    CH_ = {}                                              # chainage per point, once for all four seasons

    def wl(x, y, sea=WATER_SHOW):
        have = [s_ for s_ in st if sea in s_[1]]
        if not have:
            return None
        if bed is None or not hasattr(bed, "zth") or have[0][0] is None:
            s_ = min(have, key=lambda s_: (s_[3][0] - x) ** 2 + (s_[3][1] - y) ** 2)
            return s_[4] + s_[1][sea]
        k_ = (round(x, 2), round(y, 2))
        c_ = CH_.get(k_)
        if c_ is None:
            c_ = CH_[k_] = bed.proj((x, y))[0]
        if c_ <= have[0][0] or len(have) == 1:
            d = have[0][1][sea]
        elif c_ >= have[-1][0]:
            d = have[-1][1][sea]
        else:
            d = have[-1][1][sea]
            for a, b in zip(have, have[1:]):
                if a[0] <= c_ <= b[0]:
                    d = a[1][sea] + (b[1][sea] - a[1][sea]) * (c_ - a[0]) / ((b[0] - a[0]) or 1e-9)
                    break
        return bed.zth(c_) + max(WATER_MIN_D, d)
    return wl


def _bridge_frames(log):
    """v1.29: the survey bridges (MapBase 'bridges': pairs of deck edge lines) as frames (centre, u, length, width)"""
    try:
        with open(WA_FILE, encoding="utf-8") as f:
            BL = [[tuple(q[:2]) for q in x[1]] for x in (json.load(f).get("layers", {}).get("bridges") or [])
                  if len(x[1]) >= 2]
    except Exception as ex:
        log.append(u"FLAG survey bridges not read (%s)" % ex)
        return []
    used, out = set(), []
    for i, a in enumerate(BL):
        if i in used:
            continue
        ma = ((a[0][0] + a[-1][0]) / 2, (a[0][1] + a[-1][1]) / 2)
        j = min((j for j in range(len(BL)) if j != i and j not in used),
                key=lambda j: math.hypot((BL[j][0][0] + BL[j][-1][0]) / 2 - ma[0], (BL[j][0][1] + BL[j][-1][1]) / 2 - ma[1]),
                default=None)
        if j is None:
            continue
        b = BL[j]
        mb = ((b[0][0] + b[-1][0]) / 2, (b[0][1] + b[-1][1]) / 2)
        if math.hypot(ma[0] - mb[0], ma[1] - mb[1]) > 15.0:
            continue
        used.update((i, j))
        L0 = math.hypot(a[-1][0] - a[0][0], a[-1][1] - a[0][1]) or 1e-9
        u = ((a[-1][0] - a[0][0]) / L0, (a[-1][1] - a[0][1]) / L0)
        n = (-u[1], u[0])
        c = ((ma[0] + mb[0]) / 2, (ma[1] + mb[1]) / 2)
        ts = [(p[0] - c[0]) * u[0] + (p[1] - c[1]) * u[1] for p in a + b]
        ws = [(p[0] - c[0]) * n[0] + (p[1] - c[1]) * n[1] for p in a + b]
        t0, t1 = min(ts), max(ts)
        c = (c[0] + u[0] * (t0 + t1) / 2, c[1] + u[1] * (t0 + t1) / 2)
        out.append(dict(c=c, u=u, n=n, L=t1 - t0, W=max(ws) - min(ws)))
    return out


RB_GRID_M = 2.5            # v1.44: m, bed surface points inside the river outline
RB_UNDER_M = 0.5            # v1.44: m, the bed body reaches this far under the lowest bed point (ASSUMED)
CL_FILE = os.path.join(BERGAMA_ROOT, "Data", "selinos_centreline.json")


BED_STRIP_W, BED_STRIP_D = 4.0, 0.30   # v2.10: m, the summer water strip at the bed low point (Sections STRIP_W, STRIP_D:
                                       # "Summer strip 4.0 m x 0.30 m at the bed low point (design)")
WATER_MIN_D = 0.0         # v2.10: m, the water never stands lower than the thalweg (the top of the summer strip)


def _bed_fn(rects, CJ, rings, gz, log):
    """v1.44: the river bed surface z(p) inside his outline: thalweg (Sections z_th per river line, linear down the
    river) at the centreline, parabolic up to the surveyed ground at the outline, never above the surveyed ground;
    None when no thalweg is known"""
    try:
        with open(CL_FILE, encoding="utf-8") as f_:
            CL = [tuple(p) for p in json.load(f_)["points"]]
    except Exception as ex:
        log.append(u"FLAG river bed: centreline not read (%s): the bed follows the survey only" % ex)
        return None
    ch = [0.0]
    for a, b in zip(CL, CL[1:]):
        ch.append(ch[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))

    def proj(p):                                          # (chainage, distance) of p on the centreline
        best = None
        for i, (a, b) in enumerate(zip(CL, CL[1:])):
            dx, dy = b[0] - a[0], b[1] - a[1]
            L2 = dx * dx + dy * dy or 1e-9
            t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L2))
            d = math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)
            if best is None or d < best[1]:
                best = (ch[i] + t * math.sqrt(L2), d)
        return best
    PIPS = [_pip_fast(R) for R in rings]
    st = []
    for name, A, B, Ln, u, n in rects:
        zt = (CJ.get(name) or {}).get("z_th")
        if zt is None:
            continue
        P = [(A[0] + u[0] * s_, A[1] + u[1] * s_) for s_ in [i * 1.0 for i in range(int(Ln) + 1)]]
        P = [p for p in P if any(f_(p) for f_ in PIPS)]
        if P:
            c = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P))
            st.append((proj(c)[0], float(zt), name))
    st.sort()
    if not st:
        log.append(u"FLAG river bed: no river section line with a thalweg (z_th) crosses his outline: the bed follows "
                   u"the survey only")
        return None
    log.append(u"river bed thalweg (Sections cache z_th, chainage on the centreline): %s" % u", ".join(
        u"%s ch %.0f m %.2f m" % (nm, c_, z_) for c_, z_, nm in st))

    def zth(c_):
        if len(st) == 1 or c_ <= st[0][0]:
            return st[0][1]
        if c_ >= st[-1][0]:
            return st[-1][1]
        for (ca, za, _a), (cb, zb, _b) in zip(st, st[1:]):
            if ca <= c_ <= cb:
                return za + (zb - za) * (c_ - ca) / ((cb - ca) or 1e-9)
        return st[-1][1]
    edge = {}                                             # outline vertices (every <= 2 m) with their survey height
    for R in rings:
        for a, b in zip(R, R[1:] + R[:1]):
            L_ = math.hypot(b[0] - a[0], b[1] - a[1])
            for k in range(max(1, int(L_ // 2.0))):
                q = (a[0] + (b[0] - a[0]) * k / max(1, int(L_ // 2.0)), a[1] + (b[1] - a[1]) * k / max(1, int(L_ // 2.0)))
                z = gz(q)
                if z is not None:
                    edge.setdefault((int(q[0] // 20), int(q[1] // 20)), []).append((q, z))

    def near_edge(p):
        i, j = int(p[0] // 20), int(p[1] // 20)
        for r in range(1, 6):
            c_ = [e for a in range(i - r, i + r + 1) for b in range(j - r, j + r + 1) for e in edge.get((a, b), [])]
            if c_:
                return min(((math.hypot(p[0] - q[0], p[1] - q[1]), z) for q, z in c_))
        return None

    def bed(p):
        g = gz(p)
        ne = near_edge(p)
        c_, dc = proj(p)
        if ne is None:
            return g
        de, ze = ne
        zt = min(zth(c_), ze)
        r = dc / ((dc + de) or 1e-9)
        z = zt + (ze - zt) * r * r                        # parabolic cross-section: ASSUMED
        if dc <= BED_STRIP_W / 2.0 and de > BED_STRIP_W / 2.0:   # v2.10: the summer strip (Sections design)
            z = zt - BED_STRIP_D
        return min(z, g) if g is not None else z
    bed.proj, bed.zth = proj, zth                         # v2.10: for the season water levels
    return bed


RAIL_GAP_M = 0.12                                   # v1.96: m between railing bars (ASSUMED: under the usual 0.12 m child gap)
TWIN_TOL_M = 0.05                                   # v1.99: m, a leftover copy matches an element of this pass this closely
RAIL_MATCH_M = 0.60                                 # v1.98: m, an old railing centred this close to a balcony is that balcony's
RAIL_PART = [None]                                  # v1.96: the railing library part name once made
LIB_DN = set()                                      # v2.16ah: the library part names the project holds (_setup_library)


def _part_same(nm, s3, s2):
    """v2.16ah (Desktop 27 Nov 2026: the balcony railing and the two bridge parts were sent again in every context
    build, 52 s in 3 calls; only the tree / furniture set was compared with what the project holds): (True, hash)
    when the project holds a part of this name and this file's cache says it was sent with these very scripts"""
    import hashlib
    h_ = hashlib.sha1(json.dumps([nm, s3, s2], sort_keys=True).encode("utf-8")).hexdigest()
    try:
        with open(os.path.join(CACHE_DIR, "gdl_parts.json"), encoding="utf-8") as f_:
            old_ = json.load(f_).get(nm)
    except Exception:
        old_ = None
    return (old_ == h_ and nm in LIB_DN), h_


def _part_sent(nm, h_):
    """v2.16ah: note that the part went into the project with these scripts"""
    pf_ = os.path.join(CACHE_DIR, "gdl_parts.json")
    try:
        try:
            with open(pf_, encoding="utf-8") as f_:
                d_ = json.load(f_)
        except Exception:
            d_ = {}
        d_[nm] = h_
        with open(pf_, "w", encoding="utf-8") as f_:
            json.dump(d_, f_)
        LIB_DN.add(nm)
    except Exception:
        pass


def _rail_part(ac, miss, log):
    """v1.96 (Aras 23 Nov "And improve 3D viewing speed", "Yes without losing too much quality please"): the balcony
    railing as one light GDL object (A = width along the wall, B = depth out from it, ZZYZX = height): a top and a
    bottom rail on the three open sides, four corner posts, square bars every RAIL_GAP_M. The Railing tool built ~1,650
    heavy railings that were not kept between passes and ran the Desktop out of memory"""
    if RAIL_PART[0]:
        return RAIL_PART[0]
    if not GDL_OBJECTS or not LIB_PAR[0] or not ac.has("CreateLibraryParts") or "CreateObjects" in miss:
        return None
    s3 = u"""MATERIAL "%s"
rr = 0.04
ss = 0.02
gg = %.3f
hh = ZZYZX
zb = 0.10
BLOCK rr, rr, hh
ADDX A - rr
BLOCK rr, rr, hh
DEL 1
ADDY B - rr
BLOCK rr, rr, hh
ADDX A - rr
BLOCK rr, rr, hh
DEL 2
FOR kz = 1 TO 2
IF kz = 1 THEN ADDZ hh - rr
IF kz = 2 THEN ADDZ zb
BLOCK rr, B, rr
ADDX A - rr
BLOCK rr, B, rr
DEL 1
ADDY B - rr
BLOCK A, rr, rr
DEL 2
NEXT kz
hb = hh - zb - 2 * rr
nn = INT((A - 2 * rr) / gg)
FOR ii = 1 TO nn
ADD rr + ii * (A - 2 * rr) / (nn + 1) - ss / 2, B - rr / 2 - ss / 2, zb + rr
BLOCK ss, ss, hb
DEL 1
NEXT ii
mm = INT((B - 2 * rr) / gg)
FOR ii = 1 TO mm
ADD rr / 2 - ss / 2, ii * (B - rr) / (mm + 1) - ss / 2, zb + rr
BLOCK ss, ss, hb
ADDX A - rr
BLOCK ss, ss, hb
DEL 2
NEXT ii
""" % (MAT["frame_grey"][0], RAIL_GAP_M)
    nm = u"BGA Balcony Railing"
    same_, h_ = _part_same(nm, s3, GDL2D_OBJ)
    if same_:
        RAIL_PART[0] = nm
        return nm
    try:
        r_ = ac.t("CreateLibraryParts", {"libraryParts": [dict(name=nm, parentName=LIB_PAR[0], path=u"BGA/%s.gsm" % nm,
                                                               script3D=s3, script2D=GDL2D_OBJ)],
                                          "overwriteExisting": True}, 900.0)
        e = (r_.get("libraryParts") or [None])[0]
        if not isinstance(e, dict) or e.get("error"):
            log.append(u"FLAG balcony railing object not made (%s): Railing tool instead" % json.dumps(e)[:200])
            return None
        _part_sent(nm, h_)
    except Exception as ex:
        if _ac_gone(ex):
            raise
        log.append(u"FLAG balcony railing object not made (%s): Railing tool instead" % ex)
        return None
    RAIL_PART[0] = nm
    return nm


def _bridge_obj(ac, miss, log, made, nm_b, at, u, L, W, k, s, rise, spring, R_, top, low, xy, z0):
    """v1.75: one historic bridge as ONE GDL object: its elevation (deck, piers, true arch curves) extruded across"""
    if not GDL_OBJECTS or not LIB_PAR[0] or not ac.has("CreateLibraryParts") or "CreateObjects" in miss:
        return False
    zb = low - 1.0                                      # the pier feet (as the old pier walls)
    pts = [(0.0, top - zb), (L, top - zb)]
    for a_ in reversed(range(k)):
        ta = a_ * (s + BR_PIER_M)
        for j in range(25):                               # the soffit, right to left
            x_ = s * (1.0 - j / 24.0)
            pts.append((ta + x_, spring + math.sqrt(max(0.0, R_ * R_ - (x_ - s / 2) ** 2)) - (R_ - rise) - zb))
        if a_ > 0:                                        # the pier down to its foot
            pts += [(ta, 0.0), (ta - BR_PIER_M, 0.0)]
    cl = []
    for p in pts:                                         # no doubled points
        if not cl or math.hypot(p[0] - cl[-1][0], p[1] - cl[-1][1]) > 0.005:
            cl.append(p)
    s3 = u'MATERIAL "%s"\nADDY %.3f\nROTX 90\nPRISM_ %d, %.3f,\n%s\nDEL 2\n' % (
        MAT["bridge_stone"][0], W, len(cl), W, u",\n".join(u"%.3f, %.3f, 15" % q for q in cl))
    nm = u"BGA Bridge %s" % nm_b.split(u" ")[0]
    same_, h_ = _part_same(nm, s3, GDL2D_OBJ)
    try:
        if not same_:                                     # v2.16ah: sent only when new or changed
            r_ = ac.t("CreateLibraryParts", {"libraryParts": [dict(name=nm, parentName=LIB_PAR[0],
                                                                   path=u"BGA/%s.gsm" % nm, script3D=s3,
                                                                   script2D=GDL2D_OBJ)],
                                              "overwriteExisting": True}, 900.0)
            e = (r_.get("libraryParts") or [None])[0]
            if not isinstance(e, dict) or e.get("error"):
                log.append(u"FLAG %s: bridge object not made (%s): built from slabs + pier walls" % (
                    nm_b, json.dumps(e)[:200]))
                return False
            _part_sent(nm, h_)
        o_ = at(-L / 2, -W / 2)
        g = ac.create("CreateObjects", "objectsData", [dict(libraryPartName=nm, coordinates=dict(xy(o_), z=round(zb - z0, 3)),
                      dimensions=dict(x=round(L, 3), y=round(W, 3), z=round(top - zb, 3)),
                      angle=round(math.atan2(u[1], u[0]), 5))], u"%s (one GDL object)" % nm_b)
    except Exception as ex:
        if _ac_gone(ex):
            raise
        log.append(u"FLAG %s: bridge object not made (%s): built from slabs + pier walls" % (nm_b, ex))
        return False
    if not g or not g[0]:
        return False
    made.append(g[0])
    EXTRA_OPS.append((g[0], "Subtraction", [xy(at(-L / 2, -W / 2)), xy(at(L / 2, -W / 2)), xy(at(L / 2, W / 2)),
                                            xy(at(-L / 2, W / 2))]))
    return True


def build_selinos(ac, miss, log, xy, z0, tin, ox, oy, rects, inside, contours, pts, CJ, SP):
    """v1.29: river bed mesh, water, reeds, boulders, trees, bank walls, historic bridges with arches, piers under the
    long new bridges; every size not in his drawing or the survey is ASSUMED (constants above)"""
    made = []
    del RIVER_MESH[:], WATER_OPS[:]
    gz = lambda p: tin.z(p[0] - ox, p[1] - oy)
    rings = SEL.get("river") or []
    if SITE_POLY:                                         # v1.45: site_alan only
        rings = [R for R in (clean(_clip_convex([tuple(q) for q in R], SITE_POLY)) for R in rings) if len(R) >= 3]
    # ---- v1.44: the river bed body per river outline: top = the channel (bed), cuts the ground upwards (SEO)
    bed = _bed_fn(rects, CJ, rings, gz, log)
    n_bp = 0
    if bed and MESH and "CreateMeshes" not in miss:
        for R in rings:
            H = clean(R)
            if len(H) < 3:
                continue
            bx = (min(q[0] for q in H), min(q[1] for q in H), max(q[0] for q in H), max(q[1] for q in H))
            pip = _pip_fast(H)
            edge_z = [gz(q) for q in H]
            if any(z is None for z in edge_z):
                edge_z = [z if z is not None else min(pts, key=lambda p: (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2)[2]
                          for z, q in zip(edge_z, H)]
            inner = []
            x = bx[0] + RB_GRID_M / 2
            while x < bx[2]:
                y = bx[1] + RB_GRID_M / 2
                while y < bx[3]:
                    if pip((x, y)):
                        z = bed((x, y))
                        if z is not None:
                            inner.append(((x, y), z))
                    y += RB_GRID_M
                x += RB_GRID_M
            if not inner:
                continue
            zlo = min([z for _p, z in inner] + edge_z) - RB_UNDER_M
            m = dict(level=round(zlo - z0, 3), polygonCoordinates=[dict(xy(q), z=round(z - zlo, 3)) for q, z in zip(H, edge_z)],
                     sublines=[{"coordinates": [dict(xy(p), z=round(z - zlo, 3))]} for p, z in inner],
                     skirtType="SolidBodyWithSkirt", skirtLevel=0.1, ridges="AllSmooth", _mat="riverbed")
            g = ac.create("CreateMeshes", "meshesData", [m], u"river bed body (%d bed points)" % len(inner))
            if not g[0]:                                  # fewer points: every other one
                m["sublines"] = m["sublines"][::2]
                g = ac.create("CreateMeshes", "meshesData", [m], u"river bed body, half the bed points")
            if g[0]:
                made.append(g[0])
                RIVER_MESH.append((g[0], H))
                EXTRA_OPS.append((g[0], "SubtractionUpwards", [xy(q) for q in H]))   # the ground opens into the channel
                n_bp += len(inner)
        log.append(u"river bed: %d body mesh(es), %d bed points every %.1f m, bed = thalweg rising parabolically "
                   u"(ASSUMED) to the surveyed ground at his outline, never above the survey; body %.1f m under the "
                   u"lowest bed point (ASSUMED); each cuts the ground upwards (SEO)" % (
                       len(RIVER_MESH), n_bp, RB_GRID_M, RB_UNDER_M))
    if bed:                                               # the water reaches down to the bed
        gz0 = gz
        PIPR = [_pip_fast(R) for R in rings]
        gz = lambda p: (bed(p) if any(f_(p) for f_ in PIPR) else gz0(p))
    wl = _water_level_fn(rects, CJ, rings, log, bed)
    if wl is None:
        wl = lambda x, y, sea=WATER_SHOW: None
    water_mesh = False
    if bed and RIVER_MESH and MESH and "CreateMeshes" not in miss:   # v1.44: one water body per outline
        n_wm = {}
        for tg_, H in list(RIVER_MESH):
            bx = (min(q[0] for q in H), min(q[1] for q in H), max(q[0] for q in H), max(q[1] for q in H))
            pip = _pip_fast(H)
            cells, x = [], bx[0] + WATER_CELL_M / 2
            while x < bx[2]:
                y = bx[1] + WATER_CELL_M / 2
                while y < bx[3]:
                    if pip((x, y)):
                        cells.append((x, y))
                    y += WATER_CELL_M
                x += WATER_CELL_M
            for sea in SEASONS_W:                         # v2.10: one water body per season, each on its own layer
                vz = [wl(q[0], q[1], sea) for q in H]
                if any(v is None for v in vz):
                    continue
                inner = [(p, v) for p, v in ((p, wl(p[0], p[1], sea)) for p in cells) if v is not None]
                lo = min([bed(q) or v for q, v in zip(H, vz)] + [v for _p, v in inner]) - RB_UNDER_M - 0.5
                m = dict(level=round(lo - z0, 3), polygonCoordinates=[dict(xy(q), z=round(v - lo, 3)) for q, v in zip(H, vz)],
                         sublines=[{"coordinates": [dict(xy(p), z=round(v - lo, 3))]} for p, v in inner],
                         skirtType="SolidBodyWithSkirt", skirtLevel=0.05, ridges="AllSmooth", _mat="water")
                g = ac.create("CreateMeshes", "meshesData", [m], u"season water %s: river water body (Mesh tool)" % sea)
                if g[0]:
                    made.append(g[0])
                    EXTRA_LINKS.append(dict(targetId={"guid": g[0]}, operatorId={"guid": tg_}, operation="Subtraction"))
                    n_wm[sea] = n_wm.get(sea, 0) + 1
        water_mesh = sum(n_wm.values()) > 0
        log.append(u"water (v2.10): Mesh bodies per season %s, top = that season's level (thalweg + its depth, points "
                   u"every %.0f m), cut by the river bed body (SEO); each season on its own layer \"BGA Water - ...\", "
                   u"%s on (layer combinations \"BGA - season ...\" switch them)" % (
                       u", ".join(u"%s %d" % kv for kv in sorted(n_wm.items())), WATER_CELL_M, WATER_SHOW))
    # ---- water: cells of the river outline where the survey ground is below the level; the ground cuts them (SEO)
    water, n_dry = [], 0
    for R in ([] if water_mesh else rings):              # v1.44: cells only when no water body was made
        x0, y0 = min(q[0] for q in R), min(q[1] for q in R)
        x1, y1 = max(q[0] for q in R), max(q[1] for q in R)
        x = x0
        while x < x1:
            Bd = _clip(R, (1.0, 0.0), x, x + WATER_CELL_M)       # one band, then its cells
            y = min(q[1] for q in Bd) if Bd else y1
            yb = max(q[1] for q in Bd) if Bd else y1
            while y < yb:
                P = _clip(Bd, (0.0, 1.0), y, y + WATER_CELL_M)
                y += WATER_CELL_M
                if len(P) < 3 or abs(area(P)) < 0.5:
                    continue
                P = clean(P)
                if len(P) < 3:
                    continue
                c = (sum(q[0] for q in P) / len(P), sum(q[1] for q in P) / len(P))
                lv = wl(c[0], c[1])
                gs = [z for z in [gz(q) for q in P + [c]] if z is not None]
                if lv is None or not gs:
                    continue
                if min(gs) >= lv - 0.02:
                    n_dry += 1
                    continue
                water.append(dict(level=round(lv - z0, 3), thickness=round(max(0.05, lv - min(gs) + 0.1), 3),
                                  polygonCoordinates=[xy(q) for q in P], _mat="water"))
            x += WATER_CELL_M
    if water and "CreateSlabs" not in miss:
        gw = ac.create("CreateSlabs", "slabsData", water, u"river water (%.0f m cells at the season level)" % WATER_CELL_M)
        made += [g for g in gw if g]
        WATER_OPS.extend((g, [(q["x"], q["y"]) for q in d["polygonCoordinates"]]) for g, d in zip(gw, water) if g)
        log.append(u"water: %d wet cells, %d dry cells left out (ground above the level)" % (len(water), n_dry))
    # ---- v2.13aa (Desktop v2.13: 604 beds with no wet spot, their water read as the river level, so they were not in the
    # reed bed plan): every bed of his the plan missed gets its own water here, REED_DIG_D over its highest ground
    if _shp() and "CreateSlabs" not in miss:
        try:
            so_r = _shp()[2]
            n_fill = 0
            for nm_r, R_r, H_r in SP:
                if nm_r not in ("su_bitkii", "sazlik") or len(H_r) < 3:
                    continue
                for P_r in _bed_polys(H_r, nm_r):          # v2.13ab: every lobe; a lobe with any dry sample
                    qs_r = _bed_samples(P_r)              # gets its own water
                    if all(reed_water(q) is not None for q in qs_r):
                        continue
                    pcs_ = [P_r]
                    if REED_DIG:                          # v2.13ab: only the part no planned bed covers (no two
                        pcs_ = _bed_polys_g(P_r.difference(so_r.unary_union([d_[0] for d_ in REED_DIG])))   # waters)
                    for P_r in pcs_:
                        qs_r = _bed_samples(P_r)
                        g_r = [z for z in (gz(q) for q in qs_r) if z is not None]
                        if not g_r:
                            continue
                        c_r = P_r.representative_point()
                        lv_r = wl(c_r.x, c_r.y)
                        wt_r = max(lv_r if lv_r is not None else -1e9,           # v2.16ad: from its low ground
                                   min(max(g_r), min(g_r) + REED_DIG_MAX) + REED_DIG_D)
                        REED_DIG.append((P_r, wt_r - REED_DIG_D, wt_r, True))   # no dig here: the water rises to it
                        REED_IDX[0] = _shp()[3].STRtree([d[0] for d in REED_DIG])
                        n_fill += 1
            if n_fill:
                REED_IDX[0] = _shp()[3].STRtree([d[0] for d in REED_DIG])
            log.append(u"reed beds (v2.13aa): %d bed(s) the plan had missed given their own water, %.2f m over their highest "
                       u"ground (ASSUMED depth)" % (n_fill, REED_DIG_D))
        except Exception as ex:
            log.append(u"FLAG reed beds (v2.13aa) not filled in (%s)" % ex)
    # ---- v2.13: water over every reed bed area (outside the river outline always; inside it where the bed stands above
    # the river level), flat at the bed's water top, down to its lowest floor
    if REED_DIG and "CreateSlabs" not in miss:
        try:
            wr_, n_in_ = [], 0
            for P_, t_, wt_, inr_ in REED_DIG:
                c_ = P_.representative_point()
                lv_ = wl(c_.x, c_.y)
                if inr_ and lv_ is not None and wt_ <= lv_ + 0.01:
                    continue                              # the river water is over it already
                fl_ = [z for z in (reed_dig_z(q, gz(q)) for q in _bed_samples(P_, 4.0)) if z is not None]
                th_ = max(REED_DIG_D + 0.10, wt_ - min(fl_) + 0.05) if fl_ else REED_DIG_D + 0.10
                ex_ = [tuple(q) for q in list(P_.simplify(0.02).exterior.coords)[:-1]]
                if len(ex_) >= 3:
                    n_in_ += 1 if inr_ else 0
                    wr_.append(dict(level=round(wt_ - z0, 3), thickness=round(th_, 3),
                                    polygonCoordinates=[xy(q) for q in ex_], _mat="water"))
            if wr_:
                gw_ = ac.create("CreateSlabs", "slabsData", wr_, u"season water %s: reed bed water (v2.13)" % WATER_SHOW)
                bad_ = [k_ for k_, g_ in enumerate(gw_) if not g_ and k_ not in getattr(ac, "last_drop", set())]
                if bad_:                                  # v2.13ac: a refused bed water (Desktop v2.13ab: the 70 x 25 m bed
                    re_ = []                              # by 1,350 dry clumps) again from a cleaned outline
                    for k_ in bad_:
                        c_ = _clean_ring_dicts(wr_[k_]["polygonCoordinates"])
                        if c_:
                            re_.append((k_, dict(wr_[k_], polygonCoordinates=c_)))
                    if re_:
                        g2_ = ac.create("CreateSlabs", "slabsData", [d_ for _k, d_ in re_],
                                        u"season water %s: reed bed water, cleaned outlines (v2.13ac)" % WATER_SHOW)
                        for (k_, _d), g_ in zip(re_, g2_):
                            gw_[k_] = g_
                made += [g for g in gw_ if g]
                log.append(u"reed beds (v2.13): water over %d bed area(s) (%d of them inside the river outline, over "
                           u"beds above the river level), flat at each bed's water top, %.2f m over the floor "
                           u"(ASSUMED)" % (sum(1 for g in gw_ if g), n_in_, REED_DIG_D))
        except Exception as ex:
            log.append(u"FLAG reed bed water not built (%s)" % ex)
    # ---- reeds and boulders (his pieces)
    reeds, rocks = [], []
    for nm, R, H in SP:
        c = (sum(q[0] for q in H) / len(H), sum(q[1] for q in H) / len(H))
        gs = [z for z in [gz(q) for q in H + [c]] if z is not None]
        if not gs:
            continue
        g = min(gs)
        if nm in ("su_bitkii", "sazlik"):                # v2.11ab (Aras 25 Nov 09:13 UTC "reed beds should be drawn
            # more properly more detailed and in the water"): no more 1.5 m green blocks; reed clumps (GDL, thin
            # stems) standing on the bed and rising through the water: one per piece of his sazlik (reed bed) layer,
            # and on a REED_GRID_M grid inside his su_bitkii rings, only where the bed is under the water (a bed with
            # no wet spot keeps its clumps on the ground, FLAG)
            if nm == "sazlik":
                spots = [(c, max(0.3, min(2.0, 2.0 * math.sqrt(abs(area(H)) / math.pi))))]
            else:
                spots = []
                x0_, y0_ = min(q[0] for q in H), min(q[1] for q in H)
                x1_, y1_ = max(q[0] for q in H), max(q[1] for q in H)
                x_ = x0_ + REED_GRID_M / 2.0
                while x_ < x1_:
                    y_ = y0_ + REED_GRID_M / 2.0
                    while y_ < y1_:
                        j1_, j2_ = _jit(x_ * 1.3, y_ * 0.7)
                        q_ = (x_ + (j1_ - 0.5) * REED_GRID_M * 0.6, y_ + (j2_ - 0.5) * REED_GRID_M * 0.6)
                        if _inpoly(q_, H):
                            spots.append((q_, REED_GRID_M * 0.8))
                        y_ += REED_GRID_M
                    x_ += REED_GRID_M
            wet_, dry_ = [], []
            for q_, D_ in spots:
                gq_ = reed_dig_z(q_, gz(q_))              # v2.12: the bed is dug under the water
                if gq_ is None:
                    continue
                lv_ = reed_water(q_)                      # v2.13: the water over this bed (river level or above)
                lv_ = lv_ if lv_ is not None else wl(q_[0], q_[1])
                (wet_ if lv_ is not None and gq_ < lv_ - 0.05 else dry_).append((q_, D_, gq_, lv_))
            REED_N[0] += 1
            if not wet_:
                REED_N[3] += 1                             # no wet spot: his drawing kept on the ground
                if len(REED_DRY) < 5 and dry_:            # v2.12: examples for the log (survey m)
                    q0_, _d0, g0_, l0_ = dry_[0]
                    REED_DRY.append(u"%.1f,%.1f ground %+.2f, water %s" % (
                        q0_[0], q0_[1], g0_, u"%+.2f" % l0_ if l0_ is not None else u"none here"))
            REED_N[2] += len(dry_) if wet_ else 0
            for q_, D_, gq_, lv_ in (wet_ or dry_):
                base_ = gq_ - 0.05
                top_ = max(gq_, lv_ if lv_ is not None else gq_) + REED_H_M
                if top_ - gq_ > REED_MAX_M:               # v2.16af: no reed taller than a real one (v2.16ae: 1,356
                    top_ = gq_ + REED_MAX_M               # clumps over 3 m, the tallest 5.95 m in 4.40 m of water)
                    REED_CAP[0] += 1
                    REED_CAP[1] += 1 if lv_ is not None and lv_ > top_ else 0
                TREE_OBJ.append(("reed", q_, base_, round(top_ - base_, 2), D_))
                REED_N[1] += 1
                if top_ - base_ > REED_TALL[1]:           # v2.16ad: the tallest clump, for the log
                    REED_TALL[1:] = [top_ - base_, q_]
                REED_TALL[0] += 1 if top_ - base_ > 3.0 else 0
        elif nm == "rock":
            h = min(ROCK_H_MAX, 0.5 * math.sqrt(abs(area(H))))
            for pc_ in _spikes_out([xy(q) for q in H]):
                rocks.append(dict(level=round(g + h - z0, 3), thickness=round(h + 0.2, 3),
                                  polygonCoordinates=pc_, _mat="bridge_stone"))
    if "CreateSlabs" not in miss:
        RP_ = [(tg_, _pip_fast(H_)) for tg_, H_ in RIVER_MESH]
        log.append(u"reed beds (v2.11ab): %d of his beds as %d reed clumps (GDL, on the bed, %.1f m above the water: "
                   u"ASSUMED, no source); %d dry spots left out of beds that have water%s" % (
                       REED_N[0], REED_N[1], REED_H_M, REED_N[2],
                       (u"; FLAG %d bed(s) with no spot under the water: clumps on the ground there" % REED_N[3])
                       if REED_N[3] else u""))
        if REED_CAP[0]:                                   # v2.16af
            log.append(u"reed clumps (v2.16af): %d clump(s) in water deeper than %.2f m kept to %.2f m from the bed (a reed "
                       u"is 6 to 12 feet tall: USDA NRCS Plant Fact Sheet, Common reed); %d of them end under the %s "
                       u"water" % (REED_CAP[0], REED_MAX_M - REED_H_M, REED_MAX_M, REED_CAP[1], WATER_SHOW))
        if REED_TALL[2] is not None:                      # v2.16ad / v2.16af (the water depth is no longer in the height)
            log.append(u"reed clumps (v2.16ad): %d taller than 3 m, the tallest %.2f m at %.1f,%.1f (survey x,y)" % (
                REED_TALL[0], REED_TALL[1], REED_TALL[2][0], REED_TALL[2][1]))
        if REED_DRY:                                      # v2.12
            log.append(u"reed beds (v2.12): examples of beds with no spot under the water (survey x,y): " +
                       u"; ".join(REED_DRY))
        for lab_, dat_ in ((u"boulders (his stones / rocks of %.0f m2 and more)" % ROCK_MIN_M2, rocks),):   # v2.11ac
            if not dat_:
                continue
            g_ = ac.create("CreateSlabs", "slabsData", dat_, lab_)
            made += [g for g in g_ if g]
            drop_ = getattr(ac, "last_drop", None) or set()
            g_ = list(g_) + [None] * (len(dat_) - len(g_))
            n_rf = n_re = 0
            for k_, d in enumerate(dat_):                 # v2.16ae (v2.16ad build: the one boulder still refused, at
                if g_[k_] or k_ in drop_:                 # 114.7,-231.8, is a valid outline full of spikes 1 to 4 cm
                    continue                              # wide): a refused boulder again with spikes and notches under
                n_rf += 1                                 # 4 cm, then under 10 cm, taken out of its outline
                for w_ in (0.02, 0.05):
                    try:
                        c_ = _clean_ring_dicts(d["polygonCoordinates"], (w_,))
                        r_ = ac.create("CreateSlabs", "slabsData", [dict(d, polygonCoordinates=c_)],
                                       u"%s, outline smoothed %.0f cm" % (lab_, 200.0 * w_)) if c_ else []
                    except Exception as ex:
                        log.append(u"FLAG %s: smoothed outline not tried (%s)" % (lab_, ex))
                        break
                    if r_ and r_[0]:
                        g_[k_] = r_[0]
                        d["polygonCoordinates"] = c_
                        made.append(r_[0])
                        n_re += 1
                        break
            if ROCK_SPIKES[0] or ROCK_SPIKES[1]:
                log.append(u"%s (v2.16ai): %d outline(s) that cross or touch themselves (a corner within %.0f mm of another "
                           u"side) sent without their parts and notches under 1 to 10 cm, the finest that leaves them "
                           u"clear; %d more piece(s) where an outline was two lobes joined at a point%s" % (
                               lab_, ROCK_SPIKES[0], 1000.0 * ROCK_TOUCH_M, ROCK_SPIKES[2],
                               (u"; FLAG %d outline(s) still not clear, sent as drawn" % ROCK_SPIKES[1]) if ROCK_SPIKES[1] else u""))
            if n_rf:
                log.append(u"%s (v2.16ae): %d refused as drawn, %d of them made with spikes under 4 or 10 cm taken out of the "
                           u"outline%s" % (lab_, n_rf, n_re, u"" if n_re == n_rf else u"; FLAG %d still refused" % (n_rf - n_re)))
            for g, d in zip(g_, dat_):                    # v1.44: they cut the ground and the river bed
                if not g:
                    continue
                EXTRA_OPS.append((g, "Subtraction", d["polygonCoordinates"]))
                cq = (sum(q["x"] for q in d["polygonCoordinates"]) / len(d["polygonCoordinates"]) + ox,
                      sum(q["y"] for q in d["polygonCoordinates"]) / len(d["polygonCoordinates"]) + oy)
                EXTRA_LINKS.extend(dict(targetId={"guid": tg_}, operatorId={"guid": g}, operation="Subtraction")
                                   for tg_, f_ in RP_ if f_(cq))
    # ---- trees: his planting boxes (centre = position, the smaller side = crown width), trunk Column + crown slabs
    trunks, crowns, n_t = [], [], {}
    for sp, boxes in (SEL.get("trees") or {}).items():
        H_, cb, td = TREE_SP[sp]
        for B in boxes:
            c = (sum(q[0] for q in B) / len(B), sum(q[1] for q in B) / len(B))
            g = gz(c)
            if g is None:
                continue
            D = min(math.hypot(B[i][0] - B[i - 1][0], B[i][1] - B[i - 1][1]) for i in range(len(B)))
            n_t[sp] = n_t.get(sp, 0) + 1
            if SITE_POLY and not _inpoly(c, SITE_POLY):
                continue
            if LIBN.get(TREE_KIND.get(sp)):              # v1.45: a GDL tree of its species
                TREE_OBJ.append((TREE_KIND[sp], c, g, H_, D))
            else:                                        # v1.68: no slab trees
                N_NOTREE[0] += 1
            continue
            if td > 0:
                trunks.append(dict(coordinates=dict(xy(c), z=round(g - z0, 3)), height=round(H_ * cb + 0.5, 3),
                                   circleBased=True, width=td, _mat="bark"))
            zb = g + H_ * cb
            bands = ((0.0, 0.33, 0.7), (0.33, 0.67, 1.0), (0.67, 1.0, 0.6)) if sp != "trees_stone_pine" else \
                ((0.0, 0.5, 1.0), (0.5, 1.0, 0.75))           # stone pine: a flat umbrella
            for f0, f1, wf in bands:
                r = D * wf / 2.0
                oc = [(c[0] + r * math.cos(math.radians(22.5 + 45 * k)), c[1] + r * math.sin(math.radians(22.5 + 45 * k)))
                      for k in range(8)]
                top = zb + (g + H_ - zb) * f1
                crowns.append(dict(level=round(top - z0, 3), thickness=round(max(0.2, (g + H_ - zb) * (f1 - f0)), 3),
                                   polygonCoordinates=[xy(q) for q in oc], _mat="foliage"))
    # ---- v2.16am (Aras 28 Nov 2026 "Update the model accordingly to that svg"; Desktop check logs\check_diger_agaclar_
    # 2026-11-28.txt: 228 patches of touching rings in the working area, none holding a planting-plan or survey tree):
    # his other trees (agaclar/diger_agaclar) as GDL trees: a patch up to OTHER_ONE_D across = one tree of its size, a
    # larger one (a tree row) = trees on an OTHER_GRID_M grid inside it; slivers under OTHER_MIN_M2 left out
    S_ot, n_ot = _shp(), [0, 0, 0]
    if SEL.get("other_trees") and S_ot and LIBN.get(OTHER_TREE[0]):
        try:
            U_ot = S_ot[2].unary_union([S_ot[1].Polygon(R).buffer(0.02) for R in SEL["other_trees"]])
        except Exception as ex:
            U_ot = None
            log.append(u"FLAG other trees (v2.16am) not built: patches not joined (%s: %s)" % (type(ex).__name__, ex))
        for P_ in (getattr(U_ot, "geoms", [U_ot]) if U_ot is not None and not U_ot.is_empty else []):
            n_ot[0] += 1
            if P_.area < OTHER_MIN_M2:
                n_ot[2] += 1
                continue
            D_ = 2.0 * math.sqrt(P_.area / math.pi)
            q_ = P_.centroid if P_.contains(P_.centroid) else P_.representative_point()
            cs_ = [((q_.x, q_.y), max(OTHER_MIN_D, D_))]
            if D_ > OTHER_ONE_D:
                In_, (x0_, y0_, x1_, y1_) = P_.buffer(-OTHER_GRID_M / 2.0), P_.bounds
                gx_, gy_ = math.floor(x0_ / OTHER_GRID_M) * OTHER_GRID_M, math.floor(y0_ / OTHER_GRID_M) * OTHER_GRID_M
                gs_ = [((gx_ + i_ * OTHER_GRID_M, gy_ + j_ * OTHER_GRID_M), OTHER_GRID_M)
                       for i_ in range(int((x1_ - gx_) / OTHER_GRID_M) + 1)
                       for j_ in range(int((y1_ - gy_) / OTHER_GRID_M) + 1)
                       if In_.contains(S_ot[1].Point(gx_ + i_ * OTHER_GRID_M, gy_ + j_ * OTHER_GRID_M))]
                cs_ = gs_ or [((q_.x, q_.y), OTHER_GRID_M)]
            for c, D in cs_:
                g = gz(c)
                if g is None or (SITE_POLY and not _inpoly(c, SITE_POLY)):
                    continue
                TREE_OBJ.append((OTHER_TREE[0], c, g, OTHER_TREE[1], min(D, OTHER_ONE_D)))
                n_ot[1] += 1
    if SEL.get("other_trees"):
        log.append(u"%sother trees (v2.16am, agaclar/diger_agaclar): %d ring(s) -> %d patch(es) -> %d tree(s) (%s %.0f m "
                   u"high, crown from the patch, %.0f-%.0f m, grid %.0f m: ASSUMED); %d sliver(s) under %.0f m2 left out" % (
                       u"" if n_ot[1] else u"FLAG ", len(SEL["other_trees"]), n_ot[0], n_ot[1], OTHER_TREE[0],
                       OTHER_TREE[1], OTHER_MIN_D, OTHER_ONE_D, OTHER_GRID_M, n_ot[2], OTHER_MIN_M2))
    if trunks and "CreateColumns" not in miss:
        g_ = ac.create("CreateColumns", "columnsData", trunks, u"tree trunks (Column tool)")
        made += [g for g in g_ if g]
        EXTRA_OPS.extend((g, "Subtraction", [d["coordinates"]]) for g, d in zip(g_, trunks) if g)   # v1.44
    if crowns and "CreateSlabs" not in miss:
        made += [g for g in ac.create("CreateSlabs", "slabsData", crowns, u"tree crowns (3 octagon slabs each)") if g]
    if n_t:
        log.append(u"trees (PLANTING_v13_1): %s; heights ASSUMED %s" % (
            u", ".join(u"%s %d" % kv for kv in sorted(n_t.items())),
            u", ".join(u"%s %.0f m" % (k, v[0]) for k, v in sorted(TREE_SP.items()))))
        un_ = [k for k in TREE_UNSOURCED if n_t.get(k)]
        if un_:                                          # v1.47
            log.append(u"FLAG trees: heights with no source yet (ASSUMED, check): %s" % u", ".join(
                u"%s %d x %.0f m" % (k, n_t[k], TREE_SP[k][0]) for k in un_))
    # ---- bank walls along his istinaat lines: top = the higher ground either side, footing 0.5 m; v2.09: only where
    # the ground either side differs by RET_MIN_M or more (Aras 24 Nov: not at every marked place)
    bw, n_lvl = [], [0, 0]
    for L_ in SEL.get("istinaat") or []:
        L_ = _straighten(L_, False)                       # v1.71
        for a, b in zip(L_, L_[1:]):
            Ls = math.hypot(b[0] - a[0], b[1] - a[1])
            if Ls < 0.3:
                continue
            nx, ny = -(b[1] - a[1]) / Ls, (b[0] - a[0]) / Ls
            k_n = max(1, int(math.ceil(Ls / RET_SEG_M)))
            ch_ = []
            for k_ in range(k_n):
                p0 = (a[0] + (b[0] - a[0]) * k_ / k_n, a[1] + (b[1] - a[1]) * k_ / k_n)
                p1 = (a[0] + (b[0] - a[0]) * (k_ + 1) / k_n, a[1] + (b[1] - a[1]) * (k_ + 1) / k_n)
                m_ = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
                s1, s2 = gz((m_[0] + nx * 1.5, m_[1] + ny * 1.5)), gz((m_[0] - nx * 1.5, m_[1] - ny * 1.5))
                zs = [z for z in (s1, s2, gz(m_)) if z is not None]
                if not zs:
                    ch_.append(None)
                    continue
                hi, lo = max(zs), min(zs)
                n_lvl[1] += 1
                if hi - lo < RET_MIN_M:                   # v2.09: no level difference to hold: no wall
                    n_lvl[0] += 1
                    ch_.append(None)
                    continue
                lo -= RET_FOOT_M
                ch_.append((p0, p1, lo, hi))
            for p0, p1, lo, hi in _merge_runs(ch_):        # v1.71: one wall per run
                bw.append(dict(begCoordinate=xy(p0), endCoordinate=xy(p1), zCoordinate=round(lo - z0, 3),
                               height=round(hi - lo, 3), thickness=BANK_WALL_T, referenceLineLocation="Center",
                               _mat="bridge_stone"))
    log.append(u"bank walls (v2.09): %d of %d %.0f m pieces along his istinaat lines left out: the ground either side differs "
               u"by less than %.2f m (no level to hold)" % (n_lvl[0], n_lvl[1], RET_SEG_M, RET_MIN_M))
    if bw and "CreateWalls" not in miss:
        gw_ = ac.create("CreateWalls", "wallsData", bw, u"bank walls (his istinaat lines)")
        made += [g for g in gw_ if g]
        EXTRA_OPS.extend((g, "Subtraction", [d["begCoordinate"], d["endCoordinate"]]) for g, d in zip(gw_, bw) if g)        # v1.31
    # ---- bridges
    frames = _bridge_frames(log)
    hist = []
    for nm_b, p, k, why in HIST_BRIDGES:
        f = min(frames, key=lambda f_: math.hypot(f_["c"][0] - p[0], f_["c"][1] - p[1]), default=None)
        if f is None or math.hypot(f["c"][0] - p[0], f["c"][1] - p[1]) > 30.0:
            log.append(u"FLAG %s: no survey bridge within 30 m of its place: not built" % nm_b)
            continue
        hist.append(f)
        c, u, n, L, W = f["c"], f["u"], f["n"], f["L"], f["W"]
        at = lambda t, w: (c[0] + u[0] * t + n[0] * w, c[1] + u[1] * t + n[1] * w)
        rect = lambda t0, t1: [at(t0, -W / 2), at(t1, -W / 2), at(t1, W / 2), at(t0, W / 2)]
        ends = [z for z in (gz(at(-L / 2, 0)), gz(at(L / 2, 0))) if z is not None]
        bed_z = [z for z in (gz(at(-L / 2 + L * i / 20.0, 0)) for i in range(21)) if z is not None]   # v1.54: was "bed",
        if not ends or not bed_z:                         # which replaced bed() used by gz for the next bridge
            log.append(u"FLAG %s: outside the surveyed ground: not built" % nm_b)
            continue
        top, low = max(ends), min(bed_z)
        s = (L - (k - 1) * BR_PIER_M) / k
        rise = max(0.5, min(s / 2.0, top - BR_DECK_M - low))
        spring = top - BR_DECK_M - rise
        R_ = (s * s / 4.0 + rise * rise) / (2 * rise)
        parts, pw_ = [], []
        if _bridge_obj(ac, miss, log, made, nm_b, at, u, L, W, k, s, rise, spring, R_, top, low, xy, z0):   # v1.75
            log.append(u"%s: ONE GDL object (arches, piers, deck): survey deck %.1f x %.1f m, %d arches of %.1f m span, "
                       u"rise %.1f m, deck top %.2f m, piers %.1f m ASSUMED; %s" % (nm_b, L, W, k, s, rise, top, BR_PIER_M, why))
            continue
        for a_ in range(k):
            t_a = -L / 2 + a_ * (s + BR_PIER_M)
            for j in range(BR_SEG):
                x0_, x1_ = t_a + s * j / BR_SEG, t_a + s * (j + 1) / BR_SEG
                ym = min(math.sqrt(max(0.0, R_ * R_ - (x_ - t_a - s / 2) ** 2)) - (R_ - rise) for x_ in (x0_, x1_))
                b_ = spring + ym
                parts.append(dict(level=round(top - z0, 3), thickness=round(max(0.3, top - b_), 3),
                                  polygonCoordinates=[xy(q) for q in rect(x0_, x1_)], _mat="bridge_stone"))
            if a_ < k - 1:                                 # v1.43: the pier with the Wall tool
                t_p = t_a + s + BR_PIER_M / 2.0
                pw_.append(dict(begCoordinate=xy(at(t_p, -W / 2)), endCoordinate=xy(at(t_p, W / 2)),
                                zCoordinate=round(low - 1.0 - z0, 3), height=round(top - low + 1.0, 3),
                                thickness=BR_PIER_M, referenceLineLocation="Center", _mat="bridge_stone"))
        if pw_ and "CreateWalls" not in miss:
            gw_ = ac.create("CreateWalls", "wallsData", pw_, u"%s: piers (Wall tool)" % nm_b)
            made += [g for g in gw_ if g]
            EXTRA_OPS.extend((g, "Subtraction", [d["begCoordinate"], d["endCoordinate"]]) for g, d in zip(gw_, pw_) if g)
        if "CreateSlabs" not in miss:
            gp_ = ac.create("CreateSlabs", "slabsData", parts, u"%s: arches (Slab tool)" % nm_b)
            made += [g for g in gp_ if g]
            EXTRA_OPS.extend((g, "Subtraction", d["polygonCoordinates"]) for g, d in zip(gp_, parts) if g)
        log.append(u"%s: survey deck %.1f x %.1f m, %d arches of %.1f m span, rise %.1f m (%s), deck top %.2f m on the "
                   u"higher bank, piers %.1f m and %.1f m deck over the crown ASSUMED" % (
                       nm_b, L, W, k, s, rise, u"semicircular" if rise >= s / 2 - 0.01 else u"segmental, the banks are low",
                       top, BR_PIER_M, BR_DECK_M) + u"; " + why)
    # new bridges (his kopruler pieces away from the historic ones): piers where longer than BR_SPAN_MAX
    piers, n_nb = [], 0
    for nm, R, H in SEL.get("bridges") or []:
        c = (sum(q[0] for q in H) / len(H), sum(q[1] for q in H) / len(H))
        if any(math.hypot(f["c"][0] - c[0], f["c"][1] - c[1]) < 25.0 for f in hist):
            continue
        e = max(((H[i - 1], H[i]) for i in range(len(H))),
                key=lambda ab: math.hypot(ab[1][0] - ab[0][0], ab[1][1] - ab[0][1]))
        Le = math.hypot(e[1][0] - e[0][0], e[1][1] - e[0][1]) or 1e-9
        u = ((e[1][0] - e[0][0]) / Le, (e[1][1] - e[0][1]) / Le)
        ts = [(q[0] - c[0]) * u[0] + (q[1] - c[1]) * u[1] for q in H]
        t0, t1 = min(ts), max(ts)
        gb = [z for z in [gz(q) for q in H] if z is not None]
        if not gb or t1 - t0 <= BR_SPAN_MAX:
            continue
        n_nb += 1
        top = max(gb) - 0.5                                # under his 0.50 m deck
        m = int(math.ceil((t1 - t0) / BR_SPAN_MAX))
        for i in range(1, m):
            t = t0 + (t1 - t0) * i / m
            P = _clip(H, u, t - BR_NEW_PIER_M / 2, t + BR_NEW_PIER_M / 2)
            if len(P) < 3:
                continue
            gp = [z for z in [gz(q) for q in P] if z is not None]
            if not gp or top - min(gp) < 0.8:
                continue
            ws_ = [(q[0] - c[0]) * -u[1] + (q[1] - c[1]) * u[0] for q in P]     # across the bridge
            cm_ = (c[0] + u[0] * t, c[1] + u[1] * t)
            piers.append(dict(begCoordinate=xy((cm_[0] - u[1] * min(ws_), cm_[1] + u[0] * min(ws_))),
                              endCoordinate=xy((cm_[0] - u[1] * max(ws_), cm_[1] + u[0] * max(ws_))),
                              zCoordinate=round(min(gp) - 1.0 - z0, 3), height=round(top - min(gp) + 1.0, 3),
                              thickness=BR_NEW_PIER_M, referenceLineLocation="Center", _mat="bridge_stone"))
    if piers and "CreateWalls" not in miss:                # v1.43: the Wall tool
        gp_ = ac.create("CreateWalls", "wallsData", piers, u"new bridge piers (Wall tool)")
        made += [g for g in gp_ if g]
        EXTRA_OPS.extend((g, "Subtraction", [d["begCoordinate"], d["endCoordinate"]]) for g, d in zip(gp_, piers) if g)
    log.append(u"new bridges longer than %.0f m: %d, piers %d (%.1f m thick, at most %.0f m apart, ASSUMED)" % (
        BR_SPAN_MAX, n_nb, len(piers), BR_NEW_PIER_M, BR_SPAN_MAX))
    return made


# ================================================================ v1.30 the existing town ground (Aras 15 Nov 20:41 "what
# about roads ?", "and etc."): the MapBase street region, parks, kerbs, walls and ancient walls in the cut rectangles
MB_FILE = os.path.join(BERGAMA_ROOT, "cached", "bergama_mapbase", "mapbase.json")
TOWN_SKIRT = "SolidBodyWithSkirt"   # v1.83 (Aras 19 Nov 09:08-09:09 "dont draw parts like this", "every thing that you
                            # draw should be realistic", "with real thickness"): roads, parks and pavements are Mesh
                            # BODIES from their top down to TOWN_UNDER_M under their lowest point (were 0-thickness skins)
TOWN_RELIEF_MAX_M = 1.5     # v1.83: m, a piece whose top rises more than this is quartered (body depth <= ~1.8 m, ASSUMED)
TOWN_MIN_M2 = 10.0          # v1.83: m2, a road / park piece smaller than this after cutting is left out
TOWN_SLIVER_M = 1.0         # v1.83: m, a road / park piece thinner than this on average (2 x area / perimeter) is left out
N_SLIVER = [0]
TOWN_CELL_SPLIT = True      # v1.83: a road / park cell Archicad refuses is made again as its four quarters
TOWN_CELL_MIN_M = 25.0      # v1.83: m, the smallest quarter tried
TOWN_CELL_M = 200.0         # v1.83: 200 (was 50; Aras 19 Nov 09:02 larger road surfaces); v1.75: 50 (was 20), the ground tile size; m: the street region / parks are built in cells this size (each with its holes)
TOWN_UNDER_M = 0.30         # m: a road / park cell reaches this far under the lowest ground in it; the terrain then
#                             shapes its top (SEO intersection), so it lies on the survey ground
TOWN_HOLE_IN = 0.01         # m: a hole cut by a cell edge is kept this far inside it (Archicad needs holes inside)
KERB_H, KERB_T = 0.15, 0.15  # m: kerb height (v1.46: inside the 3-15 cm sidewalk height, Yaya Yollari Yon. 2023 Md. 5(6), R3), thickness ASSUMED
WALL_H, WALL_T = 1.00, 0.25  # m: survey walls height (v1.90: Aras 21 Nov chose 1.0 m; v1.46: 1.50: under the 2.50 m cap, Bergama KAIP 6.5.9, R10), thickness ASSUMED
HWALL_H, HWALL_T = 4.00, 1.00  # m: survey heritage (ancient) walls; v1.46: height 4.0 = the lower end of "about 4-5 m"
                               # for the lower-town walls found in the stream works (AA 2022, press, R10; was 3.0); thickness ASSUMED
TOWN_OUTLINES = True        # v1.78: roads + parks as one Mesh per outline (50 m cells only where Archicad refuses one)
TOWN_EDGE_M = 2.0           # v1.78: m, points along a road / park outline (its edge follows the ground between them)
TOWN_PT_M = 2.5             # v1.44: m, surveyed-ground points inside each road / park mesh
PAV_MAX_M = 5.0             # v1.44: m, widest pavement strip from a kerb to a building face: ASSUMED
PAV_NEAR_M = 8.0            # v1.44: m, a kerb with no building face this close on either side gets no pavement
PAV_SKIN = True             # v1.56: pavements are skins (their flat-bottomed bodies were the "gravel boxes" in the sections)
PAV_T_M = 0.27              # v1.46: m, pavement build-up: 6 cm paver + 6 cm sand + 15 cm base (upper end of Percin's
                            # lecture-note labels 6 + 5-6 + 15 cm, SECONDARY, research pack v3 R3; was 0.30 ASSUMED)
EXTRA_LINKS = []            # v1.44: solid element operations made in the builders (road minus pavement)
LINE_RISE_M, LINE_MIN_M = 1e9, 1.0   # v1.78: off, one wall per straight run (v1.70: 0.30, was 0.10)
KERB_WALLS = False          # v1.88 (Aras 20 Nov 09:51 "you are drawing road outlines as walls"): no kerb walls on the
                            # survey road edges (the road / pavement bodies carry the kerb); True = v1.87
LINE_STEP_M = {"walls": 0.60, "heritage_walls": 0.50}   # v2.10: 0.60 (was 0.30; Aras 24 Nov 17:41 UTC "make those walls as a single wall"): one wall per straight run up to 0.60 m rise; v1.88: a survey wall steps with the slope every this much rise
                            # (v1.78-v1.87: one flat-topped wall per straight run stood metres high on a slope)
_OLD_LINE_RISE = 0.10   # v1.56: a kerb / wall piece rises at most 0.10 m along its length, but is
                                     # never shorter than 1.0 m (drawing choice: posts of at most ~0.1 m + kerb)
KERB_OPS = []               # v1.61: (guid, points) survey kerbs / walls: they cut only the section view grounds
LINE_SEG_M = 1e9            # m: walls and kerbs in pieces at most this long; v1.70: no length chopping (was 6.0)
STRAIGHT_TOL_M = 0.10       # v1.70: a survey point this close to the line between its neighbours is dropped (ASSUMED)
TOWN_LIFT_M = 0.03          # v1.56: road / park skins this far over the surveyed ground (no z-fighting with the tiles)
TOWN_OPS = []               # (guid, centre survey m): road and park cells shaped by the terrain


def _bands(R, x0, x1, c):
    """v1.30: R clipped to the x bands [x, x + c) from x0 to x1: {band index: polygon}"""
    out, k, x = {}, 0, x0
    while x < x1:
        P = _clip(R, (1.0, 0.0), x, x + c)
        if P:
            out[k] = P
        k, x = k + 1, x + c
    return out


SURVEY_TREE = {"SEMBOL_TEK_AGAC": ("single tree", 8.0, 0.35, 0.30, 5.0),          # v1.44: (kind, height m, crown
               "SEMBOL_YPDKN_AGAC": ("evergreen", 10.0, 0.25, 0.35, 4.0),       # bottom share, trunk m, crown m):
               "SEMBOL_YAP_DOKMEYEN": ("evergreen", 10.0, 0.25, 0.35, 4.0)}     # ALL ASSUMED (species not surveyed)


def build_survey_trees(ac, miss, log, xy, z0, tin, ox, oy, survey, bld):
    """v1.44: the survey's tree symbols as trunk Column + crown slabs; none inside a building or within 2 m of his
    planting"""
    made, trunks, crowns, n_, n_skip = [], [], [], {}, 0
    cell = {}
    for b in bld:
        R = b["ring"]
        for i in range(int(min(q[0] for q in R) // 20), int(max(q[0] for q in R) // 20) + 1):
            for j in range(int(min(q[1] for q in R) // 20), int(max(q[1] for q in R) // 20) + 1):
                cell.setdefault((i, j), []).append(R)
    plant = [(sum(q[0] for q in B) / len(B), sum(q[1] for q in B) / len(B)) for bx in (SEL.get("trees") or {}).values()
             for B in bx]
    for lay, (kind, H_, cb, td, D) in SURVEY_TREE.items():
        for pl in survey.get(lay) or []:
            if not pl:
                continue
            c = (sum(q[0] for q in pl) / len(pl), sum(q[1] for q in pl) / len(pl))
            if SITE_POLY and not _inpoly(c, SITE_POLY):      # v1.45: site_alan only
                continue
            if MPW["tree"] is not None and mp_in_work(c) and not mp_tree_at(c):   # v2.13: not in his drawing
                MPW["n"][2] += 1
                continue
            g = tin.z(c[0] - ox, c[1] - oy)
            if g is None or any(_inpoly(c, R) for R in cell.get((int(c[0] // 20), int(c[1] // 20)), [])) or \
                    any(math.hypot(c[0] - p[0], c[1] - p[1]) < 2.0 for p in plant):
                n_skip += 1
                continue
            n_[lay] = n_.get(lay, 0) + 1
            if LIBN.get(SURVEY_KIND.get(lay)):            # v1.45: a GDL tree
                TREE_OBJ.append((SURVEY_KIND[lay], c, g, H_, D))
            else:                                        # v1.68: no slab trees
                N_NOTREE[0] += 1
            continue
            trunks.append(dict(coordinates=dict(xy(c), z=round(g - z0, 3)), height=round(H_ * cb + 0.5, 3),
                               circleBased=True, width=td, _mat="bark"))
            zb = g + H_ * cb
            bands = ((0.0, 0.33, 0.7), (0.33, 0.67, 1.0), (0.67, 1.0, 0.6)) if kind == "single tree" else \
                ((0.0, 0.4, 1.0), (0.4, 0.75, 0.7), (0.75, 1.0, 0.35))       # evergreen: a cone
            for f0, f1, wf in bands:
                r = D * wf / 2.0
                oc = [(c[0] + r * math.cos(math.radians(22.5 + 45 * k)), c[1] + r * math.sin(math.radians(22.5 + 45 * k)))
                      for k in range(8)]
                top = zb + (g + H_ - zb) * f1
                crowns.append(dict(level=round(top - z0, 3), thickness=round(max(0.2, (g + H_ - zb) * (f1 - f0)), 3),
                                   polygonCoordinates=[xy(q) for q in oc], _mat="foliage"))
    if trunks and "CreateColumns" not in miss:
        g_ = ac.create("CreateColumns", "columnsData", trunks, u"survey tree trunks (Column tool)")
        made += [g for g in g_ if g]
        EXTRA_OPS.extend((g, "Subtraction", [d["coordinates"]]) for g, d in zip(g_, trunks) if g)   # v1.44
    if crowns and "CreateSlabs" not in miss:
        made += [g for g in ac.create("CreateSlabs", "slabsData", crowns, u"survey tree crowns (3 octagon slabs each)") if g]
    log.append(u"survey trees: %s; %d left out (inside a building, within 2 m of his planting or off the survey); "
               u"heights / crowns ASSUMED: %s" % (u", ".join(u"%s %d" % kv for kv in sorted(n_.items())), n_skip,
                                                  u", ".join(u"%s %.0f m high, %.0f m crown" % (k, v[1], v[4])
                                                            for k, v in SURVEY_TREE.items())))
    return made


def build_survey_stairs(ac, miss, log, xy, z0, tin, ox, oy, segs):
    """v1.44: the survey building stairs: step-edge lines grouped into flights (parallel, ends within 0.8 m, height
    step 0.05-0.40 m); each tread = the band between one edge and the next higher one, top = its surveyed height,
    down to the surveyed ground; a lone edge or the top edge of a flight (the landing) is not built"""
    made = []
    S = []
    for x0, y0, z0_, x1, y1, z1 in segs:
        L_ = math.hypot(x1 - x0, y1 - y0)
        if L_ < 0.3 or (SITE_POLY and not _inpoly((x0, y0), SITE_POLY)):
            continue
        S.append(((x0, y0), (x1, y1), (z0_ + z1) / 2.0, ((x1 - x0) / L_, (y1 - y0) / L_)))
    cell = {}
    for i, (a, b, z, u) in enumerate(S):
        cell.setdefault((int((a[0] + b[0]) / 2 // 2), int((a[1] + b[1]) / 2 // 2)), []).append(i)
    par = list(range(len(S)))

    def fd(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    for i, (a, b, z, u) in enumerate(S):
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                for j in cell.get((int(m[0] // 2) + di, int(m[1] // 2) + dj), []):
                    if j <= i:
                        continue
                    a2, b2, z2, u2 = S[j]
                    if abs(u[0] * u2[0] + u[1] * u2[1]) < 0.9 or not (0.03 <= abs(z2 - z) <= 0.40):
                        continue
                    m2 = ((a2[0] + b2[0]) / 2, (a2[1] + b2[1]) / 2)
                    if math.hypot(m2[0] - m[0], m2[1] - m[1]) <= 0.8:
                        par[fd(i)] = fd(j)
    G = {}
    for i in range(len(S)):
        G.setdefault(fd(i), []).append(i)
    tr, n_fl, n_lone = [], 0, 0
    for gi in G.values():
        if len(gi) < 2:
            n_lone += 1
            continue
        n_fl += 1
        gi.sort(key=lambda k: S[k][2])
        u0 = S[gi[0]][3]
        for k1, k2 in zip(gi, gi[1:]):
            a1, b1, z1, u1 = S[k1]
            a2, b2, z2, u2 = S[k2]
            if u1[0] * u0[0] + u1[1] * u0[1] < 0:
                a1, b1 = b1, a1
            if u2[0] * u0[0] + u2[1] * u0[1] < 0:
                a2, b2 = b2, a2
            P = [a1, b1, b2, a2]
            if abs(area(P)) < 0.05:
                continue
            gs = [g for g in (tin.z(q[0] - ox, q[1] - oy) for q in P) if g is not None]
            lo = min(gs + [z1 - 0.2]) - 0.1
            tr.append(dict(level=round(z1 - z0, 3), thickness=round(max(0.1, z1 - lo), 3),
                           polygonCoordinates=[xy(q) for q in P], _mat="stair"))
    if tr and "CreateSlabs" not in miss:
        g_ = ac.create("CreateSlabs", "slabsData", tr, u"survey stairs * existing (survey): treads (Slab tool)")
        made += [g for g in g_ if g]
        EXTRA_OPS.extend((g, "Subtraction", d["polygonCoordinates"]) for g, d in zip(g_, tr) if g)
    log.append(u"survey stairs (BINA_MERDIVEN): %d flights, %d treads at their surveyed heights, down to the ground and "
               u"cutting it; %d lone step edges not built (no second edge to give the tread depth)" % (n_fl, len(tr), n_lone))
    return made


# ================================================================ v1.45: layers, GDL objects, bank zones, people + cars
TREE_KIND = {"trees_plane": "plane", "trees_ash": "ash", "trees_stone_pine": "stone_pine", "trees_rosemary": "rosemary",
             "trees_willow": "willow", "trees_olive": "olive", "trees_tamarisk": "tamarisk"}   # v1.57: own willow + tamarisk   # v1.47: his 3 other species
SURVEY_KIND = {"SEMBOL_TEK_AGAC": "deciduous", "SEMBOL_YPDKN_AGAC": "evergreen", "SEMBOL_YAP_DOKMEYEN": "evergreen"}
OLIVE_H, OLIVE_D = 5.0, 5.0                         # m: survey olive height (v1.46: inside 4-8 m RHS and 5-10 m vdberk, R5); crown ASSUMED (sources conflict 1.5-2.5 vs 8-12 m)
# survey symbol layer -> (object kind, width, depth, height m: ASSUMED, label)
FURN_LAMP = (1.2, 0.4, 6.0)   # v1.89: the lamp size below, for the log
FURN = {"SEMBOL_CAD_SOKAK_LAM": ("lamp", 1.2, 0.4, 6.0, u"street lamps"),
        "SEMBOL_CESME": ("fountain", 1.4, 0.7, 2.2, u"fountains"),
        "HIDRO_CESME": ("fountain", 1.4, 0.7, 2.2, u"fountains (hydro)"),
        "SEMBOL_DURAK": ("bus_stop", 3.0, 1.5, 2.6, u"bus stops"),
        "SEMBOL_HEYKEL": ("statue", 1.2, 1.2, 3.0, u"statues"),
        "SEMBOL_ABIDE": ("statue", 2.0, 2.0, 5.0, u"monuments"),
        "SEMBOL_BAYRAK_DIREGI": ("flag", 1.6, 0.2, 10.0, u"flag poles"),
        "SEMBOL_MINARE": ("minaret", 3.2, 3.2, 30.0, u"minarets")}
PERSON_H = 1.70                                     # m: ASSUMED (R5: men about 1.73 m, press citing TUIK; women NOT FOUND)
CAR_H = 1.45                                        # m: ASSUMED
BANK_PAIR_M = 20.0                                  # m: a top-of-slope point pairs with the nearest toe within this


def _tree3d(trunk, clumps, crown_cone=None, bark="Bark - Deciduous", leaf="Foliage - Leaves Tree Small", res=8):
    """GDL 3D script of a simplified tree in a unit box (A x B x ZZYZX): trunk segments (x, y, z, rotz, roty, h, r1,
    r2), leaf clumps (x, y, z, r, mulz)"""
    L = ["MUL A, B, ZZYZX", "RESOL %d" % res, 'MATERIAL "%s"' % bark]
    for x, y, z, rz, ry, h, r1, r2 in trunk:
        L += ["ADD %.3f, %.3f, %.3f" % (x, y, z), "ROTZ %.1f" % rz, "ROTY %.1f" % ry,
              "CONE %.3f, %.4f, %.4f, 90, 90" % (h, r1, r2), "DEL 3"]
    L.append('MATERIAL "%s"' % leaf)
    if crown_cone:
        z, h, r = crown_cone
        L += ["ADDZ %.3f" % z, "CONE %.3f, %.3f, 0.01, 90, 90" % (h, r), "DEL 1"]
    for x, y, z, r, mz in clumps:
        L += ["ADD %.3f, %.3f, %.3f" % (x, y, z), "MULZ %.3f" % mz, "SPHERE %.3f" % r, "DEL 2"]
    L.append("DEL 1")
    return u"\n".join(L) + u"\n"


def _ring(n, rad, z, r, mz, phase=0.0):
    return [(rad * math.cos(math.radians(phase + 360.0 * k / n)), rad * math.sin(math.radians(phase + 360.0 * k / n)),
             z, r, mz) for k in range(n)]


GDL3D = {
    "olive": _tree3d([(0, 0, 0, 0, 10, 0.25, 0.06, 0.045), (0.03, 0, 0.24, 0, -25, 0.22, 0.04, 0.025),
                      (0.02, 0, 0.24, 120, 30, 0.22, 0.035, 0.02), (0.02, 0, 0.24, 240, 28, 0.2, 0.03, 0.02)],
                     [(0.12, 0.05, 0.55, 0.22, 0.6), (-0.15, 0.1, 0.6, 0.2, 0.6), (0.05, -0.18, 0.58, 0.21, 0.6),
                      (-0.05, 0.15, 0.75, 0.2, 0.55), (0.1, -0.05, 0.78, 0.19, 0.55), (-0.12, -0.12, 0.72, 0.18, 0.55),
                      (0, 0, 0.86, 0.16, 0.5)], leaf="Foliage - Wild grapes"),
    "plane": _tree3d([(0, 0, 0, 0, 0, 0.45, 0.05, 0.035), (0, 0, 0.4, 0, 20, 0.25, 0.03, 0.02),
                      (0, 0, 0.4, 180, 20, 0.25, 0.03, 0.02)],
                     _ring(7, 0.24, 0.62, 0.21, 0.8) + [(0, 0, 0.82, 0.25, 0.7)]),
    "ash": _tree3d([(0, 0, 0, 0, 0, 0.42, 0.04, 0.03)],
                   [(0, 0, 0.55, 0.3, 0.9), (0.15, 0.1, 0.7, 0.25, 0.8), (-0.15, -0.1, 0.72, 0.25, 0.8),
                    (0, 0.15, 0.85, 0.22, 0.8), (0.05, -0.15, 0.85, 0.2, 0.8)]),
    "deciduous": _tree3d([(0, 0, 0, 0, 4, 0.4, 0.045, 0.03), (0, 0, 0.38, 60, 22, 0.2, 0.025, 0.015)],
                         _ring(5, 0.18, 0.62, 0.24, 0.85, 20) + [(0, 0, 0.8, 0.26, 0.8)]),
    "stone_pine": _tree3d([(0, 0, 0, 0, 8, 0.66, 0.04, 0.028)],
                          [(0, 0, 0.82, 0.36, 0.3)] + _ring(4, 0.2, 0.8, 0.22, 0.3, 45), bark="Bark - Deciduous"),
    "evergreen": _tree3d([(0, 0, 0, 0, 0, 0.15, 0.045, 0.035)], [(0, 0, 0.3, 0.33, 1.0)], crown_cone=(0.1, 0.9, 0.42)),
    # v1.57: weeping willow: short leaning trunk, broad dome with long hanging clumps down to near the ground
    "willow": _tree3d([(0, 0, 0, 0, 6, 0.35, 0.06, 0.045), (0, 0, 0.32, 40, 25, 0.2, 0.035, 0.02),
                       (0, 0, 0.32, 220, 25, 0.2, 0.035, 0.02)],
                      [(0, 0, 0.75, 0.3, 0.6)] + _ring(6, 0.3, 0.5, 0.16, 2.2, 15) + _ring(6, 0.18, 0.62, 0.17, 1.6, 45)),
    # v1.57: tamarisk: several thin stems from the ground, loose feathery crown of small clumps
    "tamarisk": _tree3d([(0, 0, 0, 0, 12, 0.5, 0.03, 0.02), (0, 0, 0, 120, 18, 0.45, 0.025, 0.015),
                         (0, 0, 0, 240, 15, 0.48, 0.025, 0.015)],
                        _ring(5, 0.22, 0.55, 0.16, 0.9, 10) + _ring(4, 0.12, 0.78, 0.15, 0.8, 50) + [(0, 0, 0.88, 0.13, 0.8)],
                        leaf="Foliage - Wild grapes"),
    "rosemary": _tree3d([], [(0, 0, 0.3, 0.45, 0.7), (0.2, 0.1, 0.35, 0.3, 0.8), (-0.2, -0.1, 0.35, 0.3, 0.8)],
                        leaf="Foliage - Wild grapes"),
    # v2.11ab (Aras 25 Nov 09:20 UTC "we need bushes and such"): a rounded leafy shrub
    "shrub": _tree3d([], [(0, 0, 0.42, 0.4, 0.95), (0.2, 0.12, 0.38, 0.3, 0.9), (-0.2, -0.14, 0.36, 0.3, 0.9),
                          (0.1, -0.22, 0.33, 0.27, 0.9), (-0.12, 0.2, 0.34, 0.27, 0.9)], res=6),
    # v2.11ab (Aras 25 Nov 09:13 UTC "reed beds should be drawn more properly mroe detailed and in the water"): a reed
    # clump: 14 thin stems spread over its width A (golden-angle), leaning a little, every other one with a seed head;
    # it stands on the river bed and rises through the water (ZZYZX = bed to tips)
    "reed": u"""RESOL 3
MATERIAL "%s"
nn = 14
FOR ii = 1 TO nn
aa = ii * 137.508
rr = A / 2 * SQR(ii / nn)
hh = ZZYZX * (0.78 + 0.02 * (ii MOD 10))
ADD rr * COS(aa), rr * SIN(aa), 0
ROTZ aa
ROTY ((ii MOD 7) - 3) * 2
CONE hh, 0.007, 0.002, 90, 90
IF (ii MOD 2) = 0 THEN
ADDZ hh * 0.84
CONE hh * 0.14, 0.016, 0.003, 90, 90
DEL 1
ENDIF
DEL 3
NEXT ii
""" % MAT["reed"][0],
    "lamp": u"""RESOL 12
MATERIAL "Paint - Anthracite"
CYLIND ZZYZX, 0.07
ADD 0, 0, ZZYZX - 0.08
ROTY 90
CYLIND 0.9, 0.04
DEL 2
ADD 0.65, -0.13, ZZYZX - 0.22
BLOCK 0.5, 0.26, 0.14
DEL 1
""",
    "fountain": u"""MATERIAL "Stone - Marble Carrara White"
ADD -A/2, -B/2, 0
BLOCK A, B, ZZYZX
DEL 1
ADD -A/2 - 0.1, -B/2 - 0.5, 0
BLOCK A + 0.2, 0.5, 0.45
DEL 1
MATERIAL "Water - Pond"
ADD -A/2, -B/2 - 0.45, 0.35
BLOCK A, 0.4, 0.06
DEL 1
""",
    "bus_stop": u"""RESOL 10
MATERIAL "Metal - Steel"
FOR i = 0 TO 1
FOR j = 0 TO 1
ADD -A/2 + 0.1 + i * (A - 0.2), -B/2 + 0.1 + j * (B - 0.2), 0
CYLIND ZZYZX, 0.05
DEL 1
NEXT j
NEXT i
ADD -A/2 - 0.1, -B/2 - 0.1, ZZYZX
BLOCK A + 0.2, B + 0.2, 0.08
DEL 1
MATERIAL "Glass - Clear Fast"
ADD -A/2 + 0.1, B/2 - 0.12, 0.15
BLOCK A - 0.2, 0.02, ZZYZX - 0.3
DEL 1
MATERIAL "Wood - Oak Light"
ADD -A/2 + 0.3, B/2 - 0.55, 0.45
BLOCK A - 0.6, 0.4, 0.05
DEL 1
""",
    "bench": u"""RESOL 8
MATERIAL "Metal - Steel"
FOR i = 0 TO 1
ADD -A/2 + 0.1 + i * (A - 0.25), -B/2 + 0.05, 0
BLOCK 0.05, B - 0.1, 0.42
DEL 1
NEXT i
MATERIAL "Wood - Oak Light"
ADD -A/2, -B/2, 0.42
BLOCK A, B * 0.75, 0.05
DEL 1
ADD -A/2, B/2 - 0.06, 0.47
BLOCK A, 0.05, ZZYZX - 0.47
DEL 1
""",
    "statue": u"""RESOL 12
MATERIAL "Stone - Granite Gray"
ADD -A/2, -B/2, 0
BLOCK A, B, ZZYZX * 0.4
DEL 1
MATERIAL "Metal - Bronze"
ADDZ ZZYZX * 0.4
CONE ZZYZX * 0.45, A * 0.18, A * 0.12, 90, 90
ADDZ ZZYZX * 0.5
SPHERE A * 0.1
DEL 2
""",
    "flag": u"""RESOL 10
MATERIAL "Metal - Aluminium"
CYLIND ZZYZX, 0.06
MATERIAL "Paint - Vermilion"
ADD 0.06, -0.005, ZZYZX - 1.2
BLOCK 1.5, 0.01, 1.0
DEL 1
""",
    "minaret": u"""RESOL 16
MATERIAL "Stone - Limestone Fine"
CYLIND ZZYZX * 0.12, A/2
ADDZ ZZYZX * 0.12
CONE ZZYZX * 0.6, A * 0.38, A * 0.33, 90, 90
ADDZ ZZYZX * 0.6
CYLIND 0.4, A/2
ADDZ 0.4
CONE ZZYZX * 0.14, A * 0.28, A * 0.26, 90, 90
ADDZ ZZYZX * 0.14
MATERIAL "Metal - Zinc"
CONE ZZYZX * 0.14 - 0.4, A * 0.3, 0.02, 90, 90
DEL 4
""",
    "person": u"""RESOL 8
MATERIAL "Paint - Light Gray"
ADD -0.08, 0, 0
CYLIND ZZYZX * 0.47, 0.06
DEL 1
ADD 0.08, 0, 0
CYLIND ZZYZX * 0.47, 0.06
DEL 1
ADDZ ZZYZX * 0.47
CONE ZZYZX * 0.35, 0.16, 0.19, 90, 90
ADDZ ZZYZX * 0.43
SPHERE 0.1
DEL 2
""",
    "car": u"""RESOL 10
MATERIAL "Paint - Light Gray"
ADD -A/2, -B/2, 0.25
BLOCK A, B, ZZYZX * 0.42
DEL 1
MATERIAL "Glass - Blue"
ADD -A * 0.22, -B/2 + 0.08, 0.25 + ZZYZX * 0.42
BLOCK A * 0.48, B - 0.16, ZZYZX * 0.38
DEL 1
MATERIAL "Paint - Anthracite"
FOR i = 0 TO 1
FOR j = 0 TO 1
ADD -A/2 + 0.75 + i * (A - 1.5), -B/2 + 0.1 + j * (B - 0.2), 0.3
ROTX 90
CYLIND 0.18, 0.3
DEL 2
NEXT j
NEXT i
""",
}
GDL2D_TREE = u"HOTSPOT2 0, 0\nCIRCLE2 0, 0, A / 2\nCIRCLE2 0, 0, A / 20\n"
GDL2D_OBJ = u"HOTSPOT2 0, 0\nPROJECT2 3, 270, 2\n"


def setup_layers(ac, log):
    """v1.45: one BGA layer per part + layer combinations"""
    LAYER_ID.clear()
    lay_ = [dict({"name": n_}, **({"isHidden": True} if p_ in ("seo_ops", "people_sec") or p_.startswith("view_") or (
                p_.startswith("water_") and p_ != "water_" + WATER_SHOW) else {})) for p_, n_ in LAYER_NAME.items()]
    join_ = [LAYER_NAME[p_] for p_ in LAYER_JOIN if p_ in LAYER_NAME]
    try:                                              # v2.16aa: every layer states its intersection group
        ac.t("CreateLayers", {"layerDataArray": [dict(d_, intersectionGroupNr=1 if d_["name"] in join_ else 0) for d_ in lay_],
                              "overwriteExisting": False})
    except Exception as ex:
        log.append(u"layers: %s (kept the existing ones)" % ex)
        try:
            ac.t("CreateLayers", {"layerDataArray": lay_, "overwriteExisting": False})
        except Exception as ex2:
            log.append(u"layers: %s (kept the existing ones)" % ex2)
    try:                                              # v2.16aa: also where the layer was already there with group 0
        ac.t("CreateLayers", {"layerDataArray": [{"name": n_, "intersectionGroupNr": 1} for n_ in join_],
                              "overwriteExisting": True})
        log.append(u"layers (v2.16aa): elements join on %s (intersection group 1): walls close at shared corners, walls, "
                   u"slabs, beams and columns meet by their building materials" % u", ".join(join_))
    except Exception as ex:
        log.append(u"FLAG layers (v2.16aa): intersection group 1 not set (%s): house walls will not join at corners" % ex)
    try:
        at = dict((a.get("name"), a) for a in (ac.t("GetAttributesByType", {"attributeType": "Layer"}).get("attributes") or []))
        for p, n_ in LAYER_NAME.items():
            if n_ in at:
                LAYER_ID[p] = int(at[n_]["index"])
        uns_ = set(p for p in LAYER_NAME if p.startswith(u"unsure_"))   # v1.46: the unsure masterplan layers
        combos = {u"BGA - all": set(), SEC_ALL: set(),
                  u"BGA - existing only": {"proposal"} | uns_,
                  u"BGA ? unsure only (check)": set(p for p in LAYER_NAME if p not in uns_ and p != "terrain"),
                  u"BGA - proposal on terrain": {"buildings", "houses", "structure", "greenery", "furniture", "people", "stairs"},
                  u"BGA - terrain + water": {"streets", "stairs", "buildings", "houses", "structure", "greenery", "furniture",
                                              "people", "proposal", "bridges", "reg", "other"}}
        for s_ in SEASONS_W:                               # v2.10: the whole model with one season's water
            combos[u"BGA - season " + s_] = set()
        for p in LAYER_NAME:                               # v1.58: each section view: its own ground, no tiles
            if p.startswith("view_"):
                combos[u"BGA - section " + p[5:]] = set(q for q in LAYER_NAME if q == "terrain" or (
                    q.startswith("view_") and q != p))
        ac.t("CreateLayerCombinations", {"overwriteExisting": True, "layerCombinationDataArray": [
            dict(name=cn, layers=[dict(attributeId=at[LAYER_NAME[p]]["attributeId"], isHidden=p in hid or p == "seo_ops" or (
                                           p.startswith("view_") and not cn.startswith(u"BGA - section ")) or (
                                           p == "people_sec" and cn != SEC_ALL and not cn.startswith(u"BGA - section ")) or (
                                           p.startswith("water_") and p[6:] != (cn[13:] if cn.startswith(u"BGA - season ")
                                                                               else WATER_SHOW)),
                                       isLocked=False)
                                  for p in LAYER_NAME if LAYER_NAME[p] in at]) for cn, hid in combos.items()]})
        log.append(u"layers (v1.45): %d BGA layers, combinations %s" % (len(LAYER_ID), u", ".join(combos)))
    except Exception as ex:
        log.append(u"FLAG layers / combinations not made (%s)" % ex)


GDL_OBJECTS = True                                # v1.68 on again (v1.63-v1.67 off)
GDL_ERR = [u""]                                   # v1.55: first reason a GDL object was not made


TREE_LIB_KEYS = {"olive": ("olive", "olea"), "plane": ("plane", "platan"), "ash": ("ash", "fraxinus"),
                 "stone_pine": ("stone pine", "pinus pinea", "pine"), "deciduous": ("deciduous", "broadleaf", "oak"),
                 "evergreen": ("evergreen", "cypress", "conifer"), "rosemary": ("rosemary", "shrub", "bush"),
                 "willow": ("willow", "salix"), "tamarisk": ("tamarisk", "tamarix", "shrub")}   # v1.78: name words
TREE_LIB_GROUP = {"olive": ("deciduous", "broadleaf", "tree"), "plane": ("deciduous", "broadleaf", "tree"),
                  "ash": ("deciduous", "broadleaf", "tree"), "deciduous": ("tree",), "willow": ("deciduous", "tree"),
                  "stone_pine": ("conifer", "tree"), "evergreen": ("conifer", "tree"),
                  "rosemary": ("bush", "plant"), "tamarisk": ("bush", "deciduous", "tree")}   # v1.79: generic fallback


# v1.83 (Aras 19 Nov 09:04 "those tree's are awful use rather high poly real 3d trees"): the real 3D tree models of the
# Archicad 30 library first (read from his library 19 Nov); v1.79 took the old symbolic "Deciduous Trees" / "Pine Trees"
# / "Shrubs" parts
TREE_LIB_EXACT = {"olive": ("Tree Model Detailed",), "plane": ("Tree Model Detailed",), "ash": ("Tree Model Detailed",),
                  "deciduous": ("Tree Model Detailed",), "willow": ("Tree Model Detailed",),
                  "tamarisk": ("Tree Model Detailed",), "stone_pine": ("Pine Tree Model", "Tree Model Detailed"),
                  "evergreen": ("Pine Tree Model", "Tree Model Detailed"),
                  "rosemary": ("Shrubs", "Tree Model Simple 1", "Tree Model Detailed")}   # v1.88: Fronded Tree variable
# was refused for all 19 rosemary on 20 Nov (Desktop log line 178)


def _lib_trees(names, log):
    """v1.78 (Aras 19 Nov "trees are really bad"): per species the loaded library part whose name holds a tree word of
    that species, preferring 'detailed' / 'realistic' / '3D' ones; the AcBuild GDL tree only where none matches"""
    # v1.79: a plant word is always needed and the species word must start a word (v1.78 let "ash" match "washbasin");
    # a species with no part of its own takes the most detailed generic tree of its group (broadleaf / conifer / shrub)
    nl = [(n_, (n_ or u"").lower()) for n_ in names if n_ and not (n_ or u"").startswith((u"BGA ", u"Bergama "))]
    nl = [(n_, l_) for n_, l_ in nl if re.search(u"(^|[^a-z])(tree|shrub|bush|plant|palm|conifer|deciduous)", l_)]
    rank = lambda x: (("detail" in x[1]) * 3 + ("realistic" in x[1]) * 2 + ("3d" in x[1]), -len(x[1]))
    pick, n_lib = {}, 0
    have_ = set(n_ for n_ in names if n_)
    for kind, keys in TREE_LIB_KEYS.items():
        best = next((n_ for n_ in TREE_LIB_EXACT.get(kind, ()) if n_ in have_), None)   # v1.83: real 3D models
        if best:
            LIBN[kind] = pick[kind] = best
            n_lib += 1
            continue
        for k_ in keys + TREE_LIB_GROUP.get(kind, ()):   # its own words first, then its group's
            c_ = [(n_, l_) for n_, l_ in nl if re.search(u"(^|[^a-z])" + re.escape(k_), l_)]
            if c_:
                best = max(c_, key=rank)[0]
                break
        if best:
            LIBN[kind] = best
            pick[kind] = best
            n_lib += 1
    log.append(u"trees (v1.83): Archicad library parts used: %s; AcBuild GDL trees kept for: %s (no library match)" % (
        u", ".join(u"%s -> %s" % kv for kv in sorted(pick.items())) or u"none",
        u", ".join(k for k in sorted(TREE_LIB_KEYS) if k not in pick) or u"none"))


LAMP_LIB = ("Street Lamp 02", "Street Lamp 03", "Street Lamp 04", "Street Lamp 01")   # v2.16af: 02 first (Desktop 27 Nov 2026, Lamp tool, pole 6 m: head 0.68 m each side; 01 keeps a 4.98 m arm on any pole);   # v1.88 (Aras 20 Nov 09:50 "these lamps are wrong")
LAMP_OWN = [None]          # v1.88: AcBuild's own lamp part, the fallback
LAMP_POLE_R = 0.15         # v1.89: m, lamp pole radius for the collision check (ASSUMED)
LAMP_MERGE_M = 3.2         # v1.88: survey lamp points closer than this are one lamp (the survey symbol gives 2-3 points
                           # per lamp: 79 of 101 lamps stood 1.2-2.6 m from another, 20 Nov)


def _merge_pts(P, d):
    """v1.88: points closer than d (chained) as one point at their middle, with the first one's angle"""
    out, used = [], [False] * len(P)
    for i, p in enumerate(P):
        if used[i]:
            continue
        grp, k = [i], 0
        used[i] = True
        while k < len(grp):
            q = P[grp[k]]
            for j in range(len(P)):
                if not used[j] and math.hypot(P[j][0] - q[0], P[j][1] - q[1]) < d:
                    used[j] = True
                    grp.append(j)
            k += 1
        out.append((sum(P[g][0] for g in grp) / len(grp), sum(P[g][1] for g in grp) / len(grp), P[grp[0]][2]))
    return out


def _road_angle(x, y):
    """v1.88: the angle from (x, y) to the nearest road cover piece, or None"""
    if not COVER_ON[0]:
        return None
    S_ = _shp()
    if not S_:
        return None
    sg_ = S_[1]
    rd = [p["poly"] for p in COVER_PIECES if p["mat"] == "road"]
    if not rd:
        return None
    if ROAD_TREE[0] is None:
        ROAD_TREE[0] = (S_[3].STRtree(rd), rd)
    tr, rd = ROAD_TREE[0]
    pt = sg_.Point(x, y)
    try:
        j = tr.nearest(pt)
    except Exception:
        return None
    if j is None:
        return None
    from shapely.ops import nearest_points
    q = nearest_points(rd[int(j)], pt)[0]
    if math.hypot(q.x - x, q.y - y) < 0.05 or math.hypot(q.x - x, q.y - y) > 15.0:
        return None
    return math.atan2(q.y - y, q.x - x)


ROAD_TREE = [None]


LIBF = {}                 # v2.10: park furniture kind -> Archicad library part name
FURN_LIB_KEYS = {"bench": ("park bench", "bench"), "bin": ("litter bin", "waste bin", "trash", "litter", "rubbish", "bin"),
                 "picnic": ("picnic",), "bike": ("bicycle rack", "bike rack", "bicycle stand")}


def _lib_furn(names, log):
    """v2.10 (Aras 24 Nov 17:51 UTC "you can add more furnishing from archicad library for parks"): per kind the loaded
    Archicad library part whose name holds its word (a word start), outdoor / park / street ones first"""
    LIBF.clear()
    nl = [(n_, (n_ or u"").lower()) for n_ in names if n_ and not (n_ or u"").startswith((u"BGA ", u"Bergama "))]
    rank = lambda x: (("park" in x[1]) * 2 + ("outdoor" in x[1] or "street" in x[1] or "urban" in x[1]), -len(x[1]))
    for kind, keys in FURN_LIB_KEYS.items():
        for k_ in keys:
            c_ = [(n_, l_) for n_, l_ in nl if re.search(u"(^|[^a-z])" + re.escape(k_) + u"($|[^a-z])", l_)]
            if c_:
                LIBF[kind] = max(c_, key=rank)[0]
                break
    log.append(u"park furniture (v2.10): Archicad library parts used: %s; none found for: %s" % (
        u", ".join(u"%s -> %s" % kv for kv in sorted(LIBF.items())) or u"none",
        u", ".join(k for k in sorted(FURN_LIB_KEYS) if k not in LIBF) or u"none"))


def setup_library(ac, log):
    """v1.79: AcBuild's GDL objects, then Archicad's own detailed trees per species in EVERY case (v1.78 picked them only
    when the embedded library call succeeded; it timed out on 19 Nov and all 803 trees were left out)"""
    _setup_library(ac, log)
    _setup_objects(ac, log)                               # v2.16ai: Aras's own objects (proposal file only)
    if GDL_OBJECTS:
        try:
            av = ac.t("GetAvailableLibraryParts", {}, 900.0).get("libraryParts") or []
            nms_ = set(p.get("documentName") or (p.get("fileName") or u"").rsplit(u".", 1)[0] for p in av)
            pic_ = set(p.get("documentName") or (p.get("fileName") or u"").rsplit(u".", 1)[0] for p in av   # v2.16al
                       if (p.get("fileName") or u"").lower().endswith((u".png", u".jpg", u".jpeg", u".tif", u".tiff", u".bmp", u".gif")))
            _lib_trees(nms_, log)
            _lib_furn(nms_, log)                           # v2.10: park furniture from the Archicad library
            _lib_sym(nms_ - pic_, log)                     # v2.16af: the parts for his symbol layers (no picture files)
            lp_ = next((n_ for n_ in LAMP_LIB if n_ in nms_), None)
            if lp_ and "lamp" in LIBN:                     # v1.88: Archicad's own street lamp (was AcBuild's box lamp)
                LAMP_OWN[0] = LIBN["lamp"]
                LIBN["lamp"] = lp_
                log.append(u"street lamps (v1.88): Archicad library part %s (AcBuild's own lamp only where it is refused)" % lp_)
        except Exception as ex:
            if _ac_gone(ex):
                raise
            log.append(u"FLAG trees: Archicad's library parts not listed (%s)" % ex)


def _setup_library(ac, log):
    """v1.45: AcBuild's GDL objects (trees, street furniture, people, cars) in its own loaded library folder"""
    LIBN.clear()
    if not GDL_OBJECTS:                                   # v1.63 (Aras 12:11): the file is heavy enough
        log.append(u"GDL objects: off (v1.63, Aras 18 Nov): trees as trunk + crown slabs, no street furniture / people / cars")
        return
    if ac.has("CreateLibraryParts"):                      # v1.62: embedded library, scripts in the same call
        try:
            av = ac.t("GetAvailableLibraryParts", {}, 900.0).get("libraryParts") or []
            dn_ = set(p.get("documentName") for p in av)
            LIB_DN.clear()
            LIB_DN.update(n_ for n_ in dn_ if n_)
            par = next((n_ for n_ in (u"Model Element", u"General Object") if n_ in dn_), u"Model Element")
            LIB_PAR[0] = par                              # v1.75: for the bridge objects
            kinds_, data_ = [], []
            for kind, s3 in GDL3D.items():
                nm = u"BGA %s" % kind.replace("_", " ").title()
                s2 = GDL2D_TREE if kind in ("olive", "plane", "ash", "deciduous", "stone_pine", "evergreen", "rosemary",
                                            "willow", "tamarisk", "shrub") else GDL2D_OBJ
                kinds_.append(kind)
                data_.append(dict(name=nm, parentName=par, path=u"BGA/%s.gsm" % nm, script3D=s3, script2D=s2))
            import hashlib                                # v1.79: the same scripts already embedded: not sent again
            h_ = hashlib.sha1(json.dumps(data_, sort_keys=True).encode("utf-8")).hexdigest()
            hf_ = os.path.join(CACHE_DIR, "gdl_scripts.sha1")
            try:
                old_h = open(hf_).read().strip()
            except Exception:
                old_h = None
            if old_h == h_ and all(d_["name"] in dn_ for d_ in data_):
                for kind, d_ in zip(kinds_, data_):
                    LIBN[kind] = d_["name"]
                log.append(u"GDL objects (v1.79): %d embedded part(s) already in the project with the same scripts: "
                           u"not sent again" % len(LIBN))
                return
            try:                                          # written first: a call that times out may still embed them
                os.makedirs(CACHE_DIR, exist_ok=True)
                with open(hf_, "w") as f_:
                    f_.write(h_)
            except Exception:
                pass
            r_ = ac.t("CreateLibraryParts", {"libraryParts": data_, "overwriteExisting": True}, 900.0)
            for kind, d_, e in zip(kinds_, data_, r_.get("libraryParts") or []):
                if isinstance(e, dict) and not e.get("error"):
                    LIBN[kind] = d_["name"]
                elif not GDL_ERR[0]:
                    GDL_ERR[0] = u"%s: %s" % (d_["name"], json.dumps(e)[:300])
            log.append(u"GDL objects (v1.62, embedded library, parent %s): %d of %d made%s" % (
                par, len(LIBN), len(GDL3D), u"" if len(LIBN) == len(GDL3D) else u"; FLAG first reason: %s" % GDL_ERR[0]))
            if LIBN:
                return
        except Exception as ex:
            if _ac_gone(ex):
                raise
            try:                                          # v1.79: a timed-out call may have embedded them all the same
                dn2_ = set(p.get("documentName") for p in (ac.t("GetAvailableLibraryParts", {}, 900.0).get("libraryParts") or []))
                for kind in GDL3D:
                    if u"BGA %s" % kind.replace("_", " ").title() in dn2_:
                        LIBN[kind] = u"BGA %s" % kind.replace("_", " ").title()
            except Exception:
                pass
            if LIBN:
                log.append(u"FLAG GDL objects: the embedded library call failed (%s), but %d of %d parts are in the project: "
                           u"used" % (ex, len(LIBN), len(GDL3D)))
                return
            log.append(u"FLAG GDL objects in the embedded library not made (%s): trying the library folder" % ex)
    need = ("GetLibraries", "SetLibraries", "GetAvailableLibraryParts", "CreateLibraryPart", "SetLibraryPartScripts",
            "CreateObjects")
    if not all(ac.has(c) for c in need):
        log.append(u"FLAG GDL objects: Tapir lacks %s: trees stay slab trees, no street furniture" % u", ".join(
            c for c in need if not ac.has(c)))
        return
    try:
        os.makedirs(LIB_DIR, exist_ok=True)
        libs = ac.t("GetLibraries").get("libraries") or []
        loc = [l_.get("path") for l_ in libs if l_.get("path") and "local" in (l_.get("type") or u"").lower()]
        if not any(os.path.normcase(os.path.abspath(p)) == os.path.normcase(os.path.abspath(LIB_DIR)) for p in loc):
            ac.t("SetLibraries", {"libraries": [{"path": p} for p in loc + [LIB_DIR]]}, 900.0)
        av = ac.t("GetAvailableLibraryParts", {}, 900.0).get("libraryParts") or []
        fn_ = dict((p.get("fileName"), p) for p in av if p.get("fileName"))
        anc = next((n_ for n_ in ("General GDL Object.gsm", "Model Element.gsm", "Object.gsm") if n_ in fn_), None) or \
            next((n_ for n_ in fn_ if "general" in n_.lower() and "object" in n_.lower()), None)
        if not anc:
            log.append(u"FLAG GDL objects: no general object subtype found in the loaded libraries")
            return
        TODO_ = []                                        # v1.56: (kind, name, 3D, 2D) still to script
        for kind, s3 in GDL3D.items():
            nm = u"Bergama %s" % kind.replace("_", " ").title()
            path = os.path.join(LIB_DIR, nm + u".gsm")
            if not os.path.isfile(path):
                ac.t("CreateLibraryPart", {"path": path, "ancestorSubtype": anc}, 900.0)
            s2 = GDL2D_TREE if kind in ("olive", "plane", "ash", "deciduous", "stone_pine", "evergreen", "rosemary", "willow", "tamarisk") \
                else GDL2D_OBJ
            TODO_.append((kind, nm, s3, s2))              # v1.56: scripts set after one library reload (below)
        for k_try in (0, 1):                              # v1.56: the new .gsm files are loaded only after a reload
            if not TODO_:
                break
            try:
                if ac.has("ReloadLibraries"):
                    ac.t("ReloadLibraries", {}, 900.0)
                else:
                    libs = ac.t("GetLibraries").get("libraries") or []
                    loc = [l_.get("path") for l_ in libs if l_.get("path") and "local" in (l_.get("type") or u"").lower()]
                    ac.t("SetLibraries", {"libraries": [{"path": p} for p in loc]}, 900.0)
            except Exception as ex:
                GDL_ERR[0] = GDL_ERR[0] or u"library reload: %s" % ex
            left_ = []
            for kind, nm, s3, s2 in TODO_:
                r_ = ac.t("SetLibraryPartScripts", {"libraryParts": [{"name": nm + u".gsm", "scripts": {"3d": s3, "2d": s2}}]})
                if any(isinstance(e, dict) and e.get("success") for e in (r_.get("executionResults") or [])):
                    LIBN[kind] = nm
                else:
                    left_.append((kind, nm, s3, s2))
                    if k_try and not GDL_ERR[0]:          # v1.55: Archicad's reason, logged once
                        GDL_ERR[0] = u"%s: %s" % (nm, json.dumps((r_.get("executionResults") or [r_])[:1])[:300])
            TODO_[:] = left_
            if not TODO_:
                break
        log.append(u"GDL objects (v1.45, ancestor %s, in %s): %s" % (anc, LIB_DIR, u", ".join(sorted(LIBN.values()))))
        if len(LIBN) < len(GDL3D):
            log.append(u"FLAG GDL objects not made: %s (first reason: %s)" % (
                u", ".join(k for k in GDL3D if k not in LIBN), GDL_ERR[0] or u"none given"))   # v1.55
    except Exception as ex:
        log.append(u"FLAG GDL objects not made (%s): trees stay slab trees, no street furniture" % ex)
        LIBN.clear()


def _jit(x, y):
    """v1.45: a stable pseudo-random (0..1) pair from a position (the same every pass: elements are kept)"""
    a = math.sin(x * 12.9898 + y * 78.233) * 43758.5453
    b = math.sin(x * 39.3468 + y * 11.135) * 24634.6345
    return a - math.floor(a), b - math.floor(b)


PARK_FURNISH = True       # v2.10 (Aras 24 Nov 17:49-17:50 UTC: "that park looks weird it needs some furnishing to look
                          # proper please fix that aswell", "and do it for other parks aswell"): the survey parks get trees
                          # and benches; ALL sizes, spacings and the species mix below are ASSUMED (no design for them)
GREEN_FURNISH = True      # v2.11ab: his own green areas furnished too (shrubs, benches, lamps)
SHRUB_GRID_M = 5.0        # v2.11ab: m, one shrub group per this grid cell (ASSUMED)
SHRUB_EDGE_M = 0.8        # v2.11ab: m, shrubs keep this far inside a green area's edge (ASSUMED)
SHRUB_LINE_M = 4.0        # v2.11ad: m, a shrub every this much along a green area's edge (ASSUMED)
SHRUB_H_M, SHRUB_D_M = 1.2, 1.4   # v2.11ab: m, shrub height and width (ASSUMED)
PARK_EDGE_SMALL_M = 1.5   # v2.11aa: m, a small park's one tree keeps this far inside its outline (ASSUMED)
PARK_MIN_M2 = 30.0        # v2.11aa: was 100 (v2.11 run: 4 of 31 parks); m2: a smaller survey park gets nothing (v2.11: was 300; the v2.10 run found none that big:
                          # the survey parks are many small pieces, now joined first)
PARK_JOIN_M = 1.0         # v2.11: m, survey park pieces closer than this are one park
PARK_TREE_M = 10.0        # m: tree grid (each tree moved up to +-2 m off it)
PARK_EDGE_M = 3.0         # m: trees keep this far inside the park's outline (crowns stay off the road)
PARK_BENCH_M = 20.0       # m: a bench every this much along the outline ...
PARK_BENCH_IN_M = 1.5     # m: ... this far inside it, facing into the park
BENCH_SIZE = (1.8, 0.6, 0.85)   # m: width, depth, height (backrest top) of AcBuild's own bench (no library bench)
PARK_LAMP_M = 25.0        # m: a lamp every this much along the outline, between the benches, 0.8 m inside
PARK_PICNIC_M2 = 1500.0   # m2: one picnic table per this much park (parks of this size and more), 6 m inside
PARK_TREES = (("deciduous", 8.0, 5.0), ("deciduous", 8.0, 5.0), ("evergreen", 10.0, 4.0))   # kind, height, crown:
                          # the survey's own single-tree / evergreen sizes (SURVEY_TREE)


def _park_items(log, gz):
    """v2.10: (trees [(kind, centre, ground, height, crown)], benches [(centre, angle rad)]) for the survey parks:
    not on a road, pavement, quay or his slab pieces, not in a house"""
    try:
        M = read_json(MB_FILE, "MapBase", [])
    except Exception as ex:
        log.append(u"FLAG park furnishing (v2.10): MapBase not read (%s)" % ex)
        return [], []
    hard = [p_["poly"] for p_ in COVER_PIECES if p_.get("solid") or p_["mat"] in ("road", "pavement", "quay_grey",
                                                                                  "bike", "path")]
    S_ = _shp()
    tr_ = S_[3].STRtree(hard) if (S_ and hard) else None

    def on_hard(q):
        if tr_ is None:
            return False
        pt = S_[1].Point(q)
        return any(hard[int(i)].contains(pt) for i in tr_.query(pt))
    trees, benches, n_p = [], [], 0
    n_small = [0, 0]                                      # v2.11aa
    lamps, picnics = [], []
    rings_ = [[tuple(q[:2]) for q in R] for R in (((M or {}).get("polys") or {}).get("parks") or []) if len(R) >= 3]
    n_raw = len(rings_)
    if S_ and rings_:                                     # v2.11: touching survey park pieces as one park
        try:
            pg_ = []
            for R in rings_:
                g_ = S_[1].Polygon(R)
                g_ = g_ if g_.is_valid else g_.buffer(0)
                if not g_.is_empty:
                    pg_.append(g_.buffer(PARK_JOIN_M / 2.0, join_style=2))
            U_ = S_[2].unary_union(pg_).buffer(-PARK_JOIN_M / 2.0, join_style=2)
            rings_ = [[tuple(q) for q in list(g_.exterior.coords)[:-1]] for g_ in getattr(U_, "geoms", [U_])
                      if not g_.is_empty and g_.geom_type == "Polygon"]
        except Exception as ex:
            log.append(u"FLAG park pieces not joined (%s): each piece on its own" % ex)
    log.append(u"park furnishing (v2.11): %d survey park piece(s) joined into %d park(s) (pieces within %.1f m "
               u"taken as one)" % (n_raw, len(rings_), PARK_JOIN_M))
    rings_ = [(R, None) for R in rings_]
    if S_ and GREEN_FURNISH:                              # v2.11ab (Aras 25 Nov 09:20 UTC "need more furnishing and
        try:                                              # assets in greenary we need bushes and such"): his own green
            mg_ = [p_["poly"] for p_ in COVER_PIECES if p_["mat"] == "park" and (p_.get("label") or u"").startswith(
                u"masterplan")]                           # areas too: shrubs, benches, lamps (his trees stay his own
            if mg_:                                       # planting layer: no grid trees there)
                U_ = S_[2].unary_union([g_.buffer(PARK_JOIN_M / 2.0, join_style=2) for g_ in mg_]).buffer(
                    -PARK_JOIN_M / 2.0, join_style=2)
                n_mg_ = 0
                for g_ in getattr(U_, "geoms", [U_]):
                    if g_.is_empty or g_.geom_type != "Polygon" or g_.area < PARK_MIN_M2:
                        continue
                    from shapely.prepared import prep as prep_
                    rings_.append(([tuple(q) for q in list(g_.exterior.coords)[:-1]], prep_(g_)))
                    n_mg_ += 1
                log.append(u"green furnishing (v2.11ab): %d of his green area(s) of %.0f m2 or more furnished like the "
                           u"parks (shrubs, benches, lamps; no grid trees: his planting layer has them)" % (n_mg_, PARK_MIN_M2))
        except Exception as ex:
            log.append(u"FLAG his green areas not furnished (%s)" % ex)
    n_sh = [0, 0]
    for R, own_ in rings_:
        if len(R) < 3 or abs(area(R)) < PARK_MIN_M2 or (SITE_POLY and not _inpoly(R[0], SITE_POLY)):
            continue
        if own_ is not None:
            in_ = lambda q, R=R, own_=own_: own_.contains(S_[1].Point(q))
        else:
            in_ = lambda q, R=R: _inpoly(q, R)
        n_p += 1
        nt0_, nb0_, nl0_ = len(trees), len(benches), len(lamps)   # v2.11aa
        E = list(zip(R, R[1:] + R[:1]))
        dedge = lambda q: min(_seg_d(q, a, b) for a, b in E)
        x0, y0 = min(q[0] for q in R), min(q[1] for q in R)
        x1, y1 = max(q[0] for q in R), max(q[1] for q in R)
        x = x0 + PARK_TREE_M / 2.0
        while x < x1 and own_ is None:
            y = y0 + PARK_TREE_M / 2.0
            while y < y1:
                j1, j2 = _jit(x * 1.7, y * 0.9)
                c = (x + (j1 - 0.5) * 4.0, y + (j2 - 0.5) * 4.0)
                g = gz(c)
                if g is not None and _inpoly(c, R) and dedge(c) >= PARK_EDGE_M and not on_hard(c):
                    kind, H_, D = PARK_TREES[int(j1 * 997) % len(PARK_TREES)]
                    trees.append((kind, c, g, H_, D))
                y += PARK_TREE_M
            x += PARK_TREE_M
        sx_ = x0 + SHRUB_GRID_M / 2.0                    # v2.11ab: shrub groups (2-3 shrubs) on a jittered grid
        while sx_ < x1:                                   # inside, kept off paths, the edge and tree trunks
            sy_ = y0 + SHRUB_GRID_M / 2.0
            while sy_ < y1:
                j1, j2 = _jit(sx_ * 0.77, sy_ * 1.31)
                c0_ = (sx_ + (j1 - 0.5) * SHRUB_GRID_M * 0.6, sy_ + (j2 - 0.5) * SHRUB_GRID_M * 0.6)
                for k_ in range(2 + int(j1 * 2)):
                    a_ = 2.0 * math.pi * (j2 + k_ / 3.0)
                    c = (c0_[0] + 0.9 * k_ * math.cos(a_), c0_[1] + 0.9 * k_ * math.sin(a_))
                    g = gz(c)
                    if g is None or not in_(c) or dedge(c) < SHRUB_EDGE_M or on_hard(c) or any(
                            math.hypot(t_[1][0] - c[0], t_[1][1] - c[1]) < 2.5 for t_ in trees[nt0_:]
                            if t_[0] != "shrub"):
                        continue
                    f_ = 0.8 + 0.4 * _jit(c[0], c[1])[0]
                    trees.append(("shrub", c, g, round(SHRUB_H_M * f_, 2), round(SHRUB_D_M * f_, 2)))
                    n_sh[0] += 1
                sy_ += SHRUB_GRID_M
            sx_ += SHRUB_GRID_M
        for a, b in zip(R, R[1:] + R[:1]):               # v2.11ad (v2.11ac run: 35 shrubs in all): shrubs along
            L_ = math.hypot(b[0] - a[0], b[1] - a[1])     # the edges too, every SHRUB_LINE_M, SHRUB_EDGE_M inside
            if L_ < SHRUB_LINE_M:
                continue
            u_ = ((b[0] - a[0]) / L_, (b[1] - a[1]) / L_)
            t_ = SHRUB_LINE_M / 2.0
            while t_ < L_:
                for s_ in (1.0, -1.0):
                    c = (a[0] + u_[0] * t_ - s_ * u_[1] * SHRUB_EDGE_M, a[1] + u_[1] * t_ + s_ * u_[0] * SHRUB_EDGE_M)
                    if in_(c):
                        g = gz(c)
                        if g is not None and not on_hard(c) and dedge(c) >= SHRUB_EDGE_M - 0.05:
                            f_ = 0.8 + 0.4 * _jit(c[0], c[1])[0]
                            trees.append(("shrub", c, g, round(SHRUB_H_M * f_, 2), round(SHRUB_D_M * f_, 2)))
                            n_sh[0] += 1
                        break
                t_ += SHRUB_LINE_M
        if len(trees) == nt0_ and S_ and own_ is None:   # v2.11aa: a small park gets one tree at its most inner point
            try:
                from shapely.ops import polylabel as pl_
                q_ = pl_(S_[1].Polygon(R).buffer(0), 0.25)
                c = (q_.x, q_.y)
                g = gz(c)
                if g is not None and _inpoly(c, R) and dedge(c) >= PARK_EDGE_SMALL_M and not on_hard(c):
                    kind, H_, D = PARK_TREES[0]
                    trees.append((kind, c, g, H_, D))
                    n_small[0] += 1
            except Exception:
                pass
        if area(R) < 0:
            R = R[::-1]                                   # counter-clockwise: the inside is on the left
        n_pt = int(abs(area(R)) // PARK_PICNIC_M2)
        if n_pt:                                          # picnic tables: the inner grid points farthest from the edge
            G_ = []
            x = x0 + 5.0
            while x < x1:
                y = y0 + 5.0
                while y < y1:
                    c = (x, y)
                    if in_(c) and gz(c) is not None and not on_hard(c):
                        d_ = dedge(c)
                        if d_ >= 6.0:
                            G_.append((d_, c))
                    y += 10.0
                x += 10.0
            G_.sort(key=lambda t_: -t_[0])
            a0_, b0_ = E[0]
            ang0 = math.atan2(b0_[1] - a0_[1], b0_[0] - a0_[0])
            for d_, c in G_:
                if len(picnics) and sum(1 for q_ in picnics if math.hypot(q_[0][0] - c[0], q_[0][1] - c[1]) < 15.0):
                    continue
                picnics.append((c, ang0))
                n_pt -= 1
                if n_pt <= 0:
                    break
            trees[:] = [t_ for t_ in trees if all(math.hypot(t_[1][0] - q_[0][0], t_[1][1] - q_[0][1]) >= 3.0
                                                  for q_ in picnics)]
        run_l = PARK_LAMP_M / 2.0 + PARK_BENCH_M / 4.0
        for a, b in zip(R, R[1:] + R[:1]):                # lamps along the outline
            L_ = math.hypot(b[0] - a[0], b[1] - a[1])
            if L_ < 1e-6:
                continue
            u = ((b[0] - a[0]) / L_, (b[1] - a[1]) / L_)
            t = run_l
            while t <= L_:
                c = (a[0] + u[0] * t - u[1] * 0.8, a[1] + u[1] * t + u[0] * 0.8)
                if gz(c) is not None and in_(c) and not on_hard(c):
                    lamps.append((c, math.atan2(u[0], -u[1])))
                t += PARK_LAMP_M
            run_l = t - L_
        run = PARK_BENCH_M / 2.0
        for a, b in zip(R, R[1:] + R[:1]):
            L_ = math.hypot(b[0] - a[0], b[1] - a[1])
            if L_ < 1e-6:
                continue
            u = ((b[0] - a[0]) / L_, (b[1] - a[1]) / L_)
            nin = (-u[1], u[0])
            t = run
            while t <= L_:
                if t >= BENCH_SIZE[0] and L_ - t >= BENCH_SIZE[0]:
                    c = (a[0] + u[0] * t + nin[0] * PARK_BENCH_IN_M, a[1] + u[1] * t + nin[1] * PARK_BENCH_IN_M)
                    if gz(c) is not None and in_(c) and not on_hard(c):
                        benches.append((c, math.atan2(nin[0], -nin[1])))   # its back (+y) to the outline
                t += PARK_BENCH_M
            run = t - L_
        if len(benches) == nb0_:                          # v2.11aa: at least one bench, mid the longest side
            a, b = max(zip(R, R[1:] + R[:1]), key=lambda e: math.hypot(e[1][0] - e[0][0], e[1][1] - e[0][1]))
            L_ = math.hypot(b[0] - a[0], b[1] - a[1])
            if L_ >= BENCH_SIZE[0] + 1.0:
                u = ((b[0] - a[0]) / L_, (b[1] - a[1]) / L_)
                nin = (-u[1], u[0])
                c = (a[0] + u[0] * L_ / 2.0 + nin[0] * PARK_BENCH_IN_M, a[1] + u[1] * L_ / 2.0 + nin[1] * PARK_BENCH_IN_M)
                if gz(c) is not None and in_(c) and not on_hard(c):
                    benches.append((c, math.atan2(nin[0], -nin[1])))
                    n_small[1] += 1
        # v2.16ah (v2.16ag: 2 of 46 benches placed; the shrub line of v2.11ad stands 0.8 m inside every edge, a shrub
        # every 4 m, and the shrub groups fill the inside, so a bench 1.5 m inside the edge, which needs 1.5 m to the
        # next shrub, found no room and was left out as a collision): no shrub is planted where a bench, its litter
        # bin or a lamp of this park stands; the furniture stands in a gap of the planting
        clr_ = [(c_, 0.3 + TREE_GAP_M / 2.0) for c_, _a in lamps[nl0_:]]
        for c_, a_ in benches[nb0_:]:
            clr_.append((c_, 1.0 + TREE_GAP_M / 2.0))
            clr_.append(((c_[0] + math.cos(a_) * (BENCH_SIZE[0] / 2.0 + 0.7),
                          c_[1] + math.sin(a_) * (BENCH_SIZE[0] / 2.0 + 0.7)), 0.3 + TREE_GAP_M / 2.0))
        if clr_:
            nt1_ = len(trees)
            trees[nt0_:] = [t_ for t_ in trees[nt0_:] if t_[0] != "shrub" or all(
                math.hypot(t_[1][0] - c_[0], t_[1][1] - c_[1]) >= r_ + 0.01 for c_, r_ in clr_)]
            n_sh[0] -= nt1_ - len(trees)
            n_sh[1] += nt1_ - len(trees)
    log.append(u"green furnishing (v2.11ab): %d shrubs (%.1f m high, %.1f m wide +-20 %%, groups of 2-3 every %.0f m, "
               u"%.1f m inside the edge; sizes and spacing ASSUMED); v2.16ah: %d shrub place(s) not planted, a bench, "
               u"a litter bin or a lamp stands there" % (n_sh[0], SHRUB_H_M, SHRUB_D_M, SHRUB_GRID_M, SHRUB_EDGE_M,
                                                        n_sh[1]))
    log.append(u"park furnishing (v2.11aa): small parks: %d got one tree at their most inner point (%.1f m or more from "
               u"the edge), %d got one bench mid their longest side" % (n_small[0], PARK_EDGE_SMALL_M, n_small[1]))
    log.append(u"park furnishing (v2.10): %d survey park(s) of %.0f m2 or more: %d tree(s) on a %.0f m grid (%.0f m inside "
               u"the outline), %d bench place(s) every %.0f m and %d lamp place(s) every %.0f m along the outline, %d picnic "
               u"table place(s) (one per %.0f m2); species, sizes and spacing ASSUMED" % (
                   n_p, PARK_MIN_M2, len(trees), PARK_TREE_M, PARK_EDGE_M, len(benches), PARK_BENCH_M, len(lamps),
                   PARK_LAMP_M, len(picnics), PARK_PICNIC_M2))
    return trees, benches, lamps, picnics


def build_objects(ac, miss, log, xy, z0, tin, ox, oy, survey):
    """v1.45: every tree (his planting, the survey trees, every survey olive symbol), the survey street furniture and
    the people and cars of his assets layer as GDL objects, on the surveyed ground, inside site_alan"""
    made = []
    if N_NOTREE[0]:                                      # v1.68
        log.append(u"FLAG %d tree(s) left out: no GDL object of their kind could be made (no slab trees, Aras 18 Nov)%s"
                   % (N_NOTREE[0], (u"; first reason: " + GDL_ERR[0]) if GDL_ERR[0] else u""))
    if not LIBN or "CreateObjects" in miss:
        return made
    gz_s = lambda p: tin.z(p[0] - ox, p[1] - oy)        # the surveyed ground
    gz_r = SEAT_GZ[0] or gz_s                           # v2.16am: the built bare ground: the river bed inside his river
    gz0 = lambda p: reed_dig_z(p, gz_r(p))              # outline (_seat_ground), dug round the reed beds (reed_dig_z)
    n_on = set()

    def on_slab(p, g):
        """v2.16ab (Desktop check of v2.16aa, 27 Nov 2026: 45 of 300 sampled proposal trees stood 0.3 to 4 m under the
        surface, 2 lamps 0.3 and 0.7 m over it): the height an object at p stands on: the top of his slab (terrace,
        seating tier, water stairs, paving slab) it stands in, where that slab is the surface: always where the
        ground is cut away under the slab, else where its top is above the surveyed ground g there"""
        if g is None:
            return g
        s_ = gz_s(p)                                      # v2.16am: slabs and covers are set on the survey, the bare
        s_ = g if s_ is None else s_                      # ground (g) is dug (Desktop check of v2.16al, 28 Nov 2026)
        best = None
        for x0, y0, x1, y1, R_, top_, cut_ in SITE_TOP:
            if not (x0 <= p[0] <= x1 and y0 <= p[1] <= y1) or not _inpoly(p, R_):
                continue
            if (cut_ and COVER_ON[0]) or top_ > s_:
                best = top_ if best is None else max(best, top_)
        if best is None:
            up_ = _cover_up(p)                            # v2.16aj: on a ground cover: its top (survey + COVER_UP)
            return g if up_ is None else s_ + up_         # v2.16am: on bare ground: the built (dug) ground
        if abs(best - s_) < 0.005:
            return s_
        n_on.add((round(p[0], 2), round(p[1], 2)))
        return best
    gz = lambda p: on_slab(p, gz0(p))
    ins = (lambda p: _inpoly(p, SITE_POLY)) if SITE_POLY else (lambda p: True)
    sym = survey.get("_sym") or {}
    trees = [(t_[0], t_[1], t_[2] if t_[0] == "reed" else on_slab(t_[1], t_[2] if gz0(t_[1]) is None else gz0(t_[1])),
              t_[3], t_[4]) for t_ in TREE_OBJ]           # v2.16am: on the built ground, not the survey
    for x, y, a in (sym.get("SEMBOL_ZEYTINLIK") or []):  # every survey olive symbol: one olive tree
        if ins((x, y)) and gz((x, y)) is not None:
            if MPW["tree"] is not None and mp_in_work((x, y)) and not mp_tree_at((x, y)):   # v2.13
                MPW["n"][3] += 1
                continue
            trees.append(("olive", (x, y), gz((x, y)), OLIVE_H, OLIVE_D))
    p_trees, p_benches, p_lamps, p_picnics = _park_items(log, gz) if PARK_FURNISH else ([], [], [], [])   # v2.10
    trees += p_trees
    objs, n_k = [], {}
    SP_, n_clash = _Spread(), [0]                         # v1.76: no object on a house or on another object
    try:                                                  # v1.89: the canopy outlines (no tree crown into a canopy)
        CAN_ = [H for H, _f in canopy_groups([])]
    except Exception:
        CAN_ = []
    n_can, n_bclash = [0], [0]

    def _under_can(c, r):
        for H in CAN_:
            if _inpoly(c, H) or min(_seg_d(c, a, b) for a, b in zip(H, H[1:] + H[:1])) < r:
                return True
        return False
    for kind, c, g, H_, D in trees:
        if kind not in LIBN:
            continue
        if kind == "reed":                                # v2.11ab: reed clumps stand close in the water
            j1, j2 = _jit(c[0], c[1])
            objs.append(dict(libraryPartName=LIBN[kind], coordinates=dict(xy(c), z=round(g - z0, 3)),
                             dimensions=dict(x=round(D, 2), y=round(D, 2), z=round(H_, 2)), angle=round(2 * math.pi * j2, 4)))
            n_k[kind] = n_k.get(kind, 0) + 1
            continue
        if CAN_ and _under_can(c, D * 0.575):            # v1.89: crown radius incl. the +15 % size jitter
            n_can[0] += 1
            continue
        if _bld_clash(c, max(0.5, D * 0.575)):              # v2.10: the whole crown clear of every building
            n_bclash[0] += 1
            continue
        if not SP_.free(c, TREE_GAP_M / 2.0):
            n_clash[0] += 1
            continue
        j1, j2 = _jit(c[0], c[1])
        f = 0.85 + 0.3 * j1                               # +-15 % size, a turn of its own
        objs.append(dict(libraryPartName=LIBN[kind], coordinates=dict(xy(c), z=round(g - z0, 3)),
                         dimensions=dict(x=round(D * f, 2), y=round(D * f, 2), z=round(H_ * f, 2)),
                         angle=round(2 * math.pi * j2, 4)))
        n_k[kind] = n_k.get(kind, 0) + 1
    if objs:
        made += [g for g in ac.create("CreateObjects", "objectsData", objs, u"tree objects (GDL, simplified real)") if g]
    log.append(u"collisions (v1.89): %d tree(s) left out: the crown would reach under or into a canopy" % n_can[0])
    log.append(u"collisions (v2.10): %d tree(s) left out: the crown would reach into a house or a node building (%d node "
               u"building footprint(s) checked)" % (n_bclash[0], len(NB_RINGS)))
    log.append(u"trees as GDL objects: %s (olive %.0f m / %.0f m crown ASSUMED, others as before; one olive per survey "
               u"symbol: the symbols mark groves)" % (u", ".join(u"%s %d" % kv for kv in sorted(n_k.items())), OLIVE_H, OLIVE_D))
    fo, n_f, fo_kind = [], {}, []
    n_lm = [0, 0, 0, 0]                                 # v1.89: points, lamps, out of site_alan, clash
    fl, fl_own = [], []                                   # v2.16af: library lamps for the Lamp tool + their fallback
    use_cl = bool(LAMP_OWN[0]) and ac.has("CreateLamps")  # (Tapir CreateLamps; CreateObjects refuses every lamp part)
    for lay, (kind, w, d, h, lab) in FURN.items():
        if kind not in LIBN:
            continue
        P_ = list(sym.get(lay) or [])
        if kind == "lamp":                                 # v1.88: one lamp per survey lamp, facing the road
            n_lm[0] += len(P_)
            P_ = _merge_pts(P_, LAMP_MERGE_M)
            n_lm[1] += len(P_)
        for x, y, a in P_:
            if not ins((x, y)) or gz((x, y)) is None:
                if kind == "lamp":
                    n_lm[2] += 1
                continue
            if MPW["tree"] is not None and mp_in_work((x, y)):   # v2.13: his masterplan furnishes the working area
                MPW["n"][4] += 1
                continue
            r_ = LAMP_POLE_R if kind == "lamp" else max(w, d) / 2.0   # v1.89: a lamp needs only its pole's room
            if _in_bld((x, y), 0.0 if kind == "lamp" else r_) or not SP_.free((x, y), r_):   # v1.76
                n_clash[0] += 1
                if kind == "lamp":
                    n_lm[3] += 1
                continue
            ra_ = _road_angle(x, y) if kind == "lamp" else None
            o_ = dict(libraryPartName=LIBN[kind], coordinates=dict(xy((x, y)), z=round(gz((x, y)) - z0, 3)),
                      dimensions=dict(x=w, y=d, z=h), angle=round(ra_ if ra_ is not None else a, 4))
            if kind == "lamp" and use_cl:                  # v2.16af: its height (z) sets the pole height
                fl.append(o_)
                fl_own.append(dict(o_, libraryPartName=LAMP_OWN[0]))
                n_f[lab] = n_f.get(lab, 0) + 1
                continue
            if kind == "lamp" and LAMP_OWN[0]:
                o_.pop("dimensions")                       # v1.88: the library lamp keeps its own size
            fo.append(o_)
            fo_kind.append((kind, w, d, h))
            n_f[lab] = n_f.get(lab, 0) + 1
    pf_ = []                                              # v2.10: park furniture (library part, own size)
    for i_, (c, ang) in enumerate(p_benches):
        u_ = (math.cos(ang), math.sin(ang))                # the bench's own x axis (along the outline)
        pf_.append(("bench", c, ang))
        if i_ % 2 == 0:                                   # a litter bin beside every other bench
            pf_.append(("bin", (c[0] + u_[0] * (BENCH_SIZE[0] / 2.0 + 0.7), c[1] + u_[1] * (BENCH_SIZE[0] / 2.0 + 0.7)), ang))
    pf_ += [("lamp", c, ang) for c, ang in p_lamps] + [("picnic", c, ang) for c, ang in p_picnics]
    n_pf, pf_obj, pf_own, n_pfx = {}, [], [], {}
    for kind, c, ang in pf_:
        lib_ = LIBF.get(kind) or (LIBN.get("lamp") if kind == "lamp" else None)
        own_ = LIBN.get("bench") if kind == "bench" else (LAMP_OWN[0] or LIBN.get("lamp")) if kind == "lamp" else None
        if not (lib_ or own_):
            continue
        r_ = 0.3 if kind in ("lamp", "bin") else 1.0
        if _in_bld(c, r_):                                # v2.16ah: counted per kind and reason
            n_clash[0] += 1
            n_pfx.setdefault(kind, [0, 0, 0])[0] += 1
            continue
        hs_ = (BENCH_SIZE[0] / 2.0, BENCH_SIZE[1] / 2.0) if kind == "bench" else (1.4, 1.05) if kind == "picnic" else (0.15, 0.15)
        zc_, fall_ = _stand(gz, c, ang, hs_[0], hs_[1])   # v2.16aj: the lowest surface under it (picnic size: SYM_BOX)
        if zc_ is None:
            continue
        if not SP_.free(c, r_):
            n_clash[0] += 1
            n_pfx.setdefault(kind, [0, 0, 0])[1] += 1
            continue
        if fall_ > SYM_FALL_M:                            # v2.16ak: kept (Aras 27 Nov 2026), counted for the log
            n_pfx.setdefault(kind, [0, 0, 0])[2] += 1
        f_off = PART_OFF.get(lib_, (0.0, 0.0))           # v2.16am: a library part goes in by its origin: its middle
        oc_ = (c[0] - (f_off[0] * math.cos(ang) - f_off[1] * math.sin(ang)),   # on c (Outdoor Bench: 0.90, -0.325)
               c[1] - (f_off[0] * math.sin(ang) + f_off[1] * math.cos(ang)))
        o_ = dict(coordinates=dict(xy(oc_), z=round(zc_ - z0, 3)), angle=round(ang, 4))
        o0_ = dict(coordinates=dict(xy(c), z=round(zc_ - z0, 3)), angle=round(ang, 4))   # own GDL parts: origin = middle
        own_d = dict(x=BENCH_SIZE[0], y=BENCH_SIZE[1], z=BENCH_SIZE[2]) if kind == "bench" else \
            dict(x=FURN_LAMP[0], y=FURN_LAMP[1], z=FURN_LAMP[2])
        if kind == "lamp" and use_cl and lib_:             # v2.16af: park lamps through the Lamp tool too
            fl.append(dict(o_, libraryPartName=lib_, dimensions=own_d))
            fl_own.append(dict(o0_, libraryPartName=LAMP_OWN[0], dimensions=own_d))
            n_pf[kind] = n_pf.get(kind, 0) + 1
            continue
        pf_obj.append(dict(o_, libraryPartName=lib_) if lib_ else dict(o0_, libraryPartName=own_, dimensions=own_d))
        pf_own.append(dict(o0_, libraryPartName=own_, dimensions=own_d) if (lib_ and own_) else None)
        n_pf[kind] = n_pf.get(kind, 0) + 1
    if pf_:
        log.append(u"%spark furniture (v2.16ah): %d place(s) planned (%s); left out: %s" % (
            u"FLAG " if sum(v_[1] for v_ in n_pfx.values()) > len(pf_) // 4 else u"", len(pf_),
            u", ".join(u"%s %d" % (k_, sum(1 for t_ in pf_ if t_[0] == k_)) for k_ in sorted(set(t_[0] for t_ in pf_))),
            u"; ".join(u"%s %d at a house, %d on another object; %d kept with the uphill side over %.2f m in the ground" % (
                k_, v_[0], v_[1], v_[2], SYM_FALL_M)
                       for k_, v_ in sorted(n_pfx.items())) or u"none"))
    if pf_obj:
        g_ = ac.create("CreateObjects", "objectsData", pf_obj, u"street furniture: park furniture (v2.10)")
        made += [g for g in g_ if g]
        drop_ = set(getattr(ac, "last_drop", None) or ())   # v2.16ai: built in the other file is not "refused"
        bad_ = [o_ for i_, (o_, g) in enumerate(zip(pf_own, g_)) if not g and o_ and i_ not in drop_]
        if bad_:                                          # a refused library part: AcBuild's own bench / lamp
            made += [g for g in ac.create("CreateObjects", "objectsData", bad_,
                                          u"street furniture: park furniture, own parts (v2.10)") if g]
        log.append(u"park furniture (v2.10): %s placed (%d refused library part(s) made as AcBuild's own; the library "
                   u"parts' own size; facing ASSUMED)" % (u", ".join(u"%s %d" % kv for kv in sorted(n_pf.items())), len(bad_)))
    if MPW["tree"] is not None:                           # v2.13
        log.append(u"masterplan rule (v2.13): in the working area %d survey tree(s) and %d olive symbol(s) left out (no "
                   u"tree of his there), %d survey street furniture symbol(s) left out (his drawing furnishes it)" % tuple(
                       MPW["n"][2:5]))
    if fl:                                                # v2.16af
        g_ = ac.create("CreateLamps", "lampsData", fl, u"street furniture: street lamps (library lamp, Lamp tool)")
        made += [g for g in g_ if g]
        bad_ = [o_ for o_, g in zip(fl_own, g_) if not g]
        if bad_:
            made += [g for g in ac.create("CreateObjects", "objectsData", bad_,
                                          u"street furniture: street lamps, own part (v2.16af)") if g]
        log.append(u"street lamps (v2.16af): %d of %d made with Archicad's Lamp tool as %s, pole %.1f m (ASSUMED); %d "
                   u"refused or left to the other file, sent as AcBuild's own lamp" % (
                       len(fl) - len(bad_), len(fl), LIBN.get("lamp"), FURN_LAMP[2], len(bad_)))
    if fo:
        g_ = ac.create("CreateObjects", "objectsData", fo, u"street furniture (GDL, survey symbols)")
        made += [g for g in g_ if g]
        bad_ = [(o_, k_) for o_, k_, g in zip(fo, fo_kind, g_) if not g and k_[0] == "lamp" and LAMP_OWN[0]]
        if bad_:                                           # v1.89: the library lamp again, now with the lamp size
            g2_ = ac.create("CreateObjects", "objectsData", [dict(o_, dimensions=dict(x=k_[1], y=k_[2], z=k_[3]))
                                                              for o_, k_ in bad_], u"street lamps (library part, sized)")
            made += [g for g in g2_ if g]
            bad_ = [(o_, k_) for (o_, k_), g in zip(bad_, g2_) if not g]
            log.append(u"street lamps (v1.89): %d library lamp(s) refused without a size, %d made with the size %.1f x %.1f "
                       u"x %.1f m (ASSUMED)" % (len(g2_), len(g2_) - len(bad_), FURN_LAMP[0], FURN_LAMP[1], FURN_LAMP[2]))
        if bad_:                                           # v1.88: AcBuild's own lamp where the library one is refused
            made += [g for g in ac.create("CreateObjects", "objectsData",
                                          [dict(o_, libraryPartName=LAMP_OWN[0], dimensions=dict(x=k_[1], y=k_[2], z=k_[3]))
                                           for o_, k_ in bad_], u"street furniture (GDL, survey symbols)") if g]
            log.append(u"FLAG street lamps (v1.89): %d refused as %s even with a size, made as AcBuild's own lamp" % (
                len(bad_), LIBN.get("lamp")))
    if n_lm[0]:
        log.append(u"street lamps (v1.88): %d survey lamp points merged to %d lamps (points within %.1f m are one lamp), "
                   u"each turned toward the nearest road (the library lamp's arm direction ASSUMED along its x axis)" % (
                       n_lm[0], n_lm[1], LAMP_MERGE_M))
        log.append(u"street lamps (v1.89): of %d lamps, %d outside site_alan or off the survey ground, %d left out inside a "
                   u"house or within %.2f m of another object" % (n_lm[1], n_lm[2], n_lm[3], LAMP_POLE_R))
    log.append(u"street furniture from the survey symbols: %s; sizes ASSUMED" % (
        u", ".join(u"%s %d" % kv for kv in sorted(n_f.items())) or u"none"))
    # pools: water skins in the survey pool outlines
    # ---- people + cars: his assets layer, shapes grouped by touch, sorted by size
    try:
        AS = (_mp_json().get("layers") or {}).get("assets") or []   # v2.16: read once per run
    except Exception:
        AS = []
    pcs = []
    for pc in AS:
        R = pc[4] if len(pc) > 4 else None
        if not R or len(R) < 2:
            continue
        xs, ys = [q[0] for q in R], [q[1] for q in R]
        bx = (min(xs), min(ys), max(xs), max(ys))
        if bx[2] - bx[0] > 6.0 or bx[3] - bx[1] > 6.0 or not ins(((bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2)):
            continue
        pcs.append((bx, R))
    cell, par = {}, list(range(len(pcs)))

    def fd(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    for i, (bx, R) in enumerate(pcs):
        for a in range(int(bx[0] // 2), int(bx[2] // 2) + 1):
            for b in range(int(bx[1] // 2), int(bx[3] // 2) + 1):
                for j in cell.get((a, b), []):
                    bj = pcs[j][0]
                    if bx[0] <= bj[2] + 0.05 and bj[0] <= bx[2] + 0.05 and bx[1] <= bj[3] + 0.05 and bj[1] <= bx[3] + 0.05:
                        par[fd(i)] = fd(j)
                cell.setdefault((a, b), []).append(i)
    G = {}
    for i in range(len(pcs)):
        G.setdefault(fd(i), []).append(i)
    po, n_p, n_c = [], 0, 0
    for gi in G.values():
        P = [q for k in gi for q in pcs[k][1]]
        cx, cy = sum(q[0] for q in P) / len(P), sum(q[1] for q in P) / len(P)
        sxx = sum((q[0] - cx) ** 2 for q in P); syy = sum((q[1] - cy) ** 2 for q in P)
        sxy = sum((q[0] - cx) * (q[1] - cy) for q in P)
        ang = 0.5 * math.atan2(2 * sxy, sxx - syy)
        u_, v_ = (math.cos(ang), math.sin(ang)), (-math.sin(ang), math.cos(ang))
        ts = [(q[0] - cx) * u_[0] + (q[1] - cy) * u_[1] for q in P]
        ws = [(q[0] - cx) * v_[0] + (q[1] - cy) * v_[1] for q in P]
        L_, W_ = max(ts) - min(ts), max(ws) - min(ws)
        g = gz((cx, cy))
        if g is None:
            continue
        if _in_bld((cx, cy), max(L_, W_, 0.5) / 2.0) or not SP_.free((cx, cy), max(L_, W_, 0.5) / 2.0):   # v1.76
            n_clash[0] += 1
            continue
        if 3.6 <= L_ <= 5.6 and 1.5 <= W_ <= 2.4 and "car" in LIBN:
            po.append(dict(libraryPartName=LIBN["car"], coordinates=dict(xy((cx, cy)), z=round(g - z0, 3)),
                           dimensions=dict(x=round(L_, 2), y=round(W_, 2), z=CAR_H), angle=round(ang, 4)))
            n_c += 1
        elif 0.25 <= L_ <= 0.9 and W_ <= 0.9 and "person" in LIBN:
            po.append(dict(libraryPartName=LIBN["person"], coordinates=dict(xy((cx, cy)), z=round(g - z0, 3)),
                           dimensions=dict(x=0.5, y=0.3, z=PERSON_H), angle=round(ang, 4)))
            n_p += 1
    if po:
        made += [g for g in ac.create("CreateObjects", "objectsData", po, u"people + cars (his assets layer)") if g]
    try:                                                  # v2.16af: his symbol layers as real-size library objects
        fur_, ppl_ = sym_objects(xy, z0, gz, ins, SP_.free, log)
        g_f = ac.create("CreateObjects", "objectsData", fur_, u"street furniture: his symbol layers (v2.16af)") if fur_ else []
        g_p = ac.create("CreateObjects", "objectsData", ppl_, u"symbol people (sections + elevations only, v2.16af)") \
            if ppl_ else []
        made += [g for g in g_f + g_p if g]
        if fur_ or ppl_:
            log.append(u"symbol layers (v2.16af): %d of %d object(s) and %d of %d people made in this file (the rest "
                       u"belongs to the other file or was refused)" % (
                           sum(1 for g in g_f if g), len(fur_), sum(1 for g in g_p if g), len(ppl_)))
    except Exception as ex:
        if _ac_gone(ex):
            raise
        log.append(u"FLAG symbol layers (v2.16af): objects not placed (%s)" % ex)
    log.append(u"objects on his slabs (v2.16ab): %d tree / furniture / person / car place(s) inside one of his slabs "
               u"(terraces, seating tiers, water stairs, paving slabs) stand on its top, not on the surveyed ground "
               u"under or over it" % len(n_on))
    log.append(u"collisions (v1.76): %d tree / furniture / person / car object(s) left out: on a house or on another "
               u"object" % n_clash[0])
    log.append(u"people + cars from his assets layer: %d shape groups in site_alan, %d people (0.25-0.9 m), %d cars "
               u"(3.6-5.6 x 1.5-2.4 m): positions his, the person / car reading by size only (DERIVED); heights ASSUMED "
               u"person %.2f m, car %.2f m; on the surveyed ground" % (len(G), n_p, n_c, PERSON_H, CAR_H))
    return made


def build_banks(ac, miss, log, xy, z0, tin, ox, oy, survey):
    """v1.45: bank zones: grass Mesh skins on the surveyed ground between each top-of-slope line (SEV_UST) and the
    toe-of-slope points (SEV_ALT) facing it, cutting the ground; none inside the river outline (the bed is there)"""
    made = []
    if "CreateMeshes" in miss or COVER_ON[0]:             # v1.88: the bank zones are ground covers
        return made
    gz = lambda p: tin.z(p[0] - ox, p[1] - oy)
    ins = (lambda p: _inpoly(p, SITE_POLY)) if SITE_POLY else (lambda p: True)
    RP = [_pip_fast(H) for _g, H in RIVER_MESH]
    toe = {}
    for pl in survey.get("SEV_ALT") or []:
        for q in pl:
            toe.setdefault((int(q[0] // 10), int(q[1] // 10)), []).append((q[0], q[1]))

    def near_toe(p):
        i, j = int(p[0] // 10), int(p[1] // 10)
        c_ = [q for a in range(i - 2, i + 3) for b in range(j - 2, j + 3) for q in toe.get((a, b), [])]
        if not c_:
            return None
        q = min(c_, key=lambda q: (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2)
        return q if math.hypot(q[0] - p[0], q[1] - p[1]) <= BANK_PAIR_M else None
    skins = []
    for pl in survey.get("SEV_UST") or []:
        S = []
        for a, b in zip(pl, pl[1:]):
            L_ = math.hypot(b[0] - a[0], b[1] - a[1])
            for k in range(max(1, int(L_ // 2.0))):
                S.append((a[0] + (b[0] - a[0]) * k / max(1, int(L_ // 2.0)), a[1] + (b[1] - a[1]) * k / max(1, int(L_ // 2.0))))
        run = []
        for p in S + [None]:
            t = near_toe(p) if p is not None and ins(p) else None
            if t is not None and math.hypot(t[0] - p[0], t[1] - p[1]) > 0.5:
                run.append((p, t))
                continue
            if len(run) >= 2:
                P = [r[0] for r in run] + [r[1] for r in reversed(run)]
                P = clean(P)
                c = (sum(q[0] for q in P) / len(P), sum(q[1] for q in P) / len(P))
                if len(P) >= 3 and abs(area(P)) > 1.0 and not any(f_(c) for f_ in RP):
                    zs = [gz(q) for q in P]
                    if all(z is not None for z in zs):
                        lo = min(zs) - 0.3
                        skins.append(dict(level=round(lo - z0, 3), skirtType="SolidBodyWithSkirt", skirtLevel=0.02,
                                          ridges="AllSmooth", polygonCoordinates=[dict(xy(q), z=round(z - lo, 3))
                                                                                  for q, z in zip(P, zs)], _mat="park"))
            run = []
    if skins:
        g_ = ac.create("CreateMeshes", "meshesData", skins, u"bank zones (grass skins, survey SEV_UST / SEV_ALT)")
        made += [g for g in g_ if g]
        EXTRA_OPS.extend((g, "Subtraction", [dict(x=q["x"], y=q["y"]) for q in d["polygonCoordinates"]])
                         for g, d in zip(g_, skins) if g)
    log.append(u"bank zones: %d grass skins between the survey top- and toe-of-slope lines (paired within %.0f m), "
               u"0.30 m deep, cutting the ground; surface grass ASSUMED" % (len(skins), BANK_PAIR_M))
    return made


def _straighten(P, closed):
    """v1.70: drop points within STRAIGHT_TOL_M of the line between their neighbours (straight runs -> one edge)"""
    P = list(P)
    ch = True
    while ch and len(P) > (3 if closed else 2):
        ch = False
        rng = range(len(P)) if closed else range(1, len(P) - 1)
        for i in rng:
            a, q, b = P[i - 1], P[i], P[(i + 1) % len(P)]
            if _seg_d(q, a, b) < STRAIGHT_TOL_M:
                del P[i]
                ch = True
                break
    return P


def _merge_runs(ch):
    """v1.71: consecutive wall test pieces (p0, p1, lo, hi) or None -> one piece per run (top within LINE_RISE_M)"""
    out, cur = [], None
    for c in ch + [None]:
        if c is not None and cur is not None and abs(c[3] - cur[3]) <= LINE_RISE_M and abs(c[3] - cur[4]) <= LINE_RISE_M:
            cur = [cur[0], c[1], min(cur[2], c[2]), max(cur[3], c[3]), cur[4]]
            continue
        if cur is not None:
            out.append(tuple(cur[:4]))
        cur = None if c is None else [c[0], c[1], c[2], c[3], c[3]]
    return out


# ================================================================ v1.88 ground covers (Aras 20 Nov 09:55-10:03 "fix roads
# and streets ... retry with a different approach"; "if you are drawing this park over landscape, just draw the landscape
# underneath it. currently you are drawing both in the same space"; "same two object shouldn't be constructed in the same
# area"; "not just in section or just in plan"; "you are mixing a lot of areas for what they are in the masterplan"):
# every surface area (his masterplan surface layers in his drawing order, the survey roads and parks, the bank zones)
# becomes ONE set of non-overlapping pieces: where two areas overlap only the one he drew on top is built. Each piece is a
# Mesh body whose top is the surveyed ground and whose flat bottom lies COVER_T under its lowest point; the ground mesh is
# lowered under every piece to just below that bottom (heights on the piece outline and a point COVER_OUT_M outside it
# pin the edge), so the ground lies UNDER the road / park / paving and never in the same space. No solid element
# operation. Needs the Python package shapely (2.x); without it v1.87's roads / parks / slabs are built and a FLAG says so.
COVER = True
COVER_LAYERS = {"kesin_yesil": "park", "belki_yesil": "park", "begum_yesil": "park", "Layer_49": "path", "master": "park",
                "bisiklet": "bike",
                "normal": "pavement", "path": "pavement", "yeni": "pavement", "yol_kenar": "pavement",
                "circulation": "pavement", "bina_cerceve": "pavement", "teras": "timber", "araba_yolu": "road", "iskele_kenari": "quay_grey", "doldrurma": "park",
                "Doldurma_renk": "park", "Layer_50": "park"}   # v2.08: Aras 24 Nov, all green
# his surface layer -> material: by the layer's name (yesil = green, yol = road, path / circulation = paving, iskele kenari
# = his quay paving, doldurma = fill); ASSUMED where the name does not say it (master, Layer_49 = green, yeni = paving)
COVER_SOLID = ("begum_su_merdiven", "sym_deck", "sym_bed", "sym_court", "sym_amphi")   # his slabs on the ground: the ground goes under their bottom
COVER_T = {"road": 0.30, "pavement": 0.25, "quay_grey": 0.25, "park": 0.30, "ground": 0.20, "bike": 0.25,
           "path": 0.20}   # m build-up: ASSUMED
STRIP_M = 1.5              # v2.11ab: m, his green pieces thinner than this on average give way to the streets
COVER_CLOSE_M = 0.0        # v2.11ab: m, gaps up to twice this between his green pieces filled as green; OFF: the
                           # gaps Aras saw (25 Nov 09:10 UTC) were pieces built in the other file of the split
COVER_BOX_M = 200.0        # m: pieces start as the areas cut by this grid ... (v1.97: was 100 m; hilly pieces still end at the 100 m grid or finer)
COVER_RELIEF_M = 1.0       # m: ... and a piece whose ground rises more than this is quartered (body at most T + 1 m deep)
COVER_MIN_M = 6.25         # m: smallest quarter (steeper ground keeps a deeper body there)
COVER_TOL_M = 0.02         # v1.93: m, a cover mesh keeps a height point only where the ground leaves a straight line /
#                            one plane by more than this (3D speed, no visible change)
COVER_EDGE_M = 2.0         # m: height points along a piece's outline (its own mesh and the ground under it)
COVER_IN_M = 2.0           # m: height points inside a piece (its own mesh); v2.12: was 4.0 (2,309 of 5,310 pieces had none,
#                            narrow strips: their tops folded between the edge points, Desktop v2.11ag check)
COVER_OUT_M = 0.05         # m: the ground point just outside an outline, at the surveyed height
COVER_RIM_M = 0.03         # v2.12: m, on a free edge the ground keeps the surveyed height ON the outline and drops to
#                            the piece's bottom this far inside it (hidden under the piece); 0 = as before (a groove)
COVER_UP = {"road": 0.05, "pavement": 0.05, "quay_grey": 0.05, "bike": 0.05, "path": 0.05, "timber": 0.05}   # v2.11af (Aras 25 Nov
# 12:30 UTC "they should finish smoothly and there should be 5cm difference in height"): m, a hard surface's top stands
# this much over the surveyed ground beside it: a clean 5 cm edge; green areas stay flush
COVER_GAP_M = 0.02         # m: the ground stays this much under a piece's bottom
COVER_UNDER_M = 0.12       # v2.16ab: m, under a piece the ground follows the surveyed ground this far below it (never
#                            under the piece's bottom less COVER_GAP_M). It was one flat platform at the bottom, 0.3 to
#                            1.3 m down, and Archicad's own triangles between the ground points ran from that platform
#                            straight to the ground beside the piece: a ditch along the edges between the height
#                            stations (Desktop edge check of v2.15, 27 Nov 2026: 7,289 edge points with the ground 0.3
#                            to 0.9 m low right beside the cover and back up 0.5 to 1 m out). A step of 0.12 m cannot
#                            make a ditch deeper than about 6 cm. ASSUMED depth
COVER_MIN_M2 = 2.0         # m2: a smaller leftover is not built (the ground shows there, not lowered)
COVER_THIN_M = 0.5         # m: a leftover thinner than this on average (2 x area / perimeter) is not built either
COVER_PIECES = []          # dicts: mat, label, poly (shapely, survey m), low (m), plat (m), solid (bool)
COVER_IDX = [None, None]   # STRtree of the pieces grown by COVER_GAP_M, STRtree of the outline lines
COVER_RIM = [None, []]     # v2.12: STRtree of the free outline runs (no other piece beyond), the runs
COVER_TILE_PTS = {}        # (tile i, j) -> [(x, y, z)] ground heights on and just outside the outlines
COVER_ON = [False]
COVER_STAT = {}


def _bed_polys_g(g):
    """v2.13ab: the polygons (area >= 0.05 m2) of a shapely geometry"""
    out, st_ = [], [g]
    while st_:
        x_ = st_.pop()
        if x_.geom_type == "Polygon":
            if not x_.is_empty and x_.area >= 0.05:
                out.append(x_)
        elif hasattr(x_, "geoms"):
            st_.extend(x_.geoms)
    return out


def _bed_polys(H, nm=None):
    """v2.13ab: his reed bed ring as valid polygons, every lobe kept (buffer(0) dropped the lobes of a self-crossing
    ring); v2.13ac: a sazlik (single reed clump) piece also gets the disc its clump stands in (its point-average middle,
    the clump's radius, at least 0.3 m): the tiny clump stamps (under 0.05 m2) were left out of the plan, so their clumps
    stood dry (Desktop v2.13ab: still 604 beds)"""
    S_ = _shp()
    if not S_ or len(H) < 3:
        return []
    try:
        g = S_[0].make_valid(S_[1].Polygon(H))
    except Exception:
        try:
            g = S_[1].Polygon(H).buffer(0)
        except Exception:
            g = None
    if nm == "sazlik":
        c_ = (sum(q[0] for q in H) / len(H), sum(q[1] for q in H) / len(H))
        r_ = max(0.3, min(2.0, 2.0 * math.sqrt(abs(area(H)) / math.pi)) / 2.0)
        d_ = S_[1].Point(c_).buffer(r_, resolution=4)
        try:
            g = d_ if g is None or g.is_empty else S_[2].unary_union([g, d_])
        except Exception:
            g = d_
    if g is None:
        return []
    return _bed_polys_g(g)


def _shp():
    """v1.88: the shapely modules, or None"""
    try:
        import shapely
        from shapely import geometry as sg_, ops as so_, strtree as st_
        if int(shapely.__version__.split(".")[0]) < 2:
            return None
        return shapely, sg_, so_, st_
    except Exception:
        return None


SMOOTH_FLAT = True       # v2.11ag: lift the flat triangles of the survey triangulation (False = as before)
SMOOTH_PASSES = 6        # v2.11ag: a run of flat triangles takes its height from the next one this many deep
SMOOTH_ON_C = 0.30       # v2.11ag: m, a triangle side whose middle lies this close to its own contour runs along it


def _smooth_flat(tin, contours, ox, oy, log):
    """v2.11ag (Aras 25 Nov 09:20 UTC "ground needs to be smoother"): a triangle of the survey triangulation whose three
    corners lie on the same contour is flat: a terrace in the ground between two contours. Its middle, and the middle
    of each side that does not run along the contour (an open side), get the height the slope gives there: between
    its own contour and the next height beyond the open side, by distance to each (contour interpolation); the
    triangle becomes a fan round its middle, and the triangle on the other side of an open side is split at the same
    side middle, so the ground stays one surface without steps. Every survey height and contour stays as surveyed; a
    flat triangle with no open side to another height (a hill top, a valley floor) stays flat"""
    if not SMOOTH_FLAT or not getattr(tin, "t", None):
        return
    m_ = _shp()
    if m_ is None:
        log.append(u"FLAG ground smoothing (v2.11ag) skipped: shapely 2 not found")
        return
    _sh, sg_, _so, st_ = m_
    P = tin.p
    t0_ = time.time()
    T_ = [tuple(t) for t in tin.t]
    flat = {}
    for t in T_:
        za, zb, zc = P[t[0]][2], P[t[1]][2], P[t[2]][2]
        if max(za, zb, zc) - min(za, zb, zc) < 0.01:
            flat[t] = (za + zb + zc) / 3.0
    if not flat:
        log.append(u"ground smoothing (v2.11ag): no flat triangle in the survey triangulation")
        return
    E = {}                                               # side -> the triangles on it
    for t in T_:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            E.setdefault((min(a, b), max(a, b)), []).append(t)
    CL, CZ = [], []                                      # the contours, local coordinates
    for pl in contours:
        q_ = [(p[0] - ox, p[1] - oy) for p in pl]
        if len(q_) >= 2:
            CL.append(sg_.LineString(q_))
            CZ.append(sum(p[2] for p in pl) / len(pl))
    CT = st_.STRtree(CL) if CL else None

    def dcont(q, z, lim):                                # distance to the nearest contour of this height (or None)
        if CT is None:
            return None
        pt = sg_.Point(q)
        best = None
        for j in CT.query(pt.buffer(lim)):
            if abs(CZ[int(j)] - z) < 0.05:
                d = CL[int(j)].distance(pt)
                if d <= lim and (best is None or d < best):
                    best = d
        return best

    def zint(q, zf, zo, o_xy):                           # contour interpolation between zf and zo at q
        d1 = dcont(q, zf, 60.0)
        if d1 is None:
            return None
        d2 = dcont(q, zo, 60.0)
        if d2 is None:
            d2 = math.hypot(q[0] - o_xy[0], q[1] - o_xy[1])
        return zf + (zo - zf) * d1 / (d1 + d2) if d1 + d2 > 1e-6 else zf
    opn = {}                                             # flat triangle -> [(side, neighbour, its far corner)]
    for t, zf in flat.items():
        op = []
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            mid = ((P[a][0] + P[b][0]) / 2.0, (P[a][1] + P[b][1]) / 2.0)
            dm_ = dcont(mid, zf, SMOOTH_ON_C)
            if dm_ is not None:                          # the side runs along its contour
                continue
            for u in E.get((min(a, b), max(a, b)), []):
                if u != t:
                    op.append(((min(a, b), max(a, b)), u, [i for i in u if i not in (a, b)][0]))
        if op:
            opn[t] = op
    TGT = {}                                             # flat triangle -> (target height, a point at it)
    for _pass in range(SMOOTH_PASSES):
        new_ = {}
        for t, op in opn.items():
            if t in TGT:
                continue
            zf = flat[t]
            for _e, u, o in op:
                if u in flat:
                    if u in TGT:
                        new_[t] = TGT[u]
                        break
                elif abs(P[o][2] - zf) >= 0.01:
                    new_[t] = (P[o][2], (P[o][0], P[o][1]))
                    break
        if not new_:
            break
        TGT.update(new_)
    EM, ZC = {}, {}                                      # side middle heights, triangle middle heights
    for t, (zo, oxy) in TGT.items():
        zf = flat[t]
        c_ = (sum(P[i][0] for i in t) / 3.0, sum(P[i][1] for i in t) / 3.0)
        zc_ = zint(c_, zf, zo, oxy)
        if zc_ is None or abs(zc_ - zf) < 0.005:
            continue
        ZC[t] = (c_[0], c_[1], zc_)
        for e, u, o in opn[t]:
            if u in flat and u not in TGT:
                continue                                 # the flat one beyond stays flat: the side stays at zf
            m_xy = ((P[e[0]][0] + P[e[1]][0]) / 2.0, (P[e[0]][1] + P[e[1]][1]) / 2.0)
            zm_ = zint(m_xy, zf, zo, oxy)
            if zm_ is not None and abs(zm_ - zf) >= 0.005:
                EM[e] = (m_xy[0], m_xy[1], (zm_ + EM[e][2]) / 2.0 if e in EM else zm_)
    if not ZC:
        log.append(u"ground smoothing (v2.11ag): %d flat triangle(s), none with an open side to another height" % len(flat))
        return
    REF = {}                                             # triangle -> its parts [(p, q, r)] with (x, y, z)

    def V(i):
        return (P[i][0], P[i][1], P[i][2])
    for t in set(ZC) | set(u for e in EM for u in E.get(e, [])):
        ring = []
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            ring.append(V(a))
            e = (min(a, b), max(a, b))
            if e in EM:
                ring.append(EM[e])
        if t in ZC:                                      # a fan round the middle
            C = ZC[t]
            REF[t] = [(C, ring[k], ring[(k + 1) % len(ring)]) for k in range(len(ring))]
            continue
        ks = [k for k in range(3) if (min(t[k], t[(k + 1) % 3]), max(t[k], t[(k + 1) % 3])) in EM]
        A, B, Cc = V(t[0]), V(t[1]), V(t[2])
        M = [EM.get((min(t[k], t[(k + 1) % 3]), max(t[k], t[(k + 1) % 3]))) for k in range(3)]
        if len(ks) == 1:                                 # split from the far corner
            k = ks[0]
            p0, p1, p2 = V(t[k]), V(t[(k + 1) % 3]), V(t[(k + 2) % 3])
            REF[t] = [(p2, p0, M[k]), (p2, M[k], p1)]
        elif len(ks) == 2:
            k = [x for x in range(3) if x not in ks][0]  # the side with no middle: t[k] -> t[k+1]
            p0, p1, p2 = V(t[k]), V(t[(k + 1) % 3]), V(t[(k + 2) % 3])
            m1, m2 = M[(k + 1) % 3], M[(k + 2) % 3]       # on p1-p2 and on p2-p0
            REF[t] = [(m1, p2, m2), (p0, p1, m1), (p0, m1, m2)]
        else:
            REF[t] = [(A, M[0], M[2]), (M[0], B, M[1]), (M[2], M[1], Cc), (M[0], M[1], M[2])]
    cell_ = tin.cell

    def bary(x, y, a, b, c):
        det = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(det) < 1e-12:
            return None
        l1 = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / det
        l2 = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / det
        l3 = 1.0 - l1 - l2
        if min(l1, l2, l3) >= -1e-9:
            return l1 * a[2] + l2 * b[2] + l3 * c[2]
        return None

    def z_(x, y):
        for t in cell_.get((int(x // 5), int(y // 5)), ()):
            z0_ = bary(x, y, P[t[0]], P[t[1]], P[t[2]])
            if z0_ is None:
                continue
            parts = REF.get(tuple(t))
            if parts is None:
                return z0_
            for a, b, c in parts:
                zp_ = bary(x, y, a, b, c)
                if zp_ is not None:
                    return zp_
            return z0_
        return None
    tin.z = z_
    dz_ = [abs(ZC[t][2] - flat[t]) for t in ZC]
    log.append(u"ground smoothing (v2.11ag): %d of %d triangle(s) of the survey triangulation were flat (three corners "
               u"on one contour); %d got a middle height from the slope beyond their open side (change at the middle "
               u"mean %.2f m, max %.2f m; %d side middles shared with the triangle beyond), %d stay flat (hill tops, "
               u"valley floors, thin slivers along a contour); survey heights unchanged; %.1f s"
               % (len(flat), len(T_), len(ZC), sum(dz_) / len(dz_), max(dz_), len(EM), len(flat) - len(ZC),
                  time.time() - t0_))


def _smooth_ground(tin, log):
    """v2.13: the survey ground (after _smooth_flat) sampled every SMOOTH_STEP_M, blurred with a Gaussian of
    SMOOTH_SIGMA_M (normalised: gaps and the edge of the survey do not pull it down), every change capped at
    SMOOTH_MAX_DZ; tin.z then reads the blurred grid (bilinear) and keeps the old height where the grid has a gap"""
    if not SMOOTH_GROUND or not getattr(tin, "p", None):
        return None
    try:
        import numpy as np_
    except Exception:
        log.append(u"FLAG ground smoothing (v2.13) skipped: numpy not found")
        return None
    t0_ = time.time()
    z_old = tin.z
    xs_ = [q[0] for q in tin.p]
    ys_ = [q[1] for q in tin.p]
    st_ = SMOOTH_STEP_M
    x0_, y0_ = min(xs_) - st_, min(ys_) - st_
    nx_, ny_ = int((max(xs_) - x0_) / st_) + 3, int((max(ys_) - y0_) / st_) + 3
    while nx_ * ny_ > 6000000:                            # a guard for a huge extent (memory, time)
        st_ *= 1.5
        nx_, ny_ = int((max(xs_) - x0_) / st_) + 3, int((max(ys_) - y0_) / st_) + 3
    A = np_.full((ny_, nx_), np_.nan)
    for j in range(ny_):
        y_ = y0_ + j * st_
        row = A[j]
        for i in range(nx_):
            v_ = z_old(x0_ + i * st_, y_)
            if v_ is not None:
                row[i] = v_
    ok_ = ~np_.isnan(A)
    r_ = max(1, int(math.ceil(3.0 * SMOOTH_SIGMA_M / st_)))
    w_ = np_.exp(-0.5 * (np_.arange(-r_, r_ + 1) * st_ / SMOOTH_SIGMA_M) ** 2)

    def blur(M):
        out = np_.zeros_like(M)
        P_ = np_.pad(M, ((0, 0), (r_, r_)))
        for k_ in range(2 * r_ + 1):
            out += w_[k_] * P_[:, k_:k_ + M.shape[1]]
        P_ = np_.pad(out, ((r_, r_), (0, 0)))
        out2 = np_.zeros_like(M)
        for k_ in range(2 * r_ + 1):
            out2 += w_[k_] * P_[k_:k_ + M.shape[0], :]
        return out2
    num = blur(np_.where(ok_, A, 0.0))
    den = blur(ok_.astype(float))
    with np_.errstate(invalid="ignore", divide="ignore"):
        B = num / den
    B = np_.where(ok_, A + np_.clip(B - A, -SMOOTH_MAX_DZ, SMOOTH_MAX_DZ), np_.nan)
    d_ = np_.abs(B - A)[ok_]
    G = B.tolist()

    def z_(x, y):
        fx, fy = (x - x0_) / st_, (y - y0_) / st_
        i, j = int(math.floor(fx)), int(math.floor(fy))
        if 0 <= i < nx_ - 1 and 0 <= j < ny_ - 1:
            a, b, c, d = G[j][i], G[j][i + 1], G[j + 1][i], G[j + 1][i + 1]
            if a == a and b == b and c == c and d == d:
                u, v = fx - i, fy - j
                return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v
        return z_old(x, y)
    tin.z = z_
    log.append(u"ground smoothing (v2.13): the survey ground on a %.1f m grid (%d x %d, %d heights) blurred with a %.1f m "
               u"Gaussian, each height moved at most %.2f m (ASSUMED look settings): change mean %.3f m, max %.2f m, "
               u"%.0f %% of heights moved over 0.10 m; every ground, cover and reed height and the tolerance checks "
               u"follow the smoothed ground; %.0f s" % (
                   st_, nx_, ny_, int(ok_.sum()), SMOOTH_SIGMA_M, SMOOTH_MAX_DZ, float(d_.mean()) if d_.size else 0.0,
                   float(d_.max()) if d_.size else 0.0, 100.0 * float((d_ > 0.10).mean()) if d_.size else 0.0,
                   time.time() - t0_))
    return z_


HOUSE_SNAP_M = 0.30      # v2.13aa: m, a house corner this close to a neighbour's corner / wall line goes onto it
HOUSE_SAME_M = 0.46      # v2.16af (Aras 27 Nov 2026 "Close the house gaps as long as it is a single house"; v2.16ae check:
#                          21 facing pairs 0.30 m and 72 pairs 0.30 to 0.45 m apart stayed open): m, the same for two
#                          outlines with the same number of floors and the same height (read as one house)


def _snap_houses(bld, log):
    """v2.16ah, written anew (Aras 27 Nov 2026 "solve the problems on the root cause dont implement band aid fixes";
    Desktop dump of the v2.16ag outlines): Archicad joins two walls only where their reference lines meet, so
    neighbouring outlines must share their points exactly. v2.15-v2.16ag moved corners in one step and added
    neighbours' corners to sides in another, each from its own copy of the coordinates, with one rule up to
    HOUSE_SNAP_M and another above it: a corner was moved AND its old place put into the neighbour's side (rings 192 /
    1646: a 0.25 m piece 3 cm from the neighbour), a side got one corner on its line and the next one 0.30 m off it
    (ring 1313: a 0.28 m piece at 35 degrees), and small outlines stayed open because a side moved by the snap
    distance changed their area by more than 5 % (rings 308 / 309 against 1616). Now every corner is ONE point with
    ONE place, shared by every outline it belongs to: (1) corners of different outlines within the snap distance
    become one corner, nearest pairs first, at the middle of where the survey has them; (2) a corner within the snap
    distance of another outline's side goes onto that side (the side stays straight and gets the corner as its own
    point); a corner that cannot move (it belongs to an outline kept as it was) stays and the side passes through it;
    a corner whose foot lies within RING_MIN_M of the side's end becomes one corner with that end. (1) and (2) repeat
    on the moved plan until nothing moves. The snap distance is HOUSE_SAME_M between two outlines with the same floors
    and height (one house, Aras 27 Nov) and HOUSE_SNAP_M otherwise; no corner ends farther than 1.5 x that from where
    the survey has it. An outline that would cross itself or lose half its area keeps its shape; its corners are then
    fixed points the others come to"""
    m_ = _shp()
    if m_ is None or len(bld) < 2:
        return
    sg_, st_ = m_[1], m_[3]
    T = HOUSE_SNAP_M
    TM = max(T, HOUSE_SAME_M)

    def Tp(i, j):
        return TM if i != j and bld[i].get("fl") == bld[j].get("fl") and \
            abs(float(bld[i].get("h") or 0.0) - float(bld[j].get("h") or 0.0)) <= 0.01 else T
    orig = [[(float(q[0]), float(q[1])) for q in b["ring"]] for b in bld]
    act = [i for i, b in enumerate(bld) if b.get("fl", 1) >= 0 and len(orig[i]) >= 3]
    A0 = dict((i, abs(area(orig[i]))) for i in act)
    L0 = dict((i, sum(math.hypot(c[0] - a[0], c[1] - a[1]) for a, c in zip(orig[i], orig[i][1:] + orig[i][:1])))
              for i in act)
    hyp = lambda p, q: math.hypot(p[0] - q[0], p[1] - q[1])

    def ok_(i, R):
        if len(R) < 3 or _selfx(R):
            return False
        try:
            P_ = sg_.Polygon(R)
            return P_.is_valid and 0.5 * A0[i] <= P_.area <= A0[i] + L0[i] * TM
        except Exception:
            return False

    def solve(anch):
        O, own, RV = [], [], {}
        for i in act:
            RV[i] = list(range(len(O), len(O) + len(orig[i])))
            O.extend(orig[i])
            own.extend([i] * len(orig[i]))
        par = list(range(len(O)))
        pos = list(O)
        mem = dict((v, [v]) for v in range(len(O)))       # corner -> the survey corners it stands for
        rgs = dict((v, set([own[v]])) for v in range(len(O)))   # corner -> the outlines it belongs to
        fix = set(v for v in range(len(O)) if own[v] in anch)   # corners that may not move
        st = dict(merge=0, foot=0, bend=0, miss=0, spur=0)

        def root(v):
            while par[v] != v:
                par[v] = par[par[v]]
                v = par[v]
            return v

        def seq(i):                                       # the outline's corners in order, each once in a row
            out_ = []
            for v in RV[i]:
                r = root(v)
                if not out_ or out_[-1] != r:
                    out_.append(r)
            while len(out_) > 1 and out_[0] == out_[-1]:
                out_.pop()
            return out_

        def lim(rs):
            rl = sorted(rs)
            return 1.5 * (TM if any(Tp(a, b) > T for a in rl for b in rl if a < b) else T)

        def merge(u, v):
            ru, rv = root(u), root(v)
            if ru == rv:
                return False
            for i in rgs[ru] & rgs[rv]:                   # in one outline only neighbours along it may become one
                S = seq(i)
                if len(set(S)) <= 3 or S.count(ru) != 1 or S.count(rv) != 1:
                    return False
                k = S.index(ru)
                if rv not in (S[k - 1], S[(k + 1) % len(S)]):
                    return False
            if ru in fix and rv in fix:
                if hyp(pos[ru], pos[rv]) > 1e-6:
                    return False
                p = pos[ru]
            elif ru in fix or rv in fix:
                p = pos[ru] if ru in fix else pos[rv]
            else:
                nu, nv = len(mem[ru]), len(mem[rv])
                p = ((pos[ru][0] * nu + pos[rv][0] * nv) / (nu + nv), (pos[ru][1] * nu + pos[rv][1] * nv) / (nu + nv))
            lm = lim(rgs[ru] | rgs[rv]) + 1e-9
            if any(hyp(p, O[m]) > lm for m in mem[ru] + mem[rv]):
                return False
            par[rv] = ru
            mem[ru] = mem[ru] + mem.pop(rv)
            rgs[ru] = rgs[ru] | rgs.pop(rv)
            if rv in fix:
                fix.discard(rv)
                fix.add(ru)
            pos[ru] = p
            st["merge"] += 1
            return True

        def vv_round():
            roots = sorted(rgs)
            pts = [sg_.Point(pos[r]) for r in roots]
            tree = st_.STRtree(pts)
            cand = []
            for k, r in enumerate(roots):
                for x in tree.query(pts[k].buffer(TM)):
                    x = int(x)
                    if x <= k:
                        continue
                    r2 = roots[x]
                    tp = [Tp(i, j) for i in rgs[r] for j in rgs[r2] if i != j]
                    d = hyp(pos[r], pos[r2])
                    if tp and d <= max(tp):
                        cand.append((d, r, r2))
            return sum(1 for _d, r, r2 in sorted(cand) if merge(r, r2))

        def on_side(r, i, a, b):
            r, a, b = root(r), root(a), root(b)
            if r in (a, b) or i in rgs[r]:
                return 0
            S = seq(i)
            if a not in S or S[(S.index(a) + 1) % len(S)] != b or S.count(a) != 1:
                return 0
            A_, B_, p = pos[a], pos[b], pos[r]
            dx, dy = B_[0] - A_[0], B_[1] - A_[1]
            L2 = dx * dx + dy * dy
            if L2 < 1e-9:
                return 0
            t = ((p[0] - A_[0]) * dx + (p[1] - A_[1]) * dy) / L2
            if not 0.0 < t < 1.0:
                return 0
            f = (A_[0] + dx * t, A_[1] + dy * t)
            d = hyp(p, f)
            if d > max(Tp(i, k) for k in rgs[r]):
                return 0
            da, db = hyp(f, A_), hyp(f, B_)
            if min(da, db) < RING_MIN_M:                  # beside the side's end: one corner with that end
                if merge(r, a if da <= db else b):
                    return 1
                st["miss"] += 1
                return 0
            if d > 1e-9:
                if r not in fix and all(hyp(f, O[m]) <= lim(rgs[r] | set([i])) + 1e-9 for m in mem[r]):
                    pos[r] = f
                    st["foot"] += 1
                elif i in anch:
                    st["miss"] += 1
                    return 0
                else:
                    st["bend"] += 1
            k = max(n for n, v in enumerate(RV[i]) if root(v) == a)
            RV[i].insert(k + 1, r)
            rgs[r].add(i)
            if i in anch:
                fix.add(r)
            return 1

        def ve_round():
            E = []
            for i in act:
                S = seq(i)
                if len(S) >= 3:
                    E.extend((i, a, b) for a, b in zip(S, S[1:] + S[:1]))
            if not E:
                return 0
            tree = st_.STRtree([sg_.LineString([pos[a], pos[b]]) for _i, a, b in E])
            cand = []
            for r in sorted(rgs):
                p = pos[r]
                for x in tree.query(sg_.Point(p).buffer(TM)):
                    i, a, b = E[int(x)]
                    if i in rgs[r] or r == a or r == b:
                        continue
                    A_, B_ = pos[a], pos[b]
                    dx, dy = B_[0] - A_[0], B_[1] - A_[1]
                    L2 = dx * dx + dy * dy
                    if L2 < 1e-9:
                        continue
                    t = ((p[0] - A_[0]) * dx + (p[1] - A_[1]) * dy) / L2
                    if 0.0 < t < 1.0:
                        d = math.hypot(p[0] - A_[0] - dx * t, p[1] - A_[1] - dy * t)
                        if d <= max(Tp(i, k) for k in rgs[r]):
                            cand.append((d, r, i, a, b))
            return sum(on_side(r, i, a, b) for _d, r, i, a, b in sorted(cand))

        def unspike():                                    # an outline that goes out to a corner and comes back on
            n = 0                                         # its own line (a corner moved after a neighbour's corner
            for i in act:                                 # was put into its side) does not go there: the corner
                if i in anch:                             # leaves THIS outline and stays in the others
                    continue
                ch = True
                while ch:
                    ch = False
                    S = seq(i)
                    if len(S) <= 3:
                        break
                    for k in range(len(S)):
                        ra, r, rc = S[k - 1], S[k], S[(k + 1) % len(S)]
                        a, q, c = pos[ra], pos[r], pos[rc]
                        l1, l2 = hyp(a, q), hyp(c, q)
                        back = ra == rc or min(l1, l2) < 1e-9 or (
                            (a[0] - q[0]) * (c[0] - q[0]) + (a[1] - q[1]) * (c[1] - q[1]) > 0 and
                            abs((a[0] - q[0]) * (c[1] - q[1]) - (a[1] - q[1]) * (c[0] - q[0])) < 0.01 * max(l1, l2))
                        if back:
                            RV[i] = [v for v in RV[i] if root(v) != r]
                            rgs[r].discard(i)
                            if not rgs[r]:
                                del rgs[r]
                            st["spur"] += 1
                            n += 1
                            ch = True
                            break
            return n

        for _it in range(8):
            n = 0
            for _k in range(6):
                m = vv_round()
                n += m
                if not m:
                    break
            st["miss"] = 0
            n += ve_round()
            n += unspike()
            if not n:
                break
        out = {}
        for i in act:
            S = seq(i)
            R = []
            for r in S:
                if not R or hyp(pos[r], R[-1]) > 0.005:
                    R.append(pos[r])
            while len(R) > 3 and hyp(R[0], R[-1]) <= 0.005:
                R.pop()
            out[i] = R
        return out, st

    anch, res, st = set(), {}, {}
    for _pass in range(4):                                # again with the refused outlines as fixed points
        res, st = solve(anch)
        bad_ = [i for i in act if i not in anch and not ok_(i, res[i])]
        if not bad_:
            break
        anch.update(bad_)
    n_keep = 0
    for i in act:
        R = res.get(i) or []
        if len(R) < 3 or _selfx(R) or (i not in anch and not ok_(i, R)):
            n_keep += 1
            continue
        bld[i]["ring"] = R if area(R) > 0 else R[::-1]
    log.append(u"house outlines (v2.16ah): all houses joined as one plan, every corner one point shared by the outlines "
               u"it belongs to: %d corner(s) made one with a neighbour's corner, %d moved onto a neighbour's side "
               u"(the side stays straight), %d side(s) passing through a neighbour's corner that could not move; snap "
               u"distance %.2f m, %.2f m between two outlines with the same floors and height (one house); %d "
               u"outline(s) kept as surveyed and used as fixed points (%d not changed at all); %d corner(s) left "
               u"within the snap distance of a neighbour that could not be brought together" % (
                   st.get("merge", 0), st.get("foot", 0), st.get("bend", 0), T, TM, len(anch), n_keep,
                   st.get("miss", 0)))


HOUSE_MIN_W = 0.90       # v2.16af: m (ASSUMED), a part of a house outline narrower than this holds no room: its two
#                          walls (0.29 m each) leave under half a metre, or lie in each other (v2.16ad / ae check: 47
#                          double wall pairs: sliver outlines 0.4 to 0.8 m wide, tails and strips 0.15 to 0.8 m wide
#                          running back along a side)
HOUSE_THIN_M2 = 0.05     # m2: narrow parts from this size (in all, per outline) are cut off (v2.16ag: was 0.30; the
#                          dry check of v2.16af on the survey left 8 spikes 0.00 to 0.31 m wide in an outline)
HOUSE_OVER_M2 = 0.02     # v2.16ag: m2, two house outlines lying in each other by more than this are cut apart
HOUSE_MITRE = 60.0       # v2.16ai: mitre limit of the test that grows a shrunk outline back with its sharp corners whole
HOUSE_PT_M = 0.10        # v2.16ah: m, a corner a cut computes closer than this to a kept corner is not a corner
HOUSE_MIN_M2 = 4.0       # m2: what is left of an outline under this size is no house (as the survey filter)
WALL_LOOSE_M = 0.60      # v2.16af: m, a house wall piece shorter than this whose two ends both meet no wall is left out


def _ring_keep(E, pts, sg_):
    """v2.16ag: the outline of the ring E as a point list that keeps the given points exactly where E passes through
    them (the survey's corners, the points neighbours share), plus E's own new corners; None when no ring is left.
    v2.16ah (Desktop dump of v2.16ag: the cut of a narrow part left a computed point 4 to 6 cm from a survey corner in
    two pieces of the 157-point block, so each got a wall piece under 10 cm whose ends met nothing): a computed corner
    closer than HOUSE_PT_M to a kept point, or to the computed corner before it, is not a corner: the cut runs from
    the kept point (tried first; the old rule when that outline would cross itself)"""
    keep = [(E.project(sg_.Point(q)), (q[0], q[1])) for q in pts if E.distance(sg_.Point(q)) <= 1e-4]
    for tol in (HOUSE_PT_M, 1e-3):
        cand = list(keep)
        for q in list(E.coords)[:-1]:
            if all(math.hypot(q[0] - r_[0], q[1] - r_[1]) > tol for _t, r_ in cand):
                cand.append((E.project(sg_.Point(q)), (q[0], q[1])))
        R2 = []
        for _t, q in sorted(cand, key=lambda x_: x_[0]):
            if not R2 or math.hypot(q[0] - R2[-1][0], q[1] - R2[-1][1]) > 0.005:
                R2.append(q)
        while len(R2) > 3 and math.hypot(R2[0][0] - R2[-1][0], R2[0][1] - R2[-1][1]) <= 0.005:
            R2.pop()
        if len(R2) >= 3 and not _selfx(R2) and abs(area(R2)) >= HOUSE_MIN_M2:
            return R2 if area(R2) > 0 else R2[::-1]
    return None


def _house_overlaps(bld, log):
    """v2.16ag (dry check of v2.16af on the survey, 27 Nov 2026: 30 of the 32 double wall pairs of two houses are two
    outlines that lie partly IN each other, 0.02 to 43.7 m2, the snap having put their sides on one line): (1) an
    outline that crosses or touches itself is made valid (two parts joined at one corner become two houses); (2) of
    two outlines that overlap, the lower one (same height: the smaller one) is cut back to the other's outline, so
    the two share that line and no space is built twice. Returns the number of outlines changed"""
    m_ = _shp()
    if m_ is None:
        return 0
    sh_, sg_, so_, st_ = m_
    n_val = n_cut = n_gone = n_split = 0
    a_cut, where_, add_, gone_ = 0.0, [], [], set()

    def polys_(G):
        out_ = []
        for g_ in getattr(G, "geoms", [G]):
            out_ += polys_(g_) if hasattr(g_, "geoms") else ([g_] if g_.geom_type == "Polygon" else [])
        return sorted([g_ for g_ in out_ if g_.area >= HOUSE_MIN_M2], key=lambda x_: -x_.area)
    P = {}
    for i, b in enumerate(bld):
        R = list(b.get("ring") or [])
        if b.get("fl", 1) < 0 or len(R) < 3:
            continue
        try:
            p_ = sg_.Polygon(R)
            if not p_.is_valid:                           # (1)
                rings = [r_ for r_ in (_ring_keep(g_.exterior, R, sg_) for g_ in polys_(sh_.make_valid(p_))) if r_]
                if not rings:
                    continue
                b["ring"] = rings[0]
                add_ += [dict(b, ring=r_) for r_ in rings[1:]]
                n_val += 1
                p_ = sg_.Polygon(rings[0])
            if p_.is_valid and p_.area > 0:
                P[i] = p_
        except Exception:
            continue
    n0 = len(bld)
    for k_, b in enumerate(add_):
        try:
            P[n0 + k_] = sg_.Polygon(b["ring"])
        except Exception:
            pass
    bld.extend(add_)
    add_ = []
    ids = sorted(P, key=lambda i: (-float(bld[i].get("h") or 0.0), -P[i].area))   # (2) the stronger ones first
    rank = dict((i, k_) for k_, i in enumerate(ids))
    tree = st_.STRtree([P[i] for i in ids])
    for i in ids:
        try:
            over = [P[j] for j in (ids[int(x_)] for x_ in tree.query(P[i]))
                    if j != i and j not in gone_ and rank[j] < rank[i] and P[j].intersection(P[i]).area > HOUSE_OVER_M2]
            if not over:
                continue
            a0_ = P[i].area
            parts = polys_(P[i].difference(so_.unary_union(over)))
            pts_ = list(bld[i]["ring"]) + [q for g_ in over for q in list(g_.exterior.coords)[:-1]]
            rings = [r_ for r_ in (_ring_keep(g_.exterior, pts_, sg_) for g_ in parts) if r_]
            if len(where_) < 8:
                where_.append(u"%.1f,%.1f (%.1f m2)" % (P[i].centroid.x, P[i].centroid.y,
                                                        a0_ - sum(abs(area(r_)) for r_ in rings)))
            a_cut += a0_ - sum(abs(area(r_)) for r_ in rings)
            if not rings:
                gone_.add(i)
                n_gone += 1
                continue
            bld[i]["ring"] = rings[0]
            P[i] = sg_.Polygon(rings[0])
            add_ += [dict(bld[i], ring=r_) for r_ in rings[1:]]
            n_split += len(rings) - 1
            n_cut += 1
        except Exception:
            continue
    if gone_ or add_:
        bld[:] = [b for i, b in enumerate(bld) if i not in gone_] + add_
    log.append(u"house outlines (v2.16ag): %d outline(s) that crossed or touched themselves made valid; %d outline(s) "
               u"lying partly in a higher (same height: bigger) one cut back to its outline, %d left out (nothing "
               u"over %.0f m2 left of them), %d more house(s) from outlines the cut left in two parts; %.1f m2 no "
               u"longer built twice%s" % (n_val, n_cut, n_gone, HOUSE_MIN_M2, n_split, a_cut,
                                          (u": " + u"; ".join(where_)) if where_ else u""))
    return n_val + n_cut + n_gone


def _house_thin(bld, log):
    """v2.16af (Aras 27 Nov 2026 "Find fixes for all"; cause of the double walls measured on the Desktop): the parts of
    a house outline narrower than HOUSE_MIN_W (a tail, a strip, a spike, a neck) are cut off: the outline is shrunk by
    half that width and grown back with sharp corners, so wide parts come back exactly and narrow ones do not. The
    survey's own corners keep their exact place (also the points neighbours share on a side); an outline that is narrow
    everywhere is no house and is left out; an outline a neck held together becomes two houses. Returns the number
    of outlines changed"""
    m_ = _shp()
    if m_ is None or HOUSE_MIN_W <= 0:
        return 0
    sg_ = m_[1]
    d = HOUSE_MIN_W / 2.0
    n_cut = n_gone = n_split = 0
    a_cut, where_, gone_, add_ = 0.0, [], set(), []
    for i, b in enumerate(bld):
        R = list(b.get("ring") or [])
        if b.get("fl", 1) < 0 or len(R) < 3:
            continue
        try:
            P = sg_.Polygon(R)
            if not P.is_valid or P.area <= 0:
                continue
            O = P.buffer(-d, join_style=2, mitre_limit=5.0).buffer(d, join_style=2, mitre_limit=5.0).intersection(P)
            if P.area - O.area < HOUSE_THIN_M2:
                continue
            # v2.16ai (v2.16ah dry run: a 6.7 m2 wedge between two neighbours lost 0.06 m2 off its 0.62 m end in
            # every round and the join put it back, "still changing after 4 rounds"): growing back cuts corners
            # sharper than about 23 degrees flat. A cut shallower than the snap distance everywhere (the join takes
            # it back) is not made when growing back with those corners left whole (HOUSE_MITRE) gives the whole
            # outline back; deeper cuts are made as before (v2.16ai dry run: without the depth test three narrow
            # parts v2.16ah cut stayed)
            if P.difference(O).buffer(-HOUSE_SNAP_M / 2.0).is_empty and P.area - P.buffer(
                    -d, join_style=2, mitre_limit=5.0).buffer(
                    d, join_style=2, mitre_limit=HOUSE_MITRE).intersection(P).area < 0.001:
                continue
            parts = [g_ for g_ in getattr(O, "geoms", [O]) if g_.geom_type == "Polygon" and g_.area >= HOUSE_MIN_M2]
            c_ = P.difference(O.buffer(0.01)).representative_point() if not O.is_empty else P.centroid
            if not parts:
                gone_.add(i)
                n_gone += 1
                a_cut += P.area
                if len(where_) < 8:
                    where_.append(u"%.1f,%.1f (%.1f m2, left out)" % (P.centroid.x, P.centroid.y, P.area))
                continue
            rings = []
            for g_ in sorted(parts, key=lambda x_: -x_.area):
                R2 = _ring_keep(g_.exterior, R, sg_)      # v2.16ah: one rule for every cut (no point beside a corner)
                if R2:
                    rings.append(R2)
            if not rings:
                continue
            b["ring"] = rings[0]
            for R2 in rings[1:]:
                add_.append(dict(b, ring=R2))
                n_split += 1
            n_cut += 1
            a_cut += P.area - sum(abs(area(R2)) for R2 in rings)
            if len(where_) < 8:
                where_.append(u"%.1f,%.1f (%.1f m2)" % (c_.x, c_.y, P.area - sum(abs(area(R2)) for R2 in rings)))
        except Exception:
            continue
    if gone_ or add_:
        bld[:] = [b for i, b in enumerate(bld) if i not in gone_] + add_
    log.append(u"house outlines (v2.16af): parts narrower than %.2f m (ASSUMED; two walls leave no room there and lay in "
               u"each other): cut off %d outline(s) (tails, strips, spikes), %d outline(s) narrow everywhere left out "
               u"(no house), %d outline(s) a neck held together now two houses; %.1f m2 in all%s" % (
                   HOUSE_MIN_W, n_cut, n_gone, n_split, a_cut, (u": " + u"; ".join(where_)) if where_ else u""))
    return n_cut + n_gone


def _sharp_n(bld):
    """v2.16ah: the number of house outline corners sharper than 45 degrees"""
    n_ = 0
    for b in bld:
        R = list(b.get("ring") or [])
        if b.get("fl", 1) < 0 or len(R) < 3:
            continue
        for k_ in range(len(R)):
            a, q, c = R[k_ - 1], R[k_], R[(k_ + 1) % len(R)]
            l1, l2 = math.hypot(q[0] - a[0], q[1] - a[1]), math.hypot(c[0] - q[0], c[1] - q[1])
            if l1 > 1e-6 and l2 > 1e-6 and \
                    ((a[0] - q[0]) * (c[0] - q[0]) + (a[1] - q[1]) * (c[1] - q[1])) / (l1 * l2) > 0.7071:
                n_ += 1
    return n_


def _house_check(bld, log, sharp0=None):
    """v2.16ah (Aras 27 Nov 2026 "solve the problems on the root cause"): the house outlines as they go to the walls,
    measured once and logged, so a fault is seen where it is made and not in the built model: outlines that cross
    themselves, sides shorter than HOUSE_PT_M, pairs lying in each other, corners that stand closer than HOUSE_SNAP_M
    to a neighbour without lying on it (that is where two walls stand side by side), corners under 5 degrees (the
    outline goes out and comes back), and, for information, the corners sharper than 45 degrees with their number in
    the survey outlines before they were joined (sharp0). Changes nothing"""
    m_ = _shp()
    if m_ is None:
        return
    sg_, st_ = m_[1], m_[3]
    P, n_bad, n_short, n_sharp, n_spike, sh_w, sp_w = {}, 0, 0, 0, 0, [], []
    for i, b in enumerate(bld):
        R = list(b.get("ring") or [])
        if b.get("fl", 1) < 0 or len(R) < 3:
            continue
        try:
            p_ = sg_.Polygon(R)
        except Exception:
            p_ = None
        if p_ is None or not p_.is_valid or p_.area <= 0:
            n_bad += 1
            continue
        P[i] = p_
        n = len(R)
        for k_ in range(n):
            a, q, c = R[k_ - 1], R[k_], R[(k_ + 1) % n]
            l1, l2 = math.hypot(q[0] - a[0], q[1] - a[1]), math.hypot(c[0] - q[0], c[1] - q[1])
            if l2 < HOUSE_PT_M:
                n_short += 1
                if len(sh_w) < 6:
                    sh_w.append(u"%.1f,%.1f (%.2f m)" % (q[0], q[1], l2))
            if l1 > 1e-6 and l2 > 1e-6:
                cs_ = ((a[0] - q[0]) * (c[0] - q[0]) + (a[1] - q[1]) * (c[1] - q[1])) / (l1 * l2)
                if cs_ > 0.7071:
                    n_sharp += 1
                    n_spike += 1 if cs_ > 0.9962 else 0
                    if len(sp_w) < 6:
                        sp_w.append(u"%.1f,%.1f (%.0f deg)" % (q[0], q[1], math.degrees(math.acos(min(1.0, cs_)))))
    ids = sorted(P)
    n_over, n_near, ov_w, nr_w = 0, 0, [], []
    if ids:
        tree = st_.STRtree([P[i] for i in ids])
        for i in ids:
            near_ = [ids[int(x_)] for x_ in tree.query(P[i].buffer(HOUSE_SNAP_M))]
            for j in near_:
                if j == i:
                    continue
                try:
                    if j > i:
                        a_ = P[i].intersection(P[j]).area
                        if a_ > HOUSE_OVER_M2:
                            n_over += 1
                            if len(ov_w) < 6:
                                c_ = P[i].intersection(P[j]).representative_point()
                                ov_w.append(u"%.1f,%.1f (%.2f m2)" % (c_.x, c_.y, a_))
                    E = P[j].exterior
                    for q in bld[i]["ring"]:
                        d_ = E.distance(sg_.Point(q))
                        if 0.005 < d_ < HOUSE_SNAP_M and not P[j].contains(sg_.Point(q)):
                            n_near += 1
                            if len(nr_w) < 6:
                                nr_w.append(u"%.1f,%.1f (%.2f m)" % (q[0], q[1], d_))
                except Exception:
                    continue
    bad_ = n_bad + n_short + n_over + n_near + n_spike
    log.append(u"%shouse outlines, final check (v2.16ah) of %d outline(s) as they go to the walls: %d crossing itself, "
               u"%d side(s) under %.2f m%s, %d pair(s) lying in each other by more than %.2f m2%s, %d corner(s) "
               u"closer than %.2f m to a neighbour without lying on it%s, %d corner(s) under 5 degrees (the outline "
               u"goes out and comes back); for information %d corner(s) sharper than 45 degrees (two walls of ONE "
               u"house meet there at a point)%s%s" % (
                   u"FLAG " if bad_ else u"", len(P) + n_bad, n_bad, n_short, HOUSE_PT_M,
                   (u": " + u"; ".join(sh_w)) if sh_w else u"", n_over, HOUSE_OVER_M2,
                   (u": " + u"; ".join(ov_w)) if ov_w else u"", n_near, HOUSE_SNAP_M,
                   (u": " + u"; ".join(nr_w)) if nr_w else u"", n_spike, n_sharp,
                   u"" if sharp0 is None else u", %d in the survey outlines before they were joined" % sharp0,
                   (u": " + u"; ".join(sp_w)) if sp_w else u""))


def _wall_drop(walls, wmeta, log):
    """v2.16af: house wall pieces that are never right are left out before they are sent: the exact twin of another
    piece (same ends, foot and height) and a piece under WALL_LOOSE_M long whose two ends both meet no other house wall
    (v2.16ae check: stubs 0.49 m and 0.15 m long standing alone)"""
    n = min(len(walls), len(wmeta))
    seen, drop = set(), set()
    for k_ in range(n):
        w_ = walls[k_]
        a_ = (round(w_["begCoordinate"]["x"], 3), round(w_["begCoordinate"]["y"], 3))
        c_ = (round(w_["endCoordinate"]["x"], 3), round(w_["endCoordinate"]["y"], 3))
        key_ = (min(a_, c_), max(a_, c_), w_.get("zCoordinate"), w_.get("height"))
        if key_ in seen:
            drop.add(k_)
        seen.add(key_)
    n_tw, n_lo, ex_ = len(drop), 0, []
    n_sh = 0                                              # v2.16ag (v2.16af check: a wall 0.02 m long, 5.26 m high, left
    for k_ in range(n):                                   # by the end snap): a piece under 0.10 m long is no wall
        w_ = walls[k_]
        if k_ not in drop and math.hypot(w_["endCoordinate"]["x"] - w_["begCoordinate"]["x"],
                                         w_["endCoordinate"]["y"] - w_["begCoordinate"]["y"]) < 0.10:
            drop.add(k_)
            n_sh += 1
    m_ = _shp()
    if m_ is not None and n:
        sg_, st_ = m_[1], m_[3]
        L_, Z_ = [], []
        for w_ in walls[:n]:
            a_ = (w_["begCoordinate"]["x"], w_["begCoordinate"]["y"])
            c_ = (w_["endCoordinate"]["x"], w_["endCoordinate"]["y"])
            L_.append(sg_.LineString([a_, c_]) if math.hypot(c_[0] - a_[0], c_[1] - a_[1]) > 1e-6 else sg_.Point(a_))
            z_ = float(w_.get("zCoordinate") or 0.0)
            Z_.append((z_, z_ + float(w_.get("height") or 0.0)))
        tree_ = st_.STRtree(L_)
        for k_ in range(n):
            if k_ in drop or L_[k_].length >= WALL_LOOSE_M:
                continue
            loose_ = 0
            for key_ in ("begCoordinate", "endCoordinate"):
                E_ = sg_.Point(walls[k_][key_]["x"], walls[k_][key_]["y"])
                if not any(int(j_) != k_ and int(j_) not in drop and
                           min(Z_[k_][1], Z_[int(j_)][1]) - max(Z_[k_][0], Z_[int(j_)][0]) > 0.0 and
                           L_[int(j_)].distance(E_) <= 0.001 for j_ in tree_.query(E_.buffer(0.001))):
                    loose_ += 1
            if loose_ == 2:
                drop.add(k_)
                n_lo += 1
                if len(ex_) < 8:
                    ex_.append(u"%.2f,%.2f (%.2f m)" % (walls[k_]["begCoordinate"]["x"], walls[k_]["begCoordinate"]["y"],
                                                         L_[k_].length))
    if drop:
        walls[:n] = [w_ for k_, w_ in enumerate(walls[:n]) if k_ not in drop]
        wmeta[:] = [m2_ for k_, m2_ in enumerate(wmeta) if k_ not in drop]
    log.append(u"%shouse walls (v2.16af): %d exact twin piece(s) (same ends, foot and height), %d piece(s) under 0.10 m "
               u"long (v2.16ag) and %d piece(s) under %.2f m long with both ends meeting no wall left out%s%s" % (
                   u"FLAG " if n_sh + n_lo else u"", n_tw, n_sh, n_lo, WALL_LOOSE_M,
                   (u": " + u"; ".join(ex_)) if ex_ else u"",
                   u" (v2.16ah: the outlines should leave none of these; each is a fault of the outline there)"
                   if n_sh + n_lo else u""))


def _wall_open_ends(walls, wmeta, log):
    """v2.15: house wall ends that meet no other house wall (no end and no reference line within 1 mm): the corners
    Archicad cannot join; the count and the first ones (model x,y)"""
    m_ = _shp()
    if m_ is None or not wmeta:
        return
    sg_, st_ = m_[1], m_[3]
    L_, Z_ = [], []
    for w_ in walls[:len(wmeta)]:
        a_ = (w_["begCoordinate"]["x"], w_["begCoordinate"]["y"])
        c_ = (w_["endCoordinate"]["x"], w_["endCoordinate"]["y"])
        L_.append(sg_.LineString([a_, c_]) if math.hypot(c_[0] - a_[0], c_[1] - a_[1]) > 1e-6 else sg_.Point(a_))
        z_ = float(w_.get("zCoordinate") or 0.0)
        Z_.append((z_, z_ + float(w_.get("height") or 0.0)))
    tree_ = st_.STRtree(L_)
    n_, ex_ = 0, []
    for k_, w_ in enumerate(walls[:len(wmeta)]):
        for key_ in ("begCoordinate", "endCoordinate"):
            E_ = sg_.Point(w_[key_]["x"], w_[key_]["y"])
            hit_ = False
            for j_ in tree_.query(E_.buffer(0.001)):
                j_ = int(j_)
                if j_ != k_ and min(Z_[k_][1], Z_[j_][1]) - max(Z_[k_][0], Z_[j_][0]) > 0.0 and L_[j_].distance(E_) <= 0.001:
                    hit_ = True
                    break
            if not hit_:
                n_ += 1
                if len(ex_) < 12:
                    ex_.append(u"%.2f,%.2f" % (E_.x, E_.y))
    log.append(u"house walls (v2.15): %d wall end(s) meet no other house wall (no end or reference line within 1 mm at "
               u"the same height): %s" % (n_, u"; ".join(ex_) if ex_ else u"none"))


def _cover_items(SP, survey, tin, ox, oy):
    """v1.88: [(order, key, mat, label, ring, holes, solid_bottom)] low to high: bank zones, survey parks, survey roads,
    then his masterplan pieces in the order of his drawing"""
    items = []
    gz = lambda p: tin.z(p[0] - ox, p[1] - oy)
    # bank zones (survey top / toe of slope), as build_banks pairs them
    toe = {}
    for pl in survey.get("SEV_ALT") or []:
        for q in pl:
            toe.setdefault((int(q[0] // 10), int(q[1] // 10)), []).append((q[0], q[1]))

    def near_toe(p):
        i, j = int(p[0] // 10), int(p[1] // 10)
        c_ = [q for a in range(i - 2, i + 3) for b in range(j - 2, j + 3) for q in toe.get((a, b), [])]
        if not c_:
            return None
        q = min(c_, key=lambda q: (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2)
        return q if math.hypot(q[0] - p[0], q[1] - p[1]) <= BANK_PAIR_M else None
    for pl in survey.get("SEV_UST") or []:
        S = []
        for a, b in zip(pl, pl[1:]):
            n_ = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) // 2.0))
            S += [(a[0] + (b[0] - a[0]) * k / n_, a[1] + (b[1] - a[1]) * k / n_) for k in range(n_)]
        run = []
        for p in S + [None]:
            t = near_toe(p) if p is not None else None
            if t is not None and math.hypot(t[0] - p[0], t[1] - p[1]) > 0.5:
                run.append((p, t))
                continue
            if len(run) >= 2:
                items.append(("bank", "park", u"bank zones (grass on the ground, v1.88)",
                              [r[0] for r in run] + [r[1] for r in reversed(run)], [], None))
            run = []
    try:
        M = read_json(MB_FILE, "MapBase", [])
    except Exception:
        M = None
    polys = (M or {}).get("polys") or {}
    for R in polys.get("parks") or []:
        if len(R) >= 3:
            items.append(("park", "park", u"town ground: parks on the ground (v1.88)", [tuple(q[:2]) for q in R], [], None))
    st = [[tuple(q[:2]) for q in R] for R in (polys.get("street_net") or []) if len(R) >= 3]
    if st:
        items.append(("road", "road", u"town ground: roads on the ground (v1.88)", None, st, None))   # even-odd rings
    for nm, R, H in SP:
        if nm in COVER_LAYERS:
            mat = PIECE_KEY.get(id(H)) or COVER_LAYERS[nm]
            lab = (u"masterplan unsure %s: best guess %s on the ground (v1.88)" % (nm, mat)) if nm in MP_UNSURE else \
                {"bike": u"masterplan cycle path on the ground (v2.11ab)", "path": u"masterplan park paths on the "
                 u"ground (v2.11ab)"}.get(mat, u"masterplan covers on the ground (v1.88)")
            items.append(("mp", mat, lab, list(H), [], None))
        elif nm in COVER_SOLID:
            items.append(("solid", nm, None, list(H), [], nm))
    return items


COVER_GIVE_M = 0.012       # v2.16ab: m, a leftover is grown by this before it joins its neighbour (closes the 1 cm
#                            slits the pieces' own outline clean-up leaves); never into another piece
COVER_SLIT_M = 0.50        # v2.16af: was 0.40 (v2.16ad check: 271 bare strips, 91.6 m2; 81.4 m2 of them lie between two drawn areas 0.65 to 0.96 m apart, wider than twice 0.40; 0.50 takes in 76.8 m2 of them: geometric test on the v2.16ad plan); v2.16ab: m (v2.16ac: was 0.25; the largest gaps left were strips 0.5 to 0.7 m wide), a bare slit up to twice this wide between two covered areas (his area beside a
#                            survey road, two bank zones) is covered too, by the piece beside it. ASSUMED width


def _cover_leftovers(pieces, geoms, gz, S_, nogo=None, site=None):
    """v2.16ab (Aras 26 Nov 2026 "check for road edges meeting properly"; Desktop edge check of v2.15: 292 bare gaps
    between cover pieces, the v2.14ag log: "1284 leftovers under 2 m2 or thinner than 0.5 m ... not built"): what his
    drawing / the survey covers but no piece does (a leftover too small or too thin to be a Mesh of its own, cut off by
    the piece grid) is given to the planned piece it lies against the most: no new piece, no bare sliver.
    Returns (given, m2 given, [x, y of those with no piece beside them], [x, y, m2 of bare areas bigger than a leftover])"""
    shapely, sg_, so_, st_ = S_
    geoms = [g for g in geoms if g is not None and not g.is_empty]
    if not pieces or not geoms:
        return 0, 0.0, [], []
    U_ = so_.unary_union(geoms)
    if COVER_SLIT_M > 0:                                  # the slits between the covered areas (the edge check: 55 of
        try:                                              # 205 gaps lay between his areas and the survey roads)
            C_ = U_.buffer(COVER_SLIT_M, join_style=2).buffer(-COVER_SLIT_M, join_style=2)
            if nogo is not None:
                C_ = C_.difference(nogo)                  # never over a house, the river or a reed bed
            if site is not None:
                C_ = C_.intersection(site)
            U_ = U_.union(C_)
        except Exception:
            pass
    rem = U_.difference(so_.unary_union([p["poly"] for p in pieces]))
    rem = rem.buffer(-0.01, join_style=2).buffer(0.01, join_style=2)   # hairlines up to 2 cm wide are no gap. v2.16ac:
    # square corners. Round ones put arcs of 1 mm steps into the piece that got the leftover: after the 1 mm rounding
    # about 200 outlines per file had doubled points and 31 + 44 pieces were refused on the first try (v2.16aa: 9 + 4)
    parts = [R for R in (list(rem.geoms) if hasattr(rem, "geoms") else [rem])
             if R.geom_type == "Polygon" and not R.is_empty and R.area >= 0.01]
    tree = st_.STRtree([p["poly"] for p in pieces])
    n, a_, lone, big = 0, 0.0, [], []
    for R in sorted(parts, key=lambda R: -R.area):
        c = R.representative_point()
        if R.area >= COVER_MIN_M2 and 2.0 * R.area / max(R.length, 1e-9) >= max(COVER_THIN_M, 2.0 * COVER_SLIT_M + 0.1):
            big.append((c.x, c.y, R.area))                # not a leftover: something else left it bare (v2.16ac: a
            continue                                      # closed slit, up to 2 x COVER_SLIT_M wide, is a leftover)
        Rb = R.buffer(0.03)
        cand = [int(i) for i in tree.query(Rb)]
        sc = sorted(((Rb.intersection(pieces[i]["poly"]).area, i) for i in cand if not pieces[i]["solid"]), reverse=True)
        if not sc or sc[0][0] <= 1e-6:
            lone.append((c.x, c.y))
            continue
        k = sc[0][1]
        G = R.buffer(COVER_GIVE_M, join_style=2)
        oth = [pieces[i]["poly"] for i in cand if i != k]
        if oth:
            G = G.difference(so_.unary_union(oth))
        N = pieces[k]["poly"].union(G).buffer(0)
        if hasattr(N, "geoms"):                           # a part that does not touch stays out
            N = max(N.geoms, key=lambda g: g.area)
        N = N.simplify(0.01)                              # v2.16ac: as every piece is when it is planned
        zs = [z for z in [gz(q) for q in list(R.exterior.coords)] + [gz((c.x, c.y))] if z is not None]
        if N.geom_type != "Polygon" or N.is_empty or not N.is_valid or N.area < pieces[k]["poly"].area or not zs:
            lone.append((c.x, c.y))
            continue
        from shapely.geometry.polygon import orient as orient_
        P = pieces[k]
        P["poly"] = orient_(N, 1.0)
        low = min(P["low"], min(zs) - COVER_T.get(P["mat"], 0.25))
        P["low"], P["plat"], P["top"] = low, low - COVER_GAP_M, max(P["top"], max(zs))
        n += 1
        a_ += R.area
    return n, a_, lone, big


def cover_plan(log, tin, ox, oy, SP, bld, survey):
    """v1.88: COVER_PIECES (non-overlapping, his drawing order wins) + the ground heights that lower the ground under them"""
    del COVER_PIECES[:]
    COVER_IDX[:] = [None, None]
    COVER_RIM[:] = [None, []]
    COVER_TILE_PTS.clear()
    COVER_STAT.clear()
    COVER_ON[0] = False
    if not COVER:
        return
    S_ = _shp()
    if not S_:
        log.append(u"FLAG ground covers (v1.88) off: the Python package shapely 2.x is missing (py -3 -m pip install "
                   u"shapely): roads, parks and his areas built as in v1.87, in the same space as the ground")
        return
    shapely, sg_, so_, st_ = S_
    t0_ = time.time()

    def mk(R, holes=()):
        try:
            g = sg_.Polygon(R, [h for h in holes if len(h) >= 3]).buffer(0)
            return g if not g.is_empty and g.area > 0.01 else None
        except Exception:
            return None
    site = mk(SITE_POLY) if SITE_POLY else None
    gz = lambda p: tin.z(p[0] - ox, p[1] - oy)
    # what nothing may cover: houses (they stand on the ground) and his river (the bed and water are built there)
    nogo = [mk(b["ring"]) for b in bld if b.get("ring") and len(b["ring"]) >= 3]
    nogo += [mk(R) for R in SEL.get("river") or [] if len(R) >= 3]
    nogo += [mk(R) for R in NB_RINGS]                     # v2.10: no road / green cover runs under a node building
    nogo += [mk(H) for nm_, R_, H in SP if nm_ in ("su_bitkii", "sazlik") and len(H) >= 3]   # v2.13: reed beds are
    # water (no green / paving skin over a dug bed)
    nogo = so_.unary_union([g for g in nogo if g is not None]) if any(g is not None for g in nogo) else None
    items = []
    parts_ = []
    WU_ = None
    if SPLIT_FILES and WORK_RINGS:
        try:
            WU_ = so_.unary_union([mk(W) for W in WORK_RINGS if mk(W) is not None])
        except Exception:
            WU_ = None
    N_WACUT[0] = 0
    for kind, mat, lab, R, holes, solid in _cover_items(SP, survey, tin, ox, oy):
        if kind == "road":
            g = None
            for R_ in holes:                              # even-odd: a ring inside another is a town block (a hole)
                p_ = mk(R_)
                if p_ is not None:
                    g = p_ if g is None else g.symmetric_difference(p_)
        else:
            g = mk(R)
        if g is None or g.is_empty:
            continue
        if site is not None:
            g = g.intersection(site)
        if nogo is not None:
            g = g.difference(nogo)
        if g.is_empty or g.area < COVER_MIN_M2:
            continue
        if WU_ is not None:                               # v2.11ae (Aras 25 Nov 12:25 UTC "the connections in the
            try:                                          # roads are fucked": a strip in the proposal file stopped at
                gi_, go_ = g.intersection(WU_), g.difference(WU_)   # a 50 m tile whose middle lay outside the working
                if not gi_.is_empty and not go_.is_empty:  # area, so that tile went to the context file): pieces are
                    N_WACUT[0] += 1                        # cut AT the working-area border, so the proposal file runs
                    for gg_ in (gi_, go_):                 # up to it and the context file goes on from it
                        if gg_.area >= COVER_MIN_M2:
                            parts_.append((kind, mat, lab, R, gg_, solid))
                    continue
            except Exception:
                pass
        parts_.append((kind, mat, lab, R, g, solid))
    for kind, mat, lab, R, g, solid in parts_:
        bot = None
        if solid:                                         # the bottom of his slab as build_site makes it
            gs = [z for z in (gz(q) for q in R) if z is not None]
            c = (sum(q[0] for q in R) / len(R), sum(q[1] for q in R) / len(R))
            gc = gz(c)
            if not gs:
                continue
            if solid in TIER_KEYS or solid == "sym_amphi":   # v2.16af: the bottom of its seating rows
                try:
                    sp_ = _seat_plan(R, gz)
                except Exception:
                    sp_ = None
                bot = sp_["bot"] if sp_ else min(gs) - 0.40
            else:
                th, up = MP_SLABS[solid]
                bot = min((gc if gc is not None else min(gs)) + up - th, min(gs))
        items.append((len(items), kind, mat, lab, g, bot))
    if N_WACUT[0]:
        log.append(u"ground covers (v2.11ae): %d area(s) cut at the working-area border (proposal file up to it, "
                   u"context file from it)" % N_WACUT[0])
    rd_ = [it[4] for it in items if it[1] == "road"]       # v2.11ab (Aras 25 Nov 09:19 UTC junction screenshot): a
    if rd_:                                               # thin green strip of his (under STRIP_M wide on average)
        try:                                              # never runs across a street: the street wins there
            RU_ = so_.unary_union(rd_)
            n_st_ = 0
            for k_, it in enumerate(items):
                g = it[4]
                if it[1] == "mp" and it[2] == "park" and 2.0 * g.area / max(g.length, 1e-9) < STRIP_M and \
                        g.intersects(RU_):
                    g2 = g.difference(RU_)
                    if g2.area < g.area - 0.01:
                        items[k_] = it[:4] + (g2,) + it[5:]
                        n_st_ += 1
            log.append(u"ground covers (v2.11ab): %d thin green strip(s) of his cut back where they ran across a "
                       u"street" % n_st_)
        except Exception as ex:
            log.append(u"FLAG thin green strips vs streets not checked (%s)" % ex)
        items = [it for it in items if not it[4].is_empty and it[4].area >= COVER_MIN_M2]
        items = [(k_,) + it[1:] for k_, it in enumerate(items)]
    if COVER_CLOSE_M > 0 and items:                       # v2.11ab (Aras 25 Nov 09:10 UTC "these should meet"): the
        try:                                              # gaps between his green pieces filled as green, under all
            gp_ = [it[4] for it in items if it[1] == "mp" and it[2] == "park"]
            if gp_:
                U_ = so_.unary_union(gp_)
                F_ = U_.buffer(COVER_CLOSE_M, join_style=2).buffer(-COVER_CLOSE_M, join_style=2).difference(U_)
                if nogo is not None:
                    F_ = F_.difference(nogo)
                if site is not None:
                    F_ = F_.intersection(site)
                fl_ = [q for q in (list(F_.geoms) if hasattr(F_, "geoms") else [F_])
                       if q.geom_type == "Polygon" and not q.is_empty and q.area >= 0.05]
                if fl_:
                    items = [(i_, k_, m_, l_, g_, b_) for i_, (_o, k_, m_, l_, g_, b_) in enumerate(
                        [(0, "mp", "park", u"masterplan covers on the ground (v1.88)", q, None) for q in fl_] + items)]
                log.append(u"ground covers (v2.11ab): %d gap(s) up to %.1f m wide between his green pieces filled as "
                           u"green (%.0f m2), under everything else" % (len(fl_), 2 * COVER_CLOSE_M,
                                                                       sum(q.area for q in fl_)))
        except Exception as ex:
            log.append(u"FLAG ground covers: gaps between the green pieces not filled (%s)" % ex)
    if not items:
        log.append(u"ground covers (v1.88): nothing to cover (no survey roads / parks, no masterplan surface pieces)")
        return
    tree = st_.STRtree([it[4] for it in items])
    xs0, ys0, xs1, ys1 = (site.bounds if site is not None else
                          (min(it[4].bounds[0] for it in items), min(it[4].bounds[1] for it in items),
                           max(it[4].bounds[2] for it in items), max(it[4].bounds[3] for it in items)))
    pieces, n_drop = [], [0, 0]

    def relief(P):
        """lowest + highest surveyed ground over piece P (outline every 2 m + inside every 2 m)"""
        zs = []
        for ring in [P.exterior] + list(P.interiors):
            C = list(ring.coords)
            for a, b in zip(C, C[1:]):
                n_ = max(1, int(math.ceil(math.hypot(b[0] - a[0], b[1] - a[1]) / 2.0)))
                zs += [gz((a[0] + (b[0] - a[0]) * k / n_, a[1] + (b[1] - a[1]) * k / n_)) for k in range(n_)]
        bx = P.bounds
        try:
            from shapely.prepared import prep as prep_
            pr = prep_(P)
        except Exception:
            pr = None
        x = math.floor(bx[0] / 2.0) * 2.0 + 1.0
        while x < bx[2]:
            y = math.floor(bx[1] / 2.0) * 2.0 + 1.0
            while y < bx[3]:
                pt = sg_.Point(x, y)
                if (pr.contains(pt) if pr else P.contains(pt)):
                    zs.append(gz((x, y)))
                y += 2.0
            x += 2.0
        zs = [z for z in zs if z is not None]
        return (min(zs), max(zs)) if zs else (None, None)

    def add(P, it, size):
        """v2.11ab: returns the area actually planned (a dropped sliver is given back to the piece under it)"""
        kept_ = []
        if P.is_empty:
            return kept_
        for Q in (list(P.geoms) if hasattr(P, "geoms") else [P]):
            if Q.geom_type != "Polygon" or Q.is_empty:
                continue
            if Q.area < COVER_MIN_M2 or 2.0 * Q.area / max(Q.length, 1e-9) < COVER_THIN_M:
                n_drop[0] += 1
                continue
            lo, hi = relief(Q)
            if lo is None:
                n_drop[1] += 1
                continue
            if it[1] != "solid" and hi - lo > COVER_RELIEF_M and size / 2.0 >= COVER_MIN_M - 1e-6:
                bx = Q.bounds
                h_ = size / 2.0
                x = math.floor(bx[0] / h_) * h_
                while x < bx[2]:
                    y = math.floor(bx[1] / h_) * h_
                    while y < bx[3]:
                        kept_ += add(Q.intersection(sg_.box(x, y, x + h_, y + h_)), it, h_)
                        y += h_
                    x += h_
                continue
            from shapely.geometry.polygon import orient as orient_
            Q = Q.simplify(0.01)
            if Q.is_empty or Q.geom_type != "Polygon" or not Q.is_valid:
                n_drop[0] += 1
                continue
            Q = orient_(Q, 1.0)
            if it[1] == "solid":
                low = it[5]
            else:
                low = lo - COVER_T.get(it[2], 0.25)
            pieces.append(dict(mat=it[2], label=it[3], poly=Q, low=low, plat=low - COVER_GAP_M, solid=it[1] == "solid",
                               top=hi))
            kept_.append(Q)
        return kept_
    B = COVER_BOX_M
    x = math.floor(xs0 / B) * B
    while x < xs1:
        y = math.floor(ys0 / B) * B
        while y < ys1:
            bx = sg_.box(x, y, x + B, y + B)
            ix = sorted(int(i) for i in tree.query(bx))
            above = None                                   # what lies above, top of his drawing first
            for i in reversed(ix):
                it = items[i]
                g = it[4].intersection(bx)
                if g.is_empty:
                    continue
                vis = g if above is None else g.difference(above)
                if not vis.is_empty and vis.area >= COVER_MIN_M2:
                    k_ = add(vis.buffer(0), it, B)       # v2.11ab: only what is planned covers the pieces under it:
                    if k_:                                # a sliver too small to build no longer leaves a hole
                        k_ = so_.unary_union(k_)          # (Aras 25 Nov 09:13 UTC road screenshot: the ground stood
                        above = k_ if above is None else above.union(k_)   # up through an empty hole in a road)
            y += B
        x += B
    try:                                                  # v2.16ab: no bare slivers between the pieces
        gv_ = _cover_leftovers(pieces, [it[4] for it in items], gz, S_, nogo, site)
        log.append(u"%sground covers (v2.16ab): %d leftover(s) too small or thin for a piece of their own and bare slit(s) "
                   u"between covered areas (%.0f m2) given to the piece beside them; %d with no piece beside them stay "
                   u"bare%s; %d bare area(s) bigger than a "
                   u"leftover%s" % (u"FLAG " if gv_[3] else u"", gv_[0], gv_[1], len(gv_[2]),
                                    (u" (%s)" % u"; ".join(u"%.1f,%.1f" % (q[0] - ox, q[1] - oy) for q in gv_[2][:6]))
                                    if gv_[2] else u"", len(gv_[3]),
                                    (u" (%s)" % u"; ".join(u"%.1f,%.1f %.0f m2" % (q[0] - ox, q[1] - oy, q[2])
                                                           for q in gv_[3][:6])) if gv_[3] else u""))
    except Exception as ex:
        log.append(u"FLAG ground covers (v2.16ab): leftovers not given to their neighbours (%s)" % ex)
    COVER_PIECES.extend(pieces)
    if not pieces:
        log.append(u"ground covers (v1.88): no piece planned")
        return
    COVER_IDX[0] = st_.STRtree([p["poly"].buffer(COVER_GAP_M, join_style="mitre") for p in pieces])
    rings = []
    for p in pieces:
        rings += [sg_.LineString(r.coords) for r in [p["poly"].exterior] + list(p["poly"].interiors)]
    COVER_IDX[1] = (st_.STRtree(rings), rings)
    # the ground heights on every outline (every COVER_EDGE_M) and COVER_OUT_M outside it where no other piece is
    V_ = []
    for p in pieces:
        if not p["solid"]:
            for r in [p["poly"].exterior] + list(p["poly"].interiors):
                V_ += list(r.coords)[:-1]
    COVER_VT[:] = [st_.STRtree([sg_.Point(v) for v in V_]) if V_ else None, V_]
    seen, pts, seqs = set(), [], []                       # v1.94: seqs = per edge, [(index in pts)] on / outside
    RIM_K, RIM_SEG, PK_ = set(), [], {}                   # v2.12: free-edge outline points, free-edge runs
    for p in pieces:
        P = p["poly"]
        for r in [P.exterior] + list(P.interiors):
            C = list(r.coords)
            for a, b in zip(C, C[1:]):
                L_ = math.hypot(b[0] - a[0], b[1] - a[1])
                if L_ < 1e-6:
                    continue
                nx, ny = (b[1] - a[1]) / L_, -(b[0] - a[0]) / L_
                on_, out_ = [], {1.0: [], -1.0: []}
                prev_ = None
                for q in _cover_stations(a, b) + [b]:     # v2.11af: the cover's own stations
                    key = (round(q[0], 2), round(q[1], 2))
                    if key not in seen:
                        seen.add(key)
                        pts.append(q)
                        on_.append(len(pts) - 1)
                        PK_[key] = len(pts) - 1
                    if COVER_RIM_M > 0:                   # v2.12: is the ground beyond this point free of pieces?
                        s0_ = 1.0 if not P.contains(sg_.Point(q[0] + nx * COVER_OUT_M, q[1] + ny * COVER_OUT_M)) \
                            else -1.0
                        o0_ = sg_.Point(q[0] + s0_ * nx * COVER_OUT_M, q[1] + s0_ * ny * COVER_OUT_M)
                        fr_ = not len(COVER_IDX[0].query(o0_, predicate="intersects"))
                        if fr_ and key not in RIM_K:
                            # v2.12: a free edge (no other piece beyond it): the ground ON the outline keeps the
                            # surveyed height and drops to the piece's bottom only COVER_RIM_M inside, under the
                            # piece (it dropped right on the outline, and a groove ran along every edge: the cover
                            # top stood a median 0.81 m over the ground vertex there, Desktop v2.11ag check)
                            RIM_K.add(key)
                            i_ = (q[0] - s0_ * nx * COVER_RIM_M, q[1] - s0_ * ny * COVER_RIM_M)
                            ki_ = (round(i_[0], 2), round(i_[1], 2))
                            if P.contains(sg_.Point(i_)) and ki_ not in seen:
                                seen.add(ki_)
                                pts.append(i_)
                        if prev_ is not None:              # the run prev_-q is free when its middle is
                            m_ = ((prev_[0] + q[0]) / 2.0, (prev_[1] + q[1]) / 2.0)
                            om_ = sg_.Point(m_[0] + s0_ * nx * COVER_OUT_M, m_[1] + s0_ * ny * COVER_OUT_M)
                            if not len(COVER_IDX[0].query(om_, predicate="intersects")):
                                RIM_SEG.append(sg_.LineString([prev_, q]))
                        prev_ = q
                    for s_ in (1.0, -1.0):                    # the side away from this piece
                        o_ = (q[0] + s_ * nx * COVER_OUT_M, q[1] + s_ * ny * COVER_OUT_M)
                        if P.contains(sg_.Point(o_)):
                            continue
                        key = (round(o_[0], 2), round(o_[1], 2))
                        if key not in seen:
                            seen.add(key)
                            pts.append(o_)
                            out_[s_].append(len(pts) - 1)
                # v2.11ab (Aras 25 Nov 09:12 UTC "fix terrain + road collisions"): the points ON the outline are all
                # kept too: they all sit at the piece's bottom, one flat height, so the straight-line thinning left
                # only the corners, and the ground between the kept points just outside on both sides of a road ran
                # straight across it at the surveyed height, through the road (the diagonal creases)
                # v2.10: the ground points just outside are all kept (every
                # COVER_EDGE_M at the surveyed height; v1.94-v2.09 thinned them, and the ground between two far-apart
                # kept points followed its own +-0.30 m tile heights, so it rose over or sank under the cover's edge)
    n_in_ = 0                                             # v2.11ab: ground points INSIDE every piece too (every
    for p in pieces:                                      # COVER_IN_M, at least 0.3 m in from its outline), so no
        P = p["poly"]                                     # ground triangle can span a piece at the surveyed height
        bx = P.bounds                                     # (Aras 25 Nov 09:17 UTC: the ground showed through a
        try:                                              # road in saw teeth)
            from shapely.prepared import prep as prep_
            pr = prep_(P.buffer(-0.3))
        except Exception:
            continue
        x = math.floor(bx[0] / COVER_IN_M) * COVER_IN_M + COVER_IN_M / 2.0
        while x < bx[2]:
            y = math.floor(bx[1] / COVER_IN_M) * COVER_IN_M + COVER_IN_M / 2.0
            while y < bx[3]:
                if pr.contains(sg_.Point(x, y)):
                    key = (round(x, 2), round(y, 2))
                    if key not in seen:
                        seen.add(key)
                        pts.append((x, y))
                        n_in_ += 1
                y += COVER_IN_M
            x += COVER_IN_M
    COVER_STAT["pts_in"] = n_in_
    COVER_RIM[:] = [st_.STRtree(RIM_SEG) if RIM_SEG else None, RIM_SEG]   # v2.12, used by cover_z_many
    zs = cover_z_many(pts, [gz(q) for q in pts])
    COVER_STAT["rim"] = len(RIM_K)
    keep_ = [True] * len(pts)                             # v1.94: drop the heights a straight run does not need
    for ix_, tol_ in seqs:
        if len(ix_) <= 2 or any(zs[i] is None for i in ix_):
            continue
        kept_ = set(id(q) for q in _keep_bends([pts[i] for i in ix_], [zs[i] for i in ix_], tol_))
        for i in ix_:
            if id(pts[i]) not in kept_:
                keep_[i] = False
    n_all_ = len(pts)
    pts = [q for q, k in zip(pts, keep_) if k]
    zs = [z for z, k in zip(zs, keep_) if k]
    COVER_STAT["pts_all"] = n_all_
    for q, z in zip(pts, zs):
        if z is not None:
            COVER_TILE_PTS.setdefault((int(q[0] // 10.0), int(q[1] // 10.0)), []).append((q[0], q[1], z))
    COVER_ON[0] = True
    by = {}
    for p in pieces:
        k = p["label"] or u"his slabs (ground under their bottom)"
        by[k] = by.get(k, 0) + 1
    COVER_STAT.update(n=len(pieces), pts=len(pts), drop=n_drop[0], noz=n_drop[1], t=time.time() - t0_)
    log.append(u"ground covers (v1.88): %d pieces with no overlap (his drawing order wins), %s; the ground lowered under "
               u"them (%d heights on and inside their outlines); %d leftovers under %.0f m2 or thinner than %.1f m and %d with no surveyed "
               u"ground not built; build-ups ASSUMED %s; %.1f s" % (
                   len(pieces), u", ".join(u"%s %d" % kv for kv in sorted(by.items())), len(pts), n_drop[0],
                   COVER_MIN_M2, COVER_THIN_M, n_drop[1],
                   u", ".join(u"%s %.2f m" % kv for kv in sorted(COVER_T.items())), time.time() - t0_))


COVER_VT = [None, []]       # v2.11af: STRtree of every cover piece corner, the corners


def _cover_stations(a, b):
    """v2.11ab/v2.11af: the height stations of the edge a->b (b left out): a, where it crosses the fixed COVER_EDGE_M
    site grid, and every corner of another piece lying on it. The cover meshes AND the ground just outside them take
    exactly these stations, so their edges run on the same line (v2.11ae: the ground took its own spacing, and its
    edge zig-zagged against the cover's: the saw teeth Aras saw along his cycle path, 25 Nov 12:30 UTC)"""
    ts_ = {0.0}
    G_ = COVER_EDGE_M
    for d_ in (0, 1):
        if abs(b[d_] - a[d_]) > 1e-9:
            lo_, hi_ = sorted((a[d_], b[d_]))
            k_ = math.floor(lo_ / G_) + 1
            while k_ * G_ < hi_:
                ts_.add(round((k_ * G_ - a[d_]) / (b[d_] - a[d_]), 9))
                k_ += 1
    L2_ = (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2
    VT_, V_ = COVER_VT
    if VT_ is not None and L2_ > 1e-6:
        sg_ = _shp()[1]
        sgm_ = sg_.LineString([a, b])
        for j_ in VT_.query(sgm_.buffer(0.01)):
            v_ = V_[int(j_)]
            t_ = ((v_[0] - a[0]) * (b[0] - a[0]) + (v_[1] - a[1]) * (b[1] - a[1])) / L2_
            if 0.0 < t_ < 1.0 and sgm_.distance(sg_.Point(v_)) <= 0.01:
                ts_.add(round(t_, 9))
    out_ = []
    for t_ in sorted(ts_):
        if 0.0 <= t_ < 1.0:
            q_ = (a[0] + (b[0] - a[0]) * t_, a[1] + (b[1] - a[1]) * t_)
            if not out_ or math.hypot(q_[0] - out_[-1][0], q_[1] - out_[-1][1]) > 0.005:
                out_.append(q_)
    return out_


def _cover_up(p):
    """v2.16aj: how far the built surface at p stands over the surveyed ground: COVER_UP of the hard ground cover
    lying there (0 on green covers, on bare ground and where his slab is the surface). Desktop check of v2.16ai,
    27 Nov 2026: a planter's bottom 4.8 cm under the top of the cover it stands on. v2.16am: None where no ground cover
    lies (there the built ground is the bare, dug ground, not the survey)"""
    if not COVER_ON[0] or not COVER_PIECES or COVER_IDX[0] is None:
        return None
    try:
        js_ = list(COVER_IDX[0].query(_shp()[1].Point(p[0], p[1]), predicate="intersects"))
    except Exception:
        return None
    ups_ = [COVER_UP.get(COVER_PIECES[int(j)]["mat"], 0.0) for j in js_ if not COVER_PIECES[int(j)]["solid"]]
    return max(ups_) if ups_ else None


def _stand(gz, c, ang, hx, hy):
    """v2.16aj: (height, fall) for a level object whose support is the rectangle 2 hx x 2 hy round c, turned ang: the
    lowest surface under it (9 points: nothing of it floats) and how far the surface falls under it; (None, 0) where
    its middle has no ground. Points off the ground do not count"""
    z0_ = gz(c)
    if z0_ is None:
        return None, 0.0
    ca, sn = math.cos(ang), math.sin(ang)
    zs = [z0_]
    for a_ in (-hx, 0.0, hx):
        for b_ in (-hy, 0.0, hy):
            if a_ or b_:
                z_ = gz((c[0] + a_ * ca - b_ * sn, c[1] + a_ * sn + b_ * ca))
                if z_ is not None:
                    zs.append(z_)
    return min(zs), max(zs) - min(zs)


def cover_z_many(qs, zs, hit=None):
    """v1.88: the ground height at points qs: under a cover piece (or on its outline) its bottom less COVER_GAP_M
    (v2.16ab: COVER_UNDER_M under the surveyed ground, where that is higher), else the given height (the lowest wins
    where pieces meet; never higher than the given height). hit (a list as long as qs) gets True where a piece that
    is not his slab lies over the point"""
    if not COVER_PIECES or COVER_IDX[0] is None or not qs:
        return list(zs)
    S_ = _shp()
    shapely, sg_ = S_[0], S_[1]
    out = list(zs)
    pts = [sg_.Point(q[0], q[1]) for q in qs]
    try:
        res = COVER_IDX[0].query(pts, predicate="intersects")
    except Exception:
        res = None
    def pl_(i, j):                                        # v2.16ab: the ground under piece j at point i
        P_ = COVER_PIECES[int(j)]
        if hit is not None and not P_["solid"]:
            hit[i] = True
        if P_["solid"] or zs[i] is None:                  # his slab (the ground goes under its bottom) / no survey
            return P_["plat"]
        return max(P_["plat"], zs[i] - COVER_UNDER_M)
    if res is not None and len(res) == 2:
        for i, j in zip(res[0], res[1]):
            i = int(i)
            pl = pl_(i, j)
            if out[i] is None or pl < out[i]:
                out[i] = pl
    else:                                                 # older query API: one point at a time
        for i, pt in enumerate(pts):
            for j in COVER_IDX[0].query(pt, predicate="intersects"):
                pl = pl_(i, j)
                if out[i] is None or pl < out[i]:
                    out[i] = pl
    if COVER_RIM[0] is not None:                          # v2.12: ON a free edge the ground keeps its height
        try:
            rr_ = COVER_RIM[0].query(pts, predicate="dwithin", distance=0.005)
            for i in set(int(i) for i in rr_[0]):
                out[i] = zs[i]
        except Exception:
            for i, pt in enumerate(pts):
                if any(COVER_RIM[1][int(j)].distance(pt) <= 0.005 for j in COVER_RIM[0].query(pt.buffer(0.005))):
                    out[i] = zs[i]
    if REED_IDX[0] is not None:                           # v2.12/v2.13: the reed beds dug under the water
        for i, q in enumerate(qs):
            out[i] = reed_dig_z(q, out[i], pts[i])
    return out


REED_DIG_D = 0.30           # v2.12: m, the bed floor stands this far under the water over it (ASSUMED, no source)
REED_DIG_MAX = 1.0          # v2.13: m, the ground in a bed is dug at most this deep; the water rises instead (ASSUMED)
REED_BLEND_M = 4.0          # v2.13 (Aras 25 Nov 17:30 UTC "the terrain around reed beds ... smooth them out"): m round a
#                             bed over which the dig fades out (smoothstep) instead of a pit edge (ASSUMED)
REED_SPLIT_M = 2.5          # v2.16ad: m, a bed area whose ground differs by more than REED_DIG_MAX is cut in halves down to this size
REED_DIG = []               # v2.13: (shapely polygon, floor z, water top z, in the river) per bed area, survey m
REED_IDX = [None]           # v2.12: STRtree of REED_DIG polygons
REED_DIG_N = [0, 0, 0.0, 0]  # v2.13: areas dug, ground points added, deepest cut (m), areas with water over the river level
REED_SPLIT_N = [0, 0]       # v2.16ad: bed areas cut in halves, areas whose water was held down to their low part


def _bed_samples(P, step=2.0):
    """v2.13: points in a bed area: its middle, a grid every step m inside, its outline corners"""
    sg_ = _shp()[1]
    c = P.representative_point()
    qs = [(c.x, c.y)]
    bx = P.bounds
    x = math.floor(bx[0] / step) * step + step / 2.0
    while x < bx[2]:
        y = math.floor(bx[1] / step) * step + step / 2.0
        while y < bx[3]:
            if P.contains(sg_.Point(x, y)):
                qs.append((x, y))
            y += step
        x += step
    for g_ in [P] if P.geom_type == "Polygon" else list(P.geoms):
        qs += [tuple(q) for q in list(g_.exterior.coords)[:-1]]
    return qs


def _reed_dig_plan(log, tin, ox, oy, rects, SP):
    """v2.12 (Aras 25 Nov 16:32 UTC "all reed beds needs to be in water"); v2.13 (17:28 UTC "wherever reed beds are we
    need to take the water inside those reed beds ... water should be above the reed beds"): his reed beds (su_bitkii,
    sazlik) joined where they touch; per bed area the water top = the shown season's river level there, raised where
    the bed lies so high that a REED_DIG_MAX dig would not reach REED_DIG_D under it (a pond held at the bed); the
    floor = water top less REED_DIG_D (the ground only lowered, at most REED_DIG_MAX, fading out over REED_BLEND_M round
    the bed); inside his river outline the river bed is not dug: the water over the bed stands REED_DIG_D over its
    highest point there when that is above the river level"""
    del REED_DIG[:]
    REED_IDX[0] = None
    REED_DIG_N[:] = [0, 0, 0.0, 0]
    S_ = _shp()
    if not S_:
        return
    sh_, sg_, st_ = S_[0], S_[1], S_[3]
    try:
        with open(os.path.join(BERGAMA_ROOT, "cached", "bergama_sections", "cuts.json"), encoding="utf-8") as f:
            CJ = json.load(f).get("cuts", {})
    except Exception:
        CJ = {}
    rings = SEL.get("river") or []
    if SITE_POLY:
        rings = [R for R in (clean(_clip_convex([tuple(q) for q in R], SITE_POLY)) for R in rings) if len(R) >= 3]
    gz = lambda p: tin.z(p[0] - ox, p[1] - oy)
    tmp_ = []
    bed = _bed_fn(rects, CJ, rings, gz, tmp_) if rings else None
    wl = _water_level_fn(rects, CJ, rings, tmp_, bed) if rings else None
    Ps = []
    for nm, R, H in SP:
        if nm not in ("su_bitkii", "sazlik") or len(H) < 3:
            continue
        Ps += _bed_polys(H, nm)                           # v2.13ab: every lobe of a self-crossing ring
    if not Ps:
        return
    U_ = sh_.unary_union(Ps)
    RV_ = sh_.unary_union([sg_.Polygon(R).buffer(0) for R in rings if len(R) >= 3]) if rings else None
    parts = []
    for g_ in getattr(U_, "geoms", [U_]):
        if RV_ is not None and not RV_.is_empty:
            for x_ in getattr(g_.difference(RV_), "geoms", [g_.difference(RV_)]):
                parts.append((x_, False))
            for x_ in getattr(g_.intersection(RV_), "geoms", [g_.intersection(RV_)]):
                parts.append((x_, True))
        else:
            parts.append((g_, False))
    # v2.16ad (Desktop check of v2.16ac, 27 Nov 2026: 4,638 reed clumps over 3 m, the tallest 13.7 m, their tops on ONE
    # level 75.13 m while their feet followed the bed 10 m lower: one water level per joined bed area, taken from the
    # area's HIGHEST ground, so an area reaching from the river up a wall or bank held its water at the top): an area
    # whose ground differs by more than REED_DIG_MAX is cut in halves (down to REED_SPLIT_M), each part with its own
    # level, and a part's water is taken from its low part: never more than REED_DIG_MAX + REED_DIG_D over its lowest
    # ground unless the river itself stands higher (the high points of such a part stay dry)
    REED_SPLIT_N[:] = [0, 0]
    zc_ = {}

    def zs_(P, zf):
        out_ = []
        for q in _bed_samples(P):
            k_ = (round(q[0], 3), round(q[1], 3), zf is gz)
            if k_ not in zc_:
                zc_[k_] = zf(q)
            if zc_[k_] is not None:
                out_.append(zc_[k_])
        return out_
    parts2, todo = [], list(parts)
    while todo:
        P, inr_ = todo.pop()
        if P.is_empty:
            continue
        if P.geom_type != "Polygon":
            todo += [(x_, inr_) for x_ in getattr(P, "geoms", []) if x_.geom_type == "Polygon"]
            continue
        bx = P.bounds
        if max(bx[2] - bx[0], bx[3] - bx[1]) > REED_SPLIT_M and P.area >= 0.05:
            zf_ = bed if (inr_ and bed is not None) else gz
            g_ = zs_(P, zf_)
            if g_ and max(g_) - min(g_) > REED_DIG_MAX:
                best_ = None                              # cut across the side that leaves the flatter halves
                for ax_ in (0, 1):
                    if bx[2 + ax_] - bx[ax_] <= REED_SPLIT_M:
                        continue
                    m_ = (bx[ax_] + bx[2 + ax_]) / 2.0
                    if ax_ == 0:
                        hv_ = (sg_.box(bx[0] - 1.0, bx[1] - 1.0, m_, bx[3] + 1.0), sg_.box(m_, bx[1] - 1.0, bx[2] + 1.0, bx[3] + 1.0))
                    else:
                        hv_ = (sg_.box(bx[0] - 1.0, bx[1] - 1.0, bx[2] + 1.0, m_), sg_.box(bx[0] - 1.0, m_, bx[2] + 1.0, bx[3] + 1.0))
                    hp_ = [P.intersection(h_) for h_ in hv_]
                    sp_ = []
                    for h_ in hp_:
                        for x_ in (getattr(h_, "geoms", None) or [h_]):
                            if x_.geom_type == "Polygon" and not x_.is_empty:
                                gh_ = zs_(x_, zf_)
                                sp_.append((max(gh_) - min(gh_)) if gh_ else 0.0)
                    if sp_ and (best_ is None or (max(sp_), sum(sp_)) < (best_[0] - 1e-6, best_[1])):
                        best_ = (max(sp_), sum(sp_), min(sp_), hp_)
                if best_ is not None and best_[2] < max(g_) - min(g_) - 1e-6:   # a cut that leaves no half flatter is no use
                    todo += [(h_, inr_) for h_ in best_[3]]
                    REED_SPLIT_N[0] += 1
                    continue
        parts2.append((P, inr_))
    for P, inr_ in parts2:
        if P.is_empty or P.geom_type != "Polygon" or P.area < 0.05:
            continue
        zf = bed if (inr_ and bed is not None) else gz
        g_ = zs_(P, zf)
        if not g_ and zf is not gz:                       # v2.13aa: no river bed height known there (Desktop v2.13:
            g_ = zs_(P, gz)                               # those beds were left out and stayed dry)
        if not g_:
            continue
        c = P.representative_point()
        lv = wl(c.x, c.y) if wl is not None else None
        gh_ = min(max(g_), min(g_) + REED_DIG_MAX)        # v2.16ad: the water from the part's low ground
        REED_SPLIT_N[1] += 1 if gh_ < max(g_) - 1e-6 else 0
        if inr_:                                          # the river bed mesh is not dug
            wt = max(lv if lv is not None else -1e9, gh_ + REED_DIG_D)
        else:
            wt = max(lv if lv is not None else -1e9, gh_ - REED_DIG_MAX + REED_DIG_D)
        if lv is None or wt > lv + 0.01:
            REED_DIG_N[3] += 1
        REED_DIG.append((P, wt - REED_DIG_D, wt, inr_))
    if REED_DIG:
        REED_IDX[0] = st_.STRtree([d[0] for d in REED_DIG])


def reed_dig_z(q, z, pt=None):
    """v2.13: the ground height at q after the reed bed digging: inside a bed min(z, max(floor, z - REED_DIG_MAX)), round
    it the same dig fading out (smoothstep) over REED_BLEND_M; never raised; the river bed inside his outline untouched"""
    if REED_IDX[0] is None or z is None:
        return z
    pt = pt if pt is not None else _shp()[1].Point(q[0], q[1])
    out = z
    try:
        js_ = REED_IDX[0].query(pt, predicate="dwithin", distance=REED_BLEND_M)
    except Exception:
        js_ = REED_IDX[0].query(pt.buffer(REED_BLEND_M))
    for j in js_:
        P, t_, _wt, inr_ = REED_DIG[int(j)]
        if inr_:
            continue
        dig = z - max(t_, z - REED_DIG_MAX)
        if dig <= 0.0:
            continue
        d_ = P.distance(pt)
        if d_ >= REED_BLEND_M:
            continue
        u_ = 1.0 - d_ / REED_BLEND_M
        f_ = u_ * u_ * (3.0 - 2.0 * u_)
        z2_ = z - dig * f_
        if d_ > 0.0 or not P.contains(pt):                # outside the bed (and on its outline) never below its water (no dry dip and
            z2_ = max(z2_, min(z, _wt))                   # no water edge standing over the ground)
        out = min(out, z2_)
    return out


def reed_water(q):
    """v2.13: the water top over the reed bed at q (None outside every bed)"""
    if REED_IDX[0] is None:
        return None
    pt = _shp()[1].Point(q[0], q[1])
    w_ = [REED_DIG[int(j)][2] for j in REED_IDX[0].query(pt, predicate="intersects")]
    return max(w_) if w_ else None


def _reed_dig_pts(gz):
    """v2.12/v2.13: ground heights inside every reed bed (every 2 m, its middle) and in two rings round it (the fade),
    at the dug level, for the ground tiles"""
    n_ = 0
    for P, t_, _wt, inr_ in REED_DIG:
        if inr_:
            continue
        qs = _bed_samples(P)
        for f_ in (0.35, 0.7):                            # the fade rings (smooth slope down into the bed)
            try:
                for g_ in getattr(P.buffer(REED_BLEND_M * f_, resolution=4), "geoms",
                                  [P.buffer(REED_BLEND_M * f_, resolution=4)]):
                    ln_ = g_.exterior
                    k_ = max(4, int(ln_.length / 2.0))
                    qs += [tuple(ln_.interpolate(i_ / float(k_), normalized=True).coords[0]) for i_ in range(k_)]
            except Exception:
                pass
        dug_ = False
        for q in qs:
            z = gz(q)
            if z is None:
                continue
            z2 = reed_dig_z(q, z)
            if z2 < z - 0.001:
                REED_DIG_N[2] = max(REED_DIG_N[2], z - z2)
                dug_ = True
            COVER_TILE_PTS.setdefault((int(q[0] // 10.0), int(q[1] // 10.0)), []).append((q[0], q[1], z2))
            n_ += 1
        REED_DIG_N[0] += 1 if dug_ else 0
    REED_DIG_N[1] = n_


def cover_edge_ts(a, b):
    """v1.88: where a tile edge a-b crosses a piece outline: params t (0..1) at the crossing and COVER_OUT_M each side"""
    if not COVER_ON[0] or COVER_IDX[1] is None:
        return []
    sg_ = _shp()[1]
    L_ = math.hypot(b[0] - a[0], b[1] - a[1])
    if L_ < 1e-6:
        return []
    seg = sg_.LineString([a, b])
    tr, rings = COVER_IDX[1]
    ts = []
    for j in tr.query(seg):
        x_ = seg.intersection(rings[int(j)])
        for g in (list(x_.geoms) if hasattr(x_, "geoms") else [x_]):
            if g.is_empty:
                continue
            for c in (list(g.coords) if g.geom_type in ("Point", "LineString") else []):
                t = ((c[0] - a[0]) * (b[0] - a[0]) + (c[1] - a[1]) * (b[1] - a[1])) / (L_ * L_)
                for d in (-COVER_OUT_M / L_, 0.0, COVER_OUT_M / L_):
                    if 0.0 < t + d < 1.0:
                        ts.append(round(t + d, 6))
    return ts


def cover_tile_pts(Pc, x0, y0, x1, y1):
    """v1.88: the outline heights inside one ground tile, at least 0.3 m from its edge"""
    out = []
    cand = [v for i in range(int(x0 // 10.0), int(x1 // 10.0) + 1) for j in range(int(y0 // 10.0), int(y1 // 10.0) + 1)
            for v in COVER_TILE_PTS.get((i, j), ())]
    for x, y, z in cand:
        if x0 < x < x1 and y0 < y < y1 and _inpoly((x, y), Pc) and \
                min(_seg_d((x, y), a_, b_) for a_, b_ in zip(Pc, Pc[1:] + Pc[:1])) >= 0.3:
            out.append((x, y, z))
    return out


COV_BAD = []             # v2.12: the refused cover pieces, for the log
COV_RETRY = {}           # v2.14ag: refused cover pieces made again, by the retry step
COVER_SLIM = [0, 0, 0]                                # v1.93: outline points kept, inner points left out; v2.13aa: finer grid


def _keep_bends(E, Z, tol=None):
    """v1.93: the points of one straight edge E (with heights Z) that the shape needs: both ends, and those where the
    height leaves the straight line between kept points by more than tol (Douglas-Peucker along the edge)"""
    tol = COVER_TOL_M if tol is None else tol
    if len(E) <= 2 or any(z is None for z in Z):
        return list(E)
    keep = {0, len(E) - 1}
    st = [(0, len(E) - 1)]
    while st:
        i, j = st.pop()
        best, bk = tol, None
        for k in range(i + 1, j):
            zl = Z[i] + (Z[j] - Z[i]) * (k - i) / float(j - i)
            if abs(Z[k] - zl) > best:
                best, bk = abs(Z[k] - zl), k
        if bk is not None:
            keep.add(bk)
            st += [(i, bk), (bk, j)]
    return [E[k] for k in sorted(keep)]


def _edge_keep(C, Z, rev):
    """v1.95: keep-flags for the points C (heights Z) of one straight ground-tile edge, ends included: a point is kept
    where the height leaves the straight line by more than GROUND_EDGE_TOL_M. The neighbouring tile walks the same
    edge the other way, so the test always runs in one fixed direction (rev) and both tiles keep the same points"""
    n = len(C)
    if n <= 2 or any(z is None for z in Z):
        return [True] * n
    o = list(range(n))[::-1] if rev else list(range(n))
    kept = set(_keep_bends(o, [Z[i] for i in o], GROUND_EDGE_TOL_M))
    return [i in kept for i in range(n)]


def _plane3(P):
    """v1.93: least-squares plane z = a x + b y + c through points (x, y, z), or None"""
    if len(P) < 3:
        return None
    mx = sum(p[0] for p in P) / len(P)
    my = sum(p[1] for p in P) / len(P)
    mz = sum(p[2] for p in P) / len(P)
    sxx = sum((p[0] - mx) ** 2 for p in P)
    syy = sum((p[1] - my) ** 2 for p in P)
    sxy = sum((p[0] - mx) * (p[1] - my) for p in P)
    sxz = sum((p[0] - mx) * (p[2] - mz) for p in P)
    syz = sum((p[1] - my) * (p[2] - mz) for p in P)
    det = sxx * syy - sxy * sxy
    if abs(det) < 1e-9:
        return None
    a = (sxz * syy - syz * sxy) / det
    b = (syz * sxx - sxz * sxy) / det
    return (a, b, mz - a * mx - b * my)


def _plane_z(pl, x, y):
    return pl[0] * x + pl[1] * y + pl[2]


def build_covers(ac, miss, log, xy, z0, tin, ox, oy):
    """v1.88: one Mesh body per cover piece: top = the surveyed ground, flat bottom COVER_T under its lowest point"""
    made = []
    if not COVER_ON[0] or "CreateMeshes" in miss:
        return made
    sg_ = _shp()[1]
    by = {}
    for p in COVER_PIECES:
        if p["solid"]:
            continue
        up_ = COVER_UP.get(p["mat"], 0.0)                 # v2.11af: hard surfaces stand COVER_UP above the ground
        gz = lambda q, up_=up_: (lambda z_: None if z_ is None else z_ + up_)(tin.z(q[0] - ox, q[1] - oy))
        P, low = p["poly"], p["low"]

        def ring_(r):
            """v2.11af: the stations shared with the neighbours and the ground (_cover_stations)"""
            C = list(r.coords)[:-1]
            out_ = []
            for a, b in zip(C, C[1:] + C[:1]):
                out_ += _cover_stations(a, b)
            return out_
        Ex = ring_(P.exterior)
        zs = [gz(q) for q in Ex]
        if any(z is None for z in zs):
            zf = min([z for z in zs if z is not None] or [low + COVER_T.get(p["mat"], 0.25)])
            zs = [z if z is not None else zf for z in zs]
        d_ = dict(level=round(low - z0, 3), skirtType=TOWN_SKIRT, skirtLevel=COVER_GAP_M / 2.0, ridges="AllSmooth",
                  polygonCoordinates=[dict(xy(q), z=round(z - low, 3)) for q, z in zip(Ex, zs)], _mat=p["mat"])
        hs = []
        for r in P.interiors:
            H = ring_(r)
            hz = [gz(q) for q in H]
            if any(z is None for z in hz):
                continue
            hs.append({"polygonCoordinates": [dict(xy(q), z=round(z - low, 3)) for q, z in zip(H, hz)]})
        if hs:
            d_["holes"] = hs
        sub = []
        bx = P.bounds
        bd = P.boundary
        pl_ = _plane3([(q[0], q[1], z) for q, z in zip(Ex, zs)])   # v1.93: one plane through the outline heights
        for st_m, in_m in ((COVER_IN_M, 0.3), (1.0, 0.15), (0.5, 0.1)):   # v2.13aa: a narrow strip the 2 m grid
            x = math.floor(bx[0] / st_m) * st_m + st_m / 2.0          # misses gets a 1 m, then a 0.5 m grid (1,784
            while x < bx[2]:                                           # of 5,016 pieces were outline-only in v2.13)
                y = math.floor(bx[1] / st_m) * st_m + st_m / 2.0
                while y < bx[3]:
                    pt = sg_.Point(x, y)
                    if P.contains(pt) and bd.distance(pt) >= in_m:
                        z = gz((x, y))
                        if z is not None:
                            sub.append(({"coordinates": [dict(xy((x, y)), z=round(z - low, 3))]}, (x, y, z)))
                    y += st_m
                x += st_m
            if sub or P.area < 4.0:
                break
            if st_m == COVER_IN_M:
                COVER_SLIM[2] += 1
        if sub and pl_ is not None and all(abs(_plane_z(pl_, v[0], v[1]) - v[2]) <= COVER_TOL_M for _s, v in sub) and \
                all(abs(_plane_z(pl_, q[0], q[1]) - z) <= COVER_TOL_M for q, z in zip(Ex, zs)):
            COVER_SLIM[1] += len(sub)                     # v1.93: a flat piece needs no inner heights
            sub = []
        if sub:
            d_["sublines"] = [s_ for s_, _v in sub]
        COVER_SLIM[0] += len(Ex)
        by.setdefault(p["label"], []).append(d_)
    n_ok = n_bad = n_other = 0
    for lab, ds in sorted(by.items()):
        g_ = ac.create("CreateMeshes", "meshesData", ds, lab)
        drop_ = getattr(ac, "last_drop", set())           # v2.11ab: built in the other file, not refused
        n_other += len(drop_)
        bad = [d for i_, (d, g) in enumerate(zip(ds, g_)) if not g and i_ not in drop_]
        made += [g for g in g_ if g]
        n_ok += sum(1 for g in g_ if g)
        if bad:                                           # again with the outline and holes only
            for d in bad:
                if len(MESH_DUMP) < 120:                  # v2.16ac: what was refused, as sent, for a test in Archicad
                    MESH_DUMP.append(dict(kind=lab, scope=SCOPE[0], mesh=_mesh_as_sent(d)))
                d.pop("sublines", None)
            g2 = ac.create("CreateMeshes", "meshesData", bad, lab)
            g2 = list(g2) + [None] * (len(bad) - len(g2))
            for k2_, (d, g) in enumerate(zip(bad, g2)):   # v2.14ag: then as the refused ground tiles (v2.13ae): the
                if g:                                     # outline (and hole) points 3 cm or closer merged, then only
                    continue                              # where they turn, then without its holes
                pc0_ = d.get("polygonCoordinates", [])
                hs0_ = d.get("holes") or []
                pcc_ = _outline_clean(pc0_)
                pct_ = _outline_turns(pcc_)
                hsc_ = [dict(h_, polygonCoordinates=_outline_clean(h_["polygonCoordinates"])) for h_ in hs0_]
                hsc_ = [h_ for h_ in hsc_ if len(h_["polygonCoordinates"]) >= 3]
                hst_ = [dict(h_, polygonCoordinates=_outline_turns(h_["polygonCoordinates"])) for h_ in hsc_]
                hst_ = [h_ for h_ in hst_ if len(h_["polygonCoordinates"]) >= 3]
                for pc_t, hs_t, why_ in ((pcc_, hsc_, u"outline points merged"), (pct_, hst_, u"outline corners only"),
                                         (pct_, [], u"outline corners, no holes")):
                    if len(pc_t) < 3 or (why_.endswith(u"no holes") and not hs0_):
                        continue
                    d3_ = dict(d, polygonCoordinates=pc_t)
                    d3_.pop("holes", None)
                    if hs_t:
                        d3_["holes"] = hs_t
                    g3_ = ac.create("CreateMeshes", "meshesData", [d3_], u"%s, %s" % (lab, why_))
                    if g3_ and g3_[0]:
                        g2[k2_] = g3_[0]
                        COV_RETRY[why_] = COV_RETRY.get(why_, 0) + 1
                        break
            made += [g for g in g2 if g]
            n_ok += sum(1 for g in g2 if g)
            n_bad += sum(1 for g in g2 if not g)
            for d, g in zip(bad, g2):                     # v2.12: where, for the next check
                if not g and len(COV_BAD) < 12:
                    xs_ = [c["x"] for c in d.get("polygonCoordinates", [])]
                    ys_ = [c["y"] for c in d.get("polygonCoordinates", [])]
                    if xs_:
                        COV_BAD.append(u"%s at %.1f,%.1f (%.1f x %.1f m, %d points)" % (
                            lab, (min(xs_) + max(xs_)) / 2, (min(ys_) + max(ys_)) / 2, max(xs_) - min(xs_),
                            max(ys_) - min(ys_), len(xs_)))
    if MESH_DUMP:                                         # v2.16ac
        try:
            fn_ = os.path.join(BERGAMA_ROOT, "cached", "bergama_refused_first_%s.json" % (SCOPE[0] or "site"))
            with open(fn_, "w", encoding="utf-8") as f_:
                json.dump(MESH_DUMP, f_)
            log.append(u"meshes (v2.16ac): %d ground tile(s) / cover piece(s) refused on their first try written as sent "
                       u"to %s" % (len(MESH_DUMP), fn_))
        except Exception as ex:
            log.append(u"FLAG first-refused meshes not written (%s)" % ex)
    if COV_RETRY:
        log.append(u"ground covers (v2.14ag): refused pieces made again: " + u", ".join(
            u"%d by %s" % (n_, k_) for k_, n_ in sorted(COV_RETRY.items())))
    if COV_BAD:
        log.append(u"ground covers (v2.12): refused pieces (model x,y): " + u"; ".join(COV_BAD))
    log.append(u"ground covers (v1.93, 3D speed): %d outline height points kept (only where the ground bends more than "
               u"%.0f cm), %d inner height points left out (pieces within %.0f cm of one plane)" % (
                   COVER_SLIM[0], 100 * COVER_TOL_M, COVER_SLIM[1], 100 * COVER_TOL_M))
    log.append(u"ground covers (v2.13aa): %d narrow piece(s) the 2 m grid missed got inner heights from a 1 m / 0.5 m "
               u"grid" % COVER_SLIM[2])
    log.append(u"ground covers (v1.88): %d Mesh bodies made (top = the surveyed ground, bottom %s under its lowest "
               u"point, no solid element operation); %d built in the other file of the split%s" % (
                   n_ok, u"/".join(u"%.2f" % v for v in sorted(set(COVER_T.values()))), n_other,
                   (u"; FLAG %d refused by Archicad even without inner heights: the lowered ground shows there" % n_bad)
                   if n_bad else u""))
    return made


MORPH_WALLS = True        # v2.10: survey walls outside the working area, away from the section lines, as Morphs
MORPH_SEC_M = 5.0         # m: a wall run closer than this to a section line stays a native Wall (ASSUMED)
MORPH_LINE = True        # v2.12: a survey wall line built as Morphs is ONE Morph, mitred at its bends
MORPH_STEP_M = 2.0        # m: the Morph wall's top and foot follow the ground at points this far apart


def _morph_ok(a, b, rects):
    """v2.10: True when a survey wall run (survey m) lies outside his working area and no section line comes within
    MORPH_SEC_M of it (the master's sections then never cut a Morph)"""
    if not MORPH_WALLS or SCOPE[0] == "proposal" or not WORK_RINGS:
        return False
    m_ = ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
    if any(_inpoly(q, R) for q in (a, b, m_) for R in WORK_RINGS):
        return False
    for _nm, A, B, Ln, u, n in rects:
        if min(_seg_d(a, A, B), _seg_d(b, A, B), _seg_d(A, a, b), _seg_d(B, a, b)) < MORPH_SEC_M:
            return False
        den = (b[0] - a[0]) * (B[1] - A[1]) - (b[1] - a[1]) * (B[0] - A[0])
        if abs(den) > 1e-9:                               # the two lines cross
            t_ = ((A[0] - a[0]) * (B[1] - A[1]) - (A[1] - a[1]) * (B[0] - A[0])) / den
            s_ = ((A[0] - a[0]) * (b[1] - a[1]) - (A[1] - a[1]) * (b[0] - a[0])) / den
            if 0.0 <= t_ <= 1.0 and 0.0 <= s_ <= 1.0:
                return False
    return True


def _wall_morph(a, b, h, t, gz, xy, z0):
    """v2.10: one survey wall run a -> b (survey m) as a Morph body: t thick, its top h over the ground and its foot
    0.3 m under it at every MORPH_STEP_M (planar faces, closed solid); None when the ground is unknown"""
    L_ = math.hypot(b[0] - a[0], b[1] - a[1])
    u = ((b[0] - a[0]) / L_, (b[1] - a[1]) / L_)
    nx, ny = -u[1] * t / 2.0, u[0] * t / 2.0
    k_n = max(1, int(math.ceil(L_ / MORPH_STEP_M)))
    o_ = xy(a)
    V, F = [], []
    for i in range(k_n + 1):
        q = (a[0] + (b[0] - a[0]) * i / k_n, a[1] + (b[1] - a[1]) * i / k_n)
        g = gz(q)
        if g is None:
            return None
        c_ = xy(q)
        x_, y_ = c_["x"] - o_["x"], c_["y"] - o_["y"]
        lo, hi = round(g - 0.3 - z0, 3), round(g + h - z0, 3)
        V += [dict(x=round(x_ + nx, 4), y=round(y_ + ny, 4), z=lo), dict(x=round(x_ - nx, 4), y=round(y_ - ny, 4), z=lo),
              dict(x=round(x_ - nx, 4), y=round(y_ - ny, 4), z=hi), dict(x=round(x_ + nx, 4), y=round(y_ + ny, 4), z=hi)]
    for i in range(k_n):                                  # LB, RB, RT, LT = 4i .. 4i + 3; L = the left (+n) side
        LB, RB, RT, LT = 4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3
        LB2, RB2, RT2, LT2 = LB + 4, RB + 4, RT + 4, LT + 4
        F += [[LB, LT, LT2, LB2], [RB, RB2, RT2, RT], [LT, RT, RT2, LT2], [LB, LB2, RB2, RB]]
    e = 4 * k_n
    F += [[0, 1, 2, 3], [e, e + 3, e + 2, e + 1]]          # end caps (counter-clockwise from outside)
    return dict(basePoint=dict(o_, z=0.0), body=dict(bodyType="Solid", vertices=V,
                                                     polygons=[dict(vertexIds=f_) for f_ in F]))


def _wall_morph_line(P, h, t, gz, xy, z0):
    """v2.12 (Aras 25 Nov 16:31 UTC "still these walls and their connections are fucked up": one Morph per straight run
    met the next run with square ends, and its top stepped at every MORPH_STEP_M): one Morph for the whole survey line
    P (survey m): t thick about the line, mitred at every bend (the mitre at most 2 x t/2 long), its top h over the
    ground and its foot 0.3 m under the lowest ground along it, at every bend and every MORPH_STEP_M between; None when
    the ground is unknown somewhere"""
    P = [tuple(q) for i, q in enumerate(P) if i == 0 or math.hypot(q[0] - P[i - 1][0], q[1] - P[i - 1][1]) >= 0.05]
    if len(P) < 2:
        return None
    U = []
    for a, b in zip(P, P[1:]):
        L_ = math.hypot(b[0] - a[0], b[1] - a[1])
        U.append(((b[0] - a[0]) / L_, (b[1] - a[1]) / L_, L_))
    st_ = []                                              # (point, offset vector to the left face)
    for i, (a, b) in enumerate(zip(P, P[1:])):
        ux, uy, L_ = U[i]
        k_n = max(1, int(math.ceil(L_ / MORPH_STEP_M)))
        for k in range(k_n):
            q = (a[0] + (b[0] - a[0]) * k / k_n, a[1] + (b[1] - a[1]) * k / k_n)
            if k == 0 and i > 0:                          # a bend: the mitre of the two runs
                px_, py_ = -U[i - 1][1], U[i - 1][0]
                nx_, ny_ = -uy, ux
                mx_, my_ = px_ + nx_, py_ + ny_
                ml_ = math.hypot(mx_, my_)
                if ml_ < 1e-6:
                    mx_, my_, ml_ = nx_, ny_, 1.0
                cos_ = (mx_ * nx_ + my_ * ny_) / ml_
                f_ = min(2.0, 1.0 / max(cos_, 0.5)) * t / 2.0
                st_.append((q, (mx_ / ml_ * f_, my_ / ml_ * f_)))
            else:
                st_.append((q, (-uy * t / 2.0, ux * t / 2.0)))
    st_.append((P[-1], (-U[-1][1] * t / 2.0, U[-1][0] * t / 2.0)))
    gs_ = [gz(q) for q, _o in st_]
    if any(g is None for g in gs_):
        return None
    lo = round(min(gs_) - 0.3 - z0, 3)
    o_ = xy(P[0])
    V, F = [], []
    for (q, (nx, ny)), g in zip(st_, gs_):
        c_ = xy(q)
        x_, y_ = c_["x"] - o_["x"], c_["y"] - o_["y"]
        hi = round(g + h - z0, 3)
        V += [dict(x=round(x_ + nx, 4), y=round(y_ + ny, 4), z=lo), dict(x=round(x_ - nx, 4), y=round(y_ - ny, 4), z=lo),
              dict(x=round(x_ - nx, 4), y=round(y_ - ny, 4), z=hi), dict(x=round(x_ + nx, 4), y=round(y_ + ny, 4), z=hi)]
    k_n = len(st_) - 1
    for i in range(k_n):                                  # LB, RB, RT, LT = 4i .. 4i + 3; L = the left (+n) side
        LB, RB, RT, LT = 4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3
        LB2, RB2, RT2, LT2 = LB + 4, RB + 4, RT + 4, LT + 4
        F += [[LB, LT, LT2, LB2], [RB, RB2, RT2, RT], [LT, RT, RT2, LT2], [LB, LB2, RB2, RB]]
    e = 4 * k_n
    F += [[0, 1, 2, 3], [e, e + 3, e + 2, e + 1]]          # end caps (counter-clockwise from outside)
    return dict(basePoint=dict(o_, z=0.0), body=dict(bodyType="Solid", vertices=V,
                                                     polygons=[dict(vertexIds=f_) for f_ in F]))


MORPH_UNION = True       # v2.13: see _wall_morph_union


def _wall_morph_union(lines, gz, xy, z0, log):
    """v2.13 (Aras 25 Nov 17:37 UTC: walls not joining "is like millionth time ... it needs a proper fix"): the joints
    are no longer made line by line: every Morph wall line becomes its plan strip (t wide about the line, mitred bends,
    an end that touches another line run on by t/2 into it), the strips that touch are joined into one plan outline
    (corners, T-junctions and crossings close by construction), and each joined outline is ONE Morph: a flat foot 0.3 m
    under its lowest ground, its top h over the ground at every corner and every MORPH_STEP_M along its edges (top
    triangulated inside the outline). Returns (morph data, lines left to the one-per-line way)"""
    m_ = _shp()
    import shapely as shp_
    if m_ is None or not hasattr(shp_, "constrained_delaunay_triangles"):
        log.append(u"FLAG survey walls (v2.13): shapely 2.1+ (constrained_delaunay_triangles) not found: one Morph per line")
        return [], list(lines)
    sh_, sg_ = m_[0], m_[1]
    from shapely.geometry.polygon import orient as orient_
    groups = {}
    for P, h, t, mat in lines:
        groups.setdefault((round(h, 3), round(t, 3), mat), []).append(P)
    out, left, n_in, n_body = [], [], 0, 0
    for (h, t, mat), Ps in groups.items():
        Ls = [sg_.LineString(P) for P in Ps if len(P) >= 2]
        Ls = [L for L in Ls if L.length >= 0.05]
        if not Ls:
            continue
        tr_ = m_[3].STRtree(Ls)
        strips = []
        for k, L in enumerate(Ls):
            cs = list(L.coords)
            for e_ in (0, -1):                            # an end on another line runs on by t/2 into it
                q = sg_.Point(cs[e_])
                if any(int(j) != k and Ls[int(j)].distance(q) <= t for j in tr_.query(q.buffer(t))):
                    a_, b_ = (cs[1], cs[0]) if e_ == 0 else (cs[-2], cs[-1])
                    d_ = math.hypot(b_[0] - a_[0], b_[1] - a_[1]) or 1.0
                    cs[e_] = (b_[0] + (b_[0] - a_[0]) / d_ * t / 2.0, b_[1] + (b_[1] - a_[1]) / d_ * t / 2.0)
            strips.append(sg_.LineString(cs).buffer(t / 2.0, cap_style="flat", join_style="mitre", mitre_limit=2.0))
        U = sh_.unary_union(strips)
        for g in getattr(U, "geoms", [U]):
            if g.geom_type != "Polygon" or g.area < 0.05:
                continue
            g = orient_(sh_.segmentize(g.simplify(0.01), MORPH_STEP_M), 1.0)
            n_in += 1
            try:
                rings = [list(g.exterior.coords)[:-1]] + [list(r_.coords)[:-1] for r_ in g.interiors]
                idx, V2 = {}, []
                for R in rings:
                    for q in R:
                        k_ = (round(q[0], 4), round(q[1], 4))
                        if k_ not in idx:
                            idx[k_] = len(V2)
                            V2.append(k_)
                gs = [gz(q) for q in V2]
                if any(z is None for z in gs):
                    raise ValueError("ground unknown")
                n_ = len(V2)
                lo = round(min(gs) - 0.3 - z0, 3)
                o_ = xy(V2[0])
                V = []
                for q in V2:                              # bottom 0..n-1
                    c_ = xy(q)
                    V.append(dict(x=round(c_["x"] - o_["x"], 4), y=round(c_["y"] - o_["y"], 4), z=lo))
                for q, z in zip(V2, gs):                  # top n..2n-1
                    c_ = xy(q)
                    V.append(dict(x=round(c_["x"] - o_["x"], 4), y=round(c_["y"] - o_["y"], 4),
                                  z=round(z + h - z0, 3)))
                F = []
                for R in rings:                           # sides: outward (exterior CCW, holes CW)
                    for a, b in zip(R, R[1:] + R[:1]):
                        ia, ib = idx[(round(a[0], 4), round(a[1], 4))], idx[(round(b[0], 4), round(b[1], 4))]
                        if ia != ib:
                            F.append([ia, ib, n_ + ib, n_ + ia])
                T = shp_.constrained_delaunay_triangles(g)
                nt_ = 0
                for tri in getattr(T, "geoms", [T]):
                    cs = list(tri.exterior.coords)[:3]
                    ks = [idx.get((round(q[0], 4), round(q[1], 4))) for q in cs]
                    if any(k_ is None for k_ in ks):
                        raise ValueError("a triangle corner off the outline")
                    ar_ = (cs[1][0] - cs[0][0]) * (cs[2][1] - cs[0][1]) - (cs[2][0] - cs[0][0]) * (cs[1][1] - cs[0][1])
                    if abs(ar_) < 1e-9:
                        continue
                    if ar_ < 0:
                        ks = [ks[0], ks[2], ks[1]]
                    F.append([n_ + k_ for k_ in ks])     # top, counter-clockwise from above
                    F.append([ks[0], ks[2], ks[1]])       # bottom, counter-clockwise from below
                    nt_ += 1
                if not nt_:
                    raise ValueError("no top triangles")
                # VALIDATE: every edge used twice (closed solid)
                E = {}
                for f_ in F:
                    for a_, b_ in zip(f_, f_[1:] + f_[:1]):
                        E[(a_, b_)] = E.get((a_, b_), 0) + 1
                if any(E.get((b_, a_), 0) != c_ for (a_, b_), c_ in E.items()):
                    raise ValueError("not a closed body")
                out.append(dict(basePoint=dict(o_, z=0.0), _mat=mat, body=dict(
                    bodyType="Solid", vertices=V, polygons=[dict(vertexIds=f_) for f_ in F])))
                n_body += 1
            except Exception:
                for P in Ps:                              # this network: one Morph per line instead
                    if sg_.LineString(P).intersects(g):
                        left.append((P, h, t, mat))
    log.append(u"survey walls (v2.13): %d Morph wall line(s) joined into %d plan outline(s) (every corner, T-junction "
               u"and crossing closed by the join), each one Morph with its top following the ground; %d outline(s) "
               u"left to one Morph per line (%d lines)" % (len(lines), n_body, n_in - n_body, len(left)))
    return out, left


def build_town(ac, miss, log, xy, z0, tin, ox, oy, rects, inside):
    """v1.30: the street region (one region with the town blocks as holes) and the parks as slabs per cell that the
    terrain shapes, kerbs and walls from the survey lines as Walls; only inside the cut rectangles (where the terrain is)"""
    made = []
    del TOWN_OPS[:]
    M = read_json(MB_FILE, "MapBase", log)
    if not M:
        log.append(u"FLAG town ground: MapBase cache missing: no roads built")
        return made
    gz = lambda p: _zup(p, tin, ox, oy)                   # v1.83: over the ground as built, whichever way it folds
    inr = lambda p: any(inside(p, r) for r in rects)
    allc = [(A[0] + n[0] * d + u[0] * s, A[1] + n[1] * d + u[1] * s)
            for _, A, B, Ln, u, n in rects for d in (-SIDE_M, BACK_M) for s in (0.0, Ln)]
    X0, Y0 = min(q[0] for q in allc), min(q[1] for q in allc)
    X1, Y1 = max(q[0] for q in allc), max(q[1] for q in allc)
    if WHOLE_SITE and SITE_BOX:                           # v1.42: the whole survey extent
        X0, Y0, X1, Y1 = SITE_BOX

    def near(R):
        return not (max(q[0] for q in R) < X0 or min(q[0] for q in R) > X1 or max(q[1] for q in R) < Y0 or
                    min(q[1] for q in R) > Y1)
    polys = M.get("polys") or {}
    st = [[tuple(q[:2]) for q in R] for R in (polys.get("street_net") or []) if len(R) >= 3]
    st = [R for R in st if near(R)]
    pk = [[tuple(q[:2]) for q in R] for R in (polys.get("parks") or []) if len(R) >= 3]
    pk = [R for R in pk if near(R)]
    if COVER_ON[0]:                                       # v1.88: roads + parks are ground covers (build_covers)
        st, pk = [], []
    # even-odd: a street ring inside an odd number of others is a hole (a town block)
    pips = [_pip_fast(R) for R in st]
    bxs = [(min(q[0] for q in R), min(q[1] for q in R), max(q[0] for q in R), max(q[1] for q in R)) for R in st]
    hole = []
    for i, R in enumerate(st):
        p = R[0]
        d = sum(1 for j in range(len(st)) if j != i and bxs[j][0] <= p[0] <= bxs[j][2] and bxs[j][1] <= p[1] <= bxs[j][3]
                and pips[j](p))
        hole.append(d % 2 == 1)
    data, cen, kinds = [], [], []
    n_cell = n_hole = 0
    n_reg = [0, 0, 0]                                     # v1.78: road outlines, park outlines, refused
    REG_G = []
    if TOWN_OUTLINES and "CreateMeshes" not in miss:
        # v1.78 (Aras 19 Nov 07:22 "just draw them from outlines", "draw the roads properly"; 07:25 not slabs, they
        # might collide with the houses' slabs): ONE Mesh-tool skin per road / park outline (its town blocks as
        # holes), the outline itself as the edge, TOWN_LIFT_M over the ground as Archicad built it, with the same
        # heights as the ground mesh inside; no solid element operation, no slab (the street region is already
        # STREET_BLD_CLEAR 1.0 m off every footprint in MapBase)
        def dens_(R):
            out_ = []
            for a_, b_ in zip(R, R[1:] + R[:1]):
                n_ = max(1, int(math.ceil(math.hypot(b_[0] - a_[0], b_[1] - a_[1]) / TOWN_EDGE_M)))
                out_ += [(a_[0] + (b_[0] - a_[0]) * k_ / float(n_), a_[1] + (b_[1] - a_[1]) * k_ / float(n_))
                         for k_ in range(n_)]
            return out_
        g8 = GROUND_GRIDS[0]
        reg_d, reg_k, reg_r = [], [], []
        for kind, rings, hl in (("road", st, hole), ("park", pk, [False] * len(pk))):
            outs = [k for k in range(len(rings)) if not hl[k]]
            ar_ = dict((k, abs(area(rings[k]))) for k in outs)
            own_h = dict((k, []) for k in outs)
            for h_ in [k for k in range(len(rings)) if hl[k]]:
                p_ = rings[h_][0]
                par = [k for k in outs if bxs[k][0] <= p_[0] <= bxs[k][2] and bxs[k][1] <= p_[1] <= bxs[k][3] and pips[k](p_)] \
                    if kind == "road" else []
                if par:
                    own_h[min(par, key=lambda k: ar_[k])].append(h_)
            for k in outs:
                R = rings[k]
                if not any(inr(q) for q in R[::max(1, len(R) // 50)] + [R[0]]):
                    continue
                P = dens_(R)
                Hs = [dens_(rings[h_]) for h_ in own_h[k]]
                zs_ = [z for z in (gz(q) for q in P) if z is not None]
                if not zs_:
                    continue
                low = min(zs_) - TOWN_UNDER_M
                lo_z = min(zs_)
                zq = lambda q: (gz(q) if gz(q) is not None else lo_z)
                d_ = dict(level=round(low - z0 + TOWN_LIFT_M, 3), skirtType=TOWN_SKIRT, skirtLevel=0.05,
                          ridges="AllSmooth", polygonCoordinates=[dict(xy(q), z=round(zq(q) - low, 3)) for q in P],
                          _mat=kind)
                if Hs:
                    d_["holes"] = [{"polygonCoordinates": [dict(xy(q), z=round(zq(q) - low, 3)) for q in H]} for H in Hs]
                pin_ = _pip_fast(R)
                sg_ = {}                                  # edges per 2 m cell: no height point within 0.3 m of an edge
                for E_ in [P] + Hs:
                    for a_, b_ in zip(E_, E_[1:] + E_[:1]):
                        for cx_ in range(int(math.floor(min(a_[0], b_[0]) / 2.0)), int(math.floor(max(a_[0], b_[0]) / 2.0)) + 1):
                            for cy_ in range(int(math.floor(min(a_[1], b_[1]) / 2.0)), int(math.floor(max(a_[1], b_[1]) / 2.0)) + 1):
                                sg_.setdefault((cx_, cy_), []).append((a_, b_))
                near_e = lambda q: any(_seg_d(q, a_, b_) < 0.3 for di in (-1, 0, 1) for dj in (-1, 0, 1)
                                       for a_, b_ in sg_.get((int(math.floor(q[0] / 2.0)) + di, int(math.floor(q[1] / 2.0)) + dj), ()))
                hin_ = [(min(q[0] for q in H), min(q[1] for q in H), max(q[0] for q in H), max(q[1] for q in H),
                         _pip_fast(H)) for H in Hs]
                bx0, by0 = min(q[0] for q in R), min(q[1] for q in R)
                bx1, by1 = max(q[0] for q in R), max(q[1] for q in R)
                sub_ = []
                for ti in range(int((bx0 - TILE_G[0]) // TILE_G[2]), int((bx1 - TILE_G[0]) // TILE_G[2]) + 1):
                    for tj in range(int((by0 - TILE_G[1]) // TILE_G[2]), int((by1 - TILE_G[1]) // TILE_G[2]) + 1):
                        s_ = BUILT_PICK.get((ti, tj)) or TOWN_PT_M
                        tx0, ty0 = TILE_G[0] + ti * TILE_G[2], TILE_G[1] + tj * TILE_G[2]
                        nn = int(round(TILE_G[2] / s_))
                        for a_ in range(nn):
                            for b_ in range(nn):
                                q = (tx0 + a_ * s_, ty0 + b_ * s_)
                                if not (bx0 < q[0] < bx1 and by0 < q[1] < by1):
                                    continue
                                if BUILT_PICK.get((ti, tj)) and s_ < g8 and GROUND_THIN:
                                    ix_, iy_ = int(round((q[0] - TILE_G[0]) / s_)), int(round((q[1] - TILE_G[1]) / s_))
                                    on8 = abs(ix_ * s_ / g8 - round(ix_ * s_ / g8)) < 1e-6 and \
                                        abs(iy_ * s_ / g8 - round(iy_ * s_ / g8)) < 1e-6
                                    if not on8 and (s_, ix_, iy_) not in BUILT_KEPT:
                                        continue           # a height the ground does not have either
                                if not pin_(q) or any(h[0] <= q[0] <= h[2] and h[1] <= q[1] <= h[3] and h[4](q) for h in hin_):
                                    continue
                                if near_e(q):
                                    continue
                                z_ = gz(q)
                                if z_ is not None:
                                    sub_.append({"coordinates": [dict(xy(q), z=round(z_ - low, 3))]})
                if sub_:
                    d_["sublines"] = sub_
                reg_d.append(d_)
                reg_k.append(kind)
                reg_r.append((kind, k))
        g_ = ac.create("CreateMeshes", "meshesData", reg_d, u"roads + parks: one mesh per outline") if reg_d else []
        bad_r = set()
        for g, d, kind, rk in zip(g_, reg_d, reg_k, reg_r):
            if g:
                made.append(g)
                data.append(d)
                kinds.append(kind)
                if kind == "road":
                    REG_G.append((g, [(q["x"] + ox, q["y"] + oy) for q in d["polygonCoordinates"]]))
                n_reg[0 if kind == "road" else 1] += 1
            else:
                bad_r.add(rk)
                n_reg[2] += 1
        # only the outlines Archicad refused go on in 50 m cells (below), with their holes
        keep_r = set(k for kd, k in bad_r if kd == "road")
        st = [R for k, R in enumerate(st) if k in keep_r or (hole[k] and keep_r)]
        hole = [h for k, h in enumerate(hole) if k in keep_r or (h and keep_r)]
        pk = [R for k, R in enumerate(pk) if ("park", k) in bad_r]
        log.append(u"roads + parks (v1.78): %d road outline(s) and %d park outline(s) as one Mesh each on the ground as "
                   u"built (%.2f m over it, edge points every %.1f m), town blocks as holes, no slab, no SEO%s" % (
                       n_reg[0], n_reg[1], TOWN_LIFT_M, TOWN_EDGE_M,
                       u"; FLAG %d outline(s) refused: built in %.0f m cells instead" % (n_reg[2], TOWN_CELL_M) if n_reg[2] else u""))
    data_r = len(data)                                    # v1.78: the outline meshes are made already
    cell_of = []                                          # v1.83: (cell size, i, j) of each cell mesh

    def dens2_(R):                                        # v1.83: long cell edges follow the ground
        out_ = []
        for a_, b_ in zip(R, R[1:] + R[:1]):
            n_ = max(1, int(math.ceil(math.hypot(b_[0] - a_[0], b_[1] - a_[1]) / TOWN_EDGE_M)))
            out_ += [(a_[0] + (b_[0] - a_[0]) * k_ / float(n_), a_[1] + (b_[1] - a_[1]) * k_ / float(n_)) for k_ in range(n_)]
        return out_

    def kept_(bx0, by0, bx1, by1):                        # v1.83: the built ground's kept heights in a box
        g8_ = GROUND_GRIDS[0]
        for ti in range(int((bx0 - TILE_G[0]) // TILE_G[2]), int((bx1 - TILE_G[0]) // TILE_G[2]) + 1):
            for tj in range(int((by0 - TILE_G[1]) // TILE_G[2]), int((by1 - TILE_G[1]) // TILE_G[2]) + 1):
                s_ = BUILT_PICK.get((ti, tj)) or TOWN_PT_M
                tx0, ty0 = TILE_G[0] + ti * TILE_G[2], TILE_G[1] + tj * TILE_G[2]
                nn = int(round(TILE_G[2] / s_))
                for a_ in range(nn):
                    for b_ in range(nn):
                        q = (tx0 + a_ * s_, ty0 + b_ * s_)
                        if not (bx0 < q[0] < bx1 and by0 < q[1] < by1):
                            continue
                        if BUILT_PICK.get((ti, tj)) and s_ < g8_ and GROUND_THIN:
                            ix_, iy_ = int(round((q[0] - TILE_G[0]) / s_)), int(round((q[1] - TILE_G[1]) / s_))
                            on8 = abs(ix_ * s_ / g8_ - round(ix_ * s_ / g8_)) < 1e-6 and \
                                abs(iy_ * s_ / g8_ - round(iy_ * s_ / g8_)) < 1e-6
                            if not on8 and (s_, ix_, iy_) not in BUILT_KEPT:
                                continue
                        yield q

    def cells_(c, only=None):                             # v1.83: the cell loop for one cell size
        nonlocal n_hole, n_cell
        nx = int(math.ceil((X1 - X0) / c))
        ny = int(math.ceil((Y1 - Y0) / c))
        for kind, rings, hl in (("road", st, hole), ("park", pk, [False] * len(pk))):
          BO = [_bands(R, X0, X1, c) for R in rings]
          for i in range(nx):
            for j in range(ny):
                if only is not None and (kind, i // 2, j // 2) not in only:
                    continue                           # v1.83: only the halves of a refused larger cell
                x, y = X0 + i * c, Y0 + j * c
                cc = (x + c / 2, y + c / 2)
                n_s = max(2, int(round(c / 25.0)))       # v1.83: test the large cells every 25 m for the working area
                if not any(inr((x + c * a_ / n_s, y + c * b_ / n_s)) for a_ in range(n_s + 1) for b_ in range(n_s + 1)):
                    continue
                outs, hls = [], []
                for k, R in enumerate(rings):
                    B = BO[k].get(i)
                    if not B:
                        continue
                    if hl[k]:
                        P = _clip(_clip(B, (1.0, 0.0), x + TOWN_HOLE_IN, x + c - TOWN_HOLE_IN), (0.0, 1.0),
                                  y + TOWN_HOLE_IN, y + c - TOWN_HOLE_IN)
                    else:
                        P = _clip(B, (0.0, 1.0), y, y + c)
                    if len(P) >= 3:
                        P = clean(P)
                    if len(P) >= 3 and SITE_POLY:          # v1.83: roads end at the edge of the modelled ground
                        P = clean(_clip_convex(P, SITE_POLY)) if not hl[k] else (
                            P if all(_inpoly(q, SITE_POLY) for q in P) else [])
                    if len(P) >= 3 and abs(area(P)) > 0.05:
                        (hls if hl[k] else outs).append(P)
                for P in outs:
                    H_ = [h for h in hls if all(_inpoly(q, P) for q in h[::max(1, len(h) // 12)])]   # v1.83: wholly inside
                    if abs(area(P)) - sum(abs(area(h)) for h in H_) < 1.0:
                        continue                           # a cell all town block: nothing to pave
                    per_ = sum(math.hypot(b_[0] - a_[0], b_[1] - a_[1]) for a_, b_ in zip(P, P[1:] + P[:1]))
                    if per_ > 0 and (2.0 * abs(area(P)) / per_ < TOWN_SLIVER_M or abs(area(P)) < TOWN_MIN_M2):
                        N_SLIVER[0] += 1                   # v1.83 (Aras 19 Nov 09:08 "dont draw parts like this"):
                        continue                           # no thin flaps left over from cutting a piece at an edge
                    P = dens2_(P)                          # v1.83: a point every TOWN_EDGE_M along the cell's edge
                    gs = [z for z in [gz(q) for q in P + [cc]] if z is not None]
                    if not gs:
                        continue
                    low = min(gs) - TOWN_UNDER_M         # v1.44: a mesh body on the surveyed ground
                    ti_ = [(int((q[0] - TILE_G[0]) // TILE_G[2]), int((q[1] - TILE_G[1]) // TILE_G[2])) for q in P + [cc]]
                    lift_ = TOWN_LIFT_M                    # v1.78: heights from the built ground (no tile error)
                    zq = lambda q, gs=gs: (gz(q) if gz(q) is not None else min(gs))
                    d_ = dict(level=round(low - z0 + lift_, 3), skirtType=TOWN_SKIRT, skirtLevel=0.05,   # v1.83: a body
                              ridges="AllSmooth", polygonCoordinates=[dict(xy(q), z=round(zq(q) - low, 3)) for q in P],
                              _mat=kind)
                    sub_ = []
                    # v1.83: the inner heights are the built ground's own kept heights (was every 2.5 m), so the
                    # skin follows the drawn ground and the ground cannot poke through it
                    bx0_, by0_ = min(q[0] for q in P), min(q[1] for q in P)
                    bx1_, by1_ = max(q[0] for q in P), max(q[1] for q in P)
                    for q in kept_(bx0_, by0_, bx1_, by1_):
                        if _inpoly(q, P) and not any(_inpoly(q, h) for h in H_):
                            z_ = gz(q)
                            if z_ is not None:
                                sub_.append({"coordinates": [dict(xy(q), z=round(z_ - low, 3))]})
                    if sub_:
                        d_["sublines"] = sub_
                    if H_:
                        d_["holes"] = [{"polygonCoordinates": [dict(xy(q), z=round(zq(q) - low, 3)) for q in h]} for h in H_]
                        n_hole += len(H_)
                    data.append(d_)
                    cen.append((sum(q[0] for q in P) / len(P), sum(q[1] for q in P) / len(P)))
                    kinds.append(kind)
                    zz_ = [v["z"] for v in d_["polygonCoordinates"]] + [v["coordinates"][0]["z"] for v in sub_]
                    cell_of.append((c, i, j, max(zz_) - min(zz_) > TOWN_RELIEF_MAX_M and c / 2.0 >= TOWN_CELL_MIN_M - 1e-6))
                    n_cell += 1
    cells_(TOWN_CELL_M)
    road_g = list(REG_G)                                  # v1.78: the outline meshes
    if data[data_r:] and "CreateMeshes" not in miss:    # v1.56: Mesh-tool skins ON the ground (no body, no cut)
        c = TOWN_CELL_M
        def mk_(lo, what_):                               # v1.83: a too-steep piece is not sent but quartered
            ix_ = [k for k in range(lo, len(data)) if not cell_of[k - data_r][3]]
            r_ = ac.create("CreateMeshes", "meshesData", [data[k] for k in ix_], what_) if ix_ else []
            out_ = [None] * (len(data) - lo)
            for k, g in zip(ix_, r_):
                out_[k - lo] = g
            return out_
        g_ = mk_(data_r, u"town ground: roads + parks as bodies on the ground (%.0f m cells)" % c)
        # v1.83 (Aras 19 Nov 09:02 "make the road parking surfaces larger where you can without comprimising quality"):
        # 200 m cells; a cell Archicad refuses, or whose body would be deeper than TOWN_RELIEF_MAX_M on a slope, is made
        # again as its four quarters (100, 50, 25 m), so no road goes missing and no body is metres deep in a section
        g_ = list(g_)
        while TOWN_CELL_SPLIT and c / 2.0 >= TOWN_CELL_MIN_M - 1e-6 and not all(g_):
            only = set((kinds[data_r + k], cell_of[k][1], cell_of[k][2]) for k, g in enumerate(g_) if not g)
            keep_ = [k for k, g in enumerate(g_) if g]
            data[data_r:] = [data[data_r + k] for k in keep_]
            kinds[data_r:] = [kinds[data_r + k] for k in keep_]
            cell_of[:] = [cell_of[k] for k in keep_]
            g_ = [g_[k] for k in keep_]
            n0, c = len(data), c / 2.0
            cells_(c, only)
            g_ += mk_(n0, u"town ground: refused or steep cells as %.0f m quarters" % c)
        log.append(u"town ground (v1.83): road + park cells as large as Archicad takes them: " + u", ".join(
            u"%.0f m x %d" % (cz, sum(1 for o, g in zip(cell_of, g_) if g and o[0] == cz))
            for cz in sorted(set(o[0] for o in cell_of), reverse=True)) + u"; %d refused at %.0f m; %d thin flaps left out" % (
            sum(1 for g in g_ if not g), c, N_SLIVER[0]))
        made += [g for g in g_ if g]
        road_g += [(g, [(q["x"] + ox, q["y"] + oy) for q in d["polygonCoordinates"]]) for g, d, k in
                   zip(g_, data[data_r:], kinds[data_r:]) if g and k == "road"]
        log.append(u"town ground: %d road cells (%d town blocks cut out as holes), %d park cells: Mesh bodies, top = the "
                   u"ground's own heights (not every %.1f m since v1.83), as bodies %.2f m over it reaching down under their lowest "
                   u"point (v1.83; steep pieces quartered so no body is metres deep)" % (
                       sum(1 for k in kinds[data_r:] if k == "road"), n_hole, sum(1 for k in kinds[data_r:] if k == "park"), TOWN_PT_M,
                       TOWN_LIFT_M))
    # ---- kerbs and walls (survey lines) as Walls on the ground, in pieces of at most LINE_SEG_M
    L = M.get("lines") or {}
    LN = M.get("lines_net") or {}
    walls, n_by = [], {}
    n_kc, ends_ = [0], {}                                 # v1.76

    def snap_(q):                                         # v1.76: one point for line ends within SNAP_M
        i, j = int(q[0] // 2), int(q[1] // 2)
        for a in range(i - 1, i + 2):
            for b in range(j - 1, j + 2):
                for e in ends_.get((a, b), []):
                    if math.hypot(q[0] - e[0], q[1] - e[1]) < SNAP_M:
                        return e
        ends_.setdefault((i, j), []).append(q)
        return q
    BK_ = [(a, b) for L_ in (SEL.get("istinaat") or []) for a, b in zip(L_, L_[1:])]
    SG_ = {}                                              # v1.77: every kerb / wall segment (2 m grid) for T-junctions
    LN_ = []
    for src_ in (LN.get("kerbs") or L.get("kerbs") or [], L.get("walls") or [], L.get("heritage_walls") or []):
        for pl in src_:
            P = pl[1] if (len(pl) == 2 and isinstance(pl[0], bool)) else pl
            P = _straighten([tuple(q[:2]) for q in P if isinstance(q, (list, tuple)) and len(q) >= 2], False)
            li_ = len(LN_)
            LN_.append(P)
            for a, b in zip(P, P[1:]):
                for i in range(int(min(a[0], b[0]) // 2) - 1, int(max(a[0], b[0]) // 2) + 2):
                    for j in range(int(min(a[1], b[1]) // 2) - 1, int(max(a[1], b[1]) // 2) + 2):
                        SG_.setdefault((i, j), []).append((li_, a, b))
    n_t = [0]

    def tee_(q, li_):                                     # v1.77: an end onto the nearest other line within SNAP_M
        best = None
        for lj, a, b in SG_.get((int(q[0] // 2), int(q[1] // 2)), []):
            if lj == li_:
                continue
            d_ = _seg_d(q, a, b)
            if d_ < SNAP_M and (best is None or d_ < best[0]):
                best = (d_, a, b)
        if best is None or best[0] < 1e-6:
            return q
        _d, a, b = best
        dx_, dy_ = b[0] - a[0], b[1] - a[1]
        f_ = max(0.0, min(1.0, ((q[0] - a[0]) * dx_ + (q[1] - a[1]) * dy_) / (dx_ * dx_ + dy_ * dy_ or 1e-12)))
        n_t[0] += 1
        return (a[0] + f_ * dx_, a[1] + f_ * dy_)
    li_run = [0]

    def on_bank_(p0, p1):                                 # v1.76: a kerb lying on a bank wall line
        m = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
        return any(_seg_d(m, a, b) < 0.4 and _seg_d(p0, a, b) < 0.6 and _seg_d(p1, a, b) < 0.6 for a, b in BK_)
    # v2.10 (Aras 24 Nov 17:37-17:41 UTC: "there are walls in the middle of streets", "walls in the places that doesnt
    # makes sense should be cleared up aswell, like a wall covering a garden of a building makes sense"): the streets
    # (survey street net + his road / pavement pieces) and which survey wall lines make sense
    st_in, st_edge, w_ok = None, None, None
    morphs = []                                           # v2.10: survey walls as Morphs (outside the working area)
    mo_lines = []                                         # v2.13: the Morph wall lines, joined after the loop
    n_wst, n_wsense = [0], [0]
    n_wh = [0]                                            # v2.11ae: wall pieces cut back at a house
    try:
        G_ = _street_geom([p_["poly"] for p_ in COVER_PIECES if p_["mat"] in ("road", "pavement")])
        if G_ is not None:
            from shapely.prepared import prep as prep_
            st_in = prep_(G_.buffer(-STREET_IN_M))
            st_edge = prep_(G_.boundary.buffer(WALL_EDGE_M))
    except Exception as ex:
        log.append(u"FLAG survey walls vs streets (v2.10) not checked (%s: %s)" % (type(ex).__name__, ex))
    sgP_ = _shp()[1] if _shp() else None

    def samp_(P, step):                                   # v2.10: points every step m along a line
        out_ = []
        for a_, b_ in zip(P, P[1:]):
            n_ = max(1, int(math.ceil(math.hypot(b_[0] - a_[0], b_[1] - a_[1]) / step)))
            out_ += [(a_[0] + (b_[0] - a_[0]) * k / float(n_), a_[1] + (b_[1] - a_[1]) * k / float(n_)) for k in range(n_)]
        return out_ + P[-1:]
    if WALL_SENSE:
        WL_ = []
        for pl in L.get("walls") or []:
            P = pl[1] if (len(pl) == 2 and isinstance(pl[0], bool)) else pl
            WL_.append(_straighten([tuple(q[:2]) for q in P if isinstance(q, (list, tuple)) and len(q) >= 2], False))
        w_ok = set()
        for j_, P in enumerate(WL_):                      # a garden wall: touches a house, or lines a street edge
            S = samp_(P, 1.0) if len(P) >= 2 else []
            if not S:
                continue
            if any(_bld_clash(q, WALL_HOUSE_M) for q in S) or (st_edge is not None and sgP_ is not None and sum(
                    1 for q in S if st_edge.contains(sgP_.Point(q))) >= WALL_EDGE_F * len(S)):
                w_ok.add(j_)
        seg_ix = {}                                       # ... or meets such a wall with one of its ends

        def add_segs(j_):
            for a, b in zip(WL_[j_], WL_[j_][1:]):
                for i in range(int(min(a[0], b[0]) // 5) - 1, int(max(a[0], b[0]) // 5) + 2):
                    for k in range(int(min(a[1], b[1]) // 5) - 1, int(max(a[1], b[1]) // 5) + 2):
                        seg_ix.setdefault((i, k), []).append((a, b))
        for j_ in w_ok:
            add_segs(j_)
        for _pass in range(50):
            add_ = [j_ for j_, P in enumerate(WL_) if j_ not in w_ok and len(P) >= 2 and any(
                _seg_d(e_, a, b) <= WALL_JOIN_M for e_ in (P[0], P[-1])
                for a, b in seg_ix.get((int(e_[0] // 5), int(e_[1] // 5)), []))]
            if not add_:
                break
            for j_ in add_:
                w_ok.add(j_)
                add_segs(j_)
    for key, src, h, t, mat in (("kerbs", LN.get("kerbs") or L.get("kerbs") or [], KERB_H, KERB_T, "bridge_stone"),
                                ("walls", L.get("walls") or [], WALL_H, WALL_T, "bridge_stone"),
                                ("heritage_walls", L.get("heritage_walls") or [], HWALL_H, HWALL_T, "heritage_red")):
        for j_w, pl in enumerate(src):
            P = pl[1] if (len(pl) == 2 and isinstance(pl[0], bool)) else pl
            P = [tuple(q[:2]) for q in P if isinstance(q, (list, tuple)) and len(q) >= 2]
            P = _straighten(P, False)                     # v1.70: straight runs as one piece
            if MPW["tree"] is not None and mp_line_gone(P):   # v2.13: drawn over in his masterplan
                li_run[0] += 1
                MPW["n"][1] += 1
                continue
            if key == "kerbs" and not KERB_WALLS:         # v1.88: counted for the line numbers, not built
                li_run[0] += 1
                continue
            if key == "walls" and w_ok is not None and j_w not in w_ok:   # v2.10: a stand-alone wall in the open
                li_run[0] += 1
                n_wsense[0] += 1
                continue
            li_ = li_run[0]                               # v1.77: this line's number (same order as LN_)
            li_run[0] += 1
            # v2.11ab (Aras 25 Nov 09:18 UTC "intersections still fail, also use outside core whenever you can where
            # you can use outside face"): the survey line is the wall's OUTSIDE face; its body goes to the side away
            # from the street (left when no street is near), the same side along the whole line so its corners meet
            sd_ = 1.0
            if st_in is not None and sgP_ is not None and len(P) >= 2:
                nl_ = nr_ = 0
                for a_, b_ in zip(P, P[1:]):
                    l_ = math.hypot(b_[0] - a_[0], b_[1] - a_[1])
                    if l_ < 0.3:
                        continue
                    lx_, ly_ = -(b_[1] - a_[1]) / l_, (b_[0] - a_[0]) / l_
                    for f_ in (0.25, 0.5, 0.75):
                        m_ = (a_[0] + (b_[0] - a_[0]) * f_, a_[1] + (b_[1] - a_[1]) * f_)
                        nl_ += st_edge.contains(sgP_.Point(m_[0] + lx_ * 1.5, m_[1] + ly_ * 1.5)) if st_edge else 0
                        nr_ += st_edge.contains(sgP_.Point(m_[0] - lx_ * 1.5, m_[1] - ly_ * 1.5)) if st_edge else 0
                sd_ = -1.0 if nl_ > nr_ else 1.0
                SW_SIDE[0 if sd_ > 0 else 1] += 1
            fw_ = (sd_ > 0) == (WALL_SIDE[0] != "rev")     # body left of beg->end (Archicad 30, see _wall_side)
            mo_all_ = key == "walls" and ac.has("CreateMorphs") and all(   # v2.11ab: a line is all Morph or all
                _morph_ok(a, b, rects) and all(inr(q) and not _in_bld(q) for q in samp_([a, b], 0.5)) and   # Wall
                not on_bank_(a, b) and not (st_in is not None and sgP_ is not None and any(
                    st_in.contains(sgP_.Point(q)) for q in samp_([a, b], 0.5)))
                for a, b in zip(P, P[1:]) if math.hypot(b[0] - a[0], b[1] - a[1]) >= 0.3)
            if len(P) >= 2:                               # v1.76: ends meet the other lines' ends; v1.77: or their line
                for e_ in (0, -1):
                    q0_ = P[e_]
                    q1_ = snap_(q0_)
                    P[e_] = tee_(q0_, li_) if q1_ is q0_ else q1_
            if mo_all_ and MORPH_UNION:                   # v2.13: joined with every line it meets, after the loop
                mo_lines.append((list(P), h, t, mat))
                continue
            if mo_all_ and MORPH_LINE:                    # v2.12: the whole line as one mitred Morph
                mo_ = _wall_morph_line(P, h, t, gz, xy, z0)
                if mo_:
                    morphs.append(dict(mo_, _mat=mat))
                    n_by["walls (Morph, one per line)"] = n_by.get("walls (Morph, one per line)", 0) + 1
                    continue
            for a, b in zip(P, P[1:]):
                Ls = math.hypot(b[0] - a[0], b[1] - a[1])
                if Ls < 0.3:
                    continue
                if mo_all_:
                    if True:
                        mo_ = _wall_morph(a, b, h, t, gz, xy, z0)
                        if mo_:
                            morphs.append(dict(mo_, _mat=mat))
                            n_by["walls (Morph)"] = n_by.get("walls (Morph)", 0) + 1
                            continue
                k_n = max(1, int(math.ceil(Ls / LINE_SEG_M)))
                za_, zb_ = gz(a), gz(b)
                if za_ is not None and zb_ is not None:   # v1.56: on a slope shorter pieces (each a flat-topped wall
                    k_n = max(k_n, min(int(Ls // LINE_MIN_M) or 1,   # stood above the ground by its own rise:
                                       int(math.ceil(abs(zb_ - za_) / LINE_STEP_M.get(key, LINE_RISE_M)))))   # v1.88: stepped
                zs_seg_ = [z for z in (gz(q) for q in samp_([a, b], 1.0)) if z is not None]
                lo_seg_ = (min(zs_seg_) - 0.3) if zs_seg_ else None   # v2.11ab: one foot for the whole segment, so
                for k_ in range(k_n):                                 # its steps join
                    p0 = (a[0] + (b[0] - a[0]) * k_ / k_n, a[1] + (b[1] - a[1]) * k_ / k_n)
                    p1 = (a[0] + (b[0] - a[0]) * (k_ + 1) / k_n, a[1] + (b[1] - a[1]) * (k_ + 1) / k_n)
                    m_ = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
                    if not inr(m_):
                        continue
                    if _in_bld(m_) or on_bank_(p0, p1):     # v1.76: not through a house, not on a bank wall
                        n_kc[0] += 1
                        continue
                    runs_ = [(p0, p1)]
                    if key == "walls" and st_in is not None and sgP_ is not None:   # v2.10: no wall inside a street
                        S = samp_([p0, p1], 0.25)
                        fl_ = [not st_in.contains(sgP_.Point(q)) for q in S]
                        if not all(fl_):
                            n_wst[0] += 1
                            runs_, r0_ = [], None
                            for i_, f_ in enumerate(fl_ + [False]):
                                if f_ and r0_ is None:
                                    r0_ = i_
                                elif not f_ and r0_ is not None:
                                    qa_, qb_ = S[r0_], S[i_ - 1]
                                    if math.hypot(qb_[0] - qa_[0], qb_[1] - qa_[1]) >= LINE_MIN_M:
                                        runs_.append((qa_, qb_))
                                    r0_ = None
                    rh_ = []                              # v2.11ae (Aras 25 Nov 12:25 UTC "road and buildings
                    for qa_, qb_ in runs_:                # clashes"): a wall / kerb stops at a house wall: the parts
                        S = samp_([qa_, qb_], 0.25)       # within half its thickness of a house come out
                        fl_ = [not _in_bld(q, t / 2.0 + 0.02) for q in S]
                        if all(fl_):
                            rh_.append((qa_, qb_))
                            continue
                        n_wh[0] += 1
                        r0_ = None
                        for i_, f_ in enumerate(fl_ + [False]):
                            if f_ and r0_ is None:
                                r0_ = i_
                            elif not f_ and r0_ is not None:
                                if math.hypot(S[i_ - 1][0] - S[r0_][0], S[i_ - 1][1] - S[r0_][1]) >= LINE_MIN_M:
                                    rh_.append((S[r0_], S[i_ - 1]))
                                r0_ = None
                    for p0, p1 in rh_:
                        zs = [z for z in (gz(p0), gz(p1)) if z is not None]
                        if not zs:
                            continue
                        lo = min(zs) - 0.3 if lo_seg_ is None else min(lo_seg_, min(zs) - 0.3)
                        e0_, e1_ = (p0, p1) if fw_ else (p1, p0)
                        walls.append(dict(begCoordinate=xy(e0_), endCoordinate=xy(e1_), zCoordinate=round(lo - z0, 3),
                                          height=round(max(zs) + h - lo, 3), thickness=t, referenceLineLocation="Outside",
                                          _mat=mat))
                        n_by[key] = n_by.get(key, 0) + 1
    if mo_lines:                                          # v2.13: every Morph wall network as one body
        try:
            mu_, n_fb_ = _wall_morph_union(mo_lines, gz, xy, z0, log)
        except Exception as ex:
            log.append(u"FLAG survey walls (v2.13): joined bodies not made (%s): one mitred Morph per line" % ex)
            mu_, n_fb_ = [], list(mo_lines)
        for mo_ in mu_:
            morphs.append(mo_)
            n_by["walls (Morph, joined)"] = n_by.get("walls (Morph, joined)", 0) + 1
        for P_, h_, t_, mat_ in n_fb_:
            mo_ = _wall_morph_line(P_, h_, t_, gz, xy, z0)
            if mo_:
                morphs.append(dict(mo_, _mat=mat_))
                n_by["walls (Morph, one per line)"] = n_by.get("walls (Morph, one per line)", 0) + 1
    if morphs:
        gm_ = ac.create("CreateMorphs", "morphsData", morphs, u"kerbs + walls (survey lines, Morph)")
        made += [g for g in gm_ if g]
        log.append(u"survey walls (v2.10, Aras 24 Nov 17:47 UTC \"we can use morphs if they increase speed without losing any "
                   u"display quality where sections dont cross and it is outside of our working area\"): %d straight run(s) "
                   u"outside the working area and more than %.0f m from every section line as one Morph each (its top "
                   u"follows the ground every %.0f m, no steps); %d refused" % (
                       len(morphs), MORPH_SEC_M, MORPH_STEP_M, sum(1 for g in gm_ if not g)))
    if walls and "CreateWalls" not in miss:
        gk_ = ac.create("CreateWalls", "wallsData", walls, u"kerbs + walls (survey lines)")
        made += [g for g in gk_ if g]
        KERB_OPS.extend((g, [w_["begCoordinate"], w_["endCoordinate"]]) for g, w_ in zip(gk_, walls) if g)   # v1.61
        log.append(u"SEO (v1.61): %d kerb / wall pieces cut the section view grounds only (the 3D tiles are left whole)"
                   % sum(1 for g in gk_ if g))
        # v1.32: kerbs and survey walls do not cut the ground (thousands of tiny operations stalled the publish)
    log.append(u"survey walls (v2.10): %s; %d wall piece(s) crossing or lying in a street cut back to the part outside "
               u"it (more than %.1f m inside a street is left out); steps every %.2f m of rise" % (
                   (u"%d of %d lines left out as stand-alone (touch no house within %.1f m, line no street edge, meet no "
                    u"such wall)" % (n_wsense[0], len(L.get("walls") or []), WALL_HOUSE_M)) if w_ok is not None else
                   u"all lines kept (WALL_SENSE off)", n_wst[0], STREET_IN_M, LINE_STEP_M["walls"]))
    log.append(u"survey walls (v2.11ae): %d kerb / wall piece(s) cut back where they ran into a house" % n_wh[0])
    log.append(u"survey walls (v2.11ab): reference line = the survey line on the wall's outside face; body away from "
               u"the street on %d line(s), on the left where no street is near on %d; one foot per segment; a line is "
               u"all Morph or all Wall" % (SW_SIDE[1], SW_SIDE[0]))
    log.append(u"collisions (v1.76): %d kerb / wall piece(s) left out (through a house or on a bank wall line); line ends "
               u"within %.2f m joined; %d T-junction end(s) moved onto the other line (v1.77)" % (n_kc[0], SNAP_M, n_t[0]))
    # ---- v1.44 pavements: from each survey kerb piece to the nearest building face on its side
    fc_ = {}
    for b_ in M.get("bld") or []:
        R_ = [tuple(q[:2]) for q in b_[0]]
        if len(R_) < 3:
            continue
        for i_ in range(int(min(q[0] for q in R_) // 20), int(max(q[0] for q in R_) // 20) + 1):
            for j_ in range(int(min(q[1] for q in R_) // 20), int(max(q[1] for q in R_) // 20) + 1):
                fc_.setdefault((i_, j_), []).append(R_)
    in_bld = lambda q: any(_inpoly(q, R_) for R_ in fc_.get((int(q[0] // 20), int(q[1] // 20)), []))
    pav, n_pskip = [], 0
    for w_ in walls:
        if w_.get("height", 0) > KERB_H + 1.0 or w_.get("thickness") != KERB_T:
            continue                                   # walls, not kerbs
        p0 = (w_["begCoordinate"]["x"] + ox, w_["begCoordinate"]["y"] + oy)
        p1 = (w_["endCoordinate"]["x"] + ox, w_["endCoordinate"]["y"] + oy)
        Ls = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) or 1e-9
        nv = (-(p1[1] - p0[1]) / Ls, (p1[0] - p0[0]) / Ls)
        m_ = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
        if MPW["tree"] is not None and mp_in_work(m_):   # v2.13: his masterplan paves the working area
            n_pskip += 1
            continue
        best = None
        for sg in (1, -1):
            t_ = 0.5
            while t_ <= PAV_NEAR_M:
                if in_bld((m_[0] + nv[0] * sg * t_, m_[1] + nv[1] * sg * t_)):
                    if best is None or t_ < best[0]:
                        best = (t_, sg)
                    break
                t_ += 0.5
        if best is None or best[0] - 0.5 < 0.8:
            n_pskip += 1
            continue
        wd = min(best[0] - 0.25, PAV_MAX_M)
        o_ = (nv[0] * best[1] * wd, nv[1] * best[1] * wd)
        P_ = [p0, p1, (p1[0] + o_[0], p1[1] + o_[1]), (p0[0] + o_[0], p0[1] + o_[1])]
        zs = [z for z in (gz(q) for q in P_) if z is not None]
        zk = [z for z in (gz(p0), gz(p1)) if z is not None]
        if not zs or not zk:
            n_pskip += 1
            continue
        lo_ = min(zs) + KERB_H - PAV_T_M                   # v1.45: a Mesh skin, kerb height over the ground
        zc_ = [((gz(q) if gz(q) is not None else min(zs)) + KERB_H) for q in P_]
        pav.append(dict(level=round(lo_ - z0, 3), skirtType=TOWN_SKIRT, skirtLevel=0.02, ridges="AllSmooth",   # v1.56
                        polygonCoordinates=[dict(xy(q), z=round(z_ - lo_, 3)) for q, z_ in zip(P_, zc_)], _mat="pavement"))
    if pav and "CreateMeshes" not in miss:
        gp_ = ac.create("CreateMeshes", "meshesData", pav, u"pavements (Mesh skins sewn to the roads at the kerb)")
        made += [g for g in gp_ if g]
        rb_ = [] if PAV_SKIN else [(g, R_, (min(q[0] for q in R_), min(q[1] for q in R_), max(q[0] for q in R_), max(q[1] for q in R_)))
               for g, R_ in road_g]
        for g, d in zip(gp_, pav):
            if not g:
                continue
            cq = (sum(q["x"] for q in d["polygonCoordinates"]) / 4.0 + ox, sum(q["y"] for q in d["polygonCoordinates"]) / 4.0 + oy)
            for rg_, R_, bx_ in rb_:
                if bx_[0] <= cq[0] <= bx_[2] and bx_[1] <= cq[1] <= bx_[3] and _inpoly(cq, R_):
                    EXTRA_LINKS.append(dict(targetId={"guid": rg_}, operatorId={"guid": g}, operation="Subtraction"))
                    OP_PTS[g] = [(q["x"] + ox, q["y"] + oy) for q in d["polygonCoordinates"]]   # v1.66
        log.append(u"pavements: %d strips from the survey kerbs to the nearest building face (at most %.1f m, ASSUMED), "
                   u"top = kerb top (%.2f m), %.2f m build-up (ASSUMED; v1.56: drawn as a skin, no body, no ground cut); %d kerb "
                   u"pieces without a building face within %.0f m left without one" % (
                       sum(1 for g in gp_ if g), PAV_MAX_M, KERB_H, PAV_T_M, n_pskip, PAV_NEAR_M))
    if MPW["tree"] is not None:                           # v2.13
        log.append(u"masterplan rule (v2.13): %d survey wall / kerb line(s) in the working area left out (one piece of "
                   u"his ground drawn over them, on both sides)" % MPW["n"][1])
    log.append(u"kerbs + walls from the survey: %s pieces; heights ASSUMED: kerb %.2f m, wall %.1f m, ancient wall %.1f m"
               % (u", ".join(u"%s %d" % kv for kv in sorted(n_by.items())) or u"none", KERB_H, WALL_H, HWALL_H))
    log.append(u"base map not built: road_edges / town_edges (the street region's outline is the edge), stream_banks "
               u"(the designed bank walls are built), ponds (lines only, no outline), OpenStreetMap paths, walls and "
               u"waterways (survey lines are used), pavements, squares, car parks and steps (not told apart in the base "
               u"map: inside the street region), trees (his planting is built), contours (the terrain mesh)")
    return made


def _seg_dist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L2 = dx * dx + dy * dy
    t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L2))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


WORK_RINGS = []            # v2.10: his working area rings (basemap "calisma", survey m)


MPW_ON = True               # v2.13 (Aras 25 Nov 17:21-17:23 UTC "if masterplan removes a house from that location it'll be
# removed even tho site data might disagree", "you can understand this by looking at the svg (not reading it from layers",
# "draw everything in proposal file according to the masterplan"): in his working area a survey house, wall / kerb line,
# tree, olive or street furniture symbol is built only where his drawing shows it: what he painted on top there decides
MPW_HOUSE = ("builts2", "existing_buildings", "heritage", "kizil_avlu", "evler",
             "Kizil_Avlu_outline_popped_the_reason_for_the_red_area")      # houses he drew (his kept / red buildings)
MPW_TREE = ("agaclar-2", "agaclar", "assets", "PLANTING_v13_1")             # his trees and cut-outs (seen through)
MPW_THROUGH = MPW_TREE + ("building_shadow", "Layer_2", "working_area", "egim_yonu", "alanlar")   # drawn over, not ground
MPW = {"tree": None, "geo": [], "cat": [], "key": [], "rank": [], "wa": None, "n": [0, 0, 0, 0, 0, 0]}
# n: houses left out, wall / kerb lines left out, survey trees left out, olives left out, furniture left out, pieces read


def _mp_top_build(J, wa, log):
    """v2.13: every filled piece and picture area of his masterplan that reaches the working area, with its paint order
    (the cache keeps his layers in drawing order, then his pieces in order) and what it shows: a house he drew, a tree
    or cut-out (seen through), or his ground (paving, green, water, roads, terraces, his buildings: the rest)"""
    MPW["tree"] = None
    S_ = _shp()
    if not MPW_ON or not S_ or not wa:
        return
    sh_, sg_, st_ = S_[0], S_[1], S_[3]
    try:
        W_ = sh_.unary_union([sg_.Polygon(R).buffer(0) for R in wa if len(R) >= 3])
        MPW["wa"] = W_
        bx_ = W_.bounds
        geo, cat, key, rank = [], [], [], []
        r_ = 0
        for k_, pieces in J.get("layers", {}).items():
            parts = k_.split("/")
            th_ = any(x_ in parts for x_ in MPW_THROUGH)
            tr_ = any(x_ in parts for x_ in MPW_TREE)
            hs_ = any(x_ in parts for x_ in MPW_HOUSE)
            for pc in pieces:
                r_ += 1
                if pc[0] not in ("r", "a", "s") or len(pc[4]) < 3 or (pc[0] == "s" and not tr_):
                    continue                              # stamps (picture boxes) count only as his trees / cut-outs
                if pc[0] == "r" and (not pc[1] or str(pc[1]).lower() == "none") and not tr_:
                    continue                              # an outline only: draws no area
                xs_ = [v[0] for v in pc[4]]
                ys_ = [v[1] for v in pc[4]]
                if max(xs_) < bx_[0] or min(xs_) > bx_[2] or max(ys_) < bx_[1] or min(ys_) > bx_[3]:
                    continue
                try:
                    g_ = sg_.Polygon([tuple(v[:2]) for v in pc[4]]).buffer(0)
                except Exception:
                    continue
                if g_.is_empty:
                    continue
                geo.append(g_)
                cat.append("tree" if tr_ else ("through" if th_ else ("house" if hs_ else "ground")))
                key.append(k_)
                rank.append(r_)
        MPW.update(geo=geo, cat=cat, key=key, rank=rank, tree=st_.STRtree(geo) if geo else None)
        MPW["n"] = [0, 0, 0, 0, 0, len(geo)]
        log.append(u"masterplan rule (v2.13): %d piece(s) of his drawing reach the working area (%d houses he drew, %d trees "
                   u"/ cut-outs, %d ground pieces): survey items there are built only where his drawing shows them" % (
                       len(geo), cat.count("house"), cat.count("tree"), cat.count("ground")))
    except Exception as ex:
        MPW["tree"] = None
        log.append(u"FLAG masterplan rule (v2.13) not set up (%s): survey items built as in v2.12" % ex)


def mp_in_work(q):
    """v2.13: True when a survey point (m) lies in his working area and the masterplan rule is set up"""
    return MPW["tree"] is not None and MPW["wa"] is not None and MPW["wa"].contains(_shp()[1].Point(q[0], q[1]))


def mp_top(q):
    """v2.13: (what, layer) of the top-most piece he painted at q, trees / cut-outs / shadows seen through; None if none"""
    if MPW["tree"] is None:
        return None
    pt = _shp()[1].Point(q[0], q[1])
    best = None
    for j in MPW["tree"].query(pt, predicate="intersects"):
        j = int(j)
        if MPW["cat"][j] in ("tree", "through"):
            continue
        if best is None or MPW["rank"][j] > MPW["rank"][best]:
            best = j
    return None if best is None else (MPW["cat"][best], MPW["key"][best])


def mp_tree_at(q, r=1.0):
    """v2.13: True when his drawing has a tree or cut-out within r m of q"""
    if MPW["tree"] is None:
        return False
    pt = _shp()[1].Point(q[0], q[1]).buffer(r, resolution=4)
    return any(MPW["cat"][int(j)] == "tree" for j in MPW["tree"].query(pt, predicate="intersects"))


def mp_house_gone(ring):
    """v2.13: True when a survey house in the working area stands under his ground (paving, green, water, roads, his
    buildings) at half or more of its sample points: he has taken it away"""
    if MPW["tree"] is None or len(ring) < 3:
        return False
    sg_ = _shp()[1]
    try:
        P = sg_.Polygon(ring).buffer(0)
    except Exception:
        return False
    if P.is_empty or not mp_in_work((P.centroid.x, P.centroid.y)):
        return False
    c = P.representative_point()
    qs = [(c.x, c.y)]
    bx = P.bounds
    st_ = max(1.0, math.sqrt(P.area) / 4.0)
    x = bx[0] + st_ / 2.0
    while x < bx[2]:
        y = bx[1] + st_ / 2.0
        while y < bx[3]:
            if P.contains(sg_.Point(x, y)):
                qs.append((x, y))
            y += st_
        x += st_
    tops = [mp_top(q) for q in qs]
    n_g = sum(1 for t in tops if t is not None and t[0] == "ground")
    return n_g * 2 >= len(qs)


def mp_line_gone(P):
    """v2.13: True when a survey wall / kerb line in the working area lies under one piece of his ground (the same layer
    on both sides of it and on it) at half or more of its points (every 2 m): he has drawn over it"""
    if MPW["tree"] is None or len(P) < 2:
        return False
    m_ = P[len(P) // 2]
    if not mp_in_work(m_) and not mp_in_work(P[0]) and not mp_in_work(P[-1]):
        return False
    n_, n_g = 0, 0
    for a, b in zip(P, P[1:]):
        L_ = math.hypot(b[0] - a[0], b[1] - a[1])
        if L_ < 0.05:
            continue
        nx_, ny_ = -(b[1] - a[1]) / L_, (b[0] - a[0]) / L_
        k_ = max(1, int(L_ / 2.0))
        for i in range(k_):
            f_ = (i + 0.5) / k_
            q = (a[0] + (b[0] - a[0]) * f_, a[1] + (b[1] - a[1]) * f_)
            if not mp_in_work(q):
                continue
            n_ += 1
            t0_, tl_, tr_ = mp_top(q), mp_top((q[0] + nx_ * 0.6, q[1] + ny_ * 0.6)), mp_top((q[0] - nx_ * 0.6, q[1] - ny_ * 0.6))
            if t0_ and tl_ and tr_ and t0_[0] == tl_[0] == tr_[0] == "ground" and tl_[1] == tr_[1]:
                n_g += 1
    return n_ > 0 and n_g * 2 >= n_


def site_pieces(log):
    """[(layer, ring survey m)] of his masterplan: filled rings of the MP_SLABS layers whose middle lies in the
    working area, exactly his points (only repeats under 5 cm and straight-through points dropped, as Archicad needs)"""
    if not os.path.isfile(MP_FILE):
        log.append(u"FLAG masterplan: %s missing (press MasterplanBase): not built in Archicad" % MP_FILE)
        return []
    J = _mp_json()                                        # v2.16: read once per run
    wa = []
    try:
        with open(WA_FILE, encoding="utf-8") as f:
            wa = [[tuple(q[:2]) for q in R] for R in (json.load(f).get("calisma") or []) if len(R) >= 3]
    except Exception as ex:
        log.append(u"FLAG working area not read (%s): his whole masterplan built" % ex)
    WORK_RINGS[:] = wa                                    # v2.10: the working area (file split, parks)
    _mp_top_build(J, wa, log)                             # v2.13: the masterplan rule
    out, n_out, n_skip = [], 0, {}
    del RIVER_PTS[:]
    SEL.clear()
    SEL.update(river=[], trees={}, istinaat=[], bridges=[], other_trees=[])
    AUDIT.clear()
    seen = set()                                           # v1.29: his file repeats some bridge pieces 4-7 times
    in_wa = lambda R_: not wa or any(_inpoly((sum(q[0] for q in R_) / len(R_), sum(q[1] for q in R_) / len(R_)), W)
                                     for W in wa)
    for key, pieces in J.get("layers", {}).items():
        parts = key.split("/")
        AUDIT[key] = [len(pieces), 0, _audit_status(key)]
        if "su_outline" in parts:                          # v1.29: river bed + water
            SEL["river"] += [[tuple(v[:2]) for v in p[4]] for p in pieces if p[0] == "r" and len(p[4]) >= 3 and
                             in_wa(p[4])]
            AUDIT[key][1] = len(SEL["river"])
        if "diger_agaclar" in parts:                       # v2.16am: his other trees (a traced picture of rings)
            SEL["other_trees"] += [[tuple(v[:2]) for v in p[4]] for p in pieces if len(p[4]) >= 3 and in_wa(p[4])]
            AUDIT[key][1] = len(SEL["other_trees"])
            continue
        if "PLANTING_v13_1" in parts and parts[-1] in TREE_SP:   # v1.29: trees (picture boxes)
            SEL["trees"][parts[-1]] = [[tuple(v[:2]) for v in p[4]] for p in pieces if len(p[4]) >= 4 and in_wa(p[4])]
            AUDIT[key][1] = len(SEL["trees"][parts[-1]])
            continue
        if "istinaat" in parts:                            # v1.29: bank walls along his lines
            SEL["istinaat"] += [[tuple(v[:2]) for v in p[4]] for p in pieces if p[0] == "l" and len(p[4]) >= 2 and
                                in_wa(p[4])]
            AUDIT[key][1] = len(SEL["istinaat"])
            continue
        if "su_outline" in parts:                          # v1.19: his river outline, for the tier direction
            for p in pieces:
                RIVER_PTS.extend(tuple(v[:2]) for v in p[4])
        if "su_texture" in parts:                          # v2.11ab: his water pictures: the season water is the water
            n_skip[parts[-1]] = n_skip.get(parts[-1], 0) + len(pieces)
            continue
        nm = next((p_ for p_ in reversed(parts) if p_ in MP_SLABS), None)
        if "kopruler" in parts and "texture" in parts:     # v2.11ab (Aras 25 Nov 09:13 UTC screenshot): his bridge
            n_skip["kopruler texture"] = n_skip.get("kopruler texture", 0) + len(pieces)   # pictures are no decks:
            continue                                       # a 1,829 m2 picture clip stood as a flat 0.5 m deck over the bank
        if "kopruler" in parts:
            nm = "kopruler"                                # v1.21: every bridge piece is a bridge (0.50 m)
        if "sazlik" in parts:                              # v2.11ab: his reed bed pieces (reed clumps)
            nm = "sazlik"
        if "bisiklet" in parts:
            nm = "bisiklet"                                # v2.11ab (Aras 09:14 UTC "red road is bicycle road"): his
            #                                                bisiklet/yeni was read as "yeni" and built as grey paving
        if "tas" in parts or "kaya" in parts:
            nm = "rock"                                    # v1.29: his stones and rocks (boulders from ROCK_MIN_M2)
        if nm is None:
            if not any(p_ in MP_SKIP for p_ in parts):
                n_skip[parts[-1]] = n_skip.get(parts[-1], 0) + len(pieces)
            continue
        for p in pieces:
            R = [tuple(v[:2]) for v in p[4]]
            ol_ = nm in OUTLINE_LAYERS or any(p_ in OUTLINE_LAYERS for p_ in parts)   # v1.21: outline-only layers
            ol_ = ol_ or COVER_LAYERS.get(nm) == "park"    # v2.16am (Desktop coverage check of v2.16am, 28 Nov: 26,000 m2
            #   of his green drawn as picture clips / rings with no fill colour were dropped): a green layer's area counts
            if p[0] not in ("r", "a") or (not p[1] and not (ol_ and (p[0] in ("r", "a") or nm == "kopruler"))) or len(R) < 3 or \
                    abs(area(R)) < (ROCK_MIN_M2 if nm == "rock" else 0.01 if nm == "sazlik" else 0.5) or \
                    abs(area(R)) > MP_MAX_M2:
                continue                                   # v1.29: his bridge picture-clip shapes count as outlines
            if p[0] == "a" and len(R) == 4:
                continue                                   # a picture's own rectangle (nodes common v8.2)
            c = (sum(q[0] for q in R) / len(R), sum(q[1] for q in R) / len(R))
            if wa and not any(_inpoly(c, W) for W in wa):
                if nm in COVER_LAYERS and _shp():          # v2.11ad (v2.11ac run: "bisiklet/yeni 1 piece(s), 0 taken"):
                    try:                                   # a surface piece whose middle lies outside the working area
                        S_ = _shp()                        # (his one long cycle path ring) keeps its part inside it
                        WU_ = S_[2].unary_union([S_[1].Polygon(W).buffer(0) for W in wa])
                        G_ = S_[1].Polygon(R).buffer(0).intersection(WU_)
                        gl_ = []                           # v2.16am (coverage check: 35,685 m2 of cycle path built for
                        for g_ in getattr(G_, "geoms", [G_]):   # 8,177 drawn): a part with holes (the blocks the path
                            if g_.geom_type != "Polygon" or g_.area < 0.5:   # runs round) is cut through each hole into
                                continue                   # parts without one, so the outer ring alone never fills them
                            pp_ = [g_]
                            for _pass in range(3):
                                nx_ = []
                                for q_ in pp_:
                                    if not q_.interiors:
                                        nx_.append(q_)
                                        continue
                                    hx_ = S_[1].Polygon(q_.interiors[0]).representative_point().x
                                    y0_, y1_ = q_.bounds[1] - 1.0, q_.bounds[3] + 1.0
                                    nx_ += [r_ for r_ in S_[2].split(q_, S_[1].LineString([(hx_, y0_), (hx_, y1_)])).geoms
                                            if r_.geom_type == "Polygon" and r_.area >= 0.5]
                                pp_ = nx_
                            N_HOLES[0] += sum(len(q_.interiors) for q_ in pp_)
                            gl_ += [q_ for q_ in pp_ if not q_.interiors]
                        for g_ in gl_:
                            H = clean([tuple(q) for q in list(g_.exterior.coords)[:-1]])
                            if len(H) >= 3:
                                AUDIT[key][1] += 1
                                out.append((nm, list(H) + [H[0]], H))
                                PIECE_KEY[id(H)] = next((m_ for w_, m_ in PIECE_MAT if w_ in parts), None)
                                N_CLIPWA[0] += 1
                        continue
                    except Exception:
                        pass
                n_out += 1
                continue
            H = clean(R[:-1] if R[0] == R[-1] else R)
            k_ = (nm, round(c[0], 1), round(c[1], 1), round(abs(area(R))))
            if len(H) >= 3 and k_ not in seen:
                seen.add(k_)
                AUDIT[key][1] += 1
                out.append((nm, R, H))
                PIECE_KEY[id(H)] = next((m_ for w_, m_ in PIECE_MAT if w_ in parts), None)   # v1.18
    drop = set()                                           # v1.21: outline layers: the outermost rings only
    for i, (n_i, R_i, H_i) in enumerate(out):
        if n_i not in OUTLINE_LAYERS:
            continue
        ci = (sum(q[0] for q in H_i) / len(H_i), sum(q[1] for q in H_i) / len(H_i))
        a_i = abs(area(H_i))
        if any(j != i and n_j == n_i and abs(area(H_j)) > a_i and _inpoly(ci, H_j) for j, (n_j, R_j, H_j) in enumerate(out)):
            drop.add(i)
    if drop:
        out = [o for i, o in enumerate(out) if i not in drop]
        log.append(u"outline layers (bridges, stepped terraces): %d inner rings inside a bigger one left out" % len(drop))
    SEL["bridges"] = [o for o in out if o[0] == "kopruler"]
    if N_CLIPWA[0]:
        log.append(u"masterplan (v2.11ad): %d surface piece part(s) inside the working area kept from pieces whose middle "
                   u"lies outside it (e.g. his cycle path)" % N_CLIPWA[0])
    if N_HOLES[0]:
        log.append(u"FLAG masterplan (v2.16am): %d hole(s) left in clipped surface pieces after 3 cuts: those parts not "
                   u"built" % N_HOLES[0])
    try:                                                  # v2.16af: his symbol layers (decks, beds, courts, the
        for nm_, H_, mat_ in sym_plan(J, in_wa, log):     # half-round, stones); drawn over his areas, so they are
            H_ = list(H_)                                 # added last: his slabs under them are cut (_mp_visible)
            out.append((nm_, H_ + [H_[0]], H_))
            PIECE_KEY[id(H_)] = mat_
    except Exception as ex:
        log.append(u"FLAG symbol layers (v2.16af) not read (%s): none of them built" % ex)
    out = _mp_visible(out, log)                            # v2.11ab
    log.append(u"masterplan layer audit (master.svg via MasterplanBase; masterplan2.svg in the next pass): " + u"; ".join(
        u"%s %d piece(s), %d taken: %s" % (k, v[0], v[1], v[2] or (u"built: slabs" if v[1] else
                                                                     u"not built: no filled outline in the working area"))
        for k, v in sorted(AUDIT.items())))
    log.append(u"masterplan pieces for Archicad: %d in the working area (%s), %d outside it; not modelled: %s" % (
        len(out), u", ".join(u"%s %d" % (k, sum(1 for o in out if o[0] == k)) for k in sorted(set(o[0] for o in out))),
        n_out, u", ".join(u"%s %d" % kv for kv in sorted(n_skip.items())) or u"none"))
    return out


MP_CLIP = ("begum_su_merdiven", "su_bitkii")   # v2.11ab: his slab layers cut by what he drew over them
MP_OVER_SKIP = ("kopruler", "rock")                    # v2.11ab: bridges and boulders hide nothing under them


def _mp_visible(out, log):
    """v2.11ab (Aras 25 Nov 09:11 UTC "some layers are overlapping such as hardscape and green areas however the most top
    layer being green area so we view it as green area however in archicad you draw both"): a slab piece of MP_CLIP
    keeps only the part no later piece of his drawing (higher in his layer order) covers; covered wholly: not built"""
    S_ = _shp()
    if not S_:
        return out
    sg_, so_, st_ = S_[1], S_[2], S_[3]

    def mk(R):
        try:
            g = sg_.Polygon(R).buffer(0)
            return g if not g.is_empty else None
        except Exception:
            return None
    G = [mk(H) if nm not in MP_OVER_SKIP else None for nm, R, H in out]
    idx = [i for i, g in enumerate(G) if g is not None]
    if not idx:
        return out
    tree = st_.STRtree([G[i] for i in idx])
    new, n_cut, n_gone, a_hid = [], 0, 0, 0.0
    for i, (nm, R, H) in enumerate(out):
        g = G[i]
        if nm not in MP_CLIP or g is None:
            new.append((nm, R, H))
            continue
        over = [G[idx[int(j)]] for j in tree.query(g) if idx[int(j)] > i]
        if not over:
            new.append((nm, R, H))
            continue
        vis = g.difference(so_.unary_union(over))
        if vis.is_empty or vis.area < 0.05 * g.area:
            n_gone += 1
            a_hid += g.area
            continue
        if vis.area >= g.area - 0.01:
            new.append((nm, R, H))
            continue
        n_cut += 1
        a_hid += g.area - vis.area
        for q in (list(vis.geoms) if hasattr(vis, "geoms") else [vis]):
            if q.geom_type != "Polygon" or q.area < 0.5 or 2.0 * q.area / max(q.length, 1e-9) < 0.2:
                continue
            H2 = [tuple(c) for c in list(q.exterior.coords)[:-1]]
            PIECE_KEY[id(H2)] = PIECE_KEY.get(id(H))
            new.append((nm, H2 + [H2[0]], H2))
    log.append(u"masterplan pieces under his upper layers (v2.11ab): %d slab piece(s) (%s) cut to the part nothing drawn "
               u"over them covers, %d covered wholly and not built; %.0f m2 hidden" % (
                   n_cut, u", ".join(MP_CLIP), n_gone, a_hid))
    return new


# ================================================================ v2.16af: seating rows + Stair-tool stairs
# Aras 27 Nov 2026 06:45-06:58 UTC: "draw seating 90x45 seating spaces, on middle and in most right and most left ...
# give 30x15cm stairs and on the case of width of the stair draw it properly"; his sketch: one long strip, rows between
# stairs at both ends and in the middle; "It should go from inside the water (like bottom of the river bed to the top
# of the river bed)"; "Seating row should be slabs no worries"; decision card "Both places": his river steps
# (begum_su_merdiven) AND his half-round (alanlar/aras_alan), the half-round dug down to the river-bed level beside it.
# Rows are slabs SEAT_D deep and SEAT_H high, following the piece's low edge (the river side; the stage edge in the
# half-round), rising until the top level (the bank top; the ground round the half-round); what is left of the piece
# behind the top row is a terrace at the top level. Stairs are Archicad Stair-tool stairs, 3 steps per row.
# Replaces the v1.19 tiers (1.20 x 0.48 m, straight bands, no stairs).
SEAT_D, SEAT_H = 0.90, 0.45
SEAT_STEP_D, SEAT_STEP_H = 0.30, 0.15
SEAT_STAIR_W = 1.50        # m: the width of each stair: ASSUMED (his drawing gives none)
SEAT_UNDER_M = 0.40        # m: every row is solid down to this far under the lowest level (as the v1.19 tiers were)
SEAT_SEG_MIN_M = 6.0       # m: along a sloping bank the rows step down one row height at a time, in stretches of at least this
SEAT_RIVER = [None]        # his river outline as one shapely geometry (the low side of a river step piece faces it)
SEAT_GZ = [None]           # the built ground: the river bed inside his river outline, the surveyed ground elsewhere
SEAT_LOW = {}              # (x, y of a piece's middle, 0.1 m) -> its stage ring (the half-round): the rows rise from it
SEAT_PLANS = {}            # piece key -> its plan (rows, terrace, stairs), made once and used by the ground and the slabs
SEAT_N = [0, 0, 0, 0, 0]   # pieces, row slabs, stairs, pieces built flat, pieces built the v1.19 way


def _seat_ground(tin, ox, oy, rects):
    """v2.16af: SEAT_GZ = the ground the rows meet: the river bed (_bed_fn: thalweg at the centreline, up to the surveyed
    ground at his outline) inside his river outline, the surveyed ground elsewhere"""
    gz = lambda p: tin.z(p[0] - ox, p[1] - oy)
    SEAT_GZ[0] = gz
    SEAT_PLANS.clear()
    rings = SEL.get("river") or []
    SEAT_RIVER[0] = None
    S_ = _shp()
    if S_ and rings:
        try:
            SEAT_RIVER[0] = S_[2].unary_union([S_[1].Polygon(R).buffer(0) for R in rings if len(R) >= 3])
        except Exception:
            SEAT_RIVER[0] = None
    if SITE_POLY:
        rings = [R for R in (clean(_clip_convex([tuple(q) for q in R], SITE_POLY)) for R in rings) if len(R) >= 3]
    try:
        with open(os.path.join(BERGAMA_ROOT, "cached", "bergama_sections", "cuts.json"), encoding="utf-8") as f:
            CJ_ = json.load(f).get("cuts", {})
    except Exception:
        CJ_ = {}
    bed = _bed_fn(rects, CJ_, rings, gz, []) if rings else None
    if bed is None:
        return
    pips = [_pip_fast(R) for R in rings]
    SEAT_GZ[0] = lambda p: bed(p) if any(f_(p) for f_ in pips) else gz(p)


def _seat_key(H):
    return (round(sum(q[0] for q in H) / len(H), 1), round(sum(q[1] for q in H) / len(H), 1), len(H))


def _seat_bed_near(c, gz):
    """v2.16af: the river-bed level beside c: the lowest ground on the straight line from his river outline's nearest
    point 40 m on into the river"""
    if not RIVER_PTS:
        return None
    r = min(RIVER_PTS, key=lambda q: (q[0] - c[0]) ** 2 + (q[1] - c[1]) ** 2)
    d = math.hypot(r[0] - c[0], r[1] - c[1])
    if d < 0.01:
        return gz(r)
    u = ((r[0] - c[0]) / d, (r[1] - c[1]) / d)
    zs = [gz((r[0] + u[0] * t, r[1] + u[1] * t)) for t in range(0, 41)]
    zs = [z for z in zs if z is not None]
    return min(zs) if zs else None


def _seat_rings(g, sg_, ang=0.0):
    """v2.16af: the polygons of a shapely geometry as plain rings (survey m): a polygon with a hole is cut through
    the hole, so every ring is one outline (a slab piece has no hole here)"""
    parts = [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and p.area > 0.05]
    ca, sa = math.cos(ang + math.pi / 2.0), math.sin(ang + math.pi / 2.0)
    for _try in range(12):
        hs_ = [h for p in parts for h in p.interiors]
        if not hs_:
            break
        hp_ = sg_.Polygon(hs_[0]).representative_point()
        half = sg_.Polygon([(hp_.x - 900 * ca - 900 * sa, hp_.y - 900 * sa + 900 * ca),
                            (hp_.x + 900 * ca - 900 * sa, hp_.y + 900 * sa + 900 * ca),
                            (hp_.x + 900 * ca, hp_.y + 900 * sa), (hp_.x - 900 * ca, hp_.y - 900 * sa)])
        nx_ = []
        for p in parts:
            for q in (p.intersection(half), p.difference(half)):
                nx_ += [x for x in getattr(q, "geoms", [q]) if x.geom_type == "Polygon" and x.area > 0.05]
        parts = nx_
    out = []
    for p in parts:
        if p.interiors:
            continue
        H = clean([tuple(q[:2]) for q in list(p.simplify(0.02).exterior.coords)[:-1]])
        if len(H) >= 3 and abs(area(H)) > 0.05:
            out.append(H)
    return out


def _seat_low_line(G, smp, zs, sg_):
    """v2.16af: the low edge of a river step piece as a line: the longest run of outline points on its river side
    (the points deepest inside / nearest to his river outline; by their ground height where the piece does not reach
    his river), or None"""
    n_s = len(smp)
    RV = SEAT_RIVER[0]
    val = None
    if RV is not None and not RV.is_empty and RV.distance(G) < 1.0:
        bd = RV.boundary
        val = [(-bd.distance(p) if RV.contains(p) else bd.distance(p)) for p in smp]
    if val is None or max(val) - min(val) < 1.5:
        zv = [z for z in zs if z is not None]
        val = [z if z is not None else max(zv) for z in zs]
    lim = min(val) + 0.35 * (max(val) - min(val))
    low = [v <= lim for v in val]
    if all(low) or not any(low):
        return None
    best, i = (0, 0), 0
    while i < 2 * n_s:                                    # the outline is a ring: runs may pass its first point
        if low[i % n_s] and not low[(i - 1) % n_s]:
            j = i
            while low[(j + 1) % n_s] and j - i < n_s - 1:
                j += 1
            if j - i + 1 > best[0]:
                best = (j - i + 1, i)
            i = j + 1
        else:
            i += 1
    if best[0] < 3:
        return None
    return sg_.LineString([(smp[(best[1] + t) % n_s].x, smp[(best[1] + t) % n_s].y) for t in range(best[0])])


def _seat_cut(G, Lc, s, sg_):
    """v2.16af: (the part of G before station s of the line Lc, the part after it), cut square to the line there"""
    p0, pa, pb = Lc.interpolate(s), Lc.interpolate(max(0.0, s - 0.5)), Lc.interpolate(min(Lc.length, s + 0.5))
    tl = math.hypot(pb.x - pa.x, pb.y - pa.y) or 1e-9
    t = ((pb.x - pa.x) / tl, (pb.y - pa.y) / tl)
    nr = (-t[1], t[0])
    half = sg_.Polygon([(p0.x - nr[0] * 900, p0.y - nr[1] * 900), (p0.x + nr[0] * 900, p0.y + nr[1] * 900),
                        (p0.x + nr[0] * 900 - t[0] * 1800, p0.y + nr[1] * 900 - t[1] * 1800),
                        (p0.x - nr[0] * 900 - t[0] * 1800, p0.y - nr[1] * 900 - t[1] * 1800)])
    return G.intersection(half), G.difference(half)


def _seat_plan(H, gz0):
    """v2.16af: the seating of one piece (ring H, survey m), or None when it cannot be planned (no shapely, no ground):
    dict(bot, pieces=[(ring, top level)], stairs=[(foot, head, base level, rises)] centre lines, rows, flat, why).
    A stretch of the piece has n rises of SEAT_H between its lowest level (base) and its top level (hi = base + n *
    SEAT_H): n - 1 rows and the terrace behind them; all levels lie on one grid of SEAT_H, so the rows of two stretches
    along a sloping bank meet one row height apart"""
    k = _seat_key(H)
    if k in SEAT_PLANS:
        return SEAT_PLANS[k]
    SEAT_PLANS[k] = None
    S_ = _shp()
    if not S_ or len(H) < 3:
        return None
    sg_, so_ = S_[1], S_[2]
    gz = SEAT_GZ[0] or gz0
    G = sg_.Polygon(H).buffer(0)
    if G.geom_type != "Polygon":
        G = max(getattr(G, "geoms", [G]), key=lambda x: x.area)
    if G.is_empty or G.area < 1.0:
        return None
    B = G.exterior
    n_s = max(12, int(B.length / 1.0))
    smp = [B.interpolate(i * B.length / n_s) for i in range(n_s)]
    zs = [gz((p.x, p.y)) for p in smp]
    zv = [z for z in zs if z is not None]
    if len(zv) < 8:
        return None
    med = lambda v: sorted(v)[len(v) // 2]
    q_ = lambda z: int(round(z / SEAT_H))                 # a level on the grid of row heights
    w = SEAT_STAIR_W
    stage = SEAT_LOW.get(k[:2])
    plat = extra = ann = None
    segs = []                                             # (polygon, hi index, n rises)
    if stage:                                             # the half-round: rows round the stage, dug into the ground
        st_ = sg_.Polygon(stage).buffer(0).convex_hull    # his stage picture has a ragged edge: read as a half disc
        mr = [tuple(q[:2]) for q in st_.minimum_rotated_rectangle.exterior.coords][:4]
        sl = [math.hypot(mr[(i + 1) % 4][0] - mr[i][0], mr[(i + 1) % 4][1] - mr[i][1]) for i in range(4)]
        sd = sorted(range(4), key=lambda i: -sl[i])[:2]   # its two long box sides: the straight side lies on one of them
        on_ = lambda i: st_.exterior.intersection(sg_.LineString([mr[i], mr[(i + 1) % 4]]).buffer(0.5)).length
        e = max(sd, key=on_)
        a_, b_ = mr[e], mr[(e + 1) % 4]
        t = ((b_[0] - a_[0]) / (sl[e] or 1e-9), (b_[1] - a_[1]) / (sl[e] or 1e-9))
        nr = (-t[1], t[0])
        if (st_.centroid.x - a_[0]) * nr[0] + (st_.centroid.y - a_[1]) * nr[1] < 0:
            nr = (t[1], -t[0])
        m0 = ((a_[0] + b_[0]) / 2.0, (a_[1] + b_[1]) / 2.0)   # the middle of the straight side
        r0 = min(sl[e] / 2.0, min(sl))                    # the stage's radius: its depth, at most half its straight side
        arc = lambda r: [(m0[0] + r * (math.cos(math.pi * i / 60.0) * t[0] + math.sin(math.pi * i / 60.0) * nr[0]),
                          m0[1] + r * (math.cos(math.pi * i / 60.0) * t[1] + math.sin(math.pi * i / 60.0) * nr[1]))
                         for i in range(61)]
        ann = lambda ra, rb: sg_.Polygon(arc(rb) + arc(ra)[::-1])
        Lg = sg_.Polygon(arc(r0))
        Lc = sg_.LineString(arc(r0))
        half = sg_.Polygon([(m0[0] - t[0] * 900, m0[1] - t[1] * 900), (m0[0] + t[0] * 900, m0[1] + t[1] * 900),
                            (m0[0] + t[0] * 900 + nr[0] * 900, m0[1] + t[1] * 900 + nr[1] * 900),
                            (m0[0] - t[0] * 900 + nr[0] * 900, m0[1] - t[1] * 900 + nr[1] * 900)])
        plat = Lg.intersection(G)
        extra = G.difference(half)                        # behind the stage's straight side: ground level
        rest = G.difference(Lg).intersection(half)
        hi = med(zv)
        bed = _seat_bed_near((G.centroid.x, G.centroid.y), gz)
        lo = bed if bed is not None else hi
        dfan = None                                       # the fan's depth at the middle of the stage edge
        hit = sg_.LineString([(m0[0] + nr[0] * r0, m0[1] + nr[1] * r0),
                              (m0[0] + nr[0] * 300.0, m0[1] + nr[1] * 300.0)]).intersection(B)
        if not hit.is_empty:
            dfan = min(math.hypot(q[0] - m0[0], q[1] - m0[1]) - r0 for g_ in getattr(hit, "geoms", [hit]) for q in g_.coords)
        n = int((q_(hi) * SEAT_H - lo) / SEAT_H + 1e-6)   # v2.16ag: never under the bed level beside it (v2.16af
        if dfan is not None:                              # rounded: its lowest level lay 0.23 m under the bed)
            n = min(n, int(dfan / SEAT_D + 1e-6))
        segs = [(rest, q_(hi), max(0, n))]
        low_all = lo
        why = u"dug down from the ground at %.2f m to the river-bed level beside it, %.2f m: %d rise(s) of %.2f m" % (
            hi, lo, max(0, n), SEAT_H)
    else:                                                 # a river step piece: rows from its low (river) edge up
        Lc = _seat_low_line(G, smp, zs, sg_)
        Lg = Lc
        rest = G
        low_all = min(zv)
        if Lc is None or Lc.length < 2.0:
            P = dict(bot=low_all - SEAT_UNDER_M, pieces=[(R_, med(zv)) for R_ in _seat_rings(G, sg_)], stairs=[], rows=0,
                     flat=True, why=u"no river side found on its outline: built flat at %.2f m" % med(zv))
            SEAT_PLANS[k] = P
            return P
        st_n = max(2, int(Lc.length / 2.0))
        sta = []                                          # per station: (s, low level, top level, depth of the piece)
        for i in range(st_n + 1):
            s = Lc.length * i / st_n
            p0, pa, pb = Lc.interpolate(s), Lc.interpolate(max(0.0, s - 0.5)), Lc.interpolate(min(Lc.length, s + 0.5))
            tl = math.hypot(pb.x - pa.x, pb.y - pa.y) or 1e-9
            nr = (-(pb.y - pa.y) / tl, (pb.x - pa.x) / tl)
            if not G.buffer(0.05).contains(sg_.Point(p0.x + nr[0] * 0.6, p0.y + nr[1] * 0.6)):
                nr = (-nr[0], -nr[1])
            hit = sg_.LineString([(p0.x + nr[0] * 0.3, p0.y + nr[1] * 0.3), (p0.x + nr[0] * 300, p0.y + nr[1] * 300)]).intersection(B)
            if hit.is_empty:
                continue
            far = min((q for g_ in getattr(hit, "geoms", [hit]) for q in g_.coords),
                      key=lambda q: math.hypot(q[0] - p0.x, q[1] - p0.y))
            zl, zh = gz((p0.x, p0.y)), gz((far[0], far[1]))
            if zl is None or zh is None:
                continue
            sta.append((s, zl, zh, math.hypot(far[0] - p0.x, far[1] - p0.y)))
        if len(sta) < 2:
            return None
        ih = [q_(z[2]) for z in sta]
        ih = [sorted(ih[max(0, i - 2):i + 3])[len(ih[max(0, i - 2):i + 3]) // 2] for i in range(len(ih))]   # no single jumps
        runs = []                                         # [first station index, last, hi index]
        for i, v in enumerate(ih):
            if runs and runs[-1][2] == v:
                runs[-1][1] = i
            else:
                runs.append([i, i, v])
        j = 0
        while len(runs) > 1 and j < len(runs):            # a stretch shorter than SEAT_SEG_MIN_M joins a neighbour
            a, b, v = runs[j]
            if sta[b][0] - sta[a][0] + Lc.length / st_n < SEAT_SEG_MIN_M:
                if j > 0:
                    runs[j - 1][1] = b
                else:
                    runs[1][0] = a
                runs.pop(j)
                j = 0
            else:
                j += 1
        st_s = [w / 2.0 + 0.3, Lc.length / 2.0, Lc.length - w / 2.0 - 0.3] if Lc.length >= 3.0 * (w + 1.0) else \
            ([Lc.length / 2.0] if Lc.length >= w + 0.6 else [])
        left = G
        for j, (a, b, v) in enumerate(runs):
            lo_ = min(z[1] for z in sta[a:b + 1])
            dep = med([z[3] for z in sta[a:b + 1]])
            n = max(0, min(v - q_(lo_), int(dep / SEAT_D + 1e-6)))
            if j == len(runs) - 1:
                gi = left
            else:
                sc = (sta[b][0] + sta[runs[j + 1][0]][0]) / 2.0
                for ss in st_s:                           # a cut keeps clear of a stair
                    if abs(sc - ss) < w / 2.0 + 0.5:
                        sc = ss + (w / 2.0 + 0.5) * (1.0 if sc >= ss else -1.0)
                gi, left = _seat_cut(left, Lc, sc, sg_)
            if not gi.is_empty:
                segs.append((gi, v, n))
        why = u"from the river bed up to the bank top (%.2f to %.2f m along it), in %d stretch(es) of %s rise(s) of %.2f m" % (
            min(z[2] for z in sta), max(z[2] for z in sta), len(segs),
            u"/".join(u"%d" % n_ for _g, _v, n_ in segs), SEAT_H)
    # the stairs: both ends and the middle of the low edge, each running up across the rows of its stretch
    st_s = [w / 2.0 + 0.3, Lc.length / 2.0, Lc.length - w / 2.0 - 0.3] if Lc.length >= 3.0 * (w + 1.0) else \
        ([Lc.length / 2.0] if Lc.length >= w + 0.6 else [])
    zones, stairs = [], []
    for s in st_s:
        p0, pa, pb = Lc.interpolate(s), Lc.interpolate(max(0.0, s - 0.5)), Lc.interpolate(min(Lc.length, s + 0.5))
        tl = math.hypot(pb.x - pa.x, pb.y - pa.y) or 1e-9
        t = ((pb.x - pa.x) / tl, (pb.y - pa.y) / tl)
        nr = (-t[1], t[0])
        pin = sg_.Point(p0.x + nr[0] * 0.6, p0.y + nr[1] * 0.6)
        if not rest.buffer(0.05).contains(pin):
            nr = (t[1], -t[0])
            pin = sg_.Point(p0.x + nr[0] * 0.6, p0.y + nr[1] * 0.6)
        sg_i = next((i for i, (gi, _v, _n) in enumerate(segs) if gi.buffer(0.05).contains(pin)), None)
        if sg_i is None or segs[sg_i][2] < 1:
            continue
        Ls = segs[sg_i][2] * 3 * SEAT_STEP_D
        zones.append((sg_i, sg_.Polygon([(p0.x - t[0] * w / 2, p0.y - t[1] * w / 2), (p0.x + t[0] * w / 2, p0.y + t[1] * w / 2),
                                         (p0.x + t[0] * w / 2 + nr[0] * Ls, p0.y + t[1] * w / 2 + nr[1] * Ls),
                                         (p0.x - t[0] * w / 2 + nr[0] * Ls, p0.y - t[1] * w / 2 + nr[1] * Ls)]).buffer(0)))
        stairs.append(((p0.x, p0.y), (p0.x + nr[0] * Ls, p0.y + nr[1] * Ls),
                       (segs[sg_i][1] - segs[sg_i][2]) * SEAT_H, segs[sg_i][2]))
    Z = so_.unary_union([z for _i, z in zones]) if zones else None
    pieces, n_row = [], 0
    ang = math.atan2(Lc.coords[-1][1] - Lc.coords[0][1], Lc.coords[-1][0] - Lc.coords[0][0])
    n_max = max(n_ for _g, _v, n_ in segs) if segs else 0
    bands, b0 = [], (Lg.buffer(0.001, quad_segs=6) if ann is None else None)
    for kk in range(max(0, n_max - 1)):                   # row kk: SEAT_D deep, its top (kk + 1) rises over its base
        if ann is not None:
            bands.append(ann(r0 + SEAT_D * kk, r0 + SEAT_D * (kk + 1)))
        else:
            b1 = Lg.buffer(SEAT_D * (kk + 1), quad_segs=6)
            bands.append(b1.difference(b0))
            b0 = b1
    base_min = None
    for gi, v, n in segs:
        hi_, base = v * SEAT_H, (v - n) * SEAT_H
        base_min = base if base_min is None else min(base_min, base)
        used = None
        for kk in range(n - 1):
            band = gi.intersection(bands[kk])
            used = band if used is None else used.union(band)
            if Z is not None:
                band = band.difference(Z)
            rr = _seat_rings(band, sg_, ang)
            n_row += len(rr)
            pieces += [(R_, base + (kk + 1) * SEAT_H) for R_ in rr]
        ter = gi if used is None else gi.difference(used.buffer(0.001))
        if Z is not None:
            ter = ter.difference(Z)
        pieces += [(R_, hi_) for R_ in _seat_rings(ter, sg_, ang)]
    if extra is not None and not extra.is_empty:
        pieces += [(R_, segs[0][1] * SEAT_H) for R_ in _seat_rings(extra, sg_, ang)]
    if plat is not None and not plat.is_empty:            # the stage: the lowest level, with the stair feet on it
        pieces += [(R_, (segs[0][1] - segs[0][2]) * SEAT_H) for R_ in _seat_rings(
            plat if Z is None else plat.union(Z.intersection(rest)), sg_, ang)]
    else:
        for sg_i, z in zones:                             # under each stair its stretch's lowest level runs on
            pieces += [(R_, (segs[sg_i][1] - segs[sg_i][2]) * SEAT_H) for R_ in _seat_rings(z.intersection(G), sg_, ang)]
    P = dict(bot=min(low_all, base_min if base_min is not None else low_all) - SEAT_UNDER_M, pieces=pieces, stairs=stairs,
             rows=n_row, flat=n_max < 1, why=why)
    SEAT_PLANS[k] = P
    return P


# ================================================================ v2.16af: his symbol layers (alanlar/*, agaclar-2/tas-2)
# Aras 27 Nov 2026 06:32-06:39 UTC: "For benches and umbrellas those are symbolic there are not one umbrella there are a
# lot of benches and umbrellas underneath there so do it to real life sizes, bike racks, market stalls, sport courts,
# seating steps (do it with stair tool), people we need just in sections and elevations in plan they are not needed,
# stones these all can be archicad objects"; "Use objects for furnishing if it is not available in archicad object
# library say so i can provide you the 3D object"; "Decks as slated slabs"; 06:39 "Yes library objects in real sizes".
# These layers are top-view pictures (thousands of small coloured rings, the same picture pasted at several sizes: one
# umbrella is 8.4 m across, one bench fills 3.3 x 4.3 m), so no ring is built as drawn: the rings of one picture are
# grouped (closer than SYM_JOIN_M), the group is read by its layer and its ring count (the same picture has the same
# count at every size; table below, read from masterplan_Latest.svg on 27 Nov 2026), and what it stands for is built
# at real size inside the picture's footprint.
SYM_ON = True
SYM_JOIN_M = 0.5           # m: rings of one picture lie closer than this (two pictures are farther apart)
SYM_STONE_JOIN_M = 0.05    # m: his stones touch each other; each stone is its own group
SYMP_LAYERS = ("aras_alan", "bisiklet_parki", "bank", "pazar", "dinlenme", "sport_courts", "cocuk_park",
              "workshop_alan", "begum_alan", "tas-2")
# his layer -> ((ring count of one picture, what it is, people drawn in it), ...); DERIVED from looking at each picture
SYM_TYPES = {
    "aras_alan": ((329, "amphi", 0), (332, "bed", 0), (633, "bed", 0), (692, "bed", 0), (865, "bed", 0), (990, "bed", 0),
                  (2687, "deck", 0)),
    "bisiklet_parki": ((507, "bike", 0), (1014, "bike", 0)),
    "bank": ((14, "bench", 1), (30, "bench", 2), (32, "bench", 0), (40, "bench", 1), (44, "bench", 0), (52, "table", 0),
             (56, "table", 0), (63, "bench", 0), (73, "bench", 0), (97, "table", 0), (111, "table", 0), (121, "table", 0),
             (153, "table", 0), (185, "planter", 0), (224, "planter", 0), (274, "lounger", 1), (289, "umbrella", 0),
             (304, "planter", 0), (332, "lounger", 2), (1348, "deck", 0), (3794, "deck", 0)),
    "pazar": ((87, "person", 2), (112, "person", 3), (133, "stall", 1), (199, "stall", 2), (224, "stall", 2),
              (251, "stall", 1), (266, "kiosk", 0), (283, "truck", 0), (327, "stall", 1), (381, "shrub", 0),
              (387, "stall_umb", 1), (406, "stall", 2), (441, "stall", 0), (454, "stall", 3), (465, "stall_umb", 0),
              (658, "truck", 0), (2299, "stall_umb", 0), (5441, "stall_umb", 0)),
    "dinlenme": ((93, "lounger", 2), (113, "lounger", 1)),
    "sport_courts": ((363, "court", 0), (366, "court", 0)),
    "cocuk_park": ((74, "person", 1), (78, "person", 1), (160, "none", 0), (209, "person", 1), (430, "person", 1),
                   (1460, "person", 3)),
    "workshop_alan": ((48, "worktable", 0), (67, "person", 2), (103, "person", 1), (116, "worktable", 1),
                      (151, "worktable", 0), (197, "worktable", 2), (255, "worktable", 1), (259, "worktable", 2)),
    "begum_alan": ((85, "planter", 0), (137, "person", 1), (141, "person", 1), (153, "person", 1), (176, "bed", 0),
                   (179, "planter", 1), (191, "shrub", 1), (230, "person", 1), (254, "none", 0), (320, "shrub", 1),
                   (327, "shrub", 1), (345, "shrub", 1), (438, "shrub", 1), (449, "shrub", 1), (1385, "bed", 2)),
    "tas-2": ()}
SYM_DEFAULT = {"aras_alan": "bed", "bisiklet_parki": "bike", "bank": "bench", "pazar": "stall", "dinlenme": "lounger",
               "sport_courts": "court", "cocuk_park": "person", "workshop_alan": "worktable", "begum_alan": "shrub",
               "tas-2": "stone"}     # a picture whose ring count is not in the table (a new or joined picture)
# what it is -> (library kinds placed at each spot, spacing along the picture's long side, spacing across it: m,
# ASSUMED: the object's own size + room to walk)
SYM_KIND = {"bench": (("bench",), 2.6, 2.6), "table": (("picnic",), 4.0, 4.0), "umbrella": (("parasol", "bench"), 4.0, 4.0),
            "planter": (("planter",), 3.0, 3.0), "lounger": (("lounger",), 3.5, 3.5), "bike": (("bikerack",), 3.2, 2.5),
            "stall": (("stall",), 4.0, 4.0), "stall_umb": (("stall", "parasol"), 5.0, 5.0), "kiosk": (("kiosk",), 0, 0),
            "truck": (("truck",), 0, 0), "worktable": (("table",), 3.0, 3.0), "shrub": (("shrub",), 2.0, 2.0),
            "bed": (("shrub",), 3.0, 3.0), "court": (("court",), 0, 0), "person": ((), 0, 0)}
# library kind -> (the Archicad library part's name, where the middle of its box lies from its own origin: x, y in m);
# names and boxes MEASURED in this Archicad 30 library on the Desktop, 27 Nov 2026 (logs\library_parts_2026-11-27.txt:
# each part placed once without a size); an offset of 0, 0 where the origin was not measured (ASSUMED: at its middle)
# v2.16aj: offsets of Bicycle Holder 01, Metal Garden Table and Pick-up MEASURED in the built v2.16ai proposal file
# (logs\check_v2_16ai_slope_2026-11-27.txt, table C); Table with Benches measured 0, 0
SYM_LIB = {"bench": (u"Outdoor Bench", (0.90, -0.325)), "picnic": (u"Table with Benches", (0.0, 0.0)),
           "lounger": (u"Deck Lounger 01", (0.30, 1.00)), "bikerack": (u"Bicycle Holder 01", (0.0, -0.07)),
           "table": (u"Metal Garden Table", (0.27, 0.27))}
SYM_OFF = {u"Pick-up": (1.96, 0.0)}   # v2.16aj: the same for a part found by its name (SYM_MISSING), measured there too
PART_OFF = dict(list(SYM_LIB.values()) + list(SYM_OFF.items()))   # v2.16am: part name -> its middle from its origin
# v2.16aj: library part -> its own size along its x and y, m (same measure: the placed part's size and its plan box;
# Table with Benches and Bicycle Holder 01 CALCULATED from the plan box and the angle, 3.45 x 3.15 at 152.7 deg and
# 2.60 x 0.28 at 0.7 deg): what the part stands on (_stand)
SYM_BOX = {u"Outdoor Bench": (1.8, 0.65), u"Table with Benches": (2.80, 2.10), u"Deck Lounger 01": (0.6, 2.0),
           u"Bicycle Holder 01": (2.6, 0.25), u"Metal Garden Table": (0.55, 0.54), u"Pick-up": (5.82, 2.21)}
SYM_FALL_M = 0.20          # m: the log counts the objects whose uphill side sits deeper than this in the ground
#                            (v2.16aj left them out; v2.16ak, Aras 27 Nov 18:24 UTC "Keep all, set into the ground":
#                            none is left out. Desktop slope check of v2.16ai: under 25 of 52 stalls the ground falls
#                            more, up to 1.43 m)
SYM_COURTS = ((0.0, u"Basketball Court"),)   # his court's long side from ... m -> the part; Desktop 27 Nov 2026: the Basketball Court follows the size it is given (its lines; its box adds SYM_COURT_RUN on every side); the Volleyball Court and the Soccer Field do not
SYM_COURT_RUN = 2.0        # m: the Basketball Court part's own run-off round its lines (measured: lines 25.1 x 13.6 -> box 29.10 x 17.60)
SYM_PEOPLE = (u"Man Waiting", u"Woman Walking", u"Man Walking", u"Woman Waiting", u"Man Hands in Pockets",
              u"Woman Hurrying", u"Woman Waving")         # standing adults (the library has no child figure)
# NOT in this library (each tried by name and by placing it): a parasol with a 3D body ("Parasol" is flat, "Sun Shade"
# is refused), a market stall, a kiosk, a planter, a rock, a child, a pickup truck. Aras was told 27 Nov 06:46 + 06:55
# UTC and asks his colleagues for them; until a part of that kind is loaded these kinds are left out and logged
SYM_MISSING = {"parasol": ("parasol 3d", "umbrella 3d", "garden umbrella", "market umbrella"),
               "stall": ("market stall", "market stand"), "kiosk": ("kiosk",), "planter": ("planter", "flower box"),
               "truck": ("pickup", "pick-up")}             # words looked for in the loaded part names (his own objects)
SYMLIB = {}                # library kind -> (part name, offset) found in this Archicad
# v2.16ai: Aras's own objects (kit/objects on main; the Desktop keeps them in <Project Files>\objects). objects.json
# lists them: a native .gsm goes into the embedded library as it is, a mesh object as GDL text with its texture picture
OBJ_DIR = os.path.join(BERGAMA_ROOT, "objects")
OBJ_SIZE = {}              # part name -> (length along its x, width along its y, half width of its foot or 0): m, from objects.json
OBJ_KIND = {}              # v2.16al: symbol kind -> part name, as objects.json says ("kind")
SYM_GAP_M = 0.6            # m: room to walk between two of his objects (ASSUMED)
SYM_ROW = ("stall_umb",)   # pictures whose kinds stand side by side across the row (a stall with a parasol beside it), not on one spot
SYM_BENCH_D = 0.65         # m: depth of the Outdoor Bench (measured 27 Nov 2026, SYM_LIB): a bench under a parasol stands beside its foot
SYM_PLAN = []              # the pictures of this run: dict(layer, n, kind, people, c, L, W, ang, U)
SYM_DECK_T = 0.15          # m: a timber deck: one slab, boards as its surface (ASSUMED thickness)
SYM_BED_H = 0.40           # m: a planting bed stands this high (ASSUMED)
SYM_COURT_T = 0.10         # m: a sport court surface (ASSUMED)
SYM_STONE_MIN_M2 = 0.3     # m2: a stone of his tas-2 layer from this size is built (as his river stones are)
SYM_N = {}                 # counts of this run, for the log


def _sym_groups(items, join):
    """v2.16af: the filled rings of one symbol layer -> one dict per drawn picture (rings closer than join m):
    n rings, middle c, long side L, short side W and direction ang of its tightest box, U the painted area, big its
    largest ring"""
    S_ = _shp()
    if not S_:
        return []
    sg_, so_, st_ = S_[1], S_[2], S_[3]
    P = []
    for it in items:
        if it[0] != "r" or len(it[4]) < 3:
            continue
        try:
            g = sg_.Polygon([tuple(q[:2]) for q in it[4]])
            g = g if g.is_valid else g.buffer(0)
        except Exception:
            continue
        if not g.is_empty and g.area > 0:
            P.append(g)
    if not P:
        return []
    tree = st_.STRtree(P)
    par = list(range(len(P)))

    def fd(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    a_, b_ = tree.query(P, predicate="dwithin", distance=join)
    for i, j in zip(a_.tolist(), b_.tolist()):
        if i < j:
            ri, rj = fd(i), fd(j)
            if ri != rj:
                par[ri] = rj
    G = {}
    for i in range(len(P)):
        G.setdefault(fd(i), []).append(i)
    out = []
    for ix in G.values():
        U = so_.unary_union([P[i] for i in ix])
        if U.is_empty or U.area < 0.3:
            continue
        R = U.minimum_rotated_rectangle
        xs = list(R.exterior.coords)
        e = sorted(((math.hypot(xs[k + 1][0] - xs[k][0], xs[k + 1][1] - xs[k][1]),
                     math.atan2(xs[k + 1][1] - xs[k][1], xs[k + 1][0] - xs[k][0])) for k in range(4)), reverse=True)
        out.append(dict(n=len(ix), c=(R.centroid.x, R.centroid.y), L=e[0][0], W=e[-1][0], ang=e[0][1], U=U,
                        big=max((P[i] for i in ix), key=lambda x: x.area)))
    out.sort(key=lambda d: (round(d["c"][0], 2), round(d["c"][1], 2)))
    return out


def _sym_kind(layer, g):
    """v2.16af: (what the picture is, people drawn in it) by its layer and ring count (SYM_TYPES), else the layer's own"""
    best = None
    for n_, k_, p_ in SYM_TYPES.get(layer, ()):
        d_ = abs(n_ - g["n"])
        if d_ <= max(3, 0.015 * n_) and (best is None or d_ < best[0]):
            best = (d_, k_, p_)
    if best is None:
        return SYM_DEFAULT.get(layer, "none"), 0
    if best[1] == "amphi" and g["L"] < 30.0:              # the half-round is 50 m long; a small picture is a bed
        return "bed", 0
    return best[1], best[2]


def sym_plan(J, in_wa, log):
    """v2.16af: reads his symbol layers once (SYM_PLAN) and returns what is built as masterplan pieces [(name, ring,
    material)]: timber decks, planting beds and sport courts, each ONE slab (build_site); the half-round as seating
    (_seat_plan); his stones as boulders (build_selinos)"""
    del SYM_PLAN[:]
    SYM_N.clear()
    SEAT_LOW.clear()
    if not SYM_ON or not _shp():
        return []
    sg_ = _shp()[1]
    t0_ = time.time()
    cnt, unk = {}, {}
    for key, items in (J.get("layers") or {}).items():
        lay = key.split("/")[-1]
        if lay not in SYMP_LAYERS or key.split("/")[0] not in ("alanlar", "agaclar-2"):
            continue
        n_in = 0
        for g in _sym_groups(items, SYM_STONE_JOIN_M if lay == "tas-2" else SYM_JOIN_M):
            if not in_wa([g["c"], g["c"], g["c"]]):
                continue
            k_, p_ = _sym_kind(lay, g)
            if SYM_TYPES.get(lay) and not any(abs(n_ - g["n"]) <= max(3, 0.015 * n_) for n_, _k, _p in SYM_TYPES[lay]):
                unk[lay] = unk.get(lay, 0) + 1
            g.update(layer=lay, kind=k_, people=p_)
            SYM_PLAN.append(g)
            cnt[k_] = cnt.get(k_, 0) + 1
            n_in += 1
        if key in AUDIT:
            AUDIT[key][1] = n_in
    out = []
    for g in SYM_PLAN:
        if g["kind"] not in ("deck", "bed", "court", "amphi", "stone"):
            continue
        try:
            if g["kind"] == "stone":                      # his stone: its own outline, built as his river stones are
                G = g["U"].buffer(0.05, join_style=2).buffer(-0.05, join_style=2)
                G = max(getattr(G, "geoms", [G]), key=lambda x: x.area)
                parts = [sg_.Polygon(G.exterior).simplify(0.03)] if G.area >= SYM_STONE_MIN_M2 else []
            elif g["kind"] == "court" or (g["kind"] == "bed" and g["U"].area >= 0.85 * g["L"] * g["W"]):
                parts = [g["U"].minimum_rotated_rectangle]          # a court / a box-shaped bed is its box
            else:
                G = g["U"].buffer(0.5, join_style=2).buffer(-0.5, join_style=2)
                G = max(getattr(G, "geoms", [G]), key=lambda x: x.area).simplify(0.05)
                if g["kind"] == "amphi":                  # the half-round: one outline, its stage = its largest ring
                    G = sg_.Polygon(G.exterior)
                parts = [sg_.Polygon(p_.exterior) if sg_.Polygon(p_.exterior).area - p_.area < 4.0 else p_
                         for p_ in [G]]                   # a small courtyard in a deck is decked over; a big one stays open
            for H in [R_ for p_ in parts for R_ in _seat_rings(p_, sg_, g["ang"])]:
                if g["kind"] == "amphi":
                    SEAT_LOW[_seat_key(H)[:2]] = [tuple(q[:2]) for q in list(g["big"].exterior.coords)[:-1]]
                out.append(({"stone": "rock"}.get(g["kind"], "sym_" + g["kind"]), H,
                            {"deck": "timber", "bed": "park", "court": "court", "amphi": "terrace_stone",
                             "stone": "bridge_stone"}[g["kind"]]))
        except Exception as ex:
            log.append(u"FLAG symbol layers (v2.16af): a %s in %s at %.1f,%.1f not planned (%s)" % (
                g["kind"], g["layer"], g["c"][0], g["c"][1], ex))
    SYM_N["pieces"] = len(out)
    log.append(u"symbol layers (v2.16af): %d of his pictures read in %.0f s (alanlar/*, tas-2; inside the working area): "
               u"%s; %d slab piece(s) for decks, beds, courts, the half-round and stones%s" % (
                   len(SYM_PLAN), time.time() - t0_, u", ".join(u"%s %d" % kv for kv in sorted(cnt.items())) or u"none",
                   len(out), (u"; pictures with a ring count not in the table, read by their layer only: " +
                              u", ".join(u"%s %d" % kv for kv in sorted(unk.items()))) if unk else u""))
    return out


def _setup_objects(ac, log):
    """v2.16ai (Aras 27 Nov 2026 12:35 UTC "please also apply those items directly into the archicad file", 11:52 "only
    in proposal file", 14:42 "mix and match the file types to maximise the quality"): his own objects into the embedded
    library of the proposal file. objects.json in OBJ_DIR/gdl lists them: "gsm" = a native Archicad object, added as
    it is (AddFilesToEmbeddedLibrary); "script3d" = a mesh object as GDL text, made like the BGA parts
    (CreateLibraryParts) with its true size as A, B, ZZYZX; its texture picture goes into the same library folder as a
    file and the script names it (Desktop test 27 Nov 2026: a part made this way is not editable, a picture cannot
    be stored in it). _lib_sym then finds them by their names. Nothing is made in the other files"""
    OBJ_SIZE.clear()
    OBJ_KIND.clear()
    if SCOPE[0] != "proposal" or not GDL_OBJECTS:
        return
    import hashlib
    gd_ = os.path.join(OBJ_DIR, "gdl")
    try:
        with open(os.path.join(gd_, "objects.json"), encoding="utf-8") as f_:
            items = json.load(f_)
    except Exception as ex:
        log.append(u"FLAG Aras's objects (v2.16ai): %s not read (%s): his parasols, stalls, planters and kiosk are left "
                   u"out" % (os.path.join(gd_, "objects.json"), ex))
        return
    made, same, bad = [], [], []
    for it in items:
        nm = it.get("name") or u"?"
        try:
            if it.get("gsm"):
                path = os.path.join(OBJ_DIR, it["gsm"])
                with open(path, "rb") as f_:
                    raw = f_.read()
                same_, h_ = _part_same(nm, hashlib.sha1(raw).hexdigest(), u"gsm")
                if not same_:
                    ac.t("AddFilesToEmbeddedLibrary", {"files": [{"inputPath": path, "outputPath": u"Aras/%s" % os.path.basename(path),
                                                                  "type": "Object"}], "overwriteExisting": True}, 900.0)
            else:
                with open(os.path.join(gd_, it["script3d"]), encoding="utf-8") as f_:
                    s3 = f_.read()
                s2 = GDL2D_OBJ
                if it.get("script2d"):
                    with open(os.path.join(gd_, it["script2d"]), encoding="utf-8") as f_:
                        s2 = f_.read()
                pic = None
                if it.get("picture"):
                    with open(os.path.join(gd_, it["picture"]), "rb") as f_:
                        pic = f_.read()
                same_, h_ = _part_same(nm, s3 + (hashlib.sha1(pic).hexdigest() if pic else u""), s2)
                if not same_:
                    if pic:                               # its texture: a picture file beside the part, named in its script
                        ac.t("AddFilesToEmbeddedLibrary", {"files": [{"inputPath": os.path.join(gd_, it["picture"]),
                                                                      "outputPath": u"Aras/%s" % it["picture"], "type": "Pict"}],
                                                           "overwriteExisting": True}, 900.0)
                    r_ = ac.t("CreateLibraryParts", {"libraryParts": [dict(
                        name=nm, parentName=LIB_PAR[0] or u"Model Element", path=u"Aras/%s.gsm" % nm, script3D=s3, script2D=s2,
                        a=it["a"], b=it["b"], parameters=[dict(name="ZZYZX", type="Length", value=it["zzyzx"])])],
                        "overwriteExisting": True}, 900.0)
                    e = (r_.get("libraryParts") or [None])[0]
                    if not isinstance(e, dict) or e.get("error"):
                        raise RuntimeError(json.dumps(e)[:300])
            if same_:
                same.append(nm)
            else:
                _part_sent(nm, h_)
                made.append(nm)
            if it.get("a") and it.get("b"):
                OBJ_SIZE[nm] = (float(it["a"]), float(it["b"]), float(it.get("foot") or 0.0))
            if it.get("kind"):
                OBJ_KIND[it["kind"]] = nm
        except Exception as ex:
            if _ac_gone(ex):
                raise
            bad.append(u"%s (%s)" % (nm, str(ex)[:200]))
    log.append(u"Aras's objects (v2.16ai, embedded library folder Aras): %d made (%s), %d already in the project with the "
               u"same content (%s)%s" % (len(made), u", ".join(made) or u"none", len(same), u", ".join(same) or u"none",
                                         u"; FLAG not made: " + u"; ".join(bad) if bad else u""))


def _lib_sym(names, log):
    """v2.16af: the Archicad library parts for his symbol layers that are loaded in this Archicad (SYMLIB)"""
    SYMLIB.clear()
    for k_, (nm_, off_) in SYM_LIB.items():
        if nm_ in names:
            SYMLIB[k_] = (nm_, off_)
    lost_ = []
    for k_, nm_ in sorted(OBJ_KIND.items()):              # v2.16al: his own objects, by the kind objects.json gives
        if nm_ in names:
            SYMLIB[k_] = (nm_, SYM_OFF.get(nm_, (0.0, 0.0)))
        else:
            lost_.append(u"%s (%s)" % (nm_, k_))
    if lost_:
        log.append(u"FLAG Aras's objects (v2.16al): made, but not among the loaded library parts: %s" % u", ".join(lost_))
    nl = [(n_, (n_ or u"").lower()) for n_ in names if n_ and not (n_ or u"").startswith((u"BGA ", u"Bergama "))]
    for k_, words in SYM_MISSING.items():                 # a part Aras added for a kind the library lacks
        if k_ in SYMLIB:
            continue
        for w_ in words:
            c_ = sorted((n_ for n_, l_ in nl if re.search(u"(^|[^a-z])" + re.escape(w_) + u"($|[^a-z])", l_)),
                        key=lambda n_: (len(n_), n_))
            if c_:
                SYMLIB[k_] = (c_[0], SYM_OFF.get(c_[0], (0.0, 0.0)))
                break
    SYMLIB["people"] = [n_ for n_ in SYM_PEOPLE if n_ in names]
    SYMLIB["courts"] = [(l_, n_) for l_, n_ in SYM_COURTS if n_ in names]
    log.append(u"symbol layers (v2.16af): Archicad library parts used at their own real size: %s; people: %s; courts: "
               u"%s; no part loaded for: %s (those symbols are left out until Aras adds an object)" % (
                   u", ".join(u"%s -> %s" % (k_, v_[0]) for k_, v_ in sorted(SYMLIB.items()) if isinstance(v_, tuple)) or u"none",
                   u", ".join(SYMLIB["people"]) or u"none", u", ".join(n_ for _l, n_ in SYMLIB["courts"]) or u"none",
                   u", ".join(k_ for k_ in sorted(set(list(SYM_LIB) + list(SYM_MISSING))) if k_ not in SYMLIB) or u"none"))


def _sym_spots(g, sa, sb):
    """v2.16af: the spots of one picture's objects: a grid sa m along its long side and sb m across it, centred in its
    box, only spots on its painted area; a picture smaller than one grid cell has one spot, its middle"""
    if sa <= 0 or sb <= 0:
        return [g["c"]]
    S_ = _shp()
    nx, ny = max(1, int(g["L"] / sa + 1e-6)), max(1, int(g["W"] / sb + 1e-6))
    ca, sn = math.cos(g["ang"]), math.sin(g["ang"])
    U = g["U"].buffer(0.3) if S_ else None
    out = []
    for i in range(nx):
        for j in range(ny):
            a, b = (i - (nx - 1) / 2.0) * sa, (j - (ny - 1) / 2.0) * sb
            p = (g["c"][0] + a * ca - b * sn, g["c"][1] + a * sn + b * ca)
            if nx * ny == 1 or U is None or U.contains(S_[1].Point(p)):
                out.append(p)
    return out or [g["c"]]


def sym_objects(xy, z0, gz, ins, free, log):
    """v2.16af: (furniture items, people items) of his symbol layers for CreateObjects: per picture real-size library
    objects on a grid inside its footprint (SYM_KIND); people as standing figures beside the picture's middle"""
    fur, ppl, n_k, n_miss, n_out, n_bld = [], [], {}, {}, 0, 0
    placed, n_over, S_ = [], {}, _shp()                   # v2.16ai: footprints of his own objects placed so far
    n_fall = {}                                           # v2.16ak: kind -> [count deeper than SYM_FALL_M in the ground, deepest m]
    for g in SYM_PLAN:
        kd = SYM_KIND.get(g["kind"])
        if not kd:
            continue
        ca, sn = math.cos(g["ang"]), math.sin(g["ang"])
        # v2.16ai: his own objects have a real size (OBJ_SIZE): the grid of the picture is at least the object + room to
        # walk; in a SYM_ROW picture the kinds stand side by side across the row (v2.16af put the stall and the
        # parasol on ONE spot: 63 pairs, the dump of 27 Nov 2026); a bench under a parasol stands beside its foot
        sized = [(lk_, OBJ_SIZE[SYMLIB[lk_][0]]) for lk_ in kd[0]
                 if isinstance(SYMLIB.get(lk_), tuple) and SYMLIB[lk_][0] in OBJ_SIZE]
        sa_, sb_, shift = kd[1], kd[2], {}
        if sized and sa_ > 0:
            sa_ = max(sa_, max(z_[0] for _l, z_ in sized) + SYM_GAP_M)
            if g["kind"] in SYM_ROW:
                tot_ = sum(z_[1] + SYM_GAP_M for _l, z_ in sized)
                sb_, o_ = max(sb_, tot_), -tot_ / 2.0
                for lk_, z_ in sized:
                    shift[lk_] = o_ + (z_[1] + SYM_GAP_M) / 2.0
                    o_ += z_[1] + SYM_GAP_M
            else:
                sb_ = max(sb_, max(z_[1] for _l, z_ in sized) + SYM_GAP_M)
        foot_ = max([z_[2] for _l, z_ in sized] or [0.0])
        if foot_ > 0 and "bench" in kd[0] and "bench" not in shift:
            shift["bench"] = foot_ + SYM_BENCH_D / 2.0 + 0.1
        spots = _sym_spots(g, sa_, sb_)
        own_ = {}                                         # v2.16aj: spot of this picture -> its parasol
        for lk in kd[0]:
            if lk == "shrub":
                part, off, dim = (LIBN.get("shrub"), (0.0, 0.0), dict(x=SHRUB_D_M, y=SHRUB_D_M, z=SHRUB_H_M))
            elif lk == "court":
                part = next((n_ for l_, n_ in SYMLIB.get("courts") or [] if g["L"] >= l_), None)
                off = (0.0, 0.0)                          # his drawn box = the court's lines + the part's run-off
                dim = dict(x=round(g["L"] - 2 * SYM_COURT_RUN, 2), y=round(g["W"] - 2 * SYM_COURT_RUN, 2), z=1.0)
                if dim["y"] < 3.0:
                    part = None
            else:
                part, off = SYMLIB.get(lk) or (None, None)
                dim = None
            if not part:
                n_miss[lk] = n_miss.get(lk, 0) + len(spots)
                continue
            for si, p in enumerate(spots):
                if shift.get(lk):
                    p = (p[0] - shift[lk] * sn, p[1] + shift[lk] * ca)
                bx_ = OBJ_SIZE.get(part) or SYM_BOX.get(part)
                if bx_:                                   # v2.16aj: on the lowest surface under what it stands on
                    hx_, hy_ = (bx_[2], bx_[2]) if len(bx_) > 2 and bx_[2] > 0 else (bx_[0] / 2.0, bx_[1] / 2.0)
                    z, fall_ = _stand(gz, p, g["ang"], hx_, hy_)
                else:
                    z, fall_ = gz(p), 0.0
                if z is None or not ins(p):
                    n_out += 1
                    continue
                hb_ = (hx_, hy_) if bx_ else (0.0, 0.0)          # v2.16am (Desktop check of v2.16al: a bench half on a
                if any(_bld_clash((p[0] + x_ * ca - y_ * sn, p[1] + x_ * sn + y_ * ca), 0.0)   # node plinth): its
                       for x_ in (-hb_[0], 0.0, hb_[0]) for y_ in (-hb_[1], 0.0, hb_[1])):       # 9 points clear of
                    n_bld += 1                                   # every house and node building
                    continue
                fp_ = None
                if part in OBJ_SIZE and S_:               # v2.16ai: never on another of his objects (real footprints)
                    hx_, hy_ = OBJ_SIZE[part][0] / 2.0, OBJ_SIZE[part][1] / 2.0
                    fp_ = S_[1].Polygon([(p[0] + x_ * ca - y_ * sn, p[1] + x_ * sn + y_ * ca)
                                         for x_, y_ in ((-hx_, -hy_), (hx_, -hy_), (hx_, hy_), (-hx_, hy_))])
                    if any(fp_.distance(q_) < SYM_GAP_M / 2.0 for q_ in placed):
                        n_over[lk] = n_over.get(lk, 0) + 1
                        continue
                if lk != "court" and not free(p, 0.4 if lk == "shrub" else 0.9,   # v2.16aj: a bench beside its own
                                              own_.get(si) if lk == "bench" and "bench" in shift else None):   # parasol
                    n_out += 1
                    continue
                if fp_ is not None:
                    placed.append(fp_)
                if lk == "parasol":
                    own_[si] = p
                if fall_ > SYM_FALL_M:                    # v2.16ak: kept (Aras): counted for the log only
                    f_ = n_fall.setdefault(lk, [0, 0.0])
                    f_[0], f_[1] = f_[0] + 1, max(f_[1], fall_)
                a_ = g["ang"]                             # a sized court part's long side is its x axis
                o = (p[0] - (off[0] * math.cos(a_) - off[1] * math.sin(a_)), p[1] - (off[0] * math.sin(a_) + off[1] * math.cos(a_)))
                d_ = dict(libraryPartName=part, coordinates=dict(xy(o), z=round(z - z0, 3)), angle=round(a_, 4))
                if dim:
                    d_["dimensions"] = dim
                fur.append(d_)
                n_k[lk] = n_k.get(lk, 0) + 1
        nppl = g["people"] if g["kind"] != "person" else max(1, g["people"])
        for i in range(nppl if SYMLIB.get("people") else 0):
            j1, j2 = _jit(g["c"][0] + i, g["c"][1])
            b = (g["W"] / 2.0 + 0.6) if g["kind"] != "person" else 0.0   # beside the furniture, not in it
            p = (g["c"][0] + (i - (nppl - 1) / 2.0) * 0.9 * ca - b * sn, g["c"][1] + (i - (nppl - 1) / 2.0) * 0.9 * sn + b * ca)
            z = gz(p)
            if z is None or not ins(p):
                n_out += 1
                continue
            ppl.append(dict(libraryPartName=SYMLIB["people"][int(j1 * 997) % len(SYMLIB["people"])],
                            coordinates=dict(xy(p), z=round(z - z0, 3)), angle=round(2 * math.pi * j2, 4)))
        if nppl and not SYMLIB.get("people"):
            n_miss["people"] = n_miss.get("people", 0) + nppl
    SYM_N.update(objects=len(fur), people=len(ppl))
    log.append(u"symbol layers (v2.16am): %d spot(s) left out: the object would stand on a house or a node building"
               % n_bld)
    log.append(u"symbol layers (v2.16af): %d library object(s) at real size (%s) and %d people (on the layer shown only in "
               u"sections and elevations) from %d of his pictures; %d spot(s) left out (off the ground, outside "
               u"site_alan or on another object); spacing ASSUMED" % (
                   len(fur), u", ".join(u"%s %d" % kv for kv in sorted(n_k.items())) or u"none", len(ppl), len(SYM_PLAN),
                   n_out))
    if OBJ_SIZE:
        log.append(u"symbol layers (v2.16ai): Aras's own objects stand at their real size: grid of a picture = the object "
                   u"+ %.1f m (ASSUMED), a stall with its parasol beside it across the row, a bench beside the foot of its "
                   u"parasol; %d footprint(s) placed, left out because closer than %.1f m to another of his objects: %s" % (
                       SYM_GAP_M, len(placed), SYM_GAP_M / 2.0,
                       u", ".join(u"%s %d" % kv for kv in sorted(n_over.items())) or u"none"))
    if n_fall:
        log.append(u"symbol layers (v2.16ak): every object stands on the lowest surface under what it stands on, none is "
                   u"left out for the slope (Aras 27 Nov 2026); uphill side more than %.2f m in the ground: %s" % (
                       SYM_FALL_M, u", ".join(u"%s %d (deepest %.2f m)" % (k_, v_[0], v_[1]) for k_, v_ in sorted(n_fall.items()))))
    if n_miss:
        log.append(u"FLAG symbol layers (v2.16af): no library object for %s: left out (Aras provides the objects)" % (
            u", ".join(u"%s %d" % kv for kv in sorted(n_miss.items()))))
    return fur, ppl


def build_site(ac, miss, log, xy, z0, tin, ox, oy, pieces):
    """his pieces as slabs on their exact outlines, top at the survey ground under their middle (+ MP_SLABS rise)"""
    del SITE_REC[:]
    del SITE_TOP[:]
    TIER_N[:] = [0, 0]
    SEAT_N[:] = [0, 0, 0, 0, 0]
    if not pieces or "CreateSlabs" in miss:
        return []
    data, keep, n_noz = [], [], 0
    stairs_, seat_why = [], []                            # v2.16af
    n_solid = 0
    n_hist_dk = 0                                          # v1.69
    zs_known = []
    n_cov = 0
    for nm, R, H in pieces:
        if COVER_ON[0] and nm in COVER_LAYERS:             # v1.88: built as a ground cover (build_covers)
            n_cov += 1
            continue
        c = (sum(q[0] for q in H) / len(H), sum(q[1] for q in H) / len(H))
        g = tin.z(c[0] - ox, c[1] - oy)
        if g is None:
            gs = [tin.z(q[0] - ox, q[1] - oy) for q in H]
            gs = [x for x in gs if x is not None]
            g = min(gs) if gs else None
        if g is None:
            n_noz += 1
            continue
        zs_known.append(g)
        th, up = MP_SLABS[nm]
        if nm == "kopruler" and any(math.hypot(c[0] - hp[0], c[1] - hp[1]) < 30.0 for _hn, hp, _hk, _hw in HIST_BRIDGES):
            n_hist_dk += 1                                 # v1.69: the historic bridge is built with its own deck
            continue
        if nm == "kopruler":                               # v1.21: deck top = the highest ground under it (banks)
            gb = [tin.z(q[0] - ox, q[1] - oy) for q in H]
            gb = [x for x in gb if x is not None]
            g = max(gb) if gb else g
        sp_ = None
        if nm in TIER_KEYS or nm == "sym_amphi":           # v2.16af: seating rows + stairs (Aras 27 Nov 06:45-06:58 UTC)
            try:
                sp_ = _seat_plan(H, lambda q: tin.z(q[0] - ox, q[1] - oy))
            except Exception as ex:
                log.append(u"FLAG seating (v2.16af): the piece at %.1f,%.1f not planned (%s: %s)" % (
                    c[0], c[1], type(ex).__name__, ex))
            if sp_ is None and nm == "sym_amphi":
                log.append(u"FLAG seating (v2.16af): his half-round at %.1f,%.1f not built (no plan)" % (c[0], c[1]))
                continue
        if sp_ is not None:
            for P, top in sp_["pieces"]:
                data.append(dict(level=round(top - z0, 3), thickness=round(max(SEAT_UNDER_M, top - sp_["bot"]), 3),
                                 polygonCoordinates=[xy(q) for q in P], _mat=PIECE_KEY.get(id(H))))
                keep.append(None)
                SITE_TOP.append((min(q[0] for q in P), min(q[1] for q in P), max(q[0] for q in P),
                                 max(q[1] for q in P), list(P), top, True))
            for a_, b_, bz_, nr_ in sp_["stairs"]:        # the flight lies to the RIGHT of its baseline (Desktop test,
                l_ = math.hypot(b_[0] - a_[0], b_[1] - a_[1]) or 1e-9          # 27 Nov 2026): the baseline is the
                lx, ly = -(b_[1] - a_[1]) / l_ * SEAT_STAIR_W / 2.0, (b_[0] - a_[0]) / l_ * SEAT_STAIR_W / 2.0   # left edge
                stairs_.append(dict(baseLinePoints=[xy((a_[0] + lx, a_[1] + ly)), xy((b_[0] + lx, b_[1] + ly))],
                                    zCoordinate=round(bz_ - z0, 3), totalHeight=round(nr_ * SEAT_H, 3),
                                    flightWidth=SEAT_STAIR_W, stepNum=3 * nr_, riserHeight=SEAT_STEP_H,
                                    treadDepth=SEAT_STEP_D))
            SEAT_N[0] += 1
            SEAT_N[1] += sp_["rows"]
            SEAT_N[3] += 1 if sp_["flat"] else 0
            seat_why.append(u"%.0f,%.0f %s" % (c[0], c[1], sp_["why"]))
            continue
        if nm in TIER_KEYS and RIVER_PTS:                  # v1.19: seating tiers down to the river (v2.16af: only
            SEAT_N[4] += 1                                 # where the rows could not be planned: no shapely)
            r = min(RIVER_PTS, key=lambda q: (q[0] - c[0]) ** 2 + (q[1] - c[1]) ** 2)
            d = math.hypot(c[0] - r[0], c[1] - r[1])
            if d > 0.01:
                u = ((c[0] - r[0]) / d, (c[1] - r[1]) / d)         # pointing away from the river
                ts = [q[0] * u[0] + q[1] * u[1] for q in H]
                gs = [tin.z(q[0] - ox, q[1] - oy) for q in H]
                gs = [x for x in gs if x is not None] or [g]
                lo, hi = min(gs), max(gs)
                k, t = 0, min(ts)
                while t < max(ts) - 0.05:
                    P = _clip(H, u, t, min(t + TIER_D, max(ts)))
                    if len(P) >= 3 and abs(area(P)) > 0.05:
                        top = min(lo + (k + 1) * TIER_H, max(hi, lo + TIER_H))
                        data.append(dict(level=round(top - z0, 3), thickness=round(max(0.4, top - lo + 0.4), 3),
                                         polygonCoordinates=[xy(q) for q in P], _mat=PIECE_KEY.get(id(H))))
                        keep.append(None)
                        TIER_N[0] += 1
                        SITE_TOP.append((min(q[0] for q in P), min(q[1] for q in P), max(q[0] for q in P),
                                         max(q[1] for q in P), list(P), top, nm in COVER_SOLID))
                    k, t = k + 1, t + TIER_D
                TIER_N[1] += 1
                continue
        if COVER_ON[0] and nm in COVER_SOLID:              # v2.16ac (Desktop check of v2.16ab, 27 Nov 2026: up to 1.3 m
            # of air beside / under his flat slabs on sloping ground): the ground under such a slab is cut down to the
            # lowest ground on its outline (cover_plan), so the slab is a solid mass from its top down to there
            # (ASSUMED: a terrace on a slope is filled, its sides are walls), not a 0.40 m plate over a pit
            gl_ = [x for x in [tin.z(q[0] - ox, q[1] - oy) for q in list(H) + list(R)] if x is not None]
            if gl_ and g + up - min(gl_) > th:
                th = round(g + up - min(gl_), 3)
                n_solid += 1
        data.append(dict(level=round(g + up - z0, 3), thickness=th, polygonCoordinates=[xy(q) for q in H],
                         _mat=PIECE_KEY.get(id(H))))                       # v1.18: his legend material
        keep.append((nm, R))
        if nm != "kopruler":                               # v2.16ab: what stands inside it stands ON it (not a bridge
            SITE_TOP.append((min(q[0] for q in H), min(q[1] for q in H), max(q[0] for q in H),   # deck: its ground
                             max(q[1] for q in H), list(H), g + up, nm in COVER_SOLID))            # is far below)
    gs_ = [None] * len(data)                               # v1.46: sure pieces in one call, each unsure layer its own
    for lab_ in [None] + sorted(set(kp[0] for kp in keep if kp and kp[0] in MP_UNSURE)):
        ix_ = [i for i, kp in enumerate(keep) if (kp[0] if kp and kp[0] in MP_UNSURE else None) == lab_]
        if not ix_:
            continue
        r_ = ac.create("CreateSlabs", "slabsData", [data[i] for i in ix_],
                       u"masterplan pieces (his outlines)" if lab_ is None else
                       u"masterplan unsure %s: best guess %s" % (lab_, MP_UNSURE[lab_]))
        for i, g_ in zip(ix_, r_):
            gs_[i] = g_
    n_uns = dict((k_, sum(1 for kp, g_ in zip(keep, gs_) if g_ and kp and kp[0] == k_)) for k_ in MP_UNSURE)
    log.append(u"masterplan unsure layers (v1.46, each on its own \"BGA ? unsure\" layer, best guess built): %s" % (
        u"; ".join(u"%s %d (%s)" % (k_, n_, MP_UNSURE[k_]) for k_, n_ in sorted(n_uns.items())) or u"none"))
    _reg_ops([None if (kp and kp[0] == "kopruler") else g_ for g_, kp in zip(gs_, keep)], data)   # v1.29: a bridge
    # deck spans the river: it neither cuts the bed nor gets retaining walls
    for g_, kp in zip(gs_, keep):
        if g_ and kp:                                      # v1.19: tiers are his outline cut, not checked whole
            SITE_REC.append((g_, kp[0], kp[1]))
    if SEAT_N[0]:                                          # v2.16af
        log.append(u"seating (v2.16af, Aras 27 Nov 2026: rows %.2f m deep x %.2f m high, slabs; stairs %.0f x %.0f cm at "
                   u"both ends and the middle, Stair tool, %.2f m wide ASSUMED): %d piece(s) (his river steps and his "
                   u"half-round) as %d row slab(s), %d built flat (no level to step), %d the v1.19 way: %s" % (
                       SEAT_D, SEAT_H, 100 * SEAT_STEP_D, 100 * SEAT_STEP_H, SEAT_STAIR_W, SEAT_N[0], SEAT_N[1],
                       SEAT_N[3], SEAT_N[4], u"; ".join(seat_why)))
    if stairs_:
        if ac.has("CreateStairs"):
            gst_ = ac.create("CreateStairs", "stairsData", stairs_, u"seating stairs (Stair tool, 30 x 15 cm)")
            SEAT_N[2] = sum(1 for g_ in gst_ if g_)
            made_st = [g_ for g_ in gst_ if g_]
            log.append(u"seating stairs (v2.16af): %d of %d made with the Stair tool (3 steps per row; from the lowest "
                       u"level up to the top level of their stretch)%s" % (
                           SEAT_N[2], len(stairs_), u"" if SEAT_N[2] == len(stairs_) else
                           u"; %d refused or in the other file" % (len(stairs_) - SEAT_N[2])))
        else:
            made_st = []
            log.append(u"FLAG seating stairs (v2.16af): this Tapir has no CreateStairs: %d stair(s) not built" % len(stairs_))
    else:
        made_st = []
    if TIER_N[1]:
        log.append(u"stepped terraces: %d pieces as %d seating tiers (%.2f m deep x %.2f m high = 4 steps of 12 x 30 cm "
                   u"merged, Aras 19:09 + 19:13 UTC), stepping down toward his river outline; stair aisles not placed" % (
                       TIER_N[1], TIER_N[0], TIER_D, TIER_H))
    elif not SEAT_N[0] and any(n_ in TIER_KEYS for n_, _R, _H in pieces):   # v2.16ag: not when the rows are built
        log.append(u"FLAG stepped terraces built flat: no river outline (su_outline) in the MasterplanBase cache")
    if n_solid:                                            # v2.16ac
        log.append(u"masterplan (v2.16ac): %d of his slabs on sloping ground made solid down to the lowest ground on "
                   u"their outline (no air under them; ASSUMED)" % n_solid)
    if n_noz:
        log.append(u"masterplan: %d piece(s) outside the surveyed ground (no height): not built" % n_noz)
    if n_cov:
        log.append(u"masterplan (v1.88): %d surface piece(s) built as ground covers, not as flat slabs" % n_cov)
    if n_hist_dk:                                          # v1.69
        log.append(u"masterplan: %d bridge outline(s) over a historic bridge not built as a second deck (the arches carry "
                   u"their own)" % n_hist_dk)
    return [g_ for g_ in gs_ if g_] + made_st


def site_accuracy(ac, log, ox, oy):
    """v1.16: every masterplan slab read back from Archicad; per piece the largest distance from one of his points to
    the Archicad outline (m); report per layer, FLAG over MP_TOL_M, written to cached/bergama_archicad/mp_accuracy.json"""
    if not SITE_REC:
        return
    if not ac.has("GetDetailsOfElements"):
        log.append(u"FLAG masterplan accuracy: Tapir has no GetDetailsOfElements: not measured")
        return
    res, n_read = [], 0

    def pts(o, acc):
        if isinstance(o, dict):
            if "x" in o and "y" in o and isinstance(o["x"], (int, float)):
                acc.append((o["x"] + ox, o["y"] + oy))
            for v in o.values():
                pts(v, acc)
        elif isinstance(o, list):
            for v in o:
                pts(v, acc)
    for i in range(0, len(SITE_REC), CHUNK):
        part = SITE_REC[i:i + CHUNK]
        try:
            d = ac.t("GetDetailsOfElements", {"elements": [{"elementId": {"guid": g}} for g, _n, _R in part]})
            lst = d.get("detailsOfElements") or []
        except Exception as ex:
            log.append(u"FLAG masterplan accuracy: read-back failed (%s)" % ex)
            return
        for (g, nm, R), det in zip(part, lst):
            P = []
            pts(det, P)
            if len(P) < 3:
                continue
            n_read += 1
            off = max(min(_seg_dist(p, P[j - 1], P[j]) for j in range(len(P))) for p in R)
            res.append((nm, g, off))
    by = {}
    for nm, g, off in res:
        by.setdefault(nm, []).append(off)
    bad = [(nm, g, off) for nm, g, off in res if off > MP_TOL_M]
    log.append(u"masterplan accuracy (Archicad vs master.svg, m): %s; %d of %d pieces read back" % (
        u"; ".join(u"%s n %d max %.3f mean %.3f" % (k, len(v), max(v), sum(v) / len(v)) for k, v in sorted(by.items())),
        n_read, len(SITE_REC)))
    if bad:
        log.append(u"FLAG masterplan accuracy: %d piece(s) more than %.2f m off his drawing, worst %s %.3f m" % (
            len(bad), MP_TOL_M, max(bad, key=lambda b: b[2])[0], max(b[2] for b in bad)))
    try:
        with open(os.path.join(CACHE_DIR, "mp_accuracy.json"), "w", encoding="utf-8") as f:
            json.dump(dict(version=VERSION, tol_m=MP_TOL_M, per_layer=dict((k, dict(n=len(v), max=max(v),
                                                                                     mean=sum(v) / len(v)))
                                                                           for k, v in by.items()),
                           over_tol=[dict(layer=nm, guid=g, off_m=round(off, 4)) for nm, g, off in bad]), f, indent=1)
    except Exception as ex:
        log.append(u"FLAG mp_accuracy.json not written (%s)" % ex)


QA_FILE = os.path.join(BERGAMA_ROOT, "cached", "bergama_archicad_site", "qa_v2_02.json")   # v2.02


def _qa_report(ac, log):
    """v2.02: read-only QA at the end of the run (log + QA_FILE): terrain overlaps by label pair, house wall ends that
    meet no wall, GDL parameters of one tree / window / door"""
    kind = lambda w_: re.split(r"\d", w_ or u"", 1)[0].strip(u" ,:(") or u"?"
    out = {}
    # (1) terrain meshes overlapping in plan
    try:
        from shapely.geometry import Polygon as P_
        from shapely.strtree import STRtree as T_
        polys, labs = [], []
        for g, (nm, key, it, what) in SRC_OF.items():
            if nm != "CreateMeshes" or part_of(what) != "terrain" or not isinstance(it, dict):
                continue
            pc = [(q["x"], q["y"]) for q in it.get("polygonCoordinates") or [] if isinstance(q, dict)]
            if len(pc) >= 3:
                pg = P_(pc).buffer(0)
                if not pg.is_empty:
                    polys.append(pg)
                    labs.append(kind(what))
        tree, pairs = T_(polys), {}
        for i, pg in enumerate(polys):
            for j in tree.query(pg):
                j = int(j)
                if j <= i:
                    continue
                a_ = pg.intersection(polys[j]).area
                if a_ > 0.01:
                    k_ = u" + ".join(sorted((labs[i], labs[j])))
                    n_, s_ = pairs.get(k_, (0, 0.0))
                    pairs[k_] = (n_ + 1, s_ + a_)
        out["terrain_overlaps"] = dict((k_, dict(pairs=n_, m2=round(s_, 1))) for k_, (n_, s_) in pairs.items())
        log.append(u"QA (v2.02) terrain meshes overlapping in plan: %d pairs, %.0f m2: %s" % (
            sum(v[0] for v in pairs.values()), sum(v[1] for v in pairs.values()), u"; ".join(
                u"%s %d (%.0f m2)" % (k_, n_, s_) for k_, (n_, s_) in sorted(pairs.items(), key=lambda kv: -kv[1][0]))
            or u"none"))
    except Exception as ex:
        log.append(u"FLAG QA (v2.02) terrain overlaps not checked (%s)" % ex)
    # (2) house wall ends that meet no other wall (5 cm in plan, overlapping in height)
    try:
        W = []
        for g, (nm, key, it, what) in SRC_OF.items():
            if nm == "CreateWalls" and part_of(what) == "houses" and isinstance(it, dict) and \
                    it.get("begCoordinate") and it.get("endCoordinate"):
                z_ = float(it.get("zCoordinate") or 0.0)
                W.append(((it["begCoordinate"]["x"], it["begCoordinate"]["y"]),
                          (it["endCoordinate"]["x"], it["endCoordinate"]["y"]), z_, z_ + float(it.get("height") or 3.0)))
        ix = {}
        for k, (a, b, z0_, z1_) in enumerate(W):
            for cx in range(int(min(a[0], b[0]) // 10) - 1, int(max(a[0], b[0]) // 10) + 2):
                for cy in range(int(min(a[1], b[1]) // 10) - 1, int(max(a[1], b[1]) // 10) + 2):
                    ix.setdefault((cx, cy), []).append(k)
        gaps = []
        GAP_WHY = {}
        for k, (a, b, z0_, z1_) in enumerate(W):
            for p in (a, b):
                near = ix.get((int(p[0] // 10), int(p[1] // 10)), [])
                if not any(m != k and W[m][2] < z1_ - 0.01 and W[m][3] > z0_ + 0.01 and
                           _seg_dist(p, W[m][0], W[m][1]) <= 0.05 for m in near):
                    gaps.append((round(p[0], 2), round(p[1], 2), round(z0_, 2)))
                    d_any = min([_seg_dist(p, W[m][0], W[m][1]) for m in near if m != k] or [99.0])   # v2.05: why
                    d_z = min([_seg_dist(p, W[m][0], W[m][1]) for m in near if m != k and W[m][2] < z1_ - 0.01
                               and W[m][3] > z0_ + 0.01] or [99.0])
                    why = (u"wall within 5 cm at another height" if d_any <= 0.05 else
                           u"nearest wall 5-50 cm away" if d_z <= 0.50 else u"no wall within 50 cm")
                    if d_any > 0.05 and d_z <= 0.50:      # v2.07: how the nearest wall lies
                        m_ = min((m for m in near if m != k and W[m][2] < z1_ - 0.01 and W[m][3] > z0_ + 0.01),
                                 key=lambda m: _seg_dist(p, W[m][0], W[m][1]))
                        q_ = b if p is a else a
                        u_ = (p[0] - q_[0], p[1] - q_[1])
                        d2_ = (W[m_][1][0] - W[m_][0][0], W[m_][1][1] - W[m_][0][1])
                        Lu, Ld = math.hypot(*u_) or 1.0, math.hypot(*d2_) or 1.0
                        if abs(u_[0] * d2_[1] - u_[1] * d2_[0]) / (Lu * Ld) < 0.17:
                            off_ = abs((W[m_][0][0] - p[0]) * u_[1] - (W[m_][0][1] - p[1]) * u_[0]) / Lu
                            why += u", parallel in line" if off_ <= 0.05 else u", parallel side by side"
                        else:
                            den_ = u_[0] * d2_[1] - u_[1] * d2_[0]
                            t_ = ((W[m_][0][0] - p[0]) * d2_[1] - (W[m_][0][1] - p[1]) * d2_[0]) / den_
                            X_ = (p[0] + u_[0] * t_, p[1] + u_[1] * t_)
                            s2_ = ((X_[0] - W[m_][0][0]) * d2_[0] + (X_[1] - W[m_][0][1]) * d2_[1]) / (Ld * Ld)
                            why += (u", lines cross beyond the other wall" if not -0.02 <= s2_ <= 1.02 else
                                    u", crossing more than 0.60 m along" if abs(t_ * Lu) > 0.60 else u", other")
                    GAP_WHY[why] = GAP_WHY.get(why, 0) + 1
        out["wall_gaps"] = dict(walls=len(W), ends=len(gaps), why=dict(GAP_WHY), places_archicad_m=gaps[:300])
        log.append(u"QA (v2.07) wall ends meeting no wall, by cause: %s" % (
            u"; ".join(u"%s %d" % kv for kv in sorted(GAP_WHY.items(), key=lambda kv: -kv[1])) or u"none"))
        log.append(u"QA (v2.02) house wall ends meeting no other wall: %d of %d ends (%d walls); first (Archicad m): %s" % (
            len(gaps), 2 * len(W), len(W), u", ".join(u"(%.1f, %.1f, z %.1f)" % g_ for g_ in gaps[:8]) or u"none"))
    except Exception as ex:
        log.append(u"FLAG QA (v2.02) wall ends not checked (%s)" % ex)
    # (3) GDL parameters of one tree per library part, one house window, one door
    try:
        pick = {}
        for g, (nm, key, it, what) in SRC_OF.items():
            w_ = (what or u"").lower()
            if nm == "CreateObjects" and w_.startswith(u"tree objects") and isinstance(it, dict):
                pick.setdefault(u"tree: %s" % it.get("libraryPartName"), g)
            elif nm == "CreateWindows" and part_of(what) == "houses":
                pick.setdefault(u"house window", g)
            elif nm == "CreateDoors":
                pick.setdefault(u"door", g)
        if pick:
            r_ = ac.t("GetGDLParametersOfElements", {"elements": [{"elementId": {"guid": g}} for g in pick.values()]})
            out["gdl_parameters"] = dict(zip(pick.keys(), (r_ or {}).get("gdlParametersOfElements") or [r_]))
        log.append(u"QA (v2.02) GDL parameters read for: %s (in %s)" % (u", ".join(pick) or u"none", QA_FILE))
    except Exception as ex:
        log.append(u"FLAG QA (v2.02) GDL parameters not read (%s)" % ex)
    try:
        os.makedirs(os.path.dirname(QA_FILE), exist_ok=True)
        with open(QA_FILE, "w", encoding="utf-8") as f_:
            json.dump(out, f_, indent=1, default=str)
    except Exception as ex:
        log.append(u"FLAG QA (v2.02) file not written (%s)" % ex)


# ================================================================ main
def _heal(ac, log, when):
    """v1.78 (Aras 19 Nov 07:20 "many of the houses are not closed off", 07:26 "Many of those houses misses walls and
    etc."; v1.77 kept 1551 roofs but only 588 roofs were in the model after the pass): every element this pass made or
    kept is looked up in the model; any that is gone is made again (windows / doors on a remade wall follow it)"""
    live = set()
    for ty in CLEAR_TYPES:
        try:
            for e in ac.api("API.GetElementsByType", {"elementType": ty}).get("elements", []):
                if e.get("elementId"):
                    live.add(e["elementId"]["guid"])
        except Exception as ex:
            if ty in OPT_TYPES:                            # v2.11: its elements are not looked for, the rest are
                log.append(u"FLAG check %s: %s not listed (%s): its elements taken as present" % (when, ty, ex))
                live.update(g for g in SRC_OF if TYPE_OF.get(SRC_OF[g][0]) == ty)
                continue
            log.append(u"FLAG check %s: %s not listed (%s): vanished elements not looked for" % (when, ty, ex))
            return
    gone = [g for g in SRC_OF if g not in live]
    if not gone:
        log.append(u"check %s: all %d element(s) of this pass are in the model" % (when, len(SRC_OF)))
        return
    by_ty = {}
    for g in gone:
        by_ty[TYPE_OF.get(SRC_OF[g][0], u"?")] = by_ty.get(TYPE_OF.get(SRC_OF[g][0], u"?"), 0) + 1
    remap, n_new = {}, 0
    order = sorted(gone, key=lambda g: 1 if SRC_OF[g][0] in ("CreateWindows", "CreateDoors") else 0)
    groups = []
    for g in order:                                   # walls etc. first, then the windows / doors on them
        nm, key, it, what = SRC_OF[g]
        if groups and groups[-1][0] == (nm, key, what):
            groups[-1][1].append(g)
        else:
            groups.append(((nm, key, what), [g]))
    for (nm, key, what), gs in groups:
        its = []
        for g in gs:
            t_ = json.dumps(SRC_OF[g][2], default=str)
            for o_, n_ in remap.items():
                t_ = t_.replace(o_, n_)
            its.append(json.loads(t_))
        new = ac._create(nm, key, its, what + u" (made again: vanished)")
        for g, it, g2 in zip(gs, its, new):
            SRC_OF.pop(g, None)
            if not g2:
                continue
            remap[g] = g2
            n_new += 1
            NEW_G.add(g2)
            SRC_OF[g2] = (nm, key, it, what)
            PART_G[g2] = PART_G.get(g, part_of(what))
    for it in ITEMS:
        if it[1] in remap:
            it[1] = remap[it[1]]
    for k_, v_ in BGRP.items():
        BGRP[k_] = [remap.get(g, g) for g in v_]
    log.append(u"FLAG check %s: %d element(s) of this pass were gone from the model (%s), %d made again" % (
        when, len(gone), u", ".join(u"%s %d" % kv for kv in sorted(by_ty.items())), n_new))
    return remap


def main():
    t0 = time.time()
    RUN_T0[0] = t0
    CHK_SUM[:] = []
    NET_T[:] = [0.0, 0, None]
    GAPS[:] = []
    NET_C.clear()
    SEO_OPS[:], SEO_TERR[:], CANOPY_REC[:], EXTRA_OPS[:], KERB_OPS[:] = [], [], [], [], []   # v1.27: fresh per run (a re-run in the same Rhino kept old ones)
    KEEP.clear(); ITEMS[:] = []; NEW_G.clear(); SRC_OF.clear(); BUILT_PICK.clear(); BUILT_KEPT.clear(); BUILT_ZG[0] = None; N_KEPT[0] = 0; FOUND_OWN[0] = -1
    LOCKED_BB[:] = []; EXTRA_LINKS[:] = []; TREE_OBJ[:] = []; N_NOTREE[0] = 0; PART_G.clear(); OWN_PART.clear(); BGRP.clear(); N_LOCKSKIP[0] = 0; ROCK_SPIKES[:] = [0, 0, 0]; N_TINONLY[0] = 0; N_RAFT[:] = [0, 0.0]; LINK_T.clear(); PID[0] = None             # v1.44          # v1.34: fresh per run
    log = []
    ac = AC(log)
    try:
        ver = ac.t("GetAddOnVersion").get("version", "?")
    except Exception as ex:
        raise RuntimeError(u"Archicad answers but Tapir does not (%s): install / load the Tapir add-on" % ex)
    log.insert(0, u"TAPIR OK %s (%s)" % (ver, ac.url))
    _set_scope(ac, log)                                   # v1.52: site file or buildings file (by the project name)
    try:                                                  # v1.86 (Aras 09:20 "run intersact command for every
        if ac.has("SetAutoIntersect"):                    # intersection"): Archicad's Auto-Intersection on, so walls,
            ac.t("SetAutoIntersect", {"isOn": True})      # beams and slabs that meet are joined as they are made
            log.append(u"Auto-Intersection (v1.86): on (Tapir has no command to run Intersect on chosen elements)")
        else:
            log.append(u"FLAG Tapir has no SetAutoIntersect: turn on Design > Auto-Intersection by hand")
    except Exception as ex:
        if _ac_gone(ex):
            raise
        log.append(u"FLAG Auto-Intersection not set (%s)" % ex)
    need = ["CreateMeshes", "CreateWalls", "CreateWindows", "CreateRoofs", "CreateSlabs", "CreateSections",
            "CreateLayers", "GetAttributesByType", "DeleteElements", "GetStories", "SetSectionsAndElevationsDetails",
            "GetNavigatorItemTree", "CreateViewMapFolder", "CreateViewsInViewMap", "GetPublisherSets",
            "PublishPublisherSet", "ChangeWindow"]
    miss = [c for c in need if not ac.has(c)]
    if miss:
        log.append(u"FLAG Tapir %s lacks %s: update Tapir (Archicad > Options > Add-On Manager, or the Tapir "
                   u"installer) for the full model; the steps that need them are skipped" % (ver, u", ".join(miss)))
    L_ = load_lib(log)
    S = read_json(os.path.join(BERGAMA_ROOT, "cached", "bergama_sections", "sections.json"), "Sections", log)
    M = read_json(os.path.join(BERGAMA_ROOT, "cached", "bergama_mapbase", "mapbase.json"), "MapBase", log)
    SITE_POLY[:] = [tuple(p[:2]) for p in (M.get("frame") or [])]          # v1.45: site_alan (MapBase frame)
    PARTS.clear()
    if os.path.isfile(PARTS_FILE):                        # v1.45: rebuild switch
        with open(PARTS_FILE, encoding="utf-8") as f_:
            PARTS.update(l_.strip() for l_ in f_ if l_.strip() and not l_.startswith("#"))
    if SCOPE[0] == "buildings":                           # v1.52: the buildings file holds only our buildings
        PARTS.clear()
        PARTS.add("buildings")
    elif SCOPE[0] == "site" and not SITE_BUILDINGS:
        PARTS.discard("buildings")
    log.append(u"site_alan: %s; parts rebuilt: %s" % (
        u" ".join(u"(%.1f, %.1f)" % q for q in SITE_POLY) or u"FLAG not in MapBase: whole survey",
        u", ".join(sorted(PARTS)) if PARTS else u"all"))
    mpb = glob.glob(os.path.join(BERGAMA_ROOT, "cached", "bergama_masterplanbase*", "*.json"))
    log.append(u"MasterplanBase: %s (proposals come in AcBuild v2)" % (mpb[0] if mpb else u"not written yet"))
    cuts = [(c["name"], tuple(c["A"]), tuple(c["B"])) for c in S["cuts"]]
    if not cuts:
        raise RuntimeError(u"sections.json holds no cut: press Sections first")
    ox = round(sum(p[0] for _, a, b in cuts for p in (a, b)) / (2 * len(cuts)), -2)
    oy = round(sum(p[1] for _, a, b in cuts for p in (a, b)) / (2 * len(cuts)), -2)
    _pj = os.path.join(CACHE_DIR, "acbuild.json")
    _sj = os.path.join(BERGAMA_ROOT, "cached", OUT_FOLDER, "acbuild.json")   # v1.52: the site file's record
    if not os.path.isfile(_pj) and SCOPE[0] in ("buildings", "proposal", "context") and os.path.isfile(_sj):
        _pj = _sj                           # v1.52: the buildings file takes the site file's origin (hotlink at 0,0)
    if not os.path.isfile(_pj) and os.path.isfile(OLD_CACHE):
        _pj = OLD_CACHE                     # v1.42: the same origin as the sections project
    if os.path.isfile(_pj):                 # v1.4: one origin for the life of the Archicad project
        with open(_pj, encoding="utf-8") as f:
            _o = json.load(f).get("origin")
        if _o:
            ox, oy = float(_o[0]), float(_o[1])
    log.append(u"Archicad origin = survey (%.0f, %.0f); heights absolute (m above sea level)" % (ox, oy))
    xy = lambda p: {"x": round(p[0] - ox, 3), "y": round(p[1] - oy, 3)}
    ORIGIN[:] = [ox, oy]                                  # v1.83: for the site_alan rule in every create
    GZ_AC[0] = None                                       # v2.13: set once the ground is read

    # ---- rectangles, survey, buildings
    rects = []
    for name, A, B in cuts:
        Ln, u, n = frame(A, B)
        rects.append((name, A, B, Ln, u, n))
    SEC_R[:] = [(r_[1], r_[2]) for r_ in rects]          # v1.66
    OP_PTS.clear()
    allp = [(A[0] + n[0] * d + u[0] * s, A[1] + n[1] * d + u[1] * s)
            for _, A, B, Ln, u, n in rects for d in (-SIDE_M, BACK_M) for s in (0.0, Ln)]
    SP = site_pieces(log)                                 # v1.16: his masterplan pieces in the working area
    allp += [q for R in SEL.get("river") or [] for q in R]   # v1.29: the survey must cover the whole river
    SV = None                                             # v1.44: the survey cache when no Rhino
    if WHOLE_SITE and _in_rhino():
        import Rhino
        if Rhino.RhinoDoc.ActiveDoc.ModelUnitSystem != Rhino.UnitSystem.Meters:
            raise RuntimeError(u"the Rhino model is in %s, not metres: set Rhino to metres WITHOUT scaling, then import "
                               u"Bergama_Altlik.3dm again" % Rhino.RhinoDoc.ActiveDoc.ModelUnitSystem)
    elif WHOLE_SITE:
        if not os.path.isfile(SURVEY_CACHE):
            raise RuntimeError(u"no Rhino and no survey cache (%s): run AcBuild once in Rhino with Bergama_Altlik.3dm "
                               u"(in metres)" % SURVEY_CACHE)
        with open(SURVEY_CACHE, encoding="utf-8") as f:
            SV = json.load(f)
        log.append(u"survey from the cache %s (written %s from Rhino; no Rhino needed)" % (SURVEY_CACHE, SV.get("made")))
    if WHOLE_SITE:                                        # v1.42: the whole survey
        survey = SV["survey"] if SV else L_["read_survey"]((-1e12, -1e12, 1e12, 1e12), log)
        if not SV:                                        # v1.44: floor labels + stair edges (cached with the survey)
            survey["_labels"], survey["_stairs"] = _read_extra(log)
            survey["_sym"] = SYM_READ[0] or {}
        cp_ = [p for nm_ in L_["SURVEY_LAYERS"] if nm_.startswith("EGRI") for pl in survey.get(nm_, []) for p in pl
               if p[2] > 1.0]
        box = (min(p[0] for p in cp_), min(p[1] for p in cp_), max(p[0] for p in cp_), max(p[1] for p in cp_))
        SITE_BOX[:] = list(box)
        if SITE_POLY:                                     # v1.45: only site_alan (+30 m of survey around it)
            box = (min(q[0] for q in SITE_POLY) - 30.0, min(q[1] for q in SITE_POLY) - 30.0,
                   max(q[0] for q in SITE_POLY) + 30.0, max(q[1] for q in SITE_POLY) + 30.0)
            SITE_BOX[:] = [box[0] + 30.0, box[1] + 30.0, box[2] - 30.0, box[3] - 30.0]
        if box[2] - box[0] > 50000.0 or box[3] - box[1] > 50000.0:   # v1.44: millimetres read as metres
            raise RuntimeError(u"the survey extent is %.0f x %.0f m: the Rhino model is not in metres (mm import?)" % (
                box[2] - box[0], box[3] - box[1]))
        log.append(u"WHOLE SITE: survey contour extent x %.1f..%.1f, y %.1f..%.1f (%.0f x %.0f m); survey points "
                   u"outside it left out" % (box[0], box[2], box[1], box[3], box[2] - box[0], box[3] - box[1]))
    else:
        box = (min(p[0] for p in allp), min(p[1] for p in allp), max(p[0] for p in allp), max(p[1] for p in allp))
        survey = L_["read_survey"](box, log)
    spots = {}
    for name in L_["SURVEY_LAYERS"]:
        for pl in survey.get(name, []):
            for p in pl:
                if p[2] > 1.0 and box[0] <= p[0] <= box[2] and box[1] <= p[1] <= box[3]:
                    spots[(int(p[0] // GRID_M), int(p[1] // GRID_M))] = p
    log.append(u"survey heights: %d (one per %.0f m cell)" % (len(spots), GRID_M))
    contours = [pl for name in L_["SURVEY_LAYERS"] if name.startswith("EGRI") for pl in survey.get(name, [])
                if len(pl) >= 2 and min(p[2] for p in pl) > 1.0]

    def inside_cut(p, r):
        s, o = so(p, r[1], r[4], r[5])
        return -1e-6 <= s <= r[3] + 1e-6 and -SIDE_M <= o <= BACK_M

    def inside(p, r):                                     # v1.42: the whole survey extent
        if SITE_POLY:                                     # v1.45: site_alan only
            return _inpoly(p, SITE_POLY)
        if WHOLE_SITE:
            return box[0] <= p[0] <= box[2] and box[1] <= p[1] <= box[3]
        return inside_cut(p, r)
    pts = list(spots.values())
    tp_ = [(p[0] - ox, p[1] - oy, p[2]) for p in pts]
    if SV and SV.get("n") == len(pts) and SV.get("origin") == [ox, oy] and SV.get("tri"):
        tin = _tin_from(L_, tp_, SV["tri"])               # v1.44: no Grasshopper
    elif SV:
        raise RuntimeError(u"the survey cache does not match (points or origin): run AcBuild once in Rhino")
    else:
        tin = L_["Tin"](tp_)
        if WHOLE_SITE:                                    # v1.44: cache for the Rhino-free runs
            try:
                os.makedirs(os.path.dirname(SURVEY_CACHE), exist_ok=True)
                with open(SURVEY_CACHE + ".tmp", "w", encoding="utf-8") as f:
                    json.dump(dict(made=time.strftime("%Y-%m-%d %H:%M:%S"), n=len(pts), origin=[ox, oy],
                                   survey=survey, tri=[list(t) for t in tin.t]), f)
                os.replace(SURVEY_CACHE + ".tmp", SURVEY_CACHE)
                log.append(u"survey cached for Rhino-free runs: %s (%d points, %d triangles)" % (
                    SURVEY_CACHE, len(pts), len(tin.t)))
            except Exception as ex:
                log.append(u"FLAG survey cache not written (%s)" % ex)
    _smooth_flat(tin, contours, ox, oy, log)              # v2.11ag
    GZ_AC[0] = lambda c, tin=tin: tin.z(c[0], c[1])        # v2.13: Archicad plan point = survey - (ox, oy) = tin's
    if _smooth_ground(tin, log):                          # v2.13: every survey height checked against the smoothed
        pts = [(p[0], p[1], tin.z(p[0] - ox, p[1] - oy) if tin.z(p[0] - ox, p[1] - oy) is not None else p[2])
               for p in pts]                              # ground (no raw bumps come back through the checks)
    zmin_all = min(p[2] for p in pts) if pts else 0.0
    bld, skipped = [], 0
    LB_ = {}                                              # v1.44: survey floor labels by 20 m cell
    for v_, lx_, ly_ in (survey.get("_labels") or []):
        LB_.setdefault((int(lx_ // 20), int(ly_ // 20)), []).append((v_, lx_, ly_))
    n_lab, n_labdiff = 0, 0
    for i, (b, x) in enumerate(zip(M["bld"], M.get("bld_x") or [[0, "", ""]] * len(M["bld"]))):
        ring = [tuple(q) for q in b[0]]
        if len(ring) >= 2 and ring[0] == ring[-1]:
            ring = ring[:-1]
        ring = _straighten(clean(ring), True)            # v1.70: one wall per straight side
        if len(ring) < 3 or abs(area(ring)) < 4.0 or not any(inside(q, r) for q in ring for r in rects):
            continue
        if HOUSE_ALL_IN and SITE_POLY and not all(_inpoly(q, SITE_POLY) for q in ring):
            rc_ = clean(_clip_convex(ring, SITE_POLY))   # v1.83 (Aras 09:12 "+%90 ... draw it with the cutted plane")
            if len(rc_) < 3 or abs(area(rc_)) < SITE_SHARE_MIN * abs(area(ring)):
                N_OFFGROUND[0] += 1               # under 90 % in site_alan: not built
                continue
            ring = rc_                            # cut at the site_alan edge
        if HOUSE_ALL_IN and any(tin.z(q[0] - ox, q[1] - oy) is None for q in ring):
            N_OFFGROUND[0] += 1                   # v1.83: off the surveyed ground: not built
            continue
        fl = int(x[0] or 0)
        lv_ = [v_ for i_ in range(int(min(q[0] for q in ring) // 20), int(max(q[0] for q in ring) // 20) + 1)
               for j_ in range(int(min(q[1] for q in ring) // 20), int(max(q[1] for q in ring) // 20) + 1)
               for v_, lx_, ly_ in LB_.get((i_, j_), []) if _inpoly((lx_, ly_), ring)]
        if lv_:                                           # v1.44: the survey's own floor count wins
            n_lab += 1
            n_labdiff += int(fl > 0 and fl != max(lv_))
            fl = max(lv_)
        if fl <= 0:
            skipped += 1                          # v1.14: built as 1 floor (ASSUMED), not left out
            fl = 1
        cx, cy = sum(q[0] for q in ring) / len(ring), sum(q[1] for q in ring) / len(ring)
        zb = tin.z(cx - ox, cy - oy)
        if zb is None:
            near = min(pts, key=lambda p: (p[0] - cx) ** 2 + (p[1] - cy) ** 2) if pts else None
            zb = near[2] if near else zmin_all
        if area(ring) < 0:
            ring = ring[::-1]                     # counter-clockwise: the outward normal of edge a->b is (dy, -dx)
        cut_by = [r for r in rects if any(so(q, r[1], r[4], r[5])[1] < 0 for q in ring)
                  and any(so(q, r[1], r[4], r[5])[1] >= 0 for q in ring)
                  and any(0 <= so(q, r[1], r[4], r[5])[0] <= r[3] for q in ring)]
        bld.append(dict(ring=ring, fab=b[1], fl=fl, h=fl * storey(b[1], x[1] if len(x) > 1 else u""), z=zb,
                        cut=bool(cut_by), views=[r for r in rects if any(inside_cut(q, r) for q in ring)]))
    for x0_, y0_, x1_, y1_, ring, h_, _f in (L_["red_hall_load"](log) if "red_hall_load" in L_ else []):
        ring = clean([tuple(q) for q in ring])
        if len(ring) < 3 or not any(inside(q, r) for q in ring for r in rects):
            continue
        if area(ring) < 0:
            ring = ring[::-1]
        cx, cy = sum(q[0] for q in ring) / len(ring), sum(q[1] for q in ring) / len(ring)
        zb = tin.z(cx - ox, cy - oy)
        bld.append(dict(ring=ring, fab=u"Kızıl Avlu", fl=-1, h=h_, z=zb if zb is not None else zmin_all,
                        cut=False, views=[r for r in rects if any(inside_cut(q, r) for q in ring)]))
        log.append(u"Kızıl Avlu hall: %d points, walls %.0f m, base z %.1f m" % (len(ring), h_, bld[-1]["z"]))
    NB = node_buildings(log)                              # v1.14: the node buildings (placed by Perspectives)
    try:
        _nb_take_roofs(NB, tin, ox, oy, log)              # v2.16: the buildings he drew replace their boxes
    except Exception as ex:
        import traceback
        log.append(u"FLAG his buildings (v2.16) not taken (%s: %s) %s" % (type(ex).__name__, ex, traceback.format_exc()[-400:]))
        NB = [b for b in NB if not b.get("extra")]
        for b in NB:
            b.pop("mesh", None)
    try:
        _nb_off_streets(NB, SP, tin, ox, oy, bld, log)    # v2.10: never on a street
    except Exception as ex:
        log.append(u"FLAG node buildings vs streets (v2.10) not checked (%s: %s)" % (type(ex).__name__, ex))
    NB_RINGS[:] = [[tuple(q[:2]) for q in b["foot"]] for b in NB if len(b.get("foot") or []) >= 3]   # v2.10
    _whole_set([b["ring"] for b in bld if b.get("ring") and len(b["ring"]) >= 3] + list(NB_RINGS), log)   # v2.11ab
    for k_, b_ in enumerate([b for b in bld if b.get("ring") and len(b["ring"]) >= 3]):   # v2.16ab: each house
        b_["_wh"] = WHOLE["side"][k_] if SPLIT_FILES and WORK_RINGS else None           # knows its file
    if NB:                                                # v1.33: a node building replaces the survey building under it
        n0 = len(bld)
        bld = [b for b in bld if b["fl"] < 0 or not any(_overlap_frac(b["ring"], [tuple(q[:2]) for q in nb["foot"]], (
            min(q[0] for q in b["ring"]), min(q[1] for q in b["ring"]), max(q[0] for q in b["ring"]),
            max(q[1] for q in b["ring"]))) > COL_HALL_F for nb in NB)]
        log.append(u"node buildings: %d survey building(s) under a node building left out (it takes their place)" % (
            n0 - len(bld)))
    if MPW["tree"] is not None:                           # v2.13: houses he has taken away in his masterplan
        n0 = len(bld)
        bld = [b for b in bld if b["fl"] < 0 or not mp_house_gone(b["ring"])]
        MPW["n"][0] = n0 - len(bld)
        log.append(u"masterplan rule (v2.13): %d survey house(s) in the working area left out: his drawing shows his "
                   u"ground (paving, green, water, roads or his buildings) over them, not a house" % MPW["n"][0])
    # v1.28 (Aras 15 Nov 20:10 "also please solve these kinda collisions"): footprints that overlap
    bb_ = [(min(q[0] for q in b["ring"]), min(q[1] for q in b["ring"]), max(q[0] for q in b["ring"]),
            max(q[1] for q in b["ring"])) for b in bld]
    order = sorted(range(len(bld)), key=lambda i: (bld[i]["fl"] >= 0, -abs(area(bld[i]["ring"]))))  # halls first, then big
    keep_, drop_, n_hall, n_dup, n_touch = [], set(), 0, 0, 0
    for i in order:
        A_ = bld[i]
        for j in keep_:
            if bb_[i][0] > bb_[j][2] or bb_[j][0] > bb_[i][2] or bb_[i][1] > bb_[j][3] or bb_[j][1] > bb_[i][3]:
                continue
            f = _overlap_frac(A_["ring"], bld[j]["ring"], bb_[i])
            if bld[j]["fl"] < 0 and f > COL_HALL_F:      # a survey building inside the Kızıl Avlu hall: the hall stays
                drop_.add(i); n_hall += 1
                break
            if f > COL_DUP_F:                            # the same building drawn twice: the bigger one stays
                drop_.add(i); n_dup += 1
                break
            if f > 0.0:                                  # v1.76: no overlap left: corners inside go onto its wall line
                n_touch += 1
                Rj = bld[j]["ring"]
                Rn = []
                for q in A_["ring"]:
                    if _inpoly(q, Rj):
                        e_ = min(zip(Rj, Rj[1:] + Rj[:1]), key=lambda ab: _seg_d(q, ab[0], ab[1]))
                        dx_, dy_ = e_[1][0] - e_[0][0], e_[1][1] - e_[0][1]
                        L2_ = dx_ * dx_ + dy_ * dy_ or 1e-12
                        f_ = max(0.0, min(1.0, ((q[0] - e_[0][0]) * dx_ + (q[1] - e_[0][1]) * dy_) / L2_))
                        q = (e_[0][0] + f_ * dx_, e_[0][1] + f_ * dy_)
                        BLD_SNAP[0] += 1
                    Rn.append(q)
                Rn = _tidy_ring(Rn)
                if len(Rn) >= 3 and abs(area(Rn)) > 4.0 and not _selfx(Rn):   # v1.78: never a crossed outline
                    A_["ring"] = Rn if area(Rn) > 0 else Rn[::-1]
                else:
                    BLD_XSKIP[0] += 1
        if i not in drop_:
            keep_.append(i)
    if drop_:
        bld = [b for i, b in enumerate(bld) if i not in drop_]
    n_x_ = 0
    for b in bld:                                         # v1.78: no short edge, spike or crossing left in an outline
        b["ring"] = _tidy_ring(b["ring"])
        n_x_ += 1 if _selfx(b["ring"]) else 0
    log.append(u"house outlines (v1.78): edges under %.2f m and spikes merged into their neighbours (a skipped short "
               u"edge left a gap in the walls), %d corner move(s) not made because the outline would cross itself%s" % (
                   RING_MIN_M, BLD_XSKIP[0], u"; FLAG %d outline(s) still cross themselves (Archicad may refuse their "
                   u"roof / slabs)" % n_x_ if n_x_ else u""))
    if HOUSE_SNAP_M > 0:                                  # v2.13aa: neighbours share their wall lines
        sharp0_ = _sharp_n(bld)
        try:
            _snap_houses(bld, log)
        except Exception as ex:
            log.append(u"FLAG house outlines (v2.13aa) not snapped to their neighbours (%s)" % ex)
        try:                                              # v2.16af: narrow parts out, then the neighbours once more
            for _k in range(4):                           # v2.16ah: until a round changes nothing (was: two fixed
                if not (_house_overlaps(bld, log) + _house_thin(bld, log)):   # rounds, the second one unchecked)
                    break
                _snap_houses(bld, log)
            else:
                log.append(u"FLAG house outlines (v2.16ah): still changing after 4 rounds of cutting and joining")
        except Exception as ex:
            log.append(u"FLAG house outlines (v2.16af): overlaps / narrow parts not cut (%s)" % ex)
        try:
            _house_check(bld, log, sharp0_)
        except Exception as ex:
            log.append(u"FLAG house outlines (v2.16ah): final check not made (%s)" % ex)
    _bld_set([b["ring"] for b in bld])                   # v1.76: for the clash checks
    log.append(u"collisions (v1.76): %d house corner(s) inside a neighbouring house moved onto its wall line" % BLD_SNAP[0])
    log.append(u"collisions: %d survey building(s) overlapping the Kızıl Avlu hall by more than %.0f%% left out (the hall "
               u"stays), %d duplicate footprint(s) (more than %.0f%% inside a bigger one) left out, %d small overlap(s) "
               u"kept" % (n_hall, COL_HALL_F * 100, n_dup, COL_DUP_F * 100, n_touch))
    log.append(u"floor counts: %d buildings take the survey's floor label (YAZI_KAT_ADEDI) standing in them (%d differ "
               u"from MapBase); storeys %.1f m (civic %.1f, sacred %.1f, industry %.1f: the project rule)" % (
                   n_lab, n_labdiff, STOREY_M, STOREY["civic"], STOREY["sacred"], STOREY["industry"]))
    log.append(u"buildings in the cut rectangles: %d (%d cut by a line); %d without a floor count built as 1 floor (ASSUMED)" % (
        len(bld), sum(1 for b in bld if b["cut"]), skipped))
    log.append(u"houses under 90 %% inside site_alan or off the surveyed ground (v1.83, left out; 90 %%+ cut at the edge): %d" % N_OFFGROUND[0])

    backs, deep, bands = {}, {}, {}
    for name, A, B, Ln, u, n in rects:                     # v1.3: the ground behind, from the same TIN
        # v1.6: as deep as the farthest building this cut sees (other cuts' houses show beyond 200 m), <= VIEW_M
        D = [so(q, A, u, n) for b in bld for q in b["ring"]]
        dm = min(VIEW_M, max([BACK_M] + [o_ for s_, o_ in D if 0.0 <= s_ <= Ln and o_ > 0]))
        deep[name] = dm
        prof, s = [], 0.0
        while s <= Ln + 1e-9:
            zs = [tin.z(A[0] + u[0] * s + n[0] * d - ox, A[1] + u[1] * s + n[1] * d - oy)
                  for d in list(range(10, int(BACK_M) + 1, 5)) + list(range(int(BACK_M) + 10, int(dm) + 1, 10))]
            zs = [z for z in zs if z is not None]
            prof.append([round(s, 2), round(max(zs), 2) if zs else None])
            s += 2.0
        backs[name] = prof
        # v1.7: depth bands, each raised to the bases of the buildings standing in it
        edges = [e for e in (10.0, 50.0, 100.0, 200.0, 400.0) if e < dm] + [dm]
        BB = []
        for b in bld:
            SO = [so(q, A, u, n) for q in b["ring"]]
            oc = sum(o_ for s_, o_ in SO) / len(SO)
            s0_, s1_ = max(0.0, min(s_ for s_, o_ in SO)), min(Ln, max(s_ for s_, o_ in SO))
            if oc > 0 and s1_ > s0_:
                BB.append((oc, s0_, s1_, b["z"]))
        bl = []
        for d0, d1 in zip(edges, edges[1:]):
            st = 5 if d1 <= BACK_M else 10
            ds = list(range(int(d0), int(d1) + 1, st)) or [int(d0)]
            pr_, s = [], 0.0
            while s <= Ln + 1e-9:
                zs = [tin.z(A[0] + u[0] * s + n[0] * d - ox, A[1] + u[1] * s + n[1] * d - oy) for d in ds]
                zs = [z for z in zs if z is not None] + [z_ for oc, a_, b_, z_ in BB if d0 <= oc < d1 and a_ <= s <= b_]
                pr_.append([round(s, 2), round(max(zs), 2) if zs else None])
                s += 2.0
            bl.append(dict(d=round((d0 + d1) / 2.0, 1), d0=d0, d1=d1, prof=pr_))
        bands[name] = bl
        backs[name] = [[pt[0], max([z_ for z_ in [pt[1]] + [b_["prof"][i][1] for b_ in bl] if z_ is not None] or [None])
                        if any(z_ is not None for z_ in [pt[1]] + [b_["prof"][i][1] for b_ in bl]) else None]
                       for i, pt in enumerate(prof)]
    log.append(u"ground behind: %d cut profiles (highest survey ground 10 m to the farthest building seen, every "
               u"2 m: %s)" % (len(backs), u", ".join(u"%s %.0f m" % kv for kv in sorted(deep.items()))))


    if _PH1 is not None:                                  # v1.22: the Rhino part is done; Rhino may go on
        _PH1.set()
    # ---- clear the previous run, stories, layers
    os.makedirs(CACHE_DIR, exist_ok=True)
    pj = os.path.join(CACHE_DIR, "acbuild.json")
    old = {}
    if os.path.isfile(pj):
        with open(pj, encoding="utf-8") as f:
            old = json.load(f)
    # v1.10 (Aras 15 Nov 15:00 "you need to make archicad runs faster"): the model is rebuilt only when its inputs
    # changed (buildings, cut lines, masterplan canopies, Sections levels, build code) or Archicad holds other counts
    import hashlib
    BSECS = node_secs(NB)
    hsrc = [VERSION, BUILD_SIG, MESH, [(nm, list(A), list(B)) for nm, A, B, Ln, u, n in rects], NB,
            [(b["ring"], b["fab"], b["fl"], b["h"], b["z"], b["cut"], [r[0] for r in b["views"]]) for b in bld],
            [(nm, [list(q) for q in R]) for nm, R, H in SP]]          # v1.16
    for fp in sorted(glob.glob(os.path.join(BERGAMA_ROOT, "cached", "bergama_masterplanbase*", "*.json"))) + [
            os.path.join(BERGAMA_ROOT, "cached", "bergama_sections", "cuts.json"), WA_FILE, MB_FILE]:
        try:
            with open(fp, "rb") as f:
                hsrc.append(hashlib.sha1(f.read()).hexdigest())
        except Exception:
            hsrc.append(None)
    sig = hashlib.sha1(json.dumps(hsrc, default=str, sort_keys=True).encode("utf-8")).hexdigest()

    def counts():
        c_ = {}
        for ty in CLEAR_TYPES:
            try:
                c_[ty] = len(ac.api("API.GetElementsByType", {"elementType": ty}).get("elements", []))
            except Exception:
                c_[ty] = -1
        return c_
    try:                                                  # v2.16ah: before the model is counted and listed
        _one_story(ac, log)
    except Exception as ex:
        if _ac_gone(ex):
            raise
        log.append(u"FLAG stories (v2.16ah) not made one (%s): the plans show only part of the model" % ex)
    now = counts()
    reuse = bool(old.get("build_sig") == sig and old.get("counts") == now and old.get("elements"))
    tp = time.time()
    made = []
    if reuse:
        made = list(old["elements"])
        CANOPY_REC[:] = old.get("canopies") or []
        log.append(u"model unchanged since %s (same inputs, %s): not rebuilt" % (
            old.get("run"), u", ".join(u"%d %s" % (now[k], k) for k in CLEAR_TYPES)))
    else:
        log.append(u"model inputs changed or counts differ: rebuilt")
        setup_materials(ac, log)                           # v1.18: his texture legend
        setup_composites(ac, log)                          # v1.44: composites per house type
        setup_override(ac, log)                            # v1.44: walls as one solid poche (override)
        if SECTION_BANDS:                                  # v1.58: one hidden ground layer per site section
            for nm_, _a, _b in cuts:
                LAYER_NAME["view_" + nm_] = u"BGA Ground view " + nm_
        setup_layers(ac, log)                              # v1.45: a layer per part + combinations
        setup_library(ac, log)                             # v1.45: GDL trees + street furniture
        setup_cut_house_override(ac, log)                  # v1.56: needs the BGA layers
    old_items = [it for it in (old.get("items") or []) if isinstance(it, list) and len(it) == 3]
    gtype, n_stray = {}, 0                                # v1.34: guid -> type of every element in the model

    def del_typed(gs, what):
        """v1.34: delete these guids, windows and doors before walls (CLEAR_TYPES order); v1.82: with Archicad's Suspend
        Groups on (v1.78 lost 3953 kept walls, 1666 windows and 26 doors when old house-group members were deleted), put
        back as it was afterwards; the groups themselves stay"""
        sg_ = None
        if gs and ac.has("SetSuspendGroupsMode"):
            try:
                sg_ = ac.t("GetSuspendGroupsMode").get("suspendGroups") if ac.has("GetSuspendGroupsMode") else None
                ac.t("SetSuspendGroupsMode", {"suspendGroups": True})
            except Exception as ex:
                log.append(u"FLAG Suspend Groups not switched on before deleting (%s)" % ex)
        try:
            return del_typed_(gs, what)
        finally:
            if gs and ac.has("SetSuspendGroupsMode") and sg_ is not True:
                try:
                    ac.t("SetSuspendGroupsMode", {"suspendGroups": bool(sg_)})
                except Exception:
                    pass

    def del_typed_(gs, what):
        n_ = 0
        for ty in CLEAR_TYPES:
            g_ = [g for g in gs if gtype.get(g) == ty]
            for i in range(0, len(g_), CHUNK):
                try:
                    ac.t("DeleteElements", {"elements": [{"elementId": {"guid": g}} for g in g_[i:i + CHUNK]]})
                    n_ += len(g_[i:i + CHUNK])
                except Exception as ex:
                    log.append(u"FLAG %s: %s elements not all deleted (%s)" % (what, ty, ex))
                    break
        return n_
    if not reuse and "DeleteElements" not in miss:
        # v1.34: the model is kept; an element of the last pass whose data comes again is kept as it is. Elements
        # the last pass did not record (a recovery file with new GUIDs, v1.9; a model from before v1.34) are deleted
        try:
            ac.t("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 0})
        except Exception:
            pass
        listed = True
        for ty in CLEAR_TYPES:
            try:
                for e in ac.api("API.GetElementsByType", {"elementType": ty}).get("elements", []):
                    if e.get("elementId"):
                        gtype[e["elementId"]["guid"]] = ty
            except Exception as ex:
                if ty in OPT_TYPES:                        # v2.11
                    log.append(u"FLAG %s elements not listed (%s): left out of the model check" % (ty, ex))
                    continue
                listed = False
                log.append(u"FLAG %s elements not listed (%s)" % (ty, ex))
        if listed and SCOPE[0] == "master" and gtype:
            # v2.16ah (Desktop 27 Nov 2026, v2.16ag master: the list holds the 58,948 elements of the two hotlinked
            # files too, with their BGA Element IDs; the master took them as its own, found 223 "hand-edited" and
            # tried to delete 58,873 "no longer wanted" in 400 calls Archicad refused, 134 s): a hotlinked element
            # cannot be edited in the master; Tapir's FilterElements IsEditable leaves the master's own (68 of 59,039)
            try:
                gl_ = list(gtype)
                ed_ = set()
                for k_ in range(0, len(gl_), 5000):
                    r_ = ac.t("FilterElements", {"elements": [{"elementId": {"guid": g}} for g in gl_[k_:k_ + 5000]],
                                                 "filters": ["IsEditable"]}, 300.0)
                    ed_.update(e["elementId"]["guid"] for e in (r_ or {}).get("elements", []) if e.get("elementId"))
                for g in gl_:
                    if g not in ed_:
                        gtype.pop(g, None)
                log.append(u"master (v2.16ah): %d of the %d listed element(s) belong to the hotlinked files and are "
                           u"left alone; %d are the master's own" % (len(gl_) - len(gtype), len(gl_), len(gtype)))
            except Exception as ex:
                log.append(u"FLAG master (v2.16ah): the hotlinked elements could not be told from the master's own "
                           u"(%s): they are listed with them as before (slow, nothing is lost)" % ex)
        if listed:
            # v1.44: AcBuild's elements are the ones with a BGA- Element ID (in the pln: any PC, any copy); all
            # others are Aras's and never touched; a shape moved since AcBuild made it = hand-edited = locked
            try:
                PID[0] = _pid(ac)
                ids_ = read_ids(ac, list(gtype), PID[0])
            except Exception as ex:
                raise RuntimeError(u"Element IDs not read (%s): stopped before changing anything (a pass without "
                                   u"them would make every element twice)" % ex)
            own = {}
            for g, t_ in ids_.items():
                pr = parse_id(t_)
                if pr:
                    own[g] = pr
            if PID[0] and not own and old_items:          # first v1.44 pass: this PC's record of the last pass
                ad_ = [(it[1], it[0]) for it in old_items if it[1] in gtype]
                n_ad = stamp(ac, PID[0], ad_) if ad_ else 0
                own = dict((g, (h[:16], None, None)) for g, h in ad_)
                log.append(u"model: %d element(s) recorded by this PC's last pass given their BGA- Element ID (%d "
                           u"written)" % (len(ad_), n_ad))
            if os.path.isfile(CLEANUP_FILE):              # v1.45: one time, on Aras's word (a stopped pass's leftovers)
                stray_ = [g for g in gtype if g not in own]
                log.append(u"cleanup (one time, %s): %d element(s) without a BGA Element ID deleted (leftovers of the "
                           u"stopped v1.44 pass)" % (CLEANUP_FILE, del_typed(stray_, u"unlabelled leftovers")))
                for g in stray_:
                    gtype.pop(g, None)
                try:
                    os.remove(CLEANUP_FILE)
                except Exception:
                    pass
            grp_ = {}                                     # v2.00: copies with the same fingerprint
            for g, pr in own.items():
                grp_.setdefault((gtype.get(g), pr[0]), []).append(g)
            dup_ = [g for gs_ in grp_.values() if len(gs_) > 1 for g in gs_[1:]]
            if dup_:
                # v2.00 (23 Nov model check: every section ground view and two bridges stood twice, with the same
                # fingerprint): an AcBuild element whose fingerprint (its data) another one of the same kind already
                # has is a copy; one stays, the copies are deleted before the build
                dty_ = dict((g, gtype.get(g)) for g in dup_)   # v2.06: types before they are dropped
                n_dup = del_typed(dup_, u"duplicate copies")
                for g in dup_:
                    own.pop(g, None)
                    gtype.pop(g, None)
                log.append(u"duplicate copies (v2.00): %d AcBuild element(s) with the same data as another deleted (%s)"
                           % (n_dup, u", ".join(u"%d %s" % (sum(1 for g in dup_ if dty_.get(g) == k_), k_)
                                                  for k_ in sorted(set(dty_.values())))))
            bbs_ = read_bb(ac, [g for g, pr in own.items() if pr[1]]) if own else {}
            n_ed = 0
            for g, (h16, bb0, pr0) in own.items():
                OWN_PART[g] = pr0                         # v1.45
                if PARTS and pr0 and pr0 not in PARTS:    # v1.45: a part not rebuilt: kept as it is
                    continue
                bb1 = bbs_.get(g)
                if gtype.get(g) == "Object" and pr0 == "houses":   # v2.06: balcony railing objects: never locked
                    KEEP.setdefault(h16, []).append(g)
                    continue
                # v2.16ah (Desktop 27 Nov 2026: one glass roof stud's box was 0.197 m longer than when it was made,
                # the 109 others within 5 mm; 3 elements "hand-edited" in the proposal file, nobody edits by hand):
                # Archicad trims and extends a beam and a column where they meet others, as it does a wall
                tol_ = EDIT_TOL_WALL_M if gtype.get(g) in ("Wall", "Beam", "Column") else (
                    EDIT_TOL_OBJ_M if gtype.get(g) == "Object" else EDIT_TOL_M)   # v1.79; v2.05 objects
                if bb0 and bb1 and max(abs(a_ - b_) for a_, b_ in zip(bb0, bb1)) > tol_:
                    LOCKED_BB.append((gtype[g], (bb1[0], bb1[1], bb1[3], bb1[4])))
                    n_ed += 1
                    continue
                KEEP.setdefault(h16, []).append(g)
            FOUND_OWN[0] = len(own) - n_ed                # v1.56: 0 = a fresh project
            log.append(u"model: %d AcBuild element(s) found by their Element ID; %d hand-edited (shape moved more than "
                       u"%.2f m) locked: never deleted or replaced; %d other element(s) are yours and never touched" % (
                           len(own) - n_ed, n_ed, EDIT_TOL_M, len(gtype) - len(own)))
        else:
            log.append(u"FLAG the model could not be listed: every element is made again on top")
    z0 = 0.0
    try:
        st = ac.t("GetStories")
        z0 = next((s_["level"] for s_ in st.get("stories", []) if s_.get("index") == 0), 0.0)
    except Exception as ex:
        log.append(u"FLAG stories not read (%s): story 0 taken at 0.00" % ex)
    log.append(u"story 0 at %+.2f m: element heights are given relative to it" % z0)
    PV = list(old.get("plan_views") or []) if reuse else []      # v1.17: [(view, story, level, node, j)]
    if not reuse:
        try:
            PV = set_stories(ac, log, z0, node_stories(NB, z0))
        except Exception as ex:
            log.append(u"FLAG stories not set (%s): plans drawn by the node scripts" % ex)
            PV = []
    PVN = dict((v[0], v[1]) for v in PV)                 # plan view -> story name
    lay = {}
    try:
        ac.t("CreateLayers", {"layerDataArray": [{"name": n_} for n_ in LAYERS], "overwriteExisting": False})
    except Exception as ex:
        log.append(u"layers: %s (kept the existing ones)" % ex)
    try:
        for a in ac.t("GetAttributesByType", {"attributeType": "Layer"}).get("attributes", []):
            if a.get("name") in LAYERS:
                lay[a["name"]] = int(a["index"])
    except Exception as ex:
        log.append(u"FLAG layer indexes not read (%s): elements go on the tool default layers" % ex)
    L = lambda n_: {}      # v1.2: default layers (the BG layers were hidden in the section views)

    if not reuse:
        try:                                              # v2.16af: the ground the seating rows meet (river bed)
            _seat_ground(tin, ox, oy, rects)
        except Exception as ex:
            if _ac_gone(ex):
                raise
            log.append(u"FLAG seating (v2.16af): the river bed under the rows not read (%s): rows go by the surveyed "
                       u"ground" % ex)
        try:                                              # v1.88: the ground covers, planned before the ground
            cover_plan(log, tin, ox, oy, SP, bld, survey)
        except Exception as ex:
            import traceback
            del COVER_PIECES[:]
            COVER_IDX[:] = [None, None]
            COVER_TILE_PTS.clear()
            COVER_ON[0] = False
            log.append(u"FLAG ground covers not planned (%s: %s) %s: roads, parks and his areas as in v1.87" % (
                type(ex).__name__, ex, traceback.format_exc()[-400:]))
        try:                                              # v2.12: the reed beds dug under the water
            _reed_dig_plan(log, tin, ox, oy, rects, SP)
            if COVER_ON[0]:
                _reed_dig_pts(lambda q: tin.z(q[0] - ox, q[1] - oy))
            log.append(u"reed beds (v2.13): %d bed area(s) (his beds joined where they touch, split at the river outline); "
                       u"floor %.2f m under the water over it (ASSUMED), dug at most %.2f m and fading out over %.1f m "
                       u"round each bed (ASSUMED); %d area(s) dug, deepest cut %.2f m, %d ground heights set; %d area(s) "
                       u"with their water above the %s river level (a pond held at the bed)" % (
                           len(REED_DIG), REED_DIG_D, REED_DIG_MAX, REED_BLEND_M, REED_DIG_N[0], REED_DIG_N[2],
                           REED_DIG_N[1], REED_DIG_N[3], WATER_SHOW))
            log.append(u"reed beds (v2.16ad): %d cut(s) through bed areas whose ground differs by more than %.2f m (each part "
                       u"its own water level); %d part(s) still steeper hold their water from their low ground (their high "
                       u"points stay dry); no water more than %.2f m over a part's lowest ground unless the river stands "
                       u"higher (ASSUMED)" % (REED_SPLIT_N[0], REED_DIG_MAX, REED_SPLIT_N[1], REED_DIG_MAX + REED_DIG_D))
        except Exception as ex:
            import traceback
            del REED_DIG[:]
            REED_IDX[0] = None
            log.append(u"FLAG reed beds not dug (%s: %s) %s" % (type(ex).__name__, ex, traceback.format_exc()[-300:]))
    if not reuse:
        # ---- v1.31 (Aras 21:19-21:20 "ground has gaps", "it all should be one large block", "with many control
        # points on it"); v1.32 (the v1.31 publish stalled): the one ground surface in GROUND_TILE_M tiles whose edge
        # points are the same on both sides (no gap), only tiles that touch a cut rectangle or the river
        gb = (box[0] + 1.0, box[1] + 1.0, box[2] - 1.0, box[3] - 1.0)
        zlo = min(p[2] for p in pts)
        base = zlo - z0 - GROUND_BASE_M + 1.0              # mesh level; every point at least 1 m above it

        def zr(z):
            return round(z - z0 - base, 3)

        def zat(c):
            z = tin.z(c[0] - ox, c[1] - oy)
            if z is None:
                z = min(pts, key=lambda p: (p[0] - c[0]) ** 2 + (p[1] - c[1]) ** 2)[2]
            return z
        spot = {}
        for p in pts:
            spot.setdefault((int(p[0] // GROUND_SPOT_M), int(p[1] // GROUND_SPOT_M)), p)
        spot = list(spot.values())
        T0_ = SITE_TILE_M if WHOLE_SITE else GROUND_TILE_M
        pts_ix = {}                                       # v1.45: every survey height per tile (the accuracy check)
        for p in pts:
            pts_ix.setdefault((int((p[0] - gb[0]) // T0_), int((p[1] - gb[1]) // T0_)), []).append(p)
        ZG = {}                                           # v1.45: TIN heights on the global grids

        def zg(s_, ix_, iy_):
            k_ = (s_, ix_, iy_)
            if k_ not in ZG:
                cx_, cy_ = gb[0] + ix_ * s_ - ox, gb[1] + iy_ * s_ - oy
                if GROUND_AA and s_ > 1.0:                # v2.12: the grid height is the ground averaged over the
                    h_ = s_ / 2.0                         # grid cell (3 x 3 samples, weights 1-2-1), not one point
                    sw_ = sz_ = 0.0                       # that may hit a facet of the survey triangulation (the
                    for dx_, wx_ in ((-h_, 1.0), (0.0, 2.0), (h_, 1.0)):   # bumps Aras saw on the 8 m grid)
                        for dy_, wy_ in ((-h_, 1.0), (0.0, 2.0), (h_, 1.0)):
                            v_ = tin.z(cx_ + dx_, cy_ + dy_)
                            if v_ is not None:
                                sw_ += wx_ * wy_
                                sz_ += wx_ * wy_ * v_
                    ZG[k_] = sz_ / sw_ if sw_ >= 4.0 else tin.z(cx_, cy_)
                else:
                    ZG[k_] = tin.z(cx_, cy_)
            return ZG[k_]
        ACC = []                                          # v1.45: (grid, max deviation, tolerance) per tile
        have_ = set((int(p[0] // GROUND_GRID_M), int(p[1] // GROUND_GRID_M)) for p in spot)
        rpip_ = [_pip_fast(R) for R in SEL.get("river") or [] if len(R) >= 3]   # v1.38: under the river

        def strip_(q):                                    # v1.38: what a cut sees cut, not the hills behind it
            for nm_, A_, B_, Ln_, u_, n_ in rects:
                s_, o_ = so(q, A_, u_, n_)
                if -1.0 <= s_ <= Ln_ + 1.0 and -SIDE_M <= o_ <= GROUND_BEHIND_M:
                    return True
            return any(f_(q) for f_ in rpip_)
        T = SITE_TILE_M if WHOLE_SITE else GROUND_TILE_M
        tk_ = lambda p: (int((p[0] - gb[0]) // T), int((p[1] - gb[1]) // T))
        spot_ix, cont_ix = {}, {}                         # v1.42: survey heights and contour runs per tile
        for p in spot:
            spot_ix.setdefault(tk_(p), []).append(p)
        for pl in contours:
            run, k0 = [], None
            for p in pl:
                k1 = tk_(p)
                if k1 != k0 and run:
                    cont_ix.setdefault(k0, []).append(run)
                    run = []
                run.append(p)
                k0 = k1
            if run:
                cont_ix.setdefault(k0, []).append(run)
        PEND, CNT, TILE_IX = [], [0, 0, 0], {}
        TILE_SUBS = {}                                    # v1.58: (i, j) -> the tile's control heights (for the view meshes)
        THIN = [0, 0]                                     # v1.54: grid heights dropped, grid heights looked at

        def flush_():
            if not PEND:
                return
            for k_, t_ in enumerate(PEND):                # v2.13ad: no height under the mesh's own level
                m2_, s2_ = _mesh_lift(t_[0], t_[1])
                PEND[k_] = (m2_, s2_) + tuple(t_[2:])
            gl = ac.create("CreateMeshes", "meshesData", [t_[0] for t_ in PEND],
                           u"ground tiles from %d,%d" % (PEND[0][5], PEND[0][6]))
            drop_t_ = set(getattr(ac, "last_drop", set()))  # v2.13ae: tiles the other file builds: no retries
            for k_t_, ((m, sub, nsc, nc, bb4, i, j), g0) in enumerate(zip(PEND, gl)):
                g = [g0]
                if not g0 and k_t_ not in drop_t_:        # v2.13ab: first again with its heights cleaned (no NaN, no two
                    orig_ = json.loads(json.dumps(m))     # v2.13ae: kept for the refused-tile file
                    if len(MESH_DUMP) < 120:
                        MESH_DUMP.append(dict(kind=u"ground tile %d,%d" % (i, j), scope=SCOPE[0], mesh=_mesh_as_sent(m)))
                    sc_ = _mesh_clean_subs(m)             # within 2 cm, none on or outside the outline)
                    pc0_ = m["polygonCoordinates"]
                    pcc_ = _outline_clean(pc0_)           # v2.13ae: outline points 3 cm or closer merged
                    pct_ = _outline_turns(pcc_)           # v2.13ae: only where the outline turns (a tile: its corners)
                    sct_ = [s2_ for s2_ in sc_ if all(
                        min(_seg_d((c["x"], c["y"]), (a_["x"], a_["y"]), (b_["x"], b_["y"]))
                            for a_, b_ in zip(pct_, pct_[1:] + pct_[:1])) >= 0.3 for c in s2_["coordinates"])] \
                        if len(pct_) >= 3 else []
                    tries_ = [(sc_, pc0_, u"heights cleaned")]
                    tries_ += [([s_ for s_ in sub if len(s_["coordinates"]) >= 2] or sub[:1], pc0_, u"contours only")]
                    tries_ += [(sc_[::2], pc0_, u"every 2nd height"), (sc_[::4], pc0_, u"every 4th height"),
                               ([{"coordinates": [pc0_[0]]}], pc0_, u"outline heights only")]
                    tries_ += [(sc_, pcc_, u"outline points merged"),
                               (sct_, pct_, u"outline corners + inner heights"),
                               ([{"coordinates": [pct_[0]]}] if pct_ else [], pct_, u"outline corners only")]
                    for sub_t, pc_t, why_ in tries_:      # v2.13ab: down to the outline alone: no hole in the ground
                        if not sub_t or len(pc_t) < 3:
                            continue
                        m["sublines"] = sub_t
                        m["polygonCoordinates"] = pc_t
                        g = ac.create("CreateMeshes", "meshesData", [m], u"ground tile %d,%d, %s" % (i, j, why_))
                        if g and g[0]:
                            TILE_RETRY[why_] = TILE_RETRY.get(why_, 0) + 1
                            break
                    else:
                        TILE_RETRY[u"still missing"] = TILE_RETRY.get(u"still missing", 0) + 1
                        pz_ = [c.get("z") for c in m.get("polygonCoordinates", [])]
                        pz_ = [z_ for z_ in pz_ if isinstance(z_, (int, float))]
                        pq_ = [(c["x"], c["y"]) for c in m.get("polygonCoordinates", [])]
                        dmin_ = min([math.hypot(b_[0] - a_[0], b_[1] - a_[1]) for a_, b_ in zip(pq_, pq_[1:] + pq_[:1])]
                                    or [0.0])
                        TILE_DUMP.append(dict(tile=[i, j], scope=SCOPE[0], mesh=orig_))
                        if len(TILE_BAD) < 10:            # v2.13ae: what such a tile's outline looks like
                            TILE_BAD.append(u"%d,%d: %d outline points (closest %.4f m apart), heights %.2f..%.2f over "
                                            u"level %.2f" % (i, j, len(pq_), dmin_, min(pz_ or [0]), max(pz_ or [0]),
                                                             m.get("level", 0.0)))
                made.extend(x for x in g if x)
                SEO_TERR.extend((x, ("tile",) + bb4) for x in g if x)
                for x in g:
                    if x:
                        TILE_IX.setdefault((i, j), []).append(x)
                CNT[0] += 1
                CNT[1] += len(sub) - nsc - nc
                CNT[2] += nc
            del PEND[:]
        nxt, nyt = int(math.ceil((gb[2] - gb[0]) / T)), int(math.ceil((gb[3] - gb[1]) / T))
        n_t = n_pts = n_ctl = 0
        for i in range(nxt):
            for j in range(nyt):
                x0, y0 = gb[0] + i * T, gb[1] + j * T
                x1, y1 = min(gb[2], x0 + T), min(gb[3], y0 + T)
                inb = lambda p, x0=x0, y0=y0, x1=x1, y1=y1: x0 <= p[0] <= x1 and y0 <= p[1] <= y1
                smp = [(x0 + (x1 - x0) * a / 6.0, y0 + (y1 - y0) * b / 6.0) for a in range(7) for b in range(7)]
                if WHOLE_SITE:                            # v1.42: wherever the survey has heights
                    if not spot_ix.get((i, j)) and not cont_ix.get((i, j)):
                        # v1.44 (Aras 16 Nov 11:12 "i dont want any gaps in the topography": v1.42/1.43 left out the
                        # 50 m tiles with no survey point of their own, along the river and in the east): such a tile
                        # is built too wherever the survey triangulation covers any part of it (heights from it)
                        if not any(tin.z(q[0] - ox, q[1] - oy) is not None for q in smp):
                            continue
                        N_TINONLY[0] += 1
                elif not any(strip_(q) for q in smp):
                    continue
                Pc = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
                if SITE_POLY:                             # v1.45: the tile clipped to site_alan
                    Pc = clean(_clip_convex(Pc, SITE_POLY)) if any(_inpoly(q, SITE_POLY) for q in smp) or any(
                        x0 <= q[0] <= x1 and y0 <= q[1] <= y1 for q in SITE_POLY) else []
                    if len(Pc) < 3 or abs(area(Pc)) < 1.0:
                        continue
                poly = []
                for (ax, ay), (bx_, by_) in zip(Pc, Pc[1:] + Pc[:1]):
                    L_ = math.hypot(bx_ - ax, by_ - ay)
                    k_n = max(1, int(round(L_ / GROUND_EDGE_M)))
                    ts_ = [k_ / float(k_n) for k_ in range(k_n)]   # the same edge points as the neighbouring tile
                    if COVER_ON[0]:                       # v1.88: + where a cover outline crosses the edge
                        ts_ = sorted(set(ts_ + cover_edge_ts((ax, ay), (bx_, by_))))
                        ts_ = [t_ for k_, t_ in enumerate(ts_) if k_ == 0 or (t_ - ts_[k_ - 1]) * L_ > 0.002]
                    cs_ = [(ax + (bx_ - ax) * t_, ay + (by_ - ay) * t_) for t_ in ts_]
                    zs_e = cover_z_many(cs_ + [(bx_, by_)], [zat(c) for c in cs_ + [(bx_, by_)]])   # v1.88: lowered
                    kp_ = _edge_keep(cs_ + [(bx_, by_)], zs_e, (ax, ay) > (bx_, by_))     # v1.95: bends only
                    for c, zc_, k_ in zip(cs_, zs_e, kp_):
                        if k_:
                            poly.append(dict(xy(c), z=zr(zc_)))
                    N_EDGE95[0] += len(cs_)
                    N_EDGE95[1] += sum(1 for k_ in kp_[:-1] if k_)
                if ADAPTIVE_GROUND:                       # v1.45: the coarsest grid within +-2 % of the tile's relief
                    tp_ = [p for p in pts_ix.get((i, j), []) if _inpoly(p, Pc)]
                    zs_ = [p[2] for p in tp_]
                    tol = max(GROUND_TOL_MIN, GROUND_TOL_F * (max(zs_) - min(zs_))) if zs_ else GROUND_TOL_MIN
                    pick, err_ = GROUND_GRIDS[-1], None
                    wa_t_ = WA_GRID_M and WORK_RINGS and any(_inpoly(((x0 + x1) / 2.0, (y0 + y1) / 2.0), W_)
                                                            for W_ in WORK_RINGS)
                    if wa_t_:                             # v2.13: one even grid in the working area (no 8 m / 1 m mix)
                        N_WAGRID[0] += 1
                    for s_ in ((WA_GRID_M,) if wa_t_ else GROUND_GRIDS):
                        e_ = 0.0
                        for p in tp_:
                            fx, fy = (p[0] - gb[0]) / s_, (p[1] - gb[1]) / s_
                            ix_, iy_ = int(fx), int(fy)
                            zc = [zg(s_, ix_, iy_), zg(s_, ix_ + 1, iy_), zg(s_, ix_, iy_ + 1), zg(s_, ix_ + 1, iy_ + 1)]
                            if any(v is None for v in zc):
                                continue
                            u_, v_ = fx - ix_, fy - iy_
                            zb_ = (zc[0] * (1 - u_) * (1 - v_) + zc[1] * u_ * (1 - v_) + zc[2] * (1 - u_) * v_ +
                                   zc[3] * u_ * v_)
                            e_ = max(e_, abs(zb_ - p[2]))
                            if e_ > tol:
                                break
                        pick, err_ = s_, e_
                        if e_ <= tol:
                            break
                    ACC.append((pick, err_ or 0.0, tol))
                    TILE_ERR[(i, j)] = max(TILE_ERR.get((i, j), 0.0), err_ or 0.0)   # v1.69
                    TILE_G[:] = [gb[0], gb[1], T]
                    BUILT_PICK[(i, j)] = pick                 # v1.78: the grid this tile was built from
                    BUILT_ZG[0] = zg
                    sub, cq_, cz_ = [], [], []
                    for ix_ in range(int((x0 - gb[0]) // pick) - 1, int((x1 - gb[0]) // pick) + 2):
                        for iy_ in range(int((y0 - gb[1]) // pick) - 1, int((y1 - gb[1]) // pick) + 2):
                            q = (gb[0] + ix_ * pick, gb[1] + iy_ * pick)
                            if not (x0 < q[0] < x1 and y0 < q[1] < y1) or not _inpoly(q, Pc):
                                continue
                            if min(_seg_d(q, a_, b_) for a_, b_ in zip(Pc, Pc[1:] + Pc[:1])) < 0.3:
                                continue
                            z_ = zg(pick, ix_, iy_)
                            if z_ is None:
                                continue
                            g8 = GROUND_GRIDS[0]
                            if GROUND_THIN and pick < g8 and not wa_t_:   # v1.54 (Desktop 3D crashed on 801,543 heights)
                                THIN[1] += 1
                                fx8, fy8 = ix_ * pick / g8, iy_ * pick / g8
                                if abs(fx8 - round(fx8)) > 1e-6 or abs(fy8 - round(fy8)) > 1e-6:   # not an 8 m node
                                    jx, jy = int(math.floor(fx8)), int(math.floor(fy8))
                                    zc8 = [zg(g8, jx, jy), zg(g8, jx + 1, jy), zg(g8, jx, jy + 1), zg(g8, jx + 1, jy + 1)]
                                    if all(v is not None for v in zc8):
                                        u8, v8 = fx8 - jx, fy8 - jy
                                        zb8 = (zc8[0] * (1 - u8) * (1 - v8) + zc8[1] * u8 * (1 - v8) +
                                               zc8[2] * (1 - u8) * v8 + zc8[3] * u8 * v8)
                                        if abs(zb8 - z_) <= tol:  # the 8 m grid gives it within the tile tolerance
                                            THIN[0] += 1
                                            continue
                            cq_.append(q)
                            cz_.append(z_)
                            BUILT_KEPT.add((pick, ix_, iy_))       # v1.78
                    if err_ is not None and err_ > tol and tp_:   # v2.11ah: over tolerance even at 1 m: the survey
                        for p in tp_:                             # heights themselves become control points
                            if min(_seg_d(p, a_, b_) for a_, b_ in zip(Pc, Pc[1:] + Pc[:1])) >= 0.3:
                                cq_.append((p[0], p[1]))
                                cz_.append(p[2])
                                N_SURVPTS[0] += 1
                        N_SURVPTS[1] += 1
                    hit_ = [False] * len(cq_)             # v2.16ab: under a cover piece only the piece's own
                    zc_ = cover_z_many(cq_, cz_, hit_)    # height points (the same places as its top's) shape the
                    sub = [{"coordinates": [dict(xy(q), z=zr(z_))]}   # ground, so it lies COVER_UNDER_M under the top
                           for q, z_, h_ in zip(cq_, zc_, hit_) if not h_]   # everywhere and cannot come through it
                    if COVER_ON[0]:                       # v1.88: the heights that pin the cover outlines
                        sub += [{"coordinates": [dict(xy((x_, y_)), z=zr(z_))]} for x_, y_, z_ in
                                cover_tile_pts(Pc, x0, y0, x1, y1)]
                    m = dict(level=round(base, 3), polygonCoordinates=poly, sublines=sub or [{"coordinates": [poly[0]]}],
                             skirtType="SolidBodyWithSkirt", skirtLevel=GROUND_BASE_M, ridges="AllSmooth", _mat="ground")
                    if not MESH or "CreateMeshes" in miss:
                        continue
                    TILE_SUBS[(i, j)] = sub                   # v1.58
                    PEND.append((m, sub, 0, 0, (x0, y0, x1, y1), i, j))
                    if len(PEND) >= SITE_BATCH or sum(len(t_[1]) for t_ in PEND) > 30000:
                        flush_()
                    continue
                sub = []
                for run in (cont_ix.get((i, j)) or []) if WHOLE_SITE else (
                        [p for p in pl if x0 < p[0] < x1 and y0 < p[1] < y1] for pl in contours):
                    run = [p for p in run if x0 < p[0] < x1 and y0 < p[1] < y1]
                    if len(run) >= 2:
                        sub.append({"coordinates": [dict(xy(p), z=zr(p[2])) for p in run]})
                nsc = len(sub)
                sub += [{"coordinates": [dict(xy(p), z=zr(p[2]))]} for p in (spot_ix.get((i, j)) or [] if WHOLE_SITE
                                                                              else spot) if x0 < p[0] < x1 and y0 < p[1] < y1]
                gx = x0 + GROUND_GRID_M / 2
                nc = 0
                while gx < x1:
                    gy = y0 + GROUND_GRID_M / 2
                    while gy < y1:
                        if (int(gx // GROUND_GRID_M), int(gy // GROUND_GRID_M)) not in have_:
                            z = tin.z(gx - ox, gy - oy)
                            if z is not None:
                                sub.append({"coordinates": [dict(xy((gx, gy)), z=zr(z))]})
                                nc += 1
                        gy += GROUND_GRID_M
                    gx += GROUND_GRID_M
                m = dict(level=round(base, 3), polygonCoordinates=poly, sublines=sub, skirtType="SolidBodyWithSkirt",
                         skirtLevel=GROUND_BASE_M, ridges="AllSmooth", _mat="ground")
                if not MESH or "CreateMeshes" in miss:
                    continue
                TILE_SUBS[(i, j)] = sub                       # v1.58
                PEND.append((m, sub, nsc, nc, (x0, y0, x1, y1), i, j))    # v1.42: made in batches
                if len(PEND) >= (SITE_BATCH if WHOLE_SITE else 1):
                    flush_()
        flush_()
        BAND_OK.clear()
        if SECTION_BANDS and MESH and "CreateMeshes" not in miss:
            # v1.58 (Aras 18 Nov 08:44 "sections do draw each line between ground cells"): Archicad draws the outline
            # of every mesh, so 50 m tiles show as a grid in a section. One ground mesh per site section covers all it
            # sees (cut line to GROUND_BEHIND_M behind), built from the tiles' own heights; it lives on its own hidden
            # layer and only that section's view shows it (layer combination "BGA - section <name>", tiles hidden)
            n_bh = 0
            for nm_, A_, B_, Ln_, u_, n_ in rects:
                try:
                    R4 = [(A_[0] + u_[0] * s_ + n_[0] * o_, A_[1] + u_[1] * s_ + n_[1] * o_)
                          for s_, o_ in ((-1.0, -SIDE_M), (Ln_ + 1.0, -SIDE_M), (Ln_ + 1.0, GROUND_BEHIND_M),
                                         (-1.0, GROUND_BEHIND_M))]
                    if SITE_POLY:
                        R4 = clean(_clip_convex(R4, SITE_POLY))
                    if len(R4) < 3 or abs(area(R4)) < 1.0:
                        continue
                    poly, cells_ = [], set()
                    for (ax, ay), (bx_, by_) in zip(R4, R4[1:] + R4[:1]):
                        L_ = math.hypot(bx_ - ax, by_ - ay)
                        k_n = max(1, int(round(L_ / BAND_EDGE_M)))
                        for k_ in range(k_n):
                            c = (ax + (bx_ - ax) * k_ / k_n, ay + (by_ - ay) * k_ / k_n)
                            poly.append(dict(xy(c), z=zr(cover_z_many([c], [zat(c)])[0])))   # v1.88
                            cells_.add((int((c[0] - gb[0]) // T), int((c[1] - gb[1]) // T)))
                    f_in = _pip_fast(R4)
                    ed_ = list(zip(R4, R4[1:] + R4[:1]))
                    xs_, ys_ = [q[0] for q in R4], [q[1] for q in R4]
                    sub_ = []
                    for a_ in range(int((min(xs_) - gb[0]) // T), int((max(xs_) - gb[0]) // T) + 1):
                        for b_ in range(int((min(ys_) - gb[1]) // T), int((max(ys_) - gb[1]) // T) + 1):
                            for sl_ in TILE_SUBS.get((a_, b_)) or []:
                                W_ = [(c_["x"] + ox, c_["y"] + oy) for c_ in sl_["coordinates"]]
                                if all(f_in(w_) for w_ in W_) and min(_seg_d(w_, e0, e1) for w_ in W_ for e0, e1 in ed_) >= 0.3:
                                    sub_.append(sl_)
                                    cells_.add((a_, b_))
                    m_ = dict(level=round(base, 3), polygonCoordinates=poly, sublines=sub_ or [{"coordinates": [poly[0]]}],
                              skirtType="SolidBodyWithSkirt", skirtLevel=GROUND_BASE_M, ridges="AllSmooth", _mat="ground")
                    m_ = _mesh_lift(m_)[0]                # v2.13ad
                    g_ = ac.create("CreateMeshes", "meshesData", [m_], u"ground view %s (%d heights)" % (nm_, len(sub_)))
                    g_ = g_[0] if g_ else None
                    if not g_:
                        continue
                    made.append(g_)
                    PART_G[g_] = "view_" + nm_                # its own layer (set in the labelling step)
                    BAND_OK[nm_] = g_
                    n_bh += len(sub_)
                    SEO_TERR.append((g_, ("tile", min(xs_), min(ys_), max(xs_), max(ys_))))
                    for c_ in cells_:                     # the same solid element operations as the tiles under it
                        TILE_IX.setdefault(c_, []).append(g_)
                except Exception as ex:
                    if _ac_gone(ex):
                        raise
                    log.append(u"FLAG ground view %s not made (%s): that section keeps the tiles" % (nm_, ex))
            log.append(u"ground views (v1.58): %d of %d section(s) got one seamless ground mesh (%d heights in all, "
                       u"the tiles' own), each on its own hidden layer; missing: %s" % (
                           len(BAND_OK), len(rects), n_bh, u", ".join(r_[0] for r_ in rects if r_[0] not in BAND_OK) or u"none"))
        if SECTION_STRIPS and MESH and "CreateMeshes" not in miss and "CreateSlabs" not in miss and \
                any(r_[0] not in BAND_OK for r_ in rects):   # v1.58: only where a view mesh is missing
            # v1.56 (Aras 18 Nov 07:58 "why do we have these kinds of stray lines"): every 50 m tile is its own mesh,
            # so each cut drew a full-height line at every tile seam. Along each section line one ground strip
            # (STRIP_W_M wide, the same heights and bottom as the tiles) takes the tiles' place: a hidden slab
            # (layer "BGA SEO operators (hidden)") cuts that slot out of the tiles, the strip fills it
            try:
                sm_, so_, sn_ = [], [], []
                for nm_, A_, B_, Ln_, u_, n_ in rects:
                    if nm_ in BAND_OK:            # v1.58: this section has its own ground mesh
                        continue
                    k_n = max(2, int(math.ceil(Ln_ / STRIP_STEP_M)))
                    cl_ = [(A_[0] + u_[0] * Ln_ * k / k_n, A_[1] + u_[1] * Ln_ * k / k_n) for k in range(k_n + 1)]
                    runs_, cur_ = [], []
                    for q in cl_:                         # only where the tiles are (site_alan)
                        if not SITE_POLY or _inpoly(q, SITE_POLY):
                            cur_.append(q)
                        elif cur_:
                            runs_.append(cur_)
                            cur_ = []
                    if cur_:
                        runs_.append(cur_)
                    for R_ in [r_ for r_ in runs_ if len(r_) >= 2]:
                        hw = STRIP_W_M / 2.0
                        Lft = [(q[0] + n_[0] * hw, q[1] + n_[1] * hw) for q in R_]
                        Rgt = [(q[0] - n_[0] * hw, q[1] - n_[1] * hw) for q in R_]
                        P_ = Lft + Rgt[::-1]
                        zs_ = [zat(q) for q in P_ + R_]
                        sm_.append(dict(level=round(base, 3), polygonCoordinates=[dict(xy(q), z=zr(zat(q))) for q in P_],
                                        sublines=[{"coordinates": [dict(xy(q), z=zr(zat(q))) for q in R_]}],
                                        skirtType="SolidBodyWithSkirt", skirtLevel=GROUND_BASE_M, ridges="AllSmooth",
                                        _mat="ground"))
                        top_ = max(zs_) - z0 + 2.0
                        bot_ = base - GROUND_BASE_M - 1.0
                        so_.append(dict(level=round(top_, 3), thickness=round(top_ - bot_, 3),
                                        polygonCoordinates=[xy(q) for q in P_]))
                        sn_.append((nm_, R_))
                gsl_ = ac.create("CreateSlabs", "slabsData", so_, u"section slots (hidden SEO operators)") if so_ else []
                made += [g for g in gsl_ if g]
                gst_ = ac.create("CreateMeshes", "meshesData", sm_, u"ground strips on the section lines") if sm_ else []
                made += [g for g in gst_ if g]
                n_sl = 0
                for (nm_, R_), gs_, gm_ in zip(sn_, gsl_, gst_):
                    if not gs_ or not gm_:
                        continue
                    cells_ = set()
                    for q in R_:
                        ci_, cj_ = int((q[0] - gb[0]) // T), int((q[1] - gb[1]) // T)
                        cells_.update((ci_ + a_, cj_ + b_) for a_ in (-1, 0, 1) for b_ in (-1, 0, 1))
                    tg_ = set(g_ for c_ in cells_ for g_ in TILE_IX.get(c_, []) if g_)   # v2.10: none in the master
                    EXTRA_LINKS.extend(dict(targetId={"guid": t_}, operatorId={"guid": gs_}, operation="Subtraction")
                                       for t_ in tg_)
                    n_sl += len(tg_)
                    for q in R_:                          # the strip is ground too: the other operations cut it
                        c_ = (int((q[0] - gb[0]) // T), int((q[1] - gb[1]) // T))
                        if gm_ not in TILE_IX.setdefault(c_, []):
                            TILE_IX[c_].append(gm_)
                log.append(u"ground strips (v1.56): %d strip(s) %.1f m wide along the section lines (one mesh each, so the "
                           u"cut has no tile seams), %d slot cut(s) out of the tiles by hidden slabs" % (
                               sum(1 for g in gst_ if g), STRIP_W_M, n_sl))
            except Exception as ex:
                if _ac_gone(ex):
                    raise
                log.append(u"FLAG ground strips not made (%s): the tile seams stay in the sections" % ex)
        n_t, n_pts, n_ctl = CNT
        if N_EDGE95[0]:
            log.append(u"ground tile edges (v1.95, 3D speed): %d of %d edge heights kept (the ground bends more than "
                       u"%.0f cm there; both tiles of an edge keep the same points)" % (
                           N_EDGE95[1], N_EDGE95[0], GROUND_EDGE_TOL_M * 100))
        if ACC:                                           # v1.45: the accuracy reached, tile by tile
            from collections import Counter as _C
            cg_ = _C(a_[0] for a_ in ACC)
            log.append(u"ground grid (v2.13): %d tile(s) in the working area on one even %.1f m grid (not thinned); the "
                       u"others the coarsest grid within the tolerance of the smoothed ground" % (N_WAGRID[0], WA_GRID_M))
            log.append(u"ground accuracy (v1.45): %d tiles; grid %s; deviation from the survey max %.3f m, mean of the "
                       u"tile maxima %.3f m; tolerance +-%.0f %% of each tile's height range, at least %.2f m; %d tile(s) "
                       u"over it even at %.0f m (FLAG)" % (
                           len(ACC), u", ".join(u"%.0f m x %d" % (k, v) for k, v in sorted(cg_.items())),
                           max(a_[1] for a_ in ACC), sum(a_[1] for a_ in ACC) / len(ACC), GROUND_TOL_F * 100,
                           GROUND_TOL_MIN, sum(1 for a_ in ACC if a_[1] > a_[2]), GROUND_GRIDS[-1]))
        if N_SURVPTS[1]:                                  # v2.11ah
            log.append(u"ground (v2.11ah): in the %d tile(s) over the tolerance even at the finest grid, %d survey "
                       u"height(s) were added as control points, so the ground passes through them exactly" % (
                           N_SURVPTS[1], N_SURVPTS[0]))
        log.append(u"ground: %d tile(s) with no survey point of their own filled from the survey triangulation (no gaps)" % N_TINONLY[0])
        if TILE_BAD:                                      # v2.13ae
            log.append(u"FLAG ground tiles (v2.13ae) still refused: " + u"; ".join(TILE_BAD))
        if TILE_DUMP:                                     # v2.13ae: the refused tiles as sent, for a test
            try:
                fn_ = os.path.join(BERGAMA_ROOT, "cached", "bergama_refused_tiles_%s.json" % (SCOPE[0] or "site"))
                with open(fn_, "w", encoding="utf-8") as f_:
                    json.dump(TILE_DUMP, f_)
                log.append(u"ground tiles (v2.13ae): %d refused tile(s) written to %s" % (len(TILE_DUMP), fn_))
            except Exception as ex:
                log.append(u"FLAG refused tiles not written (%s)" % ex)
        if TILE_LIFT[0]:                                  # v2.13ad
            log.append(u"ground tiles (v2.13ad): %d tile(s) had heights under their level (the cover / reed bed lowering): "
                       u"their level set up to %.2f m lower, the surface unchanged" % (TILE_LIFT[0], TILE_LIFT[1]))
        if TILE_RETRY:                                    # v2.13ab
            log.append(u"ground tiles (v2.13ab): refused tiles made again: " + u", ".join(
                u"%d %s" % (v, k) for k, v in sorted(TILE_RETRY.items())) + (
                u" (FLAG: holes in the ground)" if TILE_RETRY.get(u"still missing") else u""))
        if THIN[1]:                                       # v1.54
            log.append(u"ground thinned (v1.54): %d of %d finer-grid heights dropped (each within its tile's tolerance "
                       u"of the 8 m grid, which is always kept); %d heights sent to Archicad" % (
                           THIN[0], THIN[1], CNT[1]))
        log.append(u"ground: %d tiles of %.0f m sharing their edge points (one surface, no gaps), %d survey heights "
                   u"(one per %.0f m), %d control points (every %.0f m where none), block %.1f m under its lowest "
                   u"point (%.1f m)" % (n_t, T, n_pts, GROUND_SPOT_M, n_ctl, GROUND_GRID_M, GROUND_BASE_M, zlo))

        # ---- walls (+ windows on the walls a cut looks at)
        walls, wmeta = [], []

        FOOT_OF = {}                                      # v1.86: house index -> its one ground-floor wall foot
        N_SHORT_W = [0]                                   # v2.13ab: house wall pieces under 2 cm left out

        def foot_(b, a, c):                               # v1.74: ground-floor wall down over the raft edge
            zs_ = [z_ for z_ in (tin.z(q[0] - ox, q[1] - oy) for q in (a, c, ((a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0)))
                   if z_ is not None]
            lo_ = min(zs_ + [b["z"]])
            return lo_ - 0.05 if lo_ < b["z"] - 0.01 else b["z"]

        def hfoot_(i_):                                   # v2.16ad: a house's wall foot (the one foot of v1.86)
            b_ = bld[i_]
            if b_["fl"] <= 0:
                return b_["z"]
            if i_ not in FOOT_OF:
                R_ = b_["ring"]
                FOOT_OF[i_] = min(foot_(b_, a2_, c2_) for a2_, c2_ in zip(R_, R_[1:] + R_[:1]))
            return FOOT_OF[i_]
        PARTY_TO.clear()
        PARTY_REST.clear()
        PARTY_REST2.clear()
        N_PARTY_UP[0] = 0
        N_PARTY_RUN = [0]
        N_PARTY_REST = [0]
        PARTY = _party_skip(bld)                          # v1.88: a shared side gets one wall, not two
        log.append(u"house sides shared with a neighbour (v1.88, Aras 20 Nov 09:51 \"two walls in the same place\"): "
                   u"%d built once, by the taller house" % len(PARTY))
        for bi, b in enumerate(bld):
            top_extra = 0.6 if b["fl"] >= FLAT_FLOORS else 0.0
            R = b["ring"]
            # v2.16ab (Aras 26 Nov 20:01 UTC "why it wouldnt close the edges"; Desktop check of v2.16aa, 27 Nov 2026: 284
            # spots where the walls of two houses end 3 to 18 cm from each other): Archicad joins walls only where
            # their REFERENCE lines meet. v2.15 made neighbouring outlines share their corners, but each house's
            # reference lines were its outline pulled in by its own outer skin (core-outside lines) or half its wall
            # (centre lines), so the lines of two houses never shared a point. The reference line is now the outline
            # itself (the wall's outside face, body inside as before): where two outlines share a corner, the walls of
            # both houses end on that one point
            Rc = list(R)
            st_ = _scr_t()                        # v1.87: screed over the floor core: wall ends at the core tops
            nR_ = len(R)
            for ei_, ((a, c), (ac_, cc_)) in enumerate(zip(zip(R, R[1:] + R[:1]), zip(Rc, Rc[1:] + Rc[:1]))):
                ln = math.hypot(c[0] - a[0], c[1] - a[1])
                if ln < 0.02:                             # v2.16ab: was 0.3: a short side left out opened the envelope
                    continue                              # between its two neighbours (147 spots, Desktop check)
                rs_ = [None]                              # v2.16ac: a shared side may have an open part at each end
                if (bi, ei_) in PARTY and PARTY_REST.get((bi, ei_)) and PARTY_REST2.get((bi, ei_)):
                    rs_ = [PARTY_REST[(bi, ei_)], PARTY_REST2[(bi, ei_)]]
                ac0_, cc0_ = ac_, cc_
                for rs1_ in rs_:
                    ac_, cc_ = ac0_, cc0_
                    rest_ = None
                    up_ = None
                    if (bi, ei_) in PARTY:                   # v1.88: the neighbour's wall stands on this side
                        rest_ = rs1_ or PARTY_REST.get((bi, ei_))
                        if not rest_:
                            bj_u_ = PARTY_TO.get((bi, ei_), (None,))[0]   # v2.14: the neighbour's wall ends lower than
                            if bj_u_ is None:                             # this house's top: the part above it is built
                                continue                                  # on this side
                            up_ = []
                            if _house_top(b) > _house_top(bld[bj_u_]) + (0.05 if PARTY_UP_ON else PARTY_GAP_M):
                                up_.append((_house_top(bld[bj_u_]), _house_top(b)))
                            # v2.16ad (Desktop check of v2.16ac, 27 Nov 2026: the one house side left without a wall,
                            # -696.6,915.4: its wall was left to a neighbour standing 2.53 m higher on the slope, so
                            # from this house's foot up to the neighbour's foot nothing stood there): the part of this
                            # side under the neighbour's wall foot is this house's own wall (and, as in v2.14, the part
                            # above the neighbour's wall top), from PARTY_GAP_M of open height
                            if hfoot_(bi) < hfoot_(bj_u_) - PARTY_GAP_M:
                                up_.append((hfoot_(bi), min(hfoot_(bj_u_), _house_top(b))))
                            if not up_:
                                up_ = None
                                continue
                            rest_ = (0.0, ln)
                            N_PARTY_UP[0] += 1
                            N_PARTY_REST[0] -= 1
                        a0_, c0_ = ac_, cc_                  # v2.04: only the part it leaves open
                        ac_ = (a0_[0] + (c0_[0] - a0_[0]) * rest_[0] / ln, a0_[1] + (c0_[1] - a0_[1]) * rest_[0] / ln)
                        cc_ = (a0_[0] + (c0_[0] - a0_[0]) * rest_[1] / ln, a0_[1] + (c0_[1] - a0_[1]) * rest_[1] / ln)
                        N_PARTY_REST[0] += 1
                    for nb_, at_end_ in (((bi, (ei_ - 1) % nR_), False), ((bi, (ei_ + 1) % nR_), True)):
                        if nb_ not in PARTY_TO or rest_ is not None:   # v1.91: run on to the neighbour's wall reference line
                            continue
                        bj_, ej_ = PARTY_TO[nb_]
                        Rj_ = _ref_ring(bld[bj_])
                        q0_, q1_ = Rj_[ej_], Rj_[(ej_ + 1) % len(Rj_)]
                        m_ = _meet(ac_, cc_, q0_, q1_) if at_end_ else _meet(cc_, ac_, q0_, q1_)
                        if m_ is not None:
                            if at_end_:
                                cc_ = m_
                            else:
                                ac_ = m_
                            N_PARTY_RUN[0] += 1
                    on = ((c[1] - a[1]) / ln, -(c[0] - a[0]) / ln)        # outward normal (ring counter-clockwise)
                    faces = b["fl"] > 0 and any(on[0] * -r[5][0] + on[1] * -r[5][1] > 0.05 for r in b["views"]) and \
                        rest_ is None                         # v2.04: no openings in a party-wall remainder
                    if up_ is not None:                   # v2.14: one wall from the neighbour's wall top to this house's top
                        flr_ = [(None, u0_, u1_ - u0_) for u0_, u1_ in up_]   # v2.16ad: and one under its foot
                    elif b["fl"] < 0:                     # the hall: one wall, into the ground
                        flr_ = [(None, b["z"] - PLINTH, b["h"] + PLINTH + top_extra)]
                    else:                                 # v1.72: one wall per side per storey (Aras 13:17)
                        fh0 = b["h"] / b["fl"]
                        flr_ = [(k_, b["z"] + k_ * fh0 - (st_ if k_ else 0.0),
                                 fh0 + (top_extra if k_ == b["fl"] - 1 else 0.0) + (st_ if k_ else 0.0)
                                 - (st_ if k_ < b["fl"] - 1 else 0.0)) for k_ in range(b["fl"])]
                    if b["fl"] > 0 and up_ is None:       # v1.74; v1.86: ONE foot for the whole house (Aras 09:20 "their
                        # height changes ever so slightly so intersect command doest works"): the lowest of its sides
                        if bi not in FOOT_OF:
                            FOOT_OF[bi] = min(foot_(b, a2_, c2_) for a2_, c2_ in zip(R, R[1:] + R[:1]))
                        f_ = FOOT_OF[bi]
                        flr_ = [(k_, f_, hh_ + zb_ - f_) if k_ == 0 else (k_, zb_, hh_) for k_, zb_, hh_ in flr_]
                    for k_, zb_, hh_ in flr_:
                        # v1.85 (Aras 19 Nov 09:16 "something is wrong with house drawings"): centre reference lines
                        # that meet at the corners (were outside-face lines whose ends left the wall layers showing)
                        if WALL_SIDE[0] is None:              # v2.16ab: every house wall has its body on one side now
                            WALL_SIDE[0] = _wall_side(ac, xy, ac_, cc_, on, b, log)
                        e0_, e1_ = (cc_, ac_) if WALL_SIDE[0] == "rev" else (ac_, cc_)
                        if math.hypot(e1_[0] - e0_[0], e1_[1] - e0_[1]) < 0.02:   # v2.13ab: a side the snap shrank
                            N_SHORT_W[0] += 1                 # to nothing (Desktop v2.13aa: 1 zero-length wall refused, 3
                            continue                          # under 1 cm)
                        zr_ = round(zb_ - z0, 3)              # v1.91: top and foot rounded, height = their difference, so
                        walls.append(dict(begCoordinate=xy(e0_), endCoordinate=xy(e1_), zCoordinate=zr_,   # every side and
                                          height=round(round(zb_ + hh_ - z0, 3) - zr_, 3), thickness=_wt(b),   # storey meet exactly
                                          referenceLineLocation="Outside",
                                          _house=True, _wh=b.get("_wh"),
                                          _mat="heritage_red" if b["fab"] in HERITAGE_FABS else None,
                                          **dict(_wcomp(b), **L("BG buildings"))))
                        wmeta.append((bi, ln, faces, a, c, on, k_))
        log.append(u"house walls (v1.91): %d wall end(s) run on to the neighbour's wall on a shared side (T-junctions)"
                   % N_PARTY_RUN[0])
        if N_SHORT_W[0]:
            log.append(u"house walls (v2.13ab): %d wall piece(s) under 2 cm long left out" % N_SHORT_W[0])
        log.append(u"house walls (v2.04): %d shared side(s) only partly covered by the neighbour's wall: the open part "
                   u"built as its own wall" % N_PARTY_REST[0])
        log.append(u"house walls (v2.07): %d wall end(s) that stopped short moved onto the nearest wall (T-junction, corner or "
                   u"wall in line)"
                   % _snap_wall_ends(walls))
        try:                                              # v2.16af: twins and short loose pieces out
            _wall_drop(walls, wmeta, log)
        except Exception as ex:
            log.append(u"FLAG house walls (v2.16af): twin / loose pieces not checked (%s)" % ex)
        try:                                              # v2.14: house wall ends run on into a neighbour
            if WALL_PIECES:
                FILL_W.extend(_wall_fill(walls, wmeta, list(FILL_W), lambda bi_: _core_out(bld[bi_]),
                                         lambda bi_: bld[bi_].get("ring"), log))
            _wall_open_ends(walls, wmeta, log)            # v2.15: how many house wall ends meet nothing
        except Exception as ex:
            log.append(u"FLAG house wall ends not run on (v2.14): %s" % ex)
        log.append(u"house walls (v2.14 / v2.16ad): %d shared side(s) with this house's own wall above the neighbour's wall "
                   u"top or under its foot (open there by more than %.2f m)" % (N_PARTY_UP[0], PARTY_GAP_M))
        if FILL_W:                                        # v2.10: after the walls that have a meta row
            log.append(u"house walls (v2.10): %d short wall(s) close a 5-50 cm step to a parallel wall" % len(FILL_W))
            walls += FILL_W
            del FILL_W[:]
        wg = ac.create("CreateWalls", "wallsData", walls, u"walls") if "CreateWalls" not in miss else []
        made += [g for g in wg if g]
        for g, mt in zip(wg, wmeta):                      # v1.45: the house group
            if g and bld[mt[0]]["fl"] > 0:
                BGRP.setdefault(mt[0], []).append(g)
        n_wsub = 0
        for g, mt, w_ in zip(wg, wmeta, walls):              # v1.31: the hall; v1.44: every wall whose foot is buried
            if not g:
                continue
            zg_ = [tin.z(q["x"], q["y"]) for q in (w_["begCoordinate"], w_["endCoordinate"])]
            if bld[mt[0]]["fl"] < 0 or any(z_ is not None and z_ > w_["zCoordinate"] + z0 + 0.02 for z_ in zg_):
                EXTRA_OPS.append((g, "Subtraction", [w_["begCoordinate"], w_["endCoordinate"]]))
                n_wsub += 1
        log.append(u"SEO: %d house / hall wall(s) with their foot under the surveyed ground cut it" % n_wsub)
        wins, doors, bals, rails = [], [], [], []
        door_wall = {}                                # v1.14: per building the longest wall a cut sees gets the door
        for g, (bi, ln, faces, a_, c_, on_, k_) in zip(wg, wmeta):
            if g and faces and k_ in (0, None) and ln >= DOOR_W + 2.0 and ln > door_wall.get(bi, (None, 0.0))[1]:
                door_wall[bi] = (g, ln)
        for g, (bi, ln, faces, a_, c_, on_, k_) in zip(wg, wmeta):
            if not g or not faces or ln < WIN_W + 1.0:
                continue
            b = bld[bi]
            fh = b["h"] / b["fl"]
            trad_ = b.get("fab") == "traditional"    # v1.46: Bergama KAIP opening sizes in the historic core (R9)
            ww_, wh_ = (WIN_W_TRAD, WIN_H_TRAD) if trad_ else (WIN_W, WIN_H)
            dw_, dh_ = (DOOR_W_TRAD, DOOR_H_TRAD) if trad_ else (DOOR_W, DOOR_H)
            nw = max(1, int((ln - 1.0) // WIN_STEP))
            x0 = (ln - (nw - 1) * WIN_STEP) / 2.0
            has_door = door_wall.get(bi, (None,))[0] == g
            if has_door:
                doors.append(dict(ownerWallId={"guid": g}, width=dw_, height=dh_, sillHeight=round(b["z"] - FOOT_OF.get(bi, b["z"]), 2),
                                  centerOffset=round(ln / 2.0, 2)))
            u_ = ((c_[0] - a_[0]) / ln, (c_[1] - a_[1]) / ln)
            for i in ([k_] if k_ is not None else range(b["fl"])):   # v1.44: this storey's wall only
                for j in range(nw):
                    xo = x0 + j * WIN_STEP
                    if i == 0 and has_door and abs(xo - ln / 2.0) < (dw_ + ww_) / 2.0 + 0.3:
                        continue                      # the door's place on the ground floor
                    wins.append(dict(ownerWallId={"guid": g}, width=ww_, height=round(min(wh_, fh * 0.5), 2),
                                     sillHeight=round((0 if k_ is not None else i * fh) + min(WIN_SILL, fh * 0.3)
                                                      + (_scr_t() if k_ else 0.0)   # v1.87: wall starts at the core top
                                                      + (b["z"] - FOOT_OF.get(bi, b["z"]) if k_ == 0 else 0.0), 2),   # v1.74; v1.86 one foot
                                     centerOffset=round(xo, 2)))
                    if b["fl"] >= BAL_FLOORS and i >= 1 and j % 2 == 0 and ln >= BAL_W + 1.0:
                        lv = round(b["z"] + i * fh - z0, 3)   # v1.14: a balcony on this window bay
                        m_ = (a_[0] + u_[0] * xo, a_[1] + u_[1] * xo)
                        p1 = (m_[0] - u_[0] * BAL_W / 2, m_[1] - u_[1] * BAL_W / 2)
                        p2 = (m_[0] + u_[0] * BAL_W / 2, m_[1] + u_[1] * BAL_W / 2)
                        q1 = (p1[0] + on_[0] * BAL_D, p1[1] + on_[1] * BAL_D)
                        q2 = (p2[0] + on_[0] * BAL_D, p2[1] + on_[1] * BAL_D)
                        bals.append(dict(level=lv, thickness=BAL_T, polygonCoordinates=[xy(p1), xy(p2), xy(q2), xy(q1)],
                                         **L("BG buildings")))
                        rails.append([(p1, q1, q2, p2), lv])   # v1.83: one railing per balcony
                        c_r = xy(((p1[0] + q2[0]) / 2.0, (p1[1] + q2[1]) / 2.0))   # v1.98: for the cleanup
                        RAIL_CTR.append((c_r["x"], c_r["y"]))
        if wins and "CreateWindows" not in miss:
            made += [g for g in ac.create("CreateWindows", "windowsData", wins, u"windows (walls facing a cut)") if g]
        if doors and ac.has("CreateDoors"):           # v1.14
            made += [g for g in ac.create("CreateDoors", "doorsData", doors, u"ground-floor doors") if g]
        elif doors:
            log.append(u"FLAG Tapir has no CreateDoors: %d ground-floor doors not made (update Tapir)" % len(doors))
        if bals and "CreateSlabs" not in miss:
            made += [g for g in ac.create("CreateSlabs", "slabsData", bals, u"balcony slabs (blocks of %d+ floors)"
                                          % BAL_FLOORS) if g]
        if rails:                                 # v1.83 (Aras 19 Nov 09:01 "balcony rails as one railing per balcony")
            left_ = rails
            nm_r = _rail_part(ac, miss, log)            # v1.96: one light GDL railing object per balcony
            if nm_r:
                ob_ = []
                for P_, lv_ in rails:
                    p1, q1, q2, p2 = P_
                    w_ = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
                    d_ = math.hypot(q1[0] - p1[0], q1[1] - p1[1])
                    ux_, uy_ = (p2[0] - p1[0]) / (w_ or 1.0), (p2[1] - p1[1]) / (w_ or 1.0)
                    if ux_ * (q1[1] - p1[1]) - uy_ * (q1[0] - p1[0]) < 0:   # outward is to the right: start at p2
                        o_, ux_, uy_ = p2, -ux_, -uy_
                    else:
                        o_ = p1
                    ob_.append(dict(libraryPartName=nm_r, coordinates=dict(xy(o_), z=lv_),
                                    dimensions=dict(x=round(w_, 3), y=round(d_, 3), z=RAIL_H),
                                    angle=round(math.atan2(uy_, ux_), 5)))
                g_ = ac.create("CreateObjects", "objectsData", ob_, u"balcony railings (v1.96, one GDL object each)")
                made += [g for g in g_ if g]
                left_ = [r_ for r_, g in zip(rails, g_) if not g]
                log.append(u"balcony railings (v1.96, 3D speed): %d light railing objects (top and bottom rail, corner "
                           u"posts, bars every %.2f m, %.2f m high) instead of Railing-tool railings; %d left" % (
                               len(rails) - len(left_), RAIL_GAP_M, RAIL_H, len(left_)))
            if left_ and ac.has("CreateRailings"):
                g_ = ac.create("CreateRailings", "railingsData", [dict(coordinates=[xy(q) for q in P_], floorIndex=0,
                               bottomOffset=lv_, height=RAIL_H) for P_, lv_ in left_], u"balcony railings (Railing tool)")
                made += [g for g in g_ if g]
                left_ = [r_ for r_, g in zip(left_, g_) if not g]
                if left_:
                    log.append(u"FLAG balcony railings: %d refused by Archicad, made as 3 thin walls each" % len(left_))
            elif left_:
                log.append(u"FLAG Tapir has no CreateRailings: balcony rails made as 3 thin walls each (update Tapir)")
            if left_ and "CreateWalls" not in miss:
                made += [g for g in ac.create("CreateWalls", "wallsData", [
                    dict(begCoordinate=xy(e0), endCoordinate=xy(e1), zCoordinate=lv_, height=RAIL_H, thickness=0.05,
                         referenceLineLocation="Center", **L("BG buildings"))
                    for P_, lv_ in left_ for e0, e1 in zip(P_, P_[1:])], u"balcony rails") if g]
        log.append(u"house detail (drawing rules, not surveyed): %d doors, %d windows, %d balconies; %d houses with no "
                   u"floor count built as 1 floor (ASSUMED)" % (len(doors), len(wins), len(bals), skipped))

        # ---- roofs and slabs
        roofs, flats, slabs = [], [], []
        ground_i, flats_n = [], []                    # v1.31
        SL_BI, RO_BI = [], []                         # v1.45: house of each slab / roof (groups)
        for bi_, b in enumerate(bld):
            if b["fl"] < 0:
                continue                              # Kızıl Avlu: the roofless Roman hall
            poly = [xy(q) for q in b["ring"]]
            co_s = _core_out(b)                       # v2.16 (Aras 26 Nov: slabs and foundations must meet the walls at
            poly_in = [xy(q) for q in _inset(b["ring"], co_s if co_s is not None else _wt(b) / 2.0)]   # the core): the
            # raft, floors and flat roof run to the OUTSIDE face of the wall core (half into a one-material wall), so the
            # walls stand on the raft and carry the floors; the outer skins still cover the slab edge (v1.85: it ended
            # at the walls' inside face and only touched them)
            top = round(b["z"] + b["h"] - z0, 3)
            if b["fl"] >= FLAT_FLOORS:
                # v1.28 (Aras 20:10 "give both slabs and roofs to every building"): the flat roof is a Roof-tool
                # single-plane roof, FLAT_ROOF_DEG fall from its longest edge (a slab only if Archicad refuses it)
                R0 = _inset(b["ring"], _wt(b))      # v1.85: the flat roof sits inside the parapet walls
                ka = max(range(len(R0)), key=lambda k_: math.hypot(R0[(k_ + 1) % len(R0)][0] - R0[k_][0],
                                                                   R0[(k_ + 1) % len(R0)][1] - R0[k_][1]))
                roofs.append(dict(level=top, polygonCoordinates=poly_in, **_ccomp("roof_flat", 0.3, "Basic"),
                                  pivotLine=dict(begCoordinate=xy(R0[ka]), endCoordinate=xy(R0[(ka + 1) % len(R0)])),
                                  angle=round(math.radians(FLAT_ROOF_DEG), 5)))
                R_ = b["ring"]                        # v1.14: a cornice band, the footprint pushed out CORNICE_M
                cor = []
                for k_ in range(len(R_)):
                    a2, v2, c2 = R_[k_ - 1], R_[k_], R_[(k_ + 1) % len(R_)]
                    l1, l2 = math.hypot(v2[0] - a2[0], v2[1] - a2[1]) or 1e-9, math.hypot(c2[0] - v2[0], c2[1] - v2[1]) or 1e-9
                    n1 = ((v2[1] - a2[1]) / l1, -(v2[0] - a2[0]) / l1)
                    n2 = ((c2[1] - v2[1]) / l2, -(c2[0] - v2[0]) / l2)
                    nx_, ny_ = n1[0] + n2[0], n1[1] + n2[1]
                    d_ = nx_ * n1[0] + ny_ * n1[1]
                    f_ = CORNICE_M / d_ if d_ > 0.3 else CORNICE_M
                    cor.append(xy((v2[0] + nx_ * f_, v2[1] + ny_ * f_)))
                if HOUSE_CORNICE:                     # v1.85: off (a drawing-rule band that read as a loose layer)
                    flats.append(dict(level=round(top - CORNICE_T, 3), thickness=CORNICE_T, polygonCoordinates=cor,
                                      **L("BG buildings")))
            else:
                roofs.append(dict(level=top, polygonCoordinates=poly, eavesOverhang=EAVE_M, **dict(_ccomp("roof_tile", 0.25)),
                                  levels=[{"levelHeight": 20.0, "levelAngle": math.radians(ROOF_DEG)}]))   # polyroof (hip)
            fh = b["h"] / b["fl"]                     # v1.28 (Aras 20:10): a floor slab per storey in EVERY building
            # v1.44: the ground-floor slab is the raft: down to RAFT_T_M under the lowest ground under the footprint
            R0 = b["ring"]
            smp_ = list(R0) + [((R0[k_][0] + R0[k_ - 1][0]) / 2.0, (R0[k_][1] + R0[k_ - 1][1]) / 2.0)
                               for k_ in range(len(R0))] + [(sum(q[0] for q in R0) / len(R0), sum(q[1] for q in R0) / len(R0))]
            zg_ = [z_ for z_ in (tin.z(q[0] - ox, q[1] - oy) for q in smp_) if z_ is not None]
            zlo_ = min(zg_ + [b["z"]])
            N_RAFT[0] += 1
            N_RAFT[1] = max(N_RAFT[1], b["z"] - zlo_)
            slabs += [dict(level=round(b["z"] - z0, 3), thickness=round(b["z"] - zlo_ + RAFT_T_M, 3),
                           polygonCoordinates=poly_in,   # v1.88 (Aras 20 Nov 09:53 "slab extends to the outer face of the walls"): inside the walls _mat=u"heritage_red" if b["fab"] in HERITAGE_FABS else u"rc",
                           **L("BG buildings"))]
            slabs += [dict(level=round(b["z"] + i * fh - _scr_t() - z0, 3), polygonCoordinates=poly_in,   # v1.85: inside the walls
                           **dict(_ccomp("floor_rc", 0.25), **dict(L("BG buildings"), **(   # v1.87: level = core top
                               {"referencePlaneLocation": "CoreTop"} if "floor_rc" in COMP_ID else {}))))
                       for i in range(1, b["fl"])]
            ground_i.append(len(flats_n) + len(slabs) - b["fl"])     # v1.31: index of its ground slab in slabs
            SL_BI.extend([bi_] * b["fl"])
            RO_BI.append(bi_)
        log.append(u"raft foundations: %d houses, top = ground floor (survey ground at the centroid), bottom %.2f m "
                   u"(ASSUMED) under the lowest survey ground under the footprint (deepest step %.2f m); each cuts the "
                   u"ground upwards (SEO)" % (N_RAFT[0], RAFT_T_M, N_RAFT[1]))
        if "CreateRoofs" not in miss and roofs:
            rg = ac.create("CreateRoofs", "roofsData", roofs, u"roofs (hipped + flat single-plane)")
            made += [g for g in rg if g]
            for g, bi_ in zip(rg, RO_BI):                 # v1.45: the house group
                if g:
                    BGRP.setdefault(bi_, []).append(g)
            rdrop_ = set(getattr(ac, "last_drop", set()))   # v2.16ab: built in the other file, not refused
            bad_ = [i_ for i_, g in enumerate(rg) if not g and i_ not in rdrop_]   # v1.43: again as a single-plane roof
            if bad_:
                r2_ = []
                for i_ in bad_:
                    pc_ = roofs[i_]["polygonCoordinates"]
                    ka = max(range(len(pc_)), key=lambda k_: math.hypot(pc_[(k_ + 1) % len(pc_)]["x"] - pc_[k_]["x"],
                                                                       pc_[(k_ + 1) % len(pc_)]["y"] - pc_[k_]["y"]))
                    r2_.append(dict(level=roofs[i_]["level"], thickness=0.3, structureType="Basic", polygonCoordinates=pc_,
                                    pivotLine=dict(begCoordinate=pc_[ka], endCoordinate=pc_[(ka + 1) % len(pc_)]),
                                    angle=round(math.radians(FLAT_ROOF_DEG), 5)))
                g2_ = ac.create("CreateRoofs", "roofsData", r2_, u"roofs refused as hipped: single-plane Roof tool")
                for i_, g in zip(bad_, g2_):
                    if g:
                        rg[i_] = g
                        made.append(g)
            flats += [dict(level=r_["level"], thickness=0.3, polygonCoordinates=r_["polygonCoordinates"],
                           **L("BG buildings")) for i_, (r_, g) in enumerate(zip(roofs, rg))
                      if not g and i_ not in rdrop_]      # a roof Archicad refused: flat
        if "CreateSlabs" not in miss:
            gs_ = ac.create("CreateSlabs", "slabsData", flats + slabs, u"flat roofs + cut floor slabs")
            sdrop_ = set(getattr(ac, "last_drop", set()))   # v2.16ab: the other file's slabs are not refusals (the
            fx_ = [i_ for i_, g in enumerate(gs_) if not g and i_ not in sdrop_]   # proposal log said 4076); v2.11ah
            if fx_:
                sd_ = flats + slabs
                re_, ri_ = [], []
                for i_ in fx_:
                    pc2_ = _clean_ring_dicts(sd_[i_]["polygonCoordinates"])
                    if pc2_:
                        re_.append(dict(sd_[i_], polygonCoordinates=pc2_))
                        ri_.append(i_)
                g3_ = ac.create("CreateSlabs", "slabsData", re_, u"flat roofs + cut floor slabs, outlines cleaned") \
                    if re_ else []
                n3_ = 0
                for i_, g in zip(ri_, g3_):
                    if g:
                        gs_[i_] = g
                        n3_ += 1
                        if i_ >= len(flats):
                            slabs[i_ - len(flats)] = re_[ri_.index(i_)]
                log.append(u"flat roofs + cut floor slabs (v2.11ah): %d refused, %d made again from a cleaned outline "
                           u"(self-crossings and slivers under 1 cm taken out)%s" % (
                               len(fx_), n3_, u"" if n3_ == len(fx_) else u"; FLAG %d still refused" % (len(fx_) - n3_)))
            made += [g for g in gs_ if g]
            gsl_ = gs_[len(flats):]                   # v1.31: each building's ground slab cuts the ground above it
            for g, bi_ in zip(gsl_, SL_BI):               # v1.45: the house group
                if g:
                    BGRP.setdefault(bi_, []).append(g)
            sl_ = (flats + slabs)[len(flats):]
            EXTRA_OPS.extend((gsl_[i], "SubtractionUpwards", sl_[i]["polygonCoordinates"]) for i in ground_i
                             if 0 <= i < len(gsl_) and gsl_[i])

        # ---- v1.44 (Aras 11:18 "those rafts should connect columns and that columns should be connected by beams"):
        # a frame in every framed house: columns on the raft, beams under every floor slab and the roof
        fcols, fbeams, n_fh, n_fskip = [], [], 0, 0
        FC_BI, FB_BI = [], []                         # v1.45: house of each column / beam (groups)
        for bi_, b in enumerate(bld):
            if b["fl"] <= 0 or b["fab"] in HERITAGE_FABS or b["fab"] in FRAME_SKIP_FABS or not CONTEXT_FRAMES:
                n_fskip += 1                          # masonry: the Roman hall, sacred and monument buildings
                continue                              # v1.49: no frame in the survey (context) houses
            R0 = b["ring"]
            n0_ = len(R0)
            Ri = []                                   # the footprint pulled in half a wall: the frame's centre line
            for k_ in range(n0_):
                a2, v2, c2 = R0[k_ - 1], R0[k_], R0[(k_ + 1) % n0_]
                l1 = math.hypot(v2[0] - a2[0], v2[1] - a2[1]) or 1e-9
                l2 = math.hypot(c2[0] - v2[0], c2[1] - v2[1]) or 1e-9
                n1 = ((v2[1] - a2[1]) / l1, -(v2[0] - a2[0]) / l1)
                n2 = ((c2[1] - v2[1]) / l2, -(c2[0] - v2[0]) / l2)
                nx_, ny_ = n1[0] + n2[0], n1[1] + n2[1]
                d_ = nx_ * n1[0] + ny_ * n1[1]
                f_ = (_wt(b) / 2.0) / d_ if d_ > 0.3 else _wt(b) / 2.0
                Ri.append((v2[0] - nx_ * f_, v2[1] - ny_ * f_))
            if abs(area(Ri)) < 4.0:
                continue
            ka = max(range(n0_), key=lambda k_: math.hypot(Ri[(k_ + 1) % n0_][0] - Ri[k_][0], Ri[(k_ + 1) % n0_][1] - Ri[k_][1]))
            ex_, ey_ = Ri[(ka + 1) % n0_][0] - Ri[ka][0], Ri[(ka + 1) % n0_][1] - Ri[ka][1]
            le_ = math.hypot(ex_, ey_) or 1e-9
            U_ = (ex_ / le_, ey_ / le_)
            W_ = (-U_[1], U_[0])
            o_ = Ri[ka]
            cT = lambda p: (p[0] - o_[0]) * U_[0] + (p[1] - o_[1]) * U_[1]
            cW = lambda p: (p[0] - o_[0]) * W_[0] + (p[1] - o_[1]) * W_[1]
            at_ = lambda t, w: (o_[0] + U_[0] * t + W_[0] * w, o_[1] + U_[1] * t + W_[1] * w)
            cp_ = list(Ri)                            # column points: corners, grid hits, grid crossings
            segs_ = [(Ri[k_], Ri[(k_ + 1) % n0_]) for k_ in range(n0_)]
            fam = []
            for crd, alo in ((cW, cT), (cT, cW)):     # grid lines along U (at w = c) and along W (at t = c)
                vs = [crd(p) for p in Ri]
                cs, c_ = [], min(vs) + FRAME_SP_M
                while c_ < max(vs) - 0.5:
                    cs.append(c_)
                    c_ += FRAME_SP_M
                fam.append(cs)
                for c_ in cs:
                    hit = []
                    for p, q in segs_:
                        vp, vq = crd(p), crd(q)
                        if (vp - c_) * (vq - c_) < 0:
                            r_ = (c_ - vp) / (vq - vp)
                            hit.append((p[0] + (q[0] - p[0]) * r_, p[1] + (q[1] - p[1]) * r_))
                    hit.sort(key=alo)
                    cp_ += hit
                    for k_ in range(0, len(hit) - 1, 2):
                        segs_.append((hit[k_], hit[k_ + 1]))
            for w_ in fam[0]:
                for t_ in fam[1]:
                    p = at_(t_, w_)
                    if _inpoly(p, Ri) and min(_seg_d(p, a_, c_) for a_, c_ in zip(Ri, Ri[1:] + Ri[:1])) > 0.5:
                        cp_.append(p)
            uq = []
            for p in cp_:
                if all(math.hypot(p[0] - q[0], p[1] - q[1]) > 0.5 for q in uq):
                    uq.append(p)
            n_fh += 1
            fhc_ = b["h"] / b["fl"]                   # v1.44: one column per storey, slab top to the slab above
            fcols += [dict(coordinates=dict(xy(p), z=round(b["z"] + k_ * fhc_ - z0, 3)), height=round(fhc_ - 0.25, 3),
                           circleBased=False, width=FRAME_COL_M, depth=FRAME_COL_M, _mat="rc")
                      for k_ in range(b["fl"]) for p in uq]   # v1.72: one per storey again
            FC_BI.extend([bi_] * (b["fl"] * len(uq)))
            fh_ = b["h"] / b["fl"]
            spans_ = []                               # v1.44 (Aras 11:37 "single beam travelling all across the grid"):
            for p, q in segs_:                        # every beam line split at each column on it: one beam per span
                Lq = math.hypot(q[0] - p[0], q[1] - p[1])
                if Lq < 0.3:
                    continue
                ts_ = [0.0, 1.0]                      # v1.71: one beam per grid line (was split at every column)
                ts_ = [t_ for t_ in ts_ if 0.0 <= t_ <= 1.0]
                for t0_, t1_ in zip(ts_, ts_[1:]):
                    if (t1_ - t0_) * Lq >= 0.3:
                        spans_.append(((p[0] + (q[0] - p[0]) * t0_, p[1] + (q[1] - p[1]) * t0_),
                                       (p[0] + (q[0] - p[0]) * t1_, p[1] + (q[1] - p[1]) * t1_)))
            for i in range(1, b["fl"] + 1):           # under each floor slab and under the roof
                zt_ = round(b["z"] + i * fh_ - 0.25 - z0, 3)
                fbeams += [dict(begCoordinate=xy(p), endCoordinate=xy(q), zCoordinate=zt_, width=FRAME_BEAM_W,
                                height=FRAME_BEAM_H, _mat="rc") for p, q in spans_]
                FB_BI.extend([bi_] * len(spans_))
        if fcols and "CreateColumns" not in miss:
            t_ = ac.create("CreateColumns", "columnsData", fcols[:1], u"house frame columns (square test)")
            if not t_[0]:                             # Tapir took no square column: round ones of the same width
                log.append(u"FLAG house frame: square columns refused, made round (diameter %.2f m)" % FRAME_COL_M)
                fcols = [dict(((k_, v_) for k_, v_ in c_.items() if k_ != "depth"), circleBased=True) for c_ in fcols]
                made += [g for g in ac.create("CreateColumns", "columnsData", fcols, u"house frame columns (Column tool)") if g]
            else:
                g2_ = ac.create("CreateColumns", "columnsData", fcols[1:], u"house frame columns (Column tool)")
                t_ = list(t_) + list(g2_)
                made += [g for g in t_ if g]
            for g, bi_ in zip(t_ if t_ and t_[0] else [], FC_BI):   # v1.45: the house group
                if g:
                    BGRP.setdefault(bi_, []).append(g)
        if fbeams and "CreateBeams" not in miss:
            gb_ = ac.create("CreateBeams", "beamsData", fbeams, u"house frame beams (Beam tool)")
            made += [g for g in gb_ if g]
            for g, bi_ in zip(gb_, FB_BI):                # v1.45: the house group
                if g:
                    BGRP.setdefault(bi_, []).append(g)
        log.append(u"house frames: %d houses, %d columns (%.2f m square, one per storey, slab to slab), %d beams (one per span) (%.2f x %.2f m "
                   u"under every floor slab and the roof, along the footprint and the %.1f m grid); sizes and grid ASSUMED; "
                   u"%d buildings without a frame (masonry: traditional, sacred, monument, Kizil Avlu%s)" % (
                       n_fh, len(fcols), FRAME_COL_M, len(fbeams), FRAME_BEAM_W, FRAME_BEAM_H, FRAME_SP_M, n_fskip,
                       u"" if CONTEXT_FRAMES else u"; survey houses get no frame since v1.49"))   # v1.55

        # ---- v1.6 canopies (Q500 and the low water of the nearest cut, from the Sections cache)
        try:
            with open(os.path.join(BERGAMA_ROOT, "cached", "bergama_sections", "cuts.json"), encoding="utf-8") as f:
                CJ_ = json.load(f).get("cuts", {})
        except Exception:
            CJ_ = {}

        def near_cut(x, y):
            best = None
            for name, A, B, Ln, u, n in rects:
                s_, o_ = so((x, y), A, u, n)
                d_ = abs(o_) + max(0.0, -s_, s_ - Ln)
                if name in CJ_ and CJ_[name].get("levels") and (best is None or d_ < best[0]):
                    best = (d_, name)
            return CJ_[best[1]]["levels"] if best else {}

        def q500_at(x, y):
            lv = near_cut(x, y).get("q500")
            return lv[0] if lv else None

        def wet_at(x, y, g):
            lv = [v[0] for v in near_cut(x, y).values() if isinstance(v, list) and v and v[0] is not None]
            return bool(lv) and g < min(lv) + 0.3

        try:
            made += build_canopies(ac, miss, log, rects, inside, tin, ox, oy, z0, xy, q500_at, wet_at)
        except Exception as ex:
            import traceback
            log.append(u"FLAG canopies not built (%s: %s) %s" % (type(ex).__name__, ex, traceback.format_exc()[-400:]))
        try:                                              # v1.16: his masterplan pieces on his points
            made += build_site(ac, miss, log, xy, z0, tin, ox, oy, [p for p in SP if p[0] not in ("rock", "su_bitkii", "sazlik")])
            site_accuracy(ac, log, ox, oy)                # v1.16: read back + compare, FLAG over 5 cm
        except Exception as ex:
            import traceback
            log.append(u"FLAG masterplan pieces not built (%s: %s) %s" % (type(ex).__name__, ex,
                                                                          traceback.format_exc()[-400:]))
        try:                                              # v1.29: the whole Selinos
            made += build_selinos(ac, miss, log, xy, z0, tin, ox, oy, rects, inside, contours, pts, CJ_,
                                  [p for p in SP if p[0] in ("rock", "su_bitkii", "sazlik")])
        except Exception as ex:
            import traceback
            log.append(u"FLAG Selinos not built (%s: %s) %s" % (type(ex).__name__, ex, traceback.format_exc()[-400:]))
        try:                                              # v1.45: bank zones, objects, people + cars
            made += build_banks(ac, miss, log, xy, z0, tin, ox, oy, survey)
        except Exception as ex:
            import traceback
            log.append(u"FLAG bank zones not built (%s: %s) %s" % (type(ex).__name__, ex, traceback.format_exc()[-400:]))
        try:                                              # v1.44: the survey stairs
            made += build_survey_stairs(ac, miss, log, xy, z0, tin, ox, oy, survey.get("_stairs") or [])
        except Exception as ex:
            import traceback
            log.append(u"FLAG survey stairs not built (%s: %s) %s" % (type(ex).__name__, ex, traceback.format_exc()[-400:]))
        try:                                              # v1.44: the survey trees
            made += build_survey_trees(ac, miss, log, xy, z0, tin, ox, oy, survey, bld)
        except Exception as ex:
            import traceback
            log.append(u"FLAG survey trees not built (%s: %s) %s" % (type(ex).__name__, ex, traceback.format_exc()[-400:]))
        try:                                              # v1.45: every tree + street furniture + people as objects
            made += build_objects(ac, miss, log, xy, z0, tin, ox, oy, survey)
        except Exception as ex:
            import traceback
            log.append(u"FLAG objects not built (%s: %s) %s" % (type(ex).__name__, ex, traceback.format_exc()[-400:]))
        try:                                              # v1.88: roads, parks, his areas on the lowered ground
            made += build_covers(ac, miss, log, xy, z0, tin, ox, oy)
        except Exception as ex:
            import traceback
            log.append(u"FLAG ground covers not built (%s: %s) %s" % (type(ex).__name__, ex, traceback.format_exc()[-400:]))
        try:                                              # v1.30: roads, parks, kerbs, walls
            made += build_town(ac, miss, log, xy, z0, tin, ox, oy, rects, inside)
        except Exception as ex:
            import traceback
            log.append(u"FLAG town ground not built (%s: %s) %s" % (type(ex).__name__, ex, traceback.format_exc()[-400:]))
        log.append(u"reference lines (v2.13): every wall on its outside face (core outside on composite walls); %d wall(s) "
                   u"so far moved from Center with the body kept in place (%d drawn the other way round, %d by the lower "
                   u"ground side); v2.13aa: %d house wall(s) kept on their centre line so the corners meet"
                   % tuple(REF_N))
        try:                                              # v1.14: the node buildings
            made += build_nodes(ac, miss, log, xy, z0, NB)
        except Exception as ex:
            import traceback
            log.append(u"FLAG node buildings not built (%s: %s) %s" % (type(ex).__name__, ex,
                                                                       traceback.format_exc()[-400:]))
        try:                                              # v2.16: the buildings he drew (desings layer)
            made += build_design_nodes(ac, miss, log, xy, z0, NB)
        except Exception as ex:
            import traceback
            log.append(u"FLAG his buildings not built (%s: %s) %s" % (type(ex).__name__, ex,
                                                                      traceback.format_exc()[-400:]))

        # ---- registration blocks: s = 0 (0.4 m) and s = L (0.8 m), REG_Z ... REG_Z + 0.5
        regs = []
        for name, A, B, Ln, u, n in rects:
            for s, w in ((0.0, 0.4), (Ln, 0.8)):
                c = (A[0] + u[0] * s, A[1] + u[1] * s)
                sq = [(c[0] + (u[0] * a_ + n[0] * b_) * w / 2, c[1] + (u[1] * a_ + n[1] * b_) * w / 2)
                      for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                regs.append(dict(level=round(REG_Z + 0.5 - z0, 3), thickness=0.5, polygonCoordinates=[xy(q) for q in sq],
                                 **L("BG reg")))
        # v1.14: the building views' own blocks, told apart by shape: 1.0 m tall (the river cuts' are 0.5 m), whole
        # inside the line: 0.4 m wide centred at s = 0.5 m, 0.8 m wide centred at s = L - 0.5 m, bottoms at REG_Z + 3
        for name, A, B, dp in BSECS:
            Ln, u, n = frame(A, B)
            for s, w in ((NB_REG_IN, 0.4), (Ln - NB_REG_IN, 0.8)):
                c = (A[0] + u[0] * s, A[1] + u[1] * s)
                sq = [(c[0] + (u[0] * a_ + n[0] * b_) * w / 2, c[1] + (u[1] * a_ + n[1] * b_) * w / 2)
                      for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                regs.append(dict(level=round(REG_Z + NB_REG_DZ + NB_REG_H - z0, 3), thickness=NB_REG_H,
                                 polygonCoordinates=[xy(q) for q in sq], **L("BG reg")))
        # v1.17: the plan views' squares on each building story: 1.0 m at (-L/2 - 6, -D/2 - 6), 0.5 m at (L/2 + 6,
        # D/2 + 6) in the building's own frame (u along, w across), sides along u and w
        NBD = dict((b["node"], b) for b in NB)
        for vn, stn, lv, nd, j in PV:
            b = NBD.get(nd)
            if not b:
                continue
            c, u, w, L_, D_ = b["c"], b["u"], b["w"], b["L"], b["D"]
            for sg, a_ in ((-1, NB_PREG_A[0]), (1, NB_PREG_A[1])):
                tq_, s0 = sg * (L_ / 2 + NB_PREG_M), sg * (D_ / 2 + NB_PREG_M)
                sq = [(c[0] + u[0] * (tq_ + da * a_ / 2) + w[0] * (s0 + db * a_ / 2),
                       c[1] + u[1] * (tq_ + da * a_ / 2) + w[1] * (s0 + db * a_ / 2))
                      for da, db in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                regs.append(dict(level=round(lv + 0.3, 3), thickness=0.3, polygonCoordinates=[xy(q) for q in sq],
                                 **L("BG reg")))
        if "CreateSlabs" not in miss:
            made += [g for g in ac.create("CreateSlabs", "slabsData", regs, u"registration blocks") if g]

    if not reuse and SEO_OPS and "CreateWalls" not in miss:
        # v1.27 (Aras 15 Nov 20:08 "use retaining walls where neccesery"): along every edge of a plinth, terrace or
        # masterplan slab where the surveyed ground just outside differs from the slab top by more than RET_MIN_M,
        # a stone retaining wall (RET_T_M thick, footing RET_FOOT_M below the lower side), in 4 m pieces that follow
        # the ground; edges that meet another slab are left open
        OPS = [(g_, [(q[0] + ox, q[1] + oy) for q in P_], lv_) for g_, P_, lv_ in SEO_OPS]   # survey coordinates
        boxes = [(min(q[0] for q in P), min(q[1] for q in P), max(q[0] for q in P), max(q[1] for q in P))
                 for _g, P, _lv in OPS]
        rw, rw_d = [], []
        for i_, (og, P, lv) in enumerate(OPS):
            if lv is None or len(P) < 3 or not any(inside(q, r) for q in P for r in rects):
                continue
            sg_ = 1.0 if area(P) > 0 else -1.0             # v1.76: outward normals by the outline's turn
            NO_ = []
            for a, b in zip(P, P[1:] + P[:1]):
                l_ = math.hypot(b[0] - a[0], b[1] - a[1]) or 1e-9
                NO_.append((sg_ * (b[1] - a[1]) / l_, -sg_ * (b[0] - a[0]) / l_))

            def mit_(k, sh):                              # v1.76: corner k pushed out along the mitre
                n1, n2 = NO_[k - 1], NO_[k]
                d_ = 1.0 + n1[0] * n2[0] + n1[1] * n2[1]
                if d_ < 0.2:
                    return (P[k][0] + n2[0] * sh, P[k][1] + n2[1] * sh)
                return (P[k][0] + (n1[0] + n2[0]) / d_ * sh, P[k][1] + (n1[1] + n2[1]) / d_ * sh)
            for ke_, (a, b) in enumerate(zip(P, P[1:] + P[:1])):
                L_ = math.hypot(b[0] - a[0], b[1] - a[1])
                if L_ < 0.5:
                    continue
                nx, ny = NO_[ke_]
                ch_ = []
                for k_ in range(max(1, int(math.ceil(L_ / RET_SEG_M)))):
                    f0, f1 = k_ / math.ceil(L_ / RET_SEG_M), (k_ + 1) / math.ceil(L_ / RET_SEG_M)
                    p0 = (a[0] + (b[0] - a[0]) * f0, a[1] + (b[1] - a[1]) * f0)
                    p1 = (a[0] + (b[0] - a[0]) * f1, a[1] + (b[1] - a[1]) * f1)
                    o = ((p0[0] + p1[0]) / 2.0 + nx * 0.6, (p0[1] + p1[1]) / 2.0 + ny * 0.6)
                    if _in_bld(((p0[0] + p1[0]) / 2.0 + nx * RET_T_M / 2, (p0[1] + p1[1]) / 2.0 + ny * RET_T_M / 2)):
                        ch_.append(None)                   # v1.76: not through a house
                        continue
                    if any(j_ != i_ and bx[0] <= o[0] <= bx[2] and bx[1] <= o[1] <= bx[3] and _inpoly(o, OPS[j_][1])
                           for j_, bx in enumerate(boxes)):
                        ch_.append(None)
                        continue                           # another slab there, no wall
                    gz_ = tin.z(o[0] - ox, o[1] - oy)
                    if gz_ is None:
                        ch_.append(None)
                        continue
                    gz_ -= z0
                    if abs(gz_ - lv) <= RET_MIN_M:
                        ch_.append(None)
                        continue
                    ch_.append((p0, p1, min(gz_, lv) - RET_FOOT_M, max(gz_, lv)))
                for p0, p1, lo_, hi_ in _merge_runs(ch_):  # v1.71: one wall per run
                    sh = RET_T_M / 2.0
                    at_a_ = math.hypot(p0[0] - a[0], p0[1] - a[1]) < 1e-6
                    at_b_ = math.hypot(p1[0] - b[0], p1[1] - b[1]) < 1e-6
                    b0_ = mit_(ke_, sh) if at_a_ else (p0[0] + nx * sh, p0[1] + ny * sh)   # v1.76: corners meet
                    b1_ = mit_((ke_ + 1) % len(P), sh) if at_b_ else (p1[0] + nx * sh, p1[1] + ny * sh)
                    rw.append(dict(begCoordinate=xy(b0_),
                                   endCoordinate=xy(b1_), zCoordinate=round(lo_, 3),
                                   height=round(hi_ - lo_, 3), thickness=RET_T_M, referenceLineLocation="Center"))
                    rw_d.append(dict(polygonCoordinates=[xy(p0), xy(p1), xy((p1[0] + nx * RET_T_M, p1[1] + ny * RET_T_M)),
                                                         xy((p0[0] + nx * RET_T_M, p0[1] + ny * RET_T_M))], level=None))
        if rw:
            gw = ac.create("CreateWalls", "wallsData", rw, u"retaining walls (stone, %.2f m)" % RET_T_M)
            made += [g for g in gw if g]
            _reg_ops(gw, rw_d)                             # they cut the terrain too
            log.append(u"retaining walls: %d pieces where the ground outside a slab is more than %.2f m above or below "
                       u"its top (threshold ASSUMED: the 600 mm drop at which Approved Document K asks for guarding)"
                       % (sum(1 for g in gw if g), RET_MIN_M))
    dead_bb = []                                          # v1.34: boxes of the deleted elements (for publishing)
    if not reuse:
        left_ = set(g for v in KEEP.values() for g in v)   # last-pass elements this pass did not ask for again
        dead = [it for it in old_items if it[1] in left_]   # v1.44: left_ = AcBuild elements only (BGA- ids)
        if left_ and "DeleteElements" not in miss:
            log.append(u"model: %d AcBuild element(s) no longer wanted deleted; %d kept, %d made" % (
                del_typed(list(left_), u"changed elements"), N_KEPT[0], len(NEW_G)))
        if SCOPE[0] == "master" and STORY_KEEP:          # v2.11: the stories once the master holds only its own few
            try:
                _apply_stories(ac, log)
            except Exception as ex:
                if _ac_gone(ex):
                    raise
                log.append(u"FLAG stories not set (%s)" % ex)
        if N_LOCKSKIP[0]:
            log.append(u"FLAG %d new element(s) not made: a hand-edited (locked) element of the same kind stands there "
                       u"(clear its Element ID to hand it back to AcBuild)" % N_LOCKSKIP[0])
        dead_bb = [it[2] for it in dead]
        if (RAIL_CTR or RAIL_PURGE) and gtype and "DeleteElements" not in miss:
            # v1.98 (23 Nov model check: 4,958 Railing-tool railings from earlier passes were still in the model next
            # to the 1,650 v1.96 railing objects): the Railing tool never took the BGA Element ID, so those railings
            # looked like Aras's own and were never removed. A Railing without a BGA ID whose plan box is centred on a
            # balcony of this pass (within RAIL_MATCH_M) and about one railing high is an old AcBuild balcony railing
            # and is deleted; any other Railing is left as it is
            try:
                old_r = [g for g, t_ in gtype.items() if t_ == "Railing" and g not in OWN_PART and g not in NEW_G]
                if RAIL_PURGE and old_r:                  # v2.11: every Railing without a BGA ID
                    n_p = del_typed(old_r, u"old Railing-tool railings")
                    for g in old_r:
                        gtype.pop(g, None)
                    log.append(u"old balcony railings (v2.11): %d of %d Railing-tool railing(s) without a BGA Element ID "
                               u"deleted (all of them; the balcony railings are the v1.96 objects)" % (n_p, len(old_r)))
                    old_r = []
                bbr_ = read_bb(ac, old_r) if old_r else {}
                no3d_ = [g for g in old_r if g not in bbr_]   # v2.03: a Railing has no 3D body of its own
                bb2_ = {}
                for i2_ in range(0, len(no3d_), 2000):
                    pt_ = no3d_[i2_:i2_ + 2000]
                    r2_ = ac.t("Get2DBoundingBoxes", {"elements": [{"elementId": {"guid": g}} for g in pt_]}, 900.0)
                    for g, e in zip(pt_, (r2_ or {}).get("boundingBoxes2D") or []):
                        b2 = (e or {}).get("boundingBox2D") if isinstance(e, dict) else None
                        if b2:
                            bb2_[g] = (b2["xMin"], b2["yMin"], 0.0, b2["xMax"], b2["yMax"], 1.0)   # height: not tested
                bbr_.update(bb2_)
                cell_ = {}
                for cx_, cy_ in RAIL_CTR:
                    cell_.setdefault((int(cx_ // 2.0), int(cy_ // 2.0)), []).append((cx_, cy_))
                hit_ = []
                for g, b_ in bbr_.items():
                    mx_, my_ = (b_[0] + b_[3]) / 2.0, (b_[1] + b_[4]) / 2.0
                    if not 0.5 <= b_[5] - b_[2] <= 2.0:
                        continue
                    i_, j_ = int(mx_ // 2.0), int(my_ // 2.0)
                    if any(math.hypot(mx_ - c_[0], my_ - c_[1]) <= RAIL_MATCH_M
                           for di in (-1, 0, 1) for dj in (-1, 0, 1) for c_ in cell_.get((i_ + di, j_ + dj), [])):
                        hit_.append(g)
                n_r = del_typed(hit_, u"old balcony railings") if hit_ else 0
                for g in hit_:
                    gtype.pop(g, None)
                log.append(u"old balcony railings (v1.98, v2.03): %d Railing-tool railing(s) from earlier passes deleted (on a "
                           u"balcony of this pass); %d other Railing element(s) left as they are; boxes: %d 3D, %d plan "
                           u"(v2.03), %d none" % (n_r, len(old_r) - len(hit_), len(bbr_) - len(bb2_), len(bb2_),
                                                   len(old_r) - len(bbr_)))
            except Exception as ex:
                if _ac_gone(ex):
                    raise
                log.append(u"FLAG old balcony railings not cleared (%s): they stay in the model" % ex)
        if gtype and ITEMS and "DeleteElements" not in miss:
            # v1.99 (Aras 23 Nov "Also these could have happened on other places please do it"): any element without
            # a BGA ID (left from an earlier pass whose label failed, a recovery copy, ...) that is an exact twin of an
            # element of this pass (same kind, every side of its 3D box within TWIN_TOL_M) is a leftover copy and
            # is deleted; elements without a twin are Aras's own and stay untouched
            try:
                st_ = [g for g, t_ in gtype.items() if t_ in CLEAR_TYPES and g not in OWN_PART and g not in NEW_G]
                tys_ = set(gtype[g] for g in st_)
                sst_ = set(st_)
                mine_ = {}
                for it in ITEMS:
                    g = it[1]
                    t_ = gtype.get(g) or TYPE_OF.get((SRC_OF.get(g) or (None,))[0])
                    if t_ in tys_ and g not in sst_:
                        mine_[g] = t_
                bst_ = read_bb(ac, st_) if st_ and mine_ else {}
                bmi_ = read_bb(ac, list(mine_)) if bst_ else {}
                ix_ = {}
                for g, b_ in bmi_.items():
                    ix_.setdefault((mine_[g], int(round((b_[0] + b_[3]) / 2.0)), int(round((b_[1] + b_[4]) / 2.0))),
                                   []).append(b_)
                tw_, by_ = [], {}
                for g, b_ in bst_.items():
                    t_ = gtype[g]
                    cx_, cy_ = int(round((b_[0] + b_[3]) / 2.0)), int(round((b_[1] + b_[4]) / 2.0))
                    if any(max(abs(u_ - v_) for u_, v_ in zip(b_, c_)) <= TWIN_TOL_M
                           for di in (-1, 0, 1) for dj in (-1, 0, 1) for c_ in ix_.get((t_, cx_ + di, cy_ + dj), [])):
                        tw_.append(g)
                        by_[t_] = by_.get(t_, 0) + 1
                n_tw = del_typed(tw_, u"leftover twins") if tw_ else 0
                for g in tw_:
                    gtype.pop(g, None)
                log.append(u"leftover copies (v1.99): %d element(s) without a BGA ID that were exact twins of this "
                           u"pass's elements deleted (%s); %d other element(s) without a BGA ID left untouched" % (
                               n_tw, u", ".join(u"%d %s" % (v, k) for k, v in sorted(by_.items())) or u"none",
                               len(st_) - len(tw_)))
            except Exception as ex:
                if _ac_gone(ex):
                    raise
                log.append(u"FLAG leftover copies not checked (%s)" % ex)
        _heal(ac, log, u"after the old elements were deleted")   # v1.78

    def in_t(p, r):                                       # v1.32: a ground tile ("tile", x0, y0, x1, y1) or a cut
        if r is None:
            return True
        if r[0] == "tile":
            return r[1] - 0.5 <= p[0] <= r[3] + 0.5 and r[2] - 0.5 <= p[1] <= r[4] + 0.5
        return inside(p, r)
    if not reuse and SEO_TERR:
        # v1.27 (Aras 15 Nov 20:07 "use solid element operations where necceseary"): every plinth, terrace and
        # masterplan slab cuts the terrain mesh it stands in (Solid Element Operation, subtraction), so the cut ground
        # in a section stops at their faces instead of running through them
        def tl_(P):                                       # v1.42: ground tiles under the box of these survey points
            xs_, ys_ = [q[0] for q in P], [q[1] for q in P]
            i0, i1 = int((min(xs_) - 0.5 - gb[0]) // T), int((max(xs_) + 0.5 - gb[0]) // T)
            j0, j1 = int((min(ys_) - 0.5 - gb[1]) // T), int((max(ys_) + 0.5 - gb[1]) // T)
            return [g_ for a_ in range(i0, i1 + 1) for b_ in range(j0, j1 + 1) for g_ in TILE_IX.get((a_, b_), [])]

        def terr_at(P):
            if WHOLE_SITE:
                return tl_(P)
            return [tg for tg, r in SEO_TERR if any(in_t(q, r) for q in P)]
        links = [dict(targetId={"guid": tg}, operatorId={"guid": og}, operation="Subtraction")
                 for og, P, _lv in SEO_OPS if P for tg in terr_at([(q[0] + ox, q[1] + oy) for q in P])]
        # v1.29: plinths and terraces cut the river bed mesh too; the ground (cut terrains + river bed) cuts the water
        links += [dict(targetId={"guid": tg}, operatorId={"guid": og}, operation="Subtraction")
                  for tg, f_ in [(tg, _pip_fast(H)) for tg, H in RIVER_MESH] for og, P, _lv in SEO_OPS
                  if P and any(f_((q[0] + ox, q[1] + oy)) for q in P)]
        # v1.30: each road / park cell keeps only what lies inside the terrain (its top = the survey ground)
        links += [dict(targetId={"guid": g_}, operatorId={"guid": tg}, operation="Intersection")
                  for g_, c_ in TOWN_OPS for tg in terr_at([c_])]
        # v1.31 (Aras 21:19 "solid element operations"): building ground slabs (upward: no ground inside a house),
        # the Kızıl Avlu walls, bridge arches and piers, bank walls, kerbs and walls cut the ground
        links += [dict(targetId={"guid": tg}, operatorId={"guid": og}, operation=op)
                  for og, op, pa in EXTRA_OPS if pa for tg in terr_at([(q["x"] + ox, q["y"] + oy) for q in pa])]
        bset_ = set(BAND_OK.values())                     # v1.61: kerbs / walls cut only the section view grounds
        links += [dict(targetId={"guid": tg}, operatorId={"guid": og}, operation="Subtraction")
                  for og, pa in KERB_OPS for tg in terr_at([(q["x"] + ox, q["y"] + oy) for q in pa]) if tg in bset_]
        RPIP = [(tg, _pip_fast(H)) for tg, H in RIVER_MESH]
        for wg, P in WATER_OPS:
            c = (sum(q[0] for q in P) / len(P) + ox, sum(q[1] for q in P) / len(P) + oy)
            links += [dict(targetId={"guid": wg}, operatorId={"guid": tg}, operation="Subtraction")
                      for tg in ([] if RIVER_MESH else terr_at([c]))]   # v1.44: in the channel only the bed body cuts the water
            links += [dict(targetId={"guid": wg}, operatorId={"guid": tg}, operation="Subtraction")
                      for tg, f_ in RPIP if f_(c)]
        links += EXTRA_LINKS                              # v1.44: road minus pavement
        links = [l_ for l_ in links if (l_.get("targetId") or {}).get("guid") and   # v2.10: an element the other file
                 (l_.get("operatorId") or {}).get("guid")]                        # builds has no guid here
        # v1.66 (Aras 18 Nov "as little as possible"): keep only the links that show
        def _seg_box(A, B, bx):                           # segment A-B meets box (x0, y0, x1, y1)
            t0, t1 = 0.0, 1.0
            for p_, q_ in ((-(B[0] - A[0]), A[0] - bx[0]), (B[0] - A[0], bx[2] - A[0]),
                           (-(B[1] - A[1]), A[1] - bx[1]), (B[1] - A[1], bx[3] - A[1])):
                if p_ == 0:
                    if q_ < 0:
                        return False
                    continue
                r_ = q_ / p_
                if p_ < 0:
                    t0 = max(t0, r_)
                else:
                    t1 = min(t1, r_)
                if t0 > t1:
                    return False
            return True

        def _near_cut(P):
            if not P:
                return True                               # footprint unknown: kept
            bx = (min(q[0] for q in P) - SEO_CORR_M, min(q[1] for q in P) - SEO_CORR_M,
                  max(q[0] for q in P) + SEO_CORR_M, max(q[1] for q in P) + SEO_CORR_M)
            return any(_seg_box(A, B, bx) for A, B in SEC_R)
        for og, P, _lv in SEO_OPS:
            OP_PTS[og] = [(q[0] + ox, q[1] + oy) for q in P]
        for og, _op, pa in EXTRA_OPS:
            OP_PTS[og] = [(q["x"] + ox, q["y"] + oy) for q in pa]
        for og, pa in KERB_OPS:
            OP_PTS[og] = [(q["x"] + ox, q["y"] + oy) for q in pa]
        riv_ = set(g_ for g_, _H in RIVER_MESH)
        wat_ = set(g_ for g_, _P in WATER_OPS)
        links_all = [l_ for l_ in links if l_["targetId"]["guid"] and l_["operatorId"]["guid"]]
        links = [l_ for l_ in links_all if l_["operatorId"]["guid"] in riv_            # channel opening, water by its bed
                 or l_["targetId"]["guid"] in wat_
                 or (l_["operatorId"]["guid"] in OP_PTS and _near_cut(OP_PTS[l_["operatorId"]["guid"]]))
                 or l_["operatorId"]["guid"] not in OP_PTS]
        log.append(u"solid element operations (v1.66): %d of %d links kept (within %.0f m of a section line, the river "
                   u"channel, the water); the other %d are hidden inside the ground in 3D and are not made"
                   % (len(links), len(links_all), SEO_CORR_M, len(links_all) - len(links)))
        n_all = len(links)                                 # v1.34: a link between two kept elements is still there
        links = [l_ for l_ in links if l_["targetId"]["guid"] and l_["operatorId"]["guid"]]   # v1.52: both in this file
        # v1.59 (Aras 18 Nov 09:58 "solid element operations is not conducted properly"): v1.58 skipped every link
        # between two kept elements, trusting it was made before; 5,934 links failed on 18 Nov and earlier runs had
        # failures too, so those were never made again. Now only the links recorded as MADE are skipped; the first
        # v1.59 run has no record and sends them all
        want_ = set(l_["targetId"]["guid"] + u"|" + l_["operatorId"]["guid"] + u"|" + l_["operation"] for l_ in links)
        LINKS_OK.clear()
        tg_all = sorted(set(l_["targetId"]["guid"] for l_ in links_all))   # v1.66: all, so dropped ones are removed
        q_ok = True
        own_g = set(it[1] for it in ITEMS)                # v1.64: AcBuild's own elements of this pass
        stale_ = []
        for i_ in range(0, len(tg_all), 500):            # v1.59: the links already in the model, asked from Archicad
            part_t = tg_all[i_:i_ + 500]
            _progress(u"solid element operations: reading existing links %d-%d of %d targets" % (
                i_ + 1, i_ + len(part_t), len(tg_all)))
            try:
                r_ = ac.t("GetSolidElementLinks", {"elements": [{"elementId": {"guid": g}} for g in part_t]}, 900.0)
                for g, e in zip(part_t, r_.get("solidLinks") or []):
                    for lk in ((e or {}).get("solidLinksWithTheGivenTarget") or []) if isinstance(e, dict) else []:
                        k_ = g + u"|" + ((lk.get("operatorId") or {}).get("guid") or u"") + u"|" + (lk.get("operation") or u"")
                        if k_ in want_:
                            LINKS_OK.add(k_)
                        elif ((lk.get("operatorId") or {}).get("guid") or u"") in own_g:   # v1.64: ours, unwanted
                            stale_.append(dict(targetId={"guid": g}, operatorId={"guid": lk["operatorId"]["guid"]}))
            except Exception as ex:
                if _ac_gone(ex):
                    raise
                q_ok = False
                log.append(u"FLAG existing solid links not read (%s): the run's own record is used" % ex)
                break
        if not q_ok:
            LINKS_OK.update(k_ for k_ in (old.get("links_ok") or []) if k_ in want_)
        elif stale_ and ac.has("RemoveSolidElementLinks"):   # v1.64
            n_rm = 0
            for i_ in range(0, len(stale_), 500):
                _progress(u"solid element operations: removing unwanted links %d-%d of %d" % (
                    i_ + 1, min(i_ + 500, len(stale_)), len(stale_)))
                try:
                    r_ = ac.t("RemoveSolidElementLinks", {"solidLinks": stale_[i_:i_ + 500]}, 900.0)
                    n_rm += sum(1 for e in (r_.get("executionResults") or []) if isinstance(e, dict) and e.get("success"))
                except Exception as ex:
                    if _ac_gone(ex):
                        raise
                    log.append(u"FLAG unwanted solid links not removed (%s)" % ex)
                    break
            log.append(u"solid element operations (v1.64): %d of %d unwanted older link(s) removed (e.g. kerbs / walls "
                       u"cutting the 3D tiles)" % (n_rm, len(stale_)))
        links = [l_ for l_ in links if l_["targetId"]["guid"] + u"|" + l_["operatorId"]["guid"] + u"|" + l_["operation"]
                 not in LINKS_OK]
        LINK_T.update(l_["targetId"]["guid"] for l_ in links)   # v1.44: their 3D box changes: stamped again
        log.append(u"solid element operations: %d of %d needed (the others are already in the model)"
                   % (len(links), n_all))
        SEO_TODO[:] = links                                # v1.51: made after the labels + a save (below)
    if os.path.isfile(SEO_PENDING):                       # v1.51: links a stopped / crashed run did not make
        try:
            with open(SEO_PENDING, encoding="utf-8") as f_:
                pend_ = json.load(f_)
            seen_ = set((l_["targetId"]["guid"], l_["operatorId"]["guid"]) for l_ in SEO_TODO)
            add_ = [l_ for l_ in pend_ if (l_["targetId"]["guid"], l_["operatorId"]["guid"]) not in seen_]
            SEO_TODO.extend(add_)
            LINK_T.update(l_["targetId"]["guid"] for l_ in add_)
            log.append(u"solid element operations: %d left over from the last run added" % len(add_))
        except Exception as ex:
            log.append(u"FLAG %s not read (%s)" % (SEO_PENDING, ex))
    if PID[0] and not reuse:                              # v1.44: the record goes into the pln
        hm_ = dict((it[1], it[0]) for it in ITEMS)
        pr_ = [(g, hm_[g]) for g in (set(NEW_G) | LINK_T) if g in hm_]
        stamp_log(log, stamp(ac, PID[0], pr_) if pr_ else 0, len(pr_),
                  u"new / cut element(s) stamped BGA-<part>-<fingerprint>@<3D box>")    # v1.54
        # v1.45 (Aras 11:58 "group all these in a way that we can be able to edit a part of this anytime"): layers
        if LAYER_ID:
            lay_all = not old.get("layers_v145")
            gl_ = [g for g in PART_G if (lay_all or g in NEW_G)]
            n_l = 0
            for i in range(0, len(gl_), LAYER_CHUNK):
                _progress(u"layers %d-%d of %d" % (i + 1, min(i + LAYER_CHUNK, len(gl_)), len(gl_)))   # v1.57
                try:
                    r_ = ac.t("SetDetailsOfElements", {"elementsWithDetails": [
                        {"elementId": {"guid": g}, "details": {"layerIndex": LAYER_ID.get(PART_G[g], LAYER_ID.get("other"))}}
                        for g in gl_[i:i + LAYER_CHUNK]]}, 900.0)
                    n_l += sum(1 for e in (r_.get("executionResults") or []) if isinstance(e, dict) and e.get("success"))
                except Exception as ex:
                    log.append(u"FLAG layers not set on %d elements (%s)" % (len(gl_[i:i + LAYER_CHUNK]), ex))
            old["layers_v145"] = True
            log.append(u"layers: %d element(s) put on the BGA layer of their part" % n_l)
        grp_ = [gs for gs in BGRP.values() if len(gs) >= 2 and all(g in NEW_G for g in gs)]
        n_g = 0
        for i in range(0, len(grp_), 200):                # v1.45: one group per (new) house
            _progress(u"house groups %d-%d of %d" % (i + 1, min(i + 200, len(grp_)), len(grp_)))   # v1.57
            try:
                r_ = ac.t("CreateGroups", {"elementGroups": [{"elements": [{"elementId": {"guid": g}} for g in gs]}
                                                             for gs in grp_[i:i + 200]]}, 900.0)
                n_g += sum(1 for e in (r_.get("groupGuids") or []) if isinstance(e, dict) and not e.get("error"))
            except Exception as ex:
                log.append(u"FLAG house groups not made (%s)" % ex)
                break
        log.append(u"groups: %d house(s) grouped (raft, floors, walls, frame, roof; ungroup to edit one part)" % n_g)
    # v1.51: save BEFORE the solid element operations (the step that crashed Archicad on 17 Nov 15:07-15:11), then make
    # them in small batches with the RAM guard; what is not made stays in SEO_PENDING for the next run
    saved_ = _save(ac, log, u"labelled model, before the solid element operations")
    if SEO_TODO and not saved_:                           # v1.92: never operate on an unsaved, possibly busy model
        try:
            with open(SEO_PENDING, "w", encoding="utf-8") as f_:
                json.dump(SEO_TODO, f_)
        except Exception:
            pass
        log.append(u"FLAG %d solid element operations not made this run: the model was not saved before them (they "
                   u"stay in %s for the next run)" % (len(SEO_TODO), SEO_PENDING))
        _progress(u"FLAG solid element operations skipped: model not saved")
        SEO_TODO[:] = []
    if SEO_TODO:
        try:
            with open(SEO_PENDING, "w", encoding="utf-8") as f_:
                json.dump(SEO_TODO, f_)
        except Exception as ex:
            log.append(u"FLAG %s not written (%s)" % (SEO_PENDING, ex))
        try:
            ac.t("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 0})    # v1.36
        except Exception:
            pass
        n_ok, i, stop_ = 0, 0, None
        while i < len(SEO_TODO):
            part_ = SEO_TODO[i:i + SEO_CHUNK]
            try:
                fr_ = _ram_guard(u"solid element operations")
            except LowMemoryStop as ex:
                stop_ = u"%s" % ex
                break
            _progress(u"solid element operations %d-%d of %d (free RAM %s GB)" % (
                i + 1, i + len(part_), len(SEO_TODO), u"?" if fr_ is None else u"%.1f" % fr_))
            try:
                rr = ac.t("CreateSolidElementLinks", {"solidLinks": part_})
                res_ = rr.get("executionResults") or []
                n_ok += sum(1 for e in res_ if isinstance(e, dict) and e.get("success"))
                for l_, e in zip(part_, res_):            # v1.59: the record of links made
                    if isinstance(e, dict) and e.get("success"):
                        LINKS_OK.add(l_["targetId"]["guid"] + u"|" + l_["operatorId"]["guid"] + u"|" + l_["operation"])
                    elif u"already linked" in json.dumps(e):   # v2.03: the link is there: made, not retried
                        LINKS_OK.add(l_["targetId"]["guid"] + u"|" + l_["operatorId"]["guid"] + u"|" + l_["operation"])
                        n_ok += 1
                        N_ALREADY[0] += 1
                    elif not SEO_ERR[0]:
                        SEO_ERR[0] = json.dumps(e)[:300]
                old["links_ok"] = sorted(LINKS_OK)
            except Exception as ex:
                if _ac_gone(ex):
                    _progress(u"FLAG Archicad stopped answering during solid element operations %d-%d" % (
                        i + 1, i + len(part_)))
                    raise ArchicadGone(u"Archicad stopped answering during the solid element operations %d-%d of %d "
                                       u"(%s). The model was saved before this step: reopen the saved pln and run "
                                       u"again, the %d operations left are in %s" % (
                                           i + 1, i + len(part_), len(SEO_TODO), ex, len(SEO_TODO) - i, SEO_PENDING))
                log.append(u"FLAG solid element operations %d-%d not made (%s)" % (i + 1, i + len(part_), ex))
            i += len(part_)
            try:
                with open(SEO_PENDING, "w", encoding="utf-8") as f_:
                    json.dump(SEO_TODO[i:], f_)
            except Exception:
                pass
        if i >= len(SEO_TODO):
            try:
                os.remove(SEO_PENDING)
            except Exception:
                pass
        if N_ALREADY[0]:
            log.append(u"solid element operations (v2.03): %d refused as already linked: they exist, counted as made" % N_ALREADY[0])
        log.append(u"solid element operations: %d of %d (terrain + river bed cut by plinths, terraces and masterplan slabs; "
                   u"water cut by the ground; road and park cells shaped by the terrain)%s" % (
            n_ok, len(SEO_TODO), u"" if not stop_ else u"; FLAG stopped: %d left for the next run (%s)" % (
                len(SEO_TODO) - i, stop_)))
        if n_ok < i:                                      # v1.59: why Archicad refused some
            log.append(u"FLAG solid element operations: %d not made, first reason: %s (they are tried again next run)" % (
                i - n_ok, SEO_ERR[0] or u"none given"))
        if PID[0] and not reuse:                          # their 3D boxes changed: labelled again
            hm_ = dict((it[1], it[0]) for it in ITEMS)
            pr_ = [(g, hm_[g]) for g in LINK_T if g in hm_]
            stamp_log(log, stamp(ac, PID[0], pr_) if pr_ else 0, len(pr_),
                      u"cut element(s) labelled again after the operations")    # v1.54
        _save(ac, log, u"after the solid element operations")
        if stop_:
            raise LowMemoryStop(stop_ + u" (the model is saved; reopen it and run again to finish the operations)")
    if not reuse:                                         # v1.78: the end check (groups, operations)
        rm_ = _heal(ac, log, u"at the end of the model") or {}
        if rm_ and PID[0]:
            hm_ = dict((it[1], it[0]) for it in ITEMS)
            pr_ = [(g, hm_[g]) for g in rm_.values() if g in hm_]
            stamp_log(log, stamp(ac, PID[0], pr_) if pr_ else 0, len(pr_), u"element(s) made again labelled")
            _save(ac, log, u"after the end check")
    log.append(u"model: %.0f s" % (time.time() - tp))
    # ---- sections (kept between runs)
    secs = old.get("sections") or {}
    fresh = set()                                         # v1.34: sections made or moved in this pass
    SRC_ONLY = SCOPE[0] in ("proposal", "context")      # v2.10: no sections, views or publishing in these files
    if SRC_ONLY:
        log.append(u"scope (v2.10): %s file: no sections, views or publishing here (they live in the master file)"
                   % SCOPE[0])
    if "CreateSections" not in miss and not SRC_ONLY:
        # v1.9: the sections in the project must be exactly the ones recorded; else all are made again (15 Nov:
        # after a recovery the project held 21 views with 9 names twice and none of the recorded GUIDs)
        try:                                              # v1.29: the list reads the current window's database
            ac.t("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 0})
        except Exception:
            pass
        try:
            r_ = ac.t("GetElementsByType", {"elementType": "CutPlane"})     # v1.11: Tapir's list (the AC 29 API
            have = [e["elementId"]["guid"] for e in (r_.get("elements") or [])  # refuses "Section" and "CutPlane")
                    if isinstance(e, dict) and e.get("elementId")]
        except Exception as ex:
            have = None
            log.append(u"FLAG sections not listed (%s): kept as recorded" % ex)
        if have is not None and not have and secs and FOUND_OWN[0] == 0:   # v1.56: the record is another project's
            log.append(u"sections: %d recorded from another project (this file had no AcBuild element when the run "
                       u"started): record dropped, sections and View Map items made fresh" % len(secs))
            secs, old["views"], old["view_folder"] = {}, {}, None
        if have is not None and not have and secs:       # v1.29 (v1.18 rerun: 0 listed, 15 recorded, all remade)
            log.append(u"FLAG sections: 0 listed while %d are recorded: taken as a listing failure, the recorded sections "
                       u"are kept (nothing remade, the publisher set stays valid)" % len(secs))
            have = None
        if have is not None and (set(have) != set(secs.values()) or len(have) != len(secs)):
            try:
                vt = ac.t("GetNavigatorItemTree", {"navigatorMapId": "PublicViewMap"})
                ids = []

                def sub(o, inside):
                    if isinstance(o, dict):
                        here = inside or o.get("name") == VIEW_FOLDER
                        for k_, v in o.items():
                            if k_ != "navigatorItemId":
                                sub(v, here)
                        if here and o.get("navigatorItemId"):
                            ids.append(o["navigatorItemId"])        # children before their folder
                    elif isinstance(o, list):
                        for v in o:
                            sub(v, inside)
                sub(vt, False)
                if ids:
                    ac.t("DeleteNavigatorItems", {"navigatorItemIds": [{"navigatorItemId": x} for x in ids]})
                log.append(u"View Map: %d item(s) in \"%s\" deleted" % (len(ids), VIEW_FOLDER))
            except Exception as ex:
                log.append(u"FLAG View Map folder \"%s\" not cleared (%s): delete it by hand" % (VIEW_FOLDER, ex))
            if have:
                try:
                    ac.t("DeleteElements", {"elements": [{"elementId": {"guid": g}} for g in have]})
                except Exception as ex:
                    log.append(u"FLAG old sections not deleted (%s)" % ex)
            log.append(u"FLAG sections: %d in the project, %d recorded, so all were made again. In Archicad (Window > "
                       u"Palettes > Organizer), in the publisher set %s delete its items, drag the View Map folder "
                       u"\"%s\" in (format PDF), Ctrl+S, then press AcBuild again" % (
                           len(have), len(secs), PUB_SET, VIEW_FOLDER))
            secs, old["views"], old["view_folder"] = {}, {}, None
            old["remade"] = True                          # not published: the set points at the old views
        try:
            ac.t("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 0})
        except Exception as ex:
            log.append(u"floor plan not activated (%s)" % ex)
        moved = []
        if secs and ac.has("GetDetailsOfElements"):        # v1.4: a section whose line moved is made again
            nms = list(secs)
            try:
                det_ = ac.t("GetDetailsOfElements", {"elements": [{"elementId": {"guid": secs[k]}} for k in nms]})
                lst = det_.get("detailsOfElements") or []
            except Exception as ex:
                lst = []
                log.append(u"FLAG section lines not read back (%s): kept as they are" % ex)

            def find(o, key):
                if isinstance(o, dict):
                    if key in o and isinstance(o[key], dict) and "x" in o[key]:
                        return o[key]
                    for v in o.values():
                        r_ = find(v, key)
                        if r_:
                            return r_
                elif isinstance(o, list):
                    for v in o:
                        r_ = find(v, key)
                        if r_:
                            return r_
                return None
            want = dict((name, (xy(A), xy(B))) for name, A, B, Ln, u, n in rects)
            want.update((name, (xy(A), xy(B))) for name, A, B, dp in BSECS)   # v1.14: the building views too
            for k, d_ in zip(nms, lst):
                a_, b_ = find(d_, "startCoordinate"), find(d_, "endCoordinate")
                if k not in want:
                    continue
                if not (a_ and b_) or max(abs(a_["x"] - want[k][0]["x"]), abs(a_["y"] - want[k][0]["y"]),
                                          abs(b_["x"] - want[k][1]["x"]), abs(b_["y"] - want[k][1]["y"])) > 0.05:
                    moved.append(k)
            if moved:
                try:
                    ac.t("DeleteElements", {"elements": [{"elementId": {"guid": secs[k]}} for k in moved]})
                except Exception as ex:
                    log.append(u"FLAG moved sections not deleted (%s)" % ex)
                for k in moved:
                    fresh.add(k)
                    secs.pop(k, None)
                    (old.get("views") or {}).pop(k, None)
                log.append(u"FLAG sections %s: their lines moved, made again on the new lines. In Archicad (Window > "
                           u"Palettes > Organizer): in the publisher set %s delete its folder and drag the View Map "
                           u"folder \"%s\" in again (format PDF), then press AcBuild again" % (
                               u", ".join(moved), PUB_SET, VIEW_FOLDER))
        new = [(name, A, B) for name, A, B, Ln, u, n in rects if name not in secs]
        fresh.update(nm[0] for nm in new)
        if new:
            gs_ = ac.create("CreateSections", "sectionsData", [
                dict(startCoordinate=xy(A), endCoordinate=xy(B), depth=BACK_M, name=name, id=name)
                for name, A, B in new], u"sections")
            secs.update(dict((nm[0], g) for nm, g in zip(new, gs_) if g))
        newb = [(name, A, B, dp) for name, A, B, dp in BSECS if name not in secs]   # v1.14: the building views
        fresh.update(nm[0] for nm in newb)
        if newb:
            gs_ = ac.create("CreateSections", "sectionsData", [
                dict(startCoordinate=xy(A), endCoordinate=xy(B), depth=dp, name=name, id=name)
                for name, A, B, dp in newb], u"node building cut / elevation views")
            secs.update(dict((nm[0], g) for nm, g in zip(newb, gs_) if g))
        det = dict(horizontalRange="Limited", effectVectorShadow=SHADOWS, effectSunFrom3D=False, sunAzimuth=SUN[0],
                   sunAltitude=SUN[1], storyHandleAppearance="None",
                   # v1.24 (Aras 15 Nov 20:01, his Section Selection Settings): cut elements in their own pens;
                   # uncut = uniform pen colour fill (window background), one uncut line pen 81 (0.18 mm), no transparency;
                   # fade distant elements on, pen colour fill (window background), one line pen 102 (0.13 mm);
                   # no element contours at the section boundary
                   useElementPens=False, sectionLinePenIndex=21, sectionFillPenIndex=101, sectionFillBackgroundPenIndex=0,   # v1.44 (Aras 16 Nov 11:22 screenshot): uniform cut pens 21 / 101, background transparent
                   useUncutSurfaceFill=True, modelUncutSurfaceFillType="MaterialColorShaded",   # v1.59: PenColor drew the uncut model white without outlines   # v1.57 (Aras 18 Nov screenshot): Uniform Pen - Color Fill, Non-Shaded   # v1.41: own material colour (v1.38 PenColor = white over the hills)
                   modelUncutSurfaceFillBackgroundPenIndex=-1, useOneModelPen=True, modelPenIndex=81,   # v1.44: uniform uncut pens 81   # v1.39: own pens (pen 81 hid the wall edges)
                   transparent=False, effectVectorHatch=False,   # v1.44: no surface cover fill
                   markedDistantArea=True,   # v1.44 (Aras 11:22): fade distant elements on;                     # v1.40 useUncutSurfaceFillInDistantArea=True,
                   useUncutSurfaceFillInDistantArea=True,   # v1.57: fade distant uncut fill: uniform pen colour fill, window background
                   distantAreaUncutSurfaceFillBackgroundPenIndex=-1, useOneDistantAreaPen=True, distantAreaPenIndex=102,   # v1.57: uniform pen 102   # v1.39
                  
                   boundaryDisplayMode="NoContours")
        try:
            ac.t("SetSectionsAndElevationsDetails", {"elementsWithDetails": [
                {"elementId": {"guid": g}, "details": det} for g in secs.values()]})
            log.append(u"section settings (Aras 18 Nov screenshot, v1.59 uncut fill shaded): limited depth %.0f m, cut pens 21 / 101 / transparent, "
                       u"uncut own material colour, shaded, uncut pen 81, fade distant on: uniform pen colour fill "
                       u"(window background), pen 102, no boundary contours" % BACK_M)
        except Exception as ex:
            det2 = dict((k, v) for k, v in det.items() if v != -1)     # v1.24: the window-background pen (-1) refused
            try:
                ac.t("SetSectionsAndElevationsDetails", {"elementsWithDetails": [
                    {"elementId": {"guid": g}, "details": det2} for g in secs.values()]})
                log.append(u"FLAG section settings set without the window-background fill pen (-1 refused: %s): in "
                           u"Archicad select the 13 section markers, Section Selection Settings > Model Appearance, "
                           u"Pen - Color Fill = Window Background (-1) for Uncut and Fade Distant Elements" % ex)
            except Exception as ex2:
                log.append(u"FLAG section settings not set (%s / %s): Archicad defaults used" % (ex, ex2))

    # ---- View Map views + publish
    views = old.get("views") or {}
    published = False
    if not SRC_ONLY:
        _hotlinks(ac, log)                                # v2.10: the master places / updates both files
        views = old.get("views") or {}
        try:
            tree = ac.t("GetNavigatorItemTree", {"navigatorMapId": "ProjectMap"})
            found = {}

            def walk(o):
                if isinstance(o, dict):
                    if o.get("name") in secs and "Section" in u"%s" % o.get("type") and o.get("navigatorItemId"):
                        found[o["name"]] = o["navigatorItemId"]
                    if "Story" in u"%s" % o.get("type") and o.get("navigatorItemId"):     # v1.17: building floors
                        for vn, stn in PVN.items():
                            if o.get("name") == stn:
                                found[vn] = o["navigatorItemId"]
                    for v in o.values():
                        walk(v)
                elif isinstance(o, list):
                    for v in o:
                        walk(v)
            walk(tree)
            have = set()                                      # v1.17: plan views already in the View Map (by name)
            if PVN:
                def walk_v(o):
                    if isinstance(o, dict):
                        if o.get("name") in PVN:
                            have.add(o["name"])
                        for v in o.values():
                            walk_v(v)
                    elif isinstance(o, list):
                        for v in o:
                            walk_v(v)
                walk_v(ac.t("GetNavigatorItemTree", {"navigatorMapId": "PublicViewMap"}))
            todo = [nm for nm in secs if nm in found and nm not in views] + [
                nm for nm in sorted(PVN) if nm in found and nm not in have]
            if todo:
                fid = old.get("view_folder") or ac.t("CreateViewMapFolder", {"folderName": VIEW_FOLDER})["navigatorItemId"]
                old["view_folder"] = fid
                r = ac.t("CreateViewsInViewMap", {"viewsData": [dict(navigatorItemId=found[nm], parentNavigatorItemId=fid,
                                                                      name=nm) for nm in todo]})
                log.append(u"View Map: %d view(s) made in \"%s\" (%s)" % (len(todo), VIEW_FOLDER, json.dumps(r)[:120]))
                try:                                      # v1.56: the cut-house override on every new section view
                    vi_ = [x_["navigatorItemId"] for x_ in (r.get("navigatorItems") or [])
                           if isinstance(x_, dict) and x_.get("navigatorItemId")]
                    if vi_:
                        ac.t("SetViewSettings", {"navigatorItemIdsWithViewSettings": [dict(
                            navigatorItemId=v_, viewSettings={"graphicOverrideCombination": SEC_COMBO}) for v_ in vi_]})
                        log.append(u"View Map: override combination \"%s\" set on %d view(s)" % (SEC_COMBO, len(vi_)))
                    lc_ = [dict(navigatorItemId=v_, viewSettings={"layerCombination": u"BGA - section " + nm})
                           for nm, v_ in zip(todo, vi_) if nm in BAND_OK]   # v1.58: each section sees its own ground
                    if lc_:
                        ac.t("SetViewSettings", {"navigatorItemIdsWithViewSettings": lc_})
                        log.append(u"View Map: own ground layer combination set on %d section view(s)" % len(lc_))
                except Exception as ex:
                    log.append(u"FLAG override combination not set on the views (%s): in each section view's settings "
                               u"choose \"%s\" by hand" % (ex, SEC_COMBO))
                views.update(dict((nm, True) for nm in todo))
            try:                                              # v1.59: every run, every section view in the View Map
                vm_ = {}

                def walk_s(o):
                    if isinstance(o, dict):
                        nm_ = o.get("name")
                        if nm_ in secs and o.get("navigatorItemId"):
                            vm_.setdefault(nm_, []).append(o["navigatorItemId"])
                        for v in o.values():
                            walk_s(v)
                    elif isinstance(o, list):
                        for v in o:
                            walk_s(v)
                walk_s(ac.t("GetNavigatorItemTree", {"navigatorMapId": "PublicViewMap"}))
                st_ = [dict(navigatorItemId=v_, viewSettings=dict({"graphicOverrideCombination": SEC_COMBO}, **(
                    {"layerCombination": u"BGA - section " + nm} if nm in BAND_OK else {"layerCombination": SEC_ALL})))
                       for nm, vs_ in vm_.items() for v_ in vs_]
                if st_:
                    r_ = ac.t("SetViewSettings", {"navigatorItemIdsWithViewSettings": st_})
                    ok_ = sum(1 for e in (r_.get("executionResults") or []) if isinstance(e, dict) and e.get("success"))
                    log.append(u"View Map (v1.59): %d of %d section view(s) set to their own ground layer combination and "
                               u"\"%s\"" % (ok_, len(st_), SEC_COMBO))
                    if ok_ < len(st_):
                        log.append(u"FLAG view settings: %s" % json.dumps((r_.get("executionResults") or [r_])[:1])[:300])
            except Exception as ex:
                log.append(u"FLAG section view settings not set (%s): open each section view's View Settings and pick the "
                           u"layer combination \"BGA - section <name>\" by hand" % ex)
            try:
                # v2.16ah (Desktop 27 Nov 2026: "Site" and "N6-P0" drew only the section markers; the template's
                # combination "01 Site" hides all 38 BGA layers, and the node views were made with whatever layer
                # state was on screen): every run, the plan views show the model through "BGA - all"
                pv_ = {}

                def walk_p(o):
                    if isinstance(o, dict):
                        nm_ = o.get("name")
                        if (nm_ in PVN or nm_ == PLAN_SITE) and o.get("navigatorItemId") and \
                                "Folder" not in u"%s" % o.get("type"):
                            pv_.setdefault(nm_, []).append(o["navigatorItemId"])
                        for v in o.values():
                            walk_p(v)
                    elif isinstance(o, list):
                        for v in o:
                            walk_p(v)
                walk_p(ac.t("GetNavigatorItemTree", {"navigatorMapId": "PublicViewMap"}))
                NBv_ = dict((b["node"], b) for b in NB)
                box_ = {}                                 # each node plan framed on its building + 10 m (a new view
                for vn, stn, lv, nd, j in PV:             # takes the frame the window happens to show: "N6-P0" was
                    b = NBv_.get(nd)                      # saved 150 m beside its building)
                    if b:
                        r_ = max(b["L"], b["D"]) / 2.0 + 10.0
                        c_ = xy((b["c"][0], b["c"][1]))
                        box_[vn] = dict(xMin=round(c_["x"] - r_, 2), yMin=round(c_["y"] - r_, 2),
                                        xMax=round(c_["x"] + r_, 2), yMax=round(c_["y"] + r_, 2))
                st_ = [dict(navigatorItemId=v_, viewSettings=dict(
                    {"layerCombination": u"BGA - all"},
                    **({"saveZoom": True, "ignoreSavedZoom": False, "zoom": box_[nm]} if nm in box_ else {})))
                       for nm, vs_ in sorted(pv_.items()) for v_ in vs_]
                ok_ = 0
                if st_:
                    r_ = ac.t("SetViewSettings", {"navigatorItemIdsWithViewSettings": st_})
                    ok_ = sum(1 for e in (r_.get("executionResults") or []) if isinstance(e, dict) and e.get("success"))
                no_ = [nm for nm in sorted(PVN) + [PLAN_SITE] if nm not in pv_]
                log.append(u"%sView Map (v2.16ah): %d of %d plan view(s) (\"%s\" and the node plans) set to the layer "
                           u"combination \"BGA - all\", each node plan framed on its building + 10 m%s" % (
                               u"FLAG " if no_ or ok_ < len(st_) else u"", ok_, len(st_), PLAN_SITE,
                               (u"; not in the View Map: %s" % u", ".join(no_)) if no_ else u""))
            except Exception as ex:
                log.append(u"FLAG plan view settings not set (%s): in the View Settings of \"%s\" and of each node "
                           u"plan pick the layer combination \"BGA - all\" by hand" % (ex, PLAN_SITE))
        except Exception as ex:
            log.append(u"FLAG View Map views not made (%s)" % ex)
        published = False
        try:
            sets = [p.get("name") for p in ac.t("GetPublisherSets").get("publisherSets", [])]
            dw = [os.path.basename(x)[:-4] + ".dwg" for e_ in ("pdf",)      # v1.35: only PDFs count (v1.20: DWG too)
                  for x in glob.glob(os.path.join(DWG_DIR, "**", "*." + e_), recursive=True)]
            # v1.34: which sections to publish: a section whose line is new or moved, that has no DWG, or whose view
            # (its line + SIDE_M in front, its depth behind) holds an element made or deleted in this pass; all of them
            # when the last publish did not finish, the view settings changed or unrecorded elements were deleted
            alln = list(secs) + list(PVN)
            has_dwg = lambda nm: any(x.startswith(nm + " ") or x == nm + ".dwg" for x in dw)
            if not old.get("published") or old.get("sec_sig") != SEC_SIG or n_stray or not old_items:
                pub = set(alln)
            else:
                chg = [bb for bb in dead_bb + [it[2] for it in ITEMS if it[1] in NEW_G] if bb]
                reg_ = {}
                for nm, A, B, Ln, u, n in rects:
                    reg_[nm] = (A, B, max(SIDE_M, BACK_M))
                for nm, A, B, dp in BSECS:
                    reg_[nm] = (A, B, dp)
                NBD_ = dict((b["node"], b) for b in NB)
                for vn, stn, lv, nd, j in PV:
                    b = NBD_.get(nd)
                    if b:
                        r_ = max(b["L"], b["D"]) / 2.0 + 10.0
                        reg_[vn] = (b["c"], b["c"], r_)
                pub = set(nm for nm in alln if nm in fresh or not has_dwg(nm) or nm not in reg_)
                for nm, (A, B, r_) in reg_.items():
                    if nm in pub or nm not in alln:
                        continue
                    a_, b_ = xy(A), xy(B)
                    x0_, x1_ = min(a_["x"], b_["x"]) - r_, max(a_["x"], b_["x"]) + r_
                    y0_, y1_ = min(a_["y"], b_["y"]) - r_, max(a_["y"], b_["y"]) + r_
                    if any(bb[0] <= x1_ and bb[2] >= x0_ and bb[1] <= y1_ and bb[3] >= y0_ for bb in chg):
                        pub.add(nm)
            if NO_SAVE_PUBLISH:                               # v1.42
                log.append(u"not published (whole-site build; the project is saved at the end of the run)")
            elif not old.get("remade") and old.get("published") and not pub:
                published = True
                log.append(u"not published: no section sees a change, the DWGs of the last pass kept")
            elif old.pop("remade", False):
                log.append(u"not published: the sections were made again (see the FLAG above)")
            elif PUB_SET in sets:
                os.makedirs(DWG_DIR, exist_ok=True)
                if ac.has("SaveProject"):                   # v1.8: the build survives a hang or a restart
                    try:
                        ac.t("SaveProject", {})
                        log.append(u"Archicad project saved before publishing")
                    except Exception as ex:
                        log.append(u"FLAG Archicad project not saved (%s): press Ctrl+S in Archicad" % ex)
                # v1.8: publish only the publisher-set items of our sections (15 Nov: the set held the whole
                # project as PDF and DWG and Archicad hung for an hour)
                pt = ac.t("GetNavigatorItemTree", {"navigatorMapId": "PublisherSets", "publisherSetName": PUB_SET})
                leaves = []

                def walk_p(o):
                    if isinstance(o, dict):
                        kids = [v for k_, v in o.items() if isinstance(v, (list, dict)) and k_ != "navigatorItemId"]
                        if "navigatorItemId" in o and "name" in o:
                            sub = []
                            for v in kids:
                                sub += walk_p(v)
                            if not sub:
                                leaves.append(o)
                            return [o] + sub
                        out_ = []
                        for v in kids:
                            out_ += walk_p(v)
                        return out_
                    if isinstance(o, list):
                        out_ = []
                        for v in o:
                            out_ += walk_p(v)
                        return out_
                    return []
                walk_p(pt)

                def is_ours(it):
                    tx = u" %s %s " % (it.get("uiId") or u"", it.get("name") or u"")
                    return any(re.search(u"(?<![A-Za-z0-9])%s(?![A-Za-z0-9])" % re.escape(nm), tx) for nm in pub)
                ours = [it for it in leaves if is_ours(it)]
                log.append(u"publishing %d of %d section(s): %s" % (len(pub), len(alln), u", ".join(sorted(pub))))
                miss_b = [nm for nm in [b_[0] for b_ in BSECS if b_[0] in secs] + sorted(PVN) if not any(
                    re.search(u"(?<![A-Za-z0-9])%s(?![A-Za-z0-9])" % re.escape(nm),
                              u" %s %s " % (it.get("uiId") or u"", it.get("name") or u"")) for it in leaves)]
                if miss_b:                                    # v1.14: one-time Organizer step for the building views
                    log.append(u"FLAG ONE-TIME STEP in Archicad (the node building views): Window > Palettes > Organizer; "
                               u"left = View Map, right = Publisher Sets > %s; drag the View Map folder \"%s\" onto the "
                               u"set again (it now also holds %s); keep format PDF; Ctrl+S; then press AcBuild again" % (
                                   PUB_SET, VIEW_FOLDER, u", ".join(miss_b)))
                log.append(u"publisher set \"%s\": %d item(s), %d of them our sections" % (PUB_SET, len(leaves), len(ours)))
                done = False
                if ours and len(ours) < len(leaves):
                    try:
                        ac.t("PublishPublisherSet", {"publisherSetName": PUB_SET, "outputPath": DWG_DIR,
                                                     "selectedNavigatorItemIds": [{"navigatorItemId": it["navigatorItemId"]}
                                                                                  for it in ours]}, 1800.0)
                        done = True
                        log.append(u"published the %d section item(s) of \"%s\" only" % (len(ours), PUB_SET))
                    except Exception as ex:
                        log.append(u"FLAG the section items alone not published (%s): %d other item(s) in \"%s\" not "
                                   u"published either. In Archicad (Window > Palettes > Organizer), open %s, delete "
                                   u"everything except the \"%s\" views, format PDF, Ctrl+S, then press AcBuild again" % (
                                       ex, len(leaves) - len(ours), PUB_SET, PUB_SET, VIEW_FOLDER))
                elif ours:
                    ac.t("PublishPublisherSet", {"publisherSetName": PUB_SET, "outputPath": DWG_DIR}, 1800.0)
                    done = True
                else:
                    log.append(u"FLAG no section item found in \"%s\" (%d item(s)): refresh it with the View Map folder "
                               u"\"%s\"" % (PUB_SET, len(leaves), VIEW_FOLDER))
                published = done
                if done:
                    log.append(u"published \"%s\" -> %s (%d file(s))" % (PUB_SET, DWG_DIR, len(os.listdir(DWG_DIR))))
            else:
                log.append(u"FLAG ONE-TIME SETUP in Archicad: Navigator > Publisher Sets > New Publisher Set, name it %s; "
                           u"drag the View Map folder \"%s\" into it; Publish Properties: Save files, format PDF; then "
                           u"press AcBuild again (it publishes to %s)" % (PUB_SET, VIEW_FOLDER, DWG_DIR))
        except Exception as ex:
            log.append(u"FLAG not published (%s)" % ex)

    if SCOPE[0] in ("proposal", "context", "master"):
        log.append(u"scope (v2.10): left to the other file(s): %s" % (
            u", ".join(u"%s %d" % kv for kv in sorted(SCOPE_DROP.items(), key=lambda kv: -kv[1])[:30]) or u"none"))
    log.append(u"site_alan rule (v1.84, %.0f %% inside or not made; the rest cut at the edge): left out %s" % (
        SITE_SHARE_MIN * 100, u", ".join(u"%s %d" % kv for kv in sorted(SITE_DROP.items())) or u"none"))
    top_ = sorted(STEP_T.items(), key=lambda kv: -kv[1])[:25]   # v1.82: where the minutes go (log only)
    log.append(u"time by step (v1.82, top %d of %d): %s" % (len(top_), len(STEP_T), u"; ".join(
        u"%s %.0f s" % kv for kv in top_)))
    run_ = time.time() - RUN_T0[0]                       # v2.16 (Aras 26 Nov 21:02 UTC "script waits a lot between sending
    log.append(u"time split (v2.16): %.0f s so far = %.0f s inside %d Archicad calls + %.0f s of the script's own work "   # commands")
               u"between them; the longest stretches of own work (s, clock, the call that came next, the step named last): %s"
               % (run_, NET_T[0], NET_T[1], run_ - NET_T[0], u"; ".join(
                   u"%.0f s at %s before %s (%s)" % g_ for g_ in sorted(GAPS, key=lambda g_: -g_[0])[:15]) or u"none over 1 s"))
    log.append(u"time split by command: %s" % u"; ".join(      # which calls the time inside Archicad went to
        u"%s %d call(s) %.0f s" % (k_, v_[0], v_[1]) for k_, v_ in sorted(NET_C.items(), key=lambda kv: -kv[1][1])[:14]))
    if CHK_SUM:
        log.append(u"%sbuilt = designed, all families (v2.16): %d element(s) of %d families read back; off by more than "
                   u"the tolerance: %s" % (u"FLAG " if any(o_ for _w, _n, o_ in CHK_SUM) else u"", sum(n_ for _w, n_, _o in CHK_SUM),
                                           len(CHK_SUM), u"; ".join(u"%s %d of %d" % (w_, o_, n_) for w_, n_, o_ in CHK_SUM if o_)
                                           or u"none"))
    _qa_report(ac, log)                                  # v2.02: read-only QA report
    _save(ac, log, u"end of the run")                    # v1.53: auto save at the end (Aras 17 Nov 12:33 UTC)
    with open(pj, "w", encoding="utf-8") as f:
        json.dump(dict(version=VERSION, run=time.strftime("%Y-%m-%d %H:%M:%S"), tapir=ver, origin=[ox, oy],
                       story0=z0, reg=dict(z=REG_Z, start_w=0.4, end_w=0.8, layer="BG reg"), back_m=BACK_M,
                       cuts=[dict(name=nm, A=list(A), B=list(B), L=round(Ln, 3), back=backs.get(nm), bands=bands.get(nm))
                             for nm, A, B, Ln, u, n in rects],
                       building_views=[dict(name=nm, A=list(A), B=list(B), L=round(math.hypot(B[0] - A[0], B[1] - A[1]), 3),
                                            depth=dp, ground=next((b["ground"] for b in NB if nm.startswith(b["node"] + u"-")), None),
                                            gap=NB_GAP_M, reg=dict(z=REG_Z + NB_REG_DZ, h=NB_REG_H, s_in=NB_REG_IN, w=[0.4, 0.8]))
                                       for nm, A, B, dp in BSECS] + [
                           dict(name=vn, kind="plan", node=nd, floor=j, story=stn, level=lv,     # v1.17: floor plans
                                **dict((k_, (dict((b_["node"], b_) for b_ in NB).get(nd) or {}).get(k_))
                                       for k_ in ("c", "u", "w", "L", "D")),
                                reg=dict(off=NB_PREG_M, a=list(NB_PREG_A)))
                           for vn, stn, lv, nd, j in PV],
                       plan_views=PV,
                       sections=secs, views=views, view_folder=old.get("view_folder"), published=published,
                       layers_v145=old.get("layers_v145", False), links_ok=old.get("links_ok") or [],   # v1.59
                       dwg_dir=DWG_DIR, layers=list(LAYERS), canopies=CANOPY_REC, elements=made, build_sig=sig,
                       items=old_items if reuse else ITEMS, sec_sig=SEC_SIG,
                       counts=now if reuse else counts()), f,
                  ensure_ascii=False, indent=1)
    log.append(u"%s  %s" % (pj, time.strftime("%H:%M:%S")))
    flags = [l for l in log if l.startswith(u"FLAG") or u"FLAG" in l]
    return u"%s\n%s %s, %d elements, %d section(s), %d FLAG line(s), %.1f s" % (
        u"\n".join(log), GH_LABEL, VERSION, len(made), len(secs), len(flags), time.time() - t0)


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


_PH1 = None   # v1.22: a threading.Event set when main() no longer needs Rhino (background run only)


def _run_bg():
    """v1.22: main() in a background thread; returns once the Rhino part is done (or the run ended). The log file
    reads "RUNNING ..." until the thread writes the full log, as the one-piece run does"""
    global _PH1
    import threading
    fg = os.path.join(BERGAMA_ROOT, "cached", "_chain", "acbuild_foreground.txt")
    if os.path.isfile(fg):
        return write_log(_run())
    try:
        import scriptcontext as _scb
        st = _scb.sticky
    except Exception:
        st = {}
    th = st.get("bergama_acbuild_thread")
    if th is not None and th.is_alive():
        return u"ERROR: AcBuild is still running in the background (started %s): wait for its log" % st.get(
            "bergama_acbuild_started", u"?")
    _PH1 = threading.Event()
    t_ = time.strftime("%H:%M:%S")
    write_log(u"RUNNING %s %s in the background since %s (this file gets the full log when it ends)" % (
        GH_LABEL, VERSION, t_))

    def body():
        try:
            write_log(_run())
        finally:
            _PH1.set()
    th = threading.Thread(target=body, name="bergama_acbuild", daemon=True)
    st["bergama_acbuild_thread"], st["bergama_acbuild_started"] = th, t_
    th.start()
    _PH1.wait()
    if not th.is_alive():
        th.join()
        with open(os.path.join(LOG_DIR, LOG_NAME), encoding="utf-8") as f:
            return f.read()
    return (u"%s %s: Rhino part done at %s; the Archicad part goes on in the background (Rhino is free). Wait "
            u"until %s no longer starts with RUNNING before SectionsAC, Sections, Seasons, the node slides or "
            u"Perspectives" % (GH_LABEL, VERSION, time.strftime("%H:%M:%S"), os.path.join(LOG_DIR, LOG_NAME)))


def _run():
    try:                                         # v1.48: a fresh progress file per run
        with open(PROGRESS_FILE, "w", encoding="utf-8") as f_:
            f_.write(u"%s  AcBuild %s started, free RAM %s GB\n" % (time.strftime("%H:%M:%S"), VERSION,
                                                                   u"%.1f" % (_free_gb() or 0.0)))
    except Exception:
        pass
    try:
        return main()
    except Exception as _ex:
        import traceback as _tb
        return "ERROR: %s: %s\n%s" % (type(_ex).__name__, _ex, _tb.format_exc()[-900:])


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
        _res = _run()
        _sc.sticky[_k + "_log"] = write_log(_res)
        _sc.sticky[_k + "_status"] = ("ERROR" if _res.startswith("ERROR") else
                                      time.strftime("%H:%M") + " · %.0f s" % (time.time() - _t0))
        _sc.sticky[_k + "_done"] = done_text(True, not _res.startswith("ERROR"), time.time() - _t0)
        _sc.sticky[_k + "_ver"] = VERSION
    if _sc.sticky.get(_k + "_ver") != VERSION:
        for _s in ("_log", "_status", "_done"):
            _sc.sticky.pop(_k + _s, None)
    done = _sc.sticky.get(_k + "_done", "idle")
    log = _sc.sticky.get(_k + "_log", "Press the Button to build in Archicad")
    print(log)
    try:
        ghenv.Component.Message = GH_LABEL + " " + VERSION + " · " + _sc.sticky.get(_k + "_status", "idle")  # noqa: F821
    except Exception:
        pass
elif __name__ == "__main__":
    if _in_rhino():
        print(_run_bg())                                  # v1.22: the Archicad part in the background
    else:
        print(write_log(_run()))                          # v1.44: plain Python, only Archicad open
