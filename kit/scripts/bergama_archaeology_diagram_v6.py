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
# ---------- Kizil Avlu: only hall and two towers, at surveyed size (Aras, 25 Dec 2026); the ancient map's own lines there and the masterplan's older, too small drawing are left out
KO, KA, KB = np.array([30232.1315, 31962.5465]), np.array([.94321936, -.3321705]), np.array([-.3321705, -.94321936])  # surveyed middle of the towers, axis east, south


def ka(g):
    return shapely.transform(g, lambda P: KO + P[:, :1] * KA + P[:, 1:] * KB)


KAREA = ka(shapely.box(-262, -75, -40, 64))
OUTK = shapely.union_all([ka(shapely.box(-262, -52.1, -69, 64)), ka(shapely.box(-70, -56, 30, 64))])


# measured walls in metres, a = east along the hall axis, b = south (Brueckener 2018, vol. 2 p. 1315, as in bergama_kizil_avlu_plan_v2_1.py)
KA_WALLS = [
    [(14.04, 12.65), (14.04, 8.44), (14.02, 8.44), (13.28, 8.41), (12.54, 8.31), (11.81, 8.15), (11.10, 7.93), (10.42, 7.64), (9.76, 7.30), (9.13,
     6.90), (8.54, 6.44), (7.99, 5.94), (7.49, 5.39), (7.03, 4.80), (6.63, 4.17), (6.29, 3.51), (6.00, 2.83), (5.78, 2.12), (5.62, 1.39), (5.52,
     0.65), (5.49, -0.09), (5.52, -0.83), (5.62, -1.57), (5.78, -2.30), (6.00, -3.01), (6.29, -3.69), (6.63, -4.36), (7.03, -4.98), (7.49, -5.57),
     (7.99, -6.12), (8.54, -6.62), (9.13, -7.08), (9.75, -7.48), (10.42, -7.82), (11.10, -8.11), (11.81, -8.33), (12.54, -8.49), (13.28, -8.59),
     (14.02, -8.62), (14.04, -8.62), (14.04, -12.86), (9.67, -12.87), (-6.70, -12.72), (-43.38, -12.72), (-43.38, -15.12), (-44.47, -15.14), (-44.45,
     -9.40), (-43.27, -9.40), (-43.27, -8.00), (-42.56, -7.96), (-42.55, -3.84), (-39.27, -3.86), (-39.27, -6.23), (-40.76, -6.23), (-40.76, -9.05),
     (-39.28, -9.07), (-39.27, -10.48), (-37.93, -10.45), (-37.93, -11.93), (-34.90, -11.92), (-34.90, -10.43), (-32.31, -10.45), (-32.31, -11.93),
     (-29.31, -11.92), (-29.31, -10.43), (-26.69, -10.45), (-26.69, -11.93), (-23.66, -11.92), (-23.66, -10.43), (-21.08, -10.45), (-21.08, -11.93),
     (-18.06, -11.92), (-18.06, -10.43), (-15.52, -10.45), (-15.52, -11.93), (-12.61, -11.92), (-12.61, -10.43), (3.08, -10.35), (3.08, -9.07), (4.01,
     -9.08), (4.05, -9.99), (4.28, -10.47), (8.22, -10.46), (8.40, -10.24), (8.57, -9.56), (8.50, -8.88), (8.20, -8.16), (3.08, -8.15), (3.08, 8.10),
     (8.18, 8.17), (8.43, 8.80), (8.53, 9.36), (8.20, 10.44), (4.27, 10.45), (3.99, 9.61), (3.99, 9.01), (3.08, 9.01), (3.03, 10.35), (-12.51, 10.30),
     (-12.51, 11.76), (-15.47, 11.75), (-15.47, 10.24), (-18.15, 10.30), (-18.15, 11.76), (-21.07, 11.75), (-21.07, 10.24), (-23.75, 10.30), (-23.75,
     11.76), (-26.70, 11.75), (-26.70, 10.24), (-29.37, 10.30), (-29.37, 11.76), (-32.29, 11.75), (-32.29, 10.24), (-34.97, 10.30), (-34.97, 11.76),
     (-37.89, 11.75), (-37.89, 10.24), (-39.26, 10.17), (-39.27, 8.72), (-40.75, 8.72), (-40.75, 5.80), (-39.27, 5.77), (-39.27, 3.52), (-42.55,
     3.48), (-42.60, 7.55), (-43.22, 7.56), (-43.22, 8.85), (-44.47, 8.87), (-44.50, 15.02), (-43.39, 15.05), (-43.39, 12.54), (9.60, 12.62)],
    [(-6.80, -35.28), (-6.80, -35.78), (-6.80, -36.28), (-6.80, -36.76), (-6.80, -37.22), (-6.67, -37.67), (-6.36, -38.10), (-6.03, -38.51), (-5.67,
     -38.89), (-5.29, -39.25), (-4.88, -39.59), (-4.45, -39.90), (-4.01, -40.17), (-3.54, -40.42), (-3.06, -40.64), (-2.57, -40.83), (-2.07, -40.98),
     (-1.55, -41.10), (-1.03, -41.18), (-0.51, -41.23), (0.02, -41.25), (0.54, -41.23), (1.07, -41.18), (1.58, -41.09), (2.10, -40.97), (2.60,
     -40.82), (3.09, -40.63), (3.57, -40.41), (4.03, -40.16), (4.48, -39.88), (4.91, -39.57), (5.31, -39.23), (5.69, -38.87), (6.05, -38.48), (6.38,
     -38.08), (6.68, -37.65), (6.96, -37.20), (7.20, -36.73), (7.42, -36.25), (7.60, -35.76), (7.75, -35.25), (5.54, -35.25), (5.40, -35.58), (5.25,
     -35.90), (5.07, -36.21), (4.88, -36.51), (4.67, -36.80), (4.44, -37.08), (4.19, -37.34), (3.93, -37.58), (3.66, -37.81), (3.37, -38.02), (3.07,
     -38.22), (2.76, -38.40), (2.44, -38.55), (2.11, -38.69), (1.78, -38.81), (1.43, -38.90), (1.08, -38.98), (0.73, -39.03), (0.37, -39.07), (0.02,
     -39.08), (-0.34, -39.07), (-0.70, -39.04), (-1.05, -38.99), (-1.40, -38.91), (-1.74, -38.82), (-2.08, -38.70), (-2.41, -38.57), (-2.73, -38.41),
     (-3.05, -38.24), (-3.35, -38.04), (-3.64, -37.83), (-3.91, -37.60), (-4.17, -37.36), (-4.42, -37.10), (-4.65, -36.83), (-4.86, -36.54), (-5.06,
     -36.24), (-5.23, -35.93), (-5.39, -35.61), (-5.53, -35.28)],
    [(7.68, -31.00), (7.52, -30.51), (7.33, -30.03), (7.10, -29.57), (6.85, -29.12), (6.57, -28.69), (6.27, -28.28), (5.93, -27.88), (5.58, -27.51),
     (5.20, -27.17), (4.79, -26.85), (4.37, -26.55), (3.93, -26.28), (3.48, -26.04), (3.01, -25.84), (2.52, -25.66), (2.03, -25.51), (1.53, -25.40),
     (1.02, -25.32), (0.51, -25.27), (-0.01, -25.25), (-0.52, -25.27), (-1.03, -25.32), (-1.54, -25.40), (-2.04, -25.51), (-2.53, -25.66), (-3.02,
     -25.84), (-3.49, -26.05), (-3.94, -26.29), (-4.38, -26.56), (-4.80, -26.85), (-5.20, -27.17), (-5.58, -27.52), (-5.94, -27.89), (-6.27, -28.28),
     (-6.58, -28.70), (-6.80, -29.13), (-6.80, -29.58), (-6.80, -30.04), (-6.80, -30.52), (-6.80, -31.01), (-5.52, -31.01), (-5.38, -30.68), (-5.22,
     -30.37), (-5.04, -30.06), (-4.85, -29.76), (-4.64, -29.48), (-4.41, -29.21), (-4.16, -28.95), (-3.90, -28.71), (-3.63, -28.48), (-3.34, -28.27),
     (-3.04, -28.08), (-2.73, -27.91), (-2.42, -27.76), (-2.09, -27.62), (-1.75, -27.51), (-1.41, -27.41), (-1.06, -27.34), (-0.71, -27.28), (-0.36,
     -27.25), (-0.01, -27.24), (0.35, -27.25), (0.70, -27.28), (1.05, -27.33), (1.40, -27.41), (1.74, -27.50), (2.08, -27.62), (2.41, -27.75), (2.73,
     -27.90), (3.03, -28.08), (3.33, -28.27), (3.62, -28.48), (3.89, -28.70), (4.15, -28.94), (4.40, -29.20), (4.63, -29.47), (4.84, -29.75), (5.04,
     -30.05), (5.21, -30.36), (5.37, -30.67), (5.51, -31.00)],
    [(-6.80, 30.82), (-6.80, 30.33), (-6.80, 29.86), (-6.80, 29.40), (-6.75, 28.95), (-6.46, 28.53), (-6.14, 28.12), (-5.79, 27.73), (-5.43, 27.37),
     (-5.03, 27.03), (-4.62, 26.72), (-4.19, 26.44), (-3.74, 26.18), (-3.28, 25.95), (-2.80, 25.76), (-2.31, 25.59), (-1.81, 25.46), (-1.31, 25.36),
     (-0.79, 25.29), (-0.28, 25.25), (0.24, 25.25), (0.75, 25.29), (1.27, 25.35), (1.77, 25.45), (2.27, 25.58), (2.77, 25.74), (3.24, 25.94), (3.71,
     26.16), (4.16, 26.42), (4.59, 26.70), (5.01, 27.01), (5.40, 27.35), (5.77, 27.71), (6.11, 28.09), (6.43, 28.50), (6.73, 28.92), (6.99, 29.36),
     (7.23, 29.82), (7.44, 30.30), (7.61, 30.78), (7.75, 31.28), (5.61, 31.28), (5.49, 30.95), (5.35, 30.62), (5.18, 30.30), (5.00, 29.99), (4.80,
     29.70), (4.58, 29.41), (4.35, 29.15), (4.10, 28.89), (3.84, 28.65), (3.56, 28.43), (3.27, 28.22), (2.96, 28.03), (2.65, 27.87), (2.32, 27.72),
     (1.99, 27.59), (1.65, 27.48), (1.31, 27.39), (0.96, 27.32), (0.60, 27.27), (0.25, 27.25), (-0.11, 27.24), (-0.47, 27.26), (-0.82, 27.30), (-1.17,
     27.36), (-1.52, 27.44), (-1.86, 27.54), (-2.20, 27.66), (-2.53, 27.81), (-2.84, 27.97), (-3.15, 28.15), (-3.45, 28.35), (-3.73, 28.56), (-4.00,
     28.80), (-4.26, 29.05), (-4.50, 29.31), (-4.72, 29.59), (-4.93, 29.88), (-5.12, 30.18), (-5.29, 30.50), (-5.44, 30.82)],
    [(7.66, 35.57), (7.49, 36.06), (7.29, 36.54), (7.06, 37.01), (6.80, 37.46), (6.52, 37.89), (6.20, 38.30), (5.86, 38.69), (5.50, 39.06), (5.11,
     39.41), (4.70, 39.72), (4.27, 40.02), (3.82, 40.28), (3.36, 40.51), (2.88, 40.71), (2.39, 40.88), (1.89, 41.02), (1.38, 41.13), (0.87, 41.20),
     (0.35, 41.24), (-0.17, 41.25), (-0.68, 41.22), (-1.20, 41.16), (-1.71, 41.07), (-2.21, 40.94), (-2.71, 40.78), (-3.19, 40.59), (-3.66, 40.36),
     (-4.11, 40.11), (-4.55, 39.83), (-4.96, 39.52), (-5.36, 39.19), (-5.73, 38.83), (-6.08, 38.44), (-6.41, 38.04), (-6.70, 37.61), (-6.80, 37.17),
     (-6.80, 36.71), (-6.80, 36.24), (-6.80, 35.75), (-6.80, 35.25), (-5.54, 35.25), (-5.41, 35.57), (-5.25, 35.89), (-5.08, 36.19), (-4.90, 36.49),
     (-4.69, 36.77), (-4.47, 37.04), (-4.23, 37.30), (-3.98, 37.54), (-3.72, 37.77), (-3.44, 37.98), (-3.15, 38.17), (-2.85, 38.35), (-2.53, 38.51),
     (-2.21, 38.65), (-1.89, 38.77), (-1.55, 38.87), (-1.21, 38.95), (-0.87, 39.02), (-0.52, 39.06), (-0.17, 39.08), (0.18, 39.08), (0.53, 39.06),
     (0.87, 39.02), (1.22, 38.95), (1.56, 38.87), (1.89, 38.77), (2.22, 38.65), (2.54, 38.51), (2.85, 38.35), (3.15, 38.17), (3.44, 37.98), (3.72,
     37.77), (3.98, 37.54), (4.24, 37.30), (4.47, 37.04), (4.69, 36.77), (4.90, 36.48), (5.09, 36.19), (5.26, 35.88), (5.41, 35.57)],
]
KA_FLOOR = [shapely.box(-43.3, -11.5, 5, 11.5), shapely.Point(0, -33.16).buffer(5.92), shapely.Point(0, 33.16).buffer(5.92)]


