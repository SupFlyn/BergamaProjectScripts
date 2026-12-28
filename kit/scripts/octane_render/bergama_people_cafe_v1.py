# -*- coding: utf-8 -*-
"""Bergama: guests and staff of the cafe, each made for one place: head turned to the person or thing they deal with, fingers closed round the cup.  v1, 28 Dec 2026.  Uses bergama_people_jobs_v1.py beside it
Aras 28 Dec on the cafe picture: "make people look at each other actually or looking to waitress looking at what they are interacting with"; on the hands: "they are not really interacting"
make : blender -b --factory-startup --python bergama_people_cafe_v1.py -- make <Human Generator content folder> <kit folder> <work folder> <part> <parts>
merge: blender -b --factory-startup --python bergama_people_cafe_v1.py -- merge <content> <kit> <work>       adds them to kit.json and people_cast.json, contact sheet people_jobs_sheet.png
Works when no line has FLAG: every finger reaches the cup (gap under 1.5 cm) and every head looks within 3 degrees of its target."""
import os, sys
_D2 = os.path.dirname(os.path.abspath(__file__))
_J = open(os.path.join(_D2, "bergama_people_jobs_v1.py"), encoding="utf-8").read()
# people close to the camera (Aras 28 Dec: "faces and hairs and etc. can be much more realistic"): skin colour and normal picture at 4k with its own roughness picture, clear coat on the eyes, denser hair, clothes at 1k.  Their files end in _h, the plain ones stay
HERO = {"job_caf_front_w": 4096, "job_caf_front_m": 4096, "job_caf_tray": 2048, "job_caf_guest": 2048}
IRIS = {"job_caf_front_m": "4A2F1E"}                       # brown; the preset draws a colour of its own each time
HERO_LIMIT = {"skin": 60000, "shoes": 12000, "hair": 60000, "eye": 12000}


def hero_size(key, kind, name, size):
    if key not in HERO:
        return size
    return HERO[key] if kind == "skin" else 2048 if kind == "hair" else 1024      # clothes at 1k: at 2k the cafe picture needed 7.65 of 8 GB


def hero_normal(m, key, kind):
    """the source's own normal picture, up to the size of the colour picture, once per source and size"""
    c = [n.image for n in m.node_tree.nodes if n.bl_idname == "ShaderNodeTexImage" and n.image and re.search(r"norm|_N(_|\.|$)", n.image.name, re.I) and "aged" not in n.image.name]
    if not c:
        return None
    n = min(hero_size(key, kind, "", 1024), max(c[0].size))
    name = "hg_nor_" + re.sub(r"\W+", "_", re.sub(r"\.\d{3}$", "", c[0].name)).strip("_").lower() + "_%d" % n
    rel = "tex/%s.jpg" % name
    if not os.path.isfile(os.path.join(KIT, rel)):
        q = c[0].copy(); q.scale(n, n)
        a = np.empty(n * n * 4, np.float32); q.pixels.foreach_get(a)
        bpy.data.images.remove(q)
        tmp = save(a.reshape(n, n, 4)[..., :3], name + "_part%d" % PART, True)
        os.replace(os.path.join(KIT, tmp), os.path.join(KIT, rel))
    return rel


def hero_streaks(n):
    """light and dark strands: the strands of the hair picture run upright, every one gets its own brightness"""
    r = np.random.RandomState(7)
    v = sum(np.interp(np.arange(n) / n * k, np.arange(k + 1), r.normal(0, s, k + 1)) for k, s in ((90, .16), (400, .22)))
    return np.clip(1.5 + 1.5 * v, .7, 2.6)[None, :, None]      # lighter as a whole too: against the window the hair was one black mass


def comb(key, o, c):
    """loose hairs that stand off the head go: thinner than a pixel, they end as a smoky veil round the hair (Aras 28 Dec: "her hair has some kind of artifact around it")"""
    import bmesh
    b = bmesh.new(); b.from_mesh(o.data)
    F = list(b.faces)
    q = np.array([f.calc_center_median()[:] for f in F]) - np.array(c[:])
    r = np.linalg.norm(q, axis=1)
    i = ((np.arctan2(q[:, 1], q[:, 0]) / (2 * np.pi) + .5) * 18).astype(int) % 18
    j = np.clip((np.arcsin(np.clip(q[:, 2] / np.maximum(r, 1e-6), -1, 1)) / np.pi + .5) * 10, 0, 9).astype(int)
    far = np.zeros(len(F), bool)
    for k in set(zip(i, j)):
        m = (i == k[0]) & (j == k[1])
        if m.sum() > 20:
            far |= m & (r > np.percentile(r[m], 75) + .008)
    bmesh.ops.delete(b, geom=[f for f, x in zip(F, far) if x], context="FACES")
    b.to_mesh(o.data); b.free()
    log("  %s: %d of %d faces of loose hair away" % (key, far.sum(), len(F)))


