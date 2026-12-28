# -*- coding: utf-8 -*-
"""Bergama: detail of the people close to the camera: skin from the 8K pictures cut into four quarters, real strands for hair, brows, lashes and beard, wet lid line, a small smile, woven cloth in metres.  v1, 28 Dec 2026.
Run by bergama_people_cafe_v1.py (exec, same names), no run of its own.  Aras 28 Dec: "they can get more detailed and more photo realistic", "are you using the fabric material from our orbx library" """
FRONT = ("job_caf_front_w", "job_caf_front_m")
IRIS = {"job_caf_front_m": "80502E", "job_caf_front_w": "A06C40", "job_caf_guest": "7A8878"}      # the preset draws a colour of its own each time
SMILE = {"job_caf_front_w": .32, "job_caf_front_m": .25, "job_caf_tray": .25, "job_caf_guest": .10}
SKIN = {"job_caf_front_w": dict(redness=.75, splotches=.35, freckles=.15, normal=1.3, rough=1.3), "job_caf_front_m": dict(redness=1.0, splotches=.35, freckles=0, normal=1.3, rough=1.2), "job_caf_guest": dict(rough=1.3)}      # redness, normal: factor on the preset's value; the others are values (our choice by eye)
QUARTER = {True: {2: 4096, 3: 2048, 0: 1024, 1: 512}, False: {2: 2048, 3: 1024, 0: 512, 1: 512}}      # quarter of the skin picture: 2 head, 3 arms and hands, 0 trunk, 1 back and feet; the 8K original has 4096 per quarter
STRANDS = {"regular_hair": (15000, 13, .00007, .00020, 1.0), "eyebrows": (1500, 6, .00007, .00011, .8), "eyelashes": (500, 6, .00008, .00012, .5), "face_hair": (5000, 6, .00007, .00012, .8)}      # most strands, points on each, thinnest and thickest hair in metres, brightness
KEEP = {("job_caf_front_m", "face_hair"): .55}             # share of the strands that stays: a thinner moustache
FABRIC = {                                                  # complete .orbx materials: (top, trousers)
    "job_caf_front_w": ("gsg_LinenFabric_Red_Washed_Linen_Fabric", "gsg_DenimFabric_Black_Denim_Fabric"),
    "job_caf_front_m": ("gsg_LinenFabric_White_Washed_Linen_Fabric", "gsg_DenimFabric_Dark_Indigo_Denim_Fabric"),
    "job_caf_tray": ("gsg_LinenFabric_White_Washed_Linen_Fabric", "gsg_DenimFabric_Dark_Indigo_Denim_Fabric"),
    "job_caf_guest": ("gsg_CottonFabric_Navy_Blue_Jersey_Knit_Cotton_Fabric", "gsg_DenimFabric_Khaki_Denim_Fabric")}
APRON = "gsg_DenimFabric_Black_Denim_Fabric"
HAIR, WHOLE = {}, {}


def hero_face(key, h, ctx):
    """8K skin set, eye colour, uneven skin, a small smile"""
    q = h.skin.nodes.get("Color").image
    n = os.path.basename(bpy.path.abspath(q.filepath))
    h.skin.texture.set(os.path.join("textures", h.gender, "Default 8K", n))
    log("  %s: skin %s, preset values %s" % (key, n, {a: b for a, b in h.skin.as_dict().items() if a != "texture.set"}))
    s = h.skin
    for a, v in SKIN.get(key, {}).items():
        t = getattr(s, {"normal": "normal_strength", "rough": "roughness_multiplier"}.get(a, a))
        t.value = t.value * v if a in ("redness", "normal") else v if a == "rough" else max(t.value, v)
    if key in IRIS:
        h.eyes.iris_color.value = (*lin(IRIS[key]), 1)
    if key in SMILE:
        old = {k.name for k in h.objects.body.data.shape_keys.key_blocks}
        h.expression.set(pick(h.expression.get_options(ctx), "Smile"))
        new = [k for k in h.objects.body.data.shape_keys.key_blocks if k.name not in old or "smile" in k.name.lower() and k.value == 1]
        for k in new:
            k.value = SMILE[key]
        if len(new) != 1:
            log("FLAG", key, "smile: keys", [k.name for k in new])


