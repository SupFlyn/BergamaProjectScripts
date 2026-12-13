"""Personal boards (Set C, Panel Review III): put the diagrams and pictures onto the A0 board PDF, v1 (13 Dec 2026).

Why: the Tapir on the laptop has no CreatePictures, so the Archicad layout keeps empty boxes.
This step places each box's picture on the published A0 page with PyMuPDF:
  diagram PDF (vector) when it is under 25 MB, else the PNG; top-left aligned, proportions kept.
Reads  Downloads\\Bergama\\output\\personal_boards\\<who>\\<who>_board_boxes.json   (board script v1.1 layout stage)
       Downloads\\Bergama\\output\\personal_boards\\<who>\\<who>_personal_board_A0.pdf
Writes Downloads\\Bergama\\output\\personal_boards\\<who>\\<who>_personal_board_A0_composed.pdf + _preview.png (100 dpi)
       (Aras 13 Dec 12:43 "make it ready to post production step"): the composed PDF has LAYERS (Illustrator / Acrobat):
       "Archicad drawings + texts" (the published page), "Diagrams", "Pictures"; and folder postpro\\ holds every
       Archicad drawing cut out at 1/200 as its own vector PDF + SVG, every diagram as PDF/PNG, the board as SVG.
Run:   py -3 bergama_personal_board_compose_v1.py --who n6        (no Archicad needed; board script v1.1 calls it itself)
"""
import json, os, sys

try:
    import pymupdf as fitz
except ImportError:
    import fitz

ROOT = os.path.join(os.path.expanduser("~"), "Downloads", "Bergama")
MM = 72.0 / 25.4
MAX_PDF = 25 * 1024 * 1024


