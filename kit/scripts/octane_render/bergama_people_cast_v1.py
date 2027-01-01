# -*- coding: utf-8 -*-
"""Bergama: 24 dressed adults from Human Generator (HumGen3D) as models of the render library kit.  v1, 28 Dec 2026.  Grew out of bergama_people_probe_v1.py
make : blender -b --factory-startup --python bergama_people_cast_v1.py -- make <Human Generator content folder> <kit folder> <work folder> <part> <parts>      (parts can run side by side)
merge: blender -b --factory-startup --python bergama_people_cast_v1.py -- merge <content> <kit> <work>      kit.json + people_cast.json + contact sheet
Every person: one mesh, feet (or seat of a lawn sitter) at z 0, facing +y, one colour picture per part baked without light (clothes with their recolour, skin with its layers, hair colour x its own shading),
normal map at 1k, roughness one number, hair with alpha, eyes the inner ball only, no teeth.  Nothing is written before the clothes are on.  No network, no graphics card, Blender's own settings untouched."""
import json, math, os, re, sys, time, traceback
import bpy
import numpy as np
from mathutils import Matrix, Vector

MODE, CONTENT, KIT, WORK = sys.argv[sys.argv.index("--") + 1:][:4]
PART, PARTS = ([int(q) for q in sys.argv[-2:]] if MODE == "make" else (0, 1))
ONLY = [q for q in os.environ.get("BGA_CAST", "").split(",") if q]
THREADS = int(os.environ.get("BGA_THREADS", "5"))
os.makedirs(WORK, exist_ok=True)
T0 = time.time()
C = dict(greygreen="7C8872", slate="5C7A86", sand="CDBB9E", brick="96503F", offwhite="E6E1D6", char="45484B", denim="566F88", dark="2F3E50", olive="70754C", stone="A9A59C", brown="6B4B36", blush="C9A08E")      # calm tones
H = dict(black="211D1B", dark="3D2B20", chestnut="5C3B27", light="80603F", blond="B3935F", grey="9C9A96", white="C9C7C2")
# key: sex, preset, age, cm, body slider, hair, hair colour, outfit, outer / inner / lower colour, shoes, shoe colour, pose, role
CAST = {
    "hg_w01": ("female", "Clara", 28, 168, (), "Ponytail", "chestnut", "Presentation", "offwhite", "offwhite", "denim", "HG_Leather_Sneakers_Female", "offwhite", "HG_walking_3", "walk"),
    "hg_w02": ("female", "Aria", 24, 163, ("skinny", .2), "Medium Center Part", "dark", "Relaxed_Dresscode", "greygreen", "offwhite", "dark", "HG_Suede_Sneakers_Female", "sand", "HG_walking_2", "walk"),
    "hg_w03": ("female", "Debra", 61, 160, ("overweight", .25), "Bob Short", "grey", "Weekend_Warrior", "slate", "slate", "char", "HG_Suede_Dress_Shoe", "brown", "HG_Walking", "walk"),
    "hg_w04": ("female", "Lilly", 35, 166, (), "Bun", "black", "Dress", "olive", "olive", "olive", "HG_Suede_Dress_Shoe", "brown", "HG_walking_4", "walk"),
    "hg_w05": ("female", "Emma", 31, 171, (), "Ponytail Short", "blond", "Relaxed_Dresscode", "brick", "offwhite", "dark", "HG_Leather_Dress_Shoe", "brown", "HG_walking_5", "walk"),
    "hg_w06": ("female", "Rose", 42, 162, ("overweight", .2), "Bob Long", "dark", "Springtime", "brick", "brick", "char", "HG_Leather_Dress_Shoe", "brown", "HG_gesturing", "stand"),
    "hg_w07": ("female", "Mila", 27, 170, (), "Curly Afro", "black", "Smart_Casual", "sand", "sand", "dark", "HG_Leather_Sneakers_Female", "offwhite", "Standing F (Legs Cross 001)", "stand"),
    "hg_w08": ("female", "Jane", 38, 158, ("skinny", .2), "Bob Bangs", "black", "Relaxed_Weekday", "offwhite", "offwhite", "denim", "HG_Suede_Sneakers_Female", "greygreen", "HG_standing_talking_on_phone", "stand"),
    "hg_w09": ("female", "Anna", 45, 167, (), "Medium Side Part", "light", "Skinny_Look", "greygreen", "greygreen", "sand", "HG_Leather_Sneakers_Female", "offwhite", "HG_sitting_legs_together", "sit"),
    "hg_w10": ("female", "Johanna", 68, 157, ("overweight", .3), "Pixie", "white", "Summer_Lawyer", "blush", "blush", "char", "HG_Suede_Dress_Shoe", "brown", "HG_sitting_hands_together", "sit"),
    "hg_w11": ("female", "Tara", 30, 169, (), "Undercut", "chestnut", "Relaxed_Dresscode", "slate", "offwhite", "char", "HG_Suede_Sneakers_Female", "brown", "HG_sitting_legs_together_2", "sit"),
    "hg_w12": ("female", "Zoey", 23, 165, (), "Ponytail", "blond", "Tip Top", "slate", "slate", "denim", "HG_Suede_Sneakers_Female", "sand", "Sitting 006 (Indian F)", "lawn"),
    "hg_m01": ("male", "Theo", 36, 181, (), "Short Side Part", "dark", "On the road", "olive", "char", "stone", "HG_Suede_Sneakers_Male", "brown", "HG_walking_5", "walk"),
    "hg_m02": ("male", "George", 52, 176, ("overweight", .3), "Short Combed", "grey", "Smart_Casual", "slate", "slate", "sand", "HG_Suede_Dress_Shoe", "brown", "HG_walking_2", "walk"),
    "hg_m03": ("male", "Enzo", 25, 183, ("muscular", .2), "Short Curly Fade", "black", "Casual_Weekday", "offwhite", "offwhite", "dark", "HG_Leather_Sneakers_Male", "offwhite", "HG_walking_6", "walk"),
    "hg_m04": ("male", "Otto", 44, 186, (), "Slicked Back", "light", "Bomber look", "olive", "offwhite", "dark", "HG_Leather_Dress_Shoe", "brown", "HG_walking_3", "walk"),
    "hg_m05": ("male", "Cole", 39, 178, (), "Short Combed", "black", "Stylish_Casual", "slate", "offwhite", "char", "HG_Suede_Sneakers_Male", "sand", "HG_Standing_arm_out_direction", "stand"),
    "hg_m06": ("male", "Peter", 58, 174, ("overweight", .25), "Short Side Combed", "grey", "Relaxed_Dresscode", "greygreen", "offwhite", "char", "HG_Suede_Dress_Shoe", "brown", "HG_Standing_arms_out_front", "stand"),
    "hg_m07": ("male", "Hugo", 33, 188, ("muscular", .2), "Buzzcut Fade", "black", "Weekend_Warrior", "stone", "stone", "dark", "HG_Leather_Sneakers_Male", "offwhite", "HG_standing_looking_up", "stand"),
    "hg_m08": ("male", "Luke", 29, 179, (), "Combed Stylized", "chestnut", "Relaxed_Office", "greygreen", "greygreen", "sand", "HG_Suede_Sneakers_Male", "brown", "HG_sitting_explaining", "sit"),
    "hg_m09": ("male", "David", 70, 172, ("overweight", .15), "Thin Side Comb", "white", "Summer_Lawyer", "offwhite", "offwhite", "stone", "HG_Suede_Dress_Shoe", "brown", "HG_sitting_straight", "sit"),
    "hg_m10": ("male", "Ben", 34, 175, (), "Short Side Part", "black", "Skinny_Look", "dark", "dark", "stone", "HG_Leather_Sneakers_Male", "offwhite", "HG_sitting_straight_looking_at_phone", "sit"),
    "hg_m11": ("male", "Theodore", 47, 177, ("overweight", .2), "Short Curly Fade", "dark", "Relaxed_Dresscode", "char", "sand", "stone", "HG_Suede_Sneakers_Male", "brown", "HG_sitting_body_forward", "sit"),
    "hg_m12": ("male", "Jude", 22, 180, ("skinny", .15), "Pixie Messy", "light", "Relaxed Fit", "sand", "sand", "denim", "HG_Suede_Sneakers_Male", "slate", "HG_sitting_straight", "lawn"),
    # second set: riders, people at a railing or a table, more walkers
    "hg_w13": ("female", "Gwen", 34, 170, (), "Bob Short", "chestnut", "Smart_Casual", "brick", "brick", "sand", "HG_Leather_Sneakers_Female", "offwhite", "HG_walking_2", "walk"),
    "hg_w14": ("female", "Nora", 48, 165, ("overweight", .2), "Curls High Top Fade", "black", "Summer_Lawyer", "offwhite", "offwhite", "slate", "HG_Suede_Dress_Shoe", "brown", "HG_walking_5", "walk"),
    "hg_w15": ("female", "Macy", 26, 161, (), "Ponytail", "black", "Weekend_Warrior", "stone", "stone", "dark", "HG_Suede_Sneakers_Female", "offwhite", "HG_Walking", "walk"),
    "hg_w16": ("female", "Lizzy", 29, 172, (), "Bun", "blond", "Relaxed_Weekday", "slate", "slate", "sand", "HG_Leather_Sneakers_Female", "offwhite", "HG_Standing_looking_back", "lean"),
    "hg_w17": ("female", "Jessica", 55, 166, ("overweight", .2), "Pixie", "grey", "Skinny_Look", "olive", "olive", "char", "HG_Suede_Dress_Shoe", "brown", "HG_Standing_looking_at_watch", "lean"),
    "hg_w18": ("female", "Tina", 32, 169, (), "Ponytail Short", "black", "Skinny_Look", "sand", "sand", "denim", "HG_Leather_Sneakers_Female", "offwhite", "HG_sitting_straight", "cycle"),
    "hg_w19": ("female", "Luna", 37, 164, (), "Bob Bangs", "black", "Summer_Lawyer", "slate", "slate", "char", "HG_Suede_Dress_Shoe", "brown", "HG_sitting_legs_together", "sit", "table"),
    "hg_w20": ("female", "Abby", 25, 168, (), "Bun Bangs", "dark", "Smart_Casual", "offwhite", "offwhite", "greygreen", "HG_Leather_Sneakers_Female", "offwhite", "HG_sitting_straight", "sit", "table"),
    "hg_m13": ("male", "Remy", 41, 182, (), "Buzzcut Fade", "black", "Summer_Lawyer", "slate", "slate", "sand", "HG_Suede_Dress_Shoe", "brown", "HG_walking_4", "walk"),
    "hg_m14": ("male", "Terrence", 63, 171, ("overweight", .2), "Short Side Part", "grey", "Relaxed_Office", "stone", "stone", "dark", "HG_Leather_Sneakers_Male", "offwhite", "HG_Walking", "walk"),
    "hg_m15": ("male", "Nico", 31, 184, (), "Slicked Back", "dark", "Weekend_Warrior", "brick", "brick", "char", "HG_Suede_Sneakers_Male", "brown", "HG_standing_looking_up", "lean"),
    "hg_m16": ("male", "Owen", 27, 180, (), "Short Combed", "chestnut", "Casual_Weekday", "greygreen", "greygreen", "dark", "HG_Leather_Sneakers_Male", "offwhite", "HG_sitting_straight", "cycle"),
    "hg_m17": ("male", "John", 50, 177, ("overweight", .15), "Short Side Combed", "grey", "Smart_Casual", "dark", "dark", "stone", "HG_Suede_Sneakers_Male", "brown", "HG_sitting_straight", "cycle"),
    "hg_m18": ("male", "Kent", 38, 185, (), "Buzzcut Fade", "black", "Summer_Lawyer", "offwhite", "offwhite", "dark", "HG_Suede_Dress_Shoe", "brown", "HG_sitting_straight", "sit", "table"),
    "hg_m19": ("male", "Rory", 30, 178, (), "Combed Stylized", "light", "Skinny_Look", "greygreen", "greygreen", "denim", "HG_Suede_Sneakers_Male", "sand", "HG_sitting_legs_together", "sit", "table"),
    "hg_m20": ("male", "Julius", 57, 180, ("overweight", .2), "Slicked Back", "grey", "Relaxed_Office", "slate", "slate", "stone", "HG_Suede_Dress_Shoe", "brown", "HG_sitting_straight", "sit", "back"),
}
LIMIT = {"skin": 15000, "shoes": 6000, "hair": 16000, "eye": 1500, "top": 30000, "low": 14000, "bike": 150000}      # triangles; top = each garment of the upper body
SEAT, RAIL, TABLE = .46, 1.10, .75


