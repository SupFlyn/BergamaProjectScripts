# -*- coding: utf-8 -*-
"""bergama_corridor_map_v2.py (29 Dec 2026; v2: every house and the ground around it coloured, six colours further apart, Aras 29 Dec): the corridor with the six node areas, drawn new from the masterplan's shapes (Aras: "rewrite this whole upper map according to our style", "from ground up").
python bergama_corridor_map_v2.py --town town.pkl --corridor corr.png --data kit/Data --out DIR      works when it ends with "RESULT ok"
town.pkl = houses, their shadows, streets and contour lines of the masterplan copy layers3000 v2 (bergama_corridor_map_shapes_v1.py); corr.png = the same copy without its town, 1.5 px per unit.
A house takes the colour of the nearest of Aras's seven areas (9 Nov); nothing fades to grey. draw(page, x, y, width) is used by the nodes sheet."""
import io, json, os, pickle, sys
import fitz
import numpy as np
from PIL import Image
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely import affinity
Image.MAX_IMAGE_PIXELS = None
arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
COL = {"N1": "9DB07A", "N2": "DB9A90", "N3": "E3BE78", "N4": "7FB8AC", "N5": "8AA9CB", "N6": "B19BBE"}
KEY = {"YN": "N1", "DN": "N1", "2": "N2", "3": "N3", "4": "N4", "5": "N5", "6": "N6"}
GREY, SHADE, GROUND, BLOCK, ROADLINE, HILL = "E6E6E4", "D6D6D3", "F7F7F5", "F1F1EE", "DEDEDB", "E9E9E6"
WIN = (84.0, 48.0, 6300.0, 1196.0)
U = .45690
v3 = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
soft = lambda h: "".join("%02X" % int(round(a * .74 + b * .26)) for a, b in zip([int(h[i:i + 2], 16) for i in (0, 2, 4)], (240, 240, 238)))
COL = {k: soft(v) for k, v in COL.items()}
mix = lambda a, b, t: tuple((v3(a) * (1 - t) + v3(b) * t) / 255)


def load(town, corridor, data):
    T = pickle.load(open(town, "rb")); Z = json.load(open(os.path.join(data, "bergama_area_zones.json")))["areas"]; P = json.load(open(os.path.join(data, "masterplan_place_v1.json")))
    M, E = np.array(P["matrix"][:4]).reshape(2, 2), np.array(P["matrix"][4:])
    A = {}
    for k, z in Z.items(): A.setdefault(KEY[k], []).append(Polygon(np.linalg.solve(M, (np.array(z["ring"])[:, :2] - E).T).T).buffer(0))
    A = {k: unary_union(q) for k, q in A.items()}
    H = []
    for r in T["existing_buildings"] + T["evler"]:
        g = Polygon(r[0]).buffer(0); c = g.centroid; d = {k: a.distance(c) for k, a in A.items()}; k = min(d, key=d.get)
        H.append((r, k, 0))
    # shadows take the tone of the house they touch
    from shapely.strtree import STRtree
    G = [Polygon(h[0][0]).buffer(0) for h in H]; tr = STRtree(G); S = []
    for r in T["building_shadow"]:
        p = Polygon(r[0]).buffer(0)
        if p.is_empty: continue
        n = tr.nearest(p.centroid); S.append((r, H[n][1], H[n][2]))
    return dict(T=T, A=A, H=H, S=S, G=G, corridor=corridor)


