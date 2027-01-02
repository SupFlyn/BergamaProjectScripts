# -*- coding: utf-8 -*-
"""Enlarges the texts of an Archicad floor plan PDF (1:200) so that they can be read on the A0 print. Nothing else changes.
Room names, areas, dimensions, levels, axis letters and stair texts are taken out and set again larger, in the nearest free place in the same room.
Use: python3 bergama_plan_texts_v1.py <plan.pdf> <out.pdf> [moves.json]
moves.json (optional): {"Text@x,y": {"at": [x, y], "rot": 0, "rows": 0, "lead": [x, y]}} in mm from the top left of the page; x, y after the @ = where the text stands now (5 mm tolerance), "rows" = which line break ("lines": "Youth +|gaming|lounge" = own line breaks), "scale": 0.9 = smaller for a narrow room, "lead" = a thin line to that point.
Prints every text that found no free place."""
import sys, json, re
import numpy as np, pymupdf
K = 72 / 25.4
SIZE = {"name": 11.0, "area": 9.5, "dim": 9.0, "level": 9.0, "axis": 14.0, "stair": 7.5}      # points; capital height = 0.72 x size
REG = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
BOLD = REG.replace("Regular", "Bold")
R = 10                                                                                       # pixels per mm
FR, FB = pymupdf.Font(fontfile=REG), pymupdf.Font(fontfile=BOLD)


def spans(p):
    out = []
    for b in p.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                if s["text"].strip():
                    out.append(dict(t=s["text"].strip(), z=s["size"], b="Bold" in s["font"], o=s["origin"], r=pymupdf.Rect(s["bbox"]), up=l["dir"][0] < .5, c=s["color"]))
    return out


def sort_texts(S):
    """Groups the spans: names with areas, numbers with their raised digit."""
    small = [s for s in S if 4.3 < s["z"] < 5]
    def raised(s):
        r = s["r"]; e = (r.x1, r.y0) if not s["up"] else (r.x0, r.y0)
        for q in small:
            g = q["r"]; v = (g.x0, g.y0) if not q["up"] else (g.x0, g.y1)
            if q["up"] == s["up"] and not q.get("used") and abs(v[0] - e[0]) < 4 and abs(v[1] - e[1]) < 4:
                q["used"] = True
                return q["t"], q
        return "", None
    T, names = [], []
    for s in S:
        if s["b"] and 7.5 < s["z"] < 8.2: names.append(dict(k="name", s=[s], name=s["t"], area="", up=s["up"], r=pymupdf.Rect(s["r"])))
    for a in names[:]:                                                      # a name written in two or three rows is one name
        for b in names:
            r, q = a["r"], b["r"]; gap, side = (q.y0 - r.y1, min(abs(q.x0 - r.x0), abs(q.x0 + q.x1 - r.x0 - r.x1) / 2)) if not a["up"] else (q.x0 - r.x1, min(abs(q.y1 - r.y1), abs(q.y0 + q.y1 - r.y0 - r.y1) / 2))
            if a is not b and a["up"] == b["up"] and -5 < gap < 2.5 and side < 1.5:
                b["name"] = a["name"] + " " + b["name"]; b["s"] = a["s"] + b["s"]; b["r"] = r | q; names.remove(a); break
    for s in S:
        if s["b"] or not 6.6 < s["z"] < 7.4: continue
        d, q = raised(s)
        if re.fullmatch(r"[\d.]+ m\u00b2?", s["t"]):
            n = min((n for n in names if n["up"] == s["up"] and not n["area"]), key=lambda n: abs(n["r"].x0 - s["r"].x0) + abs(n["r"].y1 - s["r"].y0) if not s["up"] else abs(n["r"].y1 - s["r"].y1) + abs(n["r"].x1 - s["r"].x0))
            n["area"] = s["t"].rstrip("\u00b2") + "\u00b2"; n["s"] += [s] + ([q] if q else []); n["r"] |= s["r"]
        else:
            k = "level" if s["t"][0] in "+-\u00b1\u2212" else "dim"
            T.append(dict(k=k, s=[s] + ([q] if q else []), name=s["t"], sup=d, up=s["up"], r=pymupdf.Rect(s["r"])))
    for s in S:
        if 11 < s["z"] < 12.5 and not s["b"]: T.append(dict(k="axis", s=[s], name=s["t"], up=False, r=pymupdf.Rect(s["r"])))
        elif s["z"] < 4.1 and not s["t"].startswith("GS"):
            keep = not re.fullmatch(r"\d+|[A-Z]", s["t"])
            T.append(dict(k="stair" if keep else "drop", s=[s], name=s["t"], up=s["up"], r=pymupdf.Rect(s["r"])))
    return names, T


