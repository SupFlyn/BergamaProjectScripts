# -*- coding: utf-8 -*-
"""Personal boards (Set C): exploded STRUCTURE + MATERIAL axonometry per building, v1 (13 Dec 2026).

Aras 13 Dec 14:44 UTC: "you can do these type of exploded for structure and material" (4 refs: layers lifted apart,
dotted drop lines, side labels with material names).
READ-ONLY: reads slabs, walls, curtain walls, columns, beams, roofs of the open Archicad project (Tapir), with each
element's own building material / composite NAME (nothing invented), and draws one exploded axo per building
(PyMuPDF, vector). Nothing in the pln changes.
Layers bottom -> top: 1 ground slab | 2 columns + beams | 3 walls + glazing | 4 upper slabs | 5 roof.
Writes  Downloads\\Bergama\\input\\personal_boards\\<who>\\structure.pdf + .png  and points the board's
        "STRUCTURE + MATERIAL" box (<who>_board_boxes.json) at it; then run the compose step again.
Run:    py -3 bergama_personal_exploded_v1.py --who n6 --port 19727
        py -3 bergama_personal_exploded_v1.py --who hub --port 19730
"""
import json, math, os, sys, urllib.request

try:
    import pymupdf as fitz
except ImportError:
    import fitz

VERSION = "v1.4"
ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
MM = 72.0 / 25.4
WHO = sys.argv[sys.argv.index("--who") + 1].lower() if "--who" in sys.argv else "n6"
if "--port" not in sys.argv:     # v1.4a: never a default port (19723 = Begum SON on the laptop, never touched)
    raise SystemExit("STOP: give --port of the building's Archicad. Nothing sent.")
PORT = int(sys.argv[sys.argv.index("--port") + 1])
URL = "http://127.0.0.1:%d" % PORT
GAP = 7.0              # m added between lifted layers (drawing choice)
LAYERS = [("ground slab", "BFBAB2"), ("columns + beams", "4D4D4D"), ("walls + glazing", "FAF9F7"),
          ("upper slabs", "F5F1EB"), ("roof", "A6A69D")]                   # palette roles (Aras 13 Dec)
GLASS = "D2C4B5"
TITLE = "c8a7a1"
LINE = "4D4D4D"
LOG = []


def log(s):
    LOG.append(s)
    try:
        print(s)
    except Exception:
        print(s.encode("ascii", "replace").decode())


