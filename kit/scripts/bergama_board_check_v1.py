# -*- coding: utf-8 -*-
"""Bergama BOARD CHECK v1 (23 Dec 2026): run on every board or drawing PDF before it is published.

Lists what breaks the two fixed tables of the Final Review boards:
  texts    printed capital height under the smallest size, or not one of the sizes in kit/Data/text_sizes_v1.json
  colours  fill or line colours that are not in kit/Data/element_pens_v7.json (pictures are not checked)
           a darker shade of a table colour is the shaded side of a 3D drawing: told as NOTE, not counted
Sizes are true printed mm, so the PDF page must have its real size (A0 = 841 x 1189 mm).
Run:   py -3 bergama_board_check_v1.py <file.pdf> [--pages 1,2]
Works: the log ends "RESULT ok" or "RESULT n texts, m colours to fix".
"""
import collections, json, os, sys
import pymupdf as fitz

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "Data")
MM = 25.4 / 72
CAP = 0.716                       # capital height / font size, Arial
TOL_MM = 0.15                     # same size when it differs less than this
TOL_RGB = 3                       # same colour when every channel differs 3 of 255 at most


def load(n):
    with open(os.path.join(DATA, n), encoding="utf-8") as f:
        return json.load(f)


def table_colours():
    out = {"000000", "FFFFFF"}
    for e in load("element_pens_v7.json")["elements"]:
        out.update(e["fill"])
        if e["line"]:
            out.add(e["line"])
    return [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in out]


def shade_of(c, cols):
    """the table colour that c is a darker shade of (same mix, 45 to 97 % as bright), or None"""
    for q in cols:
        k = sum(c) / (sum(q) or 1)
        if 0.45 <= k <= 0.97 and q != (255, 255, 255) and all(abs(c[i] - k * q[i]) <= TOL_RGB for i in range(3)):
            return "%02X%02X%02X" % q, k
    return None


def tint_of(c, cols):
    """the table colour that c is a paler tint of (mixed with white, water or timber shown as background), or None"""
    for q in cols:
        w = 255 * 3 - sum(q)
        if max(q) - min(q) > 12 and w:
            k = (255 * 3 - sum(c)) / w
            if 0.3 <= k <= 0.97 and all(abs(c[i] - (255 - k * (255 - q[i]))) <= 2 for i in range(3)):
                return "%02X%02X%02X" % q, k
    return None


def main():
    path = [a for a in sys.argv[1:] if a.lower().endswith(".pdf")][0]
    pages = sys.argv[sys.argv.index("--pages") + 1].split(",") if "--pages" in sys.argv else None
    sizes = sorted(s["min_mm"] for s in load("text_sizes_v1.json")["sizes"] if s["min_mm"])
    cols = table_colours()
    doc = fitz.open(path)
    nt = nc = 0
    for i, p in enumerate(doc):
        if pages and str(i + 1) not in pages:
            continue
        print("PAGE %d  %.0f x %.0f mm" % (i + 1, p.rect.width * MM, p.rect.height * MM))
        small, odd = collections.defaultdict(list), collections.defaultdict(list)
        for b in p.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                for s in l["spans"]:
                    t = s["text"].strip()
                    if not t:
                        continue
                    h = s["size"] * CAP * MM
                    at = "%s (%.0f, %.0f)" % (t[:24], s["bbox"][0] * MM, s["bbox"][1] * MM)
                    if h < sizes[0] - TOL_MM:
                        small[round(h, 1)].append(at)
                    elif min(abs(h - q) for q in sizes) > TOL_MM and h < sizes[-1]:
                        odd[round(h, 1)].append(at)
        for name, g in (("under %.1f mm" % sizes[0], small), ("not a table size", odd)):
            for h in sorted(g):
                print("  FLAG text %s: %.1f mm, %d x, e.g. %s" % (name, h, len(g[h]), "; ".join(g[h][:2])))
                nt += len(g[h])
        bad = collections.Counter()
        for d in p.get_drawings():
            if not d["rect"].intersects(p.rect):      # outside the sheet, cut off in print
                continue
            for c in (d.get("fill"), d.get("color")):
                if c is None:
                    continue
                c = tuple(int(round(v * 255)) for v in c)
                if not any(max(abs(c[k] - q[k]) for k in range(3)) <= TOL_RGB for q in cols):
                    bad["%02X%02X%02X" % c] += 1
        for c in list(bad):
            rgb = tuple(int(c[k:k + 2], 16) for k in (0, 2, 4))
            q = shade_of(rgb, cols)
            t = None if q else tint_of(rgb, cols)
            if t:
                print("  NOTE colour %s: %d shapes, %s at %.0f %%, paler tint" % (c, bad.pop(c), t[0], 100 * t[1]))
            if q:
                print("  NOTE colour %s: %d shapes, %s at %.0f %%, shaded side" % (c, bad.pop(c), q[0], 100 * q[1]))
        for c, n in bad.most_common(12):
            print("  FLAG colour %s: %d shapes" % (c, n))
        if len(bad) > 12:
            print("  FLAG colour: %d more colours" % (len(bad) - 12))
        nc += len(bad)
    print("RESULT ok" if not nt and not nc else "RESULT %d texts, %d colours to fix" % (nt, nc))


if __name__ == "__main__":
    main()
