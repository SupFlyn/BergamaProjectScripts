# Bergama stream edge blocks: labels as real text around a finished picture (nothing is written into the picture itself)
# Run:    python bergama_edge_labels_v1.py <block|all> [picture folder] [--no-map]
# Reads   cached/edge_blocks/block_<name>.pkl + <name>/scene.json (bergama_edge_blocks_v1.py ... --scene), <picture folder>/<name>*.png (white background)
# Writes  output/edge_blocks/labelled/<name>.svg = picture + dotted leaders + editable text (opens in Illustrator, Affinity, Inkscape, browsers)
# Every label points at a surface of the Archicad model; levels are read from the model at that point.
import base64, glob, io, json, math, os, pickle, sys
import numpy as np
from PIL import Image, ImageFont
from scipy import ndimage

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE, OUT = os.path.join(HERE, *(("Assets",) if os.path.isdir(os.path.join(HERE, "Assets", "cached", "edge_blocks")) else ()), "cached", "edge_blocks"), os.path.join(HERE, *(("Assets",) if os.path.isdir(os.path.join(HERE, "Assets", "output", "edge_blocks")) else ()), "output", "edge_blocks", "labelled")
WIDTH_MM, TEXT_MM, FONT = 180.0, 2.6, "Inter"          # printed width of the picture, capital + ascender size of the text, font (drawing choices)
FONT_FILE = next(iter(glob.glob("/usr/share/fonts/**/Inter-Regular.otf", recursive=True) + [r"C:\Windows\Fonts\arial.ttf"]))
INK, LINE = "171614", "7B7C79"                          # black and line grey of the board pen table v7
KEY = "--no-map" not in sys.argv                         # location map above every picture
MIN_M2 = 6.0                                            # smaller surfaces get no label
NAME = {"quay": "Promenade", "pavers": "Concrete paving", "cycle": "Cycle path", "lawn": "Green strip", "terrace": "Stone terrace", "step": "Stair",
        "deck": "Timber seating", "bank": "River bank", "wall": "Quay wall", "asphalt": "Road", "path": "Path"}
# titles above the pictures (Aras 27 Dec 08:04 UTC: "have title in each"; 08:30 UTC: "place similar sence ones is sequence or we need a map in top"): similar scenes follow each other, form of the reference board: number - name
GROUPS = (("Planted banks", (("e2_natural_bank", "Natural Boulder Bank"), ("e1_reed_bank", "Planted Bank with Boulders"), ("d1_gravel_promenade", "Promenade above the Meadow Bank"), ("i1_lawn_seats", "Lawn Seats and Meadow Bank"))),
          ("Timber decks and seating", (("f1_timber_deck", "Timber Deck with Canopy"), ("c1_quay_promenade", "Timber Deck above the River"), ("i2_seat_reeds", "Timber Seating by the Old Walls"))),
          ("Stone terraces and steps", (("a_low_terrace", "Low Terrace at the Water"), ("b1_seating_steps", "Stone Steps to the Water"), ("d2_high_seating", "High Stone Seating"))),
          ("Bridges and river walls", (("h_old_bridge", "Üç Kemer Bridge"), ("j_road_wall", "Tabak Bridge and River Wall"), ("g_inlet", "Inlet with River Wall"))))
