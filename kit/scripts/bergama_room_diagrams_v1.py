# -*- coding: utf-8 -*-
"""bergama_room_diagrams_v1.py (23 Dec 2026): the room diagrams of the student sheets, drawn from the room list of the building itself.
  users    four small views, one per user group: its rooms in the marker colour, with the people they are planned for
  access   both floors apart, rooms coloured from open to everyone to staff only, entrances marked
  legend   key of the 1:200 drawings
View = the clay drawings (parallel, 35.264 degrees, corner to the viewer). Colours, line widths and letter sizes come from kit/Data.
Rooms = kit/Data/rooms_<building>.json. For N6 that file is written from the building script, so it follows every new version:
  python bergama_room_diagrams_v1.py --n6 bergama_n6_building_v115.py          writes rooms_n6.json
  python bergama_room_diagrams_v1.py --model begum.glb                         writes rooms_begum.json from the render model (bergama_ifc_to_glb: zones + floor slabs)
  python bergama_room_diagrams_v1.py --rooms rooms_n6.json --out DIR           draws the PDFs, 1:1 for the boxes of the sheet (--box WxH mm)
  --exploded --users-box 300x76                                                 both diagrams with the first floor lifted off the ground floor, dashed lines between the corners
Works when the log ends with "RESULT ok". Needs PyMuPDF and shapely."""
import importlib.util
import json
import math
import os
import sys

import pymupdf as fitz
from shapely import affinity
from shapely.geometry import LineString, MultiLineString, MultiPoint, Polygon, box
from shapely.ops import linemerge, unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "Data")
arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
load = lambda n: json.load(open(n if os.path.isfile(n) else os.path.join(DATA, n), encoding="utf-8"))
PEN = {e["key"]: e for e in load("element_pens_v7.json")["elements"]}
T = {s["key"]: s["min_mm"] for s in load("text_sizes_v1.json")["sizes"]}
rgb = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
fill = lambda k: rgb(PEN[k]["fill"][0])
line = lambda k: rgb(PEN[k]["line"])
INK, GREY = line("sign"), line("edge")
MM, CAP = 72 / 25.4, 0.716
FONT = {b: next(p for n in ns for d in (r"C:\Windows\Fonts", "/usr/share/fonts/truetype/liberation", "/Library/Fonts") for p in [os.path.join(d, n)] if os.path.isfile(p))
        for b, ns in ((False, ("arial.ttf", "LiberationSans-Regular.ttf")), (True, ("arialbd.ttf", "LiberationSans-Bold.ttf")))}
ROOM_H = 3.0                                                       # m, height of a room block in the diagrams (a drawing choice)
FLAGS = []


def log(s):
    print(s, flush=True)
    if s.startswith("FLAG"):
        FLAGS.append(s)


# ------------------------------------------------------------------ N6: rooms out of the building script
# who uses a room = Claude's reading of the room names and program codes, 23 Dec 2026, not checked by Aras yet
N6_USERS = {"Visitors": ["ex0", "ex0b", "exin", "ex1", "ex1b", "cafe", "cafe2", "cafe3", "galA", "galC", "atrA", "atrB"],
            "Farmers": ["wshop", "wshop2", "wlob", "seat", "stage"],
            "Students": ["clsA", "clsB", "sem1", "sem2", "lib", "tlab", "snich"],
            "Researchers": ["labA", "labB", "instr", "wash", "grow", "samp", "roff", "lead", "dir", "meet", "meet2", "admin"]}
N6_PEOPLE = {"ex0": "Exhibition, ground floor", "ex1": "Exhibition, first floor", "cafe": "Cafe", "clsA": "Classroom A", "clsB": "Classroom B", "sem1": "Seminar room 1",
             "sem2": "Seminar room 2", "meet": "Meeting room 1", "meet2": "Meeting room 2", "wshop": "Farmer workshop 1", "wshop2": "Farmer workshop 2", "lib": "Library",
             "tlab": "Teaching lab", "labA": "Soil + water lab", "labB": "Plant + seed lab", "roff": "Research office", "admin": "Administration", "seat": "Conference hall"}


