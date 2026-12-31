# -*- coding: utf-8 -*-
"""bergama_canopy_model_kit_v4.py (31 Dec 2026): the crossed column of the canopies in 3D + everything for a 1:50 partial model of canopy 12, the ten squares and five columns Aras marked (31 Dec 13:54 UTC: "to show all difrent kind of panels"). v3: no text on any part (Aras 14:01 UTC). v4: A4 pages (14:09 UTC).
python bergama_canopy_model_kit_v4.py --canopies build_input_v07 --out DIR      works when it ends with "RESULT ok"
Writes canopy_model_kit_v4.pdf (A4 landscape, nine pages, pages 3 to 9 true size), canopy_model_cutting_v4.dxf (mm, for a laser cutter), canopy_model_v4.3dm (Rhino, mm, 1:50).
Shapes and sizes are read from the canopy files. Sheet thicknesses for the model (MODEL below) are a proposal. Needs PyMuPDF, shapely, numpy, ezdxf, rhino3dm."""
import collections, json, math, os, sys
import fitz
import numpy as np
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union
arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
OUT = arg("--out", "."); NO, K = 12, 1000 / 50.0
SQS = [(6, 4), (7, 4), (8, 4), (9, 4), (6, 3), (7, 3), (8, 3), (9, 3), (6, 2), (7, 2)]      # 3 m squares: along the rows, across
BOX = (3.0 * min(a for a, _ in SQS), 3.0 * max(a for a, _ in SQS) + 3, 3.0 * min(b for _, b in SQS), 3.0 * max(b for _, b in SQS) + 3); EDGE = list(unary_union([box(3 * a, 3 * b, 3 * a + 3, 3 * b + 3) for a, b in SQS]).exterior.coords)[:-1]
MODEL = {"steel": .5, "timber": .8, "skin": 1.0, "base": 3.0}; TAB = 2.5
W, H, MM, CAP = 420.0, 297.0, 72 / 25.4, .716
rgb = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)); mix = lambda a, b, t: tuple(p + (q - p) * t for p, q in zip(a, b))
INK, GREY, WHITE, LINE, PAVE = rgb("171614"), rgb("6F706D"), (1, 1, 1), rgb("B4B4B4"), rgb("E4E1DA")
SOLID, GLASS, TIMBER, STEEL, RED = rgb("A89F8E"), rgb("CFE0E6"), rgb("C69666"), rgb("6C7278"), rgb("B8483A")
FN = {0: "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", 1: "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"}; FT = {k: fitz.Font(fontfile=v) for k, v in FN.items()}

# ------------------------------------------------------------ data, metres: x along the rows, y across, z above the ground at the columns
ld = lambda n: json.load(open(os.path.join(arg("--canopies"), n)))
C = [c for c in ld("canopy_roofs.json")["canopies"] if c["canopy"] == NO][0]; u = np.array(C["u"]); v = np.array([-u[1], u[0]]); N = np.array(C["nodes"]); m0 = np.c_[N[:, :2] @ u, N[:, :2] @ v].min(0)
def loc(p):
    p = np.asarray(p, float); q = np.c_[p[:, :2] @ u, p[:, :2] @ v] - m0; return np.c_[q, p[:, 2]]
inb = lambda P, e=.06: any(3 * a - e < P[:, 0].mean() < 3 * a + 3 + e and 3 * b - e < P[:, 1].mean() < 3 * b + 3 + e for a, b in SQS)
SUP = [s for s in ld("support_list.json")["supports"] if s["canopy"] == NO]; PIE = ld("support_pieces.json")
for s in SUP: s["p"] = loc([[s["x"], s["y"], s["ground"]]])[0]
MINE = [s for s in SUP if inb(s["p"][None])]; G0 = float(np.mean([s["ground"] for s in MINE]))
L = loc(N); ALLP = [(p["type"], L[p["nodes"]]) for p in C["panels"]]; PAN = [(t, P) for t, P in ALLP if inb(P, 0)]
BEAM = [b for b in (loc(b) for b in C["beams"]) if inb(b)]; SLAT = [b for b in (loc(b) for b in C["slats"]) if inb(b, 0)]
assert len(MINE) == 5 and len(PAN) == 30 and len(BEAM) == 52 and len(SLAT) == 17
kind = lambda t, P: ("peak" if np.ptp(P[:, 2]) > .1 else "flat", t); CK = collections.Counter(kind(t, P) for t, P in PAN); print("panels", dict(CK)); assert set(CK) == {kind(t, P) for t, P in ALLP}      # every kind of panel of the canopy is in the piece
hd = lambda s: s["corners"][0]["beam_underside"] - s["ground"]; mid_h = (max(map(hd, MINE)) + min(map(hd, MINE))) / 2; S0 = min(MINE, key=lambda s: abs(hd(s) - mid_h)); PC = {p["p"]: p for p in PIE[S0["id"]]}; RZ = {n: np.array([(r, z - S0["ground"]) for r, z in p["rz"]]) for n, p in PC.items()}
# the four columns differ by the ground only: how much one template is off
dev = max(abs(max(z for _, z in p["rz"]) - s["ground"] - RZ[p["p"]][:, 1].max()) for s in MINE for p in PIE[s["id"]]); print("columns", [s["id"] for s in MINE], "differ by at most %.0f mm = %.2f mm in the model" % (dev * 1000, dev * K)); assert dev * K < .6
TOP = RZ["steel_blade"][:, 1].max(); WID = 2 * RZ["steel_blade"][:, 0].max(); WAIST, KINK, CRO = [S0[k] - S0["ground"] for k in ("waist", "kink", "crotch")]
RISE = float(np.median([P[:, 2].max() - P[:, 2].min() for _, P in PAN if P[:, 2].max() - P[:, 2].min() > .1])); LOW = float(np.median([P[:, 2].min() for _, P in PAN])) - G0
print("column %.2f m high, %.2f m wide, waist %.2f, kink %.2f, crotch %.2f; peak rises %.3f m, roof corner %.3f m" % (TOP, WID, WAIST, KINK, CRO, RISE, LOW))

