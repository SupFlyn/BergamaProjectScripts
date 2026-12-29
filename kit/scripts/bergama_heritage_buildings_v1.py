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
    g.flat(octa(c, u, half - 0.05), zt - 0.12, 0.12, "plain", [circle(c, r - 0.22)[::-1]])      # closes the corners under the round dome foot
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
    m.roof("ROOF-SW", [along(W, S, L + ov, -ov)] + [P(a, b) for a, b in up] + [along(W, S, -ov, -ov)], (W, S), UND, ANG, RT, "tile", (), [along(W, S, L + ov, -ov), P(-ov, 0), P(AX + ov, 0), along(W, S, -ov, -ov)])
    m.roof("ROOF-NE", [along(E, N, L3 + ov, -ov)] + [P(a, -b) for a, b in up[::-1]] + [along(E, N, -ov, -ov)], (E, N), UND, ANG, RT, "tile", (), [along(E, N, L3 + ov, -ov), P(AX + ov, 0), P(-ov, 0), along(E, N, -ov, -ov)])
    for nme, a, h, inn, zt, cr, wins, mat in DR:
        drum(m, nme, P(a, 0), u, h, inn, 10.75, zt, cr, wins, zt - 1.9, mat, 4.10)

    # inside: piers, arcades, cross arches, slab under the drums, aisle vaults (PLAN places; arch crowns and vault heights ASSUMED).
    # Ersoy 1988 pp. 61-62 + Res. 8: round barrel vaults along the aisles, cut into by the higher arcade arches and by the windows; round supporting arches pier to wall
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
        sg, hv, VT = (1 if b > 0 else -1), (ob - ib) / 2, 9.80
        VS = 9.50 - hv                                    # crown level with the arcade arches
        ax = lambda p: (p[0] - mS[0]) * u[0] + (p[1] - mS[1]) * u[1]
        win = [(ax(along(W, S, c, 0)), w_ / 2 + 0.20, 7.95) for c, w_ in ((14.65, 1.10), (17.5, 1.20), (23.8, 1.05), (27.4, 1.05))] if b > 0 else [(ax(along(E, N, c, 0)), 0.80, 8.00) for c in (6.56, 15.96, 25.2)]
        cuts = sorted({a0, a1} | {x + (y - x) * (1 - math.cos(math.pi * k / 72)) / 2 for x, y in bays for k in range(73)} | {c + d * w_ for c, w_, _z in win for d in (-1, 1) if a0 < c + d * w_ < a1} | {a + d * STEM / 2 for a in (11.29, 20.70) for d in (-1, 1)})
        g = H.G(*P(a0, 0))
        g.soft = True
        for x, y in zip(cuts, cuts[1:]):
            c = (x + y) / 2
            if y - x < 0.01 or any(abs(c - a) < STEM / 2 for a in (11.29, 20.70)):
                continue
            hi = 0.0
            for k, l in bays:
                if k < c < l:
                    hv2, rs = (l - k) / 2, 3.9            # same pointed arch as in the arcade
                    R = (hv2 * hv2 + rs * rs) / (2 * hv2)
                    hi = SP + math.sqrt(max(0.0, R * R - (abs(c - (k + l) / 2) + R - hv2) ** 2))
            wz = max([z for w0, w_, z in win if abs(c - w0) < w_] or [0.0])
            bot = []
            for k in range(33):
                q = hv * (1 - math.cos(math.pi * k / 32))      # 0 at the arcade, 2 hv at the side wall
                bot.append((q, max(VS + math.sqrt(max(0.0, hv * hv - (q - hv) ** 2)), hi, wz)))
            if hi and hi > VS:
                bot[0] = (0.0, max(hi, VS))
            left = sg < 0                                  # body towards growing a
            e0, e1 = P(x if left else y, sg * ib), P(x if left else y, sg * ob)
            g.face(e0, e1, y - x, bot + [(2 * hv, VT), (0.0, VT)], mat="plain")
        m.part("VAULT-%s" % nme, g)
        for i, a in enumerate((11.29, 20.70)):
            p, q = P(a + (-1 if sg < 0 else 1) * STEM / 2, sg * ib), P(a + (-1 if sg < 0 else 1) * STEM / 2, sg * ob)
            m.wall("AISLE-ARCH-%s-%d" % (nme, i + 1), p, q, SP, VT, STEM, "plain", [arch(hv, 2 * hv - 0.60, SP, SP + hv - 0.30, "round")])
            m.prism("AISLE-PIER-%s-%d" % (nme, i + 1), [P(a - STEM / 2, sg * (ob - 0.30)), P(a + STEM / 2, sg * (ob - 0.30)), P(a + STEM / 2, sg * ob), P(a - STEM / 2, sg * ob)][::sg], 0.0, SP, "trim")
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


# ---------------------------------------------------------------- bridges
def line(pts, a):
    return H._y(pts, a)