def split(items):
    out = []
    for l, g in items:
        g = shapely.make_valid(g)
        if "verdeckt" in l and KAREA.contains(g.centroid):
            out.append(("kanal_verm", g))  # the river tunnels
        else:
            out.append((l, g.difference(OUTK) if "mauern" in l and g.intersects(OUTK) else g))
    return [(l, g) for l, g in out if not g.is_empty]


LINES, POLYS = split(LINES), split(POLYS)
SHEET = [(l, shapely.transform(g, survey_to_sheet)) for l, g in LINES]
SHEETP = [(l, shapely.transform(g, survey_to_sheet)) for l, g in POLYS]
ZON = {k: shapely.geometry.shape(z) for k, z in json.load(open(os.path.join(IN, "data", "protected_areas_kaya2014_fitted.json")))["zones"].items()}
ZON = {k: z.buffer(14).buffer(-28).buffer(14).simplify(3) for k, z in ZON.items()}  # takes out the hatch noise of the scanned map
BOLD = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 100)


def kind(l):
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
          "channel_dash": ("#5C7A86", w * .75, "1.1 .8"), "trace": (BLK, w * 1.3, "")}
    B = shapely.box(*box)
    o = ['<g id="remains">', '<g id="filled_walls" fill="%s" stroke="none">' % RED]
    o += ['<path d="%s"/>' % path(g, k, x0, y0) for l, g in srcp if g.intersects(B) and not any(t in l for t in ("fluesse", "fels_un", "steinbruch", "kanal", "fels_be"))]
    o.append("</g>")
    if src is SHEET:
        ks = lambda g: path(shapely.transform(ka(g), survey_to_sheet), k, x0, y0)
        o.append('<g id="kizil_avlu_surveyed" fill="%s" stroke="none">' % RED)
        o += ['<path d="%s" fill-opacity=".5"/>' % ks(g) for g in KA_FLOOR]
        o += ['<path d="%s" stroke="%s" stroke-width="%.3f"/>' % (ks(shapely.Polygon(g)), REDL, w) for g in KA_WALLS] + ["</g>"]
    for n, (col, pw, da) in st.items():
        if only and n not in only:
            continue
        o.append('<g id="%s" fill="none" stroke="%s" stroke-width="%.3f"%s>' % (n, col, pw, ' stroke-dasharray="%s"' % da if da else ""))
        o += ['<path d="%s"/>' % path(g, k, x0, y0) for l, g in src if kind(l) == n and g.intersects(B)]
        o.append("</g>")
    return "\n".join(o + ["</g>"])


