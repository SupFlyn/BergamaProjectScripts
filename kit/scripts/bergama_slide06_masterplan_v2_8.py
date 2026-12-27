# -*- coding: utf-8 -*-
"""Bergama Group 6: SLIDE 06 MASTERPLAN v1 (15 Nov 2026): slide 6, the masterplan of the whole working area with
the six node frames N1-N6 and the 12 section lines, on one A3 landscape.

Aras 15 Nov 16:15 UTC: "here is the newest and latest masterplan svg use it and replace it where needed"; 14:45 UTC
"we gonna use masterplan svg as the base of the maps" + the working-area dash as the topmost line; 17:06 UTC "pull
inside of the working area exactly from .svg like cut and paste" (pages_common v3.34 pc_masterplan pastes master.svg
inside the working area); 14:46 UTC section marks in Archicad's marker look (pc_cut_mark); 14 Nov 15:27 UTC one A3
per slide. Brief (ARCH 4410 PR II): slide 6 = 1:1,000 with the N1-N6 frames and the 12 section lines; the 2.8 km
strip is 2.8 m long at 1:1,000, so on one A3 it is drawn at the smallest round scale that fits (logged and printed
on the sheet as it is; FLAG).

Draws  the base map (MapBase, the quiet page look) under his masterplan (master.svg via the MasterplanBase cache,
       pasted inside the working area), the node frames (Data/section_lines.json "nodes", accent C07A2E, name at
       the frame), the 12 cuts (section_lines.json "lines", pc_cut_mark: A across the stream looks downstream, B
       along the bank looks at the stream), the working-area dash on top (pc_write), title, legend, north, scale bar.
Writes output/bergama_slide06_masterplan/Slide06_Masterplan.pdf + .svg + review/ PNGs; output/presentation/6.pdf.
Reads  Data/bergama_pages_common.py and what it reads (MapBase + MasterplanBase caches), Data/section_lines.json,
       Data/selinos_centreline.json (through pc_selinos_line).
"""
import os, re, json, math, time

