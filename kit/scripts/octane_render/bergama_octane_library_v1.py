# -*- coding: utf-8 -*-
"""Bergama: models of the render library with Octane materials.  v1, 28 Dec 2026.  Used by bergama_octane_blocks_v5.py, no run of its own.
Lib(folder, tree, pic, plain, log): .load(key) = mesh in metres with its materials;  .stones(...) = scanned rocks in the places of our own stones, moss only at the water line of the big ones"""
import bpy, json, math, os, random
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
import bergama_library_table_v1 as T
import bergama_orbx_v1 as OX

# width of one picture repeat in metres = threads counted in the picture (Fourier, 28 Dec) / threads per cm; the threads per cm are usual values for such cloth, our choice, not from the maker
WEAVE = {"gsg_LinenFabric_Sage_Washed_Linen_Fabric": 664 / 1900, "gsg_LinenFabric_Indigo_Washed_Linen_Fabric": 664 / 1900, "gsg_LinenFabric_Red_Washed_Linen_Fabric": 664 / 1900, "gsg_LinenFabric_White_Washed_Linen_Fabric": 664 / 1900, "gsg_DenimFabric_Black_Denim_Fabric": 576 / 2600, "gsg_DenimFabric_Dark_Indigo_Denim_Fabric": 620 / 2600,
         "gsg_DenimFabric_Khaki_Denim_Fabric": 972 / 2800, "gsg_CottonFabric_Navy_Blue_Jersey_Knit_Cotton_Fabric": 848 / 1500}

BIG = 0.6                                                   # metres: stones this long or longer get moss where they stand in the water
MOSS_FULL, MOSS_END = 0.25, 0.70                            # share of the height at which the moss is full and gone
WET = 0.30                                                  # metres above the water that stay wet by waves and splash (our choice).  Aras 28 Dec: "dry areas cant be covered with moss"


WHITE = {"gsg_LinenFabric_White_Washed_Linen_Fabric": (1.55, 1.50, 1.36)}      # drawn to a warm white: as made (48 % reflection) the shirts looked grey beige in the room (28 Dec); brightest threads stay below 1
BUTTON = .45                                                # buttons on that white, so that they can be seen
APRON = (.50, .50, .48)                                     # black denim of the apron: as made it was grey beside the plain apron before


