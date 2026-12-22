# -*- coding: utf-8 -*-
"""Bergama Group 6: UE5 RENDER v1.19 (13 Dec 2026): perspective renders in Unreal Engine 5.8 / 5.9 from the Archicad master.

NEW IN v1.19 (13 Dec 20:49 UTC, v1.18 pictures UE5_v118_*.png: checker on every wall, giant trees in front of the
camera, a rat and a table picked as plants, Begum V2 under the canopy; Aras: "proper textures", "lighting and proper
post processing settings are important"):
- the checker was the engine's default texture inside the WorldAlignedTexture function: the texture parameters were
  never wired into it (pin names), so no scan ever showed. The scan material is now built from basic nodes only:
  world-space triplanar projection (3 samples each of colour and roughness, blended by the surface normal), TileCM =
  the scan's real size, palette tint as before; every connection is checked and a failed one is logged as FLAG;
- a scan is only used when Poly Haven has its colour map (the next best match is tried, e.g. fabric_pattern_07 had none);
- plants: Poly Haven models only from its nature / plants / trees categories, props, furniture, animals and pots left
  out; each plant scaled to a real height (grass 0.4-0.9 m, shrub 0.8-1.8 m, tree 6-11 m) from its own bounds; no tree
  within 25 m of the V1 camera or in the camera-to-facade corridor;
- V2: an inside spot needs a ceiling within 5 m and walls hit within 15 m in at least 14 of 16 directions (thin
  canopy columns let rays through, so canopy-only spots fail);
- light + post: low evening sun 3 deg above the horizon (warm raking light shows the textures; lit glazing kept),
  lighter haze, filmic contrast, gentle bloom and vignette, exposure bias -0.3.

NEW IN v1.18 (Aras 13 Dec 20:34 UTC on the first four renders: "no textures, no surroundings (trees bushes and such)";
20:35 "720p renders are fine"):
- textures: an imported scan is found through the import task's own result (v1.4-v1.17 looked it up by file name,
  missed it, and UE showed its default checker); EVERY surface gets a scan (paint / plaster, metal, fabric, tiles, wood,
  concrete, stone, paving), the palette only tints it (35-50 %) so the grain shows; unmatched surfaces get plaster;
- surroundings for the building views: 1 km ground plane with a grass scan, a paved apron round the footprint, and
  3D plants from Poly Haven (picked live from its model list: grass clumps, shrubs / ferns, trees; FBX, cached) plus
  any plant FBX put in cached/bergama_ue5/plants/: tall grass + shrubs in the V1 foreground, shrubs round the building,
  trees beside and behind it, never between the V1 camera and the building;
- V1: eye level, level camera (vertical edges straight), 3/4 view on the long facade from about half its length;
- light: same blue hour, less pink (sun 1.5 deg below the horizon, neutral white balance);
- size: 1080 x 720 px (720p, 3:2), no wider hero.

NEW IN v1.17 (13 Dec 20:25 UTC, Nil laptop UE 5.9.0: "47 actors already imported" but 0 x 0 x 0 m, meshes never saved
because the editor quit): an import is reused only when its actors have a real size and meshes, else re-imported; the
imported assets (/Game/Bergama/Site) and the level are saved right after import; the cvar
r.Lumen.Reflections.HardwareRayTracing (gone in 5.9) is no longer set. Launcher run_ue5_render.ps1 now starts UE with
-ExecCmds="py <script>" (UE 5.9 quits after -ExecutePythonScript, which killed the render queue).
Project setting needed for the path tracer on UE 5.9 (Config/DefaultEngine.ini, [/Script/WindowsTargetPlatform.WindowsTargetSettings]):
+D3D12TargetedShaderFormats=PCD3D_SM6

NEW IN v1.44 (21 Dec 2026, v1.43 Begum: north facade now sun-lit with its punched windows (good), but the picture is
saturated orange, the lit facade near burning, and the right framing tree covers the facade end): white balance 5900 K
(was 6500: a cooler balance, warm light kept), V1 EV100 10.5, framing trees 34-40 deg, 22-30 m out.

NEW IN v1.43 (21 Dec 2026, v1.42 Begum: clean frame but the facade a matte grey in shade: the 21 June evening sun
(298 deg) is behind the south facade):
- V1 goes on the facade the evening sun lights (date + time unchanged): the long facade with cos(normal, sun) >=
  SUN_FACE_MIN 0.25, else the facade facing the sun most; camera on the sun side along the facade (same 0.45 / 0.15 x
  half-length offsets, mirrored); facade + angle to the down-sun direction logged.
- room grid lights counted per floor level (log).

NEW IN v1.42 (21 Dec 2026, v1.41 Begum: lawn reaches the apron (good); a random tree stood in front of the main block at
about 21 deg off the axis, which the v1.24 test (10 / 20 deg) let through): a tree within 31 deg of the V1 axis (35 mm half
view 27 deg) must stand at least 10 m behind the facade line; framing trees (30 deg and out) excepted.

NEW IN v1.41 (21 Dec 2026, v1.40 Begum: foreground lawn green and dense; middle ground bare flat green, apron a pale
plate): foreground grass reaches 3-36 m (to the apron), N_GRASS 12000; apron scan tinted 'lines' 64665B 50 %.

NEW IN v1.40 (21 Dec 2026, v1.39 Begum: lit ground-floor rooms, V2 readable; lawn tufts still brown): grass_bermuda_01
left out (opaque blades with a brown colour map; the v1.38 variant filter fell back to all of them), GREEN_TINT
(0.6, 1.3, 0.45).

NEW IN v1.39 (21 Dec 2026, v1.38 Begum: whole building in view, framing trees at the edges (good); lawn tufts dry
brown against the green ground; glazing still dark; V2 dim):
- leaf material M_BGA_Leaf_139 gets a Tint; grass + ground cover GREEN_TINT (0.75, 1.15, 0.55), trees untouched.
- glazing opacity 0.15 (was 0.35: the dark 35 % film hid the lit rooms), M_BGA_GlassLit_139; room grid 9000 lm.
- V2 0.8 EV under auto.

NEW IN v1.38 (21 Dec 2026, v1.37 Begum: the left framing tree covered the main block; glazing still unlit (glow 40 did not
show); lawn tufts read as dry specks):
- framing trees 33-38 deg off the axis, 16-24 m out: trunk outside the frame, canopy edge in the top corner.
- room lights on a GRID_M = 7 m grid in every storey (floor below within 3 m + ceiling above within 5 m), 4000 lm 2700 K,
  up to 160: lit rooms through the glazing (V1) and a lit interior (V2).
- grass: tiny / seedling / single / dead / flattened / small mesh variants left out (GRASS_SKIP).

NEW IN v1.37 (21 Dec 2026, v1.36 Begum: trees full and green (Nanite was on for every plant mesh: switched off), but a
framing tree covered the pavilion, facade a dark grey box with unlit glazing, lawn sparse, V2 dark):
- framing trees 25-31 deg off the axis (35 mm half view 27 deg), 14-21 m out: trunk at the frame edge, canopy over the
  corner (14-21 m: the 8 m canopy clear zone still holds); other trees in the frame only BEHIND the facade (vd + 12 .. 50 m).
- glazing: GLASS_GLOW 40 (was 4: 4 cd/m2 cannot show against a 120 000 lux sun), glow off within 15 m, full from 35 m
  (M_BGA_GlassLit_137).
- grass 9000, 70 % in the V1 foreground, denser near the lens; V1 EV100 10.0; V2 1.2 EV under auto.

NEW IN v1.36 (21 Dec 2026, overnight on Aras's laptop, UE 5.8.4; v1.35 Begum pictures: trees bare branch skeletons, dark
leaf "shards" over the lawn, Archicad trees + mannequins visible, V2 interior near black):
- plant meshes: Nanite switched off (the path tracer traces a Nanite mesh's reduced fallback, which can drop leaf cards:
  read as the cause of the bare trees, unverified); each mesh's Nanite state is logged.
- grass / ground-cover models keep near their real Poly Haven size: scale capped at 1.5 x for dandelion / celandine /
  bermuda, 2.6 x for ferns, 3 x for other grass (v1.35 blew 5-15 cm dandelion leaves up 10 x = the dark shards).
- grass: N_GRASS 4000, 60 % in the V1 foreground 3-22 m; lawn scan tint 0.75 (scan grain shows).
- Archicad vegetation / figure surfaces hidden by mesh / material name (HIDE_WORDS: treemat, houseplant, builtinmat =
  Archicad GDL trees, house plants, figure eyes / buttons); the figure bodies share surfaces with the building in the
  Surface-grouped FBX, so they can only go by hiding the people layer before the FBX export (FLAG).
- light: room lights 8000 lm at up to 40 inside spots (was 3000 lm at 12), V2 exposure 1.8 EV under auto (was 2.7),
  V1 EV100 10.5 (was 11).

NEW IN v1.35 (13 Dec 22:16 UTC, Aras on hub V2 v1.33: "too many errors with drawings", "human figures are weird",
"too bright not simulating proper glare"):
- building materials two-sided (M_BGA_Tri_135, M_BGA_Paint_135): the bright triangles on the hub floor read as sunlight
  through back faces of the Archicad FBX (one-sided faces let light pass: unverified that this is all of it; the clean
  fix is the nilSon3 FBX export).
- Archicad people hidden: model meshes whose mesh / material / component name holds a PEOPLE_WORDS word; count + names
  logged (FLAG when none found).
- V2: exposure INT_EV_DROP 2.7 EV under auto (window view readable), bloom 0.3 above threshold 4 (only the sun-lit
  hotspots glow), size 1.

NEW IN v1.34 (13 Dec 22:15 UTC, Aras on Begum V1 v1.33: "we have lost the quality with the shrubs grass is too low
quality"; island trees "wtf is this replace these with proper green trees"; building "out of focus"):
- TREE_IDS = tree_small_02 + jacaranda_tree (island trees dropped; Nil laptop pick).
- grass: bermuda / dandelion / celandine back (v1.30 drop undone: the "shards" were the old masks), heliophila left out
  (dry yellow tufts); N_GRASS 2400 placed in clumps of 4 (60 cm), 50 % in the V1 foreground.
- shrubs / ferns allowed inside the V1 cone in the near foreground (under 0.55 x the camera-to-building distance: from
  5 m up they stay below the building's foot line), still 8 m clear of the camera.
- V1 depth of field off (whole frame sharp).

NEW IN v1.33 (13 Dec 22:09 UTC, v1.32: trunks brown (fixed) but outer branches pale, a pale disc at each trunk foot):
texture sets named branch / bark always get colour gain BARK_GAIN 0.35; trees are set TREE_SINK_CM = 40 cm into the
ground (the disc is read as the model's own root skirt: unverified).

NEW IN v1.32 (13 Dec 21:57 UTC, Nil laptop found the cause of the white trunks: slot 'island_tree_01' (trunk) got the
branches set, because 'island_tree_01' and 'island_tree_01_branches' tied on shared name words and the tie went to the
longer name): a slot whose name equals a texture set's name takes that set; otherwise the set with the most shared words
AND the fewest extra words wins. PNG stats only for .png files (no FLAG for JPG).

NEW IN v1.31 (13 Dec 21:52 UTC, v1.30: every PNG stat came back empty without a FLAG, so masks fell back to R and
bark stayed white): the PNG reader now handles 16-bit PNGs (high byte) and logs a FLAG with the reason (bit depth,
colour type, error) when it cannot read one; texture sets named branches / bark / trunk with no readable stats get colour
gain BARK_GAIN = 0.35 (a drawing choice).

NEW IN v1.30 (13 Dec 21:47 UTC, v1.29: leaves sparse / missing, bark near white, dark grass cards read as debris):
- PNG maps are decoded in plain Python (zlib, 8-bit only): mean + spread of R and A. The mask channel is the one that
  varies (alpha map R or A; a colour PNG's A only when it varies); stats logged per map.
- base colour gain ColGain: a colour map whose mean brightness is over 0.45 is scaled down to 0.45 (bark / branches read
  white in low sun); gain logged.
- M_BGA_Leaf_130: opacity clip 0.25 (was 0.4): fuller canopies.
- grass models with bermuda / dandelion / celandine in the id are left out (cards read as dark shards on the lawn).

NEW IN v1.29 (13 Dec 21:42 UTC, v1.28: trees placed but leaves masked out (bare white branch skeletons); ground grey):
- leaf material M_BGA_Leaf_129: the mask reads the alpha map's ALPHA channel when that PNG has one (PNG colour type 4 / 6,
  read from the file header), else its grey value (R); a colour PNG without an alpha channel is opaque (no guessing).
  Each map's PNG type and each slot -> texture set are logged.
- ground tint colour LAWN_HEX 6B8E4E (a drawing choice, outside the v4 palette: Aras 21:14 UTC "the ground should be
  green"; the palette green 7C847A reads grey-beige at dusk).

NEW IN v1.28 (13 Dec 21:36 UTC, v1.27 crashed UE on the Nil laptop: Interchange import of pine_tree_01_2k.fbx (814 MB
cache) ran out of memory): pine_tree_01 dropped from TREE_IDS; tree models download at 1k first; texture sets named
trunk / bark get an opaque material (no colour-PNG alpha).

NEW IN v1.27 (13 Dec 21:24 UTC, Nil laptop read the Poly Haven catalogue: full-size trees island_tree_01/02/03,
jacaranda_tree, pine_tree_01 exist in category "trees" but their tags (trunk / branch ...) hit the v1.19 exclusions):
the tree group is taken BY ID from TREE_IDS (those present in the catalogue), before the keyword search.

NEW IN v1.26 (13 Dec 21:23 UTC, v1.25: Begum V1 hidden by shrubs in the sight line; no real trees (tallest 3.2 m);
ground still beige):
- shrubs never inside the cone from the V1 camera to the building (30 deg either side of the axis, up to 10 m past the
  aim point); only beside the frame or behind.
- trees scaled to 8-14 m (was 6-11 m); when Poly Haven gives no tree model the largest shrub models stand in (FLAG);
  the tallest placed plant per group is logged.
- ground tint 1.0 to the palette green (was 0.6); N_GRASS 1600.

NEW IN v1.25 (13 Dec 21:18 UTC, v1.24 V1: camera 138-167 m out, building a strip on the horizon; ground brown; trees
tiny on the horizon):
- V1 back to the v1.21 aim, whose frame centre matched Aras's pins (hub: glazed ground floor under the left gable;
  Begum: main block / pavilion junction): camera D = max(20 m, 0.9 x half length) out, 0.45 x half length to the side,
  aimed 0.15 x half length the other way along the facade, now 35 mm and 5 m up (a part of the building, as Aras
  said "you dont need to cover the whole area"). The 65 %-of-width rule is gone: for a 111 m long building it put the
  camera ~170 m out.
- ground scan: Poly Haven texture with "grass" in its id or name, none with sand / rock / dirt / mud / snow / path; tint
  0.6 to palette green.
- 4 framing trees at the V1 frame edges (22-27 deg off the axis, 15-35 m out); other in-frame trees within 60 m.

NEW IN v1.24 (13 Dec 21:15 UTC, Aras on hub V1: "the ground should be green there are no trees, there should be
trees, camera is too low (this applies for most things)"; "focus should be here" = the main block middle):
- ground scan tinted 85 % to the palette green (was 35 %: the "grass" pick came out as a sandy rock scan).
- trees: 60 % placed INSIDE the V1 frame (10-26 deg off the axis beside the building, or behind it), 40 % around;
  N_TREE 40; if Poly Haven gives no tree model, the shrub models are scaled to tree height (FLAG).
- V1 camera V1_CAM_M = 5 m above the ground (was 1.6 m), aimed at the building's mid height (slight downward tilt),
  still at the facade middle.

NEW IN v1.23 (13 Dec 21:14 UTC, Aras on Begum V2: "hide these kind of imperfections somehow maybe get them out of
focus"): V2 camera focuses on its far clear point (at most V2_FOCUS_MAX_M = 8 m) at f/V2_FSTOP = 2.8, so near wall /
ceiling joints go soft; exposure is unchanged (auto, the aperture does not change it).

NEW IN v1.22 (13 Dec 21:11 UTC, Aras on hub V2 v1.21: "too much glare", "too bright", "glare should be focused not
like huge blinding in the whole window"; V1: bare dark ground, sparse planting, building small):
- V2 camera: auto exposure INT_EV_DROP = 1.5 EV darker than v1.21, bloom 0.1 with threshold 1.0 and size 1 (small,
  concentrated highlights); lens flare 0 everywhere.
- glazing glow fades with distance from the camera (off within 8 m, full from 18 m): lit windows from outside, no glowing
  window wall inside (M_BGA_GlassLit_122; that the path tracer feeds CameraPositionWS = unverified, FLAG if not).
- V2 (Aras Begum V2: artefacts at a wall foot and a ceiling joint in a tight corridor): the camera now goes to the MOST
  OPEN spot (mean clear distance over 16 rays), at least 2 m from every wall, room height >= 2.6 m; looks along its
  longest clear ray. The artefacts themselves are Archicad geometry joints (not traced: unverified).
- V1 (Aras "focus the building not the plants"): 35 mm, camera 30 deg off the facade normal, aimed at the facade middle,
  distance set so the building fills V1_FILL = 65 % of the frame width, focus on the facade (f/8); foreground grass 30 %
  (was 50 %), a thin edge from 3 m; shrubs keep the 8 m / 15 m clear zone.

NEW IN v1.21 (13 Dec 21:06 UTC, v1.20: plants white untextured leaves, a plant at Begum's V1 lens, dark facades):
- plants: every Poly Haven / local plant slot gets M_BGA_Leaf_121 (masked, two-sided): its own diff map as colour and
  its alpha map as opacity mask (or the diff PNG's own alpha); maps matched to slots by name tokens; a mesh whose slots
  find no colour map is dropped (FLAG), so no white cards.
- clear zone counts each plant's width: no plant edge within CLEAR_M = 8 m of the V1 camera or within 15 m inside
  +-25 deg of its axis.
- V1 EXT_EV100 12 -> 11 (twice as bright); GLASS_GLOW 2 -> 4 (lit windows read at dusk).

NEW IN v1.20 (13 Dec 21:02 UTC, v1.19 V1 renders near white, foreground plants ~10x too big):
- V1 camera: MANUAL exposure (ISO 100, f/8, shutter from EXT_EV100 = 12, a starting value for low evening sun; tune
  here); V2 keeps auto exposure. Fog 0.008 -> 0.003. Sun log text fixed (sun is 3 deg ABOVE the horizon).
- plants: real size read from the placed actor's bounds (not the mesh asset), scaled to the HGT range, each model's
  native height logged once; no plant within CLEAR_M = 5 m of the V1 camera or within 12 m inside +-20 deg of its axis.

NEW IN v1.16 (13 Dec 20:17 UTC, Nil laptop UE 5.9.0: add_possessable "CineCameraActor: Internal Error - ObjectInstance is
null!" because the hub cameras were unloaded when the Begum level opened): each view's Level Sequence is made right
after its camera, while that level is open; PAL_MAP also reads Archicad's Turkish surface names (ahşap, beton, boya,
cam, sıva, seramik, deri, dokuma, plastik, metal, çatı, ...) as Begum's file uses them.

NEW IN v1.15 (13 Dec 20:15 UTC, Nil laptop UE 5.9.0: GameplayStatics has no attribute 'break_hit_result'): trace()
reads the hit point from the HitResult itself (blocking_hit + impact_point / location via get_editor_property, else
to_tuple(), else FLAG once and None); after import every model mesh is made traceable (query collision on, complex
geometry used as collision), so ground / ceiling / wall traces hit the Archicad meshes.

NEW IN v1.14 (13 Dec 20:13 UTC, Nil laptop UE 5.9.0: "ExponentialHeightFogComponent: Failed to find property
'volumetric_fog'"): fog uses enable_volumetric_fog; every look-only property (sun, sky, fog, room lights, camera
filmback / lens / focus, texture flags, glass lighting mode, MRQ anti-aliasing) goes through ssp(), which tries the set
and logs a FLAG line instead of stopping (one wrong name no longer ends the run).

NEW IN v1.13 (13 Dec 20:11 UTC, Nil laptop on UE 5.9.0: TypeError get_actor_array_bounds takes at most 2 arguments):
get_actor_array_bounds(actors, False) without the world (2 places); every remaining property set on an engine object or
struct (actor tags, import options, post-process volume, filmback, focus, Movie Render Queue job / output / anti-aliasing
settings, import task) goes through set_editor_property (sp); line traces accept a (hit, result) tuple too.

NEW IN v1.12 (13 Dec 20:07 UTC, Nil laptop run 2 on UE 5.9.0: AttributeError 'MaterialExpressionVectorParameter' object
has no attribute 'parameter_name' in paint_material): every material-expression property is set through
set_editor_property (helper sp), as UE 5.9 Python no longer exposes them as attributes; the four master materials get
new names (*_112) so a half-made one from the failed run is never reused; the Poly Haven texture instances MI_<id> are
reused when they exist (a re-run made them anew).

NEW IN v1.11 (13 Dec 18:30 UTC: Aras saved the building FBX beside the pln copies): a building's FBX is also found as
Project Files/output/ue5_pln_copies/UE_<key>_*.fbx (UE_hub_nilSon.fbx, UE_begum_SON.fbx, UE_n6_v105.fbx), and in
Downloads/Bergama itself; the fbx_buildings/<key>/ folder still wins when it holds files.

NEW IN v1.10 (Aras 13 Dec 18:04-18:11 UTC "apply to boards all"): rooms in the zone/interior v4 colours that the plans
use (circulation E2E1DC, calm public DED9D2, active D0BFBF, quiet BAC5BF, controlled/lab B9C2C9, service + core
CCCAC4; palette_final_2026-12-13/v4/zone_interior_v4_roles.png); site/outdoor from his 12-colour v4 scheme (deck
C99C7F, green 7C847A, river 9AACB5 for the water tint, lines 64665B for frames/metal).

NEW IN v1.9 (13 Dec ~17:20 UTC, personal boards): Begum's community building is the third building (key "begum",
FBX of a copy of Begum_community_plan_SON.pln in cached/bergama_ue5/fbx_buildings/begum/); PALETTE = Aras's v3 nine
colours (calm F5F1EB, quiet D2C4B5, active EBD5D0, lab C8A7A1, service BFBAB2, circulation FAF9F7, deck D6A49A,
green A6A69D, water A3B1C6), every PAL_MAP row and the water tint remapped to them.

NEW IN v1.8 (Aras 13 Dec 15:48 UTC "perfect change our colour palette to this"): PALETTE = the FINAL mood-board
palette (/mnt/project-files/palette_final_2026-12-13/PALETTE_FINAL.md role table: cool greys, dusty rose, terracotta,
buff, sage, slate), replacing the 13-colour Citrine..Chambourd set in every PAL_MAP row and the water tint; palette
material instances are reused and updated on a re-run (v1.6/v1.7 made them anew, which fails once they exist).

NEW IN v1.7 (Aras 13 Dec 13:56 UTC "UE5 renders work on them too" = the personal boards): per building (n6 = lab +
public from Bergama_N6_building_v105.pln, hub = nilSon.pln) one exterior V1 + one interior V2, same look and palette.
Each building = FBX of its whole 3D window from a COPY of its pln in cached/bergama_ue5/fbx_buildings/<n6|hub>/*.fbx,
imported into its own level /Game/Bergama/B_<key>. V1 = eye level 1.6 m from the south-west corner, far enough that the
whole building fits a 24 mm lens; V2 = the inside spot (ceiling above, walls round) on the ground floor with the
longest clear view, 16 mm lens, warm 2700 K lights under the ceilings of the inside spots found. Pictures ->
output/bergama_ue5/personal_boards/<key>/V1.png, V2.png and copied to input/personal_boards/<key>/ (board input).
The site renders run only when site FBX files exist; the building renders only when their folder holds FBX files.

NEW IN v1.6 (Aras 13 Dec 13:01-13:04 UTC "we are starting that phase", "custom high res textures", "this is our colour
scheme", "for spaces aswell", "be creative"): views = the 6 urban-board aerial cameras of node views v2.7 (N1-N6, same
survey points) + one eye-level shot per node from the river side (1.6 m over the first clear ground on the camera ->
target line); the 13-colour palette (PALETTE, read off his image, approximate) tints every painted / plaster / timber /
metal / paving / furniture surface and the interior walls seen through the glass (PAL_MAP); glass = warm-lit glazing
(emissive, no stale room lights); origin from master_links.json like node views; 3840 px wide 3:2, N6 hero 6000 px;
renders -> output/bergama_ue5/UE_<node>_<aerial|eye>.png (no copy over the old Rhino interim pictures).
Older notes below = v1-v1.5.

What Aras asked (18 Nov 2026, 10:05-10:09 UTC): "getting perspective renders from UE5 and model from archicad"; four
reference images (dusk, warm lit glazing, dark still water, tall grass in front), "a lesser purple version of this",
"hyper realistic renders", "use all the good stuff like raytracing and all max it out". Render PC: the laptop
(RTX 4060 laptop GPU, 96 GB RAM).

Run in the Unreal Editor 5.8 (Aras: 5.8.4) of the Bergama UE project: Tools > Execute Python Script... > this file.
  1. imports Downloads/Bergama/cached/bergama_ue5/Bergama_site.udatasmith (Archicad 29 + Datasmith exporter) or, when
     there is none, Bergama_site.fbx (Archicad 30 3D window > Save As FBX; v1.2)
     into the level /Game/Bergama/Bergama_Persp; a re-import happens only when the .udatasmith file changed;
  2. builds the light rig: sun + sky atmosphere + real-time sky light + height fog at blue hour (sun SUN_ELEV_DEG below
     the horizon on DATE in the evening, NOAA solar position), white balance pulled warm / away from magenta (less
     purple), warm 2700 K lights inside every node building (cached/bergama_perspectives/buildings.json);
     the water surfaces (material name holds "water") get a dark, mirror-still water material;
  3. one cine camera per V view of the slides (cached/bergama_perspectives/views_*.json, read live): eye EYE_M above
     the model's ground (traced), moved forward to a clear spot like Perspectives v1.6, lens so a node building
     fills about 70 % of the frame (24-50 mm), image PX_W wide in the proportions of the view's box;
  4. renders every view with Movie Render Queue: the Path Tracer (hardware ray tracing, SPP samples, denoised) when
     the project has ray tracing on, else Lumen (FLAG) -> output/bergama_ue5/<page>_<view>.png, also copied over the
     Rhino interim pictures cached/bergama_perspectives/<page>_<view>.png when REPLACE_INTERIM (the slide scripts then
     place the renders).
Coordinates: Archicad model = survey m minus AcBuild's origin (cached/bergama_archicad_site/acbuild.json, read live),
heights absolute; UE cm. The Y sign of the Datasmith import is tested on the model bounds (logged).
Reads  cached/bergama_ue5/Bergama_site.udatasmith, cached/bergama_archicad_site/acbuild.json,
       cached/bergama_perspectives/views_*.json + buildings.json
Writes output/bergama_ue5/<page>_<view>.png, cached/bergama_ue5/import.json, logs/bergama_ue5_log.txt,
       (REPLACE_INTERIM) cached/bergama_perspectives/<page>_<view>.png
Works when: the log lists one "render" line per view, ends with "done" and 0 FLAG lines.
"""
import os, json, math, glob, time, shutil, datetime, urllib.request, random
import unreal

