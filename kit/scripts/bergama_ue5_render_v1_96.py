# -*- coding: utf-8 -*-
"""Bergama Group 6: UE5 RENDER v1.78 (24 Dec 2026): pictures of the three buildings in their real site, one purpose per camera (CAMS "why").

REWRITTEN in v1.46 (v1.45 and older stay beside this file). Why, from the v1.45 log and pictures:
- the surface-grouped FBX mixed people, furniture and walls in one mesh -> the model now comes as GLB made by
  bergama_ifc_to_glb_v2.py (Archicad IFC, one mesh per element class + surface, people left out by library part name);
- building meshes were traced as their reduced Nanite stand-in (plants were fixed in v1.36, the building never was)
  -> Nanite off on every building mesh, state logged;
- the scans' normal maps were never wired in -> one triplanar material with colour, roughness AND normal;
- one lost connection turned wood, metal and concrete into flat paint -> scans are read from the disk cache first;
- light: a photographed evening sky (Poly Haven, 32-bit) lights and fills the sky; its brightness is scaled to a target
  illuminance and its brightest side is turned to the real evening sun azimuth (NOAA, 21 June);
- rooms are lit by ceiling panels placed from the real Archicad zones (IfcSpace), not from a blind grid of bulbs;
- glass is thin clear glass (Thin Translucent) with no glow of its own;
- cameras stand upright (pitch 0), framed with the lens shift, from the CAMS table;
- lawn: instanced (one actor), so 50 000 tufts take seconds.

v1.78: reed belt up to 3 m deep, dense at the water and thinning out behind; bush groups 1 per 32 m2 (was 48);
handles on the glazed doors, and a middle joint where one pane is wider than 1.5 m (<key>_doors.json; additions, not in Archicad).
v1.91: standard for all pictures: denoiser network OIDN High Quality (NNEDenoiser.Asset 3) and 512 samples; the Balanced network left speckles behind glass even at 512 (Aras 24 Dec "renders have too much noise");
cycle path and bridge stone with the rows of the stream edge blocks (8628fb8d); the bridge stone had fallen to the terrace stone;
v1.90 (Aras 24 Dec "renders have too much noise"): a camera may carry crop (left, top, size as shares of the picture), spp and cvars of its own: cut-outs at final sharpness for noise tests;
CFG tiles = n renders one picture in n x n overlapping parts that Unreal joins (print sizes on 8 GB graphics memory; bird's-eye title picture 3115 x 1850);
v1.96: writes the outside models that stand in the scene, with number, author and licence, into the log (lines MODEL); pictures as with v1.95;
v1.95: hooks KEEP_FREE, EXTRA_PLANTS and CFG "edge_tree" for the N6 view script; pictures of the other buildings stay as with v1.94;
v1.89 (Aras 24 Dec "find better bookshelves"): book rows of the library shelves (bergama_ue5_library_shelves_v1.py): heights vary more, steel bookends where a row stops before a gap;
v1.88 (Aras 24 Dec "add things like salt and pepper, napkin holder"): every round table of a dining room or cafe carries a small set (shakers, napkins, oil and vinegar or a vase); additions, not in Archicad;
v1.94: the sky photo seen by the camera (BACK) is fetched when it is not on the PC; an error clears the busy mark of the dev watcher;
v1.93: Unreal 5.9 and newer: r.RayTracing.Nanite.Mode 0 (1 closes Unreal 5.9.0 at render start, driver error 8007000E, found on Nil's laptop); then every mesh of the level is checked to be without Nanite; 5.8 unchanged;
v1.92: parchment sheets and scrolls on the tables of a workshop (CFG "sheets"); additions, not in Archicad;
v1.87: books before seated readers only (<key>_books.json, bergama_ue5_reading_books_v1.py); additions, not in Archicad;
v1.86: court: low plants and flowers along walls, round post feet and at the front (<key>_court.json, bergama_ue5_court_planting_v1.py), lawn there less even; additions, not in Archicad;
v1.85: promenade paving lighter, long slabs 150 x 50 cm (values of the stream edge blocks, 24 Dec);
v1.84 (Aras 24 Dec "sky view needs some work on"): dusk look: seen sky darker and bluer, clouds stay, daylight on garden and paths lowered to the same level; lamps unchanged;
v1.83: ground tones of the stream edge blocks (promenade, side paths, kerb, road, bridge, railing): the table board2 had no row for the promenade and fell back to a darker grey;
  river water of the stream edge blocks (colour grows with the depth measured in the site model); river bed concrete and earth bank by their building materials
where the site file has them ("Bergama river bed concrete", "Bergama ground"), else as in v1.81.
v1.82 (Aras 24 Dec, pins): evening sky with real clouds and a warm horizon in the hall windows (photo scythian_tombs_puresky at 4K, glow turned into the big window);
cups and plates only before seated people, empty tables stay bare (all buildings, inside and outside); the hub's leaning roof posts and canopy supports in timber (file: light grey paint).
v1.81 (Aras 24 Dec "here looks bald"): every open lawn in an outside picture carries meadow grass, ground plants and single bushes, four leaf tones, a few added trees; seats stay free; groups cover more of the slope, a third kind of shrub, longer meadow patches, larger stones; inside pictures: planting only within 70 m before the windows, no big bushes or added tamarisks (graphics crash 24 Dec 16:35).
v1.81 test setting: flat river bed under water = worn concrete (values of bergama_ue5_edge_blocks_v1.py), slopes = earth bank; reeds only on the bank, few stones, none on the bed.
v1.80 (Aras 24 Dec "better and more detailed greenary"): dense overlapping drifts zoned by distance to the water, tall grass between them, meadow patches in the lawn, a reed belt along the
whole bank, stones at the water line; all additions, not in Archicad.
v1.79 (Aras 24 Dec, pins): photographed sky (kloofendal, Poly Haven) instead of drawn clouds; glass mirror weaker and soft (no hard bands); frames and hand bar on the tall glass walls of the
N6 hall, glass railing on its open gallery edge beside the stair; trees set by species of the planting list, crowns near their natural width.

v1.77: people in the room pictures from <key>_people.json (bergama_ue5_people_v1.py): figures of the Microsoft Rocketbox Avatar Library, (c) 2020 Microsoft,
MIT License, on the drawn seats, with a cushion where the drawn seat is lower; stone blocks on the bank walls. Neither is in the Archicad files.

v1.76: all glass balustrades of N6 (146.7 m, list of bergama_ue5_extras_v2.py; v1 missed those that touch a tall glass wall); inside glass mirrors 9 % instead of 4 %.

v1.75: bank walls from their own file <key>_bank.glb beside the site model (bergama_ue5_bank_walls_v1.py), exchangeable; no plants on or in them. Provisional: the river walkways are being redesigned.

v1.74: clouds smaller, brighter, with softer torn edges; reeds in loose stands that thin out (were a straight hedge) and greener; more bush groups.

v1.73 (Aras 24 Dec, comments on the pictures): bushes and low shrubs in loose groups on all green areas, reeds along the water (greens(): Aras's own plant models, CC BY 4.0,
see GREEN); bluer sky with fewer, whiter, separate clouds; hub S1 and Begum S1 from the opposite bank, so the facade is seen; glass balustrades with metal cap, base shoe,
end covers, joints and green glass edges (sizes = drawing choices, places from the file: <key>_rail.json of bergama_ue5_extras_v2.py); window, door and wall glass drawn in the
inside pictures too: clear, a thin mirror share, the drawn sky stays visible (pane_material); book shapes on the hub shelves (<key>_shelf.json); ceiling boards smoother.

v1.72: soft room lights in rooms under 4 m: grid 2.4 m instead of 3.6 m, 1.95 m instead of 2.20 m above the floor (light patches on the ceiling of hub I2); hub I3 stands clear of the wall pier.

v1.71: "room" in a camera = times the soft room light for that picture (hub I3 3.0, N6 I3 2.5), lights higher in tall rooms, exposure of both milder so that the windows keep their sky.

v1.70: brighter exposure for the room views hub I2, I3 and N6 I3 in the soft look (the N6 lab came out too dark).

v1.69: timber ceilings and roof undersides as boards 14 cm wide and 4 m long with joints (drawing choice), grain of the scan calmer.

v1.68: inside pictures leave out only the panes of windows and doors; glass walls and balustrades are drawn, with reflection; N6 I2 stands past the desk.

v1.67: n6v115b = N6 with white plastered inner walls (default for N6); room cameras I2, I3 for hub and N6.

v1.66: wind ripples half as high in the river views, none in the title views (WIND).

v1.65: small wind ripples on the river, so that it catches the sky and does not mirror the bank like glass; hub S1 further east (x 82), where the upright bank face is hidden.

v1.64: thin timber slats of the canopies in fine timber (the coarse deck boards looked like bark on them).

v1.63: inside views: other part of the cloud pattern (CLOUD_SHIFT: gaps in both hall windows), evening sky clear blue instead of mauve; outside as v1.62.

v1.62: outside views: no drawn clouds low behind the roofs (CLOUD_LOW), so white roof edges stand before blue; begum_slim = Begum with the slim canopies.

v1.61: no straight seam in the drawn clouds (exact whole-number random values in the sky; the cloud pattern is a new one).

v1.60: outside sky as blue as in the hall windows and four times less haze before it; evening look with its own sky, lamps and white balance (warm lamps,
peach low in the high windows); daylight lamps back to 12 000 cd with 45 % soft fill (18 000 cd showed no clearer pools); begum T1 nearer with 28 mm (larger building).

v1.59: river views stand low at the water (S1) and along the stream (T1, title picture: cut 1920 x 1080 to 1.87 : 1, upper left calm);
they need the site files with the autumn water (bergama_ifc_to_glb_v5.py, then bergama_site_clean_v1.py). Pendants twice as strong, soft fill lower.

v1.58: sky inside darker and bluer, horizon hue weaker (6th value of sky), clouds stronger; soft look outside 0.4 step darker (white walls were clipped);
pendants: amber shade, stronger and narrower warm light.

v1.57: sky material did not compile in v1.56 (its default picture was of the wrong sampler type: black sky): the small light picture is the default now.

v1.56 (Aras 23 Dec 16:27 UTC, "we cant see the sky", "it does not looks like a sky"): inside pictures: the clear window panes are not drawn (BGA_PANES=1 = back),
so the camera sees the drawn sky and not the small light picture seen through glass; no haze inside; bluer sky inside (PALETTES "sky_in"); clouds with form and gaps.

v1.55 (Aras 23 Dec, comments on the test pictures): site models cut free under the floors (<key>_site_clean.glb of bergama_site_clean_v1.py: the dark
diagonal band in the hall); no glowing ceiling strips (BGA_STRIPS=1 brings them back), a soft fill without a visible source instead; every added lamp really lit;
added things only where they belong to the room and its drawn furniture: cart, chalkboards, loose tables, free-standing trees and baskets out;
light streaked sky, paler lawn, bike lane with an edge line; river and court cameras. Not rendered yet: light and sky values are first values.

v1.54: the real site (terrain, river with the summer water level, paths, canopies, planting places, street furniture, neighbours) from
<key>_site.glb / _site.json / _ground.json of bergama_ifc_to_glb_v3.py; no invented lawn, paved strip or random trees where it exists. Trees,
shrubs and reeds stand where Archicad has them (same height), drawn as Poly Haven plants. Water: clear, slightly rippled, reflecting.
New cameras: each has a purpose ("why"); "in": True = inside picture.

v1.53 (day look towards the six reference pictures; reads the models of bergama_ifc_to_glb_v3.py). Not in the Archicad models, added
here: trees, shrubs, ground plants, lawn, paved strip with joints and kerb, stand-in furniture.
- trees on the sun side, placed by calculation so that their shadow falls on the sunlit walls in the picture and their crowns stay out
  of it; one tree at the frame edge near each exterior camera;
- lawn darker, less saturated, in patches; shrubs and low plants along the paving edge and in the near foreground; a third kind of tree;
- glass by day with less mirror, rooms lit brighter when seen from outside (drawing choices, LOOKS "glass", "room_lux_out");
- paving slabs with joints and a kerb; paving flush with the wall foot (the dark line);
- close views 50 mm, f/0.95;
- stand-in furniture (Poly Haven, STAND_INS) at the places and sizes of the Archicad pieces. BGA_STANDINS=0 brings the Archicad furniture back;
- one building and one side (outside / inside) per pass, small GPU work packets: the 8 GB card crashed on N6 V3 before.

v1.51 (Aras 23 Dec 07:38 UTC, six reference pictures; notes in RENDER_TARGET_2026-12-23.md): a third look "day" (photographed
daytime sky, sun 35 degrees high, so trees and eaves throw shadows on the fronts and daylight enters the rooms); a close, low
view V5 per building, placed on the line of V1, f/2.8 and focused on the building so the background goes soft; cameras take
"focus" (m) and "fstop". The numbers of the day look are first values, NOT yet tuned on a picture.

v1.50 (Aras 23 Dec 07:35 UTC "we can use higher quality textures"): the scans show more of themselves (less palette
tint, more of their light-dark pattern, stronger relief), 4k for the scans in HERO_4K, pictures 2160 px wide by default.

v1.49: straight paved strip (bergama_ifc_to_glb_v2.py); dusk sky pulled from purple to neutral blue with a warm band at the horizon;
a tree group close behind the building; hidden garden lights at the nearest trees (blue look); whiter rooms, clearer view out;
fits an 8 GB graphics card (2k scans, fewer tufts).

v1.48: imported meshes are saved (a second start rendered an empty site); leaves and grass sampled at full size (their black
surround darkened them); light panels visible, lying in the slope of the ceiling; satin floors; calmer plaster and boards; new V1 for begum.

v1.47: lawn from short blades only (no seed heads, no tufts on the paving edge), calmer floors, perfectly smooth glass,
trees also in the gaps behind the building and a far tree line on the horizon.

Run in the Unreal Editor 5.8 of the Bergama project: UnrealEditor.exe Bergama.uproject -ExecCmds="py <this file>"
Settings by environment: BGA_STRIPS = 0 | 1 (glowing ceiling strips); BGA_PANES = 0 | 1 (window panes in the inside pictures); BGA_LOOK = blue | sun | day; BGA_ONLY = begum,hub,n6; BGA_VIEWS = V1,V2,V3,V4,V5 (V2, V4 = inside, the rest outside); BGA_SPP; BGA_PX (width, default 1920); BGA_PY (height; default 9/16 of the width); BGA_STANDINS = 1 | 0; BGA_PLINTH = 1 | 0
(plinth between the floor edge and lower ground, not in the Archicad model);
BGA_PALETTE = board2 (default: colours of the reference board Aras named) | board_warm | now (colours of v1.53) | v4 (board palette of 13 Dec) | ref (matched to the six reference pictures) | board (board colour scheme of 23 Dec) | board_warm (board, timber of ref): table PALETTES.
Reads   cached/bergama_ue5/ifc/<key>.glb + <key>.rooms.json, cached/bergama_ue5/textures, plants_polyhaven, hdri
Writes  output/bergama_ue5/overnight/<version>_<look>/<key>_<view>.png, logs/bergama_ue5_log.txt
Works when the log ends with "done (ok)" and 0 FLAG lines.
"""
import os, csv, json, math, glob, time, shutil, datetime, urllib.request, random, re
import unreal

VERSION = "v1.96"
ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
UEC = os.path.join(ROOT, *(("Assets",) if os.path.isdir(os.path.join(ROOT, "Assets", "cached", "bergama_ue5")) else ()), "cached", "bergama_ue5")
TEX_DIR, VEG_DIR, HDR_DIR, IFC_DIR = (os.path.join(UEC, x) for x in ("textures", "plants_polyhaven", "hdri", "ifc"))
OUT_DIR = os.path.join(ROOT, *(("Assets",) if os.path.isdir(os.path.join(ROOT, "Assets", "output", "bergama_ue5")) else ()), "output", "bergama_ue5")
LOG_FILE = os.path.join(ROOT, "logs", "bergama_ue5_log.txt")
PH_API = "https://api.polyhaven.com"
GP = "/Game/Bergama/V146"                                  # asset folder of this script
SEQ_DIR = GP + "/Seq"
SITE_LAT, SITE_LON, TZ_H = 39.11952, 27.18381, 3.0          # Data/selinus_board_data.py line 1440; Turkey UTC+3
DATE = (2026, 6, 21)                                        # replaced per look (LOOKS "date")
env = lambda k, d: (os.environ.get(k) or d).strip()
CFG = {"panes": env("BGA_PANES", "0") != "0", "strips": env("BGA_STRIPS", "0") != "0", "life": env("BGA_LIFE", "1") != "0", "people": env("BGA_PEOPLE", "0") != "0", "look": env("BGA_LOOK", "blue"), "only": [k for k in env("BGA_ONLY", "begum,hub,n6v115b").split(",") if k],
       "views": [k for k in env("BGA_VIEWS", "S1,A1,C1,I1").split(",") if k], "spp": int(env("BGA_SPP", "512")),
       "px": int(env("BGA_PX", "1920")), "py": int(env("BGA_PY", "0")), "rebuild": True, "out": None, "standins": env("BGA_STANDINS", "1") != "0", "pick": [k for k in env("BGA_PICK", "").split(",") if k]}   # v1.52: BGA_PICK = hub:V3,begum:V5 renders only these

# ---- drawing choices: the two looks (change here)
LOOKS = {
    # hdri, sun elevation (deg) used for the azimuth, illuminance the sky is scaled to (lux on flat ground),
    # exposure V1 / V2 (EV100, higher = darker), white balance V1 / V2 K, room light level (lux aimed at on the floor) and
    # colour (K), day of the year for the sun azimuth (June: sun sets behind the buildings; November: it lights the south fronts)
    "blue": {"hdri": "qwantani_dusk_2_puresky", "elev": -4.0, "lux": 40.0, "ev1": 5.6, "ev2": 6.25, "wb": 5400.0, "wb2": 5200.0, "room_lux": 260.0, "fill": 0.9, "garden": 900.0, "haze": 0.0,
             "room_k": 4300.0, "room_k_out": 3500.0, "date": (2026, 6, 21), "sky_mix": 0.75, "sky_light": (222, 245, 255),
             # v1.60 (drawing choices, against EV100 6.25): own inside sky, lamps and share of the soft fill
             "sky_in": ("3A70C4", 1.0, 5.0, "F0A070", "8FA9D0", 0.8), "lamp": {"cd": 1500.0, "shade": 42.0, "bulb": 250.0, "lantern_cd": 8.0}, "fill_share": 0.38},
    "sun": {"hdri": "qwantani_sunset_puresky", "elev": 8.0, "lux": 9000.0, "ev1": 11.6, "ev2": 8.4, "wb": 6200.0, "wb2": 4600.0, "room_lux": 400.0, "fill": 1.0, "garden": 0.0, "haze": 0.0,
            "room_k": 3500.0, "date": (2026, 11, 15), "sky_mix": 0.0, "sky_light": (255, 255, 255)},
    # v1.52: ev1 14.0 -> 12.9 after a test picture (too dark).
    # v1.52: the sun in the sky photo stands 48 deg high, so azimuth is taken for 48 deg on 28 August (south-west), not 35 deg.
    # v1.51: daytime, afternoon sun 35 deg high on 23 September. All numbers are first values (drawing choices), not tuned on a picture.
    # The sky id is NOT checked against Poly Haven from where this was written: if it cannot be fetched, "hdri_else" is used + FLAG.
    "day": {"hdri": "kloofendal_48d_partly_cloudy_puresky", "hdri_else": "qwantani_sunset_puresky", "elev": 48.0, "lux": 60000.0, "ev1": 13.25, "ev2": 11.4,
            "wb": 6000.0, "wb2": 5600.0, "room_lux": 1500.0, "room_lux_out": 6000.0, "glass": 0.22, "fill": 1.0, "garden": 0.0, "haze": 0.0,
            "room_k": 5000.0, "date": (2026, 8, 28), "sky_mix": 0.0, "sky_light": (255, 255, 255)},
    # v1.54: soft low sun after the reference board Aras named on 23 Dec 12:25 UTC: low diffuse sun from the south-west, pale sky, light haze, rooms glow a little
    "soft": {"room_k_out": 3000.0, "sun_share": 0.5, "hdri": "scythian_tombs_puresky", "hdri_else": "rocky_ridge_puresky", "elev": 13.0, "lux": 9000.0, "ev1": 11.3, "ev2": 10.2, "wb": 6200.0, "wb2": 5900.0, "room_lux": 650.0, "room_lux_out": 5000.0,
             "glass": 0.35, "fill": 1.0, "garden": 0.0, "haze": 0.002, "room_k": 5200.0, "date": (2026, 11, 15), "sky_mix": 0.0, "sky_light": (255, 255, 255)},
}
# v1.55: light of the added lamps (drawing choices, set against daylight at EV100 10.2; stronger than real lamps)
LAMP = {"k": 0.62, "K": 2800.0, "cd": 12000.0, "r": 7.0, "inner": 18.0, "outer": 50.0,      # pendant: size against the model, colour, candela straight down, source radius cm, cone half angles
        "shade": 750.0, "bulb": 2500.0,                                                     # glow of shade and bulb, cd/m2
        "lantern_K": 2700.0, "lantern_cd": 80.0, "lantern_r": 1.5}
GLOW = (1.0, 0.50, 0.17)                                    # hue of glowing shade and bulb (linear)
FILL_SHARE = 0.45                                          # soft fill against the room light level of LOOKS (the lamps do the rest)
# ---- cameras, metres in the building's own frame (x east, y north, from <key>.rooms.json); lens mm on a 36 mm frame;
# shift = lens shift, share of the picture height (+ = look up); all cameras stand upright
CAMS = {                                                    # v1.54: "eye" = height above the real ground instead of a fixed z
    "begum": {
        "S1": {"pos": (38, -61.5), "eye": 2.0, "to": (40, 6), "lens": 32.0, "shift": 0.05, "why": "river front: from the opposite bank, stream in the foreground"},
        "T1": {"pos": (68, -52.5, -1.8), "to": (29, -9), "lens": 28.0, "shift": 0.10, "why": "title picture: along the stream, building at the right, sky free at the upper left"},
        "A1": {"pos": (47, -8), "eye": 1.65, "to": (42, 14), "lens": 22.0, "shift": 0.14, "why": "arrival: from the river path into the open court under the canopies"},
        "C1": {"pos": (42.5, 13), "eye": 1.45, "to": (29.3, 20.0), "lens": 24.0, "shift": 0.10, "why": "the open court: glazed front, balcony and benches, one canopy as frame at the left"},
        "I1": {"pos": (6.8, 9.6, 1.75), "to": (30, 9.0), "lens": 20.0, "shift": 0.10, "ev": {"day": -0.3}, "glow": 22.0, "why": "inside: the hall and the rooms that open to it"},
    },
    "hub": {
        "S1": {"pos": (62, -97), "eye": 2.0, "to": (50, 0), "lens": 42.0, "shift": 0.06, "why": "river front: from the opposite bank, stream in the foreground"},
        "T1": {"pos": (98, -80, -11.23), "to": (40, -18), "lens": 24.0, "shift": 0.10, "why": "title picture: along the stream, building at the right, sky free at the upper left"},
        "A1": {"pos": (-38, 24), "eye": 1.65, "to": (6, 24), "lens": 24.0, "shift": 0.14, "why": "arrival: market square with stalls under the canopies"},
        "C1": {"pos": (69.5, -15.8), "eye": 1.6, "to": (52, -4.5), "lens": 24.0, "shift": 0.14, "why": "the river terrace in use: tables before the colonnade"},
        "I1": {"pos": (58.8, 16.5, 5.15), "to": (52.4, 4), "lens": 20.0, "shift": 0.08, "ev": {"day": -0.9}, "why": "inside: reading lounge above, foyer below"},
        "I2": {"pos": (75.9, 24.0, 1.6), "to": (89, 13.5), "lens": 20.0, "shift": -0.04, "ev": {"day": -0.9, "soft": -1.5}, "why": "inside: multipurpose hall E09 with its round tables"},
        "I3": {"pos": (30.2, 19.4, 1.6), "to": (16, 20.4), "lens": 20.0, "shift": 0.06, "ev": {"day": -0.9, "soft": -0.5}, "room": 3.0, "why": "inside: reading room and library W01, desks, reading tables, shelves"},
    },
    "n6": {   # also used for "n6v115" (same frame)
        "S1": {"pos": (72, -105), "eye": 1.7, "to": (70, 35), "lens": 38.0, "shift": 0.08, "why": "whole building in its setting: across the river from the opposite bank"},
        "A1": {"pos": (121, 7), "eye": 1.65, "to": (101, 36), "lens": 24.0, "shift": 0.18, "why": "arrival: roof and glazed entrance hall; the building met from the path"},
        "C1": {"pos": (-10.5, 27.5), "eye": 1.6, "to": (-1, 40), "lens": 24.0, "shift": 0.14, "why": "the west square in use: tables under the canopies"},
        "I1": {"pos": (98.8, 33.8, 1.55), "to": (109, 50), "lens": 20.0, "shift": 0.10, "ev": {"day": -0.9}, "why": "inside: entrance hall, stair, gallery above and cafe beside"},
        "I2": {"pos": (103.1, 41.7, 1.55), "to": (110, 37.4), "lens": 20.0, "shift": 0.10, "ev": {"day": -0.9}, "why": "inside: entrance hall 1.1, both seating groups, stair and gallery at the left, glazed front at the right"},
        "I3": {"pos": (13.4, 36.6, 1.6), "to": (6.5, 49.5), "lens": 20.0, "shift": 0.06, "ev": {"day": -0.9, "soft": -0.5}, "room": 2.5, "why": "inside: soil and water lab 5.1, benches, stools, windows"},
    },
}
# turn of the building's own frame against the survey grid, deg (the placement lines of the node context logs, 21 / 23 Dec); the sun is turned by it
ROT = {"begum": 321.588, "hub": 310.094, "n6": 310.100, "n6v115": 310.100, "n6v115b": 310.100}
# place of the building file's 0,0 in the survey (x, y) and height of its floor 0 (m above sea level): "placement given" lines of output/node_context
# node_context_BEGUM_20261221_050755, node_context_HUB_20261221_064502, node_context_N6_20261223_071612
PLACE = {"begum": (30523.937, 31516.079, 54.479), "hub": (29695.203, 32668.687, 81.915), "n6": (31025.194, 31152.807, 49.102), "n6v115": (31025.194, 31152.807, 49.102), "n6v115b": (31025.194, 31152.807, 49.102)}
WATER = ("4A6875", "A9C0C6", "A2B6B5")                         # v1.83 (values of the stream edge blocks, 24 Dec): body colour, tint of the bed seen through it, light on the ripples
WATER_CLEAR, WATER_DEEP, WATER_REF = 0.15, 0.88, 0.22           # share of the body colour in no water and in deep water; depth (m) at which 63 % of the way is reached
WAVE, RIPPLE = 0.9, 0.27                                        # height of the waves (half of it in the title views), strength of the light lines on the ripples
CLOUD_LOW = {"in": 0.02, "out": 0.14}                       # v1.62: drawn clouds begin at this sine of the height angle (0.14 = 8 deg), full 0.10 above
CLOUD_SHIFT = {"in": 105.0, "out": 40.0}                    # v1.63: part of the cloud pattern; 105 = calculated cover of the hall windows 32 % (back) and 48 % (right)
# v1.79: photographed sky behind everything (Poly Haven, CC0): photo, correction of its hue, share of the sky brightness of the palette
BACK = {"soft": ("kloofendal_48d_partly_cloudy_puresky", (0.90, 1.05, 1.0), 1.35), "blue": ("scythian_tombs_puresky", (0.58, 0.82, 1.30), 1.0)}     # v1.84: was (0.86, 0.97, 1.18), 2.2     # v1.82: evening clouds, warm horizon, 4K on the PC; tint and level are drawing choices
# v1.79 additions, not in Archicad: glass railings on open edges (x0 y0 x1 y1 z0 z1) and slim frames on tall glass walls that carry none in the file:
# x0 y0 x1 y1, foot, top at both ends (measured in the glb), height of the hand bar or None, door range along the wall or None and its head height
RAIL_ADD = {"n6v115b": [(105.69, 43.49, 110.0, 43.49, 3.5, 4.6)]}
TALL_GLASS = {"n6v115b": [(109.94, 33.20, 109.94, 41.95, 3.5, 10.92, 10.57, 4.6, None), (109.94, 43.45, 109.94, 50.50, 3.5, 10.51, 10.23, 4.6, None),
                          (98.10, 33.06, 109.90, 33.06, 0.0, 8.08, 10.91, None, (1.5, 3.7, 2.1))]}
