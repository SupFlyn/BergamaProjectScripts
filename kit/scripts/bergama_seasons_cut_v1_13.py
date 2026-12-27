# -*- coding: utf-8 -*-
"""Bergama FOUR SEASONS ON ONE CUT v1.7 (14 Dec 2026): the Panel II page 2 seasons cut redrawn from the CURRENT design
section (Archicad master v2.20ch node cut, post-produced in the final palette), four times, one row per season.

NEW IN v1.10 (Aras 14 Dec 05:44 UTC "fix this white area if i am sectioning there i shouldnt be seeing there", "please
fillet the river bed edges"): the ground in the river = the TOP of Archicad's cut outline there (its olive cut line:
the gravel / terrain cut runs down the banks as slopes, not as the gravel block's vertical side that v1.8 used, which
left a white void between that side and the real cut), the bed under the model's water body at the body's lowest
point; the channel ground is then smoothed over FILLET_M (bank-to-bed corners rounded), and the water of each season
sits on that ground.
NEW IN v1.13 (Aras 14 Dec 07:00 UTC pin: "spring and summer and autumn water level is the same even tho they shouldnt
  be the same"): v1.11's flat 0.40 m minimum drew all three low seasons alike. Now a real depth under EXAG_BELOW_M
  (0.75 m) is drawn EXAG_BASE_M + EXAG_K x real (0.25 + 1.5 x): spring 0.29 -> ~0.69 m, autumn 0.08 -> ~0.37 m, summer
  0.01 -> ~0.27 m, so the order and the differences read; winter (1.24 m) is drawn true. The label keeps the real
  depth and gives the drawn one ("not to scale").
NEW IN v1.12 (check of the v1.10 sheet against "make water readable every season"): in spring / summer / autumn the
  model's water surface seen beyond (a thin grey line at the model level, 0.94 m, plus a white wedge under it) still
  showed over the lower season water and read as a second water line; the channel from the bed up to just over that
  line is now painted out (white) before the season's water is drawn, so each row shows one water only.
NEW IN v1.11 (Aras 14 Dec 06:09 UTC "make water readable every season" + pin "fix here" on the white slit at the
  left bank toe): the water is drawn at least MIN_BAND_M (0.40 m) deep so summer / autumn read at 1:436; where the
  real depth is less, the label gives the real depth and says the band is drawn deeper, not to scale; the water edge
  line is darker and thicker (0.18 mm 4D4D4D). The cleaned ground fill and the cut line run EXT_M (12 m) further out
  each side of the channel, so the base's vertical side of the old gravel block no longer shows as a white slit.
NEW IN v1.9 (Aras 14 Dec 05:44 UTC "all the waterheights are same on this file make them change season by season"):
  every season's water = Manning normal depth on the cleaned channel for that season's flow (FLOW: winter 43.9,
  spring 3.36, autumn 0.423, summer 0.0146 m3/s); the model's water level is no longer a floor (v1.7-v1.8 held
  spring / summer / autumn at it). The model's level is given in the log only.
NEW IN v1.8 (Aras 14 Dec 03:57-03:59 UTC, 11 pins on the v1.7 sheet: "what is this hatch on the background", "stray
lines", "drawing error", "canopies look ugly", "stray window lines and many other stray lines", "i said you to not
include cutted trees", "stray rock", "the gap", "the overrun", "i am not even starting on the water"):
  - the river is drawn clean: everything Archicad drew in the channel (gravel circles at any height, the black water
    body) is left out; the ground under the river is one fill up to the bed (the water body's lowest point) between the
    two banks, found by walking the drawn ground out from the river until it rises over the bed (no gap, no overrun,
    no notch); the water is one flat fill A3B1C6 from bank to bank at the season's level, with a thin level line;
  - pale lines beyond the cut made only of straight horizontal / vertical strokes (windows, railings, slats, reeds) are
    left out; pale outlines that are not (the distant trees) stay;
  - no tree sprites at all: the base turns every near (coloured) Archicad tree into a sprite, and those are the trees
    the cut runs through (Aras: "dont show the trees that enters the section"); the sprite on the bank was the "rock";
  - the canopy is the model's, unchanged; its pale stray lines go with the sweep above.
  Levels: spring / summer / autumn = the model's water level (held, engine STRIP_HELD), winter = Manning for 43.9 m3/s
  on the cleaned channel, never under the model's level.
NEW IN v1.7 (Aras 14 Dec 02:44-02:45 UTC on the v1.6 sheet: "no water still", "water is just over here however it is
not even close", "it should be drawn like however our archicad model is", "you can draw it from archicad directly
even", "dont show the trees that enters the section", "like hide the cutted objects"):
  the S9-A Archicad cut (output\\urban_board\\sections\\S9-A.pdf) shows the river as the model has it: a black cut
  water body (about 19 m wide, 0.9 m deep, its top = the blue water surface beyond) lying on a circle-hatched gravel
  block. v1.6 read the earth hatch under the gravel block as the ground (a 7 m deep trench) and then cleared that
  trench to white, which also wiped the canopy over the water. Now:
  - the gravel block is drawn as ground (fill B3B3B3, its circles left out) and its top is the bed;
  - the model's water body is drawn as it is, in the water colour A3B1C6 (no clearing any more, the canopy stays);
  - spring, summer and autumn show the model's water (the held level, engine STRIP_HELD); winter adds the Manning
    level of the highest day (43.9 m3/s) over the model's water where it is higher (log says which);
  - tree sprites that the row's frame would cut (top over the row, or past the left / right end) are not drawn
    (reading of "hide the cutted objects": objects cut off by the frame).
  If no black water body is found under the cut, v1.5 Manning water is used for all four seasons (FLAG in the log).

Aras 14 Dec 00:09 UTC: "update the 4 season cut with our current design sectionds"; 00:09 UTC "update and run
everything". NEW IN v1.6 (check of the S9-A run, 14 Dec 02:2x UTC): v1.5 cleared the whole valley to white (147.5 m x 23.3 m: the
bank-top walk went on up the gentle valley sides), wiping the terraces, canopy and trees. Now the clearing stops at the
channel rim (where the ground stops rising steeply, slope under 30 %), so only the channel box is cleared. The cut
is fitted to the row by height as well as width (FLAG v1.5: 1.4 m of the high ground cut off): 3 m under the bed,
8 m over the highest ground.
NEW IN v1.5 (Aras 14 Dec 01:26 UTC "we need to fill according to the season", "water is overhere however so small and it
is same with other seasons"): each season's water is the Manning normal depth on THIS cut's own ground (n 0.050, bed
slope 0.83 %: research/rain_river_levels README, ARAS cut, the nearest surveyed cut), for the season's flow:
  winter  43.9 m3/s  highest daily mean 2016-2021, 6 Jan 2017 (A3s_levels_by_event_surveyed_sections.csv)
  spring   3.36 m3/s high end of Jan-Apr (same table, Jan via Ilıca; Sections SEASON_WATER)
  summer   0.0146 m3/s August mean: 39,136 m3 / 31 days (WaterBoard RIVER, DSİ gauges 2016-2021 area-scaled)
  autumn   0.423 m3/s Oct-Dec high end (A3s table, Dec via Kömürcü; Sections SEASON_WATER)
The left column gives the drawn flow and its depth under the rain bars (the S4 monthly depths are gone).
NEW IN v1.4 (Aras 14 Dec 01:19 UTC "dont just stick to nodes"): default cut S9-A, a new 150 m cut square to the stream
through canopy 8 and the terrace seat_06_terrace_river_view, no building on it (section_lines v24). Its Archicad cut
comes from bergama_node_sections_v1_1.py --only S9; the cut data is read from sections_v1_1.json and, when there,
sections_S9.json (that run's json kept under its own name, so the 12 node cuts' json stays as it was).
NEW IN v1.3 (Aras 14 Dec 01:15 UTC "dont take the section from a place that we have buildings in take from a place
that has our stepped terraces, canopies in"; "bed height doesnt change season to season" + "we dont want that aswell"
= the bed close-up column dropped): default cut N2-A (crosses the whole channel, tree-structure canopy at the river,
no personal building); the cut drawn in colour (the master's N2-N4 black-silhouette rule is for the master sheets);
the cut takes the close-up's width.
NEW IN v1.2 (Aras 14 Dec 01:14 UTC "wtf is these trees", 3 pins on the flat oval tree): the base stretched one tree
sprite over a whole group of Archicad trees (25 m wide, a flat oval); now every tree keeps its sprite's proportions
and a wide group gets several trees side by side; the season tint keeps the sprite's light and shade (v1.1 flattened
it to one colour). Aras 01:14 UTC "this hatch is not water hatch", "what is this fluke": the river channel showed
Archicad's elevation of what lies beyond the cut (a circle pattern and a dark strip); the channel above the water,
up to its lower bank top, is now cleared to white before the water is drawn.
NEW IN v1.1 (check of the v1 run, 14 Dec ~01:00 UTC): people the base placed on the river bed (inside the water) are
taken out (their pixels blanked in a box 1.9 m over the bed across the water); the close-up says the season's depth.
Runs OUTSIDE Archicad (Python 3 + PyMuPDF + numpy + Pillow), like the node sections post-production.

Cut: S9-A (default since v1.4; --cut N2-A etc.).
Per season (winter Dec-Feb, spring Mar-May, summer Jun-Aug, autumn Sep-Nov):
  base     the newest bergama_node_sections_post_v*.py (same folder as this script) draws the cut exactly as on the
           board (sky, Archicad paths in the palette, ground, UEBAN_AST trees and people, same seed every season);
           only the tree sprites change: tinted per season (TINT below, drawing values, ours)
  water    a water fill from the bed (lowest ground point of the cut) up to the season's level = bed + the season's
           highest monthly mean depth, monthly depth = the larger of the two gauge figures (Kömürcü, Ilıca) of the
           S4 row of Data/bergama_water_board_data.py LEVELS (depth_month: Manning n 0.050 normal depth on the
           surveyed S4 cut, DSİ gauge flows 2016-2021 area-scaled). FLAG in the log: S4's depths drawn on N6-A.
  columns  left of each row: the three months' rain (mm, MGM 17742 normals 1991-2020 via WaterBoard RAIN) as grey
           bars and the monthly depth over the bed (m)
No sources on the drawing (Aras 14 Nov 15:23 UTC); sources in the log.
Inputs:  Downloads\\Bergama\\output\\urban_board\\sections\\<cut>.pdf + sections_v1_1.json (node sections v1.1)
         + the post script's kit (Downloads\\Bergama\\input\\section_kit\\UEBAN_AST.svg)
Outputs: Downloads\\Bergama\\output\\seasons_cut\\<cut>_<season>.pdf / .png, Seasons_cut.pdf / .svg / .png (A3 landscape)
         Log: Downloads\\Bergama\\logs\\seasons_cut_v1_<time>.txt
  py -3 bergama_seasons_cut_v1_13.py [--cut S9-A] [--slope 0.0083]
"""
import glob, hashlib, importlib.util, io, json, os, random, re, sys, time

