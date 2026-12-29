# -*- coding: utf-8 -*-
"""Bergama: render effects for a finished Octane scene (Aras 29 Dec: "Apply these to all renders").  v1, 29 Dec 2026.  No run of its own.
In the scene script, when everything stands and before the light groups are rendered:
    import bergama_octane_effects_v1 as FX
    fx = FX.apply(bpy.context.scene, E, log)            E = {effect: its values}; an effect that is not named does nothing
    ... the light groups are rendered as before ...
    fx.air_group(lambda: raw(scene, "<view>_<mode>_air", ...))      only with air "room": one more light group for the tone step
E   noise   [dict(names=regex of material names, size=metres of a patch, colour=+-share of the colour, rough=+-roughness), ...]
    floor   dict(names=regex, rough=mean roughness, relief=share of the maker's relief)
    thin    dict(leaves=regex, shades=regex, light=share that goes through a shade)
    air     dict(mode="room", per_m=, radius=, poly=[(x, y)], z=(low, high), light=socket group)   rays as a group of their own
            dict(mode="outdoor", per_m=, radius=)                                                  haze in every group
    specks  dict(number=, size=(m, m), distance=(m, m), poly=, z=, sun=direction to the sun or None, lamps=[(x, y, z)], near=metres around a lamp)
    blur    dict(objects=[(object, (x, y, z) direction, metres per second)], shutter=seconds)
    mask    dict(path=.npy, keep=regex of objects that keep their colour, tone=regex of materials whose pink the tone step takes out)
One log line per effect that ran, one FLAG line per effect that did not.  All values are choices, not measurements."""
import math, os, random, re
import bpy
import numpy as np
from mathutils import Vector

COLOUR, ROUGH = ("Base color", "Albedo", "Diffuse"), ("Specular roughness", "Roughness")


def surface(m):
    """-> (output node, its socket, surface node) of an Octane material"""
    for n in m.node_tree.nodes if m and m.node_tree else ():
        if n.bl_idname == "ShaderNodeOutputMaterial" and n.inputs["Surface"].is_linked:
            return n, n.inputs["Surface"], n.inputs["Surface"].links[0].from_node
    return None, None, None


def pick(n, names):
    return next((n.inputs[q] for q in names if q in n.inputs), None) if n else None


def mats(regex):
    return [m for m in bpy.data.materials if re.search(regex, m.name) and surface(m)[2] is not None]


def patches(nt, size, lo, hi, seed=0):
    """soft patches in metres of the world -> output socket with values from lo to hi"""
    n, p, s, r = (nt.nodes.new(q) for q in ("OctaneNoiseTexture", "OctaneXYZToUVW", "OctaneScale", "OctaneRange"))
    n.inputs["Noise type"].default_value, n.inputs["Octaves"].default_value, n.inputs["Omega"].default_value = "Perlin", 3, .45
    p.inputs["Coordinate space"].default_value = "World space"
    s.inputs["Scale"].default_value = (size, size, size)
    nt.links.new(p.outputs[0], n.inputs["Projection"]); nt.links.new(s.outputs[0], n.inputs["UVW transform"])
    r.inputs["Interpolation"].default_value = "Smoothstep"
    r.inputs["Input minimum"].default_value, r.inputs["Input maximum"].default_value = .2, .8
    r.inputs["Output minimum"].default_value, r.inputs["Output maximum"].default_value = lo, hi
    nt.links.new(n.outputs[0], r.inputs["Value"])
    return r.outputs[0]


def times(nt, sock, other):
    k = nt.nodes.new("OctaneMultiplyTexture")
    nt.links.new(sock.links[0].from_socket, k.inputs["Texture 1"]); nt.links.new(other, k.inputs["Texture 2"]); nt.links.new(k.outputs[0], sock)


def mean_of(sock):
    """mean of the picture behind a socket"""
    todo = [sock.links[0].from_node]
    while todo:
        n = todo.pop()
        i = getattr(n, "image", None)
        if i:
            a = np.empty(i.size[0] * i.size[1] * 4, np.float32); i.pixels.foreach_get(a)
            return float(a.reshape(-1, 4)[::37, 0].mean())
        todo += [l.from_node for s in n.inputs for l in s.links]
    return None


