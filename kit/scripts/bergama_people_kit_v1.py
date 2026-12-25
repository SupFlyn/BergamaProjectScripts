# -*- coding: utf-8 -*-
"""Bergama: realistic people for the stream edge blocks (called by bergama_edge_scene_v1.py). v1, 25 Dec 2026
Source: 33 posed people of the Microsoft Rocketbox library (MIT licence), the same ones as in the building renders; here with one colour per triangle, so no picture files are needed.
Not used: figures with a scarf or a hood (Aras, 23 Dec) and the two in laboratory coats. Reads cached/edge_blocks/people_v2.pkl."""
import math, os, pickle
import numpy as np

WALKERS = {"M": ("rb_walk_m01", "rb_walk_m02", "rb_walk_m04"), "W": ("rb_walk_f01", "rb_walk_f02")}
STANDERS = {"M": ("rb_stand_m01", "rb_stand_m02", "rb_bench_standing_m02"), "W": ("rb_stand_f03", "rb_stand_f01")}
EDGE = {"M": ("rb_chair_m01", "rb_chair_m02", "rb_chair_m04", "rb_table_m04", "rb_chair_m03"), "W": ("rb_chair_f02", "rb_chair_f04", "rb_chair_f03", "rb_chair_f01")}      # hands on the lap or at the chin
TABLE = {"M": ("rb_table_m01", "rb_table_m02", "rb_table_m03", "rb_table_m05", "rb_table_m06"), "W": ("rb_table_f01", "rb_table_f05", "rb_table_f03", "rb_table_f04", "rb_table_f06", "rb_table_f02")}
KIDS = {"walk": ("rb_child_walk_m01", "rb_child_walk_f01"), "sit": ("rb_child_table_m02",)}
SEAT = {"rb_table_f02": .48}                                 # under the seat of the coat the height is set by hand; all others are measured
TOPS = ("8C9A93", "5C7A86", "B9A58A", "8B4A45", "C4B8A4", "70754C", "46525B", "B59E95", "A2B6B5", "6E7F8A")
LEGS = ("3B4250", "5B6470", "8A7D6B", "2F3336", "A79B88", "4C5A63")
# joints of the figures with free arms and legs (read off the meshes, metres; x > 0 = left): hip, knee, ankle, toe, shoulder, elbow, wrist, finger tips
RIDERS = {
    "rb_walk_m01": {1: ((.09, -.02, .92), (.09, -.17, .50), (.08, -.28, .12), (.08, -.48, .10), (.19, .03, 1.42), (.26, .10, 1.13), (.29, .17, .88), (.28, .20, .72)),
                    -1: ((-.09, .02, .92), (-.09, .14, .48), (-.07, .36, .15), (-.06, .24, .02), (-.19, .00, 1.42), (-.26, -.12, 1.14), (-.23, -.30, .95), (-.20, -.43, .85))},
    "rb_walk_m02": {1: ((.09, -.02, .92), (.09, -.15, .50), (.08, -.25, .13), (.09, -.44, .08), (.20, .03, 1.42), (.26, .06, 1.12), (.25, .00, .86), (.24, -.05, .72)),
                    -1: ((-.08, .03, .92), (-.08, .13, .48), (-.06, .31, .15), (-.05, .17, .02), (-.20, .00, 1.42), (-.29, -.08, 1.14), (-.32, -.27, .98), (-.31, -.40, .90))},
    "rb_stand_f01": {1: ((.07, .02, .90), (.08, .00, .49), (.10, .06, .09), (.11, -.08, .03), (.14, .04, 1.40), (.19, .05, 1.15), (.22, -.12, 1.26), (.26, -.27, 1.30)),
                     -1: ((-.09, .02, .90), (-.08, .03, .49), (-.09, .06, .09), (-.10, -.08, .03), (-.17, .04, 1.40), (-.22, .05, 1.13), (-.36, -.03, 1.20), (-.53, -.12, 1.23))},
    "rb_child_walk_f01": {1: ((.06, .01, .73), (.07, .06, .40), (.07, .27, .12), (.07, .19, .02), (.13, .00, 1.12), (.16, -.03, .90), (.15, -.08, .70), (.14, -.10, .60)),
                          -1: ((-.06, -.01, .73), (-.06, -.10, .40), (-.05, -.21, .08), (-.05, -.35, .06), (-.13, .02, 1.12), (-.16, .08, .90), (-.14, .12, .71), (-.13, .14, .60))},
    "rb_child_walk_m01": {1: ((.07, -.02, .72), (.07, -.13, .39), (.06, -.22, .10), (.06, -.38, .08), (.15, .02, 1.12), (.20, .08, .90), (.23, .13, .68), (.24, .16, .56)),
                          -1: ((-.07, .02, .72), (-.07, .12, .38), (-.05, .29, .13), (-.05, .19, .02), (-.15, .00, 1.12), (-.21, -.09, .90), (-.17, -.24, .74), (-.14, -.35, .66))}}

