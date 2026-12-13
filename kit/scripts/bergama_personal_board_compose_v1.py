"""Personal boards (Set C, Panel Review III): put the diagrams and pictures onto the A0 board PDF, v1 (13 Dec 2026).

Why: the Tapir on the laptop has no CreatePictures, so the Archicad layout keeps empty boxes.
This step places each box's picture on the published A0 page with PyMuPDF:
  diagram PDF (vector) when it is under 25 MB, else the PNG; top-left aligned, proportions kept.
Reads  Downloads\\Bergama\\output\\personal_boards\\<who>\\<who>_board_boxes.json   (board script v1.1 layout stage)
       Downloads\\Bergama\\output\\personal_boards\\<who>\\<who>_personal_board_A0.pdf
Writes Downloads\\Bergama\\output\\personal_boards\\<who>\\<who>_personal_board_A0_composed.pdf + _preview.png (100 dpi)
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
                pg.show_pdf_page(fit(box, r.width, r.height), d, 0)
                d.close()
                done.append(b["label"] + " (vector)")
            else:
                pm = fitz.Pixmap(p)
                pg.insert_image(fit(box, pm.width, pm.height), filename=p)
                done.append(b["label"])
        except Exception as ex:
            flags.append("FLAG %s: %s" % (b["label"], str(ex)[:200]))
    out = os.path.join(odir, "%s_personal_board_A0_composed.pdf" % who)
    doc.save(out, garbage=3, deflate=True)
    pg.get_pixmap(dpi=100).save(os.path.join(odir, "%s_personal_board_composed_preview.png" % who))
    doc.close()
    for f in flags:
        print(f)
    print("placed %d: %s" % (len(done), ", ".join(done)))
    if empty:
        print("FLAG empty boxes (no picture): %s" % ", ".join(empty))
    print("composed: %s  (%d FLAG)" % (out, len(flags) + (1 if empty else 0)))


def fit(box, w, h):
    """largest rect with w:h inside box, top-left aligned"""
    s = min(box.width / w, box.height / h)
    return fitz.Rect(box.x0, box.y0, box.x0 + w * s, box.y0 + h * s)


if __name__ == "__main__":
    main()
