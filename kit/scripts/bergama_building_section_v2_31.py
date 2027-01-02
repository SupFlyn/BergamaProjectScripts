"""bergama_building_section_v2_24.py: building sections in the style Aras chose on 25 Dec 2026 (Urban Agency, exhibition centre Herning, letter W).

python bergama_building_section_v2_24.py kit/Data/building_sections_w_hub.json --model hub.glb --rooms hub.rooms.json --site hub_site.npz --textures DIR --out DIR

Every element has one way of being drawn, taken from W (Aras, 25 Dec 2026: "clear presentation language on every element"):
  cut wall, slab, roof   one strong outline, inside a single        cut glass            one fine line
                         fill, white or grey ("--walls white gray" draws both, one file each)
  ground                 one dark line, below it the soft  column, slab edge    white face between two fine lines
                         earth of our site sections, fading out; below paving, paths, steps and river bed their own material (v2_20)  floor on the ground  the real slab, set into the earth
  glass                  pale blue, solid: nothing shows through  railing              pale solid pane, its handrail and foot rail as modelled
  window and door frame  white between dark lines                 solid wall           solid but pale, no outline; as calm as the glass beside it
  stairs                 white with a line for every step         furniture            a soft colour, no outline
  rooms                  a neutral near white, darker under       people               dark grey, each at the work of the room; simpler the smaller the scale
                         the ceiling as on W; outside white
  outside, by distance   near: land, clear trees; far: houses,   names                small black capitals, one line per storey
                         the same trees paler and mistier        lines behind         three pens by distance: 4 m, 14 m, farther
  trees                  watercolour, each as its own species (bergama_watercolour_trees_v2.py); species from tree layer v39
The line may have one step ("step": [x, at]). The JSON gives the line, the frame, the people and names that differ from the model. "clear_names": [0] = floor levels where lines stop before the names. Rooms are named from the model.
Works when every section prints its cut area and the last line says RESULT ok."""
import argparse, json, os, re, sys
import numpy as np
import cv2
import fitz
import trimesh
from PIL import Image
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "Data")
ARGS, sys.argv = sys.argv, sys.argv[:1]
sys.path.insert(0, HERE)
import bergama_building_axo_v1 as X
from bergama_watercolour_trees_v2 import KIND as TREES, tree
sys.argv = ARGS

PX = float(os.environ.get("SECTION_PX", 0.008))                     # m per picture point; SECTION_PX=0.016 = quick draft
MM = 72 / 25.4
EPS = 0.013                                                         # the cut lies this much behind the line, so faces lying in it do no harm
FONTS = ["C:/Windows/Fonts/arial.ttf", "/Library/Fonts/Arial.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"]
W = {"outline_m": 0.10, "outside_m": 0.045, "thin_white_m": 0.08, "facade_m": 0.05, "ground_m": 0.17, "black": (0.11, 0.11, 0.115), "person": (66, 66, 68),
     # the shade below a ceiling, measured on W: metres below it, light there as a share of the light at the floor
     "fade": ((0, 0.21, 0.45, 0.68, 0.91, 1.14, 1.37, 1.6, 2.0), (0.50, 0.60, 0.66, 0.755, 0.86, 0.93, 0.97, 0.985, 1.0)), "shade": 0.62, "behind": 0.5,
     "above": (1.6, 0.85, 0.7),                                     # the same shade on top of cut floors and roofs: this much shorter, its strength in rooms, in the open
     "room": ((0, 1.5, 3.5), (0.945, 0.965, 0.98)),                 # tone of the rooms, metres below the ceiling
     "pens": ((4, 92, 2), (14, 128, 1), (400, 150, 1)), "soft": 0.85,             # lines behind the cut: up to this distance, grey, width in picture points
     "ink": 0.22, "tree": 0.6, "tree_near": 0.75,                   # strength of the trees: colour, cover of the far ones, of the near ones
     "pane": (224, 234, 240), "glint": 0.55,      # glass: its tint; strength of the light stripes
     "earth_deep": 0.75, "earth_grain": 0.55,
     "walls": {"white": (1, 1, 1), "gray": (0.75, 0.75, 0.755)},     # the single fill of everything cut
     "name_mm": 2.5, "title_mm": 4.0, "label_mm": 3.5, "mark_mm": 2.3}
# element: paint before the grey of the room, strength of its lines, how much of the grey it takes
KIND = {"wall": ((255, 255, 255), 0.13, 0.9), "timber": ((255, 255, 255), 0.09, 0.9), "slab": ((254, 254, 254), 0.8, 0.4), "column": ((255, 255, 255), 0.95, 0.15),
        "frame": ((253, 253, 253), 0.75, 0.3), "stair": ((252, 252, 252), 0.9, 0.5), "leaf": ((238, 233, 226), 0.6, 0.6), "white": ((248, 249, 249), 0.5, 0.6),
        "red": ((212, 160, 156), 0.42, 0.25), "blue": ((186, 207, 212), 0.42, 0.25), "oak": ((222, 206, 186), 0.5, 0.4)}
# elevations: every material its own tone, so that the parts read at once (Aras, 2 Jan 2027)
KIND.update({"e_timber": ((224, 196, 160), 0.9, 1), "e_plaster": ((247, 243, 236), 0.5, 1), "e_stone": ((206, 200, 190), 0.6, 1), "e_concrete": ((226, 225, 221), 0.9, 1),
             "e_post": ((250, 249, 246), 0.95, 1), "e_frame": ((206, 176, 140), 0.8, 1)})
KIND.update({"g_wood": ((200, 166, 126), 0.55, 1), "g_metal": ((132, 134, 136), 0.35, 1), "g_zinc": ((206, 207, 206), 0.45, 1), "g_cloth": ((244, 240, 230), 0.8, 1)})       # tables, benches, chairs, umbrellas
KIND.update({"h" + k[1:]: v for k, v in KIND.items() if k.startswith("g_")})                     # the same standing free in the garden
# the surroundings of an elevation: clear, in watercolour (Aras, 2 Jan 2027: "more detailed [...] however we can see them")
AROUND = {
          "plant": {"Abelia": ((150, 172, 112), (236, 226, 228), 0.35), "lavender": ((154, 172, 136), (158, 140, 190), 0.9), "rockrose": ((148, 170, 122), (214, 150, 174), 0.5), "daisy": ((150, 176, 118), (250, 248, 240), 0.6),
                    "rosemary": ((140, 158, 132), (160, 176, 206), 0.5), "loosestrife": ((150, 172, 120), (176, 110, 160), 0.8), "Shrub": ((138, 162, 104), (176, 192, 130), 0.5), "Reed": ((172, 178, 120), (168, 140, 104), 0.5)}}
# material pictures in elevations (Aras, 2 Jan 2027: "put material textures onto them"): picture, metres that one picture covers (the makers state none: own assumption), strength, rows of boards in it
SKIN = {"e_timber": ("natural_pine_wood_01", 2.5, 1.5), "e_frame": ("natural_pine_wood_01", 2.5, 0.9), "g_wood": ("natural_pine_wood_01", 2.5, 1.0), "e_plaster": ("plaster_light_stucco", 3.0, 3.0),
        "e_stone": ("boardform_concrete_01", 2.0, 0.7, 10), "e_concrete": ("grey_smooth_concrete_01", 3.0, 0.9)}
RAIL = {"glass": (206, 224, 232), "glint": 0.75, "line": (88, 100, 106), "panel": 1.5}      # glass railings in elevations: pane, its stripes of light, top rail and joints, metres from joint to joint (own assumption)
SUN = {"a": 0.25, "b": 0.38, "dark": 0.27, "pane": (196, 213, 222), "glint": 0.35}        # sun from the upper left: metres sideways and up for every metre towards the viewer
LAND = ((3, 25, 60, 110), ((226, 230, 219), (234, 237, 230), (243, 245, 243), (252, 253, 253)))      # the land behind the cut, by distance


# material of the site file -> texture below the ground line, as in the site sections; not named here = earth
UNDER = {"pavers": "pavers", "walk": "pavers", "quay": "quay", "steps": "quay", "stone": "quay", "cycle": "cycle", "asphalt": "asphalt", "riverbed": "riverbed", "wall": "riverbed", "lawn": "planting"}


# Begum's file has Turkish names: the words the drawing needs, in English
ENGLISH = (("^BUILDINGELEMENTPROXY.*railing.*|^BUILDINGELEMENTPROXY.*Korkuluk", lambda m: m.group().replace("BUILDINGELEMENTPROXY", "RAILING")), ("Bergama (roof|railing) glass|Cam - |Cam$", "Glass - "),
           ("Sandalye(si)?", "Chair"), ("Bar-Taburesi", "Bar-Stool"), ("Kanepe|Koltuk", "Sofa"), ("Masas[ıi]|Masa|Sehpa", "Table"), ("Ahşap", "Wood"), ("Kereste", "Timber"),
           ("Beton", "Concrete"), ("Çelik", "Steel"))


def english(n):
    for a, b in ENGLISH:
        n = re.sub(a, b, n)
    return re.sub("@.*?__", "__", n)                                # CLASS@layer__surface -> CLASS__surface


def kind_of(name):
    c, s = name.split("__", 1)
    if c.startswith("FURN") or c == "OBJECT":
        for k, v in (("Chair|Bar-Stool", "red"), ("Sofa|Bean|Ottoman|Blue", "blue"), ("Table|Bench|Wood", "oak")):
            if re.search(k, name):
                return v
        return "white"
    if c in ("SLAB", "CEILING", "COLUMN") and "Wood" in s:                          # sills and end posts of the glass fronts
        return "frame"
    if c == "BEAM":
        return "column"
    if c in ("SLAB", "CEILING", "ROOF"):
        return "slab"
    if c == "DOOR" and "Metal" in s:
        return "leaf"
    return {"STAIR": "stair", "COLUMN": "column", "WINDOW": "frame", "DOOR": "frame"}.get(c, "timber" if "Wood" in s else "wall")


