# -*- coding: utf-8 -*-
"""Floor plans 1:200 of N6 from its layout table, before the Archicad model exists (24 Dec 2026).

Rooms, doors, decks and rails come from bergama_n6_layout_v27.py; walls, windows and furniture are made by the same
functions that build the Archicad model (bergama_n6_building_v121.py), so the model that follows shows the same plans.
Pens and text sizes = kit/Data/element_pens_v7.json and text_sizes_v1.json, as in the 1:200 sheets.
NOT drawn: roof line and slanted columns (they come with the model).

python3 bergama_n6_floor_plans_v1.py [--out folder]      -> ground_floor_1_200.pdf, first_floor_1_200.pdf, .png beside them
"""
import argparse, importlib, json, math, os, types
import pymupdf as fitz
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box
from shapely.ops import unary_union
from shapely.prepared import prep

VER = "v27"                         # layout table and zone plan of this version
LAY = importlib.import_module("bergama_n6_layout_" + VER)

HERE = os.path.dirname(os.path.abspath(__file__))
TURN = 325.1244                     # x axis of the building from east, masterplan 124 (bergama_n6_masterplan_outline_v1.py)
MM = 72.0 / 25.4
S = 5.0 * MM                        # page points per metre at 1:200
CHANGE = [                          # what the layout needs in the functions of v121 (goes into the next building script)
    ("WALL_INT = 0.15", "WALL_INT = %.2f" % LAY.WALL_IN, 1), ('("ex", 0.36', '("ex", %.2f' % LAY.WALL_OUT, 3),
    ("EXT_IN, EXT_OUT = 0.36", "EXT_IN, EXT_OUT = %.2f" % LAY.WALL_OUT, 1),
    ("u0, u1 = max(s[\"a\"], lo) + 0.36, min(s[\"b\"], hi) - 0.36", "u0, u1 = max(s[\"a\"], lo) + 0.40, min(s[\"b\"], hi) - 0.40", 1),
    ("cl, ch = lo + 0.25 + w / 2.0, hi - 0.25 - w / 2.0",                                # a corner door keeps clear of the outside wall
     "cl, ch = lo + mrg(r, sd, c, lo, -1) + w / 2.0, hi - mrg(r, sd, c, hi, 1) - w / 2.0", 1),
    ("def gen_openings():\n", """def mrg(r, sd, c, q, sg):
    v, u = c + (0.5 if sd in "WS" else -0.5), q + sg * 0.05
    return 0.25 if room_at(r["fl"], *((v, u) if sd in "EW" else (u, v))) else 0.5


def gen_openings():
""", 1),
    ('win_lo = r["x0"] < -11.0', "win_lo = False", 1),                                  # window side of the big labs is now x 117
    ("(y - y0) if fu == 0.0 else (x - x0), 180.0, seat=1)", "(y - y0) if fu == 0.0 else (x - x0), 0.0, seat=1)", 1),   # audience looks to the stage on the right
    ("n += hp(x0 + 1.8 + 0.9 * i, y,", "n += hp(x1 - 1.8 - 0.9 * i, y,", 1), ("hp(x1 - 0.9, ym + dy,", "hp(x0 + 0.9, ym + dy,", 1),
    ('    elif k == "play":\n', '''    elif k == "recep":
        o("Office Desk Rect", 1.6, Wd / 2.0 - 0.7, UPL)
        o("Office Desk Rect", 1.6, Wd / 2.0 + 0.7, UPL)
        o("Office Chair 04", 0.75, Wd / 2.0, UPL, seat=1)
        for u in (5.6, 9.2):
            sofa_group(u, 1.9)
        o("Houseplant Model", L - 0.4, 0.4, VP)
    elif k == "guard":
        for u in (L - 0.9, 0.9, L / 2.0):
            if o("Office Desk Rect", u, Wd - 0.35, VM):
                o("Office Chair 04", u, Wd - 1.1, VP, seat=1)
                break
    elif k == "study":
        along("Bookshelf 02", "lo", 0.3, L - 0.3)
        u = 2.6
        while u <= L - 1.8:
            for v in (3.2, 6.4):
                table_block(u, v, 2, chair="Chair 05", pitch=0.8)
            u += 4.1
    elif k == "play":
''', 1)]


