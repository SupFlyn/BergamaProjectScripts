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
- Finals: make_finals_v4.py writes f_* (finals) and p_* (960 previews); queue in FINALS_QUEUE.csv; cut, JPEG 97 4:4:4 under 7 MB and folder finals_river8 with deliver_final_v1.py. n2 is 2277 x 1181 (sizes from HANDOVER.md).

River8, notes of the coordinator (25 Dec): banks become one even slope: check the bank rule again after converting (up to 37 degrees grass, steeper set stones) and rerun river_banks_v3; old ground under the concrete bed lies 0.30 m lower: check the offset of the lowered ground copies and of the bed split; N6 ground is in it; new context export context_ka_c6 comes with it.
Order: convert, ground and seat checks, RIVER = 8 in make_finals_v4.py, q_* (480 px, all outside views) compared with the river7 pictures, p_* (960 px), then f_* after the go.

Built into the jobs and tested at 960 px (p_*, river7), 25 Dec: h1 ramp people red / dark blue, stone tones halved; h2 family apart, bench person away, planter filled with green plants (shrub_03, periwinkle; the kinds were changed after the last picture, look at the planter in the first river8 preview); h2 and h3 rooms brighter, timber wall lighter, people on the upper balcony at the railing (behind the glass only the top of a head would show); n5 walker on the far bank (35 m), flowers denser, stones closer and higher, plaster lower, extra height as sky; n9 taller grass, few small flower groups and scattered single flowers, rooms warmer; n10 man in a lab coat (rb_lab_coat_m01, stethoscope part left out), woman standing 1.4 m beside him (rb_stand_f02), lawn darker.
n4 town grey and n11 one step brighter: seen at 960 px. n4 renders only view A9 now (the site picture ignores views= and renders every view in the list).
People lists of the finals: W1f, A2f, T2f, I10f. Heights of T2f and W1f are for river7: check again after river8.
