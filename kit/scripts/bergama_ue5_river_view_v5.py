# -*- coding: utf-8 -*-
"""Bergama: Begum's river view (sheet C-BEGUM, title picture) with the bank rule of 25 Dec 2026.  v5 (v5: flower groups denser, stones closer together and a little higher; v4: camera between the two big trees, taller mixed grass, flowers, stones; step between bank and lawn covered by tall grass; site file river7, camera to the side, looking across the seat steps)
Run inside the job, after bergama_ue5_render_v1_93.py has been executed into the same globals; needs the files of bergama_ue5_river_banks_v1.py.
Bank rule: slopes near the water of 10 - 37 degrees = closed grass a little deeper than the lawn, blades 10 - 25 cm, no single bushes; steeper = set boulders with grass in the joints.
Reeds only where the site file has them, as loose groups with gaps, high in the middle and lower at the rim. No reeds or loose stones of this script's own."""
import hashlib
SITE_OF["begum_paved"] = "begum_river7"
SITE_RULES.insert(0, (r"Terrain", r"meadow bank", "meadow"))
SITE_RULES.insert(0, (r"Terrain", r"stone bank", "meadow"))      # between the boulders: grass
_h = MAT["lawn"][1]
MAT["meadow"] = (MAT["lawn"][0], "%02X%02X%02X" % tuple(int(int(_h[i:i + 2], 16) * k) for i, k in ((0, 0.80), (2, 0.86), (4, 0.80)))) + tuple(MAT["lawn"][2:])
CONTRAST["meadow"], PATCH["meadow"] = CONTRAST.get("lawn", 1.0), 1.0
if "lawn" in JOINT:
    JOINT["meadow"] = JOINT["lawn"]
_VIEWS = {
    "T2": {"pos": (52.0, -69.0), "eye": 1.6, "to": (43.0, -4.0), "lens": 26.0, "shift": -0.07, "ev": {"soft": -0.20}, "why": "title picture: across the seat steps and the stream from the south promenade, Begum's building behind the park, sky free at the upper left"},
    "T1": dict(CAMS["begum"]["T1"]),
}
CAMS["begum_paved"] = {k: _VIEWS[k] for k in _VIEWS if k in RIVER_VIEWS}
_greens, _site_plants, _aras = greens, site_plants, aras


