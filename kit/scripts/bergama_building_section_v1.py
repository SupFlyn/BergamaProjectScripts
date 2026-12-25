"""bergama_building_section_v1.py: sections through one building at 1:200, cut out of its 3D model, in the project's section look.

python bergama_building_section_v1.py kit/Data/building_sections_hub.json --model hub.glb --site hub_site.npz --trees DIR --out DIR

Runs in the cloud, no Archicad needed. The JSON gives for each section the line, the side it looks to, the frame and the people.
--site = ground and trees around the building in the coordinates of the model (triangles, material names, tree list).
An elevation is the same with a line outside the building: "say" = its title, "front" = m from the line to the facade.
Colours, line weights and trees come from kit/Data/section_look_v1.json, letter sizes from kit/Data/text_sizes_v1.json.
Works when every section prints its cut area and its levels and the last line says RESULT ok."""
import argparse, json, os, re, sys
import numpy as np
import cv2
import fitz
import trimesh
from PIL import Image
from shapely.geometry import Polygon
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS, sys.argv = sys.argv, sys.argv[:1]
sys.path.insert(0, HERE)
import bergama_section_look_v1_4 as L
import bergama_building_axo_v1 as X
sys.argv = ARGS

PX = 0.0125                   # m per picture point
MM = 72 / 25.4
SIZES = X.T
# colour near the cut; it fades to white with the distance. The hub greys are those of node section N1-A, version 6
TONE = {"wall": "F1EFEC", "roof": "DDD8D5", "slab": "E9E5E3", "column": "C4C2BD", "timber": "E4D8C4", "glass": "E4ECEE", "furniture": "FBFAF8", "rail": "A2A29F",
        "lawn": "CBD2C5", "ground": "D9DDD0", "pavers": "E9E7DF", "quay": "E9E7DF", "cycle": "EBD8C6", "asphalt": "D3D1CB", "kerb": "DAD8D2"}
EPS = 0.013                   # the cut lies this much behind the line, so faces lying in it do no harm


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


def tone_of(name):
    c, s = name.split("__", 1)
    if re.search("Glass|Cam - Saydam", s) and c != "FURN":
        return "glass"
    if c.startswith("FURN") or c == "OBJECT":
        return "furniture"
    if c == "BUILDINGELEMENTPROXY":                                 # roofs, slabs and railings that came without their kind: told by the material
        return next((t for k, t in (("Ah\u015fap", "timber"), ("\u00c7elik", "rail"), ("Beton", "slab")) if s.startswith(k)), "wall")
    return {"WALL": "wall", "ROOF": "roof", "SLAB": "slab", "CEILING": "slab", "COLUMN": "column", "DOOR": "timber", "WINDOW": "timber", "STAIR": "slab", "RAILING": "rail"}.get(c, "wall")


def turned(P, s):
    """model x, y, height -> along the section, height, distance behind the cut"""
    a, z = P[..., 0], P[..., 2]
    b = P[..., 1]
    return {"+y": np.stack([a, z, b - s["at"]], -1), "-x": np.stack([b, z, s["at"] - a], -1), "+x": np.stack([-b, z, a - s["at"]], -1),
            "-y": np.stack([-a, z, s["at"] - b], -1)}[s["looks"]]


def cut_faces(P):
    """what the line cuts: every solid on its own, and once more all of one material together (solids whose outline is shared with a neighbour)"""
    whole = np.concatenate(P)
    return [Polygon(c[:, :2]) for q in list(P) + ([whole] if len(P) > 1 else []) for c in X.cap(q, EPS)]


def lines(D, N, C, land):
    """grey lines where the depth jumps, where two faces meet and where the material changes"""
    out = np.zeros(D.shape, np.uint8)
    for ax in (0, 1):
        a, b = [slice(None)] * 2, [slice(None)] * 2
        a[ax], b[ax] = slice(0, -1), slice(1, None)
        a, b = tuple(a), tuple(b)
        d0, d1 = D[a], D[b]
        near = np.minimum(d0, d1)
        slope = np.abs(np.diff(D, axis=ax))
        roll = np.maximum(np.roll(slope, 1, ax), np.roll(slope, -1, ax))
        turn = (N[a] * N[b]).sum(-1) < 0.9
        far = land[a] & land[b]                                     # the ground gets lines only at its edges
        e = (near < 900) & np.where(far, slope > 1.0 + 3 * roll, (slope > 0.04 + 3 * roll) | (C[a] != C[b]) | (turn & (slope < 0.3)))
        out[a] |= e.astype(np.uint8)
    return out


