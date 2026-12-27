# bergama_svg_recolor_v1.py  (11 Dec 2026)
# Recolours the asset sublayers of Aras's masterplan SVG into one soft palette.
# - Every sublayer of <g id="alanlar"> stays its own group, same id, same order.
# - Each colour is sorted into a family by hue (sage / warm / cool / accent / neutral),
#   then placed at its own lightness on that family's ramp (lifted toward light by LIFT).
# - Writes #RRGGBB only (Illustrator reads rgba() as black).
# - Also recolours the vector "aras alan.svg" (inline fill="#..." attributes) as its own file.
# Run: plain Python 3 (no extra packages). Optional args: <masterplan.svg> <aras_alan.svg>
# Output: Downloads/Bergama/output/green_edges/layers120_recolor_v1.svg, aras_alan_recolor_v1.svg,
#         recolor_v1_log.txt (one line per layer, FLAG lines for anything skipped).
import os, re, sys, colorsys, glob

LIFT = 0.12          # 0 = keep original lightness, higher = softer / lighter
GROUP = "alanlar"    # parent group whose sublayers are recoloured
MASTER_NAME = "B19_setB_layers120.svg"
ARAS_NAMES = ["aras alan.svg", "aras_alan.svg"]

# Palette families, any order (sorted by lightness below). Sources: Aras's two palettes
# (muted earth, boho rainbow), project palette (COLOUR 2026-10-17), masterplan greens.
FAMILIES = {
    "sage":    ["F3F5EC", "DDE3CF", "C8CCBD", "C7D0C5", "858E79", "70754C", "3C4733"],
    "warm":    ["ECDAC9", "E8CDB8", "D0AA86", "CBA48F", "BE816E", "4C2528"],
    "cool":    ["CFDBE4", "CBD5D6", "A2B6B5", "5C7A86"],
    "accent":  ["F2D3C9", "CDB5B1"],
    "neutral": ["F4F2EE", "A4A1A3", "8E8F8A", "4C2528"],
}

HOME = os.path.expanduser("~")
BASE = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(HOME, "Downloads", "Bergama"))
OUT = os.path.join(BASE, "output", "green_edges")
LOG = []

def log(msg):
    print(msg); LOG.append(msg)

def h2rgb(h):
    h = h.lstrip("#")
    if len(h) == 3: h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))

def rgb2h(c):
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(v * 255))) for v in c)

def light(c):
    return colorsys.rgb_to_hls(*c)[1]

RAMPS = {k: sorted([h2rgb(x) for x in v], key=light) for k, v in FAMILIES.items()}

def family(c):
    hh, ll, ss = colorsys.rgb_to_hls(*c)
    deg = hh * 360
    if ss < 0.12:
        return "cool" if 180 <= deg <= 260 and ss > 0.05 else "neutral"
    if deg >= 330 or deg < 20:
        return "accent" if ll > 0.6 else "warm"
    if deg < 60: return "warm"
    if deg < 170: return "sage"
    if deg < 260: return "cool"
    return "accent"

def ramp_at(ramp, t):
    t = max(0.0, min(1.0, t))
    pos = t * (len(ramp) - 1)
    i = min(int(pos), len(ramp) - 2)
    f = pos - i
    a, b = ramp[i], ramp[i + 1]
    return tuple(a[k] + (b[k] - a[k]) * f for k in range(3))

_cache = {}
def remap(hexcol):
    key = hexcol.lower()
    if key not in _cache:
        c = h2rgb(key)
        t = LIFT + (1 - LIFT) * light(c)
        _cache[key] = rgb2h(ramp_at(RAMPS[family(c)], t))
    return _cache[key]

