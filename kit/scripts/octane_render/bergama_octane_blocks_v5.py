# -*- coding: utf-8 -*-
"""Bergama: a stream edge section block rendered with Octane at the place, light and camera of the Unreal picture.  v5, 28 Dec 2026
v5: plants, trees and stones from the render library (kit packed by bergama_library_kit_v1.py); big stones with moss on the foot; tamarisk, oleander, rockrose, reed stay ours
v4: the real plants (kit_all/kit/kit_real.blend with leaf pictures) for grass, herbs, shrubs; flowers and reed stay from meadow_kit.glb; Blender 5.3.1
v3: the two older tree models; mode test-new / final-new = the newer water of the Blender trial; earth and stone with grain in three sizes (boulder bank)
v2: trees with full crowns, meadow kit, reed model, stone pictures on upright faces and boulders, glass
Needs   bake.json and maps of bergama_block_bake_v5.py; OctaneServer open and signed in; Blender 5.2.2 or 5.3.1 with the add-on 31.12
Run     blender.exe --background --python bergama_octane_blocks_v5.py -- <block> build|surfaces|test|final|test-new|final-new
        build = scene only, no rendering;  surfaces = which part is seen at each pixel (for the comparison);  test = 960 x 540, 200 samples;  final = 1920 x 1080, 1024 samples
Writes  output/bergama_octane/blocks/<block>_<mode>.exr (raw light; bergama_block_tone_v4.py makes the picture), .txt, .blend
Works when the .txt has no FLAG line."""
import bpy, json, math, os, random, re, sys, time
import numpy as np
from mathutils import Matrix, Vector
from octane.utils import consts
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bergama_octane_raw as R
import bergama_octane_library_v1 as LL
import bergama_benches_v1 as BE
import bergama_library_table_v1 as LT
import bergama_orbx_v1 as OX

ROOT = (os.environ.get("BGA_ASSETS") or os.path.join(os.path.expanduser("~"), "Downloads", "Bergama", "Assets"))
KEY, MODE = (sys.argv[sys.argv.index("--") + 1:] + ["test"])[:2]
SRC, MAPS = os.path.join(ROOT, "cached", "edge_blocks", KEY), os.path.join(ROOT, "cached", "bergama_octane", "blocks", KEY)
OUT = os.path.join(ROOT, "output", "bergama_octane", "blocks")
os.makedirs(OUT, exist_ok=True)
NEW = MODE.endswith("-new")
W, H, SPP = {"final": (1920, 1080, 1024)}.get(MODE.split("-")[0], (960, 540, 200))
SPP = int(os.environ.get("BGA_SPP", SPP))                   # fewer samples for a quick draft
S = json.load(open(os.path.join(SRC, "scene.json"), encoding="utf-8"))
B = json.load(open(os.path.join(MAPS, "bake.json"), encoding="utf-8"))
DIST, SIZE, LOG = 900.0, 24.0, []
LIB = None                                                  # the library, opened in block() when the bake used it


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


SHEEN = float(os.environ.get("BGA_SHEEN", "0.35"))         # rough dark surfaces look greyer in Octane than in Unreal; fitted on the black cut faces of b1


def plain(name, col, rough, metal=0.0):
    m, nt, u = tree(name)
    u.inputs["Albedo"].default_value = tuple(col[:3])
    u.inputs["Roughness"].default_value, u.inputs["Metallic"].default_value = max(rough, 0.04), metal
    u.inputs["Specular"].default_value = 1.0 if metal else SHEEN
    return m


def ground():
    m, nt, u = tree("ground_map")
    for f, data, grey, sock in (("ground_col", False, False, "Albedo"), ("ground_rough", True, True, "Roughness"), ("ground_nor", True, False, "Normal"))[:2 if os.environ.get("BGA_FLAT") else 3]:
        nt.links.new(pic(nt, os.path.join(MAPS, f + ".png"), data, grey).outputs["Texture out"], u.inputs[sock])
    return m


def water():
    m, nt, u = tree("water_top")
    if NEW:
        q = B["water_new"]
        u.inputs["Albedo"].default_value, u.inputs["Roughness"].default_value, u.inputs["Dielectric IOR"].default_value = srgb_lin(q["body"]), q["rough"], q["ior"]
        nt.links.new(pic(nt, os.path.join(MAPS, "water_new_nor.png"), True).outputs["Texture out"], u.inputs["Normal"])
        return m
    for f, data, grey, sock in (("water_col", False, False, "Albedo"), ("water_op", True, True, "Opacity"), ("water_nor", True, False, "Normal")):
        nt.links.new(pic(nt, os.path.join(MAPS, f + ".png"), data, grey).outputs["Texture out"], u.inputs[sock])
    u.inputs["Roughness"].default_value, u.inputs["Dielectric IOR"].default_value = 0.05, (1 + math.sqrt(0.08 * B["water_specular"])) / (1 - math.sqrt(0.08 * B["water_specular"]))      # Unreal: share reflected straight on = 0.08 x specular
    return m


def leaf(name, M, tip=False):
    """M: colour picture, mask, light passing through, roughness"""
    m, nt, u = tree("leaf_" + name)
    c = pic(nt, os.path.join(MAPS, M["col"]), False).outputs["Texture out"]
    if tip:                                                 # straw-coloured towards the tip: second UV set runs up the plant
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
    if M["through"] > 0:
        k = nt.nodes.new("OctaneMultiplyTexture")
        nt.links.new(c, k.inputs["Texture 1"])
        k.inputs["Texture 2"].default_value = M["through"]
        nt.links.new(k.outputs["Texture out"], u.inputs["Transmission"])
        u.inputs["Transmission type"].default_value = "Thin wall (diffuse)"
    u.inputs["Roughness"].default_value = M["rough"]
    if M["alpha"]:
        nt.links.new(pic(nt, os.path.join(MAPS, M["alpha"]), True, True).outputs["Texture out"], u.inputs["Opacity"])
    return m


KIT = float(os.environ.get("BGA_KIT", "0") or 0) or (0.7 if B["grain"] else B["kit"]["gain"])      # boulder bank: leaf colours as in the Blender trial that Aras accepted


def kit_leaf(hx):
    """one leaf colour of the meadow kit"""
    m, nt, u = tree("kit_" + hx)
    c = [min(0.9, q * KIT) for q in srgb_lin(hx)]
    u.inputs["Albedo"].default_value = c
    u.inputs["Transmission"].default_value = [q * (0.45 if B["grain"] else B["kit"]["through"]) for q in c]
    u.inputs["Transmission type"].default_value, u.inputs["Roughness"].default_value = "Thin wall (diffuse)", 0.7
    return m


def scan(role):
    """the stone picture itself on box-mapped UVs (second UV set): upright faces and boulders"""
    m, nt, u = tree("scan_" + role)
    for f, data, grey, sock in (("col", False, False, "Albedo"), ("rough", True, True, "Roughness"), ("nor", True, False, "Normal")):
        n, p = pic(nt, os.path.join(MAPS, "scan_%s_%s.png" % (role, f)), data, grey), nt.nodes.new("OctaneMeshUVProjection")
        p.inputs["UV set"].default_value = 2
        nt.links.new(p.outputs[0], n.inputs["Projection"]); nt.links.new(n.outputs["Texture out"], u.inputs[sock])
    return m


