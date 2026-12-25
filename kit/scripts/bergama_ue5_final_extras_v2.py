# -*- coding: utf-8 -*-
"""Bergama: last additions for the finals.  v2, 25 Dec 2026 (v2: green planter kinds, half the flower groups, single flowers between).  Executed inside a job just before the picture starts; FINAL = key of the picture.
h2: low plants in the concrete planter of the site file.  n9: taller grass and flower groups in the near meadow.  All of it additions, not in Archicad."""
_extra0 = EXTRA_PLANTS
PLANTER_KINDS = ("shrub_03", "periwinkle_plant")      # low plants with green leaves for the planter of h2; shrub_04 looked brownish
_sz = lambda m: (max(m.get_bounding_box().max.z - m.get_bounding_box().min.z, 0.01), m.get_bounding_box().min.z)
_ok = lambda m: not any(w in m.get_name().lower() for w in GRASS_SKIP)


def EXTRA_PLANTS(J, Q, put, rnd, out, dist):
    n = _extra0(J, Q, put, rnd, out, dist) if _extra0 else 0
    if FINAL == "h2" and out:
        x0, x1, y0, y1, soil = 4.98 + 0.12, 6.80 - 0.12, -2.32 + 0.12, -1.57 - 0.12, -3.88      # inside of the planter, soil 17 cm under its rim (-3.71)
        a = spawn(unreal.StaticMeshActor, ((x0 + x1) * 50, -(y0 + y1) * 50, (soil - 0.15) * 100), unreal.Rotator(), "BGA_env")
        c = a.get_component_by_class(unreal.StaticMeshComponent)
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        c.set_static_mesh(EAL.load_asset("/Engine/BasicShapes/Cube"))
        c.set_material(0, mat("bank_earth"))
        a.set_actor_scale3d(unreal.Vector(x1 - x0, y1 - y0, 0.30))
        L = [(m,) + _sz(m) for aid, D in LOW.items() if aid in PLANTER_KINDS for m in veg(aid, D[0]) if _ok(m)]
        k = 0
        for i in range(9):
            for j in range(3):
                m, h, lo = rnd.choice(L)
                s = rnd.uniform(36.0, 58.0) / h
                put(m, (x0 + (i + 0.5) * (x1 - x0) / 9 + rnd.uniform(-0.05, 0.05), y0 + (j + 0.5) * (y1 - y0) / 3 + rnd.uniform(-0.05, 0.05)), s, -lo * s, soil, 1.0, rnd.uniform(0, 360), 0)
                k += 1
        log(u"planter of the site file filled: %d low plants and soil (additions)" % k)
        n += k
    if FINAL == "n9":
        c = N6[N6_VIEW]
        ex, ey = c["pos"][:2]
        vl = math.hypot(c["to"][0] - ex, c["to"][1] - ey)
        vx, vy, half = (c["to"][0] - ex) / vl, (c["to"][1] - ey) / vl, math.atan(18.0 / c["lens"]) + 0.05
        G = [(m,) + _sz(m) for a, tn in GRASS.items() for m in veg(a, tn) if _ok(m)]
        FL = [q for q in ([(m,) + _sz(m) for m in veg(a, (1.0, 1.0, 1.0)) if _ok(m)] for a in ("dandelion_01", "celandine_01", "flower_heliophila")) if q]
        ng = nf = 0
        for _ in range(26000):
            r, a = math.sqrt(rnd.uniform(9.0 ** 2, 34.0 ** 2)), rnd.uniform(-half, half)
            if rnd.random() > (13.0 / max(r, 13.0)) ** 1.2:
                continue
            p = (ex + r * (vx * math.cos(a) + vy * math.sin(a)), ey + r * (vy * math.cos(a) - vx * math.sin(a)))
            if abs(p[0] - strip_x(p[1])) < 2.1:                # the mown strip to the open way stays
                continue
            g, f = 0.65 * vn(p[0], p[1], 5.0, 61) + 0.35 * vn(p[0], p[1], 1.7, 62), 0.45 * vn(p[0], p[1], 1.9, 71) + 0.55 * vn(p[0], p[1], 0.8, 72)
            if g > 0.46:
                m, h, lo = rnd.choice(G)
                s = rnd.uniform(34.0, 40.0 + 60.0 * min(1.0, (g - 0.46) * 4.0)) / h
                put(m, p, s, -lo * s, None, 1.0, rnd.uniform(0, 360), 2 if rnd.random() < 0.4 else 0)
                ng += 1
            if FL and rnd.random() < 0.012 + (0.5 * min(0.7, (f - 0.60) * 6.0) if f > 0.60 else 0.0):      # small groups, all kinds mixed, and single ones between
                m, h, lo = rnd.choice(rnd.choice(FL))
                s = rnd.uniform(32.0, 55.0) / h
                put(m, p, s, -lo * s, None, 1.0, rnd.uniform(0, 360), 0)
                nf += 1
        log(u"%snear meadow: %d taller grasses, %d flowers in groups (additions)" % ("" if ng and nf else "FLAG ", ng, nf))
        n += ng + nf
    return n
