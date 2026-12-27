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

ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
MM = 72.0 / 25.4
MAX_PDF = 25 * 1024 * 1024


def main():
    who = sys.argv[sys.argv.index("--who") + 1].lower() if "--who" in sys.argv else "n6"
    odir = os.path.join(ROOT, *(("Assets",) if os.path.isdir(os.path.join(ROOT, "Assets", "output", "personal_boards")) else ()), "output", "personal_boards", who)
    bx = json.load(open(os.path.join(odir, "%s_board_boxes.json" % who), encoding="utf-8"))
    # v1.4 (13 Dec 14:0x): the A0 page is BUILT HERE, blank 841 x 1189 mm, not taken from Archicad's published PDF
    # (that PDF also held the file's other layouts and, in nilSon, the board turned landscape -> wrong page picked twice).
    # Archicad is used only for the drawings (scratch pages, found by their ZZSCR tag) and the texts come from the json.
    doc = fitz.open()
    pg = doc.new_page(width=bx["sheet_mm"][0] * MM, height=bx["sheet_mm"][1] * MM)
    sx = sy = 1.0
    PEN = {5: (0x38, 0x3A, 0x3E), 6: (0x85, 0x62, 0x59), 253: (0x38, 0x3A, 0x3E), 254: (0x85, 0x62, 0x59)}   # pen master: text 4D4D4D, titles c8a7a1
    ocg_t = doc.add_ocg("Texts", on=True)
    def put_texts():                                          # v1.8f: texts drawn LAST, on a white strip, so no drawing covers a title
        for q in bx.get("texts", []):
            c = tuple(v / 255.0 for v in PEN.get(q.get("pen"), PEN[5]))
            fs = q["h"] * MM / 0.72                           # Archicad text height = cap height (mm) -> font size (pt)
            fn = "hebo" if q.get("bold") else "helv"
            x, y = q["x"] * MM, q["y_top"] * MM
            if q["h"] < 5:                                    # drawing / box titles only (not the big title band)
                w = fitz.get_text_length(q["text"], fontname=fn, fontsize=fs)
                pg.draw_rect(fitz.Rect(x - 1 * MM, y - fs * 0.95, x + w + 1 * MM, y + fs * 0.3), color=None, fill=(1, 1, 1), overlay=True, oc=ocg_t)
            pg.insert_text(fitz.Point(x, y), q["text"], fontsize=fs, fontname=fn, color=c, oc=ocg_t)
    if not bx.get("texts"):
        print("FLAG no texts in the boxes json (board v1.4 layout stage not run): board without titles")
    done, empty, flags = [], [], []
    # v1.2: Archicad drawings cut from the scratch view pages (whole views at 1/scale, content box bottom-left at
    # scratch_pos_mm from the paper's bottom-left) and set into their frames, vector, true scale
    vp = os.path.join(odir, "%s_views_1to%d.pdf" % (who, bx.get("scale", 200)))
    # v1.8d: reflow() switched OFF (laptop 13 Dec: it scrambled N6 + Begum); v1.7 layout + v1.8 trims
    compact(bx, vp, flags)                                  # v1.7: rows shrink to the drawings, slack goes to the last row
    nd = 0
    cuts, vd2 = {}, None
    if bx.get("drawings") and os.path.isfile(vp):
        ocg_a = doc.add_ocg("Archicad drawings", on=True)
        vd = vd2 = fitz.open(vp)
        bywidth = dict((round(q.rect.width / MM), i) for i, q in enumerate(vd))
        bytag = {}
        for i, q in enumerate(vd):                          # v1.3b: pages found by their tag text ZZSCRnn
            for w_ in q.get_text("words"):
                if w_[4].startswith("ZZSCR"):                  # v1.8e: several pages per tag (old scratch layouts) -> keep the fullest
                    n_ = len(q.get_drawings()) + len(q.get_images())
                    if w_[4] not in bytag or n_ > bytag[w_[4]][1]:
                        bytag[w_[4]] = (i, n_)
        bytag = dict((t_, v_[0]) for t_, v_ in bytag.items())
        k = 1000.0 / bx.get("scale", 200)                     # mm on paper per model m
        px, py = bx.get("scratch_pos_mm", [20.0, 20.0])
        for d_ in bx["drawings"]:
            sc = (bx.get("scratch") or {}).get(d_["view"])
            if not sc:
                flags.append("FLAG %s: no scratch sheet / content box" % d_["label"])
                continue
            i = bytag.get(sc.get("tag")) if sc.get("tag") else None
            if i is None:
                i = bywidth.get(int(sc["w_mm"])) if int(sc["w_mm"]) in bywidth else next((j for w_, j in bywidth.items() if abs(w_ - sc["w_mm"]) <= 1), None)
            if i is None:
                flags.append("FLAG %s: scratch page %d mm wide not in %s" % (d_["label"], sc["w_mm"], os.path.basename(vp)))
                continue
            # v1.3c: crop = a frame-sized window centred on what is DRAWN on the scratch page (laptop 13 Dec: content
            # boxes / anchors were not reliable); 1/scale kept (no scaling), so only the frame size matters
            q = vd[i]
            rs = [r_ for r_ in content_rects(q) if not r_.is_empty]
            if not rs:
                flags.append("FLAG %s: scratch page has nothing drawn" % d_["label"])
                continue
            cr = biggest_cluster(rs)                       # v1.6: stray marks / old drawings on the page are ignored
            fw, fh = (d_["R"] - d_["L"]) * MM, (d_["B"] - d_["T"]) * MM
            L_, R_ = d_["L"] * MM, d_["R"] * MM
            if cr.width > fw + 1:                          # v1.6: drawing wider than its frame -> frame widened, centred,
                grow = (cr.width + 4 * MM - fw) / 2        # kept on the paper (20 mm margins); never cut
                L_, R_ = max(20 * MM, L_ - grow), min(pg.rect.width - 20 * MM, R_ + grow)
                fw = R_ - L_
                flags.append("FLAG %s: drawn %.0f mm wide, frame widened to %.0f mm (check neighbours)" % (d_["label"], cr.width / MM, fw / MM))
            if cr.height > fh + 1:
                flags.append("FLAG %s: drawn %.0f mm high, frame %.0f mm: middle kept" % (d_["label"], cr.height / MM, fh / MM))
            cx, cy = (cr.x0 + cr.x1) / 2, (cr.y0 + cr.y1) / 2
            clip = fitz.Rect(cx - fw / 2, cy - fh / 2, cx + fw / 2, cy + fh / 2)
            dst = fitz.Rect(L_, d_["T"] * MM, R_, d_["B"] * MM)
            pg.draw_rect(dst, color=None, fill=(1, 1, 1), overlay=True)     # clean ground under the drawing
            pg.show_pdf_page(dst, vd, i, clip=clip, oc=ocg_a)
            cuts[d_["label"]] = (i, cr + (-3 * MM, -3 * MM, 3 * MM, 3 * MM))
            nd += 1
    elif bx.get("drawings"):
        flags.append("FLAG %s not found: Archicad drawings not placed" % os.path.basename(vp))
    print("drawings placed: %d of %d" % (nd, len(bx.get("drawings", []))))
    ocg_d = doc.add_ocg("Diagrams", on=True)
    ocg_p = doc.add_ocg("Pictures", on=True)
    pp = os.path.join(odir, "postpro")
    os.makedirs(pp, exist_ok=True)
    # Archicad drawings cut out one by one (vector, at the board's 1/scale: 1 mm on paper = 1 mm in the file)
    for d_ in bx.get("drawings", []):
        r_ = cuts.get(d_["label"])                            # v1.4: cut from the scratch page, to what is drawn
        if r_ is None:
            continue
        one = fitz.open()
        one.new_page(width=r_[1].width, height=r_[1].height).show_pdf_page(one[0].rect, vd2, r_[0], clip=r_[1])
        nm = safe(d_["label"])
        one.save(os.path.join(pp, nm + ".pdf"))
        open(os.path.join(pp, nm + ".svg"), "w", encoding="utf-8").write(one[0].get_svg_image(text_as_path=False))
        one.close()
    print("postpro: %d drawings cut out" % len(cuts))
    for b in bx["boxes"]:
        box = fitz.Rect(b["L"] * MM * sx, b["T"] * MM * sy, b["R"] * MM * sx, b["B"] * MM * sy)
        p = b.get("path")
        gk = {"IDEA": "idea", "ABSTRACT": "zones", "USERS": "users"}.get(b["label"].split()[0].upper())
        if gk:                                                # v1.7: ChatGPT redraw (Aras 13 Dec 20:18) in input\ wins
            for e_ in (".png", ".jpg", ".jpeg"):
                q_ = os.path.join(ROOT, "input", "personal_boards", who, gk + "_gpt" + e_)
                if os.path.isfile(q_):
                    p = q_
                    break
        if b["label"].startswith("V1") and p and "axo" in os.path.basename(p).lower():
            p = None                                          # v1.7: old Archicad 3D stand-in for V1 dropped
        if not p or not os.path.isfile(p):
            empty.append(b["label"])
            continue
        vec = os.path.splitext(p)[0] + ".pdf"
        try:
            if p.lower().endswith(".png") and os.path.isfile(vec) and os.path.getsize(vec) < MAX_PDF:
                d = fitz.open(vec)
                r = trim_pdf(d[0])                        # v1.7: white margins cut, then fitted + centred in the box
                pg.show_pdf_page(fitc(box, r.width, r.height), d, 0, clip=r, oc=ocg_d if "diagrams" in p.lower() else ocg_p)
                d.close()
                done.append(b["label"] + " (vector)")
            else:
                pm = fitz.Pixmap(p)
                cl = trim_pix(pm)
                try:
                    pg.insert_image(fitc(box, cl.width, cl.height), filename=p, clip=cl, oc=ocg_d if "diagrams" in p.lower() else ocg_p)
                except TypeError:                         # old PyMuPDF without clip: whole picture, centred
                    pg.insert_image(fitc(box, pm.width, pm.height), filename=p, oc=ocg_d if "diagrams" in p.lower() else ocg_p)
                done.append(b["label"])
        except Exception as ex:
            flags.append("FLAG %s: %s" % (b["label"], str(ex)[:200]))
            continue
        import shutil
        for q in (p, vec):
            if os.path.isfile(q) and not (q == vec and os.path.getsize(vec) >= MAX_PDF):
                shutil.copy2(q, os.path.join(pp, safe(b["label"]) + os.path.splitext(q)[1]))
    out = os.path.join(odir, "%s_personal_board_A0_composed.pdf" % who)
    put_texts()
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


