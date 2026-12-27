"""Packs the chosen library files into one small set for the Octane scenes: models in metres, pictures at most 2048 px, one table of materials.
Reads the library, writes only into the kit folder, renders nothing. Takes up again where it stopped.
Run: blender.exe -b --factory-startup --python bergama_library_kit_v1.py -- CHOSEN.csv look_relink.csv "C:\\...\\Render Library" "<orbx folder>" "<kit folder>"
     orbx folder: one unpacked folder per gsg_ id with project.ocs and assets\\<names of project.ocs>
Works when the last line says "done" with 0 flags. The kit: models\\<id>.blend, tex\\, gsg\\<id>\\ (project.ocs + assets), kit.json"""
import bpy, csv, json, os, re, shutil, sys
import numpy as np

TABLE, RELINK, LIB, ORBX, KIT = sys.argv[sys.argv.index("--") + 1:][:5]
TOP, INCH, FLAGS = 2048, 0.0254, []
for d in ("models", "tex", "gsg"):
    os.makedirs(os.path.join(KIT, d), exist_ok=True)
JS = os.path.join(KIT, "kit.json")
K = json.load(open(JS, encoding="utf-8")) if os.path.isfile(JS) else {}
LINK = {(r["id"], r["file_named_in_model"].lower()): os.path.join(LIB, r["real_path_in_Render_Library"]) for r in csv.DictReader(open(RELINK, encoding="utf-8-sig"))}
STRAW = np.array([0.78, 0.69, 0.47], np.float32)
# cars and bicycles have materials without pictures: colour, roughness, metal, clear
RULES = [("glass_red", (.5, .02, .02), .05, 0, 1), ("glass_orange", (.8, .3, .03), .05, 0, 1), ("glass", (.93, .95, .95), .03, 0, 1), ("chrome", (.8, .8, .8), .08, 1, 0), ("brush", (.6, .6, .6), .3, 1, 0),
         ("metal_black", (.03, .03, .03), .35, 0, 0), ("metal", (.35, .35, .35), .4, 1, 0), ("tire|rubber", (.02, .02, .02), .8, 0, 0), ("shiny_black|leather_black|lcd", (.02, .02, .02), .25, 0, 0),
         ("plastic_rough_black", (.03, .03, .03), .6, 0, 0), ("plastic", (.2, .2, .2), .6, 0, 0), ("white|plate", (.75, .75, .75), .4, 0, 0), ("paint", (.62, .63, .62), .2, 0, 0)]


def flag(x):
    FLAGS.append(x)
    print("FLAG " + x, flush=True)


def safe(x):
    return re.sub(r"[^A-Za-z0-9_-]+", "_", x)


def save(img, name, straw=False):
    """picture at most 2048 px as JPEG; the alpha, if it has one, as its own grey PNG -> (colour file, alpha file or None)"""
    c, a = "tex/%s.jpg" % safe(name), "tex/%s_alpha.png" % safe(name)
    if os.path.isfile(os.path.join(KIT, c)):
        return c, a if os.path.isfile(os.path.join(KIT, a)) else None
    img = img.copy()
    if max(img.size) > TOP:
        s = TOP / max(img.size)
        img.scale(max(1, int(img.size[0] * s)), max(1, int(img.size[1] * s)))
    w, h = img.size
    p = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(p)
    p = p.reshape(-1, 4)
    hole = float(p[:, 3].min()) < 0.98
    for want, f, px, kind in ((True, c, p[:, :3], "JPEG"), (hole, a, np.repeat(p[:, 3:], 3, 1), "PNG")):
        if not want:
            continue
        if straw and kind == "JPEG":                        # dry grass: the library colours it in its own shader, so the green picture takes the straw colour here
            g = px @ np.array([.3, .59, .11], np.float32)
            px = np.clip((g / max(float(g.mean()), 1e-4))[:, None] * .75 * STRAW, 0, 1)
        o = bpy.data.images.new("out", w, h, alpha=False)
        o.pixels.foreach_set(np.c_[px, np.ones(len(px), np.float32)].astype(np.float32).ravel())
        o.filepath_raw, o.file_format = os.path.join(KIT, f), kind
        o.save(quality=90) if kind == "JPEG" else o.save()
        bpy.data.images.remove(o)
    bpy.data.images.remove(img)
    return c, a if hole else None


def file_image(path):
    return bpy.data.images.load(path, check_existing=True)


def nodes(tree, seen):
    for n in tree.nodes:
        yield n
        if n.type == "GROUP" and n.node_tree and n.node_tree.name not in seen:
            seen.add(n.node_tree.name)
            yield from nodes(n.node_tree, seen)