def span(m, name, a, u, w, s0, s1, bot, arches, top, par, mat="bridge", ring=0.5, thick=0.38, course=None):
    """stone bridge: one native body with its arches, two native parapets, setts, wedge stones and block joints as an object.
    a = point s = 0 on the edge, u = direction, body w to the LEFT of u; arches = (centre s, outline from left foot over the crown to right foot);
    top = parapet top line (s, z); par = parapet height over the deck"""
    e = (a[0] + u[0], a[1] + u[1])
    pts = [q for q in top if s0 < q[0] < s1]
    tl = [(s0, line(top, s0))] + pts + [(s1, line(top, s1))]
    body = [(s0, bot)]
    for c, o in arches:
        body += [(o[0][0], bot)] + o + [(o[-1][0], bot)]
    body += [(s1, bot)] + [(s, z - par) for s, z in tl[::-1]]
    m.bridge("BRIDGE-%s" % name, a, u, w, body, mat)
    n = (-u[1], u[0])
    pr = [(s, z - par) for s, z in tl] + tl[::-1]
    m.bridge("PARAPET-%s-1" % name, a, u, thick, pr, mat)
    m.bridge("PARAPET-%s-2" % name, (a[0] + n[0] * (w - thick), a[1] + n[1] * (w - thick)), u, thick, pr, mat)
    g = H.G(*a)
    p2, q2 = (a[0] + n[0] * w + u[0], a[1] + n[1] * w + u[1]), (a[0] + n[0] * w, a[1] + n[1] * w)
    ia = (a[0] + n[0] * (w - thick), a[1] + n[1] * (w - thick))
    ip = (a[0] + n[0] * thick, a[1] + n[1] * thick)
    g.face(ip, (ip[0] + u[0], ip[1] + u[1]), w - 2 * thick, [(s, z - par) for s, z in tl] + [(s, z - par + 0.06) for s, z in tl[::-1]], mat="paving")
    for p, q, f in ((a, e, lambda c: c), (p2, q2, lambda c: [(1.0 - s, z) for s, z in c][::-1])):
        for s in range(int(math.ceil(s0)) + 1, int(s1)):                          # joints of the coping blocks (PHOTO about 1 m)
            z = line(top, s)
            g.face(p, q, thick + 0.004, f([(s - 0.012, z - par), (s + 0.012, z - par), (s + 0.012, z + 0.004), (s - 0.012, z + 0.004)]), mat="trim", proud=0.004)
        g.face(p, q, 0.12, f([(s, z - par - 0.16) for s, z in tl] + [(s, z - par) for s, z in tl[::-1]]), mat=mat, proud=0.05)
        for c, o in arches:                               # wedge stones
            L = [0.0]
            for i, j in zip(o, o[1:]):
                L.append(L[-1] + math.dist(i, j))
            k = max(9, int(L[-1] / 0.42) | 1)
            zc = o[0][1]

            def at(d):
                i = max(1, min(len(L) - 1, next((i for i, v in enumerate(L) if v >= d - 1e-9), len(L) - 1)))
                t = (d - L[i - 1]) / max(1e-9, L[i] - L[i - 1])
                return (o[i - 1][0] + t * (o[i][0] - o[i - 1][0]), o[i - 1][1] + t * (o[i][1] - o[i - 1][1]))

            def out(c0):
                d = max(1e-6, math.dist(c0, (c, zc)))
                return (c + (c0[0] - c) * (d + ring) / d, zc + (c0[1] - zc) * (d + ring) / d)
            for i in range(k):
                b0, b1 = at(L[-1] * (i + 0.04) / k), at(L[-1] * (i + 0.96) / k)
                g.face(p, q, 0.10, f([b0, b1, out(b1), out(b0)][::-1]), mat="wedge", proud=0.03)
    return g, lambda s, b: (a[0] + u[0] * s + n[0] * b, a[1] + u[1] * s + n[1] * b)


def half(c, r, z, n=36):
    """round arch, left foot over the crown to the right foot; z = springing"""
    return (c, [(c - r * math.cos(math.pi * i / n), z + r * math.sin(math.pi * i / n)) for i in range(n + 1)])


def ptd(c, w, zs, rise, n=20):
    o = pointed(c, w, zs - 1.0, zs, rise, n)[2:]
    return (c, o[::-1])


# ---------------------------------------------------------------- H03 Ulu Cami bridge (K4)
def k4():
    """z 0 = crown of the large arch. 70.71 m = mosque floor less 0.60 (PHOTO relation between the two)"""
    m = Model("K4", "Ulu Cami bridge (K4)", 70.71, ((0.0, "Crown of the large arch"),))
    B0, B1 = (29840.63, 32265.70), (29847.40, 32287.56)                                    # SURVEY west edge, south to north
    d = math.dist(B0, B1)
    u = ((B1[0] - B0[0]) / d, (B1[1] - B0[1]) / d)
    W = 3.92                                                                                # SURVEY
    a = (B0[0] + u[1] * W, B0[1] - u[0] * W)                                                # east edge; the body lies west of it
    C = 13.9                                                                                # PHOTO of 1 Oct 2026 scaled to the published length
    dk = [(0.5, 0.14), (C - 8.6, 0.70), (C, 1.24), (C + 6.0, 0.64), (C + 8.2, 0.33), (C + 10.5, 0.18), (C + 13.6, -0.18)]    # PHOTO top of the stone wall
    par = 0.70                                                                              # PHOTO 1 Oct 2026
    g, at = span(m, "K4", a, u, W, 0.5, 27.5, -5.0, [(C, [q for q in half(C, 5.80, -5.80)[1] if q[1] > -4.95]), ptd(C + 10.7, 4.6, -1.1 - 2.70, 2.70)],
                 [(s, z + par) for s, z in dk], par)
    tri = [at(C + 5.85, W), at(C + 8.35, W), at(C + 7.1, W + 1.55)]                          # PHOTO 1 Oct 2026: pointed upstream end with a pyramid cap (flat before the repair)
    if H._area(tri) < 0:
        tri = tri[::-1]
    m.prism("CUTWATER-K4", tri, -5.0, -2.85, "bridge")
    t2 = at(C + 7.1, W + 0.02)
    g.loft(tri, -2.85, [t2, t2, t2], -1.85, "bridge")
    m.part("K4-DETAIL", g)
    return m


# ---------------------------------------------------------------- H04 Tabak bridge (K3)
def k3():
    """z 0 = crown of the south-west arch. 69.57 m from the road level of the site file (70.69 in the middle)"""
    m = Model("K3", "Tabak bridge (K3)", 69.57, ((0.0, "Crown of the south-west arch"),))
    p, q = (30042.01, 32129.33), (30027.28, 32118.18)                                       # SURVEY north-west edge, north-east to south-west end
    d = math.dist(p, q)
    u = ((q[0] - p[0]) / d, (q[1] - p[1]) / d)
    W, PAR = 6.30, 1.06                                                                     # SURVEY 5.84 to 6.85; PHOTO slabs 0.73 + course 0.33
    TOP = [(-4.4, 2.80), (0.0, 2.60), (3.29, 2.65), (8.4, 2.33), (13.6, 2.02), (18.19, 1.80), (22.8, 1.25), (27.4, 0.50), (32.6, -0.72)]     # PHOTO
    g, at = span(m, "K3", p, u, W, -4.4, 32.6, -9.6, [half(3.29, 6.50, 1.0 - 6.50), half(18.19, 6.23, -6.23)], TOP, PAR, ring=0.6, thick=0.40)      # PUB span 12.45, PHOTO 13.0
    c = (3.29 + 6.50 + 18.19 - 6.23) / 2.0
    m.prism("PIER-COURSE-K3", [at(c - 1.45, -0.30), at(c + 1.45, -0.30), at(c + 1.45, W + 0.30), at(c - 1.45, W + 0.30)], -5.12, -4.80, "trim")   # PHOTO projecting course
    for i, (e, z) in enumerate(((0.55, -7.9), (0.30, -7.0))):                              # PHOTO stepped foot, downstream end
        m.prism("PIER-FOOT-K3-%d" % (i + 1), [at(c - 1.05 - e / 2, W), at(c + 1.05 + e / 2, W), at(c + 1.05 + e / 2, W + e), at(c - 1.05 - e / 2, W + e)], -9.6, z, "bridge")
    m.part("K3-DETAIL", g)
    return m


