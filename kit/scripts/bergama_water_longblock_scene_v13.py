# -*- coding: utf-8 -*-
"""bergama_water_longblock_scene_v13.py (25 Dec 2026): the long cut block of the water diagram as ONE real render, underground included, 155 x 28 m, croplands to stream, Blender Cycles.
python bergama_water_longblock_scene_v13.py OUT.png [--low]
Real: stream bed, bank and stepped terrace (cut S4 of the site file, water_seasons_scene_v1.json), the lab wing of the Research + Education Centre, one canopy of the Archicad canopy file, tree models (plane, silver willow, olive).
Composed for the diagram: their order in one line, road, paving, croplands, places of trees and people, pipes. Store area on the cut = m3 held, pipe width = m3 a year (water_river15_v9.json).
Underground in section (Aras 25 Dec 10:22 UTC): plain earth layers, everything that is cut has a dark wall, pipes, filters and stores are one connected water space.
TREES = trees.blend, made by bergama_render_trees_v1.py."""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = next(p for p in (os.path.join(HERE, "bergama_water_blocks_scene_v1.py"), "/tmp/b/bergama_water_blocks_scene_v1.py") if os.path.isfile(p))
OUT_, LOW_ = os.path.abspath(sys.argv[1]), "--low" in sys.argv
src = open(TOOLS, encoding="utf-8").read()
sys.argv = [sys.argv[0], "none", OUT_] + (["--low"] if LOW_ else [])
exec(compile(src[:src.index("def street():")], TOOLS, "exec"))
SEAS = next(p for p in (os.path.join(HERE, "bergama_water_seasonblocks_scene_v1.py"), "/tmp/b2/bergama_water_seasonblocks_scene_v1.py") if os.path.isfile(p))
t_ = open(SEAS, encoding="utf-8").read()
olive, SEASON = tree, "summer"
GREEN = {"summer": ("8FA36A", "A3B47E", "7C9159")}
exec(t_[t_.index("def tree("):t_.index("def reed(")])                  # the trees of the season blocks
fork, tree = tree, olive


def tex(N, L, kind, scale, detail=8):
    """noise or stones, laid out in metres of the scene"""
    g = N.new("ShaderNodeNewGeometry")
    t = N.new("ShaderNodeTexNoise" if kind == "noise" else "ShaderNodeTexVoronoi")
    t.inputs["Scale"].default_value = scale
    if kind == "noise":
        t.inputs["Detail"].default_value = detail
    L.new(g.outputs["Position"], t.inputs["Vector"])
    return t


def bump(m, scale, dist, kind="noise"):
    """small relief, so that the light catches the surface"""
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .8; b.inputs["Distance"].default_value = dist
    L.new(tex(N, L, kind, scale).outputs[0], b.inputs["Height"]); L.new(b.outputs[0], N["Principled BSDF"].inputs["Normal"])
    return m


_mat, _seen = mat, {}


def mat(h, rough=.85, var=0.0, brick=None, alpha=1.0, scale=1.0):
    """every matt surface gets tone variation and relief; glass stays clear"""
    k = (h, rough, var, brick, alpha, scale)
    if k not in _seen:
        if alpha == 1 and rough >= .6:
            var, scale = max(var, .10), scale if var else 1.6
        m = _seen[k] = _mat(h, rough, var, brick, alpha, scale)
        if alpha == 1 and rough >= .6:
            bump(m, 9, .03)
    return _seen[k]


def ramp(N, L, src, stops):
    c = N.new("ShaderNodeValToRGB")
    while len(c.color_ramp.elements) < len(stops):
        c.color_ramp.elements.new(.5)
    for e, (p, h) in zip(c.color_ramp.elements, stops):
        e.position, e.color = p, lin(h)
    L.new(src, c.inputs[0])
    return c.outputs[0]


def soil(lift=0):
    """the cut earth: smooth, three quiet layers"""
    m = bpy.data.materials.new("soil"); m.use_nodes = True; m["kind"] = "soil|%s" % lift
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 1; b.inputs["Specular IOR Level"].default_value = 0
    g, x = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeSeparateXYZ")
    L.new(g.outputs["Position"], x.inputs[0])
    w = N.new("ShaderNodeMath"); w.operation = "MULTIPLY_ADD"; w.inputs[1].default_value = 1.1
    L.new(tex(N, L, "noise", .07, 1).outputs[0], w.inputs[0]); L.new(x.outputs[2], w.inputs[2])
    r_ = N.new("ShaderNodeMapRange"); r_.inputs[1].default_value, r_.inputs[2].default_value = -13 + lift, 1 + lift
    L.new(w.outputs[0], r_.inputs[0])
    c = N.new("ShaderNodeValToRGB"); c.color_ramp.interpolation = "CONSTANT"
    c.color_ramp.elements.new(.5)
    for e, (p, h) in zip(c.color_ramp.elements, ((0, "C3B5A0"), (.36, "CDC0AC"), (.72, "D6CAB8"))):
        e.position, e.color = p, lin(h)
    L.new(r_.outputs[0], c.inputs[0]); L.new(c.outputs[0], b.inputs["Base Color"])
    return m


def water(c0, c1=None, xa=0, xb=1, alpha=1.0, rough=.07, deep=None, calm=False):
    """water, its colour changing from c0 at xa to c1 at xb"""
    m = bpy.data.materials.new("water"); m.use_nodes = True; m["kind"] = "water|%s|%s|%s|%s|%s|%d" % (c0, c1 or c0, xa, xb, alpha, calm)
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(c0); b.inputs["Roughness"].default_value = rough; b.inputs["Alpha"].default_value = alpha
    b.inputs["Coat Weight"].default_value = 1; b.inputs["Coat Roughness"].default_value = .03
    if c1:
        g, x, r_ = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeMapRange")
        L.new(g.outputs["Position"], x.inputs[0]); L.new(x.outputs[0], r_.inputs[0])
        r_.inputs[1].default_value, r_.inputs[2].default_value = xa, xb
        L.new(ramp(N, L, r_.outputs[0], ((0, c0), (1, c1))), b.inputs["Base Color"])
    if deep:                                                       # darker towards the floor of the store
        g, x, r_ = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeMapRange")
        L.new(g.outputs["Position"], x.inputs[0]); L.new(x.outputs[2], r_.inputs[0])
        r_.inputs[1].default_value, r_.inputs[2].default_value, r_.inputs[3].default_value, r_.inputs[4].default_value = *deep, .55, 1.25
        q = b.inputs["Base Color"].links[0].from_socket if c1 else None
        v = N.new("ShaderNodeVectorMath"); v.operation = "SCALE"; v.inputs[0].default_value = lin(c0)[:3]
        if q:
            L.new(q, v.inputs[0])
        L.new(r_.outputs[0], v.inputs["Scale"]); L.new(v.outputs[0], b.inputs["Base Color"])
    if calm:                                                       # water in the cut: even tone, no ripples
        b.inputs["Coat Weight"].default_value = 0; b.inputs["Roughness"].default_value = .5
        return m
    return bump(m, 1.1, .10)


