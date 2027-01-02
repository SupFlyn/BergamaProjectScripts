# -*- coding: utf-8 -*-
"""bergama_canopy_model_kit_v6.py (31 Dec 2026): the crossed column of the canopies in 3D + everything for a 1:50 partial model of canopy 12, the ten squares and five columns Aras marked (31 Dec 13:54 UTC: "to show all difrent kind of panels"). v3: no text on any part (Aras 14:01 UTC). v4: A4 pages (14:09 UTC). v5: new roof heights (up to 42 cm, 16:02 UTC) and new column feet (25 mm steel, 15:51 UTC): every arm and triangle is its own piece, jigs hold the heights.
python bergama_canopy_model_kit_v6.py --canopy build_input_v12/canopy12_new.json --out DIR      works when it ends with "RESULT ok"
Writes canopy_model_kit_v6.pdf (A4 landscape, ten pages, pages 3 to 10 true size), canopy_model_cutting_v6.dxf (mm, for a laser cutter), canopy_model_v6.3dm (Rhino, mm, 1:50).
v6: canopies v12 (Aras 2 Jan 2027 09:49 UTC: "Yes, build all 14"); canopy12_new.json of that version; higher arms, so the parts on pages 3 and 4 stand further apart.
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
C = json.load(open(arg("--canopy"))); assert C["canopy"] == NO; u = np.array(C["u"]); v = np.array([-u[1], u[0]]); N = np.array(C["nodes"]); m0 = np.c_[N[:, :2] @ u, N[:, :2] @ v].min(0)
def loc(p):
    p = np.asarray(p, float); q = np.c_[p[:, :2] @ u, p[:, :2] @ v] - m0; return np.c_[q, p[:, 2]]
inb = lambda P, e=.06: any(3 * a - e < P[:, 0].mean() < 3 * a + 3 + e and 3 * b - e < P[:, 1].mean() < 3 * b + 3 + e for a, b in SQS)
SUP = C["supports"]; PIE = C["pieces"]
for s in SUP: s["p"] = loc([[s["x"], s["y"], s["ground"]]])[0]
MINE = [s for s in SUP if inb(s["p"][None])]; G0 = float(np.mean([s["ground"] for s in MINE]))
L = loc(N); ALLP = [(p["type"], L[p["nodes"]]) for p in C["panels"]]; PAN = [(t, P) for t, P in ALLP if inb(P, 0)]
BEAM = [b for b in (loc(b) for b in C["beams"]) if inb(b)]; SLAT = [b for b in (loc(b) for b in C["slats"]) if inb(b, 0)]
assert len(MINE) == 5 and len(PAN) == 30 and len(BEAM) == 52 and len(SLAT) == 17
cell = lambda P: tuple((P[:, :2].mean(0) // 3).astype(int)); NIN = collections.Counter(cell(P) for _, P in ALLP); kind = lambda t, P: ("four" if NIN[cell(P)] == 4 else "two", t)
CK = collections.Counter(kind(t, P) for t, P in PAN); print("panels", dict(CK)); assert set(CK) == {kind(t, P) for t, P in ALLP}      # every kind of panel of the canopy is in the piece
MINE.sort(key=lambda s: (-round(s["p"][1], 1), s["p"][0]))
for n, s in enumerate(MINE):
    s["n"] = n + 1; s["rz"] = {p["p"]: np.array([(r, z - s["ground"]) for r, z in p["rz"]]) for p in PIE[s["id"]]}; s["d"] = {}
    for p in PIE[s["id"]]:
        q = loc(p["pts"])[:, :2] - s["p"][:2]; i = int(np.argmax([r for r, _ in p["rz"]])); d = q[i] / np.linalg.norm(q[i]); s["d"][p["p"]] = np.sign(d) / 2 ** .5      # direction of +r, always one of the two diagonals
TH = {p["m"]: p["th"] for p in PIE[MINE[0]["id"]]}; assert abs(TH["steel"] - .025) < 1e-9 and abs(TH["timber"] - .0375) < 1e-9; HS = TH["steel"] / 2
S0 = MINE[2]; RZ = S0["rz"]; tops = [P[:, 1].max() for s in MINE for n, P in s["rz"].items() if "timber" in n or n == "steel_blade"]
WID = 2 * RZ["steel_blade"][:, 0].max(); WAIST, KINK, CRO = [S0[k] - S0["ground"] for k in ("waist", "kink", "crotch")]; ZN = {tuple(np.round(p[:2], 1)): p[2] for _, P in PAN for p in P}; ZU = lambda p: ZN[tuple(np.round(p[:2], 1))] - .26 - G0      # underside of the beams over the base
HTOP = max(ZN.values()) - G0; LOW = min(ZN.values()) - G0; gdev = max(abs(s["ground"] - G0) for s in MINE)
print("arm tops %.2f to %.2f m, blade %.2f m wide, roof corners %.3f to %.3f m, ground of the columns within %.0f mm" % (min(tops), max(tops), WID, LOW, HTOP, gdev * 1000)); assert gdev * K < .3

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
D1, D2 = np.r_[MINE[2]["d"]["steel_blade"], 0], np.r_[MINE[2]["d"]["cross_blade_a"], 0]; UPZ = np.array([0, 0, 1.0])
def column(s, o, pull=0, side=0):
    """the seven pieces of one column at o; pull = halves away from the steel blade, side = timber away from its steel"""
    o = np.asarray(o, float); R = []; v3 = lambda d: np.array([d[0], d[1], 0.0]); d1 = v3(s["d"]["steel_blade"])
    f = lambda n, d, nrm, sh, t, mat: R.append((n,) + prism(mat, [o + d * r + UPZ * z + nrm * sh for r, z in s["rz"][n]], nrm * t))
    f("steel_blade", d1, v3(s["d"]["cross_blade_a"]), -HS, 2 * HS, "steel")
    for a in "ab":
        d = v3(s["d"]["cross_blade_" + a]); f("cross_blade_" + a, d, d1, -HS, 2 * HS, "steel"); R[-1][2][:] += d * pull
        for e, i in ((1, "1"), (-1, "2")): f("timber_" + a + i, d, d1 * e, HS, TH["timber"], "timber"); R[-1][2][:] += d * pull + d1 * e * side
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
page("The column: a cross of two blades", "Canopy %d, column %s, real sizes, new foot and new roof heights" % (NO, S0["id"]))
text(12, 33, "Not half and half. Steel goes through both blades. Timber covers only one of them, from %.2f m up." % WAIST, 3.2, 1)
AZ = 20 if D1[0] * D1[1] > 0 else -70; text(12, 46, "Whole", 4, 1)
V1 = View(AZ, 14, 39.0, 92, 240); render(pg, [p[1:] for p in column(S0, (0, 0, 0))], V1)

V2 = View(AZ, 14, 28.0, 252, 214); EX = column(S0, (0, 0, 0), .95, .34); render(pg, [p[1:] for p in EX], V2)
text(178, 46, "Taken apart: 7 pieces", 4, 1)
mid = lambda n, r, z, pull=0, side=0: {"s": D1 * r + UPZ * z, "a": D2 * (r + pull) + UPZ * z + D1 * side, "b": -D2 * (r + pull) + UPZ * z + D1 * side}[n]
tag(V1(mid("s", 1.05, 2.98)), (140, 150), "Steel blade", "one plate, 25 mm"); tag(V1(mid("a", .16, 1.2, 0, .05)), (116, 192), "Timber blade", "steel inside, 100 mm thick"); tag(V1(mid("s", .13, .45)), (116, 218), "Only steel below %.2f m" % WAIST, "timber starts above")
x = 20; g = V1((0, 0, 0))[1]
P = V2(mid("s", .12, .5)); tag(P, (268, 232), "1 steel blade", "25 mm, one piece, %.2f m wide" % WID)
P = V2(mid("b", .1, .5, .95)); tag(P, (P[0] + 14, 206), "2 steel halves", "25 mm")
P = V2(mid("a", .16, 1.3, .95, -.39)); tag(P, (196, 190), "4 timber boards", "37.5 mm each", "r")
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
        o0, o1 = (-HS, HS) if "blade" in n else ((HS, .05) if n[-1] == "1" else (-.05, -HS)); poly([R(p, d, m) for p in ((a, o0), (b, o0), (b, o1), (a, o1))], STEEL if "blade" in n else TIMBER, INK, .1)
    a, b = width("steel_blade", z); text(cx, cy + b * S * .71 + 8, "%.2f m above the ground: %.2f m wide" % (z, b - a), 2.6, 0, "c")
text(336, 229, "Thickness", 3.2, 1); y = 236
for a, b in (("Steel blade", "25 mm"), ("Timber blade", "37.5 + 25 + 37.5 = 100 mm")): text(336, y, a); text(362, y, b); y += 5.2
text(336, y + 5, "Heights above the ground", 3.2, 1); y += 12
for a, b in (("Timber starts, narrowest", WAIST), ("Arms start to open", KINK), ("Bottom of the V", CRO), ("Top of the arms, lowest", min(tops)), ("Top of the arms, highest", max(tops))): text(336, y, a); text(W - 12, y, "%.2f m" % b, 2.6, 0, "r"); y += 5.2
text(12, 268, "The arms carry the four sloped beams of one 3 x 3 m square. The four arms end at different heights, because each roof corner has its own height.", 2.8)

# ------------------------------------------------------------ 2: the piece and how it goes together
sz = (BOX[1] - BOX[0]) * K, (BOX[3] - BOX[2]) * K; HM = HTOP * K
page("Partial model 1:50: five columns, ten squares", "%.0f x %.0f m of canopy %d = %.0f x %.0f mm, %.0f mm high" % (BOX[1] - BOX[0], BOX[3] - BOX[2], NO, *sz, HM))
c0 = np.array([(BOX[0] + BOX[1]) / 2, (BOX[2] + BOX[3]) / 2, G0]); mv = lambda P, z: np.asarray(P) - c0 + UPZ * z
VW = View(24, 24, 12.6, 160, 226); UP = {"col": 0, "beam": 4.0, "skin": 8.6}
SC = [prism("base", mv([(BOX[0] - 1, BOX[2] - 1, G0 - .15), (BOX[1] + 1, BOX[2] - 1, G0 - .15), (BOX[1] + 1, BOX[3] + 1, G0 - .15), (BOX[0] - 1, BOX[3] + 1, G0 - .15)], 0), UPZ * .15)]
for s in MINE: SC += [p[1:] for p in column(s, mv([[*s["p"][:2], G0]], 0)[0])]
SC += [bar("beam", *mv(b, UP["beam"]), .10, .20) for b in BEAM] + [bar("slat", *mv(b, UP["beam"]), .05, .15) for b in SLAT]
SC += [prism(t, mv(P, UP["skin"]) - UPZ * .06, UPZ * .06) for t, P in PAN if t != "sliced"]
render(pg, SC, VW, 18)
for n, (t, a, z) in enumerate((("Roof skin", "%d solid, %d glass triangles" % (sum(t == "solid" for t, _ in PAN), sum(t == "glazed" for t, _ in PAN)), LOW + UP["skin"]), ("Beams and slats", "beams 2 x 4, slats 1 x 3 mm", LOW + UP["beam"]), ("5 columns", "7 pieces each", 2.2), ("Base", "%.0f x %.0f mm" % (sz[0] + 40, sz[1] + 40), 0))):
    y = VW(np.array([-6.8, -5.2, z]))[1]; text(12, y - 9, t, 3.2, 1); text(12, y - 4.4, a, 2.4, 0, "l", GREY)
# finished
V3 = View(24, 20, 5.0, 350, 273); render(pg, [prism("base", [p + 0 for p in SC[0][1][:4]], UPZ * .15)] + [p[1:] for s in MINE for p in column(s, mv([[*s["p"][:2], G0]], 0)[0])] + [bar("beam", *mv(b, 0), .10, .20) for b in BEAM] + [bar("slat", *mv(b, 0), .05, .15) for b in SLAT] + [prism(t, mv(P, 0) - UPZ * .06, UPZ * .06) for t, P in PAN if t != "sliced"], V3, 36); text(290, 241, "Finished", 4, 1)
# where it is
S = 1.42; ox, oy = 290, 38; text(ox, 34, "Where it is", 4, 1); q = lambda p: (ox + p[0] * S, oy + (24 - p[1]) * S)
for t, P in ALLP: poly([q(p) for p in P], COLR[t], WHITE if t != "sliced" else LINE, .06)
for s in SUP: pg.draw_circle(pt(q(s["p"])), .5 * MM, color=None, fill=INK)
poly([q(p) for p in EDGE], None, RED, .7)
text(ox, 80, "Your piece. All six kinds of panels of canopy 12 are in it.", 2.4, 0, "l", GREY)
for i, (k, nm) in enumerate((("four", "In 4 parts"), ("two", "In 2 parts"))):
    for j, (t, a) in enumerate((("solid", "solid"), ("glazed", "glass"), ("sliced", "open, slats"))):
        x, y = ox + 28 + j * 30, 89.5 + i * 7; poly([(x, y), (x + 8, y), (x + 4, y - 4)] if k == "four" else [(x, y), (x + 5, y), (x, y - 5)], COLR[t], GREY, .1); text(x + 9, y - .6, "%d %s" % (CK[k, t], a), 2.4)
    text(ox, y - .6, nm, 2.6, 1)
text(ox, 107, "Material", 4, 1); text(318, 107, "real", 2.4, 0, "l", GREY); text(344, 107, "1:50, mm", 2.4, 0, "l", GREY); text(366, 107, "proposal", 2.4, 0, "l", GREY); y = 113
for a, b, c, d in (("Steel plates", "25 mm", "0.5", "0.5 mm card or styrene"), ("Timber boards", "37.5 mm", "0.75", "0.8 mm plywood"), ("Beams", "10 x 20 cm", "2 x 4", "2 x 4 mm strip"), ("Slats", "5 x 15 cm", "1 x 3", "1 x 3 mm strip"), ("Solid roof", "6 cm", "1.2", "1 mm card"), ("Glass roof", "6 cm", "1.2", "1 mm clear sheet"), ("Base", "", "", "3 mm board")):
    text(ox, y, a, 2.6, 1); text(318, y, b, 2.4); text(344, y, c, 2.4); text(366, y, d, 2.4); y += 5.6
text(ox, 158, "Steps", 4, 1); y = 165
STEPS = ["Print pages 3 to 10 at 100 %. Check the 100 mm line.", "Cut the parts (pages 3 to 6, 10) or laser the DXF. Pencil the number from beside each part on it.", "Glue two equal timber boards on each steel half: 10 timber wings.", "Glue wings a and b of the same number onto blade A, square to it.", "Cut the slots in the base (page 8). Glue the columns in: number, dot and a / b must match.", "Stand the jigs (page 10) on the roof plan (page 7). They hold every corner at its height.", "Lay the beams on the jigs and glue them, then the 17 slats.", "Lift the frame off the jigs and set it on the columns.", "Glue the triangles on top by number, glass last."]
for i, t in enumerate(STEPS):
    text(ox, y, str(i + 1), 2.8, 1, "l", RED); w = t.split(); l = ""
    for k in w:
        if FT[0].text_length(l + " " + k, 2.6 / CAP * MM) / MM > 108: text(ox + 6, y, l); y += 4.6; l = k
        else: l = (l + " " + k).strip()
    text(ox + 6, y, l); y += 6.4
text(12, 285, "One simplification: the base is flat. The real ground under the five columns differs by up to %.0f mm, under %.1f mm in the model." % (1000 * (max(s["ground"] for s in MINE) - min(s["ground"] for s in MINE)), .5), 2.4, 0, "l", GREY)

# ------------------------------------------------------------ cutting parts, mm in the model, y up
CUT = []                                                                          # (page, layer, outline on the page)
def put(layer, P, dx, dy, name=""):
    Q = [(dx + p[0], dy - p[1]) for p in P]; CUT.append((len(doc), layer, Q)); f = {"STEEL": mix(STEEL, WHITE, .55), "TIMBER": mix(TIMBER, WHITE, .45), "SOLID": mix(SOLID, WHITE, .4), "GLASS": GLASS, "BASE": None, "JIG": rgb("EBC8A8")}[layer.split("_")[0]]; poly(Q, f, INK, .1)
def ruler(x, y):
    line((x, y), (x + 100, y), INK, .3)
    for i in range(0, 101, 10): line((x + i, y), (x + i, y - (2.4 if i % 50 == 0 else 1.4)), INK, .2)
    text(*((x + 103, y) if x < 100 else (x, y + 4.2)), "100 mm. Measure it after printing.", 2.4)
W, H = 297.0, 210.0
def page(t, sub):
    global pg; pg = doc.new_page(width=W * MM, height=H * MM); text(9, 12, t, 4, 1); text(W - 9, 12, sub + "  |  A4, print at 100 %", 2.2, 0, "r", GREY); line((9, 14.5), (W - 9, 14.5), INK, .2)
page("Steel, true size 1:50", "5 blades (A) + 10 halves (B), %.1f mm. The small tab goes into the base" % MODEL["steel"])
ts = "STEEL_%.1f_mm" % MODEL["steel"]; tt = "TIMBER_%.1f_mm" % MODEL["timber"]
def blade(s):
    T = s["rz"]["steel_blade"] * K; i0 = sorted([i for i in range(len(T)) if abs(T[i][1]) < 1e-9], key=lambda i: T[i][0]); assert i0[0] + 1 == i0[1] or (i0[0] + 1) % len(T) == i0[1]
    return list(map(tuple, T[:i0[0] + 1])) + [(-TAB, 0), (-TAB, -MODEL["base"]), (TAB, -MODEL["base"]), (TAB, 0)] + list(map(tuple, T[i0[1]:]))
for i, s in enumerate(MINE):
    B_, t = blade(s), s["rz"]["steel_blade"][:, 1].max() * K; up = i % 2 == 0; cx, cy = 50.5 + i * 49, (16 + t if up else 19 + t)
    put(ts, B_ if up else [(-x, t - y) for x, y in B_], cx, cy); y = cy - 72 if up else cy - (t - 72); sg = 1 if up else -1
    text(cx, y + 1, str(s["n"]), 3.2, 1, "c"); pg.draw_circle(pt((cx + sg * 8, y)), .9 * MM, color=None, fill=RED)
gap = MODEL["steel"] / 2
def half(P): return [(max(r * K, gap), z * K) for r, z in P]
WG = [(s, a) for s in MINE for a in "ab"]
for i, (s, a) in enumerate(WG): put(ts, half(s["rz"]["cross_blade_" + a]), 10 + i * 24, 199); text(10 + i * 24 + 7, 196.5, "%d%s" % (s["n"], a), 2.6, 1)
ruler(9, 205.5); text(180, 205.5, "Number and red dot = place on the base, page 8", 2.4)

page("Timber, true size 1:50", "20 boards (C), %.1f mm, two of each number. Grain along the arm" % MODEL["timber"])
for i in range(20):
    s, a = WG[i // 2]; assert np.abs(s["rz"]["timber_%s1" % a] - s["rz"]["timber_%s2" % a]).max() < 1e-6; x, y = 10 + i % 10 * 26.3, 105.5 + 72 * (i // 10); put(tt, half(s["rz"]["timber_%s1" % a]), x, y); text(x + 6.5, y - 19, "%d%s" % (s["n"], a), 2.4, 1)
hx, hy = 200, 203
for n, (a, b, c) in enumerate(((0, .8, TIMBER), (.8, 1.3, STEEL), (1.3, 2.1, TIMBER))): poly([(hx + a * 5, hy - 26), (hx + b * 5, hy - 26), (hx + b * 5, hy - 8), (hx + a * 5, hy - 8)], c, INK, .1)
poly([(hx - 7, hy - 30.5), (hx + 18, hy - 30.5), (hx + 18, hy - 28), (hx - 7, hy - 28)], STEEL, INK, .1)
text(hx + 21, hy - 28.4, "A", 2.4, 1); text(hx + 14, hy - 18, "C + B + C = %.1f mm" % (2 * MODEL["timber"] + MODEL["steel"]), 2.4, 1); text(hx + 14, hy - 14, "real 100 mm = 2.0 mm", 2, 0, "l", GREY); text(hx - 7, hy - 33.5, "Glued wing on the blade, from above, 5 x larger", 2, 0, "l", GREY)
ruler(9, 198)
TRI = []
for t in ("solid", "glazed"):
    q = [P for tt_, P in PAN if tt_ == t]; q.sort(key=lambda P: (-(P[:, 1].mean() // 3), P[:, 0].mean() // 3, P[:, 0].mean()))
    TRI += [("%s%d" % (t[0].upper(), i + 1), t, P) for i, P in enumerate(q)]
def flat(P):
    """true shape of a sloped triangle, turned as it lies on the roof plan"""
    n = np.cross(P[1] - P[0], P[2] - P[0]); n = n / np.linalg.norm(n) * np.sign(n[2]); e = np.array([1.0, 0, 0]); e = e - n * (e @ n); e = e / np.linalg.norm(e); f = np.cross(n, e); q = np.c_[(P - P[0]) @ e, (P - P[0]) @ f] * K; q = q - q.min(0)
    for i in range(3): assert abs(np.linalg.norm(q[i] - q[i - 1]) - np.linalg.norm(P[i] - P[i - 1]) * K) < 1e-6
    return q
for nm, la, t, th in (("Solid roof", "SOLID_1_mm", "solid", "1 mm card"), ("Glass roof", "GLASS_1_mm", "glazed", "1 mm clear sheet")):
    T_ = [(n, flat(P)) for n, k, P in TRI if k == t]; page(nm + ", true size 1:50", "%d triangles, %s. Every one is different, they lie as on the roof plan, seen from above" % (len(T_), th))
    big = [a for a in T_ if np.ptp(a[1], 0).min() > 45]; tall = [a for a in T_ if np.ptp(a[1], 0)[0] < 45]; wide = [a for a in T_ if np.ptp(a[1], 0)[1] < 45]; x, y = 10, 82; k2 = 0
    for n, q in big + tall + wide:
        w, h = np.ptp(q, 0)
        if (n, 1) and x + w > 287: x, y = 10, y + 67
        if any(n == a[0] for a in wide): put(la, q, x, y - (33 if k2 % 2 == 0 else 0)); yb = y - (33 if k2 % 2 == 0 else 0); xb = x; k2 += 1; x += (w + 4) if k2 % 2 == 0 else 0
        else: put(la, q, x, y); yb, xb = y, x; x += w + 4
        free = max(((sx, sy) for sx in (0, 1) for sy in (0, 1)), key=lambda c_: (round(min(np.linalg.norm(p - np.array([c_[0] * w, c_[1] * h])) for p in q) / 5), -c_[0], c_[1]))      # corner of the box without a corner of the triangle
        text(xb + (free[0] * w), yb - free[1] * h + (3 if free[1] else -.8), n, 2.8, 1, "r" if free[0] else "l")
    ruler(9, 198)

page("Roof plan, true size 1:50", "stand the jigs J1 to J4 on the lines and the posts on the crossings")
rx, ry = 28.5, 199; Q = lambda p: (rx + (p[0] - BOX[0]) * K, ry - (p[1] - BOX[2]) * K)
peaks = {tuple(np.round(s["p"][:2], 1)) for s in MINE}; ispk = lambda p: any(np.hypot(*(np.array(k) - p[:2])) < .05 for k in peaks); node = lambda p: p if ispk(p) else np.array([round(p[0] / 3) * 3, round(p[1] / 3) * 3, p[2]])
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
up5 = lambda x: math.ceil(x * 2 - 1e-6) / 2; ln = lambda k: up5(max(float(np.linalg.norm(b - a)) for j, a, b in B2 if j == k) * K); LS, LD = ln("slope"), ln("diag")
SC2 = sorted(collections.Counter(up5(float(np.linalg.norm(b[1][:2] - b[0][:2])) * K) for b in SLAT).items(), key=lambda t: -t[0])
LISTE = [(KINDS["long"], ln("long"), "beams along the jigs", "2 x 4")] + [(KINDS["cross"], ln("cross") - 2, "cross beams", "2 x 4"), (KINDS["diag"], LD, "long diagonals", "2 x 4"), (KINDS["slope"], LS, "short diagonals", "2 x 4")] + [(n, l, "slats", "1 x 3") for l, n in SC2]
tot = sum(n * l for n, l, _, c in LISTE if c == "2 x 4"); print("strips", [t[:3] for t in LISTE], round(tot))
for n, k, P in TRI:
    c = Q(P.mean(0)); text(c[0], c[1] + 1, n, 2.8, 1, "c")
YL = [15, 12, 9, 6]
for i, yy in enumerate(YL): text(12, Q((18, yy))[1] + 1, "J%d" % (i + 1), 2.8, 1, "l", RED)
for s in MINE: c = Q(s["p"]); text(c[0] + 4.2, c[1] + 1, "P%d" % s["n"], 2.6, 1, "l", RED)
tx = 156; ruler(tx, 194)
for i, t in enumerate(("Red J = jig under this line, red P = post under this crossing.", "S = solid, G = glass. White = open, only slats.", "The roof corners differ by up to %.1f mm." % ((HTOP - LOW) * K))): text(tx, 152 + i * 5, t, 2.4)

BP = len(doc) + 1; page("Base, true size 1:50", "3 mm board, %.0f x %.0f mm" % (sz[0] + 40, sz[1] + 40))
bx, by = 28.5, 199; Q = lambda p: (bx + (p[0] - BOX[0]) * K, by - (p[1] - BOX[2]) * K); CUT.append((BP, "BASE_3_mm", [(bx - 20, by + 20), (bx + sz[0] + 20, by + 20), (bx + sz[0] + 20, by - sz[1] - 20), (bx - 20, by - sz[1] - 20)]))
poly([Q(p) for p in EDGE], None, GREY, .13, dash="[3 2] 0"); tx = 156
for i, t in enumerate(("The board is bigger than A4.", "Cut it %.0f x %.0f mm by ruler." % (sz[0] + 40, sz[1] + 40), "Dashed line = roof edge, 20 mm inside the board edge.", "Tape this page on the board, cut the 5 black slots", "through the paper, then take the paper off.", "Red = foot of the column. Dot = arm with the dot, a and b = wings.")): text(tx, 150 + i * 5, t, 2.4, 1 if i < 2 else 0)
for s in MINE:
    c = np.array(Q(s["p"])); e = s["d"]["steel_blade"] * [1, -1]; f = s["d"]["cross_blade_a"] * [1, -1]; h = MODEL["steel"] / 2; n = np.array([-e[1], e[0]])
    slot = [c - e * TAB - n * h, c + e * TAB - n * h, c + e * TAB + n * h, c - e * TAB + n * h]; poly(slot, INK, INK, .05); CUT.append((len(doc), "BASE_3_mm", [tuple(p) for p in slot]))
    for g, r in ((e, .30 * K), (f, .2143 * K)): line(tuple(c - g * r), tuple(c + g * r), RED, .13)
    text(c[0] - 9, c[1] + 1, str(s["n"]), 3.2, 1, "c"); pg.draw_circle(pt(c + e * 9), .9 * MM, color=None, fill=RED)
    for w_, l_ in ((f, "a"), (-f, "b")): text(*(c + w_ * 7.5 + [0, .9]), l_, 2.6, 1, "c")
P0, P1, P2 = [np.array(Q(s["p"])) for s in (MINE[0], MINE[1], MINE[2])]
dim((P0[0], P0[1] - 14), (P1[0], P1[1] - 14), "9 m = 180 mm"); dim((P0[0] - 16, P0[1]), (P2[0] - 16, P2[1]), "3 m = 60 mm", 2.4, "right")
ruler(tx, 194)
page("Strips, true lengths", "longest one of each kind, trim to fit. Beams 2 x 4 mm (%.1f m in all, buy 4 of 1 m), slats 1 x 3 mm" % (tot / 1000)); y = 25
for n, l, b, c in LISTE:
    w = 2 if c == "2 x 4" else 1; poly([(9, y), (9 + l, y), (9 + l, y + w * 2), (9, y + w * 2)], mix(TIMBER, WHITE, .45), INK, .1); x = 9 + l + 4 if l < 200 else 9
    yy = y + 3 if l < 200 else y + 9; text(x, yy, "%d x %s mm" % (n, ("%.1f" % l).rstrip("0").rstrip(".")), 2.8, 1); text(x + 32, yy, b + ", " + c + " mm", 2.4, 0, "l", GREY); y += 18 if l > 200 else 14
text(9, y + 6, "The diagonals are measured to the centre of the corner. Point their ends so they fit between the other beams.", 2.4); ruler(9, 198)
page("Jigs, true size 1:50", "4 strips J + 5 posts P, 1 mm card. They hold the frame while you glue, they are not part of the model"); FLOOR = 10.0; U0 = min(ZU(p) for _, P in PAN for p in P); JIG = {}
for i, yy in enumerate(YL):
    X_ = sorted(x for x, y in ZN if abs(y - yy) < .01 and abs(x % 3) < .01); P = [((x - BOX[0]) * K, FLOOR + (ZU((x, yy)) - U0) * K) for x in X_]; JIG[i + 1] = P
    put("JIG_1_mm", [(0, 0)] + [(P[-1][0], 0)] + P[::-1], 24, 46 + i * 30); text(10, 42 + i * 30, "J%d" % (i + 1), 3.2, 1, "l", RED)
for i, s in enumerate(MINE): h = FLOOR + (ZU(s["p"]) - U0) * K; put("JIG_1_mm", [(0, 0), (6, 0), (6, h), (0, h)], 36 + i * 30, 172); text(24 + i * 30, 168, "P%d" % s["n"], 3.2, 1, "l", RED)
text(10, 182, "Left end of J = left end of its line on the plan. Lowest corner stands %.0f mm over the plan." % FLOOR, 2.4); ruler(9, 198)
A = fitz.open()
for i in (0, 1): A.new_page(width=W * MM, height=H * MM).show_pdf_page(fitz.Rect(0, 0, W * MM, H * MM), doc, i)
A.insert_pdf(doc, from_page=2); KEEP = doc; doc = A
doc.save(os.path.join(OUT, "canopy_model_kit_v6.pdf"), deflate=True, garbage=4)
for i, p in enumerate(doc): p.get_pixmap(dpi=110).save(os.path.join(OUT, "page_%d.png" % (i + 1)))

# ------------------------------------------------------------ DXF (mm) and Rhino file (mm, 1:50, real thickness / 50)
import ezdxf
dx = ezdxf.new("R2010"); dx.header["$INSUNITS"] = 4; ms = dx.modelspace(); cl = {"STEEL": 8, "TIMBER": 32, "SOLID": 33, "GLASS": 4, "BASE": 7, "JIG": 30}
off = {n: (n - 3) * 230 for n in range(3, 11)}
for pn, la, Pp in CUT:
    if la not in dx.layers: dx.layers.add(la, color=cl[la.split("_")[0]])
    ms.add_lwpolyline([(x, H - y - off[pn]) for x, y in Pp], close=True, dxfattribs={"layer": la})
dx.saveas(os.path.join(OUT, "canopy_model_cutting_v6.dxf"))
import rhino3dm as rh
f3 = rh.File3dm(); f3.Settings.ModelUnitSystem = rh.UnitSystem.Millimeters; LAY = {}
def add(layer, col, part, up=0):
    if layer not in LAY: l = rh.Layer(); l.Name = layer; l.Color = tuple(int(255 * c) for c in col) + (255,); f3.Layers.Add(l); LAY[layer] = len(f3.Layers) - 1
    m = rh.Mesh(); [m.Vertices.Add(*map(float, (p * K))) for p in part[1]]; [m.Faces.AddFace(*map(int, t)) for q in part[2] for t in q]; m.UnifyNormals() if hasattr(m, "UnifyNormals") else None; m.Unweld(0.01, True) if hasattr(m, "Unweld") else None; m.Normals.ComputeNormals()
    at = rh.ObjectAttributes(); at.LayerIndex = LAY[layer]; f3.Objects.AddMesh(m, at)
for s in MINE:
    for p in column(s, mv([[*s["p"][:2], G0]], 0)[0]): add("Column steel" if p[1] == "steel" else "Column timber", COLR[p[1]], p[1:])
for p in column(S0, (-10.5, 0, 0), .95, .34): add("Column taken apart, steel" if p[1] == "steel" else "Column taken apart, timber", COLR[p[1]], p[1:])
for b in BEAM: add("Beams", COLR["beam"], bar("beam", *mv(b, 0), .10, .20))
for b in SLAT: add("Slats", TIMBER, bar("slat", *mv(b, 0), .05, .15))
for t, P in PAN:
    if t != "sliced": add("Roof solid" if t == "solid" else "Roof glass", COLR[t], prism(t, mv(P, 0) - UPZ * .06, UPZ * .06))
add("Base", PAVE, SC[0]); f3.Write(os.path.join(OUT, "canopy_model_v6.3dm"), 7)

# ------------------------------------------------------------ checks
ok = []; cnt = collections.Counter(l.split("_")[0] for _, l, _ in CUT); ok.append(cnt == {"STEEL": 15, "TIMBER": 20, "SOLID": 7, "GLASS": 12, "BASE": 6, "JIG": 9}); print("parts to cut", dict(cnt))
for n in (3, 4, 5, 6, 10):
    P = [Polygon(q) for m, l, q in CUT if m == n and not (l.startswith("BASE") and Polygon(q).area < 10)]; ov = sum(P[i].intersection(P[j]).area for i in range(len(P)) for j in range(i)); inn = all(7 < p.bounds[0] and p.bounds[2] < W - 7 and p.bounds[3] < H - 7 and p.bounds[1] > 15 for p in P); print("page", n, "overlap %.3f mm2" % ov, "inside the page", inn); ok += [ov < .01, inn, min([9.] + [P[i].distance(P[j]) for i in range(len(P)) for j in range(i)]) > .8, all(p.is_valid for p in P)]
for n in (3, 4, 5, 6, 10):
    hit = [w[4] for w in doc[n - 1].get_text("words") for m, l, q in CUT if m == n and Polygon(q).intersects(box(w[0] / MM, w[1] / MM + .6, w[2] / MM, w[3] / MM - .6))]; print("page", n, "words on parts:", hit); ok.append(not hit)
gapm = 0
for s in MINE:
    for n, sg in (("steel_blade", 1), ("steel_blade", -1), ("timber_a1", 1), ("timber_b1", 1)):
        d = s["d"][n] * sg; corner = s["p"][:2] + d * 1.5 * 2 ** .5; zc, ze = ZU(s["p"]), ZU(np.round(corner, 1)); T = [(r * sg, z) for r, z in s["rz"][n] if r * sg > 1.2]
        for lim in (max(r for r, _ in T), 1.25): r_, z_ = max((t for t in T if abs(t[0] - lim) < .05), key=lambda t: t[1]); gapm = max(gapm, abs(zc + (ze - zc) * r_ / (1.5 * 2 ** .5) - z_ - (s["ground"] - G0)))
print("arms against the underside of the beams: at most %.0f mm off = %.2f mm in the model" % (gapm * 1000, gapm * K)); ok.append(gapm * K < .5)
print("RESULT ok" if all(ok) else "RESULT PROBLEM", ok)