VERSION = "v1.45"   # v1.45 (22 Dec 2026 overnight): V1 framing rewritten (all box corners in frame), sun 8 deg / blue-hour look via BGA_LOOK, BGA_ONLY subset; v1.44 (21 Dec 2026): less orange (white 5900 K), V1 EV 10.5, framing trees further out; v1.43 (21 Dec 2026): V1 on the sun-lit facade, room lights counted per floor; v1.42 (21 Dec 2026): no tree inside the V1 frame in front of the facade; v1.41 (21 Dec 2026): lawn filled to the apron, darker apron; v1.40 (21 Dec 2026): bermuda grass out, stronger green tint; v1.39 (21 Dec 2026): green tint on grass / ground cover, clearer glazing, brighter room grid, V2 lighter; v1.38 (21 Dec 2026): room-light grid in every storey, framing trees outside the frame, full grass tufts only; v1.37 (21 Dec 2026): glazing glow 40, framing trees close at the frame edges, trees in frame only behind the facade, denser grass, brighter V1 / V2; v1.36 (21 Dec 2026): plant Nanite off, real-size ground cover, Archicad trees hidden, brighter rooms; v1.35 (13 Dec 2026): two-sided building materials (light leaks), Archicad people hidden, V2 window highlights; v1.34 (13 Dec 2026): green trees (tree_small_02 + jacaranda), richer grass + ferns, V1 sharp; v1.33 (13 Dec 2026): branch sets always gain 0.35, trees sunk 0.4 m (root skirt); v1.32 (13 Dec 2026): trunk slot gets the trunk texture (exact / fewest-extra-token match), no stats for JPG; v1.31 (13 Dec 2026): PNG reader handles 16-bit / palette PNGs and says why it fails; bark gain fallback; v1.30 (13 Dec 2026): mask channel + bark brightness read from the PNG pixels, clip 0.25, no card grasses; v1.29 (13 Dec 2026): leaf mask from the PNG's real alpha channel, green lawn ground; v1.28 (13 Dec 2026): pine_tree_01 dropped (out of memory), trees at 1k, trunks opaque; v1.27 (13 Dec 2026): real Poly Haven trees picked by id; v1.26 (13 Dec 2026): shrubs out of the V1 view cone, trees 8-14 m, full green ground tint, denser grass; v1.25 (13 Dec 2026): V1 framed on Aras's focus points again (part of the building, 35 mm, 5 m up), grass ground scan by name, framing trees; v1.24 (13 Dec 2026): green ground, trees in the V1 frame, V1 camera 5 m up tilted down; v1.23 (13 Dec 2026): V2 shallow depth of field hides near seams; v1.22 (13 Dec 2026): V2 darker + focused glare, glazing glow only from outside, V1 closer + denser grass; v1.21 (13 Dec 2026): plant leaf materials (colour + alpha mask, two-sided), clear zone by plant width, EV 11, brighter glazing; v1.20 (13 Dec 2026): manual exterior exposure, lighter fog, plant size from the placed actor, clear zone before V1; v1.19 (13 Dec 2026): triplanar scan material, plant filter + scale, V2 test, light / post;  v1.18 (13 Dec 2026): textures fixed, all surfaces scanned, ground + plants, V1 framing, 720p;  v1.17 (13 Dec 2026): import reuse checked, assets + level saved after import;  v1.16 (13 Dec 2026): sequences made while the level is open, Turkish surface names;  v1.15 (13 Dec 2026): hit point without break_hit_result, traceable meshes;  v1.14 (13 Dec 2026): soft look-only property sets (ssp);  v1.13 (13 Dec 2026): UE 5.9 bounds call + set_editor_property pass;  v1.12 (13 Dec 2026): set_editor_property for material expressions (UE 5.9);  v1.11 (13 Dec 2026): building FBX also beside the pln copies;  v1.10 (13 Dec 2026): v4 interior + outdoor palette;  v1.9 (13 Dec 2026): + begum, v3 palette;  v1.8 (13 Dec 2026): FINAL palette;  v1.7 (13 Dec 2026): personal-board V1 / V2 per building;  v1.6 (13 Dec 2026): node cameras, palette tint, lit glazing;  v1.5 (Aras 11:04 UTC: the whole-site 3D window takes too long to export): several FBX files (one per Marquee area around the views, all in Archicad project coordinates) picked together and imported into one level; v1.4 (Aras 10:36 UTC "really really high quality really really detailed really really good textures"): every Archicad surface class gets a scanned 4K PBR set (colour, normal, roughness, AO) from Poly Haven (picked live through its API by keywords, most downloaded first; cached), mapped world-aligned at the scan's real size; v1.3 (Aras 10:19 UTC "a bat file to pick the fbx file and auto start"): run_ue5_render.bat writes the picked FBX path to cached/bergama_ue5/fbx_path.txt (the FBX stays where Archicad saved it, beside its textures) and opens UE with this script; v1.2 (Aras 10:16 UTC: the Datasmith exporter page sends him to Twinmotion; its builds cover Archicad 23-29 only, none for AC30 yet): Bergama_site.fbx (Archicad 30 FBX export) imported through Interchange when no .udatasmith is there; v1.1 (Aras 18 Nov 10:15 UTC "unreal engine 5.8.4"): texts say UE 5.8; the Datasmith exporter must be the 5.8 one; v1 (Aras 18 Nov 10:05-10:09 UTC): first UE5 renders from the Archicad model, blue hour, path tracer
BERGAMA_ROOT = os.path.join(os.path.expanduser("~"), "Downloads", "Bergama")
UDS = os.path.join(BERGAMA_ROOT, "cached", "bergama_ue5", "Bergama_site.udatasmith")
FBX = os.path.join(BERGAMA_ROOT, "cached", "bergama_ue5", "Bergama_site.fbx")   # v1.2: Archicad 30 route
FBX_PICK = os.path.join(BERGAMA_ROOT, "cached", "bergama_ue5", "fbx_path.txt")   # v1.3: written by run_ue5_render.bat
FBXS = []                    # v1.5: every FBX the launcher picked (one per line; several = one per area)
if os.path.isfile(FBX_PICK):
    with open(FBX_PICK, encoding="utf-8-sig") as _f:
        FBXS = [l.strip().strip('"') for l in _f if l.strip()]
FBXS = [f for f in FBXS if "fbx_buildings" not in f.replace("\\", "/")]   # v1.7: building FBX are not site parts
STAMP = os.path.join(BERGAMA_ROOT, "cached", "bergama_ue5", "import.json")
ACB_JSON = os.path.join(BERGAMA_ROOT, "cached", "bergama_archicad_site", "acbuild.json")
LINKS_JSON = [os.path.join(BERGAMA_ROOT, "Project Files", "output", "linked_buildings", "master_links.json"),
              os.path.join(BERGAMA_ROOT, "output", "linked_buildings", "master_links.json")]   # v1.6: as node views v2.7
PERSP_DIR = os.path.join(BERGAMA_ROOT, "cached", "bergama_perspectives")
OUT_DIR = os.path.join(BERGAMA_ROOT, "output", "bergama_ue5")
LOG_FILE = os.path.join(BERGAMA_ROOT, "logs", "bergama_ue5_log.txt")
LEVEL = "/Game/Bergama/Bergama_Persp"
DS_DEST = "/Game/Bergama/Site"
SEQ_DIR = "/Game/Bergama/Seq"

# ---- view rules (same as Perspectives v1.6)
EYE_M = 1.6                  # m: eye height above the ground (standing person)
EYE_HIGH_M = 10.0            # m: eye height when no clear spot is found
CLEAR_M = 25.0               # m clear ahead of the eye
LENS_MM, LENS_MAX = 24.0, 50.0
PX_W = 1080                  # px: image width (v1.18: Aras 20:35 UTC "720p renders are fine": 1080 x 720)
ASPECT = 2.0 / 3.0           # v1.6: height / width (3:2)
HERO = {}                    # v1.18: no wider hero (720p)
EYE_LENS_MM = 24.0           # v1.6: eye-level shots
# v1.6 cameras = node views v2.7 SPEC (survey m): key, camera (x, y), target (x, y), camera height over its ground, cone
NODE_SPEC = [("N1", (29549.80, 32547.70), (29756.40, 32623.40), 55.0, 60.0),
             ("N2", (29773.30, 32358.70), (29816.60, 32304.80), 28.0, 60.0),
             ("N3", (30027.50, 32138.50), (29941.85, 32252.10), 30.0, 60.0),
             ("N4", (30167.90, 31824.90), (30229.30, 31890.70), 40.0, 60.0),
             ("N5", (30449.60, 31314.30), (30565.00, 31410.00), 40.0, 60.0),
             ("N6", (31051.85, 30747.33), (31265.43, 30877.28), 60.0, 60.0)]
