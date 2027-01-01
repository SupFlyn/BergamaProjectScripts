"""bergama_people_silhouettes_v2.py: dark silhouettes of people at work for sections: recorded movements of real people (Microsoft Rocketbox, MIT) on Rocketbox figures, with the tool or object they use.

python bergama_people_silhouettes_v2.py --repo Microsoft-Rocketbox --jobs kit/Data/people_at_work.json --out kit/Data/cutouts/people_rb [NAME ...]
One job: "avatar", "anim" (file name without .max.fbx), "t" (0 to 1 in the recording); "upper": [anim, t] = upper body from another recording; "stride": the widest step;
"angles": as in v1 (90 = facing right); "props" (90 only): flat shapes, [x forward, z up] in metres, "at": "hands" | "R" | "L" | "floor" (floor: x from the hips).
Writes NAME_ANGLE.png (100 points per metre, cover only) and NAME.json with the height and where the hips stand. Needs the module bpy. Works when it prints one line for every figure."""
import argparse, json, math, os, sys
import bpy
import cv2
import numpy as np
from mathutils import Matrix, Vector
from PIL import Image

PX, FINE = 100, 6
STATIC, WALK = "Assets/Animations/all_animations_max_motextr_static/", "Assets/Animations/all_animations_max_motextr_xy/"


def world(arm, frame):
    bpy.context.scene.frame_set(frame)
    bpy.context.view_layer.update()
    return {b.name: arm.matrix_world @ b.matrix for b in arm.pose.bones}


def recording(repo, name, t, stride=False):
    """every bone of one moment, in world axes, turned so that the hips look to -y"""
    old = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.join(repo, (WALK if "_walk" in name else STATIC) + name + ".max.fbx"))
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE" and o not in old)
    f0, f1 = arm.animation_data.action.frame_range
    frame = int(f0 + (f1 - f0) * t)
    if stride:
        step = lambda f: (lambda w: (w["Bip01 L Foot"].translation - w["Bip01 R Foot"].translation).length)(world(arm, f))
        frame = max(range(int(f0) + 5, int(f1) - 4, 2), key=step)
    w = world(arm, frame)
    b = arm.data.bones
    leg = (b["Bip01 L Thigh"].head_local - b["Bip01 L Calf"].head_local).length + (b["Bip01 L Calf"].head_local - b["Bip01 L Foot"].head_local).length
    d = w["Bip01 L Thigh"].translation - w["Bip01 R Thigh"].translation
    turn = Matrix.Rotation(-math.atan2(d.y, d.x), 4, "Z")
    return {k: turn @ m for k, m in w.items()}, leg


