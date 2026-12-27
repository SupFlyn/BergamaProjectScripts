# -*- coding: utf-8 -*-
"""Bergama: study corner of Begum's dining hall as a Blender scene (same parts, places, camera, lamps as Unreal test117).  v1, 25 Dec 2026.
Run: blender.exe --background --factory-startup --python bergama_blender_corner_v1.py
Works if: output/bergama_octane/corner/corner_v1.blend is written, corner_v1.txt has no FLAG line and a preview from the camera matches test117 in places and sizes.
Renders nothing.  The surfaces are plain Blender materials with prepared pictures; the Octane materials and the Octane light strengths come in the next step, once the add-on is installed.
Coordinates: metres of the study parts (building file = + 54, - 77).  Nothing of the Archicad file changes; table, chairs and things stand here for the study only.
Values: bergama_ue5_study_corner_v1.py, bergama_ue5_inside_fixed_v1.py, bergama_ue5_inside_wood_v1.py.  Lights and colours are drawing choices.
Photometry: 683 lm/W (Blender's own light unit is radiant watt), picture exposure = 1 / (1.2 * 2^EV100)."""
import bpy, glob, json, math, os, re
import numpy as np
from mathutils import Matrix, Vector

ROOT = (os.environ.get("BGA_ASSETS") or os.path.join(os.path.expanduser("~"), "Downloads", "Bergama", "Assets"))
UEC = os.path.join(ROOT, "cached", "bergama_ue5")
TEX = os.path.join(ROOT, "cached", "bergama_octane", "textures")
OUT = os.path.join(ROOT, "output", "bergama_octane", "corner")
NAME = "corner_v1"
# scan, colour laid over it, share of that colour, size of one repeat m, roughness factor, relief of the normal map
MAT = {"plaster": ("painted_plaster_wall", "F3EDDC", 0.45, 2.0, 1.0, 0.5, 1.0),
       "floor": ("concrete_floor_worn_001", "DAD7D2", 0.30, 3.0, 0.85, 0.5, 1.0),
       "oak": ("oak_veneer_01", "D9C08F", 0.75, 0.8, 0.90, 1.0, 0.75)}      # last value: contrast of the scan
CAM = {"pos": (15.0, 10.62, 1.30), "to": (14.25, 14.62), "lens": 38.0, "shift": -0.22, "fstop": 2.8, "focus": 3.6}
PX, EV, WB = (1600, 900), 5.6, 4000.0
WALL_Y, REF = 14.62, (13.5, 14.62, 0.9)                 # lamp strengths are set on the wall behind the plant
WARM = {"at": (11.50, 12.90, 2.10), "lux": 43.0, "K": 3000.0, "r": 0.04}
GRAZE = {"at": (10.30, 14.32, 2.55), "share": 0.10, "r": 0.04}
BLUE = {"at": (17.5, 9.4, 1.25), "to": (14.2, 14.4, 0.9), "w": 2.0, "h": 1.8, "K": 7500.0, "share": 0.09}
T = (15.25, 12.95, 0.752)                               # middle and top of the table
THINGS = [("potted_plant_01", "", 13.5, 14.25, 0.0, 0, 1.15), ("wooden_display_shelves_01", "", 14.9, 14.40, 0.0, 90, 1.0),
          ("ceramic_vase_04", "", 14.6, 14.40, 1.54, 0, .8), ("wicker_basket_02", "", 15.1, 14.40, 1.54, 0, .9), ("potted_plant_04", "", 15.3, 14.40, 0.79, 0, 1.0),
          ("ceramic_vase_02", "", 14.9, 14.40, 0.79, 0, .8), ("wooden_bowl_01", "", 14.55, 14.40, 0.79, 0, .8), ("ceramic_vase_04", "", 15.25, 14.40, 1.16, 0, .8),
          ("wicker_basket_01", "", 14.9, 14.40, 1.16, 90, .7), ("planter_pot_clay", "", 13.02, 14.05, 0.0, 20, 1.0), ("calathea_orbifolia_01", "_b$", 13.02, 14.05, 0.185, 60, 1.15)]
for dx, dy in ((-0.22, 0.20), (0.24, 0.18)):
    THINGS += [("tea_set_01", "saucer_circular_03", T[0] + dx, T[1] + dy, T[2], 0, 1.0), ("tea_set_01", "cup_small_01", T[0] + dx, T[1] + dy, T[2] + 0.012, 40, 1.0)]
