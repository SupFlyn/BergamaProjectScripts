# -*- coding: utf-8 -*-
"""bergama_water_longblock_scene_v3.py (25 Dec 2026): the long 3D cut block of the water diagram, 155 x 28 m, croplands to stream, rendered in Blender.
python bergama_water_longblock_scene_v3.py OUT.png [--low]
Real: stream bed, bank and stepped terrace (cut S4 of the site file, water_seasons_scene_v1.json), the Community Production Center, one canopy of the Archicad canopy file.
Composed for the diagram: their order in one line, road, paving, croplands, trees, people. Uses the tools of bergama_water_blocks_scene_v1.py (same folder)."""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = next(p for p in (os.path.join(HERE, "bergama_water_blocks_scene_v1.py"), "/tmp/b/bergama_water_blocks_scene_v1.py") if os.path.isfile(p))
OUT_, LOW_ = os.path.abspath(sys.argv[1]), "--low" in sys.argv
src = open(TOOLS, encoding="utf-8").read()
sys.argv = [sys.argv[0], "none", OUT_] + (["--low"] if LOW_ else [])
exec(compile(src[:src.index("def street():")], TOOLS, "exec"))
DATA = next(p for p in (os.path.join(HERE, "..", "Data"), "/home/user/bergamaprojectscripts/kit/Data") if os.path.isdir(p))
SCENE = json.load(open(os.path.join(DATA, "water_seasons_scene_v1.json"), encoding="utf-8"))
TREES = "/mnt/project-files/library/trees_real_2026-12-24/"
SOIL = "/mnt/project-files/final_review_2026-12-23/surface_textures/soil.png"
CAN = "/mnt/project-files/canopy_slim_2026-12-23/old_shapes_v2_20dd/canopies_db_shapes_%d.json"
Y0, Y1, TOP, BASE = 0.0, 28.0, 49.46, float(os.environ.get("BASE", -6.5))                          # front and back of the slice, level 0 = the terrace, underside of the drawn earth
AZD, ELD = float(os.environ.get("AZ", 9)), float(os.environ.get("EL", 22))
AZ, EL = math.radians(AZD), math.radians(ELD)                         # the view: 20 degrees from the front, 30 degrees above the horizon
X_STEP = 100.0                                                      # upper edge of the stone steps

# ---- ground line: left part level, right part = the real cut, mirrored
real = [(X_STEP + 65.73 - x, z - TOP) for x, z in [(13.0, 50.11)] + SCENE["ground"] if 13.0 <= x <= 65.73][::-1]
XW = -22.0                                                            # west end: croplands, then the lab
LINE = [(XW, 0.0)] + real
XE = LINE[-1][0]


def earth():
    """the cut faces: soil picture, fading downwards"""
    m = bpy.data.materials.new("earth")
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    im = N.new("ShaderNodeTexImage")
    im.image = bpy.data.images.load(SOIL)
    co, sep, com, mr = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeCombineXYZ"), N.new("ShaderNodeMapRange")
    L.new(co.outputs["Position"], sep.inputs[0])
    add = N.new("ShaderNodeMath")
    L.new(sep.outputs[0], add.inputs[0]); L.new(sep.outputs[1], add.inputs[1])
    s1, s2 = N.new("ShaderNodeMath"), N.new("ShaderNodeMath")
    for s, o in ((s1, add.outputs[0]), (s2, sep.outputs[2])):
        s.operation = "MULTIPLY"; s.inputs[1].default_value = 1 / 12; L.new(o, s.inputs[0])
    L.new(s1.outputs[0], com.inputs[0]); L.new(s2.outputs[0], com.inputs[1])
    L.new(com.outputs[0], im.inputs[0])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = BASE, float(os.environ.get("FADE", -3.4))
    L.new(sep.outputs[2], mr.inputs[0])
    em, tr, mix = N.new("ShaderNodeEmission"), N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeMixShader")
    em.inputs[1].default_value = 0.86
    L.new(im.outputs[0], em.inputs[0]); L.new(mr.outputs[0], mix.inputs[0]); L.new(tr.outputs[0], mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], N["Material Output"].inputs[0])
    return m


def ground():
    E = earth()
    n = len(LINE)
    front = [(x, Y0, z) for x, z in LINE] + [(x, Y0, BASE) for x, _ in LINE]
    mesh(front, [(i, n + i, n + i + 1, i + 1) for i in range(n - 1)], E)
    mesh([(XE, Y0, LINE[-1][1]), (XE, Y1, LINE[-1][1]), (XE, Y1, BASE), (XE, Y0, BASE)], [(0, 1, 2, 3)], E)
    k = 0.34                                                       # the black line of the cut
    low = [(x, Y0 - 0.02, z) for x, z in LINE] + [(x, Y0 - 0.02, z - k) for x, z in LINE]
    mesh(low, [(i, n + i, n + i + 1, i + 1) for i in range(n - 1)], CUT)
    z = LINE[-1][1]
    mesh([(XE + .02, Y0, z), (XE + .02, Y1, z), (XE + .02, Y1, z - k), (XE + .02, Y0, z - k)], [(0, 1, 2, 3)], CUT)