def biggest_cluster(rs, gap=15 * MM):
    """rects grouped when closer than gap; the group with the largest area wins"""
    cl = []
    for r in sorted(rs, key=lambda q: q.x0):
        for c in cl:
            if r.x0 <= c[0].x1 + gap and r.x1 >= c[0].x0 - gap and r.y0 <= c[0].y1 + gap and r.y1 >= c[0].y0 - gap:
                c[0] |= r
                c[1] += r.width * r.height
                break
        else:
            cl.append([fitz.Rect(r), r.width * r.height])
    merged = True
    while merged:                                          # merge groups that grew into each other
        merged = False
        for i in range(len(cl)):
            for j in range(i + 1, len(cl)):
                a, b = cl[i][0], cl[j][0]
                if a.x0 <= b.x1 + gap and a.x1 >= b.x0 - gap and a.y0 <= b.y1 + gap and a.y1 >= b.y0 - gap:
                    cl[i][0] |= b
                    cl[i][1] += cl[j][1]
                    del cl[j]
                    merged = True
                    break
            if merged:
                break
    return max(cl, key=lambda c: c[0].width * c[0].height)[0]


def content_rects(page):
    """bounding rects of what is drawn on a scratch page: vector paths + text, without the ZZSCR tag and without
    marks near the right / top paper edge (master ticks)"""
    W, H = page.rect.width, page.rect.height
    out = []
    for d in page.get_drawings():
        r = d.get("rect")
        if r and r.x1 < W - 40 * MM and r.y0 > 40 * MM and r.width < W * 0.98:
            out.append(fitz.Rect(r))
    for w in page.get_text("words"):
        if w[4].startswith("ZZSCR"):
            continue
        r = fitz.Rect(w[:4])
        if r.x1 < W - 40 * MM and r.y0 > 40 * MM:
            out.append(r)
    return out


