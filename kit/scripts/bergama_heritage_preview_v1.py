# -*- coding: utf-8 -*-
"""Check pictures of bergama_heritage_buildings_v1.py without Archicad. python3 bergama_heritage_preview_v1.py KEY OUT.json  (numpy, mapbox_earcut)"""
import json, math, sys
import numpy as np
import bergama_heritage_mesh_v1 as HM
import bergama_heritage_v6d as H
import bergama_heritage_native_v1 as NV
import bergama_heritage_buildings_v1 as B
HM.KEY.update({n: k for k, (n, _) in NV.SURF.items()})


def tris(m):
    out = []
    for i in m.items:
        k = i["kind"]
        o0 = (i.get("p") or i.get("c") or i.get("a") or (i.get("poly") or [None])[0]) if k != "part" else None
        g = i["g"] if k == "part" else H.G(*o0)
        if k == "wall":
            L = math.dist(i["p"], i["q"])
            g.face(i["p"], i["q"], i["t"], i["top"] or [(0, i["z0"]), (L, i["z0"]), (L, i["z1"]), (0, i["z1"])], [[(a, max(z, i["z0"] + .001)) for a, z in o] for o in i["ops"]], i["mat"])
        elif k == "slab":
            g.flat(i["poly"], i["ztop"] - i["t"], i["t"], i["mat"], i["holes"])
        elif k == "column":
            c, s = math.cos(i["ang"]), math.sin(i["ang"])
            q = [(x * i["w"] / 2, y * i["d"] / 2) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            g.flat([(i["c"][0] + x * c - y * s, i["c"][1] + x * s + y * c) for x, y in q], i["z0"], i["z1"] - i["z0"], i["mat"])
        elif k == "dome":
            pr = [(r, i["z0"] + z) for r, z in NV.cap(i["r"], i["h"])]
            g.rev(i["c"], pr, i["mat"], i["seg"])
        elif k == "vault":
            pr = [(-x, z) for x, z in NV.cap(i["half"], i["rise"], 8)] + [(x, z) for x, z in NV.cap(i["half"], i["rise"], 8)][::-1][1:]
            L = math.dist(i["a"], i["b"])
            for (x0, z0), (x1, z1) in zip(pr, pr[1:]):
                q = lambda s, x: H.along(i["a"], i["b"], s, -x)
                T = [[*q(0, x0), i["z0"] + z0], [*q(L, x0), i["z0"] + z0], [*q(L, x1), i["z0"] + z1], [*q(0, x1), i["z0"] + z1]]
                out.append((np.array([[T[0], T[1], T[2]], [T[0], T[2], T[3]]]), i["mat"]))
            continue
        elif k == "bridge":
            e = (i["a"][0] + i["u"][0], i["a"][1] + i["u"][1])
            g.face(i["a"], e, i["w"], i["prof"], i["holes"], i["mat"])
        elif k == "roof":
            from mapbox_earcut import triangulate_float64
            rings = [i["poly"]] + i["holes"]
            p = np.array([q for r in rings for q in r], float)
            f = triangulate_float64(p, np.cumsum([len(r) for r in rings]).astype(np.uint32)).reshape(-1, 3)
            a, b = i["piv"]
            L = math.dist(a, b)
            n = (-(b[1] - a[1]) / L, (b[0] - a[0]) / L)
            z = i["level"] + ((p[:, 0] - a[0]) * n[0] + (p[:, 1] - a[1]) * n[1]) * math.tan(i["ang"])
            lo = np.c_[p, z]
            hi = np.c_[p, z + i["t"] / math.cos(i["ang"])]
            out += [(lo[f], i["mat"]), (hi[f], i["mat"])]
            for r0 in np.split(np.arange(len(p)), np.cumsum([len(r) for r in rings])[:-1]):
                r1 = np.roll(r0, -1)
                out.append((np.concatenate([np.stack([lo[r0], lo[r1], hi[r1]], 1), np.stack([lo[r0], hi[r1], hi[r0]], 1)]), i["mat"]))
            continue
        out += HM.mesh(g)
    return out


if __name__ == "__main__":
    m = B.BUILD[sys.argv[1]]()
    acc = {}
    for t, k in tris(m):
        acc.setdefault(k, []).append(t)
    o = np.concatenate([t for l in acc.values() for t in l]).reshape(-1, 3)
    c = (o.min(0) + o.max(0)) / 2
    json.dump({"box": [(o.min(0) - c).tolist(), (o.max(0) - c).tolist()], "c": c.tolist(),
               "m": [[NV.SURF[k][1], np.round(np.concatenate(l) - c, 3).ravel().tolist()] for k, l in acc.items()]}, open(sys.argv[2], "w"))
    print(m.name, len(m.items), "pieces; box", o.min(0).round(2), o.max(0).round(2))