TOPIC = ("C3E29B", "EBCB9B", "D9D9D6", "F4A79D")         # colour of the numbers by topic (Aras 27 Dec 08:50 UTC): planted light green, timber light tan, stone light grey, bridge light red
COLOUR = {k: c for (_, L), c in zip(GROUPS, TOPIC) for k, _ in L}
ORDER = [q for _, L in GROUPS for q in L]
NUMBER = {k: i + 1 for i, (k, _) in enumerate(ORDER)}
TITLE = {k: "%d - %s" % (NUMBER[k], t) for k, t in ORDER}
# key map: the approved masterplan (layers3000, recoloured v2), unchanged; survey E = .294267 x - .349519 y + 29777.7454, N = -.349519 x - .294267 y + 32934.0166 (card x113)
MAP = os.path.join(CACHE, "key_map_masterplan3000.jpg")
MAP_PX = (0.50018, 27.0 + 20 * 0.6666, 127.0, 0.6666)                 # plan unit -> map pixel: (unit * a - b) / d, found by matching the map picture with the full print; the picture is cut to 20..4660 x 0..728 (straight edges)
TITLE_MM = 5.0
# per block: other words (None = no label), extra points (text, x, y, level; x = land to water, y = along the bank, None = level of the model there) and moved points
SPECIAL = {
    "a_low_terrace": dict(names={"terrace": "Low terrace", "lawn": "Lawn", "wall": None}, at={"pavers": (-6.4, -4.4), "terrace": (3.6, -9.0)}),
    "b1_seating_steps": dict(at={"quay": (-9.0, 0.5)}, more=[("Lowest seat {z}", 2.7, -7.1, None)]),
    "c1_quay_promenade": dict(names={"wall": None, "lawn": "Lawn", "deck": "Timber deck {z}"}, at={"quay": (-3.0, 7.0), "deck": (3.7, -3.8), "water": (9.8, 0.6)}, more=[("Timber seating", -3.9, -5.0, 72.6)]),
    "d1_gravel_promenade": dict(names={"bank": "Bank slope"}),
    "d2_high_seating": dict(names={"terrace": "Stone seating, 6 rows"}, at={"water": (7.0, -4.0), "step": (-1.8, 8.1)}, more=[("Stone terrace", -5.4, 6.0, None)]),
    "e1_reed_bank": dict(at={"quay": (-10.2,3.5)}, more=[("Reed bed", -0.7, 7.1, None)]),
    "e2_natural_bank": dict(names={"bank": "Natural bank", "wall": None}, at={"bank": (-8.7, 0.9), "water": (1.5, -9.5), "quay": (-11.2, -10.9)}, more=[("Reed bed", -5.0, 10.4, 69.7)]),
    "f1_timber_deck": dict(names={"deck": "Timber deck {z}", "bank": "Bank slope"}, at={"deck": (-1.5, -5.0), "bank": (2.4, -6.0)}, more=[("Canopy, white panels", -1.45, 2.55, 52.17), ("Canopy, glass panels", -4.4, -8.85, 52.0), ("Reed bed", 4.2, 3.4, None)]),
    "g_inlet": dict(names={"lawn": "Lawn", "bank": None, "wall": None}, at={"quay": (-10.4, -2.4), "lawn": (-7.6, 10.0)}, more=[("River wall", -3.2, 2.8, 43.5)]),
    "h_old_bridge": dict(names={"pavers": None, "bank": None, "wall": None, "step": None, "terrace": None, "lawn": "Lawn"}, at={"quay": (7.5, 9.0), "water": (-1.5, -8.0)}, more=[("Bridge road {z}", 2.0, 0.6, None), ("Old stone arch", 3.0, -1.6, 58.3), ("Stair to the river", -7.2, -8.0, None)]),
    "i1_lawn_seats": dict(names={"lawn": "Lawn"}, at={"cycle": (-0.2, 5.4), "bank": (5.6, -2.6)}),
    "i2_seat_reeds": dict(bed_y=6.0, names={"quay": "Promenade", "lawn": "Lawn", "bank": None, "wall": None}, at={"water": (11.0, 8.0)}, more=[("Old walls", -10.3, -5.0, None), ("Exhibition ground", -7.0, -10.2, None)]),
    "j_road_wall": dict(names={"quay": "Paving along the road", "pavers": None, "terrace": None, "bank": None, "asphalt": None, "wall": None}, at={"cycle": (-10.9, 6.5), "lawn": (9.0, 3.6), "water": (4.0, -7.5)}, more=[("Tabak Bridge", -5.4, -8.2, 69.6), ("River wall", 5.0, -2.4, 66.0), ("Bridge road", -7.8, 1.5, None), ("Road", 7.0, 10.9, None)]),
}


def pixels(J, W, Hp):
    c = J["camera"]
    f = np.array(c["view_direction_local"]); f /= np.linalg.norm(f)
    r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r)
    u, t, s = np.cross(r, f), np.array(c["target_local"]), W / c["width_m"]
    return lambda p: (W / 2 + float(np.dot(np.array(p) - t, r)) * s, Hp / 2 - float(np.dot(np.array(p) - t, u)) * s)


