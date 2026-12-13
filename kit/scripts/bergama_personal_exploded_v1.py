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

VERSION = "v1.2"
ROOT = os.path.join(os.path.expanduser("~"), "Downloads", "Bergama")
MM = 72.0 / 25.4
WHO = sys.argv[sys.argv.index("--who") + 1].lower() if "--who" in sys.argv else "n6"
PORT = int(sys.argv[sys.argv.index("--port") + 1]) if "--port" in sys.argv else 19723
URL = "http://127.0.0.1:%d" % PORT
GAP = 7.0              # m added between lifted layers (drawing choice)
LAYERS = [("ground slab", "D1CAB0"), ("columns + beams", "53464F"), ("walls + glazing", "E3E1D5"),
          ("upper slabs", "C3AC76"), ("roof", "979B7A")]                   # palette roles (Aras 13 Dec)
GLASS = "AFC0CA"
TITLE = "7F484D"
LINE = "53464F"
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
        ox, oy = float(o.get("x", (b["xMin"] + b["xMax"]) / 2)), float(o.get("y", (b["yMin"] + b["yMax"]) / 2))
        if d.get("isSlanted"):                      # top = the 3D box corner farthest from the foot
            tx, ty_ = max(((cx, cy) for cx in (b["xMin"], b["xMax"]) for cy in (b["yMin"], b["yMax"])),
                          key=lambda c: (c[0] - ox) ** 2 + (c[1] - oy) ** 2)
        else:
            tx, ty_ = ox, oy
        return [("line", [(ox, oy, b["zMin"]), (tx, ty_, b["zMax"])])]
    if ty == "Beam" and d.get("begCoordinate"):
        z = b["zMax"]
        return [("line", [(d["begCoordinate"]["x"], d["begCoordinate"]["y"], z), (d["endCoordinate"]["x"], d["endCoordinate"]["y"], z)])]
    return []


def iso(x, y, z):
    """isometric seen from the south-west"""
    c, s = math.cos(math.radians(30)), math.sin(math.radians(30))
    return ((x - y) * c, -(x + y) * s - z)


def rgb(h):
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def draw(bodies_, out_pdf):
    W, H = 261.0, 180.0                                    # mm, like the other diagrams
    doc = fitz.open()
    pg = doc.new_page(width=W * MM, height=H * MM)
    n = len(bodies_)
    LW = 92.0                                              # v1.2: right 92 mm = labels
    colw = (W - LW) / max(n, 1)
    for bi, g in enumerate(bodies_):
        zg = min(it["b"]["zMin"] for it in g["it"])
        lay = [[] for _ in LAYERS]
        for it in g["it"]:
            lay[layer_of(it, zg)].append(it)
        geo = []                                           # (layer, kind, pts2d, colour, glass)
        gap = max(GAP, 0.3 * ((g["x1"] - g["x0"]) + (g["y1"] - g["y0"])))   # v1.2: layers clear of each other in the iso
        lift = 0.0
        base = {}
        for li, its in enumerate(lay):
            if not its:
                continue
            zmin = min(it["b"]["zMin"] for it in its)
            dz = lift - (zmin - zg) if li else 0.0
            for it in its:
                for kind, P in shapes(it):
                    dep = sum(x + y for x, y, z in P) / len(P) if P else 0.0          # far (big x + y) drawn first
                    geo.append((li, kind, [iso(x, y, z + dz) for x, y, z in P], it["type"] == "CurtainWall", dep))
            top = max(it["b"]["zMax"] for it in its) + dz
            base[li] = (dz, zmin, max(it["b"]["zMax"] for it in its))
            lift = top - zg + gap
        if not geo:
            continue
        xs = [p[0] for q in geo for p in q[2]]
        ys = [p[1] for q in geo for p in q[2]]
        sc = min((colw - 8) / ((max(xs) - min(xs)) or 1), (H - 20) / ((max(ys) - min(ys)) or 1))
        ox, oy = bi * colw + 4 - min(xs) * sc, 12 - min(ys) * sc

        def P(p):
            return fitz.Point((ox + p[0] * sc) * MM, (oy + p[1] * sc) * MM)
        # dotted drop lines from the body's 4 plan corners through all layers
        for cx, cy in ((g["x0"], g["y0"]), (g["x1"], g["y0"]), (g["x0"], g["y1"]), (g["x1"], g["y1"])):
            a, b2 = iso(cx, cy, zg), iso(cx, cy, zg + lift - gap)
            pg.draw_line(P(a), P(b2), color=(0, 0, 0), width=0.25, dashes="[2 1.5] 0")
        # v1.1 (Aras 14:46 refs): black line drawing on white, opaque white faces drawn far -> near (hidden lines gone),
        # glass a light grey, layer outlines a little heavier
        for li, kind, pp, glass, dep in sorted(geo, key=lambda q: (q[0], -q[4])):
            if len(pp) < 2:
                continue
            if kind == "line":
                pg.draw_line(P(pp[0]), P(pp[1]), color=(0, 0, 0), width=0.6)
            else:
                pg.draw_polyline([P(p) for p in pp] + [P(pp[0])], color=(0, 0, 0), fill=(0.93, 0.94, 0.95) if glass else (1, 1, 1),
                                 width=0.35 if li in (0, 3, 4) else 0.25, closePath=True)
        # labels: layer name + the model's own material names (most used first)
        for li, its in enumerate(lay):
            if not its or li not in base:
                continue
            cnt = {}
            for it in its:
                cnt[it["mat"]] = cnt.get(it["mat"], 0) + 1
            mats = sorted(cnt, key=lambda k: -cnt[k])[:3]
            zmid = (base[li][1] + base[li][2]) / 2 + base[li][0]          # v1.2: leader at the layer's middle height
            ax_, ay_ = iso(g["x1"], g["y0"], zmid)
            yy = max(8, min(H - 10, oy + ay_ * sc))
            if bi == n - 1:                                # leader: dashed line + dot from the layer's right corner to the label
                p0 = fitz.Point((ox + ax_ * sc) * MM, (oy + ay_ * sc) * MM)
                pg.draw_circle(p0, 0.6 * MM, color=(0, 0, 0), fill=(0, 0, 0))
                lx = W - LW + 4
                pg.draw_line(p0, fitz.Point((lx - 2) * MM, yy * MM), color=(0, 0, 0), width=0.25, dashes="[1.5 1] 0")
                pg.insert_text(fitz.Point(lx * MM, yy * MM), LAYERS[li][0].upper(), fontsize=6.5, fontname="hebo", color=(0, 0, 0))
                for k_, m_ in enumerate(mats[:3]):         # one material per line, never cut
                    pg.insert_text(fitz.Point(lx * MM, (yy + 3.2 + 2.6 * k_) * MM), m_, fontsize=5.2, fontname="helv", color=(0.3, 0.3, 0.3))
            log("body %d %s: %s" % (bi + 1, LAYERS[li][0], "; ".join("%s x%d" % (m, cnt[m]) for m in mats)))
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
    bf = os.path.join(ROOT, "output", "personal_boards", WHO, "%s_board_boxes.json" % WHO)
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
    open(os.path.join(ROOT, "output", "personal_boards", WHO, "exploded_log.txt"), "w", encoding="utf-8").write("\n".join(LOG))


if __name__ == "__main__":
    main()
