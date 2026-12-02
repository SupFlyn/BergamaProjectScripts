# Archicad model: Aras's feedback tracker

One list for every piece of feedback. It lives on GitHub (kit/notes/archicad_feedback_tracker.md), so every change to it is kept in the file's git history. It is updated after every build and check.

**Current model:** script v2.18aa on main (1 Dec 2026, building; briefly named v2.19); last built v2.18 (main 43874ba), built 30 Nov 2026 on the LAPTOP into copies (proposal from v2.18b, context and master from v2.17): `Project Files\archicad\Bergama_AC_v2.18.pln` (master 77,801 el, 531.4 MB, 3D OK) + `_proposal` (34,574 el) + `_context` (43,155 el). Handover: kit/notes/archicad_handover_2026-12-01.md. Before: v2.17 (from empty, 30 Nov 12:42 UTC).

Each item shows when it first surfaced (the file it was seen on), the version Claude measured it fixed in, and Aras's confirmation. The **Fix history** section below says what each try changed and what it did to the problem.

**Solved needs both of us.** Claude marks an item "Claude OK" with the version and file it was measured on; it becomes SOLVED only when Aras also confirms it on that file (his column gets the version and date). Until then it is "WAITING FOR ARAS". If Aras rejects it, the item goes back to FAILED with one more try counted.

