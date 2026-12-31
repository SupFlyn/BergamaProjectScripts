# -*- coding: utf-8 -*-
"""Bergama: hands that hold, and work clothes with clean edges (Aras 31 Dec 2026: "Hands are especially awful", "many other drawing artifacts there is").  v1.  Runs inside bergama_people_jobs_v1.py, after bergama_people_autopose_v1.py
Works when no line has FLAG: every finger ends less than 1.5 cm from the tool it holds."""
HOLD = {}                                                   # key -> {"L": point, "R": point}: middle of the tool in the hand
SHAPE = dict(index=(10, 20, 12), middle=(16, 26, 15), ring=(22, 32, 18), pinky=(28, 36, 20))      # degrees of a quiet open hand, more to the little finger
PINCH = dict(index=(34, 42, 18), middle=(38, 46, 22), ring=(34, 50, 28), pinky=(30, 50, 30))      # thumb and two fingers at a stalk


def bend(P, s, palm, amount=1.0, pinch=False):
    """fingers one by one instead of all alike"""
    h = P.at("hand." + s)
    d = (P.at("f_middle.01." + s) - h).normalized()
    q = Vector(palm); q = (q - d * q.dot(d)).normalized()
    for f, A in (PINCH if pinch else SHAPE).items():
        for j, a in zip(("01", "02", "03"), A):
            P.turn("f_%s.%s.%s" % (f, j, s), Matrix.Rotation(math.radians(a * (1 if pinch else amount)), 3, d.cross(q)))
    if pinch:
        tip = (P.b["f_index.03." + s].tail + P.b["f_middle.03." + s].tail) / 2
        P.aim("thumb.01." + s, "thumb.02." + s, P.at("thumb.01." + s).lerp(tip, .6) + q * .012)
        P.aim("thumb.02." + s, "thumb.03." + s, tip)
    else:                                                   # the thumb falls a little towards the palm
        for n, c in (("thumb.01.", "thumb.02."), ("thumb.02.", "thumb.03.")):
            a, b = P.at(n + s), P.at(c + s)
            P.aim(n + s, c + s, b + q * (b - a).length * .28)


def wrap(P, s, C_, axis, r):
    """closes fingers and thumb of hand s round a stick or cup of radius r -> largest gap in metres"""
    axis = Vector(axis).normalized()
    flat_ = lambda v: v - axis * v.dot(axis)
    worst = 0
    chains = [["f_%s.%s.%s" % (f, j, s) for j in ("01", "02", "03")] for f in ("index", "middle", "ring", "pinky")] + [["thumb.02." + s, "thumb.03." + s]]
    for ch in chains:
        for i, n in enumerate(ch):
            bpy.context.view_layer.update()
            J, T_ = P.b[n].head.copy(), P.b[n].tail.copy()
            v = T_ - J

            def far(q):
                return flat_(J + Matrix.Rotation(q, 3, axis) @ v - C_).length
            sgn = 1 if far(.05) < far(-.05) else -1
            goal = r + (.011 if i < len(ch) - 1 else .008)
            q = next((k * .02 for k in range(0, 70) if far(sgn * k * .02) <= goal), None)
            if q is None:
                q = min((k * .02 for k in range(0, 70)), key=lambda k: far(sgn * k))
            P.turn(n, Matrix.Rotation(sgn * q, 3, axis))
        bpy.context.view_layer.update()
        worst = max(worst, flat_(P.b[ch[-1]].tail - C_).length - r)
    return worst


def grip(P, s, axis, r, d, palm):
    """hand s round a stick: palm on it, fingers across it -> middle of the stick in the hand, largest gap"""
    a = Vector(axis).normalized()
    n = Vector(palm); n = (n - a * n.dot(a)).normalized()
    f = a.cross(n)
    if f.dot(Vector(d)) < 0:
        f = -f
    flat(P, s)
    P.hand(s, f, n, 0)
    c = P.at("hand." + s).lerp(P.at("f_middle.01." + s), .86) + n * (r + .020)
    P.aim("thumb.01." + s, "thumb.02." + s, P.at("thumb.01." + s) + n * .8 + f * .3)
    return c, wrap(P, s, c, a, r)