import numpy as np
from PIL import Image

VERSION = "v1.13"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
OUT = os.path.join(ROOT, "output", "seasons_cut")
CACHE = os.path.join(ROOT, "cached", "seasons_cut")
LOGD = os.path.join(ROOT, "logs")
CUT = sys.argv[sys.argv.index("--cut") + 1] if "--cut" in sys.argv else "S9-A"
LOG = []

# Data/bergama_water_board_data.py LEVELS row S4 'depth_month' (status c), Jan-Dec, m over the bed
DEPTH_KOMURCU = [0.352, 0.345, 0.32, 0.282, 0.212, 0.161, 0.114, 0.073, 0.05, 0.115, 0.143, 0.203]
DEPTH_ILICA = [0.432, 0.35, 0.304, 0.251, 0.159, 0.125, 0.08, 0.036, 0.068, 0.106, 0.165, 0.199]
DEPTH = [max(a, b) for a, b in zip(DEPTH_KOMURCU, DEPTH_ILICA)]
# kit/scripts/bergama_water_board_v20_3.py RAIN (A1_monthly_climate.csv: WMO 1991-2020 normals, MGM 17742), mm
RAIN = [95.76, 86.33, 64.42, 54.19, 30, 16.08, 7.88, 4.5, 17.11, 59.34, 80.83, 103.16]
N_MANNING = 0.050                            # Chow 1959, as every Bergama level (rain_river README)
SLOPE = float(sys.argv[sys.argv.index("--slope") + 1]) if "--slope" in sys.argv else 0.0083   # ARAS cut, README table
FLOW = {"winter": (43.9, "highest day, 6 Jan 2017"), "spring": (3.36, "Jan-Apr high end"),
        "summer": (0.0146, "August mean"), "autumn": (0.423, "Oct-Dec high end")}
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
SEASONS = [("winter", "WINTER", "Dec - Feb", [11, 0, 1]), ("spring", "SPRING", "Mar - May", [2, 3, 4]),
           ("summer", "SUMMER", "Jun - Aug", [5, 6, 7]), ("autumn", "AUTUMN", "Sep - Nov", [8, 9, 10])]
