# -*- coding: utf-8 -*-
# CURRENT VERSION: bergama_proposal_sections_v24.py = v24 (11 Nov 2026, round 9 Part SM: p12 panels at their R9 frames 195 x 103, each sketch the largest that fits, key map W1-W4 at 106 x 22 with the one key-map legend, element numbers as S1 badges, names table r9); v22 (5 Nov 2026, round 7 S5: W1-W4 key map = SON page8 module at SON13's 109.2 x 22.0 frame, panels printed at a fixed 194.8 x 92.0 mm (r06_S02 grid, never fitted), R6 page12 overlap labels moved, see NEW IN v22); v21 (4 Nov 2026, layout rework L5: every sketch label goes to the booklet as an item, nothing left out, see NEW IN v21); v20 (4 Nov 2026, round 6 S6: page p12 = the 28 Oct 4-in-1 SKETCH page restored as booklet items, see NEW IN v20); v19.1 fix 2 Nov: key map run warnings; v19 (2 Nov 2026, round 5 S9: booklet items, see NEW IN v19; v18.1 1 Nov 2026: every layout check that stopped the run (text size, lines, column width, rows, legend room) is a WARNING line and an orange warning; 6.00 pt no longer counts as under 6.0; v18: text collisions are orange warnings with one WARNING line each, the run goes on (Aras 1 Nov 17:11 + 18:52); v17: what changed: the NEW IN / VERSION notes below)
"""BERGAMA PROPOSAL SECTIONS v4 (2026-10-25): Group 6's four proposals in section, upstream to downstream, in the
water board's hand-drawn section style (Aras 25 Oct 11:38-11:45: "we want section from each proposal just like our
water board sections"; "the style of waterboard sections were really really good you can do it somewhere else").
For the studio session of 26.10.2026: "Sections: Illustrating the spatial relationships and key design decisions."

NEW IN v24 (11 Nov 2026, round 9 Part SM; BRIEF §5 p12 "Four SKETCH panels, each at the largest size that fits its
195 x 103 cell; key map W1-W4 per G9-5", PLAN §cause b6/b7, c1, d5, f2, g1; not run: Aras 11 Nov 17:44 "no test runs"):
  * Panels: PS_PANEL_MM = the R9 frame p12.3-p12.6 (195 x 103) less the booklet's box head (number + title row 4.5 mm,
    the one-line purpose caption 2.3 mm, 1 mm gap) = 195 x 95.2 mm; each sketch at its OWN largest factor that fits
    that box (v23: one common factor, so three of the four were smaller than their cell); the words still reach 7 pt
    at the common factor first, so no word gets smaller. Each panel drawing carries frame=p12.<n>; log
    `frame size ps_panel_<n> 195x103`.
  * Key map W1-W4 (G9-5, S4): km_keymap(frame_key="p12.2") at 106 x 22 (base = context mode quieter, streets in
    hierarchy, north inside the top-right corner: north_side gone), km_legend_export = the one key-map legend item
    ps_keymap_p12_legend (R9 frame p12.7 with the legend strip); log lines `keymap p12 roads n= cuts W1,W2,W3,W4`,
    `frame size ps_keymap_p12 106x22`, `names p12 keymap n= of`.
  * Element numbers 1-11 (G9-1, S1): each digit is exported as ONE badge item (ix.badge: disc centre, r_mm, fill,
    white digit, pt) at its disc's centre, so the booklet centres it with bk_centre; the disc colour reads the hue
    table (WAT r1, element 10 CTX r1: the same values as before, no palette override any more).
  * Round 9 shared blocks pasted byte for byte (modules/INTERFACES.md): hue table r9, basemap r9 (chunks A-C), key map
    r9, Ix r9, frames r9. Names table r9 in the Data file (NAMES md5 06f1746b6cc05729b557d9f37713906f).
NEW IN v23 (8 Nov 2026, round 8, L6): p12 panel 3 "Olive (Zeytin), French lavender (Karabaş otu):" split into three short
lines (wording kept) so it ends before "strip water to the garden" at x 62; Data SKETCH_SRC md5 pin updated.
NEW IN v22 (round 7 S5, 5 Nov 2026; BRIEF §6 row 12, G7-3, L1, L6; a feature change):
  * Key map W1-W4 = km_keymap (common/keymap.py v4, the SON page8 code) at PS_KM_MM 109.2 x 22.0 (SON page13's key-map
    size, PLAN §3 row 12: top right [296.8, 27.0]); north outside on the left; no heading; box / PS_KM_SPACE gone.
  * Each panel drawing = PS_PANEL_MM 194.8 x 92.0 mm, PS_FIT (1.0, 1.0): the booklet prints it at that size (r06_S02
    2 x 2 grid under the key map, no empty band); the sketches keep one common factor inside that box. SKETCH (G7-1).
  * L6 (R6 page12 pairs): "ROAD / bridge deck: traffic" in three short lines over the deck; WALKING HUB SQUARE label
    raised (y 84 -> 88) clear of number 9; DEMETER'S GARDEN label x 20 -> 24 clear of "STREET" (data/SKETCH_SRC.py);
    the key-map name pair goes with the old key map.
HOW WE KNOW IT WORKS (v22): "ProposalSections v22" under the component; log "keymap p12 1:<den> ... frame=109.2x22.0"
  and "keymap p12 module cuts=W1,W2,W3,W4 study_closed=1", no "keymap p12: option box ignored"; "section p12 P1 W1
  SKETCH" ... "P4".

NEW IN v21 (layout rework L5, 4 Nov 2026; Aras 19:17-19:18 "make all the scripts just produce the drawings and
  booklet script ... places them"; LAYOUT_PLAN_booklet_places_all.md §3.1; a feature change):
  * declutter() is gone: the script no longer moves a label or leaves one out ("label ... left out (no free place
    near it)" warnings end). Every line of every sketch label is a label item of its panel (role "label", anchor = its
    drawn point in the panel's mm, drawn alignment first), ids ps_panel_<n>_lbl_<g>_<line>; the booklet places them and
    fixes collisions (move, short form, number + side row, smaller). Element numbers (circles 1-11): circle drawn,
    digit = role "badge" (ps_panel_<n>_num_<digit>, the booklet keeps it on its circle).
  * Log per panel: "p12 ps_panel_<n>: labels L (N lines) exported at their drawn points; the booklet places them".
  * One box per drawing (L1, Aras 19:26): panel number = badge "n" (ps_panel_<n>_num, no `at`), title without the
    number = heading, purpose line = caption priority 1, all with drawing=ps_panel_<n>.
  * SKETCH_SRC.py (shared with agriculture) unchanged.
NEW IN v20 (round 6, S6, 4 Nov 2026; BRIEF row 12, Q9, G6-1..G6-10, P-1, P-7, P-12; a feature change):
  * Booklet page p12 "The proposals in section" = refs/targets/r06_S02: four SKETCH panels (1 upstream entry, 2 K4
    bridge · walking hub, 3 K5 bridge · Demeter's Garden + walking hub, 4 downstream reach) restored from the 28 Oct
    code (commit f93d84b, v8.1: draw_concept, declutter, sections + data/SKETCH_SRC.py), exported as items ps_panel_1-4
    (scale-free drawings, one common factor, same extent), titles + purpose lines, one legend strip (hue table, G6-6),
    a small W1-W4 key map (keymap.py v3, P-1), caption "1-11 as in Collect, clean, hold" (CCH_STEPS numbers).
  * 28 Oct values replaced: Q500 words read live from the level table (W1, W3, W4); the rain shares (59.1 %, 7.4 %)
    left out (no shared data file holds the MGM monthly rain); "[n]" -> {src:key} for public sources only.
  * The target's overlaps moved apart (SUB-HUB caption under the cut, steps label short lines, Q500 words over the
    line, panel 3 number 9, panel 4 labels); no hatches (flat water, flat soil, flat tier bands); trees named by species
    in their groups (G6-9, G6-10); every element its own group inside its kind (S2 grp tags).
  * Gone: the true-scale W1-W4 sections, insets, lists and material legend of v17-v19 (parts/70_sections.py).
NEW IN v19 (round 5, S9, 2 Nov 2026; G-R5-12, D9, N3 a, P13.1-P13.4, G-R5-4.6, G-R5-5, D8, A17, C1; a feature change):
  * Produce, the booklet composes: no A0 sheet, no PDF, no page layout. W1-W4 go to ONE booklet page "p13" (p13 + p14
    merged) at 1:500, each cut one true-scale drawing in metres (x across the stream from the cut axis, NE left;
    y level m a.s.l.) with its numbers as badges, its numbered list "Name · reason", its heading, scenario and water-
    level note, its level column (the booklet draws the U04 markers), its zoom inset drawn AGAIN at the inset scale
    (framed on the action by sf_inset_frame) as its own drawing; one key map (key-map module v2: fitted, turned, own
    north), one material legend (solid colours), title, intro, sources. File: Downloads/Bergama/cached/booklet/
    bergama_proposal_sections/items.json. No folder is made under output/.
  * Spans to the cut ends (no 50 m / 38 m breaks at 1:500), never beyond the level table's ends.
  * Widths gone (P13.4): no "8 × 40 cm" steps, no bed width in cm. Bridges the cut sees (common/bridges.py, D8).
  * Log head "<n> warnings" = the WARNING lines; plant log lines printed once (A17).
NEW IN v17 (round 4, S7, 1 Nov 2026; booklet p13 -> p13a + p13b: P13.1-P13.5, D2, D11, G-R4-1..11; a feature change):
  * Two booklet pages at 1:250 (was one at 1:500): crop ps_p1 = p13a (W1, W2), ps_p2 = p13b (W3, W4), one full row
    per cut; the sheet is drawn at the booklet scale (BK_S 1), so every scale word is the printed one; zoom insets at
    1:100 (D11, 2.5 x) with their own scale bars. W3's bazaar side broken at 50 m, W4's at 38 m (break lines).
  * One block per cut (common/block.py): title strip (cut and name, scenario, look direction by place name), the
    drawing, a side column (W1-W3: key map on one row of each page, the "today" line from the level table, the
    numbered list) or a strip under it (W4); level marks outside the drawing's right edge with the 1:250 scale bar.
  * Every zone and element is one marker (common/marker.py) in the colour of what it names, numbered in reading
    order; the list beside repeats them "Name · reason"; the zone strip, bank rows and callout key are gone.
  * One TextPage per page (common/text_place.py): every text registered with the real Arial widths, a collision
    RAISES ("overlap p13a ... collisions 0" in the log). Key map: only the page's two cuts, red R01 symbol, north arrow
    without a plate. Low planting layer on every soft bank; ash left the back mix (lower sky); one people set
    (pen_black). Start-up: common/trigger.py (only a Button press or a new done text starts it).
NEW IN (revision 30 Oct, T6, booklet p12; the version number is set at the end of the revision):
  * D6: the block sits on the A0 sheet at exactly 1:200 (BK_S = 0.4), so the booklet prints it at 1:500 and its scale
    bars read 1:500 (they read 1:1,481: the sheet's words said 1:500 at a non-standard sheet factor).
  * M7 figures at 1.75 m doing what each zone is for, M6 species at sourced heights in mixed wet-to-dry planting, the
    G6 ratios checked (sf_assert_g6, log), the M5 water at average yearly flow with Q100 / Q500, stepping stones.
  * W1: a stone stair down the NE wall into the bed, life in the wet bed, an edge walk and a bike lane. W2: walk, bike
    lane, tree band, people on the steps and at the water. W3: a mixed wet edge up to the commons, herbs at the
    garden wall. W4: crest walk, bike lane and tree corridor, a ramp on a berm to a viewing terrace above Q500, steps
    to the boardwalk. Faded trees behind every cut (R16). Key map on the M4 base with the study area.
  * D1: two sheets from one geometry: Bergama_proposal_sections_A.pdf (style b, vector) and ..._A_style_a.pdf (style
    a, cutouts from Downloads/Bergama/Assets/cutouts/); crops suffixed _a / _b (unsuffixed = b). Legend inside ps_all.
    v13 (Aras 31 Oct, booklet p12): style a only, ONE sheet Bergama_proposal_sections_A.pdf, plain crop ids.
NEW IN v14 (round 2 critique, Aras 31 Oct, booklet p12; R2-A modules): nobody in the water except on stepping stones,
  back trees on the cut ground and never over the water, mixed planting groups on depth layers, designed sky, all
  labels as "Element: reason" callouts with one purpose callout per planting group, the Q500 wash gone (lines stay).
NEW IN v15 (Aras 31 Oct 12:01): W1 redrawn to p.17 F1's layout (path and bike lane under the trees SW, view terrace
  on the NE wall top, reed basins beyond), a way down by sitting steps in three flights with planted landings to a
  railed floor at the water's edge (no straight stair), no blocks in the bed; background houses behind W1-W4; people as
  scenes facing the water.
NEW IN v16 (round 3, Aras 31 Oct, booklet p12: P12.1-P12.5, G2, G3, G15, G16, G17, DATA-1): the key map shows the
  whole study area (fitted, 0.25 pt neatline, labels without leaders: numbers + key) with the material legend beside
  it; cut ends W1 / W1' on the map and under each section (banks by place: Kale side · north bank / bazaar side ·
  south bank); real bridge names, no K-codes; each section measured before it is placed (hard fit inside its cell,
  FLAG when shrunk); no cell frames, white block ground; per cut a scenario in its title, zones named under the
  drawing with a reason (R07), people in front incl. fishing, lying, running, dog walking, trees pushed back and paler,
  street elements (lamps, bollards, bike racks), a quiet sky per cut with a few birds, a 1:200 zoom inset; the
  walled beds (W1, W2) from the surveyed sections (water board data/CUTS.py) with the summer strip on the survey low
  point; log lines FLAG overlap p12, sky variants, plants, fauna, water.
NEW IN v11: assets_2 high-res silhouettes (Aras 30 Oct 06:11, a feature change): the detailed sections draw the
  PhyloPic trees (plane, ash, olive, stone pine) and crops (maize, tomato) of common/hires.py in each section's own
  colours, roots cut at the ground, uniform scale (needs Data/assets_hires.json; without it the old primitives). Page
  13 (W1-W4).
NEW IN v10 (revision 29 Oct, WO-T3b-3, booklet page 13; package C "Page 13", brief 02 §3-§6; a feature change):
  * The four sections are redrawn true to their cuts W1-W4 at 1:500 on the booklet page (parts/70_sections.py): bed,
    bed width, DSİ walls (5.00 m), embankments at their surveyed angle, the loose earth bank, the SW shelf, Q100 and
    Q500 all from the level module (common/levels.py), banks, hatches and steps from section_parts, every species at
    its true size from plants (D6: chaste tree + plane in the café beds, no fig or citrus; D2: common reed only in
    lined basins above Q500), figures placed by what they do (_p13_fig, the one swap point). Scale bar beside each.
  * The key map is a strip across the top of the page, outside every section's panel, showing only W1-W4 on the
    topographic basemap, each cut named with its section's badge and name. The sketch engine is no longer included.
NEW IN v9 (MIRAQUA 28 Oct, booklet revision v4: F4, F7, F14, G5, G8, F5; bank depth research 28 Oct §4.6; a feature
  change, so the next whole number):
  * A key map of the four measured cuts under the upstream sketch (study area, Selinos, K4 and Üç Kemer bridges, north
    arrow, no scale), with the measured note that the K4 and K5 cuts lie about 114 m and 119 m downstream of the
    bridges their sketches draw.
  * Upstream: the right bank is the channel wall about 5 m above the bed (site photos 1 Oct 2026), so Q500 stays inside
    the banks as its label says. K4: Q500 drawn under the street and wall top. No level value changed.
  * Sub-hub floor and boardwalk drawn soft; legend entries for the yellow bands, the dashed route, the soft paving and
    the study area; bold keywords in the notes; [n] marks for public online sources only.

NEW IN v8.1 (bugfix, Aras 27 Oct, Prompt 8 final check): K5's winter crop row (herbs, greens, Cabbage (Lahana), Citrus
  (Narenciye), Quince (Ayva)) sits 2.2 lines under the summer row (was 1.5): at 1.5 its pictogram touched the summer
  row, and with no free place inside the drawing's reach declutter left the whole row out. The booklet caption of
  ps_all keys the numbered roundels (1-11 as in Collect, clean, hold; the sheet header that says so is outside the
  crop). The source key names public sources where the entry rested on a public one (levels, rain, olive and
  lavender: no internal file names). Nothing else changed.
NEW IN v8 (Aras 27 Oct 17:34, booklet Prompt 5 rule 8: "plants: English name (Turkish name), no Latin"): the plants and
  crops the sections name read "English (Turkish)": Oriental plane (Doğu çınarı), Olive (Zeytin), Stone pine (Fıstık
  çamı), French lavender (Karabaş otu), and Demeter's Garden's crops (Bean (Fasulye), Tomato (Domates) ...). The text
  under the component shows a newly pasted version at once, idle (Aras 27 Oct 15:35). Nothing else changed.
NEW IN v7 (Aras 27 Oct 11:07, revision_2026-10-27/PHASE2_SPEC.md): booklet p.18-19 become ONE page: the four
  sections sit in one 2 x 2 block shaped like the booklet's panel area (new crop ps_all), all at ONE common factor;
  words drawn large enough that the smallest prints >= 7 pt on that page (TXT_K, measured); titles short, keyword
  chips and long context paragraphs gone (one short note under each title); no source footer or credit line (the [n]
  key is written to the log). Labels never overlap: declutter() measures every label (text_w) and moves it to the
  nearest free place, or leaves it out and logs it. History (D8, D10, H4; Aras 12:05): K4 and K5 are walking hubs, a
  dry step-free hub square at street level above Q500 with plane trees (irrigated from storage) + a floodable sub-hub
  in the bed at the strip level, a walk down the steps between; K4 names Tabaklar Hamamı (~56 m downstream, card h02
  E08) on the terrace that faces it. Single crops ps_upstream, ps_k4, ps_k5, ps_downstream kept (tight).
OLDER VERSIONS: their notes are in HISTORY.md (repo SupFlyn/BergamaProjectScripts, src/bergama_proposal_sections/).

WHAT IT DRAWS (v10): one A0 landscape sheet, all vector, whole-string text; the block on it is booklet page 13:
  KEY MAP strip   the four cuts W1-W4 only, on the topographic basemap
  1 W1 UPSTREAM ENTRY       DSİ walls; three lined reed basins behind the SW wall clean street runoff, summer release
  2 W2 K4 WALKING HUB       SW wall replaced by a sub-hub floor and seating steps; hub square with planes on top
  3 W3 K5 DEMETER'S GARDEN  steps seated into the NE loose earth bank; stream commons on the SW shelf; garden raised
                            above Q500 (olive, lavender, tomato, café beds with chaste tree and plane)
  4 W4 DOWNSTREAM REACH     planting bands by flood level on the 8.9° NE embankment, floodable boardwalk, field SW
  Every section looks downstream (NE left), 1:250 on the booklet page (v17). Not drawn (not in any source): the garden's
  intake and lift, basin volumes.

COMPONENT: Rhino 8 > Grasshopper > Python 3 Script, paste the whole file. Input run (Button), outputs log and done.
v20 NEEDS the new Data file: copy bergama_proposal_sections_data.py (holds SKETCH_SRC) to Downloads/Bergama/Data/.
Writes Downloads/Bergama/cached/booklet/bergama_proposal_sections/items.json (v19; no PDF); log in
Downloads/Bergama/logs/bergama_proposal_sections_log.txt. Reads Downloads/Bergama/cached/basemap/basemap.json (the site
board writes it; without it the key map draws the stream line only) and its Data file (level table); palette from
Downloads/Bergama/Data/bergama_palette.py if there (else the built-in colours).
HOW WE KNOW IT WORKS (v21): the text under the component reads "ProposalSections v21 · HH:MM · N s"; the log has
"p12 ps_panel_1: labels ... none left out" for each panel and no "left out (no free place" warning; it also has
"section p12 P1 W1 SKETCH" ... "P4", "keymap p12 module cuts=W1,W2,W3,W4 study_closed=1", "legend p12 hues=table",
"trees p12 species=...", "p12 numbers 1-11 as CCH_STEPS: ..." and "items bergama_proposal_sections: drawing 5, ...";
the booklet v31 shows p12.
"""
import os
import json
import math
import time
import zlib
import tempfile
import datetime
import types as _types

# ---- SETTINGS ----
VERSION = "v24"  # v24 11 Nov (round 9 Part SM): p12 panels at their R9 frames (195 x 103, each sketch at its own largest factor), key map W1-W4 at 106 x 22 + the one key-map legend, element numbers as S1 badges, hue table / basemap / key map / Ix / frames r9, names table r9; v23 8 Nov (round 8, L6): p12 panel 3 olive/lavender label in three lines (Data SKETCH_SRC, md5 pin updated); v22 5 Nov (round 7 S5): key map = SON page8 module at 109.2 x 22.0, panels fixed 194.8 x 92.0 (no fit), L6 label moves; v21.1 fix: common key map names never left out (the booklet places them); v21 4 Nov (layout L5): sketch labels exported as label items, none moved or left out (booklet places them); v20 4 Nov (round 6 S6): p12 = the 28 Oct 4-in-1 SKETCH page (f93d84b) as booklet items, hue table, key map v3, groups; v19.1 2 Nov: key map run warnings; v19 2 Nov (round 5 S9): W1-W4 on one page at 1:500 as booklet items (no sheet PDF), insets drawn again at their own scale, key map v2, bridges, no widths, warnings head; v18.1 v18.1 1 Nov 21:40 (Aras 19:33): every layout check that stopped the run (text size, lines, column width, rows, legend room) is a WARNING line and an orange warning; 6.00 pt no longer counts as under 6.0; v18 1 Nov 20:55: text collisions are orange warnings with one WARNING line each, the run goes on (Aras 1 Nov 17:11 + 18:52); v17 (round 4 S7): p13a + p13b at 1:250, one text placer, markers, one trigger file; v16.4 fix 1 Nov 08:30: only the component's own inputs can start it (a True setting inside the script no longer does); v16.3 fix 1 Nov 08:20: chain trigger keyed to each solve (Rhino keeps globals), so the chain continues after ZoneBase; v16.2 fix 1 Nov: a pasted or rewired component no longer runs by itself (chain trigger notes the wire on its first solve)
GH_LABEL = "ProposalSections"
OUT_FOLDER = "bergama_proposal_sections"
LOG_NAME = "bergama_proposal_sections_log.txt"
OUT_NAME = "Bergama_proposal_sections_{}.pdf"
STYLES = (("a", "A"),)                                # v13 (Aras 31 Oct): style a only, one sheet ..._A.pdf

# ---- Bergama folders (Aras 24 Oct 08:28 + 27 Oct 11:07; SCRIPT_STANDARD §9). Every script uses ONLY these. ----
#   Downloads/Bergama/output/<name>/          final PDFs only
#   Downloads/Bergama/logs/                    every log file and log folder
#   Downloads/Bergama/cached/<name>/           caches, results other scripts read, any other working file
#   Downloads/Bergama/cached/booklet/<name>/   the script's booklet assets (blocks.json, results, images);
#                                              the booklet's own leftovers in cached/booklet/
BERGAMA_ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))


def bg_output(name):
    return os.path.join(BERGAMA_ROOT, "output", name)


def bg_cache(name):
    return os.path.join(BERGAMA_ROOT, "cached", name)


def bg_booklet(name):
    return os.path.join(BERGAMA_ROOT, "cached", "booklet", name)


def bg_logs(*sub):
    return os.path.join(BERGAMA_ROOT, "logs", *sub)


def bg_first(paths):
    """The first path that exists (new place first, then where older versions wrote it), else the first."""
    for p in paths:
        if os.path.exists(p):
            return p
    return paths[0]


def bg_out_dir(name):
    """round 5 (C2): output/<name>/ made only now, just before a file is written into it (a run that stops early, or a
    solve that never runs, leaves no empty folder). Returns the path."""
    p = bg_output(name)
    os.makedirs(p, exist_ok=True)
    return p


def bg_result(script, fn):
    """round 5 (C10): where another script's result file `fn` is: cached/<script>/fn, then cached/<script>/from_output/
    fn (moved there by bg_tidy_output), then output/<script>/fn (older versions); the first that exists, else the
    first path (shade_july.json was looked for in output/ after the site board had moved it to cached/)."""
    return bg_first([os.path.join(bg_cache(script), fn), os.path.join(bg_cache(script), "from_output", fn),
                     os.path.join(bg_output(script), fn)])


def bg_this_run(path):
    """round 5 (C10): (fresh, note) for a result file another script wrote: fresh = written at or after the start of
    this chain run (the Button press that started the chain, sticky "bergama_chain_t0" from trigger.py); note = a short
    log text ("this run 23:01" / "from an earlier run 22:40" / "missing" / "no chain start known"). A reader logs the
    note and, when not fresh, a WARNING (the value is from the run before: one press must give one answer)."""
    import time as _t
    if not os.path.isfile(path):
        return False, u"missing"
    m = os.path.getmtime(path)
    hm = _t.strftime("%d %b %H:%M", _t.localtime(m))
    try:
        import scriptcontext as _scx
        t0 = _scx.sticky.get("bergama_chain_t0")
    except Exception:
        t0 = None
    if t0 is None:
        return True, u"no chain start known (file of %s)" % hm
    if m + 1.0 >= t0:
        return True, u"this run %s" % hm
    return False, u"from an earlier run %s" % hm


def bg_tidy_output(name, cache_dir=None):
    """output/<name>/ keeps PDFs only: log files and anything in a log folder move to logs/<name>/, every other
    non-PDF file to cached/<name>/from_output/ (or cache_dir: the booklet uses cached/booklet/; moved, never deleted;
    same sub-folders). Empty folders go.
    Returns short log lines (counts, not one line per file)."""
    import shutil as _sh
    root, moved, fail = bg_output(name), {}, []
    if not os.path.isdir(root):
        return []
    for d, subs, files in os.walk(root, topdown=False):
        rel = os.path.relpath(d, root)
        rel = "" if rel == "." else rel
        for fn in files:
            if fn.lower().endswith(".pdf"):
                continue
            is_log = "log" in fn.lower() or any("log" in p.lower() for p in rel.split(os.sep) if p)
            dst = os.path.join(bg_logs(name) if is_log else (cache_dir or os.path.join(bg_cache(name), "from_output")), rel, fn)
            try:
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                if os.path.exists(dst):
                    os.remove(dst)
                _sh.move(os.path.join(d, fn), dst)
                top = bg_logs(name) if is_log else (cache_dir or os.path.join(bg_cache(name), "from_output"))
                moved[top] = moved.get(top, 0) + 1
            except Exception as ex:
                fail.append(u"%s (%s)" % (os.path.join(rel, fn), type(ex).__name__))
        if d != root:
            try:
                os.rmdir(d)                       # only when empty
            except Exception:
                pass
    return ([u"output/%s: %d non-PDF file(s) moved to %s" % (name, n, d) for d, n in sorted(moved.items())] +
            ([u"output/%s: could not move %s" % (name, ", ".join(fail[:5]))] if fail else []))
BERGAMA = BERGAMA_ROOT
OUT_DIR = bg_output(OUT_FOLDER)                    # v19: nothing is written there any more (no sheet PDF; C2)
LOG_DIR = bg_logs()


BOARD_W, BOARD_H = 1189.0, 841.0     # A0 landscape, mm

M = 14.0                             # board margin, mm

OPTIONS = ("A",)                     # v2: option A only (organic only where the project meets the water), Aras 16:43

COL = {
    "sheet": "F4F3EE", "paper": "EFEDE6", "faint": "D8D5CC", "structure": "B0AC9C", "ink2": "847E75",
    "ink": "4A3F35", "ink_dark": "2C2219", "white": "FFFFFF", "lane": "FAF8F1",
    "river": "91ADB4", "river_mid": "5D7F8D", "river_dark": "32525F", "bank": "C1D3DB",
    "lit": "D7D3C2", "shade": "BFBBAB", "edge3d": "949081", "ground": "E4E1D6", "soil": "CFC6B2",
    "soil_dk": "B5AA93", "accent": "8B3A3F",
    "aras_alan": "5C48A2", "begum_alan": "7F3902", "nil_alan": "107C73",
}

MP = {"storage": ("CBD9F8", "92A3C9", "3E4C6E"), "discharge": ("90C5D2", "4B92A3", "1B535E"),
      "wetland": ("CBEDE5", "8DB8AF", "2D564E"), "amphibious": ("C1D3DB", "889EA8", "3C5159"),
      "agriculture": ("C6C08D", "948B49", "534E25"), "park": ("DFEBC0", "A7B67F", "49522B")}

# ---------------------------------------------------------------- sources (short names printed on the board)
# v3: sources as [n] on the drawings, the numbered key in the footer (water board v1.6 cite() / SRC_KEY). Fixed
# order, so the numbers stay the same on every press.
# v9 (MIRAQUA 28 Oct, F5: public online sources only): the [n] of the concept record, Aras's tier text, card i01, the
# zone base, the course survey's road edges and the hub decisions are gone (with their entries); plane and hamam keep
# only their public sources; levels read as the water balance's (method + the DSİ design flow). In reading order.
# v10: no [n] marks on the drawings any more (cite() removed); the key goes to the booklet's sources page and the log.
# Rain, hamam and gauges went with the sketches; the bed width's public source comes from the level module.
SRC_KEY = [   # v20: public sources only; the sketches cite them as {src:key} (PS_CITE, parts/90_booklet.py)
    ("levels", u"Q100, Q500: DSİ design flows, Q500 263.3 m³/s (Danıştay 6. D. 2021/9521 E.)"),
    ("plane", u"Ottoman squares with plane trees: ICOMOS 2014, Evaluation No 1457, Pergamon and its Multi-Layered "
              u"Cultural Landscape, p. 281"),
    ("plants", u"RHS, Lavender growing guide (no soil that becomes waterlogged over winter); FAO Ecocrop, olive (will not "
               u"tolerate waterlogged soils)"),          # v8.1: the public pages of BK_SOURCES, not the internal register
]


def ps_sources():
    """v20: SRC_KEY (the sketch page prints no bed width, so the DSİ bed-width rows of v19 are gone)"""
    return list(SRC_KEY)

# ---------------------------------------------------------------- text metrics, page and PDF writer (water loop v2)
_MCH = u' !"#$%&\'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~'

_MW0 = [278, 278, 355, 556, 556, 889, 667, 191, 333, 333, 389, 584, 278, 333, 278, 278, 556, 556, 556, 556, 556,
        556, 556, 556, 556, 556, 278, 278, 584, 584, 584, 556, 1015, 667, 667, 722, 722, 667, 611, 778, 722, 278,
        500, 667, 556, 833, 722, 778, 667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611, 278, 278, 278, 469,
        556, 333, 556, 556, 500, 556, 556, 278, 556, 556, 222, 222, 500, 222, 833, 556, 556, 556, 556, 333, 500,
        278, 556, 500, 722, 500, 500, 500, 334, 260, 334, 584]

_MW1 = [278, 333, 474, 556, 556, 889, 722, 238, 333, 333, 389, 584, 278, 333, 278, 278, 556, 556, 556, 556, 556,
        556, 556, 556, 556, 556, 333, 333, 584, 584, 584, 611, 975, 722, 722, 722, 722, 667, 611, 778, 722, 278,
        556, 722, 611, 833, 722, 778, 667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611, 333, 278, 333, 584,
        556, 333, 556, 611, 556, 611, 556, 333, 611, 611, 278, 278, 556, 278, 889, 611, 611, 611, 611, 389, 556,
        333, 611, 556, 778, 556, 556, 500, 389, 280, 389, 584]

_W = [dict(zip(_MCH, _MW0)), dict(zip(_MCH, _MW1))]

_WX = {u"·": 278, u"³": 333, u"²": 333, u"µ": 556, u"§": 556, u"İ": 278, u"ı": 278, u"–": 556, u"°": 400}

PT = 25.4 / 72.0

CAP = 0.716

def text_w(s, size, bold=False):
    """v17 (G-R4-1): the real Arial width (font_metrics.fm_width) of s at size mm"""
    return fm_width(s, size / PT, bold)

# v17: notes are wrapped by the page's TextPage (text_place.py tp.para), bold keywords between *stars*

# ---------------------------------------------------------------- page and PDF writer (v1; see-through fills as bergama_diagrams v1.8)
class Page(object):
    def __init__(self, W, H):
        self.W, self.H, self.items = W, H, []

    def poly(self, rings, fill=None, stroke=None, lw=0.1, dash=None, stripes=None, layer=None, alpha=None):
        """alpha: opacity 0-1 of fill and stroke (steps of 0.05; None = opaque). layer: unused (tree block API)."""
        rings = [r for r in rings if len(r) >= 3]
        if rings:
            self.items.append(("poly", rings, fill, stroke, lw, dash, stripes, alpha))

    def line(self, pts, stroke, lw=0.1, dash=None, cap=1, layer=None):
        if len(pts) >= 2:
            self.items.append(("line", pts, stroke, lw, dash, cap))

    def circle(self, cx, cy, r, fill=None, stroke=None, lw=0.1):
        self.items.append(("circle", cx, cy, r, fill, stroke, lw))

    def text(self, s, x, y, size, color, bold=False, align="L", mat=None, halo=None):
        if s:
            self.items.append(("text", s, x, y, size, color, bold, align, mat, halo))

def hex_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0)

_ENC_EXTRA = {u"Ğ": 0x81, u"ğ": 0x8D, u"İ": 0x8F, u"ı": 0x90, u"Ş": 0x9D, u"ş": 0x9E}

_DIFF = "/Differences [129 /Gbreve 141 /gbreve 143 /Idotaccent 144 /dotlessi 157 /Scedilla 158 /scedilla]"

def pdf_str(s):
    out = bytearray()
    for ch in s:
        if ch in _ENC_EXTRA:
            out.append(_ENC_EXTRA[ch])
            continue
        try:
            b = ch.encode("cp1252")
        except Exception:
            b = b"?"
        if b in (b"\x9e",):
            b = b"?"
        out += b
    s2 = bytes(out).replace(b"\\", b"\\\\").replace(b"(", b"\\(").replace(b")", b"\\)")
    return b"(" + s2 + b")"

def _f(v):
    s = "{:.3f}".format(v).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s

def page_stream(pg):
    o = []
    A = o.append
    A("2.834646 0 0 2.834646 0 0 cm 1 J 1 j")
    cur = {}

    def col(c, stroke):
        k = "S" if stroke else "f"
        if cur.get(k) == c:
            return
        cur[k] = c
        r, g, b = hex_rgb(c)
        A("{} {} {} {}".format(_f(r), _f(g), _f(b), "RG" if stroke else "rg"))

    def path(pts, close):
        A("{} {} m".format(_f(pts[0][0]), _f(pts[0][1])))
        for p in pts[1:]:
            A("{} {} l".format(_f(p[0]), _f(p[1])))
        if close:
            A("h")

    def lw_dash(lw, dash, cap=1):
        A("{} w {} J 1 j [{}] 0 d".format(_f(lw), cap, " ".join(_f(d) for d in (dash or []))))

    for it in pg.items:
        kind = it[0]
        if kind == "poly":
            _, rings, fill, stroke, lw, dash, stripes, alpha = it
            if alpha is not None and alpha < 0.975:                 # see-through: an ExtGState of write_pdf
                A("q /A{:02d} gs".format(max(1, int(round(alpha * 20)))))
                cur.clear()
            if fill:
                col(fill, False)
            if stroke:
                col(stroke, True)
                lw_dash(lw, dash)
            for r in rings:
                path(r, True)
            A("B*" if fill and stroke else ("f*" if fill else "S"))
            if stripes:                       # (colour, spacing mm, width mm[, angle deg, wavy])
                sc_, sp_, w_ = stripes[:3]
                ang = math.radians(stripes[3] if len(stripes) > 3 else 45.0)
                wavy = len(stripes) > 4 and stripes[4]
                A("q")
                for r in rings:
                    path(r, True)
                A("W* n")
                col(sc_, True)
                lw_dash(w_, None, 1)
                dx_, dy_ = math.cos(ang), math.sin(ang)
                nx_, ny_ = -dy_, dx_
                allp = [p for r in rings for p in r]
                ns = [p[0] * nx_ + p[1] * ny_ for p in allp]
                ds = [p[0] * dx_ + p[1] * dy_ for p in allp]
                s_ = min(ns)
                while s_ < max(ns):
                    if wavy:
                        t_, pts_ = min(ds), []
                        while t_ <= max(ds) + 0.5:
                            o_ = s_ + sp_ * 0.22 * math.sin(t_ * 2.0 * math.pi / 3.2)
                            pts_.append((dx_ * t_ + nx_ * o_, dy_ * t_ + ny_ * o_))
                            t_ += 0.5
                        path(pts_, False)
                    else:
                        A("{} {} m {} {} l".format(_f(dx_ * min(ds) + nx_ * s_), _f(dy_ * min(ds) + ny_ * s_),
                                                   _f(dx_ * max(ds) + nx_ * s_), _f(dy_ * max(ds) + ny_ * s_)))
                    s_ += sp_
                A("S Q")
                cur.pop("S", None)
            if alpha is not None and alpha < 0.975:
                A("Q")
                cur.clear()
        elif kind == "line":
            _, pts, stroke, lw, dash, cap = it
            col(stroke, True)
            lw_dash(lw, dash, cap)
            path(pts, False)
            A("S")
        elif kind == "circle":
            _, cx, cy, r, fill, stroke, lw = it
            kk = 0.5523 * r
            if fill:
                col(fill, False)
            if stroke:
                col(stroke, True)
                lw_dash(lw, None)
            A("{} {} m".format(_f(cx + r), _f(cy)))
            for (a1, a2, a3) in (((cx + r, cy + kk), (cx + kk, cy + r), (cx, cy + r)),
                                 ((cx - kk, cy + r), (cx - r, cy + kk), (cx - r, cy)),
                                 ((cx - r, cy - kk), (cx - kk, cy - r), (cx, cy - r)),
                                 ((cx + kk, cy - r), (cx + r, cy - kk), (cx + r, cy))):
                A("{} {} {} {} {} {} c".format(_f(a1[0]), _f(a1[1]), _f(a2[0]), _f(a2[1]), _f(a3[0]), _f(a3[1])))
            A("h " + ("B" if fill and stroke else ("f" if fill else "S")))
        elif kind == "text":
            _, s, x, y, size, color, bold, align, mat, halo = it
            w = text_w(s, size, bold)
            reps = [(halo, True), (color, False)] if halo else [(color, False)]
            for c_, hal in reps:
                if hal:
                    r_, g_, b_ = hex_rgb(c_)
                    A("q {} {} {} RG {} w 1 j 1 Tr".format(_f(r_), _f(g_), _f(b_), _f(size * 0.16)))
                else:
                    col(color, False)
                    A("0 Tr")
                _text_ops(A, s, x, y, size, bold, align, mat, w)
                if hal:
                    A("Q")
    return "\n".join(o).encode("latin-1")

def _text_ops(A, s, x, y, size, bold, align, mat, w):
    if mat is None:
        dx = {"L": 0.0, "C": -w / 2, "R": -w}[align]
        A("BT /F{} {} Tf 1 0 0 1 {} {} Tm".format(2 if bold else 1, _f(size), _f(x + dx), _f(y)))
    else:
        (a, b), (c, d) = mat
        f = {"L": 0.0, "C": -w / 2 / size, "R": -w / size}[align]
        A("BT /F{} 1 Tf {} {} {} {} {} {} Tm".format(2 if bold else 1, _f(a * size), _f(b * size), _f(c * size),
                                                    _f(d * size), _f(x + f * a * size), _f(y + f * b * size)))
    A(pdf_str(s).decode("latin-1") + " Tj ET")

# ---- G2/G3 (MIRAQUA round, 28 Oct 2026): Arial EMBEDDED in every sheet PDF -------------------------------------
# The sheets wrote the PDF standard fonts without embedding (Helvetica, Courier) with the Turkish letters in unused
# WinAnsi slots: the text was right (it copies and searches as İ ğ ş), but viewers without those glyphs drew nothing
# ("stiklal", "De irmen"). Now each font slot is Arial, embedded as a simple TrueType font with the SAME encoding
# (WinAnsi + the six Turkish letters in slots 129/141/143/144/157/158), so the strings, their measuring and the
# booklet's reading of the sheets stay as they were. Arial has Helvetica's widths, so nothing moves; text measured
# as Courier (the old monospace captions) comes out a little shorter. Text stays live for Illustrator.
# The font files are the system's (C:\Windows\Fonts\arial*.ttf, or the user's font folder): read and packed once per
# run. If a file is missing, that slot falls back to the old standard font and PDF_FONT_NOTE says so (for the log).
_PF_EXTRA = {u"Ğ": 0x81, u"ğ": 0x8D, u"İ": 0x8F, u"ı": 0x90, u"Ş": 0x9D, u"ş": 0x9E}
_PF_DIFF = "/Differences [129 /Gbreve 141 /gbreve 143 /Idotaccent 144 /dotlessi 157 /Scedilla 158 /scedilla]"
_PF_FILES = {"R": ("arial.ttf", "ArialMT", "Helvetica"), "B": ("arialbd.ttf", "Arial-BoldMT", "Helvetica-Bold"),
             "I": ("ariali.ttf", "Arial-ItalicMT", "Helvetica-Oblique"),
             "BI": ("arialbi.ttf", "Arial-BoldItalicMT", "Helvetica-BoldOblique")}
_PF_CACHE = {}
PDF_FONT_NOTE = []


def _pf_path(fn):
    import os as _o
    dirs = [_o.path.join(_o.environ.get("WINDIR", r"C:\Windows"), "Fonts"),
            _o.path.join(_o.environ.get("LOCALAPPDATA", ""), "Microsoft", "Windows", "Fonts"),
            "/Library/Fonts", "/System/Library/Fonts/Supplemental", "/usr/share/fonts/truetype/msttcorefonts"]
    for d in dirs:
        for nm in (fn, fn.capitalize(), fn.upper()):
            p = _o.path.join(d, nm)
            if _o.path.isfile(p):
                return p
    return None


def _pf_tables(data):
    """Round 4 (S1, 1 Nov 2026): the TrueType tables both the embedding (_pf_metrics) and the measuring
    (font_metrics.py) read, parsed once: upm, gid(char code) -> glyph id, adv (advance per glyph id), glyph_box(gid)
    -> (xMin, yMin, xMax, yMax) in font units or None (empty glyph), and the table offsets"""
    import struct as _s
    n = _s.unpack(">H", data[4:6])[0]
    tab = {}
    for i in range(n):
        tag, _c, off, ln = _s.unpack(">4sIII", data[12 + 16 * i:28 + 16 * i])
        tab[tag.decode("latin-1")] = (off, ln)
    h = tab["head"][0]
    upm = _s.unpack(">H", data[h + 18:h + 20])[0]
    bbox = _s.unpack(">hhhh", data[h + 36:h + 44])
    hh = tab["hhea"][0]
    asc, desc = _s.unpack(">hh", data[hh + 4:hh + 8])
    nhm = _s.unpack(">H", data[hh + 34:hh + 36])[0]
    hm = tab["hmtx"][0]
    adv = [_s.unpack(">H", data[hm + 4 * i:hm + 4 * i + 2])[0] for i in range(nhm)]
    cm = tab["cmap"][0]
    sub = None
    for i in range(_s.unpack(">H", data[cm + 2:cm + 4])[0]):
        pid, eid, off = _s.unpack(">HHI", data[cm + 4 + 8 * i:cm + 12 + 8 * i])
        if pid == 3 and eid == 1:
            sub = cm + off
    seg = _s.unpack(">H", data[sub + 6:sub + 8])[0] // 2
    ends = _s.unpack(">%dH" % seg, data[sub + 14:sub + 14 + 2 * seg])
    p = sub + 16 + 2 * seg
    starts = _s.unpack(">%dH" % seg, data[p:p + 2 * seg])
    deltas = _s.unpack(">%dh" % seg, data[p + 2 * seg:p + 4 * seg])
    ro_at = p + 4 * seg
    ros = _s.unpack(">%dH" % seg, data[ro_at:ro_at + 2 * seg])

    def gid(u):
        for k in range(seg):
            if starts[k] <= u <= ends[k]:
                if ros[k] == 0:
                    return (u + deltas[k]) & 0xFFFF
                a = ro_at + 2 * k + ros[k] + 2 * (u - starts[k])
                g = _s.unpack(">H", data[a:a + 2])[0]
                return (g + deltas[k]) & 0xFFFF if g else 0
        return 0
    ng = _s.unpack(">H", data[tab["maxp"][0] + 4:tab["maxp"][0] + 6])[0] if "maxp" in tab else 0
    lfmt = _s.unpack(">h", data[h + 50:h + 52])[0]

    def glyph_box(g):
        if "loca" not in tab or "glyf" not in tab or not (0 <= g < ng):
            return None
        lo = tab["loca"][0]
        if lfmt == 0:
            a, b = (2 * v for v in _s.unpack(">HH", data[lo + 2 * g:lo + 2 * g + 4]))
        else:
            a, b = _s.unpack(">II", data[lo + 4 * g:lo + 4 * g + 8])
        if b <= a:
            return None
        o = tab["glyf"][0] + a
        return _s.unpack(">hhhh", data[o + 2:o + 10])
    return dict(tab=tab, upm=upm, bbox=bbox, asc=asc, desc=desc, adv=adv, nhm=nhm, gid=gid, glyph_box=glyph_box)


def _pf_metrics(data):
    """widths of codes 32-255 (1000 units per em) and the descriptor numbers, read from the TrueType tables"""
    import struct as _s
    T = _pf_tables(data)
    tab, upm, bbox, asc, desc, adv, nhm, gid = (T[k] for k in ("tab", "upm", "bbox", "asc", "desc", "adv", "nhm",
                                                               "gid"))
    inv = dict((v, k) for k, v in _PF_EXTRA.items())
    widths = []
    for code in range(32, 256):
        try:
            ch = inv.get(code) or bytes([code]).decode("cp1252")
        except Exception:
            ch = None
        g = gid(ord(ch)) if ch else 0
        widths.append(int(round(adv[min(g, nhm - 1)] * 1000.0 / upm)) if g else 0)
    cap, ital, weight = 0.716 * upm, 0.0, 400
    if "OS/2" in tab:
        o = tab["OS/2"][0]
        weight = _s.unpack(">H", data[o + 4:o + 6])[0]
        if _s.unpack(">H", data[o:o + 2])[0] >= 2:
            cap = _s.unpack(">h", data[o + 88:o + 90])[0]
    if "post" in tab:
        o = tab["post"][0]
        ital = _s.unpack(">i", data[o + 4:o + 8])[0] / 65536.0
    k = 1000.0 / upm
    return dict(widths=widths, bbox=[int(round(v * k)) for v in bbox], asc=int(round(asc * k)),
                desc=int(round(desc * k)), cap=int(round(cap * k)), ital=ital, bold=weight >= 600)


def _pf_style(st):
    """(compressed font file, its length, metrics, PostScript name) of one style, or None: read once per run"""
    if st not in _PF_CACHE:
        fn, ps, _std = _PF_FILES[st]
        p, got = _pf_path(fn), None
        if p:
            try:
                import zlib as _z
                with open(p, "rb") as fh:
                    raw = fh.read()
                got = (_z.compress(raw, 6), len(raw), _pf_metrics(raw), ps)
            except Exception as e:
                PDF_FONT_NOTE.append("font %s not read (%s): standard font used" % (fn, e))
        else:
            PDF_FONT_NOTE.append("font %s not found: standard font %s used (Turkish letters may not show)" % (fn, _std))
        _PF_CACHE[st] = got
    return _PF_CACHE[st]


def pdf_fonts(add, styles, content=None):
    """Font objects for a PDF writer: styles = one of "R", "B", "I", "BI" per font slot /F1, /F2 ... in order (a slot
    may repeat a style: the same objects are used). add(bytes) -> object number, as the writers' own add().
    content: the page content (str or bytes); when given, a slot it never uses gets the light standard-font object
    instead of an embedded file. Returns the object numbers, one per slot."""
    if isinstance(content, bytes):
        content = content.decode("latin-1")
    made, out = {}, []
    for i, st in enumerate(styles):
        used = content is None or ("/F%d " % (i + 1)) in content
        key = st if used else "std-" + st
        if key not in made:
            got = _pf_style(st) if used else None
            if got is None:
                made[key] = add(("<< /Type /Font /Subtype /Type1 /BaseFont /%s /Encoding << /Type /Encoding "
                                 "/BaseEncoding /WinAnsiEncoding %s >> >>" % (_PF_FILES[st][2], _PF_DIFF)).encode("latin-1"))
            else:
                data, n, m, ps = got
                ff = add(("<< /Length %d /Length1 %d /Filter /FlateDecode >>\nstream\n" % (len(data), n)).encode("latin-1")
                         + data + b"\nendstream")
                flags = 32 + (64 if "I" in st else 0)
                fd = add(("<< /Type /FontDescriptor /FontName /%s /Flags %d /FontBBox [%s] /ItalicAngle %s /Ascent %d "
                          "/Descent %d /CapHeight %d /StemV %d /FontFile2 %d 0 R >>" % (
                              ps, flags, " ".join(str(v) for v in m["bbox"]), ("%.1f" % m["ital"]), m["asc"], m["desc"],
                              m["cap"], 140 if m["bold"] else 80, ff)).encode("latin-1"))
                made[key] = add(("<< /Type /Font /Subtype /TrueType /BaseFont /%s /FirstChar 32 /LastChar 255 "
                                 "/Widths [%s] /FontDescriptor %d 0 R /Encoding << /Type /Encoding /BaseEncoding "
                                 "/WinAnsiEncoding %s >> >>" % (ps, " ".join(str(w) for w in m["widths"]), fd, _PF_DIFF)
                                 ).encode("latin-1"))
        out.append(made[key])
    return out


def write_pdf(pg, path, title):
    objs = []

    def add(b):
        objs.append(b)
        return len(objs)
    add.objs = objs                                       # G6-9: _wp_set_obj fills a reserved object later
    font = pdf_fonts(add, ("R", "B"))                     # G2/G3 28 Oct: Arial embedded (common/pdf_fonts.py)
    gs = [add("<< /Type /ExtGState /ca {0} /CA {0} >>".format(_f(i / 20.0)).encode("latin-1")) for i in range(1, 20)]
    gs_res = " ".join("/A{:02d} {} 0 R".format(i + 1, o_) for i, o_ in enumerate(gs))
    pages_id = add(b"")
    xo_res = ""
    if getattr(pg, "grouped", False) or getattr(pg, "grp", None) is not None or any(it[0] == "grp" for it in pg.items):   # G6-9 (round 6): nested groups
        stream, xo = _wp_group_stream(pg, add, font, gs_res, title)
        xo_res = " /XObject << {} >>".format(" ".join("/{} {} 0 R".format(n_, o_) for n_, o_ in xo)) if xo else ""
    elif any(it[0] == "image" for it in pg.items):        # D1 a (30 Oct): raster cutouts between the vector items
        stream, xo = _wp_image_stream(pg, add)
        xo_res = " /XObject << {} >>".format(" ".join("/{} {} 0 R".format(n_, o_) for n_, o_ in xo)) if xo else ""
    else:
        stream = page_stream(pg)
    data = zlib.compress(stream, 6)
    cid = add(b"<< /Length " + str(len(data)).encode() + b" /Filter /FlateDecode >>\nstream\n" + data +
              b"\nendstream")
    kid = add("<< /Type /Page /Parent {} 0 R /MediaBox [0 0 {} {}] /Contents {} 0 R /Resources << /Font "
              "<< /F1 {} 0 R /F2 {} 0 R >> /ExtGState << {} >>{} >> >>".format(pages_id, _f(pg.W / PT), _f(pg.H / PT), cid,
                                                                                font[0], font[1], gs_res, xo_res).encode("latin-1"))
    objs[pages_id - 1] = "<< /Type /Pages /Kids [{} 0 R] /Count 1 >>".format(kid).encode("latin-1")
    cat = add("<< /Type /Catalog /Pages {} 0 R >>".format(pages_id).encode("latin-1"))
    info = add(b"<< /Title " + pdf_str(title) + b" /Producer " + pdf_str(VERSION) + b" >>")
    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offs = []
    for i, b in enumerate(objs):
        offs.append(len(out))
        out += "{} 0 obj\n".format(i + 1).encode() + b + b"\nendobj\n"
    x = len(out)
    out += "xref\n0 {}\n0000000000 65535 f \n".format(len(objs) + 1).encode()
    for o_ in offs:
        out += "{:010d} 00000 n \n".format(o_).encode()
    out += "trailer\n<< /Size {} /Root {} 0 R /Info {} 0 R >>\nstartxref\n{}\n%%EOF\n".format(
        len(objs) + 1, cat, info, x).encode()
    with open(path, "wb") as fh:
        fh.write(bytes(out))


# ---- images in the page (H-B, 30 Oct 2026; D1 a: layered raster collage) ------------------------------------------
# A page item ("image", x, y, w, h, path, alpha, flip, clip) puts a PNG (with or without alpha) or a JPEG at x, y
# (lower left, page mm, y up), w x h mm (the caller keeps the proportions), alpha 0-1 or None, flip True = mirrored,
# clip None or (x0, y0, x1, y1) mm. figures.py cut_image() makes these items; section_frame.py shp_put() puts them on
# a page (pg.items). The items are drawn in their place among the vector items (the order of pg.items = the layer
# order). Pages without an image item are written exactly as before. An unreadable image is skipped (WP_IMG_LOG).
# PNG: 8 or 16 bit, grey / grey+alpha / RGB / RGBA / palette (+tRNS), not interlaced; the alpha becomes an SMask.
WP_IMG_LOG = []


def _wp_png(path):
    """(w, h, colour bytes, n colours 1|3, alpha bytes or None) of a PNG, or None"""
    import struct as _st
    with open(path, "rb") as f:
        d = f.read()
    if d[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    pos, idat, plte, trns, hdr = 8, [], None, None, None
    while pos + 8 <= len(d):
        n = _st.unpack(">I", d[pos:pos + 4])[0]
        t, c = d[pos + 4:pos + 8], d[pos + 8:pos + 8 + n]
        pos += 12 + n
        if t == b"IHDR":
            hdr = _st.unpack(">IIBBBBB", c[:13])
        elif t == b"PLTE":
            plte = c
        elif t == b"tRNS":
            trns = c
        elif t == b"IDAT":
            idat.append(c)
        elif t == b"IEND":
            break
    if not hdr:
        return None
    w, h, bd, ct, _cm, _fm, il = hdr
    ch = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}.get(ct)
    if ch is None or il or bd not in (8, 16) or (ct == 3 and bd != 8):
        return None
    bpp = ch * bd // 8
    raw = zlib.decompress(b"".join(idat))
    stride = w * bpp
    out = bytearray(h * stride)
    prev = bytearray(stride)
    i = 0
    for y in range(h):
        ft = raw[i]
        ln = bytearray(raw[i + 1:i + 1 + stride])
        i += 1 + stride
        if ft == 1:
            for x in range(bpp, stride):
                ln[x] = (ln[x] + ln[x - bpp]) & 255
        elif ft == 2:
            for x in range(stride):
                ln[x] = (ln[x] + prev[x]) & 255
        elif ft == 3:
            for x in range(stride):
                ln[x] = (ln[x] + (((ln[x - bpp] if x >= bpp else 0) + prev[x]) >> 1)) & 255
        elif ft == 4:
            for x in range(stride):
                a = ln[x - bpp] if x >= bpp else 0
                b = prev[x]
                c = prev[x - bpp] if x >= bpp else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                ln[x] = (ln[x] + (a if pa <= pb and pa <= pc else (b if pb <= pc else c))) & 255
        out[y * stride:(y + 1) * stride] = ln
        prev = ln
    if bd == 16:                                          # keep the high byte of every sample
        out = out[0::2]
    n = w * h
    if ct == 3:
        pal = bytes(plte or b"") + b"\x00" * (768 - len(plte or b""))
        rgb = bytearray(n * 3)
        for k_ in range(3):
            rgb[k_::3] = bytes(out).translate(bytes(pal[3 * j + k_] for j in range(256)))
        alpha = bytes(out).translate(bytes(trns or b"") + b"\xff" * (256 - len(trns or b""))) if trns else None
        return w, h, bytes(rgb), 3, alpha
    if ct == 0:
        return w, h, bytes(out), 1, None
    if ct == 4:
        return w, h, bytes(out[0::2]), 1, bytes(out[1::2])
    if ct == 2:
        return w, h, bytes(out), 3, None
    rgb = bytearray(n * 3)
    rgb[0::3], rgb[1::3], rgb[2::3] = out[0::4], out[1::4], out[2::4]
    alpha = bytes(out[3::4])
    return w, h, bytes(rgb), 3, (None if alpha.count(b"\xff") == n else alpha)


def _wp_jpeg(d):
    """(w, h, n colours) of a baseline / progressive JPEG, or None"""
    if d[:2] != b"\xff\xd8":
        return None
    i = 2
    while i + 9 < len(d):
        if d[i] != 0xFF:
            return None
        m = d[i + 1]
        if m in (0xC0, 0xC1, 0xC2):
            return (d[i + 7] << 8) | d[i + 8], (d[i + 5] << 8) | d[i + 6], d[i + 9]
        i += 2 + ((d[i + 2] << 8) | d[i + 3])
    return None


def _wp_image_obj(path, add):
    """the XObject id of one image file (PNG with its SMask, or JPEG), or None"""
    try:
        with open(path, "rb") as f:
            head = f.read(4)
        if head == b"\x89PNG":
            r = _wp_png(path)
            if not r:
                WP_IMG_LOG.append(u"image %s: PNG type not supported (interlaced or < 8 bit)" % path)
                return None
            w, h, col, nc, alpha = r
            sm = ""
            if alpha is not None:
                a = zlib.compress(alpha, 6)
                sid = add(("<< /Type /XObject /Subtype /Image /Width {} /Height {} /ColorSpace /DeviceGray "
                           "/BitsPerComponent 8 /Filter /FlateDecode /Length {} >>\nstream\n".format(w, h, len(a))
                           ).encode("latin-1") + a + b"\nendstream")
                sm = " /SMask {} 0 R".format(sid)
            c = zlib.compress(col, 6)
            return add(("<< /Type /XObject /Subtype /Image /Width {} /Height {} /ColorSpace /{} /BitsPerComponent 8"
                        "{} /Filter /FlateDecode /Length {} >>\nstream\n".format(
                            w, h, "DeviceRGB" if nc == 3 else "DeviceGray", sm, len(c))).encode("latin-1") + c +
                       b"\nendstream")
        with open(path, "rb") as f:
            d = f.read()
        info = _wp_jpeg(d)
        if not info:
            WP_IMG_LOG.append(u"image %s: neither PNG nor JPEG" % path)
            return None
        w, h, nc = info
        return add(("<< /Type /XObject /Subtype /Image /Width {} /Height {} /ColorSpace /{} /BitsPerComponent 8 "
                    "/Filter /DCTDecode /Length {} >>\nstream\n".format(
                        w, h, {1: "DeviceGray", 4: "DeviceCMYK"}.get(nc, "DeviceRGB"), len(d))).encode("latin-1") + d +
                   b"\nendstream")
    except Exception as ex:
        WP_IMG_LOG.append(u"image %s: %s" % (path, type(ex).__name__))
        return None


def _wp_image_stream(pg, add):
    """(content stream, [(name, id)]): runs of vector items through page_stream (each in q ... Q), the images
    between them in their order; one XObject per file"""
    names, xo = {}, []
    return _wp_run(pg.items, pg.W, pg.H, add, names, xo), xo


def _wp_run(items, W, H, add, names, xo):
    """the content stream of items in their order: vector runs through page_stream (each in q ... Q), images as
    XObjects (names: file -> name or None, shared by the whole PDF; xo collects [(name, id)]); "grp" markers skipped"""
    class _Run(object):
        pass
    parts, run = [], []

    def flush():
        if run:
            r = _Run()
            r.W, r.H, r.items = W, H, list(run)
            parts.append(b"q\n" + page_stream(r) + b"\nQ")
            del run[:]
    for it in items:
        if it[0] == "grp":
            continue
        if it[0] != "image":
            run.append(it)
            continue
        flush()
        x, y, w, h, p = it[1:6]
        alpha = it[6] if len(it) > 6 else None
        flip = it[7] if len(it) > 7 else False
        clip = it[8] if len(it) > 8 else None
        if p not in names:
            oid = _wp_image_obj(p, add)
            names[p] = None if oid is None else "Im%d" % (len(xo) + 1)
            if oid is not None:
                xo.append((names[p], oid))
        if names[p] is None or w <= 0 or h <= 0:
            continue
        ops = ["q 2.834646 0 0 2.834646 0 0 cm"]
        if alpha is not None and alpha < 0.975:
            ops.append("/A{:02d} gs".format(max(1, min(19, int(round(alpha * 20))))))
        if clip:
            ops.append("{} {} {} {} re W n".format(_f(clip[0]), _f(clip[1]), _f(clip[2] - clip[0]), _f(clip[3] - clip[1])))
        ops.append("{} 0 0 {} {} {} cm /{} Do Q".format(_f(-w if flip else w), _f(h), _f(x + w if flip else x), _f(y),
                                                       names[p]))
        parts.append(" ".join(ops).encode("latin-1"))
    flush()
    return b"\n".join(parts)


# ---- G6-9 nested groups (round 6, S2, 4 Nov 2026; Aras 17:50-17:51: "every tree its own group inside one Trees
# group ... apply this to everything") -------------------------------------------------------------------------------
# A page item ("grp", "<kind>/<element id>") opens a group for the items after it; ("grp", None) closes it (made by
# item_export.py ix_grp / ix_tag; page_stream and xform pass over them). When pg.items holds such markers, or the caller
# sets pg.grouped = True (the booklet's drawings, 30_render), write_pdf writes every element as its own Form XObject
# inside one Form XObject of its kind, in draw order. Illustrator opens a Form XObject as a group (UNVERIFIED here:
# never run; Aras checks "groups in Illustrator"), so a booklet drawing (itself one Form XObject via show_pdf_page)
# opens as Drawing > Trees > tree. Each group's name is also written as marked content (/G69 <</Name (...)>> BDC ...
# EMC) for readers that list it. Draw order is never changed: a kind that comes back after another kind starts a
# second group of that kind (counted as repeats in the log). Items under no open group go to kind "other" (one element
# per run) + one WARNING per drawing.
#   wp_grp_of(shape) -> "<kind>/<id>" or None   the group of an items.json shape dict (Ix stamps "grp" on every
#                                               shape at export, item_export.py)
#   wp_groups_log(page) -> "groups <page> kinds=n elements=n untagged=n"   one line per page (after its drawings)
# Two ways to tag, same result: markers in pg.items, or pg.grp = a list parallel to pg.items ("<kind>/<id>" or None
# each; the booklet's form, S9) with pg.grp_root = the drawing id (its name, marked content round the kinds).
# Stats key: pg.page if set, else the PDF title.
WP_GRP_STATS = {}           # page -> dict(kinds=set, elements=n, untagged=n, repeats=n, drawings=n)


def wp_grp_of(shape):
    return (shape.get("grp") or None) if isinstance(shape, dict) else None


def wp_groups_log(page):
    st = WP_GRP_STATS.get(page)
    if not st:
        return u"groups %s kinds=0 elements=0 untagged=0" % page
    return u"groups %s kinds=%d elements=%d untagged=%d%s" % (
        page, len(st["kinds"]), st["elements"], st["untagged"],
        u" repeats=%d" % st["repeats"] if st["repeats"] else u"")


def _wp_split_grp(g, n):
    g = u"%s" % g
    if "/" in g:
        k, e = g.split("/", 1)
        return (k.strip() or "other"), (e.strip() or u"%s %d" % (k, n))
    return g, u"%s %d" % (g, n)


def _wp_set_obj(add, oid, b):
    add.objs[oid - 1] = b


def _wp_group_stream(pg, add, font, gs_res, title=None):
    """(page content stream, [(name, id)] for the page's /XObject): kinds and elements as nested Form XObjects"""
    seq = pg.items
    pgrp = getattr(pg, "grp", None)
    if pgrp is not None:                                  # S9 form: pg.grp parallel to pg.items (str or None each)
        seq = []
        for i_, it in enumerate(pg.items):
            seq.append(("grp", pgrp[i_] if i_ < len(pgrp) else None))
            seq.append(it)
    runs, cur, buf, untagged = [], None, [], 0
    for it in seq:
        if it[0] == "grp":
            g = it[1] if len(it) > 1 and it[1] else None
            if g != cur:
                if buf:
                    runs.append((cur, buf))
                    buf = []
                cur = g
            continue
        buf.append(it)
        if cur is None:
            untagged += 1
    if buf:
        runs.append((cur, buf))
    kinds, n_other = [], 0                                # [[kind, [(element name, items)]]] consecutive by kind
    for g, its in runs:
        if g is None:
            n_other += 1
            k, e = "other", u"other %d" % n_other
        else:
            k, e = _wp_split_grp(g, len(runs))
        if kinds and kinds[-1][0] == k:
            kinds[-1][1].append((e, its))
        else:
            kinds.append([k, [(e, its)]])
    bbox = "[0 0 {} {}]".format(_f(pg.W / PT), _f(pg.H / PT))
    base_id = add(b"")
    names, img = {}, []

    def form(stream, res_id):
        data = zlib.compress(stream, 6)
        return add(("<< /Type /XObject /Subtype /Form /BBox {} /Resources {} 0 R /Length {} /Filter /FlateDecode >>"
                    "\nstream\n".format(bbox, res_id, len(data))).encode("latin-1") + data + b"\nendstream")

    def mc(name, xname):
        return b"/G69 << /Name " + pdf_str(name) + b" >> BDC /" + xname.encode("latin-1") + b" Do EMC"
    el_ids = []                                           # per kind: [(E name, id, element name)]
    n_el = 0
    for k, els in kinds:
        row = []
        for e, its in els:
            n_el += 1
            row.append(("E%d" % n_el, form(_wp_run(its, pg.W, pg.H, add, names, img), base_id), e))
        el_ids.append(row)
    base = "/Font << /F1 {} 0 R /F2 {} 0 R >> /ExtGState << {} >>".format(font[0], font[1], gs_res)
    img_res = " ".join("/{} {} 0 R".format(n_, o_) for n_, o_ in img)
    objs_base = "<< {}{} >>".format(base, " /XObject << {} >>".format(img_res) if img_res else "")
    _wp_set_obj(add, base_id, objs_base.encode("latin-1"))
    page_xo, parts, seen = list(img), [], {}
    for i, (k, els) in enumerate(kinds):
        row = el_ids[i]
        res = add("<< {} /XObject << {} {} >> >>".format(base, img_res, " ".join(
            "/{} {} 0 R".format(n_, o_) for n_, o_, _e in row)).encode("latin-1"))
        kid = form(b"\n".join(mc(e, n_) for n_, _o, e in row), res)
        kn = "K%d" % (i + 1)
        page_xo.append((kn, kid))
        seen[k] = seen.get(k, 0) + 1
        parts.append(mc(k, kn))
    key = getattr(pg, "page", None) or (u"%s" % title if title else "page")
    st = WP_GRP_STATS.setdefault(key, dict(kinds=set(), elements=0, untagged=0, repeats=0, drawings=0))
    st["kinds"].update(seen)
    st["elements"] += n_el
    st["untagged"] += untagged
    st["repeats"] += sum(v - 1 for v in seen.values())
    st["drawings"] += 1
    if untagged:
        msg = u"%s: %d item(s) with no group went to kind \"other\" (G6-9: tag them with ix_grp at the point of " \
              u"drawing)" % (title or key, untagged)
        if "wn_warn" in globals():
            wn_warn(key, "groups", msg)                                                         # noqa: F821
        else:
            WP_IMG_LOG.append(msg)
    root = getattr(pg, "grp_root", None)
    if root:                                              # the drawing's own name round its kinds (no extra form:
        parts = [b"/G69 << /Name " + pdf_str(u"%s" % root) + b" >> BDC"] + parts + [b"EMC"]   # show_pdf_page's
    return b"\n".join(parts), page_xo                    # Form XObject is the drawing group)

def _tree_rand(x, y):
    """A small repeatable random stream from the tree's position (the same in every Python)."""
    s = [(int(round(x * 100.0)) * 73856093 ^ int(round(y * 100.0)) * 19349663) & 0x7FFFFFFF or 1]

    def nxt():
        s[0] = (s[0] * 1103515245 + 12345) & 0x7FFFFFFF
        return s[0] / 2147483648.0
    return nxt

# ---------------------------------------------------------------- composing the board from drawn parts
# v10: the page block is drawn in booklet print mm and placed on the board at 1 / BK_S (xform). Text, lines and
# dashes scale with it, as a reduced print does.
def items_bbox(items):
    xs, ys = [], []
    for it in items:
        k = it[0]
        if k == "poly":
            for r in it[1]:
                xs += [p[0] for p in r]
                ys += [p[1] for p in r]
        elif k == "line":
            xs += [p[0] for p in it[1]]
            ys += [p[1] for p in it[1]]
        elif k == "circle":
            _, cx, cy, r = it[:4]
            xs += [cx - r, cx + r]
            ys += [cy - r, cy + r]
        elif k == "text":
            _, s, x, y, size, color, bold, align, mat, halo = it
            w = text_w(s, size, bold)
            f = {"L": 0.0, "C": -0.5, "R": -1.0}.get(align, 0.0)
            (a, b), (c, d) = mat if mat else ((1.0, 0.0), (0.0, 1.0))
            for u, v in ((f * w, -0.25 * size), ((f + 1) * w, -0.25 * size), (f * w, CAP * size),
                         ((f + 1) * w, CAP * size)):
                xs.append(x + a * u + c * v)
                ys.append(y + b * u + d * v)
    if not xs:
        return (0.0, 0.0, 0.0, 0.0)
    return (min(xs), min(ys), max(xs), max(ys))

def xform(items, s, dx, dy):
    """The items scaled by s about the origin, then moved by (dx, dy)."""
    def T(p):
        return (dx + s * p[0], dy + s * p[1])
    out = []
    for it in items:
        k = it[0]
        if k == "poly":
            _, rings, fill, stroke, lw, dash, stripes, alpha = it
            st = (stripes[0], stripes[1] * s, stripes[2] * s) + tuple(stripes[3:]) if stripes else None
            out.append(("poly", [[T(p) for p in r] for r in rings], fill, stroke, lw * s,
                        [d * s for d in dash] if dash else dash, st, alpha))
        elif k == "line":
            _, pts, stroke, lw, dash, cap = it
            out.append(("line", [T(p) for p in pts], stroke, lw * s, [d * s for d in dash] if dash else dash, cap))
        elif k == "circle":
            _, cx, cy, r, fill, stroke, lw = it
            out.append(("circle", dx + s * cx, dy + s * cy, r * s, fill, stroke, lw * s))
        elif k == "text":
            _, t, x, y, size, color, bold, align, mat, halo = it
            out.append(("text", t, dx + s * x, dy + s * y, size * s, color, bold, align, mat, halo))
        elif k == "grp":                                  # G6-9 group marker (item_export ix_grp): kept as it is
            out.append(it)
    return out

# ---------------------------------------------------------------- drawing helpers (page mm, y up)
def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

def ps_node_col(n):
    """v24 (round 9, G9-6, PLAN §cause f2): an element number's disc colour from the hue table: WAT r1 (the 1-11 chain's
    water colour, = v23's COL river_dark 32525F), element 10 CTX r1 (= v23's COL ink 4A3F35); a palette file no
    longer changes them"""
    try:
        return hue("WAT", 1) if int(n) != 10 else hue("CTX", 1)
    except (TypeError, ValueError):
        return hue("WAT", 1)


PS_NODE_FS = (0.82, 0.66)                             # node(): digit size / disc radius, one digit / two digits
PS_NODE_IN = 0.74                                     # node(): the filled inner disc's share of the radius


def node(pg, x, y, n, opt, r=3.2):
    """Element number (the old card numbers, 1-11, on every drawing): a roundel in A, a square in B."""
    d = ps_node_col(n)                                # v24 (r9 G9-6): the hue table (was COL river_dark / ink)
    if opt == "A":
        pg.circle(x, y, r, fill=COL["white"], stroke=d, lw=0.3)
        pg.circle(x, y, r * 0.74, fill=d)
    else:
        s = r * 0.92
        pg.poly([[(x - s, y - s), (x + s, y - s), (x + s, y + s), (x - s, y + s)]], fill=COL["white"], stroke=d,
                lw=0.3)
        s *= 0.74
        pg.poly([[(x - s, y - s), (x + s, y - s), (x + s, y + s), (x - s, y + s)]], fill=d)
    fs = r * (PS_NODE_FS[0] if n < 10 else PS_NODE_FS[1])
    pg.text(str(n), x, y - fs * CAP / 2, fs, COL["white"], bold=True, align="C")
    return (x - r, y - r, x + r, y + r)

# ---------------------------------------------------------------- shared modules (revision 29 Oct, T2a / T2b)
# v10: the level table (data first), the section parts before the plants, the figures (M7, through ps_fig
# and ps_people), the basemap for the key map. Names checked: no module name is defined by this script.
def bergama_data(name, _c={}):
    """Built-in data kept in Downloads/Bergama/Data/bergama_proposal_sections_data.py (Aras 25 Oct 21:29, scripts shortened): runs its
    section `name` here, as if it were written in this place. The file is read once per run; a missing file or one
    from another version of this script stops the script with a message saying which file to copy."""
    import os as _os, hashlib as _hl
    if not _c:
        p_ = _os.path.join(("D:\\Bergama" if _os.path.isdir("D:\\Bergama\\scripts") else _os.path.join(_os.path.expanduser("~"), "Downloads", "Bergama")), "Data", "bergama_proposal_sections_data.py")
        if not _os.path.isfile(p_):
            raise RuntimeError("Data file missing: copy bergama_proposal_sections_data.py from the run kit's Data folder into " + _os.path.dirname(p_))
        with open(p_, encoding="utf-8", newline="") as f_:
            for part_ in f_.read().split("\n#@@ ")[1:]:
                k_, _, b_ = part_.partition("\n")
                _c[k_] = b_
    b_ = _c.get(name)
    if b_ is None or _hl.md5(b_.encode("utf-8")).hexdigest() != {'LEVELS': '3cc5394beb1de45118b6226d608a766b', 'NAMES': '06f1746b6cc05729b557d9f37713906f', 'SKETCH_SRC': '22452ad9f0134d69098adc6b915fe229'}.get(name):
        raise RuntimeError("Data file bergama_proposal_sections_data.py is not the one made with this script version (part " + name +
                           "): copy it again from the same run kit as the script")
    exec(compile(b_, "bergama_proposal_sections_data.py:" + name, "exec"), globals())


bergama_data("LEVELS")

# ---- Level table reader (H-levels 29 Oct 2026; WO-T2a-2) ------------------------------------------------------------
# Reads LEVELS (../common/data/LEVELS.py: one row per cut crossing, every number a {value, status, source[, public]}
# dict; the row schema and how to add a row are at the top of that file). Include the data first:
#   #@include ../common/data/LEVELS.py
#   #@include ../common/levels.py
# Values come back as floats rounded to 2 decimals (levels and heights m, widths cm), None where a field is absent or
# has no value (a bank with no crest). No drawing and no label text here: nothing about a status is ever printed on a
# page (Aras); level_public_source() gives the one source text a page may print, and only for a published source.
# A cut id with one crossing names its row ("S4", "W1"); S5 and S6 have rows "S5-1".."S5-3", "S6-1".."S6-3", and
# their bare id ("S5") is accepted only where the answer is the same on every crossing (ends, end labels).

def _lv_rows():
    """the LEVELS rows, or a clear stop when the data part was not included"""
    rows = globals().get("LEVELS")
    if rows is None:
        raise RuntimeError("LEVELS data missing: include ../common/data/LEVELS.py before ../common/levels.py")
    return rows


def level_ids():
    """the row ids in table order"""
    return [r["id"] for r in _lv_rows()]


def _lv_cut_rows(cid):
    """the rows of a bare cut id ("S5" -> its crossing rows), [] when there are none"""
    return [r for r in _lv_rows() if r.get("cut") == cid]


def level_cut(cid):
    """the row dict of cut (crossing) cid (an alias such as F1 -> W1, F3 -> S4 is accepted); KeyError naming the
    known ids"""
    for r in _lv_rows():
        if r["id"] == cid:
            return r
    for r in _lv_rows():
        if cid in (r.get("aliases") or ()):
            return r
    many = _lv_cut_rows(cid)
    if len(many) == 1:
        return many[0]
    if many:
        raise KeyError("level cut %s crosses the stream %d times: use one of %s"
                       % (cid, len(many), ", ".join(r["id"] for r in many)))
    raise KeyError("no level cut %r; known: %s" % (cid, ", ".join(level_ids())))


def _lv_value(cid, key, side=None):
    """the {value, status, source} dict of a field (side "NE"/"SW" for a bank field), None if absent"""
    r = level_cut(cid)
    if side is not None:
        if side not in ("NE", "SW"):
            raise KeyError("level side must be 'NE' or 'SW', not %r" % (side,))
        r = r.get(side) or {}
    v = r.get(key)
    return v if isinstance(v, dict) and "value" in v else None


def _lv_r2(x):
    return None if x is None else round(float(x), 2)


def level(cid, key, side=None):
    """the value of a field as a float (level("S4", "bed"), level("W1", "top", "NE"), level("S4", "q500")); None if
    the field is absent or has no value"""
    v = _lv_value(cid, key, side)
    return None if v is None else _lv_r2(v["value"])


def level_status(cid, key, side=None):
    """"s" surveyed / "i" interpolated / "a" assumed / "c" calculated; internal tracking only, never printed"""
    v = _lv_value(cid, key, side)
    return None if v is None else v.get("status")


def level_public_source(cid, key, side=None):
    """the source to print, only when it is publicly available (e.g. the SYGM 2019 report); else None. Internal
    sources (the survey, scripts, decisions, "calculated", "assumed", ...) are never returned (Aras 29 Oct)"""
    v = _lv_value(cid, key, side)
    return None if v is None else (v.get("public") or None)


def _lv_ends_row(cid):
    """the row holding the cut line: a bare S5/S6 id takes its first crossing (all crossings share the line)"""
    try:
        return level_cut(cid)
    except KeyError:
        many = _lv_cut_rows(cid)
        if not many:
            raise
        return many[0]


LV_ENDS_OVERRIDE = {}     # round 4 (S4, N4 b): {cut: ((x1, y1), (x2, y2))} a script that draws a cut on another line
                          # than the table's (site board: S5 across the stream at one crossing) sets it each run;
                          # empty in every other script, so nothing changes there


def level_ends(cid):
    """((x1, y1), (x2, y2)): the cut's two ends in survey m, unprimed end first (LV_ENDS_OVERRIDE first)"""
    r_ = _lv_ends_row(cid)
    ov = LV_ENDS_OVERRIDE.get(r_.get("cut") or cid) or LV_ENDS_OVERRIDE.get(cid)
    if ov:
        return (float(ov[0][0]), float(ov[0][1])), (float(ov[1][0]), float(ov[1][1]))
    (a, b) = r_["ends"]["value"]
    return (float(a[0]), float(a[1])), (float(b[0]), float(b[1]))


def level_end_labels(cid):
    """(label1, label2) of the ends, e.g. ("S1", "S1'"); ("SW", "NE") on the W cuts"""
    a, b = _lv_ends_row(cid)["ends"]["labels"]
    return a, b


def level_depth(cid, side):
    """bank (or wall) top minus bed on side "NE"/"SW" (m, 2 decimals); None where the bank has no crest"""
    top, bed = level(cid, "top", side), level(cid, "bed")
    return None if top is None or bed is None else round(top - bed, 2)


def level_flood_depth(cid, which):
    """flood level minus bed (m, 2 decimals); which = "q100" or "q500" (100 / 500 and "Q100" also accepted)"""
    k = str(which).lower()
    k = k if k.startswith("q") else "q" + k
    if k not in ("q100", "q500"):
        raise KeyError("level flood must be q100 or q500, not %r" % (which,))
    q, bed = level(cid, k), level(cid, "bed")
    return None if q is None or bed is None else round(q - bed, 2)


# ---- cut registry (H-B 30 Oct 2026, M8): one entry per LEVELS row; every section on every page reads its levels here,
# never types them. Printed name = the row id (W1, never F1: PLAN T1).
def level_name(cid):
    """the one printed name of a cut: the row id ("F1" -> "W1", "F3" -> "S4")"""
    return level_cut(cid)["id"]


def level_avg_flow(cid):
    """water level at the mean yearly flow (m a.s.l., 2 decimals): the level a section draws its water at (G8)"""
    return level(cid, "avg_flow")


def level_month_depth(cid, month):
    """(round 3, A2, DATA-1) the mean water depth above the bed (m) in month 1-12 at a cut with a depth_month row (S4):
    the higher of the two gauge routes (Kömürcü, Ilıca), as the water board's DEPTH rule; None without the row"""
    v = _lv_value(cid, "depth_month")
    if v is None:
        return None
    d = v["value"]
    m = (int(month) - 1) % 12
    return max(float(d["komurcu"][m]), float(d["ilica"][m]))


def level_season_depth(cid, months):
    """the mean of level_month_depth over months (1-12, e.g. (12, 1, 2) for winter); None without the row"""
    ds = [level_month_depth(cid, m) for m in months]
    if not ds or any(d is None for d in ds):
        return None
    return sum(ds) / float(len(ds))


def level_registry(cid):
    """the registry entry of a cut: dict(id, name, location, chainage_m, walled, bed, avg_flow, avg_flow_depth, q100,
    q500, walls={NE: (type, top), SW: (type, top)}, bed_width_cm, pages (booklet), aliases); levels m a.s.l."""
    r = level_cut(cid)
    i = r["id"]
    return dict(id=i, name=r.get("name"), location=r.get("location"), chainage_m=level(i, "chainage_m"),
                walled=bool(r.get("walled")), bed=level(i, "bed"), avg_flow=level(i, "avg_flow"),
                avg_flow_depth=level(i, "avg_flow_depth"), q100=level(i, "q100"), q500=level(i, "q500"),
                walls=dict((s_, ((r.get(s_) or {}).get("type"), level(i, "top", s_))) for s_ in ("NE", "SW")),
                bed_width_cm=level(i, "bed_width_cm"), pages=list(r.get("booklet_pages") or []),
                aliases=list(r.get("aliases") or []))


def level_registry_all(page=None):
    """every registry entry in table order; page = a booklet page number ("12") keeps only the cuts drawn there"""
    out = [level_registry(i) for i in level_ids()]
    return [e for e in out if page is None or str(page) in e["pages"]]

# v16 (G16, D9): one spelling per bridge and place (bridge_name, place_name, cut_end_labels); DATA-1: the surveyed
# sections of the four cuts (ground every 1 m), the water board's data part, read as data (no code copied)
bergama_data("NAMES")
# ---- Names (round 3, A2, 31 Oct 2026; G16 / D9): every printed bridge or place name comes from data/NAMES.py ---------
#   bridge_name(code, short=False)   "K3" -> "Tabak Köprüsü" (short: "Tabak", only where the full name is in the
#                                     same drawing's key or title); unknown code -> KeyError (never print a K-code)
#   bridges_in_order()               the codes upstream first: K1, K2, K4, K3, K5, K6 (lists, keys, rulers)
#   place_name(key)                  "bank_NE" -> "Kale side · north bank", "stream" -> "Selinos stream"
#   cut_end_labels(cid)              ("W3", "W3'") the cut id + prime at its ends (D6)
#   landmark_name(key, descr=None)   round 4 (S1, G-R4-11): "kizil_avlu" -> "Kızıl Avlu"; descr=True adds the table's
#                                     English descriptor ("Kızıl Avlu · Hadrian's temple"), descr="text" adds that text;
#                                     unknown key -> KeyError (never type a landmark name locally)
#   landmark_keys()                  the landmark keys in the table
#   name_key(s)                      round 5 (S2): a name as a match key (single spaces, lower case, İ as i)
#   landmark_match(raw, p=None, r_m=60.0, near_m=150.0)   round 5 (S2, A11): the table key a survey / OSM / typed name
#                                     stands for, or None: the table name or an "alias" (whole name); a joined survey
#                                     label that starts with a table name ("Kızıl Avlu Tapınağı Mısır Tanrıları") when
#                                     p lies within near_m of the row's "at"; an "alias_near" word ("Hamam") only
#                                     within r_m of "at"
#   place_label(raw, p=None)         round 5 (S2): the table's one spelling for raw, or None when the table has no row
#                                     (the caller leaves the name out and logs it: never print an unchecked name)
#   street_label(raw)                round 5 (S2): an OpenStreetMap street name as printed: the table's spelling when
#                                     the table has the street (Kınık Caddesi ...), else the OSM tag as mapped
#   keymap_places(box=None)          round 5 (S2, G-R5-3): [(name, (x, y), key)] the table's key-map places ("at" +
#                                     "km"), best first, inside box (survey m) when given
# Needs data/NAMES.py included before it.


def bridge_name(code, short=False):
    """the one spelling of a bridge by its internal code (K1-K6, any case)"""
    row = NAMES["bridges"][str(code).strip().upper()]
    return row["short"] if short else row["name"]


def bridges_in_order():
    """the bridge codes in stream order, upstream first"""
    b = NAMES["bridges"]
    return sorted(b, key=lambda c: b[c]["order"])


def place_name(key):
    """the one spelling of a place (stream, banks, sides)"""
    return NAMES["places"][key]


def cut_end_labels(cid):
    """D6: the labels at a cut's two ends: the cut id and the id with a prime ("W3", "W3'")"""
    c = str(cid).strip()
    return c, c + u"'"


def landmark_name(key, descr=None):
    """the one (Turkish) spelling of a landmark, optionally followed by an English descriptor"""
    row = NAMES["landmarks"][str(key).strip().lower()]
    if descr is True:
        d = row.get("descr")
        if not d:
            raise KeyError(u"landmark %s has no descriptor in the names table" % key)
    else:
        d = descr or None
    return row["name"] + (u" · " + d if d else u"")


def landmark_keys():
    """the landmark keys in the names table"""
    return sorted(NAMES["landmarks"])


def name_key(s):
    """round 5 (S2): a name as a match key: single spaces, lower case, Turkish İ / I handled (İ -> i, I -> ı)"""
    s = u" ".join((s or u"").split()).replace(u"\u0130", u"i").replace(u"I", u"\u0131")
    return s.lower().replace(u"i\u0307", u"i")


def landmark_match(raw, p=None, r_m=60.0, near_m=150.0):
    """round 5 (S2, A11): the names-table key that raw (a survey label, an OSM tag, a typed literal) stands for, or
    None. Rules, in order: (1) the table name or one of its "alias" forms, whole name; (2) raw starts with the table
    name and p (survey m) lies within near_m of the row's "at" (survey labels inside one footprint are joined, e.g.
    "Kızıl Avlu Tapınağı Mısır Tanrıları"); (3) raw is one of the row's "alias_near" words and p lies within r_m of
    "at" (survey "Hamam" -> Tabaklar Hamamı)."""
    k = name_key(raw)
    if not k:
        return None
    rows = NAMES["landmarks"]
    for key, row in rows.items():
        if k == name_key(row["name"]) or k in [name_key(a) for a in row.get("alias") or ()]:
            return key

    def near(row, r):
        at = row.get("at")
        return p is not None and at is not None and (p[0] - at[0]) ** 2 + (p[1] - at[1]) ** 2 <= r * r
    for key, row in rows.items():
        nk = name_key(row["name"])
        if k.startswith(nk + u" ") and near(row, near_m):
            return key
    for key, row in rows.items():
        if k in [name_key(a) for a in row.get("alias_near") or ()] and near(row, r_m):
            return key
    return None


def place_label(raw, p=None):
    """round 5 (S2, G-R5-11): the table's one spelling for a place name, or None when the table has no row for it"""
    key = landmark_match(raw, p)
    return landmark_name(key) if key else None


def street_label(raw):
    """round 5 (S2, G-R4-11): a street name as printed: the table's spelling when the table records the street, else
    the OpenStreetMap tag as mapped (a public source, Turkish as tagged)"""
    key = landmark_match(raw)
    return landmark_name(key) if key else u" ".join((raw or u"").split())


def keymap_places(box=None):
    """round 5 (S2, G-R5-3): the places a key map may name: [(name, (x, y), key)] for every table row with "at" and
    "km", in "km" order, inside box = (x0, y0, x1, y1) survey m when given"""
    out = []
    for key, row in NAMES["landmarks"].items():
        at, rk = row.get("at"), row.get("km")
        if at is None or rk is None:
            continue
        if box is None or (box[0] <= at[0] <= box[2] and box[1] <= at[1] <= box[3]):
            out.append((rk, row["name"], (float(at[0]), float(at[1])), key))
    out.sort(key=lambda r: r[0])
    return [(n, p, k) for _, n, p, k in out]

# v20: basemap.py brings keymap.py v3 with hues.py, annot.py, cch_points.py (round 6, S1): never included again here
# ---- Shared basemap (revision 29 Oct 2026, brief 02 §1, WO-T2a-1) -------------------------------------------------
# ONE base for every map of the booklet (site board, water board, city link, masterplan, agriculture): the same
# stream, streets, buildings, green, tree cover, fields and contours, switched on and off per page by its MODE, with a
# per-drawing override (D5: Zones a, Feeling b stream only, Sound b stream + main roads, Smell b stream only ...).
#
# WHERE THE DATA COMES FROM (decided 29 Oct, T2a): not from the open Rhino file. The site board already builds the
# whole site model once (survey of Bergama_Altlik.3dm + OpenStreetMap + WorldCover, cached); it calls
# basemap_export(S) once a run and writes Downloads/Bergama/cached/basemap/basemap.json. Every other script reads that
# file with basemap_load(). Inside the analysis frame (site_alan) the layers are the site board's own (survey quality,
# exactly as p.06 draws them); between the frame and the wider EXTENT they are OpenStreetMap's (Data/bergama_osm.osm),
# so p.21 reaches the Asklepion, the Akropol, the cable car and the museum, and p.16's frames can widen. Scripts that
# run before the site board in the chain (zone base, masterplan, water balance) read the file of the last run; before
# the very first site board run there is no file: basemap_load() returns None, logs it, and every draw call draws
# nothing (the caller's own drawing goes on).
#
# GEOMETRY: survey metres everywhere. Line widths and marker sizes are PRINT mm on the booklet page, so a call needs
# the drawing's scale denominator only where a size in mm becomes metres (cut-line markers). Colours: hex 'RRGGBB'.
# A draw call returns ITEMS, bottom first; the caller turns them into its own page calls (basemap_draw does that
# through two or three small functions the caller gives). Items:
#   ("fill", rings, hex, alpha, nonzero)        rings = [[(x, y), ...], ...] (outlines and their holes)
#   ("line", pts, hex, width_mm, dash_mm, alpha) dash_mm = None or [on, off, ...] in print mm
#   ("text", s, (x, y), size_mm, hex, bold, align)   align as the scripts' text calls ("MC" = middle centre)
# M3 (revision 30 Oct 2026, H-A): the 29 Oct modes and switches are kept as they were; added the layers study_area
# (calisma_alan, ONE outline reused on every map, R28_STUDY_LINE), names (place names) and the building styles "plan" /
# "plan_faint" (M11: block outlines + roof reading, no stripes), the modes "base" (the faint base of a map page) and
# "key" (key maps, M4), the water drawn by M5 (water_plan, when included) and keymap_items (M4). The data carries per
# building its height (h, floors) and a "blocks" layer (buildings sharing a wall merged: no fake division lines).
import os as _bm_os
import json as _bm_json
import math as _bm_math

BASEMAP_FILE = _bm_os.path.join(("D:\\Bergama" if _bm_os.path.isdir("D:\\Bergama\\scripts") else _bm_os.path.join(_bm_os.path.expanduser("~"), "Downloads", "Bergama")), "cached", "basemap",
                                "basemap.json")
BASEMAP_FORMAT = 2               # round 5 (S2): 2 = buildings carry "fabric" and "annex", land cover adds grass / shrub
BASEMAP_FORMATS_READ = (1, 2)    # a format 1 file (written before round 5) still reads: key maps then draw one house
#                                  tone and log a FLAG until the site board has written format 2
BASEMAP_MARGIN = 250.0           # m: the extent reaches this far beyond the farthest REACH place
# the places the extent must hold (survey m; the heritage loop's positions, selinus_board parts/15j_r28_heritage.py)
BASEMAP_REACH = ((u"Asklepion", (29077.3, 31867.3)),          # OSM ticket building
                 (u"Akropol", (30209.0, 33177.0)),            # Trajaneum, OSM way 1410335587
                 (u"Teleferik", (30720.4, 32370.1)),          # valley station, OSM node 2295928011
                 (u"Bergama Müzesi", (29560.0, 31358.0)))

# tones: the p.06 stream edge plan's (selinus_board MPL, R28E_*) so the detailed mode is p.06's base
BM_COL = dict(bld="A7A299", bld_osm_edge="736A62", her="E4CAC9", her_edge="AF7474", water="91ADB4",
              water_edge="5D7F8D", tree="C4CCB5", park="DFEBC0", grass="DFEBC0", field="C6C08D", road="CFCCC5",
              road_edge="847E75", ink="2C2219", contour="BDB7B0", cut="2C2219")
BM_FAINT = dict(bld="D3D0CB", bld_veryfaint="E9E7E3", road="E2E0DB", road_line="B9B4AC")
# round 4 (S2, G-R4-4, PLAN §4.3): the MUTED base under every map page: light houses with a closed block outline,
# light streets with their edges, every outline after every fill (CHK-3 §1.5-1.6); heritage a pale rose.
BM_MUTED = dict(bld="EDEBE6", bld_edge="C9C5BC", her="F1E6E5", her_edge="CDAAAA", road="F4F2EE", road_edge="CFCBC2",
                name="9A948A", lw=0.12)
# round 5 (S2, G-R5-3, D3, U69 "just draw it like page 2"): the key-map look = the p02 map (site board plan 01) at
# small scale. BM_FABRIC is the site board's FABRIC_PLAN (selinus_board/parts/14_tsec_wind_arrows.py v40) moved to
# common as hex (the site board keeps its own name for it until its round 5 pass reads this table). BM_KEY: the p02
# ground tones (site board parts/01__gh_inputs.py CAT, GREEN_SUB, TREE_COLS, PAPER, BLUE_D; parts/17_board_fits.py
# LC_CLASSES), lightened toward the paper by "light" (greens) and "fabric_light" (houses, = p02 P02_IN_LIGHT 0.40)
# so the red cut symbols lead; design values.
BM_FABRIC = {"monument": "AF7474", "sacred": "8B3A3F", "traditional": "4A3F35", "block": "7A6E60",
             "regular": "BCB794", "selfbuilt": "DCD5C2", "large": "FAF8F1", "construction": "E6E0C8",
             "unsurveyed": "D8D5CC"}   # round 9 (S3): houses beyond the survey (OpenStreetMap), = HUE CTX r4
BM_KEY = dict(paper="F1EDDF", grass="ABB287", shrub=("8F9A68", "F1EDDF", 0.3), trees="74804F", farmland="BDB57A",
              orchard=("98A271", "4A3F35", 0.12), park="8F9A68", wood="74804F", agri="BDB57A", water="7FA4B3",
              water_edge="5E8494", road="FAF8F1", road_line="DCD5C2", bridge="4A3F35", light=0.35, fabric_light=0.40,
              annex=0.45, lw=0.12)


def _bm_mix(a, b, t):
    """hex a mixed t of the way toward hex b (the site board's mix on hex)"""
    return "".join("%02X" % int(round(int(a[j:j + 2], 16) + (int(b[j:j + 2], 16) - int(a[j:j + 2], 16)) * t))
                   for j in (0, 2, 4))


def bm_key_col(name, light=None):
    """round 5 (S2): a BM_KEY tone as hex ('shrub' / 'orchard' are mixes), mixed light (default BM_KEY['light'] for
    ground tones, none for paper / water / road / bridge) toward the paper"""
    v = BM_KEY[name]
    c = _bm_mix(*v) if isinstance(v, tuple) else v
    if light is None:
        light = 0.0 if name in ("paper", "water", "water_edge", "road", "road_line", "bridge") else BM_KEY["light"]
    return _bm_mix(c, BM_KEY["paper"], light) if light else c


def bm_fabric_col(b, light=None):
    """round 5 (S2): a basemap building's key-map colour by its urban fabric (format 2 "fabric"; round 9:
    "unsurveyed" when the file has none, i.e. OpenStreetMap houses beyond the frame), annexes paler (the p02 rule),
    mixed BM_KEY['fabric_light'] toward the paper"""
    c = BM_FABRIC.get(b.get("fabric") or "unsurveyed", BM_FABRIC["unsurveyed"])
    if b.get("annex"):
        c = _bm_mix(c, BM_KEY["paper"], BM_KEY["annex"])
    return _bm_mix(c, BM_KEY["paper"], BM_KEY["fabric_light"] if light is None else light)


class _BmIt(tuple):
    """round 5 (S2, G-R5-8): a basemap item that knows its map layer (.layer, a map_layers ML_LAYERS name): reads as
    the plain tuple everywhere; map_draw files a flat base list by it, so the stream is drawn above every tint"""
    pass


def _bm_tag(t, layer, ctx=None, cls=None):
    o = _BmIt(t)
    o.layer = layer
    o.ctx = ctx              # round 9 (S3): the G9-4 context letter a-j (modes "context" / "keymap"), else None
    o.cls = cls              # round 9 (S3): the item's class (fabric, land cover, street class, "name", ...)
    return o


# contours coloured to the relief (G-R4-4, U48): green tones, lighter = lower (palette 3C4733 and its 89986A tints)
BM_HEIGHT_RAMP = ("C9D6B0", "A7B68C", "89986A", "3C4733")
BM_LW = dict(contour=(0.07, 0.13), contour_topo=(0.08, 0.14), water_edge=0.18, covered=0.30, bridge=0.30,
             road_edge=0.12, osm_edge=0.08, her_edge=0.12, main=0.45, secondary=0.32, lane=0.22, path=0.10, river_osm=0.6,
             stream_osm=0.35, cut=0.35)
BM_COVERED_DASH = (1.6, 0.9)     # mm: the covered course

# the modes of 02 §1; a value per layer: False = off, True = on, "faint" / "veryfaint" = buildings or streets faint,
# a tuple of street classes ("main", "lane", "path") = only those as centrelines, "height" = contours by height
BASEMAP_MODES = {
    "detailed": dict(stream=True, streets=True, buildings=True, green=True, trees=True, fields=True, contours=True,
                     study_area=False, names=False),
    "simple": dict(stream=True, streets="faint", buildings="faint", green=False, trees=False, fields=False,
                   contours=False, study_area=False, names=False),
    "minimal": dict(stream=True, streets=("main", "lane"), buildings="veryfaint", green=False, trees=False,
                    fields=False, contours=False, study_area=False, names=False),
    "topographic": dict(stream=True, streets=False, buildings="faint", green=False, trees=False, fields=False,
                        contours="height", study_area=False, names=False),
    # M3 (30 Oct): the faint base under a map page's message (G5), and the key map's base (M4)
    "base": dict(stream=True, streets="faint", buildings="plan_faint", green=False, trees=False, fields=False,
                 contours=False, study_area=True, names=False),
    "key": dict(stream=True, streets=("main",), buildings="veryfaint", green=False, trees=False, fields=False,
                contours=False, study_area=True, names=False),
    # round 4 (S2, G-R4-4): the muted base of map_layers.ml_base; the study line is drawn by map_draw in its own
    # layer (above the project fills), so it is off here; contours are switched on by the call ("height")
    "muted": dict(stream=True, streets="muted", buildings="muted", green=False, trees=False, fields=False,
                  contours=False, study_area=False, names=False),
    # round 5 (S2, G-R5-3): the key map = the p02 look at small scale: land cover and green ground, houses by urban
    # fabric (fills only, no outlines at key-map scales), the stream blue (a flat fill: legible at 1:50,000+), light
    # street areas, bridges; the study line and names are the key map's own
    "keymap": dict(stream=True, streets="key", buildings="fabric", green=True, trees=True, fields=True,
                   contours=False, study_area=False, names=False),
    # round 9 (S3, G9-4, A1 C2): the map context, layers a-j to the window's edge (SON page2/7/9 the floor); mode
    # "keymap" now draws the same layers quieter (every street class, G9-5); the study line is map_draw's own layer
    "context": dict(stream=True, streets=True, buildings="fabric", green=True, trees=True, fields=True,
                    contours=True, study_area=False, names=True),
}
# M3 layer list -> switches: basemap_layers accepts these names too (buildings, streets, water, topography,
# study_area, names; green, trees, fields as before)
BM_LAYER_ALIAS = dict(water="stream", topography="contours")
# round 4 (S2, G-R4-4, U18/U19): ONE study-area line everywhere: violet long-dash-dot, its own hue (never ink, grey
# or a road colour); r28_style.py R28_STUDY_LINE holds the same values (either file may be included first)
BM_STUDY_LINE = dict(colour="6A4C93", width_mm=0.35, dash_mm=(3.0, 0.8, 0.6, 0.8))
BM_NAME_MM = 2.47                  # place names: the M1 label size (7 pt)
_BM_MEMO = {}
_BM_WARN = []

# ---- round 9 (S3, 11 Nov 2026; BRIEF G9-4, A1 C2, PLAN.md §spec S3): mode "context" = the map context layers a-j ----
# drawn to the window's edge in the G9-4 order land cover (e) -> terrain (i) -> buildings (d) -> streets (a) ->
# stream (f) -> bridges (g) -> names (b, c, f, g, h); the project follows (map_draw), the study line (j) is
# map_draw's own layer. Mode "keymap" draws the same layers quieter (G9-5, PLAN S4). Colours from the hue table r9
# (FAB, LC, STR, WAT, CTX families). Every item carries .layer, .ctx (the letter) and .cls (its class).
BM_CTX_LETTERS = (("a", u"streets"), ("b", u"main street names"), ("c", u"mahalle names"),
                  ("d", u"buildings by fabric"), ("e", u"land cover"), ("f", u"stream and its name"),
                  ("g", u"bridges and their names"), ("h", u"heritage and landmark names"), ("i", u"terrain"),
                  ("j", u"study area"))
BM_CTX_SRC = dict(a=u"basemap.json layers street_areas / streets_in / streets_out",
                  b=u"basemap.json layers street_names", c=u"basemap.json layers mahalle",
                  d=u"basemap.json layers buildings", e=u"basemap.json layers lc / zones",
                  f=u"basemap.json layers water / water_out / waterways_out",
                  g=u"basemap.json layers bridges / bridges_out / bridge_names",
                  h=u"names table landmarks (NAMES r9) + basemap.json layers names",
                  i=u"basemap.json layers contours / contours_out", j=u"basemap.json layers study")
BM_UNMAPPED = "F1EDDF"             # "unmapped ground" (G9-4 item 3): the p02 paper tone BM_KEY paper; design value
BM_STR_W = dict(main=0.85, secondary=0.55, lane=0.30, path=0.10)        # mm: MV_W (SB:18495); path = BM_LW path
BM_STR_W_KEY = dict(main=0.40, secondary=0.28, lane=0.14, path=0.0)     # mm, key maps (quiet); design values
BM_STR_LANE_DEN = 2500.0           # at 1:2,500 and larger the surveyed street areas show the lanes (no centreline)
BM_BLD_EDGE_MM = 0.10              # G9-4 (d): stroke <= 0.1 mm; half of it at 1:10,000 and smaller (design value)
BM_BLD_EDGE_DARK = 0.25            # "one step darker": the fill mixed 25 % toward the ink (design value)
BM_CTX_QUIET = 0.35                # key maps: land cover, streets mixed toward the paper (= BM_KEY light)
BM_PT_MM = 25.4 / 72.0
BM_CTX_PT = dict(street=5.0, mahalle=5.0, bridge=5.0, place=5.0, place_r1=6.0, stream=6.0)   # pt (4-6, floor 4)
BM_STREAM_NAME = u"SELİNOS ÇAYI"   # G9-4 (f), not on p3 (U09: stream_name=False)
BM_CTX_NAME_CATS = ("her", "sacred", "culture")    # names-table "cat" always named; "civic" only where asked
BM_CTX_WORDS = dict(unmapped=u"Unmapped ground", trees=u"Woods", orchard=u"Orchards", shrub=u"Shrubland",
                    park=u"Parks and green", grass=u"Grassland", farmland=u"Fields", area=u"Street space",
                    main=u"Main street", secondary=u"Secondary street", lane=u"Local street", path=u"Footpath",
                    stream=u"Selinos stream", bridge=u"Bridge", contour=u"Contours")


# ------------------------------------------------------------------------------------------- reading
def basemap_load(path=None, log=None):
    """the basemap data (dict) written by the site board's basemap_export, read once a run; None when the file is
    missing or of another format (a line goes to log, a list, when given)"""
    p = path or BASEMAP_FILE
    if p in _BM_MEMO:
        return _BM_MEMO[p]
    d = None
    try:
        with open(p, "r", encoding="utf-8") as fh:
            d = _bm_json.load(fh)
        if not isinstance(d, dict) or d.get("format") not in BASEMAP_FORMATS_READ:
            if log is not None:
                log.append(u"WARNING: {} is of another format: the shared basemap is left out (run the site board "
                           u"once).".format(p))
            d = None
        elif log is not None:
            log.append(u"Shared basemap: {} ({}).".format(p, d.get("source", "")))
            if d.get("format") != BASEMAP_FORMAT:
                log.append(u"FLAG basemap format {} (no urban fabric per house): key maps draw one house tone until "
                           u"the site board writes format {}.".format(d.get("format"), BASEMAP_FORMAT))
    except Exception as ex:
        if log is not None:
            log.append(u"WARNING: the shared basemap {} could not be read ({}): maps are drawn without it until the "
                       u"site board has run once.".format(p, type(ex).__name__))
    _BM_MEMO[p] = d
    return d


def basemap_frame(D=None):
    """the analysis frame (site_alan) as four survey corners, upstream end first, from the data; None without data"""
    D = D if D is not None else basemap_load()
    return [tuple(p) for p in D["frame"]] if D else None


def basemap_extent(D=None):
    """the whole basemap's rectangle as four survey corners (frame axes); None without data"""
    D = D if D is not None else basemap_load()
    return [tuple(p) for p in D["extent"]] if D else None


def basemap_layers(mode, override=None):
    """the layer switches of a mode (BASEMAP_MODES) with a drawing's own changes laid over them, e.g.
    basemap_layers("minimal", {"streets": ("main",), "buildings": False}) for D5 Sound b (stream + main roads).
    M3 (30 Oct): override may also be a LIST of layer names = only those on (the others off), each at the mode's
    own value, e.g. basemap_layers("base", ["buildings", "water", "study_area"]); "water" = stream, "topography" =
    contours. buildings: True / "faint" / "veryfaint" / "plan" / "plan_faint" (M11) / False."""
    if mode not in BASEMAP_MODES:
        raise ValueError(u"basemap mode '{}' unknown: one of {}".format(mode, ", ".join(sorted(BASEMAP_MODES))))
    lay = dict(BASEMAP_MODES[mode])
    if isinstance(override, (list, tuple, set, frozenset)):
        want = set(BM_LAYER_ALIAS.get(k, k) for k in override)
        for k in want:
            if k not in lay:
                raise ValueError(u"basemap layer '{}' unknown: one of {}".format(k, ", ".join(sorted(lay))))
        on = dict(BASEMAP_MODES["detailed"], study_area=True, names=True)
        override = dict((k, (lay[k] or on[k]) if k in want else False) for k in lay)
    for k, v in (override or {}).items():
        k = BM_LAYER_ALIAS.get(k, k)
        if k not in lay:
            raise ValueError(u"basemap layer '{}' unknown: one of {}".format(k, ", ".join(sorted(lay))))
        lay[k] = v
    return lay


def _bm_bb(P):
    xs, ys = [p[0] for p in P], [p[1] for p in P]
    return min(xs), min(ys), max(xs), max(ys)


def _bm_hit(P, box):
    if box is None:
        return True
    b = _bm_bb(P)
    return not (b[2] < box[0] or b[0] > box[2] or b[3] < box[1] or b[1] > box[3])


def _bm_ramp(t):
    """BM_HEIGHT_RAMP at t in 0..1 (hex)"""
    t = min(1.0, max(0.0, t))
    n = len(BM_HEIGHT_RAMP) - 1
    i = min(n - 1, int(t * n))
    f = t * n - i
    a, b = BM_HEIGHT_RAMP[i], BM_HEIGHT_RAMP[i + 1]
    return "".join("%02X" % int(round(int(a[j:j + 2], 16) + (int(b[j:j + 2], 16) - int(a[j:j + 2], 16)) * f))
                   for j in (0, 2, 4))


def basemap_items(mode="detailed", override=None, box=None, D=None, split_buildings=False, scale_den=None, opts=None):
    """the basemap of a drawing as items (bottom first; see the head of this file), in survey m. mode: "detailed",
    "simple", "minimal", "topographic" (02 §1), "base", "key" (M3, 30 Oct); override: layer changes for this drawing,
    a dict or a list of the layers to show (basemap_layers); box = (x0, y0, x1, y1) survey m: only what touches it
    (the caller clips to its frame); split_buildings=True gives every building its own fill item (for a page that
    fills even-odd only; default: nonzero fills in chunks); scale_den: the drawing's scale (1:scale_den) for the
    M11 roof marks of buildings "plan" / "plan_faint" (default 1:5,000). Round 9 (S3): mode "context" = the map
    context layers a-j and "keymap" the same quieter (_bm_context_items; opts: civic, stream_name, ring,
    street_classes). [] without data."""
    D = D if D is not None else basemap_load()
    if not D:
        return []
    # the same request in one run is made once and copied (Aras 29 Oct 19:18: build once, cache, copy the layers)
    ov = sorted(override) if isinstance(override, (list, tuple, set, frozenset)) else sorted((override or {}).items())
    mk = ("items", id(D), mode, repr(ov), tuple(box) if box else None, bool(split_buildings), scale_den,
          repr(sorted((opts or {}).items())))
    if mk in _BM_MEMO:
        return list(_BM_MEMO[mk])
    _BM_MEMO[mk] = _bm_items(D, mode, override, box, split_buildings, scale_den, opts)
    return list(_BM_MEMO[mk])


def basemap_water_rings(items):
    """M3: the stream's rings (survey m) in an item list, whether drawn plain (fill items of the water colour) or by
    M5 (the "water" item): for a page that clips or measures by the water"""
    out = []
    for it in items:
        if it[0] == "water":
            out += [R for g in it[1] for R in g if len(R) >= 3]
        elif it[0] == "fill" and it[2] == BM_COL["water"]:
            out += [R for R in it[1] if len(R) >= 3]
    return out


def basemap_warnings():
    """M3: what the basemap could not draw as asked this run (e.g. the M5 water drawing failed): log lines, emptied"""
    out = list(_BM_WARN)
    del _BM_WARN[:]
    return out


def basemap_study(D=None):
    """M3: the study area (calisma_alan, two closed parts worked as one) as rings in survey m: the basemap's study
    layer, else the recorded copy a script includes (R28_STUDY_COPY, CALISMA_COPY, CL_STUDY); [] without either"""
    D = D if D is not None else basemap_load()
    st = ((D or {}).get("layers") or {}).get("study")
    if st:
        return [[tuple(p) for p in R] for R in st]
    for nm in ("R28_STUDY_COPY", "CALISMA_COPY", "CL_STUDY"):
        v = globals().get(nm)
        if v:
            return [[tuple(p) for p in R] for R in v]
    return []


def basemap_study_items(D=None, style=None):
    """M3: the study-area outline as line items (survey m), one style everywhere (R28_STUDY_LINE when included)"""
    st = style or globals().get("R28_STUDY_LINE") or BM_STUDY_LINE
    return [("line", list(R) + [R[0]], st["colour"], st["width_mm"], list(st["dash_mm"]), 1.0)
            for R in basemap_study(D) if len(R) >= 3]


def basemap_names(box=None, D=None):
    """M3: the place names [(name, (x, y))] in survey m (the extent's landmarks and named heritage buildings), for a
    page to place with M2 (lp_place) so no name collides"""
    D = D if D is not None else basemap_load()
    if not D:
        return []
    nm = (D.get("layers") or {}).get("names") or [[n, list(p)] for n, p in (D.get("reach") or BASEMAP_REACH)]
    out = []
    for n, p in nm:
        if box is None or (box[0] <= p[0] <= box[2] and box[1] <= p[1] <= box[3]):
            out.append((n, (p[0], p[1])))
    return out


def basemap_street_names(box=None, D=None, classes=("main",), min_len_m=0.0):
    """round 4 (S2, G-R4-9 U55): the street names of OpenStreetMap's `name` tags (Turkish as mapped), one per name
    at the middle of its longest run: [(name, (x, y), angle_deg, class, run_m)] in survey m, longest first; classes
    = the street classes kept ("main", "lane"); [] when the basemap file predates round 4 (run the site board)"""
    D = D if D is not None else basemap_load()
    out = []
    for n, p, a, cl, ln in ((D or {}).get("layers") or {}).get("street_names") or []:
        if cl in classes and ln >= min_len_m and (box is None or (box[0] <= p[0] <= box[2] and box[1] <= p[1] <= box[3])):
            out.append((n, (p[0], p[1]), a, cl, ln))
    out.sort(key=lambda r: -r[4])
    return out


def _bm_nk(s):
    """round 9: a name as a match key (single spaces, lower case)"""
    return u" ".join((s or u"").split()).lower()


def _bm_in(p, box):
    return box is None or (box[0] <= p[0] <= box[2] and box[1] <= p[1] <= box[3])


def basemap_places(box=None, D=None, civic=False):
    """round 9 (S3 layer h, PLAN §Q9; Aras 11 Nov 18:36 "search all the places in maps, like dont use heritage
    building use the special name"): the named places a map labels, [(name, (x, y), cat, key)] in survey m, inside
    box when given, most important first. Every names-table landmark with "at" whose "cat" is her / sacred / culture
    (or has no "cat": the round 3-8 rows); "civic" rows only when civic is True or names their kind (a tuple of OSM
    values found in the row's "src", e.g. ("school",)); then the basemap's own names (REACH and named buildings, in
    the table's spelling) not yet listed. One row per name. A place is never labelled with a class word."""
    D = D if D is not None else basemap_load()
    N = globals().get("NAMES")
    rows = (N.get("landmarks") or {}) if isinstance(N, dict) else {}
    hr = globals().get("her_rank")
    got = []
    for key, row in rows.items():
        at, cat = row.get("at"), row.get("cat")
        if at is None or not row.get("name"):
            continue
        if cat == "civic":
            if not civic:
                continue
            if civic is not True and not any((u"=%s" % v) in (row.get("src") or u"") for v in civic):
                continue
        elif cat is not None and cat not in BM_CTX_NAME_CATS:
            continue
        p = (float(at[0]), float(at[1]))
        if not _bm_in(p, box):
            continue
        r_ = hr(row["name"], 3 if cat in (None, "her") else 4) if callable(hr) else 3
        got.append((r_, row.get("km") or 99, row["name"], p, cat, key))
    got.sort(key=lambda g: (g[0], g[1], g[2]))
    out, seen = [], set()
    for _r, _k, n, p, cat, key in got:
        if _bm_nk(n) not in seen:
            seen.add(_bm_nk(n))
            out.append((n, p, cat, key))
    for n, p in basemap_names(box, D):
        if _bm_nk(n) not in seen:
            seen.add(_bm_nk(n))
            out.append((n, p, None, None))
    return out


def basemap_mahalle(box=None, D=None):
    """round 9 (S3 layer c): the mahalle (neighbourhood) names [(name, (x, y), rings)] in survey m whose label point
    lies inside box; [] when the basemap file has no "mahalle" layer (the site board writes it from round 9 on)"""
    D = D if D is not None else basemap_load()
    out = []
    for r_ in ((D or {}).get("layers") or {}).get("mahalle") or []:
        n, p = r_[0], (float(r_[1][0]), float(r_[1][1]))
        if _bm_in(p, box):
            out.append((n, p, [[tuple(q) for q in R] for R in (r_[2] if len(r_) > 2 and r_[2] else [])]))
    return out


def basemap_bridge_names(box=None, D=None):
    """round 9 (S3 layer g): the bridge names [(name, (x, y), code)] in survey m (the names table's spelling, the
    bridge's middle); [] when the basemap file has no "bridge_names" layer (the site board writes it from round 9)"""
    D = D if D is not None else basemap_load()
    out = []
    for r_ in ((D or {}).get("layers") or {}).get("bridge_names") or []:
        n, p = r_[0], (float(r_[1][0]), float(r_[1][1]))
        if _bm_in(p, box):
            out.append((n, p, r_[2] if len(r_) > 2 else None))
    return out


def _bm_stream_label(L, box):
    """round 9 (S3 layer f): where the stream's name goes: the middle of the longest bank or course run inside box
    (survey m) and its direction in degrees (-90..90), or None"""
    import math as _m
    best = None
    runs = list(L.get("water_edge") or []) + [P for _k, P in L.get("waterways_out") or []]
    for P in runs:
        cur = []
        for q in list(P) + [None]:
            if q is not None and _bm_in(q, box):
                cur.append(q)
                continue
            if len(cur) >= 2:
                ln = sum(_m.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(cur, cur[1:]))
                if best is None or ln > best[0]:
                    best = (ln, list(cur))
            cur = []
    if not best:
        return None
    half, acc = best[0] / 2.0, 0.0
    for a, b in zip(best[1], best[1][1:]):
        d = _m.hypot(b[0] - a[0], b[1] - a[1])
        if acc + d >= half and d > 0:
            t = (half - acc) / d
            ang = _m.degrees(_m.atan2(b[1] - a[1], b[0] - a[0]))
            ang = ang - 180.0 if ang > 90.0 else (ang + 180.0 if ang < -90.0 else ang)
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), ang
        acc += d
    return None


def _bm_ctx_ring(D, box, opts):
    """round 9: the window the unmapped ground fills: opts["ring"], else box, else the basemap extent"""
    if opts.get("ring"):
        return [tuple(p) for p in opts["ring"]]
    if box:
        return [(box[0], box[1]), (box[2], box[1]), (box[2], box[3]), (box[0], box[3])]
    return [tuple(p) for p in D.get("extent") or []] or None


def _bm_context_items(D, lay, box, split_buildings, scale_den=None, quiet=False, opts=None):
    """round 9 (S3, G9-4): basemap mode "context" = the map context layers a-j, bottom first in the G9-4 draw
    order: unmapped ground and land cover (e, "base_ground") -> terrain (i, "base_contours") -> buildings by fabric
    at their true footprint, 0.1 mm outline one step darker, never merged (d, "base_fills") -> streets in hierarchy
    on top (a, "base_outlines") -> the stream (f, "water") -> decks, covered course, bridges (g, "structures") ->
    names (b main streets, c mahalle, f "SELİNOS ÇAYI", g bridges, h places; "structures", so the stream never
    covers them). quiet=True is mode "keymap" (G9-5, PLAN S4): the same layers quieter (colours toward the paper,
    thinner streets, fills without outlines, no terrain, no names: the key map writes its own). opts: civic (False /
    True / OSM values, e.g. ("school",)), stream_name (default True), ring (the window, survey m), street_classes
    (the classes whose names are written, default ("main",)). Text items carry an 8th field: the angle (deg)."""
    opts = opts or {}
    L = D["layers"]
    out = []
    den = float(scale_den or 5000.0)
    paper = BM_KEY["paper"]
    ink = hue("ANN", "ink")

    def tag(t, layer, ctx, cls):
        out.append(_bm_tag(t, layer, ctx, cls))

    def fills(groups, col, ctx, cls, layer="base_ground", nonzero=True, chunk=300, edge=None, edge_mm=None):
        cur, cur_e = [], []

        def flush():
            if cur:
                tag(("fill", list(cur), col, 1.0, nonzero), layer, ctx, cls)
                for R in cur_e:
                    tag(("line", list(R) + [R[0]], edge, edge_mm, None, 1.0), layer, ctx, cls)
            del cur[:]
            del cur_e[:]
        for g in groups:
            g = [R for R in g if len(R) >= 3]
            if not g or not _bm_hit(g[0], box):
                continue
            cur.extend(g)
            if edge:
                cur_e.extend(g)
            if split_buildings or len(cur) >= chunk:
                flush()
        flush()

    def lc_col(cls):
        c = LC_HEX[cls]
        return _bm_mix(c, paper, BM_CTX_QUIET) if quiet else c

    def st_col(cls):
        c = str_hex(cls)
        return _bm_mix(c, paper, BM_CTX_QUIET) if quiet else c

    # (e) land cover: the unmapped ground under the whole window, then the satellite classes, then the mapped zones
    lc, zones = L.get("lc") or {}, L.get("zones") or []
    if lay["green"] or lay["trees"] or lay["fields"]:
        R0 = _bm_ctx_ring(D, box, opts)
        if R0:
            tag(("fill", [R0], BM_UNMAPPED, 1.0, True), "base_ground", "e", "unmapped")
    for on, cls in ((lay["green"], "grass"), (lay["green"], "shrub"), (lay["trees"], "trees"),
                    (lay["fields"], "farmland"), (lay["fields"], "orchard")):
        if on:
            fills(lc.get(cls) or [], lc_col(cls), "e", cls)
    if lay["fields"]:
        fills([z["rings"] for z in zones if z["kind"] == "agri"], lc_col("farmland"), "e", "farmland")
    if lay["green"]:
        fills([z["rings"] for z in zones if z["kind"] == "green" and z.get("sub") == "grass"], lc_col("grass"), "e",
              "grass")
        fills([z["rings"] for z in zones if z["kind"] == "green" and z.get("sub") not in ("grass", "wood")],
              lc_col("park"), "e", "park")
    if lay["trees"]:
        fills([z["rings"] for z in zones if z["kind"] == "green" and z.get("sub") == "wood"], lc_col("trees"), "e",
              "trees")
    # (i) terrain: the survey contours inside the frame, GLO-30 contours beyond it (same style)
    if lay["contours"] and not quiet:
        for key_ in ("contours", "contours_out"):
            for major, z, P in L.get(key_) or []:
                if len(P) >= 2 and _bm_hit(P, box):
                    tag(("line", P, BM_COL["contour"], BM_LW["contour"][1 if major else 0], None, 1.0),
                        "base_contours", "i", "contour")
    # (d) buildings: true footprint (holes kept, even-odd), the fabric colour, outline one step darker
    if lay["buildings"]:
        e_mm = BM_BLD_EDGE_MM if den <= 5000.0 else 0.5 * BM_BLD_EDGE_MM
        groups = {}
        for b in L.get("buildings") or []:
            cls = b.get("fabric") or "unsurveyed"
            cls = cls if cls in FAB_RANK else "unsurveyed"
            col = fab_hex(cls)
            if b.get("annex"):
                col = _bm_mix(col, paper, BM_KEY["annex"])
            if quiet:
                col = _bm_mix(col, paper, HUE_KEY["fabric_mix"])
            groups.setdefault((FAB_RANK[cls], cls, col), []).append(b["rings"])
        for k in sorted(groups):
            fills(groups[k], k[2], "d", k[1], layer="base_fills", nonzero=False,
                  edge=None if quiet else _bm_mix(k[2], ink, BM_BLD_EDGE_DARK), edge_mm=e_mm)
    # (a) streets on top of the buildings: street space (cased), then every class as a cased centreline, main on top
    if lay["streets"]:
        sw = BM_STR_W_KEY if quiet else BM_STR_W
        case = None if quiet else STR_CASING
        only = tuple(lay["streets"]) if isinstance(lay["streets"], (tuple, list)) else None   # e.g. ("main",)
        if only is None:
            fills(L.get("street_areas") or [], bm_key_col("road") if quiet else str_hex("lane"), "a", "area",
                  layer="base_outlines", nonzero=False, edge=case, edge_mm=STR_CASING_MM)
        rank = {"path": 0, "lane": 1, "secondary": 2, "main": 3}
        runs = [(cl, P, True) for cl, P in L.get("streets_in") or []] + \
               [(cl, P, False) for cl, P in L.get("streets_out") or []]
        runs = [r_ for r_ in runs if len(r_[1]) >= 2 and _bm_hit(r_[1], box) and sw.get(r_[0], sw["lane"]) > 0 and
                (only is None or r_[0] in only) and
                not (r_[2] and not quiet and r_[0] in ("lane", "path") and den <= BM_STR_LANE_DEN)]
        runs.sort(key=lambda r_: rank.get(r_[0], 1))
        if case:
            for cl, P, _i in runs:
                if cl != "path":
                    tag(("line", P, case, sw.get(cl, sw["lane"]) + 2.0 * STR_CASING_MM, None, 1.0), "base_outlines",
                        "a", cl)
        for cl, P, _i in runs:
            tag(("line", P, (case or st_col("lane")) if cl == "path" else st_col(cl), sw.get(cl, sw["lane"]), None,
                 1.0), "base_outlines", "a", cl)
    # (f) the stream: M5 water_plan where the script has it (not on key maps), else the p02 blue fill and bank line
    if lay["stream"]:
        wc, we = bm_key_col("water"), bm_key_col("water_edge")
        if callable(globals().get("water_plan")) and not quiet:
            ws = [g for g in L.get("water") or [] if g and len(g[0]) >= 3 and _bm_hit(g[0], box)]
            if ws:
                tag(("water", ws, [P for P in L.get("water_edge") or [] if len(P) >= 2 and _bm_hit(P, box)], 1.0),
                    "water", "f", "stream")
        else:
            fills(L.get("water") or [], wc, "f", "stream", layer="water", nonzero=False)
            for P in L.get("water_edge") or []:
                if len(P) >= 2 and _bm_hit(P, box):
                    tag(("line", P, we, BM_LW["water_edge"], None, 1.0), "water", "f", "stream")
        fills(L.get("water_out") or [], wc, "f", "stream", layer="water", nonzero=False)
        for kind, P in L.get("waterways_out") or []:
            if len(P) >= 2 and _bm_hit(P, box):
                tag(("line", P, wc, BM_LW["river_osm" if kind == "river" else "stream_osm"], None, 1.0), "water",
                    "f", "stream")
        # (g) decks, the covered course and the bridges over the stream
        fills([[R] for R in L.get("decks") or []], bm_key_col("road") if quiet else str_hex("lane"), "g", "deck",
              layer="structures")
        for P in L.get("covered") or []:
            if len(P) >= 2 and _bm_hit(P, box):
                tag(("line", P, we, BM_LW["covered"], list(BM_COVERED_DASH), 1.0), "structures", "f", "covered")
        for P in list(L.get("bridges") or []) + list(L.get("bridges_out") or []):
            if len(P) >= 2 and _bm_hit(P, box):
                tag(("line", P, bm_key_col("bridge"), BM_LW["bridge"], None, 1.0), "structures", "g", "bridge")
    # names (b, c, f, g, h): above the stream and the bridges; the page's free-spot placer sets them (4 pt floor)
    if lay.get("names") and not quiet:
        pt = BM_CTX_PT
        for n, p, a, cl, _ln in basemap_street_names(box, D, classes=tuple(opts.get("street_classes") or ("main",))):
            tag(("text", n, p, pt["street"] * BM_PT_MM, hue("CTX", 2), False, "MC", a), "structures", "b", "name")
        for n, p, _rs in basemap_mahalle(box, D):
            up = n.replace(u"i", u"İ").replace(u"ı", u"I").upper()        # Turkish capitals (İ, I)
            tag(("text", up, p, pt["mahalle"] * BM_PT_MM, HUE_KEY["street_names"], False, "MC", 0.0), "structures",
                "c", "name")
        if lay["stream"] and opts.get("stream_name", True):
            sl = _bm_stream_label(L, box)
            if sl:
                tag(("text", BM_STREAM_NAME, sl[0], pt["stream"] * BM_PT_MM, hue("WAT", 1), False, "MC", sl[1]),
                    "structures", "f", "name")
        for n, p, _c in basemap_bridge_names(box, D):
            tag(("text", n, p, pt["bridge"] * BM_PT_MM, hue_of(n, hue("CTX", 1)), False, "MC", 0.0), "structures",
                "g", "name")
        for n, p, cat, _k in basemap_places(box, D, civic=opts.get("civic", False)):
            r1 = hue_name(n, None, cat) == ("HER", 1)
            tag(("text", n, p, (pt["place_r1"] if r1 else pt["place"]) * BM_PT_MM, hue_of(n, hue("CTX", 1), cat),
                 False, "MC", 0.0), "structures", "h", cat or "place")
    return out


def basemap_context_log(page, map_id, items, study=None, log=None, names_drawn=None, no_room=None, D=None):
    """round 9 (G9-4 item 5, S7): the done-when lines of a context map, from its items (after ml_crop):
    `context <page> <map> layers <letters> (<n>/10)`, one FLAG per letter without data (with the file key it reads),
    `fabric <page> classes <n> (<classes>)`, and the names line `names <page> <map> n=<drawn> of <in window>` (in
    window = the place names (h) inside the map's window; drawn = names_drawn, default in window minus no_room) with
    `FLAG names <page> <map> no room (<n>): ...` when the placer found no room. study: the page draws the study line
    (None = the basemap has a study area). Lines go to log (default ML_LOG when included) and are returned."""
    have, sub = set(), set()
    fab, n_h = [], 0
    for it in items or ():
        c = getattr(it, "ctx", None)
        if not c:
            continue
        have.add(c)
        if it[0] == "text":
            sub.add(c + "_name")
            if c == "h":
                n_h += 1
        elif c == "d" and getattr(it, "cls", None) not in fab:
            fab.append(it.cls)
    if study is None:
        study = bool(basemap_study(D))
    if study:
        have.add("j")
    lets = [c for c, _w in BM_CTX_LETTERS if c in have]
    lines = [u"context %s %s layers %s (%d/10)" % (page, map_id, u"".join(lets) or u"-", len(lets))]
    for c, what in BM_CTX_LETTERS:
        if c not in have:
            lines.append(u"FLAG context %s %s layer %s (%s): no data in this window (%s)" % (page, map_id, c, what,
                                                                                           BM_CTX_SRC[c]))
    if "g" in have and "g_name" not in sub:
        lines.append(u"FLAG context %s %s layer g: bridges drawn without names (basemap.json layers bridge_names)" % (
            page, map_id))
    fab.sort(key=lambda k: FAB_RANK.get(k, 99))
    lines.append(u"fabric %s classes %d (%s)" % (page, len(fab), u", ".join(fab) or u"-"))
    nr = list(no_room or ())
    drawn = names_drawn if names_drawn is not None else max(0, n_h - len(nr))
    lines.append(u"names %s %s n=%d of %d" % (page, map_id, drawn, n_h))
    if nr:
        lines.append(u"FLAG names %s %s no room (%d): %s" % (page, map_id, len(nr), u", ".join(u"%s" % s for s in nr)))
    dst = log if log is not None else globals().get("ML_LOG", _BM_WARN)
    dst.extend(lines)
    return lines


def basemap_legend_rows(items, words=None):
    """round 9 (G9-4 item 3 "no unexplained white"): the legend rows of the context classes a map shows, in the
    order unmapped ground -> land cover -> building fabric -> streets -> stream -> bridges -> contours, as
    [(swatch, text)] for Ix.legend; swatch = dict(kind "fill" | "line", colour, stroke, width_pt, cat, rank), the
    colour as drawn (key maps: the quiet tone). words: {cls: text} over BM_CTX_WORDS / FAB_WORDS"""
    seen = {}
    for it in items or ():
        c, k = getattr(it, "ctx", None), getattr(it, "cls", None)
        if not c or not k or it[0] == "text" or (c, k) in seen:
            continue
        if it[0] == "line" and c == "a" and k != "path" and it[2] == STR_CASING:
            continue                                      # a street's casing line: the swatch is its class colour
        if it[0] == "fill":
            seen[(c, k)] = dict(kind="fill", colour=it[2], stroke=None, width_pt=0.0)
        elif it[0] == "line":
            seen[(c, k)] = dict(kind="line", colour=it[2], stroke=None, width_pt=round(float(it[3]) / BM_PT_MM, 3))
        elif it[0] == "water":
            seen[(c, k)] = dict(kind="fill", colour=bm_key_col("water"), stroke=None, width_pt=0.0)
    W = dict(BM_CTX_WORDS)
    W.update(FAB_WORDS)
    W.update(words or {})
    order = [("e", "unmapped", "CTX", 5)] + [("e", k, "LC", LC_RANK[k]) for k in
                                             ("trees", "orchard", "shrub", "park", "grass", "farmland")] + \
            [("d", k, "FAB", FAB_RANK[k]) for k in FAB_CLASSES] + \
            [("a", k, "STR", STR_RANK.get(k, 3)) for k in ("main", "secondary", "lane", "area", "path")] + \
            [("f", "stream", "WAT", 1), ("g", "bridge", "CTX", 1), ("i", "contour", "CTX", 3)]
    out = []
    for c, k, cat, rk in order:
        sw = seen.get((c, k))
        if sw:
            sw = dict(sw, cat=cat, rank=rk)
            out.append((sw, W.get(k, k)))
    return out


def _bm_items(D, mode, override, box, split_buildings, scale_den=None, opts=None):
    """basemap_items without the memo"""
    lay = basemap_layers(mode, override)
    if mode in ("context", "keymap"):                     # round 9 (S3, G9-4 / G9-5): layers a-j; key maps quieter
        return _bm_context_items(D, lay, box, split_buildings, scale_den, quiet=mode == "keymap", opts=opts)
    L = D["layers"]
    out = []
    outl = []          # round 4 (S2, CHK-3 §1.6): outlines (street, building, bridge edges) come after EVERY fill
    # round 5 (S2, G-R5-8): every item carries its map layer (_BmIt.layer): ground, houses and streets "base_fills",
    # contours "base_contours", outlines "base_outlines", the stream "water", decks / covered course / bridges
    # "structures" (map_draw draws "water" above every project tint, then "structures")

    def fills(groups, col, alpha=1.0, nonzero=True, chunk=300, layer="base_fills"):
        cur = []
        for g in groups:
            g = [R for R in g if len(R) >= 3]
            if not g or not _bm_hit(g[0], box):
                continue
            if split_buildings:
                out.append(_bm_tag(("fill", g, col, alpha, nonzero), layer))
                continue
            cur.extend(g)
            if len(cur) >= chunk:
                out.append(_bm_tag(("fill", cur, col, alpha, nonzero), layer))
                cur = []
        if cur:
            out.append(_bm_tag(("fill", cur, col, alpha, nonzero), layer))

    def lines(Ps, col, w, dash=None, alpha=1.0, outline=False, layer=None):
        for P in Ps:
            if len(P) >= 2 and _bm_hit(P, box):
                (outl if outline else out).append(_bm_tag(("line", P, col, w, list(dash) if dash else None, alpha),
                                                          layer or ("base_outlines" if outline else "base_fills")))
    key = mode == "keymap"

    # ground: tree cover, fields, parks / grass (satellite first, mapped areas over it)
    if key:                                               # round 5 (S2, G-R5-3): the p02 ground (draw_landuse_map
        if lay["green"]:                                  # order: satellite classes, then mapped zones)
            fills(L["lc"].get("grass", []), bm_key_col("grass"))
            fills(L["lc"].get("shrub", []), bm_key_col("shrub"))
        if lay["trees"]:
            fills(L["lc"].get("trees", []), bm_key_col("trees"))
        if lay["fields"]:
            fills(L["lc"].get("farmland", []), bm_key_col("farmland"))
            fills(L["lc"].get("orchard", []), bm_key_col("orchard"))
            fills([z["rings"] for z in L["zones"] if z["kind"] == "agri"], bm_key_col("agri"))
        if lay["green"]:
            fills([z["rings"] for z in L["zones"] if z["kind"] == "green" and z.get("sub") == "grass"],
                  bm_key_col("grass"))
            fills([z["rings"] for z in L["zones"] if z["kind"] == "green" and z.get("sub") not in ("grass", "wood")],
                  bm_key_col("park"))
        if lay["trees"]:
            fills([z["rings"] for z in L["zones"] if z["kind"] == "green" and z.get("sub") == "wood"],
                  bm_key_col("wood"))
    if not key and lay["trees"]:
        fills(L["lc"].get("trees", []), BM_COL["tree"])
    if not key and lay["fields"]:
        fills(L["lc"].get("farmland", []) + L["lc"].get("orchard", []), BM_COL["field"])
        fills([z["rings"] for z in L["zones"] if z["kind"] == "agri"], BM_COL["field"])
    if not key and lay["green"]:
        fills([z["rings"] for z in L["zones"] if z["kind"] == "green" and z.get("sub") != "wood"], BM_COL["park"])
    if not key and lay["trees"]:
        fills([z["rings"] for z in L["zones"] if z["kind"] == "green" and z.get("sub") == "wood"], BM_COL["tree"])
    # contours
    if lay["contours"]:
        cs = L["contours"]
        if lay["contours"] == "height":
            zs = [c[1] for c in cs if c[1] is not None]
            z0, z1 = (min(zs), max(zs)) if zs else (0.0, 1.0)
            for major, z, P in cs:
                col = _bm_ramp((z - z0) / max(1.0, z1 - z0)) if z is not None else BM_COL["contour"]
                lines([P], col, BM_LW["contour_topo"][1 if major else 0], layer="base_contours")
        else:
            for major, z, P in cs:
                lines([P], BM_COL["contour"], BM_LW["contour"][1 if major else 0], layer="base_contours")
    # streets
    st = lay["streets"]
    if st == "key":                                       # round 5 (S2): light street areas, no edges; main roads
        fills(L["street_areas"], bm_key_col("road"), nonzero=False)       # beyond the frame as light centrelines
        for cl, P in L["streets_out"]:
            if cl == "main":
                lines([P], bm_key_col("road_line"), BM_LW["main"])
    elif st == "muted":                                     # round 4 (S2): light fill, light closed edges, after fills
        fills(L["street_areas"], BM_MUTED["road"], nonzero=False)
        for cl, P in L["streets_out"]:
            lines([P], BM_MUTED["road_edge"], BM_LW[cl] * (1.6 if cl != "path" else 1.0))
        for g in L["street_areas"]:                       # every ring of a street area closed (no open survey run)
            lines([list(R) + [R[0]] for R in g if len(R) >= 3], BM_MUTED["road_edge"], BM_MUTED["lw"], outline=True)
    elif st is True or st == "faint":
        faint = st == "faint"
        fills(L["street_areas"], BM_FAINT["road"] if faint else BM_COL["road"], nonzero=False)
        for cl, P in L["streets_out"]:                    # beyond the frame: OpenStreetMap centrelines
            lines([P], BM_FAINT["road_line"] if faint else BM_COL["road"], BM_LW[cl] * (1.6 if cl != "path" else 1.0))
        if faint:                                         # round 4 (S2, CHK-3 §1.6): faint modes keep their edges
            for g in L["street_areas"]:
                lines([list(R) + [R[0]] for R in g if len(R) >= 3], BM_FAINT["road_line"], 0.08, outline=True)
        else:
            lines(L["street_edges"], BM_COL["road_edge"], BM_LW["road_edge"], outline=True)
    elif st:
        for cl, P in L["streets_in"] + L["streets_out"]:
            if cl in st:
                lines([P], BM_FAINT["road_line"] if cl != "main" else BM_COL["road_edge"], BM_LW[cl])
    # the stream: ONE drawing (the site board's water and its edge inside the frame, OpenStreetMap's course beyond).
    # M3 (30 Oct): drawn by M5 (common/water.py water_plan, page mm) when the script includes it: one "water" item
    # that basemap_draw hands to water_plan after the map's T (else the plain fill and edge, as before)
    if lay["stream"]:
        wc, we = (bm_key_col("water"), bm_key_col("water_edge")) if key else (BM_COL["water"], BM_COL["water_edge"])
        if callable(globals().get("water_plan")) and not key:
            ws = [g for g in L["water"] if g and len(g[0]) >= 3 and _bm_hit(g[0], box)]
            if ws:
                out.append(_bm_tag(("water", ws, [P for P in L["water_edge"] if len(P) >= 2 and _bm_hit(P, box)],
                                    1.0), "water"))
        else:
            fills(L["water"], wc, nonzero=False, layer="water")
            lines(L["water_edge"], we, BM_LW["water_edge"], layer="water")
        if st is True or st in ("faint", "muted", "key"):
            fills([[R] for R in L["decks"]], BM_MUTED["road"] if st == "muted" else
                  (BM_FAINT["road"] if st == "faint" else (bm_key_col("road") if st == "key" else BM_COL["road"])),
                  layer="structures")
        for P in L["covered"]:
            lines([P], we, BM_LW["covered"], BM_COVERED_DASH, outline=True, layer="structures")
        fills(L["water_out"], wc, nonzero=False, layer="water")
        for kind, P in L["waterways_out"]:
            lines([P], wc, BM_LW["river_osm" if kind == "river" else "stream_osm"], layer="water")
    # buildings
    bl = lay["buildings"]
    if bl == "fabric":                                    # round 5 (S2, G-R5-3): houses by urban fabric, fills only
        groups = {}
        for b in L["buildings"]:
            groups.setdefault(bm_fabric_col(b), []).append(b["rings"][:b.get("np", len(b["rings"]))])
        for col in sorted(groups):
            fills(groups[col], col)
    elif bl == "muted" and not callable(globals().get("bld_plan_items")):
        _BM_WARN.append(u"WARNING: basemap buildings 'muted' need common/buildings.py (M11): drawn as plain light "
                        u"fills with their outlines instead.")
        fills([b["rings"] for b in L["buildings"]], BM_MUTED["bld"])
        for bk in L.get("blocks") or []:
            lines([list(R) + [R[0]] for R in bk["rings"] if len(R) >= 3], BM_MUTED["bld_edge"], BM_MUTED["lw"],
                  outline=True)
    elif bl == "muted":                                   # round 4 (S2, G-R4-4): light houses, ONE closed outline per
        for it in bld_plan_items(L["buildings"], blocks=L.get("blocks"), scale_den=scale_den or 5000.0, box=box,
                                 roof="none", fill=BM_MUTED["bld"], edge=BM_MUTED["bld_edge"],   # block, no roof marks
                                 her_fill=BM_MUTED["her"], her_edge=BM_MUTED["her_edge"], lw=BM_MUTED["lw"]):
            (outl if it[0] == "line" else out).append(_bm_tag(it, "base_outlines" if it[0] == "line" else
                                                              "base_fills"))
    elif bl in ("plan", "plan_faint"):                      # M11: outline per block + roof reading, no stripes
        pf = globals().get("bld_plan_items")
        if callable(pf):
            faint = bl == "plan_faint"
            blocks = L.get("blocks")
            for it in pf(L["buildings"], blocks=blocks, scale_den=scale_den or 5000.0, box=box,
                         fill=BM_FAINT["bld_veryfaint"] if faint else None,
                         edge=BM_FAINT["road_line"] if faint else None,
                         roof_col=BM_FAINT["bld"] if faint else None,
                         her_fill=BM_COL["her"] if not faint else "F1E6E5",
                         her_edge=BM_COL["her_edge"] if not faint else "CDAAAA"):
                (outl if it[0] == "line" else out).append(_bm_tag(it, "base_outlines" if it[0] == "line" else
                                                                  "base_fills"))   # roof marks, outlines after fills
        else:
            _BM_WARN.append(u"WARNING: basemap buildings '{}' need common/buildings.py (M11): drawn faint "
                            u"instead.".format(bl))
            fills([b["rings"] for b in L["buildings"]], BM_FAINT["bld"])
    elif bl:
        if bl is True:
            fills([b["rings"] for b in L["buildings"] if not b.get("her")], BM_COL["bld"])
            fills([b["rings"] for b in L["buildings"] if b.get("her")], BM_COL["her"])
            for b in L["buildings"]:
                if b.get("her") or b.get("osm"):
                    lines([R + R[:1] for R in b["rings"][:b.get("np", len(b["rings"]))]],
                          BM_COL["her_edge"] if b.get("her") else BM_COL["bld_osm_edge"],
                          BM_LW["her_edge"] if b.get("her") else BM_LW["osm_edge"], outline=True)
            for bk in L.get("blocks") or []:                # round 4 (S2, CHK-3 §1.5): survey houses get their edge too
                if not bk.get("her"):
                    lines([list(R) + [R[0]] for R in bk["rings"] if len(R) >= 3], BM_COL["bld_osm_edge"],
                          BM_LW["osm_edge"], outline=True)
        else:
            fills([b["rings"] for b in L["buildings"]],
                  BM_FAINT["bld_veryfaint"] if bl == "veryfaint" else BM_FAINT["bld"])
    if lay["stream"] and key:                             # round 5 (S2): bridges over the blue stream (p02 order 18)
        lines(L["bridges"], bm_key_col("bridge"), BM_LW["bridge"], outline=True, layer="structures")
    elif lay["stream"] and (st is True or bl is True or bl == "plan"):
        lines(L["bridges"], BM_COL["ink"], BM_LW["bridge"], outline=True, layer="structures")
    elif lay["stream"] and bl == "muted":                 # round 4: bridges in the muted edge tone, a little heavier
        lines(L["bridges"], BM_MUTED["bld_edge"], 2.0 * BM_MUTED["lw"], outline=True, layer="structures")
    out.extend(outl)                                      # round 4 (S2): every outline after every fill
    # M3 (30 Oct): the study area (one outline, one style, on top of the base) and the place names
    if lay.get("study_area"):
        for it in basemap_study_items(D):
            if _bm_hit(it[1], box):
                out.append(_bm_tag(it, "base_outlines"))
    if lay.get("names"):
        for n, p in basemap_names(box, D):
            out.append(_bm_tag(("text", n, p, BM_NAME_MM, BM_MUTED["name"] if mode == "muted" else BM_COL["ink"],
                                False, "MC"), "base_names"))
    return out


def basemap_draw(items, T, fill_fn, line_fn, text_fn=None, water_opts=None):
    """draws items through the caller's page: T(p) survey m -> page point; fill_fn(rings, hex, alpha, nonzero);
    line_fn(pts, hex, width_mm, dash_mm, alpha); text_fn(s, (x, y), size_mm, hex, bold, align) (texts are left out
    without it). Returns the number of items drawn. M3 (30 Oct): a "water" item (the stream, when the script includes
    M5 common/water.py) is drawn by water_plan(ring in page mm, k, holes=its islands, **water_opts) through the same
    three functions (k = page mm per survey m, from T); if M5 fails, the plain fill and bank line (a WARNING in
    basemap_warnings())."""
    import math as _m
    n = 0
    for it in items:
        if it[0] == "fill":
            fill_fn([[T(p) for p in R] for R in it[1]], it[2], it[3], it[4])
        elif it[0] == "line":
            line_fn([T(p) for p in it[1]], it[2], it[3], it[4], it[5])
        elif it[0] == "text" and text_fn is not None:
            text_fn(it[1], T(it[2]), it[3], it[4], it[5], it[6])
        elif it[0] == "water":
            p0 = it[1][0][0][0][0], it[1][0][0][0][1]          # first point of the first ring of the first group
            a, b = T(p0), T((p0[0] + 100.0, p0[1]))
            k = _m.hypot(b[0] - a[0], b[1] - a[1]) / 100.0
            try:
                wp = globals()["water_plan"]                # M5 (common/water.py), present: _bm_items checked it
                for g in it[1]:
                    hs = [[T(p) for p in R] for R in g[1:] if len(R) >= 3]     # islands: open, untextured (A2 fix)
                    wl = wp([T(p) for p in g[0]], k, holes=hs, **(water_opts or {}))
                    for s_ in wl.shapes():
                        if s_[0] == "poly" and len(s_[1]) >= 3:
                            al = s_[5] if len(s_) > 5 and s_[5] is not None else 1.0
                            ho = [list(R) for R in (s_[6] if len(s_) > 6 and s_[6] else ())]
                            if s_[2]:
                                fill_fn([list(s_[1])] + ho, s_[2], al, not ho)          # even-odd with holes
                            if s_[3]:
                                line_fn(list(s_[1]) + [s_[1][0]], s_[3], s_[4] or 0.1, None, al)
                        elif s_[0] == "line" and len(s_[1]) >= 2:
                            line_fn(list(s_[1]), s_[2], s_[3], s_[4] if len(s_) > 4 else None, 1.0)
                        elif s_[0] == "text" and text_fn is not None:
                            text_fn(s_[1], (s_[2], s_[3]), s_[4], s_[5], s_[6] if len(s_) > 6 else False,
                                    s_[7] if len(s_) > 7 else "L")
            except Exception as ex_:
                _BM_WARN.append(u"WARNING: basemap: the M5 water drawing failed ({}: {}); the stream is drawn as the "
                                u"base map's own fill.".format(type(ex_).__name__, ex_))
                fill_fn([[T(p) for p in R] for g in it[1] for R in g], BM_COL["water"], 1.0, False)
                for P in it[2]:
                    line_fn([T(p) for p in P], BM_COL["water_edge"], BM_LW["water_edge"], None, 1.0)
        else:
            continue
        n += 1
    return n


# ------------------------------------------------------------------------------------------- key-map cut lines
def _bm_clip_convex(a, b, poly):
    """the part of segment a-b inside the convex polygon poly (any turn), or None"""
    t0, t1 = 0.0, 1.0
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = len(poly)
    s = sum((poly[(i + 1) % n][0] - poly[i][0]) * (poly[(i + 1) % n][1] + poly[i][1]) for i in range(n))
    ccw = s < 0
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        ex, ey = q[0] - p[0], q[1] - p[1]
        nx, ny = (-ey, ex) if ccw else (ey, -ex)          # inward normal
        den = nx * dx + ny * dy
        num = nx * (a[0] - p[0]) + ny * (a[1] - p[1])
        if abs(den) < 1e-12:
            if num < 0:
                return None
            continue
        t = -num / den
        if den > 0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
        if t0 > t1:
            return None
    return (a[0] + dx * t0, a[1] + dy * t0), (a[0] + dx * t1, a[1] + dy * t1)


def basemap_cut_ids(ids, looks=None):
    """cuts for km_keymap / km_cut_items from the level module (common/levels.py, its data included before it): the ends
    and their names of each cut id; looks = {id: -1} to turn a marker round"""
    ends, labs = globals().get("level_ends"), globals().get("level_end_labels")
    if not callable(ends) or not callable(labs):
        raise RuntimeError("basemap_cut_ids needs the level module: include ../common/data/LEVELS.py and "
                           "../common/levels.py")
    out = []
    for cid in ids:
        a, b = ends(cid)
        out.append((a, b, labs(cid), (looks or {}).get(cid, 1)))
    return out


# M4 key map: in keymap.py (round 7 v4: km_keymap = SON page8 key map; the round 3 wrappers are gone)


# ------------------------------------------------------------------------------------------- writing (site board)
def _bm_r(P, nd=1):
    return [[round(p[0], nd), round(p[1], nd)] for p in P]


def _bm_clip_rect(P, closed, r):
    """P clipped to the axis-aligned rectangle r = (u0, v0, u1, v1) (frame-local): a polygon (Sutherland-Hodgman,
    one ring or None) or a polyline (its runs inside)"""
    u0, v0, u1, v1 = r
    if closed:
        R = list(P)
        for k_, lim, keep_ge in ((0, u0, True), (0, u1, False), (1, v0, True), (1, v1, False)):
            if not R:
                return None
            nxt = []
            for i in range(len(R)):
                p, q = R[i - 1], R[i]
                pin = p[k_] >= lim if keep_ge else p[k_] <= lim
                qin = q[k_] >= lim if keep_ge else q[k_] <= lim
                if qin:
                    if not pin:
                        t = (lim - p[k_]) / (q[k_] - p[k_])
                        nxt.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
                    nxt.append(q)
                elif pin:
                    t = (lim - p[k_]) / (q[k_] - p[k_])
                    nxt.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
            R = nxt
        return R if len(R) >= 3 else None
    runs, cur = [], []
    for a, b in zip(P, P[1:]):
        t0, t1 = 0.0, 1.0
        d = (b[0] - a[0], b[1] - a[1])
        ok = True
        for k_, lim, sgn in ((0, u0, 1), (0, u1, -1), (1, v0, 1), (1, v1, -1)):
            den = d[k_] * sgn
            num = (a[k_] - lim) * sgn
            if abs(den) < 1e-12:
                if num < 0:
                    ok = False
                    break
                continue
            t = -num / den
            if den > 0:
                t0 = max(t0, t)
            else:
                t1 = min(t1, t)
            if t0 > t1:
                ok = False
                break
        if not ok:
            if len(cur) > 1:
                runs.append(cur)
            cur = []
            continue
        p0 = (a[0] + d[0] * t0, a[1] + d[1] * t0)
        p1 = (a[0] + d[0] * t1, a[1] + d[1] * t1)
        if cur and (abs(cur[-1][0] - p0[0]) > 1e-9 or abs(cur[-1][1] - p0[1]) > 1e-9):
            if len(cur) > 1:
                runs.append(cur)
            cur = []
        if not cur:
            cur = [p0]
        cur.append(p1)
        if t1 < 1.0:
            runs.append(cur)
            cur = []
    if len(cur) > 1:
        runs.append(cur)
    return runs


def basemap_export(S, log=None):
    """SITE BOARD ONLY, once a run after the site model and its land cover are made (S = the site model; S.osm the
    parsed OpenStreetMap file): writes BASEMAP_FILE. Inside the analysis frame the site board's own layers (the
    ones p.06 draws), between the frame and the extent OpenStreetMap's, cut at the frame's edge so nothing is drawn
    twice; contours (survey, frame only) carry their height. Returns the path, or None (a WARNING in log)."""
    import time as _t
    log = log if log is not None else []
    # unchanged site model (same build_site key, S.site_key) = the file on disk is kept, not made again
    kf = BASEMAP_FILE + ".key"
    key = u"{}|{}|{}".format(BASEMAP_FORMAT, globals().get("SCRIPT_VERSION", ""), getattr(S, "site_key", None) or "")
    try:
        if getattr(S, "site_key", None) and _bm_os.path.isfile(BASEMAP_FILE) and _bm_os.path.isfile(kf):
            with open(kf, "r", encoding="utf-8") as fh:
                if fh.read().strip() == key:
                    log.append(u"Shared basemap unchanged (same site model): {} kept.".format(BASEMAP_FILE))
                    return BASEMAP_FILE
    except Exception:
        pass
    try:
        F = S.F
        loc = lambda p: F.local(p[0], p[1])
        wld = lambda q: F.world(q[0], q[1])
        fr = (F.u0, F.v0, F.u1, F.v1)
        us = [loc(p)[0] for _, p in BASEMAP_REACH] + [F.u0, F.u1]
        vs = [loc(p)[1] for _, p in BASEMAP_REACH] + [F.v0, F.v1]
        ex = (min(us) - BASEMAP_MARGIN, min(vs) - BASEMAP_MARGIN, max(us) + BASEMAP_MARGIN, max(vs) + BASEMAP_MARGIN)
        # the ring between frame and extent as four rectangles that do not overlap (frame-local)
        ring = [(ex[0], ex[1], ex[2], fr[1]), (ex[0], fr[3], ex[2], ex[3]),
                (ex[0], fr[1], fr[0], fr[3]), (fr[2], fr[1], ex[2], fr[3])]

        def outside_poly(P):
            Q = [loc(p) for p in P]
            res = []
            for r in ring:
                c = _bm_clip_rect(Q, True, r)
                if c:
                    res.append(_bm_r([wld(q) for q in c]))
            return res

        def outside_line(P):
            Q = [loc(p) for p in P]
            return [_bm_r([wld(q) for q in run]) for r in ring for run in _bm_clip_rect(Q, False, r)]

        def in_frame_name(u):
            u_, v_ = loc((u["cx"], u["cy"]))
            return fr[0] <= u_ <= fr[2] and fr[1] <= v_ <= fr[3]

        def in_ring(p):
            u, v = loc(p)
            return ex[0] <= u <= ex[2] and ex[1] <= v <= ex[3] and not (fr[0] <= u <= fr[2] and fr[1] <= v <= fr[3])
        L = dict(lc={}, zones=[], contours=[], street_areas=[], street_edges=[], streets_in=[], streets_out=[],
                 water=[], water_edge=[], decks=[], covered=[], water_out=[], waterways_out=[], buildings=[],
                 bridges=[], blocks=[], study=[], names=[], street_names=[])
        sn_best = {}                                      # round 4 (S2, G-R4-9 U55): street name -> longest run
        unnamed = []                                      # round 5 (S2, A11): survey names with no names-table row

        def street_name(tags, P, cl):
            nm_ = ((tags or {}).get("name") or u"").strip()
            if not nm_ or cl == "path" or len(P) < 2:
                return
            Ln = sum(_bm_math.hypot(b_[0] - a_[0], b_[1] - a_[1]) for a_, b_ in zip(P, P[1:]))
            if nm_ not in sn_best or Ln > sn_best[nm_][0]:
                sn_best[nm_] = (Ln, cl, P)
        mains = set(globals().get("MAIN_ROADS") or ("motorway", "trunk", "primary", "secondary", "tertiary"))
        peds = set(globals().get("PED") or ("footway", "path", "pedestrian", "steps", "cycleway", "bridleway",
                                             "track", "corridor"))
        skip = set(globals().get("SKIP_HW") or ("proposed", "construction", "platform", "bus_stop", "elevator"))
        ccls = lambda hw: "path" if hw in peds else ("main" if hw in mains else "lane")
        # ---- inside the frame: the site board's layers
        lcf = globals().get("r28e_lc")
        for key in ("trees", "farmland", "orchard", "grass", "shrub"):       # round 5 (S2): grass, shrub for key maps
            try:
                groups = lcf(S, key) if callable(lcf) else [[P] for P in (getattr(S, "lc", None) or {}).get(key) or []]
            except Exception:
                groups = [[P] for P in (getattr(S, "lc", None) or {}).get(key) or []]
            L["lc"][key] = [[_bm_r(P) for P in g if len(P) >= 3] for g in groups]
        for z in getattr(S, "zones", None) or []:
            if z["kind"] in ("green", "agri"):
                L["zones"].append(dict(kind=z["kind"], sub=z.get("sub"), rings=[_bm_r(P) for P in z["Ps"] + z["Hs"]]))
        z_at = getattr(S, "z_at", None)
        for major, P in getattr(S, "contours", None) or []:
            z = None
            if callable(z_at):
                try:
                    zs = sorted(z_at(p[0], p[1]) for p in P[::max(1, len(P) // 9)])
                    z = round(zs[len(zs) // 2], 1)     # round 3 (B2, P11.1 relief): median to 0.1 m (was 5 m steps)
                except Exception:
                    z = None
            L["contours"].append([bool(major), z, _bm_r(P)])
        for rg in getattr(S, "road_net", None) or []:
            L["street_areas"].append([_bm_r(rg["P"])] + [_bm_r(H) for H in rg.get("H", [])])
        L["street_edges"] = [_bm_r(P) for P in getattr(S, "road_lines_net", None) or []] + \
            [_bm_r(r_["P"]) for r_ in S.roads if not r_.get("w")]
        L["streets_in"] = [[ccls((r_.get("tags") or {}).get("highway")), _bm_r(r_["P"])] for r_ in S.roads] + \
            [["path", _bm_r(r_["P"])] for r_ in getattr(S, "paths", None) or []]
        for r_ in S.roads:
            street_name(r_.get("tags"), r_["P"], ccls((r_.get("tags") or {}).get("highway")))
        L["water"] = [[_bm_r(wt["P"])] + [_bm_r(H) for H in wt.get("H", [])] for wt in S.water]
        L["water_edge"] = [_bm_r(P) for P in getattr(S, "water_outline", None) or []]
        L["decks"] = [_bm_r(P) for P in getattr(S, "decks", None) or []]
        L["covered"] = [_bm_r(P) for P in getattr(S, "covered", None) or []]
        L["bridges"] = [_bm_r(P) for P in getattr(S, "bridges", None) or []]
        # buildings: one outline per building (build_site merged its pieces: revision 30 Oct, G7) with its height,
        # and the blocks (buildings sharing a wall as ONE outline, S.blocks): the plan's outline layer, so no party
        # wall, survey tick or label split is ever drawn as a line
        idx_of = {}
        for i_u, u in enumerate(S.bld):
            parts = [_bm_r(P) for P in u["parts"] if len(P) >= 3]
            if parts:
                idx_of[i_u] = len(L["buildings"])
                tg = u.get("tags") or {}
                her = u.get("fabric") in ("monument", "sacred") or bool(tg.get("historic")) or \
                    tg.get("amenity") == "place_of_worship"
                L["buildings"].append(dict(rings=parts + [_bm_r(H) for H in (u.get("holes") or [])], np=len(parts),
                                           her=her, osm=u.get("src") in ("osm", "osm+label"),
                                           h=round(float(u.get("h") or 0.0), 2), floors=int(u.get("floors") or 0),
                                           fabric=u.get("fabric") or "regular", annex=bool(u.get("annex"))))
                if her and (u.get("name") or "").strip() and in_frame_name(u):
                    # round 5 (S2, A11): only names the names table records, in its one spelling (place_label);
                    # a survey name with no table row is left out and listed (never print an unchecked name)
                    pl = globals().get("place_label")
                    raw, pc = u["name"].strip(), (u["cx"], u["cy"])
                    nm_ = pl(raw, pc) if callable(pl) else None
                    if nm_ and nm_ not in [n_ for n_, _ in L["names"]]:
                        L["names"].append([nm_, [round(u["cx"], 1), round(u["cy"], 1)]])
                    elif not nm_ and raw not in unnamed:
                        unnamed.append(raw)
        blocks = getattr(S, "blocks", None)
        if blocks is None and callable(globals().get("bld_blocks")):
            blocks = bld_blocks(S.bld)
        for bk in blocks or []:
            mem = [idx_of[i] for i in bk.get("units", []) if i in idx_of]
            L["blocks"].append(dict(rings=[_bm_r(bk["outer"])] + [_bm_r(H) for H in bk.get("holes") or []],
                                    her=bool(mem) and all(L["buildings"][i]["her"] for i in mem)))
        L["study"] = [_bm_r(P) for P in (getattr(S, "r28_study", None) or globals().get("R28_STUDY_COPY") or [])]
        pl = globals().get("place_label")                 # round 5 (S2, A11): REACH literals by the table's spelling
        L["names"] = [[(pl(n, p) if callable(pl) else None) or n, [round(p[0], 1), round(p[1], 1)]]
                      for n, p in BASEMAP_REACH] + L["names"]
        if unnamed:
            log.append(u"FLAG basemap names not in the names table, left out ({}): {} [ask Aras for the spelling and a "
                       u"source]".format(len(unnamed), u", ".join(unnamed[:20])))
        n_in = len(L["buildings"])
        # ---- the ring between frame and extent: OpenStreetMap
        osm = getattr(S, "osm", None)
        n_out = 0
        if osm:
            Pj = osm.get("P")
            zc = globals().get("zone_class")
            chain = globals().get("chain_segments")
            for refs, tags in osm["ways"].values():
                if len(refs) < 2:
                    continue
                P = [p for p in (Pj(r) for r in refs) if p]
                if len(P) < 2:
                    continue
                closed = refs[0] == refs[-1] and len(P) >= 4
                if "building" in tags:
                    if closed:
                        c = (sum(p[0] for p in P[:-1]) / (len(P) - 1), sum(p[1] for p in P[:-1]) / (len(P) - 1))
                        if in_ring(c):
                            her = bool(tags.get("historic")) or tags.get("amenity") == "place_of_worship" or \
                                tags.get("building") in ("mosque", "church", "synagogue", "temple")
                            lv = tags.get("building:levels")
                            try:
                                lv = int(float(lv)) if lv else 0
                            except ValueError:
                                lv = 0
                            L["buildings"].append(dict(rings=[_bm_r(P[:-1])], np=1, her=her, osm=True, h=0.0,
                                                       floors=lv))
                            L["blocks"].append(dict(rings=[_bm_r(P[:-1])], her=her))
                            n_out += 1
                    continue
                hw = tags.get("highway")
                if hw and hw not in skip and tags.get("area") != "yes":
                    runs_ = outside_line(P)
                    L["streets_out"].extend([ccls(hw), run] for run in runs_)
                    for run in runs_:
                        street_name(tags, run, ccls(hw))
                    continue
                ww = tags.get("waterway")
                if ww in ("river", "stream", "canal"):
                    L["waterways_out"].extend(["river" if ww == "river" else "stream", run] for run in outside_line(P))
                    continue
                if closed:
                    if tags.get("natural") == "water" or tags.get("waterway") == "riverbank":
                        L["water_out"].extend([R] for R in outside_poly(P[:-1]))
                        continue
                    k = zc(tags) if callable(zc) else None
                    if k and k[0] in ("green", "agri"):
                        rs = outside_poly(P[:-1])
                        if rs:
                            L["zones"].append(dict(kind=k[0], sub=k[1], rings=rs))
            for mem, tags in osm.get("rels") or []:
                if tags.get("type") != "multipolygon" or "building" in tags or tags.get("ref:whc") or \
                        not callable(zc) or not callable(chain):
                    continue
                k = zc(tags)
                if not k or k[0] not in ("green", "agri"):
                    continue
                outer = []
                for ref, role in mem:
                    if role != "inner" and ref in osm["ways"]:
                        P = [p for p in (Pj(r) for r in osm["ways"][ref][0]) if p]
                        if len(P) >= 2:
                            outer.append([(p[0], p[1]) for p in P])
                for c in chain(outer, 0.05):
                    if len(c) >= 4:
                        rs = outside_poly(c[:-1] if c[0] == c[-1] else c)
                        if rs:
                            L["zones"].append(dict(kind=k[0], sub=k[1], rings=rs))
        else:
            log.append(u"WARNING: shared basemap: no OpenStreetMap in the site model, so it ends at the analysis frame.")
        stl = globals().get("street_label")               # round 5 (S2): the table's spelling where it has the street
        for nm_, (Ln, cl, P) in sn_best.items():           # the label point: the run's middle, along its direction
            half, acc = Ln / 2.0, 0.0
            for a_, b_ in zip(P, P[1:]):
                d_ = _bm_math.hypot(b_[0] - a_[0], b_[1] - a_[1])
                if acc + d_ >= half and d_ > 1e-9:
                    t_ = (half - acc) / d_
                    ang = _bm_math.degrees(_bm_math.atan2(b_[1] - a_[1], b_[0] - a_[0]))
                    L["street_names"].append([stl(nm_) if callable(stl) else nm_, [round(a_[0] + (b_[0] - a_[0]) * t_, 1),
                                                    round(a_[1] + (b_[1] - a_[1]) * t_, 1)], round(ang, 1), cl,
                                              round(Ln, 1)])
                    break
                acc += d_
        corners = lambda b: [_bm_r([wld(q)])[0] for q in ((b[0], b[1]), (b[2], b[1]), (b[2], b[3]), (b[0], b[3]))]
        out = dict(format=BASEMAP_FORMAT, source=u"{} · {}".format(globals().get("SCRIPT_VERSION", "site board"),
                                                                  _t.strftime("%Y-%m-%d %H:%M")),
                   frame=_bm_r(globals().get("SITE_FRAME_LK") or [wld(q) for q in ((fr[0], fr[1]), (fr[2], fr[1]),
                                                                                    (fr[2], fr[3]), (fr[0], fr[3]))]),
                   extent=corners(ex), reach=[[n, list(p)] for n, p in BASEMAP_REACH], layers=L,
                   note=u"survey m (0.1 m); inside the analysis frame the site board's layers (survey, OpenStreetMap, "
                        u"ESA WorldCover 2021), beyond it OpenStreetMap (Data/bergama_osm.osm, ODbL); contours from "
                        u"the survey, frame only, height = the terrain at their points to the nearest 5 m")
        _bm_os.makedirs(_bm_os.path.dirname(BASEMAP_FILE), exist_ok=True)
        with open(BASEMAP_FILE, "w", encoding="utf-8") as fh:
            _bm_json.dump(out, fh, ensure_ascii=False, separators=(",", ":"))
        for k_ in list(_BM_MEMO):
            if k_ == BASEMAP_FILE or (isinstance(k_, tuple) and k_[0] == "items"):
                _BM_MEMO.pop(k_, None)
        if getattr(S, "site_key", None):
            with open(kf, "w", encoding="utf-8") as fh:
                fh.write(key)
        log.append(u"Shared basemap written ({}): {:,} buildings in the frame, {:,} beyond it, {:,} contours, extent "
                   u"{:,.0f} x {:,.0f} m.".format(BASEMAP_FILE, n_in, n_out, len(L["contours"]), ex[2] - ex[0],
                                                 ex[3] - ex[1]))
        return BASEMAP_FILE
    except Exception as ex_:
        import traceback as _tb
        log.append(u"WARNING: the shared basemap was not written ({}):\n{}".format(ex_, _tb.format_exc()))
        return None


# ---- round 4 (S2, 1 Nov 2026): the study clip, the map-layer draw order and the key-map module ride with the basemap,
# so every script that includes basemap.py has them (never include them a second time)
# ---- Study clip (round 4 S2, 1 Nov 2026; G-R4-4 "proposals clipped to the study area", U40, S14; PLAN §4.3) --------
# ONE clip to the study area (calisma_alan of Bergama_Altlik.3dm, two closed parts worked as one area) for every
# proposal a script draws or exports: nothing designed outside it ("we cant do any adjustments outside the study
# area", U40). Clip at the SOURCE (where a proposal is generated) so every page that reads it inherits the clip.
# Included by common/basemap.py (its last lines): every script that includes basemap.py has these functions; do not
# include this file again. Geometry: survey m; rings = [[(x, y), ...], ...] (closed implicitly).
# Counts: every call with page= adds what it removed to SC_COUNT[page]; map_layers.map_draw prints it in the G-R4-4
# done-when line "layers base→project ok, n_outside_clipped <n>"; sc_lines_log() gives the per-page lines.
#   sc_rings(D=None, areas=None)                        the study rings (areas dict values, else the basemap's study)
#   sc_inside(p, rings, margin_m=0.0)                   point inside (margin_m > 0: at least that far inside)
#   sc_points(items, rings, get=None, r_frac=0.0, page=None)    keep point symbols inside (their crown too)
#   sc_lines(P, rings, page=None)                       polyline -> its runs inside (exact edge crossings)
#   sc_rings_clip(R, rings, page=None)                  polygon ∩ study (Greiner-Hormann, non-convex) -> [rings]
#   sc_items(items, rings, page=None)                   basemap-format items clipped ("fill", "line", "text")
#   sc_cell_mask(G, V, rings=None)                      bytearray per grid cell (masterplan Grid) inside the study
#   sc_lines_log()                                      "study clip <page>: n_outside_clipped=<n> (points a, lines
#                                                       b, rings c)" per page, then emptied
import math as _sc_m

SC_COUNT = {}                       # page -> dict(points=, lines=, rings=) removed this run
SC_EPS = 1e-9


def _sc_add(page, kind, n):
    if page is None or n <= 0:
        return
    c = SC_COUNT.setdefault(page, dict(points=0, lines=0, rings=0))
    c[kind] += n


def sc_count(page):
    """n_outside_clipped of a page this run (points + lines + rings removed or cut)"""
    c = SC_COUNT.get(page) or {}
    return int(c.get("points", 0) + c.get("lines", 0) + c.get("rings", 0))


def sc_rings(D=None, areas=None):
    """the study area as rings (survey m): the values of an areas dict (the masterplan's calisma_alan parts, as
    read from Bergama_Altlik.3dm), else basemap_study(D) (the basemap file's study layer, or a script's recorded
    copy); [] when neither exists (then every clip keeps everything and logs a FLAG once)"""
    if areas:
        R = areas.values() if isinstance(areas, dict) else areas
        return [[(float(p[0]), float(p[1])) for p in r] for r in R if len(r) >= 3]
    st = basemap_study(D) if callable(globals().get("basemap_study")) else []
    if not st:
        SC_COUNT.setdefault(u"_flag", dict(points=0, lines=0, rings=0))
    return [[(float(p[0]), float(p[1])) for p in r] for r in st if len(r) >= 3]


def _sc_open(r):
    return r[:-1] if len(r) > 1 and abs(r[0][0] - r[-1][0]) < SC_EPS and abs(r[0][1] - r[-1][1]) < SC_EPS else r


def _sc_pip(x, y, R):
    c, n = False, len(R)
    j = n - 1
    for i in range(n):
        xi, yi, xj, yj = R[i][0], R[i][1], R[j][0], R[j][1]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-12) + xi:
            c = not c
        j = i
    return c


def _sc_dist(p, R):
    best = float("inf")
    n = len(R)
    for i in range(n):
        a, b = R[i], R[(i + 1) % n]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L2 = dx * dx + dy * dy
        t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L2)) if L2 > 0 else 0.0
        best = min(best, _sc_m.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy))
    return best


def sc_inside(p, rings, margin_m=0.0):
    """True when p lies inside one of the study rings (the parts are separate areas: inside ANY); margin_m > 0: and
    at least margin_m from that ring's outline; margin_m < 0: or within -margin_m outside it. No rings: True."""
    if not rings:
        return True
    for R in rings:
        R = _sc_open(R)
        ins = _sc_pip(p[0], p[1], R)
        if margin_m == 0.0:
            if ins:
                return True
        elif margin_m > 0.0:
            if ins and _sc_dist(p, R) >= margin_m:
                return True
        elif ins or _sc_dist(p, R) <= -margin_m:
            return True
    return False


def sc_points(items, rings, get=None, r_frac=0.0, page=None):
    """the point items inside the study area. get(item) -> (x, y) or (x, y, r) (default: the item itself, a point or
    (x, y, r)); r_frac: the share of a symbol's radius that must lie inside too (1.0 = the whole crown inside, 0 =
    its centre). Removed items are counted for the page. Returns the kept items (same objects, same order)."""
    if not rings:
        return list(items)
    get = get or (lambda it: it)
    kept, n = [], 0
    for it in items:
        q = get(it)
        r = float(q[2]) if len(q) > 2 and q[2] is not None else 0.0
        if sc_inside((q[0], q[1]), rings, margin_m=r * r_frac):
            kept.append(it)
        else:
            n += 1
    _sc_add(page, "points", n)
    return kept


def _sc_seg_ts(a, b, rings):
    """the parameters t in (0, 1) where segment a-b crosses any study ring edge"""
    ts = []
    dx, dy = b[0] - a[0], b[1] - a[1]
    for R in rings:
        R = _sc_open(R)
        n = len(R)
        for i in range(n):
            p, q = R[i], R[(i + 1) % n]
            ex, ey = q[0] - p[0], q[1] - p[1]
            den = dx * ey - dy * ex
            if abs(den) < 1e-15:
                continue
            t = ((p[0] - a[0]) * ey - (p[1] - a[1]) * ex) / den
            s = ((p[0] - a[0]) * dy - (p[1] - a[1]) * dx) / den
            if SC_EPS < t < 1.0 - SC_EPS and -SC_EPS <= s <= 1.0 + SC_EPS:
                ts.append(t)
    return sorted(ts)


def sc_lines(P, rings, page=None):
    """a polyline (survey m) -> its runs inside the study area: every segment split at its exact crossings of the
    study outlines (not a vertex test), the pieces whose middle lies inside kept and joined where they touch.
    A polyline with a part outside counts once for the page. Returns [run, ...] (each >= 2 points)."""
    P = [tuple(p[:2]) for p in P]
    if not rings or len(P) < 2:
        return [P] if len(P) >= 2 else []
    runs, cur, cut = [], [], False
    for a, b in zip(P, P[1:]):
        ts = [0.0] + _sc_seg_ts(a, b, rings) + [1.0]
        for t0, t1 in zip(ts, ts[1:]):
            if t1 - t0 < 1e-12:
                continue
            tm = 0.5 * (t0 + t1)
            pa = (a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0)
            pb = (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)
            if sc_inside((a[0] + (b[0] - a[0]) * tm, a[1] + (b[1] - a[1]) * tm), rings):
                if cur and abs(cur[-1][0] - pa[0]) < 1e-7 and abs(cur[-1][1] - pa[1]) < 1e-7:
                    cur.append(pb)
                else:
                    if len(cur) >= 2:
                        runs.append(cur)
                    cur = [pa, pb]
            else:
                cut = True
                if len(cur) >= 2:
                    runs.append(cur)
                cur = []
    if len(cur) >= 2:
        runs.append(cur)
    if cut:
        _sc_add(page, "lines", 1)
    return runs


# ---- Greiner-Hormann polygon intersection (subject ∩ clip; both simple, any shape) ----------------------------------
class _ScNode(object):
    __slots__ = ("x", "y", "nxt", "prv", "inter", "entry", "nb", "alpha", "seen")

    def __init__(self, x, y, inter=False, alpha=0.0):
        self.x, self.y = x, y
        self.nxt = self.prv = self.nb = None
        self.inter, self.entry, self.alpha, self.seen = inter, False, alpha, False


def _sc_list(R):
    nodes = [_ScNode(p[0], p[1]) for p in R]
    n = len(nodes)
    for i in range(n):
        nodes[i].nxt = nodes[(i + 1) % n]
        nodes[i].prv = nodes[i - 1]
    return nodes


def _sc_next_orig(v):
    v = v.nxt
    while v.inter:
        v = v.nxt
    return v


def _sc_gh(S, C, union=False):
    """S ∩ C as rings, or None when a vertex lies on the other's edge (the caller perturbs and retries). round 6 (S1,
    G6-5): union=True gives S ∪ C instead (the same walk with every entry flag flipped; the key map's one study
    outline, keymap.km_study_ring); parts that never cross come back as they are (the outer one when one holds the
    other)"""
    sl, cl = _sc_list(S), _sc_list(C)
    hits = []
    for i, s0 in enumerate(sl):
        s1 = sl[(i + 1) % len(sl)]
        for j, c0 in enumerate(cl):
            c1 = cl[(j + 1) % len(cl)]
            dx, dy = s1.x - s0.x, s1.y - s0.y
            ex, ey = c1.x - c0.x, c1.y - c0.y
            den = dx * ey - dy * ex
            if abs(den) < 1e-15:
                continue
            a = ((c0.x - s0.x) * ey - (c0.y - s0.y) * ex) / den
            b = ((c0.x - s0.x) * dy - (c0.y - s0.y) * dx) / den
            if -1e-9 <= a <= 1.0 + 1e-9 and -1e-9 <= b <= 1.0 + 1e-9:
                if a < 1e-7 or a > 1.0 - 1e-7 or b < 1e-7 or b > 1.0 - 1e-7:
                    return None                           # degenerate (vertex on an edge)
                hits.append((i, a, j, b, s0.x + dx * a, s0.y + dy * a))
    if not hits and union:
        if _sc_pip(S[0][0], S[0][1], C):
            return [list(C)]
        if _sc_pip(C[0][0], C[0][1], S):
            return [list(S)]
        return [list(S), list(C)]
    if not hits:
        if _sc_pip(S[0][0], S[0][1], C):
            return [list(S)]
        if _sc_pip(C[0][0], C[0][1], S):
            return [list(C)]
        return []
    # insert the intersections into both lists, sorted by alpha along each edge
    by_s, by_c = {}, {}
    for h in hits:
        i, a, j, b, x, y = h
        ns, nc = _ScNode(x, y, True, a), _ScNode(x, y, True, b)
        ns.nb, nc.nb = nc, ns
        by_s.setdefault(i, []).append(ns)
        by_c.setdefault(j, []).append(nc)
    for base, groups in ((sl, by_s), (cl, by_c)):
        for i, grp in groups.items():
            grp.sort(key=lambda nd: nd.alpha)
            v, end = base[i], base[(i + 1) % len(base)]
            for nd in grp:
                nd.prv, nd.nxt = v, end
                v.nxt = nd
                end.prv = nd
                v = nd
    # entry / exit flags
    for start, other in ((sl[0], C), (cl[0], S)):
        status = not _sc_pip(start.x, start.y, other)    # True: the next intersection is an entry
        if union:
            status = not status                          # round 6: flipped flags walk the outside (S ∪ C)
        v = start
        while True:
            if v.inter:
                v.entry = status
                status = not status
            v = v.nxt
            if v is start:
                break
    # trace: from an unvisited intersection, forward along an entry, backward along an exit, switch lists at each
    # intersection, until the walk reaches a visited one (the start)
    out = []
    for h0 in [nd for grp in by_s.values() for nd in grp]:
        if h0.seen:
            continue
        ring, v, guard = [(h0.x, h0.y)], h0, 0
        while True:
            v.seen = True
            v.nb.seen = True
            fwd = v.entry                                # the direction is the starting intersection's
            while True:
                v = v.nxt if fwd else v.prv
                ring.append((v.x, v.y))
                if v.inter:
                    break
            v = v.nb
            guard += 1
            if v.seen or guard > 10000:
                break
        if len(ring) > 1 and abs(ring[0][0] - ring[-1][0]) < 1e-9 and abs(ring[0][1] - ring[-1][1]) < 1e-9:
            ring.pop()
        if len(ring) >= 3:
            out.append(ring)
    return out


def _sc_poly_and(S, C):
    """S ∩ C, perturbing S by a hair when a vertex falls on an edge (at most 6 tries)"""
    S = [tuple(p[:2]) for p in _sc_open(S)]
    C = [tuple(p[:2]) for p in _sc_open(C)]
    for k in range(6):
        r = _sc_gh(S, C)
        if r is not None:
            return r
        d = 1e-6 * (k + 1)
        S = [(p[0] + d * ((i * 7919) % 13 - 6) / 6.0, p[1] + d * ((i * 104729) % 11 - 5) / 5.0)
             for i, p in enumerate(S)]
    # last resort: keep the ring when its centre lies inside (logged by the caller's count)
    cx = sum(p[0] for p in S) / len(S)
    cy = sum(p[1] for p in S) / len(S)
    return [S] if _sc_pip(cx, cy, C) else []


def _sc_area(R):
    n = len(R)
    return 0.5 * sum(R[i][0] * R[(i + 1) % n][1] - R[(i + 1) % n][0] * R[i][1] for i in range(n))


def sc_rings_clip(R, rings, page=None):
    """a polygon (one ring, survey m) ∩ the study area: [ring, ...] (the study parts are separate: one result per
    part it reaches; Greiner-Hormann, non-convex both ways). A polygon that loses any area counts once for the page;
    one wholly outside returns []."""
    R = [tuple(p[:2]) for p in _sc_open(list(R))]
    if not rings or len(R) < 3:
        return [R] if len(R) >= 3 else []
    out = []
    for S in rings:
        out += [r for r in _sc_poly_and(R, S) if abs(_sc_area(r)) > 1e-6]
    a0 = abs(_sc_area(R))
    a1 = sum(abs(_sc_area(r)) for r in out)
    if a0 - a1 > max(1e-6, 1e-6 * a0):
        _sc_add(page, "rings", 1)
    return out


def sc_items(items, rings, page=None):
    """basemap-format items (common/basemap.py head) clipped to the study area: "fill" -> each ring through
    sc_rings_clip (holes clipped the same way, so an even-odd fill keeps them), "line" -> sc_lines runs, "text" ->
    kept only when its point is inside; "water" and anything else pass unchanged (they are base, not proposals).
    Returns the new item list."""
    if not rings:
        return list(items)
    out = []
    for it in items:
        k = it[0]
        if k == "fill":
            rs = [r for R in it[1] if len(R) >= 3 for r in sc_rings_clip(R, rings, page)]
            if rs:
                out.append(("fill", rs) + tuple(it[2:]))
        elif k == "line":
            for run in sc_lines(it[1], rings, page):
                out.append(("line", run) + tuple(it[2:]))
        elif k == "text":
            if sc_inside(it[2], rings):
                out.append(it)
            else:
                _sc_add(page, "points", 1)
        else:
            out.append(it)
    return out


def sc_cell_mask(G, V=None, rings=None):
    """a bytearray over the masterplan Grid G (G.nx x G.ny): 1 where the cell's centre lies in the study area
    (rings, else V.study); every grid-traced proposal requires mask[n] (PLAN §3 CHK-7 call sites)"""
    rings = rings if rings is not None else (getattr(V, "study", None) or sc_rings())
    m = bytearray(G.nx * G.ny)
    for R in rings or ():
        for n in G.poly_cells([tuple(p[:2]) for p in _sc_open(list(R))]):
            m[n] = 1
    return m


def sc_lines_log():
    """this run's per-page clip lines, then emptied: "study clip <page>: n_outside_clipped=<n> (points a, lines b,
    rings c)"; a FLAG line when no study area was found"""
    out = []
    for pg in sorted(SC_COUNT):
        c = SC_COUNT[pg]
        if pg == u"_flag":
            out.append(u"FLAG study clip: no study area (calisma_alan) in the basemap file or the script: nothing was "
                       u"clipped (run the site board once)")
            continue
        out.append(u"study clip %s: n_outside_clipped=%d (points %d, lines %d, rings %d)"
                   % (pg, c["points"] + c["lines"] + c["rings"], c["points"], c["lines"], c["rings"]))
    SC_COUNT.clear()
    return out
# ---- Map layers (round 4 S2, 1 Nov 2026; G-R4-4 "base map back, our drawings in front", D9 tint; PLAN §4.3) ---------
# ONE draw-order function for every map, plan and axo (p02, p06, p08, p10, p12, p16, p17, p20, p21, p22 and every key
# map): the base map muted, light and at the bottom; our drawings saturated and on top; the study line in its own
# layer above the project fills; proposals clipped to the study area at draw time too (study_clip.py) and counted.
# Included by common/basemap.py (its last lines, after study_clip.py); do not include it again.
# Items: the basemap format (common/basemap.py head), survey m (or already projected, e.g. an axo: then T = identity).
# Round 5 (S2, 1 Nov 2026; G-R5-8 "water drawn above every zone tint", G-R5-10 "base muted and cropped"): two layers
# after the project tints, "water" (the base stream) and "structures" (decks, covered course, bridges over it); a flat
# base list is filed by each item's layer (basemap _BmIt) so the stream lands in "water"; a base dict's "base_water"
# is drawn as "water" too; map_draw logs `zones <page> over_water_area <m2>, unlabeled_fields <n>`; ml_base crops.
#   ML_LAYERS                                   the 15 layers, bottom first
#   ml_base(box, scale_den, D=None, contours=False, names=False, override=None, crop=True)  the muted base (basemap
#                                               "muted"), cut to box (round 5, G-R5-10)
#   ml_crop(items, ring)                        round 5: items cut to a convex ring (survey m): fills, lines, water
#   ml_layer_of(item)                           round 5: the ML layer a base item belongs to
#   ml_tint(rings, colour=None, alpha=None, study=None, page=None)    D9 footprint tint items (clipped to the study)
#   ml_study_items(rings=None, D=None)          the study-area line items (BM_STUDY_LINE, one style everywhere)
#   map_draw(page, T, fill_fn, line_fn, text_fn, base, project, study=None, clip=True, order_fn=None, log=None,
#            water_opts=None, study_line=True, legend_cols=None, water_ok=None)
#                                               draws base -> project strictly in ML_LAYERS order; logs the done-when
#                                               line "layers base→project ok, n_outside_clipped <n> (<page>)" and
#                                               round 5 "zones <page> over_water_area <m2>, unlabeled_fields <n>"
# round 5 (S2, G-R5-8; PLAN §3 draw order: base fills -> tints / zone fields -> WATER -> structures over water ->
# planting -> people -> labels): "water" and "structures" follow "proj_tint"; the old names keep their places so
# stage lists that check the order (water board p12) still pass
ML_LAYERS = ("base_ground", "base_contours", "base_fills", "base_water", "base_outlines", "base_names",
             "proj_tint", "water", "structures", "proj_water", "proj_lines", "proj_vegetation", "study", "proj_marks",
             "proj_labels")
ML_BASE_LAYERS = ("base_ground", "base_contours", "base_fills", "base_water", "base_outlines", "base_names", "water",
                  "structures")
ML_PROJ_LAYERS = ("proj_tint", "proj_water", "proj_lines", "proj_vegetation", "study", "proj_marks", "proj_labels")
ML_FIELD_LAYERS = ("proj_lines", "proj_vegetation", "proj_marks")   # fills here are drawn above the stream
# D9 (Aras 1 Nov, U52 "çok hafif izdüşüm ... transparan çok hafif bir renkle"): the proposal footprint tint, very
# light and transparent, on every plan that shows proposals (p08, p10 plans, p12, p16, p17, p21, p22)
ML_TINT = "5C7A86"                  # palette reference slate (library/examples/palettes)
ML_TINT_ALPHA = 0.16
ML_NAME_MM = 2.12                   # base names 6 pt (the booklet minimum, G-R4-1), BM_MUTED["name"] tone
ML_NO_CLIP = ("proj_labels",)       # labels are placed by the text placer and may sit just outside the line
ML_LOG = []                         # this run's map_draw lines (a page script appends them to its log)


def ml_base(box, scale_den, D=None, contours=None, names=None, override=None, crop=True, mode="context", ring=None,
            civic=False, stream_name=True):
    """the base of a map. Round 9 (S3, G9-4; A1 C2): mode "context" (the default) = the map context layers a-j
    (basemap mode "context": land cover over the whole window, terrain, buildings by fabric, streets in hierarchy on
    top, the stream and "SELİNOS ÇAYI", bridges and their names, main street / mahalle / place names), every item
    tagged .layer / .ctx / .cls; log it with basemap_context_log and list it with basemap_legend_rows. mode "muted"
    = the round 4 muted base (G-R4-4): contours=True adds the contours coloured to the relief, names=True the pale
    6 pt names. contours / names None = the mode's own setting (context: both on; muted: both off). The study line
    is NOT in it (map_draw draws it in its own layer). box = (x0, y0, x1, y1) survey m; scale_den = the map's
    1:scale_den; ring = the map's window as a convex ring in survey m (e.g. frames_r9 r9_window on the frame axes):
    the unmapped ground fills it and crop cuts to it (default: the box). civic = False / True / OSM values (e.g.
    ("school",)): the civic rows of the names table this map names (only where it names buildings of that kind);
    stream_name=False on p3. Returns basemap items (bottom first), [] without basemap data. Round 5 (G-R5-10):
    crop=True cuts every item to the window, so nothing of the base runs past the drawing's window."""
    ov = {}
    if contours is not None:
        ov["contours"] = ("height" if mode == "muted" else True) if contours else False
    if names is not None:
        ov["names"] = bool(names)
    ov.update(override or {})
    opts = dict(civic=civic if isinstance(civic, bool) else tuple(civic), stream_name=bool(stream_name))
    if ring:
        opts["ring"] = tuple((round(float(p[0]), 3), round(float(p[1]), 3)) for p in ring)
    its = basemap_items(mode, ov, box=box, D=D, scale_den=scale_den, opts=opts)
    if mode == "muted":
        its = [_bm_tag(("text", it[1], it[2], ML_NAME_MM, BM_MUTED["name"], False, it[6]), "base_names")
               if it[0] == "text" else it for it in its]
    if crop and (ring or box):
        its = ml_crop(its, [tuple(p) for p in ring] if ring else
                      [(box[0], box[1]), (box[2], box[1]), (box[2], box[3]), (box[0], box[3])])
    return its

def _ml_clip_poly(R, ring):
    """ring R cut to the convex ring (Sutherland-Hodgman, any turn); [] when nothing is left"""
    n = len(ring)
    ccw = sum((ring[(i + 1) % n][0] - ring[i][0]) * (ring[(i + 1) % n][1] + ring[i][1]) for i in range(n)) < 0
    out = list(R)
    for i in range(n):
        a, b = ring[i], ring[(i + 1) % n]
        ex, ey = b[0] - a[0], b[1] - a[1]

        def side(p):
            c = ex * (p[1] - a[1]) - ey * (p[0] - a[0])
            return c if ccw else -c
        if not out:
            return []
        nxt = []
        for j in range(len(out)):
            p, q = out[j - 1], out[j]
            sp, sq = side(p), side(q)
            if sq >= 0:
                if sp < 0:
                    t = sp / (sp - sq)
                    nxt.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
                nxt.append(q)
            elif sp >= 0:
                t = sp / (sp - sq)
                nxt.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        out = nxt
    return out if len(out) >= 3 else []


def _ml_inside_convex(P, ring):
    n = len(ring)
    ccw = sum((ring[(i + 1) % n][0] - ring[i][0]) * (ring[(i + 1) % n][1] + ring[i][1]) for i in range(n)) < 0
    for i in range(n):
        a, b = ring[i], ring[(i + 1) % n]
        for p in P:
            c = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
            if (c if ccw else -c) < 0:
                return False
    return True


def _ml_retag(src, t):
    lay = getattr(src, "layer", None)          # round 9: the context letter and class travel with the layer
    return _bm_tag(t, lay, getattr(src, "ctx", None), getattr(src, "cls", None)) if lay else t


def ml_crop(items, ring):
    """round 5 (S2, G-R5-10): basemap items cut to the convex ring (survey m, e.g. a key map's turned frame):
    fills ring by ring (a ring wholly inside is kept as it is), lines run by run, the "water" item ring by ring,
    texts kept when their point is inside. Each item keeps its map layer."""
    xs, ys = [p[0] for p in ring], [p[1] for p in ring]
    bb = (min(xs), min(ys), max(xs), max(ys))

    def rings_cut(Rs):
        out = []
        for R in Rs:
            if len(R) < 3:
                continue
            if _ml_inside_convex(R, ring):
                out.append(R)
                continue
            rx, ry = [p[0] for p in R], [p[1] for p in R]
            if max(rx) < bb[0] or min(rx) > bb[2] or max(ry) < bb[1] or min(ry) > bb[3]:
                continue
            c = _ml_clip_poly(R, ring)
            if c:
                out.append(c)
        return out
    out = []
    for it in items:
        if it[0] == "fill":
            rs = rings_cut(it[1])
            if rs:
                out.append(_ml_retag(it, ("fill", rs) + tuple(it[2:])))
        elif it[0] == "line":
            P = it[1]
            if _ml_inside_convex(P, ring):
                out.append(it)
                continue
            for a, b in zip(P, P[1:]):
                ab = _bm_clip_convex(a, b, ring)
                if ab:
                    out.append(_ml_retag(it, ("line", [ab[0], ab[1]]) + tuple(it[2:])))
        elif it[0] == "water":
            gs = []
            for g in it[1]:
                c = rings_cut([g[0]])
                if c:
                    gs.append(c + rings_cut(g[1:]))
            if gs:
                es = []
                for P in it[2]:
                    for a, b in zip(P, P[1:]):
                        ab = _bm_clip_convex(a, b, ring)
                        if ab:
                            es.append([ab[0], ab[1]])
                out.append(_ml_retag(it, ("water", gs, es) + tuple(it[3:])))
        elif it[0] == "text":
            if _ml_inside_convex([it[2]], ring):
                out.append(it)
        else:
            out.append(it)
    return out


def ml_layer_of(it):
    """round 5 (S2, G-R5-8): the map layer of a base item: its own (basemap _BmIt.layer), else by kind (the stream
    item and the base water tones -> "water", texts -> "base_names", the rest "base_fills")"""
    lay = getattr(it, "layer", None)
    if lay in ML_BASE_LAYERS:
        return "water" if lay == "base_water" else lay
    if it[0] == "water":
        return "water"
    if it[0] == "text":
        return "base_names"
    wc = (BM_COL["water"], BM_COL["water_edge"], BM_KEY["water"], BM_KEY["water_edge"])
    if it[0] in ("fill", "line") and it[2] in wc:
        return "water"
    return "base_fills"


def _ml_pip(x, y, R):
    ins = False
    j = len(R) - 1
    for i in range(len(R)):
        xi, yi = R[i]
        xj, yj = R[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-12) + xi:
            ins = not ins
        j = i
    return ins


def _ml_over_water(fills, water, T=None, n=12):
    """round 5 (S2, G-R5-8): the area (m², or page mm² when the items are already projected) of fills that lie
    over the water rings, estimated on an n x n grid per fill ring (even-odd inside both)"""
    if not fills or not water:
        return 0.0
    wb = [(R, (min(p[0] for p in R), min(p[1] for p in R), max(p[0] for p in R), max(p[1] for p in R)))
          for R in water if len(R) >= 3]
    area = 0.0
    for it in fills:
        for R in it[1]:
            if len(R) < 3:
                continue
            x0, y0 = min(p[0] for p in R), min(p[1] for p in R)
            x1, y1 = max(p[0] for p in R), max(p[1] for p in R)
            if not any(not (b[2] < x0 or b[0] > x1 or b[3] < y0 or b[1] > y1) for _, b in wb):
                continue
            dx, dy = (x1 - x0) / n, (y1 - y0) / n
            hit = 0
            for i in range(n):
                for j in range(n):
                    x, y = x0 + (i + 0.5) * dx, y0 + (j + 0.5) * dy
                    if _ml_pip(x, y, R) and any(b[0] <= x <= b[2] and b[1] <= y <= b[3] and _ml_pip(x, y, W)
                                                for W, b in wb):
                        hit += 1
            area += hit * dx * dy
    return area


def ml_tint(rings, colour=None, alpha=None, study=None, page=None):
    """D9: the light transparent footprint of what we change (channel setbacks, ponds, basins, terraces, store, new
    paths) as fill items, one per ring, clipped to the study rings (study_clip sc_rings_clip) when study is given.
    rings: [ring, ...] survey m (or page mm with study=None). Put them in map_draw's "proj_tint" layer."""
    col, a = colour or ML_TINT, ML_TINT_ALPHA if alpha is None else alpha
    out = []
    for R in rings or ():
        if len(R) < 3:
            continue
        for r in (sc_rings_clip(R, study, page) if study else [R]):
            out.append(("fill", [r], col, a, True))
    return out


def ml_study_items(rings=None, D=None):
    """the study-area outline as line items, ONE style everywhere (BM_STUDY_LINE: violet long-dash-dot, U18/U19);
    rings default = the basemap's study area"""
    st = BM_STUDY_LINE
    rings = rings if rings is not None else basemap_study(D)
    return [("line", list(R) + [R[0]], st["colour"], st["width_mm"], list(st["dash_mm"]), 1.0)
            for R in rings or () if len(R) >= 3]


def map_draw(page, T, fill_fn, line_fn, text_fn, base, project, study=None, clip=True, order_fn=None, log=None,
             water_opts=None, study_line=True, legend_cols=None, water_ok=None):
    """THE draw order of every map (G-R4-4 done-when). page: the booklet page id ("p21"); T(p) survey m -> page
    point (identity for items already projected); fill_fn / line_fn / text_fn as basemap_draw. base: the base items
    (ml_base, in their own order) or {base layer: items}; project: {layer: items} or [(layer, items)] with layers
    from ML_PROJ_LAYERS ("proj_tint", "proj_water", "proj_lines", "proj_vegetation", "proj_marks", "proj_labels");
    study: the study rings (sc_rings): with clip=True every project item except labels is clipped to them
    (sc_items) and counted; the study line goes in the "study" layer (study_line=False leaves it out, e.g. a key map
    that draws its own). order_fn(layer): called before each layer is drawn (the site board's page order numbers:
    base 2-28, tint 30-39, project 40-59, marks 60-69). Draws strictly in ML_LAYERS order, whatever order the
    caller listed. Returns dict(n_base, n_project, n_outside_clipped, layers) and logs (ML_LOG and log) "layers
    base→project ok, n_outside_clipped <n> (<page>)".
    Round 5 (S2, G-R5-8): the base stream is drawn in "water", above "proj_tint" (a flat base list is filed by
    ml_layer_of; a base dict's "base_water" goes to "water"), decks / covered course / bridges in "structures". Logs
    `zones <page> over_water_area <m2>, unlabeled_fields <n>`: over_water_area = fills in proj_lines /
    proj_vegetation / proj_marks (drawn above the stream) over the base water, minus fills whose colour is in
    water_ok (fields in the water by design: widened stream, wetland, sub-hub, spillway, reed arms); unlabeled_fields
    = tint and field fills whose colour is not in legend_cols (the legend's swatch colours; "n/a" + a FLAG when the
    page passes none). A count above 0 is a WARNING line (the run goes on)."""
    if isinstance(base, dict):
        bad = [k for k in base if k not in ML_BASE_LAYERS]
        if bad:
            raise ValueError(u"map_draw %s: base layer(s) %s unknown: use %s" % (page, bad, ", ".join(ML_BASE_LAYERS)))
        bd = {}
        for k in ML_BASE_LAYERS:
            if base.get(k):
                bd.setdefault("water" if k == "base_water" else k, []).extend(base[k])
        base_l = [(k, bd[k]) for k in ML_BASE_LAYERS if bd.get(k)]
    else:
        bd = {}
        for it in base or []:
            bd.setdefault(ml_layer_of(it), []).append(it)
        base_l = [(k, bd[k]) for k in ML_BASE_LAYERS if bd.get(k)]
    proj = {}
    for k, its in (project.items() if isinstance(project, dict) else (project or [])):
        if k not in ML_PROJ_LAYERS or k == "study":
            raise ValueError(u"map_draw %s: project layer %r unknown: use %s" % (page, k, ", ".join(
                l_ for l_ in ML_PROJ_LAYERS if l_ != "study")))
        proj.setdefault(k, []).extend(its or [])
    if study and clip:
        for k in list(proj):
            if k not in ML_NO_CLIP:
                proj[k] = sc_items(proj[k], study, page)
    if study and study_line:
        proj["study"] = ml_study_items(study)
    n_out = sc_count(page)                               # this page's clips this run: at the source + here
    nb = npj = 0
    drawn = []
    for layer in ML_LAYERS:
        its = dict(base_l).get(layer) if layer in ML_BASE_LAYERS else proj.get(layer)
        if not its:
            continue
        if order_fn is not None:
            order_fn(layer)
        n = basemap_draw(its, T, fill_fn, line_fn, text_fn, water_opts)
        drawn.append(layer)
        if layer in ML_BASE_LAYERS:
            nb += n
        else:
            npj += n
    ok = all(ML_LAYERS.index(a) < ML_LAYERS.index(b) for a, b in zip(drawn, drawn[1:]))
    line = (u"layers base→project %s, n_outside_clipped %d (%s: %s)"
            % (u"ok" if ok else u"FLAG out of order", n_out, page, u", ".join(drawn)))
    ML_LOG.append(line)
    if log is not None:
        log.append(line)
    # round 5 (S2, G-R5-8): the zones done-when line
    wrings = basemap_water_rings(dict(base_l).get("water") or [])
    wrings += [R for it in dict(base_l).get("water") or [] if it[0] == "fill" and it[2] not in
               (BM_COL["water"],) for R in it[1] if len(R) >= 3]
    ok_c = set(str(c).upper() for c in (water_ok or ()))
    above = [it for k in ML_FIELD_LAYERS for it in proj.get(k) or []
             if it[0] == "fill" and str(it[2]).upper() not in ok_c]
    ow = _ml_over_water(above, wrings)
    tints = [it for k in ("proj_tint",) + ML_FIELD_LAYERS for it in proj.get(k) or [] if it[0] == "fill"]
    if legend_cols is None:
        nu = u"n/a"
    else:
        lc = set(str(c).upper() for c in legend_cols)
        nu = sum(1 for it in tints if str(it[2]).upper() not in lc)
    zl = u"zones %s over_water_area %d, unlabeled_fields %s" % (page, int(round(ow)), nu)
    extra = []
    if ow > 0.5 or (nu != u"n/a" and nu > 0):
        extra.append(u"WARNING %s zones over_water_area %d, unlabeled_fields %s" % (page, int(round(ow)), nu))
    if nu == u"n/a" and tints:
        extra.append(u"FLAG zones %s: no legend colours passed, unlabeled fields not counted" % page)
    for l_ in [zl] + extra:
        ML_LOG.append(l_)
        if log is not None:
            log.append(l_)
    return dict(n_base=nb, n_project=npj, n_outside_clipped=n_out, layers=drawn, over_water_area=ow,
                unlabeled_fields=nu)


def ml_lines_log():
    """this run's map_draw lines, then emptied"""
    out = list(ML_LOG)
    del ML_LOG[:]
    return out
# ---- Key maps, cut symbol, north arrow (round 4 S2, 1 Nov 2026; G-R4-9, R01, U02 U31 U50 U51 U55 U60) -----------------
# ONE key-map module: the page's cuts in the R01 symbol in red (an end bar with an open triangle standing on it
# pointing the way the section looks, a dash-dot line between), the main street and place names, ONE north arrow (the
# arrow and "N", no plate, U31 U51). Included by common/basemap.py (its last lines, after map_layers.py); do not
# include it again. History: round 4 v1 (R01 red), round 5 v2 (base mode "keymap", items for the booklet), round 6 v3
# (closed study rings, gaps between cut marks), round 7 v4 below. Items: the basemap format (common/basemap.py head).
# Key-map mm: origin at the key map's lower-left, y up.
# ROUND 7 (S1, 5 Nov 2026; G7-3, BRIEF D2 exception; PLAN §4.3): v4 = SON page8's key map REUSED (Aras 08:59 "AND
# REPLACE THE KEYMAPS", 09:00 "no reuse the old keymap"): _t3_sec_key (1d6f866 p07_09_movement.py:1556-1727) on keymap
# v2, made callable with (page, cuts, frame w x h). Where round 6's v3 differed, SON page8 wins: the map on the site
# frame's own axes (no turn to the corridor), names 6B645B 6 pt (4 pt floor), frame line INK2 0.15 mm on white, the
# north arrow 4 mm OUTSIDE the frame in a 9 mm column, a heading above, base "keymap" as is (round 6's strong recolour
# gone). Its only fix: the study outline = closed rings, never clipped (the frame's content holds every ring).
# The frame is the page's SON key-map frame EXACTLY (no fitting of the frame; one uniform scale fills it). Removed:
# km_map, km_texts, _km_strong, _km_axis_deg, KM_CUT_PLAN, the round 3 wrappers basemap_cut_items / keymap_items.
#   km_keymap(page, cuts=None, w_mm=None, h_mm=None, heading=None, zooms=None, log=None, cut_ids=None, looks=None,
#             north_side="right", extra_names=None, D=None)       THE call (cuts: registry ids and / or explicit cuts)
#   km_draw_to(km, X, fill_fn, line_fn, text_fn)    draw on a board / page;  km_export_items(km, page, item_id)
#   km_log(page)                                     `keymap <page> module cuts=<ids> study_closed=1 parts=<n>`
#   km_cut_items(cuts, scale_den, frame=None, style=None, text_mm=None)    R01 cut symbols as items (survey m)
#   km_cut_marks(cuts, den, frame=None, gap_mm=1.5, T=None, box_mm=None, page=None, log=None, per_cut=False)
#   km_study_ring(D=None, rings=None)                the study outline: closed rings, overlapping parts unioned
#   km_street_names(D, T, obstacles, vb=..., ...)    the street / place names, placed clear of obstacles
#   km_draw(km, X, ...) / km_items(km, page, item_id, priority)   the drawing and export behind km_draw_to /
#                                                    km_export_items
#   north_items(x, y, ang_rad=0.0, size_mm=6.0, colour="2C2219")   THE north arrow (page mm, y up)
# Also includes the round 6 shared tables and marks (one include for every script that has basemap.py):
# ---- Category -> hue table r9 (round 9 S5, 11 Nov 2026; BRIEF G9-6, PLAN.md §spec S5; replaces the round 6 table) ----
# ONE table every key, legend and map reads (Aras 4 Nov 09:44-10:08: "categorize the legends like heritage is categorized
# under heritage with similar shades of the same colour. The darker the shade is the more important it is"): each
# category one hue family, items inside it = its ranks, r1 darkest = most important; never a separate hue per item.
# Round 9 adds the G9-6 families CLA (clashes), LC (green / land cover), STR (streets), RDG (readings) and FAB (building
# fabric), redefines HER_RANK (r1 monuments, r2 historic bridges, r3 other historic buildings) and adds HUE_NAME, one
# name -> (code, rank) map so keys and maps look the same thing up the same way. Existing ramps are unchanged.
# Paste: replaces the block from "# ---- Category -> hue table" to the end of hue_log in all 8 producer copies; the
# booklet gets one copy (modules/INTERFACES.md). Values: PLAN.md §spec S5 (sources per row below).
#   HUE[code][rank] hex      HUE_KEY[name] hex      hue(code, rank, strong=False)      HER_RANK[name] -> 1/2/3
#   her_rank(name, default=3)                       hue_name(name, default=None, cat=None) -> (code, rank) or default
#   hue_of(name, default=None, cat=None) -> hex     fab_hex(cls) / lc_hex(cls) / str_hex(cls) -> hex
#   legend_group(entries)    entries sorted by category (table order) then rank
#   hue_log(page, log=None)  the line `legend <page> hues=table r9`
HUE_TABLE = "r9"
HUE_CATS = ("CTX", "FAB", "HER", "CLA", "WAT", "WW", "LC", "GRN", "AGR", "STR", "MOV", "PUB", "RDG")  # legend order
HUE_NAMES = {"CTX": u"Existing context", "FAB": u"Building fabric", "HER": u"Heritage", "CLA": u"Clashes",
             "WAT": u"The Selinos stream", "WW": u"Water works: collect, clean, hold",
             "LC": u"Existing green and land cover", "GRN": u"Planting", "AGR": u"Farms", "STR": u"Streets",
             "MOV": u"Streets, shops and movement", "PUB": u"Public life and hubs", "RDG": u"Readings"}
HUE = {
    # existing context: ground, buildings, streets, bridges, existing green (with tree symbols), workshops, vacant;
    # r2 = named buildings that are not heritage (G9-6: e.g. Les Pergamon Boutique Hotel)
    "CTX": {1: "4A3F35", 2: "847E75", 3: "B0AC9C", 4: "D8D5CC", 5: "EFEDE6"},
    # building fabric on maps (G9-4 / A1 C1): FABRIC_PLAN SB:17437-17444 in its class order, + CTX r4 for unsurveyed
    "FAB": {1: "AF7474", 2: "8B3A3F", 3: "4A3F35", 4: "7A6E60", 5: "BCB794", 6: "DCD5C2", 7: "FAF8F1", 8: "E6E0C8",
            9: "D8D5CC"},
    # heritage (G9-6): r1 monuments, r2 historic bridges, r3 other historic buildings, r4 heritage area tint
    "HER": {1: "512E1A", 2: "84573E", 3: "B08870", 4: "E7CABB"},
    # clashes C1-C6 (G9-6, Q8): one dark-red shade (MARK_C SB:17460)
    "CLA": {1: "8B3A3F"},
    # water (G9-6): r1 stream, r2 basins, r3 channels, r4 tint
    "WAT": {1: "32525F", 2: "5D7F8D", 3: "91ADB4", 4: "C1D3DB"},
    # water works: reed basins, spillway, winter store, dry-top terraces, side arm, widened wetland (own family, kept)
    "WW": {1: "2D564E", 2: "54857D", 3: "87BBAA", 4: "CBEDE5"},
    # existing green / land cover (G9-6 woods -> orchards -> grass; SB:1050 GREEN_SUB, SB:45289-45295 LC_CLASSES):
    # r1 woods, r2 orchards (shrub ACB38C shares r2: LC_HEX), r3 grass, r4 fields
    "LC": {1: "74804F", 2: "8F966A", 3: "ABB287", 4: "BDB57A"},
    # proposed planting: bands wet -> dry, forest corridor, designed green (plant swatches: tree r1, shrub r2,
    # ground / emergent r3, P-3) (own family, kept)
    "GRN": {1: "3C4733", 2: "70754C", 3: "89986A", 4: "C2CCB3"},
    "AGR": {1: "534E25", 2: "948B49", 3: "C6C08D", 4: "E6E3C5"},
    # streets (G9-6 oranges, main -> secondary -> local): the SON SEQ stops SB:18275; casing STR_CASING
    "STR": {1: "EA8C3E", 2: "F6CF85", 3: "EEE9DA"},
    # streets and movement: pedestrian r1, calmed r2, shared r3; commerce r1, mixed r2, residential r3
    "MOV": {1: "734C17", 2: "A67628", 3: "CCA363", 4: "EAD1A4"},
    # project moves and hubs (G9-6): r1 transit hub T, r2 walking hubs K3-K5, r3 numbered places, r4 tint
    "PUB": {1: "452842", 2: "7F5B7B", 3: "AE90AA", 4: "DECFDC"},
    # readings: sky view and similar (G9-6 blue-grey, one shade; PLAN S5 value, distinct from WAT)
    "RDG": {1: "7C8A99"},
}
# annotations (not a category): study area line, plan cut marks (G6-4), text ink
HUE_ANN = {"study": "6A4C93", "cut": "8E8F8A", "ink": "2C2219"}
# strong set: key maps only (G6-5, the p08 "Where each street is cut" look)
HUE_KEY = {"fabric_mix": 0.40, "her1": "663214", "her2": "965630", "her3": "C18A65",
           "trees": "A0A681", "park": "B1B792", "grass": "C4C7A6", "farmland": "CFC99D",
           "stream": "7FA4B3", "stream_edge": "5E8494", "road": "FAF8F1", "road_edge": "DCD5C2",
           "street_names": "A4A1A3", "cut": "C0392B", "study": "6A4C93"}
HUE_NAME_PT = 4.0                    # key-map street names: exactly the 4 pt floor (PLAN §2.7)
# building fabric classes (A1 C1; SB fabric_types) in FAB rank order; legend words = SB FABRIC_SHORT (SB:5371)
FAB_CLASSES = ("monument", "sacred", "traditional", "block", "regular", "selfbuilt", "large", "construction",
               "unsurveyed")
FAB_RANK = dict((c, i + 1) for i, c in enumerate(FAB_CLASSES))
FAB_WORDS = {"monument": u"Monuments, historic", "sacred": u"Mosques & sacred", "traditional": u"Old town fabric",
             "block": u"Apartment blocks", "regular": u"Planned low-rise", "selfbuilt": u"Small irregular",
             "large": u"Civic & industrial", "construction": u"Under construction",
             "unsurveyed": u"Type not surveyed"}
# land-cover classes of basemap.json "lc" (WorldCover keys) and map zones -> hex and LC rank. Shrub and park are the
# map colours already printed (SB:45291 shrub = mix(CAT green, PAPER, 0.3); SB:1050 park); their ranks are readings.
LC_HEX = {"trees": "74804F", "wood": "74804F", "orchard": "8F966A", "shrub": "ACB38C", "park": "8F9A68",
          "grass": "ABB287", "farmland": "BDB57A", "agri": "BDB57A"}
LC_RANK = {"trees": 1, "wood": 1, "orchard": 2, "shrub": 2, "park": 3, "grass": 3, "farmland": 4, "agri": 4}
# street classes of basemap.json streets ("main", "secondary", "lane"; "path" = pedestrian) -> STR rank
STR_RANK = {"main": 1, "secondary": 2, "lane": 3, "local": 3, "path": 3}
STR_CASING = "B0AC9C"                # CTX r3: the casing line of a street area / centreline (PLAN S5)
STR_CASING_MM = 0.1
# heritage ranks (G9-6, PLAN S5): r1 monuments (Kızıl Avlu, Bergama Ulu Cami; Akropol and Asklepion as ancient
# monuments = writer reading), r2 historic bridges, r3 other historic buildings. A name not listed and marked historic
# in the data (NAMES "cat" her) takes r3 (her_rank default). Teleferik is context (CTX), not heritage.
HER_RANK = {u"Kızıl Avlu": 1, u"Ulucami": 1, u"Ulu Cami": 1, u"Bergama Ulu Cami": 1, u"Akropol": 1, u"Asklepion": 1,
            u"Ulucami Önü Köprüsü": 2, u"Üç Kemer Köprüsü": 2, u"Tabak Köprüsü": 2,
            u"Bergama Yabets Havrası": 3, u"Tabaklar Hamamı": 3, u"Arasta": 3, u"Bergama Müzesi": 3,
            u"Emir Sultan Cami": 3, u"Eski Çırçır Fabrikası": 3}
# named things -> (code, rank): hub codes and clash codes (K3-K5 as walking hubs, K6 the gateway, T the transit hub,
# CL HUB_CODE / HUB_COL CL:11029), the descriptive crossings (context), readings, named non-heritage buildings.
# Heritage names are read from HER_RANK; any other row of the names table falls back by its "cat" (hue_name).
HUE_NAME = {u"T": ("PUB", 1), u"K3": ("PUB", 2), u"K4": ("PUB", 2), u"K5": ("PUB", 2), u"K6": ("CTX", 2),
            u"C1": ("CLA", 1), u"C2": ("CLA", 1), u"C3": ("CLA", 1), u"C4": ("CLA", 1), u"C5": ("CLA", 1),
            u"C6": ("CLA", 1),
            u"side inlet crossing": ("CTX", 2), u"small crossing": ("CTX", 2),
            u"Adnan Menderes Bulvarı road bridge": ("CTX", 2),
            u"sky view": ("RDG", 1), u"Les Pergamon Boutique Hotel": ("CTX", 2), u"Teleferik": ("CTX", 1)}
# NAMES r9 "cat" -> (code, rank) for a names-table row in neither HUE_NAME nor HER_RANK (hub request 11 Nov 18:47)
HUE_CAT_FALLBACK = {"her": ("HER", 3), "sacred": ("FAB", 2), "culture": ("CTX", 2), "civic": ("CTX", 2)}
HUE_LOG = []


def hue(code, rank, strong=False):
    """the hex of category `code` at `rank` (1 = darkest, most important); strong=True on key maps: heritage ranks
    from HUE_KEY (her1-3), every other name of HUE_KEY by itself (hue("trees", 0, True)). An unknown code or rank
    raises (a legend never invents a colour); a rank past the ramp takes its lightest step with a WARNING line"""
    if strong:
        if code == "HER":
            return HUE_KEY["her%d" % min(3, max(1, int(rank)))]
        if code in HUE_KEY:
            return HUE_KEY[code]
    if code == "ANN":
        return HUE_ANN[rank]
    ramp = HUE[code]
    r = int(rank)
    if r not in ramp:
        HUE_LOG.append(u"WARNING legend: %s has no rank %s; its lightest step used" % (code, rank))
        r = max(ramp)
    return ramp[r]


def her_rank(name, default=3):
    """the heritage rank of a place name (HER_RANK; any other historic place = 3)"""
    return HER_RANK.get(name, default)


def _hue_key(s):
    """a name as a lookup key: single spaces, lower case, Turkish İ / I handled (as names.py name_key)"""
    s = u" ".join((s or u"").split()).replace(u"İ", u"i").replace(u"I", u"ı")
    return s.lower().replace(u"i̇", u"i")


_HUE_NAME_K = dict((_hue_key(k), v) for k, v in HUE_NAME.items())
_HER_RANK_K = dict((_hue_key(k), v) for k, v in HER_RANK.items())


def _hue_name_cat(name):
    """the "cat" of the names-table row a name stands for (NAMES r9 landmarks, read through landmark_match when the
    script has names.py), or None (no table, no row, or a row without "cat")"""
    N = globals().get("NAMES")
    if not isinstance(N, dict):
        return None
    rows = N.get("landmarks") or {}
    lm = globals().get("landmark_match")
    key = None
    if callable(lm):
        try:
            key = lm(name)
        except Exception:
            key = None
    if key is None:
        k = _hue_key(name)
        for kk, row in rows.items():
            if k == _hue_key(row.get("name")) or k in [_hue_key(a) for a in row.get("alias") or ()]:
                key = kk
                break
    row = rows.get(key) if key is not None else None
    return row.get("cat") if isinstance(row, dict) else None


def hue_name(name, default=None, cat=None):
    """(code, rank) of a named thing: HUE_NAME first (hub and clash codes, crossings, readings, named non-heritage
    buildings), then HER_RANK (("HER", rank)), then the names-table "cat" (given, or looked up): her -> HER r3,
    sacred -> FAB sacred, culture / civic -> CTX r2. Else default (None: the caller keeps its own category)"""
    k = _hue_key(name)
    if k in _HUE_NAME_K:
        return _HUE_NAME_K[k]
    if k in _HER_RANK_K:
        return ("HER", _HER_RANK_K[k])
    c = cat if cat is not None else _hue_name_cat(name)
    if c in HUE_CAT_FALLBACK:
        return HUE_CAT_FALLBACK[c]
    return default


def hue_of(name, default=None, cat=None):
    """the hex of a named thing (hue_name -> hue), or default when the name has no category"""
    cr = hue_name(name, None, cat)
    return hue(cr[0], cr[1]) if cr else default


def fab_hex(cls):
    """the map colour of a building fabric class (FAB ramp; an unknown class = unsurveyed)"""
    return HUE["FAB"][FAB_RANK.get(cls, FAB_RANK["unsurveyed"])]


def lc_hex(cls, default=None):
    """the map colour of a land-cover class (LC_HEX), or default"""
    return LC_HEX.get(cls, default)


def str_hex(cls):
    """the colour of a street class (STR ramp; an unknown class = local)"""
    return HUE["STR"][STR_RANK.get(cls, 3)]


def legend_group(entries):
    """legend entries sorted by category (HUE_CATS order) then rank, darkest first. An entry is a dict with "cat"
    and "rank" (other keys kept), or a tuple (cat, rank, ...). Each dict gets "hex" (its table colour) and
    "cat_name" (the category's heading) when missing, so a legend draws only table hues"""
    def key(e):
        c, r = (e.get("cat"), e.get("rank")) if isinstance(e, dict) else (e[0], e[1])
        return (HUE_CATS.index(c) if c in HUE_CATS else len(HUE_CATS), r if isinstance(r, int) else 9)
    out = sorted(entries, key=key)
    for e in out:
        if isinstance(e, dict) and e.get("cat") in HUE:
            e.setdefault("hex", hue(e["cat"], e.get("rank") or 1))
            e.setdefault("cat_name", HUE_NAMES[e["cat"]])
    return out


def hue_log(page, log=None):
    """the done-when line of a legend or key drawn from this table: `legend <page> hues=table r9`"""
    ln = u"legend %s hues=table %s" % (page, HUE_TABLE)
    (log if log is not None else HUE_LOG).append(ln)
    return ln
# ---- Plan annotations (round 6 S1, 4 Nov 2026; G6-4; PLAN.md §2.4, §2.8) -------------------------------------------
# The marks on every PLAN except key maps (Aras 4 Nov 09:32, refs/targets/r06_R01 poster: "much cleaner and keeps the
# drawings clean"): a section cut = a small filled triangle (2.0 mm) + its letter at each end, just outside the
# drawing's frame, with a short dashed stub (4 mm) on the cut's line and NO line across the plan; a level = a tiny
# crosshair 1.6 mm + "+0.00" at 5 pt (round 7); a view mark = a small open triangle + a short name; the north arrow plain and
# solid, no box. Replaces the red / grey cut lines across plans of rounds 3-5 (KM_CUT_PLAN, km_cut_items on plans).
# Included by common/keymap.py (every script that includes basemap.py has it). Page mm, y up. Every function returns
# its items (the basemap format: "fill" / "line" / "text") and, when X is given, draws them through it:
#   X = (fill_fn, line_fn, text_fn) as basemap_draw takes them, in page mm; T = survey m -> page mm (None: the
#   points are page mm already); frame = the drawing's frame (x0, y0, x1, y1) page mm.
#   an_cut(X, a_xy, b_xy, letter, frame, T, look=1, names=None)   the two end marks of one cut
#   an_level(X, xy, value_m, T)                                    one level mark (value in m, 2 decimals)
#   an_view(X, xy, dir_deg, name, frame, T)                        one view mark
#   an_north(X, xy, north_deg, size_mm=6)                          the north arrow
#   an_name(X, xy, text, T=None, page=None)                        a small name inside its area (round 7)
#   an_list(X, frame, rows, page=None)                             a list in the side column (round 7)
#   an_log(page, n_cuts=None, n_levels=None, log=None)             `annot <page> <kind> <n>` per kind
# ROUND 7 (S1, 5 Nov 2026; G7-2, PLAN §4.4; target refs/targets/r06_R01 poster): an_level is now a tiny crosshair +
# "+0.00" (was a quartered circle); an_name and an_list added (names small inside their area, lists in the side
# column); an_cut, an_view, an_north unchanged. Every plan except key maps and the masterplan page uses these only.
import math as _an_m

AN_CUT = dict(tri_mm=2.0, stub_mm=4.0, gap_mm=1.0, stub_lw=0.18, dash=(0.8, 0.5), text_mm=2.12)   # 6 pt letters
AN_LEVEL = dict(d_mm=1.6, lw=0.12, text_mm=1.764, gap_mm=0.6)          # round 7: crosshair 1.6 mm, "+0.00" 5 pt
AN_NAME = dict(text_mm=1.764, colour="2C2219")                         # round 7: names inside their area, 5 pt
AN_LIST = dict(text_mm=1.764, lead=1.35, key_gap_mm=1.0, colour="2C2219")   # round 7: side-column list, 5 pt
AN_VIEW = dict(tri_mm=2.0, lw=0.18, text_mm=1.764, gap_mm=0.8)
AN_COUNT = {}                          # page -> {"cuts": n, "levels": n, "views": n, "names": n, "lists": n}
AN_LOG = []


def _an_col(name):
    t = globals().get("HUE_ANN")
    return (t or {}).get(name) or {"cut": "8E8F8A", "ink": "2C2219"}[name]


def _an_out(items, X):
    if X:
        fill_fn, line_fn, text_fn = (tuple(X) + (None, None, None))[:3]
        basemap_draw(items, lambda p: p, fill_fn, line_fn, text_fn)
    return items


def _an_add(page, kind):
    if page is not None:
        c = AN_COUNT.setdefault(page, {"cuts": 0, "levels": 0, "views": 0, "names": 0, "lists": 0})
        c[kind] += 1


def _an_frame_hits(a, b, frame):
    """where the endless line through a, b crosses the frame rectangle: the two points (lowest t first) or None"""
    x0, y0, x1, y1 = frame
    ux, uy = b[0] - a[0], b[1] - a[1]
    ts = []
    for v, p0, d in ((x0, a[0], ux), (x1, a[0], ux)):
        if abs(d) > 1e-12:
            t = (v - p0) / d
            y = a[1] + uy * t
            if y0 - 1e-9 <= y <= y1 + 1e-9:
                ts.append(t)
    for v, p0, d in ((y0, a[1], uy), (y1, a[1], uy)):
        if abs(d) > 1e-12:
            t = (v - p0) / d
            x = a[0] + ux * t
            if x0 - 1e-9 <= x <= x1 + 1e-9:
                ts.append(t)
    if len(ts) < 2:
        return None
    t0, t1 = min(ts), max(ts)
    if t1 - t0 < 1e-9:
        return None
    return (a[0] + ux * t0, a[1] + uy * t0), (a[0] + ux * t1, a[1] + uy * t1)


def an_cut(X, a_xy, b_xy, letter, frame, T=None, look=1, names=None, page=None):
    """the G6-4 cut mark of one section: a_xy, b_xy = the cut's ends (end1 = the section's left end, look +1 = the
    viewer stands so end1 is on the left, as km_cut_items); letter "A" -> ends "A" and "A'" (names = (n1, n2) to give
    both). At each place where the cut's line leaves the frame: a dashed stub stub_mm long outward (gap_mm off the
    frame), at its outer end a filled triangle tri_mm pointing the way the section looks, the letter beyond it along
    the line. Nothing is drawn across the plan. Returns the items (page mm); a cut whose line misses the frame
    returns [] with a WARNING in AN_LOG."""
    a = T(a_xy) if T else tuple(a_xy)
    b = T(b_xy) if T else tuple(b_xy)
    hit = _an_frame_hits(a, b, frame)
    n1, n2 = names or (letter, letter + u"'")
    if hit is None:
        AN_LOG.append(u"WARNING %s annot cut %s: its line misses the drawing frame, no mark drawn" % (page or u"", n1))
        return []
    p1, p2 = hit
    if (p1[0] - a[0]) * (b[0] - a[0]) + (p1[1] - a[1]) * (b[1] - a[1]) > (p2[0] - a[0]) * (b[0] - a[0]) + \
            (p2[1] - a[1]) * (b[1] - a[1]):
        p1, p2 = p2, p1                                  # p1 on end1's side
    L = _an_m.hypot(p2[0] - p1[0], p2[1] - p1[1])
    ux, uy = (p2[0] - p1[0]) / L, (p2[1] - p1[1]) / L
    fx, fy = -uy * look, ux * look                       # the way the section looks (as km_cut_items)
    st, ink, grey = AN_CUT, _an_col("ink"), _an_col("cut")
    out = []
    for p, nm, sg in ((p1, n1, -1.0), (p2, n2, 1.0)):
        s0 = (p[0] + ux * sg * st["gap_mm"], p[1] + uy * sg * st["gap_mm"])
        s1 = (p[0] + ux * sg * (st["gap_mm"] + st["stub_mm"]), p[1] + uy * sg * (st["gap_mm"] + st["stub_mm"]))
        out.append(("line", [s0, s1], grey, st["stub_lw"], list(st["dash"]), 1.0))
        h = st["tri_mm"]
        tri = [(s1[0] + ux * h * 0.5, s1[1] + uy * h * 0.5), (s1[0] - ux * h * 0.5, s1[1] - uy * h * 0.5),
               (s1[0] + fx * h * 0.87, s1[1] + fy * h * 0.87)]
        out.append(("fill", [tri], ink, 1.0, True))
        off = h * 0.5 + 0.6 + st["text_mm"] * 0.45 * max(1, len(nm))
        out.append(("text", nm, (s1[0] + ux * sg * off, s1[1] + uy * sg * off), st["text_mm"], ink, True, "MC"))
    _an_add(page, "cuts")
    return _an_out(out, X)


def an_level(X, xy, value_m, T=None, page=None):
    """the G7-2 level mark (round 7; poster r06_R01): a tiny crosshair AN_LEVEL d_mm across at xy (two hairlines,
    no circle, no fill), its value "+0.00" (m, 2 decimals, signed) at 5 pt to the right. Returns the items (page
    mm)."""
    c = T(xy) if T else tuple(xy)
    st, ink = AN_LEVEL, _an_col("ink")
    r = st["d_mm"] / 2.0
    out = [("line", [(c[0] - r, c[1]), (c[0] + r, c[1])], ink, st["lw"], None, 1.0),
           ("line", [(c[0], c[1] - r), (c[0], c[1] + r)], ink, st["lw"], None, 1.0)]
    v = u"%+.2f" % float(value_m)
    out.append(("text", v, (c[0] + r + st["gap_mm"], c[1]), st["text_mm"], ink, False, "ML"))
    _an_add(page, "levels")
    return _an_out(out, X)


def an_view(X, xy, dir_deg, name, frame=None, T=None, page=None):
    """the G6-4 view mark: a small open triangle at xy pointing dir_deg (degrees, counter-clockwise from page east),
    the short name behind it (away from where it looks). A mark inside the frame is moved onto the frame's edge
    behind it, so the mark stays outside the drawing. Returns the items (page mm)."""
    c = T(xy) if T else tuple(xy)
    st, ink = AN_VIEW, _an_col("ink")
    ux, uy = _an_m.cos(_an_m.radians(dir_deg)), _an_m.sin(_an_m.radians(dir_deg))
    if frame and frame[0] < c[0] < frame[2] and frame[1] < c[1] < frame[3]:
        hit = _an_frame_hits(c, (c[0] + ux, c[1] + uy), frame)
        if hit:
            c = hit[0]                                   # the edge behind the mark
            c = (c[0] - ux * (st["gap_mm"] + st["tri_mm"]), c[1] - uy * (st["gap_mm"] + st["tri_mm"]))
    h = st["tri_mm"]
    tip = (c[0] + ux * h * 0.5, c[1] + uy * h * 0.5)
    bl = (c[0] - ux * h * 0.5 - uy * h * 0.5, c[1] - uy * h * 0.5 + ux * h * 0.5)
    br = (c[0] - ux * h * 0.5 + uy * h * 0.5, c[1] - uy * h * 0.5 - ux * h * 0.5)
    out = [("line", [tip, bl, br, tip], ink, st["lw"], None, 1.0)]
    off = h * 0.5 + st["gap_mm"] + st["text_mm"] * 0.3 * max(1, len(name))
    out.append(("text", name, (c[0] - ux * off, c[1] - uy * off), st["text_mm"], ink, False, "MC"))
    _an_add(page, "views")
    return _an_out(out, X)


def an_north(X, xy, north_deg, size_mm=6.0):
    """the G6-4 north arrow: keymap.north_items (a plain solid arrowhead on a shaft and "N", no plate or box) with its
    foot at xy, north turned north_deg (degrees, counter-clockwise from page-up). Placed by the caller outside the
    drawing. Returns the items (page mm)."""
    return _an_out(north_items(xy[0], xy[1], ang_rad=_an_m.radians(north_deg), size_mm=size_mm,
                               colour=_an_col("ink")), X)


def an_name(X, xy, text, T=None, page=None):
    """the G7-2 name (round 7): a small name (AN_NAME, 5 pt, regular) centred at xy inside its area (the caller
    gives a point inside the area it names). Returns the items (page mm); the booklet moves it if it hits."""
    c = T(xy) if T else tuple(xy)
    out = [("text", u"%s" % text, c, AN_NAME["text_mm"], AN_NAME["colour"], False, "MC")]
    _an_add(page, "names")
    return _an_out(out, X)


def an_list(X, frame, rows, page=None):
    """the G7-2 side-column list (round 7): rows top-down from the top-left of frame (x0, y0, x1, y1) page mm, y up;
    a row = "text" or (key, text): the key bold (a number or letter matching a mark on the plan), the text after it
    (AN_LIST, 5 pt, line pitch 1.35). Every row is drawn: rows below the frame's bottom stay (never dropped) with a
    WARNING in AN_LOG. Returns the items (page mm)."""
    st = AN_LIST
    x0, y0, x1, y1 = frame
    pitch = st["text_mm"] * st["lead"]
    fmw = globals().get("fm_width")
    out = []
    y = y1 - 0.5 * st["text_mm"]
    for r in rows:
        key, txt = (r[0], r[1]) if isinstance(r, (tuple, list)) else (None, r)
        x = x0
        if key is not None and u"%s" % key:
            k = u"%s" % key
            out.append(("text", k, (x, y), st["text_mm"], st["colour"], True, "ML"))
            kw = fmw(k, st["text_mm"] / 0.352778, bold=True) if callable(fmw) else 0.6 * st["text_mm"] * len(k)
            x += kw + st["key_gap_mm"]
        out.append(("text", u"%s" % txt, (x, y), st["text_mm"], st["colour"], False, "ML"))
        y -= pitch
    if y + pitch - 0.5 * st["text_mm"] < y0:
        AN_LOG.append(u"WARNING %s annot list: %d rows reach %.1f mm below the frame bottom (all drawn)"
                      % (page or u"", len(rows), y0 - (y + pitch - 0.5 * st["text_mm"])))
    _an_add(page, "lists")
    return _an_out(out, X)


def an_log(page, n_cuts=None, n_levels=None, log=None):
    """round 7: one line per kind, `annot <page> <kind> <n>` (cut, level, view, name, list); counts default to what
    the an_* functions drew for page this run (n_cuts / n_levels override). Returns the lines joined by newlines."""
    c = dict(AN_COUNT.get(page) or {})
    if n_cuts is not None:
        c["cuts"] = n_cuts
    if n_levels is not None:
        c["levels"] = n_levels
    lns = [u"annot %s %s %d" % (page, k[:-1], c.get(k, 0)) for k in ("cuts", "levels", "views", "names", "lists")]
    lg = log if log is not None else AN_LOG
    lg.extend(lns)
    return u"\n".join(lns)
# ---- Collect, clean, hold: the numbered elements 1-11 and their places (round 6 S1, 4 Nov 2026; PLAN.md §2.8, §5) --
# ONE source for the numbers of the water chain, so p11 (Collect, clean, hold), p12 (the proposals in section,
# "1-11 as in Collect, clean, hold"), p17 (the plant ladder) and p20 (the masterplan) give the same element the same
# number (BRIEF §6 rows 11, 12, 20; P7). Numbering = the 28 Oct chain, the one Aras judged best:
# -> f93d84b:src/bergama_water_board/code.py:724-737 (CHAIN). Places = the zone base zones (dicts with "code",
# "ring" survey m, "study_area"), as the water board p11 map picks them -> src/bergama_water_board/pages/
# p12_system.py:552 (_p12_pick), 1611-1617 (the winter store point), 1851-1868 (the step markers).
# Included by common/keymap.py (every script that includes basemap.py has it).
#   CCH_STEPS                      {n: (name, zone code or None)} for n = 1..11
#   cch_points(zones, area="aras", log=None)   {n: (x, y) survey m or None, "store": xy, "spill": xy}
#   cch_name(n)                    the element's short name
CCH_STEPS = {
    1: (u"Stream in · mostly winter", None),                       # the upstream entry (CCH_ENTRY)
    2: (u"Reed beds clean it", "WT"),
    3: (u"Terraces hold street + roof runoff", "WS"),
    4: (u"Planted basins store winter water", "store"),            # the winter store: middle of WS + WT
    5: (u"Spillway: overflow back to the stream", "WD"),
    6: (u"Summer strip 4 m x 0.30 m", None),                       # in the bed: no zone of its own
    7: (u"Strip waters the bank planting", "WP"),
    8: (u"Floods spread onto terraces", "WA"),
    9: (u"People on the raised dry top", "DG"),
    10: (u"The clean stream leaves the site", None),               # the downstream end (CCH_EXIT)
    11: (u"Existing farmland outside the site", None),             # outside the study area: a page arrow, no point
}
# the chain's two ends, survey m: the surveyed cut centres of the upstream entry and the downstream end (as
# p12_system.py P12_PLACES, from masterplan parts/02b_detail.py CUT_AT = water board CUTS)
CCH_ENTRY = (29693.022, 32569.176)
CCH_EXIT = (30991.856, 31039.404)
CCH_LOG = []


def cch_name(n):
    return CCH_STEPS[int(n)][0]


def _cch_cen(R):
    """the area centroid of a ring (the water board's _p12_cen)"""
    a = cx = cy = 0.0
    n = len(R)
    for i in range(n):
        (xa, ya), (xb, yb) = R[i][:2], R[(i + 1) % n][:2]
        f = xa * yb - xb * ya
        a += f
        cx += (xa + xb) * f
        cy += (ya + yb) * f
    if abs(a) < 1e-12:
        return (sum(p[0] for p in R) / n, sum(p[1] for p in R) / n)
    return (cx / (3.0 * a), cy / (3.0 * a))


def cch_points(zones, area="aras", log=None):
    """the place of each numbered element (survey m): the centroid of the first zone of its code in `area` (a
    study_area prefix; None = any area); 4 = the winter store = the mean centroid of every WS and WT zone of that
    area (as the p11 map's HOLD point); 1 / 10 = the chain's entry / exit points; 6 and 11 have no place (None: a
    page draws them as a strip / arrow or leaves them out). Also "store" (= 4) and "spill" (= 5). Logs
    `cch points <found>/<11> missing=<numbers>`; a number whose zone is missing is None, never guessed."""
    log = log if log is not None else CCH_LOG

    def pick(code):
        return [z for z in zones or () if z.get("code") == code and z.get("ring") and
                (area is None or (z.get("study_area") or u"").startswith(area))]
    out = {}
    for n, (_nm, code) in CCH_STEPS.items():
        if code is None or code == "store":
            out[n] = None
            continue
        zs = pick(code)
        out[n] = _cch_cen(zs[0]["ring"]) if zs else None
    up = pick("WS") + pick("WT")
    out[4] = (sum(_cch_cen(z["ring"])[0] for z in up) / len(up), sum(_cch_cen(z["ring"])[1] for z in up) / len(up)) \
        if up else None
    out[1], out[10] = CCH_ENTRY, CCH_EXIT
    out["store"], out["spill"] = out[4], out[5]
    miss = [n for n in CCH_STEPS if out[n] is None and n not in (6, 11)]
    log.append(u"cch points %d/11 missing=%s" % (sum(1 for n in CCH_STEPS if out[n] is not None),
                                                 u",".join(str(n) for n in miss) or u"-"))
    return out
import math as _km_m

# R01 in red (G-R4-9): line 0.5 mm dash-dot; end bar 2.4 mm along the line at each end, the open triangle standing on
# it (base = the bar, height tri_h, apex the way the section looks), the end name beyond the bar. Sizes: drawing rules
# of PLAN §4.5 (the triangle's base is the bar so it never overhangs it).
# Round 9 (S4, G9-5 b; PLAN.md §spec S4): the line SOLID (dash None), 0.5 mm C0392B, open triangle each end.
KM_CUT = dict(colour="C0392B", lw=0.5, dash=None, end_bar=2.4, bar_lw=0.6, tri_h=2.1, tri_lw=0.35,
              text_mm=2.47, gap_mm=0.8)
KM_NAMES = dict(streets=("main",), n_streets=4, places=True, n_places=6, size_mm=4.0 * 0.352778, colour="A4A1A3",
                bold=False, pad_mm=0.6)     # round 9 (S4, G9-5 a): small and light, 4 pt A4A1A3 (HUE_KEY street_names)
KM_NAMES_MIN = 4.0 * 0.352778    # round 7: a name with no room at 6 pt tries 4 pt (the floor), never smaller
KM_MIN_L = 1.0           # mm: round 6 (from the site board's T3_KEY_MIN_L): a cut's line between its end bars at least
#                          this long on the key map (a street is 10-20 m wide, under 2 mm at a key map's scale)
KM_GAP = 1.5             # mm: round 6 (G6-5 "gaps"): neighbouring cut marks keep at least this apart
KM_SHRINK = (1.0, 0.75, 0.55)      # round 6: symbol sizes tried when two marks would touch
KM_ZOOM = dict(colour="C0392B", lw=0.35)       # zoom / window frames on a key map: the cut red, solid
KM_FRAME = dict(colour="7A6E60", lw=0.15)      # round 7 (G7-3): SON page8's frame line (site board INK2 0.15 mm)
KM_PAPER = "FFFFFF"      # round 7: SON page8 fills the map's rectangle white under the base
KM_NA = 9.0              # mm: the north box (round 9, A1 C8: INSIDE the frame's top-right corner, min(KM_NA, 0.9 h))
KM_NORTH_MM = 4.0        # mm: SON page8's north arrow height (na_h)
KM_HEAD = dict(size_mm=7.5 * 0.352778, colour="4A3F35", gap_mm=1.5)   # SON page8 heading: 7.5 pt bold INK, 1.5 mm gap
KM_PAD = 1.0             # mm: inner pad between the frame and the content (round 6 fitted map's pad)
KM_MARGIN = 0.02         # share of the content added on each side (round 6 fitted map's margin)
KM_LOG = []
KM_LEG = dict(w_mm=4.0, h_mm=2.4, pt=5.0)   # round 9 (S4, G9-5 d): the one key-map legend: swatch 4 x 2.4 mm, text 5 pt


class _KmMain(tuple):
    """round 9 (S4): a cut's main line among its symbol items (reads as the plain tuple everywhere)"""
    pass


def km_cut_items(cuts, scale_den, frame=None, style=None, text_mm=None):
    """R01 cut symbols (G-R4-9) as items in survey m. cuts = [(end1, end2, (name1, name2)[, look])] (as
    basemap_cut_ids gives them: end1 = the section's left end, look +1 = the viewer stands so end1 is on the left,
    -1 the other way); scale_den: the key map's 1:scale_den (mm sizes -> m); frame: a convex polygon the symbols stay
    inside (the line is cut to it and pulled in so bars and names fit). Per cut: the dash-dot line end to end, at each
    end the bar and the open triangle pointing the look direction, the end's name beyond the bar (bold)."""
    st = dict(KM_CUT)
    st.update(style or {})
    tm = text_mm or st["text_mm"]
    m = scale_den / 1000.0                               # survey m per key-map mm
    col = st["colour"]
    out = []
    for c in cuts:
        a, b, names = c[0], c[1], c[2]
        look = c[3] if len(c) > 3 and isinstance(c[3], (int, float)) else 1   # v32 (L1): a look given as text = +1
        L0 = _km_m.hypot(b[0] - a[0], b[1] - a[1])
        if L0 < 1e-6:
            continue
        ux, uy = (b[0] - a[0]) / L0, (b[1] - a[1]) / L0
        if frame:
            ab = _bm_clip_convex(a, b, frame)
            if ab is None:
                continue
            a, b = ab
            pull = (st["gap_mm"] + tm * 0.6 * max(len(names[0]), len(names[1]), 1)) * m
            L = _km_m.hypot(b[0] - a[0], b[1] - a[1])
            if L <= 2.0 * pull + 2.0 * st["end_bar"] * m:   # 2 Nov fix: too short for its end names: no longer
                n0 = names[0]                                 # dropped; drawn without them, its first name beside
                names = (u"", u"")                            # the middle (km_keymap's id label goes on the other side)
                pull = st["gap_mm"] * m
                mx_, my_ = (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0
                if L <= 2.0 * pull + 2.0 * st["end_bar"] * m:   # shorter than the symbol: its least length, centred
                    hl = pull + st["end_bar"] * m + 0.5 * m
                    a, b = (mx_ - ux * hl, my_ - uy * hl), (mx_ + ux * hl, my_ + uy * hl)
                if n0:
                    off_ = tm * 1.2 * m
                    out.append(("text", n0, (mx_ + uy * off_, my_ - ux * off_), tm, col, True, "MC"))
            a = (a[0] + ux * pull, a[1] + uy * pull)
            b = (b[0] - ux * pull, b[1] - uy * pull)
        fx, fy = -uy * look, ux * look                   # the way the section looks
        out.append(_KmMain(("line", [a, b], col, st["lw"], list(st["dash"]) if st.get("dash") else None, 1.0)))
        bar, th = st["end_bar"] * m, st["tri_h"] * m
        for p, nm, sgn in ((a, names[0], -1.0), (b, names[1], 1.0)):
            q = (p[0] - ux * sgn * bar, p[1] - uy * sgn * bar)          # the bar runs from the end inward
            out.append(("line", [p, q], col, st["bar_lw"], None, 1.0))
            mid = ((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0)
            tri = [p, q, (mid[0] + fx * th, mid[1] + fy * th), p]
            out.append(("line", tri, col, st["tri_lw"], None, 1.0))      # open triangle standing on the bar
            off = (st["gap_mm"] + tm * 0.3 * max(1, len(nm))) * m     # beyond the end, clear of the bar
            t = (p[0] + ux * sgn * off, p[1] + uy * sgn * off)
            if nm:
                out.append(("text", nm, t, tm, col, True, "MC"))
    return out


def _km_box_hit(b, boxes, pad=0.0):
    for o in boxes:
        if not (b[2] + pad <= o[0] or b[0] - pad >= o[2] or b[3] + pad <= o[1] or b[1] - pad >= o[3]):
            return True
    return False


def _km_seg_hit(b, segs, pad):
    x0, y0, x1, y1 = b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad
    for p, q in segs:
        L = _km_m.hypot(q[0] - p[0], q[1] - p[1])
        n = max(1, int(L / 0.4))
        for i in range(n + 1):
            x, y = p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n
            if x0 <= x <= x1 and y0 <= y <= y1:
                return True
    return False


def km_street_names(D, T, obstacles, vb=None, frame_mm=None, segs=(), Tinv=None, names=None, extra_names=None,
                    page=None, log=None):
    """round 6 (S1, G6-5), round 7 (G7-3: SON page8's names, KM_NAMES 6B645B 6 pt, else KM_NAMES_MIN 4 pt): the
    key map's names: the main streets (OpenStreetMap names by the names table's spelling, street_label), the names
    table's key-map places (keymap_places), then extra_names [(name, xy)]; each placed at its point or the nearest
    of six spots clear of obstacles (key-map mm boxes; the placed names are added to it), segs (key-map mm
    segments) and the frame (frame_mm = (w, h)); a name with no free place is set on its point at 4 pt and logged
    (the booklet moves it; never left out). T / Tinv: survey
    m <-> key-map mm; vb: the survey box the names are taken from. Returns dict(items (survey m text items), labels
    (dicts as km_keymap's), label_boxes)."""
    log = log if log is not None else KM_LOG
    nm_st = dict(KM_NAMES)
    nm_st.update(names or {})
    pg = page or u""
    w_mm, h_mm = frame_mm
    boxes = obstacles
    fmw = globals().get("fm_width")
    pt_of = lambda mm: mm / 0.352778
    label_boxes, labels = [], []
    cand = []
    stl = globals().get("street_label")
    if nm_st.get("streets"):
        for n, p, _a, _cl, _ln in basemap_street_names(vb, D, classes=tuple(nm_st["streets"]))[:4 * nm_st["n_streets"]]:
            cand.append((stl(n) if callable(stl) else n, p, "street"))
    if nm_st.get("places"):
        kp = globals().get("keymap_places")
        if callable(kp):
            for n, p, _k in kp(vb):
                cand.append((n, p, "place"))
        else:
            log.append(u"FLAG keymap %s: common/names.py not included: no place names (never a raw survey name)" % pg)
    for n, p in extra_names or ():
        cand.append((n, tuple(p), "extra"))
    if cand and not callable(fmw):
        raise RuntimeError(u"km_keymap needs common/font_metrics.py (round 4 S1: fm_width) included before it is "
                           u"called: text widths come from the real font only")
    sz = nm_st["size_mm"]
    pad_n = nm_st["pad_mm"]
    name_items, placed, seen_n = [], {"street": 0, "place": 0, "extra": 0}, set()
    lim = {"street": nm_st["n_streets"], "place": nm_st["n_places"], "extra": 10 ** 6}
    for n, p, kind in cand:
        if placed[kind] >= lim[kind] or n in seen_n:
            continue
        x, y = T(p)
        if not (0.0 <= x <= w_mm and 0.0 <= y <= h_mm):
            continue
        ok = None
        for sz_ in [sz] + ([KM_NAMES_MIN] if sz > KM_NAMES_MIN + 1e-6 else []):   # round 7: 6 pt, else the 4 pt floor
            w = fmw(n, pt_of(sz_), bold=nm_st["bold"])
            for dx, dy in ((0.0, 0.0), (0.0, sz_ * 1.1), (0.0, -sz_ * 1.1), (w / 2.0 + 1.0, 0.0),
                           (-w / 2.0 - 1.0, 0.0), (0.0, sz_ * 2.2), (0.0, -sz_ * 2.2)):
                b = (x + dx - w / 2.0, y + dy - sz_ / 2.0, x + dx + w / 2.0, y + dy + sz_ / 2.0)
                if b[0] < pad_n or b[1] < pad_n or b[2] > w_mm - pad_n or b[3] > h_mm - pad_n:
                    continue
                if _km_box_hit(b, boxes, pad_n) or _km_seg_hit(b, segs, pad_n):
                    continue
                ok = b
                break
            if ok is not None:
                break
        if ok is None:                                    # 4 Nov (Aras 19:17 "not drawing ... is not a solution"):
            ok = (x - w / 2.0, y - sz_ / 2.0, x + w / 2.0, y + sz_ / 2.0)   # set on its point (4 pt), handed to the
            ok = (max(pad_n, min(ok[0], w_mm - pad_n - w)), max(pad_n, min(ok[1], h_mm - pad_n - sz_)))   # booklet,
            ok = (ok[0], ok[1], ok[0] + w, ok[1] + sz_)                     # which moves it off whatever it hits
            log.append(u"keymap %s: name '%s' set on its point (no free place here; the booklet places it)" % (pg, n))
        seen_n.add(n)
        boxes.append(ok)
        label_boxes.append((n, ok))
        placed[kind] += 1
        name_items.append(("text", n, Tinv(((ok[0] + ok[2]) / 2.0, (ok[1] + ok[3]) / 2.0)), sz_, nm_st["colour"],
                           nm_st["bold"], "MC"))
        labels.append(dict(string=n, kind=kind, anchor=(x, y), box=ok, size_mm=sz_, colour=nm_st["colour"],
                           bold=nm_st["bold"]))
    return dict(items=name_items, labels=labels, label_boxes=label_boxes)


def km_draw(km, X, fill_fn, line_fn, text_fn, water_opts=None, page=None, log=None, frame=True):
    """draws a km_keymap (PLAN §3 order: paper, base, WATER, structures, the study line, the red cuts, names, then the
    frame line, the north arrow (round 9: inside the frame's top-right corner) and the heading above the frame): X(q) key-map mm -> page point (e.g. lambda q: (x0 + q[0], y0 + q[1]), or a
    y-down flip). frame=False leaves out the paper, the frame line and the arrow (a caller that draws its own).
    text_fn=None draws no text (the booklet places the labels from km_items). Returns map_draw's dict."""
    T = km["T"]
    if frame:
        basemap_draw(km["frame_items"][:1], X, fill_fn, line_fn, None)
    r = map_draw(page or u"key", lambda p: X(T(p)), fill_fn, line_fn, text_fn, km["base"],
                 {"proj_marks": [it for it in km["cuts"] if it[0] != "text"],
                  "proj_labels": [it for it in km["cuts"] if it[0] == "text"] + km["names"]},
                 study=km.get("study_rings"), clip=False, log=log, water_opts=water_opts)
    if frame:
        basemap_draw(km["frame_items"][1:] + km["north"] + list(km.get("heading_items") or ()), X, fill_fn, line_fn,
                     text_fn)
    return r


def km_items(km, page=None, item_id=None, priority=5):
    """round 5 (S2, G-R5-12; PLAN §4 item schema v1, Aras's addendum 1 Nov 22:37 point 3): the key map as items for
    the booklet: one "drawing" (layers of shapes in key-map mm, y up, origin lower-left; texts left out), one "text"
    item per label (names and cut labels, role "label", with its anchor in the drawing and the module's placement as
    hint_box), one "keymap" item (cut ids, looks, zooms, names, fill, rotation). Round 7 (G7-3): the drawing is the
    frame EXACTLY (w_mm x h_mm); the north arrow is its own "drawing" item "<id>.north" (role "north", outside=True,
    anchor = its lower-left in the key map's mm, outside the frame) and the heading a "text" item "<id>.head" (role
    "heading", anchor = its left middle above the frame); the "N" is a label of kind "north" anchored outside too. Shapes: {"type": "poly", "rings",
    "fill", "opacity", "nonzero"} and {"type": "line", "pts", "stroke", "width_pt", "dash_pt", "opacity"}."""
    pg = page if page is not None else km.get("page")
    did = item_id or (u"keymap_%s" % (pg or u"key"))
    layers, cur = [], {"name": None}

    def layer(name):
        cur["name"] = name
        layers.append(dict(z=len(layers), name=name, shapes=[]))

    def fill_fn(rings, col, alpha, nonzero):
        if cur["name"] is None:
            layer("base")
        layers[-1]["shapes"].append(dict(type="poly", rings=[[[round(p[0], 3), round(p[1], 3)] for p in R]
                                                             for R in rings], fill=col, opacity=alpha,
                                         nonzero=bool(nonzero), grp=u"keymap/%s" % cur["name"]))   # round 9: G6-9

    def line_fn(pts, col, w_mm, dash_mm, alpha):
        if cur["name"] is None:
            layer("base")
        layers[-1]["shapes"].append(dict(type="line", pts=[[round(p[0], 3), round(p[1], 3)] for p in pts],
                                         stroke=col, width_pt=round(w_mm / 0.352778, 3),
                                         dash_pt=[round(d_ / 0.352778, 3) for d_ in dash_mm] if dash_mm else None,
                                         opacity=alpha, grp=u"keymap/%s" % cur["name"]))           # round 9: G6-9
    T = km["T"]
    layer("paper")
    basemap_draw(km["frame_items"][:1], lambda q: q, fill_fn, line_fn, None)
    map_draw(u"%s key map" % (pg or u""), T, fill_fn, line_fn, None, km["base"],
             {"proj_marks": [it for it in km["cuts"] if it[0] != "text"]}, study=km.get("study_rings"),
             clip=False, order_fn=layer)
    layer("frame")
    basemap_draw(km["frame_items"][1:], lambda q: q, fill_fn, line_fn, None)
    nb = km.get("north_box") or (km["w_mm"], 0.0, km["w_mm"] + KM_NA, KM_NA)
    layer("north")                                       # round 9 (A1 C8): the north arrow inside the frame's top-right
                                                         # corner, still its own item (outside=True = BK routing)
    basemap_draw([it for it in km["north"] if it[0] != "text"], lambda q: (q[0] - nb[0], q[1] - nb[1]), fill_fn,
                 line_fn, None)
    nlay = layers.pop()
    nlay["z"] = 0
    for sh_ in nlay["shapes"]:
        sh_["grp"] = u"keymap/north"
    layers = [L_ for L_ in layers if L_["shapes"]]
    for i, L_ in enumerate(layers):
        L_["z"] = i
    w, h = km["w_mm"], km["h_mm"]
    out = [dict(id=did, page=pg, kind="drawing", role="keymap", priority=priority, group=did, units="mm",
                axes=u"key-map mm, origin lower-left, y up", size_mm=[round(w, 2), round(h, 2)], extent=[0.0, 0.0,
                                                                                                    round(w, 2),
                                                                                                    round(h, 2)],
                scale_pref=None, scale_den=round(km["scale_den"]), scale_bar=False, north_deg=km["north_deg"],
                layers=layers, keep_areas=[[0.0, 0.0, round(w, 2), round(h, 2)]], anchors={})]
    nw, nh = nb[2] - nb[0], nb[3] - nb[1]
    out.append(dict(id=u"%s.north" % did, page=pg, kind="drawing", role="north", priority=priority, group=did,
                    units="mm", axes=u"mm, origin lower-left, y up", size_mm=[round(nw, 2), round(nh, 2)],
                    extent=[0.0, 0.0, round(nw, 2), round(nh, 2)], scale_pref=None, scale_den=None, scale_bar=False,
                    north_deg=None, layers=[nlay], keep_areas=[[0.0, 0.0, round(nw, 2), round(nh, 2)]], anchors={},
                    anchor=dict(drawing=did, point=[round(nb[0], 2), round(nb[1], 2)]), outside=True))
    for t in km.get("heading_items") or ():               # round 7: the heading above the frame (SON page8)
        hb = km.get("heading_box")
        out.append(dict(id=u"%s.head" % did, page=pg, kind="text", role="heading", priority=priority, group=did,
                        string=t[1], label_kind="heading",
                        anchor=dict(drawing=did, point=[round(t[2][0], 2), round(t[2][1], 2)]),
                        hint_box=[round(v, 2) for v in hb] if hb else None, size_pt=round(t[3] / 0.352778, 2),
                        min_pt=4.0, bold=True, colour=t[4], short_forms=[], side_list_ok=False, justify=False,
                        grp=u"keymap/labels"))
    texts = [dict(string=t[1], kind="north", anchor=t[2], box=None, size_mm=t[3], colour=t[4], bold=t[5])
             for t in km["north"] if t[0] == "text"]
    for i, lb in enumerate(km["labels"] + texts):
        out.append(dict(id=u"%s.t%d" % (did, i), page=pg, kind="text", role="label", priority=priority, group=did,
                        string=lb["string"], label_kind=lb["kind"],
                        anchor=dict(drawing=did, point=[round(lb["anchor"][0], 2), round(lb["anchor"][1], 2)]),
                        hint_box=[round(v, 2) for v in lb["box"]] if lb["box"] else None,
                        size_pt=round(lb["size_mm"] / 0.352778, 2), min_pt=4.0, bold=bool(lb["bold"]),
                        colour=lb["colour"], short_forms=[], side_list_ok=False, justify=False,
                        grp=u"keymap/labels"))
    out.append(dict(id=u"%s.km" % did, page=pg, kind="keymap", role="keymap", priority=priority, group=did,
                    drawing=did, cuts=[dict(id=c, look=km["looks"].get(c, 1)) for c in km["cut_ids"]],
                    zooms=list(km["zoom_ids"]), names=[lb["string"] for lb in km["labels"] if lb["kind"] != "cut"],
                    fill=round(km["fill"], 3), rotation_deg=km["rotation_deg"], missing=list(km["missing"]),
                    classes=list(km.get("classes") or ()), roads=int(km.get("roads") or 0)))
    return out


def north_items(x, y, ang_rad=0.0, size_mm=6.0, colour="2C2219"):
    """THE north arrow (G-R4-9, U31 U51): only the arrow and "N", no plate or box behind it, as items in page mm
    (y up): a slim filled arrowhead on a short shaft, size_mm tall, "N" above its tip; (x, y) = the shaft's foot;
    ang_rad = north's turn from page-up, counter-clockwise. Draw with basemap_draw(items, lambda p: p, ...)."""
    c, s_ = _km_m.cos(ang_rad), _km_m.sin(ang_rad)

    def R(px, py):
        return (x + px * c - py * s_, y + px * s_ + py * c)
    h = size_mm
    hw = 0.22 * h
    head = [R(0.0, h), R(-hw, 0.55 * h), R(0.0, 0.66 * h), R(hw, 0.55 * h)]
    tm = max(2.12, 0.42 * h)                             # "N" at least 6 pt
    return [("line", [R(0.0, 0.0), R(0.0, 0.62 * h)], colour, max(0.18, 0.04 * h), None, 1.0),
            ("fill", [head], colour, 1.0, True),
            ("text", u"N", R(0.0, h + 0.75 * tm), tm, colour, True, "MC")]


# ---- round 6 (S1, 4 Nov 2026; G6-5): v3 ------------------------------------------------------------------------------
KM_STUDY_LOG = {}        # page -> (n rings, closed: 1/0) of its last key map


def km_study_ring(D=None, rings=None):
    """the study area (calisma_alan, "two closed parts worked as one") as the key map draws it: closed rings, survey
    m, the parts that overlap or cross unioned into one outline (study_clip._sc_gh union, perturbed and retried like
    _sc_poly_and when a vertex falls on an edge), holes of the union left out, parts that never meet kept as their
    own closed rings (the 25 Oct recorded copy's two parts are ~249 m apart: two rings; nothing is drawn between them
    that the survey does not hold). rings default = basemap_study(D)."""
    R0 = [[tuple(p[:2]) for p in _sc_open(R)] for R in (rings if rings is not None else basemap_study(D)) or ()
          if len(R) >= 3]
    out = []
    for R in R0:
        cur = R
        rest = []
        for Q in out:
            got = None
            S_ = list(cur)
            for k in range(6):
                got = _sc_gh(S_, Q, union=True)
                if got is not None:
                    break
                d = 1e-6 * (k + 1)
                S_ = [(p[0] + d * ((i * 7919) % 13 - 6) / 6.0, p[1] + d * ((i * 104729) % 11 - 5) / 5.0)
                      for i, p in enumerate(S_)]
            if got is None:
                rest.append(Q)                           # no clean union: both stay
                continue
            if len(got) == 2 and [tuple(p) for p in got[1]] == [tuple(p) for p in Q] and \
                    [tuple(p) for p in got[0]] == [tuple(p) for p in S_]:
                rest.append(Q)                           # apart: both stay, each closed
                continue
            cur = max(got, key=lambda G: abs(_sc_area(G)))      # the outer ring; holes left out
        out = rest + [cur]
    return out


def _km_seg_dist(p, q, r, t):
    """the least distance between segments pq and rt"""
    def pd(a, b, c):
        dx, dy = c[0] - b[0], c[1] - b[1]
        L = dx * dx + dy * dy
        u = 0.0 if L < 1e-18 else max(0.0, min(1.0, ((a[0] - b[0]) * dx + (a[1] - b[1]) * dy) / L))
        return _km_m.hypot(a[0] - b[0] - u * dx, a[1] - b[1] - u * dy)
    d1 = (q[0] - p[0], q[1] - p[1])
    d2 = (t[0] - r[0], t[1] - r[1])
    den = d1[0] * d2[1] - d1[1] * d2[0]
    if abs(den) > 1e-18:
        a = ((r[0] - p[0]) * d2[1] - (r[1] - p[1]) * d2[0]) / den
        b = ((r[0] - p[0]) * d1[1] - (r[1] - p[1]) * d1[0]) / den
        if 0.0 <= a <= 1.0 and 0.0 <= b <= 1.0:
            return 0.0
    return min(pd(p, r, t), pd(q, r, t), pd(r, p, q), pd(t, p, q))


def km_cut_marks(cuts, den, frame=None, gap_mm=None, T=None, box_mm=None, page=None, log=None, per_cut=False,
                 obstacles=(), segs=()):
    """round 6 (S1, G6-5; from the site board's _t3_sec_key, the p08 target): the key map's cuts, bold red across
    (km_cut_items, R01), cuts = [(end1, end2, (name1, name2), look)] survey m, den = the key map's 1:den. Each cut
    lengthened about its middle to KM_MIN_L between its end bars where it is shorter on the map; neighbouring marks
    kept gap_mm (KM_GAP) apart: a mark that would touch an earlier one is drawn smaller (KM_SHRINK), else drawn
    with a WARNING line; end names that would touch another cut, a name or leave the map (T survey m -> key-map mm,
    box_mm = (w, h)) become ONE name beside the cut's middle (3.5-12 mm out, either side; none free = WARNING, set at
    the first spot). Returns the items (survey m), or per cut a list of items (per_cut=True). Round 9 (S4, G9-5 b,
    H3 §2): the size test checks the end symbols only; a cut parallel to an earlier one and closer than gap_mm is
    drawn aside by the missing distance (a log line); a cut whose line crosses an earlier cut's line is broken gap_mm
    each side of the crossing (a WARNING line); names keep clear of obstacles (key-map mm boxes, e.g. the north box)
    and segs (key-map mm segments, e.g. the study line) as well."""
    log = log if log is not None else KM_LOG
    gap = KM_GAP if gap_mm is None else float(gap_mm)
    m = den / 1000.0
    Tm = T or (lambda p: (p[0] / m, p[1] / m))
    fmw = globals().get("fm_width")
    pg = page or u""

    def tbox(it):
        x, y = Tm(it[2])
        w = fmw(it[1], it[3] / 0.352778, bold=it[5]) if callable(fmw) else 0.6 * it[3] * len(it[1])
        return (x - w / 2.0, y - it[3] / 2.0, x + w / 2.0, y + it[3] / 2.0)

    def segs_of(its):
        out_ = []
        for it in its:
            if it[0] == "line":
                P = [Tm(p) for p in it[1]]
                out_ += list(zip(P, P[1:]))
        return out_

    def inside(b):
        if not box_mm:
            return True
        return b[0] >= 0.6 and b[1] >= 0.6 and b[2] <= box_mm[0] - 0.6 and b[3] <= box_mm[1] - 0.6

    def cross_t(p, q, r, t):
        """round 9: the share along p-q where it crosses r-t, or None"""
        d1, d2 = (q[0] - p[0], q[1] - p[1]), (t[0] - r[0], t[1] - r[1])
        dn = d1[0] * d2[1] - d1[1] * d2[0]
        if abs(dn) < 1e-12:
            return None
        u_ = ((r[0] - p[0]) * d2[1] - (r[1] - p[1]) * d2[0]) / dn
        v_ = ((r[0] - p[0]) * d1[1] - (r[1] - p[1]) * d1[0]) / dn
        return u_ if 0.0 <= u_ <= 1.0 and 0.0 <= v_ <= 1.0 else None
    min_l = (2.0 * KM_CUT["end_bar"] + KM_MIN_L) * m
    done, done_segs, tboxes = [], [], list(obstacles or ())
    done_main, extra = [], list(segs or ())
    for c in cuts:
        a, b, nm = tuple(c[0]), tuple(c[1]), tuple(c[2])
        look = c[3] if len(c) > 3 and isinstance(c[3], (int, float)) else 1
        L0 = _km_m.hypot(b[0] - a[0], b[1] - a[1]) or 1e-6
        ux, uy = (b[0] - a[0]) / L0, (b[1] - a[1]) / L0
        if L0 < min_l:
            cx_, cy_ = 0.5 * (a[0] + b[0]), 0.5 * (a[1] + b[1])
            a, b = (cx_ - 0.5 * min_l * ux, cy_ - 0.5 * min_l * uy), (cx_ + 0.5 * min_l * ux, cy_ + 0.5 * min_l * uy)
        pa, pb = Tm(a), Tm(b)                            # round 9: parallel and too close to an earlier cut: aside
        for ea, eb, enm in done_main:
            if cross_t(pa, pb, ea, eb) is not None:
                continue
            d_ = _km_seg_dist(pa, pb, ea, eb)
            v1, v2 = (pb[0] - pa[0], pb[1] - pa[1]), (eb[0] - ea[0], eb[1] - ea[1])
            cs_ = abs(v1[0] * v2[0] + v1[1] * v2[1]) / max(1e-9, _km_m.hypot(*v1) * _km_m.hypot(*v2))
            if d_ >= gap or cs_ < 0.98:
                continue
            sh_ = (gap - d_ + 0.1) * m
            best = None
            for sgn in (1.0, -1.0):
                a2 = (a[0] - sgn * uy * sh_, a[1] + sgn * ux * sh_)
                b2 = (b[0] - sgn * uy * sh_, b[1] + sgn * ux * sh_)
                d2 = _km_seg_dist(Tm(a2), Tm(b2), ea, eb)
                if best is None or d2 > best[0]:
                    best = (d2, a2, b2)
            a, b = best[1], best[2]
            pa, pb = Tm(a), Tm(b)
            log.append(u"keymap %s cut %s drawn %.1f mm aside (parallel to cut %s, gap %.1f mm)"
                       % (pg, nm[0], gap - d_ + 0.1, enm, gap))
        its, sg, crowd = None, None, False
        for k in KM_SHRINK:
            st = dict(end_bar=KM_CUT["end_bar"] * k, tri_h=KM_CUT["tri_h"] * k)
            its = km_cut_items([(a, b, nm, look)], den, frame=frame, style=st)
            sg = segs_of(its)
            sy = segs_of([it for it in its if not isinstance(it, _KmMain)])   # round 9: the end symbols only
            if not any(_km_seg_dist(p, q, r, t) < gap for p, q in sy for r, t in done_segs):
                if k != 1.0:
                    log.append(u"keymap %s cut %s drawn at %.0f %% size (gap to its neighbour)" % (pg, nm[0], k * 100))
                break
        else:                                        # v32 (L1, LAYOUT_PLAN §3.2-5): marks closer than the gap keep
            crowd = True                             # their smallest size and their NAMES are pushed apart (no WARNING)
            log.append(u"keymap %s cut %s closer than %.1f mm to a neighbour: drawn at %.0f %% size, its name pushed "
                       u"clear of the neighbour" % (pg, nm[0], gap, KM_SHRINK[-1] * 100))
        mains = [it for it in its if isinstance(it, _KmMain)]   # round 9: crossings break this cut's line
        if mains:
            P0, P1 = mains[0][1][0], mains[0][1][-1]
            q0, q1 = Tm(P0), Tm(P1)
            Lmm = _km_m.hypot(q1[0] - q0[0], q1[1] - q0[1]) or 1e-6
            ts = []
            for ea, eb, enm in done_main:
                t_ = cross_t(q0, q1, ea, eb)
                if t_ is not None:
                    ts.append(t_)
                    log.append(u"WARNING keymap %s cuts %s and %s cross: the line of %s is broken %.1f mm each side "
                               u"of the crossing" % (pg, enm, nm[0], nm[0], gap))
            if ts:
                dt, keep, s0 = gap / Lmm, [], 0.0
                for t_ in sorted(ts):
                    if t_ - dt > s0:
                        keep.append((s0, t_ - dt))
                    s0 = max(s0, t_ + dt)
                if s0 < 1.0:
                    keep.append((s0, 1.0))
                lp = lambda f: (P0[0] + (P1[0] - P0[0]) * f, P0[1] + (P1[1] - P0[1]) * f)
                its = [_KmMain(("line", [lp(f0), lp(f1)]) + tuple(mains[0][2:])) for f0, f1 in keep] + \
                      [it for it in its if not isinstance(it, _KmMain)]
            done_main.append((q0, q1, nm[0]))
        others = list(done_segs) + extra
        tx = [tbox(it) for it in its if it[0] == "text"]
        if tx and (crowd or not all(inside(bb) and not _km_box_hit(bb, tboxes, 0.6) and not _km_seg_hit(bb, others, 0.6)
                          for bb in tx)):
            its = [it for it in its if it[0] != "text"]
            nx, ny = -(b[1] - a[1]) / L0, (b[0] - a[0]) / L0
            mid = (0.5 * (a[0] + b[0]), 0.5 * (a[1] + b[1]))
            got = None
            for strict in (True, False):                 # clear of every cut line first, else of the texts only
                for off in (3.5, 5.0, 6.5, 8.0, 10.0, 12.0, 15.0, 18.0, 22.0):   # v32: further out before giving up
                    for sgn in (-1.0, 1.0):
                        it = ("text", nm[0], (mid[0] + sgn * nx * off * m, mid[1] + sgn * ny * off * m),
                              KM_CUT["text_mm"], KM_CUT["colour"], True, "MC")
                        bb = tbox(it)
                        if inside(bb) and not _km_box_hit(bb, tboxes, 0.6) and not (
                                strict and _km_seg_hit(bb, others + sg, 0.6)):
                            got = (it, bb)
                            break
                    if got:
                        break
                if got:
                    if not strict:
                        log.append(u"keymap %s: the name of cut %s crosses another cut's line (no clear place)"
                                   % (pg, nm[0]))
                    break
            if got is None:
                log.append(u"keymap %s: the name of cut %s set at its first spot (no free place here; the booklet "
                           u"places it)" % (pg, nm[0]))
                it = ("text", nm[0], (mid[0] - nx * 3.5 * m, mid[1] - ny * 3.5 * m), KM_CUT["text_mm"],
                      KM_CUT["colour"], True, "MC")
                got = (it, tbox(it))
            its.append(got[0])
            tx = [got[1]]
            log.append(u"keymap %s: cut %s named once beside its middle (its end names had no room)" % (pg, nm[0]))
        tboxes += tx
        done_segs += sg
        done.append(its)
    return done if per_cut else [it for its in done for it in its]


def _km_frame_deg(P):
    """round 7 (S1, G7-3): the site frame's own axis as SON page8 drew it (selinus_board Frame: the direction of the
    frame polygon's longest edge, degrees counter-clockwise from east, turned into (-90, 90]); 0.0 without a frame"""
    if not P or len(P) < 2:
        return 0.0
    best, ang = -1.0, 0.0
    for i in range(len(P)):
        q0, q1 = P[i], P[(i + 1) % len(P)]
        L = _km_m.hypot(q1[0] - q0[0], q1[1] - q0[1])
        if L > best:
            best, ang = L, _km_m.atan2(q1[1] - q0[1], q1[0] - q0[0])
    while ang > _km_m.pi / 2:
        ang -= _km_m.pi
    while ang <= -_km_m.pi / 2:
        ang += _km_m.pi
    return _km_m.degrees(ang)


def km_keymap(page, cuts=None, w_mm=None, h_mm=None, heading=None, zooms=None, log=None, cut_ids=None, looks=None,
              north_side="right", extra_names=None, D=None, names=None, frame_key=None, **legacy):
    """round 7 (S1, G7-3; PLAN §4.3): THE key map of every page = SON page8's "Where each street is cut" (_t3_sec_key,
    1d6f866 src/selinus_board/pages/p07_09_movement.py:1556-1727, on keymap v2 89097ee), callable with a page's cuts
    and its SON key-map frame. As SON page8: the map on the site frame's own axes (basemap_frame = site_alan, the
    longest edge along the page, no other turn); base mode "keymap" (green ground, houses by urban fabric, the stream
    blue, roads); the cuts in red R01 (km_cut_marks: end bars, triangles, end names or one name beside the middle,
    gaps between neighbours); main street and place names in 6B645B at SON's 6 pt, 4 pt where 6 pt finds no room
    (never smaller, never left out: a name with no free place is set on its point for the booklet); frame line INK2
    0.15 mm on white; the north arrow (4 mm, no plate) OUTSIDE the frame in a KM_NA column at the right (north_side
    "left": at the left); the heading 7.5 pt bold above the frame. Only fix (G7-3): the study area = closed rings
    (km_study_ring), never clipped: the map's content is every study ring plus the cuts and zooms, one uniform scale
    so that content fills w_mm x h_mm (pad KM_PAD, margin 2 %), the base cut to the frame.
    page: booklet page id ("p08"); cuts: a list of cut registry ids / zoom ids (strings, levels.py) and explicit cuts
    [(end1, end2, (name1, name2), look[, id])] survey m, mixed as needed (cut_ids: the same ids, round 6 name);
    w_mm x h_mm: the SON key-map frame of the page (PLAN §3, H4 §3) = the map's frame EXACTLY (one missing: from the
    content's aspect; both missing: 80 mm wide, WARNING); heading: the text above the frame (None = none); zooms {id:
    polygon survey m}: window frames in red; looks {id: +1/-1} for registry cuts; extra_names [(name, xy)].
    names (masterplan v45): KM_NAMES overrides for km_street_names, e.g. dict(streets=(), places=False) = no street or
    place names; None = KM_NAMES. Legacy options of round 6 (box, scale_den, rotate, fit, margin, pad_mm, legend_box,
    north ...) are ignored
    with a log line. Returns dict(base, study, cuts, names, items, box, scale_den, T, Tinv (survey m <-> key-map mm,
    origin lower-left, y up), drawn, missing, label_boxes, labels, w_mm, h_mm, study_rings, study_ring,
    study_closed, rotation_deg, rotation, north_deg, fill, frame, frame_items, north (key-map mm items, outside the
    frame), north_box, heading_items, heading_box, looks, zoom_ids, cut_ids, cuts_all, page). Logs
    `keymap <page> 1:<den> axes=<deg> frame=<w>x<h> fill=<f> cuts=<ids>` and km_log's `keymap <page> module ...`.
    Round 9 (S4, G9-5; A1 C7, C8): base = mode "keymap" = the context layers drawn quieter (every street class, land
    cover, buildings by fabric, the stream); names 4 pt A4A1A3; cuts solid, crossings broken, parallel cuts aside;
    the north arrow INSIDE the frame's top-right corner (north_side is ignored), its box kept clear by cut labels and
    names; every exported shape tagged keymap/<layer> (G6-9). frame_key = an R9_FRAMES key ("p04.2"): w_mm x h_mm
    from frames_r9 when not given. Adds km["classes"] (the base classes shown, for km_legend) and km["roads"] (the
    street lines drawn; km_log logs `keymap <page> roads n=<n> cuts <labels>`)."""
    log = log if log is not None else KM_LOG
    pg = u"%s" % (page or u"")
    for k in sorted(legacy):
        log.append(u"keymap %s: option %s ignored (round 7: SON page8 look, frame = w x h)" % (pg, k))
    D = D if D is not None else basemap_load()
    if frame_key and not (w_mm and h_mm) and callable(globals().get("r9_wh")):
        w_mm, h_mm = r9_wh(frame_key)                    # round 9: the key map drawn at its R9 frame size (fit = 1)
    ids, xcuts = list(cut_ids or ()), []
    for c in cuts or ():
        (ids if isinstance(c, str) else xcuts).append(c)
    if not ids and not xcuts and page is not None and callable(globals().get("level_registry_all")):
        ids = [e["id"] for e in level_registry_all(str(page))]
    cut_l, wins, drawn, missing, seen = [], [], [], [], set()
    win_fn = globals().get("level_window")
    for cid in ids:
        if zooms and cid in zooms:
            wins.append((cid, [tuple(p) for p in zooms[cid]]))
            drawn.append(cid)
            continue
        try:
            c = basemap_cut_ids([cid], looks)[0]
            ek = (round(c[0][0], 1), round(c[0][1], 1), round(c[1][0], 1), round(c[1][1], 1))
            if ek not in seen:                           # the crossings of one cut share one line
                seen.add(ek)
                cut_l.append((cid, c))
            drawn.append(cid)
            continue
        except Exception:
            pass
        try:
            w = win_fn(cid) if callable(win_fn) else None
            if w:
                wins.append((cid, [tuple(p) for p in w]))
                drawn.append(cid)
                continue
        except Exception:
            pass
        missing.append(cid)
        log.append(u"WARNING %s keymap '%s' is neither a cut of the registry nor a zoom passed in: not drawn."
                   % (pg, cid))
    for zid, w in (zooms or {}).items():                 # zooms passed in but not named in cuts: drawn too
        if zid not in drawn:
            wins.append((zid, [tuple(p) for p in w]))
            drawn.append(zid)
    for c in xcuts:                                      # explicit cuts (street cuts R1-R4 ...)
        cid = c[4] if len(c) > 4 and c[4] else c[2][0]
        cut_l.append((cid, (tuple(c[0]), tuple(c[1]), tuple(c[2]), c[3] if len(c) > 3 else 1)))
        drawn.append(cid)
    study = km_study_ring(D)
    cont = [p for R in study for p in R] + [p for _, c in cut_l for p in c[:2]] + [p for _, w in wins for p in w]
    if not cont:
        cont = list(basemap_extent(D) or [])
    if not cont:
        raise ValueError(u"key map %s: nothing to frame (no basemap data, no cuts)" % pg)
    # SON page8: the site frame's own axes (the p07 maps' View), north turned to match
    fr = basemap_frame(D) if D else None
    if not fr:
        log.append(u"WARNING %s keymap: no site frame in the basemap data: drawn north up" % pg)
    phi = -_km_frame_deg(fr)
    cph, sph = _km_m.cos(_km_m.radians(phi)), _km_m.sin(_km_m.radians(phi))
    bx0 = _bm_bb(cont)
    c0 = ((bx0[0] + bx0[2]) / 2.0, (bx0[1] + bx0[3]) / 2.0)

    def rot(p):
        dx, dy = p[0] - c0[0], p[1] - c0[1]
        return (dx * cph - dy * sph, dx * sph + dy * cph)

    def unrot(q):
        return (q[0] * cph + q[1] * sph + c0[0], -q[0] * sph + q[1] * cph + c0[1])
    rx0, ry0, rx1, ry1 = _bm_bb([rot(p) for p in cont])
    cw, ch = max(rx1 - rx0, 1.0), max(ry1 - ry0, 1.0)  # the content, m
    bw, bh = cw * (1.0 + 2.0 * KM_MARGIN), ch * (1.0 + 2.0 * KM_MARGIN)
    pad = KM_PAD
    if not w_mm and not h_mm:
        w_mm = 80.0
        log.append(u"WARNING %s keymap frame: no w x h given, drawn 80 mm wide" % pg)
    if not h_mm:
        h_mm = bh * (w_mm - 2.0 * pad) / bw + 2.0 * pad
    if not w_mm:
        w_mm = bw * (h_mm - 2.0 * pad) / bh + 2.0 * pad
    w_mm, h_mm = float(w_mm), float(h_mm)
    den = max(bw * 1000.0 / max(1.0, w_mm - 2.0 * pad), bh * 1000.0 / max(1.0, h_mm - 2.0 * pad))
    s = 1000.0 / den
    rcx, rcy = (rx0 + rx1) / 2.0, (ry0 + ry1) / 2.0

    def T(p):
        r = rot(p)
        return ((r[0] - rcx) * s + w_mm / 2.0, (r[1] - rcy) * s + h_mm / 2.0)

    def Tinv(q):
        return unrot(((q[0] - w_mm / 2.0) / s + rcx, (q[1] - h_mm / 2.0) / s + rcy))
    frame = [Tinv((0.0, 0.0)), Tinv((w_mm, 0.0)), Tinv((w_mm, h_mm)), Tinv((0.0, h_mm))]
    vb = _bm_bb(frame)
    base = basemap_items("keymap", box=vb, D=D, scale_den=den) if D else []
    base = ml_crop(base, frame) if base else []
    if D and D.get("format") != BASEMAP_FORMAT:
        log.append(u"FLAG keymap %s: basemap format %s has no urban fabric per house: one house tone until the site "
                   u"board writes format %d" % (pg, D.get("format"), BASEMAP_FORMAT))
    st_items = ml_study_items(study)
    # round 9 (A1 C8, H3 C8): the north arrow inside the frame's top-right corner, plain ink, set before the cuts so
    # their labels and the names keep clear of its box
    a_n = _km_m.radians(phi)
    n_box = min(KM_NA, 0.9 * h_mm)
    ncx, ncy = w_mm - 0.5 * n_box, h_mm - 0.5 * n_box
    n_size = min(KM_NORTH_MM, 0.5 * n_box)
    half = 0.5 * (n_size + 0.75 * max(2.12, 0.42 * n_size))
    north_its = north_items(ncx + half * _km_m.sin(a_n), ncy - half * _km_m.cos(a_n), ang_rad=a_n, size_mm=n_size,
                            colour=hue("ANN", "ink"))
    north_box = (w_mm - n_box, h_mm - n_box, w_mm, h_mm)
    st_segs = []
    for it in st_items:
        if it[0] == "line":
            P = [T(p) for p in it[1]]
            st_segs += list(zip(P, P[1:]))
    cut_items = []
    marks = km_cut_marks([c for _, c in cut_l], den, frame=frame, T=T, box_mm=(w_mm, h_mm), page=pg, log=log,
                         per_cut=True, obstacles=[north_box], segs=st_segs)
    nm_fn = globals().get("level_name")
    for (cid, c), its in zip(cut_l, marks):
        try:
            name = nm_fn(cid) if callable(nm_fn) else cid
        except Exception:
            name = cid
        name = (u"%s" % name).split("-")[0]              # a crossing row (S5-2) is labelled by its cut (S5)
        if not its:
            log.append(u"WARNING %s keymap cut %s too short inside the frame: not drawn" % (pg, cid))
        elif name not in c[2][0] and name not in c[2][1]:   # end names that do not say the id: the id too
            a, b = c[0], c[1]
            L0 = _km_m.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
            nx, ny = -(b[1] - a[1]) / L0, (b[0] - a[0]) / L0
            q = ((a[0] + b[0]) / 2.0 + nx * KM_CUT["text_mm"] * 1.2 / s, (a[1] + b[1]) / 2.0 + ny * KM_CUT["text_mm"]
                 * 1.2 / s)
            its.append(("text", name, q, KM_CUT["text_mm"], KM_CUT["colour"], True, "MC"))
        cut_items += its
    for cid, w in wins:
        cut_items.append(("line", list(w) + [w[0]], KM_ZOOM["colour"], KM_ZOOM["lw"], None, 1.0))
        x0, y0, x1, y1 = _bm_bb([T(p) for p in w])
        cut_items.append(("text", cid, Tinv((x0 + KM_CUT["text_mm"] * 0.9, y1 + KM_CUT["text_mm"] * 0.8)),
                          KM_CUT["text_mm"], KM_CUT["colour"], True, "MC"))
    fmw = globals().get("fm_width")
    pt_of = lambda mm: mm / 0.352778
    segs, boxes, label_boxes, labels = [], [], [], []
    for it in cut_items + st_items:
        if it[0] == "line":
            P = [T(p) for p in it[1]]
            segs += list(zip(P, P[1:]))
    for it in cut_items:
        if it[0] == "text":
            x, y = T(it[2])
            w = fmw(it[1], pt_of(it[3]), bold=it[5]) if callable(fmw) else 0.6 * it[3] * len(it[1])
            b = (x - w / 2.0, y - it[3] / 2.0, x + w / 2.0, y + it[3] / 2.0)
            boxes.append(b)
            label_boxes.append((it[1], b))
            labels.append(dict(string=it[1], kind="cut", anchor=(x, y), box=b, size_mm=it[3], colour=it[4],
                               bold=it[5]))
    boxes.append(north_box)                              # round 9: names keep clear of the north box
    heading_items, heading_box = [], None
    if heading:
        hs = KM_HEAD["size_mm"]
        yh = h_mm + KM_HEAD["gap_mm"] + 0.5 * hs
        heading_items = [("text", u"%s" % heading, (0.0, yh), hs, KM_HEAD["colour"], True, "ML")]
        hw = fmw(u"%s" % heading, pt_of(hs), bold=True) if callable(fmw) else 0.6 * hs * len(heading)
        heading_box = (0.0, yh - 0.5 * hs, hw, yh + 0.5 * hs)
    nr = km_street_names(D, T, boxes, vb=vb, frame_mm=(w_mm, h_mm), segs=segs, Tinv=Tinv, names=names,
                         extra_names=extra_names, page=pg, log=log)   # masterplan v45: names= passed (None = as before)
    labels += nr["labels"]
    label_boxes += nr["label_boxes"]
    fill = min(1.0, (cw * s) * (ch * s) / max(1e-9, (w_mm - 2.0 * pad) * (h_mm - 2.0 * pad)))
    rot_out = round(phi, 1)
    log.append(u"keymap %s 1:%.0f axes=%.1f frame=%.1fx%.1f fill=%.2f cuts=%s"
               % (pg, den, rot_out, w_mm, h_mm, fill, u",".join(cid for cid, _ in cut_l) or u"-"))
    if log is not KM_LOG:
        KM_LOG.append(log[-1])
    frame_mm = [(0.0, 0.0), (w_mm, 0.0), (w_mm, h_mm), (0.0, h_mm)]
    frame_items = [("fill", [frame_mm], KM_PAPER, 1.0, True),
                   ("line", frame_mm + [frame_mm[0]], KM_FRAME["colour"], KM_FRAME["lw"], None, 1.0)]
    KM_STUDY_LOG[page] = (len(study), 1 if study else 0)
    km = dict(base=base, study=st_items, cuts=cut_items, names=nr["items"],
              items=list(base) + st_items + cut_items + nr["items"], box=(vb[0], vb[1], vb[2], vb[3]),
              scale_den=den, T=T, Tinv=Tinv, drawn=drawn, missing=missing, label_boxes=label_boxes, labels=labels,
              w_mm=w_mm, h_mm=h_mm, study_rings=study, study_ring=study, study_closed=1 if study else 0,
              rotation_deg=rot_out, rotation=rot_out, north_deg=rot_out, fill=fill, frame=frame,
              frame_items=frame_items, north=north_its, north_box=north_box, heading_items=heading_items,
              heading_box=heading_box, looks=dict(looks or {}), zoom_ids=[cid for cid, _ in wins],
              cut_ids=[cid for cid, _ in cut_l], page=page)
    km["cuts_all"] = list(km["cut_ids"])
    km["classes"] = sorted(set(getattr(it, "cls", None) for it in base
                               if getattr(it, "ctx", None) in ("a", "d", "e", "f", "g") and getattr(it, "cls", None)))
    km["roads"] = sum(1 for it in base if getattr(it, "ctx", None) == "a" and it[0] == "line")
    km_log(page, km, log)
    return km


def km_draw_to(km, X, fill_fn, line_fn, text_fn, **kw):
    """round 6: draws a km_keymap on a board / page (km_draw: paper, base, water, study line whole and unclipped, red
    cuts, names, frame line, north arrow); X(q) key-map mm -> page point"""
    return km_draw(km, X, fill_fn, line_fn, text_fn, **kw)


def km_export_items(km, page=None, item_id=None, priority=5):
    """round 6: a km_keymap as booklet items (km_items: drawing, labels, keymap item)"""
    return km_items(km, page=page, item_id=item_id, priority=priority)


def km_log(page, km=None, log=None):
    """`keymap <page> module cuts=<ids> study_closed=<1|0> parts=<n>` (the G6-5 done-when line; study_closed=1 =
    every study ring drawn whole and closed). A page with no study data logs study_closed=0 with a WARNING."""
    n, closed = KM_STUDY_LOG.get(page, (0, 0))
    ids = u",".join((km or {}).get("cut_ids") or []) or u"-"
    ln = u"keymap %s module cuts=%s study_closed=%d parts=%d" % (page, ids, closed, n)
    lg = log if log is not None else KM_LOG
    lg.append(ln)
    nr_ = int((km or {}).get("roads") or 0)              # round 9 (S4, G9-5 done-when): the roads line
    lg.append(u"keymap %s roads n=%d cuts %s" % (page, nr_, ids))
    if km is not None and nr_ == 0:
        lg.append(u"WARNING %s keymap roads n=0: no street drawn (basemap.json layers streets_in / streets_out)" % page)
    if not closed:
        lg.append(u"WARNING %s keymap: no study outline (no basemap study layer and no recorded copy)" % page)
    if lg is not KM_LOG:
        KM_LOG.append(ln)
    return ln


# ---- round 9 (S4, 11 Nov 2026; BRIEF G9-5 d, PLAN.md §spec S4): THE key-map legend, one function for every page ----
def km_legend(kind_set, cuts=True, level=True, level_text=None, words=None):
    """the one key-map legend: the same rows in the same order on every page: study area (the closed violet
    dash-dot) · cut line + open triangle = the view direction (when the key map has cuts) · level, m above sea
    (level=False: none; level_text: the page's own words for it) · then only the base classes this key map shows,
    in the quiet tones it draws them: building fabric classes, woods, fields, grass and open ground, street, the
    stream. kind_set = a km_keymap dict (its "classes" and "cut_ids") or a set of base classes; cuts = the cut labels,
    or True / False. Returns [(swatch, text)] for Ix.legend; every swatch carries w_mm 4 and h_mm 2.4 (KM_LEG), a
    "group" (its legend heading) and, for base classes, its hue table cat / rank. Texts are set at KM_LEG pt 5."""
    if isinstance(kind_set, dict):
        ks = set(kind_set.get("classes") or ())
        if cuts is True:
            cuts = list(kind_set.get("cut_ids") or ())
    else:
        ks = set(kind_set or ())
    N = globals().get("NAMES")
    stream_w = ((N.get("places") or {}).get("stream") if isinstance(N, dict) else None) or u"Selinos stream"
    W = dict(study=globals().get("R28_STUDY_NAME") or u"Study area",
             cut=u"cut line · the triangle looks the way the section is drawn",
             level=level_text or u"level, m above sea", trees=u"Woods", fields=u"Fields",
             open=u"Grass and open ground", street=u"Street", stream=stream_w)
    W.update(FAB_WORDS)
    W.update(words or {})
    paper = BM_KEY["paper"]
    sz = dict(w_mm=KM_LEG["w_mm"], h_mm=KM_LEG["h_mm"])
    pt_ = lambda mm: round(mm / 0.352778, 3)
    q = lambda h: _bm_mix(h, paper, BM_CTX_QUIET)
    st = globals().get("R28_STUDY_LINE") or BM_STUDY_LINE
    rows = [(dict(sz, kind="dash", colour=st["colour"], width_pt=pt_(st["width_mm"]),
                  dash_pt=[pt_(v) for v in st["dash_mm"]], group=u"annotations"), W["study"])]
    if cuts:
        rows.append((dict(sz, kind="line", colour=KM_CUT["colour"], width_pt=pt_(KM_CUT["lw"]), mark="triangle",
                          group=u"annotations"), W["cut"]))
    if level:
        rows.append((dict(sz, kind="line", colour=hue("ANN", "ink"), group=u"annotations"), W["level"]))
    for c in FAB_CLASSES:
        if c in ks:
            rows.append((dict(sz, kind="fill", colour=_bm_mix(fab_hex(c), paper, HUE_KEY["fabric_mix"]), cat="FAB",
                              rank=FAB_RANK[c], group=HUE_NAMES["FAB"]), W[c]))
    if "trees" in ks:
        rows.append((dict(sz, kind="fill", colour=q(LC_HEX["trees"]), cat="LC", rank=1, group=HUE_NAMES["LC"]),
                     W["trees"]))
    if ks & set(("farmland", "orchard")):
        rows.append((dict(sz, kind="fill", colour=q(LC_HEX["farmland"]), cat="LC", rank=4, group=HUE_NAMES["LC"]),
                     W["fields"]))
    if ks & set(("grass", "shrub", "park")):
        rows.append((dict(sz, kind="fill", colour=q(LC_HEX["grass"]), cat="LC", rank=3, group=HUE_NAMES["LC"]),
                     W["open"]))
    if ks & set(("main", "secondary", "lane", "area", "path")):
        rows.append((dict(sz, kind="line", colour=q(str_hex("main")), width_pt=pt_(BM_STR_W_KEY["main"]), cat="STR",
                          rank=1, group=HUE_NAMES["STR"]), W["street"]))
    if "stream" in ks:
        rows.append((dict(sz, kind="fill", colour=bm_key_col("water"), cat="WAT", rank=1, group=HUE_NAMES["WAT"]),
                     W["stream"]))
    return rows


def km_legend_export(ix, km, page=None, item_id=None, level=True, level_text=None, words=None, group=None):
    """round 9 (S4): the key map's legend as one Ix legend item "<keymap id>_legend" (the R9_FRAMES legend id, e.g.
    sb_sec_keymap_p04_legend), its texts role "legend" at KM_LEG pt; item_id = the key map's id (as km_export_items
    got it). Logs `legend <page> hues=table r9`. Returns the legend id."""
    pg = page if page is not None else km.get("page")
    did = item_id or (u"keymap_%s" % (pg or u"key"))
    ents = []
    for sw, t in km_legend(km, True, level, level_text, words):
        tid = ix.text(pg, t, "legend", size_pt=KM_LEG["pt"], group=group or did)
        if tid is not None:
            ents.append((sw, tid))
    lid = ix.legend(pg, did, ents, id=u"%s_legend" % did, group=group or did)
    hue_log(pg)
    return lid

# ---- M1 (revision 30 Oct 2026, H-A): ONE booklet grid and ONE set of type styles for every page ----------------------
# Page mm, A3 landscape 420 x 297, origin top-left, y DOWN (the booklet's own system). A script that draws y-up calls
# grid_flip(y) / grid_rect_up(r) for its coordinates. Every block of a page (map, section, legend, intro, key map, box)
# is placed by grid cells: a column span (c0, n) and baseline rows, never by hand-tuned mm.
#   columns   12 x 29 mm, gutters 4 mm, margins 14 mm left/right: 14 + 12 x 29 + 11 x 4 + 14 = 420
#   rows      baseline 4 mm from y = 12 (the top margin); title band 12..25, drawing area 30..273, footer from 276
#   crops     a crop the booklet shows at 1:1 is drawn GRID_W(n) wide (n whole columns), so its own sub-blocks fall on
#             the page grid when the booklet places it on a column line (grid_sub gives that sub-grid inside a crop)
# Type: GRID_TYPE (pt, bold, lead mm, colour role). Intro helper: "*word*" (or "**word**") marks the bold key words.
GRID_PAGE = (420.0, 297.0)
GRID_ML, GRID_MR, GRID_MT, GRID_MB = 14.0, 14.0, 12.0, 12.0
GRID_COLS, GRID_COL, GRID_GUT = 12, 29.0, 4.0
GRID_BASE = 4.0                                   # baseline step, from y = GRID_MT
GRID_TITLE_Y, GRID_RULE_Y = 22.0, 25.0            # title baseline, the rule under the title band
GRID_AREA = (GRID_ML, 30.0, GRID_PAGE[0] - GRID_MR, 273.0)   # where drawings go (x0, y0, x1, y1)
GRID_FOOT_RULE = 276.0
GRID_MIN_PT = 4.0                                 # no text below this size on any page, measured AFTER scaling
                                                  # (round 5 D1, Aras 1 Nov 21:26: 4 pt floor; was 6.0)
# round 5 (S1; PLAN §3 "Fonts and sizes", D1): the STARTING size of every text role the booklet composer sets (pt,
# bold, lead as a multiple of the size, colour role). The composer may step a text down to GRID_MIN_PT, never below.
# Content scripts put these sizes on their exported text items (common/item_export.py takes them from here).
GRID_ROLE_PT = dict(
    title=(16.0, True, 1.15, "ink"),              # the page title
    heading=(7.0, True, 1.25, "ink"),             # a drawing's heading
    intro=(6.0, False, 1.3, "ink"),               # the page intro / a short text block
    caption=(5.0, False, 1.3, "ink2"),            # under a drawing: what, scale
    legend=(5.0, False, 1.3, "ink"),              # legend entries
    list_item=(5.0, False, 1.3, "ink"),           # numbered / bulleted list rows
    note=(5.0, False, 1.3, "ink2"),
    source=(5.0, False, 1.3, "ink2"),
    label=(4.5, False, 1.2, "ink"),               # in-drawing labels (place names, element names)
    badge=(4.5, True, 1.2, "ink"),                # number badges on a drawing
    level_value=(4.5, False, 1.2, "ink"),         # "+43.71" beside a level marker
    pageno=(7.0, True, 1.2, "accent"),            # the page number
)

# colour roles (palette v1.4 core): ink, second ink, accent, rule
GRID_INK = dict(ink="4A3F35", ink2="6B645B", accent="8B3A3F", rule="B0AC9C", paper="FFFFFF")
# style -> (size pt, bold, lead mm, colour role)
GRID_TYPE = dict(
    page_title=(24.0, True, 10.0, "ink"),         # the page's title (booklet header)
    kicker=(8.0, True, 3.6, "accent"),            # the theme line above the title
    intro=(9.5, False, 4.0, "ink"),               # 2-3 lines, key words bold (G4)
    heading=(10.0, True, 4.0, "ink"),             # a drawing's own heading ("Pedestrian flow")
    subheading=(8.0, True, 3.6, "ink2"),
    label=(7.0, False, 3.0, "ink"),               # labels on drawings
    label_small=(6.0, False, 2.6, "ink"),         # the smallest a label may get (crowded maps)
    legend=(7.0, False, 4.0, "ink"),              # legend entries (row pitch = lead)
    legend_title=(7.0, True, 4.0, "ink"),
    caption=(7.5, False, 3.2, "ink2"),            # under a drawing: what, scale
    value=(18.0, True, 7.0, "accent"),            # a box's one headline value (G4)
    note=(7.5, False, 3.2, "ink2"),               # the one line under a value
    pageno=(14.0, True, 6.0, "accent"),
)
GRID_PT = 25.4 / 72.0                             # mm per pt


def grid_role(role):
    """(size_pt, bold, lead_mm_per_pt, hex) of a round 5 text role (GRID_ROLE_PT); unknown roles = 'note'"""
    s, b, ld, c = GRID_ROLE_PT.get(role, GRID_ROLE_PT["note"])
    return s, b, ld, GRID_INK[c]


def _grid_warn(msg):
    """round 5: a grid misfit is a WARNING line + orange message, never a stop (common/warn.py when included)"""
    g_ = globals()
    if "wn_warn" in g_:
        g_["wn_warn"](None, "grid", msg)
    elif "tp_warn" in g_:
        g_["tp_warn"](u"grid: " + msg)
    else:
        print(u"WARNING grid: " + msg)


def grid_style(name):
    """(size_pt, bold, lead_mm, hex) of a type style (GRID_TYPE)"""
    s, b, ld, role = GRID_TYPE[name]
    return s, b, ld, GRID_INK[role]


def grid_w(n):
    """width (mm) of n whole columns with their inner gutters"""
    n = max(1, int(n))
    return n * GRID_COL + (n - 1) * GRID_GUT


def grid_x(c):
    """left edge (mm) of column c (1-based; c = GRID_COLS + 1 gives the right margin line)"""
    return GRID_ML + (c - 1) * (GRID_COL + GRID_GUT)


def grid_x1(c):
    """right edge (mm) of column c"""
    return grid_x(c) + GRID_COL


def grid_span(c0, n):
    """(x, w) of the span of n columns from column c0"""
    if c0 < 1 or c0 + n - 1 > GRID_COLS:              # round 5: a WARNING, the span is kept on the grid
        _grid_warn("span %d+%d is off the %d-column grid: clamped" % (c0, n, GRID_COLS))
        c0 = min(max(1, int(c0)), GRID_COLS)
        n = max(1, min(int(n), GRID_COLS - c0 + 1))
    return grid_x(c0), grid_w(n)


def grid_cols_for(w, lo=1):
    """the fewest whole columns (>= lo) at least w mm wide (GRID_COLS when w is wider than the page)"""
    for n in range(max(1, lo), GRID_COLS + 1):
        if grid_w(n) >= w - 1e-6:
            return n
    return GRID_COLS


def grid_snap_y(y, up=True):
    """y (mm from the top) on the baseline grid: the next line at or below the point (up=True gives the line at or
    above it)"""
    import math as _m
    k = (y - GRID_MT) / GRID_BASE
    k = _m.floor(k + 1e-6) if up else _m.ceil(k - 1e-6)
    return GRID_MT + k * GRID_BASE


def grid_snap_h(h):
    """a height rounded UP to whole baseline steps"""
    import math as _m
    return GRID_BASE * _m.ceil(h / GRID_BASE - 1e-6)


def grid_rows(n):
    """the height of n baseline rows"""
    return n * GRID_BASE


def grid_cell(c0, n, y, h, snap=True):
    """the block rect (x0, y0, x1, y1) of n columns from c0, top y, height h; snap: top on the baseline (next line
    down) and the height to whole steps"""
    x, w = grid_span(c0, n)
    if snap:
        y, h = grid_snap_y(y, up=False), grid_snap_h(h)
    return (x, y, x + w, y + h)


def grid_stack(heights, c0, n, y0=None, gap=GRID_BASE):
    """blocks of the given heights stacked down one column span from y0 (default the drawing area's top), each on the
    baseline: [rect]; a stack that runs past the drawing area is a WARNING (round 5; the composer's layout check
    reports the edge hit too)"""
    y = GRID_AREA[1] if y0 is None else grid_snap_y(y0, up=False)
    out = []
    for h in heights:
        r = grid_cell(c0, n, y, h)
        out.append(r)
        y = r[3] + gap
    if out and out[-1][3] > GRID_AREA[3] + 1e-6:
        _grid_warn("stack runs %.1f mm past the drawing area" % (out[-1][3] - GRID_AREA[3]))
    return out


def grid_row(widths_cols, y, h, c0=1):
    """blocks side by side on one baseline row: widths_cols = [n columns each] from column c0: [rect]"""
    out, c = [], c0
    for n in widths_cols:
        out.append(grid_cell(c, n, y, h))
        c += n
    if c - 1 > GRID_COLS:
        _grid_warn("row needs %d columns, the grid has %d" % (c - 1, GRID_COLS))
    return out


def grid_sub(width_mm, n=None):
    """the sub-grid INSIDE a crop of width_mm (drawn to be shown at 1:1 on the page): [(x0, x1)] of its columns from
    the crop's left edge; n defaults to the whole page columns the width holds"""
    n = n or max(1, int(round((width_mm + GRID_GUT) / (GRID_COL + GRID_GUT))))
    col = (width_mm - (n - 1) * GRID_GUT) / float(n)
    return [(i * (col + GRID_GUT), i * (col + GRID_GUT) + col) for i in range(n)]


def grid_flip(y, page_h=None):
    """a top-down y (mm) as y-up (or back): page_h - y"""
    return (page_h or GRID_PAGE[1]) - y


def grid_rect_up(r, page_h=None):
    """a top-down rect (x0, y0, x1, y1) as a y-up rect (x0, y0, x1, y1) with y0 < y1"""
    H = page_h or GRID_PAGE[1]
    return (r[0], H - r[3], r[2], H - r[1])


def grid_page_counter(n, total=None):
    """the page number, bottom right: the current page only, "17" (round 3, G2 / U20: no "NN/total"; total is
    accepted and ignored so older callers keep working)"""
    return "%d" % int(n)


# ------------------------------------------------------------------------------------------- intro with bold runs
def grid_marked_runs(text):
    """marked text -> runs [(s, bold)]: "*word*" or "**words**" are bold key words, the rest regular. An unpaired
    star is printed as it is."""
    import re as _re
    out = []
    pos = 0
    for m in _re.finditer(r"\*\*(.+?)\*\*|\*(?!\s)([^*]+?)\*", text):
        if m.start() > pos:
            out.append((text[pos:m.start()], False))
        out.append((m.group(1) if m.group(1) is not None else m.group(2), True))
        pos = m.end()
    if pos < len(text):
        out.append((text[pos:], False))
    return [(s, b) for s, b in out if s]


def grid_plain(text):
    """marked text without its marks (for measuring or logging)"""
    return "".join(s for s, _ in grid_marked_runs(text))


def grid_wrap_runs(runs, width_mm, size_pt, measure):
    """runs wrapped to width_mm: lines of [(s, bold, x_offset_mm)]. measure(s, size_pt, bold) -> mm. Words keep their
    own weight; a bold run is never split from its following punctuation."""
    words = []                                    # [word, bold, space_before]
    sp_next = False
    for s, b in runs:
        for ch in s:
            if ch.isspace():
                sp_next = True
            elif words and not sp_next and words[-1][1] == b:
                words[-1][0] += ch
            else:
                words.append([ch, b, bool(words) and sp_next])
                sp_next = False
    lines, cur, x = [], [], 0.0
    for w, b, sp in words:
        gap = measure(" ", size_pt, False) if (sp and cur) else 0.0
        ww = measure(w, size_pt, b)
        if cur and x + gap + ww > width_mm + 1e-6 and sp:
            lines.append(cur)
            cur, x, gap = [], 0.0, 0.0
        if cur and not sp:                       # glued (e.g. "word," after a bold run): no space
            gap = 0.0
        cur.append((w, b, x + gap))
        x += gap + ww
    if cur:
        lines.append(cur)
    out = []                                      # merge neighbouring words of one weight into one run
    for ln in lines:
        m = []
        for w, b, xo in ln:
            if m and m[-1][1] == b:
                m[-1] = (m[-1][0] + (" " if xo > m[-1][3] + 1e-6 else "") + w, b, m[-1][2], xo + measure(w, size_pt, b))
            else:
                m.append((w, b, xo, xo + measure(w, size_pt, b)))
        out.append([(s, b, xo) for s, b, xo, _ in m])
    return out


def grid_intro(text, width_mm, measure, max_lines=3, style="intro", min_pt=8.0, log=None):
    """the page intro (G4: 2-3 lines, key words bold): marked text -> (lines, size_pt, lead_mm, hex). lines =
    [[(s, bold, x_offset_mm)]]. The size steps down by 0.5 pt (not below min_pt) until it fits max_lines; text that
    still does not fit keeps its lines and a WARNING goes to log (shorten it: the rule is 3 lines)."""
    size, _, lead, col = grid_style(style)
    runs = grid_marked_runs(text)
    s = size
    while True:
        lines = grid_wrap_runs(runs, width_mm, s, measure)
        if len(lines) <= max_lines or s - 0.5 < min_pt - 1e-6:
            break
        s -= 0.5
    if len(lines) > max_lines and log is not None:
        log.append(u"WARNING: intro longer than %d lines at %.1f pt (%d lines): %s" % (
            max_lines, s, len(lines), grid_plain(text)[:60]))
    return lines, s, lead * s / size, col


def grid_text_runs(lines, x, y, lead, y_down=True):
    """intro lines placed: [(s, x_mm, baseline_y_mm, bold)] from the first baseline (x, y); y_down=False for y-up
    pages (lines go to smaller y)"""
    out = []
    for i, ln in enumerate(lines):
        yy = y + i * lead if y_down else y - i * lead
        for s, b, xo in ln:
            out.append((s, x + xo, yy, b))
    return out
# ---- M11 (revision 30 Oct 2026, H-A): the building renderer, plan / axonometric / section ---------------------------
# G7 "buildings look like buildings": plan = the footprint outline + a roof reading (ridge and hips, or fall-line
# hatch), never loose stripes; axonometric = light volumes with roofs (idea R09); section = profiles with their real
# heights in m, roofs and openings. Also the merge that fixes the fake parcel division lines AT THE SOURCE (bld_merge,
# called by the site board's build_site and by basemap_export): pieces of one footprint that share an edge become ONE
# outline, so no survey tick, party-wall split or Voronoi cut is ever drawn as a line.
# Geometry: survey m in, items out in the basemap item format (common/basemap.py head):
#   ("fill", rings, hex, alpha, nonzero)   ("line", pts, hex, width_mm, dash_mm, alpha)
#   ("text", s, (x, y), size_mm, hex, bold, align)
# plan items are in survey m (draw them with basemap_draw and the map's T); axo items are already projected (the
# caller's proj); section items are in (s, z) m along the cut (the caller's section transform).
# A unit (building) is either a site board unit (parts, holes, h, floors) or a basemap building (rings, np, h, floors).
# Roof form: the survey records no roof shapes, so the plan and axo read every pitched building as a hipped tile roof
# at BLD_PITCH (the common Bergama roof; a drawing convention, never printed as data); a unit flagged roof="flat" (or
# with h >= BLD_FLAT_H) is drawn flat with a parapet.
BLD_PITCH = 30.0                    # degrees, hipped tile roofs (drawing convention)
BLD_FLAT_H = 1e9                    # m: units at or above this height drawn flat (off: no survey of roof forms)
BLD_STOREY = 3.0                    # m per storey where a unit gives no floor count
BLD_COL = dict(fill="ECE9E3", edge="7D756C", roof="A39A90", her_fill="EEDCDB", her_edge="AF7474",
               wall_lit="F7F5F1", wall_shade="DCD8D1", roof_lit="EAE5DE", roof_shade="CFC8BE", axo_line="7D756C",
               sec_fill="EEEBE6", sec_cut="2C2219", sec_line="7D756C", opening="FFFFFF", glass="9FB3BA",
               text="4A3F35")
BLD_LW = dict(block=0.18, roof=0.07, hatch=0.05, axo=0.08, sec_cut=0.30, sec_line=0.10, glass=0.08)
BLD_MIN_ROOF_MM = 1.6               # a roof mark only where the building is at least this wide on the page
BLD_HIP_MAX_W = 12.0                # m: axo hipped roofs take at most this width's rise; wider parts get a flat top
                                    # in the middle (drawing rule, round 4 S2: merged blocks never one giant roof)
BLD_EAVE_MIN_M = 2.0                # m: axo eaves at least this far above a footprint's highest corner (drawing rule)


# ------------------------------------------------------------------------------------------- small geometry
def _bld_area(P):
    n = len(P)
    return 0.5 * sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n))


def _bld_pip(x, y, P):
    c, n = False, len(P)
    j = n - 1
    for i in range(n):
        xi, yi, xj, yj = P[i][0], P[i][1], P[j][0], P[j][1]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-12) + xi:
            c = not c
        j = i
    return c


def _bld_bb(P):
    xs, ys = [p[0] for p in P], [p[1] for p in P]
    return min(xs), min(ys), max(xs), max(ys)


def _bld_inner(P):
    """a point strictly inside polygon P (its centroid when inside, else the middle of the first span of a scan
    line through it)"""
    A = _bld_area(P)
    n = len(P)
    if abs(A) > 1e-9:
        cx = sum((P[i][0] + P[(i + 1) % n][0]) * (P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1])
                 for i in range(n)) / (6.0 * A)
        cy = sum((P[i][1] + P[(i + 1) % n][1]) * (P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1])
                 for i in range(n)) / (6.0 * A)
        if _bld_pip(cx, cy, P):
            return cx, cy
    else:
        cy = sum(p[1] for p in P) / float(n)
    b = _bld_bb(P)
    for f in (0.5, 0.37, 0.63, 0.25, 0.75, 0.1, 0.9):
        y = b[1] + (b[3] - b[1]) * f
        xs = []
        for i in range(n):
            a, c = P[i], P[(i + 1) % n]
            if (a[1] > y) != (c[1] > y):
                xs.append(a[0] + (y - a[1]) * (c[0] - a[0]) / (c[1] - a[1]))
        xs.sort()
        if len(xs) >= 2 and xs[1] - xs[0] > 1e-6:
            return (xs[0] + xs[1]) / 2.0, y
    return P[0][0], P[0][1]


def _bld_unit(u):
    """(outlines, holes) of a site board unit or a basemap building"""
    if "parts" in u:
        return list(u["parts"]), list(u.get("holes") or [])
    R = u.get("rings") or []
    k = u.get("np", len(R))
    return list(R[:k]), list(R[k:])


def _bld_her(u):
    """a heritage building (basemap flag her, or a site board unit of fabric monument / sacred)"""
    return bool(u.get("her")) or u.get("fabric") in ("monument", "sacred")


def _bld_h(u):
    h = u.get("h")
    if h:
        return float(h)
    f = u.get("floors") or 1
    return BLD_STOREY * f


# ------------------------------------------------------------------------------------------- merge (G7 at the source)
def bld_merge(rings, holes=(), tol=0.03):
    """the outlines of pieces merged where they share an edge (also along part of an edge: T-junctions are split
    first), by cancelling every edge two pieces share: [(outline ccw, [holes cw])]. tol (m): points this close are
    one point. Pieces that only overlap (no shared edge) stay as they are."""
    import math as _m
    pts, grid = [], {}

    def vid(p):
        kx, ky = int(_m.floor(p[0] / tol)), int(_m.floor(p[1] / tol))
        for i in (kx - 1, kx, kx + 1):
            for j in (ky - 1, ky, ky + 1):
                for k in grid.get((i, j), ()):
                    q = pts[k]
                    if abs(q[0] - p[0]) <= tol and abs(q[1] - p[1]) <= tol:
                        return k
        pts.append((float(p[0]), float(p[1])))
        grid.setdefault((kx, ky), []).append(len(pts) - 1)
        return len(pts) - 1
    loops = []
    for R in rings:
        if len(R) >= 3:
            loops.append(list(R) if _bld_area(R) > 0 else list(R)[::-1])
    for H in holes:
        if len(H) >= 3:
            loops.append(list(H) if _bld_area(H) < 0 else list(H)[::-1])
    edges = []
    for R in loops:
        ids = [vid(p) for p in R]
        ids = [k for i, k in enumerate(ids) if k != ids[i - 1]] if len(ids) > 1 else ids
        for i in range(len(ids)):
            a, b = ids[i], ids[(i + 1) % len(ids)]
            if a != b:
                edges.append((a, b))
    C = 5.0                                              # T-junctions: points lying on another piece's edge
    vg = {}
    for k, p in enumerate(pts):
        vg.setdefault((int(_m.floor(p[0] / C)), int(_m.floor(p[1] / C))), []).append(k)
    cnt = {}
    for a, b in edges:
        pa, pb = pts[a], pts[b]
        dx, dy = pb[0] - pa[0], pb[1] - pa[1]
        L2 = dx * dx + dy * dy
        cand = []
        if L2 > (2.0 * tol) ** 2:
            Ln = _m.sqrt(L2)
            for i in range(int(_m.floor((min(pa[0], pb[0]) - tol) / C)), int(_m.floor((max(pa[0], pb[0]) + tol) / C)) + 1):
                for j in range(int(_m.floor((min(pa[1], pb[1]) - tol) / C)),
                               int(_m.floor((max(pa[1], pb[1]) + tol) / C)) + 1):
                    for k in vg.get((i, j), ()):
                        if k == a or k == b:
                            continue
                        p = pts[k]
                        t = ((p[0] - pa[0]) * dx + (p[1] - pa[1]) * dy) / L2
                        if t <= 1e-6 or t >= 1.0 - 1e-6:
                            continue
                        if abs((p[0] - pa[0]) * dy - (p[1] - pa[1]) * dx) / Ln <= tol:
                            cand.append((t, k))
        seq = [a] + [k for _, k in sorted(cand)] + [b]
        for s0, s1 in zip(seq, seq[1:]):
            if s0 != s1:
                cnt[(s0, s1)] = cnt.get((s0, s1), 0) + 1
    out = {}
    keep = [e for e, c in cnt.items() if c > cnt.get((e[1], e[0]), 0)]
    for a, b in keep:
        out.setdefault(a, []).append(b)
    used, res_loops = set(), []
    for a0, b0 in keep:
        if (a0, b0) in used:
            continue
        used.add((a0, b0))
        ring, prev, cur, ok = [a0], a0, b0, False
        for _ in range(len(keep) + 1):
            if cur == a0:
                ok = True
                break
            ring.append(cur)
            nxt = [n for n in out.get(cur, ()) if (cur, n) not in used]
            if not nxt:
                break
            if len(nxt) > 1:                             # a pinch point: the sharpest right turn keeps rings simple
                ix, iy = pts[cur][0] - pts[prev][0], pts[cur][1] - pts[prev][1]
                nxt.sort(key=lambda n: _m.atan2(ix * (pts[n][1] - pts[cur][1]) - iy * (pts[n][0] - pts[cur][0]),
                                                ix * (pts[n][0] - pts[cur][0]) + iy * (pts[n][1] - pts[cur][1])))
            used.add((cur, nxt[0]))
            prev, cur = cur, nxt[0]
        if ok and len(ring) >= 3:
            res_loops.append([pts[k] for k in ring])
    clean = []
    for R in res_loops:                                  # straight-through points go
        changed = True
        while changed and len(R) > 3:
            changed = False
            for i in range(len(R)):
                p, q, r = R[i - 1], R[i], R[(i + 1) % len(R)]
                dx, dy = r[0] - p[0], r[1] - p[1]
                L = _m.hypot(dx, dy)
                if L < 1e-9:
                    continue
                if abs((q[0] - p[0]) * dy - (q[1] - p[1]) * dx) / L <= tol * 0.5 and \
                        (q[0] - p[0]) * dx + (q[1] - p[1]) * dy > 0 and (r[0] - q[0]) * dx + (r[1] - q[1]) * dy > 0:
                    del R[i]
                    changed = True
                    break
        A = _bld_area(R)
        if abs(A) >= 0.05:
            clean.append((A, R))
    outs = [[A, R, []] for A, R in clean if A > 0]
    outs.sort(key=lambda o: o[0])
    for A, R in clean:
        if A < 0:
            x, y = _bld_inner(R[::-1])
            for o in outs:                               # the smallest outline holding it
                if _bld_pip(x, y, o[1]):
                    o[2].append(R)
                    break
    return [(R, H) for _, R, H in outs]


def bld_merge_unit(parts, holes=(), tol=0.03):
    """(parts, holes) of ONE building with its pieces merged into one outline per connected piece (the survey's
    party-wall ticks, extended across the face, are not building edges). The input comes back unchanged when the
    merge would change the area by more than 1 % (a piece overlapping another)."""
    A0 = sum(abs(_bld_area(P)) for P in parts) - sum(abs(_bld_area(H)) for H in holes)
    if len(parts) < 2 and not holes:
        return list(parts), list(holes)
    try:
        res = bld_merge(parts, holes, tol)
    except Exception:
        return list(parts), list(holes)
    A1 = sum(_bld_area(o) + sum(_bld_area(h) for h in hs) for o, hs in res)
    if not res or abs(A1 - A0) > 0.01 * max(A0, 1.0):
        return list(parts), list(holes)
    return [o for o, _ in res], [h for _, hs in res for h in hs]


def bld_blocks(units, tol=0.03):
    """the blocks: buildings that share a wall merged into ONE outline (the plan's outline layer; no party walls
    drawn as lines): [dict(outer, holes, units=[index], h=max height m)]. A block whose merged area exceeds its
    buildings' (a failed merge) falls back to its buildings' own outlines."""
    rings, holes = [], []
    for u in units:
        P_, H_ = _bld_unit(u)
        rings += P_
        holes += H_
    res = bld_merge(rings, holes, tol) if rings else []
    cells = {}
    C = 40.0
    for bi, (o, hs) in enumerate(res):
        b = _bld_bb(o)
        for i in range(int(b[0] // C), int(b[2] // C) + 1):
            for j in range(int(b[1] // C), int(b[3] // C) + 1):
                cells.setdefault((i, j), []).append(bi)
    members = {}
    lone = []
    for i, u in enumerate(units):
        P_, _ = _bld_unit(u)
        if not P_:
            continue
        P0 = max(P_, key=lambda P: abs(_bld_area(P)))
        x, y = _bld_inner(P0 if _bld_area(P0) > 0 else P0[::-1])
        hit = None
        for bi in sorted(cells.get((int(x // C), int(y // C)), ()), key=lambda k: _bld_area(res[k][0])):
            if _bld_pip(x, y, res[bi][0]):
                hit = bi
                break
        if hit is None:
            lone.append(i)
        else:
            members.setdefault(hit, []).append(i)
    out = []
    for bi, idx in members.items():
        o, hs = res[bi]
        A = _bld_area(o) + sum(_bld_area(h) for h in hs)
        A_u = sum(sum(abs(_bld_area(P)) for P in _bld_unit(units[i])[0]) -
                  sum(abs(_bld_area(H)) for H in _bld_unit(units[i])[1]) for i in idx)
        if A > 1.02 * A_u + 1.0:
            lone += idx
            continue
        out.append(dict(outer=o, holes=hs, units=sorted(idx), h=max(_bld_h(units[i]) for i in idx)))
    for i in lone:
        P_, H_ = _bld_unit(units[i])
        for P in P_:
            out.append(dict(outer=P if _bld_area(P) > 0 else P[::-1], holes=[], units=[i], h=_bld_h(units[i])))
        for k, H in enumerate(H_):
            out[-1]["holes"].append(H)
    return out


# ------------------------------------------------------------------------------------------- roof geometry
def bld_rect(P):
    """the minimum-area rectangle round P: (cx, cy, ux, uy, L, W), u along the long side (L >= W)"""
    import math as _m
    pts = sorted(set((round(p[0], 4), round(p[1], 4)) for p in P))
    if len(pts) < 3:
        return None

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    hull = lo[:-1] + hi[:-1]
    best = None
    for i in range(len(hull)):
        a, b = hull[i], hull[(i + 1) % len(hull)]
        L = _m.hypot(b[0] - a[0], b[1] - a[1])
        if L < 1e-9:
            continue
        ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        su = [p[0] * ux + p[1] * uy for p in hull]
        sv = [-p[0] * uy + p[1] * ux for p in hull]
        area = (max(su) - min(su)) * (max(sv) - min(sv))
        if best is None or area < best[0]:
            best = (area, ux, uy, min(su), max(su), min(sv), max(sv))
    if best is None:
        return None
    _, ux, uy, u0, u1, v0, v1 = best
    cu, cv = (u0 + u1) / 2.0, (v0 + v1) / 2.0
    cx, cy = cu * ux - cv * uy, cu * uy + cv * ux
    Lu, Lv = u1 - u0, v1 - v0
    if Lv > Lu:
        ux, uy, Lu, Lv = -uy, ux, Lv, Lu
    return cx, cy, ux, uy, Lu, Lv


def _bld_clip_seg(a, b, P):
    """the pieces of segment a-b inside polygon P"""
    ts = [0.0, 1.0]
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = len(P)
    for i in range(n):
        p, q = P[i], P[(i + 1) % n]
        ex, ey = q[0] - p[0], q[1] - p[1]
        den = dx * ey - dy * ex
        if abs(den) < 1e-12:
            continue
        t = ((p[0] - a[0]) * ey - (p[1] - a[1]) * ex) / den
        s = ((p[0] - a[0]) * dy - (p[1] - a[1]) * dx) / den
        if 0.0 < t < 1.0 and -1e-9 <= s <= 1.0 + 1e-9:
            ts.append(t)
    ts.sort()
    out = []
    for t0, t1 in zip(ts, ts[1:]):
        if t1 - t0 < 1e-6:
            continue
        tm = (t0 + t1) / 2.0
        if _bld_pip(a[0] + dx * tm, a[1] + dy * tm, P):
            out.append([(a[0] + dx * t0, a[1] + dy * t0), (a[0] + dx * t1, a[1] + dy * t1)])
    return out


def bld_roof_lines(P, mode="ridge", spacing=None):
    """the roof reading of one footprint P (survey m): segments [(a, b)] clipped to P. mode "ridge" = ridge + four
    hips of a hipped roof on the footprint's minimum rectangle; "hatch" = the same plus fall lines across the long
    planes every `spacing` m; "flat" = a parapet line inset 0.4 m; "none" = []"""
    if mode == "none":
        return []
    r = bld_rect(P)
    if r is None:
        return []
    cx, cy, ux, uy, L, W = r
    vx, vy = -uy, ux
    out = []
    if mode == "flat":
        k = 0.4
        if W > 2.5 * k:
            Q = [(cx + ux * su * (L / 2 - k) + vx * sv * (W / 2 - k), cy + uy * su * (L / 2 - k) + vy * sv * (W / 2 - k))
                 for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for a, b in zip(Q, Q[1:] + Q[:1]):
                out += _bld_clip_seg(a, b, P)
        return out
    h = (L - W) / 2.0
    e1, e2 = (cx - ux * h, cy - uy * h), (cx + ux * h, cy + uy * h)
    segs = [(e1, e2)] if h > 0.05 else []
    for e, su in ((e1, -1), (e2, 1)):
        for sv in (-1, 1):
            segs.append((e, (cx + ux * su * L / 2 + vx * sv * W / 2, cy + uy * su * L / 2 + vy * sv * W / 2)))
    if mode == "hatch" and spacing and h > spacing:
        k = -h + spacing / 2.0
        while k < h:
            for sv in (-1, 1):
                a = (cx + ux * k, cy + uy * k)
                segs.append((a, (a[0] + vx * sv * W / 2, a[1] + vy * sv * W / 2)))
            k += spacing
    for a, b in segs:
        out += _bld_clip_seg(a, b, P)
    return out


def _bld_roof_mode(u, mode):
    if u.get("roof") == "flat" or _bld_h(u) >= BLD_FLAT_H:
        return "flat"
    return mode


# ------------------------------------------------------------------------------------------- plan
def bld_plan_items(units, blocks=None, scale_den=1000.0, roof="ridge", box=None, fill=None, edge=None,
                   roof_col=None, her_fill=None, her_edge=None, alpha=1.0, outline=True, hatch_mm=1.2, lw=None):
    """G7 plan: buildings as items (survey m): a light fill per building, the roof reading (ridge + hips; roof="hatch"
    adds fall lines every hatch_mm on the page; "none" leaves it out) where the building is at least BLD_MIN_ROOF_MM
    wide at 1:scale_den, and ONE outline per block (blocks: bld_blocks(units), made when not given): no line between
    buildings that share a wall. Heritage units (her=True) in their own tone. box (x0, y0, x1, y1): only what touches
    it. lw: the block outline width in mm (default BLD_LW["block"]; the round 4 muted base uses 0.12)."""
    fill, edge = fill or BLD_COL["fill"], edge or BLD_COL["edge"]
    lw_b = BLD_LW["block"] if lw is None else lw
    roof_col = roof_col or BLD_COL["roof"]
    her_fill, her_edge = her_fill or BLD_COL["her_fill"], her_edge or BLD_COL["her_edge"]
    mpm = scale_den / 1000.0                             # survey m per page mm

    def hit(P):
        if box is None:
            return True
        b = _bld_bb(P)
        return not (b[2] < box[0] or b[0] > box[2] or b[3] < box[1] or b[1] > box[3])
    out, chunk, chunk_h, roofs = [], [], [], []
    for u in units:
        P_, H_ = _bld_unit(u)
        P_ = [P for P in P_ if len(P) >= 3 and hit(P)]
        if not P_:
            continue
        (chunk_h if _bld_her(u) else chunk).extend(P_ + H_)
        if roof != "none":
            mode = _bld_roof_mode(u, roof)
            for P in P_:
                r = bld_rect(P)
                if r is None or r[5] / mpm < BLD_MIN_ROOF_MM:
                    continue
                roofs += bld_roof_lines(P, mode, hatch_mm * mpm)
        if len(chunk) >= 300:
            out.append(("fill", chunk, fill, alpha, True))
            chunk = []
    if chunk:
        out.append(("fill", chunk, fill, alpha, True))
    if chunk_h:
        out.append(("fill", chunk_h, her_fill, alpha, True))
    for a, b in roofs:
        out.append(("line", [a, b], roof_col, BLD_LW["roof"], None, alpha))
    if outline:
        if blocks is None:
            blocks = bld_blocks(units)
        her_idx = set(i for i, u in enumerate(units) if _bld_her(u))
        for bk in blocks:
            o = bk["outer"] if "outer" in bk else bk["rings"][0]
            hs = bk.get("holes") if "outer" in bk else bk["rings"][1:]
            if len(o) < 3 or not hit(o):
                continue
            col = her_edge if bk.get("her") or (bk.get("units") and all(i in her_idx for i in bk["units"])) else edge
            for R in [o] + list(hs or []):
                out.append(("line", list(R) + [R[0]], col, lw_b, None, alpha))
    return out


# ------------------------------------------------------------------------------------------- axonometric
def _bld_mix(a, b, t):
    pa = [int(a[i:i + 2], 16) for i in (0, 2, 4)]
    pb = [int(b[i:i + 2], 16) for i in (0, 2, 4)]
    return "".join("%02X" % int(round(pa[i] + (pb[i] - pa[i]) * t)) for i in range(3))


def bld_axo_items(units, proj, view=(-0.70711, -0.70711), ground=None, pitch=BLD_PITCH, box=None, sun=(-0.6, 0.8),
                  cols=None, lw=None, roofs=True):
    """G7 axonometric (idea R09): light volumes with roofs, as page items. proj(x, y, z) -> (X, Y) page mm (the
    caller's axonometric); view = the horizontal direction from the scene TOWARDS the viewer (survey axes), used for
    which walls show and the drawing order (far first); ground(x, y) -> terrain m (else u["z0"] or 0); sun = the
    horizontal light direction (lit walls and roof planes lighter). Round 4 (S2): ground(x, y) is read at every
    corner (walls follow the slope), eaves = lowest corner + h (>= highest + BLD_EAVE_MIN_M); every pitched part gets
    a hipped roof = the planes of its minimum rectangle clipped to the footprint (pitch of at most BLD_HIP_MAX_W,
    flat top beyond), the walls rise to the roof at gable ends; flat units and parts with a courtyard a flat top."""
    import math as _m
    C = dict(BLD_COL)
    C.update(cols or {})
    lw = lw if lw is not None else BLD_LW["axo"]
    vx, vy = view
    sn = _m.hypot(*sun) or 1.0
    sx, sy = sun[0] / sn, sun[1] / sn
    jobs = []
    for u in units:
        P_, H_ = _bld_unit(u)
        for P in P_:
            if len(P) < 3:
                continue
            if box is not None:
                b = _bld_bb(P)
                if b[2] < box[0] or b[0] > box[2] or b[3] < box[1] or b[1] > box[3]:
                    continue
            P = P if _bld_area(P) > 0 else P[::-1]
            cx, cy = _bld_inner(P)
            jobs.append((cx * vx + cy * vy, u, P, cx, cy))
    jobs.sort(key=lambda j: j[0])                         # far first
    out = []
    t_p = _m.tan(_m.radians(pitch))
    for _, u, P, cx, cy in jobs:
        # round 4 (S2, CHK-4 P12.2): every wall stands on the ground at its own corners (no floating or sunk walls on
        # a slope); the eaves are h above the lowest corner, at least BLD_EAVE_MIN_M above the highest one
        zb = [ground(p[0], p[1]) for p in P] if ground else [float(u.get("z0") or 0.0)] * len(P)
        h = _bld_h(u)
        zt = max(min(zb) + h, max(zb) + BLD_EAVE_MIN_M)
        r = bld_rect(P)
        H_u = _bld_unit(u)[1]
        holes = [H for H in H_u if len(H) >= 3 and _bld_pip(H[0][0], H[0][1], P)]
        # round 4 (S2, CHK-4 P12.2): a hipped roof on EVERY pitched part (was: only where the footprint filled 80 %
        # of its rectangle): the roof planes of its minimum rectangle clipped to the footprint; a part wider than
        # BLD_HIP_MAX_W gets the pitch of that width and a flat top in the middle (a block of several houses never
        # reads as one giant roof); parts with a courtyard keep the flat top
        pitched = roofs and _bld_roof_mode(u, "ridge") != "flat" and r is not None and not holes
        planes = []
        if pitched:
            rcx, rcy, ux, uy, L, W = r
            wx, wy = -uy, ux
            e = min(W / 2.0, BLD_HIP_MAX_W / 2.0)

            def at(su, sv):
                return (rcx + ux * su + wx * sv, rcy + uy * su + wy * sv)
            hl, hw = L / 2.0, W / 2.0
            planes = [([at(-hl, hw), at(hl, hw), at(hl - e, hw - e), at(-hl + e, hw - e)], (wx, wy)),
                      ([at(hl, -hw), at(-hl, -hw), at(-hl + e, -hw + e), at(hl - e, -hw + e)], (-wx, -wy)),
                      ([at(hl, hw), at(hl, -hw), at(hl - e, -hw + e), at(hl - e, hw - e)], (ux, uy)),
                      ([at(-hl, -hw), at(-hl, hw), at(-hl + e, hw - e), at(-hl + e, -hw + e)], (-ux, -uy))]
            if hw - e > 1e-3:
                planes.append(([at(-hl + e, -hw + e), at(hl - e, -hw + e), at(hl - e, hw - e), at(-hl + e, hw - e)],
                               None))

            def zr(x, y, _r=r):
                dx, dy = x - _r[0], y - _r[1]
                su, sv = dx * _r[2] + dy * _r[3], -dx * _r[3] + dy * _r[2]
                d = min(_r[5] / 2.0 - abs(sv), _r[4] / 2.0 - abs(su), e)
                return zt + t_p * max(0.0, d)
        else:
            def zr(x, y):
                return zt
        walls = []
        n = len(P)
        for i in range(n):
            p, q = P[i], P[(i + 1) % n]
            ex, ey = q[0] - p[0], q[1] - p[1]
            L_e = _m.hypot(ex, ey)
            if L_e < 1e-6:
                continue
            nx, ny = ey / L_e, -ex / L_e                 # outward (ccw outline)
            if nx * vx + ny * vy <= 1e-6:
                continue
            lit = nx * sx + ny * sy
            col = _bld_mix(C["wall_shade"], C["wall_lit"], max(0.0, min(1.0, 0.5 + 0.5 * lit)))
            ts = set([0.0, 1.0])                         # the wall top follows the roof (gable ends at notches)
            for pl, _nrm in planes:
                for sa, sb_ in _bld_clip_seg(p, q, pl):
                    for pt in (sa, sb_):
                        ts.add(round(((pt[0] - p[0]) * ex + (pt[1] - p[1]) * ey) / (L_e * L_e), 6))
            top = []
            for t_ in sorted(x_ for x_ in ts if -1e-9 <= x_ <= 1.0 + 1e-9):
                x_, y_ = p[0] + ex * t_, p[1] + ey * t_
                top.append(proj(x_, y_, zr(x_, y_)))
            mx, my = (p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0
            ring = [proj(p[0], p[1], zb[i]), proj(q[0], q[1], zb[(i + 1) % n])] + top[::-1]
            walls.append((mx * vx + my * vy, ring, col))
        walls.sort(key=lambda w: w[0])
        for _, ring, col in walls:
            out.append(("fill", [ring], col, 1.0, True))
            out.append(("line", ring + ring[:1], C["axo_line"], lw, None, 1.0))
        if pitched:
            rp = []
            for pl, nrm in planes:
                piece = _bld_clip_convex(P, pl)
                if len(piece) < 3 or abs(_bld_area(piece)) < 1e-4:
                    continue
                mx = sum(p_[0] for p_ in piece) / len(piece)
                my = sum(p_[1] for p_ in piece) / len(piece)
                if nrm is None:
                    col = C["roof_lit"]
                else:
                    lit = nrm[0] * sx + nrm[1] * sy
                    col = _bld_mix(C["roof_shade"], C["roof_lit"], max(0.0, min(1.0, 0.5 + 0.5 * lit)))
                rp.append((mx * vx + my * vy, [proj(x_, y_, zr(x_, y_)) for x_, y_ in piece], col))
            rp.sort(key=lambda w: w[0])
            for _, ring, col in rp:
                out.append(("fill", [ring], col, 1.0, True))
                out.append(("line", ring + ring[:1], C["axo_line"], lw, None, 1.0))
        else:
            top = [proj(p[0], p[1], zt) for p in P]
            hs = [[proj(p[0], p[1], zt) for p in H] for H in holes]
            out.append(("fill", [top] + hs, C["roof_lit"], 1.0, False))
            out.append(("line", top + top[:1], C["axo_line"], lw, None, 1.0))
    return out


def _bld_clip_convex(P, C_):
    """round 4 (S2): polygon P (any shape) clipped to the convex polygon C_ (Sutherland-Hodgman, either turn of C_)"""
    s_ = _bld_area(C_)
    sgn = 1.0 if s_ > 0 else -1.0
    out = list(P)
    m = len(C_)
    for i in range(m):
        a, b = C_[i], C_[(i + 1) % m]
        if not out:
            break

        def side(p):
            return sgn * ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]))
        inp, out = out, []
        for j in range(len(inp)):
            p, q = inp[j - 1], inp[j]
            sp, sq = side(p), side(q)
            if sq >= 0:
                if sp < 0:
                    t = sp / (sp - sq)
                    out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
                out.append(q)
            elif sp >= 0:
                t = sp / (sp - sq)
                out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


# ------------------------------------------------------------------------------------------- section
def bld_section_profile(s0, s1, z0, h, floors=None, roof="gable", pitch=BLD_PITCH, depth_w=None, wall=0.3,
                        openings=True, label=False, label_mm=2.2, cols=None, lw=None, label_gap_m=1.5):
    """G7 section: ONE building cut between s0 and s1 (m along the section), ground z0 and eaves height h (m), as
    items in (s, z) m: the profile (light fill), the cut walls and floor slabs in ink with a window opening per floor
    in each cut wall (sill 0.90 m, head 2.10 m above the floor where the storey allows), the roof cut: "gable" (cut
    across the ridge: apex in the middle), "hip" (cut along the ridge: slopes of depth_w / 2 at both ends), "flat"
    (a 0.60 m parapet). label=True writes the real height "9.60 m" centred label_gap_m over the roof top (2
    decimals; run it through M2 lp_place when buildings stand close)."""
    import math as _m
    C = dict(BLD_COL)
    C.update(cols or {})
    lw = lw or BLD_LW
    if s1 < s0:
        s0, s1 = s1, s0
    w = s1 - s0
    if w <= 2.0 * wall or h <= 0.5:
        return []
    zt = z0 + h
    t = _m.tan(_m.radians(pitch))
    if roof == "flat":
        top = [(s1, zt), (s1, zt + 0.6), (s1 - wall, zt + 0.6), (s1 - wall, zt), (s0 + wall, zt), (s0 + wall, zt + 0.6),
               (s0, zt + 0.6), (s0, zt)]
        apex = zt + 0.6
    elif roof == "hip":
        run = min(w / 2.0, (depth_w or w) / 2.0)
        rise = t * run
        top = [(s1, zt), (s1 - run, zt + rise), (s0 + run, zt + rise), (s0, zt)]
        apex = zt + rise
    else:
        rise = t * w / 2.0
        top = [(s1, zt), ((s0 + s1) / 2.0, zt + rise), (s0, zt)]
        apex = zt + rise
    prof = [(s0, z0), (s1, z0)] + top
    out = [("fill", [prof], C["sec_fill"], 1.0, True)]
    nf = int(floors) if floors else max(1, int(round(h / BLD_STOREY)))
    st = h / float(nf)
    for k in range(1, nf + 1):                           # floor slabs (the top one under the roof)
        z = z0 + k * st
        out.append(("fill", [[(s0, z - 0.25), (s1, z - 0.25), (s1, z), (s0, z)]], C["sec_cut"], 1.0, True))
    for sa in (s0, s1 - wall):                           # cut walls, each storey with its window opening
        for k in range(nf):
            zf = z0 + k * st
            if openings and st >= 2.4:
                for za, zb in ((zf, zf + 0.9), (zf + 2.1, zf + st)):
                    if zb - za > 1e-3:
                        out.append(("fill", [[(sa, za), (sa + wall, za), (sa + wall, zb), (sa, zb)]], C["sec_cut"], 1.0,
                                    True))
                out.append(("line", [(sa + wall / 2.0, zf + 0.9), (sa + wall / 2.0, zf + 2.1)], C["glass"],
                            lw["glass"], None, 1.0))
            else:
                out.append(("fill", [[(sa, zf), (sa + wall, zf), (sa + wall, zf + st), (sa, zf + st)]], C["sec_cut"],
                            1.0, True))
    out.append(("line", list(top), C["sec_cut"], lw["sec_cut"], None, 1.0))
    out.append(("line", [(s0, z0), (s0, zt)], C["sec_line"], lw["sec_line"], None, 1.0))
    out.append(("line", [(s1, z0), (s1, zt)], C["sec_line"], lw["sec_line"], None, 1.0))
    if label:
        out.append(("text", u"{:.2f} m".format(h), ((s0 + s1) / 2.0, apex + label_gap_m), label_mm, C["text"], False,
                    "MC"))
    return out


def bld_section_items(a, b, units, ground=None, pitch=BLD_PITCH, label=False, openings=True, cols=None):
    """G7 section along the cut a -> b (survey m): every building the cut passes through, as bld_section_profile
    items in (s, z) m (s from a). ground(x, y) -> terrain m (else u["z0"] or 0). The roof is cut "gable" where the
    cut crosses the ridge (within 45 degrees of square to it), else "hip"; flat units flat. Heights are the units'
    own (u["h"], m)."""
    import math as _m
    L = _m.hypot(b[0] - a[0], b[1] - a[1])
    if L < 1e-6:
        return []
    dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    out = []
    for u in units:
        P_, _ = _bld_unit(u)
        for P in P_:
            bb = _bld_bb(P)
            if max(min(a[0], b[0]), bb[0]) > min(max(a[0], b[0]), bb[2]) + 1e-6 or \
                    max(min(a[1], b[1]), bb[1]) > min(max(a[1], b[1]), bb[3]) + 1e-6:
                continue
            ts = []
            n = len(P)
            for i in range(n):
                p, q = P[i], P[(i + 1) % n]
                ex, ey = q[0] - p[0], q[1] - p[1]
                den = dx * ey - dy * ex
                if abs(den) < 1e-12:
                    continue
                t = ((p[0] - a[0]) * ey - (p[1] - a[1]) * ex) / den
                s = ((p[0] - a[0]) * dy - (p[1] - a[1]) * dx) / den
                if -1e-9 <= s < 1.0 - 1e-9:
                    ts.append(t)
            ts.sort()
            r = bld_rect(P)
            across = r is None or abs(dx * r[2] + dy * r[3]) < 0.7071
            mode = _bld_roof_mode(u, "ridge")
            for t0, t1 in zip(ts[0::2], ts[1::2]):
                t0, t1 = max(0.0, t0), min(L, t1)
                if t1 - t0 < 1.0:
                    continue
                mx, my = a[0] + dx * (t0 + t1) / 2.0, a[1] + dy * (t0 + t1) / 2.0
                z0 = ground(mx, my) if ground else float(u.get("z0") or 0.0)
                out += bld_section_profile(t0, t1, z0, _bld_h(u), u.get("floors"),
                                           "flat" if mode == "flat" else ("gable" if across else "hip"), pitch,
                                           r[5] if r else None, openings=openings, label=label, cols=cols)
    return out


# ---------------------------------------------------------------- the board (A0 landscape, one page)
def load_palette(dirs, log):
    for d in dirs:
        for p in (os.path.join(d, "bergama_palette.py"), os.path.join(d, "palette", "bergama_palette.py")):
            if not os.path.isfile(p):
                continue
            try:
                m = _types.ModuleType("bergama_palette")
                exec(compile(open(p, encoding="utf-8").read(), p, "exec"), m.__dict__)
                for k in ("paper", "faint", "structure", "ink2", "ink"):
                    COL[k] = m.CORE.get(k, COL[k])
                for k, a in MP.items():
                    e = m.MASTERPLAN.get(k)
                    if e:
                        MP[k] = (e["light"], e["mid"], e["dark"])
                riv = m.MASTERPLAN.get("river")
                if riv:
                    COL["river"], COL["river_mid"], COL["river_dark"] = riv["light"], riv["mid"], riv["dark"]
                for k in ("aras_alan", "begum_alan", "nil_alan"):
                    COL[k] = m.STUDY_AREA.get(k, {}).get("line", COL[k])
                log.append(u"Palette read from " + p)
                return u"palette {} (version {})".format(os.path.basename(p), getattr(m, "VERSION", "?"))   # 25 Oct: no local path on the sheet
            except Exception as ex:
                log.append(u"WARNING: palette file {} not read ({}); embedded v1.4 colours used".format(p, ex))
    return u"embedded palette v1.4 colours"

DATA_DIR = os.path.join(("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama")), "Data")   # 25 Oct: every data file here

# v20 (round 6, Q9): the sketch engine and data/SKETCH_SRC.py are back (restored from f93d84b); the agriculture
# script's p17 plant ladder includes the same SKETCH_SRC read-only.
_SK = []
def sketch_engine():
    if not _SK:
        ns = {"__name__": "pr1_sketches", "_tree_rand": _tree_rand}   # reeds use the trees' random stream
        exec(compile(SKETCH_SRC, "pr1_sketches", "exec"), ns)
        _SK.append(ns)
    return _SK[0]
bergama_data("SKETCH_SRC")

# v17 (round 4 S1 modules): the real font widths, ONE text placer (a collision RAISES), ONE marker, ONE block template
# ---- font_metrics.py (round 4, S1, 1 Nov 2026; G-R4-1, PLAN §4.1): REAL Arial widths and glyph boxes, one source -----
# Every width and text box in the scripts comes from here (the text placer text_place.py, the markers marker.py).
# It reads the same font files the sheets embed (pdf_fonts.py: arial.ttf / arialbd.ttf from the Windows font folder),
# so what is measured is what prints. A missing font RAISES FontMissing: there is no estimate fallback (CHK1_2 F2.1:
# the old Helvetica tables measured bold Ö as 600/1000 against Arial's 778, "walking hubthe busy hub").
# Needs pdf_fonts.py included before it (_pf_path, _pf_tables, _PF_FILES).
#   fm_load(bold=False, italic=False)          the font's tables (read once per run, cached)
#   fm_width(s, pt, bold=False)                -> mm   advance width of s at pt (no kerning: the sheets' PDF
#                                                      writers place glyphs by advance, so this is what prints)
#   fm_box(s, x, y, pt, bold=False, align="L", angle=0, y_down=True) -> (x0, y0, x1, y1) page mm
#                                              the box of s set with its baseline at (x, y): width = the advance
#                                              (or the ink if wider), height = the real ink of its glyphs (accents of
#                                              İ Ö Ü, the tails of ğ g y inside); angle in degrees, counter-clockwise
#                                              as seen on the page; align L / C / R at (x, y); "MC" = (x, y) is
#                                              the middle of the ink (the shape lists' middle-centre text)
#   fm_ink_box(s, pt, bold=True)               -> (x0, y0, x1, y1) mm, the visible glyph box with the pen at (0, 0)
#                                              on the baseline, y UP (for centring a glyph in a marker)
#   fm_asc_desc(pt, bold=False)                -> (ascender, descender) mm of the font (descender negative)
# Units: pt = font size in points (the em); 1 pt = 25.4 / 72 mm (FM_PT).
# Round 5 (S1, P04.7 "bazaar side ? Kale side"): a character the font has no glyph for no longer stops a run where the
# caller checks first:
#   fm_missing(s, bold=False) -> [ch]          the characters of s the font has no glyph for (blanks never count)
#   fm_safe(s, bold=False, sub=u"\u2013") -> (s2, missing)
#                                              s with each missing character replaced by sub ("–", else "-"); the
#                                              booklet composer runs every text through it at load (one WARNING each)
FM_PT = 25.4 / 72.0
_FM_CACHE = {}


class FontMissing(RuntimeError):
    pass


def fm_load(bold=False, italic=False):
    """the font tables for one style, read once per run; raises FontMissing when the font file is not there"""
    st = ("B" if bold else "") + ("I" if italic else "") or "R"
    if st not in _FM_CACHE:
        if "_pf_tables" not in globals():
            raise FontMissing("font_metrics needs common/pdf_fonts.py included before it")
        fn = _PF_FILES[st][0]
        p = _pf_path(fn)
        if not p:
            raise FontMissing("font %s not found (Windows font folder or the user's font folder): text cannot be "
                              "measured, so nothing is placed. Install Arial or copy %s there" % (fn, fn))
        with open(p, "rb") as fh:
            T = _pf_tables(fh.read())
        T["adv_c"], T["ink_c"] = {}, {}
        T["file"] = p
        _FM_CACHE[st] = T
    return _FM_CACHE[st]


def _fm_glyph(T, ch):
    """(advance, ink box or None) of one character in font units; raises when the font has no glyph for it"""
    a = T["adv_c"].get(ch)
    if a is None:
        g = T["gid"](ord(ch)) if ord(ch) <= 0xFFFF else 0
        if not g and ch not in u" ":
            raise ValueError(u"the font %s has no glyph for %r (U+%04X): use another character" % (
                T["file"], ch, ord(ch)))
        a = T["adv"][min(g, T["nhm"] - 1)]
        T["adv_c"][ch] = a
        T["ink_c"][ch] = T["glyph_box"](g) if g else None
    return a, T["ink_c"][ch]


def fm_width(s, pt, bold=False, italic=False):
    """advance width of s in mm at pt points"""
    T = fm_load(bold, italic)
    u = 0
    for ch in u"%s" % s:
        if ch in u"\r\n":
            continue
        u += _fm_glyph(T, ch)[0]
    return u * pt * FM_PT / float(T["upm"])


def fm_ink_box(s, pt, bold=True, italic=False):
    """the visible glyph box of s in mm, pen at (0, 0) on the baseline, y up: (x0, y0, x1, y1); an all-blank string
    gives its advance with zero height"""
    T = fm_load(bold, italic)
    k = pt * FM_PT / float(T["upm"])
    x, box = 0, None
    for ch in u"%s" % s:
        if ch in u"\r\n":
            continue
        a, b = _fm_glyph(T, ch)
        if b:
            r = (x + b[0], b[1], x + b[2], b[3])
            box = r if box is None else (min(box[0], r[0]), min(box[1], r[1]), max(box[2], r[2]), max(box[3], r[3]))
        x += a
    if box is None:
        return (0.0, 0.0, x * k, 0.0)
    return (box[0] * k, box[1] * k, box[2] * k, box[3] * k)


def fm_asc_desc(pt, bold=False, italic=False):
    """the font's ascender and descender (hhea) in mm at pt; descender is negative"""
    T = fm_load(bold, italic)
    k = pt * FM_PT / float(T["upm"])
    return T["asc"] * k, T["desc"] * k


def fm_box(s, x, y, pt, bold=False, align="L", angle=0.0, y_down=True, italic=False):
    """the page box (x0, y0, x1, y1) of s with its baseline at (x, y); see the module notes"""
    import math as _m
    w = fm_width(s, pt, bold, italic)
    ix0, iy0, ix1, iy1 = fm_ink_box(s, pt, bold, italic)
    a0, a1 = min(0.0, ix0), max(w, ix1)
    dx = {"L": 0.0, "C": -w / 2.0, "R": -w}.get(str(align or "L")[:1].upper(), 0.0)
    dv = 0.0
    if str(align or "").upper() in ("MC", "CM"):          # middle centre: (x, y) is the middle of the ink
        dx, dv = -w / 2.0, -(iy0 + iy1) / 2.0
    # corners in text space (along the baseline u, up from it v), then onto the page
    corners = [(a0 + dx, iy0 + dv), (a1 + dx, iy0 + dv), (a1 + dx, iy1 + dv), (a0 + dx, iy1 + dv)]
    t = _m.radians(angle or 0.0)
    c, s_ = _m.cos(t), _m.sin(t)
    sg = -1.0 if y_down else 1.0          # page y of "up"
    P = [(x + u * c - v * s_, y + sg * (u * s_ + v * c)) for u, v in corners]
    xs, ys = [p[0] for p in P], [p[1] for p in P]
    return (min(xs), min(ys), max(xs), max(ys))


def fm_missing(s, bold=False, italic=False):
    """the characters of s the font has no glyph for"""
    T = fm_load(bold, italic)
    out = []
    for ch in u"%s" % s:
        if ch in u"\r\n\t " or ch in out:
            continue
        try:
            _fm_glyph(T, ch)
        except ValueError:
            out.append(ch)
    return out


def fm_safe(s, bold=False, sub=u"\u2013", italic=False):
    """(s with missing glyphs replaced by sub, the missing characters); sub falls back to "-" when the font lacks it"""
    miss = fm_missing(s, bold, italic)
    if not miss:
        return u"%s" % s, []
    if fm_missing(sub, bold, italic):
        sub = u"-"
    s2 = u"%s" % s
    for ch in miss:
        s2 = s2.replace(ch, sub)
    return s2, miss
# ---- warn.py (round 5, S1, 1 Nov 2026; G-R5-1, C11; PLAN §3 "Warnings"): ONE warning sink for every script -----------
# Aras 1 Nov 17:11 / 18:51: a check hit never stops the run; it is an orange Grasshopper warning plus one
# "WARNING <page> <kind> ..." log line, so one run collects every hit. Hard stops only for missing data, fonts or
# levels (raise those as before). C11 (round 4: "0 warnings" printed with a hit in the log): the count at the log's
# head is COUNTED from the finished log's WARNING lines (wn_compose), never kept as a separate number.
# Needs nothing. Include it BEFORE text_place.py: text_place then uses WN_LOG as its TP_LOG (one list, so a script that
# prints tp_log_lines() prints every warning) and routes tp_warn here.
#
#   wn_warn(page, kind, msg, log=None) -> line   one hit: "WARNING <page> <kind>: <msg>" (page / kind may be None) into
#                                                 log (default WN_LOG) + one orange message; returns the line
#   wn_orange(msg)                                the orange Grasshopper message only (no log line); capped at
#                                                 WN_ORANGE_MAX per solve, the rest summed in one message by wn_compose
#   wn_is(line) -> bool                           a WARNING line (its text, leading blanks ignored, starts "WARNING")
#   wn_compose(lines, head=()) -> [str]           the finished log: head lines, then "<n> warnings" with n = the number
#                                                 of WARNING lines found, then every WARNING line (moved, in order, so
#                                                 each is in the log ONCE), then the other lines in their order
#   wn_count(lines) -> n                          WARNING lines in lines
#   wn_reset()                                    empties WN_LOG and the orange counter (call at the start of a run)
WN_LOG = []
WN_ORANGE_MAX = 60
_WN_N = [0, 0]           # [orange messages shown this run, orange messages held back]


def _wn_gh(msg):
    try:
        ghenv.Component.AddRuntimeMessage(__import__("Grasshopper").Kernel.GH_RuntimeMessageLevel.Warning,  # noqa: F821
                                          u"%s" % msg)
    except Exception:
        pass


def wn_orange(msg):
    """one orange (Warning level) runtime message on this component; outside Grasshopper nothing"""
    if _WN_N[0] >= WN_ORANGE_MAX:
        _WN_N[1] += 1
        return
    _WN_N[0] += 1
    _wn_gh(msg)


def wn_warn(page, kind, msg, log=None):
    """one hit as a WARNING line + an orange message; the run goes on"""
    head = u" ".join(u"%s" % p for p in (page, kind) if p not in (None, u"", ""))
    line = u"WARNING " + (head + u": " if head else u"") + u"%s" % msg
    (WN_LOG if log is None else log).append(line)
    wn_orange(line[8:])
    return line


def wn_is(line):
    return (u"%s" % line).lstrip().startswith(u"WARNING")


def wn_count(lines):
    return sum(1 for ln in lines if wn_is(ln))


def wn_compose(lines, head=()):
    """the log with its warning head (see the module notes); the count equals the WARNING lines by construction"""
    flat = []
    for ln in lines:                                   # a list item may hold several lines
        flat.extend((u"%s" % ln).split(u"\n"))
    warn = [ln.strip() for ln in flat if wn_is(ln)]
    rest = [ln for ln in flat if not wn_is(ln)]
    out = list(head) + [u"%d warnings" % len(warn)] + warn
    if _WN_N[1]:
        out.append(u"(orange messages: the first %d shown on the component, %d more only here)" % (_WN_N[0], _WN_N[1]))
        _wn_gh(u"%d more warnings: see the log's head" % _WN_N[1])
    return out + [u""] + rest


def wn_reset():
    del WN_LOG[:]
    _WN_N[0] = _WN_N[1] = 0
# ---- text_place.py (round 4, S1, 1 Nov 2026; G-R4-1, G-R4-2, PLAN §4.1): ONE text placer (round 5: hits WARN) ----
# Replaces label_place.py (its lp_* names stay as shims there until the closing step, see label_place.py).
# Every printed letter of a page goes through ONE TextPage: it measures with the real font (font_metrics.py), keeps
# every box, draws everything in .emit(drawer) (no other text path), and .check() reports (round 5: WARNING lines) any
# two texts, a text and an obstacle, a text and the page edge / margins / footer zone, or two drawing blocks overlap.
# Needs, included before it: pdf_fonts.py, font_metrics.py, grid.py (GRID_MIN_PT, grid_marked_runs); warn.py optional
# (round 5: the one warning sink; without it tp_warn writes its WARNING line itself).
#
#   tp = TextPage(name, bounds, y_down=True, min_pt=None, pad=0.6, margins=None, footer_zone=None, scale=1.0,
#                 unit_mm=1.0, log=None)
#       name        the round 4 BOOKLET page id ("p13a", "p15"), used in every log line and error
#       bounds      (x0, y0, x1, y1) of the sheet / crop in page units; no text outside it (minus margins)
#       y_down      True when page y grows downward (the booklet grid), False for y-up sheets
#       min_pt      smallest PRINTED size (default GRID_MIN_PT = 6.0): pt x scale must reach it, else TextError
#       pad         clear gap (mm) every text keeps from other texts and obstacles
#       margins     (left, top, right, bottom) mm kept free inside bounds ("top" = the visual top)
#       footer_zone (x0, y0, x1, y1) page units where only role="footer" text may sit
#       scale       print factor of this sheet in the booklet (printed mm / sheet mm), for the min_pt test
#       unit_mm     mm per page unit (1.0 for mm sheets; the site board's board units differ)
#       log         a list for the log lines (default TP_LOG; tp_log_lines() empties it)
#   tp.keep(geom, kind="keep", name=None, line=None)   an obstacle no text may touch: a box (x0, y0, x1, y1), a closed
#                                                     area [(x, y) ...] or, with line=True (or kind in TP_LINE_KINDS),
#                                                     an open polyline (streets, banks, cut lines)
#   tp.block(box, name)                               a drawing block (map, section, key map, legend): blocks may touch,
#                                                     never overlap
#   tp.put(text, x, y, pt, bold=False, align="L", angle=0, name=None, role="label", colour=None, allow=(),
#          group=None, emit=True, **extra) -> box     one fixed text (title, caption, footer, scale figure, legend row);
#                                                     (x, y) = the baseline point at `align` (L / C / R; "MC" = the
#                                                     middle of the ink); angle degrees, counter-clockwise on the page;
#                                                     allow = names / kinds of keeps this text may sit on (a number
#                                                     on its own marker disc); emit=False registers text another
#                                                     writer draws (the booklet's crop text)
#   tp.para(text, x, y, w, pt, lead, bold_marks=True, name=None, bold=False, colour=None, role="para",
#           max_lines=None, min_last_words=2, allow=()) -> next baseline
#                                                     wraps with tp_wrap (real widths; "*word*" / "**word**" bold;
#                                                     "\n" breaks; last line >= 2 words, else 0.25 pt smaller once if
#                                                     that stays >= min_pt, else TextError); each run is placed at its
#                                                     measured x, so "Ulucami Önü" + " walking hub" keep their space
#   tp.place(text, anchor, positions=TP_POSITIONS, alts=(), pt=7.0, rank=0, side_list=None, bold=False,
#            colour=None, name=None, r=0.0, gap=0.8, allow=(), role="label") -> item dict
#                                                     a label beside its point: positions in reading order (E, NE, N,
#                                                     NW, W, SW, S, SE, C, or (dx, dy, align) in page units), then the
#                                                     shorter alts, then a NUMBER on the point + a row in side_list;
#                                                     never below min_pt, never dropped (round 5 order: see below;
#                                                     rings=TP_RINGS, step=0.5 pt). rank orders nothing here (callers
#                                                     place rank 0 first); kept for the interface
#   tp.check(raise_=True, log=None, blocks_in=False) -> n_items
#                                                     the collision test; one "WARNING <page> overlap|edge: ..." line
#                                                     per hit, then "overlap <page> checked n, collisions k"; raises
#                                                     only with TP_WARN_ONLY = [False]; tp.hits = [(kind, a, b)]
#   tp.hits_now(blocks_in=False) -> [(kind, a, b)]   v32: check()'s hits, silent (no log, no message)
#   tp.unput(item) -> bool                            v32: a registered text taken off again (to be placed anew)
#   tp.emit(drawer) -> n                              drawer(item) for every text in order; item = dict(text, x, y,
#                                                     pt, size_mm, bold, align, angle, colour, role, name, extra)
#   tp.export() -> dict                               boxes in mm, y DOWN from the bounds' top-left (crop-local) for
#                                                     the booklet (BkBlocks.crop(..., text_boxes, keep))
#   TpSideList(name, row_mm=8.0)                      the numbered key rows of place(); .close(tp) numbers them in
#                                                     reading order (top row first, left to right); .rows() ->
#                                                     [(n, text)]; check() raises while a side list is open
#   tp_wrap(text, w_mm, pt, bold=False, min_last_words=2, bold_marks=True) -> [[(s, bold, x_mm)]]
#   tp_shapes(shapes, tp, name=None, allow=(), y_down=None) -> the other shapes
#                                                     registers the ("text", ...) shapes of the common modules
#                                                     (section_frame, water, basemap, figures, buildings, node, para,
#                                                     xform) in tp, which then draws them; returns the non-text shapes
#                                                     for the caller to draw as before
# Geometry helpers (moved here from label_place.py): tp_hit, tp_seg_box, tp_seg_cross, TpSegIndex, tp_reading_order.
#
# ROUND 5 (S1, 1 Nov 2026; G-R5-1, G-R5-12, C11; PLAN §3 "Warnings"): nothing here stops a run on a layout hit.
#   * tp_warn goes to common/warn.py (wn_warn) when it is included, so every hit is ONE "WARNING <page> <kind>: ..."
#     line in TP_LOG plus an orange message; kinds: overlap, edge, min_text, widow, wrap, side_list, number.
#   * check() writes one WARNING line per hit whatever raise_ says (C11: raise_=False used to log only the count, so
#     "collisions 1" and "0 warnings" could both appear); it raises only when TP_WARN_ONLY = [False] and raise_.
#     check(blocks_in=True) also tests every block against the inner bounds (the booklet composer's edge test).
#   * place() order (G-R5-12 "prevent, not just detect"): its positions, then nearby free spots on rings round the
#     anchor (TP_RINGS mm), then the shorter alts the same way, then the side list number, then smaller sizes in
#     0.5 pt steps down to min_pt; only when all fail: a WARNING and the label at its first position (never dropped).
#   * para(): a widow that 0.25 pt smaller cannot fix is a WARNING and the paragraph is set without the widow rule.
#   * emit(): a "0" number whose side list was never closed is a WARNING and is not drawn; export() checks first.
TP_LOG = WN_LOG if "WN_LOG" in globals() else []   # round 5: with warn.py included, ONE list (the warning sink)
TP_PT = 25.4 / 72.0
TP_ROW_MM = 8.0                 # reading order: anchors within this many mm of height count as one row
TP_POSITIONS = ("E", "NE", "N", "NW", "W", "SW", "S", "SE")
TP_LINE_KINDS = ("line", "edge", "street", "road", "cut", "stream", "bank", "contour", "leader")
TP_RINGS = (1.5, 3.0, 4.5, 6.0)  # round 5: mm from the anchor's own positions where place() looks for a free spot
TP_RING_STEPS = 12               # spots per ring (every 30 degrees, starting east, counter-clockwise on the page)


class TextError(RuntimeError):
    pass


TP_WARN_ONLY = [True]   # 1 Nov (Aras): check() writes hits as warnings instead of raising; [False] = raise


def tp_warn(msg, log=None):
    """1 Nov (Aras 19:33 "get this already"): a layout check that used to stop the run writes "WARNING <msg>" to
    TP_LOG (or log) and an orange Grasshopper warning, and the run goes on (TP_WARN_ONLY = [False] raises TextError
    again). Round 5: through common/warn.py when it is included (one sink, capped orange messages)."""
    if not TP_WARN_ONLY[0]:
        raise TextError(msg)
    lg = TP_LOG if log is None else log
    if "wn_warn" in globals():
        wn_warn(None, None, msg, lg)
        return
    lg.append(u"WARNING " + msg)
    try:
        ghenv.Component.AddRuntimeMessage(__import__("Grasshopper").Kernel.GH_RuntimeMessageLevel.Warning, msg)
    except Exception:
        pass


class TextCollision(TextError):
    def __init__(self, page, item, other, n=1, more=()):
        self.page, self.item, self.other, self.n, self.more = page, item, other, n, list(more)
        msg = u"text collision on %s: %s against %s" % (page, _tp_desc(item), _tp_desc(other))
        if n > 1:
            msg += u" (and %d more: %s)" % (n - 1, u"; ".join(u"%s / %s" % (_tp_desc(a), _tp_desc(b))
                                                               for a, b in self.more[:4]))
        RuntimeError.__init__(self, msg)


def _tp_desc(it):
    if it is None:
        return u"-"
    if isinstance(it, str):
        return it
    if isinstance(it, dict):
        if "text" in it:
            return u"text %r%s" % (it["text"][:40], (u" (%s)" % it["name"]) if it.get("name") else u"")
        return u"%s %s" % (it.get("kind", "obstacle"), it.get("name") or u"")
    return u"%r" % (it,)


def tp_log_lines():
    """this run's text log lines, oldest first; the list is emptied"""
    out = list(TP_LOG)
    del TP_LOG[:]
    return out


# ------------------------------------------------------------------------------------------------ geometry
def tp_hit(a, b, pad=0.0):
    """True when boxes a and b (x0, y0, x1, y1) come closer than pad"""
    return a[0] < b[2] + pad and b[0] < a[2] + pad and a[1] < b[3] + pad and b[1] < a[3] + pad


def tp_seg_box(p, q, b):
    """True when the segment p-q passes through box b (Liang-Barsky)"""
    x0, y0 = p
    dx, dy = q[0] - x0, q[1] - y0
    t0, t1 = 0.0, 1.0
    for pp, qq in ((-dx, x0 - b[0]), (dx, b[2] - x0), (-dy, y0 - b[1]), (dy, b[3] - y0)):
        if pp == 0:
            if qq < 0:
                return False
        else:
            t = qq / pp
            if pp < 0:
                t0 = max(t0, t)
            else:
                t1 = min(t1, t)
            if t0 > t1:
                return False
    return True


def tp_seg_cross(p, q, r, s):
    """True when segments p-q and r-s cross (touching at a shared end point does not count)"""
    def orient(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    for a in (p, q):
        for b in (r, s):
            if abs(a[0] - b[0]) < 1e-9 and abs(a[1] - b[1]) < 1e-9:
                return False
    d1, d2, d3, d4 = orient(r, s, p), orient(r, s, q), orient(p, q, r), orient(p, q, s)
    return d1 * d2 < 0 and d3 * d4 < 0


class TpSegIndex(object):
    """linework in buckets, so a box tests only the segments near it"""
    def __init__(self, polylines=(), segs=(), cell=10.0):
        self.cell, self.b = float(cell), {}
        for P in polylines:
            for a, c in zip(P, P[1:]):
                self.add(a, c)
        for a, c in segs:
            self.add(a, c)

    def add(self, a, c):
        k = self.cell
        for i in range(int(min(a[0], c[0]) // k), int(max(a[0], c[0]) // k) + 1):
            for j in range(int(min(a[1], c[1]) // k), int(max(a[1], c[1]) // k) + 1):
                self.b.setdefault((i, j), []).append((a, c))

    def near(self, box):
        k, seen, out = self.cell, set(), []
        for i in range(int(box[0] // k), int(box[2] // k) + 1):
            for j in range(int(box[1] // k), int(box[3] // k) + 1):
                for sg in self.b.get((i, j), ()):
                    if id(sg) not in seen:
                        seen.add(id(sg))
                        out.append(sg)
        return out

    def __iter__(self):
        seen = set()
        for lst in self.b.values():
            for sg in lst:
                if id(sg) not in seen:
                    seen.add(id(sg))
                    yield sg


def tp_reading_order(pts, y_down=False, row_mm=TP_ROW_MM):
    """the indexes of pts [(x, y)] in reading order: rows from the visual top down (rows row_mm high), left to right"""
    import math as _m
    if not pts:
        return []
    top = min(p[1] for p in pts) if y_down else max(p[1] for p in pts)
    row = (lambda p: int(_m.floor((p[1] - top) / row_mm))) if y_down else \
        (lambda p: int(_m.floor((top - p[1]) / row_mm)))
    return sorted(range(len(pts)), key=lambda i: (row(pts[i]), pts[i][0], i))


def _tp_in_poly(pt, P):
    x, y = pt
    inside = False
    n = len(P)
    for i in range(n):
        (x1, y1), (x2, y2) = P[i], P[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / ((y2 - y1) or 1e-12) + x1:
            inside = not inside
    return inside


def _tp_keep_hits(b, K, pad):
    """True when box b comes within pad of the obstacle K"""
    if not tp_hit(b, K["box"], pad):
        return False
    if K["pts"] is None:
        return True
    bb = (b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad)
    for p, q in K["segs"].near(bb):
        if tp_seg_box(p, q, bb):
            return True
    if K["line"]:
        return False
    return _tp_in_poly(((bb[0] + bb[2]) / 2.0, (bb[1] + bb[3]) / 2.0), K["pts"]) or \
        _tp_in_poly(K["pts"][0], [(bb[0], bb[1]), (bb[2], bb[1]), (bb[2], bb[3]), (bb[0], bb[3])])


# ------------------------------------------------------------------------------------------------ wrapping
def _tp_units(text, bold, bold_marks):
    """the text as word units (each a list of (s, bold) pieces glued without a space); None marks a forced break"""
    runs = grid_marked_runs(text) if (bold_marks and "grid_marked_runs" in globals()) else [(text, False)]
    units, cur = [], None
    for s, b in runs:
        b = bool(b or bold)
        for ch in s:
            if ch == "\n":
                if cur:
                    units.append(cur)
                units.append(None)
                cur = None
            elif ch.isspace():
                if cur:
                    units.append(cur)
                cur = None
            elif cur is not None and cur[-1][1] == b:
                cur[-1] = (cur[-1][0] + ch, b)
            elif cur is not None:
                cur.append((ch, b))
            else:
                cur = [(ch, b)]
    if cur:
        units.append(cur)
    return units


class TpWidow(TextError):
    pass


def tp_wrap(text, w_mm, pt, bold=False, min_last_words=2, bold_marks=True):
    """text wrapped to w_mm with real widths: lines of [(s, bold, x_offset_mm)] (neighbouring words of one weight
    merged into one run). "\\n" forces a break. A word wider than w_mm raises TextError. The last line of every
    wrapped paragraph holds at least min_last_words words (words are pulled down from the line before); when that
    cannot be done, TpWidow is raised (TextPage.para then tries 0.25 pt smaller)."""
    sp_w = fm_width(u" ", pt, False)

    def uw(u):
        return sum(fm_width(s, pt, b) for s, b in u)
    paras, cur = [], []
    for u in _tp_units(text, bold, bold_marks):
        if u is None:
            paras.append(cur)
            cur = []
        else:
            cur.append(u)
    paras.append(cur)
    out = []
    for words in paras:
        if not words:
            out.append([])
            continue
        lines, ln, x = [], [], 0.0
        for u in words:
            w = uw(u)
            if w > w_mm + 1e-6:
                tp_warn(u"wrap: the word %r (%.1f mm at %.1f pt) is wider than its column (%.1f mm): it runs over" % (
                    u"".join(s for s, _ in u), w, pt, w_mm))
            if ln and x + sp_w + w > w_mm + 1e-6:
                lines.append(ln)
                ln, x = [], 0.0
            x += (sp_w if ln else 0.0) + w
            ln.append(u)
        lines.append(ln)
        if len(lines) >= 2 and min_last_words > 1:
            while len(lines[-1]) < min_last_words:
                prev = lines[-2]
                if len(prev) <= 2:
                    raise TpWidow(u"last line %r would hold fewer than %d words" % (
                        u"".join(s for s, _ in lines[-1][0]), min_last_words))
                mv = prev.pop()
                lines[-1].insert(0, mv)
                if sum(uw(u) for u in lines[-1]) + sp_w * (len(lines[-1]) - 1) > w_mm + 1e-6:
                    raise TpWidow(u"last line cannot take one more word without passing the column width")
        for ln in lines:
            row, x = [], 0.0                       # row: [text, bold, x_offset]; one run per stretch of one weight
            for i, u in enumerate(ln):
                for j, (s, b) in enumerate(u):
                    gap = (i > 0 and j == 0)
                    if row and row[-1][1] == b:
                        row[-1][0] += (u" " if gap else u"") + s
                    else:
                        row.append([s, b, x + (sp_w if gap else 0.0)])
                    x += (sp_w if gap else 0.0) + fm_width(s, pt, b)
            out.append([(s, b, xo) for s, b, xo in row])
    return out


# ------------------------------------------------------------------------------------------------ the page
class TpSideList(object):
    """the numbered key of place(): rows numbered in reading order when closed"""
    def __init__(self, name, row_mm=TP_ROW_MM):
        self.name, self.row_mm, self.entries, self.closed = name, row_mm, [], False

    def add(self, anchor, text, item):
        if self.closed:
            tp_warn(u"side_list: %s is closed: %r gets no number (place its labels before close())" % (
                self.name, u"%s" % text))
        e = dict(anchor=tuple(anchor), text=text, item=item, n=None)
        self.entries.append(e)
        return e

    def close(self, tp):
        """numbers the entries in reading order and re-measures their number boxes"""
        order = tp_reading_order([e["anchor"] for e in self.entries], tp.y_down, self.row_mm / tp.unit_mm)
        for n, j in enumerate(order, 1):
            e = self.entries[j]
            e["n"] = n
            it = e["item"]
            it["text"] = u"%d" % n
            it["box"] = tp._box(it["text"], it["x"], it["y"], it["pt"], it["bold"], it["align"], it["angle"])
        self.closed = True
        return self.rows()

    def rows(self):
        return [(e["n"], e["text"]) for e in sorted(self.entries, key=lambda e: e["n"] or 0)]


class TextPage(object):
    def __init__(self, name, bounds, y_down=True, min_pt=None, pad=0.6, margins=None, footer_zone=None, scale=1.0,
                 unit_mm=1.0, log=None):
        if not bounds or len(bounds) != 4 or bounds[2] <= bounds[0] or bounds[3] <= bounds[1]:
            raise TextError(u"TextPage %s: bounds must be (x0, y0, x1, y1)" % name)
        self.name, self.bounds, self.y_down = name, tuple(float(v) for v in bounds), bool(y_down)
        self.min_pt = float(GRID_MIN_PT if min_pt is None else min_pt)
        self.unit_mm, self.scale = float(unit_mm), float(scale)
        self.pad = pad / self.unit_mm
        m = [v / self.unit_mm for v in (margins or (0.0, 0.0, 0.0, 0.0))]
        b = self.bounds
        if self.y_down:
            self.inner = (b[0] + m[0], b[1] + m[1], b[2] - m[2], b[3] - m[3])
        else:
            self.inner = (b[0] + m[0], b[1] + m[3], b[2] - m[2], b[3] - m[1])
        self.footer_zone = tuple(footer_zone) if footer_zone else None
        self.log = log
        self.items, self.keeps, self.blocks, self.sides = [], [], [], []
        self._gid, self.checked = 0, False
        self.hits = []

    # -- measuring
    def _box(self, text, x, y, pt, bold=False, align="L", angle=0.0):
        b = fm_box(text, 0.0, 0.0, pt, bold, align, angle, self.y_down)
        u = self.unit_mm
        return (x + b[0] / u, y + b[1] / u, x + b[2] / u, y + b[3] / u)

    def _group(self):
        self._gid += 1
        return "g%d" % self._gid

    def _size_ok(self, text, pt):
        if pt * self.scale < self.min_pt - 0.005:       # 1 Nov: 6.00 pt is not under 6.0 (rounding)
            tp_warn(u"%s min_text: %r prints at %.2f pt, below the %.1f pt minimum" % (
                self.name, text[:40], pt * self.scale, self.min_pt), self.log)

    # -- registering
    def keep(self, geom, kind="keep", name=None, line=None):
        """an obstacle no text may touch (see the module notes)"""
        g = list(geom)
        if len(g) == 4 and not hasattr(g[0], "__len__"):
            K = dict(kind=kind, name=name, box=tuple(float(v) for v in g), pts=None, line=False, segs=None)
        else:
            P = [tuple(p[:2]) for p in g]
            if len(P) < 2:
                return None
            is_line = (kind in TP_LINE_KINDS) if line is None else bool(line)
            xs, ys = [p[0] for p in P], [p[1] for p in P]
            segs = list(zip(P, P[1:])) + ([] if is_line else [(P[-1], P[0])])
            K = dict(kind=kind, name=name, box=(min(xs), min(ys), max(xs), max(ys)), pts=P, line=is_line,
                     segs=TpSegIndex(segs=segs, cell=max(5.0 / self.unit_mm, 1e-6)))
        self.keeps.append(K)
        return K

    def block(self, box, name):
        """a drawing block (blocks may touch, never overlap)"""
        B = dict(kind="block", name=name, box=tuple(float(v) for v in box))
        self.blocks.append(B)
        return B["box"]

    def put(self, text, x, y, pt, bold=False, align="L", angle=0.0, name=None, role="label", colour=None, allow=(),
            group=None, emit=True, **extra):
        """one fixed text; returns its box"""
        text = u"%s" % text
        if not text.strip():
            return None
        self._size_ok(text, pt)
        it = dict(text=text, x=float(x), y=float(y), pt=float(pt), size_mm=pt * TP_PT, bold=bool(bold),
                  align=align or "L", angle=float(angle or 0.0), colour=colour, role=role, name=name,
                  allow=tuple(allow or ()), group=group or self._group(), emit=bool(emit), extra=extra)
        it["box"] = self._box(text, it["x"], it["y"], it["pt"], it["bold"], it["align"], it["angle"])
        self.items.append(it)
        self.checked = False
        return it["box"]

    def para(self, text, x, y, w, pt, lead, bold_marks=True, name=None, bold=False, colour=None, role="para",
             max_lines=None, min_last_words=2, allow=()):
        """a wrapped paragraph from the first baseline (x, y), w and lead in page units; returns the next baseline"""
        u = self.unit_mm
        size = float(pt)
        try:
            lines = tp_wrap(text, w * u, size, bold, min_last_words, bold_marks)
        except TpWidow:
            size = size - 0.25
            self._size_ok(text, size)
            try:
                lines = tp_wrap(text, w * u, size, bold, min_last_words, bold_marks)
            except TpWidow as ex:                       # round 5: a WARNING, set without the widow rule
                tp_warn(u"%s widow: %r: %s" % (self.name, text[:50], ex), self.log)
                lines = tp_wrap(text, w * u, size, bold, 1, bold_marks)
            lead = lead * size / float(pt)
        if max_lines is not None and len(lines) > max_lines:
            tp_warn(u"%s overrun: %r needs %d lines, %d allowed: shorten it" % (self.name, text[:50], len(lines),
                                                                               max_lines), self.log)
        g = self._group()
        sg = 1.0 if self.y_down else -1.0
        yy = float(y)
        for ln in lines:
            for s, b, xo in ln:
                self.put(s, x + xo / u, yy, size, b, "L", 0.0, name, role, colour, allow, g)
            yy += sg * lead
        return yy

    def _at(self, code, text, anchor, pt, bold, d):
        """(x, y, align) of a compass position code round the anchor"""
        if not isinstance(code, str):
            dx, dy, al = code
            return anchor[0] + dx, anchor[1] + dy, al
        ix0, iy0, ix1, iy1 = fm_ink_box(text, pt, bold)
        u, sg = self.unit_mm, (-1.0 if self.y_down else 1.0)
        k = 0.7071 * d
        mid = -(iy0 + iy1) / 2.0
        tab = dict(E=(d, mid, "L"), W=(-d, mid, "R"), N=(0.0, d - iy0, "C"), S=(0.0, -d - iy1, "C"),
                   NE=(k, k - iy0, "L"), NW=(-k, k - iy0, "R"), SE=(k, -k - iy1, "L"), SW=(-k, -k - iy1, "R"),
                   C=(0.0, mid, "C"))
        dx, v, al = tab[code.upper()]
        return anchor[0] + dx / u, anchor[1] + sg * v / u, al

    def _free(self, b, allow=(), group=None):
        if not (self.inner[0] <= b[0] and b[2] <= self.inner[2] and self.inner[1] <= b[1] and b[3] <= self.inner[3]):
            return False
        if self.footer_zone and tp_hit(b, self.footer_zone, 0.0):
            return False
        for it in self.items:
            if it["group"] != group and tp_hit(b, it["box"], self.pad):
                return False
        for K in self.keeps:
            if K["name"] in allow or K["kind"] in allow:
                continue
            if _tp_keep_hits(b, K, self.pad):
                return False
        return True

    def _ring_spots(self, text, anchor, pt, bold, d, rings):
        """(x, y, align) spots on rings round the anchor (round 5: the nearby free spots of G-R5-12)"""
        import math as _m
        ix0, iy0, ix1, iy1 = fm_ink_box(text, pt, bold)
        u, sg = self.unit_mm, (-1.0 if self.y_down else 1.0)
        mid = -(iy0 + iy1) / 2.0
        n = max(4, int(TP_RING_STEPS))
        for rr in rings or ():
            R_ = d + float(rr)
            for k in range(n):
                a = 2.0 * _m.pi * k / n
                dx, dv = R_ * _m.cos(a), R_ * _m.sin(a)
                al = "L" if dx > 0.3 * R_ else ("R" if dx < -0.3 * R_ else "C")
                if al == "C":                          # above / below: the ink edge, not its middle, at the ring
                    v = (dv - iy0) if dv > 0 else (dv - iy1)
                else:
                    v = dv + mid
                yield anchor[0] + dx / u, anchor[1] + sg * v / u, al

    def _try(self, t, anchor, positions, pt, bold, d, allow, rings):
        for code in positions:
            x, y, al = self._at(code, t, anchor, pt, bold, d)
            if self._free(self._box(t, x, y, pt, bold, al, 0.0), allow):
                return x, y, al
        for x, y, al in self._ring_spots(t, anchor, pt, bold, d, rings):
            if self._free(self._box(t, x, y, pt, bold, al, 0.0), allow):
                return x, y, al
        return None

    def place(self, text, anchor, positions=TP_POSITIONS, alts=(), pt=7.0, rank=0, side_list=None, bold=False,
              colour=None, name=None, r=0.0, gap=0.8, allow=(), role="label", rings=TP_RINGS, step=0.5):
        """a label beside its point (see the module notes); returns the registered item. Order (round 5): positions,
        rings, alts the same way, the side list number, then pt - step ... down to min_pt (printed), then a WARNING
        and the first position (the label is never dropped; check() names what it hits)"""
        d = float(r) * self.unit_mm + gap
        texts = [u"%s" % t for t in (text,) + tuple(alts or ())]
        self._size_ok(texts[0], pt)
        for t in texts:
            got = self._try(t, anchor, positions, pt, bold, d, allow, rings)
            if got:
                self.put(t, got[0], got[1], pt, bold, got[2], 0.0, name, role, colour, allow)
                return self.items[-1]
        if side_list is None:
            p_ = float(pt) - step
            while p_ * self.scale >= self.min_pt - 0.005:
                for t in texts:
                    got = self._try(t, anchor, positions, p_, bold, d, allow, rings)
                    if got:
                        self.put(t, got[0], got[1], p_, bold, got[2], 0.0, name, role, colour, allow)
                        return self.items[-1]
                p_ -= step
            tp_warn(u"%s overlap: label %r has no free spot round its point down to %.1f pt and no side list: set at "
                    u"its first position" % (self.name, texts[0], self.min_pt), self.log)
            x, y, al = self._at(positions[0] if positions else "E", texts[-1], anchor, pt, bold, d)
            self.put(texts[-1], x, y, pt, bold, al, 0.0, name, role, colour, allow, forced=True)
            return self.items[-1]
        x, y, al = self._at("C", u"0", anchor, pt, True, 0.0)
        self.put(u"0", x, y, pt, True, "C", 0.0, name, "number", colour, tuple(allow) + ("marker",))
        it = self.items[-1]
        if side_list not in self.sides:
            self.sides.append(side_list)
        side_list.add(anchor, u"%s" % text, it)
        return it

    # -- the test
    def check(self, raise_=True, log=None, blocks_in=False):
        """the collision test (see the module notes); returns the number of texts checked. Every hit is one
        "WARNING <page> overlap|edge: ..." line (round 5, C11: also with raise_=False); self.hits keeps them as
        (kind, a, b) for the caller's own counts"""
        lg = log if log is not None else (self.log if self.log is not None else TP_LOG)
        for sl in self.sides:
            if not sl.closed:
                tp_warn(u"%s side_list: %s was never closed (its numbers are not set)" % (self.name, sl.name), lg)
        hits = self.hits_now(blocks_in)
        I = self.items
        self.hits = hits
        self.checked = True
        if hits and raise_ and not TP_WARN_ONLY[0]:
            raise TextCollision(self.name, hits[0][1], hits[0][2], len(hits), [h[1:] for h in hits[1:]])
        for k_, a_, b_ in hits:                          # one WARNING line each; the run goes on
            ln_ = u"WARNING %s %s: %s against %s" % (self.name, k_, _tp_desc(a_), _tp_desc(b_))
            lg.append(ln_)
        if hits:
            if "wn_orange" in globals():
                wn_orange(u"%s: %d text hits (each one in the log, 'WARNING %s ...')" % (self.name, len(hits),
                                                                                       self.name))
            else:
                try:
                    ghenv.Component.AddRuntimeMessage(                                           # noqa: F821
                        __import__("Grasshopper").Kernel.GH_RuntimeMessageLevel.Warning,
                        u"%s: %d text hits (each one in the log)" % (self.name, len(hits)))
                except Exception:
                    pass
        lg.append(u"overlap %s checked %d, collisions %d" % (self.name, len(I), len(hits)))
        return len(I)

    def unput(self, it):
        """v32 (L1): takes a registered text off the page again (the booklet's collision fix places it anew)"""
        for i, c in enumerate(self.items):
            if c is it:
                del self.items[i]
                self.checked = False
                return True
        return False

    def hits_now(self, blocks_in=False):
        """v32 (L1): the hits of check() as [(kind, a, b)], with no log line and no message (the booklet's fix
        passes look before the final check)"""
        hits = []
        I = self.items
        inn = self.inner

        def inside(b):
            return (inn[0] - 1e-6 <= b[0] and b[2] <= inn[2] + 1e-6 and inn[1] - 1e-6 <= b[1] and
                    b[3] <= inn[3] + 1e-6)
        for i, a in enumerate(I):
            b = a["box"]
            if not inside(b):
                hits.append(("edge", a, u"the page edge or its margins"))
            if self.footer_zone and a["role"] not in ("footer", "crop_word") and tp_hit(b, self.footer_zone, 0.0):
                hits.append(("edge", a, u"the footer zone"))
            for c in I[i + 1:]:
                if c["group"] != a["group"] and tp_hit(b, c["box"], self.pad):
                    hits.append(("overlap", a, c))
            for K in self.keeps:
                if K["name"] in a["allow"] or K["kind"] in a["allow"]:
                    continue
                if _tp_keep_hits(b, K, self.pad):
                    hits.append(("overlap", a, K))
        B = self.blocks
        for i, a in enumerate(B):
            if blocks_in and not inside(a["box"]):
                hits.append(("edge", a, u"the page edge or its margins"))
            for c in B[i + 1:]:
                if tp_hit(a["box"], c["box"], -0.01 / self.unit_mm):
                    hits.append(("overlap", a, c))
        return hits

    def emit(self, drawer):
        """draws every registered text through drawer(item); returns how many"""
        n = 0
        for it in self.items:
            if not it["emit"]:
                continue
            if it["role"] == "number" and it["text"] == u"0":
                tp_warn(u"%s number: a numbered label was never given its number (close its side list): not drawn" %
                        self.name, self.log)
                continue
            drawer(it)
            n += 1
        return n

    def export(self):
        """boxes in mm, y DOWN from the top-left of bounds (crop-local), for the booklet's assembled-page test"""
        if not self.checked:
            self.check(False)
        u, b = self.unit_mm, self.bounds

        def mm(r):
            if self.y_down:
                return ((r[0] - b[0]) * u, (r[1] - b[1]) * u, (r[2] - b[0]) * u, (r[3] - b[1]) * u)
            return ((r[0] - b[0]) * u, (b[3] - r[3]) * u, (r[2] - b[0]) * u, (b[3] - r[1]) * u)
        return dict(page=self.name, size_mm=((b[2] - b[0]) * u, (b[3] - b[1]) * u),
                    texts=[dict(box=mm(it["box"]), role=it["role"], name=it["name"], text=it["text"])
                           for it in self.items],
                    keep=[dict(box=mm(K["box"]), kind=K["kind"], name=K["name"]) for K in self.keeps],
                    blocks=[dict(box=mm(B["box"]), name=B["name"]) for B in self.blocks])


def tp_shapes(shapes, tp, name=None, allow=(), y_down=None):
    """registers the text shapes of a common module's shape list in tp (tp draws them in emit) and returns the other
    shapes. Text shape forms: ("text", s, x, y, size_mm, colour, bold, align[, mat, halo]) and
    ("text", s, (x, y), size_mm, colour, bold, align); align "MC" = (x, y) is the middle of the ink."""
    rest = []
    for s_ in shapes or ():
        if not s_ or s_[0] != "text":
            rest.append(s_)
            continue
        if isinstance(s_[2], (tuple, list)):
            x, y = s_[2][0], s_[2][1]
            tail = list(s_[3:])
        else:
            x, y = s_[2], s_[3]
            tail = list(s_[4:])
        size_mm = tail[0]
        col = tail[1] if len(tail) > 1 else None
        bold = tail[2] if len(tail) > 2 else False
        al = tail[3] if len(tail) > 3 else "L"
        extra = {}
        if len(tail) > 4 and tail[4] is not None:
            extra["mat"] = tail[4]
        if len(tail) > 5 and tail[5] is not None:
            extra["halo"] = tail[5]
        tp.put(s_[1], x, y, size_mm * tp.unit_mm / TP_PT, bold, al, 0.0, name, "shape", col, allow, **extra)
    return rest
# ---- frames_r9.py (round 9, Part A, 11 Nov 2026; G9-2, ADDENDUM A1 §0, §A, §E, §F4; PLAN §spec S2) --------------------
# THE one frame table of round 9 (plan_findings/PAGE_TABLE.md = BRIEF §4 merged with ADDENDUM §A/§E/§F4; p13 option B,
# p20 one B19 map with a legend only (PLAN Q6), p21 one shared legend (A9)). The SAME text is pasted into every producer
# (MainBoard, MasterPlan, CityLink, WaterBoard, ProposalSections, AgriCulture, WaterBalance, B19Plan) and the booklet:
# producers read their own rows (frame w x h, so F/C/key maps are drawn at frame size and M maps export context over
# r9_window); the booklet builds every F() mm from it. No file is read (script_reads.txt unchanged).
# mm, A3 landscape 420 x 297, origin top-left, y down; content x 14-406, y 26-279; 2 mm gutter between blocks.
#   R9_FRAMES["pNN.<block>"] = dict(x, y, w, h, kind, ids, series, r8, est, ...)
#       kind    S scaled drawing · M map (context grows to fill) · F fitted, no ratio · C chart (plot fills) · T text
#       ids     item id patterns (fnmatch, first frame whose pattern matches an item places it; order = stack order).
#               v37 ids where the item exists today (H1 §1.3); new=True marks ids PROPOSED here for an item a wave-2
#               part must split off (the part names its item exactly so, or lists the id it used in its handover)
#       series  name shared by the members of one series (ADDENDUM §0.6: one T, one label)
#       r8      R8's TRUE scale denominator of that drawing (context/WRITER_SYNC_2026-11-11/run_r8/page_boxes.csv),
#               None where R8 had no comparable drawing; used by ADDENDUM §0.4 only
#       est     the writer's expected printed label (PAGE_TABLE "label (writer est.)"), for the closing check only;
#               NEVER a fixed scale (the run computes it with r9_label)
#       bar     the frame key that gets this drawing's scale bar / ratio / north (booklet `bar=`)
#       others  over, allow, split, gap, cols, pt, merge, grid, card, check (an UNVERIFIED id or reading)
#   r9_frame(key) -> dict (a copy, "key" added) or None (FLAG line in R9_LOG)
#   r9_wh(key) -> (w, h) mm or None
#   r9_frame_of(item_id, page=None) -> the first frame dict whose ids match (page order, then table order), or None
#   r9_label(Tfit, r8=None) -> dict(L, T, list, size, small)        ADDENDUM §0.2-0.4: the printed label and true scale
#   r9_series_label(tfits, r8s=()) -> the same dict for a series (§0.6: Tfit = the largest member Tfit)
#   r9_tfit(focus_box, key_or_wh) -> Tfit (1:n) at which the focus box fits the frame, uniform, no stretch
#   r9_window(focus_box, key_or_wh, grow=R9_WINDOW_GROW) -> (x0, y0, x1, y1) the context extent an M map exports
#   r9_scale_line(page, block, Tfit, lab) -> the §0.9 log line (and the WARNING line when lab["small"])
# Log lines: r9_frame misses go to R9_LOG as FLAG lines (a page script appends R9_LOG to its log).
import fnmatch as _r9_fn

R9_TABLE_VERSION = "r9"
R9_GUTTER_MM = 2.0
R9_CONTENT = (14.0, 26.0, 406.0, 279.0)          # x0, y0, x1, y1 mm: the cover check's content area (BRIEF G9-2)
# ADDENDUM §0.2 (Aras 11 Nov 20:39 and 20:42): round labels first, the second list only under §0.4
R9_LBL_ROUND = (100, 200, 500, 1000, 1250, 1500, 2000, 3000, 4000, 5000, 6000, 7000, 8000, 9000, 10000, 12500, 15000,
                20000, 30000, 40000, 50000)
R9_LBL_SECOND = (250, 2500, 25000)
R9_LBL_TOL = 1.08          # §0.3: the label may round Tfit down by up to 8 %
R9_LBL_MIN = 0.85          # §0.4: under 85 % of the fit size the second list is tried (writer's reading)
R9_WINDOW_GROW = 1.3       # PLAN §cause d4: an M map's context window = its focus grown to the frame aspect x 1.3
R9_LOG = []


def _r9(x, y, w, h, kind, ids, series=None, r8=None, est=None, **kw):
    d = dict(x=float(x), y=float(y), w=float(w), h=float(h), kind=kind, ids=tuple(ids), series=series, r8=r8,
             est=est)
    d.update(kw)
    return d


R9_FRAMES = {
    # ---- p02 (rows 2-4 and 7-8 need MainBoard to export the parts as their own items: H1 §1.3)
    "p02.1": _r9(14, 28, 194, 169, "M", ("sb_plan01",), r8=25048, est=25000, bar="p02.2"),
    "p02.5": _r9(210, 28, 196, 148, "F", ("sb_edge_types",)),
    "p02.6": _r9(210, 178, 60, 3, "T", ("sb_edge_types_caption",)),
    "p02.7": _r9(210, 183, 96, 96, "F", ("sb_site_indicators", "sb_site_readings"), new=True,
                 check=u"sb_site_readings is the v37 union item (rows 7+8); MainBoard splits it"),
    "p02.8": _r9(308, 183, 98, 96, "F", ("sb_site_landuse",), new=True),
    "p02.2": _r9(14, 199, 155, 10, "T", ("sb_plan01_bridges*",), new=True),
    "p02.3": _r9(14, 211, 194, 56, "T", ("sb_plan01_legend*",), new=True, cols=3),
    "p02.4": _r9(14, 269, 60, 3, "T", ("sb_plan01_caption",)),
    # ---- p03
    "p03.1": _r9(354, 30, 52, 56, "T", ("sb_axo_what_is_there_list*", "sb_p03_list*"),
                 check=u"the list 1-12 may be inside the axo drawing today (H1 §1.3 UNVERIFIED)"),
    "p03.2": _r9(14, 40, 392, 200, "F", ("sb_axo_what_is_there", "sb_axo_what_is_there_caption")),
    "p03.3": _r9(14, 246, 120, 24, "T", ("sb_axo_what_is_there_legend", "sb_p03_legend*")),
    "p03.4": _r9(136, 246, 198, 24, "T", ("sb_p03_sources*", "sb_axo_what_is_there_sources*")),
    "p03.5": _r9(336, 246, 70, 24, "T", ("sb_p03_axes*", "sb_axo_what_is_there_axes*")),
    # ---- p04 (series p04: S1-S4 one T, one label; A1 1, T1, T10)
    "p04.1": _r9(14, 28, 316, 59, "F", ("sb_sec_keymap_p04",)),
    "p04.2": _r9(332, 28, 74, 22, "T", ("sb_sec_keymap_p04_legend", "sb_sec_legend_p04", "sb_sec_intro*"),
                 check=u"where sb_sec_intro* belongs is UNVERIFIED (H1 §1.3)"),
    "p04.3": _r9(14, 89, 316, 58.5, "S", ("sb_sec_s1",), series="p04", r8=2479, est=2500, bar="p04.7"),
    "p04.7": _r9(332, 89, 74, 20, "T", ("sb_sec_note_s1*",)),
    "p04.4": _r9(14, 149.5, 316, 32.2, "S", ("sb_sec_s2",), series="p04", r8=2440, est=2500, bar="p04.8"),
    "p04.8": _r9(332, 149.5, 74, 20, "T", ("sb_sec_note_s2*",)),
    "p04.5": _r9(14, 183.7, 316, 54, "S", ("sb_sec_s3",), series="p04", r8=2561, est=2500, bar="p04.9"),
    "p04.9": _r9(332, 183.7, 74, 20, "T", ("sb_sec_note_s3*",)),
    "p04.6": _r9(14, 239.7, 316, 35.1, "S", ("sb_sec_s4",), series="p04", r8=2415, est=2500, bar="p04.10"),
    "p04.10": _r9(332, 239.7, 74, 20, "T", ("sb_sec_note_s4*",)),
    # ---- p05 (series p05: S5-S8; A1 2, T2)
    "p05.1": _r9(14, 28, 316, 59, "F", ("sb_sec_keymap_p05",)),
    "p05.2": _r9(332, 28, 74, 37, "T", ("sb_sec_keymap_p05_legend", "sb_sec_legend_p05", "sb_sec_intro*")),
    "p05.3": _r9(14, 89, 316, 39.7, "S", ("sb_sec_s5",), series="p05", r8=2128, est=1500, bar="p05.7"),
    "p05.7": _r9(332, 89, 74, 20, "T", ("sb_sec_note_s5*",)),
    "p05.4": _r9(14, 130.7, 316, 47.5, "S", ("sb_sec_s6",), series="p05", r8=2128, est=1500, bar="p05.8"),
    "p05.8": _r9(332, 130.7, 74, 20, "T", ("sb_sec_note_s6*",)),
    "p05.5": _r9(14, 180.2, 316, 49, "S", ("sb_sec_s7",), series="p05", r8=2128, est=1500, bar="p05.9"),
    "p05.9": _r9(332, 180.2, 74, 20, "T", ("sb_sec_note_s7*",)),
    "p05.6": _r9(14, 231.2, 316, 45, "S", ("sb_sec_s8",), series="p05", r8=2128, est=1500, bar="p05.10"),
    "p05.10": _r9(332, 231.2, 74, 20, "T", ("sb_sec_note_s8*",)),
    # ---- p06 (all parts need MainBoard to split its one board drawing: H1 §1.3)
    "p06.1": _r9(14, 28, 288, 56, "M", ("sb_edge_build",), r8=10000, est=10000, bar="p06.2"),
    "p06.4": _r9(304, 28, 102, 92, "T", ("sb_edge_build_edge*", "sb_edge_build_legend*"), new=True),
    "p06.2": _r9(14, 86, 53, 5, "T", ()),
    "p06.3": _r9(14, 93, 288, 21, "F", ("sb_edge_build_cards*",), new=True),
    "p06.5": _r9(14, 121, 62, 3, "T", ("sb_edge_build_photos_head",), new=True),
    "p06.6": _r9(14, 126, 392, 150, "F", ("sb_edge_build_photo_*",), new=True, grid=(4, 2)),
    "p06.7": _r9(14, 277, 300, 2, "T", ("sb_edge_build_caption",)),
    # ---- p07 (T11)
    "p07.1": _r9(14, 28, 292, 70, "M", ("sb_movement",), r8=10138, est=10000, bar="p07.2"),
    "p07.3": _r9(308, 28, 98, 63, "T", ("sb_mv_note_1*",)),
    "p07.2": _r9(14, 100, 90, 10, "T", ("sb_movement_caption",)),
    "p07.4": _r9(14, 112, 292, 70, "M", ("sb_walking_today",), r8=10138, est=10000, bar="p07.5"),
    "p07.6": _r9(308, 112, 98, 63, "T", ("sb_mv_note_2*",)),
    "p07.5": _r9(14, 184, 90, 10, "T", ("sb_walking_today_caption",)),
    "p07.7": _r9(14, 196, 292, 70, "M", ("sb_driving_today",), r8=10138, est=10000, bar="p07.8"),
    "p07.9": _r9(308, 196, 98, 63, "T", ("sb_mv_note_3*",)),
    "p07.8": _r9(14, 268, 90, 11, "T", ("sb_driving_today_caption",)),
    # ---- p08 (T3, T4; D6)
    "p08.1": _r9(14, 28, 300, 5, "T", ("cl_p08_corridor_head",)),
    "p08.2": _r9(14, 35, 292, 58, "M", ("cl_p08_corridor",), r8=9947, est=10000),
    "p08.3": _r9(308, 35, 98, 24, "T", ("cl_p08_corridor_legend", "cl_p08_shops")),
    "p08.4": _r9(14, 95, 392, 113, "C", ("cl_p08_who", "cl_p08_who_head")),
    "p08.5": _r9(14, 210, 186, 6, "T", ("cl_p08_who_legend", "cl_p08_who_note")),
    "p08.6": _r9(14, 218, 186, 6, "T", ("sb_street_title_n1", "sb_street_title_n2", "sb_street_title*")),
    "p08.7": _r9(14, 226, 322, 53, "F", ("sb_street_R1", "sb_street_R2", "sb_street_R3", "sb_street_R4"), r8=643,
                 split="row", gap=2.0),
    "p08.8": _r9(338, 226, 68, 9, "F", ("sb_street_keymap",),
                 check=u"D6: if unreadable at 68 x 9 mm: WARNING, the legend keeps the column"),
    "p08.9": _r9(338, 237, 68, 42, "T", ("sb_street_keymap_legend", "sb_street_legend*")),
    # ---- p09 (T5; d10: the bar frame is 3 mm, the booklet's bar band 5.5 mm)
    "p09.1": _r9(14, 28, 300, 5, "T", ("cl_p09_spine_head",)),
    "p09.2": _r9(14, 35, 292, 56, "M", ("cl_p09_spine",), r8=9983, est=10000, bar="p09.4"),
    "p09.3": _r9(308, 35, 98, 50, "T", ("cl_p09_legend", "cl_p10_legend")),
    "p09.4": _r9(14, 92, 120, 3, "T", ()),
    "p09.5a": _r9(14, 97, 76, 102, "F", ("cl_p09_card_K4", "cl_p09_card_1", "cl_p10_hub_1"), card=True),
    "p09.5b": _r9(93, 97, 76, 102, "F", ("cl_p09_card_K3", "cl_p09_card_2", "cl_p10_hub_2"), card=True),
    "p09.5c": _r9(172, 97, 76, 102, "F", ("cl_p09_card_T", "cl_p09_card_3", "cl_p10_hub_3"), card=True),
    "p09.5d": _r9(251, 97, 76, 102, "F", ("cl_p09_card_K5", "cl_p09_card_4", "cl_p10_hub_4"), card=True),
    "p09.5e": _r9(330, 97, 76, 102, "F", ("cl_p09_card_K6", "cl_p09_card_5", "cl_p10_hub_5"), card=True),
    "p09.6": _r9(14, 201, 392, 4, "T", ("cl_p09_card_key*", "cl_p09_key*"), opt=True),
    "p09.7": _r9(14, 213, 190, 66, "F", ("cl_p10_flood", "cl_p10_flood_head")),
    "p09.8": _r9(206, 213, 110, 66, "C", ("cl_p10_bank", "cl_p10_bank_head")),
    "p09.9": _r9(318, 213, 88, 46, "T", ("cl_p10_market", "cl_p10_market_head")),
    # ---- p10
    "p10.1": _r9(14, 28, 392, 105, "C", ("wb_year",)),
    "p10.2": _r9(14, 135, 230, 115, "C", ("wb_curve",)),
    "p10.3": _r9(246, 135, 160, 115, "C", ("wb_store",)),
    "p10.4": _r9(14, 252, 392, 27, "C", ("wb_answer",)),
    # ---- p11 (frames 2 and 3 inside frame 1; T6)
    "p11.1": _r9(14, 28, 276, 180, "F", ("p12_map",)),
    "p11.4": _r9(292, 28, 114, 42, "T", ("p12_steps",)),
    "p11.2": _r9(102, 30, 62, 74, "F", ("p12_zoom",), over=True),
    "p11.3": _r9(200, 30, 82, 114, "T", ("wb_p12_map_legend", "p12_map_legend", "wb_p12_map_letters",
                                         "wb_p12_relief_note"), over=True, allow="p12_map"),
    "p11.5": _r9(292, 72, 114, 55, "C", ("p12_coliforms",)),
    "p11.6": _r9(292, 129, 114, 40, "C", ("p12_plants",)),
    "p11.7": _r9(292, 171, 114, 18, "T", ("p12_why",)),
    "p11.8": _r9(292, 191, 114, 4, "T", ("wb_p12_conclusion", "p12_conclusion")),
    "p11.12": _r9(14, 210, 150, 4, "T", ("wb_p12_section_caption",),
                  check=u"which id is the caption is UNVERIFIED (H1 §1.3)"),
    "p11.9": _r9(14, 216, 40, 13, "T", ("wb_p12_section_key", "p12_section_key*", "p12_section_list*",
                                        "p12_section_head*")),
    "p11.10": _r9(56, 216, 298, 63, "F", ("p12_section_sketch", "p12_section")),
    "p11.11": _r9(356, 216, 50, 31, "T", ("wb_p12_section_levels", "wb_p12_strip_note", "wb_p12_section_legend",
                                          "p12_section_legend*")),
    # ---- p12
    "p12.1": _r9(14, 28, 180, 3, "T", ("ps_caption*", "ps_intro_note*")),
    "p12.2": _r9(300, 28, 106, 22, "F", ("ps_keymap_p12",)),
    "p12.3": _r9(14, 52, 195, 103, "F", ("ps_panel_1", "ps_W1")),
    "p12.4": _r9(211, 52, 195, 103, "F", ("ps_panel_2", "ps_W2")),
    "p12.5": _r9(14, 157, 195, 103, "F", ("ps_panel_3", "ps_W3")),
    "p12.6": _r9(211, 157, 195, 103, "F", ("ps_panel_4", "ps_W4")),
    "p12.7": _r9(14, 262, 392, 17, "T", ("ps_keymap_p12_legend", "ps_legend_strip", "ps_legend")),
    # ---- p13 option B (D12; series p13: the four cuts one T, one label; A1 3, T12; the column and the animals line
    # are new items WaterBoard splits off the season drawing, H2 §6)
    "p13.4": _r9(14, 28, 42, 12, "F", ("p15_keymap",)),
    "p13.2": _r9(60, 28, 274, 12, "F", ("p15_monthbar",)),
    "p13.1": _r9(336, 28, 70, 12, "T", ("p15_hubkey",)),
    "p13.5": _r9(14, 42, 42, 57, "T", ("p15_col_winter",), new=True),
    "p13.6": _r9(58, 42, 348, 54, "S", ("p15_season_winter",), series="p13", r8=487, est=250, rigid=True),
    "p13.17W": _r9(58, 96, 348, 3, "T", ("p15_animals_winter",), new=True),
    "p13.8": _r9(14, 101, 42, 57, "T", ("p15_col_spring",), new=True),
    "p13.9": _r9(58, 101, 348, 54, "S", ("p15_season_spring",), series="p13", r8=487, est=250, rigid=True),
    "p13.17S": _r9(58, 155, 348, 3, "T", ("p15_animals_spring",), new=True),
    "p13.11": _r9(14, 160, 42, 57, "T", ("p15_col_summer",), new=True),
    "p13.12": _r9(58, 160, 348, 54, "S", ("p15_season_summer",), series="p13", r8=487, est=250, rigid=True),
    "p13.17U": _r9(58, 214, 348, 3, "T", ("p15_animals_summer",), new=True),
    "p13.14": _r9(14, 219, 42, 57, "T", ("p15_col_autumn",), new=True),
    "p13.15": _r9(58, 219, 348, 54, "S", ("p15_season_autumn",), series="p13", r8=487, est=250, rigid=True),
    "p13.17A": _r9(58, 273, 348, 3, "T", ("p15_animals_autumn",), new=True),
    # ---- p14 (T8, A4, A5)
    "p14.1": _r9(14, 28, 165, 5, "T", ("p16_section_head", "p16_head*"),
                 check=u"which id the heading is: UNVERIFIED (H1 §1.3)"),
    "p14.5": _r9(329, 28, 77, 135, "T", ("p16_parts", "p16_groups", "p16_bands")),
    "p14.2": _r9(14, 35, 100, 24, "F", ("p16_keymap",)),
    "p14.3": _r9(120, 35, 60, 24, "S", ("p16_section_inset",), r8=189, est=500,
                 check=u"WARNING p14 zoom scale small expected (A1 5)"),
    "p14.4": _r9(14, 61, 313, 104, "S", ("p16_section",), r8=238, est=200),
    "p14.6": _r9(14, 167, 392, 101, "C", ("p16_year",)),
    "p14.7": _r9(14, 270, 392, 9, "T", ("p16_year_plants", "p16_caption*")),
    # ---- p15 (six maps, each picked on its own)
    "p15.1": _r9(14, 28, 149, 82, "M", ("mp_sn_zones",), r8=20000, est=20000),
    "p15.2": _r9(165, 28, 44, 82, "T", ("mp_sn_zones_key",)),
    "p15.3": _r9(211, 28, 149, 82, "M", ("mp_sn_feeling",), r8=20000, est=20000),
    "p15.4": _r9(362, 28, 44, 82, "T", ("mp_sn_feeling_key", "mp_sn_feeling_wheel")),
    "p15.5": _r9(14, 112, 149, 82, "M", ("mp_sn_sound",), r8=20000, est=20000),
    "p15.6": _r9(165, 112, 44, 82, "T", ("mp_sn_sound_key",)),
    "p15.7": _r9(211, 112, 149, 82, "M", ("mp_sn_smell",), r8=20000, est=20000),
    "p15.8": _r9(362, 112, 44, 82, "T", ("mp_sn_smell_key",)),
    "p15.9": _r9(14, 196, 149, 82, "M", ("mp_sn_encounters",), r8=20000, est=20000),
    "p15.10": _r9(165, 196, 44, 82, "T", ("mp_sn_encounters_key",)),
    "p15.11": _r9(211, 196, 149, 82, "M", ("mp_sn_history", "mp_sn_photo_*"), r8=20000, est=20000,
                  check=u"the History photos row sits on the map's top (PAGE_TABLE)"),
    "p15.12": _r9(362, 196, 44, 82, "T", ("mp_sn_history_key",)),
    # ---- p16 (series p16: plans A + B; A1 6, A1 7, T7)
    "p16.1": _r9(14, 28, 64, 26, "F", ("p18_keymap", "p18_keymap_s4"), split="col", gap=2.0),
    "p16.3": _r9(80, 28, 98, 111, "S", ("p18_plan_A",), series="p16", r8=3052, est=3000),
    "p16.5": _r9(180, 28, 226, 111, "S", ("p18_plan_B",), series="p16", r8=3053, est=3000),
    "p16.2": _r9(14, 56, 64, 76, "T", ("p18_plans_legend", "p16_plans_legend", "p18_keymap_legend",
                                       "p18_keymap_s4_legend")),
    "p16.4": _r9(80, 141, 98, 10, "T", ("p18_plan_A_list",)),
    "p16.6": _r9(180, 141, 226, 9, "T", ("p18_plan_B_list",)),
    "p16.7": _r9(14, 153, 56, 35, "F", ("p18_bands", "p18_bands_head"), r8=9434),
    "p16.8": _r9(72, 153, 46, 22, "T", ("p18_band_shares", "p18_band_shares_key")),
    "p16.9": _r9(120, 153, 46, 22, "T", ("p18_foliage_shares", "p18_foliage_shares_key")),
    "p16.10": _r9(168, 153, 238, 51, "C", ("p18_heights",)),
    "p16.11": _r9(14, 206, 392, 67, "F", ("p18_card_*",), split="row", gap=2.0),
    "p16.12": _r9(14, 275, 392, 4, "T", ("p18_catalogue_sources", "p18_caption*")),
    # ---- p17 (AgriCulture splits each ladder's text from its cut: new text ids)
    "p17.1": _r9(14, 28, 392, 22, "F", ("ag3_chain",)),
    "p17.2": _r9(14, 52, 64, 45, "T", ("ag3_ladder_high_text",), new=True),
    "p17.3": _r9(80, 52, 326, 45, "F", ("ag3_ladder_high",)),
    "p17.4": _r9(14, 99, 64, 47, "T", ("ag3_ladder_low_text",), new=True),
    "p17.5": _r9(80, 99, 326, 47, "F", ("ag3_ladder_low",)),
    "p17.6": _r9(14, 148, 64, 46, "T", ("ag3_ladder_harvest_text",), new=True),
    "p17.7": _r9(80, 148, 326, 46, "F", ("ag3_ladder_harvest",)),
    "p17.8": _r9(14, 196, 60, 83, "T", ("ag3_notes", "ag3_remove*", "ag3_odour*", "ag3_note_steps", "ag3_note_legend",
                                       "ag3_note_*")),
    "p17.9": _r9(76, 196, 330, 83, "F", ("ag3_bands",)),
    # ---- p18 (rows 4-5 = ag1_stream split by AgriCulture)
    "p18.1": _r9(14, 28, 240, 60, "F", ("wb_farms", "wb_p21_cap_wb_farms"), check=u"flow 1-7 = wb_farms: UNVERIFIED"),
    "p18.2": _r9(256, 28, 150, 60, "F", ("wb_farms_out",)),
    "p18.3": _r9(14, 90, 130, 34, "F", ("wb_decision", "wb_p21_cap_wb_decision"),
                 check=u"four figures = wb_decision: UNVERIFIED"),
    "p18.4": _r9(146, 90, 70, 26, "T", ("ag1_stream_text", "ag1_stream_head"), new=True),
    "p18.5": _r9(218, 90, 188, 40, "C", ("ag1_stream",)),
    "p18.6": _r9(14, 132, 240, 103, "C", ("ag1_bars", "ag1_bars_caption")),
    "p18.7": _r9(256, 132, 150, 103, "F", ("ag1_context", "ag1_context_head")),
    "p18.8": _r9(14, 237, 128, 42, "F", ("ag1_reading*",)),
    "p18.9": _r9(144, 237, 130, 42, "F", ("ag1_history", "ag1_history_head", "ag1_history_note")),
    "p18.10": _r9(276, 237, 130, 42, "F", ("ag1_crops_*",)),
    # ---- p19 (all parts need MainBoard to split its one board drawing)
    "p19.1": _r9(14, 28, 96, 113, "F", ("sb_heritage_loop_diagrams",), new=True),
    "p19.3": _r9(112, 28, 224, 205, "M", ("sb_heritage_loop",), r8=10000, est=9000, bar="p19.4"),
    "p19.5": _r9(338, 28, 68, 205, "F", ("sb_heritage_loop_photo_*",), new=True),
    "p19.2": _r9(14, 143, 96, 92, "F", ("sb_heritage_loop_places",), new=True),
    "p19.4": _r9(112, 235, 120, 6, "T", ("sb_heritage_loop_ab*",), new=True),
    "p19.6": _r9(14, 243, 270, 16, "T", ("sb_heritage_loop_legend", "sb_heritage_legend")),
    "p19.7": _r9(14, 275, 100, 4, "T", ("sb_heritage_loop_caption",)),
    # ---- p20 (F4 + PLAN Q6: B19 exports a legend only -> legend 392 wide, rows 4-5 not used; R8 drew two halves at
    # 1:4,991, not comparable with one map (F3), so r8=None)
    "p20.1": _r9(14, 28, 392, 190, "M", ("b19_p20_map",), est=7000, new=True, bar="p20.2"),
    "p20.2": _r9(14, 220, 392, 5, "T", ("b19_p20_caption",), new=True),
    "p20.3": _r9(14, 227, 392, 52, "T", ("b19_p20_legend*",), new=True, cols=3),
    # ---- p21 (A9: one shared legend 4 pt; series p21s: sections D1 + D2)
    "p21.1": _r9(14, 28, 195, 124, "M", ("mp_dt_*upstream",), r8=1062, est=1000, bar="p21.4"),
    "p21.2": _r9(211, 28, 195, 124, "M", ("mp_dt_*k5",), r8=1062, est=1000, bar="p21.5"),
    "p21.4": _r9(14, 154, 80, 6, "T", ()),
    "p21.5": _r9(211, 154, 80, 6, "T", ()),
    "p21.6": _r9(14, 162, 195, 48, "S", ("mp_dt_*upstream_sec",), series="p21s", r8=1012, est=1250),
    "p21.8": _r9(211, 162, 195, 48, "S", ("mp_dt_*k5_sec",), series="p21s", r8=1012, est=1250),
    "p21.7": _r9(14, 212, 362, 67, "T", ("mp_dt_*upstream_sec_key", "mp_dt_*upstream_leg*", "mp_dt_*upstream_route",
                                        "mp_dt_*upstream_why", "mp_dt_*k5_sec_key", "mp_dt_*k5_leg*",
                                        "mp_dt_*k5_route", "mp_dt_*k5_why", "mp_dt_keymap_legend"),
                 merge=True, cols=4, pt=4.0),
    "p21.3": _r9(380, 243, 26, 36, "F", ("mp_dt_keymap",),
                 check=u"PAGE_TABLE calls it T*: a key map placed F-style (uniform fit)"),
}
# pages whose v37 items are no longer placed (logged "skip" by the booklet): ADDENDUM F2.4
R9_PAGE_SKIP = {"p20": ("mp_plan_*",)}


def _r9_order(key):
    """page, then the table's own order (dict order is insertion order on Python 3.7+)"""
    return (key.split(".")[0], list(R9_FRAMES).index(key))


def r9_frame(key):
    """the frame of R9_FRAMES[key] as a copy with "key" added; None (and a FLAG line in R9_LOG) when the table has
    no such key"""
    f = R9_FRAMES.get(key)
    if f is None:
        R9_LOG.append(u"FLAG r9_frame %s: no such frame in R9_FRAMES (table %s)" % (key, R9_TABLE_VERSION))
        return None
    return dict(f, key=key)


def r9_wh(key):
    """(w, h) mm of a frame key, or a (w, h) pair passed through; None for an unknown key"""
    if isinstance(key, (tuple, list)) and len(key) == 2:
        return float(key[0]), float(key[1])
    f = r9_frame(key)
    return (f["w"], f["h"]) if f else None


def r9_frame_of(item_id, page=None):
    """the first frame (page order, then table order) whose ids match item_id (fnmatch, case-sensitive); page
    ("p13") limits the search to that page; None when no pattern matches"""
    s = u"%s" % item_id
    for key in sorted(R9_FRAMES, key=_r9_order):
        if page and not key.startswith(u"%s." % page):
            continue
        for pat in R9_FRAMES[key]["ids"]:
            if _r9_fn.fnmatchcase(s, pat):
                return dict(R9_FRAMES[key], key=key)
    return None


def _r9_pick(Tfit, labels):
    """ADDENDUM §0.3: the smallest label L with Tfit <= L x 1.08 (the largest label when none qualifies)"""
    cand = sorted(set(int(v) for v in labels))
    for L in cand:
        if Tfit <= L * R9_LBL_TOL:
            return L
    return cand[-1]


def r9_label(Tfit, r8=None):
    """ADDENDUM §0.2-0.4 for one S drawing or M map: dict(L = printed label 1:L, T = true scale 1:T = max(Tfit, L),
    list "round" | "second", size = Tfit / T, small = True when even the second list misses 85 % or R8's size).
    The second list is tried when the round pick draws under 85 % of the fit size or smaller than R8 drew it.
    Writer's reading of "smaller than R8 drew it" (needed so §0.4's own p4 example holds): T larger than
    max(r8, Tfit), i.e. smaller than R8 unless the frame itself does not allow R8's size. Examples (§0.4): Tfit 1,252
    -> L 1,250, T 1,252; Tfit 2,560 with r8 2,479 -> 3,000 is smaller than R8 -> second list -> L 2,500, T 2,560."""
    Tfit = float(Tfit)

    def bad(T_):
        return Tfit / T_ < R9_LBL_MIN or (r8 is not None and T_ > max(float(r8), Tfit) * 1.0005)
    L = _r9_pick(Tfit, R9_LBL_ROUND)
    T = max(Tfit, float(L))
    lst, small = "round", False
    if bad(T):
        L2 = _r9_pick(Tfit, R9_LBL_ROUND + R9_LBL_SECOND)
        T2 = max(Tfit, float(L2))
        small = bad(T2)                                  # the combined pick is also the biggest drawing possible
        L, T = L2, T2
        lst = "second" if L2 in R9_LBL_SECOND else "round"
    return dict(L=int(L), T=T, list=lst, size=Tfit / T, small=small)


def r9_series_label(tfits, r8s=()):
    """ADDENDUM §0.6: one T and one label for a series: Tfit = the largest member Tfit (the one that fits every
    member), r8 = the largest member R8 true scale (writer's reading); None without members"""
    tf = [float(v) for v in tfits if v]
    if not tf:
        return None
    r8 = [float(v) for v in r8s if v]
    return r9_label(max(tf), max(r8) if r8 else None)


def r9_tfit(focus_box, key_or_wh):
    """Tfit (the 1:n denominator) at which focus_box = (x0, y0, x1, y1) in drawing METRES fits the frame (key or
    (w, h) mm) uniformly; None for an unknown frame"""
    wh = r9_wh(key_or_wh)
    if not wh:
        return None
    fw = max(1e-6, float(focus_box[2]) - float(focus_box[0]))
    fh = max(1e-6, float(focus_box[3]) - float(focus_box[1]))
    return max(fw * 1000.0 / wh[0], fh * 1000.0 / wh[1])


def r9_window(focus_box, key_or_wh, grow=None):
    """PLAN §cause d4: the context extent an M map exports: the focus box (drawing metres, the map's own axes) grown
    to the frame's aspect at Tfit and then x grow (default R9_WINDOW_GROW 1.3, room for T up to 1.3 x Tfit), centred
    on the focus. Returns (x0, y0, x1, y1) metres, or the focus box itself (FLAG in R9_LOG) for an unknown frame.
    The producer exports its context over this window (clamped to its data, logging where the data ends) plus the
    focus box as the drawing's "focus"; the booklet fits the focus and clips a frame-sized window"""
    wh = r9_wh(key_or_wh)
    if not wh:
        R9_LOG.append(u"FLAG r9_window %s: unknown frame, the focus box is used as the window" % (key_or_wh,))
        return tuple(float(v) for v in focus_box)
    g = float(R9_WINDOW_GROW if grow is None else grow)
    tf = r9_tfit(focus_box, wh)
    W, H = wh[0] * tf / 1000.0 * g, wh[1] * tf / 1000.0 * g
    cx = 0.5 * (float(focus_box[0]) + float(focus_box[2]))
    cy = 0.5 * (float(focus_box[1]) + float(focus_box[3]))
    return (cx - 0.5 * W, cy - 0.5 * H, cx + 0.5 * W, cy + 0.5 * H)


def r9_scale_line(page, block, Tfit, lab):
    """ADDENDUM §0.9: `scale <page> <block> fit 1:<Tfit> true 1:<T> label 1:<L> list <round|second> size <%>`; a
    second line `WARNING <page> <block> scale small` when lab["small"]. Returns the lines (a list)."""
    out = [u"scale %s %s fit 1:%d true 1:%d label 1:%d list %s size %d %%" % (
        page, block, int(round(float(Tfit))), int(round(lab["T"])), lab["L"], lab["list"],
        int(round(100.0 * lab["size"])))]
    if lab.get("small"):
        out.append(u"WARNING %s %s scale small" % (page, block))
    return out


# ---- item_export.py (round 5, S1, 1 Nov 2026; G-R5-12, PLAN §4 schema v1): content scripts EXPORT, the booklet composes
# Aras 1 Nov 22:00: "produce every text every drawing and everything and in the last run make it place it and align it
# and booklet it". A content script lays out no page and burns no page text into a drawing: it hands every drawing
# (true-scale vector geometry in draw order) and every text (role, string, anchor) to one Ix, and Ix.save() writes
# Downloads/Bergama/cached/booklet/<folder>/items.json. The booklet (bergama_booklet parts 10-70) reads every such
# file, picks scales, sets and places every text, aligns blocks and checks the page. Successor of booklet_assets.py
# (blocks.json crops); addendum 1 Nov 22:37: no per-script sheet PDFs or previews (a script may still save its single
# drawings under output/<folder>/, but the booklet reads only items.json).
# Needs, included before it: bergama_paths.py (bg_booklet), grid.py (GRID_ROLE_PT, GRID_MIN_PT); warn.py optional (the
# content checks' WARNING lines go through wn_warn when it is included).
#
# items.json = {"schema": "bergama-items/1", "script", "version", "run": "YYYY-MM-DD HH:MM", "units": "m",
#               "pages": {page_id: [item, ...]}, "sources": {key: {text, url}}, "warnings": [str]}
# page_id = the round 5 23-page id ("p13", "p19"); an item with page None goes to "any" (the booklet's PLAN.py says
# where it is shown). Common keys of every item: id (unique in the file), page, kind, role, priority (1 first ... 9),
# group (items that belong together, e.g. one section's level column, legend and texts).
#
#   ix = Ix(folder, script, version)                      folder = the script's cached/booklet/ folder name
#   D = ix.drawing(id, page, extent, scale_pref=None, units="m", dkind="plan", north_deg=None, scale_bar=True,
#                  priority=1, group=None, fit=None, title=None, focus=None, frame=None, series=None)
#         round 9 (S6): focus (x0, y0, x1, y1) drawing units = the area an M map must show (the booklet fits it; the
#         extent is the context window around it, frames_r9 r9_window); frame = its R9_FRAMES key ("p07.1"; frame_mm
#         [w, h] is added when frames_r9 is included); series = the name its series shares (one scale, ADDENDUM §0.6)
#         extent (x0, y0, x1, y1) in drawing units, y UP, the area that must show; scale_pref = allowed 1:den (default
#         SF_SCALES); units "m" = true scale; "mm" = a scale-free diagram/chart in design mm, fit = (min_f, max_f)
#   ix.layer(D, name, shapes, z=None, k=1.0, origin=(0, 0), grp=None)   grp: G6-9 group (see "G6-9 groups" below)
#         adds shapes (the common modules' tuples: poly/line/circle/image; text shapes become anchored label items)
#         to layer `name` (water.py WAT_LAYERS for sections, map_layers ML_LAYERS for maps); coordinates are mapped
#         x_d = origin_x + k * x (k = drawing units per shape unit: den / 1000 for page-mm shapes drawn at 1:den);
#         line widths, dashes stay PRINT sizes (mm in the tuples, stored as pt); z defaults to the call order.
#         Stripes (hatches) are dropped: G-R5-4.1 no hatches (one WARNING per layer)
#   ix.keep(D, geom, kind="keep", name=None)               an area (drawing units) no label may cover
#   ix.anchor(D, name, xy)                                 a named point (cut ends, hubs) other items refer to
#   ix.text(page, string, role="label", drawing=None, at=None, size_pt=None, bold=None, colour=None, short_forms=(),
#           side_list_ok=True, justify=None, positions=None, priority=5, group=None, id=None, min_pt=None) -> id
#         role: title, intro, heading, caption, legend, list_item, note, label, level_value, badge, source;
#         a label of a drawing: drawing=id, at=(x, y) in drawing units (the booklet sets it beside that point)
#   ix.legend(page, drawing, entries, title=None, id=None, group=None)
#         entries: [(swatch, text)], swatch = dict(kind="fill"|"line"|"dash"|"dot"|"image", colour, stroke,
#         width_pt, dash_pt, file); text = a string (made a legend text item) or a text id. Round 9 (S6): a swatch
#         may carry cat, rank (hue table r9) and badge (the bubble text); they are copied onto the entry too
#   round 9 (S1, G9-1; PLAN.md §spec S1, S6): bubbles and tags are booklet-drawn, their text centred by bk_centre:
#   ix.badge(page, b, drawing=None, at=None, priority=5, group=None, id=None) -> id
#         b = the S1 badge dict (marker_r9 mk_badge / an _MkText .badge: at, r_mm, fill, ring, ring_mm, text, pt,
#         bold, colour); at overrides b["at"] (drawing units). A text item role "badge" with those keys. A marker's
#         shapes passed to ix.layer become one badge item by themselves (the disc poly is kept, tagged badge_disc,
#         so a booklet that does not draw badges yet still shows it)
#   ix.tag(page, string, drawing=None, at=None, box_mm=None, fill=None, ring=None, ring_mm=0.0, size_pt=None,
#          bold=True, colour=None, priority=5, group=None, id=None) -> id     a plate / card head: role "tag"
#   ix_scale_token(item_id) -> u"{scale:<id>}"    a text, legend or list entry the booklet fills with that drawing's
#         printed scale label (ADDENDUM §0.7); sf_strip_widths leaves it as it is
#   ix.list(page, drawing, texts, numbered=True, anchors=None, id=None, group=None)   ordered text rows
#   ix.levels(page, drawing, levels, side="R", id=None, group=None)
#         levels = [(name, z_m)] (z on the drawing's y axis, m a.s.l. for sections); the booklet draws the level
#         markers (PLAN §3, Aras's sketch U04) and their "+43.71" values beside the drawing
#   ix.inset(page, parent, window, child, factor, id=None)   child = a drawing id of the zoom; window in parent units
#   (round 7 S1: ix.keymap removed, no callers; key maps come from common/keymap.py km_keymap + km_export_items)
#   ix.photo(page, file, crop=None, caption=None, source=None, id=None)
#   ix.chart(page, w_mm, h_mm, shapes, id=None)            a vector chart in its own mm box (y up)
#   ix.source(key, text, url, page=None)                   a Sources page row (texts cite it as {src:key})
#   ix.warn(page, kind, msg)                               a content check hit: WARNING line + orange + "warnings"
#   ix.save() -> path                                      writes items.json (UTF-8, 3 decimals), logs nothing itself
#   ix.summary() -> str                                    "items <script>: drawings n, texts n, ... -> <path>"
#
# ---- G6-9 groups (round 6, S2, 4 Nov 2026; Aras 17:50-17:51 "apply this to everything"): every exported shape dict
# carries "grp" = "<kind>/<element id>" (kind from IX_GRP_KINDS); the booklet passes it to write_pdf, which writes
# Drawing > kind > element as nested groups. Tag at the point of drawing, first match wins per shape:
#   1. markers in the shape list: ix_grp(kind, eid) -> ("grp", "kind/eid") opens, ix_grp_end() -> ("grp", None)
#      closes; ix_tag(kind, eid, shapes) -> [open] + shapes + [close]. Converters that rebuild tuples must pass
#      ("grp", ...) items through (xform.py does; page_stream ignores them, so sheets draw as before).
#   2. with ix_group(kind, eid): ...            every ix.layer call inside it (context manager)
#   3. ix.layer(D, name, shapes, grp="kind/eid")   the whole layer as one element
#   4. the layer name (IX_LAYER_KIND, e.g. "water", "figures", "proj_labels"): each shape its own element
#   5. none: the shape has no grp; the booklet's write_pdf puts it in "other" + one WARNING per drawing.
# Element ids: anything unique in the drawing, with the species/name first where there is one, e.g.
#   shapes += ix_tag("trees", u"%s %d" % (TREE_SPECIES[sp]["name"], i), pla_plan(sp, x, y, r))   (trees.py tree_grp)
IX_GRP_KINDS = ("trees", "buildings", "people", "plants", "water", "ground", "roads", "paths", "fields", "heritage",
                "hubs", "annotations", "cuts", "levels", "labels", "legend", "keymap", "frame", "other")
IX_LAYER_KIND = dict(ground="ground", bed="water", water="water", vegetation="plants", figures="people",
                     labels="labels", base_ground="ground", base_contours="ground", base_water="water",
                     base_names="labels", proj_water="water", proj_vegetation="plants", study="annotations",
                     proj_marks="annotations", proj_labels="labels", farms="fields", numbers="labels", chart="other",
                     base_fills="buildings", base_outlines="roads", structures="roads", paper="ground", frame="frame",
                     north="annotations")   # round 9 (A1 C7): the map / key-map layers that went to "other"
IX_CUR_GRP = []             # the open ix_group contexts (innermost last)


def ix_grp(kind, eid=None):
    """the marker that opens a group for the shapes after it"""
    return ("grp", u"%s/%s" % (kind, eid if eid is not None else kind))


def ix_grp_end():
    return ("grp", None)


def ix_tag(kind, eid, shapes):
    return [ix_grp(kind, eid)] + list(shapes or ()) + [ix_grp_end()]


def ix_layer_kind(name):
    return IX_LAYER_KIND.get(u"%s" % name) if name else None


class ix_group(object):
    """with ix_group("legend", "p04"): ix.layer(...)  -> every shape of those layers in that one element"""
    def __init__(self, kind, eid=None):
        self.g = ix_grp(kind, eid)[1]

    def __enter__(self):
        IX_CUR_GRP.append(self.g)
        return self.g

    def __exit__(self, *a):
        if IX_CUR_GRP:
            IX_CUR_GRP.pop()
        return False


IX_SCHEMA = "bergama-items/1"
IX_PT = 25.4 / 72.0
IX_KINDS = ("drawing", "text", "legend", "list", "level_column", "inset", "keymap", "photo", "chart", "source")
IX_TEXT_ROLES = ("title", "intro", "heading", "caption", "legend", "list_item", "note", "label", "level_value",
                 "badge", "source", "tag")                 # round 9 (S1): "tag" = plates, tags, card heads
IX_BADGE_KEYS = ("r_mm", "fill", "ring", "ring_mm", "text", "pt", "bold", "colour")   # round 9 (S1)


def ix_scale_token(item_id):
    """round 9 (S6, ADDENDUM §0.7): the token the booklet replaces with drawing item_id's printed scale label"""
    return u"{scale:%s}" % item_id


def _ix_r(v, nd=3):
    try:
        return round(float(v), nd)
    except Exception:
        return v


def _ix_is_pt(p):
    return isinstance(p, (list, tuple)) and len(p) >= 2 and isinstance(p[0], (int, float)) and \
        isinstance(p[1], (int, float))


class Ix(object):
    def __init__(self, folder, script, version):
        import time as _t
        self.folder, self.path = folder, None
        self.d = {"schema": IX_SCHEMA, "script": script, "version": version,
                  "run": _t.strftime("%Y-%m-%d %H:%M"), "units": "m", "pages": {}, "sources": {}, "warnings": []}
        self.ids, self._z, self._n = set(), {}, 0

    # -- bookkeeping
    def _id(self, want, kind):
        if want is None:
            self._n += 1
            want = "%s_%s_%d" % (self.folder[:12], kind[:3], self._n)
        want = u"%s" % want
        if want in self.ids:
            k = 2
            while "%s_%d" % (want, k) in self.ids:
                k += 1
            self.warn(None, "export", u"item id %r used twice: the second is %s_%d" % (want, want, k))
            want = "%s_%d" % (want, k)
        self.ids.add(want)
        return want

    def _put(self, page, item):
        self.d["pages"].setdefault(page or "any", []).append(item)
        return item

    def _item(self, page, kind, id_, role=None, priority=5, group=None, **kw):
        it = dict(id=self._id(id_, kind), page=page, kind=kind, role=role or kind, priority=int(priority),
                  group=group)
        it.update(kw)
        return self._put(page, it)

    def warn(self, page, kind, msg):
        line = u"WARNING " + u" ".join(u"%s" % p for p in (page, kind) if p) + u": %s" % msg
        if "wn_warn" in globals():
            line = wn_warn(page, kind, msg)
        self.d["warnings"].append(line)
        return line

    # -- drawings
    def drawing(self, id, page, extent, scale_pref=None, units="m", dkind="plan", north_deg=None, scale_bar=True,
                priority=1, group=None, fit=None, title=None, focus=None, frame=None, series=None):
        x0, y0, x1, y1 = [float(v) for v in extent]
        if x1 <= x0 or y1 <= y0:
            self.warn(page, "export", u"drawing %s has an empty extent %r" % (id, extent))
        sp = list(scale_pref) if scale_pref else (list(SF_SCALES) if "SF_SCALES" in globals() else
                                                   [200, 250, 500, 1000, 2000, 2500, 5000, 10000, 20000])
        D = self._item(page, "drawing", id, "drawing", priority, group, dkind=dkind, units=units,
                       extent=[_ix_r(x0), _ix_r(y0), _ix_r(x1), _ix_r(y1)],
                       scale_pref=None if units == "mm" else [int(v) for v in sp],
                       fit=list(fit) if fit else ([0.5, 2.0] if units == "mm" else None),
                       north_deg=north_deg, scale_bar=bool(scale_bar and units == "m"), layers=[], keep_areas=[],
                       anchors={}, title=title)
        if focus is not None:                              # round 9 (S6): the area an M map must show
            D["focus"] = [_ix_r(v) for v in focus]
        if frame is not None:                              # round 9 (S6): its R9_FRAMES key (+ the frame's mm)
            D["frame"] = u"%s" % frame
            wh = r9_wh(frame) if "r9_wh" in globals() else None
            if wh:
                D["frame_mm"] = [_ix_r(wh[0]), _ix_r(wh[1])]
        if series is not None:                             # round 9 (S6): one scale per series (ADDENDUM §0.6)
            D["series"] = u"%s" % series
        self._z[D["id"]] = 0
        return D

    def _shape(self, s, k, o):
        """one common-module shape tuple -> a schema shape dict (None for text and unknown kinds)"""
        def P(p):
            return [_ix_r(o[0] + k * p[0]), _ix_r(o[1] + k * p[1])]
        t = s[0]
        if t == "poly":
            if s[1] and not _ix_is_pt(s[1][0]):                       # page item: rings, fill, stroke, lw, dash,
                rings = [list(r) for r in s[1]]                       # stripes, alpha
                fill, stroke = s[2], (s[3] if len(s) > 3 else None)
                lw = s[4] if len(s) > 4 else 0.0
                dash = s[5] if len(s) > 5 else None
                stripes = s[6] if len(s) > 6 else None
                alpha = s[7] if len(s) > 7 else None
            else:                                                     # shape: ring, fill, stroke, lw, alpha, holes
                rings = [list(s[1])] + [list(R) for R in (s[6] if len(s) > 6 and s[6] else ()) if len(R) >= 3]
                fill, stroke = s[2], (s[3] if len(s) > 3 else None)
                lw = s[4] if len(s) > 4 else 0.0
                alpha = s[5] if len(s) > 5 else None
                dash, stripes = None, None
            rings = [[P(p) for p in r] for r in rings if len(r) >= 3]
            if not rings:
                return None
            return dict(t="poly", rings=rings, fill=fill or None, stroke=stroke or None,
                        width_pt=_ix_r((lw or 0.0) / IX_PT), dash_pt=[_ix_r(v / IX_PT) for v in dash] if dash else None,
                        opacity=alpha, _stripes=bool(stripes))
        if t == "line":
            if len(s[1]) < 2:
                return None
            dash = s[4] if len(s) > 4 else None
            return dict(t="line", pts=[P(p) for p in s[1]], stroke=s[2], width_pt=_ix_r((s[3] or 0.0) / IX_PT),
                        dash_pt=[_ix_r(v / IX_PT) for v in dash] if dash else None, cap=s[5] if len(s) > 5 else 1)
        if t == "circle":
            return dict(t="circle", c=P((s[1], s[2])), r=_ix_r(k * s[3]), fill=s[4] or None,
                        stroke=(s[5] if len(s) > 5 else None) or None,
                        width_pt=_ix_r(((s[6] if len(s) > 6 else 0.0) or 0.0) / IX_PT))
        if t == "image":
            x, y, w, h, f = s[1:6]
            clip = s[8] if len(s) > 8 else None
            return dict(t="image", box=P((x, y)) + P((x + w, y + h)), file=f, opacity=s[6] if len(s) > 6 else None,
                        flip=bool(s[7]) if len(s) > 7 else False,
                        clip=(P(clip[:2]) + P(clip[2:4])) if clip else None)
        return None

    def _grp_ok(self, D, g):
        """g with a known kind (an unknown kind becomes "other", one WARNING per kind and drawing)"""
        if not g:
            return None
        k_, _s, e_ = (u"%s" % g).partition("/")
        if k_ in IX_GRP_KINDS:
            return g
        seen = D.setdefault("_grp_bad", [])
        if k_ not in seen:
            seen.append(k_)
            self.warn(D["page"], "groups", u"%s: group kind %r unknown, written as other (kinds: %s)" % (
                D["id"], k_, u", ".join(IX_GRP_KINDS)))
        return u"other/%s" % (e_ or k_)

    def layer(self, D, name, shapes, z=None, k=1.0, origin=(0.0, 0.0), grp=None):
        out, texts, hatch = [], 0, 0
        mark = None                                       # G6-9: the open ("grp", ...) marker in this list
        ctx = IX_CUR_GRP[-1] if IX_CUR_GRP else None
        lk = ix_layer_kind(name)
        for s in shapes or ():
            if not s:
                continue
            if s[0] == "grp":
                mark = s[1] if len(s) > 1 else None
                continue
            if s[0] == "text":
                self._text_shape(D, s, k, origin)
                texts += 1
                continue
            sh = self._shape(s, float(k), origin)
            if sh is None:
                continue
            if getattr(s, "mk_badge", False):             # round 9 (S1): a marker's disc, also inside its badge
                sh["badge_disc"] = True
            if sh.pop("_stripes", False):
                hatch += 1
            g = mark or ctx or grp or (u"%s/%s %d" % (lk, name, len(out) + 1) if lk else None)
            if g:
                sh["grp"] = self._grp_ok(D, g)
            out.append(sh)
        if hatch:
            self.warn(D["page"], "hatch", u"%s layer %s: %d hatch fill(s) dropped (G-R5-4.1 solid colours only)" % (
                D["id"], name, hatch))
        if z is None:
            self._z[D["id"]] = self._z.get(D["id"], 0) + 1
            z = self._z[D["id"]]
        D["layers"].append(dict(z=z, name=name, shapes=out))
        return len(out), texts

    def _text_shape(self, D, s, k, o):
        b = getattr(s, "badge", None)
        if b:                                              # round 9 (S1): a marker's glyph -> ONE badge item
            self.badge(D["page"], b, drawing=D["id"], at=(o[0] + k * float(b["at"][0]), o[1] + k * float(b["at"][1])),
                       group=D.get("group"))
            return
        if isinstance(s[2], (tuple, list)):
            x, y = s[2][0], s[2][1]
            tail = list(s[3:])
        else:
            x, y = s[2], s[3]
            tail = list(s[4:])
        size_mm = float(tail[0]) if tail else 2.0
        al = tail[3] if len(tail) > 3 and tail[3] else "L"
        self.text(D["page"], s[1], "label", drawing=D["id"], at=(o[0] + k * x, o[1] + k * y),
                  size_pt=size_mm / IX_PT, bold=bool(tail[2]) if len(tail) > 2 else False,
                  colour=tail[1] if len(tail) > 1 and isinstance(tail[1], str) else None,
                  positions=["=" + str(al)] + ["E", "NE", "N", "NW", "W", "SW", "S", "SE"], group=D.get("group"))

    def keep(self, D, geom, kind="keep", name=None):
        g = list(geom)
        if len(g) == 4 and not hasattr(g[0], "__len__"):
            g = [[g[0], g[1]], [g[2], g[1]], [g[2], g[3]], [g[0], g[3]]]
        D["keep_areas"].append(dict(kind=kind, name=name, pts=[[_ix_r(p[0]), _ix_r(p[1])] for p in g]))

    def anchor(self, D, name, xy):
        D["anchors"][name] = [_ix_r(xy[0]), _ix_r(xy[1])]

    # -- texts and the rest
    def text(self, page, string, role="label", drawing=None, at=None, size_pt=None, bold=None, colour=None,
             short_forms=(), side_list_ok=True, justify=None, positions=None, priority=5, group=None, id=None,
             min_pt=None, box=None):
        if role not in IX_TEXT_ROLES:
            self.warn(page, "export", u"text role %r unknown (taken as note): %r" % (role, (u"%s" % string)[:80]))
            role = "note"
        if "names_fix" in globals():                       # G-R4-11 / G-R5-11: proper names through the names table
            try:
                string = names_fix(string)                                                     # noqa: F821
            except Exception:
                pass
        if "sf_strip_widths" in globals():                 # G-R5-4.6 (S3): no width in any exported text
            string = sf_strip_widths(string, page)                                             # noqa: F821
            if not (u"%s" % string).strip():
                return None
        pt0, b0, _ld, c0 = grid_role(role) if "grid_role" in globals() else (5.0, False, 1.3, "4A3F35")
        it = self._item(page, "text", id, role, priority, group, string=u"%s" % string,
                        anchor=None if drawing is None else dict(drawing=drawing,
                                                                 pt=None if at is None else [_ix_r(at[0]),
                                                                                             _ix_r(at[1])]),
                        size_pt=_ix_r(size_pt if size_pt is not None else pt0, 2),
                        min_pt=float(min_pt if min_pt is not None else (GRID_MIN_PT if "GRID_MIN_PT" in globals()
                                                                       else 4.0)),
                        bold=b0 if bold is None else bool(bold), colour=colour or c0,
                        short_forms=[u"%s" % t for t in short_forms or ()], side_list_ok=bool(side_list_ok),
                        justify=(role in ("intro", "caption", "note", "list_item", "source")) if justify is None
                        else bool(justify), positions=list(positions) if positions else None)
        if box:                                            # v45 (masterplan): a label box, e.g. dict(fill, alpha, stroke)
            it["box"] = dict(box)
        return it["id"]

    def badge(self, page, b, drawing=None, at=None, priority=5, group=None, id=None):
        """round 9 (S1): one bubble: a text item role "badge" carrying the S1 badge keys; the booklet draws the disc
        (fill, ring, ring_mm, r_mm) and centres the glyph on `at` with bk_centre"""
        p = at if at is not None else b.get("at")
        tid = self.text(page, b["text"], "badge", drawing=drawing, at=p, size_pt=b.get("pt"), bold=b.get("bold", True),
                        colour=b.get("colour"), positions=["=MC"], priority=priority, group=group, id=id)
        if tid is None:
            return None
        it = [x for x in self.d["pages"][page or "any"] if x["id"] == tid][-1]
        for k_ in IX_BADGE_KEYS:
            if k_ in b:
                it[k_] = _ix_r(b[k_]) if isinstance(b[k_], float) else b[k_]
        it["at"] = None if p is None else [_ix_r(p[0]), _ix_r(p[1])]
        return tid

    def tag(self, page, string, drawing=None, at=None, box_mm=None, fill=None, ring=None, ring_mm=0.0, size_pt=None,
            bold=True, colour=None, priority=5, group=None, id=None):
        """round 9 (S1): a plate / tag / card head: a text item role "tag" with box_mm [w, h] (None = the booklet
        sizes it to the text), fill, ring, ring_mm; the booklet draws the box and centres the text with bk_centre"""
        tid = self.text(page, string, "tag", drawing=drawing, at=at, size_pt=size_pt, bold=bold, colour=colour,
                        positions=["=MC"], priority=priority, group=group, id=id)
        if tid is None:
            return None
        it = [x for x in self.d["pages"][page or "any"] if x["id"] == tid][-1]
        it.update(box_mm=None if box_mm is None else [_ix_r(box_mm[0]), _ix_r(box_mm[1])], fill=fill, ring=ring,
                  ring_mm=_ix_r(ring_mm or 0.0))
        return tid

    def _tid(self, page, t, role, group):
        if isinstance(t, dict) and "id" in t:
            return t["id"]
        if isinstance(t, str) and t in self.ids:
            return t
        return self.text(page, t, role, group=group)

    def legend(self, page, drawing, entries, title=None, id=None, group=None):
        ents = []
        for sw, t in entries:
            tid = self._tid(page, t, "legend", group)
            if tid is not None:                            # a text that was only a width is gone (G-R5-4.6)
                e_ = dict(swatch=dict(sw), text=tid)
                for k_ in ("cat", "rank", "badge"):        # round 9 (S6): hue table category, rank, bubble text
                    if k_ in sw:
                        e_[k_] = sw[k_]
                ents.append(e_)
        return self._item(page, "legend", id, "legend", 3, group, drawing=drawing, entries=ents,
                          title=None if title is None else self._tid(page, title, "heading", group))["id"]

    def list(self, page, drawing, texts, numbered=True, anchors=None, id=None, group=None):
        rows = [r for r in (self._tid(page, t, "list_item", group) for t in texts) if r is not None]
        return self._item(page, "list", id, "list", 4, group, drawing=drawing, items=rows, numbered=bool(numbered),
                          anchors=[[_ix_r(a[0]), _ix_r(a[1])] if a else None for a in anchors] if anchors else None)["id"]

    def levels(self, page, drawing, levels, side="R", id=None, group=None):
        lv = [dict(name=u"%s" % n, z=_ix_r(z, 3)) for n, z in levels]
        return self._item(page, "level_column", id, "level_column", 2, group, drawing=drawing, levels=lv,
                          side=side)["id"]

    def inset(self, page, parent, window, child, factor, id=None):
        return self._item(page, "inset", id, "inset", 2, None, parent=parent, window=[_ix_r(v) for v in window],
                          child=child, factor=float(factor))["id"]

    def photo(self, page, file, crop=None, caption=None, source=None, id=None):
        cap = None if caption is None else self._tid(page, caption, "caption", None)
        return self._item(page, "photo", id, "photo", 2, None, file=file, crop=list(crop) if crop else None,
                          caption=cap, source=source)["id"]

    def chart(self, page, w_mm, h_mm, shapes, id=None):
        D = self.drawing(id, page, (0.0, 0.0, w_mm, h_mm), units="mm", dkind="chart", scale_bar=False,
                         fit=(0.75, 1.5))
        self.layer(D, "chart", shapes)
        D["kind_note"] = "chart"
        return D["id"]

    def source(self, key, text, url, page=None):
        self.d["sources"][key] = dict(text=text, url=url)
        if page:
            self._item(page, "source", "src_" + key, "source", 9, None, key=key)

    # -- out
    def save(self):
        import json as _j
        for its in self.d["pages"].values():               # G6-9 bookkeeping key, not part of the schema
            for it in its:
                it.pop("_grp_bad", None)
        d_ = bg_booklet(self.folder)
        os.makedirs(d_, exist_ok=True)
        self.path = os.path.join(d_, "items.json")
        with open(self.path, "w", encoding="utf-8") as f:
            _j.dump(self.d, f, ensure_ascii=False, separators=(",", ":"))
        return self.path

    def summary(self):
        n = {}
        for its in self.d["pages"].values():
            for it in its:
                n[it["kind"]] = n.get(it["kind"], 0) + 1
        return u"items %s: %s -> %s" % (self.d["script"], u", ".join(u"%s %d" % kv for kv in sorted(n.items())),
                                         self.path or u"(not saved)")

# ================================================================ v22 key map: p12's four cuts W1-W4 (G7-3, round 7 S5)
# Round 7: THE key map module (common/keymap.py v4 km_keymap = SON page8 "Where each street is cut", S1) at the page's
# SON key-map frame PS_KM_MM = SON page13's key-map size (PLAN §3 row 12: 109.2 x 22.0 mm at [296.8, 27.0], top right).
# Map window = the module's own (study rings + cuts fill the frame); no box, no fitting. North on the LEFT (outside the
# frame, in the free room above the panel grid: at the right it would pass the 406 mm margin). No heading (SON13 none).
# Only W1-W4, each looking downstream (looks -1). The booklet places it at 1:1; the script draws nothing of it.
PS_KM_MM = (109.2, 22.0)              # v22 SON page13 key-map frame; v24: only the fallback when frames_r9 has no p12.2
PS_KM_FRAME = "p12.2"                 # v24 (round 9, G9-5 / S4): the key map's R9 frame, 106 x 22 mm at (300, 28)


def ps_keymap_items(ix, page, cids, log):
    """the page's key map as items added to ix; returns the drawing id or None (WARNING, never a stop).
    v24 (round 9, S4): drawn at its R9 frame (km_keymap frame_key, fit = 1; north inside the top-right corner, so
    north_side is gone), then the one key-map legend (km_legend_export -> "<keymap id>_legend", R9 frame p12.7) and
    the names line of this map (key-map places = the names table's km rows, KM_NAMES n_places at most)"""
    wh = r9_wh(PS_KM_FRAME) if "r9_wh" in globals() else None
    w_, h_ = wh or PS_KM_MM
    try:
        km = km_keymap(page, cuts=list(cids), w_mm=w_, h_mm=h_, heading=None, log=log,
                       looks=dict((c, -1) for c in cids), frame_key=PS_KM_FRAME)
        its = km_export_items(km, page, item_id=u"ps_keymap_%s" % page, priority=6)
    except Exception as ex:
        ix.warn(page, "keymap", u"key map not made (%s: %s)" % (type(ex).__name__, ex))
        return None
    for it in its:                                   # the module's schema dicts go in as they are (ids registered)
        it["id"] = ix._id(it["id"], it.get("kind", "item"))
        if it.get("anchor") and it["anchor"].get("drawing"):
            it["anchor"]["drawing"] = its[0]["id"]
        if it.get("kind") == "keymap":
            it["drawing"] = its[0]["id"]
        ix._put(page, it)
    did = its[0]["id"]
    its[0]["frame"] = PS_KM_FRAME                    # v24 (S6): its R9 frame key + size, as Ix.drawing(frame=) writes
    its[0]["frame_mm"] = [round(float(w_), 3), round(float(h_), 3)]
    log.append(u"frame size %s %dx%d (%s: key map drawn at %.1f x %.1f mm, fit 1)" % (
        did, round(w_), round(h_), PS_KM_FRAME, w_, h_))
    try:
        km_legend_export(ix, km, page, item_id=did)  # v24 (S4): THE key-map legend, id "<did>_legend"
    except Exception as ex:
        ix.warn(page, "keymap", u"key-map legend not made (%s: %s)" % (type(ex).__name__, ex))
    for m_ in km.get("missing") or []:
        log.append(u"FLAG %s key map: %s not drawn" % (page, m_))
    log.extend(ps_keymap_names(page, km))
    return did


def ps_keymap_names(page, km):
    """v24 (round 9, PLAN §Q9 / NAMES_r9.md): the names line of the key map, `names <page> keymap n=<drawn> of <in
    frame>`: in frame = the names table's key-map places (keymap_places, the table's own spellings) whose point lies
    inside the key-map frame; drawn = the ones km_street_names set (it sets at most KM_NAMES n_places); the rest
    `FLAG names <page> keymap no room (<n>): ...` (never dropped silently)"""
    kp = globals().get("keymap_places")
    T = km.get("T")
    w_, h_ = float(km.get("w_mm") or 0.0), float(km.get("h_mm") or 0.0)
    inw = []
    if callable(kp) and callable(T):
        for n_, p_, _k in kp(km.get("box")):
            x_, y_ = T(p_)
            if 0.0 <= x_ <= w_ and 0.0 <= y_ <= h_ and n_ not in inw:
                inw.append(n_)
    drawn = [l_["string"] for l_ in km.get("labels") or [] if l_.get("kind") == "place"]
    out = [u"names %s keymap n=%d of %d" % (page, len(drawn), len(inw))]
    left = [n_ for n_ in inw if n_ not in drawn]
    if left:
        out.append(u"FLAG names %s keymap no room (%d): %s" % (page, len(left), u", ".join(left)))
    return out

# ================================================================ v21 booklet items (v21: labels as items, no declutter): p12 "The proposals in section" (round 6, S6)
# BRIEF row 12, Q9, P-12, P-1: ONE page = refs/targets/r06_S02 (the 28 Oct 4-in-1 page). Language: SKETCH (BRIEF §3:
# not to scale, thick black ground line, flat beige soil, flat blue water bands, numbered circles on the element they
# name, short captions, few small figures, simple tree blobs). Restored from commit f93d84b (proposal sections v8.1:
# draw_concept, declutter, sections, the 2 x 2 sheet) and data/SKETCH_SRC.py, now exported as booklet items:
#   ps_panel_1 ... ps_panel_4   one scale-free drawing each (units "mm", all four the SAME extent PS_PANEL_MM and the
#                               same factor, so the booklet prints them at one size), its title (heading) + purpose (note)
#   ps_legend_strip             one shared legend, hue table categories (G6-6)
#   ps_keymap_p12               W1-W4 key map, km_keymap at SON13's frame 109.2 x 22.0 (v22, G7-3), top right
#   ps_title, ps_caption        page title; caption "... 1-11 as in Collect, clean, hold" (P7)
# Numbers 1-11 = the 28 Oct element numbers (f93d84b water board CHAIN), which CCH_STEPS must equal (S1).
PS_PAGE = "p12"                                       # round 6 page id (PLAN §2.1)
PS_HEAD_MM = 4.5 + 5.0 * PT * 1.3 + 1.0              # v24: the booklet's box head over a panel (BK v37 _bk_head_h: number +
#   title row BK_HEAD_H 4.5 mm, the purpose caption at the caption role 5 pt x 1.3 lead (one line: 95-110 characters
#   at 5 pt, about 100 mm, under the 195 mm width), 1 mm gap)
PS_PANEL_FRAMES = ("p12.3", "p12.4", "p12.5", "p12.6")  # v24 (round 9, R9_FRAMES): panels 1-4, 195 x 103 mm each
_PS_WH = (r9_wh("p12.3") if "r9_wh" in globals() else None) or (195.0, 103.0)
PS_PANEL_MM_R9 = (_PS_WH[0], round(_PS_WH[1] - PS_HEAD_MM, 2))   # v24: 195 x 95.2 mm, the drawing under the head
PS_PANEL_MM = (194.8, 92.0)                           # v22 (round 7, layout r06_S02, PLAN §3 row 12): each panel's
#   drawing at its print size, mm. Width = r06_S02 panel width 194.8 (2 columns 13.7-208.5 / 211.2-406.0, gap 2.7).
#   Height: grid y 51 (under the key map, PLAN §3) to 262 (caption + legend strip under it, r06_S02 y 264.5-274.2)
#   = 211 mm, less one row gap 2.3 = 2 rows of 104.3; less the title row (~6.5) and purpose row (~5.5) = 92.0
PS_LBL_PT = 7.0                                       # smallest word at that size (the 28 Oct page's 7 pt; G6-7 floor 4)
PS_PANEL_MM = PS_PANEL_MM_R9                          # v24 (round 9, G9-2 F / d5): drawn at the R9 frame (fit about 1)
PS_FIT = (1.0, 1.0)                                   # v22 (BRIEF §3 L1): printed at exactly PS_PANEL_MM, never fitted
BK_SOURCES = [("rhs_lavender", u"RHS, Lavender growing guide (no soil that becomes waterlogged over winter)",
               u"https://www.rhs.org.uk/Advice/profile?pid=127"),
              ("ecocrop_olive", u"FAO Ecocrop, Olea europaea (will not tolerate waterlogged soils)",
               u"https://ecocrop.apps.fao.org/ecocrop/srv/en/cropView?id=1553"),
              ("icomos_2014", u"ICOMOS 2014, Evaluation No 1457, Pergamon and its Multi-Layered Cultural Landscape",
               u"https://whc.unesco.org/document/152724")]
# the sketches' CITE keys -> Sources keys; None = an internal source (course survey, concept record, cards, zone base):
# no mark (booklet rule: public sources only). The [n] the 28 Oct page printed become {src:key} (BRIEF §0 DATA).
PS_CITE = {"levels": "levels", "plane": "icomos_2014", "plants": "rhs_lavender", "rain": "ps_rain",
           "gauges": "ps_gauges", "survey": None, "concept": None, "hubs": None, "hamam": None, "garden": None,
           "zones": None}
PS_SRC_EXTRA = [("ps_rain", u"MGM 17742 Bergama, monthly rain, climate normals 1991-2020 (WMO)"),
                ("ps_gauges", u"DSİ stream gauges D04A053 and D04A063, yearbooks 2016-2021")]


def _tr_up(s):
    """Turkish-aware capitals for titles (i -> İ, ı -> I)"""
    return s.replace(u"i", u"İ").replace(u"ı", u"I").upper()


def ps_panels():
    """the four panels: (key, sketch level cut, title, purpose). Titles as BRIEF row 12, bridges by their names"""
    k4, k5 = bridge_name("K4", short=True), bridge_name("K5", short=True)
    return [("up", "W1", u"1 · UPSTREAM ENTRY",
             u"Winter runoff: cleaned in reed basins, held in the terrace basins, given back in summer as the strip"),
            ("k4", "W2", u"2 · K4 BRIDGE (%s) · WALKING HUB" % _tr_up(k4),
             u"Q500 tops today's bank: dry hub square above it, floodable sub-hub in the bed, steps between"),
            ("k5", "W3", u"3 · K5 BRIDGE (%s) · DEMETER'S GARDEN + WALKING HUB" % _tr_up(k5),
             u"Bank tops stay dry: garden and hub square · bed: stream commons = sub-hub, floods in winter"),
            ("down", "W4", u"4 · DOWNSTREAM REACH",
             u"Clean water arrives from upstream: floodable planting + boardwalk, surplus to farmland")]


SKETCH_FN = {"up": "concept_aras_sketch", "k4": "concept_begum_sketch", "k5": "concept_k5_sketch",
             "down": "concept_nil_sketch"}


def _ps_hx(code, rank):
    """a hue table colour (common/hues.py, G6-6) as the engine's (r, g, b)"""
    h = hue(code, rank).lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def ps_engine_colours(E):
    """v20 (G6-6, P-3, P-5): every colour the legend keys comes from the hue table; red leaves the page"""
    E["W_EXT"] = _ps_hx("WAT", 1)                     # summer strip, Q500 line and words
    E["W_WIN"] = _ps_hx("WAT", 2)                     # winter water
    E["W_SUM"] = _ps_hx("WAT", 3)
    E["SITE_WATER_D"] = _ps_hx("WAT", 2)              # flow arrows, rain strokes
    E["SITE_FLOOD"] = _ps_hx("WAT", 4)                # the winter pictogram's cloud
    E["FLOOD_WASH"], E["FLOOD_ALPHA"] = _ps_hx("WAT", 4), None     # reach of the design flood: the WAT tint, solid
    E["REED"] = _ps_hx("GRN", 3)                      # reeds and planting bands
    E["REED_HEAD"] = _ps_hx("GRN", 2)
    E["SITE_TREE"] = (_ps_hx("GRN", 4), _ps_hx("GRN", 3), _ps_hx("GRN", 2))   # tree blobs: light, mid, shadow
    E["SITE_TRUNK"] = _ps_hx("CTX", 2)
    E["DRY_WW"] = _ps_hx("WW", 3)                     # dry-top terraces over the basins (P-15 name)
    E["SPILL"] = _ps_hx("WW", 2)                      # a full basin spills to the next
    E["FAILSAFE_C"] = _ps_hx("WW", 1)
    E["DRY_PUB"] = _ps_hx("PUB", 3)                   # hub square + steps
    E["SUBHUB_C"] = _ps_hx("PUB", 2)                  # the sub-hub floor in the bed
    E["DRY_AGR"] = _ps_hx("AGR", 3)                   # Demeter's Garden
    E["FARM_C"] = _ps_hx("AGR", 1)                    # garden plants, surplus to farmland
    E["CAFE_C"] = _ps_hx("AGR", 4)
    E["ROUTE"] = _ps_hx("MOV", 2)                     # walk hub square -> sub-hub
    E["BOARD_C"] = _ps_hx("MOV", 3)                   # boardwalk
    E["ROAD"] = _ps_hx("CTX", 1)
    E["WALL_C"] = _ps_hx("CTX", 3)                    # channel wall kept
    E["STONE_HATCH"] = _ps_hx("CTX", 2)               # bridges behind (dashed)
    E["HOUSE_WALL"], E["HOUSE_ROOF"] = _ps_hx("CTX", 4), _ps_hx("CTX", 3)
    E["HER_C"] = _ps_hx("HER", her_rank(u"Tabaklar Hamamı"))   # r9 (S5): Tabaklar Hamamı = other historic building, r3
    E["HERITAGE"] = E["HER_C"]
    E["ACCENT"] = _ps_hx("MOV", 2)


def ps_legend_entries():
    """G6-6: the strip's entries, category hue + rank, sorted by category (legend_group); each keys a drawn colour"""
    ent = [("WAT", 2, dict(kind="fill", colour=hue("WAT", 2)), u"winter water"),
           ("WAT", 1, dict(kind="fill", colour=hue("WAT", 1)), u"summer strip"),
           ("WAT", 4, dict(kind="fill", colour=hue("WAT", 4), stroke=hue("WAT", 2)),      # P-4: tint outlined
            u"reach of the design flood (Q500)"),
           ("WW", 3, dict(kind="fill", colour=hue("WW", 3)), u"dry-top terraces over the basins"),
           ("GRN", 3, dict(kind="fill", colour=hue("GRN", 3)), u"reeds and planting"),
           ("AGR", 3, dict(kind="fill", colour=hue("AGR", 3)), u"Demeter's Garden"),
           ("MOV", 2, dict(kind="dash", colour=hue("MOV", 2), width_pt=1.1, dash_pt=[3.0, 1.5]),
            u"walk from the hub square to the sub-hub"),
           ("MOV", 3, dict(kind="fill", colour=hue("MOV", 3)), u"boardwalk"),
           ("PUB", 2, dict(kind="fill", colour=hue("PUB", 2)), u"sub-hub floor"),
           ("PUB", 3, dict(kind="fill", colour=hue("PUB", 3)), u"hub square and steps")]
    return [(e[2], e[3]) for e in legend_group(ent)]


def ps_q_text(log):
    """the Q500 words of each panel, read live from the level table (BRIEF §0 DATA: never the 28 Oct numbers).
    up / k5 / down: "Q500 +<level> m · <depth over the bed> m" + whether it stays inside the banks (both bank tops);
    k4: the sketch's words (the K4 panel is drawn at the bridge; W2 lies downstream of it), checked against W2."""
    out = {}
    for key, cid in (("up", "W1"), ("k5", "W3"), ("down", "W4"), ("k4", "W2")):
        q, d = level(cid, "q500"), level_flood_depth(cid, "q500")
        tops = [t for t in (level(cid, "top", "NE"), level(cid, "top", "SW")) if t is not None]
        inside = bool(tops) and q is not None and q <= min(tops)
        mk = u" {src:levels}"
        if key == "k4":
            out[key] = u"Q500 over today's bank" + mk + u"\nhub square above it"
            if inside:
                log.append(u"FLAG %s k4 panel: the level table puts W2's Q500 (+%.2f) under both bank tops %s; the "
                           u"sketch says it tops today's bank (drawn at the K4 bridge, upstream of W2)" % (
                               PS_PAGE, q, tops))
            continue
        if q is None or d is None:
            out[key] = u"Q500" + mk
            log.append(u"FLAG %s %s: no Q500 / bed in the level table: level words left out" % (PS_PAGE, cid))
            continue
        out[key] = u"Q500 +%.2f m · %.2f m over the bed%s\n%s" % (
            q, d, mk, u"inside the banks" if inside else u"over the lower bank top")
        log.append(u"%s %s Q500 words from LEVELS %s: q500 %.2f, bed depth %.2f, bank tops %s -> %s" % (
            PS_PAGE, key, cid, q, d, tops, u"inside" if inside else u"over"))
    return out


def ps_cite(key):
    k = PS_CITE.get(key)
    return u"{src:%s}" % k if k else u""


def draw_concept(which, log):
    """v8.1 draw_concept (f93d84b), form A. Returns (Page, kinds, groups): kinds[i] = (sub, element) of item i,
    groups[i] = its label group (v21: no declutter, every item kept)"""
    E = sketch_engine()
    E["FORM"] = "A"
    del E["ZP"][:]
    E["KINDS"].clear()
    E["ORDER"][0] = 0
    E["GROUP"][0] = 0
    E["NEXT_G"][0] = 0
    E["NEXT_E"][0] = 0
    E["ELEM"][0] = None
    k = E["TXT_K"][0]

    def NODE(o, x, y, n):
        tmp = Page(0, 0)
        node(tmp, o[0] + x, o[1] + y, n, "A", 2.6 * k)
        E["NEXT_G"][0] += 1
        E["GROUP"][0] = -E["NEXT_G"][0]                # an element number never moves; labels keep off it
        pe = E["elem_open"]("annotations", u"number %d" % n)
        for it in tmp.items:
            E["SUB"][0] = "numbers"
            E["_put"](it, E["Z_TEXT"])
        E["elem_close"](pe)
        E["GROUP"][0] = 0
    E["NODE"] = NODE
    E["CITE"] = ps_cite
    E[SKETCH_FN[which]]()
    srt = sorted(E["ZP"], key=lambda e: (e[0], e[1]))
    kinds = [E["KINDS"].get(o_, ("other", None)) for _, o_, _, _ in srt]
    pg = Page(0, 0)
    pg.items = [it for _, _, it, _ in srt]
    # v21 (LAYOUT PLAN §3.1, Aras 4 Nov 19:18): nothing is moved or left out here; every word goes to the booklet
    # at its drawn point (label group kept: g > 0 = one label's lines, < 0 = an element number, never moved)
    return pg, kinds, [g for _, _, _, g in srt]


def ps_sections(log):
    """v8.1 sections(): the four sketches at ONE common factor s (the largest at which each fits PS_PANEL_MM); their
    words raised (TXT_K, up to 4 tries) until the smallest prints >= PS_LBL_PT at the design size.
    v24 (round 9, BRIEF §5 p12 "each at the largest size that fits its 195 x 103 cell"): then each sketch gets its
    own factor sk[key] >= s, the largest at which it fits PS_PANEL_MM (its words only grow).
    Returns ({key: (Page, kinds)}, s, sk)."""
    E = sketch_engine()
    E["TXT_K"][0] = 1.0
    W, H = PS_PANEL_MM
    for _ in range(4):
        parts = dict((k, draw_concept(k, log)) for k in SKETCH_FN)
        s = min(min(W / max(b[2] - b[0], 1e-6), H / max(b[3] - b[1], 1e-6))
                for b in (items_bbox(p[0].items) for p in parts.values()))
        small = min(it[4] for p in parts.values() for it in p[0].items
                    if it[0] == "text" and it[5] != COL["white"])        # white = digits inside the numbers
        pt = small * s / PT
        if pt >= PS_LBL_PT - 0.05:
            break
        E["TXT_K"][0] *= PS_LBL_PT / pt * 1.02
    log.append(u"%s sections: one factor %.3f mm per sketch unit; words x%.2f; smallest word %.1f pt at the design "
               u"size %.0f x %.0f mm" % (PS_PAGE, s, E["TXT_K"][0], pt, W, H))
    sk = {}
    for k_, p_ in parts.items():                      # v24: each panel the largest that fits its box
        b_ = items_bbox(p_[0].items)
        sk[k_] = max(s, min(W / max(b_[2] - b_[0], 1e-6), H / max(b_[3] - b_[1], 1e-6)))
        log.append(u"%s sections: panel %s factor %.3f (x%.2f the common one), sketch %.1f x %.1f mm in %.1f x %.1f" % (
            PS_PAGE, k_, sk[k_], sk[k_] / max(s, 1e-9), sk[k_] * (b_[2] - b_[0]), sk[k_] * (b_[3] - b_[1]), W, H))
    return parts, s, sk


PS_SUB_KIND = {"ground": "ground", "ground lines": "ground", "tiers": "ground", "terraces": "ground", "wall": "other",
               "wall lines": "other", "water": "water", "water lines": "water", "rain": "water", "flood": "water",
               "flood lines": "levels", "planting": "plants", "people": "people", "context": "buildings",
               "garden": "buildings", "road": "roads", "hub route": "paths", "boardwalk": "paths", "sub-hub": "hubs",
               "arrows": "annotations", "sun": "annotations", "season": "annotations", "fail-safe": "annotations",
               "dimensions": "annotations", "zones": "annotations", "numbers": "annotations", "labels": "labels",
               "text": "labels", "idea": "labels", "K4 bridge (existing)": "other", "K5 bridge (existing)": "other"}


def _ps_layers(ix, D, items, kinds):
    """G6-9: consecutive items of one element = one layer tagged grp "<kind>/<element>" (S2 Ix.layer grp=); draw order
    kept. Returns {kind: elements} for the log."""
    runs, cnt = [], {}
    for it, (sub, el) in zip(items, kinds):
        if el:                                        # a named element (tree, person, text, number, house)
            key = (el[0], el[1])
            if runs and runs[-1][0] == key and runs[-1][2]:
                runs[-1][1].append(it)
                continue
        else:                                         # unnamed: consecutive items of one kind = one element
            kind = PS_SUB_KIND.get(sub, "other")
            if runs and not runs[-1][2] and runs[-1][0][0] == kind:
                runs[-1][1].append(it)
                continue
            key = (kind, u"%s %d" % (sub, len(runs) + 1))
        runs.append([key, [it], bool(el)])
    for (kind, eid), its, _ in runs:
        cnt.setdefault(kind, set()).add(eid)
        nm = u"%s/%s" % (kind, eid)
        try:
            ix.layer(D, nm, its, grp=nm)
        except TypeError:                             # item_export without S2's grp (before the round 6 merge)
            ix.layer(D, nm, its)
    return dict((k, len(v)) for k, v in cnt.items())


PS_BADGES = [0]                                       # v24: badges exported this run (log `centre p12 badges n=`)


def ps_label_items(ix, D, did, lbl):
    """v21 (LAYOUT PLAN §3.1-2): every line of a sketch label = one label item of panel D at its drawn point (units
    mm), drawn alignment first, then the ring. Lines of one label share the id stem "<did>_lbl_<g>_" (n = line,
    from 1, top down) so the booklet can keep them together. An element number's digit (group < 0) = role "badge"
    (booklet bk_badges: stays on its disc, never moved), id "<did>_num_<digit>". Returns (labels, lines)."""
    n_line, seen = {}, []
    for t, g in lbl:
        _, txt, x, y, size, colour, bold, al = t[:8]
        if not (u"%s" % txt).strip():
            continue
        if g < 0:
            nid = u"%s_num_%s" % (did, txt)
            k_ = 2
            while nid in ix.ids:                      # the same number twice in one panel: _2, _3 (no export warning)
                nid = u"%s_num_%s_%d" % (did, txt, k_)
                k_ += 1
            # v24 (round 9, G9-1 / S1): ONE badge item at the disc's centre (node(): digit baseline = centre -
            # size x CAP / 2, digit size = radius x PS_NODE_FS, the filled disc PS_NODE_IN of the radius)
            try:
                n_ = int(u"%s" % txt)
            except ValueError:
                n_ = 0
            r_ = size / (PS_NODE_FS[0] if n_ < 10 else PS_NODE_FS[1])
            cy_ = y + size * CAP / 2.0
            b_ = dict(at=[x, cy_], r_mm=round(r_ * PS_NODE_IN, 3), fill=ps_node_col(n_), ring=None, ring_mm=0.0,
                      text=u"%s" % txt, pt=round(size / PT, 2), bold=True,
                      colour=colour if isinstance(colour, str) else "FFFFFF")
            ix.badge(D["page"], b_, drawing=D["id"], at=(x, cy_), group=did, id=nid)
            PS_BADGES[0] += 1
            continue
        n_line[g] = n_line.get(g, 0) + 1
        if g not in seen:
            seen.append(g)
        ix.text(D["page"], txt, "label", drawing=D["id"], at=(x, y), size_pt=size / PT, bold=bool(bold),
                colour=colour if isinstance(colour, str) else None,
                positions=["=" + str(al or "L")] + ["E", "NE", "N", "NW", "W", "SW", "S", "SE"],
                group=did, id=u"%s_lbl_%d_%d" % (did, g, n_line[g]))
    return len(seen), sum(n_line.values())


def ps_items(ix, log):
    """v20: the whole p12 export (see the notes above)"""
    page = PS_PAGE
    PS_BADGES[0] = 0
    E = sketch_engine()
    ps_engine_colours(E)
    E["BRIDGE"] = lambda c: bridge_name(c)
    E["Q_TEXT"].clear()
    E["Q_TEXT"].update(ps_q_text(log))
    ix.text(page, u"The proposals in section", "title", priority=1, id="ps_title")
    parts, s0, sk = ps_sections(log)
    W, H = PS_PANEL_MM
    trees = {}
    for i, (key, cid, ttl, purpose) in enumerate(ps_panels()):
        pg, kinds, grps = parts[key]
        b = items_bbox(pg.items)
        s = sk.get(key, s0)                           # v24 (round 9): this panel's own largest factor
        dx = W / 2.0 - s * (b[0] + b[2]) / 2.0        # centred across, at the top of the box (as the 28 Oct sheet)
        dy = H - s * b[3]
        did = u"ps_panel_%d" % (i + 1)
        its, kd, lbl = [], [], []
        for it, kn, g in zip(pg.items, kinds, grps):  # item by item: kinds and groups stay aligned
            t_ = xform([it], s, dx, dy)
            if not t_:
                continue
            if t_[0][0] == "text" and g:              # a label's line / a number's digit -> an item (below)
                lbl.append((t_[0], g))
            else:
                its.append(t_[0])
                kd.append(kn)
        kinds = kd
        # SKETCH language (BRIEF §3): a scale-free diagram, no scale bar; same extent for all four = one print size
        num, _, head = ttl.partition(u" · ")          # v21 (L1 box per drawing): number -> disc, rest -> title
        D = ix.drawing(did, page, (0.0, 0.0, W, H), units="mm", dkind="diagram", scale_bar=False, priority=i + 1,
                       group=did, fit=PS_FIT, title=head, frame=PS_PANEL_FRAMES[i])
        fwh = (r9_wh(PS_PANEL_FRAMES[i]) if "r9_wh" in globals() else None) or (W, H + PS_HEAD_MM)
        log.append(u"frame size %s %dx%d (%s: drawing %.1f x %.1f mm + box head %.1f mm)" % (
            did, round(fwh[0]), round(fwh[1]), PS_PANEL_FRAMES[i], W, H, PS_HEAD_MM))
        kc = _ps_layers(ix, D, its, kinds)
        nl = ps_label_items(ix, D, did, lbl)
        # v21 (L1_engine "ONE BOX PER DRAWING"): every part attached with drawing=D; disc number without `at`
        ix.text(page, num, "badge", drawing=did, priority=1, group=did, id=did + "_num")
        ix.text(page, head, "heading", drawing=did, priority=1, group=did, id=did + "_title")
        ix.text(page, purpose, "caption", drawing=did, priority=1, group=did, id=did + "_purpose")
        for el in set(k_[1] for k_ in kinds if k_[1] and k_[1][0] == "trees"):
            sp = el[1] if not el[1].startswith(u"trees ") else None
            trees[sp] = trees.get(sp, 0) + 1
        log.append(u"section %s P%d %s SKETCH (panel %s at %s; not to scale)" % (page, i + 1, cid, key, ttl))
        log.append(u"%s %s: %d items, groups %s" % (page, did, len(its), u", ".join(
            u"%s %d" % (k_, n_) for k_, n_ in sorted(kc.items()))))
        log.append(u"%s %s: labels %d (%d lines) exported at their drawn points; the booklet places them, none left "
                   u"out" % (page, did, nl[0], nl[1]))
    ix.text(page, u"Proposal sections, upstream to downstream · relative levels · 1-11 as in Collect, clean, hold",
            "caption", priority=5, id="ps_caption")
    ix.legend(page, None, ps_legend_entries(), title=None, id="ps_legend_strip", group="ps_legend_strip")
    hue_log(page, log)
    gen = trees.pop(None, 0)
    log.append(u"trees %s species=%d generic=%d (%s; sketch trees: species as the sketch names them)" % (
        page, sum(trees.values()), gen, u", ".join(u"%s %d" % kv for kv in sorted(trees.items()))))
    ps_keymap_items(ix, page, [c for _, c, _, _ in ps_panels()], log)
    log.append(u"centre %s badges n=%d (element numbers exported as S1 badges; the booklet centres them)" % (
        page, PS_BADGES[0]))
    log.append(u"FLAG names survey 'Çırçır fab.' labels not in the table (2)")    # NAMES_r9.md: logged once
    log.extend(R9_LOG)                                # frames_r9 FLAG lines (unknown frame keys)
    for k_, t_, u_ in BK_SOURCES:
        ix.source(k_, t_, u_, page=page)
    for k_, t_ in ps_sources() + PS_SRC_EXTRA:
        ix.source(k_, t_, None, page=page)
    # P7: the circles carry the 28 Oct numbers, which CCH_STEPS takes over (S1); logged so the run shows the names
    log.append(u"%s numbers 1-11 as CCH_STEPS: %s" % (page, u"; ".join(
        u"%d %s" % (n_, cch_name(n_)) for n_ in range(1, 12))))
    return ix


# ================================================================ v19: no sheet; the booklet items (parts/90_booklet.py)
def main():
    t0 = time.time()
    wn_reset()                                        # v19 (C1): one warning sink, counted in the log head
    log = []
    pal = load_palette([DATA_DIR], log)
    ix = Ix("bergama_proposal_sections", "bergama_proposal_sections", VERSION)
    ps_items(ix, log)
    path = ix.save()
    log.append(ix.summary())
    log.append(u"trigger: " + (TRIG_WHY[0] or u"-"))     # what started this run
    if pal is None:
        log.append(u"palette: built-in colours (no bergama_palette.py in Downloads/Bergama/Data)")
    head = [u"%s %s · %s · %.1f s" % (GH_LABEL, VERSION, time.strftime("%H:%M"), time.time() - t0),
            u"Items: %s (no sheet PDF: the booklet composes p12)" % path]
    return u"\n".join(wn_compose(tp_log_lines() + [x for x in log if x], head=head))


# ---- trigger.py (round 4, S1, 1 Nov 2026; BRIEF §6, round 3 open row 13): ONE start-up / trigger file ----------------
# Replaces common/chain_fire.py, gh_in_items.py, _gh_inputs.py, to_bool.py and the scripts' own copies of chain_fire,
# upstream_done, button_state, find_button, _button_value and BUTTON_WORDS (each page session removes its copy and
# calls trig_should_run; the closing step deletes the four old files once nothing includes them).
#
# WHAT STARTS A COMPONENT (the same for all nine scripts; RUN_GUIDE quotes this):
#   1. A press of its Button: the input named run (or bake / build / go / press / button / start, any case), else the
#      input a Button is wired into. Only the press starts it (the rising edge: False -> True); holding the Button
#      or re-solving while it is True does not start it again.
#   2. A NEW "done ..." text arriving on any of its own inputs from the script before it in the chain (one-click
#      chain). The first solve after the component is pasted, opened or rewired only NOTES the text already on the
#      wire, so pasting code or rewiring never starts a run (Aras 1 Nov 08:04); when the wire brings nothing, the done
#      text the upstream component left in Rhino's memory is read (Null on the wire).
#   Nothing else starts it: settings written in the script (PHOTO_ANY_LICENCE = True ...) and old globals that
#   Rhino 8 keeps between solves are never read as a press (Aras 1 Nov 08:24); only the component's own inputs are.
#
#   trig_inputs() -> {name: value}         the component's own inputs only (VariableName / NickName / Name), never
#                                          the script's globals; {} outside Grasshopper
#   trig_get(name, default=None)           one own input by name in any case; a list gives its first non-None item
#   to_bool(v, default=False)              True / "true" / "yes" / "1" / "on" / non-zero; a list = any item true
#   upstream_done(name) -> str | None      the "done ..." text the component wired into input `name` left in memory
#   chain_fire(v, key, name=None) -> bool  a NEW done text on v (a list gives its first "done ..." item) fires once;
#                                          the first solve per component + wiring only notes it
#   trig_button(settings=()) -> name|None  the Button input (see 1. above); never a name in settings (inputs that
#                                          carry options, e.g. the masterplan's SETTINGS), never one starting with "_"
#   trig_should_run(key="chain_seen", settings=()) -> (run, why, button)
#                                          run: bool; why: "button <name>" | "chain <input>" | None; button: its name
#                                          or None. Each script logs "trigger: <why>" in its run log.
#
# ROUND 5 (S1, 1 Nov 2026; C2, CHK-13: an output folder appeared when Aras only OPENED the GH file, 16:29): every
# memory above (the first-solve note, the last done text seen, the Button's last state) is now kept per OPEN
# DOCUMENT (trig_doc_key: the GH document's runtime id, else its object hash), not per Rhino session. Before, the
# notes of an earlier opening survived in Rhino's sticky, so the first solve after a reopen was not "first" and a
# done text still on a wire (or a Toggle left True: prev False -> True) started a run. Now the first solve after any
# open, paste or rewire only NOTES the wire and the Button state; only a later change starts a run.
# CHANGED APPROACH (Aras 1 Nov 22:46: "if you struggle with an aspect over and over, change your approach"): the chain
# no longer trusts memory notes alone. A chain start exists ONLY after a Button press in THIS open document
# (trig_mark_chain stores (time, document id)); chain_fire fires a component only when such a press exists and its
# done text is newer than the last one it saw. Opening a file, pasting, rewiring or a Toggle left True can never start
# a chain: without a press in this load, every done text on a wire is only noted.
#   trig_doc_key() -> str                  the open GH document's per-load id ("" outside Grasshopper)
#   trig_mark_chain(why)                   a Button run notes the chain start time (sticky "bergama_chain_t0", read by
#                                          bergama_paths.bg_this_run); trig_should_run calls it
TRIGGER_BUTTON_WORDS = ("run", "bake", "build", "go", "press", "button", "start")


def trig_doc_key():
    """the open Grasshopper document's id for THIS load: GH_Document.RuntimeID (new each time a file is opened in a
    Rhino session), else the document object's hash; "" outside Grasshopper"""
    try:
        d_ = ghenv.Component.OnPingDocument()                              # noqa: F821
    except Exception:
        return ""
    if d_ is None:
        return ""
    for a_ in ("RuntimeID", "RuntimeId"):
        try:
            v_ = getattr(d_, a_)
            if v_ is not None:
                return "doc%s" % v_
        except Exception:
            pass
    try:
        return "doch%s" % d_.GetHashCode()
    except Exception:
        return "docp%s" % id(d_)


def trig_mark_chain(why):
    """a run started by a Button press is the start of a chain run: its time goes to sticky "bergama_chain_t0" so
    readers can tell this run's files from older ones (bergama_paths.bg_this_run)"""
    if not why or not str(why).startswith("button"):
        return
    try:
        import scriptcontext as _scx
        import time as _t
        _scx.sticky["bergama_chain_t0"] = _t.time()
        _scx.sticky["bergama_chain_doc"] = trig_doc_key()
    except Exception:
        pass


def trig_chain_live():
    """True when a Button press started a chain in THIS open document (see CHANGED APPROACH above)"""
    try:
        import scriptcontext as _scx
        return (_scx.sticky.get("bergama_chain_t0") is not None and
                _scx.sticky.get("bergama_chain_doc") == trig_doc_key())
    except Exception:
        return False


def trig_inputs():
    """{name: value} of this component's own inputs (globals holding them), nothing else"""
    g_ = globals()
    out = {}
    try:
        for p_ in ghenv.Component.Params.Input:                            # noqa: F821 (Grasshopper)
            for a_ in ("VariableName", "NickName", "Name"):
                n_ = getattr(p_, a_, None)
                if n_ and str(n_) in g_:
                    out[str(n_)] = g_[str(n_)]
                    break
    except Exception:
        return {}
    return out


def trig_get(name, default=None):
    """an own input by name, any case; a list gives its first non-None item; empty text = default"""
    for k_, v_ in trig_inputs().items():
        if k_.lower() == str(name).lower():
            if isinstance(v_, (list, tuple)):
                v_ = next((x for x in v_ if x is not None), None)
            return default if v_ is None or (isinstance(v_, str) and not v_.strip()) else v_
    return default


def to_bool(v, default=False):
    if v is None:
        return default
    if isinstance(v, (list, tuple)):
        return any(to_bool(x) for x in v)
    if isinstance(v, bool):
        return v
    if isinstance(v, (int, float)):
        return v != 0
    s = str(v).strip().lower()
    if not s:
        return default
    return s in ("true", "yes", "1", "on")


def upstream_done(name):
    """the done text of the component wired into input `name`, read from Rhino's memory (sticky) when the wire brings
    Null. Keys: "done:<guid>", "lu_done:<guid>" or "...<guid>_done" (template scripts)."""
    try:
        import scriptcontext as _scx
        for p_ in ghenv.Component.Params.Input:                            # noqa: F821
            if str(p_.NickName or p_.Name).lower() != str(name).lower():
                continue
            for src_ in p_.Sources:
                g = str(src_.Attributes.GetTopLevel.DocObject.InstanceGuid)
                for k_ in ("done:" + g, "lu_done:" + g):
                    v_ = _scx.sticky.get(k_)
                    if str(v_).startswith("done "):
                        return str(v_)
                for k_, v_ in list(_scx.sticky.items()):
                    if str(k_).endswith(g + "_done") and str(v_).startswith("done "):
                        return str(v_)
    except Exception:
        pass
    return None


def _chain_wiring():
    """the sources wired into this component (their ids, sorted): rewiring starts a new chain memory"""
    try:
        return ",".join(sorted(str(s_.Attributes.GetTopLevel.DocObject.InstanceGuid)          # noqa: F821
                               for p_ in ghenv.Component.Params.Input for s_ in p_.Sources))   # noqa: F821
    except Exception:
        return ""


def chain_fire(v, key, name=None):
    """True once for each NEW "done ..." text on v (see the module notes)"""
    if isinstance(v, (list, tuple)):
        v = next((x for x in v if str(x).startswith("done ")), None)
    s = str(v) if v is not None else ""
    if not s.startswith("done ") and name:
        s = upstream_done(name) or ""
    try:
        import scriptcontext as _scx
        try:
            key = key + ":" + str(ghenv.Component.InstanceGuid) + ":" + _chain_wiring() + ":" + trig_doc_key()  # noqa
        except Exception:
            pass
        # the first solve with this wiring (pasted, rewired or newly opened component) only notes what is on the
        # wire; "first" is tied to this solve's token (_CHAIN_SOLVE, made anew each time the script body runs), not
        # to a global, because Rhino 8 keeps a script's globals between solves
        tok = globals().get("_CHAIN_SOLVE")
        if _scx.sticky.get(key + ":init") is None:
            _scx.sticky[key + ":init"] = tok
        first = _scx.sticky.get(key + ":init") is tok
        if not s.startswith("done "):
            return False
        if first or _scx.sticky.get(key) == s or not trig_chain_live():
            _scx.sticky[key] = s
            return False
        _scx.sticky[key] = s
        return True
    except Exception:
        return False


def trig_button(settings=()):
    """the Button input's name, or None"""
    ins = trig_inputs()
    skip = set(str(n).lower() for n in settings or ())

    def ok(n):
        return n and not n.startswith("_") and n.lower() not in skip
    for k_ in ins:
        if ok(k_) and "".join(c for c in k_.lower() if c.isalpha()) in TRIGGER_BUTTON_WORDS:
            return k_
    try:
        for p_ in ghenv.Component.Params.Input:                            # noqa: F821
            nm = str(p_.NickName or p_.Name)
            if not ok(nm):
                continue
            for src_ in p_.Sources:
                if "button" in type(src_.Attributes.GetTopLevel.DocObject).__name__.lower():
                    return nm
    except Exception:
        pass
    return None


def trig_should_run(key="chain_seen", settings=()):
    """(run, why, button): does this solve start the script? (see the module notes)"""
    btn = trig_button(settings)
    ins = trig_inputs()
    try:
        import scriptcontext as _scx
        try:
            gk = str(ghenv.Component.InstanceGuid)                          # noqa: F821
        except Exception:
            gk = ""
        pk = "trig_prev:" + key + ":" + gk + ":" + trig_doc_key()
        on = to_bool(trig_get(btn)) if btn else False
        prev = _scx.sticky.get(pk)
        if prev is None:              # round 5 (C2): the first solve of this document only notes the Button's state
            prev = on
        prev = bool(prev)
        _scx.sticky[pk] = on
    except Exception:
        on, prev = (to_bool(trig_get(btn)) if btn else False), False
    if on and not prev:
        trig_mark_chain(u"button")
        return True, u"button " + btn, btn
    # the chain: the button input first (the board family wires the done text there), then every other own input
    skip = set(str(x).lower() for x in settings or ())
    names = ([btn] if btn else []) + [n for n in ins if n != btn and not n.startswith("_") and n.lower() not in skip]
    fired = None
    for n in names:
        v = ins.get(n)
        if v is None or isinstance(v, (bool, int, float)) or (isinstance(v, (list, tuple)) and not any(
                isinstance(x, str) for x in v)):
            if n != btn:
                continue
        if chain_fire(v, key + ":" + n, n) and fired is None:
            fired = n
    if fired:
        return True, u"chain " + fired, btn
    return False, None, btn


_CHAIN_SOLVE = object()     # a new token every time the script body runs (one per solve)
TRIG_WHY = [None]                                     # v17: what started this run (trig_should_run), for the log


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


# ---- Grasshopper wiring (template; never define a function named run: it would hide the input) ----
if "ghenv" in globals():
    import scriptcontext as _sc
    _k = "bergama_" + OUT_FOLDER
    try:
        _k += ":" + str(ghenv.Component.InstanceGuid)   # noqa: F821
    except Exception:
        pass
    _pressed, _why, _btn = trig_should_run("bergama_proposal_sections_chain")   # v17 (round 4 S1): one trigger file
    TRIG_WHY[0] = _why
    if _sc.sticky.get(_k + "_ver") != VERSION:     # v8: a newly pasted version shows itself at once, idle
        for _s in ("_status", "_done"):
            _sc.sticky.pop(_k + _s, None)
    if _pressed:
        _t0 = time.time()
        _sc.sticky[_k + "_ver"] = VERSION
        try:
            _res = main()
        except Exception as _ex:
            import traceback as _tb
            _res = "ERROR: %s: %s\n%s" % (type(_ex).__name__, _ex, _tb.format_exc()[-600:])
        _sc.sticky[_k + "_log"] = write_log(_res)
        _sc.sticky[_k + "_status"] = ("ERROR" if _res.startswith("ERROR") else
                                      time.strftime("%H:%M") + " · %.0f s" % (time.time() - _t0))
        _sc.sticky[_k + "_done"] = done_text(True, not _res.startswith("ERROR"), time.time() - _t0)
    done = _sc.sticky.get(_k + "_done", "idle")
    log = _sc.sticky.get(_k + "_log", "Press the Button to export the proposal sections to " + bg_booklet(OUT_FOLDER))
    print(log)               # 25 Oct 12:10: the canvas's log output is Grasshopper's "out" (printed text): print the log
    try:
        ghenv.Component.Message = GH_LABEL + " " + VERSION + " · " + _sc.sticky.get(_k + "_status", "idle")  # noqa: F821
    except Exception:
        pass
else:
    print(write_log(main()))