def top(x0, x1, m, dz=0.0):
    """surface between x0 and x1 on the ground line"""
    P = [(x0, float(np.interp(x0, *zip(*LINE))))] + [p for p in LINE if x0 < p[0] < x1] + [(x1, float(np.interp(x1, *zip(*LINE))))]
    n = len(P)
    return mesh([(x, y, z + dz) for y in (Y0, Y1) for x, z in P], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], m)


zat = lambda x: float(np.interp(x, *zip(*LINE)))
_P = {}


def picture(f, x, y, h, bright=1.0):
    """a real tree picture standing upright towards the viewer"""
    if f not in _P:
        im = bpy.data.images.load(TREES + f)
        w, hh = im.size
        a = np.array(im.pixels[:], np.float32).reshape(hh, w, 4)[..., 3] > .1
        ys, xs = np.where(a.any(1))[0], np.where(a.any(0))[0]
        m = bpy.data.materials.new(f)
        m.use_nodes = True
        N, L = m.node_tree.nodes, m.node_tree.links
        t = N.new("ShaderNodeTexImage"); t.image = im
        hsv = N.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value, hsv.inputs["Value"].default_value = 0.85, 1.25
        L.new(t.outputs[0], hsv.inputs["Color"])
        d, e, tr = N.new("ShaderNodeBsdfDiffuse"), N.new("ShaderNodeEmission"), N.new("ShaderNodeBsdfTransparent")
        e.inputs[1].default_value = 0.8
        L.new(hsv.outputs[0], d.inputs[0]); L.new(hsv.outputs[0], e.inputs[0])
        a1, a2 = N.new("ShaderNodeMixShader"), N.new("ShaderNodeMixShader")
        a1.inputs[0].default_value = 0.35
        L.new(e.outputs[0], a1.inputs[1]); L.new(d.outputs[0], a1.inputs[2])
        L.new(t.outputs[1], a2.inputs[0]); L.new(tr.outputs[0], a2.inputs[1]); L.new(a1.outputs[0], a2.inputs[2])
        L.new(a2.outputs[0], N["Material Output"].inputs[0])
        _P[f] = m, xs[0] / w, xs[-1] / w, ys[0] / hh, ys[-1] / hh, w / hh
    m, u0, u1, v0, v1, asp = _P[f]
    w = h * asp * (u1 - u0) / (v1 - v0)
    r = (math.cos(AZ), math.sin(AZ))
    z = zat(x)
    V = [(x + s * w / 2 * r[0], y + s * w / 2 * r[1], z + q * h) for s, q in ((-1, 0), (1, 0), (1, 1), (-1, 1))]
    o = mesh(V, [(0, 1, 2, 3)], m)
    uv = o.data.uv_layers.new()
    for i, c in enumerate(((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
        uv.data[i].uv = c


GH = (-16.6, 9.6, 14.0, 17.7)                                          # greenhouse: x, y of its corner, width of its two bays, length (masterplan 125); eaves 3.0, ridge 4.5 m assumed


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
    top(XW, -2.4, mat("BCA88C", 1, 0.12, None, 1, 1.5), 0.02)
    G = []
    for x in np.arange(-14.6, -2.9, 1.5):
        for y in np.arange(Y0 + .15, GH[1] - .8, 0.55):
            for _ in range(42):
                q = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized() * rnd.uniform(0.55, 1)
                G.append((x + q.x * .42, min(Y1, max(Y0, y + q.y * .33)), 0.52 + q.z * .42))
    for i, c in enumerate(("93A06C", "7F9160", "A8B386")):
        leaves(G[i::3], 0.12, mat(c, 0.8))
    W = [(x + rnd.gauss(0, .3), rnd.uniform(Y0, GH[1] - .8), rnd.uniform(.75, 1.0)) for x in np.arange(-14.6, -2.9, 1.5) for _ in range(45)]
    leaves(W, 0.10, mat("FFFDF8", 1))
    for x in (-18.6,):
        for y in np.arange(2.6, 28, 5.6):
            tree(x, y, 0, 4.6 + rnd.uniform(-.3, .4), 4.6, OLIVE, 0.10, 6000, 0.3, "7A6A58")


def road():
    top(-2.4, 27.6, mat(QUAY, 0.85, 0.05, (0.9, 0.45), 1, 2), 0.03)
    top(27.6, 28.4, mat("8D9A62", 0.95, 0.2, None, 1, 6), 0.03)
    top(28.4, 34.8, mat("9A9996", 0.95, 0.06, None, 1, 3), 0.01)
    for y in np.arange(0.6, 28, 3.0):
        cube(31.52, y, 0.01, 31.68, y + 1.5, 0.03, mat("F1EDE8"))
    top(34.8, 35.05, mat("E4DFD4"), 0.12)
    top(35.05, 37.4, mat("C2B3A6", 0.9, 0.06), 0.06)
    for y in (5, 17):
        bike(36.2, y, 0.06, 0)


def house(x0, x1, bx, by, file=HOUSE):
    """a piece of the building, cut on the front face of the slice"""
    if file == HOUSE:
        top(37.4, X_STEP, mat(QUAY, 0.85, 0.05, (0.9, 0.45), 1, 2), 0.05)
    LOOK = (("Cam", "CFDBE4", 0.05, 0.25), ("Glass", "CFDBE4", 0.05, 0.25), ("ROOF", "E6CFB4", 0.8, 1), ("Wood", "D3BFA9", 0.7, 1), ("Timber", "D3BFA9", 0.7, 1), ("Steel", "A8A9A5", 0.5, 1), ("Aluminium", "A8A9A5", 0.5, 1), ("Ahşap", "D3BFA9", 0.7, 1), ("Çelik", "A8A9A5", 0.5, 1), ("Metal", "A8A9A5", 0.5, 1), ("Deri", "B9A38D", 0.7, 1), ("Dokuma", "A2B6B5", 0.9, 1))
    for n, V, F in glb(file):
        if n.startswith("SITE"):
            continue
        V = V + (x0 - bx, Y0 - by, 0.05)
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
        for p, q in (((0, Y0, 0), (0, -1, 0)), ((x0, 0, 0), (-1, 0, 0)), ((x1, 0, 0), (1, 0, 0)), ((0, Y1, 0), (0, 1, 0)), ((0, 0, 0.051), (0, 0, -1))):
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
    M = {"glass": mat("CFDBE4", 0.05, 0, None, 0.45), "white": mat("FAF9F7", 0.6), "timber": mat("D3BFA9", 0.7)}
    for e in P:
        v = np.array(e["v"], float)[:, :3]
        q = np.c_[(v[:, :2] - m0) @ u - c0 + (x, y), v[:, 2] - z0 + 0.05]
        o = mesh(q, e["p"], next((M[k] for k in M if k in e["m"]), mat("B9B8B4", 0.5)))
    print("canopy", c, np.ptp(B, 0), np.ptp(A[:, 2]))


def river():
    bed0, bed1 = X_STEP + 65.73 - 60.18, X_STEP + 65.73 - 25.06
    top(X_STEP, bed0, mat("EDE8DE", 0.85, 0.04, (1.2, 0.5), 1, 2), 0.02)
    top(bed0, bed1, mat("CFCAC0", 0.9, 0.06, (3.0, 3.0), 1, 1.2), 0.01)
    x2 = X_STEP + 65.73 - 19.46
    top(bed1, x2, mat("A9AE84", 0.95, 0.18, None, 1, 3), 0.02)
    top(x2, XE, mat(QUAY, 0.85, 0.05, (0.9, 0.45), 1, 2), 0.02)
    zb = SCENE["bed"] - TOP
    w = mat("8FB4C0", 0.12, 0.05, None, 0.72, 0.6)
    a, b = bed0 - 0.02, bed1 + 0.3
    o = mesh([(a, Y0 - .03, zb + .15), (b, Y0 - .03, zb + .15), (b, Y1, zb + .15), (a, Y1, zb + .15)], [(0, 1, 2, 3)], w)
    o.visible_shadow = False
    grass(bed1 + .8, x2, Y0, Y1, 0, 0)
    P = [(x, y) for x, y in zip(np.random.default_rng(2).uniform(bed1 + .6, x2 - .1, 9000), np.random.default_rng(3).uniform(Y0, Y1, 9000))]
    for i, c in enumerate(("8D9A62", "A3AE7C")):
        leaves([(x, y, zat(x) + rnd.uniform(.02, .16)) for x, y in P[i::2]], 0.13, mat(c, 0.9), 0.4)
    for _ in range(150):
        reed(bed1 + rnd.uniform(-1.6, 0.3), rnd.uniform(Y0, Y1), zb, 46 + _ % 2, 0.45, 2.0, ("9CA873", "8A9A62"))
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


HX0, HX1 = 41.0, 69.0
ground()
croplands()
greenhouse()
road()
house(HX0, HX1, float(os.environ.get("BX", 4)), float(os.environ.get("BY", 12)))
LAB = "/mnt/project-files/final_review_2026-12-23/tools/models/n6_v122/n6.glb"
house(-1.0, 22.5, 98.0, float(os.environ.get("LY", -16)), LAB)        # the lab wing of the Research + Education Centre, real model
for x in (71.5, 87.0):                                              # slot drains
    cube(x - .1, Y0, 0, x + .1, Y1, 0.06, mat("26282A"))
canopy(int(os.environ.get("CN", 14)), 90.6, float(os.environ.get("CY", 16.5)))
river()
for f, x, y, h in (("alder2_0_green.png", 73.6, 24.5, 11.5), ("alder5_0_green.png", 78.5, 25.5, 10.0), ("alder1_0_green.png", 77.5, 15.5, 10.5), ("alder4_0_green.png", 73.4, 5.5, 9.0), ("alder1_0_green.png", 25.4, 24.0, 9.5), ("alder4_0_green.png", 25.4, 9.0, 8.0), ("alder3_0_green.png", 39.4, 26.0, 10.0),
                   ("alder5_0_green.png", 39.4, 17.0, 9.0), ("alder4_0_green.png", 39.4, 8.0, 8.5), ("alder2_0_green.png", 149.0, 24.5, 12.0), ("alder6_0_green.png", 143.6, 17.0, 8.5), ("alder1_0_green.png", 148.6, 9.5, 11.0),
                   ("alder4_0_green.png", 144.0, 5.0, 7.5)):
    picture(f, x, y, h)
for n, x, y, t in (("man_walk", 73, 9, 0), ("woman_walk", 78.5, 6, 90), ("man_pockets", 82, 11, 40), ("woman_wait", 82.8, 11.4, -30), ("man_walk2", 84.5, 20, 90), ("child", 85, 19.4, 90), ("woman_hurry", 98, 8, 180), ("man_pockets", 91, 5, 0),
                   ("woman_wait", 92, 5.4, 0), ("woman_walk", 93.5, 17, 20), ("man_walk", 95, 11, 90), ("child", 95.8, 11.4, 90), ("woman_hurry", 97.5, 22, 0), ("man_walk", 150, 9, 0), ("woman_walk", 150.6, 17, 180), ("woman_wait", 20.6, 9.0, 0),
                   ("man_pockets", 10.4, 13, 0), ("man_walk", 36.4, 22, 0), ("woman_walk", 80.5, 2.5, 90), ("child", 81.3, 2.8, 90)):
    who(n, x, y, zat(x) + 0.05, t)
bike(74.0, 14.0, 0.05, 0)

d = Vector((math.sin(AZ) * math.cos(EL), -math.cos(AZ) * math.cos(EL), math.sin(EL)))
cam = bpy.data.cameras.new("c")
cam.type, cam.ortho_scale, cam.clip_end = "ORTHO", float(os.environ.get("ORTHO", 180)), 900
co = bpy.data.objects.new("c", cam)
co.location, co.rotation_euler = Vector(((XW + XE) / 2, 14, 0)) + d * 300, d.to_track_quat("Z", "Y").to_euler()
S.collection.objects.link(co); S.camera = co
s = bpy.data.lights.new("s", "SUN")
s.energy, s.angle, s.color = 2.6, math.radians(3), (1, 0.96, 0.9)
so = bpy.data.objects.new("s", s)
so.rotation_euler = Vector((-0.62, -0.42, 0.85)).to_track_quat("Z", "Y").to_euler()
S.collection.objects.link(so)
w = S.world = bpy.data.worlds.new("w"); w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.9, 0.95, 1, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.7
S.render.engine = "CYCLES"
S.cycles.device, S.cycles.samples, S.cycles.use_denoising = "CPU", 8 if LOW_ else 20, True
S.cycles.max_bounces, S.cycles.transparent_max_bounces = 4, 32
S.render.threads_mode, S.render.threads = "FIXED", 2
S.render.film_transparent = True
PXH = int(os.environ.get("PXH", 1130))
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 4200, PXH, 40 if LOW_ else 100
S.view_settings.view_transform = "Standard"
S.render.image_settings.file_format, S.render.image_settings.color_mode = "PNG", "RGBA"
S.render.filepath = OUT_
json.dump({"mid": [(XW + XE) / 2, 14, 0], "ortho": cam.ortho_scale, "az": AZD, "el": ELD, "px": [4200, PXH], "line": LINE}, open(OUT_[:-4] + ".json", "w"))
bpy.ops.render.render(write_still=True)
print("RESULT ok")
