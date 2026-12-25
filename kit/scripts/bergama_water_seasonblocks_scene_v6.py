# -*- coding: utf-8 -*-
"""bergama_water_seasonblocks_scene_v6.py (25 Dec 2026): real render, same materials, trees and light as bergama_water_longblock_scene_v8.py; one place four times, winter to autumn, and the croplands of the same season, for the water diagram (draft B2).
24 x 24 m, isometric 35.264 degrees, the same light and scale as the edge blocks. Below the ground one store is cut open; its water stands at the real level of
all stores at the end of the season (level_end_of_month in water_river15_v9.json, mean year); its depth is a drawing choice.
python bergama_water_seasonblocks_scene_v6.py NAME OUT.png [--low]     NAME = winter, spring, summer, autumn, crop_winter ... crop_autumn.   Needs bpy, trimesh, numpy.
B1 = unpacked edge_blocks/work/b1_seating_steps.zip (terrace of the site file, figures of the Archicad library); canopy 13 = canopy_slim_2026-12-23 (exact shapes)."""
import collections, json, math, os, random, sys
import bpy, bmesh
import numpy as np
import trimesh
from mathutils import Vector

B1, SLIM = "/tmp/b/b1/", "/mnt/project-files/canopy_slim_2026-12-23/old_shapes_v2_20dd/"
DATA = "/home/user/bergamaprojectscripts/kit/Data/"
NAME, OUT, LOW = sys.argv[1], os.path.abspath(sys.argv[2]), "--low" in sys.argv
rnd = random.Random(7)
H = 12.0
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
_M = {}


def lin(h):
    return [(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))] + [1]


def mat(h, rough=0.85, var=0.0, brick=None, alpha=1.0, scale=1.0):
    k = (h, rough, var, brick, alpha, scale)
    if k in _M:
        return _M[k]
    m = _M[k] = bpy.data.materials.new(str(len(_M)))
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(h)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Alpha"].default_value = alpha
    src = None
    if brick or var:
        co = N.new("ShaderNodeTexCoord")
    if brick:
        t = N.new("ShaderNodeTexBrick")
        a = np.array(lin(h)[:3])
        t.inputs["Color1"].default_value = [*(a * 0.90), 1]
        t.inputs["Color2"].default_value = [*np.clip(a * 1.08, 0, 1), 1]
        t.inputs["Mortar"].default_value = [*(a * 0.55), 1]
        t.inputs["Scale"].default_value = 1
        t.inputs["Brick Width"].default_value, t.inputs["Row Height"].default_value = brick
        t.inputs["Mortar Size"].default_value = 0.008
        r = N.new("ShaderNodeMapping")
        r.inputs["Rotation"].default_value[2] = math.pi / 2
        L.new(co.outputs["Object"], r.inputs[0])
        L.new(r.outputs[0], t.inputs["Vector"])
        src = t.outputs["Color"]
    if var:
        n = N.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = 8
        L.new(co.outputs["Object"], n.inputs["Vector"])
        mr = N.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.3, 0.7
        mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 1 - var, 1 + var
        L.new(n.outputs[0], mr.inputs[0])
        mx = N.new("ShaderNodeVectorMath")
        mx.operation = "SCALE"
        if src:
            L.new(src, mx.inputs[0])
        else:
            mx.inputs[0].default_value = lin(h)[:3]
        L.new(mr.outputs[0], mx.inputs["Scale"])
        src = mx.outputs[0]
    if src:
        L.new(src, b.inputs["Base Color"])
    return m


def mesh(V, F, m, smooth=False):
    me = bpy.data.meshes.new("m")
    me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in F])
    me.materials.append(m)
    if smooth:
        me.shade_smooth()
    o = bpy.data.objects.new("o", me)
    S.collection.objects.link(o)
    return o


def cube(x0, y0, z0, x1, y1, z1, m):
    V = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    return mesh(V, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], m)


