# -*- coding: utf-8 -*-
"""bergama_node_axo_v1.py (23 Dec 2026): the small axonometries of the concept sheet A0-2, one 120 x 120 m block per node, drawn from
the 3D shapes that bergama_node_shapes_v1.py read out of the Archicad model. Runs in the cloud or on a laptop without Archicad.
  python bergama_node_axo_v1.py --shapes DIR --out DIR [--only N1,N3] [--px 1500] [--size 120]
Look = the clay drawings Aras likes (final_review_2026-12-23/edge_blocks/clay_drawings): parallel view from 35.264 degrees, corner to the
viewer, white background, black cut, one flat colour per surface, one sun, no outlines. Colours = element_pens_v7.json, the same pen for
the same element as on every sheet. The black cut = every solid sliced on the two sides that face the viewer.
Writes <node>_axo.png and the PDF for the sheet box (drawing + the role line of board_texts_v1.json).
Works when every node writes both and the log has no FLAG. Needs numpy, numba, pillow, mapbox_earcut, trimesh, pymupdf."""
import glob, gzip, json, math, os, pickle, sys, time
import numpy as np
import trimesh
from numba import njit
from PIL import Image

import bergama_edge_geo_v1 as G

arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
HERE = os.path.dirname(os.path.abspath(__file__))
PEN = {e["key"]: e for e in json.load(open(os.path.join(HERE, "..", "Data", "element_pens_v7.json"), encoding="utf-8"))["elements"]}
RGB = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
FILL = {k: RGB(e["fill"][0]) for k, e in PEN.items() if e.get("fill")}
FILL["water_side"], FILL["reed"], FILL["trunk"] = RGB(PEN["water"]["line"]), RGB(PEN["lawn"]["line"]), RGB("7B7C79")
FILL["land"] = FILL["park"]                                         # ground that is not designed by us
CAP = 0.05                                                          # m, width of one column of the black cut
SIZE, PX, DEPTH = float(arg("--size", 120)), int(arg("--px", 1500)), 3.0      # block side m, picture side px, m of ground shown under the lowest point
LIGHT = (0.62, 0.38)                                                # share of light in the shade, share from the sun
MAT = (("timber deck", "deck"), ("stepped terrace", "deck"), ("cycle", "bike"), ("road", "road"), ("quay paving", "paving"), ("pavement", "paving"), ("park path", "paving"),
       ("sport", "paving"), ("park green", "lawn"), ("river bed", "existing"), ("bridge stone", "existing"), ("historic", "existing"), ("bergama ground", "land"))


def key_of(r):
    """pen of one element: layer first, then building material"""
    la, m = r["layer"].lower(), (r.get("mat") or "").lower()
    if "water - " in la or m == "bergama water":
        return "water"
    if r.get("src") == "canopies" or "canop" in la:
        return "canopy"
    if "grass hills" in la:
        return "lawn"
    for k, v in MAT:
        if k in m:
            return v
    if r["type"] in ("Window", "Door", "CurtainWall", "Skylight"):
        return "glass"
    if "furniture" in la or r["type"] in ("Lamp", "Railing"):
        return "furniture"
    return "proposed" if r.get("ours") else "existing"


@njit(cache=False)
def draw(A, C, B, Z, I):
    """z-buffer: A triangles (n, 3, 3) in picture px (x, y) and depth, C shaded colours, B colours of the inside faces (x < 0 = not drawn)"""
    h, w = Z.shape
    for n in range(len(A)):
        ax, ay, az = A[n, 0]
        bx, by, bz = A[n, 1]
        cx, cy, cz = A[n, 2]
        det = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
        if abs(det) < 1e-12:
            continue
        col = C[n] if det > 0 else B[n]
        if col[0] < 0:
            continue
        i0, i1 = max(0, int(math.floor(min(ax, bx, cx) - .5))), min(w - 1, int(math.ceil(max(ax, bx, cx) - .5)))
        j0, j1 = max(0, int(math.floor(min(ay, by, cy) - .5))), min(h - 1, int(math.ceil(max(ay, by, cy) - .5)))
        for j in range(j0, j1 + 1):
            for i in range(i0, i1 + 1):
                px, py = i + .5 - ax, j + .5 - ay
                u = (px * (cy - ay) - (cx - ax) * py) / det
                v = ((bx - ax) * py - px * (by - ay)) / det
                if u >= -1e-9 and v >= -1e-9 and u + v <= 1 + 1e-9:
                    z = az + u * (bz - az) + v * (cz - az)
                    if z > Z[j, i]:
                        Z[j, i] = z
                        I[j, i] = col


