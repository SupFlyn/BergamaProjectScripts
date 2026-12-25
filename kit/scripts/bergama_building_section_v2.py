"""bergama_building_section_v2.py: building sections in the style Aras chose on 25 Dec 2026 (Urban Agency, exhibition centre Herning, letter W).

python bergama_building_section_v2.py kit/Data/building_sections_w_hub.json --model hub.glb --rooms hub.rooms.json --site hub_site.npz --trees DIR --out DIR

The look, measured on W: the cut is white with a black outline, no fill below the ground line; rooms run from cool grey under the ceiling to
almost white at the floor; what stands behind has thin dark lines; furniture is pale with a few soft colours; one row of real trees, the rest pale
shapes in the mist, both seen through the glass too; people dark grey; room names in small capitals.
The JSON gives the line, the frame, the people and names that differ from the model. Rooms are named from the model.
Works when every section prints its cut area and the last line says RESULT ok."""
import argparse, json, os, re, sys
import numpy as np
import cv2
import fitz
import trimesh
from PIL import Image
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "Data")
ARGS, sys.argv = sys.argv, sys.argv[:1]
sys.path.insert(0, HERE)
import bergama_building_axo_v1 as X
sys.argv = ARGS

PX = 0.0125                                                         # m per picture point
MM = 72 / 25.4
EPS = 0.013                                                         # the cut lies this much behind the line, so faces lying in it do no harm
FONTS = ["C:/Windows/Fonts/arial.ttf", "/Library/Fonts/Arial.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"]
W = {"outline_m": 0.075, "ground_m": 0.16, "black": (0.11, 0.11, 0.115), "person": (62, 62, 64),
     "ceiling": 118, "floor": 236, "fade_m": 0.75,                  # grey under a cut ceiling, grey at the floor, depth of the shade
     "far_tree": (232, 235, 234), "name_mm": 2.5, "title_mm": 5.0, "label_mm": 3.5}
# paint of what stands behind the cut, before the grey of the room goes over it
PAINT = {"wall": (247, 248, 249), "slab": (252, 252, 252), "column": (250, 250, 250), "timber": (246, 244, 241), "rail": (205, 208, 210),
         "white": (250, 250, 250), "red": (214, 170, 168), "blue": (165, 196, 203), "oak": (232, 222, 208), "land": (244, 246, 245)}


def paint_of(name):
    c, s = name.split("__", 1)
    if c.startswith("FURN") or c == "OBJECT":
        for k, v in (("Chair|Bar-Stool", "red"), ("Sofa|Bean|Ottoman", "blue"), ("Table|Bench|Wood", "oak")):
            if re.search(k, name):
                return v
        return "white"
    if "Wood" in s or "Timber" in s:
        return "timber"
    return {"SLAB": "slab", "CEILING": "slab", "STAIR": "slab", "COLUMN": "column", "RAILING": "rail"}.get(c, "wall")


def turned(P, s):
    """model x, y, height -> along the section, height, distance behind the cut"""
    a, b, z = P[..., 0], P[..., 1], P[..., 2]
    return {"+y": np.stack([a, z, b - s["at"]], -1), "-x": np.stack([b, z, s["at"] - a], -1), "+x": np.stack([-b, z, a - s["at"]], -1),
            "-y": np.stack([-a, z, s["at"] - b], -1)}[s["looks"]]


def seen(P, s, size):
    """depth picture of triangles: distance behind the cut (1000 = nothing) and the number of the triangle"""
    h, w = size
    Z, I, F = np.full(size, -1e9), np.zeros(size + (1,)), np.full(size, -1, np.int64)
    if len(P):
        V = np.stack([(P[..., 0] - s["x"][0]) / PX, (s["z"][1] - P[..., 1]) / PX, -P[..., 2]], -1)
        X.draw(V, np.zeros((len(V), 1)), np.arange(len(V)), Z, I, F)
    return np.where(F >= 0, -Z, 1e3), F


def edges(D, N, C):
    """lines where the depth jumps, where two faces meet and where the material changes; each belongs to the nearer side"""
    out, dep = np.zeros(D.shape, bool), np.full(D.shape, 1e3)
    for ax in (0, 1):
        a, b = [slice(None)] * 2, [slice(None)] * 2
        a[ax], b[ax] = slice(0, -1), slice(1, None)
        a, b = tuple(a), tuple(b)
        near, step = np.minimum(D[a], D[b]), np.abs(np.diff(D, axis=ax))
        roll = np.maximum(np.roll(step, 1, ax), np.roll(step, -1, ax))
        e = (near < 900) & ((step > 0.05 + 3 * roll) | (C[a] != C[b]) | (((N[a] * N[b]).sum(-1) < 0.9) & (step < 0.3)))
        out[a] |= e
        dep[a] = np.where(e, np.minimum(dep[a], near), dep[a])
    return out, dep


