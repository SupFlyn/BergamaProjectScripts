# -*- coding: utf-8 -*-
"""Bergama node sections POST-PRODUCTION v1.6 (23 Dec 2026): the 12 Archicad node cuts (bergama_node_sections_v1_1.py,
1:500 vector PDFs) turned into board sections in Aras's FINAL palette. Runs OUTSIDE Archicad (Python 3 + PyMuPDF +
numpy; scipy used when present).

Aras 13 Dec: "do their post production too" (13:54 UTC); people in the 1:500 node sections = BLACK SILHOUETTES only,
trees etc. replaced in post (12:46 UTC); people, trees and sky only from his UEBAN_AST.svg, from the PR II example only
ground mask, birds, drainage wall, water plants (03:00-03:24 UTC); everything in the FINAL palette
(palette_final_2026-12-13/PALETTE_FINAL.md, 15:48 UTC: titles 856259, lines 383A3E).

NEW IN v1.6 (Aras 23 Dec 11:36 UTC "Colour scheme needs to be proper and should be applied to every single drawing",
  12:25 UTC "We can copy the colourscheme directly out of it" = his reference board; 12:26 one fixed pen per element): each
  path is coloured by its ARCHICAD LAYER (kept in the published PDF) from kit/Data/element_pens_v7.json: plants the two
  greens, water blue grey, existing buildings grey, new buildings white, site pieces by brightness, ground black. The ground
  line = the model's own cut edges (terrain, pit fill, river bed, cut paving and steps on it), the water = the model's cut
  winter water with its level; ground levels at both ends and at the lowest point (survey m). Only the drawing's own box is
  read (before, the logos of the A3 master sheet made every section 500 mm high). Trees = the Archicad plants in the table's
  greens (--trees asset puts the UEBAN_AST trees back). Sky = soft gradient of the table. Tried on the 12 cuts of 13 Dec.
NEW IN v1.5 (Aras 14 Dec 04:39-04:41 UTC: "use archicad human ... only use same type of human we already have in other
  plns", card "Archicad silhouettes like other plns", no re-cut): the people are the personal boards' Archicad 2D figures,
  pasted as VECTOR from the figure sheet sections\\FIG.pdf (bergama_node_sections_v1_2.py --figures), true 1:500 size,
  same places as before (flat ground, not water, not in a building). Without FIG.pdf: FLAG and the UEBAN walkers as v1.4.
NEW IN v1.4 (Aras 13 Dec 20:56 UTC "for master file we'll have black silhouettes on nodes except 1-5-6"):
  in N2, N3 and N4 every Archicad fill and line above the ground that is not planting is drawn BLACK (one silhouette);
  N1, N5, N6 keep the full coloured section (the personal buildings). Ground, water, trees, people as before.
  --colour-all turns the silhouettes off.
NEW IN v1.3 (13 Dec 20:5x UTC, v1.2 still FLAGGED N1-A 242.5 m drawn vs 230 m: only 1 frame path left out, other
  black lines outside the cut, e.g. story level lines, still set the width): when the width is still more than 3 m off
  the content box, the image is trimmed to the earth hatch (Archicad's ground cut pattern = where the cut really is).
NEW IN v1.2 (13 Dec 20:3x UTC, v1.1 run FLAGGED every cut "drawn width > content box", e.g. N2 195 m vs 150 m):
  the layout drawing FRAME (black axis-aligned lines on the outer edge: 390 / 485 mm wide) was read as section content.
  It set the image width (flat made-up ground past both cut ends) and the sky height (frame top = ~180 m of sky).
  Now the frame is left out: width = the section's own black lines (log says OK when within 3 m of the content box),
  sky = SKY_M over the highest real thing. Birds OFF by default (the kit ex027 png carries a stock-site watermark
  box); --birds puts them back. Else = v1.1.
NEW IN v1.1 (Aras 13 Dec 17:13 UTC "change all the board color like the newest critics I gave"; 9-colour palette of
pen table v6, palette_final_2026-12-13/PEN_TABLE_v6.md): fills to the 9 colours + plain greys, cut line 333333,
other lines 4D4D4D / 8C8C8C, ground = plain cut fill B3B3B3 (no hatch), water A3B1C6, trees in the only green A6A69D
(lightened toward D2C4B5), birds 4D4D4D; people stay black silhouettes (Aras 12:46 UTC). Else = v1.

Per cut N1-A ... N6-B, at true 1:500 (2 mm per m):
  sky      UEBAN_AST's larger sky picture behind everything
  above    every Archicad path above the ground, recoloured to the nearest palette colour (fills), lines 383A3E / neutrals
  trees    Archicad trees (green fills more than 1.5 m over the ground, grouped along the cut, 2.5 m or taller) taken out,
           each replaced by a UEBAN_AST tree of the same height and width, tinted to the palette sage / khaki
  ground   Archicad's earth hatch and everything under the ground line taken out; the ground drawn as one fill
           (plain cut fill B3B3B3) GROUND_D m deep under the lowest ground point, cut line 333333 0.25 mm
  river    where Archicad cut a body that runs to the bottom of the model (the green river-body strips) the fill is
           palette water A3B1C6 instead of ground (FLAG in the log: drawn from the cut body, no water level data)
  people   black UEBAN_AST walkers 1.75 m tall on flat ground (slope < 8 %) every PEOPLE_M (varied by a fixed seed per
           cut), never on water, never inside a building (a drawn fill 1 m over the ground there)
  birds    one PR II example flock (ex027) in the sky, 25 m wide
Inputs:  Downloads\\Bergama\\output\\urban_board\\sections\\N?-?.pdf + sections_v1_1.json (node sections v1.1)
         kit folder (--kit, default Downloads\\Bergama\\input\\section_kit\\): UEBAN_AST.svg, ex027*.png (birds)
Outputs: Downloads\\Bergama\\output\\urban_board\\sections_post\\N?-?.pdf / .svg / .png (150 dpi preview)
         + post_v1.json (ground profile, trees, people per cut). Log: logs\\node_sections_post_v1_<time>.txt
  py -3 bergama_node_sections_post_v1_6.py [--only N1-A,N6-B] [--sec DIR] [--out DIR] [--kit <folder>] [--birds] [--colour-all] [--no-people]
"""
import glob, hashlib, io, json, math, os, random, re, sys, time

