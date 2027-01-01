"""Bergama: wooden decks as real separate boards, one shared piece for all renders (Aras 1 Jan 2027: "make the wooden pavement over here more 3D just like real life outside wooden floor, right now it looks like a vinyl")
Run     python bergama_deck_boards_v1.py <scene.npz> [surface = timber] [out.npz]         scene.npz holds <surface>__v (points, metres, z up) and <surface>__t (triangles)
Writes  <scene>_deck.npz: b0, b1, b2 = boards in three tones, gap = the dark ground under them (each __v points, __t triangles, __u places in the wood picture, grain along the board), cut = numbers of the old flat triangles the boards replace
Boards 14 cm wide, 6 mm open joints, 28 mm thick, 4 mm worn edges, ends staggered, height up to 1.5 mm apart.  They lie across the long side of each deck.  Sizes and direction are our choice.  Benches and beams (under 2 m2 or narrower than 1 m) stay as they are."""
import math, sys
import numpy as np, shapely
from shapely import affinity
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
WIDE, JOINT, THICK, WORN, LONG, TILE = .140, .006, .028, .004, 3.0, 1.6      # metres; TILE = width of the wood picture


def groups(t, v):
    """triangles that share points lie in one deck"""
    _, k = np.unique(np.round(v[t].reshape(-1, 3), 3), axis=0, return_inverse=True)
    k = k.reshape(-1, 3); up = np.arange(k.max() + 1)
    while True:
        m = up[k].min(1); new = up.copy()
        for c in range(3):
            np.minimum.at(new, k[:, c], m)
        new = new[new]
        if (new == up).all():
            return up[k[:, 0]]
        up = new


def boards(v, t, seed=5):
    """-> {b0, b1, b2, gap: (points, triangles, places in the wood picture)}, numbers of the flat triangles replaced"""
    R, out, cut, n = np.random.default_rng(seed), {q: [[], [], 0, []] for q in ("b0", "b1", "b2", "gap")}, [], 0
    T = v[t].astype(float); nz = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(nz, axis=1)
    top = np.nonzero((nz[:, 2] > .985 * A) & (A > 1e-8))[0]

    def put(k, p, f):
        o = out[k]; o[3].append((p[:, :2] @ grain + R.random(2) * 9) / TILE if k != "gap" else p[:, :2]); o[0].append(p); o[1].append(np.array(f) + o[2]); o[2] += len(p)
    g = groups(t[top], v)
    for q in np.unique(g):
        ix = top[g == q]
        if A[ix].sum() / 2 < 2:
            continue
        P = T[ix].reshape(-1, 3); m = P.mean(0)
        a, b, c = np.linalg.lstsq(np.c_[P[:, :2] - m[:2], np.ones(len(P))], P[:, 2], rcond=None)[0]
        z = lambda x: a * (x[:, 0] - m[0]) + b * (x[:, 1] - m[1]) + c
        if np.abs(z(P) - P[:, 2]).max() > .02:               # not one plane
            continue
        area = unary_union([Polygon(w[:, :2]).buffer(.002, join_style=2) for w in T[ix]]).buffer(-.004, join_style=2)
        for part in getattr(area, "geoms", [area]):
            if part.area < 2 or part.buffer(-.5).is_empty:
                continue
            r = np.array(part.minimum_rotated_rectangle.exterior.coords); e = r[1:3] - r[:2]; e = e[np.argmax(np.linalg.norm(e, axis=1))]
            deg = math.degrees(math.atan2(e[1], e[0])); w = affinity.rotate(part, -deg, origin=(0, 0))      # long side along x, boards along y
            x0, y0, x1, y1 = w.bounds; shapely.prepare(w); cells = []
            for x in np.arange(x0, x1, WIDE + JOINT):
                y = y0 - LONG * R.random()
                while y < y1:
                    L = LONG * R.uniform(.8, 1.3); cells.append(box(x + JOINT / 2, y + .002, x + WIDE + JOINT / 2, y + L - .002)); y += L
            cells = np.array(cells); q_ = math.radians(deg); grain = np.array([[math.cos(q_), -math.sin(q_)], [math.sin(q_), math.cos(q_)]])      # across, along the board
            for h in shapely.intersection(cells[shapely.intersects(w, cells)], w):
                for h in getattr(h, "geoms", [h]):
                    if h.geom_type != "Polygon" or h.area < .002:
                        continue
                    h = affinity.rotate(shapely.orient_polygons(h.simplify(.002)), deg, origin=(0, 0))
                    p = np.array(h.exterior.coords)[:-1]; k = len(p); i = np.arange(k); j = (i + 1) % k
                    d, tone = R.uniform(-.0015, 0), "b%d" % R.choice(3, p=(.5, .25, .25))
                    if not h.interiors and h.convex_hull.area < h.area * 1.0005 and h.area > .01:
                        u = np.roll(p, -1, 0) - p; u /= np.linalg.norm(u, axis=1)[:, None]; no = np.c_[-u[:, 1], u[:, 0]]; s = no + np.roll(no, 1, 0)
                        s *= np.minimum(2 / (s ** 2).sum(1), 1.6)[:, None]      # inwards, square to both edges
                        rings = [np.c_[p, z(p) - THICK], np.c_[p, z(p) + d - WORN], np.c_[p + s * WORN, z(p) + d]]
                        f = [np.c_[i, j, j + k], np.c_[i, j + k, i + k], np.c_[i + k, j + k, j + 2 * k], np.c_[i + k, j + 2 * k, i + 2 * k], np.c_[np.full(k - 2, 2 * k), 2 * k + i[1:-1], 2 * k + i[2:]]]
                        put(tone, np.concatenate(rings), np.concatenate(f))
                    else:
                        for l in [h.exterior, *h.interiors]:
                            s = np.array(l.coords)[:-1]; k = len(s); i = np.arange(k); j = (i + 1) % k
                            put(tone, np.concatenate([np.c_[s, z(s) - THICK], np.c_[s, z(s) + d]]), np.concatenate([np.c_[i, j, j + k], np.c_[i, j + k, i + k]]))
                        for c_ in shapely.constrained_delaunay_triangles(h).geoms:
                            s = np.array(shapely.orient_polygons(c_).exterior.coords)[:3]; put(tone, np.c_[s, z(s) + d], [[0, 1, 2]])
                    n += 1
            for c_ in shapely.constrained_delaunay_triangles(part).geoms:
                s = np.array(shapely.orient_polygons(c_).exterior.coords)[:3]; put("gap", np.c_[s, z(s) - THICK + .001], [[0, 1, 2]])
            cut.append(ix[shapely.contains_xy(part.buffer(.01), T[ix].mean(1)[:, 0], T[ix].mean(1)[:, 1])])
    print("deck: %d boards in %d parts, %d flat triangles replaced" % (n, len(cut), sum(map(len, cut))))
    return {k: (np.concatenate(o[0]).astype(np.float32), np.concatenate(o[1]).astype(np.int32), np.concatenate(o[3]).astype(np.float32)) for k, o in out.items() if o[0]}, np.concatenate(cut) if cut else np.zeros(0, int)


if __name__ == "__main__":
    f, s = sys.argv[1], (sys.argv[2:] + ["timber"])[0]
    Z = np.load(f); B, c = boards(Z[s + "__v"], Z[s + "__t"])
    D = {"cut": c}
    for k, (v, t, u) in B.items():
        D[k + "__v"], D[k + "__t"], D[k + "__u"] = v, t, u
    o = sys.argv[3] if len(sys.argv) > 3 else f[:-4] + "_deck.npz"
    np.savez_compressed(o, **D); print("written", o)
