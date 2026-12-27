# -*- coding: utf-8 -*-
"""Bergama: the study corner rendered with Octane.  v1, 25 Dec 2026.
Needs: OctaneServer open and signed in, corner_v1.blend from bergama_blender_corner_v1.py, Blender 5.2.2 with the add-on 31.12.
Run: blender.exe --background --python bergama_octane_corner_v1.py -- test      (640 x 360, 128 samples; finds the exposure)
     blender.exe --background --python bergama_octane_corner_v1.py -- final     (1600 x 900, 1000 samples; exposure of the last test)
Works if: corner_octane_<mode>.png is written, the report has no FLAG line and the patches lie near those of Unreal test117 printed beside them.
Colours, lamp strengths and tone are drawing choices.  Names of nodes and settings: read from the add-on 31.12.0."""
import bpy, json, math, os, re, sys, time
import numpy as np
from octane.utils import consts

ROOT = (os.environ.get("BGA_ASSETS") or os.path.join(os.path.expanduser("~"), "Downloads", "Bergama", "Assets"))
OUT = os.path.join(ROOT, "output", "bergama_octane", "corner")
TEX = os.path.join(ROOT, "cached", "bergama_octane", "textures")
MODE = (sys.argv[sys.argv.index("--") + 1:] + ["test"])[0] if "--" in sys.argv else "test"
PX, SPP = ((1600, 900), 1000) if MODE == "final" else ((640, 360), 128)
LAMPS = {"warm": 1.0, "graze": 1.0, "blue": 1.0}      # factor on the strengths of the Unreal version
WHITE_K, THROUGH = 4000.0, 0.45                        # white point; light through leaves
# place in the picture (left, top, right, bottom as shares) and colour there in Unreal test117, measured from the PNG
PATCH = {"wall_left": ((0.02, 0.2, 0.15, 0.6), [0.811, 0.72, 0.628]),
         "wall_right": ((0.85, 0.2, 0.98, 0.6), [0.297, 0.31, 0.407]),
         "pot": ((0.23, 0.68, 0.34, 0.8), [0.424, 0.207, 0.142]),
         "table": ((0.64, 0.79, 0.76, 0.84), [0.636, 0.468, 0.371]),
         "vase": ((0.755, 0.25, 0.785, 0.33), [0.373, 0.37, 0.453]),
         "floor": ((0.02, 0.88, 0.085, 0.98), [0.704, 0.588, 0.477]),
         "chair": ((0.5, 0.85, 0.6, 0.88), [0.7, 0.502, 0.354])}
LOG = []


def log(x):
    LOG.append(x)
    print("BGA " + x)


