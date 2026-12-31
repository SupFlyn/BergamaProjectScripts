# -*- coding: utf-8 -*-
"""Bergama: rushes, sedge, wall fern, moss, dead wood and stones of the packs Graswald and Moss Biome, with Octane materials built from their own pictures.  v1, 31 Dec 2026.  New file, no run of its own.
Use     N = New(BL["tree"], BL["pic"], log);  N.mesh(key) = model in metres, foot at z = 0;  N.stone(...), N.wood(...), N.moss(...), N.fern(...) = finished objects
        rushes and sedge are instanced: BL["PUT"][mesh name] gets the places, green() of the river scripts spreads them
Reads   the packs in Downloads/Render Library (nothing is written there); small copies of the pictures go to Assets/cached/render_library/new_plants
Rules   moss only on stones of 60 cm or more, up to 16 cm above the water, less on the sunny side (Aras 28 Dec: "dry areas cant be covered with moss")
        the wood of the pack is birch: its pictures are drawn to a dark brown grey, pale lichen and white bark are pressed down (Bergama has no birch)
Ours    all sizes, places and tones are our choice.  The plants are species of the packs, chosen for their looks; which species belong at the Selinus is not checked here"""
import bpy, glob, math, os, random
import numpy as np
from mathutils import Matrix, Vector

LIB = os.path.join(os.path.expanduser("~"), "Downloads", "Render Library")
GW = os.path.join(LIB, "Graswald")
MB = (glob.glob(os.path.join(LIB, "*Moss Biome*", "Moss_Biome_Ground_BLENDER")) + [""])[0]
KEEP = os.path.join(os.path.expanduser("~"), "Downloads", "Bergama", "Assets", "cached", "render_library", "new_plants")
PX = 2048
# key -> (FBX of Graswald, end of the object name, material)
PLANTS = {"rush_a": ("JuncusConglomeratus_pn22p_Big_lod1_OL", ".003", "rush"), "rush_b": ("JuncusConglomeratus_pn22p_Big_lod1_OL", "", "rush"),
          "sedge_a": ("CarexSylvatica_rno8h_Big_lod1_OL", "_0", "sedge"), "sedge_b": ("CarexSylvatica_rno8h_Big_lod1_OL", "_3", "sedge"),
          "fern_a": ("AspleniumTrichomanis_8yn5u_Big_lod1_OL", ".005", "fern"), "fern_b": ("AspleniumTrichomanis_8yn5u_Big_lod1_OL", ".006", "fern")}
STONES = {"A": "Stone_A", "B": "Stone_B", "C": "Stone_C", "D": "Stone_D", "E": "Stone_E", "BIG": "Stone_Big_A"}
WOOD = {"trunk": "Wood_Birch_Dead_TrunkBranched_C", "trunk_b": "Wood_Birch_Dead_TrunkBranched_D", "branch": "Wood_Birch_Dead_Branch_A_A", "branch_b": "Wood_Birch_Dead_Branch_B_A"}
MOSS = ["Moss_LP_E_B", "Moss_LP_C_A", "Moss_LP_E_A", "Moss_LP_B_A"]      # the ones without modifiers
_g = lambda n: {k: os.path.join(GW, "%s_%s_2048ppm.png" % (n, w)) for k, w in (("col", "Albedo_8bit"), ("rough", "Roughness_8bit"), ("nor", "NormalOpenGL_8bit"), ("hole", "Opacity_8bit"), ("through", "Translucency_8bit"))}
_m = lambda *p: os.path.join(MB, "textures", *p)
MATS = {"rush": _g("JuncusConglomeratus_pn22p"), "sedge": _g("CarexSylvatica_rno8h"), "fern": _g("AspleniumTrichomanis_8yn5u"),
        "moss": {"col": _m("Moss_LP", "2k", "Moss_LP_Basecolor.jpg"), "rough": _m("Moss_LP", "2k", "Moss_LP_Roughness.jpg"), "nor": _m("Moss_LP", "2k", "Moss_LP_NormalGL.jpg"), "hole": _m("Moss_LP", "2k", "Moss_LP_Mask.jpg")},
        "stone": {"col": _m("Stones", "4k", "Stones_Granite_BaseColor.jpg"), "rough": _m("Stones", "4k", "Stones_Granite_Roughness.jpg"), "nor": _m("Stones", "4k", "Stones_Granite_NormalGL.jpg")},
        "wood": {"col": _m("Wood", "4k", "Wood_Birch_Trunk_A_BaseColor.jpg"), "rough": _m("Wood", "4k", "Wood_Birch_Trunk_A_Roughness.jpg"), "nor": _m("Wood", "4k", "Wood_Birch_Trunk_A_NormalGL.jpg")}}