# the masterplan's own older Kizil Avlu drawing (hall about 10 m too short): taken out of the base, else two halls lie on top of each other
OLD_KA = [(1700 + .72 * x, 480 + .72 * y) for x, y in ((527, 203), (688, 57), (735, 27), (766, 86), (804, 125), (819, 123), (841, 184), (836, 205), (875, 268),
                                                    (838, 293), (816, 313), (745, 329), (717, 354), (698, 350), (674, 336), (640, 340), (609, 340))]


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
       ("Kızıl Avlu", "117–138 AD · hall 58.3 × 25.2 m", (2215, 645), (2375, 600), "start", 0),
       ("River tunnels", "Roman · the river runs below ground", (2080, 756), (2210, 870), "start", 0), ("Octagon", "Roman · under today's houses", (1900, 345), (1900, 316), "middle", 0),
       ("Unnamed remain", "", (1511, 562), (1490, 520), "middle", 1),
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
rows = [("solid", "Ancient wall, verified"), ("dash", "Ancient wall, presumed"), ("channel", "Water channel"), ("rock", "Cut rock"), ("trace", "Ancient trace, unnamed"), ("dot", "Lies under our design"), ("mon", "Standing monument"),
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
        col, da = {"solid": (REDL, ""), "dash": (REDL, "1.6 1"), "channel": ("#5C7A86", ""), "rock": (GRY, ""), "trace": (BLK, "")}[k]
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
f = os.path.join(OUT, "Bergama_archaeology_masterplan_A1_v6")
open(f + ".svg", "w", encoding="utf-8").write("\n".join(S))
# ---------- 5. overlay on the masterplan's own artboard (1:1, for Illustrator)
AB = (0, 0, 7233.3553643, 1451.4573308)
ov = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %.7f %.7f">' % AB[2:], '<g id="protected_areas_approximate">']
ov += ['<path id="%s" d="%s" fill="%s" fill-opacity=".25" stroke="%s" stroke-width="2" stroke-dasharray="12 6"/>' % (n, path(ZON[k]), ZC[k], ZC[k])
       for k, n in (("3", "degree_3"), ("u3", "urban_and_degree_3"), ("1", "degree_1"), ("2", "degree_2"))]
ov += ["</g>", layers(1, AB, 0, 0, .9).replace('stroke-dasharray="1.1 .8"', 'stroke-dasharray="4 3"'), "</svg>"]
open(os.path.join(OUT, "archaeology_overlay_masterplan125_v4.svg"), "w", encoding="utf-8").write("\n".join(ov))
js = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();
const s=require('fs').readFileSync(process.argv[1]+'.svg','utf8');
await p.setContent('<style>@page{size:841mm 594mm;margin:0}body{margin:0}svg{display:block}</style>'+s);
await p.pdf({path:process.argv[1]+'.pdf',width:'841mm',height:'594mm',printBackground:true,pageRanges:'1'});await b.close()})()"""
subprocess.run(["node", "-e", js, os.path.abspath(f)], check=True)
# ---------- 6. the main plan alone at true 1:1000 (1 mm = 1 m), own page size
i = next(n for n, t in enumerate(S) if '<g id="main_plan"' in t)
j = next(n for n, t in enumerate(S) if '<clipPath id="c2">' in t)
pw, ph = (BOX[2] - BOX[0]) * M, (BOX[3] - BOX[1]) * M  # metres on site = mm on paper
g = f.replace("masterplan_A1_v6", "main_plan_1-1000_v6")
open(g + ".svg", "w", encoding="utf-8").write("\n".join(
    ['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="%.3fmm" height="%.3fmm" viewBox="%.3f %.3f %.3f %.3f" font-family="Inter, Arial, sans-serif">' % (pw, ph, X0, Y0, mw, mh)] + S[i - 1:j] + ["</svg>"]))
subprocess.run(["node", "-e", js.replace("841mm 594mm", "%.3fmm %.3fmm" % (pw, ph)).replace("width:'841mm',height:'594mm'", "width:'%.3fmm',height:'%.3fmm'" % (pw, ph)), os.path.abspath(g)], check=True)
print("done:", f + ".pdf")
