"""Ancient remains on masterplan 125, seen from above (A1 sheet + Illustrator overlay).
Input folder (arg 1): data/ with base_west_200dpi.jpg, base_whole_110dpi.jpg, protected_areas_kaya2014_fitted.json
and gis/ = the unpacked Part_2_GIS_Data of "Pergamon Digital Map 2 (2025)", DAI, CC BY 4.0.
Output folder (arg 2). Needs shapely, pyproj, pillow, numpy; the PDF step needs node + playwright.
Solid line = verified edge, dashed = extended or reconstructed (the map's own two line classes)."""
import base64, glob, io, json, math, os, sqlite3, subprocess, sys
import numpy as np, pyproj, shapely
from PIL import Image, ImageDraw, ImageFont
IN, OUT = sys.argv[1], sys.argv[2]
RED, REDL, BLK, GRY, WAT = "#E4877A", "#B8483A", "#171614", "#7B7C79", "#838E91"
ZC = {"1": "#5C7A86", "u3": "#A2B6B5", "3": "#89986A", "2": "#C69666"}
# ---------- places: UTM 35N -> TM27 -> survey -> sheet units of masterplan 125
GEO = dict(s=1.0001121171177874, th=-0.0015904735313230483, tx=-492593.7399912414, ty=-4299748.4497664515)
a, b, e0, f0 = 0.294267, -0.349519, 29777.7454, 32934.0166
c, d = b, -a
M = 0.4569  # metres per sheet unit
TR = pyproj.Transformer.from_crs(32635, "+proj=tmerc +lon_0=27 +k=1 +x_0=500000 +ellps=GRS80 +units=m", always_xy=True)


def to_survey(P):
    x, y = TR.transform(P[:, 0], P[:, 1])
    co, si = math.cos(GEO["th"]), math.sin(GEO["th"])
    return np.c_[GEO["s"] * (co * x - si * y) + GEO["tx"], GEO["s"] * (si * x + co * y) + GEO["ty"]]


def survey_to_sheet(S):
    p, q = S[:, 0] - e0, S[:, 1] - f0
    D = a * d - b * c
    return np.c_[(d * p - c * q) / D, (-b * p + a * q) / D]


def sheet_to_survey(S):
    return np.c_[a * S[:, 0] + c * S[:, 1] + e0, b * S[:, 0] + d * S[:, 1] + f0]


def load(tag):
    f = glob.glob(os.path.join(IN, "gis", "**", "*%s*.gpkg" % tag), recursive=True)[0]
    con = sqlite3.connect(f)
    t = con.execute("select table_name from gpkg_contents where srs_id=32635").fetchone()[0]
    out = []
    for g, l in con.execute(f'select geom, layer from "{t}"'):
        n = [0, 32, 48, 48, 64][(g[3] >> 1) & 7]
        s = shapely.from_wkb(bytes(g[8 + n:]), on_invalid="ignore")
        if s is not None and not s.is_empty:
            out.append((l.replace("pergamon_map_v2_", ""), shapely.transform(shapely.force_2d(s), to_survey)))
    return out


LINES, POLYS = load("04_lines"), load("05_polygons")
# ---------- Kizil Avlu: the standing building strong, the old courtyard west of it only a thin pale outline
KO, KA, KB = np.array([30232.1315, 31962.5465]), np.array([.94321936, -.3321705]), np.array([-.3321705, -.94321936])  # surveyed middle of the towers, axis east, south


def ka(g):
    return shapely.transform(g, lambda P: KO + P[:, :1] * KA + P[:, 1:] * KB)


COURT, INNER, KAREA = ka(shapely.box(-262, -52.1, -69, 64)), ka(shapely.box(-246, -47, -69, 48)), ka(shapely.box(-262, -75, -40, 64))
# tint only, kept inside the map's own walls; real outside size: hall 58.30 x 25.20 m, towers 16 m across (Brueckener 2018 vol. 1, pp. 69-70)
HALL = [ka(shapely.box(-44.6, -11.2, 12.2, 13.4)), ka(shapely.Point(0, -32.2).buffer(6.5)), ka(shapely.Point(0, 33.7).buffer(6.5))]


