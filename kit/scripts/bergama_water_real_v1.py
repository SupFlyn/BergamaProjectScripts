# -*- coding: utf-8 -*-
"""bergama_water_real_v1.py (25 Dec 2026): real water for the Blender scenes of the water diagram (Aras 25 Dec, 19:22 UTC: "make the water much more realistic").
The waves are real geometry, light bends in the water, colour comes from the length of the way through it, and the light net on the floor is calculated
from the same waves (every ray of the sun bent at the surface and counted where it lands). Wave sizes, clearness and light are drawing choices."""
import math
import bpy
import numpy as np
from scipy import ndimage

TILE, PX = 24.0, 1024                                              # m of one wave tile, its points


def waves(seed, longest, shortest, slope, wind=.5, spread=2.0):
    """a tile of water surface in m that repeats without a seam; slope = mean steepness"""
    r = np.random.default_rng(seed)
    k = np.fft.fftfreq(PX, TILE / PX) * 2 * math.pi
    KX, KY = np.meshgrid(k, k, indexing="ij")
    K = np.hypot(KX, KY); K[0, 0] = 1e9
    k0, k1 = 2 * math.pi / longest, 2 * math.pi / shortest
    A = K ** -2.6 * np.exp(-(k0 / K) ** 4) * np.exp(-(K / k1) ** 2)
    A = A * (.25 + np.abs(np.cos(np.arctan2(KY, KX) - wind)) ** spread)
    H = np.fft.ifft2(np.fft.fft2(r.normal(size=(PX, PX))) * A).real
    g = np.gradient(H, TILE / PX)
    H *= slope / math.sqrt(np.mean(g[0] ** 2 + g[1] ** 2))
    return H


def light_net(H, depth, soft=1.2, over=3):
    """how much light lands on each point of a floor at this depth: 1 = as much as without waves"""
    n = PX * over
    Z = ndimage.zoom(H, over, order=3, mode="grid-wrap", grid_mode=True)
    d = TILE / n
    gx, gy = ((np.roll(Z, -1, a) - np.roll(Z, 1, a)) / (2 * d) for a in (0, 1))
    i = np.arange(n) + .5
    X = (i[:, None] - .2481 * depth * gx / d) / over % PX
    Y = (i[None, :] - .2481 * depth * gy / d) / over % PX
    C = np.bincount((X.astype(np.int64) % PX * PX + Y.astype(np.int64) % PX).ravel(), minlength=PX * PX).reshape(PX, PX) / over ** 2
    return ndimage.gaussian_filter(C.astype(np.float32), soft, mode="wrap")


def picture(name, C, top=6.0):
    im = bpy.data.images.new(name, PX, PX, float_buffer=True, is_data=True)
    q = np.ones((PX, PX, 4), np.float32); q[..., :3] = np.clip(C, 0, top).T[..., None]
    im.pixels.foreach_set(q.ravel()); im.update(); im.pack()
    return im


def height(H, x, y, scale=1.0):
    f = lambda v: np.asarray(v, float) / scale / TILE * PX
    return ndimage.map_coordinates(H, (f(x), f(y)), order=1, mode="grid-wrap") * scale