SHOTS = ("aerial", "eye")
BUILDINGS = ("n6", "hub", "begum")    # v1.7: personal boards; FBX in cached/bergama_ue5/fbx_buildings/<key>/
BLD_FBX = os.path.join(BERGAMA_ROOT, "cached", "bergama_ue5", "fbx_buildings")
BLD_FBX_ALT = [os.path.join(BERGAMA_ROOT, "Project Files", "output", "ue5_pln_copies"), BERGAMA_ROOT]   # v1.11
BLD_OUT = os.path.join(BERGAMA_ROOT, "output", "bergama_ue5", "personal_boards")
BLD_BOARD = os.path.join(BERGAMA_ROOT, "input", "personal_boards")   # the boards read V1.png / V2.png here
BLD_EXT_AZ = 225.0           # deg from north: exterior camera side (south-west corner)
BLD_INT_LENS = 16.0          # mm: interior
BLD_GRID = 9                 # inside-spot search grid per axis
BLD_Y_SIGN = -1.0            # FBX (right-handed) -> UE (left-handed): y flips (assumed; only turns the sun side)    # v1.6: which shot kinds per node
REPLACE_INTERIM = False       # copy the renders over the Rhino interim pictures the slide scripts place
# ---- look (drawing choices, from Aras's reference images 18 Nov; change here)
SITE_LAT, SITE_LON, TZ_H = 39.11952, 27.18381, 3.0   # Data/selinus_board_data.py line 1440; Turkey UTC+3
DATE = (2026, 6, 21)         # summer: the terraces dry
SUN_ELEV_DEG = 3.0           # evening: sun 3 deg ABOVE the horizon (v1.20 comment fixed)
SUN_LUX = 120000.0           # physical sun (the sky brightness follows it)
WHITE_TEMP = 5900.0          # > 6500 = warmer picture (less blue / purple)
WHITE_TINT = 0.0             # pulls away from magenta
EXPOSURE_BIAS = -0.3         # darker, dusk mood
ROOM_LIGHTS = False          # v1.6: buildings.json (15 Nov) is older than the v104 / hub / Begum buildings: off
GLASS_GLOW = 40.0            # v1.6: warm emissive strength of glazing (lit rooms at blue hour), path tracer lights with it
ROOM_LM, ROOM_K = 8000.0, 2700.0   # v1.36: 8000 lm (was 3000)
ROOM_MAX = 40                # v1.36: room lights at up to this many inside spots (was 12)   # lumens and colour temperature of each room light (warm interior glow)
FOG_DENSITY = 0.003          # Aras 10:10 UTC "atmospheric looks": visible depth haze (UE default 0.02)
EXT_EV100 = 10.5             # v1.44 (was 10.0: the sun-lit facade burns); v1.37 (was 10.5); v1.36 (was 11); v1.20: V1 manual exposure (EV100; higher = darker). Drawing choice, tune here
EXT_FSTOP, EXT_ISO = 8.0, 100.0
CLEAR_M = 8.0                # v1.20: no plants this close to the V1 camera
V2_FSTOP, V2_FOCUS_MAX_M = 2.8, 8.0   # v1.23: V2 depth of field (drawing choice)
PEOPLE_WORDS = ("people", "human", "person", "figure", "insan", "kişi", "kisi", "adam", "kadın", "kadin", "child", "çocuk")
HIDE_WORDS = ("treemat", "houseplant", "builtinmat")   # v1.36: Archicad GDL trees, house plants, figure eyes / buttons
INT_EV_DROP = 0.8            # v1.39 (was 1.2); v1.37 (was 1.8); v1.36 (was 2.7); v1.35 (was 1.5); v1.22: V2 exposure this many EV darker than auto (Aras "too bright")
V1_CAM_M = 5.0               # v1.24: V1 camera height above the ground, m (Aras "camera is too low")
V1_LENS = 35.0               # v1.22: mm (was 24): building is the subject
V1_FILL, V1_ANG = 0.65, 30.0   # v1.22: building share of frame width; view angle off the facade normal, deg
SPP = 512                   # path tracer samples per pixel
WARMUP = 64                  # frames before the shot (Lumen / exposure settle)

# ---- v1.4 textures: Archicad material name (lower case, contains) -> Poly Haven search words (all must match name/tags/
# categories; the most downloaded match wins). Drawing choices; edit here. First matching row wins.
TEX_RES = "4k"               # "8k" for close-ups (more VRAM: the laptop GPU has 8 GB)
TEX_MAP = [
    (("water", "foliage", "leaves", "reed", "glass", "glazing"), None),   # left alone (water: own material)
    (("roof tile", "rooftile"), ("roof",)),
    (("brick",), ("brick",)),
    (("rubble", "stonework", "historic", "bridge", "cut stone", "granite", "terrace stone"), ("stone", "wall")),
    (("river bed", "riverbed", "gravel"), ("gravel",)),
    (("quay", "pavement", "paving", "pavers", "stair"), ("paving",)),
    (("road", "asphalt"), ("asphalt",)),
    (("park", "grass"), ("grass",)),
    (("ground", "earth", "terrain", "soil"), ("ground",)),
    (("bark",), ("bark",)),
    (("timber", "wood", "pine"), ("wood", "planks")),
    (("plaster", "stucco", "lime", "our building white", "facet white"), ("plaster",)),
    (("concrete", "screed", "aac", "bims", " rc", "frame grey", "insulation"), ("concrete",)),
]
# ---- v1.6 palette (Aras 13 Dec 13:03 UTC image; hex read by averaging a 5x5 sample in each swatch = approximate)
LAWN_HEX = "6B8E4E"          # v1.29: ground grass tint, drawing choice outside the palette (Aras "ground should be green")
PALETTE = {"calm": "DED9D2", "quiet": "BAC5BF", "active": "D0BFBF", "lab": "B9C2C9", "service": "CCCAC4",
           "circulation": "E2E1DC", "deck": "C99C7F", "green": "7C847A", "river": "9AACB5",
           "lines": "64665B", "lawn": LAWN_HEX}   # v1.10: v4 zone/interior roles + v4 outdoor roles
# Archicad material name (lower case, contains) -> (Poly Haven words or None = plain paint, palette role, tint 0..1,
# roughness for plain paint). First matching row wins; rows not here fall through to TEX_MAP. Drawing choices.
PAL_MAP = [
    (("water", "su -"), None, None, 0, 0),                                        # own material
    (("glass", "glazing", "cam -"), None, None, 0, 0),                              # own material (lit glazing)
    (("foliage", "leaves", "leafs", "leaf", "reed", "yaprak", "sazl"), None, None, 0, 0),                     # left alone
    (("accent", "door", "feature", "kapı", "kapi"), ("plaster",), "active", 0.5, 0),
    (("frame", "metal", "steel", "alumin", "railing", "mullion", "handrail", "çelik", "celik", "alüminyum", "korkuluk",
      "krom", "pirinç"), ("metal",), "lines", 0.4, 0),
    (("interior", "partition", "gypsum", "paint", "boya", "alçı", "alci"), ("plaster",), "circulation", 0.5, 0),
    (("plaster", "stucco", "lime", "our building white", "facet white", "render", "sıva", "siva"), ("plaster",), "calm", 0.5, 0),
    (("timber", "wood", "pine", "slat", "deck", "ahşap", "ahsap", "ceviz", "meşe", "mese", "kontrplak", "parke"),
     ("wood", "planks"), "deck", 0.35, 0),
    (("bench", "seat", "furniture", "play", "leather", "textile", "deri", "dokuma", "tekstil", "kumaş", "kumas"),
     ("fabric",), "deck", 0.4, 0),
    (("quay", "pavement", "paving", "pavers", "plaza", "kaplama", "döşeme", "kilit taşı"), ("paving",), "service", 0.5, 0),
    (("stair",), ("paving",), "active", 0.4, 0),
    (("bike", "cycle"), ("asphalt",), "lab", 0.5, 0),
    (("road", "asphalt"), ("asphalt",), "service", 0.4, 0),
    (("park", "grass", "lawn", "çim", "cim -"), ("grass",), "green", 0.35, 0),
    (("planted", "bed", "shrub"), ("grass",), "green", 0.55, 0),
    (("concrete", "screed", "aac", "bims", " rc", "frame grey", "insulation", "beton", "şap", "yalıtım"), ("concrete",),
     "service", 0.3, 0),
    (("roof", "çatı", "cati", "kiremit"), ("metal",), "quiet", 0.5, 0),
    (("ceramic", "porcelain", "seramik", "porselen", "fayans"), ("tiles",), "circulation", 0.35, 0),
    (("plastic", "laminate", "plastik", "laminat"), ("plaster",), "service", 0.5, 0),
    (("stone", "taş", "mermer", "marble", "granit"), ("stone", "wall"), "quiet", 0.4, 0),
]
DEFAULT_ROW = ((), ("plaster",), "calm", 0.4, 0)   # v1.18: any surface no row names
# ---- v1.18 surroundings (drawing choices)
GROUND_M = 1000.0            # m: ground plane side
APRON_M = 6.0                # m: paved strip round the footprint
TREE_IDS = ("tree_small_02", "jacaranda_tree")   # v1.27; v1.28: pine_tree_01 out (OOM)
VEG_PER_GROUP = 3            # Poly Haven plant models per group (grass, shrub, tree)
N_GRASS, N_SHRUB, N_TREE = 12000, 160, 40   # v1.41: grass 12000 (was 9000); v1.37: grass 9000 (was 4000); v1.36: grass 4000 (was 2400); v1.22: grass round the building
GREEN_TINT = (0.6, 1.3, 0.45)   # v1.40 (was 0.75, 1.15, 0.55); v1.39: grass / ground-cover colour push (drawing choice: lawn tufts read dry brown)
GRASS_SKIP = ("tiny", "seedling", "single", "dead", "flattened", "small")   # v1.38: grass mesh variants left out
SUN_FACE_MIN = 0.25           # v1.43: a long facade is used for V1 when cos(normal, sun) >= this
GRID_M, GRID_LM, GRID_MAX = 7.0, 9000.0, 160   # v1.39: 9000 lm (was 4000); v1.38: warm room lights on a 7 m grid in every storey (count capped)
LAWN_TINT = 0.75            # v1.36: lawn scan tint (was 1.0)
VEG_DIR = os.path.join(BERGAMA_ROOT, "cached", "bergama_ue5", "plants_polyhaven")
PLANTS_LOCAL = os.path.join(BERGAMA_ROOT, "cached", "bergama_ue5", "plants")   # any plant FBX Aras unzips here
PH_API = "https://api.polyhaven.com"
TEX_DIR = os.path.join(BERGAMA_ROOT, "cached", "bergama_ue5", "textures")
# ---- v1.45 overnight additions (drawing choices; change here)
V1_MARGIN = 0.80             # v1.45: the building's box fills at most this share of the half-frame (margin all round)
CORE_M = 70.0               # v1.45: parts with their centre further than this from the median centre are not framed
V1_AIM_DZ = -0.15           # v1.45: aim this share of the half height under the box centre (more ground, less sky)
FACADE_SUN_DEG = 3.0         # v1.45: the V1 facade is chosen from the sun at this elevation in every look
LOOK = (os.environ.get("BGA_LOOK") or "sun").strip().lower()   # v1.45: "sun" = low warm sun, "blue" = blue hour, lit rooms
if LOOK == "sun":
    SUN_ELEV_DEG = 8.0       # v1.45 (was 3: the light through 3 deg of air came out orange): golden but whiter light
elif LOOK == "blue":
    SUN_ELEV_DEG = -4.0      # v1.45: blue hour, sun 4 deg under the horizon: sky light only, rooms lit (Aras 18 Nov ref.)
    EXT_EV100 = 6.0          # v1.45: starting value for dusk (tune from the render)
    WHITE_TEMP = 6500.0      # neutral white balance: keep the blue of the hour
else:
    raise RuntimeError(u"BGA_LOOK must be sun or blue, not %r" % LOOK)
_only = [k.strip() for k in (os.environ.get("BGA_ONLY") or "").split(",") if k.strip()]
if _only:
    BUILDINGS = tuple(k for k in BUILDINGS if k in _only)   # v1.45: render a subset (launcher env BGA_ONLY=begum,hub)

LOG = []


def sp(o, **kw):
    """v1.12: set editor properties (UE 5.9 Python has no plain attributes for material-expression properties)"""
    for k, v in kw.items():
        o.set_editor_property(k, v)
    return o


def ssp(o, **kw):
    """v1.14: look-only properties: try each set, log a FLAG line on failure and carry on"""
    for k, v in kw.items():
        try:
            o.set_editor_property(k, v)
        except Exception as ex:
            log(u"FLAG %s.%s not set (%s)" % (type(o).__name__, k, str(ex)[:120]))
    return o


def log(s):
    LOG.append(s)
    unreal.log(u"[Bergama UE5] " + s)


def flush():
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write(u"Bergama UE5 render %s  %s\n" % (VERSION, time.strftime("%Y-%m-%d %H:%M:%S")))
        f.write(u"\n".join(LOG) + u"\n")
        f.write(u"FLAG lines: %d\n" % sum(1 for l in LOG if l.startswith("FLAG")))


def sun_dir_enu(hour):
    """NOAA 'General Solar Position Calculations' (fractional-year form): unit vector toward the sun, (east, north, up)"""
    y, m, d = DATE
    n = datetime.date(y, m, d).timetuple().tm_yday
    g = 2 * math.pi / 365.0 * (n - 1 + (hour - TZ_H - 12) / 24.0)
    eqt = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g) - 0.014615 * math.cos(2 * g)
                    - 0.040849 * math.sin(2 * g))
    dec = (0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g)
           + 0.000907 * math.sin(2 * g) - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g))
    tst = hour * 60.0 + eqt + 4.0 * SITE_LON - 60.0 * TZ_H
    ha = math.radians(tst / 4.0 - 180.0)
    la = math.radians(SITE_LAT)
    e = -math.cos(dec) * math.sin(ha)
    nn = math.sin(dec) * math.cos(la) - math.cos(dec) * math.cos(ha) * math.sin(la)
    u = math.sin(dec) * math.sin(la) + math.cos(dec) * math.cos(ha) * math.cos(la)
    return e, nn, u


def evening_sun(elev=None):
    """the evening minute the sun passes SUN_ELEV_DEG (survey y = north within 0.2 deg, pages_common line 83)"""
    elev = SUN_ELEV_DEG if elev is None else elev
    t = 12.0
    while t < 24.0:
        if math.degrees(math.asin(sun_dir_enu(t)[2])) <= elev:
            return t, sun_dir_enu(t)
        t += 1.0 / 60
    raise RuntimeError(u"the sun never reaches %.1f deg on %s" % (elev, DATE))


EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EAL = unreal.EditorAssetLibrary


def world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


def actors(tag=None):
    a = EAS.get_all_level_actors()
    return [x for x in a if tag is None or tag in [str(t) for t in x.get_editor_property("tags")]]


def tag(a, t):
    sp(a, tags=list(a.get_editor_property("tags")) + [unreal.Name(t)])


def spawn(cls, loc=(0, 0, 0), rot=None, t="BGA_rig"):
    a = EAS.spawn_actor_from_class(cls, unreal.Vector(*loc), rot or unreal.Rotator(0, 0, 0))
    tag(a, t)
    return a


def trace(a, b):
    """first hit point on the model between a and b (UE cm), None when nothing is hit"""
    h = unreal.SystemLibrary.line_trace_single(world(), unreal.Vector(*a), unreal.Vector(*b),
                                               unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
                                               unreal.DrawDebugTrace.NONE, True)
    if isinstance(h, tuple):                              # v1.13: (hit?, result) on some engine versions
        h = h[-1] if h and h[0] else None
    if not h:
        return None
    try:                                                  # v1.15: UE 5.9 has no GameplayStatics.break_hit_result
        if not h.get_editor_property("blocking_hit"):
            return None
    except Exception:
        pass
    for k in ("impact_point", "location"):
        try:
            v = h.get_editor_property(k)
            if v is not None:
                return unreal.Vector(v.x, v.y, v.z)
        except Exception:
            pass
    try:
        for v in h.to_tuple():
            if isinstance(v, unreal.Vector):
                return v
    except Exception:
        pass
    if not _TRACE_FLAG:
        _TRACE_FLAG.append(1)
        log(u"FLAG trace: hit point not readable from %s: traces count as no hit" % type(h).__name__)
    return None


_TRACE_FLAG = []


def hide_people(ds):
    """v1.35: hide Archicad people (faceted mannequins) by name: mesh, material or component holding a PEOPLE_WORDS word"""
    hid = []
    for a in ds:
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            names = [c.get_name(), a.get_actor_label()]
            try:
                names.append(c.get_editor_property("static_mesh").get_name())
            except Exception:
                pass
            names += [m.get_name() for m in c.get_materials() if m]
            hay = u" ".join(names).lower()
            if any(w in hay for w in PEOPLE_WORDS + HIDE_WORDS):   # v1.36: + Archicad trees / plants / figure parts
                c.set_visibility(False)
                ssp(c, hidden_in_game=True)
                hid.append(names[2] if len(names) > 2 else names[0])
    log(u"hidden (people / Archicad plants / figure parts): %d (%s)" % (len(hid), u", ".join(sorted(set(hid))[:12])))
    if not any(any(w in h.lower() for w in PEOPLE_WORDS) for h in hid):
        log(u"FLAG people: no mesh named like people (%s): Archicad figure bodies stay visible (Surface-grouped FBX: "
            u"hide the people layer in the UE_ pln before the FBX export)" % u"/".join(PEOPLE_WORDS[:4]))


def make_traceable(ds):
    """v1.15: query collision on every model mesh and its own triangles used as collision (traces need it)"""
    n, seen = 0, set()
    for a in ds:
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            try:
                c.set_collision_enabled(unreal.CollisionEnabled.QUERY_ONLY)
            except Exception:
                pass
            sm = c.get_editor_property("static_mesh")
            if sm and sm.get_path_name() not in seen:
                seen.add(sm.get_path_name())
                try:
                    bs = sm.get_editor_property("body_setup")
                    if bs:
                        bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
                        n += 1
                except Exception as ex:
                    if n == 0 and len(seen) == 1:
                        log(u"FLAG collision setup not set (%s)" % str(ex)[:120])
    log(u"traceable: %d meshes use their own triangles as collision" % n)


def open_level(level=LEVEL):
    if EAL.does_asset_exist(level):
        LES.load_level(level)
    else:
        LES.new_level(level)
        log(u"level %s made" % level)


def site_sources():
    """v1.7: the site model files import_model would take ([] = no site renders)"""
    srcs = [f for f in FBXS if os.path.isfile(f)]
    if not srcs:
        srcs = sorted(glob.glob(os.path.join(BERGAMA_ROOT, "cached", "bergama_ue5", "fbx", "*.fbx")))
    if not srcs:
        srcs = [UDS] if os.path.isfile(UDS) else ([FBX] if os.path.isfile(FBX) else [])
    return srcs