THINGS += [("tea_set_01", "plate_large_circular_03", T[0] - 0.02, T[1] - 0.20, T[2], 0, 1.0), ("croissant", "", T[0] - 0.02, T[1] - 0.20, T[2] + 0.012, 30, 0.75),
           ("tea_set_01", "teapot_01", T[0] + 0.16, T[1] - 0.14, T[2], 130, 1.0), ("tea_set_01", "sugar_cup_01", T[0] - 0.30, T[1] - 0.04, T[2], 20, 1.0)]
LOG = []


def log(x):
    LOG.append(x)
    print("BGA " + x)


def lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def srgb(c):
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - 0.055)


def picture(src, dst, change, data=False):
    """a changed copy of a picture; made once, again only when the source or this script is newer"""
    if os.path.isfile(dst) and os.path.getmtime(dst) > max(os.path.getmtime(src), os.path.getmtime(os.path.abspath(__file__))):
        return dst
    im = bpy.data.images.load(src)
    im.colorspace_settings.name = "Non-Color"           # the plain numbers of the file
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(-1, 4)
    c = a[:, :3] if data else lin(a[:, :3])
    c = np.clip(change(c), 0, 1)
    a[:, :3] = c if data else srgb(c)
    new = bpy.data.images.new("made", w, h, alpha=True)
    new.colorspace_settings.name = "Non-Color"
    new.pixels.foreach_set(a.ravel())
    new.filepath_raw, new.file_format = dst, "PNG"
    new.save()
    bpy.data.images.remove(im)
    bpy.data.images.remove(new)
    return dst


def scan(aid, k):
    g = [p for p in glob.glob(os.path.join(UEC, "textures", aid, "%s_%s.*" % (aid, k))) if not p.endswith(".part")]
    if not g:
        log("FLAG scan %s: no %s picture" % (aid, k))
    return g[0] if g else None


def surface(role):
    """colour rule of the Unreal scan material, written into the picture: tint x brightness of the scan, mixed with the scan itself"""
    if role in bpy.data.materials:
        return bpy.data.materials[role]
    aid, hx, amt, tile, rough, relief, con = MAT[role]
    tint = lin(np.array([int(hx[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]))

    def colour(c):
        l = c @ np.array([0.3, 0.59, 0.11])
        k = 1 + con * (np.clip(l / max(l.mean(), 0.02), 0.35, 1.8) - 1)
        return c * (1 - amt) + amt * tint[None] * k[:, None]
    m = bpy.data.materials.new(role)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    files = {"col": scan(aid, "col"), "rough": scan(aid, "rough"), "nor": scan(aid, "nor")}
    if files["col"]:
        files["col"] = picture(files["col"], os.path.join(TEX, role + "_col.png"), colour)
    if files["rough"]:
        files["rough"] = picture(files["rough"], os.path.join(TEX, role + "_rough.png"), lambda c: c * rough, True)
    for k, sock in (("col", "Base Color"), ("rough", "Roughness"), ("nor", "Normal")):
        if not files[k]:
            continue
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image, n.name = bpy.data.images.load(files[k], check_existing=True), k
        if k != "col":
            n.image.colorspace_settings.name = "Non-Color"
        if k == "nor":
            b = nt.nodes.new("ShaderNodeNormalMap")
            b.inputs["Strength"].default_value = relief
            nt.links.new(n.outputs["Color"], b.inputs["Color"])
            nt.links.new(b.outputs["Normal"], p.inputs["Normal"])
        else:
            nt.links.new(n.outputs["Color"], p.inputs[sock])
    m["bga_files"], m["bga_relief"] = json.dumps(files), relief       # read by the Octane step
    return m


def lay(ob, tile, level=False, deg=0):
    """picture places from the place in the room; level = grain along x, turned by deg (Unreal's turning sense)"""
    me = ob.data
    uv = me.uv_layers.active or me.uv_layers.new(name="UVMap")
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    M, N = ob.matrix_world, ob.matrix_world.to_3x3()
    for f in me.polygons:
        n = N @ f.normal
        n = (abs(n.x * c - n.y * s), abs(n.x * s + n.y * c), abs(n.z))
        i = n.index(max(n))
        for l in f.loop_indices:
            v = M @ me.vertices[me.loops[l].vertex_index].co
            x, y, z = v.x * c - v.y * s, v.x * s + v.y * c, v.z
            q = ((z, y), (z, x), (y, x))[i] if level else ((y, z), (x, z), (x, y))[i]
            uv.data[l].uv = (q[0] / tile, q[1] / tile)


def load(path):
    old = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    bpy.context.view_layer.update()
    new = [o for o in bpy.data.objects if o not in old]
    ms = [o for o in new if o.type == "MESH"]
    for o in ms:
        w = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = w
    for o in new:
        if o.type != "MESH":
            bpy.data.objects.remove(o)
    bpy.context.view_layer.update()
    return ms


def part(name, role, level=False, deg=0, own_uv=False):
    p = os.path.join(UEC, "study", name + ".glb")
    if not os.path.isfile(p):
        log("FLAG part %s is missing" % name)
        return
    for o in load(p):
        o.name = name
        o.data.materials.clear()
        o.data.materials.append(surface(role))
        if not (own_uv and o.data.uv_layers):
            lay(o, MAT[role][3], level, deg)
        log("part %s: %d faces" % (name, len(o.data.polygons)))


def box(x0, x1, y0, y1, z0, z1, role):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), scale=(x1 - x0, y1 - y0, z1 - z0))
    o = bpy.context.object
    o.name = "box_" + role
    o.data.materials.append(surface(role))
    bpy.context.view_layer.update()
    lay(o, MAT[role][3])


