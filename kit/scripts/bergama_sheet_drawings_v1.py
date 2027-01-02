# -*- coding: utf-8 -*-
"""bergama_sheet_drawings_v1.py (2 Jan 2027): turns the plans and elevations that Archicad published (vector PDF, 1:200, one PDF per drawing, positions.json
beside them) into drawings for the A0 sheets: pens and fills of kit/Data/element_pens_v7.json, cropped round the building, with room names,
entrances, section marks, viewpoints, dimensions, material names, levels, title, scale bar and north arrow. Nothing is moved or scaled.
"as_is": true in a drawing = the Archicad plan stays as it is (its own colours, texts, axes, dimensions, levels); only the crop and the notes are added.
  python bergama_sheet_drawings_v1.py kit/Data/sheet_drawings_n6.json --in DIR --out DIR [--only plan_0,east]
Works when the last line says RESULT ok. Needs PyMuPDF, numpy, scipy."""
import json, math, os, re, sys
import numpy as np
import pymupdf as fitz
from scipy import ndimage as nd
from shapely import affinity
from shapely.geometry import Polygon, Point
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bergama_sheet_notes_v1 as N
MM, T, FLAGS = N.MM, N.T, N.FLAGS
arg, rgb, INK, GREY = N.arg, N.rgb, N.INK, N.GREY
J = json.load(open(sys.argv[1], encoding="utf-8")); SRC, OUT = arg("--in"), arg("--out"); os.makedirs(OUT, exist_ok=True)
POS = json.load(open(os.path.join(SRC, "positions.json"), encoding="utf-8")); POS = POS.get("files") or POS["drawings"]
val = lambda e, a: e["model"][a] if "model" in e else e["model_m"][a] if "model_m" in e else e["height"] if a == "z" else e[J["coord"] % a]
PENS = J.get("pens_ready")                                                              # the Archicad file already has the pens of the sheets
_fill = N.fill; N.fill = lambda k: rgb(k) if re.fullmatch("[0-9A-F]{6}", k) else _fill(k)
TONE = {k: N.fill(v) for k, v in J["tones"].items()}                                  # fill of the zones in the Archicad file -> room tone of the sheet
MID, SOFT = rgb("7B7C79"), rgb("B4B4B4")
hx = lambda c: "%02X%02X%02X" % tuple(round(v * 255) for v in c)
to = lambda c, k, w=(1, 1, 1): tuple(a * k + b * (1 - k) for a, b in zip(c, w))       # k = share of the colour that stays
grey = lambda c: (.3 * c[0] + .59 * c[1] + .11 * c[2],) * 3


def plan(lay, line, c, w):
    """colour and width (mm) in a plan; None = not drawn"""
    h = hx(c)
    if lay.startswith("Drawing"): return None
    if not line and (lay.split(" - ")[0] + ":" + h) in J.get("swap", {}): return (rgb(J["swap"][lay.split(" - ")[0] + ":" + h]), 0)
    if PENS and "Roof" in lay: return (MID, .09) if line else (c, 0)
    if PENS and not lay.startswith("Site") and "Zone" not in lay and "Furniture" not in lay: return (c, w if line else 0)
    if lay.startswith("Site"):
        if "Trees" in lay: return (rgb("828C7F"), .09) if line else (rgb("DDE2D8"), 0)
        if line: return (to(grey(c), .6), .09)
        if h == "FFFFFF" and "Furniture" in lay: return (rgb("EDEFEA"), 0)
        return (to(c, .62), 0)
    if "Zone" in lay:
        if not line and h not in TONE and "no tone for zone colour " + h not in FLAGS: FLAGS.append("no tone for zone colour " + h)
        return None if line else (TONE.get(h, c), 0)
    if "Ceiling" in lay: return None
    if "Slab" in lay: return (SOFT, .13) if line else (c, 0)
    if "Bearing" in lay or "Partition" in lay:
        if not line: return (INK, 0) if h in J["wall_fill"] else (c, 0)
        if h in ("FF6600",): return (MID, .13)
        if h in J["hatch"]: return None
        if h in ("A80F02", "FD4435"): return (rgb("8A6646"), .18)
        return (INK, .13) if h == "000000" else (SOFT, .09)
    if "Column" in lay: return (INK, .13) if line else (INK, 0)                         # cut columns, black as the cut walls
    if "Stair" in lay: return (MID, .13) if line else ((1, 1, 1), 0)
    if "People" in lay: return (MID, .09) if line else ((1, 1, 1), 0)
    if line: return (rgb("8E8F8C"), .1)                                              # furniture, equipment
    return ((1, 1, 1), 0)


