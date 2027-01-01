# -*- coding: utf-8 -*-
"""Bergama: pictures of the three buildings rendered with Octane at the cameras of the brief.  v1, 26 Dec 2026
Needs   house.json and pictures of bergama_house_bake_v1.py; OctaneServer open and signed in; Blender 5.2.2 with the add-on 31.12
Run     blender.exe --background --python bergama_octane_house_v1.py -- <view> build|test|final        test = 1600 px wide
Writes  output/bergama_octane/house/<view>_<mode>_<group>.npy (raw light of each lamp group on its own, white), .txt, .blend; bergama_house_tone_v1.py makes the picture
Works when the .txt has no FLAG line.
Coordinates: metres of the building model (Archicad file minus OFFSET). Lamps, colours and added things are drawing choices; nothing of the Archicad file changes."""
import bpy, json, math, os, random, re, sys
import numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bergama_octane_raw as R
ROOT = (os.environ.get("BGA_ASSETS") or os.path.join(os.path.expanduser("~"), "Downloads", "Bergama", "Assets"))
UEC, IFC = os.path.join(ROOT, "cached", "bergama_ue5"), os.path.join(ROOT, "cached", "bergama_ue5", "ifc")
OUT = os.path.join(ROOT, "output", "bergama_octane", "house")
H = json.load(open(os.path.join(ROOT, "cached", "bergama_octane", "house", "house.json"), encoding="utf-8"))
VIEW, MODE = (sys.argv[sys.argv.index("--") + 1:] + ["test"])[:2]
LOG = []

VIEWS = {
    "begum_hall": {"model": "begum_glass", "offset": (54, -77), "site": "begum_river7", "cam": (60.80, -67.40, 1.75, 84.00, -68.00), "lens": 20, "shift": 0.0519, "px": (2277, 1181),
                   "people": "I1", "life": "begum", "hall": "G07", "sky": ("qwantani_dusk_2_puresky_4k.hdr", 0.0), "seen": ("scythian_tombs_puresky", (0.58, 0.82, 1.30), 22.0),      # seen: evening photo, tint and turn (bright side, degrees right of the view) of the Unreal picture la1_58
                   "near": 32.0, "trees": 110.0,
                   "inside": {"plaster": "plaster_in", "paint": "paint_in", "floor_stone": "floor_in", "timber": "oak"}},
    "hub_hall": {"model": "hub", "offset": (14, 1), "site": "hub_river7", "cam": (90.10, 25.20, 1.55, 102.50, 15.60), "lens": 23, "shift": -0.0529, "px": (2277, 1205),
                 "people": "I6n", "out": ("rb_walk_f02",), "life": "", "hall": "E09", "sky": ("kloofendal_calm2_puresky_4k.hdr", 0.0), "near": 26.0, "sun": (64.0, 12.0), "clear_sun": 20.0, "trees": 130.0,
                 "rules": [("CEILING", "concrete", "ceiling_boards")],
                 "swap": {"rb_chair_m03": "rb_chair_m04", "rb_chair_f01": "rb_chair_f03"}, "fill": 1.0, "seen": ("kloofendal_48d_partly_cloudy_puresky", (0.90, 1.05, 1.0), None),      # swap: two hooded sweaters replaced
                 "inside": {"plaster": "plaster_in", "paint": "paint_in", "floor_stone": "floor_in", "timber": "oak"}},
    # outside views: low sun of 15 November, 13 degrees high, as in the Unreal tests; eye = height above the ground below the camera
    "hub_title": {"model": "hub", "offset": (14, 1), "site": "hub_rb7", "cam": (32.00, -24.00, None, 64.40, 14.10), "eye": 1.60, "lens": 28, "shift": 0.1442, "px": (4095, 1969),
                  "people": "T1f", "out": ("rb_stand_f01", "rb_stand_m01"), "life": "", "hall": None, "sky": ("kloofendal_calm2_puresky_4k.hdr", 0.0), "near": 75.0, "sun": (183.0, 13.0), "trees": 260.0, "seen": ("kloofendal_48d_partly_cloudy_puresky", (0.90, 1.05, 1.0), None), "add": [("rb_walk_f01", 25.3, -14.1, 70, "walking to the stairs"), ("rb_child_walk_f01", 26.2, -14.6, 70, "walking beside her"),
                          ("rb_stand_m02", 20.9, -13.1, 335, "talking at the tables"), ("rb_stand_f03", 21.7, -13.4, 155, "talking at the tables")],      # the park people of the list stand beside this view
                  "grass": 45.0},
    "begum_title": {"model": "begum_glass", "offset": (54, -77), "site": "begum_rb7", "cam": (121.00, -148.00, None, 108.40, -99.20), "eye": 1.60, "lens": 31, "shift": -0.0240, "px": (4095, 1969),
                    "people": "T2f", "life": "begum", "hall": None, "sky": ("kloofendal_calm2_puresky_4k.hdr", 0.0), "near": 130.0, "sun": (194.5, 13.0), "trees": 260.0, "seen": ("kloofendal_48d_partly_cloudy_puresky", (0.90, 1.05, 1.0), None), "grass": 45.0},
    "n6_cafe": {"model": "n6v122", "offset": (7, -30), "cam": (29.60, 12.40, 5.10, 16.00, 5.50), "lens": 20, "shift": -0.0094, "px": (2277, 1070),
                "people": "I8", "life": "", "hall": "1.4", "sky": ("kloofendal_calm2_puresky_4k.hdr", 0.0), "near": 26.0, "sun": (183.0, 13.0), "own_trees": "cafe",
                "swap": {"rb_walk_m02": "rb_walk_m01"}, "grass": 70.0, "seen": ("kloofendal_48d_partly_cloudy_puresky", (0.90, 1.05, 1.0), None),
                "inside": {"plaster": "plaster_in", "paint": "paint_in", "floor_stone": "floor_in", "timber": "oak", "soffit": "soffit_in"}},
    "n6_title": {"model": "n6v122", "offset": (7, -30), "site": "n6_rb7", "eye": 1.60, "cam": (59.35, -106.00, None, 68.50, 0.00), "lens": 28, "shift": 0.0518, "px": (4095, 1247),
                 "people": "C9", "add": [("rb_walk_m01", 48.0, -13.0, 0, "walking on the quay"), ("rb_walk_f01", 80.0, -12.0, 180, "walking on the quay"), ("rb_child_walk_f01", 80.8, -12.5, 180, "walking beside her"),
                         ("rb_stand_m01", 30.0, -12.0, 340, "talking on the quay"), ("rb_stand_f03", 30.9, -12.4, 160, "talking on the quay")],      # the river is now where the people of the list stood
                 "life": "", "hall": None, "sky": ("kloofendal_calm2_puresky_4k.hdr", 0.0), "near": 190.0, "sun": (183.0, 13.0), "trees": 260.0, "seen": ("kloofendal_48d_partly_cloudy_puresky", (0.90, 1.05, 1.0), None), "grass": 45.0},
}
V = VIEWS[VIEW]
SPP = {"test": 160, "final": 900}.get(MODE, 16)
W, HT = (1600, round(1600 * V["px"][1] / V["px"][0])) if MODE != "final" else V["px"]


def log(x):
    LOG.append(x)
    print("BGA " + x)


def borrow(name, end="\ntry:\n    main()", args=("test",)):
    """functions of an older script without running it"""
    t = open(os.path.join(HERE, name), encoding="utf-8").read()
    g = {"__name__": "borrowed", "__file__": os.path.join(HERE, name)}
    keep, sys.argv = sys.argv, sys.argv[:1] + ["--", *args]
    try:
        exec(compile(t[:t.index(end)], name, "exec"), g)
    finally:
        sys.argv = keep
    g["log"] = log
    return g


C1, O1 = borrow("bergama_blender_corner_v1.py"), borrow("bergama_octane_corner_v1.py")
MATS, SOCK = {}, {}                                         # role -> material; lamp group -> [(power socket, value)]
srgb_lin = lambda h: tuple((q / 12.92 if q <= 0.04045 else ((q + 0.055) / 1.055) ** 2.4) for q in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)))