def paper(kind):
    """what the drawing shows itself (earth, walls in the cut): hides what lies behind it and stays empty in the picture"""
    m = bpy.data.materials.new("paper"); m.use_nodes = True; m["kind"] = "paper|" + kind
    N, L = m.node_tree.nodes, m.node_tree.links
    h, p, x = N.new("ShaderNodeHoldout"), N.new("ShaderNodeLightPath"), N.new("ShaderNodeMixShader")
    N["Principled BSDF"].inputs["Base Color"].default_value = lin("CDC0AC"); N["Principled BSDF"].inputs["Roughness"].default_value = 1
    L.new(p.outputs["Is Camera Ray"], x.inputs[0]); L.new(N["Principled BSDF"].outputs[0], x.inputs[1]); L.new(h.outputs[0], x.inputs[2])
    L.new(x.outputs[0], N["Material Output"].inputs[0])
    return m


def _map(N, L, src, a, b, c, d, smooth=False):
    r_ = N.new("ShaderNodeMapRange"); r_.interpolation_type = "SMOOTHSTEP" if smooth else "LINEAR"
    for k, v in zip((1, 2, 3, 4), (a, b, c, d)):
        r_.inputs[k].default_value = v
    L.new(src, r_.inputs[0])
    return r_.outputs[0]


def _calc(N, L, op, a, b):
    n = N.new("ShaderNodeMath"); n.operation = op
    for k, v in ((0, a), (1, b)):
        if isinstance(v, (int, float)):
            n.inputs[k].default_value = v
        else:
            L.new(v, n.inputs[k])
    return n.outputs[0]


def _pos(N, L, sx=1, sy=1, sz=1):
    g, m = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeVectorMath"); m.operation = "MULTIPLY"
    L.new(g.outputs["Position"], m.inputs[0]); m.inputs[1].default_value = (sx, sy, sz)
    return m.outputs[0]


def _noise(N, L, v, scale, detail=3, warp=0):
    n = N.new("ShaderNodeTexNoise"); L.new(v, n.inputs["Vector"])
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Distortion"].default_value = scale, detail, warp
    return n.outputs[0]


def _net(N, L, scale, flat=True):
    """the net of light that ripples throw on the floor"""
    p = _pos(N, L, 1, 1, 0 if flat else 1)
    n = N.new("ShaderNodeTexNoise"); L.new(p, n.inputs["Vector"]); n.inputs["Scale"].default_value = scale * .8
    w = N.new("ShaderNodeVectorMath"); w.operation = "MULTIPLY_ADD"; w.inputs[1].default_value = [2.6 / scale] * 3; n.inputs["Detail"].default_value = 3
    L.new(n.outputs[1], w.inputs[0]); L.new(p, w.inputs[2])
    v = N.new("ShaderNodeTexVoronoi"); v.feature = "DISTANCE_TO_EDGE"; v.inputs["Scale"].default_value = scale
    L.new(w.outputs[0], v.inputs["Vector"])
    return _calc(N, L, "MULTIPLY", _map(N, L, v.outputs[0], 0, .2, 1, 0, True), _map(N, L, _noise(N, L, p, scale * .45, 2), .35, .65, .15, 1, True))


def lit_floor(m, k=.32, scale=1.0):
    """floor below shallow water: the net of light on it"""
    m = m.copy(); N, L = m.node_tree.nodes, m.node_tree.links
    i = N["Principled BSDF"].inputs["Base Color"]
    v = N.new("ShaderNodeVectorMath"); v.operation = "SCALE"
    if i.links:
        L.new(i.links[0].from_socket, v.inputs[0])
    else:
        v.inputs[0].default_value = i.default_value[:3]
    a = _calc(N, L, "ADD", _calc(N, L, "MULTIPLY", _net(N, L, scale), k), _calc(N, L, "MULTIPLY", _net(N, L, scale * 2.3), k * .45))
    L.new(_calc(N, L, "ADD", a, .86), v.inputs["Scale"]); L.new(v.outputs[0], i)
    return m


def open_water(c, body, wave=1.0):
    """water seen from above: clear, with the colour of its depth (body 0 to 1), ripples and the sky on it"""
    m = bpy.data.materials.new("open"); m.use_nodes = True; m["kind"] = "water|%s|%s|0|1|%s|0" % (c, c, min(body, .94))
    N, L = m.node_tree.nodes, m.node_tree.links
    N.remove(N["Principled BSDF"])
    p = _pos(N, L, 1, .55, 1)
    h = _calc(N, L, "ADD", _calc(N, L, "MULTIPLY", _noise(N, L, p, .55, 2, .6), 1.0), _calc(N, L, "MULTIPLY", _noise(N, L, p, 2.6, 4, .9), .22))
    b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = 1; b.inputs["Distance"].default_value = .16 * wave
    L.new(h, b.inputs["Height"])
    t, d, g, x, y = (N.new("ShaderNode" + k) for k in ("BsdfTransparent", "BsdfDiffuse", "BsdfGlossy", "MixShader", "MixShader"))
    q = np.array(lin(c)[:3]); q = q / q.max()
    t.inputs[0].default_value = [*(q ** .55), 1]
    tone = _map(N, L, _noise(N, L, p, .16, 3, .4), .35, .65, .78, 1.18, True)       # wind on the water
    v = N.new("ShaderNodeVectorMath"); v.operation = "SCALE"; v.inputs[0].default_value = lin(c)[:3]
    L.new(tone, v.inputs["Scale"]); L.new(v.outputs[0], d.inputs[0])
    x.inputs[0].default_value = body
    L.new(t.outputs[0], x.inputs[1]); L.new(d.outputs[0], x.inputs[2])
    g.inputs["Roughness"].default_value = .04; L.new(b.outputs[0], g.inputs["Normal"])
    f = N.new("ShaderNodeFresnel"); f.inputs[0].default_value = 1.33; L.new(b.outputs[0], f.inputs["Normal"])
    L.new(_calc(N, L, "MINIMUM", _calc(N, L, "MULTIPLY", f.outputs[0], 2.2), .9), y.inputs[0])
    L.new(x.outputs[0], y.inputs[1]); L.new(g.outputs[0], y.inputs[2])
    L.new(y.outputs[0], N["Material Output"].inputs[0])
    return m