def draw(pg, D, x, y, w):
    k = w / (WIN[2] - WIN[0]); h = (WIN[3] - WIN[1]) * k; box = fitz.Rect(x, y, x + w, y + h)
    q = lambda p: fitz.Point(x + (p[0] - WIN[0]) * k, y + (p[1] - WIN[1]) * k)
    inside = lambda a, m=30: a[:, 0].max() > WIN[0] - m and a[:, 0].min() < WIN[2] + m and a[:, 1].max() > WIN[1] - m and a[:, 1].min() < WIN[3] + m
    # everything is drawn on a page of its own, so the window cuts it cleanly
    d2 = fitz.open(); d2.new_page(width=w, height=h); p2 = d2[0]; ox, oy = x, y; q = lambda p: fitz.Point((p[0] - WIN[0]) * k, (p[1] - WIN[1]) * k)
    p2.draw_rect(fitz.Rect(0, 0, w, h), color=None, fill=tuple(v3(GROUND) / 255))
    # ground: the light tone of the nearest area, so open land and streets belong to an area too
    n = 700; m = int(n * h / w); gx, gy = np.meshgrid(WIN[0] + (np.arange(n) + .5) * (WIN[2] - WIN[0]) / n, WIN[1] + (np.arange(m) + .5) * (WIN[3] - WIN[1]) / m)
    import shapely
    pt = shapely.points(gx.ravel(), gy.ravel()); ks = list(COL); near = np.argmin([shapely.distance(D["A"][a], pt) for a in ks], 0)
    im = np.array([v3(GROUND) * .84 + v3(COL[a]) * .16 for a in ks])[near].reshape(m, n, 3); b = io.BytesIO(); Image.fromarray(im.round().astype("uint8")).resize((n * 4, m * 4), Image.BICUBIC).save(b, "PNG")
    p2.insert_image(fitz.Rect(0, 0, w, h), stream=b.getvalue(), keep_proportion=False)
    s = p2.new_shape()
    for a in D["T"]["contours"]:
        if inside(a): s.draw_polyline([q(p) for p in a])
    s.finish(color=tuple(v3(HILL) / 255), width=.35, closePath=False)
    # blocks: the ground between houses that stand together, in the light tone of the area; streets stay white
    for n, c in COL.items():
        g = unary_union([affinity.scale(p, 1, 1).buffer(9, join_style=2) for p, o in zip(D["G"], D["H"]) if o[1] == n and o[2] < .999]).buffer(-5.5, join_style=2).simplify(1.2)
        for t in (0, .35, .7):
            sel = unary_union([p.buffer(9, join_style=2) for p, o in zip(D["G"], D["H"]) if o[1] == n and t <= o[2] < t + .35]).buffer(-5.5, join_style=2).simplify(1.2)
            for a in getattr(sel, "geoms", [sel]):
                if a.is_empty: continue
                s.draw_polyline([q(p) for p in a.exterior.coords])
                for i in a.interiors: s.draw_polyline([q(p) for p in i.coords])
                s.finish(color=None, fill=mix("FAFAF8", c, .34 * (1 - t)), closePath=True, even_odd=True)
    for a in D["T"]["roads"]:
        if inside(a): s.draw_polyline([q(p) for p in a])
    s.finish(color=tuple(v3(ROADLINE) / 255), width=.3, closePath=False)
    for L, dark in ((D["S"], .80), (D["H"], 1)):
        for r, n, t in L:
            if not inside(r[0]): continue
            c = np.array(mix(COL[n], GREY, t)) * (dark if dark == 1 else dark + .12 * t)
            for ring in r: s.draw_polyline([q(p) for p in ring])
            s.finish(color=None, fill=tuple(c), closePath=True, even_odd=True)
    s.commit()
    im = Image.open(D["corridor"]).convert("RGBA"); f = im.width / 7233.3553643; im = im.crop([int(round(v * f)) for v in WIN]); b = io.BytesIO(); im.save(b, "PNG")
    # the water lets the ground through: white below it
    s = p2.new_shape()
    for r in D["T"]["su_outline"]: s.draw_polyline([q(p) for p in r[0]]); s.finish(color=None, fill=(1, 1, 1), closePath=True)
    s.commit(); p2.insert_image(fitz.Rect(0, 0, w, h), stream=b.getvalue())
    pg.show_pdf_page(box, d2, 0); return k


if __name__ == "__main__":
    O = arg("--out", "."); D = load(arg("--town"), arg("--corridor"), arg("--data")); W = 801 * 72 / 25.4
    doc = fitz.open(); doc.new_page(width=W, height=W * (WIN[3] - WIN[1]) / (WIN[2] - WIN[0])); draw(doc[0], D, 0, 0, W)
    doc.save(os.path.join(O, "corridor_map.pdf"), garbage=4, deflate=True); doc[0].get_pixmap(dpi=200).save(os.path.join(O, "corridor_map.png"))
    print("houses", len(D["H"]), {k: sum(h[1] == k for h in D["H"]) for k in COL}); print("RESULT ok")