def elevation(lay, line, c, w):
    h = hx(c)
    if lay.startswith("Drawing"): return None
    if not line and "*:" + h in J.get("swap", {}) and "Trees" not in lay: return (rgb(J["swap"]["*:" + h]), 0)
    if PENS and "Trees" in lay: return (rgb("C3CCB2"), .05) if line else (rgb("E4EAD3"), 0)
    if "Houses" in lay: return (SOFT, .07) if line else (to(c, .35), 0)
    if "People" in lay: return None if line else (rgb("3A3835"), 0)
    if "Trees" in lay: return None if line else (to(c, .34), 0)
    if lay.startswith("Site"): return (to(grey(c), .7), .07) if line else (to(c, .6), 0)
    if line:
        if "Furniture" in lay or "Equipment" in lay: return (rgb("A9AAA7"), .07)
        if "Zone" in lay: return None
        return (MID, .1 if h == "FF6600" else .13)
    if "Furniture" in lay or "Equipment" in lay: return (to(c, .5), 0)
    lo, hi = min(c), max(c)
    if hi - lo < .02: return (to(rgb("F3F0EA"), 1) if lo > .7 else to(c, .8), 0)      # plaster and concrete white, as in the renders
    return (c, 0)


num = re.compile(rb"^-?[\d.]+(?: -?[\d.]+)* (m|l|c|re)$")


def open_(f):
    """the PDF with English layer names: "layers" of the json translates the names of an Archicad file with Turkish layers"""
    d = fitz.open(f)
    for x, v in d.get_ocgs().items():
        if v["name"] in J.get("layers", {}): d.xref_set_key(x, "Name", fitz.get_pdf_str(J["layers"][v["name"]]))
    return d if not J.get("layers") else fitz.open("pdf", d.tobytes())


