# -*- coding: utf-8 -*-
"""Bergama: step 1 of the river water V7 for any block: ground and water level out of the block's own .glb files.  v1, 26 Dec 2026.  No Octane, no graphics card.
Run     blender --background --python bergama_water_v7_prep_v1.py -- <block>
Needs   cached/edge_blocks/<block>/ site.glb, water.glb, things.glb
Writes  output/bergama_octane/water/<block>_prep.npz   rel (ground above the local water, m), level (water surface, m), ducks, down (true direction along local y)
        <block>_bed.npy, <block>_ducks.npy             the same in the frame of the simulation: the river always runs to low y (a block with the river to high y is mirrored) on the water plane of block e2,
                                                       so bergama_water_liquid_v1.py and bergama_water_waves_v1.py need no change
Then    1. liquid  2. waves  3. bergama_octane_water_v3.py, which mirrors the result back"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
KEY_ = sys.argv[sys.argv.index("--") + 1]
sys.argv = [sys.argv[0], "--", KEY_, "V6-prep"]
_t = open(os.path.join(HERE, "bergama_octane_water_v1.py"), encoding="utf-8").read()
exec(compile(_t[:_t.index("\nfor KEY in KEYS:")], "water_v1", "exec"), globals())
bpy.ops.wm.read_homefile(use_empty=True)
for part in ("site", "water", "things"):
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, "cached", "edge_blocks", KEY, part + ".glb"))
sc = bpy.context.scene
for o in sc.objects:
    if o.type == "MESH":
        o.data.transform(o.matrix_world)
        o.parent = None
        o.matrix_world.identity()
S_ = json.load(open(os.path.join(ROOT, "cached", "edge_blocks", KEY, "scene.json"), encoding="utf-8"))
if DOWN() != S_["river_flows_to_local_y"]:
    log("FLAG direction of the river: script %d, scene.json %d" % (DOWN(), S_["river_flows_to_local_y"]))
f = os.path.join(OUT, KEY + "_prep.npz")
if os.path.isfile(f):
    os.replace(f, f + ".old")
rel, lev = look(sc, next(o for o in sc.objects if o.name.startswith("water__top")))
g = (np.arange(1200) + .5) / 50 - 12
Z = rel[::-1] if DOWN() > 0 else rel
np.save(os.path.join(OUT, KEY + "_bed.npy"), (Z + 69.1527 + .0009 * g[None] + .0020 * g[:, None]).astype(np.float32))
D = np.load(f)["ducks"].copy()
D[:, :2] -= 12
if DOWN() > 0:
    D[:, 1] *= -1
    D[:, 3] *= -1
np.save(os.path.join(OUT, KEY + "_ducks.npy"), D)
w = np.nonzero((rel < 0).any(0))[0]
log("water from x = %.2f to %.2f m, level %.3f to %.3f, deepest %.2f m" % (g[w[0]], g[w[-1]], lev.min(), lev.max(), -rel.min()))
open(os.path.join(OUT, KEY + "_v7_prep.txt"), "w", encoding="utf-8").write("\n".join(LOG))