# ---- surfaces
def new(name, kind="OctaneUniversalMaterial"):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    u, o = nt.nodes.new(kind), nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(u.outputs["Material out"], o.inputs["Surface"])
    return m, nt, u


def pane(name, tint):
    m, nt, u = new(name, "OctaneSpecularMaterial")
    u.inputs["Index of refraction"].default_value, u.inputs["Roughness"].default_value, u.inputs["Fake shadows"].default_value = 1.5, 0.0, True
    u.inputs["Transmission"].default_value = tint
    if "Thin wall" in u.inputs:                              # no bending, so the sky does not collect in the edges of a pane
        u.inputs["Thin wall"].default_value = True
    else:
        log("FLAG glass without the thin wall switch")
    return m


def glow(name, group, level):
    """glowing surface; level = share within its lamp group"""
    m, nt, u = new(name, "OctaneDiffuseMaterial")
    e = nt.nodes.new("OctaneTextureEmission")
    e.inputs["Texture"].default_value, e.inputs["Surface brightness"].default_value = (1.0, 1.0, 1.0), True
    u.inputs["Diffuse"].default_value = (0.75, 0.75, 0.75)
    nt.links.new(e.outputs["Emission out"], u.inputs["Emission"])
    SOCK.setdefault(group, []).append((e.inputs["Power"], level))
    return m


def surf(role):
    role = V.get("inside", {}).get(role, role) if INSIDE[0] else role
    if role in MATS:
        return MATS[role]
    if role.startswith("glass"):
        MATS[role] = pane(role, (0.93, 0.96, 0.95))
        return MATS[role]
    if role == "water":
        m, nt, u = new("water")                             # river water V6: its colour and the waves of block j (24 x 24 m, repeated)
        u.inputs["Albedo"].default_value, u.inputs["Roughness"].default_value, u.inputs["Dielectric IOR"].default_value = srgb_lin("334546"), 0.02, 1.333
        nt.links.new(O1["image_node"](nt, os.path.join(ROOT, "output", "bergama_octane", "water", "j_road_wall_V6_normal.exr"), True).outputs["Texture out"], u.inputs["Normal"])
        MATS[role] = m
        return m
    m, nt, u = new(role)
    u.inputs["BSDF model"].default_value = "GGX (energy preserving)"
    row, s = H["mat"][role], H["scans"].get(role)
    if s:
        O1_ = O1["image_node"]
        nt.links.new(O1_(nt, s["col"], False).outputs["Texture out"], u.inputs["Albedo"])
        nt.links.new(O1_(nt, s["rough"], True, "OctaneGreyscaleImage").outputs["Texture out"], u.inputs["Roughness"])
        nt.links.new(O1_(nt, s["nor"], True).outputs["Texture out"], u.inputs["Normal"])
    else:
        u.inputs["Albedo"].default_value, u.inputs["Roughness"].default_value, u.inputs["Metallic"].default_value = srgb_lin(row[1]), max(row[4], 0.04), row[7]
        if not row[7]:
            u.inputs["Specular"].default_value = 0.6
    if role == "lawn":                                      # a far lawn turned white: the smooth ground mirrored the low sun, real grass does not
        u.inputs["Specular"].default_value = 0.05
    MATS[role] = m
    return m


INSIDE = [True]


# ---- meshes
def raw_mesh(me):
    n, k = len(me.loops), len(me.polygons)
    co, vi, nz, tot = np.empty(len(me.vertices) * 3, np.float32), np.empty(n, np.int32), np.empty(k * 3, np.float32), np.empty(k, np.int32)
    me.vertices.foreach_get("co", co); me.loops.foreach_get("vertex_index", vi); me.polygons.foreach_get("normal", nz); me.polygons.foreach_get("loop_total", tot)
    return co.reshape(-1, 3), vi, nz.reshape(-1, 3), tot


def pieces(co, vi, tot):
    """number of the connected piece of every polygon (faces meet where their corner points lie at the same place)"""
    _, at = np.unique(np.round(co * 2000).astype(np.int64), axis=0, return_inverse=True)
    at = at.ravel()
    p = np.repeat(np.arange(len(tot)), tot)
    lab, pt = np.arange(len(tot)), at[vi]
    while True:
        low = np.full(at.max() + 1, len(tot), np.int64)
        np.minimum.at(low, pt, lab[p])
        nw = lab.copy()
        np.minimum.at(nw, p, low[pt])
        nw = nw[nw]                                         # shortcut: number of the number
        if (nw == lab).all():
            return lab
        lab = nw


def lay(me, tile, grain=None, deg=0.0):
    """picture places from the place in the room.  grain: None = upright, 0 / 1 / 2 = along x / y / z, "piece" = along the longest side of every piece; deg turns the room before"""
    co, vi, nz, tot = raw_mesh(me)
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    T = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]], np.float32)      # turned coordinates = co @ T
    q, ax = (co @ T)[vi], np.abs(nz @ T).argmax(1)
    if grain == "piece":
        lab, p = pieces(co, vi, tot), np.repeat(np.arange(len(tot)), tot)
        lo, hi = np.full((len(tot), 3), 1e9, np.float32), np.full((len(tot), 3), -1e9, np.float32)
        for i in range(3):
            np.minimum.at(lo[:, i], lab[p], q[:, i]); np.maximum.at(hi[:, i], lab[p], q[:, i])
        e = hi - lo
        L = np.where((e[:, 2] > 2.2) & (e[:, :2].max(1) > 2.0), 2, e.argmax(1))[lab]      # whole timber walls: upright grain
    else:
        L = np.full(len(tot), 2 if grain is None else grain)
    v = np.where(ax != L, L, np.where(ax == 2, 1, 2))
    u = 3 - ax - v
    ax, u, v, r = (np.repeat(w, tot) for w in (ax, u, v, np.arange(len(tot))))
    i = np.arange(len(vi))
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    me.uv_layers.new(name="lay").data.foreach_set("uv", (np.stack([q[i, u], q[i, v]], 1) / tile).astype(np.float32).ravel())


GRAINED = ("oak", "timber", "timber_dark", "soffit", "soffit_in", "deck", "floor_wood")


def dress(o, role, grain="", deg=0.0, own_uv=False):
    me = o.data
    me.transform(o.matrix_world); o.matrix_world = Matrix()
    m = surf(role)
    me.materials.clear(); me.materials.append(m)
    me.polygons.foreach_set("material_index", np.zeros(len(me.polygons), np.int32))
    s = {"tile": 24.0} if role == "water" else H["scans"].get(m.name.split(".")[0])
    if s and not own_uv:
        lay(me, s["tile"], (0 if role in ("soffit", "soffit_in") and V["model"].startswith("n6") else "piece" if m.name in GRAINED else None) if grain == "" else grain, deg)


def rule(rows, cls, sl, how):
    return next((r for cp, sp, r in rows if how(cp, cls) and re.search(sp, sl)), None)