def import_model(given=None, stamp=STAMP):
    srcs = list(given or []) or [f for f in FBXS if os.path.isfile(f)]   # v1.7: given = one building's FBX files
    if not srcs:                                          # v1.5: else every FBX in cached/bergama_ue5/fbx/
        srcs = sorted(glob.glob(os.path.join(BERGAMA_ROOT, "cached", "bergama_ue5", "fbx", "*.fbx")))
    if not srcs:
        srcs = [UDS] if os.path.isfile(UDS) else ([FBX] if os.path.isfile(FBX) else [])
    if not srcs:
        raise RuntimeError(u"no model file: run run_ue5_render.bat and pick the Archicad FBX file(s)")
    for f in FBXS:
        if not os.path.isfile(f):
            log(u"FLAG picked FBX not found: %s" % f)
    st = {"files": [[f, os.path.getmtime(f), os.path.getsize(f)] for f in srcs]}
    old = {}
    if os.path.isfile(stamp):
        with open(stamp, encoding="utf-8") as f:
            old = json.load(f)
    have = actors("BGA_ds")
    if have and old.get("files") == st["files"]:
        ok_ = False                                       # v1.17: reuse only a real, saved import
        try:
            _, ex0 = unreal.GameplayStatics.get_actor_array_bounds(have, False)
            meshes = sum(1 for a in have for c in a.get_components_by_class(unreal.StaticMeshComponent)
                         if c.get_editor_property("static_mesh"))
            ok_ = max(ex0.x, ex0.y, ex0.z) > 1.0 and meshes > 0
        except Exception:
            pass
        if ok_:
            log(u"model: %d actors already imported, %d file(s) unchanged" % (len(have), len(srcs)))
            return have
        log(u"model: the earlier import is empty (no size or meshes): imported again")
    for a in have:
        EAS.destroy_actor(a)
    before = set(x.get_path_name() for x in actors())
    t0 = time.time()
    for src in srcs:
        if src == UDS:
            sc = unreal.DatasmithSceneElement.construct_datasmith_scene_from_file(UDS)
            if sc is None:
                raise RuntimeError(u"Datasmith could not read %s (is the Datasmith Importer plugin on?)" % UDS)
            try:
                op = sc.get_options(unreal.DatasmithImportOptions)
            except Exception:
                op = sc.get_options()
            bo = op.get_editor_property("base_options")
            sp(bo, scene_handling=unreal.DatasmithImportScene.CURRENT_LEVEL)
            sp(op, base_options=bo)
            res = sc.import_scene(DS_DEST)
            sc.destroy_scene()
            if not res.import_succeed:
                raise RuntimeError(u"Datasmith import of %s failed" % UDS)
        else:                                             # FBX through Interchange, placed in the open level
            im = unreal.InterchangeManager.get_interchange_manager_scripted()
            sd = unreal.InterchangeManager.create_source_data(src)
            pa = unreal.ImportAssetParameters()
            sp(pa, is_automated=True)
            sub = "".join(ch if ch.isalnum() else "_" for ch in os.path.splitext(os.path.basename(src))[0])
            ok = im.import_scene(DS_DEST + "/" + sub, sd, pa)
            if ok is False:
                raise RuntimeError(u"FBX import of %s failed (Interchange)" % src)
            log(u"model part: %s imported" % src)
    new = [x for x in actors() if x.get_path_name() not in before]
    for a in new:
        tag(a, "BGA_ds")
    os.makedirs(os.path.dirname(stamp), exist_ok=True)
    with open(stamp, "w", encoding="utf-8") as f:
        json.dump(dict(st, version=VERSION, actors=len(new), when=time.strftime("%Y-%m-%d %H:%M:%S")), f)
    log(u"model: %d file(s) imported, %d actors, %.0f s" % (len(srcs), len(new), time.time() - t0))
    try:                                                  # v1.17: keep the import when the editor closes
        EAL.save_directory(DS_DEST, only_if_is_dirty=True, recursive=True)
        LES.save_current_level()
        log(u"model: assets in %s and the level saved" % DS_DEST)
    except Exception as ex:
        log(u"FLAG model not saved after import (%s)" % str(ex)[:120])
    return new


def water_material():
    p = "/Game/Bergama/M_BGA_Water_112"     # v1.10: v4 river 9AACB5, darkened x 0.08
    if EAL.does_asset_exist(p):
        return EAL.load_asset(p)
    m = unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_BGA_Water_112", "/Game/Bergama", unreal.Material,
                                                               unreal.MaterialFactoryNew())
    ML = unreal.MaterialEditingLibrary
    for prop, val in ((unreal.MaterialProperty.MP_BASE_COLOR, (0.026, 0.033, 0.037)),
                      (unreal.MaterialProperty.MP_ROUGHNESS, 0.03), (unreal.MaterialProperty.MP_SPECULAR, 0.5),
                      (unreal.MaterialProperty.MP_METALLIC, 0.0)):
        if isinstance(val, tuple):
            n = ML.create_material_expression(m, unreal.MaterialExpressionConstant3Vector)
            sp(n, constant=unreal.LinearColor(val[0], val[1], val[2], 1.0))
        else:
            n = ML.create_material_expression(m, unreal.MaterialExpressionConstant)
            sp(n, r=val)
        ML.connect_material_property(n, "", prop)
    ML.recompile_material(m)
    EAL.save_loaded_asset(m)
    return m


def set_water(ds):
    wm, n = water_material(), 0
    for a in ds:
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            for i, mi in enumerate(c.get_materials()):
                if mi and "water" in mi.get_name().lower():
                    c.set_material(i, wm)
                    n += 1
    log(u"water: %d material slots set to still dark water" % n) if n else log(
        u"FLAG water: no material named *water* in the import: river left as Archicad drew it")


def _get(url, dst=None):
    rq = urllib.request.Request(url, headers={"User-Agent": "BergamaStudentRender/1.4"})
    with urllib.request.urlopen(rq, timeout=120) as r:
        data = r.read()
    if dst:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst + ".part", "wb") as f:
            f.write(data)
        os.replace(dst + ".part", dst)
        return dst
    return json.loads(data.decode("utf-8"))


def ph_pick(words, cat, need_name=False, exclude=()):
    """the most downloaded Poly Haven texture whose name, tags and categories hold every word AND that has a colour
    map (v1.19: the next match is tried when one has none)"""
    if not cat or not words:
        return None
    ranked = []
    for aid, a in cat.items():
        hay = (aid + " " + a.get("name", "") + " " + " ".join(a.get("tags", [])) + " " +
               " ".join(a.get("categories", []))).lower()
        nm_ = (aid + " " + a.get("name", "")).lower()
        if any(x in nm_ for x in exclude) or (need_name and not all(w in nm_ for w in words)):   # v1.25
            continue
        if all(w in hay for w in words):
            ranked.append((a.get("download_count", 0), aid))
    for _, aid in sorted(ranked, reverse=True)[:6]:
        try:
            if ph_maps(aid).get("col"):
                return aid, cat[aid]
        except Exception as ex:
            log(u"FLAG Poly Haven %s: %s" % (aid, str(ex)[:100]))
    return None


def ph_maps(aid):
    """download (once) colour, normal (GL), roughness, AO jpgs at TEX_RES -> {kind: local path}"""
    fl = _get(PH_API + "/files/" + aid)
    out = {}
    for kind, keys in (("col", ("Diffuse", "diff", "diffuse", "Color", "col", "albedo")), ("nor", ("nor_gl",)),
                       ("rough", ("Rough", "rough")), ("ao", ("AO", "ao"))):
        for k in keys:
            e = (fl.get(k) or {}).get(TEX_RES) or (fl.get(k) or {}).get("2k")
            u = ((e or {}).get("jpg") or (e or {}).get("png") or {}).get("url")
            if u:
                dst = os.path.join(TEX_DIR, aid, "%s_%s%s" % (aid, kind, os.path.splitext(u)[1]))
                out[kind] = dst if os.path.isfile(dst) else _get(u, dst)
                break
    return out


def import_tex(path, dest, kind):
    t = unreal.AssetImportTask()
    sp(t, filename=path, destination_path=dest, automated=True, save=True, replace_existing=True)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    tex = None                                            # v1.18: the task's own result (the name lookup missed it)
    for op in list(t.get_editor_property("imported_object_paths") or []):
        o = EAL.load_asset(str(op))
        if isinstance(o, unreal.Texture):
            tex = o
            break
    if tex is None:
        stem = os.path.splitext(os.path.basename(path))[0].lower()
        for ap in EAL.list_assets(dest, recursive=True):
            o = EAL.load_asset(ap)
            if isinstance(o, unreal.Texture) and stem.replace(".", "_") in o.get_name().lower():
                tex = o
                break
    if tex is None:
        log(u"FLAG texture not found after import: %s" % path)
        return None
    if tex and kind != "col":
        ssp(tex, srgb=False)
        if kind == "nor":
            ssp(tex, compression_settings=unreal.TextureCompressionSettings.TC_NORMALMAP)
        EAL.save_loaded_asset(tex)
    return tex


def master_material():
    """v1.19 M_BGA_Tri_119: world-space triplanar scan (colour + roughness), TileCM = real scan size, palette tint.
    Basic nodes only (v1.4-v1.18 used the WorldAlignedTexture function, whose texture input was never wired: checker)."""
    p = "/Game/Bergama/M_BGA_Tri_135"
    if EAL.does_asset_exist(p):
        return EAL.load_asset(p)
    m = unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_BGA_Tri_135", "/Game/Bergama", unreal.Material,
                                                               unreal.MaterialFactoryNew())
    sp(m, two_sided=True)                                   # v1.35: no light through back faces
    ML = unreal.MaterialEditingLibrary
    bad = []

    def E(cls, x, y, **kw):
        e = ML.create_material_expression(m, cls, x, y)
        for k, v in kw.items():
            e.set_editor_property(k, v)
        return e

    def C(a, ao, b, bi):
        if not ML.connect_material_expressions(a, ao, b, bi):
            bad.append(u"%s.%s -> %s.%s" % (type(a).__name__, ao, type(b).__name__, bi))
    white = EAL.load_asset("/Engine/EngineResources/WhiteSquareTexture")
    size = E(unreal.MaterialExpressionScalarParameter, -1600, 0, parameter_name="TileCM", default_value=200.0)
    wp = E(unreal.MaterialExpressionWorldPosition, -1600, -200)
    uvw = E(unreal.MaterialExpressionDivide, -1400, -100)
    C(wp, "", uvw, "A")
    C(size, "", uvw, "B")
    masks = []
    for j, (r, g, b) in enumerate(((False, True, True), (True, False, True), (True, True, False))):   # YZ, XZ, XY
        mk = E(unreal.MaterialExpressionComponentMask, -1200, -300 + 150 * j, r=r, g=g, b=b, a=False)
        C(uvw, "", mk, "")
        masks.append(mk)
    nw = E(unreal.MaterialExpressionVertexNormalWS, -1600, 400)
    ab = E(unreal.MaterialExpressionAbs, -1400, 400)
    C(nw, "", ab, "")
    pw = E(unreal.MaterialExpressionPower, -1200, 400, const_exponent=4.0)
    C(ab, "", pw, "Base")
    one = E(unreal.MaterialExpressionConstant3Vector, -1200, 550, constant=unreal.LinearColor(1.0, 1.0, 1.0, 1.0))
    sm = E(unreal.MaterialExpressionDotProduct, -1000, 500)
    C(pw, "", sm, "A")
    C(one, "", sm, "B")
    wn = E(unreal.MaterialExpressionDivide, -850, 450)
    C(pw, "", wn, "A")
    C(sm, "", wn, "B")
    wch = []
    for j, (r, g, b) in enumerate(((True, False, False), (False, True, False), (False, False, True))):
        mk = E(unreal.MaterialExpressionComponentMask, -700, 400 + 100 * j, r=r, g=g, b=b, a=False)
        C(wn, "", mk, "")
        wch.append(mk)

    def tri(name, y, out):
        acc = None
        for j in range(3):
            t = E(unreal.MaterialExpressionTextureSampleParameter2D, -900, y + 220 * j, parameter_name=name, texture=white)
            C(masks[j], "", t, "UVs")
            mu = E(unreal.MaterialExpressionMultiply, -600, y + 220 * j)
            C(t, out, mu, "A")
            C(wch[j], "", mu, "B")
            if acc is None:
                acc = mu
            else:
                ad = E(unreal.MaterialExpressionAdd, -450, y + 220 * j)
                C(acc, "", ad, "A")
                C(mu, "", ad, "B")
                acc = ad
        return acc
    col = tri("Col", -1400, "RGB")
    rgh = tri("Rough", 900, "R")
    tint = E(unreal.MaterialExpressionVectorParameter, -300, -1700, parameter_name="Tint",
             default_value=unreal.LinearColor(0.5, 0.5, 0.5, 1.0))
    tam = E(unreal.MaterialExpressionScalarParameter, -300, -1800, parameter_name="TintAmt", default_value=0.0)
    gry = E(unreal.MaterialExpressionDesaturation, -200, -1500)
    C(col, "", gry, "")
    tm = E(unreal.MaterialExpressionMultiply, -50, -1550)
    C(gry, "", tm, "A")
    C(tint, "", tm, "B")
    t2 = E(unreal.MaterialExpressionMultiply, 100, -1550, const_b=2.0)
    C(tm, "", t2, "A")
    lp = E(unreal.MaterialExpressionLinearInterpolate, 250, -1400)
    C(col, "", lp, "A")
    C(t2, "", lp, "B")
    C(tam, "", lp, "Alpha")
    for e_, prop in ((lp, unreal.MaterialProperty.MP_BASE_COLOR), (rgh, unreal.MaterialProperty.MP_ROUGHNESS)):
        if not ML.connect_material_property(e_, "", prop):
            bad.append(u"-> %s" % prop)
    ML.recompile_material(m)
    EAL.save_loaded_asset(m)
    log(u"scan material %s made (triplanar, colour + roughness)%s" % (
        p, (u": FLAG %d connections failed: %s" % (len(bad), u"; ".join(bad[:6]))) if bad else u", all connections ok"))
    return m


def lin(hexs):
    """sRGB hex -> linear LinearColor (IEC 61966-2-1 transfer function)"""
    c = [int(hexs[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    c = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return unreal.LinearColor(c[0], c[1], c[2], 1.0)


def paint_material():
    """v1.6 M_BGA_Paint: plain palette colour + roughness (frames, doors, furniture, interior walls)"""
    p = "/Game/Bergama/M_BGA_Paint_135"
    if EAL.does_asset_exist(p):
        return EAL.load_asset(p)
    m = unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_BGA_Paint_135", "/Game/Bergama", unreal.Material,
                                                               unreal.MaterialFactoryNew())
    sp(m, two_sided=True)                                   # v1.35
    ML = unreal.MaterialEditingLibrary
    c = ML.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -400, 0)
    sp(c, parameter_name="Color", default_value=unreal.LinearColor(0.5, 0.5, 0.5, 1.0))
    r = ML.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -400, 200)
    sp(r, parameter_name="Rough", default_value=0.6)
    ML.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
    ML.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    ML.recompile_material(m)
    EAL.save_loaded_asset(m)
    return m


def glass_material():
    """v1.6 M_BGA_GlassLit: thin clear glass with a warm 2700 K glow = lit rooms behind the glazing at blue hour"""
    p = "/Game/Bergama/M_BGA_GlassLit_139"   # v1.39: opacity 0.15 (was 0.35); v1.37: glow 40, fade 15-35 m
    if EAL.does_asset_exist(p):
        return EAL.load_asset(p)
    m = unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_BGA_GlassLit_139", "/Game/Bergama", unreal.Material,
                                                               unreal.MaterialFactoryNew())
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    try:
        ssp(m, translucency_lighting_mode=unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
    except Exception:
        pass
    ML = unreal.MaterialEditingLibrary
    for prop, val in ((unreal.MaterialProperty.MP_BASE_COLOR, (0.02, 0.025, 0.03)),
                      (unreal.MaterialProperty.MP_EMISSIVE_COLOR, (1.0 * GLASS_GLOW, 0.62 * GLASS_GLOW, 0.32 * GLASS_GLOW)),
                      (unreal.MaterialProperty.MP_ROUGHNESS, 0.02), (unreal.MaterialProperty.MP_SPECULAR, 0.5),
                      (unreal.MaterialProperty.MP_OPACITY, 0.15)):
        if isinstance(val, tuple):
            n = ML.create_material_expression(m, unreal.MaterialExpressionConstant3Vector)
            sp(n, constant=unreal.LinearColor(val[0], val[1], val[2], 1.0))
        else:
            n = ML.create_material_expression(m, unreal.MaterialExpressionConstant)
            sp(n, r=val)
        if prop == unreal.MaterialProperty.MP_EMISSIVE_COLOR:     # v1.22: glow only seen from outside (>= 8-18 m)
            cp = ML.create_material_expression(m, unreal.MaterialExpressionCameraPositionWS)
            wp = ML.create_material_expression(m, unreal.MaterialExpressionWorldPosition)
            ds = ML.create_material_expression(m, unreal.MaterialExpressionDistance)
            sb = ML.create_material_expression(m, unreal.MaterialExpressionSubtract)
            sp(sb, const_b=1500.0)                       # v1.37: off within 15 m (was 8)
            mu = ML.create_material_expression(m, unreal.MaterialExpressionMultiply)
            sp(mu, const_b=0.0005)                       # v1.37: full from 35 m (was 18)
            sa = ML.create_material_expression(m, unreal.MaterialExpressionSaturate)
            fm = ML.create_material_expression(m, unreal.MaterialExpressionMultiply)
            ok = all((ML.connect_material_expressions(cp, "", ds, "A"), ML.connect_material_expressions(wp, "", ds, "B"),
                      ML.connect_material_expressions(ds, "", sb, "A"), ML.connect_material_expressions(sb, "", mu, "A"),
                      ML.connect_material_expressions(mu, "", sa, ""), ML.connect_material_expressions(n, "", fm, "A"),
                      ML.connect_material_expressions(sa, "", fm, "B")))
            if ok:
                n = fm
            else:
                log(u"FLAG glass glow distance fade not wired: glow everywhere")
        ML.connect_material_property(n, "", prop)
    ML.recompile_material(m)
    EAL.save_loaded_asset(m)
    return m


def mi_get(name):
    """v1.8: the palette material instance, reused when it exists (its parameters are set again)"""
    p = "/Game/Bergama/Pal/" + name
    if EAL.does_asset_exist(p):
        return EAL.load_asset(p)
    return unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, "/Game/Bergama/Pal", unreal.MaterialInstanceConstant,
                                                                  unreal.MaterialInstanceConstantFactoryNew())