def points(b, J, special):
    """text, point, up: one point inside the largest visible part of each surface; the water and the bed at the front cut"""
    ZG, ZW, RG, st, H = b["ZG"], b["ZW"], b["RG"], b["st"], b["H"]
    n = len(ZG)
    wet = (ZW > ZG + 0.05) & (ZG > -1e8)
    top = np.where(wet, ZW, ZG)
    f = -np.array(J["camera"]["view_direction_local"])
    step = f / np.hypot(f[0], f[1]) * st                 # one cell towards the camera
    seen = ZG > -1e8
    I, K = np.mgrid[0:n, 0:n]
    for m in range(2, 160, 2):
        i, k = np.round(I + step[0] / st * m).astype(int), np.round(K + step[1] / st * m).astype(int)
        q = (i >= 0) & (k >= 0) & (i < n) & (k < n)
        seen[q] &= ~(top[i[q], k[q]] > top[q] + step[2] * m + 0.05)
    names, out = dict(NAME, **special.get("names", {})), []
    add = " ".join(J.get("additions", []))               # the cover of the bank decides its name
    if names["bank"]:
        names["bank"] = "Stone boulders" if "stone boulders set" in add else "Grass bank" if "grass on the river bank" in add else names["bank"]
    more, reeds = [], np.array([p[1:5] for p in J["plants"] if p[0] == "reed"]).reshape(-1, 4)
    for m in special.get("more", []):
        if m[0] == "Reed bed":                               # points into the thickest reed group near the given place
            if len(reeds) < 8:
                continue
            near = np.exp(-((reeds[:, None, :2] - reeds[None, :, :2]) ** 2).sum(2) / 0.18).sum(1) - 0.35 * np.hypot(*(reeds[:, :2] - m[1:3]).T)
            q = reeds[near.argmax()]
            m = (m[0], float(q[0]), float(q[1]), float(q[2] + 0.5 * q[3]))
        more.append(m)
    xy = lambda i, k: ((i + 0.5) * st - H, (k + 0.5) * st - H)
    for role in names:
        q = (RG == role) & ~wet
        if names[role] is None or q.sum() * st * st < (2.0 if role in ("step", "deck") else MIN_M2):
            continue
        d = ndimage.distance_transform_edt(np.pad(q & seen, 1))[1:-1, 1:-1]
        i, k = np.unravel_index(d.argmax(), d.shape)
        if d[i, k] * st < 0.2:
            continue
        x, y = special.get("at", {}).get(role, xy(i, k))
        i, k = int((x + H) / st), int((y + H) / st)
        out.append((names[role].replace("{z}", "%.2f" % ZG[i, k]), (x, y, float(ZG[i, k])), True))
    depth = np.where(wet, ZW - ZG, 0)
    front = [(depth[k, 1], k, 1, (xy(k, 0)[0], -H)) for k in range(n)] + [(depth[n - 2, k], n - 2, k, (H, xy(0, k)[1])) for k in range(n)]      # the two cut sides the camera sees
    front = [q for q in front if min(abs(q[3][0]), abs(q[3][1])) < 11.5]                      # not in a corner
    deep = float(np.percentile([q[0] for q in front if q[0] > 0.05], 80))
    dp, i, k, (x, y) = min((q for q in front if abs(q[0] - deep) < 0.05), key=lambda q: min(abs(q[3][0] - 7), abs(q[3][1] - special.get("bed_y", -5))))      # full depth, away from the foot of the bank
    out.append(("River bed %.2f" % ZG[i, k], (x, y, float(ZG[i, k])), False))
    level = float(ZW[i, k])                              # water level at the same place as the bed level: the difference is the depth there
    X, Y = xy(I, K)
    r = np.hypot(X - x, Y - y)                           # the water level is read close to the bed point: the river falls along the block
    d = np.minimum(ndimage.distance_transform_edt(np.pad(wet & seen, 1))[1:-1, 1:-1] * st, 1.5) - np.abs(r - 3.5)
    i, k = np.unravel_index(np.where(wet & seen, d, -99).argmax(), d.shape)
    x, y = special.get("at", {}).get("water", xy(i, k))
    i, k = int((x + H) / st), int((y + H) / st)
    out.append(("%s water %.2f" % (b["season"].capitalize(), level), (x, y, float(ZW[i, k])), False))
    lev = lambda x, y: float(top[int((x + H) / st), int((y + H) / st)])
    return out + [(t.replace("{z}", "%.2f" % (lev(x, y) if z is None else z)), (x, y, lev(x, y) if z is None else z), True) for t, x, y, z in more]