def recolour(doc, style, box, names, only=None, skip=None):
    """box = crop in mm from the lower left corner"""
    page = doc[0]; x = page.get_contents()[0]; out, stack, q, drop = [], [], None, 0
    oc = {}
    for key, ref in re.findall(r"/(oc\d+) (\d+) 0 R", doc.xref_object(int(doc.xref_get_key(page.xref, "Resources")[1].split()[0]) if doc.xref_get_key(page.xref, "Resources")[0] == "xref" else page.xref)): oc[key] = names[int(ref)]
    if not oc:
        r = doc.xref_get_key(int(doc.xref_get_key(page.xref, "Resources")[1].split()[0]), "Properties")
        t = doc.xref_object(int(r[1].split()[0])) if r[0] == "xref" else r[1]
        oc = {k: names[int(v)] for k, v in re.findall(r"/(oc\d+)\s+(\d+) 0 R", t)}
    stats = {}; seg, wall, tops = [], [], []; hp = page.rect.height / MM; box = (box[0], hp - box[3], box[2], hp - box[1])      # the stream counts y from the top
    def leaf(b):
        nonlocal drop
        lay = next((s for s in reversed(stack) if s), None)
        if any(s.endswith(b"BT") or s == b"BT" for s in b): return                     # words of the Archicad file: step numbers, appliance letters
        if lay is None:
            if PENS:                                                                   # frame, level lines and scale bar of the Archicad sheet; its floor fills stay
                if sum(1 for s in b if num.match(s)) > 15 and any(s in (b"f", b"f*") for s in b): out.extend(b); return     # cut ground: white cover and its edge
                col = next((s for s in b if s.endswith(b" rg")), None); c = tuple(float(a) for a in col.split()[:3]) if col else (0, 0, 0)
                if max(c) - min(c) < .1 or max(c) < .7: return
                out.extend(b"%.3f %.3f %.3f rg" % to(c, 1 if hx(c) == "EBC8A8" else .62) if s is col else s for s in b); return
            out.extend(b); return
        if (only and only not in lay) or (skip and skip in lay): return
        P = [s for s in b if num.match(s)]
        v = np.array([float(a) for s in P for a in s.split()[:-1]]).reshape(-1, 2)
        if len(v) and (v[:, 0].max() < box[0] or v[:, 0].min() > box[2] or v[:, 1].max() < box[1] or v[:, 1].min() > box[3]): drop += 1; return
        line = any(s == b"S" for s in b); col = next((s for s in b if s.endswith(b" RG" if line else b" rg")), None)
        if col is None: out.extend(b); return
        c = tuple(float(a) for a in col.split()[:3]); wid = next((float(s[:-2]) for s in b if s.endswith(b" w")), 0)
        r = style(lay, line, c, wid)
        k = (lay, "line" if line else "fill", hx(c)); stats[k] = stats.get(k, 0) + 1
        if r is None: return
        h_ = hx(c)
        if line and h_ == "FF6600" and style is elevation and len(v) == 2:
            a, e = v
            if min(abs(a - e)) > .05: return                                          # lines that show how a window opens: not drawn at 1:200
        if line and h_ == "FF6600" and len(v) == 2: seg.append((*v.min(0), *v.max(0)))
        if not line and style is plan and r[0] == INK: wall.append((len(out) + b.index(col), *v.min(0), *v.max(0)))
        if "Shell" in lay and len(v): tops.append(v[:, 1].min())
        cs = b"%.3f %.3f %.3f " % r[0]
        for s in b:
            out.append(cs + (b"RG" if line else b"rg") if s is col else b"%.3f w" % r[1] if s.endswith(b" w") else s)
    for s in doc.xref_stream(x).replace(b"\n", b"\r").split(b"\r"):
        s = s.strip()
        if s == b"q":
            if q is not None: out.extend(q)
            q = [s]
        elif s == b"Q" and q is not None:
            if q and q[0] == b"q": leaf(q + [s])
            else: leaf(q); out.append(s)                                               # first piece after BDC: its q stands before the BDC
            q = None
        elif s.endswith(b"BDC"):
            if q is not None: out.extend(q); q = None
            stack.append(oc.get(s.split()[1][1:].decode(), "")); out.append(s); q = []
        elif s == b"EMC":
            if q: leaf(q)
            q = None; stack.pop(); out.append(s)
        elif q is not None: q.append(s)
        else: out.append(s)
    if seg:                                                                            # the cover of a door or window opening has the wall's fill: it holds a frame line as long as itself
        S = np.array(seg); ls = np.maximum(S[:, 2] - S[:, 0], S[:, 3] - S[:, 1])
        for i, a, b, c, d in wall:
            l = max(c - a, d - b)
            if l > 1 and ((S[:, 0] > a - .07) & (S[:, 1] > b - .07) & (S[:, 2] < c + .07) & (S[:, 3] < d + .07) & (ls > .8 * l)).any(): out[i] = b"1 1 1 rg"
    stats["top"] = hp - min(tops) if tops else None
    doc.update_stream(x, b"\n".join(out))
    return stats


def zones(f):
    """outline of every zone fill, page mm from the upper left corner"""
    Z = []
    for g in open_(f)[0].get_drawings():
        if "Zone" not in (g.get("layer") or "") or g["fill"] is None: continue
        P, ring = None, []
        def close():
            nonlocal P, ring
            if len(ring) > 2: a = Polygon(ring).buffer(0); P = a if P is None else P.symmetric_difference(a)
            ring = []
        for it in g["items"]:
            if it[0] == "re": close(); a = it[1]; ring = [(a.x0, a.y0), (a.x1, a.y0), (a.x1, a.y1), (a.x0, a.y1)]; close(); continue
            if it[0] == "qu": close(); a = it[1]; ring = [tuple(a.ul), tuple(a.ur), tuple(a.lr), tuple(a.ll)]; close(); continue
            a, b = it[1], it[-1]
            if ring and math.dist(ring[-1], a) > .01: close()
            if not ring: ring = [tuple(a)]
            ring.append(tuple(b))
        close()
        if P is not None and P.area: Z += [affinity.scale(q, 1 / MM, 1 / MM, origin=(0, 0)) for q in (P.geoms if P.geom_type == "MultiPolygon" else [P])]
    return Z