# ------------------------------------------------------------ solids: a part = (material, faces), rendered with a depth buffer
def tri(P2):
    """ear clipping, returns index triples"""
    P = np.asarray(P2, float); I = list(range(len(P))); a = lambda i, j, k: (P[j][0] - P[i][0]) * (P[k][1] - P[i][1]) - (P[j][1] - P[i][1]) * (P[k][0] - P[i][0])
    if sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in I) < 0: I = I[::-1]
    R = []
    while len(I) > 3:
        for n in range(len(I)):
            i, j, k = I[n - 1], I[n], I[(n + 1) % len(I)]
            if a(i, j, k) > 1e-12 and not any(a(i, j, q) > -1e-12 and a(j, k, q) > -1e-12 and a(k, i, q) > -1e-12 for q in I if q not in (i, j, k)): R.append((i, j, k)); I.pop(n); break
        else: raise ValueError("ear")
    return R + [tuple(I)]
def prism(mat, P, d):
    """flat polygon P (n x 3) pushed by the vector d"""
    P, d = np.asarray(P, float), np.asarray(d, float); n = d / np.linalg.norm(d); a = P[1] - P[0]; a = a / np.linalg.norm(a); b = np.cross(n, a); T = tri(np.c_[P @ a, P @ b]); m = len(P); V = np.r_[P, P + d]
    return mat, V, [[t for t in T], [tuple(i + m for i in t) for t in T]] + [[(i, (i + 1) % m, (i + 1) % m + m), (i, (i + 1) % m + m, i + m)] for i in range(m)]
D1, D2 = np.array([1, 1, 0]) / 2 ** .5, np.array([1, -1, 0]) / 2 ** .5; UPZ = np.array([0, 0, 1.0])
def column(o, pull=0, side=0, k=1.0, zs=0.0):
    """the pieces of one column at o; pull = halves away from the steel blade, side = timber away from its steel, k = scale; steel blade in two halves only for the drawing order"""
    o = np.asarray(o, float); th = {"steel": .015, "timber": .0425}; R = []
    f = lambda n, d, nrm, sh, t, mat: R.append((n,) + prism(mat, [o + k * (d * r + UPZ * z + nrm * sh) for r, z in RZ[n]], k * nrm * t))
    f("steel_blade", D1, D2, -.0075, .015, "steel")
    for sg, a in ((1, "a"), (-1, "b")):
        d = D2 * sg; f("cross_blade_" + a, d, D1, -.0075, .015, "steel"); R[-1][2][:] += d * pull * k
        for e, i in ((1, "1"), (-1, "2")): f("timber_" + a + i, d, D1 * e, .0075, .0425, "timber"); R[-1][2][:] += d * pull * k + D1 * e * side * k
    return R
def bar(mat, a, b, w, h):
    """beam or slat: axis a-b on top, w wide, h deep"""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; s = np.cross(d, UPZ); s = s / np.linalg.norm(s) * w / 2; return prism(mat, [a - s, b - s, b - s - UPZ * h, a + -s - UPZ * h], 2 * s)
COLR = {"steel": STEEL, "timber": TIMBER, "beam": mix(TIMBER, INK, .3), "slat": TIMBER, "solid": SOLID, "glazed": GLASS, "base": PAVE, "sliced": WHITE}
class View:
    def __init__(s, az, el, sc, x, y): a, e = math.radians(az), math.radians(el); s.r = np.array([math.cos(a), math.sin(a), 0]); s.f = np.array([-math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), -math.sin(e)]); s.u = np.cross(s.r, s.f); s.k, s.x, s.y = sc, x, y
    def __call__(s, p): p = np.asarray(p, float); return s.x + s.k * (p @ s.r), s.y - s.k * (p @ s.u)