def picture(src, name, change):
    """a changed copy of a picture (plain numbers of the file), made once"""
    dst = os.path.join(TEX, name)
    if not os.path.isfile(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
        im = bpy.data.images.load(src)
        im.colorspace_settings.name = "Non-Color"
        w, h = im.size
        a = np.empty(w * h * 4, np.float32)
        im.pixels.foreach_get(a)
        a = a.reshape(-1, 4)
        a[:, :3], a[:, 3] = np.clip(change(a[:, :3]), 0, 1), 1.0
        new = bpy.data.images.new("made", w, h, alpha=True)
        new.colorspace_settings.name = "Non-Color"
        new.pixels.foreach_set(a.ravel())
        new.filepath_raw, new.file_format = dst, "PNG"
        new.save()
        bpy.data.images.remove(im)
        bpy.data.images.remove(new)
    return dst


def flat(k):
    """normal picture with its relief reduced to the share k"""
    def f(c):
        n = c * 2 - 1
        n[:, :2] *= k
        return n / np.linalg.norm(n, axis=1, keepdims=True) * 0.5 + 0.5
    return f


def image_node(nt, path, data, kind="OctaneRGBImage"):
    n = nt.nodes.new(kind)
    n.image = bpy.data.images.load(path, check_existing=True)
    n.inputs["Color space"].ocio_color_space_name = " Non-Color data" if data else " sRGB"
    n.inputs["Legacy gamma"].default_value = 1.0 if data else 2.2
    return n


def upstream(sock):
    """the picture node behind an input of the imported material"""
    for l in sock.links:
        if l.from_node.type == "TEX_IMAGE":
            return l.from_node
        for i in l.from_node.inputs:
            n = upstream(i)
            if n:
                return n
    return None


def octane(m):
    """the same surface as Octane universal material"""
    nt = m.node_tree
    p = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not p:
        log("FLAG %s: no surface to read" % m.name)
        return
    own = json.loads(m["bga_files"]) if "bga_files" in m else None
    path = lambda n: bpy.path.abspath(n.image.filepath) if n and n.image else None
    if own:
        col, rgh, nor = own["col"], own["rough"], own["nor"]
        relief = m["bga_relief"]
    else:
        col, rgh, nor, relief = path(upstream(p.inputs["Base Color"])), path(upstream(p.inputs["Roughness"])), path(upstream(p.inputs["Normal"])), 1.0
    alpha = path(upstream(p.inputs["Alpha"]))
    base, rough = tuple(p.inputs["Base Color"].default_value)[:3], p.inputs["Roughness"].default_value
    nt.nodes.clear()
    u, o = nt.nodes.new("OctaneUniversalMaterial"), nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(u.outputs["Material out"], o.inputs["Surface"])
    u.inputs["BSDF model"].default_value = "GGX (energy preserving)"
    tag = re.sub(r"[^A-Za-z0-9]+", "_", m.name)
    c = None
    if col:
        c = image_node(nt, col, False)
        nt.links.new(c.outputs["Texture out"], u.inputs["Albedo"])
    else:
        u.inputs["Albedo"].default_value = base
    if rgh:
        if not own:                                         # glTF keeps roughness in the green channel
            rgh = picture(rgh, tag + "_rough.png", lambda a: np.repeat(a[:, 1:2], 3, 1))
        nt.links.new(image_node(nt, rgh, True, "OctaneGreyscaleImage").outputs["Texture out"], u.inputs["Roughness"])
    else:
        u.inputs["Roughness"].default_value = rough
    if nor:
        if relief < 0.999:
            nor = picture(nor, tag + "_nor.png", flat(relief))
        nt.links.new(image_node(nt, nor, True).outputs["Texture out"], u.inputs["Normal"])
    if alpha:
        nt.links.new(image_node(nt, alpha, True, "OctaneAlphaImage").outputs["Texture out"], u.inputs["Opacity"])
    leaf = bool(re.search(r"lea[fv]|calathea", m.name, re.I)) and c is not None
    if leaf:
        k = nt.nodes.new("OctaneMultiplyTexture")
        nt.links.new(c.outputs["Texture out"], k.inputs["Texture 1"])
        k.inputs["Texture 2"].default_value = THROUGH
        nt.links.new(k.outputs["Texture out"], u.inputs["Transmission"])
        u.inputs["Transmission type"].default_value = "Thin wall (diffuse)"
    log("surface %s: colour %s, roughness %s, normal %s%s%s" % (m.name, bool(col), bool(rgh), bool(nor), ", cut out" if alpha else "", ", light passes through" if leaf else ""))


def lamp(o):
    L = o.data
    lumen = o["bga_candela"] * (math.pi if L.type == "AREA" else 4 * math.pi) * LAMPS[o.name]
    if L.type == "POINT":
        L.octane.octane_point_light_type = "Sphere"
    L.use_nodes = True
    nt = L.node_tree
    nt.nodes.clear()
    e, d, u = nt.nodes.new("OctaneBlackBodyEmission"), nt.nodes.new("OctaneDiffuseMaterial"), nt.nodes.new("ShaderNodeOutputLight")
    e.inputs["Texture"].default_value, e.inputs["Power"].default_value = 1.0, lumen / 683.0
    e.inputs["Temperature"].default_value, e.inputs["Normalize"].default_value = o["bga_kelvin"], True
    e.inputs["Surface brightness"].default_value, e.inputs["Cast shadows"].default_value = False, True
    d.inputs["Diffuse"].default_value = (0.0, 0.0, 0.0)
    nt.links.new(e.outputs["Emission out"], d.inputs["Emission"])
    nt.links.new(d.outputs["Material out"], u.inputs["Surface"])
    log("lamp %s: %.0f lm, power %.2f, %.0f K" % (o.name, lumen, lumen / 683.0, o["bga_kelvin"]))


def white(K):
    """colour of a glowing body of K, linear sRGB, largest part 1 (Kim et al. 2002, 1667 to 4000 K and above)"""
    x = (-0.2661239e9 / K ** 3 - 0.2343589e6 / K ** 2 + 0.8776956e3 / K + 0.179910) if K <= 4000 else (-3.0258469e9 / K ** 3 + 2.1070379e6 / K ** 2 + 0.2226347e3 / K + 0.240390)
    y = (-0.9549476 * x ** 3 - 1.37418593 * x ** 2 + 2.09137015 * x - 0.16748867) if K <= 4000 else (3.0817580 * x ** 3 - 5.87338670 * x ** 2 + 3.75112997 * x - 0.37001483)
    X = np.array([x / y, 1.0, (1 - x - y) / y])
    c = np.array([[3.2406, -1.5372, -0.4986], [-0.9689, 1.8758, 0.0415], [0.0557, -0.2040, 1.0570]]) @ X
    return tuple(float(q) for q in np.clip(c / c.max(), 0, 1))


def render(path, px, spp, kernel):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = px
    sc.render.resolution_percentage = 100
    kernel.inputs["Max. samples"].default_value = spp
    sc.render.image_settings.file_format, sc.render.filepath = "PNG", path
    if os.path.isfile(path):
        os.remove(path)
    t = time.time()
    bpy.ops.render.render(write_still=True)
    if not os.path.isfile(path):
        raise RuntimeError("no picture written: " + path)
    im = bpy.data.images.load(path)
    im.colorspace_settings.name = "Non-Color"
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    a = a.reshape(h, w, 4)[::-1, :, :3]
    log("picture %d x %d, %d samples, %.0f s, mean %s" % (w, h, spp, time.time() - t, a.mean((0, 1)).round(3).tolist()))
    return a


def patch(a, box):
    h, w = a.shape[:2]
    x0, y0, x1, y1 = box
    return a[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)].mean((0, 1))


