# -*- coding: utf-8 -*-
"""Bergama: raw light out of Octane inside Blender (used by the corner and block scripts).  v1, 25 Dec 2026
raw()      renders 32-bit linear light and returns the denoised picture (separate pass of Octane) with the alpha of the beauty pass
measure()  strength 1 of every lamp on a grey card of 50 %, then sets each lamp so that it gives the wanted lux at the card"""
import math, os, time
import bpy
import numpy as np

Y = np.array([0.2126, 0.7152, 0.0722])


GOT, FRAMES = {}, {}                                         # passes of the newest picture; the same per frame while raw_frames() runs


def catch():
    """keep every finished pass: the add-on hands them all to export_render_pass before it closes the render"""
    import octane.core.session as cs
    C = next(c for c in vars(cs).values() if isinstance(c, type) and "export_render_pass" in vars(c))
    if getattr(C, "_bga", False):
        return
    old = C.export_render_pass

    def new(self, depsgraph, scene, layer, render_layer, *a, **q):
        GOT.clear()
        w, h = (n * scene.render.resolution_percentage // 100 for n in (scene.render.resolution_x, scene.render.resolution_y))
        for p in render_layer.passes:
            z = np.empty(w * h * p.channels, np.float32)
            try:
                p.rect.foreach_get(z)
            except Exception:
                z = np.array(p.rect, np.float32).ravel()
            GOT[p.name] = z.reshape(h, w, p.channels)[::-1].copy()
        if FRAMES:
            FRAMES[scene.frame_current] = dict(GOT)
        return old(self, depsgraph, scene, layer, render_layer, *a, **q)
    C.export_render_pass, C._bga = new, True


def raw(sc, path, w, h, spp, kernel, denoise=True, log=print):
    """path without extension -> <path>.exr (all passes), <path>.npy (rows from the top, RGBA)"""
    catch()
    GOT.clear()
    sc.octane.prefer_image_type = "HDR"
    L = sc.view_layers[0].octane
    L.render_pass_style, L.use_pass_denoise_beauty = "RENDER_PASSES", denoise
    i = sc.camera.data.octane.imager
    i.denoiser = denoise
    sc.view_layers[0].update_render_passes()
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    kernel.inputs["Max. samples"].default_value = spp
    f = sc.render.image_settings
    if hasattr(f, "media_type"):
        f.media_type = "MULTI_LAYER_IMAGE"
    f.file_format, f.color_depth, sc.render.filepath = "OPEN_EXR_MULTILAYER", "32", path + ".exr"
    if os.path.isfile(path + ".exr"):
        os.remove(path + ".exr")
    t = time.time()
    bpy.ops.render.render(write_still=True)
    b, d = GOT.get("Combined"), GOT.get("DenoisedBeauty")
    if b is None or (denoise and d is None):
        raise RuntimeError("pass missing: %s" % {q: v.shape for q, v in GOT.items()})
    if denoise and not d[..., :3].any():
        raise RuntimeError("the denoised pass is empty")
    out = np.concatenate([(d if denoise else b)[..., :3], b[..., 3:]], -1)
    np.save(path + ".npy", out)
    log("raw %s: %d x %d, %d samples, %.0f s, mean %s, largest %.3f, denoised against beauty mean %.4f / %.4f" % (
        os.path.basename(path), w, h, spp, time.time() - t, out.mean((0, 1)).round(4).tolist(), out[..., :3].max(), out[..., :3].mean(), b[..., :3].mean()))
    return out


def raw_frames(sc, paths, w, h, spp, kernel, sockets, at, step=10, log=print):
    """as raw(), all light groups in one go: one short animation, one frame per group, so that Octane keeps the scene on the card (single pictures load it again each time).
    paths {group: path without extension};  sockets {group: [(power socket, value)]};  at: first frame, the next ones `step` later;  returns {group: passes}"""
    import shutil
    catch()
    names, tmp = list(sockets), os.path.join(os.path.dirname(next(iter(paths.values()))), "_frames_tmp")
    when = {g: at + step * i for i, g in enumerate(names)}
    trees = []
    for h_, L in sockets.items():
        for q, v in L:
            for g, f in when.items():
                q.default_value = v if h_ == g else 0.0
                q.keyframe_insert("default_value", frame=f)
            if q.id_data not in trees:
                trees.append(q.id_data)
    curves = lambda i: [c for l in i.animation_data.action.layers for s in l.strips for b in s.channelbags for c in b.fcurves]
    for t in trees:
        for c in curves(t):
            for k in c.keyframe_points:
                k.interpolation = "CONSTANT"
    for o in sc.objects:                                     # moving people start again at the same place in every frame
        if o.animation_data and o.animation_data.action:
            for c in curves(o):
                if len(c.keyframe_points) == 2 and not c.modifiers:
                    c.modifiers.new("CYCLES")
    sc.octane.resource_cache_type = "All"
    sc.octane.prefer_image_type = "HDR"
    L = sc.view_layers[0].octane
    L.render_pass_style, L.use_pass_denoise_beauty = "RENDER_PASSES", True
    sc.camera.data.octane.imager.denoiser = True
    sc.view_layers[0].update_render_passes()
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    kernel.inputs["Max. samples"].default_value = spp
    f = sc.render.image_settings
    if hasattr(f, "media_type"):
        f.media_type = "MULTI_LAYER_IMAGE"
    f.file_format, f.color_depth, sc.render.filepath = "OPEN_EXR_MULTILAYER", "32", os.path.join(tmp, "f_")
    sc.frame_start, sc.frame_end, sc.frame_step = at, max(when.values()), step
    FRAMES.clear(); FRAMES[None] = {}
    t = time.time()
    bpy.ops.render.render(animation=True)
    took, res, seen = time.time() - t, dict(FRAMES), []
    FRAMES.clear()
    shutil.rmtree(tmp, ignore_errors=True)
    for g, n in when.items():
        b, d = res.get(n, {}).get("Combined"), res.get(n, {}).get("DenoisedBeauty")
        if b is None or d is None or not d[..., :3].any():
            raise RuntimeError("light %s, frame %d: pass missing or empty, frames %s" % (g, n, [q for q in res if q is not None]))
        out = np.concatenate([d[..., :3], b[..., 3:]], -1)
        np.save(paths[g] + ".npy", out)
        m = out[..., :3].mean((0, 1))
        log("raw %s: %sframe %d, mean %s" % (os.path.basename(paths[g]), "FLAG same picture as another light, " if any(np.allclose(m, q, rtol=1e-3) for q in seen) else "", n, m.round(4).tolist()))
        seen.append(m)
    log("raw, %d lights in one go: %d x %d, %d samples, %.0f s together" % (len(names), w, h, spp, took))
    return {g: res[n] for g, n in when.items()}


def measure(sc, cam, kernel, lamps, folder, ev, log=print):
    """lamps: {name: (power socket, card place, card normal, wanted lux)}; everything else in the scene is hidden from the render meanwhile"""
    from mathutils import Matrix, Vector
    hid = [o for o in sc.objects if o.type == "MESH" and not o.hide_render]
    for o in hid:
        o.hide_render = True
    old = cam.matrix_world.copy(), cam.data.lens, cam.data.shift_x, cam.data.shift_y, cam.data.octane.aperture
    cam.data.shift_x = cam.data.shift_y = 0
    cam.data.octane.aperture = 0
    near, cam.data.clip_start = cam.data.clip_start, 0.01
    m = bpy.data.materials.new("card")
    m.use_nodes = True
    m.node_tree.nodes.clear()
    d, u = m.node_tree.nodes.new("OctaneDiffuseMaterial"), m.node_tree.nodes.new("ShaderNodeOutputMaterial")
    d.inputs["Diffuse"].default_value = (0.5, 0.5, 0.5)
    m.node_tree.links.new(d.outputs["Material out"], u.inputs["Surface"])
    me = bpy.data.meshes.new("card")
    me.from_pydata([(-.02, -.02, 0), (.02, -.02, 0), (.02, .02, 0), (-.02, .02, 0)], [], [(0, 1, 2, 3)])
    me.materials.append(m)
    card = bpy.data.objects.new("card", me)
    sc.collection.objects.link(card)
    res = {}
    for n, (sock, at, nrm, lux) in lamps.items():
        for q in lamps.values():
            q[0].default_value = 0.0
        p = 1.0
        q = Vector(nrm).normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
        card.matrix_world = Matrix.Translation(at) @ q
        cam.matrix_world = Matrix.Translation(Vector(at) + Vector(nrm).normalized() * 0.2) @ q
        cam.data.lens = 300.0
        sock.default_value = p
        a = raw(sc, os.path.join(folder, "_card_" + n), 64, 36, 512, kernel, denoise=False, log=log)
        got = float(a[8:28, 16:48, :3].mean((0, 1)) @ Y)
        want = lux * 0.5 / math.pi / 2 ** ev
        if got <= 0:
            raise RuntimeError("lamp %s gives no light on the card" % n)
        res[n] = (got, want / got)
        log("lamp %s: strength 1 gives %.5g on the card, wanted %.5g (%.2f lux): strength %.5g" % (n, got, want, lux, want / got))
    for n, (sock, *_r) in lamps.items():
        sock.default_value = res[n][1]
        if abs(sock.default_value - res[n][1]) > 0.01 * res[n][1]:
            log("FLAG lamp %s: strength cut off at %.5g" % (n, sock.default_value))
    bpy.data.objects.remove(card)
    for o in hid:
        o.hide_render = False
    cam.data.clip_start = near
    cam.matrix_world, cam.data.lens, cam.data.shift_x, cam.data.shift_y, cam.data.octane.aperture = old
    return res


def split(sc, path, w, h, spp, kernel, sockets, colours, folder, log=print):
    """each lamp alone in white light, coloured afterwards: Octane reckons with spectra, Unreal with three colours; this gives Unreal's three-colour result.
    sockets {name: power socket} after measure(); colours {name: linear sRGB}; the parts stay as <path>_<name>.npy, so a lamp can be recoloured without a new render"""
    full, out = {n: q.default_value for n, q in sockets.items()}, None
    for n in sockets:
        for q, k in sockets.items():
            k.default_value = full[q] if q == n else 0.0
        a = raw(sc, path + "_" + n, w, h, spp, kernel, True, log)
        card = np.load(os.path.join(folder, "_card_%s.npy" % n))[8:28, 16:48, :3].mean((0, 1)).astype(float)
        c = card if colours[n] is None else np.array(colours[n], float)      # None: keep the colour as rendered (sky picture)
        f = (c / (c @ Y)) / (card / (card @ Y))
        a[..., :3] *= f.astype(np.float32)
        log("lamp %s: white light on the card %s, coloured by %s" % (n, (card / (card @ Y)).round(3).tolist(), f.round(3).tolist()))
        np.save(path + "_%s.npy" % n, a)
        out = a.copy() if out is None else np.concatenate([out[..., :3] + a[..., :3], np.maximum(out[..., 3:], a[..., 3:])], -1)
    for n, k in sockets.items():
        k.default_value = full[n]
    np.save(path + ".npy", out)
    return out
