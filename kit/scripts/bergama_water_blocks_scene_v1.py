# -*- coding: utf-8 -*-
"""bergama_water_blocks_scene_v1.py (25 Dec 2026): renders the blocks of the water diagram that have no Unreal render yet, in the same view:
24 x 24 m, isometric 35.264 degrees, sun from the land side 44 degrees high, black cut, 43.1 px a metre.
python bergama_water_blocks_scene_v1.py NAME OUT.png [--low]     NAME = street, house, summer, fields.   Needs bpy (Blender as a Python module), trimesh, numpy.
B1 = unpacked edge_blocks/work/b1_seating_steps.zip (terrace of the site file, figures of the Archicad library); HOUSE = render model of the Community Production Center."""
import math, os, random, sys
import bpy, bmesh
import numpy as np
import trimesh
from mathutils import Vector, noise

B1, HOUSE = "/tmp/b/b1/", "/tmp/tk/begum.glb"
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
        mesh(q, F, mat(h if len(h) == 6 else "8E8A84", 0.8))


STAND = {"man_walk": (-8.75, -3.1), "woman_walk": (-8.1, 7.6), "man_pockets": (-3.55, 1.0), "woman_wait": (-2.95, 2.0), "woman_hurry": (-5.2, -8.6), "man_walk2": (-2.1, 9.55),
         "child": (-2.45, 8.95)}


def who(name, x, y, z, turn=0):
    take(*STAND[name], (x, y, z), turn, 0.45)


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


GREEN = ("8FA36A", "A3B47E", "7C9159")
OLIVE = ("A3AE8E", "B3BC9F", "8C987A")
PAVE, QUAY = "C9C8C5", "DAD2C4"


def grass(x0, x1, y0, y1, z, n):
    leaves([(rnd.uniform(x0, x1), rnd.uniform(y0, y1), z + rnd.uniform(0.02, 0.1)) for _ in range(n)], 0.09, mat("8D9A62", 0.9), 0)
    leaves([(rnd.uniform(x0, x1), rnd.uniform(y0, y1), z + rnd.uniform(0.02, 0.1)) for _ in range(n)], 0.09, mat("77874F", 0.9), 0)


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


def street():
    z = 0.0
    plate(-12, -5.2, z - 0.10, mat("8F8E8C", 0.95, 0.10, None, 1, 3))                       # road
    for y in np.arange(-11.4, 12, 3.0):
        cube(-8.7, y, z - 0.10, -8.56, min(y + 1.5, H), z - 0.092, mat("F1EDE8"))
    plate(-5.2, -4.95, z + 0.02, mat("E4DFD4"))
    plate(-4.95, -2.2, z, mat("B9A99C", 0.9, 0.06))                                      # cycle path
    plate(-2.2, 12, z, mat(QUAY, 0.85, 0.05, (0.9, 0.45), 1, 2))
    for x in (-5.45, -2.2, 4.9):                                                          # slot drains
        cube(x - 0.09, -H, z - 0.05 - (0.05 if x < -5 else 0), x + 0.09, H, z + 0.004 - (0.094 if x < -5 else 0), mat("26282A"))
    for y in (-7.2, 0.4, 8.0):
        cube(0.6, y - 0.9, z, 2.4, y + 0.9, z + 0.006, mat("6B5B4A", 1, 0.2, None, 1, 4))
        tree(1.5, y, z, 7.0, 6.0, GREEN, 0.10, 11000)
    bike(-3.6, -8.2, z, 0)
    bike(-3.4, 5.2, z, 4)
    for n, x, y, t in (("man_walk", 8.6, -8, 0), ("woman_walk", 9.2, 1.5, 0), ("man_pockets", 8.4, 8.6, 40), ("woman_wait", 9.2, 9.2, -30), ("man_walk2", 4.0, 3.7, 90), ("child", 4.5, 3.1, 90),
                       ("woman_hurry", 10.4, -3.4, 180), ("man_pockets", 3.9, -10.4, 0), ("woman_wait", 4.0, -9.4, 0)):
        who(n, x, y, z, t)