def hero_row(M, key, kind, m, rmap, file):
    if kind == "skin":
        M["skin"] = True
        if rmap is not None:
            M["rough_map"] = save(np.repeat(rmap[..., :1], 3, 2), file + "_r", True)
            log("  %s: skin roughness %.2f to %.2f" % (key, *np.percentile(rmap[..., 0][rmap[..., 0] > .002], (5, 95))))
        else:
            log("FLAG", key, "no roughness picture of the skin")
    elif kind == "eye":                                     # wet: a clear coat on the ball (the outer shell of the library as glass made the white of the eye black in Octane)
        M["eye"] = True


_K = "exec(compile(_T[:_T.index('\\nif MODE"
assert _J.count(_K) == 1
_J = _J.replace(_K, """for _a, _b in HERO_EDITS:
    _r(_a, _b)
""" + _K)
HERO_EDITS = [
    ('quality="high" if q == "regular_hair" else "medium"', 'quality=("ultra" if q == "regular_hair" else "high") if key in HERO else "high" if q == "regular_hair" else "medium"'),
    ('thin(o, LIMIT[kind] if kind != "cloth"', 'thin(o, HERO_LIMIT[kind] if key in HERO and kind != "cloth" else LIMIT[kind] if kind != "cloth"'),
    ('or "lash" in name else 1024\n', 'or "lash" in name else 1024\n        size = hero_size(key, kind, name, size)\n'),
    ('rou = bake(o, "Roughness", 128, True) if kind != "hair" else {}\n', 'rou = bake(o, "Roughness", 128, True) if kind != "hair" else {}\n        rmap = bake(o, "Roughness", 2048, True) if key in HERO and kind == "skin" else {}\n'),
    ('bpy.data.images.new("bake", size, size,', 'bpy.data.images.new("bake", size if i in used else 8, size if i in used else 8,'),
    ('file = tag.replace("|", "__")', 'file = tag.replace("|", "__") + ("_h" if key in HERO else "")'),
    ('else normal_map(me.materials[i])', 'else hero_normal(me.materials[i], key, kind) if key in HERO else normal_map(me.materials[i])'),
    ('            slots[i] = bpy.data.materials.new(tag)\n', '            if key in HERO:\n                hero_row(mats[tag], key, kind, me.materials[i], rmap.get(i), file)\n            slots[i] = bpy.data.materials.new(tag)\n'),
    ('path = "models/%s.blend" % key', 'path = "models/%s%s.blend" % (key, "_h" if key in HERO else "")'),
    ('g = np.clip((g - .06) / .3, 0, 1)', 'a = a * hero_streaks(size) if key in HERO and "haircards" in name else a\n                g = np.clip((g - .30) / .30, 0, 1) if key in HERO and "haircards" in name else .75 * np.clip((g - .15) / .8, 0, 1) if key in HERO and "beard" in name else np.clip((g - .06) / (.75 if key in HERO and "brow" in name else .3), 0, 1)'),
    ('    h.age.set(age)\n', '    h.age.set(age)\n    if key in IRIS:\n        h.eyes.iris_color.value = (*lin(IRIS[key]), 1)\n'),
]
exec(compile(_J[:_J.index('\nif MODE == "make":\n    begin()')], "bergama_people_jobs_v1.py", "exec"), globals())
_TAIL = _J[_J.index('\nif MODE == "make":\n    begin()'):]
C.update(salmon="B5674F")
G_F, G_M, DS_ = "HG_Leather_Sneakers_Female", "HG_Suede_Sneakers_Male", "HG_Suede_Dress_Shoe"
# key: (row as in the cast, job, act, gear, season);  look: degrees to the person's left (minus = right), degrees down;  hand that acts
P_ = {
    "job_caf_front_w": (("female", "Luna", 34, 167, (), "Bob Long", "dark", "Presentation", "salmon", "salmon", "char", G_F, "offwhite", "HG_sitting_straight", "sit", "table"), "cafe guest", "cup", ()),
    "job_caf_front_m": (("male", "Kent", 38, 183, (), "Short Side Part", "black", "Summer_Lawyer", "offwhite", "offwhite", "dark", G_M, "brown", "HG_sitting_straight", "sit", "table"), "cafe guest", "speak", ()),
    "job_caf_mid_w": (("female", "Abby", 27, 168, (), "Medium Side Part", "chestnut", "Smart_Casual", "greygreen", "greygreen", "denim", G_F, "offwhite", "HG_sitting_straight", "sit", "table"), "cafe guest", "speak", ()),
    "job_caf_mid_m": (("male", "Theo", 31, 179, (), "Short Side Part", "dark", "Skinny_Look", "slate", "slate", "stone", G_M, "sand", "HG_sitting_straight", "sit", "table"), "cafe guest", "cup", ()),
    "job_caf_out_w": (("female", "Rose", 58, 164, ("overweight", .15), "Bob Short", "grey", "Summer_Lawyer", "wine", "wine", "char", DS_, "brown", "HG_sitting_straight", "sit", "table"), "cafe guest", "cup", ()),
    "job_caf_out_m": (("male", "Julius", 60, 177, ("overweight", .15), "Slicked Back", "grey", "Relaxed_Office", "sand", "sand", "dark", DS_, "brown", "HG_sitting_straight", "sit", "table"), "cafe guest", "speak", ()),
    "job_caf_tray": (("female", "Asian 6", 24, 168, (), "Bob Short", "dark", "Stock_Exchange", "offwhite", "offwhite", "char", DS_, "brown", "HG_walking_3", "walk"), "cafe staff", "tray", ("apron", "tray")),
    "job_caf_guest": (("male", "Cole", 36, 181, (), "Slicked Back Side Part", "chestnut", "Weekend_Warrior", "navy", "navy", "sand", "HG_Leather_Sneakers_Male", "offwhite", "HG_Walking", "walk"), "cafe guest", "stroll", ()),
}
LOOK = {"job_caf_front_w": (45, 0, "R"), "job_caf_front_m": (-45, 2, "L"), "job_caf_mid_w": (0, 0, "R"), "job_caf_mid_m": (0, 3, "R"), "job_caf_out_w": (-45, 0, "L"), "job_caf_out_m": (45, 0, "R"), "job_caf_tray": (10, 14, "L"), "job_caf_guest": (0, 4, "R")}
CAST = {k: v[0] for k, v in P_.items()}
JOBS = {k: dict(job=v[1], act=v[2], gear=v[3], season=v[4] if len(v) > 4 else None) for k, v in P_.items()}
SEAT = float(os.environ.get("BGA_SEAT", ".46"))             # height of the chair they sit on
LIFT = {"job_caf_front_w": -.005, "job_caf_front_m": .021, "job_caf_mid_w": .008, "job_caf_mid_m": .049, "job_caf_out_w": -.026, "job_caf_out_m": .029}      # metres; the soles of these people do not end exactly at the floor when they sit on SEAT, the hands follow the real table
CUP, _posed_job, _gear = {}, posed_job, gear


