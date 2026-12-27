# -*- coding: utf-8 -*-
"""Bergama part B URBAN DESIGN boards B1 + B2 from Aras's masterplan SVG, v1.16 (13 Dec 2026). Runs OUTSIDE Archicad/Rhino.

NEW IN v1.16 (Aras 13 Dec 17:13 UTC "change all the board color like the newest critics I gave" = 9-colour palette,
pen table v6, palette_final_2026-12-13/PEN_TABLE_v6.md): node boxes + names C8A7A1 (titles), section lines 4D4D4D,
text 4D4D4D; thin, light, nothing bold. Else = v1.15.

NEW IN v1.15 (Aras 13 Dec 15:48 UTC "perfect change our colour palette to this", moodboard palette
palette_final_2026-12-13/PALETTE_FINAL.md): node boxes + names and titles 856259, section lines + labels 383A3E. Else = v1.14.

NEW IN v1.14 (Aras 13 Dec 15:20 UTC "make sure we are sticking to our colour palette ... the final version has sent to
you today"): the board's own colours from his final palette (refs/palette_aras_2026-12-13.jpg): node boxes + names and
titles 7F484D (his title colour), section lines + labels Chambourd 53464F. Lines = v1.13. Else = v1.13.

NEW IN v1.13 (Aras 13 Dec 09:27 UTC "5 again not parapendecular to design", his lines on the v22 check): N5-B along
the N5 buildings' long axis (143.6 deg, measured on the masterplan footprints), N5-A square to it, middles from his
strokes, both 98 m (section_lines v23). Else = v1.12.

v1.12 (Aras 13 Dec 09:25 UTC "each node insisde should be habe same lenght section in both side"): N4-B and N5-B
set to their across cut length (N4 125 m, N5 98 m; across defines the length, his 04:22 rule), same middles
(section_lines v22). Else = v1.11.

v1.11 (Aras 13 Dec 09:23 UTC "4-5 sized are revied of cuts", his lines on the v20 checks): N4, N5 cuts
shortened to his drawn lengths (N4-A 125, N4-B 128, N5-A 98, N5-B 137 m), middles from his strokes, pairs squared
(section_lines v21). Else = v1.10.

v1.10 (Aras 13 Dec 09:19 UTC, his lines drawn on the v19 check pictures): N2, N4, N5 sections = his strokes
(middles + directions read off the pictures, hooks = facing), lengths kept (N2 150 m, N4/N5 230 m); N4/N5 pairs squared
(his strokes 84 / 86 deg apart, error split); N2 kept as he drew it (61 deg apart, along line follows the bend).
N1, N3, N6 = v1.9 (section_lines v20). Else = v1.9.

v1.9 (Aras 13 Dec 09:13 UTC, crosses on N2-N5: "All the section cut ahould be parapendecular to eachother
edge of canal in near"): N2-N5 A square to the canal, B along it, turned about their own middles; canal direction =
fit of the water-picture edge (ana_su) within 60 m of each A/B crossing: N2 100.6, N3 127.4, N4 138.5, N5 132.0 deg
(section_lines v19). N1, N6 kept (set by their buildings, 94 / 107 m from the water). Else = v1.8.

v1.8 (Aras 13 Dec 08:51 UTC, his marked line: "Slide it like this"): N1-B slid 11.1 m parallel onto his line,
west of the N1 buildings (section_lines v18). Else = v1.7.

NEW IN v1.7 (Aras 13 Dec 08:47 UTC: "N1 b is not parallel to building its angled and n6 b also needs to go through the
building"): section_lines v17. N1-B parallel to the N1 buildings (130.3 deg) through the strip where both footprints
overlap; N6-B moved 10.5 m onto the middle of the N6 building's long leg. Else = v1.6.

NEW IN v1.6 (Aras 13 Dec 08:42 UTC: "N1 in section should cut though for both and bigger one, n6 secitons should be
perpendicular to aras building now they are with an angled"): section_lines v16. N1-B through the middles of both N1
buildings (masterplan footprints 819 m2 and 232 m2, read from the v1.5 board), N1-A (his direction) through the
bigger one. N6-A / N6-B square to the N6 building (rot 310.09 deg, master_links) through the middle of its masterplan
footprint (66.9 x 38.1 m along / across that axis). All 230 m; LOOK kept on the same side, square to the line.
Else = v1.5.

NEW IN v1.5 (Aras 13 Dec 04:42 UTC: "We dont need scale bar since they are all scaled as main scale drawing like 1/1000
and 1/500 ... add these description below the drawings too and section cut names"): no scale bars; a caption under
every drawing: B1 "MASTER PLAN  1:1000", B2 "N? <name>  PLAN  1:500", "SECTION N?-A  1:500" / "SECTION N?-B
1:500" under each section box, "N? EYE LEVEL VIEW" / "N? AERIAL VIEW" under the 3D boxes. Else = v1.4.

NEW IN v1.4 (Aras 13 Dec 04:34 UTC card: "Only N2 and N3 shorter"): N2 and N3 sections 150 m, the other eight stay
230 m (section_lines v15). Else = v1.3.

NEW IN v1.3 (Aras 13 Dec 04:33 UTC: "Seciton cuts in nod 2-3 is too long also masterplan is not fitted inside of board
frame in left side some part of the master plan cutted of"): all 12 sections 150 m (N2 and N3 centres are 191 m apart;
his shortest across line, N3, is 152 m), same middles and directions (section_lines v14); B1 starts at his
artboard's left edge, legend column 190 mm (title on two lines, scale bar 0-100 m). Else = v1.2.

NEW IN v1.2 (Aras 13 Dec 04:21-04:22 UTC, red section lines with facing hooks drawn on msterp.pdf: "how section needs
to be taken with its facing direction", "The lenght of the sections that are parallel to river should be ... match
the lenghts of the sections that are perpendecular to river", "make the lenghts at the lenght of the longest section
that is perpendecular to river", "all sections should be in the same lenght"): section_lines v13 = his 12 red lines
(screenshot registered on 5 building blobs, residuals under 2 m), each kept on its own middle and direction, all set
to 230 m (his longest across-river line N6 measures 234.6 m; 230 m = one 460 mm B2 column at 1:500, rounded down
so the six columns fit 285 cm); A = across the river, B = along it. LOOK = his facing direction (hooks read by eye):
drawn as arrows at both ends. B1 window kept inside his artboard. Else = v1.1.

NEW IN v1.1 (Aras 13 Dec 04:17 UTC, his marks on msterp.pdf: "You can do the fixing in the boxes for the same
relative size, but these are the locations that it needs to be taken from"): node box centres = the middles of his
six hand-drawn boxes (phone screenshot registered to the v1 preview on 5 building/heritage blobs, residuals under
3 preview px = 13 m); every box the same size, 230 x 100 m (B2 columns 460 mm fill the board); no slides.
Section lines that no longer crossed their box (N3-A, N3-B, N6-A) moved parallel so their middle is the box centre
(section_lines v12; v11 kept in kit/Data/section_lines.json "lines_v11"). Else = v1.

Aras 13 Dec 04:04 UTC (card): "Build the board's masterplan from your masterplan SVG instead of Archicad plan views?"
-> "Yes, from the SVG". 04:02 UTC: "first in board put plans and masterplan ... then you can get sections ... do
postproduction on it then place in board them too" = this script places the plans now; section and 3D boxes stay empty.
Board sizes: his sheet ARCH4410_Panel_Review_III_Pafta_Duzen.pdf: "B1 • MASTER PLAN / 1:1000 285 × 59 cm",
"B2 • SIX NODES / 1:500 285 × 59 cm", "Each: 285 × 59 cm • lower board directly below upper",
"6 framed nodes (N1–N6) + 12 section LOCATIONS", "6 plans + 12 DRAWN cross-sections + perspectives".

  py -3 bergama_urban_board_svg_v1.py [--svg PATH]
1. prints the masterplan SVG ONCE to a vector PDF with Edge/Chrome (same method as MasterPrint v1.1; cached, reprinted
   only when the SVG changes): cached/bergama_urban_board/master_print.pdf
2. builds output/urban_board/URB_B1_B2.pdf (page 1 = B1, page 2 = B2, 2850 x 590 mm each), URB_B1_over_B2.pdf
   (one 2850 x 1180 mm page, B2 under B1) and URB_preview.png (15 dpi, for checking only).
SVG default: Data/assets/plan/B19_setB_layers130svg.svg (the file he pointed at 13 Dec 03:51), else any
B19_setB_layers130svg.svg under Downloads, else MasterplanBase v1.25's B19_setB_layers123-son.svg (same vectors within
1e-4 units, + 6 pictures). SVG -> survey matrix read live from cached/bergama_masterplanbase/masterplan.json.
The drawing keeps his orientation (SVG x axis = -49.9 deg in survey, river N1 left); node boxes are square to it.
Log: logs/urban_board_svg_<time>.txt
"""
import os, re, sys, json, time, glob, base64, shutil, subprocess, math

