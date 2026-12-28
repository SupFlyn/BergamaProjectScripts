"""Bergama: people whose place lies inside a tree crown step out of it, at most 2.5 m, on the same paving.  v1, 28 Dec 2026
Run: blender.exe -b --factory-startup --python bergama_people_clear_crowns_v1.py -- <Assets folder> look|write [places]"""
import bpy, json, math, os, re, sys, shutil, time
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) if os.path.isfile(os.path.join(os.path.dirname(os.path.abspath(__file__)), "bergama_library_table_v1.py")) else sys.argv[-1])
import bergama_library_table_v1 as T
A, MODE, *ONLY = sys.argv[sys.argv.index("--") + 1:]
KIT, REACH = os.path.join(A, "cached", "render_library_kit"), float(os.environ.get("BGA_REACH") or 2.5)
K, F = json.load(open(os.path.join(KIT, "kit.json"), encoding="utf-8")), os.path.join(KIT, "PEOPLE_PLACES.json")
P, CROWN, moved = json.load(open(F, encoding="utf-8")), {}, 0


def crown(key):
    """points of the leaves of a tree model and its height"""
    if key not in CROWN:
        with bpy.data.libraries.load(os.path.join(KIT, K[key]["file"])) as (a, b):
            b.objects = a.objects
        me = b.objects[0].data
        co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
        tri = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", tri)
        mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", mi)
        leaf = [i for i, m in enumerate(K[key]["materials"].values()) if m.get("alpha")] or list(range(len(me.materials)))
        c = co[tri.reshape(-1, 3)[np.isin(mi, leaf)]].mean(1)
        CROWN[key] = c[::max(1, len(c) // 60000)], float(co[:, 2].max())
    return CROWN[key]


def glb(path):
    """{role: BVHTree} of a .glb in block coordinates"""
    old = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    R = {}
    for o in [o for o in bpy.data.objects if o not in old and o.type == "MESH"]:
        R[o.name.split(".")[0]] = BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
    for o in [o for o in bpy.data.objects if o not in old]:
        bpy.data.objects.remove(o)
    return R


def under(R, x, y, z, up=.5):
    """(height, role) of the ground below a point"""
    L = [(q[0].z, n) for n, t in R.items() for q in (t.ray_cast(Vector((x, y, z + up)), Vector((0, 0, -1)), up + 1.0),) if q[0] is not None]
    return max(L) if L else (None, None)


for name, B in P["blocks"].items():
    if ONLY and name not in ONLY:
        continue
    E = os.path.join(A, "cached", "edge_blocks", name)
    S = json.load(open(os.path.join(E, "scene.json"), encoding="utf-8"))
    leaves, n = [], {}
    for k, x, y, z, h, yaw, w in S["plants"]:
        if k.startswith("tree_"):
            i = n.get(k, 0); n[k] = i + 1
            c, hm = crown(min((T.full(K, q) for q in T.TREES[k[5:]]), key=lambda q: abs(math.log(crown(q)[1] / h))))
            s = h / hm
            M = np.array(Matrix.Translation((x, y, z)) @ Matrix.Rotation(-math.radians(yaw), 4, "Z") @ Matrix.Diagonal((s, -s if i % 2 else s, s, 1)))
            leaves.append(c @ M[:3, :3].T + M[:3, 3])
    if not leaves:
        continue
    C, cam = np.concatenate(leaves), -np.array(S["camera"]["view_direction_local"])
    W, half = B["people"], S["size_m"] / 2

    def inside(x, y, z):
        d = C - (x, y, z)
        return int(((d[:, 0] ** 2 + d[:, 1] ** 2 < .4 ** 2) & (d[:, 2] > .3) & (d[:, 2] < 1.9)).sum())

    def veil(x, y, z):
        """leaves between the person and the camera"""
        d = C - (x, y, z + 1.1); t = d @ cam
        return int(((t > .3) & (((d - t[:, None] * cam) ** 2).sum(1) < .35 ** 2)).sum())
    bad = [i for i, p in enumerate(W) if inside(p["x"], p["y"], p["z"]) > 3 or (veil(p["x"], p["y"], p["z"]) > 60 and (p["role"] == "sit_lawn" or not p["role"].startswith("sit")))]
    if not bad:
        print("PC %s: %d people, none in a crown" % (name, len(W)), flush=True)
        continue
    site, things = glb(os.path.join(E, "site.glb")), glb(os.path.join(E, "things.glb"))
    ground = {q: t for q, t in site.items() if not re.search("glass|railing|timber|metal|cut", q)}
    done = set()
    for i in bad:
        p = W[i]
        if i in done:
            continue
        was = [inside(p["x"], p["y"], p["z"]), veil(p["x"], p["y"], p["z"])]
        lawn = p["role"] == "sit_lawn"
        if p["role"].startswith("sit") and not lawn:
            print("PC FLAG %s: %d %s sits in a crown %s, stays" % (name, i, p["role"], was)); continue
        G = [i] if p["group"] is None else [j for j, q in enumerate(W) if q["group"] == p["group"] and (q["role"] == "sit_lawn" if lawn else not q["role"].startswith("sit"))]
        done.update(G)
        a, best = math.radians(p["facing_deg"]), None
        base = {j: under(ground, W[j]["x"], W[j]["y"], W[j]["z"]) for j in G}
        for u in np.arange(-REACH, REACH + .01, .25):      # along the way it looks
            for v in np.arange(-REACH, REACH + .01, .25) if lawn else np.arange(-1.5, 1.51, .25):
                far = math.hypot(u, v)
                if far > REACH or not far:
                    continue
                dx, dy, new, score = u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a), {}, 0
                for j in G:
                    q = W[j]; x, y = q["x"] + dx, q["y"] + dy; z, role = under(ground, x, y, q["z"])
                    if role is None or role != base[j][1] or max(abs(x), abs(y)) > half - (1.0 if q["role"] == "cycle" else .4):
                        break
                    r = .8 if q["role"] == "cycle" else .3
                    f = math.radians(q["facing_deg"])
                    ring = [(r * math.cos(f), r * math.sin(f)), (-r * math.cos(f), -r * math.sin(f)), (.3 * math.sin(f), -.3 * math.cos(f)), (-.3 * math.sin(f), .3 * math.cos(f))]
                    if any((lambda g: g[1] != role or abs(g[0] - z) > (.2 if lawn else .12))(under(ground, x + e, y + g_, z)) for e, g_ in ring):
                        break
                    if any((under(things, x + e, y + g_, z, 1.8)[0] or -99) > z + .05 for e, g_ in ring + [(0, 0)]) and j != i:
                        break
                    if any(math.hypot(x - o["x"], y - o["y"]) < (1.3 if "cycle" in (o["role"], q["role"]) else .6) for m, o in enumerate(W) if m not in G):
                        break
                    if lawn and any(math.hypot(x - g[1], y - g[2]) < (.35 + .9 * g[4] if re.search("shrub|mound|reed", g[0]) else .3 + .3 * g[4]) for g in S["plants"] if not re.search("tree|kit_(short|mid|herb)", g[0])):      # not on a flower or shrub
                        break
                    if inside(x, y, z) > 0:
                        break
                    new[j] = (x, y, q["z"] - base[j][0] + z); score += veil(x, y, z)
                else:
                    c = (score > 25 * len(G), score // 10 if score > 25 * len(G) else 0, far + .4 * abs(v))
                    if best is None or c < best[0]:
                        best = (c, new, far, score)
        if not best:
            print("PC FLAG %s: %d %s on %s, %s leaves around/before: no free place within %.1f m" % (name, i, p["role"], base[i][1], was, REACH)); continue
        for j, (x, y, z) in best[1].items():
            o = dict(W[j])
            print("PC %s: %d %s %s on %s (%.2f, %.2f) -> (%.2f, %.2f), leaves before it %d -> %d" % (name, j, o["role"], o["sex"], base[j][1], o["x"], o["y"], x, y, veil(o["x"], o["y"], o["z"]), veil(x, y, z)), flush=True)
            for b in B["bicycles"]:
                if b.get("rider_id") is not None and math.hypot(b["x"] - o["x"], b["y"] - o["y"]) < .05:
                    b["x"], b["y"], b["z"] = round(x, 3), round(y, 3), round(b["z"] + z - o["z"], 3)
            W[j]["x"], W[j]["y"], W[j]["z"] = round(x, 3), round(y, 3), round(z, 3)
            moved += 1
if MODE == "write" and moved:
    shutil.copyfile(F, F + time.strftime(".before_%H%M%S"))
    json.dump(P, open(F, "w", encoding="utf-8"), separators=(",", ":"))
print("PC %d people moved, %s" % (moved, "written" if MODE == "write" else "nothing written"))
