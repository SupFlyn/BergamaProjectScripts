# -*- coding: utf-8 -*-
"""Bergama URBAN DESIGN boards B1 + B2 for the Final Review, v1.22 (24 Dec 2026). Runs outside Archicad and Rhino.

B1 = Aras's masterplan, the whole site at true 1:1000 on 2850 x 590 mm, with the node frames, the 12 section lines, the
three projects, legend, scale bar and north. B2 = per node the plan 1:500, two views, two sections 1:500, 2850 x 590 mm.
Read live from kit/Data: board_layout_v2.json (boxes, mm), section_lines.json (cuts + look), element_pens_v7.json (colours),
text_sizes_v1.json (letter heights), board_texts_v1.json (title, names, projects). Sections come from --sec-dir <k>.pdf, views
from --views-dir <N>_v1.png / <N>_v2.png; viewpoints.json there ({"N1_v1": {"cam": [x, y], "to": [x, y]}}, survey m) puts
the viewpoint marks on both boards. What is not there yet is an empty labelled box and a FLAG line.
Earlier versions (Aras's notes of 13 and 14 Dec on every cut) are written in v1.19 and in section_lines.json.

v1.22: heritage in the red of his masterplan (Aras 24 Dec: "heritage to same colour with masterplan"), copy v3 first, legend.
v1.21: "Existing park" in the legend (Aras 23 Dec: "these parks are not our designs"), masterplan copy v2 first, long notes wrapped.

python bergama_urban_board_svg_v1_22.py [--svg PATH] [--sec-dir DIR] [--views-dir DIR] [--out DIR]
"""
import os, re, sys, json, time, glob, base64, shutil, subprocess, math


VERSION = "v1.22"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
CDIR = os.path.join(ROOT, "cached", "bergama_urban_board")
OUT = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(ROOT, *(("Assets",) if os.path.isdir(os.path.join(ROOT, "Assets", "output", "urban_board")) else ()), "output", "urban_board")
LOGD = os.path.join(ROOT, "logs")
SEC_DIR = sys.argv[sys.argv.index("--sec-dir") + 1] if "--sec-dir" in sys.argv else os.path.join(ROOT, *(("Assets",) if os.path.isdir(os.path.join(ROOT, "Assets", "output", "urban_board")) else ()), "output", "urban_board", "sections_post")
VIEW_DIR = sys.argv[sys.argv.index("--views-dir") + 1] if "--views-dir" in sys.argv else os.path.join(ROOT, *(("Assets",) if os.path.isdir(os.path.join(ROOT, "Assets", "output", "urban_board")) else ()), "output", "urban_board", "views")
BROWSERS = (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe") + tuple(sorted(
    glob.glob(r"C:\Program Files (x86)\Microsoft\EdgeCore\*\msedge.exe"), reverse=True)) + tuple(
    glob.glob(os.path.join(os.environ.get("LOCALAPPDATA", ""), "Google", "Chrome", "Application", "chrome.exe"))) + tuple(
    p for p in (shutil.which("msedge"), shutil.which("chrome"), "/opt/pw-browsers/chromium") if p)
TIMEOUT_S = 3600
PLAN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Data", "masterplan_place_v1.json"), encoding="utf-8"))
MATRIX0 = PLAN["matrix"]
VB0 = tuple(PLAN["artboard"])                                               # the viewBox that matrix belongs to
SVGS = tuple(PLAN["svg"]) + ("B19_setB_layers123-son_recoloured_v3.svg", "B19_setB_layers123-son_recoloured_v2.svg", "B19_setB_layers123-son_recoloured.svg", "B19_setB_layers123-son.svg")
SITE_C = (3191.05 + PLAN["shift"][0], 625.4 + PLAN["shift"][1])     # middle of the drawn site on his artboard, SVG units (roads + buildings y 46.2..1204.6, ground x 73.5..6308.6)
# middle of Aras's hand-drawn node boxes (13 Dec 04:17 UTC), survey m
NODES = [("N1", u"Neighbourhoods", (29765.68, 32609.39)), ("N2", u"Cultural Heritage", (29837.03, 32320.73)),
         ("N3", u"Bazaar", (29996.78, 32215.35)), ("N4", u"Archaeological Site", (30215.83, 31892.75)),
         ("N5", u"Settled Housing", (30541.72, 31403.05)), ("N6", u"Industrial Area", (30931.98, 31162.24))]      # N6: moved onto the building of zone plan v27, place proposed (his box of 13 Dec: 31244.93, 30881.12)