def n6_rooms(path):
    sys.path.insert(0, os.path.dirname(os.path.abspath(path)))
    spec = importlib.util.spec_from_file_location("n6", path)
    m = importlib.util.module_from_spec(spec)
    sys.argv, keep = [path], sys.argv
    spec.loader.exec_module(m)
    sys.argv = keep
    m.layout()
    cap = load("capacities_v1.json")["buildings"]["n6"]
    people = {r["room"]: r["people"] for r in cap["rooms"]}
    people.update(cap["seats_drawn"])
    rooms = []
    for r in m.ROOMS:
        if r["kind"] == "void":
            continue
        a = "service" if r["cat"] == "serv" or r["kind"] == "kitchen" or "store" in r["name"].lower() else "open" if r["pub"] else "booked" if r["x0"] >= m.EX0 and r["cat"] != "staff" else "staff"
        a = "way" if r["cat"] == "circ" and not r["pub"] else a
        rooms.append({"key": r["key"], "name": r["name"], "floor": r["fl"], "rect": [r["x0"], r["y0"], r["x1"], r["y1"]], "space": r["grp"] or r["key"], "access": a,
                      "users": [u for u, k in N6_USERS.items() if r["key"] in k], "people": people.get(N6_PEOPLE.get(r["key"]))})
    decks = [{"name": n, "floor": f, "rect": [x0, y0, x1, y1]} for f, L in ((1, m.DECKS), (0, m.GFSLAB)) for n, x0, y0, x1, y1 in L if f or n not in ("lab floor research", "lab floor education", "public floor")]
    doors = [{"name": "Public entrance", "at": [83.5, 0.0]}, {"name": "Conference and teaching", "at": [28.5, 0.0]}, {"name": "Laboratories", "at": [12.0, -13.5]}]
    out = {"what": "Rooms of the Research + Education Centre as rectangles on wall centre lines, m, from %s. access + users = Claude's reading, unchecked. people = capacities_v1.json (estimate), "
                   "conference hall = drawn seats." % os.path.basename(path), "building": "n6", "groups": list(N6_USERS), "floors": ["Ground floor", "First floor"], "rooms": rooms, "decks": decks, "doors": doors}
    p = os.path.join(DATA, "rooms_n6.json")
    json.dump(out, open(p, "w", encoding="utf-8"), indent=0, ensure_ascii=False)
    log("%s: %d rooms, %d decks" % (os.path.basename(p), len(rooms), len(decks)))