def building():
    src = open(os.path.join(HERE, "bergama_n6_building_v121.py"), encoding="utf-8").read()
    for old, new, n in CHANGE:
        if n and src.count(old) != n:
            raise SystemExit("STOP: %d x %r in v121, expected %d" % (src.count(old), old, n))
        src = src.replace(old, new) if n else src
    m = types.ModuleType("n6")
    m.__file__ = __file__
    exec(compile(src, "bergama_n6_building_v121", "exec"), m.__dict__)
    m.DECKS[:] = [(n, x0, y0, x1, y1) for n, x0, y0, x1, y1 in LAY.DECKS]
    m.FOLDW[:], m.OUTSEAT[:], m.VCOL[:] = LAY.FOLDW, LAY.OUTSEAT, []
    m.BLANK.clear(), m.BLANK.update(LAY.BLANK)
    LAY.layout(m.R)
    m.gen_walls()
    for fl, ax, c, a, b, lo, hi in LAY.THICK:
        q = [s for s in m.SEG if s["fl"] == fl and s["ax"] == ax and abs(s["c"] - c) < 1e-6 and s["k"][0] == "in" and s["a"] > a - 1e-6 and s["b"] < b + 1e-6]
        for s in q:
            s["c"], s["k"] = (lo + hi) / 2, ("in", hi - lo) + s["k"][2:]
        print("thick wall at %s: %.2f m, length %.2f of %.2f m" % (c, hi - lo, sum(s["b"] - s["a"] for s in q), b - a))
    m.gen_openings()
    m.clear_rects()
    for fl, ax, c, a, b, lo, hi in LAY.THICK:                   # clear room rectangles end at the faces of the thick wall
        k = "x" if ax == "v" else "y"
        for r in m.ROOMS:
            if r["fl"] == fl and min(b, r[("y" if ax == "v" else "x") + "1"]) - max(a, r[("y" if ax == "v" else "x") + "0"]) > 0.01:
                if abs(r[k + "0"] - c) < 1e-6:
                    r["c" + k + "0"] = max(r["c" + k + "0"], hi)
                if abs(r[k + "1"] - c) < 1e-6:
                    r["c" + k + "1"] = min(r["c" + k + "1"], lo)
    for r in m.ROOMS:
        if r["kind"] and r["kind"] not in ("stair", "void", "tech0") and m.furnish(r) == 0:
            m.log("FLAG no furniture in %s (floor %d)" % (r["name"], r["fl"]))
    for nm, fl, x0, y0, x1, y1, kd in LAY.OUTSEAT:
        m.furnish({"fl": fl, "kind": kd, "key": nm, "name": nm, "cx0": x0, "cy0": y0, "cx1": x1, "cy1": y1, "x0": x0, "y0": y0, "x1": x1, "y1": y1})
    m.clash_pass()
    return m


