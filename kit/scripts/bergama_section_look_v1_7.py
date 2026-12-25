"""bergama_section_look_v1_7.py: draws one section in the project's section look.

python bergama_section_look_v1_7.py SCENE.json OUT.pdf [--trees DIR] [--textures DIR]

The look (line weights, colours, trees, letters) stands only in kit/Data/section_look_v1.json, the content only in the
scene file, so every section takes the same look. Needs pymupdf, numpy, pillow, shapely. Writes OUT.pdf and OUT.png.
Scene, all in metres (x along the cut, z = level); --trees = the folder library/trees_real_2026-12-24 of the project files,
--textures = the pictures of bergama_surface_textures_v1.py:
  scale 250, x [from, to], z [bottom, top], season
  ground [[x,z]..]   the cut line, running up over cut buildings
  view pieces, images, buildings and trees are drawn from the far to the near one by "depth" (trees: "v")
  images [{file, x, z, w, h, depth}]   pictures beside the scene file: slopes shaded by distance
  rooms [{poly, proposal}]   cut {solid [..], holes [..]}   a cut building of the project: rooms, then walls and floors in black
  buildings [{depth, faces [[[x,z]..]..], far, proposal}]   view [{role lawn | paving | line | wall | roof | proposal | inside | inwall, poly, depth}]
  canopy [[beam | plate | roof | slat | tree, [[x,z]..]]..]
  trees [{x,z,h,v = metres behind the cut,file}]   people [{x,z,who,flip,k}]
  rails {h, cut [[x, z of the foot]..], seen [[foot a, foot b, depth]..]}
  water {level, x [from, to]}   reeds {x [from, to], h}   labels [{x,z,text [..],to_x,side}]
  under {paved [[from, to, texture]..], planted [[from, to]..], stores [{x [from, to], paving = lowest level above it}],
         fill = share of the 1 m of water, roots [[x, tree height, tree picture]..], notes [{x, z, text}]}   earth, paving layers, water stores and roots below the cut
  strips {z [bottom, top], items [{x [from, to], text [..]}]}   the surfaces along the cut, by name
  signs [{kind drop | loop, x, z}]   legend {x, z, items [{kind, text [..]}]}   water signs and what they mean
"""
import argparse, json, math, os, random
import numpy as np
import pymupdf as fitz
from io import BytesIO
from PIL import Image, ImageDraw, ImageFilter
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "Data")
LOOK = json.load(open(os.path.join(DATA, "section_look_v1.json"), encoding="utf-8"))
FONTS = ["C:/Windows/Fonts/arial.ttf", "/Library/Fonts/Arial.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"]
MM = 72 / 25.4
SURF = json.load(open(os.path.join(DATA, "surface_textures_v1.json"), encoding="utf-8"))
CUTOUTS = json.load(open(os.path.join(DATA, "cutouts", "cutouts.json"), encoding="utf-8"))["cutouts"]
PEOPLE = {e["file"][:-4]: e for k, v in CUTOUTS.items() if k.startswith("person") for e in (v if isinstance(v, list) else [v])}


def rgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