import numpy as np
try:
    import pymupdf as fitz
except ImportError:
    import fitz
from PIL import Image

VERSION = "v1.6"
ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
SEC = sys.argv[sys.argv.index("--sec") + 1] if "--sec" in sys.argv else os.path.join(ROOT, *(("Assets",) if os.path.isdir(os.path.join(ROOT, "Assets", "output", "urban_board")) else ()), "output", "urban_board", "sections")
OUT = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(ROOT, *(("Assets",) if os.path.isdir(os.path.join(ROOT, "Assets", "output", "urban_board")) else ()), "output", "urban_board", "sections_post")
KDATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Data")
EL = dict((e["key"], e) for e in json.load(open(os.path.join(KDATA, "element_pens_v7.json"), encoding="utf-8"))["elements"])
TXT = dict((e["key"], e["min_mm"]) for e in json.load(open(os.path.join(KDATA, "text_sizes_v1.json"), encoding="utf-8"))["sizes"])
CACHE = os.path.join(ROOT, "cached", "section_post")
LOGD = os.path.join(ROOT, "logs")
KIT = sys.argv[sys.argv.index("--kit") + 1] if "--kit" in sys.argv else os.path.join(ROOT, "input", "section_kit")
S = 72.0 / 25.4 * 1000.0 / 500.0        # pt per model metre at 1:500
BIN = 0.25                               # m, ground profile step
GROUND_D = 9.0                           # m of ground under the lowest ground point (ASSUMED: a look setting)
SKY_M = 6.0                              # m of sky over the highest drawn thing
PEOPLE_M = 22.0                          # m between people, on average (ASSUMED: a look setting)
PERSON_H = 1.75                          # m
CUT_PEN = (0xA2 / 255.0, 0xA2 / 255.0, 0x33 / 255.0)     # pen of the site meshes' cut edges in the master
CUT_PEN2 = (0x3D / 255.0, 0xAD / 255.0, 0x99 / 255.0)    # pen of the slabs' cut edges
STEP_M = 2.5                             # m: cut slabs, steps and banks up to this high over the ground count as cut ground
TREES = sys.argv[sys.argv.index("--trees") + 1] if "--trees" in sys.argv else "archicad"   # or "asset" = UEBAN_AST trees
SLOT_M = 3.0                             # m: dips narrower than this and over 1 m deep are gaps in the model
PIT_M = 14.0                             # m: a dip in the cut ground under a new building up to this wide = its foundation pit
TREE_MIN_H = 2.5                         # m: lower green groups are bushes and stay as drawn
# v1.6: the one colour table of all sheets
LINE, GROUND, WATER = EL["cut"]["line"], EL["ground"]["fill"][0], EL["water"]["fill"][0]
WCUT = EL["ground"]["mm"]["1:500"] * 72 / 25.4
SKY = EL["sky"]["fill"]
SIL_NODES = () if "--colour-all" in sys.argv else ("N2", "N3", "N4")   # existing town: one grey (v1.4: black)
TREE_DARK, TREE_LIGHT = EL["tree"]["fill"][0], EL["lawn"]["fill"][0]
BIRD = EL["edge"]["line"]
MAXW = 0.13 * 72 / 25.4                  # v1.1 (Aras 17:14 "thin, light lines ... never bold"): Archicad lines capped at 0.13 mm
LOG = []


def log(s):
    LOG.append(s)
    print(s, flush=True)


def rgb(h):
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))




def hsv(c):
    r, g, b = c[:3]
    mx, mn = max(r, g, b), min(r, g, b)
    if mx == mn:
        return 0.0, 0.0, mx
    if mx == r:
        h = (g - b) / (mx - mn) % 6
    elif mx == g:
        h = (b - r) / (mx - mn) + 2
    else:
        h = (r - g) / (mx - mn) + 4
    return h * 60.0, (mx - mn) / mx, mx


