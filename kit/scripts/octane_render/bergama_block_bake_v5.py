# -*- coding: utf-8 -*-
"""Bergama: ground, water and leaf maps of one stream edge section block, for the Octane version of the Unreal picture.  v5, 28 Dec 2026
v5: surfaces from the render library (Assets/cached/render_library_kit, table bergama_library_table_v1.py) instead of the old scans; without the kit as v4
v4: earth and stone recipe of the boulder bank for every block with the plant kit; runs in Blender's own Python (bergama_run_in_blender_v1.py)
v3: the two older tree models (kind tree); the newer water of the Blender trial (water_new_nor.png); earth and stone recipe of the boulder bank
v2: water depth from the smoothed 15 cm map of the bed that Unreal uses; stone pictures for upright faces and boulders; timber deck; trees, meadow kit, reed model
The colours are worked out with the formulas of the Unreal script that made the picture (scan + tint + stains + slab joints; water body by depth).
Run:    python bergama_block_bake_v5.py <block> <unreal script of that picture>
Reads   cached/edge_blocks/<block>/site.glb, water.glb;  cached/bergama_ue5/textures, plants_polyhaven
Writes  cached/bergama_octane/blocks/<block>/ *.png, bake.json
Works when the last line is "bake done" and no line starts with FLAG."""
import glob, json, math, os, re, struct, sys, time
from unittest import mock
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
ROOT = (os.environ.get("BGA_ASSETS") or os.path.join(os.path.expanduser("~"), "Downloads", "Bergama", "Assets"))
KEY, SCRIPT = sys.argv[1], os.path.abspath(sys.argv[2])
SRC, OUT = os.path.join(ROOT, "cached", "edge_blocks", KEY), os.path.join(ROOT, "cached", "bergama_octane", "blocks", KEY)
UEC, PX, SIZE = os.path.join(ROOT, "cached", "bergama_ue5"), 4096, 24.0
os.makedirs(OUT, exist_ok=True)
T0 = time.time()

# the tables of the Unreal script (no Unreal needed: its module is replaced by an empty stand-in, nothing of it runs)
sys.modules["unreal"] = mock.MagicMock()
os.environ["BGE_NORUN"] = os.environ["BGA_NORUN"] = "1"
G = {"__name__": "tables", "__file__": SCRIPT}
exec(compile(open(SCRIPT, encoding="utf-8-sig").read(), SCRIPT, "exec"), G)
MAT, JOINT, PATCH, CON = G["MAT"], G["JOINT"], G["PATCH"], G["CONTRAST"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bergama_library_table_v1 as LT
KIT = os.path.join(ROOT, "cached", "render_library_kit")
LIB = json.load(open(os.path.join(KIT, "kit.json"), encoding="utf-8")) if os.path.isfile(os.path.join(KIT, "kit.json")) else None
if LIB is None:
    print("FLAG no library kit in", KIT, ": old scans used")
for role, (aid, tile, amt, joints) in (LT.ROLES if LIB else {}).items():
    MAT[role] = (aid, MAT[role][1], amt, tile) + tuple(MAT[role][4:])
    if not joints:                                          # the picture has its own joints in the right size
        JOINT.pop(role, None)


def lin(h):
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4).astype(np.float32)


def to_lin(a):
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4).astype(np.float32)


def to_srgb(a):
    a = np.clip(a, 0, 1)
    return np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055)


def save(a, name):
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, name), compress_level=1)