def render(pg, parts, view, px=24):
    """depth buffer picture of the parts, px dots per mm, put on the page behind later text"""
    F = []
    for mat, V, faces in parts:
        X, Y = view(V); Z = V @ view.f
        cen = V.mean(0)
        for q in faces:
            n = np.cross(V[q[0][1]] - V[q[0][0]], V[q[0][2]] - V[q[0][0]]); l = np.linalg.norm(n)
            if l < 1e-14: continue
            n = n / l; n = n if n @ view.f < 0 else -n; F.append((np.c_[X, Y, Z], q, COLR[mat], float(np.clip(.80 + .20 * n[2] + .20 * (n @ np.array([-.75, -.66, 0])), .5, 1.0))))
    A = np.vstack([f[0] for f in F]); x0, y0 = A[:, 0].min() - 1, A[:, 1].min() - 1; w, h = int((A[:, 0].max() + 1 - x0) * px), int((A[:, 1].max() + 1 - y0) * px)
    B = np.full((h, w), 1e9, np.float32); I = np.full((h, w), -1, np.int32)
    for i, (P, q, _, _) in enumerate(F):
        for t in q:
            a, b, c = [((P[j, 0] - x0) * px, (P[j, 1] - y0) * px, P[j, 2]) for j in t]; den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(den) < 1e-9: continue
            xa, xb = max(0, int(min(a[0], b[0], c[0]))), min(w, int(max(a[0], b[0], c[0])) + 2); ya, yb = max(0, int(min(a[1], b[1], c[1]))), min(h, int(max(a[1], b[1], c[1])) + 2)
            gx, gy = np.meshgrid(np.arange(xa, xb) + .5, np.arange(ya, yb) + .5); l1 = ((b[1] - c[1]) * (gx - c[0]) + (c[0] - b[0]) * (gy - c[1])) / den; l2 = ((c[1] - a[1]) * (gx - c[0]) + (a[0] - c[0]) * (gy - c[1])) / den; l3 = 1 - l1 - l2
            z = l1 * a[2] + l2 * b[2] + l3 * c[2]; s = np.s_[ya:yb, xa:xb]; g = (l1 >= -1e-6) & (l2 >= -1e-6) & (l3 >= -1e-6) & (z < B[s] - 1e-6); B[s] = np.where(g, z, B[s]); I[s] = np.where(g, i, I[s])
    col = np.array([[c * f[3] for c in f[2]] for f in F] + [[1, 1, 1]]); R = col[I]; E = np.zeros(I.shape, bool); E[:, 1:] |= I[:, 1:] != I[:, :-1]; E[1:] |= I[1:] != I[:-1]; E[:, :-1] |= E[:, 1:]; E[:-1] |= E[1:]; R[E] = R[E] * .35 + np.array(INK) * .65
    al = np.where((I >= 0) | E, 1.0, 0.0); q = 3; h2, w2 = h // q * q, w // q * q; dn = lambda a: a[:h2, :w2].reshape(h2 // q, q, w2 // q, q, -1).mean((1, 3))
    a = dn(al[..., None]); c = dn(R * al[..., None]) / np.maximum(a, 1e-6); im = (np.clip(np.concatenate([c, a], 2), 0, 1) * 255).astype(np.uint8)
    rc = fitz.Rect(x0 * MM, y0 * MM, (x0 + w2 / px) * MM, (y0 + h2 / px) * MM)
    c8 = np.ascontiguousarray((im[..., :3] * a + 255 * (1 - a)).astype(np.uint8)); pg.insert_image(rc, pixmap=fitz.Pixmap(fitz.csRGB, c8.shape[1], c8.shape[0], c8.tobytes(), False))

# ------------------------------------------------------------ page helpers
doc = fitz.open(); pg = None; pt = lambda p: fitz.Point(p[0] * MM, p[1] * MM)
def text(x, y, t, cap=2.6, b=0, al="l", c=INK):
    fs = cap / CAP * MM; w = FT[b].text_length(t, fs) / MM; x0 = x - {"l": 0, "c": w / 2, "r": w}[al]; pg.insert_text((x0 * MM, y * MM), t, fontsize=fs, fontname="L%d" % b, fontfile=FN[b], color=c); return x0 + w
def poly(P, f=None, l=INK, w=.13, close=True, dash=None): pg.draw_polyline([pt(p) for p in P], color=l, fill=f, width=w * MM if l else 0, closePath=close, dashes=dash, lineJoin=1)
def line(a, b, c=INK, w=.13, dash=None): pg.draw_line(pt(a), pt(b), color=c, width=w * MM, dashes=dash)
def dim(a, b, t, cap=2.4, side="up"):
    line(a, b, GREY, .13)
    for p in (a, b): line((p[0] - .9, p[1] + .9), (p[0] + .9, p[1] - .9), INK, .2)
    if abs(a[1] - b[1]) < .01: text((a[0] + b[0]) / 2, a[1] - 1.2 if side == "up" else a[1] + 3.8, t, cap, 0, "c")
    else: text(a[0] + (1.6 if side == "right" else -1.6), (a[1] + b[1]) / 2 + 1, t, cap, 0, "l" if side == "right" else "r")
def tag(p, q, t, sub="", al="l", c=INK):
    line(p, q, INK, .13); pg.draw_circle(pt(p), .55 * MM, color=None, fill=INK); s = 1.5 if al == "l" else -1.5; text(q[0] + s, q[1] + .8, t, 2.8, 1, al, c)
    if sub: text(q[0] + s, q[1] + 5.2, sub, 2.4, 0, al, GREY)
def page(t, sub):
    global pg; pg = doc.new_page(width=W * MM, height=H * MM); text(12, 19, t, 6, 1); text(W - 12, 19, sub, 2.8, 0, "r", GREY); line((12, 24), (W - 12, 24), INK, .25)

