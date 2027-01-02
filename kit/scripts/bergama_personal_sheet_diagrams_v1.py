# -*- coding: utf-8 -*-
"""bergama_personal_sheet_diagrams_v1.py (2 Jan 2027): the diagrams of the three personal sheets in one look (Aras, 1 Jan 2027: exploded zones + structure, zone distribution, users).
  python bergama_personal_sheet_diagrams_v1.py --building hub|begum|n6 --model KEY.glb --out DIR [--what exploded,zones,users,interaction --site site.pkl]
Rooms = rooms_<building>.json (out of the Archicad model), uses + colours + figures = personal_diagrams_v1.json, people = capacities in the rooms file.
Works when every page is written and the log ends with "RESULT ok"."""
import io, json, math, os
import cv2
import numpy as np
import pymupdf as fitz
import trimesh
from PIL import Image
from scipy import ndimage as nd
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

import bergama_building_axo_v1 as A
import bergama_building_systems_v1 as B
import bergama_room_diagrams_v1 as R1

arg, log, MM, T = R1.arg, R1.log, R1.MM, R1.T
P_ = R1.load("personal_diagrams_v1.json")
USES = P_["uses"]
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
tone = lambda u, k=1.0: tuple(np.clip(rgb(USES[u][0]) * k, 0, 255) / 255)
INK, GREY, ACCENT = R1.INK, (0.45, 0.45, 0.44), tuple(rgb("B9855A") / 255)
FIG = os.path.join(R1.DATA, "cutouts", "people_rb")
OK_ORDER = [u for u in USES if u not in ("Service", "Stairs")]


def figure(p, name, x, y, mm, col):
    """a person standing at x (middle), y (ground), mm = page mm per metre"""
    a = Image.open(os.path.join(FIG, name + "_90.png")).getchannel("A")
    a = a.crop(a.getbbox())
    im = Image.new("RGBA", a.size, tuple(int(v * 255) for v in col) + (0,))
    im.putalpha(a)
    b = io.BytesIO()
    im.save(b, "PNG")
    w, h = a.width / 100 * mm, a.height / 100 * mm
    p.pg.insert_image(fitz.Rect((x - w / 2) * MM, (y - h) * MM, (x + w / 2) * MM, y * MM), stream=b.getvalue())
    return w, h


def zones(K, D):
    """(floor, use) -> shapely shape of its rooms, walls between rooms of one use closed; areas straight from the rooms"""
    of = {n: u for u, L in K["rooms"].items() for n in L}
    G, M = {}, {}
    for r in D["rooms"]:
        u = of.get(r["name"]) or ("Service" if r["access"] == "service" else None)
        if u:
            q = box(*r["rect"])
            G.setdefault((r["floor"], u), []).append(q)
            M[(r["floor"], u)] = M.get((r["floor"], u), 0) + q.area
    return {k: unary_union(v).buffer(0.25, join_style=2).buffer(-0.25, join_style=2) for k, v in G.items()}, M


def solid(g, z0, z1):
    out = []
    for q in getattr(g, "geoms", [g]):
        if q.area > 1:
            m = trimesh.creation.extrude_polygon(q, z1 - z0)
            out.append(np.asarray(m.vertices)[m.faces] + (0, 0, z0))
    return out


def arrow(p, a, b, mm, col):
    d = np.subtract(b, a)
    n = np.linalg.norm(d)
    d, s = d / n, np.array((-d[1], d[0])) / n
    h = mm * 2.6
    q = [a + s * mm / 2, b - d * h + s * mm / 2, b - d * h + s * h * .62, b, b - d * h - s * h * .62, b - d * h - s * mm / 2, a - s * mm / 2]
    p.poly([tuple(v) for v in q], col, None)


def dotted(p, a, b, col, r=0.45, step=2.0):
    n = max(1, int(math.dist(a, b) / step))
    for i in range(n + 1):
        p.dot(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, r, col)


def put(p, I, x, y, w, h):
    b = io.BytesIO()
    Image.fromarray(I.astype(np.uint8)).save(b, "PNG")
    p.pg.insert_image(fitz.Rect(x * MM, y * MM, (x + w) * MM, (y + h) * MM), stream=b.getvalue())