def split(items, fills=False):
    out = []
    for l, g in items:
        g = shapely.make_valid(g)
        if "mauern" not in l or not g.intersects(KAREA):
            out.append((l, g))
        elif "verdeckt" in l and KAREA.contains(g.centroid):
            out.append(("kanal_verm", g))  # the river tunnels
        else:
            out.append((l, g.difference(COURT)))
            if not fills:
                out.append(("court", g.intersection(COURT).difference(INNER) if "verm" in l else g.intersection(COURT)))
    return [(l, g) for l, g in out if not g.is_empty]


LINES, POLYS = split(LINES), split(POLYS, True)
SHEET = [(l, shapely.transform(g, survey_to_sheet)) for l, g in LINES]
SHEETP = [(l, shapely.transform(g, survey_to_sheet)) for l, g in POLYS]
ZON = {k: shapely.geometry.shape(z) for k, z in json.load(open(os.path.join(IN, "data", "protected_areas_kaya2014_fitted.json")))["zones"].items()}
ZON = {k: z.buffer(14).buffer(-28).buffer(14).simplify(3) for k, z in ZON.items()}  # takes out the hatch noise of the scanned map
BOLD = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 100)


def kind(l):
    if l == "court":
        return "court"
    if "fluesse" in l or "steinbruch" in l:
        return None
    if "antike_siedlungsreste" in l:
        return "trace"
    if "fels_un" in l or "schnitt" in l:
        return None
    if "kanal" in l:
        return "channel_dash" if "verm" in l else "channel"
    if "verm" in l or "verdeckt" in l:
        return "dash"
    return "rock" if "fels" in l else "solid"


def path(g, k=1.0, x0=0.0, y0=0.0):
    out = []
    for p in shapely.get_parts(g):
        rings = [p.exterior, *p.interiors] if p.geom_type == "Polygon" else [p]
        for r in rings:
            C = shapely.get_coordinates(r)
            if len(C) > 1:
                out.append("M" + "L".join("%.2f,%.2f" % ((x - x0) * k, (y - y0) * k) for x, y in C) + ("Z" if p.geom_type == "Polygon" else ""))
    return "".join(out)


def layers(k, box, x0, y0, w, src=SHEET, srcp=SHEETP, only=None):
    """groups: ground tints, then lines; w = pen in mm"""
    st = {"solid": (REDL, w, ""), "dash": (REDL, w * .75, "1.1 .8"), "rock": (GRY, w * .6, ""), "channel": ("#5C7A86", w, ""),
          "channel_dash": ("#5C7A86", w * .75, "1.1 .8"), "trace": (BLK, w * 1.3, ""), "court": ("#DDA399", w * .6, "")}
    B = shapely.box(*box)
    o = ['<g id="remains">', '<g id="filled_walls" fill="%s" stroke="none">' % RED]
    o += ['<path d="%s"/>' % path(g, k, x0, y0) for l, g in srcp if g.intersects(B) and not any(t in l for t in ("fluesse", "fels_un", "steinbruch", "kanal", "fels_be"))]
    o.append("</g>")
    if src is SHEET:
        o += ['<g id="kizil_avlu_standing" fill="%s" fill-opacity=".62">' % RED] + ['<path d="%s"/>' % path(shapely.transform(g, survey_to_sheet), k, x0, y0) for g in HALL] + ["</g>"]
    for n, (col, pw, da) in st.items():
        if only and n not in only:
            continue
        o.append('<g id="%s" fill="none" stroke="%s" stroke-width="%.3f"%s>' % (n, col, pw, ' stroke-dasharray="%s"' % da if da else ""))
        o += ['<path d="%s"/>' % path(g, k, x0, y0) for l, g in src if kind(l) == n and g.intersects(B)]
        o.append("</g>")
    return "\n".join(o + ["</g>"])


# the masterplan's own older Kizil Avlu drawing (hall about 10 m too short): taken out of the base, else two halls lie on top of each other
OLD_KA = [(1700 + .72 * x, 480 + .72 * y) for x, y in ((533, 200), (690, 62), (735, 33), (762, 88), (800, 128), (815, 126), (836, 185), (831, 205), (870, 268),
                                                    (836, 292), (815, 312), (745, 327), (715, 351), (670, 327), (615, 333))]