def gaze(P, left, down):
    """chest, neck and head share the turn; the head ends exactly at the target -> what is left in degrees"""
    a, d = math.radians(left), math.radians(down)
    want = Vector((math.sin(a) * math.cos(d), -math.cos(a) * math.cos(d), -math.sin(d)))
    rest = P.r.data.bones["head"].matrix_local.to_3x3().inverted()
    fwd = lambda: (P.b["head"].matrix.to_3x3() @ rest @ Vector((0, -1, 0))).normalized()
    for n, k in (("spine.002", .10), ("spine.003", .15), ("neck", .30)):
        P.turn(n, Matrix.Rotation(a * k, 3, "Z"))
    P.turn("head", fwd().rotation_difference(want).to_matrix())
    return math.degrees(fwd().angle(want))


def wrap(P, s, C_, axis, r):
    """closes fingers and thumb of hand s round an upright cup of radius r -> largest gap in metres"""
    axis = Vector(axis).normalized()
    flat = lambda v: v - axis * v.dot(axis)
    worst = 0
    chains = [["f_%s.%s.%s" % (f, j, s) for j in ("01", "02", "03")] for f in ("index", "middle", "ring", "pinky")] + [["thumb.02." + s, "thumb.03." + s]]
    for ch in chains:
        for i, n in enumerate(ch):
            bpy.context.view_layer.update()
            J, T_ = P.b[n].head.copy(), P.b[n].tail.copy()
            v = T_ - J
            def far(q):
                return flat(J + Matrix.Rotation(q, 3, axis) @ v - C_).length
            sgn = 1 if far(.05) < far(-.05) else -1
            goal = r + (.011 if i < len(ch) - 1 else .008)
            q = next((k * .02 for k in range(0, 70) if far(sgn * k * .02) <= goal), None)
            if q is None:
                q = min((k * .02 for k in range(0, 70)), key=lambda k: far(sgn * k))
            P.turn(n, Matrix.Rotation(sgn * q, 3, axis))
        bpy.context.view_layer.update()
        gap = flat(P.b[ch[-1]].tail - C_).length - r
        worst = max(worst, gap)
    return worst