def cut_water(c0, c1=None, xa=0, xb=1, z=None, clear=.3):
    """water where it is cut: light from above fades with the depth, soft beams, clearer near the surface; z = floor and surface"""
    m = bpy.data.materials.new("cutwater"); m.use_nodes = True; m["kind"] = "cutwater|%s|%s|%s|%s|%s|%s" % (c0, c1 or c0, xa, xb, *(z or (0, 0)))
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = .22; b.inputs["IOR"].default_value = 1.33
    s_ = N.new("ShaderNodeSeparateXYZ"); L.new(_pos(N, L), s_.inputs[0])
    col = ramp(N, L, _map(N, L, s_.outputs[0], xa, xb, 0, 1), ((0, c0), (1, c1 or c0)))
    cloud = _map(N, L, _noise(N, L, _pos(N, L), .5, 4, .8), .3, .7, .88, 1.12, True)
    if z:
        up = _map(N, L, s_.outputs[2], z[0], z[1], 0, 1)
        beam = _map(N, L, _noise(N, L, _pos(N, L, .8, .8, .16), 1.0, 2, .5), .36, .74, 0, 1, True)
        light = _calc(N, L, "ADD", _calc(N, L, "MULTIPLY", _calc(N, L, "POWER", up, 1.6), 1.25), .55)
        light = _calc(N, L, "ADD", light, _calc(N, L, "MULTIPLY", _calc(N, L, "MULTIPLY", beam, up), .42))
        light = _calc(N, L, "MULTIPLY", light, cloud)
        L.new(_map(N, L, up, .25, 1, 1, 1 - clear, True), b.inputs["Alpha"])
    else:
        streak = _map(N, L, _noise(N, L, _pos(N, L, .35, 1, .8), 1.6, 3, .8), .3, .7, .9, 1.12, True)
        light = _calc(N, L, "MULTIPLY", streak, cloud)
    v = N.new("ShaderNodeVectorMath"); v.operation = "SCALE"
    L.new(col, v.inputs[0]); L.new(light, v.inputs["Scale"]); L.new(v.outputs[0], b.inputs["Base Color"])
    return bump(m, 1.4, .08)


TREES = next(p for p in (os.path.join(HERE, "trees.blend"), "/tmp/tm/trees.blend") if os.path.isfile(p))
with bpy.data.libraries.load(TREES) as (a_, b_):
    b_.meshes = [n for n in a_.meshes if n in ("plane", "willow", "olive")]


def real_tree(kind, x, y, z, h, wide=1.0):
    o = bpy.data.objects.new(kind, bpy.data.meshes[kind])
    o.location, o.rotation_euler, o.scale = (x, y, z - .03 * h), (0, 0, rnd.uniform(0, 6.28)), (h * wide, h * wide, h)
    S.collection.objects.link(o)


def soft(f):
    """what gets no drawn lines: plants and people"""
    def g(*a, **k):
        n = set(S.collection.objects)
        f(*a, **k)
        for o in S.collection.objects:
            if o not in n:
                o.pass_index = 1
    return g


_who = who


def who(name, *a):
    """v10: the child without the hand of the man who stands beside it in the source file"""
    all_ = _LIB.setdefault("people", list(glb(B1 + "people.glb")))
    if name == "child":
        _LIB["people"] = [p for p in all_ if "C99A7B" not in p[0]]
    _who(name, *a)
    _LIB["people"] = all_


leaves, reed, who, bike = map(soft, (leaves, reed, who, bike))
DATA = next(p for p in (os.path.join(HERE, "..", "Data"), "/home/user/bergamaprojectscripts/kit/Data") if os.path.isdir(p))
SCENE = json.load(open(os.path.join(DATA, "water_seasons_scene_v1.json"), encoding="utf-8"))
CAN = "/mnt/project-files/canopy_slim_2026-12-23/old_shapes_v2_20dd/canopies_db_shapes_%d.json"
Y0, Y1, TOP, BASE = 0.0, 28.0, 49.46, float(os.environ.get("BASE", -13))                          # front and back of the slice, level 0 = the terrace, underside of the drawn earth
AZD, ELD = float(os.environ.get("AZ", 9)), float(os.environ.get("EL", 22))
AZ, EL = math.radians(AZD), math.radians(ELD)                         # the view: 20 degrees from the front, 30 degrees above the horizon
X_STEP = 100.0                                                      # upper edge of the stone steps

# ---- ground line: left part level, right part = the real cut, mirrored
real = [(X_STEP + 65.73 - x, z - TOP) for x, z in [(13.0, 50.11)] + SCENE["ground"] if 13.0 <= x <= 65.73][::-1]
XW = 0.0                                                            # west end: croplands (the lab stands between road and pavings, Aras 25 Dec 09:12 UTC)
LINE = [(XW, 0.0), (27.6, 0.0)] + real
XE = LINE[-1][0]


def earth(h):
    """the cut faces: one plain tone, no picture"""
    m = bpy.data.materials.new("earth")
    m.use_nodes = True
    e = m.node_tree.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value = lin(h)
    m.node_tree.links.new(e.outputs[0], m.node_tree.nodes["Material Output"].inputs[0])
    return m


RIV = json.load(open(os.path.join(DATA, "water_river15_v9.json"), encoding="utf-8"))
sm = lambda *k: sum(sum(RIV[i]) for i in k)
OWN, TOWN, TAKE, BACK = sm("f_stream", "f_store"), sm("f_town"), sm("fill", "f_stream"), sm("r_store")
FIELD = OWN + TOWN
HELD = {"Buildings": 13422, "Pavings": 50400, "Quays": 14500}
PW = 11 / FIELD / 4.85                                              # m of pipe width for 1 m3 a year, 4.85 mm on the sheet = 1 m
ZP, BED, KA = -9.6, -3.38, 1.5 / 1000
ST = (("Buildings", 43.5, 67, -1.15), ("Pavings", 71.5, 84.0, -1.35), ("Quays", 95.2, 101.2, -2.05))
DEP = {n: HELD[n] * KA / (b - a) / .9 for n, a, b, _ in ST}         # at most 90 % full
LABT = (43.5, 59.5, -3.0, -6.8)                                     # the vessels of the lab
C_ST, C_SEL, C_ENR, C_TOWN = "46647A", "9ABAC8", "7D8766", "DDE4E7"


def face(P, holes, m, y=0.0):
    """flat piece of the cut with openings"""
    c = bpy.data.curves.new("f", "CURVE"); c.dimensions, c.fill_mode = "2D", "BOTH"
    for q in [P] + holes:
        s_ = c.splines.new("POLY"); s_.points.add(len(q) - 1); s_.use_cyclic_u = True
        for p, (x, z) in zip(s_.points, q):
            p.co = (x, z, 0, 1)
    c.materials.append(m)
    o = bpy.data.objects.new("f", c); o.rotation_euler = (math.pi / 2, 0, 0); o.location.y = y
    S.collection.objects.link(o)