# ------------------------------------------------------------------ Begum, Nil: zones and floor slabs out of the render model
OURS = {"n6": {
    "name": "Research + Education Centre", "file": "Guideline_N6_v26.pln (3D export of 31 Dec 2026; the building is the same in v29)", "levels": [0.0, 3.5], "turn": 90,      # the viewer stands at the inner corner of the L
    # who uses a room, who may enter = Claude's reading of the zone names, 25 Dec 2026, not checked by Aras yet; "1.1 Entrance hall" = zone number + name
    "users": {"Visitors": ["Exhibition", "Cafe", "1.1 Entrance hall", "Info", "Info desk"], "Farmers": ["Farmer workshop", "Conference hall", "Stage", "Foyer + break lounge"],
              "Students": ["Library", "Library working area", "Classroom A", "Classroom B", "Teaching lab", "Prep room", "Study lounge"],
              "Researchers": ["Soil + water lab", "Plant + seed lab", "Instrument + balance room", "Wash-up + drying room", "Growth chambers + seed suite", "Sample receiving + prep", "Research office",
                              "Lead researchers' office", "Director", "Meeting room 1", "Meeting room 2", "Administration", "Office service + archive", "Staff lounge + recreation"]},
    "access": {"open": ["Exhibition", "Cafe", "1.1 Entrance hall", "Info", "Info desk"],
               "booked": ["Library", "Library working area", "Foyer + break lounge", "Farmer workshop", "Conference hall", "Stage", "Classroom A", "Classroom B", "Teaching lab", "Prep room", "Study lounge"],
               "staff": ["Soil + water lab", "Plant + seed lab", "Instrument + balance room", "Wash-up + drying room", "Growth chambers + seed suite", "Sample receiving + prep", "Research office",
                         "Lead researchers' office", "Director", "Meeting room 1", "Meeting room 2", "Administration", "Office service + archive", "Staff lounge + recreation"],
               "service": ["Exhibition store", "Workshop store", "Storage", "Store", "Chair store", "Backstage", "Technical + control room", "WC men", "WC women", "First aid", "Baby room", "Security",
                           "Janitor room", "Changing room men", "Changing room women", "Plant room", "Chemical store", "Riser + server room", "Waste store", "Staff kitchen"],
               "way": ["Corridor", "Side corridor", "Passage", "Stairs", "Stair core", "Entrance hall", "Entrance room"]},
    "words": {}, "skip": ["Active terrace", "Quiet work terrace"], "doors": [{"name": "Public entrance", "at": [51.0, 7.5]}, {"name": "Conference and teaching", "at": [63.0, 7.5]}, {"name": "Laboratories", "at": [93.0, -13.5]}]},
    "begum": {
    "name": "Community Production Center", "file": "Community_canopies_context_v16.pln (31 Dec 2026)", "levels": [0.0, 3.0],
    # who uses a room, who may enter = Claude's reading of the zone names, 23 Dec 2026, not checked by Begum yet
    "users": {"Craftspeople": ["educational kitchen", "carpet production", "carpet workshop", "parchment production", "parchment workshop"], "Residents": ["restaurant", "restaurant kitchen", "conference hall"],
              "Visitors": ["exhibition", "cafe", "lounge"]},
    "access": {"open": ["cafe", "restaurant", "exhibition", "lounge"],
               "booked": ["educational kitchen", "carpet production", "carpet workshop", "parchment production", "parchment workshop", "conference hall"], "service": ["restaurant kitchen", "storage", "wc"]},
    "words": {"booked": "Workshops, events", "legend": "Workshops, events"}, "skip": ["Atrium"], "less_mm": 6,
    "why": {"Craftspeople": "Work and teach in the open", "Residents": "Eat and meet together", "Visitors": "See the work, join in"},
    "doors": [{"name": "Restaurant", "at": [20.2, 14.4]}, {"name": "Exhibition", "at": [27.6, 27.5]}, {"name": "Foyer", "at": [67.7, 20.6]}, {"name": "Workshop", "at": [61.4, 12.4]}]},
    "hub": {
    "name": "Connection Hub", "why": {"Residents": "Meet and move", "Students": "Quiet, away from the noise", "Youth": "Their own corner upstairs", "Visitors": "Open right at the way in"},
        "file": "Hub_context_v13.pln (31 Dec 2026)", "levels": [0.0, 3.5],
    # who uses a room, who may enter = Claude's reading of the zone names, 23 Dec 2026, not checked by Nil yet
    "users": {"Residents": ["Multipurpose hall", "Dance / movement studio", "Yoga studio", "Small studio"],
              "Students": ["Reading room + library", "Quiet study room 1", "Quiet study room 2"],
              "Youth": ["Kids play room", "Youth + gaming lounge"],
              "Visitors": ["Exhibition hall", "Cafe + lounge", "Foyer + info", "Entry + info", "Terrace lobby + reading lounge"]},
    "access": {"open": ["Exhibition hall", "Cafe + lounge", "Foyer + info", "Entry + info", "Info", "Reading room + library", "Terrace lobby + reading lounge"],
               "booked": ["Multipurpose hall", "Dance / movement studio", "Yoga studio", "Small studio", "Kids play room", "Youth + gaming lounge", "Quiet study room 1",
                          "Quiet study room 2"],
               "service": ["Cafe kitchen", "Cafe store", "Hall store", "Storage", "WC men", "WC women", "Changing men", "Changing women"], "way": ["Stair + lift", "Core corridor", "Corridor", "Passage", "East landing"]},
    "words": {"booked": "Studios, events"}, "skip": [],
    "ramp": [42.2, -2.2, 88.7, 0.2, 0.0, 3.5], "ramp_users": [], "doors": [{"name": "Entrance between the blocks", "at": [44.5, 18.5]}, {"name": "Ramp", "at": [41.4, -1.0]}]}}


def rects(ring):
    """a right-angled outline cut into rectangles"""
    g = Polygon(ring).buffer(0)
    ys = sorted({round(y, 2) for _, y in ring})
    out = []
    for y0, y1 in zip(ys, ys[1:]):
        q = g.intersection(box(-1e4, y0, 1e4, y1))
        out += [list(a.bounds) for a in getattr(q, "geoms", [q]) if a.geom_type == "Polygon" and a.area > 0.01]
    return out