def tree_picture(path, far, h_px):
    im = Image.open(path).convert("RGBA")
    im = im.resize((max(1, round(im.width * h_px / im.height)), h_px), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    c, al = a[..., :3], a[..., 3] / 255
    g = c.mean(2, keepdims=True)
    if far:                                                         # a pale shape with a trace of the leaves, the holes in the crown closed, the foot lost in the mist
        k = max(3, int(0.3 / PX)) | 1
        m = np.pad((al > 0.35).astype(np.uint8), k)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
        ring, tree = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
        for q, o in zip(ring, tree[0]):
            if o[3] >= 0 and cv2.contourArea(q) * PX ** 2 < 2.5:
                cv2.drawContours(m, [q], 0, 1, -1)
        al = cv2.GaussianBlur(m[k:-k, k:-k].astype(np.float32), (0, 0), 5)
        t = cv2.GaussianBlur(g[..., 0], (0, 0), 3)
        t = (t - t[al > 0.5].mean()) / max(t[al > 0.5].std(), 1)
        al *= np.clip((h_px - 1 - np.arange(h_px)) * PX / 4, 0, 1)[:, None].astype(np.float32)
        return np.clip(np.array(W["far_tree"], np.float32) + 4.5 * np.clip(t, -2, 2)[..., None], 0, 255), al
    m = (g[..., 0] * al).sum() / al.sum()                           # light and dark of the leaves as on W, greyish green, a little of their own colour
    d = ((g[..., 0] - m) ** 2 * al).sum() / al.sum()
    t = 148 + (g - m) * 33 / max(d ** 0.5, 1)
    c = t * np.array((0.975, 1.055, 0.90), np.float32) + (c - g) * 0.06
    return np.clip(c, 0, 255), al * 0.95


def lay(im, c, al, x, y):
    """picture c with cover al on im, left top at x, y"""
    h, w = al.shape
    y0, y1, x0, x1 = max(0, y), min(im.shape[0], y + h), max(0, x), min(im.shape[1], x + w)
    if y0 < y1 and x0 < x1:
        a = al[y0 - y:y1 - y, x0 - x:x1 - x, None]
        q = c[y0 - y:y1 - y, x0 - x:x1 - x] if c.ndim == 3 else c
        im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - a) + q * a


def surface(tri, s, x0, x1):
    """height of the land on the section line, a point every 10 cm"""
    E = []
    for t in tri[(tri[..., 2].min(1) < 0) & (tri[..., 2].max(1) >= 0)]:
        h = [t[i][:2] + (t[i - 1][:2] - t[i][:2]) * t[i][2] / (t[i][2] - t[i - 1][2]) for i in range(3) if (t[i][2] < 0) != (t[i - 1][2] < 0)]
        if len(h) == 2:
            E.append(sorted(map(tuple, h)))
    g = []
    for x in np.arange(x0 - 0.5, x1 + 0.51, 0.1):
        z = max([p[1] + (q[1] - p[1]) * (x - p[0]) / max(q[0] - p[0], 1e-9) for p, q in E if p[0] <= x <= q[0]], default=None)
        if any(a <= x <= b for a, b in s["paving"]):
            z = 0.0
        if z is not None:
            g.append((float(x), float(z)))
    for a, b in s["paving"]:                                        # the edge of the paving stands upright
        for v, d in ((a, -1), (b, 1)):
            o = [q for q in g if 0.15 < (q[0] - v) * d < 0.9]
            if o:
                g = [q for q in g if not 0 < (q[0] - v) * d < 0.9] + [(v, 0.0), (v + d * 0.001, float(np.median([q[1] for q in o])))]
    return sorted(g)


