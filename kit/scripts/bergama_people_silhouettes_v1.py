"""bergama_people_silhouettes_v1.py: dark silhouettes for sections out of the posed 3D people (Microsoft Rocketbox, MIT), each seen from four sides.

python bergama_people_silhouettes_v1.py --people DIR/ue5_people_2026-12-24/people --out kit/Data/cutouts/people_rb [NAME ...]
Writes NAME_ANGLE.png (100 points per metre, cover only; 0 = from the front, 90 = facing right) and NAME.json with the height and where the hips stand.
Works when it prints 4 pictures for every figure."""
import argparse, json, math, os
import cv2
import numpy as np
import trimesh
from PIL import Image

PX, FINE = 100, 6
LEFT_OUT = ("rb_stand_f02", "rb_child_stand_f02", "rb_walk_m03")    # headscarves (Aras, 25 Dec 2026) and a hood


def triangles(path):
    """all triangles in metres, y up; hair whose picture is transparent there is left out"""
    scene, out = trimesh.load(path), []
    for node in scene.graph.nodes_geometry:
        M, name = scene.graph[node]
        g = scene.geometry[name]
        t = trimesh.transform_points(g.vertices, M)[g.faces]
        im = getattr(getattr(g.visual, "material", None), "baseColorTexture", None)
        if im is not None and "A" in im.getbands():
            a, uv = np.asarray(im.getchannel("A")), np.asarray(g.visual.uv)[g.faces].mean(1) % 1
            t = t[a[((1 - uv[:, 1]) * (a.shape[0] - 1)).astype(int), (uv[:, 0] * (a.shape[1] - 1)).astype(int)] > 100]
        out.append(t)
    return np.concatenate(out)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--people", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("names", nargs="*")
    a = p.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for n in a.names or sorted(q for q in os.listdir(a.people) if q.startswith("rb_")):
        if n in LEFT_OUT:
            continue
        T, info = triangles(os.path.join(a.people, n, n + ".glb")), {}
        for ang in (0, 40, 90, 130):
            c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            x, y = T[..., 0] * c + T[..., 2] * s, T[..., 1]
            w, h = math.ceil((x.max() - x.min()) * PX), math.ceil(y.max() * PX)
            im = np.zeros((h * FINE, w * FINE), np.uint8)
            for t in np.round(np.stack([(x - x.min()) * PX * FINE, (h - y * PX) * FINE], -1)).astype(np.int32):
                cv2.fillConvexPoly(im, t, 255)
            im = Image.fromarray(cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA))
            Image.merge("LA", (Image.new("L", im.size, 0), im)).save(os.path.join(a.out, "%s_%d.png" % (n[3:], ang)))
            info[str(ang)] = {"h_m": h / PX, "hips_m": round(float(-x.min()), 3)}
        json.dump(info, open(os.path.join(a.out, n[3:] + ".json"), "w"))
        print(n[3:], len(info), "pictures")


if __name__ == "__main__":
    main()
