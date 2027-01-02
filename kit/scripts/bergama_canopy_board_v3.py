# -*- coding: utf-8 -*-
"""bergama_canopy_board_v3.py (31 Dec 2026): one board about ONE canopy as it is built now (Aras 31 Dec 13:15 + 13:19 UTC: pattern logic, shape, dimensions, what is under it, m2, height, column, section).
python bergama_canopy_board_v3.py --canopies build_input_v12 --seats block_seats.json --site geo_site_ground_up29.pkl.xz --objects objects_places.json --data kit/Data --out DIR      works when it ends with "RESULT ok"
v2: canopies v08 = every roof corner at its own height (up to 42 cm, Aras 31 Dec 16:02 UTC), 25 mm steel and wider feet (15:51 UTC). Canopy 12. Every shape and figure is read or calculated from these files. A1 landscape. Needs PyMuPDF, shapely, numpy.
v3: canopies v12 (folds both ways, every line its own height, Aras 2 Jan 2027 09:49 UTC: "Yes, build all 14")."""
import collections, io, json, lzma, math, os, pickle, sys, warnings
warnings.filterwarnings("ignore")
import fitz
import numpy as np
import shapely
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
OUT = arg("--out", "."); NO = 12; W, H = 841.0, 594.0; MM, CAP = 72 / 25.4, .716
rgb = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
INK, GREY, WHITE, LINE = rgb("171614"), rgb("7B7C79"), (1, 1, 1), rgb("B4B4B4")
DECK, PAVE, QUAY, LAWN, WATER, BIKE, STONE = rgb("D3BFA9"), rgb("EDEBE6"), rgb("D7D7D7"), rgb("C1C7BB"), rgb("BAC9CE"), rgb("EBC8A8"), rgb("B4B4B4")
SOLID, GLASS, SLAT, TIMBER, STEEL, SEAT = rgb("A89F8E"), rgb("CFE0E6"), rgb("FBF6EC"), rgb("C69666"), rgb("7B7C79"), rgb("B8483A")
FN = {0: "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", 1: "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"}
FT = {k: fitz.Font(fontfile=v) for k, v in FN.items()}
mix = lambda a, b, t: tuple(p + (q - p) * t for p, q in zip(a, b))

# ------------------------------------------------------------ data in the canopy's own metres: x along the rows, y across
D = arg("--canopies"); ld = lambda n: json.load(open(os.path.join(D, n)))
ALL = ld("canopy_roofs.json")["canopies"]; C = [c for c in ALL if c["canopy"] == NO][0]
u = np.array(C["u"]); v = np.array([-u[1], u[0]]); N = np.array(C["nodes"]); m0 = np.c_[N[:, :2] @ u, N[:, :2] @ v].min(0)
def loc(p):
    p = np.asarray(p, float).reshape(-1, len(p[0])); q = np.c_[p[:, :2] @ u, p[:, :2] @ v] - m0
    return np.c_[q, p[:, 2]] if p.shape[1] > 2 else q
