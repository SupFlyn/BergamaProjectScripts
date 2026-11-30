import sys, json, time, numpy as np
from PIL import Image
sys.path.insert(0, '/home/user/bergamaprojectscripts/kit/scripts')
from bergama_picturetrace_v1_2 import contour_polys
import shapely
S = 4.0
tiles = [np.array(Image.open(f'tile_{i}.png').convert('RGBA'))[:, :, 3] for i in range(8)]
h = min(t.shape[0] for t in tiles)
A = np.concatenate([t[:h] for t in tiles], axis=1)
print(A.shape, (A > 128).mean())
t0 = time.time(); P = contour_polys(A, 128); print(len(P), 'faces', round(time.time() - t0), 's')
out = []
for g in P:
    g = shapely.affinity.scale(g, 1 / S, 1 / S, origin=(0, 0))   # pixel -> svg units (pixel centre +0.5 handled: x=j-0.5+t... )
    g = shapely.affinity.translate(g, 0.5 / S, 0.5 / S)
    g = g.simplify(0.02, preserve_topology=True)                 # 0.02 u = 9 mm
    m2 = g.area / 2.1887 ** 2
    thin = g.buffer(-0.25 * 2.1887).is_empty                        # narrower than 0.5 m
    out.append((g, m2, thin))
keep = [o for o in out if o[1] >= 2.0 and not o[2]]
print('kept', len(keep), 'area m2', round(sum(o[1] for o in keep)), 'dropped', [(round(o[1], 1), o[2]) for o in out if o not in keep][:20])
J = {"src": "iskeletas.svg (Aras 30 Nov 2026 12:09 UTC)", "md5": "04afda944b8e182c7338c861168cc7a2",
     "viewBox": [0, 0, 6345.5120632, 751.9089037], "units": "svg units of iskeletas.svg (y down)",
     "method": "Chromium render at 4 px/unit, alpha >= 128, marching squares (PictureTrace v1.2 contour_polys), simplify 0.02 u",
     "rings": [{"ext": [[round(x, 3), round(y, 3)] for x, y in g.exterior.coords],
                "holes": [[[round(x, 3), round(y, 3)] for x, y in r.coords] for r in g.interiors],
                "m2_at_2.1887u_per_m": round(m2, 1)} for g, m2, _ in keep]}
json.dump(J, open('iskeletas_rings.json', 'w'))
print('verts', sum(len(r['ext']) for r in J['rings']))