def key_map(x0, y0, w, px, now=None, grow=1.0):
    """svg of the masterplan strip, w pixels wide, with a numbered dot in the colour of its topic at every block; the block of the picture is larger with a heavy ring"""
    import re
    im = Image.open(MAP)
    f, a, bx, by, d = w / im.size[0], *MAP_PX
    src = open(os.path.join(HERE, "scripts", "bergama_edge_blocks_v2.py"), encoding="utf-8").read()
    at = {k: (float(e), float(n)) for k, e, n in re.findall(r'"(\w+)": dict\(at=\(([\d.]+), ([\d.]+)\)', src)}
    M = np.linalg.inv([[.294267, -.349519], [-.349519, -.294267]])
    s = ['<image x="%.1f" y="%.1f" width="%.1f" height="%.1f" xlink:href="data:image/jpeg;base64,%s"/>' % (x0, y0, w, im.size[1] * f, base64.b64encode(open(MAP, "rb").read()).decode())]
    for k in sorted(NUMBER, key=lambda k: k == now):
        q = M @ (np.array(at[k]) - (29777.7454, 32934.0166)) * a
        x, y, on = x0 + (q[0] - bx) / d * f, y0 + (q[1] - by) / d * f, k == now
        r = (2.0 if on else 1.35) * grow * px
        s.append('<circle cx="%.1f" cy="%.1f" r="%.2f" fill="#%s" stroke="#%s" stroke-width="%.2f"/><text x="%.1f" y="%.1f" text-anchor="middle" font-family="%s, Arial, sans-serif" font-weight="600" font-size="%.1f" fill="#%s">%d</text>'
                 % (x, y, r, COLOUR[k], INK, (0.6 if on else 0.2) * grow * px, x, y + 0.36 * r * 1.25, FONT, 1.25 * r, INK, NUMBER[k]))
    # north arrow, flow and scale in the free corner at the lower right of the strip
    n = M @ (0, 1.0); n /= np.hypot(*n); g = grow * px
    cx, cy, bar = x0 + w - 5 * g, y0 + im.size[1] * f + 2.2 * g, 250 / math.hypot(.294267, .349519) * a / d * f
    s.append('<path d="M%.1f %.1fL%.1f %.1f" stroke="#%s" stroke-width="%.2f"/><path d="M%.1f %.1fL%.1f %.1fL%.1f %.1fZ" fill="#%s"/>' % (
        cx - n[0] * 1.8 * g, cy - n[1] * 1.8 * g, cx + n[0] * 1.0 * g, cy + n[1] * 1.0 * g, INK, 0.2 * g,
        cx + n[0] * 2.4 * g, cy + n[1] * 2.4 * g, cx + (n[0] * .8 - n[1] * .7) * g, cy + (n[1] * .8 + n[0] * .7) * g, cx + (n[0] * .8 + n[1] * .7) * g, cy + (n[1] * .8 - n[0] * .7) * g, INK))
    t = '<text x="%%.1f" y="%.1f" text-anchor="%%s" font-family="%s, Arial, sans-serif" font-size="%.1f" fill="#%s">%%s</text>' % (cy + 0.7 * g, FONT, 2.0 * g, INK)
    s.append(t % (cx + 2.6 * g, "start", "N"))
    x2 = cx - 6 * g
    s.append('<path d="M%.1f %.1fH%.1f" stroke="#%s" stroke-width="%.2f"/>' % (x2 - bar, cy, x2, INK, 0.3 * g) + t % (x2 - bar - 1.2 * g, "end", "250 m"))
    x3 = x2 - bar - 13 * g
    s.append('<path d="M%.1f %.1fH%.1fM%.1f %.1fl%.1f %.1fl%.1f %.1f" stroke="#%s" stroke-width="%.2f" fill="none"/>' % (x3 - 9 * g, cy, x3, x3 - 1.2 * g, cy - 0.9 * g, 1.2 * g, 0.9 * g, -1.2 * g, 0.9 * g, INK, 0.25 * g) + t % (x3 - 10.2 * g, "end", "River flow"))
    x4 = x0 + 1.2 * g                                        # key of the topics, from the left
    for (name, _), c in zip(GROUPS, TOPIC):
        s.append('<circle cx="%.1f" cy="%.1f" r="%.2f" fill="#%s" stroke="#%s" stroke-width="%.2f"/>' % (x4, cy, 1.0 * g, c, INK, 0.15 * g) + t % (x4 + 1.8 * g, "start", name))
        x4 += (4.6 + ImageFont.truetype(FONT_FILE, 100).getlength(name) / 100 * 2.0) * g
    return s, im.size[1] * f + 5 * g


