# Finals after river8: what to change per picture (state 25 Dec 2026)

Order: convert river8 (convert_river7.ps1 as pattern), join the site objects (bergama_site_objects_join_v2.py), river banks (bergama_ue5_river_banks_v3.py), then the jobs below. No figure nearer than about 4 m. Cameras are frozen unless noted. All additions are named with each picture.

| Picture | Job (last test) | Size | For the final |
|---|---|---|---|
| h1 | h1_r2_hub_stream | 4095 x 1969 | ramp people muted red / dark blue, tone differences of the stone halved, hub_glass_v1 |
| h2 | h2_r3_hub_west | 2277 x 1205 | as before: group spread, bench person away, planter filled (addition), hub_glass_v1, rooms brighter, timber wall one step lighter, 1-2 people behind the upper glass (addition); ramp people already in stronger colours |
| h3 | h3_r5_hub_entrance | 2277 x 1205 | as h2 for glass, rooms and people; light railings and front pair are done |
| n4 | n4_r6_panel, view A9 (frozen) | 3115 x 1788 | town grey one step up to about 150 of 255 (A9: about 125); title panel 84 % wide, 3-21 % of the height |
| n5 | n5_r4_begum_river | 4095 x 1969 | title panel 80 % wide, 3-19 %: roofs below 21 %, extra height as sky; walker at least 12 m away, darker clothes; flower groups denser; stones closer and higher; white plaster in the sun a little lower; no invented bench |
| n1 | n1_r4_begum_hall_dusk | 2277 x 1181 | accepted (r3); r4: the two front men wear different clothes, cushion under the front man at the right |
| n3 | n3_r13_hub_hall (light and camera of r7, frozen) | 2277 x 1205 | light of r7: warm sun spots, nothing burnt out; r8 to r11 dropped; empty chairs keep their cushions; seats corrected in r12, front man on the chair at the right in r13 |
| n7, n8, n8b, n10 | n8_r4_n6_cafe, n8b_r4_n6_library, n10_r4_n6_lab | 2277 x 1070 | n10: two people with stethoscopes replaced by lab staff without them, lawn outside one step darker |
| n9 | | 4095 x 1247 | more flowers and taller grasses at the lower edge, rooms glow a little more |
| n11 | | 2960 x 643 | one step brighter |
| n12 | n12_r5_hub_reading_room | 2277 x 1205 | accepted (r4); r5: front reader sits upright, no longer leans into the table top |

Findings
- Hub upper glass mirrors only the underside of the timber roof (rays followed in h2 and h3): brown is right, no sky reflection to invent.
- Hub roof from above: at 16:36 on 15 Nov all roof faces get the same light (spread 3 %), at 14:00 about 20 %.
- Site file river7: lawn ends 17 - 20 cm above the meadow bank before Begum's building (dark line); broken triangles of the existing ground at site x -667 to -646, y 760 to 812.

- river_banks_v2 took the platform top away round the hub (pit 5.5 m deep outside the glazing); v3 cuts only over floors and inside the rooms. After river8: run the ground check along the glazing again (hub: 0 cells lower than 0.10 m).
- Begum's building, river7: paving 0.11 to 0.56 m under floor 0.00 outside several glazed walls (levels of the file).
- Seats: check_seats.py measures every seated figure against the chairs and table tops of the file; run it after every change of a people list.
- Finals: make_finals_v9.py writes f_* (finals) and p_* (960 previews); queue in FINALS_QUEUE.csv; cut, JPEG 97 4:4:4 under 7 MB and folder finals_river8 with deliver_final_v1.py. n2 is 2277 x 1181 (sizes from HANDOVER.md).

River8, notes of the coordinator (25 Dec): banks become one even slope: check the bank rule again after converting (up to 37 degrees grass, steeper set stones) and rerun river_banks_v3; old ground under the concrete bed lies 0.30 m lower: check the offset of the lowered ground copies and of the bed split; N6 ground is in it; new context export context_ka_c6 comes with it.
Order: convert, ground and seat checks, RIVER = 8 in make_finals_v9.py, q_* (480 px, all outside views) compared with the river7 pictures, p_* (960 px), then f_* after the go.

Built into the jobs and tested at 960 px (p_*, river7), 25 Dec: h1 ramp people red / dark blue, stone tones halved; h2 family apart, bench person away, planter filled with green plants (shrub_03, periwinkle; the kinds were changed after the last picture, look at the planter in the first river8 preview); h2 and h3 rooms brighter, timber wall lighter, people on the upper balcony at the railing (behind the glass only the top of a head would show); n5 walker on the far bank (35 m), flowers denser, stones closer and higher, plaster lower, extra height as sky; n9 taller grass, few small flower groups and scattered single flowers, rooms warmer; n10 man in a lab coat (rb_lab_coat_m01, stethoscope part left out), woman standing 1.4 m beside him (now rb_stand_f03), lawn darker.
n4 town grey and n11 one step brighter: seen at 960 px. n4 renders only view A9 now (the site picture ignores views= and renders every view in the list).
People lists of the finals: W1f, A2f, T2f, I10f. Heights of T2f and W1f are for river7: check again after river8.