def safe(s):
    return "".join(c if c.isalnum() or c in "-_" else "_" for c in s).strip("_")[:80]


def fit(box, w, h):
    """largest rect with w:h inside box, top-left aligned"""
    s = min(box.width / w, box.height / h)
    return fitz.Rect(box.x0, box.y0, box.x0 + w * s, box.y0 + h * s)


def find_page(vd, bx, d_):
    """scratch page index of a drawing: by ZZSCR tag, else by page width"""
    sc = (bx.get("scratch") or {}).get(d_["view"])
    if not sc:
        return None
    if sc.get("tag"):
        for i, q in enumerate(vd):
            if any(w_[4] == sc["tag"] for w_ in q.get_text("words")):
                return i
    for i, q in enumerate(vd):
        if abs(q.rect.width / MM - sc["w_mm"]) <= 1:
            return i
    return None


def compact(bx, vp, flags):
    """v1.7 (Aras 13 Dec 20:16 'so much gap ... diagrams not even visible'): each row of drawing frames shrinks to its
    tallest drawing (+ title band); everything below moves up; the freed height stretches the LAST row (3D / mood)."""
    if not (bx.get("drawings") and os.path.isfile(vp)):
        return
    vd = fitz.open(vp)
    rows = {}
    for d_ in bx["drawings"]:
        i = find_page(vd, bx, d_)
        nh = d_["B"] - d_["T"]
        if i is not None:
            rs = [r_ for r_ in content_rects(vd[i]) if not r_.is_empty]
            if rs:
                nh = min(nh, biggest_cluster(rs).height / MM + 6.0)      # v1.7 (v1.8d back): rows only shrink
        k = round(d_["T"], 1)
        ob, h = rows.get(k, (0.0, 0.0))
        rows[k] = (max(ob, d_["B"]), max(h, nh))
    vd.close()
    shr = [(B_, max(0.0, (B_ - T_) - h)) for T_, (B_, h) in rows.items()]
    slack = sum(s_ for _, s_ in shr)
    if slack < 1:
        return
    els = bx["drawings"] + bx["boxes"]
    lastT = max(e["T"] for e in els)
    lastB = max(e["B"] for e in els if abs(e["T"] - lastT) < 0.5 or e["T"] >= lastT)
    t0 = lastT - slack

    def Y(y):
        if y >= lastT - 0.5:
            return t0 + (y - lastT) * (lastB - t0) / max(1.0, lastB - lastT)
        return y - sum(s_ for B_, s_ in shr if B_ <= y + 0.5)
    for e in els:
        e["T"], e["B"] = Y(e["T"]), Y(e["B"])
    for q in bx.get("texts", []):
        if q["y_top"] > 80:                                 # title band at the top stays
            q["y_top"] = Y(q["y_top"] + 2.0) - 2.0              # titles sit 2 mm above their frame
    flags.append("INFO rows compacted: %.0f mm freed, last row %.0f -> %.0f mm high" % (slack, lastB - lastT, lastB - t0))
    if lastB - t0 < 120:
        flags.append("FLAG last row only %.0f mm high (drawings take the page)" % (lastB - t0))