# share of the light of each colour: measured on e2 against the Blender trial that Aras accepted (other lamps, so the same colour came out 13 to 15 % lighter here)
BANK = {"soil": (0.72, 0.74, 0.75), "bank": (0.72, 0.74, 0.75), "rock": (0.785, 0.80, 0.785), "rock_warm": (0.79, 0.78, 0.74), "rock_dark": (0.74, 0.79, 0.80)}
# blocks without the boulder bank (no meadow kit): the Unreal pictures show every boulder as the same pale stone; colour worked out from block a, 26 Dec 2026
PALE = None if any(p[0].startswith("kit_") for p in S["plants"]) else (0.50, 0.465, 0.40)


def grain(role, hx):
    """earth or stone of the boulder bank: colour and relief from noise in three sizes, placed in space, so no seams (recipe of block_in_blender.py)"""
    m, nt, u = tree("grain_" + role)
    rows = ((0.9, .62, 1.12, .10), (4.0, .70, 1.15, .05), (22.0, .75, 1.12, .012)) if role.startswith("rock") else ((0.8, .72, 1.18, .12), (5.0, .62, 1.22, .07), (30.0, .60, 1.20, .022))
    new, link, tall, col, up = nt.nodes.new, nt.links.new, sum(q[3] for q in rows), None, None
    gain = 1.0
    for f, lo, hi, d in rows:
        n, p, t = new("OctaneNoiseTexture"), new("OctaneXYZToUVW"), new("OctaneScale")
        p.inputs["Coordinate space"].default_value, t.inputs["Scale"].default_value = "World space", (NOISE_SCALE / f,) * 3
        n.inputs["Octaves"].default_value = 7
        link(p.outputs[0], n.inputs["Projection"]); link(t.outputs[0], n.inputs["UVW transform"])
        a = (hi - lo) / 0.4                                 # noise 0.3 to 0.7 -> lo to hi, as noise x a + c; numbers over 1 are cut off by Octane, so they move into the base colour
        top = max(a, 1.0)
        gain *= top
        w, c, r = new("OctaneMultiplyTexture"), new("OctaneRGBColor"), new("OctaneAddTexture")
        link(n.outputs[0], w.inputs["Texture 1"]); w.inputs["Texture 2"].default_value = a / top
        c.a_value = ((lo - 0.3 * a) / top,) * 3
        link(w.outputs[0], r.inputs["Texture 1"]); link(c.outputs[0], r.inputs["Texture 2"])
        k = new("OctaneMultiplyTexture")
        link(r.outputs[0], k.inputs["Texture 1"])
        if col is None:
            g = new("OctaneRGBColor"); col = g.outputs[0]
        link(col, k.inputs["Texture 2"]); col = k.outputs[0]
        b = new("OctaneMultiplyTexture")
        link(n.outputs[0], b.inputs["Texture 1"]); b.inputs["Texture 2"].default_value = d / tall
        if up is None:
            up = b.outputs[0]
        else:
            s = new("OctaneAddTexture"); link(up, s.inputs["Texture 1"]); link(b.outputs[0], s.inputs["Texture 2"]); up = s.outputs[0]
    base = PALE if PALE and role.startswith("rock") else [q * f for q, f in zip(srgb_lin(hx), BANK[role])]
    g.a_value = [min(1.0, q * gain) for q in base]
    link(col, u.inputs["Albedo"]); link(up, u.inputs["Bump"])
    u.inputs["Bump height"].default_value, u.inputs["Roughness"].default_value = tall * float(os.environ.get("BGA_BUMP", "1")), 0.95
    return m


NOISE_SCALE = float(os.environ.get("BGA_NOISE", "1"))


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


def covers(obs):
    """a test: does one of these meshes lie above a point? None without meshes"""
    if not obs:
        return None
    from mathutils.bvhtree import BVHTree
    T = [BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]) for o in obs]
    return lambda q: any(t.ray_cast(q, (0, 0, 1))[0] is not None for t in T)


OLD = os.environ.get("BGA_OLD") == "1"                     # 1 = older people, bicycles, animals beside the library (Aras 27 Dec: "you shouldnt be using any of the older assets")


def canopy_new(new):
    """timber deck block: the canopies get the roofs and supports of version 12 (Aras 2 Jan); file canopy_f1_v12.npz beside this script"""
    import bmesh
    Z = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "canopy_f1_v12.npz"))
    out = {"facet": lambda c: True, "frame_grey": lambda c: True, "timber": lambda c: c.x < .2, "glass": lambda c: c.z > 48.6, "cut": lambda c: c.z > 47.6 and c.x < .2}      # the rest is the railing and the ground
    t = []
    for r, old in out.items():
        o = next((o for o in new if o.type == "MESH" and o.name.split(".")[0] == "site__" + r), None)
        if o is None:
            raise RuntimeError("canopy part site__%s is not in the block" % r)
        M, I = o.matrix_world.copy(), np.array(o.matrix_world.inverted())
        V = Z[r].astype(float) @ I[:3, :3].T + I[:3, 3]
        me = bpy.data.meshes.new("canopy_v12_" + r)
        me.from_pydata(V.tolist(), [], Z[r + "_faces"].tolist())
        b = bmesh.new(); b.from_mesh(o.data)
        k = [f for f in b.faces if old(M @ f.calc_center_median())]
        t.append("%s %d out, %d in, %d stay" % (r, len(k), len(me.polygons), len(b.faces) - len(k)))
        bmesh.ops.delete(b, geom=k, context="FACES")
        b.from_mesh(me)
        for f in b.faces:
            f.smooth = False
        b.to_mesh(o.data); b.free()
        if "custom_normal" in o.data.attributes:            # normals of the old faces
            o.data.attributes.remove(o.data.attributes["custom_normal"])
    log("canopy: roofs and supports of version 12; " + "; ".join(t))