def noise(rows, log, skip=()):
    done = []
    for R in rows:
        for m in mats(R["names"]):
            nt, u = m.node_tree, surface(m)[2]
            c, r = pick(u, COLOUR), pick(u, ROUGH)
            if R.get("colour") and c is not None and c.is_linked:
                times(nt, c, patches(nt, R["size"], 1 - R["colour"], 1 + R["colour"]))
            if R.get("rough") and r is not None and m.name not in skip:
                if r.is_linked:
                    q = mean_of(r) or .5
                    times(nt, r, patches(nt, R["size"] * .8, max(.05, 1 - R["rough"] / q), 1 + R["rough"] / q))
                else:
                    q = r.default_value
                    nt.links.new(patches(nt, R["size"] * .8, max(.03, q - R["rough"]), min(1, q + R["rough"])), r)
            done.append(m.name[-28:])
    if not done:
        raise RuntimeError("no material fits")
    log("effect noise: %d materials: %s" % (len(done), ", ".join(done)[:300]))


def weak_relief(image, share):
    """the maker's normal picture with a share of its strength, as a file beside it"""
    src = bpy.path.abspath(image.filepath)
    dst = os.path.splitext(src)[0] + "_relief%02d.png" % round(100 * share)
    if not os.path.isfile(dst):
        a = np.empty(image.size[0] * image.size[1] * 4, np.float32); image.pixels.foreach_get(a)
        a = a.reshape(-1, 4)
        n = a[:, :3] * 2 - 1
        n[:, :2] *= share
        n[:, 2] = np.sqrt(np.maximum(1 - (n[:, :2] ** 2).sum(1), 0))
        a[:, :3], a[:, 3] = n * .5 + .5, 1
        i = bpy.data.images.new("relief", *image.size, alpha=False, is_data=True)
        i.pixels.foreach_set(a.ravel())
        i.filepath_raw, i.file_format = dst, "PNG"
        i.save(); bpy.data.images.remove(i)
    q = bpy.data.images.load(dst, check_existing=True)
    q.colorspace_settings.name = image.colorspace_settings.name
    return q


def floor(E, log, amount=.06, size=2.0):
    L = mats(E["names"])
    if not L:
        raise RuntimeError("no floor material")
    for m in L:
        nt, u = m.node_tree, surface(m)[2]
        r, note = pick(u, ROUGH), []
        if r.is_linked:
            q = mean_of(r) or .5
            times(nt, r, patches(nt, size, (E["rough"] - amount) / q, (E["rough"] + amount) / q))
            note.append("roughness %.2f -> %.2f +-%.2f" % (q, E["rough"], amount))
        else:
            note.append("roughness %.2f -> %.2f" % (r.default_value, E["rough"]))
            nt.links.new(patches(nt, size, E["rough"] - amount, E["rough"] + amount), r)
        n = next((n for n in nt.nodes if getattr(n, "image", None) and re.search(r"normal|_nor", n.image.filepath + n.image.name, re.I)), None)
        if n and E.get("relief"):
            n.image = weak_relief(n.image, E["relief"])
            nt.links.new(n.outputs[0], u.inputs["Normal"]); note.append("relief %.0f %%" % (100 * E["relief"]))
        elif E.get("relief"):
            log("FLAG effect floor: no relief picture in " + m.name)
        log("effect floor: %s: %s" % (m.name[-40:], ", ".join(note)))


def thin(E, log):
    had = new = lamps = 0
    for m in mats(E["leaves"]) if E.get("leaves") else ():
        u = surface(m)[2]
        if u.bl_idname != "OctaneUniversalMaterial" or not u.inputs["Opacity"].is_linked:
            continue
        if u.inputs["Transmission"].is_linked:
            had += 1
        elif u.inputs["Albedo"].is_linked:
            k = m.node_tree.nodes.new("OctaneMultiplyTexture")
            m.node_tree.links.new(u.inputs["Albedo"].links[0].from_socket, k.inputs["Texture 1"]); k.inputs["Texture 2"].default_value = .5
            m.node_tree.links.new(k.outputs[0], u.inputs["Transmission"]); u.inputs["Transmission type"].default_value = "Thin wall (diffuse)"; new += 1
    for m in mats(E["shades"]) if E.get("shades") else ():
        nt, u = m.node_tree, surface(m)[2]
        if u.bl_idname == "OctaneUniversalMaterial" and u.inputs["Albedo"].is_linked and not u.inputs["Transmission"].is_linked:
            k = nt.nodes.new("OctaneMultiplyTexture")
            nt.links.new(u.inputs["Albedo"].links[0].from_socket, k.inputs["Texture 1"]); k.inputs["Texture 2"].default_value = E.get("light", .3)
            nt.links.new(k.outputs[0], u.inputs["Transmission"]); u.inputs["Transmission type"].default_value = "Thin wall (diffuse)"; lamps += 1
    log("%seffect thin: %d leaf materials let light through already, %d now; %d lamp shade materials now" % ("" if had + new and (lamps or not E.get("shades")) else "FLAG ", had, new, lamps))