KIT, MADE = {}, 0


def corners(obs):
    P = [o.matrix_world @ Vector(c) for o in obs for c in o.bound_box]
    return [min(p[i] for p in P) for i in range(3)], [max(p[i] for p in P) for i in range(3)]


def thing(aid, pick, x, y, z, yaw, k):
    """one added model: the chosen parts together, middle at x, y, underside at z; Unreal turns the other way round"""
    global MADE
    if aid not in KIT:
        g = glob.glob(os.path.join(UEC, "furniture_polyhaven", aid, "*.gltf"))
        KIT[aid] = load(g[0]) if g else []
        for o in KIT[aid]:
            o["src"] = 1
            for c in list(o.users_collection):
                c.objects.unlink(o)
    ms = [o for o in KIT[aid] if not pick or re.search(pick, o.name.split(".")[0], re.I) or re.search(pick, o.data.name.split(".")[0], re.I)]
    if not ms:
        log("FLAG added model %s: no part like '%s' in %s" % (aid, pick, [o.name for o in KIT[aid]]))
        return
    lo, hi = corners(ms)
    M = Matrix.Translation((x, y, z + 0.002)) @ Matrix.Rotation(-math.radians(yaw), 4, "Z") @ Matrix.Scale(k, 4) @ Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))
    for o in ms:
        q = o.copy()                                    # same mesh, no second copy in memory
        bpy.context.scene.collection.objects.link(q)
        q.matrix_world = M @ o.matrix_world
        q.name, MADE = "add_%s_%s" % (aid, o.name), MADE + 1


def shelf_oak():
    """the shelf model is red orange: its own picture, less red and one step darker (factors of the Unreal version); the pale door panels keep theirs"""
    n = 0
    for o in KIT.get("wooden_display_shelves_01", []):
        lo, hi = corners([o])
        if max(hi[0] - lo[0], hi[1] - lo[1]) < 0.90:
            continue
        for s in o.data.materials:
            for t in [q for q in s.node_tree.nodes if q.type == "TEX_IMAGE" and q.image and any(l.to_socket.name == "Base Color" for l in q.outputs["Color"].links)]:
                src = bpy.path.abspath(t.image.filepath)
                if os.path.isfile(src) and not src.startswith(TEX):
                    t.image = bpy.data.images.load(picture(src, os.path.join(TEX, "shelf_oak_col_%d.png" % n), lambda c: c * np.array([0.50, 0.72, 0.95])))
                    n += 1
    log("%sshelf wood less red: %d pictures" % ("" if n else "FLAG nothing changed: ", n))


def lux(at, cd):
    """level on the wall at REF from a small lamp"""
    d = Vector(at) - Vector(REF)
    return cd * max(0.0, -d.y / d.length) / d.length_squared