def bank_grass(put, gr, cams):
    """v4: mixed grass 15 - 60 cm in patches, flowers in groups, a strip of tall grass over the step between bank and lawn (river7) and along the water, stones in groups half sunk at the water; all additions"""
    rnd = random.Random(77)
    size = lambda m: (max(m.get_bounding_box().max.z - m.get_bounding_box().min.z, 0.01), m.get_bounding_box().min.z)
    G = [(m,) + size(m) for a, tn in GRASS.items() for m in veg(a, tn) if not any(w in m.get_name().lower() for w in GRASS_SKIP)]
    FL = [q for q in ([(m,) + size(m) for m in veg(a, (1.0, 1.0, 1.0)) if not any(w in m.get_name().lower() for w in GRASS_SKIP)] for a in ("dandelion_01", "celandine_01", "flower_heliophila")) if q]
    low = [q.lower() for q in gr.names]
    bank, stone, water, lawn = ([w in q for q in low] for w in ("meadow bank", "stone bank", "water", "grass"))
    is_ = lambda T, i, j: 0 <= i < gr.n and 0 <= j < gr.n and gr.k[i][j] >= 0 and T[gr.k[i][j]]
    n, area, S = {"grass": 0, "strip": 0, "edge": 0, "flowers": 0}, 0.0, []

    def tuft(kind, x, y, h, L):
        p = (x + rnd.uniform(-0.5, 0.5) * gr.c, y + rnd.uniform(-0.5, 0.5) * gr.c)
        z = gr.at(p)[0]
        if z is not None and L:
            m, hm, lo = rnd.choice(L)
            put(m, p, h / hm, -lo * h / hm, z, 1.0, rnd.uniform(0, 360), 2 if rnd.random() < 0.4 else 0)
            n[kind] += 1
    for i in range(gr.n):
        for j in range(gr.n):
            if not (is_(bank, i, j) or is_(stone, i, j)):
                continue
            x, y, best = gr.x0 + (i + 0.5) * gr.c, gr.y0 + (j + 0.5) * gr.c, 999.0
            for c in cams:
                dx, dy, vx, vy = x - c["pos"][0], y - c["pos"][1], c["to"][0] - c["pos"][0], c["to"][1] - c["pos"][1]
                if abs(math.atan2(dx * vy - dy * vx, dx * vx + dy * vy)) < math.atan(18.0 / c["lens"]) + 0.08:
                    best = min(best, math.hypot(dx, dy))
            if best > 110:
                continue
            area += gr.c * gr.c
            part, thin = (1.0 if is_(bank, i, j) else 0.2) * gr.c * gr.c, (6.0 / max(best, 6.0)) ** 0.95
            tall = min(1.0, max(0.0, 2.6 * (0.65 * vn(x, y, 6.0, 31) + 0.35 * vn(x, y, 1.8, 32)) - 0.75))      # patches of taller grass
            for _ in range(int(230.0 * thin * part + rnd.random())):
                tuft("grass", x, y, 14.0 + 10.0 * rnd.random() + 36.0 * tall * rnd.random() ** 0.7, G)
            f = 0.6 * vn(x, y, 4.5, 41) + 0.4 * vn(x, y, 1.5, 42)
            if FL and f > 0.52:                              # one kind of flower to a group
                for _ in range(int(110.0 * thin ** 0.6 * part * min(1.0, (f - 0.52) * 8.0) + rnd.random())):
                    tuft("flowers", x, y, rnd.uniform(22.0, 42.0), FL[int(vn(x, y, 9.0, 43) * 0.999 * len(FL))])
            near = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a or b)]
            z = gr.z[i][j]
            if any(is_(lawn, i + a, j + b) and gr.z[i + a][j + b] > z + 0.08 for a, b in near):
                for _ in range(int(70.0 * gr.c * gr.c * max(1.0, 4.0 * thin) + rnd.random())):
                    tuft("strip", x, y, rnd.uniform(34.0, 55.0), G)
            if any(is_(water, i + a, j + b) for a, b in near):
                for _ in range(int(60.0 * gr.c * gr.c * max(1.0, 4.0 * thin) + rnd.random())):
                    tuft("edge", x, y, rnd.uniform(16.0, 40.0), G)
                q = 0.65 * vn(x, y, 6.5, 51) + 0.35 * vn(x, y, 2.5, 52)
                if q > 0.50 and rnd.random() < 0.95:         # stones in groups with gaps, big ones in the middle of a group
                    w = 0.30 + 1.3 * min(1.0, (q - 0.50) * 4.0) * rnd.random() ** 1.6
                    S.append((x + rnd.uniform(-0.25, 0.25), y + rnd.uniform(-0.25, 0.25), z, w))
    if S:
        M = stone_meshes()
        for k, m in enumerate(M):
            xf = [unreal.Transform(unreal.Vector(x * 100, -y * 100, (z + 0.07 * w) * 100), unreal.Rotator(roll=rnd.uniform(-10, 10), pitch=rnd.uniform(-10, 10), yaw=rnd.uniform(0, 360)), unreal.Vector(w, w * rnd.uniform(0.85, 1.1), w * rnd.uniform(0.8, 1.05)))
                  for x, y, z, w in S[k::len(M)]]
            if xf:
                scatter(m, xf, "BGA_bank_stones_%d" % k).get_component_by_class(unreal.InstancedStaticMeshComponent).set_material(0, mat("rock" if k % 2 else "rock_moss"))
    log(u"bank of %.0f m2 in the pictures (additions): %s, %d stones of four own shapes at the water line" % (area, u", ".join(u"%d %s" % (v, k) for k, v in n.items()), len(S)))
    if not n["grass"] or not n["flowers"] or not n["strip"]:
        log(u"FLAG bank planting: a part is missing")


def stone_meshes():
    src = os.path.join(UEC, "stones", "stones.glb")
    dst = "%s/Stones/%s" % (GP, hashlib.sha256(open(src, "rb").read()).hexdigest()[:10])
    get = lambda: [m for m in (EAL.load_asset(p) for p in (EAL.list_assets(dst, recursive=True) if EAL.does_directory_exist(dst) else [])) if isinstance(m, unreal.StaticMesh)]
    if not get():
        pa = unreal.ImportAssetParameters()
        sp(pa, is_automated=True)
        unreal.InterchangeManager.get_interchange_manager_scripted().import_asset(dst, unreal.InterchangeManager.create_source_data(src), pa)
        for m in get():
            nanite_off(m)
        EAL.save_directory(dst, only_if_is_dirty=False, recursive=True)
    return get()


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


MAT["rock_moss"] = (MAT["rock"][0], "6E7358", 0.62) + tuple(MAT["rock"][3:])      # v2: foot of the stones at the water line
for T_ in (CONTRAST, JOINT):
    if "rock" in T_:
        T_["rock_moss"] = T_["rock"]
SITE_RULES.insert(0, (r"Boulder", r"moss", "rock_moss"))