def t(name, params=None, timeout=900.0):
    p = {"addOnCommandId": {"commandNamespace": "TapirCommand", "commandName": name}}
    if params is not None:
        p["addOnCommandParameters"] = params
    req = urllib.request.Request(URL, json.dumps({"command": "API.ExecuteAddOnCommand", "parameters": p}).encode("utf-8"),
                                 {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as f:
        r = json.loads(f.read().decode("utf-8"))
    if not r.get("succeeded"):
        raise RuntimeError("%s failed: %s" % (name, json.dumps(r.get("error"))[:300]))
    rr = (r.get("result") or {}).get("addOnCommandResponse") or {}
    if isinstance(rr, dict) and rr.get("error"):
        raise RuntimeError("Tapir %s: %s" % (name, json.dumps(rr["error"])[:300]))
    return rr


def els(ty):
    try:
        return t("GetElementsByType", {"elementType": ty}).get("elements") or []
    except Exception as ex:
        log("FLAG %s: %s" % (ty, str(ex)[:160]))
        return []


def chunked(cmd, e_, key):
    out = []
    for i in range(0, len(e_), 200):
        part = e_[i:i + 200]
        try:
            out += t(cmd, {"elements": part}).get(key) or []
        except Exception as ex:
            log("FLAG %s: %s" % (cmd, str(ex)[:160]))
            out += [{}] * len(part)
    return out


def names(ty):
    try:
        return dict(((a.get("attributeId") or {}).get("guid"), a.get("name")) for a in
                    t("GetAttributesByType", {"attributeType": ty}).get("attributes") or [])
    except Exception as ex:
        log("FLAG names %s: %s" % (ty, str(ex)[:160]))
        return {}


def find_mat(d, bm, cp):
    """first building material / composite named anywhere in the element's details"""
    if isinstance(d, dict):
        for k, tab in (("compositeId", cp), ("buildingMaterialId", bm)):
            g = (d.get(k) or {}).get("guid") if isinstance(d.get(k), dict) else None
            if g and tab.get(g):
                return tab[g]
        for v in d.values():
            r = find_mat(v, bm, cp)
            if r:
                return r
    elif isinstance(d, list):
        for v in d:
            r = find_mat(v, bm, cp)
            if r:
                return r
    return None


def pts(poly):
    return [(float(p["x"]), float(p["y"])) for p in poly or [] if isinstance(p, dict) and "x" in p]


def read():
    try:                                                   # v1.2: elements are listed from the floor plan only
        t("ChangeWindow", {"windowType": "FloorPlan", "storyIndex": 0})
    except Exception as ex:
        log("FLAG ChangeWindow FloorPlan: %s" % str(ex)[:120])
    bm, cp = names("BuildingMaterial"), names("Composite")
    zc = []
    for d in chunked("GetDetailsOfElements", els("Zone"), "detailsOfElements"):
        p = pts(((d or {}).get("details") or {}).get("polygonOutline"))
        if p:
            zc.append((sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p)))
    items = []
    for ty in ("Slab", "Wall", "CurtainWall", "Column", "Beam", "Roof"):
        e_ = els(ty)
        if not e_:
            continue
        det = chunked("GetDetailsOfElements", e_, "detailsOfElements")
        bb = chunked("Get3DBoundingBoxes", e_, "boundingBoxes3D")
        for d, b in zip(det, bb):
            b = (b or {}).get("boundingBox3D") or b or {}
            if "xMin" not in b:
                continue
            dd = (d or {}).get("details") or {}
            items.append({"type": ty, "d": dd, "b": b, "mat": find_mat(dd, bm, cp) or ty.lower()})
    log("read: %s" % ", ".join("%s %d" % (ty, sum(1 for i in items if i["type"] == ty))
                                for ty in ("Slab", "Wall", "CurtainWall", "Column", "Beam", "Roof")))
    return items, zc


def bodies(items, zc):
    """elements grouped by plan proximity (30 m); a building must hold a zone (stray groups left out)"""
    gs = []
    for it in sorted(items, key=lambda q: q["b"]["xMin"]):
        b = it["b"]
        for g in gs:
            if b["xMin"] <= g["x1"] + 30 and b["xMax"] >= g["x0"] - 30 and b["yMin"] <= g["y1"] + 30 and b["yMax"] >= g["y0"] - 30:
                g.update(x0=min(g["x0"], b["xMin"]), x1=max(g["x1"], b["xMax"]), y0=min(g["y0"], b["yMin"]), y1=max(g["y1"], b["yMax"]))
                g["it"].append(it)
                break
        else:
            gs.append({"x0": b["xMin"], "x1": b["xMax"], "y0": b["yMin"], "y1": b["yMax"], "it": [it]})
    ok = [g for g in gs if any(g["x0"] <= x <= g["x1"] and g["y0"] <= y <= g["y1"] for x, y in zc)]
    for g in gs:
        if g not in ok:
            log("FLAG group without zones left out: x %.0f..%.0f y %.0f..%.0f (%d elements)" % (g["x0"], g["x1"], g["y0"], g["y1"], len(g["it"])))
    ok.sort(key=lambda g: -(g["x1"] - g["x0"]) * (g["y1"] - g["y0"]))
    return ok


def layer_of(it, zg):
    ty = it["type"]
    if ty == "Slab":
        return 0 if it["b"]["zMax"] <= zg + 1.0 else 3
    if ty in ("Column", "Beam"):
        return 1
    if ty in ("Wall", "CurtainWall"):
        return 2
    return 4


def roof_pts(it):
    """plane roof: outline with z from its pivot line + angle (sign chosen to match the 3D box); else flat at the top"""
    d, b = it["d"], it["b"]
    p = pts(d.get("polygonOutline"))
    if not p:
        return [(b["xMin"], b["yMin"], b["zMax"]), (b["xMax"], b["yMin"], b["zMax"]), (b["xMax"], b["yMax"], b["zMax"]), (b["xMin"], b["yMax"], b["zMax"])]
    pl, ang = d.get("pivotLine"), d.get("angle")
    if not pl or ang is None:
        return [(x, y, b["zMax"]) for x, y in p]
    (ax, ay), (bx_, by_) = (pl["begin"]["x"], pl["begin"]["y"]), (pl["end"]["x"], pl["end"]["y"])
    L = math.hypot(bx_ - ax, by_ - ay) or 1.0
    z0 = float(d.get("zCoordinate", b["zMin"]))
    best = None
    for sg in (1, -1):
        zz = [z0 + sg * ((bx_ - ax) * (y - ay) - (by_ - ay) * (x - ax)) / L * math.tan(ang) for x, y in p]
        err = abs(max(zz) - b["zMax"]) + abs(min(zz) - b["zMin"])
        if best is None or err < best[0]:
            best = (err, zz)
    return [(x, y, z) for (x, y), z in zip(p, best[1])]


def shapes(it):
    """list of (kind, [(x, y, z)...]) in model m"""
    d, b, ty = it["d"], it["b"], it["type"]
    if ty == "Slab":
        p = pts(d.get("polygonOutline"))
        return [("poly", [(x, y, b["zMax"]) for x, y in p])] if p else []
    if ty == "Roof":
        return [("poly", roof_pts(it))]
    if ty == "Wall" and d.get("begCoordinate"):
        (x0, y0), (x1, y1) = (d["begCoordinate"]["x"], d["begCoordinate"]["y"]), (d["endCoordinate"]["x"], d["endCoordinate"]["y"])
        return [("poly", [(x0, y0, b["zMin"]), (x1, y1, b["zMin"]), (x1, y1, b["zMax"]), (x0, y0, b["zMax"])])]
    if ty == "CurtainWall" or ty == "Wall":
        xa, xb = (b["xMin"], b["xMax"]) if b["xMax"] - b["xMin"] >= b["yMax"] - b["yMin"] else ((b["xMin"] + b["xMax"]) / 2,) * 2
        ya, yb = ((b["yMin"] + b["yMax"]) / 2,) * 2 if b["xMax"] - b["xMin"] >= b["yMax"] - b["yMin"] else (b["yMin"], b["yMax"])
        return [("poly", [(xa, ya, b["zMin"]), (xb, yb, b["zMin"]), (xb, yb, b["zMax"]), (xa, ya, b["zMax"])])]
    if ty == "Column":
        o = d.get("origin") or {}
        h = max(b["zMax"] - b["zMin"], float(d.get("height") or 0.0))   # v1.4: hub columns came out as dashes
        z1 = b["zMin"] + h
        ox, oy = float(o.get("x", (b["xMin"] + b["xMax"]) / 2)), float(o.get("y", (b["yMin"] + b["yMax"]) / 2))
        if d.get("isSlanted"):                      # top = the 3D box corner farthest from the foot
            tx, ty_ = max(((cx, cy) for cx in (b["xMin"], b["xMax"]) for cy in (b["yMin"], b["yMax"])),
                          key=lambda c: (c[0] - ox) ** 2 + (c[1] - oy) ** 2)
        else:
            tx, ty_ = ox, oy
        return [("line", [(ox, oy, b["zMin"]), (tx, ty_, z1)])]
    if ty == "Beam" and d.get("begCoordinate"):
        z = b["zMax"]
        return [("line", [(d["begCoordinate"]["x"], d["begCoordinate"]["y"], z), (d["endCoordinate"]["x"], d["endCoordinate"]["y"], z)])]
    return []


def iso(x, y, z):
    """isometric seen from the south-west"""
    c, s = math.cos(math.radians(30)), math.sin(math.radians(30))
    return ((x - y) * c, -(x + y) * s - z)


def hatch(pg, Ps, step=1.1 * MM, ang=60.0):
    """v1.4: thin parallel lines clipped to a closed screen polygon (scanline), for roofs"""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    R = [(p.x * ca + p.y * sa, -p.x * sa + p.y * ca) for p in Ps]
    v0, v1 = min(r[1] for r in R), max(r[1] for r in R)
    v = v0 + step / 2
    n = len(R)
    while v < v1:
        xs = []
        for i in range(n):
            (ua, va), (ub, vb) = R[i], R[(i + 1) % n]
            if (va <= v < vb) or (vb <= v < va):
                xs.append(ua + (v - va) * (ub - ua) / (vb - va))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            p0 = fitz.Point(xs[k] * ca - v * sa, xs[k] * sa + v * ca)
            p1 = fitz.Point(xs[k + 1] * ca - v * sa, xs[k + 1] * sa + v * ca)
            pg.draw_line(p0, p1, color=(0.35, 0.35, 0.35), width=0.15)
        v += step


def rgb(h):
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def corners(g, its):
    """v1.3: the footprint's real outer corners = extreme points of the slab outlines (else the 3D box corners)"""
    P = [(x, y) for it in its if it["type"] == "Slab" for x, y in pts(it["d"].get("polygonOutline"))]
    if len(P) < 3:
        return [(g["x0"], g["y0"]), (g["x1"], g["y0"]), (g["x0"], g["y1"]), (g["x1"], g["y1"])]
    out = []
    for f in (lambda q: q[0] + q[1], lambda q: q[0] - q[1], lambda q: -q[0] + q[1], lambda q: -q[0] - q[1]):
        c = max(P, key=f)
        if all(math.hypot(c[0] - o[0], c[1] - o[1]) > 2.0 for o in out):   # v1.4: no doubled drop lines
            out.append(c)
    return out


def prep(g):
    """one building: lifted layers -> geometry in iso (model m, not scaled)"""
    zg = min(it["b"]["zMin"] for it in g["it"])
    lay = [[] for _ in LAYERS]
    for it in g["it"]:
        li = layer_of(it, zg)
        b = it["b"]
        if it["type"] == "Slab" and (b["xMax"] - b["xMin"]) * (b["yMax"] - b["yMin"]) < 2.0:
            continue                                       # v1.3: slab bits under 2 m2 left out
        lay[li].append(it)
    gap = max(GAP, 0.3 * ((g["x1"] - g["x0"]) + (g["y1"] - g["y0"])))
    geo, base, lift = [], {}, 0.0
    ground = [it for it in lay[0]]
    for li, its in enumerate(lay):
        if not its:
            continue
        zmin = min(it["b"]["zMin"] for it in its)
        dz = lift - (zmin - zg) if li else 0.0
        if li == 1:                                        # v1.3: columns stand on a thin outline of the ground slab
            for it in ground:
                for kind, P in shapes(it):
                    geo.append((li, "base", [iso(x, y, zmin + dz) for x, y, z in P], False, 1e9))
            ztop = max(it["b"]["zMax"] for it in its) + dz   # v1.4: ...and carry a thin outline of the deck they hold
            for it in (lay[3] or lay[4]):
                for kind, P in shapes(it):
                    geo.append((li, "base", [iso(x, y, ztop) for x, y, z in P], False, 1e9))
            hs = sorted(it["b"]["zMax"] - it["b"]["zMin"] for it in its if it["type"] == "Column")
            if hs:
                log("columns: %d, height median %.2f m (min %.2f, max %.2f)" % (len(hs), hs[len(hs) // 2], hs[0], hs[-1]))
        if li == 0:                                        # v1.4: cut plan = ground-floor wall lines on the ground slab
            gz = max(it["b"]["zMax"] for it in its)
            for it in g["it"]:
                if it["type"] in ("Wall", "CurtainWall") and it["b"]["zMin"] <= zg + 1.0:
                    for kind, P in shapes(it):
                        if len(P) >= 2:
                            geo.append((0, "cut", [iso(x, y, gz) for x, y, z in P[:2]], False, -1e9))
        for it in its:
            for kind, P in shapes(it):
                glass = it["type"] == "CurtainWall"
                if it["type"] in ("Wall", "CurtainWall") and kind == "poly" and len(P) == 4:
                    (x0, y0, za), (x1, y1, _), (_, _, zb), _ = P      # v1.4: walls in <= 1.5 m pieces = better hidden lines
                    n = max(1, int(math.ceil(math.hypot(x1 - x0, y1 - y0) / 1.5)))
                    for k in range(n):
                        u0, u1 = k / n, (k + 1) / n
                        a = (x0 + (x1 - x0) * u0, y0 + (y1 - y0) * u0)
                        c = (x0 + (x1 - x0) * u1, y0 + (y1 - y0) * u1)
                        Q = [(a[0], a[1], za), (c[0], c[1], za), (c[0], c[1], zb), (a[0], a[1], zb)]
                        geo.append((li, "wseg%d%d" % (k == 0, k == n - 1), [iso(x, y, z + dz) for x, y, z in Q], glass,
                                    (a[0] + a[1] + c[0] + c[1]) / 2))
                    continue
                dep = sum(x + y for x, y, z in P) / len(P) if P else 0.0
                geo.append((li, kind, [iso(x, y, z + dz) for x, y, z in P], glass, dep))
        base[li] = (dz, zmin, max(it["b"]["zMax"] for it in its))
        lift = max(it["b"]["zMax"] for it in its) + dz - zg + gap
    gtop = max([it["b"]["zMax"] for it in lay[0]] or [zg])
    return {"g": g, "zg": gtop, "lay": lay, "geo": geo, "base": base, "top": lift - gap - (gtop - zg),
            "cor": corners(g, lay[0] or lay[3])}          # v1.4: drop lines from the ground slab itself


def draw(bodies_, out_pdf):
    H = 180.0                                              # mm high; width follows the drawing (v1.3: no empty paper)
    LW, PAD = 62.0, 6.0
    ps = [q for q in (prep(g) for g in bodies_) if q["geo"]]
    if not ps:
        log("FLAG nothing to draw")
        return
    ext = []
    for q in ps:
        xs = [p[0] for e in q["geo"] for p in e[2]]
        ys = [p[1] for e in q["geo"] for p in e[2]]
        ext.append((min(xs), max(xs), min(ys), max(ys)))
    sc = min((H - 20) / ((e[3] - e[2]) or 1) for e in ext)
    W = PAD + sum((e[1] - e[0]) * sc + PAD for e in ext) + LW
    doc = fitz.open()
    pg = doc.new_page(width=W * MM, height=H * MM)
    x_at = PAD
    for bi, (q, e) in enumerate(zip(ps, ext)):
        g, zg, lay, base = q["g"], q["zg"], q["lay"], q["base"]
        ox, oy = x_at - e[0] * sc, 12 - e[2] * sc
        x_at += (e[1] - e[0]) * sc + PAD

        def P(p):
            return fitz.Point((ox + p[0] * sc) * MM, (oy + p[1] * sc) * MM)
        for cx, cy in q["cor"]:                             # dashed drop lines from the real footprint corners
            pg.draw_line(P(iso(cx, cy, zg)), P(iso(cx, cy, zg + q["top"])), color=(0, 0, 0), width=0.25, dashes="[2 1.5] 0")
        for li, kind, pp, glass, dep in sorted(q["geo"], key=lambda r: (r[0], -r[4])):
            if len(pp) < 2:
                continue
            if kind == "line":
                pg.draw_line(P(pp[0]), P(pp[1]), color=(0, 0, 0), width=0.9)
            elif kind == "cut":
                pg.draw_line(P(pp[0]), P(pp[1]), color=(0, 0, 0), width=0.7)
            elif kind.startswith("wseg"):
                Q = [P(p) for p in pp]
                pg.draw_polyline(Q + [Q[0]], color=None, fill=(0.93, 0.94, 0.95) if glass else (1, 1, 1), closePath=True)
                pg.draw_line(Q[0], Q[1], color=(0, 0, 0), width=0.25)
                pg.draw_line(Q[3], Q[2], color=(0, 0, 0), width=0.25)
                if kind[4] == "1":
                    pg.draw_line(Q[0], Q[3], color=(0, 0, 0), width=0.25)
                if kind[5] == "1":
                    pg.draw_line(Q[1], Q[2], color=(0, 0, 0), width=0.25)
            elif kind == "base":
                pg.draw_polyline([P(p) for p in pp] + [P(pp[0])], color=(0.55, 0.55, 0.55), width=0.2, dashes="[1 1] 0")
            else:
                pg.draw_polyline([P(p) for p in pp] + [P(pp[0])], color=(0, 0, 0), fill=(0.93, 0.94, 0.95) if glass else (1, 1, 1),
                                 width=0.35 if li in (0, 3, 4) else 0.25, closePath=True)
                if li == 4 and len(pp) >= 3:
                    hatch(pg, [P(p) for p in pp])
                    pg.draw_polyline([P(p) for p in pp] + [P(pp[0])], color=(0, 0, 0), width=0.35, closePath=True)
        last = bi == len(ps) - 1
        lx = W - LW + 4
        prev = -99
        for li, its in enumerate(lay):
            if not its or li not in base:
                continue
            cnt = {}
            for it in its:
                cnt[it["mat"]] = cnt.get(it["mat"], 0) + 1
            mats = sorted(cnt, key=lambda k: -cnt[k])[:3]
            zmid = (base[li][1] + base[li][2]) / 2 + base[li][0]
            cx, cy = max(q["cor"], key=lambda c: c[0] - c[1])          # the corner nearest the label side
            ax_, ay_ = iso(cx, cy, zmid)
            log("body %d %s: %s" % (bi + 1, LAYERS[li][0], "; ".join("%s x%d" % (m, cnt[m]) for m in mats)))
            if not last:
                continue
            yy = max(8, min(H - 12, oy + ay_ * sc))
            p0 = fitz.Point((ox + ax_ * sc) * MM, (oy + ay_ * sc) * MM)
            pg.draw_circle(p0, 0.6 * MM, color=(0, 0, 0), fill=(0, 0, 0))
            pg.draw_line(p0, fitz.Point((lx - 2) * MM, yy * MM), color=(0, 0, 0), width=0.25, dashes="[1.5 1] 0")
            pg.insert_text(fitz.Point(lx * MM, yy * MM), LAYERS[li][0].upper(), fontsize=6.5, fontname="hebo", color=(0, 0, 0))
            for k_, m_ in enumerate(mats):
                pg.insert_text(fitz.Point(lx * MM, (yy + 3.2 + 2.6 * k_) * MM), m_, fontsize=5.2, fontname="helv", color=(0.3, 0.3, 0.3))
    doc.save(out_pdf)
    pg.get_pixmap(dpi=200).save(os.path.splitext(out_pdf)[0] + ".png")
    doc.close()


def main():
    log("exploded structure axo %s, who %s, port %d" % (VERSION, WHO, PORT))
    items, zc = read()
    bs = bodies(items, zc)
    log("buildings: %d" % len(bs))
    idir = os.path.join(ROOT, "input", "personal_boards", WHO)
    os.makedirs(idir, exist_ok=True)
    out = os.path.join(idir, "structure.pdf")
    draw(bs[:2], out)
    log("written %s (+ .png)" % out)
    bf = os.path.join(ROOT, *(("Assets",) if os.path.isdir(os.path.join(ROOT, "Assets", "output", "personal_boards")) else ()), "output", "personal_boards", WHO, "%s_board_boxes.json" % WHO)
    if os.path.isfile(bf):
        bj = json.load(open(bf, encoding="utf-8"))
        hit = 0
        for b in bj.get("boxes", []):
            if "STRUCTURE" in (b.get("label") or "").upper():
                b["path"] = os.path.splitext(out)[0] + ".png"
                hit += 1
        json.dump(bj, open(bf, "w", encoding="utf-8"), indent=1)
        log("board box pointed at it: %d (now run: py -3 bergama_personal_board_compose_v1.py --who %s)" % (hit, WHO))
    else:
        log("FLAG %s not found: board box not set" % bf)
    open(os.path.join(ROOT, *(("Assets",) if os.path.isdir(os.path.join(ROOT, "Assets", "output", "personal_boards")) else ()), "output", "personal_boards", WHO, "exploded_log.txt"), "w", encoding="utf-8").write("\n".join(LOG))


if __name__ == "__main__":
    main()