def surface(c):
    """v1.6: Archicad surface colour (shaded) -> the colour of its element: plants two greens, water, timber, everything else
    grey by brightness (nearest RGB turned light grey walls into the water blue)"""
    h, s_, v = hsv(c)
    lum = 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
    if v < 0.2:
        return rgb(LINE)
    if is_green(c):
        return rgb(TREE_DARK if lum < 0.55 else TREE_LIGHT)
    if s_ >= 0.12 and 170 <= h <= 260:
        return rgb(WATER if h <= 200 else EL["glass"]["fill"][0])
    if s_ >= 0.3 and 20 <= h <= 48:
        return rgb(EL["deck"]["fill"][0])
    return rgb(EL["proposed" if lum > 0.8 else "paving" if lum > 0.6 else "existing" if lum > 0.4 else "shadow"]["fill"][0])


def is_green(c):
    if not c:
        return False
    h, s, v = hsv(c)
    return 55 <= h <= 170 and s > 0.25


# ---------------- assets ----------------
def labels(mask):
    try:
        from scipy import ndimage
        lab, n = ndimage.label(mask)
        return lab, n
    except ImportError:                       # small two-pass union-find fallback
        h, w = mask.shape
        lab = np.zeros((h, w), np.int32)
        par = [0]

        def find(a):
            while par[a] != a:
                par[a] = par[par[a]]
                a = par[a]
            return a
        n = 0
        for y in range(h):
            for x in range(w):
                if not mask[y, x]:
                    continue
                up = lab[y - 1, x] if y else 0
                lf = lab[y, x - 1] if x else 0
                if up and lf:
                    a, b = find(up), find(lf)
                    lab[y, x] = min(a, b)
                    par[max(a, b)] = min(a, b)
                elif up or lf:
                    lab[y, x] = up or lf
                else:
                    n += 1
                    par.append(n)
                    lab[y, x] = n
        for y in range(h):
            for x in range(w):
                if lab[y, x]:
                    lab[y, x] = find(lab[y, x])
        return lab, n


def sprites():
    """people (black) + trees (tinted) from UEBAN_AST.svg, cached as PNGs; sky = its larger embedded picture"""
    os.makedirs(CACHE, exist_ok=True)
    idx = os.path.join(CACHE, "sprites.json")
    ast = os.path.join(KIT, "UEBAN_AST.svg")
    if not os.path.exists(ast):
        raise SystemExit("STOP: %s missing (copy UEBAN_AST.svg + ex027 birds png into the kit folder)" % ast)
    sig = "%d_%d" % (os.path.getsize(ast), int(os.path.getmtime(ast)))
    if os.path.exists(idx):
        j = json.load(open(idx))
        if j.get("sig") == sig:
            return j
    page = fitz.open(ast)[0]
    W, H = page.rect.width, page.rect.height
    Z = 0.6
    out = {"sig": sig, "people": [], "trees": [], "sky": None}
    # people: the block of plain standing / walking figures (bottom left of the sheet, Aras's layout 13 Dec 04:00 UTC)
    for name, reg, kind in (("people", (0.0, 0.60, 0.245, 1.0), "dark"), ("trees", (0.0, 0.0, 0.198, 0.32), "green")):
        clip = fitz.Rect(W * reg[0], H * reg[1], W * reg[2], H * reg[3])
        pm = page.get_pixmap(matrix=fitz.Matrix(Z, Z), clip=clip, alpha=True)
        a = np.frombuffer(pm.samples, np.uint8).reshape(pm.height, pm.width, pm.n).copy()
        al = a[..., 3] > 40
        lum = a[..., :3].mean(2)
        mask = al & (lum < 70) if kind == "dark" else al & (a[..., 1].astype(int) > a[..., 2].astype(int) - 5) & (lum < 235)
        # join the pieces of one figure / tree: grow the mask a little before labelling
        grow = mask.copy()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0)):
            grow |= np.roll(np.roll(mask, dy, 0), dx, 1)
        lab, n = labels(grow)
        for i in range(1, n + 1):
            ys, xs = np.nonzero(lab == i)
            if len(ys) < 150:
                continue
            y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            h, w = y1 - y0, x1 - x0
            if kind == "dark" and not (1.8 <= h / float(w) <= 5.0 and h > 40):
                continue
            if kind == "green" and not (h > 40 and w > 25):
                continue
            sub = a[y0:y1, x0:x1].copy()
            keep = (lab[y0:y1, x0:x1] == i) & mask[y0:y1, x0:x1]
            img = np.zeros((h, w, 4), np.uint8)
            if kind == "dark":
                img[..., 3] = np.where(keep, sub[..., 3], 0)          # pure black silhouette
            else:
                t = (sub[..., :3].mean(2) / 255.0)[..., None]
                d_, l_ = np.array(rgb(TREE_DARK)) * 255, np.array(rgb(TREE_LIGHT)) * 255
                img[..., :3] = (d_ + (l_ - d_) * t).astype(np.uint8)
                img[..., 3] = np.where(keep | (sub[..., 3] > 40) & (lab[y0:y1, x0:x1] == i), sub[..., 3], 0)
            fn = os.path.join(CACHE, "%s_%03d.png" % (name[:-1], len(out[name])))
            Image.fromarray(img, "RGBA").save(fn)
            out[name].append({"png": fn, "w": int(w), "h": int(h)})
    # sky: the larger embedded picture of UEBAN_AST
    raw = open(ast, encoding="utf-8", errors="ignore").read()
    pics = re.findall(r'xlink:href="data:image/(png|jpe?g);base64,([^"]+)"', raw) or re.findall(r'href="data:image/(png|jpe?g);base64,([^"]+)"', raw)
    if pics:
        import base64
        ext, b = max(pics, key=lambda p: len(p[1]))
        fn = os.path.join(CACHE, "sky." + ("png" if ext == "png" else "jpg"))
        open(fn, "wb").write(base64.b64decode(b))
        out["sky"] = fn
    json.dump(out, open(idx, "w"), indent=1)
    log("sprites from UEBAN_AST: %d people, %d trees, sky %s" % (len(out["people"]), len(out["trees"]), bool(out["sky"])))
    return out