def block():
    global LIB
    G, seen, rocks = ground(), {}, []
    if B.get("library"):
        LIB = LL.Lib(os.path.join(ROOT, "cached", "render_library_kit"), tree, pic, plain, log)
    for part in ("site", "stones", "water", "people", "things"):
        if part == "people" and LIB and not OLD:              # the older figures
            continue
        p = os.path.join(SRC, part + ".glb")
        if part == "stones" and not (LIB and os.path.isfile(p)):
            continue
        if not os.path.isfile(p):
            log("no %s part in this block" % part)
            continue
        n = 0
        new = list(new_objects(lambda: bpy.ops.import_scene.gltf(filepath=p)))
        if part == "site" and os.path.basename(SRC.rstrip("/\\")).startswith("f1_timber_deck"):
            canopy_new(new)
        over = covers([o for o in new if o.type == "MESH" and o.name.startswith("site__bridge")])
        for o in new:
            if o.type != "MESH":
                continue
            me, name = o.data, o.name
            if LIB and not OLD and name.startswith("hex__"):   # the older bicycles, animals, bags, leaves
                bpy.data.objects.remove(o)
                continue
            if LIB and not OLD and part == "things" and name.startswith("site__timber") and BE.put(o, LIB.load, LIB.kit, lambda m_, M_: (PUT.setdefault(m_.name, []).append(M_), SEATS.append((m_, M_))), log):
                continue                                       # library benches instead of our boards
            me.transform(o.matrix_world); o.matrix_world = Matrix(); o.parent = None
            me.materials.clear()
            n += 1
            kind, _, r = name.partition("__")
            if LIB and part == "things" and r.startswith("timber") and os.path.isfile(os.path.join(SRC, "stones.glb")):      # short bench seats stand on the slabs
                me.transform(Matrix.Translation((0, 0, RAISE)))
            if kind == "hex":
                q = re.match(r"hex__([0-9A-Fa-f]{6})_(\d+)", name)
                if q.group(0) not in seen:
                    seen[q.group(0)] = plain(q.group(0), srgb_lin(q.group(1)), float(q.group(2)) / 100)
                me.materials.append(seen[q.group(0)])
            elif name.startswith("water__top"):
                map_uv(me)
                me.materials.append(water())
                o.octane.shadow_visibility = not os.environ.get("BGA_LITBED")              # the surface shades the bed, as in Unreal
            elif name.startswith("water__side"):
                me.materials.append(plain("water_side", srgb_lin("4F656B"), 0.3) if NEW or B["grain"] else plain("water_side", *B["plain"]["water_side"]))
            else:
                role = next((q for q in sorted(list(B["plain"]) + list(B["side"]), key=len, reverse=True) if r.startswith(q)), None)
                gr = None if LIB else next((q for q in sorted(B["grain"], key=len, reverse=True) if r.startswith(q)), None)
                cut3d = LIB and os.path.isfile(os.path.join(SRC, "stones.glb"))
                full = "mortar" if role in ("bridge", "bridge_road", "pavers") and cut3d else "timber" if role == "deck" and cut3d else role or ("timber" if r.startswith("timber") else None)
                if LIB and r.startswith("rock"):
                    rocks.append(o)
                elif LIB and part == "stones":
                    if not orbx(name.split(".")[0], me, seen, True):
                        me.materials.append(plain(name, (.45, .42, .37), .85))
                elif LIB and part == "site" and full in LT.ORBX and orbx(full, me, seen):
                    if role in ("deck", "quay", "terrace", "paving", "pavers") and cut3d:      # dark between the 3D boards and slabs
                        me.materials.append(plain("deck_gap", srgb_lin("3A332C" if role == "deck" else "5A5148"), .9))
                        me.polygons.foreach_set("material_index", [int(p_.normal.z > .9) for p_ in me.polygons])
                elif gr:
                    seen["grain_" + gr] = seen.get("grain_" + gr) or grain(gr, B["grain"][gr])
                    me.materials.append(seen["grain_" + gr])
                elif role in B["plain"]:
                    me.materials.append(plain(name, *B["plain"][role]))
                elif role and role in B["side"] and part == "site":                # flat and sloping faces: the baked map; upright faces: the mean colour of the same stone
                    map_uv(me)
                    if role in B["scans"]:
                        box_uv(me, B["scans"][role])
                    if "scan_" + role not in seen:
                        seen["scan_" + role] = scan(role) if role in B["scans"] else plain(name + "_side", B["side"][role][:3], B["side"][role][3])
                    me.materials.append(G); me.materials.append(seen["scan_" + role])
                    nz = np.empty(len(me.polygons) * 3, np.float32)
                    me.polygons.foreach_get("normal", nz)
                    ix = (np.abs(nz.reshape(-1, 3)[:, 2]) < 0.25) | role.startswith(("rock", "timber")) | (role.startswith("bridge") & (nz.reshape(-1, 3)[:, 2] < -0.05))
                    if over and role in ("riverbed", "bank", "soil"):        # the map is seen from above: under the bridge it shows the road, so the ground there takes its own stone
                        ix |= np.array([over(p_.center) or any(over(me.vertices[v_].co) for v_ in p_.vertices) for p_ in me.polygons])
                    if over and role == "wall" and role in B["scans"]:      # top of the river wall beside the bridge: the map shows stones of the bridge there (Aras 27 Dec), so the wall takes its own stone all over
                        ix[:] = True
                    if over and role.startswith("bridge"):  # ledges of a pier below the road: the map shows the road there
                        ix |= np.array([over(p_.center + Vector((0, 0, .02))) for p_ in me.polygons])
                    me.polygons.foreach_set("material_index", ix.astype(np.int32))
                elif r.startswith("riverbed_back") and "riverbed" in B["side"]:
                    c = B["side"]["riverbed"]
                    me.materials.append(plain(name, c[:3], c[3]))
                elif r.startswith("glass"):
                    if "glass" not in seen:                  # Aras 26 Dec: "The blue panels on canopies are glass": clear thin sheets, green only at the edges
                        m, nt, _u = tree("glass")
                        old = _u.outputs[0].links[0].to_socket
                        u = nt.nodes.new("OctaneSpecularMaterial")
                        u.inputs["Index of refraction"].default_value, u.inputs["Roughness"].default_value, u.inputs["Fake shadows"].default_value = 1.5, 0.0, True
                        u.inputs["Transmission"].default_value, u.inputs["Thin wall"].default_value = (0.93, 0.96, 0.95), True
                        nt.links.new(u.outputs[0], old)
                        nt.nodes.remove(_u)
                        seen["glass"], seen["glass_edge"] = m, plain("glass_edge", srgb_lin("7FA396"), 0.15)
                    me.materials.append(seen["glass"]); me.materials.append(seen["glass_edge"])
                    thin_edges(me)
                elif r.startswith("timber"):
                    me.materials.append(plain(name, srgb_lin("C9A77F"), 0.7))
                else:
                    log("FLAG no material for %s: mid grey" % name)
                    me.materials.append(plain(name, (0.4, 0.4, 0.4), 0.8))
        log("%s: %d meshes" % (part, n))
    if rocks:
        col = bpy.data.collections.new("boulders")
        bpy.context.scene.collection.children.link(col)
        land = [o for o in bpy.data.objects if o.type == "MESH" and re.match("site__(soil|bank|ground|lawn|meadow|riverbed)", o.name)]
        LIB.stones(rocks, land, SIZE / 2 - .01, lambda me, M: PUT.setdefault(me.name, []).append(M), col, [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("water__top")])
    if LIB and not OLD:
        people()


