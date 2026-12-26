# -*- coding: utf-8 -*-
"""Bergama: season block of the water diagram with Octane and the river water V7.  v1, 26 Dec 2026
Needs   cached/water_diagram/<season>/ (scene.blend with flat colours, colour pictures, materials.json, water.json), output/bergama_octane/water/season_<season>_{prep,V7_surface}.npz,
        cached/bergama_octane/blocks/b1_seating_steps/bake.json (light and tone of the river blocks), OctaneServer open and signed in
Run     blender --background --python bergama_octane_season_v1.py -- spring [share of the full size, 1.0] [samples, 512]
Writes  output/bergama_octane/water_diagram/<season>.png (transparent, size and camera of the scene), <season>_{sun,sky,mirror}.npy, <season>.txt.  Works when the .txt has no FLAG line."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
A = sys.argv[sys.argv.index("--") + 1:]
SEASON, SHARE, SPP = A[0], float(A[1]) if len(A) > 1 else 1.0, int(A[2]) if len(A) > 2 else 512
sys.argv = sys.argv[:sys.argv.index("--") + 1]
W_ = {"__file__": os.path.join(HERE, "bergama_octane_water_v3.py"), "__name__": "water"}          # water body, sky for mirrors, wet line
B_ = {"__file__": os.path.join(HERE, "bergama_octane_blocks_v4.py"), "__name__": "blocks"}        # materials, light, kernel
head = sys.argv[:]
for g, fn, a, end in ((B_, "bergama_octane_blocks_v4.py", ["b1_seating_steps", "test"], "\ntry:\n    main()"), (W_, "bergama_octane_water_v3.py", ["season_" + SEASON, "V7-full"], "\ntry:\n    main2()")):
    sys.argv = head + a
    t = open(os.path.join(HERE, fn), encoding="utf-8").read()
    exec(compile(t[:t.index(end)], fn, "exec"), g)
import bpy, json, math, traceback
import numpy as np
from mathutils import Vector
import bergama_octane_raw as R
ROOT = B_["ROOT"]
DIR, OUT = os.path.join(ROOT, "cached", "water_diagram", SEASON), os.path.join(ROOT, "output", "bergama_octane", "water_diagram")
os.makedirs(OUT, exist_ok=True)
LOG = []


def log(x):
    LOG.append(str(x))
    print("BGA " + str(x), flush=True)


B_["log"] = W_["log"] = log
GROUND = ("1", "2", "3", "4", "5", "6", "7", "8", "10", "12")


def materials(sc):
    M, new = json.load(open(os.path.join(DIR, "materials.json"))), {}
    def make(n):
        r = M.get(n)
        if not r:
            log("FLAG no colour for the material %s" % n)
            return B_["plain"](n + "_oct", (.5, .5, .5), .8)
        if r.get("tree"):
            m, nt, u = B_["tree"](n + "_oct")
            c = B_["pic"](nt, os.path.join(DIR, r["picture"]), False).outputs["Texture out"]
            nt.links.new(c, u.inputs["Albedo"])
            u.inputs["Roughness"].default_value = r["rough"]
            if r.get("mask"):
                nt.links.new(B_["pic"](nt, os.path.join(DIR, r["mask"]), True, True).outputs["Texture out"], u.inputs["Opacity"])
                k = nt.nodes.new("OctaneMultiplyTexture")
                nt.links.new(c, k.inputs["Texture 1"]); k.inputs["Texture 2"].default_value = .5
                nt.links.new(k.outputs["Texture out"], u.inputs["Transmission"])
                u.inputs["Transmission type"].default_value = "Thin wall (diffuse)"
            return m
        if r["alpha"] < .9:                                 # roof panels: clear thin glass, as in the river blocks
            m, nt, u = W_["mat"](n + "_oct", "OctaneSpecularMaterial")
            u.inputs["Index of refraction"].default_value, u.inputs["Roughness"].default_value, u.inputs["Fake shadows"].default_value = 1.5, 0.0, True
            u.inputs["Transmission"].default_value, u.inputs["Thin wall"].default_value = (.93, .96, .95), True
            return m
        if r.get("picture"):
            m, nt, u = B_["tree"](n + "_oct")
            nt.links.new(B_["pic"](nt, os.path.join(DIR, r["picture"]), False).outputs["Texture out"], u.inputs["Albedo"])
            u.inputs["Roughness"].default_value = r["rough"]
            return m
        return B_["plain"](n + "_oct", r["colour"], r["rough"])
    for o in sc.objects:
        if o.type != "MESH" or o.name.startswith("water_"):
            continue
        names = [s.material.name for s in o.material_slots if s.material]
        if names and names[0] in GROUND:
            o.name = "site__quay_" + names[0]
        for i, n in enumerate(names):
            if not n.endswith("_oct"):
                new[n] = new.get(n) or make(n)
                o.data.materials[i] = new[n]
    log("materials: %d" % len(new))


def side(o, m):
    """upright faces of a water body: the cut faces, colour of the water as in the river blocks"""
    me = o.data.copy()
    me.transform(o.matrix_world)
    n = [abs(p.normal.z) < .5 for p in me.polygons]
    V = [v.co[:] for v in me.vertices]
    F = [tuple(p.vertices) for p, k in zip(me.polygons, n) if k]
    s = bpy.data.meshes.new(o.name + "_side")
    s.from_pydata(V, [], F)
    s.materials.append(m)
    q = bpy.data.objects.new(o.name + "_side", s)
    bpy.context.scene.collection.objects.link(q)
    return q


def water(sc):
    q = np.load(os.path.join(ROOT, "output", "bergama_octane", "water", "season_%s_V7_surface.npz" % SEASON))
    h, live = q["h"].astype(np.float64), q["live"]
    g = (np.arange(1200) + .5) / 50 - 12
    X, Y = np.meshgrid(g, g)
    a = W_["up"](W_["pick"](live, X[::3, ::3], Y[::3, ::3]).astype(np.float32))
    f = W_["FINE"] * W_["waves"](3, .022, .05, -65, 1, 1.0) * a
    gy, gx = np.gradient(f, W_["SIZE"] / W_["PX"])
    nrm = np.stack([-gx, -gy, np.ones_like(f)], -1)
    nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
    out = []
    for name, fine in (("river", True), ("store", False)):
        m, nt, u = W_["mat"]("water_real_" + name, "OctaneSpecularMaterial")
        if fine:
            nt.links.new(W_["tex"](nt, W_["picture"]("fine", nrm * .5 + .5)), u.inputs["Normal"])
        u.inputs["Index of refraction"].default_value, u.inputs["Roughness"].default_value, u.inputs["Fake shadows"].default_value = W_["INDEX"], 0.0, True
        u.inputs["Transmission"].default_value, u.inputs["Reflection"].default_value = (1.0, 1.0, 1.0), (1.0, 1.0, 1.0)
        s = nt.nodes.new("OctaneScattering")
        for nm, c in (("Absorption", W_["BODY"]["swallow"]), ("Scattering", W_["BODY"]["scatter"])):
            r = nt.nodes.new("OctaneRGBColor")
            r.a_value = tuple(x / 10.0 for x in c)
            nt.links.new(r.outputs[0], s.inputs[nm])
        # the river of the season block is 15 to 40 cm deep, block e2 40 cm: cloudier by that ratio, so its colour stays the one of the river pictures
        depth = float(-np.median(W_["REL"][W_["REL"] < -.02]))
        s.inputs["Density"].default_value, s.inputs["Invert absorption"].default_value = 10.0 * (max(1.0, .40 / depth) if fine else 1.0), False
        nt.links.new(s.outputs[0], u.inputs["Medium"])
        out.append(m)
    cut = W_["mat"]("water_cut", "OctaneDiffuseMaterial")
    cut[2].inputs["Diffuse"].default_value = tuple(W_["lin"]("334546") * .9)
    river, store = sc.objects.get("water_river"), sc.objects.get("water_store")
    W_["body"](h, W_["REL"], out[0])
    side(river, cut[0])
    river.hide_render = True
    if store:                                               # still water: flat, no ripples; body a little inside its cut faces
        side(store, cut[0])
        store.data.materials.clear(); store.data.materials.append(out[1])
        c = sum((v.co for v in store.data.vertices), Vector()) / len(store.data.vertices)
        for v in store.data.vertices:
            v.co.x, v.co.y = c.x + (v.co.x - c.x) * .999, c.y + (v.co.y - c.y) * .999
    for i, (a_, b_) in enumerate(W_["WET"]):
        W_["wet_line"](sc, a_, b_, .0015 + .001 * i)


def share(sc, path, w, h, k, lamps, name, pick):
    """share of each pixel that shows the picked surfaces.  Lamps off, they glow, all else stays black.  pick(object, material name)"""
    for s in lamps:
        s.default_value = 0.0
    g, nt, u = W_["mat"]("glow", "OctaneDiffuseMaterial")
    e = nt.nodes.new("OctaneTextureEmission")
    e.inputs["Texture"].default_value, e.inputs["Power"].default_value, e.inputs["Surface brightness"].default_value = (1, 1, 1), 1.0, True
    for q in e.inputs:
        if any(x in q.name.lower() for x in ("illum", "visible on diffuse", "visible on specular", "visible on scatter")):
            q.default_value = False
    nt.links.new(e.outputs[0], u.inputs["Emission"]); u.inputs["Diffuse"].default_value = (0, 0, 0)
    n = 0
    for o in sc.objects:
        if o.type == "MESH":
            for i, s in enumerate(o.material_slots):
                if s.material and pick(o, s.material.name):
                    o.data.materials[i] = g; n += 1
    a = R.raw(sc, path + "_" + name, w, h, 128, k, False, log)[..., 1].astype(np.float64)
    m = np.clip(a / max(a.max() * .5 if (a > a.max() * .5).sum() < 50 else np.median(a[a > a.max() * .5]), 1e-9), 0, 1)
    if not n:
        m[:] = 0
    log("%s: %d surfaces, %.3f of the picture" % (name, n, (m > .5).mean()))
    e.inputs["Power"].default_value = 0.0                  # black again for the next one
    return m


def around(p, bad):
    """colour of the nearest good pixels for the edge pixels, so no paper colour is left in the edges"""
    good = ~bad
    for _ in range(3):
        s, c = np.zeros_like(p), np.zeros(p.shape[:2])
        for y in (-1, 0, 1):
            for x in (-1, 0, 1):
                g = np.roll(good, (y, x), (0, 1))
                s += np.roll(p, (y, x), (0, 1)) * g[..., None]; c += g
        f = ~good & (c > 0)
        p[f] = s[f] / c[f][:, None]
        good = good | f
    return p


def clean(p):
    """hairlines of the paper between two parts closed, faint dots and lines around the drawing removed"""
    al = p[..., 3].copy()
    grow = lambda m: np.max([np.roll(m, (y, x), (0, 1)) for y in range(-2, 3) for x in range(-2, 3)], 0)
    solid = al > .8
    seam = ~grow(~grow(solid)) & ~solid
    seam[:int(p.shape[0] * .41)] = False                    # not between the leaves of the trees
    p[..., :3] = np.where(seam[..., None], around(p[..., :3].copy(), seam | (al < .8)), p[..., :3])
    inside = ~grow(grow(~grow(solid)))
    inside[:int(p.shape[0] * .41)] = False
    al[seam | inside] = 1
    al[~grow(al > .5)] = 0
    p[..., 3] = al
    log("clean: %d pixels of hairlines closed" % seam.sum())
    return p


def tone(parts, B, paper, cut, top, room):
    import bergama_unreal_tone_v1 as U
    a = parts["sun"].astype(np.float64)
    a[..., :3] += parts["sky"][..., :3] + parts["mirror"][..., :3] * .6
    al = np.clip(a[..., 3:], 0, 1)
    raw = a[..., :3] / np.maximum(al, .02)                  # colour without the empty background: clean edges in the drawing
    raw = around(raw, (al[..., 0] < .98) | (paper > .02))
    al = np.clip(al - paper[..., None], 0, 1)               # both are shares of the pixel
    al[al < .06] = 0
    raw = np.where(al > .002, raw, np.median(raw[al[..., 0] > .5], axis=0))
    U.LE = .9
    p = U.picture(raw * 1.2, B["light"]["ev"], B["look"]["wb"] + B["white"], B["grade"], 1920, 0.0, 0.0)
    p = np.clip(p, 0, 1)
    if cut.max() > 0:                                       # the store is a cut through water: one even colour (the river's own, median of the seating steps), right face a little darker, not the black of a closed room
        x = np.nonzero(cut > .5)[1]
        right = (np.arange(p.shape[1]) > (x.min() + x.max()) / 2)[None, :, None]
        for m, c in ((top, "5D7F86"), (cut, "3D5A59")):
            q = np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)])
            v = np.clip(m[..., None] / np.maximum(al, .02), 0, 1)
            p = p * (1 - v) + q * np.where(right, .9, 1.0) * v
    if (room > .5).sum() > 20:                              # empty part of the store: pale concrete, its soft shading kept
        g = p.mean(-1, keepdims=True)
        g = np.clip((g / np.median(g[room > .5])) ** .35, .6, 1.15)
        v = np.clip(room[..., None] / np.maximum(al, .02), 0, 1)
        p = np.clip(p * (1 - v) + np.array([.80, .79, .765]) * g * v, 0, 1)
    return clean(np.concatenate([p, al], -1))


def main():
    import addon_utils
    log("Blender %s, season %s, size x %.2f, %d samples" % (bpy.app.version_string, SEASON, SHARE, SPP))
    bpy.ops.wm.open_mainfile(filepath=os.path.join(DIR, "scene.blend"))
    if not addon_utils.check("octane")[1]:
        addon_utils.enable("octane")
    sc, B = bpy.context.scene, B_["B"]
    cam = sc.camera
    w, h = round(sc.render.resolution_x * SHARE), round(sc.render.resolution_y * SHARE)
    d = next(o for o in sc.objects if o.type == "LIGHT" and o.data.type == "SUN").matrix_world.col[2].to_3d().normalized()
    for o in [o for o in sc.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(o)
    B_["S"]["sun"]["to_sun_local"] = list(d)                # sun of the season scene
    own, k = B_["setup"](sc)
    sun, e, sky = B_["lights"](sc)
    near = cam.data.clip_start, cam.data.clip_end
    R.measure(sc, own, k, {"sun": (e.inputs["Power"], (0, 0, 0), (0, 0, 1), B["light"]["sun_lux"] * d.z), "sky": (sky.inputs["Power"], (0, 0, 0), (0, 0, 1), B["light"]["sky_lux"])}, OUT, B["light"]["ev"], log)
    sc.camera = cam
    cam.data.octane.autofocus, cam.data.octane.aperture = False, 0.0
    c = Vector((0, 0, 47))                                  # the sun lamp stands 400 m from the middle of the block
    sun.location = c + d * 400
    log("camera %s, %.3f m wide; sun %s" % (cam.data.type, cam.data.ortho_scale, [round(x, 3) for x in d]))
    materials(sc)
    water(sc)
    wt = sc.world.node_tree
    out, env = (next(n for n in wt.nodes if n.bl_idname == q) for q in ("OctaneEditorWorldOutputNode", "OctaneTextureEnvironment"))
    vis, j = wt.nodes.new("OctaneTextureEnvironment"), wt.nodes.new("OctaneSpherical")
    im = W_["tex"](wt, W_["sky2"]())
    wt.links.new(j.outputs[0], im.node.inputs["Projection"]); wt.links.new(im, vis.inputs["Texture"]); wt.links.new(vis.outputs[0], out.inputs["Visible Environment"])
    vis.inputs["Reflections"].default_value, vis.inputs["Backplate"].default_value, vis.inputs["Refractions"].default_value = True, False, False
    vis.inputs["Power"].default_value = env.inputs["Power"].default_value
    i = cam.data.octane.imager
    i.denoiser, i.denoiser_type = True, "Open Image Denoise"
    np.save(os.path.join(OUT, "_card_mirror.npy"), np.load(os.path.join(OUT, "_card_sky.npy")))
    path = os.path.join(OUT, SEASON)
    if "keep" in A and all(os.path.isfile(path + "_%s.npy" % n) for n in ("sun", "sky", "mirror")):
        log("light of the last run kept")                   # only the picture steps again
    else:
        R.split(sc, path, w, h, SPP, k, {"sun": e.inputs["Power"], "sky": env.inputs["Power"], "mirror": vis.inputs["Power"]}, {"sun": B_["kelvin"](B["light"]["sun_k"]), "sky": None, "mirror": None}, OUT, log)
    P = {n: np.load(path + "_%s.npy" % n) for n in ("sun", "sky", "mirror")}
    q = lambda n, f: share(sc, path, w, h, k, (e.inputs["Power"], env.inputs["Power"], vis.inputs["Power"]), n, f)
    p = tone(P, B, q("paper", lambda o, m: m.startswith("paper")), q("cut", lambda o, m: o.name == "water_store_side"), q("top", lambda o, m: o.name == "water_store"), q("room", lambda o, m: m.split("_")[0] == "8" and max((o.matrix_world @ Vector(c)).z for c in o.bound_box) < 45.1))
    log("covered %.3f of the picture" % (p[..., 3] > .5).mean())
    im = bpy.data.images.new("out", w, h, alpha=True)
    im.alpha_mode = "STRAIGHT"
    im.pixels.foreach_set(p[::-1].astype(np.float32).ravel())
    im.filepath_raw, im.file_format = path + ".png", "PNG"
    im.save()


if __name__ == "__main__":
    sys.path.insert(1, os.path.join(HERE, "helpers"))
    try:
        main()
    except Exception:
        log("FLAG stopped: " + traceback.format_exc())
    finally:
        open(os.path.join(OUT, SEASON + ".txt"), "w", encoding="utf-8").write("\n".join(LOG))