def base(name, px_per_unit, box, pale):
    Image.MAX_IMAGE_PIXELS = None
    im = Image.open(os.path.join(IN, "data", name)).convert("RGB")
    ImageDraw.Draw(im).polygon([(x * px_per_unit, y * px_per_unit) for x, y in OLD_KA], fill=im.getpixel((int(2136 * px_per_unit), int(616 * px_per_unit))))
    cr = [int(round(v * px_per_unit)) for v in box]
    can = Image.new("RGB", (cr[2] - cr[0], cr[3] - cr[1]), "white")
    can.paste(im.crop((max(cr[0], 0), max(cr[1], 0), min(cr[2], im.size[0]), min(cr[3], im.size[1]))), (max(-cr[0], 0), max(-cr[1], 0)))
    can = Image.blend(can, Image.new("RGB", can.size, "white"), pale)
    bf = io.BytesIO()
    can.save(bf, "JPEG", quality=88)
    return "data:image/jpeg;base64," + base64.b64encode(bf.getvalue()).decode()


def text(x, y, s, size, weight=400, col=BLK, anchor="start", halo=True):
    h = ' paint-order="stroke" stroke="#fff" stroke-width="%.2f" stroke-linejoin="round"' % (size * .32) if halo else ""
    return '<text x="%.2f" y="%.2f" font-size="%.2f" font-weight="%d" fill="%s" text-anchor="%s"%s>%s</text>' % (x, y, size, weight, col, anchor, h, s)


W, H, MG = 841, 594, 15
S = ['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="%dmm" height="%dmm" viewBox="0 0 %d %d" font-family="Inter, Arial, sans-serif">' % (W, H, W, H),
     '<rect width="%d" height="%d" fill="#fff"/>' % (W, H),
     text(MG, 25, "Ancient Pergamon under the masterplan", 11, 600, halo=False)]
# ---------- 1. main plan
BOX = (0, 0, 3150, 1521)
K = (W - 2 * MG) / (BOX[2] - BOX[0])
X0, Y0 = MG, 33
mw, mh = (BOX[2] - BOX[0]) * K, (BOX[3] - BOX[1]) * K
S += ['<defs><clipPath id="c1"><rect width="%.2f" height="%.2f"/></clipPath></defs>' % (mw, mh),
      '<g id="main_plan" transform="translate(%.2f %.2f)"><g clip-path="url(#c1)">' % (X0, Y0),
      '<image width="%.2f" height="%.2f" xlink:href="%s"/>' % (mw, mh, base("base_west_200dpi.jpg", 5424.96 / 7233.3554 * 200 / 72, BOX, .38)),
      '<path id="first_degree_border" d="%s" fill="%s" fill-opacity=".07" stroke="%s" stroke-width=".9" stroke-dasharray="5 2.2"/>' % (path(ZON["1"], K), ZC["1"], ZC["1"]),
      layers(K, BOX, 0, 0, .33), "</g>"]