_K, _F = {}, {}
lin = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
lum = lambda c: c @ (.30, .59, .11)


def raw(name, work):
    if not _K:
        _K.update(pickle.load(open(os.path.join(work, "people_v2.pkl"), "rb")))
    return _K[name]


def _turn(a, b):
    """smallest rotation that brings direction a to b"""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    v, c = np.cross(a, b), a @ b
    if c < -.9999:
        return np.diag((1., -1., -1.))
    K = np.array([(0, -v[2], v[1]), (v[2], 0, -v[0]), (-v[1], v[0], 0)])
    return np.eye(3) + K + K @ K / (1 + c)


def _knee(A, B, l1, l2, pole):
    """middle joint of a two-part limb from A to B, bent towards pole; B is pulled in when it is out of reach"""
    d = B - A
    L = min(np.linalg.norm(d), (l1 + l2) * .995)
    u = d / np.linalg.norm(d)
    B = A + u * L
    x = (l1 * l1 - l2 * l2 + L * L) / (2 * L)
    p = np.asarray(pole, float) - (np.asarray(pole, float) @ u) * u
    return A + u * x + p / np.linalg.norm(p) * math.sqrt(max(0, l1 * l1 - x * x)), B


def posed(name, d, pose):
    """a figure with free limbs in a new pose. "ride:<crank angle>" on the bicycle of the scene script, "rail" forearms on a 1.10 m railing 0.33 m in front, "lawn" sitting on the grass, "knees" on the grass
    with the arms round the knees, "squat" crouching at the water. Origin: between the feet (rail, squat), under the hips (lawn, knees), under the bottom bracket (ride)"""
    J = {s: [np.array(q, float) for q in RIDERS[name][s]] for s in (1, -1)}
    mid = lambda i: (J[1][i] + J[-1][i]) / 2
    H0, S0 = mid(0), mid(4)
    top = d["V"][:, 2].max()
    k = top / 1.77
    kind, _, arg = pose.partition(":")
    v = lambda *q: np.array(q, float) * k
    phase = math.radians(float(arg or 0))
    if kind == "ride":                                       # hips, lean forward, ankle, foot, knees towards, wrist, elbows towards, hand
        T, lean, nod = np.array((0, .235, 1.075)), 20.0, .35
        ped = {s: np.array((s * .115, .08 - .155 * math.cos(phase + (s < 0) * math.pi), .29 + .155 * math.sin(phase + (s < 0) * math.pi))) for s in (1, -1)}      # crank 0.155 m
        P = {s: (ped[s] + (0, .085, .105), (0, -.155, -.065), (s * .10, -1, .3), np.array((s * .27, -.245, 1.03)), .07, (s * .8, .2, -.8), (0, -.10, -.05)) for s in (1, -1)}
    elif kind == "rail":
        T, lean, nod = np.array((0, .17, H0[2] - .035 * k)), 17.0, .6
        P = {s: (v(s * .10, .10 + .07 * s, .095), (s * .04, -.155, -.075), (s * .1, -1, 0), np.array((s * .13, -.31, 1.15)), 0, (s * .8, .2, -.6), (-s * .10, -.05, -.02)) for s in (1, -1)}
    elif kind == "lawn":
        T, lean, nod = v(0, 0, .115), -24.0, -.1
        P = {s: (v(s * .10, -.78 + (s > 0) * .24, .075), (s * .03, -.10, .13), (s * .15, -.2, 1), v(s * .27, .40, .10), 0, (s * .6, 1, 0), (s * .05, .10, -.05)) for s in (1, -1)}
    elif kind == "knees":
        T, lean, nod = v(0, 0, .115), 14.0, .5
        P = {s: (v(s * .09, -.50, .085), (s * .02, -.155, -.06), (s * .15, -.3, 1), v(s * .10, -.42, .33), 0, (s * 1, .2, -.3), (-s * .10, -.03, 0)) for s in (1, -1)}
    else:                                                    # squat
        T, lean, nod = v(0, .20, .30), 34.0, .3
        P = {s: (v(s * .11, .09, .105), (s * .05, -.15, -.075), (s * .45, -1, .35), v(s * .10 - .04, -.36, .33 - .10 * (s > 0)), 0, (s * .9, .1, -.3), (0, -.10, -.06)) for s in (1, -1)}
    Bs, Bt = [], []                                          # bones: (from, to, radius), new place: (from, rotation)
    a = math.radians(lean)
    Rt = _turn(S0 - H0, np.array((0, -math.sin(a), math.cos(a))))
    Bs.append((H0 + (0, 0, .03), S0 - (0, 0, .06), .155 * k)); Bt.append((T + Rt @ np.array((0, 0, .03)), Rt))
    Rh = _turn(S0 - H0, np.array((0, -math.sin(a * nod), math.cos(a * nod))))
    hx = float(np.median(d["V"][d["V"][:, 2] > top - .2][:, 0]))
    nk = np.array((hx, -.02, S0[2] + .10 * k))
    Bs.append((nk, np.array((hx, -.05, top - .08)), .11 * k)); Bt.append((T + Rt @ (nk - H0), Rh))
    for s in (1, -1):
        hip, kn, an, toe, sh, el, wr, fi = J[s]
        ank, foot, kp, wri, short, ep, hand = P[s]
        A = T + (hip - H0) * (1, 0, 0)
        k2, a2 = _knee(A, np.asarray(ank, float), np.linalg.norm(kn - hip), np.linalg.norm(an - kn), kp)
        Bs += [(hip - (0, 0, .05), kn, .088 * k), (kn, an, .062 * k), (an, toe, .05 * k)]
        R1 = _turn(kn - hip, k2 - A)
        Bt += [(A + R1 @ np.array((0, 0, -.05)), R1), (k2, _turn(an - kn, a2 - k2)), (a2, _turn(toe - an, np.array(foot, float)))]
        A = T + Rt @ (sh - H0)
        u = wri - A
        e2, w2 = _knee(A, wri - u / np.linalg.norm(u) * short, np.linalg.norm(el - sh), np.linalg.norm(wr - el), ep)
        Bs += [(sh, el, .058 * k), (el, wr, .046 * k), (wr, fi, .045 * k)]
        Bt += [(A, _turn(el - sh, e2 - A)), (e2, _turn(wr - el, w2 - e2)), (w2, _turn(fi - wr, np.array(hand, float)))]
    V, D = d["V"].astype(float), []
    for p, q, r in Bs:
        w = q - p
        t = np.clip((V - p) @ w / (w @ w), 0, 1)
        D.append(np.linalg.norm(V - p - t[:, None] * w, axis=1) / r)
    W = 1 / np.maximum(np.array(D), .15) ** 7
    W /= W.sum(0)
    U, N = np.zeros_like(V), np.zeros_like(V)
    for w, (p, _, _), (o, R) in zip(W, Bs, Bt):
        U += w[:, None] * ((V - p) @ R.T + o)
        N += w[:, None] * (d["N"] @ R.T)
    return dict(d, V=U, N=N / np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None])


