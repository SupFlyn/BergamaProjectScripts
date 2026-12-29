# -*- coding: utf-8 -*-
"""Bergama heritage buildings, sizes for bergama_heritage_native_v1.py, v1 (29 Dec 2026).
Tags: SURVEY site survey   PLAN scaled from a published plan   PUB published   PHOTO read from photos   ASSUMED no source.
All rows: library/research/answers_final_2026-12-25/heritage_plans (ANSWER.md, DIMENSIONS.csv). z = metres over the building's own floor."""
import math
import bergama_heritage_v6d as H
from bergama_heritage_native_v1 import Model, cap, clean

arch, grow, off, along = H.arch, H.grow, H.off, H.along


def pointed(cx, w, zb, zs, rise, n=16):
    """pointed arch with a given spring line and rise (rise >= half width)"""
    r = w / 2.0
    rise = max(rise, r * 1.0001)
    R = (r * r + rise * rise) / (2 * r)
    a1 = math.asin(min(1.0, rise / R))
    h = n // 2
    o = [(cx - r, zb), (cx + r, zb)]
    o += [(cx + r - R + R * math.cos(a1 * i / h), zs + R * math.sin(a1 * i / h)) for i in range(h + 1)]
    o += [(cx - r + R - R * math.cos(a1 * i / h), zs + R * math.sin(a1 * i / h)) for i in range(h - 1, -1, -1)]
    return clean(o)


def rect(cx, w, z0, z1):
    return arch(cx, w, z0, z1, "rect")


def octa(c, u, half):
    """regular eight-sided outline, faces square to u"""
    return H.octagon(c, u, half, half * (1 - math.tan(math.pi / 8)))