# name, keyword, point on the remain, label position, anchor, below our design
LAB = [("Bath (?)", "", (175, 330), (150, 268), "middle", 1), ("Ancient wall", "", (250, 488), (330, 540), "start", 1),
       ("Rock sanctuary", "", (240, 130), (300, 95), "start", 0), ("Rock-cut tombs", "Merak Taşı", (366, 720), (330, 800), "middle", 0),
       ("River bank walls and town", "Roman · workshops later", (700, 618), (640, 500), "middle", 1),
       ("Kazancı Köprüsü", "late Hellenistic bridge", (790, 690), (880, 700), "start", 1),
       ("Gurnellia", "Roman terrace vaults", (1120, 560), (1185, 640), "start", 0),
       ("Stadium", "Roman", (960, 985), (1010, 960), "start", 0), ("Amphitheatre", "2nd century AD · 133 m across", (560, 1440), (610, 1478), "start", 0),
       ("Houses on Musalla hill", "Roman", (690, 1330), (800, 1330), "start", 0), ("Exedra", "", (1465, 1045), (1500, 1052), "start", 0),
       ("Tabak Köprüsü", "bridge on the ancient map", (1722, 690), (1690, 610), "end", 0),
       ("Kızıl Avlu", "117–138 AD · 58 × 25 m", (2215, 645), (2375, 600), "start", 0),
       ("Old courtyard line", "not the building · today's houses stand on it", (1836, 945), (1790, 965), "end", 0),
       ("River tunnels", "", (2080, 756), (2210, 870), "start", 0), ("Octagon", "", (1900, 345), (1900, 322), "middle", 0),
       ("Odeum (?)", "", (2035, 1165), (2100, 1190), "start", 0), ("House", "", (2145, 1014), (2175, 1020), "start", 0),
       ("Üç Kemer Köprüsü", "bridge on the ancient map", (2625, 812), (2600, 870), "middle", 0),
       ("Craft quarter", "late antique · perhaps tannery or dye works", (2930, 790), (2905, 870), "middle", 1),
       ("Mosaic House", "4th century AD or later", (2940, 500), (2940, 462), "middle", 0), ("Bath", "", (2700, 300), (2690, 240), "middle", 0)]
S.append('<g id="labels">')
for n, sub, p, q, an, own in LAB:
    x, y, u, v = p[0] * K, p[1] * K, q[0] * K, q[1] * K
    up = v < y
    ly = v + (1.5 + (4.4 if sub else 0) if up else -5)
    if math.hypot(u - x, v - y) > 11:
        S.append('<path d="M%.2f,%.2fL%.2f,%.2f" stroke="%s" stroke-width=".25" fill="none"/>' % (x, y, u if an == "middle" else u - (2 if an == "start" else -2), ly if an == "middle" else v - 1.5, BLK))
    tx = u
    if own:
        wd = BOLD.getlength(n) * 4.8 / 100
        dx = {"middle": u - wd / 2 - 3.2, "start": u + 1.3, "end": u - wd - 3.2}[an]
        S.append('<circle cx="%.2f" cy="%.2f" r="1.7" fill="%s" stroke="#fff" stroke-width=".5"/>' % (dx, v - 1.65, BLK))
        tx = u + (4.2 if an == "start" else 0)
    S.append(text(tx, v, n, 4.8, 600, anchor=an))
    if sub:
        S.append(text(tx, v + 4.6, sub, 3.6, 400, anchor=an))
S.append(text(1330 * K, 205 * K, "1st degree protected area", 4.2, 600, ZC["1"]) + text(1330 * K, 205 * K + 4.4, "approximate border", 3.4, 400, ZC["1"]))
S.append("</g>")


def scalebar(x, y, m, mm, step):
    o = ['<g class="scale" fill="%s">' % BLK]
    for i in range(2):
        o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="1.2" fill="%s" stroke="%s" stroke-width=".2"/>' % (x + i * mm / 2, y, mm / 2, BLK if i == 0 else "#fff", BLK))
    o += [text(x, y - 1.2, "0", 3.4), text(x + mm, y - 1.2, "%d m" % m, 3.4, anchor="middle"), "</g>"]
    return "".join(o)


def north(x, y, deg, r=6):
    return '<g transform="translate(%.2f %.2f) rotate(%.1f)"><path d="M0,%.1fL%.1f,%.1fL0,%.1fL%.1f,%.1fZ" fill="%s"/>%s</g>' % (
        x, y, deg, -r, r * .45, r * .7, r * .35, -r * .45, r * .7, BLK, text(0, -r - 1.5, "N", 4, 600, anchor="middle"))


