# -*- coding: utf-8 -*-
"""Bergama A0 SHEETS v1 (23 Dec 2026): puts the Final Review A0 sheets together from kit/Data/board_layout_v2.json.

Every box of the layout has a name: its label in small letters, e.g. sheet C-Nil, box "Ground floor 1:200" -> ground_floor_1_200.
A file with that name in <in>/<sheet>/ fills the box; a box without a file stays a grey box with its name on it.
  scaled boxes   .pdf      placed 1:1, never scaled; a drawing larger than its box is told in the log
  pictures       .png .jpg fill the box, cut evenly at the edges; under 100 dots per inch is told in the log
  diagrams       .pdf .png .jpg  shown whole, title above
  texts          .txt      first line = heading, empty line = new paragraph
Run it again whenever a file arrives. Texts in the sizes of text_sizes_v1.json, colours from element_pens_v7.json.

py -3 bergama_a0_sheets_v1.py --in DIR --out DIR [--only C-Nil,A0-2]
Works: the log ends "RESULT <sheet>: n of m boxes filled" for every sheet, one PDF of 841 x 1189 mm each.
"""
import json
import os
import re
import sys
import time

import pymupdf as fitz

VERSION = "a0_sheets v1"
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "Data")
ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
FR = os.path.join(ROOT, "output", "final_review")
MM = 72 / 25.4
CAP = 0.716                       # capital height / font size, Arial
LOG = []


def arg(k, d=None):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d


IN, OUT = arg("--in", os.path.join(FR, "sheets_in")), arg("--out", os.path.join(FR, "sheets"))


def log(s):
    LOG.append(s)
    print(s, flush=True)


def load(n):
    with open(os.path.join(DATA, n), encoding="utf-8") as f:
        return json.load(f)


LAY, TX = load("board_layout_v2.json"), load("board_texts_v1.json")
EL = dict((e["key"], e) for e in load("element_pens_v7.json")["elements"])
T = dict((s["key"], s["min_mm"]) for s in load("text_sizes_v1.json")["sizes"])


def rgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


INK, GREY, EMPTY, MARK = rgb(EL["cut"]["line"]), rgb(EL["edge"]["line"]), rgb(EL["paving"]["fill"][0]), rgb(EL["marker"]["line"])
FONT = {}
for bold, names in ((False, ("arial.ttf", "LiberationSans-Regular.ttf")), (True, ("arialbd.ttf", "LiberationSans-Bold.ttf"))):
    FONT[bold] = next(os.path.join(d, n) for n in names for d in (r"C:\Windows\Fonts", "/usr/share/fonts/truetype/liberation", "/Library/Fonts")
                      if os.path.isfile(os.path.join(d, n)))
F = dict((b, fitz.Font(fontfile=p)) for b, p in FONT.items())


def slug(s):
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def width(s, key, bold=False):
    return F[bold].text_length(s, T[key] / CAP * MM) / MM


def text(pg, x, y, s, key, col=INK, bold=False, right=False):
    """y = base line, mm"""
    if right:
        x -= width(s, key, bold)
    pg.insert_text(fitz.Point(x * MM, y * MM), s, fontsize=T[key] / CAP * MM, fontname="A0B" if bold else "A0R", fontfile=FONT[bold], color=col)   # own names: a placed drawing may already hold FR and FB


def wrap(s, key, w, bold=False):
    out = [""]
    for q in s.split():
        t = (out[-1] + " " + q).strip()
        if width(t, key, bold) > w and out[-1]:
            out.append(q)
        else:
            out[-1] = t
    return out


def block(pg, x, y, w, h, s, key, name, lead=1.75):
    """running text from the top of a box; what does not fit is told, never made smaller"""
    y0 = y
    for para in re.split(r"\n\s*\n", s.strip()):
        for l in wrap(" ".join(para.split()), key, w):
            y0 += T[key] * lead
            if y0 > y + h:
                log("FLAG %s: text does not fit, cut at '%s'" % (name, l[:40]))
                return
            text(pg, x, y0, l, key)
        y0 += T[key] * 0.8