# palette v3 (Aras 13 Dec 17:02 UTC): titles C8A7A1, water A3B1C6, lines 333333 / 4D4D4D / 8C8C8C, green A6A69D
TITLE, INK, GREY, LIGHT, WATER = "C8A7A1", "333333", "8C8C8C", "BFBAB2", "A3B1C6"
# tree tint per season (drawing values, ours, from palette v3): bare grey, light sage, the only green, deck rose
TINT = {"winter": "BFBAB2", "spring": "C9CBBE", "summer": "A6A69D", "autumn": "D6A49A"}
MM = 72.0 / 25.4
PAGE_W, PAGE_H = 420 * MM, 297 * MM          # A3 landscape (the Panel II deck size)
COL_W = 46 * MM                              # left column: season, rain, depth
GAP = 6 * MM
CUT_W = PAGE_W - 2 * 12 * MM - COL_W - GAP    # v1.3: the cut takes the whole width (no close-up)
ROW_H = 64 * MM
TOP = 18 * MM
EXAG_BELOW_M, EXAG_BASE_M, EXAG_K = 0.75, 0.25, 1.5   # v1.13: drawn = base + k x real under 0.75 m (look, ours)
MIN_BAND_M = 0.40                            # v1.11: m, least drawn water depth (readability, ours; label says so)
EXT_M = 12.0                                 # v1.11: m, ground fill + cut line run this far past the channel ends
FILLET_M = 4.0                               # v1.10: m, width of the rounding of the bed corners (look setting, ours)
BELOW_BED_M = 3.0                            # m of ground shown under the bed in the rows (look setting, ours)


def log(s):
    LOG.append(s)
    print(s)