def model_rooms(path):
    import numpy as np
    import trimesh
    key = os.path.basename(path)[:-4]
    O = OURS[key]
    J = json.load(open(path[:-4] + ".rooms.json", encoding="utf-8"))
    rate = load("capacities_v1.json")
    row = {r["room"].split(",")[0].lower(): rate["rates"][str(r["row"])]["m2_per_person"] for r in rate["buildings"][key]["rooms"]}
    rooms = []
    for i, z in enumerate(J["rooms"]):
        n = z["long"]
        if n in O["skip"]:
            continue
        two = {n, "%s %s" % (z["name"], n)}
        a = [k for k, v in O["access"].items() if two & set(v)]
        if not a:
            log("FLAG no access named for " + n)
        m2 = row.get(n.lower())
        seats = rate["buildings"][key].get("seats_drawn", {}).get(n)
        for j, q in enumerate(rects(z["poly"])):
            rooms.append({"key": "%s_%d" % (z["name"], i), "name": n, "floor": 1 if z["z0"] > 1 else 0, "rect": [round(v, 2) for v in q], "space": "z%d" % i, "access": (a or ["way"])[0],
                          "users": [u for u, k in O["users"].items() if two & set(k)], "people": None if j else seats or (int(z["area"] / m2) if m2 else None)})
    F = {z: [] for z in O["levels"]}                                 # upper faces of the slabs at the floor levels
    for n, g in trimesh.load(path, process=False).geometry.items():
        if n.startswith(("BUILDINGELEMENTPROXY", "SLAB")):
            t = g.vertices[g.faces]
            up = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
            for q in t[(up[:, 1] > 0.98 * np.linalg.norm(up, axis=1)) & (np.linalg.norm(up, axis=1) > 1e-3)]:
                for z in F:
                    if abs(q[:, 1].mean() - z) < 0.03:
                        F[z].append(Polygon([(x, -y) for x, _, y in q]).buffer(0.01))
    decks = []
    for fl, z in enumerate(O["levels"]):
        g = unary_union(F[z]).buffer(0.2, join_style=2).buffer(-0.2, join_style=2).simplify(0.05)
        for q in getattr(g, "geoms", [g]):
            if q.area > 1:
                decks.append({"name": "floor slab", "floor": fl, "rings": [[[round(v, 2) for v in c] for c in e.coords] for e in [q.exterior] + list(q.interiors)]})
    out = {"what": "Rooms (zones cut into rectangles) and floor slabs of %s, m in the building's own axes, from %s. access + users = Claude's reading, unchecked. people = zone area / m2 per person, "
                   "rates in capacities_v1.json (estimate)." % (O["name"], O["file"]), "building": key, "groups": list(O["users"]), "floors": ["Ground floor", "First floor"], "words": O["words"],
           "rooms": rooms, "decks": decks, "doors": O.get("doors", [])}
    out.update({k: O[k] for k in ("ramp", "ramp_users", "why", "turn", "less_mm") if k in O})
    json.dump(out, open(os.path.join(DATA, "rooms_%s.json" % key), "w", encoding="utf-8"), indent=0, ensure_ascii=False)
    log("rooms_%s.json: %d zones, %d slabs" % (key, len(J["rooms"]), len(decks)))


# ------------------------------------------------------------------ one page
class Page:
    def __init__(self, w, h):
        self.w, self.h, self.doc = w, h, fitz.open()
        self.pg = self.doc.new_page(width=w * MM, height=h * MM)

    def poly(self, pts, f=None, c=None, mm=0.1, close=True, holes=()):
        s = self.pg.new_shape()
        for q in [pts] + list(holes):
            s.draw_polyline([(x * MM, y * MM) for x, y in q])
        s.finish(fill=f, color=c, width=mm * MM, closePath=close, lineJoin=1, lineCap=1, even_odd=bool(holes))
        s.commit()

    def dash(self, a, b, c, mm):
        self.pg.draw_line((a[0] * MM, a[1] * MM), (b[0] * MM, b[1] * MM), color=c, width=mm * MM, dashes="[%.2f %.2f] 0" % (1.2 * MM, 0.9 * MM))

    def dot(self, x, y, r, f):
        self.pg.draw_circle((x * MM, y * MM), r * MM, color=None, fill=f)

    def width(self, s, key, bold=False):
        return fitz.Font(fontfile=FONT[bold]).text_length(s, T[key] / CAP)

    def text(self, x, y, s, key="drawing_label", c=INK, bold=False, al="l"):
        x -= {"l": 0, "c": 0.5, "r": 1}[al] * self.width(s, key, bold)
        if x < -0.05 or x + self.width(s, key, bold) > self.w + 0.05:
            log('FLAG text leaves the box: "%s"' % s)
        self.pg.insert_text((x * MM, y * MM), s, fontsize=T[key] / CAP * MM, fontname="FB" if bold else "FR", fontfile=FONT[bold], color=c)

    def save(self, fp):
        self.doc.save(fp, garbage=4, deflate=True)
        self.pg.get_pixmap(dpi=200).save(fp[:-4] + ".png")
        log("%s: %.2f x %.0f mm" % (os.path.basename(fp), self.w, self.h))


