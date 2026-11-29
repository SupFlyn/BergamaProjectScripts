# Archicad model: Aras's feedback tracker

One list for every piece of feedback. It lives on GitHub (kit/notes/archicad_feedback_tracker.md), so every change to it is kept in the file's git history. It is updated after every build and check.

**Current model:** script v2.16ay, built file Desktop `archicad\Bergama_AC_v2.16ay.pln` (best built: `Bergama_AC_v2.16ax.pln`). Every status below was measured on v2.16ay unless the row names another version.

Each item shows when it first surfaced (the file it was seen on), the version Claude measured it fixed in, and Aras's confirmation. The **Fix history** section below says what each try changed and what it did to the problem.

**Solved needs both of us.** Claude marks an item "Claude OK" with the version and file it was measured on; it becomes SOLVED only when Aras also confirms it on that file (his column gets the version and date). Until then it is "WAITING FOR ARAS". If Aras rejects it, the item goes back to FAILED with one more try counted.

Status: SOLVED (both confirmed) · WAITING FOR ARAS (Claude measured it fixed) · PARTLY (better, not zero) · FAILED (tried, not fixed) · NOT YET (not attempted) · UNVERIFIED (attempted, not measured yet) · RULE (a standing rule, not a defect) · CLOSED (decided otherwise) · DEFERRED (Aras's call later)
Tries = AcBuild versions that tried it. Evidence = Desktop check logs in logs\.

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
| 20 | 11:25 | no walls between river and promenade, flush | 29 Nov, on v2.16ay | 0 | not fixed | — | — | NOT YET | being measured |
| 21 | 11:29 | 10-50 cm differences road/river -> flush | 29 Nov, on v2.16ay | 0 | not fixed | — | — | NOT YET | edge faces being counted by height band |
| 22 | 11:30 | smooth out the merging place | 29 Nov, on v2.16ay | 0 | not fixed | — | — | NOT YET | edge profiles being measured |
| 23 | 11:31 | big real drops (bridge over river) stay | 29 Nov, on v2.16ay | - | — | — | — | RULE | drops over 1.0 m kept; 0.5-1.0 m listed for you to decide |
| 24 | 11:31 | fix the look; make that bridge sloped, its ends meet at different heights | 29 Nov, on v2.16ay | 0 | not fixed | — | — | NOT YET | identifying the bridge and why it stayed flat |
| 25 | 11:32 | fix the merging of two road (bike) segments | 29 Nov, on v2.16ay | 0 | not fixed | — | — | NOT YET | being measured |
| 26 | 11:32 | fix it all around the file, a proper general fix | 29 Nov, on v2.16ay | - | — | — | — | RULE | every fix as one general rule |
| 27 | 11:33 | check edge-to-edge merging of every item in the whole file | 29 Nov, on v2.16ay | 0 | not fixed | — | — | NOT YET | whole-file join sweep being built as a reusable check |
| 28 | 11:34 | slab-terrain solid operations allowed in the proposal file, only building slabs | 29 Nov, on v2.16ay | 0 | not fixed | — | — | NOT YET | current links being counted |
| 29 | 11:35 | terrace top meets the paving behind, surface to surface | 29 Nov, on v2.16ay | 0 | not fixed | — | — | NOT YET | being measured; first cause found: rows set in whole 0.45 m steps, paving follows the ground +5 cm on its own |
| 30 | 11:36 | terrace: ground strip behind, open rows, ragged row ends; fix everywhere | 29 Nov, on v2.16ay | 0 | not fixed | — | — | NOT YET | being measured |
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
| v2.16az | (next) | built from v2.16ax | — | 4, 13, 19-30, 38, 39, 41 and the rest found by the sweep | — |

## Fix history (what each try changed, and what it did)

Only items with at least one try are listed. Numbers are Desktop measurements on the built file of that version.

**#1 Levels** (seen on v2.16au). av: covers set from the green level, +0.05 paving/bike, +0.075 round our buildings → held on every build since. Claude OK av.

**#2 Walls round the terraces** (seen on v2.16au: 72 walls in front). av: no retaining walls round terrace slabs → 22 left. aw: the bank-wall check samples every 0.25 m instead of piece ends → still 22: it read the terraces from a list that never held them. ax: reads the terraces from the right list → 2 left (1 bank, 1 retaining).

**#3 Every terrace into the river** (seen on v2.16au). av: rows carried down to the river bed → 4 reach the water. aw: the bed in front taken as the lowest point 0.5-4 m out → no change in count. ax: see #4. Open: one terrace stops 0.44 m above the water; 3 have no bed within 1 m.

**#4 The 1 m-short terrace** (seen 08:52 on v2.16aw). ax: pieces under 2 m short swept to the river → no change: it measured the lowest row slab, not the piece. ay: reach raised to 3 m → no change. Cause found after ay: the piece already touches the river; its rows don't step down inside it and a ground ridge stands between. Method change for az: plan the rows from the river side.

**#5 Stairs without finish** (seen on v2.16au). av: finishVisible off → ignored by Archicad (all 20 still had finish). aw: the "Concrete Stair - without Finish" favourite plus finish off → every stair one body. Claude OK aw.

**#6 Stairs over the rows** (seen on v2.16au). av: stair steps on row levels → 17 of 20 matched. aw: the stair stops where its line turns back → 14 of 17 match on ay (worst 0.45 m).

**#10 Bike path over the painted pieces** (seen on v2.16au). av: bike band given the traced picture pieces → the old gap line is still paving for 40.1 m, plus 14.0 m over the river (the crossing waits on your card).

**#12 River U-shaped, falling** (seen on v2.16au). av: the water level falls along the river (58.56 → 39.53 m) and the bed got a U-profile with a 2 m berm → falling fixed; the berm was never built (bed points 2.5 m apart). aw: extra points on the berm's inner edge → berm built but not level (median spread 0.26 m, max 3.40 m).

**#13 Canopies on the ground** (seen on v2.16au). av: plinths and decks removed, columns to the ground → pier 678DD124 0.40 m in the air. aw: piers take their own ground → 2 piers 0.56 / 0.75 m under the ground. ax: piers on the paving top where paving lies, river ground from the built bed → all OK except 65BE97CD (0.56 m under). ay: ground tiles follow the reed digs → no change. Method change for az: set from the built ground's own points.

**#14 Sloped bridges** (seen on v2.16au). av: decks built with the Roof tool, sloped bank to bank → 2 decks slope; ends 0.09-0.25 m under the ground. aw: end heights taken from the ground plus paving 0.25-0.5 m beyond → ends within 1 cm (#37). The flat bridge from 11:31 is #24.

**#15 Rough bank 526984976f8c77d3** (seen on v2.16au). av: smoothing capped at 0.50 m → worse (10 of 25 bumps): the cap put the survey ridges back. aw: cap raised to 2.50 m → ground 0 bumps; 8 bumps over 0.10 m remain on the paving built over it.

**#36 Planter in the river** (Claude's check, av). aw: planters use their own corners and none where the ground falls over 0.50 m → gone. Claude OK aw.

**#37 Bridge ends meet the road** (Claude's check, av). aw: see #14 → +0.007 / -0.001 m. Claude OK aw.

**#38 Floating reeds** (Claude's check). as: reeds set on a surface through the bed mesh points → floats 57 → 20 (reeds 2). ax: 28 float 0.10-0.20 m (the reed dig and the ground tile dig disagree). ay: ground tiles take the reed dig → worse, 70 float (up to 0.178 m): reeds were kept while the tiles were remade lower. Method change for az: undo the ay change and set reeds from the built ground's own points.

**#40 Element IDs** (Claude's check). aw: 9 unstamped ("TeamWork permission denied"). ax: season-water layers shown during stamping → 1280 of 1280. Claude OK ax.
