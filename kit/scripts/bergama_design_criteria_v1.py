# -*- coding: utf-8 -*-
"""bergama_design_criteria_v1.py  (23 Dec 2026): the drawing that closes the analysis sheet A0-1: what we found > what the design must do > where.
Words come from kit/Data/board_texts_v1.json ("criteria"), pens and letter sizes from the board tables. Six columns, one finding each.
python bergama_design_criteria_v1.py --basemap basemap_layers.json --out DIR
Works when the log ends with "RESULT ok". Needs PyMuPDF and numpy."""
import os
import bergama_site_maps_v1 as M
from bergama_site_maps_v1 import CAP, F, INK, GREY, MM, T, Sheet, arg, load, log, pen

W, H, GAP = 801.0, 115.0, 7.0
LINE = 1.5                                                         # line step / capital height


def wrap(s, w, key, bold):
    out, cur = [], ""
    for q in s.split():
        t = (cur + " " + q).strip()
        if F[bold].text_length(t, T[key] / CAP * MM) / MM > w and cur:
            out.append(cur)
            t = q
        cur = t
    return out + [cur]


def main():
    log("bergama_design_criteria_v1")
    s, rows = Sheet("design_criteria", W, H), load("board_texts_v1.json")["criteria"]
    cw = (W - GAP * (len(rows) - 1)) / len(rows)
    s.text(0, T["heading"], "Design criteria", "heading", bold=True)
    top, step, low = 18.0, T["body"] * LINE, 0
    for i, r in enumerate(rows):
        x = i * (cw + GAP)
        s.box(x, top, x + cw, top + 41, None, pen("paving")[0])
        y = top + 4 + T["body"]
        for l in wrap(r["found"], cw - 8, "body", False):
            s.text(x + 4, y, l, "body")
            y += step
        low = max(low, y - step + 3 - top - 41)
        s.poly([[(x + 4, top + 41), (x + 14, top + 41), (x + 9, top + 47)]], pen("paving")[0], None)   # the finding leads to the criterion
        y = top + 52 + T["body"]
        for l in wrap(r["do"], cw - 4, "body", True):
            s.text(x + 4, y, l, "body", bold=True)
            y += step
        low = max(low, y - step - (H - 9))
        a = x + 4
        for n in r["where"]:
            s.box(a, H - 7.5, a + 14, H - 0.2, pen("marker")[1], pen("route")[0], 0.18)
            s.text(a + 7, H - 1.9, n, bold=True, al="c")
            a += 16
        if not r["where"]:
            s.text(a, H - 1.9, r["place"], bold=True)
    s.save()
    log("RESULT %s: %d criteria%s" % ("ok" if low <= 0 else "FLAG", len(rows), "" if low <= 0 else ", a text is %.1f mm too long" % low))


M.OUT = os.path.abspath(arg("--out", "design_criteria"))
if __name__ == "__main__":
    os.makedirs(M.OUT, exist_ok=True)
    main()
