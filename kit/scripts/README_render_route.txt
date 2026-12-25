BERGAMA RENDER ROUTE: from an Archicad file (.pln) to a picture. 23 Dec 2026
R = C:\Users\Administrator\Downloads\Bergama   (scripts, cached, output, logs, ue5 are links into "Project Files")
python = %LOCALAPPDATA%\Python\bin\python.exe -X utf8

0. TURN FILE (graphics card 8 GB: never two Unreal at once)
   File: R\output\bergama_ue5\GPU_BUSY.txt
   Before starting Unreal: if the file exists, is younger than 90 min and an UnrealEditor process runs, wait and look again every few minutes.
   Otherwise create it with your job name and start time. Delete your own file when your Unreal has quit, also after a crash. One turn: 30 min at most.
   scripts\_qa\ue_runner.ps1 does this by itself (it waits while any UnrealEditor runs, pauses 200 s after 25 min).

1. EXPORT  .pln -> .ifc   (own Archicad on a copy of the file, Tapir add-on; PORT must be your own Archicad)
   python scripts\bergama_ifc_to_glb_v3.py export PORT PROJECTNAME cached\bergama_ue5\ifc\<key>.ifc
   It checks PROJECTNAME against the open file. Writes <key>.ifc and <key>.names.json (element GUID -> library part name). Translator: "Exact Geometry".
   Exports what the file shows; hotlinked site content comes along when its layers are on.

2. CONVERT  .ifc -> .glb
   Building:   python scripts\bergama_ifc_to_glb_v3.py glb cached\bergama_ue5\ifc\<key>.ifc cached\bergama_ue5\ifc\<key>.glb
   Site only:  python scripts\bergama_ifc_to_glb_v3.py glb cached\bergama_ue5\ifc\<file with site>.ifc cached\bergama_ue5\ifc\<key>.glb site
   "site" needs <key>.glb and <key>.rooms.json first. It takes the layers starting with "Proposal - ", "Context - ", "Canopies - ".
   Out: <key>.glb (one mesh per element class + surface), <key>.rooms.json (zones, furniture), <key>_site.glb, <key>_site.json (plants),
        <key>_ground.json (ground height and surface, 0.5 m grid). About 50 s per site.
   Water: one season only, SEASON = "summer" in the script. Lines starting with FLAG = something left out or unread.
   Site faces further than SITE_M = 450 m from the building are left out; people are left out.

3. RENDER  .glb -> .png    (Unreal 5.8 or 5.9, project R\ue5\Bergama, path tracer)
   Script: scripts\bergama_ue5_render_v1_95.py
   BGA_ONLY = begum,hub,n6v115   BGA_VIEWS = S1,A1,C1,I1   BGA_LOOK = soft | day | sun | blue   BGA_PALETTE = board2 (default) | board_warm | board | ref | v4 | now
   BGA_PX = width, default 1920   BGA_PY = height, default 1080   BGA_SPP = samples   BGA_STANDINS = 1 | 0   BGA_PLINTH = 1 | 0
   In the script: CAMS (cameras + purpose), PALETTES (all colours), LOOKS (light), SITE_RULES / RULES (Archicad surface -> material), PLACE and ROT (building frame -> survey).
   A new model needs: its <key> files from step 2, a CAMS block, a PLACE and a ROT line.

4. LAUNCH
   Put job files (*.py) into cached\bergama_ue5\dev\in, then: powershell -NoProfile -ExecutionPolicy Bypass -File scripts\_qa\ue_runner.ps1
   Every job gets its own fresh Unreal (ue_start.ps1 starts it, ue_watch.py runs the job and quits). A crashed job is tried once more.
   A job file = content of cached\bergama_ue5\dev\ran\s01_def.py + one line, for example:
   go(look='soft',only=['begum'],views=['S1'],px=900,spp=64,out=os.path.join(UEC,'dev','pic','mytest'))
   Text output: dev\out\<job>.txt. A job with 1-4 views takes 3 to 5 min, most of it loading.
   SHARED FOLDER: the runner takes every job in dev\in. A second job line must use its own folder or wait until dev\in is empty.