VERSION = "v2.8"   # v2.8 (Aras 16 Nov 03:34-03:43 UTC): each node pin at its section_lines.json "pin" (where its A and B lines cross; v9), the zoom frames centred there; v2.7 (v2.6 run 16 Nov 01:23 UTC: the masterplan is now a placed print, so no vector piece gave the legend its colours and all 9 texture rows were left out): each texture row falls back to the colour of his own legend picture (sampled 15 Nov, AcBuild MAT) when the page has no vector piece of it;   # v2.6 (Aras 16 Nov 00:57 "place this pins over masterplan in correct places" + his pin picture): his pin: a coloured disc with N# in white, a short point down to a small white ring at the node place (the middle of the working area, v2.3), one colour per node as in his picture; drawn on top of the masterplan   # v2.5 v2.5 (Aras 16 Nov 00:47 "masterplan is no where near the svg ... the white mask outside of our working area is lost. node pins are really really awful"): his masterplan placed whole inside each frame (no cut to the working area), so his own white mask shows; node pins -> a small dark circle with N# in white, names dark   # v2.4 v2.4 (Aras 16 Nov 00:39 "node's zoom ins are not displaying anything" + screenshot: blank white inside the working area): each close-up gets its own masterplan stand-in colour and its own placement (pages_common places one masterplan print per page, at the strip's place); review PNGs made again after   # v2.3 v2.3 (Aras 16 Nov 00:32 "take node pins into the working area and in the middle width wise"): each pin sits in the working area, halfway across its width, on the line through the node centre square to the Selinos centreline   # v2.2 v2.2 (Aras 15 Nov 23:25 "from masterplan page remove the node areas just have those nodes as pins"): no N1-N6 frame rectangles (strip and close-ups); a pin at each node centre (mean of its frame corners), its name above it on the strip; legend row "node N1-N6" with the pin   # v2.1 v2.1 (Aras 15 Nov 23:10 "fix slide 6"; run FLAGs: 2 legend rows cut off, 4 section marks outside the frame): legend rows closer (pitch from the rows that must fit, 4.6-5.5 mm); every cut mark clipped to its panel inset by its name width so triangle and name stay inside (NO OVERFLOW)   # v2 v2 (Aras 15 Nov 20:29 UTC "just putting masterplan would leave most of the page empty"; his rule NEVER SPLIT A DRAWING): the whole strip stays ONE drawing across the top; under it N1-N6 close-ups from the same master.svg at one larger scale (CLOSE_DEN, 3 x 2), each centred where its A and B cuts cross, with its frame and its two cuts; legend column at the right with his texture legend (colours as drawn on the page), north arrow and both scale bars
SLIDE = 6
GH_LABEL = "Slide06"
OUT_FOLDER = "bergama_slide06_masterplan"
LOG_NAME = "bergama_slide06_masterplan_log.txt"
GH_INPUTS = {}
COMMON = os.path.join("Data", "bergama_pages_common.py")
LINES_JSON = os.path.join("Data", "section_lines.json")
BERGAMA_ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
OUT_DIR = os.path.join(BERGAMA_ROOT, "output", OUT_FOLDER)
LOG_DIR = os.path.join(BERGAMA_ROOT, "logs")
NAME = "Slide06_Masterplan"
PAGE = (420.0, 297.0)                # A3 landscape, mm
MARGIN, TITLE_H = 12.0, 20.0         # mm: sheet margin; title band above the map
ACC = "C07A2E"                       # our moves (DIAGRAM_STYLE rule 5), as the node frames on the node pages
MB_LAYERS = {"ground", "areas", "parks", "contours", "streets", "water", "walls", "buildings", "bridges", "trees"}
BRIEF_DEN = 1000                     # the brief's scale for slide 6
CLOSE_DEN = 2500                     # v2: the node close-ups (3 x the strip's 1:7,500)
LEG_W, GAP = 88.0, 6.0               # v2: legend column width; gap between panels (mm)
# v2: his texture legend (Aras 15 Nov 18:12-18:17 UTC) -> the masterplan layer it is drawn from on this page
# v2.7: median colours of his legend pictures (15 Nov 18:12-18:16 UTC, as AcBuild MAT); river = his river tile
TEX_PIC = {u"river": ("A7B2BA", None), u"bridges": ("928D8B", None), u"historic buildings": ("B56D61", None),
           u"our buildings (blue = glass)": ("F7F7F7", "989BAD"), u"timber decks": ("BAA89A", None),
           u"shading canopies": ("F4F4F4", "818282"), u"reed beds": ("707D56", None),
           u"stepped terraces into the river": ("E5DFD7", "6F6D6A"), u"stone paving at the water": ("CECFCE", None)}
TEX_LEGEND = ((u"river", ("su", "ana_su")), (u"bridges", ("kopruler",)), (u"historic buildings", ("heritage", "kizil_avlu")),
              (u"our buildings (blue = glass)", ("desings",)), (u"timber decks", ("teras",)),
              (u"shading canopies", ("kanopi",)), (u"reed beds", ("su_bitkii",)),
              (u"stepped terraces into the river", ("begum_su_merdiven",)), (u"stone paving at the water", ("iskele_kenari",)))


PIN_COL = dict(N1="5E7C57", N2="4C8788", N3="C26E51", N4="C48A51", N5="679494", N6="617C5B")   # v2.6: read off his
                                                     # pin picture (16 Nov 00:57 UTC), one colour per node


