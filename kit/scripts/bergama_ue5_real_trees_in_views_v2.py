# -*- coding: utf-8 -*-
"""Bergama: the real tree species in all view scripts.  v2, 25 Dec 2026 (v2: every second tree mirrored; small olives with the trunk sunk; tree models v3).  Executed right after bergama_ue5_render_v1_96.py and BEFORE the view scripts (they wrap greens and site_plants).
Site trees: species from the project's tree layer (field "species"), place and height of the site file.  Invented trees (near N6, in gaps, far line): same models, in the shares and heights of the project's list."""
R10_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_real_trees_v3.py")
exec(compile(open(R10_, encoding="utf-8-sig").read(), R10_, "exec"), globals())
_SP = json.load(open(os.path.join(IFC_DIR, "tree_species.json"), encoding="utf-8"))
TREE_IDS = ("real_trees",)
SPECIES = {k: MAKER.get("real_%s_full" % k, MAKER.get("real_" + k)) for k in ("pine", "ash", "olive", "plane", "willow", "tamarisk")}
REAL_H = {}
_veg0 = veg


def veg(aid, tint):
    if aid != "real_trees":
        return _veg0(aid, tint)
    n, out = float(sum(_SP["share"].values())), []
    for s_, k in sorted(_SP["share"].items()):
        M = real_tree(s_)
        for i in range(max(1, int(round(40 * k / n)))):      # each mesh as often as its species in the list
            out.append(M[i % len(M)][0])
        for m, h, lo in M:
            REAL_H[m.get_name()] = (s_, h, lo)
    return out


def real_scale(m, rnd, d=None):
    """size of an invented tree: a height between the 10 % and the 90 % value of its species on the site; d = distance to the building (m): the crown stays out of it"""
    s_, h, _lo = REAL_H[m.get_name()]
    H = _SP["heights"][s_]
    b, s = m.get_bounding_box(), rnd.uniform(H[1], H[3]) * 100.0 / h
    return s if d is None else min(s, max(d + 0.8, 1.5) * 100.0 / max(b.max.x, -b.min.x, b.max.y, -b.min.y))


_SRC = open(SRC, encoding="utf-8").read().replace("\r\n", "\n")


def _again(name, *swaps):
    """one function of the render script again with exchanged lines; each old piece must be there exactly once"""
    i = _SRC.index("\ndef %s(" % name) + 1
    j = min(q for q in (_SRC.find(w, i + 5) for w in ("\n\n\ndef ", "\n\n\n_", "\n\n\nSUN", "\n\n\nGRD", "\n\n\n# ----")) if q > 0)
    t = _SRC[i:j] + "\n"
    for a, b in swaps:
        assert t.count(a) == 1, (name, a[:60], t.count(a))
        t = t.replace(a, b)
    exec(compile(t, "real trees: " + name, "exec"), globals())


_i = _SRC.index("            kinds[s_] = kinds.get(s_, 0) + 1\n")
_old = _SRC[_i:_SRC.index("        elif B:\n", _i)]
_again("site_plants", (_old, """            if "species" in q:
                s_ = q["species"]
                by_[q["species_by"]] = by_.get(q["species_by"], 0) + 1
            else:
                by_["FLAG none"] = by_.get("FLAG none", 0) + 1
            kinds[s_] = kinds.get(s_, 0) + 1
            R_ = real_tree(s_)
            m, hm, lo = rnd.choice(R_ if s_ != "olive" else R_[:1] if h > 5.5 else R_[1:])      # the giant old trunk only for olives over 5.5 m
            sc, b_ = h * 100 / hm, m.get_bounding_box()
            wide = (b_.max.x - b_.min.x + b_.max.y - b_.min.y) / 2 * sc / 100
            put(m, p, sc, -lo * sc - 5.0, q["z"], max(0.85, min(1.25, max(q["size"][:2]) / max(wide, 0.1))), rnd.uniform(0, 360), rnd.randrange(3))
            spots.append(tuple(p))
            nt += 1
"""), ("    kinds = {}\n", "    kinds, by_ = {}, {}\n"),
    ('by species (choice of this script by place and height; the file names none but the pine): %s" % (key, ', 'by species (project tree layer; list = same place, step = moved in steps of 0.55 m, nearest = nearest list tree: %s): %s" % (key, by_, '))
_i = _SRC.index('        if s_ == "tamarisk":\n            m, hm, lo = rnd.choice(aras("tamarisk"))\n        else:')
_old = _SRC[_i:_SRC.index("        put(m, (x, y), h * 100 / hm", _i)]
_again("greens", (_old, "        m, hm, lo = rnd.choice(real_tree(s_))\n"))
_again("surroundings", ("unreal.Vector(s * w, s * w, s)", "unreal.Vector(s * w, s * w * (-1 if m.get_name() in REAL_H and not (ox or oy) and int(round(p[0] * 100) + round(p[1] * 100)) % 2 else 1), s)"), ("s = rnd.uniform(700, 1250) / max(H[m], 1.0)", "s = real_scale(m, rnd, d)"), ("put(m, p, s, -25.0)", "put(m, p, s, -8.0, tone=rnd.randrange(3))"),
       ("rnd.uniform(800, 1500) / max(H[m], 1.0), -40.0, yaw=rnd.uniform(0, 360))", "real_scale(m, rnd), -30.0, yaw=rnd.uniform(0, 360), tone=rnd.randrange(3))"),
       ("shade_trees(J, cams, T, put, rnd, dist)", 'shade_trees(J, cams, [m for m in T if REAL_H[m.get_name()][0] in ("ash", "plane", "willow")], put, rnd, dist)'),
       ("(drawn as Poly Haven plants)", "(trees = models of their species, shrubs = Poly Haven)"))
_toned1 = toned


def toned(mi, k):
    """tones 7 and 8 of the site picture (existing ground around the project): paler and greyer"""
    q = _toned1(mi, k)
    if k >= 7 and q and q != mi and q.get_name().startswith("MI_real_"):
        w = ML.get_material_instance_vector_parameter_value(mi, "Tint")
        a = (w.r + w.g + w.b) / 3
        ML.set_material_instance_vector_parameter_value(q, "Tint", unreal.LinearColor(*([1.5 * (0.35 * c + 0.65 * a) for c in (w.r, w.g, w.b)] + [1])))
        ML.update_material_instance(q)
        EAL.save_loaded_asset(q)
    return q