# ---------------------------------------------------------------- H05 Uc Kemer
def uck():
    """z 0 = crown of the middle arch. 64.68 m: survey point 275 on the bridge is 65.18 m, deck 0.50 above the crown (ASSUMED);
    bed points of the survey 55.5 to 56.6 m = 8 to 9 m below, published 10 m"""
    m = Model("UCK", "Uc Kemer bridge", 64.68, ((0.0, "Crown of the middle arch"),))
    p, q = (30310.73, 31810.12), (30272.21, 31777.97)
    d = math.dist(p, q)
    u = ((q[0] - p[0]) / d, (q[1] - p[1]) / d)
    W, PAR, M = 5.07, 0.50, 23.8                                                            # SURVEY width 5.53 to 4.61, mean; PHOTO low parapet
    TOP = [(0.0, -0.30), (8.0, 0.90 - 0.15 * 4.1 + 0.30), (12.1, 0.92), (18.0, 1.10), (M, 1.0), (34.0, 0.0), (d, -1.60)]       # PHOTO; east ramp 15 % PUB
    arcs = [half(12.1, 4.10, -0.05 - 4.10), half(M, 4.75, -4.75), half(34.0, 2.85, -0.95 - 2.85)]                          # PUB 9.50, PHOTO 8.2 and 5.7
    g, at = span(m, "UCK", p, u, W, 0.0, d, -10.0, arcs, TOP, PAR, ring=0.45, thick=0.45)
    for nme, a0, a1, w1 in (("NE", 12.1 + 4.10, M - 4.75, 3.2), ("SW", M + 4.75, 34.0 - 2.85, 2.8)):
        c = (a0 + a1) / 2
        m.prism("PIER-COURSE-%s" % nme, [at(c - w1 / 2, -0.15), at(c + w1 / 2, -0.15), at(c + w1 / 2, W + 0.15), at(c - w1 / 2, W + 0.15)], -4.40, -4.10, "trim")
        for k, (r, z) in enumerate((((a1 - a0) / 2, -6.2), ((a1 - a0) / 2 - 0.25, -4.40))):        # PHOTO low stepped rounded upstream ends, as wide as the pier
            o = [at(c - r * math.cos(math.pi * i / 12), -r * math.sin(math.pi * i / 12)) for i in range(13)]
            m.prism("PIER-END-%s-%d" % (nme, k + 1), o if H._area(o) > 0 else o[::-1], -10.0, z, "bridge")
    m.part("UCK-DETAIL", g)
    return m


# ---------------------------------------------------------------- helpers for domed rooms
def ccw(r):
    return list(r) if H._area(r) > 0 else list(r)[::-1]


def corner_fill(g, room, z0, c, r, z1, mat="plain"):
    """folded faces from the square room up to the round dome foot (stands for the zone of triangles)"""
    room = ccw(room)
    pts = []
    for i in range(4):
        a, b = room[i], room[(i + 1) % 4]
        pts += [(a[0] + (b[0] - a[0]) * k / 8.0, a[1] + (b[1] - a[1]) * k / 8.0) for k in range(8)]
    up = []
    for p in pts:
        d = math.dist(p, c)
        up.append((c[0] + (p[0] - c[0]) * r / d, c[1] + (p[1] - c[1]) * r / d))
    g.loft(pts, z0, up, z1, mat)


