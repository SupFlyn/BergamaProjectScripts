# -*- coding: utf-8 -*-
"""Bergama Group 6: PICTURETRACE v1 (28 Nov 2026; v1.2 30 Nov 2026: outlines by marching squares, see VERSION).

Aras 28 Nov 2026 19:16 UTC: "please make sure you do build every single object that is in masterplan into the 3D".
Desktop check of masterplan_Latest.svg the same evening (logs\\check_pictures_2026-11-28.txt): 107 embedded
pictures (all PNG, RGBA), placed 186 times. Several of them are see-through sheets whose painted parts ARE his drawn
areas (kesin yesil, begum yesil, yol kenari, teraslar, bina etrafi, bitki2, the circulation and iskele kenari
textures, the rest areas, the playground, the deck, the rocks). MasterplanBase keeps only each picture's frame (kind
"a" clip outline or "s" stamp), so none of those areas reaches the model.

What it does: reads the same SVG as MasterplanBase (its helpers and layer names are taken from the newest
scripts\\bergama_masterplanbase_v*.py, so the keys are the ones AcBuild reads), finds every picture placement
(<image>, <use> of an image) with its full transform and the clip outlines around it, turns each distinct picture
ONCE into the outlines of its painted part (where the alpha crosses PIC_ALPHA, v1.2) at about PIC_CELL_M per pixel, gives each outline
the mean colour of the pixels inside it, places those outlines at every placement (survey metres, the matrix of
masterplan.json), cuts them to the clip outlines, splits outlines with holes into parts without one, and writes
  cached/bergama_masterplanbase/pictures.json
    layers   {key: [["p", fill "RRGGBB", picture id (12 hex), 0.0, [[x, y], ...]], ...]}  (kind "p": a painted
             picture part; AcBuild v2.16ao reads it together with masterplan.json)
    pictures {picture id: {"px": [w, h], "used": [w, h], "placements": n, "pieces": n, "keys": [...]}}
Pictures are decoded and scaled by Windows itself (System.Drawing through PowerShell): the Python on the PCs has no
Pillow (Desktop 28 Nov 2026); a plain numpy PNG reader is the fallback (slow on big pictures).
Run it with the Python that runs build_next (numpy + shapely 2). The cache is rebuilt only when the SVG changes.
"""
import os, re, sys, json, math, time, glob, zlib, struct, base64, hashlib, tempfile, subprocess

VERSION = "v1.2"   # v1.2 (30 Nov 2026; Aras 11:41 UTC "fix the corners according to the svg file", 11:44 "fix the
#                    corner and edge issues all around"; laptop JOB 58: his pictures are smooth and anti-aliased, the
#                    0.25 m stairs came from tracing pixel boxes, and AcBuild's _pic_smooth left the 2+ pixel ones as
#                    square corners): outlines by marching squares on the alpha (contour_polys), sub-pixel; the rest
#                    is v1.1
# v1.1 (30 Nov 2026; Aras 29 Nov 23:53 UTC new SVG B19_setB_layers100.svg, read by MasterplanBase v1.11): his
#                    trees group is not in the new file; the traced pieces of the KEEP_KEYS layers (diger_agaclar ...)
#                    are kept from the pictures.json of KEEP_SVG (saved once to pictures_keep.json), as MasterplanBase
#                    keeps their masterplan.json layers
LABEL = "PictureTrace"
BERGAMA_ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
CACHE_DIR = os.path.join(BERGAMA_ROOT, "cached", "bergama_masterplanbase")
MP_JSON = os.path.join(CACHE_DIR, "masterplan.json")
OUT_JSON = os.path.join(CACHE_DIR, "pictures.json")
LOG_FILE = os.path.join(BERGAMA_ROOT, "logs", "bergama_picturetrace_log.txt")
PIC_CELL_M = 0.25        # m: a picture is traced at about this size per pixel (never finer than its own pixels)
PIC_ALPHA = 128          # 0-255: a pixel at least this opaque is painted
PIC_MIN_M2 = 0.5         # m2: painted parts smaller than this are left out (specks, anti-aliasing)
PIC_SIMPLIFY_M = 0.10    # m: outline simplified this much (half a traced pixel)
PIC_MAX_PX = 40000000    # pixels: a traced picture is scaled down to at most this many pixels (memory)