def pieces(g):
    return [q for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon" and q.area > 1e-4]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("data")
    for k in ("--model", "--rooms", "--site", "--trees", "--out"):
        p.add_argument(k, required=True)
    a = p.parse_args()
    J = json.load(open(a.data, encoding="utf-8"))
    os.makedirs(a.out, exist_ok=True)
    parts = [(n, b) for n, g in trimesh.load(a.model).geometry.items() if not n.startswith("SITE") for b in X.bodies(g)]
    rooms = json.load(open(a.rooms, encoding="utf-8"))["rooms"]
    S = np.load(a.site)
    keep = (S["tri"][..., 2].max(1) > -4.6) & (S["mat"] != "kerb")  # without the pit that the site file has under the building
    site, trees = S["tri"][keep].astype(float), json.loads(str(S["trees"]))
    cut_out = {e["file"][:-4]: e for k, v in json.load(open(os.path.join(DATA, "cutouts", "cutouts.json"), encoding="utf-8"))["cutouts"].items()
               if k.startswith("person") for e in (v if isinstance(v, list) else [v])}
    font = fitz.Font(fontfile=next(q for q in FONTS if os.path.isfile(q)))
    flags = []
    for s in J["sections"]:
        (x0, x1), (z0, z1) = s["x"], s["z"]
        size = int(round((z1 - z0) / PX)), int(round((x1 - x0) / PX))
        col = lambda x: (x - x0) / PX
        row = lambda z: (z1 - z) / PX
        # ---- what is cut, what stands behind
        cut_, tri, name, pane = {}, [], [], []
        for n, b in parts:
            q = turned(b, s)
            if q[..., 2].max() < EPS:
                continue
            loose, glass = n.startswith(("FURN", "OBJECT", "RAILING")), bool(re.search("__Glass", n))
            if q[..., 2].min() < EPS:
                if not loose:
                    cut_.setdefault("glass" if glass else n.replace("CEILING", "SLAB"), []).append(q)
                q = X.clip_z(q, EPS, 500)
            if glass and not n.startswith("OBJECT"):
                pane.append(q)
            else:
                tri.append(q)
                name += [(paint_of(n), loose)] * len(q)
        P = np.concatenate(tri)
        D, F = seen(P, s, size)
        G, _ = seen(np.concatenate(pane), s, size)
        land = turned(site, s)
        g = surface(land, s, x0, x1)
        L, _ = seen(X.clip_z(land, 3, 120), s, size)
        n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
        n = np.abs(n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None])
        has = F >= 0
        keys = sorted(PAINT)
        code = np.array([keys.index(q[0]) for q in name])
        C = np.where(has, code[F], -1)
        N = np.where(has[..., None], n[F], 0)
        # ---- the back: mist, pale trees, land, real trees
        im = np.full(size + (3,), 255, np.float32)
        T = []
        for i, (lib, x, y, z, w, h) in enumerate(trees):
            q = turned(np.array([x, y, z]), s)
            if lib.startswith("Tree") and 0.5 < q[2] < s.get("tree_depth", 150) and x0 - 8 < q[0] < x1 + 8:
                T.append((float(q[2]), float(q[0]), z, h, i))
        T.sort(reverse=True)
        near = {t[4] for t in sorted(T)[:s.get("near_trees", 6)]}
        up = np.clip(1 - (z1 - np.arange(size[0]) * PX) / 7, 0, 1)[:, None, None].astype(np.float32)
        mist = (L < 900)[..., None] * up                            # the land behind only as mist near the ground
        im = im * (1 - mist) + np.array(PAINT["land"], np.float32) * mist
        for v, x, z, h, i in T:
            kind = ("acer%d_0_green.png" if i % 3 else "alder%d_0_green.png") % (i % 6 + 1)
            c, al = tree_picture(os.path.join(a.trees, kind), i not in near, int(h / PX))
            lay(im, c, al, int(col(x)) - al.shape[1] // 2, int(row(z - 0.1)) - al.shape[0])
        # ---- the building behind the cut
        paint = np.array([PAINT[k] for k in keys], np.float32)[C] * (1 - 0.07 * N[..., :1]) .astype(np.float32)
        im = np.where(has[..., None], paint, im)
        pane_ = (G < D) & (G < 900)
        im = np.where(pane_[..., None], im * 0.42 + np.array((240, 243, 245), np.float32) * 0.58, im)    # glass: what is behind it shows faintly
        body = has | pane_
        solid = [Polygon(c[:, :2]) for k, q in cut_.items() if k != "glass" for r in list(q) + ([np.concatenate(q)] if len(q) > 1 else []) for c in X.cap(r, EPS)]
        U = unary_union([q.buffer(0.012, join_style=2) for q in solid]).buffer(-0.012, join_style=2)
        gx = LineString(g)
        under = Polygon(g + [(g[-1][0], z0 - 5), (g[0][0], z0 - 5)]).buffer(0)
        U = unary_union(pieces(U.difference(under.buffer(0.02))))   # nothing below the ground line, as on W
        for q in s.get("floor", []):                                # the floor finish belongs to the ground line
            U = U.difference(box(q[0], -1, q[1], q[2]))
        U = [q for q in pieces(U.buffer(-0.01).buffer(0.01, join_style=2)) if q.area > 0.004]
        M = np.zeros(size, np.uint8)
        for q in U:
            cv2.fillPoly(M, [np.round([(col(x), row(z)) for x, z in c.coords]).astype(np.int32) for c in [q.exterior] + list(q.interiors)], 1)
        # ---- grey of the rooms: dark right under a cut ceiling, lighter towards the floor, a little darker beside cut walls
        d = np.full(size, 1e6, np.float32)
        run = np.full(size[1], 1e6, np.float32)
        for j in range(size[0]):
            run = np.where(M[j] > 0, 0, run + PX)
            d[j] = run
        roof = cv2.blur(np.where(d < 50, 1.07 / (1 + np.exp((np.minimum(d, 50) - W["fade_m"]) / 0.28)), 0), (int(0.5 / PX) | 1, 1))
        side = np.exp(-cv2.distanceTransform(1 - M, cv2.DIST_L2, 5) * PX / 0.5) * (d < 50)
        lo, hi = W["ceiling"] / 250, W["floor"] / 250
        k = hi - (hi - lo) * np.clip(roof + 0.22 * side, 0, 1)
        k = np.where((d < 50) & body, k, np.where(d < 50, 1 - (1 - k) * 0.45, 1))
        k = cv2.GaussianBlur(k.astype(np.float32), (0, 0), 1.2)
        im *= k[..., None] * np.array([0.985, 1.0, 1.013], np.float32) ** (4 * (1 - k[..., None]))
        busy = np.zeros(size, np.float32)                           # lines and people, the room names keep off them
        # ---- lines
        soft = np.array([q[1] for q in name])
        loose = has & soft[F]
        e, dep = edges(D, N, C)
        e2, dep2 = edges(np.where(pane_, G, 1e3), np.ones(size + (3,)), np.where(pane_, 1, 0))
        for e_, dep_, weak in ((e2 & ~e, dep2, 0.35), (e & loose, dep, 0.38), (e & ~loose, dep, 1.0)):
            t = cv2.GaussianBlur(cv2.dilate(e_.astype(np.uint8), np.ones((2, 2), np.uint8)).astype(np.float32), (0, 0), 0.6)[..., None]
            grey = np.interp(np.where(dep_ < 900, dep_, 30), [0, 6, 15, 40], [50, 80, 135, 200]).astype(np.float32)
            grey = -cv2.dilate(-grey, np.ones((3, 3), np.uint8))[..., None]
            im = im * (1 - t * weak) + np.minimum(grey, im) * t * weak
            busy = np.maximum(busy, t[..., 0])
        q = np.array([(col(x), row(z - 0.02)) for x, z in g] + [(size[1] + 9, size[0] + 9), (-9, size[0] + 9)])
        cv2.fillPoly(im, [np.round(q).astype(np.int32)], (255, 255, 255))      # below the ground line the sheet stays white
        for r in s.get("people", []):
            e = cut_out[r["who"]]
            q = Image.open(os.path.join(DATA, "cutouts", e["file"])).convert("RGBA").getchannel("A")
            q = q.crop(q.getbbox())
            h = int(e["h_m"] * r.get("k", 1) / PX)
            q = np.asarray(q.resize((max(1, q.width * h // q.height), h), Image.LANCZOS)).astype(np.float32) / 255
            q = q[:, ::-1] if r.get("flip") else q
            z = r["z"] if "z" in r else float(np.interp(r["x"], *zip(*g)))
            lay(im, np.array(W["person"], np.float32), q, int(col(r["x"])) - q.shape[1] // 2, int(row(z)) - q.shape[0])
            busy[max(0, int(row(z)) - h - 12):int(row(z)), max(0, int(col(r["x"])) - q.shape[1] // 2):int(col(r["x"])) + q.shape[1] // 2] = 1
        yy, xx = np.mgrid[0:size[0], 0:size[1]].astype(np.float32) * PX
        rim = np.clip(np.minimum(yy / 2, np.minimum(xx, size[1] * PX - xx) / 3), 0, 1)[..., None]     # the picture runs out softly at the frame
        im = 255 - (255 - im) * rim
        # ---- the sheet
        kk = 1000 / J["scale"] * MM
        count = cv2.integral(np.maximum(busy, M))
        doc = fitz.open()
        page = doc.new_page(width=(x1 - x0) * kk, height=(z1 - z0) * kk)
        f = os.path.join(a.out, s["file"])
        Image.fromarray(im.clip(0, 255).astype(np.uint8)).save(f + "_picture.jpg", quality=95, subsampling=0)
        page.insert_image(page.rect, filename=f + "_picture.jpg")
        pt = lambda x, z: fitz.Point((x - x0) * kk, (z1 - z) * kk)
        w = W["outline_m"]

        def fill(polys, c):
            sh = page.new_shape()
            for q in polys:
                for r in [q.exterior] + list(q.interiors):
                    sh.draw_polyline([pt(*v) for v in r.coords])
                sh.finish(fill=c, color=None, even_odd=True, closePath=True)
            sh.commit()
        black = [r for q in U for r in pieces(q.buffer(0.012, join_style=2))]
        fill(black, W["black"])
        fill([r for q in black for r in pieces(q.buffer(-w, join_style=2))], (1, 1, 1))
        Q = [Polygon(c[:, :2]) for r in cut_.get("glass", []) for c in X.cap(r, EPS)]
        fill([r for q in Q for r in pieces(q.buffer(0.01, join_style=2).difference(under))], W["black"])
        fill(pieces(gx.buffer(W["ground_m"], join_style=2, cap_style=2).intersection(under)), W["black"])

        def text(x, z, t, mm, mid=False):
            fs = mm / 0.716 * MM
            tw = fitz.TextWriter(page.rect)
            q = pt(x, z)
            tw.append((q.x - (font.text_length(t, fs) / 2 if mid else 0), q.y), t, font=font, fontsize=fs)
            tw.write_text(page, color=W["black"])
        own = s.get("names", {})
        line = {"+y": LineString([(-500, s["at"]), (500, s["at"])]), "-x": LineString([(s["at"], -500), (s["at"], 500)])}
        for q in rooms:
            i = Polygon(q["poly"]).intersection(line.get(s["looks"], line["+y"] if s["looks"] == "-y" else line["-x"]))
            if i.is_empty:
                continue
            b = np.array(i.bounds).reshape(2, 2)
            u = [turned(np.array([v[0], v[1], 0.0]), s)[0] for v in b]
            t = own.get(q["name"], q["long"]).upper()
            wide = font.text_length(t, W["name_mm"] / 0.716 * MM) / kk
            if not t or wide > abs(u[1] - u[0]) - 0.3:
                continue
            best = None                                             # the clearest place near the middle, between 1.9 and 2.7 m above the floor
            for up in np.arange(1.9, 2.71, 0.1):
                for x in np.arange(min(u) + wide / 2 + 0.3, max(u) - wide / 2 - 0.29, 0.1):
                    z = round(q["z0"], 1) + up
                    i0, i1, j0, j1 = int(row(z + 0.62)), int(row(z - 0.1)), int(col(x - wide / 2 - 0.1)), int(col(x + wide / 2 + 0.1))
                    c = (count[i1, j1] - count[i0, j1] - count[i1, j0] + count[i0, j0]) / 60 + abs(x - sum(u) / 2) * 0.4 + abs(up - 2.1) * 0.6
                    if best is None or c < best[0]:
                        best = c, x, z
            if best:
                text(best[1], best[2], t, W["name_mm"], True)
        x, z = s["title_at"]
        text(x, z, "Section %s  1:%d" % (s["title"], J["scale"]), W["title_mm"])
        if s.get("bar_at"):
            x, z = s["bar_at"]
            for u, v, c in ((0, 5, W["black"]), (5, 10, (1, 1, 1)), (10, 20, W["black"])):
                page.draw_rect(fitz.Rect(pt(x + u, z + 0.16), pt(x + v, z)), color=W["black"], fill=c, width=0.4)
            for u, t in ((0, "0"), (5, "5"), (10, "10"), (20, "20 m")):
                text(x + u, z + 0.4, t, W["label_mm"], u < 20)
        doc.save(f + ".pdf", deflate=True, garbage=3)
        page.get_pixmap(dpi=200).save(f + ".png")
        area = sum(q.area for q in U)
        print("%s: cut %.1f m2 in %d pieces, highest cut point %+.2f, %d trees behind (%d real), %.0f x %.0f mm" % (s["title"], area, len(U), max(q.bounds[3] for q in U), len(T), len(near), page.rect.width / MM, page.rect.height / MM))
        if area < 3:
            flags.append(s["title"])
    print("RESULT ok" if not flags else "FLAG almost nothing cut in " + ", ".join(flags))


if __name__ == "__main__":
    main()
