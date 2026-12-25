# -*- coding: utf-8 -*-
"""bergama_canopy_system_v4.py (24 Dec 2026): concept sheet A0-2, box "Canopy system" (395.5 x 121 mm without its title).
One real canopy of the slim canopy model (Archicad file Bergama_AC_v2.20db_canopies.pln, exported shapes): large with the names and sizes of its parts,
three steps of the rule that makes it, and three simulations with the floor pulled out below it: felt temperature (UTCI) at summer and winter noon, and rain.
v4 (Aras 24 Dec 16:46 UTC, card "Slot drains in the paving"): the rain picture shows the slot drains under the drip edges (drip_edges()), which lead to the stores below the pavings (Aras 25 Dec 07:51 UTC: no stores under canopies).
v3 (Aras 24 Dec 13:45 to 13:47 UTC: "we need how much it effects the comfort level underneath", "you show glass permuable to water", "make them detailed"): comfort() and rainfall() replace the shade and rain shares of v2.
Runs without Archicad: python bergama_canopy_system_v4.py --shapes canopy_shapes.json --at X,Y --side 180 --out DIR [--only hero,steps,sum,win,rain]
--at = survey point inside the canopy to draw; figures, names and their places = kit/Data/canopy_system_v3.json (canopy metres), another file with --people.
--plan FILE shows the masterplan's canopy outline in step 1 (written by --svg MASTERPLAN.svg --plan FILE).
What the numbers rest on is written at comfort() and rainfall() and in the log. Works when it ends with "RESULT ok". Needs numpy, scipy, numba, shapely, pillow, pymupdf, mapbox_earcut, pythermalcomfort."""
import glob, io, json, math, os, sys
import numpy as np
import pymupdf as fitz
from numba import njit
from PIL import Image
from shapely.geometry import MultiPoint, Point, Polygon
from shapely.ops import unary_union
import mapbox_earcut

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "Data")
arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
load = lambda n: json.load(open(os.path.join(DATA, n), encoding="utf-8"))
MM, CAP = 72 / 25.4, 0.716
W, H = 395.5, 121.0
C = dict((k, v["hex"]) for k, v in load("element_pens_v7.json")["colours"].items())
T = dict((s["key"], s["min_mm"]) for s in load("text_sizes_v1.json")["sizes"])
rgb = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
INK, LINE = rgb(C["black"]), rgb(C["line"])
STEEL, GLASS, WHITE, TIMBER, MARK, LIGHT, WET, DROP = [np.array(rgb(C[k])) for k in ("line", "glass", "white", "timber", "mark", "g1", "water", "waterline")]
AZ, EL = float(arg("--turn", 28)), float(arg("--tilt", 30))        # view: degrees turned from the row of trees, degrees above the horizon
LAT = 39.12                                                         # Bergama; sun heights at solar noon: 90 - LAT +- 23.44
PX = 0.032                                                          # mm of paper per raster point; the picture is halved after drawing
EDGE = 1.6                                                          # m of ground shown around the canopy
SUN = (-50.0, 52.0)                                                 # light of the large view and the steps: azimuth from the view, height (drawing choice)
M = 3.0
LOG = []


def log(s):
    LOG.append(s)
    print(s, flush=True)


# ------------------------------------------------------------------ shapes
def tri(v, p):
    """one flat polygon -> triangles"""
    v = v[p]
    n = np.zeros(3)
    for a, b in zip(v, np.roll(v, -1, 0)):
        n += np.cross(a, b)
    l = np.linalg.norm(n)
    if l < 1e-9:
        return None, None
    n /= l
    k = int(np.argmax(np.abs(n)))
    q = np.delete(v, k, 1)
    return np.asarray(p)[mapbox_earcut.triangulate_float64(q, np.array([len(q)], np.uint32)).reshape(-1, 3)], n


class Mesh:
    """parts = [(kind, vertices, polygons)]"""
    def __init__(s, parts):
        s.T, s.N, s.K, s.E = [], [], [], []
        for kind, v, P in parts:
            c, edges = v.mean(0), {}
            for p in P:
                t, n = tri(v, p)
                if t is None:
                    continue
                s.T.append(v[t]); s.N += [n] * len(t); s.K += [kind] * len(t)
                for a, b in zip(p, list(p[1:]) + [p[0]]):
                    key = tuple(sorted((tuple(np.round(v[a], 3)), tuple(np.round(v[b], 3)))))
                    edges.setdefault(key, []).append(n)
            s.E += [(kind, np.array(k), n) for k, n in edges.items() if k[0] != k[1]]
        s.T, s.N, s.K = np.concatenate(s.T), np.array(s.N), np.array(s.K)


@njit(cache=True)
def raster(P, Z, I):
    """P (n, 3, 3) = column, row, depth; keeps the largest depth"""
    h, w = Z.shape
    for t in range(P.shape[0]):
        ax, ay, az, bx, by, bz, cx, cy, cz = P[t].ravel()
        d = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
        if abs(d) < 1e-9:
            continue
        for y in range(max(0, int(min(ay, by, cy))), min(h, int(max(ay, by, cy)) + 2)):
            for x in range(max(0, int(min(ax, bx, cx))), min(w, int(max(ax, bx, cx)) + 2)):
                u = ((x - ax) * (cy - ay) - (y - ay) * (cx - ax)) / d
                v = ((bx - ax) * (y - ay) - (by - ay) * (x - ax)) / d
                if u >= -1e-6 and v >= -1e-6 and u + v <= 1 + 1e-6:
                    z = az + u * (bz - az) + v * (cz - az)
                    if z > Z[y, x]:
                        Z[y, x] = z
                        I[y, x] = t


def frame(az, el):
    """right, up, towards the viewer; az, el in degrees = direction of the viewer (or the sun)"""
    a, e = math.radians(az), math.radians(el)
    f = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
    r = np.array([-math.sin(a), math.cos(a), 0.0])
    return np.array([r, np.cross(f, r), f])


class Shade:
    """which points does the sun reach"""
    def __init__(s, tris, az, el, res=0.012):
        s.R, s.res = frame(az, el), res
        q = tris @ s.R.T
        s.o = q.reshape(-1, 3).min(0) - 0.1
        n = ((q.reshape(-1, 3).max(0) - s.o) / res).astype(int) + 10
        P = q.copy()
        P[..., :2] = (q[..., :2] - s.o[:2]) / res
        s.Z = np.full((n[1], n[0]), -1e9)
        raster(P, s.Z, np.zeros(s.Z.shape, np.int32))

    def hit(s, p, bias=0.03):
        q = p @ s.R.T
        x, y = ((q[..., 0] - s.o[0]) / s.res).round().astype(int), ((q[..., 1] - s.o[1]) / s.res).round().astype(int)
        ok = (x >= 0) & (y >= 0) & (x < s.Z.shape[1]) & (y < s.Z.shape[0])
        z = np.full(x.shape, -1e9)
        z[ok] = s.Z[y[ok], x[ok]]
        return z > q[..., 2] + bias


