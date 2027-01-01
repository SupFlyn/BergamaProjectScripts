# -*- coding: utf-8 -*-
"""Bergama: three guests at one round table for places 1.5 to 3 m from the camera (Aras 1 Jan 2027 on the dining hall: "dont cramp the spaces with people and work better on the people that are close upfront to the camera").  v1.  Run by bergama_people_cafe_v1.py (exec, same names), no run of its own
Trunk, legs and shoulders = recorded poses of real people (bergama_people_captured_v1.py); skin, hair and cloth = the detailed recipe of bergama_people_detail_v1.py.
Make them TWICE with the same work folder: the first run measures the soles of the finished shoes (<key>_lift.txt), the second run puts the hands on the real table top.
Table .75 m high, 1.20 m wide.  The kit's origin of each person is the middle of the hips: it stands .90 m from the middle of the table, the person looks at the middle.  Seen from above, clockwise: job_table_1, job_table_2, job_table_3, a quarter turn each.
Works when no line has FLAG: hands 0 to 15 mm above the table, forearms clear of its edge, every head within 3 degrees of its target."""
EDGE = .30                                                  # edge of the table in front of the hips, metres
DINE = {                                                    # key: look (degrees to the left, down), busy hand, recorded pose
    "job_table_1": (45, 2, "R", "f_sit_table_idle_relaxed_01@4"),      # drinks, looks at the man who eats on her left
    "job_table_2": (-45, 5, "R", "m_sit_table_idle_relaxed_01@0"),     # eats, looks at her
    "job_table_3": (0, 2, None, "m_sit_table_idle_waiting_01@4"),      # listens to her across the table
}
CAPTURED.update({k: v[3] for k, v in DINE.items()})
SOLE, FORK = {}, {}
IRIS.update(job_table_1="6E4630", job_table_2="5E7385", job_table_3="80502E")
SMILE.update(job_table_1=.45, job_table_2=.25, job_table_3=.55)
SKIN.update({k: dict(redness=.9, splotches=.35, normal=1.3, rough=1.25) for k in DINE})
FLOOR.update({k: (.32, .75) for k in DINE})
FABRIC.update(job_table_1=("gsg_LinenFabric_White_Washed_Linen_Fabric", "gsg_DenimFabric_Dark_Indigo_Denim_Fabric"),
              job_table_2=("gsg_CottonFabric_Navy_Blue_Jersey_Knit_Cotton_Fabric", "gsg_DenimFabric_Khaki_Denim_Fabric"),
              job_table_3=("gsg_LinenFabric_White_Washed_Linen_Fabric", "gsg_DenimFabric_Black_Denim_Fabric"))
_before_dine, _tidy_dine, _gear_dine = posed_job, before_tidy, gear


def forearm(P, s, hip, top):
    """height of the lowest point of the forearm over the table"""
    E, W = P.at("forearm." + s), P.at("hand." + s)
    return min((E.lerp(W, i / 20).z - top for i in range(21) if E.lerp(W, i / 20).y < hip.y - EDGE + .02), default=1)


def place(P, s, to, hip, top, pole):
    """wrist to a point; the elbow goes outwards only as far as the edge of the table asks for"""
    k = 1 if s == "L" else -1
    for i in range(7):
        miss = P.reach("upper_arm." + s, "forearm." + s, "hand." + s, to, Vector(pole).lerp(Vector((k, .1, .15)), i / 6))
        if forearm(P, s, hip, top) >= .035:
            break
    return miss, forearm(P, s, hip, top)


def relax(P, s, top):
    """the resting hand: fingers closer together than in the rest pose, knuckles a little raised, each finger bent a bit differently"""
    mid = P.at("f_middle.01." + s) - P.at("hand." + s)
    mid = Vector((mid.x, mid.y, 0)).normalized()
    for i, f in enumerate(("f_index", "f_middle", "f_ring", "f_pinky")):
        for j, h in zip(("01", "02", "03"), ((.026, .015, .007), (.028, .016, .007), (.025, .014, .007), (.019, .011, .007))[i]):
            n = "%s.%s.%s" % (f, j, s)
            bpy.context.view_layer.update()
            v = P.b[n].tail - P.b[n].head
            dz = max(min(top + h - P.b[n].head.z, v.length * .9), -v.length * .9)
            d = Vector((v.x, v.y, 0)).normalized().lerp(mid, .75 if j == "01" else .9).normalized()
            P.turn(n, v.rotation_difference(d * math.sqrt(v.length_squared - dz * dz) + Vector((0, 0, dz))).to_matrix())