VERSION = "v1.19"  # v1.19 (14 Dec, v1.18 run 08:55: N1-A / N3-A / N4-A were shrunk to 1:2850-1:3650; their ground falls ~44 / ~32 / ~34 m along the cut, more than an 80 mm box holds at 1:500): EVERY section at true 1:500, never scaled: a section taller than its box is shown through a box-high window whose bottom is 2 m under its lowest ground (all the sky the box allows above), FLAG when less than 10 m is left over the highest ground; B2 rows moved: plan row 17 mm up into the empty top band, the view row 18 mm lower, section A row 115 mm (57.5 m), B row 80 mm; v1.18 = v1.18 (Aras 14 Dec 04:24-04:25 UTC, submission day: "for node 1-5-6 we will use the sections we have already", "create pdf board in that sense"): the B2 boxes are FILLED: the 12 post-produced node sections from output\\urban_board\\sections_post\\<cut>.pdf (post v1.4: N2-N4 black silhouettes, N1 / N5 / N6 the full-colour personal buildings; --sec-dir changes the folder) at true 1:500 where they fit the 80 mm box (else the band around the ground at 1:500, else scaled to fit with the real scale in the caption, FLAG), and the ONE node view per node (output\\urban_board\\views\\N?_v2.png, --views-dir) fitted whole in the view row, caption "VIEW FROM THE RIVER"; v1.17 = v1.17 (Aras 14 Dec 03:53 UTC "node photos zoomed in from masterplan, 1:500"): each B2 node close-up also written alone, clean (his masterplan only, no frame, cut lines or names): output\\urban_board\\node_plans_1to500\\N?_plan_1to500.pdf + .png (300 dpi); v1.16
ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
CDIR = os.path.join(ROOT, "cached", "bergama_urban_board")
OUT = os.path.join(ROOT, *(("Assets",) if os.path.isdir(os.path.join(ROOT, "Assets", "output", "urban_board")) else ()), "output", "urban_board")
LOGD = os.path.join(ROOT, "logs")
SEC_DIR = sys.argv[sys.argv.index("--sec-dir") + 1] if "--sec-dir" in sys.argv else os.path.join(ROOT, *(("Assets",) if os.path.isdir(os.path.join(ROOT, "Assets", "output", "urban_board")) else ()), "output", "urban_board", "sections_post")
VIEW_DIR = sys.argv[sys.argv.index("--views-dir") + 1] if "--views-dir" in sys.argv else os.path.join(ROOT, *(("Assets",) if os.path.isdir(os.path.join(ROOT, "Assets", "output", "urban_board")) else ()), "output", "urban_board", "views")
BROWSERS = (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe") + tuple(sorted(
    glob.glob(r"C:\Program Files (x86)\Microsoft\EdgeCore\*\msedge.exe"), reverse=True)) + tuple(
    glob.glob(os.path.join(os.environ.get("LOCALAPPDATA", ""), "Google", "Chrome", "Application", "chrome.exe"))) + tuple(
    p for p in (shutil.which("msedge"), shutil.which("chrome")) if p)
