"""Material plan: the surfaces along a section line seen from above, with real textures and a table of widths.
Lies below the section at the same scale and with the same x, so both line up.
Runs in the cloud:  python3 bergama_material_plan_v1.py DATA.json --textures DIR --out FILE.pdf
DATA.json: scale, x [from, to], v [from, to], surfaces [{texture, outline, holes}], water [{o, h}], kerbs, treads (stair steps) [[x, v] ...], houses [{o, h, n}], cut_mark, hub {PAVING, SLAB (upper floor edge), ROOF: each [{o, h, n = roof slope}]},
           objects [{x, v, lib, dim, angle}], people [[x, v, heading]], names {texture: text}, named_at [[x, text]], places [[text, from, to]]
Widths are measured along the cut (v = 0) out of the surfaces, never typed in. PNG preview beside the PDF."""
import argparse, io, json, math, os
import numpy as np
import fitz
from PIL import Image, ImageDraw, ImageFilter
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

MM = 72 / 25.4
PX = 64                      # picture pixels per metre
CAP = 3.96                   # font points for 1 mm of capital height
TIMBER = (221, 192, 163)      # board timber C69666, 40 % lighter
TILE = (206, 202, 195)        # existing houses stay quiet
SAME = {"steps": "quay", "stone": "wall"}      # surfaces that share a texture
SMALL, LABEL = 2.5, 3.5      # letter heights in mm (text_sizes_v1: small_room, drawing_label)
INK, GREY = (0.07, 0.07, 0.07), (0.55, 0.55, 0.55)
LAID = ("pavers", "quay", "cycle", "terrace")      # turned to the direction of their strip
FONTS = "/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf"


def parse():
    a = argparse.ArgumentParser()
    a.add_argument("data"); a.add_argument("--textures", required=True); a.add_argument("--out", required=True)
    return a.parse_args()


def thin_piece(s):
    p = Polygon(s["outline"]).buffer(0)
    return p.area < 0.5 or p.buffer(-0.12).is_empty