def building():
    used, hid, n = {}, 0, 0
    for o in C1["load"](os.path.join(IFC, V["model"] + ".glb")):
        name = o.name
        cls, _, sf = name.partition("__")
        sl = sf.lower().replace("_", " ")
        if cls == "SITE" and V.get("site"):                 # the paved strip of the building file: the real site stands there
            bpy.data.objects.remove(o); hid += 1
            continue
        lib = cls[5:].replace("-", " ").lower() if cls.startswith("FURN") else ""
        cls = "OBJECT" if lib else cls
        if lib and any(re.search(p, lib) for p, _a in H["STAND_INS"]):
            bpy.data.objects.remove(o); hid += 1
            continue
        if cls == "RAILING":
            role = "green_edge" if "edge green" in sl else "timber" if re.search("timber|wood", sl) else "steel" if "stainless" in sl else "glass"
        elif cls == "OBJECT-IndoorBench":
            role = "bench_fabric" if "fabric" in sl else "timber"
        else:
            role = rule(H["RULES"], cls, sl, lambda p, c: re.match(p + "$", c))
        role = rule(V.get("rules", []), cls, sl, re.search) or role
        if role is None:
            log("FLAG no surface for %s: plaster" % name)
            role = "plaster"
        dress(o, role)
        used.setdefault(role, []).append(name)
        n += len(o.data.polygons)
    log("building %s: %d faces, %d parts left out (own paving, pieces with a better model)" % (V["model"], n, hid))
    for r, q in sorted(used.items()):
        log("  %s <- %s" % (r, ", ".join(q)[:230]))
    if V["model"] == "begum_glass":                         # hall furniture with rounded edges, sorted by its grain
        for q in json.load(open(os.path.join(UEC, "study", "hall_oak.json"))):
            for o in C1["load"](os.path.join(UEC, "study", q["name"] + ".glb")):
                o.name = q["name"]
                dress(o, "timber", *((2, 45.0) if q["angle"] is None else (0, -float(q["angle"]))))
        for o in C1["load"](os.path.join(UEC, "study", "hall_wall_relief.glb")):
            o.name = "hall_wall_relief"
            dress(o, "plaster", own_uv=True)


SITE_MORE = [                                               # materials of the site export rebuild5
    (".*", "marking white", "paint"), ("RAILING", "timber|wood", "timber"), ("RAILING", "stainless|metal", "rail_metal"), ("RAILING", "glass", "glass"),
    (".*", "river bed concrete", "bed_concrete"), (".*", "stonework - 02|rubble", "bank_stone"), (".*", "bridge roadway", "bridge_road"), (".*", "play rubber", "court"),
    ("Riverwater", "water", "water"), ("Riverwater", "timber", "deck"), ("Proposal|Terrain|Riverwater", "cycle path", "cycle"), ("Proposal|Riverwater", "road surface", "asphalt"),
    ("Objects", "heritage roof", "rooftile"), ("Objects", "heritage metal", "metal"), ("Objects", "heritage dark opening", "dark"), ("Objects", "heritage timber", "timber"),
    ("Objects", "heritage (render|plaster)", "plaster"), ("Objects", "heritage brick", "neighbour"), ("Objects", "heritage", "bridge"), ("Objects", "granite", "rock"), ("Objects", "market umbrella", "canvas"),
    ("Objects", "wood", "timber"), ("Objects", "glossy white", "gloss_white"), ("Objects", "paint - (anthracite|ivory black)", "dark"), ("Objects", "metal", "metal")]


def thin_edges(me):
    """slot 1 for the narrow faces round a sheet of glass (long and under 5 cm high)"""
    k = []
    for p in me.polygons:
        q = [me.vertices[i].co for i in p.vertices]
        a = max((q[i] - q[i - 1]).length for i in range(len(q)))
        k.append(1 if a > 0 and p.area / a < 0.05 and a > 0.2 else 0)
    me.polygons.foreach_set("material_index", k)
    log("canopy glass: %d faces, %d of them narrow edges" % (len(k), sum(k)))


def site():
    INSIDE[0], n, miss, gone = False, 0, [], 0
    f = os.path.join(IFC, V["site"] + "_site_bed.glb")
    for o in C1["load"](f if os.path.isfile(f) else os.path.join(IFC, V["site"] + "_site_clean.glb")):      # site rebuild5: the bed has its own material, nothing to split
        cls, _, sf = o.name.partition("__")
        sl, last = sf.lower().replace("_", " "), "OBJECT" if "OBJECT" in cls or "FURN" in cls else cls.split("-")[-1]
        if "BGA flower" in sf:                               # summer flowers of the file: the evergreen ones stand as shrubs of greenery()
            gone += 1
            bpy.data.objects.remove(o)
            continue
        role = rule(SITE_MORE, cls, sl, re.search) or rule(H["SITE_RULES"], cls, sl, re.search) or rule([q for q in H["RULES"] if q[0] != "SITE"], last, sl, lambda p, c: re.match(p + "$", c))
        if role is None:
            miss.append(o.name)
            role = "concrete"
        dress(o, role)
        if "Canopy" in cls and role == "glass":              # clear sheets, green only at their narrow edges
            o.data.materials.append(surf("green_edge"))
            thin_edges(o.data)
        n += len(o.data.polygons)
    log("flower shapes of the site file left out (November): %d meshes" % gone)
    log("site %s: %d faces%s" % (V["site"], n, "; concrete for " + ", ".join(miss) if miss else ""))
    INSIDE[0] = True


# ---- added things
def things(J, eye):
    T, n = C1["thing"], 0
    for aid, part, x, y, z, yaw, k in H["LIFE"].get(V["life"], {}).get("in", []):
        if 14.3 < x < 15.6 and 14.3 < y < 14.5:             # things on the shelf: boards of the shelf model at 0.41, 0.79, 1.16, 1.54 m
            z = {0.56: 0.79, 1.06: 1.16, 1.56: 1.54}.get(z, z)
        T(aid, part, x, y, z, yaw, k); n += 1
    P = [q for q in PEOPLE if q["on"] != "floor"]
    rnd, M = random.Random(23), {o.name.split(".")[0]: o for o in C1["load"](os.path.join(UEC, "table_set", "table_set.glb"))}
    col = bpy.context.scene.collection

    def bit(mesh, role, x, y, z, turn=0.0, scale=(1, 1, 1)):
        q = bpy.data.objects.new("set_" + mesh, KIT_MESH(M, mesh, role))
        q.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Diagonal((*scale, 1)) @ M[mesh].matrix_world
        col.objects.link(q)
    laid = bare = dressed = 0
    for f in J["furniture"]:
        if not f["lib"].lower().startswith("round table"):
            continue
        (x, y), top = f["at"], f["z"] + f["size"][2] + 0.003
        near = [q for q in P if math.hypot(q["x"] - x, q["y"] - y) < 1.2 and abs(q["z"] - f["z"]) < 0.5]
        home = next((r["name"] for r in J["rooms"] if r["z0"] - .3 < f["z"] < r["z1"] and inside((x, y), r["poly"])), None)
        if not near:                                        # plates and cups only where someone sits
            bare += 1
        if not near and home not in (None, V["hall"]):      # study and work rooms stay clear
            continue
        if math.hypot(x - eye[0], y - eye[1]) > 45:
            continue
        dressed += 1
        for i, q in enumerate(near):
            a = math.degrees(math.atan2(q["y"] - y, q["x"] - x))
            pl = lambda rad, ang: (x + rad * math.cos(math.radians(a + ang)), y + rad * math.sin(math.radians(a + ang)))
            u, v = pl(0.29, 23)
            T("tea_set_01", "saucer_circular_03", u, v, top, 0, 1.0); T("tea_set_01", "cup_small_01", u, v, top + 0.012, rnd.uniform(0, 360), 1.0)
            u, v = pl(0.29, -23)
            T("tea_set_01", "plate_large_circular_03", u, v, top, 0, 1.0)
            if i % 2 == 0:
                T("croissant", "", u, v, top + 0.012, rnd.uniform(0, 360), 0.75)
            bit("tumbler", "glass", *pl(0.36, 45), top)
            laid += 1
        r2 = random.Random(int(round(x * 100)) * 7919 + int(round(y * 100)))
        a = r2.uniform(0, 2 * math.pi)
        at = lambda lx, ly: (x + lx * math.cos(a) - ly * math.sin(a), y + lx * math.sin(a) + ly * math.cos(a))
        t = math.degrees(a) + r2.uniform(-4, 4)
        bit("napkin_holder", "steel", *at(0.0, 0.045), top, t)
        for i in range(r2.randint(9, 13)):
            bit("napkin", "set_napkin", *at(r2.uniform(-0.002, 0.002), 0.045 + (i - 5.5) * 0.0034), top + 0.004 + r2.uniform(0, 0.003), t + r2.uniform(-1, 1))
        for m, lx in (("set_salt", -0.040), ("set_pepper", 0.008)):
            p = at(lx, -0.042)
            bit("shaker_glass", "glass", *p, top); bit("shaker_fill", m, *p, top); bit("shaker_cap", "steel", *p, top)
        s = r2.choice((-1, 1))
        T("tea_set_01", "sugar_cup_01", *at(s * r2.uniform(.125, .15), r2.uniform(-.03, .04)), top, r2.uniform(0, 360), 0.85)      # sugar bowl with its lid
        if r2.random() < .6:                                # small ceramic oil bottle
            T(r2.choice(("ceramic_vase_02", "ceramic_vase_04")), "", *at(-s * r2.uniform(.12, .15), r2.uniform(-.04, .03)), top, r2.uniform(0, 360), 0.42)
    for q in P:
        if q.get("cushion"):
            x, y, z, h = q["cushion"]
            bit("cushion", "fabric", x, y, z + h / 2, q["face"] + 90, (0.39, 0.39, h * 1.10))
    for o in M.values():
        bpy.data.objects.remove(o)
    if V["life"]:
        C1["shelf_oak"]()
    log("added things: %d along the walls, %d places laid at tables with people, %d tables without people; napkins, salt, pepper, sugar on %d tables" % (n, laid, bare, dressed))