def set_palette(ds):
    """v1.6: PAL_MAP rows -> plain palette paint, palette-tinted scans, lit glass. Returns the slots it set."""
    try:
        cat = _get(PH_API + "/assets?t=textures")
    except Exception as ex:
        cat = None
        log(u"FLAG Poly Haven not reachable (%s): palette rows with scans get plain paint" % ex)
    paint, glass, master = paint_material(), glass_material(), master_material()
    ML = unreal.MaterialEditingLibrary
    AT = unreal.AssetToolsHelpers.get_asset_tools()
    made, done, n, ng = {}, set(), 0, 0
    for a in ds:
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            for i, mi in enumerate(c.get_materials()):
                if not mi:
                    continue
                nm = mi.get_name().lower().replace("_", " ")
                row = next((r for r in PAL_MAP if any(k in nm for k in r[0])), None)
                if row is None:                           # v1.18: no flat Archicad colour left
                    row = DEFAULT_ROW
                done.add((c.get_path_name(), i))
                kw, words, colname, amt, rough = row
                if "glass" in kw:
                    c.set_material(i, glass)
                    ng += 1
                    continue
                if colname is None:
                    continue
                key = (words, colname, amt, rough)
                if key not in made:
                    made[key] = None
                    nmi = "MI_P_%s_%s" % (colname.replace(" ", ""), "_".join(words or ("paint",)))
                    pick = (ph_pick(words, cat) or ph_pick(("plaster",), cat)) if (words and cat) else None
                    try:
                        if pick:
                            aid, info = pick
                            maps = ph_maps(aid)
                            if not maps.get("col"):
                                raise RuntimeError(u"no colour map in %s" % aid)
                            T = {k: import_tex(v, "/Game/Bergama/Tex/" + aid, k) for k, v in maps.items()}
                            inst = mi_get(nmi)
                            ML.set_material_instance_parent(inst, master)
                            for k, pn in (("col", "Col"), ("nor", "Nor"), ("rough", "Rough"), ("ao", "AO")):
                                if T.get(k):
                                    ML.set_material_instance_texture_parameter_value(inst, pn, T[k])
                            dim = info.get("dimensions") or [2000, 2000]
                            ML.set_material_instance_scalar_parameter_value(inst, "TileCM", float(dim[0]) / 10.0)
                            ML.set_material_instance_vector_parameter_value(inst, "Tint", lin(PALETTE[colname]))
                            ML.set_material_instance_scalar_parameter_value(inst, "TintAmt", float(amt))
                            what = u"Poly Haven '%s' %s tinted %s %.0f %%" % (info.get("name", aid), TEX_RES, colname, amt * 100)
                        else:
                            inst = mi_get(nmi)
                            ML.set_material_instance_parent(inst, paint)
                            ML.set_material_instance_vector_parameter_value(inst, "Color", lin(PALETTE[colname]))
                            ML.set_material_instance_scalar_parameter_value(inst, "Rough", float(rough or 0.6))
                            what = u"plain %s #%s" % (colname, PALETTE[colname])
                        EAL.save_loaded_asset(inst)
                        made[key] = inst
                        log(u"palette %s: %s" % (u"/".join(kw[:3]), what))
                    except Exception as ex:
                        log(u"FLAG palette %s failed: %s: %s" % (u"/".join(kw[:3]), type(ex).__name__, ex))
                if made.get(key):
                    c.set_material(i, made[key])
                    n += 1
    log(u"palette: %d material slots in palette colours (%d sets), %d glass slots lit" % (
        n, sum(1 for v in made.values() if v), ng))
    if ng == 0:
        log(u"FLAG palette: no material named *glass* / *glazing*: windows not lit")
    return done


def set_textures(ds, skip=frozenset()):
    """v1.4: each Archicad surface class -> a scanned PBR material instance (Poly Haven, cached); v1.6 skips palette slots"""
    try:
        cat = _get(PH_API + "/assets?t=textures")
    except Exception as ex:
        log(u"FLAG Poly Haven not reachable (%s): Archicad's own surfaces kept" % ex)
        return
    master = master_material()
    made, n, miss = {}, 0, set()
    for a in ds:
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            for i, mi in enumerate(c.get_materials()):
                if not mi or (c.get_path_name(), i) in skip:
                    continue
                nm = mi.get_name().lower().replace("_", " ")
                row = next((r for r in TEX_MAP if any(k in nm for k in r[0])), None)
                if row is None:
                    miss.add(mi.get_name())
                    continue
                if row[1] is None:
                    continue
                key = row[1]
                if key not in made:
                    made[key] = None
                    pick = ph_pick(key, cat)
                    if not pick:
                        log(u"FLAG no Poly Haven texture for %s: kept Archicad's" % u" + ".join(key))
                        continue
                    aid, info = pick
                    try:
                        maps = ph_maps(aid)
                        dest = "/Game/Bergama/Tex/" + aid
                        T = {k: import_tex(v, dest, k) for k, v in maps.items()}
                        ip = "/Game/Bergama/Tex/MI_" + aid                # v1.12: reused on a re-run
                        inst = EAL.load_asset(ip) if EAL.does_asset_exist(ip) else \
                            unreal.AssetToolsHelpers.get_asset_tools().create_asset(
                                "MI_" + aid, "/Game/Bergama/Tex", unreal.MaterialInstanceConstant,
                                unreal.MaterialInstanceConstantFactoryNew())
                        ML = unreal.MaterialEditingLibrary
                        ML.set_material_instance_parent(inst, master)
                        for k, pn in (("col", "Col"), ("nor", "Nor"), ("rough", "Rough"), ("ao", "AO")):
                            if T.get(k):
                                ML.set_material_instance_texture_parameter_value(inst, pn, T[k])
                        dim = info.get("dimensions") or [2000, 2000]          # mm (Poly Haven asset info)
                        ML.set_material_instance_scalar_parameter_value(inst, "TileCM", float(dim[0]) / 10.0)
                        EAL.save_loaded_asset(inst)
                        made[key] = inst
                        log(u"texture %s: Poly Haven '%s' (%s), %s, %.1f m tile, maps %s" % (
                            u" + ".join(key), info.get("name", aid), aid, TEX_RES, float(dim[0]) / 1000.0,
                            u", ".join(sorted(T))))
                    except Exception as ex:
                        log(u"FLAG texture %s (%s) failed: %s: %s" % (u" + ".join(key), aid, type(ex).__name__, ex))
                if made.get(key):
                    c.set_material(i, made[key])
                    n += 1
    log(u"textures: %d material slots given scanned PBR materials (%d sets)" % (n, sum(1 for v in made.values() if v)))
    if miss:
        log(u"FLAG materials with no texture row (kept as Archicad drew them): %s" % u", ".join(sorted(miss)[:40]))


def light_rig(ox, oy, sy, gz):
    for a in actors("BGA_rig"):
        EAS.destroy_actor(a)
    hr, (e, n, u) = evening_sun()
    v = unreal.Vector(-e, -n * sy, -u)                    # light travels from the sun toward the ground
    sun = spawn(unreal.DirectionalLight, (0, 0, gz * 100 + 5000), unreal.MathLibrary.make_rot_from_x(v))
    lc = sun.get_component_by_class(unreal.DirectionalLightComponent)
    lc.set_mobility(unreal.ComponentMobility.MOVABLE)
    ssp(lc, atmosphere_sun_light=True)
    ssp(lc, intensity=SUN_LUX)
    spawn(unreal.SkyAtmosphere)
    sk = spawn(unreal.SkyLight, (0, 0, gz * 100 + 5000))
    sc = sk.get_component_by_class(unreal.SkyLightComponent)
    sc.set_mobility(unreal.ComponentMobility.MOVABLE)
    ssp(sc, real_time_capture=True)
    fg = spawn(unreal.ExponentialHeightFog, (0, 0, gz * 100))
    fc = fg.get_component_by_class(unreal.ExponentialHeightFogComponent)
    ssp(fc, fog_density=FOG_DENSITY)
    ssp(fc, enable_volumetric_fog=True)          # atmospheric depth, light shafts through crowns
    try:
        ssp(lc, enable_light_shaft_bloom=True)
    except Exception:
        pass
    pp = spawn(unreal.PostProcessVolume)
    sp(pp, unbound=True)
    s = pp.settings
    for k, val in (("white_temp", WHITE_TEMP), ("white_tint", WHITE_TINT), ("auto_exposure_bias", EXPOSURE_BIAS),
                   ("path_tracing_enable_denoiser", True), ("path_tracing_max_bounces", 32),
                   ("path_tracing_samples_per_pixel", SPP),
                   ("bloom_intensity", 0.35), ("vignette_intensity", 0.3), ("film_slope", 0.82), ("film_toe", 0.6),
                   ("film_shoulder", 0.26), ("film_white_clip", 0.04),
                   ("lens_flare_intensity", 0.0)):    # v1.19: filmic contrast, gentle bloom
        try:
            s.set_editor_property("override_" + k, True)
            s.set_editor_property(k, val)
        except Exception as ex:
            log(u"FLAG post process %s not set (%s)" % (k, ex))
    sp(pp, settings=s)
    log(u"sun: %s %02d:%02d local, %.1f deg above the horizon, azimuth %.0f deg from north; white %.0f K tint %+.2f, "
        u"exposure %+.1f" % ("%d-%02d-%02d" % DATE, int(hr), round(hr % 1 * 60), SUN_ELEV_DEG,
                             math.degrees(math.atan2(e, n)) % 360, WHITE_TEMP, WHITE_TINT, EXPOSURE_BIAS))
    bj = os.path.join(PERSP_DIR, "buildings.json")
    if not ROOM_LIGHTS:
        log(u"room lights: off (v1.6, lit glazing instead)")
        return {}
    if not os.path.isfile(bj):
        log(u"FLAG %s missing: no room lights" % bj)
        return {}
    with open(bj, encoding="utf-8") as f:
        B = json.load(f).get("buildings") or {}
    k = 0
    for nd, b in sorted(B.items()):
        if b.get("canopy") or not b.get("nf"):
            continue
        for i in range(int(b["nf"])):
            z = b["ground"] + b.get("plinth", 0) + i * b["storey"] + 0.75 * b["storey"]
            pl = spawn(unreal.PointLight, ((b["c"][0] - ox) * 100, (b["c"][1] - oy) * 100 * sy, z * 100))
            c = pl.get_component_by_class(unreal.PointLightComponent)
            c.set_mobility(unreal.ComponentMobility.MOVABLE)
            ssp(c, intensity_units=unreal.LightUnits.LUMENS)
            ssp(c, intensity=ROOM_LM)
            ssp(c, use_temperature=True)
            ssp(c, temperature=ROOM_K)
            ssp(c, attenuation_radius=0.75 * max(b["L"], b["D"]) * 100)
            k += 1
    log(u"room lights: %d (%.0f lm, %.0f K) in %s" % (k, ROOM_LM, ROOM_K, u", ".join(sorted(B)) or u"none"))
    return B


def node_views():
    """v1.6: NODE_SPEC x SHOTS -> (key, kind, camera xy, target xy, height, cone)"""
    return [(k, s, cs, ts, h, cone) for k, cs, ts, h, cone in NODE_SPEC for s in SHOTS]


def read_views():
    vs = []
    for fp in sorted(glob.glob(os.path.join(PERSP_DIR, "views_*.json"))):
        with open(fp, encoding="utf-8") as f:
            J = json.load(f)
        pg = J.get("page") or os.path.basename(fp)[6:-5]
        for vn, v in sorted((J.get("views") or {}).items()):
            if v.get("eye") and v.get("look") and v.get("box_mm"):
                vs.append((pg, vn, v))
            else:
                log(u"FLAG %s %s: no eye, look or box size: left out" % (pg, vn))
    if not vs:
        raise RuntimeError(u"no views_*.json in %s: press Slide04 and the node scripts first" % PERSP_DIR)
    return vs


def make_seq(name, cam):
    p = SEQ_DIR + "/" + name
    if EAL.does_asset_exist(p):
        EAL.delete_asset(p)
    seq = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, SEQ_DIR, unreal.LevelSequence,
                                                                 unreal.LevelSequenceFactoryNew())
    seq.set_display_rate(unreal.FrameRate(24, 1))
    seq.set_playback_start(0)
    seq.set_playback_end(1)
    b = seq.add_possessable(cam)
    try:
        tr = seq.add_track(unreal.MovieSceneCameraCutTrack)
    except Exception:
        tr = seq.add_master_track(unreal.MovieSceneCameraCutTrack)
    sec = tr.add_section()
    sec.set_range(0, 1)
    bid = None
    for f in (lambda: unreal.MovieSceneSequenceExtensions.get_portable_binding_id(seq, seq, b),
              lambda: seq.make_binding_id(b, unreal.MovieSceneObjectBindingSpace.LOCAL)):
        try:
            bid = f()
            break
        except Exception:
            pass
    sec.set_camera_binding_id(bid)
    EAL.save_loaded_asset(seq)
    return seq


def site_jobs(ox, oy):
    """v1.6 site views (moved out of main in v1.7)"""
    open_level()
    ds = import_model()
    make_traceable(ds)                                    # v1.15
    NV = node_views()                                     # v1.6
    views = [(k, s, {"eye": cs}) for k, s, cs, ts, h, cone in NV]
    c, ext = unreal.GameplayStatics.get_actor_array_bounds(ds, False)
    lo, hi = c - ext, c + ext

    def inside(sy):
        return sum(1 for _, _, v in views if lo.x <= (v["eye"][0] - ox) * 100 <= hi.x
                   and lo.y <= (v["eye"][1] - oy) * 100 * sy <= hi.y)
    sy = -1.0 if inside(-1.0) >= inside(1.0) else 1.0      # Datasmith turns right-handed models: y usually flips
    log(u"model bounds x %.0f..%.0f m, y %.0f..%.0f m, z %.0f..%.0f m; Y sign %+.0f (%d of %d eyes inside)" % (
        lo.x / 100, hi.x / 100, lo.y / 100, hi.y / 100, lo.z / 100, hi.z / 100, sy, inside(sy), len(views)))
    if inside(sy) == 0:
        log(u"FLAG no view eye lies on the model: check the origin and the Datasmith export")
    set_water(ds)
    pal = set_palette(ds)                                 # v1.6
    set_textures(ds, pal)                                 # v1.4
    B = light_rig(ox, oy, sy, (lo.z + hi.z) / 200.0)

    U = lambda p, z: ((p[0] - ox) * 100, (p[1] - oy) * 100 * sy, z * 100)

    def ground(p):
        h = trace(U(p, hi.z / 100 + 50), U(p, lo.z / 100 - 50))
        return h.z / 100 if h else None

    def clear_eye(e, k):
        dd = math.hypot(k[0] - e[0], k[1] - e[1]) or 1.0
        nx, ny = (k[0] - e[0]) / dd, (k[1] - e[1]) / dd
        s = 0.0
        while s <= 0.6 * dd:
            p = (e[0] + nx * s, e[1] + ny * s)
            g = ground(p)
            if g is not None:
                z = g + EYE_M
                q = (p[0] + nx * CLEAR_M, p[1] + ny * CLEAR_M)
                if trace(U(p, z), U(q, z)) is None:
                    return p, z, (u"marked eye" if s == 0 else u"moved %.0f m forward to a clear spot" % s)
            s += 4.0
        g = ground(e)
        if g is None:
            return e, None, u"no ground under the eye"
        return e, g + EYE_HIGH_M, u"no clear spot at eye level: raised to %.0f m" % EYE_HIGH_M

    for a in actors("BGA_cam"):
        EAS.destroy_actor(a)
    jobs = []
    for k, kind, cs, ts, h, cone in NV:                   # v1.6: node cameras
        name = u"UE_%s_%s" % (k, kind)
        tg = ground(ts)
        if tg is None:
            log(u"FLAG %s: no model ground under the target (%.1f, %.1f): left out (is %s in the FBX?)" % (name, ts[0], ts[1], k))
            continue
        if kind == "aerial":
            cg = ground(cs)
            e, ze = cs, (cg if cg is not None else tg) + h
            why = u"node views v2.7 camera, %.0f m over %s" % (h, u"its ground" if cg is not None else u"the target ground")
            look_z = tg + 3.0
            lens = 18.0 / math.tan(math.radians(cone / 2.0))          # 36 mm sensor, horizontal cone
        else:
            e, ze, why = clear_eye(cs, ts)
            if ze is None:
                log(u"FLAG %s: no ground on the camera line: left out" % name)
                continue
            look_z = ze
            lens = EYE_LENS_MM
        dist = math.hypot(ts[0] - e[0], ts[1] - e[1])
        if dist < 1.0:
            log(u"FLAG %s: camera and target coincide: left out" % name)
            continue
        W = HERO.get(u"%s_%s" % (k, kind), PX_W)
        H = int(round(W * ASPECT))
        a, b_ = U(e, ze), U(ts, look_z)
        rot = unreal.MathLibrary.make_rot_from_x(unreal.Vector(b_[0] - a[0], b_[1] - a[1], b_[2] - a[2]))
        cam = spawn(unreal.CineCameraActor, a, rot, "BGA_cam")
        cam.set_actor_label(u"BGA_" + name)
        cc = cam.get_cine_camera_component()
        fb = cc.get_editor_property("filmback")
        sp(fb, sensor_width=36.0, sensor_height=36.0 * H / W)
        ssp(cc, filmback=fb)
        ssp(cc, current_focal_length=lens)
        fs = cc.get_editor_property("focus_settings")
        sp(fs, focus_method=unreal.CameraFocusMethod.DISABLE)
        ssp(cc, focus_settings=fs)
        jobs.append((name, make_seq(name, cam), W, H, LEVEL, OUT_DIR, None))   # v1.16: level open
        log(u"view %s (%s): camera %.1f, %.1f at %.1f m -> target %.1f, %.1f at %.1f m, %.0f m, %.0f mm lens, %d x %d px" % (
            name, why, e[0], e[1], ze, ts[0], ts[1], look_z, dist, lens, W, H))
    LES.save_current_level()
    return jobs