def clip(V, T, planes):
    """triangles cut by the block: whole ones in bulk, only the crossing ones one by one"""
    if not len(T):
        return np.zeros((0, 3, 3))
    P = V[T]
    D = np.stack([P @ n - d for n, d in planes], 2)
    keep = P[(D <= 1e-9).all((1, 2))]
    part = np.where(~(D <= 1e-9).all((1, 2)) & ~(D >= -1e-9).all(1).any(1))[0]
    if not len(part):
        return keep
    v, t, _ = G.clip_soup(V, T[part], [""] * len(part), planes)
    return np.concatenate([keep, v[t]]) if len(t) else keep


def slice_columns(V, T, n, d, a, ds):
    """one closed body cut by the plane n.p = d: filled pieces (column, z from, z to), column width ds along the horizontal axis a"""
    P = V[T]
    h = P @ n - d
    P, h = P[(h.min(1) < 0) & (h.max(1) >= 0)], h[(h.min(1) < 0) & (h.max(1) >= 0)]
    hit = []
    for i in range(3):
        j = (i + 1) % 3
        x = (h[:, i] < 0) != (h[:, j] < 0)
        q = np.full((len(P), 3), np.nan)
        w = h[x, i] / (h[x, i] - h[x, j])
        q[x] = P[x, i] + (P[x, j] - P[x, i]) * w[:, None]
        hit.append(q)
    H = np.stack(hit, 1)
    if not len(H):
        return []
    H = H[~np.isnan(H[:, :, 0])].reshape(-1, 2, 3)                   # exactly two hits per crossing triangle
    sa, za = (H @ a) / ds, H[:, :, 2]
    out = {}
    for (s0, s1), (z0, z1) in zip(sa, za):
        if s0 > s1:
            s0, s1, z0, z1 = s1, s0, z1, z0
        for c in range(int(math.ceil(s0 - .5)), int(math.ceil(s1 - .5))):
            out.setdefault(c, []).append(z0 + (z1 - z0) * (c + .5 - s0) / (s1 - s0))
    return [(c, z[k], z[k + 1]) for c, z in out.items() for z in [sorted(z)] for k in range(0, len(z) - 1, 2)]


def ball(x, y, z, h, w):
    r = 0.33 * h if not w else min(0.5 * w, 0.40 * h)
    m = trimesh.creation.icosphere(subdivisions=2)
    s = trimesh.creation.cylinder(radius=max(0.12, 0.015 * h), height=h * 0.6, sections=6)
    return (np.array(m.vertices) * r + (x, y, z + h - r), m.faces), (np.array(s.vertices) + (x, y, z + 0.3 * h), s.faces)


def sheet_box(name, fp, px, out, w=125.2, h=111.0):
    """drawing on top, role line under it, exactly as big as the box on A0-2"""
    import fitz
    MM, cap = 72 / 25.4, 0.716
    size = next(q["min_mm"] for q in json.load(open(os.path.join(HERE, "..", "Data", "text_sizes_v1.json"), encoding="utf-8"))["sizes"] if q["key"] == "caption")
    T = json.load(open(os.path.join(HERE, "..", "Data", "board_texts_v1.json"), encoding="utf-8"))
    ff = next(p for p in (r"C:\Windows\Fonts\arial.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf") if os.path.isfile(p))
    font, ls = fitz.Font(fontfile=ff), [""]
    for q in T["roles"][name].split():
        t = (ls[-1] + " " + q).strip()
        ls[-1:] = [ls[-1], q] if font.text_length(t, size / cap * MM) > w * MM else [t]
    top = h - 1.75 * size * len(ls) - 2
    k = min(w / px[0], top / px[1])
    d = fitz.open()
    pg = d.new_page(width=w * MM, height=h * MM)
    x, y = (w - px[0] * k) / 2, top - px[1] * k
    pg.insert_image(fitz.Rect(x * MM, y * MM, (x + px[0] * k) * MM, top * MM), filename=fp)
    for i, l in enumerate(ls):
        pg.insert_text((0, (top + 2 + 1.75 * size * (i + 1) - 1) * MM), l, fontsize=size / cap * MM, fontname="AX", fontfile=ff)
    d.save(os.path.join(out, "%s_%s.pdf" % (name.lower(), {"N1": "neighbourhoods", "N2": "cultural_heritage", "N3": "bazaar", "N4": "archaeological_site", "N5": "settled_housing", "N6": "industrial_area"}[name])), deflate=True)