def people():
    """Human Generator people, library bicycles, cafe tables and chairs at the places of PEOPLE_PLACES.json.  Not placed: children and animals (none in the library)"""
    d = os.path.join(ROOT, "cached", "render_library_kit")
    f = [os.path.join(d, q) for q in ("people_cast.json", "PEOPLE_PLACES.json")]
    if not all(os.path.isfile(q) for q in f):
        log("FLAG no people: %s missing" % ", ".join(os.path.basename(q) for q in f if not os.path.isfile(q)))
        return
    cast, D = (json.load(open(q, encoding="utf-8")) for q in f)
    cast, D = cast["people"] if isinstance(cast, dict) else cast, D["blocks"][S["block"]]
    used, count, left, tables = {}, {}, {}, {}
    from mathutils.bvhtree import BVHTree
    floor = [(o.name, BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])) for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(("site__", "stones__")) and "glass" not in o.name] if os.path.isfile(os.path.join(SRC, "stones.glb")) else []
    raised, trees_ = [0, 0], {}

    def on_bench(x, y, z):
        """place on the real seat of the library bench below; a little forward where the bench has a back"""
        for me, M in SEATS:
            if math.hypot(M.translation.x - x, M.translation.y - y) < 1.2:
                back = max(v.co.z for v in me.vertices) > .6
                x += .07 if back else 0
                t = trees_.setdefault(me.name, BVHTree.FromPolygons([v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]))
                h = [q.z for i in (0, -.05, .05) for j in (0, -.05, .05) for q in [t.ray_cast(M.inverted() @ Vector((x + i, y + j, M.translation.z + .56)), Vector((0, 0, -1)), .4)[0]] if q is not None]
                if h:
                    log("sits on %s, %.3f m higher than on the old board" % (me.name, M.translation.z + max(h) - z))
                    return x, y, M.translation.z + max(h)
        return None

    def lift(x, y, z, seat=False):
        """the 3D slabs lie 4 cm higher: only what stands on one goes up, not people on grass or on a long bench; nine points, so that an open joint counts as slab"""
        up = 0.0
        for i in (0, -.05, .05):
            for j in (0, -.05, .05):
                h = [(q.z, n) for n, t in floor for q in [t.ray_cast(Vector((x + i, y + j, z + .12)), Vector((0, 0, -1)), .8)[0]] if q is not None]
                if h and (max(h)[1].startswith("stones__") or seat and "timber" in max(h)[1]):
                    up = RAISE
        raised[up == 0] += 1
        return up

    def put(key, x, y, z, deg, lean=0.0):
        me = LIB.load(key)
        if me:                                              # models look towards +y
            PUT.setdefault(me.name, []).append(Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(deg - 90), 4, "Z") @ Matrix.Rotation(math.radians(lean), 4, "Y"))
            count[key.split("_")[0]] = count.get(key.split("_")[0], 0) + 1
        return me
    ROLE = {"sit_edge": "sit", "sit_chair": "sit", "sit_table": "sit", "sit_lawn": "lawn"}
    for i, p in enumerate(D["people"]):
        r = ROLE.get(p["role"], p["role"])
        cast = [c for c in cast if c.get("job") in (None, "visitor", "student") and c.get("act") != "wade"]      # people in work clothes only where a picture asks for the job
        L = [c for c in cast if c["role"] == r and c.get("season") in (None, "", "all")] or [c for c in cast if c["role"] == r]
        if p["age"] != "adult" or not L:
            k = p["role"] + (" child" if p["age"] != "adult" else "")
            left[k] = left.get(k, 0) + 1
            continue
        table = p["role"] == "sit_table"
        c = min(L, key=lambda c: (used.get(c["key"], 0), r == "sit" and bool(c.get("table")) != table, c["sex"][0].upper() not in (p["sex"], {"W": "F"}.get(p["sex"])), (L.index(c) * 7 + i * 5 + len(S["block"])) % 11))
        used[c["key"]] = used.get(c["key"], 0) + 1
        q = on_bench(p["x"], p["y"], p["z"]) if p["role"] == "sit_chair" else None
        up_ = 0.0 if q else lift(p["x"], p["y"], p["z"], p["role"] == "sit_chair")
        x, y, z = q or (p["x"], p["y"], p["z"] + up_)
        put(c["key"], x, y, z, p["facing_deg"])
        if table:
            a, z = math.radians(p["facing_deg"]), p["z"] - (p["seat_height_above_feet_m"] or .46) + up_
            put("cgx_99_17", p["x"], p["y"], z, p["facing_deg"])
            tables.setdefault((p["group"], p["group"] is None and i), []).append((p["x"] + .8 * math.cos(a), p["y"] + .8 * math.sin(a), z))
    for L in tables.values():
        put("cgx_99_15", *np.mean(L, 0), 0)
    for b in D["bicycles"]:
        if b.get("rider_id") is None:
            put("veh_Bicycle", b["x"], b["y"], b["z"] + lift(b["x"], b["y"], b["z"]), b["facing_deg"], b.get("lean_deg") or 0)
    log("people: %s; the same one twice: %d; left out: %s, %d animals" % (count, sum(q - 1 for q in used.values()), left, len(D["animals"])))
    log("on the 3D slabs, 4 cm higher: %d, on other ground: %d" % tuple(raised))



def orbx(role, me, seen, metres=False):
    """complete .orbx material on a mesh, nothing taken out or repainted: its size comes from the UVs alone, so colour and relief stay together"""
    aid, tile = LT.ORBX[role]
    key = (aid, metres, LT.EDIT.get(role))                                     # the 3D stones take the same material without its relief picture
    if key not in seen:
        d = os.path.join(ROOT, "cached", "render_library_kit", "gsg", aid)
        seen[key] = OX.orbx_load(d, None, 1, lift=0.0 if metres else 1.0, edit=LT.EDIT.get(role)) if os.path.isdir(d) else None
        log(("orbx %s: complete material" if seen[key] else "FLAG orbx %s missing in the kit: baked picture used") % aid)
    if not seen[key]:
        return False
    if metres:                                              # the 3D stones bring UVs in metres, each stone its own part of the picture
        uv = np.empty(len(me.loops) * 2, np.float32)
        me.uv_layers[0].data.foreach_get("uv", uv)
        me.uv_layers[0].data.foreach_set("uv", uv / tile)
    else:
        while me.uv_layers:
            me.uv_layers.remove(me.uv_layers[0])
        box_uv(me, tile, along(me) if role == "bridge_road" else 0)
    me.materials.append(seen[key])
    return True


def along(me):
    """direction of the longest edge seen from above: the paving of a bridge runs with the bridge"""
    v = [me.vertices[e.vertices[1]].co - me.vertices[e.vertices[0]].co for e in me.edges]
    v = max(v, key=lambda q: math.hypot(q.x, q.y))
    return math.atan2(v.y, v.x)


def thin_edges(me):
    """slot 1 for the narrow faces round a sheet of glass (long and under 5 cm high)"""
    k = []
    for p in me.polygons:
        q = [me.vertices[i].co for i in p.vertices]
        a = max((q[i] - q[i - 1]).length for i in range(len(q)))
        k.append(1 if a > 0 and 2 * p.area / a < 0.10 and p.area / a < 0.05 and a > 0.2 else 0)
    me.polygons.foreach_set("material_index", k)


def box_uv(me, tile, turn=0):
    """second UV set: each face seen along its main direction, in tiles of the stone picture, as the three-sided mapping of Unreal"""
    n, k = len(me.loops), len(me.polygons)
    co, ix, nz, tot = np.empty(len(me.vertices) * 3, np.float32), np.empty(n, np.int32), np.empty(k * 3, np.float32), np.empty(k, np.int32)
    me.vertices.foreach_get("co", co); me.loops.foreach_get("vertex_index", ix); me.polygons.foreach_get("normal", nz); me.polygons.foreach_get("loop_total", tot)
    c, ax = co.reshape(-1, 3)[ix] / tile, np.repeat(np.abs(nz.reshape(-1, 3)).argmax(1), tot)
    if turn:
        c = np.stack([c[:, 0] * math.cos(turn) + c[:, 1] * math.sin(turn), c[:, 1] * math.cos(turn) - c[:, 0] * math.sin(turn), c[:, 2]], 1)
    u, v = np.where(ax == 0, -c[:, 1], c[:, 0]), np.where(ax == 2, c[:, 1], c[:, 2])
    me.uv_layers.new(name="box").data.foreach_set("uv", np.stack([u, v], 1).astype(np.float32).ravel())


