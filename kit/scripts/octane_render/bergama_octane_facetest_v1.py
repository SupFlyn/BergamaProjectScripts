# -*- coding: utf-8 -*-
"""Bergama: small Octane picture of the faces of people of the kit, old version left, new version right.  v1, 28 Dec 2026
Run   blender --background --python bergama_octane_facetest_v1.py -- <folder with the new people's json files> <key> [key ...]      then   python bergama_octane_facetest_v1.py tone <key> [key ...]
Old = kit.json, new = <folder>/<key>.json.  Writes output/bergama_octane/house/face_<key>_<sun|sky>.npy, face_<key>.txt and by "tone" face_<key>.png.  Fine when no line has FLAG."""
import os, sys
_D3 = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _D3)
if "--" not in sys.argv:                                    # plain Python: light groups -> picture
    import numpy as np
    from PIL import Image
    import bergama_unreal_tone_v1 as U
    import bergama_block_tone_v1 as T
    D = os.path.join(T.ROOT, "output", "bergama_octane", "house")
    Y = np.array([.2126, .7152, .0722])
    for k in sys.argv[2:]:
        s = 0
        for g, share, c in (("sun", .45, (1.12, 1.0, .82)), ("sky", .55, (1.0, 1.0, 1.0))):
            a = np.load(os.path.join(D, "face_%s_%s.npy" % (k, g)))[..., :3].astype(float)
            s = s + a / (a @ Y).mean() * share * np.array(c)
        s *= .26 / np.exp(np.log(np.maximum(s @ Y, 1e-6)).mean())
        p = U.picture(s, 6.2, 6000.0, (.90, 1.08, 1.0, 1.0, 1.0), 1600, .3, 0.0)
        Image.fromarray((np.clip(p, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(D, "face_%s.png" % k)); print("face_%s.png" % k, s.shape)
    sys.exit()
PART_ = os.environ.get("BGA_PART")                         # 1: hand (left) and trousers at the knee (right) of the new person instead of the heads
VEIL = os.environ.get("BGA_VEIL")                          # folder with the old entries: heads as small as in the cafe picture before bright green, 64 samples, seen from the side; a veil of loose hairs only shows there
FOLDER, *KEYS = sys.argv[sys.argv.index("--") + 1:]
_ARGV, sys.argv = sys.argv, sys.argv[:1] + ["--", "n6_cafe_lib", "test"]
_H = open(os.path.join(_D3, "bergama_octane_house_v2.py"), encoding="utf-8").read()
exec(compile(_H[:_H.index("\ntry:\n    main()")], "bergama_octane_house_v2.py", "exec"), globals())
sys.argv = _ARGV


def bust(M, prefix, x, look, turn=-70):
    """head and shoulders of one person at x, the gaze towards the camera and 20 degrees past it -> height of the head's top"""
    with bpy.data.libraries.load(os.path.join(LIB.dir, M["file"])) as (a, b):
        b.objects = a.objects
    o = b.objects[0]
    bpy.context.scene.collection.objects.link(o)
    for i, (n, m) in enumerate(M["materials"].items()):
        o.data.materials[i] = LIB.material(prefix + n, m)
    LIB.weave(o.data, list(M["materials"].items()))
    co = np.array([v.co[:] for v in o.data.vertices])
    top = co[:, 2].max(); c = co[co[:, 2] > top - .12].mean(0)      # middle of the skull
    import bmesh
    b = bmesh.new(); b.from_mesh(o.data)
    bmesh.ops.delete(b, geom=[v for v in b.verts if v.co.z < top - .50 or math.hypot(v.co.x - c[0], v.co.y - c[1]) > .34], context="VERTS")
    b.to_mesh(o.data); b.free()
    R = Matrix.Rotation(math.radians(turn - (90 + look)), 4, "Z")
    o.matrix_world = Matrix.Translation((x, 0, 1.6)) @ R @ Matrix.Translation((-c[0], -c[1], -top))
    return o


def piece(M, prefix, x, low, turn=-35):
    """a box round the hand that reaches furthest forward, or round the knees"""
    import bmesh
    with bpy.data.libraries.load(os.path.join(LIB.dir, M["file"])) as (a, b):
        b.objects = a.objects
    o = b.objects[0]; me = o.data
    bpy.context.scene.collection.objects.link(o)
    names = list(M["materials"])
    for i, (n, m) in enumerate(M["materials"].items()):
        me.materials[i] = LIB.material(prefix + n, m)
    LIB.weave(me, list(M["materials"].items()))
    me.transform(Matrix.Rotation(math.radians(turn - 180), 4, "Z"))      # from +y to the camera, a little aside
    want = {i for i, n in enumerate(names) if (any(q in n for q in ("jeans", "chinos", "pants")) if low else n.endswith("|body_7"))}
    v = np.array(sorted({v for p in me.polygons if p.material_index in want for v in p.vertices}))
    q = np.array([k.co[:] for k in me.vertices])[v]
    c = q[np.argsort(q[:, 1])[:max(len(q) // (6 if low else 12), 1)]].mean(0)      # the camera stands at -y
    b = bmesh.new(); b.from_mesh(me)
    bmesh.ops.delete(b, geom=[k for k in b.verts if abs(k.co.x - c[0]) > .22 or abs(k.co.z - c[2]) > .27], context="VERTS")
    b.to_mesh(me); b.free()
    o.matrix_world = Matrix.Translation((x - c[0], -c[1], 1.44 - c[2]))
    return o


def face_main():
    global BL, LIB, V
    bpy.ops.wm.read_homefile(use_empty=True)
    import addon_utils
    if not addon_utils.check("octane")[1]:
        addon_utils.enable("octane")
    BL = borrow("bergama_octane_blocks_v5.py", "\ntry:\n", ("i1_lawn_seats", "build"))
    LIB = LL.Lib(KIT_DIR, BL["tree"], BL["pic"], BL["plain"], log)
    BL["LIB"] = LIB
    sc = bpy.context.scene
    V.update(fill=0, seen=None, life="", sun=(222.0, 32.0))
    k, _ = camera(sc)
    c = sc.camera
    c.location, c.rotation_euler = (0, -2.1, 1.44), (math.pi / 2, 0, 0)
    c.data.lens, c.data.shift_y = 85.0, 0.0
    bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 1.6, 1.4), rotation=(math.pi / 2, 0, 0))
    bpy.context.object.data.materials.append(BL["plain"]("wall", srgb_lin("8FC75A" if VEIL else "9C9488"), .9, 0))
    lights(dict(rooms=[]), (0, 0, 1.4))
    if VEIL:
        c.location = (0, -5.0, 1.44)
        o = bpy.context.scene.objects["Plane"]; o.location.y, o.scale = 3.0, (2, 2, 2)
    LOOK_ = {"job_caf_front_w": 45, "job_caf_front_m": -45, "job_caf_tray": 10, "job_caf_guest": 0}
    for key in KEYS:
        new = json.load(open(os.path.join(FOLDER, key + ".json"), encoding="utf-8"))["kit"]
        if VEIL:                                            # old | new from the side, old | new from behind
            old = json.load(open(os.path.join(VEIL, key + ".json"), encoding="utf-8"))["kit"]
            O = [bust(M, p, x, LOOK_[key], t) for M, p, x, t in ((old, "job_old_", -.78, 0), (new, "", -.26, 0), (old, "job_old_", .26, 125), (new, "", .78, 125))]
        elif PART_:
            O = [piece(new, "", -.23, False), piece(new, "", .23, True)]
        else:
            O = [bust(LIB.kit[key], "old_", -.23, LOOK_[key]) if key in LIB.kit else bust(new, "", -.23, LOOK_[key], 0), bust(new, "", .23, LOOK_[key])]      # nobody old: the new one from the side
        for g in ("sun", "sky"):
            for h, L in SOCK.items():
                for q, v in L:
                    q.default_value = v if h == g else 0.0
            R.raw(sc, os.path.join(OUT, "face_%s_%s" % (key, g)), *((800, 300, 64) if VEIL else (1200, 750, 160)), k, True, log)
        for o in O:
            bpy.data.objects.remove(o)


if __name__ == "__main__":
    try:
        face_main()
    except Exception:
        import traceback
        log("FLAG stopped: " + traceback.format_exc())
    open(os.path.join(OUT, "face_%s.txt" % KEYS[0]), "w", encoding="utf-8").write("\n".join(LOG))
