# -*- coding: utf-8 -*-
"""bergama_water_model_scene_v1.py (25 Dec 2026): the long block of the water diagram as a white model, one cut from the croplands to the Selinos.
python bergama_water_model_scene_v1.py OUT.png [--low]         the long block
python bergama_water_model_scene_v1.py OUT.png --season KEY     one short piece of the river (winter, spring, summer, autumn)
Lengths in metres, height 0 = quay. River: ground of cut S4 (water_seasons_scene_v1.json), mirrored. HOUSE = render model of the Community Production Center;
B1 = figures of the Archicad library. Order of the places, road, trees and croplands are composed. The view is written to OUT.json. Needs bpy, trimesh, numpy."""
import json, math, os, random, sys
import bpy, bmesh
import numpy as np
import trimesh
from mathutils import Vector

B1, HOUSE = "/tmp/b/b1/", "/tmp/tk/begum.glb"
CUTS = "/home/user/bergamaprojectscripts/kit/Data/water_seasons_scene_v1.json"
OUT, LOW = os.path.abspath(sys.argv[1]), "--low" in sys.argv
KEY = sys.argv[sys.argv.index("--season") + 1] if "--season" in sys.argv else None
rnd = random.Random(7)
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


def glb(f):
    s = trimesh.load(f, process=False)
    for n in s.graph.nodes_geometry:
        t, g = s.graph[n]
        m = s.geometry[g].copy()
        m.apply_transform(t)
        yield n, np.c_[m.vertices[:, 0], -m.vertices[:, 2], m.vertices[:, 1]], np.asarray(m.faces)


PEOPLE = mat("55595C", 0.8)
_LIB = {}


def take(x, y, to, turn=0, r=0.55, src=("people",), size=1.0, z0=None):
    """one figure or thing of the b1 scene, found by its place there, put to another place"""
    for f in src:
        if f not in _LIB:
            _LIB[f] = list(glb(B1 + f + ".glb"))
    P = []
    for f in src:
        for n, V, F in _LIB[f]:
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
        mesh(q, F, PEOPLE)


STAND = {"man_walk": (-8.75, -3.1), "woman_walk": (-8.1, 7.6), "man_pockets": (-3.55, 1.0), "woman_wait": (-2.95, 2.0), "woman_hurry": (-5.2, -8.6), "man_walk2": (-2.1, 9.55),
         "child": (-2.45, 8.95)}


def who(name, x, y, z, turn=0):
    take(*STAND[name], (x, y, z), turn, 0.45)


def bike(x, y, z, turn=0):
    take(-6.75, 5.0, (x, y, z), turn, 1.05, ("things",))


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


def tree(x, y, z, h, w, cols, leaf=0.10, count=9000, trunk=0.35, bark="6B5B4A"):
    """trunk, branches and a crown of leaf clumps"""
    t = Vector((x + rnd.uniform(-.2, .2), y + rnd.uniform(-.2, .2), z + h * trunk))
    m = mat(bark, 0.95, 0.2, None, 1, 6)
    rod((x, y, z), t, 0.035 * h, 0.024 * h, m)
    C = []
    k = 0
    while len(C) < 17:
        k += 1
        q = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
        if 0.35 < q.length < 1:
            c = Vector((x + q.x * w * 0.36, y + q.y * w * 0.36, z + h * (trunk + (1 - trunk) * (0.5 + 0.38 * q.z))))
            C.append(c)
            rod(t, c, 0.014 * h, 0.004 * h, m, 5)
    per = count // len(C) // len(cols)
    for col in cols:
        P = []
        for c in C:
            r = w * rnd.uniform(0.15, 0.21)
            for _ in range(per):
                g = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 0.8)))
                P.append(c + g.normalized() * r * rnd.uniform(0.45, 1.05))
        leaves(P, leaf, mat(col, 0.75))


D, BASE = (11.0, -11.0) if not KEY else (5.0, -6.2)                                # half the depth of the block, underside
TOP, FACE, GREYT, PALE = mat("F1F0EC", 0.9), mat("D9D6D0", 0.95), mat("DEDDD9", 0.9), mat("E6E5E0", 0.9)
J = json.load(open(CUTS, encoding="utf-8"))
QUAY, XQ = 49.46, 108.0 + 77.0                                                    # level 0; S4 is mirrored: x = XQ - s
RIVER = [(XQ - s, z - QUAY) for s, z in reversed(J["ground"]) if s < 76.6]
BED = J["bed"] - QUAY


