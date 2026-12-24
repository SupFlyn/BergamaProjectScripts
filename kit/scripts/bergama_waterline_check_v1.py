"""Bergama: lists model faults along the river's water line in the site model round a building.  v1, 24 Dec 2026   (reads only, no Unreal, no Archicad)

python bergama_waterline_check_v1.py hub begum_paved
reads <key>_site_clean.glb and <key>.rooms.json (offset); writes output/bergama_ue5/waterline_check_<key>.csv with survey positions
Four faults, on a 0.25 m grid:
  ground through water   ground higher than the water, inside the water and at least EDGE away from its edge
  water ends in the air  at the edge of the water the ground just outside lies more than AIR under the water
  no ground under water  water with nothing under it
  facet out of line      a ground facet of FACET m2 or more, closer than NEAR to the water line, turned more than TURN deg against the ground round it
The limits are working limits of this list. A listed facet is a place to look at, not yet a proven fault: real walls and steps are listed too."""
import csv, json, math, os, sys
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bergama_ue5_people_v1 import tris, IFC
from bergama_rail_check_v2 import sample, PLACE, OUT

C, EDGE, AIR, NEAR, FACET, TURN, MIN = 0.25, 0.5, 0.10, 1.0, 1.0, 35.0, 0.5          # MIN = smallest patch, m2
NOBED = ("water", "boulder", "canopy", "street", "envelope")


def check(key):
    D = tris(os.path.join(IFC, key + "_site_clean.glb"))
    off = json.load(open(os.path.join(IFC, key + ".rooms.json"), encoding="utf-8"))["offset"]
    E, N, SEA, deg = PLACE[key]
    t = math.radians(deg)
    survey = lambda x, y: (E + (x + off[0]) * math.cos(t) - (y + off[1]) * math.sin(t), N + (x + off[0]) * math.sin(t) + (y + off[1]) * math.cos(t))
    W = [T for n, T in D.items() if "water" in n.lower() and "OBJECT" not in n]
    G = [T for n, T in D.items() if not any(w in n.lower() for w in NOBED)]
    if not W:
        return print(key + ": FLAG no water surface in the model")
    A = np.vstack([T.reshape(-1, 3) for T in W])
    x0, y0 = A[:, 0].min() - 5, A[:, 1].min() - 5
    nx, ny = int((A[:, 0].max() + 5 - x0) / C) + 1, int((A[:, 1].max() + 5 - y0) / C) + 1

    def top(parts, cap=None):                                  # highest surface per cell; cap: only what lies under it
        z = np.full((nx, ny), -999.0)
        for T in parts:
            T = T[(T[..., 0].max(1) > x0) & (T[..., 0].min(1) < x0 + nx * C) & (T[..., 1].max(1) > y0) & (T[..., 1].min(1) < y0 + ny * C)]
            T = T[np.abs(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2]) > 1e-6]
            for P in sample(T, C * 0.6) if len(T) else ():
                i, j = ((P[:, 0] - x0) / C).astype(int), ((P[:, 1] - y0) / C).astype(int)
                ok = (P[:, 0] >= x0) & (P[:, 1] >= y0) & (i < nx) & (j < ny)
                i, j, h = i[ok], j[ok], P[ok, 2]
                if cap is not None:
                    q = h < cap[i, j]
                    i, j, h = i[q], j[q], h[q]
                np.maximum.at(z, (i, j), h)
        return z

    zw = top(W)
    wet = zw > -900
    near = nd.distance_transform_edt(~wet, return_distances=False, return_indices=True)
    zn = zw[near[0], near[1]]                                  # water level of the nearest water cell
    zg = top(G, zn + 1.5)                                      # decks, bridges and roofs more than 1.5 m above the water are left out
    inside = nd.distance_transform_edt(wet) * C
    outside = nd.distance_transform_edt(~wet) * C
    rows = []

    def patches(mask, kind, val, unit):
        lab, n = nd.label(mask, np.ones((3, 3)))
        for k, sl in enumerate(nd.find_objects(lab), 1):
            m = lab[sl] == k
            size = m.sum() * (C if unit == "m" else C * C)
            if size < MIN:
                continue
            i, j = np.nonzero(m)
            v, c = val[sl][m], len(i) // 2
            i, j = i[c] + sl[0].start, j[c] + sl[1].start      # a cell of the patch itself, not its centre of gravity
            e, no = survey(x0 + (i + .5) * C, y0 + (j + .5) * C)
            rows.append((kind, round(float(size), 2), unit, round(float(np.median(v)), 2), round(float(v.max()), 2), round(e, 1), round(no, 1), round(float(zn[i, j]) + SEA, 2)))

    patches(wet & (zg > zw + 0.02) & (inside > EDGE), "ground through water", zg - zw, "m2")
    ring = (outside > 0) & (outside <= 1.5 * C)
    patches(ring & (zg > -900) & (zg < zn - AIR), "water ends in the air", zn - zg, "m")
    patches(wet & (zg < -900) & (inside > EDGE), "no ground under water", np.zeros_like(zw), "m2")

    T = np.vstack(G)
    c = T.mean(1)
    i, j = ((c[:, 0] - x0) / C).astype(int), ((c[:, 1] - y0) / C).astype(int)
    ok = (c[:, 0] >= x0) & (c[:, 1] >= y0) & (i < nx) & (j < ny)
    T, c, i, j = T[ok], c[ok], i[ok], j[ok]
    nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    nn *= np.where(nn[:, 2:] < 0, -1, 1)
    a = np.linalg.norm(nn, axis=1)
    k = (a > 1e-9) & (np.abs(c[:, 2] - zn[i, j]) < 1.5) & (np.minimum(np.where(wet[i, j], inside[i, j], 99), np.where(wet[i, j], 99, outside[i, j])) < 4)
    T, c, i, j, nn, a = T[k], c[k], i[k], j[k], nn[k], a[k]
    u = nn / a[:, None]
    line = np.where(wet[i, j], inside[i, j], outside[i, j]) < NEAR
    for q in np.nonzero(line & (a / 2 >= FACET))[0]:
        r = np.nonzero((np.abs(c[:, 0] - c[q, 0]) < 3) & (np.abs(c[:, 1] - c[q, 1]) < 3))[0]
        r = r[r != q]
        if not len(r):
            continue
        m = (u[r] * a[r, None]).sum(0)
        ang = math.degrees(math.acos(min(1.0, abs(float(u[q] @ m)) / max(float(np.linalg.norm(m)), 1e-9))))
        if ang > TURN:
            e, no = survey(c[q, 0], c[q, 1])
            rows.append(("facet out of line", round(float(a[q] / 2), 2), "m2", round(ang), round(ang), round(e, 1), round(no, 1), round(float(c[q, 2]) + SEA, 2)))

    rows.sort(key=lambda r: (r[0], -r[1]))
    f = os.path.join(OUT, "waterline_check_" + key + ".csv")
    with open(f, "w", newline="", encoding="utf-8-sig") as h:
        w = csv.writer(h)
        w.writerow(["fault", "size", "unit", "middle value (m or deg)", "largest value (m or deg)", "survey E", "survey N", "sea level m"])
        w.writerows(rows)
    print(f"{key}: water {wet.sum() * C * C:.0f} m2, {len(rows)} places -> {f}")
    for kind in sorted({r[0] for r in rows}):
        q = [r for r in rows if r[0] == kind]
        print(f"   {kind}: {len(q)} places, {sum(r[1] for r in q):.1f} {q[0][2]} together; largest:", *[r[1:] for r in q[:5]], sep="\n      ")


if __name__ == "__main__":
    for key in sys.argv[1:]:
        check(key)
