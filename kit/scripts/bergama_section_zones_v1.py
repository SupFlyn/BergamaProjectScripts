# -*- coding: utf-8 -*-
"""Bergama section zones v1 (23 Dec 2026): what each node section crosses, read from the masterplan along the cut line, for
the names, widths and trees of the node sections in any drawing style. Runs outside Archicad (Python 3, numpy, shapely, lxml,
svgpathtools, Pillow, scipy).

For every line of kit/Data/section_lines.json ("lines" + "look"; left end = the left of the published section) or of a
sections_v1_x.json (--cuts, "survey" + "look"):
  zones   the masterplan layer on top at every 0.1 m of the line -> stretches (x0, x1 in m from the left end, kind); pieces
          under MIN_M join the wider neighbour, cycle path and steps excepted
  crowns  every tree crown of the layer "agac" from the line to DEPTH m behind it: x along the line, depth, diameter (m)
Names come from NAMES by kind; a name or a level point changed by hand in kit/Data/section_zones_v1.json is kept (--fresh
forgets them).
  py -3 bergama_section_zones_v1.py --svg <masterplan.svg> [--cuts sections_v1_3.json] [--out section_zones_v1.json] [--only N1-A] [--fresh]
"""
import base64, io, json, os, re, sys

import numpy as np
from lxml import etree
from PIL import Image
from scipy import ndimage as nd
from shapely.geometry import Point, Polygon
from shapely.strtree import STRtree
from svgpathtools import parse_path

arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
KDATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Data")
PLAN = json.load(open(os.path.join(KDATA, "masterplan_place_v1.json"), encoding="utf-8"))
M, E0 = np.array(PLAN["matrix"][:4]).reshape(2, 2), np.array(PLAN["matrix"][4:])      # masterplan units -> survey m
SHIFT = np.array(PLAN["shift"])                                        # for places written down in units of masterplan 123-son
U = 0.45690                                                            # m per masterplan unit
STEP, MIN_M, DEPTH = 0.1, 1.6, 100.0
XL = "{http://www.w3.org/1999/xlink}href"
# kind: (layer id, smallest piece in units2, test on (id, fill)); the first kind that covers the point wins
KINDS = [("building", "_proposed_buildings", 50, lambda i, f: i.startswith("bina") or i in ("nil", "hub_from_archicad", "begum", "aras")),
         ("terrace", "_proposed_buildings", 20, lambda i, f: "teras" in i),
         ("steps", "_proposed_buildings", 5, lambda i, f: "merdiv" in i),
         ("bridge", "kopruler", 10, None), ("steps", "begum_su_merdiven", 3, None), ("heritage", "tarihi", 10, lambda i, f: monument(i, f)),
         ("water", "su_outline", 20, None), ("bike", "bisiklet_yolu", 2, None),
         ("greenhouse", "sera", 4, None), ("court", "sport_courts", 100, None), ("play", "oyun_ve_spor_alani", 30, None),
         ("tea", "tea_area", 30, None), ("market", "pazar", 60, None), ("lawn", None, 2, None), ("road", "araba_yolu", 20, None),
         ("paving", "tarihi_bina_hardscape", 10, None), ("paving", "hardscape_general_circulation", 4, None),
         ("houses", "evler", 8, lambda i, f: "shadow" not in i)]
monument = lambda i, f: (f or "").upper() == "#E4877A"                 # heritage red of the recoloured masterplan, in any part of the layer "tarihi"
NAMES = {"building": "Building", "terrace": "Terrace", "steps": "Steps", "bridge": "Bridge", "heritage": "Heritage", "water": "Selinos",
         "bike": "Cycle path", "greenhouse": "Greenhouse", "court": "Sports court", "play": "Play area", "tea": "Tea garden",
         "market": "Market", "lawn": "Lawn", "road": "Road", "paving": "Paving", "houses": "Existing houses", "town": "Existing town"}