def stroll(P):
    """a calm short step (Aras 28 Dec on the library's walk: "this guys animation is weird"): left foot in front on its heel, right foot behind on its ball, the right arm swings forward"""
    o, zf = standing(P)
    c = (P.at("thigh.L") + P.at("thigh.R")) / 2
    P.move(Vector((0, 0, -.045)))                           # the legs stand apart: the hips come down
    L = (P.at("toe.R") - P.at("foot.R")).length
    flat, ball = math.atan(.42), math.radians(44)           # slope of the foot bone: standing, and with the heel up
    up = L * (math.sin(ball) - math.sin(flat))
    miss = [P.leg("L", (c.x + .05, c.y - .23, zf + .006), (.08, -1, 0), (.12, -1, -.24)),
            P.leg("R", (c.x - .05, c.y + .22 - L * (math.cos(flat) - math.cos(ball)), zf + up), (-.08, -1, 0), (-.12, -1, -math.tan(ball)))]
    P.turn("toe.R", Matrix.Rotation(flat - ball, 3, "X"))   # the toes stay on the floor
    P.bend(2)
    P.turn("spine.003", Matrix.Rotation(math.radians(4), 3, "Z"))      # the shoulders turn against the step
    for s, k, a in (("L", 1, -15), ("R", -1, 17)):          # degrees forwards
        a, b = math.radians(a), math.radians(a + 17)
        P.aim("upper_arm." + s, "forearm." + s, P.at("upper_arm." + s) + Vector((k * .12, -math.sin(a), -math.cos(a))))
        P.aim("forearm." + s, "hand." + s, P.at("forearm." + s) + Vector((k * .01, -math.sin(b), -math.cos(b))))
        P.hand(s, (-k * .03, -math.sin(b) - .05, -math.cos(b)), (-k, .15, 0), 13)
    return dict(short_by_m=[round(m, 3) for m in miss])


def posed_job(key, rig, role, extra):
    act, P = JOBS[key]["act"], Pose(rig)
    left, down, s = LOOK[key]
    if act == "stroll":
        note = stroll(P)
        note["look_off_deg"] = round(gaze(P, left, down), 1)
        return note
    if act == "tray":
        note = _posed_job(key, rig, role, extra)
        note["look_off_deg"] = round(gaze(P, left, down), 1)
        return note
    note = _posed(key, rig, role, extra)                    # legs, height of the hips
    P.straight()
    P.bend(7)
    note["look_off_deg"] = round(gaze(P, left, down), 1)
    hip = (P.at("thigh.L") + P.at("thigh.R")) / 2
    top = min(P.at("heel.02." + q).z for q in "LR") - .02 + TABLE + LIFT.get(key, 0)      # table top; the pose already lifts the hips to SEAT
    q = "L" if s == "R" else "R"

    def side(t):
        return 1 if t == "L" else -1
    k = side(q)                                             # the quiet arm lies on the table
    miss = [P.reach("upper_arm." + q, "forearm." + q, "hand." + q, Vector((hip.x + k * .10, hip.y - .37, top + .030)), (k, .1, -.3))]
    P.hand(q, (-k * .75, -.65, -.02), (0, 0, -1), 3)      # flat on the table; with 9 degrees the hand stood on its fingertips
    k = side(s)
    if act == "cup":
        r = .038
        d, n = Vector((-k * .45, -.88, .12)).normalized(), Vector((-k * .88, .45, 0)).normalized()      # fingers point past the cup, the palm looks at it
        at = Vector((hip.x + k * .09, hip.y - .33, top + .20))      # middle of the cup, free above the table
        wrist = at - n * (r + .020) - d * .078
        miss.append(P.reach("upper_arm." + s, "forearm." + s, "hand." + s, wrist, (k * .7, .25, -1)))
        P.hand(s, d, n, 0)
        palm = P.at("hand." + s).lerp(P.at("f_middle.01." + s), .86)
        at = palm + n * (r + .024)
        P.aim("thumb.01." + s, "thumb.02." + s, P.at("thumb.01." + s) + n * .8 + Vector((0, -.25, .1)))
        gap = wrap(P, s, at, (0, 0, 1), r)
        note["cup_gap_m"] = round(gap, 3)
        if gap > .015:
            log("FLAG", key, "a finger stands %.3f m off the cup" % gap)
        CUP[key] = (P.r.matrix_world @ at, r)
    else:                                                   # speaks: an open hand before the chest
        miss.append(P.reach("upper_arm." + s, "forearm." + s, "hand." + s, Vector((hip.x + k * .20, hip.y - .33, top + .20)), (k * .8, .3, -1)))
        P.hand(s, (-k * .10, -1, .35), (-k * .75, 0, .65), 13)
    note["short_by_m"] = [round(m, 3) for m in miss]
    if note["look_off_deg"] > 3:
        log("FLAG", key, "looks %.1f degrees past the target" % note["look_off_deg"])
    return note