def reflow(bx, vp, flags, G=9.0, LBL=7.0, X0=20.0, X1=821.0):
    """v1.8 (Aras 13 Dec: frames widened over their neighbours, Begum plans cut): every drawing frame gets the width it
    needs (drawn width + 4 mm); in a row whose frames no longer fit side by side the overflow moves to a NEW LINE under
    the row (everything below moves down; compact() then sizes the rows). 1/scale kept, nothing scaled or cut."""
    if not (bx.get("drawings") and os.path.isfile(vp)):
        return
    vd = fitz.open(vp)
    need = {}
    for d_ in bx["drawings"]:
        i = find_page(vd, bx, d_)
        rs = [r_ for r_ in content_rects(vd[i]) if not r_.is_empty] if i is not None else []
        c = biggest_cluster(rs) if rs else None
        fw_, fh_ = d_["R"] - d_["L"], d_["B"] - d_["T"]
        # v1.8c (laptop 13 Dec: v1.8 scrambled boards; stray far geometry made clusters huge): growth capped at +30 %
        # of the frame and the page width; beyond that the frame keeps its size and the drawing is centre-cut (v1.7)
        cw_ = c.width / MM + 4.0 if c else fw_
        ch_ = c.height / MM + 6.0 if c else fh_
        need[id(d_)] = (min(max(fw_, cw_), fw_ * 1.3, X1 - X0) if cw_ <= fw_ * 1.3 else fw_,
                        min(max(fh_, ch_), fh_ * 1.3) if ch_ <= fh_ * 1.3 else fh_)
    vd.close()
    texts = bx.get("texts", [])

    def title_of(d_):
        return [q for q in texts if abs(q["x"] - d_["L"]) < 1.0 and -LBL - 1 <= q["y_top"] - d_["T"] <= 1.0]

    def push(y, dy):                                         # everything starting below y moves down by dy
        for e in bx["drawings"] + bx["boxes"]:
            if e["T"] > y + 0.5:
                e["T"] += dy
                e["B"] += dy
        for q in texts:
            if q["y_top"] > y + 0.5:
                q["y_top"] += dy
    done_ = set()                                            # v1.8b: rows re-read each pass (push() moves them)
    while True:
        rest = [d_ for d_ in bx["drawings"] if id(d_) not in done_]
        if not rest:
            break
        T0 = min(round(d_["T"], 1) for d_ in rest)
        row = sorted([d_ for d_ in rest if round(d_["T"], 1) == T0], key=lambda d_: d_["L"])
        done_.update(id(d_) for d_ in row)
        x = max(X0, row[0]["L"] - 0.0)
        over = []
        for d_ in row:
            w, h = need[id(d_)]
            tt = title_of(d_)
            if x + w > X1 + 0.5 and d_ is not row[0]:
                over.append((d_, w, h, tt))
                continue
            L_ = min(x, X1 - w) if d_ is row[0] else x
            for q in tt:
                q["x"] += L_ - d_["L"]
            d_["L"], d_["R"] = L_, L_ + w
            x = d_["R"] + G
        rowB = max(d_["B"] for d_ in row if all(d_ is not o[0] for o in over))
        for d_, w, h, tt in over:                            # new line under the row
            dy = h + LBL + G
            push(rowB, dy)
            T_new = rowB + G + LBL
            for q in tt:
                q["x"] += X0 - d_["L"]
                q["y_top"] += T_new - d_["T"]
            d_["L"], d_["R"], d_["T"], d_["B"] = X0, X0 + w, T_new, T_new + (d_["B"] - d_["T"])
            rowB = d_["B"]
            flags.append("INFO %s: %.0f mm wide, moved to its own line (row too wide at 1/%d)" % (d_["label"], w, bx.get("scale", 200)))