N6 inside finals, 25 Dec 2026
- n8b library: accepted as final.
- n10 laboratory, n7 open way: INTERIM finals. Render both again on the N6 ground of river8 (flat bare meadow, pale trees, empty horizon, shrub on the path, almost white grass). n8 cafe: judge the outside too.
- n9 and n11 stay tests until the N6 ground of river8 and the confirmed place.
- No figures with headscarves (rule of 25 Dec): rb_stand_f02 is out of all lists (swap_figures_v1.py) and of the crowd (masterplan_v12) and lies in cached\bergama_ue5\people_not_used. Look at the exchanged figures in the first river8 tests: h1 group (rb_walk_m01), h2 and h3 terrace and upper balcony (rb_stand_f03, rb_bench_standing_m02), n9 meadow pair, n4 crowd.
- New N6 model (build 6): wood grain along the rails with n6_grain_split_v1.py + timber_along_v1; glass with fine mirror dots (fine_pane_v1), needed at full size.
- n7: man in the hood in a lighter jacket (one_jacket_v2; v1 also coloured the thighs).
- n8 with the fine glass stopped twice with a graphics driver error at the same tile: r.PathTracing.DispatchSize 160 instead of 512 in make_finals_v9.
- After each final: check_final_v1.py <final> <test> 3 <edges png>, look at people behind glass at full size, then deliver_final_v1.py.
- n10, version on the real ground: jumper of the man at the right in a muted grey-green instead of red; his hands over the bench top with a sample tray before him, not at the corner of the bench.
- Trees: TREE_TABLE_v1.md (species, models, per view). Real species models are wanted instead of the stand-ins; nothing changed yet.
N6 level (note of the coordinator, 25 Dec 2026): the floor level of N6 on the site changes from 50.40 to 50.20 m, 0.20 m lower (corrected by the coordinator the same day, not 50.00); the model stays the same.
- HOLD every N6 picture that shows the site (site from above as far as N6 is in it, N6 title, park side, open way, cafe, laboratory) until the site export AFTER river9. river9 still has ground made for 50.40. Hub and Begum views do not wait.
- Then place N6 with its cameras, people, tables and lamps 0.20 m lower together, from one constant.
- Today the N6 jobs stand without the site (PLACE = 0, 0, 0 in n6_view_v4), so nothing in them carries 50.40. The render script has PLACE z 49.102 for the older N6 models (n6, n6v115, n6v115b): check what that zero point is before using it.
- n7 on the real ground: the path goes on behind the paving and does not end in tall grass. White shape with straight edges behind the bridge railing right of the middle: cause not found (perhaps cloud through or mirrored in the glass); check it there.
- Hooded man rb_walk_m03 is out of all lists (swap_figures_v2.py), folder in people_not_used.
- Next tree round (coordinator): plane trunk about twice as thick, crown rounder and broader than high; olive leaves denser and a second variant with the trunk sunk deeper for smaller trees; every tree turned, mirrored and scaled differently; copies of the same man in other jacket and trouser colours and another walking direction, never two in the near half of one picture.
Car bridges (note of the coordinator, 25 Dec 2026): the three big bridges of masterplan 125 are car bridges: grey asphalt with a dashed white centre line, no wood or paving, railings from the objects IFC, nobody walking in the middle of the road, cars only if a free model is there (none in cached).
- Measured in river7 (smallest rectangle round the slab): middle bridge 9.95 x 92.91 m at survey 30647.3 / 31252.4; east 10.10 x 99.87 m at 31404.1 / 30634.5, a second slab 11.75 x 69.42 m at 31347.0 / 30699.9. West, 30390.6 / 31592.5: only river bed and water within 14 m, no bridge in river7. Material today: "Bergama bridge stone".
- Sight lines: n4 shows all three places. h1, h2, h3, n3, n5, n12 none. n1: the middle one lies in the direction of the right-hand glass doors, 289 m away, not to be made out in the 960 px picture (dusk, trees not counted in the test). Check again with river8.
- To do with river8: asphalt and dashed line on these slabs in n4.
Trees: make_finals_v12 (real_trees_v3, real_trees_in_views_v2, figure_looks_v1). The masterplan n4 does not mirror its trees yet.