def label(name, folder):
    b = pickle.load(open(os.path.join(CACHE, "block_%s.pkl" % name), "rb"))
    J = json.load(open(os.path.join(CACHE, name, "scene.json"), encoding="utf-8"))
    pic = sorted(glob.glob(os.path.join(folder, name + "*.png")))
    if not pic:
        return print("FLAG %s: no picture in %s" % (name, folder))
    im = Image.open(pic[-1]).convert("RGB")
    W, Hp = im.size
    px = W / WIDTH_MM                                    # pixels per printed mm
    size, font = TEXT_MM * px, ImageFont.truetype(FONT_FILE, 100)
    rows = np.asarray(im).min(2) < 244
    lab, _ = ndimage.label(rows)
    rows = (np.bincount(lab.ravel()) > 30)[lab] & rows     # single noisy pixels of the background do not count
    first = np.where(rows.any(0), rows.argmax(0), Hp)
    last = np.where(rows.any(0), Hp - 1 - rows[::-1].argmax(0), 0)
    P, done, gap = pixels(J, W, Hp), [], 1.5 * size
    L = [(t, P(p), up) for t, p, up in points(b, J, SPECIAL.get(name, {}))]
    near = lambda x, y: y - first[min(W - 1, int(x))] <= last[min(W - 1, int(x))] - y      # short lines: every label stands on the side of the block that is closer to its point
    L = [(t, q, up and near(*q)) for t, q, up in L]
    for up in (True, False):                             # text runs to the right of its leader: a label further left lies further out, so nothing crosses
        placed = []
        for t, (x, y), _ in sorted((q for q in L if q[2] == up), key=lambda q: -q[1][0]):
            w = font.getlength(t) / 100 * size
            a, e = max(0, int(x - size)), min(W, int(x + w + size))
            v = (min(first[a:e].min() if e > a else Hp, y) - gap) if up else (max(last[a:e].max() if e > a else 0, y) + gap)
            for x2, v2 in placed:
                if x2 < x + w + size:
                    v = min(v, v2 - gap) if up else max(v, v2 + gap)
            placed.append((x, v))
            done.append((t, x, y, v, w))
    y0, y1 = min([0] + [v - 1.3 * size for _, _, _, v, _ in done]), max([Hp] + [v + 0.8 * size for _, _, _, v, _ in done])
    x1 = max([W] + [x + w + size for _, x, _, _, w in done])
    strip = key_map(size, 0, x1 - 2 * size, px, name)[1] if KEY else 0
    y0 -= 2.6 * TITLE_MM * px + strip                    # room for the title and the map
    buf = io.BytesIO(); im.save(buf, "PNG")
    s = ['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="%.2fmm" height="%.2fmm" viewBox="0 %.1f %.1f %.1f">' % (x1 / px, (y1 - y0) / px, y0, x1, y1 - y0),
         '<rect x="0" y="%.1f" width="%.1f" height="%.1f" fill="#ffffff"/>' % (y0, x1, y1 - y0),
         '<image width="%d" height="%d" xlink:href="data:image/png;base64,%s"/>' % (W, Hp, base64.b64encode(buf.getvalue()).decode())]
    s.append('<text x="%.1f" y="%.1f" font-family="%s, Arial, sans-serif" font-weight="600" font-size="%.1f" fill="#%s">%s</text>' % (size, y0 + 1.5 * TITLE_MM * px, FONT, TITLE_MM * px, INK, TITLE[name]))
    s += key_map(size, y0 + 2.4 * TITLE_MM * px, x1 - 2 * size, px, name)[0] if KEY else []
    for t, x, y, v, w in done:
        s.append('<path d="M%.1f %.1fV%.1f" stroke="#ffffff" stroke-width="%.2f" stroke-dasharray="0 %.2f" stroke-linecap="round" fill="none"/>' % (x, y, v, 0.5 * px, 0.75 * px))      # white under the dots: seen on the black cut too
        s.append('<path d="M%.1f %.1fV%.1f" stroke="#%s" stroke-width="%.2f" stroke-dasharray="0 %.2f" stroke-linecap="round" fill="none"/><circle cx="%.1f" cy="%.1f" r="%.2f" fill="#ffffff" stroke="#%s" stroke-width="%.2f"/>'
                 % (x, y, v, INK, 0.25 * px, 0.75 * px, x, y, 0.55 * px, INK, 0.2 * px))
        s.append('<text x="%.1f" y="%.1f" font-family="%s, Arial, sans-serif" font-size="%.1f" fill="#%s">%s</text>' % (x + 0.4 * size, v + 0.35 * size, FONT, size, INK, t.replace("&", "&amp;")))
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8").write("\n".join(s + ["</svg>"]))
    print("%s: %d labels: %s" % (name, len(done), "; ".join(q[0] for q in done)))


if __name__ == "__main__":
    folder = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, *(("Assets",) if os.path.isdir(os.path.join(HERE, "Assets", "output", "edge_blocks")) else ()), "output", "edge_blocks")
    for k in (sorted(os.path.basename(q)[6:-4] for q in glob.glob(os.path.join(CACHE, "block_*.pkl"))) if sys.argv[1] == "all" else sys.argv[1:2]):
        label(k, folder)