# ------------------------------------------------------------------ the view: corner to the viewer, who stands at +x, -y (the public end)
S, C, U = math.sin(math.radians(45)), math.sin(math.radians(35.264)), math.cos(math.radians(35.264))
flat = lambda x, y, z=0.0: ((x + y) * S, -((y - x) * S * C + z * U))


class View:
    def __init__(self, page, D, k, x, y, step):
        """k mm per m; x, y = place of the model origin on the page; step = m from one floor to the next on the page (right, up)"""
        self.p, self.D, self.k, self.o, self.step, self.fl = page, D, k, (x, y), step, 0

    def at(self, x, y, z=0.0):
        a, b = flat(x, y, z)
        return self.o[0] + (a + self.fl * self.step[0]) * self.k, self.o[1] + (b - self.fl * self.step[1]) * self.k

    def slab(self, rings, z0, z1, f, c, mm):
        """a flat plate of any outline: the edges that face the viewer, then the top with its holes"""
        q = list(Polygon(rings[0]).exterior.coords)
        q = q if Polygon(q).exterior.is_ccw else q[::-1]
        for a, b in zip(q, q[1:]):
            n = (b[1] - a[1], a[0] - b[0])                           # outward
            t = math.hypot(*n)
            if t and (n[0] - n[1]) / t > 0.01:
                g = tuple(v * (0.86 if n[0] > -n[1] else 0.72) for v in f)
                self.p.poly([self.at(*a, z0), self.at(*b, z0), self.at(*b, z1), self.at(*a, z1)], g, g, 0.05)
        self.p.poly([self.at(*v, z1) for v in rings[0]], f, c, mm, holes=[[self.at(*v, z1) for v in h] for h in rings[1:]])

    def block(self, r, z0, z1, f, c, mm, free):
        """one box, its three visible faces; free = the edges of the plan that get a line"""
        x0, y0, x1, y1 = r
        dark = lambda t: tuple(v * t for v in f)
        if z1 - z0 > 0.01:
            for a, b, t in (((x1, y0), (x1, y1), 0.86), ((x0, y0), (x1, y0), 0.72)):
                self.p.poly([self.at(*a, z0), self.at(*b, z0), self.at(*b, z1), self.at(*a, z1)], dark(t), dark(t), 0.05)
        self.p.poly([self.at(x0, y0, z1), self.at(x1, y0, z1), self.at(x1, y1, z1), self.at(x0, y1, z1)], f, f, 0.12)
        for g in free:
            self.p.poly([self.at(*q, z1) for q in g], None, c, mm, close=False)

    def guides(self, c, mm):
        """dashed lines from the corners of the upper floor down to the slab they stand over; the floor above is drawn over them"""
        for x, y in self.D["corners"]:
            self.fl = 1
            a = self.at(x, y, -0.3)
            self.fl = 0
            self.p.dash(a, self.at(x, y, ROOM_H), c, mm)
        if "ramp" in self.D:                                         # the ramp ends where the floor above starts
            x0, y0, x1, y1, z0, z1 = self.D["ramp"]
            for y in (y0, y1):
                self.fl = 1
                a = self.at(x1, y, -0.3)
                self.fl = 0
                self.p.dash(a, self.at(x1, y, z1), c, mm)

    def ramp(self, f, c, mm):
        x0, y0, x1, y1, z0, z1 = self.D["ramp"]
        g = tuple(v * 0.72 for v in f)
        self.p.poly([self.at(x0, y0, z0), self.at(x1, y0, z1), self.at(x1, y0, z1 - 0.35), self.at(x0, y0, z0 - 0.1)], g, g, 0.05)
        self.p.poly([self.at(x0, y0, z0), self.at(x1, y0, z1), self.at(x1, y1, z1), self.at(x0, y1, z0)], f, c, mm)

    def floors(self, colour, lined, mm=0.1, decks=True, guides=None):
        """every room of both floors, back to front; colour(room) -> fill, lined = colour of the lines"""
        for fl in range(len(self.D["floors"])):
            if fl and guides:
                self.guides(*guides)
            self.fl, z = fl, 0.0
            for d in self.D["decks"]:
                if d["floor"] == fl:
                    if "rings" in d:
                        self.slab(d["rings"], z - 0.3, z, fill("paving") if decks else fill("room_circ"), lined, mm)
                    elif decks:
                        self.block(d["rect"], z - 0.3, z, fill("paving"), lined, mm, [[(d["rect"][i], d["rect"][j]) for i, j in ((0, 1), (2, 1), (2, 3), (0, 3), (0, 1))]])
            R = [r for r in self.D["rooms"] if r["floor"] == fl]
            whole = {}
            for r in R:
                whole.setdefault(r["space"], []).append(box(*r["rect"]))
            edge = {s: unary_union(g).buffer(0.01, join_style=2).boundary for s, g in whole.items()}
            todo = list(R)
            if "ramp" in self.D and not fl:
                todo.append({"rect": self.D["ramp"][:4], "ramp": 1})
            behind = lambda a, b: a["rect"][2] <= b["rect"][0] + 1e-6 or a["rect"][1] >= b["rect"][3] - 1e-6      # a stands behind b
            while todo:
                n = next((a for a in todo if not any(b is not a and behind(b, a) and not behind(a, b) for b in todo)), todo[0])
                todo.remove(n)
                if "ramp" in n:
                    self.ramp(colour({"access": "open", "users": self.D["ramp_users"]}), lined, mm)
                    continue
                x0, y0, x1, y1 = n["rect"]
                g = LineString([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]).intersection(edge[n["space"]].buffer(0.05))
                g = linemerge(g) if isinstance(g, MultiLineString) else g
                self.block(n["rect"], z, z + ROOM_H, colour(n), lined, mm, [list(q.coords) for q in getattr(g, "geoms", [g]) if q.length > 0.2])

    def size(self):
        """page mm left, top, right, bottom of the whole drawing"""
        P = []
        for q in self.D["rooms"] + self.D["decks"]:
            self.fl = q["floor"]
            P += [self.at(x, y, z) for x, y in (q["rings"][0] if "rings" in q else [(x, y) for x in q["rect"][::2] for y in q["rect"][1::2]]) for z in (0, ROOM_H)]
        if "ramp" in self.D:
            self.fl = 0
            P.append(self.at(self.D["ramp"][0], self.D["ramp"][1]))
        return min(p[0] for p in P), min(p[1] for p in P), max(p[0] for p in P), max(p[1] for p in P)