def figure(repo, j):
    """triangles (x, y, z; facing -y, hips over 0, feet on 0) and the hands"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    folder = os.path.join(repo, "Assets/Avatars", j["avatar"])
    bpy.ops.import_scene.fbx(filepath=os.path.join(folder, "Export", os.path.basename(folder) + ".fbx"))
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    if arm.animation_data:
        arm.animation_data_clear()
    for b in arm.data.bones:
        if b.name.startswith("Bip02"):
            b.name = "Bip01" + b.name[5:]
    b = arm.data.bones
    own = (b["Bip01 L Thigh"].head_local - b["Bip01 L Calf"].head_local).length + (b["Bip01 L Calf"].head_local - b["Bip01 L Foot"].head_local).length
    src, leg = recording(repo, j["anim"], j.get("t", 0.5), j.get("stride", False))
    if "upper" in j:
        up, _ = recording(repo, *j["upper"])
        lower = ("Pelvis", "Thigh", "Calf", "Foot", "Toe")
        src.update({k: m for k, m in up.items() if k != "Bip01" and not any(q in k for q in lower)})
    for p in sorted(arm.pose.bones, key=lambda p: len(p.parent_recursive)):
        if p.name not in src:
            continue
        m = (arm.matrix_world.to_quaternion().inverted() @ src[p.name].to_quaternion()).to_matrix().to_4x4()
        if p.parent is None:
            m.translation = arm.matrix_world.inverted() @ (src[p.name].translation * (own / leg))
        else:
            m.translation = (p.parent.matrix @ (p.parent.bone.matrix_local.inverted() @ p.bone.matrix_local)).translation
        p.matrix = m
        bpy.context.view_layer.update()
    deps, out = bpy.context.evaluated_depsgraph_get(), []
    tex = os.path.join(folder, "Textures")
    hair = [f for f in os.listdir(tex) if "opacity_color" in f.lower()] if os.path.isdir(tex) else []
    for o in meshes:
        me = o.evaluated_get(deps).to_mesh()
        me.calc_loop_triangles()
        v = np.array([tuple(o.matrix_world @ q.co) for q in me.vertices])
        k = np.array([t.vertices[:] for t in me.loop_triangles])
        t = v[k]
        see_through = [i for i, m in enumerate(o.data.materials) if m and "opacity" in m.name.lower()]
        if see_through and hair:
            a = np.asarray(Image.open(os.path.join(tex, hair[0])).convert("RGBA").getchannel("A"))
            uv = np.array([me.uv_layers[0].data[i].uv[:] for q in me.loop_triangles for i in q.loops]).reshape(-1, 3, 2).mean(1) % 1
            full = a[((1 - uv[:, 1]) * (a.shape[0] - 1)).astype(int), (uv[:, 0] * (a.shape[1] - 1)).astype(int)] > 100
            t = t[full | ~np.isin([q.material_index for q in me.loop_triangles], see_through)]
        out.append(t)
    t = np.concatenate(out)
    at = {k: np.array(arm.matrix_world @ arm.pose.bones["Bip01 " + k].head) for k in ("Pelvis", "L Hand", "R Hand", "L Finger2", "R Finger2")}
    o = np.array([at["Pelvis"][0], at["Pelvis"][1], t[..., 2].min()])
    return t - o, {k: v - o for k, v in at.items()}


def silhouette(t, angle, flat=()):
    """cover as a grey picture, height and the place of the hips"""
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    x, z = t[..., 0] * c - t[..., 1] * s, t[..., 2]
    x0 = min([x.min()] + [q[:, 0].min() for q in flat])
    x1 = max([x.max()] + [q[:, 0].max() for q in flat])
    z1 = max([z.max()] + [q[:, 1].max() for q in flat])
    w, h = math.ceil((x1 - x0) * PX), math.ceil(z1 * PX)
    im = np.zeros((h * FINE, w * FINE), np.uint8)
    place = lambda a, b: np.round(np.stack([(a - x0) * PX * FINE, (h - b * PX) * FINE], -1)).astype(np.int32)
    for q in place(x, z):
        cv2.fillConvexPoly(im, q, 255)
    for q in flat:
        cv2.fillPoly(im, [place(q[:, 0], q[:, 1])], 255)
    return cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA), {"h_m": h / PX, "hips_m": round(float(-x0), 3)}


def main():
    p = argparse.ArgumentParser()
    for k in ("--repo", "--jobs", "--out"):
        p.add_argument(k, required=True)
    p.add_argument("names", nargs="*")
    a = p.parse_args()
    jobs = json.load(open(a.jobs, encoding="utf-8"))["people"]
    os.makedirs(a.out, exist_ok=True)
    for n in a.names or jobs:
        j = jobs[n]
        t, hand = figure(a.repo, j)
        side = {k[0]: np.array([-v[1], v[2]]) for k, v in hand.items() if "Finger2" in k}            # the hand seen from the side: forward, up
        where = {"hands": (side["L"] + side["R"]) / 2, "L": side["L"], "R": side["R"], "floor": np.zeros(2)}
        flat = [np.array(q["shape"], float) + where[q.get("at", "floor")] for q in j.get("props", [])]
        info = {}
        for angle in j.get("angles", [90]):
            im, info[str(angle)] = silhouette(t, angle, flat if angle == 90 else ())
            im = Image.fromarray(im)
            Image.merge("LA", (Image.new("L", im.size, 0), im)).save(os.path.join(a.out, "%s_%d.png" % (n, angle)))
        json.dump(info, open(os.path.join(a.out, n + ".json"), "w"))
        print(n, "hands L %.2f %.2f  R %.2f %.2f" % (*side["L"], *side["R"]), info, flush=True)


if __name__ == "__main__":
    main()