def prism(P, m, face=FACE, y0=-D, y1=D, base=BASE):
    """ground below the line P (x, z) through the whole depth: top in m, sides in the colour of the cut"""
    n = len(P)
    mesh([(x, y, z) for y in (y0, y1) for x, z in P], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], m)
    Q = [*P, (P[-1][0], base), (P[0][0], base)]
    k = len(Q)
    mesh([(x, y, z) for y in (y0, y1) for x, z in Q], [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1)), (n - 1, n, k + n, k + n - 1), (n + 1, 0, k, k + n + 1), (n, n + 1, k + n + 1, k + n)], face)


def pale_tree(x, y, z, h, w, bare=False):
    if bare:
        t = Vector((x, y, z + h * .35))
        m = mat("BDBAB4", 0.9)
        rod((x, y, z), t, .03 * h, .02 * h, m)
        for _ in range(26):
            q = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.uniform(.5, 2.2))).normalized()
            c = t + Vector((q.x * w * .3, q.y * w * .3, q.z * h * .36))
            rod(t, c, .009 * h, .005 * h, m, 5)
            for _ in range(5):
                e = c + Vector((rnd.gauss(0, .6), rnd.gauss(0, .6), rnd.uniform(.2, 1.5))) * (h * .09)
                rod(c, e, .004 * h, .0015 * h, m, 4)
    else:
        tree(x, y, z, h, w, ("E3E5DE", "D6DAD0", "ECEDE8"), 0.11, 7000, 0.35, "BDBAB4")


def water(x0, x1, z, depth, y0=-D, y1=D):
    o = cube(x0, y0 - .01, z, x1, y1, z + depth, mat("A9C3CF", 0.25))
    return o


def steps_water(h):
    """the stream on the bed; its edges follow the ground"""
    xs = np.array([p[0] for p in RIVER]); zs = np.array([p[1] for p in RIVER])
    X = np.linspace(xs.min(), xs.max(), 6000)
    wet = X[np.interp(X, xs, zs) < BED + h]
    water(wet.min(), wet.max(), BED - .02, h + .02)


def river_people(key):
    X = lambda s: XQ - s
    lv = lambda s: float(np.interp(X(s), [p[0] for p in RIVER], [p[1] for p in RIVER]))
    if key == "summer":
        for n, s, y, t in (("child", 45, -2.6, 40), ("child", 47, -1.6, 200), ("child", 38, -3, 120), ("woman_wait", 50, 1.0, 60), ("man_pockets", 41, 1.5, 90), ("child", 33, 0, 10), ("man_walk", 70, -2, 90), ("woman_walk", 73, 1, 90)):
            who(n, X(s), y, lv(s) + .05, t)
    elif key == "winter":
        for n, s, y, t in (("man_walk", 69.5, -2, 90), ("woman_hurry", 74, 1, 90)):
            who(n, X(s), y, lv(s), t)
    else:
        for n, s, y, t in (("man_walk", 70, -2, 90), ("woman_walk", 72.5, 0, 90), ("woman_wait", 61.6, -2, 0), ("man_pockets", 63.4, 1.4, 40), ("woman_wait", 64.3, -3, 90), ("child", 74, 2, 0)):
            who(n, X(s), y, lv(s), t)