# v1.79: species of the project's planting list (counts of layer v13.2) and the model that stands for each now; only the tamarisk is a real close relative
SPECIES = {"pine": "tree_small_02", "ash": "tree_small_02", "plane": "jacaranda_tree", "willow": "jacaranda_tree", "olive": "island_tree_02", "tamarisk": "aras tamarisk"}
SITE_OF = {}                                                # v1.54: N6 = v115 (Aras 23 Dec 11:46 UTC "V115 it is than"), with its own cut of the site
CAMS["begum_slim"] = CAMS["begum"]                         # v1.62: Begum with the slim canopies (same frame)
ROT["begum_slim"], PLACE["begum_slim"] = ROT["begum"], PLACE["begum"]
CAMS["begum_paved"], ROT["begum_paved"], PLACE["begum_paved"] = CAMS["begum"], ROT["begum"], PLACE["begum"]      # v1.82: her copy with the corrected paving (24 Dec, not approved yet)
CAMS["n6v115"] = CAMS["n6v115b"] = CAMS["n6"]                                # v1.53: the other N6 form, same cameras
FRAME_OF = {"n6v115": "n6", "n6v115b": "n6", "begum_slim": "begum", "begum_paved": "begum"}                                 # plants are drawn from the same random numbers in both forms
# ---- COLOURS: all colours of the script stand here, one block per setting (BGA_PALETTE); a block lists only what differs from "now"
# mat: material -> (tint hex, share of the tint over the scan 0-1); leaf / grass: colour gain of tree leaves / lawn blades (linear r, g, b);
# plants: gain on top of the shrubs' and low plants' own tint; through: light passing through leaves; bark: gain of trunks;
# water: (body hex, tint of what is seen through it); glass: tint of what is seen through it;
# sky: (hex of the clear sky, share 0-1, brightness): the sky photo with its clouds made pale (0 = the photo as it is); the light it throws and the mirror
#      sky_in (v1.56): the same for the inside pictures (darker exposure step, so a lower brightness; light blue so that it reads as sky beside warm walls)
#      picture in water and glass become neutral with it; 4th hex = horizon, 5th (v1.55) = middle of the sky: with it thin streaked clouds are drawn;
# grade: (saturation, contrast, gain r, g, b) of the finished picture; white: added to the white balance (K)
PALETTES = {
    "now": {"mat": {
        "plaster": ("E4DCCD", 0.60), "paint": ("F1EEE8", 0.70), "concrete": ("C9C6BF", 0.45), "timber": ("BB9468", 0.40), "timber_dark": ("7A5236", 0.6),
        "soffit": ("BE9468", 0.45), "floor_wood": ("B89470", 0.35), "floor_stone": ("B9B4AA", 0.35), "metal": ("35363A", 1.0), "steel": ("B9BAB8", 1.0),
        "ceramic": ("F2F1EC", 1.0), "gloss_white": ("EFEDE8", 1.0), "leather": ("7B5A41", 0.4), "fabric": ("8C9A93", 0.85), "dark": ("2B2A28", 1.0),
        "peach": ("D9A68C", 1.0), "blue_paint": ("5C7A86", 1.0), "green_paint": ("89986A", 1.0), "mirror": ("F4F4F4", 1.0), "sand": ("CDBFA6", 1.0),
        "bed_concrete": ("BFBBB3", 0.72), "bank_earth": ("B9AD9A", 0.6), "paving": ("B5AB99", 0.55), "kerb": ("7F7A70", 0.6), "ground": ("6B6A48", 0.45), "riverbed": ("8E8F8A", 0.25), "pavers": ("B8B0A2", 0.55),
        "quay": ("A4A1A3", 0.6), "cycle": ("8A5C50", 0.6), "path": ("C2B498", 0.4), "asphalt": ("6A6A6C", 0.3), "terrace": ("C6BCA8", 0.6), "bank_stone": ("B8AD9A", 0.35),
        "rooftile": ("A8694C", 1.0), "court": ("8B4A42", 1.0), "canvas": ("E4DCC8", 0.9), "facet": ("E9E7E0", 1.0), "frame_grey": ("A4A1A3", 1.0),
        "deck": ("A98A68", 0.3), "rock": ("8E8F8A", 0.4), "lawn": ("4C5A33", 0.85), "neighbour": ("D7D7D7", 0.9), "lane_edge": ("C69666", 1.0),
        },
        "leaf": (0.5, 0.68, 0.42), "grass": (0.27, 0.40, 0.24), "plants": (1.0, 1.0, 1.0), "through": 0.6, "bark": 0.35,
        "water": ("35423D", "ADC3BC"), "glass": "F3F5F4", "sky": ("FFFFFF", 0.0, 1.0), "grade": (1.0, 1.0, 1.0, 1.0, 1.0), "white": 0.0},
    # the board palette of 13 Dec ("v4"): FAF5F2 DFE0DC C9C7B9 D2BDC1 B9C3B4 AAAFA7 C9B6AE C99C7F 7C847A B8C4CC 9AACB5 64665B
    "v4": {"mat": {
        "plaster": ("FAF5F2", 0.75), "paint": ("FAF5F2", 0.75), "concrete": ("C9C7B9", 0.6), "timber": ("C99C7F", 0.6), "timber_dark": ("8A6A56", 0.6),
        "soffit": ("C99C7F", 0.65), "floor_wood": ("C99C7F", 0.5), "deck": ("C99C7F", 0.5), "floor_stone": ("C9C7B9", 0.45), "metal": ("64665B", 1.0),
        "dark": ("64665B", 1.0), "fabric": ("D2BDC1", 0.85), "leather": ("C9B6AE", 0.6), "peach": ("D2BDC1", 1.0), "blue_paint": ("9AACB5", 1.0),
        "green_paint": ("7C847A", 1.0), "sand": ("C9C7B9", 1.0), "paving": ("DFE0DC", 0.6), "pavers": ("DFE0DC", 0.6), "quay": ("AAAFA7", 0.6),
        "kerb": ("AAAFA7", 0.6), "terrace": ("C9C7B9", 0.6), "path": ("C9C7B9", 0.5), "cycle": ("C9B6AE", 0.6), "court": ("C9B6AE", 1.0), "rooftile": ("C9B6AE", 1.0),
        "canvas": ("FAF5F2", 0.9), "facet": ("FAF5F2", 1.0), "frame_grey": ("AAAFA7", 1.0), "ground": ("9A9C8B", 0.6), "lawn": ("7C847A", 0.85),
        "rock": ("AAAFA7", 0.5), "riverbed": ("C9C7B9", 0.4),
        },
        "leaf": (0.42, 0.46, 0.38), "grass": (0.40, 0.45, 0.42), "plants": (0.85, 0.80, 0.90), "through": 0.45, "water": ("5E6E78", "B8C4CC"),
        "sky": ("D5E0E8", 1.0, 1.3), "grade": (0.88, 0.97, 1.0, 0.995, 0.98)},
    # matched to Aras's six reference pictures (measured values in the relay of 23 Dec 11:34 UTC): white, grey, near-black, one warm timber, olive lawn, dark trees
    "ref": {"mat": {
        "plaster": ("F1EDE8", 0.75), "paint": ("F1EDE8", 0.75), "concrete": ("CBC8C3", 0.55), "timber": ("CFA07C", 0.6), "timber_dark": ("7F644B", 0.6),
        "soffit": ("D3A683", 0.7), "floor_wood": ("C6A07F", 0.5), "deck": ("BF9A7A", 0.5), "floor_stone": ("BDB9B3", 0.45), "metal": ("303231", 1.0),
        "dark": ("262727", 1.0), "fabric": ("8E8E8B", 0.85), "leather": ("8A6248", 0.5), "peach": ("D2BDC1", 1.0), "blue_paint": ("9AACB5", 1.0),
        "green_paint": ("6F7263", 1.0), "sand": ("C8C0B4", 1.0), "paving": ("BDB8B1", 0.6), "pavers": ("BDB8B1", 0.6), "quay": ("A5A3A0", 0.6),
        "terrace": ("C2BCB2", 0.6), "path": ("BDB3A3", 0.5), "cycle": ("8C817B", 0.7), "court": ("7E6A63", 1.0), "rooftile": ("93705E", 1.0),
        "facet": ("EDEBE8", 1.0), "frame_grey": ("8E8D8B", 1.0), "ground": ("6E6848", 0.5), "lawn": ("55562F", 0.85),
        },
        "leaf": (0.17, 0.19, 0.14), "grass": (0.36, 0.33, 0.24), "plants": (0.45, 0.42, 0.45), "through": 0.3, "bark": 0.22, "water": ("2C3131", "A9B4B3"),
        "sky": ("D3DEEB", 1.0, 1.28), "grade": (0.92, 1.06, 1.0, 1.0, 1.0)},
    # the board colour scheme of 23 Dec (drawing colours, not confirmed by Aras yet): walls F5F1EB, timber and roofs 8B775D, glass D8E2E9, lawn D2DAC2, trees A5AF95,
    # water B5BEC2, paths B56D61, paving D2C4B5, roads 938F8E, heritage B8483A; small things ECD1BE D2BDC1 BAC5BF A3B1C6 DBD4B7. Hue and lightness order, not flat paint
    "board": {"mat": {
        "plaster": ("F5F1EB", 0.75), "paint": ("F5F1EB", 0.75), "concrete": ("CFC9C0", 0.55), "timber": ("A58E70", 0.6), "timber_dark": ("8B775D", 0.6),
        "soffit": ("B39378", 0.7), "floor_wood": ("B49E80", 0.5), "deck": ("A58E70", 0.5), "floor_stone": ("CFC5B8", 0.45), "metal": ("5A5654", 1.0),
        "dark": ("3E3B3A", 1.0), "fabric": ("D2BDC1", 0.85), "leather": ("8B775D", 0.6), "peach": ("ECD1BE", 1.0), "blue_paint": ("A3B1C6", 1.0),
        "green_paint": ("BAC5BF", 1.0), "sand": ("DBD4B7", 1.0), "paving": ("D2C4B5", 0.65), "pavers": ("D2C4B5", 0.65), "quay": ("BFB6AC", 0.6),
        "kerb": ("BFB6AC", 0.6), "terrace": ("D2C4B5", 0.6), "path": ("B56D61", 0.45), "cycle": ("B56D61", 0.7), "court": ("B56D61", 1.0), "rooftile": ("C08A7E", 1.0),
        "canvas": ("F5F1EB", 0.9), "facet": ("F5F1EB", 1.0), "frame_grey": ("A8A3A0", 1.0), "ground": ("A9AA8C", 0.6), "lawn": ("8B9276", 0.85),
        "rock": ("B5AFA8", 0.5), "riverbed": ("C6BDB1", 0.7), "asphalt": ("938F8E", 0.7),
        },
        "leaf": (0.52, 0.56, 0.47), "grass": (0.50, 0.54, 0.58), "plants": (0.95, 0.88, 1.05), "through": 0.45, "bark": 1.6, "water": ("A3B1B6", "B5BEC2"), "glass": "EBF0F3",
        "sky": ("D6E1E9", 1.0, 1.3), "grade": (0.92, 1.0, 1.0, 0.995, 0.98)},
}
# board colours with the warmer timber of "ref"
PALETTES["board_warm"] = dict(PALETTES["board"], mat=dict(PALETTES["board"]["mat"], **{k_: PALETTES["ref"]["mat"][k_] for k_ in ("timber", "timber_dark", "soffit", "floor_wood", "deck")}))
# first try after the reference board Aras named on 23 Dec (pale, airy, one light tan timber); the exact colour table is still to come: replace these values with it
PALETTES["soft"] = dict(PALETTES["board"], mat=dict(PALETTES["board"]["mat"], **{
    "plaster": ("F7F5F2", 0.85), "paint": ("F7F5F2", 0.85), "concrete": ("DAD8D4", 0.7), "timber": ("CDB08E", 0.7), "timber_dark": ("A58A6C", 0.7), "soffit": ("D2B696", 0.75),
    "floor_wood": ("CDB596", 0.6), "deck": ("CDB293", 0.65), "floor_stone": ("DAD7D2", 0.6), "metal": ("6A6E72", 1.0), "dark": ("565A5E", 1.0), "paving": ("DCD8D2", 0.75),
    "pavers": ("DCD8D2", 0.75), "terrace": ("DCD8D2", 0.7), "quay": ("C9C8C5", 0.7), "kerb": ("C9C8C5", 0.7), "path": ("D3CABD", 0.65), "cycle": ("CDBFB2", 0.75),
    "court": ("CDBFB2", 1.0), "rooftile": ("E2DBD4", 1.0), "ground": ("B7B8A8", 0.7), "lawn": ("A3A891", 0.88), "rock": ("C4C2BE", 0.65), "riverbed": ("CFCAC2", 0.8),
    "asphalt": ("B9B8B7", 0.8), "frame_grey": ("B9BCBE", 1.0), "facet": ("F7F5F2", 1.0)}),
    leaf=(0.62, 0.62, 0.62), grass=(0.62, 0.60, 0.78), plants=(1.05, 0.92, 1.25), water=("93A3A9", "B9C6CA"), glass="E6EDF1",
    sky=("DCE3E8", 1.0, 1.05, "F6DFCF"), grade=(0.78, 0.94, 1.0, 0.995, 0.985))
# the colour table read from Aras's reference board WATERSCAPE (23 Dec; the picture it was read from is small: single tones are close readings):
# v1.55: board values of element_pens_v7.json: lawn C1C7BB (was B4B8AD), river path / bike lane EBC8A8 with edge line C69666; lawn, ground and grass blades follow the same step
# timber DEC19E, deck D3BFA9, walls and roofs C9C3BC (shade) - FFFFFF (light), paving F0F0F0, existing buildings D7D7D7, planting 828C7F (trees) - B4B8AD (lawn, reeds),
# water BAC9CE, sky C2CACE top / E6E5E3 middle / DCB297 horizon, mountains AAABAA; orange C69666 is for drawings only
PALETTES["board2"] = dict(PALETTES["soft"], mat=dict(PALETTES["soft"]["mat"], **{
    "plaster": ("F6F4F1", 0.85), "paint": ("F6F4F1", 0.85), "facet": ("F6F4F1", 1.0), "canvas": ("F6F4F1", 0.9), "concrete": ("DEDBD7", 0.75), "timber": ("DEC19E", 0.75),
    "timber_dark": ("B99C7C", 0.75), "soffit": ("DEC19E", 0.8), "floor_wood": ("DEC19E", 0.65), "deck": ("D3BFA9", 0.75), "paving": ("E8E8E7", 0.8), "pavers": ("E8E8E7", 0.8),
    "terrace": ("E4E3E1", 0.75), "path": ("DDDAD5", 0.75), "cycle": ("EBC8A8", 0.85), "neighbour": ("D7D7D7", 0.9), "rooftile": ("D7D7D7", 1.0), "ground": ("949A74", 0.72),
    "lawn": ("8E9C72", 0.72), "riverbed": ("B1ABA0", 0.92), "frame_grey": ("C6C6C5", 1.0), "rock": ("AAABAA", 0.7), "leather": ("B99C7C", 0.6), "peach": ("DEC19E", 1.0), "fabric": ("C9C3BC", 0.85),
    "blue_paint": ("BAC9CE", 1.0), "green_paint": ("C1C7BB", 1.0), "sand": ("D3BFA9", 1.0), "court": ("D3CEC8", 1.0)}),
    leaf=(0.42, 0.53, 0.37), grass=(0.60, 0.74, 0.52), plants=(1.0, 0.95, 1.1), grey=0.45, faded=True, water=("9FB0B6", "BAC9CE"), glass="E8EDF0",
    sky=("3F7DC2", 1.0, 1.6, "E3CDBA", "72A6DA", 0.18), sky_in=("3F7DC2", 1.0, 0.80, "E3CDBA", "72A6DA", 0.18), grade=(0.90, 1.05, 1.0, 1.0, 1.0))
PAL_KEY = env("BGA_PALETTE", "board2")                     # 23 Dec: colours of the reference board Aras named ("We can copy the colourscheme directly out of it")
if PAL_KEY not in PALETTES:
    raise RuntimeError("BGA_PALETTE=%s: not one of %s" % (PAL_KEY, ", ".join(PALETTES)))
PAL = dict(PALETTES["now"])
PAL.update(PALETTES[PAL_KEY])
PAL["mat"] = dict(PALETTES["now"]["mat"], **PALETTES[PAL_KEY]["mat"])

# ---- materials: scan id (Poly Haven), tile m, roughness x, normal strength, turn grain, metallic; the colours come from PALETTES
MAT = {k_: (v_[0],) + tuple(PAL["mat"][k_]) + v_[1:] for k_, v_ in {
    "plaster": ("painted_plaster_wall", 2.5, 1.0, 0.9, 0, 0.0),      # v1.50: tint 0.88 -> 0.60, relief 0.6 -> 0.9
    "neighbour": ("painted_plaster_wall", 2.5, 1.0, 0.5, 0, 0.0),    # v1.54: existing buildings around, pale and even
    "paint": ("painted_plaster_wall", 2.0, 0.9, 0.4, 0, 0.0),        # v1.50: tint 0.85 -> 0.70, relief 0.25 -> 0.4
    "concrete": ("concrete_floor_worn_001", 3.0, 0.9, 0.8, 0, 0.0),
    "timber": ("oak_veneer_01", 1.6, 0.9, 0.9, 0, 0.0),              # v1.50: tint 0.55 -> 0.40, relief 0.7 -> 0.9
    "timber_dark": ("oak_veneer_01", 1.6, 0.9, 0.7, 0, 0.0),
    "soffit": ("wood_planks", 2.4, 0.9, 0.15, 0, 0.0),               # v1.69: relief 1.0 -> 0.4; v1.73: 0.15 (fine sparkle)
    "floor_wood": ("laminate_floor_02", 2.0, 0.8, 0.8, 0, 0.0),
    "floor_stone": ("concrete_floor_worn_001", 3.0, 0.72, 0.12, 0, 0.0),
    "metal": (None, 1.0, 0.45, 0.0, 0, 0.0),
    "steel": (None, 1.0, 0.28, 0.0, 0, 1.0),
    "ceramic": (None, 1.0, 0.12, 0.0, 0, 0.0),
    "gloss_white": (None, 1.0, 0.3, 0.0, 0, 0.0),
    "leather": ("brown_leather", 0.8, 0.9, 0.8, 0, 0.0),
    "fabric": ("poly_wool_herringbone", 0.25, 1.0, 0.8, 0, 0.0),
    "dark": (None, 1.0, 0.5, 0.0, 0, 0.0),
    "peach": (None, 1.0, 0.6, 0.0, 0, 0.0),
    "blue_paint": (None, 1.0, 0.45, 0.0, 0, 0.0),       # project palette
    "green_paint": (None, 1.0, 0.45, 0.0, 0, 0.0),      # project palette
    "mirror": (None, 1.0, 0.02, 0.0, 0, 1.0),
    "sand": (None, 1.0, 0.6, 0.0, 0, 0.0),
    "paving": ("concrete_floor_worn_001", 3.0, 2.6, 1.0, 0, 0.0), "kerb": ("concrete_floor_worn_001", 2.0, 2.6, 1.0, 0, 0.0),    # v1.50: tint 0.6 -> 0.45
    # v1.54: the site (surface names of the Archicad file; scans and tints are drawing choices)
    "ground": ("leafy_grass", 2.2, 1.0, 1.0, 0, 0.0), "riverbed": ("ganges_river_pebbles", 1.9, 1.0, 0.6, 0, 0.0),
    "pavers": ("concrete_floor_worn_001", 3.0, 2.2, 1.0, 0, 0.0), "quay": ("concrete_floor_worn_001", 3.0, 2.2, 1.0, 0, 0.0),
    "cycle": ("asphalt_02", 2.0, 1.0, 0.8, 0, 0.0), "path": ("sandy_gravel_02", 2.0, 1.0, 1.0, 0, 0.0),
    "asphalt": ("asphalt_02", 2.5, 1.0, 1.0, 0, 0.0), "terrace": ("concrete_floor_worn_001", 3.0, 2.0, 1.0, 0, 0.0), "bank_stone": ("rock_tile_floor", 2.0, 1.0, 1.0, 0, 0.0), "bed_concrete": ("concrete_floor_worn_001", 3.4, 0.95, 0.8, 0, 0.0), "bank_earth": ("rock_ground_02", 3.5, 1.0, 1.0, 0, 0.0),
    "rooftile": (None, 1.0, 0.8, 0.0, 0, 0.0), "court": (None, 1.0, 0.8, 0.0, 0, 0.0), "canvas": ("poly_wool_herringbone", 0.3, 1.0, 0.6, 0, 0.0),
    "lane_edge": (None, 1.0, 0.8, 0.0, 0, 0.0), "facet": (None, 1.0, 0.55, 0.0, 0, 0.0), "frame_grey": (None, 1.0, 0.42, 0.0, 0, 0.0),
    "deck": ("wood_floor_deck", 2.0, 1.7, 1.0, 0, 0.0), "rock": ("rock_ground_02", 1.5, 1.0, 1.0, 0, 0.0),
    "lawn": ("leafy_grass", 2.6, 1.0, 1.0, 0, 0.0),
}.items()}
# v1.73: parts added by this script: cap, shoe and end covers of glass railings, the green edge of thick glass, book spines (drawing choices)
MAT.update({"rail_metal": (None, "7E8182", 1.0, 1.0, 0.35, 0.0, 0, 0.7), "glass_edge": (None, "7DA895", 1.0, 1.0, 0.08, 0.0, 0, 0.0)})
BOOKS = ("8B5A4A", "6E7F86", "A89878", "5F6B58", "C9BBA0", "4F5560", "9A7B5A", "D8D0C0")
MAT.update({"book%d" % i_: (None, h_, 1.0, 1.0, 0.6, 0.0, 0, 0.0) for i_, h_ in enumerate(BOOKS)})
MAT["bench_fabric"] = ("poly_wool_herringbone", "89986A", 0.95, 0.25, 1.0, 0.8, 0, 0.0)      # v1.90: indoor benches of bergama_ue5_begum_changes_v1.py, sage of the board palette
MAT["parchment"] = (None, "DCC9A0", 1.0, 1.0, 0.75, 0.0, 0, 0.0)              # v1.92: sheets and scrolls (colour: drawing choice)
MAT["book_page"] = (None, "F2EEE4", 1.0, 1.0, 0.8, 0.0, 0, 0.0)              # v1.87: open pages
JOINT = {"paving": (120.0, 60.0), "pavers": (60.0, 30.0), "quay": (100.0, 50.0), "terrace": (120.0, 60.0), "soffit": (400.0, 14.0)}                          # v1.53: slab size cm (drawing choice)
PATCH = {"lawn": 1.0, "ground": 1.0}                                      # v1.53: light-dark and green-yellow patches, share
# how much of the scan's light-dark pattern stays (1 = all): new plaster and new boards, not weathered ones (drawing choice)
CONTRAST = {"plaster": 0.75, "paint": 0.5, "soffit": 0.45, "bed_concrete": 0.75, "floor_stone": 0.8, "riverbed": 0.25}   # v1.50 (were 0.45, 0.3, 0.5): more of the scan
HERO_4K = ("painted_plaster_wall", "wood_planks", "oak_veneer_01")   # v1.50: these scans stay 4k (facade plaster, roof boards, timber); all at 4k overfilled an 8 GB card in v1.48, so the rest stay 2k
# v1.83: ground tones, the same rows as bergama_ue5_edge_blocks_v1.py (24 Dec): scan, colour, share of the colour, tile m, roughness, relief, turn, metal | share of the scan's stains | slab cm
for r_, row_, con_, slab_ in (
        ("quay", ("concrete_floor_worn_001", "FBF0DA", 0.95, 3.0, 1.0, 0.7, 0, 0.0), 0.30, (150.0, 50.0)),
        ("pavers", ("concrete_floor_worn_001", "DEDEDA", 0.85, 2.0, 1.1, 1.0, 0, 0.0), 0.50, (30.0, 15.0)),
        ("kerb", ("concrete_floor_worn_001", "B4B3AF", 0.85, 2.0, 1.0, 0.8, 0, 0.0), 0.50, (0.0, 0.0)),
        ("asphalt", ("concrete_floor_worn_001", "A3A3A1", 0.85, 2.0, 1.0, 0.8, 0, 0.0), 0.35, (0.0, 0.0)),      # v1.92: shared row of the edge blocks, without the long cracks
        ("bridge", ("rock_tile_floor", "BBAE97", 0.65, 2.4, 1.0, 1.0, 0, 0.0), 0.80, (0.0, 0.0)),
        ("cycle", ("concrete_floor_worn_001", "EBC8A8", 0.85, 2.0, 1.0, 0.6, 0, 0.0), 0.35, (0.0, 0.0)),
        ("bridge_road", ("concrete_floor_worn_001", "B9B3A8", 0.80, 2.0, 1.1, 1.2, 0, 0.0), 0.60, (20.0, 10.0)),
        ("railing", (None, "565A5E", 1.0, 1.0, 0.45, 0.0, 0, 0.6), 1.0, (0.0, 0.0))):
    MAT[r_], CONTRAST[r_], JOINT[r_] = row_, con_, slab_
# (element class pattern, surface pattern) -> material; first match wins, "glass" = the glazing; no match = plaster + FLAG
RULES = [
    (r".*", r"mirror|ayna", "mirror"),
    (r"OBJECT", r"asfalt|asphalt", "asphalt"), (r"OBJECT", r"clay brick|tuğla", "terrace"),   # v1.54: street piece; planter box of the Archicad library
    (r"WALL|OBJECT|RAILING", r"glass|glazing|cam -|cam_-", "glass_wall"),
    (r".*", r"glass|glazing|cam -|cam_-", "glass"),
    (r"OBJECT", r"bench fabric", "bench_fabric"),
    (r"OBJECT", r"buttons|pcdesktop", "dark"),
    (r"OBJECT", r"pictmat", "gloss_white"),
    (r"OBJECT", r"blue|mavi", "blue_paint"),
    (r"OBJECT", r"green|jade|yeşil", "green_paint"),
    (r"SITE", r"kerb", "kerb"),
    (r"SITE", r".*", "paving"),
    (r"CEILING", r".*", "paint"),
    (r"RAILING", r".*", "metal"),
    (r"ROOF", r"ahşap|wood|timber|pine", "soffit"),
    (r"SLAB|BUILDINGELEMENTPROXY|STAIR", r"timber|wood|ahşap|oak", "floor_wood"),
    (r"SLAB|STAIR", r"beton|concrete|screed|şap", "floor_stone"),
    (r".*", r"ceramic|porcelain|seramik|porselen|fayans", "ceramic"),
    (r".*", r"mahogany|maun|walnut|ceviz", "timber_dark"),
    (r".*", r"ahşap|wood|timber|pine|oak|çam|meşe|parke|kontrplak|larch|cedar", "timber"),
    (r".*", r"leather|deri", "leather"),
    (r".*", r"dokuma|textile|fabric|kumaş|carpet", "fabric"),
    (r".*", r"stainless|paslanmaz|krom|chrome|çinko|zinc|alumin|alüminyum|altın|gold", "steel"),
    (r".*", r"metal|steel|iron|çelik|demir", "metal"),
    (r".*", r"fildişi siyahı|black|siyah|dark|koyu|anthracite", "dark"),
    (r".*", r"şeftali|peach|vermilion|yellow|sarı|\bred\b|kırmızı", "peach"),
    (r".*", r"kum beji|beige|sand", "sand"),
    (r"OBJECT", r"white|beyaz|gray|grey|gri|plastic|plastik|laminat", "gloss_white"),
    (r".*", r"plaster|sıva|stucco|render", "plaster"),
    (r".*", r"concrete|beton|aerated|bims|screed|eps|insulation|yalıtım", "concrete"),
    (r".*", r"paint|boya|gypsum|alçı|interior", "paint"),
    (r".*", r"roof|çatı|tile|kiremit", "metal"),
]
SITE_RULES = [                                             # v1.54: (group and class, surface) -> material, first match; else RULES
    (r".*", r"kerb", "kerb"), (r".*", r"retaining wall", "concrete"), (r".*", r"bridge road", "bridge_road"), (r".*", r"railing", "railing"),      # v1.83: names of the corrected site file
    (r"Terrain|4autumn", r"water", "water"), (r"Terrain", r"grass - green|park green", "lawn"), (r"Terrain", r"grass|ground", "ground"),
    (r"Terrain", r"river bed", "bed_concrete"), (r"Terrain", r"earth bank", "bank_earth"), (r"Terrain", r"stonework - 13|gravel", "riverbed"), (r"Terrain", r"quay", "quay"), (r"Terrain", r"cycle", "cycle"), (r"Terrain", r"path", "path"),
    (r"Terrain", r"road", "asphalt"), (r"Terrain", r"terrace", "terrace"), (r"Terrain", r"deck", "deck"), (r"Terrain", r".*", "pavers"),
    (r"Canopy.*BEAM", r"timber", "timber"),
    (r"Proposal|Other|BGreg|Streets", r"quay", "quay"), (r"Proposal|Other", r"terrace", "terrace"), (r"Proposal|Other|Canopy", r"timber deck", "deck"),
    (r"Canopy", r"facet white", "facet"), (r"Canopy|Other", r"frame grey", "frame_grey"), (r".*", r"stonework|pavement|paver", "pavers"),
    (r".*", r"clay roof tile", "rooftile"), (r".*", r"sport court", "court"), (r".*", r"market stall", "canvas"), (r".*", r"bridge stone", "bridge"),
    (r"Plinth", r".*", "concrete"), (r"Buildings", r"clay brick", "plaster"), (r"folke_rectangular_planter", r".*", "terrace"),
    (r"Boulder", r".*", "rock"), (r"Canopy.*(ROOF|SLAB)", r"wood|timber|pine|ahşap|osb|larch|oak", "soffit")]
if PAL.get("faded"):                                        # surroundings pale: every surface of the neighbouring buildings but the glass
    SITE_RULES.insert(0, (r"Buildings", r"^(?!.*(glass|cam)).*", "neighbour"))
GRASSY = r"grass|park green|bergama ground"                  # site surfaces that carry grass
# lawn blades: colour gain on the scan (measured mean on the blades 0.312, 0.299, 0.139 linear), pushed to green (Aras: green ground)
GRASS = {"grass_medium_02": PAL["grass"]}             # bermuda: no alpha map in the cache; medium_01: seed heads
GRASS_CM = 9.0                                             # wanted blade height, cm (mown lawn; drawing choice)
LEAF_TINT = PAL["leaf"]
TREE_IDS = ("tree_small_02", "jacaranda_tree", "island_tree_02")
# v1.53: shrubs and ground plants, free Poly Haven models: colour gain, wanted height from - to (m), share
SHRUBS = {"searsia_lucida": ((0.62, 0.72, 0.5), 0.6, 1.25, 5), "wild_rooibos_bush": ((0.9, 0.95, 0.8), 0.4, 0.75, 3)}
LOW = {"shrub_04": ((0.7, 0.8, 0.6), 0.22, 0.38, 4), "shrub_02": ((0.75, 0.85, 0.65), 0.25, 0.45, 3), "periwinkle_plant": ((0.85, 0.85, 0.8), 0.2, 0.34, 3), "shrub_03": ((0.8, 0.85, 0.7), 0.3, 0.45, 2)}
# v1.53: library name -> stand-in model (Poly Haven, CC0); first match wins; a name not listed keeps the Archicad piece
STAND_INS = [(r"^(armchair|koltuk)", "modern_arm_chair_01"), (r"^(dining table|yemek masası)", "wooden_table_02"),      # v1.54: chairs and round tables = his own Archicad pieces (wood)
             (r"^(coffee table|sehpa)", "modern_coffee_table_01"), (r"^ottoman", "Ottoman_01"), (r"^(houseplant|saksı çiçeği)", "potted_plant_02")]
FUR_DIR = os.path.join(UEC, "furniture_polyhaven")
GRASS_SKIP = ("tiny", "seedling", "single", "dead", "flattened")
BARK_GAIN = PAL["bark"]
for q_ in (SHRUBS, LOW):
    for k_, v_ in q_.items():
        q_[k_] = (tuple(a_ * b_ for a_, b_ in zip(v_[0], PAL["plants"])),) + v_[1:]
LOG = []


def log(s):
    LOG.append(s)
    unreal.log(u"[Bergama UE5] " + s)


def flush():
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write(u"Bergama UE5 render %s  %s\n" % (VERSION, time.strftime("%Y-%m-%d %H:%M:%S")))
        f.write(u"\n".join(LOG) + u"\n")
        f.write(u"FLAG lines: %d\n" % sum(1 for l in LOG if l.startswith("FLAG")))


EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EAL = unreal.EditorAssetLibrary
ML = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()


def world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


def actors(t=None):
    return [x for x in EAS.get_all_level_actors() if x and (t is None or t in [str(q) for q in x.get_editor_property("tags")])]


def spawn(cls, loc=(0, 0, 0), rot=None, t="BGA_rig"):
    a = EAS.spawn_actor_from_class(cls, unreal.Vector(*loc), rot or unreal.Rotator(0, 0, 0))
    a.set_editor_property("tags", [unreal.Name(t)])
    return a


# ---- helpers kept from v1.45
_PNGS = {}
_TRACE_FLAG = []


def sp(o, **kw):
    """v1.12: set editor properties (UE 5.9 Python has no plain attributes for material-expression properties)"""
    for k, v in kw.items():
        o.set_editor_property(k, v)
    return o


def ssp(o, **kw):
    """v1.14: look-only properties: try each set, log a FLAG line on failure and carry on"""
    for k, v in kw.items():
        try:
            o.set_editor_property(k, v)
        except Exception as ex:
            log(u"FLAG %s.%s not set (%s)" % (type(o).__name__, k, str(ex)[:120]))
    return o


def sun_dir_enu(hour):
    """NOAA 'General Solar Position Calculations' (fractional-year form): unit vector toward the sun, (east, north, up)"""
    y, m, d = DATE
    n = datetime.date(y, m, d).timetuple().tm_yday
    g = 2 * math.pi / 365.0 * (n - 1 + (hour - TZ_H - 12) / 24.0)
    eqt = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g) - 0.014615 * math.cos(2 * g)
                    - 0.040849 * math.sin(2 * g))
    dec = (0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g)
           + 0.000907 * math.sin(2 * g) - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g))
    tst = hour * 60.0 + eqt + 4.0 * SITE_LON - 60.0 * TZ_H
    ha = math.radians(tst / 4.0 - 180.0)
    la = math.radians(SITE_LAT)
    e = -math.cos(dec) * math.sin(ha)
    nn = math.sin(dec) * math.cos(la) - math.cos(dec) * math.cos(ha) * math.sin(la)
    u = math.sin(dec) * math.sin(la) + math.cos(dec) * math.cos(ha) * math.cos(la)
    return e, nn, u


def trace(a, b):
    """first hit point on the model between a and b (UE cm), None when nothing is hit"""
    h = unreal.SystemLibrary.line_trace_single(world(), unreal.Vector(*a), unreal.Vector(*b),
                                               unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
                                               unreal.DrawDebugTrace.NONE, True)
    if isinstance(h, tuple):                              # v1.13: (hit?, result) on some engine versions
        h = h[-1] if h and h[0] else None
    if not h:
        return None
    try:                                                  # v1.15: UE 5.9 has no GameplayStatics.break_hit_result
        if not h.get_editor_property("blocking_hit"):
            return None
    except Exception:
        pass
    for k in ("impact_point", "location"):
        try:
            v = h.get_editor_property(k)
            if v is not None:
                return unreal.Vector(v.x, v.y, v.z)
        except Exception:
            pass
    try:
        for v in h.to_tuple():
            if isinstance(v, unreal.Vector):
                return v
    except Exception:
        pass
    if not _TRACE_FLAG:
        _TRACE_FLAG.append(1)
        log(u"FLAG trace: hit point not readable from %s: traces count as no hit" % type(h).__name__)
    return None


def import_tex(path, dest, kind):
    t = unreal.AssetImportTask()
    sp(t, filename=path, destination_path=dest, automated=True, save=True, replace_existing=True)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    tex = None                                            # v1.18: the task's own result (the name lookup missed it)
    for op in list(t.get_editor_property("imported_object_paths") or []):
        o = EAL.load_asset(str(op))
        if isinstance(o, unreal.Texture):
            tex = o
            break
    if tex is None:
        stem = os.path.splitext(os.path.basename(path))[0].lower()
        for ap in EAL.list_assets(dest, recursive=True):
            o = EAL.load_asset(ap)
            if isinstance(o, unreal.Texture) and stem.replace(".", "_") in o.get_name().lower():
                tex = o
                break
    if tex is None:
        log(u"FLAG texture not found after import: %s" % path)
        return None
    if tex and kind != "col":
        ssp(tex, srgb=False)
        if kind == "nor":
            ssp(tex, compression_settings=unreal.TextureCompressionSettings.TC_NORMALMAP)
        EAL.save_loaded_asset(tex)
    return tex