def make_scan(nmi, words, colname, amt, cat, **kw):
    """v1.18: a palette-tinted scan material instance (reused); None when no scan could be made"""
    pick = ph_pick(words, cat, **kw) if cat else None
    if not pick:
        return None
    aid, info = pick
    maps = ph_maps(aid)
    T = {k: import_tex(v, "/Game/Bergama/Tex/" + aid, k) for k, v in maps.items()}
    if not T.get("col"):
        return None
    ML = unreal.MaterialEditingLibrary
    inst = mi_get(nmi)
    ML.set_material_instance_parent(inst, master_material())
    for k, pn in (("col", "Col"), ("nor", "Nor"), ("rough", "Rough"), ("ao", "AO")):
        if T.get(k):
            ML.set_material_instance_texture_parameter_value(inst, pn, T[k])
    dim = info.get("dimensions") or [2000, 2000]
    ML.set_material_instance_scalar_parameter_value(inst, "TileCM", float(dim[0]) / 10.0)
    ML.set_material_instance_vector_parameter_value(inst, "Tint", lin(PALETTE[colname]))
    ML.set_material_instance_scalar_parameter_value(inst, "TintAmt", float(amt))
    EAL.save_loaded_asset(inst)
    log(u"surroundings scan %s: Poly Haven '%s'" % (nmi, info.get("name", aid)))
    return inst


def mesh_actor(mesh, loc, yaw=0.0, scale=(1.0, 1.0, 1.0), t="BGA_env", collide=False):
    a = EAS.spawn_actor_from_object(mesh, unreal.Vector(*loc), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    if a is None:
        return None
    tag(a, t)
    a.set_actor_scale3d(unreal.Vector(*scale))
    if not collide:
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            try:
                c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
            except Exception:
                pass
    return a


def import_meshes(src, dest):
    """import one FBX as static mesh assets (reused when dest already holds some) -> [StaticMesh]"""
    have = [EAL.load_asset(p) for p in EAL.list_assets(dest, recursive=True)] if EAL.does_directory_exist(dest) else []
    have = [o for o in have if isinstance(o, unreal.StaticMesh)]
    if have:
        return have
    t = unreal.AssetImportTask()
    sp(t, filename=src, destination_path=dest, automated=True, save=True, replace_existing=True)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    out = []
    for op in list(t.get_editor_property("imported_object_paths") or []):
        o = EAL.load_asset(str(op))
        if isinstance(o, unreal.StaticMesh):
            out.append(o)
    if not out and EAL.does_directory_exist(dest):
        out = [o for o in (EAL.load_asset(p) for p in EAL.list_assets(dest, recursive=True)) if isinstance(o, unreal.StaticMesh)]
    return out


_PLANTS = {}
_KIND = (("alpha", ("alpha", "opacity", "mask")), ("col", ("diff", "diffuse", "albedo", "basecolor", "color", "col")),
         ("other", ("nor", "normal", "rough", "arm", "ao", "disp", "spec", "metal", "bump", "height")))


def leaf_material():
    """v1.21 M_BGA_Leaf_130: masked two-sided foliage: Col (RGB) -> base colour, opacity mask = Alpha.R or Col.A"""
    p = "/Game/Bergama/M_BGA_Leaf_139"   # v1.39: + Tint
    if EAL.does_asset_exist(p):
        return EAL.load_asset(p)
    m = unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_BGA_Leaf_139", "/Game/Bergama", unreal.Material,
                                                               unreal.MaterialFactoryNew())
    sp(m, blend_mode=unreal.BlendMode.BLEND_MASKED)
    sp(m, two_sided=True)
    ssp(m, opacity_mask_clip_value=0.25)                   # v1.30
    ML = unreal.MaterialEditingLibrary
    bad = []

    def E(cls, x, y, **kw):
        e = ML.create_material_expression(m, cls, x, y)
        for k, v in kw.items():
            e.set_editor_property(k, v)
        return e
    white = EAL.load_asset("/Engine/EngineResources/WhiteSquareTexture")
    col = E(unreal.MaterialExpressionTextureSampleParameter2D, -800, -200, parameter_name="Col", texture=white)
    alp = E(unreal.MaterialExpressionTextureSampleParameter2D, -800, 200, parameter_name="Alpha", texture=white)
    use = E(unreal.MaterialExpressionScalarParameter, -800, 450, parameter_name="UseColA", default_value=0.0)
    lp = E(unreal.MaterialExpressionLinearInterpolate, -400, 250)
    afa = E(unreal.MaterialExpressionScalarParameter, -800, 650, parameter_name="AlphaFromA", default_value=0.0)
    la = E(unreal.MaterialExpressionLinearInterpolate, -600, 300)          # v1.29: alpha map R or A
    for a, ao, b, bi in ((alp, "R", la, "A"), (alp, "A", la, "B"), (afa, "", la, "Alpha")):
        if not ML.connect_material_expressions(a, ao, b, bi):
            bad.append(u"%s -> %s" % (ao, bi))
    for a, ao, b, bi in ((la, "", lp, "A"), (col, "A", lp, "B"), (use, "", lp, "Alpha")):
        if not ML.connect_material_expressions(a, ao, b, bi):
            bad.append(u"%s -> %s" % (ao, bi))
    rg = E(unreal.MaterialExpressionConstant, -400, 0, r=0.7)
    gn = E(unreal.MaterialExpressionScalarParameter, -600, -400, parameter_name="ColGain", default_value=1.0)
    bc = E(unreal.MaterialExpressionMultiply, -300, -250)                  # v1.30: base colour x ColGain
    for a, ao, b, bi in ((col, "RGB", bc, "A"), (gn, "", bc, "B")):
        if not ML.connect_material_expressions(a, ao, b, bi):
            bad.append(u"%s -> %s" % (ao, bi))
    tn = E(unreal.MaterialExpressionVectorParameter, -500, -550, parameter_name="Tint",
           default_value=unreal.LinearColor(1.0, 1.0, 1.0, 1.0))            # v1.39: per-group colour push (grass greener)
    bt = E(unreal.MaterialExpressionMultiply, -150, -300)
    for a, ao, b, bi in ((bc, "", bt, "A"), (tn, "", bt, "B")):
        if not ML.connect_material_expressions(a, ao, b, bi):
            bad.append(u"%s -> %s" % (ao, bi))
    for e_, o, prop in ((bt, "", unreal.MaterialProperty.MP_BASE_COLOR), (lp, "", unreal.MaterialProperty.MP_OPACITY_MASK),
                        (rg, "", unreal.MaterialProperty.MP_ROUGHNESS)):
        if not ML.connect_material_property(e_, o, prop):
            bad.append(u"-> %s" % prop)
    ML.recompile_material(m)
    EAL.save_loaded_asset(m)
    log(u"leaf material %s made (masked, two-sided)%s" % (
        p, (u": FLAG connections failed: %s" % u"; ".join(bad)) if bad else u", all connections ok"))
    return m


def _toks(t):
    return set(w for w in "".join(ch if ch.isalnum() else " " for ch in t.lower()).split()
               if len(w) > 1 and not w[:-1].isdigit() and w not in ("mat", "material", "fbx"))


def png_alpha(path):
    """v1.29: True when the PNG file has an alpha channel (IHDR colour type 4 or 6), None when not a PNG"""
    try:
        with open(path, "rb") as fh:
            h = fh.read(26)
        if h[:8] != b"\x89PNG\r\n\x1a\n":
            return None
        return h[25] in (4, 6)
    except Exception:
        return None


_PNGS = {}
TREE_SINK_CM = 40.0          # v1.33: trees sunk this far (hides the model's root skirt)
BARK_GAIN = 0.35             # v1.31: colour gain for branches / bark / trunk sets when the PNG stats are not readable


def png_stats(path):
    """v1.30: {'R': (mean, spread), 'A': (mean, spread) or None, 'Y': mean brightness} of an 8-bit PNG (every 4th row and
    pixel sampled), None when not readable. Plain Python: zlib + the five PNG row filters."""
    if path in _PNGS:
        return _PNGS[path]
    out = None
    try:
        import zlib, struct
        with open(path, "rb") as fh:
            b = fh.read()
        if b[:8] != b"\x89PNG\r\n\x1a\n":
            log(u"FLAG png stats %s: not a PNG signature" % os.path.basename(path))
            _PNGS[path] = None
            return None
        i, idat, w = 8, [], 0
        while i < len(b):
            ln, typ = struct.unpack(">I4s", b[i:i + 8])
            if typ == b"IHDR":
                w, h, bd, ct = struct.unpack(">IIBB", b[i + 8:i + 18])
            elif typ == b"IDAT":
                idat.append(b[i + 8:i + 8 + ln])
            elif typ == b"IEND":
                break
            i += 12 + ln
        nch = {0: 1, 2: 3, 4: 2, 6: 4}.get(ct)
        if bd not in (8, 16) or not nch:
            log(u"FLAG png stats %s: bit depth %d, colour type %d not read" % (os.path.basename(path), bd, ct))
            _PNGS[path] = None
            return None
        by = bd // 8                                       # v1.31: bytes per sample (16-bit: high byte used)
        raw = zlib.decompress(b"".join(idat))
        st = w * nch * by
        prev = bytearray(st)
        sr = sa = qr = qa = sy = 0.0
        n = 0
        for y in range(h):
            f = raw[y * (st + 1)]
            cur = bytearray(raw[y * (st + 1) + 1:(y + 1) * (st + 1)])
            bp = nch * by
            if f == 1:
                for x in range(bp, st):
                    cur[x] = (cur[x] + cur[x - bp]) & 255
            elif f == 2:
                cur = bytearray((c + p) & 255 for c, p in zip(cur, prev))
            elif f == 3:
                for x in range(st):
                    cur[x] = (cur[x] + ((cur[x - bp] if x >= bp else 0) + prev[x]) // 2) & 255
            elif f == 4:
                for x in range(st):
                    a_ = cur[x - bp] if x >= bp else 0
                    b_ = prev[x]
                    c_ = prev[x - bp] if x >= bp else 0
                    pp = a_ + b_ - c_
                    pa, pb, pc = abs(pp - a_), abs(pp - b_), abs(pp - c_)
                    cur[x] = (cur[x] + (a_ if pa <= pb and pa <= pc else (b_ if pb <= pc else c_))) & 255
            prev = cur
            if y % 4:
                continue
            for x in range(0, w, 4):
                o = x * nch * by
                rv = cur[o] / 255.0
                av = cur[o + (nch - 1) * by] / 255.0 if nch in (2, 4) else 1.0
                yv = (0.2126 * cur[o] + 0.7152 * cur[o + by] + 0.0722 * cur[o + 2 * by]) / 255.0 if nch >= 3 else rv
                sr += rv; qr += rv * rv; sa += av; qa += av * av; sy += yv * av
                n += 1
        if n:
            mr, ma = sr / n, sa / n
            out = {"R": (mr, max(0.0, qr / n - mr * mr) ** 0.5),
                   "A": (ma, max(0.0, qa / n - ma * ma) ** 0.5) if nch in (2, 4) else None,
                   "Y": sy / max(sa, 1e-6)}
    except Exception as ex:
        log(u"FLAG png stats %s: %s" % (os.path.basename(path), ex))
        out = None
    _PNGS[path] = out
    return out


def dress_plant(meshes, root, dest, tint=(1.0, 1.0, 1.0)):
    """v1.21: give each plant slot its own Poly Haven colour + alpha maps (masked, two-sided); drop meshes left blank"""
    if not meshes:
        return meshes
    grp = {}
    for fp in glob.glob(os.path.join(root, "**", "*.*"), recursive=True):
        ext_ = os.path.splitext(fp)[1].lower()
        if ext_ not in (".jpg", ".jpeg", ".png", ".tga", ".exr"):
            continue
        stem = os.path.splitext(os.path.basename(fp))[0].lower()
        parts = stem.split("_")
        kind, cut = None, None
        for i_, w in enumerate(parts):
            for k_, words in _KIND:
                if w in words:
                    kind, cut = k_, i_
                    break
            if kind:
                break
        if kind in (None, "other") or ext_ == ".exr":
            continue
        gk = "_".join(parts[:cut]) or stem
        grp.setdefault(gk, {})[kind] = fp
    grp = {k: v for k, v in grp.items() if v.get("col")}
    if not grp:
        log(u"FLAG plant %s: no colour maps found in %s: dropped (no white cards)" % (dest, root))
        return []
    base = leaf_material()
    ML = unreal.MaterialEditingLibrary
    AT = unreal.AssetToolsHelpers.get_asset_tools()
    made, keep = {}, []
    for ms in meshes:
        ok = True
        try:
            slots = list(ms.get_editor_property("static_materials"))
        except Exception as ex:
            log(u"FLAG plant %s: slots unreadable (%s): dropped" % (ms.get_name(), ex))
            continue
        for i, sm in enumerate(slots):
            mi0 = sm.get_editor_property("material_interface")
            nm = u"%s %s" % (sm.get_editor_property("material_slot_name"), mi0.get_name() if mi0 else u"")
            tk = _toks(nm)
            leafy = any(w in nm.lower() for w in ("leaf", "leav", "foliage", "grass", "petal", "flower", "needle"))
            nml = [w.lower() for w in (str(sm.get_editor_property("material_slot_name")), mi0.get_name() if mi0 else u"")]
            exact = [g for g in grp if g in nml]                    # v1.32: exact name first
            best = exact[0] if exact else sorted(
                grp, key=lambda g: (len(tk & _toks(g)), -len(_toks(g) - tk), bool(grp[g].get("alpha")) == leafy, g),
                reverse=True)[0]
            if best not in made:
                f = grp[best]
                mi = AT.create_asset("MI_LEAF_" + "".join(ch if ch.isalnum() else "_" for ch in best)[:48],
                                     dest + "/leaf", unreal.MaterialInstanceConstant,
                                     unreal.MaterialInstanceConstantFactoryNew()) \
                    if not EAL.does_asset_exist(dest + "/leaf/MI_LEAF_" + "".join(ch if ch.isalnum() else "_" for ch in best)[:48]) \
                    else EAL.load_asset(dest + "/leaf/MI_LEAF_" + "".join(ch if ch.isalnum() else "_" for ch in best)[:48])
                ML.set_material_instance_parent(mi, base)
                tc = import_tex(f["col"], dest + "/tex", "col")
                if tc is None:
                    made[best] = None
                else:
                    ML.set_material_instance_texture_parameter_value(mi, "Col", tc)
                    ML.set_material_instance_scalar_parameter_value(mi, "UseColA", 0.0)   # v1.28: reused MI reset
                    ML.set_material_instance_scalar_parameter_value(mi, "AlphaFromA", 0.0)
                    cs = png_stats(f["col"]) if f["col"].lower().endswith(".png") else None   # v1.30; v1.32 PNG only
                    gain = min(1.0, 0.45 / cs["Y"]) if cs and cs["Y"] > 0.45 else 1.0
                    if any(w in best for w in ("branch", "bark")) or (not cs and "trunk" in best):   # v1.31; v1.33
                        gain = BARK_GAIN
                    ML.set_material_instance_scalar_parameter_value(mi, "ColGain", gain)
                    ML.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(tint[0], tint[1], tint[2], 1.0))
                    ML.set_material_instance_texture_parameter_value(mi, "Alpha",
                                                                     EAL.load_asset("/Engine/EngineResources/WhiteSquareTexture"))
                    how = u"opaque"
                    if f.get("alpha"):
                        ta = import_tex(f["alpha"], dest + "/tex", "alpha")
                        if ta:
                            ML.set_material_instance_texture_parameter_value(mi, "Alpha", ta)
                            ML.set_material_instance_scalar_parameter_value(mi, "UseColA", 0.0)
                            ps = png_stats(f["alpha"]) if f["alpha"].lower().endswith(".png") else None   # v1.30
                            useA = bool(ps and ps["A"] and ps["A"][1] > ps["R"][1])
                            ML.set_material_instance_scalar_parameter_value(mi, "AlphaFromA", 1.0 if useA else 0.0)
                            how = u"alpha map %s (%s; R %s, A %s)" % (
                                os.path.basename(f["alpha"]), u"A" if useA else u"R",
                                u"%.2f+-%.2f" % ps["R"] if ps else u"?",
                                (u"%.2f+-%.2f" % ps["A"]) if ps and ps["A"] else u"none")
                    elif cs and cs["A"] and cs["A"][1] > 0.05 and not any(w in best for w in ("trunk", "bark")):   # v1.30
                        ML.set_material_instance_scalar_parameter_value(mi, "UseColA", 1.0)
                        how = u"colour PNG alpha channel (%.2f+-%.2f)" % cs["A"]
                    EAL.save_loaded_asset(mi)
                    made[best] = mi
                    log(u"plant material %s: %s, mask from %s, colour gain %.2f" % (
                        best, os.path.basename(f["col"]), how, gain))
            log(u"plant slot %s [%d] '%s' -> %s" % (ms.get_name(), i, nm.strip(), best))   # v1.29
            if made.get(best):
                ms.set_material(i, made[best])
            else:
                ok = False
        if ok:
            try:                                          # v1.36: path tracer traces the Nanite fallback (leaf cards lost)
                ns = ms.get_editor_property("nanite_settings")
                was = ns.get_editor_property("enabled")
                if was:
                    ns.set_editor_property("enabled", False)
                    ms.set_editor_property("nanite_settings", ns)
                log(u"plant mesh %s: Nanite %s" % (ms.get_name(), u"was on, switched off" if was else u"off"))
            except Exception as ex:
                log(u"FLAG plant mesh %s: Nanite state not read / set (%s)" % (ms.get_name(), str(ex)[:100]))
            EAL.save_loaded_asset(ms)
            keep.append(ms)
        else:
            log(u"FLAG plant mesh %s: a slot has no colour map: dropped" % ms.get_name())
    return keep