def glb(p):
    f = open(p, "rb").read()
    n = struct.unpack("<I", f[12:16])[0]
    g, b, out = json.loads(f[20:20 + n]), f[20 + n + 8:], {}

    def acc(i):
        a = g["accessors"][i]
        v, t, k = g["bufferViews"][a["bufferView"]], {5126: np.float32, 5125: np.uint32, 5123: np.uint16}[a["componentType"]], {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[a["type"]]
        return np.frombuffer(b, t, a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
    for nd in g["nodes"]:
        q = g["meshes"][nd["mesh"]]["primitives"][0]
        P = acc(q["attributes"]["POSITION"])
        I = acc(q["indices"]).reshape(-1, 3) if "indices" in q else np.arange(len(P)).reshape(-1, 3)
        out[nd["name"]] = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1)[I]      # local x, y, z in m
    return out


# ---- noise of the Unreal materials
def fr(a):
    return a - np.floor(a)


def h2(x, y):
    return fr(np.sin((x * np.float32(12.9898) + y * np.float32(78.233)).astype(np.float32)) * np.float32(43758.5453))


def n2(x, y):
    ix, iy = np.floor(x), np.floor(y)
    fx, fy = x - ix, y - iy
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b, c, d = h2(ix, iy), h2(ix + 1, iy), h2(ix, iy + 1), h2(ix + 1, iy + 1)
    return (a + (b - a) * fx) * (1 - fy) + (c + (d - c) * fx) * fy


def sst(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def tex(path, tile, data):
    """scan at the size that fits the bake, linear numbers"""
    im = Image.open(path).convert("RGB")
    n = int(max(256, min(2048, round(tile / SIZE * PX))))
    a = np.asarray(im.resize((n * 2, n * 2), Image.BOX) if im.size[0] > n * 2 else im, np.float32) / 255
    a = a if data else to_lin(a)
    while a.shape[0] >= 2 * n:
        a = a[:a.shape[0] // 2 * 2, :a.shape[1] // 2 * 2]
        a = (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4
    return a


def smp(a, u, v):
    h, w = a.shape[:2]
    x, y = fr(u) * w - 0.5, fr(v) * h - 0.5
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = (x - x0)[:, None], (y - y0)[:, None]
    return (a[y0 % h, x0 % w] * (1 - fx) + a[y0 % h, (x0 + 1) % w] * fx) * (1 - fy) + (a[(y0 + 1) % h, x0 % w] * (1 - fx) + a[(y0 + 1) % h, (x0 + 1) % w] * fx) * fy


# ---- the block seen from above: highest surface per map point
site = glb(os.path.join(SRC, "site.glb"))
Z, R = np.full((PX, PX), -1e9, np.float32), np.full((PX, PX), -1, np.int16)
NN = np.zeros((PX, PX, 3), np.float32)
ROLES, plain = [], {}
for name, T in site.items():
    r = name.partition("__")[2]
    role = next((q for q in sorted(MAT, key=len, reverse=True) if r.startswith(q)), None)
    if role is None:
        print("FLAG no material row for", name)
        continue
    if MAT[role][0] is None:
        plain[name] = [role]
        continue
    ROLES.append(role)
    k = len(ROLES) - 1
    if role.startswith("timber") or LIB and role.startswith("rock"):                           # beams, posts and handrails stand above the floor: not into the map, or they are painted on the deck below
        continue
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    n[n[:, 2] < 0] *= -1
    for t, m in zip(T, n):
        if m[2] < 0.25:
            continue
        q = (t[:, :2] + SIZE / 2) / SIZE * PX - 0.5
        x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 1, 0)
        x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 2, PX)
        d = (q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (q[1, 1] - q[0, 1])
        if x1 <= x0 or y1 <= y0 or abs(d) < 1e-9:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1))
        a = ((q[1, 0] - X) * (q[2, 1] - Y) - (q[2, 0] - X) * (q[1, 1] - Y)) / d
        b = ((q[2, 0] - X) * (q[0, 1] - Y) - (q[0, 0] - X) * (q[2, 1] - Y)) / d
        c, e = 1 - a - b, -1.0 / max(1.0, math.sqrt(abs(d)))
        z = a * t[0, 2] + b * t[1, 2] + c * t[2, 2]
        ok = (a >= e) & (b >= e) & (c >= e) & (z > Z[y0:y1, x0:x1] + 1e-4)
        Z[y0:y1, x0:x1][ok], R[y0:y1, x0:x1][ok], NN[y0:y1, x0:x1][ok] = z[ok], k, m
print("seen from above: %.1f %% of the map filled, %.0f s" % (100 * (R >= 0).mean(), time.time() - T0))

S = json.load(open(os.path.join(SRC, "scene.json"), encoding="utf-8"))
WL = S["water_level"]
yy, xx = np.mgrid[0:PX, 0:PX].astype(np.float32)
PXC, PYC = ((xx + 0.5) / PX - 0.5) * SIZE * 100, -((yy + 0.5) / PX - 0.5) * SIZE * 100        # Unreal cm, y turned round
del xx, yy
COL, RGH = np.full((PX, PX, 3), 0.2, np.float32), np.full((PX, PX), 0.9, np.float32)
NOR = np.zeros((PX, PX, 3), np.float32)
NOR[..., 2] = 1
LUM = np.array([0.3, 0.59, 0.11], np.float32)
side, scans, CAP = {}, {}, None
for k, role in enumerate(ROLES):
    aid, hx, amt, tile, rx, nx, turn, metal = MAT[role]
    f = LT.pictures(KIT, LIB, aid) if LIB and role in LT.ROLES else {q: glob.glob(os.path.join(UEC, "textures", aid, "%s_%s.*" % (aid, q)))[0] for q in ("col", "nor", "rough")}
    if not f["col"] or not f["nor"]:
        raise RuntimeError("library picture missing for %s: %s" % (role, aid))
    tc, tn = tex(f["col"], tile, False), tex(f["nor"], tile, True) * 2 - 1
    tr = tex(f["rough"], tile, True)[..., :1] if f["rough"] else np.full_like(tc[..., :1], 0.85)
    m = tc.mean((0, 1))
    lm, tint, con = max(float(m @ LUM), 0.02), lin(hx), CON.get(role, 1.0)
    side[role] = (m + (tint - m) * amt).tolist() + [float(np.clip(tr.mean() * rx, 0.04, 1))]
    if role.startswith("deck") and "PLANK" in G:
        side[role] = (lin(G["PLANK"][0]) * 0.85).tolist() + [0.75]
    else:                                                   # the scan itself in the colour of the role, for upright faces and boulders
        a = tint * (1 + (np.clip(tc @ LUM / lm, 0.35, 1.8) - 1) * con)[..., None]
        save(to_srgb(tc + (a - tc) * amt), "scan_%s_col.png" % role); save(np.clip(tr[..., 0] * rx, 0.04, 1), "scan_%s_rough.png" % role)
        a = np.concatenate([tn[..., :2] * nx, np.ones_like(tn[..., :1])], -1)
        save(a / np.linalg.norm(a, axis=-1, keepdims=True) * 0.5 + 0.5, "scan_%s_nor.png" % role)
        scans[role] = tile
    idx = np.flatnonzero(R.ravel() == k)
    small = np.asarray(Image.fromarray((np.clip(tc @ LUM, 0, 1) * 255).astype(np.uint8)).resize((32, 32), Image.BOX), np.float32)[..., None] / 255
    sx, sy = JOINT.get(role, (0, 0))
    for part in np.array_split(idx, max(1, len(idx) // 1500000)):
        if not len(part):
            continue
        x, y, z = PXC.ravel()[part], PYC.ravel()[part], Z.ravel()[part] * 100
        N = NN.reshape(-1, 3)[part] * np.array([1, -1, 1], np.float32)
        w = np.abs(N) ** 6
        w /= w.sum(1, keepdims=True)
        p = [q / (tile * 100) for q in (x, y, z)]
        UV = ((p[1], -p[2]), (p[0], -p[2]), (p[0], p[1]))
        c, r, d = 0, 0, 0
        AX = (((0, 1, 0), (0, 0, 1)), ((1, 0, 0), (0, 0, 1)), ((1, 0, 0), (0, -1, 0)))
        for i in range(3):
            wi = w[:, i:i + 1]
            if wi.max() < 1e-3:
                continue
            c = c + smp(tc, *UV[i]) * wi
            r = r + smp(tr, *UV[i])[:, 0] * wi[:, 0]
            q = smp(tn, *UV[i])
            d = d + wi * (q[:, :1] * np.array(AX[i][0], np.float32) + q[:, 1:2] * np.array(AX[i][1], np.float32))
        flat = np.abs(N[:, 2]) > 0.7
        q0 = np.where(flat, x, np.where(np.abs(N[:, 0]) > 0.7, y, x)) / 470 * 0.37
        q1 = np.where(flat, y, z) / 470 * 0.37
        v = smp(small, q0, q1)[:, 0] / lm
        t = tint * (1 + (np.clip(c @ LUM / lm, 0.35, 1.8) - 1) * con)[:, None]
        o = (c + (t - c) * amt) * (1 + (np.clip(v, 0.8, 1.2) - 1) * 0.5 * con)[:, None]
        pk = PATCH.get(role, 0.0)
        if pk:
            a, b = n2(x / 640, y / 640) * 0.6 + n2(x / 210 + 7.3, y / 210 + 7.3) * 0.4, n2(x / 1100 + 31, y / 1100 + 31)
            q = (0.62 + 0.7 * a)[:, None] * (np.array([0.92, 1, 0.95]) + (np.array([1.28, 1.05, 0.82]) - np.array([0.92, 1, 0.95])) * (b * b)[:, None])
            o = o * (1 + (q - 1) * pk)
        if sx > 0.5:
            gy = y / sy
            gx = x / sx + 0.5 * np.fmod(np.abs(np.floor(gy)), 2)
            e = np.minimum((0.5 - np.abs(fr(gx) - 0.5)) * sx, (0.5 - np.abs(fr(gy) - 0.5)) * sy)
            k1, k2 = h2(np.floor(gx), np.floor(gy)), h2(np.floor(gx) + 17, np.floor(gy) + 17)
            j = (0.30 + 0.70 * sst(0.3, 0.7, e))[:, None] * (0.80 + 0.34 * k1)[:, None] * (1 + (np.array([1.05, 1.0, 0.92]) - 1) * k2[:, None])
            o = np.where(flat[:, None], o * j, o)
        if LIB and role == "bridge":                         # top of the parapets: cap stones across the wall, 75 cm long, not the pattern of the wall face
            on = N[:, 2] > .7
            if CAP is None and on.sum() > 100:
                q = np.stack([x[on][::50], y[on][::50]], 1)
                CAP = np.linalg.eigh(np.cov((q - q.mean(0)).T))[1][:, 1]
            if CAP is not None:
                a = (x * CAP[0] + y * CAP[1]) / 75
                k1, e = h2(np.floor(a), np.full_like(a, 5.0)), (.5 - np.abs(fr(a) - .5)) * 75
                q = tint * ((.86 + .24 * k1) * (.35 + .65 * sst(.4, 1.2, e)) * (1 + (np.clip(v, .8, 1.2) - 1) * .8))[:, None]
                o, d = np.where(on[:, None], q, o), np.where(on[:, None], d * .15, d)
        if role.startswith("deck") and "PLANK" in G:         # planks along the bank, as plank_mat of the Unreal script
            pw, pj, pl = G["PLANK"][1:]
            i, f = np.floor(x / pw), fr(x / pw) * pw
            b = (y + h2(i, np.full_like(i, 3.0)) * pl) / pl
            tone = (1 + (h2(i, np.floor(b)) - 0.5) * 0.16) * (1 + (n2(x / 1.6, y / 45) - 0.5) * 0.10) * np.where((f < pj) | (fr(b) * pl < pj * 0.7), 0.28, 1.0)
            o, r, d = lin(G["PLANK"][0]) * np.where(np.abs(N[:, 2]) > 0.6, tone, 0.85)[:, None], np.full_like(r, 0.75) / rx, d * 0
        n = N + d * nx
        n /= np.linalg.norm(n, axis=1, keepdims=True)
        tx = np.array([1, 0, 0], np.float32) - N * N[:, :1]
        tx /= np.linalg.norm(tx, axis=1, keepdims=True)
        by = np.cross(tx, N)                                # Unreal axes are left-handed: this points to local +y
        COL.reshape(-1, 3)[part], RGH.ravel()[part] = np.clip(o, 0, 1), np.clip(r * rx, 0.04, 1)
        NOR.reshape(-1, 3)[part] = np.stack([(n * tx).sum(1), (n * by).sum(1), (n * N).sum(1)], 1)
    print("%s: %.1f %% of the map, mean colour %s, %.0f s" % (role, 100 * len(idx) / PX / PX, COL.reshape(-1, 3)[idx].mean(0).round(3).tolist() if len(idx) else "-", time.time() - T0))

# ---- water: body colour, share of the body colour by depth, waves
W = G["WATER"]
DP = os.path.join(SRC, "depth_%s.png" % KEY)              # the map Unreal reads: bed only, 160 x 160, smoothed twice
if not os.path.isfile(DP):
    try:
        G["depth_map"](KEY, S)
    except Exception as ex:
        print("note: depth map function stopped after writing:", str(ex)[:80])
if os.path.isfile(DP):
    depth = np.asarray(Image.fromarray(np.asarray(Image.open(DP).convert("L"), np.float32)).resize((PX, PX), Image.BILINEAR), np.float32)[::-1] / 255 * 2
else:
    print("FLAG no depth map of the Unreal script: depth from the block itself")
    depth = np.clip(WL - Z, 0, 2)
OP = G["WATER_CLEAR"] + (G["WATER_DEEP"] - G["WATER_CLEAR"]) * (1 - np.exp(-depth / G["WATER_REF"]))
RI = G["RIPPLE"]
txt = open(SCRIPT, encoding="utf-8-sig").read()
OLD = "float2(120.0, 75.0)" in txt


def HH(x, y):
    if OLD:
        return n2(x / 120, y / 75) * 2.0 + n2(x / 43 + 5, y / 31 + 5) * 0.45
    return n2(x / 110, y / 165) * 14.0 + n2(x / 33 + 5, y / 50 + 5) * 4.8 + n2(x / 12.5 + 11, y / 18 + 11) * 1.6


wb, lt = lin(W[0]), lin(W[2])
body, wn = np.empty((PX, PX, 3), np.float32), np.empty((PX, PX, 3), np.float32)
for r0 in range(0, PX, 512):
    x, y = PXC[r0:r0 + 512], PYC[r0:r0 + 512]
    q = n2(x / 420, y / 520) * 2
    a = 0.5 + 0.5 * np.cos(6.2832 * (x / 38 + q + n2(x / 130, y / 210)))
    b = 0.5 + 0.5 * np.cos(6.2832 * (x / 21 - q + n2(x / 80 + 9, y / 120 + 9) * 0.9))
    s = a ** 12 * sst(0.45, 0.95, n2(x / 40 + 3, y / 85 + 3)) + 0.8 * b ** 8 * sst(0.45, 0.95, n2(x / 24 + 17, y / 50 + 17))
    body[r0:r0 + 512] = wb + (lt - wb) * np.clip(RI * s * sst(0.2, 0.7, n2(x / 420, y / 420)), 0, 1)[..., None]
    if OLD:
        qx, qy, e = x, y, 3.0
    else:
        qx, qy, e = x + 18 * n2(x / 90 + 3, y / 90 + 3), y + 18 * n2(x / 90 + 13, y / 90 + 13), 1.2
    K = G["WAVE"]
    n = np.stack([-(HH(qx + e, qy) - HH(qx - e, qy)) / (2 * e) * K, (HH(qx, qy + e) - HH(qx, qy - e)) / (2 * e) * K, np.ones_like(x)], -1)      # y turned back to local
    wn[r0:r0 + 512] = n / np.linalg.norm(n, axis=-1, keepdims=True)
# the water surface falls along the river: its own height decides what is seen through tinted water, not one level
WS = np.full((PX, PX), -1e9, np.float32)
for name, T in glb(os.path.join(SRC, "water.glb")).items():
    if not name.startswith("water__top"):
        continue
    for t in T:
        q = (t[:, :2] + SIZE / 2) / SIZE * PX - 0.5
        x0, y0 = np.maximum(np.floor(q.min(0)).astype(int), 0)
        x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 1, PX)
        d = (q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (q[1, 1] - q[0, 1])
        if x1 <= x0 or y1 <= y0 or abs(d) < 1e-9:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1))
        a = ((q[1, 0] - X) * (q[2, 1] - Y) - (q[2, 0] - X) * (q[1, 1] - Y)) / d
        b = ((q[2, 0] - X) * (q[0, 1] - Y) - (q[0, 0] - X) * (q[2, 1] - Y)) / d
        ok = (a >= -1e-3) & (b >= -1e-3) & (a + b <= 1.001)
        WS[y0:y1, x0:x1][ok] = (a * t[0, 2] + b * t[1, 2] + (1 - a - b) * t[2, 2])[ok]
has = WS > -1e8
print("water surface: %.3f to %.3f m over %.1f %% of the map, level of scene.json %.3f" % (WS[has].min(), WS[has].max(), 100 * has.mean(), WL))
COL = np.where((Z < WS)[..., None], COL * lin(W[1]), COL)       # the bed is seen through tinted water
up = lambda a: a[::-1]                                          # picture rows run downwards, local y upwards
save(up(to_srgb(COL)), "ground_col.png"); save(up(RGH), "ground_rough.png"); save(up(NOR * 0.5 + 0.5), "ground_nor.png")
save(up(to_srgb(body)), "water_col.png"); save(up(OP), "water_op.png"); save(up(wn * 0.5 + 0.5), "water_nor.png")
print("water: deepest %.2f m, mean share of body colour %.2f, %.0f s" % (depth.max(), OP[depth > 0].mean(), time.time() - T0))

# ---- the newer water (block_in_blender.py, liked by Aras 25 Dec): one body colour, three sizes of soft noise as waves
def perlin(x, y):
    ix, iy = np.floor(x), np.floor(y)
    fx, fy = x - ix, y - iy
    u, v = fx * fx * fx * (fx * (fx * 6 - 15) + 10), fy * fy * fy * (fy * (fy * 6 - 15) + 10)

    def g(a, b):
        t = PERM[(PERM[(ix + a).astype(np.int32) & 255] + (iy + b).astype(np.int32)) & 255] * np.float32(2 * np.pi / 256)
        return np.cos(t) * (fx - a) + np.sin(t) * (fy - b)
    return (g(0, 0) * (1 - u) + g(1, 0) * u) * (1 - v) + (g(0, 1) * (1 - u) + g(1, 1) * u) * v


PERM = np.random.RandomState(7).permutation(256)
hn = np.empty((PX, PX), np.float32)
for r0 in range(0, PX, 512):
    x, y = PXC[r0:r0 + 512] / 100 + 40, -PYC[r0:r0 + 512] / 100 + 40
    hn[r0:r0 + 512] = sum(dist * 4 * 0.5 * sum(perlin(x * sx * 2 ** o, y * sy * 2 ** o) * 0.5 ** o for o in range(3)) / 1.75 for sx, sy, dist in ((0.9, 0.6, 0.035), (3.0, 2.0, 0.012), (8.0, 5.5, 0.004)))
e = 2 * 2 * SIZE / PX                                               # slope over about one pixel of the picture (2.3 cm), as the bump of Blender
q = np.pad(hn, 2, mode="edge")
n = np.stack([-(q[2:-2, 4:] - q[2:-2, :-4]) / e, -(q[4:, 2:-2] - q[:-4, 2:-2]) / e, np.ones_like(hn)], -1)
print("newer water: mean slope %.3f" % np.hypot(n[..., 0], n[..., 1]).mean())
save(up(n / np.linalg.norm(n, axis=-1, keepdims=True) * 0.5 + 0.5), "water_new_nor.png")
del hn, q, n

# ---- plants and trees: every material slot of every model with its own colour picture, mask, and light passing through
def leaf_pic(name, path, tint, grey, mask, clip=None):
    """colour picture x tint, drawn to grey by a share, as the leaf material of Unreal; mask: None, "A" = alpha of the colour picture, or a picture"""
    im = Image.open(path)
    c = to_lin(np.asarray(im.convert("RGB"), np.float32) / 255)
    c = (c + ((c @ LUM)[..., None] * np.array([0.97, 1.03, 0.90], np.float32) - c) * grey) * np.array(tint, np.float32)
    save(to_srgb(c), name + ".png")
    if not mask:
        return name + ".png", None
    m = np.asarray(im.convert("RGBA").getchannel("A") if mask == "A" else Image.open(mask).convert("RGB").getchannel("R"))
    if clip:                                                # Unreal cuts the leaf out at this share, without half transparent edges
        m = ((m > clip * 255) * 255).astype(np.uint8)
    Image.fromarray(m).save(os.path.join(OUT, name + "_alpha.png"))
    return name + ".png", name + "_alpha.png"


def beside(fn):
    """another Unreal script: beside the one of the picture, else in the script folder"""
    p = [q for q in (os.path.join(os.path.dirname(SCRIPT), fn), os.path.join(os.path.dirname(ROOT), "Unreal", "Project Files", "scripts", fn)) if os.path.isfile(q)]
    if not p:
        raise RuntimeError("missing script " + fn)
    return open(p[0], encoding="utf-8-sig").read().replace("\r\n", "\n")


TREE_GAIN = (2.6, 2.6, 2.8)                                         # crowns of the two older tree models: measured on b1, both trees gave the same factor against the Unreal picture; cause in Unreal not found
plants, trees, kinds, OWN = {}, {}, sorted(set(p[0] for p in S["plants"])), {}
if any(k.startswith("tree_") for k in kinds) or any(q.startswith("aras_") for k in kinds for q in G["KINDS"].get(k, ([],))[0]):
    t96 = beside("bergama_ue5_render_v1_96.py")
    i = t96.index("\nGREEN = {") + 1
    exec(t96[i:t96.index("\n}\n", i) + 3], OWN)
    OWN.update(UEC=UEC, GP="", MAKER={}, toned=None, os=os, re=re, math=math)
    exec(beside("bergama_ue5_real_trees_v3.py"), OWN)
ARAS = os.path.join(UEC, "plants_aras")
for k in kinds:
    if k.startswith("kit_"):
        plants[k] = {"wide": 1.0, "more": 0, "kit": k[4:], "models": []}
        continue
    if k.startswith("tree_"):
        s, slots = k[5:], []
        if s == "tamarisk":
            fn, rows, tint, _ = OWN["GREEN"][s]
            f = os.path.join(ARAS, *fn.split("/"))
            rows = [(rx, os.path.join(ARAS, *c.split("/")), "A" if not m and not wood else m and os.path.join(ARAS, *m.split("/")), wood, (0.8,) * 3 if wood else tint, 0.35) for rx, c, m, wood in rows]
        elif s in OWN["REAL"]:
            q = OWN["REAL"][s]
            f = os.path.join(OWN["TREES_REAL"], *q["file"].split("/"))
            rows = [(rx, os.path.join(OWN["TREES_REAL"], *c.split("/")), m if m in (None, "A") else os.path.join(OWN["TREES_REAL"], *m.split("/")), wood, tint, grey) for rx, c, m, wood, tint, grey in q["slots"]]
        else:
            print("FLAG tree species without a model:", s)
            continue
        if not os.path.isfile(f):
            print("FLAG tree model not on this computer:", f)
            continue
        for i, (rx, c, m, wood, tint, grey) in enumerate(rows):
            col, al = leaf_pic("tree_%s_%d" % (s, i), c, tint, grey, m, 0.3)
            slots.append({"rx": rx, "col": col, "alpha": al, "through": 0.0 if wood else G["PAL"]["through"], "rough": 0.9 if wood else 0.65 if s == "tamarisk" else 0.6})
        trees[s] = {"file": f, "slots": slots, "full": OWN["TREE_FULL"].get(s), "trunk": os.path.join(OWN["TREES_REAL"], "plane_trunk", "plane_trunk.glb"), "trunk_height": 6.39}
        continue
    if k == "tree" and k in G["KINDS"]:                     # two free models; which picture belongs to which slot: rule of veg() in bergama_ue5_render_v1_54.py
        ids, _, wide = G["KINDS"][k]
        for aid in ids:
            grp, slots = {}, []
            for fp in sorted(glob.glob(os.path.join(UEC, "plants_polyhaven", aid, "**", "*.*"), recursive=True)):
                st, ex = os.path.splitext(os.path.basename(fp).lower())
                mt = re.search(r"_(alpha|opacity|mask|diff|diffuse|albedo|col)(_|$)", st) if ex in (".jpg", ".png") else None
                if mt:
                    grp.setdefault(st[:mt.start()], {})["alpha" if mt[1] in ("alpha", "opacity", "mask") else "col"] = fp
            fbx = glob.glob(os.path.join(UEC, "plants_polyhaven", aid, "*.fbx"))
            grp = {a: b for a, b in grp.items() if b.get("col")}
            if not fbx or not grp:
                print("FLAG tree model not on this computer:", aid)
                continue
            for a, b in grp.items():
                wood = any(w in a for w in ("trunk", "bark", "branch")) or (a == aid and aid + "_leaves" in grp)
                if wood:                                    # brown-grey, mossy green taken out
                    c = to_lin(np.asarray(Image.open(b["col"]).convert("RGB"), np.float32) / 255)
                    c = (c + ((c @ LUM)[..., None] * np.array([1.22, 0.98, 0.78], np.float32) - c) * 0.85) * G["BARK_GAIN"] * (2.4 if aid == "jacaranda_tree" else 1.0)      # its trunk is brown in the Unreal picture, black without the factor (by eye on b1)
                    save(to_srgb(c), "leaf_tree_%s.png" % a)
                    col, al = "leaf_tree_%s.png" % a, None
                else:
                    col, al = leaf_pic("leaf_tree_" + a, b["col"], tuple(p * q for p, q in zip(G["TINT"][k], TREE_GAIN)), G["GREY"], None, 0.3)
                    if b.get("alpha"):
                        im = Image.open(b["alpha"]).convert("RGBA")
                        A, R_ = (np.asarray(im.getchannel(q)) for q in "AR")
                        m = A if 0 < (A < 250).mean() and (A > 127).mean() > 0 and (A < 5).any() else R_
                        al = "leaf_tree_%s_alpha.png" % a
                        Image.fromarray(((m > 0.3 * 255) * 255).astype(np.uint8)).save(os.path.join(OUT, al))
                        print("tree %s: leaves cover %.0f %% of their picture" % (a, 100 * (m > 76).mean()))
                slots.append({"g": a, "col": col, "alpha": al, "through": 0.0 if wood else G["THROUGH"], "rough": 0.95 if wood else 0.65})
            plants.setdefault(k, {"wide": wide, "more": G["MORE"].get(k, 0), "models": []})["models"].append({"aid": aid, "fbx": fbx[0], "slots": slots})
        continue
    if k not in G["KINDS"]:
        print("FLAG plant kind not covered by this version:", k)
        continue
    row = G["KINDS"][k]
    ids, wide = row[0], row[-1]
    g = G["GREYS"].get(k, G["GREY"]) if "GREYS" in G else G["GREY"]
    for aid in ids:
        t = G["TINT"].get(k)
        if aid.startswith("aras_"):
            fn, rows, _, _ = OWN["GREEN"][aid[5:]]
            slots = []
            for i, (rx, c, m, wood) in enumerate(rows):
                col, al = leaf_pic("leaf_%s_%s_%d" % (k, aid, i), os.path.join(ARAS, *c.split("/")), t, g, None if wood else m and os.path.join(ARAS, *m.split("/")) or "A", 0.3)
                slots.append({"rx": rx, "col": col, "alpha": al, "through": G["THROUGH"], "rough": 0.65})
            plants.setdefault(k, {"wide": wide, "more": G["MORE"].get(k, 0), "models": []})["models"].append({"aid": aid, "fbx": os.path.join(ARAS, *fn.split("/")), "slots": slots})
            continue
        root = os.path.join(UEC, "plants_polyhaven", aid)
        col, al, fbx = (glob.glob(os.path.join(root, q)) for q in ("textures/*_diff_*", "textures/*_alpha_*.png", "*.fbx"))
        if len(col) != 1 or not fbx:
            print("FLAG plant", aid, "of kind", k, "has", len(col), "colour pictures and", len(fbx), "models on this computer")
            continue
        if t is None:
            t = tuple(a * b for a, b in zip((G["SHRUBS"].get(aid) or G["LOW"].get(aid))[0], (2.0, 2.2, 1.6)))
        c, m = leaf_pic("leaf_%s_%s" % (k, aid), col[0], t, g, al[0] if al else None)
        plants.setdefault(k, {"wide": wide, "more": G["MORE"].get(k, 0), "models": []})["models"].append({"aid": aid, "fbx": fbx[0], "slots": [{"rx": "", "col": c, "alpha": m, "through": G["THROUGH"], "rough": 0.65}]})
tip = np.array(G["REED_TIP"], np.float32)
q = sst(0.15, 1.0, np.linspace(1, 0, 256, dtype=np.float32) * (max([p[4] for p in S["plants"] if p[0] == "reed"] or [1.3]) / 1.3))[:, None, None]
save(np.repeat(to_srgb((1 + (tip - 1) * q) / tip.max()), 8, 1), "reed_tip.png")
json.dump({"block": KEY, "script": SCRIPT, "roles": {n: next((q for q in sorted(MAT, key=len, reverse=True) if n.partition("__")[2].startswith(q)), None) for n in site},
           "plain": {q: [lin(MAT[q][1]).tolist(), float(MAT[q][4]), float(MAT[q][7])] for q in MAT if MAT[q][0] is None}, "side": side, "scans": scans, "plants": plants, "trees": trees, "kit": {"file": next(q for q in (os.path.join(SRC, "meadow_kit.glb"), os.path.join(ROOT, "cached", "edge_blocks", "meadow_kit.glb")) if os.path.isfile(q) or q.startswith(os.path.join(ROOT, "cached", "edge_blocks", "meadow"))), "gain": G.get("KIT_GAIN", 1.35), "through": G.get("KIT_THROUGH", 0.5)}, "grain": {"soil": "8E7C62", "bank": "6E5B44", "rock": "A39C8F", "rock_warm": "A5967F", "rock_dark": "8B857A"} if any(k.startswith("kit_") for k in kinds) or "site__soil" in site or any(n.startswith("site__rock") for n in glb(os.path.join(SRC, "things.glb"))) else {},
               "water_new": {"body": "3F555B", "ior": 1.75, "rough": 0.05, "side": "3F5A60"}, "library": bool(LIB), "no_seedlings": "no seedlings" in txt, "flower_draw": "FLOWERS" in G, "through": G["THROUGH"],
           "light": G["LIGHT"], "look": G["LOOKS"]["edge"], "grade": list(G["PAL"]["grade"]), "white": G["PAL"]["white"], "tip_gain": float(tip.max()),
           "flowers": G.get("FLOWERS", 1.0), "skip": list(G["GRASS_SKIP"]), "water_through": lin(W[1]).tolist(),
           "water_specular": float(re.search(r"MP_ROUGHNESS, 0\.05\), \(P\.MP_SPECULAR, ([\d.]+)\)", txt).group(1))}, open(os.path.join(OUT, "bake.json"), "w"), indent=1)
print("grade", G["PAL"]["grade"], "white", G["PAL"]["white"], {k: [m["aid"] for m in v["models"]] for k, v in plants.items()}, "trees", list(trees))
print("bake done, %.0f s" % (time.time() - T0))