def lin(hexs):
    """sRGB hex -> linear LinearColor (IEC 61966-2-1 transfer function)"""
    c = [int(hexs[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    c = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return unreal.LinearColor(c[0], c[1], c[2], 1.0)


def make_seq(name, cam):
    p = SEQ_DIR + "/" + name
    if EAL.does_asset_exist(p):
        EAL.delete_asset(p)
    seq = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, SEQ_DIR, unreal.LevelSequence,
                                                                 unreal.LevelSequenceFactoryNew())
    seq.set_display_rate(unreal.FrameRate(24, 1))
    seq.set_playback_start(0)
    seq.set_playback_end(1)
    b = seq.add_possessable(cam)
    try:
        tr = seq.add_track(unreal.MovieSceneCameraCutTrack)
    except Exception:
        tr = seq.add_master_track(unreal.MovieSceneCameraCutTrack)
    sec = tr.add_section()
    sec.set_range(0, 1)
    bid = None
    for f in (lambda: unreal.MovieSceneSequenceExtensions.get_portable_binding_id(seq, seq, b),
              lambda: seq.make_binding_id(b, unreal.MovieSceneObjectBindingSpace.LOCAL)):
        try:
            bid = f()
            break
        except Exception:
            pass
    sec.set_camera_binding_id(bid)
    EAL.save_loaded_asset(seq)
    return seq


def _toks(t):
    return set(w for w in "".join(ch if ch.isalnum() else " " for ch in t.lower()).split()
               if len(w) > 1 and not w[:-1].isdigit() and w not in ("mat", "material", "fbx"))


def png_stats(path):
    """v1.30: {'R': (mean, spread), 'A': (mean, spread) or None, 'Y': mean brightness} of an 8-bit PNG (every 4th row and
    pixel sampled), None when not readable. Plain Python: zlib + the five PNG row filters."""
    if path in _PNGS:
        return _PNGS[path]
    out = None
    try:
        import zlib, struct
        with open(path, "rb") as fh:
            b = fh.read()
        if b[:8] != b"\x89PNG\r\n\x1a\n":
            log(u"FLAG png stats %s: not a PNG signature" % os.path.basename(path))
            _PNGS[path] = None
            return None
        i, idat, w = 8, [], 0
        while i < len(b):
            ln, typ = struct.unpack(">I4s", b[i:i + 8])
            if typ == b"IHDR":
                w, h, bd, ct = struct.unpack(">IIBB", b[i + 8:i + 18])
            elif typ == b"IDAT":
                idat.append(b[i + 8:i + 8 + ln])
            elif typ == b"IEND":
                break
            i += 12 + ln
        nch = {0: 1, 2: 3, 4: 2, 6: 4}.get(ct)
        if bd not in (8, 16) or not nch:
            log(u"FLAG png stats %s: bit depth %d, colour type %d not read" % (os.path.basename(path), bd, ct))
            _PNGS[path] = None
            return None
        by = bd // 8                                       # v1.31: bytes per sample (16-bit: high byte used)
        raw = zlib.decompress(b"".join(idat))
        st = w * nch * by
        prev = bytearray(st)
        sr = sa = qr = qa = sy = 0.0
        n = 0
        for y in range(h):
            f = raw[y * (st + 1)]
            cur = bytearray(raw[y * (st + 1) + 1:(y + 1) * (st + 1)])
            bp = nch * by
            if f == 1:
                for x in range(bp, st):
                    cur[x] = (cur[x] + cur[x - bp]) & 255
            elif f == 2:
                cur = bytearray((c + p) & 255 for c, p in zip(cur, prev))
            elif f == 3:
                for x in range(st):
                    cur[x] = (cur[x] + ((cur[x - bp] if x >= bp else 0) + prev[x]) // 2) & 255
            elif f == 4:
                for x in range(st):
                    a_ = cur[x - bp] if x >= bp else 0
                    b_ = prev[x]
                    c_ = prev[x - bp] if x >= bp else 0
                    pp = a_ + b_ - c_
                    pa, pb, pc = abs(pp - a_), abs(pp - b_), abs(pp - c_)
                    cur[x] = (cur[x] + (a_ if pa <= pb and pa <= pc else (b_ if pb <= pc else c_))) & 255
            prev = cur
            if y % 4:
                continue
            for x in range(0, w, 4):
                o = x * nch * by
                rv = cur[o] / 255.0
                av = cur[o + (nch - 1) * by] / 255.0 if nch in (2, 4) else 1.0
                yv = (0.2126 * cur[o] + 0.7152 * cur[o + by] + 0.0722 * cur[o + 2 * by]) / 255.0 if nch >= 3 else rv
                sr += rv; qr += rv * rv; sa += av; qa += av * av; sy += yv * av
                n += 1
        if n:
            mr, ma = sr / n, sa / n
            out = {"R": (mr, max(0.0, qr / n - mr * mr) ** 0.5),
                   "A": (ma, max(0.0, qa / n - ma * ma) ** 0.5) if nch in (2, 4) else None,
                   "Y": sy / max(sa, 1e-6)}
    except Exception as ex:
        log(u"FLAG png stats %s: %s" % (os.path.basename(path), ex))
        out = None
    _PNGS[path] = out
    return out


# ---- downloads (disk cache first)
def _get(url, dst=None):
    err = None
    for i in range(4):
        try:
            rq = urllib.request.Request(url, headers={"User-Agent": "BergamaStudentRender/1.4"})
            with urllib.request.urlopen(rq, timeout=90) as r:
                data = r.read()
            if not dst:
                return json.loads(data.decode("utf-8"))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with open(dst + ".part", "wb") as f:
                f.write(data)
            os.replace(dst + ".part", dst)
            return dst
        except Exception as ex:
            err = ex
            time.sleep(2 + 4 * i)
    raise err


def scan_files(aid):
    """{col, nor, rough: path} of one Poly Haven scan at 4k, from the cache or downloaded once"""
    out = {}
    for k in ("col", "nor", "rough"):
        g = glob.glob(os.path.join(TEX_DIR, aid, "%s_%s.*" % (aid, k)))
        g = [p for p in g if not p.endswith(".part")]
        if g:
            out[k] = g[0]
    if len(out) == 3:
        return out
    fl = _get(PH_API + "/files/" + aid)
    keys = {"col": ("Diffuse", "diff", "diffuse", "Color", "col", "col_1", "coll1", "coll2", "col1"), "nor": ("nor_gl",), "rough": ("Rough", "rough")}
    for k, ks in keys.items():
        for q in ks:
            e = (fl.get(q) or {}).get("4k") or (fl.get(q) or {}).get("2k")
            u = ((e or {}).get("jpg") or (e or {}).get("png") or {}).get("url")
            if u and k not in out:
                out[k] = _get(u, os.path.join(TEX_DIR, aid, "%s_%s%s" % (aid, k, os.path.splitext(u)[1])))
    return out


def tex_asset(aid, k, path):
    p = "%s/Tex/%s/%s_%s" % (GP, aid, aid, k)
    t = EAL.load_asset(p) if EAL.does_asset_exist(p) else import_tex(path, "%s/Tex/%s" % (GP, aid), k)
    cap = 4096 if aid in HERO_4K and CFG["px"] > 1300 else 2048   # v1.54: 4k only for large pictures               # v1.50: 4k for the HERO_4K scans, 2k for the rest (8 GB card)
    if t and t.get_editor_property("max_texture_size") != cap:
        ssp(t, virtual_texture_streaming=False, max_texture_size=cap)
        EAL.save_loaded_asset(t)
    return t


# ---- materials
_NOISE = """
struct NS { float h(float2 p) { return frac(sin(dot(p, float2(12.9898, 78.233))) * 43758.5453); }
float n(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f);
return lerp(lerp(h(i), h(i + float2(1, 0)), f.x), lerp(h(i + float2(0, 1)), h(i + float2(1, 1)), f.x), f.y); }
float3 patch(float2 p, float k) { float a = n(p / 640.0) * 0.6 + n(p / 210.0 + 7.3) * 0.4; float b = n(p / 1100.0 + 31.0);
return lerp(float3(1, 1, 1), lerp(0.62, 1.32, a) * lerp(float3(0.92, 1.0, 0.95), float3(1.28, 1.05, 0.82), b * b), k); } } ns;
"""
# v1.61: sin() of large numbers differs by rounding on the two sides of a cell border: straight seams; whole numbers are the same on both sides
_NOISE_SKY = _NOISE.replace("float h(float2 p) { return frac(sin(dot(p, float2(12.9898, 78.233))) * 43758.5453); }",
                            "float h(float2 p) { int2 a = int2(p); uint x = uint(a.x) * 1597334677u ^ uint(a.y) * 3812015801u; x = (x ^ (x >> 15)) * 2654435769u; x ^= x >> 16; return float(x) / 4294967296.0; }")
_TRI = """
float3 w = pow(abs(N), 6.0); w /= max(dot(w, 1.0), 1e-5);
float3 p = P / max(Tile, 1.0);
float2 ux = Turn > 0.5 ? float2(-p.z, p.y) : float2(p.y, -p.z);
float2 uy = Turn > 0.5 ? float2(-p.z, p.x) : float2(p.x, -p.z);
float2 uz = Turn > 0.5 ? float2(p.y, p.x) : float2(p.x, p.y);
"""
_HL = {
    "col": _NOISE + _TRI + """
float3 c = Texture2DSampleLevel(Tex, TexSampler, ux, 0).rgb * w.x + Texture2DSampleLevel(Tex, TexSampler, uy, 0).rgb * w.y + Texture2DSampleLevel(Tex, TexSampler, uz, 0).rgb * w.z;
float3 m = Texture2DSampleLevel(Tex, TexSampler, float2(0.5, 0.5), 20).rgb;
float lm = max(dot(m, float3(0.3, 0.59, 0.11)), 0.02);
float l = dot(c, float3(0.3, 0.59, 0.11));
float2 q = (abs(N.z) > 0.7 ? P.xy : (abs(N.x) > 0.7 ? P.yz : P.xz)) / 470.0;
float v = dot(Texture2DSampleLevel(Tex, TexSampler, q * 0.37, 6).rgb, float3(0.3, 0.59, 0.11)) / lm;
float3 t = Tint.rgb * lerp(1.0, clamp(l / lm, 0.35, 1.8), Con);
float3 o = lerp(c, t, TintAmt) * lerp(1.0, clamp(v, 0.8, 1.2), 0.5 * Con) * ns.patch(P.xy, Patch);
if (SlabX > 0.5 && abs(N.z) > 0.7) {
float2 s = float2(SlabX, SlabY); float2 g = P.xy / s; g.x += 0.5 * fmod(abs(floor(g.y)), 2.0);
float2 e = (0.5 - abs(frac(g) - 0.5)) * s; float d = min(e.x, e.y);
float k = ns.h(floor(g)), q2 = ns.h(floor(g) + 17.0);
o *= lerp(0.30, 1.0, smoothstep(0.3, 0.7, d)) * lerp(0.80, 1.14, k) * lerp(float3(1, 1, 1), float3(1.05, 1.0, 0.92), q2);
}
return saturate(o);
""",
    "rgh": _TRI + """
float r = Texture2DSampleLevel(Tex, TexSampler, ux, 0).r * w.x + Texture2DSampleLevel(Tex, TexSampler, uy, 0).r * w.y + Texture2DSampleLevel(Tex, TexSampler, uz, 0).r * w.z;
return clamp(r * RoughX, 0.04, 1.0);
""",
    "nor": _TRI + """
float3 a = Texture2DSampleLevel(Tex, TexSampler, ux, 0).xyz * 2 - 1;
float3 b = Texture2DSampleLevel(Tex, TexSampler, uy, 0).xyz * 2 - 1;
float3 c = Texture2DSampleLevel(Tex, TexSampler, uz, 0).xyz * 2 - 1;
float3 d;
if (Turn > 0.5) { d = w.x * (a.x * float3(0,0,-1) + a.y * float3(0,-1,0)) + w.y * (b.x * float3(0,0,-1) + b.y * float3(-1,0,0)) + w.z * (c.x * float3(0,1,0) + c.y * float3(-1,0,0)); }
else { d = w.x * (a.x * float3(0,1,0) + a.y * float3(0,0,1)) + w.y * (b.x * float3(1,0,0) + b.y * float3(0,0,1)) + w.z * (c.x * float3(1,0,0) + c.y * float3(0,-1,0)); }
return normalize(N + d * NorX);
""",
}


def new_mat(name):
    p = GP + "/" + name
    if EAL.does_asset_exist(p):
        return EAL.load_asset(p), False
    return AT.create_asset(name, GP, unreal.Material, unreal.MaterialFactoryNew()), True


def scan_master():
    m, fresh = new_mat("M_Scan3")
    if not fresh:
        return m
    sp(m, tangent_space_normal=False)
    bad = []

    def E(cls, x, y, **kw):
        return sp(ML.create_material_expression(m, cls, x, y), **kw)
    pos, nrm = E(unreal.MaterialExpressionWorldPosition, -900, 0), E(unreal.MaterialExpressionVertexNormalWS, -900, 100)
    sc = {k: E(unreal.MaterialExpressionScalarParameter, -900, 200 + 60 * i, parameter_name=k, default_value=v)
          for i, (k, v) in enumerate((("Tile", 200.0), ("Turn", 0.0), ("TintAmt", 0.0), ("RoughX", 1.0), ("NorX", 1.0), ("Metal", 0.0), ("Con", 1.0), ("Patch", 0.0), ("SlabX", 0.0), ("SlabY", 0.0)))}
    tint = E(unreal.MaterialExpressionVectorParameter, -900, 800, parameter_name="Tint", default_value=unreal.LinearColor(.5, .5, .5, 1))
    white = EAL.load_asset("/Engine/EngineResources/WhiteSquareTexture")
    fnor = EAL.load_asset("/Engine/EngineMaterials/DefaultNormal")
    for i, (k, tn, extra, prop, ot) in enumerate((
            ("col", "Col", ("TintAmt", "Con", "Patch", "SlabX", "SlabY"), unreal.MaterialProperty.MP_BASE_COLOR, unreal.CustomMaterialOutputType.CMOT_FLOAT3),
            ("rgh", "Rough", ("RoughX",), unreal.MaterialProperty.MP_ROUGHNESS, unreal.CustomMaterialOutputType.CMOT_FLOAT1),
            ("nor", "Nor", ("NorX",), unreal.MaterialProperty.MP_NORMAL, unreal.CustomMaterialOutputType.CMOT_FLOAT3))):
        st = {"col": unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, "rgh": unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR,
              "nor": unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL}[k]
        t = E(unreal.MaterialExpressionTextureObjectParameter, -900, 1000 + 250 * i, parameter_name=tn, texture=fnor if k == "nor" else white)
        ssp(t, sampler_type=st)
        names = ["P", "N", "Tile", "Turn"] + list(extra) + (["Tint"] if k == "col" else []) + ["Tex"]
        ins = []
        for q in names:
            ci = unreal.CustomInput()
            ci.set_editor_property("input_name", q)
            ins.append(ci)
        cu = E(unreal.MaterialExpressionCustom, -300, 300 * i, code=_HL[k], output_type=ot, inputs=ins)
        for q in names:
            src = {"P": pos, "N": nrm, "Tint": tint, "Tex": t}.get(q) or sc[q]
            if not ML.connect_material_expressions(src, "", cu, q):
                bad.append("%s.%s" % (k, q))
        if not ML.connect_material_property(cu, "", prop):
            bad.append("-> " + k)
    ML.connect_material_property(sc["Metal"], "", unreal.MaterialProperty.MP_METALLIC)
    ML.recompile_material(m)
    EAL.save_loaded_asset(m)
    log((u"FLAG scan material: not connected: %s" % bad) if bad else u"scan material made: colour, roughness, normal, all connected")
    return m


def plain_master():
    m, fresh = new_mat("M_Plain2")
    if fresh:
        c = sp(ML.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -400, 0), parameter_name="Tint")
        r = sp(ML.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -400, 200), parameter_name="RoughX", default_value=0.5)
        ML.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
        ML.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
        k = sp(ML.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -400, 400), parameter_name="Metal", default_value=0.0)
        ML.connect_material_property(k, "", unreal.MaterialProperty.MP_METALLIC)
        ML.recompile_material(m)
        EAL.save_loaded_asset(m)
    return m


def glass_material():
    """thin clear glazing: Thin Translucent, transmittance 0.90 (a drawing choice), no colour, no glow"""
    m, fresh = new_mat("M_Glass5")
    if not fresh:
        return m
    sp(m, blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT, two_sided=True)
    ssp(m, shading_model=unreal.MaterialShadingModel.MSM_THIN_TRANSLUCENT,
        translucency_lighting_mode=unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
    for prop, v in ((unreal.MaterialProperty.MP_BASE_COLOR, 0.0), (unreal.MaterialProperty.MP_ROUGHNESS, 0.0),
                    (unreal.MaterialProperty.MP_OPACITY, 0.0)):
        ML.connect_material_property(sp(ML.create_material_expression(m, unreal.MaterialExpressionConstant, -300, 0), r=v), "", prop)
    # glass walls and balustrades lose their reflection within 14 m of the camera: stacked panes there stay grainy at any
    # sample count (a rare reflected path carries all the light); windows, and everything seen from outside, keep it
    E = lambda cls, y, **kw: sp(ML.create_material_expression(m, cls, -900, y), **kw)
    wp, cp = E(unreal.MaterialExpressionWorldPosition, 600), E(unreal.MaterialExpressionCameraPositionWS, 700)
    ne = E(unreal.MaterialExpressionScalarParameter, 800, parameter_name="NearClear", default_value=0.0)
    cu = E(unreal.MaterialExpressionCustom, 900, output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT1,
           code="return S * lerp(1.0, saturate((distance(P, C) - 1400.0) / 400.0), K);",
           inputs=[sp(unreal.CustomInput(), input_name=q) for q in ("P", "C", "K", "S")])
    se = E(unreal.MaterialExpressionScalarParameter, 1000, parameter_name="Spec", default_value=0.5)
    if not all([ML.connect_material_expressions(wp, "", cu, "P"), ML.connect_material_expressions(cp, "", cu, "C"),
                ML.connect_material_expressions(ne, "", cu, "K"), ML.connect_material_expressions(se, "", cu, "S"), ML.connect_material_property(cu, "", unreal.MaterialProperty.MP_SPECULAR)]):
        log(u"FLAG glass: near switch not connected")
    try:
        o = ML.create_material_expression(m, unreal.MaterialExpressionThinTranslucentMaterialOutput, -100, 400)
        t = sp(ML.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -400, 400), parameter_name="Through", default_value=lin("F3F5F4"))
        if not ML.connect_material_expressions(t, "", o, ""):
            log(u"FLAG glass: transmittance not connected")
    except Exception as ex:
        log(u"FLAG glass: %s" % str(ex)[:120])
    ML.recompile_material(m)
    EAL.save_loaded_asset(m)
    return m


def pane_material():
    """v1.73: glass of the inside pictures: a fine random dot mask (1 mm) of a soft mirror, 4 % seen straight on, more at flat angles (v1.79; a sharp 9 % showed the outline of roof and gallery as hard pale bands); between the dots the camera looks
    through freely, so the drawn sky stays visible (behind real translucent glass the path tracer shows only the small light picture)"""
    m, fresh = new_mat("M_Pane3")
    if not fresh:
        return m
    sp(m, blend_mode=unreal.BlendMode.BLEND_MASKED, two_sided=True)
    ssp(m, opacity_mask_clip_value=0.5)
    P = unreal.MaterialProperty
    E = lambda cls, y, **kw: sp(ML.create_material_expression(m, cls, -900, y), **kw)
    wp, cv, nv = E(unreal.MaterialExpressionWorldPosition, 0), E(unreal.MaterialExpressionCameraVectorWS, 100), E(unreal.MaterialExpressionVertexNormalWS, 200)
    cu = E(unreal.MaterialExpressionCustom, 300, output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT1, inputs=[sp(unreal.CustomInput(), input_name=q) for q in ("W", "V", "N")], code="""
int3 c = int3(floor(W * 10.0)); uint h = uint(c.x) * 1597334677u ^ uint(c.y) * 3812015801u ^ uint(c.z) * 2798796415u;
h = (h ^ (h >> 15)) * 2654435769u; h ^= h >> 16;
float f = 0.04 + 0.35 * pow(1.0 - saturate(abs(dot(V, N))), 5.0);
return float(h) / 4294967296.0 < f ? 1.0 : 0.0;""")
    ok = [ML.connect_material_expressions(a, "", cu, b) for a, b in ((wp, "W"), (cv, "V"), (nv, "N"))] + [ML.connect_material_property(cu, "", P.MP_OPACITY_MASK)]
    for prop, v in ((P.MP_BASE_COLOR, 0.95), (P.MP_METALLIC, 1.0), (P.MP_ROUGHNESS, 0.3)):
        ok.append(ML.connect_material_property(sp(ML.create_material_expression(m, unreal.MaterialExpressionConstant, -300, 0), r=v), "", prop))
    log(u"pane material made" if all(ok) else u"FLAG pane material: connections %s" % ok)
    ML.recompile_material(m)
    EAL.save_loaded_asset(m)
    return m


