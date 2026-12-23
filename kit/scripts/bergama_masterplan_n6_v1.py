# -*- coding: utf-8 -*-
"""Bergama masterplan: one-building N6 (v115) in place of the two old N6 buildings, v1 (23 Dec 2026). Python 3 + Pillow,
runs outside Archicad and Illustrator.

Aras 23 Dec 2026 12:12 UTC ("Can you do that please ?"): put the v115 outline into the masterplan. His SVG is only read; the
result is a NEW file. Only the group "aras" (his two old N6 roof pictures + their arrow) changes: it is kept in the file as
the hidden group "aras_old_two_buildings" and the new group "aras" is written in its place. Every other byte stays the same.
Look = his own: base fill as under the hub roofs (#0a4559) and his own N6 roof picture (its dark and its light slope) clipped
to the real roof planes, with his ridge line colour. Nothing else is drawn; what the roof overlaps is only listed in the log.

  py -3 bergama_masterplan_n6_v1.py --svg <masterplan.svg> --outline <n6_v115_outline.json> [--place drawn|model] [--out F]
outline json (metres, building file coordinates): {"plates": [{"pts": [[x, y], ...], "shade": "dark" | "light"}, ...]}
--place drawn : mirrored (x -> -x), downstream end and hill side edge of the roof on those edges of the lab he drew (DRAWN)
--place model : where the Archicad site file has it (MODEL: origin, rotation), not mirrored
"""
import base64, io, json, math, os, re, sys, time

VERSION = "v1"
U = 0.45690                                                              # m per SVG unit (from MATRIX)
MATRIX = [0.294267, -0.349519, -0.349519, -0.294267, 29777.877790, 32932.214745]   # SVG -> survey, MasterplanBase v1.25
DRAWN = (5611.7, 363.2)          # SVG: right and upper edge of the main roof in his lab picture (measured in his file)
MODEL = (31025.194, 31152.807, 310.100)                                  # survey origin + rotation of the N6 link
DARK, LIGHT = (66, 40, 280, 385), (296, 40, 444, 245)                    # px boxes in his lab roof picture: one slope each


def arg(k, d=None):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d


def s2v(x, y):
    a, b, c, d, e, f = MATRIX
    x, y, t = x - e, y - f, a * d - b * c
    return (d * x - c * y) / t, (-b * x + a * y) / t


def main():
    from PIL import Image
    src, outl, place = arg("--svg"), arg("--outline"), arg("--place", "drawn")
    if not src or not outl:
        sys.exit("give --svg and --outline (see the header)")
    out = arg("--out", os.path.splitext(src)[0] + "_N6v115.svg")
    if os.path.abspath(out) == os.path.abspath(src):
        sys.exit("STOP: the output would replace his own file")
    plates = json.load(open(outl, encoding="utf-8"))["plates"]
    k = 1.0 / math.hypot(MATRIX[0], MATRIX[1])                            # SVG units per m
    xs, ys = [p[0] for q in plates for p in q["pts"]], [p[1] for q in plates for p in q["pts"]]
    if place == "drawn":
        def to(p):
            return DRAWN[0] - k * (p[0] - min(xs)), DRAWN[1] + k * (max(ys) - p[1])
    else:
        c, s = math.cos(math.radians(MODEL[2])), math.sin(math.radians(MODEL[2]))

        def to(p):
            return s2v(MODEL[0] + c * p[0] - s * p[1], MODEL[1] + s * p[0] + c * p[1])
    raw = open(src, "rb").read()
    i = raw.index(b'<g id="aras"')
    if raw.count(b'<g id="aras"') != 1:
        sys.exit("STOP: the masterplan has more than one group 'aras'")
    j = raw.index(b"</g>", i) + 4                                          # his group holds no inner group
    old = raw[i:j]
    if old.count(b"<g") != 1:
        sys.exit("STOP: group 'aras' has inner groups; look at the file first")
    pics = re.findall(rb'<image ([^>]*?)xlink:href="data:image/png;base64,([^"]+)"', old)
    lab = next(q for q in pics if b"scale(-" in q[0])                      # his mirrored lab picture
    sx, sy = [abs(float(v)) for v in re.search(rb"scale\((-?[\d.]+) ([\d.]+)\)", lab[0]).groups()]
    im = Image.open(io.BytesIO(base64.b64decode(re.sub(rb"\s", b"", lab[1])))).convert("RGBA")
    tex = {}
    for nm, bx in (("dark", DARK), ("light", LIGHT)):
        t = im.crop(bx)
        if t.getextrema()[3][0] < 255:
            sys.exit("STOP: the %s texture box touches the edge of his roof picture" % nm)
        b = io.BytesIO()
        t.convert("RGB").save(b, "JPEG", quality=92)
        tex[nm] = (t.size, base64.b64encode(b.getvalue()).decode())
    f = lambda pts: " ".join("%.4f %.4f" % to(p) for p in pts)
    g = ['<g id="aras" data-name="N6 v115 one building">']
    for n, q in enumerate(plates):
        P = [to(p) for p in q["pts"]]
        x0, x1 = min(p[0] for p in P), max(p[0] for p in P)
        y0, y1 = min(p[1] for p in P), max(p[1] for p in P)
        (w, h), b64 = tex[q["shade"]]
        g.append('<polygon id="n6_base_%d" points="%s" fill="#0a4559"/>' % (n + 1, f(q["pts"])))
        g.append('<clipPath id="n6_clip_%d"><polygon points="%s"/></clipPath><g id="n6_roof_%d" clip-path="url(#n6_clip_%d)">' % (
            n + 1, f(q["pts"]), n + 1, n + 1))
        yy = y0
        while yy < y1:
            xx = x0
            while xx < x1:
                g.append('<image width="%d" height="%d" transform="translate(%.4f %.4f) scale(%.6f %.6f)" '
                         'xlink:href="data:image/jpeg;base64,%s"/>' % (w, h, xx, yy, sx, sy, b64))
                xx += w * sx
            yy += h * sy
        g.append("</g>")
        g.append('<polygon id="n6_line_%d" points="%s" fill="none" stroke="#bf8080" stroke-miterlimit="10" stroke-width=".21"/>' % (
            n + 1, f(q["pts"])))
    g.append("</g>")
    hid = old.replace(b'<g id="aras"', b'<g id="aras_old_two_buildings" display="none"', 1)
    open(out, "wb").write(raw[:i] + hid + b"\n    " + "\n      ".join(g).encode() + raw[j:])
    ar = lambda P: abs(sum(P[a][0] * P[(a + 1) % len(P)][1] - P[(a + 1) % len(P)][0] * P[a][1] for a in range(len(P)))) / 2.0
    print("%s: N6 roof %d planes, %.0f m2 in plan, place %s" % (VERSION, len(plates), sum(ar(q["pts"]) for q in plates), place))
    o = to((0.0, 0.0))
    a, b, c, d, e, h = MATRIX
    print("building zero: SVG %.2f, %.2f = survey %.3f, %.3f" % (o[0], o[1], a * o[0] + c * o[1] + e, b * o[0] + d * o[1] + h))
    print("wrote %s (%d B; his file %d B, not changed)" % (out, os.path.getsize(out), len(raw)))


if __name__ == "__main__":
    main()