def fit(page, D, x, y, w, h, step):
    """a view as large as it fits into the box, middle at the top"""
    a, b, c, d = View(page, D, 1.0, 0, 0, step).size()
    k = min(w / (c - a), h / (d - b))
    return View(page, D, k, x + (w - k * (c - a)) / 2 - k * a, y - k * b, step)


def people(D, u):
    return sum(r["people"] or 0 for r in D["rooms"] if u in r["users"])


def lift(D):
    """m on the page the first floor has to go up to leave the whole ground floor free; also notes the three corners the viewer sees"""
    seen = lambda fl: unary_union([MultiPoint([flat(x, y, z) for x in (a, c) for y in (b, d) for z in (0, ROOM_H)]).convex_hull
                                   for r in D["rooms"] if r["floor"] == fl for a, b, c, d in [r["rect"]]])
    low, top, n = seen(0), seen(1), 0.0
    while affinity.translate(top, 0, -n).distance(low) < 2.0:
        n += 0.5
    Q = [q for r in D["rooms"] if r["floor"] == 1 for a, b, c, d in [r["rect"]] for q in ((a, b), (c, b), (c, d), (a, d))]
    D["corners"] = [min(Q, key=lambda q: q[0] + q[1]), max(Q, key=lambda q: q[0] - q[1]), max(Q, key=lambda q: q[0] + q[1])]
    return n


