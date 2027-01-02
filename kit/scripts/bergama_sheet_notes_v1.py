# -*- coding: utf-8 -*-
"""bergama_sheet_notes_v1.py (24 Dec 2026): writes the notes that a finished 1:200 drawing still needs: viewpoints, entrances, key of the room tones,
dimensions, names of the materials; and draws the key map N1 to N6.
  python bergama_sheet_notes_v1.py kit/Data/sheet_notes_hub.json --in DIR --out DIR                    drawings (hub_plan_0_1to200.pdf ...)
  python bergama_sheet_notes_v1.py kit/Data/sheet_notes_hub.json --map master_print.pdf --out DIR      location_in_the_masterplan.pdf
The JSON holds places in metres of the Archicad file; <building>_drawings.json beside the drawings says where they lie on the paper.
Works when the last line says RESULT ok. Needs PyMuPDF and numpy."""
import json
import os
import sys

import numpy as np
import pymupdf as fitz

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "Data")
MM, CAP = 72 / 25.4, 0.716
arg = lambda k: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else None
load = lambda p: json.load(open(p, encoding="utf-8"))
rgb = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
E = {e["key"]: e for e in load(os.path.join(DATA, "element_pens_v7.json"))["elements"]}
T = {s["key"]: s["min_mm"] for s in load(os.path.join(DATA, "text_sizes_v1.json"))["sizes"]}
fill = lambda k: rgb(E[k]["fill"][0])
INK, GREY, MARK = fill("cut"), rgb(E["edge"]["line"]), fill("marker")
FONT = {b: next(p for p in (r"C:\Windows\Fonts" + "\\" + n[0], "/usr/share/fonts/truetype/liberation/" + n[1]) if os.path.isfile(p))
        for b, n in ((0, ("arial.ttf", "LiberationSans-Regular.ttf")), (1, ("arialbd.ttf", "LiberationSans-Bold.ttf")))}
F = {b: fitz.Font(fontfile=p) for b, p in FONT.items()}
FLAGS = []


class Paper:
    """page in mm from its upper left corner"""
    def __init__(self, page):
        self.g = page

    def width(self, s, key, bold=0):
        return F[bold].text_length(s, T[key] / CAP)

    def text(self, x, y, s, key="drawing_label", bold=0, al="l", col=INK, rot=0):
        """y = foot of the capitals; turned text: x = foot, y = middle"""
        fs, w = T[key] / CAP * MM, self.width(s, key, bold)
        d = {"l": 0, "c": w / 2, "r": w}[al]
        p = fitz.Point((x if rot else x - d) * MM, (y + d if rot else y) * MM)
        o = dict(fontsize=fs, fontname="N%d" % bold, fontfile=FONT[bold], rotate=rot)
        self.g.insert_text(p, s, color=(1, 1, 1), fill=(1, 1, 1), render_mode=2, border_width=0.14, **o)
        self.g.insert_text(p, s, color=col, **o)
        if not rot and not (0 <= x - d and x - d + w <= self.g.rect.width / MM):
            FLAGS.append("'%s' runs over the paper" % s)
        return w

    def poly(self, q, fil=None, line=None, mm=0.18, close=True):
        self.g.draw_polyline([fitz.Point(a * MM, b * MM) for a, b in (list(q) + [q[0]] if close else q)], color=line, fill=fil, width=mm * MM if line else 0, closePath=close)

    def dot(self, x, y, r, fil):
        self.g.draw_circle((x * MM, y * MM), r * MM, color=None, fill=fil)


def arrow(p, a, d, size=4.6, col=MARK):
    """entrance: triangle whose tip a touches the door, d = direction one walks"""
    a, d = np.array(a, float), np.array(d, float) / np.hypot(*d)
    n = np.array((-d[1], d[0]))
    p.poly([a, a - d * size + n * size * 0.55, a - d * size - n * size * 0.55], col, INK, 0.13)