5. RESULTS AND CACHES
   Pictures: the "out" folder, with log.txt and cameras.csv (file + survey coordinates, bearing, lens, eye height, model, palette).
   Finals: python scripts\_qa\ue_final.py <folder> copies them to R\output\bergama_ue5\final under the board slot names.
   Caches: cached\bergama_ue5\{ifc, textures, plants_polyhaven, furniture_polyhaven, hdri}. Poly Haven files are free (CC0).

CHANGES bergama_ue5_render v1_52 -> v1_53
- trees placed so their shadow falls on the walls; darker lawn in patches; shrubs; paving with joints and kerb
- Poly Haven stand-in furniture at the places of the Archicad pieces; one building and side per pass
CHANGES v1_53 -> v1_54
- real site from the Archicad files: terrain, river, paths, canopies, planting places, street furniture, neighbours
- new cameras S1 / A1 / C1 / I1, one purpose each; N6 = v115; cameras.csv with survey coordinates
- all colours in one table (PALETTES); default board2 = WATERSCAPE reference table
- new light "soft": low sun, streaked sky, light haze, peach horizon; the sky photo is made paler and lights the scene and the water with the same tone
- real water, neighbours pale, tree trunks brown-grey, leaves grey-green
- plants whose model stood beside its zero point corrected; same trees in every picture; grass follows slopes
- chairs and round tables are the Archicad pieces again; light panels slim
- lighter on graphics memory (section 6); waits until textures are built before rendering
- all pictures 16:9, default 1920 x 1080; sky brighter with streaked clouds and warm horizon, soft low sun as a part of the sky light, rooms glow warm in outside views
- added life: plants, pots, filled planters, outdoor tables, tableware, lamps, shelves with objects (LIFE; free Poly Haven models)
- ceiling panels as slim strips; grass and river bank calmer and greener
CHANGES bergama_ifc_to_glb v2 -> v3
- loose furniture in its own meshes, listed with place, size, turn
- site part: terrain, water of one season, canopies, street furniture, neighbours; plants listed with place and height; ground height table
- "site" mode converts only the site
- ground above floor level cut out inside the building; added concrete plinth under the floor edge (named SITE-Plinth-ADDED); open edges of the ground sheet closed

6. MEMORY RULES (8 GB card; measured on hub S1 with full site, 1080 x 720, 64 samples, 23 Dec 2026)
   Before -> after: Unreal's own total during the render 5,516 -> 3,124 MB; empty editor 1,693 -> 361 MB; peak on the card by Windows 5,419 -> 5,130 MB
   (Unreal keeps reserve space); spill into normal memory at that peak 3,576 -> 2,170 MB; render 18.1 -> 18.8 s; set-up 141 -> 101 s.
   Sky 1,862 -> 374 MB: skylight cubemap_resolution 512, not 2048 (a 1k sky photo has no more detail); dome picture compressed (TC_HDR_COMPRESSED);
     only the sky in use is loaded (a small engine cube is the default of the sky material); plugin HDRIBackdrop off (-DisablePlugins).
   Editor buffers, off at start with -dpcvars (ue_start.ps1; project files unchanged): Lumen diffuse and reflections, virtual shadow maps, Nanite pool 64 MB,
     GPU particle textures 64. The path tracer uses none of them. They must be set at START: later the memory is already taken.
   One fresh Unreal per job: memory of old levels is not given back.
   Plants and grass are instances: 196,377 tufts cost almost nothing more than 126,419. Do not thin them to save memory.
   Full-size textures are few (166 MB); keep them at full size. Small table objects use 1k scans, large ones 2k, walls and floors 4k above 1300 px width.
   Measure: "rhi.DumpResourceMemory 120" and "rhi.DumpMemory" in the console, written to the Unreal log.

7. ADDED LIFE (not in Archicad)
   LIFE in the render script = one list per building: model, part, x, y, z, turn, scale (metres, file frame). BGA_LIFE = 1 | 0. BGA_PEOPLE is kept for later, no people yet.
   Every run writes "added life ..." to log.txt with all models and numbers: use it for the captions.