def cup(c, r, h=.095):
    """a white cup without a handle, 3 mm wall, coffee in it"""
    n, V, F = 56, [], []
    z0 = c.z - h * .55
    for rr, z in ((r * .72, 0), (r * .80, .004), (r * .97, h * .35), (r, h * .7), (r, h - .001), (r - .0015, h), (r - .003, h - .001), (r - .003, h * .7), (r * .97 - .003, h * .35), (r * .74, .006)):
        V += [Vector((c.x + rr * math.cos(6.28319 * i / n), c.y + rr * math.sin(6.28319 * i / n), z0 + z)) for i in range(n)]
    for a in range(9):
        F += [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for i in range(n)]
    F += [tuple(range(n))[::-1], tuple(range(9 * n, 10 * n))]
    W = [Vector((c.x + (r - .0035) * math.cos(6.28319 * i / n), c.y + (r - .0035) * math.sin(6.28319 * i / n), z0 + h * .78)) for i in range(n)]
    out = [body("cup", V, F, "EFEDE8", .18), body("coffee", W, [tuple(range(n))], "3B2415", .08)]
    for q in out:
        q[2].data.shade_smooth()
    return out


_apron = apron


def apron(ups, low, hip, neck, hexa):
    """the apron with two woven straps over the shoulders, laid on the shirt by rays (the straps of the jobs script follow its faces and look torn)"""
    from mathutils.bvhtree import BVHTree
    out = [q for q in _apron(ups, low, hip, neck, hexa) if q[1] != "apron_strap"]
    T = [BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]) for o in ups]
    A, V, F = np.radians(np.linspace(-14, 196, 60)), [], []
    for k in (-1, 1):
        c = [Vector((neck.x + k * .085 + u, neck.y, hip.z + (neck.z - hip.z) * .74)) for u in (-.013, 0, .013)]
        D = [Vector((0, -math.cos(a), math.sin(a))) for a in A]
        R = np.full((60, 3), np.nan)
        for i, d in enumerate(D):
            for j in range(3):
                h = [.5 - q[3] for t in T for q in [t.ray_cast(c[j] + d * .5, -d, .5)] if q[0] is not None]
                R[i, j] = max(h) if h else np.nan
        if np.isnan(R).any():
            log("FLAG apron strap: %d of 180 points have no shirt under them" % np.isnan(R).sum())
            R = np.where(np.isnan(R), np.nanmean(R), R)
        raw = np.repeat(R.max(1)[:, None], 3, 1); R = raw.copy()
        for _ in range(30):
            q = np.pad(R, ((1, 1), (0, 0)), mode="edge"); R = np.maximum((q[:-2] + q[2:]) / 2, raw)
        n = len(V)
        V += [c[j] + D[i] * (R[i, j] + b) for b in (.003, .006) for i in range(60) for j in range(3)]
        G = [(n + i * 3 + j, n + i * 3 + j + 1, n + i * 3 + j + 4, n + i * 3 + j + 3) for i in range(59) for j in range(2)]
        F += G + [tuple(x + 180 for x in g)[::-1] for g in G] + [(n + i * 3 + j, n + i * 3 + j + 3, n + i * 3 + j + 183, n + i * 3 + j + 180) for i in range(59) for j in (0, 2)]
    return out + [body("apron_strap", V, F, hexa, .85)]