def _log(log, s):
    log.append(s)
    print(s)
    sys.stdout.flush()


def mpb_ns(log):
    """the helpers of the newest MasterplanBase (geometry, styles, layer names), not its main"""
    cands = glob.glob(os.path.join(BERGAMA_ROOT, "scripts", "bergama_masterplanbase_v*.py")) or \
        glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "bergama_masterplanbase_v*.py"))
    if not cands:
        raise RuntimeError(u"no bergama_masterplanbase_v*.py in %s\\scripts" % BERGAMA_ROOT)
    p = max(cands, key=lambda f: [int(x) for x in re.findall(r"\d+", os.path.basename(f))])
    with open(p, encoding="utf-8") as f:
        code = f.read()
    cut = code.index("\n# ================================================================ main\n")
    ns = {"__name__": "bergama_masterplanbase_lib"}
    exec(compile(code[:cut], p, "exec"), ns)
    _log(log, u"MasterplanBase helpers from %s (%s)" % (os.path.basename(p), ns.get("VERSION")))
    return ns


# ================================================================ PNG pictures -> RGBA arrays
def png_size(b):
    if b[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    return struct.unpack(">II", b[16:24])


def png_numpy(b):
    """a plain PNG reader (8-bit RGBA / RGB, not interlaced): the fallback when Windows cannot do it"""
    import numpy as np
    w, h = png_size(b)
    bd, ct, il = b[24], b[25], b[28]
    if bd != 8 or ct not in (2, 6) or il != 0:
        raise ValueError("PNG kind not read (bit depth %d, colour type %d, interlace %d)" % (bd, ct, il))
    bpp = 4 if ct == 6 else 3
    i, dat = 8, []
    while i < len(b):
        n = struct.unpack(">I", b[i:i + 4])[0]
        t = b[i + 4:i + 8]
        if t == b"IDAT":
            dat.append(b[i + 8:i + 8 + n])
        i += 12 + n
    raw = np.frombuffer(zlib.decompress(b"".join(dat)), dtype=np.uint8).reshape(h, 1 + w * bpp)
    out = np.zeros((h, w * bpp), dtype=np.uint8)
    prev = np.zeros(w * bpp, dtype=np.int32)
    for y in range(h):
        f, r = raw[y, 0], raw[y, 1:].astype(np.int32)
        if f == 0:
            cur = r
        elif f == 2:
            cur = (r + prev) & 255
        elif f == 1:
            cur = r.copy()
            for c in range(bpp):
                cur[c::bpp] = np.cumsum(r[c::bpp]) & 255
        else:
            cur = r.copy()
            for x in range(w * bpp):
                a = int(cur[x - bpp]) if x >= bpp else 0
                up = int(prev[x])
                if f == 3:
                    cur[x] = (int(r[x]) + ((a + up) >> 1)) & 255
                else:
                    c_ = int(prev[x - bpp]) if x >= bpp else 0
                    p_ = a + up - c_
                    pa, pb, pc = abs(p_ - a), abs(p_ - up), abs(p_ - c_)
                    pr = a if (pa <= pb and pa <= pc) else (up if pb <= pc else c_)
                    cur[x] = (int(r[x]) + pr) & 255
        out[y] = cur.astype(np.uint8)
        prev = cur
    A = out.reshape(h, w, bpp)
    if bpp == 3:
        A = np.concatenate([A, np.full((h, w, 1), 255, dtype=np.uint8)], axis=2)
    return A


def scale_nearest(A, tw, th):
    import numpy as np
    h, w = A.shape[:2]
    ys = np.minimum((np.arange(th) + 0.5) * h / th, h - 1).astype(int)
    xs = np.minimum((np.arange(tw) + 0.5) * w / tw, w - 1).astype(int)
    return A[ys][:, xs]


PS_SCRIPT = u"""Add-Type -AssemblyName System.Drawing
$jobs = Get-Content -LiteralPath $args[0]
foreach ($j in $jobs) {
  $f = $j.Split('|')
  $src = [System.Drawing.Bitmap]::FromFile($f[0])
  $tw = [int]$f[2]; $th = [int]$f[3]
  $dst = New-Object System.Drawing.Bitmap($tw, $th, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
  $g = [System.Drawing.Graphics]::FromImage($dst)
  $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBilinear
  $g.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::Half
  $g.CompositingMode = [System.Drawing.Drawing2D.CompositingMode]::SourceCopy
  $g.DrawImage($src, (New-Object System.Drawing.Rectangle(0, 0, $tw, $th)))
  $g.Dispose(); $src.Dispose()
  $r = New-Object System.Drawing.Rectangle(0, 0, $tw, $th)
  $d = $dst.LockBits($r, [System.Drawing.Imaging.ImageLockMode]::ReadOnly, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
  $n = $d.Stride * $th
  $buf = New-Object byte[] $n
  [System.Runtime.InteropServices.Marshal]::Copy($d.Scan0, $buf, 0, $n)
  $dst.UnlockBits($d); $dst.Dispose()
  [System.IO.File]::WriteAllBytes($f[1], $buf)
}
"""


def decode_all(jobs, tmp, log):
    """jobs [(png path, raw path, tw, th)] -> {png path: RGBA array (th, tw, 4)} through Windows; numpy fallback"""
    import numpy as np
    out = {}
    if os.name == "nt" and jobs:
        ps1, lst = os.path.join(tmp, "decode.ps1"), os.path.join(tmp, "jobs.txt")
        with open(ps1, "w", encoding="utf-8-sig") as f:
            f.write(PS_SCRIPT)
        with open(lst, "w", encoding="utf-8") as f:
            f.write(u"\n".join(u"%s|%s|%d|%d" % j for j in jobs))
        t0 = time.time()
        r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps1, lst],
                           capture_output=True, text=True)
        if r.returncode != 0:
            _log(log, u"FLAG Windows picture decoding failed (%s): numpy fallback" % (r.stderr or r.stdout)[-400:])
        _log(log, u"pictures decoded and scaled by Windows: %d in %.0f s" % (len(jobs), time.time() - t0))
    for png, raw, tw, th in jobs:
        if os.path.isfile(raw) and os.path.getsize(raw) == tw * th * 4:
            B = np.fromfile(raw, dtype=np.uint8).reshape(th, tw, 4)
            out[png] = B[:, :, [2, 1, 0, 3]]               # BGRA -> RGBA
            continue
        with open(png, "rb") as f:
            A = png_numpy(f.read())
        out[png] = scale_nearest(A, tw, th)
        _log(log, u"picture %s decoded by the numpy fallback" % os.path.basename(png))
    return out