# ---------------- one cut ----------------
def shift_item(it, ox, oy):
    def P(p):
        return fitz.Point(p.x - ox, p.y - oy)
    k = it[0]
    if k == "l":
        return ("l", P(it[1]), P(it[2]))
    if k == "re":
        r = it[1]
        return ("re", fitz.Rect(r.x0 - ox, r.y0 - oy, r.x1 - ox, r.y1 - oy))
    if k == "qu":
        q = it[1]
        return ("qu", fitz.Quad(P(q.ul), P(q.ur), P(q.ll), P(q.lr)))
    if k == "c":
        return ("c", P(it[1]), P(it[2]), P(it[3]), P(it[4]))
    return None


def draw_path(sh, d, ox, oy, color, fill):
    n = 0
    for it in d["items"]:
        it = shift_item(it, ox, oy)
        if not it:
            continue
        k = it[0]
        if k == "l":
            sh.draw_line(it[1], it[2])
        elif k == "re":
            sh.draw_rect(it[1])
        elif k == "qu":
            sh.draw_quad(it[1])
        elif k == "c":
            sh.draw_bezier(it[1], it[2], it[3], it[4])
        n += 1
    if n:
        sh.finish(color=color, fill=fill, width=min(d.get("width") or 0.25, MAXW), even_odd=bool(d.get("even_odd")),
                  closePath=bool(d.get("closePath")), fill_opacity=d.get("fill_opacity") or 1.0,
                  stroke_opacity=d.get("stroke_opacity") or 1.0, lineCap=0, lineJoin=1)


def is_hatch(d):
    if d["type"] != "s" or len(d["items"]) != 1 or d["items"][0][0] != "l":
        return False
    a, b = d["items"][0][1], d["items"][0][2]
    ang = math.degrees(math.atan2(b.y - a.y, b.x - a.x)) % 180
    return 38 <= ang <= 52 or 128 <= ang <= 142


def element(layer):
    """v1.6: Archicad layer of a path (kept in the published PDF) -> element of the colour table"""
    l = (layer or "").lower()
    for k, ws in (("plant", ("greenery",)), ("water", ("bga water",)), ("river", ("river",)), ("soil", ("terrain", "pit fill")),
                  ("street", ("streets",)), ("old", ("buildings", "bridges", "bg reg")), ("zone", ("zone", "mahal")),
                  ("site", ("proposal", "bga other")), ("things", ("furniture", "mobilya"))):
        if any(w in l for w in ws):
            return k
    return "new"                                   # Structural / Shell / Interior ... = the personal buildings


def colours(d, flat_old):
    """(line, fill) of one path by its element"""
    e, c, f = d["el"], d.get("color"), d.get("fill")
    lum = lambda q: 0.3 * q[0] + 0.59 * q[1] + 0.11 * q[2]
    E = lambda k: rgb(EL[k]["fill"][0])
    ln = None if c is None else rgb(EL["edge"]["line"])
    if e == "plant" or (f is not None and is_green(f)):
        return (None if c is None else rgb(EL["tree"]["line"])), (None if f is None else E("tree" if lum(f) < 0.62 and max(f) < 0.99 else "lawn"))
    if e == "water":
        return (None if c is None else rgb(EL["water"]["line"])), (None if f is None else E("water"))
    if e == "old":
        return ln, (None if f is None else E("existing" if flat_old or lum(f) > 0.6 else "shadow"))
    if e == "soil":
        return ln, (None if f is None else E("lawn"))
    if e == "zone":
        return None, (None if f is None else E("room_circ"))
    if e in ("street", "river"):
        return ln, (None if f is None else E("paving" if lum(f) > 0.6 else "existing"))
    if c is not None and e == "new" and lum(c) < 0.25:
        ln = rgb(LINE)
    return ln, (None if f is None else surface(f))


def runs(rs, gap):
    """x ranges covered by the boxes, gaps up to `gap` closed"""
    out = []
    for r in sorted(rs, key=lambda q: q.x0):
        if out and r.x0 <= out[-1][1] + gap:
            out[-1][1] = max(out[-1][1], r.x1)
        else:
            out.append([r.x0, r.x1])
    return out