WRIST, _hidden, _pose_all, _tint2 = [], hidden, posed_job, tint


def tint(o, colour):
    """buttons of a shirt in the colour of its cloth, a little darker (the library has them blue)"""
    _tint2(o, colour)
    if re.search("shirt|blouse", o.name, re.I) and "tshirt" not in o.name.lower():
        for m in o.data.materials:
            for n in m.node_tree.nodes if m and m.node_tree else ():
                if n.bl_idname == "ShaderNodeGroup" and any(s.name.startswith("Main Color") for s in n.inputs):
                    for s in n.inputs:
                        if s.name.startswith("Button") and not s.is_linked:
                            s.default_value = (*(lin(C[colour]) * .7), 1)


def posed_job(key, rig, role, extra):
    note = _pose_all(key, rig, role, extra)
    bpy.context.view_layer.update()
    WRIST[:] = [(rig.pose.bones["hand." + q].head.copy(), .07) for q in "LR"] + [(rig.pose.bones["neck"].tail.copy(), .14)]
    return note


def hidden(o, covers, skin, deep=.015, wrists=None):
    """the skin near the wrists and inside a collar stays, else a hole shows inside a loose cuff or under the jaw"""
    global tree
    if wrists or not WRIST:
        return _hidden(o, covers, skin, deep, wrists)
    whole = tree
    tree = lambda c, keep=None: whole(c, [(keep is None or keep[p.index]) and all((p.center - w).length > d for w, d in WRIST) for p in c.data.polygons])
    try:
        return _hidden(o, covers, skin, deep, wrists)
    finally:
        tree = whole


def soft(key, parts, BN):
    """the palm gives way to the cup, the wrists stay inside the cuffs"""
    for o in [o for k, _, o in parts if k == "skin"][:1]:
        P = np.array([v.co[:] for v in o.data.vertices])
        for s in "LR":
            a, b = (np.array(BN["forearm." + s][i][:]) for i in (0, 1))
            d = (a - b) / np.linalg.norm(a - b); q = P - b; h = q @ d; off = q - h[:, None] * d
            near = (h > 0) & (h < .10) & (np.linalg.norm(off, axis=1) < .06)
            P[near] -= off[near] * (.18 * np.clip(h[near] / .02, 0, 1))[:, None]
        if key in CUP:
            c, r = CUP[key]
            q = P - np.array(c[:]); R = np.hypot(q[:, 0], q[:, 1])
            z = (q[:, 2] > -.095 * .55 - .001) & (q[:, 2] < .095 * .45 + .001)
            hit = z & (R < r + .0006)
            log("  %s: palm pressed by %.1f mm at most, %d points" % (key, 1000 * float((r + .0006 - R[hit]).max()) if hit.any() else 0, hit.sum()))
            P[hit, :2] = np.array(c[:2]) + q[hit, :2] / np.maximum(R[hit], 1e-5)[:, None] * (r + .0006)
        o.data.vertices.foreach_set("co", P.astype(np.float32).ravel()); o.data.update()


def gear(key, parts, BN, skin, legs):
    soft(key, parts, BN)
    if key in HERO:
        for o in [o for k, n, o in parts if k == "hair" and "haircards" in n]:
            comb(key, o, BN["head"][0].lerp(BN["head"][1], .5))
    out = _gear(key, parts, BN, skin, legs)
    if "tray" in JOBS[key]["gear"]:                         # three cups like those of the guests
        out = [q for q in out if q[1] != "cups"]
        c, M = BN["hand.L"][0].lerp(BN["f_middle.01.L"][0], .85) + Vector((-.02, -.04, .058 + .095 * .55)), {}
        for x, y in ((-.07, .03), (.06, .05), (.01, -.08)):
            for q in cup(c + Vector((x, y, 0)), .036):
                V, F = M.setdefault(q[1], ([], [])); n = len(V)
                V += [v.co.copy() for v in q[2].data.vertices]; F += [tuple(n + i for i in p.vertices) for p in q[2].data.polygons]
                bpy.data.objects.remove(q[2])
        for k, hexa, rough in (("cup", "EFEDE8", .18), ("coffee", "3B2415", .08)):
            q = body(k, *M[k], hexa, rough); q[2].data.shade_smooth(); out.append(q)
    return out + (cup(*CUP[key]) if key in CUP else [])


exec(compile(_TAIL, "bergama_people_jobs_v1.py", "exec"), globals())