# ================================================================ painted part -> outlines with colours
def contour_polys(alpha, T):
    """v1.2 (Aras 30 Nov 2026 11:41 UTC "fix the corners according to the svg file"; laptop JOB 58,
    logs\\stairs_green_edge_2026-11-30.txt: his Layer_56 grass picture is smooth and anti-aliased at its own pixels,
    the stairs came from tracing the scaled picture as pixel boxes): the painted part's outline by MARCHING SQUARES on
    the alpha of the scaled (bilinear) picture, the edge put where the alpha crosses T between two pixel centres, so a
    curve he drew stays a curve (sub-pixel) instead of 0.25 m pixel stairs. Returns shapely Polygons (with holes) in
    pixel units (x = column, y = row, a pixel's centre at +0.5)"""
    import numpy as np
    import shapely
    a = np.pad(alpha.astype(np.float32), 1)               # padded: every outline closes inside the array
    b = a >= T
    h1, w1 = a.shape
    # corner codes of every cell (i, j) between pixel centres (i, j) (i, j+1) (i+1, j) (i+1, j+1)
    c = (b[:-1, :-1].astype(np.uint8) * 8 + b[:-1, 1:] * 4 + b[1:, 1:] * 2 + b[1:, :-1] * 1)
    ci, cj = np.nonzero((c > 0) & (c < 15))
    if not len(ci):
        return []
    cd = c[ci, cj]

    def hx(i, j):                                         # point on the edge (i, j)-(i, j+1): identical for both cells
        a0, a1 = a[i, j], a[i, j + 1]
        t = np.clip((T - a0) / np.where(a1 != a0, a1 - a0, 1.0), 0.0, 1.0)
        return np.stack([j - 0.5 + t, i - 0.5 + 0.0 * t], axis=1)

    def vy(i, j):                                         # point on the edge (i, j)-(i+1, j)
        a0, a1 = a[i, j], a[i + 1, j]
        t = np.clip((T - a0) / np.where(a1 != a0, a1 - a0, 1.0), 0.0, 1.0)
        return np.stack([j - 0.5 + 0.0 * t, i - 0.5 + t], axis=1)
    E = {"t": hx(ci, cj), "b": hx(ci + 1, cj), "l": vy(ci, cj), "r": vy(ci, cj + 1)}
    mid = (a[ci, cj] + a[ci, cj + 1] + a[ci + 1, cj] + a[ci + 1, cj + 1]) / 4.0 >= T
    # one or two segments per cell (tl 8, tr 4, br 2, bl 1); saddles 5 and 10 decided by the cell's middle
    S1 = {1: "lb", 2: "br", 3: "lr", 4: "tr", 6: "tb", 7: "lt", 8: "lt", 9: "tb", 11: "tr", 12: "lr", 13: "br",
          14: "lb"}
    segs = []
    for code, ed in S1.items():
        k = cd == code
        if k.any():
            segs.append(np.stack([E[ed[0]][k], E[ed[1]][k]], axis=1))
    for code, (m_in, m_out) in ((5, (("lt", "br"), ("lb", "tr"))), (10, (("tr", "lb"), ("lt", "br")))):
        for want, eds in ((True, m_in), (False, m_out)):
            k = (cd == code) & (mid == want)
            if k.any():
                for ed in eds:
                    segs.append(np.stack([E[ed[0]][k], E[ed[1]][k]], axis=1))
    S = np.concatenate(segs, axis=0)
    S = S[np.abs(S[:, 0] - S[:, 1]).sum(axis=1) > 1e-9]   # a corner exactly at T gives a zero segment
    lines = shapely.linestrings(S)
    merged = shapely.line_merge(shapely.multilinestrings(lines))
    faces = shapely.get_parts(shapely.polygonize(shapely.get_parts(merged)))
    out = []
    for g in faces:
        if g.is_empty or g.area <= 0:
            continue
        q = g.representative_point()                      # painted face or a hole of one: the alpha at a point inside
        x_, y_ = q.x + 0.5, q.y + 0.5                     # padded array coordinates (pixel centres on whole numbers)
        j0, i0 = int(math.floor(x_)), int(math.floor(y_))
        j0, i0 = min(max(j0, 0), w1 - 2), min(max(i0, 0), h1 - 2)
        fx, fy = x_ - j0, y_ - i0
        v = (a[i0, j0] * (1 - fx) * (1 - fy) + a[i0, j0 + 1] * fx * (1 - fy) + a[i0 + 1, j0] * (1 - fx) * fy +
             a[i0 + 1, j0 + 1] * fx * fy)
        if v >= T:
            out.append(g)
    return out