TIMEOUT_S = 3600
MATRIX0 = [0.294267, -0.34952, -0.34952, -0.294267, 29777.8778, 32932.2147]   # MasterplanBase v1.25 fit (fallback, FLAG)
VB0 = (7228.3823513, 1444.835346)                                               # the viewBox that matrix belongs to

SHEET = (2850.0, 590.0)                 # mm
RED = (0xC8 / 255.0, 0xA7 / 255.0, 0xA1 / 255.0)   # C8A7A1 node boxes + names (titles, palette v6 17:13)
OLV = (0x4D / 255.0, 0x4D / 255.0, 0x4D / 255.0)   # 4D4D4D thin grey: section locations
DK = (0x4D / 255.0, 0x4D / 255.0, 0x4D / 255.0)    # 4D4D4D text
# survey m; kit/Data/section_lines.json v23 (N5 square to its buildings 09:27 UTC); v22 (N4, N5 both cuts one length 09:25 UTC); v21 (N4, N5 his lengths 09:23 UTC); v20 (N2, N4, N5 his drawn lines 09:19 UTC); v19 (N2-N5 square to the canal 09:13 UTC); v18 (N1-B slid 08:51 UTC); v17 (N1-B, N6-B 08:47 UTC); v16 (N1, N6 re-cut 08:42 UTC); v15 (v13 middles + directions; N2, N3 150 m, others 230 m; A across, B along)
LINES = {"N1-A": [[29852.74, 32684.36], [29669.4, 32545.5]],
         "N1-B": [[29838.21, 32551.82], [29689.44, 32727.23]],
         "N2-A": [[29765.41, 32264.21], [29879.12, 32362.04]],
         "N2-B": [[29919.23, 32260.92], [29778.52, 32312.9]],
         "N3-A": [[30038.16, 32285.21], [29919.02, 32194.08]],
         "N3-B": [[30054.54, 32178.91], [29963.42, 32298.05]],
         "N4-A": [[30227.68, 31796.93], [30315.03, 31886.34]],
         "N4-B": [[30173.3, 31913.74], [30262.71, 31826.38]],
         "N5-A": [[30522.36, 31354.58], [30580.52, 31433.46]],
         "N5-B": [[30524.92, 31441.65], [30603.79, 31383.5]],
         "N6-A": [[31177.45, 30803.22], [31353.41, 30951.33]],
         "N6-B": [[31199.43, 30972.03], [31347.54, 30796.08]]}