def pin_(G, x, y, txt, col, r=1.8):
    """v2.6: his pin: the small white ring sits on the node place (x, y); a disc of radius r 1.33 r above it with the
    N# in white; a short point joins them (proportions as his picture)"""
    circ = lambda cx, cy, rr: [(cx + rr * math.cos(2 * math.pi * k / 32.0), cy + rr * math.sin(2 * math.pi * k / 32.0))
                               for k in range(32)]
    cy = y + 1.33 * r
    tail = [(x - 0.32 * r, cy - 0.9 * r), (x + 0.32 * r, cy - 0.9 * r), (x, y + 0.42 * r)]
    return [G["P_"]([tail], col, None, 0.0, "node_pins"), G["P_"]([circ(x, cy, r)], col, None, 0.0, "node_pins"),
            G["P_"]([circ(x, y, 0.27 * r)], "FFFFFF", col, max(0.15, 0.13 * r), "node_pins"),
            G["pc_text_c"](txt, x, cy, r * 0.95, "FFFFFF", "node_pins")]


def whole_mp(items, G):
    """v2.5: his masterplan stand-in cut to the frame only (not the working area): his file as drawn, white mask too"""
    out = []
    for it_ in items:
        if it_[0] == "poly" and it_[6] == u"mp/master_print" and len(it_) > 9 and it_[9] == G["PC_CLIP_WA"]:
            it_ = tuple(it_[:9]) + (G["PC_CLIP"],) + tuple(it_[10:])
        out.append(it_)
    return out


def wa_mid(G, c, log):
    """v2.3: the middle of the working area across its width at node centre c (survey m): the line through c square to
    the Selinos centreline cut by the working-area rings (Basemap cache calisma); the inside run holding c, else the
    nearest one; c itself (FLAG) when nothing is read"""
    try:
        with open(os.path.join(G["pc_root"](), G["PC_STUDY_CACHE"]), encoding="utf-8") as f:
            cal = [R for R in (json.load(f).get("calisma") or []) if len(R) >= 3]
    except Exception as ex:
        log.append(u"FLAG node pins: working area not read (%s): pins at the frame centres" % ex)
        return c
    CL = G["pc_selinos_line"]()
    i = min(range(len(CL)), key=lambda j: G["pc_dist"](CL[j], c))
    a, b = CL[max(i - 1, 0)], CL[min(i + 1, len(CL) - 1)]
    L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
    nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L        # square to the stream
    ss = []
    for R in cal:
        for p, q in zip(R, R[1:] + R[:1]):
            ex_, ey_ = q[0] - p[0], q[1] - p[1]
            den = nx * ey_ - ny * ex_
            if abs(den) < 1e-12:
                continue
            wx, wy = p[0] - c[0], p[1] - c[1]
            u = (nx * wy - ny * wx) / den                 # along the edge
            if 0.0 <= u < 1.0:
                ss.append((wx * ey_ - wy * ex_) / den)    # along the normal from c
    ss.sort()
    runs = [(ss[k], ss[k + 1]) for k in range(0, len(ss) - 1, 2)]
    if not runs:
        log.append(u"FLAG node pins: no working-area edge across the node: pin at the frame centre")
        return c
    r = min(runs, key=lambda t: 0.0 if t[0] <= 0.0 <= t[1] else min(abs(t[0]), abs(t[1])))
    m = (r[0] + r[1]) / 2.0
    return (c[0] + nx * m, c[1] + ny * m)


def load_common():
    p = os.path.join(BERGAMA_ROOT, COMMON)
    if not os.path.isfile(p):
        raise RuntimeError(u"%s missing: run Bergama.bat once (the kit copies it), then press again" % p)
    ns = {"__name__": "bergama_pages_common"}
    with open(p, encoding="utf-8") as f:
        exec(compile(f.read(), p, "exec"), ns)
    return ns