def rooms(key, K, at):
    """name, area and page place of every room stamp"""
    d = fitz.open(os.path.join(SRC, K["texts"])); R = []; L = []
    for b in d[0].get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            t = "".join(s["text"] for s in l["spans"]).strip(); bb = l["bbox"]
            if l["spans"][0]["size"] > 5 and t: L.append((t, bb[0] / MM, (bb[1] + bb[3]) / 2 / MM, (bb[0] + bb[2]) / 2 / MM) if abs(l["dir"][1]) < .5 else (t, -bb[3] / MM + 1e4, (bb[0] + bb[2]) / 2 / MM + 1e4, -(bb[1] + bb[3]) / 2 / MM + 1e4))     # turned stamps: along and across the line
    for i, (t, x, y, mid) in enumerate(L):
        m = re.match(r"([\d.,]+) m.$", t)
        if m and not t.endswith(" m"):
            a = float(m[1]); up = [o for o in L if y - 9 < o[2] < y - 1 and (abs(o[1] - x) < 4 or abs(o[3] - mid) < 2) and not re.match(r"[\d.,/ -]+( m.?)?$", o[0])]
            n = min(up, key=lambda o: o[2])[0] if up else "?"
            R.append((n, a, x, y) if x < 5e3 else (n, a, y - 1e4, 1e4 - x))
    return R, d[0].rect.height / MM


def place_rooms(p, page, R, on_page, K, Z):
    """writes each name where the room is emptiest; regions = zone outlines of the file"""
    z = 5                                                                              # pixels per mm
    pm = page.get_pixmap(matrix=fitz.Matrix(z / MM, z / MM)); im = np.frombuffer(pm.samples, np.uint8).reshape(pm.height, pm.width, pm.n)[:, :, :3].astype(int)
    dark = im.max(2) < 70; im = im.copy(); used = set()
    todo = []
    for n, a, x, y in sorted(R, key=lambda r: r[1]):                                  # every stamp gets the free zone of its size nearest to it
        q = Point(x + 4, y - 3); c = [(abs(z_.area / 25 - a) / a * 30 + z_.distance(q) * 1.0, i) for i, z_ in enumerate(Z) if i not in used]
        d, i = min(c) if c else (99, -1)
        if d > 14: FLAGS.append("no zone for %s %.1f" % (n, a)); continue
        used.add(i); todo.append((n, a, x, y, Z[i]))
    for n, a, x, y, zone in todo:
        n = K.get("names", {}).get(n, n)
        if n in K.get("leave_out", []): continue
        x, y = on_page(x, y); big = a > 40
        found = None
        for words, hs in (([n, "%.1f m²" % a], (3.0, 2.5)), ([n, "%.1f m²" % a], (2.5, 2.3)), (n.replace(" + ", " +|").split("|") + ["%.1f m²" % a], (2.5, 2.3)), (n.split(" ") + ["%.1f m²" % a], (2.3, 2.0)), (n.split(" "), (2.0, 2.0)), ([n], (2.0, 2.0))):
            if words[0] and hs[0] == 3.0 and not big: continue
            hh = [hs[0]] * (len(words) - 1) + [hs[1]] if words[-1].endswith("m²") else [hs[0]] * len(words)
            W = max(N.F[0].text_length(t, h / N.CAP) for t, h in zip(words, hh)); H = sum(hh) + 1.3 * (len(hh) - 1)
            for rot in (0, 1):
                w, h = (H, W) if rot else (W, H)
                r = int((32 + 2.4 * math.sqrt(a)) * z); cx, cy = int((x + 4) * z), int((y - 1) * z); y0, x0 = max(cy - r, 0), max(cx - r, 0)
                sub, wl = im[y0:cy + r, x0:cx + r], dark[y0:cy + r, x0:cx + r]
                m = Image.new("L", sub.shape[1::-1]); dr = ImageDraw.Draw(m); uv = lambda c: [tuple((np.array(on_page(*e)) * z - (x0, y0)).tolist()) for e in c.coords]
                dr.polygon(uv(zone.exterior), fill=1); [dr.polygon(uv(h_), fill=0) for h_ in zone.interiors]
                room = (np.asarray(m) == 1) & ~wl; ok = nd.minimum_filter(room, size=(int((h + 1.0) * z), int((w + 1.0) * z)))
                if not ok.any(): continue
                base = np.median(sub[room], axis=0) if room.any() else np.array([255] * 3)
                ink = (np.abs(sub - base).max(2) > 24).astype(float); cost = nd.uniform_filter(ink, size=(int(h * z), int(w * z)))
                yy, xx = np.indices(cost.shape); far = np.hypot(yy - (cy - y0), xx - (cx - x0)) / z
                lim = 999; cost = np.where(ok & (far < lim), cost + .0012 * far + .12 * rot, 9)
                i = np.unravel_index(cost.argmin(), cost.shape)
                if cost[i] < 9 and (found is None or cost[i] + .05 * (found[6] != words) < found[0] - .12): found = (cost[i], (i[1] + x0) / z, (i[0] + y0) / z, w, h, rot, words, hh, tuple(base / 255))
            if found and found[0] < .22: break
        if n in K.get("at", {}):                                                       # place given by hand, model metres in the list
            words, hh = [n, "%.1f m²" % a], [2.5, 2.3]; q = on_page(*K["at"][n]); found = (1, *q, max(N.F[0].text_length(t, h / N.CAP) for t, h in zip(words, hh)), 6.1, 0, words, hh, (.84, .84, .84))
        if not found: FLAGS.append("no place for %s %.1f" % (n, a)); continue
        c, x, y, w, h, rot, words, hh, base = found
        if c > .1: p.g.draw_rect(fitz.Rect((x - w / 2 - .4) * MM, (y - h / 2 - .4) * MM, (x + w / 2 + .4) * MM, (y + h / 2 + .4) * MM), color=None, fill=base, fill_opacity=.82)
        o = -h / 2 if not rot else -w / 2
        for t, hc in zip(words, hh):
            fs = hc / N.CAP * MM; tw = N.F[0].text_length(t, hc / N.CAP); o += hc
            q = ((x + o) * MM, (y + tw / 2) * MM) if rot else ((x - tw / 2) * MM, (y + o) * MM)
            p.g.insert_text(q, t, fontsize=fs, fontname="N0", fontfile=N.FONT[0], color=INK, rotate=90 if rot else 0); o += 1.3
        im[int((y - h / 2) * z):int((y + h / 2) * z), int((x - w / 2) * z):int((x + w / 2) * z)] = 0 if False else 120