CUT = mat("171614", 1.0)
_n = CUT.node_tree
_e = _n.nodes.new("ShaderNodeEmission")
_e.inputs[0].default_value = lin("171614")
_n.links.new(_e.outputs[0], _n.nodes["Material Output"].inputs[0])


def plate(x0, x1, z, m, y0=-H, y1=H, base=-3.0):
    """a strip of ground: thin coloured top on the black cut"""
    cube(x0, y0, base, x1, y1, z - 0.012, CUT)
    cube(x0 + 1e-3, y0, z - 0.012, x1, y1, z, m)


def glb(f):
    s = trimesh.load(f, process=False)
    for n in s.graph.nodes_geometry:
        t, g = s.graph[n]
        m = s.geometry[g].copy()
        m.apply_transform(t)
        yield n, np.c_[m.vertices[:, 0], -m.vertices[:, 2], m.vertices[:, 1]], np.asarray(m.faces)


_LIB = {}


def take(x, y, to, turn=0, r=0.55, src=("people",), size=1.0, z0=None, skip=()):
    """one figure or thing of the b1 scene, found by its place there, put to another place"""
    for f in src:
        if f not in _LIB:
            _LIB[f] = list(glb(B1 + f + ".glb"))
    P = []
    for f in src:
        for n, V, F in _LIB[f]:
            if any(k_ in n for k_ in skip):
                continue
            c = V[F].mean(1)
            k = F[np.hypot(c[:, 0] - x, c[:, 1] - y) < r]
            if len(k):
                i, inv = np.unique(k, return_inverse=True)
                P.append((n, V[i], inv.reshape(-1, 3)))
    if not P:
        print("FLAG nothing at", x, y)
        return
    lo = min(v[:, 2].min() for _, v, _ in P) if z0 is None else z0
    a = math.radians(turn)
    R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    for n, V, F in P:
        h = n.split("__")[1].split("_")[0]
        q = np.c_[(V[:, :2] - (x, y)) @ R.T * size + to[:2], (V[:, 2] - lo) * size + to[2]]
        mesh(q, F, mat(h if len(h) == 6 else "8E8A84", 0.8))


STAND = {"man_walk": (-8.75, -3.1), "woman_walk": (-8.1, 7.6), "man_pockets": (-3.55, 1.0), "woman_wait": (-2.95, 2.0), "woman_hurry": (-5.2, -8.6), "man_walk2": (-2.1, 9.55),
         "child": (-2.45, 8.95)}


def who(name, x, y, z, turn=0):
    take(*STAND[name], (x, y, z), turn, 0.45, skip=("C99A7B",) if name == "child" else ())      # C99A7B = skin of the man beside, whose hand hung in the air


def bike(x, y, z, turn=0):
    take(-6.75, 5.0, (x, y, z), turn, 1.05, ("things",))


def sit(x0, y0, dx=0, dy=0, dz=0):
    """somebody who sits on the steps of b1 stays on them"""
    for n, V, F in _LIB.setdefault("people", list(glb(B1 + "people.glb"))):
        c = V[F].mean(1)
        k = F[np.hypot(c[:, 0] - x0, c[:, 1] - y0) < 0.6]
        if len(k):
            i, inv = np.unique(k, return_inverse=True)
            mesh(V[i] + (dx, dy, dz), inv.reshape(-1, 3), mat(n.split("__")[1].split("_")[0], 0.8))


def leaves(P, size, m, up=0.4):
    """many small leaves at the points P"""
    V, F = [], []
    for p in P:
        a = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1) + up)).normalized()
        b = a.orthogonal().normalized()
        c = a.cross(b)
        t = rnd.uniform(0, 6.28)
        b, c = b * math.cos(t) + c * math.sin(t), c * math.cos(t) - b * math.sin(t)
        s = size * rnd.uniform(0.7, 1.3)
        n = len(V)
        p = Vector(p)
        V += [p - b * s, p + c * s * 0.45, p + b * s, p - c * s * 0.45]
        F.append((n, n + 1, n + 2, n + 3))
    return mesh(V, F, m)