class Section:
    def __init__(self, scene, trees, textures):
        self.s, self.trees, self.textures = scene, trees, textures
        self.k = 1000.0 / scene["scale"] * MM                      # points per metre
        (self.x0, x1), (z0, self.z1) = scene["x"], scene["z"]
        self.doc = fitz.open()
        self.page = self.doc.new_page(width=(x1 - self.x0) * self.k, height=(self.z1 - z0) * self.k)
        self.font = fitz.Font(fontfile=next(f for f in FONTS if os.path.isfile(f)))
        self.thin = LOOK["thin_mm"] * MM
        self.pics = {}
        self.rooted = []                                           # roots drawn so far, in (x, depth)

    def p(self, q):
        return fitz.Point((q[0] - self.x0) * self.k, (self.z1 - q[1]) * self.k)

    def poly(self, q, fill=None, line=None, w=None, close=True, dash=None, join=0):
        sh = self.page.new_shape()
        sh.draw_polyline([self.p(a) for a in q])
        sh.finish(fill=rgb(fill) if fill else None, color=rgb(line) if line else None, width=(w or self.thin) if line else 0, closePath=close, dashes=dash, lineJoin=join, lineCap=0)
        sh.commit()

    def under(self, g):
        """the cut line moved half its thickness into the ground (to the right of the drawing direction, left to right)"""
        return LineString(g).offset_curve(-LOOK["ground_m"] / 2, join_style="mitre")

    def ground(self, x):
        g = np.array(self.s["ground"])
        return float(np.interp(x, g[:, 0], g[:, 1]))

    def picture(self, key, make, x, z, w, h):
        """x = middle, z = foot"""
        a, b = self.p((x - w / 2, z + h)), self.p((x + w / 2, z))
        if key in self.pics:
            self.page.insert_image(fitz.Rect(a, b), xref=self.pics[key], keep_proportion=False)
        else:
            f = BytesIO()
            make().save(f, "PNG")
            self.pics[key] = self.page.insert_image(fitz.Rect(a, b), stream=f.getvalue(), keep_proportion=False)

    # ---------------------------------------------------------------- the parts
    def tree(self, t):
        d = LOOK["tree_depth_m"]
        layer = "near" if t["v"] <= d["near"] else "mid" if t["v"] <= d["mid"] else "far"
        o = LOOK["tree_" + layer]
        im = Image.open(os.path.join(self.trees, t["file"])).convert("RGBA")

        def make():
            q = im
            if q.height > 1000:
                q = q.resize((int(q.width * 1000 / q.height), 1000), Image.LANCZOS)
            a = np.asarray(q).astype(float) / 255
            c, al = a[..., :3], a[..., 3:]
            if t.get("green"):                                     # leaves of an autumn picture back to summer green, bark stays
                g = c.max(2, keepdims=True)
                leaf = np.clip((c[..., :1] - c[..., 2:]) * 4 - 0.25, 0, 1)
                c = c * (1 - leaf) + leaf * g * np.array([0.74, 0.86, 0.50])
            c = c ** o["gamma"]
            grey = c.mean(2, keepdims=True)
            c = grey + (c - grey) * o["saturation"]
            c = c * np.array(LOOK["tree_tint"][self.s["season"]])
            c = c + (1 - c) * o["lighten"]
            mean = (c * al).sum((0, 1)) / max(al.sum(), 1)         # less light and dark between the leaves
            c = mean + (c - mean) * o["contrast"] * LOOK["tree_even"]["contrast"]
            lum = LOOK["tree_even"]["lum_" + layer]                # dense dark trees come up to the tone of the others
            if mean.mean() < lum:
                c = c + (1 - c) * (lum - mean.mean()) / (1 - mean.mean())
            r = o["soft_m"] * a.shape[0] / t["h"]                  # soft leaves: blur in metres, colour weighted by cover
            pre = Image.fromarray((np.clip(np.concatenate([c * al, al], 2), 0, 1) * 255).astype(np.uint8))
            e = np.asarray(pre.filter(ImageFilter.GaussianBlur(r))).astype(float) / 255
            c, al = e[..., :3] / np.maximum(e[..., 3:], 1 / 255), e[..., 3:]
            return Image.fromarray((np.clip(np.concatenate([c, al * o["alpha"]], 2), 0, 1) * 255).astype(np.uint8))
        self.picture((t["file"], layer, bool(t.get("green")), round(t["h"] / 3)), make, t["x"], t["z"], t["h"] * im.width / im.height, t["h"])

    def building(self, b):
        far = "far" if b.get("far") else "near"
        n = len(b["faces"])
        for i, f in enumerate(b["faces"]):
            col = LOOK["fill_proposal"] if b.get("proposal") else LOOK["fill_" + far + ("_side" if i % 2 and n > 1 else "")]
            self.poly(f, col, LOOK["thin_" + far])

    def canopy(self, faces):
        """all faces, already sorted from the back to the front, in one go (thousands of small triangles)"""
        cl, sh = LOOK["canopy_line"], self.page.new_shape()
        for role, f in faces:
            if abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(f, f[1:] + f[:1]))) < 0.002:
                continue                                           # seen edge-on
            col = {"roof": LOOK["canopy_fill"], "glass": LOOK["canopy_glass"], "slat": "D8D6D0"}.get(role, LOOK["canopy_frame"])
            sh.draw_polyline([self.p(a) for a in f])
            sh.finish(fill=rgb(col), color=rgb(cl if role in ("roof", "glass") else col), width=0.05 * MM, closePath=True)
        sh.commit()

    def piece(self, q):
        r = q["role"]
        if r == "lawn":
            return self.lawn(q["poly"])
        far = "far" if q["depth"] > LOOK["tree_depth_m"]["mid"] else "near"
        fill = {"paving": LOOK["paving"], "wall": LOOK["fill_" + far], "roof": LOOK["fill_" + far + "_side"], "proposal": LOOK["fill_proposal"]}.get(r)
        self.poly(q["poly"], fill, LOOK["thin_" + far])

    def shade(self, m):
        a, b = self.p((m["x"], m["z"] + m["h"])), self.p((m["x"] + m["w"], m["z"]))
        self.page.insert_image(fitz.Rect(a, b), filename=os.path.join(self.s["folder"], m["file"]), keep_proportion=False)

    def lawn(self, q, cols=None):
        """a slope behind the cut: pale at the top, greener at the foot (or a room: grey at the top, white at the floor)"""
        cols = cols or LOOK["lawn"]
        self.poly(q, cols[0])
        zs = [a[1] for a in q]
        lo, hi = min(zs), max(zs)
        c = np.array([rgb(h) for h in cols])
        n = 160
        im = np.zeros((n, 1, 3))
        for i in range(3):
            im[:, 0, i] = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(c)), c[:, i])
        f = BytesIO()
        Image.fromarray((im * 255).astype(np.uint8)).resize((4, n)).save(f, "PNG")
        # the picture is cut to the outline through a mask drawn at 40 px per metre
        x0, x1 = min(a[0] for a in q), max(a[0] for a in q)
        from PIL import ImageDraw
        s = 40
        w, h = max(2, int((x1 - x0) * s)), max(2, int((hi - lo) * s))
        m = Image.new("L", (w, h), 0)
        ImageDraw.Draw(m).polygon([((a[0] - x0) * s, (hi - a[1]) * s) for a in q], fill=255)
        g = Image.open(f).convert("RGB").resize((w, h))
        g.putalpha(m)
        self.picture(("lawn", id(q)), lambda: g, (x0 + x1) / 2, lo, x1 - x0, hi - lo)

    def person(self, r):
        e = PEOPLE[r["who"]]
        solid = os.path.join(DATA, "cutouts", r["who"] + "_solid.png")  # made for the black figure (open bicycle wheels)
        im = Image.open(solid if os.path.isfile(solid) else os.path.join(DATA, "cutouts", e["file"])).convert("RGBA")
        im = im.crop(im.getchannel("A").getbbox())
        if r.get("flip"):
            im = im.transpose(Image.FLIP_LEFT_RIGHT)

        def make():                                                # the line drawing as a full black figure
            q = im.resize((max(1, int(im.width * 300 / im.height)), 300), Image.LANCZOS)
            a = np.asarray(q)[..., 3]
            out = np.zeros(a.shape + (4,), np.uint8)
            out[..., :3] = [int(v * 255) for v in rgb(LOOK["person"])]
            out[..., 3] = a
            return Image.fromarray(out)
        h = e["h_m"] * r.get("k", 1)
        self.picture((r["who"], bool(r.get("flip"))), make, r["x"], r.get("z", self.ground(r["x"])), h * im.width / im.height, h)

    def label(self, l):
        size = LOOK["label_cap_m"] * self.k / 0.716                # cap height of Arial = 0.716 of its size
        x, z = l["x"], l["z"]
        m = LOOK["mark_m"]
        if l.get("to_x"):
            self.poly([(x, z), (l["to_x"], z)], None, "808080", close=False, dash="[%.1f %.1f] 0" % (0.6 * self.k, 0.45 * self.k))
        self.poly([(x, z), (x - m / 2, z + m), (x + m / 2, z + m)], "FFFFFF", "4A4A4A")
        tw = fitz.TextWriter(self.page.rect)
        for i, t in enumerate(l["text"]):
            y = z + m + 0.35 + (len(l["text"]) - 1 - i) * LOOK["label_leading_m"]
            w = self.font.text_length(t, size) / self.k
            tw.append(self.p((x - w + m / 2 if l.get("side") == "l" else x - m / 2 if l.get("side") == "r" else x - w / 2, y)), t, font=self.font, fontsize=size)
        tw.write_text(self.page, color=rgb(LOOK["label_colour"]))

    def reeds(self, r):
        rnd = random.Random(1)
        sh = self.page.new_shape()
        a, b = r["x"]
        for x in np.arange(a, b, 0.07):
            if rnd.random() > min(1, 0.15 + 3.2 * min(x - a, b - x) / (b - a)):
                continue                                           # thinner towards both ends
            z, h, k = self.ground(x), r["h"] * rnd.uniform(0.65, 1.08), rnd.uniform(-0.22, 0.22)
            sh.draw_bezier(self.p((x, z)), self.p((x, z + h * 0.5)), self.p((x + k * 0.4, z + h * 0.8)), self.p((x + k, z + h)))
        sh.finish(color=rgb(LOOK["reed"][self.s["season"]]), width=0.045 * self.k, closePath=False, stroke_opacity=0.75)
        sh.commit()

    def rail(self, q):
        """a railing behind the cut: hand rail, middle rail and a post every metre, one thin grey line"""
        (xa, za), (xb, zb), depth = q
        h, n = self.s["rails"]["h"], max(1, round(abs(xb - xa)))
        col = LOOK["thin_near" if depth < LOOK["tree_depth_m"]["near"] else "thin_far"]
        for f in (h, h / 2):
            self.poly([(xa, za + f), (xb, zb + f)], None, col, close=False)
        for i in range(n + 1):
            x, z = xa + (xb - xa) * i / n, za + (zb - za) * i / n
            self.poly([(x, z), (x, z + h)], None, col, close=False)

    # ---------------------------------------------------------------- below the cut
    def earth(self, u):
        """earth that fades to white, darker below planting, with the paving layers and the river bed on top of it"""
        o, px = LOOK["under"], LOOK["under"]["px_per_m"]
        x0, x1 = self.s["x"]
        n = int((x1 - x0) * px)
        x = x0 + (np.arange(n) + 0.5) / px
        g = np.array(self.s["ground"])
        top = np.interp(x, g[:, 0], g[:, 1])
        hi, lo = top.max(), top.min() - o["earth_m"]
        d = (top[None, :] - (hi - (np.arange(int((hi - lo) * px)) + 0.5) / px)[:, None]).astype(np.float32)      # depth below the surface

        def tile(name):
            t = Image.open(os.path.join(self.textures, name + ".png")).convert("RGB")
            m = SURF["tile_m"] * px
            t = np.asarray(t.resize((m, m), Image.LANCZOS)).astype(np.float32) / 255
            return np.tile(t, (d.shape[0] // m + 1, n // m + 1, 1))[:d.shape[0], :n]

        rnd = np.random.default_rng(3)
        w = np.hanning(5 * px)                                     # the lower edge follows a smoothed surface: no steps below walls
        soft = np.convolve(np.pad(top, len(w) // 2, mode="edge"), w / w.sum(), "same")[len(w) // 2:][:n]
        fade = np.clip(1 - (d - (top - soft)[None, :]) / o["earth_m"], 0, 1)
        c = tile("soil")
        cloud = sum(k * np.asarray(Image.fromarray(rnd.integers(0, 255, (d.shape[0] // m + 2, n // m + 2), np.uint8)).resize((n, d.shape[0]), Image.BICUBIC)).astype(np.float32) / 255
                    for m, k in ((60, 0.4), (14, 0.3), (2, 0.3)))
        al = np.clip(1.5 * fade ** 1.3 - 0.75 * cloud * (1 - fade), 0, 1) * o["earth_alpha"]
        for a, b in u.get("planted", []):
            k = ((x > a) & (x < b))[None, :] * np.clip(1 - d / o["root_zone_m"], 0, 1) * (0.55 + 0.45 * cloud)
            c = c * (1 - k[..., None] * (1 - np.array(rgb(o["root_zone"]), np.float32) / np.array(rgb("B4A89C"), np.float32)))
        for a, b, name in u.get("paved", []):                      # paving and concrete go down as deep as the earth and fade with it
            c = np.where(((x > a) & (x < b))[None, :, None], tile(name) * o["paving_tone"].get(name, o["paving_tone"]["other"]), c)
        al = np.where(d < 0, 0, al)
        self.picture("earth", lambda: Image.fromarray((np.clip(np.dstack([c, al]), 0, 1) * 255).astype(np.uint8)), (x0 + x1) / 2, lo, x1 - x0, hi - lo)

    def roots(self, u, x, h, file):
        """roots as a clean drawing: the trunk flares into a few strong roots (long shallow ones to both sides, slanting ones, one or two
        down), each narrows evenly to a point and forks at a sharp angle into thinner ones; no root crosses another. Shapes after the
        sources in section_look_v1.json, roots_drawn. Each tree has its own (seed = its place). They stop before a store or a wall."""
        o, rnd = LOOK["under"]["roots_drawn"], random.Random(int(x * 100))
        im = np.asarray(Image.open(os.path.join(self.trees, file)).convert("RGBA"))[..., 3] > 128
        m = h / im.shape[0]                                        # metres in one picture point
        foot = np.where(im[-max(3, int(0.35 / m)):].any(0))[0]     # the trunk where it meets the ground
        a, b = [x + (q - im.shape[1] / 2) * m for q in (foot[0], foot[-1])]
        c, thick = (a + b) / 2, min(max(b - a, o["trunk"][0] * h), o["trunk"][1] * h)
        cols = np.where(im.any(0))[0]
        reach = min((cols[-1] - cols[0]) * m / 2 * o["spread"], o["max_spread_m"])
        deep = min(o["depth"] * h, o["max_depth_m"])
        stores = [(q["x"][0] - 0.3, q["x"][1] + 0.3) for q in u.get("stores", [])]
        done, step = [], 0.05                                      # done: (line in (x, depth), radii, shape)

        def grow(px, dep, head, goal, length, r0, sway):
            """head, goal in degrees: 0 = to the right, 90 = down, 180 = to the left"""
            q, n, ph, wave = [], max(4, int(length / step)), rnd.uniform(0, 6.28), rnd.uniform(1.1, 1.9)
            for k in range(n + 1):
                s = k * step
                if k and (any(s0 < px < s1 for s0, s1 in stores) or abs(self.ground(px + 0.1) - self.ground(px - 0.1)) > 0.25):
                    break
                q.append((px, dep))
                head += (goal - head) * step / o["bend_m"]
                t = math.radians(head + sway * math.sin(ph + 6.28 * s / wave) * min(1, s / 0.5))
                px, dep = px + step * math.cos(t), dep + step * math.sin(t)
                dep = max(dep, min(0.16, 0.5 * s))                 # never up into the ground line
                if dep > deep:
                    break
            return q

        def add(q, r0, base=None):
            """keeps a root only as far as it stays clear of the others (base = the root it forks from) and of the trees beside; it always ends in a point"""
            free = 0 if base is None else 2.4 * (base[1] + o["clear_m"])
            near = [g[2] for g in done if g is not base[0]] if base else []
            for k in range(len(q)):
                a = Point(q[k])
                if any(s.distance(a) < o["clear_m"] for s in near + self.rooted) or base and k * step > free and base[0][2].distance(a) < o["clear_m"]:
                    q = q[:max(0, k - 2)]
                    break
            if len(q) * step < o["min_m"]:
                return None
            n = len(q) - 1
            r = [o["tip_m"] / 2 + (r0 - o["tip_m"] / 2) * (1 - k / n) ** o["taper"] for k in range(n + 1)]
            d = np.gradient(np.array(q), axis=0)
            d = d / np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]
            left = [(p[0] - v[1] * w, p[1] + v[0] * w) for p, v, w in zip(q, d, r)]
            right = [(p[0] + v[1] * w, p[1] - v[0] * w) for p, v, w in zip(q, d, r)]
            done.append((q, r, Polygon(left + right[::-1]).buffer(0).union(Point(q[0]).buffer(r[0]))))
            return done[-1]

        level = []
        for side in (1, -1):                                       # the strong roots: two long ones, two slanting ones, one or two down
            turn = lambda v, side=side: v if side > 0 else 180 - v
            f = rnd.uniform(0.82, 1.0)
            level.append((side, add(grow(c + side * 0.36 * thick, -0.05, turn(rnd.uniform(38, 50)), turn(rnd.uniform(3, 9)), reach * f, 0, o["sway"]), thick * rnd.uniform(0.17, 0.21))))
        for side in (1, -1):
            turn = lambda v, side=side: v if side > 0 else 180 - v
            level.append((side, add(grow(c + side * 0.20 * thick, -0.05, turn(rnd.uniform(62, 70)), turn(rnd.uniform(30, 42)), reach * rnd.uniform(0.55, 0.72), 0, o["sway"]), thick * rnd.uniform(0.14, 0.18))))
        lean = rnd.choice((-1, 1))
        level.append((lean, add(grow(c - lean * 0.02 * thick, -0.05, 90 - lean * 5, 90 - lean * rnd.uniform(4, 16), deep * 1.05, 0, o["sway"]), thick * rnd.uniform(0.13, 0.16))))
        for depth_ in range(o["levels"]):                          # then every root forks, the strong ones first
            nxt = []
            for side, g in level:
                if not g:
                    continue
                q, r, _ = g
                length, n = len(q) * step, len(q) - 1
                s, up = rnd.uniform(*o["first_fork_m"]) * (1 if depth_ == 0 else 0.7), rnd.random() < 0.5
                while s < length * 0.72:
                    k = min(n - 1, int(s / step))
                    head = math.degrees(math.atan2(q[k + 1][1] - q[k][1], q[k + 1][0] - q[k][0]))
                    head += 360 if head < -90 else 0
                    out = head if side > 0 else 180 - head         # angle measured outwards, so both sides follow one rule
                    if q[k][1] < 0.55:                             # just below the ground a fork can only go down
                        up = False
                    for t in range(5):
                        way = (-1 if up else 1) * rnd.uniform(*o["fork_deg"])
                        w = out + way
                        goal = max(4, min(88, out + way * 0.75 + 6))
                        w, goal = (w, goal) if side > 0 else (180 - w, 180 - goal)
                        g2 = add(grow(q[k][0], q[k][1], w, goal, (length - s) * rnd.uniform(0.6, 0.95) + 0.25, 0, o["sway"] * 1.2), r[k] * rnd.uniform(0.62, 0.78), (g, r[k]))
                        if g2:
                            nxt.append((side, g2))
                            break
                        if q[k][1] >= 0.55:
                            up = not up
                    up = not up
                    s += rnd.uniform(*o["fork_every_m"]) * (1 if depth_ == 0 else 0.75)
            level = nxt
        self.rooted += [g[2] for g in done]
        e = o["web_m"]
        body = unary_union([g[2] for g in done]).buffer(e).buffer(-e)      # soft webs where two roots part
        put = lambda q: [(px, self.ground(px) - LOOK["ground_m"] * 0.8 - d) for px, d in q]
        for g in getattr(body, "geoms", [body]):
            sh = self.page.new_shape()
            for ring in [g.exterior] + list(g.interiors):
                sh.draw_polyline([self.p(q) for q in put(ring.coords)])
            sh.finish(fill=rgb(o["fill"]), color=rgb(o["line"]), width=o["line_mm"] * MM, even_odd=True, closePath=True, lineJoin=1)
            sh.commit()
        for q, r, _ in done:                                       # one light stroke along the upper side of the thick parts
            n = sum(w > o["light_from_m"] for w in r)
            if n > 8:
                left = [(p[0], p[1] - w * 0.35) for p, w in zip(q[3:n], r[3:n])]
                self.poly(put(left), None, o["light"], o["light_mm"] * MM, close=False, join=1)

    def store(self, r, fill):
        """a water store right below the paving: its lid follows the ground, its floor and its water are level"""
        o = LOOK["under"]["store"]
        (a, b), w = r["x"], o["wall_m"]
        floor = r["paving"] - LOOK["under"]["paving_m"] - o["slab_m"] - o["water_m"]

        def lid(x0, x1, dz):
            return [(x, self.ground(x) - dz) for x in np.linspace(x0, x1, 12)]
        self.poly(lid(a, b, 0) + [(b, floor - o["slab_m"]), (a, floor - o["slab_m"])], o["wall"], LOOK["thin_near"])
        a, b, z = a + w, b - w, floor + fill * o["water_m"]
        self.poly(lid(a, b, LOOK["ground_m"] + 0.12) + [(b, floor), (a, floor)], "FFFFFF", LOOK["thin_near"])
        self.poly([(a, floor), (b, floor), (b, z), (a, z)], LOOK["water_fill"])
        self.poly([(a, z), (b, z)], None, LOOK["water_line"], 0.07 * self.k, close=False)

    def sign(self, r):
        """drop = rain into a store, loop = stored water back into use"""
        x, z, m, col = r["x"], r["z"], LOOK["under"]["sign_m"] * r.get("k", 1), rgb(LOOK["under"]["sign"])
        sh = self.page.new_shape()
        w = m * (0.30 if r["kind"] == "drop" else 0.17)
        q = [(x, z + 3.1 * w)] + [(x + w * math.cos(t), z + w + w * math.sin(t)) for t in np.linspace(0.45, -math.pi - 0.45, 24)]
        dz = 0 if r["kind"] == "drop" else m * 0.22
        sh.draw_polyline([self.p((a, b + dz)) for a, b in q])
        sh.finish(fill=col, color=None, closePath=True)
        if r["kind"] == "loop":
            c = (x, z + m * 0.45)
            for turn in (0, math.pi):
                arc = [(c[0] + m * 0.45 * math.cos(turn + t), c[1] + m * 0.45 * math.sin(turn + t)) for t in np.linspace(-1.0, 1.15, 20)]
                sh.draw_polyline([self.p(a) for a in arc])
                sh.finish(color=col, width=m * 0.11 * self.k, closePath=False)
                e, t = arc[-1], turn + 1.15
                f, n = (-math.sin(t), math.cos(t)), (math.cos(t), math.sin(t))
                sh.draw_polyline([self.p((e[0] + f[0] * m * u + n[0] * m * v, e[1] + f[1] * m * u + n[1] * m * v)) for u, v in ((0, 0.16), (0.27, 0), (0, -0.16))])
                sh.finish(fill=col, color=None, closePath=True)
        sh.commit()

    def lines(self, x, z, text, side="m", colour=None):
        """small text, first line at z"""
        size = LOOK["under"]["text_cap_m"] * self.k / 0.716
        tw = fitz.TextWriter(self.page.rect)
        for i, t in enumerate(text):
            w = self.font.text_length(t, size) / self.k
            tw.append(self.p((x - w / 2 if side == "m" else x, z - i * LOOK["under"]["text_leading_m"])), t, font=self.font, fontsize=size)
        tw.write_text(self.page, color=rgb(colour or LOOK["label_colour"]))

    def strips(self, r):
        hi = r["z"][1]
        for x in sorted({round(v, 2) for i in r["items"] for v in i["x"]}):
            self.poly([(x, hi - 2.0), (x, hi)], None, LOOK["under"]["tick"], 0.25 * MM, close=False)
        for i in r["items"]:
            self.lines(sum(i["x"]) / 2, hi - 3.2, i["text"])

    # ---------------------------------------------------------------- the whole section, from the back to the front
    def draw(self):
        s = self.s
        items = [(t["v"], self.tree, t) for t in s["trees"]] + [(b["depth"], self.building, b) for b in s.get("buildings", [])]
        items += [(q["depth"], self.piece, q) for q in s["view"] if q["role"] not in ("inside", "inwall")] + [(m["depth"], self.shade, m) for m in s.get("images", [])]
        if s.get("canopy"):
            items.append((s.get("canopy_depth", 100), self.canopy, s["canopy"]))
        items += [(q[2], self.rail, q) for q in s.get("rails", {}).get("seen", [])]
        for _, how, o in sorted(items, key=lambda r: -r[0]):
            how(o)
        g = [tuple(a) for a in s["ground"]]
        low = s["z"][0] - 1
        self.poly([(g[0][0], low)] + g + [(g[-1][0], low)], "FFFFFF")  # white under the cut line and in cut buildings
        u = s.get("under")
        if u:
            self.earth(u)
            stand = []
            for r in sorted(u.get("roots", []), key=lambda r: -r[1]):      # a small tree close beside a bigger one shares its roots
                if all(abs(r[0] - x) > LOOK["under"]["roots_drawn"]["apart_m"] for x in stand):
                    self.roots(u, *r)
                    stand.append(r[0])
            for q in u.get("stores", []):
                self.store(q, u["fill"])
            for q in u.get("notes", []):
                self.lines(q["x"], q["z"], q["text"])
        for q in s.get("rooms", []):
            if q.get("proposal"):
                self.poly(q["poly"], LOOK["fill_proposal"])
            else:
                self.lawn(q["poly"], LOOK["room"])
        for q in sorted((q for q in s["view"] if q["role"] in ("inside", "inwall")), key=lambda q: -q["depth"]):
            self.poly(q["poly"], "FFFFFF" if q["role"] == "inside" else None, LOOK["thin_near"] if q["role"] == "inside" else LOOK["thin_far"])
        if s.get("water"):
            w = s["water"]
            xs = np.arange(w["x"][0], w["x"][1], 0.02)
            wet = [x for x in xs if self.ground(x) < w["level"]]
            a, b = wet[0], wet[-1]
            self.poly([(a, w["level"]), (b, w["level"])] + [(x, self.ground(x)) for x in reversed(wet)], LOOK["water_fill"])
        if s.get("reeds"):
            self.reeds(s["reeds"])
        if s.get("water"):
            self.poly([(a, w["level"]), (b, w["level"])], None, LOOK["water_line"], 0.07 * self.k, close=False)
        for r in s["people"]:
            self.person(r)
        # the thick line lies under the ground surface, so that shallow water on it stays visible
        self.poly(list(self.under(g).coords), None, LOOK["ground_colour"], LOOK["ground_m"] * self.k, close=False)
        if s.get("cut"):
            sh = self.page.new_shape()
            for q in s["cut"]["solid"] + s["cut"]["holes"]:
                sh.draw_polyline([self.p(a) for a in q + q[:1]])
            sh.finish(fill=rgb(LOOK["ground_colour"]), color=rgb(LOOK["ground_colour"]), width=0.02 * self.k, even_odd=True, closePath=False)
            sh.commit()
            for r in s.get("people_inside", []):
                self.person(r)
        for x, z in s.get("rails", {}).get("cut", []):
            self.poly([(x, z), (x, z + s["rails"]["h"])], None, LOOK["ground_colour"], 0.08 * self.k, close=False)
        for l in s["labels"]:
            self.label(l)
        if s.get("strips"):
            self.strips(s["strips"])
        for q in s.get("signs", []):
            self.sign(q)
        if s.get("legend"):
            x, z = s["legend"]["x"], s["legend"]["z"]
            for q in s["legend"]["items"]:
                self.sign(dict(kind=q["kind"], x=x, z=z - 0.9))
                self.lines(x + 2.2, z, q["text"], "l", LOOK["under"]["sign"])
                z -= LOOK["under"]["text_leading_m"] * len(q["text"]) + 1.4

    def save(self, out, dpi):
        self.doc.save(out, garbage=3, deflate=True)
        self.page.get_pixmap(dpi=dpi).save(os.path.splitext(out)[0] + ".png")


def main():
    a = argparse.ArgumentParser()
    a.add_argument("scene")
    a.add_argument("out")
    a.add_argument("--trees", default="/mnt/project-files/library/trees_real_2026-12-24/")
    a.add_argument("--textures", default="/mnt/project-files/final_review_2026-12-23/surface_textures/")
    a.add_argument("--dpi", type=int, default=150)
    a = a.parse_args()
    scene = json.load(open(a.scene, encoding="utf-8"))
    scene["folder"] = os.path.dirname(os.path.abspath(a.scene))
    sec = Section(scene, a.trees, a.textures)
    sec.draw()
    sec.save(a.out, a.dpi)
    print("section drawn: %s, 1:%d, %.0f x %.0f mm" % (a.out, sec.s["scale"], sec.page.rect.width / MM, sec.page.rect.height / MM))


if __name__ == "__main__":
    main()
