# Node pictures with drawn people (N1 to N6)
One wide picture per node (188 x 94 m): our render of the block, flat white drawn people on top, three close-ups, the numbers and names of the masterplan legend.

Run on a Linux machine with Blender (bpy) in one working folder; `sc/` is a copy of `kit/scripts`. The models, the people and the trees are NOT in this repository: they lie in the project folder `final_review_2026-12-23/node_people_views/build` and in the library.

1. `cutall.sh`: cuts the blocks (window list inside: survey centre, two half centres, direction).
2. `tops.sh N2`, `topgrid.py`, `warp.py N2`: top view and masterplan on the same grid, to find what the model misses.
3. `ex_n2.py` + `extras.py N2`: pieces that are drawn on the masterplan and missing in the model.
4. `n2.py`: who does what where (x towards the water, y along the bank, metres). `low.sh N2` makes a quick check picture.
5. `passes.sh N2`: final render, twice (tree crowns off and on, so that people behind a crown show through).
6. `spots_n2.py`, `pts.py N2`, `cards.sh N2`: places of the labels and the close-ups.
7. `lab_n2.py`, `compose.py N2`: puts the sheet together as SVG and PNG. `save.sh N2` copies it to the project folder.

One heavy render at a time on a 16 GB machine.

Version 2 of N4 and N5 (27 Dec 2026), from site export 17: `mkprop17.py`, `mkprop17b.py`, `mk17.py` prepare the data.
- N4 (version 2 is NOT used, Aras keeps version 1; its people and label files are in the history of 27 Dec): `ka_low.py` cuts the south court wall of Kızıl Avlu and the roofs behind it low, `can_open.py` opens the first canopy bays, `cut4.sh` cuts the block.
- N5: `cut5.sh` + `tiles5.txt` cut the deeper block in ten tiles, `merge2.py` joins tiles of any size, `rmset.py do` removes two doubled table sets.
- N5 seat: `seat5.py` turns the timber seat by 180 degrees as on the masterplan and closes the lawn; `loc5.sh` + `paste5.py` render only that part again.

## N4 version 3 and N6 version 2 (27 Dec 2026)
- N4: `r4e.sh` = `clean4.py` (elements left out) + `cut4e.sh`, then `post4.py` on out/N4_a.png and N4_b.png, then `sh.sh N4`.
- N6: `cut6.sh` with `tiles6.txt` (188 x 117.5 m), `ghglass.py`, `extras.py`, `n6.py`, `passes.sh`, `post6.py`, `cards.sh`, `sh.sh N6`.
- `mk17b.py` = `mk17.py` with env `BLD` (building pickle) and `OUT` (json list of elements left out).

## Version 3 of N1, N5, N6 (2 Jan 2027): site 34, hub v13, community v16, N6 v26 export (= version 29), canopies v10
- `canbld.py` (canopy meshes), `bld10.py` (buildings), `mkprop34.py N5` (site export, furniture, surroundings), then `cutnew.sh N5`.
- N1 only: `fixn1.py` after every new cut. `local.py N5` lists the furniture of the model in metres of the block.
- `unp.py`, `under.py N5`: point of the model under a picture pixel; people who stand under a roof.
- `frame_N?.json` and the values UP, WM in `lab_n?.py` must fit each other. `chain6.sh` = all steps of N6 after the check picture.
- Muted red and yellow are set in `node_render.py`.
- N6 v3 and the new water: `mkprop34.py 34` also writes `crops34.json` (crops of the site model, drawn by `ex_n6.py`). River surface: set `WATER=<path without ending>`, a .npy with heights in metres and a .json with its `size` in metres, made from `plugins_2026-12-31/open_water/open_water_height_mm.tif`; `chainw.sh` renders N6, then N5 with it.
