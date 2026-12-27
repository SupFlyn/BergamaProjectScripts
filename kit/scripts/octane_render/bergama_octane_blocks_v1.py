# -*- coding: utf-8 -*-
"""Bergama: a stream edge section block rendered with Octane at the place, light and camera of the Unreal picture.  v1, 25 Dec 2026
Needs   bake.json and maps of bergama_block_bake_v1.py; OctaneServer open and signed in; Blender 5.2.2 with the add-on 31.12
Run     blender.exe --background --python bergama_octane_blocks_v1.py -- <block> build|test|final
        build = scene only, no rendering;  test = 960 x 540, 200 samples;  final = 1920 x 1080, 1024 samples
Writes  output/bergama_octane/blocks/<block>_<mode>.exr (raw light; bergama_block_tone_v1.py makes the picture), .txt, .blend
Works when the .txt has no FLAG line."""
import bpy, json, math, os, random, re, sys, time
import numpy as np
from mathutils import Matrix, Vector
from octane.utils import consts
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bergama_octane_raw as R

ROOT = (os.environ.get("BGA_ASSETS") or os.path.join(os.path.expanduser("~"), "Downloads", "Bergama", "Assets"))
KEY, MODE = (sys.argv[sys.argv.index("--") + 1:] + ["test"])[:2]
SRC, MAPS = os.path.join(ROOT, "cached", "edge_blocks", KEY), os.path.join(ROOT, "cached", "bergama_octane", "blocks", KEY)
OUT = os.path.join(ROOT, "output", "bergama_octane", "blocks")
os.makedirs(OUT, exist_ok=True)
W, H, SPP = {"final": (1920, 1080, 1024)}.get(MODE, (960, 540, 200))
S = json.load(open(os.path.join(SRC, "scene.json"), encoding="utf-8"))
B = json.load(open(os.path.join(MAPS, "bake.json"), encoding="utf-8"))
DIST, SIZE, LOG = 900.0, 24.0, []


def log(x):
    LOG.append(x)
    print("BGA " + x)


def srgb_lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(q / 12.92 if q <= 0.04045 else ((q + 0.055) / 1.055) ** 2.4 for q in c)