def rod(a, b, r0, r1, m, n=7):
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    u = d.orthogonal().normalized()
    w = d.cross(u)
    V = [p + (u * math.cos(t) + w * math.sin(t)) * r for p, r in ((a, r0), (b, r1)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    return mesh(V, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n, 2 * n))], m, True)


GREEN = {"spring": ("B4C97F", "C3D596", "9DB56A"), "summer": ("8FA36A", "A3B47E", "7C9159"), "autumn": ("C08A4A", "D0A060", "A9743C")}
LAWN = {"winter": "9A9B78", "spring": "9DB06C", "summer": "8D9A62", "autumn": "A19A68"}
SEASON = NAME.split("_")[-1]


HERE = os.path.dirname(os.path.abspath(__file__))
LONG = next(p for p in (os.path.join(HERE, "bergama_water_longblock_scene_v8.py"), "/tmp/n/scene8.py") if os.path.isfile(p))
_s = open(LONG, encoding="utf-8").read()
exec(compile(_s[_s.index("def tex("):_s.index("def soft(")], LONG, "exec"))                      # materials, water, soil, tree models
for _m in bpy.data.meshes["plane"].materials:                       # the plane tree of the season
    h_ = _m.node_tree.nodes["HUE"].inputs
    if "Trunk" not in _m.name:
        h_["Hue"].default_value, h_["Saturation"].default_value, h_["Value"].default_value = {"spring": (.64, .66, 1.05), "summer": (.63, .62, .72), "autumn": (.49, .85, .85), "winter": (.5, .5, 1)}[SEASON]
if SEASON == "winter":                                              # the leaves are gone, the branches stay
    b = bmesh.new(); b.from_mesh(bpy.data.meshes["plane"])
    k = [n for n, m in enumerate(bpy.data.meshes["plane"].materials) if "Trunk" not in m.name]
    bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index in k], context="FACES")
    b.to_mesh(bpy.data.meshes["plane"]); b.free()


def tree(x, y, z, h, w):
    real_tree("plane", x, y, z, h, 1.3)


def reed(x, y, z, n, r, h=1.5, col=("A8A05A", "8E9450")):
    V, F = [], []
    for _ in range(n):
        a, d, t = rnd.uniform(0, 6.28), r * math.sqrt(rnd.random()), rnd.uniform(0, 3.14)
        p = Vector((x + d * math.cos(a), y + d * math.sin(a), z))
        hh = h * rnd.uniform(0.6, 1.1)
        q = p + Vector((rnd.gauss(0, .12), rnd.gauss(0, .12), hh))
        s = Vector((math.cos(t), math.sin(t), 0)) * 0.03
        k = len(V)
        V += [p - s, p + s, q]
        F.append((k, k + 1, k + 2))
    mesh(V, F, mat(col[n % 2], 0.9))


def canopy(cx, cy, z, c=13):
    """one canopy as built in the canopy file, turned along the river"""
    E = [e for f in (1, 2) for e in json.load(open(SLIM + "canopies_db_shapes_%d.json" % f, encoding="utf-8"))["elements"] if e["c"] == c]
    P = np.concatenate([np.array(e["v"], float)[:, :3] for e in E])
    from shapely.geometry import MultiPoint
    q = np.array(MultiPoint(P[:, :2]).minimum_rotated_rectangle.exterior.coords)
    d = max((q[1] - q[0], q[2] - q[1]), key=lambda v: np.hypot(*v))
    a = math.pi / 2 - math.atan2(d[1], d[0])
    R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    m0, lo = q[:4].mean(0), P[:, 2].min() + 0.3
    G = collections.defaultdict(lambda: ([], []))
    for e in E:
        v = np.array(e["v"], float)[:, :3]
        V, F = G["glass" if "glass" in e["m"] else "roof" if e["t"] == "roof" else "slat" if e["t"] == "slat" else "frame"]
        k = len(V)
        V.extend(np.c_[(v[:, :2] - m0) @ R.T + (cx, cy), v[:, 2] - lo + z])
        F.extend([i + k for i in p] for p in e["p"] if len(p) > 2)
    M = {"glass": mat("CFDBE4", 0.1, 0, None, 0.45), "roof": mat("F4F3EF", 0.7), "slat": mat("D3BFA9", 0.8), "frame": mat("B9B8B4", 0.6)}
    for k, (V, F) in G.items():
        mesh(V, F, M[k])