def house(x0, y0, X0, X1, Y0):
    """a real piece of the building, X0 to X1 of its model, cut on the face of the block"""
    a, b_, c0, c1 = x0, x0 + X1 - X0, y0, D - .5
    for n, V, F in glb(HOUSE):
        if len(F) > 1e5:
            continue
        V = V + (x0 - X0, y0 - Y0, 0)
        c = V[F]
        k = F[(c[..., 0].max(1) > a) & (c[..., 0].min(1) < b_) & (c[..., 1].max(1) > c0) & (c[..., 1].min(1) < c1)]
        if not len(k):
            continue
        glass = any(w in n for w in ("Cam", "Glass", "Clear"))
        i, inv = np.unique(k, return_inverse=True)
        o = mesh(V[i], inv.reshape(-1, 3), mat("E3E8EA", 0.1, 0, None, 0.22) if glass else mat("F1F0EC", 0.9))
        o.data.materials.append(mat("2B2C2C", 1))
        g = bmesh.new()
        g.from_mesh(o.data)
        bmesh.ops.remove_doubles(g, verts=g.verts, dist=1e-4)
        for p, q in (((a, 0, 0), (-1, 0, 0)), ((b_, 0, 0), (1, 0, 0)), ((0, c1, 0), (0, 1, 0)), ((0, 0, .001), (0, 0, -1)), ((0, c0, 0), (0, -1, 0))):
            r = bmesh.ops.bisect_plane(g, geom=g.verts[:] + g.edges[:] + g.faces[:], plane_co=p, plane_no=q, clear_outer=True)
            if q[1] == -1 and not glass and len(F) < 12000:
                e = [u for u in r["geom_cut"] if isinstance(u, bmesh.types.BMEdge)]
                if e:
                    for f in bmesh.ops.triangle_fill(g, edges=e, use_beauty=False, use_dissolve=False, normal=q)["geom"]:
                        if isinstance(f, bmesh.types.BMFace):
                            f.material_index = 1
        g.to_mesh(o.data)
        g.free()