def bounds(me):
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    return co, co.min(0), co.max(0)


def load(path):
    """[(name, mesh in metres and place, names of its material slots)] sorted by name; small stand-ins and seedlings left out"""
    imp = bpy.ops.import_scene.gltf if path.lower().endswith("glb") else bpy.ops.import_scene.fbx
    out = []
    for o in sorted(new_objects(lambda: imp(filepath=path)), key=lambda q: q.name.lower()):
        nm = o.name.lower()
        if o.type == "MESH" and not any(q in nm for q in B["skip"]) and not ("lod" in nm and "lod0" not in nm):
            me = o.data.copy()
            me.transform(o.matrix_world)
            out.append((o.name, me, [(m.name if m else "").lower() for m in o.data.materials] or [""]))
    for o in [o for o in bpy.data.objects if o.name not in KEEP]:
        bpy.data.objects.remove(o)
    return out


def refill(me, mats):
    """new materials in the slots of a mesh; clearing the slots sets every face to slot 0, so the numbers are put back"""
    i = np.empty(len(me.polygons), np.int32)
    me.polygons.foreach_get("material_index", i)
    me.materials.clear()
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", np.clip(i, 0, len(mats) - 1))


def dress(me, names, slots, what, tip=False):
    """a material for every slot of a model; slots: rows of bake.json with the pattern of the slot name"""
    mats = []
    tok = lambda t: set(w for w in "".join(ch if ch.isalnum() else " " for ch in t).split() if len(w) > 1 and not w[:-1].isdigit() and w not in ("mat", "material", "fbx"))
    for nm in names:
        if "g" in slots[0]:                                 # rule of veg() of the Unreal script, first best of the words in the name
            i = next((i for i, q in enumerate(slots) if q["g"] == nm), None)
            i = i if i is not None else max(range(len(slots)), key=lambda a: (len(tok(nm) & tok(slots[a]["g"])), -len(tok(slots[a]["g"]) - tok(nm))))
            log("%s: slot %s takes the picture of %s" % (what, nm, slots[i]["g"]))
        else:
            i = next((i for i, q in enumerate(slots) if re.search(q["rx"], nm)), None)
        if i is None:
            log("FLAG %s: no picture for the slot %s" % (what, nm))
            i = 0
        if (what, i) not in DONE:
            DONE[(what, i)] = leaf("%s_%d" % (what, i), slots[i], tip)
        mats.append(DONE[(what, i)])
    refill(me, mats)


def ue_turn(roll, pitch, yaw):
    """rotation of Unreal (left-handed, degrees) in the right-handed axes of the block"""
    sr, cr, sp, cp, sy, cy = (f(math.radians(q)) for q in (roll, pitch, yaw) for f in (math.sin, math.cos))
    R_ = np.array([[cp * cy, cp * sy, sp], [sr * sp * cy - cr * sy, sr * sp * sy + cr * cy, -sr * cp], [-(cr * sp * cy + sr * sy), cy * sr - cr * sp * sy, cr * cp]]).T
    M = np.diag([1.0, -1.0, 1.0])
    return M @ R_ @ M


def tree_models(s, row):
    """variants of a tree: ([(mesh, 4 x 4 place in the tree)], height above its ground line in m); fuller crowns from several copies, as real_tree() of the Unreal scripts"""
    P = load(row["file"])
    for _, me, names in P:
        dress(me, names, row["slots"], "tree_" + s)
    if not row["full"]:
        return [([(me, np.eye(4))], max(float(bounds(me)[2][2]), 0.01)) for _, me, _ in P]
    T, out = None, []
    for V in row["full"]:
        parts, top = [], 0.0
        for i, size, yaw, lean, up in V:
            if i == "T":
                if T is None:
                    T = load(row["trunk"])[0]
                    dress(T[1], T[2], row["slots"], "tree_" + s)
                me, h, foot = T[1], row["trunk_height"], np.zeros(3)
                co = bounds(me)[0]
            else:
                _, me, names = P[i % len(P)]
                co, lo, hi = bounds(me)
                h = max(float(hi[2]), 0.01)
                wood = {j for j, q in enumerate(names) if re.search(r"bark|trunk|stem", q)}
                low = {v for p in me.polygons if p.material_index in wood for v in p.vertices if co[v, 2] < lo[2] + 0.04 * (hi[2] - lo[2])}
                if not low:
                    log("FLAG foot of the tree %s not found: its zero point is used" % s)
                q = co[sorted(low), :2] if low else np.zeros((1, 2))
                foot = np.array([*((q.min(0) + q.max(0)) / 2), 0.0])
            M = np.eye(4)
            Q = ue_turn(lean * math.cos(math.radians(yaw)), lean * math.sin(math.radians(yaw)), 0) @ ue_turn(0, 0, yaw)      # first turned, then leaned
            M[:3, :3] = Q * size
            M[:3, 3] = np.array([0, 0, up * h]) - Q @ foot * size
            top = max(top, float((co @ M[2, :3] + M[2, 3]).max()))
            parts.append((me, M))
        out.append((parts, top))
    return out


KEEP, DONE = set(), {}
REAL = os.path.join(ROOT, "cached", "edge_blocks", "kit_all", "kit")
REAL_FOR = dict(turf="short", mead="mid", straw="dry", weed="herb", cistus="mound", oleander="shrub")      # as in the bank trial Aras accepted (trial8.py)


def cutout(path):
    """alpha of a leaf picture as its own grey picture"""
    p = os.path.join(MAPS, os.path.basename(path)[:-4] + "_alpha.png")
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


def real_kit(want):
    """plants with leaf pictures: {kind: [(mesh, low corner, high corner)]}, foot of the plant = zero"""
    with bpy.data.libraries.load(os.path.join(REAL, "kit_real.blend")) as (a, b):
        b.objects = a.objects
    out, M = {}, {}
    for o in b.objects:
        ks = [REAL_FOR[o.name.split("_")[0]]] + (["shrub"] if o.name == "cistus_Cistu4" else []) + (["tall"] if "Ammop" in o.name or "Zoysi" in o.name else [])
        ks = [k for k in ks if k in want]
        if not ks:
            continue
        me, mats = o.data, []
        for n in [m.name for m in me.materials]:
            if n not in M:
                p = os.path.join(REAL, "tex", n + ".png")
                M[n] = leaf(n, {"col": p, "alpha": cutout(p) if "Leaf" in n else None, "through": 0.5 if "Leaf" in n else 0.0, "rough": 0.7})
            mats.append(M[n])
        refill(me, mats)
        me.name = "real_" + o.name
        _, lo, hi = bounds(me)
        r = float(max(abs(lo[0]), abs(hi[0]), abs(lo[1]), abs(hi[1])))
        for k in ks:
            out.setdefault(k, []).append((me, np.array([-r, -r, 0.0]), np.array([r, r, float(hi[2])])))
    log("real plants: %s" % {k: len(v) for k, v in out.items()})
    return out


RAISE = .050                                                # as in bergama_stones_3d_v1.py
SEATS = []                                                  # library benches: (mesh, place)
PUT = {}                                                    # plant model -> its places (matrices)


