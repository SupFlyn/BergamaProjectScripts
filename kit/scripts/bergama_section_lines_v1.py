"""bergama_section_lines_v1.py: the section lines as one layer for the masterplan, one style for every plan (Aras, 25 Dec 2026: "Section lines should be
like this in sense of being apparent, thin, straight, but should have arrow to facing direction in the both ends").

python bergama_section_lines_v1.py --out DIR [--print master_print.pdf]
Reads kit/Data: section_lines.json (lines + viewing direction), section_line_style_v1.json (the style + how far each section is drawn), masterplan_place_v1.json.
Writes section_lines_layer.svg (same artboard as the masterplan, put it on top) and, with --print, pictures of the masterplan with the lines.
Works when it prints 12 lines and RESULT ok: every arrow is checked to be square to its line and on the side the section looks to,
and the two lines of every area to be square to each other."""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
opt = lambda k: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else None
data = lambda n: json.load(open(os.path.join(HERE, "..", "Data", n), encoding="utf-8"))
SL, ST, PL = data("section_lines.json"), data("section_line_style_v1.json"), data("masterplan_place_v1.json")
A, B, C, D, E, F = PL["matrix"]
DET = A * D - B * C
M = math.sqrt(abs(DET))                                             # metres per unit of the masterplan
OUT = opt("--out") or os.path.join(("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama")), "output", "section_lines")


def unit(p):
    """survey metres -> units of the masterplan"""
    x, y = p[0] - E, p[1] - F
    return (D * x - C * y) / DET, (A * y - B * x) / DET


def marks():
    """per section: the line, two arrow stems with heads, two places for the name"""
    out, bad = {}, []
    half = ST["name_m"] * 2.05, ST["name_m"] / 2                    # half the width and height of a name
    for k, (t0, t1) in dict(ST["drawn_m"], **ST["mark_m"]).items():
        (ax, ay), (bx, by) = SL["lines"][k]
        n = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / n, (by - ay) / n
        lx, ly = SL["look"][k]
        side = 1 if ux * ly - uy * lx > 0 else -1
        vx, vy = -uy * side, ux * side                              # square to the line, to the side the section looks to
        if vx * lx + vy * ly < 0.99:
            bad.append(k)
        at = lambda t, v: unit((ax + ux * t + vx * v, ay + uy * t + vy * v))
        s, h, w = ST["stem_m"], ST["head_m"], ST["head_width_m"] / 2
        out[k] = {"path": [at(t0, s), at(t0, 0), at(t1, 0), at(t1, s)],
                  "heads": [[at(t, s + h), at(t - w, s - 0.1), at(t + w, s - 0.1)] for t in (t0, t1)],
                  "names": []}
        for i, (t, d) in enumerate(((t0, -1), (t1, 1))):            # the name stands beyond the end of the line, away from the arrow, or right behind the arrow
            o, e = unit((ax, ay)), unit((ax - vx, ay - vy) if [k, i] in ST["name_on_the_back"] else (ax + ux * d - vx, ay + uy * d - vy))
            gx, gy = (e[0] - o[0]) * M, (e[1] - o[1]) * M
            gn = math.hypot(gx, gy)
            gx, gy = gx / gn, gy / gn
            far = min(half[0] / max(abs(gx), 1e-6), half[1] / max(abs(gy), 1e-6)) + ST["name_off_m"]
            x, y = at(t, 0)
            out[k]["names"].append((x + gx * far / M, y + gy * far / M))
    return out, bad


def main():
    os.makedirs(OUT, exist_ok=True)
    m, bad = marks()
    w, fs, col = ST["line_m"] / M, ST["name_m"] / 0.716 / M, "#" + ST["colour"]
    P = lambda q: " ".join("%.2f,%.2f" % v for v in q)
    body = []
    for k, q in m.items():
        body.append('<g id="section_%s"><polyline points="%s" fill="none" stroke="%s" stroke-width="%.3f" stroke-linejoin="miter"/>%s%s</g>' % (
            k, P(q["path"]), col, w, "".join('<polygon points="%s" fill="%s"/>' % (P(h), col) for h in q["heads"]),
            "".join('<text x="%.2f" y="%.2f" font-family="Arial" font-weight="bold" font-size="%.2f" text-anchor="middle" fill="%s" stroke="#fff" stroke-width="%.2f" paint-order="stroke">%s</text>'
                    % (x, y + fs * 0.358, fs, col, fs * 0.16, k) for x, y in q["names"])))
    W, H = PL["artboard"]
    open(os.path.join(OUT, "section_lines_layer.svg"), "w", encoding="utf-8").write(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %s %s" width="%s" height="%s"><g id="section_lines">\n%s\n</g></svg>' % (W, H, W, H, "\n".join(body)))
    print("%d lines, %.1f m wide, arrows checked against the viewing direction" % (len(m), ST["line_m"]))
    if opt("--print"):
        import fitz
        doc = fitz.open(opt("--print"))
        pg = doc[0]
        z = pg.rect.width / W
        c = tuple(int(ST["colour"][i:i + 2], 16) / 255 for i in (0, 2, 4))
        ff = next(f for f in ("C:/Windows/Fonts/arialbd.ttf", "/Library/Fonts/Arial Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf") if os.path.isfile(f))
        font = fitz.Font(fontfile=ff)
        pt = lambda v: fitz.Point(v[0] * z, v[1] * z)
        pg.wrap_contents()
        for k, q in m.items():
            pg.draw_polyline([pt(v) for v in q["path"]], color=c, width=w * z)
            for h in q["heads"]:
                pg.draw_polyline([pt(v) for v in h], color=c, fill=c, width=0.01, closePath=True)
            for x, y in q["names"]:
                o = fitz.Point(x * z - font.text_length(k, fs * z) / 2, (y + fs * 0.358) * z)
                kw = dict(fontsize=fs * z, fontname="FB", fontfile=ff)
                pg.insert_text(o, k, color=(1, 1, 1), fill=(1, 1, 1), render_mode=2, border_width=0.16, **kw)
                pg.insert_text(o, k, color=c, **kw)
        for name, box, width in ST["pictures"]:
            r = fitz.Rect(*[v * z for v in box])
            pg.get_pixmap(matrix=fitz.Matrix(width / r.width, width / r.width), clip=r).save(os.path.join(OUT, name + ".jpg"), jpg_quality=90)
            print("picture", name)
    ang = lambda k: math.atan2(SL["lines"][k][1][1] - SL["lines"][k][0][1], SL["lines"][k][1][0] - SL["lines"][k][0][0])
    for q in sorted({k[:2] for k in m}):                            # Aras's rule: the two lines of an area are square to each other
        if abs(math.cos(ang(q + "-A") - ang(q + "-B"))) > 0.02:
            bad.append(q + "-A and " + q + "-B are not square to each other")
    print("RESULT ok" if not bad and len(m) == 12 else "FLAG check " + ", ".join(bad))


if __name__ == "__main__":
    main()