def water_material():
    """v1.83: river water of the stream edge blocks (water_master, M_EdgeWater4 of bergama_ue5_edge_blocks_v1.py): the body colour grows with the real depth, small gentle waves;
    here the depth map lies round Mid, not round 0, 0"""
    m, fresh = new_mat("M_Water6")
    if not fresh:
        return m
    P = unreal.MaterialProperty
    sp(m, blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT, two_sided=True, tangent_space_normal=False)
    ssp(m, shading_model=unreal.MaterialShadingModel.MSM_THIN_TRANSLUCENT, translucency_lighting_mode=unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
    E = lambda cls, x, y, **kw: sp(ML.create_material_expression(m, cls, x, y), **kw)
    V = lambda n, h, y: E(unreal.MaterialExpressionVectorParameter, -900, y, parameter_name=n, default_value=lin(h))
    F = lambda n, v, y: E(unreal.MaterialExpressionScalarParameter, -900, y, parameter_name=n, default_value=v)
    wp = E(unreal.MaterialExpressionWorldPosition, -900, 300)
    tx = E(unreal.MaterialExpressionTextureObjectParameter, -900, 400, parameter_name="Depth", texture=EAL.load_asset("/Engine/EngineResources/WhiteSquareTexture"))
    ssp(tx, sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    cust = lambda y, ot, names, code: E(unreal.MaterialExpressionCustom, -500, y, output_type=ot, code=code, inputs=[sp(unreal.CustomInput(), input_name=q) for q in names])
    op = cust(400, unreal.CustomMaterialOutputType.CMOT_FLOAT1, ("P", "Size", "A", "B", "R", "Tex", "Mid"),
              "float d = Texture2DSampleLevel(Tex, TexSampler, (P.xy - Mid.xy) / Size + 0.5, 0).r * 2.0; return lerp(A, B, 1.0 - exp(-d / R));")
    no = cust(700, unreal.CustomMaterialOutputType.CMOT_FLOAT3, ("P", "K"), _NOISE + """
#define HH(q) (ns.n((q) / float2(120.0, 75.0)) * 2.0 + ns.n((q) / float2(43.0, 31.0) + 5.0) * 0.45)
float2 q = P.xy; float e = 3.0;
float gx = (HH(q + float2(e, 0)) - HH(q - float2(e, 0))) / (2 * e), gy = (HH(q + float2(0, e)) - HH(q - float2(0, e))) / (2 * e);
return normalize(float3(-gx * K, -gy * K, 1.0));""")
    bo = cust(0, unreal.CustomMaterialOutputType.CMOT_FLOAT3, ("P", "C", "L", "K"), _NOISE + """
float w = ns.n(P.xy / float2(420.0, 520.0)) * 2.0;
float a = 0.5 + 0.5 * cos(6.2832 * (P.x / 38.0 + w + ns.n(P.xy / float2(130.0, 210.0))));
float b = 0.5 + 0.5 * cos(6.2832 * (P.x / 21.0 - w + ns.n(P.xy / float2(80.0, 120.0) + 9.0) * 0.9));
float s = pow(a, 12.0) * smoothstep(0.45, 0.95, ns.n(P.xy / float2(40.0, 85.0) + 3.0)) + 0.8 * pow(b, 8.0) * smoothstep(0.45, 0.95, ns.n(P.xy / float2(24.0, 50.0) + 17.0));
return lerp(C, L, saturate(K * s * smoothstep(0.2, 0.7, ns.n(P.xy / 420.0))));""")      # short broken crests along the river, no closed rings, in calm patches
    o = E(unreal.MaterialExpressionThinTranslucentMaterialOutput, -100, 900)
    c = ML.connect_material_expressions
    ok = [c(wp, "", op, "P"), c(F("Size", 2400.0, 450), "", op, "Size"), c(F("Clear", 0.1, 500), "", op, "A"), c(F("Deep", 0.6, 550), "", op, "B"), c(F("Ref", 0.3, 600), "", op, "R"), c(tx, "", op, "Tex"), c(V("Mid", "000000", 650), "", op, "Mid"),
          c(wp, "", no, "P"), c(F("Wave", 0.5, 750), "", no, "K"), c(V("Through", "BDCDD2", 900), "", o, ""),
          c(wp, "", bo, "P"), c(V("Body", "5C7A86", 0), "", bo, "C"), c(V("Light", "A2B6B5", 100), "", bo, "L"), c(F("Ripple", 0.35, 200), "", bo, "K"), ML.connect_material_property(bo, "", P.MP_BASE_COLOR), ML.connect_material_property(op, "", P.MP_OPACITY), ML.connect_material_property(no, "", P.MP_NORMAL)]
    for prop, v in ((P.MP_ROUGHNESS, 0.05), (P.MP_SPECULAR, 0.255)):
        ok.append(ML.connect_material_property(E(unreal.MaterialExpressionConstant, -400, 100, r=v), "", prop))
    log(u"river water material made" if all(ok) else u"FLAG river water: not connected: %s" % [i for i, q in enumerate(ok) if not q])
    ML.recompile_material(m)
    EAL.save_loaded_asset(m)
    return m


def water_depth(mi, key):
    """depth map of <key>_depth.json / .png (bergama_ue5_bed_split_v1.py), measured in the site model; the water level is never moved"""
    p = os.path.join(IFC_DIR, SITE_OF.get(key, key) + "_depth.json")
    if not os.path.isfile(p):
        log(u"FLAG river water %s: no %s: drawn as deep water everywhere (run bergama_ue5_bed_split_v1.py)" % (key, os.path.basename(p)))
        return
    d = json.load(open(p, encoding="utf-8"))
    x = import_tex(p[:-5] + ".png", GP + "/Depth", "depth")
    ssp(x, compression_settings=unreal.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP, never_stream=True, mip_gen_settings=unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS,
        address_x=unreal.TextureAddress.TA_CLAMP, address_y=unreal.TextureAddress.TA_CLAMP)
    EAL.save_loaded_asset(x)
    ML.set_material_instance_texture_parameter_value(mi, "Depth", x)
    ML.set_material_instance_vector_parameter_value(mi, "Mid", unreal.LinearColor(d["mid"][0] * 100.0, -d["mid"][1] * 100.0, 0.0, 1.0))
    ML.set_material_instance_scalar_parameter_value(mi, "Size", d["size_m"] * 100.0)
    log(u"river water %s: depth in the site model median %.2f m, 90 %% of the water under %.2f m, deepest %.2f m" % (key, d["median"], d["p90"], d["deepest"]))


_MI = {}


def mat(role, two=False):
    """material instance of one MAT row"""
    if role == "pane":
        return pane_material()
    if role in ("glass", "glass_wall"):
        n = "MI_%s5_%s" % (role, CFG["look"])
        p = GP + "/MI/" + n
        mi = EAL.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(n, GP + "/MI", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        ML.set_material_instance_parent(mi, glass_material())
        ML.set_material_instance_scalar_parameter_value(mi, "NearClear", 1.0 if role == "glass_wall" and CFG.get("side") not in ("in", "out") else 0.0)
        ML.set_material_instance_vector_parameter_value(mi, "Through", lin(PAL["glass"]))
        ML.set_material_instance_scalar_parameter_value(mi, "Spec", LOOKS[CFG["look"]].get("glass", 0.5))
        ML.update_material_instance(mi)
        EAL.save_loaded_asset(mi)
        return mi
    if role == "water":
        n = "MI_water6_" + CFG.get("site_key", "x")
        p = GP + "/MI/" + n
        mi = EAL.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(n, GP + "/MI", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        ML.set_material_instance_parent(mi, water_material())
        for q, h in zip(("Body", "Through", "Light"), WATER):
            ML.set_material_instance_vector_parameter_value(mi, q, lin(h))
        calm = any(q.startswith("T") for q in CFG["views"])
        for q, v in (("Clear", WATER_CLEAR), ("Deep", WATER_DEEP), ("Ref", WATER_REF), ("Wave", WAVE * (0.5 if calm else 1.0)), ("Ripple", RIPPLE)):
            ML.set_material_instance_scalar_parameter_value(mi, q, v)
        if CFG.get("site_key"):
            water_depth(mi, CFG["site_key"])
        ML.update_material_instance(mi)
        EAL.save_loaded_asset(mi)
        return mi
    k = role + ("_2s" if two else "")
    if k in _MI:
        return _MI[k]
    aid, hx, amt, tile, rx, nx, turn, metal = MAT[role]
    p = GP + "/MI/MI_" + k
    mi = EAL.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(
        "MI_" + k, GP + "/MI", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    T = {}
    if aid:
        try:
            T = {q: tex_asset(aid, q, f) for q, f in scan_files(aid).items()}
        except Exception as ex:
            log(u"FLAG scan %s for %s: %s: plain colour used" % (aid, role, str(ex)[:100]))
    full = bool(T.get("col") and T.get("nor") and T.get("rough"))
    if aid and T and not full:
        log(u"FLAG scan %s for %s: only %s: plain colour used" % (aid, role, u", ".join(sorted(T))))
    ML.set_material_instance_parent(mi, scan_master() if full else plain_master())
    ML.set_material_instance_vector_parameter_value(mi, "Tint", lin(hx))
    ML.set_material_instance_scalar_parameter_value(mi, "RoughX", float(rx if full or not aid else 0.7))
    ML.set_material_instance_scalar_parameter_value(mi, "Metal", float(metal))
    if full:
        for q, n in (("col", "Col"), ("nor", "Nor"), ("rough", "Rough")):
            ML.set_material_instance_texture_parameter_value(mi, n, T[q])
        for n, v in (("Tile", tile * 100.0), ("Turn", turn), ("TintAmt", amt), ("NorX", nx), ("Con", CONTRAST.get(role, 1.0)), ("Patch", PATCH.get(role, 0.0)), ("SlabX", JOINT.get(role, (0, 0))[0]), ("SlabY", JOINT.get(role, (0, 0))[1])):
            ML.set_material_instance_scalar_parameter_value(mi, n, float(v))
    if two:
        try:
            o = mi.get_editor_property("base_property_overrides")
            sp(o, override_two_sided=True, two_sided=True)
            sp(mi, base_property_overrides=o)
        except Exception as ex:
            log(u"FLAG two-sided %s not set (%s)" % (role, str(ex)[:80]))
    ML.update_material_instance(mi)
    EAL.save_loaded_asset(mi)
    log(u"material %s: %s" % (k, u"scan %s, tint %s %.0f %%, tile %.1f m" % (aid, hx, amt * 100, tile) if full else u"plain %s" % hx))
    _MI[k] = mi
    return mi


# ---- model
def nanite_off(sm):
    ns = sm.get_editor_property("nanite_settings")
    was = ns.get_editor_property("enabled")
    if was:
        ns.set_editor_property("enabled", False)
        unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).set_nanite_settings(sm, ns, True)
    return was


def import_site(key):
    """v1.54: the site model of this building, tag BGA_site; the paved strip of the building file is hidden where the site is real"""
    src = os.path.join(IFC_DIR, SITE_OF.get(key, key) + "_site_clean.glb")
    bed = src.replace("_site_clean.glb", "_site_bed.glb")     # v1.81: flat bed and earth bank apart (bergama_ue5_bed_split_v1.py)
    if os.path.isfile(bed) and os.path.isfile(src) and os.path.getmtime(bed) > os.path.getmtime(src):
        src = bed
    else:
        log(u"FLAG site %s: no newer %s: the whole river bed surface counts as earth bank" % (key, os.path.basename(bed)))
    if not os.path.isfile(src):
        log(u"FLAG site %s: no %s (run bergama_site_clean_v1.py): uncut site used, upright site faces can stand in the rooms" % (key, os.path.basename(src)))
        src = src.replace("_site_clean.glb", "_site.glb")
    if not os.path.isfile(src):
        log(u"FLAG site %s: no %s: invented lawn and trees instead" % (key, src))
        return False
    mark = "src_%d_%d" % (os.path.getmtime(src), os.path.getsize(src))
    have = actors("BGA_site")
    C = lambda a: a.get_components_by_class(unreal.StaticMeshComponent)
    if have and mark in [str(t) for t in have[0].get_editor_property("tags")] and all(c.get_editor_property("static_mesh") for a in have for c in C(a)):
        log(u"site %s: %d actors already imported" % (key, len(have)))
    else:
        for a in have:
            EAS.destroy_actor(a)
        t0, dest = time.time(), "%s/Site_%s_%d" % (GP, key + "_site", int(time.time()))
        before = set(a.get_path_name() for a in actors())
        pa = unreal.ImportAssetParameters()
        sp(pa, is_automated=True)
        if unreal.InterchangeManager.get_interchange_manager_scripted().import_scene(dest, unreal.InterchangeManager.create_source_data(src), pa) is False:
            raise RuntimeError(u"GLB import of %s failed" % src)
        have = [a for a in actors() if a.get_path_name() not in before]
        for a in have:
            a.set_editor_property("tags", [unreal.Name("BGA_site"), unreal.Name(mark)])
        EAL.save_directory(dest, only_if_is_dirty=False, recursive=True)
        log(u"site %s: %d actors imported, %.0f s" % (key, len(have), time.time() - t0))
    CFG["site_key"] = key                                    # v1.83: whose depth map the water takes
    used, miss = {}, set()
    for a in have:
        for c in C(a):
            sm = c.get_editor_property("static_mesh")
            if not sm:
                continue
            nanite_off(sm)
            if "Plinth" in a.get_actor_label():              # not in the Archicad model: closes the gap between floor edge and lower ground
                c.set_visibility(env("BGA_PLINTH", "1") != "0")
                log(u"  added plinth under the floor edge: %s" % ("on" if env("BGA_PLINTH", "1") != "0" else "off"))
            sm.get_editor_property("body_setup").set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
            c.set_collision_enabled(unreal.CollisionEnabled.QUERY_ONLY)
            cls, _, sf = a.get_actor_label().partition("__")
            sl, last = sf.lower().replace("_", " "), "OBJECT" if "OBJECT" in cls else cls.split("-")[-1]
            role = ("timber" if str(CFG.get("key")).startswith("hub") and re.search(r"Canopy.*COLUMN", cls) else None) or \
                next((r for cp, spat, r in SITE_RULES if re.search(cp, cls) and re.search(spat, sl)), None) or \
                next((r for cp, spat, r in RULES if cp != "SITE" and re.match(cp + "$", last) and re.search(spat, sl)), None)
            if role is None:
                miss.add(a.get_actor_label())
                role = "concrete"
            if role in ("water", "glass", "glass_wall"):
                c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
            c.set_material(0, mat(role, two=role not in ("water", "glass", "glass_wall")))
            used.setdefault(role, []).append(a.get_actor_label())
    for r, v in sorted(used.items()):
        log(u"  site %s <- %s" % (r, u", ".join(sorted(v))[:260]))
    if miss:
        log(u"FLAG site surfaces without a rule, given concrete: %s" % u", ".join(sorted(miss)))
    if not used.get("water"):
        log(u"FLAG site %s: no water surface in the model" % key)
    for a in actors("BGA_ds"):
        if a.get_actor_label().startswith("SITE__"):
            a.set_actor_hidden_in_game(True)
            for c in C(a):
                c.set_visibility(False)
                c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    return True


def bank_walls(key):
    """v1.75: stone walls of the river bank, an own model in the frame of the site (tag BGA_bank); no file = none, an older import is taken out"""
    src, have = os.path.join(IFC_DIR, SITE_OF.get(key, key) + "_bank.glb"), actors("BGA_bank")
    mark = "src_%d_%d" % (os.path.getmtime(src), os.path.getsize(src)) if os.path.isfile(src) else ""
    C = lambda a: a.get_components_by_class(unreal.StaticMeshComponent)
    if not mark or not have or mark not in [str(t) for t in have[0].get_editor_property("tags")] or not all(c.get_editor_property("static_mesh") for a in have for c in C(a)):
        for a in have:
            EAS.destroy_actor(a)
        if not mark:
            return
        dest, before = "%s/Bank_%s_%d" % (GP, key, int(time.time())), set(a.get_path_name() for a in actors())
        pa = unreal.ImportAssetParameters()
        sp(pa, is_automated=True)
        if unreal.InterchangeManager.get_interchange_manager_scripted().import_scene(dest, unreal.InterchangeManager.create_source_data(src), pa) is False:
            raise RuntimeError(u"GLB import of %s failed" % src)
        have = [a for a in actors() if a.get_path_name() not in before]
        for a in have:
            a.set_editor_property("tags", [unreal.Name("BGA_bank"), unreal.Name(mark)])
        EAL.save_directory(dest, only_if_is_dirty=False, recursive=True)
    n = 0
    for a in have:
        for c in C(a):
            nanite_off(c.get_editor_property("static_mesh"))
            c.set_material(0, mat("bank_stone", two=True))      # v1.77: Bergama bridge stone as blocks with joints
            n += 1
    log(u"bank walls %s: %d mesh(es) from %s" % (key, n, os.path.basename(src)) if n else u"FLAG bank walls %s: no mesh after the import" % key)


def lane_edges(key):
    """v1.55: the line along both open sides of the bike lane, from <key>_lane.json: 12 cm wide, 4 cm high, inside the lane"""
    p = os.path.join(IFC_DIR, SITE_OF.get(key, key) + "_lane.json")
    if not os.path.isfile(p):
        log(u"FLAG bike lane %s: no %s: no edge line" % (key, os.path.basename(p)))
        return
    xf, total = [], 0.0
    for x0, y0, z0, x1, y1, z1, nx, ny in json.load(open(p, encoding="utf-8")):
        d = math.hypot(x1 - x0, y1 - y0)
        if d < 0.01:
            continue
        xf.append(unreal.Transform(unreal.Vector(((x0 + x1) / 2 + 0.06 * nx) * 100, -((y0 + y1) / 2 + 0.06 * ny) * 100, (z0 + z1) / 2 * 100),
                                   unreal.Rotator(roll=0, pitch=math.degrees(math.atan2(z1 - z0, d)), yaw=math.degrees(math.atan2(-(y1 - y0), x1 - x0))),
                                   unreal.Vector(math.hypot(d, z1 - z0), 0.12, 0.04)))
        total += d
    if not xf:
        log(u"FLAG bike lane %s: no open edges in %s" % (key, os.path.basename(p)))
        return
    a = scatter(EAL.load_asset("/Engine/BasicShapes/Cube"), xf, "BGA_lane_edge")
    a.get_component_by_class(unreal.InstancedStaticMeshComponent).set_material(0, mat("lane_edge"))
    log(u"bike lane %s: edge line on %d pieces, %.0f m (colour of the board, not in Archicad)" % (key, len(xf), total))


def bar(p, q, z0, z1, w):
    """a box from p to q (m, plan), z0 - z1 high, w wide -> transform of the engine's 1 m cube"""
    return unreal.Transform(unreal.Vector((p[0] + q[0]) * 50, -(p[1] + q[1]) * 50, (z0 + z1) * 50), unreal.Rotator(roll=0, pitch=0, yaw=math.degrees(math.atan2(-(q[1] - p[1]), q[0] - p[0]))),
                            unreal.Vector(math.hypot(q[0] - p[0], q[1] - p[1]), w, z1 - z0))


def railings(key):
    """v1.73: the glass balustrades of the file (places, length, height from <key>_rail.json) drawn as built glass railings. Sizes are drawing choices:
    glass 20 mm, joints about every 1.2 m with 4 mm green edges, cap 100 x 40 mm, base shoe 100 x 100 mm (v1.79: as in the N6 build script), end covers 30 mm"""
    p, src = os.path.join(IFC_DIR, key + "_rail.json"), os.path.join(IFC_DIR, key + ".glb")
    if not os.path.isfile(p):
        log(u"glass railings %s: none in the file" % key)
        return
    D = json.load(open(p, encoding="utf-8"))
    if D["size"] != os.path.getsize(src):
        log(u"FLAG glass railings %s: %s.glb is newer than the railing list (run bergama_ue5_extras_v2.py): the plain glass walls of the file are drawn" % (key, key))
        return
    X, total = {"glass": [], "glass_edge": [], "rail_metal": []}, 0.0
    D["rows"] += [q + (0.0,) for q in RAIL_ADD.get(key, [])]
    ends = [(i, (r_[a], r_[a + 1]), math.atan2(r_[3] - r_[1], r_[2] - r_[0])) for i, r_ in enumerate(D["rows"]) for a in (0, 2)]
    for i, (x0, y0, x1, y1, z0, z1, _w) in enumerate(D["rows"]):
        L = math.hypot(x1 - x0, y1 - y0)
        ux, uy, n = (x1 - x0) / L, (y1 - y0) / L, max(1, int(round(L / 1.2)))
        at = lambda s: (x0 + ux * s, y0 + uy * s)
        more = []
        for e, s in (((x0, y0), 0.0), ((x1, y1), L)):        # at a corner cap and shoe run on to the next piece; an end cover everywhere but on a straight run
            near = [abs(math.sin(a - math.atan2(uy, ux))) > 0.5 for j, q, a in ends if j != i and math.hypot(q[0] - e[0], q[1] - e[1]) < 0.12]
            more.append(0.05 if any(near) else 0.0)
            if not near or any(near):
                X["rail_metal"].append(bar(at(s if s == 0 else L - 0.03), at(0.03 if s == 0 else L), z0, z1, 0.10))
        X["rail_metal"] += [bar(at(-more[0]), at(L + more[1]), z1 - 0.04, z1, 0.10), bar(at(-more[0]), at(L + more[1]), z0, z0 + 0.10, 0.10)]
        for k in range(n):
            a, b = L * k / n + 0.006, L * (k + 1) / n - 0.006
            X["glass"].append(bar(at(a + 0.004), at(b - 0.004), z0 + 0.09, z1 - 0.035, 0.02))
            X["glass_edge"] += [bar(at(a), at(a + 0.004), z0 + 0.09, z1 - 0.035, 0.02), bar(at(b - 0.004), at(b), z0 + 0.09, z1 - 0.035, 0.02)]
        total += L
    for x0, y0, x1, y1, z0, ta, tb, hand, door in TALL_GLASS.get(key, []):      # v1.79: foot, top along the slope, uprights about every 1.5 m, hand bar
        L = math.hypot(x1 - x0, y1 - y0)
        at = lambda s: (x0 + (x1 - x0) * s / L, y0 + (y1 - y0) * s / L)
        n = max(1, int(round(L / 1.5)))
        for a, b in ((0.0, door[0]), (door[1], L)) if door else ((0.0, L),):
            X["rail_metal"].append(bar(at(a), at(b), z0, z0 + 0.08, 0.14))
        for k in range(n + 1):
            s = min(max(L * k / n, 0.025), L - 0.025)
            X["rail_metal"].append(bar(at(s - 0.025), at(s + 0.025), door[2] if door and door[0] < s < door[1] else z0, ta + (tb - ta) * s / L, 0.14))
        m, sl = bar((x0, y0), (x1, y1), (ta + tb) / 2 - 0.06, (ta + tb) / 2, 0.14), math.atan2(tb - ta, L)
        X["rail_metal"].append(unreal.Transform(m.translation, unreal.Rotator(roll=0, pitch=math.degrees(sl), yaw=math.degrees(math.atan2(-(y1 - y0), x1 - x0))), unreal.Vector(L / math.cos(sl), 0.14, 0.06)))
        if hand:
            X["rail_metal"].append(bar(at(0.0), at(L), hand - 0.05, hand, 0.20))
    log(u"additions %s, not in Archicad: %.2f m glass railing on open edges, slim frames on %d tall glass walls" % (key, sum(math.hypot(q[2] - q[0], q[3] - q[1]) for q in RAIL_ADD.get(key, [])), len(TALL_GLASS.get(key, []))))
    cube = EAL.load_asset("/Engine/BasicShapes/Cube")
    for q, xf in X.items():
        a = scatter(cube, xf, "BGA_rail_" + q)
        a.get_component_by_class(unreal.InstancedStaticMeshComponent).set_material(0, mat(("pane" if CFG.get("side") == "in" else "glass_wall") if q == "glass" else q))
    log(u"glass railings %s: %d runs, %.1f m, %d panels (place, length and height from the file; cap, shoe, end covers, joints and glass edges added by this script)" % (key, len(D["rows"]), total, len(X["glass"])))


def door_handles(key):
    """v1.78: glazed doors read as doors: a pull bar on both sides; panes wider than 1.5 m get a middle joint and two bars. Sizes are drawing choices"""
    p, src = os.path.join(IFC_DIR, key + "_doors.json"), os.path.join(IFC_DIR, key + ".glb")
    if not os.path.isfile(p):
        log(u"door handles %s: no list (run bergama_ue5_doors_v1.py)" % key)
        return
    D = json.load(open(p))
    if D["size"] != os.path.getsize(src):
        log(u"FLAG door handles %s: %s.glb is newer than the list (run bergama_ue5_doors_v1.py): none drawn" % (key, key))
        return
    X, wide = {"timber": [], "rail_metal": []}, 0
    for x0, y0, x1, y1, z0, z1 in D["rows"]:
        L = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        at = lambda s, o=0.0: (x0 + ux * s - uy * o, y0 + uy * s + ux * o)
        if L > 1.5:
            wide += 1
            X["timber"] += [bar(at(L / 2 - 0.055), at(L / 2 - 0.003), z0 - 0.02, z1 + 0.02, 0.05), bar(at(L / 2 + 0.003), at(L / 2 + 0.055), z0 - 0.02, z1 + 0.02, 0.05)]
        m = min(max(1.05, z0 + 0.5), z1 - 0.5)
        for s in ((L / 2 - 0.10, L / 2 + 0.10) if L > 1.5 else (L - 0.06,)):
            for o in (0.055, -0.055):                       # bar and its two holders
                X["rail_metal"] += [bar(at(s - 0.0125, o), at(s + 0.0125, o), m - 0.40, m + 0.40, 0.025)] + [
                    bar(at(s, o), at(s, 0.0), m + h, m + h + 0.02, 0.02) for h in (-0.34, 0.32)]
    cube = EAL.load_asset("/Engine/BasicShapes/Cube")
    for q, xf in X.items():
        if xf:
            scatter(cube, xf, "BGA_door_" + q).get_component_by_class(unreal.InstancedStaticMeshComponent).set_material(0, mat(q))
    log(u"door handles %s: %d glazed door panes from the file, %d wide ones with a middle joint (additions, not in Archicad)" % (key, len(D["rows"]), wide))


def books(key):
    """v1.73: book shapes on the drawn shelves (<key>_shelf.json): standing rows, some leaning, gaps, small lying stacks; sizes and colours are drawing choices"""
    p = os.path.join(IFC_DIR, key + "_shelf.json")
    if not os.path.isfile(p):
        return
    rnd, X, n, ends = random.Random(41), {}, 0, 0
    rows = json.load(open(p, encoding="utf-8"))["rows"]
    for x0, y0, x1, y1, z, clear in rows:
        ax = x1 - x0 >= y1 - y0
        L, dep, yaw = (x1 - x0, y1 - y0, 0.0) if ax else (y1 - y0, x1 - x0, 90.0)
        cx, cy, top = (x0 + x1) / 2, (y0 + y1) / 2, min(0.29, clear - 0.015)

        def one(s, zc, w, h, d, pitch=0.0):
            u, v = (x0 + s, cy) if ax else (cx, y0 + s)
            X.setdefault("book%d" % rnd.randrange(len(BOOKS)), []).append(unreal.Transform(unreal.Vector(u * 100, -v * 100, zc * 100), unreal.Rotator(roll=0, pitch=pitch, yaw=yaw), unreal.Vector(w, d, h)))
        s = 0.03 + rnd.uniform(0, 0.15)
        while s < L - 0.1:
            if rnd.random() < 0.14:                          # a lying stack
                zz = z
                for _ in range(rnd.randint(2, 4)):
                    h = rnd.uniform(0.018, 0.035)
                    if zz + h > z + clear - 0.02 or s + 0.24 > L - 0.02:
                        break
                    one(s + 0.12 + rnd.uniform(-0.01, 0.01), zz + h / 2, rnd.uniform(0.19, 0.24), h, min(dep - 0.06, rnd.uniform(0.14, 0.2)))
                    zz += h
                    n += 1
                s += 0.27
            else:
                H, same = rnd.uniform(0.70, 0.97) * top, rnd.random() < 0.3      # one series of similar height; v1.89: most rows are mixed
                for _ in range(rnd.randint(5, 16)):
                    w, h, d = rnd.uniform(0.014, 0.042), max(0.14, H * rnd.uniform(0.96 if same else 0.76, 1.0)), min(dep - 0.05, rnd.uniform(0.15, 0.22))
                    if s + w > L - 0.03:
                        break
                    one(s + w / 2, z + h / 2, w - 0.001, h, d)
                    s += w
                    n += 1
                w, h, a = rnd.uniform(0.02, 0.035), 0.8 * H, math.radians(rnd.uniform(9, 15))
                if rnd.random() < 0.5 and s + h * math.sin(a) + 2 * w < L - 0.03:      # the last one leans on the row
                    q = h * math.sin(a) + w * math.cos(a)
                    one(s + q / 2 + 0.002, z + (h * math.cos(a) + w * math.sin(a)) / 2, w, h, min(dep - 0.05, 0.18), math.degrees(a))
                    s += q
                    n += 1
                elif rnd.random() < 0.6 and s + 0.14 < L - 0.03:                       # v1.89: a steel bookend closes the row: upright plate and its foot
                    for u0, w, h in ((0.0012, 0.0018, 0.16), (0.055, 0.108, 0.0018)):
                        u, v = (x0 + s + u0, cy) if ax else (cx, y0 + s + u0)
                        X.setdefault("rail_metal", []).append(unreal.Transform(unreal.Vector(u * 100, -v * 100, (z + h / 2) * 100), unreal.Rotator(roll=0, pitch=0, yaw=yaw), unreal.Vector(w, 0.11, h)))
                    s += 0.12
                    ends += 1
            s += rnd.uniform(0.0, 0.08) if rnd.random() < 0.6 else rnd.uniform(0.1, 0.4)
    cube = EAL.load_asset("/Engine/BasicShapes/Cube")
    for q, xf in X.items():
        scatter(cube, xf, "BGA_" + q).get_component_by_class(unreal.InstancedStaticMeshComponent).set_material(0, mat(q))
    log(u"books %s: %d book shapes and %d bookends on %d shelf boards (added by this script, sizes and colours are drawing choices)" % (key, n, ends, len(rows)))


def parchment(key):
    """v1.92: plain sheets and scrolls on the drawn tables inside CFG "sheets" = (x0, y0, x1, y1, floor height); nothing written on them, no tools"""
    if not CFG.get("sheets"):
        return
    x0, y0, x1, y1, zf = CFG["sheets"]
    J = json.load(open(os.path.join(IFC_DIR, key + ".rooms.json"), encoding="utf-8"))
    T = [f for f in J["furniture"] if re.match("dining table", f["lib"], re.I) and x0 < f["at"][0] < x1 and y0 < f["at"][1] < y1 and abs(f["z"] - zf) < 0.3]
    rnd, flat, roll = random.Random(92), [], []
    for f in T:
        a, top = math.radians(f["turn"]), (f["z"] + f["size"][2]) * 100
        L, W = max(f["size"][:2]), min(f["size"][:2])
        if f["size"][1] > f["size"][0]:
            a += math.pi / 2
        yaw = -math.degrees(a)
        for u in (-0.27 * L, 0.06 * L, 0.33 * L):           # three places along the table; u along it, v across it, m from its middle
            u, v, t = u + rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05) * W, rnd.uniform(-7, 7)
            x, y = (f["at"][0] + u * math.cos(a) - v * math.sin(a)) * 100, -(f["at"][1] + u * math.sin(a) + v * math.cos(a)) * 100
            b, w = math.radians(yaw + t), rnd.uniform(0.26, 0.34)
            if rnd.random() < 0.72:                         # an open sheet, more than half of them with rolled ends
                n = rnd.uniform(0.34, 0.46)
                flat.append(unreal.Transform(unreal.Vector(x, y, top + 0.25), unreal.Rotator(roll=0, pitch=0, yaw=yaw + t), unreal.Vector(n, w, 0.002)))
                if rnd.random() < 0.6:
                    for e in (-1, 1):
                        roll.append(unreal.Transform(unreal.Vector(x + e * n * 50 * math.cos(b), y + e * n * 50 * math.sin(b), top + 1.7), unreal.Rotator(roll=90, pitch=0, yaw=yaw + t), unreal.Vector(0.032, 0.032, w)))
                continue
            for i in range(rnd.choice((2, 3))):             # closed scrolls side by side
                d = rnd.uniform(3.4, 5.0)
                roll.append(unreal.Transform(unreal.Vector(x + i * 6.0 * math.cos(b), y + i * 6.0 * math.sin(b), top + d / 2 + 0.1), unreal.Rotator(roll=90, pitch=0, yaw=yaw + t), unreal.Vector(d / 100, d / 100, w)))
    for x, y, z, turn, w in CFG.get("scrolls_at", ()):      # single scrolls, also in somebody's hands: x, y, z of the middle, direction of the axis (deg from east), length
        roll.append(unreal.Transform(unreal.Vector(x * 100, -y * 100, z * 100), unreal.Rotator(roll=90, pitch=0, yaw=90 - turn), unreal.Vector(0.045, 0.045, w)))
    for shape, xf in (("Cube", flat), ("Cylinder", roll)):
        if xf:
            scatter(EAL.load_asset("/Engine/BasicShapes/" + shape), xf, "BGA_parchment_" + shape).get_component_by_class(unreal.InstancedStaticMeshComponent).set_material(0, mat("parchment"))
    log(u"%sparchment %s: %d tables, %d open sheets, %d rolls (additions in Unreal, not in Archicad)" % ("" if T else "FLAG ", key, len(T), len(flat), len(roll)))


def reading_books(key, views):
    """v1.87: an open book or a small closed pile before seated readers, at the free places of <key>_books.json"""
    p = os.path.join(IFC_DIR, key + "_books.json")
    if not os.path.isfile(p):
        return
    D = json.load(open(p, encoding="utf-8"))
    if D["view"] not in list(views) + [CFG.get("people_of")]:
        return
    X, rnd, cube = {}, random.Random(87), EAL.load_asset("/Engine/BasicShapes/Cube")
    for q in D["books"]:
        a, yaw = math.radians(q["face"]), 90.0 - q["face"]      # local x = to the reader's right, local y (UE) = towards the reader

        def slab(side, z, w, d, h, roll, m):
            X.setdefault(m, []).append(unreal.Transform(unreal.Vector((q["x"] + side * math.sin(a)) * 100, -(q["y"] - side * math.cos(a)) * 100, (q["z"] + z) * 100),
                                                        unreal.Rotator(roll=0, pitch=roll, yaw=yaw), unreal.Vector(w, d, h)))
        cover = "book%d" % rnd.randrange(len(BOOKS))
        if q["kind"] == "open":
            slab(0.0, 0.003, 0.37, 0.25, 0.004, 0, cover)
            for e in (-1, 1):
                slab(e * 0.090, 0.0135, 0.178, 0.238, 0.011, -3.0 * e, "book_page")
        else:
            z = 0.002
            for i in range(q["n"]):
                h = rnd.uniform(0.018, 0.032)
                slab(0.0, z + h / 2, rnd.uniform(0.20, 0.23), rnd.uniform(0.145, 0.165), h, 0, "book%d" % rnd.randrange(len(BOOKS)))
                z += h
    for m, xf in X.items():
        scatter(cube, xf, "BGA_read_" + m).get_component_by_class(unreal.InstancedStaticMeshComponent).set_material(0, mat(m))
    log(u"books before readers %s: %d (additions)" % (key, len(D["books"])))


LOW_M = -25.0                                              # lower = the underside of a terrain body, not ground


class Ground:
    """v1.54: height (m) and surface name of the real ground at a place, from <key>_ground.json"""
    def __init__(self, key):
        d = json.load(open(os.path.join(IFC_DIR, SITE_OF.get(key, key) + "_ground.json"), encoding="utf-8"))
        self.x0, self.y0, self.c, self.n, self.names, self.z, self.k = (d[q] for q in ("x0", "y0", "cell", "n", "names", "z", "k"))

    def at(self, p):
        i, j = (max(0, min(self.n - 1, int((v - o) / self.c))) for v, o in ((p[0], self.x0), (p[1], self.y0)))
        if self.k[i][j] < 0 or self.z[i][j] <= LOW_M:
            return None, ""
        u, v = (p[0] - self.x0) / self.c - 0.5, (p[1] - self.y0) / self.c - 0.5      # v1.54: height between the four nearest cells (before: steps, grass stood in rows on slopes)
        a, b = int(math.floor(u)), int(math.floor(v))
        z = self.z[i][j]
        if 0 <= a < self.n - 1 and 0 <= b < self.n - 1:
            q = [self.z[a][b], self.z[a + 1][b], self.z[a][b + 1], self.z[a + 1][b + 1]]
            if min(q) > LOW_M and max(q) - min(q) < 0.6 * self.c * 2:
                u, v = u - a, v - b
                z = (q[0] * (1 - u) + q[1] * u) * (1 - v) + (q[2] * (1 - u) + q[3] * u) * v
        return z, self.names[self.k[i][j]].lower()

    def grass(self, p):
        return bool(re.search(GRASSY, self.at(p)[1]))


def import_building(key):
    src = os.path.join(IFC_DIR, key + ".glb")
    lv = GP + "/B_" + key
    if EAL.does_asset_exist(lv):
        LES.load_level(lv)
    else:
        LES.new_level(lv)
    mark = "src_%d_%d" % (os.path.getmtime(src), os.path.getsize(src))
    have = [a for a in actors("BGA_ds")]
    solid = [c for a in have for c in a.get_components_by_class(unreal.StaticMeshComponent)]
    whole = bool(solid) and all(c.get_editor_property("static_mesh") for c in solid)     # v1.48: meshes gone = import again
    if have and whole and mark in [str(t) for t in have[0].get_editor_property("tags")]:
        log(u"model %s: %d actors already imported, file unchanged" % (key, len(have)))
    else:
        t0 = time.time()
        for a in actors():
            if type(a).__name__ not in ("WorldSettings", "Brush"):
                EAS.destroy_actor(a)
        dest = "%s/Site_%s_%d" % (GP, key, int(time.time()))   # new folder per import: nothing stale is reused
        before = set(a.get_path_name() for a in actors())
        pa = unreal.ImportAssetParameters()
        sp(pa, is_automated=True)
        ok = unreal.InterchangeManager.get_interchange_manager_scripted().import_scene(
            dest, unreal.InterchangeManager.create_source_data(src), pa)
        if ok is False:
            raise RuntimeError(u"GLB import of %s failed" % src)
        have = [a for a in actors() if a.get_path_name() not in before]
        for a in have:
            a.set_editor_property("tags", [unreal.Name("BGA_ds"), unreal.Name(mark)])
        if not EAL.save_directory(dest, only_if_is_dirty=False, recursive=True):   # v1.48: without this the meshes die with the editor
            log(u"FLAG model %s: imported meshes not saved" % key)
        log(u"model %s: %d actors imported, %.0f s" % (key, len(have), time.time() - t0))
    n = was = 0
    miss, used = set(), {}
    for a in have:
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            sm = c.get_editor_property("static_mesh")
            if not sm:
                continue
            n += 1
            was += 1 if nanite_off(sm) else 0
            try:
                sm.get_editor_property("body_setup").set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
            except Exception as ex:
                log(u"FLAG collision %s: %s" % (sm.get_name(), str(ex)[:80]))
            c.set_collision_enabled(unreal.CollisionEnabled.QUERY_ONLY)
            lab = a.get_actor_label()
            cls, _, sf = lab.partition("__")
            sl = sf.lower().replace("_", " ")
            lib = cls[5:].replace("-", " ").lower() if cls.startswith("FURN") else ""
            if lib:                                          # v1.53: loose furniture: hidden where a stand-in takes its place
                cls = "OBJECT"
                hide = bool(CFG["standins"] and stand_in(lib))
                a.set_actor_hidden_in_game(hide)
                c.set_visibility(not hide)
                if hide:
                    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
            role = next((r for cp, spat, r in RULES if re.match(cp + "$", cls) and re.search(spat, sl)), None)
            if role is None:
                miss.add(lab)
                role = "plaster"
            c.set_material(0, mat(role, two=cls in ("OBJECT", "SITE")))
            used.setdefault(role, []).append(lab)
            if role.startswith("glass"):
                c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
                if not lib:                                  # v1.73: always drawn; inside pictures get the clear pane with a mirror share
                    clear = CFG.get("side") == "in" and not CFG["panes"] and not re.search(r"mavi|blue", sl)
                    if clear:
                        c.set_material(0, mat("pane"))
                    a.set_actor_hidden_in_game(False)
                    c.set_visibility(True)
                    log(u"  panes %s: drawn%s" % (lab, u", clear with a mirror share" if clear else u""))
    for r, v in sorted(used.items()):
        log(u"  %s <- %s" % (r, u", ".join(sorted(v))[:260]))
    if miss:
        log(u"FLAG surfaces without a rule, given plaster: %s" % u", ".join(sorted(miss)))
    if not (used.get("glass") or used.get("glass_wall")):
        log(u"FLAG %s: no glazing found in the model" % key)
    log(u"model %s: %d meshes, Nanite was on for %d, now off" % (key, n, was))
    return have


# ---- sky
def hdr_stats(path):
    """plain-Python read of a small equirect .hdr -> (illuminance on flat ground for intensity 1, azimuth (share of the
    width) and elevation deg of the brightest patch)"""
    b = open(path, "rb").read()
    i = b.index(b"\n\n") + 2
    j = b.index(b"\n", i)
    h, w = [int(x) for x in re.findall(rb"\d+", b[i:j])]
    p = j + 1
    E, best = 0.0, (0.0, 0, 0)
    for y in range(h):
        p += 4                                              # new-style run-length scan line: 2 2 hi lo
        ch = []
        for _ in range(4):
            row = bytearray()
            while len(row) < w:
                n = b[p]
                if n > 128:
                    row += bytes([b[p + 1]]) * (n - 128)
                    p += 2
                else:
                    row += b[p + 1:p + 1 + n]
                    p += n + 1
            ch.append(row)
        el = math.pi * (0.5 - (y + 0.5) / h)
        if el <= 0:
            continue
        dw = (2 * math.pi / w) * (math.pi / h) * math.cos(el)
        for x in range(w):
            e = ch[3][x]
            if not e:
                continue
            L = (0.2126 * ch[0][x] + 0.7152 * ch[1][x] + 0.0722 * ch[2][x]) * 2.0 ** (e - 136)
            E += L * math.sin(el) * dw
            if L > best[0]:
                best = (L, x, el)
    return E, best[1] / float(w), math.degrees(best[2]), best[0]


def sky_median(path):
    """median brightness of the sky between 5 and 70 degrees of a small run-length .hdr"""
    b = open(path, "rb").read()
    i = b.index(b"\n\n") + 2
    j = b.index(b"\n", i)
    h, w = [int(x) for x in re.findall(rb"\d+", b[i:j])]
    p, v = j + 1, []
    for y in range(h // 2):
        p += 4
        ch = []
        for _ in range(4):
            row = bytearray()
            while len(row) < w:
                n = b[p]
                if n > 128:
                    row += bytes([b[p + 1]]) * (n - 128)
                    p += 2
                else:
                    row += b[p + 1:p + 1 + n]
                    p += n + 1
            ch.append(row)
        if 5 < 90 - (y + 0.5) * 180.0 / h < 70 and y % 3 == 0:
            v += [(0.2126 * ch[0][x] + 0.7152 * ch[1][x] + 0.0722 * ch[2][x]) * 2.0 ** (ch[3][x] - 136) for x in range(0, w, 3)]
    return sorted(v)[len(v) // 2]


def pale_hdr(src, dst, share, sun=0.0, az=0.0, el=0.0):
    """v1.54: the small sky photo with paler, brighter sky (hue 3/4 to neutral, half as bright again), its sun unchanged: lights the scene and is mirrored in water
    and glass; sun > 0: a soft low sun (5 degrees wide, warm) at the photo's brightest place gives that share of the light; -> median brightness of the photo's sky"""
    b = open(src, "rb").read()
    i = b.index(b"\n\n") + 2
    j = b.index(b"\n", i)
    h, w = [int(x) for x in re.findall(rb"\d+", b[i:j])]
    p, rows = j + 1, []
    for y in range(h):
        p += 4
        ch = []
        for _ in range(4):
            row = bytearray()
            while len(row) < w:
                n = b[p]
                if n > 128:
                    row += bytes([b[p + 1]]) * (n - 128)
                    p += 2
                else:
                    row += b[p + 1:p + 1 + n]
                    p += n + 1
            ch.append(row)
        rows.append(ch)
    a_, b_ = math.radians(az * 360.0), math.radians(el)

    def in_sun(x, y):
        e_, d_ = math.pi * (0.5 - (y + 0.5) / h), 2 * math.pi * (x + 0.5) / w - a_
        return math.sin(e_) * math.sin(b_) + math.cos(e_) * math.cos(b_) * math.cos(d_) > math.cos(math.radians(2.5))
    lum = lambda c, x: (0.2126 * c[0][x] + 0.7152 * c[1][x] + 0.0722 * c[2][x]) * 2.0 ** (c[3][x] - 136)
    q = sorted(lum(c, x) for c in rows[:h // 2:3] for x in range(0, w, 3))
    mid = q[len(q) // 2]
    if os.path.isfile(dst):
        return mid
    calm = lambda y: mid * (y / mid) ** 0.45 if 0 < y <= 12 * mid else y      # v1.55: clouds far less dark and bright than in the photo (windows and water show this picture)
    peach = (1.22, 0.97, 0.71)                              # hue at the horizon, brightness 1
    E = sum(calm(lum(c, x)) * math.sin(math.pi * (0.5 - (y + 0.5) / h)) * math.cos(math.pi * (0.5 - (y + 0.5) / h)) for y, c in enumerate(rows[:h // 2]) for x in range(0, w, 2)) * 2 * (2 * math.pi / w) * (math.pi / h)
    disc = sun / max(1e-6, 1 - sun) * E * (1 + 0.5 * share) / (2 * math.pi * (1 - math.cos(math.radians(2.5))) * math.sin(max(b_, 0.05)))
    out = bytearray(b[:j + 1])
    for yy, c in enumerate(rows):
        new = [bytearray(w) for _ in range(4)]
        for x in range(w):
            y = lum(c, x)
            if sun and yy < h // 2 and in_sun(x, yy):
                m, e = math.frexp(disc * 1.18)
                for k, t in enumerate((1.18, 0.99, 0.74)):
                    new[k][x] = min(255, int(disc * t / 2.0 ** (e - 8)))
                new[3][x] = e + 128
                continue
            if y > 12 * mid or y <= 0:                       # the sun and its bright edge stay
                for k in range(4):
                    new[k][x] = c[k][x]
                continue
            f = 2.0 ** (c[3][x] - 136)
            g = calm(y) / y * (1 + 0.5 * share)
            lo = 0.6 * share * math.exp(-6.0 * abs(math.sin(math.pi * (0.5 - (yy + 0.5) / h))))
            v = [(c[k][x] * f * (1 - 0.75 * share) + y * 0.75 * share) * g * (1 - lo + lo * peach[k]) for k in range(3)]
            m, e = math.frexp(max(v))
            for k in range(3):
                new[k][x] = min(255, int(v[k] / 2.0 ** (e - 8)))
            new[3][x] = e + 128
        out += bytes([2, 2, w >> 8, w & 255])
        for k in range(4):
            for x in range(0, w, 128):
                a = new[k][x:x + 128]
                out += bytes([len(a)]) + a
    with open(dst, "wb") as f:
        f.write(out)
    return mid


def sky_master(cube):
    """what the camera sees behind everything: Is Sky + unlit, so the path tracer shows it but takes the light from the SkyLight"""
    m, fresh = new_mat("M_Sky18")
    if not fresh:
        return m
    sp(m, two_sided=True)
    ssp(m, shading_model=unreal.MaterialShadingModel.MSM_UNLIT, is_sky=True)
    E = lambda cls, x, y, **kw: sp(ML.create_material_expression(m, cls, x, y), **kw)
    cv = E(unreal.MaterialExpressionCameraVectorWS, -900, 0)
    an = E(unreal.MaterialExpressionScalarParameter, -900, 150, parameter_name="Angle", default_value=0.0)
    ga = E(unreal.MaterialExpressionScalarParameter, -900, 300, parameter_name="Gain", default_value=1.0)
    cu = E(unreal.MaterialExpressionCustom, -600, 0, output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3,
           code="float3 d = -V; float s, c; sincos(A, s, c); return float3(d.x * c - d.y * s, d.x * s + d.y * c, d.z);",
           inputs=[sp(unreal.CustomInput(), input_name=q) for q in ("V", "A")])
    tx = E(unreal.MaterialExpressionTextureSampleParameterCube, -300, 0, parameter_name="Cube", texture=cube)
    ssp(tx, sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    mu = E(unreal.MaterialExpressionMultiply, 0, 0)
    # Mix: share of the drawn dusk colours (deep blue above, thin warm band where the photo is warm); the photo keeps its light and clouds
    mx = E(unreal.MaterialExpressionScalarParameter, -900, 450, parameter_name="Mix", default_value=0.0)
    gr = E(unreal.MaterialExpressionCustom, -100, 200, output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3, code=_NOISE_SKY + """
float3 lw = float3(0.2126, 0.7152, 0.0722);
float z = saturate(-V.z);
float warm = saturate((C.r / max(C.b, 1e-6) - 0.85) / 0.5);
float3 low = lerp(float3(0.62, 0.74, 0.95), float3(1.0, 0.70, 0.45), warm);
float3 mid = float3(0.55, 0.72, 1.0);
float3 top = float3(0.24, 0.42, 0.90);
float3 g = z < 0.16 ? lerp(low, mid, smoothstep(0.02, 0.16, z)) : lerp(mid, top, smoothstep(0.16, 0.75, z));
float3 R = lerp(C, g * dot(C, lw) / dot(g, lw), K);
float r = dot(C, lw) / max(M, 1e-6);
float3 base = lerp(T.rgb, lerp(H.rgb, T.rgb, smoothstep(0.25, 0.8, z)), H.a);
float3 pale = lerp(base, float3(1.0, 0.985, 0.965), smoothstep(0.35, 1.7, r) * (1.0 - 0.9 * H.a)) * L * pow(clamp(r, 0.5, 6.0), lerp(0.35, 0.12, H.a)) * lerp(0.94, 1.14, exp(-z * 7.0));
float2 p = -V.xy / (z + 0.12);
float2 q = float2(dot(p, float2(0.574, 0.819)), dot(p, float2(-0.819, 0.574)));
float2 c1 = float2(q.x * 2.1, q.y * 3.4) + Q;
#define CL(u) ((ns.n(u) + 0.5 * ns.n((u) * 2.1 + 7.0) + 0.25 * ns.n((u) * 4.3 + 19.0) + 0.125 * ns.n((u) * 8.7 + 31.0)) / 1.875)
float f0 = CL(c1), f1 = CL(c1 + float2(0.22, 0.30));
float fe = f0 + 0.10 * (ns.n(c1 * 13.0 + 43.0) - 0.5) + 0.05 * (ns.n(c1 * 29.0 + 59.0) - 0.5);
float cloud = smoothstep(0.53, 0.67, fe) * smoothstep(B, B + 0.10, z);
float lit = lerp(1.2, 1.9, saturate(0.5 + (f0 - f1) * 4.0));
pale = lerp(pale, float3(1.0, 0.985, 0.965) * L * lit, 0.97 * H.a * cloud);
pale = lerp(pale, pale * W.rgb / max(dot(W.rgb, lw), 1e-3) * 1.02, W.a * exp(-z * 3.2));
if (S > 1.5) { float y = dot(C, lw); return C * T.rgb * L / max(M, 1e-6) / (1.0 + y / (M * 9.0)); }
return lerp(R, pale, S);""", inputs=[sp(unreal.CustomInput(), input_name=q) for q in ("C", "V", "K", "T", "L", "S", "M", "W", "H", "B", "Q")])
    sq = E(unreal.MaterialExpressionScalarParameter, -900, 1650, parameter_name="CloudShift", default_value=40.0)      # v1.63
    sb = E(unreal.MaterialExpressionScalarParameter, -900, 1500, parameter_name="CloudLow", default_value=0.02)      # v1.62: sine of the height angle where drawn clouds begin
    sm = E(unreal.MaterialExpressionScalarParameter, -900, 1050, parameter_name="SkyMid", default_value=1.0)
    sw = E(unreal.MaterialExpressionVectorParameter, -900, 1200, parameter_name="SkyLow", default_value=unreal.LinearColor(1, 1, 1, 0))      # hue at the horizon, alpha = strength
    sh = E(unreal.MaterialExpressionVectorParameter, -900, 1350, parameter_name="SkyHalf", default_value=unreal.LinearColor(1, 1, 1, 0))     # v1.55: middle of the sky, alpha = drawn streaks on
    st = E(unreal.MaterialExpressionVectorParameter, -900, 600, parameter_name="SkyTint", default_value=unreal.LinearColor(1, 1, 1, 1))
    sl = E(unreal.MaterialExpressionScalarParameter, -900, 750, parameter_name="SkyLevel", default_value=1.0)
    ss_ = E(unreal.MaterialExpressionScalarParameter, -900, 900, parameter_name="SkyShare", default_value=0.0)
    ok = [ML.connect_material_expressions(tx, "RGB", gr, "C"), ML.connect_material_expressions(cv, "", gr, "V"),
          ML.connect_material_expressions(mx, "", gr, "K"), ML.connect_material_expressions(st, "", gr, "T"), ML.connect_material_expressions(sl, "", gr, "L"), ML.connect_material_expressions(ss_, "", gr, "S"), ML.connect_material_expressions(sm, "", gr, "M"), ML.connect_material_expressions(sw, "RGBA", gr, "W"), ML.connect_material_expressions(sh, "RGBA", gr, "H"), ML.connect_material_expressions(sb, "", gr, "B"), ML.connect_material_expressions(sq, "", gr, "Q"), ML.connect_material_expressions(cv, "", cu, "V"), ML.connect_material_expressions(an, "", cu, "A"),
          ML.connect_material_expressions(cu, "", tx, ML.get_material_expression_input_names(tx)[0]),
          ML.connect_material_expressions(gr, "", mu, "A"),
          ML.connect_material_expressions(ga, "", mu, "B"), ML.connect_material_property(mu, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)]
    if not all(ok):
        log(u"FLAG sky material: connections %s" % ok)
    ML.recompile_material(m)
    EAL.save_loaded_asset(m)
    return m


def sky(look, gz):
    global DATE
    L = LOOKS[look]
    SK = L.get("sky_in") or PAL.get("sky_in", PAL["sky"]) if CFG.get("side") == "in" else PAL["sky"]      # what the camera sees; the light picture follows PAL["sky"]
    DATE = L["date"]
    for aid in (L["hdri"], L.get("hdri_else")):
        f1, f4 = (os.path.join(HDR_DIR, "%s_%s.hdr" % (aid, r)) for r in ("1k", "4k"))
        try:
            if not (os.path.isfile(f1) and os.path.isfile(f4)):
                fl = _get(PH_API + "/files/" + aid)["hdri"]
                for r, f in (("1k", f1), ("4k", f4)):
                    if not os.path.isfile(f):
                        _get(fl[r]["hdr"]["url"], f)
            break
        except Exception as ex:                             # v1.51: a sky that cannot be fetched -> the look's second sky
            if aid != L["hdri"] or not L.get("hdri_else"):
                raise
            log(u"FLAG sky %s: not fetched (%s): %s used instead" % (aid, str(ex)[:80], L["hdri_else"]))
    sj = f1 + ".json"
    if os.path.isfile(sj):
        E, az, el, pk = json.load(open(sj))
    else:
        E, az, el, pk = hdr_stats(f1)
        json.dump([E, az, el, pk], open(sj, "w"))
    p = GP + "/Sky/" + aid + "_4k"
    cube = EAL.load_asset(p) if EAL.does_asset_exist(p) else None
    if cube is None:
        t = unreal.AssetImportTask()
        sp(t, filename=f4, destination_path=GP + "/Sky", automated=True, save=True, replace_existing=True)
        AT.import_asset_tasks([t])
        for q in t.get_editor_property("imported_object_paths"):
            cube = EAL.load_asset(str(q))
        if not isinstance(cube, unreal.TextureCube):
            raise RuntimeError(u"sky %s came in as %s, not a cube map" % (aid, type(cube).__name__))
        EAL.save_loaded_asset(cube)
    hc = unreal.TextureCompressionSettings.TC_HDR_COMPRESSED
    if cube.get_editor_property("compression_settings") != hc or cube.get_editor_property("max_texture_size") != 2048:
        ssp(cube, max_texture_size=2048, compression_settings=hc)      # v1.54: BC6H, 256 -> 32 MB, made for sky photos
        EAL.save_loaded_asset(cube)
    E0, mid, light = E, 1.0, cube
    if PAL["sky"][1] > 0:                                    # v1.54: the paled photo lights the scene
        sun = L.get("sun_share", 0.0)
        n = "%s_calm%02d%s" % (aid.replace("-", "_"), int(round(PAL["sky"][1] * 10)), "_sun%02d" % int(round(sun * 100)) if sun else "")
        fp = os.path.join(HDR_DIR, n + ".hdr")
        mid = pale_hdr(f1, fp, PAL["sky"][1], sun, az, el)
        E = hdr_stats(fp)[0]
        light = EAL.load_asset(GP + "/Sky/" + n) if EAL.does_asset_exist(GP + "/Sky/" + n) else None
        if light is None:
            q = unreal.AssetImportTask()
            sp(q, filename=fp, destination_path=GP + "/Sky", automated=True, save=True, replace_existing=True)
            AT.import_asset_tasks([q])
            light = next((o for o in (EAL.load_asset(str(z)) for z in q.get_editor_property("imported_object_paths")) if isinstance(o, unreal.TextureCube)), None)
            if light is None:
                raise RuntimeError(u"paled sky %s did not come in as a cube map" % n)
            ssp(light, compression_settings=unreal.TextureCompressionSettings.TC_HDR)
            EAL.save_loaded_asset(light)
        log(u"sky made pale: light and mirror picture from %s, flat-ground illuminance %.2f (photo %.2f), median sky %.3f" % (n, E, E0, mid))
    t = 12.0
    while t < 24 and math.degrees(math.asin(sun_dir_enu(t)[2])) > L["elev"]:
        t += 1 / 60.0
    e, n, _ = sun_dir_enu(t)
    bk = BACK.get(look)
    if bk:                                                  # v1.79: what the camera sees: the photo itself
        b1, b4 = (os.path.join(HDR_DIR, "%s_%s.hdr" % (bk[0], q)) for q in ("1k", "4k"))
        if not (os.path.isfile(b1) and os.path.isfile(b4)):      # v1.94: fetched like the other skies; before, a PC without it stopped here
            fl = _get(PH_API + "/files/" + bk[0])["hdri"]
            for r, f in (("1k", b1), ("4k", b4)):
                if not os.path.isfile(f):
                    _get(fl[r]["hdr"]["url"], f)
        _e, baz, _el, _pk = hdr_stats(b1)
        res = "4k" if os.path.isfile(b4) else "1k"              # v1.81: the small photo where the large one is not on the PC (softer clouds)
        if res == "1k":
            b4 = b1
            log(u"FLAG sky photo %s: only the 1k version is on this PC" % bk[0])
        bmid, bp = sky_median(b1), GP + "/Sky/" + bk[0] + "_" + res
        cube = EAL.load_asset(bp) if EAL.does_asset_exist(bp) else None
        if cube is None:
            q = unreal.AssetImportTask()
            sp(q, filename=b4, destination_path=GP + "/Sky", automated=True, save=True, replace_existing=True)
            AT.import_asset_tasks([q])
            cube = next((o for o in (EAL.load_asset(str(z)) for z in q.get_editor_property("imported_object_paths")) if isinstance(o, unreal.TextureCube)), None)
            if cube is None:
                raise RuntimeError(u"sky photo %s did not come in as a cube map" % bk[0])
        if cube.get_editor_property("compression_settings") != hc or cube.get_editor_property("max_texture_size") != 2048:
            ssp(cube, max_texture_size=2048, compression_settings=hc)
            EAL.save_loaded_asset(cube)
    th = math.radians(ROT.get(CFG.get("key"), 0.0))          # v1.54: survey -> the building's own x, y (before, own y counted as north)
    e, n = e * math.cos(th) + n * math.sin(th), -e * math.sin(th) + n * math.cos(th)
    SUN["az"] = math.atan2(e, n)
    want = math.degrees(math.atan2(-n, e))                  # UE yaw of the evening sun (x east, y south)
    have = az * 360.0 + SKY_YAW0                            # UE yaw of the picture's brightest side at angle 0
    ang = (have - want) % 360.0                             # Unreal turns the look-up direction, so the picture turns the other way
    sk = spawn(unreal.SkyLight, (0, 0, gz + 3000))
    sc = sk.get_component_by_class(unreal.SkyLightComponent)
    sc.set_mobility(unreal.ComponentMobility.MOVABLE)
    ssp(sc, source_type=unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP, cubemap=light, cubemap_resolution=512 if light is not cube else 2048,      # v1.54: the light picture is 1024 px round = 256 px a side; 2048 held 1.1 GB for nothing
       
        source_cubemap_angle=ang, intensity=L["fill"] * L["lux"] / max(E, 1e-9), lower_hemisphere_is_black=False, light_color=unreal.Color(r=L["sky_light"][0], g=L["sky_light"][1], b=L["sky_light"][2], a=255))
    try:
        sc.recapture_sky()
    except Exception:
        pass
    dome = EAS.spawn_actor_from_object(EAL.load_asset("/Engine/BasicShapes/Sphere"), unreal.Vector(0, 0, gz))
    dome.set_actor_scale3d(unreal.Vector(8000, 8000, 8000))
    dome.set_editor_property("tags", [unreal.Name("BGA_rig")])
    dc = dome.get_component_by_class(unreal.StaticMeshComponent)
    nanite_off(dc.get_editor_property("static_mesh"))
    dc.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    ssp(dc, cast_shadow=False)
    mi = AT.create_asset("MI_Sky_%s_%d" % (look, int(time.time())), GP + "/Sky", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    ML.set_material_instance_parent(mi, sky_master(light))      # default = the small light picture: same type as the sky photo (linear, HDR), little memory
    ML.set_material_instance_texture_parameter_value(mi, "Cube", cube)
    ML.set_material_instance_scalar_parameter_value(mi, "Angle", math.radians(ang))
    ML.set_material_instance_scalar_parameter_value(mi, "Gain", L["lux"] / max(E, 1e-9))
    ML.set_material_instance_scalar_parameter_value(mi, "Mix", L["sky_mix"])
    ML.set_material_instance_vector_parameter_value(mi, "SkyTint", lin(SK[0]))
    ML.set_material_instance_scalar_parameter_value(mi, "SkyLevel", SK[2] * E / math.pi)      # E / pi = mean brightness of the sky photo with its sun
    ML.set_material_instance_scalar_parameter_value(mi, "SkyMid", mid)
    if len(SK) > 3:
        w = lin(SK[3])
        ML.set_material_instance_vector_parameter_value(mi, "SkyLow", unreal.LinearColor(w.r, w.g, w.b, SK[5] if len(SK) > 5 else 1.0))      # v1.58: strength of the horizon hue
    if len(SK) > 4:
        w = lin(SK[4])
        ML.set_material_instance_vector_parameter_value(mi, "SkyHalf", unreal.LinearColor(w.r, w.g, w.b, 1.0))
    ML.set_material_instance_scalar_parameter_value(mi, "SkyShare", SK[1])
    ML.set_material_instance_scalar_parameter_value(mi, "CloudShift", CLOUD_SHIFT["in" if CFG.get("side") == "in" else "out"])
    ML.set_material_instance_scalar_parameter_value(mi, "CloudLow", CLOUD_LOW["in" if CFG.get("side") == "in" else "out"])
    ML.update_material_instance(mi)
    if bk:
        w = lin(SK[0])
        side = want
        g_ = next((c for c in (CAMS.get(CFG.get("key"), {}).get(v) for v in CFG["views"]) if c and "glow" in c), None)
        if g_:                                              # v1.82: bright side of the seen sky, deg to the right of the view (drawing choice; the light on the scene stays)
            side = math.degrees(math.atan2(-(g_["to"][1] - g_["pos"][1]), g_["to"][0] - g_["pos"][0])) + g_["glow"]
        ML.set_material_instance_scalar_parameter_value(mi, "Angle", math.radians((baz * 360.0 + SKY_YAW0 - side) % 360.0))
        ML.set_material_instance_scalar_parameter_value(mi, "SkyShare", 2.0)
        ML.set_material_instance_scalar_parameter_value(mi, "SkyMid", bmid)
        ML.set_material_instance_vector_parameter_value(mi, "SkyTint", unreal.LinearColor(*(bk[1] + (1.0,))))
        ML.set_material_instance_scalar_parameter_value(mi, "SkyLevel", bk[2] * (0.2126 * w.r + 0.7152 * w.g + 0.0722 * w.b) * SK[2] * E / math.pi)
        ML.update_material_instance(mi)
        log(u"sky seen by the camera: photo %s (Poly Haven, CC0), its bright side turned to %s, median %.3f; no drawn clouds" % (bk[0], u"%.0f deg right of the view" % g_["glow"] if g_ else u"the sun of the picture", bmid))
    dc.set_material(0, mi)
    log(u"sky %s: %s, flat-ground illuminance %.3g at intensity 1 -> x %.4g = %.0f lux in the picture, light on the scene x %.1f (fill, drawing choice); brightest side at %.0f deg "
        u"elevation, turned to the real sun (%s %02d:%02d, azimuth %.0f deg from the building's own y axis, elevation %.0f)" % (
            look, aid, E, L["lux"] / E, L["lux"], L["fill"], el, "%d-%02d-%02d" % DATE, int(t), int(t % 1 * 60),
            math.degrees(math.atan2(e, n)) % 360, L["elev"]))


SKY_YAW0 = 90.0                                            # UE yaw of the left edge of the sky picture (measured in a render of v1.46)


def post(gz):
    hz = LOOKS[CFG["look"]]["haze"] if CFG.get("side") != "in" else 0.0      # v1.56: haze washed the low sky in the windows to a flat grey
    if hz:
        f = spawn(unreal.ExponentialHeightFog, (0, 0, gz))
        fc = f.get_component_by_class(unreal.ExponentialHeightFogComponent)
        ssp(fc, fog_density=hz, fog_height_falloff=0.08, enable_volumetric_fog=True, volumetric_fog_scattering_distribution=0.6,
            volumetric_fog_distance=30000.0)
    pp = spawn(unreal.PostProcessVolume)
    sp(pp, unbound=True)
    s = pp.get_editor_property("settings")
    for k, v in (("white_temp", LOOKS[CFG["look"]]["wb"]), ("path_tracing_enable_denoiser", CFG.get("denoise", True)), ("path_tracing_max_bounces", 24),
                 ("path_tracing_samples_per_pixel", CFG["spp"]), ("bloom_intensity", 0.25), ("bloom_threshold", 2.0),
                 ("vignette_intensity", 0.25), ("lens_flare_intensity", 0.0), ("film_grain_intensity", 0.0)):
        try:
            s.set_editor_property("override_" + k, True)
            s.set_editor_property(k, v)
        except Exception as ex:
            log(u"FLAG post %s: %s" % (k, str(ex)[:80]))
    sp(pp, settings=s)


# ---- polygons (metres, building frame)
def inside(p, r):
    c, j = False, len(r) - 1
    for i in range(len(r)):
        if (r[i][1] > p[1]) != (r[j][1] > p[1]) and p[0] < (r[j][0] - r[i][0]) * (p[1] - r[i][1]) / (r[j][1] - r[i][1]) + r[i][0]:
            c = not c
        j = i
    return c


def edge(p, r):
    best = 1e9
    for a, b in zip(r, r[1:] + r[:1]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy or 1e-9)))
        best = min(best, math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy))
    return best


def room_lights(J, look, more=1.0):
    """light on a grid inside every zone; lumens = lux x area share / 0.55 (light that reaches the floor: a planning factor, drawing choice).
    v1.55: point lights without size (nothing to see, nothing to mirror) below the ceiling; CFG "strips": the glowing ceiling strips of v1.46 - v1.54"""
    n, lost = 0, []
    strips, out = CFG.get("strips"), CFG.get("side") == "out"
    kelvin = LOOKS[look].get("room_k_out", LOOKS[look]["room_k"]) if out else LOOKS[look]["room_k"]
    share = 1.0 if strips else LOOKS[look].get("fill_share", FILL_SHARE)
    lux = share * LOOKS[look].get("room_lux_out", LOOKS[look]["room_lux"]) if out else share * LOOKS[look]["room_lux"]   # v1.53
    lux *= more                                             # v1.71
    for r in J["rooms"]:
        x0, x1 = min(p[0] for p in r["poly"]), max(p[0] for p in r["poly"])
        y0, y1 = min(p[1] for p in r["poly"]), max(p[1] for p in r["poly"])
        low = not strips and not out and r["z1"] - r["z0"] < 4.0    # v1.72
        grid = 2.4 if low else 3.6
        nx, ny = max(1, int(round((x1 - x0) / grid))), max(1, int(round((y1 - y0) / grid)))
        P = [(x0 + (i + .5) * (x1 - x0) / nx, y0 + (j + .5) * (y1 - y0) / ny) for i in range(nx) for j in range(ny)]
        P = [p for p in P if inside(p, r["poly"]) and edge(p, r["poly"]) > 0.35]
        if not P:
            lost.append(r["name"])
            continue
        for p in P:
            x, y, z = p[0] * 100, -p[1] * 100, r["z0"] * 100 + 150
            h, hx, hy = (trace((x + i, y + j, z), (x + i, y + j, z + 1200)) for i, j in ((0, 0), (25, 0), (0, 25)))
            top = h.z if h else r["z1"] * 100
            if not strips:
                c = spawn(unreal.PointLight, (x, y, min(top - 40, r["z0"] * 100 + (195 if low and top - r["z0"] * 100 < 400 else 220 if more == 1.0 else max(220, 0.55 * (top - r["z0"] * 100))))), None, "BGA_room").get_component_by_class(unreal.PointLightComponent)
                c.set_mobility(unreal.ComponentMobility.MOVABLE)
                ssp(c, intensity_units=unreal.LightUnits.LUMENS, intensity=lux * r["area"] / len(P) / 0.55, use_temperature=True, temperature=kelvin,
                    source_radius=0.0, soft_source_radius=0.0, source_length=0.0, attenuation_radius=2500.0 if out else 500.0 if more == 1.0 else 900.0, cast_shadows=out)      # inside no shadows: a grid of points would throw a grid of them
                n += 1
                continue
            sx, sy = ((q.z - h.z) / 25.0 if h and q and abs(q.z - h.z) < 25 else 0.0 for q in (hx, hy))   # slope of the ceiling
            dn = unreal.Vector(sx, sy, -1.0)
            a = spawn(unreal.RectLight, (x + 3 * sx, y + 3 * sy, top - 3), unreal.MathLibrary.make_rot_from_x(dn), "BGA_room")
            c = a.get_component_by_class(unreal.RectLightComponent)
            c.set_mobility(unreal.ComponentMobility.MOVABLE)
            ssp(c, intensity_units=unreal.LightUnits.LUMENS, intensity=lux * r["area"] / len(P) / 0.55,
                use_temperature=True, temperature=kelvin, source_width=8.0, source_height=120.0, attenuation_radius=2500.0,
                barn_door_angle=55.0, barn_door_length=25.0)
            n += 1
    log(u"room lights: %d %s in %d zones, %.0f K, aimed at %.0f lux%s" % (
        n, "ceiling strips" if strips else "points of soft fill without a visible source (ceiling strips off)", len(J["rooms"]) - len(lost), kelvin, lux, (u"; too small: %d" % len(lost)) if lost else u""))


# ---- plants
def leaf_master():
    m, fresh = new_mat("M_Leaf6")
    if not fresh:
        return m
    sp(m, blend_mode=unreal.BlendMode.BLEND_MASKED, two_sided=True)
    ssp(m, shading_model=unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE, opacity_mask_clip_value=0.3)
    bad = []

    def E(cls, x, y, **kw):
        return sp(ML.create_material_expression(m, cls, x, y), **kw)

    def C(a, o, b, i):
        if not ML.connect_material_expressions(a, o, b, i):
            bad.append("%s->%s" % (o, i))
    white = EAL.load_asset("/Engine/EngineResources/WhiteSquareTexture")
    col = E(unreal.MaterialExpressionTextureSampleParameter2D, -900, 0, parameter_name="Col", texture=white)
    alp = E(unreal.MaterialExpressionTextureSampleParameter2D, -900, 300, parameter_name="Alpha", texture=white)
    for q in (col, alp):                                    # full size only: the black round the leaves darkens every smaller copy
        ssp(q, mip_value_mode=unreal.TextureMipValueMode.TMVM_MIP_LEVEL, const_mip_value=0)
    mode = E(unreal.MaterialExpressionVectorParameter, -900, 600, parameter_name="Mask", default_value=unreal.LinearColor(0, 0, 0, 1))
    cu = E(unreal.MaterialExpressionCustom, -500, 400, code="return M.r * AR + M.g * AA + M.b * CA + M.a;",
           output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT1,
           inputs=[sp(unreal.CustomInput(), input_name=q) for q in ("M", "AR", "AA", "CA")])
    C(mode, "RGBA", cu, "M"); C(alp, "R", cu, "AR"); C(alp, "A", cu, "AA"); C(col, "A", cu, "CA")
    tn = E(unreal.MaterialExpressionVectorParameter, -900, -300, parameter_name="Tint", default_value=unreal.LinearColor(1, 1, 1, 1))
    mu = E(unreal.MaterialExpressionMultiply, -500, -100)
    wp = E(unreal.MaterialExpressionWorldPosition, -1200, -100)   # v1.53: patches over the lawn, one tone per place
    pa = E(unreal.MaterialExpressionScalarParameter, -1200, 0, parameter_name="Patch", default_value=0.0)
    pc = E(unreal.MaterialExpressionCustom, -700, -200, code=_NOISE + "return T.rgb * ns.patch(P.xy, K);", output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3,
           inputs=[sp(unreal.CustomInput(), input_name=q) for q in ("T", "P", "K")])
    C(tn, "", pc, "T"); C(wp, "", pc, "P"); C(pa, "", pc, "K")
    bk = E(unreal.MaterialExpressionScalarParameter, -1200, 150, parameter_name="Bark", default_value=0.0)      # v1.54: trunks brown-grey, mossy green taken out
    br = E(unreal.MaterialExpressionCustom, -600, -300, code="float y = dot(C, float3(0.3, 0.59, 0.11)); return lerp(lerp(C, y * float3(0.97, 1.03, 0.90), G), lerp(C, y * float3(1.22, 0.98, 0.78), 0.85), B);",
           output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3, inputs=[sp(unreal.CustomInput(), input_name=q) for q in ("C", "B", "G")])
    gy = E(unreal.MaterialExpressionScalarParameter, -1200, 0, parameter_name="Grey", default_value=0.0)      # leaves drawn to one soft grey-green
    C(gy, "", br, "G")
    C(col, "RGB", br, "C"); C(bk, "", br, "B")
    C(br, "", mu, "A"); C(pc, "", mu, "B")
    thin = E(unreal.MaterialExpressionScalarParameter, -900, -450, parameter_name="Through", default_value=0.6)
    su = E(unreal.MaterialExpressionMultiply, -300, 100)
    C(mu, "", su, "A"); C(thin, "", su, "B")
    ro = E(unreal.MaterialExpressionScalarParameter, -300, 250, parameter_name="Rough", default_value=0.65)
    for e, prop in ((mu, unreal.MaterialProperty.MP_BASE_COLOR), (su, unreal.MaterialProperty.MP_SUBSURFACE_COLOR),
                    (cu, unreal.MaterialProperty.MP_OPACITY_MASK), (ro, unreal.MaterialProperty.MP_ROUGHNESS)):
        if not ML.connect_material_property(e, "", prop):
            bad.append("-> %s" % prop)
    ML.recompile_material(m)
    EAL.save_loaded_asset(m)
    log((u"FLAG leaf material: %s" % bad) if bad else u"leaf material made: light passes through leaves")
    return m


_VEG = {}


def veg(aid, tint):
    """plant meshes of one cached Poly Haven model, each slot with its own colour + alpha map"""
    if aid in _VEG:
        return _VEG[aid]
    src = "/Game/Bergama/Veg/" + aid
    ms = [EAL.load_asset(p) for p in EAL.list_assets(src, recursive=True)] if EAL.does_directory_exist(src) else []
    ms = [m for m in ms if isinstance(m, unreal.StaticMesh)]
    if not ms:
        fb = glob.glob(os.path.join(VEG_DIR, aid, "*.fbx"))
        if not fb:
            log(u"FLAG plant %s: not in the cache: left out" % aid)
            return []
        t = unreal.AssetImportTask()
        sp(t, filename=fb[0], destination_path=src, automated=True, save=True, replace_existing=True)
        AT.import_asset_tasks([t])
        ms = [m for m in (EAL.load_asset(str(p)) for p in t.get_editor_property("imported_object_paths")) if isinstance(m, unreal.StaticMesh)]
    grp = {}
    for fp in glob.glob(os.path.join(VEG_DIR, aid, "**", "*.*"), recursive=True):
        st, ex = os.path.splitext(os.path.basename(fp).lower())
        if ex not in (".jpg", ".png"):
            continue
        mt = re.search(r"_(alpha|opacity|mask|diff|diffuse|albedo|col)(_|$)", st)
        if mt:
            grp.setdefault(st[:mt.start()], {})["alpha" if mt[1] in ("alpha", "opacity", "mask") else "col"] = fp
    grp = {k: v for k, v in grp.items() if v.get("col")}
    made, out = {}, []
    for m in ms:
        if "LOD" in m.get_name() and "LOD0" not in m.get_name():
            continue                                       # the small stand-in versions of the same plant
        nanite_off(m)
        for i, s in enumerate(m.get_editor_property("static_materials")):
            nm = str(s.get_editor_property("material_slot_name")).lower()
            tk = _toks(nm)
            g = nm if nm in grp else max(grp, key=lambda q: (len(tk & _toks(q)), -len(_toks(q) - tk)))
            if g not in made:
                f, an = grp[g], "MI_%s_%s" % (aid, re.sub(r"\W", "_", g))
                p = GP + "/Veg/" + an
                mi = EAL.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(
                    an, GP + "/Veg", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
                ML.set_material_instance_parent(mi, leaf_master())
                ML.set_material_instance_texture_parameter_value(mi, "Col", veg_tex(aid, f["col"], "col"))
                mask, how = (0, 0, 0, 1), u"opaque"
                if f.get("alpha"):
                    ML.set_material_instance_texture_parameter_value(mi, "Alpha", veg_tex(aid, f["alpha"], "alpha"))
                    ps = png_cached(f["alpha"])
                    use_a = bool(ps and ps.get("A") and ps["A"][1] > ps["R"][1])
                    mask, how = ((0, 1, 0, 0), u"alpha map A") if use_a else ((1, 0, 0, 0), u"alpha map R")
                elif f["col"].endswith(".png") and not any(w in g for w in ("trunk", "bark")):
                    ps = png_cached(f["col"])
                    if ps and ps.get("A") and ps["A"][1] > 0.05:
                        mask, how = (0, 0, 1, 0), u"colour map A"
                wood = any(w in g for w in ("trunk", "bark", "branch")) or (g == aid and aid + "_leaves" in grp)      # v1.54: the trunk of two tree models carries only the model name
                q = (BARK_GAIN,) * 3 if wood else tint
                ML.set_material_instance_vector_parameter_value(mi, "Mask", unreal.LinearColor(*mask))
                ML.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(q[0], q[1], q[2], 1))
                ML.set_material_instance_scalar_parameter_value(mi, "Through", 0.0 if wood else PAL["through"])
                ML.set_material_instance_scalar_parameter_value(mi, "Bark", 1.0 if wood else 0.0)
                ML.set_material_instance_scalar_parameter_value(mi, "Grey", PAL.get("grey", 0.0))
                ML.set_material_instance_scalar_parameter_value(mi, "Rough", 0.95 if wood else 0.65)
                ML.set_material_instance_scalar_parameter_value(mi, "Patch", 1.0 if aid in GRASS else 0.0)
                ML.update_material_instance(mi)
                EAL.save_loaded_asset(mi)
                made[g] = mi
                log(u"plant %s / %s: %s" % (aid, g, how))
            m.set_material(i, made[g])
        EAL.save_loaded_asset(m)
        out.append(m)
    _VEG[aid] = out
    log(u"plant %s: %d meshes" % (aid, len(out)))
    return out


def veg_tex(aid, path, kind):
    n = os.path.splitext(os.path.basename(path))[0].replace(".", "_")
    p = "%s/Veg/Tex/%s" % (GP, n)
    x = EAL.load_asset(p) if EAL.does_asset_exist(p) else import_tex(path, GP + "/Veg/Tex", "col" if kind == "col" else "alpha")
    if x and not x.get_editor_property("never_stream"):
        ssp(x, never_stream=True)                           # the path tracer must find the full size in memory
        EAL.save_loaded_asset(x)
    return x


def stand_in(lib):
    return next((aid for pat, aid in STAND_INS if re.search(pat, lib.lower())), None)


_FUR = {}


def fur(aid):
    """v1.53: meshes of one free Poly Haven furniture model (glTF, 2k), with their common bounding box in cm"""
    if aid in _FUR:
        return _FUR[aid]
    dst = "%s/Furn/%s" % (GP, aid)
    get = lambda: [m for m in (EAL.load_asset(p) for p in (EAL.list_assets(dst, recursive=True) if EAL.does_directory_exist(dst) else [])) if isinstance(m, unreal.StaticMesh)]
    ms = get()
    if not ms:
        src = os.path.join(FUR_DIR, aid, aid + ".gltf")
        if not os.path.isfile(src):
            q = _get(PH_API + "/files/" + aid)["gltf"]["2k"]["gltf"]
            for k, x in q["include"].items():
                _get(x["url"], os.path.join(FUR_DIR, aid, *k.split("/")))
            _get(q["url"], src)
        pa = unreal.ImportAssetParameters()
        sp(pa, is_automated=True)
        unreal.InterchangeManager.get_interchange_manager_scripted().import_asset(dst, unreal.InterchangeManager.create_source_data(src), pa)
        ms = get()
        for m in ms:
            nanite_off(m)
        EAL.save_directory(dst, only_if_is_dirty=False, recursive=True)
    if not ms:
        log(u"FLAG stand-in %s: no mesh after the import" % aid)
        return None
    B = [m.get_bounding_box() for m in ms]
    lo = [min(getattr(b.min, k) for b in B) for k in "xyz"]
    hi = [max(getattr(b.max, k) for b in B) for k in "xyz"]
    _FUR[aid] = (ms, lo, hi)
    log(u"stand-in model %s: %d mesh(es), %.2f x %.2f x %.2f m" % (aid, len(ms), (hi[0] - lo[0]) / 100, (hi[1] - lo[1]) / 100, (hi[2] - lo[2]) / 100))
    return _FUR[aid]


def furniture(J):
    """v1.53: stand-ins at the places, sizes and directions of the Archicad pieces (<key>.rooms.json "furniture")"""
    X, n = {}, {}
    for f in J.get("furniture", []):
        aid = stand_in(f["lib"])
        g = fur(aid) if aid else None
        if not g:
            continue
        ms, lo, hi = g
        w, d, h = f["size"]
        if f["lib"].lower().startswith(("houseplant", "saks")):   # plants: natural shape, height as in the model
            w = d = 0
        bx, by = f["back"]
        lx, ly, lz = (hi[i] - lo[i] for i in range(3))
        if max(abs(bx), abs(by)) > 0.2:                      # a backrest: the models have theirs on the -y side of Unreal (north)
            t = f["turn"] + math.degrees(math.atan2(by, bx)) - 90.0
            if abs(bx) > abs(by):
                w, d = d, w
        else:
            t = f["turn"]
            if (w > d * 1.1 and ly > lx * 1.1) or (d > w * 1.1 and lx > ly * 1.1):
                w, d, t = d, w, t + 90.0
        clip = lambda v, a, b: max(a, min(b, v))
        sz = clip(h * 100 / lz, 0.6, 1.3)
        sx, sy = (clip(w * 100 / lx, 0.7, 1.6), clip(d * 100 / ly, 0.7, 1.6)) if w else (sz, sz)
        if max(abs(bx), abs(by)) > 0.2:                      # seats keep their proportions
            sx = sy = clip((sx + sy) / 2, 0.8, 1.1)
            sz = clip(sz, 0.85, 1.1)
        yaw = math.radians(-t)
        cx, cy = sx * (lo[0] + hi[0]) / 2, sy * (lo[1] + hi[1]) / 2
        loc = unreal.Vector(f["at"][0] * 100 - (cx * math.cos(yaw) - cy * math.sin(yaw)), -f["at"][1] * 100 - (cx * math.sin(yaw) + cy * math.cos(yaw)), f["z"] * 100 - sz * lo[2] + 0.3)
        for m in ms:
            X.setdefault(m, []).append(unreal.Transform(loc, unreal.Rotator(roll=0, pitch=0, yaw=math.degrees(yaw)), unreal.Vector(sx, sy, sz)))
        n.setdefault((aid, f["lib"]), []).append(1)
    for m, xf in X.items():
        scatter(m, xf, "BGA_furn_" + m.get_name())
    log(u"stand-in furniture (not in Archicad, Poly Haven CC0): %s" % (u", ".join(u"%d x %s for %s" % (len(v), k[0], k[1]) for k, v in sorted(n.items())) or u"none"))


# ---- life in the rooms and courts (v1.54, Aras 23 Dec: "too empty they feel dead ... adding more assets is the solution")
# free Poly Haven models (CC0), true size, none of them in Archicad; metres in the file frame; z None = on the ground / floor; yaw 0 = front to the south
# (model, part of it by name or "", x, y, z, yaw, scale)
LIFE = {
    "begum": {
        # v1.55 rule: every thing has a use and stands against a wall or on / beside drawn furniture; nothing in a walking route or alone mid-space; seats only from the file
        "out": [("planter_box_02", "", 41.1, 21.4, None, 0, 1.0), ("planter_box_02", "", 42.5, 21.4, None, 0, 1.0),      # along the closed wall x 40.3 - 43.0
                ("fern_02", "_b$", 40.8, 21.4, ("+", 0.36), 10, 0.75), ("fern_02", "_c$", 41.4, 21.4, ("+", 0.36), 80, 0.75), ("fern_02", "_b$", 42.2, 21.4, ("+", 0.36), 200, 0.75), ("fern_02", "_c$", 42.8, 21.4, ("+", 0.36), 300, 0.75),
                ("potted_plant_01", "", 36.3, 20.5, None, 0, 1.15)],      # between his two benches; v1.82: nothing on the empty picnic table
        "planters": [(43.78, 15.55, 1.80, 0.72, 0.99)],      # his planters: middle, size, top: filled with soil and plants
        # hall = dining (zone G07): sideboard, shelf and pictures on the closed wall x 9.9 - 16.2, plants at wall and window piers
        "in": [("modern_wooden_cabinet", "", 11.5, 14.33, 0.0, 0, 1.0), ("wooden_display_shelves_01", "", 14.9, 14.40, 0.0, 90, 1.0),
               ("ceramic_vase_02", "", 10.6, 14.35, 0.68, 0, 1.0), ("ceramic_vase_01", "", 10.95, 14.4, 0.68, 0, 1.0), ("wicker_basket_01", "", 11.7, 14.33, 0.68, 0, 0.9), ("wooden_lantern_01", "", 12.4, 14.35, 0.68, 20, 0.9),
               ("ceramic_vase_04", "", 14.6, 14.40, 1.56, 0, 0.8), ("wicker_basket_02", "", 15.1, 14.40, 1.56, 0, 0.9), ("potted_plant_04", "", 15.3, 14.38, 0.56, 0, 1.0), ("ceramic_vase_02", "", 14.9, 14.40, 0.56, 0, 0.8),
               ("wooden_bowl_01", "", 14.55, 14.40, 0.56, 0, 0.8), ("ceramic_vase_04", "", 15.25, 14.40, 1.06, 0, 0.8), ("wicker_basket_01", "", 14.9, 14.40, 1.06, 90, 0.7),
               ("hanging_picture_frame_01", "", 10.6, 14.62, 1.25, 0, 1.0), ("hanging_picture_frame_01", "", 11.5, 14.62, 1.25, 0, 1.0), ("hanging_picture_frame_01", "", 12.4, 14.62, 1.25, 0, 1.0),
               ("potted_plant_01", "", 13.5, 14.2, 0.0, 0, 1.15), ("potted_plant_02", "", 14.8, 6.95, 0.0, 0, 1.1), ("potted_plant_02", "", 22.8, 7.05, 0.0, 0, 1.0)],
        "lamps": [(x, y, 2.15) for x in (10.9, 13.0, 16.6, 18.7, 21.3) for y in (8.2, 10.8)],      # over his tables; none at x 8.3, right before the camera
    },
}
LIFE["begum_slim"] = LIFE["begum_paved"] = LIFE["begum"]
_LX, _LN, _LANT = {}, {}, []                              # meshes to place, counts, lanterns to light


def thing(aid, part, x, y, z, yaw, k):
    """one added model: the chosen parts together, middle at x, y, underside at z (m)"""
    g = fur(aid)
    if not g:
        return
    ms = [m for m in g[0] if not part or re.search(part, m.get_name().split(".")[0], re.I)]
    if not ms:
        if (aid, part) not in _LX:
            log(u"FLAG added model %s: no part like %s in %s" % (aid, part, [m.get_name() for m in g[0]]))
        _LX[(aid, part)] = []
        return
    B = [m.get_bounding_box() for m in ms]
    cx, cy = ((min(getattr(b.min, a) for b in B) + max(getattr(b.max, a) for b in B)) / 2 * k for a in "xy")
    lo, a = min(b.min.z for b in B) * k, math.radians(yaw)
    loc = unreal.Vector(x * 100 - (cx * math.cos(a) - cy * math.sin(a)), -y * 100 - (cx * math.sin(a) + cy * math.cos(a)), z * 100 - lo + 0.2)
    for m in ms:
        _LX.setdefault(m, []).append(unreal.Transform(loc, unreal.Rotator(roll=0, pitch=0, yaw=yaw), unreal.Vector(k, k, k)))
    _LN[aid] = _LN.get(aid, 0) + 1
    if aid == "wooden_lantern_01":
        _LANT.append((x, y, z + 0.14 * k, k))


def glow(level):
    """v1.55: glowing surface of a lamp, level in cd/m2"""
    m, fresh = new_mat("M_Glow2")
    if fresh:
        sp(m, two_sided=True)
        c = sp(ML.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -400, 0), parameter_name="Glow")
        k = sp(ML.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -400, 200), parameter_name="Level", default_value=1.0)
        u = ML.create_material_expression(m, unreal.MaterialExpressionMultiply, -200, 0)
        b = sp(ML.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 400), r=0.15)
        if not all([ML.connect_material_expressions(c, "", u, "A"), ML.connect_material_expressions(k, "", u, "B"), ML.connect_material_property(u, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR),
                    ML.connect_material_property(b, "", unreal.MaterialProperty.MP_BASE_COLOR), ML.connect_material_property(b, "", unreal.MaterialProperty.MP_ROUGHNESS)]):
            log(u"FLAG lamp glow: material not connected")
        ML.recompile_material(m)
        EAL.save_loaded_asset(m)
    n = "MI_glow_%d" % level
    p = GP + "/MI/" + n
    mi = EAL.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(n, GP + "/MI", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    ML.set_material_instance_parent(mi, m)
    y = 0.2126 * GLOW[0] + 0.7152 * GLOW[1] + 0.0722 * GLOW[2]
    ML.set_material_instance_vector_parameter_value(mi, "Glow", unreal.LinearColor(GLOW[0] / y, GLOW[1] / y, GLOW[2] / y, 1.0))
    ML.set_material_instance_scalar_parameter_value(mi, "Level", float(level))
    ML.update_material_instance(mi)
    EAL.save_loaded_asset(mi)
    return mi


def lamp_parts(a, mesh):
    """v1.55: glowing shade and bulb of the pendant, clear panes of the lantern; found by the material names of the model -> parts changed"""
    c, n = a.get_component_by_class(unreal.InstancedStaticMeshComponent), 0
    for i, s in enumerate(mesh.get_editor_property("static_materials")):
        mi = s.get_editor_property("material_interface")
        t = (str(s.get_editor_property("material_slot_name")) + " " + (mi.get_name() if mi else "")).lower()
        m = mat("glass") if "lantern" in t and "glass" in t else glow(LAMP["bulb"]) if "globe" in t else glow(LAMP["shade"]) if "ceiling_lamp" in t and "glass" in t else None
        if m:
            c.set_material(i, m)
            n += 1
    return n


def seated(key, views):
    """v1.82: the seated figures of the picture's list (same choice of list as people())"""
    p = os.path.join(IFC_DIR, key + "_people.json")
    if not os.path.isfile(p):
        return []
    L = json.load(open(p, encoding="utf-8"))["views"]
    v = next((q for q in [CFG.get("people_of")] + list(views) if L.get(q)), None)
    return [q for q in L.get(v, []) if q["on"] != "floor"]


def set_table(x, y, z, rnd, P):
    """v1.82: a cup and a plate before each person of P at this table, nothing else; -> places set"""
    for q in P:
        a = math.degrees(math.atan2(q["y"] - y, q["x"] - x))
        pl = lambda rad, ang: (x + rad * math.cos(math.radians(a + ang)), y + rad * math.sin(math.radians(a + ang)))
        u, v = pl(0.29, 23)
        thing("tea_set_01", "saucer_circular_03", u, v, z, 0, 1.0)
        thing("tea_set_01", "cup_small_01", u, v, z + 0.012, rnd.uniform(0, 360), 1.0)
        u, v = pl(0.29, -23)
        thing("tea_set_01", "plate_large_circular_03", u, v, z, 0, 1.0)
        e = rnd.choice([("croissant", 0.75), ("carrot_cake", 0.7), ("strawberry_chocolate_cake", 0.7)])
        thing(e[0], "", u, v, z + 0.012, rnd.uniform(0, 360), e[1])
    return len(P)


SET_ROOM = r"dining|cafe"                                  # v1.88: rooms whose round tables carry a table set; not reading rooms, workshops, offices
MAT.update({"set_salt": (None, "F4F1EA", 1.0, 1.0, 0.15, 0.0, 0, 0.0), "set_pepper": (None, "3A3633", 1.0, 1.0, 0.18, 0.0, 0, 0.0), "set_napkin": (None, "FAF8F3", 1.0, 1.0, 0.9, 0.0, 0, 0.0),
            "set_oil": (None, "B08A2E", 1.0, 1.0, 0.06, 0.0, 0, 0.0), "set_vinegar": (None, "4A1F16", 1.0, 1.0, 0.06, 0.0, 0, 0.0)})


def table_sets(J, key, eyes):
    """v1.88: the small set in the middle of every dining table, with people or without: within 14.5 cm of the middle, so clear of plates (from 16 cm) and hands (from 29 cm)"""
    X, n, nv = {}, 0, 0
    room = lambda f: next((q["long"] for q in J.get("rooms", []) if abs(q["z0"] - f["z"]) < 0.6 and inside(f["at"], q["poly"])), "")
    for f in J.get("furniture", []):
        if not re.search(r"^round table", f["lib"].lower()) or not re.search(SET_ROOM, room(f).lower()) or not any(math.hypot(f["at"][0] - c["pos"][0], f["at"][1] - c["pos"][1]) < 30 for c in eyes):
            continue
        (x, y), top = f["at"], f["z"] + f["size"][2] + 0.002
        rnd = random.Random(int(round(x * 100)) * 7919 + int(round(y * 100)))      # from the place only: the same set in every picture
        a = rnd.uniform(0, 2 * math.pi)

        def bit(shape, m, lx, ly, z, dx, dy, dz, turn=0.0):        # z = middle over the table top; sizes m
            X.setdefault((shape, m), []).append(unreal.Transform(unreal.Vector((x + lx * math.cos(a) - ly * math.sin(a)) * 100, -(y + lx * math.sin(a) + ly * math.cos(a)) * 100, (top + z) * 100),
                                                                 unreal.Rotator(roll=0, pitch=0, yaw=turn - math.degrees(a)), unreal.Vector(dx, dy, dz)))
        hx, ht = rnd.uniform(-0.008, 0.008), rnd.uniform(-4, 4)
        bit("Cube", "timber", hx, 0.045, 0.005, 0.150, 0.056, 0.010, ht)
        for e in (-1, 1):
            bit("Cube", "timber", hx - e * 0.0235 * math.sin(math.radians(-ht)), 0.045 + e * 0.0235 * math.cos(math.radians(ht)), 0.050, 0.150, 0.008, 0.080, ht)
        for i in range(rnd.randint(7, 10)):                 # folded paper napkins, standing
            bit("Cube", "set_napkin", hx + rnd.uniform(-0.003, 0.003), 0.045 + (i - 4.5) * 0.0036, 0.066 + rnd.uniform(-0.003, 0.003), 0.125, 0.0028, 0.112, ht + rnd.uniform(-1.2, 1.2))
        for m, lx in (("set_salt", -0.045), ("set_pepper", 0.012)) if rnd.random() < 0.5 else (("set_pepper", -0.045), ("set_salt", 0.012)):
            ly = -0.045 + rnd.uniform(-0.012, 0.008)
            bit("Cylinder", m, lx, ly, 0.030, 0.042, 0.042, 0.060)
            bit("Cylinder", "rail_metal", lx, ly, 0.0615, 0.044, 0.044, 0.005)
            bit("Sphere", "rail_metal", lx, ly, 0.063, 0.042, 0.042, 0.034)
        if rnd.random() < 0.35:                              # a small vase in place of oil and vinegar
            aid = rnd.choice(("ceramic_vase_01", "ceramic_vase_02", "ceramic_vase_04"))
            g = fur(aid)
            if g:
                h = max(m.get_bounding_box().max.z for m in g[0]) - min(m.get_bounding_box().min.z for m in g[0])
                thing(aid, "", x + 0.105 * math.cos(a) + 0.035 * math.sin(a), y + 0.105 * math.sin(a) - 0.035 * math.cos(a), top, rnd.uniform(0, 360), 13.0 / max(h, 1.0))
                nv += 1
        else:
            for m, ly in (("set_oil", 0.000), ("set_vinegar", -0.058)):
                bit("Cylinder", m, 0.108, ly, 0.052, 0.048, 0.048, 0.104)
                bit("Sphere", m, 0.108, ly, 0.104, 0.048, 0.048, 0.036)
                bit("Cylinder", m, 0.108, ly, 0.134, 0.018, 0.018, 0.040)
                bit("Cylinder", "rail_metal", 0.108, ly, 0.160, 0.021, 0.021, 0.014)
        n += 1
    for (shape, m), xf in X.items():
        scatter(EAL.load_asset("/Engine/BasicShapes/" + shape), xf, "BGA_set_%s_%s" % (shape, m)).get_component_by_class(unreal.InstancedStaticMeshComponent).set_material(0, mat(m))
    log(u"table sets %s (additions, not in Archicad; shapes of this script, vases Poly Haven CC0): %d dining tables, %d with a vase, %d with oil and vinegar" % (key, n, nv, n - nv))


def life(J, key, C):
    """v1.54: the added things of LIFE, tableware on the tables near the inside cameras, lamps over the tables, filled planters"""
    _LX.clear(); _LN.clear(); del _LANT[:]
    if not CFG.get("life", 1):
        log(u"added life: off (BGA_LIFE=0)")
        return
    D, rnd, gr = LIFE.get(key, {}), random.Random(23), Ground(key) if CFG.get("site") else None
    gz = lambda x, y: (gr.at((x, y))[0] if gr else None) or J["ground_z"]
    last = 0.0
    for part in ("out", "in"):
        for aid, sub, x, y, z, yaw, k in D.get(part, []):
            zz = (gz(x, y) if part == "out" else 0.0) if z is None else (last + z[1] if isinstance(z, tuple) else z)
            if not isinstance(z, tuple):
                last = zz
            thing(aid, sub, x, y, zz, yaw, k)
    n = bare = 0                                            # v1.82: tables without people stay bare, outside too
    eyes, sit = [c for v, c in C.items() if indoor(v)], seated(key, list(C))
    for f in J.get("furniture", []):                        # tables of the Archicad file near the inside cameras
        x, y = f["at"]
        if re.search(r"^round table", f["lib"].lower()) and any(math.hypot(x - c["pos"][0], y - c["pos"][1]) < 19 and abs(f["z"] - c["pos"][2]) < 4 for c in eyes):
            P = [q for q in sit if math.hypot(q["x"] - x, q["y"] - y) < 1.2 and abs(q["z"] - f["z"]) < 0.5]
            n += set_table(x, y, f["z"] + f["size"][2] + 0.003, rnd, P)
            bare += not P
    log(u"tables %s: %d places set before seated people, %d tables bare" % (key, n, bare))
    reading_books(key, C)
    parchment(key)
    if eyes:
        table_sets(J, key, eyes)
    for x, y, w, d, top in D.get("planters", []):
        a = spawn(unreal.StaticMeshActor, (x * 100, -y * 100, top * 100 - 12), None, "BGA_env")
        c = a.get_component_by_class(unreal.StaticMeshComponent)
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        c.set_static_mesh(EAL.load_asset("/Engine/BasicShapes/Cube"))
        c.set_material(0, mat("timber_dark"))
        a.set_actor_scale3d(unreal.Vector(w - 0.3, d - 0.24, 0.06))
        for i in range(9):
            q = ("fern_02", ("_a$", "_b$", "_d$")[i % 3], 0.8) if i % 2 else ("calathea_orbifolia_01", ("_a$", "_b$")[i % 4 // 2], 1.0)
            thing(q[0], q[1], x + (i - 4) / 9.0 * (w - 0.45), y + rnd.uniform(-0.13, 0.13) * d, top - 0.10, rnd.uniform(0, 360), q[2])
    q = LAMP["k"]
    for x, y, h in D.get("lamps", []):
        thing("modern_ceiling_lamp_01", "", x, y, h, 0, q)
        t = trace((x * 100, -y * 100, h * 100 + 100), (x * 100, -y * 100, h * 100 + 1500))
        end = h * 100 + 94 * q                              # upper end of the model's own cable
        top = t.z if t else end + 1
        if top > end + 3:
            a = spawn(unreal.StaticMeshActor, (x * 100, -y * 100, (end + top) / 2), None, "BGA_env")
            c = a.get_component_by_class(unreal.StaticMeshComponent)
            c.set_mobility(unreal.ComponentMobility.MOVABLE)
            c.set_static_mesh(EAL.load_asset("/Engine/BasicShapes/Cylinder"))
            c.set_material(0, mat("frame_grey"))
            a.set_actor_scale3d(unreal.Vector(0.012, 0.012, (top - end) / 100.0))
        c = spawn(unreal.SpotLight, (x * 100, -y * 100, h * 100 - 1), unreal.Rotator(pitch=-90, yaw=0, roll=0), "BGA_room").get_component_by_class(unreal.SpotLightComponent)      # just below the open shade: nothing blocks it
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        ssp(c, intensity_units=unreal.LightUnits.CANDELAS, intensity=LAMP["cd"], use_temperature=True, temperature=LAMP["K"], source_radius=LAMP["r"], inner_cone_angle=LAMP["inner"], outer_cone_angle=LAMP["outer"], attenuation_radius=1200.0)
    for x, y, z, k in _LANT:                                # a flame in every lantern
        a = spawn(unreal.StaticMeshActor, (x * 100, -y * 100, z * 100), None, "BGA_env")
        c = a.get_component_by_class(unreal.StaticMeshComponent)
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        c.set_static_mesh(EAL.load_asset("/Engine/BasicShapes/Sphere"))
        c.set_material(0, glow(LAMP["bulb"]))
        ssp(c, cast_shadow=False)
        a.set_actor_scale3d(unreal.Vector(0.03 * k, 0.03 * k, 0.06 * k))
        c = spawn(unreal.PointLight, (x * 100, -y * 100, z * 100), None, "BGA_room").get_component_by_class(unreal.PointLightComponent)
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        ssp(c, intensity_units=unreal.LightUnits.CANDELAS, intensity=LAMP["lantern_cd"], use_temperature=True, temperature=LAMP["lantern_K"], source_radius=LAMP["lantern_r"], attenuation_radius=600.0)
    lit = 0
    for m, xf in list(_LX.items()):
        if xf:
            a = scatter(m, xf, "BGA_life_" + m.get_name())
            lit += lamp_parts(a, m)
    log(u"lamps lit %s: %d pendants, %d lanterns; %d glowing or clear lamp parts" % (key, len(D.get("lamps", [])), len(_LANT), lit))
    if (D.get("lamps") or _LANT) and not lit:
        log(u"FLAG lamps %s: no shade, bulb or pane found by name in the lamp models: they do not glow" % key)
    log(u"added life %s (Poly Haven CC0, not in Archicad): %s" % (key, u", ".join(u"%d x %s" % (v, k) for k, v in sorted(_LN.items())) or u"none"))


def person(fid):
    """v1.77: mesh of one posed figure (GLB, metres, hips over the origin, looks to the south at yaw 0)"""
    dst = "%s/People/%s" % (GP, fid)
    get = lambda c: [m for m in (EAL.load_asset(p) for p in (EAL.list_assets(dst, recursive=True) if EAL.does_directory_exist(dst) else [])) if isinstance(m, c)]
    ms = get(unreal.StaticMesh)
    if not ms:
        src = os.path.join(UEC, "people", fid, fid + ".glb")
        if not os.path.isfile(src):
            return None
        pa = unreal.ImportAssetParameters()
        sp(pa, is_automated=True)
        unreal.InterchangeManager.get_interchange_manager_scripted().import_asset(dst, unreal.InterchangeManager.create_source_data(src), pa)
        ms = get(unreal.StaticMesh)
        for m in ms:
            nanite_off(m)
        for x in get(unreal.Texture2D):
            ssp(x, never_stream=True)                       # the path tracer must find the full size in memory
        EAL.save_directory(dst, only_if_is_dirty=False, recursive=True)
    return ms[0] if len(ms) == 1 else None


def people(key, views):
    """v1.77: the figures of the first picture that has a list; places come from bergama_ue5_people_v1.py"""
    p = os.path.join(IFC_DIR, key + "_people.json")
    L = json.load(open(p, encoding="utf-8")) if os.path.isfile(p) else {"views": {}}
    v = next((q for q in [CFG.get("people_of")] + list(views) if L["views"].get(q)), None)
    if not v or not CFG.get("life", 1):
        log(u"people %s: none (no list for %s)" % (key, u", ".join(views)))
        return
    n = 0
    for q in L["views"][v]:
        m = person(q["id"])
        if not m:
            log(u"FLAG person %s: no single mesh after the import" % q["id"])
            continue
        b, yaw = m.get_bounding_box(), -q["face"] - 90.0
        if not 100 < b.max.z - b.min.z < 200 or abs(b.min.z) > 3:
            log(u"FLAG person %s: %.0f cm high from %.0f cm: left out" % (q["id"], b.max.z - b.min.z, b.min.z))
            continue
        scatter(m, [unreal.Transform(unreal.Vector(q["x"] * 100, -q["y"] * 100, q["z"] * 100), unreal.Rotator(roll=0, pitch=0, yaw=yaw), unreal.Vector(1, 1, 1))], "BGA_person_" + q["id"])
        if q.get("cushion"):
            x, y, z, h = q["cushion"]
            a = spawn(unreal.StaticMeshActor, (x * 100, -y * 100, (z + h / 2) * 100), unreal.Rotator(roll=0, pitch=0, yaw=yaw), "BGA_env")
            c = a.get_component_by_class(unreal.StaticMeshComponent)
            c.set_mobility(unreal.ComponentMobility.MOVABLE)
            c.set_static_mesh(EAL.load_asset("/Engine/BasicShapes/Cube"))
            c.set_material(0, mat("fabric"))
            a.set_actor_scale3d(unreal.Vector(0.36, 0.36, h))
        n += 1
        log(u"  person %s at %.2f, %.2f, %.2f m, on %s: %s%s" % (q["id"], q["x"], q["y"], q["z"], q["on"], q["why"], u", cushion %.0f mm" % (q["cushion"][3] * 1000) if q.get("cushion") else ""))
    log(u"people %s %s: %d figures, %d cushions; additions in Unreal, not in Archicad. Credit: %s" % (key, v, n, sum("cushion" in q for q in L["views"][v]), L["credit"]))


def png_cached(path):
    j = path + ".stats.json"
    if os.path.isfile(j):
        return json.load(open(j))
    s = png_stats(path)
    json.dump(s, open(j, "w"))
    return s


def scatter(mesh, xf, label):
    """one actor with an instanced mesh component holding every transform"""
    a = spawn(unreal.Actor, (0, 0, 0), None, "BGA_env")
    a.set_actor_label(label)
    S = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    h = S.k2_gather_subobject_data_for_instance(a)[0]
    nh, why = S.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=h, new_class=unreal.InstancedStaticMeshComponent))
    B = unreal.SubobjectDataBlueprintFunctionLibrary
    c = B.get_object(B.get_data(nh))
    if not c:
        raise RuntimeError(u"no instanced component (%s)" % why)
    c.set_editor_property("static_mesh", mesh)
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    for i in range(0, len(xf), 4000):
        c.add_instances(xf[i:i + 4000], False, True)
    return a


# v1.96: author and licence of the outside models (authors: api.polyhaven.com/info, read on 25 Dec 2026; the last three: makers and licence as noted at GREEN)
_PH = "Poly Haven, CC0"
MAKER = {"grass_medium_02": "Rico Cilliers", "tree_small_02": "Rico Cilliers", "jacaranda_tree": "Rob Tuytel, Rico Cilliers", "island_tree_02": "Rob Tuytel, Rico Cilliers", "searsia_lucida": "James Ray Cock, Jenelle van Heerden",
         "wild_rooibos_bush": "James Ray Cock, Jenelle van Heerden", "shrub_02": "Rico Cilliers", "shrub_03": "Rico Cilliers", "shrub_04": "Rico Cilliers", "periwinkle_plant": "Amal Kumar", "modern_coffee_table_01": "Amin",
         "potted_plant_02": "Rico Cilliers", "wooden_table_02": "Serhii Khromov", "tea_set_01": "James Ray Cock, Rico Cilliers, Jurita Burger", "carrot_cake": "Greg Zaal, James Ray Cock",
         "strawberry_chocolate_cake": "Kuutti Siitonen", "croissant": "Greg Zaal, Dario Barresi", "ceramic_vase_01": "James Ray Cock", "ceramic_vase_02": "James Ray Cock", "ceramic_vase_04": "James Ray Cock",
         "calathea_orbifolia_01": "Rob Tuytel, Rico Cilliers", "fern_02": "Rob Tuytel, Rico Cilliers", "hanging_picture_frame_01": "James Ray Cock", "modern_arm_chair_01": "Vibrant Nordic", "modern_ceiling_lamp_01": "James Ray Cock",
         "modern_wooden_cabinet": "Patrik Pangerl", "planter_box_02": "James Ray Cock", "potted_plant_01": "Rico Cilliers", "potted_plant_04": "James Ray Cock", "wicker_basket_01": "Kuutti Siitonen",
         "wicker_basket_02": "Kuutti Siitonen", "wooden_bowl_01": "Oliver Harries", "wooden_display_shelves_01": "James Ray Cock", "wooden_lantern_01": "James Ray Cock", "celandine_01": "Rob Tuytel, Rico Cilliers",
         "dandelion_01": "Rob Tuytel, Rico Cilliers", "Ottoman_01": "Caspian Fortune"}
MAKER = {k: v + ", " + _PH for k, v in MAKER.items()}
MAKER.update(aras_bush="Bush models pack by LOLIPOP, CC BY 4.0", aras_reed="Reed Plants Pack by Nicholas-3D, CC BY 4.0", aras_tamarisk="French tamarisk by PlantCatalog, CC BY 4.0")


def models_in_scene():
    """every plant, furniture and figure model that stands in the open level, counted from its components, not from the script's lists"""
    n = {}
    for a in EAS.get_all_level_actors():
        for c in a.get_components_by_class(unreal.MeshComponent):
            m = c.get_editor_property("static_mesh") if isinstance(c, unreal.StaticMeshComponent) else c.get_editor_property("skeletal_mesh_asset") if isinstance(c, unreal.SkeletalMeshComponent) else None
            q = re.search(r"/(Veg|Furn|People)/([^/]+)/", m.get_path_name()) if m else None
            if q:
                e = n.setdefault(q.groups(), {})
                e[m.get_name()] = e.get(m.get_name(), 0) + (c.get_instance_count() if isinstance(c, unreal.InstancedStaticMeshComponent) else 1)
    for (kind, aid), e in sorted(n.items()):
        k = sum(e.values()) if kind == "Veg" else max(e.values())      # a piece of furniture or a figure can have several meshes
        log(u"MODEL %s x %d | %s" % (aid, k, u"Microsoft Rocketbox Avatar Library, (c) 2020 Microsoft, MIT License" if kind == "People" else MAKER.get(aid, u"FLAG author not noted")))
    log(u"MODEL list: %d kinds in the scene; in the scene does not mean visible in the picture" % len(n))


# v1.95: hooks for one building's view script: places without trees, extra planting without a site model, no tree at the frame edge (CFG "edge_tree")
KEEP_FREE = lambda p: False
EXTRA_PLANTS = None


def shade_trees(J, cams, T, put, rnd, dist):
    """v1.53: trees whose shadow falls on the sunlit walls in the picture while their crown stays out of it. Crown = ball of 0.34 x tree
    height at 0.66 x height (planning model). Then one tree at the frame edge near each camera. -> places (m)"""
    if not T:
        return []
    el, az = math.radians(LOOKS[CFG["look"]]["elev"]), SUN["az"]
    S = (math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))
    H = {m: m.get_bounding_box().max.z - m.get_bounding_box().min.z for m in T}
    gz, V, spots, note = J["ground_z"], [], [], []
    for cam in cams:                                        # what each camera sees of the building, and which of it is in the sun
        ex, ey, ez = cam["pos"]
        vx, vy = cam["to"][0] - ex, cam["to"][1] - ey
        l = math.hypot(vx, vy)
        vx, vy, P = vx / l, vy / l, []
        for i in range(30):
            for k in range(16):
                a, b = (i / 14.5 - 1) * 18.0 / cam["lens"], ((k / 7.5 - 1) + 2 * cam.get("shift", 0)) * 18.0 * (CFG.get("py") or CFG["px"] * 9 / 16.0) / CFG["px"] / cam["lens"]
                d = (vx + a * vy, vy - a * vx, b)
                h = trace((ex * 100, -ey * 100, ez * 100), ((ex + d[0] * 90) * 100, -(ey + d[1] * 90) * 100, (ez + d[2] * 90) * 100))
                if h and h.z > (gz + 0.1) * 100:
                    p = (h.x / 100 + 0.05 * S[0] - 0.02 * vx, -h.y / 100 + 0.05 * S[1] - 0.02 * vy, h.z / 100 + 0.05 * S[2])
                    lit = trace((p[0] * 100, -p[1] * 100, p[2] * 100), ((p[0] + 60 * S[0]) * 100, -(p[1] + 60 * S[1]) * 100, (p[2] + 60 * S[2]) * 100)) is None
                    P.append((p, lit))
        V.append(((ex, ey, ez), P))

    def shades(c, rr, p):                                   # is p in the shadow of the ball (c, rr)?
        w = [c[i] - p[i] for i in range(3)]
        t = sum(w[i] * S[i] for i in range(3))
        return t > 0 and sum(w[i] * w[i] for i in range(3)) - t * t < rr * rr

    def hides(e, c, rr, p):                                 # does the ball stand between the eye e and p?
        w, d = [c[i] - e[i] for i in range(3)], [p[i] - e[i] for i in range(3)]
        dd = sum(x * x for x in d)
        t = sum(w[i] * d[i] for i in range(3)) / dd
        return 0 < t < 1 and sum((w[i] - t * d[i]) ** 2 for i in range(3)) < rr * rr

    def cost(c, rr, x, y):                                  # largest share of one picture's building that the tree covers
        worst = 0.0
        for e, P in V:
            if math.hypot(x - e[0], y - e[1]) < rr + 1.0:
                return 1.0
            worst = max(worst, sum(1 for p, _ in P if hides(e, c, rr, p) or hides(e, (x, y, c[2] * 0.4), 0.5, p)) / float(max(1, len(P))))
        return worst
    for e, P in V:
        L = [p for p, q in P if q]
        dark = [any(shades((x, y, gz + 0.66 * h), 0.3 * h, p) for x, y, h in spots) for p in L]
        for _ in range(4):
            if len(L) < 12 or sum(dark) > 0.38 * len(L):
                break
            best = (0, None)
            for _t in range(500):
                h = rnd.uniform(8.0, 11.5)
                q = rnd.choice(L)                            # a sunlit point; the tree stands on its line to the sun
                t = (gz + 0.66 * h - q[2]) / S[2] + rnd.uniform(-2.5, 2.5)
                x, y = q[0] + S[0] * t + rnd.uniform(-1.5, 1.5), q[1] + S[1] * t + rnd.uniform(-1.5, 1.5)
                if t < 2 or dist((x, y)) < 1.6 or KEEP_FREE((x, y)) or any(math.hypot(x - a, y - b) < 4.5 for a, b, _h in spots):
                    continue
                c = (x, y, gz + 0.66 * h)
                g = sum(1 for p, z in zip(L, dark) if not z and shades(c, 0.3 * h, p))
                if g > best[0] and cost(c, 0.32 * h, x, y) < 0.05:
                    best = (g, (x, y, h))
            if best[0] < 0.03 * len(L):
                break
            spots.append(best[1])
            x, y, h = best[1]
            dark = [z or shades((x, y, gz + 0.66 * h), 0.3 * h, p) for p, z in zip(L, dark)]
        note.append(u"%d of %d sunlit points shaded" % (sum(dark), len(L)))
    ns = len(spots)
    for cam, (e, P) in zip(cams, V) if CFG.get("edge_tree", True) else ():      # one tree near the camera, its crown reaching into an upper corner
        vx, vy = cam["to"][0] - e[0], cam["to"][1] - e[1]
        l, half = math.hypot(vx, vy), math.atan(18.0 / cam["lens"])
        opt = []
        for sd in (-1, 1):
            for d in (6.5, 8.0, 10.0):
                h = 7.5
                a = sd * (half + math.atan(0.34 * h / d) * 0.55)
                x, y = e[0] + d * (vx * math.cos(a) + vy * math.sin(a)) / l, e[1] + d * (vy * math.cos(a) - vx * math.sin(a)) / l
                if dist((x, y)) > 1.2 and all(math.hypot(x - q[0], y - q[1]) > 4.0 for q in spots):
                    opt.append((cost((x, y, gz + 0.66 * h), 0.34 * h, x, y), x, y, h))
        if opt and min(opt)[0] < 0.12:
            spots.append(min(opt)[1:])
    for x, y, h in spots:
        m = rnd.choice(T)
        put(m, (x, y), h * 100 / max(H[m], 1.0), -15.0)
    log(u"trees for shadows: %d on the sun side (%s), %d at the frame edge near the cameras" % (ns, u"; ".join(note), len(spots) - ns))
    return [(x, y) for x, y, _h in spots]


def beds(J, Q, put, rnd, out, dist):
    """v1.53: shrubs and ground plants in groups along the paving edge, and low plants just before each exterior camera"""
    hs = lambda k: math.modf(abs(math.sin(k * 127.1 + 3.7) * 43758.5453))[0]

    def pool(D):
        R = []
        for aid, (tint, a, b, w) in D.items():
            for m in [m for m in veg(aid, tint) if not any(q in m.get_name().lower() for q in ("single", "dead", "seedling", "tiny"))]:
                bb = m.get_bounding_box()
                R.append((m, a, b, max(bb.max.z - bb.min.z, 1.0), w))
        return R
    big, low, n = pool(SHRUBS), pool(LOW), 0

    def one(R, p, cap):
        m, a, b, h, _w = rnd.choices(R, [q[4] for q in R])[0]
        put(m, p, min(rnd.uniform(a, b), cap) * 100 / h, 0.0)
        return 1
    near = lambda p: min([math.hypot(p[0] - q[0], p[1] - q[1]) for q in Q] or [99.0])
    s0 = 0.0
    for ring in J["pave"] if big and low and not CFG.get("site") else []:
        for a, b in zip(ring, ring[1:] + ring[:1]):
            l = math.hypot(b[0] - a[0], b[1] - a[1])
            if l < 0.5:
                continue
            ux, uy = (b[0] - a[0]) / l, (b[1] - a[1]) / l
            sg = 1.0 if out((a[0] + ux * l / 2 + uy * 0.3, a[1] + uy * l / 2 - ux * 0.3)) else -1.0
            t = 0.0
            while t < l:
                k = (s0 + t) / 5.5                          # groups of about 5 m with gaps
                g = hs(math.floor(k)) * (1 - k % 1) + hs(math.floor(k) + 1) * (k % 1)
                if g > 0.42:
                    for d, R, share in ((rnd.uniform(0.2, 0.6), low, 1.0), (rnd.uniform(0.4, 0.9), low, 0.8), (rnd.uniform(0.7, 1.6), big, 0.5 * (g - 0.3) / 0.4)):
                        p = (a[0] + ux * t + sg * uy * d, a[1] + uy * t - sg * ux * d)
                        if rnd.random() < share and out(p) and near(p) > 1.5:
                            n += one(R, p, 0.5 if near(p) < 9 else 9.0)
                t += rnd.uniform(0.18, 0.34)
            s0 += l
    for ex, ey, vx, vy, half in Q if low else []:            # foreground: two loose groups at the lower corners, the middle stays open
        for sd in (-1, 1):
            for _ in range(26):
                a, r = math.radians(sd * rnd.uniform(half * 0.45, half + 4)), rnd.uniform(1.7, 4.2)
                p = (ex + r * (vx * math.cos(a) + vy * math.sin(a)), ey + r * (vy * math.cos(a) - vx * math.sin(a)))
                if out(p) and dist(p) > 0.1 and (GRD[0] is None or GRD[0].grass(p)):
                    n += one(low, p, 0.42)
    if not n and not CFG.get("site"):
        log(u"FLAG beds: no plants placed")
    return n


# v1.73: Aras's own plant models (his downloads of 2 December, CC BY 4.0, name the makers): file, (slot pattern, colour map, mask map or None, wood)
GREEN = {
    "bush": ("bush/source/Bush models pack.fbx", ((r"bark", "bush/textures/Bush_bark_basecolor.png", None, True), (r"brunch", "bush/textures/Brunch_clusters_RGBA.png", None, False)), (1.15, 1.15, 1.25), "Bush models pack by LOLIPOP"),
    "tamarisk": ("tamarisk/lod0/Tamarix gallica HD_Small tree no flower mat 0_LOD0.fbx", tuple(
        [(r"bark.0%d" % i_, "tamarisk/lod0/Tamarix_gallica_HD_Tamarix_bark_0%d_LOD0_Color.png" % i_, None, True) for i_ in (1, 2)] +
        [(r"brch.%d" % i_, "tamarisk/lod0/Tamarix_gallica_HD_Tamarix_brch_%d_Tamarix_branch_0%d_LOD0_Color.png" % (i_, i_), "tamarisk/lod0/Tamarix_gallica_HD_Tamarix_brch_%d_Tamarix_branch_0%d_a_LOD0_Transparency.png" % (i_, i_), False) for i_ in (1, 2)]),
        (0.8, 0.85, 0.95), "French tamarisk by PlantCatalog"),
    "reed": ("reed/reeds.glb", ((r"stem", "reed/reed_stem.png", None, True), (r"leaf", "reed/reed_leaf.png", None, False)), (0.95, 1.15, 0.8), "Reed Plants Pack by Nicholas-3D"),
}


def aras(kind):
    """meshes of one of Aras's plant models with their own colour and mask maps -> [(mesh, height cm, underside cm)]"""
    if "aras_" + kind in _VEG:
        return _VEG["aras_" + kind]
    fn, slots, tint, who = GREEN[kind]
    root, dst, out = os.path.join(UEC, "plants_aras"), "/Game/Bergama/Veg/aras_" + kind, []
    get = lambda: [m for m in (EAL.load_asset(p) for p in (EAL.list_assets(dst, recursive=True) if EAL.does_directory_exist(dst) else [])) if isinstance(m, unreal.StaticMesh)]
    src = os.path.join(root, *fn.split("/"))
    if not get() and os.path.isfile(src):
        if src.endswith(".glb"):
            pa = unreal.ImportAssetParameters()
            sp(pa, is_automated=True)
            unreal.InterchangeManager.get_interchange_manager_scripted().import_asset(dst, unreal.InterchangeManager.create_source_data(src), pa)
        else:
            q = unreal.AssetImportTask()
            sp(q, filename=src, destination_path=dst, automated=True, save=True, replace_existing=True)
            AT.import_asset_tasks([q])
        EAL.save_directory(dst, only_if_is_dirty=False, recursive=True)
    made = {}
    for m in get():
        if re.search(r"billboard|ground|man.?ref|lod[1-9]", m.get_name().lower()):
            continue
        hit = 0
        nanite_off(m)
        for i, s in enumerate(m.get_editor_property("static_materials")):
            nm = str(s.get_editor_property("material_slot_name")).lower()
            row = next((q for q in slots if re.search(q[0], nm)), None)
            if not row:
                continue
            if row[0] not in made:
                an = "MI_aras_%s_%s" % (kind, re.sub(r"\W", "_", row[0]))
                p = GP + "/Veg/" + an
                mi = EAL.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(an, GP + "/Veg", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
                ML.set_material_instance_parent(mi, leaf_master())
                f = [os.path.join(root, *q.split("/")) if q else None for q in row[1:3]]
                ML.set_material_instance_texture_parameter_value(mi, "Col", veg_tex("aras", f[0], "col"))
                if f[1]:
                    ML.set_material_instance_texture_parameter_value(mi, "Alpha", veg_tex("aras", f[1], "alpha"))
                wood = row[3]
                ML.set_material_instance_vector_parameter_value(mi, "Mask", unreal.LinearColor(*((0, 0, 0, 1) if wood else (1, 0, 0, 0) if f[1] else (0, 0, 1, 0))))
                ML.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(*(((0.8,) * 3 if wood else tint) + (1,))))
                for k, v in (("Through", 0.0 if wood else PAL["through"]), ("Bark", 0.0), ("Grey", 0.35), ("Rough", 0.9 if wood else 0.65), ("Patch", 0.0)):
                    ML.set_material_instance_scalar_parameter_value(mi, k, v)
                ML.update_material_instance(mi)
                EAL.save_loaded_asset(mi)
                made[row[0]] = mi
            m.set_material(i, made[row[0]])
            hit += 1
        if hit:
            EAL.save_loaded_asset(m)
            b = m.get_bounding_box()
            out.append((m, max(b.max.z - b.min.z, 0.01), b.min.z))
    if not out:
        log(u"FLAG plants %s: no usable mesh from %s" % (kind, src))
    log(u"plants %s (%s, CC BY 4.0): %s" % (kind, who, u", ".join(u"%s %.2f m" % (m.get_name(), h / 100) for m, h, _z in out)))
    _VEG["aras_" + kind] = out
    return out


def vn(x, y, s, k):
    """smooth random field 0 - 1, spots about s metres wide, k = number of the field"""
    x, y = x / s, y / s
    i, j = math.floor(x), math.floor(y)
    u, v = x - i, y - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    f = lambda a, b: math.modf(abs(math.sin(a * 127.1 + b * 311.7 + k * 74.7) * 43758.5453))[0]
    return (f(i, j) * (1 - u) + f(i + 1, j) * u) * (1 - v) + (f(i, j + 1) * (1 - u) + f(i + 1, j + 1) * u) * v


COURT = []                                                  # v1.86: plants of <key>_court.json, outside pictures only
COURT_KINDS = {"flower": ("celandine_01", "periwinkle_plant", "dandelion_01"), "low": tuple(LOW), "small": tuple(SHRUBS), "tall": tuple(GRASS)}


def court_plants(key, put, gr):
    """v1.86: low planting of the court at the places worked out by bergama_ue5_court_planting_v1.py"""
    M, n = {}, {}
    for kind, ids in COURT_KINDS.items():
        M[kind] = [[(m, max(m.get_bounding_box().max.z - m.get_bounding_box().min.z, 0.01), m.get_bounding_box().min.z) for m in veg(a, (LOW.get(a) or SHRUBS.get(a) or ((0.95, 0.95, 0.95),))[0] if a not in GRASS else GRASS[a])
                    if not any(w in m.get_name().lower() for w in GRASS_SKIP)] for a in ids]
        M[kind] = [q for q in M[kind] if q]
    rnd = random.Random(86)
    for x, y, kind, h, _where in COURT:
        if not M[kind]:
            continue
        R = M[kind][int(vn(x, y, 1.6, 16) * 0.999 * len(M[kind]))]      # one kind to a group
        m, hm, lo = rnd.choice(R)
        put(m, (x, y), h * 100.0 / hm, -lo * h * 100.0 / hm, gr.at((x, y))[0], 1.0, rnd.uniform(0, 360))
        n[kind] = n.get(kind, 0) + 1
    log(u"court planting %s (additions, not in Archicad; Poly Haven, CC0): %s" % (key, u", ".join(u"%d %s" % (v, k) for k, v in sorted(n.items())) or u"none"))
    if sum(n.values()) < len(COURT):
        log(u"FLAG court planting %s: %d of %d plants left out" % (key, len(COURT) - sum(n.values()), len(COURT)))


def meadow(p, J, r):
    """v1.80: height of the grass against the mown lawn: patches of long grass, short within 5 m of the building and low before the camera"""
    if J["lo"][0] - 5 < p[0] < J["hi"][0] + 5 and J["lo"][1] - 5 < p[1] < J["hi"][1] + 5:
        return 1.0 if not COURT else 0.75 + 0.9 * vn(p[0], p[1], 2.2, 15)      # v1.86: uneven lawn in the court
    v = 0.7 * vn(p[0], p[1], 8.0, 5) + 0.3 * vn(p[0], p[1], 2.5, 6)
    return min(1.0 + max(0.0, v - 0.34) * 11.0, 1.0 + 0.15 * r)


# v1.81 (Aras 24 Dec "here looks bald"): leaf tones: gain on the plant's own tint (r, g, b), share of grey taken in
TONES = [((1.0, 1.0, 1.0), None), ((1.55, 1.35, 0.70), 0.10), ((0.62, 0.86, 0.78), 0.20), ((1.30, 1.28, 1.25), 0.70)]      # own green, yellow-green, dark blue-green, silver
_TONE = {}


def toned(mi, k):
    """the same leaf material in another green; bark stays as it is"""
    if not isinstance(mi, unreal.MaterialInstanceConstant) or ML.get_material_instance_scalar_parameter_value(mi, "Through") <= 0:
        return mi
    n = "%s_t%d" % (mi.get_name(), k)
    if n not in _TONE:
        p = GP + "/Veg/" + n
        q = EAL.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(n, GP + "/Veg", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        ML.set_material_instance_parent(q, mi)
        w, (g, grey) = ML.get_material_instance_vector_parameter_value(mi, "Tint"), TONES[k]
        ML.set_material_instance_vector_parameter_value(q, "Tint", unreal.LinearColor(w.r * g[0], w.g * g[1], w.b * g[2], 1))
        ML.set_material_instance_scalar_parameter_value(q, "Grey", grey)
        ML.update_material_instance(q)
        EAL.save_loaded_asset(q)
        _TONE[n] = q
    return _TONE[n]


def tone_at(x, y, k=11):
    """one tone per drift of about 7 m"""
    v = vn(x, y, 7.0, k)
    return 1 if v < 0.30 else 0 if v < 0.52 else 2 if v < 0.72 else 3


INSIDE = []                                                 # v1.81: the inside cameras of a pass without outside views


def greens(key, J, cams, put, gr, spots, dist):
    """v1.73 (Aras: "no bushes ... you need to add those"): loose groups on every green area of the site and reeds along the water. Kinds and heights after the project's plant
    list (bergama_plant_sheet_v1_2.py): rosemary 0.5 - 1.0 m, chaste tree 1 - 3 m, tamarisk, common reed; the models only stand for them. Number and places are drawing choices.
    1 m clear of every path, 1.2 m of the building's paving; before a building plants stay under the line of sight to its foot + 0.6 m"""
    rnd, N, c = random.Random(301 + sum(map(ord, FRAME_OF.get(key, key)))), gr.n, gr.c
    green = [bool(re.search(GRASSY, q.lower())) for q in gr.names]
    wet = [("water" in q.lower()) for q in gr.names]
    bank = [green[i] or bool(re.search(r"stonework - 13", q.lower())) for i, q in enumerate(gr.names)]
    is_ = lambda T, i, j: 0 <= i < N and 0 <= j < N and gr.k[i][j] >= 0 and T[gr.k[i][j]]
    free = lambda i, j: (i, j) not in wall and all(is_(green, i + a, j + b) for a, b in ((0, 0), (2, 0), (-2, 0), (0, 2), (0, -2), (1, 1), (-1, 1), (1, -1), (-1, -1)))
    wall, wp = set(), os.path.join(IFC_DIR, SITE_OF.get(key, key) + "_bank.json")      # v1.75: cells within 0.6 m of a bank wall stay free
    for x0, y0, x1, y1, _b, _t, w in json.load(open(wp))["rows"] if os.path.isfile(wp) else []:
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / 0.25))
        rr = 0.6 + w / 2
        for k in range(n + 1):
            x, y = x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n
            for i in range(int((x - rr - gr.x0) // c), int((x + rr - gr.x0) // c) + 1):
                for j in range(int((y - rr - gr.y0) // c), int((y + rr - gr.y0) // c) + 1):
                    wall.add((i, j))
    cp = os.path.join(IFC_DIR, SITE_OF.get(key, key) + "_clear.json")
    if os.path.isfile(cp):                                   # v1.81: 0.9 m round benches, chairs, tables of the site (bergama_ue5_clear_spots_v1.py)
        for i, j in json.load(open(cp))["cells"]:
            a, b = int(((i + 0.5) * 0.5 - gr.x0) // c), int(((j + 0.5) * 0.5 - gr.y0) // c)
            wall.add((a, b))
    else:
        log(u"FLAG added planting %s: no %s: plants may stand at the seats" % (key, os.path.basename(cp)))
    eyes, wide = [], []
    for cam in cams:
        x, y, z = cam["pos"]
        d = math.hypot(cam["to"][0] - x, cam["to"][1] - y)
        q_ = [math.atan2((u - x) * (cam["to"][1] - y) - (v - y) * (cam["to"][0] - x), (u - x) * (cam["to"][0] - x) + (v - y) * (cam["to"][1] - y)) for r_ in J["pave"] for u, v in r_]
        wide.append((min(q_) - 0.03, max(q_) + 0.03) if q_ else (-9.0, 9.0))      # v1.81: the part of the picture that holds the building
        eyes.append((x, y, z, (cam["to"][0] - x) / d, (cam["to"][1] - y) / d, d, math.atan(18.0 / cam["lens"]) + 0.05))

    def cap(p, z):                                          # greatest height at p that keeps the pictures open
        top = 9.0
        for (x, y, ez, vx, vy, d, half), (w0, w1) in zip(eyes, wide):
            dx, dy = p[0] - x, p[1] - y
            r_ = math.hypot(dx, dy)
            if r_ < 3.5:
                return 0.0
            f = dx * vx + dy * vy
            if f <= 0 or abs(math.atan2(dx * vy - dy * vx, f)) > half or f > d:
                continue
            if not w0 < math.atan2(dx * vy - dy * vx, f) < w1:   # beside the building nothing is hidden: only the plants right before the camera stay low
                top = min(top, max(0.35, (r_ - 2.0) * 0.12) if r_ < 14 else 9.0)
                continue
            top = min(top, max(0.5, ez + (J["ground_z"] - ez) * f / d + 0.6 - z), max(0.35, (r_ - 2.0) * 0.12) if r_ < 14 else 9.0)
        return top
    bush = aras("bush")
    size = lambda w: [q for q in bush if w in q[0].get_name().lower()] or bush
    if len(bush) < 3:                                        # the pack did not come in: the free shrubs already used
        bush = [(m, m.get_bounding_box().max.z - m.get_bounding_box().min.z, m.get_bounding_box().min.z) for a_, v in SHRUBS.items() for m in veg(a_, v[0])]
    small, medium, big = size("small"), size("medium"), size("big")
    low = [(m, m.get_bounding_box().max.z - m.get_bounding_box().min.z, m.get_bounding_box().min.z) for a_, v in LOW.items() for m in veg(a_, v[0])]
    tam, reed, cnt = aras("tamarisk"), aras("reed"), {}

    def one(R, p, h, what):
        i, j = int((p[0] - gr.x0) / c), int((p[1] - gr.y0) / c)
        if not R or not free(i, j) or dist(p) < 1.2:
            return
        z = gr.at(p)[0]
        t_ = cap(p, z) if z is not None else 0.0
        if t_ < 0.3:
            return
        m, hm, lo = rnd.choice(R)
        s = min(h, t_) * 100.0 / hm
        put(m, p, s, -lo * s, z, 1.0, rnd.uniform(0, 360), tone_at(p[0], p[1], 11 if h > 0.45 else 12))
        cnt[what] = cnt.get(what, 0) + 1
    cells = [(i, j) for i in range(N) for j in range(N) if is_(green, i, j)]
    rnd.shuffle(cells)
    # v1.80 (Aras 24 Dec "better and more detailed greenary", 29 Nov: beds dense and overlapping): drifts of one kind each, zoned by the distance to the water
    far, ring = {(i, j): 0.0 for i in range(N) for j in range(N) if is_(wet, i, j)}, []
    ring = list(far)
    for step in range(1, int(40 / c)):
        nxt = []
        for i, j in ring:
            for q in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if q not in far and 0 <= q[0] < N and 0 <= q[1] < N:
                    far[q] = step * c
                    nxt.append(q)
        ring = nxt

    def seen(p, reach=130.0):
        for x, y, _z, vx, vy, _d, half in eyes:
            dx, dy = p[0] - x, p[1] - y
            if math.hypot(dx, dy) < reach and abs(math.atan2(dx * vy - dy * vx, dx * vx + dy * vy)) < half:
                return True
        return False
    tall = [(m, m.get_bounding_box().max.z - m.get_bounding_box().min.z, m.get_bounding_box().min.z) for a_, tn in GRASS.items() for m in veg(a_, tn) if not any(w in m.get_name().lower() for w in GRASS_SKIP)]
    # v1.81: a third kind of shrub with another leaf and green, so that not every group looks alike
    other = [(m, m.get_bounding_box().max.z - m.get_bounding_box().min.z, m.get_bounding_box().min.z) for a_, v in SHRUBS.items() for m in veg(a_, (v[0][0] * 1.25, v[0][1] * 1.05, v[0][2] * 0.7))]
    mow = lambda x, y: J["lo"][0] - 3 < x < J["hi"][0] + 3 and J["lo"][1] - 3 < y < J["hi"][1] + 3
    ng = nm = 0
    for i, j in cells:
        x, y = gr.x0 + (i + 0.5) * c, gr.y0 + (j + 0.5) * c
        dw, vis = far.get((i, j), 99.0), seen((x, y))
        thr = (0.34 if dw < 14 else 0.41 if dw < 35 else 0.47) + (0.0 if vis else 0.10)
        g = 0.65 * vn(x, y, 9.0, 1) + 0.35 * vn(x, y, 3.5, 2)
        if g < thr and vis and not INSIDE and free(i, j) and not mow(x, y):      # v1.81: no bare lawn between the groups: long grass, ground plants, single bushes
            f_, k = vn(x, y, 6.0, 13), c * c
            for R, share, h0, h1, what in ((tall, 2.0 * f_ + 2.0, 0.30, 0.65, u"meadow grass clumps 0.30 - 0.65 m"), (low, 1.3 * (1.0 - f_), 0.25, 0.5, u"ground plants 0.25 - 0.5 m"),
                                           (small, 0.22, 0.4, 0.9, u"low bushes 0.5 - 1.0 m (rosemary)"), (other, 0.05, 0.5, 1.2, u"other shrubs 0.5 - 1.3 m")):
                for _ in range(int(share * k + rnd.random())):
                    one(R, (x + rnd.uniform(-0.6, 0.6) * c, y + rnd.uniform(-0.6, 0.6) * c), rnd.uniform(h0, h1), what)
            nm += 1
            continue
        if g < thr or not free(i, j):
            continue
        if INSIDE:                                          # inside pictures: only what the windows show, else the graphics memory runs full
            if all(math.hypot(x - q["pos"][0], y - q["pos"][1]) > 70 or (x - q["pos"][0]) * (q["to"][0] - q["pos"][0]) + (y - q["pos"][1]) * (q["to"][1] - q["pos"][1]) < 0 for q in INSIDE):
                continue
            vis = False
        ng += 1
        core, kind, k = min(1.0, (g - thr) / 0.15), vn(x, y, 14.0, 3), c * c * (1.0 if vis else 0.33)
        near = lambda: (x + rnd.uniform(-0.6, 0.6) * c, y + rnd.uniform(-0.6, 0.6) * c)
        rows = [(tall, 2.5 if dw < 16 else 1.0, 0.35, 0.75, u"tall grass clumps 0.35 - 0.75 m"),
                (low, 2.0 if vis else 0.0, 0.25, 0.5, u"ground plants 0.25 - 0.5 m"),
                (small, 1.3 if kind < 0.5 else 0.5, 0.5, 1.0, u"low bushes 0.5 - 1.0 m (rosemary)"),
                (medium, (0.10 if kind < 0.5 else 0.30) * core, 1.0, 1.9, u"bushes 1.0 - 2.6 m (chaste tree)"),
                (big, (0.02 if kind < 0.5 else 0.10) * core if dw > 6 else 0.0, 1.6, 2.6, u"bushes 1.0 - 2.6 m (chaste tree)"),
                (tam, 0.008 * core if 2 < dw < 25 else 0.0, 3.0, 4.5, u"tamarisk 3.0 - 4.5 m")]
        if 0.36 < vn(x, y, 11.0, 4) < 0.52 and other and not INSIDE:       # groups of the third kind in place of the bush groups
            rows[2:5] = [(other, 0.9, 0.5, 1.3, u"other shrubs 0.5 - 1.3 m")]
        if INSIDE:
            rows = [q for q in rows if q[0] is not big and q[0] is not tam]
        for R, share, h0, h1, what in rows:
            for _ in range(int(share * k + rnd.random())):
                p = near()
                if what[0] == "t" and R is tam and (cap(p, gr.at(p)[0] or 0.0) < 3.0 or dist(p) < 5 or any(math.hypot(p[0] - a[0], p[1] - a[1]) < 5 for a in spots)):
                    continue
                one(R, p, rnd.uniform(h0, h1) * (0.7 + 0.3 * core), what)      # lower at the rim of a group
    log(u"open lawn in the pictures filled with meadow: %.0f m2" % (nm * c * c))
    new, few = [], 0                                         # v1.81: a few more trees where the site has none; before the building only in the outer thirds of the picture, 4 at most
    W3 = int(3.0 / c)
    for i, j in cells if not INSIDE else []:
        x, y = gr.x0 + (i + 0.5) * c, gr.y0 + (j + 0.5) * c
        if len(new) >= 18:
            break
        if not seen((x, y), 160.0) or dist((x, y)) < 8 or any(math.hypot(x - q[0], y - q[1]) < 11 for q in spots) or any(math.hypot(x - q[0], y - q[1]) < 20 for q in eyes):
            continue
        if not all(is_(green, i + a, j + b) and (i + a, j + b) not in wall for a in (-W3, 0, W3) for b in (-W3, 0, W3)):
            continue
        z = gr.at((x, y))[0]
        if z is None:
            continue
        hold = cap((x, y), z) < 6.0
        if hold:
            mid = False
            for ex, ey, _z, vx, vy, _d, half in eyes:
                a = abs(math.atan2((x - ex) * vy - (y - ey) * vx, (x - ex) * vx + (y - ey) * vy))
                mid = mid or a < 0.45 * half
            if mid or few >= 4:
                continue
            few += 1
        s_ = "tamarisk" if far.get((i, j), 99.0) < 10 and aras("tamarisk") else rnd.choice(("olive", "olive", "ash", "plane"))
        h = rnd.uniform(3.5, 5.0) if s_ == "tamarisk" else rnd.uniform(4.5, 6.5) if s_ == "olive" or hold else rnd.uniform(7.0, 11.0)
        if s_ == "tamarisk":
            m, hm, lo = rnd.choice(aras("tamarisk"))
        else:
            m = rnd.choice(veg(SPECIES[s_], LEAF_TINT))
            b_ = m.get_bounding_box()
            hm, lo = b_.max.z - b_.min.z, b_.min.z
        put(m, (x, y), h * 100 / hm, -lo * h * 100 / hm - 8.0, z, 1.0, rnd.uniform(0, 360), rnd.randrange(3))
        spots.append((x, y))
        new.append(s_)
    log(u"added trees %s (additions, not in Archicad): %d: %s; %d of them before the building, in the outer thirds of the picture" % (key, len(new), u", ".join(u"%d %s" % (new.count(q), q) for q in sorted(set(new))) or u"none", few))
    E = {}
    for i in range(N):
        for j in range(N):
            if is_(wet, i, j) and not all(is_(wet, i + a, j + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                w_ = int(3.0 / c)
                for a in range(-w_, w_ + 1):
                    for b in range(-w_, w_ + 1):
                        d_ = math.hypot(a, b) * c
                        if 0 < d_ <= 3.0 and (i + a, j + b) not in wall and is_(bank, i + a, j + b) and gr.z[i + a][j + b] < gr.z[i][j] + 1.2:
                            E[(i + a, j + b)] = min(d_, E.get((i + a, j + b), 9.0))
    nr = 0
    S = []                                                  # v1.80: stones at the water line
    for i, j in sorted(E) if reed else []:
        x, y = gr.x0 + (i + 0.5) * c, gr.y0 + (j + 0.5) * c
        vis = seen((x, y))
        if vis and E[(i, j)] < 1.2 and rnd.random() < 0.02 * (0.3 + 1.4 * vn(x, y, 5.0, 8)):
            z, w = gr.at((x, y))[0], 0.18 + 0.9 * rnd.random() ** 3
            if z is not None and all(math.hypot(x - e[0], y - e[1]) > 3 for e in eyes):
                S.append(unreal.Transform(unreal.Vector(x * 100, -y * 100, (z + 0.05 * w) * 100), unreal.Rotator(roll=rnd.uniform(-12, 12), pitch=rnd.uniform(-12, 12), yaw=rnd.uniform(0, 360)), unreal.Vector(w, w * rnd.uniform(0.6, 0.9), w * rnd.uniform(0.4, 0.65))))
        thick = min(1.0, 2.2 * (0.7 * vn(x, y, 7.0, 7) + 0.3 * vn(x, y, 2.0, 9)) - 0.38) - 0.20 * E[(i, j)]      # a belt along the whole bank, thinner inland, with a few gaps
        for _ in range(rnd.randint(4, 9) if rnd.random() < thick * (1.0 if vis else 0.35) else 0):
            p = (gr.x0 + (i + rnd.random()) * c, gr.y0 + (j + rnd.random()) * c)
            z = gr.at(p)[0]
            if z is None or cap(p, z) <= 0.0:
                continue
            m, hm, lo = rnd.choice(reed)
            h = rnd.uniform(0.7, 2.4) * min(1.0, 0.6 + 0.6 * thick)
            if any(math.hypot(p[0] - e[0], p[1] - e[1]) < 26 for e in eyes):
                h = rnd.uniform(0.35, 1.0)                   # low reeds before the camera: the stream stays visible
            put(m, p, h * 100.0 / hm, -lo * h * 100.0 / hm, z, 1.0, rnd.uniform(0, 360))
            nr += 1
    if S:
        scatter(EAL.load_asset("/Engine/BasicShapes/Sphere"), S, "BGA_stones").get_component_by_class(unreal.InstancedStaticMeshComponent).set_material(0, mat("rock"))
    log(u"added stones at the water line %s: %d, 0.18 - 1.08 m (addition)" % (key, len(S)))
    log(u"added planting %s (not in Archicad, places and numbers are drawing choices): %.0f m2 of dense groups on %.0f m2 of green: %s; %d reed stems along the water" % (
        key, ng * c * c, len(cells) * c * c, u", ".join(u"%d %s" % (v, k) for k, v in sorted(cnt.items())) or u"none", nr))
    if not cnt or not nr:
        log(u"FLAG added planting %s: %d plants, %d reeds" % (key, sum(cnt.values()), nr))


GRD = [None]


def site_plants(key, T, put, rnd, spots):
    """v1.54: trees, shrubs and reeds of the Archicad site at their places and heights -> (trees, others)"""
    D = json.load(open(os.path.join(IFC_DIR, SITE_OF.get(key, key) + "_site.json"), encoding="utf-8"))
    hgt = lambda m: max(m.get_bounding_box().max.z - m.get_bounding_box().min.z, 1.0)
    B = [m for a, v in SHRUBS.items() for m in veg(a, v[0])]
    R = [m for a, tn in GRASS.items() for m in veg(a, tn) if not any(w in m.get_name().lower() for w in GRASS_SKIP)]
    nt = no = 0
    kinds = {}

    def gr_name(p):
        g = GRD[0]
        i, j = int((p[0] - g.x0) / g.c), int((p[1] - g.y0) / g.c)
        return g.names[g.k[i][j]] if 0 <= i < g.n and 0 <= j < g.n and g.k[i][j] >= 0 else ""
    for q in D["plants"]:
        l, h, p = q["lib"].lower(), q["size"][2], q["at"]
        rnd = random.Random(int(round(p[0] * 100)) * 100003 + int(round(p[1] * 100)))      # v1.54: from the place only: the same tree in every picture
        if "reed" in l or "saz" in l:                       # a clump of tall blades on the footprint of the reed object
            RR = [w[0] for w in aras("reed")]                 # v1.73: real reed models instead of long grass blades
            for _ in range(12 if RR else 26):
                m = rnd.choice(RR or R)
                e = (p[0] + rnd.uniform(-.5, .5) * max(q["size"][0], .5), p[1] + rnd.uniform(-.5, .5) * max(q["size"][1], .5))
                put(m, e, rnd.uniform(0.7, 1.05) * h * 100 / hgt(m), 0.0, q["z"], yaw=rnd.uniform(0, 360))
            no += 1
        elif "tree" in l or "pine" in l:
            wet = any("water" in str(gr_name((p[0] + a_ * math.cos(b_ * 0.785), p[1] + a_ * math.sin(b_ * 0.785)))).lower() for a_ in (2, 5, 8, 12) for b_ in range(8))
            if "pine" in l:                                 # v1.79: the file names no species but this one; the rest by place and height, in the proportions of the planting list
                s_ = "pine"
            elif wet:
                s_ = "tamarisk" if h < 7 else rnd.choices(("willow", "ash", "plane"), (16, 31, 28))[0]
            else:
                s_ = "olive" if h < 7 else rnd.choices(("pine", "ash", "plane"), (105, 62, 57))[0]
            kinds[s_] = kinds.get(s_, 0) + 1
            if s_ == "tamarisk" and aras("tamarisk"):
                m, hm, lo = rnd.choice(aras("tamarisk"))
                put(m, p, h * 100 / hm, -lo * h * 100 / hm - 5.0, q["z"], 1.0, rnd.uniform(0, 360))
                spots.append(tuple(p))
                nt += 1
                continue
            m = rnd.choice([m_ for m_ in veg(SPECIES[s_], LEAF_TINT) if m_ in T] or T)
            tn_ = rnd.randrange(3)                            # v1.81: three leaf tones
            bb, sc = m.get_bounding_box(), h * 100 / hgt(m)
            wide = max(bb.max.x - bb.min.x, bb.max.y - bb.min.y) * sc / 100
            put(m, p, sc, -10.0, q["z"], max(0.85, min(1.0, 1.15 * max(q["size"][:2]) / max(wide, 0.1))), rnd.uniform(0, 360), tn_)      # crown as wide as in Archicad, v1.79: never under 85 % of the natural width (the file draws 15 m trees 4 m wide)
            spots.append(tuple(p))
            nt += 1
        elif B:
            m = rnd.choice(B)
            put(m, p, h * 100 / hgt(m), 0.0, q["z"], yaw=rnd.uniform(0, 360))
            no += 1
    log(u"trees %s by species (choice of this script by place and height; the file names none but the pine): %s" % (key, u", ".join(u"%d %s = model %s" % (v, k, SPECIES[k]) for k, v in sorted(kinds.items()))))
    return nt, no


SUN = {"az": 0.0}                                          # azimuth of the sun in the picture (rad from north), set by sky()


def surroundings(J, cams, key):
    """lawn plane, tufts in the exterior views, trees behind and beside the building (metres -> cm; UE y = -north)"""
    rnd = random.Random(7 + sum(map(ord, FRAME_OF.get(key, key))))
    gz = J["ground_z"] * 100
    pave = J["pave"]
    out = lambda p: not any(inside(p, r) for r in pave)
    gr = GRD[0] = Ground(key) if CFG.get("site") else None  # v1.54: the real ground
    cf = os.path.join(IFC_DIR, key + "_court.json")
    COURT[:] = json.load(open(cf, encoding="utf-8"))["plants"] if gr and not INSIDE and os.path.isfile(cf) else []
    dist = lambda p: 0.0 if not out(p) else min(edge(p, r) for r in pave)
    cx, cy = (J["lo"][0] + J["hi"][0]) / 2, (J["lo"][1] + J["hi"][1]) / 2
    pl = EAS.spawn_actor_from_object(EAL.load_asset("/Engine/BasicShapes/Plane"), unreal.Vector(cx * 100, -cy * 100, gz - 4 if not gr else min(CFG["site_lo"] * 100, gz) - 60))
    pl.set_actor_scale3d(unreal.Vector(3000, 3000, 1))
    pl.set_editor_property("tags", [unreal.Name("BGA_env")])
    pl.get_component_by_class(unreal.StaticMeshComponent).set_material(0, mat("ground" if gr else "lawn"))
    Q = []                                                  # exterior cameras: place, unit direction, half angle of view
    for cam in cams:
        ex, ey = cam["pos"][0], cam["pos"][1]
        vx, vy = cam["to"][0] - ex, cam["to"][1] - ey
        vl = math.hypot(vx, vy)
        Q.append((ex, ey, vx / vl, vy / vl, math.degrees(math.atan(18.0 / cam["lens"]))))

    def seen(q, p):
        dx, dy = p[0] - q[0], p[1] - q[1]
        return abs(math.degrees(math.atan2(dx * q[3] - dy * q[2], dx * q[2] + dy * q[3]))) < q[4] + 6
    cell = {}

    def on_lawn(p):                                         # outside the paving by 12 cm; the slow test only near its edge
        k = (int(p[0] // 1.0), int(p[1] // 1.0))
        if k not in cell:
            c = (k[0] + 0.5, k[1] + 0.5)
            e = min(edge(c, r) for r in pave)
            cell[k] = None if e < 0.9 else out(c)
        if gr and not gr.grass(p):
            return False
        return cell[k] if cell[k] is not None else dist(p) > 0.12

    def in_front(p):                                        # True where a tree would stand before the building or on the camera
        for ex, ey, vx, vy, half in Q:
            if math.hypot(p[0] - ex, p[1] - ey) < 9:
                return True
            a = math.degrees(math.atan2((p[0] - ex) * vy - (p[1] - ey) * vx, (p[0] - ex) * vx + (p[1] - ey) * vy))
            back = max([math.hypot(q[0] - ex, q[1] - ey) for z in pave for q in z if abs(math.degrees(math.atan2(
                (q[0] - ex) * vy - (q[1] - ey) * vx, (q[0] - ex) * vx + (q[1] - ey) * vy)) - a) < 12] or [60.0])
            far = math.hypot(p[0] - ex, p[1] - ey)
            if abs(a) < half + 3 + math.degrees(math.atan(6.0 / far)) and far < back + 8 and all(out((p[0] + (ex - p[0]) * t / 40.0, p[1] + (ey - p[1]) * t / 40.0)) for t in range(41)):
                return True
        return False
    X, OFF = {}, {}

    def put(m, p, s, dz=0.0, z=None, w=1.0, yaw=None, tone=0):     # w = width against height (slim trees)
        if z is None and gr:
            z = gr.at(p)[0]
        if m not in OFF:                                    # v1.54: a model that stands beside its own zero point is brought back to its place
            b = m.get_bounding_box()
            c = ((b.min.x + b.max.x) / 2, (b.min.y + b.max.y) / 2)
            OFF[m] = c if max(abs(c[0]), abs(c[1])) > 0.5 * max(b.max.x - b.min.x, b.max.y - b.min.y) else (0.0, 0.0)
            if OFF[m][0] or OFF[m][1]:
                log(u"  plant model %s stood %.0f, %.0f cm beside its zero point: corrected" % (m.get_name(), c[0], c[1]))
        yaw = rnd.uniform(0, 360) if yaw is None else yaw
        a, (ox, oy) = math.radians(yaw), OFF[m]
        X.setdefault((m, tone), []).append(unreal.Transform(unreal.Vector(p[0] * 100 - (ox * math.cos(a) - oy * math.sin(a)) * s * w, -p[1] * 100 - (ox * math.sin(a) + oy * math.cos(a)) * s * w,
                                                                  (gz if z is None else z * 100) - 3 + dz), unreal.Rotator(roll=0, pitch=0, yaw=yaw), unreal.Vector(s * w, s * w, s)))
    G = [m for a, tn in GRASS.items() for m in veg(a, tn) if not any(w in m.get_name().lower() for w in GRASS_SKIP)]
    ng = 0
    dens = lambda r: min(420.0, 420.0 * (7.0 / max(r, 7.0)) ** 1.65)   # full lawn (memory is saved elsewhere, see README_render_route.txt)     # blades tufts per m2, thinning with distance
    for q0 in Q if CFG.get("side") != "in" else []:            # v1.53: no tufts for the inside pictures (graphics memory)
        if not G:
            break
        ex, ey, vx, vy, half = q0
        for r0, r1 in ((1.0, 7.0), (7.0, 12.0), (12.0, 20.0), (20.0, 34.0), (34.0, 58.0), (58.0, 95.0), (95.0, 140.0)):
            sec = math.radians(2 * half + 12) / 2 * (r1 * r1 - r0 * r0)
            for _ in range(int(sec * dens(r0))):
                r = math.sqrt(rnd.uniform(r0 * r0, r1 * r1))
                a = math.radians(rnd.uniform(-half - 6, half + 6))
                p = (ex + r * (vx * math.cos(a) + vy * math.sin(a)), ey + r * (vy * math.cos(a) - vx * math.sin(a)))
                if rnd.random() * dens(r0) > dens(r) or not on_lawn(p):
                    continue
                if any(q is not q0 and seen(q, p) and math.hypot(p[0] - q[0], p[1] - q[1]) < r for q in Q):
                    continue                                # the nearer camera already plants this spot
                m = rnd.choice(G)
                bb = m.get_bounding_box()
                put(m, p, rnd.uniform(0.7, 1.3) * GRASS_CM * meadow(p, J, r) * (1.0 + min(r, 60.0) / 60.0) / max(bb.max.z - bb.min.z, 1.0))
                ng += 1
    T = [m for a in TREE_IDS for m in veg(a, LEAF_TINT)]
    nt, spots, ns_ = 0, [], 0
    if gr:                                                   # v1.54: the planting of the Archicad site, place by place
        nt, ns_ = site_plants(key, T, put, rnd, spots)
    else:
        spots = shade_trees(J, cams, T, put, rnd, dist)      # v1.53: first the trees that throw the shadows
    H = {m: m.get_bounding_box().max.z - m.get_bounding_box().min.z for m in T}
    nb = beds(J, Q, put, rnd, out, dist)
    if EXTRA_PLANTS:
        nb += EXTRA_PLANTS(J, Q, put, rnd, out, dist)
    if gr:
        greens(key, J, cams, put, gr, spots, dist)
        if COURT:
            court_plants(key, put, gr)
    tries = 0
    lo, hi = J["lo"], J["hi"]
    while T and nt < 200 and tries < 25000 and not gr:
        tries += 1
        near = nt < 70 and tries < 9000                     # first a group 6-17 m from the paving, so the building stands among trees
        a, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(0, 1) ** 0.6 * 160
        p = (cx + r * math.cos(a), cy + r * math.sin(a))
        if near:
            p = (rnd.uniform(lo[0] - 20, hi[0] + 20), rnd.uniform(lo[1] - 20, hi[1] + 20))
        d = dist(p)
        if d < (6.0 if near else 5.5) or (near and d > 17):
            continue
        if in_front(p) or KEEP_FREE(p):                     # in the picture: only behind the building
            continue
        if any(math.hypot(p[0] - s[0], p[1] - s[1]) < 5.0 for s in spots):
            continue
        m = rnd.choice(T)
        s = rnd.uniform(700, 1250) / max(H[m], 1.0)
        put(m, p, s, -25.0)
        spots.append(p)
        nt += 1
    ng2, L = 0, LOOKS[CFG["look"]]
    if L["garden"]:                                         # drawing choice: a warm light at the foot of the trees nearest to the building
        for p in sorted((p for p in spots if any(seen(q, p) for q in Q)), key=dist)[:16]:
            a = math.atan2(cy - p[1], cx - p[0])             # on the side of the building, aimed up into the crown
            c = spawn(unreal.SpotLight, ((p[0] + 1.3 * math.cos(a)) * 100, -(p[1] + 1.3 * math.sin(a)) * 100, gz + 15),
                      unreal.Rotator(pitch=80, yaw=math.degrees(a), roll=0), "BGA_env").get_component_by_class(unreal.SpotLightComponent)
            c.set_mobility(unreal.ComponentMobility.MOVABLE)
            ssp(c, intensity_units=unreal.LightUnits.LUMENS, intensity=L["garden"], use_temperature=True, temperature=3000.0,
                inner_cone_angle=25.0, outer_cone_angle=60.0, attenuation_radius=1800.0, source_radius=5.0)
            ng2 += 1
    nf, rnd = 0, random.Random(11 + sum(map(ord, FRAME_OF.get(key, key))))      # v1.54: the far trees do not change with the cameras
    while T and nf < 300:                                   # far tree line, 170-420 m out, denser with distance
        a, q = rnd.uniform(0, 2 * math.pi), rnd.uniform(170, 420)
        m = rnd.choice(T)
        if gr and not gr.grass((cx + q * math.cos(a), cy + q * math.sin(a))):      # v1.54: not in the river or on a road
            nf += 1
            continue
        put(m, (cx + q * math.cos(a), cy + q * math.sin(a)), rnd.uniform(800, 1500) / max(H[m], 1.0), -40.0, yaw=rnd.uniform(0, 360))
        nf += 1
    for (m, tone), xf in X.items():
        a = scatter(m, xf, "BGA_%s_%d" % (m.get_name(), tone))
        if tone:
            c = a.get_component_by_class(unreal.InstancedStaticMeshComponent)
            for i in range(c.get_num_materials()):
                c.set_material(i, toned(m.get_material(i), tone))
    if gr:
        log(u"site %s: %d trees and %d shrubs / reeds at their Archicad places (drawn as Poly Haven plants); added by this script: grass blades, %d low foreground plants, a far tree line" % (key, nt, ns_, nb))
    log(u"surroundings %s: lawn, %d grass tufts, %d trees near + %d far (none before the building), %d garden lights, %d shrubs and ground plants" % (key, ng, nt, nf, ng2, nb))
    if (not ng and CFG.get("side") != "in") or not nt:
        log(u"FLAG surroundings %s: grass %d, trees %d" % (key, ng, nt))


# ---- cameras + render
indoor = lambda v: v.startswith("I")                        # v1.54: I1, I2 = inside, the rest outside


def camera(key, view, v, W, H, ev):
    p = v["pos"]
    a = unreal.Vector(p[0] * 100, -p[1] * 100, p[2] * 100)
    yaw = math.degrees(math.atan2(-(v["to"][1] - p[1]), v["to"][0] - p[0]))
    cam = spawn(unreal.CineCameraActor, (a.x, a.y, a.z), unreal.Rotator(roll=0, pitch=0, yaw=yaw), "BGA_cam")
    cam.set_actor_label("BGA_%s_%s" % (key, view))
    cc = cam.get_cine_camera_component()
    fb = cc.get_editor_property("filmback")
    sp(fb, sensor_width=36.0, sensor_height=36.0 * H / W)
    if v.get("shift"):
        ssp(fb, sensor_vertical_offset=36.0 * H / W * v["shift"])
    if v.get("crop"):                                       # v1.90: the same view, only a part of it
        x0, y0, s = v["crop"]
        sp(fb, sensor_width=36.0 * s, sensor_height=36.0 * H / W * s)
        ssp(fb, sensor_horizontal_offset=36.0 * (x0 + s / 2 - 0.5), sensor_vertical_offset=36.0 * H / W * (v.get("shift", 0) + 0.5 - y0 - s / 2))
    N = v.get("fstop", 8.0)                                 # v1.51: aperture per camera; the shutter below keeps the exposure
    sp(cc, filmback=fb, current_focal_length=v["lens"], current_aperture=N)
    fs = cc.get_editor_property("focus_settings")
    if v.get("focus"):                                      # v1.51: focus distance in metres -> things nearer and further go soft
        sp(fs, focus_method=unreal.CameraFocusMethod.MANUAL, manual_focus_distance=v["focus"] * 100.0)
    else:
        sp(fs, focus_method=unreal.CameraFocusMethod.DISABLE)
    sp(cc, focus_settings=fs)
    ps = cc.get_editor_property("post_process_settings")
    for k, q in (("white_temp", LOOKS[CFG["look"]]["wb2" if indoor(view) else "wb"] + PAL["white"]), ("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL), ("auto_exposure_apply_physical_camera_exposure", True),
                 ("camera_iso", 100.0), ("camera_shutter_speed", 2.0 ** ev / (N * N)), ("depth_of_field_fstop", N), ("auto_exposure_bias", 0.0)):
        ps.set_editor_property("override_" + k, True)
        ps.set_editor_property(k, q)
    G = PAL["grade"]
    for k, q in (("color_saturation", unreal.Vector4(1, 1, 1, G[0])), ("color_contrast", unreal.Vector4(1, 1, 1, G[1])), ("color_gain", unreal.Vector4(G[2], G[3], G[4], 1))):
        ps.set_editor_property("override_" + k, True)
        ps.set_editor_property(k, q)
    if v.get("focus"):
        ssp(ps, override_path_tracing_enable_reference_dof=True, path_tracing_enable_reference_dof=True)
    sp(cc, post_process_settings=ps, post_process_blend_weight=1.0)
    log(u"purpose %s %s: %s" % (key, view, v.get("why", "-")))
    log(u"camera %s %s: at %.1f, %.1f, %.2f m towards %.1f, %.1f, %.0f mm, shift %.2f, EV100 %.1f" % (
        (key, view) + tuple(p) + tuple(v["to"]) + (v["lens"], v.get("shift", 0), ev)))
    return cam


def camera_row(key, view, v, J):
    """v1.54: one line of cameras.csv: the viewpoint in the building file's own coordinates and in the survey (to mark it on the plans)"""
    ox, oy, z0 = PLACE[key]
    th, off = math.radians(ROT[key]), J["offset"]

    def sv(q):
        x, y = q[0] + off[0], q[1] + off[1]
        return ox + x * math.cos(th) - y * math.sin(th), oy + x * math.sin(th) + y * math.cos(th)
    a, b = sv(v["pos"]), sv(v["to"])
    eye = v.get("eye")
    return [key, view, v.get("why", "-")] + ["%.2f" % q for q in (v["pos"][0] + off[0], v["pos"][1] + off[1], v["pos"][2], v["to"][0] + off[0], v["to"][1] + off[1], a[0], a[1], v["pos"][2] + z0, b[0], b[1])] + [
        "%.1f" % (math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) % 360), "%.0f" % v["lens"], "%.2f above the ground" % eye if eye else "%.2f above floor 0 of the file" % v["pos"][2],
        J.get("source", "?").replace("\\", "/").split("/")[-1], VERSION, PAL_KEY]


def camera_table(out):
    """cameras.csv beside the pictures; a row of an older run stays unless the same view is rendered again"""
    p = os.path.join(out, "cameras.csv")
    old = []
    if os.path.isfile(p):
        with open(p, encoding="utf-8-sig", newline="") as f:
            old = [q for q in list(csv.reader(f, delimiter=";"))[1:] if len(q) > 1 and (q[0], q[1]) not in [(c[0], c[1]) for c in CAM_ROWS]]
    with open(p, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["building", "view", "purpose", "file x m", "file y m", "file z m", "target file x", "target file y", "survey x", "survey y", "height above sea level m",
                    "target survey x", "target survey y", "bearing deg from survey north (+y), clockwise", "lens mm (36 mm wide sensor)", "eye height m", "model file", "script", "palette"])
        w.writerows(sorted(old + CAM_ROWS))


CAM_ROWS = []
CLOSE_FROM = {"hub": "V3"}                                 # v1.52: V5 stands on the line of this view (hub V1 looks at the shaded north front)


def close_view(v):
    """v1.51: a low, close view on the line of V1: 0.5 m lower, 9 m before the first thing that line hits (60 % of the way when
    V1 stands nearer than that), 35 mm, f/2.8, focused on the hit point (drawing choices)"""
    x, y, z = v["pos"][0], v["pos"][1], v["pos"][2] - 0.5
    d = math.hypot(v["to"][0] - x, v["to"][1] - y)
    ux, uy = (v["to"][0] - x) / d, (v["to"][1] - y) / d
    h = trace((x * 100, -y * 100, z * 100), ((x + ux * 150) * 100, -(y + uy * 150) * 100, z * 100))
    far = math.hypot(h.x / 100 - x, -h.y / 100 - y) if h else d
    if not h:
        log(u"FLAG close view: the line of V1 hits nothing: placed before V1's target instead")
    back = min(9.0, 0.6 * far)
    return {"pos": (x + ux * (far - back), y + uy * (far - back), z), "to": tuple(v["to"]), "lens": 50.0, "shift": 0.2, "focus": back, "fstop": 0.95, "ev": {"day": -0.6}}   # v1.52: f/1.4 (f/2.8 blurs the far background by only about 2 px at 1620 px)


def build(key, look, views):
    """level of one building in one look -> [(view, sequence, level)]"""
    J = json.load(open(os.path.join(IFC_DIR, key + ".rooms.json"), encoding="utf-8"))
    have = import_building(key)
    CFG["site"] = import_site(key)
    bank_walls(key)
    if CFG["site"]:
        g = Ground(key)
        CFG["site_lo"] = min(q for row in g.z for q in row if q > LOW_M)
    for t in ("BGA_rig", "BGA_room", "BGA_cam", "BGA_env"):
        for a in actors(t):
            EAS.destroy_actor(a)
    o, e = unreal.GameplayStatics.get_actor_array_bounds([a for a in have if a.get_components_by_class(unreal.StaticMeshComponent)], False)
    b = [(o.x - e.x) / 100, (o.x + e.x) / 100, -(o.y + e.y) / 100, -(o.y - e.y) / 100, (o.z - e.z) / 100, (o.z + e.z) / 100]
    log(u"building %s in Unreal: x %.1f..%.1f, y %.1f..%.1f, z %.1f..%.1f m (file: x %.1f..%.1f, y %.1f..%.1f, z %.1f..%.1f)" % (
        (key,) + tuple(b) + (J["lo"][0], J["hi"][0], J["lo"][1], J["hi"][1], J["lo"][2], J["hi"][2])))
    if abs(b[5] - J["hi"][2]) > 0.3 or abs(b[1] - J["hi"][0]) > 4:
        log(u"FLAG %s: size or place in Unreal differs from the file" % key)
    CFG["key"] = key
    sky(look, J["ground_z"] * 100)
    post(J["ground_z"] * 100)
    room_lights(J, look, max([CAMS[key][v].get("room", 1.0) for v in views if v in CAMS[key]] or [1.0]))
    C = {k: dict(v) for k, v in CAMS[key].items()}
    for k, v in C.items():
        if "eye" in v:
            z = g.at(v["pos"])[0] if CFG["site"] else None
            if z is None:
                log(u"FLAG camera %s %s: no ground at %s, height from the building's ground" % (key, k, v["pos"]))
            v["pos"] = tuple(v["pos"][:2]) + (round((J["ground_z"] if z is None else z) + v["eye"], 2),)
    if CFG["standins"]:
        furniture(J)
    life(J, key, C)
    people(key, views)
    if CFG["site"]:
        lane_edges(key)
    railings(key)
    door_handles(key)
    books(key)
    INSIDE[:] = [C[v] for v in views if indoor(v)] if all(indoor(v) for v in views) else []
    surroundings(J, [c for v, c in C.items() if not indoor(v)], key)
    W, H = CFG["px"], CFG.get("py") or int(round(CFG["px"] * 9 / 16.0))
    out = []
    for v in views:
        if CFG["pick"] and key + ":" + v not in CFG["pick"]:
            continue
        if v in C:
            ev = LOOKS[look]["ev2" if indoor(v) else "ev1"] + C[v].get("ev", {}).get(look, 0.0)
            out.append((key, v, make_seq("S_%s_%s" % (key, v), camera(key, v, C[v], W, H, ev)), GP + "/B_" + key))
            CAM_ROWS.append(camera_row(key, v, C[v], J))
        else:
            log(u"FLAG %s: no camera %s in CAMS" % (key, v))
    LES.save_current_level()
    return out


ENGINE = tuple(int(q) for q in re.findall(r"\d+", unreal.SystemLibrary.get_engine_version())[:2])      # v1.93
NANITE_MODE = 0 if ENGINE >= (5, 9) else 1


def nanite_check():
    """v1.93: with mode 0 a Nanite mesh would be traced as its reduced stand-in: switch it off wherever it is still on in the open level"""
    seen, on, still = set(), [], []
    for a in EAS.get_all_level_actors():
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            sm = c.get_editor_property("static_mesh")
            if sm and sm.get_path_name() not in seen:
                seen.add(sm.get_path_name())
                if nanite_off(sm):
                    on.append(sm.get_name())
                if sm.get_editor_property("nanite_settings").get_editor_property("enabled"):
                    still.append(sm.get_name())
    log(u"Unreal %d.%d: r.RayTracing.Nanite.Mode %d; %d meshes in the level, Nanite was still on for %d, now off%s" % (ENGINE + (NANITE_MODE, len(seen), len(on), u": " + u", ".join(sorted(on))[:200] if on else u"")))
    if still:
        log(u"FLAG Nanite could not be switched off: %s" % u", ".join(sorted(still))[:260])


def render(jobs, look, t0):
    if NANITE_MODE == 0:
        for lv_ in sorted(set(q[3] for q in jobs)):
            if world().get_path_name().split(".")[0] != lv_:
                LES.load_level(lv_)
            nanite_check()
            LES.save_current_level()
    out = CFG["out"] or os.path.join(OUT_DIR, "overnight", VERSION.replace(".", "_") + "_" + look)
    os.makedirs(out, exist_ok=True)
    W, H = CFG["px"], CFG.get("py") or int(round(CFG["px"] * 9 / 16.0))
    MQ = unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
    q = MQ.get_queue()
    q.delete_all_jobs()
    tmp = os.path.join(UEC, "mrq")
    for key, v, seq, lv in jobs:
        j = q.allocate_new_job(unreal.MoviePipelineExecutorJob)
        sp(j, job_name="%s_%s" % (key, v), sequence=unreal.SoftObjectPath(seq.get_path_name()),
           map=unreal.SoftObjectPath(lv + "." + lv.split("/")[-1]))
        cf = j.get_configuration()
        own = CAMS[key][v]                                  # v1.90
        part = own["crop"][2] if own.get("crop") else 1.0
        o = cf.find_or_add_setting_by_class(unreal.MoviePipelineOutputSetting)
        sp(o, output_directory=unreal.DirectoryPath(tmp), file_name_format="{sequence_name}.{frame_number}",
           output_resolution=unreal.IntPoint(int(round(W * part)), int(round(H * part))), override_existing_output=True)
        cf.find_or_add_setting_by_class(unreal.MoviePipelineDeferredPass_PathTracer)
        cf.find_or_add_setting_by_class(unreal.MoviePipelineImageSequenceOutput_PNG)
        aa = cf.find_or_add_setting_by_class(unreal.MoviePipelineAntiAliasingSetting)
        ssp(aa, override_anti_aliasing=True, anti_aliasing_method=unreal.AntiAliasingMethod.AAM_NONE, spatial_sample_count=own.get("spp", CFG["spp"]),
            temporal_sample_count=1, engine_warm_up_count=32, render_warm_up_count=32)
        if CFG.get("tiles", 1) > 1:                         # v1.90
            hr = cf.find_or_add_setting_by_class(unreal.MoviePipelineHighResSetting)
            sp(hr, tile_count=CFG["tiles"], overlap_ratio=CFG.get("overlap", 0.1))
            log(u"tiles %s %s: %s x %s, overlap %s" % (key, v, hr.get_editor_property("tile_count"), hr.get_editor_property("tile_count"), hr.get_editor_property("overlap_ratio")))
        cv = cf.find_or_add_setting_by_class(unreal.MoviePipelineConsoleVariableSetting)
        for k_, v_ in (("r.MotionBlurQuality", 0), ("r.ScreenPercentage", 100), ("r.RayTracing.Nanite.Mode", NANITE_MODE),
                       ("r.RayTracing.Culling", 0), ("r.PathTracing.MISMode", 2), ("r.PathTracing.VisibleLights", 1 if CFG.get("strips") else 0), ("r.PathTracing.DispatchSize", 512), ("NNEDenoiser.Asset", 3)) + tuple(CFG.get("cvars", ())) + tuple(own.get("cvars", ())):
            cv.add_or_update_console_variable(k_, v_)
    try:
        LES.editor_set_viewport_realtime(False)             # the editor window must not take graphics memory from the render
    except Exception as ex:
        log(u"viewport stays live (%s)" % str(ex)[:80])
    unreal.SystemLibrary.execute_console_command(world(), "Editor.AsyncAssetCompilationFinishAll")      # v1.54: no texture or mesh still being built when the render starts
    unreal.SystemLibrary.execute_console_command(world(), "r.Streaming.PoolSize 3000")      # MB for textures: all scans at full size
    unreal.SystemLibrary.collect_garbage()
    try:
        models_in_scene()
    except Exception as ex:
        log(u"FLAG list of models: %s" % str(ex)[:160])
    log(u"queue: %d views, path tracer, %d samples, %d x %d px, %.0f s to set up" % (len(jobs), CFG["spp"], W, H, time.time() - t0))
    flush()

    def done(ex_, ok):
        camera_table(out)
        for key, v, seq, lv in jobs:
            fs = sorted(glob.glob(os.path.join(tmp, "S_%s_%s.*.png" % (key, v))), key=os.path.getmtime)
            if not fs or os.path.getmtime(fs[-1]) < t0:
                log(u"FLAG %s %s: no picture written" % (key, v))
                continue
            dst = os.path.join(out, "%s_%s.png" % (key, v))
            shutil.copy2(fs[-1], dst)
            log(u"render %s %s -> %s" % (key, v, dst))
        if PASSES:                                          # v1.53: the next pass starts when this render has fully closed
            log(u"pass ended (%s): %.1f min; %d passes left" % ("ok" if ok else "FLAG the queue reported a failure", (time.time() - t0) / 60, len(PASSES)))
            flush()
            shutil.copy2(LOG_FILE, os.path.join(out, "log.txt"))
            later(next_pass)
            return
        unreal._bga_busy = False
        log(u"done (%s): %.1f min" % ("ok" if ok else "FLAG the queue reported a failure", (time.time() - t0) / 60))
        flush()
        shutil.copy2(LOG_FILE, os.path.join(out, "log.txt"))
    global _EXECUTOR
    _EXECUTOR = MQ.render_queue_with_executor(unreal.MoviePipelinePIEExecutor)
    _EXECUTOR.on_executor_finished_delegate.add_callable_unique(done)


_EXECUTOR = None


PASSES = []


def later(f, wait=6.0):
    """run f once, some seconds after the render window has closed"""
    st = {"t": time.time()}

    def tick(_dt):
        if unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem).is_rendering():
            st["t"] = time.time()
        elif time.time() - st["t"] > wait:
            unreal.unregister_slate_post_tick_callback(st["h"])
            guarded(f)
    st["h"] = unreal.register_slate_post_tick_callback(tick)


def next_pass():
    t0 = time.time()
    while PASSES:
        key, side, views = PASSES.pop(0)
        CFG["side"] = side
        log(u"---- pass %s, %s: %s" % (key, "outside" if side == "out" else "inside", u", ".join(views)))
        jobs = build(key, CFG["look"], views)
        if jobs:
            return render(jobs, CFG["look"], t0)
    raise RuntimeError(u"nothing to render")


def guarded(f):
    try:
        f()
    except Exception as ex:
        unreal._bga_busy = False
        log(u"FLAG stopped: %s: %s" % (type(ex).__name__, ex))
        flush()
        raise


def main():
    """v1.94: after an error the dev watcher is told that nothing runs any more (before, Unreal stayed open for ever)"""
    try:
        _main()
    except Exception:
        unreal._bga_busy = False
        raise


def _main():
    del LOG[:]
    del PASSES[:]
    del CAM_ROWS[:]
    LAMP.update(LOOKS[CFG["look"]].get("lamp", {}))          # v1.60: lamps of the look
    unreal._bga_busy = True                                  # the dev watcher waits for the last pass
    log(u"UE %s, Python script %s, look %s, palette %s, stand-in furniture %s" % (unreal.SystemLibrary.get_engine_version(), VERSION, CFG["look"], PAL_KEY, "on" if CFG["standins"] else "off (Archicad furniture)"))
    if unreal.SystemLibrary.get_console_variable_int_value("r.RayTracing") != 1:
        raise RuntimeError(u"ray tracing is off in this project: the path tracer cannot run")
    for key in CFG["only"]:
        if not os.path.isfile(os.path.join(IFC_DIR, key + ".glb")) or key not in CAMS:
            log(u"FLAG building %s: no %s.glb in %s or no camera row: left out" % (key, key, IFC_DIR))
            continue
        vs = [v for v in CFG["views"] if not CFG["pick"] or key + ":" + v in CFG["pick"]]
        for side, w in (("out", [v for v in vs if not indoor(v)]), ("in", [v for v in vs if indoor(v)])):
            if w:
                PASSES.append((key, side, w))
    next_pass()


if __name__ == "__main__" and not os.environ.get("BGA_NORUN"):
    guarded(main)