def rect(x, y, w, h):
    return fitz.Rect(x * MM, y * MM, (x + w) * MM, (y + h) * MM)


def find(folder, name, kinds):
    return next((p for p in (os.path.join(folder, name + e) for e in kinds) if os.path.isfile(p)), None)


def picture(pg, fp, x, y, w, h, cover, name):
    px = fitz.Pixmap(fp)
    a = px.width / px.height
    if cover:                                                  # fill the box, cut evenly
        cw, ch = (px.width, px.width * h / w) if a < w / h else (px.height * w / h, px.height)
        dpi = cw / w * 25.4
        clip = fitz.IRect(int((px.width - cw) / 2), int((px.height - ch) / 2), int((px.width + cw) / 2), int((px.height + ch) / 2))
        d = fitz.open()
        q = d.new_page(width=px.width, height=px.height)
        q.insert_image(q.rect, filename=fp)
        pg.show_pdf_page(rect(x, y, w, h), d, 0, clip=fitz.Rect(clip))
    else:
        pw, ph = (w, w / a) if a > w / h else (h * a, h)
        dpi = px.width / pw * 25.4
        pg.insert_image(rect(x + (w - pw) / 2, y + (h - ph) / 2, pw, ph), filename=fp)
    if dpi < 100:
        log("FLAG %s: %.0f dots per inch" % (name, dpi))


def fill_box(pg, it, name, folder, sheet):
    """True when the box has its file"""
    x, y, w, h = it["x"], it["y"], it["w"], it["h"]
    tag = "%s/%s" % (sheet, name)
    if it["kind"] == "text":
        fp = find(folder, name, (".txt",))
        if fp:
            s = open(fp, encoding="utf-8-sig").read().strip()
            head, _, body = s.partition("\n")
            text(pg, x, y + T["heading"], head.strip(), "heading", MARK, True)
            block(pg, x, y + T["heading"] + 4, w, h - T["heading"] - 4, body, "body", tag)
            return True
    elif it["kind"] == "scaled":
        fp = find(folder, name, (".pdf",))
        if fp:
            d = fitz.open(fp)
            q = d[0].rect
            dw, dh = q.width / MM, q.height / MM
            if dw > w + 0.5 or dh > h + 0.5:
                log("FLAG %s: drawing %.0f x %.0f mm, box %.0f x %.0f mm: cut evenly, scale kept" % (tag, dw, dh, w, h))
            cw, ch = min(dw, w), min(dh, h)
            clip = fitz.Rect((dw - cw) / 2 * MM, (dh - ch) * MM, (dw + cw) / 2 * MM, dh * MM)
            pg.show_pdf_page(rect(x + (w - cw) / 2, y + h - ch, cw, ch), d, 0, clip=clip)
            return True
        if find(folder, name, (".png", ".jpg")):
            log("FLAG %s: a picture is not a scaled drawing, box left empty" % tag)
    else:
        pic = it["kind"] == "picture"
        fp = find(folder, name, (".png", ".jpg", ".pdf"))
        if fp:
            strip = 0 if name.startswith("project_title") or it.get("title") else T["caption"] + 4       # caption line under or over it
            if pic:
                picture(pg, fp, x, y, w, h - strip, not it.get("fit"), tag)
                if strip:
                    text(pg, x, y + h - 1.2, (it["mark"] + "  " if it.get("mark") else "") + it["label"], "caption")
            else:
                text(pg, x, y + T["drawing_title"], it["label"], "drawing_title", INK, True)
                t = T["drawing_title"] + 4
                if fp.endswith(".pdf"):
                    pg.show_pdf_page(rect(x, y + t, w, h - t), fitz.open(fp), 0, keep_proportion=True)
                else:
                    picture(pg, fp, x, y + t, w, h - t, False, tag)
            return True
    pg.draw_rect(rect(x, y, w, h), color=None, fill=EMPTY)
    ls = wrap(it["label"], "caption", w - 6, True) + [q for q in wrap("missing: " + name, "caption", w - 6)]
    for i, l in enumerate(ls[:max(1, int((h - 2) / 7))]):
        text(pg, x + 3, y + 2 + T["caption"] + 7 * i, l, "caption", GREY, i < len(wrap(it["label"], "caption", w - 6, True)))
    return False


