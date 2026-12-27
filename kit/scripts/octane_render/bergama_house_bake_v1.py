# -*- coding: utf-8 -*-
"""Bergama: surface pictures and tables for the building pictures in Octane.  v1, 26 Dec 2026.  Plain Python (numpy, Pillow), no graphics card.
Run    python bergama_house_bake_v1.py            Works if house.json is written and no FLAG line is printed.
Reads  colours, scans, name rules, added things and stand-ins straight out of ue5_render_nil/bergama_ue5_render_v1_96.py (the part before its first Unreal call), plus the fixed inside look of 25 Dec
Writes cached/bergama_octane/house/<role>_col|rough|nor.png and house.json
Changed against the Unreal test (points of STATE_2026-12-25.md, second round): plaster stains half as strong and smaller, floor with joints and a soft reflection, oak a little darker."""
import ast, glob, json, os, re, struct, sys, types
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import MagicMock
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = (os.environ.get("BGA_ASSETS") or os.path.join(os.path.expanduser("~"), "Downloads", "Bergama", "Assets"))
UEC, DST = os.path.join(ROOT, "cached", "bergama_ue5"), os.path.join(ROOT, "cached", "bergama_octane", "house")
SRC = os.path.join(ROOT, "ue5_render_nil", "bergama_ue5_render_v1_96.py")
BIG = ("painted_plaster_wall", "oak_veneer_01")            # these stay 4096 pixels


def tables():
    t = open(SRC, encoding="utf-8").read()
    sys.modules["unreal"] = MagicMock()
    g = {"__name__": "head", "__file__": SRC}
    exec(compile(t[:t.index("\nLOG = []")], SRC, "exec"), g)
    life = next(n for n in ast.parse(t).body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "LIFE")
    g["LIFE"] = eval(compile(ast.Expression(life.value), "life", "eval"), {})
    g["MAT"].update(ast.literal_eval(re.search(r'MAT\.update\((\{"set_salt".*?\})\)', t, re.S).group(1)))
    M, C, J = g["MAT"], g["CONTRAST"], g["JOINT"]
    # the fixed inside look (bergama_ue5_inside_fixed_v1.py) with the corrections named above
    M["plaster_in"], C["plaster_in"] = ("painted_plaster_wall", "F3EDDC", 0.80, 1.5, 1.0, 0.7, 0, 0.0), 0.25
    M["paint_in"], C["paint_in"] = ("painted_plaster_wall", "F3EDDC", 0.82, 1.5, 0.95, 0.5, 0, 0.0), 0.2
    M["floor_in"], C["floor_in"], J["floor_in"] = ("concrete_floor_worn_001", "CCC7BE", 0.45, 3.0, 0.85, 0.5, 0, 0.0), 1.0, (300.0, 150.0)
    M["oak"], C["oak"] = ("oak_veneer_01", "CFAF7C", 0.75, 0.8, 0.90, 1.0, 0, 0.0), 0.75
    M["ceiling_boards"], C["ceiling_boards"], J["ceiling_boards"] = ("concrete_floor_worn_001", "C9C5BC", 0.75, 3.0, 2.2, 0.4, 0, 0.0), 0.3, (300.0, 50.0)      # hub hall: bare concrete with fine board joints
    M["soffit_in"], C["soffit_in"], J["soffit_in"] = ("oak_veneer_01", "CFAF86", 0.72, 2.4, 0.95, 0.8, 0, 0.0), 0.8, (12.0, 240.0)      # N6: narrow timber boards, 12 cm
    M["green_edge"] = (None, "7FA893", 1.0, 1.0, 0.12, 0.0, 0, 0.0)
    return g


def lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def srgb(c):
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - 0.055)


def scan(aid, k):
    g = [p for p in glob.glob(os.path.join(UEC, "textures", aid, "%s_%s.*" % (aid, k))) if not p.endswith(".part")]
    return g[0] if g else None