def main():
    p = argparse.ArgumentParser()
    for k in ("data", "--model", "--site", "--trees", "--out"):
        p.add_argument(k, required=k != "data") if k != "data" else p.add_argument(k)
    a = p.parse_args()
    J = json.load(open(a.data, encoding="utf-8"))
    os.makedirs(a.out, exist_ok=True)
    G = trimesh.load(a.model)
    parts = []                                                      # (name, solid)
    for name, g in G.geometry.items():
        if name.startswith("SITE"):
            continue
        for b in X.bodies(g):
            parts.append((name, b))
    S = np.load(a.site)
    site, mat, trees = S["tri"].astype(float), S["mat"], json.loads(str(S["trees"]))
    keep = site[..., 2].max(1) > -4.6                               # without the pit that the site file has under the building
    site, mat = site[keep], mat[keep]
    flags = []
    for s in J["sections"]:
        (x0, x1), (z0, z1) = s["x"], s["z"]
        k = 1000 / J["scale"] * MM
        W, H = int(round((x1 - x0) / PX)), int(round((z1 - z0) / PX))
        cut_, tri, tone = {}, [], []
        for name, b in parts:
            q = turned(b, s)
            if q[..., 2].max() < EPS:
                continue
            t = tone_of(name)
            if J.get("timber") and name.startswith(("COLUMN", "ROOF")) and "Wood" in name:      # this building shows its wood
                t = "timber"
            if q[..., 2].min() < EPS:
                if t not in ("furniture", "rail"):
                    cut_.setdefault(name.replace("CEILING", "SLAB"), []).append(q)      # the model keeps the underside of a slab apart
                q = X.clip_z(q, EPS, 500)
            tri.append(q)
            tone += [t] * len(q)
        hub_n = len(tri)
        q = turned(site, s)
        if s.get("front"):                                          # an elevation shows the ground from the facade on
            q = np.where(q[..., 2:].min(1, keepdims=True) > s["front"], q, 0.0)
        i = np.where((q[..., 2].max(1) > EPS) & (q[..., 2].min(1) < 70))[0]
        for t in np.unique(mat[i]):
            c = X.clip_z(q[i[mat[i] == t]], EPS, 500)
            tri.append(c)
            tone += [t if t in TONE else "pavers"] * len(c)
        solid = [g for q in cut_.values() for g in cut_faces(q)]
        land_ = np.concatenate([np.zeros(sum(map(len, tri[:hub_n])), bool), np.ones(sum(map(len, tri[hub_n:])), bool)])
        P = np.concatenate(tri)
        n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
        n = np.abs(n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None])
        V = np.stack([(P[..., 0] - x0) / PX, (z1 - P[..., 1]) / PX, -P[..., 2]], -1)
        Z, I, F = np.full((H, W), -1e9), np.zeros((H, W, 3)), np.full((H, W), -1, np.int64)
        X.draw(V, np.zeros((len(V), 3)), np.arange(len(V)), Z, I, F)
        D, has = np.where(F >= 0, -Z, 1e3), F >= 0
        names = sorted(TONE)
        code = np.array([names.index(t) for t in tone])
        C = np.where(has, code[F], -1)
        N = np.where(has[..., None], n[F], 0)
        im = np.array([rgb(TONE[t]) for t in names])[C]
        im *= (1 - 0.06 * N[..., :1])                               # faces turned to the side a little darker
        land = has & land_[F]
        D = np.maximum(D - s.get("front", 0), 0)                     # an elevation: the facade stands this far behind the line
        fade = np.clip(D / 60 + 0.2 * land, 0, 1)[..., None] * 0.8
        im = im * (1 - fade) + 255 * fade
        e = cv2.dilate(lines(D, N, C, land), np.ones((2, 2), np.uint8)).astype(np.float32)
        e = cv2.GaussianBlur(e, (0, 0), 0.6)[..., None] * 0.9
        grey = np.interp(D, [0, 15, 60], [0x78, 0x98, 0xCC])[..., None]
        grey = np.where(land[..., None], 0xD2, grey)
        im = im * (1 - e) + grey * e
        al = np.maximum(has.astype(np.float32), e[..., 0]) * 255
        files = []
        yy, xx = np.mgrid[0:H, 0:W] * PX
        rim = np.clip(np.minimum(yy / 2.5, np.minimum(xx, W * PX - xx) / 2.5), 0, 1)     # trees and land run out softly at the frame
        white = np.dstack([np.full((H, W, 3), 255.0), (1 - rim) * 255])
        hub = cv2.dilate((has & ~land).astype(np.uint8), np.ones((3, 3), np.uint8)) * al
        for n_, pic, depth in (("all", np.dstack([im, al]), 300), ("rim", white, 0.2), ("building", np.dstack([im, hub]), 0.1)):
            f = "%s_%s.png" % (s["name"], n_)
            Image.fromarray(pic.clip(0, 255).astype(np.uint8), "RGBA").save(os.path.join(a.out, f))
            files.append(dict(file=f, x=x0, z=z0, w=W * PX, h=H * PX, depth=depth))
        U = unary_union([g.buffer(0.004, join_style=2) for g in solid]).buffer(-0.004, join_style=2)
        U = [g for g in getattr(U, "geoms", [U]) if g.area > 0.002]
        # the ground: the paving of the building at 0, outside it the surface of the site
        g = []
        xs = np.arange(x0 - 1, x1 + 1.01, 0.1)
        cut = turned(site[mat != "kerb"], s) - (0, 0, s.get("ground_at", s.get("front", 0)))        # ground_at: m from the view plane, where the front plane would cut the pit of a house
        cut = cut[(cut[..., 2].min(1) < 0) & (cut[..., 2].max(1) >= 0)]
        E = []
        for t in cut:
            h = [t[i][:2] + (t[i - 1][:2] - t[i][:2]) * t[i][2] / (t[i][2] - t[i - 1][2]) for i in range(3) if (t[i][2] < 0) != (t[i - 1][2] < 0)]
            if len(h) == 2:
                E.append(sorted(map(tuple, h)))
        floors = s["paving"] if isinstance(s["paving"][0], list) else [s["paving"]]      # several houses: one stretch each
        for x in xs:
            z = max([p[1] + (q[1] - p[1]) * (x - p[0]) / max(q[0] - p[0], 1e-9) for p, q in E if p[0] <= x <= q[0]], default=None)
            if any(la <= x <= lb for la, lb in floors):
                z = 0.0
            if z is not None:
                g.append((round(float(x), 2), round(float(z), 3)))
        for v, left in [(v, i == 0) for f in floors for i, v in enumerate(f)]:      # the edge of the paving stands upright
            o = sorted(q for q in g if (v - 0.9 < q[0] < v - 0.15 if left else v + 0.15 < q[0] < v + 0.9))
            if o:                                                   # level beside the edge: the middle value of the first metre, without its kerb
                h = float(np.median([q[1] for q in o]))
                g = [q for q in g if q not in o and not min(v, o[0][0]) < q[0] < max(v, o[-1][0])]
                g += [(v, 0.0), (v + (-0.001 if left else 0.001), h)]
        g.sort()
        gx = np.array(g)
        tr = []
        for i, (lib, x, y, z, w, h) in enumerate(trees):
            if not lib.startswith("Tree"):
                continue
            q = turned(np.array([x, y, z]), s)
            if 0.5 < q[2] < 70 and x0 - 4 < q[0] < x1 + 4:
                tr.append(dict(x=round(float(q[0]), 2), v=round(float(q[2]), 1), z=z - 0.1, h=h, file="alder%d_0_green.png" % (i % 6 + 1)))
        scene = dict(scale=J["scale"], season="summer", x=s["x"], z=s["z"], ground=[list(q) for q in g], view=[], images=files, trees=tr, folder=a.out,
                     cut=dict(solid=[list(map(list, c.exterior.coords)) for c in U], holes=[list(map(list, r.coords)) for c in U for r in c.interiors]),
                     people=[dict(q) for q in s.get("people", [])], labels=[])
        for q in scene["people"]:
            q.setdefault("z", 0.0)
            under = [g.bounds[3] for g in U if g.bounds[0] <= q["x"] <= g.bounds[2] and g.bounds[3] <= q["z"] + 1 and g.bounds[3] > q["z"]]
            q["z"] = q.pop("on_cut", False) and max(under, default=q["z"]) or q["z"]
        json.dump(scene, open(os.path.join(a.out, s["name"] + ".json"), "w"))
        L.LOOK["ground_m"] = J["ground_m"]
        sec = L.Section(scene, a.trees, "")
        body = scene.pop("people")
        scene["people"], scene["people_inside"] = [], body
        sec.draw()
        page, font = sec.page, sec.font
        bold = fitz.Font(fontfile=next(q for q in (r"C:\Windows\Fonts\arialbd.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf") if os.path.isfile(q)))

        def text(x, z, t, mm, f=font, right=False):
            size = mm / 0.716 * MM
            tw = fitz.TextWriter(page.rect)
            q = sec.p((x, z))
            tw.append((q.x - (f.text_length(t, size) if right else 0), q.y), t, font=f, fontsize=size)
            tw.write_text(page, color=(0.07, 0.07, 0.07))
            return f.text_length(t, size) / sec.k
        for z, t in s["levels"]:                                    # triangle on a thin line, the figure above it
            x = s["level_x"]
            sec.poly([(x, z), (x + 3.4, z)], None, "808080", close=False)
            sec.poly([(x + 0.4, z), (x + 0.1, z + 0.4), (x + 0.7, z + 0.4)], "FFFFFF", "4A4A4A")
            text(x + 0.95, z + 0.18, t, SIZES["drawing_label"])
        for q in s.get("tops", []):                                 # highest cut point of one part of the building, read from the cut
            z = max(p[1] for c in U for p in c.exterior.coords if q["in"][0] <= p[0] <= q["in"][1])
            x = q["x"]
            sec.poly([(x, z), (x + 3.4, z)], None, "808080", close=False)
            sec.poly([(x + 0.4, z), (x + 0.1, z + 0.4), (x + 0.7, z + 0.4)], "FFFFFF", "4A4A4A")
            text(x + 0.95, z + 0.18, "%+.2f" % z, SIZES["drawing_label"])
        for q in s.get("names", []):                                # name of a building part, thin line to it
            (x, z), (u, v) = q["at"], q["to"]
            w = font.text_length(q["t"], SIZES["drawing_label"] / 0.716 * MM) / sec.k
            level = abs(u - x) > w / 2                               # beside the part: the line starts at the end of the word
            sec.poly([(x + (w / 2 + 0.2) * np.sign(u - x), z + 0.35), (u, v)] if level else [(x, z - 0.2 if v < z else z + 0.75), (u, v)], None, "4A4A4A", close=False)
            text(x - w / 2, z, q["t"], SIZES["drawing_label"])
        if s.get("sun"):                                            # noon sun on the shortest day, turned into the plane of the section
            q = s["sun"]
            out_, in_, sill, head = q["window"]
            d = q["side"]
            steep = lambda tilt: np.tan(np.radians(90 - 39.11952 + tilt)) / q["turn"]
            t = steep(-23.44)
            a_, b_ = out_ - d * (head - q["floor"]) / t, in_ - d * (sill - q["floor"]) / t
            sec.poly([(out_ + d * 2, head + 2 * t), (out_, head), (a_, q["floor"]), (b_, q["floor"]), (in_, sill), (out_ + d * 2, sill + (2 + abs(out_ - in_)) * t)], "EBC8A8", None)
            print("%s: December sun reaches %.1f m into the room" % (s["name"], abs(in_ - a_)))
            x, z = q["text_at"]
            text(x, z, "21 December, noon", SIZES["drawing_label"])
        x, z = s["title_at"]
        text(x, z, "%s  1:%d" % (s.get("say") or "Section " + s["title"], J["scale"]), SIZES["drawing_title"])
        if s.get("bar_at"):
            x, z = s["bar_at"]
            for u, v, c in ((0, 5, "141414"), (5, 10, "FFFFFF"), (10, 20, "141414")):
                sec.poly([(x + u, z), (x + v, z), (x + v, z + 0.2), (x + u, z + 0.2)], c, "141414")
            for u, t in ((0, "0"), (5, "5"), (10, "10"), (20, "20 m")):
                text(x + u - 0.3, z + 0.45, t, SIZES["drawing_label"])
        f = os.path.join(a.out, s["file"] + ".pdf")
        sec.save(f, 150)
        area = sum(c.area for c in U)
        top = max(c.bounds[3] for c in U) if U else 0
        print("%s: cut %.1f m² in %d pieces, highest cut point %+.2f, ground %+.2f to %+.2f outside the paving, %d trees, %.1f x %.1f mm" % (s["name"], area, len(U), top, gx[:, 1].min(), gx[:, 1].max(), len(tr), page.rect.width / MM, page.rect.height / MM))
        if area < 3 and not s.get("say"):
            flags.append(s["name"])
    print("RESULT ok" if not flags else "FLAG almost nothing cut in " + ", ".join(flags))


if __name__ == "__main__":
    main()