_KM = {}


def KIT_MESH(M, mesh, role):
    if (mesh, role) not in _KM:
        me = M[mesh].data.copy()
        me.materials.clear(); me.materials.append(surf(role))
        _KM[(mesh, role)] = me
    return _KM[(mesh, role)]


def handles():
    """door handles on both sides of every door (places: bergama_door_handles_v1.py); an addition for the tests, the finals take those of the model"""
    f = os.path.join(IFC, V["model"] + "_handles.json")
    if not os.path.isfile(f):
        log("FLAG no list of door handles for " + V["model"])
        return
    VV, FF, n = [], [], 0

    def box(M, lo, hi):
        i = len(VV)
        VV.extend(tuple(M @ Vector((x, y, z))) for z in (lo[2], hi[2]) for x, y in ((lo[0], lo[1]), (hi[0], lo[1]), (hi[0], hi[1]), (lo[0], hi[1])))
        FF.extend(tuple(i + k for k in q) for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)))
    for x, y, z, a, kind, way in json.load(open(f)):
        for side in (0, 180):
            M, w = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a + side), 4, "Z"), way if side == 0 else -way
            if kind == "pull":
                box(M, (-.012, .062, -.25), (.012, .086, .25))
                for h in (-.20, .20):
                    box(M, (-.008, .0, h - .008), (.008, .064, h + .008))
            else:
                box(M, (-.026, .018, -.026), (.026, .030, .026))
                box(M, (-.009, .028, -.009), (.009, .072, .009))
                box(M, (min(0, w * .13) - .009, .054, -.009), (max(0, w * .13) + .009, .072, .009))
        n += 1
    me = bpy.data.meshes.new("door_handles")
    me.from_pydata(VV, [], FF)
    o = bpy.data.objects.new("door_handles", me)
    bpy.context.scene.collection.objects.link(o)
    dress(o, "metal")
    log("door handles added, dark metal, 1.05 m above the floor: %d places, both sides" % n)


def to_disk():
    """pictures packed inside a model file are written out: Octane reads files only"""
    d, n = os.path.join(ROOT, "cached", "bergama_octane", "house", "people"), 0
    os.makedirs(d, exist_ok=True)
    for i in bpy.data.images:
        if i.packed_file and not os.path.isfile(bpy.path.abspath(i.filepath) or "-"):
            data = i.packed_file.data
            f = os.path.join(d, re.sub(r"[^A-Za-z0-9_]+", "_", i.name) + (".png" if data[:4] == b"\x89PNG" else ".jpg"))
            if not os.path.isfile(f) or os.path.getsize(f) != len(data):
                open(f, "wb").write(data)
            i.filepath, n = f, n + 1
    log("pictures written out of model files: %d" % n)


def people():
    kit = {}
    for q in PEOPLE:
        if q["id"] not in kit:
            kit[q["id"]] = C1["load"](os.path.join(UEC, "people", q["id"], q["id"] + ".glb"))
        for o in kit[q["id"]]:
            p = o.copy()
            p.matrix_world = Matrix.Translation((q["x"], q["y"], q["z"])) @ Matrix.Rotation(math.radians(q["face"] + 90), 4, "Z") @ o.matrix_world
            p.name = "person_" + q["id"]
            bpy.context.scene.collection.objects.link(p)
        log("  person %s at %.2f, %.2f: %s" % (q["id"], q["x"], q["y"], q["why"]))
    for L in kit.values():
        for o in L:
            bpy.data.objects.remove(o)


# ---- light
def lamp(group, at, lumen, r):
    L = bpy.data.lights.new(group, "POINT")
    L.shadow_soft_size, L.octane.octane_point_light_type, L.use_nodes = r, "Sphere", True
    nt = L.node_tree
    nt.nodes.clear()
    e, d, u = nt.nodes.new("OctaneTextureEmission"), nt.nodes.new("OctaneDiffuseMaterial"), nt.nodes.new("ShaderNodeOutputLight")
    e.inputs["Texture"].default_value, e.inputs["Surface brightness"].default_value = (1.0, 1.0, 1.0), False      # white; coloured in the tone step
    d.inputs["Diffuse"].default_value = (0, 0, 0)
    nt.links.new(e.outputs["Emission out"], d.inputs["Emission"]); nt.links.new(d.outputs["Material out"], u.inputs["Surface"])
    o = bpy.data.objects.new("lamp_" + group, L)
    o.location = at
    bpy.context.scene.collection.objects.link(o)
    o.octane.camera_visibility = False
    SOCK.setdefault(group, []).append((e.inputs["Power"], lumen / 683.0))


def pool(at, r, group="pools", level=1.0):
    """the open underside of a shade: a disk that shines down only, own group, so tables can be brighter than the room"""
    L = bpy.data.lights.new(group, "AREA")
    L.shape, L.size, L.use_nodes = "DISK", 2 * r, True
    nt = L.node_tree
    nt.nodes.clear()
    e, d, u = nt.nodes.new("OctaneTextureEmission"), nt.nodes.new("OctaneDiffuseMaterial"), nt.nodes.new("ShaderNodeOutputLight")
    e.inputs["Texture"].default_value, e.inputs["Surface brightness"].default_value, d.inputs["Diffuse"].default_value = (1.0, 1.0, 1.0), True, (0, 0, 0)
    if group == "fill":                                     # not to be seen in panes and polished things
        for q in e.inputs:
            if "visible on specular" in q.name.lower():
                q.default_value = False
    nt.links.new(e.outputs["Emission out"], d.inputs["Emission"]); nt.links.new(d.outputs["Material out"], u.inputs["Surface"])
    o = bpy.data.objects.new("lamp_" + group, L)
    o.location = at
    bpy.context.scene.collection.objects.link(o)
    o.octane.camera_visibility = False
    SOCK.setdefault(group, []).append((e.inputs["Power"], level))


def inside(p, r):
    c, j = False, len(r) - 1
    for i in range(len(r)):
        if (r[i][1] > p[1]) != (r[j][1] > p[1]) and p[0] < (r[j][0] - r[i][0]) * (p[1] - r[i][1]) / (r[j][1] - r[i][1]) + r[i][0]:
            c = not c
        j = i
    return c