# ---- Octane materials
def tree(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    u, o = nt.nodes.new("OctaneUniversalMaterial"), nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(u.outputs["Material out"], o.inputs["Surface"])
    u.inputs["BSDF model"].default_value = "GGX (energy preserving)"
    return m, nt, u


def pic(nt, path, data, grey=False, space=None):
    n = nt.nodes.new("OctaneGreyscaleImage" if grey else "OctaneRGBImage")
    n.image = bpy.data.images.load(path, check_existing=True)
    n.inputs["Color space"].ocio_color_space_name = space or (" Non-Color data" if data else " sRGB")
    n.inputs["Legacy gamma"].default_value = 1.0 if data else 2.2
    return n


def plain(name, col, rough, metal=0.0):
    m, nt, u = tree(name)
    u.inputs["Albedo"].default_value = tuple(col[:3])
    u.inputs["Roughness"].default_value, u.inputs["Metallic"].default_value = max(rough, 0.04), metal
    return m


def ground():
    m, nt, u = tree("ground_map")
    for f, data, grey, sock in (("ground_col", False, False, "Albedo"), ("ground_rough", True, True, "Roughness"), ("ground_nor", True, False, "Normal"))[:2 if os.environ.get("BGA_FLAT") else 3]:
        nt.links.new(pic(nt, os.path.join(MAPS, f + ".png"), data, grey).outputs["Texture out"], u.inputs[sock])
    return m


def water():
    m, nt, u = tree("water_top")
    for f, data, grey, sock in (("water_col", False, False, "Albedo"), ("water_op", True, True, "Opacity"), ("water_nor", True, False, "Normal")):
        nt.links.new(pic(nt, os.path.join(MAPS, f + ".png"), data, grey).outputs["Texture out"], u.inputs[sock])
    u.inputs["Roughness"].default_value, u.inputs["Dielectric IOR"].default_value = 0.05, 1.333
    return m


def leaf(kind, M):
    m, nt, u = tree("leaf_%s_%s" % (kind, M["aid"]))
    c = pic(nt, os.path.join(MAPS, M["col"]), False).outputs["Texture out"]
    if kind == "reed":                                      # straw-coloured towards the tip: second UV set runs up the plant
        g = pic(nt, os.path.join(MAPS, "reed_tip.png"), False)
        p = nt.nodes.new("OctaneMeshUVProjection")
        p.inputs["UV set"].default_value = 2
        nt.links.new(p.outputs[0], g.inputs["Projection"])
        k = nt.nodes.new("OctaneMultiplyTexture")
        h = nt.nodes.new("OctaneAddTexture")                 # the picture holds the tip colour divided by 2 (tip_gain)
        nt.links.new(g.outputs["Texture out"], h.inputs["Texture 1"]); nt.links.new(g.outputs["Texture out"], h.inputs["Texture 2"])
        nt.links.new(c, k.inputs["Texture 1"]); nt.links.new(h.outputs["Texture out"], k.inputs["Texture 2"])
        c = k.outputs["Texture out"]
    nt.links.new(c, u.inputs["Albedo"])
    k = nt.nodes.new("OctaneMultiplyTexture")
    nt.links.new(c, k.inputs["Texture 1"])
    k.inputs["Texture 2"].default_value = B["through"]
    nt.links.new(k.outputs["Texture out"], u.inputs["Transmission"])
    u.inputs["Transmission type"].default_value = "Thin wall (diffuse)"
    u.inputs["Roughness"].default_value = 0.65
    if M["alpha"]:
        nt.links.new(pic(nt, os.path.join(MAPS, M["alpha"]), True, True).outputs["Texture out"], u.inputs["Opacity"])
    return m


# ---- the block
def new_objects(fn):
    before = set(bpy.data.objects)
    fn()
    return [o for o in bpy.data.objects if o not in before]


def map_uv(me):
    """map position from above: the maps are baked over the 24 x 24 m of the block"""
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    ix = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", ix)
    uv = co.reshape(-1, 3)[ix, :2] / SIZE + 0.5
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    me.uv_layers.new(name="map").data.foreach_set("uv", uv.astype(np.float32).ravel())


def block():
    G, seen = ground(), {}
    for part in ("site", "water", "people", "things"):
        p = os.path.join(SRC, part + ".glb")
        if not os.path.isfile(p):
            log("no %s part in this block" % part)
            continue
        n = 0
        for o in new_objects(lambda: bpy.ops.import_scene.gltf(filepath=p)):
            if o.type != "MESH":
                continue
            me, name = o.data, o.name
            me.transform(o.matrix_world); o.matrix_world = Matrix(); o.parent = None
            me.materials.clear()
            n += 1
            kind, _, r = name.partition("__")
            if kind == "hex":
                q = re.match(r"hex__([0-9A-Fa-f]{6})_(\d+)", name)
                if q.group(0) not in seen:
                    seen[q.group(0)] = plain(q.group(0), srgb_lin(q.group(1)), float(q.group(2)) / 100)
                me.materials.append(seen[q.group(0)])
            elif name.startswith("water__top"):
                map_uv(me)
                me.materials.append(water())
                o.octane.shadow_visibility = True              # the surface shades the bed, as in Unreal
            elif name.startswith("water__side"):
                me.materials.append(plain("water_side", *B["plain"]["water_side"]))
            else:
                role = next((q for q in sorted(list(B["plain"]) + list(B["side"]), key=len, reverse=True) if r.startswith(q)), None)
                if role in B["plain"]:
                    me.materials.append(plain(name, *B["plain"][role]))
                elif role and part == "site":                # flat and sloping faces: the baked map; upright faces: the mean colour of the same stone
                    map_uv(me)
                    c = B["side"][role]
                    me.materials.append(G); me.materials.append(plain(name + "_side", c[:3], c[3]))
                    nz = np.empty(len(me.polygons) * 3, np.float32)
                    me.polygons.foreach_get("normal", nz)
                    me.polygons.foreach_set("material_index", (np.abs(nz.reshape(-1, 3)[:, 2]) < 0.25).astype(np.int32))
                elif r.startswith("riverbed_back") and "riverbed" in B["side"]:
                    c = B["side"]["riverbed"]
                    me.materials.append(plain(name, c[:3], c[3]))
                elif r.startswith("timber"):
                    me.materials.append(plain(name, srgb_lin("C9A77F"), 0.7))
                else:
                    log("FLAG no material for %s: mid grey" % name)
                    me.materials.append(plain(name, (0.4, 0.4, 0.4), 0.8))
        log("%s: %d meshes" % (part, n))


def plants():
    models, count = {}, {}
    col = bpy.data.collections.new("plants")
    bpy.context.scene.collection.children.link(col)
    for k, row in B["plants"].items():
        models[k] = []
        for M in row["models"]:
            mat = leaf(k, M)
            made = [o for o in new_objects(lambda: bpy.ops.import_scene.fbx(filepath=M["fbx"])) if o.type == "MESH"]
            for o in sorted(made, key=lambda q: q.name.lower()):
                nm = o.name.lower()
                if any(q in nm for q in B["skip"]) or ("lod" in nm and "lod0" not in nm):
                    bpy.data.objects.remove(o)
                    continue
                me = o.data.copy()
                me.transform(o.matrix_world)
                me.materials.clear(); me.materials.append(mat)
                me.polygons.foreach_set("material_index", np.zeros(len(me.polygons), np.int32))
                co = np.empty(len(me.vertices) * 3, np.float32)
                me.vertices.foreach_get("co", co)
                co = co.reshape(-1, 3)
                lo, hi = co.min(0), co.max(0)
                if k == "reed":
                    ix = np.empty(len(me.loops), np.int32)
                    me.loops.foreach_get("vertex_index", ix)
                    v = (co[ix, 2] - lo[2]) / max(hi[2] - lo[2], 1e-6)
                    me.uv_layers.new(name="tip").data.foreach_set("uv", np.stack([np.full_like(v, 0.5), np.clip(v, 0.002, 0.998)], 1).astype(np.float32).ravel())
                me.name = "%s_%s" % (k, o.name)
                models[k].append((me, lo, hi))
                bpy.data.objects.remove(o)
        log("plant kind %s: models %s, %d faces" % (k, [m[0].name for m in models[k]], sum(len(m[0].polygons) for m in models[k])))
    rnd = random.Random(5)                                  # the same order of random numbers as in the Unreal script
    for k, x, y, z, h, yaw, w in S["plants"]:
        L = models.get(k)
        if not L or (k == "flower" and rnd.random() > B["flowers"]):
            continue
        me, lo, hi = L[rnd.randrange(len(L))]
        s = h / max(float(hi[2] - lo[2]), 1e-6)
        sw = s * w * B["plants"][k]["wide"]
        cx, cy = float(lo[0] + hi[0]) / 2, float(lo[1] + hi[1]) / 2
        if max(abs(cx), abs(cy)) <= 0.5 * max(hi[0] - lo[0], hi[1] - lo[1]):
            cx = cy = 0.0
        for j in range(1 + B["plants"][k]["more"]):
            f, r = 1.0 - 0.07 * j, {"reed": 0.09, "grass": 0.05}.get(k, 0.0) * j
            a = -math.radians(yaw + 140 * j)                 # Unreal turns the other way round
            dx, dy = rnd.uniform(-r, r), -rnd.uniform(-r, r)
            o = bpy.data.objects.new(me.name, me)
            o.matrix_world = Matrix.Translation((x + dx - (cx * math.cos(a) - cy * math.sin(a)) * sw * f, y + dy - (cx * math.sin(a) + cy * math.cos(a)) * sw * f, z - float(lo[2]) * s * f - 0.01)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Diagonal((sw * f, sw * f, s * f, 1))
            col.objects.link(o)
        count[k] = count.get(k, 0) + 1
    log("plants: %s, %d objects" % (count, len(col.objects)))


# ---- light, camera, kernel
def kelvin(T):
    """colour of a lamp of T kelvin as Unreal works it out, luminance 1, linear sRGB"""
    u = (0.860117757 + 1.54118254e-4 * T + 1.28641212e-7 * T * T) / (1 + 8.42420235e-4 * T + 7.08145163e-7 * T * T)
    v = (0.317398726 + 4.22806245e-5 * T + 4.20481691e-8 * T * T) / (1 - 2.89741816e-5 * T + 1.61456053e-7 * T * T)
    x, y = 3 * u / (2 * u - 8 * v + 4), 2 * v / (2 * u - 8 * v + 4)
    X = np.array([x / y, 1.0, (1 - x - y) / y])
    return np.clip(np.array([[3.2404542, -1.5371385, -0.4985314], [-0.9692660, 1.8760108, 0.0415560], [0.0556434, -0.2040259, 1.0572252]]) @ X, 0, None)


def lights(sc):
    d = Vector(S["sun"]["to_sun_local"]).normalized()
    L = bpy.data.lights.new("sun", "AREA")
    L.shape, L.size = "DISK", 2 * 400 * math.tan(math.radians(B["light"]["sun_deg"] / 2))
    o = bpy.data.objects.new("sun", L)
    o.matrix_world = Matrix.Translation(d * 400) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    sc.collection.objects.link(o)
    L.use_nodes = True
    nt = L.node_tree
    nt.nodes.clear()
    e, m, u = nt.nodes.new("OctaneTextureEmission"), nt.nodes.new("OctaneDiffuseMaterial"), nt.nodes.new("ShaderNodeOutputLight")
    c = kelvin(B["light"]["sun_k"])
    e.inputs["Texture"].default_value, e.inputs["Surface brightness"].default_value = (1.0, 1.0, 1.0), True      # white; coloured afterwards
    m.inputs["Diffuse"].default_value = (0, 0, 0)
    nt.links.new(e.outputs["Emission out"], m.inputs["Emission"]); nt.links.new(m.outputs["Material out"], u.inputs["Surface"])
    w = bpy.data.worlds.new("sky")
    w.use_nodes = True
    sc.world, wt = w, w.node_tree
    wt.nodes.clear()
    t, wo = wt.nodes.new("OctaneTextureEnvironment"), wt.nodes.new("OctaneEditorWorldOutputNode")
    p = pic(wt, os.path.join(ROOT, "cached", "edge_blocks", "edge_soft_sky.hdr"), True)
    j = wt.nodes.new("OctaneSphericalProjection" if hasattr(bpy.types, "OctaneSphericalProjection") else "OctaneSpherical")
    wt.links.new(j.outputs[0], p.inputs["Projection"]); wt.links.new(p.outputs["Texture out"], t.inputs["Texture"]); wt.links.new(t.outputs[0], wo.inputs["Environment"])
    return o, e, t


def setup(sc):
    sc.render.engine = "octane"
    nt = bpy.data.node_groups.new("Octane Kernel", consts.OctaneNodeTreeIDName.KERNEL)
    nt.use_fake_user = True
    o, k = nt.nodes.new("OctaneKernelOutputNode"), nt.nodes.new("OctanePathTracingKernel")
    nt.links.new(k.outputs[0], o.inputs[0])
    k.inputs["Alpha channel"].default_value, k.inputs["Diffuse depth"].default_value, k.inputs["Specular depth"].default_value = True, 16, 16
    sc.octane.kernel_data_mode, sc.octane.kernel_node_graph_property.node_tree = "NODETREE", nt
    sc.display_settings.display_device, sc.view_settings.view_transform = "sRGB", "Raw"
    sc.octane.use_preview_setting_for_camera_imager, sc.octane.use_render_camera_imager = False, True
    c = bpy.data.cameras.new("iso")
    o = bpy.data.objects.new("iso", c)
    sc.collection.objects.link(o)
    sc.camera = o
    c.octane.autofocus, c.octane.aperture = False, 0.0
    c.clip_start, c.clip_end = 1.0, 5000.0
    return o, k


def aim(cam):
    v = Vector(S["camera"]["view_direction_local"]).normalized()
    t, mid = Vector(S["camera"]["target_local"]), Vector((0, 0, S["water_level"] + 0.8))
    t = t + v * (mid - t).dot(v)
    cam.matrix_world = Matrix.Translation(t - v * DIST) @ v.to_track_quat("-Z", "Y").to_matrix().to_4x4()
    cam.data.sensor_width, cam.data.sensor_fit = 36.0, "HORIZONTAL"
    cam.data.lens = 36.0 * DIST / S["camera"]["width_m"]
    log("camera: %.0f mm from %.0f m, picture %.2f m wide" % (cam.data.lens, DIST, S["camera"]["width_m"]))


def main():
    bpy.ops.wm.read_homefile(use_empty=True)
    import addon_utils
    if not addon_utils.check("octane")[1]:
        addon_utils.enable("octane")
    sc = bpy.context.scene
    cam, k = setup(sc)
    sun, e, sky = lights(sc)
    if MODE != "build":
        up = (0, 0, 1)
        R.measure(sc, cam, k, {"sun": (e.inputs["Power"], (0, 0, 0), up, B["light"]["sun_lux"] * sun.matrix_world.col[2].z), "sky": (sky.inputs["Power"], (0, 0, 0), up, B["light"]["sky_lux"])}, OUT, B["light"]["ev"], log)
    aim(cam)
    block()
    plants()
    i = cam.data.octane.imager
    i.denoiser, i.denoiser_type = True, "Open Image Denoise"
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, KEY + ".blend"))
    if MODE != "build":
        a = R.split(sc, os.path.join(OUT, "%s_%s" % (KEY, MODE)), W, H, SPP, k, {"sun": e.inputs["Power"], "sky": sky.inputs["Power"]}, {"sun": kelvin(B["light"]["sun_k"]), "sky": None}, OUT, log)
        log("alpha: %.3f to %.3f, covered %.3f" % (a[..., 3].min(), a[..., 3].max(), (a[..., 3] > 0.5).mean()))


try:
    main()
except Exception:
    import traceback
    log("FLAG stopped: " + traceback.format_exc())
finally:
    open(os.path.join(OUT, "%s_%s.txt" % (KEY, MODE)), "w", encoding="utf-8").write("\n".join(LOG))