# m the box is slid across the sheet toward the stream; 0 = exactly his own box (N1: his box does not reach the water)
NODE_SLIDE = {"N1": 30.0}
NODE_W, NODE_D = 230.0, 100.0     # m, one 460 x 200 mm plan at 1:500
MM = 72.0 / 25.4
CITY_PALE, ASPHALT = 0.55, "909090"     # measured on masterplan copy v7: how far the town is mixed into the paper, colour of the car bridges
LOG = []


def log(s):
    LOG.append(s)
    print(s, flush=True)


def data(nm):
    return json.load(open(os.path.join(HERE, "..", "Data", nm), encoding="utf-8"))


def find_svg():
    if "--svg" in sys.argv:
        return sys.argv[sys.argv.index("--svg") + 1]
    for nm in SVGS:
        p = os.path.join(ROOT, "Assets", "plan_sources", "plan", nm)
        if os.path.isfile(p):
            if nm != SVGS[0]:
                log("FLAG recoloured masterplan not found: %s has the old colours" % nm)
            return p
    return None


def print_svg(svg):
    """SVG -> one-page vector PDF with Chromium (MasterPrint v1.1 method); cached by SVG size + time"""
    os.makedirs(CDIR, exist_ok=True)
    pdf, stp = os.path.join(CDIR, "master_print.pdf"), os.path.join(CDIR, "master_print.stamp")
    stamp = "%s/%d/%d" % (os.path.basename(svg), os.path.getsize(svg), int(os.path.getmtime(svg)))
    with open(svg, "rb") as f:
        head = f.read(20000)
    m = re.search(rb'<svg\b[^>]*?\bviewBox="([^"]+)"', head, re.S)
    if not m:
        raise SystemExit("STOP: the SVG has no viewBox")
    vb = [float(v) for v in re.split(r"[\s,]+", m.group(1).decode().strip())[:4]]
    if os.path.isfile(pdf) and os.path.isfile(stp) and json.load(open(stp)).get("stamp") == stamp:
        log("masterplan PDF cached (%s)" % stamp)
        return pdf, vb
    exe = next((b for b in BROWSERS if os.path.isfile(b)), None)
    if not exe:
        raise SystemExit("STOP: no Edge or Chrome found")
    raw = open(svg, "rb").read()
    idir = os.path.join(CDIR, "master_print_img")
    shutil.rmtree(idir, ignore_errors=True)
    os.makedirs(idir)
    n = [0]

    def out(mm):
        n[0] += 1
        fn = "i%03d.%s" % (n[0], "png" if mm.group(2) == b"png" else "jpg")
        with open(os.path.join(idir, fn), "wb") as g:
            g.write(base64.b64decode(re.sub(rb"\s+", b"", mm.group(3))))
        return mm.group(1) + b'"master_print_img/' + fn.encode() + b'"'
    raw = re.sub(rb'((?:xlink:)?href=)"data:image/(png|jpeg|jpg);base64,([^"]*)"', out, raw)
    with open(os.path.join(CDIR, "master_print.svg"), "wb") as f:
        f.write(raw)
    raw = None
    log("pictures kept as files: %d" % n[0])
    html = os.path.join(CDIR, "master_print.html")
    with open(html, "w", encoding="utf-8") as f:
        f.write("<!DOCTYPE html><html><head><style>@page{size:%.4fpx %.4fpx;margin:0}html,body{margin:0;padding:0}"
                "object{display:block;width:%.4fpx;height:%.4fpx}</style></head><body><object type=\"image/svg+xml\" "
                "data=\"master_print.svg\"></object></body></html>" % (vb[2], vb[3], vb[2], vb[3]))
    for p in (pdf, stp):
        if os.path.isfile(p):
            os.remove(p)
    log("printing the masterplan with %s (up to %d min) ..." % (os.path.basename(exe), TIMEOUT_S // 60))
    t0 = time.time()
    try:
        subprocess.run([exe, "--headless", "--disable-gpu"] + (["--no-sandbox", "--disable-dev-shm-usage"] if sys.platform.startswith("linux") else []) + ["--no-pdf-header-footer", "--allow-file-access-from-files",
                        "--print-to-pdf=" + pdf, "file:///" + html.replace("\\", "/")], capture_output=True, timeout=TIMEOUT_S)
    except subprocess.TimeoutExpired:
        raise SystemExit("STOP: the browser did not finish in %d min" % (TIMEOUT_S // 60))
    if not os.path.isfile(pdf) or os.path.getsize(pdf) < 1000:
        raise SystemExit("STOP: the browser wrote no PDF")
    json.dump({"stamp": stamp, "viewbox": vb}, open(stp, "w"))
    log("masterplan PDF %.1f MB in %.0f s" % (os.path.getsize(pdf) / 1e6, time.time() - t0))
    return pdf, vb


def read_matrix(vb):
    if abs(vb[2] - VB0[0]) < 0.01 and abs(vb[3] - VB0[1]) < 0.01:          # the masterplan of masterplan_place_v1.json
        return MATRIX0
    p = os.path.join(ROOT, "cached", "bergama_masterplanbase", "masterplan.json")
    try:
        with open(p, "rb") as f:
            head = f.read(4000000).decode("utf-8", "ignore")
        m = re.search(r'"matrix"\s*:\s*\[([^\]]+)\]', head)
        w = [float(v) for v in m.group(1).split(",")]
        if len(w) == 6:
            log("SVG -> survey matrix from MasterplanBase cache: %s" % ", ".join("%.6f" % v for v in w))
            ok = abs(vb[2] - VB0[0]) < 0.01 and abs(vb[3] - VB0[1]) < 0.01
            if not ok:
                log("FLAG this SVG's viewBox %.3f x %.3f is not the fitted frame %.3f x %.3f" % (vb[2], vb[3], VB0[0], VB0[1]))
            return w
    except Exception as ex:
        log("matrix not read from %s (%s)" % (p, type(ex).__name__))
    log("FLAG using the stored MasterplanBase v1.25 matrix")
    return MATRIX0


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(LOGD, exist_ok=True)
    log("Bergama urban boards B1 + B2 %s  %s" % (VERSION, time.strftime("%Y-%m-%d %H:%M")))
    try:
        import pymupdf as fitz
    except ImportError:
        import fitz
    svg = find_svg()
    if not svg:
        raise SystemExit("STOP: no masterplan SVG found (give --svg PATH)")
    log("masterplan: %s" % svg)
    pdf, vb = print_svg(svg)
    a, b, c, d, e, f = read_matrix(vb)
    det = a * d - b * c
    u = math.sqrt(abs(det))                                    # m per SVG unit

    def s2v(p):                                                # survey m -> SVG units
        x, y = p[0] - e, p[1] - f
        return ((d * x - c * y) / det, (-b * x + a * y) / det)

    def node_c(k, cc):                                         # box middle on his drawing, SVG units
        q = s2v(cc)
        return (q[0], q[1] + NODE_SLIDE.get(k, 0.0) / u)
    src = fitz.open(pdf)
    sp = src[0].rect
    kx, ky = sp.width / vb[2], sp.height / vb[3]               # SVG unit -> PDF pt
    LAY, SL, TX = data("board_layout_v2.json"), data("section_lines.json"), data("board_texts_v1.json")
    T = dict((s["key"], s["min_mm"]) for s in data("text_sizes_v1.json")["sizes"])
    E = dict((q["key"], q) for q in data("element_pens_v7.json")["elements"])
    rgb = lambda h: tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    INK, GREY, MARK = rgb(E["sign"]["line"]), rgb(E["dim"]["line"]), rgb(E["marker"]["line"])
    wcut, wline, wmark = E["cut"]["mm"]["1:500"], E["dim"]["mm"]["1:500"], E["marker"]["mm"]["1:500"]
    vp = {}
    fv = os.path.join(VIEW_DIR, "viewpoints.json")
    if os.path.isfile(fv):
        vp = json.load(open(fv, encoding="utf-8"))
    ff = next((p for p in (r"C:\Windows\Fonts\arial.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf") if os.path.isfile(p)), None)
    fb = next((p for p in (r"C:\Windows\Fonts\arialbd.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf") if os.path.isfile(p)), None)
    if not ff or not fb:
        raise SystemExit("STOP: no Arial or Liberation Sans on this PC")
    F = {False: fitz.Font(fontfile=ff), True: fitz.Font(fontfile=fb)}

    taken = []                                                 # boxes of all texts on the sheet, mm

    def free(x0, yc, w, h):
        return not any(x0 - 2 < b_[2] and x0 + w + 2 > b_[0] and yc - h / 2 - 2 < b_[3] and yc + h / 2 + 2 > b_[1] for b_ in taken)

    def txt(pg, x, y, s, key, col=INK, bold=False, al="l", halo=False):
        """x mm, y mm = middle of the capitals, key = row of the text size table; returns the width in mm"""
        fs = T[key] / 0.716 * MM
        w = F[bold].text_length(s, fs) / MM
        x0 = x - {"l": 0.0, "c": w / 2, "r": w}[al]
        taken.append((x0, y - T[key] / 2, x0 + w, y + T[key] / 2))
        p = fitz.Point(x0 * MM, (y + T[key] / 2) * MM)
        kw = dict(fontsize=fs, fontname="FB" if bold else "FR", fontfile=fb if bold else ff)
        if halo:
            pg.insert_text(p, s, color=(1, 1, 1), fill=(1, 1, 1), render_mode=2, border_width=0.16, **kw)
        pg.insert_text(p, s, color=col, **kw)
        return w

    def poly(pg, pts, col, w, close=True, fill=None, dash=None):
        pts = [fitz.Point(x * MM, y * MM) for x, y in pts]
        pg.draw_polyline(pts + (pts[:1] if close else []), color=col, width=w * MM, fill=fill, dashes=dash)

    def rect(pg, it, col, w, fill=None):
        x, y, w_, h_ = it
        poly(pg, [(x, y), (x + w_, y), (x + w_, y + h_), (x, y + h_)], col, w, fill=fill)

    def empty(pg, it, label):
        rect(pg, it, rgb(E["road"]["line"]), wline, fill=rgb(E["paving"]["fill"][0]))
        txt(pg, it[0] + it[2] / 2, it[1] + it[3] / 2, label, "caption", GREY, al="c")

    def place(pg, scale, cv, it):
        """his masterplan at 1:scale, SVG point cv in the middle of the box; returns SVG units -> mm on the sheet"""
        L, Tp, w, h = it
        k = u * 1000.0 / scale                                 # mm per SVG unit
        x0, y0 = cv[0] - w / 2 / k, cv[1] - h / 2 / k
        full = fitz.Rect(x0 * kx, y0 * ky, (x0 + w / k) * kx, (y0 + h / k) * ky)
        clip = full & sp
        if abs(clip.width - full.width) > 0.5 or abs(clip.height - full.height) > 0.5:
            log("FLAG a 1:%d window runs past his artboard (white there)" % scale)
        at = lambda q: (L + (q[0] - x0) * k, Tp + (q[1] - y0) * k)
        p0, p1 = at((clip.x0 / kx, clip.y0 / ky)), at((clip.x1 / kx, clip.y1 / ky))
        pg.show_pdf_page(fitz.Rect(p0[0] * MM, p0[1] * MM, p1[0] * MM, p1[1] * MM), src, 0, clip=clip, keep_proportion=False)
        return at

    def section_mark(pg, at, k, box, name, size):
        """thin line on the cut, thick ends with an arrow to the side the section looks to, and its name at both ends"""
        p, q = [at(s2v(v)) for v in SL["lines"][k]]
        L, Tp, R, B = box[0] + 3, box[1] + 3, box[0] + box[2] - 3, box[1] + box[3] - 3
        t0, t1 = 0.0, 1.0
        dx, dy = q[0] - p[0], q[1] - p[1]
        for pp, qq in ((-dx, p[0] - L), (dx, R - p[0]), (-dy, p[1] - Tp), (dy, B - p[1])):
            if pp == 0:
                if qq < 0:
                    t1 = -1
                continue
            r = qq / pp
            t0, t1 = (max(t0, r), t1) if pp < 0 else (t0, min(t1, r))
        if t0 >= t1:
            log("FLAG section line %s is not inside its frame" % k)
            return
        p, q = (p[0] + t0 * dx, p[1] + t0 * dy), (p[0] + t1 * dx, p[1] + t1 * dy)
        ln = math.hypot(q[0] - p[0], q[1] - p[1])
        ux, uy = (q[0] - p[0]) / ln, (q[1] - p[1]) / ln
        lk = SL["look"][k]
        o, g = s2v(SL["lines"][k][0]), s2v((SL["lines"][k][0][0] + lk[0], SL["lines"][k][0][1] + lk[1]))
        gl = math.hypot(g[0] - o[0], g[1] - o[1])
        nx, ny = (g[0] - o[0]) / gl, (g[1] - o[1]) / gl
        poly(pg, [p, q], INK, wline, close=False, dash="[%.1f %.1f %.1f %.1f] 0" % (6 * MM, 1.5 * MM, 1 * MM, 1.5 * MM))
        for (x, y), s in ((p, 1), (q, -1)):
            poly(pg, [(x, y), (x + s * ux * 8, y + s * uy * 8)], INK, wcut, close=False)
            poly(pg, [(x, y), (x + s * ux * 4, y + s * uy * 4), (x + s * ux * 2 + nx * 4, y + s * uy * 2 + ny * 4)], INK, 0.05, fill=INK)
            txt(pg, x + s * ux * 3 - nx * size, y + s * uy * 3 - ny * size, name, "drawing_title", al="r" if nx > 0.3 else "l" if nx < -0.3 else "c", halo=True)

    def view_mark(pg, at, key, label):
        """viewpoint: number in a circle at the camera, wedge toward the target"""
        q = vp.get(key)
        if not q:
            return False
        c_, g = at(s2v(q["cam"])), at(s2v(q["to"]))
        an = math.atan2(g[1] - c_[1], g[0] - c_[0])
        poly(pg, [c_] + [(c_[0] + 14 * math.cos(an + s), c_[1] + 14 * math.sin(an + s)) for s in (-0.42, 0.42)], MARK, wmark, fill=MARK)
        pg.draw_circle(fitz.Point(c_[0] * MM, c_[1] * MM), 4.4 * MM, color=MARK, fill=(1, 1, 1), width=wmark * MM)
        txt(pg, c_[0], c_[1], label, "drawing_title", MARK, True, "c")
        return True

    def scalebar(pg, x, y, scale, steps):
        k = 1000.0 / scale
        for i, (p, q) in enumerate(zip(steps, steps[1:])):
            rect(pg, (x + p * k, y - 2, (q - p) * k, 2), INK, wline, fill=None if i % 2 else INK)
        for v in steps:
            txt(pg, x + v * k, y - 6, "%d%s" % (v, " m" if v == steps[-1] else ""), "caption", al="c")

    def north(pg, cx, cy, r):
        nv, o = s2v((e, f + 1.0)), s2v((e, f))
        ln = math.hypot(nv[0] - o[0], nv[1] - o[1])
        nx, ny = (nv[0] - o[0]) / ln, (nv[1] - o[1]) / ln      # survey north on the sheet (y down)
        pg.draw_circle(fitz.Point(cx * MM, cy * MM), r * MM, color=INK, width=wline * MM)
        poly(pg, [(cx + nx * r, cy + ny * r), (cx - ny * r * 0.22, cy + nx * r * 0.22), (cx + ny * r * 0.22, cy - nx * r * 0.22)], INK, 0.05, fill=INK)
        poly(pg, [(cx, cy), (cx - nx * r, cy - ny * r)], INK, wmark, close=False)
        txt(pg, cx + nx * (r + 5), cy + ny * (r + 5), "N", "caption", al="c")

    box = lambda it: (it["x"], it["y"], it["w"], it["h"])
    # ---------------- B1 masterplan 1:1000 ----------------
    d1 = fitz.open()
    SW, SH = LAY["B1"]["sheet"]
    p1 = d1.new_page(width=SW * MM, height=SH * MM)
    I = dict((it["label"].split(",")[0].split(":")[0], box(it)) for it in LAY["B1"]["items"])
    plan = I["Your masterplan"]
    m1 = place(p1, 1000, SITE_C, plan)
    for k in sorted(q for q in SL["lines"] if q[:2] in [n[0] for n in NODES]):
        (x0, y0), (x1, y1) = [s2v(p) for p in SL["lines"][k]]
        cx, cy = next(node_c(n[0], n[2]) for n in NODES if n[0] == k[:2])
        if abs((x0 + x1) / 2 - cx) * u > NODE_W / 2 + 40:          # the node has moved, the line is not drawn there yet
            log("FLAG section line %s lies away from its node, left out" % k)
            continue
        section_mark(p1, m1, k, plan, k, 6.0)
    for q in TX["projects"]:                                   # name on a leader, on the first free height
        x, y = m1(q["svg"])
        w = F[True].text_length(q["label"], T["drawing_title"] / 0.716)
        tl = next((d_ for d_ in (q.get("label_dy_mm", -34.0), -34.0, 40.0, -48.0, 54.0) if free(x - w / 2, y + d_ + math.copysign(4.0, d_), w, T["drawing_title"])),
                  q.get("label_dy_mm", -34.0))
        poly(p1, [(x, y), (x, y + tl)], INK, wmark, close=False)
        p1.draw_circle(fitz.Point(x * MM, y * MM), 1.2 * MM, color=INK, fill=INK, width=0.1)
        txt(p1, x, y + tl + math.copysign(4.0, tl), q["label"], "drawing_title", INK, True, "c", halo=True)
    for k, nm, cc in NODES:                                    # name over the frame's left end, else right end, else under it
        cx, cy = m1(node_c(k, cc))
        w, h = NODE_W, NODE_D
        rect(p1, (cx - w / 2, cy - h / 2, w, h), MARK, 2 * wmark)
        wk = F[True].text_length(k, T["heading"] / 0.716)
        wt = wk + 3 + F[False].text_length(nm, T["drawing_title"] / 0.716)
        c_ = [(cx - w / 2, cy - h / 2 - 7), (cx + w / 2 - wt, cy - h / 2 - 7), (cx - w / 2, cy + h / 2 + 7), (cx + w / 2 - wt, cy + h / 2 + 7)]
        x, y = next((q for q in c_ if free(q[0], q[1], wt, T["heading"])), c_[0])
        txt(p1, x, y, k, "heading", MARK, True, halo=True)
        txt(p1, x + 3 + wk, y, nm, "drawing_title", INK, halo=True)
    if not any(q["node"] == "N6" for q in TX["projects"]):
        log("FLAG N6 project not marked: its way round waits for Aras (mirrored or turned)")
    nvp = sum(view_mark(p1, m1, "%s_v%d" % (n[0], i), str(2 * j + i)) for j, n in enumerate(NODES) for i in (1, 2))
    x, y, w, h = I["Title"]
    txt(p1, x, y + 8.5, TX["title"], "board_title", bold=True)
    txt(p1, x, y + 28, "Masterplan  1:1000", "heading")
    txt(p1, x, y + 41, u"%s    %s" % (TX["group"], u", ".join(TX["names"])), "drawing_title", GREY)
    x, y, w, h = I["Legend"]
    LEG = (("water", "Water"), ("route", "River path and bike lane"), ("deck", "Timber deck, terraces"), ("lawn", "Lawn"), ("tree", "Trees"),
           ("park", "Existing park"), ("proposed", "Proposed building"), ("existing", "Existing building"), ("heritage", "Heritage building"), ("paving", "Paving"), ("road", "Car bridge"))
    pale = lambda c: tuple(v + CITY_PALE * (250 / 255 - v) for v in rgb(c))        # as the town in the masterplan copy v7
    cw = w / 5.0
    X = x + 4 * cw                                             # canopies: the crossed square his drawing uses
    rect(p1, (X + 3, y + 35, 8, 8), INK, wline)
    poly(p1, [(X + 3, y + 35), (X + 11, y + 43)], INK, wline, close=False)
    poly(p1, [(X + 3, y + 43), (X + 11, y + 35)], INK, wline, close=False)
    txt(p1, X + 18, y + 39, "Canopy", "caption")
    for i, (k, s) in enumerate(LEG):
        X_, Y = x + (i // 3) * cw, y + 8 + (i % 3) * 15.5
        tone = pale if k in ("park", "existing") else rgb
        rect(p1, (X_, Y - 4, 14, 8), tone(E[k]["line"]), max(wline, E[k]["mm"]["1:500"]), fill=rgb(ASPHALT) if k == "road" else tone(E[k]["fill"][0]))
        txt(p1, X_ + 18, Y, s, "caption")
    rect(p1, (X, y + 4, 14, 8), MARK, 2 * wmark)
    txt(p1, X + 18, y + 8, "Node, drawn on B2 1:500", "caption")
    poly(p1, [(X, y + 24), (X + 14, y + 24)], INK, wcut, close=False)
    txt(p1, X + 18, y + 24, "Section line, arrow = view side", "caption")
    x, y, w, h = I["Scale bar"]
    scalebar(p1, x + 6, y + 26, 1000, (0, 50, 100, 200, 300))
    north(p1, x + w - 40, y + 24, 14)
    x, y, w, h = I["Sources"]
    line, n = "", 0
    for s in (TX["sources"].get("B1", ""), TX["ai_note"]):
        for q in s.split() + [None]:                           # wrapped to the box
            if q and F[False].text_length(line + " " + q, T["caption"] / 0.716 * MM) / MM <= w:
                line = (line + " " + q).strip()
            elif line:
                txt(p1, x, y + 8 + 7 * n, line, "caption")
                line, n = q or "", n + 1
    for k in ("sources", "ai_note"):
        if not (TX[k].get("B1") if k == "sources" else TX[k]):
            log("FLAG %s is still empty (board_texts_v1.json)" % k)
    for k, v in NODE_SLIDE.items():
        if v:
            log("note: the %s box is slid %.0f m toward the stream (NODE_SLIDE, 0 = his own box)" % (k, v))
    log("B1: %d node frames, %d section lines, %d viewpoints" % (len(NODES), len([k for k in SL["lines"] if k[0] == "N"]), nvp))

    # ---------------- B2 six nodes 1:500 ----------------
    d2 = fitz.open()
    SW, SH = LAY["B2"]["sheet"]
    p2 = d2.new_page(width=SW * MM, height=SH * MM)
    have = {"section": 0, "view": 0}
    xs = sorted(set(it["x"] for it in LAY["B2"]["items"] if it["label"].startswith("Plan")))
    for j, (k, nm, cc) in enumerate(NODES):
        col = [it for it in LAY["B2"]["items"] if xs[j] - 1 <= it["x"] < xs[j] + 460]
        for it in col:
            r, s = box(it), it["label"]
            if it["kind"] == "text":
                w = txt(p2, r[0], r[1] + r[3] / 2, k, "heading", MARK, True)
                txt(p2, r[0] + w + 4, r[1] + r[3] / 2, nm, "heading")
            elif s.startswith("Plan"):
                m2 = place(p2, 500, node_c(k, cc), r)
                rect(p2, r, GREY, wline)
                for q in (k + "-A", k + "-B"):
                    section_mark(p2, m2, q, r, q[-1], 6.0)
                for i in (1, 2):
                    view_mark(p2, m2, "%s_v%d" % (k, i), str(2 * j + i))
                for q in [q for q in TX["projects"] if q["node"] == k]:
                    x, y = m2(q["svg"])
                    txt(p2, x, y, q["label"], "drawing_title", INK, True, "c", halo=True)
                txt(p2, r[0] + 4, r[1] + r[3] - 7, "Plan  1:500", "drawing_title", halo=True)
            elif s.startswith("View"):
                i = int(s.split()[1])
                fp = next((p for p in (os.path.join(VIEW_DIR, "%s_v%d.%s" % (k, i, x)) for x in ("png", "jpg")) if os.path.isfile(p)), None)
                if fp:                                         # fill the box, cut top and bottom evenly, never stretched
                    pm = fitz.Pixmap(fp)
                    z = max(r[2] / pm.width, r[3] / pm.height)
                    cx, cy = r[2] / z, r[3] / z
                    im = fitz.open()
                    pi = im.new_page(width=pm.width, height=pm.height)
                    pi.insert_image(pi.rect, filename=fp)
                    p2.show_pdf_page(fitz.Rect(r[0] * MM, r[1] * MM, (r[0] + r[2]) * MM, (r[1] + r[3]) * MM), im, 0,
                                     clip=fitz.Rect((pm.width - cx) / 2, (pm.height - cy) / 2, (pm.width + cx) / 2, (pm.height + cy) / 2))
                    p2.draw_circle(fitz.Point((r[0] + 8) * MM, (r[1] + 8) * MM), 4.4 * MM, color=MARK, fill=(1, 1, 1), width=wmark * MM)
                    txt(p2, r[0] + 8, r[1] + 8, str(2 * j + i), "drawing_title", MARK, True, "c")
                    have["view"] += 1
                    if "%s_v%d" % (k, i) not in vp:
                        log("FLAG %s view %d: no viewpoint in viewpoints.json" % (k, i))
                else:
                    empty(p2, r, "View %d" % (2 * j + i))
            else:
                q = s.split()[1]
                if put_section(fitz, p2, q, r):
                    have["section"] += 1
                else:
                    empty(p2, r, "")
                txt(p2, r[0] + 4, r[1] + 7, "Section %s  1:500" % q, "drawing_title", halo=True)
    x0 = max(it["x"] + it["w"] for it in LAY["B2"]["items"])
    log("B2: 6 plans, %d of 12 sections, %d of 12 views (drawing width ends at %.0f of %.0f mm)" % (have["section"], have["view"], x0, SW))
    log("FLAG B2 plans: ground levels and entrances are not marked yet")
    for doc, nm in ((d1, "URB_B1_1to1000"), (d2, "URB_B2_1to500")):
        fp = os.path.join(OUT, nm + ".pdf")
        doc.save(fp, garbage=3, deflate=True)
        doc[0].get_pixmap(dpi=36).save(os.path.join(OUT, nm + "_preview.png"))
        log("wrote %s (%.1f MB)" % (fp, os.path.getsize(fp) / 1e6))
    return "done"


def put_section(fitz, pg, k, r):
    """<SEC_DIR>/<k>.pdf at true 1:500 on the bottom of its box; a taller one shows the window from 2 m under the lowest
    ground up (post json), never scaled. False when there is no PDF"""
    fp = os.path.join(SEC_DIR, k + ".pdf")
    if not os.path.isfile(fp):
        log("FLAG section %s missing" % k)
        return False
    s = fitz.open(fp)
    q = s[0].rect
    w, h = q.width / MM, q.height / MM
    top = 0.0
    if h > r[3] + 0.5:
        gt = None
        for jf in sorted(glob.glob(os.path.join(SEC_DIR, "post_v*.json"))):
            try:
                gt = json.load(open(jf, encoding="utf-8"))["cuts"][k]["ground_top_m_from_frame_top"]
            except Exception:
                pass
        bot = min(h, (max(gt) + 2.0) * 2.0) if gt else (h + r[3]) / 2.0
        top = max(0.0, bot - r[3])
        log("%ssection %s is %.0f mm high, its box %.0f: %s" % ("" if gt else "FLAG ", k, h, r[3], "cut 2 m under the lowest ground" if gt else "middle shown, no ground data"))
        if gt and min(gt) * 2.0 - top < 20.0:
            log("FLAG section %s: under 10 m left over the highest ground, roofs or tree tops may be cut" % k)
        h = r[3]
    if w > r[2] + 0.5:
        log("FLAG section %s is %.0f mm wide, its box %.0f: both ends cut evenly" % (k, w, r[2]))
    cx = max(0.0, (w - r[2]) / 2.0)
    w = min(w, r[2])
    x, y = r[0] + (r[2] - w) / 2.0, r[1] + r[3] - h
    pg.show_pdf_page(fitz.Rect(x * MM, y * MM, (x + w) * MM, (y + h) * MM), s, 0, clip=fitz.Rect(cx * MM, top * MM, (cx + w) * MM, (top + h) * MM))
    return True


if __name__ == "__main__":
    try:
        r = main()
    except SystemExit as ex:
        r = str(ex)
        log(r)
    os.makedirs(LOGD, exist_ok=True)
    lf = os.path.join(LOGD, "urban_board_svg_%s.txt" % time.strftime("%Y%m%d_%H%M%S"))
    open(lf, "w", encoding="utf-8").write("\n".join(LOG))
    print("log: " + lf)