# ---------------------------------------------------------------- H10 Haci Hekim bath
def hhh():
    m = Model("HHH", "Haci Hekim bath", 67.60, ((0.0, "Floor"), (5.4, "Domes")))            # floor level ASSUMED: nearest survey points 74 to 86 m away, 67.04 to 68.53
    c4, c1, c3 = (29898.2, 31865.8), (29890.9, 31844.7), (29925.0, 31856.7)                 # PUB map outline +-2 m
    e = math.dist(c4, c1)
    ex = ((c1[0] - c4[0]) / e, (c1[1] - c4[1]) / e)                                         # along the street, north to south
    ey = (-ex[1], ex[0])                                                                    # away from the street
    P = lambda x, y: (c4[0] + ex[0] * (x + 0.15) + ey[0] * y, c4[1] + ex[1] * (x + 0.15) + ey[1] * y)
    B, H1, H2 = -0.6, 5.4, 4.6                                                              # PHOTO front eaves; rear ASSUMED
    T = 1.0
    FR = [P(0, 0), P(22, 0), P(22, 11.1), P(0, 11.1)]                                       # PLAN, scaled on the published 22 m front
    door = arch(5.85, 2.20, 0.0, 3.60, "pointed")
    wi = [arch(5.85 + s, 1.15, 0.4, 2.65, "pointed") for s in (-3.2, 3.35)]                 # PHOTO
    m.wall("WALL-FRONT", P(0, 0), P(22, 0), B, H1, T, "stone", [door] + wi, "plain")
    sd, sw = arch(7.5, 1.10, 0.0, 2.2, "pointed"), arch(3.7, 0.80, 0.6, 2.4, "pointed")     # PLAN places, heights ASSUMED
    m.wall("WALL-SOUTH", P(22, 0), P(22, 11.1), B, H1, T, "stone", [sd, sw], "plain")
    m.wall("WALL-NORTH", P(0, 11.1), P(0, 0), B, H1, T, "stone", [arch(11.1 - 7.5, 0.95, 0.6, 2.4, "pointed"), arch(11.1 - 3.6, 0.80, 0.6, 2.4, "pointed")], "plain")
    m.wall("WALL-CROSS-TOP", P(22, 11.1), P(0, 11.1), H2, H1, 0.95, "stone", (), "plain")    # over the rear roof: outside
    m.wall("WALL-CROSS", P(22, 11.1), P(0, 11.1), B, H2, 0.95, "plain", [arch(22 - x, 0.70, 0.0, 1.9, "pointed") for x in (2.65, 19.1)], "plain")
    m.wall("WALL-BETWEEN-1", P(11.5, 0.98), P(11.5, 10.17), B, H1, 1.0, "plain", (), "plain")
    m.wall("WALL-R-SOUTH", P(21.75, 11.1), P(21.75, 25.4), B, H2, 0.55, "stone", (), "plain")
    m.wall("WALL-R-BACK", P(21.75, 25.4), P(0.2, 25.4), B, H2, 0.60, "stone", [rect(21.75 - 10.75, 1.9, 0.0, 2.2)], "plain")
    m.wall("WALL-R-NORTH", P(0.2, 25.4), P(0.2, 11.1), B, H2, 0.55, "stone", (), "plain")
    m.wall("WALL-BETWEEN-2", P(11.35, 11.1), P(11.35, 22.6), B, 3.4, 0.80, "plain", (), "plain")
    m.wall("WALL-TANK", P(21.2, 23.1), P(0.75, 23.1), B, 3.4, 0.50, "plain", (), "plain")
    for n, c, x0, x1 in (("N", 5.6, 0.75, 10.55), ("S", 16.25, 11.35, 21.2)):               # PLAN, small angles of the walls left out
        w = lambda k, a, b, y, t, ops=(): m.wall("WALL-%s-%s" % (n, k), P(a, y), P(b, y), B, 3.4, t, "plain", ops)
        w("HOT", x0, x1, 14.7, 0.80, [arch(c - x0, 0.80, 0.0, 1.9, "pointed")])
        w("REAR-1", x0, c - 2.35, 19.15, 0.55)
        w("REAR-2", c + 2.35, x1, 19.15, 0.55)
        if n == "N":                                     # one wall across the middle wall, or Archicad leaves a hole there
            w("WARM-1", x0, c - 2.35, 13.1, 0.45)
            w("WARM-2", c + 2.35, 16.25 - 2.35, 13.1, 0.45)
        else:
            w("WARM-2", c + 2.35, x1, 13.1, 0.45)
        for k, dx in ((1, -1.7), (2, 1.7)):
            m.wall("WALL-%s-CELL-%d" % (n, k), P(c + dx + 0.22, 19.9), P(c + dx + 0.22, 22.6), B, 3.4, 0.45, "plain")
    dm = []
    for n, c in (("N", 5.6), ("S", 16.25)):                                                 # PLAN 5 + 6 domes per half, PUB 24 in all
        dm += [("%s-HOT" % n, c, 17.4, 2.25, 1.05), ("%s-WARM" % n, c, 12.95, 1.75, 0.95)]
        dm += [("%s-REAR-%d" % (n, i + 1), c + dx, 21.2, r, 0.9) for i, (dx, r) in enumerate(((-3.45, 1.20), (0.0, 1.10), (3.45, 1.20)))]
        dm += [("%s-SIDE-%d" % (n, i + 1), c + dx, 17.4, 1.00, 0.8) for i, dx in enumerate((-3.75, 3.75))]
        dm += [("%s-CELL-%d" % (n, i + 1), c + dx, y, r, 0.75) for i, (dx, y, r) in enumerate(((-3.8, 14.1 + 0.0, 0.50), (3.8, 14.1, 0.50), (-3.8, 12.1, 0.92), (3.8, 12.1, 0.92)))]
    m.slab("SLAB-DOME-FEET", [P(0.75, 11.1), P(21.2, 11.1), P(21.2, 24.8), P(0.75, 24.8)], 3.6, 0.20, "plain", [circle(P(x, y), r - 0.12)[::-1] for _, x, y, r, _h in dm], "roof")
    for n, x, y, r, h in dm:
        m.dome("DOME-%s" % n, P(x, y), 3.45, r, h, 0.12, "plain", 24)
    m.slab("ROOF-REAR", [P(0.1, 11.1), P(21.85, 11.1), P(21.85, 25.5), P(0.1, 25.5)], H2 + 0.15, 0.15, "plain", (), "roof")          # PHOTO flat and white over the hot part
    g = H.G(*P(0, 11.1))
    for n, x, y, r, h in dm:
        if "HOT" in n or "WARM" in n:
            for i in range(6):
                a = math.radians(60 * i)
                g.rev(P(x + 0.55 * r * math.cos(a), y + 0.55 * r * math.sin(a)), [(0.16, H2 + 0.15), (0.16, H2 + 0.27), (0.10, H2 + 0.33)], "glass", 10)
        else:
            g.rev(P(x, y), [(0.16, H2 + 0.15), (0.16, H2 + 0.27), (0.10, H2 + 0.33)], "glass", 10)
    m.part("ROOF-GLASS-EYES", g)
    m.slab("SLAB-FRONT", H._grow(ccw(FR), -0.40), H1, 0.30, "plain", [octa(P(x, 5.6), ey, 4.35)[::-1] for x in (5.85, 16.1)], "roof")
    g = H.G(*P(0, 0))
    r = ccw(FR)
    hol = [ccw(octa(P(x, 5.6), ey, 4.55))[::-1] for x in (5.85, 16.1)]
    for z, d, h, mt in ((H1, 0.10, 0.16, "brick"), (H1 + 0.16, 0.26, 0.10, "tile")):
        g.flat(H._grow(r, d), z, h, mt, hol)
    g.face(P(0, 0), P(22, 0), T - 0.5, door, [rect(5.85, 1.50, 0.0, 1.9)], "plaster", -0.5)
    g.face(P(0, 0), P(22, 0), 0.06, rect(5.85, 1.50, 0.0, 1.9), mat="door", proud=-0.70)
    g.face(P(0, 0), P(22, 0), 0.50, rect(5.85, 4.60, B, 4.55), [[(a, max(z, B + 0.01)) for a, z in door]], "yellow", 0.50)           # PHOTO portal block, projection ASSUMED
    g.flat(ccw([P(3.45, -0.62), P(8.25, -0.62), P(8.25, 0), P(3.45, 0)]), 4.55, 0.15, "tile")
    g.ring(P(0, -0.5), P(22, -0.5), door, 0.45, "yellow", 0.03)
    for o in wi:
        g.window(P(0, 0), P(22, 0), T, o, grille=False, frame="yellow", voussoir=0.30)
    g.face(P(22, 0), P(22, 11.1), 0.06, sd, mat="door", proud=-0.45)
    g.window(P(22, 0), P(22, 11.1), T, sw, grille=False, frame="yellow", voussoir=0.25)
    for a, w_ in ((3.6, 0.95), (7.5, 0.80)):
        g.window(P(0, 11.1), P(0, 0), T, arch(a, w_, 0.6, 2.4, "pointed"), grille=False, frame="yellow", voussoir=0.25)
    m.part("FRONT-DETAIL", g)
    for n, x in (("N", 5.85), ("S", 16.1)):                                                 # PLAN 8.7 inside, PHOTO eaves 7.4, tiles 10.9, lantern 11.5
        o = P(x, 5.6)
        w8 = octa(o, ey, 5.05)
        for i in range(8):
            m.wall("WALL-DRUM-%s-%d" % (n, i + 1), w8[i], w8[(i + 1) % 8], H1, 7.05, 0.70, "stone", (), "plain")
        m.dome("DOME-%s-BIG" % n, o, 7.05, 4.65, 3.55, 0.30, "plain")
        g = H.G(*o)
        ring = lambda h: [circle(o, 4.45)[::-1]]
        g.flat(octa(o, ey, 5.15), 7.05, 0.10, "brick", ring(0))
        g.flat(octa(o, ey, 5.22), 7.15, 0.15, "brick", ring(0))
        g.flat(octa(o, ey, 5.35), 7.30, 0.10, "tile", ring(0))
        prev, zp = octa(o, ey, 5.35), 7.40
        g.soft = True
        for i in range(1, 9):                                                               # eight-sided tiled cover
            t = i / 8.0
            z = 7.40 + 3.5 * math.sin(t * math.pi / 2)
            h = 0.80 + 4.55 * math.cos(t * math.pi / 2)
            cur = octa(o, ey, h)
            g.loft(prev, zp, cur, z, "tile")
            prev, zp = cur, z
        g.soft = False
        ln = octa(o, ey, 0.80)
        for i in range(8):
            p_, q_ = ln[i], ln[(i + 1) % 8]
            Lf = math.dist(p_, q_)
            g.face(p_, q_, 0.14, [(0, 10.75), (Lf, 10.75), (Lf, 11.30), (0, 11.30)], [arch(Lf / 2, 0.32, 10.92, 11.22, "round", 8)], "brick")
        g.flat(octa(o, ey, 0.92), 11.30, 0.06, "tile")
        g.loft(octa(o, ey, 0.92), 11.36, octa(o, ey, 0.08), 11.50, "tile")
        m.part("DRUM-%s-DETAIL" % n, g)
        m.prism("BASIN-%s" % n, circle(o, 1.2, 24), 0.0, 0.75, "trim")                       # PLAN 2.4 m, height ASSUMED
    m.slab("FLOOR", [P(0.9, 0.9), P(21.1, 0.9), P(21.1, 24.9), P(0.9, 24.9)], 0.0, 0.30, "paving")
    for k, (p_, q_, t) in enumerate(((P(15.6, 25.4), P(15.6, 29.9), 0.7), (P(15.6, 29.9), P(7.0, 29.9), 0.9), (P(7.0, 29.9), P(7.0, 25.4), 0.8))):
        m.wall("WALL-WOOD-STORE-%d" % (k + 1), p_, q_, B, 3.0, t, "stone", [arch(2.2, 1.6, 0.0, 2.2, "flat")] if k == 0 else ())        # PLAN, height ASSUMED
    m.slab("FLOOR-WOOD-STORE", [P(7.8, 25.4), P(14.9, 25.4), P(14.9, 29.0), P(7.8, 29.0)], 0.0, 0.30, "paving")      # level as the bath, ASSUMED
    m.slab("ROOF-WOOD-STORE", [P(15.8, 25.4), P(15.8, 30.1), P(6.8, 30.1), P(6.8, 25.4)], 3.12, 0.12, "tile", (), "roof")
    return m