def quiet_text(self, x, y, s, key="drawing_label", bold=0, al="l", col=INK, rot=0):
    """as Paper.text, without the white edge (Aras, 1 Jan 2027)"""
    fs, w = T[key] / N.CAP * MM, self.width(s, key, bold); d = {"l": 0, "c": w / 2, "r": w}[al]
    self.g.insert_text(((x if rot else x - d) * MM, (y + d if rot else y) * MM), s, fontsize=fs, fontname="N%d" % bold, fontfile=N.FONT[bold], rotate=rot, color=col)
    if not rot and not (0 <= x - d and x - d + w <= self.g.rect.width / MM): FLAGS.append("'%s' runs over the paper" % s)
    return w


N.Paper.text = quiet_text


def north(p, x, y, deg, r=4.2):
    """deg = direction of north on the paper, counted from up, clockwise"""
    p.g.draw_circle((x * MM, y * MM), r * MM, color=MID, width=.18 * MM); a = math.radians(deg); u = np.array((math.sin(a), -math.cos(a))); n = np.array((-u[1], u[0])); c = np.array((x, y))
    p.poly([c + u * r, c - u * r * .6 + n * r * .5, c - u * r * .2, c - u * r * .6 - n * r * .5], INK)


def foot(p, K, W, H):
    y = H - 5; x = 4; x += p.text(x, y, K["title"] + "  1:200", "drawing_title") + 5
    if K.get("level"): p.text(x, y, K["level"], "drawing_label")
    x1 = W - (20 if "north" in K else 4); s = x1 - 100
    for a, b, t in ((0, 25, "0"), (25, 50, "5"), (50, 100, "10")):
        p.poly([(s + a, y - 1), (s + b, y - 1), (s + b, y), (s + a, y)], INK if a != 25 else (1, 1, 1), INK, .13); p.text(s + a, y - 2.4, t, "drawing_label", al="c")
    p.text(s + 100, y - 2.4, "20 m", "drawing_label", al="c" if "north" in K else "r")
    if "north" in K: north(p, W - 7, y - 3, K["north"])