box = lambda a, b, z0, z1: [(a, z0), (b, z0), (b, z1), (a, z1)]
T_ = .3                                                             # wall


from shapely.geometry import LineString, Polygon, box as sbox
from shapely.ops import unary_union
INNER, OUTER, TANKS = [], [], []                                    # water spaces of the pipes with their colour; everything with its wall; stores


def slice_(g, m, y0, y1):
    """a flat shape of the cut, y0 to y1 deep"""
    for p in getattr(g, "geoms", [g]):
        if p.geom_type != "Polygon" or p.area < 1e-3:
            continue
        c = bpy.data.curves.new("s", "CURVE"); c.dimensions, c.fill_mode, c.extrude = "2D", "BOTH", (y1 - y0) / 2
        for q in [p.exterior] + list(p.interiors):
            q = list(q.coords)[:-1]
            s_ = c.splines.new("POLY"); s_.points.add(len(q) - 1); s_.use_cyclic_u = True
            for a, (x, z) in zip(s_.points, q):
                a.co = (x, z, 0, 1)
        c.materials.append(m)
        o = bpy.data.objects.new("s", c); o.rotation_euler = (math.pi / 2, 0, 0); o.location.y = (y0 + y1) / 2
        S.collection.objects.link(o)


def tank(a, b, z1, z0, m, cols, baffles=False, D=5.0):
    """store: open where the block is cut, columns, water to 90 %"""
    k = mat("D9D6CF", .85, .04)
    F_ = .3
    for q in ((a, F_, z0 - .1, b, D, z0), (a, F_, z1, b, D, z1 + .1), (a - .1, F_, z0, a, D, z1), (b, F_, z0, b + .1, D, z1), (a, D, z0, b, D + .1, z1)):
        cube(*q, k)
    wl = z1 - .1 * (z1 - z0) if not baffles else z1 - .5
    TANKS.append(sbox(a, z0, b, z1)); OUTER.append(sbox(a - T_, z0 - T_, b + T_, z1 + T_))
    cube(a, Y0 + .12, z0, b, D, wl - .03, m); cube(a, Y0 + .1, wl - .03, b, D, wl, open_water("8FB9C4", .6, .5))
    for i in range(1, cols):
        x = a + (b - a) * i / cols
        if baffles:
            cube(x - .1, Y0 - .04, *((z0 + .9, x + .1, D, z1) if i % 2 else (z0, x + .1, D, wl - .9)), CUT)
        else:
            for y in (.45, 2.8):
                rod((x, y, z0), (x, y, z1), .16, .16, k, 16)
    l = bpy.data.lights.new("l", "AREA"); l.shape, l.size, l.size_y, l.energy = "RECTANGLE", b - a, 1, 9 * (b - a)      # daylight reaches the air above the water
    o = bpy.data.objects.new("l", l); o.location = ((a + b) / 2, D / 2, z1 - .02); S.collection.objects.link(o)


def tube(P, w, m, r=2.4, f0=0, f1=0):
    """pipe cut open along its length: soft bends, flared ends"""
    P, C = [np.array(p, float) for p in P], []
    C.append(P[0])
    for a, b, c in zip(P, P[1:], P[2:]):
        u, v = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b)
        k = min(r, np.linalg.norm(a - b) * .9, np.linalg.norm(c - b) * .9)
        s_, e = b + u * k, b + v * k
        C += [s_ * (1 - t) ** 3 + 3 * (b + u * k * .45) * t * (1 - t) ** 2 + 3 * (b + v * k * .45) * t * t * (1 - t) + e * t ** 3 for t in np.linspace(0, 1, 30)]
    C.append(P[-1])
    C = np.array(C); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    t = np.linspace(0, l[-1], max(60, int(l[-1] / .1)))
    X = np.c_[np.interp(t, l, C[:, 0]), np.interp(t, l, C[:, 1])]
    G = np.gradient(X, axis=0); G /= np.linalg.norm(G, axis=1)[:, None]; M = np.c_[-G[:, 1], G[:, 0]]
    R = w / 2 + f0 * np.exp(-t / max(.15, f0 * .9)) + f1 * np.exp(-(l[-1] - t) / max(.15, f1 * .9))
    for L_, k in ((INNER, 0), (OUTER, .17)):
        g = unary_union([Polygon([X[i] + M[i] * (R[i] + k), X[i + 1] + M[i + 1] * (R[i + 1] + k), X[i + 1] - M[i + 1] * (R[i + 1] + k), X[i] - M[i] * (R[i] + k)]).buffer(.002) for i in range(len(X) - 1)])
        L_.append((g, m) if k == 0 else g)


def filt(x, z):
    """filter: a chamber on the pipe with screens in the water"""
    INNER.append((sbox(x - .8, z - 1.0, x + .8, z + 1.0), cut_water(C_ST))); OUTER.append(sbox(x - .97, z - 1.17, x + .97, z + 1.17))
    for q in (-.4, 0, .4):
        cube(x + q - .05, Y0 - .02, z - 1.0, x + q + .05, .2, z + 1.0, mat("F2F1ED", .7))


def under():
    """stores, lab vessels and pipes"""
    ws = cut_water(C_ST)
    for n, a, b, z in ST:
        tank(a, b, z, z - DEP[n], cut_water(C_ST, z=(z - DEP[n], z - .1 * DEP[n])), max(2, round((b - a) / 2.3)))
    B0, B1, BT, BB = LABT
    tank(B0, B1, BT, BB, cut_water(C_ENR, C_ST, B0 + 3, B1 - 2, (BB, BT - .5), .12), 7, True)
    for x, z in ((107.4, -5.2), (131, -6.2), (65, ZP)):
        filt(x, z)
    q = -2.05 - DEP["Quays"]
    tube([(97.2, q + .05), (97.2, ZP), (56.9, ZP), (56.9, BB + .05)], OWN * PW, ws, f0=.3)
    for x, z, w in ((63, -1.15 - DEP["Buildings"], 3 / 4.85), (77.8, -1.35 - DEP["Pavings"], 4 / 4.85)):
        tube([(x, z + .05), (x, ZP), (x - 3.5, ZP)], w, ws, 2.4, f0=.25)
    tube([(113, BED + .03), (113, -5.2), (101.15, -5.2)], TAKE * PW, cut_water(C_ST, C_SEL, 103, 112), 2.4, f0=.7)
    tube([(86.7, zat(86.7) + .05), (86.7, -3.9), (83.95, -3.9)], .5, cut_water(C_ST, C_SEL, 84, 86.6), 2.4, f0=.35)
    tube([(100.1, q + .05), (100.1, ZP + .3), (131, ZP + .3), (131, BED + .03)], max(.4, BACK * PW), ws, 2, f0=.25, f1=.25)
    tube([(XW - .3, ZP), (52.8, ZP), (52.8, BB + .05)], TOWN * PW, cut_water(C_TOWN), 2.4)
    tube([(B0 + .05, -4.9), (20, -4.9), (20, .05)], FIELD * PW, cut_water(C_ENR), 3.4)