def medium(wt, per_m, radius):
    """thin air that scatters light the same way everywhere -> hung into every environment of the world"""
    s, n = wt.nodes.new("OctaneScattering"), 0
    s.inputs["Density"].default_value = per_m
    s.inputs["Invert absorption"].default_value = False
    s.inputs["Absorption"].default_value, s.inputs["Scattering"].default_value = (0, 0, 0), (1, 1, 1)
    for t in [t for t in wt.nodes if "Medium radius" in t.inputs]:
        t.inputs["Medium radius"].default_value = radius
        wt.links.new(s.outputs[0], t.inputs["Medium"]); n += 1
    if not n:
        raise RuntimeError("no environment with a medium input")
    return s


def cast(sc, dg, at, d, reach=1000.0):
    """first thing on the way that is not glass -> (hit, point, object, material name)"""
    p, d = Vector(at), Vector(d).normalized()
    for _ in range(12):
        ok, q, _n, i, o, _m = sc.ray_cast(dg, p, d, distance=reach)
        if not ok:
            return False, None, None, ""
        try:
            m = o.data.materials[o.data.polygons[i].material_index]
        except Exception:
            m = None
        if m is None or m.name not in CLEAR:
            return True, q, o, m.name if m else ""
        p = q + d * .002
    return True, q, o, ""


CLEAR = set()


class Few:
    """scattered plants (thousands of instances, 7 ms for every ray) out of the way of the rays for a while"""
    def __init__(self, sc, planes=()):
        far = lambda o: any(all(n.dot(o.matrix_world @ Vector(b) - e) < 0 for b in o.bound_box) for e, n in planes)      # wholly beside or behind the picture
        self.L = [o for o in sc.objects if o.type == "MESH" and not o.hide_viewport and (o.name.startswith("places_") or planes and far(o))]

    def __enter__(self):
        for o in self.L:
            o.hide_viewport = True
        bpy.context.view_layer.update()
        return bpy.context.evaluated_depsgraph_get()

    def __exit__(self, *a):
        for o in self.L:
            o.hide_viewport = False
        bpy.context.view_layer.update()


def within(p, r):
    c, j = False, len(r) - 1
    for i in range(len(r)):
        if (r[i][1] > p[1]) != (r[j][1] > p[1]) and p[0] < (r[j][0] - r[i][0]) * (p[1] - r[i][1]) / (r[j][1] - r[i][1]) + r[i][0]:
            c = not c
        j = i
    return c