# unit vector (survey) each section looks toward, from his hooks
LOOK = {"N1-A": [0.6038, -0.7972],
        "N1-B": [-0.7627, -0.6468],
        "N2-A": [0.6522, -0.7581],
        "N2-B": [-0.3465, -0.938],
        "N3-A": [0.6075, -0.7943],
        "N3-B": [-0.7943, -0.6075],
        "N4-A": [-0.7152, 0.6989],
        "N4-B": [0.6989, 0.7152],
        "N5-A": [0.8049, -0.5934],
        "N5-B": [0.5934, 0.8049],
        "N6-A": [-0.644, 0.765],
        "N6-B": [-0.765, -0.644]}
# k, name, box centre (survey m) = middle of Aras's hand-drawn box (13 Dec 04:17 UTC), box width along the river (m), slide (m)
NODES = [("N1", u"Neighbourhoods (Upper + Lower)", (29765.68, 32609.39), 230.0, 0.0),
         ("N2", u"Cultural Heritage", (29837.03, 32320.73), 230.0, 0.0),
         ("N3", u"Bazaar", (29996.78, 32215.35), 230.0, 0.0),
         ("N4", u"Archaeological Site", (30215.83, 31892.75), 230.0, 0.0),
         ("N5", u"Settled Housing", (30541.72, 31403.05), 230.0, 0.0),
         ("N6", u"Industrial Area", (31244.93, 30881.12), 230.0, 0.0)]
NODE_D = 100.0          # m, box depth across the river
SEC_HW = 4.0            # m, half width of a section location box
M1, LEG = 12.0, 190.0   # B1 margin; legend column on the right, mm
M2, G2 = 20.0, 10.0     # B2 margin / gutter, mm
B2_ROWS = {"name": 552.0, "plan": (345.0, 545.0), "secA": (220.0, 335.0), "secB": (130.0, 210.0), "shot": (20.0, 120.0)}  # v1.19  # mm from the bottom
PT = 72.0 / 25.4
LOG = []


def log(s):
    LOG.append(s)
    print(s, flush=True)