def main():
    os.makedirs(TEX, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, "corner_v1.blend"))
    sc = bpy.context.scene
    sc.render.engine = "octane"
    w = bpy.data.worlds.new("black")                       # no sky, as in Unreal; Octane's own default sky is white
    w.use_nodes = True
    sc.world, wt = w, w.node_tree
    wt.nodes.clear()
    env, wo = wt.nodes.new("OctaneTextureEnvironment"), wt.nodes.new("OctaneEditorWorldOutputNode")
    env.inputs["Texture"].default_value, env.inputs["Power"].default_value = (0.0, 0.0, 0.0), 0.0
    wt.links.new(env.outputs["Environment out"], wo.inputs["Environment"])
    for m in {s.material for o in sc.objects if o.type == "MESH" for s in o.material_slots if s.material}:
        octane(m)
    for o in sc.objects:
        if o.type == "LIGHT":
            lamp(o)
    nt = bpy.data.node_groups.new("Octane Kernel", consts.OctaneNodeTreeIDName.KERNEL)
    nt.use_fake_user = True
    out, k = nt.nodes.new("OctaneKernelOutputNode"), nt.nodes.new("OctanePathTracingKernel")
    nt.links.new(k.outputs[0], out.inputs[0])
    k.inputs["GI clamp"].default_value = 10.0
    sc.octane.kernel_data_mode, sc.octane.kernel_node_graph_property.node_tree = "NODETREE", nt
    # tone is made by Octane; Blender only writes the numbers
    sc.display_settings.display_device, sc.view_settings.view_transform = "sRGB", "Raw"
    sc.view_settings.exposure, sc.view_settings.use_white_balance = 0.0, False
    sc.octane.use_preview_setting_for_camera_imager, sc.octane.use_render_camera_imager = False, True
    c = sc.camera.data
    c.octane.autofocus, c.octane.use_fstop, c.octane.fstop = False, True, c.dof.aperture_fstop
    log("camera %.0f mm, aperture %.3f cm, focus %.2f m" % (c.lens, c.octane.aperture, c.dof.focus_distance))
    i = c.octane.imager
    i.white_balance, i.aces_tone_mapping = white(WHITE_K), True
    i.denoiser, i.denoiser_type = True, "Open Image Denoise"
    memo = os.path.join(OUT, "exposure_v1.json")
    goal = float(np.mean([v for _, v in PATCH.values()]))
    if MODE == "final":
        i.exposure = json.load(open(memo))["exposure"]
    else:                                                   # the light unit of Octane is not known to us: look for the exposure that gives the mean of the patches
        ex, seen = 1.0, []
        for step in range(7):
            i.exposure = ex
            a = render(os.path.join(OUT, "find_exposure.png"), (320, 180), 64, k)
            v = float(np.mean([patch(a, b) for b, _ in PATCH.values()]))
            seen.append((ex, v))
            log("exposure %.4g: patches %.3f, wanted %.3f" % (ex, v, goal))
            if abs(v - goal) < 0.01:
                break
            ex *= 30.0 if v < 0.01 else 1 / 30.0 if v > 0.97 else min(8.0, max(0.125, (goal / v) ** 2.0))
        i.exposure = min(seen, key=lambda q: abs(q[1] - goal))[0]
        if abs(min(abs(q[1] - goal) for q in seen)) > 0.03:
            log("FLAG no exposure found that fits: %s" % seen)
        json.dump({"exposure": i.exposure}, open(memo, "w"))
    a = render(os.path.join(OUT, "corner_octane_%s.png" % MODE), PX, SPP, k)
    for n, (b, v) in PATCH.items():
        log("patch %s: Octane %s, Unreal %s" % (n, patch(a, b).round(3).tolist(), v))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "corner_octane_v1.blend"))


try:
    main()
except Exception:
    import traceback
    log("FLAG stopped: " + traceback.format_exc())
finally:
    open(os.path.join(OUT, "corner_octane_%s.txt" % MODE), "w", encoding="utf-8").write("\n".join(LOG))