# mean colour the picture is drawn to, share of the way, how hard bright spots are pressed down (0 = not), share of the colour that is kept (1 = all)
TONE = {"rush": ("66703C", .70, 0.0), "stone": ("5C564A", .90, 1.0), "wood": ("574E43", .95, 4.0, .35), "moss": ("4F5A2B", .55, 0.0)}      # moss as dark as in the library stones, stones like the river bed; the rush models are 7 to 26 % green, so their picture is drawn towards green


def lin(c):
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def arrays(me):
    """points, triangles, uv of every triangle corner"""
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    v, t, l, uv = np.empty(len(me.vertices) * 3, np.float32), np.empty(n * 3, np.int32), np.empty(n * 3, np.int32), np.empty(len(me.loops) * 2, np.float32)
    me.vertices.foreach_get("co", v); me.loop_triangles.foreach_get("vertices", t); me.loop_triangles.foreach_get("loops", l); me.uv_layers[0].data.foreach_get("uv", uv)
    return v.reshape(-1, 3), t.reshape(-1, 3), uv.reshape(-1, 2)[l]


def build(name, v, t, uv, mats, index=None):
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(v)); me.vertices.foreach_set("co", np.asarray(v, np.float32).ravel())
    me.loops.add(len(t) * 3); me.loops.foreach_set("vertex_index", np.asarray(t, np.int32).ravel())
    me.polygons.add(len(t)); me.polygons.foreach_set("loop_start", np.arange(0, 3 * len(t), 3, dtype=np.int32))
    me.uv_layers.new(name="UV").data.foreach_set("uv", np.asarray(uv, np.float32).ravel())
    for m in mats:
        me.materials.append(m)
    if index is not None:
        me.polygons.foreach_set("material_index", np.asarray(index, np.int32))
    me.update(calc_edges=True)
    me.polygons.foreach_set("use_smooth", np.ones(len(t), bool))
    return me