def specks(sc, E, log):
    """dust or pollen as one mesh of tiny eight-sided grains, only where light falls, none in front of a head"""
    rnd, cam, dg, P = random.Random(5), sc.camera, bpy.context.evaluated_depsgraph_get(), []
    eye, frame = cam.matrix_world.translation, [cam.matrix_world.to_3x3() @ v for v in cam.data.view_frame(scene=sc)]
    heads = []
    for o in sc.objects:
        if o.name.startswith("person_") and o.type == "MESH":
            c = [o.matrix_world @ Vector(b) for b in o.bound_box]
            top = max(v.z for v in c)
            heads.append(Vector((sum(v.x for v in c) / 8, sum(v.y for v in c) / 8, top - .16)) - eye)
    with Few(sc) as dg:
        tries = 0
        while len(P) < 1.6 * E["number"] and tries < 200 * E["number"]:
            tries += 1
            if E.get("lamps"):
                a, r = rnd.choice(E["lamps"]), E.get("near", 1.2)
                p = Vector(a) + Vector((rnd.uniform(-r, r), rnd.uniform(-r, r), rnd.uniform(-r, r * .3)))
                v = p - eye
            else:
                s, t = rnd.random(), rnd.random()
                v = (frame[0].lerp(frame[3], s)).lerp(frame[1].lerp(frame[2], s), t).normalized() * rnd.uniform(*E["distance"])
                p = eye + v
            if not E["distance"][0] <= v.length <= E["distance"][1] or E.get("poly") and not within(p, E["poly"]) or E.get("z") and not E["z"][0] + .1 < p.z < E["z"][1] - .1:
                continue
            if any(v.length < h.length and v.angle(h) < math.atan(.28 / max(h.length, .3)) for h in heads):
                continue
            if E.get("sun") and cast(sc, dg, p, E["sun"])[0]:
                continue
            P.append(p)
    if E.get("sun"):                                        # now also the shade of the plants
        dg = bpy.context.evaluated_depsgraph_get()
        P = [p for p in P if not cast(sc, dg, p, E["sun"])[0]]
    P = P[:E["number"]]
    if not P:
        raise RuntimeError("no place in the light found after %d tries" % tries)
    V, F = [], []
    for p in P:
        r, k = rnd.uniform(*E["size"]) / 2, len(V)
        V += [p + Vector(q) * r for q in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
        F += [(k + a, k + b, k + c) for a, b, c in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5))]
    me = bpy.data.meshes.new("air_specks"); me.from_pydata(V, [], F)
    m = bpy.data.materials.new("air_specks"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    u, o = nt.nodes.new("OctaneDiffuseMaterial"), nt.nodes.new("ShaderNodeOutputMaterial")
    u.inputs["Diffuse"].default_value = (.8, .78, .74)
    nt.links.new(u.outputs[0], o.inputs["Surface"]); me.materials.append(m)
    sc.collection.objects.link(bpy.data.objects.new("air_specks", me))
    log("%seffect specks: %d of %d, %.1f to %.1f mm, %d places tried" % ("" if len(P) == E["number"] else "FLAG ", len(P), E["number"], 1000 * E["size"][0], 1000 * E["size"][1], tries))


def blur(sc, E, log):
    """moves the objects through the shutter time, centred on where they stand; everything else stays sharp"""
    if not E["objects"]:
        raise RuntimeError("no moving objects given")
    A = sc.octane.animation_settings
    share = .5                                              # shutter open for half a picture step, from the step on
    sc.frame_start, sc.frame_end = 0, 10
    sc.frame_set(5)
    for o, d, v in E["objects"]:
        at, step = o.location.copy(), Vector(d).normalized() * v * E["shutter"] / share
        for f in (0, 10):
            o.location = at + step * (f - 5 - share / 2)
            o.keyframe_insert("location", frame=f)
        for c in (c for l in o.animation_data.action.layers for s in l.strips for b in s.channelbags for c in b.fcurves):
            for k in c.keyframe_points:
                k.interpolation = "LINEAR"                  # else the pace in the middle is half as much again
        o.octane.use_motion_blur = True
    sc.frame_set(5)
    sc.render.use_motion_blur, A.shutter_time, A.mb_direction = True, 100 * share, "After"
    log("effect blur: %s, shutter 1/%.0f s, %s cm" % (", ".join(o.name for o, *_ in E["objects"]), 1 / E["shutter"], ", ".join("%.1f" % (100 * v * E["shutter"]) for *_, v in E["objects"])))


def mask(sc, E, log):
    """what each second pixel shows: 0 outside, 1 walls and wood, 2 people and things that keep their colour"""
    cam, dg, w, h = sc.camera, bpy.context.evaluated_depsgraph_get(), sc.render.resolution_x // 2, sc.render.resolution_y // 2
    eye, R = cam.matrix_world.translation.copy(), cam.matrix_world.to_3x3()
    a, b, c, d = [R @ v for v in cam.data.view_frame(scene=sc)]      # right top, right bottom, left bottom, left top
    keep, tone, known = re.compile(E["keep"]), re.compile(E["tone"]), {}

    def look(dg, x, y):
        l, r = d.lerp(c, (y + .5) / h), a.lerp(b, (y + .5) / h)
        ok, _p, o, m = cast(sc, dg, eye, l.lerp(r, (x + .5) / w), 200.0)
        if not ok:
            return 0
        k = (o.name, m)
        if k not in known:
            known[k] = 2 if keep.search(o.name) else 1 if tone.search(m) and not o.name.startswith("SITE") else 0
        return known[k]
    q = [(eye, n if n.dot(mid) > 0 else -n) for mid in ((a + b + c + d) / 4,) for n in (a.cross(b), b.cross(c), c.cross(d), d.cross(a))]
    with Few(sc, q) as dg:                                  # every third point first, then all points where neighbours differ
        q = np.array([[look(dg, min(x, w - 1), min(y, h - 1)) for x in range(1, w + 2, 3)] for y in range(1, h + 2, 3)], np.uint8)
        z = np.pad(q, 1, mode="edge")
        edge = np.any([z[1 + i:z.shape[0] - 1 + i, 1 + j:z.shape[1] - 1 + j] != q for i in (-1, 0, 1) for j in (-1, 0, 1)], 0)
        out, edge = (np.repeat(np.repeat(v, 3, 0), 3, 1)[:h, :w].copy() for v in (q, edge))
        for y, x in np.argwhere(edge):
            out[y, x] = look(dg, int(x), int(y))
    np.save(E["path"], out)
    log("effect mask for the pink: walls and wood %.0f %%, people and things %.0f %% of the picture" % (100 * (out == 1).mean(), 100 * (out == 2).mean()))


class Effects:
    def __init__(self, sc, E, log):
        self.sc, self.E, self.log = sc, E, log

    def air_group(self, render):
        """only the light that the air throws back: all surfaces black, the outside shut off for the eye but not for the sun"""
        A, sc, wt, undo, made = self.E.get("air"), self.sc, self.sc.world.node_tree, [], []
        if not A or A["mode"] != "room":
            return
        try:
            for m in list(bpy.data.materials):
                o, s, u = surface(m)
                if u is None or m.name in CLEAR or m.name == "air_specks" or not u.bl_idname.startswith("Octane"):
                    continue
                nt = m.node_tree
                k = nt.nodes.new("OctaneDiffuseMaterial")
                k.inputs["Diffuse"].default_value = (0, 0, 0)
                q = u.inputs.get("Opacity")
                if q is not None and q.is_linked:
                    nt.links.new(q.links[0].from_socket, k.inputs["Opacity"])
                elif q is not None and isinstance(q.default_value, float):
                    k.inputs["Opacity"].default_value = q.default_value
                undo.append((nt, s, s.links[0].from_socket, k))
                nt.links.new(k.outputs[0], s)
            r, (z0, z1) = A["poly"], A["z"]
            if sum(r[i - 1][0] * r[i][1] - r[i][0] * r[i - 1][1] for i in range(len(r))) < 0:
                r = r[::-1]
            V = []
            for i in range(len(r)):                         # the walls of the room, moved out by 15 cm: just behind the glass
                a, b, c = (Vector(r[(i + q) % len(r)][:2]) for q in (-1, 0, 1))
                n1, n2 = (Vector((q.y, -q.x)).normalized() for q in (b - a, c - b))
                n = n1 + n2
                V.append(b + n * (.15 / max(n.length_squared / 2, .3)))
            N = len(V)
            me = bpy.data.meshes.new("air_shell")
            me.from_pydata([(*v, z0 - .3) for v in V] + [(*v, z1 + .3) for v in V], [], [(i, (i + 1) % N, N + (i + 1) % N, N + i) for i in range(N)])
            m = bpy.data.materials.new("air_shell"); m.use_nodes = True
            nt = m.node_tree; nt.nodes.clear()
            u, q, o = nt.nodes.new("OctaneDiffuseMaterial"), nt.nodes.new("OctaneRaySwitch"), nt.nodes.new("ShaderNodeOutputMaterial")
            u.inputs["Diffuse"].default_value = (0, 0, 0)
            q.inputs["Shadow ray"].default_value = 0.0
            nt.links.new(q.outputs[0], u.inputs["Opacity"]); nt.links.new(u.outputs[0], o.inputs["Surface"]); me.materials.append(m)
            made.append(bpy.data.objects.new("air_shell", me)); sc.collection.objects.link(made[0])
            made.append(medium(wt, A["per_m"], A["radius"]))
            a = render()
            v = float(a[..., :3].mean()) if a is not None else -1
            self.log("%seffect air: rays as a group of their own, %d materials black meanwhile, mean %.3g" % ("" if v else "FLAG ", len(undo), v))
        except Exception as e:
            self.log("FLAG effect air: %s" % e)
        finally:
            for nt, s, old, k in undo:
                nt.links.new(old, s); nt.nodes.remove(k)
            for q in made:
                bpy.data.objects.remove(q) if isinstance(q, bpy.types.Object) else wt.nodes.remove(q)


def apply(sc, E, log=print):
    CLEAR.clear()
    CLEAR.update(m.name for m in bpy.data.materials if (lambda u: u is not None and u.bl_idname == "OctaneSpecularMaterial")(surface(m)[2]))
    fl = E.get("floor")
    jobs = [("floor", lambda q: floor(q, log)), ("noise", lambda q: noise(q, log, {m.name for m in mats(fl["names"])} if fl else ())), ("thin", lambda q: thin(q, log)),
            ("specks", lambda q: specks(sc, q, log)), ("mask", lambda q: mask(sc, q, log)), ("blur", lambda q: blur(sc, q, log))]
    bpy.context.view_layer.update()
    for name, f in jobs:
        if E.get(name):
            try:
                f(E[name])
            except Exception as e:
                log("FLAG effect %s did not run: %s: %s" % (name, type(e).__name__, e))
    if E.get("air", {}).get("mode") == "outdoor":
        try:
            medium(sc.world.node_tree, E["air"]["per_m"], E["air"]["radius"])
            log("effect air: haze %.5f per metre, radius %.0f m, in every light group" % (E["air"]["per_m"], E["air"]["radius"]))
        except Exception as e:
            log("FLAG effect air did not run: %s" % e)
    return Effects(sc, E, log)