def plants():
    """v1.18: {grass|shrub|tree: [StaticMesh]} from Poly Haven models (cached) + cached/bergama_ue5/plants/*.fbx"""
    if _PLANTS:
        return _PLANTS
    G = {"grass": [], "shrub": [], "tree": []}

    def group(h):
        if "tree" in h and not any(w in h for w in ("trunk", "stump", "log", "branch", "root")):
            return "tree"
        if "grass" in h:
            return "grass"
        if any(w in h for w in ("shrub", "bush", "fern", "plant", "flower", "nettle", "dandelion")):
            return "shrub"
        return None
    try:
        cat = _get(PH_API + "/assets?t=models")
        cand = {"grass": [], "shrub": [], "tree": []}
        for aid, a in cat.items():
            h = (aid + " " + a.get("name", "") + " " + " ".join(a.get("tags", [])) + " " +
                 " ".join(a.get("categories", []))).lower()
            cats = " ".join(a.get("categories", [])).lower()
            if not any(w in cats for w in ("nature", "plant", "tree", "vegetation")):     # v1.19: categories only
                continue
            if any(w in h for w in ("prop", "furniture", "animal", "rat", "pot", "vase", "table", "chair", "food",
                                    "rock", "stone", "log", "stump", "trunk", "branch", "mushroom", "bird")):
                continue
            g = group(h)
            if any(w in aid for w in ("heliophila", "bermuda")):   # v1.40: bermuda out (opaque brown blades); v1.34
                continue
            if g:
                cand[g].append((a.get("download_count", 0), aid))
        ids = [t for t in TREE_IDS if t in cat]                   # v1.27: real trees by id
        if ids:
            cand["tree"] = [(len(ids) - i_, t) for i_, t in enumerate(ids)]
        else:
            log(u"FLAG none of TREE_IDS in the Poly Haven catalogue: tree keyword search")
        for g, lst in cand.items():
            for _, aid in sorted(lst, reverse=True)[:(len(ids) if g == "tree" and ids else VEG_PER_GROUP)]:
                try:
                    fl = _get(PH_API + "/files/" + aid)
                    e = None
                    for res in (("1k", "2k") if g == "tree" else ("2k", "1k", "4k")):   # v1.28: trees light
                        e = ((fl.get("fbx") or {}).get(res) or {}).get("fbx")
                        if e:
                            break
                    if not e:
                        log(u"FLAG plant %s: no FBX download" % aid)
                        continue
                    root = os.path.join(VEG_DIR, aid)
                    main_ = os.path.join(root, os.path.basename(e["url"].split("?")[0]))
                    if not os.path.isfile(main_):
                        _get(e["url"], main_)
                    for rel, inc in (e.get("include") or {}).items():
                        dst = os.path.join(root, *rel.split("/"))
                        if not os.path.isfile(dst):
                            _get(inc["url"], dst)
                    ms = dress_plant(import_meshes(main_, "/Game/Bergama/Veg/" + aid), root, "/Game/Bergama/Veg/" + aid,
                                     GREEN_TINT if g in ("grass", "shrub") else (1.0, 1.0, 1.0))   # v1.39
                    if g == "grass":                      # v1.38: full tufts only (tiny / dead / flat variants read as dry specks)
                        n0 = len(ms)
                        ms = [m for m in ms if not any(w in m.get_name().lower() for w in GRASS_SKIP)] or ms
                        log(u"plant %s: %d of %d grass meshes kept (left out: %s)" % (aid, len(ms), n0, u"/".join(GRASS_SKIP)))
                    if ms:
                        G[g] += ms
                        log(u"plant %s: Poly Haven '%s', %d mesh(es)" % (g, cat[aid].get("name", aid), len(ms)))
                except Exception as ex:
                    log(u"FLAG plant %s failed: %s: %s" % (aid, type(ex).__name__, str(ex)[:120]))
    except Exception as ex:
        log(u"FLAG Poly Haven models not reachable (%s)" % str(ex)[:120])
    for fp in sorted(glob.glob(os.path.join(PLANTS_LOCAL, "**", "*.fbx"), recursive=True)):
        stem = os.path.splitext(os.path.basename(fp))[0]
        g = group(stem.lower()) or ("shrub" if "nerium" in stem.lower() or "oleander" in stem.lower() else "shrub")
        dl = "/Game/Bergama/Veg/local_" + "".join(ch if ch.isalnum() else "_" for ch in stem)
        ms = dress_plant(import_meshes(fp, dl), os.path.dirname(fp), dl)
        G[g] += ms
        log(u"plant %s: local %s, %d mesh(es)" % (g, fp, len(ms)))
    _PLANTS.update(G)
    log(u"plants: %d grass, %d shrub, %d tree meshes" % (len(G["grass"]), len(G["shrub"]), len(G["tree"])))
    return _PLANTS