def seg_box(s, a, b, grow=0.0):
    t, sd = s["k"][1], s["k"][2]
    lo, hi = (s["c"] - t / 2, s["c"] + t / 2) if not sd else (s["c"] - t, s["c"]) if sd < 0 else (s["c"], s["c"] + t)
    lo, hi = lo - grow, hi + grow
    return box(lo, a, hi, b) if s["ax"] == "v" else box(a, lo, b, hi)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=".")
    a_ = ap.parse_args()
    os.makedirs(a_.out, exist_ok=True)
    m = building()
    data = lambda f: json.load(open(os.path.join(HERE, "..", "Data", f), encoding="utf-8"))
    E = {e["key"]: e for e in data("element_pens_v7.json")["elements"]}
    TX = {s["key"]: s["min_mm"] for s in data("text_sizes_v1.json")["sizes"]}
    rgb = lambda h: tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    wd = lambda k: E[k]["mm"]["1:200"] * MM
    ln, fi = (lambda k: rgb(E[k]["line"])), (lambda k: rgb(E[k]["fill"][0]))
    ff = next(p for p in (r"C:\Windows\Fonts\arial.ttf", "/usr/share/fonts/truetype/msttcorefonts/Arial.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf") if os.path.exists(p))
    F = fitz.Font(fontfile=ff)
    pt = lambda k: TX[k] / 0.716 * MM
    ROOMC = {"pub": "room_public", "circ": "room_circ", "serv": "room_service"}
    PW, PH = (LAY.X1 - LAY.X0 + 9) * S, 297 * MM
    X0, Y1 = LAY.X0 - 4.5, 18 + 2.0                                 # top left corner of the page in building metres
    X, Y = (lambda x: (x - X0) * S), (lambda y: (Y1 - y) * S)
    num, sizes = {}, []
    for fl, title, level in ((0, "Ground floor", u"\u00b10.00"), (1, "First floor", "+3.50")):
        doc = fitz.open()
        pg = doc.new_page(width=PW, height=PH)

        def poly(g, fill=None, line=None, w=0.0, dash=None):
            sh = pg.new_shape()
            n = 0
            for p in getattr(g, "geoms", [g]):
                if p.geom_type != "Polygon" or p.is_empty:
                    continue
                for r in [p.exterior] + list(p.interiors):
                    sh.draw_polyline([fitz.Point(X(x), Y(y)) for x, y in r.coords])
                    n += 1
            if n:
                sh.finish(color=line, fill=fill, width=w, even_odd=True, closePath=True, dashes=dash)
                sh.commit()

        def line(pts, k="furniture", w=None, dash=None, col=None):
            sh = pg.new_shape()
            sh.draw_polyline([fitz.Point(X(x), Y(y)) for x, y in pts])
            sh.finish(color=col or ln(k), width=w or wd(k), closePath=False, dashes=dash)
            sh.commit()

        def arc(cx, cy, r, a0, a1, k="opening"):
            line([(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / 12)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / 12))) for i in range(13)], k)

        def text(x, y, s, size, al="c", halo=None, rot=0, col=ln("text")):
            w = F.text_length(s, size)
            dx, c = {"l": 0.0, "c": -w / 2, "r": -w}[al], 0.716 * size / 2
            p = fitz.Point(x + dx, y + c) if not rot else fitz.Point(x + c, y - dx)
            if halo:
                pg.insert_text(p, s, fontsize=size, fontname="ar", fontfile=ff, color=halo, fill=halo, render_mode=2, border_width=0.16, rotate=rot)
            pg.insert_text(p, s, fontsize=size, fontname="ar", fontfile=ff, color=col, rotate=rot)
            return w
        rooms = [r for r in m.ROOMS if r["fl"] == fl]
        rect = lambda r: box(r["x0"], r["y0"], r["x1"], r["y1"])
        body = unary_union([rect(r) for r in rooms])
        # ------------------------------------------------ walls
        solid, holes, glass, ops = [], [], [], []
        for s in m.SEG:
            if s["fl"] != fl:
                continue
            e = s["k"][1] / 2 if s["k"][0] == "in" else 0.0
            (glass if s["k"][0] == "gl" else solid).append(seg_box(s, s["a"] - e, s["b"] + e).intersection(body))
            for o in s["ops"]:
                ops.append((s, o))
                holes.append(seg_box(s, o[1] - o[2] / 2, o[1] + o[2] / 2, 0.01))
        H = unary_union(holes)
        shafts = []
        for c in LAY.CORES:
            x, y = c[1], c[2]
            L_ = c[4]
            o = box(x, y, x + L_, y + L_)
            at_, h_ = {"W": (x, y + L_ / 2), "E": (x + L_, y + L_ / 2), "S": (x + L_ / 2, y)}[c[3]], (0.5, 0.21) if c[3] == "S" else (0.21, 0.5)
            shafts.append((c, o, o.difference(o.buffer(-0.20, join_style=2)).difference(box(at_[0] - h_[0], at_[1] - h_[1], at_[0] + h_[0], at_[1] + h_[1]))))
        W = unary_union(solid).difference(H).union(unary_union([s[2] for s in shafts]))
        Gl = unary_union(glass).difference(H).difference(unary_union(solid))
        allw = unary_union(solid + glass + [s[2] for s in shafts])
        # ------------------------------------------------ what lies outside: decks, terraces, lower floor
        edge = lambda g, dash=None: poly(g, None, ln("edge"), wd("edge"), dash)
        if fl == 0:
            for n, *q in LAY.OUTSIDE:
                if n == "River terrace":
                    edge(box(*q))
                elif n == "Entrance atrium":
                    line([(q[0], 0), (q[2], 0)], "edge")
                    line([(q[0], 18), (q[2], 18)], "edge")
            up = unary_union([rect(r) for r in m.ROOMS if r["fl"] == 1] + [box(*q[1:]) for q in LAY.DECKS]).difference(body)
            edge(up, "[3 2] 0")
        else:
            ground = unary_union([rect(r) for r in m.ROOMS if r["fl"] == 0])
            for n, *q in LAY.DECKS:
                poly(box(*q), (1, 1, 1), ln("edge"), wd("edge"))
            edge(ground.difference(body).difference(unary_union([box(*q[1:]) for q in LAY.DECKS]).buffer(0.01)))
        # ------------------------------------------------ rooms
        for r in rooms:
            if r["kind"] != "void":
                poly(rect(r), fi(ROOMC.get(r["cat"], "room_lab")))
        voids = [box(r["x0"], r["y0"], r["x1"], r["y1"]) for r in rooms if r["kind"] == "void"] + ([box(*q) for q in LAY.VOIDS] if fl else [])
        for q in voids:
            x0, y0, x1, y1 = q.bounds
            line([(x0, y0), (x1, y1)], "edge")
            line([(x0, y1), (x1, y0)], "edge")
        for q in LAY.VOIDS if fl else []:
            line([(q[0], 0 if q[1] == 0 else 18), (q[2], 0 if q[1] == 0 else 18)], "edge")
        # ------------------------------------------------ furniture
        FP = []
        for o in m.OBJ:
            if o["floorIndex"] != fl or "_rc" not in o:
                continue
            x0, y0, x1, y1 = o["_rc"]
            n, w_ = o["libraryPartName"], (x1 - x0, y1 - y0)
            cx, cy, th = (x0 + x1) / 2, (y0 + y1) / 2, o["angle"]
            A, B = o["dimensions"]["x"], o["dimensions"]["y"]
            if n == "Projector Screen" or n == "School Board":
                line([(cx - A / 2 * math.cos(th), cy - A / 2 * math.sin(th)), (cx + A / 2 * math.cos(th), cy + A / 2 * math.sin(th))], "opening")
                continue
            FP.append(box(*o["_rc"]))
            loc = lambda u, v: (cx + u * math.cos(th) - v * math.sin(th), cy + u * math.sin(th) + v * math.cos(th))   # front = -v
            pf = lambda q, fc=(1, 1, 1): poly(Polygon([loc(*p) for p in q]), fc, ln("furniture"), wd("furniture"))
            bx = lambda u0, v0, u1, v1: [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
            a, b = A / 2, B / 2
            if "Round Table" in n or n in ("Bar Stool", "Trash Can 01", "Houseplant Model"):
                c = Point(cx, cy).buffer(min(a, b), 24)
                poly(c, fi("tree") if n == "Houseplant Model" else (1, 1, 1), ln("furniture"), wd("furniture"))
            elif "Chair" in n and n != "Wheelchair" or n == "Armchair 04":
                pf(bx(-a, -b, a, b * 0.55))
                pf(bx(-a, b * 0.55, a, b))
            elif "Sofa" in n:
                pf(bx(-a, -b, a, b))
                pf(bx(-a, b * 0.45, a, b))
                line([loc(0, -b), loc(0, b * 0.45)])
            elif n in ("WC", "WC Disabled"):
                a = min(a, 0.2)
                pf(bx(-a, b - 0.18, a, b))
                e_ = Point(0, 0).buffer(1, 12)
                pf([(p[0] * a * 0.9, b - 0.18 - 0.24 + p[1] * 0.24) for p in e_.exterior.coords])
            elif n in ("Basin", "Utility Sink"):
                pf(bx(-a, -b, a, b))
                pf([(p[0] * a * 0.7, p[1] * b * 0.6) for p in Point(0, 0).buffer(1, 12).exterior.coords])
            elif "shelf" in n or n in ("Cupboard", "Office Cabinet", "Lockers", "Standing Cabinet Block"):
                pf(bx(-a, -b, a, b))
                line([loc(-a, -b), loc(a, b)])
            elif n == "Laboratory Workstation":
                pf(bx(-a, -b, a, b))
                line([loc(-a, b * 0.4), loc(a, b * 0.4)])
            elif n == "Cooktop + Oven Built-in":
                pf(bx(-a, -b, a, b))
                for u, v in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                    poly(Point(*loc(u * a / 2, v * b / 2)).buffer(0.1), None, ln("furniture"), wd("furniture"))
            elif n == "Hospital Bed":
                pf(bx(-a, -b, a, b))
                pf(bx(-a * 0.7, b - 0.4, a * 0.7, b - 0.1))
            elif n == "Outdoor Bench":
                pf(bx(-a, -b, a, b))
                line([loc(-a, 0), loc(a, 0)])
            else:
                pf(bx(-a, -b, a, b))
        # ------------------------------------------------ stairs and lifts: 8 steps on each side of the shaft, landings in the corners
        stairs = []
        for c, o, sh in shafts:
            _n, x, y, side, L_, Fw = c
            x0, y0, x1, y1 = LAY.box_of(c)
            stairs.append(box(x0, y0, x1, y1))
            # a = depth from the open side, b = across, from the upper flight (0) to the flight that starts on the floor below
            to = {"W": lambda a, b: (x + a, y0 + b), "E": lambda a, b: (x + L_ - a, y1 - b), "S": lambda a, b: (x1 - b, y + a)}[side]
            ring = box(x0, y0, x1, y1).difference(o)
            poly(ring, (1, 1, 1), ln("edge"), wd("edge"))
            # walked clockwise as his stair
            up0, up1, um, dm, fm = Fw + L_, 2 * Fw + L_, 1.5 * Fw + L_, Fw / 2, L_ + Fw / 2
            for i in range(9):
                t = i / 8.0
                line([to(t * L_, up0), to(t * L_, up1)], "opening", dash="[2 1.5] 0" if fl == 0 and i > 7 else None)
                line([to(L_, Fw + t * L_), to(L_ + Fw, Fw + t * L_)], "opening", dash="[2 1.5] 0" if fl == 0 else None)
                line([to(t * L_, 0), to(t * L_, Fw)], "opening", dash="[2 1.5] 0" if fl == 0 else None)
            if fl == 0:                                         # cut line about 1.2 m over the floor
                line([to(0.86 * L_, up0), to(L_, um - 0.1), to(0.86 * L_, um + 0.1), to(L_, up1)], "opening", w=wd("proposed"))
                walk = [to(0.02 * L_, um), to(0.8 * L_, um)]
            else:
                walk = [to(0.02 * L_, um), to(fm, um), to(fm, dm), to(0.02 * L_, dm)]
            line(walk, "proposed", w=wd("dim"))
            poly(Point(*walk[0]).buffer(0.09), ln("proposed"))
            (px, py), (qx, qy) = walk[-2], walk[-1]
            d_ = math.hypot(qx - px, qy - py)
            ux, uy = (qx - px) / d_, (qy - py) / d_
            line([(qx - 0.3 * ux - 0.15 * uy, qy - 0.3 * uy + 0.15 * ux), (qx, qy), (qx - 0.3 * ux + 0.15 * uy, qy - 0.3 * uy - 0.15 * ux)], "proposed", w=wd("dim"))
            i_ = o.buffer(-0.20, join_style=2).bounds
            poly(box(*i_), (1, 1, 1))
            line([(i_[0], i_[1]), (i_[2], i_[3])], "opening")
            line([(i_[0], i_[3]), (i_[2], i_[1])], "opening")
            if fl == 1:                                         # guard rails of the stair well, except where the stair arrives
                line([to(0, up0), to(0, up1)], "proposed", w=wd("proposed"))
                if side != "S":
                    line([(x0, y0), (x1, y0)], "proposed", w=wd("proposed"))
        # ------------------------------------------------ WC partitions
        cubs = []
        for c in m.CUB:
            if c["fl"] != fl:
                continue
            (x0, y0), (x1, y1) = c["p0"], c["p1"]
            d_ = math.hypot(x1 - x0, y1 - y0)
            u_ = ((x1 - x0) / d_, (y1 - y0) / d_)
            at = lambda t: (x0 + u_[0] * t, y0 + u_[1] * t)
            g = LineString([(x0, y0), (x1, y1)]).buffer(0.025, cap_style=2)
            for t, w in c["doors"]:
                g = g.difference(LineString([at(t - w / 2), at(t + w / 2)]).buffer(0.06, cap_style=2))
                nx, ny = -u_[1], u_[0]
                if c.get("q") and (c["q"][0] - x0) * nx + (c["q"][1] - y0) * ny > 0:
                    nx, ny = -nx, -ny
                h_ = at(t - w / 2)
                line([h_, (h_[0] + nx * w, h_[1] + ny * w)] if w > 0.8 else [h_, (h_[0] + nx * w * 0.8 + u_[0] * w * 0.6, h_[1] + ny * w * 0.8 + u_[1] * w * 0.6)], "opening")
            poly(g, ln("cut"))
            cubs.append(g.buffer(0.05))
        # ------------------------------------------------ walls, glass, windows, doors
        n_post = 0
        poly(W, fi("cut"), ln("cut"), 0.1)
        poly(Gl, fi("glass"), ln("glass"), wd("glass"))
        for s, o in ops:
            kind, p, w = o[0], o[1], o[2]
            q = seg_box(s, p - w / 2, p + w / 2)
            b_ = q.bounds
            along_y = s["ax"] == "v"
            mid = (b_[0] + b_[2]) / 2 if along_y else (b_[1] + b_[3]) / 2
            pt_ = (lambda u, v: (v, u)) if along_y else (lambda u, v: (u, v))        # u along the wall, v across it
            lo, hi = (b_[0], b_[2]) if along_y else (b_[1], b_[3])
            if kind == "window":
                poly(q, (1, 1, 1), ln("opening"), wd("opening"))
                line([pt_(p - w / 2, mid - 0.03), pt_(p + w / 2, mid - 0.03)], "opening")
                line([pt_(p - w / 2, mid + 0.03), pt_(p + w / 2, mid + 0.03)], "opening")
                n = max(1, int(round(w / 1.5)))
                for i in range(1, n):
                    u = p - w / 2 + w * i / n
                    line([pt_(u, mid - 0.08), pt_(u, mid + 0.08)], "opening")
                continue
            poly(q, (1, 1, 1))
            if s["k"][0] == "gl" and s.get("tag") != "roof infill":                        # timber posts beside a door in a glass wall, as in v122
                for sg in (-1, 1):
                    e = p + sg * (w / 2 + 0.08)
                    if s["a"] <= e - 0.04 and e + 0.04 <= s["b"]:
                        poly(seg_box(s, e - 0.04, e + 0.04), fi("cut"), ln("cut"), 0.1)
                        n_post += 1
            if kind == "fold":
                n = 8
                line([pt_(p - w / 2 + w * i / n, mid + (0.22 if i % 2 else 0.0)) for i in range(n + 1)], "proposed")
                continue
            key = (fl, s["ax"], round(s["c"], 3), round(p, 3))
            sd, at_lo = m.DOORM.get(key, ("S", True))
            into = {"E": -1, "W": 1, "N": -1, "S": 1}[sd]                                 # the leaf opens into its room
            if key in m.SLIDE and w < 1.75:
                v = (lo if into < 0 else hi) + into * 0.05
                line([pt_(p - w / 2, mid), pt_(p + w / 2, mid)], "opening", dash="[1.5 1.5] 0")
                sh = -w if at_lo is False else w
                line([pt_(p - w / 2 + sh * 0.35, v), pt_(p + w / 2 + sh * 0.35, v)], "proposed", w=wd("cut") * 0.7)
            elif key in m.SLIDE:                                                           # main entrances: two sliding leaves
                for sg in (-1, 1):
                    line([pt_(p + sg * 0.25, mid), pt_(p + sg * (w / 2 + 0.05), mid)], "proposed", w=wd("cut") * 0.7)
            else:
                hu = p - w / 2 if at_lo else p + w / 2
                v = lo if into < 0 else hi
                line([pt_(hu, v), pt_(hu, v + into * w)], "proposed")
                u1 = p + w / 2 if at_lo else p - w / 2
                line([pt_(hu + (u1 - hu) * math.cos(math.radians(t)), v + into * w * math.sin(math.radians(t))) for t in range(0, 91, 9)], "opening")
        print("%s: %d posts beside doors in glass walls" % (("ground floor", "first floor")[fl], n_post))
        if fl == 1:
            for ax, c, a, b in LAY.RAILS:
                line([(c, a), (c, b)] if ax == "v" else [(a, c), (b, c)], "proposed", w=wd("proposed"))
        # ------------------------------------------------ room names, clear of furniture where the room allows it
        groups = {}
        for r in rooms:
            if r["kind"] != "void":
                k = (r["name"], "e" if r["name"] == "Entrance hall" and r["b"] == "lab" else r["key"] if r["name"] in ("Corridor", "Farmer workshop", "Storage", "Store", "Stair core") or r["name"].startswith("WC") else "", )
                groups.setdefault(k, []).append(r)
        FU, ST = unary_union(FP), unary_union(stairs)
        busy = unary_union(FP + cubs)
        taken = []
        labs = []
        for (nm, _k), rs in groups.items():
            u = unary_union([rect(r) for r in rs])
            net = u.difference(allw)
            sizes.append((fl, nm, net.area, u))
            labs.append((nm, u"%.1f m\u00b2" % net.area, net, rs[0]))
        outs = LAY.OUTSIDE if fl == 0 else LAY.DECKS
        for n, *q in outs:
            g = box(*q).difference(allw)
            labs.append((n, u"%.0f m\u00b2" % (g.buffer(-0.1, join_style=2) if n == "Bridge" else g).area, g, None))
        labs += [("Void", "", q.buffer(-0.2), None) for q in voids]
        legend = []
        for nm, ar, g, r in labs:
            wds, done = nm.split(), None
            two = min(([" ".join(wds[:k]), " ".join(wds[k:])] for k in range(1, len(wds))), key=lambda s: max(F.text_length(v, 10) for v in s)) if len(wds) > 1 else [nm]
            x0, y0, x1, y1 = g.bounds
            best, inside_, near = None, prep(g.difference(ST).buffer(-0.12)), busy.intersection(box(*g.bounds))
            for rank, rank_q in enumerate([(sk, q) for sk in ("drawing_label", "small_room") for q in ([nm, ar], two + [ar])] + [("small_room", [nm]), ("small_room", two)]
                                              + [("small_room", [nm + "  " + ar], 90), ("small_room", [nm], 90), ("small_room", None)]):
                rot, (sk, lines) = (90 if len(rank_q) > 2 else 0), rank_q[:2]
                rank = {4: 5, 6: 3, 7: 5.5}.get(rank, rank)               # a name without its area or on its side only where nothing better fits
                lines = [str(num.get(nm, 9))] if lines is None else [v for v in lines if v]
                fs, lh = pt(sk), TX[sk] * 1.65 / 5
                w = max(F.text_length(s, fs) for s in lines) / S + 0.1
                h = (len(lines) - 1) * lh + TX[sk] / 5 + 0.1
                w, h = (h, w) if rot else (w, h)
                if w > x1 - x0 or h > y1 - y0:
                    continue
                st = max(0.2, min(x1 - x0, y1 - y0) / 16)
                for i in range(int((x1 - x0 - w) / st) + 1):
                    for j in range(int((y1 - y0 - h) / st) + 1):
                        q = box(x0 + i * st, y0 + j * st, x0 + i * st + w, y0 + j * st + h)
                        if not inside_.contains(q) or any(q.intersects(t) for t in taken):
                            continue
                        c = q.centroid
                        cost = near.intersection(q).area * 40 + rank * 3 + math.hypot(c.x - (x0 + x1) / 2, c.y - (y0 + y1) / 2) / max(x1 - x0, y1 - y0) * 4
                        if best is None or cost < best[0]:
                            best = (cost, q, lines, fs, lh, rot, rank_q[1] is None)
            if best:
                _c, q, lines, fs, lh, rot, by_no = best
                if by_no:
                    n = num.setdefault(nm, len(num) + 1)
                    lines = [str(n)]
                    legend += [(n, nm)] if (n, nm) not in legend else []
                taken.append(q)
                c = q.centroid
                hal = fi(ROOMC.get(r["cat"], "room_lab")) if r else (1, 1, 1)
                for k, s in enumerate(lines):
                    text(X(c.x), Y(c.y) + (k - (len(lines) - 1) / 2) * lh * S, s, fs, halo=hal, rot=rot)
            else:
                n = num.setdefault(nm, len(num) + 1)
                if (n, nm) not in legend:
                    legend.append((n, nm))
                c = (g.difference(ST.buffer(0.3)) if not g.difference(ST.buffer(0.3)).is_empty else g).representative_point()
                text(X(c.x), Y(c.y), str(n), pt("small_room"), halo=(1, 1, 1))
        # ------------------------------------------------ dimensions
        xs, ys = LAY.DIM_X[fl], LAY.DIM_Y
        num_ = lambda v: ("%.2f" % v)
        fd = pt("drawing_label")
        for vals, off in ((xs, 1.4), ([LAY.X0, LAY.X1], 3.0)):
            q = Y(-30 - off)
            dl = lambda p0, p1: pg.draw_line(p0, p1, color=ln("dim"), width=wd("dim"))
            dl((X(vals[0]), q), (X(vals[-1]), q))
            for v in vals:
                dl((X(v), q - 1.2 * MM), (X(v), q + 1.2 * MM))
            for a, b in zip(vals, vals[1:]):
                text((X(a) + X(b)) / 2, q - 2.7 * MM, num_(b - a), fd)
        for vals, off in ((ys, 1.4), ([-30, 18], 2.9)):
            q = X(LAY.X0 - off)
            dl((q, Y(vals[0])), (q, Y(vals[-1])))
            for v in vals:
                dl((q - 1.2 * MM, Y(v)), (q + 1.2 * MM, Y(v)))
            for a, b in zip(vals, vals[1:]):
                text(q - 2.7 * MM, (Y(a) + Y(b)) / 2, num_(b - a), fd, rot=90)
        # ------------------------------------------------ title, level, numbers, scale bar, north
        ty = PH - 7 * MM
        w = text(X(LAY.X0 - 3.3), ty, title + "  1:200", pt("drawing_title"), al="l")
        text(X(LAY.X0 - 3.3) + w + 6 * MM, ty, "   ".join([level] + ["%d  %s" % q for q in sorted(legend)]), pt("caption"), al="l")
        bx = PW - 130 * MM
        for k, (u, v) in enumerate(((0, 5), (5, 10), (10, 20))):
            pg.draw_rect(fitz.Rect(bx + u * S, ty - 0.5 * MM, bx + v * S, ty + 0.5 * MM), color=ln("sign"), fill=None if k % 2 else ln("sign"), width=wd("dim"))
        for v in (0, 5, 10, 20):
            text(bx + v * S, ty - 3.6 * MM, "%d%s" % (v, " m" if v == 20 else ""), pt("caption"))
        t = math.radians(TURN)
        nx, ny, r_, cx, cy = math.sin(t), math.cos(t), 5 * MM, PW - 9 * MM, ty - 0.5 * MM
        pg.draw_circle((cx, cy), r_, color=ln("sign"), width=wd("dim"))
        pg.draw_line((cx - nx * r_, cy + ny * r_), (cx + nx * r_, cy - ny * r_), color=ln("sign"), width=wd("sign"))
        pg.draw_polyline([fitz.Point(cx + nx * r_, cy - ny * r_), fitz.Point(cx - ny * 1.6 * MM, cy - nx * 1.6 * MM), fitz.Point(cx + ny * 1.6 * MM, cy + nx * 1.6 * MM),
                          fitz.Point(cx + nx * r_, cy - ny * r_)], color=ln("sign"), fill=ln("sign"), width=0.1)
        f = os.path.join(a_.out, "ground_floor_1_200" if fl == 0 else "first_floor_1_200")
        doc.save(f + ".pdf", garbage=3, deflate=True)
        pg.get_pixmap(dpi=200).save(f + ".png")
        # ------------------------------------------------ check: nothing overlaps, furniture clear of walls and door swings
        bad = [(a["key"], b["key"]) for i, a in enumerate(rooms) for b in rooms[i + 1:] if rect(a).intersection(rect(b)).area > 1e-6]
        print("%s: %d rooms, overlaps %s, furniture in walls %.2f m2, doors %d, windows %d" % (
            title, len(rooms), bad or "none", FU.intersection(W).area, sum(1 for _s, o in ops if o[0] != "window"), sum(1 for _s, o in ops if o[0] == "window")))
    z = json.load(open(os.path.join(HERE, "..", "Data", "zone_plans_n6_%s.json" % VER), encoding="utf-8"))["rooms"]
    for fl, nm, ar, u in sizes:                                    # every room against the zone plan
        q = [r for r in z if r["floor"] == fl and r["name"] == nm and unary_union([box(*v) for v in r["rects"]]).symmetric_difference(u).area < 1e-6]
        if not q or abs(q[0]["area"] - ar) > 0.6:
            print("note %-28s floor %d  %.1f m2, zone plan %s" % (nm, fl, ar, q[0]["area"] if q else "other outline"))
    print("seats and workplaces: " + ", ".join("%s %d" % q for q in sorted(m.SEATS.items())))
    for s in m.LOG:
        if "FLAG" in s:
            print(s)


if __name__ == "__main__":
    main()
