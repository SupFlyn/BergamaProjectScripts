# -*- coding: utf-8 -*-
"""bergama_node_blocks_v1.py (24 Dec 2026): the six place blocks N1 to N6 of the concept sheet A0-2, cut out of the MASTERPLAN and the survey.
It replaces the blocks "The six nodes" of Panel III (sheet 2, Grasshopper page_spine v2.54): same idea, now with the present masterplan and
buildings and in the board pens. Runs without Archicad and Rhino, so a new masterplan only needs one new run.
  python bergama_node_blocks_v1.py --svg <recoloured masterplan.svg> --survey Bergama_Altlik.3dm --basemap basemap_layers.json --models DIR --out DIR [--only N1,N4] [--png]
--models holds hub.glb, begum.glb, n6.glb (render models of the three buildings).
What is what: ground = the survey's levelled points; stream, lawns, paths, decks, canopies, trees = shapes of the masterplan; houses = the existing
buildings drawn in the masterplan, 3 m a storey (storeys = numbers written in the survey, one where there is none); new buildings = their models. Heights without a source are drawing choices and are logged.
Works when every place writes its PDF (125.2 x 111 mm, the box without its title) and the log has no FLAG. Needs numpy, scipy, shapely, trimesh, rhino3dm, numba, pymupdf."""
import io, json, math, os, sys
import numpy as np
import trimesh
from lxml import etree
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.interpolate import LinearNDInterpolator
from scipy.spatial import cKDTree
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

import bergama_node_axo_v1 as N
import bergama_section_zones_v1 as Z

arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
SIZE, GRID, FINE, PX, DEPTH = float(arg("--size", 170)), 0.5, 0.1, 2200, 4.0           # block side m, ground mesh m, colour raster m, picture px, m of ground under the lowest point
STOREY, WATER, CANOPY = 3.0, 0.25, 4.2                               # m: storey of a house, water over the bed, underside of a canopy (drawing choices)
FILL = dict(N.FILL)
EXU, EYU = Z.M[:, 0] / np.hypot(*Z.M[:, 0]), Z.M[:, 1] / np.hypot(*Z.M[:, 1])          # masterplan right, masterplan down; the viewer stands beyond the lower right corner
# centre of the block (masterplan units), names at things (words, masterplan units, metres over the ground)
NODES = {"N1": ((480, 590), [("Connection Hub", (470, 473), 12)]),
         "N2": ((1190, 745), [("Ulu Cami", (1173, 706), 12), ("Ulucami bridge", (1219, 785), 3)]),
         "N3": ((1540, 680), []),
         "N4": ((2330, 690), [("Red Hall", (2210, 645), 20)]),
         "N5": ((3650, 870), [("Community Production Center", (3659, 833), 9)]),
         "N6": ((4880, 420), [("Research + Education Centre", (4890, 359), 12)])}
# file, place on the site (MB_TABLE of the site model script), turn, offset of the render model (as in bergama_river_link_v1)
MODEL = {"N1": ("hub", (29695.203, 32668.687), 310.094, (14, 1)), "N5": ("begum", (30523.937, 31516.079), 321.588, (54, -77)), "N6": ("n6", (31029.782, 31148.855), 310.090, (0, 0))}
HIGH = [((2210, 645), 19.5, "Red Hall 19 to 20 m, HS18 / HS20"), ((1174, 707), 10.0, "Ulu Cami walls, no source"), ((1324, 763), 5.0, "Tabaklar bath 5 m, HS15")]      # rest of the monuments: 5 m, no source
LOG = []


def log(s):
    LOG.append(s)
    print(s, flush=True)


S = lambda p: np.asarray(p, float)[..., :2] @ Z.M.T + Z.E0            # masterplan units -> survey m
INV = np.linalg.inv(Z.M)