def figure(name, work):
    """(mesh, parts, seat height): front = -y, feet on 0, metres"""
    if name not in _F:
        if "@" in name:                                      # "rb_walk_m01@lawn"
            n, pose = name.split("@")
            d = posed(n, raw(n, work), pose)
        else:
            d = dict(raw(name, work))
            d["V"] = d["V"] - (0, 0, min(0.0, float(np.percentile(d["V"][:, 2], .05))))
        base = raw(name.split("@")[0], work)
        V0, T, C, K = base["V"], base["T"], np.clip(d["C"], 0, 1).astype(float), d["K"]
        P = V0[T].mean(1)
        head = np.median(C[K == "head"][lum(C[K == "head"]) > np.percentile(lum(C[K == "head"]), 40)], 0)
        ch = lambda c: c / np.maximum(c.sum(-1, keepdims=True), 1e-6)
        skin = (K == "body") & (np.abs(ch(C) - ch(head)).sum(1) < .075) & (np.abs(lum(C) - lum(head)) < .26)
        s = V0[(np.abs(V0[:, 1]) < .12) & (np.abs(V0[:, 0]) < .22)]
        seat = SEAT.get(name, float(np.percentile(s[:, 2], .5))) if ("table" in name or "chair" in name) and "@" not in name else 0.0
        sit = seat > 0
        z, ax = P[:, 2], np.abs(P[:, 0])
        tall = V0[:, 2].max()
        waist = seat + .13 if sit else .54 * tall
        top = (z > waist) | (ax > .19 * tall / 1.75) & (z > (seat + .02 if sit else .38 * tall))
        shoe = z < .075 * (1 if sit or tall > 1.5 else .8)
        part = np.where(K != "body", "head", np.where(skin, "skin", np.where(shoe, "shoe", np.where(top, "top", "leg"))))
        _F[name] = (dict(d, C=C, part=part), seat)
    return _F[name]


