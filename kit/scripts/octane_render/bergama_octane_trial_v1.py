# -*- coding: utf-8 -*-
"""Bergama: small Octane render trial of a stream edge block with the new plants (kit_real).  v1, 26 Dec 2026
For a computer without the texture library: flat colours for ground and stone, plain dark water. It shows that Blender, add-on, server and the plant pictures work; it is not the final look.
Needs   OctaneServer open and signed in; the add-on installed; free memory about 6 GB
        Downloads/Bergama/cached/edge_blocks/<block>/ (site, water, people, things .glb, scene.json)  and  .../edge_blocks/kit_all/kit/ (kit_real.blend + tex)
Run     blender --background --python bergama_octane_trial_v1.py -- b1_seating_steps 960 200        (width, samples)
Writes  output/bergama_octane/test/<block>_trial.png and .txt.   Works when the .txt has no FLAG line."""
import bpy, json, math, os, random, re, sys, time, traceback
import numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = (os.environ.get("BGA_ASSETS") or os.path.join(os.path.expanduser("~"), "Downloads", "Bergama", "Assets"))
KEY, W, SPP = (sys.argv[sys.argv.index("--") + 1:] + ["b1_seating_steps", "960", "200"])[:3] if len(sys.argv[sys.argv.index("--") + 1:]) >= 3 else ("b1_seating_steps", 960, 200)
W, SPP = int(W), int(SPP)
H = W * 9 // 16
SRC, KIT = os.path.join(ROOT, "cached", "edge_blocks", KEY), os.path.join(ROOT, "cached", "edge_blocks", "kit_all", "kit")
OUT = os.path.join(ROOT, "output", "bergama_octane", "test")
TMP = os.path.join(ROOT, "cached", "bergama_octane", "trial")
os.makedirs(OUT, exist_ok=True)
os.makedirs(TMP, exist_ok=True)
S = json.load(open(os.path.join(SRC, "scene.json"), encoding="utf-8"))
DIST, LOG, T0 = 900.0, [], time.time()
# colours of the accepted bank trial (trial8.py)
C = dict(timber="A8845F", metal="4A4D50", cut="050505", riverbed="8A877C", bank="6E5B44", deck="B08E72", cycle="B58466", quay="B5AC9B", terrace="BDB7AB", lawn="86795A", meadow="8A7D5C", kerb="B4B3AF", step="C2B49B", wall="A9A39B",
         ground="8E7C62", soil="8E7C62", bridge="B9AE9C", bridge_road="C2B8A6", rock="A39C8F", rock_warm="A5967F", rock_dark="8B857A", asphalt="8F8F90", pavers="A9A9A5", path="B9B2A2", railing="565A5E", frame_grey="6B6F70", facet="B4AFA4", glass="C9D6D8")
MAP = dict(turf="kit_short", mead="kit_mid", straw="kit_dry", weed="kit_herb", cistus="kit_mound", oleander="kit_shrub")


def log(x):
    LOG.append("%5.0f s  %s" % (time.time() - T0, x))
    print("BGA " + LOG[-1], flush=True)


def lin(h):
    return tuple(q / 12.92 if q <= .04045 else ((q + .055) / 1.055) ** 2.4 for q in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)))