def survey_points():
    import rhino3dm
    fp = os.path.join(OUT, "ground_points.npy")
    if os.path.exists(fp):
        return np.load(fp), np.load(fp.replace("points", "storeys"))
    m = rhino3dm.File3dm.Read(arg("--survey"))
    lay = {q.Index for q in m.Layers if q.Name == "NOKTA_TAKEOMETRI"}
    P = np.array([(o.Geometry.Location.X, o.Geometry.Location.Y, o.Geometry.Location.Z) for o in m.Objects if o.Attributes.LayerIndex in lay and hasattr(o.Geometry, "Location")])
    P = P[P[:, 2] > 1]
    d, i = cKDTree(P[:, :2]).query(P[:, :2], k=9)
    P = P[np.abs(P[:, 2] - np.median(P[i[:, 1:], 2], 1)) < 2.5]         # single points far off their neighbours are misread levels
    lay = {q.Index for q in m.Layers if q.Name == "YAZI_KAT_ADEDI"}
    F = [(o.Geometry.GetBoundingBox(False).Center, o.Geometry.PlainText.strip()) for o in m.Objects if o.Attributes.LayerIndex in lay and hasattr(o.Geometry, "PlainText")]
    F = np.array([(c.X, c.Y, int(w[0])) for c, w in F if w[:1].isdigit()], float)      # storey numbers written on the houses
    np.save(fp, P)
    np.save(fp.replace("points", "storeys"), F)
    return P, F


class Block:
    """raster of the block: x to the right of the masterplan, y down the masterplan, both in m from the centre"""
    def __init__(s, c):
        s.c = S(c)
        s.n = int(SIZE / FINE)
        g = (np.arange(s.n) + .5) * FINE - SIZE / 2
        s.X, s.Y = np.meshgrid(g, g)
        s.poly = box(-SIZE / 2, -SIZE / 2, SIZE / 2, SIZE / 2)

    def local(s, p):
        q = np.asarray(p, float)[..., :2] - s.c
        return np.stack([q @ EXU, q @ EYU], -1)

    def shapes(s, gs):
        """masterplan shapes -> clipped, in block m"""
        out = []
        for g in gs:
            for q in getattr(g, "geoms", [g]):
                if q.geom_type == "Polygon" and not q.is_empty:
                    q = Polygon(s.local(S(np.array(q.exterior.coords))), [s.local(S(np.array(r.coords))) for r in q.interiors])
                    if q.intersects(s.poly):
                        q = q.buffer(0).intersection(s.poly)
                        out += [v for v in getattr(q, "geoms", [q]) if v.geom_type == "Polygon" and v.area > .05]
        return out

    def mask(s, gs):
        im = Image.new("L", (s.n, s.n))
        for q in gs:
            one = Image.new("L", (s.n, s.n)) if q.interiors else im
            d = ImageDraw.Draw(one)
            d.polygon([tuple(v) for v in (np.array(q.exterior.coords) + SIZE / 2) / FINE], fill=1)
            for r in q.interiors:
                d.polygon([tuple(v) for v in (np.array(r.coords) + SIZE / 2) / FINE], fill=0)
            if one is not im:
                im = Image.fromarray(np.maximum(np.asarray(im), np.asarray(one)))
        return np.asarray(im) > 0

    def units(s, X, Y):
        """block m -> masterplan units"""
        p = s.c + X[..., None] * EXU + Y[..., None] * EYU
        return (p - Z.E0) @ INV.T