def main():
    who = sys.argv[sys.argv.index("--who") + 1].lower() if "--who" in sys.argv else "n6"
    odir = os.path.join(ROOT, "output", "personal_boards", who)
    bx = json.load(open(os.path.join(odir, "%s_board_boxes.json" % who), encoding="utf-8"))
    src = os.path.join(odir, "%s_personal_board_A0.pdf" % who)
    doc = fitz.open(src)
    pg = doc[0]
    sx = pg.rect.width / (bx["sheet_mm"][0] * MM)            # published page may differ slightly from 841 x 1189
    sy = pg.rect.height / (bx["sheet_mm"][1] * MM)
    done, empty, flags = [], [], []
    # v1.2: Archicad drawings cut from the scratch view pages (whole views at 1/scale, content box bottom-left at
    # scratch_pos_mm from the paper's bottom-left) and set into their frames, vector, true scale
    vp = os.path.join(odir, "%s_views_1to%d.pdf" % (who, bx.get("scale", 200)))
    nd = 0
    if bx.get("drawings") and os.path.isfile(vp):
        ocg_a = doc.add_ocg("Archicad drawings", on=True)
        vd = fitz.open(vp)
        bywidth = dict((round(q.rect.width / MM), i) for i, q in enumerate(vd))
        bytag = {}
        for i, q in enumerate(vd):                          # v1.3b: pages found by their tag text ZZSCRnn
            for w_ in q.get_text("words"):
                if w_[4].startswith("ZZSCR"):
                    bytag[w_[4]] = i
        k = 1000.0 / bx.get("scale", 200)                     # mm on paper per model m
        px, py = bx.get("scratch_pos_mm", [20.0, 20.0])
        for d_ in bx["drawings"]:
            sc = (bx.get("scratch") or {}).get(d_["view"])
            if not sc or not sc.get("cb"):
                flags.append("FLAG %s: no scratch sheet / content box" % d_["label"])
                continue
            i = bytag.get(sc.get("tag")) if sc.get("tag") else None
            if i is None:
                i = bywidth.get(int(sc["w_mm"])) if int(sc["w_mm"]) in bywidth else next((j for w_, j in bywidth.items() if abs(w_ - sc["w_mm"]) <= 1), None)
            if i is None:
                flags.append("FLAG %s: scratch page %d mm wide not in %s" % (d_["label"], sc["w_mm"], os.path.basename(vp)))
                continue
            cbx, cby, cbx1, cby1 = sc["cb"]
            u0, u1, v0, v1 = d_["u0"], d_["u1"], d_["v0"], d_["v1"]
            if d_.get("auto"):                                 # cross sections: their own content box, capped to the frame
                u0, u1 = cbx, min(cbx1, cbx + (d_["R"] - d_["L"]) / k)
            H = vd[i].rect.height
            clip = fitz.Rect((px + (u0 - cbx) * k) * MM, H - (py + (v1 - cby) * k) * MM,
                             (px + (u1 - cbx) * k) * MM, H - (py + (v0 - cby) * k) * MM)
            dst = fitz.Rect(d_["L"] * MM * sx, d_["T"] * MM * sy, (d_["L"] + (u1 - u0) * k) * MM * sx, (d_["T"] + (v1 - v0) * k) * MM * sy)
            pg.show_pdf_page(dst, vd, i, clip=clip, oc=ocg_a)
            nd += 1
        vd.close()
    elif bx.get("drawings"):
        flags.append("FLAG %s not found: Archicad drawings not placed" % os.path.basename(vp))
    print("drawings placed: %d of %d" % (nd, len(bx.get("drawings", []))))
    ocg_d = doc.add_ocg("Diagrams", on=True)
    ocg_p = doc.add_ocg("Pictures", on=True)
    pp = os.path.join(odir, "postpro")
    os.makedirs(pp, exist_ok=True)
    # Archicad drawings cut out one by one (vector, at the board's 1/scale: 1 mm on paper = 1 mm in the file)
    for d_ in bx.get("drawings", []):
        r_ = fitz.Rect(d_["L"] * MM * sx, d_["T"] * MM * sy, d_["R"] * MM * sx, d_["B"] * MM * sy)
        one = fitz.open()
        one.new_page(width=r_.width, height=r_.height).show_pdf_page(one[0].rect, doc, 0, clip=r_)
        nm = safe(d_["label"])
        one.save(os.path.join(pp, nm + ".pdf"))
        open(os.path.join(pp, nm + ".svg"), "w", encoding="utf-8").write(one[0].get_svg_image(text_as_path=False))
        one.close()
    print("postpro: %d drawings cut out" % len(bx.get("drawings", [])))
    for b in bx["boxes"]:
        box = fitz.Rect(b["L"] * MM * sx, b["T"] * MM * sy, b["R"] * MM * sx, b["B"] * MM * sy)
        p = b.get("path")
        if not p or not os.path.isfile(p):
            empty.append(b["label"])
            continue
        vec = os.path.splitext(p)[0] + ".pdf"
        try:
            if p.lower().endswith(".png") and os.path.isfile(vec) and os.path.getsize(vec) < MAX_PDF:
                d = fitz.open(vec)
                r = d[0].rect
                pg.show_pdf_page(fit(box, r.width, r.height), d, 0, oc=ocg_d if "diagrams" in p.lower() else ocg_p)
                d.close()
                done.append(b["label"] + " (vector)")
            else:
                pm = fitz.Pixmap(p)
                pg.insert_image(fit(box, pm.width, pm.height), filename=p, oc=ocg_d if "diagrams" in p.lower() else ocg_p)
                done.append(b["label"])
        except Exception as ex:
            flags.append("FLAG %s: %s" % (b["label"], str(ex)[:200]))
            continue
        import shutil
        for q in (p, vec):
            if os.path.isfile(q) and not (q == vec and os.path.getsize(vec) >= MAX_PDF):
                shutil.copy2(q, os.path.join(pp, safe(b["label"]) + os.path.splitext(q)[1]))
    out = os.path.join(odir, "%s_personal_board_A0_composed.pdf" % who)
    doc.save(out, garbage=3, deflate=True)
    open(os.path.join(pp, "%s_board.svg" % who), "w", encoding="utf-8").write(pg.get_svg_image(text_as_path=False))
    pg.get_pixmap(dpi=100).save(os.path.join(odir, "%s_personal_board_composed_preview.png" % who))
    doc.close()
    for f in flags:
        print(f)
    print("placed %d: %s" % (len(done), ", ".join(done)))
    if empty:
        print("FLAG empty boxes (no picture): %s" % ", ".join(empty))
    print("composed: %s  (%d FLAG)" % (out, len(flags) + (1 if empty else 0)))


def safe(s):
    return "".join(c if c.isalnum() or c in "-_" else "_" for c in s).strip("_")[:80]


def fit(box, w, h):
    """largest rect with w:h inside box, top-left aligned"""
    s = min(box.width / w, box.height / h)
    return fitz.Rect(box.x0, box.y0, box.x0 + w * s, box.y0 + h * s)


if __name__ == "__main__":
    main()