FLOOR, HIGH = 37.6, 7.4                                            # m: floor of the store, height of its room (drawing choice)
C_ST = "46647A"
LEVEL = json.load(open(DATA + "water_river15_v9.json", encoding="utf-8"))
SHARE = lambda month: LEVEL["level_end_of_month"][month - 1] / LEVEL["all_tanks_m3"]


try:
    import bergama_water_real_v1 as WR
except ImportError:
    import water_real as WR
W_ST = WR.waves(4, 5.0, .45, .10)                                   # still water in the store: long soft waves
W_RV = WR.waves(9, 2.4, .18, .22 if SEASON != "winter" else .30)   # ripples of the running stream


def underground(share):
    """earth down to the store; the room is open on both front faces"""
    E = paper("earth")
    z0, z1, a, b, xi, yi = FLOOR, FLOOR + HIGH, -11.2, 11.2, 5.0, -5.0
    cube(-H, yi, z0 - 0.8, xi, H, 46.81, E)                      # what stays solid
    cube(-H, -H, z0 - 0.8, H, H, z0, E)
    cube(-H, -H, z1, H, H, 46.8, E)
    cube(-H, -H, z0, a, yi, z1, E)
    cube(xi, b, z0, H, H, z1, E)
    zt = z0 + HIGH * share
    net = WR.picture("net_store", WR.light_net(W_ST, 7.0, 1.6))
    con = mat("C9C8C3", .85, .10, (2.4, 1.2), 1, 1.0)
    low = lambda q, k: (cube(*q[:5], min(q[5], zt), k), cube(*q[:2], zt, *q[3:], con) if q[5] > zt else None)
    wall = WR.lit(con, net, .30, .8, True, .72)
    for q in ((a, yi - .02, z0, xi, yi, z1), (xi, yi - .02, z0, xi + .02, b, z1), (a, -H + .02, z0, a + .02, yi, z1), (xi, b - .02, z0, H - .02, b, z1)):
        low(q, wall)
    cube(a, -H + .02, z1 - .02, H - .02, b, z1, con)
    fl = WR.lit(con, net, .52, .8, False, .55)
    cube(a, -H + .02, z0, H - .02, yi, z0 + .02, fl); cube(xi, yi, z0, H - .02, b, z0 + .02, fl)
    for x in np.arange(a + 3.4, 11, 4.2):                          # columns of the store
        low((x - .16, -8.6, z0, x + .16, -8.28, z1), wall)
    for y in np.arange(-4.4, 11, 4.2):
        low((8.28, y - .16, z0, 8.6, y + .16, z1), wall)
    body_of_water(a, b, xi, yi, z0 + .01, zt)
    for x, y, sx, sy in (((a + xi) / 2, (yi - H) / 2, xi - a, 6), ((xi + H) / 2, (b - H) / 2, 6, b + H)):      # daylight from the openings of the store
        l = bpy.data.lights.new("in", "AREA"); l.shape, l.size, l.size_y, l.energy, l.color = "RECTANGLE", sx, sy, float(os.environ.get("INL", 26)) * sx * sy, (.93, .98, 1)
        o = bpy.data.objects.new("in", l); o.location = (x, y, z1 - .05); S.collection.objects.link(o)
        o.visible_camera = o.visible_glossy = o.visible_transmission = False
    ink = paper("wall")                                            # cut walls of the store and cut ground, as in the long section
    t, e = .22, .03
    for za, zb in ((z0 - t, z0), (z1, z1 + t)):
        cube(a - t, -H - e, za, H + e, -H + .1, zb, ink); cube(H - .1, -H - e, za, H + e, b + t, zb, ink)
    cube(a - t, -H - e, z0, a, -H + .1, z1, ink); cube(H - .1, b, z0, H + e, b + t, z1, ink)


