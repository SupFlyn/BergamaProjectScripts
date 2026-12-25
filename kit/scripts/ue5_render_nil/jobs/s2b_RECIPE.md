# Recipe: wall surface with real shadows (brick sample s2b, 25 Dec 2026)

Picture: `output/bergama_ue5/nil/s2b/study_I1.png`. Judged finished by the project's coordinator on 25 Dec 2026.
All depths are drawing choices, not measurements.

| Need | Value | Where |
|---|---|---|
| Relief in the mesh, not only in the texture | 14 mm in total | `ue5_render_nil/make_brick_near_v1.py`, last line |
| Joints pushed back | mortar 9 mm behind the brick faces (scan alone: 3.4 mm) | same file, `target` |
| Mesh fineness | 1.2 mm grid, 2.20 x 1.20 m = 3,666,000 triangles | same file, last line |
| Main lamp | 12.5 degrees off the wall, upper left, 3,000 K, radius 2.5 cm | `ue5_render_nil/jobs/s2b.py`, `WARM` |
| Blue fill | 6 % | same file, `BLUE` |
| Camera | 50 mm, 2.2 m from the wall, height 0.60 m, f/5.6 | same file, `CAM` |
| Scan | medieval_red_brick, Poly Haven, CC0, tile 2.0 m, no tint | same file, `MAT["brick"]` |

Cost: 2 min for 1600 x 900 at 256 samples; graphics memory peak 6,585 MiB (all programs).

For our buildings (no brick walls are drawn): plaster 3 mm, stone courses and paving joints 4 to 6 mm (coordinator's values).
Use it only near the camera, because the mesh is heavy.

Trap: a colour texture imported for the first time in the same Unreal run renders as a grey check pattern.
Run the job a second time, then the texture is loaded from disk. (Confirmed 25 Dec with wd_t1: same job, second run, checks gone.)