def matrix(e):
    m = np.eye(3)
    for a in reversed([e] + list(e.iterancestors())):
        for n, v in re.findall(r"(\w+)\(([^)]*)\)", a.get("transform") or ""):
            v = [float(q) for q in re.findall(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:e[-+]?\d+)?", v)]
            k = np.eye(3)
            if n == "translate":
                k[:2, 2] = v[0], v[1] if len(v) > 1 else 0
            elif n == "scale":
                k[0, 0], k[1, 1] = v[0], v[-1]
            elif n == "matrix":
                k[:2, :] = [[v[0], v[2], v[4]], [v[1], v[3], v[5]]]
            elif n == "rotate":
                c, s = np.cos(np.radians(v[0])), np.sin(np.radians(v[0]))
                k[:2, :2] = [[c, -s], [s, c]]
                if len(v) == 3:
                    p, q = np.eye(3), np.eye(3)
                    p[:2, 2], q[:2, 2] = v[1:], [-v[1], -v[2]]
                    k = p @ k @ q
            m = m @ k
    return m


def rings(e):
    t, g = etree.QName(e).localname, lambda k: float(e.get(k) or 0)
    if t in ("polygon", "polyline"):
        v = [float(q) for q in re.findall(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:e[-+]?\d+)?", e.get("points"))]
        return [list(zip(v[::2], v[1::2]))]
    if t == "rect":
        x, y, w, h = g("x"), g("y"), g("width"), g("height")
        return [[(x, y), (x + w, y), (x + w, y + h), (x, y + h)]]
    out = []
    if t == "path":
        for sp in parse_path(e.get("d") or "").continuous_subpaths():
            q = []
            for s in sp:
                k = 1 if type(s).__name__ == "Line" else 5
                q += [s.point(i / k) for i in range(k)]
            out.append([(z.real, z.imag) for z in q + [sp[-1].end]])
    return out


def shapes(root, layer, mina, test):
    out = []
    g = next((e for e in root.iter() if isinstance(e.tag, str) and e.get("id") == layer), None)
    if g is None:
        print("FLAG no layer", layer)
        return out
    for e in g.iter():
        if not isinstance(e.tag, str):
            continue
        own = next((a.get("id") for a in [e] + list(e.iterancestors()) if a.get("id")), "")
        if test and not test(own, e.get("fill")):
            continue
        out += polys(e, mina)
    return out


def polys(e, mina):
    m, out = None, []
    for p in rings(e):
        if len(p) > 2:
            m = matrix(e) if m is None else m
            g = Polygon((np.c_[np.array(p), np.ones(len(p))] @ m.T)[:, :2]).buffer(0)
            if g.area > mina:
                out.append(g)
    return out


def lawns(root):
    """green islands = the layer greenary_outline (masterplan 124); before it the clip path of the layer elevation_bands"""
    if any(isinstance(e.tag, str) and e.get("id") == "greenary_outline" for e in root.iter()):
        return shapes(root, "greenary_outline", 2, None)
    g = next(e for e in root.iter() if isinstance(e.tag, str) and e.get("id") == "elevation_bands")
    cid = next(a.get("clip-path") for a in list(g.iter()) + list(g.iterancestors()) if a.get("clip-path"))[5:-1]
    out = []
    for e in next(q for q in root.iter() if isinstance(q.tag, str) and q.get("id") == cid):
        out += polys(e, 2)
    return out


def bridges(root, mina):
    """bridge shapes of the masterplan; those whose picture is missing come from masterplan_place_v1.json"""
    out = [g for g in shapes(root, "kopruler", mina, None) if g.area * U ** 2 < 5000]     # larger = the fade masks of layers3000, no bridge
    return out + [q for q in (Polygon(b) for b in PLAN.get("bridges", [])) if not any(q.intersects(g) for g in out)]


def crowns_of(root):
    """alpha of the tree picture, its size in units and place"""
    e = next(q for q in root.iter() if isinstance(q.tag, str) and q.get("id") == "agac" for q in q.iter() if etree.QName(q).localname == "image")
    Image.MAX_IMAGE_PIXELS = None
    a = Image.open(io.BytesIO(base64.b64decode(e.get(XL).split(",", 1)[1]))).convert("RGBA").getchannel("A")
    m = matrix(e)
    k = m[0, 0] * float(e.get("width")) / a.width
    if k < 0.5:                                    # 2 px per unit is enough
        a = a.resize((int(a.width * k * 2), int(a.height * k * 2)), Image.BILINEAR)
        k = m[0, 0] * float(e.get("width")) / a.width
    return np.asarray(a), k, m[:2, 2]


def main():
    out_f = arg("--out", os.path.join(KDATA, "section_zones_v1.json"))
    old = json.load(open(out_f, encoding="utf-8"))["cuts"] if os.path.exists(out_f) and "--fresh" not in sys.argv else {}
    if arg("--cuts"):
        lines = dict((k, (v["survey"], v["look"])) for k, v in json.load(open(arg("--cuts"), encoding="utf-8"))["cuts"].items())
    else:
        j = json.load(open(os.path.join(KDATA, "section_lines.json"), encoding="utf-8"))
        lines = dict((k, (v, j["look"][k])) for k, v in j["lines"].items())
    only = arg("--only", "").split(",") if "--only" in sys.argv else None
    root = etree.parse(arg("--svg"), etree.XMLParser(huge_tree=True)).getroot()
    L = [(k, shapes(root, l, a, t) if l else lawns(root)) for k, l, a, t in KINDS]
    L = [(k, v, STRtree(v)) for k, v in L if v]
    alpha, k_, off = crowns_of(root)
    Mi = np.linalg.inv(M)
    res = dict(old)
    for key, (ln, look) in sorted(lines.items()):
        if only and not any(key.startswith(o) for o in only):
            continue
        a, b = np.array(ln[0]), np.array(ln[1])
        if np.dot(b - a, [look[1], -look[0]]) < 0:                      # left end first, seen along "look"
            a, b = b, a
        n = int(round(np.hypot(*(b - a)) / STEP))
        A, B = Mi @ (a - E0), Mi @ (b - E0)
        kinds = []
        for i in range(n + 1):
            p = Point(A + (B - A) * i / n)
            kinds.append(next((k for k, v, t in L if any(v[j].covers(p) for j in t.query(p))), "town"))
        runs = []
        for i, k in enumerate(kinds):
            if runs and runs[-1][2] == k:
                runs[-1][1] = i * STEP
            else:
                runs.append([runs[-1][1] if runs else 0.0, i * STEP, k])
        runs[-1][1] = n * STEP
        # houses and the ground between them = one zone; short pieces join the wider neighbour
        for r in runs:
            r[2] = "town" if r[2] == "houses" else r[2]
        while True:
            runs = [r for i, r in enumerate(runs) if not (i and runs[i - 1][2] == r[2] and not runs[i - 1].__setitem__(1, r[1]))] if any(
                runs[i][2] == runs[i - 1][2] for i in range(1, len(runs))) else runs
            if any(runs[i][2] == runs[i - 1][2] for i in range(1, len(runs))):
                continue
            s = [i for i, r in enumerate(runs) if r[1] - r[0] < (0.8 if r[2] in ("bike", "steps") else MIN_M)]
            if not s or len(runs) == 1:
                break
            i = min(s, key=lambda q: runs[q][1] - runs[q][0])
            nb = [q for q in (i - 1, i + 1) if 0 <= q < len(runs)]
            j = max(nb, key=lambda q: runs[q][1] - runs[q][0])
            runs[i][2] = runs[j][2]
        ln_ = [[round(float(v), 2) for v in a], [round(float(v), 2) for v in b]]
        # crowns: strip of the tree picture from the line to DEPTH behind it, 4 px per m
        u, w, q = (B - A) / np.hypot(*(B - A)), Mi @ np.array(look, float), 4.0
        w = w / np.hypot(*w)
        W_, H_ = int(n * STEP * q), int(DEPTH * q)
        X, Y = np.meshgrid(np.arange(W_) / q / U, np.arange(H_) / q / U)
        sx, sy = (A[0] + u[0] * X + w[0] * Y - off[0]) / k_, (A[1] + u[1] * X + w[1] * Y - off[1]) / k_
        st = nd.map_coordinates(alpha, [sy, sx], order=1, mode="constant")
        m = nd.gaussian_filter(st.astype(float), 1.6) > CROWN_A
        dt = nd.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1]
        pk = (dt == nd.maximum_filter(dt, size=11)) & (dt > 4)
        lab, c = nd.label(pk)
        cr = sorted([(round(x / q, 1), round(y / q, 1), round(2 * dt[int(y), int(x)] / q, 1)) for y, x in nd.center_of_mass(pk, lab, range(1, c + 1))], key=lambda v: -v[2])
        keep = []
        for v in cr:                               # two peaks of one crown: the wider one stays
            if all(np.hypot(v[0] - z[0], v[1] - z[1]) > 0.4 * max(v[2], z[2]) for z in keep):
                keep.append(v)
        zones = [{"x0": round(r[0], 1), "x1": round(r[1], 1), "name": NAMES[r[2]], "kind": r[2],
                  "level": round((r[0] + r[1]) / 2, 1) if r[1] - r[0] > 7 and r[2] not in ("building", "heritage") else None} for r in runs]
        if key in old and old[key]["line"] == ln_ and old[key].get("by_hand"):
            zones = old[key]["zones"]
        res[key] = {"line": ln_, "zones": zones, "crowns": sorted(keep), "by_hand": bool(key in old and old[key]["line"] == ln_ and old[key].get("by_hand"))}
        print(key, "%.1f m" % (n * STEP), "%d crowns" % len(keep), " | ".join("%s %.1f" % (z["name"], z["x1"] - z["x0"]) for z in zones))
    json.dump({"version": "v1", "what": "zones and tree crowns along each section line, read from the masterplan; x in m from the left end of the section; crowns = x, depth behind the cut, diameter in m",
               "cuts": res}, open(out_f, "w", encoding="utf-8"), indent=1, ensure_ascii=False)


CROWN_A = 60                                       # alpha of the tree picture that counts as crown (shadow blobs are lighter)

if __name__ == "__main__":
    main()