def body_of_water(a, b, xi, yi, z0, zt):
    """the water of the store as one closed body, its surface in waves, open to the light"""
    st, e = .12, .004
    V, F, n0 = [], [], 0
    P = [(a, -H - e), (H + e, -H - e), (H + e, b), (xi, b), (xi, yi), (a, yi)]
    ring = []
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
        k = max(1, round(math.hypot(x1 - x0, y1 - y0) / st))
        ring += [(x0 + (x1 - x0) * i / k, y0 + (y1 - y0) * i / k) for i in range(k)]
    b_ = bmesh.new()
    xs = sorted({round(p[0], 6) for p in ring}); ys = sorted({round(p[1], 6) for p in ring})
    key = {}
    def vert(x, y, up):
        k = (x, y, up)
        if k not in key:
            key[k] = b_.verts.new((x, y, zt + float(WR.height(W_ST, [x], [y])[0]) if up else z0))
        return key[k]
    inside = lambda x, y: y < yi or x > xi
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            if xs[i + 1] - xs[i] < 1e-5 or ys[j + 1] - ys[j] < 1e-5 or not inside((xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2):
                continue
            q = ((xs[i], ys[j]), (xs[i + 1], ys[j]), (xs[i + 1], ys[j + 1]), (xs[i], ys[j + 1]))
            b_.faces.new([vert(*p, 1) for p in q]).smooth = True
            b_.faces.new([vert(*p, 0) for p in reversed(q)])
    for e_ in [e_ for e_ in b_.edges if len(e_.link_faces) == 1 and e_.verts[0].co.z > z0 + .5]:
        u, v = (next(k for k in ((round(w.co.x, 6), round(w.co.y, 6)),)) for w in e_.verts)
        lo = [key.get((x, y, 0)) or min((k for k in key.items() if k[0][2] == 0), key=lambda k: abs(k[0][0] - x) + abs(k[0][1] - y))[1] for x, y in (u, v)]
        b_.faces.new((e_.verts[0], e_.verts[1], lo[1], lo[0]))
    bmesh.ops.recalc_face_normals(b_, faces=b_.faces)
    me = bpy.data.meshes.new("store"); b_.to_mesh(me); b_.free()
    me.materials.append(WR.water((.86, .945, .97), way=(.825, .897, .925)))
    S.collection.objects.link(bpy.data.objects.new("store", me))


def groundline(P):
    """dark line under everything that lies on the earth, on both cut faces; P = triangles of the site"""
    ink = paper("line"); LINES = []
    m = trimesh.util.concatenate(P)
    for k in (0, 1):
        q = np.linspace(-H + .01, H - .01, 1200)
        O = np.c_[q, np.full(1200, -H + .03), np.full(1200, 60.0)] if k == 0 else np.c_[np.full(1200, H - .03), q, np.full(1200, 60.0)]
        z = np.full(1200, -np.inf)
        p, i, _ = m.ray.intersects_location(O, np.tile([0, 0, -1.0], (1200, 1)), multiple_hits=True)
        np.maximum.at(z, i, p[:, 2])
        LINES.append([[float(a), float(b)] for a, b in zip(q, z) if np.isfinite(b)])
        w = [(u, -H - .02) if k == 0 else (H + .02, u) for u in q]
        V = [(*p_, v) for p_, v in zip(w, z)] + [(*p_, v - .3) for p_, v in zip(w, z)]
        mesh(V, [(n, n + 1, 1201 + n, 1200 + n) for n in range(1199) if np.isfinite(z[n]) and np.isfinite(z[n + 1])], ink)
    json.dump({"front": LINES[0], "side": LINES[1], "floor": FLOOR, "high": HIGH, "room": [-11.2, 11.2], "H": H}, open(OUT[:-4] + "_cut.json", "w"))      # the drawing sets the lines and the earth


deep_ = water


from scipy import ndimage
RIVER = {"winter": (.42, .63, .72), "spring": (.54, .76, .84), "summer": (.54, .76, .84), "autumn": (.53, .73, .80)}      # colour of the stream water, darker where it is 40 cm deep


def place(season, month, water):
    MM = {"cut": paper("earth"), "step": mat("D8D2C6", 0.85, 0.04, (1.2, 0.5), 1, 2), "terrace": mat("CDC8BE", 0.85, 0.04, (1.2, 0.6), 1, 2), "quay": mat("CDC5B7", 0.85, 0.05, (0.9, 0.45), 1, 2), "kerb": mat("ADA89F"),
          "lawn": mat(LAWN[season], 0.95, 0.2, None, 1, 6), "riverbed": WR.lit(mat("B9B5AB", 0.9, 0.08, (3.0, 3.0), 1, 1.2), WR.picture("net_river", WR.light_net(W_RV, .6 if season == "winter" else .45, 1.0)), .55, 1.0, False, .42), "ground": mat("C3BFB6")}
    bed, tri = None, []
    for n, V, F in glb(B1 + "site.glb"):
        k = n.split("__")[1]
        mesh(V, F, MM[k]); tri.append(trimesh.Trimesh(V, F, process=False))
        if k == "riverbed":
            bed = V, F
    underground(SHARE(month)); groundline(tri)
    V, F = bed
    F = F[(V[F][..., 0].min(1) > 1.2) & (np.abs(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])[:, 2]) > 1e-6)]
    x_, y_, f_, _ = WR.sheet(2.21, H, -H, H, .05)                  # the stream: its slope from the site file, ripples as real geometry
    yk = np.linspace(-11.9, 11.9, 25); bed_ = trimesh.Trimesh(*bed, process=False)
    zk = np.array([bed_.ray.intersects_location([[6.0, q, 60]], [[0, 0, -1]])[0][:, 2].max() for q in yk])
    zk = ndimage.gaussian_filter1d(zk, 2)
    o = mesh(np.c_[x_, y_, np.interp(y_, yk, zk) + water + WR.height(W_RV, x_, y_)], f_, WR.water(RIVER[season], None, 3.2), True)
    o.visible_shadow = False
    side = cut_water("567E93")                                        # the water in the two cut faces
    cube(2.25, -H - .01, 47.764, H + .01, -H, 47.764 + water, side)
    cube(H, -H, 47.80, H + .01, H, 47.80 + water, side)
    cube(2.25, H, 47.93, H, H + .01, 47.93 + water, side)              # far edge, or the white of the sheet shows through
    for x, y, h, w in ((-11.0, -8.8, 8.0, 6.4), (-11.1, -1.0, 7.2, 6.2), (-10.8, 9.6, 7.6, 6.0)):
        tree(x, y, 49.9, h, w)
    canopy(-3.9, 5.2, 49.5)
    for _ in range(16):
        reed(rnd.uniform(9.8, 11.7), rnd.uniform(6.8, 11.6), 47.764, 42 + _ % 2, 0.35, 1.5, {"winter": ("B0A27A", "A08F68"), "autumn": ("B59A5A", "A58A4C")}.get(season, ("7F9160", "95A066")))