class Plan:
    def __init__(self, d, folder):
        self.d = d; (self.x0, self.x1), (self.v0, self.v1) = d["x"], d["v"]
        self.w, self.h = int((self.x1 - self.x0) * PX), int((self.v1 - self.v0) * PX)
        self.im = np.full((self.h, self.w, 3), 255, np.uint8); self.tex = {}; self.folder = folder
        self.rnd = np.random.default_rng(7)

    def px(self, q): return [((p[0] - self.x0) * PX, (self.v1 - p[1]) * PX) for p in q]

    def texture(self, name):
        if name not in self.tex:
            t = Image.open(os.path.join(self.folder, name + ".png")).convert("RGB")
            t = np.asarray(t.resize((8 * PX, 8 * PX), Image.LANCZOS)).astype(np.float32)
            big = np.asarray(Image.fromarray(np.tile(t, (3, 3, 1)).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8 * PX)))[8 * PX:16 * PX, 8 * PX:16 * PX]
            self.tex[name] = (t - 0.75 * (big - t.mean((0, 1)))).clip(0, 255).astype(np.uint8)      # large spots out, or the 8 m repeat shows
        return self.tex[name]

    def fill(self, name, outline, holes=(), alpha=1.0, turn=0.0, soft=0.0, dark=1.0):
        q = self.px(outline); xs, ys = [p[0] for p in q], [p[1] for p in q]; m = int(3 * soft) + 2
        a, b = max(0, int(min(xs)) - m), min(self.w, int(max(xs)) + m); c, e = max(0, int(min(ys)) - m), min(self.h, int(max(ys)) + m)
        if b <= a or e <= c: return
        mask = Image.new("L", (b - a, e - c)); g = ImageDraw.Draw(mask)
        g.polygon([(x - a, y - c) for x, y in q], fill=255)
        for h in holes: g.polygon([(x - a, y - c) for x, y in self.px(h)], fill=0)
        if soft: mask = mask.filter(ImageFilter.GaussianBlur(soft))
        k = (np.asarray(mask, np.uint16) * alpha).astype(np.uint16)[..., None]
        if isinstance(name, str):
            t = self.texture(name); n = t.shape[0]
            yy, xx = np.mgrid[c:e, a:b].astype(np.float32); co, si = math.cos(turn), math.sin(turn)
            src = t[((xx * si + yy * co) % n).astype(int) % n, ((xx * co - yy * si) % n).astype(int) % n]
            if dark != 1.0: src = (src * dark).clip(0, 255).astype(np.uint8)
        elif callable(name):
            yy, xx = np.mgrid[c:e, a:b].astype(np.float32); src = name(self.x0 + xx / PX, self.v1 - yy / PX)
        else: src = np.array(name, np.uint8)
        old = self.im[c:e, a:b]
        self.im[c:e, a:b] = ((old * (255 - k) + src * k) // 255).astype(np.uint8)

    def blob(self, x, v, r, lobes=9, rough=0.12):
        t = np.linspace(0, 2 * math.pi, 72, endpoint=False); s = self.rnd.uniform(0, 6.28, 3)
        k = 1 - rough + rough * (np.sin(lobes * t + s[0]) + 0.6 * np.sin((lobes + 4) * t + s[1]) + 0.5 * np.sin(3 * t + s[2])) / 2.1
        return np.c_[x + r * k * np.cos(t), v + r * k * np.sin(t)].tolist()

    def roof(self, s, colour=TIMBER):
        nx, nv, nz = s["n"]; tone = 1 + 0.55 * (nv * 0.77 - nx * 0.64); f = math.hypot(nx, nv) or 1.0      # light from the upper left, as for the crowns
        noise = self.rnd.uniform(-0.035, 0.035, 997)

        def boards(x, v):                                               # boards of 25 cm laid across the fall
            d = (x * nx + v * nv) / f / 0.25; t = tone * (1 + noise[np.floor(d).astype(int) % 997]) * np.where(d % 1 < 0.09, 0.86, 1.0)
            return (np.array(colour, np.float32) * t[..., None]).clip(0, 255).astype(np.uint8)
        self.fill(boards, s["o"], s["h"])

    def draw(self):
        d = self.d
        for s in d["surfaces"]:
            p = Polygon(s["outline"])
            if thin_piece(s):                                            # sliver between two covers: looks like its neighbour
                s["texture"] = min((t for t in d["surfaces"] if not thin_piece(t) and t["texture"] not in ("riverbed", "ground")), key=lambda t: Polygon(t["outline"]).distance(p))["texture"]
            turn = 0.0
            if s["texture"] in LAID:                                    # long side of the strip = up in the texture
                r = Polygon(s["outline"]).minimum_rotated_rectangle.exterior.coords
                a, b = max(((r[i], r[i + 1]) for i in range(4)), key=lambda e: math.dist(*e)); a, b = sorted((a, b), key=lambda p: p[1])
                turn = -math.atan2(b[0] - a[0], b[1] - a[1])
            if s["texture"] == "deck": self.roof(dict(n=[0, 0.001, 1], o=s["outline"], h=s.get("holes", ())))
            else: self.fill(SAME.get(s["texture"], s["texture"]), s["outline"], s.get("holes", ()), turn=turn)
        for s in d.get("water", []): self.fill("water", s["o"], s["h"], alpha=0.72)
        for s in d.get("kerbs", []): self.fill("wall", s["outline"], s.get("holes", ()))
        for s in d.get("houses", []): self.fill((45, 45, 40), [[p[0] + 0.9, p[1] - 0.9] for p in s["o"]], alpha=0.35, soft=0.25 * PX)
        for s in d.get("houses", []): self.roof(s, TILE)
        hub = d.get("hub", {})
        for s in hub.get("PAVING", []): self.fill("pavers", s["o"], s["h"])
        for s in hub.get("ROOF", []): self.fill((45, 45, 40), [[p[0] + 1.3, p[1] - 1.3] for p in s["o"]], alpha=0.42, soft=0.35 * PX)
        for s in hub.get("SLAB", []): self.fill("wall", s["o"], s["h"])                    # only its edge shows beside the roof
        for s in hub.get("ROOF", []): self.roof(s)
        ob = sorted(d.get("objects", []), key=lambda o: o["dim"]["z"])
        for o in ob:
            x, v, r = o["x"], o["v"], o["dim"]["x"] / 2; n = o["lib"]
            if "Reed" in n:
                for _ in range(3):
                    p = self.rnd.normal(0, r * 0.35, 2); self.fill("planting", self.blob(x + p[0], v + p[1], r * 0.7, 11, 0.35), alpha=0.9, soft=1, turn=float(p[0] * 9))
            elif "Boulder" in n:
                b = self.blob(x, v, 1, 2, 0.12); q = [[x + (p[0] - x) * r, v + (p[1] - v) * o["dim"]["y"] / 2] for p in b]
                self.fill((50, 50, 46), [[p[0] + .2, p[1] - .2] for p in q], alpha=0.4, soft=5); self.fill("wall", q, dark=0.86)
            elif "Abelia" in n or "Shrub" in n:
                r = max(r, 0.45); self.fill((50, 55, 40), self.blob(x + .2, v - .2, r), alpha=0.4, soft=8); self.fill("planting", self.blob(x, v, r, 7, 0.2), soft=1, turn=r * 9)
            elif "Tree" in n:
                self.fill((45, 52, 36), self.blob(x + r * .12, v - r * .12, r), alpha=0.16, soft=0.35 * PX)
                self.fill("planting", self.blob(x, v, r), alpha=0.36, soft=3, turn=r)
                self.fill("planting", self.blob(x - r * .1, v + r * .1, r * .6), alpha=0.22, soft=0.3 * PX, turn=2 * r)


def widths(d):
    """[key, from, to] along the cut, the hub on top of the ground, slivers under 0.6 m joined to the piece before"""
    line = LineString([(d["x"][0], 0), (d["x"][1], 0)]); cover = [(s["texture"], Polygon(s["outline"], s.get("holes", ()))) for s in d["surfaces"]]
    for k, n in (("PAVING", "terrace"), ("SLAB", "hub"), ("ROOF", "hub")): cover += [(n, Polygon(s["o"], s["h"])) for s in d.get("hub", {}).get(k, [])]
    N = int(round((d["x"][1] - d["x"][0]) * 100)); key = [None] * N
    for n, p in cover:
        g = p.buffer(0).intersection(line)
        for q in getattr(g, "geoms", [g]):
            if q.is_empty or q.length == 0: continue
            for i in range(max(0, round((q.bounds[0] - d["x"][0]) * 100)), min(N, round((q.bounds[2] - d["x"][0]) * 100))): key[i] = n
    runs = []
    for i, k in enumerate(key):
        if runs and (k is None or runs[-1][0] == k): runs[-1][2] = i + 1
        else: runs.append([k, i, i + 1])
    out = []
    for r in runs:
        if out and (r[2] - r[1] < 60 or out[-1][0] == r[0]): out[-1][2] = r[2]
        else: out.append(r)
    return [[k, a / 100 + d["x"][0], b / 100 + d["x"][0]] for k, a, b in out]


def spread(want, size, lo, hi, gap):
    """moves labels sideways until none overlap, each as near to its place as possible"""
    p = list(want)
    for _ in range(4000):
        moved = False
        for i in range(len(p) - 1):
            need = (size[i] + size[i + 1]) / 2 + gap - (p[i + 1] - p[i])
            if need > 0.01: p[i] -= need / 2; p[i + 1] += need / 2; moved = True
        p[0] = max(p[0], lo + size[0] / 2); p[-1] = min(p[-1], hi - size[-1] / 2)
        if not moved: break
    return p


def main():
    a = parse(); d = json.load(open(a.data, encoding="utf-8")); plan = Plan(d, a.textures); plan.draw()
    k = 1000.0 / d["scale"] * MM; W, H = (d["x"][1] - d["x"][0]) * k, (d["v"][1] - d["v"][0]) * k; TAB = 47 * MM
    doc = fitz.open(); page = doc.new_page(width=W, height=H + TAB)
    b = io.BytesIO(); Image.fromarray(plan.im).save(b, "JPEG", quality=92, subsampling=0); page.insert_image(fitz.Rect(0, 0, W, H), stream=b.getvalue())
    P = lambda q: fitz.Point((q[0] - d["x"][0]) * k, (d["v"][1] - q[1]) * k)

    def shapes(rows, fill, line, width):
        s = page.new_shape(); n = 0
        for r in rows:
            for q in [r["o"]] + r["h"]: s.draw_polyline([P(p) for p in q])
            n += 1
        if n: s.finish(fill=fill, color=line, width=width * MM, even_odd=True, closePath=True); s.commit()
    thin = page.new_shape()
    hub = d.get("hub", {}); top = unary_union([Polygon(q["o"]) for n in ("SLAB", "PAVING", "ROOF") for q in hub.get(n, [])])
    bed = unary_union([Polygon(s["outline"]).buffer(0.05) for s in d["surfaces"] if s["texture"] == "riverbed"] or [Polygon()])
    for s in d["surfaces"]:
        if thin_piece(s) or s["texture"] == "riverbed": continue
        g = LineString(s["outline"]).difference(top)
        if s["texture"] == "ground": g = g.difference(bed)              # the edge of the water is drawn there
        for q in getattr(g, "geoms", [g]):
            if not q.is_empty: thin.draw_polyline([P(p) for p in q.coords])
    for q in d.get("water", []): thin.draw_polyline([P(p) for p in q["o"]])
    for q in d.get("treads", []): thin.draw_polyline([P(p) for p in q])
    roof = unary_union([Polygon(q["o"]) for q in hub.get("ROOF", [])])
    for r in hub.get("PAVING", []):
        g = LineString(r["o"]).difference(roof)
        for q in getattr(g, "geoms", [g]):
            if not q.is_empty: thin.draw_polyline([P(p) for p in q.coords])
    thin.finish(color=(0.35, 0.35, 0.33), width=0.13 * MM, closePath=False); thin.commit()
    shapes(hub.get("SLAB", []), None, (0.35, 0.35, 0.33), 0.13)
    page_roof = page.new_shape()
    for i, r in enumerate(hub.get("ROOF", [])):                         # edges and folds, not where a higher face covers them
        g = LineString(r["o"]).difference(unary_union([Polygon(q["o"]).buffer(-0.02) for q in hub["ROOF"][i + 1:]]))
        for q in getattr(g, "geoms", [g]):
            if not q.is_empty: page_roof.draw_polyline([P(p) for p in q.coords])
    for q in d.get("houses", []): page_roof.draw_polyline([P(p) for p in q["o"]])
    page_roof.finish(color=INK, width=0.18 * MM, closePath=False); page_roof.commit()
    for o in d.get("objects", []):
        n, x, v, dim = o["lib"], o["x"], o["v"], o["dim"]
        if not (d["x"][0] + 0.5 < x < d["x"][1] - 0.5 and d["v"][0] + 0.5 < v < d["v"][1] - 0.5): continue
        if "Tree" in n: page.draw_circle(P((x, v)), max(0.16, dim["z"] * 0.018) * k, color=None, fill=(0.2, 0.17, 0.13))
        elif "Bistro Table" in n: page.draw_circle(P((x, v)), dim["x"] / 2 * k, color=INK, fill=(1, 1, 1), width=0.1 * MM)
        elif "Chair" in n: page.draw_circle(P((x, v)), dim["x"] / 2 * 0.8 * k, color=INK, fill=(0.95, 0.95, 0.95), width=0.1 * MM)
        elif any(w in n for w in ("planter", "Bench", "Stall", "Multicourt")) and "Table" not in n or "Table with" in n:
            c, s = math.cos(o.get("a", 0)), math.sin(o.get("a", 0)); w, e = dim["x"], dim["y"]
            r = [P((x + p * c - q * s, v + p * s + q * c)) for p, q in ((0, 0), (w, 0), (w, e), (0, e))]
            page.draw_polyline(r + r[:1], color=INK, fill=(1, 1, 1), width=0.1 * MM)
    for x, v, t in d.get("people", []):                                   # shoulders 0.5 m, head, one foot ahead
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t)); sh = page.new_shape()
        for f, g, rx, ry in ((0.18, 0.1, 0.15, 0.06), (-0.16, -0.1, 0.13, 0.06), (0, 0, 0.13, 0.27), (0.03, 0, 0.12, 0.1)):
            q = [(x + (f + rx * math.cos(w)) * c - (g + ry * math.sin(w)) * s, v + (f + rx * math.cos(w)) * s + (g + ry * math.sin(w)) * c) for w in np.linspace(0, 2 * math.pi, 20)]
            sh.draw_polyline([P(p) for p in q]); sh.finish(fill=(0, 0, 0), color=None, closePath=True)
        sh.commit()

    if d.get("cut_mark"):                                                 # where the section above runs: the widths are read on this line
        for a0, a1 in ((0, 5), (W / MM - 5, W / MM)): page.draw_line((a0 * MM, P((0, 0)).y), (a1 * MM, P((0, 0)).y), color=INK, width=0.7 * MM)
        page.draw_line((0, P((0, 0)).y), (W, P((0, 0)).y), color=INK, width=0.18 * MM, dashes="[%.1f %.1f %.1f %.1f] 0" % (8 * MM, 2 * MM, 0.6 * MM, 2 * MM))
    F = {w: fitz.Font(fontfile=FONTS % w) for w in ("Regular", "Bold")}
    for w in F: page.insert_font(fontname=w, fontfile=FONTS % w)

    def text(s, x, y, mm, w="Regular"):
        z = mm * CAP; page.insert_text((x - F[w].text_length(s, z) / 2, y), s, fontname=w, fontsize=z, color=INK)
    size = lambda s, mm, w="Regular": F[w].text_length(s, mm * CAP)
    rows = widths(d); X = lambda v: (v - d["x"][0]) * k
    lab = [(["%.2f" % (r[2] - r[1])] + next((t for x, t in d.get("named_at", []) if r[1] <= x < r[2]), d["names"][r[0]]).split("|")) for r in rows]
    big = [max(size(l[0], LABEL), *(size(t, SMALL) for t in l[1:])) for l in lab]; mid = [(X(r[1]) + X(r[2])) / 2 for r in rows]
    pos = spread(mid, big, 0, W, 2.2 * MM); y0, y1, y2 = H + 3 * MM, H + 9 * MM, H + 13.6 * MM
    for r in rows + [[0, rows[-1][2], 0]]: page.draw_line((min(max(X(r[1]), .2), W - .2), H), (min(max(X(r[1]), .2), W - .2), y0), color=INK, width=0.18 * MM)
    page.draw_line((0, y0), (W, y0), color=INK, width=0.18 * MM)
    for l, m, p in zip(lab, mid, pos):
        if abs(m - p) > 1 * MM: page.draw_polyline([(m, y0), (m, y0 + 1.2 * MM), (p, y1 - .6 * MM), (p, y1)], color=GREY, width=0.13 * MM)
        text(l[0], p, y2, LABEL, "Bold")
        for i, t in enumerate(l[1:]): text(t, p, y2 + (4.6 + 3.9 * i) * MM, SMALL)
    y3 = H + 30 * MM; page.draw_line((0, y3), (W, y3), color=INK, width=0.18 * MM); last = d["x"][0]
    edges = sorted({e for r in rows for e in r[1:]})
    near = lambda v: min(edges, key=lambda e: abs(e - v))
    pl = [(n, near(p), near(q)) for n, p, q in d["places"]]
    pb = [max(size(n, LABEL), size("%.2f" % (q - p), LABEL)) for n, p, q in pl]; pp = spread([(X(p) + X(q)) / 2 for _, p, q in pl], pb, 0, W, 3 * MM)
    for (n, p, q), c in zip(pl, pp):
        for e in (p, q): page.draw_line((min(max(X(e), .2), W - .2), y3 - 1.6 * MM), (min(max(X(e), .2), W - .2), y3 + 1.6 * MM), color=INK, width=0.18 * MM)
        text("%.2f" % (q - p), c, y3 + 6.4 * MM, LABEL, "Bold"); text(n, c, y3 + 11.6 * MM, LABEL)
        if abs(p - last) > 0.005: print("FLAG gap in the places at", last, p)
        last = q
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True); doc.save(a.out, garbage=3, deflate=True)
    page.get_pixmap(dpi=170).save(os.path.splitext(a.out)[0] + ".png")
    for r in rows: print("%-9s %7.2f to %7.2f  %6.2f m" % (r[0], r[1], r[2], r[2] - r[1]))
    print("RESULT %d widths, sum %.2f m of %.2f, %.0f x %.0f mm at 1:%d -> %s" % (len(rows), sum(r[2] - r[1] for r in rows), d["x"][1] - d["x"][0], W / MM, (H + TAB) / MM, d["scale"], a.out))


if __name__ == "__main__":
    main()