def tubes(name, P, d, rnd):
    """strands (n, points, 3) of diameter d as thin three sided tubes, pointed at the tip"""
    n, m = P.shape[:2]
    T = np.gradient(P, axis=1); T /= np.maximum(np.linalg.norm(T, axis=2, keepdims=True), 1e-9)
    ref = np.cross(P[:, -1] - P[:, 0], rnd.normal(size=(n, 3)))[:, None]
    A = np.cross(T, np.broadcast_to(ref, T.shape)); A /= np.maximum(np.linalg.norm(A, axis=2, keepdims=True), 1e-9)
    B = np.cross(T, A)
    r = (d / 2)[:, None, None] * (1 - .7 * np.linspace(0, 1, m) ** 2)[None, :, None]
    V = np.stack([P + r * (A * math.cos(a) + B * math.sin(a)) for a in (0, 2.0944, 4.18879)], 2).reshape(-1, 3)
    i = (np.arange(n)[:, None, None] * m + np.arange(m - 1)[None, :, None]) * 3
    k, l = np.arange(3)[None, None], (np.arange(3) + 1)[None, None] % 3
    F = np.stack([i + k, i + l, i + 3 + l, i + 3 + k], -1).reshape(-1, 4)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32))
    me.update(calc_edges=True)
    w = F.ravel() // 3                                      # u = the strand's own number, v = root to tip
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.stack([rnd.rand(n)[w // m] * .98 + .01, (w % m) / (m - 1) * .96 + .02], 1).astype(np.float32).ravel())
    me.shade_smooth()
    return me


def hero_hair(key, h, ctx):
    """the posed hairs of the library as strands: hair, brows, lashes, beard"""
    from HumGen3D.human.hair import haircards as HC
    out, rnd = [], np.random.RandomState(sum(map(ord, key)))
    try:
        h.hair.set_hair_quality("high")
    except Exception as x:
        log("FLAG", key, "hair quality", repr(x)[:150])
    every = [m for m in h.objects.body.modifiers if m.type == "PARTICLE_SYSTEM"]
    for q, (most, pts, thin_, thick, bright) in STRANDS.items():
        if q == "face_hair" and h.gender != "male":
            continue
        mods = list(getattr(h.hair, q).modifiers)
        if not mods:
            continue
        for m in every:
            m.show_viewport = any(m.name == w.name for w in mods)
        ctx.view_layer.update()
        S = HC.extract_strands(h, mods, ctx, HC.FACE_SETTINGS, max_strands=most, stations=pts)
        P = S.points
        if not len(P):
            log("FLAG", key, "no strands for", q)
            continue
        real, w, d = float(S.weights.sum()), S.weights, S.diameters.mean(1)
        some = min(1.0, most / len(P)) * KEEP.get((key, q), 1.0)
        on = rnd.rand(len(P)) < some
        w = w / min(1.0, most / len(P))
        if q == "regular_hair":                             # single hairs far outside the others go (Aras 28 Dec: "her hair has a some kind of artifact around it")
            c = P[:, 0].mean(0); v = P[:, pts // 2:] - c; R_ = np.linalg.norm(v, axis=2)
            a = ((np.arctan2(v[..., 1], v[..., 0]) / 6.28319 + .5) * 18).astype(int) % 18
            b = np.clip((np.arcsin(np.clip(v[..., 2] / np.maximum(R_, 1e-6), -1, 1)) / math.pi + .5) * 10, 0, 9).astype(int)
            far, g = np.zeros(R_.shape, bool), a * 10 + b
            for z in np.unique(g):
                far |= (g == z) & (R_ > np.percentile(R_[g == z], 92) + .006)
            on &= ~(far.any(1) & (rnd.rand(len(P)) > .12))      # one in eight stays: a few short strands on the outline
        P, d = P[on], np.clip(d[on] * np.sqrt(w[on]), thin_, thick)
        me = tubes("strands_" + q, P, d, rnd)
        col = lin(H[CAST[key][6]]) * bright
        s = np.clip(1 + rnd.normal(0, .22, 256) + np.interp(np.arange(256), np.arange(0, 257, 32), rnd.normal(0, .15, 9)), .5, 1.8)
        a = col * s[None, :, None] * np.linspace(.75, 1.15, 64)[:, None, None]
        out.append((q, me, json.dumps(dict(col=save(a, "%s__strands_%s_d" % (key, q)), strand=True))))
        log("  %s: %s %d strands of %.0f hairs, %.2f mm thick, %d triangles" % (key, q, len(P), real, 1000 * d.mean(), len(me.polygons) * 2))
    for m in every:
        m.show_viewport = False
    from mathutils.bvhtree import BVHTree                   # the whole posed body: the library cuts the skin away under the clothes
    o = h.objects.body
    cut_ = [m for m in o.modifiers if m.type == "MASK" and m.show_viewport]
    for m in cut_:
        m.show_viewport = False
    ctx.view_layer.update()
    dg = ctx.evaluated_depsgraph_get(); e = o.evaluated_get(dg); me = e.to_mesh()
    WHOLE[key] = BVHTree.FromPolygons([o.matrix_world @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons])
    e.to_mesh_clear()
    for m in cut_:
        m.show_viewport = True
    ctx.view_layer.update()
    return out


def hang(key):
    """the strands as objects; made after the library's own objects are cleared away"""
    out = []
    for q, me, row in HAIR.pop(key, []):
        o = bpy.data.objects.new("part_strands_" + q, me)
        bpy.context.scene.collection.objects.link(o)
        o["hex"], o["rough"], o["metal"], o["row"] = "3D2B20", .35, 0.0, row
        out.append(("gear", "strands_" + q, o))
    return out


def deflate(key, parts, BN, slack=.010, keep=.62):
    """shirts hang closer to the body: what stands off more than 1 cm loses a third of it; collar and cuffs stay (the sleeves looked blown up)"""
    body_ = WHOLE.pop(key)
    still = [(np.array(BN["neck"][1][:]), .13)] + [(np.array(BN["hand." + s][0][:]), .06) for s in "LR"]
    n, big, far = 0, 0, []
    for k, m, o in parts:
        if k != "cloth" or re.search("jeans|chinos|pants|skirt|shorts", m):
            continue
        for v in o.data.vertices:
            q = body_.find_nearest(v.co, .20)
            if q[0] is None:
                continue
            d = v.co - q[0]; L = d.length
            if L > slack:
                f = min(min(max((np.linalg.norm(np.array(v.co[:]) - c) - r) / .06, 0), 1) for c, r in still)
                new = L - min((L - slack) * (1 - keep), .015); far.append(L)
                v.co = q[0] + d * (1 + (new / L - 1) * f)
                n += 1; big = max(big, (L - new) * f)
        o.data.update()
    log("  %s: %d points of the shirt closer to the body, %.1f mm at most; they stood off %s mm (half, 90 %%, 99 %%)" % (key, n, 1000 * big, (1000 * np.percentile(far or [0], (50, 90, 99))).round()))


def quarters(key, parts):
    """the skin's material becomes four, one per quarter of its picture, each quarter fills its own picture"""
    for o in [o for k, _, o in parts if k == "skin"][:1]:
        me = o.data
        if not me.uv_layers:
            log("FLAG", key, "skin without UVs"); return
        old = next(l for l in me.uv_layers if l.active_render)
        uv = np.empty(len(me.loops) * 2, np.float32); old.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
        tot = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_total", tot)
        st = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_start", st)
        mid = np.add.reduceat(uv, st, 0) / tot[:, None]
        q = (mid[:, 0] % 1 >= .5).astype(int) + 2 * (mid[:, 1] % 1 >= .5)
        first = len(me.materials); src = me.materials[int(np.bincount([p.material_index for p in me.polygons]).argmax())]
        name = old.name
        for _ in range(4):
            me.materials.append(src.copy())
        new = me.uv_layers.new(name="crop")
        Q = np.repeat(q, tot)
        new.data.foreach_set("uv", ((uv - np.stack([Q % 2, Q // 2], 1) * .5) * 2).astype(np.float32).ravel())
        me.polygons.foreach_set("material_index", (first + q).astype(np.int32))
        me.uv_layers.active = me.uv_layers["crop"]; me.uv_layers[name].active_render = True
        o["first"] = first


def slot_size(o, i, size):
    f = o.get("first")
    return size if f is None or i < f else min(size, QUARTER[o_key(o) in FRONT][i - f])


def o_key(o):
    return o.get("who", "")


def hero_normal(m, key, kind, o=None, i=0):
    """the source's own normal picture, once per source and size; skin: its quarter of the 8K picture, pores a little stronger"""
    c = [n.image for n in m.node_tree.nodes if n.bl_idname == "ShaderNodeTexImage" and n.image and re.search(r"norm|_N(_|\.|$)", n.image.name, re.I) and "aged" not in n.image.name]
    if not c:
        return None
    f = o.get("first") if o is not None else None
    skin = f is not None and i >= f
    n = slot_size(o, i, 4096) if skin else min(2048 if kind == "cloth" and key in FRONT else 1024, max(c[0].size))
    boost = SKIN.get(key, {}).get("normal", 1.0) if skin else 1.0
    name = "hg_nor_" + re.sub(r"\W+", "_", re.sub(r"\.\d{3}$", "", c[0].name)).strip("_").lower() + ("_q%d_%02d" % (i - f, boost * 10) if skin else "") + "_%d" % n
    rel = "tex/%s.jpg" % name
    if not os.path.isfile(os.path.join(KIT, rel)):
        q = c[0]
        if not skin:
            q = q.copy(); q.scale(n, n)
        W_, H_ = q.size
        a = np.empty(W_ * H_ * 4, np.float32); q.pixels.foreach_get(a); a = a.reshape(H_, W_, 4)[..., :3]
        if skin:
            k = i - f; a = a[(k // 2) * H_ // 2:(k // 2 + 1) * H_ // 2, (k % 2) * W_ // 2:(k % 2 + 1) * W_ // 2]
            s = a.shape[0] // n
            if s > 1:
                a = a.reshape(n, s, n, s, 3).mean((1, 3))
            a = a.copy(); a[..., :2] = np.clip((a[..., :2] - .5) * boost + .5, 0, 1)
        else:
            bpy.data.images.remove(q)
        tmp = save(a, name + "_part%d" % PART, True)
        os.replace(os.path.join(KIT, tmp), os.path.join(KIT, rel))
    return rel


def wet_lid(o, eye, i, a):
    """the skin that touches the eyeball shines: a thin wet line along the lids"""
    from mathutils.kdtree import KDTree
    K_ = KDTree(len(eye.data.vertices))
    for v in eye.data.vertices:
        K_.insert(v.co, v.index)
    K_.balance()
    me, n, N = o.data, a.shape[0], 0
    uv, r = me.uv_layers["crop"].data, max(2, a.shape[0] // 500)
    near = {}
    for p in me.polygons:
        if p.material_index != i:
            continue
        for l in p.loop_indices:
            v = me.loops[l].vertex_index
            if v not in near:
                near[v] = K_.find(me.vertices[v].co)[2] < .0016
            if near[v]:
                x, y = int(uv[l].uv[0] * n), int(uv[l].uv[1] * n)
                a[max(y - r, 0):y + r + 1, max(x - r, 0):x + r + 1] = .10; N += 1
    log("  wet lid line: %d corners" % N)


def hero_row(M, key, kind, o, i, rmap, spec, eye, file):
    m = o.data.materials[i]
    if kind == "skin":
        M["skin"] = True
        if rmap is None:
            log("FLAG", key, "no roughness picture of the skin"); return
        if i - o.get("first", 0) == 2 and eye is not None:
            wet_lid(o, eye, i, rmap)
        M["rough_map"] = save(np.repeat(rmap[..., :1], 3, 2), file + "_r", True)
        if spec is not None:
            M["spec_map"] = save(.28 + .27 * np.clip(np.repeat(spec[..., :1], 3, 2) / max(float(np.percentile(spec[..., 0], 95)), .01), 0, 1.2), file + "_s", True)      # the library has 0 to 0.18, far duller than skin: only its pattern is used, around .5; with .7 the forehead looked wet
            log("  %s: roughness %.2f to %.2f, specular %.2f to %.2f" % (file, *np.percentile(rmap[..., 0][rmap[..., 0] > .002], (5, 95)), *np.percentile(spec[..., 0], (5, 95))))
    elif kind == "eye":
        M["eye"] = True
    elif kind == "cloth" and re.search("shirt|blouse", o.name, re.I) and "tshirt" not in o.name.lower():
        s = next((s for n in m.node_tree.nodes if n.bl_idname == "ShaderNodeGroup" for s in n.inputs if s.name.startswith("Button") and not s.is_linked), None)
        if s is None:
            log("  %s: no buttons" % file); return
        old, two = tuple(s.default_value), []
        for v in (1.0, 0.0):
            s.default_value = (v, v, v, 1); two.append(bake(o, "Base Color", 1024, False)[i])
        s.default_value = old
        a = np.clip(np.abs(two[0] - two[1]).max(-1), 0, 1); share = float((a > .3).mean())
        if share > .1:
            log("FLAG", file, "buttons cover %.0f %%" % (100 * share)); return
        log("  %s: buttons cover %.2f %%" % (file, 100 * share))
        if share > 0:
            M["no_button"] = save(np.repeat(1 - a[..., None], 3, 2), file + "_nb", True)
            M["button"] = save(a[..., None] * np.array(old[:3]), file + "_b")


def weave(key, objs, mats):
    """second UV set: every piece of cloth laid out in metres, scale = its area in space / its area in the picture; the material's repeat is set where it is loaded"""
    top, low = FABRIC.get(key, (None, None))
    for o in objs:
        me, tag = o.data, o.data.materials[0].name
        name, M = tag.split("|")[1], mats[tag]
        apr = name.startswith("apron")
        cloth = not (M.get("skin") or M.get("eye") or M.get("strand") or M.get("alpha")) and (apr or re.search("jeans|chinos|pants|shirt|blouse|sweater|hoodie|jacket|polo|top|cardigan|coat", name))
        if cloth:
            fab = APRON if apr else low if re.search("jeans|chinos|pants", name) else top
            if fab:
                M["fabric"] = fab
        elif M.get("nor") and not M.get("skin") and not re.search("sneaker|shoe|boot", name):
            log("FLAG", key, "no fabric for", name)
        W2 = me.uv_layers.new(name="Weave")
        if not cloth:
            continue
        n = len(me.loops)
        vi, st, tot = np.empty(n, np.int32), np.empty(len(me.polygons), np.int32), np.empty(len(me.polygons), np.int32)
        me.loops.foreach_get("vertex_index", vi); me.polygons.foreach_get("loop_start", st); me.polygons.foreach_get("loop_total", tot)
        co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
        if apr:                                             # hangs flat: width and height
            uv = co[vi][:, [0, 2]]
        else:
            uv = np.empty(n * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
            P_i = np.repeat(np.arange(len(st)), tot)
            _, c = np.unique(np.concatenate([vi[:, None], np.round(uv * 4096).astype(np.int64)], 1), axis=0, return_inverse=True); c = c.ravel()      # corners that share point and place
            L = np.arange(c.max() + 1)
            while True:                                     # pieces of the pattern
                m_ = np.minimum.reduceat(L[c], st); N = L.copy(); np.minimum.at(N, c, m_[P_i]); N = N[N]
                if (N == L).all():
                    break
                L = N
            isle = np.unique(L[c[st]], return_inverse=True)[1].ravel()
            me.calc_loop_triangles()
            t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("loops", t); t = t.reshape(-1, 3)
            tp = isle[P_i[t[:, 0]]]
            X, U = co[vi[t]], uv[t]
            A3 = np.linalg.norm(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]), axis=1) / 2
            e, f = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]
            A2 = np.abs(e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]) / 2
            s = np.sqrt(np.bincount(tp, A3, isle.max() + 1) / np.maximum(np.bincount(tp, A2, isle.max() + 1), 1e-10))
            big = np.bincount(tp, A3) > .01
            log("  %s: %s, %d pieces, 1 UV = %.2f to %.2f m" % (name, M.get("fabric"), len(s), s[big].min() if big.any() else 0, s[big].max() if big.any() else 0))
            uv = uv * np.clip(s, .05, 20)[isle[P_i]][:, None]
        W2.data.foreach_set("uv", uv.astype(np.float32).ravel())