def ground():
    E, ink = paper("earth"), paper("wall")
    under()
    G = [(XW, 0.0)] + [p for p in LINE if p[0] > XW]
    earth_ = Polygon(G + [(XE, BASE), (XW, BASE)])
    lid = Polygon([p for p in G if p[0] >= 27.6] + [(x, z - .4) for x, z in G[::-1] if x >= 27.6])      # what lies on the earth: road, paving, bed
    wet, dry = unary_union([g for g, _ in INNER]), unary_union(TANKS)
    room = unary_union([wet, dry])
    wall = unary_union(OUTER + [lid]).intersection(earth_).difference(room)
    slice_(wall, ink, Y0 - .05, .3)
    pipes = unary_union(OUTER).intersection(earth_)
    ring = lambda g: [[list(map(list, q.coords)) for q in [p.exterior] + list(p.interiors)] for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon"]
    json.dump({"wall": ring(pipes), "room": ring(room.intersection(earth_))}, open(OUT_[:-4] + "_cut.json", "w"))      # the drawing sets their lines
    slice_(earth_.difference(unary_union([wall, room])), E, Y0, .3)
    done = dry
    for g, m in INNER:                                             # water in the pipes, each piece once
        slice_(g.difference(done).intersection(earth_), m, Y0 + .1, .3); done = unary_union([done, g])
    mesh([(XE, Y0, LINE[-1][1]), (XE, Y1, LINE[-1][1]), (XE, Y1, BASE), (XE, Y0, BASE)], [(0, 1, 2, 3)], E)
    z = LINE[-1][1]
    mesh([(XE + .02, Y0, z), (XE + .02, Y1, z), (XE + .02, Y1, z - .4), (XE + .02, Y0, z - .4)], [(0, 1, 2, 3)], ink)


def top(x0, x1, m, dz=0.0):
    """surface between x0 and x1 on the ground line"""
    P = [(x0, float(np.interp(x0, *zip(*LINE))))] + [p for p in LINE if x0 < p[0] < x1] + [(x1, float(np.interp(x1, *zip(*LINE))))]
    n = len(P)
    return mesh([(x, y, z + dz) for y in (Y0, Y1) for x, z in P], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], m)


zat = lambda x: float(np.interp(x, *zip(*LINE)))

GH = (11.8, 9.6, 14.0, 17.7)                                          # greenhouse: x, y of its corner, width of its two bays, length (masterplan 125); eaves 3.0, ridge 4.5 m assumed


def greenhouse():
    x0, y0, w, l = GH
    g, f = mat("DCE8EC", 0.05, 0, None, 0.22), mat("F4F4F1", 0.5)
    b, y1, E_, R_ = w / 2, y0 + l, 3.0, 4.5
    G = []
    for x in np.arange(x0 + .9, x0 + w - .4, 1.22):
        cube(x - .32, y0 + .5, 0, x + .32, y1 - .5, .3, mat("BCA88C", 1))
        for y in np.arange(y0 + .7, y1 - .6, .5):
            for _ in range(26):
                G.append((x + rnd.gauss(0, .16), y + rnd.gauss(0, .16), rnd.uniform(.35, 1.75)))
    for i, c in enumerate(("7F9160", "93A06C")):
        leaves(G[i::2], 0.13, mat(c, 0.8))
    for i in (0, 1):
        a, m, e = x0 + i * b, x0 + (i + .5) * b, x0 + (i + 1) * b
        mesh([(a, y0, 0), (e, y0, 0), (e, y0, E_), (m, y0, R_), (a, y0, E_)], [(0, 1, 2, 3, 4)], g)
        mesh([(a, y1, 0), (e, y1, 0), (e, y1, E_), (m, y1, R_), (a, y1, E_)], [(0, 1, 2, 3, 4)], g)
        mesh([(a, y0, E_), (m, y0, R_), (m, y1, R_), (a, y1, E_), (e, y0, E_), (e, y1, E_)], [(0, 1, 2, 3), (1, 4, 5, 2)], g)
        for y in np.linspace(y0, y1, 7):
            for p, q in (((a, 0), (a, E_)), ((e, 0), (e, E_)), ((a, E_), (m, R_)), ((m, R_), (e, E_))):
                rod((p[0], y, p[1]), (q[0], y, q[1]), .06, .06, f)
        for x, z in ((a, E_), (m, R_), (e, E_)):
            rod((x, y0, z), (x, y1, z), .07, .07, f)
        for x in np.linspace(a, e, 5)[1:-1]:
            rod((x, y0, 0), (x, y0, R_ - abs(x - m) / (b / 2) * (R_ - E_)), .045, .045, f)
        rod((a, y0, E_), (e, y0, E_), .05, .05, f)
    for x in (x0, x0 + w):
        mesh([(x, y0, 0), (x, y1, 0), (x, y1, E_), (x, y0, E_)], [(0, 1, 2, 3)], g)


def croplands():
    top(XW, 27.6, mat("BCA88C", 1, 0.12, None, 1, 1.5), 0.02)
    G = []
    for x in np.arange(12.2, 27.2, 1.5):
        for y in np.arange(Y0 + .15, GH[1] - .8, 0.55):
            for _ in range(42):
                q = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized() * rnd.uniform(0.55, 1)
                G.append((x + q.x * .42, min(Y1, max(Y0, y + q.y * .33)), 0.52 + q.z * .42))
    for i, c in enumerate(("93A06C", "7F9160", "A8B386")):
        leaves(G[i::3], 0.12, mat(c, 0.8))
    W = [(x + rnd.gauss(0, .3), rnd.uniform(Y0, GH[1] - .8), rnd.uniform(.75, 1.0)) for x in np.arange(12.2, 27.2, 1.5) for _ in range(45)]
    leaves(W, 0.10, mat("FFFDF8", 1))
    for x in (2.8, 8.0):
        for y in np.arange(2.6, 28, 5.6):
            real_tree("olive", x, y, 0, 4.6 + rnd.uniform(-.3, .4), 1.05)


def road():
    top(27.6, 28.4, mat("8D9A62", 0.95, 0.2, None, 1, 6), 0.03)
    top(28.4, 34.8, mat("9A9996", 0.95, 0.06, None, 1, 3), 0.01)
    for y in np.arange(0.6, 28, 3.0):
        cube(31.52, y, zat(31.6), 31.68, y + 1.5, zat(31.6) + 0.03, mat("F1EDE8"))
    top(34.8, 35.05, mat("E4DFD4"), 0.12)
    top(35.05, 37.4, mat("C2B3A6", 0.9, 0.06), 0.06)
    for y in (5, 17):
        bike(36.2, y, zat(36.2) + 0.06, 0)