def held_tools(key, P, act, look):
    """closes the hands round the tools of this person; look = {"L": (finger direction, palm)}"""
    H, gap = {}, 0
    if act in ("rake", "broom"):
        mid = lambda s: P.at("hand." + s).lerp(P.at("f_middle.01." + s), .86)
        a = (mid("L") - mid("R")).normalized()
        for _ in range(4):                                  # both hands on one straight pole
            for s in "RL":
                H[s], g = grip(P, s, a, .014, *look[s]); gap = max(gap, g) if _ == 3 else 0
            a = (H["L"] - H["R"]).normalized()
    elif act == "prune":
        for _ in range(4):
            c = {s: H.get(s) or P.at("hand." + s) for s in "LR"}
            m = (c["L"] + c["R"]) / 2 + Vector((0, -.16, .17))
            for s in "RL":
                H[s], g = grip(P, s, m - c[s], .012, *look[s]); gap = max(gap, g) if _ == 3 else 0
    elif act == "sickle":
        H["R"], gap = grip(P, "R", (.35, -.9, 0), .014, *look["R"])
        H["L"], g = grip(P, "L", (0, 0, 1), .018, *look["L"]); gap = max(gap, g)      # a bunch of reed
    elif act == "pipette":
        H["R"], gap = grip(P, "R", (0, 0, 1), .011, *look["R"])
        H["L"], g = grip(P, "L", (0, 0, 1), .009, *look["L"]); gap = max(gap, g)
    elif act == "sample":
        H["R"], gap = grip(P, "R", (0, 0, 1), .035, *look["R"])
    HOLD[key] = {s: P.r.matrix_world @ c for s, c in H.items()}
    if gap > .015:
        log("FLAG", key, "a finger stands %.3f m off its tool" % gap)
    return round(gap, 3)


def shell(name, srcs, field, off, skin, hexa, rough=.7, press=.004):
    """the outside of clothes once more, a little further out, where field(point, share of the arm) > 0; the edge follows field = 0 exactly, no steps along the faces.  The cloth below is pressed in by press, so nothing comes through"""
    V, F = [], []
    for o in srcs:
        me, w = o.data, weights(o, ARM)
        me.update()
        P, nor = [v.co.copy() for v in me.vertices], [v.normal.copy() for v in me.vertices]
        G = [field(p, float(q)) for p, q in zip(P, w)]
        ids, used = {}, set()

        def vert(i, j=None):
            k = i if j is None else (min(i, j), max(i, j))
            if k not in ids:
                ids[k] = len(V)
                if j is None:
                    V.append(P[i] + nor[i] * off)
                else:
                    i, j = k
                    t = G[i] / (G[i] - G[j])
                    V.append(P[i].lerp(P[j], t) + nor[i].lerp(nor[j], t).normalized() * off)
            return ids[k]
        for p in me.polygons:
            v = list(p.vertices)
            if max(G[i] for i in v) <= 0:
                continue
            if skin:
                q = skin.find_nearest(p.center)
                if q[0] is not None and q[3] < .025 and q[1].dot(p.normal) < -.25:      # the inner side of the cloth; farther off the skin is hidden and its nearest piece says nothing (holes on the shoulders, first test)
                    continue
            f = []
            for i, j in zip(v, v[1:] + v[:1]):
                if G[i] > 0:
                    f.append(vert(i)); used.add(i)
                if (G[i] > 0) != (G[j] > 0):
                    f.append(vert(i, j))
            if len(f) > 2:
                F.append(tuple(f))
        for i in used:
            me.vertices[i].co = P[i] - nor[i] * press
        me.update()
    if not F:
        log("FLAG no shell for", name)
        return []
    out = body(name, V, F, hexa, rough)
    if tris(out[2].data) > 24000:
        thin(out[2], 24000)
    out[2].data.shade_smooth()
    return [out]
