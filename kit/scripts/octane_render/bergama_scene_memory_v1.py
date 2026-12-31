# -*- coding: utf-8 -*-
"""Bergama: what fills the graphics memory in a saved scene.  v1, 31 Dec 2026.  Only reads, renders nothing.
Run    blender.exe --background <scene>.blend --python bergama_scene_memory_v1.py
Prints every shared model and every picture once, largest first.  Sizes are sums from counts, not measured on the card: 100 bytes per triangle (assumed: corners, normals, picture places, search tree), pictures 4 bytes (32-bit float 16) per pixel."""
import bpy, os, re
M, users = {}, {}
for o in bpy.data.objects:
    if o.type == "MESH":
        users[o.data.name] = users.get(o.data.name, 0) + 1
        M[o.data.name] = sum(max(p.loop_total - 2, 0) for p in o.data.polygons)
P, seen = {}, set()


def walk(t, who):
    for n in t.nodes:
        i = getattr(n, "image", None)
        if i:
            P.setdefault(bpy.path.abspath(i.filepath) or i.name, [i.size[0], i.size[1], i.is_float, set()])[3].add(who)
        elif any(re.search("filepath|a_filename|filename", k) and isinstance(getattr(n, k, None), str) and getattr(n, k) for k in dir(n)):
            for k in dir(n):
                f = getattr(n, k, None) if re.search("filepath|a_filename|filename", k) else None
                if isinstance(f, str) and os.path.isfile(bpy.path.abspath(f)):
                    j = bpy.data.images.load(bpy.path.abspath(f), check_existing=True)
                    P.setdefault(bpy.path.abspath(f), [j.size[0], j.size[1], j.is_float, set()])[3].add(who)
        if getattr(n, "node_tree", None):
            walk(n.node_tree, who)


for me in {o.data for o in bpy.data.objects if o.type == "MESH"}:
    for m in me.materials:
        if m and m.node_tree:
            walk(m.node_tree, me.name)
g = sum(M.values()) * 100 / 2 ** 20
t = {k: v[0] * v[1] * (16 if v[2] else 4) / 2 ** 20 for k, v in P.items()}
print("MEM models %d, %.2f million triangles, about %.0f MB; pictures %d, about %.0f MB" % (len(M), sum(M.values()) / 1e6, g, len(t), sum(t.values())))
for k in sorted(M, key=M.get, reverse=True)[:30]:
    print("MEM model %-45s %8.0f thousand triangles, %5.0f MB, objects %d" % (k[:45], M[k] / 1e3, M[k] * 100 / 2 ** 20, users[k]))
for k in sorted(t, key=t.get, reverse=True)[:40]:
    print("MEM picture %5.0f MB %d x %d %s used by %s" % (t[k], P[k][0], P[k][1], os.path.basename(k)[:60], ", ".join(sorted(P[k][3]))[:80]))