def house(x0, x1, bx, by, file=HOUSE):
    """a piece of the building, cut on the front face of the slice"""
    top(37.4, X_STEP, mat("CDC5B7", 0.85, 0.05, (0.9, 0.45), 1, 2), 0.05)
    G0 = zat((x0 + x1) / 2) + .05
    LOOK = (("Cam", "CFDBE4", 0.05, 0.25), ("Glass", "CFDBE4", 0.05, 0.25), ("ROOF", "D9C2A4", 0.8, 1), ("Wood", "D3BFA9", 0.7, 1), ("Timber", "D3BFA9", 0.7, 1), ("Steel", "A8A9A5", 0.5, 1), ("Aluminium", "A8A9A5", 0.5, 1), ("Ahşap", "D3BFA9", 0.7, 1), ("Çelik", "A8A9A5", 0.5, 1), ("Metal", "A8A9A5", 0.5, 1), ("Deri", "B9A38D", 0.7, 1), ("Dokuma", "A2B6B5", 0.9, 1))
    for n, V, F in glb(file):
        if n.startswith("SITE"):
            continue
        V = V + (x0 - bx, Y0 - by, G0)
        c = V[F]
        k = F[(c[..., 0].max(1) > x0) & (c[..., 0].min(1) < x1) & (c[..., 1].max(1) > Y0) & (c[..., 1].min(1) < Y1)]
        if not len(k) or (n.startswith("OBJECT__Boya") and len(F) > 1e5):
            continue
        l = next((v for v in LOOK if v[0] in n), ("", "EFEDE8", 0.85, 1))
        i, inv = np.unique(k, return_inverse=True)
        o = mesh(V[i], inv.reshape(-1, 3), mat(l[1], l[2], 0, None, l[3]))
        o.data.materials.append(CUT)
        b = bmesh.new(); b.from_mesh(o.data)
        bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4)
        for p, q in (((0, Y0, 0), (0, -1, 0)), ((x0, 0, 0), (-1, 0, 0)), ((x1, 0, 0), (1, 0, 0)), ((0, Y1, 0), (0, 1, 0)), ((0, 0, G0 + .001), (0, 0, -1))):
            r = bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=p, plane_no=q, clear_outer=True)
            if q[1] == -1 and l[3] == 1 and len(F) < 12000:
                e = [g for g in r["geom_cut"] if isinstance(g, bmesh.types.BMEdge)]
                if e:
                    for f in bmesh.ops.triangle_fill(b, edges=e, use_beauty=False, use_dissolve=False, normal=q)["geom"]:
                        if isinstance(f, bmesh.types.BMFace):
                            f.material_index = 1
        b.to_mesh(o.data); b.free()


def canopy(c, x, y):
    P = []
    for f in (1, 2):
        d = json.load(open(CAN % f, encoding="utf-8"))
        P += [e for e in d["elements"] if e["c"] == c and e["t"] != "plate"]
    A = np.vstack([np.array(e["v"], float)[:, :3] for e in P])
    m0 = A[:, :2].mean(0)
    w, u = np.linalg.eigh((A[:, :2] - m0).T @ (A[:, :2] - m0))
    if np.linalg.det(u) < 0:
        u[:, 0] *= -1
    B = (A[:, :2] - m0) @ u
    c0, z0 = (B.min(0) + B.max(0)) / 2, A[:, 2].min()
    M = {"glass": mat("CFDBE4", 0.03, 0, None, 0.35), "white": mat("FAF9F7", 0.6), "timber": mat("D3BFA9", 0.7)}
    for e in P:
        v = np.array(e["v"], float)[:, :3]
        q = np.c_[(v[:, :2] - m0) @ u - c0 + (x, y), v[:, 2] - z0 + 0.05 + zat(x)]
        o = mesh(q, e["p"], next((M[k] for k in M if k in e["m"]), mat("B9B8B4", 0.5)))
    print("canopy", c, np.ptp(B, 0), np.ptp(A[:, 2]))


