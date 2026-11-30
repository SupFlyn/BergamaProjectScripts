# Handover: Archicad site model (AcBuild v2.18), 1 Dec 2026

This note hands over from the Archicad thread of 29 Nov to 1 Dec 2026 ("Perfect the Archicad model", the v2.16av to v2.18 rounds) to the next Archicad thread.

Aras asked for it on 30 Nov 21:03 UTC: "After build finished write really really in depth handover notes indexed and pointers and resolve the thread and carry the build into new thread".

**How to read it:** sections 1 to 4 first. Sections 5 to 12 are reference.

**Older notes** (still valid for their own history):
- `archicad_handover_2026-11-28.md` (v2.16al, Desktop era)
- `archicad_overnight_2026-11-29.md`
- `archicad_build_history_2026-11.md` (v2.07 to v2.15)
- `archicad_acbuild.md` (v2.00 to v2.16ag)

**Conventions:**
- Times are UTC. Aras is in Istanbul (UTC+3), and the laptop clock shows UTC+3.
- Every number was read in the build logs or the code, or measured on the laptop, unless it is marked ASSUMED or NOT KNOWN.
- Coordinates written like 30883.9,31198.5 are survey metres. Short ones like 1116.0,-1147.3 are as the laptop dump logged them (Archicad project coordinates; that origin is NOT checked here).

---

## 1. Start here