def surroundings(key, c, ext, lo, cam, look):
    """v1.18: ground plane, paved apron, plants round one building (UE cm)"""
    for a in actors("BGA_env"):
        EAS.destroy_actor(a)
    try:
        cat = _get(PH_API + "/assets?t=textures")
    except Exception:
        cat = None
    plane = EAL.load_asset("/Engine/BasicShapes/Plane")
    gmi = make_scan("MI_ENV_ground_125", ("grass",), "lawn", LAWN_TINT, cat, need_name=True,
                    exclude=("sand", "rock", "dirt", "mud", "snow", "path"))   # v1.25: a grass scan by name
    ami = make_scan("MI_ENV_apron", ("paving",), "lines", 0.5, cat)   # v1.41: darker paving (was service 0.4: a pale plate)
    g = mesh_actor(plane, (c.x, c.y, lo.z - 3.0), 0.0, (GROUND_M, GROUND_M, 1.0), collide=True)
    if g and gmi:
        g.get_component_by_class(unreal.StaticMeshComponent).set_material(0, gmi)
    ap = mesh_actor(plane, (c.x, c.y, lo.z - 1.5), 0.0,
                    ((2 * ext.x + 2 * APRON_M * 100) / 100.0, (2 * ext.y + 2 * APRON_M * 100) / 100.0, 1.0), collide=True)
    if ap and ami:
        ap.get_component_by_class(unreal.StaticMeshComponent).set_material(0, ami)
    P = plants()
    rnd = random.Random(sum(ord(ch) for ch in key))
    bx0, bx1 = c.x - ext.x - 150, c.x + ext.x + 150
    by0, by1 = c.y - ext.y - 150, c.y + ext.y + 150
    ax0, ax1 = c.x - ext.x - APRON_M * 100, c.x + ext.x + APRON_M * 100
    ay0, ay1 = c.y - ext.y - APRON_M * 100, c.y + ext.y + APRON_M * 100
    vx, vy = look[0] - cam[0], look[1] - cam[1]
    vd = math.hypot(vx, vy) or 1.0

    def in_box(x, y, x0, x1, y0, y1):
        return x0 <= x <= x1 and y0 <= y <= y1

    def view(x, y):                                       # (angle off the view axis deg, distance along it cm)
        px, py = x - cam[0], y - cam[1]
        d = math.hypot(px, py) or 1.0
        cs = max(-1.0, min(1.0, (px * vx + py * vy) / (d * vd)))
        return math.degrees(math.acos(cs)), d
    n = {"grass": 0, "shrub": 0, "tree": 0}

    HGT = {"grass": (40.0, 90.0), "shrub": (80.0, 180.0), "tree": (800.0, 1400.0)}   # v1.26: trees 8-14 m
    top = {"grass": 0.0, "shrub": 0.0, "tree": 0.0}   # v1.19: real heights, cm

    seen = {}

    def put(grp, x, y, smin, smax):
        if not P.get(grp):
            return
        ang, dist = view(x, y)                            # v1.20: clear zone in front of the V1 camera
        low = grp == "grass"                              # v1.22: grass stays under eye level: 3 m clear only
        if grp == "shrub" and ang < 30 and 0.55 * vd <= dist < vd + 1000:   # v1.26; v1.34: near foreground allowed
            return
        if (low and dist < 300) or (not low and (dist < CLEAR_M * 100 or (ang < 25 and dist < 1500))):
            return
        m = rnd.choice(P[grp])
        a = mesh_actor(m, (x, y, lo.z - 3.0), rnd.uniform(0, 360), (1.0, 1.0, 1.0))
        if not a:
            return
        try:                                              # v1.20: size of the placed actor (scale 1), cm
            hz = 2.0 * a.get_actor_bounds(False)[1].z
        except Exception:
            hz = 0.0
        nm = m.get_name()
        if nm not in seen:
            seen[nm] = hz
            log(u"plant %s (%s): native height %.0f cm" % (nm, grp, hz))
        s_ = rnd.uniform(*HGT[grp]) / hz if hz > 1.0 else rnd.uniform(smin, smax)
        if grp != "tree":                                 # v1.36: Poly Haven models are real size: cap the blow-up
            nl = nm.lower()
            cap = 1.5 if any(w in nl for w in ("dandelion", "celandine", "bermuda")) else (2.6 if "fern" in nl else 3.0)
            s_ = min(s_, cap * rnd.uniform(0.8, 1.0))
        a.set_actor_scale3d(unreal.Vector(s_, s_, s_))
        if grp == "tree":                                 # v1.33: root skirt into the ground
            a.set_actor_location(unreal.Vector(x, y, lo.z - 3.0 - TREE_SINK_CM), False, False)
        try:                                              # v1.21: the plant's edge, not its centre, stays clear
            bo, bx = a.get_actor_bounds(False)
            rad = max(bx.x, bx.y)
            ang2, d2 = view(bo.x, bo.y)
        except Exception:
            rad, ang2, d2 = 0.0, ang, dist
        if (low and d2 - rad < 300) or (not low and (d2 - rad < CLEAR_M * 100 or (ang2 < 25 and d2 - rad < 1500))):
            EAS.destroy_actor(a)
            return
        n[grp] += 1
        top[grp] = max(top[grp], s_ * hz)
    k = 0
    while n["grass"] < N_GRASS and k < N_GRASS * 6:      # half in the V1 foreground, half round the building
        k += 1
        if k % 10 < 7:                                    # v1.37: 70 % in the V1 foreground 3-25 m; v1.36: 60 %
            a_ = math.radians(rnd.uniform(-34, 34))
            r_ = 300 + 3300 * rnd.random() ** 1.5         # v1.41: 3-36 m (to the apron); v1.37: denser near the lens
            ca, sa = math.cos(a_), math.sin(a_)
            x = cam[0] + (vx * ca - vy * sa) / vd * r_
            y = cam[1] + (vx * sa + vy * ca) / vd * r_
        else:
            x, y = rnd.uniform(c.x - ext.x - 4000, c.x + ext.x + 4000), rnd.uniform(c.y - ext.y - 4000, c.y + ext.y + 4000)
        if in_box(x, y, ax0, ax1, ay0, ay1):
            continue
        for _ in range(4):                                # v1.34: clumps of 4
            put("grass", x + rnd.uniform(-60, 60), y + rnd.uniform(-60, 60), 0.9, 1.6)
    k = 0
    while n["shrub"] < N_SHRUB and k < N_SHRUB * 8:      # along the apron edge + V1 foreground sides
        k += 1
        if k % 3 == 0:
            a_ = math.radians(rnd.choice((-1, 1)) * rnd.uniform(14, 38))
            r_ = rnd.uniform(500, 2200)
            ca, sa = math.cos(a_), math.sin(a_)
            x = cam[0] + (vx * ca - vy * sa) / vd * r_
            y = cam[1] + (vx * sa + vy * ca) / vd * r_
        else:
            x, y = rnd.uniform(ax0 - 400, ax1 + 400), rnd.uniform(ay0 - 400, ay1 + 400)
        if in_box(x, y, ax0, ax1, ay0, ay1):
            continue
        put("shrub", x, y, 0.8, 1.5)
    k = 0
    if not P.get("tree") and P.get("shrub"):              # v1.24; v1.26: the largest shrub models
        def _h(m):
            try:
                return m.get_bounding_box().max.z - m.get_bounding_box().min.z
            except Exception:
                return 0.0
        P["tree"] = sorted(P["shrub"], key=_h, reverse=True)[:max(1, len(P["shrub"]) // 2)]
        log(u"FLAG no Poly Haven tree model: shrub models scaled to tree height")
    while n["tree"] < N_TREE and k < N_TREE * 20:        # beside / behind, never between camera and building
        k += 1
        if n["tree"] < 4:                                 # v1.25: framing trees at the frame edges
            a_ = math.radians((1 if n["tree"] % 2 else -1) * rnd.uniform(34, 40))   # v1.44 (was 33-38); v1.38: trunk outside the frame (35 mm
            r_ = rnd.uniform(2200, 3000)                  # v1.44: 22-30 m (was 16-24); half view 27 deg): only the canopy edge enters a top corner
            ca, sa = math.cos(a_), math.sin(a_)
            x = cam[0] + (vx * ca - vy * sa) / vd * r_
            y = cam[1] + (vx * sa + vy * ca) / vd * r_
        elif k % 5 < 3:                                   # v1.24: in the V1 frame, beside or behind the building
            a_ = math.radians(rnd.choice((-1, 1)) * rnd.uniform(10, 26))
            r_ = rnd.uniform(vd + 1200, vd + 5000)        # v1.37: behind the facade only (was vd-15 m .. 60 m)
            ca, sa = math.cos(a_), math.sin(a_)
            x = cam[0] + (vx * ca - vy * sa) / vd * r_
            y = cam[1] + (vx * sa + vy * ca) / vd * r_
        else:
            x = rnd.uniform(c.x - ext.x - 7000, c.x + ext.x + 7000)
            y = rnd.uniform(c.y - ext.y - 7000, c.y + ext.y + 7000)
        if in_box(x, y, ax0 - 300, ax1 + 300, ay0 - 300, ay1 + 300):
            continue
        ang, dist = view(x, y)
        if (dist < 2500 and not (n["tree"] < 4 and ang >= 30 and dist >= 1500)) or (ang < 31 and dist < vd + 1000 and not (n["tree"] < 4 and ang >= 30)):   # v1.42: nothing inside the frame in front of the facade (v1.24: 10 / 20 deg only)
            continue
        put("tree", x, y, 0.9, 1.3)
    log(u"surroundings %s: ground %s, apron %s, %d grass, %d shrubs, %d trees; tallest placed: grass %.1f m, "
        u"shrub %.1f m, tree %.1f m" % (key, "scan" if gmi else "plain", "scan" if ami else "plain", n["grass"],
                                       n["shrub"], n["tree"], top["grass"] / 100, top["shrub"] / 100, top["tree"] / 100))
    if not any(n.values()):
        log(u"FLAG surroundings %s: no plants placed (no plant models)" % key)


def core_parts(ds, key):
    """v1.45: the parts that make the building's box: water parts and parts whose centre lies more than CORE_M from
    the median part centre are left out (the N6 v104 FBX carries a river slab and a far neighbour building that
    made the box several times the building)"""
    info = []
    for a in ds:
        try:
            o_, e_ = a.get_actor_bounds(False)
        except Exception:
            continue
        ms_ = u" ".join(m.get_name().lower() for cc in a.get_components_by_class(unreal.StaticMeshComponent)
                        for m in cc.get_materials() if m)
        info.append((a, o_, e_, any(w in ms_ for w in ("water", "su -", "su_-"))))
    dry = [t for t in info if not t[3]] or info
    xs, ys = sorted(t[1].x for t in dry), sorted(t[1].y for t in dry)
    mx, my = xs[len(xs) // 2], ys[len(ys) // 2]
    keep = [t[0] for t in dry if math.hypot(t[1].x - mx, t[1].y - my) <= CORE_M * 100]
    if not keep:
        keep = [t[0] for t in dry]
    log(u"box %s: %d of %d parts (%d water parts, %d far parts left out of the framing box)" % (
        key, len(keep), len(info), sum(1 for t in info if t[3]), len(dry) - len(keep)))
    return keep


def building_jobs():
    """v1.7: per building one exterior V1 + one interior V2 in its own level"""
    out = []
    for key in BUILDINGS:
        fb = sorted(glob.glob(os.path.join(BLD_FBX, key, "*.fbx")))
        for alt in BLD_FBX_ALT:                           # v1.11: UE_<key>_*.fbx beside the pln copies
            if not fb:
                fb = sorted(glob.glob(os.path.join(alt, "UE_%s_*.fbx" % key)))
        if not fb:
            log(u"FLAG building %s: no FBX in %s: V1 / V2 skipped" % (key, os.path.join(BLD_FBX, key)))
            continue
        lv = "/Game/Bergama/B_" + key
        open_level(lv)
        ds = import_model(fb, os.path.join(BERGAMA_ROOT, "cached", "bergama_ue5", "import_%s.json" % key))
        for a_ in ds:                                     # v1.45 audit: every model part, its materials and size
            try:
                o_, e_ = a_.get_actor_bounds(False)
                ms_ = sorted(set(m.get_name() for cc in a_.get_components_by_class(unreal.StaticMeshComponent)
                                 for m in cc.get_materials() if m))
                log(u"part %s: %s, %.1f x %.1f x %.1f m" % (a_.get_actor_label(), u"/".join(ms_)[:160],
                                                           2 * e_.x / 100, 2 * e_.y / 100, 2 * e_.z / 100))
            except Exception as ex:
                log(u"FLAG part listing failed (%s)" % str(ex)[:100])
        make_traceable(ds)                                # v1.15
        hide_people(ds)                                   # v1.35
        pal = set_palette(ds)
        set_textures(ds, pal)
        c, ext = unreal.GameplayStatics.get_actor_array_bounds(core_parts(ds, key), False)   # v1.45: core only
        lo, hi = c - ext, c + ext
        log(u"building %s: %d actors, %.0f x %.0f x %.0f m" % (key, len(ds), 2 * ext.x / 100, 2 * ext.y / 100, 2 * ext.z / 100))
        light_rig(0.0, 0.0, BLD_Y_SIGN, lo.z / 100.0)
        for a_ in actors("BGA_cam") + actors("BGA_room"):
            EAS.destroy_actor(a_)

        def down(x, y, z0, z1):
            h = trace((x, y, z0), (x, y, z1))
            return h.z if h else None
        # v1.38: warm room lights on a GRID_M grid in every storey (a floor below within 3 m and a ceiling above within
        # 5 m of each test height): lit rooms read through the glazing in V1 and light V2 (drawing choice)
        nl, lz = 0, []
        nx_, ny_ = max(1, int(2 * ext.x / (GRID_M * 100))), max(1, int(2 * ext.y / (GRID_M * 100)))
        zz = lo.z + 150.0
        while zz < hi.z - 100 and nl < GRID_MAX:
            for ix in range(nx_):
                for iy in range(ny_):
                    if nl >= GRID_MAX:
                        break
                    x = lo.x + (ix + 0.5) * 2 * ext.x / nx_
                    y = lo.y + (iy + 0.5) * 2 * ext.y / ny_
                    fl = trace((x, y, zz), (x, y, zz - 300))
                    ce = trace((x, y, zz), (x, y, zz + 500))
                    if fl is None or ce is None or ce.z - fl.z < 240:
                        continue
                    pl = spawn(unreal.PointLight, (x, y, ce.z - 40), None, "BGA_room")
                    pc = pl.get_component_by_class(unreal.PointLightComponent)
                    pc.set_mobility(unreal.ComponentMobility.MOVABLE)
                    ssp(pc, intensity_units=unreal.LightUnits.LUMENS)
                    ssp(pc, intensity=GRID_LM)
                    ssp(pc, use_temperature=True)
                    ssp(pc, temperature=ROOM_K)
                    ssp(pc, attenuation_radius=900.0)
                    ssp(pc, source_radius=15.0)
                    nl += 1
                    lz.append(int(round((fl.z - lo.z) / 100.0)))   # v1.43: storey (m, rounded) per light
            zz += 350.0
        log(u"room grid %s: %d lights (%.0f lm, %.0f K, %.0f m grid), per floor level: %s" % (
            key, nl, GRID_LM, ROOM_K, GRID_M, u", ".join(u"%d m: %d" % (v, lz.count(v)) for v in sorted(set(lz)))))
        if nl == 0:
            log(u"FLAG room grid %s: no floor + ceiling pair found: no room lights" % key)
        # V1 exterior (v1.18): 3/4 view on the long facade, level camera at eye height
        # v1.43: V1 on the facade the evening sun lights (date + time unchanged): the long facade whose normal faces the
        # sun at least SUN_FACE_MIN (cos), else the facade facing it most; camera on the sun side along the facade
        _, (se_, sn_, su_) = evening_sun(FACADE_SUN_DEG)   # v1.45: facade choice from the evening sun in both looks
        tsun = (se_, sn_ * BLD_Y_SIGN)                             # toward the sun in UE x / y (light_rig: v = -this)
        tl = math.hypot(*tsun) or 1.0
        tsun = (tsun[0] / tl, tsun[1] / tl)
        fac = [((0.0, -BLD_Y_SIGN), (1.0, 0.0), ext.x, ext.y, u"south"), ((0.0, BLD_Y_SIGN), (1.0, 0.0), ext.x, ext.y, u"north"),
               ((-1.0, 0.0), (0.0, 1.0), ext.y, ext.x, u"west"), ((1.0, 0.0), (0.0, 1.0), ext.y, ext.x, u"east")]
        dot = lambda f: f[0][0] * tsun[0] + f[0][1] * tsun[1]
        longf = [f for f in fac if f[2] >= max(ext.x, ext.y) - 1.0 and dot(f) >= SUN_FACE_MIN]
        nrm, lax, Lh, Sh, fname = max(longf or fac, key=dot)
        sg = 1.0 if lax[0] * tsun[0] + lax[1] * tsun[1] >= 0 else -1.0   # camera toward the sun along the facade
        # v1.45 REWRITE of the V1 framing (v1.21-v1.44 placed the camera from facade length only, so a deep or tall
        # building ran out of the frame, e.g. the right end in v1.44): the camera looks at the bounding-box centre from
        # V1_ANG off the facade normal, and its distance is the smallest one at which all 8 bounding-box corners sit
        # inside V1_MARGIN of the half-frame both ways (binary search)
        an_ = math.radians(V1_ANG)
        ux_, uy_ = nrm[0] * math.cos(an_) + sg * lax[0] * math.sin(an_), nrm[1] * math.cos(an_) + sg * lax[1] * math.sin(an_)
        ez = lo.z + V1_CAM_M * 100
        tx_, ty_ = c.x, c.y
        tz = c.z + V1_AIM_DZ * ext.z                                # v1.45: aim a little under mid height
        W, H = PX_W, int(round(PX_W * ASPECT))
        hf_ = 18.0 / V1_LENS                                       # tan(half horizontal view), 36 mm sensor width
        vf_ = hf_ * H / W
        crn = [(x_, y_, z_) for x_ in (lo.x, hi.x) for y_ in (lo.y, hi.y) for z_ in (lo.z, hi.z)]

        def _fits(d):
            e = (tx_ + ux_ * d, ty_ + uy_ * d, ez)
            f = (tx_ - e[0], ty_ - e[1], tz - e[2])
            fl = math.sqrt(sum(q * q for q in f))
            f = tuple(q / fl for q in f)
            r = (f[1], -f[0], 0.0)                                 # f x up (z), horizontal
            rl = math.hypot(r[0], r[1]) or 1.0
            r = (r[0] / rl, r[1] / rl, 0.0)
            u = (r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0])
            for p in crn:
                v = (p[0] - e[0], p[1] - e[1], p[2] - e[2])
                zz_ = sum(a * b for a, b in zip(v, f))
                if zz_ <= 100.0:
                    return False
                if abs(sum(a * b for a, b in zip(v, r))) / zz_ > hf_ * V1_MARGIN or \
                        abs(sum(a * b for a, b in zip(v, u))) / zz_ > vf_ * V1_MARGIN:
                    return False
            return True
        dlo, dhi = 500.0, 60000.0
        if not _fits(dhi):
            log(u"FLAG V1 %s: the building does not fit even %.0f m out: framed at that distance" % (key, dhi / 100))
            dlo = dhi
        for _ in range(40):
            if dhi - dlo < 20.0:
                break
            mid = 0.5 * (dlo + dhi)
            if _fits(mid):
                dhi = mid
            else:
                dlo = mid
        D = dhi
        ex_, ey_ = tx_ + ux_ * D, ty_ + uy_ * D
        g = None
        log(u"V1 %s framing: %.0f deg off the facade normal, %.1f m from the box centre, all 8 box corners inside %.0f %% "
            u"of the half-frame (box %.0f x %.0f x %.0f m)" % (key, V1_ANG, D / 100, V1_MARGIN * 100,
                                                              2 * ext.x / 100, 2 * ext.y / 100, 2 * ext.z / 100))
        vdx, vdy = tx_ - ex_, ty_ - ey_
        offs = math.degrees(math.acos(max(-1.0, min(1.0, -(vdx * tsun[0] + vdy * tsun[1]) / (math.hypot(vdx, vdy) or 1.0)))))
        log(u"V1 %s: %s facade (sun-facing cos %.2f; %s), camera %.0f deg off the down-sun direction" % (
            key, fname, dot((nrm, lax, Lh, Sh, fname)), u"long facade" if longf else u"no long facade faces the sun",
            offs))
        surroundings(key, c, ext, lo, (ex_, ey_), (tx_, ty_))      # v1.18

        def cam_at(nm, a, b, lens, manual=False, interior=False):
            rot = unreal.MathLibrary.make_rot_from_x(unreal.Vector(b[0] - a[0], b[1] - a[1], b[2] - a[2]))
            cam = spawn(unreal.CineCameraActor, a, rot, "BGA_cam")
            cam.set_actor_label(u"BGA_" + nm)
            cc = cam.get_cine_camera_component()
            fbk = cc.get_editor_property("filmback")
            sp(fbk, sensor_width=36.0, sensor_height=36.0 * H / W)
            ssp(cc, filmback=fbk)
            ssp(cc, current_focal_length=lens)
            fs = cc.get_editor_property("focus_settings")
            sp(fs, focus_method=unreal.CameraFocusMethod.DISABLE)
            ssp(cc, focus_settings=fs)
            if interior:                                  # v1.22: darker, focused highlights (Aras 21:11 UTC)
                pps = cc.get_editor_property("post_process_settings")
                for k, val in (("auto_exposure_bias", EXPOSURE_BIAS - INT_EV_DROP), ("bloom_intensity", 0.3),
                               ("bloom_threshold", 4.0), ("bloom_size_scale", 1.0), ("lens_flare_intensity", 0.0)):   # v1.35
                    try:
                        pps.set_editor_property("override_" + k, True)
                        pps.set_editor_property(k, val)
                    except Exception as ex:
                        log(u"FLAG camera %s post %s not set (%s)" % (nm, k, ex))
                ssp(cc, post_process_settings=pps)
                ssp(cc, post_process_blend_weight=1.0)
                log(u"camera %s: exposure bias %+.1f, bloom 0.3 (threshold 4, size 1)" % (nm, EXPOSURE_BIAS - INT_EV_DROP))
                try:                                      # v1.23: shallow depth of field, near seams soft
                    fd = min(math.dist(a, b), V2_FOCUS_MAX_M * 100)
                    fs3 = cc.get_editor_property("focus_settings")
                    sp(fs3, focus_method=unreal.CameraFocusMethod.MANUAL)
                    sp(fs3, manual_focus_distance=fd)
                    ssp(cc, focus_settings=fs3)
                    ssp(cc, current_aperture=V2_FSTOP)
                    log(u"camera %s: focus %.1f m, f/%.1f" % (nm, fd / 100, V2_FSTOP))
                except Exception as ex:
                    log(u"FLAG camera %s depth of field not set (%s)" % (nm, ex))
            if manual:                                    # v1.22: focus on the facade
                try:
                    fs2 = cc.get_editor_property("focus_settings")
                    sp(fs2, focus_method=unreal.CameraFocusMethod.DISABLE)   # v1.34: V1 all sharp (Aras "out of focus")
                    ssp(cc, focus_settings=fs2)
                except Exception as ex:
                    log(u"FLAG camera %s focus not set (%s)" % (nm, ex))
            if manual:                                    # v1.20: fixed exposure for the exterior
                shut = (2.0 ** EXT_EV100) / (EXT_FSTOP ** 2) * (EXT_ISO / 100.0)    # 1/s: EV100 = log2(N^2 / t)
                ssp(cc, current_aperture=EXT_FSTOP)
                pps = cc.get_editor_property("post_process_settings")
                for k, val in (("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL),
                               ("auto_exposure_apply_physical_camera_exposure", True), ("camera_iso", EXT_ISO),
                               ("camera_shutter_speed", shut), ("depth_of_field_fstop", EXT_FSTOP),
                               ("auto_exposure_bias", 0.0)):
                    try:
                        pps.set_editor_property("override_" + k, True)
                        pps.set_editor_property(k, val)
                    except Exception as ex:
                        log(u"FLAG camera %s exposure %s not set (%s)" % (nm, k, ex))
                ssp(cc, post_process_settings=pps)
                ssp(cc, post_process_blend_weight=1.0)
                log(u"camera %s: manual exposure EV100 %.1f (ISO %.0f, f/%.1f, 1/%.0f s)" % (
                    nm, EXT_EV100, EXT_ISO, EXT_FSTOP, shut))
            return cam
        dst = (os.path.join(BLD_OUT, key), os.path.join(BLD_BOARD, key))
        out.append((u"V1", make_seq(u"B_%s_V1" % key, cam_at(u"B_%s_V1" % key, (ex_, ey_, ez), (tx_, ty_, tz), V1_LENS, True)),
                    W, H, lv, dst, key))
        log(u"view %s V1: 3/4 on the long facade, %.0f m out, eye %.1f m, tilted to mid height, %.0f mm, %d x %d px" % (
            key, D / 100, V1_CAM_M, V1_LENS, W, H))
        # V2 interior: inside spots on the ground floor
        spots = []
        for ix in range(BLD_GRID):
            for iy in range(BLD_GRID):
                x = lo.x + (0.1 + 0.8 * ix / (BLD_GRID - 1)) * 2 * ext.x
                y = lo.y + (0.1 + 0.8 * iy / (BLD_GRID - 1)) * 2 * ext.y
                f = down(x, y, lo.z + 250, lo.z - 200)                # floor within 2.5 m over the model bottom
                if f is None:
                    continue
                z = f + EYE_M * 100
                ceil = trace((x, y, z), (x, y, z + 500))           # v1.19: a real ceiling within 5 m
                if ceil is None or ceil.z - f < 260:              # v1.22: room height >= 2.6 m (not under a low slope)
                    continue
                walls, best, ds_ = 0, (0.0, None), []
                for ang in range(0, 360, 22):                      # v1.19: 16+ rays, walls within 15 m
                    r = math.radians(ang)
                    far = (x + math.cos(r) * 1500, y + math.sin(r) * 1500, z)
                    h = trace((x, y, z), far)
                    if not h:
                        continue
                    dd = math.hypot(h.x - x, h.y - y)
                    walls += 1
                    ds_.append(dd)
                    if dd > best[0]:
                        best = (dd, r)
                if walls >= 15 and best[0] >= 400 and min(ds_) >= 200:   # v1.22: >= 2 m clear all round
                    spots.append((sum(ds_) / len(ds_), x, y, z, best[1], ceil.z, best[0]))   # v1.22: most open room
        if not spots:
            log(u"FLAG %s V2: no inside spot found (ceiling + walls round on the ground floor): interior left out" % key)
            continue
        spots.sort(reverse=True)
        _, x, y, z, r, cz, dd = spots[0]
        look = (x + math.cos(r) * dd, y + math.sin(r) * dd, z - 20)
        out.append((u"V2", make_seq(u"B_%s_V2" % key, cam_at(u"B_%s_V2" % key, (x, y, z), look, BLD_INT_LENS, interior=True)),
                    W, H, lv, dst, key))
        for _, sx, sy_, sz, _, scz, _ in spots[:ROOM_MAX]:   # v1.36 (was 12)
            pl = spawn(unreal.PointLight, (sx, sy_, scz - 40), None, "BGA_room")
            pc = pl.get_component_by_class(unreal.PointLightComponent)
            pc.set_mobility(unreal.ComponentMobility.MOVABLE)
            ssp(pc, intensity_units=unreal.LightUnits.LUMENS)
            ssp(pc, intensity=ROOM_LM)
            ssp(pc, use_temperature=True)
            ssp(pc, temperature=ROOM_K)
            ssp(pc, attenuation_radius=1200.0)
        log(u"view %s V2: interior, %d inside spots, camera at the one with %.0f m clear view, %.0f mm, %d room lights" % (
            key, len(spots), dd / 100, BLD_INT_LENS, min(ROOM_MAX, len(spots))))
        LES.save_current_level()
    return out


def main():
    t0 = time.time()
    log(u"UE %s, Python script %s" % (unreal.SystemLibrary.get_engine_version(), VERSION))
    src = next((p for p in LINKS_JSON if os.path.isfile(p)), None)       # v1.6: the master's origin first
    o = None
    if src:
        with open(src, encoding="utf-8") as f:
            o = json.load(f).get("origin")
    if not o and os.path.isfile(ACB_JSON):
        src = ACB_JSON
        with open(ACB_JSON, encoding="utf-8") as f:
            o = json.load(f).get("origin")
    if not o:
        raise RuntimeError(u"no origin: master_links.json and acbuild.json both missing")
    ox, oy = float(o[0]), float(o[1])
    log(u"Archicad origin = survey (%.3f, %.3f) from %s" % (ox, oy, src))
    jobs = []
    if site_sources():                                    # v1.7: site renders only with site FBX files
        jobs += site_jobs(ox, oy)
    else:
        log(u"site: no FBX in cached/bergama_ue5/fbx: site renders skipped")
    jobs += building_jobs()                               # v1.7
    if not jobs:
        raise RuntimeError(u"nothing to render: no site FBX and no building FBX (cached/bergama_ue5/fbx_buildings/<n6|hub>/)")
    rt = unreal.SystemLibrary.get_console_variable_int_value("r.RayTracing")
    path = rt == 1
    if not path:
        log(u"FLAG ray tracing is off in this project (Project Settings > Rendering > Support Hardware Ray Tracing "
            u"+ Path Tracing, restart): rendered with Lumen instead of the Path Tracer")
    MQ = unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
    q = MQ.get_queue()
    q.delete_all_jobs()
    os.makedirs(OUT_DIR, exist_ok=True)
    for name, cam, W, H, lv, od, key in jobs:
        sname = name if key is None else u"B_%s_%s" % (key, name)          # v1.7: unique sequence per building view
        seq = cam                                         # v1.16: already a Level Sequence
        j = q.allocate_new_job(unreal.MoviePipelineExecutorJob)
        sp(j, job_name=sname, sequence=unreal.SoftObjectPath(seq.get_path_name()),
           map=unreal.SoftObjectPath(lv + "." + lv.split("/")[-1]))
        cf = j.get_configuration()
        o = cf.find_or_add_setting_by_class(unreal.MoviePipelineOutputSetting)
        sp(o, output_directory=unreal.DirectoryPath(OUT_DIR), file_name_format="{sequence_name}.{frame_number}",
           output_resolution=unreal.IntPoint(W, H), override_existing_output=True)
        cf.find_or_add_setting_by_class(unreal.MoviePipelineDeferredPass_PathTracer if path
                                        else unreal.MoviePipelineDeferredPassBase)
        cf.find_or_add_setting_by_class(unreal.MoviePipelineImageSequenceOutput_PNG)
        aa = cf.find_or_add_setting_by_class(unreal.MoviePipelineAntiAliasingSetting)
        ssp(aa, override_anti_aliasing=True, anti_aliasing_method=unreal.AntiAliasingMethod.AAM_NONE,
           spatial_sample_count=SPP if path else 1, temporal_sample_count=1 if path else 16,
           engine_warm_up_count=WARMUP, render_warm_up_count=WARMUP)
        cv = cf.find_or_add_setting_by_class(unreal.MoviePipelineConsoleVariableSetting)
        for k_, v_ in (("r.MotionBlurQuality", 0), ("r.DepthOfFieldQuality", 0), ("r.Lumen.HardwareRayTracing", 1), ("r.ScreenPercentage", 100)):
            cv.add_or_update_console_variable(k_, v_)
    log(u"queue: %d views, %s, %s samples, %.0f s to set up" % (
        len(jobs), "Path Tracer" if path else "Lumen", SPP if path else 16, time.time() - t0))
    flush()

    def done(ex_, ok):
        for name, cam, W, H, lv, od, key in jobs:
            sname = name if key is None else u"B_%s_%s" % (key, name)
            fs_ = sorted(glob.glob(os.path.join(OUT_DIR, sname + ".*.png")), key=os.path.getmtime)
            if not fs_:
                log(u"FLAG %s: no picture written" % sname)
                continue
            if key is None:
                dst = os.path.join(OUT_DIR, name + ".png")
                shutil.move(fs_[-1], dst)
            else:                                         # v1.7: building V1 / V2 -> personal_boards + board input
                for d_ in od:
                    os.makedirs(d_, exist_ok=True)
                dst = os.path.join(od[0], name + ".png")
                shutil.move(fs_[-1], dst)
                shutil.copy2(dst, os.path.join(od[1], name + ".png"))
            log(u"render %s: %d x %d px -> %s" % (sname, W, H, dst))
            if REPLACE_INTERIM:
                shutil.copy2(dst, os.path.join(PERSP_DIR, name + ".png"))
        log(u"done (%s): %.1f min" % ("ok" if ok else "FLAG the queue reported a failure", (time.time() - t0) / 60))
        flush()
    global _EXECUTOR
    _EXECUTOR = MQ.render_queue_with_executor(unreal.MoviePipelinePIEExecutor)
    _EXECUTOR.on_executor_finished_delegate.add_callable_unique(done)


_EXECUTOR = None
try:
    main()
except Exception as ex:
    log(u"FLAG stopped: %s: %s" % (type(ex).__name__, ex))
    flush()
    raise