def material(key, m):
    """what the Octane material needs: pictures by role, else plain values"""
    R = dict(col=None, alpha=None, nor=None, bump=None, color=None, rough=0.6, metal=0.0, clear=0.0)
    dry = bool(re.search(r"-Dry|_autumn", key)) and "Leaf" not in key
    pics, bsdf = {}, None
    for n in nodes(m.node_tree, set()) if m.node_tree else ():
        if n.type == "BSDF_PRINCIPLED" and bsdf is None:
            bsdf = n
        if n.type != "TEX_IMAGE" or not n.image:
            continue
        f = os.path.basename((n.image.filepath or n.image.name).replace("\\", "/"))
        to = " ".join(l.to_socket.name for o in n.outputs for l in o.links)
        if re.search(r"noise|macro|moss|refle[ck]t|raytrace", f, re.I) or f.lower() == "bump.png" or f.lower() == "bump.jpg":
            continue
        role = "nor" if re.search(r"_normal", f, re.I) else "bump" if re.search(r"_bump", f, re.I) else "alpha" if re.search(r"_opacity", f, re.I) else "col" if re.search(r"diffuse", f, re.I) or "Base Color" in to else None
        if role and role not in pics:
            pics[role] = (n.image, f)
    for role, (im, f) in pics.items():
        if not im.has_data:
            _ = im.pixels[0:1]                              # loads the picture
        if not im.size[0]:
            p = LINK.get((key, f.lower()))
            if not p or not os.path.isfile(p):
                flag("%s: picture %s not found" % (key, f))
                continue
            im = file_image(p)
        c, a = save(im, (key + "__" if dry or key.startswith("cgx") else "") + os.path.splitext(f)[0], dry and role == "col")
        R[role] = c
        if role == "col" and a:
            R["alpha"] = R["alpha"] or a
    if bsdf:
        v = lambda s: bsdf.inputs[s].default_value if s in bsdf.inputs and not bsdf.inputs[s].is_linked else None
        R["color"] = [round(q, 4) for q in v("Base Color")[:3]] if v("Base Color") is not None else None
        for s, q in (("Roughness", "rough"), ("Metallic", "metal"), ("Transmission Weight", "clear")):
            if v(s) is not None:
                R[q] = round(float(v(s)), 3)
    if key.startswith("veh_"):
        q = next((q for q in RULES if re.search(q[0], m.name, re.I)), None)
        if q:
            R.update(color=q[1], rough=q[2], metal=q[3], clear=q[4])
        elif not R["col"]:
            flag("%s: no rule for the material %s" % (key, m.name))
    if key.startswith("cgx_"):
        R["metal"] = 0.0 if R["col"] else R["metal"]
    if not R["col"] and not R["color"]:
        R["color"] = [.5, .5, .5]
        flag("%s: %s has neither picture nor colour, grey" % (key, m.name))
    return R


def model(r):
    key, path = r["id"], os.path.join(LIB, r["path"])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if r["format"] == "obj":
        bpy.ops.wm.obj_import(filepath=path)
        if key == "cgx_60_12":                              # the .obj asks for a .mtl under another name; the pictures are found through the table
            for i in range(1, 5):
                m = next((m for m in bpy.data.materials if m.name.endswith("_%02d" % i)), None)
                if m is None or (m.node_tree and any(n.type == "TEX_IMAGE" for n in m.node_tree.nodes)):
                    continue
                flag("%s: material %s came in without pictures" % (key, m.name))
    else:
        with bpy.data.libraries.load(path) as (a, b):
            b.objects = a.objects
        for o in b.objects:
            if o and o.name not in bpy.context.scene.collection.all_objects:
                bpy.context.scene.collection.objects.link(o)
    plant = key.startswith("btq_") and "Rock" not in key
    for o in bpy.data.objects:
        for m in list(o.modifiers):
            if m.type == "SUBSURF" and (plant or key.startswith("veh_")):
                o.modifiers.remove(m)
    bpy.context.view_layer.update()
    dg, V, F, S, UV, NS, mats, n0 = bpy.context.evaluated_depsgraph_get(), [], [], [], [], [], [], 0
    for o in list(bpy.data.objects):
        if o.type != "MESH" or not len(o.data.polygons) or not o.material_slots or o.name.startswith("WGT"):
            continue
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        me.transform(o.matrix_world)
        if o.matrix_world.determinant() < 0:
            me.flip_normals()
        me.calc_loop_triangles()
        co, tri, lp, sl = np.empty(len(me.vertices) * 3, np.float32), np.empty(len(me.loop_triangles) * 3, np.int32), np.empty(len(me.loop_triangles) * 3, np.int32), np.empty(len(me.loop_triangles), np.int32)
        me.vertices.foreach_get("co", co); me.loop_triangles.foreach_get("vertices", tri); me.loop_triangles.foreach_get("loops", lp); me.loop_triangles.foreach_get("material_index", sl)
        sm = np.empty(len(me.polygons), bool); me.polygons.foreach_get("use_smooth", sm)
        pi = np.empty(len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get("polygon_index", pi)
        uv = np.zeros((len(me.loops), 2), np.float32)
        if me.uv_layers:
            q = np.empty(len(me.loops) * 2, np.float32); (me.uv_layers.active or me.uv_layers[0]).data.foreach_get("uv", q); uv = q.reshape(-1, 2)
        names = [s.material.name if s.material else "" for s in o.material_slots]
        for x in names:
            if x not in mats:
                mats.append(x)
        table = np.array([mats.index(x) for x in names])
        V.append(co.reshape(-1, 3)); F.append(tri.reshape(-1, 3) + n0); S.append(table[np.clip(sl, 0, len(table) - 1)]); UV.append(uv[lp]); NS.append(sm[pi]); n0 += len(me.vertices)
        e.to_mesh_clear()
    if not V:
        return flag("%s: no faces" % key)
    V, F, S, UV, NS = (np.concatenate(q) for q in (V, F, S, UV, NS))
    if key.startswith("cgx_"):
        V = V * INCH
    lo, hi = V.min(0), V.max(0)
    if not plant and "Rock" not in key:                     # things: middle of the footprint on zero; plants and trees keep the foot the maker gave them
        V[:, :2] -= (lo[:2] + hi[:2]) / 2
    if key != "cgx_35_49" and not plant:
        V[:, 2] -= lo[2]
    M = {x: material(key, bpy.data.materials[x]) if x else dict(color=[.5, .5, .5], rough=.6, metal=0, clear=0) for x in mats}
    me = bpy.data.meshes.new(key)
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(len(F) * 3); me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32))
    me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, len(F) * 3, 3, dtype=np.int32))
    for x in mats:
        me.materials.append(bpy.data.materials.new("%s|%s" % (key, x)))
    me.polygons.foreach_set("material_index", S.astype(np.int32)); me.polygons.foreach_set("use_smooth", NS)
    me.uv_layers.new(name="uv").data.foreach_set("uv", UV.astype(np.float32).ravel())
    me.update(calc_edges=True); me.validate()
    o = bpy.data.objects.new(key, me)
    bpy.data.libraries.write(os.path.join(KIT, "models", key + ".blend"), {o}, compress=True)
    K[key] = dict(kind="model", file="models/%s.blend" % key, size=[round(float(q), 3) for q in hi - lo], faces=len(F), materials={"%s|%s" % (key, x): M[x] for x in mats})
    print("%s: %.2f x %.2f x %.2f m, %d triangles, %d materials" % (key, *(hi - lo), len(F), len(mats)), flush=True)