def canopy(x0, x1, y0, y1):
    """light roof in faceted panels on branched columns: module of the canopies, simplified"""
    st, pn = mat("B9B8B4", .6), mat("FAFAF8", .8)
    nx, ny = 4, 4
    z = lambda i, j: 4.0 + (.55 if (i + j) % 2 else 0)
    X, Y = np.linspace(x0, x1, nx + 1), np.linspace(y0, y1, ny + 1)
    for i in range(nx):
        for j in range(ny):
            a, b, c, d = [(X[u], Y[v], z(u, v)) for u, v in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
            if (i * 3 + j) % 5 != 4:
                mesh([a, b, c], [(0, 1, 2)], pn)
                mesh([a, c, d], [(0, 1, 2)], pn)
            for p, q in ((a, b), (b, c), (c, d), (d, a), (a, c)):
                rod(p, q, .05, .05, st, 5)
    for i in (1, 3):
        for j in (1, 3):
            f = (X[i], Y[j], 0)
            m = (X[i], Y[j], 2.5)
            rod(f, m, .11, .09, st)
            for u, v in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                rod(m, (X[i + u], Y[j + v], z(i + u, j + v)), .06, .05, st, 5)


def block():
    X1 = RIVER[0][0]
    prism([(0, 0), (30, 0)], PALE)                                                 # croplands
    prism([(30, -.10), (37.5, -.10)], GREYT)                                       # road
    prism([(37.5, 0), (X1, 0)], TOP)                                               # paving
    prism(RIVER, TOP)
    steps_water(.40)
    for x in np.arange(.9, 18, 1.5):                                               # cotton
        P = []
        for y in np.arange(-D + .3, D, .42):
            for _ in range(38):
                q = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized() * rnd.uniform(.4, 1)
                P.append((x + q.x * .33, min(D, max(-D, y + q.y * .3)), .5 + q.z * .38))
        leaves(P, .1, mat("DADED3", .9))
    for x in (20.8, 26.2):                                                         # olives
        for y in (-8, -2.6, 2.8, 8.2):
            pale_tree(x, y, 0, 4.3, 4.3)
    for y in np.arange(-D + .4, D, 3):
        cube(33.7, y, -.1, 33.85, min(y + 1.5, D), -.085, TOP)
    house(42, -D, 25.5, 64.2, 25.0)
    for x, y in ((85, 7.5), (85, 0), (91.5, 7.5), (91.5, 0)):
        pale_tree(x, y, 0, 7.6, 6.2)
    canopy(95.5, 107, -7, 7)
    X = lambda s: XQ - s
    for s, y in ((17.2, 7), (17.0, -1.5), (17.4, -8.5)):
        pale_tree(X(s), y, .62, 8.5, 6.8)
    r = mat("A7A6A2", .7)
    for y in np.arange(-D, D + .1, 2):                                             # railing on the far bank
        rod((X(19.2), y, .63), (X(19.2), y, 1.73), .03, .03, r, 5)
    rod((X(19.2), -D, 1.73), (X(19.2), D, 1.73), .035, .035, r, 5)
    for n, x, y, t in (("man_pockets", 19.2, -5, 0), ("woman_walk", 40, -8, 0), ("man_walk", 40.2, 1, 0), ("man_walk2", 82.6, -8.6, 90), ("woman_walk", 87.6, -4, 90), ("child", 88.3, -4.5, 90), ("woman_wait", 90, 3.5, 0),
                       ("man_pockets", 91, 3.2, 90), ("woman_wait", 98, -3.4, 0), ("man_pockets", 98.8, -3.1, 60), ("child", 101.5, -5.6, 0), ("woman_hurry", 104.6, 2, 90), ("man_walk", 103.2, -8.8, 90),
                       ("man_walk2", 111, -7, 0), ("woman_walk", 113, 2, 180), ("man_pockets", 116.8, -3, 90), ("woman_wait", 117, 6, 90)):
        who(n, x, y, 0, t)
    bike(39, 4, 0)
    lv = lambda s: float(np.interp(X(s), [p[0] for p in RIVER], [p[1] for p in RIVER]))
    for n, s, y, t in (("woman_wait", 64.3, -5, 90), ("man_pockets", 63.4, -4.2, 90), ("child", 62.5, 3, 90), ("woman_walk", 17.8, -5, 0), ("man_walk", 17.2, 3, 0)):
        who(n, X(s), y, lv(s), t)


def piece():
    prism(RIVER, TOP)
    steps_water(.40 if KEY == "winter" else .15)
    X = lambda s: XQ - s
    for s, y in ((17.0, 0),):
        pale_tree(X(s), y, .62, 9, 7, KEY == "winter")
    pale_tree(X(73.5), 3, 0, 8, 6.5, KEY == "winter")
    river_people(KEY)


piece() if KEY else block()
A, E = math.radians(20), math.radians(23)
d = Vector((math.sin(A) * math.cos(E), -math.cos(A) * math.cos(E), math.sin(E)))
C = [(x, y, z) for x in ((0, XQ - 8.5) if not KEY else (RIVER[0][0], RIVER[-1][0])) for y in (-D, D) for z in (BASE, 10)]
cam = bpy.data.cameras.new("c")
co = bpy.data.objects.new("c", cam)
rot = d.to_track_quat("Z", "Y")
u, v = rot @ Vector((1, 0, 0)), rot @ Vector((0, 1, 0))
U, V = [Vector(c).dot(u) for c in C], [Vector(c).dot(v) for c in C]
w, h = max(U) - min(U) + 4, max(V) - min(V) + 4
mu, mv = (max(U) + min(U)) / 2, (max(V) + min(V)) / 2
cam.type, cam.ortho_scale, cam.clip_end = "ORTHO", max(w, h), 900
co.location, co.rotation_euler = u * mu + v * mv + d * 400, rot.to_euler()
S.collection.objects.link(co)
S.camera = co
s = bpy.data.lights.new("s", "SUN")
s.energy, s.angle, s.color = 2.05, math.radians(5), (1, 0.98, 0.95)
so = bpy.data.objects.new("s", s)
so.rotation_euler = Vector((-0.45, -0.55, 0.75)).to_track_quat("Z", "Y").to_euler()
S.collection.objects.link(so)
W = S.world = bpy.data.worlds.new("w")
W.use_nodes = True
W.node_tree.nodes["Background"].inputs[0].default_value = (0.95, 0.975, 1, 1)
W.node_tree.nodes["Background"].inputs[1].default_value = 0.55
S.render.engine = "CYCLES"
S.cycles.device, S.cycles.samples, S.cycles.use_denoising = "CPU", 12 if LOW else 26, True
S.cycles.max_bounces, S.cycles.transparent_max_bounces = 4, 16
S.render.threads_mode, S.render.threads = "FIXED", 2
S.render.film_transparent = True
px = 24.0 if not KEY else 14.0                                                    # pixels a metre
if LOW:
    px /= 2.4
S.render.resolution_x, S.render.resolution_y = int(w * px), int(h * px)
S.view_settings.view_transform = "Standard"
S.render.image_settings.file_format, S.render.image_settings.color_mode = "PNG", "RGBA"
S.render.filepath = OUT
json.dump({"u": list(u), "v": list(v), "mu": mu, "mv": mv, "w": w, "h": h, "D": D, "BASE": BASE, "BED": BED, "RIVER": RIVER}, open(OUT[:-4] + ".json", "w"))
bpy.ops.render.render(write_still=True)
print("RESULT ok", w, h)