def trace(A, log):
    """RGBA array -> [(polygon in pixel units, (r, g, b))] of its painted part (rows = picture y, down)"""
    import numpy as np
    import shapely
    M = A[:, :, 3] >= PIC_ALPHA
    if not M.any():
        return []
    h, w = M.shape
    d = np.diff(np.pad(M.astype(np.int8), ((0, 0), (1, 1))), axis=1)
    s_ = np.argwhere(d == 1)
    e_ = np.argwhere(d == -1)
    row, x0, x1 = s_[:, 0], s_[:, 1], e_[:, 1]
    polys = [g for g in contour_polys(A[:, :, 3], PIC_ALPHA) if g.area >= 2.0]   # v1.2: sub-pixel outline
    if not polys:
        return []
    # mean colour of each outline: per run the sum of its pixels (row prefix sums), runs given to the outline that
    # holds their middle
    rgb = A[:, :, :3].astype(np.int32) * M[:, :, None]   # a row sums to at most 255 x width: int32 is enough
    cs = np.concatenate([np.zeros((h, 1, 3), dtype=np.int32), np.cumsum(rgb, axis=1, dtype=np.int32)], axis=1)
    del rgb
    sums = (cs[row, x1] - cs[row, x0]).astype(np.int64)
    del cs
    cnt = (x1 - x0).astype(np.int64)
    pts = shapely.points((x0 + x1) / 2.0, row + 0.5)
    tree = shapely.STRtree(polys)
    pi, gi = tree.query(pts, predicate="within")
    S = np.zeros((len(polys), 3), dtype=np.int64)
    N = np.zeros(len(polys), dtype=np.int64)
    np.add.at(S, gi, sums[pi])
    np.add.at(N, gi, cnt[pi])
    out = []
    for j, P in enumerate(polys):
        c = tuple(int(round(v)) for v in (S[j] / max(1, N[j])))
        out.append((P, c))
    return out