# ------------------------------------------------------------ 1: the column in 3D
page("The column: a cross of two blades", "Canopy %d, column %s, real sizes" % (NO, S0["id"]))
text(12, 33, "Not half and half. Steel goes through both blades. Timber covers only one of them, from %.2f m up." % WAIST, 3.2, 1)
V1 = View(20, 14, 40.0, 92, 236); render(pg, [p[1:] for p in column((0, 0, 0))], V1)
text(12, 46, "Whole", 4, 1)
V2 = View(20, 14, 29.0, 252, 212); EX = column((0, 0, 0), .95, .34); render(pg, [p[1:] for p in EX], V2)
text(178, 46, "Taken apart: 7 pieces", 4, 1)
mid = lambda n, r, z, pull=0, side=0: {"s": D1 * r + UPZ * z, "a": D2 * (r + pull) + UPZ * z + D1 * side, "b": -D2 * (r + pull) + UPZ * z + D1 * side}[n]
tag(V1(mid("s", 1.05, 2.98)), (140, 150), "Steel blade", "one plate, 15 mm"); tag(V1(mid("a", .16, 1.2, 0, .05)), (116, 192), "Timber blade", "steel inside, 100 mm thick"); tag(V1(mid("s", .13, .45)), (116, 218), "Only steel below %.2f m" % WAIST, "timber starts above")
x = 20; g = V1((0, 0, 0))[1]
P = V2(mid("s", .12, .5)); tag(P, (268, 232), "1 steel blade", "15 mm, one piece, %.2f m wide" % WID)
P = V2(mid("a", .9, 2.75, .95, -.39)); tag(V2(mid("a", .1, .5, .95)), (V2(mid("a", .1, .5, .95))[0] + 16, 206), "2 steel halves", "15 mm")
tag(V2(mid("b", .28, 1.8, .95, -.39)), (196, 178), "4 timber boards", "42.5 mm each", "r")
# cuts 1:10
text(336, 46, "Cut through it", 4, 1); text(W - 12, 46, "not to scale", 2.8, 0, "r", GREY)
def width(n, z):
    q = Polygon(RZ[n]).intersection(LineString([(-9, z), (9, z)])); return q.bounds[0], q.bounds[2]
CUTS = [(2.3, 86), (1.5, 147), (.45, 194)]
for z, cy in CUTS:
    cx, S = 368, 100.0; R = lambda p, d, n: (cx + S * (p[0] * d[0] + p[1] * n[0]), cy - S * (p[0] * d[1] + p[1] * n[1])); st = []
    for n in RZ:
        if not (RZ[n][:, 1].min() < z < RZ[n][:, 1].max()): continue
        a, b = width(n, z); d, m = (D1, D2) if n == "steel_blade" else ((D2 if n[-1] == "a" or n[-2] == "a" else -D2), D1)
        o0, o1 = (-.0075, .0075) if "blade" in n else ((.0075, .05) if n[-1] == "1" else (-.05, -.0075)); poly([R(p, d, m) for p in ((a, o0), (b, o0), (b, o1), (a, o1))], STEEL if "blade" in n else TIMBER, INK, .1)
    a, b = width("steel_blade", z); text(cx, cy + b * S * .71 + 8, "%.2f m above the ground: %.2f m wide" % (z, b - a), 2.6, 0, "c")
text(336, 229, "Thickness", 3.2, 1); y = 236
for a, b in (("Steel blade", "15 mm"), ("Timber blade", "42.5 + 15 + 42.5 = 100 mm")): text(336, y, a); text(362, y, b); y += 5.2
text(336, y + 5, "Heights above the ground", 3.2, 1); y += 12
for a, b in (("Timber starts, narrowest", WAIST), ("Arms start to open", KINK), ("Bottom of the V", CRO), ("Top of the arms", TOP)): text(336, y, a); text(W - 12, y, "%.2f m" % b, 2.6, 0, "r"); y += 5.2
text(12, 268, "The arms carry the four sloped beams of one 3 x 3 m square. The open V in the middle stays free under the peak.", 2.8)

# ------------------------------------------------------------ 2: the piece and how it goes together
sz = (BOX[1] - BOX[0]) * K, (BOX[3] - BOX[2]) * K; HM = (LOW + RISE) * K
page("Partial model 1:50: five columns, ten squares", "%.0f x %.0f m of canopy %d = %.0f x %.0f mm, %.0f mm high" % (BOX[1] - BOX[0], BOX[3] - BOX[2], NO, *sz, HM))
c0 = np.array([(BOX[0] + BOX[1]) / 2, (BOX[2] + BOX[3]) / 2, G0]); mv = lambda P, z: np.asarray(P) - c0 + UPZ * z
VW = View(24, 24, 12.6, 160, 226); UP = {"col": 0, "beam": 4.0, "skin": 8.6}
SC = [prism("base", mv([(BOX[0] - 1, BOX[2] - 1, G0 - .15), (BOX[1] + 1, BOX[2] - 1, G0 - .15), (BOX[1] + 1, BOX[3] + 1, G0 - .15), (BOX[0] - 1, BOX[3] + 1, G0 - .15)], 0), UPZ * .15)]
for s in MINE: SC += [p[1:] for p in column(mv([[*s["p"][:2], G0]], 0)[0])]
SC += [bar("beam", *mv(b, UP["beam"]), .10, .20) for b in BEAM] + [bar("slat", *mv(b, UP["beam"]), .05, .15) for b in SLAT]
SC += [prism(t, mv(P, UP["skin"]) - UPZ * .06, UPZ * .06) for t, P in PAN if t != "sliced"]
render(pg, SC, VW, 18)
for n, (t, a, z) in enumerate((("Roof skin", "%d solid, %d glass triangles" % (sum(t == "solid" for t, _ in PAN), sum(t == "glazed" for t, _ in PAN)), LOW + UP["skin"]), ("Beams and slats", "beams 2 x 4, slats 1 x 3 mm", LOW + UP["beam"]), ("5 columns", "7 pieces each", 2.2), ("Base", "%.0f x %.0f mm" % (sz[0] + 40, sz[1] + 40), 0))):
    y = VW(np.array([-6.8, -5.2, z]))[1]; text(12, y - 9, t, 3.2, 1); text(12, y - 4.4, a, 2.4, 0, "l", GREY)