def scan(r):
    """pbr_ and rd_: loose pictures beside each other in one folder"""
    d, key, R = os.path.dirname(os.path.join(LIB, r["path"])), r["id"], {}
    pat = dict(col=r"_diffuse\.|_COLOR_4k\.", nor=r"_normal\.|_NORMAL_4k\.", height=r"_height\.|_BUMP_4k\.", ao=r"_ao\.|_AO_4k\.", rough=r"_ROUGHNESS_4k\.")
    for role, p in pat.items():
        f = next((f for f in sorted(os.listdir(d)) if re.search(p, f)), None)
        if f:
            R[role] = save(file_image(os.path.join(d, f)), key + "__" + role)[0]
        elif role in ("col", "nor"):
            flag("%s: no %s picture" % (key, role))
    K[key] = dict(kind="scan", **R)
    print("%s: %s" % (key, sorted(R)), flush=True)


def orbx(r):
    """gsg_: project.ocs as it is, its pictures at most 2048 px under the same names"""
    key = r["id"]
    s, t = os.path.join(ORBX, key), os.path.join(KIT, "gsg", key)
    if not os.path.isfile(os.path.join(s, "project.ocs")):
        return flag("%s: not unpacked" % key)
    os.makedirs(os.path.join(t, "assets"), exist_ok=True)
    shutil.copyfile(os.path.join(s, "project.ocs"), os.path.join(t, "project.ocs"))
    pics = {}
    for f in sorted(os.listdir(os.path.join(s, "assets"))) if os.path.isdir(os.path.join(s, "assets")) else ():
        im = file_image(os.path.join(s, "assets", f))
        was = list(im.size)
        if max(was) > TOP:
            im.scale(max(1, was[0] * TOP // max(was)), max(1, was[1] * TOP // max(was)))
        im.filepath_raw = os.path.join(t, "assets", f)
        im.save()
        pics[f] = was
        bpy.data.images.remove(im)
    K[key] = dict(kind="gsg", folder="gsg/" + key, pictures=pics)
    print("%s: %s" % (key, list(pics)), flush=True)


for r in csv.DictReader(open(TABLE, encoding="utf-8-sig")):
    if r["id"] in K or r["id"].startswith("hg_"):
        continue
    try:
        (orbx if r["id"].startswith("gsg_") else scan if r["id"].startswith(("pbr_", "rd_")) else model)(r)
    except Exception as e:
        flag("%s: %s" % (r["id"], e))
    json.dump(K, open(JS, "w", encoding="utf-8"), indent=0)
size = sum(os.path.getsize(os.path.join(a, f)) for a, _, c in os.walk(KIT) for f in c)
print("done: %d entries, %.0f MB, %d flags" % (len(K), size / 1e6, len(FLAGS)))
for x in FLAGS:
    print("  " + x)