# ---------------------------------------------------------------- H09 Haci Hekim mosque
def hhc():
    m = Model("HHC", "Haci Hekim mosque", 67.90, ((0.0, "Pavement at the minaret"), (5.9, "Drum"), (10.0, "Dome")))      # level ASSUMED: nearest survey points 79 and 88 m away, 68.53 and 67.63
    dq = (math.sin(math.radians(156.5)), math.cos(math.radians(156.5)))                     # PUB mihrab direction 155 to 158 degrees
    ee = (-dq[1], dq[0])                                                                    # to the east side
    q0 = ((29854.3 + 29869.3) / 2, (31859.8 + 31864.9) / 2)                                 # PUB map outline +-2 m, middle of the mihrab side
    S, T, H1 = 13.4, 1.10, 5.55                                                             # PLAN (sign at the mosque) 13.4 square, 11.2 room; PHOTO eaves 5.9
    P = lambda x, y: (q0[0] + ee[0] * (x - 7.65) - dq[0] * y, q0[1] + ee[1] * (x - 7.65) - dq[1] * y)      # x from the west corner, y from the mihrab wall to the porch
    B = -0.6
    lo = lambda a, w=1.15: arch(a, w, 0.9, 2.65, "flat")                                    # PHOTO sills and tops
    hi = lambda a: arch(a, 0.80, 3.5, 4.7, "pointed")
    sides = (("SOUTH", P(0, 0), P(S, 0), [9.55, 3.80], True), ("EAST", P(S, 0), P(S, S), [3.9, 9.5], True), ("WEST", P(0, S), P(0, 0), [S - 9.6, S - 3.6], True))      # PLAN places
    for n, p, q, ax, _ in sides:
        ops = [lo(a) for a in ax] + [hi(a) for a in ax]
        m.wall("WALL-%s" % n, p, q, B, H1, T, "stone", ops, "plain")
        g = H.G(*p)
        for a in ax:
            g.window(p, q, T, lo(a), grille=False, frame="trim")
            g.ring(p, q, arch(a, 1.55, 2.70, 3.30, "flat"), 0.28, "brick", 0.02)
            g.window(p, q, T, hi(a), voussoir=0.25, frame="brick")
        m.part("%s-DETAIL" % n, g)
    door = arch(S - 6.75, 1.50, 0.15, 2.60, "flat")
    ax = [S - 2.75, S - 10.6]
    p, q = P(S, S), P(0, S)
    m.wall("WALL-NORTH", p, q, B, H1, T, "stone", [door] + [lo(a) for a in ax], "plain")
    g = H.G(*p)
    g.face(p, q, 0.06, door, mat="door", proud=-0.50)
    g.face(p, q, 0.20, rect(S - 6.75, 2.70, 0.0, 3.70), [door], "trim", 0.12)                # marble portal: frame size ASSUMED
    for a in ax:
        g.window(p, q, T, lo(a), grille=False, frame="trim")
    m.part("NORTH-DETAIL", g)
    c = P(S / 2, S / 2)
    HF, IN = 6.20, 4.90                                                                     # drum almost as wide as the hall (PHOTO), size ASSUMED
    m.slab("SLAB-HALL", H._grow(ccw([P(0, 0), P(S, 0), P(S, S), P(0, S)]), -0.40), H1, 0.30, "plain", [octa(c, ee, IN)[::-1]], "roof")
    g = H.G(*c)
    sq = ccw([P(0, 0), P(S, 0), P(S, S), P(0, S)])
    ho = [ccw(octa(c, ee, IN + 0.1))[::-1]]
    for z, d, h, mt in ((H1, 0.08, 0.10, "brick"), (H1 + 0.10, 0.18, 0.12, "brick"), (H1 + 0.22, 0.30, 0.13, "tile")):
        g.flat(H._grow(sq, d), z, h, mt, ho)
    w8 = octa(c, ee, HF)
    for i in range(8):
        m.wall("WALL-DRUM-%d" % (i + 1), w8[i], w8[(i + 1) % 8], H1, 9.65, HF - IN, "stone", (), "plain")
    rh = [circle(c, 4.85)[::-1]]
    for z, d, h, mt in ((9.65, 0.08, 0.10, "brick"), (9.75, 0.18, 0.12, "brick"), (9.87, 0.32, 0.13, "lead")):
        g.flat(octa(c, ee, HF + d), z, h, mt, rh)
    CR = 12.6                                                                               # crown NOT FOUND, ASSUMED from the low outline on the photo of 2024
    rs = cap_r(5.05, CR - 9.65, 0.75) + 0.02
    b0 = math.atan2(ee[1], ee[0])
    g.loft(octa(c, ee, HF + 0.32), 10.0, [(c[0] + rs * math.cos(b0 + math.radians(-22.5 + 45 * i)), c[1] + rs * math.sin(b0 + math.radians(-22.5 + 45 * i))) for i in range(8)], 10.4, "lead")
    g.rev(c, [(0.14, CR - 0.05), (0.08, CR + 0.2), (0.20, CR + 0.4), (0.05, CR + 0.65), (0.03, CR + 1.0)], "metal", 10)
    m.dome("DOME", c, 9.65, 5.05, CR - 9.65, 0.30, "lead")                                  # PLAN 9.5 across inside
    m.part("DRUM-DETAIL", g)
    m.slab("FLOOR", [P(T, T), P(S - T, T), P(S - T, S - T), P(T, S - T)], 0.15, 0.30, "paving")
    g = H.G(*P(0, 0))                                                                       # mihrab (PLAN place, size ASSUMED)
    p, q = P(1.0, T), P(S - 1.0, T)
    g.face(p, q, 0.15, rect(5.65, 2.60, 0.15, 3.6), [arch(5.65, 1.40, 0.152, 2.60, "pointed")], "trim")
    m.part("MIHRAB", g)
    M = P(S + 0.65, 11.95)                                                                  # minaret at the east side (PLAN)
    m.prism("MINARET-BASE", [P(S, 10.6), P(S + 1.9, 10.6), P(S + 1.9, 13.4), P(S, 13.4)], B, 5.3, "stone")
    g = H.G(*M)
    s8 = octa(M, ee, 1.20)
    for i in range(8):                                                                      # PHOTO blind arches on the eight-sided part
        a, b = s8[i], s8[(i + 1) % 8]
        L = math.dist(a, b)
        o = arch(L / 2, 0.60, 5.6, 7.3, "round")
        g.face(a, b, 0.15, [(0, 5.3), (L, 5.3), (L, 7.8), (0, 7.8)], [o], "brick")
    g.flat(octa(M, ee, 1.06), 5.3, 2.5, "stone")
    g.rev(M, [(1.28, 7.8), (1.05, 9.0), (1.10, 9.0), (1.10, 9.25), (0.98, 9.25), (0.95, 17.9)], "brick", 20)
    g.rev(M, [(1.02, 17.9), (1.10, 18.05), (1.10, 18.15), (1.55, 18.80), (1.60, 18.80), (1.60, 18.95)], "render", 20)
    for i in range(16):
        b0, b1 = math.radians(22.5 * i), math.radians(22.5 * i + 22.5)
        a, b = (M[0] + 1.58 * math.cos(b0), M[1] + 1.58 * math.sin(b0)), (M[0] + 1.58 * math.cos(b1), M[1] + 1.58 * math.sin(b1))
        L = math.dist(a, b)
        g.face(a, b, 0.08, [(0, 18.95), (L, 18.95), (L, 19.9), (0, 19.9)], mat="render")
    g.rev(M, [(0.88, 18.95), (0.88, 22.3), (1.00, 22.35), (1.00, 22.5)], "brick", 20)
    g.rev(M, [(0.98, 22.5), (0.05, 25.2)], "render", 20)                                    # PHOTO tip 25.2, finial 25.7; foot of the cap ASSUMED
    g.rev(M, [(0.05, 25.15), (0.13, 25.35), (0.03, 25.7)], "metal", 8)
    m.part("MINARET-TOP", g, list(zip(s8, s8[1:] + s8[:1])))
    D, hx = 4.6, 0.16                                                                       # timber lean-to porch on the north side (PHOTO 2024), depth PLAN, posts and heights ASSUMED
    for i in range(6):
        x = 0.25 + (S - 0.5) * i / 5.0
        m.column("PORCH-POST-%d" % (i + 1), P(x, S + D - 0.15), 0.0, 2.85, hx, hx, math.atan2(ee[1], ee[0]), "timber")
    m.wall("PORCH-BEAM", P(S, S + D - 0.07), P(0, S + D - 0.07), 2.85, 3.05, 0.16, "timber")
    m.roof("PORCH-ROOF", [P(S + 0.2, S + D + 0.35), P(-0.2, S + D + 0.35), P(-0.2, S), P(S + 0.2, S)], (P(S, S + D), P(0, S + D)), 3.05, math.atan2(1.15, D), 0.12, "timber")
    m.slab("PORCH-FLOOR", [P(0, S), P(S, S), P(S, S + D), P(0, S + D)], 0.0, 0.30, "paving")
    return m


