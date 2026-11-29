# Archicad model: Aras's feedback tracker

Updated: 29 Nov 2026, 14:45 Istanbul time (after the v2.16ay build). Best built file: Bergama_AC_v2.16ax.pln.
Updated after every version and every build. A "try" = one built version that aimed at the item.
The tries per item are counted from the build notes of v2.16av to v2.16ay, so they are my count, not a log export.

Status: **Solved** (measured on a build) · **Partly** (better, not finished) · **Failed** (tried, no gain or worse) · **Not yet attempted** · **Waiting on you** · **Not a model fault**

## 29 Nov morning review (v2.16au)

| # | Your feedback | Status | Tries | Last measured result | Next |
|---|---|---|---|---|---|
| 1 | Levels: green 0, bike +5 cm, paving +5 cm, round our buildings +7.5 cm | Solved | 1 (av) | levels hold on every build since v2.16av | kept as a standing check |
| 2 | No walls in front of or round the stepped terraces | Partly | 3 (av, aw, ax) | 72 → 22 → 2 walls left | the 2 left go with the terrace rework (#26) |
| 3 | Every terrace runs down into the river | Partly | 2 (ax, ay) on the 1 m-short terrace, both Failed | 4 terraces reach the water. The 1 m-short one: its rows don't step down inside the piece, and a ground ridge stands between. Terrace at 30272,31825 stops 0.44 m above the water | new method in v2.16az: rows planned from the river side down |
| 3b | The two far terraces (35-49 m from the river) | Waiting on you | 0 | you said "a call for later" (08:52) | — |
| 4 | Touching terraces share heights | Not solved | 1 (av) | 229 touching row pairs differed by whole rows (v2.16av check) | part of the terrace rework (#26) |
| 5 | Seating stairs without finish, one plain body | Solved | 2 (av failed, aw) | every stair is one body | — |
| 6 | Stair steps on the row levels | Partly | 2 (av, aw) | 17 of 20 matched in v2.16av, not re-measured since v2.16aw | re-measure in the full sweep |
| 7 | Canopies on the ground: no plinth or deck, columns to the ground | Partly | 4 (av, aw, ax, ay) | plinths gone, all piers on the ground except 65BE97CD (0.56 m under the ground) | new method: set from the built ground's own points |
| 8 | No planter in the river under a canopy | Solved | 1 (aw) | gone | — |
| 9 | Water falls along the river, never one flat level | Solved | 1 (av) | 58.56 → 39.53 m along the river | — |
| 10 | U-shaped bed, no dry lumps | Partly | 2 (av, aw) | islands only 96 m²; the 2 m berm is not fully level | with the ground rework |
| 11 | No jagged (pixel-stair) edges anywhere | Not verified | — | not measured across the file yet | in the whole-file join sweep (#22) |
| 12 | No green showing through the paving | Not a model fault | — | your drawing paints green over the paving there; you chose to fix the drawing (08:45) | — |
| 13 | One basketball court turned 90°, one combined court | Solved | 1 (av) | built | — |
| 14 | Bike path continues where your band runs | Partly | 1 (av) | runs on land; the crossing over the river waits for your answer on the card | — |
| 15 | Smooth the rough bank (526984976f8c77d3) | Solved | 2 (av worse, aw) | 0 bumps | — |
| 16 | Sloped bridges | Partly | 1 (av) | 2 decks slope bank to bank; one bridge is still flat (#21) | v2.16az |
| 17 | Bridge ends meet the road | Solved | 1 (aw) | within 1 cm | — |
| 18 | Nothing floats: reeds | Failed | 3 (as, ax, ay) | v2.16ay made it worse: 28 → 70 reeds float (up to 0.18 m) | new method in v2.16az: set from the built ground's own points, undo the ay change |
| 19 | Nothing floats or is buried: people, planters, boulders, bike holder | Not yet attempted | 0 | 9 people float; planters, boulders and the bike holder are partly buried | v2.16az |
| 20 | Every element carries its ID | Solved | 2 (aw, ax) | 1280 of 1280 | — |

## 29 Nov midday review (v2.16ay screenshots)

| # | Your feedback | Status | Tries | Last measured result | Next |
|---|---|---|---|---|---|
| 21 | Make the flat bridge slope: its ends meet different heights | Not yet attempted | 0 | being measured (why it stayed flat) | v2.16az |
| 22 | Check edge-to-edge merging of every item in the whole file | Not yet attempted | 0 | sweep being measured: gaps, overlaps, out-of-line corners, height steps | v2.16az; the sweep then runs after every build |
| 23 | Bike path / road pieces that meet out of line | Not yet attempted | 0 | part of #22 | v2.16az |
| 24 | No ground ridge or step between shore and road, paving, bike path | Not yet attempted | 0 | first cause found: the ground keeps the raw survey height right at a paving edge with nothing beside it | v2.16az |
| 25 | No walls between river and promenade; flush, same height; differences up to about 0.5 m evened out with a smooth blend; big real drops stay | Not yet attempted | 0 | walls and edge faces being counted by height band | v2.16az; the line between "small" and "big" set from the numbers and shown to you |
| 26 | Terrace top meets the paving behind it surface to surface; no ground strip behind; rows solid to the ground; clean row ends | Not yet attempted | 0 | first cause found: rows are set in whole 0.45 m steps from survey and river bed, the paving follows the ground +5 cm on its own | v2.16az |
| 27 | Only the buildings' slabs may cut the ground with solid operations (proposal file) | Rule noted | — | — | v2.16az |
| 28 | Fixes must be general rules, so a new masterplan gets them automatically (old fixes too) | Partly | 1 | script audit: one older fix tied to element IDs (6 frame beams) | made a general rule in v2.16az |

## Older items still open (28 Nov handover)

| # | Item | Status | Next |
|---|---|---|---|
| 29 | Market stall colours (ASSUMED) | Waiting on you | not re-checked since 28 Nov |
| 30 | Kiosk direction | Waiting on you | not re-checked since 28 Nov |
| 31 | Two bridge-stone decks float at their low end (abutments) | Waiting on you | not re-checked since 29 Nov night |