def load(p, n):
    im = Image.open(p)
    if im.mode.startswith("I"):
        im = Image.fromarray((np.asarray(im, float) / 257).astype(np.uint8))
    return np.asarray(im.convert("RGB").resize((n, n), Image.LANCZOS), np.float32) / 255


def one(job):
    role, (aid, hx, amt, tile, rx, nx, _t, _m), con, slab = job
    f = {k: scan(aid, k) for k in ("col", "rough", "nor")}
    if not all(f.values()):
        return role, None, "FLAG %s: scan %s not complete: %s" % (role, aid, f)
    n = 4096 if aid in BIG else 2048
    c = lin(load(f["col"], n))
    l = c @ np.array([0.3, 0.59, 0.11], np.float32)
    k = 1 + con * (np.clip(l / max(l.mean(), 0.02), 0.35, 1.8) - 1)
    tint = lin(np.array([int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4)]))
    c = c * (1 - amt) + amt * tint[None, None] * k[..., None]
    r, line = np.clip(load(f["rough"], n)[..., 1] * rx, 0.03, 1), np.zeros((n, n), bool)
    if role == "floor_in":                                   # worn and polished places differ more
        r = np.clip(r.mean() + 1.8 * (r - r.mean()), 0.12, 0.75)
    if slab and slab[0]:                                     # joints: the repeat is moved to whole slabs
        nx_, ny_ = max(1, round(tile * 100 / slab[0])), max(1, round(tile * 100 / slab[1]))
        tile = nx_ * slab[0] / 100 if slab[0] < 390 else tile
        ny_ = max(1, round(tile * 100 / slab[1]))
        w = max(1, round(n * 0.004 / tile))
        at = np.arange(n)
        x, y = np.zeros(n, bool), np.zeros(n, bool)
        for i in range(ny_):
            y |= (at - round(i * n / ny_)) % n < w
        if slab[0] < 390:
            for i in range(nx_):
                x |= (at - round(i * n / nx_)) % n < w
        line = y[:, None] | x[None]
        if role == "soffit_in":                              # every board its own tone
            c *= np.random.default_rng(4).uniform(0.80, 1.12, nx_)[np.minimum(at * nx_ // n, nx_ - 1)][None, :, None]
        c[line] *= 0.55
        r[line] = np.maximum(r[line], 0.8)
    m = load(f["nor"], n) * 2 - 1
    m[..., :2] *= nx
    m = m / np.linalg.norm(m, axis=-1, keepdims=True) * 0.5 + 0.5
    out = {}
    for q, a in (("col", srgb(np.clip(c, 0, 1))), ("rough", np.repeat(r[..., None], 3, -1)), ("nor", m)):
        out[q] = os.path.join(DST, "%s_%s.png" % (role, q))
        Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(out[q], compress_level=1)
    return role, dict(out, tile=tile), "%s: %s, %d px, repeat %.2f m, mean colour %s" % (role, aid, n, tile, srgb(c.mean((0, 1))).round(3).tolist())


if __name__ == "__main__":
    os.makedirs(DST, exist_ok=True)
    g = tables()
    rows = {k: list(v) for k, v in g["MAT"].items()}
    jobs = [(k, v, g["CONTRAST"].get(k, 1.0), g["JOINT"].get(k)) for k, v in rows.items() if v[0]]
    only = sys.argv[1].split(",") if len(sys.argv) > 1 else None
    old = json.load(open(os.path.join(DST, "house.json"), encoding="utf-8"))["scans"] if only else {}
    with ProcessPoolExecutor(6) as ex:
        for role, d, say in ex.map(one, [j for j in jobs if not only or j[0] in only]):
            print(say)
            if d:
                old[role] = d
    keep = ("RULES", "SITE_RULES", "STAND_INS", "LIFE", "LAMP", "GLOW", "PLACE", "ROT", "SET_ROOM")
    json.dump(dict({k: g[k] for k in keep if k in g}, mat=rows, scans=old), open(os.path.join(DST, "house.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("house.json: %d plain and scanned surfaces, %d pictures sets" % (len(rows), len(old)))