def lamp(name, at, cd, K, r=None, to=None, w=0, h=0):
    L = bpy.data.lights.new(name, "AREA" if to else "POINT")
    if to:
        L.shape, L.size, L.size_y = "RECTANGLE", w, h
        L.energy = cd * math.pi / 683.0                 # cd along the axis -> lumen -> radiant watt
    else:
        L.shadow_soft_size, L.energy = r, cd * 4 * math.pi / 683.0
    L.use_temperature, L.temperature = True, K
    o = bpy.data.objects.new(name, L)
    o.location = at
    if to:
        o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    o["bga_candela"], o["bga_kelvin"] = cd, K             # read by the Octane step
    bpy.context.scene.collection.objects.link(o)
    log("lamp %s: %.0f cd, %.0f K, at %s" % (name, cd, K, at))


def main():
    os.makedirs(TEX, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    log("Blender %s" % bpy.app.version_string)
    part("wall_relief", "plaster", own_uv=True)
    part("floor_relief", "floor", own_uv=True)
    for q in ((9.0, 11.6, 14.62, 14.8, 0.0, 2.8), (16.6, 18.0, 14.62, 14.8, 0.0, 2.8), (11.6, 16.6, 14.62, 14.8, 2.4, 2.8), (9.0, 18.0, 7.0, 14.8, 2.80, 2.90)):
        box(*q, "plaster")
    box(9.0, 18.0, 7.0, 14.8, -0.10, -0.004, "floor")
    for n, d_up, d_along in (("table", 0, 0), ("table_top", 0, 0), ("chair_one", 45, 45), ("chair_two", 45, -45)):
        for q, level, deg in (("_round_up", False, d_up), ("_round_along", True, d_along)):
            if os.path.isfile(os.path.join(UEC, "study", n + q + ".glb")):
                part(n + q, "oak", level, deg)
    for q in THINGS:
        thing(*q)
    shelf_oak()
    log("added pieces: %d" % MADE)
    warm = WARM["lux"] / lux(WARM["at"], 1.0)
    lamp("warm", WARM["at"], warm, WARM["K"], WARM["r"])
    lamp("graze", GRAZE["at"], GRAZE["share"] * WARM["lux"] / lux(GRAZE["at"], 1.0), WARM["K"], GRAZE["r"])
    f, g = Vector(BLUE["to"]) - Vector(BLUE["at"]), Vector(REF) - Vector(BLUE["at"])
    lamp("blue", BLUE["at"], BLUE["share"] * WARM["lux"] / lux(BLUE["at"], max(0.0, f.normalized().dot(g.normalized()))), BLUE["K"], to=BLUE["to"], w=BLUE["w"], h=BLUE["h"])
    c = bpy.data.cameras.new("corner")
    c.sensor_width, c.sensor_fit, c.lens, c.shift_y = 36.0, "HORIZONTAL", CAM["lens"], CAM["shift"] * PX[1] / PX[0]
    c.dof.use_dof, c.dof.focus_distance, c.dof.aperture_fstop = True, CAM["focus"], CAM["fstop"]
    o = bpy.data.objects.new("corner", c)
    o.location = CAM["pos"]
    o.rotation_euler = (math.pi / 2, 0, math.atan2(CAM["to"][1] - CAM["pos"][1], CAM["to"][0] - CAM["pos"][0]) - math.pi / 2)
    sc.collection.objects.link(o)
    sc.camera = o
    sc.render.resolution_x, sc.render.resolution_y = PX
    v = sc.view_settings
    v.exposure = math.log2(683.0 / (1.2 * 2 ** EV))
    try:
        v.use_white_balance, v.white_balance_temperature = True, WB
    except Exception as ex:
        log("FLAG white balance not set: %s" % ex)
    p = os.path.join(OUT, NAME + ".blend")
    bpy.ops.wm.save_as_mainfile(filepath=p)
    log("saved %s, %.0f MB, %d objects, %.2f million faces" % (p, os.path.getsize(p) / 1e6, len(sc.objects), sum(len(q.data.polygons) for q in sc.objects if q.type == "MESH") / 1e6))


try:
    main()
except Exception:
    import traceback
    log("FLAG stopped: " + traceback.format_exc())
finally:
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, NAME + ".txt"), "w", encoding="utf-8").write("\n".join(LOG))