# ------------------------------------------------------------------ the canopy
def read_canopy():
    x, y = [float(v) for v in arg("--at").split(",")]
    el = []
    for fp in sorted(sum([glob.glob(a) for a in arg("--shapes").split(",")], [])):
        d = json.load(open(fp, encoding="utf-8"))
        o = np.array(list(d["origin_survey"]) + [0.0])
        for e in d["elements"]:
            v = np.array(e["v"], float) + o
            el.append((e["t"], e["m"], v, e["p"]))
    B = np.array([[*e[2].min(0), *e[2].max(0)] for e in el])
    near = lambda b, g: (B[:, 0] < b[3] + g) & (B[:, 3] > b[0] - g) & (B[:, 1] < b[4] + g) & (B[:, 4] > b[1] - g) & (B[:, 2] < b[5] + g) & (B[:, 5] > b[2] - g)
    c = (B[:, :2] + B[:, 3:5]) / 2
    todo, got = [int(np.argmin(np.hypot(c[:, 0] - x, c[:, 1] - y)))], set()
    while todo:                                                     # everything that touches, piece by piece
        i = todo.pop()
        if i not in got:
            got.add(i)
            todo += [int(k) for k in np.nonzero(near(B[i], 0.02))[0] if int(k) not in got]
    return [el[i] for i in sorted(got)]


KIND = lambda t, m: {"tree": "tree", "plate": "plate", "beam": "beam", "slat": "slat"}.get(t) or ("glass" if "glass" in m.lower() else "solid")


class Canopy:
    def __init__(s, el):
        s.org = np.array([*np.concatenate([e[2] for e in el]).mean(0)[:2], 0.0])
        s.parts = [(KIND(e[0], e[1]), e[2] - s.org, [[i for i in p] for p in e[3]]) for e in el]
        s.trees = [v for k, v, p in s.parts if k == "tree"]
        s.plates = np.array([[*v.mean(0)[:2], v[:, 2].max()] for k, v, p in s.parts if k == "plate"])
        rf = [(k, v) for k, v, p in s.parts if k in ("glass", "solid")]
        d = np.concatenate([np.diff(np.concatenate([v[:, :2], v[:1, :2]]), axis=0) for k, v in rf if k == "solid"])
        l = np.hypot(*d.T)
        a = np.degrees(np.arctan2(*d[(l > 2.5) & (l < 3.05)].T[::-1])) % 90            # the 3 m sides of the white panels give the grid
        s.a = math.degrees(math.atan2(np.sin(np.radians(a * 4)).mean(), np.cos(np.radians(a * 4)).mean())) / 4 % 90
        r = math.radians(s.a)
        s.R = np.array([[math.cos(r), math.sin(r)], [-math.sin(r), math.cos(r)]])
        X = {}
        for k, v in rf:                                              # one square per white panel, two glass panels per square
            q = v[:, :2] @ s.R.T
            top = q[np.argsort(-v[:, 2])]
            c = (q.min(0) + q.max(0)) / 2 if k == "solid" else None
            if c is not None:
                X[tuple(np.round(c, 1))] = ("D", c)
        c0 = next(iter(X.values()))[1]
        s.o = c0 - M / 2
        s.cell = {}
        for t, c in X.values():
            s.cell[tuple(np.round((c - c0) / M).astype(int))] = "D"
        for k, v in rf:
            if k == "glass":
                q = v[:, :2] @ s.R.T
                s.cell[tuple(np.floor((q.mean(0) - s.o) / M).astype(int))] = "X"
        s.tcell = [tuple(np.floor((p[:2] @ s.R.T - s.o) / M).astype(int)) for p in s.plates]
        g = np.c_[s.plates[:, :2], np.ones(len(s.plates))]           # ground = level plane through the feet; plate top is given depth under it
        z = s.plates[:, 2] + float(arg("--cover", 0.27))
        s.pl = np.linalg.lstsq(g, z, rcond=None)[0]
        log("canopy: %d squares (%d with their own tree in the row), %d trees, %d panels, %d slats; feet off the drawn ground plane at most %.2f m"
            % (len(s.cell), sum(v == "X" for v in s.cell.values()), len(s.trees), len(rf), sum(k == "slat" for k, *_ in s.parts), np.abs(g @ s.pl - z).max()))
        s.parts = [(k, v, p) for k, v, p in s.parts if k != "plate"]
        s.square = lambda c, g=0.0: (np.array([[g, g], [M - g, g], [M - g, M - g], [g, M - g]]) + np.array(c) * M + s.o) @ s.R

    def ground(s, xy):
        xy = np.asarray(xy, float)
        return np.concatenate([xy, (xy @ s.pl[:2] + s.pl[2])[..., None]], -1)


