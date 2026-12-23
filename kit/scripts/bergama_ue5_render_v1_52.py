# -*- coding: utf-8 -*-
"""Bergama Group 6: UE5 RENDER v1.52 (23 Dec 2026): two exteriors V1, V3 + two interiors V2, V4 + one close exterior V5 per building.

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
Settings by environment: BGA_LOOK = blue | sun | day; BGA_ONLY = begum,hub,n6; BGA_VIEWS = V1,V2,V3,V4,V5 (V2, V4 = inside, the rest outside); BGA_SPP; BGA_PX (width).
Reads   cached/bergama_ue5/ifc/<key>.glb + <key>.rooms.json, cached/bergama_ue5/textures, plants_polyhaven, hdri
Writes  output/bergama_ue5/overnight/<version>_<look>/<key>_<view>.png, logs/bergama_ue5_log.txt
Works when the log ends with "done (ok)" and 0 FLAG lines.
"""
import os, json, math, glob, time, shutil, datetime, urllib.request, random, re
import unreal

VERSION = "v1.52"
ROOT = os.path.join(os.path.expanduser("~"), "Downloads", "Bergama")
UEC = os.path.join(ROOT, "cached", "bergama_ue5")
TEX_DIR, VEG_DIR, HDR_DIR, IFC_DIR = (os.path.join(UEC, x) for x in ("textures", "plants_polyhaven", "hdri", "ifc"))
OUT_DIR = os.path.join(ROOT, "output", "bergama_ue5")
LOG_FILE = os.path.join(ROOT, "logs", "bergama_ue5_log.txt")
PH_API = "https://api.polyhaven.com"
GP = "/Game/Bergama/V146"                                  # asset folder of this script
SEQ_DIR = GP + "/Seq"
SITE_LAT, SITE_LON, TZ_H = 39.11952, 27.18381, 3.0          # Data/selinus_board_data.py line 1440; Turkey UTC+3
DATE = (2026, 6, 21)                                        # replaced per look (LOOKS "date")
env = lambda k, d: (os.environ.get(k) or d).strip()
CFG = {"look": env("BGA_LOOK", "blue"), "only": [k for k in env("BGA_ONLY", "begum,hub,n6").split(",") if k],
       "views": [k for k in env("BGA_VIEWS", "V1,V2,V3,V4,V5").split(",") if k], "spp": int(env("BGA_SPP", "512")),
       "px": int(env("BGA_PX", "2160")), "rebuild": True, "out": None, "pick": [k for k in env("BGA_PICK", "").split(",") if k]}   # v1.52: BGA_PICK = hub:V3,begum:V5 renders only these