def no_holes(P):
    """a polygon with holes -> parts without one (cut through each hole, up to 200 cuts)"""
    from shapely.geometry import Polygon, LineString
    from shapely.ops import split
    out, todo, n = [], [P], 0
    while todo:
        q = todo.pop()
        if q.is_empty or q.area <= 0:
            continue
        if not q.interiors or n > 200:
            out.append(Polygon(q.exterior) if n > 200 else q)
            continue
        n += 1
        hx = Polygon(q.interiors[0]).representative_point().x
        x0, y0, x1, y1 = q.bounds
        try:
            parts = split(q, LineString([(hx, y0 - 1.0), (hx, y1 + 1.0)]))
            todo.extend(g for g in parts.geoms if g.geom_type == "Polygon")
        except Exception:
            out.append(Polygon(q.exterior))
    return out


# ================================================================ the SVG: every picture placement
def placements(src, NS, tmp, log):
    """[(key, matrix to SVG units incl. the picture's own size, w, h, [clip rings in SVG units], picture id, png)]"""
    import xml.etree.ElementTree as ET
    local, mat_mul, parse_transform = NS["local"], NS["mat_mul"], NS["parse_transform"]
    path_segments, shape_subpaths, flat, parse_css = NS["path_segments"], NS["shape_subpaths"], NS["flat"], NS["parse_css"]
    KEY_ALIAS, KEY_CUT, SKIP_TAGS, SKIP_IDS = NS["KEY_ALIAS"], NS["KEY_CUT"], NS["SKIP_TAGS"], NS["SKIP_IDS"]
    XLINK, ID = NS["XLINK"], NS["ID"]
    pics = {}                                             # picture id -> png path
    root = None
    for ev, el in ET.iterparse(src, events=("end",)):
        if local(el.tag) == "image":
            for k_ in list(el.attrib):
                if k_.endswith("href"):
                    v = el.attrib[k_]
                    if v.startswith("data:image/png;base64,"):
                        b = base64.b64decode(v[22:])
                        pid = hashlib.sha1(b).hexdigest()[:12]
                        if pid not in pics:
                            p_ = os.path.join(tmp, pid + ".png")
                            with open(p_, "wb") as f:
                                f.write(b)
                            pics[pid] = p_
                        el.attrib[k_] = u"pic:" + pid
                    elif v:
                        el.attrib[k_] = u"other"
        if local(el.tag) == "svg":
            root = el
    ids, css = {}, {}
    for el in root.iter():
        if el.get("id"):
            ids[el.get("id")] = el
        if local(el.tag) == "style":
            css.update(parse_css(el.text or ""))

    def style_of(el, st):
        s = dict(st)
        for c in (el.get("class") or "").split():
            s.update(css.get(c, {}))
        for part in (el.get("style") or "").split(";"):
            if ":" in part:
                k, v = part.split(":", 1)
                s[k.strip().lower()] = v.strip()
        for k in ("display", "visibility"):
            if el.get(k) is not None:
                s[k] = el.get(k)
        return s

    def named(i_):
        return bool(i_) and not re.match(r"^(Layer_\d+|g\d*|_?x?\d.*)$", i_)

    def alias(key):                                       # as MasterplanBase read_svg
        for new, old in KEY_ALIAS:
            if key == new or key.startswith(new + "/"):
                key = old + key[len(new):]
                break
        for t_, n_ in KEY_CUT:
            if key == t_ or key.startswith(t_ + "/"):
                return u"/".join(key.split("/")[:len(t_.split("/")) + n_])
        return key
    out, n_other = [], [0]

    def walk(el, m, chain, st, clips, depth=0, via=()):
        for ch in el:
            tag = local(ch.tag)
            if tag in SKIP_TAGS or depth > 60 or ch.get("id") in SKIP_IDS:
                continue
            s = style_of(ch, st)
            if s.get("display") == "none" or s.get("visibility") == "hidden":
                continue
            mm = mat_mul(m, parse_transform(ch.get("transform")))
            if tag in ("g", "a", "switch"):
                i_ = ch.get("id")
                c2 = chain + [i_] if named(i_) else chain
                cp = re.search(r"url\(\s*#([^)\s]+)\s*\)", ch.get("clip-path") or s.get("clip-path") or "")
                cl2 = clips
                if cp and cp.group(1) in ids:
                    R = []
                    for sh in ids[cp.group(1)]:
                        t_ = local(sh.tag)
                        subs = path_segments(sh.get("d")) if t_ == "path" else shape_subpaths(t_, sh)
                        m2 = mat_mul(mm, parse_transform(sh.get("transform")))
                        R += [flat(m2, sp, 2.2) for _c, sp in subs]
                    cl2 = clips + [R]
                walk(ch, mm, c2, s, cl2, depth + 1, via)
            elif tag in ("use", "image"):
                x, y = float(ch.get("x") or 0), float(ch.get("y") or 0)
                m2 = mat_mul(mm, (1.0, 0.0, 0.0, 1.0, x, y))
                tgt = ch
                if tag == "use":
                    href = ch.get(XLINK) or ch.get("href") or ""
                    tgt = ids.get(href.lstrip("#"))
                    if tgt is None or href in via:
                        continue
                    if local(tgt.tag) != "image":
                        wrap_ = ET.Element("g")
                        wrap_.append(tgt)
                        walk(wrap_, m2, chain, s, clips, depth + 1, via + (href,))
                        continue
                w_, h_ = float(tgt.get("width") or 0), float(tgt.get("height") or 0)
                hr = tgt.get(XLINK) or tgt.get("href") or ""
                if w_ <= 0 or h_ <= 0:
                    continue
                if not hr.startswith(u"pic:"):
                    n_other[0] += 1
                    continue
                mt = mat_mul(m2, parse_transform(tgt.get("transform")) if tgt is not ch else ID)
                if tgt is not ch:
                    mt = mat_mul(mt, (1.0, 0.0, 0.0, 1.0, float(tgt.get("x") or 0), float(tgt.get("y") or 0)))
                out.append((alias(u"/".join(chain) or u"_root"), mt, w_, h_, clips, hr[4:], pics[hr[4:]]))
    walk(root, parse_transform(root.get("transform")), [], {}, [])
    _log(log, u"SVG: %d picture placement(s) of %d distinct PNG picture(s)%s" % (
        len(out), len(set(o[5] for o in out)), (u"; %d picture(s) not embedded PNG left out" % n_other[0])
        if n_other[0] else u""))
    return out