# finished
V3 = View(24, 20, 5.0, 350, 273); render(pg, [prism("base", [p + 0 for p in SC[0][1][:4]], UPZ * .15)] + [p[1:] for s in MINE for p in column(mv([[*s["p"][:2], G0]], 0)[0])] + [bar("beam", *mv(b, 0), .10, .20) for b in BEAM] + [bar("slat", *mv(b, 0), .05, .15) for b in SLAT] + [prism(t, mv(P, 0) - UPZ * .06, UPZ * .06) for t, P in PAN if t != "sliced"], V3, 36); text(290, 241, "Finished", 4, 1)
# where it is
S = 1.42; ox, oy = 290, 38; text(ox, 34, "Where it is", 4, 1); q = lambda p: (ox + p[0] * S, oy + (24 - p[1]) * S)
for t, P in ALLP: poly([q(p) for p in P], COLR[t], WHITE if t != "sliced" else LINE, .06)
for s in SUP: pg.draw_circle(pt(q(s["p"])), .5 * MM, color=None, fill=INK)
poly([q(p) for p in EDGE], None, RED, .7)
text(ox, 80, "Your piece. All six kinds of panels of canopy 12 are in it.", 2.4, 0, "l", GREY)
for i, (k, nm) in enumerate((("peak", "Peak square"), ("flat", "Flat square"))):
    for j, (t, a) in enumerate((("solid", "solid"), ("glazed", "glass"), ("sliced", "open, slats"))):
        x, y = ox + 28 + j * 30, 89.5 + i * 7; poly([(x, y), (x + 8, y), (x + 4, y - 4)] if k == "peak" else [(x, y), (x + 5, y), (x, y - 5)], COLR[t], GREY, .1); text(x + 9, y - .6, "%d %s" % (CK[k, t], a), 2.4)
    text(ox, y - .6, nm, 2.6, 1)
text(ox, 107, "Material", 4, 1); text(318, 107, "real", 2.4, 0, "l", GREY); text(344, 107, "1:50, mm", 2.4, 0, "l", GREY); text(366, 107, "proposal", 2.4, 0, "l", GREY); y = 113
for a, b, c, d in (("Steel plates", "15 mm", "0.3", "0.5 mm card or styrene"), ("Timber boards", "42.5 mm", "0.85", "0.8 mm plywood"), ("Beams", "10 x 20 cm", "2 x 4", "2 x 4 mm strip"), ("Slats", "5 x 15 cm", "1 x 3", "1 x 3 mm strip"), ("Solid roof", "6 cm", "1.2", "1 mm card"), ("Glass roof", "6 cm", "1.2", "1 mm clear sheet"), ("Base", "", "", "3 mm board")):
    text(ox, y, a, 2.6, 1); text(318, y, b, 2.4); text(344, y, c, 2.4); text(366, y, d, 2.4); y += 5.6
text(ox, 158, "Steps", 4, 1); y = 165
STEPS = ["Print pages 3 to 9 at 100 %. Check the 100 mm line.", "Cut the parts (pages 3 to 6) or laser the DXF file.", "Glue a timber board on both sides of each steel half: 10 timber wings.", "Glue two wings onto each steel blade, square to it, from both sides.", "Cut the slots in the base (page 8), glue the 5 columns in.", "Lay the beams on the roof plan (page 7), flat ones first. Put a 4.2 mm block under each peak, then the sloped beams.", "Glue the 17 slats between the beams, tops level with them.", "Set the frame on the columns: the arms meet the sloped beams.", "Glue the triangles on top, glass last."]
for i, t in enumerate(STEPS):
    text(ox, y, str(i + 1), 2.8, 1, "l", RED); w = t.split(); l = ""
    for k in w:
        if FT[0].text_length(l + " " + k, 2.6 / CAP * MM) / MM > 108: text(ox + 6, y, l); y += 4.6; l = k
        else: l = (l + " " + k).strip()
    text(ox + 6, y, l); y += 7.0
text(12, 285, "One simplification: the ground falls %.0f mm between the columns and the roof corners differ by up to %.0f mm. That is at most %.1f mm in the model, so base, columns and flat squares are made level." % (1000 * (max(s["ground"] for s in MINE) - min(s["ground"] for s in MINE)), 1000 * (max(P[:, 2].min() for _, P in PAN) - min(P[:, 2].min() for _, P in PAN)), K * (max(P[:, 2].min() for _, P in PAN) - min(P[:, 2].min() for _, P in PAN))), 2.4, 0, "l", GREY)

# ------------------------------------------------------------ cutting parts, mm in the model, y up
CUT = []                                                                          # (page, layer, outline on the page)
def put(layer, P, dx, dy, name=""):
    Q = [(dx + p[0], dy - p[1]) for p in P]; CUT.append((len(doc), layer, Q)); f = {"STEEL": mix(STEEL, WHITE, .55), "TIMBER": mix(TIMBER, WHITE, .45), "SOLID": mix(SOLID, WHITE, .4), "GLASS": GLASS, "BASE": None}[layer.split("_")[0]]; poly(Q, f, INK, .1)
def ruler(x, y):
    line((x, y), (x + 100, y), INK, .3)
    for i in range(0, 101, 10): line((x + i, y), (x + i, y - (2.4 if i % 50 == 0 else 1.4)), INK, .2)
    text(*((x + 103, y) if x < 100 else (x, y + 4.2)), "100 mm. Measure it after printing.", 2.4)
W, H = 297.0, 210.0
def page(t, sub):
    global pg; pg = doc.new_page(width=W * MM, height=H * MM); text(9, 12, t, 4, 1); text(W - 9, 12, sub + "  |  A4, print at 100 %", 2.2, 0, "r", GREY); line((9, 14.5), (W - 9, 14.5), INK, .2)