# ---- drawing choices: the two looks (change here)
LOOKS = {
    # hdri, sun elevation (deg) used for the azimuth, illuminance the sky is scaled to (lux on flat ground),
    # exposure V1 / V2 (EV100, higher = darker), white balance V1 / V2 K, room light level (lux aimed at on the floor) and
    # colour (K), day of the year for the sun azimuth (June: sun sets behind the buildings; November: it lights the south fronts)
    "blue": {"hdri": "qwantani_dusk_2_puresky", "elev": -4.0, "lux": 40.0, "ev1": 5.6, "ev2": 6.25, "wb": 5400.0, "wb2": 3800.0, "room_lux": 260.0, "fill": 2.0, "garden": 900.0, "haze": 0.0,
             "room_k": 3500.0, "date": (2026, 6, 21), "sky_mix": 0.75, "sky_light": (222, 245, 255)},
    "sun": {"hdri": "qwantani_sunset_puresky", "elev": 8.0, "lux": 9000.0, "ev1": 11.6, "ev2": 8.4, "wb": 6200.0, "wb2": 4600.0, "room_lux": 400.0, "fill": 1.0, "garden": 0.0, "haze": 0.0,
            "room_k": 3500.0, "date": (2026, 11, 15), "sky_mix": 0.0, "sky_light": (255, 255, 255)},
    # v1.52: ev1 14.0 -> 12.9 after a test picture (too dark).
    # v1.52: the sun in the sky photo stands 48 deg high, so azimuth is taken for 48 deg on 28 August (south-west), not 35 deg.
    # v1.51: daytime, afternoon sun 35 deg high on 23 September. All numbers are first values (drawing choices), not tuned on a picture.
    # The sky id is NOT checked against Poly Haven from where this was written: if it cannot be fetched, "hdri_else" is used + FLAG.
    "day": {"hdri": "kloofendal_48d_partly_cloudy_puresky", "hdri_else": "qwantani_sunset_puresky", "elev": 48.0, "lux": 60000.0, "ev1": 12.9, "ev2": 10.5,
            "wb": 6000.0, "wb2": 5600.0, "room_lux": 120.0, "fill": 1.0, "garden": 0.0, "haze": 0.0,
            "room_k": 4000.0, "date": (2026, 8, 28), "sky_mix": 0.0, "sky_light": (255, 255, 255)},
}
# ---- cameras, metres in the building's own frame (x east, y north, from <key>.rooms.json); lens mm on a 36 mm frame;
# shift = lens shift, share of the picture height (+ = look up); all cameras stand upright
CAMS = {
    "begum": {
        "V1": {"pos": (34, -4, 1.7), "to": (8, 14), "lens": 24.0, "shift": 0.17},
        "V2": {"pos": (6.8, 9.6, 1.75), "to": (30, 9.0), "lens": 20.0, "shift": 0.13},
        "V3": {"pos": (44, -20, 7.5), "to": (44, 15), "lens": 24.0, "shift": 0.00},
        "V4": {"pos": (11.4, 13, 4.7), "to": (3, 22), "lens": 20.0, "shift": 0.13},
    },
    "hub": {
        "V1": {"pos": (45, 42, 1.7), "to": (56, 15), "lens": 24.0, "shift": 0.27},
        "V2": {"pos": (58.8, 16.5, 5.15), "to": (52.4, 4), "lens": 20.0, "shift": 0.08},
        "V3": {"pos": (36, -9, 1.7), "to": (62, 12), "lens": 24.0, "shift": 0.27},
        "V4": {"pos": (89.7, 12.9, 1.6), "to": (76, 24.5), "lens": 20.0, "shift": 0.05},
        # v1.52: by hand, along the sunlit south colonnade (the automatic V5 looked at a shaded wall)
        "V5": {"pos": (49.0, -3.0, 1.3), "to": (75, 4.5), "lens": 35.0, "shift": 0.22, "focus": 9.0, "fstop": 1.4, "ev": {"day": -0.2}},
    },
    "n6": {
        "V1": {"pos": (139, 20, 1.7), "to": (110, 42), "lens": 22.0, "shift": 0.27},
        "V2": {"pos": (98.8, 33.8, 1.55), "to": (109, 50), "lens": 20.0, "shift": 0.10},
        "V3": {"pos": (55, 12, 1.7), "to": (82, 40), "lens": 22.0, "shift": 0.27},
        "V4": {"pos": (98.7, 42.6, 5.05), "to": (109, 50), "lens": 20.0, "shift": 0.08},
    },
}
# ---- materials: scan id (Poly Haven), tint hex, tint share, tile m, roughness x, normal strength, turn grain, metallic
MAT = {
    "plaster": ("painted_plaster_wall", "EDE7DB", 0.60, 2.5, 1.0, 0.9, 0, 0.0),      # v1.50: tint 0.88 -> 0.60, relief 0.6 -> 0.9
    "paint": ("painted_plaster_wall", "F1EEE8", 0.70, 2.0, 0.9, 0.4, 0, 0.0),        # v1.50: tint 0.85 -> 0.70, relief 0.25 -> 0.4
    "concrete": ("concrete_floor_worn_001", "C9C6BF", 0.45, 3.0, 0.9, 0.8, 0, 0.0),
    "timber": ("oak_veneer_01", "BB9468", 0.40, 1.6, 0.9, 0.9, 0, 0.0),              # v1.50: tint 0.55 -> 0.40, relief 0.7 -> 0.9
    "timber_dark": ("oak_veneer_01", "7A5236", 0.6, 1.6, 0.9, 0.7, 0, 0.0),
    "soffit": ("wood_planks", "BE9468", 0.45, 2.4, 0.9, 1.0, 0, 0.0),                # v1.50: tint 0.75 -> 0.45, relief 0.9 -> 1.0
    "floor_wood": ("laminate_floor_02", "B89470", 0.35, 2.0, 0.8, 0.8, 0, 0.0),
    "floor_stone": ("concrete_floor_worn_001", "B9B4AA", 0.35, 3.0, 0.72, 0.12, 0, 0.0),
    "metal": (None, "35363A", 1.0, 1.0, 0.45, 0.0, 0, 0.0),
    "steel": (None, "B9BAB8", 1.0, 1.0, 0.28, 0.0, 0, 1.0),
    "ceramic": (None, "F2F1EC", 1.0, 1.0, 0.12, 0.0, 0, 0.0),
    "gloss_white": (None, "EFEDE8", 1.0, 1.0, 0.3, 0.0, 0, 0.0),
    "leather": ("brown_leather", "7B5A41", 0.4, 0.8, 0.9, 0.8, 0, 0.0),
    "fabric": ("poly_wool_herringbone", "8C9A93", 0.85, 0.25, 1.0, 0.8, 0, 0.0),
    "dark": (None, "2B2A28", 1.0, 1.0, 0.5, 0.0, 0, 0.0),
    "peach": (None, "D9A68C", 1.0, 1.0, 0.6, 0.0, 0, 0.0),
    "blue_paint": (None, "5C7A86", 1.0, 1.0, 0.45, 0.0, 0, 0.0),       # project palette
    "green_paint": (None, "89986A", 1.0, 1.0, 0.45, 0.0, 0, 0.0),      # project palette
    "mirror": (None, "F4F4F4", 1.0, 1.0, 0.02, 0.0, 0, 1.0),
    "sand": (None, "CDBFA6", 1.0, 1.0, 0.6, 0.0, 0, 0.0),
    "paving": ("concrete_floor_worn_001", "B7B0A2", 0.45, 3.0, 2.6, 1.0, 0, 0.0),    # v1.50: tint 0.6 -> 0.45
    "lawn": ("leafy_grass", "64803A", 0.95, 2.6, 1.0, 1.0, 0, 0.0),
}
# how much of the scan's light-dark pattern stays (1 = all): new plaster and new boards, not weathered ones (drawing choice)
CONTRAST = {"plaster": 0.75, "paint": 0.5, "soffit": 0.85, "floor_stone": 0.8}   # v1.50 (were 0.45, 0.3, 0.5): more of the scan
HERO_4K = ("painted_plaster_wall", "wood_planks", "oak_veneer_01")   # v1.50: these scans stay 4k (facade plaster, roof boards, timber); all at 4k overfilled an 8 GB card in v1.48, so the rest stay 2k
# (element class pattern, surface pattern) -> material; first match wins, "glass" = the glazing; no match = plaster + FLAG
RULES = [
    (r".*", r"mirror|ayna", "mirror"),
    (r"WALL|OBJECT|RAILING", r"glass|glazing|cam -|cam_-", "glass_wall"),
    (r".*", r"glass|glazing|cam -|cam_-", "glass"),
    (r"OBJECT", r"buttons|pcdesktop", "dark"),
    (r"OBJECT", r"pictmat", "gloss_white"),
    (r"OBJECT", r"blue|mavi", "blue_paint"),
    (r"OBJECT", r"green|jade|yeşil", "green_paint"),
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
# lawn blades: colour gain on the scan (measured mean on the blades 0.312, 0.299, 0.139 linear), pushed to green (Aras: green ground)
GRASS = {"grass_medium_02": (0.42, 0.74, 0.34)}             # bermuda: no alpha map in the cache; medium_01: seed heads
GRASS_CM = 9.0                                             # wanted blade height, cm (mown lawn; drawing choice)
LEAF_TINT = (0.5, 0.68, 0.42)
TREE_IDS = ("tree_small_02", "jacaranda_tree")
GRASS_SKIP = ("tiny", "seedling", "single", "dead", "flattened")
BARK_GAIN = 0.35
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
    cap = 4096 if aid in HERO_4K else 2048                 # v1.50: 4k for the HERO_4K scans, 2k for the rest (8 GB card)
    if t and t.get_editor_property("max_texture_size") != cap:
        ssp(t, virtual_texture_streaming=False, max_texture_size=cap)
        EAL.save_loaded_asset(t)
    return t


# ---- materials
_TRI = """
float3 w = pow(abs(N), 6.0); w /= max(dot(w, 1.0), 1e-5);
float3 p = P / max(Tile, 1.0);
float2 ux = Turn > 0.5 ? float2(-p.z, p.y) : float2(p.y, -p.z);
float2 uy = Turn > 0.5 ? float2(-p.z, p.x) : float2(p.x, -p.z);
float2 uz = Turn > 0.5 ? float2(p.y, p.x) : float2(p.x, p.y);
"""
_HL = {
    "col": _TRI + """
float3 c = Texture2DSampleLevel(Tex, TexSampler, ux, 0).rgb * w.x + Texture2DSampleLevel(Tex, TexSampler, uy, 0).rgb * w.y + Texture2DSampleLevel(Tex, TexSampler, uz, 0).rgb * w.z;
float3 m = Texture2DSampleLevel(Tex, TexSampler, float2(0.5, 0.5), 20).rgb;
float lm = max(dot(m, float3(0.3, 0.59, 0.11)), 0.02);
float l = dot(c, float3(0.3, 0.59, 0.11));
float2 q = (abs(N.z) > 0.7 ? P.xy : (abs(N.x) > 0.7 ? P.yz : P.xz)) / 470.0;
float v = dot(Texture2DSampleLevel(Tex, TexSampler, q * 0.37, 6).rgb, float3(0.3, 0.59, 0.11)) / lm;
float3 t = Tint.rgb * lerp(1.0, clamp(l / lm, 0.35, 1.8), Con);
return saturate(lerp(c, t, TintAmt) * lerp(1.0, clamp(v, 0.8, 1.2), 0.5 * Con));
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
    m, fresh = new_mat("M_Scan2")
    if not fresh:
        return m
    sp(m, tangent_space_normal=False)
    bad = []

    def E(cls, x, y, **kw):
        return sp(ML.create_material_expression(m, cls, x, y), **kw)
    pos, nrm = E(unreal.MaterialExpressionWorldPosition, -900, 0), E(unreal.MaterialExpressionVertexNormalWS, -900, 100)
    sc = {k: E(unreal.MaterialExpressionScalarParameter, -900, 200 + 90 * i, parameter_name=k, default_value=v)
          for i, (k, v) in enumerate((("Tile", 200.0), ("Turn", 0.0), ("TintAmt", 0.0), ("RoughX", 1.0), ("NorX", 1.0), ("Metal", 0.0), ("Con", 1.0)))}
    tint = E(unreal.MaterialExpressionVectorParameter, -900, 800, parameter_name="Tint", default_value=unreal.LinearColor(.5, .5, .5, 1))
    white = EAL.load_asset("/Engine/EngineResources/WhiteSquareTexture")
    fnor = EAL.load_asset("/Engine/EngineMaterials/DefaultNormal")
    for i, (k, tn, extra, prop, ot) in enumerate((
            ("col", "Col", ("TintAmt", "Con"), unreal.MaterialProperty.MP_BASE_COLOR, unreal.CustomMaterialOutputType.CMOT_FLOAT3),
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
    m, fresh = new_mat("M_Glass3")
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
           code="return 0.5 * lerp(1.0, saturate((distance(P, C) - 1400.0) / 400.0), K);",
           inputs=[sp(unreal.CustomInput(), input_name=q) for q in ("P", "C", "K")])
    if not all([ML.connect_material_expressions(wp, "", cu, "P"), ML.connect_material_expressions(cp, "", cu, "C"),
                ML.connect_material_expressions(ne, "", cu, "K"), ML.connect_material_property(cu, "", unreal.MaterialProperty.MP_SPECULAR)]):
        log(u"FLAG glass: near switch not connected")
    try:
        o = ML.create_material_expression(m, unreal.MaterialExpressionThinTranslucentMaterialOutput, -100, 400)
        t = sp(ML.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 400), constant=unreal.LinearColor(.90, .92, .91, 1))
        if not ML.connect_material_expressions(t, "", o, ""):
            log(u"FLAG glass: transmittance not connected")
    except Exception as ex:
        log(u"FLAG glass: %s" % str(ex)[:120])
    ML.recompile_material(m)
    EAL.save_loaded_asset(m)
    return m


_MI = {}


def mat(role, two=False):
    """material instance of one MAT row"""
    if role == "glass":
        return glass_material()
    if role == "glass_wall":
        p = GP + "/MI/MI_glass_wall3"
        mi = EAL.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(
            "MI_glass_wall3", GP + "/MI", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        ML.set_material_instance_parent(mi, glass_material())
        ML.set_material_instance_scalar_parameter_value(mi, "NearClear", 1.0)
        ML.update_material_instance(mi)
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
        for n, v in (("Tile", tile * 100.0), ("Turn", turn), ("TintAmt", amt), ("NorX", nx), ("Con", CONTRAST.get(role, 1.0))):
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
            role = next((r for cp, spat, r in RULES if re.match(cp + "$", cls) and re.search(spat, sl)), None)
            if role is None:
                miss.add(lab)
                role = "plaster"
            c.set_material(0, mat(role, two=cls in ("OBJECT", "SITE")))
            used.setdefault(role, []).append(lab)
            if role.startswith("glass"):
                c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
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


def sky_master(cube):
    """what the camera sees behind everything: Is Sky + unlit, so the path tracer shows it but takes the light from the SkyLight"""
    m, fresh = new_mat("M_Sky2")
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
    gr = E(unreal.MaterialExpressionCustom, -100, 200, output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3, code="""
float3 lw = float3(0.2126, 0.7152, 0.0722);
float z = saturate(-V.z);
float warm = saturate((C.r / max(C.b, 1e-6) - 0.85) / 0.5);
float3 low = lerp(float3(0.62, 0.74, 0.95), float3(1.0, 0.70, 0.45), warm);
float3 mid = float3(0.55, 0.72, 1.0);
float3 top = float3(0.24, 0.42, 0.90);
float3 g = z < 0.16 ? lerp(low, mid, smoothstep(0.02, 0.16, z)) : lerp(mid, top, smoothstep(0.16, 0.75, z));
return lerp(C, g * dot(C, lw) / dot(g, lw), K);""", inputs=[sp(unreal.CustomInput(), input_name=q) for q in ("C", "V", "K")])
    ok = [ML.connect_material_expressions(tx, "RGB", gr, "C"), ML.connect_material_expressions(cv, "", gr, "V"),
          ML.connect_material_expressions(mx, "", gr, "K"), ML.connect_material_expressions(cv, "", cu, "V"), ML.connect_material_expressions(an, "", cu, "A"),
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
        ssp(cube, max_texture_size=2048, compression_settings=unreal.TextureCompressionSettings.TC_HDR)
        EAL.save_loaded_asset(cube)
    t = 12.0
    while t < 24 and math.degrees(math.asin(sun_dir_enu(t)[2])) > L["elev"]:
        t += 1 / 60.0
    e, n, _ = sun_dir_enu(t)
    want = math.degrees(math.atan2(-n, e))                  # UE yaw of the evening sun (x east, y south)
    have = az * 360.0 + SKY_YAW0                            # UE yaw of the picture's brightest side at angle 0
    ang = (have - want) % 360.0                             # Unreal turns the look-up direction, so the picture turns the other way
    sk = spawn(unreal.SkyLight, (0, 0, gz + 3000))
    sc = sk.get_component_by_class(unreal.SkyLightComponent)
    sc.set_mobility(unreal.ComponentMobility.MOVABLE)
    ssp(sc, source_type=unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP, cubemap=cube, cubemap_resolution=2048,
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
    ML.set_material_instance_parent(mi, sky_master(cube))
    ML.set_material_instance_texture_parameter_value(mi, "Cube", cube)
    ML.set_material_instance_scalar_parameter_value(mi, "Angle", math.radians(ang))
    ML.set_material_instance_scalar_parameter_value(mi, "Gain", L["lux"] / max(E, 1e-9))
    ML.set_material_instance_scalar_parameter_value(mi, "Mix", L["sky_mix"])
    ML.update_material_instance(mi)
    dc.set_material(0, mi)
    log(u"sky %s: %s, flat-ground illuminance %.3g at intensity 1 -> x %.4g = %.0f lux in the picture, light on the scene x %.1f (fill, drawing choice); brightest side at %.0f deg "
        u"elevation, turned to the evening sun (%s %02d:%02d, azimuth %.0f deg from north, elevation %.0f)" % (
            look, aid, E, L["lux"] / E, L["lux"], L["fill"], el, "%d-%02d-%02d" % DATE, int(t), int(t % 1 * 60),
            math.degrees(math.atan2(e, n)) % 360, L["elev"]))


SKY_YAW0 = 90.0                                            # UE yaw of the left edge of the sky picture (measured in a render of v1.46)


def post(gz):
    hz = LOOKS[CFG["look"]]["haze"]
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


def room_lights(J, look):
    """ceiling panels on a grid inside every zone; lumens = lux x area share / 0.55 (light that reaches the floor: a
    planning factor, drawing choice)"""
    n, lost = 0, []
    for r in J["rooms"]:
        x0, x1 = min(p[0] for p in r["poly"]), max(p[0] for p in r["poly"])
        y0, y1 = min(p[1] for p in r["poly"]), max(p[1] for p in r["poly"])
        nx, ny = max(1, int(round((x1 - x0) / 3.6))), max(1, int(round((y1 - y0) / 3.6)))
        P = [(x0 + (i + .5) * (x1 - x0) / nx, y0 + (j + .5) * (y1 - y0) / ny) for i in range(nx) for j in range(ny)]
        P = [p for p in P if inside(p, r["poly"]) and edge(p, r["poly"]) > 0.35]
        if not P:
            lost.append(r["name"])
            continue
        for p in P:
            x, y, z = p[0] * 100, -p[1] * 100, r["z0"] * 100 + 150
            h, hx, hy = (trace((x + i, y + j, z), (x + i, y + j, z + 1200)) for i, j in ((0, 0), (25, 0), (0, 25)))
            top = h.z if h else r["z1"] * 100
            sx, sy = ((q.z - h.z) / 25.0 if h and q and abs(q.z - h.z) < 25 else 0.0 for q in (hx, hy))   # slope of the ceiling
            dn = unreal.Vector(sx, sy, -1.0)
            a = spawn(unreal.RectLight, (x + 3 * sx, y + 3 * sy, top - 3), unreal.MathLibrary.make_rot_from_x(dn), "BGA_room")
            c = a.get_component_by_class(unreal.RectLightComponent)
            c.set_mobility(unreal.ComponentMobility.MOVABLE)
            ssp(c, intensity_units=unreal.LightUnits.LUMENS, intensity=LOOKS[look]["room_lux"] * r["area"] / len(P) / 0.55,
                use_temperature=True, temperature=LOOKS[look]["room_k"], source_width=40.0, source_height=40.0, attenuation_radius=2500.0,
                barn_door_angle=55.0, barn_door_length=25.0)
            n += 1
    log(u"room lights: %d ceiling panels in %d zones, %.0f K, aimed at %.0f lux%s" % (
        n, len(J["rooms"]) - len(lost), LOOKS[look]["room_k"], LOOKS[look]["room_lux"], (u"; too small: %d" % len(lost)) if lost else u""))


# ---- plants
def leaf_master():
    m, fresh = new_mat("M_Leaf3")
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
    C(col, "RGB", mu, "A"); C(tn, "", mu, "B")
    thin = E(unreal.MaterialExpressionScalarParameter, -900, -450, parameter_name="Through", default_value=0.6)
    su = E(unreal.MaterialExpressionMultiply, -300, 100)
    C(mu, "", su, "A"); C(thin, "", su, "B")
    ro = E(unreal.MaterialExpressionConstant, -300, 250, r=0.65)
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
                wood = any(w in g for w in ("trunk", "bark", "branch"))
                q = (BARK_GAIN,) * 3 if wood else tint
                ML.set_material_instance_vector_parameter_value(mi, "Mask", unreal.LinearColor(*mask))
                ML.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(q[0], q[1], q[2], 1))
                ML.set_material_instance_scalar_parameter_value(mi, "Through", 0.0 if wood else 0.6)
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


def surroundings(J, cams, key):
    """lawn plane, tufts in the exterior views, trees behind and beside the building (metres -> cm; UE y = -north)"""
    rnd = random.Random(7 + sum(map(ord, key)))
    gz = J["ground_z"] * 100
    pave = J["pave"]
    out = lambda p: not any(inside(p, r) for r in pave)
    dist = lambda p: 0.0 if not out(p) else min(edge(p, r) for r in pave)
    cx, cy = (J["lo"][0] + J["hi"][0]) / 2, (J["lo"][1] + J["hi"][1]) / 2
    pl = EAS.spawn_actor_from_object(EAL.load_asset("/Engine/BasicShapes/Plane"), unreal.Vector(cx * 100, -cy * 100, gz - 4))
    pl.set_actor_scale3d(unreal.Vector(3000, 3000, 1))
    pl.set_editor_property("tags", [unreal.Name("BGA_env")])
    pl.get_component_by_class(unreal.StaticMeshComponent).set_material(0, mat("lawn"))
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
    X = {}

    def put(m, p, s, dz=0.0):
        X.setdefault(m, []).append(unreal.Transform(unreal.Vector(p[0] * 100, -p[1] * 100, gz - 3 + dz),
                                                    unreal.Rotator(roll=0, pitch=0, yaw=rnd.uniform(0, 360)), unreal.Vector(s, s, s)))
    G = [m for a, tn in GRASS.items() for m in veg(a, tn) if not any(w in m.get_name().lower() for w in GRASS_SKIP)]
    ng = 0
    dens = lambda r: min(420.0, 420.0 * (7.0 / max(r, 7.0)) ** 1.65)     # blades tufts per m2, thinning with distance
    for q0 in Q:
        if not G:
            break
        ex, ey, vx, vy, half = q0
        for r0, r1 in ((1.0, 7.0), (7.0, 12.0), (12.0, 20.0), (20.0, 34.0), (34.0, 58.0), (58.0, 95.0)):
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
                put(m, p, rnd.uniform(0.7, 1.3) * GRASS_CM * (1.0 + min(r, 60.0) / 60.0) / max(bb.max.z - bb.min.z, 1.0))
                ng += 1
    T = [m for a in TREE_IDS for m in veg(a, LEAF_TINT)]
    nt, spots = 0, []
    H = {}
    for m in T:
        b = m.get_bounding_box()
        H[m] = b.max.z - b.min.z
    tries = 0
    lo, hi = J["lo"], J["hi"]
    while T and nt < 280 and tries < 25000:
        tries += 1
        near = nt < 70 and tries < 9000                     # first a group 6-17 m from the paving, so the building stands among trees
        a, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(0, 1) ** 0.6 * 160
        p = (cx + r * math.cos(a), cy + r * math.sin(a))
        if near:
            p = (rnd.uniform(lo[0] - 20, hi[0] + 20), rnd.uniform(lo[1] - 20, hi[1] + 20))
        d = dist(p)
        if d < (6.0 if near else 5.5) or (near and d > 17):
            continue
        if in_front(p):                                     # in the picture: only behind the building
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
    nf = 0
    while T and nf < 420:                                   # far tree line, 170-420 m out, denser with distance
        a, q = rnd.uniform(0, 2 * math.pi), rnd.uniform(170, 420)
        m = rnd.choice(T)
        put(m, (cx + q * math.cos(a), cy + q * math.sin(a)), rnd.uniform(800, 1500) / max(H[m], 1.0), -40.0)
        nf += 1
    for m, xf in X.items():
        scatter(m, xf, "BGA_" + m.get_name())
    log(u"surroundings %s: lawn, %d grass tufts, %d trees near + %d far (none before the building), %d garden lights" % (key, ng, nt, nf, ng2))
    if not ng or not nt:
        log(u"FLAG surroundings %s: grass %d, trees %d" % (key, ng, nt))


# ---- cameras + render
indoor = lambda v: v[:2] in ("V2", "V4")                    # V1, V3 = outside, V2, V4 = inside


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
    N = v.get("fstop", 8.0)                                 # v1.51: aperture per camera; the shutter below keeps the exposure
    sp(cc, filmback=fb, current_focal_length=v["lens"], current_aperture=N)
    fs = cc.get_editor_property("focus_settings")
    if v.get("focus"):                                      # v1.51: focus distance in metres -> things nearer and further go soft
        sp(fs, focus_method=unreal.CameraFocusMethod.MANUAL, manual_focus_distance=v["focus"] * 100.0)
    else:
        sp(fs, focus_method=unreal.CameraFocusMethod.DISABLE)
    sp(cc, focus_settings=fs)
    ps = cc.get_editor_property("post_process_settings")
    for k, q in (("white_temp", LOOKS[CFG["look"]]["wb2" if indoor(view) else "wb"]), ("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL), ("auto_exposure_apply_physical_camera_exposure", True),
                 ("camera_iso", 100.0), ("camera_shutter_speed", 2.0 ** ev / (N * N)), ("depth_of_field_fstop", N), ("auto_exposure_bias", 0.0)):
        ps.set_editor_property("override_" + k, True)
        ps.set_editor_property(k, q)
    if v.get("focus"):
        ssp(ps, override_path_tracing_enable_reference_dof=True, path_tracing_enable_reference_dof=True)
    sp(cc, post_process_settings=ps, post_process_blend_weight=1.0)
    log(u"camera %s %s: at %.1f, %.1f, %.2f m towards %.1f, %.1f, %.0f mm, shift %.2f, EV100 %.1f" % (
        (key, view) + tuple(p) + tuple(v["to"]) + (v["lens"], v.get("shift", 0), ev)))
    return cam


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
    return {"pos": (x + ux * (far - back), y + uy * (far - back), z), "to": tuple(v["to"]), "lens": 35.0, "shift": 0.2, "focus": back, "fstop": 1.4, "ev": {"day": -0.6}}   # v1.52: f/1.4 (f/2.8 blurs the far background by only about 2 px at 1620 px)


def build(key, look):
    """level of one building in one look -> [(view, sequence, level)]"""
    J = json.load(open(os.path.join(IFC_DIR, key + ".rooms.json"), encoding="utf-8"))
    have = import_building(key)
    for t in ("BGA_rig", "BGA_room", "BGA_cam", "BGA_env"):
        for a in actors(t):
            EAS.destroy_actor(a)
    o, e = unreal.GameplayStatics.get_actor_array_bounds([a for a in have if a.get_components_by_class(unreal.StaticMeshComponent)], False)
    b = [(o.x - e.x) / 100, (o.x + e.x) / 100, -(o.y + e.y) / 100, -(o.y - e.y) / 100, (o.z - e.z) / 100, (o.z + e.z) / 100]
    log(u"building %s in Unreal: x %.1f..%.1f, y %.1f..%.1f, z %.1f..%.1f m (file: x %.1f..%.1f, y %.1f..%.1f, z %.1f..%.1f)" % (
        (key,) + tuple(b) + (J["lo"][0], J["hi"][0], J["lo"][1], J["hi"][1], J["lo"][2], J["hi"][2])))
    if abs(b[5] - J["hi"][2]) > 0.3 or abs(b[1] - J["hi"][0]) > 4:
        log(u"FLAG %s: size or place in Unreal differs from the file" % key)
    sky(look, J["ground_z"] * 100)
    post(J["ground_z"] * 100)
    room_lights(J, look)
    C = dict(CAMS[key])
    if "V5" in CFG["views"] and "V5" not in C and "V1" in C:
        C["V5"] = close_view(C[CLOSE_FROM.get(key, "V1")])
    surroundings(J, [c for v, c in C.items() if not indoor(v)], key)
    W, H = CFG["px"], int(round(CFG["px"] * 2 / 3.0))
    out = []
    for v in CFG["views"]:
        if CFG["pick"] and key + ":" + v not in CFG["pick"]:
            continue
        if v in C:
            ev = LOOKS[look]["ev2" if indoor(v) else "ev1"] + C[v].get("ev", {}).get(look, 0.0)
            out.append((key, v, make_seq("S_%s_%s" % (key, v), camera(key, v, C[v], W, H, ev)), GP + "/B_" + key))
        else:
            log(u"FLAG %s: no camera %s in CAMS" % (key, v))
    LES.save_current_level()
    return out


def render(jobs, look, t0):
    out = CFG["out"] or os.path.join(OUT_DIR, "overnight", VERSION.replace(".", "_") + "_" + look)
    os.makedirs(out, exist_ok=True)
    W, H = CFG["px"], int(round(CFG["px"] * 2 / 3.0))
    MQ = unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
    q = MQ.get_queue()
    q.delete_all_jobs()
    tmp = os.path.join(UEC, "mrq")
    for key, v, seq, lv in jobs:
        j = q.allocate_new_job(unreal.MoviePipelineExecutorJob)
        sp(j, job_name="%s_%s" % (key, v), sequence=unreal.SoftObjectPath(seq.get_path_name()),
           map=unreal.SoftObjectPath(lv + "." + lv.split("/")[-1]))
        cf = j.get_configuration()
        o = cf.find_or_add_setting_by_class(unreal.MoviePipelineOutputSetting)
        sp(o, output_directory=unreal.DirectoryPath(tmp), file_name_format="{sequence_name}.{frame_number}",
           output_resolution=unreal.IntPoint(W, H), override_existing_output=True)
        cf.find_or_add_setting_by_class(unreal.MoviePipelineDeferredPass_PathTracer)
        cf.find_or_add_setting_by_class(unreal.MoviePipelineImageSequenceOutput_PNG)
        aa = cf.find_or_add_setting_by_class(unreal.MoviePipelineAntiAliasingSetting)
        ssp(aa, override_anti_aliasing=True, anti_aliasing_method=unreal.AntiAliasingMethod.AAM_NONE, spatial_sample_count=CFG["spp"],
            temporal_sample_count=1, engine_warm_up_count=32, render_warm_up_count=32)
        cv = cf.find_or_add_setting_by_class(unreal.MoviePipelineConsoleVariableSetting)
        for k_, v_ in (("r.MotionBlurQuality", 0), ("r.ScreenPercentage", 100), ("r.RayTracing.Nanite.Mode", 1),
                       ("r.RayTracing.Culling", 0), ("r.PathTracing.MISMode", 2), ("r.PathTracing.VisibleLights", 1)) + tuple(CFG.get("cvars", ())):
            cv.add_or_update_console_variable(k_, v_)
    try:
        LES.editor_set_viewport_realtime(False)             # the editor window must not take graphics memory from the render
    except Exception as ex:
        log(u"viewport stays live (%s)" % str(ex)[:80])
    unreal.SystemLibrary.collect_garbage()
    log(u"queue: %d views, path tracer, %d samples, %d x %d px, %.0f s to set up" % (len(jobs), CFG["spp"], W, H, time.time() - t0))
    flush()

    def done(ex_, ok):
        for key, v, seq, lv in jobs:
            fs = sorted(glob.glob(os.path.join(tmp, "S_%s_%s.*.png" % (key, v))), key=os.path.getmtime)
            if not fs or os.path.getmtime(fs[-1]) < t0:
                log(u"FLAG %s %s: no picture written" % (key, v))
                continue
            dst = os.path.join(out, "%s_%s.png" % (key, v))
            shutil.copy2(fs[-1], dst)
            log(u"render %s %s -> %s" % (key, v, dst))
        log(u"done (%s): %.1f min" % ("ok" if ok else "FLAG the queue reported a failure", (time.time() - t0) / 60))
        flush()
        shutil.copy2(LOG_FILE, os.path.join(out, "log.txt"))
    global _EXECUTOR
    _EXECUTOR = MQ.render_queue_with_executor(unreal.MoviePipelinePIEExecutor)
    _EXECUTOR.on_executor_finished_delegate.add_callable_unique(done)


_EXECUTOR = None


def main():
    t0 = time.time()
    del LOG[:]
    log(u"UE %s, Python script %s, look %s" % (unreal.SystemLibrary.get_engine_version(), VERSION, CFG["look"]))
    if unreal.SystemLibrary.get_console_variable_int_value("r.RayTracing") != 1:
        raise RuntimeError(u"ray tracing is off in this project: the path tracer cannot run")
    jobs = []
    for key in CFG["only"]:
        if not os.path.isfile(os.path.join(IFC_DIR, key + ".glb")) or key not in CAMS:
            log(u"FLAG building %s: no %s.glb in %s or no camera row: left out" % (key, key, IFC_DIR))
            continue
        jobs += build(key, CFG["look"])
    if not jobs:
        raise RuntimeError(u"nothing to render")
    render(jobs, CFG["look"], t0)


if __name__ == "__main__" and not os.environ.get("BGA_NORUN"):
    try:
        main()
    except Exception as ex:
        log(u"FLAG stopped: %s: %s" % (type(ex).__name__, ex))
        flush()
        raise
