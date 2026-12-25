# -*- coding: utf-8 -*-
"""Bergama: Begum's river view (sheet C-BEGUM, title picture) with the bank rule of 25 Dec 2026.  v1
Run inside the job, after bergama_ue5_render_v1_93.py has been executed into the same globals; needs the files of bergama_ue5_river_banks_v1.py.
Bank rule: slopes near the water of 10 - 37 degrees = closed grass a little deeper than the lawn, blades 10 - 25 cm, no single bushes; steeper = set boulders with grass in the joints.
Reeds only where the site file has them, as loose groups with gaps, high in the middle and lower at the rim. No reeds or loose stones of this script's own."""
SITE_OF["begum_paved"] = "begum_river4"
SITE_RULES.insert(0, (r"Terrain", r"meadow bank", "meadow"))
SITE_RULES.insert(0, (r"Terrain", r"stone bank", "meadow"))      # between the boulders: grass
_h = MAT["lawn"][1]
MAT["meadow"] = (MAT["lawn"][0], "%02X%02X%02X" % tuple(int(int(_h[i:i + 2], 16) * k) for i, k in ((0, 0.80), (2, 0.86), (4, 0.80)))) + tuple(MAT["lawn"][2:])
CONTRAST["meadow"], PATCH["meadow"] = CONTRAST.get("lawn", 1.0), 1.0
if "lawn" in JOINT:
    JOINT["meadow"] = JOINT["lawn"]
_VIEWS = {
    "T2": {"pos": (72.0, -69.5, 0.55), "to": (32.0, -10.0), "lens": 26.0, "shift": 0.16, "why": "title picture: along the stream from the south promenade, eye 1.55 m, Begum's building behind the park, sky free at the upper left"},
    "T1": dict(CAMS["begum"]["T1"]),
}
CAMS["begum_paved"] = {k: _VIEWS[k] for k in _VIEWS if k in RIVER_VIEWS}
_greens, _site_plants, _aras = greens, site_plants, aras


def bank_grass(put, gr, cams):
    """blades 10 - 25 cm on the grass bank, a fifth as many in the joints of the stone bank; thinner with the distance"""
    rnd = random.Random(77)
    G = [(m, max(m.get_bounding_box().max.z - m.get_bounding_box().min.z, 1.0)) for a, tn in GRASS.items() for m in veg(a, tn) if not any(w in m.get_name().lower() for w in GRASS_SKIP)]
    part = [1.0 if "meadow bank" in q.lower() else 0.2 if "stone bank" in q.lower() else 0.0 for q in gr.names]
    n = area = 0
    for i in range(gr.n):
        for j in range(gr.n):
            if gr.k[i][j] < 0 or not part[gr.k[i][j]]:
                continue
            x, y, best = gr.x0 + (i + 0.5) * gr.c, gr.y0 + (j + 0.5) * gr.c, 999.0
            for c in cams:
                dx, dy, vx, vy = x - c["pos"][0], y - c["pos"][1], c["to"][0] - c["pos"][0], c["to"][1] - c["pos"][1]
                if abs(math.atan2(dx * vy - dy * vx, dx * vx + dy * vy)) < math.atan(18.0 / c["lens"]) + 0.08:
                    best = min(best, math.hypot(dx, dy))
            if best > 110:
                continue
            area += gr.c * gr.c
            for _ in range(int(260.0 * (6.0 / max(best, 6.0)) ** 1.5 * gr.c * gr.c * part[gr.k[i][j]] + rnd.random())):
                p = (x + rnd.uniform(-0.5, 0.5) * gr.c, y + rnd.uniform(-0.5, 0.5) * gr.c)
                z = gr.at(p)[0]
                if z is not None and G:
                    m, h = rnd.choice(G)
                    put(m, p, (10.0 + 15.0 * rnd.random() ** 1.3 * (0.5 + 0.5 * vn(p[0], p[1], 5.0, 31))) / h, 0.0, z, 1.0, rnd.uniform(0, 360), 2 if rnd.random() < 0.4 else 0)
                    n += 1
    log(u"bank grass: %d clumps, 10 - 25 cm, on %.0f m2 of bank in the pictures (addition)" % (n, area))
    if not n:
        log(u"FLAG bank grass: none planted")


def greens(key, J, cams, put, gr, spots, dist):
    global aras
    aras = lambda kind: [] if kind == "reed" else _aras(kind)      # no reeds and no loose stones beside those of the site file
    try:
        _greens(key, J, cams, put, gr, spots, dist)
    finally:
        aras = _aras
    log(u"  0 own reeds is wanted here (river view), the FLAG above about reeds can be ignored")
    bank_grass(put, gr, cams)


def site_plants(key, T, put, rnd, spots):
    reeds, cnt = set(w[0].get_name() for w in _aras("reed")), [0, 0]

    def put2(m, p, s, dz=0.0, z=None, w=1.0, yaw=None, tone=0):
        if m.get_name() in reeds:
            c = (vn(p[0], p[1], 1.4, 21) - 0.36) / 0.40
            cnt[c > 0] += 1
            if c <= 0:
                return
            s *= 0.42 + 0.58 * min(1.0, c) ** 0.6
        put(m, p, s, dz, z, w, yaw, tone)
    r = _site_plants(key, T, put2, rnd, spots)
    log(u"reeds of the site file: %d stems drawn, %d left out for the gaps" % (cnt[1], cnt[0]))
    return r