# ---------------------------------------------------------------- H15a Parmakli Mescit
def par():
    m = Model("PAR", "Parmakli Mescit", 72.86, ((0.0, "Floor"), (5.86, "Drum")))            # ground 72.05 = mean of survey points 72.24 and 71.89 (10 and 13 m away); floor 0.81 above it (PLAN)
    e, n = (0.9535, 0.3015), (-0.3015, 0.9535)                                              # SURVEY direction of the south side
    o = (29819.28, 32181.86)
    P = lambda x, y: (o[0] + e[0] * x + n[0] * y, o[1] + e[1] * x + n[1] * y)               # x from the west, y from the south
    W, D, G0, EV = 8.53, 8.64, -1.30, 5.55                                                  # PLAN Ersoy 1983; eaves 5.86 over the floor with the brick course
    s_lo = [rect(a, 0.75, 0.68, 1.86) for a in (2.3, 6.3)]
    s_hi = [rect(a, 0.72, 3.22, 4.08) for a in (2.3, 6.3)]
    m.wall("WALL-SOUTH", P(0, 0), P(7.75, 0), G0, EV, 1.04, "band", s_lo + s_hi, "plain")
    m.wall("WALL-CORNER", P(7.75, 0), P(W, 0.75), G0, EV, 0.90, "band", (), "plain")          # PLAN cut corner
    e_lo = [rect(a - 0.75, 0.81, 0.62, 1.95) for a in (2.39, 5.64)]                         # PLAN Sek. 1, outer width; minaret base starts at 6.25
    m.wall("WALL-EAST", P(W, 0.75), P(W, D), G0, EV, 0.89, "band", e_lo, "plain")
    door = arch(W - 4.35, 1.19, 0.0, 1.85, "flat")
    n_lo = [rect(W - a, 0.85, 0.36, 1.45) for a in (6.6, 2.05)]
    m.wall("WALL-NORTH", P(W, D), P(0, D), G0, EV, 0.90, "band", [door] + n_lo, "plain")
    m.wall("WALL-WEST", P(0, D), P(0, 0), G0, EV, 0.91, "band", (), "plain")
    g = H.G(*P(0, 0))
    p, q = P(0, 0), P(W, 0)
    for a, k in ((2.3, s_lo[0]), (6.3, s_lo[1])):
        g.window(p, q, 1.04, k, grille=False)
        g.ring(p, q, arch(a, 1.40, 1.95, 2.80, "pointed"), 0.25, "brick", 0.02)               # PHOTO/PUB pointed brick arches
    for a, k in ((2.3, s_hi[0]), (6.3, s_hi[1])):
        g.window(p, q, 1.04, k, frame="brick")
        g.ring(p, q, arch(a, 0.95, 4.10, 4.65, "pointed"), 0.20, "brick", 0.02)
    g.face(p, q, 0.06, [(4.3 + 0.35 * math.cos(math.radians(15 * i)), 2.3 + 0.35 * math.sin(math.radians(15 * i))) for i in range(24)], mat="plaster", proud=0.03)       # PUB marble medallion
    p, q = P(W, 0.75), P(W, D)
    for k, a in zip(e_lo, (1.64, 4.89)):
        g.window(p, q, 0.89, k, grille=False)
        g.ring(p, q, arch(a, 1.38, 1.95, 2.78, "pointed"), 0.30, "brick", 0.015)               # PLAN Sek. 4: frame 2.06 x 1.15; the later minaret base covers the end of the second
        g.face(p, q, 0.05, rect(a, 2.06, 2.00, 3.15), [grow(rect(a, 2.06, 2.00, 3.15), -0.05, False)], "brick", 0.01)
    g.ring(p, q, arch(3.265, 0.60, 2.41, 2.95, "round"), 0.14, "brick", 0.02)               # PLAN Sek. 4 small arch between them, 1.19 wide panel
    p, q = P(0, D), P(0, 0)                                                                 # west: one pointed opening, walled up
    wb = arch(D - 4.3, 1.20, 0.30, 2.50, "pointed")
    g.face(p, q, 0.05, wb, mat="rubble", proud=0.01)
    g.ring(p, q, wb, 0.24, "brick", 0.025)
    p, q = P(W, D), P(0, D)
    g.face(p, q, 0.06, door, mat="door", proud=-0.40)
    g.face(p, q, 0.20, rect(W - 4.35, 2.45, 0.0, 3.10), [door], "trim", 0.15)
    for k, a in zip(n_lo, (6.6, 2.05)):
        g.window(p, q, 0.90, k, grille=False)
        g.ring(p, q, arch(W - a, 1.15, 1.70, 2.35, "round"), 0.12, "trim", 0.02)
    room = [P(0.91, 1.04), P(7.64, 1.04), P(7.64, 7.73), P(0.91, 7.73)]
    c = P(4.275, 4.385)
    corner_fill(g, room, 4.36, c, 3.03, 5.53)                                                # PLAN zone of triangles as plain folded faces
    hall = ccw([P(0, 0), P(7.75, 0), P(W, 0.75), P(W, D), P(0, D)])
    ho = [circle(c, 3.20)[::-1]]
    g.flat(H._grow(hall, 0.06), EV, 0.12, "brick", ho)
    g.flat(H._grow(hall, 0.16), EV + 0.12, 0.09, "brick", ho)
    g.flat(H._grow(hall, 0.26), EV + 0.21, 0.10, "tile", ho)
    m.part("HALL-DETAIL", g)
    m.slab("SLAB-DOME-FOOT", H._grow(hall, -0.40), EV, 0.15, "plain", [circle(c, 3.03)[::-1]], "roof")
    w8 = octa(c, e, 3.97)                                                                   # PLAN section 7.93 across, eaves 6.70
    for i in range(8):
        m.wall("WALL-DRUM-%d" % (i + 1), w8[i], w8[(i + 1) % 8], EV, 6.55, 0.75, "band", (), "plain")
    m.dome("DOME", c, 5.53, 3.27, 2.92, 0.25, "plain")                                      # PLAN inside 6.05 across, crown 8.20
    g = H.G(*c)
    g.flat(octa(c, e, 4.05), 6.55, 0.08, "brick", [circle(c, 3.22)[::-1]])
    g.flat(octa(c, e, 4.17), 6.63, 0.09, "tile", [circle(c, 3.22)[::-1]])
    g.loft(octa(c, e, 4.17), 6.72, octa(c, e, 0.02), 9.08, "tile")                           # PLAN top of the roof 9.89 over the ground
    m.part("ROOF-TILES", g)
    m.slab("FLOOR", [P(0.9, 1.0), P(7.65, 1.0), P(7.65, 7.75), P(0.9, 7.75)], 0.0, 0.30, "paving")
    g = H.G(*P(0, 0))                                                                       # mihrab: frame 2.27 wide, 3.64 high, niche 1.0 x 3.07 (PLAN Sek. 2)
    p, q = P(0.6, 1.04), P(8.0, 1.04)
    g.face(p, q, 0.12, rect(3.70, 2.27, 0.0, 3.64), [arch(3.70, 1.0, 0.001, 3.07, "pointed")], "trim")
    m.part("MIHRAB", g)
    # closed porch on the north side
    X0, X1, Y0, Y1, PT = -0.68, 9.85, 7.73, 12.68, 4.25
    m.wall("PORCH-EAST", P(X1, D), P(X1, Y1), G0, PT + 0.9, 0.68, "stone", (), "plain", True, [(0, G0), (Y1 - D, G0), (Y1 - D, PT), (0, PT + 0.75)])
    pd = rect(X1 - 4.30, 1.55, 0.23, 2.45)                                                  # PLAN places and widths, heights ASSUMED
    pw = [rect(X1 - 6.9, 1.50, 1.05, 2.45), rect(X1 - 1.6, 1.50, 1.05, 2.45)]
    ph = rect(X1 - 4.30, 0.90, 2.85, 3.45)
    m.wall("PORCH-NORTH", P(X1, Y1), P(X0, Y1), G0, PT + 0.2, 0.34, "stone", [pd, ph] + pw, "plain", True, [(0, G0), (X1 - X0, G0), (X1 - X0, PT), (0, PT)])
    m.wall("PORCH-WEST", P(X0, Y1), P(X0, Y0), G0, PT + 0.9, 0.68, "stone", (), "plain", True, [(0, G0), (Y1 - Y0, G0), (Y1 - Y0, PT + 0.9), (0, PT)])
    m.wall("PORCH-JOG", P(X0, Y0), P(0, Y0), G0, 5.0, 0.68, "stone", (), "plain")
    m.roof("PORCH-ROOF", [P(X1 + 0.25, Y1 + 0.25), P(X0 - 0.25, Y1 + 0.25), P(X0 - 0.25, D), P(X1 + 0.25, D)], (P(X1, Y1), P(X0, Y1)), PT, math.atan2(0.80, Y1 - D), 0.15, "tile")     # PLAN top 5.20 at the hall wall
    m.slab("PORCH-FLOOR", [P(X0 + 0.6, D), P(X1 - 0.6, D), P(X1 - 0.6, Y1 - 0.3), P(X0 + 0.6, Y1 - 0.3)], 0.23, 0.30, "paving")
    m.slab("PORCH-CEILING", [P(X0 + 0.6, D), P(X1 - 0.6, D), P(X1 - 0.6, Y1 - 0.3), P(X0 + 0.6, Y1 - 0.3)], 3.67, 0.12, "timber")        # PLAN clear height 3.32
    g = H.G(*P(X1, Y1))
    p, q = P(X1, Y1), P(X0, Y1)
    g.face(p, q, 0.06, pd, mat="door", proud=-0.15)
    for k in pw + [ph]:
        g.window(p, q, 0.34, k, grille=False, frame=None, depth=0.12)
    for x in (2.78, 5.82):                                                                  # PLAN two old columns in the north wall
        g.rev(P(x, Y1 - 0.17), [(0.22, 0.0), (0.22, 3.3)], "trim", 14)
    m.part("PORCH-DETAIL", g)
    m.prism("MINARET-BASE", [P(W, 6.23), P(X1, 6.23), P(X1, D), P(W, D)], G0, 4.9, "stone")  # PLAN 2.40 x 1.32 beside the hall, height ASSUMED
    m.slab("MINARET-ROOF", [P(W, 6.05), P(X1 + 0.18, 6.05), P(X1 + 0.18, D), P(W, D)], 5.0, 0.10, "tile", (), "roof")
    return m


BUILD = {"ULU": ulu, "K4": k4, "K3": k3, "UCK": uck, "HHH": hhh, "HHC": hhc, "PAR": par}