T, Q, BED = 49.62, 49.75, 47.764                                   # levels: terrace, promenade, river bed


def winter():
    place("winter", 2, 0.40)
    for n, x, y, t in (("man_walk", -8.9, -9.5, 0), ("woman_walk", -8.6, -4.6, 180), ("woman_walk", -8.8, 1.2, 0), ("man_pockets", -1.4, -6.2, 60), ("woman_wait", -0.6, -5.6, 60), ("man_walk2", -6.5, -10.0, 90), ("child", -6.9, -9.4, 90)):
        who(n, x, y, T if x > -7 else Q, t)


def spring():
    place("spring", 5, 0.15)
    for x, y in ((1.32, -5.3), (1.32, -4.45), (0.42, 4.6), (0.42, -9.3), (2.22, 6.7), (2.22, 7.45), (0.42, 9.6), (2.22, -8.1), (-4.88, -10.5)):
        sit(x, y)
    bike(-8.9, -5.2, Q)
    for n, x, y, t in (("man_walk", -8.8, 2.0, 0), ("woman_walk", -2.0, -7.6, 90), ("child", -2.4, -8.2, 90), ("woman_wait", -0.6, 2.4, 40), ("man_pockets", -1.2, 3.0, 200)):
        who(n, x, y, T if x > -7 else Q, t)