def house():
    """the smaller body of the building, cut on the two front faces of the block"""
    plate(-12, 12, 0.12, mat(QUAY, 0.85, 0.05, (0.9, 0.45), 1, 2))
    X0, Y0 = float(os.environ.get("HX", 38.0)), float(os.environ.get("HY", 12.5))
    LOOK = (("Cam", "CFDBE4", 0.05, 0.25), ("Glass", "CFDBE4", 0.05, 0.25), ("Ahşap", "D3BFA9", 0.7, 1), ("Wood", "D3BFA9", 0.7, 1), ("Timber", "D3BFA9", 0.7, 1), ("Çelik", "8E8F8A", 0.5, 1), ("Steel", "8E8F8A", 0.5, 1),
            ("Metal", "8E8F8A", 0.5, 1), ("Deri", "8B6A4A", 0.7, 1), ("Dokuma", "A2B6B5", 0.9, 1))
    for n, V, F in glb(HOUSE):
        V = V - (X0 + H, Y0 + H, 0)
        c = V[F]
        k = F[(c[..., 0].max(1) > -H) & (c[..., 0].min(1) < H) & (c[..., 1].max(1) > -H) & (c[..., 1].min(1) < H)]
        if not len(k) or (n.startswith("OBJECT__Boya") and len(F) > 1e5):
            continue
        l = next((v for v in LOOK if v[0] in n), ("", "E6E3DC", 0.85, 1))
        i, inv = np.unique(k, return_inverse=True)
        o = mesh(V[i], inv.reshape(-1, 3), mat(l[1], l[2], 0, None, l[3]))
        o.data.materials.append(CUT)
        b = bmesh.new()
        b.from_mesh(o.data)
        bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4)
        for p, q in (((H, 0, 0), (1, 0, 0)), ((0, -H, 0), (0, -1, 0)), ((-H, 0, 0), (-1, 0, 0)), ((0, H, 0), (0, 1, 0)), ((0, 0, 0.001), (0, 0, -1))):
            r = bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=p, plane_no=q, clear_outer=True)
            if q[2] == 0 and l[3] == 1 and len(F) < 12000:
                e = [g for g in r["geom_cut"] if isinstance(g, bmesh.types.BMEdge)]
                if e:
                    for f in bmesh.ops.triangle_fill(b, edges=e, use_beauty=False, use_dissolve=False, normal=q)["geom"]:
                        if isinstance(f, bmesh.types.BMFace):
                            f.material_index = 1
        b.to_mesh(o.data)
        b.free()
    for n, x, y, t in (("man_walk", -7.5, -8.6, 90), ("woman_walk", 2.6, -7.0, 90), ("child", 3.4, -7.4, 90), ("man_pockets", -1.5, -4.6, 0), ("woman_wait", -0.6, -4.9, 40), ("woman_hurry", 8.2, -9.6, 90), ("man_walk2", 9.4, -4.2, 0)):
        who(n, x, y, 0.12, t)
    bike(-9.6, -5.2, 0.12, 0)
    bike(-8.7, -5.2, 0.12, 0)


def summer():
    """the same place as the quay steps, July: 15 cm of water on the bed"""
    MM = {"cut": CUT, "step": mat("E8E3D9", 0.85, 0.04, (1.2, 0.5), 1, 2), "terrace": mat("DAD7D0", 0.85, 0.04, (1.2, 0.6), 1, 2), "quay": mat("DCD0BC", 0.85, 0.05, (0.9, 0.45), 1, 2), "kerb": mat("ADA89F"),
          "lawn": mat("8D9A62", 0.95, 0.2, None, 1, 6), "riverbed": mat("C3BFB6", 0.9, 0.08, (3.0, 3.0), 1, 1.2), "ground": mat("C3BFB6")}
    for n, V, F in glb(B1 + "site.glb"):
        mesh(V, F, MM[n.split("__")[1]])
    zb = 47.764
    w = mat("8FB4BF", 0.06, 0, None, 0.42)
    n, V, F = next(g for g in glb(B1 + "site.glb") if g[0].endswith("riverbed"))
    F = F[(V[F][..., 0].min(1) > 1.8) & (np.abs(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])[:, 2]) > 1e-6)]
    o = mesh(V + (0, 0, 0.15), F, w)
    o.visible_shadow = False
    for x, y in ((1.32, -5.3), (1.32, -4.45), (0.42, 4.6), (0.42, -9.3), (2.22, 6.7), (2.22, 7.45), (0.42, 9.6), (2.22, -8.1), (-4.88, -10.5)):
        sit(x, y)
    for x, y in ((-5.1, -10.1), (-4.3, -3.1), (-6.75, 5.0)):
        take(x, y, (x, y, 0), 0, 1.0, ("things", "people"), 1.0, 0.0)
    for n, x, y, t in (("child", 6.0, -3.0, 40), ("child", 7.0, -2.3, 200), ("child", 6.7, 2.6, 120), ("woman_wait", 5.1, -2.0, 60), ("man_pockets", 8.9, 4.3, 90), ("child", 9.4, 3.4, -60), ("child", 9.9, -6.6, 10),
                       ("child", 8.8, -7.2, 130), ("woman_walk", 5.0, 8.4, 0), ("child", 5.6, 8.9, 20)):
        who(n, x, y, zb, t)
    for n, x, y, t in (("man_walk", -8.7, 1, 0), ("woman_hurry", -3.6, 3.4, 180), ("man_walk2", -8, -6, 90), ("woman_wait", -2.9, -7.0, 0)):
        who(n, x, y, 49.62 if x > -6 else 49.75, t)
    for x, y, h, ww in ((-11.3, -8.6, 7.4, 6.0), (-11.4, -1.2, 6.8, 6.4)):
        tree(x, y, 50.1, h, ww, GREEN)
    for _ in range(16):
        reed(rnd.uniform(9.8, 11.7), rnd.uniform(6.8, 11.6), zb, 42 + _ % 2, 0.35, 1.5, ("7F9160", "95A066"))