def lit(m, im, k=.6, scale=1.0, wall=False, base=.75):
    """a floor or wall below water: its colour times the light net"""
    m = m.copy(); N, L = m.node_tree.nodes, m.node_tree.links
    i = N["Principled BSDF"].inputs["Base Color"]
    g = N.new("ShaderNodeNewGeometry"); s = N.new("ShaderNodeSeparateXYZ"); L.new(g.outputs["Position"], s.inputs[0])
    c = N.new("ShaderNodeCombineXYZ")
    def times(o, f, add=None):
        q = N.new("ShaderNodeMath"); q.operation = "MULTIPLY_ADD"; L.new(o, q.inputs[0]); q.inputs[1].default_value = f; q.inputs[2].default_value = 0
        if add is not None:
            L.new(add, q.inputs[2])
        return q.outputs[0]
    f = 1 / TILE / scale
    if wall:                                                       # on a wall the net is drawn out downwards
        L.new(times(s.outputs[0], f, times(s.outputs[1], f)), c.inputs[0]); L.new(times(s.outputs[2], f * .45), c.inputs[1])
    else:
        L.new(times(s.outputs[0], f), c.inputs[0]); L.new(times(s.outputs[1], f), c.inputs[1])
    t = N.new("ShaderNodeTexImage"); t.image = im; t.interpolation = "Cubic"; L.new(c.outputs[0], t.inputs[0])
    q = N.new("ShaderNodeSeparateColor"); L.new(t.outputs[0], q.inputs[0])
    a = N.new("ShaderNodeMath"); a.operation = "MULTIPLY_ADD"; L.new(q.outputs[0], a.inputs[0]); a.inputs[1].default_value, a.inputs[2].default_value = k, base
    v = N.new("ShaderNodeVectorMath"); v.operation = "SCALE"
    if i.links:
        L.new(i.links[0].from_socket, v.inputs[0])
    else:
        v.inputs[0].default_value = i.default_value[:3]
    L.new(a.outputs[0], v.inputs["Scale"]); L.new(v.outputs[0], i)
    return m


def water(tint=(1, 1, 1), way=None, shine=1.0, rough=0.0):
    """bends and mirrors light like water; way = what is left of red, green, blue after 1 m (for closed bodies)"""
    m = bpy.data.materials.new("real_water"); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.remove(N["Principled BSDF"])
    r, g, x, f, t, z, p = (N.new("ShaderNode" + k) for k in ("BsdfRefraction", "BsdfGlossy", "MixShader", "Fresnel", "BsdfTransparent", "MixShader", "LightPath"))
    r.inputs["IOR"].default_value = f.inputs[0].default_value = 1.33
    r.inputs["Roughness"].default_value = 0; g.inputs["Roughness"].default_value = rough
    r.inputs[0].default_value = (*tint, 1); t.inputs[0].default_value = (*tint, 1)
    a = N.new("ShaderNodeMath"); a.operation = "MULTIPLY"; a.use_clamp = True; L.new(f.outputs[0], a.inputs[0]); a.inputs[1].default_value = shine
    L.new(a.outputs[0], x.inputs[0]); L.new(r.outputs[0], x.inputs[1]); L.new(g.outputs[0], x.inputs[2])
    q = N.new("ShaderNodeMath"); q.operation = "MAXIMUM"; L.new(p.outputs["Is Shadow Ray"], q.inputs[0]); L.new(p.outputs["Is Diffuse Ray"], q.inputs[1])
    L.new(q.outputs[0], z.inputs[0]); L.new(x.outputs[0], z.inputs[1]); L.new(t.outputs[0], z.inputs[2])
    o = N["Material Output"]; L.new(z.outputs[0], o.inputs[0])
    if way:
        s = [-math.log(v) for v in way]; d = max(s)
        v = N.new("ShaderNodeVolumeAbsorption"); v.inputs["Density"].default_value = d; v.inputs["Color"].default_value = (*(1 - k / d for k in s), 1)
        L.new(v.outputs[0], o.inputs["Volume"])
    return m


def sheet(x0, x1, y0, y1, st):
    """a grid of points and its faces"""
    X, Y = np.linspace(x0, x1, max(2, round((x1 - x0) / st) + 1)), np.linspace(y0, y1, max(2, round((y1 - y0) / st) + 1))
    n, m = len(X), len(Y)
    XX, YY = np.meshgrid(X, Y, indexing="ij")
    i = np.arange((n - 1) * m).reshape(n - 1, m)[:, :-1].ravel()
    return XX.ravel(), YY.ravel(), np.c_[i, i + m, i + m + 1, i + 1], (n, m)