def circle(c, r, n=32):
    return [(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def cap_r(r, h, z):
    """radius of the dome cap r x h at height z over its rim"""
    R = (r * r + h * h) / (2.0 * h)
    return math.sqrt(max(0.0, R * R - (z - h + R) ** 2))


def drum(m, name, c, u, half, inner, z0, zt, crown, wins, sill, mat, r, t=0.30, wh=1.0, ww=0.98, dome="tile"):
    """eight native walls with windows, moulded eaves, tiled skirt, native dome; wins = faces with a window (0 looks along u)"""
    w = octa(c, u, half)
    g = H.G(*c)
    for i in range(8):
        p, q = w[i], w[(i + 1) % 8]
        L = math.dist(p, q)
        o = [arch(L / 2, ww, sill, sill + wh, "round")] if i in wins else []
        m.wall("WALL-DRUM-%s-%d" % (name, i + 1), p, q, z0, zt, round(half - inner, 3), mat, o, "plain")
        for k in o:
            g.window(p, q, half - inner, k, voussoir=0.28, frame="yellow")
    hole = circle(c, r - 0.12)[::-1]
    g.flat(octa(c, u, half + 0.08), zt, 0.18, "trim", [hole])
    g.flat(octa(c, u, half + 0.20), zt + 0.18, 0.18, "trim", [hole])
    e = octa(c, u, half + 0.32)
    g.flat(e, zt + 0.36, 0.08, "tile", [hole])
    zs = 0.78
    rs = cap_r(r, crown - zt, zs) + 0.02
    b0 = math.atan2(u[1], u[0])
    g.loft(e, zt + 0.44, [(c[0] + rs * math.cos(b0 + math.radians(-22.5 + 45 * i)), c[1] + rs * math.sin(b0 + math.radians(-22.5 + 45 * i))) for i in range(8)], zt + zs, "tile")
    g.rev(c, [(0.16, crown - 0.05), (0.10, crown + 0.15), (0.24, crown + 0.35), (0.20, crown + 0.52), (0.05, crown + 0.62), (0.03, crown + 0.95)], "trim", 12)
    m.dome("DOME-%s" % name, c, zt, r, crown - zt, t, dome)
    m.part("DRUM-%s-DETAIL" % name, g)


# ---------------------------------------------------------------- H02 Ulu Cami
def ulu():
    W, S, E, N = (29857.62, 32321.63), (29874.33, 32294.62), (29896.16, 32308.00), (29879.87, 32335.01)      # SURVEY
    m = Model("ULU", "Ulu Cami", 71.31, ((0.0, "Floor"), (5.6, "Gallery of windows"), (10.75, "Domes")))
    BOT, T = -2.0, dict(SW=1.96, SE=1.84, NE=2.04, NW=1.92)                                                   # PLAN Ersoy 1988 (bottom ASSUMED, below ground)
    L, L2, L3, L4 = math.dist(W, S), math.dist(S, E), math.dist(E, N), math.dist(N, W)
    UND, RISE, RT = 9.65, 2.0, 0.15                      # PHOTO tile top 9.8, gables 11.1 +-0.7 and 12.3 +-0.5: one level ridge at 11.8
    HALF = (L2 + L4) / 4.0
    ANG = math.atan2(RISE, HALF)
    mS, mN = along(S, E, L2 / 2), along(N, W, L4 / 2)
    AX = math.dist(mS, mN)
    P = lambda a, b: along(mS, mN, a, b)                 # a from the south-east face, b from the long axis towards the river
    u = ((mN[0] - mS[0]) / AX, (mN[1] - mS[1]) / AX)

    # south-west wall, from the west corner (PHOTO; lower windows' width ASSUMED as on the south-east side)
    ups = [arch(a, w, 5.4, 7.95, "round") for a, w in ((14.65, 1.10), (17.5, 1.20), (23.8, 1.05), (27.4, 1.05))]
    lows = [rect(a, 0.95, 0.35, 2.1) for a in (16.0, 25.6)]
    d1 = arch(6.4, 1.20, 6.2, 7.9, "pointed")
    niche = arch(6.22, 2.40, 0.0, 4.10, "pointed")
    m.wall("WALL-SW", W, S, BOT, 10.4, T["SW"], "stone", ups + lows + [d1, niche], "plain", True, [(0, BOT), (L, BOT), (L, UND), (0, UND)])
    g = H.G(*W)
    for o in ups:
        g.window(W, S, T["SW"], o, voussoir=0.30)
    g.window(W, S, T["SW"], d1, voussoir=0.28, frame="brick")
    for a, o in zip((16.0, 25.6), lows):
        g.window(W, S, T["SW"], o, grille=False)
        g.ring(W, S, arch(a, 1.65, 2.45, 3.30, "round"), 0.30, "stone_d", 0.02)
    door = rect(6.22, 1.58, 0.0, 2.45)                   # PLAN width, height ASSUMED
    g.face(W, S, T["SW"] - 0.45, niche, [door], "trim", -0.45)
    g.face(W, S, 0.06, door, mat="door", proud=-0.95)
    g.face(W, S, 0.04, [(6.21, 0.0), (6.23, 0.0), (6.23, 2.45), (6.21, 2.45)], mat="stone_d", proud=-0.93)
    g.ring(W, S, niche, 0.60, "trim", 0.03)
    g.face(W, S, 0.35, [(6.22 - 2.45, 5.62), (6.22 + 2.45, 5.62), (6.22 + 2.45, 5.9), (6.22 - 2.45, 5.9)], mat="trim", proud=0.22)
    for i in range(4):                                   # PUB four steps, paving 0.65 m below the threshold
        a, b = along(W, S, 6.22 - 1.75), along(W, S, 6.22 + 1.75)
        p1, q1 = off(a, b, 0.32 * (4 - i))
        g.flat([a, p1, q1, b], -0.65 + 0.1625 * i, 0.1625, "trim")
    m.part("SW-DETAIL", g)

    # south-east (mihrab) wall, from the south corner (PHOTO)
    u2 = [arch(a, 1.20, 5.8, 8.4, "round") for a in (5.3, 11.5, 14.3, 20.95)]
    l2 = [rect(a, 0.95, 1.0, 2.6) for a in (5.3, 20.37)]
    m.wall("WALL-SE", S, E, BOT, 12.4, T["SE"], "stone", u2 + l2, "plain", True, [(0, BOT), (L2, BOT), (L2, UND), (L2 / 2, UND + RISE), (0, UND)])
    g = H.G(*S)
    for o in u2:
        g.window(S, E, T["SE"], o, voussoir=0.45)
    for a, o in zip((5.3, 20.37), l2):
        g.window(S, E, T["SE"], o, grille=False, frame=None)
        g.face(S, E, 0.12, rect(a, 1.60, 0.72, 2.9), [o], "trim", 0.02)
    m.part("SE-DETAIL", g)

    # north-east wall, from the east corner (places PLAN; heights ASSUMED as the other sides)
    n3 = [arch(a, 1.20, 5.4, 8.0, "round") for a in (6.56, 15.96, 25.2)]
    n3l = arch(15.96, 1.10, 3.2, 4.6, "flat")
    m.wall("WALL-NE", E, N, BOT, 10.4, T["NE"], "stone", n3 + [n3l], "plain", True, [(0, BOT), (L3, BOT), (L3, UND), (0, UND)])
    g = H.G(*E)
    for o in n3:
        g.window(E, N, T["NE"], o, voussoir=0.30)
    g.window(E, N, T["NE"], n3l, grille=False)
    m.part("NE-DETAIL", g)

    # north-west (portal) wall, from the north corner (PHOTO; portal width and frame PLAN, arch steps by photo proportion)
    mid = L4 / 2
    n4 = [arch(a, 1.20, 5.5, 8.0, "pointed") for a in (5.09, 21.5)]
    n4l = [rect(5.09, 0.95, 1.0, 2.7), rect(21.5, 0.95, 0.6, 2.2)]
    pw = rect(mid, 1.00, 8.5, 9.8)
    por = arch(mid, 4.90, 0.0, 5.80, "pointed", 16)
    m.wall("WALL-NW", N, W, BOT, 12.4, T["NW"], "stone", n4 + n4l + [por, pw], "plain", True, [(0, BOT), (L4, BOT), (L4, UND), (L4 / 2, UND + RISE), (0, UND)])
    g = H.G(*N)
    for o in n4:
        g.window(N, W, T["NW"], o, voussoir=0.30)
    for o in n4l + [pw]:
        g.window(N, W, T["NW"], o, grille=False)
    steps = [por, arch(mid, 4.30, 0.0, 5.45, "pointed", 16), arch(mid, 3.65, 0.0, 5.10, "pointed", 16), arch(mid, 3.02, 0.0, 4.80, "pointed", 16)]
    for i in range(3):
        g.face(N, W, T["NW"] - 0.05 - 0.26 * i, steps[i], [steps[i + 1]], ("trim", "stone_d", "trim")[i], -0.04 - 0.26 * i)
    door = arch(mid, 2.45, 0.0, 2.30, "flat")            # PLAN width, PHOTO crown
    g.face(N, W, T["NW"] - 0.95, steps[3], [door], "trim", -0.95)
    g.face(N, W, 0.08, door, mat="door", proud=-1.30)
    g.face(N, W, 0.03, [(mid - 0.01, 0.0), (mid + 0.01, 0.0), (mid + 0.01, 2.28), (mid - 0.01, 2.28)], mat="stone_d", proud=-1.28)
    g.face(N, W, 0.08, rect(mid, 2.70, 2.75, 3.05), mat="trim", proud=-0.87)                                    # carved band and inscription field as plain panels
    g.face(N, W, 0.05, arch(mid, 2.60, 3.15, 4.55, "pointed"), mat="plaster", proud=-0.91)
    fr = rect(mid, 5.63, BOT, 7.9)
    g.face(N, W, 0.25, fr, [[(a, max(z, BOT + 0.01)) for a, z in rect(mid, 4.90, BOT + 0.01, 3.0)[:2]] + por[2:]], "trim", 0.20)
    g.face(N, W, 0.35, rect(mid, 6.00, 7.9, 8.12), mat="trim", proud=0.32)
    m.part("NW-PORTAL", g)

    # moulded eaves all round under the tiles (PHOTO two fasciae and a cyma)
    g = H.G(*W)
    st = [(0.0, 0.12, 0.28), (0.12, 0.10, 0.18), (0.22, 0.12, 0.08)]
    for p, q, l in ((W, S, L), (E, N, L3)):
        g.cornice(p, q, [(-0.28, UND), (l + 0.28, UND)], st)
    for p, q, l in ((S, E, L2), (N, W, L4)):
        g.cornice(p, q, [(-0.28, UND - 0.04), (l / 2, UND + RISE), (l + 0.28, UND - 0.04)], st)
    m.part("EAVES", g)

    # roof: two planes with notches for the drums
    DR = [("SE", 6.34, 4.80, 3.655, 13.5, 15.6, (1, 2, 3, 4, 5, 6, 7), "band"), ("MID", 15.99, 5.05, 3.88, 13.9, 17.3, (1, 3, 5, 7), "stone"),
          ("NW", 25.46, 4.70, 3.85, 13.7, 15.8, (0, 2, 6), "band")]                                            # PLAN places, PHOTO heights and widths (+-0.4), PUB 7 + 4 + 3 windows
    k8 = math.tan(math.pi / 8)
    up = [(-0.33, 0.0)]
    for i, (_, c, h, *_r) in enumerate(DR):
        k = h * k8
        if i == 0:
            up += [(c - h, 0.0), (c - h, k)]
        up += [(c - k, h), (c + k, h)]
        if i + 1 < len(DR):
            c2, h2 = DR[i + 1][1], DR[i + 1][2]
            x = (h + k + c - h2 * k8 + c2 - h2) / 2.0
            up += [(x, h + k + c - x)]
        else:
            up += [(c + h, k), (c + h, 0.0)]
    up += [(AX + 0.33, 0.0)]
    ov = 0.33
    m.roof("ROOF-SW", [along(W, S, L + ov, -ov)] + [P(a, b) for a, b in up] + [along(W, S, -ov, -ov)], (W, S), UND, ANG, RT, "tile")
    m.roof("ROOF-NE", [along(E, N, L3 + ov, -ov)] + [P(a, -b) for a, b in up[::-1]] + [along(E, N, -ov, -ov)], (E, N), UND, ANG, RT, "tile")
    for nme, a, h, inn, zt, cr, wins, mat in DR:
        drum(m, nme, P(a, 0), u, h, inn, 10.75, zt, cr, wins, zt - 1.9, mat, 4.10)

    # inside: piers, arcades, cross arches, slab under the drums, aisle vaults (PLAN places; arch crowns and vault heights ASSUMED)
    B0, STEM, SP, TOP = 4.75, 1.53, 5.60, 10.45
    a0, a1 = T["SE"], AX - T["NW"]
    for i, a in enumerate((11.29, 20.70)):
        for j, b in enumerate((B0, -B0)):
            s, x, y = STEM / 2, 2.45 / 2, 2.28 / 2
            cr = [(x, -s), (x, s), (s, s), (s, y), (-s, y), (-s, s), (-x, s), (-x, -s), (-s, -s), (-s, -y), (s, -y), (s, -s)]
            pg = lambda d: [P(a + p + math.copysign(d, p), b + q + math.copysign(d, q)) for p, q in cr]
            m.prism("PIER-%d%d" % (i + 1, j + 1), pg(0.0), 0.0, SP - 0.30, "trim")
            m.prism("PIER-CAP-%d%d" % (i + 1, j + 1), pg(0.08), SP - 0.30, SP, "trim")
    bays = [(a0 + 0.55, 11.29 - 1.22), (11.29 + 1.22, 20.70 - 1.22), (20.70 + 1.22, a1 - 0.55)]
    for nme, b in (("SW", B0), ("NE", -B0)):
        ops = [pointed((x + y) / 2 - a0, y - x, SP, SP, 3.9) for x, y in bays]
        o = STEM / 2
        m.wall("ARCADE-%s" % nme, P(a0, b - o), P(a1, b - o), SP, TOP, STEM, "plain", ops)
        for k, a in (("SE", a0), ("NW", a1)):             # half piers at both end walls
            x = a + (0.55 if k == "SE" else -0.55)
            m.prism("PILASTER-%s-%s" % (nme, k), [P(a, b - o), P(x, b - o), P(x, b + o), P(a, b + o)], 0.0, SP, "trim")
        ib = B0 + STEM / 2                                # aisle vault between arcade and side wall
        ob = HALF - (T["SW"] if b > 0 else T["NE"])
        c = (ib + ob) / 2 * (1 if b > 0 else -1)
        m.vault("VAULT-%s" % nme, P(a0, c), P(a1, c), (ob - ib) / 2, 8.1, 1.4, 0.20, "plain")
    for i, a in enumerate((11.29, 20.70)):
        w = 2 * (B0 - STEM / 2)
        p, q = P(a + STEM / 2, -(B0 - STEM / 2)), P(a + STEM / 2, B0 - STEM / 2)                                # body towards the mihrab side
        m.wall("ARCH-%d" % (i + 1), p, q, SP, TOP, STEM, "plain", [pointed(w / 2, 2 * (B0 - 1.14), SP, SP, 3.9)])
    m.slab("SLAB-DRUMS", [P(a0, 5.3), P(a0, -5.3), P(a1, -5.3), P(a1, 5.3)], 10.75, 0.30, "plain", [octa(P(d[1], 0), u, d[3])[::-1] for d in DR], "roof")
    ins = [along(S, E, 0.1, 0.1), along(S, E, L2 - 0.1, 0.1), along(N, W, 0.1, 0.1), along(N, W, L4 - 0.1, 0.1)]
    fl = [P(a0, HALF - T["SW"]), P(a0, -(HALF - T["NE"])), P(a1, -(HALF - T["NE"])), P(a1, HALF - T["SW"])]
    m.slab("FLOOR", fl, 0.0, 0.30, "paving")
    g = H.G(*S)                                          # mihrab on the inner face: niche 1.71 x 0.90 (PLAN), frame top 4.8 (PHOTO); drawn as frame + dark field, not cut into the wall
    p, q = P(a0, -3.0), P(a0, 3.0)
    n_ = arch(3.0, 1.71, 0.0, 3.6, "pointed")
    g.face(p, q, 0.22, rect(3.0, 3.40, 0.0, 4.8), [n_], "yellow", 0.20)
    g.face(p, q, 0.03, n_, mat="trim", proud=0.02)
    m.part("MIHRAB", g)

    # minaret (SURVEY place, PLAN base, PHOTO heights +-1.5)
    M, ux = (29861.50, 32312.60), ((S[0] - W[0]) / L, (S[1] - W[1]) / L)
    at = lambda a, b: (M[0] + ux[0] * a - ux[1] * b, M[1] + ux[1] * a + ux[0] * b)
    sq = [at(1.27, -1.27), at(1.27, 1.45), at(-1.27, 1.45), at(-1.27, -1.27)]
    m.prism("MINARET-BASE", sq, BOT, 5.9, "sand")
    g = H.G(*M)
    sh = 0.925
    oc = H.octagon(M, ux, sh, 0.542)
    sq = [at(1.27, -1.27), at(1.27, 1.27), at(-1.27, 1.27), at(-1.27, -1.27)]
    g.loft([sq[0], sq[1], sq[1], sq[2], sq[2], sq[3], sq[3], sq[0]], 5.9, oc, 8.3, "sand")
    g.rev(M, [(sh + 0.10, 8.3), (sh + 0.10, 8.55), (sh, 8.55), (sh, 8.56), (sh, 17.95)], "sand", 12)
    g.rev(M, [(sh + 0.08, 17.95), (sh + 0.08, 18.13), (sh + 0.10, 18.13), (1.18, 18.50), (1.22, 18.50), (1.36, 18.85), (1.42, 18.85), (1.60, 19.18), (1.60, 19.30)], "sand", 24)
    for i in range(24):
        for rr, z in ((1.24, 18.22), (1.42, 18.58)):
            a = math.radians(15 * i)
            g.rev((M[0] + rr * math.cos(a), M[1] + rr * math.sin(a)), [(0.03, z), (0.11, z + 0.24)], "sand", 6)
    for i in range(12):
        b0, b1 = math.radians(30 * i), math.radians(30 * i + 30)
        p, q = (M[0] + 1.58 * math.cos(b0), M[1] + 1.58 * math.sin(b0)), (M[0] + 1.58 * math.cos(b1), M[1] + 1.58 * math.sin(b1))
        Lb = math.dist(p, q)
        g.face(p, q, 0.10, [(0, 19.3), (Lb, 19.3), (Lb, 20.2), (0, 20.2)], mat="sand")
        g.face(p, q, 0.04, [(0.1, 19.42), (Lb - 0.1, 19.42), (Lb - 0.1, 20.05), (0.1, 20.05)], mat="trim", proud=0.02)
    g.rev(M, [(0.885, 19.3), (0.885, 23.28), (0.98, 23.28), (0.98, 23.40), (0.93, 23.41), (0.55, 25.35), (0.52, 25.36), (0.47, 26.20), (0.55, 26.20), (0.55, 26.30), (0.47, 26.31), (0.06, 28.5)], "sand", 12)
    dd = (math.sin(0) - ux[0], -ux[1])                    # door to the balcony, towards the north-west
    n2 = math.hypot(*dd)
    e = (-dd[1] / n2, dd[0] / n2)
    p = (M[0] + dd[0] / n2 * 0.875 - e[0] * 0.35, M[1] + dd[1] / n2 * 0.875 - e[1] * 0.35)
    g.face(p, (p[0] + e[0], p[1] + e[1]), 0.05, arch(0.35, 0.50, 19.31, 20.81, "round"), mat="glass", proud=0.03)
    g.rev(M, [(0.05, 28.45), (0.19, 28.72), (0.05, 28.97), (0.15, 29.19), (0.04, 29.42), (0.11, 29.62), (0.03, 29.82), (0.02, 30.3)], "metal", 10)
    m.part("MINARET-TOP", g, [(p, q) for p, q in zip(oc, oc[1:] + oc[:1])])

    # washing fountain (SURVEY octagon 5.4 m; every height ASSUMED from photo proportion)
    F, o = (29846.0, 32310.4), (1.0, 0.0)
    R8 = lambda h: octa(F, o, h)
    m.slab("FOUNTAIN-BASE", R8(2.7), -0.45, 0.75, "trim")
    for i, c in enumerate(R8(2.35)):
        m.column("FOUNTAIN-COLUMN-%d" % (i + 1), c, -0.45, 2.10, 0.28, 0.28, math.radians(22.5 + 45 * i), "stone")
    m.slab("FOUNTAIN-BEAM", R8(2.60), 2.55, 0.45, "stone", [R8(2.10)[::-1]])
    g = H.G(*F)
    g.flat(R8(2.95), 2.55, 0.12, "metal")
    g.loft(R8(2.95), 2.67, R8(0.95), 3.05, "metal")
    g.flat(R8(0.95), 3.05, 0.95, "metal")
    g.flat(R8(1.30), 4.0, 0.05, "metal")
    g.loft(R8(1.30), 4.05, R8(0.05), 4.95, "metal")
    g.rev(F, [(1.25, -0.45), (1.25, 0.35), (1.05, 0.40), (0.6, 1.3), (0.25, 1.6)], "render", 16)
    m.part("FOUNTAIN-TOP", g, list(zip(R8(2.95), R8(2.95)[1:] + R8(2.95)[:1])))
    return m


BUILD = {"ULU": ulu}