S += [scalebar(mw - 100 / M * K - 14, mh - 8, 100, 100 / M * K, 50), north(mw - 100 / M * K - 32, mh - 11, -49.9), "</g>"]
# ---------- 2. whole site with the protected areas
SB = (0, 0, 6420, 1451)
yy = Y0 + mh + 10
KS = 560 / (SB[2] - SB[0])
sw, sh = 560, (SB[3] - SB[1]) * KS
S += ['<defs><clipPath id="c2"><rect width="%.2f" height="%.2f"/></clipPath></defs>' % (sw, sh),
      '<g id="whole_site" transform="translate(%.2f %.2f)">' % (MG, yy + 6), text(0, -3, "Protected areas over the whole site", 5.2, 600, halo=False), '<g clip-path="url(#c2)">',
      '<image width="%.2f" height="%.2f" xlink:href="%s"/>' % (sw, sh, base("base_whole_110dpi.jpg", 5424.96 / 7233.3554 * 110 / 72, SB, .3))]
for k in ("3", "u3", "1", "2"):
    S.append('<path id="zone_%s" d="%s" fill="%s" fill-opacity=".38" stroke="%s" stroke-width=".5" stroke-dasharray="2.4 1.2"/>' % (k, path(ZON[k], KS), ZC[k], ZC[k]))
S += [layers(KS, SB, 0, 0, .2), "</g>"]
for n, p, q, an in (("Hub", (454, 462), (700, 120), "middle"), ("Laboratory", (4602, 543), (4602, 400), "middle"),
                    ("A-Tepe", (4365, 75), (4200, 100), "end"), ("Tavşan Tepe", (4898, 68), (5050, 100), "start"),
                    ("Ancient traces, unnamed", (4959, 912), (5500, 1130), "middle")):
    x, y, u, v = [w_ * KS for w_ in (*p, *q)]
    if n[0] in "HA" and n != "A-Tepe":
        S.append('<path d="M%.2f,%.2fL%.2f,%.2f" stroke="%s" stroke-width=".25"/>' % (x, y, u, v + (1 if v < y else -4), BLK))
    S.append(text(u, v, n, 3.8, 600, anchor=an))
S += [scalebar(sw - 500 / M * KS - 10, sh - 5, 500, 500 / M * KS, 250), "</g>"]
# ---------- 3. the ancient city, north up, with our sheet
CB = (28650, 29750, 31850, 33700)
lx, KL = MG + sw + 14, (sh + 0) / (CB[3] - CB[1])


def city(P):
    return np.c_[P[:, 0], CB[3] - P[:, 1] + CB[1]]


CL = [(l, shapely.transform(g, city)) for l, g in LINES if kind(l) in ("solid", "dash", "trace")]
CP = [(l, shapely.transform(g, city)) for l, g in POLYS]
lw = (CB[2] - CB[0]) * KL
site = shapely.transform(shapely.segmentize(shapely.box(0, 0, 6382, 1290), 200), lambda P: city(sheet_to_survey(P)))
S += ['<defs><clipPath id="c3"><rect width="%.2f" height="%.2f"/></clipPath></defs>' % (lw, sh),
      '<g id="ancient_city" transform="translate(%.2f %.2f)">' % (lx, yy + 6), text(0, -3, "The ancient city", 5.2, 600, halo=False), '<g clip-path="url(#c3)">',
      '<g fill="#CFDBE4" stroke="none">'] + ['<path d="%s"/>' % path(g, KL, CB[0], CB[1]) for l, g in CP if "fluesse" in l] + ["</g>",
      layers(KL, CB, CB[0], CB[1], .16, CL, CP, ("solid", "dash", "trace")), '<path d="%s" fill="%s" fill-opacity=".08" stroke="%s" stroke-width=".5"/>' % (path(site, KL, CB[0], CB[1]), BLK, BLK), "</g>"]
for n, E, N, an in (("Acropolis", 30420, 33180, "start"), ("Theatre", 29290, 31935, "end"), ("Asklepieion", 28760, 31470, "start"), ("South necropolis", 29560, 31230, "start"), ("Yığma Tepe", 30190, 29990, "start"), ("Masterplan", 31130, 31560, "start")):
    S.append(text((E - CB[0]) * KL, (CB[3] - N) * KL, n, 3.6, 600, anchor=an))
