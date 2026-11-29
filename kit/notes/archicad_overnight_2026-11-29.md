# Archicad model: the overnight rounds, 28 to 29 Nov 2026

This note continues `archicad_handover_2026-11-28.md`. It covers the rounds between 28 Nov 19:16 UTC and 29 Nov 02:30 UTC.

Aras asked at 19:16 UTC: "build every single object that is in masterplan into the 3D ... make it perfect till morning dont wait for my input". At 19:35 UTC he added: "get as far as you can tonight".

All times are UTC. Every number was measured on the Desktop (logs in `Project Files\logs\`) or read in the code, unless it says ASSUMED.

## 1. Start here

| Need | Where |
|---|---|
| Newest checked model | Desktop `Project Files\archicad\Bergama_AC_v2.16au.pln` (master), plus `_proposal` and `_context` |
| Build script | `kit/scripts/bergama_acbuild_v2_16au.py`, main 17f4991 (PR #791), blob cc5184e5784f4be127ad57b2c8328836047c4000, 1,060,664 bytes. Line 40 (`VERSION`) describes every version. |
| Versions on main | v2_16an, ao, ap, aq, ar, as, at, au. The oldest slot is reused for the next version: next is **v2.16av**, which replaces v2_16an. |
| PictureTrace | `kit/scripts/bergama_picturetrace_v1.py` (PR #784). It writes `cached\bergama_masterplanbase\pictures.json` (1,421 pieces from 107 pictures). |
| Build | `bergama_build_next_v9.py build --from Bergama_AC_v2.16au.pln --acbuild bergama_acbuild_v2_16av.py`. Builds always go into the existing files, never empty ones (Aras 28 Nov 18:19 UTC). |
| Build time | About 26-27 min for all 3 files. The master reopens in 85-92 s and its 3D window opens in 29-38 s. |

The version names stay lettered until Aras has seen the 3D.

## 2. What each round did

| Version | PR | What changed | Result on the Desktop |
|---|---|---|---|
| v2.16ao | #785 | His pictures traced and built in place: kesin yesil, belki yesil (paving and pink rubber), iskele, circulation, teraslar, croplands. bank and dinlenme became timber decks (dinlenme with picnic tables). cocuk park became a rubber surface with 12 stand-in play units. Stones became stand-in boulder objects. Park lamps are at least 12 m apart and benches at least 6 m apart. Rosemary boxes became planted areas. | Pictures 57-99 % built. Stalls 50/52, parasols 38/38, 539 lamps. A GDL part re-send orphaned 5,707 shrubs and 6,246 reeds. |
| v2.16ap | #786 | A steel eave ring slab per building. GDL parts are sent only when they changed (PART_TOK). Small reed beds get one clump. Rosemary stands on the lowest ground. | 0 no-body objects, 0 doubles. The ring covered only 17-65 % of its band. |
| v2.16aq | #787 | The ring got its own material with priority 950. Mesh holes under 0.05 m2 are dropped. Crossing mesh outlines are made valid (partly). No rosemary in the river. | The 5 rings are whole. 52/64 wall-top spots closed. |
| v2.16ar | #788 | Slanted roof frame members keep their vertical depth (`_beam_v`: a Beam's height is square to its axis). | 62/64 wall-top spots closed. |
| v2.16as | #789 | Reeds, boulders and objects in the river stand on the built river bed surface (`_rb_z`: a TIN through the bed mesh's own points, using shapely Delaunay). Boulders sit on the reed-bed digs and rise their height over the ground at their middle. | Floating objects 57 -> 20 (reeds 24 -> 2, boulders 15 -> 0). |
| v2.16at | #790 | Archicad mitres beams whose ends meet at one point, and the mitre runs on by (width/2)/tan(angle/2). A beam end that meets another at under 53.13 deg now stops 5 mm short. Kept beams are re-stamped at the end of each pass. 6 falsely locked members were released (`JOIN_FREE_FP`). | Run-outs over 0.30 m 148 -> 8. Worst member outside a building outline 3.52 -> 0.27 m. 0 locked. |
| v2.16au | #791 | A self-crossing mesh outline is tried with every neck width, then plain buffer(0) (`_ring_buf0`). | The context cover at 30504.8,31509.3 is made whole. 0 refused meshes in all 3 files. |

Check logs: `check_v2_16ao` ... `check_v2_16aq_2026-11-28.txt`, `check_v2_16ar_2026-11-28.txt`, `causes_v2_16ar_2026-11-28.txt`, `check_v2_16as_2026-11-28.txt`, `locked_v2_16as_2026-11-29.txt`, `beam_join_test_2026-11-29.txt`, `check_v2_16at_2026-11-29.txt`, `refused_context_mesh_2026-11-29.txt`, `check_v2_16au_2026-11-29.txt`.

## 3. State of v2.16au (measured)

- 0 objects without a 3D body, 0 doubles and 0 locked elements in all 3 files.
- 0 refused meshes. The only FLAGs are the known ones: 1 crossing house outline, 26 ground tiles, rosemary ASSUMED, and no library object for kiosk, parasol, planter or stall (Aras provides these).
- Built elements match the design: walls 62/62, eave ring 5/5, steel roof frame 211/211.
- Floating more than 0.02 m in the proposal file: 20 objects.
  - 16 people, at most 0.093 m (Man Walking at 31020.89,30925.56).
  - 2 reeds, at most 0.057 m.
  - 1 tree and 1 shrub. The shrub floats 0.141 m at 30001.75,32270.13.
- Buried deeper than their own height: 17 objects (12 planters, 4 benches, 1 bike holder). They stand on steep steps by his v2.16ak rule ("keep all, set into the ground"); a bench at 30006.27,32260.55 is up to 1.1 m under the cover at its middle.
- The 82 stepped blocks in the river do not float: their bottoms lie inside the solid river bed body (JOB 9).
- Wall-top closure is 62/64. The 2 open spots are both at the N1 corner on wall A2757674 (5 and 10 mm). They come from a 0.093 m raised eave stub (BFF0EA34) that meets an almost in-line member at 0.5 deg; Archicad's mitre run-out of 0.26 m cuts the wall top. 8 of 320 members dip 2-15 mm under a wall top.
- Remaining mitre run-outs: 8 are over 0.30 m, the worst 2.40 m. All of them are near-straight continuations (0.0-0.5 deg), so the run-out lies along the next member. A 5 mm cut there would leave a slit in a straight run, so they were left as they are.

## 4. Morning list (for Aras)

1. **Bridge decks:** 2 bridge-stone decks (kopruler) float at their low end. 17CCF19B is 2.6 m over a street at 31390.00,30616.25, and 6E764B92 is over the river at 30646.94,31252.63. Each deck top is set at the highest bank under it. Do they need abutments or piers? That is his call.
2. **Two unknown symbols:** cocuk park at 29803.58,32519.32 (10.2 x 2.3 m) and begum alan at 30586.07,31342.83 (7.0 x 5.8 m). He agreed to look at these this morning.
3. **Not built yet:** the shade sail and 4 tents drawn on the dinlenme decks, because their positions inside the picture are not traced, and the minarets, which have no part.
4. **Stand-in objects:** play units and boulders are AcBuild's own GDL stand-ins. They stay until the research objects arrive (prompt v8: `/mnt/project-files/research/archicad_objects_2026-11-28/PROMPT_archicad_objects_v8.md`).
5. **Paint order:** 27,293 m2 of pale kesin yesil is kept as green. Inside circulation, the yesil_alanlar under it won at 31120.89,31047.62. Which layer should win there?
6. **People:** 2 section-only people stand in the river bed under 0.30 m of winter water.
7. **Small items:** the survey stair 823CC4E3 has one corner off the ground tiles at 30823.92,31249.79. 39 tiny sazlik pieces have no reed.

## 5. How to run a round (what worked tonight)

1. Check on the Desktop (Remote Control): a float/sink sweep, closure at the 64 wall-top spots, 0 no-body / 0 doubles / 0 locked.
2. Probe the cause of every fault before changing code. Each fault tonight had a measured cause: a re-sent GDL part, a beam height square to its axis, the analytic bed against the mesh, Archicad's mitre, a crossing outline.
3. Write one lettered version: `git mv` the oldest slot to the new name, copy the newest file over it, patch, then run `python3 -W error -m py_compile` and `ruff --select F,E9`.
4. Push to the branch, open a draft PR, mark it ready, squash-merge, then build `--from` the newest files and check again.