def notes(p, N, on):
    for t, a, to, *small in N.get("views", []):                             # eye point with its opening, number of the picture
        a, b = np.array(on(*a)), np.array(on(*to))
        d = (b - a) / np.hypot(*(b - a))
        n = np.array((-d[1], d[0]))
        if small:                                                   # inside a room: a small number whose short line shows where one looks (Aras 2 Jan 2027: no big triangle inside, viewpoints stay)
            p.poly([a + d * 1.9, a + d * 4.6], None, INK, 0.35, False)
            p.dot(a[0], a[1], 1.9, INK)
            h = 1.9
            p.g.insert_text(((a[0] - p.width(t, "drawing_label", 1) * h / T["drawing_label"] / 2) * MM, (a[1] + h / 2) * MM), t, fontsize=h / CAP * MM, fontname="N1", fontfile=FONT[1], color=(1, 1, 1))
            continue
        p.poly([a, a + d * 8 + n * 4.2, a + d * 8 - n * 4.2], INK)
        q = a - d * 3.4
        p.dot(q[0], q[1], 3.3, INK)
        p.g.insert_text(((q[0] - p.width(t, "drawing_label", 1) / 2) * MM, (q[1] + T["drawing_label"] / 2) * MM), t, fontsize=T["drawing_label"] / CAP * MM, fontname="N1", fontfile=FONT[1], color=(1, 1, 1))
    for a, d in N.get("entrances", []):
        arrow(p, on(*a), (d[0], -d[1]))
    for t, a, d in N.get("ways", []):                               # word with an arrow: where a way leads
        x, y = on(*a)
        w = p.text(x, y, t, "drawing_label", 1, "c")
        d = np.array((d[0], -d[1]), float)
        q = np.array((x + (w / 2 + 4) * (1 if d[0] >= 0 else -1), y - T["drawing_label"] / 2))
        p.poly([q - d * 3, q + d * 1.2], None, MARK, 0.7, False)
        arrow(p, q + d * 3.6, d, 3.2)
    for t, a, b, d, *bend in N.get("cuts", []):                            # section mark at both ends of the line: a, b = ends, d = where it looks
        d = np.array((d[0], -d[1]), float)
        for q, v, o in bend[0] if bend else []:                     # a line that steps: its corners
            q, v, o = (np.array(on(*e)) for e in (q, v, o))
            p.poly([v + (q - v) / np.hypot(*(q - v)) * 4, v, o], None, INK, 0.5, False)
        for q, o in ((a, bend[0][0][1]), (b, bend[0][-1][1])) if bend else ((a, b), (b, a)):
            q, o = np.array(on(*q)), np.array(on(*o))
            u = (o - q) / np.hypot(*(o - q))
            p.poly([q, q - u * 5], None, INK, 0.5, False)
            arrow(p, q - u * 5 + d * 4, d, 4, INK)
            e = q - u * 5 - d * 2.6
            p.text(e[0], e[1] + T["drawing_label"] / 2, t, bold=1, al="c")
    for v, at, side in N.get("chains", []):                         # dimensions from point to point, m
        for i, u in enumerate(v):
            x, y = on(u, at) if side == "x" else on(at, u)
            p.poly([(x, y - 1.2), (x, y + 1.2)] if side == "x" else [(x - 1.2, y), (x + 1.2, y)], None, GREY, 0.13, False)
            if i:
                x0, y0 = on(v[i - 1], at) if side == "x" else on(at, v[i - 1])
                p.poly([(x0, y0), (x, y)], None, GREY, 0.13, False)
                s = "%.2f" % abs(u - v[i - 1])
                p.text((x0 + x) / 2, y - 1, s, al="c") if side == "x" else p.text(x - 1, (y0 + y) / 2, s, al="c", rot=90)
    for t, a, to in N.get("names", []):                             # material, thin line to a dot on it
        x, y = on(*a)
        w = p.width(t, "drawing_label")
        u, v = on(*to)
        p.poly([(min(max(u, x - w / 2), x + w / 2), y + 0.8 if v > y else y - T["drawing_label"] - 0.8), (u, v)], None, INK, 0.13, False)
        p.dot(u, v, 0.55, INK)
        p.text(x, y, t, al="c")
    for t, a in N.get("words", []):
        p.text(*on(*a), t, "small_room", al="c")
    if N.get("key"):
        x, y = N["key"]["mm"]
        for k, t in N["key"]["rows"]:
            p.poly([(x, y - 3.6), (x + 6, y - 3.6), (x + 6, y), (x, y)], fill(k), GREY, 0.13)
            x += 7.2 + p.text(x + 7.2, y, t) + 4