def tan(root, layer):
    """the timber pieces of a masterplan picture: (mask, units per px, corner)"""
    out = []
    Image.MAX_IMAGE_PIXELS = None
    for g in root.iter():
        if isinstance(g.tag, str) and g.get("id") == layer:
            for e in g.iter():
                if isinstance(e.tag, str) and etree.QName(e).localname == "image":
                    im = Image.open(io.BytesIO(Z.base64.b64decode(e.get(Z.XL).split(",", 1)[1]))).convert("RGBA")
                    m = Z.matrix(e)
                    d = max(1, int(.3 / (m[0, 0] * float(e.get("width")) / im.width)))
                    im = im.resize((im.width // d, im.height // d), Image.BOX)
                    k = m[0, 0] * float(e.get("width")) / im.width
                    a = np.asarray(im).astype(int)
                    out.append((((a[..., 0] - a[..., 2] > 22) & (a[..., 3] > 128)).astype(np.float32), k, m[:2, 2]))
    return out


def prism(q, z0, z1):
    """closed body over an outline, (n, 3, 3)"""
    try:
        m = trimesh.creation.extrude_polygon(q, max(.05, z1 - z0))
    except Exception:
        return None
    return (m.vertices + (0, 0, z0))[m.faces]


def block(name, L, P, T, out):
    (cu, tags), b = NODES[name], None
    b = Block(cu)
    loc = b.local(P)
    near = (np.abs(loc) < SIZE / 2 + 60).all(1)
    ng = int(SIZE / GRID) + 1
    g = np.linspace(-SIZE / 2, SIZE / 2, ng)
    GX, GY = np.meshgrid(g, g)
    zg = LinearNDInterpolator(loc[near], P[near, 2])(GX, GY)
    if np.isnan(zg).any():
        zg = np.where(np.isnan(zg), P[near, 2][cKDTree(loc[near]).query(np.c_[GX.ravel(), GY.ravel()])[1]].reshape(zg.shape), zg)
    zg = nd.gaussian_filter(zg, 1.5)
    M = {k: b.shapes(v) for k, v in L.items() if k not in ("houses", "monument", "canopy", "ours")}
    # one colour per 10 cm of ground, later ones lie on top
    ras = np.zeros((b.n, b.n, 3), np.uint8) + np.uint8(FILL["land"])
    put = lambda m, k: ras.__setitem__(m, np.uint8(FILL[k]))
    for k, pen in (("road", "road"), ("paving", "paving"), ("lawn", "lawn"), ("park", "land"), ("court", "paving"), ("plots", "tree"), ("bike", "bike")):
        put(b.mask(M[k]), pen)
    wet = b.mask(M["water"])
    put(wet, "water")
    U = b.units(b.X, b.Y)
    for m, k, o in T["tan"]:
        i, j = (U[..., 0] - o[0]) / k, (U[..., 1] - o[1]) / k
        put((i > 0) & (j > 0) & (i < m.shape[1]) & (j < m.shape[0]) & (nd.map_coordinates(m, [j, i], order=1, mode="constant") > .5), "deck")
    put(b.mask(M["steps"]), "deck")
    put(b.mask(M["bridge"]), "existing")
    # the stream: level = lowest ground within 12 m, smoothed, so the bank edge of the masterplan is cut into the ground
    wg = wet[np.clip(((GY + SIZE / 2) / FINE).astype(int), 0, b.n - 1), np.clip(((GX + SIZE / 2) / FINE).astype(int), 0, b.n - 1)]
    bed = nd.gaussian_filter(nd.minimum_filter(zg, int(12 / GRID)), 16) + WATER
    span = b.mask(M["bridge"])[np.clip(((GY + SIZE / 2) / FINE).astype(int), 0, b.n - 1), np.clip(((GX + SIZE / 2) / FINE).astype(int), 0, b.n - 1)]
    at = lambda m: nd.map_coordinates(m, [(GY + SIZE / 2) / FINE, (GX + SIZE / 2) / FINE], order=1, mode="nearest")
    far = (nd.distance_transform_edt(~wet[::2, ::2]) - nd.distance_transform_edt(wet[::2, ::2])).astype(np.float32) * 2 * FINE        # m from the bank line, minus = in the water
    s_ = np.clip(at(np.kron(far, np.ones((2, 2), np.float32))[:b.n, :b.n]) / 1.4 + .5, 0, 1)      # the bank rises over 1.4 m
    dry = np.maximum(zg, bed + .1)
    z = np.minimum(zg, bed) * (1 - s_) + dry * s_
    if span.any():                                                 # a bridge deck runs from bank to bank
        lab, k = nd.label(span)
        for i in range(1, k + 1):
            m = lab == i
            z[m] = max(np.percentile(zg[nd.binary_dilation(m, iterations=6) & ~wg], 60) if (nd.binary_dilation(m, iterations=6) & ~wg).any() else 0, (bed[m] + 1.5).max())
    zat = lambda q: float(nd.map_coordinates(z, [[(q[1] + SIZE / 2) / GRID], [(q[0] + SIZE / 2) / GRID]], order=1, mode="nearest")[0])
    idx = np.arange(ng * ng).reshape(ng, ng)
    V = np.c_[GX.ravel(), GY.ravel(), z.ravel()]
    a_, b_, c_, d_ = idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel()
    ground = V[np.concatenate([np.c_[a_, b_, c_], np.c_[a_, c_, d_]])]
    soup = [(ground, "ground")]
    base = float(z.min()) - DEPTH
    # houses the masterplan keeps, outline and storeys from the survey
    ours = unary_union(b.shapes(L["ours"])).buffer(.5)
    n_h = 0
    mons = [q for q in b.shapes(L["monument"]) if q.area > 40]
    mon = unary_union(mons).buffer(.5)
    FL = b.local(T["storeys"])
    for u in L["houses"]:
        c0 = b.local(S(np.array(u.centroid.coords[0])))
        if np.abs(c0).max() > SIZE / 2 + 30:
            continue
        q = Polygon(b.local(S(np.array(u.exterior.coords)))).buffer(0)
        if q.is_empty or q.area < 6 or not q.intersects(b.poly) or q.intersection(ours).area > .3 * q.area or q.intersection(mon).area > .5 * q.area:
            continue
        near_f = [T["storeys"][i, 2] for i in np.where(np.abs(FL - c0).max(1) < 25)[0] if q.contains(Point(FL[i]))]
        f = float(np.median(near_f)) if near_f else 1.0
        q = q.intersection(b.poly)
        for v in getattr(q, "geoms", [q]):
            if v.geom_type == "Polygon" and v.area > 4:
                e = [zat(p) for p in np.array(v.exterior.coords)]
                t = prism(v, min(e), float(np.mean(e)) + STOREY * max(1, f))
                if t is not None:
                    soup.append((t, "existing"))
                    n_h += 1
    big = []
    for q in sorted(mons, key=lambda v: -v.area):                      # the plan draws outlines twice (line and fill)
        if not any(q.intersection(v).area > .6 * q.area for v in big):
            big.append(q)
    for q in big:
        h = next((h for c, h, w in HIGH if q.buffer(12).contains(Point(*b.local(S(c))))), 5.0)
        e = [zat(p) for p in np.array(q.exterior.coords)]
        t = prism(q, min(e), float(np.mean(e)) + h)
        if t is not None:
            soup.append((t, "cut2"))
    # canopies: the panels of the plan as one thin roof
    for q in b.shapes([unary_union([v.buffer(.3) for v in L["canopy"]]).buffer(-.3)]):
        if q.area > 8:
            top = max(zat(p) for p in np.array(q.exterior.coords)) + CANOPY
            soup.append((prism(q, top, top + .3), "proposed"))
            x0, y0, x1, y1 = q.bounds
            for x in np.arange(x0 + 1.5, x1, 6):
                for y in np.arange(y0 + 1.5, y1, 6):
                    if q.contains(box(x - .3, y - .3, x + .3, y + .3)):
                        soup.append((prism(box(x - .12, y - .12, x + .12, y + .12), zat((x, y)), top), "trunk"))
    # the new building: its own model
    if name in MODEL:
        key, o, rot, off = MODEL[name]
        r = math.radians(rot)
        R2 = np.array([[math.cos(r), -math.sin(r)], [math.sin(r), math.cos(r)]])
        body = []
        for n, part in trimesh.load(os.path.join(arg("--models"), key + ".glb"), process=False).geometry.items():
            if n.startswith(("SITE", "FURN", "OBJECT")):
                continue
            t = np.asarray(part.vertices)[part.faces][:, :, [0, 2, 1]] * (1, -1, 1)
            w = "timber" if "wood" in n.lower() or "timber" in n.lower() or "ah\u015fap" in n.lower() or "ahsap" in n.lower() else "glass" if "glass" in n.lower() or "cam" in n.lower().split("_") else "proposed"
            body.append((np.concatenate([b.local((t[:, :, :2] + off) @ R2.T + o), t[:, :, 2:]], 2), "timber" if w == "timber" else w))
        lo = np.concatenate([q.reshape(-1, 3) for q, _ in body])
        foot = lo[lo[:, 2] < np.percentile(lo[:, 2], 2) + 4]
        z0 = np.median([zat(p) for p in foot[:: max(1, len(foot) // 400), :2]])
        log("%s: model %s stands at %.1f m, ground around it %.1f to %.1f m" % (name, key, z0, *np.percentile([zat(p) for p in foot[:: max(1, len(foot) // 400), :2]], (5, 95))))
        ins = lambda t: t[(np.abs(t[:, :, :2]) < SIZE / 2).all((1, 2))]
        soup += [(ins(q) + (0, 0, z0), k) for q, k in body]
    # trees: crowns of the plan
    al, k, o = T["crowns"]
    q = 4.0
    m = int(SIZE * q)
    gg = (np.arange(m) + .5) / q - SIZE / 2
    XX, YY = np.meshgrid(gg, gg)
    UU = b.units(XX, YY)
    st = nd.map_coordinates(al, [(UU[..., 1] - o[1]) / k, (UU[..., 0] - o[0]) / k], order=1, mode="constant")
    dt = nd.distance_transform_edt(np.pad(nd.gaussian_filter(st.astype(float), 1.6) > Z.CROWN_A, 1))[1:-1, 1:-1]
    lab, c = nd.label((dt == nd.maximum_filter(dt, size=11)) & (dt > 4))
    cr = sorted([(x / q - SIZE / 2, y / q - SIZE / 2, 2 * dt[int(y), int(x)] / q) for y, x in nd.center_of_mass(lab > 0, lab, range(1, c + 1))], key=lambda v: -v[2])
    keep = []
    for v in cr:
        if all(np.hypot(v[0] - w[0], v[1] - w[1]) > .4 * max(v[2], w[2]) for w in keep) and max(abs(v[0]), abs(v[1])) < SIZE / 2 - v[2] / 2:
            keep.append(v)
    under = np.zeros((ng, ng), bool)                                 # no tree inside a new building
    if name in MODEL:
        q_ = np.concatenate([v.reshape(-1, 3) for v, k_ in soup if k_ in ("timber", "proposed", "glass") and len(v) and v is not None])
        ij = ((np.concatenate([q_[:-1, :2] * (1 - s) + q_[1:, :2] * s for s in np.linspace(0, 1, 9)]) + SIZE / 2) / GRID).astype(int).clip(0, ng - 1)
        under[ij[:, 1], ij[:, 0]] = True
    keep = [v for v in keep if not under[int((v[1] + SIZE / 2) / GRID), int((v[0] + SIZE / 2) / GRID)]]
    for x, y, w in keep:
        h = max(3.5, 1.15 * w)
        (vc, fc), (vt, ft) = N.ball(x, y, zat((x, y)), h, w)
        soup += [(np.asarray(vc)[fc], "tree"), (np.asarray(vt)[ft], "trunk")]
    # the two cut sides towards the viewer
    cut = []
    for side in (0, 1):
        line = z[-1, :] if side else z[:, -1]
        wl = (wg & ~span)[-1, :] if side else (wg & ~span)[:, -1]
        for i in range(ng - 1):
            p, r = ((g[i], g[-1]), (g[i + 1], g[-1])) if side else ((g[-1], g[i]), (g[-1], g[i + 1]))
            for lo_, h0, h1 in ((base, line[i], line[i + 1]),):
                w_ = wl[i] and wl[i + 1]
                if w_:
                    cut.append((p, r, h0 - .9, h1 - .9, h0, h1, "water_side"))
                    h0, h1 = h0 - .9, h1 - .9
                cut.append((p, r, base, base, h0, h1, "cut"))
    for p, r, l0, l1, h0, h1, k in cut:
        soup.append((np.array([((*p, l0), (*r, l1), (*r, h1)), ((*p, l0), (*r, h1), (*p, h0))]), k))
    # picture: parallel view from 35.264 degrees over the lower right corner of the masterplan
    v = np.array([1, 1, 0]) / math.sqrt(2)
    e = math.radians(35.264)
    R = np.array([(1 / math.sqrt(2), -1 / math.sqrt(2), 0), (*(-math.sin(e) * v[:2]), math.cos(e)), (*(math.cos(e) * v[:2]), math.sin(e))])      # right, up, to the viewer (x right, y down: mirrored system)
    sun = np.array([-.35, .55, .62])
    sun /= np.linalg.norm(sun)
    A, C = [], []
    for t, k in soup:
        if t is None or not len(t):
            continue
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
        n *= np.sign(n @ R[2] + 1e-9)[:, None]                         # every face seen from its front
        s_ = .64 + .36 * np.clip(n @ sun, 0, 1) / sun[2]
        A.append(t)
        if k == "ground":
            C.append(np.stack([np.full(len(t), 1000.0), np.minimum(s_, 1.0), np.zeros(len(t))], 1))
        elif k in ("cut", "water_side"):
            C.append(np.tile(np.array(FILL[k], float), (len(t), 1)))
        else:
            C.append(np.clip(np.array((90, 90, 88) if k == "cut2" else FILL["timber" if k == "timber" else k], float)[None] * np.minimum(s_, 1.05)[:, None], 0, 255))
    A, C = np.concatenate(A), np.concatenate(C)
    Q = A @ R.T
    lo, hi = Q.reshape(-1, 3).min(0), Q.reshape(-1, 3).max(0)
    sc = 2 * PX / (SIZE * math.sqrt(2) * 1.01)
    W, H = 2 * PX, int((hi[1] - lo[1]) * sc + 40)
    mid = 0.0
    Q = np.stack([(Q[:, :, 0] - mid) * sc + W / 2, (Q[:, :, 1] - lo[1]) * sc + 20, Q[:, :, 2]], 2)
    ZB, I = np.full((H, W), -1e9), np.full((H, W, 3), 255.0)
    N.draw(Q, C, C, ZB, I)
    # ground pixels: back to the block and into the colour raster
    j, i = np.where(I[..., 0] == 1000.0)
    p = np.stack([(i + .5 - W / 2) / sc, (j + .5 - 20) / sc + lo[1], ZB[j, i]], 1) @ R
    sh = I[j, i, 1]
    col = ras[np.clip(((p[:, 1] + SIZE / 2) / FINE).astype(int), 0, b.n - 1), np.clip(((p[:, 0] + SIZE / 2) / FINE).astype(int), 0, b.n - 1)].astype(float)
    # soft shadow of everything that stands on the ground
    I[j, i] = col * sh[:, None]
    s_shadow(A[len(ground):], ground, p, sun, I, j, i)
    im = Image.fromarray(I[::-1].clip(0, 255).astype(np.uint8)).resize((W // 2, H // 2), Image.LANCZOS)
    fp = os.path.join(out, "%s_block.png" % name)
    im.save(fp)
    to = lambda q: (lambda w: ((w[0] * sc + W / 2) / W, 1 - ((w[1] - lo[1]) * sc + 20) / H))(R @ np.array(q))
    marks = []
    for w, c, up in tags:
        x, y = b.local(S(c))
        marks.append((w, to((x, y, zat((x, y)) + up))))
    page(name, fp, im.size, marks, out)
    log("%s: %d houses, %d monuments, %d trees, %d triangles, 1:%.0f on the sheet" % (name, n_h, len(big), len(keep), len(A), SIZE * math.sqrt(2) * 1.01 / .1252))


def s_shadow(T_, ground, p, sun, I, j, i):
    """what stands on the ground darkens it: depth picture seen from the sun, 0.25 m per px"""
    a = np.cross((0, 0, 1), sun)
    a /= np.linalg.norm(a)
    c = np.cross(sun, a)
    R = np.array([a, c, sun])
    q, k = T_ @ R.T, 4.0
    lo = q.reshape(-1, 3).min(0) - 1
    hi = q.reshape(-1, 3).max(0) + 1
    D = np.full((int((hi[1] - lo[1]) * k) + 1, int((hi[0] - lo[0]) * k) + 1), -1e9)
    q = np.stack([(q[:, :, 0] - lo[0]) * k, (q[:, :, 1] - lo[1]) * k, q[:, :, 2]], 2)
    N.draw(q, np.zeros((len(q), 3)), np.zeros((len(q), 3)), D, np.zeros((*D.shape, 3)))
    g = p @ R.T
    x, y = ((g[:, 0] - lo[0]) * k).astype(int), ((g[:, 1] - lo[1]) * k).astype(int)
    ok = (x >= 0) & (y >= 0) & (x < D.shape[1]) & (y < D.shape[0])
    s = np.zeros(len(p), bool)
    s[ok] = D[y[ok], x[ok]] > g[ok, 2] + .35
    I[j[s], i[s]] *= .80


def page(name, fp, px, marks, out, w=125.2, h=111.0):
    """the block with its names, the role of the place under it"""
    from bergama_site_maps_v1 import INK, Sheet, T as TS
    import bergama_site_maps_v1 as S1
    import fitz
    S1.OUT = out
    TX = json.load(open(os.path.join(Z.KDATA, "board_texts_v1.json"), encoding="utf-8"))
    s = Sheet({"N1": "n1_neighbourhoods", "N2": "n2_cultural_heritage", "N3": "n3_bazaar", "N4": "n4_archaeological_site", "N5": "n5_settled_housing", "N6": "n6_industrial_area"}[name], w, h)
    ff = fitz.Font(fontfile=N_FONT)
    size, ls = TS["caption"] / .716 * 72 / 25.4, [""]
    for q in TX["roles"][name].split():
        t = (ls[-1] + " " + q).strip()
        ls[-1:] = [ls[-1], q] if ff.text_length(t, size) > w * 72 / 25.4 else [t]
    top = h - 6.6 * len(ls) - 1
    k = min(w / px[0], (top - 7) / px[1])
    x0, y0 = (w - px[0] * k) / 2, top - px[1] * k
    buf = io.BytesIO()
    Image.open(fp).convert("RGB").save(buf, "JPEG", quality=92, subsampling=0)
    s.pg.insert_image(fitz.Rect(*[v * 72 / 25.4 for v in (x0, y0, x0 + px[0] * k, y0 + px[1] * k)]), stream=buf.getvalue())
    row = y0 - 1.5
    for n, (t, (u, v)) in enumerate(marks):
        x, y = x0 + u * px[0] * k, y0 + v * px[1] * k
        wt = ff.text_length(t, TS["drawing_label"] / .716 * 72 / 25.4) * 25.4 / 72
        left = x < w / 2
        tx = max(0, min(w - wt, x - wt - 6 if left and x > wt + 6 else x + 6 if not left and x + wt + 6 < w else x - wt / 2))
        ty = min(row + 6 * n, y - 6)
        ax = tx + wt if tx + wt < x else tx if tx > x else x
        s.poly([[(ax, ty + 1), (x, y)]], None, INK, .18, close=False)
        s.dot(x, y, .6, None, INK)
        s.text(tx, ty, t, "drawing_label", halo=True)
    for n, l in enumerate(ls):
        s.text(0, top + 6.6 * (n + 1) - 1.2, l, "caption")
    s.save()


N_FONT = next(p for p in (r"C:\Windows\Fonts\arial.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf") if os.path.isfile(p))
OUT = os.path.abspath(arg("--out", "node_blocks"))


def main():
    os.makedirs(OUT, exist_ok=True)
    log("bergama_node_blocks_v1")
    for c, h, w in HIGH:
        log("height: " + w)
    log("height: the other monuments 5 m, canopies %.1f m, trees 1.15 x crown: drawing choices, no source" % CANOPY)
    root = etree.parse(arg("--svg"), etree.XMLParser(huge_tree=True)).getroot()
    sh = lambda l, a=3, t=None: Z.shapes(root, l, a, t)
    drawn = lambda i, f: f not in (None, "none")
    nodes = arg("--only", ",".join(NODES)).split(",")
    parks = [Polygon(p["ring"]) for p in json.load(open(os.path.join(Z.KDATA, "existing_parks_v1.json"), encoding="utf-8"))["parks"]]
    L = {"road": sh("araba_yolu", 20), "paving": sh("hardscape_general_circulation", 4) + sh("tarihi_bina_hardscape", 10), "lawn": Z.lawns(root), "park": parks,
         "court": sh("sport_courts", 150) + sh("oyun_ve_spor_alani", 30) + sh("tea_area", 30) + sh("pazar", 60), "plots": sh("sera", 4), "bike": sh("bisiklet_yolu", 2),
         "water": sh("su_outline", 20), "steps": sh("begum_su_merdiven", 3), "bridge": sh("kopruler", 200), "canopy": sh("kanopi", 4),
         "monument": sh("heritage", 60, drawn) + sh("kizil_avlu", 3000, drawn)[:0], "houses": sh("existing_buildings", 25),
         "ours": sh("_proposed_buildings", 50, lambda i, f: i.startswith("bina") or i in ("nil", "begum", "aras", "n6_roof"))}
    T = {"tan": sum([tan(root, q) for q in ("teraslar", "iskele_kenari", "mediven_areas", "nil")], []), "crowns": Z.crowns_of(root)}
    P, T["storeys"] = survey_points()
    log("survey: %d levelled points, %d storey numbers, masterplan shows %d houses" % (len(P), len(T["storeys"]), len(L["houses"])))
    for n in nodes:
        block(n, L, P, T, OUT)
    log("RESULT ok: %d places" % len(nodes))
    open(os.path.join(OUT, "node_blocks_log.txt"), "w", encoding="utf-8").write("\n".join(LOG))


if __name__ == "__main__":
    main()