def layouts(n):
    """Rows of a room label, widest first: [(text, font, size)]."""
    a = [(n["area"], FR, SIZE["area"])] if n["area"] else []
    L = [[(n["name"], FB, SIZE["name"])] + a]
    w = n["name"].split(" ")
    for i in range(1, len(w)):
        if w[i - 1] not in "+/" : L.append([(" ".join(w[:i]), FB, SIZE["name"]), (" ".join(w[i:]), FB, SIZE["name"])] + a)
    return L


def extent(rows):
    return max(f.text_length(t, z) for t, f, z in rows) / K, sum(z * 1.08 for _, _, z in rows) / K


class Free:
    """What is already drawn: dark = walls and columns, line = furniture."""
    def __init__(s, page):
        q = page.get_pixmap(dpi=int(25.4 * R), colorspace=pymupdf.csGRAY)
        a = np.frombuffer(q.samples, np.uint8).reshape(q.h, q.stride)[:, :q.w].astype(float)
        s.h, s.w = a.shape
        s.wall = a < 75
        gy = np.abs(np.diff(a, axis=0, prepend=a[:1])); gx = np.abs(np.diff(a, axis=1, prepend=a[:, :1]))
        s.I = [x.astype(np.float64).cumsum(0).cumsum(1) for x in (s.wall, (np.maximum(gx, gy) > 12))]
        s.used = []
    def through_wall(s, a, b):
        m = int(max(abs(a[0] - b[0]), abs(a[1] - b[1])) * R) + 2
        x, y = (np.linspace(a[i], b[i], m) * R for i in (0, 1))
        return s.wall[np.clip(y.astype(int), 0, s.h - 1), np.clip(x.astype(int), 0, s.w - 1)].any()


def best(F, c, sizes, reach, weight=.02, both=True):
    """Free place nearest to c: (cost, layout number, turned, x0, y0, x1, y1)."""
    B = None
    g = np.arange(-reach, reach + .1, .5); DX, DY = (v.ravel() for v in np.meshgrid(g, g))
    def share(I, x0, y0, x1, y1):
        x0, x1 = (np.clip((v * R).astype(int), 0, F.w - 1) for v in (x0, x1)); y0, y1 = (np.clip((v * R).astype(int), 0, F.h - 1) for v in (y0, y1))
        return (I[y1, x1] - I[y0, x1] - I[y1, x0] + I[y0, x0]) / np.maximum(1, (x1 - x0) * (y1 - y0))
    for i, (w, h) in enumerate(sizes):
        for up in ((False, True) if both is True else (both == "up",)):
            a, b = (h, w) if up else (w, h)
            x0, y0 = c[0] + DX - a / 2, c[1] + DY - b / 2; x1, y1 = x0 + a, y0 + b
            cost = weight * np.hypot(DX, DY) + .05 * i + .35 * up + 2.2 * share(F.I[1], x0, y0, x1, y1)
            cost[share(F.I[0], x0 - .4, y0 - .4, x1 + .4, y1 + .4) > 0] = np.inf
            for u in F.used: cost[(x0 < u[2] + .5) & (x1 > u[0] - .5) & (y0 < u[3] + .5) & (y1 > u[1] - .5)] = np.inf
            for n in np.argsort(cost):
                if not np.isfinite(cost[n]) or B and cost[n] >= B[0]: break
                if F.through_wall(c, (c[0] + DX[n], c[1] + DY[n])): continue
                B = (cost[n], i, up, x0[n], y0[n], x1[n], y1[n]); break
    return B


def put(sh, rows, x0, y0, x1, y1, up, mid=False, sup=""):
    y = 0
    for t, f, z in rows:
        y += z * .93
        w = f.text_length(t, z)
        o = (((x1 - x0) if not up else (y1 - y0)) * K - w - (FR.text_length(sup, z * .65) if sup else 0)) / 2 if mid else 0
        def at(u, v): return pymupdf.Point(x0 * K + u, y0 * K + v) if not up else pymupdf.Point(x0 * K + v, y1 * K - u)
        kw = dict(rotate=90 if up else 0, color=(.07, .07, .07))
        sh.insert_text(at(o, y), t, fontsize=z, fontfile=f is FB and BOLD or REG, fontname="LB" if f is FB else "LR", **kw)
        if sup: sh.insert_text(at(o + w, y - z * .33), sup, fontsize=z * .65, fontfile=REG, fontname="LR", **kw)
        y += z * .15