class Lib:
    def __init__(self, folder, tree, pic, plain, log):
        self.dir, self.tree, self.pic, self.plain, self.log = folder, tree, pic, plain, log
        self.kit, self.mats, self.meshes = json.load(open(os.path.join(folder, "kit.json"), encoding="utf-8")), {}, {}

    def toned(self, path, hexa, amt, mask=None):
        """copy of a colour picture drawn towards a mean colour (as a gain per channel, the grain stays); mask: only the leaf counts for the mean"""
        p = os.path.join(self.dir, "tex", "toned_%s_%s_%d.jpg" % (os.path.splitext(os.path.basename(path))[0], hexa, round(amt * 100)))
        if os.path.isfile(p):
            return p
        def px(f):
            i = bpy.data.images.load(f)
            a = np.empty(i.size[0] * i.size[1] * 4, np.float32); i.pixels.foreach_get(a)
            q = tuple(i.size); bpy.data.images.remove(i)
            return a.reshape(q[1], q[0], 4)[..., :3], q
        lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
        c, (w, h) = px(path)
        c = lin(c)
        on = np.ones((h, w), bool)
        if mask:
            m, (mw, mh) = px(mask)
            on = m[np.arange(h) * mh // h][:, np.arange(w) * mw // w, 0] > .5
            on = on if on.any() else np.ones((h, w), bool)
        goal = lin(np.array([int(hexa[i:i + 2], 16) / 255 for i in (0, 2, 4)]))
        c = np.clip(c * np.clip(goal / np.maximum(c[on].mean(0), .003), .25, 4) ** amt, 0, 1)
        c = np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
        i = bpy.data.images.new("toned", w, h, alpha=False)
        i.pixels.foreach_set(np.concatenate([c, np.ones((h, w, 1))], -1).astype(np.float32).ravel())
        i.filepath_raw, i.file_format = p, "JPEG"
        i.save(quality=92); bpy.data.images.remove(i)
        return p

    def slim(self, path):
        """BGA_LEAN=1 (whole rooms): pictures of the detailed people at 2k for the head and 1k for the rest; a head is about 100 pixels high there, the card has 8 GB"""
        n = os.path.basename(path)
        if os.environ.get("BGA_LEAN") != "1" or not (n.startswith("job_caf") and "_d" in n or n.startswith("hg_nor_") and "_q" in n):
            return path
        px = 2048 if "body_6_d" in n and not n.endswith(("_r.jpg", "_s.jpg")) or "_q2_" in n else 1024
        p = os.path.join(self.dir, "small", "lean_%d_%s" % (px, n))
        if os.path.isfile(p) and os.path.getmtime(p) > os.path.getmtime(path):
            return p
        i = bpy.data.images.load(path)
        if max(i.size) > px:
            i.colorspace_settings.name = "Non-Color"        # the numbers of the file stay as they are
            i.scale(px, px); os.makedirs(os.path.dirname(p), exist_ok=True)
            i.filepath_raw, i.file_format = p, "JPEG"
            i.save(quality=92); path = p
        bpy.data.images.remove(i)
        return path

    def slim_all(self, nt, tag):
        """BGA_LEAN=1: every picture of a finished material at 1k (clothes of the people, surfaces outside the windows)"""
        for n in nt.nodes if os.environ.get("BGA_LEAN") == "1" else ():
            i = getattr(n, "image", None)
            if i is None or max(i.size) <= 1024 or not i.filepath:
                continue
            src = bpy.path.abspath(i.filepath)
            p = os.path.join(self.dir, "small", "lean_1024_%s_%s" % (tag, os.path.basename(src)))
            if not os.path.isfile(p) or os.path.getmtime(p) < os.path.getmtime(src):
                os.makedirs(os.path.dirname(p), exist_ok=True)
                c = i.copy(); c.scale(1024, 1024 * i.size[1] // i.size[0])
                c.filepath_raw, c.file_format = p, "JPEG" if p.lower().endswith((".jpg", ".jpeg")) else "OPEN_EXR" if p.lower().endswith(".exr") else "PNG"
                c.save(); bpy.data.images.remove(c)
            q = bpy.data.images.load(p, check_existing=True)
            q.colorspace_settings.name = i.colorspace_settings.name
            n.image = q

    def cloth(self, name, M):
        """complete .orbx fabric on the second UV set, nothing of it changed; the garment's own folds and seams are added to its relief, buttons keep a colour of their own"""
        d = os.path.join(self.dir, "gsg", M["fabric"])
        if not os.path.isdir(d):
            self.log("FLAG library: no fabric " + M["fabric"])
            return None
        m = OX.orbx_load(d, 1, 2, lift=0.0, log=self.log).copy()
        m.name = "lib_" + name
        nt = m.node_tree
        self.slim_all(nt, M["fabric"])
        u = next((n for n in nt.nodes if "Normal" in n.inputs and ("Base color" in n.inputs or "Albedo" in n.inputs)), None)
        if u is None:
            self.log("FLAG library: no surface node in " + M["fabric"])
            return m
        new, link, f = nt.nodes.new, nt.links.new, lambda q: self.slim(os.path.join(self.dir, M[q]))
        if M.get("nor") and u.inputs["Normal"].is_linked:   # sum of both slopes: folds + weave - flat
            a, b, c = new("OctaneAddTexture"), new("OctaneSubtractTexture"), new("OctaneRGBColor")
            c.a_value = (.5, .5, 1.0)
            link(u.inputs["Normal"].links[0].from_socket, a.inputs["Texture 1"]); link(self.pic(nt, f("nor"), True).outputs["Texture out"], a.inputs["Texture 2"])
            link(a.outputs["Texture out"], b.inputs["Texture 1"]); link(c.outputs[0], b.inputs["Texture 2"]); link(b.outputs["Texture out"], u.inputs["Normal"])
        s = u.inputs["Base color" if "Base color" in u.inputs else "Albedo"]
        tint = APRON if "apron" in name else WHITE.get(M["fabric"])
        if tint and s.is_linked:
            a, c = new("OctaneMultiplyTexture"), new("OctaneRGBColor")
            c.a_value = tint
            link(s.links[0].from_socket, a.inputs["Texture 1"]); link(c.outputs[0], a.inputs["Texture 2"]); link(a.outputs["Texture out"], s)
        if M.get("button") and s.is_linked:
            a, b, c, d = new("OctaneMultiplyTexture"), new("OctaneAddTexture"), new("OctaneMultiplyTexture"), new("OctaneRGBColor")
            d.a_value = (BUTTON,) * 3 if M["fabric"] in WHITE else (1, 1, 1)
            link(s.links[0].from_socket, a.inputs["Texture 1"]); link(self.pic(nt, f("no_button"), True, True).outputs["Texture out"], a.inputs["Texture 2"])
            link(a.outputs["Texture out"], b.inputs["Texture 1"]); link(self.pic(nt, f("button"), False).outputs["Texture out"], c.inputs["Texture 1"]); link(d.outputs[0], c.inputs["Texture 2"]); link(c.outputs["Texture out"], b.inputs["Texture 2"]); link(b.outputs["Texture out"], s)
        return m

    def weave(self, me, rows):
        """second UV set from metres to repeats of the fabric on each part"""
        w = me.uv_layers.get("Weave")
        T_ = np.array([WEAVE.get(M.get("fabric"), 1.0) for _, M in rows])
        if w is None or (T_ == 1).all():
            return
        n, k = len(me.loops), len(me.polygons)
        uv, i, t = np.empty(n * 2, np.float32), np.empty(k, np.int32), np.empty(k, np.int32)
        w.data.foreach_get("uv", uv); me.polygons.foreach_get("material_index", i); me.polygons.foreach_get("loop_total", t)
        w.data.foreach_set("uv", (uv.reshape(-1, 2) / np.repeat(T_[i], t)[:, None]).astype(np.float32).ravel())

    def material(self, name, M, moss=False):
        key = (name, moss)
        if key in self.mats:
            return self.mats[key]
        if M.get("fabric"):
            m = self.cloth(name, M)
            if m:
                self.mats[key] = m
                return m
        f = lambda q: self.slim(os.path.join(self.dir, M[q]))
        stone = name.startswith(("btq_Rock", "rd_ROCK"))                 # the alpha of a scanned rock is its roughness, not a hole
        if M.get("clear") and M.get("color") and not M.get("col") and M["rough"] < .1:      # CGAxis models come in as "clear" throughout, bark and pots too: only smooth ones without a picture are glass
            m, nt, u = self.tree("lib_" + name)
            old = u.outputs[0].links[0].to_socket
            s = nt.nodes.new("OctaneSpecularMaterial")
            s.inputs["Index of refraction"].default_value, s.inputs["Roughness"].default_value, s.inputs["Fake shadows"].default_value = 1.5, M["rough"], True
            s.inputs["Transmission"].default_value, s.inputs["Thin wall"].default_value = tuple(M["color"]), True
            nt.links.new(s.outputs[0], old); nt.nodes.remove(u)
        elif not M.get("col"):
            m = self.plain("lib_" + name, M.get("color") or (.5, .5, .5), min(M["rough"], .9), M["metal"])
        else:
            m, nt, u = self.tree("lib_" + name + ("_moss" if moss else ""))
            new, link = nt.nodes.new, nt.links.new
            hexa, amt = next((T.TONE[k] for k in sorted(T.TONE, key=len, reverse=True) if name.startswith(k)), (None, 0))
            if name.startswith("cgx_") and not M.get("alpha") or any(q in name.split("|")[-1] for q in ("Flower", "Bark", "bark", "Branch", "Trunk")):      # bark and flower heads keep their colour
                hexa = None
            c = self.pic(nt, self.toned(f("col"), hexa, amt, f("alpha") if M.get("alpha") and not stone else None) if hexa else f("col"), False).outputs["Texture out"]
            if moss:                                        # stone x (1 - share) + moss x share; the share lies in the second UV set, the moss picture in the third
                parts = []
                for path, uv, base in ((self.share(True), 2, c), (self.share(False), 2, None)):
                    n, p, k = self.pic(nt, path, True), new("OctaneMeshUVProjection"), new("OctaneMultiplyTexture")
                    p.inputs["UV set"].default_value = uv
                    link(p.outputs[0], n.inputs["Projection"])
                    if base is None:
                        g, r = self.pic(nt, T.pictures(self.dir, self.kit, T.BOULDER[0])["col"] or self.toned(os.path.join(self.dir, "tex", "bq_Moss_Diffuse.jpg"), *T.MOSS), False), new("OctaneMeshUVProjection")
                        r.inputs["UV set"].default_value = 3
                        link(r.outputs[0], g.inputs["Projection"]); base = g.outputs["Texture out"]
                    link(base, k.inputs["Texture 1"]); link(n.outputs["Texture out"], k.inputs["Texture 2"]); parts.append(k)
                a = new("OctaneAddTexture")
                link(parts[0].outputs["Texture out"], a.inputs["Texture 1"]); link(parts[1].outputs["Texture out"], a.inputs["Texture 2"])
                c = a.outputs["Texture out"]
            link(c, u.inputs["Albedo"])
            u.inputs["Roughness"].default_value = .85 if stone else min(max(M["rough"], .3), .9)
            u.inputs["Specular"].default_value = .35 if stone or M["rough"] > .7 else 1.0
            if M.get("skin"):                               # people close to the camera: own roughness picture, light goes some millimetres into the skin (BGA_SSS = share, 0 = off)
                u.inputs["Specular"].default_value, u.inputs["Dielectric IOR"].default_value = .7, 1.42
                if M.get("rough_map"):
                    link(self.pic(nt, f("rough_map"), True, True).outputs["Texture out"], u.inputs["Roughness"])
                if M.get("spec_map"):
                    link(self.pic(nt, f("spec_map"), True, True).outputs["Texture out"], u.inputs["Specular"])
                deep = float(os.environ.get("BGA_SSS", ".35"))
                if deep > 0:
                    w, g = new("OctaneRandomWalk"), new("OctaneRGBColor")
                    g.a_value = (deep, deep, deep)
                    link(c, w.inputs["Albedo"]); link(g.outputs[0], u.inputs["Transmission"]); link(w.outputs[0], u.inputs["Medium"])
                    w.inputs["Radius"].default_value, w.inputs["Density"].default_value = (1.0, .37, .22), 300.0      # red light about 3 mm deep, blue under 1 mm (our choice, not measured)
                    u.inputs["Transmission type"].default_value = "Diffuse"
            hair = name.startswith("job_") and M.get("alpha")      # hair, brows, lashes of the job people: a soft shine, no leaf
            if hair:
                fine = any(q in name for q in ("brow", "lash", "beard"))
                u.inputs["Roughness"].default_value, u.inputs["Specular"].default_value = (.6, .25) if fine else (.55, .35)      # smoother gave a white spot on the crown
            if M.get("strand"):                             # modelled hairs: shine along the hair, a little light through
                u.inputs["Roughness"].default_value, u.inputs["Specular"].default_value = .35, .6
                k = new("OctaneMultiplyTexture")
                link(c, k.inputs["Texture 1"]); k.inputs["Texture 2"].default_value = .3
                link(k.outputs["Texture out"], u.inputs["Transmission"])
                u.inputs["Transmission type"].default_value = "Thin wall (diffuse)"
            if M.get("eye"):
                u.inputs["Coating"].default_value, u.inputs["Coating roughness"].default_value, u.inputs["Specular"].default_value = ((.45,) * 3 if M.get("eye") and "_d.jpg" in str(M.get("col")) else (1.0, 1.0, 1.0)), .03, .2      # full shine laid grey over a brown iris
            if M.get("nor"):
                link(self.pic(nt, f("nor"), True).outputs["Texture out"], u.inputs["Normal"])
            elif M.get("bump") and not M.get("alpha"):
                link(self.pic(nt, f("bump"), True, True).outputs["Texture out"], u.inputs["Bump"])
                u.inputs["Bump height"].default_value = .004
            if M.get("alpha") and not stone:
                link(self.pic(nt, f("alpha"), True, True).outputs["Texture out"], u.inputs["Opacity"])
            if (M.get("alpha") or "|bq_Grass" in name) and not stone and not hair and not name.startswith("hg_"):      # the grass blades are modelled, without a mask, but thin all the same
                k = new("OctaneMultiplyTexture")            # light through the leaf
                link(c, k.inputs["Texture 1"]); k.inputs["Texture 2"].default_value = .5
                link(k.outputs["Texture out"], u.inputs["Transmission"])
                u.inputs["Transmission type"].default_value = "Thin wall (diffuse)"
        self.mats[key] = m
        return m

    def load(self, key):
        """mesh of a model; None with a FLAG line when the kit lacks it"""
        k = T.full(self.kit, key)
        if k is None:
            self.log("FLAG library: no model " + key)
            return None
        if k not in self.meshes:
            with bpy.data.libraries.load(os.path.join(self.dir, self.kit[k]["file"])) as (a, b):
                b.objects = a.objects
            me = b.objects[0].data
            rows = list(self.kit[k]["materials"].items())    # same order as the slots
            if len(rows) != len(me.materials):
                self.log("FLAG library: %s has %d slots, the table %d" % (k, len(me.materials), len(rows)))
            for i, (n, M) in enumerate(rows[:len(me.materials)]):
                me.materials[i] = self.material(n, M)
            self.weave(me, rows)
            for o in b.objects:
                bpy.data.objects.remove(o)
            me.name = "lib_" + k
            self.meshes[k] = me
        return self.meshes[k]

    def share(self, stone):
        """picture of the share of stone or moss over the height (v) and around the rock (u), with an uneven edge"""
        p = os.path.join(self.dir, "tex", "share_%s.png" % ("stone" if stone else "moss"))
        n, h = 1024, 512
        t, r = np.arange(n) / n * 2 * np.pi, np.random.RandomState(4)
        v, edge = (np.arange(h)[:, None] + .5) / h, np.zeros((h, n))
        for f in range(1, 40):                              # closes round the rock
            edge += np.sin(f * t + r.rand() * 6.28 + 5 * np.sin(np.arange(h) / h * f * .8 + r.rand() * 6.28)[:, None]) / f ** .7
        edge *= .11 / edge.std()
        q = np.clip((MOSS_END - v - edge) / (MOSS_END - MOSS_FULL) + .15, 0, 1)
        q = q * q * (3 - 2 * q) * np.clip((1 - v) / .2, 0, 1)      # nothing at the dry top, also where the edge runs high
        q = 1 - q if stone else q
        i = bpy.data.images.new("share", n, h, alpha=False, is_data=True)
        i.pixels.foreach_set(np.repeat(q[..., None], 4, 2).astype(np.float32).ravel())
        i.filepath_raw, i.file_format = p, "PNG"
        i.save(); bpy.data.images.remove(i)
        return p

    def stones(self, obs, land, half, put, col, water=None):
        """obs: meshes with many loose stones of ours (removed at the end); land: ground meshes; put(mesh, matrix) places a stone, big ones become objects of their own in col"""
        rnd = random.Random(11)
        A = [(me, *box(me)) for me in (self.load(k) for k in T.STONES) if me]
        P = [(me, *box(me)) for me in (self.load(k) for k in T.PEBBLES) if me]
        if not A or not P:
            return
        ground = [BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]) for o in land]
        def level(x, y):
            z = [q[0].z for q in (t.ray_cast(Vector((x, y, 100)), Vector((0, 0, -1))) for t in ground) if q[0] is not None]
            return max(z) if z else None
        n, big, moved = 0, 0, 0
        self.water = [BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]) for o in water or ()]
        for o in obs:
            co, tri = triangles(o.data)
            for q in pieces(co, tri):
                lo, hi = q.min(0), q.max(0)
                mid = (lo + hi) / 2
                w, V = np.linalg.eigh(np.cov((q[:, :2] - mid[:2]).T))
                yaw = math.atan2(V[1, 1], V[0, 1])          # long axis of our stone
                r = (q[:, :2] - mid[:2]) @ V
                L = float(np.ptp(r[:, 1]))
                me, a, b = rnd.choice(P if L < .16 else A)
                size = b - a
                s, turn = L / float(max(size[0], size[1])), 0.0 if size[0] >= size[1] else math.pi / 2
                R = Matrix.Rotation(yaw - turn + (math.pi if rnd.random() < .5 else 0), 4, "Z")
                c = R @ Vector(((a[0] + b[0]) / 2 * s, (a[1] + b[1]) / 2 * s, 0))
                M = Matrix.Translation((mid[0] - c.x, mid[1] - c.y, hi[2] - b[2] * s)) @ R @ Matrix.Diagonal((s, s, s, 1))      # top at the height of our stone
                e = np.array([M @ Vector((x, y, 0)) for x in (a[0], b[0]) for y in (a[1], b[1])])[:, :2]
                go = np.minimum(0, half - e.max(0)) + np.maximum(0, -half - e.min(0))      # stays inside the block
                if np.abs(go).max() > 0:
                    moved += 1
                    M = Matrix.Translation((go[0], go[1], 0)) @ M
                n += 1
                if L < BIG or not self.mossy(me, M, level, "boulder_%d" % (big + 1), col):
                    put(me, M)
                else:
                    big += 1
        for o in obs:
            bpy.data.objects.remove(o)
        self.log("stones: %d of the library in our places, %d of them stand in the water and have moss at the water line, %d pulled in at the outline" % (n, big, moved))

    def mossy(self, src, M, level, name, col):
        me = src.copy()
        me.transform(M)
        me.name = name
        co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
        ix = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", ix)
        lo, hi = co.min(0), co.max(0)
        wet = []                                            # water that lies above the ground under the stone, on a 9 x 9 grid
        for i in np.linspace(0, 1, 9):
            for j in np.linspace(0, 1, 9):
                x, y = float(lo[0] + (hi[0] - lo[0]) * i), float(lo[1] + (hi[1] - lo[1]) * j)
                w = [q[0].z for q in (t.ray_cast(Vector((x, y, 100)), Vector((0, 0, -1))) for t in self.water) if q[0] is not None]
                g = level(x, y)
                if w and (g is None or max(w) > g + .01):
                    wet.append(max(w))
        if not wet or max(wet) < lo[2] or max(wet) > hi[2]:
            bpy.data.meshes.remove(me)                      # dry stone, or all under water: no moss
            return False
        up = np.clip((co[:, 2] - max(wet)) / WET * MOSS_END, .002, .998)
        a = np.arctan2(co[:, 1] - (lo[1] + hi[1]) / 2, co[:, 0] - (lo[0] + hi[0]) / 2) / (2 * np.pi)
        u = a[ix].reshape(-1, 3)                            # all faces are triangles
        u = np.where(u.max(1, keepdims=True) - u < .5, u, u + 1).ravel()
        me.uv_layers.new(name="up").data.foreach_set("uv", np.stack([u, up[ix]], 1).astype(np.float32).ravel())
        nz = np.empty(len(me.polygons) * 3, np.float32); me.polygons.foreach_get("normal", nz)
        ax, c = np.repeat(np.abs(nz.reshape(-1, 3)).argmax(1), 3), co[ix] / T.BOULDER[1] + np.array([random.Random(name + q).random() for q in "xyz"], np.float32)      # the mossy rock at its real size, on every stone another part
        me.uv_layers.new(name="moss").data.foreach_set("uv", np.stack([np.where(ax == 0, c[:, 1], c[:, 0]), np.where(ax == 2, c[:, 1], c[:, 2])], 1).astype(np.float32).ravel())
        for i, (n, q) in enumerate(self.kit[src.name[4:]]["materials"].items()):
            me.materials[i] = self.material(n, q, True)
        col.objects.link(bpy.data.objects.new(name, me))
        return True


def box(me):
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    return co.min(0), co.max(0)


def triangles(me):
    me.calc_loop_triangles()
    co, t = np.empty(len(me.vertices) * 3, np.float32), np.empty(len(me.loop_triangles) * 3, np.int32)
    me.vertices.foreach_get("co", co); me.loop_triangles.foreach_get("vertices", t)
    return co.reshape(-1, 3), t.reshape(-1, 3)


def pieces(co, tri):
    """points of every loose stone"""
    _, i = np.unique(np.round(co / 2e-4).astype(np.int64), axis=0, return_inverse=True)
    t = i.ravel()[tri]
    L = np.arange(t.max() + 1)
    while True:
        m, N = L[t].min(1), L.copy()
        for k in range(3):
            np.minimum.at(N, t[:, k], m)
        N = N[N]
        if (N == L).all():
            break
        L = N
    g = np.repeat(L[t[:, 0]], 3)
    o = np.argsort(g, kind="stable")
    P = co[tri.ravel()[o]]
    return np.split(P, np.flatnonzero(np.diff(g[o])) + 1)