page("Steel, true size 1:50", "5 blades (A) + 10 halves (B), %.1f mm. The small tab goes into the base" % MODEL["steel"])
ST = RZ["steel_blade"] * K; ts = "STEEL_%.1f_mm" % MODEL["steel"]; tt = "TIMBER_%.1f_mm" % MODEL["timber"]
i0 = [i for i in range(len(ST)) if abs(ST[i][1]) < 1e-9]; f0, f1 = sorted(i0, key=lambda i: ST[i][0]); assert (f0 + 1) % len(ST) == f1        # foot edge from left to right: a tab goes in here
BLADE = list(map(tuple, ST[:f0 + 1])) + [(-TAB, 0), (-TAB, -MODEL["base"]), (TAB, -MODEL["base"]), (TAB, 0)] + list(map(tuple, ST[f1:]))
for i in range(5): put(ts, BLADE if i % 2 == 0 else [(x, ST[:, 1].max() - y) for x, y in BLADE], 51 + i * 48.8, 99.5, "A")
gap = (MODEL["steel"] - .3) / 2                                                   # the model's steel is thicker than 1:50, so the halves move out a little
HALF = [(max(r * K, .15 + gap), z * K) for r, z in RZ["cross_blade_a"]]; WOOD = [(max(r * K, .15 + gap), z * K) for r, z in RZ["timber_a1"]]
for i in range(10): put(ts, HALF, 10 + i * 24, 185, "B"); text(10 + i * 24, 188.6, "", 2)
ruler(9, 198)
page("Timber, true size 1:50", "20 boards (C), %.1f mm. Grain along the arm" % MODEL["timber"])
for i in range(20): put(tt, WOOD, 10 + i % 12 * 21, 97 + 64 * (i // 12), "C")
hx, hy = 212, 146
for n, (a, b, c) in enumerate(((0, .8, TIMBER), (.8, 1.3, STEEL), (1.3, 2.1, TIMBER))): poly([(hx + a * 5, hy - 26), (hx + b * 5, hy - 26), (hx + b * 5, hy - 8), (hx + a * 5, hy - 8)], c, INK, .1)
poly([(hx - 7, hy - 30.5), (hx + 18, hy - 30.5), (hx + 18, hy - 28), (hx - 7, hy - 28)], STEEL, INK, .1)
text(hx + 21, hy - 28.4, "A", 2.4, 1); text(hx + 14, hy - 18, "C + B + C = %.1f mm" % (2 * MODEL["timber"] + MODEL["steel"]), 2.4, 1); text(hx + 14, hy - 14, "real 100 mm = 2.0 mm", 2, 0, "l", GREY); text(hx - 7, hy - 33.5, "Glued wing on the blade, from above, 5 x larger", 2, 0, "l", GREY)
ruler(9, 198)
a = 3 * K; rs = RISE * K; hx = math.hypot(a / 2, rs); n1, n2, n3, n4 = CK["flat", "solid"], CK["flat", "glazed"], CK["peak", "glazed"], CK["peak", "solid"]
half = lambda i: [(0, 0), (a, 0), (0, a)] if i % 2 == 0 else [(a, 0), (a, a), (0, a)]; o = lambda i: 1.5 * (i % 2); low = lambda i: [(0, 0), (a, 0), (a / 2, hx)] if i % 2 == 0 else [(0, hx), (a, hx), (a / 2, 0)]
for nm, la, nf, np_, th in (("Solid roof", "SOLID_1_mm", n1, n4, "1 mm card"), ("Glass roof", "GLASS_1_mm", n2, n3, "1 mm clear sheet")):
    page(nm + ", true size 1:50", "%d triangles, %s" % (nf + np_, th)); text(9, 23, "Flat squares: %d" % nf, 2.8, 1); text(9, 97, "Peak squares: %d" % np_, 2.8, 1)
    for i in range(nf): put(la, half(i), 10 + i // 2 * 64 + o(i), 89 - o(i))
    for i in range(np_): put(la, low(i), 10 + i % 5 * (a / 2 + 1.5), 132 + 36 * (i // 5)) if i < 5 else put(la, low(i - 5), 10 + (i - 5) * (a / 2 + 1.5), 168)
    ruler(9, 198)

page("Roof plan, true size 1:50", "build the frame on this plan, seen from above")
rx, ry = 28.5, 199; Q = lambda p: (rx + (p[0] - BOX[0]) * K, ry - (p[1] - BOX[2]) * K)
peaks = {tuple(np.round(P[P[:, 2].argmax(), :2], 1)) for t, P in PAN if np.ptp(P[:, 2]) > .1}; ispk = lambda p: any(np.hypot(*(np.array(k) - p[:2])) < .05 for k in peaks); node = lambda p: p if ispk(p) else np.array([round(p[0] / 3) * 3, round(p[1] / 3) * 3, p[2]])
def strip(a, b, w, f, l=INK):
    a, b = np.array(a), np.array(b); d = (b - a) / np.linalg.norm(b - a); s = np.array([-d[1], d[0]]) * w / 2; poly([a - s, b - s, b + s, a + s], f, l, .1)
KINDS = collections.Counter()
for t, P in PAN: poly([Q(p) for p in P], {"solid": mix(SOLID, WHITE, .75), "glazed": mix(GLASS, WHITE, .5), "sliced": None}[t], None)
B2 = []
for b in BEAM:
    a, e = node(b[0]), node(b[1]); k = "slope" if ispk(a) or ispk(e) else "diag" if abs(a[0] - e[0]) > .1 and abs(a[1] - e[1]) > .1 else "long" if abs(a[1] - e[1]) < .1 else "cross"; KINDS[k] += 1; B2.append((k, a, e))
for k in ("slope", "diag", "cross", "long"):
    for j, a, e in B2:
        if j == k: strip(Q(a), Q(e), 2, mix(TIMBER, WHITE, .55 if k != "slope" else .15))
for a, b in SLAT: strip(Q(a), Q(b), 1, TIMBER)
print("beams", dict(KINDS)); assert KINDS == {"slope": 20, "diag": 5, "cross": 13, "long": 14}
for p in peaks: c = Q(p); pg.draw_circle(pt(c), 3 * MM, color=RED, width=.25 * MM)
LS = math.hypot(1.5 * 2 ** .5 * K, rs); LD = 3 * 2 ** .5 * K; SC2 = sorted(collections.Counter(round(float(np.linalg.norm(b[1] - b[0])) * K, 1) for b in SLAT).items(), key=lambda t: -t[0])
runs = collections.Counter()
for yy in sorted({round(e[0][1]) for k, *e in B2 if k == "long"}): runs[round(sum(abs(e[1][0] - e[0][0]) for k, *e in B2 if k == "long" and round(e[0][1]) == yy) * K) + 2] += 1
LISTE = [(n, l, "long beams", "2 x 4") for l, n in sorted(runs.items(), reverse=True)] + [(KINDS["cross"], 3 * K - 2, "cross beams", "2 x 4"), (KINDS["diag"], LD, "flat diagonals", "2 x 4"), (KINDS["slope"], LS, "sloped beams", "2 x 4")] + [(n, l, "slats", "1 x 3") for l, n in SC2]
tot = sum(n * l for n, l, _, c in LISTE if c == "2 x 4"); print("strips", [t[:3] for t in LISTE], round(tot))
tx = 156; ruler(tx, 194); pg.draw_circle(pt((tx + 3, 150)), 3 * MM, color=RED, width=.25 * MM); text(tx + 9, 151, "Peak: %.1f mm higher than the corners" % rs, 2.4, 1)
hy = 172; line((tx, hy), (tx + 60, hy), GREY, .13); poly([(tx, hy), (tx + 30, hy - rs), (tx + 60, hy), (tx + 60, hy - 4), (tx + 30, hy - rs - 4), (tx, hy - 4)], mix(TIMBER, WHITE, .3), INK, .1); poly([(tx + 27, hy), (tx + 33, hy), (tx + 33, hy - rs), (tx + 27, hy - rs)], mix(RED, WHITE, .5), INK, .1); text(tx + 64, hy - 1, "block %.1f mm while the glue dries" % rs, 2.2)

BP = len(doc) + 1; page("Base, true size 1:50", "3 mm board, %.0f x %.0f mm" % (sz[0] + 40, sz[1] + 40))
bx, by = 28.5, 199; Q = lambda p: (bx + (p[0] - BOX[0]) * K, by - (p[1] - BOX[2]) * K); CUT.append((BP, "BASE_3_mm", [(bx - 20, by + 20), (bx + sz[0] + 20, by + 20), (bx + sz[0] + 20, by - sz[1] - 20), (bx - 20, by - sz[1] - 20)]))
poly([Q(p) for p in EDGE], None, GREY, .13, dash="[3 2] 0"); tx = 156
for i, t in enumerate(("The board is bigger than A4.", "Cut it %.0f x %.0f mm by ruler." % (sz[0] + 40, sz[1] + 40), "Dashed line = roof edge, 20 mm inside the board edge.", "Tape this page on the board, cut the 5 black slots", "through the paper, then take the paper off.", "Red = foot of the column.")): text(tx, 150 + i * 5, t, 2.4, 1 if i < 2 else 0)
for s in MINE:
    c = np.array(Q(s["p"])); e = np.array([D1[0], -D1[1]]); f = np.array([D2[0], -D2[1]]); h = MODEL["steel"] / 2; n = np.array([-e[1], e[0]])
    slot = [c - e * TAB - n * h, c + e * TAB - n * h, c + e * TAB + n * h, c - e * TAB + n * h]; poly(slot, INK, INK, .05); CUT.append((len(doc), "BASE_3_mm", [tuple(p) for p in slot]))
    for g, r in ((e, .21 * K), (f, .15 * K)): line(tuple(c - g * r), tuple(c + g * r), RED, .13)
P0, P1, P2 = [np.array(Q(s["p"])) for s in (MINE[0], MINE[1], MINE[2])]
dim((P0[0], P0[1] - 14), (P1[0], P1[1] - 14), "9 m = 180 mm"); dim((P0[0] - 10, P0[1]), (P2[0] - 10, P2[1]), "3 m = 60 mm", 2.4, "right")
ruler(tx, 194)
page("Strips, true lengths", "beams 2 x 4 mm (%.1f m in all, buy 4 of 1 m), slats 1 x 3 mm" % (tot / 1000)); y = 25
for n, l, b, c in LISTE:
    w = 2 if c == "2 x 4" else 1; poly([(9, y), (9 + l, y), (9 + l, y + w * 2), (9, y + w * 2)], mix(TIMBER, WHITE, .45), INK, .1); x = 9 + l + 4 if l < 200 else 9
    yy = y + 3 if l < 200 else y + 9; text(x, yy, "%d x %s mm" % (n, ("%.1f" % l).rstrip("0").rstrip(".")), 2.8, 1); text(x + 32, yy, b + ", " + c + " mm", 2.4, 0, "l", GREY); y += 18 if l > 200 else 14
text(9, y + 6, "The diagonals are measured to the centre of the corner. Point their ends so they fit between the other beams.", 2.4); ruler(9, 198)
A = fitz.open()
for i in (0, 1): A.new_page(width=W * MM, height=H * MM).show_pdf_page(fitz.Rect(0, 0, W * MM, H * MM), doc, i)
A.insert_pdf(doc, from_page=2); KEEP = doc; doc = A
doc.save(os.path.join(OUT, "canopy_model_kit_v4.pdf"), deflate=True, garbage=4)
for i, p in enumerate(doc): p.get_pixmap(dpi=110).save(os.path.join(OUT, "page_%d.png" % (i + 1)))

# ------------------------------------------------------------ DXF (mm) and Rhino file (mm, 1:50, real thickness / 50)
import ezdxf
dx = ezdxf.new("R2010"); dx.header["$INSUNITS"] = 4; ms = dx.modelspace(); cl = {"STEEL": 8, "TIMBER": 32, "SOLID": 33, "GLASS": 4, "BASE": 7}
off = {n: (n - 3) * 230 for n in range(3, 9)}
for pn, la, Pp in CUT:
    if la not in dx.layers: dx.layers.add(la, color=cl[la.split("_")[0]])
    ms.add_lwpolyline([(x, H - y - off[pn]) for x, y in Pp], close=True, dxfattribs={"layer": la})
dx.saveas(os.path.join(OUT, "canopy_model_cutting_v4.dxf"))
import rhino3dm as rh
f3 = rh.File3dm(); f3.Settings.ModelUnitSystem = rh.UnitSystem.Millimeters; LAY = {}
def add(layer, col, part, up=0):
    if layer not in LAY: l = rh.Layer(); l.Name = layer; l.Color = tuple(int(255 * c) for c in col) + (255,); f3.Layers.Add(l); LAY[layer] = len(f3.Layers) - 1
    m = rh.Mesh(); [m.Vertices.Add(*map(float, (p * K))) for p in part[1]]; [m.Faces.AddFace(*map(int, t)) for q in part[2] for t in q]; m.UnifyNormals() if hasattr(m, "UnifyNormals") else None; m.Unweld(0.01, True) if hasattr(m, "Unweld") else None; m.Normals.ComputeNormals()
    at = rh.ObjectAttributes(); at.LayerIndex = LAY[layer]; f3.Objects.AddMesh(m, at)
for s in MINE:
    for p in column(mv([[*s["p"][:2], G0]], 0)[0]): add("Column steel" if p[1] == "steel" else "Column timber", COLR[p[1]], p[1:])
for p in column((-10.5, 0, 0), .95, .34): add("Column taken apart, steel" if p[1] == "steel" else "Column taken apart, timber", COLR[p[1]], p[1:])
for b in BEAM: add("Beams", COLR["beam"], bar("beam", *mv(b, 0), .10, .20))
for b in SLAT: add("Slats", TIMBER, bar("slat", *mv(b, 0), .05, .15))
for t, P in PAN:
    if t != "sliced": add("Roof solid" if t == "solid" else "Roof glass", COLR[t], prism(t, mv(P, 0) - UPZ * .06, UPZ * .06))
add("Base", PAVE, SC[0]); f3.Write(os.path.join(OUT, "canopy_model_v4.3dm"), 7)

# ------------------------------------------------------------ checks
ok = []; cnt = collections.Counter(l.split("_")[0] for _, l, _ in CUT); ok.append(cnt == {"STEEL": 15, "TIMBER": 20, "SOLID": 7, "GLASS": 12, "BASE": 6}); print("parts to cut", dict(cnt))
for n in (3, 4, 5, 6):
    P = [Polygon(q) for m, l, q in CUT if m == n and not (l.startswith("BASE") and Polygon(q).area < 10)]; ov = sum(P[i].intersection(P[j]).area for i in range(len(P)) for j in range(i)); inn = all(7 < p.bounds[0] and p.bounds[2] < W - 7 and p.bounds[3] < H - 7 and p.bounds[1] > 15 for p in P); print("page", n, "overlap %.3f mm2" % ov, "inside the page", inn); ok += [ov < .01, inn, min([9.] + [P[i].distance(P[j]) for i in range(len(P)) for j in range(i)]) > .8, all(p.is_valid for p in P)]
for n in (3, 4, 5, 6):
    hit = [w[4] for w in doc[n - 1].get_text("words") for m, l, q in CUT if m == n and Polygon(q).intersects(box(w[0] / MM, w[1] / MM + .6, w[2] / MM, w[3] / MM - .6))]; print("page", n, "words on parts:", hit); ok.append(not hit)
S1 = Polygon(BLADE).bounds; ok.append(abs((S1[2] - S1[0]) / K - WID) < 1e-6 and abs(S1[3] / K - TOP) < 1e-6)
# do the arms really meet the underside of the sloped beams?
for r, z in ((RZ["steel_blade"][:, 0].max(), RZ["steel_blade"][RZ["steel_blade"][:, 0].argmax() + 1, 1]), (1.2672, TOP)): bu = LOW - .26 + RISE * (1 - r / (1.5 * 2 ** .5)); print("arm at r %.2f: %.3f, beam underside %.3f" % (r, z, bu)); ok.append(abs(bu - z) < .03)
print("RESULT ok" if all(ok) else "RESULT PROBLEM", ok)