def build():
    t0 = time.time()
    log = []
    import shapely
    from shapely.geometry import Polygon
    from shapely import affinity
    NS = mpb_ns(log)
    src = os.path.join(BERGAMA_ROOT, NS["MP_SVG"])
    if not os.path.isfile(src):
        raise RuntimeError(u"%s missing" % src)
    stamp = u"%d/%d" % (os.path.getsize(src), int(os.path.getmtime(src)))
    with open(MP_JSON, encoding="utf-8") as f:
        C = json.load(f)
    if C.get("svg_stamp") != stamp:
        raise RuntimeError(u"masterplan.json (%s) is not from this SVG (%s): run MasterplanBase first" % (
            C.get("svg_stamp"), stamp))
    if os.path.isfile(OUT_JSON) and "--rebuild" not in sys.argv:
        try:
            with open(OUT_JSON, encoding="utf-8") as f:
                if json.load(f).get("svg_stamp") == stamp:
                    _log(log, u"pictures.json is up to date for this SVG: nothing done (--rebuild to force)")
                    return log
        except Exception:
            pass
    KK_, KS_ = tuple(NS.get("KEEP_KEYS") or ()), NS.get("KEEP_SVG")   # v1.1: layers his new file no longer has
    kp_ = os.path.join(CACHE_DIR, "pictures_keep.json")
    if KK_ and not os.path.isfile(kp_) and os.path.isfile(OUT_JSON):
        try:
            with open(OUT_JSON, encoding="utf-8") as f:
                old_ = json.load(f)
            if old_.get("svg") == KS_:
                K_ = {k_: v_ for k_, v_ in old_["layers"].items() if k_.split("/")[0] in KK_}
                with open(kp_, "w", encoding="utf-8") as f:
                    json.dump({"svg": KS_, "svg_stamp": old_.get("svg_stamp"), "layers": K_}, f, ensure_ascii=False)
                _log(log, u"keep (v1.1): %d layer(s) of %s saved to %s" % (len(K_), KS_, kp_))
        except Exception as ex:
            _log(log, u"FLAG keep (v1.1): pictures_keep.json not saved (%s: %s)" % (type(ex).__name__, ex))
    W, upm = tuple(C["matrix"]), float(C["units_per_m"])
    mat_mul, mat_scale = NS["mat_mul"], NS["mat_scale"]
    tmp = tempfile.mkdtemp(prefix="bergama_pictures_")
    PL = placements(src, NS, tmp, log)
    by = {}
    for p in PL:
        by.setdefault(p[5], []).append(p)
    jobs, size = [], {}
    for pid, ps in by.items():
        with open(ps[0][6], "rb") as f:
            pw, ph = png_size(f.read(32))
        # the finest placement decides: its picture width in m / PIC_CELL_M pixels, never more than the picture has
        wm = max(p[2] * mat_scale(p[1]) / upm for p in ps)
        tw = max(2, min(pw, int(math.ceil(wm / PIC_CELL_M))))
        th = max(2, int(round(tw * ph / float(pw))))
        if tw * th > PIC_MAX_PX:
            f_ = math.sqrt(PIC_MAX_PX / float(tw * th))
            tw, th = max(2, int(tw * f_)), max(2, int(th * f_))
        size[pid] = ((pw, ph), (tw, th))
        jobs.append((ps[0][6], os.path.join(tmp, pid + ".raw"), tw, th))
    L, info, n_pc = {}, {}, 0
    for k_ in range(0, len(jobs), 8):                     # 8 pictures at a time: one decoded picture set in memory
        arr = decode_all(jobs[k_:k_ + 8], tmp, log)
        for png, raw, tw, th in jobs[k_:k_ + 8]:
            pid = os.path.basename(png)[:-4]
            t1 = time.time()
            T = trace(arr.pop(png), log)
            ps = by[pid]
            npc = 0
            for key, mt, w_, h_, clips, _pid, _png in ps:
                M = mat_mul(W, mat_mul(mt, (w_ / tw, 0.0, 0.0, h_ / th, 0.0, 0.0)))
                A6 = [M[0], M[2], M[1], M[3], M[4], M[5]]
                CL = None
                for R in clips:                           # nested clips: inside all of them
                    G = shapely.union_all([Polygon([NS["mat_pt"](W, q) for q in r]).buffer(0) for r in R if len(r) >= 3])
                    CL = G if CL is None else CL.intersection(G)
                for P, c in T:
                    G = affinity.affine_transform(P, A6)
                    if CL is not None:
                        G = G.intersection(CL)
                    for g in getattr(G, "geoms", [G]):
                        if g.geom_type != "Polygon" or g.area < PIC_MIN_M2:
                            continue
                        g = g.simplify(PIC_SIMPLIFY_M)
                        for q in no_holes(g):
                            if q.area < PIC_MIN_M2 or q.geom_type != "Polygon":
                                continue
                            L.setdefault(key, []).append(["p", u"%02X%02X%02X" % c, pid, 0.0,
                                                          [[round(x, 2), round(y, 2)] for x, y in q.exterior.coords[:-1]]])
                            npc += 1
            n_pc += npc
            info[pid] = {"px": list(size[pid][0]), "used": list(size[pid][1]), "placements": len(ps), "pieces": npc,
                         "keys": sorted(set(p[0] for p in ps))}
            _log(log, u"picture %s (%d x %d px, traced at %d x %d): %d painted part(s), %d placement(s) -> %d piece(s) "
                      u"in %s (%.1f s)" % (pid, size[pid][0][0], size[pid][0][1], tw, th, len(T), len(ps), npc,
                                           u", ".join(info[pid]["keys"]), time.time() - t1))
            try:
                os.remove(raw)
            except Exception:
                pass
    if KK_ and not any(k_.split("/")[0] in KK_ for k_ in L):   # v1.1
        try:
            with open(kp_, encoding="utf-8") as f:
                K_ = json.load(f)
            L.update(K_["layers"])
            _log(log, u"keep (v1.1): his new file has no %s picture: %d layer(s), %d piece(s) kept from %s (%s)" % (
                u", ".join(KK_), len(K_["layers"]), sum(len(v_) for v_ in K_["layers"].values()), K_.get("svg"),
                u", ".join(sorted(K_["layers"]))))
        except Exception as ex:
            _log(log, u"FLAG keep (v1.1): none kept (%s: %s): no traced trees" % (type(ex).__name__, ex))
    out = {"what": u"the painted parts of Aras's masterplan pictures in survey metres (PictureTrace, see its notes); "
                   u"kind p: painted picture part, fill = its mean colour, stroke field = picture id",
           "version": VERSION, "made": time.strftime("%Y-%m-%d %H:%M"), "svg": os.path.basename(src), "svg_stamp": stamp,
           "cell_m": PIC_CELL_M, "alpha": PIC_ALPHA, "min_m2": PIC_MIN_M2, "layers": L, "pictures": info}
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False)
    for key in sorted(L):
        _log(log, u"key %s: %d piece(s), %.0f m2" % (key, len(L[key]), sum(abs(_area(r[4])) for r in L[key])))
    _log(log, u"%s %s: %d piece(s) from %d picture(s) written to %s (%.1f MB) in %.0f s" % (
        LABEL, VERSION, n_pc, len(info), OUT_JSON, os.path.getsize(OUT_JSON) / 1e6, time.time() - t0))
    return log


def _area(P):
    return 0.5 * sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))


# ================================================================ main
if __name__ == "__main__":
    log_ = []
    try:
        log_ = build()
    except Exception as ex:
        import traceback
        log_.append(u"FLAG %s %s stopped: %s: %s\n%s" % (LABEL, VERSION, type(ex).__name__, ex, traceback.format_exc()))
        print(log_[-1])
    try:
        os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
        with open(LOG_FILE, "w", encoding="utf-8") as f:
            f.write(u"\n".join(log_) + u"\n")
    except Exception:
        pass