def find_svg():
    if "--svg" in sys.argv:
        return sys.argv[sys.argv.index("--svg") + 1]
    p = os.path.join(ROOT, "Assets", "plan_sources", "plan", "B19_setB_layers130svg.svg")
    if os.path.isfile(p):
        return p
    dl = os.path.dirname(ROOT)
    for d, _, fs in os.walk(dl):
        if "B19_setB_layers130svg.svg" in fs:
            return os.path.join(d, "B19_setB_layers130svg.svg")
    p = os.path.join(ROOT, "Assets", "plan_sources", "plan", "B19_setB_layers123-son.svg")
    if os.path.isfile(p):
        log("FLAG layers130svg not found on this PC: using MasterplanBase's B19_setB_layers123-son.svg (same vectors)")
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
        subprocess.run([exe, "--headless", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
                        "--print-to-pdf=" + pdf, "file:///" + html.replace("\\", "/")], capture_output=True, timeout=TIMEOUT_S)
    except subprocess.TimeoutExpired:
        raise SystemExit("STOP: the browser did not finish in %d min" % (TIMEOUT_S // 60))
    if not os.path.isfile(pdf) or os.path.getsize(pdf) < 1000:
        raise SystemExit("STOP: the browser wrote no PDF")
    json.dump({"stamp": stamp, "viewbox": vb}, open(stp, "w"))
    log("masterplan PDF %.1f MB in %.0f s" % (os.path.getsize(pdf) / 1e6, time.time() - t0))
    return pdf, vb


def read_matrix(vb):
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
    log("Bergama urban board from SVG %s  %s" % (VERSION, time.strftime("%Y-%m-%d %H:%M")))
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
    log("scale: 1 SVG unit = %.4f m; river axis on the sheet = SVG x (%.1f deg in survey)" % (u, math.degrees(math.atan2(b, a))))

    def s2v(p):                                                # survey m -> SVG units
        x, y = p[0] - e, p[1] - f
        return ((d * x - c * y) / det, (-b * x + a * y) / det)
    src = fitz.open(pdf)
    sp = src[0].rect
    kx, ky = sp.width / vb[2], sp.height / vb[3]               # SVG unit -> source PDF pt
    log("source page %.1f x %.1f pt (SVG %.1f x %.1f units)" % (sp.width, sp.height, vb[2], vb[3]))
    ex_ = (1.0 / u, 0.0)                                       # along the river: SVG +x; across: SVG y
    nodes = []
    for k, nm, cc, w, sh in NODES:
        cv = s2v(cc)
        nodes.append({"k": k, "name": nm, "c": (cv[0] + sh / u, cv[1]), "hw": w / 2.0 / u, "hd": NODE_D / 2.0 / u, "w": w})
    lines = dict((k, [s2v(p) for p in l]) for k, l in LINES.items())

    def ring_sec(pa, pb):
        dx, dy = pb[0] - pa[0], pb[1] - pa[1]
        ln = math.hypot(dx, dy)
        nx, ny = -dy / ln * SEC_HW / u, dx / ln * SEC_HW / u
        return [(pa[0] + nx, pa[1] + ny), (pb[0] + nx, pb[1] + ny), (pb[0] - nx, pb[1] - ny), (pa[0] - nx, pa[1] - ny)]

    def txt(pg, x, y, s, h, col=DK, bold=False):               # x, y mm from top-left; h = cap height mm
        pg.insert_text(fitz.Point(x * PT, y * PT), s, fontsize=h * PT * 1.4, fontname="hebo" if bold else "helv", color=col)

    def poly(pg, pts, col, wmm, close=True, fill=None):
        pts = [fitz.Point(x * PT, y * PT) for x, y in pts]
        if close:
            pts.append(pts[0])
        pg.draw_polyline(pts, color=col, width=wmm * PT, fill=fill, closePath=False)

    def scalebar(pg, x0, y0, scale, step, n_):
        seg = step * 1000.0 / scale
        for i in range(n_):
            poly(pg, [(x0 + i * seg, y0), (x0 + (i + 1) * seg, y0), (x0 + (i + 1) * seg, y0 - 2), (x0 + i * seg, y0 - 2)],
                 DK, 0.18, fill=DK if i % 2 == 0 else None)
        for i in range(n_ + 1):
            txt(pg, x0 + i * seg - 1, y0 - 4, "%d" % (i * step), 2.5)
        txt(pg, x0 + n_ * seg + 4, y0, "m   1:%d" % scale, 2.5)

    def north(pg, cx, cy, r):
        nv = s2v((e, f + 1.0))
        o = s2v((e, f))
        nd = (nv[0] - o[0], nv[1] - o[1])
        ln = math.hypot(*nd)
        nd = (nd[0] / ln, nd[1] / ln)                          # survey north on the sheet (y down)
        tip, tail = (cx + nd[0] * r, cy + nd[1] * r), (cx - nd[0] * r, cy - nd[1] * r)
        sd = (-nd[1] * r * 0.35, nd[0] * r * 0.35)
        poly(pg, [tip, (tail[0] + sd[0], tail[1] + sd[1]), (cx, cy), (tail[0] - sd[0], tail[1] - sd[1])], DK, 0.25, fill=DK)
        txt(pg, tip[0] + nd[0] * 5 - 1.5, tip[1] + nd[1] * 5 + 1.5, "N", 4.0, bold=True)

    def look_arrows(pg, f, k, lm):
        """section marker: at both ends of line k a tick of lm mm toward LOOK[k] with an arrow head"""
        lk = LOOK.get(k)
        if not lk:
            return
        o, q = f(s2v(LINES[k][0])), f(s2v((LINES[k][0][0] + lk[0], LINES[k][0][1] + lk[1])))
        dx, dy = q[0] - o[0], q[1] - o[1]
        ln = math.hypot(dx, dy)
        dx, dy = dx / ln, dy / ln
        for end in LINES[k]:
            p = f(s2v(end))
            t = (p[0] + dx * lm, p[1] + dy * lm)
            poly(pg, [p, t], OLV, 0.35, close=False)
            hw_ = lm * 0.3
            poly(pg, [(t[0] + dx * hw_ * 1.4, t[1] + dy * hw_ * 1.4), (t[0] - dy * hw_, t[1] + dx * hw_),
                      (t[0] + dy * hw_, t[1] - dx * hw_)], OLV, 0.1, fill=OLV)

    def place(pg, scale, cv, L, T, R, B):
        """his masterplan at 1:scale, SVG point cv in the middle of box L, T, R, B (mm from top-left); returns svg->mm"""
        mmu = u * 1000.0 / scale                               # mm per SVG unit
        hw, hh = (R - L) / 2.0 / mmu, (B - T) / 2.0 / mmu
        cv = (min(max(cv[0], hw), vb[2] - hw) if 2 * hw <= vb[2] else cv[0],
              min(max(cv[1], hh), vb[3] - hh) if 2 * hh <= vb[3] else cv[1])     # v1.2: stay on his artboard
        x0, y0 = cv[0] - hw, cv[1] - hh
        clip = fitz.Rect(x0 * kx, y0 * ky, (cv[0] + hw) * kx, (cv[1] + hh) * ky)
        if x0 < 0 or y0 < 0 or cv[0] + hw > vb[2] or cv[1] + hh > vb[3]:
            log("FLAG a 1:%d window runs past his artboard (white there)" % scale)
            clip = clip & sp
            L2 = L + (clip.x0 / kx - x0) * mmu
            T2 = T + (clip.y0 / ky - y0) * mmu
            R2 = L2 + clip.width / kx * mmu
            B2_ = T2 + clip.height / ky * mmu
        else:
            L2, T2, R2, B2_ = L, T, R, B
        pg.show_pdf_page(fitz.Rect(L2 * PT, T2 * PT, R2 * PT, B2_ * PT), src, 0, clip=clip, keep_proportion=False)
        return lambda p: (L + (p[0] - x0) * mmu, T + (p[1] - y0) * mmu)

    def clip_seg(p, q, L, T, R, B):
        t0, t1 = 0.0, 1.0
        dx, dy = q[0] - p[0], q[1] - p[1]
        for pp, qq in ((-dx, p[0] - L), (dx, R - p[0]), (-dy, p[1] - T), (dy, B - p[1])):
            if pp == 0:
                if qq < 0:
                    return None
                continue
            r = qq / pp
            if pp < 0:
                t0 = max(t0, r)
            else:
                t1 = min(t1, r)
        if t0 > t1:
            return None
        return (p[0] + t0 * dx, p[1] + t0 * dy), (p[0] + t1 * dx, p[1] + t1 * dy)

    doc = fitz.open()
    # ---------------- B1 master plan 1:1000 ----------------
    p1 = doc.new_page(width=SHEET[0] * PT, height=SHEET[1] * PT)
    L, T, R, B = M1, M1, SHEET[0] - M1 - LEG, SHEET[1] - M1 - 12.0     # v1.5: caption row under the plan
    pts = [q for l in lines.values() for q in l] + [(n["c"][0] + sx * n["hw"], n["c"][1] + sy * n["hd"]) for n in nodes
                                                     for sx in (-1, 1) for sy in (-1, 1)]
    bx0, bx1 = min(q[0] for q in pts), max(q[0] for q in pts)
    by0, by1 = min(q[1] for q in pts), max(q[1] for q in pts)
    log("nodes + section lines: %.0f x %.0f m = %.0f x %.0f mm at 1:1000 (window %.0f x %.0f mm)"
        % ((bx1 - bx0) * u, (by1 - by0) * u, (bx1 - bx0) * u, (by1 - by0) * u, R - L, B - T))
    if (bx1 - bx0) * u > R - L or (by1 - by0) * u > B - T:
        log("FLAG the nodes and sections do not fit the B1 window at 1:1000")
    hw1 = (R - L) / 2.0 / u                                    # half window, SVG units at 1:1000
    cx1 = hw1 if bx1 <= 2 * hw1 else (bx0 + bx1) / 2.0         # v1.3: start at his artboard's left edge
    m1 = place(p1, 1000, (cx1, (by0 + by1) / 2.0), L, T, R, B)
    for n in nodes:
        cx, cy = n["c"]
        rg = [m1((cx + sx * n["hw"], cy + sy * n["hd"])) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        poly(p1, rg, RED, 0.7)
        txt(p1, rg[0][0] + 2, rg[0][1] + 9, n["k"], 7.0, RED, True)
    for k, (pa, pb) in sorted(lines.items()):
        poly(p1, [m1(q) for q in ring_sec(pa, pb)], OLV, 0.35)
        q = m1(pb)
        txt(p1, q[0] + 2, q[1] + 1.5, k, 3.5, OLV)
        look_arrows(p1, m1, k, 8.0)
    lx = SHEET[0] - M1 - LEG + 15
    txt(p1, lx, 40, u"B1  \u2022  MASTER PLAN", 9.0, bold=True)
    txt(p1, lx, 55, u"1:1000", 9.0, bold=True)
    txt(p1, lx, 66, u"Bergama, Selinos riverfront", 3.5)
    txt(p1, lx, 90, u"LEGEND", 4.5, bold=True)
    poly(p1, [(lx, 100), (lx + 20, 100), (lx + 20, 110), (lx, 110)], RED, 0.7)
    txt(p1, lx + 26, 108, u"node N1-N6 = B2 close-up 1:500", 3.5)
    poly(p1, [(lx, 122), (lx + 20, 122), (lx + 20, 126), (lx, 126)], OLV, 0.35)
    txt(p1, lx + 26, 126, u"section location N?-A / N?-B (drawn on B2)", 3.5)
    for i, n in enumerate(nodes):
        txt(p1, lx, 150 + 8 * i, u"%s  %s" % (n["k"], n["name"]), 3.0)
    txt(p1, M1, SHEET[1] - M1 - 2.0, u"MASTER PLAN  1:1000", 5.0, DK, True)     # v1.5 caption, no scale bar
    north(p1, lx + 150, 240, 14.0)
    log("B1: %d node boxes, %d section location boxes" % (len(nodes), len(lines)))

    def put_section(pg, k, L, R, T, B):
        """v1.18: <SEC_DIR>/<k>.pdf into the box L..R x T..B (mm from top-left). Always true 1:500 (v1.19): whole when it fits,
        else a box-high window down to 2 m under the lowest ground (post json). Returns the scale used (500 = true) or None when there is no PDF."""
        fp = os.path.join(SEC_DIR, k + ".pdf")
        if not os.path.exists(fp):
            log("FLAG section %s missing: %s" % (k, fp))
            return None
        src_ = fitz.open(fp)
        r = src_[0].rect
        wmm, hmm = r.width / PT, r.height / PT
        bw, bh = R - L, B - T
        clip = fitz.Rect(r)
        scale = 500
        if hmm > bh:                                              # v1.19: a box-high window at 1:500, never scaled
            gt = None
            for jf in sorted(glob.glob(os.path.join(SEC_DIR, "post_v*.json"))):
                try:
                    gt = json.load(open(jf, encoding="utf-8"))["cuts"][k]["ground_top_m_from_frame_top"]
                except Exception:
                    pass
            if gt:
                bot_m = min(hmm / 2.0, max(gt) + 2.0)
                top_m = max(0.0, bot_m - bh / 2.0)
                bot_m = top_m + bh / 2.0
                head = min(gt) - top_m
                if head < 10.0:
                    log("FLAG section %s: ground falls %.1f m along the cut; only %.1f m left over the highest ground (roofs / tree tops there may be cut)" % (k, max(gt) - min(gt), head))
            else:
                top_m = max(0.0, (hmm / 2.0 - bh / 2.0) / 2.0)
                bot_m = top_m + bh / 2.0
                log("FLAG section %s: no ground data in post json: middle %.0f m of the drawing shown" % (k, bh / 2.0))
            clip = fitz.Rect(0, top_m * 2.0 * PT, r.width, bot_m * 2.0 * PT)
            hmm = (bot_m - top_m) * 2.0
        f_ = 500.0 / scale
        w_, h_ = min(wmm * f_, bw), min(hmm * f_, bh)
        x_ = L + (bw - w_) / 2.0
        y_ = B - h_
        pg.show_pdf_page(fitz.Rect(x_ * PT, y_ * PT, (x_ + w_) * PT, (y_ + h_) * PT), src_, 0, clip=clip, keep_proportion=True)
        log("section %s: %.0f x %.0f mm at 1:%d in its box" % (k, w_, h_, scale))
        return scale

    # ---------------- B2 six nodes 1:500 ----------------
    p2 = doc.new_page(width=SHEET[0] * PT, height=SHEET[1] * PT)
    H = SHEET[1]
    txt(p2, M2, M2 + 12, u"B2  \u2022  SIX NODES  /  1:500", 9.0, bold=True)
    x = M2
    for n in nodes:
        cw = n["w"] * 1000.0 / 500.0
        L, R = x, x + cw
        T, B = H - B2_ROWS["plan"][1], H - B2_ROWS["plan"][0]
        m2 = place(p2, 500, n["c"], L, T, R, B)
        nd = os.path.join(OUT, "node_plans_1to500")              # v1.17: the clean close-up alone, true 1:500
        os.makedirs(nd, exist_ok=True)
        one_n = fitz.open()
        pn = one_n.new_page(width=(R - L) * PT, height=(B - T) * PT)
        place(pn, 500, n["c"], 0, 0, R - L, B - T)
        one_n.save(os.path.join(nd, "%s_plan_1to500.pdf" % n["k"]), garbage=3, deflate=True)
        pn.get_pixmap(dpi=300).save(os.path.join(nd, "%s_plan_1to500.png" % n["k"]))
        one_n.close()
        log("%s: clean plan close-up 1:500, %.0f x %.0f mm -> node_plans_1to500" % (n["k"], R - L, B - T))
        poly(p2, [(L, T), (R, T), (R, B), (L, B)], RED, 0.7)
        for k in (n["k"] + "-A", n["k"] + "-B"):
            pa, pb = lines[k]
            cl = clip_seg(m2(pa), m2(pb), L, T, R, B)
            if cl:
                poly(p2, list(cl), OLV, 0.5, close=False)
                txt(p2, cl[1][0] + 1.5, cl[1][1] - 1, k, 3.0, OLV)
                look_arrows(p2, lambda p: (min(max(m2(p)[0], L), R), min(max(m2(p)[1], T), B)), k, 6.0)
            else:
                log("FLAG %s does not cross the %s close-up" % (k, n["k"]))
        txt(p2, L, H - B2_ROWS["name"], u"%s  %s" % (n["k"], n["name"]), 5.0, RED, True)
        txt(p2, L, B + 6.0, u"%s  %s  PLAN  1:500" % (n["k"], n["name"].upper()), 3.5, DK, True)
        for row, k in (("secA", n["k"] + "-A"), ("secB", n["k"] + "-B")):
            b0, b1 = B2_ROWS[row]
            sc = put_section(p2, k, L, R, H - b1, H - b0)          # v1.18: the post-produced section in the box
            if not sc:
                poly(p2, [(L, H - b1), (R, H - b1), (R, H - b0), (L, H - b0)], OLV, 0.35)
            txt(p2, L, H - b0 + 6.0, u"SECTION %s  1:%d" % (k, sc or 500), 3.5, DK, True)
        s0, s1 = B2_ROWS["shot"]
        vw = os.path.join(VIEW_DIR, "%s_v2.png" % n["k"])          # v1.18: one view per node (Aras 13 Dec 10:07 UTC)
        if os.path.exists(vw):
            from PIL import Image as _Im
            iw, ih = _Im.open(vw).size
            bw, bh = cw, s1 - s0
            k_ = min(bw / float(iw), bh / float(ih))
            w_, h_ = iw * k_, ih * k_
            x_ = L + (bw - w_) / 2.0
            p2.insert_image(fitz.Rect(x_ * PT, (H - s1) * PT, (x_ + w_) * PT, (H - s1 + h_) * PT), filename=vw)
            txt(p2, x_, H - s1 + h_ + 6.0, u"%s  VIEW FROM THE RIVER" % n["k"], 3.5, DK, True)
            log("%s view: %s, %.0f x %.0f mm" % (n["k"], os.path.basename(vw), w_, h_))
        else:
            log("FLAG %s view missing: %s" % (n["k"], vw))
            poly(p2, [(L, H - s1), (R, H - s1), (R, H - s0), (L, H - s0)], DK, 0.18)
        x = R + G2
    if x - G2 > SHEET[0] - M2 + 0.5:
        log("FLAG B2 columns run %.0f mm past the right margin" % (x - G2 - SHEET[0] + M2))
    north(p2, SHEET[0] - M2 - 10, M2 + 4, 8.0)
    log("B2: 6 plan close-ups, 12 sections, 6 views")

    f12 = os.path.join(OUT, "URB_B1_B2.pdf")
    doc.save(f12, garbage=3, deflate=True)
    doc.close()
    d2 = fitz.open(f12)
    one = fitz.open()
    pg = one.new_page(width=SHEET[0] * PT, height=2 * SHEET[1] * PT)
    pg.show_pdf_page(fitz.Rect(0, 0, SHEET[0] * PT, SHEET[1] * PT), d2, 0)
    pg.show_pdf_page(fitz.Rect(0, SHEET[1] * PT, SHEET[0] * PT, 2 * SHEET[1] * PT), d2, 1)
    f2 = os.path.join(OUT, "URB_B1_over_B2.pdf")
    one.save(f2, garbage=3, deflate=True)
    pg.get_pixmap(dpi=15).save(os.path.join(OUT, "URB_preview.png"))
    pg.get_pixmap(dpi=40).pil_save(os.path.join(OUT, "URB_B1_over_B2_preview40.jpg"), quality=80)   # v1.18: to send in chat
    log("wrote %s (%.1f MB), %s (%.1f MB), URB_preview.png" % (f12, os.path.getsize(f12) / 1e6, f2, os.path.getsize(f2) / 1e6))
    return "done"


if __name__ == "__main__":
    try:
        r = main()
    except SystemExit as ex:
        r = str(ex)
        log(r)
    lf = os.path.join(LOGD, "urban_board_svg_%s.txt" % time.strftime("%Y%m%d_%H%M%S"))
    os.makedirs(LOGD, exist_ok=True)
    open(lf, "w", encoding="utf-8").write("\n".join(LOG))
    print("log: " + lf)