def posed_job(key, rig, role, extra):
    if JOBS[key]["act"] == "yoga":                          # the library's pose as it is
        return dict(_posed(key, rig, role, extra) or {})
    if key not in DINE:
        return _before_dine(key, rig, role, extra)
    left, down, busy, name = DINE[key]
    P = Pose(rig)
    note = captured(key, rig, name, role, extra)
    note["look_off_deg"] = round(gaze(P, left, down), 1)
    hip = (P.at("thigh.L") + P.at("thigh.R")) / 2
    SOLE[key] = min(P.at("heel.02." + q).z for q in "LR") - .02
    f = os.path.join(WORK, key + "_lift.txt")
    lift = float(open(f).read()) if os.path.isfile(f) else 0.0
    top = SOLE[key] + lift + TABLE
    note["sole_measured"] = os.path.isfile(f)
    miss, clear, quiet = [], [], [s for s in "LR" if s != busy]
    for s in quiet:                                         # lies on the table, place along the edge as in the recording
        k = 1 if s == "L" else -1
        w = P.at("hand." + s)
        m, c = place(P, s, Vector((hip.x + k * min(max(k * (w.x - hip.x), .12), .22), hip.y - EDGE - (.03 if not busy and s == "R" else .09), top + .040)), hip, top, (k * .6, .5, -1))
        miss.append(m); clear.append(c)
        flat(P, s)
        P.hand(s, (-k * .45, -1, -.14), (0, 0, -1), 0)
        lay(P, s, top)
        relax(P, s, top)
    if busy:
        k = 1 if busy == "L" else -1
        flat(P, busy)
        if JOBS[key]["act"] == "drink":                     # cup between table and mouth
            r = .038
            d, n = Vector((-k * .45, -.88, .12)).normalized(), Vector((-k * .88, .45, 0)).normalized()
            at = Vector((hip.x + k * .08, hip.y - .36, top + .19))
            m, c = place(P, busy, at - n * (r + .020) - d * .078, hip, top, (k * .6, .3, -1))
            P.hand(busy, d, n, 0)
            at = P.at("hand." + busy).lerp(P.at("f_middle.01." + busy), .86) + n * (r + .024)
            P.aim("thumb.01." + busy, "thumb.02." + busy, P.at("thumb.01." + busy) + n * .8 + Vector((0, -.25, .1)))
            gap = wrap(P, busy, at, (0, 0, 1), r)
            note["cup_gap_m"] = round(gap, 3)
            if gap > .015:
                log("FLAG", key, "a finger stands %.3f m off the cup" % gap)
            CUP[key] = (P.r.matrix_world @ at, r)
        else:                                               # fork between thumb and two fingers, its tip a little above the plate
            a = Vector((-k * .40, -.55, -.62)).normalized()
            palm = (-k * .75, .1, -.65)
            to = Vector((hip.x + k * .17, hip.y - EDGE + .01, top + .15))
            for _ in range(3):
                m, c = place(P, busy, to, hip, top, (k * .6, .3, -1))
                flat(P, busy)
                P.hand(busy, (-k * .35, -1, -.30), palm, 0)
                bend(P, busy, palm, pinch=True)
                bpy.context.view_layer.update()
                h = (P.b["f_index.03." + busy].tail + P.b["thumb.03." + busy].tail) / 2
                t_ = h + a * .105                           # the tip over the plate, whose middle lies .17 m behind the edge
                if _ < 2:
                    to += Vector((hip.x + k * .04 - t_.x, hip.y - EDGE - .13 - t_.y, top + .055 - t_.z))
            FORK[key] = (P.r.matrix_world @ h, a)
            note["pinch_mm"] = round(1000 * (P.b["f_index.03." + busy].tail - P.b["thumb.03." + busy].tail).length)
            if note["pinch_mm"] > 30:
                log("FLAG", key, "thumb and finger stand %d mm apart at the fork" % note["pinch_mm"])
        miss.append(m); clear.append(c)
    note.update(hands_short_mm=[round(1000 * m) for m in miss], forearm_above_table_mm=[round(1000 * c) for c in clear], fingers_above_table_mm=[round(1000 * (finger(P, s) - top)) for s in quiet], edge_in_front_of_origin=EDGE)
    if note["look_off_deg"] > 3 or max(miss) > .02 or min(clear) < .02 or min(note["fingers_above_table_mm"]) < 0:
        log("FLAG", key, "look, hands or forearm off")
    log("  %s: at the table %s" % (key, note))
    return note


def before_tidy(key, parts, BN):
    if key in DINE:                                         # the soles of the finished shoes against the guess from the bones, for the second run
        z = min(v.co.z for k, _, o in parts if k == "shoes" for v in o.data.vertices)
        open(os.path.join(WORK, key + "_lift.txt"), "w").write("%.4f" % (z - SOLE[key]))
        log("  %s: soles %.0f mm off the guess, written for the second run" % (key, 1000 * (z - SOLE[key])))
    _tidy_dine(key, parts, BN)


def fork(c, a):
    """steel fork 19 cm long, held at c, tines towards a"""
    x = a.cross(Vector((0, 0, 1))).normalized(); u = x.cross(a)
    V, F = [], []

    def strip(rows):                                        # rows: along, across, width, bow, thickness
        n = len(V)
        for s, q, w, b, t in rows:
            m = c + a * s + x * q + u * b
            V.extend([m - x * w / 2 - u * t, m + x * w / 2 - u * t, m + x * w / 2 + u * t, m - x * w / 2 + u * t])
        for i in range(len(rows) - 1):
            j = n + 4 * i
            F.extend([(j + e, j + (e + 1) % 4, j + 4 + (e + 1) % 4, j + 4 + e) for e in range(4)])
        j = n + 4 * (len(rows) - 1)
        F.extend([(n + 3, n + 2, n + 1, n), (j, j + 1, j + 2, j + 3)])
    strip([(-.085, 0, .012, .004, .0012), (-.06, 0, .015, .003, .0012), (0, 0, .009, 0, .0014), (.035, 0, .006, 0, .0015), (.050, 0, .012, -.002, .0012), (.060, 0, .022, -.004, .001), (.070, 0, .024, -.005, .001)])
    for q in (-.0099, -.0033, .0033, .0099):
        strip([(.069, q, .0042, -.005, .001), (.090, q, .0032, -.003, .0008), (.105, q, .0016, .002, .0005)])
    out = body("fork", V, F, "C9CBCC", .22, 1.0)
    return [out]


def gear(key, parts, BN, skin, legs):
    return _gear_dine(key, parts, BN, skin, legs) + (fork(*FORK[key]) if key in FORK else [])