def facade_kind(name):
    c, m = name.split("__", 1)
    if c.startswith("FURN") or c == "OBJECT":
        k = "g_cloth" if "Umbrella" in name else "g_wood" if "Wood" in m else "g_zinc" if re.search("Table-with-Benches|Banklı", name) else "g_metal" if re.search("Metal|Steel|Paint - Dark", m) else kind_of(name)
        return "h" + k[1:] if k.startswith("g_") and re.search("Garden|Banklı", name) else k
    if c == "SITEWALL":
        return "e_stone"
    if "shading" in m:                                              # deck canopies: white skins on grey steel
        return "e_plaster" if "white" in m else "e_concrete"
    if c in ("ROOF", "RAMP") or c in ("WALL", "BEAM") and re.search("Wood|[Tt]imber", m):
        return "e_timber"
    if c in ("WINDOW", "DOOR") or c in ("SLAB", "CEILING", "COLUMN") and "Wood" in m:
        return "e_frame" if "Wood" in m else "leaf"
    return {"COLUMN": "e_post", "BEAM": "e_concrete", "SLAB": "e_concrete", "CEILING": "e_concrete", "STAIR": "e_concrete"}.get(c, "e_plaster")


def sunlit(tris, at, s, size):
    """1 where the sun reaches the surface seen at every point, 0 in the shadow of a nearer part; at = its distance behind the line"""
    global PX
    px, reach, a, b = PX, 45.0, SUN["a"], SUN["b"]
    q = X.clip_z(tris, EPS, reach)
    f = {"x": [s["x"][0] - reach * a, s["x"][1]], "z": [s["z"][0], s["z"][1] + reach * b]}
    PX = 0.02
    n = int((f["z"][1] - f["z"][0]) / PX), int((f["x"][1] - f["x"][0]) / PX)
    d, _ = seen(np.stack([q[..., 0] - a * q[..., 2], q[..., 1] + b * q[..., 2], q[..., 2]], -1), f, n)
    yy, xx = np.mgrid[0:size[0], 0:size[1]].astype(np.float32)
    x, z, on = s["x"][0] + (xx + 0.5) * px, s["z"][1] - (yy + 0.5) * px, at < reach - 1
    t = np.where(on, at, 0).astype(np.float32)
    m = cv2.remap(d.astype(np.float32), (x - a * t - f["x"][0]) / PX - 0.5, (f["z"][1] - z - b * t) / PX - 0.5, cv2.INTER_NEAREST, borderValue=1e3)
    PX = px
    return np.where(on & (m < t - 0.10), 0, 1).astype(np.float32)


