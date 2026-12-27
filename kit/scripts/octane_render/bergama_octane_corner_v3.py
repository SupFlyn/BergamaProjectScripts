# -*- coding: utf-8 -*-
"""Bergama: the study corner in Octane with measured lamps and raw light; bergama_corner_tone_v2.py then turns it into the picture the way Unreal does.  v3, 25 Dec 2026
Needs corner_octane_v1.blend of bergama_octane_corner_v1.py.   Run: blender --background --python bergama_octane_corner_v3.py -- test3|final3 [share of the plaster relief]      (1600 x 900, 120 | 700 samples for each of the 3 lamps)
Works when corner_v3_<mode>.txt has no FLAG line."""
import bpy, math, os, sys
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bergama_octane_raw as R
OUT = os.path.join(os.path.expanduser("~"), "Downloads", "Bergama", "Assets", "output", "bergama_octane", "corner")
MODE = sys.argv[sys.argv.index("--") + 1]
LOG = []
WANT = {"warm": 43.0, "graze": 4.3, "blue": 5.59}      # lux on the wall behind the plant; blue 13 % as in the log of the Unreal picture itself (s1c.run.txt 15:05), the script now says 9 %
RECT = 2.0                                             # Unreal divides a rectangular lamp by half its area (RectLightSceneProxy.cpp:50): it shines twice as bright as its lumen say
RELIEF = float(sys.argv[sys.argv.index("--") + 2]) if len(sys.argv) > sys.argv.index("--") + 2 else 1.0      # factor on the normal picture of the plaster
EV, REF = 5.6, (13.5, 14.60, 0.9)


def log(x):
    LOG.append(x); print("BGA " + x)


def kelvin(T):
    u = (0.860117757 + 1.54118254e-4 * T + 1.28641212e-7 * T * T) / (1 + 8.42420235e-4 * T + 7.08145163e-7 * T * T)
    v = (0.317398726 + 4.22806245e-5 * T + 4.20481691e-8 * T * T) / (1 - 2.89741816e-5 * T + 1.61456053e-7 * T * T)
    x, y = 3 * u / (2 * u - 8 * v + 4), 2 * v / (2 * u - 8 * v + 4)
    c = np.array([[3.2404542, -1.5371385, -0.4985314], [-0.9692660, 1.8760108, 0.0415560], [0.0556434, -0.2040259, 1.0572252]]) @ np.array([x / y, 1.0, (1 - x - y) / y])
    return tuple(float(q) for q in np.clip(c / c.max(), 0, 1))


def main():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, "corner_octane_v1.blend"))
    sc = bpy.context.scene
    k = next(n for n in sc.octane.kernel_node_graph_property.node_tree.nodes if n.bl_idname == "OctanePathTracingKernel")
    k.inputs["GI clamp"].default_value = 1000000.0
    k.inputs["Diffuse depth"].default_value = k.inputs["Specular depth"].default_value = 16
    i = sc.camera.data.octane.imager
    i.aces_tone_mapping, i.white_balance, i.exposure = False, (1.0, 1.0, 1.0), 1.0
    n = 0                                               # oak colour of the time of the Unreal picture (15:05), the script was changed to D9C08F at 15:09
    for im in bpy.data.images:
        if os.path.basename(bpy.path.abspath(im.filepath)) == "oak_col.png":
            im.filepath, n = im.filepath.replace("oak_col.png", "oak_col_DEC19E.png"), n + 1
            im.reload()
    log("%soak colour changed: %d pictures" % ("" if n else "FLAG ", n))
    P = lambda o: np.array([o.matrix_world @ v.co for v in o.data.vertices])
    g = [o for o in sc.objects if o.type == "MESH" and o.name.startswith("add_wicker_basket_02")]
    if g:                                               # the box of a tilted part is larger than the part: middle and underside from the real points, as Unreal has them
        a = np.concatenate([P(o) for o in g])
        m = Vector((15.1 - (a[:, 0].min() + a[:, 0].max()) / 2, 14.40 - (a[:, 1].min() + a[:, 1].max()) / 2, 1.542 - a[:, 2].min()))
        for o in g:
            o.matrix_world.translation += m
        log("basket on the shelf moved by %s mm (%d parts)" % ([round(q * 1000, 1) for q in m], len(g)))
    else:
        log("FLAG basket not found: %s" % [o.name for o in sc.objects if "basket" in o.name])
    n = 0
    if RELIEF != 1.0:
        for im in bpy.data.images:
            p = bpy.path.abspath(im.filepath)
            if os.path.basename(p) == "plaster_nor.png":
                q = p.replace("plaster_nor.png", "plaster_nor_%03d.png" % round(RELIEF * 100))
                w, h = im.size
                a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(-1, 4)
                v = a[:, :3] * 2 - 1; v[:, :2] *= RELIEF
                a[:, :3] = v / np.linalg.norm(v, axis=1, keepdims=True) * 0.5 + 0.5
                z = bpy.data.images.new("made", w, h); z.colorspace_settings.name = "Non-Color"
                z.pixels.foreach_set(a.ravel()); z.filepath_raw, z.file_format = q, "PNG"; z.save(); bpy.data.images.remove(z)
                im.filepath, n = q, n + 1; im.reload()
        log("%splaster relief x %.2f: %d pictures" % ("" if n else "FLAG ", RELIEF, n))
    lamps, colours = {}, {}
    for o in sc.objects:
        if o.type != "LIGHT":
            continue
        nt = o.data.node_tree
        d = next(n for n in nt.nodes if n.bl_idname == "OctaneDiffuseMaterial")
        old = next(n for n in nt.nodes if n.bl_idname == "OctaneBlackBodyEmission")
        was = old.inputs["Power"].default_value
        nt.nodes.remove(old)
        e = nt.nodes.new("OctaneTextureEmission")
        e.inputs["Texture"].default_value = (1.0, 1.0, 1.0)      # white; coloured afterwards
        colours[o.name] = kelvin(o["bga_kelvin"])
        nt.links.new(e.outputs["Emission out"], d.inputs["Emission"])
        lamps[o.name] = (e.inputs["Power"], REF, (0, -1, 0), WANT[o.name] * (RECT if o.name == "blue" else 1.0))
        log("lamp %s: power of version 1 was %.3f" % (o.name, was))
    if set(lamps) != set(WANT):
        log("FLAG lamps found: %s" % sorted(lamps))
    R.measure(sc, sc.camera, k, lamps, OUT, EV, log)
    px, spp = ((1600, 900), 700) if MODE == "final3" else ((1600, 900), 120)
    R.split(sc, os.path.join(OUT, "corner_v3_" + MODE), px[0], px[1], spp, k, {n: v[0] for n, v in lamps.items()}, colours, OUT, log)
    if MODE == "final3":
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "corner_octane_v3.blend"))


try:
    main()
except Exception:
    import traceback
    log("FLAG stopped: " + traceback.format_exc())
finally:
    open(os.path.join(OUT, "corner_v3_%s.txt" % MODE), "w", encoding="utf-8").write("\n".join(LOG))