def lights(J, eye):
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    dg, k, pend = bpy.context.evaluated_depsgraph_get(), 0.62, H["LIFE"].get(V["life"], {}).get("lamps", [])
    for x, y, h in pend:                                    # pendants: the model glows, a small lamp without a body hangs just below its open shade
        C1["thing"]("modern_ceiling_lamp_01", "", x, y, h, 0, k)
        end = h + 0.94 * k
        hit, p, *_ = sc.ray_cast(dg, Vector((x, y, end + 0.02)), Vector((0, 0, 1)), distance=15)
        if hit and p.z > end + 0.03:
            bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.005, depth=p.z - end, location=(x, y, (p.z + end) / 2))
            bpy.context.object.data.materials.append(surf("metal"))
        lamp("lamps", (x, y, h - 0.03), 1500.0, 0.06)
        pool((x, y, h - 0.05), 0.13)
    if V["life"] == "begum" and V["hall"]:                  # warm light on the closed wall with plant and shelf (study corner), and before the doors outside
        lamp("wall", (11.50, 12.90, 2.10), 1200.0, 0.05)
        for x in (11.0, 16.0, 21.0):
            lamp("outside", (x, 3.0, 2.5), 1200.0, 0.12)
        for x in (10.0, 14.0, 18.0, 23.0):
            lamp("outside", (x, -4.6, 0.5), 2600.0, 0.12)
    if V.get("fill"):                                       # soft light from the ceiling of the hall: the room comes up against the bright outside, as in the Unreal picture
        r = next(q for q in J["rooms"] if q["name"] == V["hall"])
        xs, ys = [p[0] for p in r["poly"]], [p[1] for p in r["poly"]]
        for i in range(5):
            for j in range(5):
                p = (min(xs) + (i + .5) * (max(xs) - min(xs)) / 5, min(ys) + (j + .5) * (max(ys) - min(ys)) / 5)
                if inside(p, r["poly"]):
                    hit, q, *_ = sc.ray_cast(dg, Vector((*p, r["z0"] + 1.5)), Vector((0, 0, 1)), distance=12)
                    pool((*p, (q.z if hit else r["z0"] + 3.2) - 0.55), 0.14, "fill", V["fill"])      # small and well below the ceiling: a wide disk close to it left a dark spot there
    n = 0
    for r in J["rooms"]:                                    # the other rooms glow a little: one lamp per 3.6 m under their ceilings
        if r["name"] == V["hall"]:
            continue
        xs, ys = [p[0] for p in r["poly"]], [p[1] for p in r["poly"]]
        nx, ny = max(1, round((max(xs) - min(xs)) / 3.6)), max(1, round((max(ys) - min(ys)) / 3.6))
        P = [(min(xs) + (i + .5) * (max(xs) - min(xs)) / nx, min(ys) + (j + .5) * (max(ys) - min(ys)) / ny) for i in range(nx) for j in range(ny)]
        P = [p for p in P if inside(p, r["poly"]) and math.hypot(p[0] - eye[0], p[1] - eye[1]) < V["near"]]
        for x, y in P:
            hit, p, *_ = sc.ray_cast(dg, Vector((x, y, r["z0"] + 1.5)), Vector((0, 0, 1)), distance=12)
            lamp("rooms", (x, y, min((p.z if hit else r["z1"]) - 0.25, r["z0"] + 2.6)), 60.0 * r["area"] / max(1, len(P)) / 0.55, 0.10)
            n += 1
    if V.get("sun"):                                        # disk 400 m away, white; direction in the frame of the building: degrees from its y axis towards x, height
        a, el = (math.radians(q) for q in V["sun"])
        d = Vector((math.sin(a) * math.cos(el), math.cos(a) * math.cos(el), math.sin(el)))
        L = bpy.data.lights.new("sun", "AREA")
        L.shape, L.size, L.use_nodes = "DISK", 2 * 400 * math.tan(math.radians(0.4)), True
        o = bpy.data.objects.new("sun", L)
        o.matrix_world = Matrix.Translation(Vector((eye[0], eye[1], 0)) + d * 400) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        sc.collection.objects.link(o)
        nt = L.node_tree
        nt.nodes.clear()
        e, m, u = nt.nodes.new("OctaneTextureEmission"), nt.nodes.new("OctaneDiffuseMaterial"), nt.nodes.new("ShaderNodeOutputLight")
        e.inputs["Texture"].default_value, e.inputs["Surface brightness"].default_value, m.inputs["Diffuse"].default_value = (1.0, 1.0, 1.0), True, (0, 0, 0)
        nt.links.new(e.outputs["Emission out"], m.inputs["Emission"]); nt.links.new(m.outputs["Material out"], u.inputs["Surface"])
        SOCK["sun"] = [(e.inputs["Power"], 1000.0)]
    f, turn = V["sky"]
    w = bpy.data.worlds.new("sky")
    w.use_nodes = True
    sc.world, wt = w, w.node_tree
    wt.nodes.clear()
    t, wo = wt.nodes.new("OctaneTextureEnvironment"), wt.nodes.new("OctaneEditorWorldOutputNode")
    p, j = O1["image_node"](wt, sky_file(f), True), wt.nodes.new("OctaneSphericalProjection" if hasattr(bpy.types, "OctaneSphericalProjection") else "OctaneSpherical")
    wt.links.new(j.outputs[0], p.inputs["Projection"]); wt.links.new(p.outputs["Texture out"], t.inputs["Texture"]); wt.links.new(t.outputs[0], wo.inputs["Environment"])
    SOCK["sky"] = [(t.inputs["Power"], 1.0)]
    if V.get("seen"):                                       # what the camera and the panes see; the light in the room keeps coming from the sky above
        s, i = wt.nodes.new("OctaneTextureEnvironment"), O1["image_node"](wt, seen_sky(), True)
        wt.links.new(j.outputs[0], i.inputs["Projection"]); wt.links.new(i.outputs["Texture out"], s.inputs["Texture"]); wt.links.new(s.outputs[0], wo.inputs["Visible Environment"])
        for q in ("Backplate", "Reflections", "Refractions"):
            s.inputs[q].default_value = True
        SOCK["seen"] = [(s.inputs["Power"], 1.0)]
    if V.get("sun"):                                        # does the sun reach the room?  what stands in its way
        a, el = (math.radians(q) for q in V["sun"])
        d, got = Vector((math.sin(a) * math.cos(el), math.cos(a) * math.cos(el), math.sin(el))), {}
        for u in range(-6, 7):
            for v_ in range(-6, 7):
                hit, p, _n, _i, ob, _m = sc.ray_cast(dg, Vector((eye[0] + math.cos(math.atan2(V["cam"][4] - V["cam"][1], V["cam"][3] - V["cam"][0])) * 7 + u, eye[1] + math.sin(math.atan2(V["cam"][4] - V["cam"][1], V["cam"][3] - V["cam"][0])) * 7 + v_, eye[2] - 1.0)), d, distance=380)
                nm = "%s, %s m away" % (ob.name[:40], int(math.hypot(p.x - eye[0], p.y - eye[1]) // 5 * 5)) if hit else "free"
                got[nm] = got.get(nm, 0) + 1
        log("in the way of the sun (169 rays from the floor): %s" % sorted(got.items(), key=lambda q: -q[1])[:8])
    log("lamps: %d pendants, %d in other rooms, sky %s; groups %s" % (len(pend), n, f, {q: len(v) for q, v in SOCK.items()}))


def seen_sky():
    """the photo of the Unreal picture in its colours, turned so that its bright side stands where it stood there.  Octane shows the column 0.75 - direction / 360 (from +x, against the clock)"""
    aid, tint, right = V["seen"]
    if right is None:                                       # by day: the sun of the photo stands where the lamp "sun" stands
        right = math.degrees(math.atan2(V["cam"][4] - V["cam"][1], V["cam"][3] - V["cam"][0])) - (90.0 - V["sun"][0])
    dst = os.path.join(ROOT, "cached", "bergama_octane", "house", "%s_seen_%s.exr" % (aid, VIEW))
    i = bpy.data.images.load(os.path.join(UEC, "hdri", aid + "_4k.hdr"))
    i.colorspace_settings.name = "Non-Color"
    w, h = i.size
    a = np.empty(w * h * 4, np.float32)
    i.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)
    baz = json.load(open(os.path.join(UEC, "hdri", aid + "_1k.hdr.json")))[1]
    yaw = math.degrees(math.atan2(V["cam"][4] - V["cam"][1], V["cam"][3] - V["cam"][0]))
    a = np.roll(a, int(round(((0.75 - (yaw - right) / 360.0) - baz) % 1.0 * w)), 1)
    Y = a[..., :3] @ np.array([.2126, .7152, .0722], np.float32)
    M = float(np.median(Y[h // 2:]))
    a[..., :3] = a[..., :3] * np.array(tint, np.float32) / M / (1 + Y / (V.get("glow", 9) * M))[..., None]
    if V.get("clouds"):                                     # stronger clouds for the mirror in the water (Aras 1 Jan); the sky in the picture gets them too
        import bergama_river_piece_v1 as RP
        a = RP.mirror_sky(a)
    n = bpy.data.images.new("seen", w, h, float_buffer=True, alpha=False, is_data=True)
    n.pixels.foreach_set(a.ravel())
    n.filepath_raw, n.file_format = dst, "OPEN_EXR"
    n.save()
    log("sky that is seen: %s, bright side %.0f degrees right of the view, middle brightness of the photo %.3f" % (aid, right, M))
    return dst


def sky_file(f):
    """by day the sun is a lamp of its own: the sun of the photo is taken out"""
    src = os.path.join(UEC, "hdri", f)
    if not V.get("sun"):
        return src
    dst = os.path.join(ROOT, "cached", "bergama_octane", "house", f.replace(".hdr", "_nosun.hdr"))
    if not os.path.isfile(dst):
        i = bpy.data.images.load(src)
        w, h = i.size
        a = np.empty(w * h * 4, np.float32)
        i.pixels.foreach_get(a)
        a = a.reshape(h, w, 4)
        Y = a[..., :3] @ np.array([.2126, .7152, .0722], np.float32)
        top = np.percentile(Y[h // 2:], 97)
        a[..., :3] *= np.minimum(1, top / np.maximum(Y, 1e-6))[..., None]
        n = bpy.data.images.new("nosun", w, h, float_buffer=True, alpha=False)
        n.colorspace_settings.name = i.colorspace_settings.name
        n.pixels.foreach_set(a.ravel())
        n.filepath_raw, n.file_format = dst, "HDR"
        n.save()
        log("sky %s: brighter than %.2f taken out (its sun)" % (f, top))
    return dst


def ground_under(x, y):
    bpy.context.view_layer.update()
    hit, p, *_ = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector((x, y, 60)), Vector((0, 0, -1)), distance=200)
    if not hit:
        log("FLAG no ground under %.1f, %.1f: height 0 used" % (x, y))
    return p.z if hit else 0.0


def meadow_ground(J):
    """N6 has no site file: a level meadow at the height of its own outside paving (an addition, not in Archicad)"""
    z = J["ground_z"] - 0.05
    bpy.ops.mesh.primitive_plane_add(size=900, location=((J["lo"][0] + J["hi"][0]) / 2, (J["lo"][1] + J["hi"][1]) / 2, z))
    o = bpy.context.object
    o.name = "SITE-ADDED__Grass"
    dress(o, "lawn")
    log("no site file for N6: level meadow at %.2f m added" % z)


def own_places(J, eye):
    """N6: trees and shrubs of this script (additions): the view and the ground before the building stay free"""
    rnd, out, (x0, y0), (x1, y1) = random.Random(5), [], J["lo"][:2], J["hi"][:2]
    row = lambda lib, x, y, h, w: out.append({"lib": lib, "at": [x, y], "z": J["ground_z"] - 0.05, "size": [w, w, h]})
    if V["own_trees"] == "cafe":                            # look out over the terrace: trees from 14 m on, free places between them
        for i in range(74):                                 # large ones close to the terrace, uneven groups behind
            a, d = math.radians(rnd.uniform(130, 262)), 22 + 70 * rnd.random() ** 1.5
            x, y = eye[0] + d * math.cos(a), eye[1] + d * math.sin(a)
            if (x < x0 - 4.5 or y < y0 - 4.5 or y > y1 + 4.5) and all(math.hypot(x - q["at"][0], y - q["at"][1]) > 4.5 for q in out if q["lib"] == "Tree own"):
                row("Tree own", x, y, rnd.choice((rnd.uniform(5, 8), rnd.uniform(9, 13))), 6)
                for _ in range(3):
                    row("Shrub own", x + rnd.uniform(-7, 7), y + rnd.uniform(-7, 7), rnd.uniform(0.5, 1.6), rnd.uniform(1.0, 2.2))
                row("Shrub own", x + rnd.uniform(-5, 5), y + rnd.uniform(-5, 5), rnd.uniform(0.8, 1.7), 1.8)
        for i in range(110):                                # a far belt closes the meadow
            a, d = math.radians(rnd.uniform(125, 267)), rnd.uniform(95, 230)
            row("Tree own", eye[0] + d * math.cos(a), eye[1] + d * math.sin(a), rnd.uniform(6, 12), 6)
    else:                                                   # two trees beside the ends, a loose row behind the building
        for x, y, h in ((x0 - 9, y0 + 24, 7.8), (x1 + 9, y0 + 8, 7.2)):
            row("Tree own", x, y, h, 6)
        for i in range(34):
            row("Tree own", x0 - 60 + i * (x1 - x0 + 120) / 33 + rnd.uniform(-3, 3), y1 + rnd.uniform(18, 70), rnd.uniform(7, 11), 7)
        for i in range(90):
            x, y = rnd.uniform(eye[0] - 60, eye[0] + 75), rnd.uniform(eye[1] + 14, y0 - 4)
            if abs(x - 56 - 5 * math.sin(max(0.0, 20 - y) / 34)) > 5:
                row("Shrub own", x, y, rnd.uniform(0.35, 0.8), rnd.uniform(0.6, 1.2))
    return out


def grass(g, col, eye, d, rnd):
    """tufts of the meadow kit on the grass faces near the camera, denser close by"""
    x, y, _z, tx, ty = V["cam"]
    a0, half = math.atan2(ty - y, tx - x), math.atan(18.0 / V["lens"]) + 0.12
    bpy.context.view_layer.update()
    sc, dg, L, kit = bpy.context.scene, bpy.context.evaluated_depsgraph_get(), {}, []
    for name, me, names in g["load"](g["B"]["kit"]["file"]):
        k = re.match(r"[a-z]+", name).group(0)
        if k in ("short", "herb", "white"):
            mats = []
            for nm in names:
                hx = re.search(r"leaf__([0-9a-f]{6})", nm).group(1).upper()
                if hx not in g["DONE"]:
                    g["DONE"][hx] = g["kit_leaf"](hx)
                mats.append(g["DONE"][hx])
            g["refill"](me, mats)
            _, lo, hi = g["bounds"](me)
            kit += [(me, lo, hi)] * {"short": 40, "herb": 2, "white": 0}[k]
    sc, dg = bpy.context.scene, bpy.context.evaluated_depsgraph_get()
    n = 0
    for _ in range(42000):
        r, a = 1.5 + (d - 1.5) * rnd.random() ** 1.0, a0 + rnd.uniform(-half, half)
        px, py = eye[0] + r * math.cos(a), eye[1] + r * math.sin(a)
        hit, p, nz, _i, o, _m = sc.ray_cast(dg, Vector((px, py, eye[2] + 25)), Vector((0, 0, -1)), distance=80)
        if not hit or not re.search(r"SITE.*__(Grass|Meadow bank)", o.name):
            continue
        me, lo, hi = rnd.choice(kit)
        s = rnd.uniform(0.8, 1.25)
        g["PUT"].setdefault(me.name, []).append(Matrix.Translation((px, py, p.z - 0.01 - float(lo[2]) * s)) @ Matrix.Rotation(rnd.uniform(0, 6.283), 4, "Z") @ Matrix.Scale(s, 4))
        n += 1
    log(("" if n > 500 else "FLAG little grass: ") + "%d tufts on the grass within %.0f m of the camera" % (n, d))


def whole(name, parts):
    """one mesh from the parts of a tree: so every tree is an upright instance.  Leaning parts went to Octane as single copies, hundreds of times the same shape"""
    if len(parts) == 1 and np.allclose(parts[0][1], np.eye(4)):
        return parts
    L = []
    for me, m in parts:
        q = me.copy()
        q.transform(Matrix(m.tolist()))
        o = bpy.data.objects.new(name, q)
        bpy.context.scene.collection.objects.link(o)
        L.append(o)
    with bpy.context.temp_override(active_object=L[0], object=L[0], selected_objects=L, selected_editable_objects=L):
        bpy.ops.object.join()
    me = L[0].data
    me.name = name
    me.use_fake_user = True
    bpy.data.objects.remove(L[0])
    return [(me, np.eye(4))]


def greenery(eye, J0):
    """trees and shrubs at the places of the site file.  The file gives place and size, no species: by height tamarisk, plane or willow (a choice of this script)"""
    col = bpy.data.collections.new("plants")
    bpy.context.scene.collection.children.link(col)
    J = json.load(open(os.path.join(IFC, V["site"] + "_site.json"), encoding="utf-8"))["plants"] if V.get("site") else own_places(J0, eye)
    reach = V.get("trees", 400.0)
    x, y, _z, tx, ty = V["cam"]
    fx, fy = tx - x, ty - y
    l = math.hypot(fx, fy)
    near = lambda q, d: (lambda a, b: a * a + b * b < d * d and (a * fx + b * fy) / l > -25)(q["at"][0] - eye[0], q["at"][1] - eye[1])
    A, G = {}, {}
    sf = os.path.join(IFC, "%s_species.json" % V.get("site"))              # planned species of the site trees (list TREES_BY_SPECIES_v38, matched by place on 26 Dec)
    SPEC = json.load(open(sf)) if os.path.isfile(sf) else []
    STAND = {}
    for blk, kinds in (("h_old_bridge_boulders", ("plane", "tamarisk")), ("i2_seat_reeds_boulders", ("willow",))):
        g = G[blk] = borrow("bergama_octane_blocks_v3.py", "\ntry:\n", (blk, "build"))
        g["KEEP"].update(o.name for o in bpy.data.objects)
        for s in kinds:
            A[s] = g["tree_models"](s, g["B"]["trees"][s])
        if blk[0] == "h":
            row = json.load(open(os.path.join(ROOT, "cached", "bergama_octane", "trees", "trees.json"), encoding="utf-8"))      # bergama_tree_bake_v1.py
            for s in sorted(set(w for *_q, w in SPEC) & set(row)):
                A[s] = g["tree_models"](s, row[s])
                log("  tree %s: %s" % (s, ["%d parts, %.2f m" % (len(p), h_) for p, h_ in A[s]]))
    for s in A:
        n0 = sum(len(p) for p, _ in A[s])
        A[s] = [(whole("tree_%s_%d" % (s, i), p), h_) for i, (p, h_) in enumerate(A[s])]
        log("  tree %s: %d parts joined to %d shapes, %d faces" % (s, n0, len(A[s]), sum(len(m.polygons) for p, _ in A[s] for m, _q in p)))
    g = G["h_old_bridge_boulders"]
    rnd, PUT, n, bush = random.Random(11), g["PUT"], {}, []
    for name, me, names in g["load"](g["B"]["kit"]["file"]):
        if re.match(r"[a-z]+", name).group(0) in ("shrub", "mound"):
            mats = []
            for nm in names:
                hx = re.search(r"leaf__([0-9a-f]{6})", nm).group(1).upper()
                if hx not in g["DONE"]:
                    g["DONE"][hx] = g["kit_leaf"](hx)
                mats.append(g["DONE"][hx])
            g["refill"](me, mats)
            _, lo, hi = g["bounds"](me)
            bush.append((me, lo, hi))
    if not bush:
        log("FLAG no shrub in the meadow kit")
    reeds = []
    if any("Reed" in q["lib"] and near(q, 140) for q in J):
        r = borrow("bergama_octane_blocks_v3.py", "\ntry:\n", ("e1_reed_bank", "build"))
        r["KEEP"].update(o.name for o in bpy.data.objects)
        M = r["B"]["plants"]["reed"]["models"][0]
        for name, me, names in r["load"](M["fbx"]):
            r["dress"](me, names, M["slots"], "reed_" + M["aid"], True)
            co, lo, hi = r["bounds"](me)
            ix = np.empty(len(me.loops), np.int32)
            me.loops.foreach_get("vertex_index", ix)
            v = (co[ix, 2] - lo[2]) / max(hi[2] - lo[2], 1e-6)
            while len(me.uv_layers) > 1:
                me.uv_layers.remove(me.uv_layers[-1])
            me.uv_layers.new(name="tip").data.foreach_set("uv", np.stack([np.full_like(v, 0.5), np.clip(v, 0.002, 0.998)], 1).astype(np.float32).ravel())
            me.name = "reed_" + name
            reeds.append((me, lo, hi))
        top = max(float(b[2] - a[2]) for _, a, b in reeds)
        reeds = [q for q in reeds if q[2][2] - q[1][2] > 0.5 * top]
    for q in J:
        px, py = q["at"]
        turn = Matrix.Rotation(rnd.uniform(0, 6.283), 4, "Z")
        if "Tree" in q["lib"] and V.get("clear_sun") and 15 < math.hypot(px - eye[0], py - eye[1]) < 80 and abs(math.degrees(math.atan2(px - eye[0], py - eye[1])) - V["sun"][0]) < V["clear_sun"]:
            n["left out, beside the picture, in the way of the sun"] = n.get("left out, beside the picture, in the way of the sun", 0) + 1
            continue
        if "Tree" in q["lib"] and near(q, reach):
            h = q["size"][2]
            s = "tamarisk" if h < 4.2 else rnd.choice(("plane", "plane", "willow"))
            w = next((c for a, b, c in SPEC if abs(a - px) + abs(b - py) < .02), None)
            if w:
                s = STAND.get(w, w)
                n["planned species"] = n.get("planned species", 0) + 1
                if w in STAND:
                    n["%s shown as %s" % (w, s)] = n.get("%s shown as %s" % (w, s), 0) + 1
            parts, hm = A[s][rnd.randrange(len(A[s]))]
            M = Matrix.Translation((px, py, q["z"])) @ turn @ Matrix.Scale(h / hm, 4)
            for me, m in parts:
                PUT.setdefault(me.name, []).append(M @ Matrix(m.tolist()))
            n[s] = n.get(s, 0) + 1
        elif reeds and "Reed" in q["lib"] and near(q, 140):    # one object of the file = a clump of its width
            for _ in range(9):
                me, lo, hi = rnd.choice(reeds)
                k = q["size"][2] * rnd.uniform(0.75, 1.0) / float(hi[2] - lo[2])
                a, r_ = rnd.uniform(0, 6.283), 0.42 * q["size"][0] * math.sqrt(rnd.random())
                PUT.setdefault(me.name, []).append(Matrix.Translation((px + r_ * math.cos(a), py + r_ * math.sin(a), q["z"] - float(lo[2]) * k - 0.01)) @ Matrix.Rotation(rnd.uniform(0, 6.283), 4, "Z") @ Matrix.Diagonal((k * 0.42, k * 0.42, k, 1)))
            n["reed clump"] = n.get("reed clump", 0) + 1
        elif re.search("daisy|loosestrife", q["lib"]):       # not in flower and cut back in November
            n["%s, not drawn in November" % q["lib"]] = n.get("%s, not drawn in November" % q["lib"], 0) + 1
        elif bush and re.search("Abelia|Shrub|lavender|rosemary|rockrose", q["lib"]) and near(q, reach * 0.6):
            me, lo, hi = rnd.choice(bush)
            k = q["size"][2] / max(float(hi[2] - lo[2]), 0.01)
            w = max(q["size"][0], 0.3) / max(float(hi[0] - lo[0]), 0.01)
            PUT.setdefault(me.name, []).append(Matrix.Translation((px, py, q["z"] - float(lo[2]) * k)) @ turn @ Matrix.Diagonal((w, w, k, 1)))
            n["shrub"] = n.get("shrub", 0) + 1
    if V.get("grass"):
        grass(g, col, eye, V["grass"], rnd)
    for nm, L in PUT.items():
        g["spread"](col, bpy.data.meshes[nm], L)
    g["check_places"]()
    log("greenery at the places of the site file: %s (species from the list by place, the rest by height)" % n)


def finish():
    """every material that came with a model becomes an Octane one; glowing and clear parts of the lamps"""
    done = set(m.name for m in MATS.values())
    for o in bpy.context.scene.objects:
        if o.type != "MESH":
            continue
        for s in o.material_slots:
            m = s.material
            if not m or m.name in done:
                continue
            nm = m.name.lower()
            if "ceiling_globe" in nm or ("ceiling_lamp" in nm and "glass" in nm) or ("lantern" in nm and "glass" in nm):
                kind = "bulb" if "globe" in nm else "clear" if "lantern" in nm else "shade"
                if kind not in MATS:
                    MATS[kind] = pane("clear", (1, 1, 1)) if kind == "clear" else glow(kind, "glow", 4.0 if kind == "bulb" else 1.0)
                    done.add(MATS[kind].name)
                s.material = MATS[kind]
                continue
            done.add(m.name)
            if m.node_tree and any(n.type == "BSDF_PRINCIPLED" for n in m.node_tree.nodes):
                O1["octane"](m)
                if o.name.startswith("person_"):
                    matt(m)


def matt(m):
    """people: cloth fully matt, skin and hair with a broad soft shine only"""
    nm = m.name.lower()
    for u in m.node_tree.nodes:
        if u.bl_idname == "OctaneUniversalMaterial":
            for q in ("Roughness", "Specular"):
                for l in list(u.inputs[q].links):
                    m.node_tree.links.remove(l)
            u.inputs["Roughness"].default_value, u.inputs["Specular"].default_value = (0.55, 0.45) if "head" in nm else (0.75, 0.3) if "opacity" in nm else (0.95, 0.12)


def camera(sc):
    consts = O1["consts"]
    sc.render.engine = "octane"
    nt = bpy.data.node_groups.new("Octane Kernel", consts.OctaneNodeTreeIDName.KERNEL)
    nt.use_fake_user = True
    o, k = nt.nodes.new("OctaneKernelOutputNode"), nt.nodes.new("OctanePathTracingKernel")
    nt.links.new(k.outputs[0], o.inputs[0])
    k.inputs["Diffuse depth"].default_value, k.inputs["Specular depth"].default_value, k.inputs["GI clamp"].default_value = 12, 20, 100.0
    sc.octane.kernel_data_mode, sc.octane.kernel_node_graph_property.node_tree = "NODETREE", nt
    sc.display_settings.display_device, sc.view_settings.view_transform = "sRGB", "Raw"
    sc.octane.use_preview_setting_for_camera_imager, sc.octane.use_render_camera_imager = False, True
    x, y, z, tx, ty = V["cam"]
    dx, dy = V["offset"]
    c = bpy.data.cameras.new(VIEW)
    c.sensor_width, c.sensor_fit, c.lens, c.shift_y, c.clip_start, c.clip_end = 36.0, "HORIZONTAL", V["lens"], V["shift"], 0.05, 5000.0
    q = bpy.data.objects.new(VIEW, c)
    q.location, q.rotation_euler = (x - dx, y - dy, z or 0.0), (math.pi / 2, 0, math.atan2(ty - y, tx - x) - math.pi / 2)
    sc.collection.objects.link(q)
    sc.camera = q
    c.octane.autofocus, c.octane.aperture = False, 0.0
    i = c.octane.imager
    i.denoiser, i.denoiser_type, i.aces_tone_mapping, i.white_balance, i.exposure = True, "Open Image Denoise", False, (1.0, 1.0, 1.0), 1.0
    log("camera at %.2f, %.2f, %.2f in the building, %.0f mm, shift %.4f, %d x %d" % (x - dx, y - dy, z or 0.0, V["lens"], V["shift"], W, HT))
    return k, (x - dx, y - dy, z)


def small(path):
    """tests at 1600 px: surface pictures over 2048 px in half size (memory: the master file in Archicad needs 27 to 34 GB beside the render)"""
    if MODE == "final" or not re.search(r"\.(png|jpe?g)$", path, re.I) or not os.path.isfile(path):
        return path
    i = bpy.data.images.load(path, check_existing=True)
    w, h = i.size
    if max(w, h) <= 2048:
        return path
    d = os.path.join(ROOT, "cached", "bergama_octane", "house", "half")
    os.makedirs(d, exist_ok=True)
    f = os.path.join(d, re.sub(r"[^A-Za-z0-9]+", "_", os.path.splitext(path)[0])[-110:] + ".png")
    if not os.path.isfile(f) or os.path.getmtime(f) < os.path.getmtime(path):
        i.scale(w // 2, h // 2)
        i.filepath_raw, i.file_format = f, "PNG"
        i.save()
    bpy.data.images.remove(i)
    return f


def main():
    global PEOPLE
    full_node = O1["image_node"]
    O1["image_node"] = lambda nt, path, *a, **k: full_node(nt, small(path), *a, **k)
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.read_homefile(use_empty=True)
    import addon_utils
    if not addon_utils.check("octane")[1]:
        addon_utils.enable("octane")
    sc = bpy.context.scene
    J = json.load(open(os.path.join(IFC, V["model"] + ".rooms.json"), encoding="utf-8"))
    PEOPLE = json.load(open(os.path.join(IFC, V["model"] + "_people.json"), encoding="utf-8"))["views"][V["people"]]
    PEOPLE = [dict(q, id=V.get("swap", {}).get(q["id"], q["id"])) for q in PEOPLE if q["id"] not in V.get("out", ())]
    k, eye = camera(sc)
    building()
    if V.get("site"):
        site()
    if not V.get("site"):
        meadow_ground(J)
    if V["cam"][2] is None:                                 # eye height above the ground under the camera
        z = ground_under(*eye[:2]) + V["eye"]
        sc.camera.location.z, eye = z, (eye[0], eye[1], z)
        log("camera height %.2f m = %.2f m above the ground there" % (z, V["eye"]))
    if V.get("site", "").endswith("_rb7"):                  # places were set on the older ground
        for q in list(PEOPLE):
            hit, p, _n, _i, on, _m = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector((q["x"], q["y"], q["z"] + 1.6)), Vector((0, 0, -1)), distance=8)
            if not hit or "Water" in on.name:
                log("  %s left out: %s under the place %.1f, %.1f" % (q["id"], "water" if hit else "nothing", q["x"], q["y"]))
                PEOPLE.remove(q)
            elif abs(p.z - q["z"]) > 0.02:
                log(("FLAG " if abs(p.z - q["z"]) > 0.6 else "") + "  %s moved %+.2f m onto the ground" % (q["id"], p.z - q["z"]))
                q["z"] = p.z
    PEOPLE += [{"id": a, "x": x, "y": y, "z": ground_under(x, y), "face": q, "on": "floor", "why": w + " (added by this script)"} for a, x, y, q, w in V.get("add", [])]
    if V.get("trees") or V.get("own_trees"):
        greenery(eye, J)
    things(J, eye)
    handles()
    lights(J, eye)
    people()
    to_disk()
    finish()
    log("scene: %d objects, %.2f million faces" % (len(sc.objects), sum(len(o.data.polygons) for o in sc.objects if o.type == "MESH") / 1e6))
    for L in SOCK.values():
        for q, v in L:
            q.default_value = v
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, VIEW + ".blend"))
    if MODE == "build":
        return
    for g in SOCK:                                          # each lamp group alone; strength and colour are set afterwards in the tone step
        for h, L in SOCK.items():
            for q, v in L:
                q.default_value = v if h == g else 0.0
        R.raw(sc, os.path.join(OUT, "%s_%s_%s" % (VIEW, MODE, g)), W, HT, SPP, k, True, log)


PEOPLE = []
try:
    main()
except Exception:
    import traceback
    log("FLAG stopped: " + traceback.format_exc())
finally:
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "%s_%s.txt" % (VIEW, MODE)), "w", encoding="utf-8").write("\n".join(LOG))
