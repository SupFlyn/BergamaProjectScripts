# -*- coding: utf-8 -*-
"""bergama_canopy_system_v2.py (24 Dec 2026): concept sheet A0-2, box "Canopy system" (395.5 x 121 mm without its title).
One real canopy of the slim canopy model (Archicad file Bergama_AC_v2.20db_canopies.pln, exported shapes), drawn seven times in the same 3D view:
large with the names and sizes of its parts, three steps of the rule that makes it, and what it does in summer sun, winter sun and rain.
Runs without Archicad: python bergama_canopy_system_v2.py --shapes canopy_shapes.json --at X,Y --side 180 --out DIR [--only hero,1,2,3,sum,win,rain]
--at = survey point inside the canopy to draw; figures, names and their places = kit/Data/canopy_system_v2.json (metres on the canopy's own grid; the log prints it), another file with --people.
--plan FILE shows the masterplan's canopy outline in step 1 (written by --svg MASTERPLAN.svg --plan FILE); without it step 1 shows the edge of the built squares.
Shares of shade and of dry ground are counted from the model. Works when it ends with "RESULT ok" and writes canopy_system.pdf. Needs numpy, numba, shapely, pillow, pymupdf, mapbox_earcut."""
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

    def draw(s, sh, ox, oy, show, colour, sun=None, shadow=0.72, floor=None, floor_edge=True, people=(), extra=(), glass_shadow=True, crease=30):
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
        a = np.asarray(Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).resize((n[1] // 2, n[0] // 2), Image.BOX))
        b = io.BytesIO()
        Image.fromarray(a).save(b, "PNG")
        sh.pg.insert_image(fitz.Rect(ox * MM, oy * MM, (ox + s.w) * MM, (oy + s.h) * MM), stream=b.getvalue())
        s.Z, s.Zo = Z, Zo
        if floor_edge:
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


def inside_of(cv, P):
    """where the drawn people stand: the log says what they stand in, so that a picture never shows the wrong thing"""
    ms = Mesh(cv.parts)
    t = {"rain": Shade(ms.T[np.isin(ms.K, ("glass", "solid"))], -90.0, 89.99)}
    t.update((k, Shade(ms.T[ms.K != "glass"], -90.0, e)) for k, e in SKY.items())
    for k, sh in t.items():
        for n, a, f in P.get(k, []):
            log("%s: figure at %.1f %.1f stands %s" % (k, *a, "under cover" if sh.hit(cv.ground(np.array(a, float) @ cv.R)[None] + [0, 0, 0.05])[0] else "in the open"))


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


def shares(cv):
    """shares of the ground under the roof: in shade at noon in summer and winter, and dry when rain falls straight down; 5 cm raster, glass gives no shade"""
    g = np.arange(0.025, M, 0.05)
    x, y = np.meshgrid(g, g)
    q = np.concatenate([(np.stack([x.ravel(), y.ravel()], 1) + np.array(c) * M + cv.o) @ cv.R for c in cv.cell])
    p = cv.ground(q)
    ms = Mesh(cv.parts)
    pan = np.isin(ms.K, ("glass", "solid"))
    r = dict((k, Shade(ms.T[ms.K != "glass"], -90.0, e).hit(p).mean()) for k, e in SKY.items())
    r["dry"] = Shade(ms.T[pan], -90.0, 89.99).hit(p).mean()
    log("squares, first corner in canopy metres: " + "  ".join("%s %.1f %.1f" % (k, *(np.array(c) * M + cv.o)) for c, k in sorted(cv.cell.items())))
    log("trees in canopy metres: " + "  ".join("%.1f %.1f" % tuple(p[:2] @ cv.R.T) for p in cv.plates))
    log("ground under the roof: %.1f m2; shade 21 June noon (sun %.1f deg) %.1f %%, 21 December noon (%.1f deg) %.1f %%; under a panel %.1f %%"
        % (len(cv.cell) * M * M, SKY["sum"], r["sum"] * 100, SKY["win"], r["win"] * 100, r["dry"] * 100))
    return r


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


def page(cv, out):
    only = (arg("--only") or "hero,1,2,3,sum,win,rain").split(",")
    s, S_ = Sheet(), shares(cv)
    dry = Shade((lambda m: m.T[np.isin(m.K, ("glass", "solid"))])(Mesh(cv.parts)), -90.0, 89.99)
    ring = plan_outline(cv) if arg("--plan") else None
    P = json.load(open(arg("--people") or os.path.join(DATA, "canopy_system_v2.json")))
    inside_of(cv, P)
    who = lambda k: [(n, a, f) for n, a, f in P.get(k, [])]
    x0, gap = 150.0, 8.0
    cw = (W - x0 - 2 * gap) / 3
    ch, top = 50.0, 9.0
    cell = lambda i: (x0 + (i % 3) * (cw + gap), (i // 3) * 61.5)
    tint = lambda c, f: np.array(c) * f + (1 - f)

    def squares(v, ox, oy, cells, col, mm, hide=True):
        v.lines(s, ox, oy, [cv.ground(np.array(e)) for c in cells for q in [cv.square(c)] for e in zip(q, np.roll(q, -1, 0))], col, mm, hide=hide)

    def inside(cells):
        cells = set(cells)
        return lambda xy: np.array([tuple(c) in cells for c in np.floor((xy @ cv.R.T - cv.o) / M).astype(int).tolist()], bool)

    def floor(sets):
        def f(xy):
            col = np.tile(LIGHT, (len(xy), 1))
            for cells, c in sets:
                col[inside(cells)(xy)] = c
            return col
        return f

    X = [c for c, k in cv.cell.items() if k == "X"]
    for i, key in enumerate(("1", "2", "3", "sum", "win", "rain")):
        if key not in only:
            continue
        ox, oy = cell(i)
        v = View(cv, cw, ch)
        yv = oy + top + 1.5
        if key in "123":
            s.text(ox, oy + 5.0, key, "drawing_title", bold=True)
            s.text(ox + 6.5, oy + 5.0, {"1": "Set out on a 3 m grid", "2": "Trees every third row", "3": "Steel beams tie the trees"}[key], "caption")
        else:
            s.text(ox, oy + 5.0, {"sum": "Summer noon", "win": "Winter noon", "rain": "Rain"}[key], "caption", bold=True)
            t = {"sum": "%.0f %% shade" % (S_["sum"] * 100), "win": "%.0f %% shade" % (S_["win"] * 100), "rain": "%.0f %% stays dry" % (S_["dry"] * 100)}[key]
            s.text(ox + cw, oy + 5.0, t, "caption", al="r")
        if key == "1":
            v.draw(s, ox, yv, (), COL, floor=floor([(cv.cell, tint(TIMBER, 0.6))]))
            squares(v, ox, yv, cv.cell, LINE, 0.13)
            if ring is not None:
                s.poly([v.mm(cv.ground(ring))[:, :2] + [ox, yv]], None, MARK, 0.7)
            else:                                                    # the outer edge of the squares, and the size of one square
                u = unary_union([Polygon(cv.square(c)).buffer(0.01, join_style=2) for c in cv.cell])
                s.poly([v.mm(cv.ground(np.array(u.exterior.coords)[:-1]))[:, :2] + [ox, yv]], None, MARK, 0.7)
            for x, y, a, b in P.get("three", []):
                p = v.mm(cv.ground(np.array([x, y]) @ cv.R))[:2] + [ox + a, yv + b]
                s.text(p[0], p[1] + 1.7, "3 m", "drawing_label", al="c")
        elif key == "2":
            v.draw(s, ox, yv, ("tree",), dict(COL, tree=MARK), extra=[i for i, c in enumerate(cv.tcell) if c not in X], floor=floor([(cv.cell, tint(TIMBER, 0.25)), (X, tint(TIMBER, 0.75))]), people=who(key))
            squares(v, ox, yv, cv.cell, LINE, 0.13)
            s.text(ox + 1, oy + top + 48.5, "+ one at free ends", "drawing_label", col=LINE)
        elif key == "3":
            v.draw(s, ox, yv, ("tree", "beam"), dict(COL, beam=MARK), people=who(key))
        elif key in SKY:
            v.draw(s, ox, yv, ALL, COL, sun=(-90.0, SKY[key]), shadow=0.62, people=who(key))
            a = np.array([*(np.array(P["sun_at"], float) @ cv.R), 0.0])     # the sun, in its true direction seen from the middle of the roof
            a[2] = cv.ground(a[:2])[2] + 4.6
            a, b = v.mm(np.array([a, a + frame(-90.0, SKY[key])[2]]))[:, :2] + [ox, yv]
            u = (b - a) / np.linalg.norm(b - a)
            c = a + u * (a[1] - yv - 0.5) / -u[1]
            s.poly([[c - u * 2.8, a]], None, MARK, 0.35, close=False)
            t = np.linspace(0, 2 * np.pi, 33)
            s.poly([np.stack([c[0] + 2.0 * np.cos(t), c[1] + 2.0 * np.sin(t)], 1)], MARK)
            s.text(c[0] + 3.4, c[1] + 1.7, "%.0f\u00b0" % SKY[key], "drawing_label")
        else:
            wet = lambda xy: np.where(dry.hit(cv.ground(xy))[:, None], LIGHT, tint(WET, 0.9))
            v.draw(s, ox, yv, ALL, COL, floor=wet, shadow=0.93, people=who(key))
            g = np.random.default_rng(3)
            q0, q1 = (v.plate @ cv.R.T).min(0), (v.plate @ cv.R.T).max(0)
            E = []
            ztop = max(p[:, 2].max() for k, p, _ in cv.parts) + 1.0
            for a in np.arange(q0[0] + 0.4, q1[0], 1.5):
                for b in np.arange(q0[1] + 0.4, q1[1], 1.5):
                    xy = (np.array([a, b]) + g.uniform(-0.4, 0.4, 2)) @ cv.R
                    p = cv.ground(xy)
                    if dry.hit(p[None])[0]:                             # stops on the panel
                        q = np.array([[*xy, z] for z in (ztop, p[2])])
                        zz = dry.Z[int(round(((q[1] @ dry.R.T)[1] - dry.o[1]) / dry.res)), int(round(((q[1] @ dry.R.T)[0] - dry.o[0]) / dry.res))]
                        low = zz + 0.05
                    else:
                        low = p[2]
                    z = ztop - g.uniform(0, 0.9)
                    while z > low:
                        E.append(np.array([[*xy, z], [*xy, max(low, z - 0.7)]]))
                        z -= 1.25
            v.lines(s, ox, yv, E, DROP, 0.22)
    if "hero" in only:
        hero(cv, s, View, who("hero"), P.get("hero_labels", {}))
    s.poly([[(143.5, 0), (143.5, H)]], None, LINE, 0.13, close=False)
    s.doc.save(os.path.join(out, "canopy_system.pdf"), garbage=4, deflate=True)
    s.pg.get_pixmap(dpi=300).save(os.path.join(out, "canopy_system_preview.png"))
    log("FLAG in the log" if any("FLAG" in t for t in LOG) else "RESULT ok")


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