def spread(col, me, L):
    """one model at many places: instances of one object. As single objects the Octane add-on needs minutes to an hour for 50,000 plants (it searches its whole list for every object)"""
    turned = [M for M in L if M.determinant() < 0 or abs(M.to_3x3().normalized().col[2].z) < .99999]      # mirrored or leaning ones (trees) stay objects
    keep = {id(M) for M in turned}
    L = [M for M in L if id(M) not in keep]
    for i, M in enumerate(turned):
        o = bpy.data.objects.new("p_%s_%d" % (me.name, i), me)
        o.matrix_world = M
        col.objects.link(o)
    if not L:
        return
    src = bpy.data.objects.new("model_" + me.name, me)
    src.hide_render = True
    col.objects.link(src)
    pm = bpy.data.meshes.new("places_" + me.name)
    pm.from_pydata([tuple(M.translation) for M in L], [], [])
    for name, v in (("turn", [tuple(M.to_euler()) for M in L]), ("size", [tuple(M.to_scale()) for M in L])):
        pm.attributes.new(name, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.array(v, np.float32).ravel())
    o = bpy.data.objects.new("places_" + me.name, pm)
    col.objects.link(o)
    g = bpy.data.node_groups.new("places_" + me.name, "GeometryNodeTree")
    for w in ("INPUT", "OUTPUT"):
        g.interface.new_socket("Geometry", in_out=w, socket_type="NodeSocketGeometry")
    a, b, i, s, e = (g.nodes.new(q) for q in ("NodeGroupInput", "NodeGroupOutput", "GeometryNodeInstanceOnPoints", "GeometryNodeObjectInfo", "FunctionNodeEulerToRotation"))
    s.inputs["Object"].default_value, s.inputs["As Instance"].default_value = src, True
    at = {}
    for name in ("turn", "size"):
        q = at[name] = g.nodes.new("GeometryNodeInputNamedAttribute")
        q.data_type, q.inputs["Name"].default_value = "FLOAT_VECTOR", name
    out = lambda n: next(x for x in n.outputs if x.enabled and x.name == "Attribute")
    g.links.new(a.outputs[0], i.inputs["Points"]); g.links.new(s.outputs["Geometry"], i.inputs["Instance"])
    g.links.new(out(at["turn"]), e.inputs[0]); g.links.new(e.outputs[0], i.inputs["Rotation"]); g.links.new(out(at["size"]), i.inputs["Scale"])
    g.links.new(i.outputs[0], b.inputs[0])
    o.modifiers.new("places", "NODES").node_group = g


def check_places():
    """the instances Blender hands to the renderer against the wanted places"""
    bpy.context.view_layer.update()
    dg, n, worst = bpy.context.evaluated_depsgraph_get(), {}, 0.0
    for q in dg.object_instances:
        if q.is_instance and q.object.name.startswith("model_"):
            k = q.object.name[6:]
            n.setdefault(k, []).append(np.array(q.matrix_world))
    tot = 0
    for k, A in n.items():
        W = np.array([np.array(M) for M in PUT[k] if not (M.determinant() < 0 or abs(M.to_3x3().normalized().col[2].z) < .99999)])
        if len(W) != len(A):
            log("FLAG %s: %d of %d places" % (k, len(A), len(W)))
            continue
        worst, tot = max(worst, float(np.abs(np.array(A) - W).max())), tot + len(A)
    log(("FLAG " if worst > .002 or not tot else "") + "instances: %d, largest difference to the wanted places %.5f" % (tot, worst))


def keeper():
    """a test of every low plant at its real width (Aras 27 Dec: "the grass flows outside"): over the top of the river wall, past the wall, or past the outline of the block -> pulled in, or None = left out"""
    from mathutils.bvhtree import BVHTree
    wall, land, hard, reach, half, n = [], [], [], {}, SIZE / 2 - .01, dict(moved=0, out=0, far=0.0)
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith("site__") and not re.search("glass|railing|timber|cut|bridge", o.name):
            t = BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
            land.append(t)
            if o.name.startswith("site__wall"):
                wall.append(t)
            elif re.match("site__(kerb|cycle|pavers|paving|quay|terrace|step|asphalt)", o.name):      # library clumps are wide: none hangs over a kerb onto a path
                hard.append(t)
    down = Vector((0, 0, -1))

    def bad(x, y, z):
        a = Vector((x, y, z + .3))
        for t in wall:                                      # wall top at the height of the plant, also where the lawn lies over it
            q = t.ray_cast(a, down, .6)[0]
            if q is not None:
                return True
        b = Vector((x, y, z + .3))
        top = max((q.z for q in (t.ray_cast(b, down, .6)[0] for t in hard) if q is not None), default=None) if LIB else None
        if top is not None and top > z - .12 and not any((q is not None and q.z >= top - .002) for q in (t.ray_cast(b, down, .6)[0] for t in land if t not in hard)):
            return True
        return bool(wall) and all(t.ray_cast(a, down, 1.3)[0] is None for t in land)

    def pull(me, M, small=0):
        if me.name not in reach:                            # farthest leaf in 16 directions
            c = bounds(me)[0]
            w = np.arange(16) * math.pi / 8
            reach[me.name] = c[(c[:, :2] @ np.array([np.cos(w), np.sin(w)])).argmax(0)]
        A, z = np.array(M), M.translation.z
        q = reach[me.name] @ A[:3, :3].T + A[:3, 3]
        mid, go = (q[:, :2].min(0) + q[:, :2].max(0)) / 2, np.zeros(2)
        r = float(np.linalg.norm(q[:, :2] - mid, axis=1).max())
        for _ in range(7):
            p = q[:, :2] + go
            go += np.minimum(0, half - p.max(0)) + np.maximum(0, -half - p.min(0))
            p = q[:, :2] + go
            b = [i for i in range(len(p)) if bad(p[i, 0], p[i, 1], z)]
            if not b:
                break
            v = (mid + go) - p[b].mean(0)
            v = v / max(float(np.linalg.norm(v)), 1e-6)
            go += v * .3 * r
        else:
            if LIB and small < 2:                           # a wide clump on a narrow green: the same one narrower
                return pull(me, M @ Matrix.Diagonal((.55, .55, 1, 1)), small + 1)
            n["out"] += 1
            return None
        d = float(np.linalg.norm(go))
        if d > 0:
            n["moved"] += 1; n["far"] = max(n["far"], d)
            M = Matrix.Translation((go[0], go[1], 0)) @ M
        return M
    return pull, n


def library_plants(kit, tr):
    """models of the library; {kind: share of the places that are used}: these clumps are wider than the ones the lists were laid out for, so fewer cover the same ground"""
    keep, area = {}, lambda q: float((q[2][0] - q[1][0]) * (q[2][1] - q[1][1])) / max(float(q[2][2] - q[1][2]), .01) ** 2      # ground covered at height 1
    for k, names in LT.PLANTS.items():
        if "kit_" + k not in B["plants"]:
            continue
        kit[k] = new = [(me, *bounds(me)[1:]) for me in (LIB.load(n) for n in names) if me]
        if len(new) < len(names):
            log("FLAG plant kind %s: %d of %d library models" % (k, len(new), len(names)))
        if new and k in LT.WIDTH:
            keep["kit_" + k] = min(1.0, max(.25, LT.WIDTH[k] / float(np.mean([area(q) for q in new]))))
    for s, names in LT.TREES.items():
        if s in B["trees"] or s in LT.TREE_AS.get(S["block"], {}).values():
            tr[s] = [([(me, np.eye(4))], float(bounds(me)[2][2])) for me in (LIB.load(n) for n in names) if me]
    for s in B["trees"]:
        if not tr.get(s):
            log("FLAG tree %s: no library model" % s)
    log("library plants, share of the places used: %s" % {k: round(v, 2) for k, v in keep.items()})
    return keep


