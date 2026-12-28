# -*- coding: utf-8 -*-
"""Bergama: river water V7 for the Octane blocks: a real body of water with simulated waves.  v4, 28 Dec 2026
v4: Aras "our river doesnt really looks like a river": the bed shows, colour darker with depth, streaks along the current, thin foam at and behind stones, wider wet edges (bergama_water_streaks_v1.py)
v3: any block. Level of the water from the block itself (bergama_water_v7_prep_v1.py); simulation of a river to high y mirrored back; wet line also on quays and steps
Run     blender.exe --background --python bergama_octane_water_v4.py -- <block> V7-<view>        views as in v1 (shore2 = close up at double size, full, stones ...)
Before  bergama_water_v7_prep_v1.py (ground, level, ducks), bergama_water_liquid_v1.py (current), bergama_water_waves_v1.py (waves)
What    The painted layer of V1 to V6 is gone.  Closed water body, bent light 1.333, real loss and scatter of light with depth (table BODY); surface = the simulated waves as true shape;
        dark wet line on stones and bank; mirrors the real bank, plants and people and the soft sky of V6.  Leaves lie on the waves.
Writes  output/bergama_octane/water/<block>_V7-<view>_{sun,sky,mirror,mask}.npy;  picture: bergama_water_tone_v2.py
Works when the .txt has no FLAG line."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy, bmesh
import bergama_water_streaks_v1 as MARK
ARG = sys.argv[sys.argv.index("--") + 1:][:2]
OPEN = "open" in sys.argv               # third word "open": one more light pass, the sky mirrored in the water without deck and walls; the picture mixes half of it into dark mirrored places
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [ARG[0], "V6-full"]
_t = open(os.path.join(HERE, "bergama_octane_water_v1.py"), encoding="utf-8").read()
__file__ = os.path.join(HERE, "bergama_octane_water_v1.py")
exec(compile(_t[:_t.index("\nfor KEY in KEYS:")], "water_v1", "exec"), globals())
MODE = ARG[1]
VER, VN = MODE.split("-")
VIEW["shore2"] = (.43, .62, .36, .36, 3840, 500)
VIEW["edge2"] = (.36, .64, .20, .20, 5760, 500)
# light in the water per metre: what is swallowed and what is scattered back (red, green, blue).  Their sum = how cloudy; scatter / sum = colour of deep water
# fitted to the light of the accepted colour (V6): share scattered w = 1 - ((1 - R) / (1 + R))^2 with R = light coming back out of the water, sun + sky; first render gave R as this rule says
BODY = {"swallow": (2.4, 1.45, 1.5), "scatter": (.36, .46, .52)}      # red goes first: stones turn greener with depth, the first 20 cm stay clear
STREAK = .025                           # mean steepness of the streaks along the current
FINE = .032                             # steepness of the ripples below 5 cm, only in lively water
WET = ((.04, .16), (.08, .15), (.13, .13))      # wet line in three layers: height above the water, cover; together about a third darker, soft upper edge
INDEX = 1.36                            # real water 1.333; a little more, so the bank mirrors as clearly as in photos from lower down (look choice)
GLINT = (51.0, 53.0, 60.0)              # bright ring in the mirror sky, seen only by the steepest crests: few small sun glints (look choice)
S = 24.0
B_HARD = KEY.startswith(("c1_", "j_", "i2_", "g_", "b1_", "d2_"))      # straight walls and steps: no plants over the water


_q = np.load(os.path.join(OUT, KEY + "_prep.npz"))
REL, LEVEL = _q["rel"].astype(np.float32), _q["level"].astype(np.float32)        # ground above the water and level of the water, 1200 x 1200, true directions
TURN = DOWN() > 0                       # the simulation runs to low y; this block's river runs to high y: mirrored
FIT = np.linalg.lstsq(np.stack([a.ravel()[::97] for a in (*np.meshgrid((np.arange(1200) + .5) / 50 - 12, (np.arange(1200) + .5) / 50 - 12), np.ones((1200, 1200)))], 1), LEVEL.ravel()[::97], rcond=None)[0]


def plane(x, y):
    """level of the still water at x, y"""
    q, p = np.clip((np.asarray(x) + 12) * 50 - .5, 0, 1198.99), np.clip((np.asarray(y) + 12) * 50 - .5, 0, 1198.99)
    i, j = q.astype(int), p.astype(int)
    s, t = q - i, p - j
    return (LEVEL[j, i] * (1 - s) + LEVEL[j, i + 1] * s) * (1 - t) + (LEVEL[j + 1, i] * (1 - s) + LEVEL[j + 1, i + 1] * s) * t


def pick(a, x, y):
    """value of a wave grid (28 x 28 m) at x, y"""
    n = a.shape[0]
    q, p = np.clip((x + 14) / 28 * n - .5, 0, n - 1.001), np.clip((y + 14) / 28 * n - .5, 0, n - 1.001)
    i, j = q.astype(int), p.astype(int)
    s, t = q - i, p - j
    return (a[j, i] * (1 - s) + a[j, i + 1] * s) * (1 - t) + (a[j + 1, i] * (1 - s) + a[j + 1, i + 1] * s) * t


def body(h, Z, m, n=1360):
    """closed body: waves on top, walls and floor hidden in the ground and behind the cut faces"""
    g = np.linspace(-11.988, 11.988, n)
    X, Y = np.meshgrid(g, g)
    i = lambda q: np.clip(((q + 12) * 50).astype(int), 0, 1199)
    rel = blur(Z.astype(np.float32), 1.0)[np.ix_(i(g), i(g))]
    wet = rel < .03
    for _ in range(4 if B_HARD else 45):                    # 80 cm into the bank, hidden in the ground: the height map takes plants that hang over the water for land, so holes were left at the shore
        w = wet.copy(); w[1:] |= wet[:-1]; w[:-1] |= wet[1:]; w[:, 1:] |= wet[:, :-1]; w[:, :-1] |= wet[:, 1:]; wet = w
    c = wet[1:, 1:] & wet[:-1, 1:] & wet[1:, :-1] & wet[:-1, :-1]
    top = plane(X, Y) + pick(h, X, Y)
    lab = np.full(n * n, -1)
    j, k = np.nonzero(c)
    q = j * n + k
    F = np.stack([q, q + 1, q + n + 1, q + n], 1)
    use = np.unique(F)
    lab[use] = np.arange(len(use))
    V = np.stack([X.ravel()[use], Y.ravel()[use], top.ravel()[use]], 1)
    low = V.copy(); low[:, 2] = float((LEVEL + REL).min()) - .05
    F = lab[F]
    m_ = len(use)
    E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]])
    key = np.minimum(E[:, 0], E[:, 1]).astype(np.int64) * m_ + np.maximum(E[:, 0], E[:, 1])
    _, first, cnt = np.unique(key, return_index=True, return_counts=True)
    R_ = E[first[cnt == 1]]                                 # outline
    A = np.concatenate([F, F[:, ::-1] + m_, np.stack([R_[:, 1], R_[:, 0], R_[:, 0] + m_, R_[:, 1] + m_], 1)]).astype(np.int32)
    V = np.concatenate([V, low]).astype(np.float32)
    me = bpy.data.meshes.new("water_real")
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel())
    me.loops.add(A.size); me.loops.foreach_set("vertex_index", A.ravel())
    me.polygons.add(len(A)); me.polygons.foreach_set("loop_start", np.arange(0, A.size, 4, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.arange(len(A)) < len(F))
    uv = me.uv_layers.new(name="UVMap")
    uv.data.foreach_set("uv", ((V[A.ravel(), :2] + 12) / S).astype(np.float32).ravel())
    me.update(calc_edges=True)
    bad = me.validate()
    o = bpy.data.objects.new("water_real", me)
    bpy.context.scene.collection.objects.link(o)
    me.materials.append(m)
    log("water body: %d points, grid %.1f mm, %d wall faces%s" % (len(V), 24000 / n, len(R_), ", FLAG mesh had faults" if bad else ""))
    return o


def film(w, foam):
    """thin foam lying on the waves"""
    o = w.copy()
    o.data = me = w.data.copy()
    o.name = "water_foam"
    bpy.context.scene.collection.objects.link(o)
    b = bmesh.new()
    b.from_mesh(me)
    n, big = foam.shape[0], foam
    for _ in range(3):                                      # faces next to foam stay too
        big = np.maximum.reduce([big, np.roll(big, 2, 0), np.roll(big, -2, 0), np.roll(big, 2, 1), np.roll(big, -2, 1)])
    at = lambda c: big[int(np.clip((c.y + 12) / S * n, 0, n - 1)), int(np.clip((c.x + 12) / S * n, 0, n - 1))]
    bmesh.ops.delete(b, geom=[f for f in b.faces if not f.smooth or at(f.calc_center_median()) < .02], context="FACES")
    for v in b.verts:
        v.co.z += .0015
    b.to_mesh(me); b.free()
    m, nt, u = mat("water_foam", "OctaneDiffuseMaterial")
    u.inputs["Diffuse"].default_value = (.72, .74, .72)
    nt.links.new(tex(nt, picture("foam", foam)), u.inputs["Opacity"])
    me.materials.clear(); me.materials.append(m)
    log("foam: %d faces" % len(me.polygons))
    return o


def wet_line(sc, top_, cover, lift):
    """thin dark film on stones, soil and bed around the waterline, a little above the ground itself"""
    V, F, k = [], [], 0
    r = np.random.default_rng(5)
    for o in sc.objects:
        if o.type != "MESH" or not o.name.startswith(("site__bank", "site__soil", "site__ground", "site__riverbed", "site__quay", "site__step", "site__terrace", "site__kerb", "site__rock", "site__lawn", "site__meadow", "site__wall", "stones__a", "stones__b", "stones__c")):
            continue
        b = bmesh.new()                                     # big faces of walls and steps are cut along the two edges of the wet line
        b.from_mesh(o.data)
        up_ = {q: q.co.z - (FIT[0] * q.co.x + FIT[1] * q.co.y + FIT[2]) for q in b.verts}
        far = [f for f in b.faces if min(up_[q] for q in f.verts) > .4 or max(up_[q] for q in f.verts) < -.4]
        bmesh.ops.delete(b, geom=far, context="FACES")
        for z in (-.05, top_):
            bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, FIT[2] + z), plane_no=(-FIT[0], -FIT[1], 1.0))
        bmesh.ops.triangulate(b, faces=b.faces[:])
        b.verts.index_update()
        v = np.array([q.co[:] for q in b.verts], np.float32).reshape(-1, 3)
        t = np.array([[q.index for q in f.verts] for f in b.faces], np.int32).reshape(-1, 3)
        b.free()
        if not len(t):
            continue
        a_ = np.linalg.norm(np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]), axis=1) / 2
        up_ = v[:, 2] - plane(v[:, 0], v[:, 1])
        c = up_[t].mean(1)
        e = top_ * np.where(a_ < .004, 1 + .5 * np.sin(v[t[:, 0], 0] * 2.1 + 3 * np.sin(v[t[:, 0], 1] * 1.3)) * .8, 1.0)      # wavy edge on earth, straight on walls
        q = (c > -.05) & (c < e) & (np.abs(v[t, :2]) < 12.001).all((1, 2))
        t = t[q]
        if not len(t):
            continue
        nm = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
        N_ = np.zeros_like(v)
        for a in (0, 1, 2):
            np.add.at(N_, t[:, a], nm)
        N_ /= np.linalg.norm(N_, axis=1, keepdims=True) + 1e-12
        us, inv = np.unique(t, return_inverse=True)
        V.append(v[us] + N_[us] * lift); F.append(inv.reshape(-1, 3) + k); k += len(us)
    if not F:
        log("FLAG no wet line")
        return None
    V, F = np.concatenate(V), np.concatenate(F)
    me = bpy.data.meshes.new("wet_line")
    me.from_pydata(V.tolist(), [], F.tolist())
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    o = bpy.data.objects.new("wet_line", me)
    sc.collection.objects.link(o)
    m, nt, u = mat("wet_line", "OctaneGlossyMaterial")
    u.inputs["Diffuse"].default_value, u.inputs["Roughness"].default_value, u.inputs["Opacity"].default_value = (.030, .026, .020), .30, cover
    me.materials.append(m)
    log("wet line: %d faces" % len(F))
    return o


def sky2():
    """mirror sky of V6 with broader, stronger clouds and the thin bright ring for glints"""
    h, w = 512, 1024
    el = (np.arange(h) + .5) / h * 180 - 90
    s = sst(.46, .80, np.sin(np.radians(el))[:, None, None])
    c = np.array([.26, .33, .37]) * (1 - s) + np.array([3.2, 3.6, 3.9]) * s
    q = waves(21, 1.5, 9.0, stretch=1.6, n=1024)[:h, :w]
    c = c * np.clip(1 + .40 * (q - q.mean()) / q.std(), .3, 1.9)[..., None]
    c = np.where(el[:, None, None] < 0, np.array([.30, .33, .33]), c)
    az = (np.arange(w) + .5) / w * 360.0
    c = np.where((((el > GLINT[0]) & (el < GLINT[1]))[:, None] & ((az % 45.0) < 7.0)[None, :])[..., None], np.array([1.0, .93, .82]) * GLINT[2], c)      # short pieces of the ring: single points, not closed loops round a crest
    return picture("sky", c)


def main2():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(BL, KEY + ".blend"))
    sc = bpy.context.scene
    k = next(n for g in bpy.data.node_groups for n in g.nodes if n.bl_idname == "OctanePathTracingKernel")
    q = np.load(os.path.join(OUT, KEY + "_V7_surface.npz"))
    h, live = q["h"].astype(np.float64), q["live"]
    if SIDEWAYS():
        h, live = h.T, live.T
    elif TURN:
        h, live = h[::-1], live[::-1]
    top = next(o for o in sc.objects if o.name.startswith("water__top"))
    side = [o for o in sc.objects if o.name.startswith("water__side")]
    g = (np.arange(1200) + .5) / 50 - 12
    Z = REL
    X, Y = np.meshgrid(g, g)
    lev = LEVEL + pick(h, X, Y)
    run = F.river(Z.T if SIDEWAYS() else Z[::-1] if TURN else Z, 0.0, across=None)
    lv = F.leaves
    F.leaves = lambda a_, b_, c_: lv(a_, b_, c_, wide=.045, held=9)
    afloat = leaves(sc, run, lev) if os.environ.get("BGA_OLD") == "1" else []      # our simple leaves are out: library only

    # ripples below 5 cm: as a slope picture, where the water is lively
    a = up(pick(live, X[::3, ::3], Y[::3, ::3]).astype(np.float32))
    f = FINE * waves(3, .022, .05, -65, 1, 1.0) * a
    us, vs = q["u"], q["v"]                                 # current in the true directions of the block
    if SIDEWAYS():
        us, vs = vs.T, us.T
    elif TURN:
        us, vs = us[::-1], -vs[::-1]
    streak, foam = MARK.marks(REL > 0, pick(us, X, Y), pick(vs, X, Y))
    f = f + STREAK * up(streak)
    log("foam covers %.2f %% of the water" % (100 * (foam > .3).sum() / foam.size / max((REL < 0).mean(), 1e-6)))
    gy, gx = np.gradient(f, SIZE / PX)
    nrm = np.stack([-gx, -gy, np.ones_like(f)], -1)
    nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)

    m, nt, u = mat("water_real", "OctaneSpecularMaterial")
    nt.links.new(tex(nt, picture("fine", nrm * .5 + .5)), u.inputs["Normal"])
    u.inputs["Index of refraction"].default_value, u.inputs["Roughness"].default_value, u.inputs["Fake shadows"].default_value = INDEX, 0.0, True
    u.inputs["Transmission"].default_value, u.inputs["Reflection"].default_value = (1.0, 1.0, 1.0), (1.0, 1.0, 1.0)
    s = nt.nodes.new("OctaneScattering")
    for nm, c in (("Absorption", BODY["swallow"]), ("Scattering", BODY["scatter"])):
        top_ = 10.0
        r = nt.nodes.new("OctaneRGBColor")
        r.a_value = tuple(x / top_ for x in c)
        nt.links.new(r.outputs[0], s.inputs[nm])
    deep = float(np.percentile(-REL[REL < -.02], 25))        # shallow rivers are cloudier by the ratio to the 40 cm of the first pictures, so the colour stays one
    s.inputs["Density"].default_value, s.inputs["Invert absorption"].default_value = top_ * float(np.clip(.40 / deep, 1, 1.6)), False
    log("water cloudier x %.2f (depth %.2f m)" % (np.clip(.40 / deep, 1, 1.6), deep))
    nt.links.new(s.outputs[0], u.inputs["Medium"])
    w = body(h, Z, m)
    fo = film(w, foam)
    top.hide_render = True
    wl = [q for q in (wet_line(sc, a_, b_, .0015 + .001 * i_) for i_, (a_, b_) in enumerate(WET)) if q]
    wl.append(fo)
    ms, nt, u = mat("water_cut", "OctaneDiffuseMaterial")
    u.inputs["Diffuse"].default_value = tuple(lin("334546") * .9)
    for o in side:
        o.data.materials.clear(); o.data.materials.append(ms)

    # the sky for mirror rays only: the soft sky of V6
    wt = sc.world.node_tree
    out, env = (next(n for n in wt.nodes if n.bl_idname == q) for q in ("OctaneEditorWorldOutputNode", "OctaneTextureEnvironment"))
    vis, j = wt.nodes.new("OctaneTextureEnvironment"), wt.nodes.new("OctaneSpherical")
    im = tex(wt, sky2())
    wt.links.new(j.outputs[0], im.node.inputs["Projection"]); wt.links.new(im, vis.inputs["Texture"]); wt.links.new(vis.outputs[0], out.inputs["Visible Environment"])
    vis.inputs["Reflections"].default_value, vis.inputs["Backplate"].default_value, vis.inputs["Refractions"].default_value = True, False, False
    sun = next(n for n in bpy.data.objects["sun"].data.node_tree.nodes if n.bl_idname == "OctaneTextureEmission").inputs["Power"]
    sky, mir = env.inputs["Power"], vis.inputs["Power"]
    mir.default_value = sky.default_value

    cx, cy, fw, fh, full, spp = VIEW[VN]
    cam = sc.camera
    cam.data.lens /= fw
    cam.data.shift_x, cam.data.shift_y = (cx - .5) / fw, (.5 - cy) * 9 / 16 / fw
    W, H = round(full * fw), round(full * 9 / 16 * fh)
    path = os.path.join(OUT, "%s_%s" % (KEY, MODE))
    if OPEN:
        for o in sc.objects:
            if o.type in ("MESH", "CURVE", "EMPTY") and o not in side + [w] + afloat + wl:
                o.hide_render = True
        shutil.copy(os.path.join(BL, "_card_sky.npy"), os.path.join(OUT, "_card_open.npy"))
        sun.default_value = sky.default_value = 0.0
        a = R.raw(sc, path + "_open", W, H, spp, k, True, log)
        np.save(path + "_open.npy", a)
        log("open sky in the water: mean %.4f" % a[..., :3].mean())
        return
    for q, f_ in (("sun", "sun"), ("sky", "sky"), ("mirror", "sky")):
        shutil.copy(os.path.join(BL, "_card_%s.npy" % f_), os.path.join(OUT, "_card_%s.npy" % q))
    warm = json.load(open(next(q for q in (os.path.join(d_, "sun_colour.json") for d_ in (BL, OUT)) if os.path.isfile(q))))      # written by the blocks script
    R.split(sc, path, W, H, spp, k, {"sun": sun, "sky": sky, "mirror": mir}, {"sun": warm, "sky": None, "mirror": None}, OUT, log)
    sun.default_value = sky.default_value = mir.default_value = 0.0
    g_, nt, u = mat("glow", "OctaneDiffuseMaterial")
    e_ = nt.nodes.new("OctaneTextureEmission")
    e_.inputs["Texture"].default_value, e_.inputs["Power"].default_value, e_.inputs["Surface brightness"].default_value = (1, 1, 1), 1.0, True
    for q in e_.inputs:
        if any(x in q.name.lower() for x in ("illum", "visible on diffuse", "visible on specular", "visible on scatter")):
            q.default_value = False
    nt.links.new(e_.outputs[0], u.inputs["Emission"]); u.inputs["Diffuse"].default_value = (0, 0, 0)
    for o in side + [w] + afloat + wl:
        o.data.materials.clear(); o.data.materials.append(g_)
    a = R.raw(sc, path + "_mask", W, H, 64, k, False, log)
    log("mask: water covers %.3f of the picture" % (a[..., 1] > .5 * a[..., 1].max()).mean())


try:
    main2()
except Exception:
    import traceback
    log("FLAG stopped: " + traceback.format_exc())
finally:
    open(os.path.join(OUT, "%s_%s%s.txt" % (KEY, MODE, "_open" if OPEN else "")), "w", encoding="utf-8").write("\n".join(LOG))