def river_bank(xa, xb, zb):
    """open earth with half buried stones in groups, tufts and small bushes; the bank Aras accepted for the stream edge blocks (25 Dec, 17:52 UTC), numbers from BANK_RECIPE_boulders_and_earth.md"""
    r_ = np.random.default_rng(11)
    G = r_.random((60, 60))

    def soft_(x, y, s, k=0):
        """soft noise from 0 to 1, s = size in m"""
        u, v = np.asarray(x) / s + 7.3 + k, np.asarray(y) / s + 3.1 + k
        i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u - i, v - j
        a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b); g = lambda p, q: G[p % 60, q % 60]
        return (g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b

    st, x0 = .14, xa - 1.6
    X, Y = np.arange(x0, xb + 1e-6, (xb - x0) / round((xb - x0) / st)), np.linspace(Y0, Y1, int((Y1 - Y0) / st) + 1)
    XX, YY = np.meshgrid(X, Y, indexing="ij")
    base = np.array([zat(x) for x in X])[:, None]
    foot = np.clip((XX - x0 - 1.1 * soft_(XX * 0, YY, 3.6, 5)) / 1.7, 0, 1)       # the foot runs out into the water in a waving line
    foot = np.where(XX >= xa - .05, np.maximum(foot, np.clip((1.6 - YY + Y0) / .8, 0, 1)), foot)      # at the cut the earth meets the cut line
    lift = .42 * foot * np.clip((xa + 2.4 - XX) / 2.4, 0, 1) * np.clip((YY - Y0) / 1.2, 0, 1)
    rough = .5 * (soft_(XX, YY, 1.9) - .5) + .2 * (soft_(XX, YY, .8, 2) - .5) + .05 * r_.random(XX.shape)
    Z = base + .01 + lift + np.maximum(rough, -.12) * np.clip((xb - XX) / .8, 0, 1) * foot * np.clip((YY - Y0) / 1.2, 0, 1)
    Z = np.where(foot <= 0, zb - .05, Z)
    n, m = XX.shape
    ix = lambda i, j: i * m + j
    F = [(ix(i, j), ix(i + 1, j), ix(i + 1, j + 1), ix(i, j + 1)) for i in range(n - 1) for j in range(m - 1)]
    zc = Z.ravel(); wet = np.array([zc[list(f)].mean() < zb + .32 for f in F])
    V = np.c_[XX.ravel(), YY.ravel(), zc]
    F = np.array(F)
    mesh(V, F[~wet], mat("8E7C62", 1, .22, None, 1, 5), True); mesh(V, F[wet], mat("6B6148", .8, .18, None, 1, 5), True)
    at = lambda x, y: float(Z[min(n - 1, max(0, int(round((x - x0) / (X[1] - X[0]))))), min(m - 1, max(0, int(round((y - Y0) / (Y[1] - Y[0])))))])
    Q = np.load(next(p for p in (os.path.join(HERE, "bank_stones_v1.npz"), os.path.join(DATA, "bank_stones_v1.npz")) if os.path.isfile(p)))
    R = Q["r"]
    K = [mat(h, .9, .1, None, 1, 4) for h in ("A39C8F", "A5967F", "8B857A")]
    got, B = 0, [([], [], []) for _ in K]
    put_ = []
    A_ = (xb - x0) * (Y1 - Y0)
    for size, dens, share in ((.95, .10, 1), (.70, .26, 1), (.50, .42, 1), (.34, .60, .97), (.22, .85, .93), (.13, 1.8, .85), (.075, 5.0, .70)):
        pool = np.argsort(np.abs(np.log(R / size)))[:9]
        for _ in range(int(dens * A_)):
            for _t in range(12):
                x, y = r_.uniform(x0 + .3, xb - .25 - size * .7), r_.uniform(Y0 + size * .6 + .05, Y1 - size * .4)
                grp = soft_(x, y, 3.4, 9) + .22 * np.clip((xa + 1.4 - x) / 2, -.4, 1) > .66       # groups, denser at the water
                if (r_.random() < share) == grp and at(x, y) > zb - .02 - size * .3 and all((x - p) ** 2 + (y - q) ** 2 > (.72 * (size + s)) ** 2 for p, q, s in put_):
                    break
            else:
                continue
            put_.append((x, y, size)); got += 1
            i = int(r_.choice(pool)); a, z = r_.uniform(0, 2 * math.pi), size * r_.uniform(.85, 1.15)
            v = Q["v%d" % i] * z; c, s = math.cos(a), math.sin(a)
            v = np.c_[v[:, 0] * c - v[:, 1] * s, v[:, 0] * s + v[:, 1] * c, v[:, 2] * .9] + (x, y, at(x, y) - z * .02)
            k = int(r_.choice(3, p=(.5, .25, .25)))
            B[k][0].append(v); B[k][1].append(Q["f%d" % i].astype(int) + sum(len(q) for q in B[k][0][:-1]))
    for (v, f, _), k in zip(B, K):
        mesh(np.vstack(v), np.vstack(f), k)
    P = []
    for _ in range(70):                                            # tufts and small bushes in the earth between the stones
        x, y = r_.uniform(xa + .9, xb - .2), r_.uniform(Y0 + .3, Y1 - .3)
        if all((x - p) ** 2 + (y - q) ** 2 > (s * .9) ** 2 for p, q, s in put_ if s > .2):
            if _ % 3:
                reed(x, y, at(x, y) - .03, 16, .16, .42, ("8D9A62", "A3AE7C"))
            else:
                P += [(x + r_.normal(0, .15), y + r_.normal(0, .15), at(x, y) + abs(r_.normal(0, .12)) + .04) for _i in range(70)]
    for i, c in enumerate(("8D9A62", "A3AE7C")):
        leaves(P[i::2], .07, mat(c, .9), .4)
    for _ in range(26):                                            # reeds only at the water line, in two groups
        reed(xa - .9 + r_.uniform(-.5, .4), (7.5 if _ % 2 else 21) + r_.normal(0, 1.1), zb, 30, .3, 1.5, ("9CA873", "8A9A62"))
    print("bank: %d stones" % got)


def water_mat():
    """stand-in for the ONE water of all renders (picked by Aras 25 Dec, 21:43 UTC); the real one is made in Octane, found by the names of the objects"""
    m = bpy.data.materials.get("water_one") or bpy.data.materials.new("water_one"); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*(((int("334546"[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (0, 2, 4)), 1)
    p.inputs["Roughness"].default_value = .06; p.inputs["IOR"].default_value = 1.33
    return m


def water_body(name, P, y_, bottom, top_):
    """closed body with a flat top: P = outline (x, y) counter-clockwise, y_ = lines across the flow, heights as functions of y"""
    b_ = bmesh.new(); Q = []
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
        t = [0] + sorted((y - y0) / (y1 - y0) for y in y_ if y1 != y0 and 1e-4 < (y - y0) / (y1 - y0) < 1 - 1e-4)
        Q += [(x0 + (x1 - x0) * k, y0 + (y1 - y0) * k) for k in t]
    U, D = [b_.verts.new((x, y, top_(y))) for x, y in Q], [b_.verts.new((x, y, bottom(y))) for x, y in Q]
    b_.faces.new(U); b_.faces.new(D[::-1])
    for i in range(len(Q)):
        j = (i + 1) % len(Q); b_.faces.new((D[i], D[j], U[j], U[i]))
    bmesh.ops.triangulate(b_, faces=b_.faces); bmesh.ops.recalc_face_normals(b_, faces=b_.faces)
    assert all(e.is_manifold for e in b_.edges), name
    me = bpy.data.meshes.new(name); b_.to_mesh(me); b_.free(); me.materials.append(water_mat())
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o)
    return o


def river():
    bed0, bed1 = X_STEP + 65.73 - 60.18, X_STEP + 65.73 - 25.06
    top(X_STEP, bed0, mat("EDE8DE", 0.85, 0.04, (1.2, 0.5), 1, 2), 0.02)
    top(bed0, bed1, mat("B9B5AB", 0.9, 0.08, (3.0, 3.0), 1, 1.2), 0.01)
    x2 = X_STEP + 65.73 - 19.46
    top(x2, XE, mat("CDC5B7", 0.85, 0.05, (0.9, 0.45), 1, 2), 0.02)
    zb = SCENE["bed"] - TOP
    a, b = bed0 - 0.02, bed1 + 0.3
    water_body("water_river", [(a, Y0 - .03), (b, Y0 - .03), (b, Y1), (a, Y1)], [], lambda y: zb - .02, lambda y: zb + .15)
    json.dump({"water_river": {"moves": True, "flow": [0, -1], "x": [a, b], "y": [Y0 - .03, Y1], "depth": .15, "bed_z": zb}}, open(os.path.splitext(OUT)[0] + "_water.json", "w"), indent=1)
    river_bank(bed1, x2, zb)
    # stone rows with people, children in the water
    for i, (x, y) in enumerate(((101.2, 4), (101.2, 5), (102.0, 9.5), (102.9, 14), (102.9, 14.9), (101.2, 19), (102.0, 23.5), (102.0, 24.4), (103.8, 7.2))):
        sitter(i, x, y)
    for n, dx, y, t in (("child", 4, 5, 40), ("child", 5.2, 5.9, 200), ("woman_wait", 3.2, 7.2, 60), ("child", 8.5, 12, 120), ("man_pockets", 10, 13.4, 90), ("child", 11, 12.6, -60), ("child", 14, 21, 10),
                        ("child", 15.2, 20.2, 130), ("woman_walk", 19, 9, 0), ("child", 20, 9.6, 20), ("man_walk2", 23, 18, 90)):
        who(n, bed0 + dx, y, zb + .02, t)


SIT = ((1.32, -5.3), (1.32, -4.45), (0.42, 4.6), (0.42, -9.3), (2.22, 6.7), (2.22, 7.45), (0.42, 9.6), (2.22, -8.1))


def sitter(i, x, y):
    sx_, sy_ = SIT[i % len(SIT)]
    P = []
    for n, V, F in _LIB.setdefault("people", list(glb(B1 + "people.glb"))):
        c = V[F].mean(1)
        k = F[np.hypot(c[:, 0] - sx_, c[:, 1] - sy_) < 0.6]
        if len(k):
            P.append((n, V, k))
    if not P:
        return
    lo = min(V[np.unique(k)][:, 2].min() for _, V, k in P)
    for n, V, k in P:
        j, inv = np.unique(k, return_inverse=True)
        mesh(V[j] + (x + .45 - sx_, y - sy_, zat(x + .75) + .02 - lo), inv.reshape(-1, 3), mat(n.split("__")[1].split("_")[0], 0.8))


ground()
croplands()
greenhouse()
road()
LAB = "/mnt/project-files/final_review_2026-12-23/tools/models/n6_v122/n6.glb"
house(43.5, 67.0, 98.0, float(os.environ.get("LY", -16)), LAB)        # the lab wing of the Research + Education Centre, real model
canopy(int(os.environ.get("CN", 14)), 90.6, float(os.environ.get("CY", 16.5)))
river()
for x, y, h, w in ((74.2, 24.0, 10.5, 9.5), (81.0, 25.5, 9.5, 8.5), (77.0, 15.5, 9.8, 8.8), (73.4, 6.0, 8.0, 7.0), (40.2, 25.0, 9.0, 7.6), (40.2, 15.5, 8.4, 7.2), (40.2, 6.5, 7.8, 6.6), (148.6, 24.0, 10.5, 9.0), (148.2, 13.0, 9.6, 8.4), (147.6, 4.0, 8.4, 7.2)):
    real_tree("willow" if x > 140 else "plane", x, y, zat(x), h, .8 if x > 140 else 1.35)
for n, x, y, t in (("man_walk", 73, 9, 0), ("woman_walk", 78.5, 6, 90), ("man_pockets", 82, 11, 40), ("woman_wait", 82.8, 11.4, -30), ("man_walk2", 84.5, 20, 90), ("child", 85, 19.4, 90), ("woman_walk", 98, 8, 180), ("man_pockets", 91, 5, 0),
                   ("woman_wait", 92, 5.4, 0), ("woman_walk", 93.5, 17, 20), ("man_walk", 95, 11, 90), ("child", 95.8, 11.4, 90), ("woman_walk", 97.5, 22, 0), ("man_walk", 150, 9, 0), ("woman_walk", 150.6, 17, 180), ("woman_wait", 68.6, 9.0, 0),
                   ("man_pockets", 41.6, 12, 0), ("man_walk", 36.4, 22, 0), ("woman_walk", 80.5, 2.5, 90), ("child", 81.3, 2.8, 90)):
    who(n, x, y, zat(x) + 0.05, t)
bike(74.0, 14.0, zat(74) + 0.05, 0)

d = Vector((math.sin(AZ) * math.cos(EL), -math.cos(AZ) * math.cos(EL), math.sin(EL)))
cam = bpy.data.cameras.new("c")
cam.type, cam.ortho_scale, cam.clip_end = "ORTHO", float(os.environ.get("ORTHO", 160)), 900
co = bpy.data.objects.new("c", cam)
co.location, co.rotation_euler = Vector(((XW + XE) / 2, 14, 0)) + d * 300, d.to_track_quat("Z", "Y").to_euler()
S.collection.objects.link(co); S.camera = co
s = bpy.data.lights.new("s", "SUN")
s.energy, s.angle, s.color = 4.2, math.radians(.6), (1, 0.95, 0.87)
so = bpy.data.objects.new("s", s)
so.rotation_euler = Vector((-0.62, -0.50, 0.72)).to_track_quat("Z", "Y").to_euler()
S.collection.objects.link(so)
w = S.world = bpy.data.worlds.new("w"); w.use_nodes = True             # photographed sky for the light and the reflections
e = w.node_tree.nodes.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(next(p for p in (os.path.join(HERE, "quarry_01_1k.hdr"), "/tmp/tx/quarry_01_1k.hdr") if os.path.isfile(p)))
w.node_tree.links.new(e.outputs[0], w.node_tree.nodes["Background"].inputs[0])
w.node_tree.nodes["Background"].inputs[1].default_value = float(os.environ.get("SKY", 1))
S.render.engine = "CYCLES"
S.cycles.device, S.cycles.samples, S.cycles.use_denoising = "CPU", 16 if LOW_ else int(os.environ.get("SPP", 72)), True
S.cycles.max_bounces, S.cycles.transparent_max_bounces = 6, 40
S.render.threads_mode, S.render.threads = "FIXED", 4
S.render.film_transparent = True
PXH = int(os.environ.get("PXH", 1400))
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 4200, PXH, 48 if LOW_ else int(os.environ.get("PCT", 100))
S.view_settings.view_transform = "AgX"
S.view_settings.look = "AgX - Medium High Contrast"
S.view_settings.exposure = float(os.environ.get("EXP", 0))
S.render.image_settings.file_format, S.render.image_settings.color_mode = "PNG", "RGBA"
S.render.filepath = OUT_
json.dump({"mid": [(XW + XE) / 2, 14, 0], "ortho": cam.ortho_scale, "az": AZD, "el": ELD, "px": [4200, PXH], "line": LINE}, open(OUT_[:-4] + ".json", "w"))
if os.environ.get("CROP"):                                          # a test piece: left, right, bottom, top from 0 to 1
    S.render.use_border = S.render.use_crop_to_border = True
    S.render.border_min_x, S.render.border_max_x, S.render.border_min_y, S.render.border_max_y = map(float, os.environ["CROP"].split(","))
if os.environ.get("BLEND"):                                         # only save the scene as a Blender file
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.environ["BLEND"], compress=True); print("RESULT saved"); sys.exit()
bpy.ops.render.render(write_still=True)
print("RESULT ok")