def main():
    want = (arg("--only") or ",".join(J["drawings"])).split(",")
    for key in want:
        K = J["drawings"][key]; q = POS[K["file"] if K["file"] in POS else K["file"].replace("_r2", "")]["points"]; ax = K["axis"]                 # ax: which model coordinate runs along the paper, its sign
        kx = ax[1] * 5.0; ox = q[0]["page_mm"][0] - kx * val(q[0], ax[0])
        ky = 5.0; oy = q[0]["page_mm"][1] - ky * val(q[0], "y" if K["kind"] == "plan" else "z")
        for e in q[1:]:
            d = math.hypot(ox + kx * val(e, ax[0]) - e["page_mm"][0], oy + ky * val(e, "y" if K["kind"] == "plan" else "z") - e["page_mm"][1])
            if d > .25: FLAGS.append("%s: second point %.2f mm off" % (key, d))
        c = K["crop"]; X = sorted((ox + kx * c[0], ox + kx * c[2])); Y = (oy + ky * c[1], oy + ky * c[3]); box = (X[0], Y[0], X[1], Y[1])
        W, H0 = X[1] - X[0], Y[1] - Y[0]; H = H0 + 15; doc = fitz.open(); page = doc.new_page(width=W * MM, height=H * MM); p = N.Paper(page)
        jobs = ([(K["trees"], "Trees", None)] if K.get("trees") else []) + [(K["file"], None, "Trees" if K["kind"] != "plan" and not PENS else None)]
        for f, only, skip in jobs:
            s = open_(os.path.join(SRC, f)); names = {x: v["name"] for x, v in s.get_ocgs().items()}; h = s[0].rect.height
            st = {} if K.get("as_is") else recolour(s, plan if K["kind"] == "plan" else elevation, box, names, only, skip)
            page.show_pdf_page(fitz.Rect(0, 0, W * MM, H0 * MM), s, 0, clip=fitz.Rect(X[0] * MM, h - Y[1] * MM, X[1] * MM, h - Y[0] * MM))
        on = lambda x, y: (ox + kx * x - X[0], Y[1] - oy - ky * y)
        if K["kind"] != "plan" and st.get("top"): zt = (st["top"] - oy) / ky; K.setdefault("levels", []).append([zt, "+%.2f" % zt]); print("highest roof edge %+.2f m" % zt)
        if K.get("texts") and not K.get("as_is"): R, hp = rooms(key, K, on); K["at"] = {n: (ox + kx * v[0], hp - oy - ky * v[1]) for n, v in K.get("at", {}).items()}; place_rooms(p, page, [r for r in R if X[0] < r[2] < X[1]], lambda x, y: (x - X[0], y - (hp - Y[1])), K, zones(os.path.join(SRC, K["file"])))
        N.notes(p, K.get("notes", {}), on)
        for z, t in K.get("levels", []):
            x, y = 2, on(0, z)[1] if ax[0] == "x" else Y[1] - oy - ky * z
            p.poly([(x, y), (x + 14, y)], None, MID, .13, False); p.poly([(x + 1, y), (x + 2.4, y - 1.8), (x - .4, y - 1.8)], None, MID, .13); p.text(x + 3.4, y - .9, t, "small_room")
        foot(p, K, W, H)
        out = os.path.join(OUT, K["out"]); doc.save(out, garbage=4, deflate=True); page.get_pixmap(dpi=130).save(out[:-4] + ".png")
        print("%s: %.0f x %.0f mm, %.1f MB" % (K["out"], W, H, os.path.getsize(out) / 1e6))
    print("RESULT ok" if not FLAGS else "FLAG " + "; ".join(FLAGS))


if __name__ == "__main__":
    main()