def skin(folder, kind, size, s):
    """the picture of a material at true size over the whole drawing, as a factor round 1"""
    f, tile, k, *boards = SKIN[kind]
    q = cv2.imread(os.path.join(folder, f + ".jpg")).astype(np.float32)[..., ::-1]
    n = max(8, int(round(tile / PX)))
    q = cv2.resize(q, (n, n), interpolation=cv2.INTER_AREA)
    q = 1 + k * (q / q.mean((0, 1)) - 1)
    i, j = np.arange(size[0]), np.arange(size[1])
    if boards:                                                      # each row of boards shifted and turned by its own chance, or the picture repeats like brickwork
        rng, b = np.random.default_rng(7), (i * boards[0] // n)
        m = size[1] // n + 2
        flip, move = rng.random((b.max() + 1, m)) < 0.5, rng.integers(0, n, b.max() + 1)
        u = j[None] + move[b][:, None]
        c = u % n
        return q[(i % n)[:, None], np.where(flip[b[:, None], u // n], n - 1 - c, c)].clip(0.55, 1.25)
    return q[i % n][:, j % n].clip(0.55, 1.25)


def rows(yard, s):
    """the furniture in the strip "front" (m) before the line, by sets that stand together: kind, middle and width along the building, its pieces standing on 0 and pressed flat just behind the line; larger sets first"""
    Q = [(n, turned(b, s)) for n, b in yard]
    Q = [(n, q) for n, q in Q if -s.get("front", 0) < q[..., 2].mean() < 0.3]
    if not Q:
        return []
    lo, hi = (np.array([f(q.reshape(-1, 3), axis=0) for _, q in Q]) for f in (np.min, np.max))
    near = np.maximum(lo[:, None] - hi[None], lo[None] - hi[:, None]).max(-1) < 0.35
    lab, out = np.arange(len(Q)), []
    while True:
        new = np.array([lab[k].min() for k in near])
        if (new == lab).all():
            break
        lab = new
    foot_ = {}
    for (n, _), v in zip(Q, lo):
        foot_[n.split("__")[0]] = min(foot_.get(n.split("__")[0], 1e9), v[1])
    for i in np.unique(lab):
        k = np.where(lab == i)[0]
        a, b = lo[k].min(0), hi[k].max(0)
        out.append((Q[k[0]][0], float(a[0] + b[0]) / 2, float(b[0] - a[0]), [(Q[j][0], (Q[j][1] - np.array([0, foot_[Q[j][0].split("__")[0]], a[2]])) * (1, 1, 0.16 / max(b[2] - a[2], 0.16)) + (0, 0, 0.08)) for j in k]))
    return sorted(out, key=lambda q: -q[2])


def tuft(kind, wide, high, seed):
    """a shrub or a flower plant in watercolour: washes of leaves, darker at the foot, dots of its flowers; colour and cover, the foot is the middle of the last row"""
    (leaf, bloom, share), rng = next(v for k, v in AROUND["plant"].items() if k in kind), np.random.default_rng(seed)
    h, w = int(high * 1.1 / PX) + 4, int(wide * 1.2 / PX) + 4
    c, al = np.full((h, w, 3), leaf, np.float32), np.zeros((h, w), np.float32)
    for i in range(int(90 + 60 * wide)):
        u, t = rng.normal(0, 0.24) * wide, rng.uniform(0.05, 1) ** 0.8
        t *= max(0.15, 1 - (2 * u / wide) ** 2 * 0.8)
        p, r_ = (int(w / 2 + u / PX), int(h - t * high * 0.95 / PX)), max(1, int(rng.uniform(0.03, 0.085) / PX))
        flower = t > 0.45 and rng.random() < share * 0.55
        tone = np.array(bloom if flower else leaf, np.float32) * (1 if flower else rng.uniform(0.74, 1.06) * (0.8 + 0.25 * t))
        q = np.zeros((h, w), np.float32)
        cv2.ellipse(q, p, (max(1, int(r_ * (0.55 if flower else 0.5))), int(r_ * (0.7 if flower else 1.5))), float(rng.normal(0, 28)), 0, 360, 1, -1, cv2.LINE_AA)
        q *= rng.uniform(0.55, 0.9)
        c = c * (1 - q[..., None]) + tone * q[..., None]
        al = al + q * (1 - al)
    return c.clip(0, 255), cv2.GaussianBlur(al, (0, 0), 0.7)


def turned(P, s):
    """model x, y, height -> along the section, height, distance behind the cut"""
    a, b, z = P[..., 0], P[..., 1], P[..., 2]
    return {"+y": np.stack([a, z, b - s["at"]], -1), "-x": np.stack([b, z, s["at"] - a], -1), "+x": np.stack([-b, z, a - s["at"]], -1),
            "-y": np.stack([-a, z, s["at"] - b], -1)}[s["looks"]]


def sides(P, s):
    """a section line with one step ("step": [x, at]): both halves as triangles, each from its own line; without a step all of it"""
    q = turned(P, s)
    if "step" not in s:
        return [q]
    x, at = s["step"]
    swap = lambda t: t[..., [2, 1, 0]]
    return [swap(X.clip_z(swap(q), -1e4, x)), swap(X.clip_z(swap(turned(P, dict(s, at=at))), x, 1e4))]


def caps(q, s, half):
    """the cut faces of a solid, only on its half of a stepped line"""
    out = [Polygon(c[:, :2]).buffer(0) for c in X.cap(q, EPS)]
    if "step" not in s:
        return out
    b = box(-1e4, -1e4, s["step"][0], 1e4) if half == 0 else box(s["step"][0], -1e4, 1e4, 1e4)
    return [r for c in out for r in pieces(c.intersection(b))]


def seen(P, s, size):
    """depth picture of triangles: distance behind the cut (1000 = nothing) and the number of the triangle"""
    h, w = size
    Z, I, F = np.full(size, -1e9), np.zeros(size + (1,)), np.full(size, -1, np.int64)
    if len(P):
        V = np.stack([(P[..., 0] - s["x"][0]) / PX, (s["z"][1] - P[..., 1]) / PX, -P[..., 2]], -1)
        X.draw(V, np.zeros((len(V), 1)), np.arange(len(V)), Z, I, F)
    return np.where(F >= 0, -Z, 1e3), F


def edges(D, N, C, K, plain=None):
    """strength of the line at every point: where the depth jumps, two faces meet or the element changes; the nearer element decides.
    plain = frames and door leaves: only their outline, no profiles"""
    plain = np.zeros(D.shape, bool) if plain is None else plain
    out, dep = np.zeros(D.shape, np.float32), np.full(D.shape, 1e3)
    for ax in (0, 1):
        a, b = [slice(None)] * 2, [slice(None)] * 2
        a[ax], b[ax] = slice(0, -1), slice(1, None)
        a, b = tuple(a), tuple(b)
        near, step = np.minimum(D[a], D[b]), np.abs(np.diff(D, axis=ax))
        roll = np.maximum(np.roll(step, 1, ax), np.roll(step, -1, ax))
        e = (near < 900) & ((step > 0.05 + 3 * roll) | (C[a] != C[b]) | (((N[a] * N[b]).sum(-1) < 0.9) & (step < 0.3))) & ~(plain[a] & plain[b] & (step < 0.12))
        k = np.where(step < 0.05, np.maximum(K[a], K[b]), np.minimum(1, 1.8 * np.where(D[a] < D[b], K[a], K[b])))
        k = np.where(step > 0.5, np.maximum(k, 0.75), k) * e         # one thing in front of another: always a clear outline
        out[a] = np.maximum(out[a], k)
        dep[a] = np.where(e, np.minimum(dep[a], near), dep[a])
    return out, dep


def without_bits(e, least):
    """lines without the loose bits: every piece shorter than this many metres goes"""
    n, lab, st, _ = cv2.connectedComponentsWithStats((e > 0).astype(np.uint8), connectivity=8)
    return np.where((np.maximum(st[:, 2], st[:, 3]) * PX < least)[lab], 0, e).astype(np.float32)


def nook(D):
    """0 to 1: how much nearer things stand round a point, for the soft shadow between elements"""
    o = np.zeros(D.shape, np.float32)
    d = np.minimum(D, 60).astype(np.float32)
    for m in (0.12, 0.28, 0.5):
        k = int(m / PX)
        for dy, dx in ((-k, 0), (k // 2, 0), (0, k), (0, -k)):
            v = d - np.roll(d, (-dy, -dx), (0, 1))
            o += np.clip((v - 0.08) / 0.4, 0, 1) * (v < 6)
    return cv2.GaussianBlur(o / 12, (0, 0), 7)


def lay(im, c, al, x, y):
    """picture c with cover al on im, left top at x, y"""
    h, w = al.shape
    y0, y1, x0, x1 = max(0, y), min(im.shape[0], y + h), max(0, x), min(im.shape[1], x + w)
    if y0 < y1 and x0 < x1:
        a = al[y0 - y:y1 - y, x0 - x:x1 - x, None]
        q = c[y0 - y:y1 - y, x0 - x:x1 - x] if c.ndim == 3 else c
        im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - a) + q * a


def earth(g, size, x0, z1, folder, scale, runs):
    """the earth of our site sections (bergama_section_look_v1_11.py, method earth) below the ground line: colour and cover, it fades out downwards"""
    o = json.load(open(os.path.join(DATA, "section_look_v1.json"), encoding="utf-8"))["under"]
    k, deep = 500 / scale, o["earth_m"] * W["earth_deep"]           # the grain on paper as in the 1:500 site sections
    px = int(round(o["px_per_m"] * k))
    f = PX * px
    h, n = int(size[0] * f), int(size[1] * f)
    top = np.interp(x0 + (np.arange(n) + 0.5) / px, *zip(*g))
    d = (top[None, :] - (z1 - (np.arange(h) + 0.5) / px)[:, None]).astype(np.float32)
    w = np.hanning(5 * px)                                          # the lower edge follows a smoothed surface
    soft = np.convolve(np.pad(top, len(w) // 2, mode="edge"), w / w.sum(), "same")[len(w) // 2:][:n]
    fade = np.clip(1 - (d - (top - soft)[None, :]) / deep, 0, 1)
    rnd = np.random.default_rng(3)
    cloud = sum(k * cv2.resize(rnd.integers(0, 255, (h // m + 2, n // m + 2), np.uint8), (n, h), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
                for m, k in ((60, 0.4), (14, 0.3), (2, 0.3)))
    al = np.clip(1.5 * fade ** 1.3 - 0.75 * cloud * (1 - fade), 0, 1) * o["earth_alpha"]
    m = int(json.load(open(os.path.join(DATA, "surface_textures_v1.json"), encoding="utf-8"))["tile_m"] * o["px_per_m"])
    t = np.asarray(Image.open(os.path.join(folder, "soil.png")).convert("RGB").resize((m, m), Image.LANCZOS)).astype(np.float32)
    t = t.mean((0, 1)) + (t - t.mean((0, 1))) * W["earth_grain"]
    c = np.tile(t, (h // m + 1, n // m + 1, 1))[:h, :n]
    x = x0 + (np.arange(n) + 0.5) / px
    for a, b, k in runs:                                            # as in the site sections: the material on top goes down with the earth, darker earth below planting
        here = ((x > a) & (x < b))[None, :]
        if k == "planting":
            v = here * np.clip(1 - d / o["root_zone_m"], 0, 1) * (0.55 + 0.45 * cloud)
            tone = [int(o["root_zone"][i:i + 2], 16) / int("B4A89C"[i:i + 2], 16) for i in (0, 2, 4)]
            c = c * (1 - v[..., None] * (1 - np.array(tone, np.float32)))
        else:
            m = int(json.load(open(os.path.join(DATA, "surface_textures_v1.json"), encoding="utf-8"))["tile_m"] * px)      # slabs in their true size
            t = np.asarray(Image.open(os.path.join(folder, k + ".png")).convert("RGB").resize((m, m), Image.LANCZOS)).astype(np.float32)
            j = np.where(here[0])[0]
            c[:, j] = t[np.arange(h)[:, None] % m, j[None, :] % m] * o["paving_tone"].get(k, o["paving_tone"]["other"])
    big = lambda q: cv2.resize(q, size[::-1], interpolation=cv2.INTER_CUBIC)
    return np.clip(big(c), 0, 255), np.clip(big(al.astype(np.float32)), 0, 1)


def surface(tri, s, x0, x1):
    """height of the land on the section line, a point every 10 cm"""
    E = []
    for t in tri[(tri[..., 2].min(1) < 0) & (tri[..., 2].max(1) >= 0)]:
        h = [t[i][:2] + (t[i - 1][:2] - t[i][:2]) * t[i][2] / (t[i][2] - t[i - 1][2]) for i in range(3) if (t[i][2] < 0) != (t[i - 1][2] < 0)]
        if len(h) == 2:
            E.append(sorted(map(tuple, h)))
    g = []
    for x in np.arange(x0 - 0.5, x1 + 0.51, 0.1):
        z = max([p[1] + (q[1] - p[1]) * (x - p[0]) / max(q[0] - p[0], 1e-9) for p, q in E if p[0] <= x <= q[0]], default=None)
        if any(a <= x <= b for a, b in s["paving"]):
            z = 0.0
        if z is not None:
            g.append((float(x), float(z)))
    for a, b in s["paving"]:                                        # the edge of the paving stands upright
        for v, d in ((a, -1), (b, 1)):
            o = [q for q in g if 0.15 < (q[0] - v) * d < 0.9]
            if o:
                g = [q for q in g if not 0 < (q[0] - v) * d < 0.9] + [(v, 0.0), (v + d * 0.001, float(np.median([q[1] for q in o])))]
    g = sorted(g)                                                   # kerbs and small bumps narrower than 1 m go, steps stay
    x, z = np.array(g).T
    for f, h in ((max, min), (min, max)):
        a = np.array([h(z[np.abs(x - v) < 0.51]) for v in x])
        a = np.array([f(a[np.abs(x - v) < 0.51]) for v in x])
        z = np.where(np.abs(a - z) < 0.3, a, z)
    return [(float(p), float(q)) for p, q in zip(x, z)]


def materials(tri, mat, s, x0, x1, inside):
    """what lies on top of the ground along the section line: [from, to, texture]; nothing below the building and below bare ground"""
    on = (tri[..., 2].min(1) < 0) & (tri[..., 2].max(1) >= 0)
    xs, E = np.arange(x0, x1 + 0.01, 0.05), []
    for t, k in zip(tri[on], mat[on]):
        h = [t[i][:2] + (t[i - 1][:2] - t[i][:2]) * t[i][2] / (t[i][2] - t[i - 1][2]) for i in range(3) if (t[i][2] < 0) != (t[i - 1][2] < 0)]
        if len(h) == 2:
            E.append(sorted(map(tuple, h)) + [k])
    runs = []
    for x in xs:
        k = max([(p[1] + (q[1] - p[1]) * (x - p[0]) / max(q[0] - p[0], 1e-9), k) for p, q, k in E if p[0] <= x <= q[0]], default=(0, "ground"))[1]
        k = "building" if any(a <= x <= b for a, b in inside) else UNDER.get(k, "") or ("pavers" if any(a <= x <= b for a, b in s["paving"]) else "")
        if runs and runs[-1][2] == k:
            runs[-1][1] = float(x)
        else:
            runs.append([float(x), float(x), k])
    while len(runs) > 1:                                            # strips narrower than 0.7 m join the longer neighbour
        j = next((j for j, q in enumerate(runs) if q[1] - q[0] < 0.7 and q[2] != "building"), None)
        if j is None:
            break
        near = [i for i in (j - 1, j + 1) if 0 <= i < len(runs)]
        i = max([i for i in near if runs[i][2] != "building"] or near, key=lambda i: runs[i][1] - runs[i][0])
        runs[i] = [min(runs[i][0], runs[j][0]), max(runs[i][1], runs[j][1]), runs[i][2]]
        runs.pop(j)
        i -= i > j
        while i + 1 < len(runs) and runs[i][2] == runs[i + 1][2]:
            runs[i][1] = runs.pop(i + 1)[1]
        while i and runs[i][2] == runs[i - 1][2]:
            runs[i - 1][1] = runs.pop(i)[1]
            i -= 1
    for p, q in zip(runs, runs[1:]):
        p[1] = q[0] = (p[1] + q[0]) / 2
    return [q for q in runs if q[2] not in ("", "building")]


def pieces(g):
    return [q for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon" and q.area > 1e-4]


def span(q, s, half):
    """from where to where a room lies on the section line"""
    at = s["step"][1] if half else s["at"]
    i = Polygon(q["poly"]).buffer(0).intersection(LineString([(-500, at), (500, at)] if s["looks"][1] == "y" else [(at, -500), (at, 500)]))
    out = []
    for g in getattr(i, "geoms", [i]):
        if g.is_empty or g.geom_type != "LineString":
            continue
        u = sorted(turned(np.array([v[0], v[1], 0.0]), s)[0] for v in np.array(g.bounds).reshape(2, 2))
        if "step" in s:
            u = [max(v, s["step"][0]) if half else min(v, s["step"][0]) for v in u]
        if u[1] - u[0] > 0.05:
            out.append(u)
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("data")
    for k in ("--model", "--rooms", "--site", "--textures", "--out"):
        p.add_argument(k, required=True)
    p.add_argument("--walls", nargs="+", default=["white"], choices=sorted(W["walls"]))
    a = p.parse_args()
    J = json.load(open(a.data, encoding="utf-8"))
    os.makedirs(a.out, exist_ok=True)
    parts = [(english(n.replace("BUILDINGELEMENTPROXY@Interior", "OBJECT@Interior")), b) for n, g in trimesh.load(a.model).geometry.items() if not n.startswith("SITE") for b in X.bodies(g)]
    rooms = json.load(open(a.rooms, encoding="utf-8"))["rooms"]
    S = np.load(a.site)
    beside = [(n, S[k].astype(float)) for k, n in (("rail", "RAILING@Site__Glass"), ("wall", "SITEWALL__Terrace wall")) if k in S.files and len(S[k])]
    houses = [(k, S[k].astype(float)) for k in ("house", "roof", "land") if k in S.files]
    low, high = (f([f(q.reshape(-1, 3)[:, :2], axis=0) for _, q in parts], axis=0) for f in (np.min, np.max))
    if all(s.get("elevation") for s in J["sections"]):              # only the terrace walls of this building, not those far behind it
        beside = [(n, q[(np.maximum(low - q.mean(1)[:, :2], q.mean(1)[:, :2] - high) < 8).all(1)] if n.startswith("SITEWALL") else q) for n, q in beside]
        beside = [(n, q) for n, q in beside if len(q)]
    mid = S["tri"].mean(1)[:, :2]
    under = ((mid > low) & (mid < high)).all(1)                     # under the building: without the pit that the site file has there
    keep = ((S["tri"][..., 2].max(1) > -4.6) | ~under) & (S["mat"] != "kerb")
    parts, yard = parts + beside, []
    if J.get("garden"):                                             # tables, benches, chairs of the site beside the building, as in its model
        yard = [(n, b) for n, g in trimesh.load(os.path.join(os.path.dirname(os.path.abspath(a.data)), J["garden"])).geometry.items() for b in X.bodies(g)]
    built = np.isin(S["mat"][keep], ["steps", "wall", "stone", "quay", "pavers", "deck"])
    site, trees = S["tri"][keep].astype(float), json.loads(str(S["trees"]))
    odd = sorted({t[0] for t in trees if t[0].startswith(("Tree", "Pine")) and t[0][5:] not in TREES})
    if odd:
        sys.exit("FLAG no species for: " + ", ".join(odd) + ". Run add_species.py on the site data first")
    cut_out = {e["file"][:-4]: e for k, v in json.load(open(os.path.join(DATA, "cutouts", "cutouts.json"), encoding="utf-8"))["cutouts"].items()
               if k.startswith("person") for e in (v if isinstance(v, list) else [v])}
    for q in os.listdir(os.path.join(DATA, "cutouts", "people_rb")):
        if q.endswith(".json"):                                    # silhouettes of the 3D people, one per side
            for k, v in json.load(open(os.path.join(DATA, "cutouts", "people_rb", q))).items():
                cut_out["%s_%s" % (q[:-5], k)] = dict(v, file="people_rb/%s_%s.png" % (q[:-5], k))
    face = next(q for q in FONTS if os.path.isfile(q))
    font = fitz.Font(fontfile=face)
    flags = []
    for s in J["sections"]:
        (x0, x1), (z0, z1) = s["x"], s["z"]
        size = int(round((z1 - z0) / PX)), int(round((x1 - x0) / PX))
        col = lambda x: (x - x0) / PX
        row = lambda z: (z1 - z) / PX
        # ---- what is cut, what stands behind
        cut_, tri, name, pane, bars, own, posts = {}, [], [], [], [], ([], []), []
        for n, b in parts:
            loose, glass = n.startswith(("FURN", "OBJECT", "RAILING")), bool(re.search("__Glass", n))
            key = "glass" if glass else "frame" if n.startswith(("WINDOW", "DOOR")) else n.replace("CEILING", "SLAB")
            for half, q in enumerate(sides(b, s)):
                if s.get("elevation") and n.startswith("SITEWALL"):
                    q = q[q[..., 2].min(1) < 30]                    # a terrace wall behind the building would hang in the white
                if not len(q) or q[..., 2].max() < EPS:
                    continue
                if n.startswith("COLUMN"):                          # a post on the line is drawn whole, a leaning one would leave a loose oval
                    q = q + np.array([0, 0, max(0, 2 * EPS - q[..., 2].min())])
                if q[..., 2].min() < EPS and not loose:
                    cut_.setdefault((key, half), []).append(turned(b, s if half == 0 else dict(s, at=s["step"][1])))
                q = X.clip_z(q, EPS, 12 if "@Site" in n and not s.get("elevation") else 500)     # railings of the site only near the cut
                if n.startswith("RAILING"):
                    (bars if "@Site" in n else own[0 if glass else 1]).append(q)      # railings of the building: glass and rails each as modelled
                    c = turned(b, s if half == 0 else dict(s, at=s["step"][1]))
                    c = c[(c[..., 2].min(1) < EPS) & (c[..., 2].max(1) >= EPS)].reshape(-1, 3)
                    if len(c) and np.ptp(c[:, 0]) < 0.25 and ("step" not in s or (c[:, 0].mean() > s["step"][0]) == bool(half)):
                        posts.append((float(c[:, 0].mean()), float(c[:, 1].min()), float(c[:, 1].max())))
                elif glass and not n.startswith("OBJECT"):
                    pane.append(q)
                else:
                    tri.append(q)
                    name += [facade_kind(n) if s.get("elevation") else kind_of(n)] * len(q)
        land = np.concatenate(sides(site, s))
        g = surface(land, s, x0, x1)
        if s.get("ground"):                                         # an elevation: the ground where it meets the walls, [from x, line of the wall]
            foot = [np.interp(np.arange(x0 - 0.5, x1 + 0.51, 0.1), *zip(*surface(np.concatenate(sides(site, dict(s, at=v))), dict(s, at=v), x0, x1))) for _, v in s["ground"]]
            g = [(float(x), float(np.interp(x, [u for u, _ in s["ground"]], [h[i] for h in foot]))) for i, x in enumerate(np.arange(x0 - 0.5, x1 + 0.51, 0.1))]
        on_line = lambda x: float(np.interp(x, *zip(*g)))
        taken = []
        for kind, x, w, q in rows(yard, s):                         # the sets in front, one beside the other at their own places along the building, on the ground line
            if x0 + 1 < x - w / 2 and x + w / 2 < x1 - 1 and all(abs(x - u) > (w + v) / 2 + 0.25 for u, v in taken):
                taken.append((x, w))
                at_ = {}
                for n, t in q:                                       # every chair, table, bench by itself, as the ground slopes
                    at_.setdefault(n.split("__")[0], []).append(t[..., 0])
                at_ = {n: float(min(v.min() for v in q_) + max(v.max() for v in q_)) / 2 for n, q_ in at_.items()}
                for n, t in q:
                    tri.append(t + np.array([0, on_line(at_[n.split("__")[0]]) + 0.01, 0]))
                    name += [facade_kind(n)] * len(t)
        if taken:
            print("   on the ground line: %d of %d sets of outdoor furniture, at x %s" % (len(taken), len(rows(yard, s)), ", ".join("%.1f" % q[0] for q in sorted(taken))))
        P = np.concatenate(tri)
        D, F = seen(P, s, size)
        G, GF = seen(np.concatenate(pane), s, size)
        GF = np.where(GF >= 0, np.repeat(np.arange(len(pane)), [len(q) for q in pane])[GF], -1)        # which pane of glass
        R, _ = seen(np.concatenate(bars) if bars else np.zeros((0, 3, 3)), s, size)
        R = cv2.morphologyEx(R.astype(np.float32), cv2.MORPH_OPEN, np.ones((int(0.14 / PX), int(0.2 / PX)), np.uint8))      # the bars closed to one pane
        RG, RS = (seen(np.concatenate(q) if q else np.zeros((0, 3, 3)), s, size)[0] for q in own)
        rail, metal = (R < 900) & (R < D), (RS < 900) & (RS < D + 0.02)
        hard = np.concatenate([np.zeros((0, 3, 3))] + sides(site[built], s))      # stairs, paving, walls of the site
        more = {k: np.concatenate(sides(q, s)) for k, q in houses}
        L, _ = seen(np.concatenate([X.clip_z(land, EPS, 110)] + ([X.clip_z(more["land"], 25, 110)] if "land" in more else [])), s, size)
        L = cv2.morphologyEx(L.astype(np.float32), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) if s.get("elevation") else L      # hairlines between two pieces of land
        Q, QF = seen(X.clip_z(hard, EPS, 60), s, size)
        nQ = np.cross(*[X.clip_z(hard, EPS, 60)[:, i] - X.clip_z(hard, EPS, 60)[:, 0] for i in (1, 2)])
        nQ = np.abs(nQ / np.maximum(np.linalg.norm(nQ, axis=1), 1e-12)[:, None])
        Q = np.where(Q < L + (0.004 if s.get("elevation") else 0.05), Q, 1e3)
        V, VF = seen(np.concatenate([X.clip_z(more[k], 12, 120) for k in ("house", "roof")]) if "house" in more else np.zeros((0, 3, 3)), s, size)
        body0 = np.minimum(D, G)                                    # the land hides what stands behind it, the building hides the land
        hid = (L < body0 - 0.3) & (L > 0.3)
        if s.get("ground"):                                         # the walls go down to the ground line, no land in front of their foot
            hid &= (z1 - (np.arange(size[0])[:, None] + 0.5) * PX) > np.interp(x0 + (np.arange(size[1]) + 0.5) * PX, *zip(*g)) + 0.6
        D, F, G, GF, rail = np.where(hid, 1e3, D), np.where(hid, -1, F), np.where(hid, 1e3, G), np.where(hid, -1, GF), rail & (L > R - 0.3)
        metal &= L > RS - 0.3
        n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
        n = np.abs(n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None])
        has = F >= 0
        keys = sorted(KIND)
        code = np.array([keys.index(q) for q in name])
        C = np.where(has, code[F], -1)
        N = np.where(has[..., None], n[F], 0)
        val = lambda i, none: np.where(has, np.array([KIND[k][i] for k in keys], np.float32)[C], none).astype(np.float32)
        # ---- the back: mist, pale trees, land, real trees
        im = np.full(size + (3,), 255, np.float32)
        T, tall = [], s.get("elevation")
        wall_ = body0 < 900
        reach_x = np.where(wall_.any(0))[0]
        reach_x = (x0 + reach_x[0] * PX, x0 + reach_x[-1] * PX) if len(reach_x) else (0, 0)
        left_out = 0
        for i, (lib, x, y, z, w, h) in enumerate(trees):
            q = turned(np.array([x, y, z]), s)
            if lib.startswith("Tree ") and 0.5 < q[2] < s.get("tree_depth", 150) and x0 - 8 < q[0] < x1 + 8:
                if tall and q[2] < s.get("back", 0) + 1 and reach_x[0] - 0.3 * w < q[0] < reach_x[1] + 0.3 * w:
                    left_out += 1                                   # it stands between the line and the building and would hide the front
                    continue
                T.append((float(q[2]), float(q[0]), z, h, i))
        T.sort(reverse=True)
        free = lambda t: (~hides[max(0, int(row(t[2] + 0.9 * t[3]))):max(1, int(row(t[2] + 0.3 * t[3]))), max(0, int(col(t[1] - 1.5))):max(1, int(col(t[1] + 1.5)))]).mean() if x0 + 2 < t[1] < x1 - 2 else 0
        hides = np.minimum(D, G) < 900
        near = {t[4] for t in [t for t in sorted(T) if free(t) > 0.5][:s.get("near_trees", 6)]}      # the nearest that are not behind the building
        tone = np.stack([np.interp(L, LAND[0], [q[i] for q in LAND[1]]) for i in range(3)], -1).astype(np.float32)
        tone = np.where((Q < 900)[..., None], np.interp(Q, [3, 60], [241, 250])[..., None], tone).astype(np.float32)
        nH = np.where((VF >= 0) & (V < L), V, 1e3)
        ink = J.get("ink", W["ink"])                                # the trees of the sections, in elevations too (Aras, 2 Jan)
        for v, x, z, h, i in [(t, None, 0, 0, 0) for t in (80, 45, 0)] + T:      # far to near: houses and land first by bands, then the trees
            if x is None:
                w_ = np.interp(nH, [12, 40, 80, 120], [216, 227, 240, 251]).astype(np.float32)[..., None]
                k = ((nH >= v) & (nH < 900)).astype(np.float32)[..., None]
                im = im * (1 - k) + w_ * k
                k = cv2.GaussianBlur(((L >= v) & (L < 900) & (nH > 900)).astype(np.float32), (0, 0), 0.8)[..., None]
                im = im * (1 - k) + tone * k
        e, dep = edges(nH, np.ones(size + (3,)), (nH < 900).astype(int), np.full(size, 0.6, np.float32))
        k = cv2.GaussianBlur(e, (0, 0), 0.6)[..., None]
        eQ, dQ = edges(Q, np.where((Q < 900)[..., None], nQ[QF], 0), (Q < 900).astype(int), np.full(size, 0.5, np.float32))
        eQ = cv2.GaussianBlur(without_bits(eQ, 0.8), (0, 0), 0.6)[..., None]
        im = im * (1 - k) + np.minimum(np.interp(dep, [12, 50, 120], [150, 190, 240]).astype(np.float32)[..., None], im) * k
        im = im * (1 - eQ) + np.minimum(np.interp(dQ, [3, 60], [130, 225]).astype(np.float32)[..., None], im) * eQ
        if tall:                                                    # no filling and no lines of the land: white down to the ground line (Aras, 2 Jan: "get rid of the filling inside of that ground")
            im[:] = 255
            T = [(v, x, on_line(x), h, i) for v, x, z, h, i in T]   # the hill behind is white, so every tree stands on the ground line, not on the hill (Aras, 2 Jan: "flying")
        for v, x, z, h, i in T:
            c, al = tree(trees[i][0][5:], h, trees[i][4], 0 if i in near else v, 1000 + i, PX, ink)
            k = W["tree_near"] if i in near else W["tree"]
            c = 255 - (255 - c) * k                                 # pale by its colour, not see-through
            u, w_ = int(col(x)) - al.shape[1] // 2, int(row(z - 0.1)) - al.shape[0]
            y_, x_ = slice(max(0, w_), max(0, w_ + al.shape[0])), slice(max(0, u), max(0, u + al.shape[1]))
            al = al.copy()
            m = np.ones((y_.stop - y_.start, x_.stop - x_.start)) if tall else np.minimum(L, nH)[y_, x_] > v - 1.5                  # land and houses in front hide the foot
            al[max(0, -w_):max(0, -w_) + m.shape[0], max(0, -u):max(0, -u) + m.shape[1]] *= m
            lay(im, c, al, u, w_)
        back = im.copy()
        # ---- the building behind the cut
        paint = np.array([KIND[k][0] for k in keys], np.float32)[C] * (1 - 0.02 * N[..., :1]).astype(np.float32)
        far = np.clip((D - 1 - s.get("back", 0)) / 14, 0, 1)[..., None].astype(np.float32) * 0.45
        far = far * (0.25 if s.get("elevation") else 1)
        paint = paint * (1 - far) + 252 * far                       # what stands farther back is paler
        rng = np.random.default_rng(7)                              # boards of the timber walls: fine streaks along the wall
        wood = cv2.resize(rng.normal(0, 1, (size[0] // 4 + 1, size[1] // 160 + 1)).astype(np.float32), (size[1], size[0]), interpolation=cv2.INTER_LINEAR)
        paint += (wood * np.select([C == keys.index("timber"), np.isin(C, [keys.index("oak"), keys.index("leaf")])], [0, 2.6], 0))[..., None].astype(np.float32)
        if J.get("skins"):
            for k_ in SKIN:
                q = np.isin(C, [i for i, k in enumerate(keys) if k == k_ or k == "h" + k_[1:] and k_[0] == "g"])
                if q.any():
                    paint = np.where(q[..., None], (paint * skin(J["skins"], k_, size, s)).clip(0, 255), paint).astype(np.float32)
        im = np.where(has[..., None], paint, im)
        pane_ = (G < D) & (G < 900)
        body = has | pane_
        solid = [c for (k, half), q in cut_.items() if k not in ("glass", "frame") for r in list(q) + ([np.concatenate(q)] if len(q) > 1 else []) for c in caps(r, s, half)]
        U = unary_union([q.buffer(0.012, join_style=2) for q in solid]).buffer(-0.012, join_style=2)
        gx = LineString(g)
        under = Polygon(g + [(g[-1][0], z0 - 5), (g[0][0], z0 - 5)]).buffer(0)
        dug = unary_union([c for (k, half), q in cut_.items() if k.startswith(("SLAB", "WALL", "SITEWALL")) for r in list(q) + [np.concatenate(q)]
                           for c in caps(r, s, half) if c.bounds[1] < -0.04 and c.bounds[3] < 0.05])
        dug = unary_union(pieces(dug.buffer(0.12, join_style=2).buffer(-0.12, join_style=2)))      # the floor slab and the terrace wall, set into the earth
        U = [q for q in pieces(U.buffer(-0.01).buffer(0.01, join_style=2)) if q.area > 0.004]
        M = np.zeros(size, np.uint8)
        for q in U:
            cv2.fillPoly(M, [np.round([(col(x), row(z)) for x, z in c.coords]).astype(np.int32) for c in [q.exterior] + list(q.interiors)], 1)
        n_, lab, st, _ = cv2.connectedComponentsWithStats((body & (M == 0)).astype(np.uint8), connectivity=8)
        bit = (np.maximum(st[:, 2], st[:, 3]) * PX < 0.8)[lab] & body & (M == 0) & ~np.isin(C, [i for i, k in enumerate(keys) if k[:2] in ("g_", "h_")])      # scraps of a far roof beside a cut wall
        im, D, has, pane_, rail = np.where(bit[..., None], back, im), np.where(bit, 1e3, D), has & ~bit, pane_ & ~bit, rail & ~bit
        C, body = np.where(bit, -1, C), body & ~bit
        # ---- the rooms on the line: a cool tone from floor to ceiling, so inside and outside differ at once
        inside = np.zeros(size, bool)
        for half, q in [(h, q) for h in ((0, 1) if "step" in s else (0,)) for q in rooms]:
            for u in span(q, s, half):
                zf = int(row(q["z0"]))
                for j in range(max(0, int(col(u[0] - 0.12))), min(size[1], int(col(u[1] + 0.12)))):
                    top_ = np.flatnonzero(M[:max(0, zf - int(2.45 / PX)), j])
                    if len(top_):
                        inside[top_[-1]:zf + 4, j] = True
        shut = M.copy()                                             # also halls without a room name: closed in by the cut, with the floor slab of the building below
        for (k, half), q in cut_.items():
            if k in ("glass", "frame"):
                c = np.concatenate(q)
                c = c[(c[..., 2].min(1) < EPS) & (c[..., 2].max(1) >= EPS)]
                for v in c:
                    cv2.line(shut, (int(col(v[:, 0].mean())), int(row(v[:, 1].min()))), (int(col(v[:, 0].mean())), int(row(v[:, 1].max()))), 1, 5)
        shut[int(row(0)) + 2:] = 1
        n_, lab = cv2.connectedComponents((shut == 0).astype(np.uint8), connectivity=4)
        open_ = np.isin(np.arange(n_), np.unique(np.r_[lab[0], lab[:, 0], lab[:, -1]]))
        over = np.zeros(size[1], bool)
        for q in pieces(dug):
            if q.bounds[2] - q.bounds[0] > 2:
                over[max(0, int(col(q.bounds[0]))):int(col(q.bounds[2]))] = True
        all_n, on_n = np.bincount(lab.ravel(), minlength=n_), np.bincount(lab[:, over].ravel(), minlength=n_)
        inside |= (~open_ & (on_n > 0.8 * all_n))[lab]              # a passage below a roof has no floor slab of its own and stays outside
        inside &= M == 0
        outer = body & ~inside & (M == 0)
        d, d2 = np.full(size, 1e6, np.float32), np.full(size, 1e6, np.float32)
        run, run2, far2 = np.full(size[1], 1e6, np.float32), np.full(size[1], 1e6, np.float32), np.full(size[1], 1e6)
        slab, front = C == keys.index("slab"), np.minimum(np.where(pane_, G, D), np.where(rail, R, np.where(RG < D, RG, 1e3)))
        hang, low_ = np.zeros(size[1], bool), np.isin(C, [keys.index("slab"), keys.index("column")]) & ~pane_
        for j in range(size[0]):
            hang = (M[j] > 0) | (hang & low_[j])                    # beams and roof strips right below the cut: the shade starts under them
            run = np.where(hang, 0, run + PX)
            run2, far2 = np.where(slab[j], 0, np.where(M[j] > 0, 1e6, run2 + PX)), np.where(slab[j], D[j], far2)
            d[j], d2[j] = run, np.where(~slab[j] & (front[j] > far2 + 0.1), run2, 1e6)
        up, rise, high = np.full(size, 1e6, np.float32), np.full(size[1], 1e6, np.float32), int(row(2.0))
        for j in range(size[0] - 1, -1, -1):                        # the shade on top: in rooms from the floor, in the open only from roofs and decks, not from the ground
            rise = np.where((M[j] > 0) & (inside[max(j - 3, 0)] | (j < high)), 0, np.where(M[j] > 0, 1e6, rise + PX))
            up[j] = rise
        # ---- glass: solid panes
        yy, xx = np.mgrid[0:size[0], 0:size[1]].astype(np.float32) * PX
        q = (xx + yy) % 4.2                                         # two slanting stripes of light, the sign for glass
        q = np.maximum(np.clip(1 - np.abs(q - 0.45) / 0.3 + 0.25, 0, 1), np.clip(1 - np.abs(q - 1.0) / 0.1 + 0.25, 0, 1)) * (SUN if s.get("elevation") else W)["glint"]
        tint = np.array((SUN if s.get("elevation") else W)["pane"], np.float32) * (1 - q[..., None]) + 252 * q[..., None]
        haze = pane_[..., None].astype(np.float32)                  # no transparency: a pane hides all behind it
        im = (im * (1 - haze) + tint * haze).astype(np.float32)
        rail, metal, RG = rail & ~(pane_ & (R > G)), metal & ~(pane_ & (RS > G)), np.where(pane_ & (RG > G), 1e3, RG)      # no railing behind a pane
        shield = pane_ | rail | ((RG < 900) & (RG < D))
        outer, body = outer & (pane_ | ~shield), body & (pane_ | ~shield)      # a glass railing outside: one even tone, no traces of what stands behind it
        top = rail & ~np.roll(rail, int(0.06 / PX), 0)
        top = cv2.morphologyEx(top.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 5), np.uint8))
        n_, lab, st, _ = cv2.connectedComponentsWithStats(top, connectivity=8)
        top = (top > 0) & rail & (st[:, 2] * PX > 0.5)[lab]         # no dots where a railing is seen from its end
        h_ = (rail | ((RG < 900) & (RG < D)))[..., None] * 1.0
        if s.get("elevation"):
            q = (xx + yy) % 2.1
            q = (np.maximum(np.clip(1 - np.abs(q - 0.3) / 0.14, 0, 1), np.clip(1 - np.abs(q - 0.62) / 0.05, 0, 1)) * RAIL["glint"])[..., None]
            im = im * (1 - h_) + (np.array(RAIL["glass"], np.float32) * (1 - q) + 252 * q) * h_
        else:
            im = im * (1 - h_) + np.array((240, 245, 247), np.float32) * h_
        soft = lambda q: cv2.GaussianBlur(cv2.blur((1 - np.interp(q, *W["fade"])).astype(np.float32), (int(0.5 / PX) | 1, 1)), (0, 0), 1.2)
        k = np.maximum(soft(d) * (d < 50) * inside, soft(d2) * (d2 < 50) * W["behind"] * body) * W["shade"]
        q = soft(up * W["above"][0]) * (up < 50)
        q = np.where(inside, q * W["above"][1], cv2.GaussianBlur(q, (0, 0), sigmaX=0.45 / PX, sigmaY=1) * W["above"][2])      # above a roof it ends softly at the eaves
        k = np.maximum(k, q * (M == 0) * W["shade"])
        take = np.where(shield, 0.9, val(2, 0.9)).astype(np.float32)      # a pane takes the shade like a wall, whatever stands behind it
        if s.get("elevation"):                                      # a facade: full shade below roofs and floors, and the shade on top of the roof line
            at = np.where(body, front, 1e3)
            lit = sunlit(np.concatenate([P] + pane), at, s, size)
            k = (1 - cv2.GaussianBlur(lit, (0, 0), 1.3)) * SUN["dark"] * np.where(rail, 0.3, 1)
            up, rise = np.full(size, 1e6, np.float32), np.full(size[1], 1e6, np.float32)
            for j in range(size[0] - 1, -1, -1):
                rise = np.where(body[j], 0, rise + PX)
                up[j] = rise
            q = cv2.GaussianBlur(soft(up * W["above"][0]) * (up < 50), (0, 0), sigmaX=0.45 / PX, sigmaY=1) * W["above"][2] * W["shade"]
            k = np.maximum(k, q * ~body * ~rail * (np.cumsum(body, 0) == 0))      # only above the top of the building
        take = np.ones_like(take) if s.get("elevation") else take
        k = 1 - k * take                                      # columns, slabs and frames stay whiter than the walls
        k *= 1 - 0.03 * nook(front) * (front < 900)
        tone = np.where(inside, np.interp(np.minimum(d, 50), *W["room"]), 1).astype(np.float32)
        tone = 1 - (1 - tone) * (0.45 + 0.55 * np.where(shield, 1, val(2, 1)))            # white elements keep a little less of it
        im *= np.where(outer[..., None] & (not s.get("elevation")), np.array((0.972, 0.968, 0.958), np.float32), 1)        # the building seen from outside: solid, a little darker and warmer than the sky
        im *= (k * tone)[..., None] * np.array([0.998, 1.0, 1.0], np.float32) ** (12 * (1 - (k * tone)[..., None]))
        busy = np.zeros(size, np.float32)                           # lines and people, the room names keep off them
        # ---- lines
        e, dep = edges(D, N, C, val(1, 0), np.isin(C, [keys.index("frame"), keys.index("leaf")]) & (D > 25))
        for k in (np.ones((1, 5), np.uint8), np.ones((5, 1), np.uint8)):      # a gently sloping line (roof, leaning post) without dashes at its pixel steps
            full = cv2.morphologyEx(e, cv2.MORPH_CLOSE, k)
            dep = np.where((e == 0) & (full > 0), cv2.erode(dep, k), dep)
            e = full
        g_, dep2 = edges(np.where(pane_, G, 1e3), np.ones(size + (3,)), np.where(pane_, 1, 0), np.full(size, 0.45, np.float32))
        if "step" in s:                                             # no line where the section line steps
            j = int(col(s["step"][0]))
            e[:, j - 2:j + 3] = 0
            g_[:, j - 2:j + 3] = 0
        for ax in (0, 1):                                           # the joint between two panes of glass
            q = (np.roll(GF, 1, ax) != GF) & pane_ & np.roll(pane_, 1, ax) & (np.abs(np.roll(G, 1, ax) - G) < 0.4)
            g_, dep2 = np.where(q, 0.45, g_).astype(np.float32), np.where(q, G, dep2)
        mass = cv2.morphologyEx((e > 0).astype(np.uint8), cv2.MORPH_OPEN, np.ones((4, 4), np.uint8)) > 0      # a surface seen almost from its edge: many lines side by side make a dark patch
        q = np.where(has, D, 1e3).astype(np.float32)
        e = np.where(mass & (cv2.dilate(np.where(mass, -1, q).astype(np.float32), np.ones((3, 3), np.uint8)) - q < 0.45), 0, e).astype(np.float32)      # keep only its outline
        e, g_ = without_bits(e, 0.45), without_bits(g_, 0.6)
        screen = np.minimum(np.where(rail, R, 1e3), np.where(RG < D, RG, 1e3))      # a glass railing hides all lines behind it, also panes, doors and the rails of a ramp
        g_ = np.where(screen < np.where(pane_, G, 1e3) - 0.05, 0, g_).astype(np.float32)
        metal &= RS < screen + 0.15
        if s.get("elevation"):                                      # top rail, foot rail and the joints between the glass panels
            q = (h_[..., 0] > 0)
            w_ = max(2, int(0.045 / PX))
            edge = q & ~np.roll(q, w_, 0) | q & ~np.roll(q, -max(1, w_ // 2), 0)
            j = np.zeros(size[1], bool)
            j[[int(col(v)) for v in np.arange(np.ceil(x0 / RAIL["panel"]) * RAIL["panel"], x1, RAIL["panel"])]] = True
            j = cv2.dilate(j[None].astype(np.uint8), np.ones((1, max(1, int(0.015 / PX))), np.uint8))[0] > 0
            bars_ = np.maximum(edge * 0.9, (q & j[None]) * 0.5).astype(np.float32)
            bars_ = (cv2.GaussianBlur(bars_, (0, 0), 0.5) * q)[..., None]
        veil = (pane_ & (D > G)) | rail | ((RG < 900) & (RG < D))      # what stands behind a pane has no lines
        e = np.where(veil, 0, e).astype(np.float32)
        last = 0
        for reach, tone, wide in s.get("pens", W["pens"]):                         # three pens: the farther, the thinner and the paler
            for e_, dep_ in ((np.where(e > 0, 0, g_), dep2), (e, dep)):
                q = np.where((dep_ >= last) & (dep_ < reach), e_, 0).astype(np.float32)
                t = cv2.GaussianBlur(cv2.dilate(q, np.ones((wide, wide), np.uint8)), (0, 0), W["soft"])[..., None]
                im = im * (1 - t) + np.minimum(tone, im) * t
                busy = np.maximum(busy, t[..., 0] * (t[..., 0] > 0.1))
            last = reach
        t = cv2.GaussianBlur(top.astype(np.float32), (0, 0), W["soft"])[..., None]                       # the rail on top of the pane
        im = im * (1 - t) + np.interp(R, [0, 8, 20, 40], [95, 115, 150, 195])[..., None] * t
        busy = np.maximum(busy, t[..., 0])
        if s.get("elevation"):
            im = im * (1 - bars_) + np.array(RAIL["line"], np.float32) * bars_
        t = cv2.GaussianBlur((metal & (M == 0)).astype(np.float32), (0, 0), W["soft"])[..., None]       # handrails, foot rails, posts
        tone = np.interp(RS, [0, 8, 20, 40], [95, 115, 150, 195]) + 60 * (pane_ & (RS > G))
        im = im * (1 - t) + np.minimum(tone[..., None], im) * t
        busy = np.maximum(busy, t[..., 0])
        if s.get("elevation"):                                      # the outline of the building against what lies behind it
            near_, loose_ = 40 + s.get("back", 0), np.isin(C, [keys.index(q) for q in ("h_wood", "h_metal", "h_zinc", "h_cloth")]) & has
            m = cv2.morphologyEx(((body & ~loose_) | (rail & (R < near_)) | (hid & (body0 < near_)) | ((RG < 900) & (RG < D))).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
            n_, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
            m = m * (st[:, 4] * PX * PX > 8)[lab]
            q = np.zeros(size, np.uint8)
            cv2.drawContours(q, [c for c in cv2.findContours(m.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)[0] if cv2.contourArea(c) * PX * PX > 1.5], -1, 1, max(1, int(round(W["facade_m"] / PX))))
            t = cv2.GaussianBlur((q * ~(cv2.dilate((hid & (body0 < near_)).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0)).astype(np.float32), (0, 0), 0.7)[..., None]      # not where the land hides the foot
            im = im * (1 - t) + 255 * np.array(W["black"], np.float32) * t
        q = np.array([(col(x), row(z - 0.02)) for x, z in g] + [(size[1] + 9, size[0] + 9), (-9, size[0] + 9)])
        cv2.fillPoly(im, [np.round(q).astype(np.int32)], (255, 255, 255))      # below the ground line: white paper and on it the fading earth
        E = [(turned(site, s if not half else dict(s, at=s["step"][1])), half) for half in ((0, 1) if "step" in s else (0,))]
        runs = []
        for v_, half in E:                                          # each half of a stepped line has its own ground
            a_, b_ = (x0, x1) if "step" not in s else (s["step"][0], x1) if half else (x0, s["step"][0])
            runs += materials(v_, S["mat"][keep], s, a_, b_, [(v.bounds[0], v.bounds[2]) for v in pieces(dug) if v.bounds[2] - v.bounds[0] > 2])
        print("   below the ground:", ", ".join("%.1f to %.1f %s" % tuple(v) for v in runs))
        c, al = earth(g, size, x0, z1, a.textures, J["scale"], runs)
        under_ = np.zeros(size, np.uint8)
        cv2.fillPoly(under_, [np.round(q).astype(np.int32)], 1)
        lay(im, c, al * under_, 0, 0)
        front_all = np.minimum.reduce([D, np.where(pane_, G, 1e3), np.where(rail, R, 1e3), RG, RS, L])
        if tall:                                                    # shrubs and flowers of the site, far to near
            Z_ = []
            for i, (lib, x, y, z, w, h) in enumerate(trees):
                q = turned(np.array([x, y, z]), s)
                if any(k in lib for k in AROUND["plant"]) and -s.get("front", 0) < q[2] < 0.3 and x0 + 1 < q[0] < x1 - 1:
                    Z_.append((float(q[2]), float(q[0]), lib, max(w, 0.7), h, i))
            for v, x, lib, w, h, i in sorted(Z_, reverse=True):
                c, al = tuft(lib, w, h, i)
                u, w_ = int(col(x)) - al.shape[1] // 2, int(row(on_line(x))) - al.shape[0]
                m = (D > 0.35)[max(0, w_):max(0, w_ + al.shape[0]), max(0, u):max(0, u + al.shape[1])]      # the furniture stays free
                al[max(0, -w_):max(0, -w_) + m.shape[0], max(0, -u):max(0, -u) + m.shape[1]] *= m
                lay(im, c, al, u, w_)
            print("   surroundings: %d trees drawn, %d in front of the building left out, %d shrubs and flowers" % (len(T), left_out, len(Z_)))
        for r in s.get("people", []):
            e = cut_out[r["who"]]
            q = Image.open(os.path.join(DATA, "cutouts", e["file"])).convert("RGBA").getchannel("A")
            q = q.crop(q.getbbox())
            h = int(e["h_m"] * r.get("k", 1) / PX)
            q = np.asarray(q.resize((max(1, q.width * h // q.height), h), Image.LANCZOS)).astype(np.float32) / 255
            soft = J["scale"] * 6e-5 / PX                                # the smaller the scale, the simpler the figure: no fingers, folds, strands below 0.06 mm on paper
            q = np.pad(q, int(3 * soft) + 1)[:-int(3 * soft) - 1]
            q = np.clip((cv2.GaussianBlur(q, (0, 0), soft) - 0.4) * max(2.0, soft * 1.5) + 0.5, 0, 1)
            q = q[:, ::-1] if r.get("flip") else q
            z = r["z"] if "z" in r else float(np.interp(r["x"], *zip(*g)))
            left = int(e["hips_m"] / PX) + int(3 * soft) + 1 if "hips_m" in e else q.shape[1] // 2                     # x = where the hips are, for a seat
            left = int(col(r["x"])) - (q.shape[1] - left if r.get("flip") else left)
            if "d" in r:                                                    # a person this far behind the line: glass, posts and land in front hide their part
                q, i, j = q.copy(), int(row(z)) - q.shape[0], left
                m = front_all[max(0, i):max(0, i + q.shape[0]), max(0, j):max(0, j + q.shape[1])] > r["d"]
                q[max(0, -i):max(0, -i) + m.shape[0], max(0, -j):max(0, -j) + m.shape[1]] *= m
            lay(im, np.array(W["person"], np.float32), q, left, int(row(z)) - q.shape[0])
            busy[max(0, int(row(z)) - h - 12):int(row(z)), max(0, left):left + q.shape[1]] = 1
        yy, xx = np.mgrid[0:size[0], 0:size[1]].astype(np.float32) * PX
        rim = np.clip(np.minimum(yy / 2, np.minimum(xx, size[1] * PX - xx) / 3), 0, 1)[..., None]     # the picture runs out softly at the frame
        im = 255 - (255 - im) * rim
        # ---- the sheet
        kk = 1000 / J["scale"] * MM
        count = cv2.integral(np.maximum(busy, M))
        f = os.path.join(a.out, s["file"])
        Image.fromarray(im.clip(0, 255).astype(np.uint8)).save(f + "_picture.jpg", quality=95, subsampling=0)
        for wall in a.walls:
            doc = fitz.open()
            page = doc.new_page(width=(x1 - x0) * kk, height=(z1 - z0) * kk)
            page.insert_image(page.rect, filename=f + "_picture.jpg")
            pt = lambda x, z: fitz.Point((x - x0) * kk, (z1 - z) * kk)
            w = W["outline_m"]

            def fill(polys, c):
                sh = page.new_shape()
                for q in polys:
                    for r in [q.exterior] + list(q.interiors):
                        sh.draw_polyline([pt(*v) for v in r.coords])
                    sh.finish(fill=c, color=None, even_odd=True, closePath=True)
                sh.commit()
            all_ = unary_union(U).buffer(-0.015, join_style=2).buffer(0.015, join_style=2).simplify(0.012)      # without tiny steps, they would print as black spikes
            thin = [r for r in pieces(all_.difference(all_.buffer(-0.1, join_style=2).buffer(0.11, join_style=2)))           # partitions, door leaves, thinner than two outlines
                    if any(q > 0.6 and r.area / q > 0.02 for q in (r.bounds[3] - r.bounds[1], r.bounds[2] - r.bounds[0]))]      # upright or lying (hung ceilings)
            cut_of = lambda stair: unary_union([c.buffer(0.01, join_style=2) for (k, half), q in cut_.items() if k not in ("glass", "frame") and k.startswith("STAIR") == stair
                                                for u in list(q) + [np.concatenate(q)] for c in caps(u, s, half)])
            steps = cut_of(True).buffer(0.03, join_style=2).buffer(-0.05, join_style=2).buffer(0.02, join_style=2, mitre_limit=1.5)
            steps = steps.difference(cut_of(False)) if not steps.is_empty else steps
            fine = []
            if not steps.is_empty:                                      # a cut stair: a finer outline, so that every step reads
                thin = [q for w_ in thin for q in pieces(w_.difference(steps)) if q.area > 0.05]
                fine = pieces(all_.intersection(steps))
            at = lambda x, z: inside[min(max(int(row(z)), 0), size[0] - 1), min(max(int(col(x)), 0), size[1] - 1)]
            room = [any(at(r.centroid.x + i, r.centroid.y + j) for i, j in ((-0.3, 0), (0.3, 0), (0, -0.3), (0, 0.3))) for r in thin]
            thin, fine = [r for r, q in zip(thin, room) if q], fine + [r for r, q in zip(thin, room) if not q]      # canopies and posts in the open keep the fine outline
            print("   thin walls with the full pen:", len(thin), " fine pieces:", len(fine))
            thick = all_.difference(unary_union([r.buffer(0.002, join_style=2) for r in thin + fine])) if thin + fine else all_
            thick = thick.buffer(-0.02, join_style=2).buffer(0.02, join_style=2, mitre_limit=2)
            # a thin wall has the same pen as all that is cut; its outline moves outwards until white of thin_white_m stays inside (Aras, 2 Jan 2027)
            inset = [min(r.area / r.length - W["thin_white_m"] / 2, w - W["outside_m"]) for r in thin]
            body_ = unary_union([thick.buffer(W["outside_m"], join_style=2, mitre_limit=2)] + [r.buffer(w - i, join_style=2, mitre_limit=2) for r, i in zip(thin, inset)] + [r.buffer(0.012, join_style=2, mitre_limit=2) for r in fine])
            core = unary_union([thick.buffer(W["outside_m"] - w, join_style=2, mitre_limit=2)] + [r.buffer(-i, join_style=2, mitre_limit=2) for r, i in zip(thin, inset)] + [r.buffer(-0.028, join_style=2, mitre_limit=2) for r in fine])
            fill(pieces(gx.buffer(W["ground_m"], join_style=2, cap_style=2).intersection(under)), W["black"])       # first the ground, the building is set into it
            fill(pieces(body_), W["black"])
            fill(pieces(core), W["walls"][wall])
            for kind, least in (("glass", 0.026), ("frame", 0.0)):       # cut glass is one black line, its frame a black piece
                cut_pieces = []
                for half, q in [(h, q) for h in (0, 1) for q in cut_.get((kind, h), [])]:
                    rings = caps(q, s, half)
                    if not rings:                                       # window panes are thin sheets in the model: the piece from their lowest to their highest cut point
                        a_, b_ = q, np.roll(q, -1, 1)
                        m = (a_[..., 2] < EPS) != (b_[..., 2] < EPS)
                        if m.sum() < 2:
                            continue
                        a_, b_ = a_[m], b_[m]
                        v = a_ + (b_ - a_) * ((EPS - a_[:, 2]) / (b_[:, 2] - a_[:, 2]))[:, None]
                        if "step" in s and (v[:, 0].mean() > s["step"][0]) != bool(half):
                            continue
                        rings = [box(v[:, 0].min() - 0.001, v[:, 1].min(), v[:, 0].max() + 0.001, v[:, 1].max())]
                    cut_pieces += [q_ for q_ in rings if not q_.is_empty]
                if kind == "glass":                                     # the layers of one pane become one piece
                    cut_pieces = pieces(unary_union([q_.buffer(0.012, join_style=2) for q_ in cut_pieces]).buffer(-0.0119, join_style=2)) if cut_pieces else []
                for q_ in cut_pieces:
                    a_, b_, c_, d_ = q_.bounds
                    if kind == "glass" and 0.03 < c_ - a_ < 0.3 < d_ - b_:      # a glass wall modelled as thick as a wall: the same one line
                        q_ = box((a_ + c_) / 2 - 0.004, b_, (a_ + c_) / 2 + 0.004, d_)
                        a_, b_, c_, d_ = q_.bounds
                    grow = max(0.004, (least - min(c_ - a_, d_ - b_)) / 2)
                    fill(pieces(q_.buffer(grow, join_style=2).difference(under)), W["black"])
            for q in pieces(unary_union([box(x - 0.06, lo - 0.02, x + 0.06, hi + 0.02) for x, lo, hi in posts])):      # a railing on the line: one upright line and its rail
                a_, b_, c_, d_ = q.bounds
                if d_ - b_ > 0.5:
                    m = (a_ + c_) / 2
                    fill([box(m - 0.011, b_ + 0.02, m + 0.011, d_), box(m - 0.028, d_ - 0.06, m + 0.028, d_ - 0.02)], W["black"])

            def text(x, z, t, mm, mid=False, clear=False):
                fs = mm / 0.716 * MM
                q = pt(x, z)
                if clear:                                                    # lines behind the letters stop just before them
                    page.insert_text((q.x - font.text_length(t, fs) / 2, q.y), t, fontsize=fs, fontname="F0", fontfile=face, color=(0.965, 0.965, 0.965), render_mode=1, border_width=0.09)
                page.insert_text((q.x - (font.text_length(t, fs) / 2 if mid else 0), q.y), t, fontsize=fs, fontname="F0", fontfile=face, color=W["black"], fill=W["black"],
                                 render_mode=2 if mid else 0, border_width=0.022)              # the names a little stronger, as on W
            titles, floors = s.get("names", {}), {}
            for half, q in [(h, q) for h in ((0, 1) if "step" in s else (0,)) for q in rooms]:
                at = s["step"][1] if half else s["at"]
                i = Polygon(q["poly"]).intersection(LineString([(-500, at), (500, at)] if s["looks"][1] == "y" else [(at, -500), (at, 500)]))
                if i.is_empty:
                    continue
                b = np.array(i.bounds).reshape(2, 2)
                u = [turned(np.array([v[0], v[1], 0.0]), s)[0] for v in b]
                if "step" in s:
                    u = [max(v, s["step"][0]) if half else min(v, s["step"][0]) for v in u]
                t = titles.get(q["long"], titles.get(q["name"], q["long"])).upper()
                wide = font.text_length(t, W["name_mm"] / 0.716 * MM) / kk
                if t and wide <= abs(u[1] - u[0]) - 0.3:
                    floors.setdefault(round(q["z0"] * 2) / 2, []).append((t, wide, u, round(q["z0"], 1)))
            for names in floors.values():                               # one height for all names of a storey: the one where all of them are clearest together
                best = None
                for up in np.arange(1.9, 4.61, 0.05):
                    z, sum_, put = max(q[3] for q in names) + up, 0, []
                    for t, wide, u, z_ in names:
                        b = None
                        for x in np.arange(min(u) + wide / 2 + 0.3, max(u) - wide / 2 - 0.29, 0.1):
                            i0, i1, j0, j1 = int(row(z + 0.62)), int(row(z - 0.22)), int(col(x - wide / 2 - 0.1)), int(col(x + wide / 2 + 0.1))
                            if M[i0:int(row(z - 0.05)), j0:j1].any() or M[i0:int(row(z_ + 0.4)), j0:j1].all(axis=1).any():   # a slab between name and floor
                                continue
                            c = (count[i1, j1] - count[i0, j1] - count[i1, j0] + count[i0, j0]) / 12 * (PX / 0.0125) ** 2 + abs(x - sum(u) / 2) * 0.25 + 1.5 * M[int(row(z + 0.8)):i0, j0:j1].any()   # clear of the ceiling
                            if b is None or c < b[0]:
                                b = c, x, t
                        sum_ += b[0] if b else 1e4
                        put += [b] if b else []
                    sum_ += abs(up - 2.4) * 0.5 * len(names)
                    if best is None or sum_ < best[0]:
                        best = sum_, z, put
                for c, x, t in best[2]:
                    text(x, best[1], t, W["name_mm"], True, names[0][3] in s.get("clear_names", []))
                if len(best[2]) < len(names):
                    print("FLAG no common height for", [q[0] for q in names if q[0] not in [p[2] for p in best[2]]])
            for t, (x, z), (x_, z_) in s.get("marks", []):              # material names with a thin line to the place
                up = z > z_
                page.draw_line(pt(x, z - 0.15 if up else z + 0.65), pt(x_, z_), color=W["black"], width=0.35)
                page.draw_circle(pt(x_, z_), 0.9, color=None, fill=W["black"])
                text(x, z, t, W["mark_mm"], True)
            for x, z, t in s.get("levels", []):                         # level marks: a small triangle on a short line
                page.draw_line(pt(x, z), pt(x + 3.2, z), color=W["black"], width=0.35)
                page.draw_polyline([pt(x + 0.1, z + 0.4), pt(x + 0.55, z + 0.4), pt(x + 0.325, z + 0.02)], color=W["black"], width=0.35, closePath=True)
                text(x + 0.8, z + 0.15, t, W["mark_mm"])
            for t, x, z in s.get("rooms", []):                          # what lies behind the front
                text(x, z, t.upper(), W["name_mm"], True, True)
            x, z = s["title_at"]
            text(x, z, ("%s%s  1:%d" if s.get("elevation") else "%sSection %s  1:%d") % (J["building"] + ", " if J.get("building") else "", s["title"], J["scale"]), W["title_mm"])
            if s.get("bar_at"):
                x, z, end = *s["bar_at"], s.get("bar", 20)
                for u, v, c in ((0, 5, W["black"]), (5, 10, (1, 1, 1)), (10, 20, W["black"]))[:3 if end == 20 else 2]:
                    page.draw_rect(fitz.Rect(pt(x + u, z + 0.16), pt(x + v, z)), color=W["black"], fill=c, width=0.4)
                for u, t in ((0, "0"), (5, "5"), (10, "10"), (20, "20"))[:4 if end == 20 else 3]:
                    text(x + u, z + 0.4, t + (" m" if u == end else ""), W["label_mm"], u < 20)
            g_name = f + ("_" + wall if len(a.walls) > 1 else "")
            doc.save(g_name + ".pdf", deflate=True, garbage=3)
            page.get_pixmap(dpi=200).save(g_name + ".png")
        area = sum(q.area for q in U)
        print("   railing: glass %d, rails %d picture points" % (((RG < 900) & (RG < D)).sum(), metal.sum()))
        print("%s: cut %.1f m2 in %d pieces, highest cut point %+.2f, %d trees behind (%d real), %.0f x %.0f mm" % (s["title"], area, len(U), max([q.bounds[3] for q in U] or [0]), len(T), len(near), page.rect.width / MM, page.rect.height / MM))
        if area < 3 and not s.get("elevation"):
            flags.append(s["title"])
    print("RESULT ok" if not flags else "FLAG almost nothing cut in " + ", ".join(flags))


if __name__ == "__main__":
    main()