def soil():
    plate(-12, 12, 0, mat("B39C80", 1, 0.14, None, 1, 2.2), base=-2.2)


def drip(x):
    rod((x, -H, 0.05), (x, H, 0.05), 0.05, 0.05, mat("7FA6B5", 0.5), 6)


def fields():
    """olive trees behind, cotton rows in front, one drip line a row"""
    soil()
    G, W = [], []
    for x in np.arange(-0.9, 12, 1.6):
        n = 60
        V = [(x + dx, y, max(z, 0)) for y in np.linspace(-H, H, n) for dx, z in ((-.42, 0.002), (0, 0.10), (.42, 0.002))]
        mesh(V, [(3 * i + k, 3 * i + k + 1, 3 * i + k + 4, 3 * i + k + 3) for i in range(n - 1) for k in (0, 1)], mat("A68E72", 1, 0.15, None, 1, 3))
        for y in np.arange(-11.7, 12, 0.55):
            cx, cy = x + rnd.gauss(0, .04), y + rnd.gauss(0, .06)
            for _ in range(70):
                q = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized() * rnd.uniform(0.55, 1)
                G.append((cx + q.x * .33, min(H, max(-H, cy + q.y * .31)), 0.52 + q.z * .36))
            for _ in range(5):
                q = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), abs(rnd.gauss(0, 1)))).normalized()
                W.append((cx + q.x * .33, cy + q.y * .31, 0.55 + q.z * .36))
        drip(x + 0.5)
    k = len(G) // 3
    for i, c in enumerate(("7F9160", "6F8250", "93A06C")):
        leaves(G[i::3], 0.085, mat(c, 0.8))
    V, F = [], []
    ico = trimesh.creation.icosphere(1, 0.062)
    for p in W:
        F += [tuple(f + len(V)) for f in ico.faces]
        V += list(ico.vertices + p)
    mesh(V, F, mat("FFFDF8", 1), True)
    for n, x, y, t in (("woman_wait", 3.1, 3.0, 0), ("man_pockets", 3.1, -6.5, 90), ("woman_walk", -3.2, -8.0, 0), ("man_pockets", -6.6, 3.8, 0), ("child", -6.2, 4.4, 0)):
        who(n, x, y, 0.1, t)
    leaves([(rnd.uniform(-H, -2), rnd.uniform(-H, H), rnd.uniform(0.02, 0.09)) for _ in range(6000)], 0.07, mat("9A9C6C", 1), 0)
    for x in (-9.6, -4.4):
        drip(x + 0.9)
        for y in (-9, -3, 3, 9):
            tree(x, y, 0, 4.3 + rnd.uniform(-.3, .4), 4.2, OLIVE, 0.085, 7000, 0.3, "7A6A58")


globals()[NAME]()
# view, light, picture: the same as the Unreal blocks
z0 = {"summer": 0.0}.get(NAME, 0.0)
mid = Vector((0, 0, 48.9 if NAME == "summer" else 0.6 if NAME != "house" else 2.0))
cam = bpy.data.cameras.new("c")
cam.type, cam.ortho_scale, cam.clip_end = "ORTHO", 44.6258, 500
co = bpy.data.objects.new("c", cam)
d = Vector((1, -1, 1)).normalized()
co.location, co.rotation_euler = mid + d * 100, d.to_track_quat("Z", "Y").to_euler()
S.collection.objects.link(co)
S.camera = co
s = bpy.data.lights.new("s", "SUN")
s.energy, s.angle, s.color = 2.75, math.radians(1.5), (1, 0.96, 0.9)
so = bpy.data.objects.new("s", s)
so.rotation_euler = Vector((-0.663, -0.279, 0.695)).to_track_quat("Z", "Y").to_euler()
S.collection.objects.link(so)
w = S.world = bpy.data.worlds.new("w")
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.86, 0.93, 1, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.62
S.render.engine = "CYCLES"
S.cycles.device, S.cycles.samples, S.cycles.use_denoising = "CPU", 16 if LOW else 64, True
S.cycles.max_bounces, S.cycles.transparent_max_bounces = 5, 24
S.render.threads_mode, S.render.threads = "FIXED", 2
S.render.film_transparent = True
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1920, 1300, 50 if LOW else 100
S.view_settings.view_transform = "Standard"
S.render.image_settings.file_format, S.render.image_settings.color_mode = "PNG", "RGBA"
S.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("RESULT ok", NAME)