Status: SOLVED (both confirmed) · WAITING FOR ARAS (Claude measured it fixed) · PARTLY (better, not zero) · FAILED (tried, not fixed) · NOT YET (not attempted) · UNVERIFIED (attempted, not measured yet) · RULE (a standing rule, not a defect) · CLOSED (decided otherwise) · DEFERRED (Aras's call later)
Tries = AcBuild versions that tried it. Evidence = Desktop check logs in logs\.

## 1 Dec 2026 v2.18 QA -> v2.18aa (Aras 30 Nov 21:54 UTC "Fix everything without waiting on my input"; 22:18 UTC "go with aa naming when i am not reviewing 3D": lettered, first named v2.19)

v2.18 QA (laptop, read-only, 30 Nov 21:05-21:28 UTC): logs\qa_v2_18_2026-12-01.txt, 20 views https://claude.ai/artifact/Hrw7SH8SevUWD684hgPa3X. Causes (JOB 80): logs\causes_v2_18_2026-12-01.txt.

| # | Found by | Problem | Cause (JOB 80) | Fix (v2.18aa) | Status |
|---|---|---|---|---|---|
| Q1 | QA 5b/5c | near-vertical sand banks at 5936 / 6105 | invert 4-5 m under the street (section thalwegs), outline 20-24 m wide: the U bank held to 65 % of the half-width | RB_QUAY: stone quay wall + 1.10 m parapet on his outline where the 1 : 3 bank does not fit; berm at the wall foot | UNVERIFIED (build) |
| Q2 | QA e | canopy 10.5 m over the low side at 29990.3,32253.8 | one roof over a 5.6 m ground fall, 8 deg limit lifts the low side | CAN_STEP: level parts per 1.5 m ground band, each umbrella whole | UNVERIFIED (build) |
| Q3 | QA e | Y fork 2.07 m at 29793.9,32300.8 | column base 3.0 m under the built bed: land reed dig on top of the bed | column in his river stands on SEAT_GZ (built bed) | UNVERIFIED (build) |
| Q4 | QA 5a/5c/5d | grey pieces floating (proposal file alone) | 19 survey kerbs/walls + 10 balcony stacks whose ground is in the context file (50 m ground tiles go by their middle); fine in the master | balconies + railings follow their house's file (_wh); kerbs: view artefact of the proposal file alone | PARTLY |
| Q5 | QA 5c | road overhangs the cut terrain | covers cut at the working-area border, ground tiles by middle: overhang only in the proposal file alone (0 m2 outside both files) | none (master correct) | RULE |
| Q6 | v2.18 log FLAG | ground deviation 1.135 m, 8 tiles, place unknown | a grid-fit check before control points (the built ground then passes through those survey points) | the log lists the tiles with their middles | Claude OK (code) |
| Q7 | QA 1 | amphitheatre stage block +3.54 m, wedge wall | top strip slab at ground level with its face down to the dug stage; ramp guard walls 1.10 m (Md. 38) | not changed yet: to judge in 3D | OPEN |
| Q8 | QA i | 6 raised greens with no stair | his "master" green pieces on 31-113 % bank slopes beside the 5936 channel | re-measure after RB_QUAY changes that bank | OPEN |
| Q9 | QA i | 22 stalls sunk | Aras 27 Nov 18:24 UTC card "Keep all, set into the ground" | none (his choice) | RULE |
| Q10 | QA T8 | 3.6-5.6 m dip at 30407.7,31610.0 | his water paint (su_texture/duzenlenmis) + water stairs + yosun reed dig to the river water (REED_TO_BED, his 30 Nov 11:44 ask) | none (his water there) | RULE |
| Q11 | QA b, d | 13 stair corners, 19 m2 survey street | 13 at listed meshes/slabs/ponds; 3 road mesh edges at the border | not changed | OPEN |
| Q12 | QA e | kanopi line up to 6 m past the modules | 17 strips each <= 2 m wide (Hausdorff), whole 6 m modules only | none (rule: whole modules) | RULE |

## 30 Nov 2026 v2.17 review -> v2.18 (Aras 13:17-21:03 UTC; handover kit/notes/archicad_handover_2026-12-01.md)

Built on the LAPTOP 30 Nov: `Bergama_AC_v2.18.pln` (master 77,801 el, 3D OK) + `_proposal` (34,574 el) + `_context` (43,155 el). QA dump + 3D screenshots NOT yet done at handover; Aras has not seen v2.18.

| # | Found by | Problem | Fix (v2.18) | Measured after | Status |
|---|---|---|---|---|---|
| R1 | Aras 13:17 "dont have this higher bumps in the middle of the river" | mid-river mounds | RB_ISLAND_NOT_BANK, RB_SEAM (0 found each); RB_CANAL | JOB 77: what is left = canal bank slopes beside an off-centre centreline | UNVERIFIED (3D) |
| R2 | Aras 13:18-13:20 "make it like a canal", "dont make it total U dont make it total V" | river cross-section shape | RB_CANAL: level bottom >= 35 % width, straight-ish banks, smoothed width | built | UNVERIFIED (3D) |
| R3 | Aras 13:20 "roads gets cutted off ... context missing" | roads cut / context missing | greenary cause disproved (his B19 paints green over 51 % of circulation); MP_BIG_ON keeps his 105,328 m2 circulation ring | v2.17 circulation 60 % built | UNVERIFIED (QA) |
| R4 | Aras 13:22 "canopies ... you constructed slabs instead of proper canopies" | 8 of 17 canopies lost | _with_folds ring split; then CAN_MODULAR | 9 -> 17 -> 20 canopies | UNVERIFIED (3D) |
| R5 | Aras 13:24 raised green, no way in, spikes | entrances | not fixed (cause: 5936 pinch, handover 3.2 a/b) | 6 greens 1.4-2.9 m, spikes to 7 m | NOT YET |
| R6 | Aras 13:24 "fix this enterance to amphitheathre ... slope is doable ... much more into detail" | amphitheatre access | AMPHI_RAMP 1:12 two lanes, landings, walls, stage + walkway | 96.4 m path, 2.70 m drop | UNVERIFIED (3D) |
| R7 | Aras 13:26-13:27 "the hardground there is failed of construction" | bare paving at the crop field / amphitheatre | MP_BIG_ON | 13,458 + 9,346 m2 bare in v2.17 | UNVERIFIED (QA) |
| R8 | Aras 16:26 "all these street doesnt exists in masterplan" | survey streets in his working area | TOWN_OUT_OF_WORK | 46 street rings cut | UNVERIFIED (QA) |
| R9 | Aras 13:28 "bridges have these problems for few fixes now" (REPEAT) | sloped deck end dives into the river bed | BR_LAND: end lands on the bank, deck carried on (new method) | 2 decks carried on, longest 2.50 m | UNVERIFIED (3D) |
| R10 | Aras 15:50-15:51 modular canopies with architectural rules | canopy system | CAN_MODULAR (kit/notes/canopy_rules_2026-11-30.md) | 11 grids, 490 modules, 39 umbrellas, 123 Y columns, 5 rooms | UNVERIFIED (3D) |
| R11 | Aras 19:58 "make canopies more intresting" (card: wave + module mix) | canopy look | CAN_LIVELY | 82 skylights, 69 timber, 30 planted | UNVERIFIED (3D) |
| R12 | laptop 22:52 | new script with same VERSION not rebuilt | script bytes in the build signature (PR #832) | - | Claude OK (code) |
| R13 | laptop 23:31 | build_next took a _STOPPED copy as master | bare version names only (PR #834; laptop copy not synced) | - | Claude OK (code) |
| R14 | v2.17 dump | 22 stalls sunk up to 1.15 m | none (_stand = lowest ground) | - | NOT YET |
| R15 | v2.18 log | ground deviation 1.135 m, 8 tiles (v2.17 0.523) | place NOT KNOWN | - | NOT YET |

## 30 Nov 2026 night (own fixes on the B19 masterplan, laptop builds; Aras 01:44 UTC "revise the model troughout all night and fix everything withour waiting on my input")

| # | Found by | Problem | Fix (version) | Measured after | Status |
|---|---|---|---|---|---|
| N1 | his card 29 Nov 23:57 | terrace tops along a rising paving | sloped top strips (bd) | bare back-edge samples 206 -> 5 | Claude OK (bd), Aras pending |
| N2 | laptop check, bd | his hrdscape picture built twice over his drawn rings | traced copies skipped (bd) | 240,205 m2 copy left out | Claude OK (bd) |
| N3 | Aras 29 Nov 11:34 "just the slabs of the buildings" | his slabs / rows / strips cut the ground and river bed by SEO | SEO only for building slabs (be); river bed shaped under his pieces (bf) | SEO links 406 -> 314; slab/mesh -> terrain and -> river bed 0 | Claude OK (bf) |
| N4 | sweep, bd | bike band edge jogs | leftovers split at the band edge (be); no fillet at AcBuild's hole cuts (bj) | jogs over 0.10 m 12 -> 6 -> 1 (0.442 m at 1028.19,-1206.32 left) | PARTLY |
| N5 | #20 / #21 | walls between river and promenade | measured (JOB 46/48): they hold the promenade 0.5-2.5 m over the dug river bed, 1.3-3.3 m over the water | 51-54 walls stay (real drops, #23) | RULE |
| N6 | JOB 49 | 9 old season water bodies (flat 43.6-43.8 m) up to 4.5 m over the lower banks; 3 copies | deletes on the hidden layers (bh: the layers shown while deleting, the answer read) | 3 bodies per season, strays and copies gone | Claude OK (bh) |
| N7 | JOB 49 D / 51 C | river bed over his slabs and covers (up to 1.79 m) | bed held under their tops (bg), bed edge on the survey (bj) | max 1.79 -> 0.38 m; left: 2 rows of the 30840,31121 terrace (+0.38, +0.32), 1 stair (+0.13), 1 row (+0.06) | PARTLY |
| N8 | JOB 51 B | winter water 0.7-3.3 m over the bank, 862 m | thalweg on the real ground, never rising downstream (bi) | 862 -> 496 m, now 0.3-0.8 m over flat banks (one season depth); worst beside the 30271,31830 terrace (+0.93): is flooding there wanted? | PARTLY, ask Aras |
| N9 | JOB 50 | 117 section people on their hidden layer piled up (copies) | all hidden layers shown while deleting (bi) | 112 people, 0 copies | Claude OK (bi) |
| N10 | river faces 0.1-0.5 m | faces along the river | (bi, bj) | 1,839 -> 1,609 m | PARTLY |
| N11 | shallow terraces | 2.0 m step at 112.11,-187.24 (paving / band 2 m over) | card default: keep; he widens them in the drawing | unchanged | DEFERRED (Aras) |

## 29 Nov 2026

| # | Time UTC | Your words (short) | First seen | Tries (versions) | Claude | Fixed in (Claude) | Aras | Status | Evidence / what is left |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 06:58 | green/terrain at relative zero, bike +5 cm, paving same as bike, round buildings +7-8 cm | 29 Nov, on v2.16au | 1 (av) | OK on v2.16ay | v2.16av | — | WAITING FOR ARAS | check_v2_16ay: 0 / +0.05 / +0.075 m against the green |
| 2 | 06:47 | remove these walls (round the stepped terraces) | 29 Nov, on v2.16au | 3 (av, aw, ax) | not fixed | — | — | PARTLY | walls within 1 m in front: 72 (au) -> 22 (aw) -> 2 (ax, ay): bank 1, retaining 1 |
| 3 | 07:08-07:09 | connected terraces on one height; every terrace lands in the river | 29 Nov, on v2.16au | 3 (av, aw, ax) | not fixed | — | — | FAILED (2x after av) | ay: 4 reach the water; 30272.00,31825.83 stops 0.441 m above; 3 pieces with no bed within 1 m |
| 4 | 08:52 | make the terrace 1 m short of the river outline go into the river | 29 Nov, on v2.16au | 2 (ax, ay) | not fixed | — | — | FAILED 2x | cause found: the piece already touches the river, the rule only closed outside gaps; rows laid along the long sides; ground pinned at survey on free edges |
| 5 | 07:08 | don't use stair finish | 29 Nov, on v2.16au | 2 (av, aw) | OK on v2.16ay | v2.16aw | — | WAITING FOR ARAS | all 17 stairs one 3D body (aw, ax, ay) |
| 6 | 07:08 | stairs run over the rows correctly | 29 Nov, on v2.16au | 2 (av, aw) | not fixed | — | — | PARTLY | 14 of 17 match every row; worst 0.45 m |
| 7 | 06:48 | courts (basketball turned) | 29 Nov, on v2.16au | 1 (av) | not fixed | — | — | UNVERIFIED | the sweep will measure it |
| 8 | 06:50-06:59 | fix the jagged edges everywhere | 29 Nov, on v2.16au | 1 (av) | not fixed | — | — | UNVERIFIED | in the whole-file join sweep |
| 9 | 07:14 | smooth turns with fillet | 29 Nov, on v2.16au | 1 (av) | not fixed | — | — | UNVERIFIED | in the whole-file join sweep |
| 10 | 06:51 / 06:57 | bike path must win over the painted pieces | 29 Nov, on v2.16au | 1 (av) | not fixed | — | — | FAILED | aw: the old gap line is still paving for 40.1 m, plus 14.0 m over the river (crossing waits on your card) |
| 11 | 06:49 | the hill (survey spikes) | 29 Nov, on v2.16au | 1 (av) | not fixed | — | — | UNVERIFIED by you | aw: terrain at the old peak 72.526 m (was 74.089 m) |
| 12 | 06:53-07:10 | river U-shaped, falling, reed water = river | 29 Nov, on v2.16au | 2 (av, aw) | not fixed | — | — | PARTLY | water falls all the way; berm not level (median spread 0.26 m, max 3.40 m); dry bed 24,816 m² not reduced |
| 13 | 07:03 | canopies planted on the ground, no slab | 29 Nov, on v2.16au | 4 (av, aw, ax, ay) | not fixed | — | — | PARTLY | 1 of 31 piers wrong: 65BE97CD 0.560 m under the ground (unchanged in ax, ay) |
| 14 | 07:12 | a bridge on a slope = a sloped road | 29 Nov, on v2.16au | 2 (av, aw) | not fixed | — | — | PARTLY | 2 decks sloped, ends meet the covers (+0.007 / -0.001 m); the flat bridge: see #24 |
| 15 | 07:04-07:05 | smooth out rough terrain areas | 29 Nov, on v2.16au | 2 (av, aw) | not fixed | — | — | PARTLY | your spot: ground 0 bumps, but 8 bumps over 0.10 m on the paving built over it |
| 16 | 07:00-07:11 | green under your paving / gaps | 29 Nov, on v2.16au | 2 (av, aw) | — | — | — | CLOSED | 08:45 card: stays as your SVG paints it; you fix the drawing |
| 17 | 11:03 | season water layers hidden | 29 Nov, on v2.16au | - | — | — | — | RULE | on purpose: layer combinations switch the seasons |
| 18 | 11:13 | change approach if failing a few times | 29 Nov, on v2.16au | - | — | — | — | RULE | applied: cause probes before fixes (JOB 26, 27) |
| 19 | 11:25 | no height difference between shore and road | 29 Nov, on v2.16ay | 0 | not fixed | — | — | NOT YET | being measured; first cause found: ground kept at survey height on free paving edges |
| 20 | 11:25 | no walls between river and promenade, flush | 29 Nov, on v2.16ay | 3 (az, bb, bc) | not fixed | — | — | PARTLY | walls over the promenade 86 (ax) -> 53 (ba, bb, bc), max 3.50 -> 2.60 m |
| 21 | 11:29 | 10-50 cm differences road/river -> flush | 29 Nov, on v2.16ay | 2 (az, bb) | not fixed | — | — | PARTLY | shore graded (8,577 points in bc); river faces 0.1-0.5 m: 1,974.5 (ba) -> 1,958.5 (bb) -> 2,146.5 m (bc); over 1 m 81.5 -> 86.5 -> 107.0 m (being traced, JOB 36) |
| 22 | 11:30 | smooth out the merging place | 29 Nov, on v2.16ay | 2 (az, bb) | not fixed | — | — | PARTLY | ba dug a 3-4 m pit behind a paving; bb grades only straight between cover and river: largest cut 4.41 -> 1.30 m; bc: 5 new cuts of 1.17 m near the terrace at -29,29 (being traced) |
| 23 | 11:31 | big real drops (bridge over river) stay | 29 Nov, on v2.16ay | - | — | — | — | RULE | drops over 1.0 m kept; 0.5-1.0 m listed for you to decide |
| 24 | 11:31 | fix the look; make that bridge sloped, its ends meet at different heights | 29 Nov, on v2.16ay | 0 | OK on v2.16bc (if 13283684 is the bridge you meant) | — | — | WAITING FOR ARAS | bridge 13283684 is sloped; deck top meets the surface beyond within 0.01 m at both ends (bb, bc; the earlier "1 m under" was a misread of the deck bottom) |
| 25 | 11:32 | fix the merging of two road (bike) segments | 29 Nov, on v2.16ay | 2 (az, bc) | not fixed | — | — | PARTLY | bike jogs 17 (ax) -> 18 (ba, bb) -> 7 (bc), worst 0.87 -> 0.42 m; cause (JOB 34): leftovers given to the bike band, now to the piece beside it |
| 26 | 11:32 | fix it all around the file, a proper general fix | 29 Nov, on v2.16ay | - | — | — | — | RULE | every fix as one general rule |
| 27 | 11:33 | check edge-to-edge merging of every item in the whole file | 29 Nov, on v2.16ay | 3 (az, ba, bc) | not fixed | — | — | PARTLY | gaps 2,425 pairs / 34.47 m2 (ax) -> 2,155 / 25.81 (ba, bb) -> 2,209 / 25.03 (bc); spike tips 1,014 -> 1,078 -> 1,080 -> 1,035; the 2.27 m2 street needle gone in bc |
| 28 | 11:34 | slab-terrain solid operations allowed in the proposal file, only building slabs | 29 Nov, on v2.16ay | 0 | not fixed | — | — | NOT YET | current links being counted |
| 29 | 11:35 | terrace top meets the paving behind, surface to surface | 29 Nov, on v2.16ay | 3 (az, bb, bc) | not fixed | — | — | PARTLY | bc: all 7 terraces on the rule (4 had missed it until bc); top minus paving behind: -561,711 -0.15; -29,29 -0.07; -381,476 -0.19; 1000,-1012 -0.55; 108,-188 -1.82 (its sides against the bridge / street); -450,469 and 547,-682 no paving sample behind |
| 30 | 11:36 | terrace: ground strip behind, open rows, ragged row ends; fix everywhere | 29 Nov, on v2.16ay | 3 (az, bb, bc) | not fixed | — | — | PARTLY | open undersides 0; thin row parts moved up / down (bc 9 / 37 / 13); bare back-edge samples 414 (ba) -> 365 (bb) -> 206 (bc) |
| 31 | 11:36 | new masterplan coming: fixes must apply automatically | 29 Nov, on v2.16ay | - | — | — | — | RULE | sweep tool + general rules |
| 32 | 11:38 | the older fixes too | 29 Nov, on v2.16ay | - | — | — | — | RULE | the sweep re-checks every fix in this list |
| 33 | 11:40 | keep this list | 29 Nov, on v2.16ay | - | — | — | — | RULE | this file, updated after every build and check |
| 34 | 08:52 | the other two (far) terraces | 29 Nov, on v2.16au | - | — | — | — | DEFERRED | your call later |
| 35 | 07:08 | touching terraces share one top and one lowest level | 29 Nov, on v2.16au | 1 (av) | not fixed | — | — | UNVERIFIED | ay: 217 touching row pairs differ, all by whole 0.45 m rows (229 in av) |
| 36 | own (aw) | canopy planter running into the river bed | Claude's check | 1 (aw) | OK on v2.16ay | v2.16aw | — | WAITING FOR ARAS | left out in aw; none since |
| 37 | own (aw) | bridge deck ends meet the road / quay | Claude's check | 1 (aw) | OK on v2.16ay | v2.16aw | — | WAITING FOR ARAS | +0.007 / -0.001 m in aw, ax, ay |
| 38 | own (as, ax, ay) | floating reeds | Claude's check | 3 (as, ax, ay) | not fixed | — | — | FAILED (worse) | ay: 70 reeds float (ax 28), worst 0.178 m; kept reeds did not follow the remade lower ground |
| 39 | own | people floating; planters, boulders, bike holder buried | Claude's check | 0 | not fixed | — | — | NOT YET | ay: 9 people float (worst 0.100 m); 20 buried: planters 12 (worst 0.211 m), boulders 7 (worst 0.314 m), bike holder 1 (0.476 m) |
| 40 | own (aw, ax) | every element stamped with its Element ID | Claude's check | 2 (aw, ax) | OK on v2.16ay | v2.16ax | — | WAITING FOR ARAS | ax 1280 of 1280, ay 977 of 977 |
| 41 | 11:38 | older fixes as general rules, none tied to one ID | 29 Nov, on v2.16ay | 0 | not fixed | — | — | NOT YET | one ID-tied fix found: 6 roof frame beams released by ID (v2.16at) |

## Before 29 Nov (from the version notes; to be re-measured by the sweep)

| # | Time | Your words (short) | Version | Status |
|---|---|---|---|---|
| A1 | 28 Nov 14:40 | update the model to masterplan_Latest.svg | am | UNVERIFIED |
| A2 | 28 Nov 16:41 | terraces: ignore egim yonu, follow the real soil | am | UNVERIFIED |
| A3 | 28 Nov 17:48 | add paths, many things missing from the masterplan | an | UNVERIFIED (coverage check done for an) |
| A4 | 28 Nov 18:20-18:45 | node boxes only where you drew; red = heritage | an | UNVERIFIED |
| A5 | 28 Nov 19:16 | build every single object of the masterplan in 3D | ao | UNVERIFIED |
| A6 | 25 Nov 17:30 | smooth the terrain round the reed beds | v2.13 | PARTLY: 70 reeds float up to 0.178 m (ay) |
| A7 | 25 Nov 09:12-09:17 | fix terrain + road collisions (saw teeth) | v2.11ab | UNVERIFIED |
| A8 | 24 Nov 17:47 | morphs allowed outside the working area | v2.10 | UNVERIFIED |
| A9 | 16 Nov 11:12 | no gaps in the topography | v1.44 | UNVERIFIED |
| A10 | 28 Nov | market stall colours | - | ASSUMED, open |
| A11 | 28 Nov | kiosk direction | - | open |
| A12 | 28 Nov | two bridge-stone decks floating at their low end | - | open |

## Version history

| Version | Merged to main | Built file (Desktop archicad\) | Built (UTC, 29 Nov) | Items it tried | Result |
|---|---|---|---|---|---|
| v2.16au | 17f4991 (PR #791) | Bergama_AC_v2.16au.pln | 02:15 | overnight round (before this list) | the file you reviewed in the morning |
| v2.16av | a3e02c1 (PR #793, #794) | Bergama_AC_v2.16av.pln | 08:40 | 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 35 | levels, falling river, sloped bridges, courts fixed; stairs, rough spot, piers not yet |
| v2.16aw | 0b4b7cd (PR #795) | Bergama_AC_v2.16aw.pln | 09:20 | 2, 3, 5, 6, 12, 13, 14, 15, 36, 37, 40 | stairs one body, bridge ends meet, rough ground 0 bumps, planter out of the river |
| v2.16ax | 53a8e39 (PR #796) | Bergama_AC_v2.16ax.pln | 10:20 | 2, 3, 4, 13, 38, 40 | terrace walls 22 -> 2, all IDs stamped; BEST built so far |
| v2.16ay | a821fcf (PR #797) | Bergama_AC_v2.16ay.pln | 11:00 | 4, 13, 38 | worse: floating reeds 28 -> 70; the 1 m terrace still not in the river |
| v2.16az | 6c72146 (PR #802) | laptop, from v2.16ax | ~13:30 | 4, 13, 19-30, 38, 39, 41 | FAILED: a GEOS error stopped the ground-cover plan (no paving, bike, green planned); not used |
| v2.16ba | d3cac2f (PR #803) | laptop Bergama_AC_v2.16ba.pln, from v2.16ax | ~14:30 | covers planned again (valid areas) | gaps 34.47 -> 25.81 m2, promenade walls 86 -> 53; dug a 3-4 m shore pit |
| v2.16bb | ccb35d2 (PR #806) | laptop Bergama_AC_v2.16bb.pln, from v2.16ba | 16:17 | 22, 29 | shore pit gone (largest cut 1.30 m); 3 of 7 terraces stepped with the paving |
| v2.16bc | de99b05 (PR #808, #809) | laptop Bergama_AC_v2.16bc.pln, from v2.16bb | 17:42 | 25, 27, 29, 30 | all 7 terraces on the paving rule; bike jogs 18 -> 7; street needle gone; BEST built so far |

## Fix history (first seen -> each change (version: what) -> measured effect on that build -> resolved)

Numbers from the Desktop logs check_v2_16<ver>_2026-11-29.txt; "-" = not measured.

| # | First seen | Change (version: what) -> measured effect on that build | Resolved |
|---|---|---|---|
| 1 levels | 06:58, on v2.16au | av: green 0, bike/paving +0.05, round buildings +0.075 -> av: +0.050 / +0.050 / +0.075 against the green; aw, ax, ay the same | Claude: av. Aras: pending |
| 2 walls at terraces | 06:47, on au | av: no retaining wall round the terraces, no bank wall close to them -> 22 walls within 1 m in front (au 72). aw: bank wall pieces tested every 0.25 m -> 22 (no effect). ax: terraces read from the right list -> 2 (bank 1, retaining 1). ay: no change -> 2 | open (2 left) |
| 3 every terrace in the river | 07:08-07:09, on au | av: lowest row at or under the bed 2 m in front -> 4 reach (au 2); 30272,31825 0.448 m above. aw: lowest bed 0.5-4 m in front -> 4 reach, 0.441 m above. ax: pieces short of the river carried on -> same. ay: reach 3 m -> same | open |
| 4 1 m terrace into the river | 08:52, on aw | ax: reach 2.0 m -> 0 pieces carried. ay: 3.0 m -> 0 pieces carried. Cause found after ay: the piece touches the river already; its rows run along its long sides; ground at survey height on its free edges | open |
| 5 stair finish | 07:08, on au | av: finish off -> still finished (20 stairs). aw: favourite "Concrete Stair - without Finish" -> one body each (17); ax, ay the same | Claude: aw. Aras: pending |
| 6 stairs match rows | 07:08, on au | av: a stair climbs only the rows it crosses -> 17 of 20 match. aw: it stops where its line turns back -> 14 of 17, worst 0.45 m; ax, ay the same | open |
| 10 bike path wins | 06:51, on au | av: your bike band laid over every picture piece -> the old gap line is still paving for 40.1 m, plus 14.0 m over the river; aw the same | open |
| 13 canopy piers on the ground | 07:03, on au | av: canopies on the ground -> 678DD124 floats 0.40 m, 21397ABF +0.58 m. aw: river berm points -> 4 piers more than 0.3 m off. ax: on paving its top, in the river the bed surface -> 1 left (65BE97CD 0.560 m under). ay: ground tiles follow the reed digs -> same 1 | open |
| 14 sloped bridges | 07:12, on au | av: decks sloped bank to bank (Roof tool) -> 2 of 2 sloped, ends 0.13-0.25 m under the ground. aw: ends at the built paving -> +0.007 / -0.001 m | Claude (2 decks): aw. Aras: pending. The flat bridge from 11:31: #24 |
| 15 rough terrain | 07:04-07:05, on au | av: heights every 1 m on steep pieces -> 10 bumps (au 5 of 34). aw: smoothing cap 0.50 -> 2.50 m -> ground 0 bumps, paving 8 bumps; ax, ay 8 | open |
| 36 canopy planter in the river | Claude's check on av | aw: no planter where its ground falls more than 0.50 m -> 1 left out, none taller than 1.2 m | Claude: aw. Aras: pending |
| 37 bridge ends | Claude's check on av (0.09-0.25 m under) | aw: end at survey + the paving rise beyond -> +0.007 / -0.001 m; ax, ay the same | Claude: aw. Aras: pending |
| 38 floating reeds | Claude's check on as | as: reeds set on the bed surface -> au: 2 float. aw: berm added -> 28 reeds float (38 objects). ax: 28. ay: tiles follow the reed digs, reeds kept -> 70 (worse) | open; ay change to be undone in az |
| 40 Element IDs | Claude's check on aw (9 not stamped, season water) | ax: season layers shown while writing IDs -> 1280 of 1280; ay 977 of 977 | Claude: ax. Aras: pending |

## 2 Dec 2026 (v2.18ab to v2.18ag, own fixes; handover kit/notes/archicad_handover_2026-12-02.md)

| Item | Versions -> measured effect | State |
|---|---|---|
| 5936 water stairs slot / grass face | ac-af wall-rule tunes -> slot 1 m -> 2.33 m bank wall end + 1 m grass strip (af). JOB 88: rows 70.65-72.00 fill 33 of 104 m2, bed 65.6 -> Aras card 1 Dec 07:19 "Stone quay wall under the stairs" -> ag rule | ag not built |
| West bank walls along terrace edges (ad) | ae: runs within 1 m along a terrace edge > 2 m left out -> gone | Claude: ae |
| Walls over the bed (ad: 8) | ae: foot to the reed-dug bed -> 0; af 1 (f8b225c6, 0.19 m) | open |
| Wall-end gaps | ae 19 -> af 35 (bank-wall square ends, terrace cuts) | open |
| Wall tops under the built ground | af 3 (bank walls 4c16442a, 26cad1a8) -> ag: bank top on built ground | ag not built |
| Build time | JOB 89: 92 % own Python; ag: BERGAMA_LINKS_ONLY master relink, step timing marks; proposal-only builds (Aras 1 Dec 07:20) | ag not built |
