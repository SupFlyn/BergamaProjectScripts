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