class New:
    def __init__(self, tree, pic, log, sun=209.0, seed=31):
        self.tree, self.pic, self.log, self.r = tree, pic, log, random.Random(seed)
        self.sun = np.array([math.sin(math.radians(sun)), math.cos(math.radians(sun))])      # direction towards the sun, seen from above
        self.meshes, self.mats, self.raw, self.count = {}, {}, {}, {}
        os.makedirs(KEEP, exist_ok=True)

    # ---- pictures and materials
    def small(self, path, role, tone=None):
        """copy of at most 2048 px, colour pictures drawn to their tone"""
        if not os.path.isfile(path):
            self.log("FLAG new plants: picture not found: " + path); return None
        p = os.path.join(KEEP, os.path.splitext(os.path.basename(path))[0] + ("_%s_%d_%d" % (tone[0], tone[1] * 100, tone[2] * 10) + ("_c%d" % (100 * tone[3]) if len(tone) > 3 else "") if tone else "") + ".png")
        if os.path.isfile(p):
            return p
        i = bpy.data.images.load(path); i.colorspace_settings.name = "Non-Color"
        if max(i.size) > PX:
            i.scale(PX * i.size[0] // max(i.size), PX * i.size[1] // max(i.size))
        w, h = i.size
        a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); a = a.reshape(h, w, 4)
        if tone:
            c = lin(a[..., :3]); y = c.mean(-1)
            if len(tone) > 3:                                # the birch wood is red in places
                c = y[..., None] + tone[3] * (c - y[..., None])
            on = (np.abs(a[..., :3] - 188 / 255).max(-1) > .02) & (a[..., :3].max(-1) > .03)      # the empty ground of the picture does not count
            c = c / (1 + tone[2] * np.maximum(y - np.median(y[on]), 0) / max(float(np.median(y[on])), .01))[..., None]
            goal = lin(np.array([int(tone[0][k:k + 2], 16) / 255 for k in (0, 2, 4)]))
            c = np.clip(c * np.clip(goal / np.maximum(c[on].mean(0), .003), .2, 5) ** tone[1], 0, 1)
            a[..., :3] = np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
        a[..., 3] = 1
        o = bpy.data.images.new("small", w, h, alpha=False, is_data=True)
        o.pixels.foreach_set(a.ravel()); o.filepath_raw, o.file_format = p, "PNG"; o.save()
        bpy.data.images.remove(o); bpy.data.images.remove(i)
        return p

    def material(self, name, wet=False):
        if (name, wet) in self.mats:
            return self.mats[name, wet]
        m, nt, u = self.tree("new_" + name + ("_wet" if wet else ""))
        P = {k: self.small(p, k, TONE.get(name) if k == "col" else None) for k, p in MATS[name].items()}
        out = lambda k, data, grey=False: self.pic(nt, P[k], data, grey).outputs["Texture out"]
        def times(sock, f):
            q = nt.nodes.new("OctaneMultiplyTexture"); nt.links.new(sock, q.inputs["Texture 1"]); q.inputs["Texture 2"].default_value = f
            return q.outputs["Texture out"]
        c = out("col", False)
        nt.links.new(times(c, .50) if wet else c, u.inputs["Albedo"])
        if wet:
            u.inputs["Roughness"].default_value, u.inputs["Specular"].default_value = .22, 1.0
        else:
            nt.links.new(out("rough", True, True), u.inputs["Roughness"]); u.inputs["Specular"].default_value = .35
        nt.links.new(out("nor", True), u.inputs["Normal"])
        if P.get("hole"):
            nt.links.new(out("hole", True, True), u.inputs["Opacity"])
            nt.links.new(times(out("through", False), .6) if P.get("through") else times(c, .4), u.inputs["Transmission"])
            u.inputs["Transmission type"].default_value = "Thin wall (diffuse)"
        self.mats[name, wet] = m
        return m

    # ---- models
    def load(self, names, src):
        """raw arrays of models, turned and scaled as their maker placed them, foot at z = 0"""
        if src == "MB":
            with bpy.data.libraries.load(os.path.join(MB, "Moss_Biome_Ground_AssetKit.blend"), link=False) as (a, b):
                b.objects = [n for n in names if n in a.objects]
            obs = [o for o in b.objects if o]
        else:
            old = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(GW, src + ".fbx"))
            obs = [o for o in bpy.data.objects if o not in old]
        bpy.context.view_layer.update()
        for o in obs:
            if o.type != "MESH":
                continue
            v, t, uv = arrays(o.data)
            R = np.array(o.matrix_basis.to_3x3() if src == "MB" and o.parent is None else o.matrix_world.to_3x3())
            v = v @ R.T
            v[:, :2] -= (v[:, :2].min(0) + v[:, :2].max(0)) / 2
            self.raw[o.name] = (v, t, uv)
        for o in obs:
            bpy.data.objects.remove(o)
        for n in names:
            if n not in self.raw:
                self.log("FLAG new plants: no model " + n)

    def mesh(self, key):
        """one plant for instancing"""
        if key not in self.meshes:
            f, end, mat = PLANTS[key]
            n = f + end if end[:1] in ("", ".") else f[:-3] + end
            if n not in self.raw:
                self.load([n], f)
            v, t, uv = self.raw[n]
            self.meshes[key] = build("new_" + key, v, t, uv, [self.material(mat)])
        return self.meshes[key]

    def put(self, name, me):
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
        return o

    def split(self, v, t, level, up):
        """0 = dry, 1 = wet: below the water and a ragged band above it"""
        c = v[t].mean(1)
        return (c[:, 2] < level + up * (1 + .8 * np.sin(9 * c[:, 0] + 5 * c[:, 1]) * np.sin(7 * c[:, 1] - 4 * c[:, 0] + 1))).astype(np.int32)

    def stone(self, key, x, y, long, top, level, ground, yaw, wet=None):
        """stone of the pack, `long` metres long, its top `top` metres above `level`, dark up to `wet` (else up to `level`) -> (points, triangles, length)"""
        n = STONES[key]
        if n not in self.raw:
            self.load(list(STONES.values()), "MB")
        v, t, uv = self.raw[n]
        s = long / float(np.ptp(v[:, :2], 0).max())
        w = v * s @ np.array(Matrix.Rotation(yaw, 3, "Z")).T
        w += (x, y, level + top - w[:, 2].max())
        if w[:, 2].min() > ground:
            self.log("FLAG stone %s at %.1f %.1f hangs %.2f m above the bed" % (key, x, y, w[:, 2].min() - ground))
        self.put("NEW_stone_%s_%.1f_%.1f" % (key, x, y), build("new_stone", w, t, uv, [self.material("stone"), self.material("stone", True)], self.split(w, t, level if wet is None else wet, .05)))
        self.count["stones"] = self.count.get("stones", 0) + 1
        return w, t, long

    def wood(self, key, root, tip, thick, level, roll=0.0):
        """dead trunk or branch from the point root to the point tip, `thick` = extra scale of the thickness"""
        n = WOOD[key]
        if n not in self.raw:
            self.load(list(WOOD.values()), "MB")
        v, t, uv = self.raw[n]
        a = int(np.ptp(v, 0).argmax())                      # the long axis of the model becomes x
        w = np.roll(v, -a, 1) if a else v.copy()
        w = w - (w.min(0) + w.max(0)) / 2
        L = (Vector(tip) - Vector(root)).length
        s = L / float(np.ptp(w[:, 0]))
        w = w * (s, s * thick, s * thick) @ np.array(Matrix.Rotation(roll, 3, "X")).T
        w = w @ np.array((Vector(tip) - Vector(root)).to_track_quat("X", "Z").to_matrix()).T + (np.array(root) + np.array(tip)) / 2
        self.put("NEW_wood_" + key, build("new_wood", w, t, uv, [self.material("wood"), self.material("wood", True)], self.split(w, t, level, .03)))
        self.log("dead wood %s: %.1f m long, scale %.2f, z %.2f to %.2f" % (key, L, s, w[:, 2].min(), w[:, 2].max()))
        self.count["dead wood"] = self.count.get("dead wood", 0) + 1

    def spots(self, w, t, lo, hi, n, up=(-.2, 1.1)):
        """n places on the skin between two heights, fewer on the side of the sun -> [(point, normal)]"""
        p = w[t]; N = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); A = np.linalg.norm(N, axis=1); N /= np.maximum(A, 1e-12)[:, None]
        z = p[..., 2].mean(1)
        k = A * ((z > lo) & (z < hi) & (N[:, 2] > up[0]) & (N[:, 2] < up[1])) * (1 - .75 * np.clip(N[:, :2] @ self.sun, 0, 1))
        if k.sum() <= 0:
            return []
        R = np.random.default_rng(self.r.randrange(1 << 30))
        i = R.choice(len(t), n, p=k / k.sum()); q = R.random((n, 2)); f = q.sum(1) > 1; q[f] = 1 - q[f]
        return [(a, b) for a, b in zip(p[i, 0] + q[:, :1] * (p[i, 1] - p[i, 0]) + q[:, 1:] * (p[i, 2] - p[i, 0]), N[i])]

    def grow(self, name, models, mat, S, size, lean):
        """many small plants on the skin of a stone as one mesh"""
        V, T, U, n = [], [], [], 0
        for p, q in S:
            v, t, uv = models[self.r.randrange(len(models))]
            d = (Vector(q) * lean + Vector((0, 0, 1 - lean))).normalized()
            M = np.array((d.to_track_quat("Z", "Y").to_matrix() @ Matrix.Rotation(self.r.uniform(0, 6.283), 3, "Z")) * self.r.uniform(*size))
            V.append(v @ M.T + p - .004 * np.array(q)); T.append(t + n); U.append(uv); n += len(v)
        if V:
            self.put(name, build(name, np.concatenate(V), np.concatenate(T), np.concatenate(U), [self.material(mat)]))

    def moss(self, stone, level, per_m2=300, high=.16):
        w, t, long = stone
        if long < .6:
            return
        if MOSS[0] not in self.raw:
            self.load(MOSS, "MB")
        p = w[t]; z = p[..., 2].mean(1); a = .5 * np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1)[(z > level) & (z < level + high)].sum()
        S = self.spots(w, t, level + .005, level + high, max(8, int(a * per_m2)))
        S = [q for q in S if self.r.random() < 1.15 - .9 * (q[0][2] - level) / high]      # thins out upwards
        self.grow("NEW_moss", [self.raw[n] for n in MOSS if n in self.raw], "moss", S, (.45, .95), .75)
        self.count["moss tufts"] = self.count.get("moss tufts", 0) + len(S)

    def fern(self, stone, level, n=3):
        w, t, _l = stone
        for k in ("fern_a", "fern_b"):
            self.mesh(k)
        S = self.spots(w, t, level + .10, w[:, 2].max() - .02, n, (-.1, .75))
        self.grow("NEW_fern", [arrays(self.meshes[k]) for k in ("fern_a", "fern_b")], "fern", S, (.9, 1.3), .6)
        self.count["wall ferns"] = self.count.get("wall ferns", 0) + len(S)