| Need | Where |
|---|---|
| Build script | `kit/scripts/bergama_acbuild_v2_18.py`, GitHub main 43874ba (PR #827 to #833); 1,290,777 bytes, sha256 6925854899ddf5de... Line 40 (`VERSION = ...`) lists every version's changes, newest first. |
| Launcher | `kit/scripts/bergama_build_next_v9.py`, main d691717 (PR #834); 34,140 bytes, sha256 a7b5a558727ec30a... **The laptop still runs the copy from before PR #834**; sync it before the next master build (section 6.3). |
| Masterplan reader | `kit/scripts/bergama_masterplanbase_v1_12.py` (55,701 B, sha256 863e7c1b...). Reads `Data\assets\plan\B19_setB_layers100.svg`, plus `greenary_2026-11-30.svg` (his vector greens + planting) and `kit/Data/iskeletas_rings_2026-11-30.json` (his river-edge stone paving). Caches on the laptop were rebuilt 30 Nov and still stand. |
| Picture tracer | `kit/scripts/bergama_picturetrace_v1_2.py` (28,976 B): sub-pixel marching squares, no pixel stairs. |
| Canopy rules (new) | `kit/notes/canopy_rules_2026-11-30.md`: the modular canopy idea and every rule, with its source or ASSUMED. |
| Feedback tracker | `kit/notes/archicad_feedback_tracker.md`: every item Aras raised, its status, and the fix history. Section "30 Nov 2026 v2.17 review -> v2.18" is the newest. |
| Newest built model (LAPTOP) | `Downloads\Bergama\Project Files\archicad\`: `Bergama_AC_v2.18.pln` (master), `Bergama_AC_v2.18_proposal.pln`, `Bergama_AC_v2.18_context.pln`. Details in section 2. |
| Device | Laptop KernelOS-PC (96 GB), Remote Control env_01PvF3PMBgRsFy6fEKYhEiGx. The Desktop (24 GB, env_01HweQvdNhiue1RQVM2g3YoH) can't hold the model in Archicad and was offline. |
| Memory | project-v218-work-2026-11-30, project-v217-review-2026-11-30, project-v217-state-2026-11-30, feedback-canopies-modular-2026-11-30, project-bl-review-2026-11-30, project-new-masterplan-b19-2026-11-30, feedback-general-rules-new-masterplan-2026-11-29, feedback-visual-check-every-build-2026-11-30 |

**Next version name:** v2.19 is numbered, for Aras's next review batch of the real 3D. If Claude edits on its own before he reviews, use v2.18c, v2.18d and so on; v2.18a and v2.18b are taken by laptop files.

**Script files on main:** main keeps the last 8 AcBuild script versions (v2_16bg to v2_18 now). To add v2_19, `git mv` the oldest (v2_16bg) to the new name, then copy v2_18 over it.

## 2. The model as built (laptop, 30 Nov 2026)

| File | What it is | Elements | Size | Built |
|---|---|---|---|---|
| `Bergama_AC_v2.18.pln` | **MASTER, newest complete.** Hotlinks the two files below and holds every drawing (13 sections). build_next reopened it (86 s) and opened the 3D window (61 s), then saved and closed. | 77,801 | 531.4 MB | 30 Nov 20:56 UTC (23:56 laptop) |
| `Bergama_AC_v2.18_proposal.pln` | **Proposal, newest.** Every v2.18 fix, including the modular canopies and CAN_LIVELY. Built into a copy of v2.18b. | 34,574 | 131.9 MB | 20:30 UTC, 974 s |
| `Bergama_AC_v2.18_context.pln` | Context (outside the working area). Built into a copy of v2.17. | 43,155 | not recorded | 30 Nov, before 15:16 UTC |
| `Bergama_AC_v2.18b_proposal.pln` | Kept for comparison: modular canopies without CAN_LIVELY, plus the bridge carry-on. | 34,574 | 120.6 MB | 20:12 UTC, 997 s |
| `Bergama_AC_v2.18a_proposal.pln` | Kept for comparison: the first v2.18 proposal, before the bridge carry-on and the modular canopies. | 30,775 | not recorded | 30 Nov, before 15:16 UTC, 1,104 s |
| `Bergama_AC_v2.17.pln` (+ _proposal, _context) | The previous complete set, built from empty at 12:42 UTC: proposal 29,469, context 42,874, master 72,402 elements. | | | |

**Moved aside, never deleted (all inside `Project Files\`):**
- `archicad\_replaced_v2_18_master_copy_2026-11-30\`: the master copy made before the laptop was turned off at 15:16.
- `archicad\_replaced_v2_18_unrebuilt_proposal_2026-11-30\`: a proposal that was "not rebuilt" (section 6.2).
- `archicad\_replaced_v2_18_stopped_2026-11-30\`: `Bergama_AC_v2.18_proposal_STOPPED.pln` and a wrong master copy (section 6.3).
- `cached\_backup_acbuild_proposal_sig_2026-11-30_2255\acbuild.json`
- `archicad\_recovery_backup_2026-11-30\`: a stale `.lck`.

**Proposal log, final run (20:30 UTC), lines to know:**
- `bridge ends (v2.18, BR_LAND ...)`: 2 deck end points inside his river outline now read on the bank they land on, and **2 decks are carried on** along their axis to that bank (longest 2.50 m, at most 12.0 m).
- `canopies modular (v2.18 CAN_MODULAR)`: 11 canopies on one triangle grid each (1 on the 3.0 m half module), 490 modules of 6.0 m, 39 whole umbrellas. His kanopi outlines are 7,172 m²; built 7,393 m². 0 outlines fell back to the old method.
- `canopies modular (v2.18)`: 5 glazed rooms, 5 level doors, 30 planters, 17 low tips of a lone module left as rain spouts.
- `canopies built`: 20 (490 facets, 898 steel frame members, 4,305 louvres, 123 Y columns on 123 base plates and 123 piers, 246 arms).
- `canopy columns (v2.16ai)`: 0 moved, 0 left out.
- `canopies lively (v2.18 CAN_LIVELY)`: wave +0.8 m every 42 m, plus up to 0.8 m within 40 m of his river (river outline read). Modules: 82 glass skylights, 69 timber, 30 planted (over the glazed rooms), the rest white skin.
- From the v2.18a run (same code paths): MP_BIG_ON kept 1 ring (circulation, 105,328 m²); TOWN_OUT_OF_WORK cut 46 survey street rings; the amphitheatre ramp has a 96.4 m path and a 2.70 m drop; RB_ISLAND_NOT_BANK found 0 inner rings; RB_SEAM found 0.
- **4 FLAG lines**, all known and not new:
  1. 1 house outline crosses itself.
  2. Ground deviation from the survey max **1.135 m**, 8 tiles over it even at 1 m. v2.17 had 0.523 m. The place is NOT KNOWN.
  3. 932 reed beds with no spot under the water.
  4. Tree heights ASSUMED.

**Not done yet (carried to the next thread):** the read-only QA dump and the 3D screenshots of v2.18 (section 3, item 1). Aras has NOT seen the v2.18 3D.

## 3. Open items, in order

### 3.1 Check v2.18 and show it to Aras (first job of the next thread)

The QA dump of the v2.18 proposal (on a scratch copy) had just started on the laptop when this thread closed. Read-only. Report:
- Wet share, winter and summer. v2.17 was 65.4 / 17.0 %; the 5750-6250 stretch only 38 / 19 %.
- Stair corner count (v2.17: 12; the target is 0 pixel stairs).
- Circulation coverage %. v2.17 was 60 %, with 37,625 m² bare; MP_BIG_ON should fix this.
- Survey streets left inside the working area (TOWN_OUT_OF_WORK should leave 0).
- Canopy count and canopy underside heights over the ground (expected about 4.8 to 6 m with the fork headroom and the wave). Also how far the built outline is from his kanopi line (up to about half a module, ~3 m).
- Where the 1.135 m ground deviation is: coordinates, and which element is there.
- 3D screenshots (small JPEGs, published as a private claude.ai page):
  - the amphitheatre ramp;
  - the paving round the crop field (13,458 m² was bare at 31221.5,30929.8, and 9,346 m² at 30883.9,31198.5: his "hardground failed");
  - both fixed bridge ends (1116.0,-1147.3 and 303.6,-556.9 as logged);
  - 2 to 3 canopies, with one close-up of the Y columns, louvres and a glazed room;
  - the river.
- Then the visual check (Aras 30 Nov 11:41 "didnt you run visual check ?"): look at every screenshot before reporting. Also the join sweep (gaps, overlaps, jogs, height steps per neighbour pair).

### 3.2 Known faults not fixed in v2.18 (tell Aras; fix as general rules)

| # | Fault | Where | Measured cause | Fix idea (not done) |
|---|---|---|---|---|
| a | 7-8 m trench / bank cliff at the "5936" pinch | 29931.9,32271.7 (spikes up to 7 m at 29932-29939,32276-32281) | RB_CANAL's level bottom runs across high terrace ground inside his river outline (about 6.5 m), plus the fold from one low outline point at 0.51 of the half-width (about 1.2 m). | Put the bottom on the low side where the outline pinches, or RB_BANK_DC_SHARE 0.6. Simulate first (the v2.18 sim harness was laptop JOB 76). |
| b | 6 raised greens, 1.4-2.9 m high, with no stair | near the terraces 29953-30004,32246-32291 | Same place as (a): the greens sit on survey ground beside the dug channel. | An entrance rule: a green higher than 0.6 m over the paving next to it gets a stair or ramp (Aras 13:24 "think about things like enterences"). |
| c | 22 market stalls sunk up to 1.15 m | on 6-39 % slopes | `_stand` takes the lowest ground under the footprint. | A level pad, or the stall's own ground. Left as is so far. |
| d | Ground deviation 1.135 m (8 tiles) | NOT KNOWN | NOT KNOWN | Locate it in 3.1 first. |
| e | Remaining "bumps" mid-river | along the canal | JOB 77: the canal bank slopes beside an off-centre centreline; the metric overcounts. Islands and seams are 0. | Aras to judge in 3D. |
| f | 17 canopy rain-spout tips | canopies | Lone modules whose low corner has no column within 10 m (by the rule). | Aras to judge. |
| g | Tracker items N4 (1 bike band jog 0.442 m), N7 (2 terrace rows +0.38/+0.32 m over the bed), N8 (winter water over flat banks), N10 (river faces) | see tracker | see tracker | PARTLY. |

### 3.3 Waiting on Aras

- His review of the v2.18 3D. Then v2.19 is ONE numbered version for that whole batch.
- The canopies: modular plus wave and module mix. Do they read right in 3D? Is the edge shift from his line acceptable?

## 4. Aras's instructions in force (his words)

**From this thread (29 Nov to 1 Dec):**
- 29 Nov 11:36 "keep the strategy in your mind how you'll handle this, cuz we gonna have a new masterplan these fixes should apply to the problems there automatically": every fix is a generator rule, never per spot or ID. Run the join sweep after every build.
- 30 Nov 11:41 "didnt you run visual check ?": 3D screenshots after every build, looked at before reporting.
- 30 Nov 11:52 "i dont want to see anything pixelated like roads and etc." / "make sure this applies to all the drawing": stair test on every element kind; target 0.
- 30 Nov 13:29-13:32 "fix all together" / "v2.18 should include all fixes": one version per review batch.
- 30 Nov 13:32-13:38 "you can open 3D but only if you need it", "you do the checks just you need".
- 30 Nov 15:15 "stop the work on laptop i need to turn it off": he turns the laptop off at times. Stop when he says so.
- 30 Nov 15:50-15:51 "make canopies modular according to rules and according to a proper idea", "consider architectural rules aswell and proper design language and proper design rules".
- 30 Nov 19:48 "laptop is on you can do whatever you want from this device".
- 30 Nov 19:58 "We need to make canopies more intresting"; card 20:04: "Wave roofline + module mix".
- 30 Nov 21:03 this handover, then resolve and carry the build to a new thread.

**Older, still in force** (full list in the memory index, "Standing rules"):
- Root cause, no band-aids (27 Nov). A repeat complaint means a new method (25 Nov).
- No filler pieces (26 Nov). Nothing floats; cores meet (26 Nov).
- The proposal file draws only what his masterplan draws (25 Nov).
- Native Archicad tools; no Morph conversion (23 Nov). Solid element operations as few as possible, only for building slabs (29 Nov).
- Builds go into copies of the newest built files unless he says "empty" (28 Nov). The last empty build was v2.17.
- Push every item to GitHub main (17 Nov) and auto-merge your own PRs.
- One Archicad open at a time: one licence key for both PCs.
- The RAM guard never stops a build (29 Nov).
- Never touch or delete his `_archive` folders; move files aside, never delete.
- NO MORE UPLOADS (26 Nov). Firewall or sharing changes on his PCs need his written OK.
- Canopies: faceted triangles, native tools, minimal folds (8 degrees), his 15 Nov design language. This is now the modular system of `canopy_rules_2026-11-30.md`.

## 5. What v2.17 and v2.18 changed (one line each; detail in VERSION, line 40)

**v2.17** (Aras's v2.16bl review, 30 Nov 11:41-12:05; built from empty):
- RB_LEVEL: a level bed across the channel.
- RB_INVERT: a never-rising invert.
- WATER_CAP_LOCAL, then off.
- SEAT_OVER_BED: fewer terrace steps.
- REED_TO_BED.
- His greenary.svg greens and planting (MasterplanBase v1.12).
- PictureTrace v1.2.
- RB_GRADE (tesviye +0.25 / -0.40 m).
- RB_BANK_FOLD.
- His iskeletas stone river edge.
- REED_BLEND_RUN.

**v2.18** (Aras's v2.17 review, 30 Nov 13:17-13:29, plus later asks):
- **RB_CANAL:** one channel shape all along his river, between U and V (Aras: "dont make it total U dont make it total V", "find a sweet spot between"). It has a level bottom at the invert (at least 35 % of the width), straight-ish banks to his outline, and a bank width smoothed along the outline. PR #827.
- **RB_ISLAND_NOT_BANK:** rings inside another ring are not bank. Measured 0 in his file; kept as a rule. PR #827.
- **TOWN_OUT_OF_WORK:** survey town roads and parks are cut out of his working area; only his drawing paves it (Aras 16:26 "all these street doesnt exists in masterplan"). 46 street rings cut. PR #827.
- **AMPHI_RAMP:**
  - A two-lane ramp from the ground to the stage along the straight side of his half-round: 1:12, 0.75 m runs, 1.5 m landings, 1.8 m lanes, 0.2 m walls 1.1 m over the higher side.
  - The end stairs move past it; the stage sits 0.15 m over a 1.5 m walkway.
  - Rule values ASSUMED, except 1:12 is the common accessible-ramp gradient, NOT sourced in the code.
  - PR #828.
- **BR_LAND:** a bridge end inside his river outline lands on the bank (the built surface where the axis leaves the outline), not on the old slope in the river. The deck is carried on to that bank. The end-strip fix is PR #830; first PR #828.
- **Canopy outlines:** `_with_folds` simplified the closed ring as one open line, so every outline over 4 corners collapsed and 8 of 17 canopies were dropped silently. Now the ring is split at its farthest corner. PR #829.
- **MP_BIG_ON:** a filled ground-cover ring with more than 4 corners is kept at any size. His 105,328 m² circulation ring had been dropped by the 100,000 m² sheet-frame filter, which is the "hardground failed". PR #829.
- **RB_SEAM:** outline points inside the river union are not bank. 0 found; kept as a rule. PR #829.
- **CAN_MODULAR** (PR #831): see section 7.
- **Build signature includes the script** (PR #832): see section 6.2.
- **CAN_LIVELY** (PR #833): see section 7.
- **build_next v9 newest_pln** (PR #834): see section 6.3.

## 6. Build process: what to know (learned the hard way)

### 6.1 Running a build on the laptop
- Command shape: `py -3 kit\scripts\bergama_build_next_v9.py build --parallel --acbuild bergama_acbuild_v2_18.py`.
  - `--parallel` runs proposal and context side by side, then the master once no Archicad runs (10-minute wait, then ERROR).
  - Also `--only proposal`, `--only context`, `--only master`, `--empty`, and `--from <pln>`.
- build_next names targets after the script's VERSION (`Bergama_AC_v2.18_proposal.pln`...). It refuses an existing target: move the old one aside first, never delete.
- Times on the laptop: proposal 16-18 min; context similar; master about 28 min including the reopen and 3D check.
- Before any build, check that NO Archicad runs: Aras sometimes has the proposal open, and the build waits or fails. Twice on 30 Nov it was blocked by his open Archicad. He closed it when asked; the Remote Control session can't close or run a second Archicad.
- **The Remote Control safety check:** a build request relayed from the cloud thread was refused at first ("Destructive or Unwanted Actions"). It went ahead once the start carried Aras's own message (start_remote_control with his message id; his "laptop is on you can do whatever you want from this device"). If refused, ask Aras to write the instruction in the thread himself.
- Remote Control can't receive messages from the cloud thread other than through start_remote_control's instructions (send_message is refused). Its reports arrive as messages.

### 6.2 "model unchanged ... not rebuilt" (fixed on main, PR #832)
AcBuild skips a build when its signature (VERSION, BUILD_SIG, caches, cut lines...) matches the record in `cached\bergama_archicad_proposal\acbuild.json`. Before PR #832 the script's own code was not part of it. So a new v2.18 with the same caches skipped the build (144 s, at 22:52 laptop time). Now the script bytes are hashed in, so any code change rebuilds. Element ownership is by BGA Element IDs inside the pln, so moving acbuild.json aside does not double elements; the laptop did that once as a workaround.

### 6.3 Wrong master source (fixed on main, PR #834; laptop copy NOT yet synced)
`newest_pln()` skipped only names ending `_proposal.pln` / `_context.pln`. So it took `Bergama_AC_v2.18_proposal_STOPPED.pln` as the newest master. The laptop killed that run after 30 s and restarted from `Bergama_AC_v2.17.pln`. Now only a bare `Bergama_AC_v<maj>.<min><letters>.pln` counts. **Sync build_next v9 to the laptop before the next master build** (34,140 B, sha256 a7b5a558...).

### 6.4 Git and PRs (cloud thread)
- Branch `claude/project-thread-<id>`. Draft PR, then `gh api -X POST .../pulls/N/ccr/ready_for_review`, then `gh api -X PUT .../pulls/N/merge -f merge_method=squash`. After each squash: `git fetch origin main && git merge origin/main`, then push.
- `gh` porcelain is refused; use REST only.
- Checks before each push: `python3 -W error -m py_compile <file>`; `ruff check --select F,E9` (5 known F841 in acbuild_v2_18: y0, reeds, gz, shapely, ti_).
- Offline test harness: import the script via importlib (`spec_from_file_location`) and monkeypatch the inputs. The canopy test (7 sample outlines, flat and 8 % ground) is in the thread's scratchpad, not kept. Rebuild one like it from section 7's checks if needed.

## 7. The canopies now (CAN_MODULAR + CAN_LIVELY)

Rules table with sources: `kit/notes/canopy_rules_2026-11-30.md`. Code: the block above `build_canopies` in `bergama_acbuild_v2_18.py`, which holds `_can_modules`, `_slats_dir` and the CAN_MODULAR and CAN_LIVELY constants.

**The idea:**
- One field of 6 m equilateral triangle modules per canopy (3 m where fewer than 6 whole modules fit).
- Canopies he drew touching (corners within CAN_WELD_M 0.15 m) share one grid. Its first axis runs along the longest side of their outline; its origin is the best of 6 offsets (most whole modules, then most whole umbrellas).
- Every third grid node is a LOW node: the six facets round it fall to it as a shallow inverted hexagonal umbrella that drains down the Y column standing there. High nodes sit 0.6 m over every low node next to them. No facet edge or plane is steeper than 8°.
- Only whole modules whose centre lies inside his line are built, so the edge can shift up to about half a module.

**Architectural rules:**
- DfT 2.30 m headroom is now under the **Y fork**, not only under the skin. Before, forks stood 1.4 m over the ground. So the umbrella underside is about ground + 4.3 m before the wave.
- Floors are at least Q500 + 0.60 (EA).
- One column per umbrella, on its node where its plate fits, else 1.2 m in. A lone module tip gets a column only if none is within 10 m; otherwise it is a rain spout.

**Rooms, louvres, planters:**
- Glazed rooms are whole umbrella hexagons only. The glass stands under the ridge members, so the canopy is the room's roof. Each has one level door (1.2 x 2.1 m, sill 0) facing the nearest canopy edge.
- Room conditions: floor at least Q500 + 0.60; ground fall at most 0.5 m; walls at least 2.40 m; an open umbrella between two rooms; at most 1 in 4; only in canopies with 2 or more whole umbrellas.
- Louvres: one panel per module, slats along the grid axis, a whole number per module height.
- Planters: one per open whole umbrella.

**CAN_LIVELY** (Aras's choice 20:04): a wave roofline (umbrellas lifted up to 0.8 m, one crest every 42 m, plus up to 0.8 m within 40 m of his river; lifts only), and a module mix from the grid (one glass skylight and the opposite timber module per umbrella, turning as a pinwheel; planted roofs over the glazed rooms).

**Switches:** `CAN_MODULAR = False` gives the old canopies (his outline, ear-clipped facets); `CAN_LIVELY = False` gives an even roof with white skin only.

## 8. Laptop logs and outputs (Project Files\logs\, output\)

| File | What |
|---|---|
| `bergama_acbuild_site_log*.txt`, `bergama_acbuild_progress*.txt` | Full AcBuild logs per file (the newest run overwrites them). |
| `*_v2_17_2026-11-30.txt` | v2.17 dump checks (wet, stairs, coverage, bridges, canopies, stalls, greens, spikes). |
| `midriver_bumps_v2_17_2026-11-30.txt` | JOB 69: mid-river bump causes. |
| `layer_build_map_v2_17_2026-11-30.txt` | JOB 72: what each masterplan layer becomes. |
| `entrances_spikes_v2_17_2026-11-30.txt` | JOB 73: raised greens, spikes. |
| `stairs_v2_16bl_2026-11-30.txt`, `stairs_green_edge_2026-11-30.txt` | Stair tests. |
| `review_v2_16bl_2026-11-30.txt` | JOB 59: bl review probe. |
| `greenary_registration_2026-11-30.txt` | greenary.svg placed on B19 (shift x-294, y+4 units, IoU 0.84). |
| `svg_B19_layers_2026-11-30.txt`, `b19_overlap_2026-11-30.txt` | New masterplan layer check. |
| `output\qa_v2_17_2026-11-30.zip` | v2.17 QA images. |

The v2.18 QA files will be named `*_v2_18_2026-11-30.txt` / `qa_v2_18_*.zip`, if the dump that started at handover finished.

## 9. Masterplan inputs now

- **B19_setB_layers100.svg** (Aras 29 Nov 23:53; 247,227,993 B, MD5 00DB2AEC...).
  - Laptop: `C:\Users\Administrator\Downloads\` and `Data\assets\plan\`.
  - Layers: `project-new-masterplan-b19-2026-11-30` and `library/_index/knowhow/masterplan_latest_layers_2026-11-28.md` (the older file's map).
  - Kept from the older masterplan_Latest: trees and stones (KEEP_KEYS).
- **greenary.svg** (30 Nov 11:54; 15,327,894 B, md5 2b3834f8...): Layer_1 holds his 104 green areas; Layer_4 his planting (rocks, perennials, wet-edge grasses, hedges, flowering shrubs, tamarisk / willow / plane-ash / evergreen trees). Every shrub is the round 3D "BGA Shrub".
- **iskeletas.svg** (30 Nov 12:09-12:11, "stone pavement at the edge of the river to people to walk on"): traced in the cloud to `kit/Data/iskeletas_rings_2026-11-30.json` (shift x+34, y+346, IoU 0.943). It replaces key yuruyus/iskele_kenari.
- A **new masterplan** may still come (29 Nov 11:36). Everything is written as rules, so it should rebuild from the caches alone.

## 10. Earlier states, for comparison

- v2.16bl: all 3 files from empty, 30 Nov 11:23 UTC. Laptop `Bergama_AC_v2.16bl*`.
- v2.16bk: from empty, 08:15 UTC; master 368 MB.
- v2.16bc and older: see `archicad_overnight_2026-11-29.md` and the tracker's version history.
- Never use as a source: `Bergama_AC_v2.16ae.pln` (the town is in it twice).

## 11. Effort and threads

- Aras: the Archicad thread runs on **Opus 5.5, high effort** (28 Nov).
- One thread per area. The next thread starts from this note plus the script on main.
- Results go in the thread. Don't post progress more than needed (token thrift); put progress on the checklist.

## 12. Pointers

- `library/START.md`, row "ARCHICAD MODEL NOW".
- `library/INDEX.md`, top line.
- `library/_index/MASTER_INDEX.md`, the Archicad rows.
- Card `library/_index/cards/x27_archicad_v218_handover_2026-12-01.md`.
- GitHub main: `kit/notes/archicad_handover_2026-12-01.md` (copy of this note), `kit/notes/canopy_rules_2026-11-30.md`, `kit/notes/archicad_feedback_tracker.md`.
