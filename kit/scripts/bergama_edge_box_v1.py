# -*- coding: utf-8 -*-
"""bergama_edge_box_v1.py (23 Dec 2026): one finished stream edge block as a PDF for its box on the concept sheet A0-2, with the labels in the
board's letter size. Reads the labelled SVG of bergama_edge_labels_v1.py (picture, label words, the points they mean); nothing is written into the picture.
  python bergama_edge_box_v1.py --svg b1_seating_steps.svg --out stream_edge_block_1.pdf [--box 152.2x141] [--size drawing_label]
Every label stands on its own dotted line; no label crosses another label or its line. White edges of the picture are cut off, so the block is as large as the box allows.
Works when the PDF is written and the log has no FLAG. Needs numpy, pillow, pymupdf."""
import base64, html, io, itertools, json, os, re, sys

import numpy as np
import pymupdf as fitz
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
MM, CAP, INK = 72 / 25.4, 0.716, (0.09, 0.086, 0.078)
T = {q["key"]: q["min_mm"] for q in json.load(open(os.path.join(HERE, "..", "Data", "text_sizes_v1.json"), encoding="utf-8"))["sizes"]}
FONT = next(p for p in (r"C:\Windows\Fonts\arial.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf") if os.path.isfile(p))


def rows_of(L, w):
    """[line x, words x0, x1, row, text, side]: the arrangement with the fewest rows. side 1 / -1 = words right / left of the line, 0 = over its end"""
    best = None
    for sides in itertools.product((1, -1, 0), repeat=len(L)):
        S = []
        for (t, x, n), q in zip(L, sides):
            a = x + 1.5 if q == 1 else x - 1.5 - n if q == -1 else min(max(x - n / 2, 0), w - n)
            S.append([x, a, a + n, 0, t, q])
        if any(q[1] < 0 or q[2] > w for q in S):
            continue
        over = [(i, j) for i, a in enumerate(S) for j, b in enumerate(S) if i != j and a[1] - 1 < b[0] < a[2] + 1]     # words i reach over line j: i stands further out
        near = [(i, j) for i, a in enumerate(S) for j, b in enumerate(S) if i < j and a[1] < b[2] + 3 and a[2] > b[1] - 3]
        for _ in range(4 * len(S)):
            moved = False
            for i, j in over:
                if S[i][3] <= S[j][3]:
                    S[i][3], moved = S[j][3] + 1, True
            for i, j in near:
                if S[i][3] == S[j][3]:
                    S[j if (i, j) not in over else i][3] += 1
                    moved = True
            if not moved:
                break
        else:
            continue                                                 # two labels reach over each other's line
        cost = (max(q[3] for q in S), sum(q[3] for q in S), sum((1, 3, 2)[(1, 0, -1).index(q)] for q in sides))
        if best is None or cost < best[0]:
            best = (cost, S)
    if L and best is None:
        print("FLAG no arrangement for %s" % ", ".join(q[0] for q in L))
    return best[1] if best else []


def main():
    s = open(arg("--svg"), encoding="utf-8").read()
    im = Image.open(io.BytesIO(base64.b64decode(re.search(r"base64,([^\"]+)", s).group(1)))).convert("RGB")
    at = re.findall(r'<path d="M([\d.-]+) ([\d.-]+)V([\d.-]+)"', s)
    words = [html.unescape(t) for t in re.findall(r"<text[^>]*>([^<]*)</text>", s)]
    if len(at) != len(words):
        raise SystemExit("STOP %d lines, %d labels in the SVG" % (len(at), len(words)))
    W, H = [float(v) for v in arg("--box", "152.2x141").split("x")]
    size = T[arg("--size", "drawing_label")]
    a = np.asarray(im).min(2) < 244
    xs, ys = np.flatnonzero(a.sum(0) > 3), np.flatnonzero(a.sum(1) > 3)
    x0, x1, y0, y1 = xs[0], xs[-1] + 1, ys[0], ys[-1] + 1
    q = a[y0:y1, x0:x1]
    first, last = np.where(q.any(0), q.argmax(0), y1 - y0), np.where(q.any(0), y1 - y0 - q[::-1].argmax(0), 0)
    F, step = fitz.Font(fontfile=FONT), size * 1.75
    fs = size / CAP * MM
    k = (W - 2) / (x1 - x0)
    for _ in range(40):                                              # smaller until picture and label rows fit the height
        m = (W - (x1 - x0) * k) / 2
        up, dn = [], []
        for t, (x, y, v) in zip(words, at):
            (up if float(v) < float(y) else dn).append((t, m + (float(x) - x0) * k, F.text_length(t, fs) / MM))
        up, dn = rows_of(up, W), rows_of(dn, W)
        col = lambda q: slice(max(0, int((q[1] - 2 - m) / k)), max(1, int((q[2] + 2 - m) / k)))      # picture columns under the words
        eu = min([min(first[col(q)], default=y1 - y0) * k + q[3] * step for q in up], default=0)      # edge the rows are counted from: free of the picture under every word
        ed = max([max(last[col(q)], default=0) * k - q[3] * step for q in dn], default=(y1 - y0) * k)
        hu, hd = (max(0, (1 + max(q[3] for q in up)) * step - eu) if up else 0), (max(0, ed + (1 + max(q[3] for q in dn)) * step - (y1 - y0) * k) if dn else 0)
        if hu + hd + (y1 - y0) * k + 2 <= H:
            break
        k *= 0.98
    else:
        print("FLAG the labels do not fit the box")
    d = fitz.open()
    p = d.new_page(width=W * MM, height=H * MM)
    top = (H - hu - hd - (y1 - y0) * k) / 2 + hu                      # y of the picture's upper edge
    buf = io.BytesIO()
    im.crop((x0, y0, x1, y1)).save(buf, "JPEG", quality=95)
    p.insert_image(fitz.Rect(m * MM, top * MM, (m + (x1 - x0) * k) * MM, (top + (y1 - y0) * k) * MM), stream=buf.getvalue())
    y_of = {t: top + (float(y) - y0) * k for t, (_, y, _) in zip(words, at)}
    for g, sgn, edge in ((up, -1, top + eu), (dn, 1, top + ed)):
        for x, a_, _b, r, t, side in g:
            base = edge - r * step - 1.5 if sgn < 0 else edge + r * step + size + 2.0
            y = y_of[t]
            p.draw_line((x * MM, y * MM), (x * MM, (base - (size / 2 if side else size * (sgn > 0) - size * 0.3 * sgn)) * MM), color=INK, width=0.3 * MM, dashes="[0 %.2f] 0" % (0.9 * MM), lineCap=1)
            p.draw_circle((x * MM, y * MM), 0.75 * MM, color=INK, fill=(1, 1, 1), width=0.25 * MM)
            p.insert_text((a_ * MM, base * MM), t, fontsize=fs, fontname="ar", fontfile=FONT, color=INK)
    d.save(arg("--out"), garbage=4, deflate=True)
    print("%s: %d labels, picture %.0f mm wide, %.0f dpi" % (os.path.basename(arg("--out")), len(up) + len(dn), (x1 - x0) * k, 25.4 / k))


if __name__ == "__main__":
    main()