EXP = {"hub": dict(box=(300, 455), k=2.3, lift=29.0), "begum": dict(box=(300, 395), k=2.1, lift=29.0), "n6": dict(box=(300, 430), k=1.75, lift=37.0)}


def exploded(key, K, D, model, out, px):
    """roof, structure, first floor, ground floor as coloured use blocks, each with its symbol; below: the same blocks put together with the ways in"""
    O = EXP[key]
    W, H = O["box"]
    lev = A.SHEET[key]["levels"]
    R, v = B.view(A.SHEET[key].get("az", -45.0))
    sun = np.array([-0.55, -0.35, 0.9]) if key != "n6" else np.array([0.35, -0.55, 0.9])
    sun /= np.linalg.norm(sun)
    todo, _ = A.sort_parts(model, lev)
    white, pale = rgb("FFFFFF"), rgb("F4F2EE")
    Z, M = zones(K, D)
    gap = lambda g: g.buffer(-0.12, join_style=2)
    plate = lambda f: unary_union([Polygon(d["rings"][0], d["rings"][1:]) for d in D["decks"] if d["floor"] == f])
    L = [[(P, rgb("E9D9C2") if "ROOF" in c else rgb("E1E1DE"), False, "furniture" if c == "CANOPY" else "proposed") for P, c, k, loose, lo, hi, _f in todo if c in ("ROOF", "CANOPY") and (key != "hub" or hi > lev[1] + .6) and (key != "begum" or c == "ROOF" or hi > lev[1] + 3)],        # Begüm: without the drain pipes under the deck canopy
         [(P, rgb("D9BE99") if k == "timber" else rgb("DCDAD6"), False, "furniture") for P, c, k, loose, lo, hi, _f in todo if c in ("COLUMN", "BEAM")]]
    ramp = []
    F = []
    if key == "hub":                                                 # the leaning posts in the marker tone, the frame stays grey
        paint = {tuple(np.round(P.reshape(-1, 3).min(0), 2)) for n, g in trimesh.load(model, process=False).geometry.items() if n.startswith("COLUMN") and "Light Gray" in n for P in A.bodies(g)}
        L[1] = [(P, rgb("C99C6B") if tuple(np.round(P.reshape(-1, 3).min(0), 2)) in paint else q, b, n) for P, q, b, n in L[1]]
        x0, y0, x1, y1, z0, z1 = D["ramp"]
        t = lambda x, y, z: (x, y, z)
        q = [t(x0, y0, z0), t(x1, y0, z1), t(x1, y1, z1), t(x0, y1, z0)]
        u = [t(a, b, max(c - .35, -.05)) for a, b, c in q]
        ramp = [(np.array([(q[0], q[1], q[2]), (q[0], q[2], q[3])] + [f for i in range(4) for j in [(i + 1) % 4] for f in ((u[i], u[j], q[j]), (u[i], q[j], q[i]))]), white, False, "proposed")]
    for f in (1, 0):
        g = plate(f) if f else unary_union([plate(0), plate(1)]).buffer(9, join_style=2).buffer(-7, join_style=2)
        s = [(q, white if f else pale, False, "proposed") for q in solid(g, lev[f] - 0.35, lev[f])]
        s += [(q, rgb(USES[u][0]), False, "proposed") for (fl, u), z in Z.items() if fl == f for q in solid(gap(z), lev[f], lev[f] + 2.75)]
        F.append(s + (ramp if not f else []))
    L += F
    A.BOLD = 1.4
    k = O["k"]
    small = 0.8 * k
    pts = np.concatenate([P.reshape(-1, 3) for P, *_ in F[1]]) @ R.T
    foot = (pts[:, 1].max() - pts[:, 1].min()) * small + 8
    q = [np.concatenate([P.reshape(-1, 3) for P, *_ in part]) @ R.T - (0, i * O["lift"], 0) for i, part in enumerate(L)]
    H = (max(v[:, 1].max() for v in q) - min(v[:, 1].min() for v in q)) * k + 4 + foot      # the page is as high as the drawing
    p = R1.Page(W, H)
    I, lo, hi, _n = A.render(key, L, R, sun, k, W, H - foot, px, lift=O["lift"])
    put(p, I, 0, 0, W, H - foot)
    at = lambda q, i: (W / 2 + (R[0] @ np.asarray(q, float) - (lo[0] + hi[0]) / 2) * k, (hi[1] - R[1] @ np.asarray(q, float) + i * O["lift"]) * k + 2 / px)
    side = []                                                        # (y of the block, x of the block, use or word, what)
    for (f, u), z in Z.items():
        if u in ("Service", "Stairs"):
            continue
        g = max(getattr(z, "geoms", [z]), key=lambda q: q.area)
        c = g.representative_point() if not g.contains(g.centroid) else g.centroid
        x, y = at((c.x, c.y, lev[f] + 2.75), 3 - f)
        side.append([y, x, u, K["say"]["%d%s" % (f, u)]])
    for i, s in ((0, "Roof"), (1, K["structure"])):
        q = np.concatenate([P.reshape(-1, 3) for P, *_ in L[i]])
        e = np.array([at(t, i) for t in q[::max(1, len(q) // 4000)]])
        side.append([(e[:, 1].min() + e[:, 1].max()) / 2, None, s, e])
    left, right = [], []
    for s in sorted([s for s in side if s[1] is not None], key=lambda s: s[0]):   # fewer on one side first, else the nearer one
        near = left if s[1] < W / 2 else right
        far = right if near is left else left
        (near if all(abs(s[0] - q[0]) > 19 for q in near) or len(near) <= len(far) else far).append(s)
    for col, xs in ((left, 0), (right, W)):
        y_ = -99
        ys = [s[0] for s in col]
        for i, s in enumerate(col):
            ys[i] = y_ = max(s[0], y_ + 20)
        for s, y in zip(col, ys):
            sg = 1 if xs == 0 else -1
            x1 = xs + sg * 15
            figure(p, USES[s[2]][1], xs + sg * 7, y + 7, 8.0, tone(s[2], .62))
            bend = (s[1] - sg * abs(y - s[0]), y)
            dotted(p, (x1 + sg * (3 + max(p.width(s[2], "caption", True), p.width(s[3], "drawing_label"))), y), bend, tone(s[2], .72))
            dotted(p, bend, (s[1], s[0]), tone(s[2], .72))
            p.dot(s[1], s[0], 1.5, tone(s[2], .62))
            p.text(x1, y - .6, s[2], "caption", bold=True, al="l" if sg > 0 else "r")
            p.text(x1, y + 5, s[3], "drawing_label", GREY, al="l" if sg > 0 else "r")
    for y, _, s, e in [s for s in side if s[1] is None]:
        p.text(0, e[:, 1].min() + 6, s, "caption", bold=True)
    # put together
    s = F[1] + [(q, c, b, n) for q, c, b, n in F[0]]
    w = W * .86
    I, lo2, hi2, _n = A.render(key + " together", [s], R, sun, small, w, foot, px, ground=None)
    x0, y0 = (W - w) / 2, H - foot + 2
    put(p, I[:int((foot - 2) * px)], x0, y0, w, foot - 2)
    at2 = lambda q: np.array((x0 + w / 2 + (R[0] @ np.asarray(q, float) - (lo2[0] + hi2[0]) / 2) * small, y0 + (hi2[1] - R[1] @ np.asarray(q, float)) * small))
    for a, b in K["arrows"]:
        e, t = at2((*a, 0)), at2((*b, 0))
        arrow(p, t + (e - t) / np.linalg.norm(e - t) * 24, t, 3.4, ACCENT)
    log("%s: uses %s" % (key, {("G " if f == 0 else "F ") + u: round(a) for (f, u), a in M.items()}))
    p.save(os.path.join(out, "exploded_zones_structure.pdf"))


def clouds(key, K, D, out):
    """every use as a soft cloud over its rooms, one floor beside or above the other, dashed = the building"""
    Z, M = zones(K, D)
    allr = unary_union(list(Z.values()) + [Polygon(d["rings"][0]) for d in D["decks"]])
    x0, y0, x1, y1 = allr.buffer(5).bounds
    wide = (x1 - x0) / (y1 - y0) > 1.5
    W = 300.0
    top, g = 9.0, 6.0
    k = W / (x1 - x0)
    h = (y1 - y0) * k
    p = R1.Page(W, 2 * (h + top) + g + 2)
    px = 4                                                           # dots per mm
    for n, f in enumerate((1, 0)):
        oy = n * (h + top + g) + top
        C = np.full((int(h * px), int(W * px), 3), 255.0)
        flat = unary_union([Polygon(d["rings"][0]) for d in D["decks"] if d["floor"] == f] + [z for (fl, u), z in Z.items() if fl == f])
        words = []
        for u in OK_ORDER:
            z = Z.get((f, u))
            if z is None:
                continue
            m = np.zeros(C.shape[:2], np.uint8)
            for q in getattr(z, "geoms", [z]):
                cv2.fillPoly(m, [np.array([((x - x0) * k * px, (y1 - y) * k * px) for x, y in q.exterior.coords], np.int32)], 255)
            b = nd.gaussian_filter(m / 255.0, 2.1 * k * px)
            for t in (.07, .16, .30, .48, .68):                      # five steps, like ink on wet paper
                a = np.clip((b - t) / .012, 0, 1)[:, :, None] * .36
                C = C * (1 - a) + rgb(USES[u][0]) * .97 * a
            lab, c = nd.label(b > .40)
            pieces = sorted([((m[lab == j] > 0).sum() / (k * px) ** 2, j) for j in range(1, c + 1)], reverse=True)
            for n_, (size, j) in enumerate(pieces):
                if n_ and size < 22:
                    continue
                d = nd.distance_transform_edt(lab == j)
                cy, cx = nd.center_of_mass(lab == j)
                yy, xx = np.where(d > .86 * d.max())
                q = np.argmin(np.hypot(yy - cy, xx - cx))
                words.append((u, xx[q] / px, oy + yy[q] / px, M[(f, u)] if not n_ else None))
        put(p, C, 0, oy, W, h)
        o = flat.buffer(3.2).buffer(6).buffer(-6).simplify(.1)
        for q in getattr(o, "geoms", [o]):
            e = [((x - x0) * k, oy + (y1 - y) * k) for x, y in q.exterior.coords]
            p.pg.draw_polyline([(x * MM, y * MM) for x, y in e], color=ACCENT, width=.3 * MM, dashes="[%.2f %.2f] 0" % (2.2 * MM, 1.6 * MM))
        for u, x, y, a in words:
            p.text(x, y + .5, u, "caption", bold=True, al="c")
            if a:
                p.text(x, y + 5.6, "%d m²" % (round(a / 5) * 5), "drawing_label", INK, al="c")
        p.text(0, oy - 4, D["floors"][f], "drawing_label", bold=True)
    p.save(os.path.join(out, "zone_distribution.pdf"))


def users(key, K, D, out):
    """the people on one ground line, in the colour of what they do; below: group, number, rooms"""
    W, H, y = 420.0, 115.0, 74.0
    p = R1.Page(W, H)
    of = {n: u for u, L in K["rooms"].items() for n in L}
    mm = 21.0
    wid = lambda n: Image.open(os.path.join(FIG, n + "_90.png")).getchannel("A").getbbox()
    G = K["users"]
    size = [sum((lambda b: (b[2] - b[0]) / 100 * mm)(wid(n)) for n in g[2]) for g in G]
    room = (W - sum(size)) / (sum(len(g[2]) for g in G) + len(G) * 1.2)
    for t, x, h in (("plane_2", W * .262, 62), ("olive_1", W * .755, 44), ("ash_3", W * .945, 58), ("stone_pine_1", W * .5, 66)):
        f = os.path.join(R1.DATA, "cutouts", t + ".png")
        a = Image.open(f).convert("RGBA").getchannel("A")
        a = a.crop(a.getbbox())
        im = Image.new("RGBA", a.size, (226, 228, 220, 0))
        im.putalpha(a)
        b = io.BytesIO()
        im.thumbnail((900, 900))
        im.save(b, "PNG")
        w = h * a.width / a.height
        p.pg.insert_image(fitz.Rect((x - w / 2) * MM, (y - h) * MM, (x + w / 2) * MM, y * MM), stream=b.getvalue())
    p.poly([(0, y), (W, y), (W, y + 1.6), (0, y + 1.6)], tuple(rgb("DAD8D2") / 255), None)
    x = room * .6
    for (name, does, L, U), s in zip(G, size):
        a = x
        for n, u in zip(L, U):
            b = wid(n)
            w = (b[2] - b[0]) / 100 * mm
            if n.split("_")[0] in ("coffee", "read", "listen", "craft", "office", "work") and ("sit" in n or n in ("read_f", "read_m", "listen_f", "listen_m", "office_laptop_m", "work_microscope_f")):
                c = tuple(rgb("BDBAB3") / 255)                      # a plain stool under who sits
                u0, u1, z = x + .02 * mm, x + .44 * mm, y - .43 * mm
                p.poly([(u0, z), (u1, z), (u1, z + .9), (u0, z + .9)], c, None)
                for q in (u0 + .6, u1 - 1.4):
                    p.poly([(q, z), (q + .8, z), (q + .8, y), (q, y)], c, None)
            figure(p, n, x + w / 2, y + .1, mm, tone(u, .78))
            x += w + room
        x += room * 1.2
        p.poly([(a, y + .8), (a, H)], None, GREY, .2, close=False)
        p.dot(a, y + .8, 2.1, ACCENT)
        p.text(a + 3.5, y + 11, name, "caption", bold=True)
        p.text(a + 3.5, y + 17, does, "drawing_label")
        p.text(a + 3.5, y + 23, "up to %d people" % R1.people(D, name), "drawing_label", GREY)
        for i, u in enumerate(dict.fromkeys(U)):
            yy = y + 31 + i * 6.2
            p.poly([(a + 3.5, yy - 3.4), (a + 7.9, yy - 3.4), (a + 7.9, yy), (a + 3.5, yy)], tone(u), None)
            r = [q["name"] for q in D["rooms"] if name in q["users"] and of.get(q["name"]) == u]
            say = " + ".join(dict.fromkeys(K["say"].get("%d%s" % (f, u), "") for f in (0, 1) if K["say"].get("%d%s" % (f, u))))
            p.text(a + 9.5, yy, u, "drawing_label")
            log("%s, %s: %s (%s)" % (name, u, sorted(set(r)), say))
    p.save(os.path.join(out, "users.pdf"))


# ------------------------------------------------------------------ the building and its surroundings as a soft sketch
def smooth(P, n=3):
    """corners cut n times: a drawn line, not a measured one"""
    P = np.asarray(P, float)
    for _ in range(n):
        Q = np.empty((2 * len(P) - 2, 2))
        Q[0::2], Q[1::2] = P[:-1] * .75 + P[1:] * .25, P[:-1] * .25 + P[1:] * .75
        P = np.concatenate([P[:1], Q, P[-1:]])
    return P


def interaction(key, K, D, site, out):
    """ground floor by use, lawns, paving, cycle path, canopies and stream as the masterplan has them, and the links between them"""
    import pickle
    import bergama_river_link_v1 as RL
    S, O, PL = pickle.load(open(site, "rb"))[key], K["site"], RL.PLACE[key]
    X0, Y0, X1, Y1 = O["win"]
    W = 380.0
    k = W / (X1 - X0)
    H = (Y1 - Y0) * k
    px = 10                                                          # dots per mm
    r = math.radians(PL["rot"])
    Ro = np.array(((math.cos(r), -math.sin(r)), (math.sin(r), math.cos(r))))
    inv = np.linalg.inv(RL.Z.M)
    plan = lambda q: ((np.asarray(q, float) + PL["offset"]) @ Ro.T + PL["origin"] - RL.Z.E0) @ inv.T
    on = lambda q: (np.asarray(q, float)[..., :2] - (X0, Y0)) * k
    pt = lambda q: on(plan(np.array([q[1:]]))[0]) if q[0] == "m" else on(q)
    p = R1.Page(W, H)
    C = np.full((int(H * px), int(W * px), 3), 255.0)
    rng = np.random.default_rng(5)
    noise = nd.zoom(rng.normal(size=(int(H / 7) + 3, int(W / 7) + 3)), 7 * px, order=3)[:C.shape[0], :C.shape[1]]
    parts = lambda g: [q for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon" and not q.is_empty]

    def mask(g):
        m = np.zeros(C.shape[:2], np.uint8)
        for q in parts(g):
            cv2.fillPoly(m, [np.round(on(np.array(c.coords)) * px).astype(np.int32) for c in [q.exterior] + list(q.interiors)], 255)
        return m > 0

    def wash(m, col, a=.85, rim=.10, grain=.05):
        """colour with a darker edge, like watercolour"""
        d = nd.distance_transform_edt(m)
        t = np.clip(1 - d / (1.6 * px), 0, 1) * rim
        c = rgb(col)[None, None] * (1 - t - grain * noise * .5)[:, :, None]
        e = (np.clip(d / 3, 0, 1) * a)[:, :, None]
        C[:] = C * (1 - e) + np.clip(c, 0, 255) * e
    rnd = lambda g, b=2.0: g.buffer(-b * .6).buffer(b * 1.6).buffer(-b)
    U = lambda n: unary_union([g.buffer(0) for g in S.get(n, [])])
    lawn, water = rnd(U("lawn")), rnd(U("su_outline"), 1)
    wash(mask(box(X0, Y0, X1, Y1)), "FBFAF7", 1, 0, .006)
    wash(mask(U("existing_buildings").union(U("evler"))), "E6E5E2", 1, .03)
    wash(mask(U("araba_yolu")), "DDDBD7", 1, .03)
    wash(mask(U("hardscape_general_circulation")), "F3ECE2", 1, .05)
    wash(mask(lawn), "D3DAC8", 1, .16)
    A_, ck, co = S["crowns"]
    yy, xx = np.mgrid[0:C.shape[0], 0:C.shape[1]]
    crown = nd.map_coordinates(A_.astype(float), [((yy / px / k + Y0) - co[1]) / ck, ((xx / px / k + X0) - co[0]) / ck], order=1, mode="constant") / 255
    crown = nd.gaussian_filter(crown, .5 * px)
    wash((crown > .34) & mask(lawn), "AFBBA0", .75, .14)
    wash(mask(water), "C3D2D8", 1, .12, .03)
    deck = unary_union([g for n in O.get("deck", []) for g in S.get(n, [])])
    if not deck.is_empty:
        wash(mask(rnd(deck, .6)), "DEC7A8", 1, .14)
    wash(mask(unary_union([g.buffer(.3) for n in ("begum_su_merdiven", "basamak") for g in S.get(n, [])])), "E4D9C8", 1, .2)
    glass = [q for q in S.get("sera", []) if q.centroid.y < 480]     # the same layer also holds the crop beds south of the greenhouses
    beds = [q for q in S.get("sera", []) if q.centroid.y >= 480]
    for L_, c in ((S.get("sport_courts", []), "C9D3D2"), (glass, "DCE6E8"), (beds, "C6CC9F"), (S.get("seed_exchangne", []), "DEC7A8")):
        g = unary_union([q.buffer(1.2) for q in L_]).buffer(-1.0)
        if not g.is_empty:
            wash(mask(g), c, 1, .18)
    wash(mask(U("bisiklet_yolu").buffer(.9)), "D2988A", 1, .08)
    # the building: pale roof shape, rooms of the ground floor by use
    Z, _ = zones(K, D)
    flr = lambda f: unary_union([Polygon(plan(np.array(Polygon(d["rings"][0]).exterior.coords))) for d in D["decks"] if d["floor"] == f] + [Polygon(plan(np.array(box(*q["rect"]).exterior.coords))) for q in D["rooms"] if q["floor"] == f]).buffer(1.0, join_style=2).buffer(-.3, join_style=2)
    whole, upper = flr(0), flr(1)
    wash(mask(whole), "FFFFFF", 1, .03, 0)
    for (f, u), z in Z.items():
        if f == 0:
            wash(mask(unary_union([Polygon(plan(np.array(q.exterior.coords))) for q in parts(z)])), USES[u][0], 1, .14, .03)
    put(p, C, 0, 0, W, H)
    brown = tuple(rgb("8A6A4C") / 255)
    for q in parts(whole):
        p.poly([tuple(v) for v in on(np.array(q.exterior.coords))], None, INK, .35)
    for q in parts(upper.difference(whole.buffer(1.2, join_style=2)).buffer(-1, join_style=2).buffer(1, join_style=2)):      # the first floor where it bridges or hangs over
        p.pg.draw_polyline([(x * MM, y * MM) for x, y in on(np.array(q.exterior.coords))], color=INK, width=.25 * MM, dashes="[%.2f %.2f] 0" % (1.6 * MM, 1.1 * MM))
    for c in json.load(open(arg("--canopies")))["canopies"]:         # the 14 canopies as built in Archicad: solid and glass triangles
        N = on((np.array(c["nodes"])[:, :2] - RL.Z.E0) @ inv.T)
        if not ((N > (-30, -30)) & (N < (W + 30, H + 30))).all(1).any():
            continue
        for t, col in [(t["nodes"], (1, 1, 1) if t["type"] == "solid" else tuple(rgb("DCE6E8") / 255)) for t in c["panels"]]:
            p.poly([tuple(N[i]) for i in t], col, brown, .16)
    for n in ("begum_su_merdiven", "basamak"):
        for g in S.get(n, []):
            for q in parts(g):
                p.poly([tuple(v) for v in on(np.array(q.exterior.coords))], None, brown, .18)
    wave = tuple(rgb("8FA7B2") / 255)
    for x, y, n in O["waves"]:
        for i in range(2):
            t = np.linspace(0, 1, 25)
            q = on((x, y)) + np.column_stack([t * 22 + i * 7, np.sin(t * 2 * math.pi * 2) * 1.0 + i * 3.4])
            p.poly([tuple(v) for v in q], None, wave, .45, close=False)

    def link(P, col, mm, heads=(1, 1), halo=True):
        q = smooth([pt(v) for v in P])
        L = [(q[0], q[1] - q[0]) if heads[0] else None, (q[-1], q[-2] - q[-1]) if heads[1] else None]
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        cut = [mm * 1.6 if h else 0 for h in heads]
        t = np.linspace(cut[0], s[-1] - cut[1], 80)
        b = np.column_stack([np.interp(t, s, q[:, i]) for i in (0, 1)])
        for c, w in (((1, 1, 1), mm + 1.3), (col, mm)) if halo else ((col, mm),):
            p.poly([tuple(v) for v in b], None, c, w, close=False)
            for h in L:
                if h:
                    d = h[1] / np.linalg.norm(h[1])
                    n = np.array((-d[1], d[0]))
                    tip = h[0] - d * (w - mm) * .5
                    p.poly([tuple(tip + d * mm * 3 + n * mm * 2.1), tuple(tip), tuple(tip + d * mm * 3 - n * mm * 2.1)], None, c, w, close=False)
    for P in O["green"]:
        link(P, tuple(rgb("7D8F6B") / 255), 2.2)
    for P in O["links"]:
        link(P, tuple(rgb("3F6470") / 255), 1.7)

    def word(x, y, s, key="caption", col=INK, al="c"):
        for a in np.linspace(0, 2 * math.pi, 12, endpoint=False):
            p.text(x + math.cos(a) * .8, y + math.sin(a) * .8, s, key, (1, 1, 1), True, al)
        p.text(x, y, s, key, col, True, al)
    cols = {"g": "5F7350", "b": "3F6470", "r": "A3604F", "w": "4E6E7C", "k": None}
    for s, at, c in O["words"]:
        x, y = pt(at)
        word(x, y, s, "caption" if c != "k" else "drawing_label", INK if cols[c] is None else tuple(rgb(cols[c]) / 255))
    u = [q for q in OK_ORDER if (0, q) in Z]                         # key of the ground floor colours
    x = 4.0
    for q in u:
        w = p.width(q, "drawing_label") + 12
        p.poly([(x - 2, H - 10.5), (x + w - 2, H - 10.5), (x + w - 2, H - 3), (x - 2, H - 3)], (1, 1, 1), None)
        p.poly([(x, H - 9), (x + 4.4, H - 9), (x + 4.4, H - 4.6), (x, H - 4.6)], tone(q), None)
        p.text(x + 6, H - 5, q, "drawing_label")
        x += w
    p.save(os.path.join(out, "space_interaction.pdf"))


# ------------------------------------------------------------------ mood board: our own renders, cut and laid over each other
def mood(key, K, out):
    """pictures = [file below the project folder, part of it (0 to 1: left, top, right, bottom), place on the page x y w h in mm]; words point at a picture"""
    W, H, root = 300.0, 212.0, arg("--files")
    p = R1.Page(W, H)
    p.poly([(0, 0), (W, 0), (W, H), (0, H)], tuple(rgb("F6F3EE") / 255), None)
    for f, c, (x, y, w, h) in K["mood"]["pictures"]:
        im = Image.open(os.path.join(root, f)).convert("RGB")
        b = [c[0] * im.width, c[1] * im.height, c[2] * im.width, c[3] * im.height]
        if (b[2] - b[0]) / (b[3] - b[1]) > w / h:                    # the part is cut to the shape of its place
            d = (b[2] - b[0] - (b[3] - b[1]) * w / h) / 2
            b[0], b[2] = b[0] + d, b[2] - d
        else:
            d = (b[3] - b[1] - (b[2] - b[0]) * h / w) / 2
            b[1], b[3] = b[1] + d, b[3] - d
        a = np.asarray(im.crop([int(round(v)) for v in b])).astype(float)
        g = a @ (.3, .59, .11)
        a = g[:, :, None] * .28 + a * .72                             # all pictures a little greyer and warmer, so the three boards belong together
        a = np.clip(a * (1.02, 1.0, .965), 0, 255)
        for i in range(6):                                           # soft shadow
            p.pg.draw_rect(fitz.Rect((x + .3 + i * .22) * MM, (y + .5 + i * .22) * MM, (x + w + .2 + i * .22) * MM, (y + h + .3 + i * .22) * MM), color=None, fill=(.35, .32, .28), fill_opacity=.045)
        put(p, a, x, y, w, h)
        log("%s: %.0f dpi" % (os.path.basename(f), a.shape[1] / w * 25.4))
    for i, h in enumerate(K["mood"]["colours"]):
        p.dot(W - 15, 20 + i * 17, 7, tuple(rgb(h) / 255))
    for s, (x, y), (u, v), al in K["mood"]["words"]:
        w = p.width(s, "drawing_label", True)
        a = np.array((x + (w + 2 if al == "l" else -w - 2 if al == "r" else 0), y - 1.5 if al != "c" else y + (2 if v > y else -5)))
        b = np.array((u, v), float)
        m = (a + b) / 2 + np.array((-(b - a)[1], (b - a)[0])) * .18
        q = np.array([(1 - t) ** 2 * a + 2 * t * (1 - t) * m + t * t * b for t in np.linspace(0, 1, 24)])
        p.poly([tuple(t) for t in q], None, INK, .3, close=False)
        p.dot(*b, .9, INK)
        p.text(x, y, s, "drawing_label", bold=True, al=al)
    p.save(os.path.join(out, "mood_board.pdf"))


if __name__ == "__main__":
    key = arg("--building")
    K, D = P_["buildings"][key], R1.load("rooms_%s.json" % key)
    out = os.path.abspath(arg("--out", "personal"))
    os.makedirs(out, exist_ok=True)
    what = arg("--what", "exploded,zones,users").split(",")
    if "exploded" in what:
        exploded(key, K, D, arg("--model"), out, float(arg("--px", 9)))
    if "zones" in what:
        clouds(key, K, D, out)
    if "users" in what:
        users(key, K, D, out)
    if "mood" in what:
        mood(key, K, out)
    if "interaction" in what:
        interaction(key, K, D, arg("--site"), out)
    log("RESULT ok" if not R1.FLAGS + A.FLAGS else "RESULT flags: %s" % (R1.FLAGS + A.FLAGS))