def footer(pg, it, sheet, own):
    who = {"C-Nil": TX["names"][1], "C-Begum": TX["names"][2], "C-Aras": TX["names"][0]}.get(sheet, ", ".join(TX["names"]))
    y = it["y"] + T["caption"] + 1
    text(pg, it["x"], y, "%s   %s" % (TX["group"], who), "caption", INK, True)
    q = own or " ".join(v for v in (TX["sources"].get(sheet), TX["ai_note"]) if v)
    x0 = it["x"] + width("%s   %s" % (TX["group"], who), "caption", True) + 10
    ls = wrap(q, "caption", it["x"] + it["w"] - x0)
    for i, l in enumerate(ls):
        text(pg, x0, y + 6 * i, l, "caption")
    if len(ls) * 6 > it["h"] or not TX["sources"].get(sheet):
        log("FLAG %s: bottom line has %d lines, room for %d%s" % (sheet, len(ls), it["h"] // 6, "" if TX["sources"].get(sheet) else "; no sources"))


def main():
    log("%s  %s\nin: %s" % (VERSION, time.strftime("%Y-%m-%d %H:%M"), IN))
    os.makedirs(OUT, exist_ok=True)
    only = arg("--only")
    for sheet, L in LAY.items():
        if L["sheet"][0] > 900 or (only and sheet not in only.split(",")):
            continue
        W, H = L["sheet"]
        doc = fitz.open()
        pg = doc.new_page(width=W * MM, height=H * MM)
        folder, seen, n, miss = os.path.join(IN, sheet), {}, 0, []
        items = [it for it in L["items"] if not it["label"].startswith("Name")]
        for it in items:
            k = slug(it["label"])
            seen[k] = seen.get(k, 0) + 1
            k += "_%d" % seen[k] if seen[k] > 1 else ""
            if fill_box(pg, it, k, folder, sheet):
                n += 1
            else:
                miss.append(k)
        t = find(folder, "sheet_title", (".txt",))             # the big title over the first picture of the sheet
        if t:
            b = next(it for it in items if it["kind"] == "picture")
            ls = open(t, encoding="utf-8-sig").read().strip().splitlines()
            pg.draw_rect(rect(b["x"], b["y"] + 8, max([width(ls[0], "board_title", True)] + [width(l, "heading") for l in ls[1:]]) + 16, 26 + 13 * (len(ls) - 1)),
                         color=None, fill=(1, 1, 1), fill_opacity=0.85)
            text(pg, b["x"] + 8, b["y"] + 8 + 5 + T["board_title"], ls[0], "board_title", INK, True)
            for i, l in enumerate(ls[1:]):
                text(pg, b["x"] + 8, b["y"] + 8 + 5 + T["board_title"] + 13 * (i + 1), l, "heading", MARK)
        own = find(folder, "footer", (".txt",))
        foot = next((it for it in L["items"] if it["label"].startswith("Name")), None)
        if foot:
            footer(pg, foot, sheet, open(own, encoding="utf-8-sig").read().strip() if own else "")
        fp = os.path.join(OUT, "A0_%s.pdf" % sheet.replace("A0-", "A"))
        doc.save(fp, garbage=3, deflate=True)
        pg.get_pixmap(dpi=50).save(fp[:-4] + "_preview.png")
        log("RESULT %s: %d of %d boxes filled -> %s (%.1f MB)" % (sheet, n, len(items), fp, os.path.getsize(fp) / 1e6))
        if miss:
            log("  missing: " + ", ".join(miss))
    with open(os.path.join(OUT, "a0_sheets_log.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(LOG))


if __name__ == "__main__":
    main()