def rgb(h):
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def load_post():
    cands = glob.glob(os.path.join(HERE, "bergama_node_sections_post_v*.py"))
    if not cands:
        raise SystemExit("STOP: no bergama_node_sections_post_v*.py beside this script (%s)" % HERE)

    def ver(p):
        return [int(n) for n in re.findall(r"\d+", os.path.basename(p).split("_post_v")[1])]
    path = sorted(cands, key=ver)[-1]
    spec = importlib.util.spec_from_file_location("bergama_post", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    log("base: %s (%s)" % (os.path.basename(path), getattr(mod, "VERSION", "?")))
    return mod


def tinted(sprs, season):
    """copies of the tree sprites, every opaque pixel set to the season tint, shading kept from its lightness"""
    d = os.path.join(CACHE, "trees_" + season)
    os.makedirs(d, exist_ok=True)
    tc = np.array([int(TINT[season][i:i + 2], 16) for i in (0, 2, 4)], float)
    out = []
    for s in sprs:
        fn = os.path.join(d, os.path.basename(s["png"]))
        if not os.path.exists(fn) or os.path.getmtime(fn) < os.path.getmtime(s["png"]):
            a = np.array(Image.open(s["png"]).convert("RGBA")).astype(float)
            lum = a[..., :3].mean(2) / 255.0
            mean = lum[a[..., 3] > 0].mean() if (a[..., 3] > 0).any() else 0.5
            k = np.clip(np.asarray(lum / max(mean, 0.05)), 0.35, 1.6)[..., None]   # v1.2: light and shade kept
            a[..., :3] = np.clip(tc[None, None, :] * k, 0, 255)
            Image.fromarray(a.astype(np.uint8), "RGBA").save(fn)
        out.append(dict(s, png=fn))
    return out


CROP = {}                                    # v1.7: the row's visible part of the base page (y top, page width)


def patch_trees(fitz, trees):
    """v1.2: while the base draws, a tree sprite keeps its own proportions (height as the base sets it); a rectangle
    much wider than one tree gets several trees side by side across it"""
    by = dict((t["png"], t) for t in trees)
    orig = fitz.Page.insert_image

    def ins(self, rect, *a, **kw):
        fn = kw.get("filename")
        t = by.get(fn)
        if t is None:
            return orig(self, rect, *a, **kw)
        r = fitz.Rect(rect)
        w0 = r.height * t["w"] / float(t["h"])
        n = 1 if r.width <= 1.5 * w0 else int(round(r.width / (0.8 * w0)))
        step = (r.width - w0) / (n - 1) if n > 1 else 0
        x = r.x0 if n > 1 else (r.x0 + r.x1 - w0) / 2
        for i in range(n):
            t_i = trees[(trees.index(t) + i) % len(trees)]
            h_i = r.height * (1.0 if i % 2 == 0 else 0.85)
            w_i = h_i * t_i["w"] / float(t_i["h"])
            kw2 = dict(kw, filename=t_i["png"])
            rr = fitz.Rect(x + (w0 - w_i) / 2, r.y1 - h_i, x + (w0 + w_i) / 2, r.y1)
            x += step
            if "yt" in CROP and (rr.y0 < CROP["yt"] or rr.x0 < 0 or rr.x1 > CROP["w"]):     # v1.7: cut by the frame: left out
                CROP["dropped"] = CROP.get("dropped", 0) + 1
                continue
            orig(self, rr, *a, **kw2)
        return 0
    fitz.Page.insert_image = ins
    return orig


def profile(fitz, page, S):
    """the cut line the post script draws last: stroke 333333, 0.25 mm, no fill, the page's whole width"""
    best = None
    for d in page.get_drawings():
        c = d.get("color")
        if d.get("fill") is not None or not c or abs(c[0] - 0.2) > 0.02 or abs(c[1] - 0.2) > 0.02:
            continue
        if abs((d.get("width") or 0) - 0.25 * MM) > 0.05:
            continue
        if d["rect"].width < 0.9 * page.rect.width:
            continue
        if best is None or d["rect"].width > best["rect"].width:
            best = d
    if best is None:
        return None
    pts = {}
    for it in best["items"]:
        if it[0] == "l":
            for p in (it[1], it[2]):
                pts[round(p.x, 2)] = p.y
    xs = sorted(pts)
    return np.array(xs), np.array([pts[x] for x in xs])


def manning_level(xs, ys, ib, S, Q):
    """v1.5: page y of the water surface carrying Q at normal depth on this cut (bisection on the depth)"""
    def flow(h):
        ylev = ys[ib] - h * S
        poly, xl, xr = water_poly(xs, ys, ib, ylev)
        A = P = 0.0
        for k in range(len(xs) - 1):
            if xs[k + 1] < xl or xs[k] > xr:
                continue
            d0, d1 = max(0.0, ys[k] - ylev) / S, max(0.0, ys[k + 1] - ylev) / S
            dx = (xs[k + 1] - xs[k]) / S
            if d0 > 0 or d1 > 0:
                A += (d0 + d1) / 2 * dx
                P += ((dx ** 2) + ((ys[k + 1] - ys[k]) / S) ** 2) ** 0.5
        if A <= 0 or P <= 0:
            return 0.0
        return A * (A / P) ** (2.0 / 3.0) * SLOPE ** 0.5 / N_MANNING
    lo, hi = 0.0, 0.5
    while flow(hi) < Q and hi < 30:
        hi *= 2
    for _ in range(50):
        mid = (lo + hi) / 2
        if flow(mid) < Q:
            lo = mid
        else:
            hi = mid
    return hi


def water_poly(xs, ys, ib, ylev):
    """from the bed index outwards while the ground is under the level; crossings interpolated"""
    i0 = ib
    while i0 > 0 and ys[i0 - 1] > ylev:
        i0 -= 1
    i1 = ib
    while i1 < len(xs) - 1 and ys[i1 + 1] > ylev:
        i1 += 1

    def cross(a, b):
        if ys[a] == ys[b]:
            return xs[a]
        return xs[a] + (xs[b] - xs[a]) * (ylev - ys[a]) / (ys[b] - ys[a])
    xl = cross(i0 - 1, i0) if i0 > 0 else xs[0]
    xr = cross(i1 + 1, i1) if i1 < len(xs) - 1 else xs[-1]
    pts = [(xl, ylev), (xr, ylev)] + [(xs[k], ys[k]) for k in range(i1, i0 - 1, -1)]
    return pts, xl, xr


def model_river(fitz, path, S):
    """v1.7: the model's river on the raw Archicad cut: the lowest black-filled body (water cut, wider than 5 m, under
    3 m high) and the black circle strokes under it (the gravel block hatch). Rects in raw page coordinates."""
    pg = fitz.open(path)[0]
    ds = pg.get_drawings()
    lens = None
    for d in ds:
        f = d.get("fill")
        r = d["rect"]
        if f is not None and max(f) < 0.05 and r.width > 5 * S and r.height < 3 * S:
            if lens is None or r.y1 > lens.y1:            # the lowest one = the river at the valley bottom
                lens = fitz.Rect(r)
    if lens is None:
        return None
    circ = []
    for d in ds:
        r = d["rect"]
        c = d.get("color")
        if (d["type"] == "s" and c and max(c) < 0.05 and any(it[0] == "c" for it in d["items"])
                and max(r.width, r.height) < 1.0 * S and (r.y0 + r.y1) / 2 > lens.y0 - 6.0 * S     # v1.8: any height
                and lens.x0 - 10 * S < r.x0 and r.x1 < lens.x1 + 10 * S):
            circ.append(fitz.Rect(r))
    env = []                                     # v1.10: the top of Archicad's cut outline (olive) round the river
    segs = []
    for d in ds:
        c = d.get("color")
        if d["type"] == "s" and c and abs(c[0] - 0.635) < 0.04 and abs(c[1] - 0.635) < 0.04 and abs(c[2] - 0.2) < 0.04:
            for it in d["items"]:
                if it[0] == "l" and abs(it[1].x - it[2].x) > 1e-3:
                    a, b = (it[1], it[2]) if it[1].x < it[2].x else (it[2], it[1])
                    if lens.x0 - 14 * S < b.x and a.x < lens.x1 + 14 * S and max(a.y, b.y) > lens.y0 - 8 * S:
                        segs.append((a.x, a.y, b.x, b.y))
    x = lens.x0 - 14 * S
    while x <= lens.x1 + 14 * S:
        ys_ = [ay + (by - ay) * (x - ax) / (bx - ax) for ax, ay, bx, by in segs if ax <= x <= bx]
        if ys_:
            env.append((x, min(ys_)))
        x += 0.25 * S
    g = None
    if circ:
        g = fitz.Rect(min(r.x0 for r in circ), min(r.y0 for r in circ), max(r.x1 for r in circ), max(r.y1 for r in circ))
    return {"lens": lens, "keys": set((round(r.x0, 1), round(r.y0, 1), round(r.x1, 1), round(r.y1, 1)) for r in circ),
            "grav": g, "env": env}


def patch_paths(post, fitz, mr, seen):
    """v1.7: while the base draws: the gravel circles are left out, the model's water body is drawn in the water colour;
    the base's page offset (ox, oy) is kept in seen"""
    orig = post.draw_path
    L = mr["lens"]

    def dp(sh, d, ox, oy, color, fill):
        seen["ox"], seen["oy"] = ox, oy
        r = d["rect"]
        if (round(r.x0, 1), round(r.y0, 1), round(r.x1, 1), round(r.y1, 1)) in mr["keys"]:
            return
        if fill is not None and abs(r.x0 - L.x0) < 0.05 and abs(r.x1 - L.x1) < 0.05 and abs(r.y0 - L.y0) < 0.05:
            seen["lens_drawn"] = True                 # v1.8: the water is drawn clean afterwards
            return
        c = d.get("color")
        if d.get("fill") is None and c and min(c) >= 0.70 and all(
                it[0] == "l" and (abs(it[1].x - it[2].x) < 0.05 or abs(it[1].y - it[2].y) < 0.05) for it in d["items"]):
            seen["stray"] = seen.get("stray", 0) + 1  # v1.8: pale straight lines beyond the cut (windows, railings, reeds)
            return
        return orig(sh, d, ox, oy, color, fill)
    post.draw_path = dp
    return orig


def crop_of(W, H, bed_y, yhigh, S):
    """v1.6 row fit (3 m under the bed, 8 m over the highest ground), as sheet() uses it: base page y of the row top"""
    need = (bed_y + BELOW_BED_M * S) - (yhigh - 8.0 * S)
    k = min(CUT_W / W, ROW_H / need)
    yb = min(H, bed_y + BELOW_BED_M * S)
    return max(0, yb - ROW_H / k)


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(LOGD, exist_ok=True)
    log("Bergama four seasons on one cut %s  %s  cut %s" % (VERSION, time.strftime("%Y-%m-%d %H:%M:%S"), CUT))
    post = load_post()
    fitz = post.fitz
    S = post.S                                   # pt per model metre at 1:500
    meta = {}
    for nm in ("sections_v1_1.json", "sections_S9.json"):      # v1.4: the S9 run's json kept apart
        fp = os.path.join(post.SEC, nm)
        if os.path.exists(fp):
            meta.update(json.load(open(fp, encoding="utf-8"))["cuts"])
            log("cut data: %s" % nm)
    if CUT not in meta:
        raise SystemExit("STOP: %s not in sections_v1_1.json (%s)" % (CUT, ", ".join(sorted(meta))))
    sp = post.sprites()
    post.SIL_NODES = ()                          # v1.3: colour on every cut
    mr = model_river(fitz, os.path.join(post.SEC, CUT + ".pdf"), S)
    if mr:
        L = mr["lens"]
        log("model river (raw Archicad cut): water body %.1f m wide, %.2f m high; gravel block %s" % (
            L.width / S, L.height / S, "%.1f m wide, %d circles left out" % (mr["grav"].width / S, len(mr["keys"]))
            if mr["grav"] else "not found"))
    else:
        log("FLAG: no black water body on the %s cut: Manning water on the drawn ground for all seasons (v1.5 way)" % CUT)
    log("water: Manning normal depth n %.3f, bed slope %.2f %% (ARAS cut, nearest surveyed cut; --slope changes it)" % (
        N_MANNING, SLOPE * 100))
    seed = int(hashlib.md5(CUT.encode()).hexdigest()[:8], 16)      # same seed as the board cut
    ground = rgb(getattr(post, "GROUND", "B3B3B3"))

    def base(key):
        post.LOG[:] = []
        post.OUT = os.path.join(CACHE, "base_" + key)
        os.makedirs(post.OUT, exist_ok=True)
        spk = dict(sp, trees=[])                      # v1.8: no tree sprites (the near trees are the ones the cut runs through)
        seen = {}
        orig = patch_trees(fitz, spk["trees"])
        origp = patch_paths(post, fitz, mr, seen) if mr else None
        try:
            res = post.cut(CUT, meta[CUT], spk, random.Random(seed))
        except Exception as ex:
            log("FLAG %s: base cut error: %s" % (key, str(ex)[:300]))
            res = None
        finally:
            fitz.Page.insert_image = orig
            if origp:
                post.draw_path = origp
        for s_ in post.LOG:
            log("  base " + key + ": " + s_)
        return res, seen

    def ground_of(pg, seen):
        """the drawn cut line; inside the gravel block the bed = the block's top (v1.7)"""
        pr = profile(fitz, pg, S)
        if pr is None:
            return None
        xs, ys = pr
        riv = None
        if mr and "ox" in seen:
            ox, oy = seen["ox"], seen["oy"]
            L, G = mr["lens"], mr["grav"]
            bed = L.y1 - oy                               # the bed = the water body's lowest point
            ib = int(np.argmin(np.abs(xs - ((L.x0 + L.x1) / 2 - ox))))
            ys = ys.copy()
            env = mr.get("env") or []
            if env:                                       # v1.10: the cut outline's top in the river zone
                ex = np.array([e[0] for e in env]) - ox
                ey = np.array([e[1] for e in env]) - oy
                zone = (xs >= ex.min()) & (xs <= ex.max())
                ys = np.where(zone, np.minimum(ys, np.interp(xs, ex, ey)), ys)
            body = (xs >= L.x0 - ox) & (xs <= L.x1 - ox)
            ys = np.where(body, bed, ys)                  # under the water body: its lowest point
            ia = ib                                       # the channel: out from the river until over the bed + 1 m
            while ia > 0 and ys[ia - 1] > bed - 1.0 * S and xs[ib] - xs[ia] < 40 * S:
                ia -= 1
            iz = ib
            while iz < len(xs) - 1 and ys[iz + 1] > bed - 1.0 * S and xs[iz] - xs[ib] < 40 * S:
                iz += 1
            ia, iz = max(0, ia - 6), min(len(xs) - 1, iz + 6)
            dx = float(np.median(np.diff(xs))) if len(xs) > 2 else S
            w = max(1, int(round(FILLET_M * S / max(dx, 1e-6) / 2)))
            seg = ys[ia:iz + 1].copy()                    # v1.10: fillet = moving mean over FILLET_M, ends kept
            pad = np.concatenate([np.full(w, seg[0]), seg, np.full(w, seg[-1])])
            sm = np.convolve(pad, np.ones(2 * w + 1) / (2 * w + 1), mode="valid")
            ys[ia:iz + 1] = sm
            ib = ia + int(np.argmax(ys[ia:iz + 1]))
            ne = int(round(EXT_M * S / max(dx, 1e-6)))    # v1.11: past the old gravel block's sides
            riv = {"ia0": max(0, ia - 1), "iz0": min(len(xs) - 1, iz + 1), "ia": max(0, ia - 1 - ne), "iz": min(len(xs) - 1, iz + 1 + ne), "top": L.y0 - oy, "x0": L.x0 - ox,
                   "x1": L.x1 - ox, "bed": bed, "drawn": seen.get("lens_drawn", False)}
        else:
            n = len(xs)
            lo, hi = int(0.05 * n), int(0.95 * n)
            ib = lo + int(np.argmax(ys[lo:hi]))           # page y grows downwards: the lowest ground point
        return xs, ys, ib, riv

    rows = []
    try:
        # v1.7 pre-pass: where the row's frame cuts the base page (trees cut by it are then left out)
        res, seen = base("winter")
        if res:
            src = fitz.open(os.path.join(post.OUT, CUT + ".pdf"))
            gp = ground_of(src[0], seen)
            if gp:
                xs, ys, ib, riv = gp
                CROP.update(yt=crop_of(src[0].rect.width, src[0].rect.height, ys[ib], float(ys.min()), S),
                            w=src[0].rect.width)
            src.close()
        for key, name, months, mi in SEASONS:
            CROP["dropped"] = 0
            res, seen = base(key)
            if not res:
                log("FLAG %s: base cut failed, row left out" % key)
                continue
            log("%s: %d tree sprites cut by the row frame left out" % (key, CROP.get("dropped", 0)))
            src = fitz.open(os.path.join(post.OUT, CUT + ".pdf"))
            pg = src[0]
            gp = ground_of(pg, seen)
            if gp is None:
                log("FLAG %s: cut line not found on the base page, row left out" % key)
                continue
            xs, ys, ib, riv = gp
            if riv:
                log("%s: %d pale straight lines beyond the cut left out" % (key, seen.get("stray", 0)))
                a_, z_ = riv["ia"], riv["iz"]                 # v1.8: one ground fill under the cleaned channel
                gpts = [fitz.Point(xs[k], ys[k]) for k in range(a_, z_ + 1)]
                sh = pg.new_shape()
                sh.draw_polyline(gpts + [fitz.Point(xs[z_], pg.rect.height), fitz.Point(xs[a_], pg.rect.height)])
                sh.finish(fill=ground, color=None, closePath=True)
                sh.commit()
                yt = riv["top"] - 0.12 * S                   # v1.12: the model's water line seen beyond, out
                a0, z0 = riv["ia0"], riv["iz0"]
                sh = pg.new_shape()
                sh.draw_polyline([fitz.Point(xs[a0], yt), fitz.Point(xs[z0], yt)] +
                                 [fitz.Point(xs[k], max(ys[k], yt)) for k in range(z0, a0 - 1, -1)])
                sh.finish(fill=(1, 1, 1), color=None, closePath=True)
                sh.commit()
                if not riv["drawn"]:
                    log("FLAG %s: the model's water body was not met while the base drew" % key)
            Q, qlab = FLOW[key]
            if riv:                                           # v1.8: one clean water fill, bank to bank
                dq = manning_level(xs, ys, ib, S, Q)          # v1.9: every season its own flow
                dm = (riv["bed"] - riv["top"]) / S
                dep = dq
                dd = dep if dep >= EXAG_BELOW_M else EXAG_BASE_M + EXAG_K * dep   # v1.13: ordered, readable
                ylev = riv["bed"] - dd * S
                poly, xl, xr = water_poly(xs, ys, ib, ylev)
                sub = "%s, %s m3/s" % (qlab, "%.3g" % Q)
                if dd != dep:
                    sub += "; drawn %.2f m deep, not to scale" % dd
                sh = pg.new_shape()
                sh.draw_polyline([fitz.Point(x, y) for x, y in poly])
                sh.finish(fill=rgb(WATER), color=None, closePath=True)
                sh.draw_line(fitz.Point(xl, ylev), fitz.Point(xr, ylev))
                sh.finish(color=rgb("4D4D4D"), width=0.18 * MM)
                a_, z_ = riv["ia"], riv["iz"]                 # the cut line over ground and water
                sh.draw_polyline([fitz.Point(xs[k], ys[k]) for k in range(a_, z_ + 1)])
                sh.finish(color=rgb(INK), width=0.25 * MM, closePath=False)
                sh.commit()
                log("%s: water %.2f m over the bed (%s; model water %.2f m%s), %.1f m wide" % (
                    key, dep, sub, dm, ", Manning %.2f m for %.3g m3/s" % (dq, Q), (xr - xl) / S))
            else:
                dq = manning_level(xs, ys, ib, S, Q)          # depth on this cut for the season's flow
                ylev = ys[ib] - dq * S
                poly, xl, xr = water_poly(xs, ys, ib, ylev)
                sub = "%s, %s m3/s" % (qlab, "%.3g" % Q)
                dep = dq
                if riv and ylev > riv["top"]:
                    log("%s: Manning %.2f m for %.3g m3/s is under the model's water (%.2f m): the model's water drawn" % (
                        key, dq, Q, (riv["bed"] - riv["top"]) / S))
                    dep = (riv["bed"] - riv["top"]) / S
                    ylev, xl, xr, sub = riv["top"], riv["x0"], riv["x1"], "model water (%s %.2f m)" % (qlab, dq)
                else:
                    sh = pg.new_shape()
                    sh.draw_polyline([fitz.Point(x, y) for x, y in poly])
                    sh.finish(fill=rgb(WATER), color=None, closePath=True)
                    sh.draw_line(fitz.Point(xl, ylev), fitz.Point(xr, ylev))
                    sh.finish(color=rgb(GREY), width=0.1 * MM)
                    sh.commit()
                    log("%s: %s %.4g m3/s -> %.2f m over the bed (Manning n %.3f, slope %.2f %%), %.1f m wide" % (
                        key, qlab, Q, dq, N_MANNING, SLOPE * 100, (xr - xl) / S))
            try:                                          # v1.1: no people standing in the river (v1.7: the
                if riv:                                   # base's people in the gravel trench are under its ground fill)
                    raise StopIteration
                pg.add_redact_annot(fitz.Rect(xl, ys[ib] - 1.9 * S, xr, min(ylev, ys[ib]) - 0.02 * S))
                pg.apply_redactions(images=fitz.PDF_REDACT_IMAGE_PIXELS, graphics=0, text=1)
            except StopIteration:
                pass
            except Exception as ex:
                for a_ in list(pg.annots() or []):
                    pg.delete_annot(a_)
                log("FLAG %s: could not take people out of the river (PyMuPDF %s): %s" % (
                    key, getattr(fitz, "VersionBind", "?"), str(ex)[:200]))
            base_f = os.path.join(OUT, "%s_%s" % (CUT, key))
            src.save(base_f + ".pdf", deflate=True)
            pg.get_pixmap(dpi=150).save(base_f + ".png")
            src.close()
            rows.append({"key": key, "name": name, "months": months, "mi": mi, "dep": dep, "Q": Q, "sub": sub,
                         "pdf": base_f + ".pdf", "bed_y": ys[ib], "xl": xl, "xr": xr, "ylev": ylev,
                         "yhigh": float(ys.min())})
        sheet(fitz, S, rows)
    finally:
        with open(os.path.join(LOGD, "seasons_cut_v1_13_%s.txt" % time.strftime("%Y-%m-%d_%H%M")), "w", encoding="utf-8") as f:
            f.write("\n".join(LOG))
            f.write("\nsources: flows research/rain_river_levels/tables/A3s_levels_by_event_surveyed_sections.csv "
                    "(43.9, 3.36, 0.423 m3/s) and bergama_water_board_v20_3.py RIVER (August 39,136 m3); slope "
                    "research/rain_river_levels/README.md table (ARAS 0.83 %); rain "
                    "bergama_water_board_v20_3.py RAIN (A1_monthly_climate.csv, MGM 17742, WMO 1991-2020)\n")


def text(page, x, y, s, size, col=INK, bold=False):
    page.insert_text((x, y), s, fontsize=size, fontname="hebo" if bold else "helv", color=rgb(col))


def sheet(fitz, S, rows):
    if not rows:
        log("FLAG: no rows, no sheet")
        return
    doc = fitz.open()
    page = doc.new_page(width=PAGE_W, height=PAGE_H)
    x_col = 12 * MM
    x_cut = x_col + COL_W + GAP
    rmax = max(RAIN)
    scale = None
    for r_i, r in enumerate(rows):
        y0 = TOP + r_i * (ROW_H + 4 * MM)
        src = fitz.open(r["pdf"])
        W = src[0].rect.width
        need = (r["bed_y"] + BELOW_BED_M * S) - (r["yhigh"] - 8.0 * S)   # v1.6: fit by height too
        k = min(CUT_W / W, ROW_H / need)                # page pt per base pt
        vis_h = ROW_H / k                               # base pt shown
        yb = min(src[0].rect.height, r["bed_y"] + BELOW_BED_M * S)
        yt = max(0, yb - vis_h)
        if r["yhigh"] < yt:
            log("FLAG %s: ground up to %.1f m above the row's top is cut off" % (r["key"], (yt - r["yhigh"]) / S))
        page.show_pdf_page(fitz.Rect(x_cut, y0 + ROW_H - (yb - yt) * k, x_cut + W * k, y0 + ROW_H), src, 0,
                           clip=fitz.Rect(0, yt, W, yb))
        scale = 500.0 / k
        # column: season, months, rain bars, depths
        text(page, x_col, y0 + 6 * MM, r["name"], 11, TITLE, True)
        text(page, x_col, y0 + 10.5 * MM, r["months"], 7, GREY)
        bw, bx0, bbase, bhmax = 9 * MM, x_col + 2 * MM, y0 + ROW_H - 14 * MM, 30 * MM
        text(page, x_col, y0 + 15 * MM, "RAIN mm", 5.5, GREY)
        sh = page.new_shape()
        for j, m in enumerate(r["mi"]):
            bx = bx0 + j * (bw + 4 * MM)
            h = RAIN[m] / rmax * bhmax
            sh.draw_rect(fitz.Rect(bx, bbase - h, bx + bw, bbase))
        sh.finish(fill=rgb(LIGHT), color=None)
        sh.commit()
        for j, m in enumerate(r["mi"]):
            bx = bx0 + j * (bw + 4 * MM)
            h = RAIN[m] / rmax * bhmax
            text(page, bx, bbase - h - 1.2 * MM, "%.0f" % RAIN[m], 6)
            text(page, bx, bbase + 3.5 * MM, MON[m], 6, GREY)
        text(page, x_col, bbase + 8.5 * MM, "WATER %.2f m OVER THE BED" % r["dep"], 6.5, INK, True)
        text(page, x_col, bbase + 12 * MM, r["sub"], 5.5, GREY)
        src.close()
    # scale bar under the last row: 0 - 25 - 50 m
    yb = TOP + len(rows) * (ROW_H + 4 * MM) + 2 * MM
    k = 500.0 / scale
    sh = page.new_shape()
    for i, (a, b) in enumerate([(0, 25), (25, 50)]):
        sh.draw_rect(fitz.Rect(x_cut + a * S * k, yb, x_cut + b * S * k, yb + 1.2 * MM))
        sh.finish(fill=rgb(INK) if i == 0 else rgb("FFFFFF"), color=rgb(INK), width=0.15 * MM)
    sh.commit()
    for v in (0, 25, 50):
        text(page, x_cut + v * S * k - 1 * MM, yb + 4.5 * MM, "%d" % v, 6)
    text(page, x_cut + 50 * S * k + 3 * MM, yb + 1.5 * MM, "m   cut %s   1:%d" % (CUT, round(scale)), 6, GREY)
    doc.save(os.path.join(OUT, "Seasons_cut.pdf"), deflate=True)
    open(os.path.join(OUT, "Seasons_cut.svg"), "w", encoding="utf-8").write(page.get_svg_image(text_as_path=False))
    page.get_pixmap(dpi=150).save(os.path.join(OUT, "Seasons_cut.png"))
    log("sheet: %d rows, cut at 1:%d, written %s" % (len(rows), round(scale), os.path.join(OUT, "Seasons_cut.pdf")))


if __name__ == "__main__":
    main()
