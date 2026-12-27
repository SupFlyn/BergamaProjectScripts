# bergama_svg_recolor_v3.py  (11 Dec 2026)
# v3 (Aras 03:50 UTC: v2 barely differs from the originals, mean dE 0.018): a clear scheme:
#     hue moved fully onto the palette families (smooth weights), chroma set per family
#     (same softness everywhere), lightness kept in order but held in 0.28-0.96 (depth, no black).
# v2 (Aras 11 Dec 03:40 UTC: v1 too light-brown, trees/people brown, no depth): colours are
#     harmonised in OKLCH instead of snapped to light ramps: each colour keeps its own
#     lightness (contrast x1.1, darks stay dark), its hue is pulled 70 % toward the nearest
#     palette anchor (sage, olive, timber, terracotta, brick, slate, mist) and its chroma is
#     capped to that anchor's softness. Greens stay green, people keep varied clothes.
# v1.1: the vector aras alan.svg replaces the aras_alan picture + 3 greenhouse symbols in the
#       masterplan, placed by ARAS_FIT (measured from the bottom greenhouse image, which sits in
#       both files: beds match the old picture within 0.5 units).
# Recolours the asset sublayers of Aras's masterplan SVG into one soft palette.
# - Every sublayer of <g id="alanlar"> stays its own group, same id, same order.
# - Each colour is sorted into a family by hue (sage / warm / cool / accent / neutral),
#   then placed at its own lightness on that family's ramp (lifted toward light by LIFT).
# - Writes #RRGGBB only (Illustrator reads rgba() as black).
# - Also recolours the vector "aras alan.svg" (inline fill="#..." attributes) as its own file.
# Run: plain Python 3 (no extra packages). Optional args: <masterplan.svg> <aras_alan.svg>
# Output: Downloads/Bergama/output/green_edges/layers120_recolor_v3.svg, aras_alan_recolor_v3.svg,
#         recolor_v3_log.txt (one line per layer, FLAG lines for anything skipped).
import os, re, sys, colorsys, glob

LIFT = 0.12          # 0 = keep original lightness, higher = softer / lighter
GROUP = "alanlar"    # parent group whose sublayers are recoloured
MASTER_NAME = "B19_setB_layers120.svg"
ARAS_NAMES = ["aras alan.svg", "aras_alan.svg"]
ARAS_LAYER = "aras_alan"
# vector file units -> masterplan units: bottom greenhouse image translate(373.8453 702.8211)
# scale(.0518617) in the vector = translate(5153.8936 1024.5175) scale(.0519) in the masterplan
ARAS_FIT = "translate(4780.0484 321.6964) scale(1.000739)"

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

import math
def s2l(c): return c/12.92 if c<=0.04045 else ((c+0.055)/1.055)**2.4
def l2s(c): c=max(0,min(1,c)); return 12.92*c if c<=0.0031308 else 1.055*c**(1/2.4)-0.055
def to_oklch(h):
    r,g,b=(s2l(int(h[i:i+2],16)/255) for i in (0,2,4))
    l=0.4122214708*r+0.5363325363*g+0.0514459929*b; m=0.2119034982*r+0.6806995451*g+0.1073969566*b; s=0.0883024619*r+0.2817188376*g+0.6299787005*b
    l,m,s=(x**(1/3) for x in (l,m,s))
    L=0.2104542553*l+0.7936177850*m-0.0040720468*s; a=1.9779984951*l-2.4285922050*m+0.4505937099*s; bb=0.0259040371*l+0.7827717662*m-0.8086757660*s
    return L, math.hypot(a,bb), math.degrees(math.atan2(bb,a))%360
def from_oklch(L,C,H):
    a=C*math.cos(math.radians(H)); b=C*math.sin(math.radians(H))
    l=(L+0.3963377774*a+0.2158037573*b)**3; m=(L-0.1055613458*a-0.0638541728*b)**3; s=(L-0.0894841775*a-1.2914855480*b)**3
    r=4.0767416621*l-3.3077115913*m+0.2309699292*s; g=-1.2684380046*l+2.6097574011*m-0.3413193965*s; bl=-0.0041960863*l-0.7034186147*m+1.7076147010*s
    return '#%02x%02x%02x'%tuple(round(l2s(x)*255) for x in (r,g,bl))

# hue anchors (OKLCH hue deg, chroma cap) from the palette hexes (measured, see header)
ANCHORS = [(30, 0.075), (62, 0.05), (110, 0.055), (135, 0.045), (220, 0.035)]   # brick, timber, olive, sage, slate
SIGMA = 35.0; L_LO, L_HI = 0.28, 0.96
def _hd(a, b):
    d = (a - b) % 360
    return d - 360 if d > 180 else d