HEX = re.compile(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b")

def remap_decl(body):
    return re.sub(r"((?:fill|stroke|stop-color)\s*:\s*)(#[0-9a-fA-F]{3,6})\b",
                  lambda m: m.group(1) + remap(m.group(2)), body)

def find(name, hint):
    if hint and os.path.isfile(hint): return hint
    for root in (BASE, os.path.join(HOME, "Downloads")):
        hits = glob.glob(os.path.join(root, "**", name), recursive=True)
        hits = [h for h in hits if os.sep + "green_edges" + os.sep not in h]
        if hits: return max(hits, key=os.path.getmtime)
    return None

def group_end(s, start):
    depth, pos = 0, start
    tag = re.compile(r"<(/?)g\b[^>]*?(/?)>")
    for m in tag.finditer(s, start):
        if m.group(1): depth -= 1
        elif not m.group(2): depth += 1
        if depth == 0: return m.end()
    raise ValueError("group not closed")

def recolor_master(path):
    s = open(path, encoding="utf-8").read()
    log("master: %s (%d bytes)" % (path, len(s)))
    # class -> declarations from the <style> block (selector lists split)
    st0, st1 = s.find("<style"), s.find("</style>")
    if st0 < 0:
        log("FLAG: no <style> block; nothing recoloured"); return None
    rules = {}
    for sel, body in re.findall(r"([^{}]+)\{([^}]*)\}", s[s.find(">", st0) + 1:st1]):
        for one in sel.split(","):
            one = one.strip()
            if one.startswith("."): rules[one[1:]] = rules.get(one[1:], "") + body
    g0 = s.find('<g id="%s"' % GROUP)
    if g0 < 0:
        log("FLAG: group %s not found" % GROUP); return None
    g1 = group_end(s, g0)
    inner_start = s.find(">", g0) + 1
    # direct child groups with an id = sublayers
    subs, pos = [], inner_start
    child = re.compile(r'<g\b[^>]*?id="([^"]+)"[^>]*>')
    while True:
        m = child.search(s, pos, g1)
        if not m: break
        e = group_end(s, m.start())
        subs.append((m.group(1), m.start(), e)); pos = e
    new_rules, pieces, last = [], [], 0
    for li, (sid, a, b) in enumerate(subs):
        seg = s[a:b]; made = {}; n_el = 0
        def sub_cls(m):
            nonlocal n_el
            toks = []
            for tok in m.group(1).split():
                body = rules.get(tok)
                if body and HEX.search(body):
                    nt = "%s_rc%d" % (tok, li)
                    if nt not in made:
                        made[nt] = remap_decl(body)
                    toks.append(nt); n_el += 1
                else:
                    toks.append(tok)
            return 'class="%s"' % " ".join(toks)
        seg = re.sub(r'class="([^"]+)"', sub_cls, seg)
        seg = re.sub(r'\b(fill|stroke)="(#[0-9a-fA-F]{3,6})"',
                     lambda m: '%s="%s"' % (m.group(1), remap(m.group(2))), seg)
        n_img = len(re.findall(r"<image\b|<use\b", seg))
        for nt, body in made.items():
            new_rules.append("      .%s {%s}\n" % (nt, body))
        pieces.append(s[last:a]); pieces.append(seg); last = b
        log("layer %-22s elements %6d  new classes %5d" % (sid, n_el, len(made)))
        if n_img:
            log("FLAG: layer %s has %d embedded picture(s)/symbol(s): not recoloured" % (sid, n_img))
    pieces.append(s[last:])
    s2 = "".join(pieces)
    k = s2.find("</style>")
    s2 = s2[:k] + "".join(new_rules) + s2[k:]
    if "rgba(" in "".join(new_rules):
        log("FLAG: rgba() in new colour rules")
    log("sublayers kept: %d (%s)" % (len(subs), ", ".join(x[0] for x in subs)))
    return s2

def recolor_inline(path):
    s = open(path, encoding="utf-8").read()
    n = len(re.findall(r'\b(?:fill|stroke)="#', s))
    s = re.sub(r'\b(fill|stroke)="(#[0-9a-fA-F]{3,6})"',
               lambda m: '%s="%s"' % (m.group(1), remap(m.group(2))), s)
    s = remap_decl(s)
    log("aras_alan: %s, %d colour attributes recoloured" % (path, n))
    if "<image" in s: log("FLAG: aras_alan has an embedded picture: not recoloured")
    return s

def main():
    os.makedirs(OUT, exist_ok=True)
    m = find(MASTER_NAME, sys.argv[1] if len(sys.argv) > 1 else None)
    if m:
        out = recolor_master(m)
        if out:
            p = os.path.join(OUT, "layers120_recolor_v1.svg")
            open(p, "w", encoding="utf-8").write(out); log("wrote %s" % p)
    else:
        log("FLAG: %s not found under %s" % (MASTER_NAME, BASE))
    a = None
    for nm in ARAS_NAMES:
        a = find(nm, sys.argv[2] if len(sys.argv) > 2 else None)
        if a: break
    if a:
        p = os.path.join(OUT, "aras_alan_recolor_v1.svg")
        open(p, "w", encoding="utf-8").write(recolor_inline(a)); log("wrote %s" % p)
    else:
        log("FLAG: aras alan.svg not found under %s" % BASE)
    log("colours mapped: %d" % len(_cache))
    for k in sorted(_cache): LOG.append("  %s -> %s" % (k, _cache[k]))
    open(os.path.join(OUT, "recolor_v1_log.txt"), "w", encoding="utf-8").write("\n".join(LOG))

if __name__ == "__main__":
    main()