def node(name, rows, S, c, to_water, out):
    t0 = time.time()
    c = np.array([c[0], c[1], 0.0])
    f = math.atan2(to_water[1], to_water[0]) + math.pi / 4          # the corner nearest the viewer lies towards the water
    ex, ey = np.array([math.cos(f), math.sin(f), 0]), np.array([-math.sin(f), math.cos(f), 0])
    soup, n_el, caps = [], {}, []
    side = [(n, SIZE / 2) for n in (ex, -ex, ey, -ey)]
    for r in rows:
        b = r["box"]
        if b[0] > c[0] + SIZE or b[3] < c[0] - SIZE or b[1] > c[1] + SIZE or b[4] < c[1] - SIZE:
            continue
        k = key_of(r)
        if "bodies" not in r:                                       # plants and people: placement only
            o, d = r["origin"], r.get("dim") or {}
            p = np.array([o["x"], o["y"], o["z"]]) - c
            if abs(p @ ex) > SIZE / 2 - 1 or abs(p @ ey) > SIZE / 2 - 1:
                continue
            h = float(d.get("z") or b[5] - b[2])
            lib = r["lib"]
            if lib.startswith(("Tree", "Pine")):
                crown, trunk = ball(*p, h, float(d.get("x") or 0))
                soup += [(crown[0][crown[1]], "tree", None), (trunk[0][trunk[1]], "trunk", None)]
                k = "tree"
            else:
                k = "people" if lib.startswith("Silhouette") else "reed"
                q = 0.25 if k == "people" else max(0.25, 0.35 * float(d.get("x") or 0.8))
                x, y, z = p
                V = np.array(((x - q, y, z), (x + q, y, z), (x, y, z + h), (x, y - q, z), (x, y + q, z)))
                soup.append((V[np.array(((0, 1, 2), (3, 4, 2)))], k, k))
            n_el[k] = n_el.get(k, 0) + 1
            continue
        got = 0
        for body in r["bodies"]:
            V, T, _n = r.setdefault("tri", {}).get(id(body)) or r["tri"].setdefault(id(body), G.tri_body(body, S))
            t = clip(V - (G.OX, G.OY, 0) - c, T, side)
            if len(t):
                soup.append((t, k, None))
                got = 1
                for nn, a in ((ex, ey), (ey, ex)):                  # the two sides that face the viewer
                    caps += [(nn, a, k) + q for q in slice_columns(V - (G.OX, G.OY, 0) - c, T, nn, SIZE / 2 - .01, a, CAP)]
        n_el[k] = n_el.get(k, 0) + got
    if not soup:
        print("FLAG %s: nothing within the block" % name)
        return
    low = [float(q[0][:, :, 2].max(1).min()) for q in soup if q[1] == "water"]
    base = (min(low) if low else min(float(q[0][:, :, 2].max(1).min()) for q in soup)) - DEPTH          # flat underside, DEPTH below the water
    v = (ex + ey) / math.sqrt(2)                                    # from the block to the viewer, in plan
    e = math.radians(35.264)
    R = np.array([np.cross((0, 0, 1), v), -math.sin(e) * v + (0, 0, math.cos(e)), math.cos(e) * v + (0, 0, math.sin(e))])   # right, up, to the viewer
    sun = -v * 0.55 + R[0] * -0.75
    sun = np.array([sun[0], sun[1], math.tan(math.radians(44)) * math.hypot(sun[0], sun[1])])
    sun /= np.linalg.norm(sun)
    A, C, B = [], [], []
    quad = {True: [], False: []}
    lim = SIZE / 2 / CAP
    top, river = {}, {}                                          # the ground is one body down to the flat underside, also where the model has pits
    for nn, a, k, col, z0, z1 in caps:
        q = (nn is ex, col)
        if k == "water":
            river[q] = min(river.get(q, 1e9), z0)
        elif k in ("land", "lawn", "paving", "road", "bike", "deck"):
            top[q] = max(top.get(q, -1e9), z1)
    top.update(river)                                               # under the water: up to the bed
    for f0 in (True, False):                                        # joints between two ground pieces, up to 2 m wide
        c_ = sorted(q[1] for q in top if q[0] == f0)
        for a, b in zip(c_, c_[1:]):
            if 1 < b - a <= 2 / CAP:
                for i in range(a + 1, b):
                    top.setdefault((f0, i), top[f0, a] + (top[f0, b] - top[f0, a]) * (i - a) / (b - a))
    caps += [(ex if q[0] else ey, ey if q[0] else ex, "land", q[1], base, z) for q, z in top.items()]
    for nn, a, k, col, z0, z1 in caps:
        wet = k == "water"
        z0, z1 = max(z0, base), max(z1, base)
        if z1 - z0 > 1e-3 and -lim <= col < lim:
            o = nn * SIZE / 2
            p, q = o + a * col * CAP, o + a * (col + 1) * CAP
            up = np.array((0, 0, 1.0))
            quad[wet] += [(p + up * z0, q + up * z0, q + up * z1), (p + up * z0, q + up * z1, p + up * z1)]
    for wet, q in quad.items():
        if q:
            A.append(np.array(q) + R[2] * (.02 if wet else .05))    # a touch nearer than what it cuts
            C.append(np.tile(np.array(FILL["water_side" if wet else "cut"], float), (len(q), 1)))
            B.append(C[-1])
    for t, k, inside in soup:
        t = t.copy()
        t[:, :, 2] = np.maximum(t[:, :, 2], base)                   # the ground bodies are far deeper: flat underside
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
        if inside is not None and k == inside:
            n = np.tile((0, 0, 1.0), (len(t), 1))                   # crossed blades: same light on both sides
        s = LIGHT[0] + LIGHT[1] * np.clip(n @ sun, 0, 1) / max(sun[2], .01)
        A.append(t)
        C.append(np.clip(np.array(FILL["proposed" if k == "canopy" else k], float)[None] * np.minimum(s, 1.06)[:, None], 0, 255))
        B.append(C[-1] if inside == k else np.full((len(t), 3), -1.0))
    A, C, B = np.concatenate(A), np.concatenate(C), np.concatenate(B)
    P = A @ R.T
    lo, hi = P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0)
    W = PX * 2
    s = W * 0.98 / max(hi[0] - lo[0], hi[1] - lo[1])
    H = int(min(W, (hi[1] - lo[1]) * s + 0.02 * W))
    P = np.stack([(P[:, :, 0] - (lo[0] + hi[0]) / 2) * s + W / 2, (P[:, :, 1] - (lo[1] + hi[1]) / 2) * s + H / 2, P[:, :, 2]], 2)
    Z, I = np.full((H, W), -1e9), np.full((H, W, 3), 255.0)
    draw(P, C, B, Z, I)
    im = Image.fromarray(I[::-1].astype(np.uint8)).resize((W // 2, H // 2), Image.BOX)
    fp = os.path.join(out, "%s_axo.png" % name)
    im.save(fp)
    sheet_box(name, fp, im.size, out)
    print("%s: %s, %d triangles, picture %s, scale at 120 mm wide 1:%.0f, %.0f s" % (name, n_el, len(A), im.size, (W / s) / 0.120, time.time() - t0), flush=True)


def main():
    out = arg("--out", ".")
    os.makedirs(out, exist_ok=True)
    rows, S, C = [], {}, {}
    for fp in sorted(glob.glob(os.path.join(arg("--shapes"), "shapes_*.pkl.gz"))):
        d = pickle.load(gzip.open(fp, "rb"))
        rows += d["rows"]
        S, C = d["surface"], d["centres"]
    L = json.load(open(os.path.join(HERE, "..", "Data", "section_lines.json"), encoding="utf-8"))
    for n in (arg("--only").split(",") if "--only" in sys.argv else sorted(C)):
        c = C[n]
        a, b = L["lines"][n + "-A"][:2]
        u = np.array([b[0] - a[0], b[1] - a[1]], float)
        u /= np.linalg.norm(u)
        if float(arg("--turn", 0)):
            u = -u
        node(n, rows, S, c, u, out)


if __name__ == "__main__":
    main()