def summer():
    place("summer", 8, 0.15)
    for x, y in ((1.32, -5.3), (1.32, -4.45), (0.42, -9.3), (2.22, 6.7), (2.22, 7.45), (2.22, -8.1)):
        sit(x, y)
    for n, x, y, t in (("child", 6.0, -3.0, 40), ("child", 7.0, -2.3, 200), ("child", 6.7, 2.6, 120), ("woman_wait", 5.1, -2.0, 60), ("man_pockets", 8.9, 4.3, 90), ("child", 9.4, 3.4, -60), ("child", 9.9, -6.6, 10),
                       ("child", 8.8, -7.2, 130), ("woman_walk", 5.0, 8.4, 0), ("child", 5.6, 8.9, 20), ("child", 4.4, -9.6, 70)):
        who(n, x, y, BED, t)
    for n, x, y, t in (("man_walk", -8.7, -3, 0), ("woman_walk", -3.6, -7.4, 180)):
        who(n, x, y, T if x > -6 else Q, t)


def autumn():
    place("autumn", 11, 0.15)
    for x, y in ((0.42, 4.6), (2.22, 6.7), (2.22, 7.45)):
        sit(x, y)
    for n, x, y, t in (("man_pockets", -0.9, 0.4, 60), ("woman_wait", -0.3, 1.2, 200), ("woman_wait", -1.6, 1.3, -40), ("child", -0.9, 1.9, 150),            # groups that meet below the canopy
                       ("man_pockets", -4.4, -0.7, 20), ("woman_wait", -3.7, -0.3, 190), ("man_pockets", -4.6, 0.4, -70),
                       ("man_pockets", -0.4, 4.4, 90), ("woman_wait", -1.0, 5.2, -30), ("woman_wait", -0.2, 7.6, 120), ("child", -0.8, 8.0, 40), ("man_pockets", -1.1, 8.8, 0),
                       ("man_walk", -8.8, -6.0, 0), ("woman_walk", -4.0, -7.2, 0)):
        who(n, x, y, T if x > -7 else Q, t)


def crop():
    """cotton of the same season, one drip line a row: bare ground, young plants, full green, open bolls"""
    plate(-H, H, 0, mat({"winter": "A08D76", "spring": "B09B7E"}.get(SEASON, "B39C80"), 1, 0.14, None, 1, 2.2), -4, 4, -1.6)
    size = {"winter": 0, "spring": 0.38, "summer": 1.0, "autumn": 0.92}[SEASON]
    cols = {"autumn": ("A08A58", "8F8450", "B09A68")}.get(SEASON, ("7F9160", "6F8250", "93A06C"))
    G, W = [], []
    for y in np.arange(-3.2, 4, 1.6):
        n = 60
        V = [(x, y + dy, max(z, 0)) for x in np.linspace(-H, H, n) for dy, z in ((-.42, 0.002), (0, 0.12), (.42, 0.002))]
        mesh(V, [(3 * i + k, 3 * i + k + 3, 3 * i + k + 4, 3 * i + k + 1) for i in range(n - 1) for k in (0, 1)], mat("A68E72", 1, 0.15, None, 1, 3))
        rod((-H, y + .5, .05), (H, y + .5, .05), .05, .05, mat("7FA6B5", 0.5), 6)
        for x in np.arange(-11.7, 12, 0.55) if size else ():
            cx, cy = x + rnd.gauss(0, .06), y + rnd.gauss(0, .04)
            for _ in range(int(22 + 48 * size)):
                q = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized() * rnd.uniform(0.55, 1) * size
                G.append((min(H, max(-H, cx + q.x * .31)), cy + q.y * .36, 0.1 + 0.42 * size + q.z * .38))
            for _ in range(11 if SEASON == "autumn" else 0):
                q = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), abs(rnd.gauss(0, 1)))).normalized()
                W.append((cx + q.x * .33, cy + q.y * .36, 0.55 + q.z * .38))
    for i, c in enumerate(cols if G else ()):
        leaves(G[i::3], 0.085, mat(c, 0.8))
    V, F = [], []
    ico = trimesh.creation.icosphere(1, 0.075)
    for p in W:
        F += [tuple(f + len(V)) for f in ico.faces]
        V += list(ico.vertices + p)
    if V:
        mesh(V, F, mat("FFFDF8", 1), True)
    if SEASON != "winter":
        who("woman_wait", 3.1, 2.4, 0.1, 0)
        who("man_pockets", -5.2, -0.8, 0.1, 90)