def tree(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    u, o = nt.nodes.new("OctaneUniversalMaterial"), nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(u.outputs["Material out"], o.inputs["Surface"])
    return m, nt, u


def pic(nt, path, data, grey=False):
    n = nt.nodes.new("OctaneGreyscaleImage" if grey else "OctaneRGBImage")
    n.image = bpy.data.images.load(path, check_existing=True)
    n.inputs["Color space"].ocio_color_space_name = " Non-Color data" if data else " sRGB"
    n.inputs["Legacy gamma"].default_value = 1.0 if data else 2.2
    return n.outputs["Texture out"]


def plain(name, hx, rough, spec=.35):
    m, nt, u = tree(name)
    u.inputs["Albedo"].default_value, u.inputs["Roughness"].default_value, u.inputs["Specular"].default_value = lin(hx), max(rough, .04), spec
    return m


def cutout(path):
    """alpha of a leaf picture as its own grey picture"""
    p = os.path.join(TMP, os.path.basename(path)[:-4] + "_alpha.png")
    if not os.path.isfile(p):
        i = bpy.data.images.load(path)
        a = np.empty(i.size[0] * i.size[1] * 4, np.float32)
        i.pixels.foreach_get(a)
        a = a.reshape(-1, 4)
        a[:, :3], a[:, 3] = a[:, 3:], 1
        j = bpy.data.images.new("alpha", *i.size, alpha=False, is_data=True)
        j.pixels.foreach_set(a.ravel())
        j.filepath_raw, j.file_format = p, "PNG"
        j.save()
        bpy.data.images.remove(i); bpy.data.images.remove(j)
    return p


def leaf(name):
    path = os.path.join(KIT, "tex", name + ".png")
    m, nt, u = tree(name + "_oct")
    c = pic(nt, path, False)
    nt.links.new(c, u.inputs["Albedo"])
    u.inputs["Roughness"].default_value = .7
    if "Leaf" in name:
        k = nt.nodes.new("OctaneMultiplyTexture")
        nt.links.new(c, k.inputs["Texture 1"]); k.inputs["Texture 2"].default_value = .5
        nt.links.new(k.outputs["Texture out"], u.inputs["Transmission"])
        u.inputs["Transmission type"].default_value = "Thin wall (diffuse)"
        nt.links.new(pic(nt, cutout(path), True, True), u.inputs["Opacity"])
    return m


def refill(me, mats):
    i = np.empty(len(me.polygons), np.int32)
    me.polygons.foreach_get("material_index", i)
    me.materials.clear()
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", np.clip(i, 0, len(mats) - 1))


def new_objects(fn):
    old = set(bpy.data.objects)
    fn()
    return [o for o in bpy.data.objects if o not in old]


def block(make):
    seen = {}
    for part in ("site", "water", "people", "things"):
        L = new_objects(lambda: bpy.ops.import_scene.gltf(filepath=os.path.join(SRC, part + ".glb")))
        for o in L:
            if o.type != "MESH":
                continue
            n = o.name
            if n.startswith("hex__"):
                q = re.match(r"hex__([0-9A-Fa-f]{6})_(\d+)", n)
                a = (q.group(0), q.group(1), int(q.group(2)) / 100)
            elif n.startswith("water__top"):
                a = ("water_top", "26383C", .06, 1.0)
            elif n.startswith("water__side"):
                a = ("water_side", "334546", .3)
            else:
                r = n.split("__")[1]
                k = next((q for q in sorted(C, key=len, reverse=True) if r.startswith(q)), None)
                if not k:
                    log("FLAG no colour for %s" % n)
                a = (k or n, C.get(k, "808080"), .9)
            seen[a[0]] = seen.get(a[0]) or make(*a)
            o.data.materials.clear(); o.data.materials.append(seen[a[0]])
        log("%s: %d parts" % (part, len(L)))


def plants(make):
    with bpy.data.libraries.load(os.path.join(KIT, "kit_real.blend")) as (a, b):
        b.objects = a.objects
    kit, M = {}, {}
    use = set(p[0] for p in S["plants"])
    for o in b.objects:
        me, q = o.data, o.name.split("_")[0]
        ks = [MAP[q]] + (["kit_shrub"] if o.name == "cistus_Cistu4" else []) + (["kit_tall"] if "Ammop" in o.name or "Zoysi" in o.name else [])
        ks = [k for k in ks if k in use]
        if not ks:
            continue
        names = [m.name for m in me.materials]
        for n in names:
            M[n] = M.get(n) or make(n)
        refill(me, [M[n] for n in names])
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        for k in ks:
            kit.setdefault(k, []).append((me, float(co[2::3].max())))
    col = bpy.data.collections.new("plants")
    bpy.context.scene.collection.children.link(col)
    rnd, n, out = random.Random(5), 0, {}
    for k, x, y, z, h, yaw, w in S["plants"]:
        if k not in kit:
            out[k] = out.get(k, 0) + 1
            continue
        me, zm = kit[k][rnd.randrange(len(kit[k]))]
        o = bpy.data.objects.new("plant", me)
        s = h / zm
        o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Diagonal((s, s, s, 1))
        col.objects.link(o)
        n += 1
    log("plants: %d placed; not in this trial: %s" % (n, out))


def camera(sc):
    c = bpy.data.cameras.new("iso")
    o = bpy.data.objects.new("iso", c)
    sc.collection.objects.link(o)
    sc.camera = o
    v = Vector(S["camera"]["view_direction_local"]).normalized()
    t = Vector(S["camera"]["target_local"])
    t += v * (Vector((0, 0, S["water_level"] + .8)) - t).dot(v)
    o.matrix_world = Matrix.Translation(t - v * DIST) @ v.to_track_quat("-Z", "Y").to_matrix().to_4x4()
    c.sensor_width, c.sensor_fit, c.lens, c.clip_start, c.clip_end = 36.0, "HORIZONTAL", 36.0 * DIST / S["camera"]["width_m"], 1.0, 5000.0
    return o


def sky_picture():
    h, w = 256, 512
    z = np.sin(np.radians((np.arange(h) + .5) / h * 180 - 90))
    q = np.stack([np.interp(z, (0, .45, 1), v) for v in ((1.25, .78, .36), (1.2, .92, .52), (1.12, 1.12, .80))], -1)
    a = np.ones((h, w, 4), np.float32)
    a[..., :3] = q[:, None]
    p = os.path.join(TMP, "sky.exr")
    i = bpy.data.images.new("sky", w, h, float_buffer=True, is_data=True)
    i.pixels.foreach_set(a.ravel())
    i.filepath_raw, i.file_format = p, "OPEN_EXR"
    i.save()
    return p


def octane(sc, cam):
    import addon_utils
    if not addon_utils.check("octane")[1]:
        addon_utils.enable("octane")                        # for this run only, nothing is saved in the settings
    from octane.utils import consts
    import bergama_octane_raw as R
    sc.render.engine = "octane"
    nt = bpy.data.node_groups.new("Octane Kernel", consts.OctaneNodeTreeIDName.KERNEL)
    o, k = nt.nodes.new("OctaneKernelOutputNode"), nt.nodes.new("OctanePathTracingKernel")
    nt.links.new(k.outputs[0], o.inputs[0])
    k.inputs["Alpha channel"].default_value, k.inputs["Diffuse depth"].default_value, k.inputs["Specular depth"].default_value = True, 12, 16
    sc.octane.kernel_data_mode, sc.octane.kernel_node_graph_property.node_tree = "NODETREE", nt
    sc.display_settings.display_device, sc.view_settings.view_transform = "sRGB", "Raw"
    sc.octane.use_preview_setting_for_camera_imager, sc.octane.use_render_camera_imager = False, True
    cam.data.octane.autofocus, cam.data.octane.aperture = False, 0.0
    d = Vector(S["sun"]["to_sun_local"]).normalized()
    L = bpy.data.lights.new("sun", "AREA")
    L.shape, L.size = "DISK", 2 * 400 * math.tan(math.radians(1.5))
    o = bpy.data.objects.new("sun", L)
    o.matrix_world = Matrix.Translation(d * 400) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    sc.collection.objects.link(o)
    L.use_nodes = True
    nt = L.node_tree
    nt.nodes.clear()
    e, m, u = nt.nodes.new("OctaneTextureEmission"), nt.nodes.new("OctaneDiffuseMaterial"), nt.nodes.new("ShaderNodeOutputLight")
    e.inputs["Texture"].default_value, e.inputs["Surface brightness"].default_value = (1.0, .93, .83), True
    m.inputs["Diffuse"].default_value = (0, 0, 0)
    nt.links.new(e.outputs["Emission out"], m.inputs["Emission"]); nt.links.new(m.outputs["Material out"], u.inputs["Surface"])
    w = bpy.data.worlds.new("sky")
    w.use_nodes = True
    sc.world, wt = w, w.node_tree
    wt.nodes.clear()
    t, wo, j = wt.nodes.new("OctaneTextureEnvironment"), wt.nodes.new("OctaneEditorWorldOutputNode"), wt.nodes.new("OctaneSphericalProjection" if hasattr(bpy.types, "OctaneSphericalProjection") else "OctaneSpherical")
    p = pic(wt, sky_picture(), True)
    wt.links.new(j.outputs[0], p.node.inputs["Projection"]); wt.links.new(p, t.inputs["Texture"]); wt.links.new(t.outputs[0], wo.inputs["Environment"])
    i = cam.data.octane.imager
    i.denoiser, i.denoiser_type = True, "Open Image Denoise"
    R.measure(sc, cam, k, {"sun": (e.inputs["Power"], (0, 0, 0), (0, 0, 1), 2.6), "sky": (t.inputs["Power"], (0, 0, 0), (0, 0, 1), 1.3)}, TMP, 0.0, log)
    return R, k


def tone(a):
    x = a[..., :3] * np.clip(a[..., 3:], 0, 1) + 1 - np.clip(a[..., 3:], 0, 1) if a[..., 3].min() < .5 else a[..., :3]
    x = np.where(x < .6, x, .6 + .4 * (1 - np.exp(-(x - .6) / .4)))
    x = np.where(a[..., 3:] < .02, 1.0, x)
    return np.clip(np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055), 0, 1)


def save(p, f):
    h, w = p.shape[:2]
    i = bpy.data.images.new("out", w, h, alpha=False)
    i.pixels.foreach_set(np.concatenate([p, np.ones_like(p[..., :1])], -1)[::-1].astype(np.float32).ravel())
    i.filepath_raw, i.file_format = f, "PNG"
    i.save()


def main():
    log("Blender %s" % bpy.app.version_string)
    bpy.ops.wm.read_homefile(use_empty=True)
    sc = bpy.context.scene
    cam = camera(sc)
    R, k = octane(sc, cam)
    block(plain)
    plants(leaf)
    a = R.raw(sc, os.path.join(TMP, KEY), W, H, SPP, k, True, log)
    f = os.path.join(OUT, KEY + "_trial.png")
    save(tone(a), f)
    log("picture %s, covered %.3f" % (f, (a[..., 3] > .5).mean()))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        log("FLAG stopped: " + traceback.format_exc())
    finally:
        open(os.path.join(OUT, KEY + "_trial.txt"), "w", encoding="utf-8").write("\n".join(LOG))
