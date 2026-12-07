# Aras's objects for the Archicad proposal file (27 Nov 2026)

Source files: uploaded by Aras in the thread "Perfect the Archicad model" (27 Nov 2026, 14:39 UTC). Research and picks:
`research/archicad_objects_2026-11-27/ANSWER_archicad_objects_v7.md` in the project files.

| object | his file | here | size (m) |
|---|---|---|---|
| planter | `folke_rectangular_planter.gsm` (native Archicad object) | `folke_rectangular_planter.gsm`, unchanged | 1.8 x 0.7 x 0.72 |
| parasol | `white-outdoor-umbrella.zip` (`white umbrella.fbx`, 1,650 triangles, 2 textures) | `gdl/market_umbrella_white.gdl` (+ `_tex.gdl`, `.png`) | 2.737 x 2.737 x 2.564 |
| kiosk | `food_vendor_kiosk_v2.glb` (232,187 triangles, 115 parts) | `gdl/food_kiosk.gdl`, 30,855 triangles (+ `_tex.gdl`, `.png`) | 2.267 x 2.728 x 2.769 |
| market stall | `U10-16C - Marknadsstånd - Väderskydd - 3D.dwg` (115 solids) | `gdl/market_stall_shelter.gdl`, 11,265 triangles, + `_2d.gdl` | 5.89 x 2.885 x 2.456 |

`gdl/objects.json` is the list AcBuild reads (`_setup_objects`, v2.16ai): per object its part name, files and true size.

`gdl/*.gdl` are GDL 3D scripts (VERT / VECT / EDGE / PGON bodies, one body per colour): sizes in metres, Z up, the
origin at the middle of the footprint on the ground, the long side along X. The kiosk's front (counter and sign)
faces -Y.

Colours:
- Parasol and kiosk: flat colours read from the object's own texture pictures (the mean colour of each triangle,
  grouped). The `_tex.gdl` versions carry the texture as well: every triangle has its own texture coordinates
  (`PGON{3}`), the picture (`.png`; for the kiosk one atlas of its 35 textures) goes into the embedded library as a file beside the part and the script names it. `objects.json` uses these versions.
- Market stall: the .dwg carries NO colours (all solids on one layer, colour by layer). ASSUMED from the look noted
  in the research answer ("Red steel shelter: double-pitched sheet roof on a row of posts with Y-struts, long timber
  table under the ridge"): the two table tops timber (0.72, 0.56, 0.38), everything else red steel (0.62, 0.12,
  0.11). The shades are ASSUMED.

`convert/` holds the scripts that made them (cloud only; they need trimesh, assimp-py, fast-simplification, scipy,
pillow, shapely, ezdwg):
- `conv_parasol.py <fbx> <diffuse png> <out.gdl> <this folder>`
- `conv_kiosk.py <glb> <out.gdl> <this folder> [triangle budget] [atlas px]`: small props are thinned per part
  (budget by the root of the part's surface, at least 48 triangles a part).
- stall: `dwg_solids.py <dwg> solids.pkl`, `sab.py solids.pkl sab.pkl` (the ACIS binary data of each solid),
  `stall_mesh.py sab.pkl <this folder> stall_solids.pkl 30 12` (`acis_mesh.py`: planes and NURBS faces to triangles,
  arcs in 30 degree steps, fillets smaller than 12 mm as one chord a quarter turn; 109 of 115 solids come out closed,
  the other 6 have open edges of about 5 mm at small holes), `conv_stall.py stall_solids.pkl <out.gdl> <out_2d.gdl>
  <this folder>`.

Tested in a scratch Archicad 30 file on the Desktop (27 Nov 2026, logs\check_objects2_2026-11-27.txt): all four go in through AcBuild's `_setup_objects` at these sizes; the textured parasol and kiosk were looked at in the 3D window (lettering readable, the right way round) and keep their flat colours in vector views.

## Plant objects (added 7 Dec 2026, AcBuild v2.18bu, switch PLANT_OBJ)

Converted on 2 Dec 2026 from the models Aras downloaded (project files `archicad_objects_2026-12-02_plants/`, INDEX.md
there has the method and the measured numbers). `gdl/objects.json` lists them with kind `plant_*`, their model size
(`a`, `b`, `zzyzx`, m), `triangles` and `ground_z` (the author's ground level above the lowest stem point).
AcBuild adds `MUL A / a, B / b, ZZYZX / zzyzx` in front of each script so the object follows the size it is placed at.

| objects | kind | triangles | model size (m) |
|---|---|---|---|
| `hedge_bush_a / b / c` | plant_hedge | 222 / 354 / 420 | 0.721 x 0.531 x 0.991, 0.664 x 0.652 x 1.145, 0.605 x 0.633 x 0.920 |
| `perennial_bush_a / b / c` | plant_perennial | 150 / 179 / 237 | 0.577 x 0.643 x 0.537, 0.710 x 0.716 x 0.577, 0.758 x 0.784 x 0.581 |
| `tamarisk_c` | plant_large_shrub | 1,055 | 1.602 x 1.242 x 1.311 |

Not tested in Archicad yet: whether the leaf cards' see-through texture (alpha) shows in the 3D window.
Not here: the oleander objects (source and licence not known) and the reed pack (not wired in).

Credits:
- This work is based on "Bush models pack (gameready, LODs)" (https://sketchfab.com/3d-models/bush-models-pack-gameready-lods-f2d9ffd3e6a94cf0b9464ccd66a4c2f8) by LOLIPOP licensed under CC-BY-4.0.
- This work is based on "Realistic HD French tamarisk (16/20)" (https://sketchfab.com/3d-models/realistic-hd-french-tamarisk-1620-b290cf50d8cb4cd1a479520cf063e9e7) by PlantCatalog licensed under CC-BY-4.0.
