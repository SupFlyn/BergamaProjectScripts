# -*- coding: utf-8 -*-
"""Bergama: guests and staff of the cafe, each made for one place: head turned to the person or thing they deal with, fingers closed round the cup.  v1, 28 Dec 2026.  Uses bergama_people_jobs_v1.py beside it
Aras 28 Dec on the cafe picture: "make people look at each other actually or looking to waitress looking at what they are interacting with"; on the hands: "they are not really interacting"
make : blender -b --factory-startup --python bergama_people_cafe_v1.py -- make <Human Generator content folder> <kit folder> <work folder> <part> <parts>
merge: blender -b --factory-startup --python bergama_people_cafe_v1.py -- merge <content> <kit> <work>       adds them to kit.json and people_cast.json, contact sheet people_jobs_sheet.png
Works when no line has FLAG: every finger reaches the cup (gap under 1.5 cm) and every head looks within 3 degrees of its target."""
import os, sys
_D2 = os.path.dirname(os.path.abspath(__file__))
_J = open(os.path.join(_D2, "bergama_people_jobs_v1.py"), encoding="utf-8").read()
exec(compile(_J[:_J.index('\nif MODE == "make":\n    begin()')], "bergama_people_jobs_v1.py", "exec"), globals())
_TAIL = _J[_J.index('\nif MODE == "make":\n    begin()'):]
C.update(salmon="B5674F")
G_F, G_M, DS_ = "HG_Leather_Sneakers_Female", "HG_Suede_Sneakers_Male", "HG_Suede_Dress_Shoe"
# key: (row as in the cast, job, act, gear, season);  look: degrees to the person's left (minus = right), degrees down;  hand that acts
P_ = {
    "job_caf_front_w": (("female", "Luna", 34, 167, (), "Bob Long", "dark", "Skinny_Look", "salmon", "salmon", "char", DS_, "brown", "HG_sitting_straight", "sit", "table"), "cafe guest", "cup", ()),
    "job_caf_front_m": (("male", "Kent", 38, 183, (), "Short Combed", "black", "Smart_Casual", "offwhite", "offwhite", "dark", DS_, "brown", "HG_sitting_straight", "sit", "table"), "cafe guest", "speak", ()),
    "job_caf_mid_w": (("female", "Abby", 27, 168, (), "Ponytail", "chestnut", "Smart_Casual", "greygreen", "greygreen", "denim", G_F, "offwhite", "HG_sitting_straight", "sit", "table"), "cafe guest", "speak", ()),
    "job_caf_mid_m": (("male", "Rory", 31, 179, (), "Combed Stylized", "dark", "Skinny_Look", "slate", "slate", "stone", G_M, "sand", "HG_sitting_straight", "sit", "table"), "cafe guest", "cup", ()),
    "job_caf_out_w": (("female", "Rose", 58, 164, ("overweight", .15), "Bob Short", "grey", "Summer_Lawyer", "blush", "blush", "char", DS_, "brown", "HG_sitting_straight", "sit", "table"), "cafe guest", "cup", ()),
    "job_caf_out_m": (("male", "Julius", 60, 177, ("overweight", .15), "Slicked Back", "grey", "Relaxed_Office", "sand", "sand", "dark", DS_, "brown", "HG_sitting_straight", "sit", "table"), "cafe guest", "speak", ()),
    "job_caf_tray": (("female", "Asian 6", 24, 168, (), "Bun", "dark", "Stock_Exchange", "offwhite", "offwhite", "char", DS_, "brown", "HG_walking_3", "walk"), "cafe staff", "tray", ("apron", "tray")),
}
LOOK = {"job_caf_front_w": (45, 0, "R"), "job_caf_front_m": (-45, 2, "L"), "job_caf_mid_w": (0, 0, "R"), "job_caf_mid_m": (0, 3, "R"), "job_caf_out_w": (-45, 0, "L"), "job_caf_out_m": (45, 0, "R"), "job_caf_tray": (8, 9, "L")}
CAST = {k: v[0] for k, v in P_.items()}
JOBS = {k: dict(job=v[1], act=v[2], gear=v[3], season=v[4] if len(v) > 4 else None) for k, v in P_.items()}
SEAT = float(os.environ.get("BGA_SEAT", ".46"))             # height of the chair they sit on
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


def posed_job(key, rig, role, extra):
    act, P = JOBS[key]["act"], Pose(rig)
    left, down, s = LOOK[key]
    if act == "tray":
        note = _posed_job(key, rig, role, extra)
        note["look_off_deg"] = round(gaze(P, left, down), 1)
        return note
    note = _posed(key, rig, role, extra)                    # legs, height of the hips
    P.straight()
    P.bend(7)
    note["look_off_deg"] = round(gaze(P, left, down), 1)
    hip = (P.at("thigh.L") + P.at("thigh.R")) / 2
    top = min(P.at("heel.02." + q).z for q in "LR") - .02 + TABLE + (.46 - SEAT)      # table top
    q = "L" if s == "R" else "R"

    def side(t):
        return 1 if t == "L" else -1
    k = side(q)                                             # the quiet arm lies on the table
    miss = [P.reach("upper_arm." + q, "forearm." + q, "hand." + q, Vector((hip.x + k * .10, hip.y - .37, top + .042)), (k, .1, -.3))]
    P.hand(q, (-k * .75, -.65, -.04), (0, 0, -1), 9)
    k = side(s)
    if act == "cup":
        r = .038
        d, n = Vector((-k * .45, -.88, .12)).normalized(), Vector((-k * .88, .45, 0)).normalized()      # fingers point past the cup, the palm looks at it
        at = Vector((hip.x + k * .09, hip.y - .33, top + .20))      # middle of the cup, free above the table
        wrist = at - n * (r + .020) - d * .078
        miss.append(P.reach("upper_arm." + s, "forearm." + s, "hand." + s, wrist, (k * .7, .25, -1)))
        P.hand(s, d, n, 0)
        palm = P.at("hand." + s).lerp(P.at("f_middle.01." + s), .86)
        at = palm + n * (r + .017)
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


def cup(c, r, h=.082):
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


def gear(key, parts, BN, skin, legs):
    return _gear(key, parts, BN, skin, legs) + (cup(*CUP[key]) if key in CUP else [])


exec(compile(_TAIL, "bergama_people_jobs_v1.py", "exec"), globals())
