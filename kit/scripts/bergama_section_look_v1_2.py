"""bergama_section_look_v1_2.py: draws one section in the project's section look.

python bergama_section_look_v1_2.py SCENE.json OUT.pdf [--trees DIR]

The look (line weights, colours, trees, letters) stands only in kit/Data/section_look_v1.json, the content only in the
scene file, so every section takes the same look. Needs pymupdf, numpy, pillow, shapely. Writes OUT.pdf and OUT.png.
Scene, all in metres (x along the cut, z = level); --trees = the folder library/trees_real_2026-12-24 of the project files:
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
"""
import argparse, json, math, os, random
import numpy as np
import pymupdf as fitz
from io import BytesIO
from PIL import Image, ImageFilter
from shapely.geometry import LineString

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "Data")
LOOK = json.load(open(os.path.join(DATA, "section_look_v1.json"), encoding="utf-8"))
FONTS = ["C:/Windows/Fonts/arial.ttf", "/Library/Fonts/Arial.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"]
MM = 72 / 25.4
CUTOUTS = json.load(open(os.path.join(DATA, "cutouts", "cutouts.json"), encoding="utf-8"))["cutouts"]
PEOPLE = {e["file"][:-4]: e for k, v in CUTOUTS.items() if k.startswith("person") for e in (v if isinstance(v, list) else [v])}


def rgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


class Section:
    def __init__(self, scene, trees):
        self.s, self.trees = scene, trees
        self.k = 1000.0 / scene["scale"] * MM                      # points per metre
        (self.x0, x1), (z0, self.z1) = scene["x"], scene["z"]
        self.doc = fitz.open()
        self.page = self.doc.new_page(width=(x1 - self.x0) * self.k, height=(self.z1 - z0) * self.k)
        self.font = fitz.Font(fontfile=next(f for f in FONTS if os.path.isfile(f)))
        self.thin = LOOK["thin_mm"] * MM
        self.pics = {}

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
            c = mean + (c - mean) * o["contrast"]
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

    def save(self, out, dpi):
        self.doc.save(out, garbage=3, deflate=True)
        self.page.get_pixmap(dpi=dpi).save(os.path.splitext(out)[0] + ".png")


def main():
    a = argparse.ArgumentParser()
    a.add_argument("scene")
    a.add_argument("out")
    a.add_argument("--trees", default="/mnt/project-files/library/trees_real_2026-12-24/")
    a.add_argument("--dpi", type=int, default=150)
    a = a.parse_args()
    scene = json.load(open(a.scene, encoding="utf-8"))
    scene["folder"] = os.path.dirname(os.path.abspath(a.scene))
    sec = Section(scene, a.trees)
    sec.draw()
    sec.save(a.out, a.dpi)
    print("section drawn: %s, 1:%d, %.0f x %.0f mm" % (a.out, sec.s["scale"], sec.page.rect.width / MM, sec.page.rect.height / MM))


if __name__ == "__main__":
    main()