# ------------------------------------------------------------------ one picture
class View:
    def __init__(s, cv, w, h, k=None, off=(0, 0), edge=EDGE, tilt=EL):
        s.cv, s.w, s.h = cv, w, h
        s.R = frame(cv.a + AZ - 180 + float(arg("--side", 0)), tilt)
        s.tilt = tilt
        roof = np.concatenate([v for k_, v, p in cv.parts])
        g = np.concatenate([cv.square(c) for c in cv.cell])
        q = g @ cv.R.T
        a, b = q.min(0) - edge, q.max(0) + edge
        s.plate = np.array([a, [b[0], a[1]], b, [a[0], b[1]]]) @ cv.R
        s.P3 = cv.ground(s.plate)
        q = np.concatenate([roof, s.P3]) @ s.R.T
        lo, hi = q.min(0), q.max(0)
        s.k = k or min((w - 1) / (hi[0] - lo[0]), (h - 1) / (hi[1] - lo[1]))
        s.c = np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2])
        s.mid = np.array([w / 2 + off[0], h / 2 + off[1]])

    def mm(s, p):
        q = np.asarray(p, float) @ s.R.T
        return np.stack([s.mid[0] + (q[..., 0] - s.c[0]) * s.k, s.mid[1] - (q[..., 1] - s.c[1]) * s.k, q[..., 2]], -1)

    def draw(s, sh, ox, oy, show, colour, sun=None, shadow=0.72, floor=None, floor_edge=True, people=(), extra=(), ground=True, glass_shadow=True, crease=30):
        """show = kinds drawn; colour = kind -> colour; floor(xy) -> colour of the ground"""
        parts = [(k, v, p) for k, v, p in s.cv.parts if k in show]
        colour = dict(colour, extra=STEEL)
        foot = s.cv.plates[list(extra), :2]
        parts = [("extra" if k == "tree" and len(foot) and np.hypot(*(foot - v[np.argsort(v[:, 2])[:4], :2].mean(0)).T).min() < 0.6 else k, v, p) for k, v, p in parts]
        n = int(s.h / PX), int(s.w / PX)
        Z, I = np.full(n, -1e9), np.full(n, -1, np.int32)
        ms = Mesh(parts) if parts else None
        G = np.array([[s.P3[0], s.P3[1], s.P3[2]], [s.P3[0], s.P3[2], s.P3[3]]])
        solid = ms.K != "glass" if ms else None
        if not ground:
            G = np.zeros((2, 3, 3)) + [0, 0, -999.0]
        tr = np.concatenate([G, ms.T[solid]]) if ms else G
        P = s.mm(tr)
        P[..., :2] /= PX
        raster(P, Z, I)
        Zo = Z.copy()
        img = np.ones(n + (3,), np.float32)
        yy, xx = np.nonzero(I >= 0)
        d = Z[yy, xx]
        W3 = np.stack([(xx * PX - s.mid[0]) / s.k + s.c[0], (s.mid[1] - yy * PX) / s.k + s.c[1], d], -1) @ s.R          # point in space
        N = np.concatenate([np.tile([[0, 0, 1.0]], (2, 1)), ms.N[solid]]) if ms else np.tile([[0, 0, 1.0]], (2, 1))
        nn = N[I[yy, xx]]
        nn = nn * np.sign(nn @ s.R[2] + 1e-12)[:, None]
        cols = np.array([LIGHT, LIGHT] + ([colour[k] for k in ms.K[solid]] if ms else []))
        col = cols[I[yy, xx]].astype(np.float32)
        isg = I[yy, xx] < 2
        if floor is not None:
            col[isg] = floor(W3[isg][:, :2])
        saz, sel = sun or (np.degrees(np.arctan2(s.R[2][1], s.R[2][0])) + SUN[0], SUN[1])
        L = frame(saz, sel)[2]
        lit = np.clip(nn @ L, 0, 1)
        dark = lit <= 0.02
        if ms is not None:
            dark |= Shade(ms.T[solid], saz, sel).hit(W3 + nn * 0.01)
        f = np.where(dark, shadow, np.where(isg, 1.0, 0.86 + 0.14 * lit))
        if glass_shadow and ms is not None and (~solid).any():
            f = np.where(~dark & isg & Shade(ms.T[~solid], saz, sel).hit(W3), 0.93, f)
        img[yy, xx] = col * f[:, None]
        for name, at, flip in people:                                # drawn figures of family A1, upright, facing the viewer, hidden where a part is in front
            s.person(img, Z, name, at, flip)
        if ms is not None and (~solid).any():
            Zg, Ig = np.full(n, -1e9), np.full(n, -1, np.int32)
            P = s.mm(ms.T[~solid])
            P[..., :2] /= PX
            raster(P, Zg, Ig)
            g = (Ig >= 0) & (Zg > Z)
            img[g] = img[g] * 0.45 + colour["glass"].astype(np.float32) * 0.55
            Z = np.maximum(Z, Zg)
        if not ground:                                               # empty places stay see-through
            img = np.concatenate([img * (Z > -1e8)[..., None], (Z > -1e8)[..., None]], -1).astype(np.float32)
        a = np.asarray(Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), "RGB" if ground else "RGBX").resize((n[1] // 2, n[0] // 2), Image.BOX))
        if not ground:
            a = a.astype(np.float32)
            a[..., :3] = np.where(a[..., 3:] > 0, a[..., :3] * 255 / np.maximum(a[..., 3:], 1), 255)
            a = np.clip(a, 0, 255).astype(np.uint8)
        b = io.BytesIO()
        Image.fromarray(a, "RGB" if ground else "RGBA").save(b, "PNG")
        sh.pg.insert_image(fitz.Rect(ox * MM, oy * MM, (ox + s.w) * MM, (oy + s.h) * MM), stream=b.getvalue())
        s.Z, s.Zo = Z, Zo
        if floor_edge and ground:
            s.lines(sh, ox, oy, [np.array(e) for e in zip(s.P3, np.roll(s.P3, -1, 0))], LINE, 0.13)
        if ms is not None:
            thick, thin = [], []
            for kind, e, ns in ms.E:
                f = [m @ s.R[2] for m in ns]
                sil = len(ns) == 1 or min(f) * max(f) < 0
                if sil or (kind not in ("tree", "extra") and max(f) > 0 and min([a @ b for a in ns for b in ns]) < math.cos(math.radians(crease))):
                    (thick if sil else thin).append(e)
            s.lines(sh, ox, oy, thin, LINE, 0.09)
            s.lines(sh, ox, oy, thick, INK, 0.12)
        return W3, isg, dark

    def lines(s, sh, ox, oy, E, col, mm, bias=0.035, hide=True, dash=None):
        out = []
        for e in E:
            q = s.mm(e)
            m = max(2, int(np.hypot(*(q[1] - q[0])[:2]) / 0.05) + 1)
            t = np.linspace(0, 1, m)[:, None]
            p = q[0] + (q[1] - q[0]) * t
            if hide:
                x, y = (p[:, 0] / PX).round().astype(int), (p[:, 1] / PX).round().astype(int)
                v = np.zeros(m, bool)
                for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                    a, b = np.clip(x + dx, 0, s.Z.shape[1] - 1), np.clip(y + dy, 0, s.Z.shape[0] - 1)
                    v |= p[:, 2] + bias >= s.Z[b, a]
            else:
                v = np.ones(m, bool)
            i = 0
            while i < m:
                if v[i]:
                    j = i
                    while j + 1 < m and v[j + 1]:
                        j += 1
                    if j > i:
                        out.append(p[[i, j], :2] + [ox, oy])
                    i = j + 1
                else:
                    i += 1
        sh.poly(out, None, col, mm, close=False, dash=dash)

    def person(s, img, Z, name, at, flip):
        from PIL import ImageDraw
        f = FIG[name]
        foot = s.cv.ground(np.array(at, float) @ s.cv.R)
        q = s.mm(foot)
        kx, ky = s.k / PX, s.k / PX * math.cos(math.radians(s.tilt))
        w, h = int((f["w_m"] + 1.2) * kx), int(1.9 * ky)
        X0, Y0 = int(q[0] / PX) - w // 2, int(q[1] / PX) - h + 6
        body, ink = Image.new("L", (w, h)), Image.new("L", (w, h))
        px = lambda r: [((-x if flip else x) * kx + w / 2, h - 6 - y * ky) for x, y in r]
        P = [Polygon(r).buffer(0) for r in f["rings"] if len(r) > 3]
        out = unary_union([p.buffer(0.02) for p in P]).buffer(0.03).buffer(-0.05)
        for g in getattr(out, "geoms", [out]):
            ImageDraw.Draw(body).polygon(px(g.exterior.coords), fill=255)
        a = np.zeros((h, w), bool)
        for r in f["rings"]:                                         # even-odd: strokes are outlines with holes
            if len(r) > 2:
                one = Image.new("L", (w, h))
                ImageDraw.Draw(one).polygon(px(r), fill=255)
                a ^= np.asarray(one) > 0
        b = np.asarray(body) > 0
        up = (h - 6 - np.arange(h)) / ky
        zq = q[2] + up * s.R[2][2]                                   # depth of a point that high over the foot
        ys, xs = np.nonzero(b | a)
        Y, X = ys + Y0, xs + X0
        ok = (Y >= 0) & (X >= 0) & (Y < Z.shape[0]) & (X < Z.shape[1])
        ys, xs, Y, X = ys[ok], xs[ok], Y[ok], X[ok]
        ok = zq[ys] + 0.05 >= Z[Y, X]
        ys, xs, Y, X = ys[ok], xs[ok], Y[ok], X[ok]
        img[Y, X] = np.where(a[ys, xs][:, None], np.array(INK), np.array([1.0, 1, 1]))
        Z[Y, X] = zq[ys]


class Sheet:
    def __init__(s):
        s.doc = fitz.open()
        s.pg = s.doc.new_page(width=W * MM, height=H * MM)
        s.f = {}
        for b, names in ((False, ("arial.ttf", "LiberationSans-Regular.ttf")), (True, ("arialbd.ttf", "LiberationSans-Bold.ttf"))):
            s.f[b] = next(os.path.join(d, n) for n in names for d in (r"C:\Windows\Fonts", "/usr/share/fonts/truetype/liberation", "/Library/Fonts") if os.path.isfile(os.path.join(d, n)))
        s.F = dict((b, fitz.Font(fontfile=p)) for b, p in s.f.items())

    def width(s, t, key="caption", bold=False):
        return s.F[bold].text_length(t, T[key] / CAP * MM) / MM

    def text(s, x, y, t, key="caption", col=INK, bold=False, al="l"):
        w = s.width(t, key, bold)
        x -= {"l": 0, "c": w / 2, "r": w}[al]
        if x < -0.01 or x + w > W + 0.01:
            log("FLAG text over the edge: " + t)
        s.pg.insert_text((x * MM, y * MM), t, color=col, fontsize=T[key] / CAP * MM, fontname="FB" if bold else "FR", fontfile=s.f[bold])
        return x + w

    def poly(s, rings, fill=None, line=None, mm=0.1, close=True, dash=None):
        rings = [np.asarray(r)[:, :2] * MM for r in rings if len(r) > 1]
        if not rings:
            return
        sh = s.pg.new_shape()
        for r in rings:
            sh.draw_polyline([fitz.Point(*p) for p in r])
            if close:
                sh.draw_line(fitz.Point(*r[-1]), fitz.Point(*r[0]))
        sh.finish(color=None if line is None else tuple(line), fill=None if fill is None else tuple(fill), width=mm * MM, closePath=close, lineCap=0 if dash else 1, lineJoin=1, dashes=dash)
        sh.commit()


FIG = load("figures_A1.json")["figures"]


def outlines(fp, svg):
    """canopy outlines of the masterplan in survey m"""
    import re
    from lxml import etree
    import bergama_section_zones_v1 as Z
    P = []
    for g in etree.parse(svg, etree.XMLParser(huge_tree=True)).getroot().iter():
        if isinstance(g.tag, str) and g.get("id") == "kanopi":
            for e in g.iter():
                if isinstance(e.tag, str) and e.tag.endswith("}polygon"):
                    q = np.array([float(v) for v in re.split(r"[ ,]+", e.get("points").strip())]).reshape(-1, 2)
                    P.append((q @ Z.M.T + Z.E0).round(3).tolist())
    json.dump(P, open(fp, "w"))
    log("%d canopy pieces of the masterplan written to %s" % (len(P), fp))


COL = {"tree": STEEL, "beam": STEEL, "slat": TIMBER, "solid": WHITE, "glass": GLASS}
ALL = ("tree", "beam", "slat", "solid", "glass")
SKY = {"sum": 90 - LAT + 23.44, "win": 90 - LAT - 23.44}               # height of the sun at noon, 21 June and 21 December; it stands in the south


# ------------------------------------------------------------------ what the canopy does: felt temperature and rain
SIG = 5.6697e-8
GRID = 0.125                                                        # m, raster of the floor maps


class Floor:
    """a square raster over the drawn piece of ground, in canopy metres"""
    def __init__(s, cv, res=GRID, edge=EDGE):
        q = np.concatenate([cv.square(c) for c in cv.cell]) @ cv.R.T
        s.cv, s.res, s.lo = cv, res, q.min(0) - edge
        s.n = np.ceil((q.max(0) + edge - s.lo) / res).astype(int)
        x, y = np.meshgrid(*[s.lo[i] + (np.arange(s.n[i]) + 0.5) * res for i in (0, 1)])
        s.q = np.stack([x, y], -1)
        s.P = cv.ground(s.q.reshape(-1, 2) @ cv.R).reshape(s.n[1], s.n[0], 3)
        c = np.floor((s.q - cv.o) / M).astype(int)
        s.under = np.array([[tuple(k) in cv.cell for k in r] for r in c.tolist()])

    def at(s, A, xy):
        i = np.clip(((xy @ s.cv.R.T - s.lo) / s.res).astype(int), 0, s.n - 1)
        return A[i[:, 1], i[:, 0]]


def ground_temperature(Ta, v10, G, Ld, alb):
    """surface in the sun or in shade: sun + sky radiation = own radiation + wind cooling (5.7 + 3.8 v) + 30 % stored in the ground"""
    h, t = 5.7 + 3.8 * v10 * math.log(1.5 / 0.1) / math.log(10 / 0.1), Ta
    for _ in range(60):
        f = 0.7 * ((1 - alb) * G + 0.95 * (Ld - SIG * (t + 273.15) ** 4)) - h * (t - Ta)
        t += f / (h + 0.7 * 3.8 * SIG * (t + 273.15) ** 3)
    return t


def comfort(cv, alb=0.25):
    """felt temperature (UTCI) of a standing person at every spot of the floor, average noon of June to August and of December to February.
    Weather: PVGIS typical year for Bergama (bergama_environment.json), hour 10 UTC = solar noon. Radiation on the body: Di Napoli et al. 2020
    (absorption 0.7, emissivity 0.97, half sky + half ground, fp = 0.308 cos(g (0.998 - g^2/50000))), sky part reduced to what the roof leaves open.
    On the careful side: glass lets all sun through, air and wind are the same inside and outside, the sky is weighted evenly."""
    from pythermalcomfort.models import utci
    import scipy.ndimage as nd
    A = load("bergama_environment.json")["tmy_full"]
    ms, fl = Mesh(cv.parts), Floor(cv)
    O = ms.T[ms.K != "glass"]
    n = 160
    k = np.arange(n) + 0.5
    P = fl.P.reshape(-1, 3)
    svf = 1 - np.mean([Shade(O, a, e, res=0.03).hit(P + [0, 0, 1.1]) for a, e in zip(np.degrees(np.pi * (1 + 5 ** 0.5) * k) % 360, np.degrees(np.arcsin(k / n)))], 0)
    out = {}
    for key, mon in (("sum", (6, 7, 8)), ("win", (12, 1, 2))):
        G, _, D, Ta, rh, v, _, Ld, _ = np.array([r[4:] for r in A if r[0] in mon and r[2] == 10]).mean(0)
        e = SKY[key]
        beam, fp = (G - D) / math.sin(math.radians(e)), 0.308 * math.cos(math.radians(e * (0.998 - e * e / 50000)))
        sh = Shade(O, -90.0, e)
        s = np.mean([sh.hit(P + [0, 0, z]) for z in (0.3, 0.9, 1.5)], 0)
        near = np.asarray(Image.fromarray(sh.hit(P).reshape(fl.under.shape).astype(np.float32)).resize((max(2, fl.n[0] // 24), max(2, fl.n[1] // 24)), Image.BOX).resize(tuple(fl.n), Image.BILINEAR)).ravel()      # shaded share of the 3 m around
        t1, t2 = ground_temperature(Ta, v, G, Ld, alb), ground_temperature(Ta, v, D * svf.mean(), Ld, alb)
        lw = lambda t: 0.95 * SIG * (t + 273.15) ** 4
        troof = Ta + 0.3 * G / (2 * (5.7 + 3.8 * v * 0.588 + 5))      # white panel, warmed from above, cooled on both sides
        def feel(s, svf, near):
            ld = svf * Ld + (1 - svf) * lw(troof)
            up = (1 - near) * lw(t1) + near * lw(t2) + 0.05 * ld
            r = 0.5 * ld + 0.5 * up + 0.7 / 0.97 * (0.5 * D * svf + 0.5 * alb * ((1 - near) * (G - D) + D * svf) + fp * beam * (1 - s))
            tr = (r / SIG) ** 0.25 - 273.15
            return np.asarray(utci(tdb=np.full(np.shape(tr), Ta), tr=tr, v=np.full(np.shape(tr), v), rh=np.full(np.shape(tr), rh), limit_inputs=False, round_output=False).utci)
        U = feel(s, svf, near)
        o = float(feel(np.zeros(1), np.ones(1), np.zeros(1))[0])
        u = fl.under.ravel()
        full = u & (s > 0.99)
        r = dict(map=nd.gaussian_filter(U.reshape(fl.under.shape), 0.25 / GRID, mode="nearest"), open=o, under=U[u].mean(), shade=U[full].mean(), sun=U[u & (s < 0.01)].mean(), floor=fl)
        log("%s noon: air %.1f C, humidity %.0f %%, wind %.1f m/s, sun %.0f W/m2; felt in the open %.1f C, under the roof %.1f C, there in full shade %.1f C, in sun spots %.1f C; ground %.0f C in sun, %.0f C in shade; "
            "under the roof %.0f %% of the floor over 32 C (strong heat stress), %.0f %% of 9 to 26 C (no stress), sky seen %.0f %%"
            % (key, Ta, rh, v, G, o, r["under"], r["shade"], r["sun"], t1, t2, 100 * (U[u] > 32).mean(), 100 * ((U[u] >= 9) & (U[u] <= 26)).mean(), 100 * svf[u].mean()))
        out[key] = r
    return out


def rainfall(cv, res=0.02, splash=0.12, mm_year=619.6):
    """rain without wind, one drop per 2 x 2 cm: a drop on a glass or solid panel runs down the panel (over panels that touch) to its low edge and falls there,
    a drop on a slat or beam drips off its side, the rest falls through. Spread on landing 12 cm (assumed). Rain per year 619.6 mm (water balance of the project)."""
    ms, fl = Mesh(cv.parts), Floor(cv, res)
    h, w = fl.under.shape
    T = ms.T
    P = np.concatenate([(T[..., :2] @ cv.R.T - fl.lo) / res - 0.5, T[..., 2:]], -1)
    Z, I = np.full((h, w), -1e9), np.full((h, w), -1, np.int32)
    raster(P, Z, I)
    kind = np.where(I >= 0, ms.K[I], "none")
    pan = np.isin(kind, ("glass", "solid"))
    N = ms.N[I]
    N = (N * np.sign(N[..., 2:] + 1e-12))
    g = np.where(pan[..., None], N[..., :2] @ cv.R.T, 0.0)           # downhill in canopy metres
    import scipy.ndimage as nd
    g = np.stack([nd.gaussian_filter(g[..., i], 2) for i in (0, 1)], -1)
    yy, xx = np.nonzero(pan)
    p, live = np.stack([xx, yy], 1).astype(float), np.ones(len(xx), bool)
    start, d = np.stack([xx, yy], 1), np.zeros((len(xx), 2))
    for _ in range(1500):
        i = np.nonzero(live)[0]
        if not len(i):
            break
        a = np.clip(p[i].round().astype(int), 0, [w - 1, h - 1])
        on = pan[a[:, 1], a[:, 0]]
        live[i[~on]] = False
        i, a = i[on], a[on]
        v = g[a[:, 1], a[:, 0]]
        v = v / (np.linalg.norm(v, axis=1)[:, None] + 1e-9)
        d[i], p[i] = v, p[i] + v
    if live.any():
        log("FLAG rain: %.1f %% of the drops on panels never reach an edge" % (100 * live.mean()))
    near = nd.distance_transform_edt(np.isin(kind, ("beam", "slat", "tree")) | pan, return_distances=False, return_indices=True)
    e = np.clip((p + d * 1.0).round().astype(int), 0, [w - 1, h - 1])
    out = np.zeros((h, w))
    def fall(x, y):                                                  # off the side of the beam or slat
        np.add.at(out, (near[0][y, x], near[1][y, x]), 1.0)
    fall(e[:, 0], e[:, 1])
    ys, xs = np.nonzero(np.isin(kind, ("beam", "slat", "tree")))
    fall(xs, ys)
    out[kind == "none"] += 1.0
    A = nd.gaussian_filter(out, splash / res, mode="nearest")
    u = fl.under
    area = pan.sum() * res * res
    r = dict(map=A, floor=fl, dry=(A[u] < 0.1).mean(), Z=Z, kind=kind, g=g, pan=pan, out=out, year=area * mm_year / 1000, area=area)
    log("rain: %.1f m2 of panels (%.0f %% of the roof), %.0f m3 of water a year run off them; floor under the roof: %.0f %% dry (under a tenth of the rain), %.0f %% gets more than twice the rain, most %.0f times"
        % (area, 100 * pan[u].mean(), r["year"], 100 * r["dry"], 100 * (A[u] > 2).mean(), A[u].max()))
    return r


def drip_edges(V, zv, tris, ptype):
    """as _drip_edges of bergama_acbuild_v2_20dc.py: the module edges (i, j) where rain leaves the watertight roof: a panel falls to the edge and the triangle
    beyond is slats, open air or a panel that falls to the same edge"""
    out_ = {}
    for t3, pt_ in zip(tris, ptype):
        (x1, y1), (x2, y2), (x3, y3) = [V[k] for k in t3]
        z1, z2, z3 = [zv[k] for k in t3]
        det = (x2 - x1) * (y3 - y1) - (x3 - x1) * (y2 - y1)
        gx, gy = ((z2 - z1) * (y3 - y1) - (z3 - z1) * (y2 - y1)) / det, ((x2 - x1) * (z3 - z1) - (x3 - x1) * (z2 - z1)) / det
        gl = math.hypot(gx, gy)
        for m in range(3):
            i, j, o = t3[m], t3[(m + 1) % 3], t3[(m + 2) % 3]
            nx, ny = V[j][1] - V[i][1], V[i][0] - V[j][0]          # square to the edge, turned away from the third corner
            if nx * (V[o][0] - V[i][0]) + ny * (V[o][1] - V[i][1]) > 0:
                nx, ny = -nx, -ny
            f_ = -(gx * nx + gy * ny) / (gl * math.hypot(nx, ny)) if gl > 0.002 else 0.0   # 1 = straight to the edge
            out_.setdefault((min(i, j), max(i, j)), []).append((pt_ != "sliced", f_))
    return [e for e, L in sorted(out_.items()) if any(w and f_ > 0.1 for w, f_ in L)
            and not any(w and f_ < -0.1 for w, f_ in L)]


def drains(cv):
    """the slot drains in the paving [(a, b)] in m: under every drip edge of the glass and solid panels"""
    V, z, tris, kinds = [], [], [], []
    for k, v, _ in cv.parts:
        if k in ("glass", "solid"):
            t = []
            for p in sorted(v.tolist(), key=lambda p: -p[2]):
                i = next((i for i, n in enumerate(V) if math.hypot(n[0] - p[0], n[1] - p[1]) < 0.25), len(V))
                if i == len(V):
                    V.append(p[:2])
                    z.append(p[2])
                if i not in t:
                    t.append(i)
            tris.append(t)
            kinds.append(k)
    return [np.array([V[i], V[j]]) for i, j in drip_edges(V, z, tris, kinds)]


def plan_outline(cv):
    P = [Polygon(p) for p in json.load(open(arg("--plan")))]
    foot = unary_union([Polygon(cv.square(c)).buffer(0.01) for c in cv.cell])
    P = [Polygon(np.array(p.exterior.coords) - cv.org[:2]).buffer(0) for p in P]
    P = [p for p in P if p.geom_type == "Polygon"]
    u = unary_union([p.buffer(0.35, join_style=2) for p in P]).buffer(-0.35, join_style=2)       # the joining distance of the model script
    u = max(getattr(u, "geoms", [u]), key=lambda g: g.intersection(foot).area)
    u = u.buffer(0.3, join_style=2).buffer(-0.6, join_style=2).buffer(0.3, join_style=2).simplify(0.15)
    log("outline of the masterplan %.1f m2, squares %.1f m2, both %.1f m2" % (u.area, foot.area, u.intersection(foot).area))
    return np.array(u.exterior.coords)[:-1]


def arrow(s, a, b, col, mm=0.25, head=1.5):
    a, b = np.array(a, float), np.array(b, float)
    L = np.linalg.norm(b - a)
    if L < 0.5:
        return
    d = (b - a) / L
    n = np.array([-d[1], d[0]])
    h = min(head, 0.6 * L)
    s.poly([[a, b - d * h * 0.7]], None, col, mm, close=False)
    s.poly([[b, b - d * h + n * h * 0.4, b - d * h - n * h * 0.4]], col)


def ramp(stops):
    x, c = np.array([p[0] for p in stops], float), np.array([p[1] for p in stops], float)
    return lambda v: np.stack([np.interp(v, x, c[:, i]) for i in range(3)], -1)


def page(cv, out):
    s = Sheet()
    ring = plan_outline(cv) if arg("--plan") else None
    P = json.load(open(arg("--people") or os.path.join(DATA, "canopy_system_v3.json")))
    who = lambda k: [(n, a, f) for n, a, f in P.get(k, [])]
    x0, gap = 150.0, 8.0
    cw = (W - x0 - 2 * gap) / 3
    tint = lambda c, f: np.array(c) * f + (1 - f)
    only = (arg("--only") or "hero,steps,sum,win,rain").split(",")

    def squares(v, ox, oy, cells, col, mm):
        v.lines(s, ox, oy, [cv.ground(np.array(e)) for c in cells for q in [cv.square(c)] for e in zip(q, np.roll(q, -1, 0))], col, mm)

    def floor(sets):
        def f(xy):
            col, at = np.tile(LIGHT, (len(xy), 1)), np.floor((xy @ cv.R.T - cv.o) / M).astype(int).tolist()
            for cells, c in sets:
                cells = set(cells)
                col[np.array([tuple(k) in cells for k in at], bool)] = c
            return col
        return f

    X = [c for c, k in cv.cell.items() if k == "X"]
    for i, title in enumerate(("Set out on a 3 m grid", "Trees every third row", "Steel beams tie the trees") if "steps" in only else ()):
        ox, yv = x0 + i * (cw + gap), 7.5
        s.text(ox, 5.0, str(i + 1), "drawing_title", bold=True)
        s.text(ox + 6.5, 5.0, title, "caption")
        v = View(cv, cw, 34.0)
        if i == 0:
            v.draw(s, ox, yv, (), COL, floor=floor([(cv.cell, tint(TIMBER, 0.6))]))
            squares(v, ox, yv, cv.cell, LINE, 0.13)
            if ring is None:                                         # the outer edge of the squares
                ring = np.array(unary_union([Polygon(cv.square(c)).buffer(0.01, join_style=2) for c in cv.cell]).exterior.coords)[:-1]
            s.poly([v.mm(cv.ground(ring))[:, :2] + [ox, yv]], None, MARK, 0.7)
            for x, y, a, b in P["three"]:
                p = v.mm(cv.ground(np.array([x, y]) @ cv.R))[:2] + [ox + a, yv + b]
                s.text(p[0], p[1] + 1.7, "3 m", "drawing_label", al="c")
        elif i == 1:
            v.draw(s, ox, yv, ("tree",), dict(COL, tree=MARK), extra=[n for n, c in enumerate(cv.tcell) if c not in X],
                   floor=floor([(cv.cell, tint(TIMBER, 0.25)), (X, tint(TIMBER, 0.75))]), people=who("2"))
            squares(v, ox, yv, cv.cell, LINE, 0.13)
        else:
            v.draw(s, ox, yv, ("tree", "beam"), dict(COL, beam=MARK), people=who("3"))

    top, ch, D = 57.0, 56.0, 16.0                                    # the floor is pulled out D mm below the canopy
    k = View(cv, cw, ch - D).k
    feel = comfort(cv) if set(only) & set(SKY) else None
    for i, key in enumerate(("sum", "win", "rain")):
        if key not in only:
            continue
        ox = x0 + i * (cw + gap)
        low, up = View(cv, cw, ch, k=k, off=(0, D / 2)), View(cv, cw, ch, k=k, off=(0, -D / 2))
        s.text(ox, 48.5, {"sum": "Summer noon", "win": "Winter noon", "rain": "Rain"}[key], "caption", bold=True)
        posts = [np.array([up.mm(cv.ground(p[:2]))[:2], low.mm(cv.ground(p[:2]))[:2]]) + [ox, top] for p in cv.plates]
        if key in SKY:
            r = feel[key]
            lo, hi = r["shade"], r["open"]
            col = ramp([(lo, WET * 0.92), ((lo + hi) / 2, np.array([1.0, 1, 1]) * 0.97), (hi, MARK)])
            low.draw(s, ox, top, (), COL, floor=lambda xy: col(r["floor"].at(r["map"], xy)), people=who(key))
            s.poly(posts, None, LINE, 0.13, close=False, dash="[1.2 1.2] 0")
            up.draw(s, ox, top, ALL, COL, sun=(-90.0, SKY[key]), shadow=0.62, ground=False)
            s.text(ox, 54.0, "Feels %.0f \u00b0C outside, %.0f \u00b0C under it" % (hi, r["under"]), "drawing_label")
            a = np.array([*(np.array(P["sun_at"], float) @ cv.R), 0.0])     # the sun, in its true direction seen from the middle of the roof
            a[2] = cv.ground(a[:2])[2] + 4.6
            a, b = up.mm(np.array([a, a + frame(-90.0, SKY[key])[2]]))[:, :2] + [ox, top]
            u = (b - a) / np.linalg.norm(b - a)
            c = a + u * (a[1] - top - 1.0) / -u[1]
            s.poly([[c - u * 1.8, a]], None, MARK, 0.35, close=False)
            t = np.linspace(0, 2 * np.pi, 33)
            s.poly([np.stack([c[0] + 1.8 * np.cos(t), c[1] + 1.8 * np.sin(t)], 1)], MARK)
            s.text(ox + cw, 48.5, "sun at %.0f\u00b0" % SKY[key], "caption", al="r")
            bx = ox + s.width("%.0f" % lo, "drawing_label") + 1.5
            s.text(ox, 119.8, "%.0f" % lo, "drawing_label")
            for n in range(30):
                s.poly([[(bx + n, 116.6), (bx + n + 1.03, 116.6), (bx + n + 1.03, 119.8), (bx + n, 119.8)]], col(np.array(lo + (hi - lo) * (n + 0.5) / 30)))
            s.text(bx + 31.5, 119.8, "%.0f \u00b0C felt" % hi, "drawing_label")
        else:
            r = rainfall(cv)
            dry = np.array([1.0, 1, 1]) * 0.99
            col = ramp([(0.05, dry), (0.9, tint(WET, 0.75)), (1.2, tint(WET, 0.75)), (4.0, DROP * 0.8)])
            fl = r["floor"]
            low.draw(s, ox, top, (), COL, floor=lambda xy: col(fl.at(r["map"], xy)), people=who(key))
            s.poly(posts, None, LINE, 0.13, close=False, dash="[1.2 1.2] 0")
            up.draw(s, ox, top, ALL, COL, ground=False, shadow=0.85)
            s.text(ox, 54.0, "%.0f m\u00b3 a year, stored below paving" % r["year"], "drawing_label")
            s.text(ox + cw, 48.5, "%.0f %% stays dry" % (r["dry"] * 100), "caption", al="r")
            low.lines(s, ox, top, [cv.ground(e) for e in drains(cv)], INK, 0.5)
            rain_lines(cv, s, r, up, low, ox, top)
            x = ox
            for c, w in ((dry, "dry"), (tint(WET, 0.75), "rain"), (INK, "slot drain")):
                s.poly([[(x, 116.4), (x + 3.4, 116.4), (x + 3.4, 119.8), (x, 119.8)]], c, LINE, 0.13)
                x = s.text(x + 4.8, 119.8, w, "drawing_label") + 4.0
    if "hero" in only:
        hero(cv, s, View, who("hero"), P["hero_labels"])
    s.poly([[(143.5, 0), (143.5, H)]], None, LINE, 0.13, close=False)
    s.doc.save(os.path.join(out, "canopy_system.pdf"), garbage=4, deflate=True)
    s.pg.get_pixmap(dpi=300).save(os.path.join(out, "canopy_system_preview.png"))
    log("FLAG in the log" if any("FLAG" in t for t in LOG) else "RESULT ok")


def rain_lines(cv, s, r, up, low, ox, oy):
    """what the simulation did: drops above the roof, arrows down every panel, drops off the low edges, and drops through the slats down to the floor"""
    fl, Z, kind = r["floor"], r["Z"], r["kind"]
    seen = lambda p: up.Z[int(np.clip(p[1] / PX, 0, up.Z.shape[0] - 1)), int(np.clip(p[0] / PX, 0, up.Z.shape[1] - 1))] <= p[2] + 0.05
    at = lambda q: tuple(np.clip(((np.asarray(q) - fl.lo) / fl.res).astype(int), 0, fl.n - 1)[::-1])

    def fall(q, z, dash, gap, phase, col, mm):
        """a dashed line straight down from height z to the pulled out floor; hidden where the canopy stands in front"""
        w = q @ cv.R
        a, f = up.mm(np.array([*w, z])), up.mm(cv.ground(w))
        end, y, L = low.mm(cv.ground(w))[1], a[1] + phase, []
        while y < end:
            y2 = min(end, y + dash)
            t = [np.array([a[0], v, a[2] + (f[2] - a[2]) * (v - a[1]) / (f[1] - a[1])]) for v in (y, y2)]
            if all(seen(p) for p in t):
                L.append([(ox + a[0], oy + y), (ox + a[0], oy + y2)])
            y = y2 + gap
        s.poly(L, None, col, mm, close=False)

    g = np.random.default_rng(4)
    top = Z.max() + 0.9
    q0, q1 = fl.lo + 0.3, fl.lo + fl.n * fl.res - 0.3
    for x in np.arange(q0[0] + 0.4, q1[0], 1.5):
        for y in np.arange(q0[1] + 0.4, q1[1], 1.5):
            q = np.array([x, y]) + g.uniform(-0.45, 0.45, 2)
            i = at(np.clip(q, q0, q1))
            if not fl.under[i]:
                continue
            w = q @ cv.R
            z = Z[i] if kind[i] != "none" else None
            if z is None:
                fall(q, top - g.uniform(0, 0.4), 1.1, 1.5, 0, DROP, 0.16)
            else:
                for h in np.arange(z + 0.15 + g.uniform(0, 0.3), top, 0.75):
                    p = up.mm(np.array([[*w, h], [*w, h + 0.32]]))
                    if seen(p[0]):
                        s.poly([p[:, :2] + [ox, oy]], None, DROP, 0.16, close=False)
    import scipy.ndimage as nd
    for k, v, _ in cv.parts:                                         # one arrow down every panel
        if k in ("glass", "solid"):
            c = (v[:, :2] @ cv.R.T).mean(0)
            d = r["g"][at(c)]
            d = d / (np.linalg.norm(d) + 1e-9)
            f = next((f for f in np.arange(0.8, 0.2, -0.05) if r["pan"][at(c - d * f)] and r["pan"][at(c + d * f)]), 0.2)     # both ends stay on the panel
            q = np.array([c - d * f, c + d * f])
            p = up.mm(np.c_[q @ cv.R, [Z[at(t)] + 0.12 for t in q]])
            if seen(p[0]) and seen(p[1]):
                arrow(s, p[0][:2] + [ox, oy], p[1][:2] + [ox, oy], DROP * 0.8, 0.28)
    A = r["map"].copy()                                              # the drip lines, one falling line every 80 cm, heaviest first
    zp = nd.maximum_filter(np.where(r["pan"], Z, -1e9), 21)
    A[zp < -1e8] = 0
    ys, xs = np.nonzero(A > 2.2)
    o = np.argsort(-A[ys, xs])
    left = np.stack([xs, ys], 1)[o]
    while len(left):
        c = left[0]
        fall(fl.lo + (c + 0.5) * fl.res, zp[c[1], c[0]] - 0.1, 0.9, 0.55, g.uniform(0, 0.6), DROP * 0.8, 0.26)
        left = left[np.hypot(*(left - c).T) > 0.8 / fl.res]


def hero(cv, s, View, people, L):
    """the finished canopy; every name points at the visible spot of its part nearest to the wanted place"""
    w, h, oy = 141.0, 96.0, 13.0
    v = View(cv, w, h, edge=1.0, tilt=float(arg("--herotilt", 16)))
    v.draw(s, 0, oy, ALL, COL, people=people)
    ms, g = Mesh(cv.parts), np.random.default_rng(1)
    for kind, words, tx, ty, wx, wy, al in L:
        t = ms.T[ms.K == kind]
        b = g.dirichlet((1, 1, 1), (len(t), 60))
        q = v.mm(np.einsum("nkc,ncd->nkd", b, t).reshape(-1, 3))
        x, y = np.clip((q[:, 0] / PX).astype(int), 1, v.Z.shape[1] - 2), np.clip((q[:, 1] / PX).astype(int), 1, v.Z.shape[0] - 2)
        q = q[np.all([q[:, 2] >= v.Z[y + a, x + b_] - 0.04 for a in (-1, 0, 1) for b_ in (-1, 0, 1)], 0)][:, :2] + [0, oy]
        a = q[np.argmin(np.hypot(*(q - [wx, wy]).T))]
        up = ty < a[1]
        s.poly([[a, (a[0], ty + 1.6 if up else ty - 4.4)]], None, INK, 0.18, close=False)
        d = np.linspace(0, 2 * np.pi, 17)
        s.poly([np.stack([a[0] + 0.6 * np.cos(d), a[1] + 0.6 * np.sin(d)], 1)], INK)
        s.text(a[0] + tx, ty, words, "drawing_label", al=al)


def main():
    if arg("--svg"):
        outlines(arg("--plan"), arg("--svg"))
    out = arg("--out", "canopy_system")
    os.makedirs(out, exist_ok=True)
    cv = Canopy(read_canopy())
    page(cv, out)


if __name__ == "__main__":
    main()