def plants():
    pull, pulled = keeper()
    KEEP.update(o.name for o in bpy.data.objects)
    models, count, tr = {}, {}, {s: tree_models(s, row) for s, row in B["trees"].items() if not LIB and not os.environ.get("BGA_NOTREES")}
    for s, V in tr.items():
        log("tree %s: %s" % (s, ["%d parts, %.2f m, %d faces" % (len(p), h, sum(len(m.polygons) for m, _ in p)) for p, h in V]))
    kit = {}
    if not LIB and any("kit" in row for row in B["plants"].values()):
        for name, me, names in load(B["kit"]["file"]):
            mats = []
            for nm in names:
                hx = re.search(r"leaf__([0-9a-f]{6})", nm).group(1).upper()
                if hx not in DONE:
                    DONE[hx] = kit_leaf(hx)
                mats.append(DONE[hx])
            refill(me, mats)
            _, lo, hi = bounds(me)
            kit.setdefault(re.match(r"[a-z]+", name).group(0), []).append((me, lo, hi))
        kit.update(real_kit({row["kit"] for row in B["plants"].values() if "kit" in row}))
    keep = library_plants(kit, tr) if LIB else {}
    rush = [(me, *bounds(me)[1:]) for me in (LIB.load(n) for n in LT.RUSH) if me] if LIB and "kit_reed" in B["plants"] else []
    KEEP.update(o.name for o in bpy.data.objects)
    col = bpy.data.collections.new("plants")
    bpy.context.scene.collection.children.link(col)
    for k, row in B["plants"].items():
        L = models[k] = kit.get(row["kit"], []) if "kit" in row else []
        for M in row["models"]:
            for name, me, names in load(M["fbx"]):
                dress(me, names, M["slots"], "%s_%s" % (k, M["aid"]), k == "reed")
                co, lo, hi = bounds(me)
                if k == "reed":
                    ix = np.empty(len(me.loops), np.int32)
                    me.loops.foreach_get("vertex_index", ix)
                    v = (co[ix, 2] - lo[2]) / max(hi[2] - lo[2], 1e-6)
                    while len(me.uv_layers) > 1:
                        me.uv_layers.remove(me.uv_layers[-1])
                    me.uv_layers.new(name="tip").data.foreach_set("uv", np.stack([np.full_like(v, 0.5), np.clip(v, 0.002, 0.998)], 1).astype(np.float32).ravel())
                me.name = "%s_%s" % (k, name)
                L.append((me, lo, hi))
        if B["no_seedlings"] and L:
            top = max(float(q[2][2] - q[1][2]) for q in L)
            models[k] = L = [q for q in L if q[2][2] - q[1][2] > 0.3 * top]
        if not L:
            log("FLAG plant kind %s: no model" % k)
        log("plant kind %s: models %s, %d faces" % (k, [m[0].name for m in L], sum(len(m[0].polygons) for m in L)))
    rnd = random.Random(5)                                  # the same order of random numbers as in the Unreal script

    def put(me, M):
        PUT.setdefault(me.name, []).append(M)
    from mathutils.bvhtree import BVHTree
    paved = [np.array([v.co[:] for v in o.data.vertices])[:, :2] for o in bpy.data.objects if o.type == "MESH" and re.match("stones__(cycle|quay|paving|pavers|kerb|deck|terrace|bridge_road|step|wall)", o.name)] if LIB else []
    paved = np.concatenate(paved) if paved else np.zeros((0, 2))
    ground = [BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]) for o in bpy.data.objects if o.type == "MESH" and re.match("site__(lawn|bank|soil)", o.name)] if len(paved) else []

    def coords(me):
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        return co.reshape(-1, 3)

    def beside(k, x, y, z, r):
        """a low crown stays 0.3 m clear of everything paved: the plant moves away from it, onto the ground there"""
        x0, y0 = x, y
        for _ in range(60):
            d = np.array([x, y]) - paved
            n = np.hypot(d[:, 0], d[:, 1]); i = int(n.argmin())
            if n[i] >= r + .3:
                break
            q = d[i] / max(n[i], 1e-3)
            x, y = x + q[0] * .05, y + q[1] * .05
        h = [q.z for t in ground for q in [t.ray_cast(Vector((x, y, z + 3)), Vector((0, 0, -1)), 8)[0]] if q is not None]
        if (x, y) == (x0, y0):
            return x, y, z, 1.0
        if not h or max(abs(x), abs(y)) > 11.6:
            m = float(np.hypot(*(np.array([x0, y0]) - paved).T).min())
            f = min(1.0, (m - .3) / r)
            if f < .35:                                     # Aras's lawn seats version 2: a bush on the kerb hung over the cycle path
                log("%s: no room beside the path, left out" % k)
                return x0, y0, z, 0.0
            log("%s: no room beside the path, it stays and becomes %.2f times as large (%.2f m from the paving)" % (k, f, m))
            return x0, y0, z, f
        log("%s moved %.2f m off the paving (crown %.2f m wide), clear by %.2f m" % (k, math.hypot(x - x0, y - y0), 2 * r, n[i] - r))
        return x, y, max(h), 1.0
    for k, x, y, z, h, yaw, w in S["plants"]:
        if k.startswith("tree_"):                           # roots under the ground, every second one mirrored
            k = "tree_" + LT.TREE_AS.get(S["block"], {}).get(k, k[5:]) if LIB else k
            V = tr.get(k[5:])
            if V:
                i = count.get(k, 0)
                parts, hm = min(V, key=lambda q: abs(math.log(q[1] / h))) if LIB and k[5:] in LT.TREES else V[i % len(V)]      # library trees: the one nearest in height
                s = h / hm
                if len(paved) and h < 5:
                    co = np.concatenate([coords(me) * [M_[0][0], M_[1][1], M_[2][2]] for me, M_ in parts]) * s
                    x, y, z, f = beside(k, x, y, z, float(np.percentile(np.hypot(co[:, 0], co[:, 1]), 98)))
                    if not f:
                        count[k] = count.get(k, 0) + 1
                        continue
                    s *= f
                A = Matrix.Translation((x, y, z)) @ Matrix.Rotation(-math.radians(yaw), 4, "Z") @ Matrix.Diagonal((s, -s if i % 2 else s, s, 1))
                for me, M in parts:
                    put(me, A @ Matrix(M.tolist()))
                count[k] = i + 1
            continue
        L = models.get(k)
        if not L or (B["flower_draw"] and k == "flower" and rnd.random() > B["flowers"]):
            continue
        me, lo, hi = L[count.get(k, 0) % len(L)] if k == "tree" else L[rnd.randrange(len(L))]
        if keep and rnd.random() > keep.get(k, 1.0):
            count[k] = count.get(k, 0) + 1
            continue
        more = B["plants"][k]["more"] + (2 if LIB and k == "kit_reed" else 0)      # library reeds are single slim clumps: three at a place
        if rush and k == "kit_reed" and count.get(k, 0) % 12 == 5:      # sharp rush between the reeds, knee to hip high
            me, lo, hi = rush[rnd.randrange(len(rush))]
            h = min(h, .9)
        s = h / max(float(hi[2] - lo[2]), 1e-6 if B["plants"][k]["models"] else 0.01)
        sw = s * w * B["plants"][k]["wide"]
        cx, cy = float(lo[0] + hi[0]) / 2, float(lo[1] + hi[1]) / 2
        if max(abs(cx), abs(cy)) <= 0.5 * max(hi[0] - lo[0], hi[1] - lo[1]):
            cx = cy = 0.0
        for j in range(1 + more):
            f, r = 1.0 - 0.07 * j, {"reed": 0.09, "kit_reed": 0.12, "tree": 0.0}.get(k, 0.05) * j
            a = -math.radians(yaw + 140 * j)                 # Unreal turns the other way round
            dx, dy = rnd.uniform(-r, r), -rnd.uniform(-r, r)
            M = Matrix.Translation((x + dx - (cx * math.cos(a) - cy * math.sin(a)) * sw * f, y + dy - (cx * math.sin(a) + cy * math.cos(a)) * sw * f, z - float(lo[2]) * s * f - (0.06 if k == "tree" else 0.01))) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Diagonal((sw * f, sw * f, s * f, 1))
            if not re.search("tree|shrub|mound", k):         # trees and shrubs stay where they are
                M = pull(me, M)
            if M is not None:
                put(me, M)
        count[k] = count.get(k, 0) + 1
    for nm, L in PUT.items():
        spread(col, bpy.data.meshes[nm], L)
    log("low plants at the river wall and the outline: %d pulled in (%.2f m at most), %d left out" % (pulled["moved"], pulled["far"], pulled["out"]))
    log("plants: %s, %d places of %d models" % (count,sum(len(L) for L in PUT.values()), len(PUT)))
    asked = {}
    for p in S["plants"]:
        asked[p[0]] = asked.get(p[0], 0) + 1
    for k in sorted(asked):
        if count.get(k, 0) < asked[k] and not (k == "flower" and B["flower_draw"]):
            log("FLAG %s: %d of %d placed" % (k, count.get(k, 0), asked[k]))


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