def key_map(J, src, out):
    """the whole masterplan, paler, with the six places; the own place filled"""
    K = J["key_map"]
    sys.argv = sys.argv[:1]
    sys.path.insert(0, HERE)
    import bergama_section_zones_v1 as Z
    from PIL import Image
    import io
    d = fitz.open(src)[0]
    u = d.rect.width / Z.PLAN["artboard"][0]                                 # masterplan units -> its PDF
    at = {n: np.linalg.solve(Z.M, np.array(q) - Z.E0) for n, q in K["nodes"].items()}
    x0, y0, x1, y1 = np.array(K["window"]) + np.tile(Z.SHIFT, 2)
    w = K["w_mm"]
    k = w / (x1 - x0)
    h = (y1 - y0) * k
    pic = d.get_pixmap(clip=fitz.Rect(x0 * u, y0 * u, x1 * u, y1 * u), matrix=fitz.Matrix(300 / 72 * w * MM / ((x1 - x0) * u), 300 / 72 * w * MM / ((x1 - x0) * u)))
    im = np.frombuffer(pic.samples, np.uint8).reshape(pic.height, pic.width, 3)
    b = io.BytesIO()
    Image.fromarray((im * 0.65 + 255 * 0.35).astype(np.uint8)).save(b, "JPEG", quality=90)
    doc = fitz.open()
    p = Paper(doc.new_page(width=w * MM, height=h * MM))
    p.g.insert_image(p.g.rect, stream=b.getvalue())
    for n, q in at.items():
        x, y = (q[0] - x0) * k, (q[1] - y0) * k
        own = n == K["own"]
        if not (4 < x < w - 4 and 4 < y < h - 4):
            FLAGS.append("%s lies outside the key map" % n)
        r = 4.6 if own else 4.0
        p.g.draw_circle((x * MM, y * MM), r * MM, color=INK, fill=MARK if own else (1, 1, 1), width=0.18 * MM)
        p.g.insert_text(((x - p.width(n, "drawing_label", 1) / 2) * MM, (y + T["drawing_label"] / 2) * MM), n, fontsize=T["drawing_label"] / CAP * MM, fontname="N1", fontfile=FONT[1], color=INK)
    doc.save(os.path.join(out, "location_in_the_masterplan.pdf"), garbage=4, deflate=True)
    print("key map %.0f x %.1f mm" % (w, h))


def main():
    J, out = load(sys.argv[1]), arg("--out")
    os.makedirs(out, exist_ok=True)
    if arg("--map"):
        key_map(J, arg("--map"), out)
    else:
        D = load(os.path.join(arg("--in"), J["building"] + "_drawings.json"))
        S = {d["key"]: d for d in D["drawings"]}
        for key, N in J["drawings"].items():
            if key not in D["files"]:
                continue
            f, b, body = D["files"][key], D["files"][key]["building_mm"], S[key]["body"]
            k = 1000 / D["scale"]
            doc = fitz.open(os.path.join(arg("--in"), f["file"]))
            notes(Paper(doc[0]), N, lambda x, y: (b[0] + (x - body[0]) * k, b[3] - (y - body[1]) * k))
            doc.save(os.path.join(out, f["file"]), garbage=3, deflate=True)
            print("%s: %s" % (f["file"], ", ".join("%d %s" % (len(v), n) for n, v in N.items())))
    print("RESULT ok" if not FLAGS else "FLAG " + "; ".join(FLAGS))


if __name__ == "__main__":
    main()