S += [scalebar(lw - 1000 * KL - 6, 6.5, 1000, 1000 * KL, 500), north(lw - 1000 * KL - 14, 7, 0, 4), "</g>"]
# ---------- 4. key
kx, ky = lx + lw + 14, yy + 6
S += ['<g id="key" transform="translate(%.2f %.2f)">' % (kx, ky), text(0, -3, "Key", 5.2, 600, halo=False)]
rows = [("solid", "Ancient wall, verified"), ("dash", "Ancient wall, presumed"), ("court", "Old courtyard of the Kızıl Avlu"), ("channel", "Water channel"), ("rock", "Cut rock"), ("trace", "Ancient trace, unnamed"), ("dot", "Lies under our design"), ("mon", "Standing monument"),
        ("1", "1st degree protected area"), ("2", "2nd degree"), ("3", "3rd degree"), ("u3", "Urban and 3rd degree")]
for i, (k, t) in enumerate(rows):
    y = 5 + i * 8.2
    if k == "dot":
        S.append('<circle cx="6" cy="%.2f" r="1.7" fill="%s"/>' % (y, BLK))
    elif k == "mon":
        S.append('<rect x="0" y="%.2f" width="12" height="4" fill="%s" fill-opacity=".62"/>' % (y - 2, RED))
    elif k in ZC:
        S.append('<rect x="0" y="%.2f" width="12" height="5" fill="%s" fill-opacity=".38" stroke="%s" stroke-width=".5" stroke-dasharray="2.4 1.2"/>' % (y - 2.5, ZC[k], ZC[k]))
    else:
        col, da = {"solid": (REDL, ""), "dash": (REDL, "1.6 1"), "channel": ("#5C7A86", ""), "rock": (GRY, ""), "trace": (BLK, ""), "court": ("#DDA399", "")}[k]
        if k == "solid":
            S.append('<rect x="0" y="%.2f" width="12" height="3" fill="%s"/>' % (y - 1.5, RED))
            S.append('<rect x="0" y="%.2f" width="12" height="3" fill="none" stroke="%s" stroke-width=".5"/>' % (y - 1.5, REDL))
        else:
            S.append('<path d="M0,%.2fH12" stroke="%s" stroke-width=".8" stroke-dasharray="%s"/>' % (y, col, da))
    S.append(text(16, y + 1.4, t, 4, halo=False))
S.append(text(0, 5 + len(rows) * 8.2 + 2, "Protected area borders are", 3.4, col=GRY, halo=False))
S.append(text(0, 5 + len(rows) * 8.2 + 6.4, "approximate, state of 2007.", 3.4, col=GRY, halo=False))
S += ["</g>", "</svg>"]
os.makedirs(OUT, exist_ok=True)
f = os.path.join(OUT, "Bergama_archaeology_masterplan_A1_v3")
open(f + ".svg", "w", encoding="utf-8").write("\n".join(S))
# ---------- 5. overlay on the masterplan's own artboard (1:1, for Illustrator)
AB = (0, 0, 7233.3553643, 1451.4573308)
ov = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %.7f %.7f">' % AB[2:], '<g id="protected_areas_approximate">']
ov += ['<path id="%s" d="%s" fill="%s" fill-opacity=".25" stroke="%s" stroke-width="2" stroke-dasharray="12 6"/>' % (n, path(ZON[k]), ZC[k], ZC[k])
       for k, n in (("3", "degree_3"), ("u3", "urban_and_degree_3"), ("1", "degree_1"), ("2", "degree_2"))]
ov += ["</g>", layers(1, AB, 0, 0, .9).replace('stroke-dasharray="1.1 .8"', 'stroke-dasharray="4 3"'), "</svg>"]
open(os.path.join(OUT, "archaeology_overlay_masterplan125_v2.svg"), "w", encoding="utf-8").write("\n".join(ov))
js = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();
const s=require('fs').readFileSync(process.argv[1]+'.svg','utf8');
await p.setContent('<style>@page{size:841mm 594mm;margin:0}body{margin:0}svg{display:block}</style>'+s);
await p.pdf({path:process.argv[1]+'.pdf',width:'841mm',height:'594mm',printBackground:true,pageRanges:'1'});await b.close()})()"""
subprocess.run(["node", "-e", js, os.path.abspath(f)], check=True)
print("done:", f + ".pdf")
