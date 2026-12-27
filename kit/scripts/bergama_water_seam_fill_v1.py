"""bergama_water_seam_fill_v1.py (27 Dec 2026): closes the 2 cm open joint between terrace and quay paving in the four season scenes.
Call fill() after a water_season_*.blend is open; adds one mesh "seam_fill" with the quay's material. Works when it prints "RESULT seam filled"."""
import bpy
from mathutils import Vector


def fill():
    a, b = bpy.data.objects["o.003"], bpy.data.objects["o.006"]
    top = lambda o, x, y: (lambda r: r[1].z if r[0] else None)(o.ray_cast(Vector((x, y, 60)), Vector((0, 0, -1))))
    V = []
    for n in range(97):
        y = -11.99 + n * 23.98 / 96
        x = max(i / 200 for i in range(-1700, -1200) if top(a, i / 200, y) is not None)      # river side edge of the terrace
        V += [(x - .03, y, top(a, x - .02, y) + .003), (x + .05, y, (top(b, x + .06, y) or top(a, x - .02, y)) + .003)]
    m = bpy.data.meshes.new("seam_fill")
    m.from_pydata(V, [], [(2 * n, 2 * n + 1, 2 * n + 3, 2 * n + 2) for n in range(96)])
    uv = m.uv_layers.new()
    for l in m.loops:
        v = V[l.vertex_index]
        uv.data[l.index].uv = (v[0], v[1])
    m.materials.append(b.data.materials[0])
    o = bpy.data.objects.new("seam_fill", m)
    bpy.context.scene.collection.objects.link(o)
    print("RESULT seam filled", [round(q, 2) for q in V[0]], [round(q, 2) for q in V[-1]])


if __name__ == "__main__":
    fill()