def log(*a):
    print("BGC %5.0f s" % (time.time() - T0), *a, flush=True)


def lin(hexa):
    c = np.array([int(hexa[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def pick(options, name):
    for o in options:
        if os.path.splitext(os.path.basename(o))[0].lower() == name.lower():
            return o
    raise RuntimeError("no '%s' among %d options" % (name, len(options)))


def tris(me):
    me.calc_loop_triangles()
    return len(me.loop_triangles)


def tint(o, colour):
    """the clothes' own recolour value"""
    for m in o.data.materials:
        for n in m.node_tree.nodes if m and m.node_tree else ():
            if n.bl_idname == "ShaderNodeGroup":
                s = next((s for s in n.inputs if s.name.startswith("Main Color")), None)
                if s:
                    s.default_value = (*lin(C[colour]), 1)
                    return
    log("FLAG no colour value on", o.name)


def frozen(o, name):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    me.transform(o.matrix_world)
    new = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(new)
    for i, m in enumerate(me.materials):
        if m:
            me.materials[i] = m.copy()
    return new


def spikes(o, only=None):
    """a point of the cloth pulled out to a needle goes back between its neighbours"""
    me, n = o.data, 0
    nb = [[] for _ in me.vertices]
    ok = {v for q in me.polygons if only is None or q.material_index in only for v in q.vertices}
    for e in me.edges:
        a, b = e.vertices
        nb[a].append(b); nb[b].append(a)
    for _ in range(5):
        P = [v.co.copy() for v in me.vertices]
        hit = {}
        for i in ok:
            if len(nb[i]) > 2:
                D = [P[j] - P[i] for j in nb[i]]
                if min(d.length for d in D) > .006 and (sum((d.normalized() for d in D), Vector()) / len(D)).length > .8:
                    hit[i] = sum((P[j] for j in nb[i]), Vector()) / len(D)
        for i, p in hit.items():
            me.vertices[i].co = p
        n += len(hit)
        if not hit:
            break
    me.update()
    return n


def thin(o, most):
    n = tris(o.data)
    if n <= most:
        return n
    q = o.modifiers.new("d", "DECIMATE")
    q.ratio = most / n
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    o.modifiers.clear()
    o.data = me
    return tris(me)


def tree(o, keep=None):
    from mathutils.bvhtree import BVHTree
    o.data.update()
    return BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons if keep is None or keep[p.index]])


def tuck(o, covers, skin):
    """points of the skin (or an inner garment) that stand out of the cloth go 3 mm under it.  Only the outside of a garment counts, not its lining; hems, necks and cuffs are left alone"""
    n = 0
    for c in covers:
        c.data.update()
        keep = []
        for p in c.data.polygons:
            q = skin.find_nearest(p.center)
            keep.append(q[0] is not None and q[1].dot(p.normal) > .1)
        t = tree(c, keep)
        for v in o.data.vertices:
            p, nor, _, d = t.find_nearest(v.co, .02)
            if p is None or nor.dot(v.normal) < .3:
                continue
            out = (v.co - p).dot(nor)
            if out > -.002 and (d < .001 or abs(out) > .9 * d):
                v.co = p - nor * .003
                n += 1
    o.data.update()
    return n


def hidden(o, covers, skin, deep=.015, wrists=None):
    """takes away the part of the skin or of an inner garment that lies completely under the cloth, one ring of faces stays at the edges"""
    import bmesh
    under = np.zeros(len(o.data.vertices), bool)
    for c in covers:
        c.data.update()
        keep = []
        for p in c.data.polygons:
            q = skin.find_nearest(p.center)
            keep.append(q[0] is not None and q[1].dot(p.normal) > .1)
        t = tree(c, keep)
        for v in o.data.vertices:
            if not under[v.index]:
                q = t.ray_cast(v.co - v.normal * deep, v.normal, deep + .06)
                under[v.index] = q[0] is not None and q[1].dot(v.normal) > .2      # leaves the cloth from inside
    b = bmesh.new(); b.from_mesh(o.data); b.verts.ensure_lookup_table()
    for _ in range(2):
        under = np.array([under[v.index] and all(under[e.other_vert(v).index] for e in v.link_edges) for v in b.verts])
    F = [q for q in b.faces if all(under[v.index] for v in q.verts)]
    n = len(F)
    bmesh.ops.delete(b, geom=F, context="FACES")
    if wrists:                                              # inner garment: small leftovers would show as patches on the jacket, only the cuffs stay
        todo, total = set(b.faces), len(b.faces)
        while todo:
            isle, new = set(), [todo.pop()]
            while new:
                q = new.pop(); isle.add(q)
                for e in q.edges:
                    for r in e.link_faces:
                        if r in todo:
                            todo.discard(r); new.append(r)
            m = sum((q.calc_center_median() for q in isle), Vector()) / len(isle)
            if len(isle) < .12 * total and min((m - q).length for q in wrists) > .07:
                n += len(isle)
                bmesh.ops.delete(b, geom=list(isle), context="FACES")
    b.to_mesh(o.data); b.free()
    return n


def cut(o, covers, skin):
    """last look at an inner garment: every face with the outside of the jacket right behind it goes, whichever way it looks"""
    import bmesh
    b, n = bmesh.new(), 0
    b.from_mesh(o.data)
    for c in covers:
        c.data.update()
        keep = []
        for p in c.data.polygons:
            q = skin.find_nearest(p.center)
            keep.append(q[0] is not None and q[1].dot(p.normal) > .1)
        t, F = tree(c, keep), []
        for q in b.faces:
            m = q.calc_center_median()
            out = skin.find_nearest(m)[1]
            p = t.ray_cast(m + out * .004, -out, .024)      # the outside of the jacket lies right behind it
            if p[0] is not None and p[1].dot(out) > .2:
                F.append(q)
        n += len(F)
        bmesh.ops.delete(b, geom=F, context="FACES")
    b.to_mesh(o.data); b.free()
    return n


class Pose:
    """places limbs on the rig (a plain chain without constraints).  The person looks towards -y here, the left side is +x"""
    def __init__(self, rig):
        self.r, self.b = rig, rig.pose.bones

    def at(self, n):
        bpy.context.view_layer.update()
        return self.b[n].head.copy()

    def turn(self, n, R):
        h = self.at(n)
        self.b[n].matrix = Matrix.Translation(h) @ R.to_4x4() @ Matrix.Translation(-h) @ self.b[n].matrix
        bpy.context.view_layer.update()

    def aim(self, n, child, to):
        h = self.at(n)
        self.turn(n, (self.at(child) - h).rotation_difference(Vector(to) - h).to_matrix())

    def move(self, d):
        self.b["spine"].matrix = Matrix.Translation(d) @ self.b["spine"].matrix
        bpy.context.view_layer.update()

    def reach(self, up, low, end, to, pole):
        """two bones: the end goes to 'to', the joint between bends towards 'pole'"""
        S, J, E, to, pole = self.at(up), self.at(low), self.at(end), Vector(to), Vector(pole)
        a, b = (J - S).length, (E - J).length
        d = min(max((to - S).length, abs(a - b) + .01), a + b - .004)
        n = (to - S).normalized()
        k = (a * a - b * b + d * d) / (2 * d)
        p = (pole - n * pole.dot(n)).normalized()
        self.aim(up, low, S + n * k + p * math.sqrt(max(a * a - k * k, 0)))
        self.aim(low, end, S + n * d)
        return (S + n * d - to).length

    def leg(self, s, ankle, pole=None, foot=None):
        """ankle to a point, the foot keeps its direction or takes the given one"""
        F = self.b["foot." + s].matrix.to_3x3()
        if pole is None:
            m = (self.at("thigh." + s) + self.at("foot." + s)) / 2
            pole = self.at("shin." + s) - m
        miss = self.reach("thigh." + s, "shin." + s, "foot." + s, ankle, pole)
        self.b["foot." + s].matrix = Matrix.Translation(self.at("foot." + s)) @ F.to_4x4()
        if foot:
            self.aim("foot." + s, "toe." + s, self.at("foot." + s) + Vector(foot))
        return miss

    def hand(self, s, d, palm, curl=0):
        h = "hand." + s
        self.aim(h, "f_middle.01." + s, self.at(h) + Vector(d))
        d = (self.at("f_middle.01." + s) - self.at(h)).normalized()
        a = self.at("f_index.01." + s) - self.at("f_pinky.01." + s)
        n = d.cross(a) if s == "L" else a.cross(d)
        q = Vector(palm)
        n, q = (n - d * n.dot(d)).normalized(), (q - d * q.dot(d)).normalized()
        self.turn(h, Matrix.Rotation(math.atan2(n.cross(q).dot(d), n.dot(q)), 3, d))
        if curl:
            for f in ("index", "middle", "ring", "pinky"):
                for j in ("01", "02", "03"):
                    self.turn("f_%s.%s.%s" % (f, j, s), Matrix.Rotation(math.radians(curl), 3, d.cross(q)))

    def bend(self, deg, head=0, yaw=0):
        """back forwards (+) or backwards, the head partly keeps upright"""
        for n, k in (("spine.001", .4), ("spine.002", .35), ("spine.003", .25)):
            self.turn(n, Matrix.Rotation(math.radians(deg * k), 3, "X"))
        self.turn("neck", Matrix.Rotation(math.radians(-deg * .3 + head * .4), 3, "X"))
        self.turn("head", Matrix.Rotation(math.radians(yaw), 3, "Z") @ Matrix.Rotation(math.radians(-deg * .4 + head * .6), 3, "X"))

    def straight(self, arms=True):
        """upper body as in the rest pose"""
        for b in self.b:
            if b.name in ("spine.001", "spine.002", "spine.003", "neck", "head") or arms and re.match(r"(shoulder|upper_arm|forearm|hand|palm|f_|thumb)", b.name):
                b.matrix_basis = Matrix()
        bpy.context.view_layer.update()

    def down(self, s):
        """arm hangs"""
        k = 1 if s == "L" else -1
        self.aim("upper_arm." + s, "forearm." + s, self.at("upper_arm." + s) + Vector((k * .17, .05, -1)))
        self.aim("forearm." + s, "hand." + s, self.at("forearm." + s) + Vector((k * .04, -.22, -1)))
        self.hand(s, (0, -.15, -1), (-k, .1, 0), 12)

    def rest_on(self, z, bend, step=0.0, gap=.05, yaw=0, most=45):
        """both forearms on an edge at height z; returns y of the edge"""
        self.straight()
        self.bend(bend, 0, yaw)
        arm = (self.at("forearm.L") - self.at("upper_arm.L")).length
        while (self.at("upper_arm.L").z + self.at("upper_arm.R").z) / 2 - (z + .045) > arm * .92 and bend < most:
            self.bend(3); bend += 3
        y = []
        for s, k in (("L", 1), ("R", -1)):
            S = self.at("upper_arm." + s)
            v = max(min((z + .045 - S.z) / arm, .3), -.97)
            o = k * .22
            f = math.sqrt(max(1 - v * v - o * o, .01))
            self.aim("upper_arm." + s, "forearm." + s, S + Vector((o, -f, v)))
            E = self.at("forearm." + s)
            self.aim("forearm." + s, "hand." + s, (k * gap, E.y - .20, z + .05 + (.025 if k < 0 else 0)))
            self.hand(s, (-k * .45, -.8, -.12), (-k * .3, 0, -1), 14)
            y.append(self.at("forearm." + s).y)
        return sum(y) / 2 - .10


def posed(key, rig, role, extra):
    """what the library's own poses do not have; heights from the sole of the bare foot, the shoe adds its own"""
    P = Pose(rig)
    A = {s: P.at("foot." + s) for s in "LR"}
    note = {}
    if role == "walk":                                      # arms closer to the body
        for s in "LR":
            S, E, H_ = (P.at(n + s) for n in ("upper_arm.", "forearm.", "hand."))
            c, w = E - S, H_ - E
            P.aim("upper_arm." + s, "forearm." + s, S + Vector((c.x * .55, c.y, c.z)))
            P.aim("forearm." + s, "hand." + s, P.at("forearm." + s) + Vector((w.x * .4, w.y, w.z)))
    elif role == "stand" and key in ("hg_m05", "hg_m06", "hg_m07"):
        P.straight()
        P.bend(2, 4, {"hg_m05": 14, "hg_m06": -10, "hg_m07": 0}[key])
        P.down("L"); P.down("R")
        if key == "hg_m05":                                 # one hand speaks
            P.reach("upper_arm.R", "forearm.R", "hand.R", P.at("upper_arm.R") + Vector((-.02, -.27, -.24)), (-.3, .4, -1))
            P.hand("R", (.25, -1, .15), (.7, 0, .7), 10)
    elif role == "stand" and key == "hg_w08":
        P.down("R" if P.at("hand.R").z < P.at("hand.L").z else "L")
    elif role == "lean":
        y = P.rest_on(RAIL - .02, 14, yaw={"hg_w17": 18, "hg_m15": -12}.get(key, 0))
        note["edge_in_front_of_origin"] = round((A["L"].y + A["R"].y) / 2 - y, 3)
    elif role == "sit":
        hips = (P.at("thigh.L").z + P.at("thigh.R").z) / 2
        sole = min(P.at("heel.02." + s).z for s in "LR") - .02
        P.move(Vector((0, 0, max(-.05, min(SEAT + .15 - (hips - sole), .20)))))
        for s in "LR":
            P.leg(s, A[s])
        if extra == "table":
            y = P.rest_on(sole + TABLE - .005, 8, gap=.07 if key in ("hg_w19", "hg_m18") else .13, yaw={"hg_w19": 15, "hg_w20": -12, "hg_m18": -8, "hg_m19": 10}[key], most=20)
            note["edge_in_front_of_origin"] = round((P.at("thigh.L").y + P.at("thigh.R").y) / 2 - y, 3)
        elif extra == "back":
            H_ = {s: P.at("hand." + s) for s in "LR"}
            P.bend(-13, 6, 12)
            for s, k in (("L", 1), ("R", -1)):
                P.reach("upper_arm." + s, "forearm." + s, "hand." + s, H_[s] + Vector((0, .04, .01)), (k * .6, .8, -.3))
                P.hand(s, (0, -1, -.15), (0, 0, -1))
    elif role == "lawn" and key == "hg_m12":                # hands behind, knees up
        P.straight()
        P.move(Vector((0, 0, .17 - (P.at("thigh.L").z + P.at("thigh.R").z) / 2)))
        y = P.at("thigh.L").y
        for s, k, far in (("L", 1, .64), ("R", -1, .56)):
            P.leg(s, (k * .13, y - far, .085), (k * .15, -.3, 1), (k * .12, -1, -.35))
        P.turn("spine", Matrix.Rotation(math.radians(-14), 3, "X"))
        P.bend(-10, 10, -10)
        for s, k, far in (("L", 1, .64), ("R", -1, .56)):
            P.leg(s, (k * .13, y - far, .085), (k * .15, -.3, 1), (k * .12, -1, -.35))
        for s, k in (("L", 1), ("R", -1)):
            P.reach("upper_arm." + s, "forearm." + s, "hand." + s, (k * .27, y + .34, .045), (k * .3, 1, .2))
            P.hand(s, (k * .45, .9, -.12), (0, 0, -1))
    elif role == "cycle":                                   # on veh_Bicycle: saddle .89, bars 1.04, pedals .27
        P.straight()
        c = (P.at("thigh.L") + P.at("thigh.R")) / 2
        P.move(Vector((0, .27, .965)) - c)
        P.turn("spine", Matrix.Rotation(math.radians(14), 3, "X"))
        P.bend(12, 4, {"hg_m17": 12}.get(key, 0))
        miss = [P.leg("L", (.115, .355, .385), (.12, -1, .3), (.05, -1, -.42)), P.leg("R", (-.115, .04, .385), (-.12, -1, .3), (-.05, -1, -.42))]
        for s, k in (("L", 1), ("R", -1)):
            miss.append(P.reach("upper_arm." + s, "forearm." + s, "hand." + s, (k * .235, -.135, 1.085), (k * .6, .5, -1)))
            P.hand(s, (k * .1, -1, -.12), (0, -.1, -1), 30)
        note["short_by_m"] = [round(q, 3) for q in miss]
    return note


def bake(o, what, size, data):
    """{slot: picture array} of one input of the Principled node, without light; what: 'Base Color', 'Alpha', 'Roughness'"""
    undo, img = [], {}
    used = set(np.unique(np.array([p.material_index for p in o.data.polygons]))) if o.data.polygons else set()
    for i, m in enumerate(o.data.materials):
        nt = m.node_tree
        b = next((n for n in nt.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled"), None)
        out = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeOutputMaterial" and n.is_active_output)
        e, t = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.new("bake", size, size, alpha=False, float_buffer=True, is_data=True)      # linear values
        if b:
            s = b.inputs[what]
            if s.is_linked:
                nt.links.new(s.links[0].from_socket, e.inputs["Color"])
            else:
                v = s.default_value
                e.inputs["Color"].default_value = tuple(v) if hasattr(v, "__len__") else (v, v, v, 1)
        old = out.inputs["Surface"].links[0].from_socket if out.inputs["Surface"].is_linked else None
        nt.links.new(e.outputs[0], out.inputs["Surface"])
        for n in nt.nodes:
            n.select = False
        t.select, nt.nodes.active = True, t
        undo.append((nt, e, t, old, out)); img[i] = t.image
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.bake(type="EMIT", margin=6, use_clear=True)
    res = {}
    for i, im in img.items():
        if i in used:
            a = np.empty(size * size * 4, np.float32); im.pixels.foreach_get(a)
            res[i] = a.reshape(size, size, 4)[..., :3].copy()
    for nt, e, t, old, out in undo:
        im = t.image
        nt.nodes.remove(e); nt.nodes.remove(t); bpy.data.images.remove(im)
        if old:
            nt.links.new(old, out.inputs["Surface"])
    return res


def save(a, name, data=False, kind="JPEG"):
    """linear array -> tex/<name>; path inside the kit"""
    a = np.clip(a, 0, 1)
    if not data:
        a = np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-9) ** (1 / 2.4) - .055)
    h, w = a.shape[:2]
    i = bpy.data.images.new("out", w, h, alpha=False, is_data=True)      # numbers go into the file as they are
    i.pixels.foreach_set(np.concatenate([a, np.ones((h, w, 1))], -1).astype(np.float32).ravel())
    rel = "tex/%s.%s" % (name, "jpg" if kind == "JPEG" else "png")
    i.filepath_raw, i.file_format = os.path.join(KIT, rel), kind
    i.save(quality=92) if kind == "JPEG" else i.save()
    bpy.data.images.remove(i)
    return rel


def normal_map(m):
    """the garment's own normal picture at 1k, once per source"""
    c = [n.image for n in m.node_tree.nodes if n.bl_idname == "ShaderNodeTexImage" and n.image and re.search(r"norm|_N(_|\.|$)", n.image.name, re.I) and "aged" not in n.image.name]
    if not c:
        return None
    im = c[0]
    name = "hg_nor_" + re.sub(r"\W+", "_", re.sub(r"\.\d{3}$", "", im.name)).strip("_").lower()
    rel = "tex/%s.jpg" % name
    if not os.path.isfile(os.path.join(KIT, rel)):
        q = im.copy()
        q.scale(1024, 1024)
        a = np.empty(1024 * 1024 * 4, np.float32); q.pixels.foreach_get(a)
        bpy.data.images.remove(q)
        tmp = save(a.reshape(1024, 1024, 4)[..., :3], name + "_part%d" % PART, True)
        os.replace(os.path.join(KIT, tmp), os.path.join(KIT, rel))
    return rel


def make(key, row):
    from HumGen3D import Human
    sex, preset, age, cm, body, hair, hcol, outfit, outer, inner, lower, shoes, scol, pose, role = row[:15]
    extra = row[15] if len(row) > 15 else None
    ctx = bpy.context
    h = Human.from_preset(pick(Human.get_preset_options(sex, context=ctx), preset), context=ctx, prettify_eevee=False)
    if body:
        k = next((k for k in h.body.keys if k.name.lower() == body[0]), None)
        if k:
            k.value = body[1]
        else:
            log("FLAG no body slider", body[0])
    f, w = h.clothing.outfit, h.clothing.footwear
    f.set(pick(f.get_options(ctx), outfit), ctx)
    w.set(pick(w.get_options(ctx), shoes), ctx)
    h.skin.set_underwear(True, ctx)
    h.age.set(age)
    for q in ("height_150", "height_200"):                  # some presets bring a height of their own, it would add up
        try:
            h.keys[q].value = 0
        except Exception as x:
            log("FLAG", key, q, repr(x)[:120])
    h.height.set(cm + (cm == 184), ctx)
    tall = h.height.meters
    h.hair.regular_hair.set(pick(h.hair.regular_hair.get_options(ctx), hair), ctx)
    for q in ("regular_hair", "eyebrows", "eyelashes") + (("face_hair",) if sex == "male" else ()):
        s = getattr(h.hair, q)
        if len(list(s.modifiers)):
            try:
                s.convert_to_haircards(quality="high" if q == "regular_hair" else "medium", context=ctx)
            except Exception as x:
                log("FLAG", key, "haircards", q, repr(x)[:160])
    h.pose.set(pick(h.pose.get_options(ctx), pose), ctx)
    note = posed(key, h.objects.rig, role, extra)
    top = [o for o in f.objects if not re.search("jeans|chinos|pants|skirt", o.name, re.I)]
    for o in f.objects:
        tint(o, lower if o not in top else inner if len(top) > 1 and re.search("tshirt|sweater", o.name, re.I) else outer)
    for o in w.objects:
        tint(o, scol)
    ctx.view_layer.update()
    cloth, shoe = list(f.objects), list(w.objects)
    if not cloth or not shoe or not top or (sex and "Dress" != outfit and len(cloth) < 2):
        raise RuntimeError(key + " is not fully dressed, nothing is kept")
    r = h.objects.rig
    ankles = sum((np.array(r.pose.bones[b].head) for b in ("foot.L", "foot.R")), np.zeros(3)) / 2
    wrists = [r.pose.bones[q].head.copy() for q in ("hand.L", "hand.R")]
    hands = [((r.pose.bones[a + q].head + r.pose.bones[a + q].tail) / 2, d) for a, d in (("hand.", .11), ("f_middle.02.", .09), ("thumb.02.", .06)) for q in "LR"]
    arms = [(r.pose.bones["forearm." + q].head.lerp(r.pose.bones["forearm." + q].tail, k), .09) for q in "LR" for k in (.15, .4, .65, .9)]
    hips = sum((np.array(r.matrix_world @ r.pose.bones[b].head) for b in ("thigh.L", "thigh.R")), np.zeros(3)) / 2
    if "rolled" in globals().get("JOBS", {}).get(key, {}).get("gear", ()) or key in globals().get("CAPTURED", {}):      # rolled or newly cut sleeves: the library hides the arms under a long sleeve, here they show
        for o in [q for q in h.objects if q.type == "MESH" and "body" in q.name.lower()]:
            for m in [m for m in o.modifiers if m.type == "MASK"]:
                if "arm" in (m.name + m.vertex_group).lower():
                    m.show_viewport = m.show_render = False
    parts = []                                              # (kind, name, frozen object)
    for o in [q for q in h.objects if q.type == "MESH"]:
        n = o.name.lower()
        if "teeth" in n or o.hide_get() or o.hide_viewport or o.hide_render:
            continue
        kind = "cloth" if o in cloth else "shoes" if o in shoe else "eye" if "eyes" in n else "hair" if "hair" in n else "skin" if "body" in n else None
        if kind is None:
            log("FLAG", key, "part not known, left out:", o.name)
            continue
        parts.append((kind, re.sub(r"^\.?hg_|\.\d+$", "", n), frozen(o, "part_" + o.name)))
    keep = {o for _, _, o in parts}
    for q in [o.name for o in bpy.data.objects if o not in keep]:
        if q in bpy.data.objects:
            bpy.data.objects.remove(bpy.data.objects[q], do_unlink=True)
    C_ = [o for k, _, o in parts if k == "cloth"]
    legs = re.compile("jeans|chinos|pants|skirt", re.I)
    ups = [o for o in C_ if not legs.search(o.name)]
    inner_ = [o for o in ups if len(ups) > 1 and re.search("tshirt|sweater", o.name, re.I)]
    S_ = [o for k, _, o in parts if k == "skin"]

    # the skin without the hands: a hand close to a jacket would be taken for the body below it
    body_ = tree(S_[0], [all((p.center - c).length > d for c, d in hands) for p in S_[0].data.polygons])
    trunk = tree(S_[0], [all((p.center - c).length > d for c, d in hands + arms) for p in S_[0].data.polygons])      # for shirts under a jacket: no forearms either

    def tidy():
        return sum(tuck(o, [q for q in ups if q not in inner_], trunk) for o in inner_) + sum(tuck(o, C_, body_) for o in S_)
    moved = tidy()
    gone = sum(hidden(o, [q for q in ups if q not in inner_], trunk, .035, wrists) for o in inner_) + sum(hidden(o, C_, body_) for o in S_[1:] + S_[:1])
    was = sum(tris(o.data) for _, _, o in parts)
    mats, objs = {}, []
    for kind, name, o in parts:
        me = o.data
        if kind == "eye":                                   # the inner ball only
            import bmesh
            i = next(i for i, m in enumerate(me.materials) if "Inner" in m.name)
            b = bmesh.new(); b.from_mesh(me)
            bmesh.ops.delete(b, geom=[q for q in b.faces if q.material_index != i], context="FACES")
            b.to_mesh(me); b.free()
        thin(o, LIMIT[kind] if kind != "cloth" else LIMIT["low" if legs.search(o.name) else "top"])
        if kind == "cloth":
            log("  %s: %d needle points in %s put back" % (key, spikes(o), name))
    gone += sum(cut(o, [q for q in ups if q not in inner_], trunk) for o in inner_)
    log("  %s: %d points under the cloth, %d covered faces away, bones %.2f m tall for %d cm, %s" % (key, moved, gone, tall, cm, note))
    for kind, name, o in parts:
        me = o.data
        size = 512 if kind in ("shoes", "eye") or "brow" in name or "lash" in name else 1024
        col = bake(o, "Base Color", size, False)
        alp = bake(o, "Alpha", size, True) if kind == "hair" else {}
        rou = bake(o, "Roughness", 128, True) if kind != "hair" else {}
        slots = {}
        for i, a in col.items():
            tag = "%s|%s%s" % (key, name, "" if len(col) == 1 else "_%d" % i)
            file = tag.replace("|", "__")
            on = a.max(-1) > .0005
            if kind == "hair":                              # target colour x the hair's own light and dark
                y = a @ np.array([.21, .72, .07], np.float32)
                g = alp[i][..., 0]
                sel = (g > .3) & on
                y = np.where(on, y / max(float(y[sel].mean()) if sel.any() else float(y.mean()), 1e-4), 1)
                c = lin(H[hcol]) * (.6 if "lash" in name else .8 if "brow" in name else 1)
                a = c * np.clip(.35 + .65 * y, .35, 1.7)[..., None]
                g = np.clip((g - .06) / .3, 0, 1)            # fuller strands: no grey veil
                alpha = save(np.repeat(g[..., None], 3, 2), file + "_a", True)
            rough = .55 if kind == "hair" else float(rou[i][..., 0][rou[i][..., 0] > .002].mean()) if i in rou and (rou[i][..., 0] > .002).any() else .6
            mats[tag] = dict(col=save(a, file), alpha=alpha if kind == "hair" else None, nor=None if kind in ("hair", "eye") else normal_map(me.materials[i]), bump=None, color=None,
                             rough=round(min(max(rough, .05), 1), 3), metal=0.0, clear=0.0)
            if kind == "cloth":
                mats[tag]["rough"] = max(mats[tag]["rough"], .65)      # cloth never shines
            slots[i] = bpy.data.materials.new(tag)
        idx = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", idx)
        order = sorted(slots)
        me.materials.clear()
        for i in order:
            me.materials.append(slots[i])
        me.polygons.foreach_set("material_index", np.searchsorted(order, idx).astype(np.int32))
        while len(me.uv_layers) > 1:
            me.uv_layers.remove(next(l for l in me.uv_layers if not l.active_render))
        me.uv_layers[0].name = "UVMap"
        for q in [q.name for q in me.color_attributes]:
            me.color_attributes.remove(me.color_attributes[q])
        me.shade_smooth()
        objs.append(o)
    if role == "cycle":                                     # the library bicycle, turned back to look towards -y like the person here
        B = json.load(open(os.path.join(KIT, "kit.json"), encoding="utf-8"))["veh_Bicycle"]
        with bpy.data.libraries.load(os.path.join(KIT, B["file"])) as (a, b):
            b.objects = a.objects
        o = b.objects[0]
        bpy.context.scene.collection.objects.link(o)
        o.data.transform(Matrix.Rotation(math.pi, 4, "Z"))
        thin(o, LIMIT["bike"])
        me = o.data
        for i, (n, M) in enumerate(B["materials"].items()):
            tag = "%s|veh_%s" % (key, n.split("|")[1])
            mats[tag] = M
            me.materials[i] = bpy.data.materials.new(tag)
        if not me.uv_layers:
            me.uv_layers.new(name="UVMap")
        while len(me.uv_layers) > 1:
            me.uv_layers.remove(next(l for l in me.uv_layers if not l.active_render))
        me.uv_layers[0].name = "UVMap"
        objs.append(o)
    trouser = np.concatenate([np.array([v.co[:] for v in o.data.vertices]) for k, _, o in parts if k == "cloth" and (legs.search(o.name) or len(C_) == 1)])
    sole = min(float(min(v.co.z for v in o.data.vertices)) for k, _, o in parts if k == "shoes")
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    me = o.data
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    near = np.hypot(trouser[:, 0] - hips[0], trouser[:, 1] - hips[1]) < .12
    under = float(np.percentile(trouser[near, 2], 1)) if near.any() else 0
    seat = under - sole if role in ("sit", "lawn") else None
    root = {"sit": hips[:2], "lawn": hips[:2], "cycle": np.array([0, .09])}.get(role, ankles[:2])
    low = {"sit": under + .01, "cycle": 0.0, "lawn": min(under, sole)}.get(role, sole)      # z 0 = top of the seat, or the ground
    co = np.stack([-(co[:, 0] - root[0]), -(co[:, 1] - root[1]), co[:, 2] - low], 1)      # turned to face +y
    me.vertices.foreach_set("co", co.astype(np.float32).ravel()); me.update()
    o.name = me.name = key
    names = [m.name for m in me.materials]
    n = tris(me)
    path = "models/%s.blend" % key
    bpy.data.libraries.write(os.path.join(KIT, path), {o}, compress=True)
    size = np.ptp(co, 0)
    kit = dict(kind="model", file=path, size=[round(float(q), 3) for q in size], faces=n, materials={q: mats[q] for q in names})
    cast = dict(key=key, sex=sex, age=age, height_cm=cm, role=role, table=extra == "table", season="winter" if outfit == "Frosty_Evening" else None, seat_height=None if seat is None else round(seat, 3), lowest=round(float(co[:, 2].min()), 3),
                pose=pose, outfit=outfit, hair=hair, facing="+y", bones_height=round(tall, 3), triangles=n, **note)
    json.dump(dict(kit=kit, cast=cast), open(os.path.join(WORK, key + ".json"), "w", encoding="utf-8"), indent=1)
    log("%s ready: %d triangles (were %d), %.2f m high, seat %s, lowest %s, %s" % (key, n, was, size[2], cast["seat_height"], cast["lowest"], role))


def begin():
    import addon_utils
    bpy.ops.wm.read_homefile(use_empty=True, use_factory_startup=True)
    addon_utils.enable("HumGen3D", default_set=True)
    p = bpy.context.preferences.addons["HumGen3D"].preferences
    p.skip_url_request = True
    p.filepath_ = os.path.join(CONTENT, "")
    bpy.context.preferences.use_preferences_save = False
    s = bpy.context.scene
    s.render.engine, s.cycles.device, s.cycles.samples = "CYCLES", "CPU", 1
    s.cycles.use_denoising = False
    s.render.threads_mode, s.render.threads = "FIXED", THREADS


def sheet(keys, cast, path):
    """all people from the finished kit files, rows of eight, lines every half metre"""
    bpy.ops.wm.read_homefile(use_empty=True, use_factory_startup=True)
    sc = bpy.context.scene
    kit = json.load(open(os.path.join(KIT, "kit.json"), encoding="utf-8"))

    def flat(name, c):
        m = bpy.data.materials.new(name); m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (*c, 1), .9
        return m

    def quad(v, m):
        me = bpy.data.meshes.new("q"); me.from_pydata(v, [], [(0, 1, 2, 3)]); me.materials.append(m)
        sc.collection.objects.link(bpy.data.objects.new("q", me))

    def text(t, x, z, size):
        c = bpy.data.curves.new("t", "FONT"); c.body, c.size, c.align_x = t, size, "CENTER"
        o = bpy.data.objects.new("t", c); o.location, o.rotation_euler = (x, 1.2, z), (math.pi / 2, 0, math.pi)
        c.materials.append(ink); sc.collection.objects.link(o)
    ink, line, floor = flat("ink", (.03, .03, .03)), flat("line", (.45, .45, .45)), flat("floor", (.75, .75, .75))
    rows = math.ceil(len(keys) / 8)
    for i, k in enumerate(keys):
        x, z = 4.2 - (i % 8) * 1.2, (rows - 1 - i // 8) * 2.45
        with bpy.data.libraries.load(os.path.join(KIT, kit[k]["file"])) as (a, b):
            b.objects = a.objects
        o = b.objects[0]; sc.collection.objects.link(o)
        o.location, o.rotation_euler = (x, 0, z + (SEAT if cast[k]["role"] == "sit" else 0)), (0, 0, math.radians(-50 if cast[k]["role"] in ("cycle", "lean") or cast[k]["table"] else -25))
        for j, (n, M) in enumerate(kit[k]["materials"].items()):
            m = flat(n, (1, 1, 1)); nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
            p.inputs["Roughness"].default_value, p.inputs["Metallic"].default_value = M["rough"], M.get("metal") or 0
            if M.get("color"):
                p.inputs["Base Color"].default_value = (*M["color"][:3], 1)
            for q, s, data in (("col", "Base Color", False), ("alpha", "Alpha", True), ("nor", None, True)):
                if M.get(q):
                    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(KIT, M[q]), check_existing=True)
                    if data:
                        t.image.colorspace_settings.name = "Non-Color"
                    if s:
                        nt.links.new(t.outputs[0], p.inputs[s])
                    else:
                        v = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(t.outputs[0], v.inputs["Color"]); nt.links.new(v.outputs[0], p.inputs["Normal"])
            o.data.materials[j] = m
        c = cast[k]
        text("%s  %d y  %d cm  %s%s" % (k[3:], c["age"], c["height_cm"], c["role"], "" if c["seat_height"] is None else "  seat %.2f" % c["seat_height"]), x, z - .13, .085)
    for r in range(rows):
        z = r * 2.45
        quad([(-5.2, 1.1, z), (5.2, 1.1, z), (5.2, -1.2, z), (-5.2, -1.2, z)], floor)
        for i in range(1, 5):
            quad([(-5.2, -1.1, z + i * .5), (5.2, -1.1, z + i * .5), (5.2, -1.1, z + i * .5 + .008), (-5.2, -1.1, z + i * .5 + .008)], line)
            text("%.1f m" % (i * .5), 5.0, z + i * .5 + .02, .08)
    w = bpy.data.worlds.new("w"); w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value, w.node_tree.nodes["Background"].inputs[1].default_value = (.9, .92, .95, 1), .75
    sc.world = w
    l = bpy.data.lights.new("s", "SUN"); l.energy, l.angle = 2.2, .1
    o = bpy.data.objects.new("s", l); o.rotation_euler = (math.radians(-50), 0, math.radians(-30)); sc.collection.objects.link(o)
    c = bpy.data.cameras.new("c"); c.type, c.ortho_scale, c.sensor_fit = "ORTHO", 10.6, "HORIZONTAL"
    o = bpy.data.objects.new("c", c); o.location, o.rotation_euler = (0, 20, (rows * 2.45 - .3) / 2 - .05), (math.pi / 2, 0, math.pi); sc.collection.objects.link(o)
    sc.camera = o
    sc.render.engine, sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising = "CYCLES", "CPU", 24, True
    sc.cycles.transparent_max_bounces = 32
    sc.render.threads_mode, sc.render.threads = "FIXED", THREADS
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x, sc.render.resolution_y = 2600, int(2600 * (rows * 2.45 + .1) / 10.6)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    log("sheet", path)


if MODE == "make":
    begin()
    bad = []
    for i, (k, row) in enumerate(CAST.items()):
        if i % PARTS != PART or ONLY and k not in ONLY:
            continue
        try:
            make(k, row)
        except Exception as x:
            bad.append(k)
            log("FLAG", k, repr(x)[:300])
            traceback.print_exc()
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.orphans_purge(do_recursive=True)
    log("END, not done:", bad)
else:
    rows = {k: json.load(open(os.path.join(WORK, k + ".json"), encoding="utf-8")) for k in CAST if os.path.isfile(os.path.join(WORK, k + ".json"))}
    p = os.path.join(KIT, "kit.json")
    kit = json.load(open(p, encoding="utf-8"))
    if not os.path.isfile(p + ".before_people"):
        json.dump(kit, open(p + ".before_people", "w", encoding="utf-8"), indent=1)
    kit.update({k: v["kit"] for k, v in rows.items()})
    json.dump(kit, open(p + ".new", "w", encoding="utf-8"), indent=1)
    os.replace(p + ".new", p)
    cast = {k: v["cast"] for k, v in rows.items()}
    json.dump(list(cast.values()), open(os.path.join(KIT, "people_cast.json"), "w", encoding="utf-8"), indent=1)
    log("%d people in the kit, missing: %s" % (len(cast), [k for k in CAST if k not in cast]))
    sheet(list(cast), cast, os.path.join(WORK, "people_cast_sheet.png"))
    log("END")
