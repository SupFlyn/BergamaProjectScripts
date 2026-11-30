# Canopy rules (AcBuild v2.18 CAN_MODULAR, 30 Nov 2026)

Aras, 30 Nov 2026 15:50-15:51 UTC: "We need to make canopies modular according to rules and according to a proper idea";
"the thing you make needs to consider architectural rules aswell and proper design language and proper design rules".

## The idea
Each canopy is one field of a single module, an equilateral triangle. Six modules meet at every node, and every third
node is a LOW node. The six facets around a low node fall to it, so each low node is a shallow inverted hexagonal
umbrella. Rain runs down the Y column that stands under it. The other nodes are the high ridge points. The structure,
the drainage, the skin and the rooms all follow this one grid.

## Design language (Aras, 15 Nov 2026, reference image)
- A folded roof of flat triangle facets: a thin light skin running out to knife edges.
- A timber louvre layer under the skin, following the facets.
- Y-shaped steel columns on a regular bay.
- Some bays closed as glazed rooms; timber planters.
- Minimal folds, no extreme angles (Aras 15 Nov 20:06 UTC).

## Rules
| Rule | Value | Source |
| --- | --- | --- |
| Headroom under the lowest structure (the Y fork, not only the skin) | >= ground + 2.30 m | DfT Inclusive Mobility 2021 s.3.2: "Generally, this should be a minimum of 2300mm" |
| Room floors and canopy underside above flood | >= Q500 + 0.60 m | Environment Agency: floors "at least 600 millimetres ... above the estimated flood level" (applied to Q500) |
| Module | equilateral triangle, 6.0 m side; 3.0 m half module where a canopy holds fewer than 6 whole modules | ASSUMED (a 60 x 100 mm multimodule; the modular-coordination standard is UNVERIFIED) |
| Grid | one grid per canopy; canopies drawn touching share it; first axis along the longest side, origin on its first corner | ours |
| Built outline | whole modules only, those whose centre lies inside his kanopi line (the edge moves up to about half a module) | ours |
| Fall | high nodes 0.6 m over the low nodes next to them (x module / 6 m); no facet plane or edge steeper than 8 degrees | 0.6 m ASSUMED; 8 degrees = Aras 20:06 |
| Drainage | every facet falls to its umbrella's low node; the column under it carries the downpipe; a low tip with no column is a rain spout | ours |
| Columns | one Y column per umbrella (low node), on the node where its 0.6 m plate stands whole inside, else 1.2 m in; at least 4 m apart; a one-module tip gets one only if no column is within 10 m | ASSUMED |
| Y arms | 2 arms along the grid axis, ending inside the frame members 2.5 m out | ASSUMED (v1.28) |
| Frame | one steel member on every module edge | v2.16 |
| Louvres | one panel per module: slats along the grid axis, a whole number per module height (about 0.6 m) | ours |
| Glazed rooms | whole umbrella hexagons only; glass under the ridge members, so the canopy is the room's roof; floor >= Q500 + 0.60; ground fall under it <= 0.50 m; walls >= 2.40 m; an open umbrella between two rooms; at most 1 umbrella in 4; only in a canopy of 2 or more whole umbrellas | ASSUMED |
| Door | one level door (sill 0, 1.2 x 2.1 m) per room, in the side facing the nearest canopy edge | ASSUMED |
| Planters | one 2.4 x 1.0 m timber planter in each open whole umbrella, in its module on the +v side | ASSUMED size (v1.28.2) |

Settings live at the top of the CAN_MODULAR block in kit/scripts/bergama_acbuild_v2_18.py. CAN_MODULAR = False builds the
canopies as before (his outline, ear-clipped facets).

## More interesting (CAN_LIVELY, Aras 30 Nov 19:58 UTC "We need to make canopies more intresting")
| Rule | Value | Source |
| --- | --- | --- |
| Wave roofline | every umbrella lifted by a smooth wave along the grid axis, up to 0.8 m, one crest every 42 m | ASSUMED (design intent) |
| Toward the river | + up to 0.8 m within 40 m of his river outline, fading out | ASSUMED |
| Lifts only | clearances still hold; no facet over 8 degrees | as above |
| Module mix | per umbrella one glass skylight module and the opposite timber module, turning one step per umbrella along the axis (pinwheel); the rest white skin | ours |
| Planted roofs | an umbrella over a glazed room is planted (extensive green roof) | ours |
| Steps on slopes (v2.18aa CAN_STEP) | umbrellas whose ground lies in one 1.5 m band share one roof; a canopy on ground falling more is built in level parts on the same grid, each umbrella whole, stepping down | 1.5 m ~ an 8 deg roof between two umbrellas 10.4 m apart (1.46 m), CALCULATED |