CROP = NAME.startswith("crop")
(crop if CROP else globals()[NAME])()
# view, light, picture: the same as the Unreal blocks
mid = Vector((0, 0, 0.0 if CROP else 45.6))
cam = bpy.data.cameras.new("c")
cam.type, cam.ortho_scale, cam.clip_end = "ORTHO", (1920 if not CROP else 1500) * 44.6258 / 1920, 500
co = bpy.data.objects.new("c", cam)
d = Vector((1, -1, 1)).normalized()
co.location, co.rotation_euler = mid + d * 100, d.to_track_quat("Z", "Y").to_euler()
S.collection.objects.link(co)
S.camera = co
s = bpy.data.lights.new("s", "SUN")
s.energy, s.angle, s.color = 4.2, math.radians(.6), (1, 0.95, 0.87)
so = bpy.data.objects.new("s", s)
so.rotation_euler = Vector((-0.663, -0.279, 0.695)).to_track_quat("Z", "Y").to_euler()
S.collection.objects.link(so)
w = S.world = bpy.data.worlds.new("w")
w.use_nodes = True
e = w.node_tree.nodes.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(next(p for p in (os.path.join(HERE, "quarry_01_1k.hdr"), "/tmp/tx/quarry_01_1k.hdr") if os.path.isfile(p)))
h_ = w.node_tree.nodes.new("ShaderNodeHueSaturation"); h_.inputs["Saturation"].default_value = .45
w.node_tree.links.new(e.outputs[0], h_.inputs["Color"]); w.node_tree.links.new(h_.outputs[0], w.node_tree.nodes["Background"].inputs[0])
S.render.engine = "CYCLES"
S.cycles.device, S.cycles.samples, S.cycles.use_denoising = "CPU", 16 if LOW else int(os.environ.get("SPP", 64)), True
S.cycles.max_bounces, S.cycles.transparent_max_bounces = 5, 24
S.render.threads_mode, S.render.threads = "FIXED", int(os.environ.get("THR", 1))
S.render.film_transparent = True
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1560 if not CROP else 1500, 1920 if not CROP else 1000, 50 if LOW else int(os.environ.get("PCT", 100))
S.view_settings.view_transform = "AgX"
S.view_settings.look = "AgX - Medium High Contrast"
S.render.image_settings.file_format, S.render.image_settings.color_mode = "PNG", "RGBA"
S.render.filepath = OUT
S.cycles.max_bounces, S.cycles.transmission_bounces, S.cycles.glossy_bounces, S.cycles.volume_bounces = 9, 8, 4, 0
if os.environ.get("CROP"):                                          # a test piece: left, right, bottom, top from 0 to 1
    S.render.use_border = S.render.use_crop_to_border = True
    S.render.border_min_x, S.render.border_max_x, S.render.border_min_y, S.render.border_max_y = map(float, os.environ["CROP"].split(","))
if os.environ.get("BLEND"):                                         # only save the scene as a Blender file
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.environ["BLEND"], compress=True); print("RESULT saved"); sys.exit()
bpy.ops.render.render(write_still=True)
print("RESULT ok", NAME)