def main(src, out, moves=None):
    M = json.load(open(moves, encoding="utf-8")) if moves else {}
    d = pymupdf.open(src); p = d[0]
    names, T = sort_texts(spans(p))
    for g in names + T:
        for s in g["s"]:
            r = s["r"]; a, b = (r.width * .2, .2) if s["up"] else (.2, r.height * .2)
            p.add_redact_annot(pymupdf.Rect(r.x0 + a, r.y0 + b, r.x1 - a, r.y1 - b), fill=False)
    p.apply_redactions(images=0, graphics=0, text=0)
    F = Free(p); bad = []
    sh = p.new_shape()                                                      # everything is written in one go (fast)
    for g in T:                                                             # axis letters stay in their circles
        if g["k"] == "axis":
            f, z = FR, SIZE["axis"] if len(g["name"]) == 1 else SIZE["axis"] * .9
            r = g["r"]; cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2 - .2
            w = f.text_length(g["name"], z)
            sh.insert_text(pymupdf.Point(cx - w / 2, cy + z * .36), g["name"], fontsize=z, fontfile=REG, fontname="LR", color=(.3, .3, .3))
            F.used.append((cx / K - 4, cy / K - 4, cx / K + 4, cy / K + 4))
    def move(g, c):
        for k, m in M.items():
            n, _, q = k.partition("@"); q = [float(v) for v in q.split(",")]
            if n == g["name"] and max(abs(q[0] - c[0]), abs(q[1] - c[1])) < 5: return m
    def fixed(m, rows):
        """Place written in moves.json, with its thin line."""
        w, h = extent(rows); up = bool(m.get("rot"))
        if up: w, h = h, w
        x, y = m["at"]
        if m.get("lead"):
            e = m["lead"]; a = (min(max(e[0], x), x + w), min(max(e[1], y - .5), y + h + .5))
            sh.draw_line(pymupdf.Point(a[0] * K, a[1] * K), pymupdf.Point(e[0] * K, e[1] * K))
            sh.draw_circle(pymupdf.Point(e[0] * K, e[1] * K), .55); sh.finish(color=(.07, .07, .07), fill=(.07, .07, .07), width=.4)
        return 0, m.get("rows", 0), up, x, y, x + w, y + h
    def mid(g): return (g["r"].x0 + g["r"].x1) / 2 / K, (g["r"].y0 + g["r"].y1) / 2 / K
    todo = []
    for g in names + T:                                                     # fixed places first
        m = g["k"] not in ("axis", "drop") and move(g, mid(g))
        if not m: todo.append(g); continue
        L = layouts(g) if g["k"] == "name" else [[(g["name"], FR, SIZE[g["k"]])]]
        if m.get("lines"): L[0] = [(t, FB, SIZE["name"]) for t in m["lines"].split("|")] + [r for r in L[0] if r[1] is FR]
        if m.get("scale"): L[m.get("rows", 0)] = [(t, f, z * m["scale"]) for t, f, z in L[m.get("rows", 0)]]
        b = fixed(m, L[m.get("rows", 0)]); put(sh, L[b[1]], *b[3:], b[2], sup=g.get("sup", "")); F.used.append(b[3:])
    for g in sorted((g for g in todo if g["k"] == "name"), key=lambda g: -len(g["name"])):
        L = layouts(g); b = best(F, mid(g), [extent(x) for x in L], 16)
        if not b: bad.append("%s@%.0f,%.0f" % (g["name"], *mid(g))); continue
        put(sh, L[b[1]], *b[3:], b[2]); F.used.append(b[3:])
    for k in ("level", "dim", "stair"):
        for g in todo:
            if g["k"] != k: continue
            r = g["r"]; c = ((r.x0 + r.x1) / 2 / K, (r.y0 + r.y1) / 2 / K); z = SIZE[k]
            if k == "dim": o = (z - 7) * .36 / K + .3; c = (c[0] - o, c[1]) if g["up"] else (c[0], c[1] - o)
            w = (FR.text_length(g["name"], z) + (FR.text_length(g["sup"], z * .65) if g.get("sup") else 0)) / K
            b = best(F, c, [(w, z * .8 / K)], 7 if k != "dim" else 5, .12, "up" if g["up"] else "flat")
            if not b: bad.append("%s@%.0f,%.0f" % (g["name"], *c)); continue
            put(sh, [(g["name"], FR, z * 1.0)], b[3], b[4] - z * .13 / K if not g["up"] else b[4], b[5], b[6], g["up"], sup=g.get("sup", "")) if not g["up"] else put(sh, [(g["name"], FR, z)], b[3] - z * .13 / K, *b[4:], True, sup=g.get("sup", ""))
            F.used.append(b[3:])
    sh.commit(); d.save(out, garbage=3, deflate=True)
    print("%d room names, %d other texts set larger; without a free place: %s" % (len(names), sum(g["k"] != "drop" for g in T), "; ".join(bad) or "none"))


if __name__ == "__main__": main(*sys.argv[1:])