def users_exploded(D, out, w, h):
    """one small exploded building per user group, all in one row"""
    n, gap = len(D["groups"]), 5.0
    p, cw, up = Page(w, h), (w - (n - 1) * gap) / n, lift(D)
    for i, u in enumerate(D["groups"]):
        x = i * (cw + gap)
        why = D.get("why", {}).get(u)                              # one short line: why these rooms lie where they lie
        v = fit(p, D, x, 0, cw, h - (19 if why else 13), (0, up))
        v.floors(lambda r: fill("marker") if u in r["users"] else fill("room_circ"), line("contour"), guides=(GREY, 0.12))
        y = min(h - (6.4 if why else 0.8), v.size()[3] + 14)
        p.text(x + cw / 2, y - 5.2, u, "caption", bold=True, al="c")
        if why:
            p.text(x + cw / 2, y + 5.6, why, "drawing_label", al="c")
        p.text(x + cw / 2, y, "up to %d people" % people(D, u), "drawing_label", GREY, al="c")
        log("%s: %d, %.2f mm per m" % (u, people(D, u), v.k))
    p.save(os.path.join(out, "users.pdf"))


def users(D, out, w, h):
    n = len(D["groups"])
    p, gap = Page(w, h), 2.0 if w > h and n > 3 else 4.0             # four in a row: the words need the width
    col = n if w > h else 2
    cw, ch = (w - (col - 1) * gap) / col, (h + gap) / math.ceil(n / col) - gap
    for i, u in enumerate(D["groups"]):
        x, y = (i % col) * (cw + gap), (i // col) * (ch + gap)
        v = fit(p, D, x, y, cw, ch - 12, (0, 40 * U))
        v.floors(lambda r: fill("marker") if u in r["users"] else fill("room_circ"), line("contour"), decks=False)
        yt = y + ch - 0.8 if gap == 4 else min(y + ch - 0.8, v.size()[3] + 14)
        p.text(x, yt - 5.2, u, "caption", bold=True)
        p.text(x, yt, "up to %d people" % people(D, u), "drawing_label", GREY)
        log("%s: %s = %d" % (u, " + ".join("%s %d" % (r["name"], r["people"]) for r in D["rooms"] if u in r["users"] and r["people"]), people(D, u)))
    p.save(os.path.join(out, "users.pdf"))


ACCESS = [("open", "Open to all", "route"), ("booked", "Teaching, events", "room_public"), ("staff", "Staff only", "room_lab"), ("service", "Service", "room_service"), ("way", "Halls, stairs", "room_circ")]


def access(D, out, w, h, name):
    p, step, wide = Page(w, h), 6.2, w > h
    pens = {a: k for a, _, k in ACCESS}
    key = ([("", "Entrance", None)] if D["doors"] else []) + [(a, D.get("words", {}).get(a, s), k) for a, s, k in ACCESS if any(r["access"] == a for r in D["rooms"])]
    col = 3 if wide else 2
    foot = step * math.ceil(len(key) / col)
    P = [flat(x, y) for q in D["rooms"] for x in q["rect"][::2] for y in q["rect"][1::2]]
    apart = max(a for a, _ in P) - min(a for a, _ in P)
    top = T["drawing_label"] + 2 if wide else 0                       # wide box: floors side by side with their names above
    v = fit(p, D, 0, top, w, h - top - foot - 4, (apart + 6, 0) if wide else (0, 46 * U))
    v.floors(lambda r: fill(pens[r["access"]]), GREY)
    v.fl = 0
    for d in D["doors"]:
        x, y = v.at(*d["at"], 0.0)
        p.dot(x, y + 1.2, 1.3, INK)
    a, b, c, d = v.size()
    if wide:
        for i, s in enumerate(D["floors"]):
            p.text(a + i * (apart + 6) * v.k, T["drawing_label"], s, bold=True)
    else:
        t = bool(D.get("turn"))                                      # the two free corners of the picture
        p.text(0 if t else w, b + T["drawing_label"], D["floors"][1], bold=True, al="l" if t else "r")
        p.text(w if t else 0, d, D["floors"][0], bold=True, al="r" if t else "l")
    for i, (a, s, k) in enumerate(key):
        x, y = (i % col) * w * (0.52 if col == 2 else 0.34), h - foot + (i // col) * step + step - 1.5
        if k:
            p.poly([(x, y - 3.4), (x + 4.4, y - 3.4), (x + 4.4, y), (x, y)], fill(k), GREY)
        else:
            p.dot(x + 2.2, y - 1.7, 1.3, INK)
        p.text(x + 6, y, s)
    p.save(os.path.join(out, name + ".pdf"))


def exploded(D, out, w, h, name):
    """access in one picture: the first floor lifted straight up until it leaves the whole ground floor free"""
    p, step, up = Page(w, h), 6.2, lift(D)
    pens = {a: k for a, _, k in ACCESS}
    v = fit(p, D, 0, 0, w, h - D.get("less_mm", 0), (0, up))         # less_mm = drawn a little smaller, so the floor names fit at the left
    v.o = (v.o[0] + w - 0.2 - v.size()[2], v.o[1])                    # to the right: the key stands at the left
    v.floors(lambda r: fill(pens[r["access"]]), GREY, guides=(INK, 0.15))
    log("%s: first floor lifted by %.1f m, %.2f mm per m" % (name, up, v.k))
    v.fl = 0
    for d in D["doors"]:
        x, y = v.at(*d["at"], 0.0)
        p.dot(x, y, 1.6, INK)
    v.fl = 1
    x, y = v.at(*D["corners"][0])
    p.text(x - 3, y - 6, D["floors"][1], bold=True, al="r")
    key = ([("Entrance", None)] if D["doors"] else []) + [(D.get("words", {}).get(a, s), k) for a, s, k in ACCESS if any(r["access"] == a for r in D["rooms"])]
    v.fl = 0
    x, y = v.at(*D["ramp"][:2]) if D.get("ramp") else v.at(*D["corners"][0])      # clear of a ramp that starts at the left
    p.text(x - 3, y - (4 if D.get("ramp") else 1), D["floors"][0], bold=True, al="r")
    for i, (s, k) in enumerate(key):
        y = h - step * (len(key) - 1 - i) - 0.8
        if k:
            p.poly([(0, y - 3.4), (4.4, y - 3.4), (4.4, y), (0, y)], fill(k), GREY)
        else:
            p.dot(2.2, y - 1.7, 1.6, INK)
        p.text(6, y, s)
    p.save(os.path.join(out, name + ".pdf"))


def legend(D, out, w, h):
    """key of the 1:200 drawings: the pens they are printed in"""
    p = Page(w, h)
    for i, (k, s) in enumerate((("room_public", "Open to all"), ("room_lab", D.get("words", {}).get("legend", "Labs, teaching, staff")), ("room_service", "Service"), ("room_circ", "Halls, stairs"), ("cut", "Cut"), ("timber", "Timber"), ("glass", "Glass"))):
        y = 2 + i * 8.5
        p.poly([(0, y), (9, y), (9, y + 5), (0, y + 5)], fill(k), GREY)
        p.text(12, y + 4.3, s)
    p.save(os.path.join(out, "legend.pdf"))


def main():
    log("bergama_room_diagrams_v1")
    if arg("--n6"):
        n6_rooms(arg("--n6"))
    elif arg("--model"):
        model_rooms(arg("--model"))
    else:
        D, out = load(arg("--rooms", "rooms_n6.json")), os.path.abspath(arg("--out", "room_diagrams"))
        if D.get("turn") == 90:                                      # the whole building turned counter-clockwise: seen from -x, -y
            for r in D["rooms"]:
                x0, y0, x1, y1 = r["rect"]
                r["rect"] = [-y1, x0, -y0, x1]
            for r in D["decks"]:
                r["rings"] = [[[-y, x] for x, y in q] for q in r["rings"]]
            for r in D["doors"]:
                r["at"] = [-r["at"][1], r["at"][0]]
        os.makedirs(out, exist_ok=True)
        w, h = [float(v) for v in arg("--box", "88.25x105").split("x")]
        if "--exploded" in sys.argv:
            exploded(D, out, w, h, arg("--access-name", "public_lab"))
            users_exploded(D, out, *[float(v) for v in arg("--users-box", "300x76").split("x")])
        else:
            users(D, out, w, h)
            access(D, out, w, h, arg("--access-name", "public_lab"))
        legend(D, out, 95.0, 66.0)
    log("RESULT ok" if not FLAGS else "RESULT %d flags" % len(FLAGS))


if __name__ == "__main__":
    main()