def hull(ps):
    ps = sorted(set((round(q.x, 2), round(q.y, 2)) for q in ps))
    def half(z):
        h = []
        for q in z:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (q[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(q)
        return h[:-1]
    return half(ps) + half(ps[::-1])


def is_cut(d, pens=None):
    """the pen Archicad gives the cut edge of the site meshes (ground, pit fill, river bed, water)"""
    c = d.get("color")
    return d["type"] == "s" and c is not None and any(max(abs(a - b) for a, b in zip(c, q)) < 0.02 for q in pens or (CUT_PEN,))


def raise_to(prof, xs_, d, okay):
    """profile = the higher of itself and the straight lines of path d, where okay(old y, new y, bins) says so"""
    for it in d["items"]:
        if it[0] != "l":
            continue
        a, b = sorted((it[1], it[2]), key=lambda q: q.x)
        i0, i1 = np.searchsorted(xs_, a.x - 0.01), np.searchsorted(xs_, b.x + 0.01)
        if i1 > i0:
            y = a.y + np.clip((xs_[i0:i1] - a.x) / max(b.x - a.x, 1e-6), 0, 1) * (b.y - a.y)
            prof[i0:i1] = np.where((y < prof[i0:i1]) & okay(prof[i0:i1], y, slice(i0, i1)), y, prof[i0:i1])


def cut(key, meta, sp, rnd):
    src = fitz.open(os.path.join(SEC, key + ".pdf"))
    pg = src[0]
    cb = meta["content_box_m"]                     # model m (section plane x, z)
    R = pg.rect                                    # the drawing's own box; the rest is the A3 master sheet's frame and logos
    ds = [d for d in pg.get_drawings() if d["rect"].y1 > 1 and d["rect"].y0 < R.height - 1 and d["rect"].x1 > 1
          and d["rect"].x0 < R.width - 1 and d["rect"].width < 0.97 * R.width]
    if not ds:
        log("FLAG %s: nothing drawn: skipped" % key)
        return None
    for d in ds:
        d["el"] = element(d.get("layer"))
    YB, YT = max(d["rect"].y1 for d in ds), min(d["rect"].y0 for d in ds)      # the content box's lower and upper edge
    if abs((YB - YT) / S - (cb[3] - cb[1])) > 0.5:
        log("FLAG %s: drawn height %.1f m vs content box %.1f m: the levels are not safe" % (key, (YB - YT) / S, cb[3] - cb[1]))
    edge = [d for d in ds if d["el"] in ("soil", "river") and is_cut(d)]
    if not edge:
        log("FLAG %s: no cut ground found (pen %s on the terrain layers): skipped" % (key, CUT_PEN))
        return None
    X0, X1 = min(d["rect"].x0 for d in edge), max(d["rect"].x1 for d in edge)
    L = (X1 - X0) / S
    log("%s%s: %.1f m drawn vs content box %.1f m" % ("" if abs(L - (cb[2] - cb[0])) <= 3 else "FLAG ", key, L, cb[2] - cb[0]))
    # ground line = the top of the cut edges of terrain, pit fill and river bed at every BIN
    nb = int(round(L / BIN)) + 1
    prof = np.full(nb, np.inf)
    xs_ = X0 + np.arange(nb) * (X1 - X0) / (nb - 1)
    for d in edge:
        raise_to(prof, xs_, d, lambda o, n, q: True)
    prof[prof > YB - 2.0 * S] = np.inf             # only the model's underside there: a hole in the ground (under a building)
    ok = np.isfinite(prof)
    if ok.sum() < 3:
        log("FLAG %s: no ground line: skipped" % key)
        return None
    flat = np.interp(np.arange(nb), np.nonzero(ok)[0], prof[ok])
    for d in ds:                                   # in a hole: the top of the ground body standing behind it
        r = d["rect"]
        if d["el"] == "soil" and d.get("fill") and YB - r.y1 < 1.0 * S and r.height > 8.0 * S:
            i0, i1 = np.searchsorted(xs_, r.x0), np.searchsorted(xs_, r.x1)
            seg = prof[i0:i1]
            seg[~np.isfinite(seg)] = r.y0
    prof = np.where(ok, prof, np.minimum(np.where(np.isfinite(prof), prof, np.inf), flat))
    if (~ok).any():
        log("%s: %.1f m without a cut ground edge: straight line or the ground body behind, the higher one" % (key, (~ok).sum() * BIN))
    def closed(wide):                              # the ground line with every dip narrower than `wide` filled
        w_ = int(wide / BIN / 2)
        q = np.array([prof[max(0, i - w_):i + w_ + 1].min() for i in range(nb)])
        return np.array([q[max(0, i - w_):i + w_ + 1].max() for i in range(nb)])
    q = closed(SLOT_M)                             # a gap between two site pieces, not ground
    if (prof - q > 1.0 * S).any():
        log("%s: %.1f m of narrow deep gaps in the model's ground closed" % (key, (prof - q > 1.0 * S).sum() * BIN))
    prof = np.where(prof - q > 1.0 * S, q, prof)
    for x0_, x1_ in runs([d["rect"] for d in ds if d["el"] == "new" and d["rect"].width > 3 * S], 1.0 * S):   # foundation pits under
        i0, i1 = np.searchsorted(xs_, x0_), np.searchsorted(xs_, x1_)                                          # the new buildings
        prof[i0:i1 + 1] = np.minimum(prof, closed(PIT_M))[i0:i1 + 1]
    xb = lambda x: max(0, min(nb - 1, int(round((x - X0) / (X1 - X0) * (nb - 1)))))
    g = lambda x: prof[xb(x)]
    wt = np.full(nb, np.inf)                       # the model's cut water surface at every BIN, where it lies over the bed
    wline = [d for d in ds if d["el"] == "water" and is_cut(d, (CUT_PEN, CUT_PEN2)) and d["rect"].height < 0.3 * S]
    for d in wline:
        raise_to(wt, xs_, d, lambda o, n, q: n < prof[q] - 0.02 * S)
    wet = np.isfinite(wt)
    bed, dry = prof.copy(), ~wet                   # cut paving, steps and banks standing on the ground: one black body with it
    for d in ds:
        if d["el"] in ("site", "street", "river") and is_cut(d, (CUT_PEN, CUT_PEN2)):
            raise_to(prof, xs_, d, lambda o, n, q: dry[q] & (bed[q] - n < STEP_M * S))
    # everything that shows over the ground line; earth and gravel patterns out
    above, cutwater = [], []
    for d in ds:
        r = d["rect"]
        if r.x1 < X0 or r.x0 > X1 or (d["type"] == "s" and d["el"] in ("soil", "river") and (is_hatch(d) or d["items"][0][0] == "c" or is_cut(d))):
            continue
        i0, i1 = xb(r.x0), xb(r.x1)
        if r.y0 > prof[i0:i1 + 1].max() - 0.02 * S:
            continue
        if d["el"] == "water" and d.get("fill") and max(d["fill"]) < 0.05:
            cutwater.append(d)
        else:
            above.append(d)
    bodies = []                                    # cut walls: the hatch -> one body, existing buildings grey, walls of the site black
    for e_, c_ in (("old", rgb(EL["shadow"]["fill"][0])), ("street", rgb(LINE)), ("site", rgb(LINE))):
        hat = [d for d in above if d["el"] == e_ and is_hatch(d)]
        for x0_, x1_ in runs([d["rect"] for d in hat], 0.15 * S):
            h_ = hull([q for d in hat if x0_ <= d["rect"].x0 <= x1_ for q in d["items"][0][1:3]])
            if len(h_) > 2:
                bodies.append((h_, c_))
    above = [d for d in above if not (d["el"] in ("old", "street", "site") and is_hatch(d))]
    if not above:
        log("FLAG %s: nothing above the ground" % key)
        return None
    gy_low = prof.max() + GROUND_D * S
    top = min(min(d["rect"].y0 for d in above), prof.min()) - SKY_M * S
    ox, oy = X0, top
    Wp, Hp = X1 - X0, gy_low - top
    # trees: Archicad plants of 2.5 m and more, grouped along the cut, for --trees asset
    trees, drop = [], set()
    if TREES == "asset":
        groups = []
        for d in sorted((q for q in above if q["el"] == "plant" and q["rect"].y1 < g((q["rect"].x0 + q["rect"].x1) / 2) + 0.5 * S), key=lambda q: q["rect"].x0):
            if groups and d["rect"].x0 <= groups[-1]["x1"]:
                gg = groups[-1]
                gg["x1"], gg["y0"] = max(gg["x1"], d["rect"].x1), min(gg["y0"], d["rect"].y0)
                gg["ids"].add(id(d))
            else:
                groups.append({"x0": d["rect"].x0, "x1": d["rect"].x1, "y0": d["rect"].y0, "ids": {id(d)}})
        for gg in groups:
            cx = (gg["x0"] + gg["x1"]) / 2
            h_m = (g(cx) - gg["y0"]) / S
            if h_m >= TREE_MIN_H:
                drop |= gg["ids"]
                trees.append({"x_m": round((cx - X0) / S, 2), "h_m": round(h_m, 2), "w_m": round((gg["x1"] - gg["x0"]) / S, 2), "base": g(cx)})
    # page
    doc = fitz.open()
    page = doc.new_page(width=Wp, height=Hp)
    sh = page.new_shape()                          # v1.6: sky as a soft gradient, blue grey on top to warm at the ground
    sk, nsk = [rgb(h) for h in SKY], 80
    hz = float(prof.max() - oy)
    for q in range(nsk):
        v = q / (nsk - 1.0) * (len(sk) - 1)
        a_, f_ = sk[min(int(v), len(sk) - 2)], v - min(int(v), len(sk) - 2)
        b_ = sk[min(int(v), len(sk) - 2) + 1]
        c_ = tuple(1 - 0.55 * (1 - (m + (n - m) * f_)) for m, n in zip(a_, b_))        # 45 % toward white: the drawing leads
        sh.draw_rect(fitz.Rect(0, hz * q / nsk, Wp, hz * (q + 1) / nsk + 0.5))
        sh.finish(fill=c_, color=None)
    sh.commit()
    sh = page.new_shape()
    n_keep = 0
    for d in above:
        if id(d) in drop:
            continue
        col, fill = colours(d, key[:2] in SIL_NODES)
        draw_path(sh, d, ox, oy, col, fill)
        n_keep += 1
        if n_keep % 2000 == 0:                     # one long shape gets slower with every path
            sh.commit()
            sh = page.new_shape()
    for h_, c_ in bodies:
        sh.draw_polyline([fitz.Point(a - ox, b - oy) for a, b in h_])
        sh.finish(fill=c_, color=rgb(EL["existing"]["line"]), width=MAXW, closePath=True)
    sh.commit()
    for t_ in trees:                               # trees from UEBAN_AST
        if not sp["trees"]:
            break
        s_ = sp["trees"][rnd.randrange(len(sp["trees"]))]
        h = t_["h_m"] * S
        w = max(t_["w_m"] * S, h * s_["w"] / float(s_["h"]) * 0.8)
        cx = X0 + t_["x_m"] * S - ox
        page.insert_image(fitz.Rect(cx - w / 2, t_["base"] - oy - h, cx + w / 2, t_["base"] - oy), filename=s_["png"],
                          keep_proportion=False)
    # the cut water, then the cut ground over everything that stands behind it, the cut line last
    xs = [float(x) - ox for x in xs_]
    pts = [fitz.Point(xs[k], prof[k] - oy) for k in range(nb)]
    sh = page.new_shape()
    for d in cutwater:
        draw_path(sh, d, ox, oy, None, rgb(WATER))
    sh.draw_polyline(pts + [fitz.Point(xs[-1], Hp), fitz.Point(xs[0], Hp)])
    sh.finish(fill=rgb(GROUND), color=None, closePath=True)
    sh.draw_polyline(pts)
    sh.finish(color=rgb(LINE), width=WCUT, closePath=False)
    for d in wline:
        if d["rect"].y1 < g((d["rect"].x0 + d["rect"].x1) / 2):
            draw_path(sh, d, ox, oy, rgb(EL["water"]["line"]), None)
    sh.commit()
    zw = cb[1] + (YB - wt[wet]) / S
    if wet.any():
        log("%s: water %.1f m wide, surface %+.2f to %+.2f, up to %.2f m deep (the model's winter water)" % (
            key, wet.sum() * BIN, zw.min(), zw.max(), (prof[wet] - wt[wet]).max() / S))
    # people: flat ground, not water, not inside a building
    people = []
    solid = [d["rect"] for d in above if d.get("fill") and id(d) not in drop and not is_green(d["fill"])
             and max(d["fill"]) < 0.97 and d["rect"].height > 2.5 * S]
    x = rnd.uniform(4, PEOPLE_M)
    while x < L - 3 and (sp["people"] or FIGS["clips"]) and "--no-people" not in sys.argv:   # v1.5b: Aras 04:45 "dont put human"
        i = int(x / BIN)
        i0, i1 = max(0, i - 2), min(nb - 1, i + 2)
        slope = abs(prof[i1] - prof[i0]) / S / ((i1 - i0) * BIN or 1)
        px = X0 + x * S
        foot = prof[i]
        inside = any(r.x0 <= px <= r.x1 and r.y0 <= foot - 1.0 * S <= r.y1 for r in solid)
        if slope < 0.08 and not wet[i] and not inside:
            if FIGS["clips"]:                      # v1.5: an Archicad figure, vector, its own true size
                c = FIGS["clips"][rnd.randrange(len(FIGS["clips"]))]
                page.show_pdf_page(fitz.Rect(px - ox - c.width / 2, foot - oy - c.height, px - ox + c.width / 2, foot - oy),
                                   FIGS["doc"], 0, clip=c)
            else:
                s_ = sp["people"][rnd.randrange(len(sp["people"]))]
                h = PERSON_H * S
                w = h * s_["w"] / float(s_["h"])
                page.insert_image(fitz.Rect(px - ox - w / 2, foot - oy - h, px - ox + w / 2, foot - oy), filename=s_["png"],
                                  keep_proportion=False)
            people.append(round(x, 1))
        x += PEOPLE_M * rnd.uniform(0.6, 1.4)
    # birds
    bird = (glob.glob(os.path.join(KIT, "ex027*.png")) + glob.glob(os.path.join(KIT, "birds", "ex027*.png")))
    if bird and "--birds" not in sys.argv:
        bird = []
        log("%s: birds off (v1.2 default: kit png has a watermark box; --birds to use it)" % key)
    if bird:
        bw = 25.0 * S
        bx = rnd.uniform(0.1, 0.7) * Wp
        im = Image.open(bird[0]).convert("RGBA")
        a = np.array(im)
        a[..., 3] = np.where(a[..., :3].mean(2) < 120, 255, 0).astype(np.uint8)   # the dark birds only (kit png has a grey ground)
        a[..., :3] = [int(BIRD[i:i + 2], 16) for i in (0, 2, 4)]
        buf = io.BytesIO()
        Image.fromarray(a, "RGBA").save(buf, "PNG")
        page.insert_image(fitz.Rect(bx, 0.15 * Hp, bx + bw, 0.15 * Hp + bw * im.height / im.width), stream=buf.getvalue())
    # v1.6: ground levels, survey m (page y -> height: the model's lowest point = content box y0)
    ff = next((q for q in (r"C:\Windows\Fonts\arial.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf") if os.path.isfile(q)), None)
    lev = []
    if ff:
        fs = TXT["drawing_label"] / 0.716 * 72 / 25.4
        fnt = fitz.Font(fontfile=ff)
        lo = int(prof.argmax())
        m_ = int(round(2.0 / BIN))
        for i in (m_, lo, nb - 1 - m_):
            z_ = cb[1] + (YB - prof[i]) / S
            tx = ["%+.2f" % z_] + (["winter water %+.2f" % (cb[1] + (YB - wt[i]) / S)] if i == lo and wet[i] else [])
            w = max(fnt.text_length(q, fs) for q in tx)
            x_ = min(max(xs[i], w / 2 + 4), Wp - w / 2 - 4)
            k0, k1 = xb(x_ + ox - w / 2), xb(x_ + ox + w / 2)
            if i != lo and abs(xs[lo] - x_) < w + 40:
                continue
            y_ = prof[i] - oy + 3.0 * 72 / 25.4
            page.draw_polyline([fitz.Point(xs[i], y_ - 2.6 * 72 / 25.4), fitz.Point(xs[i] - 3, y_), fitz.Point(xs[i] + 3, y_), fitz.Point(xs[i], y_ - 2.6 * 72 / 25.4)],
                               color=(1, 1, 1), fill=(1, 1, 1), width=0.2)
            y_ = max(y_, prof[k0:k1 + 1].max() - oy + 2)
            for q, t_ in enumerate(tx):
                page.insert_text(fitz.Point(x_ - fnt.text_length(t_, fs) / 2, y_ + (0.716 + 1.25 * q) * fs + 2.5), t_, fontsize=fs, fontname="FR", fontfile=ff, color=(1, 1, 1))
            lev.append([round((xs[i]) / S, 1), round(z_, 2)])
    else:
        log("FLAG %s: no Arial, levels left out" % key)
    os.makedirs(OUT, exist_ok=True)
    doc.save(os.path.join(OUT, key + ".pdf"), deflate=True)
    open(os.path.join(OUT, key + ".svg"), "w", encoding="utf-8").write(page.get_svg_image(text_as_path=False))
    page.get_pixmap(dpi=150).save(os.path.join(OUT, key + ".png"))
    doc.close()
    if key[:2] in SIL_NODES:
        log("%s: existing town in one grey (v1.6)" % key)
    log("%s: %.0f x %.0f mm, %d of %d Archicad paths kept, trees replaced %d, people %d" % (
        key, Wp / 72 * 25.4, Hp / 72 * 25.4, n_keep, len(ds), len(trees), len(people)))
    return {"width_mm": round(Wp / 72 * 25.4, 1), "height_mm": round(Hp / 72 * 25.4, 1),
            "ground_top_m_from_frame_top": [round((v - oy) / S, 2) for v in prof[::8]],
            "trees": [{k: v for k, v in t_.items() if k != "base"} for t_ in trees], "people_x_m": people,
            "water_m": round(wet.sum() * BIN, 1), "water_level_m": [round(float(zw.min()), 2), round(float(zw.max()), 2)] if wet.any() else None, "levels_x_z_m": lev}


FIGS = {"doc": None, "clips": []}


def load_figures():
    """v1.5: the Archicad figures on sections\\FIG.pdf: drawn paths grouped along x (gap > 0.5 m), 1.0-2.4 m tall"""
    fp = os.path.join(SEC, "FIG.pdf")
    if not os.path.exists(fp):
        log("FLAG %s missing: people = UEBAN walkers (v1.4)" % fp)
        return
    d = fitz.open(fp)
    pg = d[0]
    rs = [q["rect"] for q in pg.get_drawings() if q.get("rect") and q["rect"].width < 3.0 * S and q["rect"].intersects(pg.rect)]
    rs.sort(key=lambda r: r.x0)
    groups = []
    for r in rs:
        if groups and r.x0 <= groups[-1].x1 + 0.5 * S:
            groups[-1] |= r
        else:
            groups.append(fitz.Rect(r))
    clips = [g for g in groups if 1.0 * S <= g.height <= 2.4 * S]
    FIGS["doc"], FIGS["clips"] = d, clips
    log("Archicad figures from FIG.pdf: %d (heights %s m)" % (len(clips), ", ".join("%.2f" % (c.height / S) for c in clips)))


def main():
    os.makedirs(LOGD, exist_ok=True)
    log("Bergama node sections post-production %s  %s" % (VERSION, time.strftime("%Y-%m-%d %H:%M:%S")))
    mf = next(q for q in (os.path.join(SEC, "sections_%s.json" % v) for v in ("v1_3", "v1_2", "v1_1")) if os.path.exists(q))
    meta = json.load(open(mf, encoding="utf-8"))["cuts"]
    only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
    sp = sprites()
    if "--no-people" not in sys.argv:
        load_figures()
    else:
        log("--no-people: no people in the sections (Aras 14 Dec 04:45 UTC \"dont put human\")")
    res = {}
    try:
        for k in sorted(meta):
            if only and k not in only:
                continue
            if not os.path.exists(os.path.join(SEC, k + ".pdf")):
                log("FLAG %s: no PDF" % k)
                continue
            rnd = random.Random(int(hashlib.md5(k.encode()).hexdigest()[:8], 16))
            try:
                res[k] = cut(k, meta[k], sp, rnd)
            except Exception as ex:
                log("FLAG %s: %s" % (k, str(ex)[:300]))
    finally:
        os.makedirs(OUT, exist_ok=True)
        json.dump({"version": VERSION, "cuts": res}, open(os.path.join(OUT, "post_v1_6.json"), "w"), indent=1)
        with open(os.path.join(LOGD, "node_sections_post_v1_6_%s.txt" % time.strftime("%Y-%m-%d_%H%M")), "w", encoding="utf-8") as f:
            f.write("\n".join(LOG))


if __name__ == "__main__":
    main()