def main():
    t0 = time.time()
    log = []
    G = load_common()
    lib = G["pc_lib"](log)
    D = G["pc_data"](log)
    K = dict(D["key"])
    INK, tm, tw = K["ink"], K["text_mm"], lib["text_w"]
    L_, P_, T_ = G["L_"], G["P_"], G["T_"]
    M0 = G["pc_site_map"](1000, log)
    den = int(math.ceil(M0.F.w * 1000.0 / (PAGE[0] - 2 * MARGIN) / 500.0) * 500)
    M = G["pc_site_map"](den, log)
    M.x0 = (PAGE[0] - M.mw) / 2.0
    M.y0 = PAGE[1] - MARGIN - TITLE_H - M.mh
    M.w, M.h = PAGE
    M.box = (M.x0, M.y0, M.x0 + M.mw, M.y0 + M.mh)
    log.append(u"FLAG scale: the brief asks 1:%s; the %.0f m strip fits one A3 at 1:%s (%.0f x %.0f mm), so it is "
               u"drawn and labelled 1:%s" % (format(BRIEF_DEN, ",d"), M.F.w, format(den, ",d"), M.mw, M.mh,
                                             format(den, ",d")))
    sk = G["pc_stroke_k"](M.mw, M.mh, log, u"masterplan")
    T = M.T
    # base map + his masterplan inside the working area
    MB = G["pc_mapbase"](M, K, log, MB_LAYERS, {"lc_light": 0.8, "water_hatch": None})
    items = MB[0]
    items += whole_mp(G["pc_masterplan"](M, log), G)   # v2.5: whole, his white mask included
    items += G["pc_study"](M, K, log)
    # node frames
    with open(os.path.join(BERGAMA_ROOT, LINES_JSON), encoding="utf-8") as f:
        SL = json.load(f)
    lw_f = G["pc_stroke"](0.5, sk)
    PIN = {}
    for nd, v in sorted(SL["nodes"].items()):          # v2.2: a pin per node, no frame
        if v.get("pin"):                                 # v2.8 (Aras 03:43 "use them"): where its A and B lines cross
            PIN[nd] = tuple(v["pin"])
        else:
            PIN[nd] = wa_mid(G, (sum(q[0] for q in v["corners"]) / len(v["corners"]),
                                 sum(q[1] for q in v["corners"]) / len(v["corners"])), log)   # v2.3: mid working area
        c_ = T(PIN[nd])
        items += pin_(G, c_[0], c_[1], nd, PIN_COL.get(nd, INK))
        top = (min(max(c_[0], M.box[0] + 15.0), M.box[2] - 15.0), min(c_[1] + 5.0, M.box[3] - 4.0))
        items.append(T_(v["name"], top[0], top[1], tm["label"], INK, "node_pins", False, "C"))
    log.append(u"node pins (section_lines pin, else mid working area): %s" % u", ".join(u"%s %.0f,%.0f" % (k, q[0], q[1]) for k, q in sorted(PIN.items())))
    log.append(u"node pins: %s (section_lines.json %s)" % (u", ".join(sorted(SL["nodes"])), SL["what"][:3]))
    # section lines
    CL = G["pc_selinos_line"]()
    n_cut = 0
    for nm, (a, b) in sorted(SL["lines"].items()):
        mid = ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
        i = min(range(len(CL)), key=lambda j: G["pc_dist"](CL[j], mid))
        if nm.endswith(u"-A"):                            # across the stream: looking downstream
            j = min(i + 1, len(CL) - 1)
            i0 = j - 1
            dl = (CL[j][0] - CL[i0][0], CL[j][1] - CL[i0][1])
        else:                                             # along the bank: looking at the stream
            dl = (CL[i][0] - mid[0], CL[i][1] - mid[1])
        q0, q1 = T(mid), T((mid[0] + dl[0], mid[1] + dl[1]))
        pad_, bx_ = tw(nm, tm["label"], False) + 3.5, M.box   # v2.1: triangle + name stay inside the strip frame
        M.box = (bx_[0] + pad_, bx_[1] + pad_, bx_[2] - pad_, bx_[3] - pad_)
        runs = M.clip([T(a), T(b)])
        M.box = bx_
        if not runs:
            log.append(u"FLAG %s: no room for its mark inside the strip frame: left out" % nm)
            continue
        items += G["pc_cut_mark"](runs[0][0], runs[-1][-1], (q1[0] - q0[0], q1[1] - q0[1]), nm, layer="section_names",
                                  ts=tm["label"])
        n_cut += 1
    log.append(u"section lines: %d (A across the stream looks downstream, B along the bank looks at the stream)" % n_cut)
    # v2: N1-N6 close-ups under the strip, one larger scale, each a window of the same master.svg (never a split)
    clips = {"map": [[[(M.box[0], M.box[1]), (M.box[2], M.box[1]), (M.box[2], M.box[3]), (M.box[0], M.box[3])]]]}
    if getattr(M, "wa", None):
        clips["map_wa"] = clips["map"] + [[list(R) for R in M.wa]]
    pw = (PAGE[0] - 2 * MARGIN - LEG_W - 3 * GAP) / 3.0
    top_ = M.box[1] - 2 * GAP
    ph = (top_ - MARGIN - 2 * 5.0 - GAP) / 2.0
    n_p, n_drop = 0, [0]
    CLOSE_MP = []                                        # v2.4: (stand-in colour, placement) per close-up

    def inside_(it_, bx):
        if it_[0] == "text":
            return bx[0] <= it_[2] <= bx[2] and bx[1] <= it_[3] <= bx[3]
        pts = [q for R in it_[1] for q in R] if it_[0] == "poly" else it_[1] if it_[0] == "line" else []
        return bool(pts) and all(bx[0] - 0.1 <= q[0] <= bx[2] + 0.1 and bx[1] - 0.1 <= q[1] <= bx[3] + 0.1 for q in pts)
    for i_, (nd, v) in enumerate(sorted(SL["nodes"].items())[:6]):
        cx_ = MARGIN + (i_ % 3) * (pw + GAP)
        cy_ = top_ - 5.0 - ph - (i_ // 3) * (ph + 5.0 + GAP)
        Mi = G["pc_site_map"](CLOSE_DEN, log)
        ln_ = [SL["lines"].get(nd + u"-A"), SL["lines"].get(nd + u"-B")]
        cen = None
        if ln_[0] and ln_[1]:                            # where his two cuts cross
            (a1, a2), (b1, b2) = ln_
            d1, d2 = (a2[0] - a1[0], a2[1] - a1[1]), (b2[0] - b1[0], b2[1] - b1[1])
            den_ = d1[0] * d2[1] - d1[1] * d2[0]
            if abs(den_) > 1e-9:
                t_ = ((b1[0] - a1[0]) * d2[1] - (b1[1] - a1[1]) * d2[0]) / den_
                cen = (a1[0] + t_ * d1[0], a1[1] + t_ * d1[1])
        if cen is None:
            cen = (sum(q[0] for q in v["corners"]) / len(v["corners"]), sum(q[1] for q in v["corners"]) / len(v["corners"]))
        q_ = Mi.T(cen)
        Mi.x0 += cx_ + pw / 2.0 - q_[0]
        Mi.y0 += cy_ + ph / 2.0 - q_[1]
        Mi.w, Mi.h = PAGE
        Mi.box = (cx_, cy_, cx_ + pw, cy_ + ph)
        pid = u"n%d" % (i_ + 1)
        sub = G["pc_mapbase"](Mi, K, log, MB_LAYERS, {"lc_light": 0.8, "water_hatch": None})[0]
        mk_ = u"0103%02X" % (6 + i_)                     # v2.4: this window's own stand-in colour
        mk0_, G["PC_MP_MARK"] = G["PC_MP_MARK"], mk_
        sub += whole_mp(G["pc_masterplan"](Mi, log), G)   # v2.5
        G["PC_MP_MARK"] = mk0_
        if getattr(Mi, "mp_place", None):
            CLOSE_MP.append((mk_, Mi.mp_place))
        sub += G["pc_study"](Mi, K, log)
        ren = {"map": pid, "map_wa": pid + u"_wa"}
        for it_ in sub:                                  # the window's own clips
            it_ = list(it_)
            j_ = 9 if it_[0] == "poly" and len(it_) > 9 else 4 if it_[0] == "line" else None
            if j_ is not None and it_[j_] in ren:
                it_[j_] = ren[it_[j_]]
            elif not inside_(it_, Mi.box):               # an unclipped piece of the whole site: only what is in
                n_drop[0] += 1                           # this window
                continue
            items.append(tuple(it_))
        ring_ = [[(Mi.box[0], Mi.box[1]), (Mi.box[2], Mi.box[1]), (Mi.box[2], Mi.box[3]), (Mi.box[0], Mi.box[3])]]
        clips[pid] = [ring_]
        clips[pid + u"_wa"] = [ring_] + [[list(R) for R in getattr(Mi, "wa", None) or []]] if getattr(Mi, "wa", None) else [ring_]
        c_ = Mi.T(PIN[nd])                               # v2.3: the same pin place as on the strip
        if Mi.box[0] + 2.0 <= c_[0] <= Mi.box[2] - 2.0 and Mi.box[1] + 1.0 <= c_[1] <= Mi.box[3] - 6.0:
            items += pin_(G, c_[0], c_[1], nd, PIN_COL.get(nd, INK), 2.2)   # v2.6: his pin
        for nm in (nd + u"-A", nd + u"-B"):
            if nm not in SL["lines"]:
                continue
            a, b = SL["lines"][nm]
            pad_, bx_ = tw(nm, tm["label"], False) + 3.5, Mi.box   # v2.1: triangle + name stay inside the window
            Mi.box = (bx_[0] + pad_, bx_[1] + pad_, bx_[2] - pad_, bx_[3] - pad_)
            runs = Mi.clip([Mi.T(a), Mi.T(b)])
            Mi.box = bx_
            if not runs:
                continue
            p0, p1 = runs[0][0], runs[-1][-1]
            mid = ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
            k_ = min(range(len(CL)), key=lambda j: G["pc_dist"](CL[j], mid))
            if nm.endswith(u"-A"):
                j = min(k_ + 1, len(CL) - 1)
                dl = (CL[j][0] - CL[j - 1][0], CL[j][1] - CL[j - 1][1])
            else:
                dl = (CL[k_][0] - mid[0], CL[k_][1] - mid[1])
            q0, q1 = Mi.T(mid), Mi.T((mid[0] + dl[0], mid[1] + dl[1]))
            items += G["pc_cut_mark"](p0, p1, (q1[0] - q0[0], q1[1] - q0[1]), nm, layer="section_names", ts=tm["label"])
        items.append(T_(u"%s %s" % (nd, v["name"]), cx_, cy_ + ph + 1.4, tm["label"], ACC, "node_frames", True))
        items.append(P_(ring_, None, INK, 0.25, "frame"))
        n_p += 1
    log.append(u"node close-ups: %d windows at 1:%s (%.0f x %.0f mm = %.0f x %.0f m), each centred where its A and B "
               u"cuts cross, the same master.svg as the strip; %d unclipped pieces outside the windows left out" % (n_p, format(CLOSE_DEN, ",d"), pw, ph,
                                                                   pw * CLOSE_DEN / 1000.0, ph * CLOSE_DEN / 1000.0, n_drop[0]))
    # title, legend, north arrow, scale bars
    it = []
    yt = PAGE[1] - MARGIN - tm["title"]
    it.append(T_(u"MASTERPLAN", MARGIN, yt, tm["title"], INK, "title", True))
    it.append(T_(u"The Selinos as a stepped, amphibious bed: the whole working area with the six nodes and the 12 "
                 u"section lines; below, the six nodes closer", MARGIN, yt - tm["sub"] * 1.6, tm["sub"], INK, "title"))
    rows = [(lambda x, y: pin_(G, x, y - 1.6, u"N1", PIN_COL["N1"], 1.5), u"node N1-N6"),
            (lambda x, y: [L_([(x - 4.5, y), (x + 4.5, y)], K["study"][0], K["study"][1], "legend", (2.4, 0.8))],
             u"working area"),
            (lambda x, y: G["pc_cut_mark"]((x - 4.5, y), (x + 4.5, y), (0.0, 1.0), u"", layer="legend",
                                           ts=tm["legend"]), u"section line (arrows: the way it looks)")]
    drawn = {}                                           # v2: colour of each legend layer AS DRAWN on this page
    for it_ in items:
        if it_[0] == "poly" and isinstance(it_[6], str) and it_[6].startswith(u"mp/"):
            for w_ in it_[6][3:].split(u"/"):
                if w_ not in drawn and (it_[2] or it_[3]):
                    drawn[w_] = (it_[2], it_[3])
    miss_ = []
    for label, keys in TEX_LEGEND:
        c_ = next((drawn[k_] for k_ in keys if k_ in drawn), None) or TEX_PIC.get(label)   # v2.7
        if c_ is None:
            miss_.append(label)
            continue
        rows.append((lambda x, y, c=c_: [P_([[(x - 4.5, y - 2.0), (x + 4.5, y - 2.0), (x + 4.5, y + 2.0), (x - 4.5, y + 2.0)]],
                                            c[0], c[1] or K["grey_line"], 0.15, "legend")], label))
    if miss_:
        log.append(u"FLAG legend: not drawn on this page, so not in the legend: %s" % u", ".join(miss_))
    rows += G["pc_mb_legend"]([r_ for r_ in MB[1] if u"WorldCover" not in r_[2]], K)
    lx = PAGE[0] - MARGIN - LEG_W
    y = top_ - 2.0
    pitch = max(4.6, min(5.5, (y - MARGIN - 40.0) / max(1, len(rows) - 1)))   # v2.1: every row fits when it can
    for draw, label in rows:
        if y < MARGIN + 40.0 - 0.01:                      # v2.1: tolerance for the exact pitch
            log.append(u"FLAG legend: %d row(s) did not fit the column" % (len(rows) - rows.index((draw, label))))
            break
        it += draw(lx + 5.0, y + 1.0)
        it.append(T_(label, lx + 13.0, y, tm["legend"], INK, "legend"))
        y -= pitch
    cx, cy, r = lx + 8.0, MARGIN + 28.0, 5.5
    it += G["pc_north_items"](cx, cy, r, M.north, INK)
    for row_, (dd, nm_) in enumerate(((den, u"strip"), (CLOSE_DEN, u"close-ups"))):
        bar = 100.0 if dd <= 2500 else 250.0 if dd <= 6000 else 500.0
        Lb, xb, yb = bar * 1000.0 / dd, lx + 2.0, MARGIN + 12.0 - row_ * 9.0
        for i in range(4):
            it.append(P_([[(xb + Lb * i / 4, yb), (xb + Lb * (i + 1) / 4, yb), (xb + Lb * (i + 1) / 4, yb + 1.4),
                           (xb + Lb * i / 4, yb + 1.4)]], INK if i % 2 == 0 else "FFFFFF", INK, 0.15, "north_scale"))
        it.append(T_(u"0", xb, yb - 3.0, 2.0, INK, "north_scale", False, "C"))
        it.append(T_(u"%d m" % bar, xb + Lb, yb - 3.0, 2.0, INK, "north_scale", False, "C"))
        it.append(T_(u"%s 1:%s" % (nm_, format(dd, ",d")), xb + Lb + 6.0, yb, 2.8, INK, "north_scale", True))
    it.append(P_([[(M.box[0], M.box[1]), (M.box[2], M.box[1]), (M.box[2], M.box[3]), (M.box[0], M.box[3])]], None,
                 INK, 0.25, "frame"))
    if tw(u"MASTERPLAN", tm["title"], True) > PAGE[0]:
        log.append(u"FLAG title wider than the sheet")
    items += it
    M.box = (MARGIN, MARGIN, PAGE[0] - MARGIN, PAGE[1] - MARGIN)   # v2: the frame check over the whole sheet
    paths = G["pc_write"](lib, M, items, OUT_DIR, NAME, u"Masterplan, 1:%d" % den, log, clips=clips)
    pdfs = [p_ for p_ in paths if p_.lower().endswith(".pdf")]

    class _MP(object):                                   # v2.4: one close-up's placement for pc_mp_place
        pass
    mk0_ = G["PC_MP_MARK"]
    for mk_, place_ in CLOSE_MP:
        G["PC_MP_MARK"] = mk_
        m_ = _MP()
        m_.mp_place, m_.h, m_.w = place_, M.h, M.w
        G["pc_mp_place"](paths, m_, log)
    G["PC_MP_MARK"] = mk0_
    log.append(u"close-ups: masterplan print placed in %d of 6 windows" % len(CLOSE_MP))
    if CLOSE_MP and pdfs:
        G["pc_review"](pdfs[0], os.path.join(OUT_DIR, "review"), log)   # the review PNGs again, with the close-ups
    if pdfs:
        G["pc_present"](pdfs[0], SLIDE, log)
    flags = [l for l in log if l.startswith(u"FLAG")]
    return u"%s\n%s %s, %d FLAG line(s), %.1f s" % (u"\n".join(log), GH_LABEL, VERSION, len(flags), time.time() - t0)


# ---- Grasshopper wiring (same in every script) ----
def chain_fire(v, key):
    if isinstance(v, (list, tuple)):
        v = next((x for x in v if x is not None), None)
    s = str(v) if v is not None else ""
    if not s.startswith("done "):
        return False
    try:
        import scriptcontext as _scx
        try:
            key = key + ":" + str(ghenv.Component.InstanceGuid)              # noqa: F821
        except Exception:
            pass
        if _scx.sticky.get(key) == s:
            return False
        _scx.sticky[key] = s
        return True
    except Exception:
        return False


def done_text(ran, ok, secs):
    return ("done " if ok else "ERROR ") + time.strftime("%H:%M:%S") + ".%02d" % int((time.time() % 1) * 100) + \
        " · %.0f s" % secs if ran else None


def write_log(text):
    try:
        os.makedirs(LOG_DIR, exist_ok=True)
        with open(os.path.join(LOG_DIR, LOG_NAME), "w", encoding="utf-8") as f:
            f.write(text)
    except Exception:
        pass
    return text


if "ghenv" in globals():
    import scriptcontext as _sc
    _k = "bergama_" + OUT_FOLDER
    try:
        _k += ":" + str(ghenv.Component.InstanceGuid)   # noqa: F821
    except Exception:
        pass
    _pressed = any(v is True for k, v in list(globals().items())
                   if not k.startswith("_") and isinstance(v, bool) and k not in ("True", "False", "done")) or \
        any(chain_fire(v, _k + "_chain") for k, v in list(globals().items()) if not k.startswith("_") and k != "done" and isinstance(v, str))
    if _pressed:
        _t0 = time.time()
        try:
            _res = main()
        except Exception as _ex:
            import traceback as _tb
            _res = "ERROR: %s: %s\n%s" % (type(_ex).__name__, _ex, _tb.format_exc()[-900:])
        _sc.sticky[_k + "_log"] = write_log(_res)
        _sc.sticky[_k + "_status"] = ("ERROR" if _res.startswith("ERROR") else
                                      time.strftime("%H:%M") + " · %.0f s" % (time.time() - _t0))
        _sc.sticky[_k + "_done"] = done_text(True, not _res.startswith("ERROR"), time.time() - _t0)
        _sc.sticky[_k + "_ver"] = VERSION
    if _sc.sticky.get(_k + "_ver") != VERSION:
        for _s in ("_log", "_status", "_done"):
            _sc.sticky.pop(_k + _s, None)
    done = _sc.sticky.get(_k + "_done", "idle")
    log = _sc.sticky.get(_k + "_log", "Press the Button to export to " + OUT_DIR)
    print(log)
    try:
        ghenv.Component.Message = GH_LABEL + " " + VERSION + " · " + _sc.sticky.get(_k + "_status", "idle")  # noqa: F821
    except Exception:
        pass