class Cast:
    """chooses who plays which role; nobody twice with the same clothes in one block"""
    def __init__(self, work):
        self.work, self.n, self.used = work, {}, {}

    def pick(self, old, child):
        sex = "W" if old.startswith("Woman") else "M"
        if "@" in old:                                       # "Woman@lawn": one of the figures that can take a new pose
            L = [r for r in RIDERS if ("_f" in r) == (sex == "W") and ("child" in r) == bool(child)]
        elif child:
            L = KIDS["sit" if "Sitting" in old or old.endswith("table") else "walk"]
            if len(L) > 1:
                L = (L[1],) if sex == "W" else (L[0],)
        elif old.endswith("table"):
            L = TABLE[sex]
        elif "Sitting" in old:
            L = EDGE[sex]
        elif "Walking" in old or "Hurrying" in old:
            L = WALKERS[sex]
        else:
            L = STANDERS[sex]
        k = min(L, key=lambda q: (self.n.get(q, 0), L.index(q)))
        self.n[k] = self.n.get(k, 0) + 1
        return k + ("@" + old.split("@")[1] if "@" in old else ""), self.n[k] - 1                              # name, how often it was there already

    def dressed(self, name, again, col):
        """colours of the triangles: the first time the own clothes, a little calmer; later the clothes in colours of the project"""
        d, seat = figure(name, self.work)
        C, part = d["C"].copy(), d["part"]
        g = lum(C)[:, None]
        chroma = (C.max(1) - C.min(1))[:, None]
        C = g + (C - g) * np.where(np.isin(part, ("top", "leg"))[:, None], .75 / (1 + 1.6 * np.maximum(chroma - .25, 0)), .9)
        if again:
            for p, h in (("top", TOPS[(col[0] + again * 3) % 10]), ("leg", LEGS[(col[1] + again) % 6])):
                k = part == p
                if k.any():
                    m = max(.03, float(np.median(lum(C[k]))))
                    C[k] = np.clip(lin(h) * np.clip(g[k] / m, .45, 1.35), 0, 1)
        return d, np.clip(C, 0, 1), seat


def palette(bag, k=72, seed=1):
    """bag: list of (V, N, T, C) in place -> {hex name: (V, T, crease, None, N)} with at most k colours for the whole block"""
    from scipy.cluster.vq import kmeans2
    A = np.concatenate([c for _, _, _, c in bag]) ** .8
    r = np.random.default_rng(seed)
    S = A[r.choice(len(A), min(len(A), 40000), replace=False)]
    M = kmeans2(S, k, iter=12, seed=seed, minit="++")[0]
    from scipy.spatial import cKDTree
    L = cKDTree(M).query(A)[1]
    out, o = {}, 0
    parts = {}
    for V, N, T, C in bag:
        l = L[o:o + len(T)]
        o += len(T)
        for i in np.unique(l):
            t = T[l == i]
            u, v = np.unique(t, return_inverse=True)
            parts.setdefault(i, []).append((V[u], N[u], np.asarray(v).reshape(-1, 3)))
    for i, Q in parts.items():
        n = np.cumsum([0] + [len(v) for v, _, _ in Q])
        h = "".join("%02X" % int(round(255 * min(1, max(0, c)))) for c in M[i] ** 1.25)
        while "hex__%s_85" % h in out:
            h = "%06X" % (int(h, 16) ^ 1)
        out["hex__%s_85" % h] = (np.concatenate([v for v, _, _ in Q]), np.concatenate([t + b for (_, _, t), b in zip(Q, n)]), 0, None, np.concatenate([q for _, q, _ in Q]))
    return out