L = loc(N); PAN = [(p["type"], L[p["nodes"]]) for p in C["panels"]]; BEAM = [loc(b) for b in C["beams"]]; SLATS = [loc(b) for b in C["slats"]]
ROOF = unary_union([Polygon(p[:, :2]) for _, p in PAN]).buffer(.02, join_style=2).buffer(-.02, join_style=2)
SUP = [s for s in ld("support_list.json")["supports"] if s["canopy"] == NO]; PIE = ld("support_pieces.json"); SP = loc([[s["x"], s["y"]] for s in SUP]); TS, TT = [{q["th"] for s in SUP for q in PIE[s["id"]] if q["k"] == "plate" and q["m"] == m} for m in ("steel", "timber")]; assert len(TS) == 1 and len(TT) == 1; TS, TT = TS.pop(), TT.pop()
SQ = collections.defaultdict(list)
for t, p in PAN: SQ[tuple((p[:, :2].mean(0) // 3).astype(int))].append((t, p))
area = collections.Counter()
for t, p in PAN: area[t] += Polygon(p[:, :2]).area
TOT = sum(area.values()); NX = sum(len(q) == 4 for q in SQ.values()); ND = len(SQ) - NX
hc = [k["beam_underside"] - s["ground"] for s in SUP for k in s["corners"]]
B = json.load(open(arg("--seats"))); TAB, BEN = loc(B["tables_with_chairs"]), loc(B["benches"])
FL = []
for o in json.load(open(arg("--objects"))):
    q = loc([[o["x"] + 30300, o["y"] + 31800]])[0]
    if o["layer"] == "BGA Greenery" and Point(q).within(ROOF): FL.append(q)
# ground from the site model: top surface on a 0.2 m grid, and the outlines per material
X0, X1, Y0, Y1, ST = -8.0, 86.0, -6.0, 30.0, .2
xs, ys = np.arange(X0 + ST / 2, X1, ST), np.arange(Y0 + ST / 2, Y1, ST); Z = np.full((len(ys), len(xs)), -9.0); M = np.full(Z.shape, "", object)
for e in pickle.load(lzma.open(arg("--site")))["el"]:
    if "Water" in e["layer"] and "winter" not in e["layer"]: continue
    if e["type"] == "Railing": continue
    for b in e["bodies"]:
        if not b["vertices"]: continue
        V = np.array([[q["x"] + 30300, q["y"] + 31800, q["z"]] for q in b["vertices"]]); l = loc(V)
        if l[:, 0].max() < X0 or l[:, 0].min() > X1 or l[:, 1].max() < Y0 or l[:, 1].min() > Y1: continue
        for q in b["polygons"]:
            P = l[q["vertexIds"]]
            if len(P) < 3 or P[:, 0].max() < X0 or P[:, 0].min() > X1 or P[:, 1].max() < Y0 or P[:, 1].min() > Y1: continue
            n = np.cross(P[1] - P[0], P[2] - P[0]); g = Polygon(P[:, :2])
            if abs(n[2]) < 1e-9 or not g.is_valid or g.area < 1e-6: continue
            ix = np.where((xs >= P[:, 0].min()) & (xs <= P[:, 0].max()))[0]; iy = np.where((ys >= P[:, 1].min()) & (ys <= P[:, 1].max()))[0]
            if not len(ix) or not len(iy): continue
            gx, gy = np.meshgrid(xs[ix], ys[iy]); z = P[0, 2] - (n[0] * (gx - P[0, 0]) + n[1] * (gy - P[0, 1])) / n[2]; I = np.ix_(iy, ix); w = shapely.contains_xy(g, gx, gy) & (z > Z[I])
            a = Z[I]; a[w] = z[w]; Z[I] = a; a = M[I]; a[w] = e["mat"] or ""; M[I] = a
GR = [("Timber deck", DECK, ("timber deck",)), ("Paving", PAVE, ("concrete pavers",)), ("Quay paving", QUAY, ("quay paving",)), ("Lawn", LAWN, ("park green", "Bergama ground")), ("Water", WATER, ("water", "river bed", "rubble")), ("Cycle path", BIKE, ("cycle",)), ("Kerb, wall", STONE, ("kerb", "wall", "road"))]
K = np.full(M.shape, -1)
for i, (_, _, w) in enumerate(GR):
    for q in set(M.ravel()):
        if any(s in q for s in w): K[M == q] = i
IN = shapely.contains_xy(ROOF, *np.meshgrid(xs, ys)); under = {GR[i][0]: float(((K == i) & IN).sum() * ST * ST) for i in range(len(GR))}
SHAPE = {}
for i in range(len(GR)):
    r = []
    for j in range(len(ys)):
        a = np.r_[False, K[j] == i, False]; d = np.flatnonzero(a[1:] != a[:-1])
        for s, t in zip(d[::2], d[1::2]): r.append(shapely.box(X0 + s * ST, ys[j] - ST / 2, X0 + t * ST, ys[j] + ST / 2))
    SHAPE[i] = unary_union([a.buffer(.02, join_style=2) for a in r]).simplify(.24) if r else None
gz = lambda x, y: float(Z[min(len(ys) - 1, max(0, int((y - Y0) / ST))), min(len(xs) - 1, max(0, int((x - X0) / ST)))])
print("canopy %d: %d squares (%d X, %d D), %.0f m2, supports %d, beam underside %.2f to %.2f m" % (NO, len(SQ), NX, ND, TOT, len(SUP), min(hc), max(hc)), {k: round(a, 1) for k, a in area.items()})
print("under it:", {k: round(a) for k, a in under.items()}, "flowers", len(FL)); assert NO == max(ALL, key=lambda c: len(c["panels"]))["canopy"]

# ------------------------------------------------------------ drawing
doc = fitz.open(); pg = doc.new_page(width=W * MM, height=H * MM)
pt = lambda p: fitz.Point(p[0] * MM, p[1] * MM)
def text(x, y, t, cap=3.2, b=0, al="l", c=INK):
    fs = cap / CAP * MM; w = FT[b].text_length(t, fs) / MM; x0 = x - {"l": 0, "c": w / 2, "r": w}[al]
    pg.insert_text((x0 * MM, y * MM), t, fontsize=fs, fontname="L%d" % b, fontfile=FN[b], color=c); return x0 + w
def poly(P, f=None, l=None, w=.1, close=True, dash=None):
    pg.draw_polyline([pt(p) for p in P], color=l, fill=f, width=w * MM if l else 0, closePath=close, dashes=dash, lineJoin=1)
def geom(g, f, l=None, w=.1, T=lambda p: p):
    if g is None or g.is_empty: return
    s = pg.new_shape()
    for a in getattr(g, "geoms", [g]):
        if a.geom_type != "Polygon": continue
        for r in [a.exterior, *a.interiors]: s.draw_polyline([pt(T(p)) for p in r.coords])
        s.finish(color=l, fill=f, width=w * MM if l else 0, closePath=True, even_odd=True)
    s.commit()
def line(a, b, c=INK, w=.13, dash=None): pg.draw_line(pt(a), pt(b), color=c, width=w * MM, dashes=dash)
def dim(a, b, t, off=2.2, side="up", cap=2.6):
    """dimension line between two paper points"""
    line(a, b, GREY, .13)
    for p in (a, b): line((p[0] - .9, p[1] + .9), (p[0] + .9, p[1] - .9), INK, .2)
    if abs(a[1] - b[1]) < .01: text((a[0] + b[0]) / 2, a[1] - 1.2 if side == "up" else a[1] + 4, t, cap, 0, "c")
    else: text(a[0] + (1.8 if side == "right" else -1.8), (a[1] + b[1]) / 2 + 1, t, cap, 0, "l" if side == "right" else "r")
COL = {"solid": SOLID, "glazed": GLASS, "sliced": SLAT}

MX = 16.0
text(MX, 24, "Canopy %d as it is now" % NO, 9, 1); text(W - MX, 24, "N6, place 31, Canopy deck. The largest of the 14 canopies", 3.6, 0, "r", GREY)
facts = [("{:,.0f} m²".format(TOT), "roof in plan"), ("%.0f x %.0f m" % (L[:, 0].max(), L[:, 1].max()), "longest sides"), (str(len(SQ)), "squares of 3 x 3 m"), (str(len(SUP)), "columns"), ("%.2f to %.2f m" % (min(hc), max(hc)), "free height under the beams, at the column heads"), ("%.0f %%" % (100 * (area["solid"] + area["glazed"]) / TOT), "closed roof: solid and glass")]
x = MX
for a, b in facts:
    text(x, 42, a, 5.6, 1); text(x, 48.5, b, 2.8, 0, "l", GREY); x += max(FT[1].text_length(a, 5.6 / CAP * MM), FT[0].text_length(b, 2.8 / CAP * MM)) / MM + 17
line((MX, 54), (W - MX, 54), INK, .25)

# plan of the roof, plan of the ground, 1:200
S2 = 1000 / 200.0
def plan(ox, oy): return lambda p: (ox + p[0] * S2, oy + (24 - p[1]) * S2)
def north(x, y, r=6):
    n = np.array([u[1], v[1]]); n = n / np.hypot(*n); d = lambda a, q: (x + q * (n[0] * math.cos(a) - n[1] * math.sin(a)), y - q * (n[0] * math.sin(a) + n[1] * math.cos(a)))
    poly([d(0, r), d(math.radians(150), r), d(math.pi, r * .45), d(math.radians(210), r)], INK, INK); q = d(0, r + 3.6); text(q[0], q[1] + 1.2, "N", 3.2, 1, "c")
OX = MX + 6
text(MX, 64, "The roof from above", 4.6, 1); text(MX + 66, 64, "1:200", 3.2, 0, "l", GREY)
T = plan(OX, 78)
for t, p in PAN: poly([T(q) for q in p], COL[t], None)
for a, b in SLATS: line(T(a), T(b), TIMBER, .22)
for a, b in BEAM: line(T(a), T(b), mix(INK, WHITE, .35), .22)
geom(ROOF, None, INK, .5, T)
for p in SP: pg.draw_circle(pt(T(p)), .95 * MM, color=WHITE, fill=INK, width=.2 * MM)
YC = 10.5
for a, b in ((-1.7, -.4), (78.4, 79.7)): line(T((a, YC)), T((b, YC)), SEAT, .5)
for a in (-1.7, 79.7): q = T((a, YC)); poly([(q[0] - 1.6, q[1]), (q[0] + 1.6, q[1]), (q[0], q[1] - 3.4)], SEAT, None)
text(T((-1.7, YC))[0], T((0, YC))[1] + 5, "A", 3.4, 1, "c", SEAT); text(T((79.7, YC))[0], T((0, YC))[1] + 5, "A", 3.4, 1, "c", SEAT)
dim(T((0, 25.0)), T((78, 25.0)), "78 m = 26 squares"); dim(T((79.4, 24)), T((79.4, 15)), "", side="right"); text(T((79.9, 19.5))[0], T((0, 19.5))[1] + 1, "9 m", 2.6)
north(MX + 6 + 8, 78 + 14)
y = 78 + 24 * S2 + 8; x = OX
for t, n in (("solid", "Solid"), ("glazed", "Glass"), ("sliced", "Open, timber slats")):
    poly([(x, y - 3.6), (x + 6, y - 3.6), (x + 6, y + .4), (x, y + .4)], COL[t], GREY)
    if t == "sliced": [line((x + 1 + 1.3 * i, y - 3.6), (x + 1 + 1.3 * i, y + .4), TIMBER, .3) for i in range(4)]
    e = text(x + 8.5, y, "{:,.1f} m²".format(area[t]), 3.2, 1); x = text(e + 2, y, "%s, %.0f %%" % (n, 100 * area[t] / TOT)) + 12
pg.draw_circle(pt((x + 1, y - 1.6)), 1.0 * MM, color=None, fill=INK); text(x + 4, y, "Column")

GY = 226.0
text(MX, GY, "What is under it", 4.6, 1); text(MX + 53, GY, "1:200", 3.2, 0, "l", GREY)
T = plan(OX, GY + 14); view = shapely.box(-1.2, -2, 81, 26)
for i, (_, f, _) in enumerate(GR): geom(SHAPE[i].intersection(view) if SHAPE[i] is not None else None, mix(f, WHITE, .45), None, .1, T)
for i, (_, f, _) in enumerate(GR): geom(SHAPE[i].intersection(ROOF) if SHAPE[i] is not None else None, f, None, .1, T)
geom(ROOF, None, INK, .4, T)
for p in SP: q = T(p); line((q[0] - 1.05, q[1] - 1.05), (q[0] + 1.05, q[1] + 1.05), INK, .3); line((q[0] - 1.05, q[1] + 1.05), (q[0] + 1.05, q[1] - 1.05), INK, .3)
for p in TAB:
    q = T(p); pg.draw_circle(pt(q), 2.1 * MM, color=SEAT, fill=WHITE, width=.3 * MM)
    for a in range(4): r = math.radians(45 + 90 * a); pg.draw_circle(pt((q[0] + 3.5 * math.cos(r), q[1] + 3.5 * math.sin(r))), 1.05 * MM, color=SEAT, fill=WHITE, width=.3 * MM)
for p in BEN: q = T(p); poly([(q[0] - 4.5, q[1] - 1.1), (q[0] + 4.5, q[1] - 1.1), (q[0] + 4.5, q[1] + 1.1), (q[0] - 4.5, q[1] + 1.1)], WHITE, SEAT, .3)
for p in FL: q = T(p); pg.draw_circle(pt(q), 1.2 * MM, color=None, fill=rgb("828C7F"))
y = GY + 14 + 24 * S2 + 21; x = OX
rows = [(n, f, under[n]) for n, f, _ in GR if under[n] > 1]
for n, f, a in rows:
    poly([(x, y - 3.6), (x + 6, y - 3.6), (x + 6, y + .4), (x, y + .4)], f, GREY); e = text(x + 8.5, y, "%.0f m²" % a, 3.2, 1); x = text(e + 2, y, n) + 9
y += 8; x = OX
pg.draw_circle(pt((x + 3, y - 1.6)), 1.7 * MM, color=SEAT, fill=WHITE, width=.3 * MM); e = text(x + 8.5, y, str(len(TAB)), 3.2, 1); x = text(e + 2, y, "tables with chairs") + 9
poly([(x, y - 2.7), (x + 6, y - 2.7), (x + 6, y - .6), (x, y - .6)], WHITE, SEAT, .3); e = text(x + 8.5, y, str(len(BEN)), 3.2, 1); x = text(e + 2, y, "benches") + 9
pg.draw_circle(pt((x + 3, y - 1.6)), 1.2 * MM, color=None, fill=rgb("828C7F")); e = text(x + 8.5, y, str(len(FL)), 3.2, 1); text(e + 2, y, "lavender and daisy plants")

# exploded view
AX, AY = 474.0, 64.0
text(AX - 12, AY, "The layers", 4.6, 1)
ang, el = math.radians(20), math.radians(23); SA = 3.85
def iso(p, up=0):
    X, Y, z = p[0], p[1], p[2] - 47.3 + up
    a = X * math.cos(ang) + Y * math.sin(ang); d = -X * math.sin(ang) + Y * math.cos(ang)
    return (AX - 8 + SA * a * .98, AY + 137 + SA * (-d * math.sin(el) - z * math.cos(el)))
far = lambda P: -np.mean([-p[0] * math.sin(ang) + p[1] * math.cos(ang) for p in P])
UP = {"roof": 27.5, "beam": 14.0, "col": 0.0}
G3 = lambda p: iso((p[0], p[1], 47.3))
for i, (_, f, _) in enumerate(GR): geom(SHAPE[i].intersection(ROOF) if SHAPE[i] is not None else None, f, None, .1, G3)
geom(ROOF, None, GREY, .2, G3)
for p in TAB: q = G3(p); pg.draw_oval(fitz.Rect((q[0] - 2.2) * MM, (q[1] - 1.2) * MM, (q[0] + 2.2) * MM, (q[1] + 1.2) * MM), color=SEAT, fill=WHITE, width=.25 * MM)
F = []
for s in SUP:
    for q in PIE[s["id"]]:
        if q["k"] == "plate" and q["p"] not in ("timber_a2", "timber_b2"): P = loc(q["pts"]); F.append((far(P), P, STEEL if q["m"] == "steel" else TIMBER))
for _, P, f in sorted(F, key=lambda t: t[0]): poly([iso(p, UP["col"]) for p in P], f, mix(INK, f, .4), .06)
for a, b in SLATS: line(iso(a, UP["beam"]), iso(b, UP["beam"]), TIMBER, .22)
for a, b in BEAM: line(iso(a, UP["beam"]), iso(b, UP["beam"]), INK, .24)
for t, P in sorted(PAN, key=lambda t: far(t[1])):
    n = np.cross(P[1] - P[0], P[2] - P[0]); n = n / np.linalg.norm(n) * np.sign(n[2]); k = float(np.clip((n @ np.array([-.5, -.35, .79]) - .72) * 2.2, 0, .55))
    if t != "sliced": poly([iso(p, UP["roof"]) for p in P], mix(COL[t], INK, .28 - k * .5) if k < .5 else COL[t], WHITE, .1)
geom(ROOF, None, GREY, .15, lambda p: iso((p[0], p[1], 51.4), UP["roof"]))

# the square
QX, QY = 474.0, 268.0
def sq(ox, oy, key, name, sub, s=9.6):
    P = SQ[key]; o = np.array(key) * 3; T = lambda p: (ox + (p[0] - o[0]) * s, oy + (3 - (p[1] - o[1])) * s)
    for t, p in P: poly([T(q) for q in p], COL[t], None)
    g = shapely.box(*o, *(o + 3)).buffer(-.01)
    for a, b in SLATS:
        w = LineString([a[:2], b[:2]]).intersection(g)
        if not w.is_empty and w.length > .1: q = list(w.coords); line(T(q[0]), T(q[-1]), TIMBER, .5)
    for t, p in P: poly([T(q) for q in p], None, INK, .3)
    if any(math.hypot(*(c - o - 1.5)) < .2 for c in SP): pg.draw_circle(pt(T(o + 1.5)), 1.3 * MM, color=WHITE, fill=INK, width=.25 * MM)
    text(ox, oy + 3 * s + 5.5, name, 3.2, 1); text(ox, oy + 3 * s + 10.5, sub, 2.7, 0, "l", GREY)
kind = lambda k: tuple(sorted(t for t, _ in SQ[k]))
cnt = collections.Counter(kind(k) for k in SQ); g, o_, s_ = "glazed", "sliced", "solid"
KIN = [((g, g, o_, o_), "with a column", "glass and slats"), ((g, g, s_, s_), "column, at seats", "slats become solid"), ((o_, s_), "between columns", "one fold, solid and slats"), ((g, s_), "at seats", "slats become glass")]
assert sum(cnt[k] for k, _, _ in KIN) == len(SQ) and all(abs((c[0] + 3) % 9 - 4.5) < .1 for c, s in zip(SP, SUP) if s["type"] == "X")
text(QX - 12, QY, "One square, 3 x 3 m", 4.6, 1); text(W - MX, QY, "a column square every third square, the folds between them run both ways", 3.2, 0, "r", GREY)
for i, (k, a, b) in enumerate(KIN):
    key = [q for q in sorted(SQ) if kind(q) == k][0]; ox = QX - 12 + 92 * i
    sq(ox, QY + 6, key, "", ""); text(ox + 32, QY + 14, str(cnt[k]), 5.6, 1); text(ox + 32, QY + 20.5, a, 3.2, 1); text(ox + 32, QY + 26, b, 2.8, 0, "l", GREY)

# the column: true elevations of the steel blade and of the timber blades, 1:50
CY = 322.0; S = 1000 / 50.0
s0 = [s for s in SUP if s["type"] == "X"]; s0 = min(s0, key=lambda s: abs(np.mean([k["beam_underside"] for k in s["corners"]]) - s["ground"] - np.mean(hc))); PC = {q["p"]: q for q in PIE[s0["id"]]}; G0 = s0["ground"]
text(QX - 12, CY, "The column", 4.6, 1); text(QX + 28, CY, "1:50, column %s" % s0["id"], 3.2, 0, "l", GREY)
def el(cx, gy, parts, f, title, low):
    q = lambda r, z: (cx + r * S, gy - (z - G0) * S)
    for n, sg, c in parts: poly([q(sg * r, z) for r, z in PC[n]["rz"]], c, mix(INK, c, .3), .15)
    line((cx - 46, gy), (cx + 46, gy), INK, .5); text(cx, gy + 6, title, 3.2, 1, "c"); text(cx, gy + 11, low, 2.8, 0, "c", GREY); return q
GYC = CY + 98
rz = PC["steel_blade"]["rz"]; top = max(z for _, z in rz)
q1 = el(QX + 40, GYC, [("steel_blade", 1, STEEL)], STEEL, "Steel blade", "one plate, %.0f mm" % (TS * 1000))
rm = max(r for r, _ in rz); dim(q1(-rm, top + .26), q1(rm, top + .26), "%.2f m" % (2 * max(r for r, _ in rz)))
x = q1(2.3, 0)[0] + 6
w = PC["steel_blade"]["rz"]; lv = [(s0["waist"], "%.2f" % (s0["waist"] - G0)), (s0["kink"], "%.2f" % (s0["kink"] - G0)), (s0["crotch"], "%.2f" % (s0["crotch"] - G0))]
for z, t in lv: a = q1(0, z)[1]; line((x - 3, a), (x + 1, a), GREY, .13); text(x + 2, a + 1, t + " m", 2.6)
q2 = el(QX + 156, GYC, [("cross_blade_a", 1, STEEL), ("cross_blade_b", -1, STEEL), ("timber_a1", 1, TIMBER), ("timber_b1", -1, TIMBER)], TIMBER, "Timber blades, across it", "2 x %.1f mm timber on %.0f mm steel" % (TT * 1000, TS * 1000))
for q_, L_ in ((q1, (("steel_blade", 1, -1), ("steel_blade", 1, 1))), (q2, (("timber_a1", 1, 1), ("timber_b1", -1, 1)))):
    for n, sg, side in L_: r_, z_ = max((p for p in PC[n]["rz"] if p[0] * side > 1.2), key=lambda p: p[1]); a_ = q_(1.62 * side * sg, z_); text(a_[0], a_[1] - 1.6, "%.2f m" % (z_ - G0), 2.6, 0, "c")
# foot and head seen from above, 1:20
F1, F2 = [max(r for r, z in PC[n]["rz"] if abs(z - G0) < .01) for n in ("steel_blade", "cross_blade_a")]; TK = max(r for r, z in PC["steel_blade"]["rz"] if abs(z - s0["kink"]) < .01)
def cross(cx, cy, hs, ht, t1, k=1000 / 20.0):
    R = lambda p, a: (cx + k * (p[0] * math.cos(a) - p[1] * math.sin(a)), cy - k * (p[0] * math.sin(a) + p[1] * math.cos(a))); bar = lambda h, w, a: [R(p, a) for p in ((-h, -w), (h, -w), (h, w), (-h, w))]
    if ht: poly(bar(ht, TS / 2 + TT, math.radians(-45)), TIMBER, INK, .1)
    poly(bar(F2 if not ht else ht, TS / 2, math.radians(-45)), STEEL, None); poly(bar(hs, TS / 2, math.radians(45)), STEEL, None)
    text(cx, cy + 20, t1, 2.8, 0, "c", GREY)
text(QX + 222, CY, "Cut through it", 4.6, 1); text(QX + 270, CY, "1:20", 3.2, 0, "l", GREY)
cross(QX + 244, CY + 24, F1, 0, "at the foot, %.2f m wide" % (2 * F1)); cross(QX + 312, CY + 24, TK, TK, "at %.2f m, %.2f m wide" % (s0["kink"] - G0, 2 * TK))
text(QX + 222, CY + 58, "Beams 10 x 20 cm, slats 5 x 15 cm, roof skin 6 cm", 3.0)
pk = [max(p[:, 2]) - min(p[:, 2]) for k in SQ for p in [np.vstack([q for _, q in SQ[k]])]]
text(QX + 222, CY + 64.5, "Every corner has its own height, up to %.0f cm apart in one square" % (100 * max(pk)), 3.0)
text(QX + 222, CY + 71, "Columns 9 m apart along the rows, 3 m across", 3.0)
text(QX + 222, CY + 77.5, "%d stand under a crossing, %d under a fold" % (NX, len(SUP) - NX), 3.0)

# long section A-A at y = 10.5 m, looking to y+ (east), 1:100
SY = 440.0; S = 1000 / 100.0; X0c, X1c = 3.6, 84.4
text(MX, SY, "Section A-A", 4.6, 1); text(MX + 38, SY, "1:100, looking east", 3.2, 0, "l", GREY)
ZB = 45.2; BY = 540.0; OX = MX; q = lambda x, z: (OX + (x - X0c) * S, BY - (z - ZB) * S)
j = min(range(len(ys)), key=lambda i: abs(ys[i] - YC)); ok = (xs > X0c) & (xs < X1c); prof = [(x, z) for x, z, w in zip(xs, Z[j], ok) if w]
wl = [z for x, z, k in zip(xs, Z[j], K[j]) if k == 4]
# beyond the cut: roof and columns further back, pale
for t, P in sorted([(t, P) for t, P in PAN if P[:, 1].min() >= YC - 1.6], key=lambda t: -t[1][:, 1].mean()):
    poly([q(p[0], p[2]) for p in P], mix(COL[t], WHITE, .25), LINE, .06)
for f0, sel in ((.55, lambda y: y > YC + 1), (0, lambda y: abs(y - YC) < .3)):
    for s, c in zip(SUP, SP):
        if not sel(c[1]): continue
        F = []
        for p in PIE[s["id"]]:
            if p["k"] == "plate": P = loc(p["pts"]); F.append((-P[:, 1].mean(), P, STEEL if p["m"] == "steel" else TIMBER))
        for _, P, f in sorted(F, key=lambda t: t[0]): poly([q(a[0], a[2]) for a in P], mix(f, WHITE, f0), mix(INK, WHITE, .35 + f0 * .5), .08)
def cutx(a, b):
    if (a[1] - YC) * (b[1] - YC) > 0 or a[1] == b[1]: return None
    t = (YC - a[1]) / (b[1] - a[1]); return a[0] + t * (b[0] - a[0]), a[2] + t * (b[2] - a[2])
for a, b in SLATS:
    c = cutx(a, b)
    if c: poly([q(c[0] + i, c[1] + k) for i, k in ((-.05, 0), (.05, 0), (.05, -.15), (-.05, -.15))], TIMBER, None)
    elif min(a[1], b[1]) > YC and max(a[1], b[1]) < YC + 1.5: pass
for a, b in BEAM:
    c = cutx(a, b)
    if c: poly([q(c[0] + i, c[1] + k) for i, k in ((-.07, 0), (.07, 0), (.07, -.2), (-.07, -.2))], INK, None)
for t, P in PAN:
    c = [w for w in (cutx(P[i], P[(i + 1) % 3]) for i in range(3)) if w]
    if len(c) >= 2 and t != "sliced":
        a, b = min(c), max(c); poly([q(a[0], a[1]), q(b[0], b[1]), q(b[0], b[1] - .06), q(a[0], a[1] - .06)], INK if t == "solid" else rgb("8FB4C2"), None)
poly([q(*p) for p in prof] + [q(prof[-1][0], ZB), q(prof[0][0], ZB)], INK, None)
xs, Z, K = xs[ok], Z[:, ok], K[:, ok]; X0 = X0c
i = 0
while i < len(xs):
    k = K[j][i]; e = i
    while e < len(xs) and K[j][e] == k: e += 1
    if e - i > 2 and k >= 0:
        P = [(xs[n], Z[j][n]) for n in range(i, e)]; w = .9 if k != 4 else 0
        if w: poly([q(a, b) for a, b in P] + [q(a, b - .16) for a, b in P[::-1]], GR[k][1], None)
    i = e
for p in TAB:
    if abs(p[1] - YC) < 1.5:
        z = gz(p[0], p[1]); poly([q(p[0] + a, z + b) for a, b in ((-.4, .72), (.4, .72), (.4, .75), (-.4, .75))], SEAT, SEAT); line(q(p[0], z), q(p[0], z + .74), SEAT, .3)
        for sg in (-1, 1): line(q(p[0] + sg * .62, z + .45), q(p[0] + sg * 1.05, z + .45), SEAT, .35); line(q(p[0] + sg * 1.05, z), q(p[0] + sg * 1.05, z + .85), SEAT, .3); line(q(p[0] + sg * .62, z), q(p[0] + sg * .62, z + .45), SEAT, .25)
CUT = os.path.join(arg("--data"), "cutouts")
for f, x, h in (("stand_1.png", 24.2, 1.75), ("walk_1.png", 45.6, 1.75), ("stand_2.png", 57.2, 1.75), ("adult_child_1.png", 65.5, 1.75), ("walk_1.png", 81.5, 1.75)):
    from PIL import Image
    I = Image.open(os.path.join(CUT, f)); z = gz(x, YC); a, b = q(x, z); hh = h * S; ww = hh * I.width / I.height
    pg.insert_image(fitz.Rect((a - ww / 2) * MM, (b - hh) * MM, (a + ww / 2) * MM, b * MM), filename=os.path.join(CUT, f))
# measures
row = [(c[0], s) for s, c in zip(SUP, SP) if abs(c[1] - YC) < .3]; row.sort(key=lambda t: t[0]); zt = 52.5
for a, b in zip(row, row[1:]): dim(q(a[0], zt), q(b[0], zt), "%.0f m" % (b[0] - a[0]))
lo = min(k["beam_underside"] for k in row[2][1]["corners"]); xm = (row[2][0] + row[3][0]) / 2 + .6
cb = [c for c in (cutx(a, b) for a, b in BEAM) if c]; xm, bu = min(cb, key=lambda c: abs(c[0] - xm)); bu -= .2; gd = gz(xm, YC); print("free height at x %.2f: %.2f m; beams in the section stand %.2f to %.2f m over the ground" % (xm, bu - gd, min(c[1] - .2 - gz(c[0], YC) for c in cb), max(c[1] - .2 - gz(c[0], YC) for c in cb)))
dim(q(xm, gd), q(xm, bu), "%.2f m" % (bu - gd), side="right"); tp = max(p[2] for p in L); 
ends = [t[0] for t in row]; ex = 81.0; r2 = max(c[1] for c in (cutx(a, b) for a, b in BEAM) if c) + .06
xh = max(cb, key=lambda c: c[1])[0]; print("highest roof point in the section at x %.2f, level %.3f" % (xh, r2)); line(q(78.3, r2), q(ex + .5, r2), GREY, .13); dim(q(ex - 1.6, gz(ex, YC)), q(ex - 1.6, r2), "%.2f m" % (r2 - gz(ex, YC)), side="right")
pos = [(k, xs[K[j] == k]) for k in (0, 1, 3)]
i = 0; lab = []
while i < len(xs):
    k = K[j][i]; e = i
    while e < len(xs) and K[j][e] == k: e += 1
    if (e - i) * ST > 3.5 and k >= 0: lab.append((GR[k][0], (xs[i] + xs[e - 1]) / 2, min(Z[j][i:e])))
    i = e
for n, x, z in lab: a = q(x, z); text(a[0], min(a[1] + 6.5, BY - 1.5), n, 2.8, 0, "c", WHITE)
n = "canopy_%d_board_v3" % NO
doc.save(os.path.join(OUT, n + ".pdf"), garbage=4, deflate=True); pg.get_pixmap(dpi=130).save(os.path.join(OUT, n + ".png"))
print("RESULT ok")