def surfaces(sc, cam):
    """part of the block seen at every pixel (960 x 540): rays on the solid parts, plant points projected in front of them -> <block>_surfaces.npy + .json"""
    from mathutils.bvhtree import BVHTree
    w, h = 960, 540
    names, V, F, own, n0 = [], [], [], [], 0
    pl = bpy.data.collections["plants"]
    green = set(o.name for o in pl.objects)                 # one list for all: a search per plant took minutes with 50,000 plants
    for o in sc.objects:
        if o.type != "MESH" or o.name in green:
            continue
        n = o.name.split(".")[0] if o.name.startswith(("site__", "water__")) and "timber" not in o.name else "people and things"
        if n not in names:
            names.append(n)
        co, me = bounds(o.data)[0], o.data                    # these meshes lie at their place already
        me.calc_loop_triangles()
        q = np.empty(len(me.loop_triangles) * 3, np.int32)
        me.loop_triangles.foreach_get("vertices", q)
        V.append(co); F.append(q.reshape(-1, 3) + n0); own += [names.index(n)] * (len(q) // 3); n0 += len(co)
    tree_ = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F).tolist(), all_triangles=True)
    M, half = np.array(cam.matrix_world), 18.0 / cam.data.lens
    o, out, dep = Vector(M[:3, 3]), np.full((h, w), -1, np.int16), np.full((h, w), 1e9)
    for j in range(h):
        for i in range(w):
            c = np.array([((i + 0.5) / w * 2 - 1) * half, (1 - (j + 0.5) / h * 2) * half * h / w, -1.0])
            _p, _n, f, s = tree_.ray_cast(o, Vector(M[:3, :3] @ (c / np.linalg.norm(c))))
            if f is not None:
                out[j, i], dep[j, i] = own[f], s
    names.append("plants and trees")
    inv, by = np.linalg.inv(M), {}
    for q, L in PUT.items():
        by[q] = [np.array(A) for A in L]
    for n, L in by.items():
        co = bounds(bpy.data.meshes[n])[0]
        co = np.c_[co[::max(1, len(co) // 4000)], np.ones(len(co[::max(1, len(co) // 4000)]))]
        for A in L:
            c = (inv @ A @ co.T).T
            i, j = ((c[:, 0] / -c[:, 2] / half + 1) / 2 * w).astype(int), ((1 - c[:, 1] / -c[:, 2] / half * w / h) / 2 * h).astype(int)
            ok = (i >= 0) & (i < w) & (j >= 0) & (j < h)
            i, j, s = i[ok], j[ok], np.linalg.norm(c[ok, :3], axis=1)
            k = s < dep[j, i] - 0.01
            out[j[k], i[k]] = len(names) - 1
    np.save(os.path.join(OUT, KEY + "_surfaces.npy"), out)
    json.dump(names, open(os.path.join(OUT, KEY + "_surfaces.json"), "w"))
    log("surfaces: %s" % {n: int((out == i).sum()) for i, n in enumerate(names)})


def main():
    bpy.ops.wm.read_homefile(use_empty=True)
    import addon_utils
    if not addon_utils.check("octane")[1]:
        addon_utils.enable("octane")
    sc = bpy.context.scene
    cam, k = setup(sc)
    sun, e, sky = lights(sc)
    if MODE not in ("build", "surfaces"):
        up = (0, 0, 1)
        R.measure(sc, cam, k, {"sun": (e.inputs["Power"], (0, 0, 0), up, B["light"]["sun_lux"] * sun.matrix_world.col[2].z), "sky": (sky.inputs["Power"], (0, 0, 0), up, B["light"]["sky_lux"])}, OUT, B["light"]["ev"], log)
    k.inputs["GI clamp"].default_value = 1.0               # stray light sparks of glass and water, white dots on the walls; the picture gets 0.3 % darker
    aim(cam)
    block()
    plants()
    check_places()
    if MODE == "surfaces":
        return surfaces(sc, cam)
    i = cam.data.octane.imager
    i.denoiser, i.denoiser_type = True, "Open Image Denoise"
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, KEY + ".blend"))
    if MODE != "build":
        json.dump(kelvin(B["light"]["sun_k"]).tolist(), open(os.path.join(OUT, "sun_colour.json"), "w"))
        a = R.split(sc, os.path.join(OUT, "%s_%s" % (KEY, MODE)), W, H, SPP, k, {"sun": e.inputs["Power"], "sky": sky.inputs["Power"]}, {"sun": kelvin(B["light"]["sun_k"]), "sky": None}, OUT, log)
        log("alpha: %.3f to %.3f, covered %.3f" % (a[..., 3].min(), a[..., 3].max(), (a[..., 3] > 0.5).mean()))


try:
    main()
except Exception:
    import traceback
    log("FLAG stopped: " + traceback.format_exc())
finally:
    open(os.path.join(OUT, "%s_%s.txt" % (KEY, MODE)), "w", encoding="utf-8").write("\n".join(LOG))