def harmonise(hexcol):
    h = hexcol.lstrip("#")
    if len(h) == 3: h = "".join(c * 2 for c in h)
    L, C, H = to_oklch(h)
    L = L_LO + max(0.0, min(1.0, (L - 0.12) / (0.97 - 0.12))) * (L_HI - L_LO)
    if C < 0.025:                                   # greys: warm stone grey; cool greys / glass: pale slate
        if 170 <= H <= 270 and C > 0.006:
            return from_oklch(L, 0.018, 220)
        return from_oklch(L, 0.008, 75)
    ws = [(math.exp(-(_hd(a, H) / SIGMA) ** 2) + 1e-6, a, cap) for a, cap in ANCHORS]
    sw = sum(w for w, _, _ in ws)
    H = (H + sum(w * _hd(a, H) for w, a, _ in ws) / sw) % 360
    cap = sum(w * c for w, _, c in ws) / sw
    return from_oklch(L, cap * min(1.0, C / 0.07), H)

_cache = {}
def remap_old(hexcol):
    key = hexcol.lower()
    if key not in _cache:
        c = h2rgb(key)
        t = LIFT + (1 - LIFT) * light(c)
        _cache[key] = rgb2h(ramp_at(RAMPS[family(c)], t))
    return _cache[key]

HEX = re.compile(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b")

def remap(hexcol):
    key = hexcol.lower()
    if key not in _cache: _cache[key] = harmonise(key)
    return _cache[key]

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

def recolor_master(path, aras_inner=None):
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
        if sid == ARAS_LAYER and aras_inner:
            n_old = len(re.findall(r"<image\b|<use\b", seg))
            seg = re.sub(r"<image\b[^>]*/>\s*|<use\b[^>]*/>\s*", "", seg)
            k0 = seg.find(">") + 1
            seg = seg[:k0] + "@@ARAS_VECTOR@@" + seg[k0:]   # filled after the colour pass (already recoloured)
            log("aras_alan: picture + symbols removed %d, vector placed %s" % (n_old, ARAS_FIT))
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
        seg = seg.replace("@@ARAS_VECTOR@@", '\n      <g id="aras_alan_vector" transform="%s">%s</g>' % (ARAS_FIT, aras_inner or ""))
        n_img = len(re.findall(r"<image\b|<use\b", seg))
        if sid == ARAS_LAYER and aras_inner: n_img -= len(re.findall(r"<image\b|<use\b", aras_inner))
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

def only_group(s):
    """the alanlar group alone on the masterplan artboard, with only the styles it uses (merged)"""
    a = s.find('<g id="%s"' % GROUP); g = s[a:group_end(s, a)]
    used = set(k for c in re.findall(r'class="([^"]+)"', g) for k in c.split())
    st = s[s.find("<style"):s.find("</style>")]
    canon, bodies, rules = {}, {}, []
    for sel, body in re.findall(r"([^{}]+)\{([^}]*)\}", st[st.find(">") + 1:]):
        b = " ".join(body.split())
        for n in sel.split(","):
            n = n.strip()
            if n.startswith(".") and n[1:] in used:
                if b not in bodies:
                    bodies[b] = "c%d" % len(bodies); rules.append(".%s {%s}" % (bodies[b], b))
                canon[n[1:]] = bodies[b]
    g = re.sub(r'class="([^"]+)"', lambda m: 'class="%s"' % " ".join(dict.fromkeys(canon.get(k, k) for k in m.group(1).split())), g)
    defs = ""
    for r in set(re.findall(r'xlink:href="#([^"]+)"', g)):
        m = re.search(r'<(image|symbol)\b[^>]*id="%s"[^>]*?(/>|>.*?</\1>)' % re.escape(r), s, re.S)
        if m: defs += m.group(0)
    vb = re.search(r'viewBox="([^"]+)"', s[:3000]).group(1)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" '
            'xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="%s">\n<defs><style>\n%s\n</style>%s</defs>\n%s\n</svg>\n'
            % (vb, "\n".join(rules), defs, g))

def main():
    os.makedirs(OUT, exist_ok=True)
    a = None
    for nm in ARAS_NAMES:
        a = find(nm, sys.argv[2] if len(sys.argv) > 2 else None)
        if a: break
    inner = None
    if a:
        av = recolor_inline(a)
        p = os.path.join(OUT, "aras_alan_recolor_v3.svg")
        open(p, "w", encoding="utf-8").write(av); log("wrote %s" % p)
        inner = av[av.find(">", av.find("<svg")) + 1:av.rfind("</svg>")]
        inner = re.sub(r"<metadata\b.*?</metadata>", "", inner, flags=re.S)
    else:
        log("FLAG: aras alan.svg not found under %s: old picture kept" % BASE)
    m = find(MASTER_NAME, sys.argv[1] if len(sys.argv) > 1 else None)
    if m:
        out = recolor_master(m, inner)
        if out:
            p = os.path.join(OUT, "alanlar_recolor_v3.svg")
            open(p, "w", encoding="utf-8").write(only_group(out)); log("wrote %s (alanlar layers only)" % p)
    else:
        log("FLAG: %s not found under %s" % (MASTER_NAME, BASE))
    log("colours mapped: %d" % len(_cache))
    for k in sorted(_cache): LOG.append("  %s -> %s" % (k, _cache[k]))
    open(os.path.join(OUT, "recolor_v3_log.txt"), "w", encoding="utf-8").write("\n".join(LOG))

if __name__ == "__main__":
    main()