def trim_pdf(page):
    """area actually drawn on a diagram page (paths, text, images) + 2 mm"""
    pr = page.rect                                            # v1.8: page-size backgrounds / white fills are not drawing
    rs = [fitz.Rect(d["rect"]) for d in page.get_drawings() if d.get("rect")
          and not (d.get("fill") and min(d["fill"]) > 0.97 and not d.get("color"))
          and not (d["rect"].width > pr.width * 0.9 and d["rect"].height > pr.height * 0.9)]
    rs += [fitz.Rect(w[:4]) for w in page.get_text("words")]
    rs += [fitz.Rect(b["bbox"]) for b in page.get_image_info()]
    rs = [r for r in rs if not r.is_empty and r.width < page.rect.width * 0.995]
    if not rs:
        return page.rect
    u = fitz.Rect(rs[0])
    for r in rs[1:]:
        u |= r
    return (u + (-2 * MM, -2 * MM, 2 * MM, 2 * MM)) & page.rect


def trim_pix(pm):
    """non-white area of a picture (sampled grid), in pixels"""
    st = max(1, max(pm.width, pm.height) // 500)
    x0, y0, x1, y1 = pm.width, pm.height, 0, 0
    bg = pm.pixel(1, 1)[:3]                                   # v1.8: canvas colour from the corner (light grey canvases too)
    for y in range(0, pm.height, st):
        for x in range(0, pm.width, st):
            px = pm.pixel(x, y)
            if (pm.alpha and px[-1] < 10) or min(px[:3]) >= 245 or max(abs(a - b) for a, b in zip(px[:3], bg)) < 12:
                continue
            x0, y0, x1, y1 = min(x0, x), min(y0, y), max(x1, x), max(y1, y)
    if x1 <= x0 or y1 <= y0:
        return fitz.Rect(0, 0, pm.width, pm.height)
    m = 2 * st
    return fitz.Rect(max(0, x0 - m), max(0, y0 - m), min(pm.width, x1 + m), min(pm.height, y1 + m))


def fitc(box, w, h):
    """largest rect with w:h inside box (box already starts under its title), centred"""
    b = fitz.Rect(box)
    s = min(b.width / w, b.height / h)
    x0, y0 = b.x0 + (b.width - w * s) / 2, b.y0 + (b.height - h * s) / 2
    return fitz.Rect(x0, y0, x0 + w * s, y0 + h * s)


if __name__ == "__main__":
    main()
