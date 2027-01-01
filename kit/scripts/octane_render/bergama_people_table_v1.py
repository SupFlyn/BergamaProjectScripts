# -*- coding: utf-8 -*-
"""Bergama: three guests at one round table for places 1.5 to 3 m from the camera (Aras 1 Jan 2027 on the dining hall: "dont cramp the spaces with people and work better on the people that are close upfront to the camera").  v1.  Run by bergama_people_cafe_v1.py (exec, same names), no run of its own
Trunk, legs and shoulders = recorded poses of real people (bergama_people_captured_v1.py); skin, hair and cloth = the detailed recipe of bergama_people_detail_v1.py.
Make them TWICE with the same work folder: the first run measures the soles of the finished shoes (<key>_lift.txt), the second run puts the hands on the real table top.
Table .75 m high, 1.20 m wide.  The kit's origin of each person is the middle of the hips: it stands .90 m from the middle of the table, the person looks at the middle.  Seen from above, clockwise: job_table_1, job_table_2, job_table_3, a quarter turn each.
Hands (1 Jan 2027): recorded from real people, seen from the forearm: round a standing cup, fork held like a pen, folded hands.
Works when no line has FLAG: skin on the table to 3 mm, wrists bent as recorded, forearms clear of the edge, every head within 3 degrees of its target."""
EDGE = .30                                                  # edge of the table in front of the hips, metres
DINE = {                                                    # key: look (degrees to the left, down), busy hand, recorded pose
    "job_table_1": (45, 2, "R", "f_sit_table_idle_relaxed_01@4"),      # drinks, looks at the man who eats on her left
    "job_table_2": (-45, 5, "R", "m_sit_table_idle_relaxed_01@0"),     # eats, looks at her
    "job_table_3": (0, 2, None, "m_sit_table_idle_waiting_01@4"),      # listens to her across the table
}
CAPTURED.update({k: v[3] for k, v in DINE.items()})
SOLE, FORK = {}, {}
REST = {"drink": ("f_sit_table_gestic_thoughtful@1", .10, .05), "eat": ("f_sit_table_gestic_thoughtful@1", .24, .05)}      # recording of the left hand, its place beside and behind the edge
FORKROLL = 20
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


def recorded_hand(P, s, J, side=None, roll=0):
    """hand s as in the recording J, seen from the forearm: same bend of the wrist, same fingers (Aras 1 Jan 2027: "wtf is this fork holding and hand ankle god damn", "nobody uses their hands like that")"""
    w, e = Vector(J[s + " Hand"]), Vector(J[s + " Forearm"])
    F = (P.at("hand." + s) - P.at("forearm." + s)).normalized()
    f = (w - e).normalized()
    yaw = Vector((f.x, f.y, 0)).rotation_difference(Vector((F.x, F.y, 0))).to_matrix()
    R = Matrix.Rotation(math.radians(roll), 3, F) @ (yaw @ f).rotation_difference(F).to_matrix() @ yaw
    Q = {k: R @ (Vector(v) - w) for k, v in J.items() if k.startswith(s + " ")}
    flat(P, s)
    P.hand(s, Q[s + " Finger2"], _palm(Q, s))
    fingers(P, Q, s)


def lowest(P, s):
    """lowest skin of hand and wrist, from the joints and the thickness measured on the first guests"""
    bpy.context.view_layer.update()
    z = [P.at("hand." + s).z - .018, P.at("hand." + s).lerp(P.at("forearm." + s), .2).z - .024]
    for f in ("thumb", "f_index", "f_middle", "f_ring", "f_pinky"):
        z += [P.b["%s.01.%s" % (f, s)].head.z - .007] + [P.b["%s.%s.%s" % (f, n, s)].tail.z - r for n, r in (("01", .004), ("02", .003), ("03", .002))]
    return min(z)


def settle(P, s, top):
    """every finger of a resting hand comes down until its tip touches the table, at most 30 degrees"""
    for f in ("f_index", "f_middle", "f_ring", "f_pinky", "thumb"):
        for _ in range(3):
            bpy.context.view_layer.update()
            b, e = P.b["%s.%s.%s" % (f, "02" if f == "thumb" else "01", s)], P.b["%s.03.%s" % (f, s)].tail.copy()
            v = e - b.head
            dz = e.z - (top + (.009 if f == "thumb" else .008))
            if abs(dz) < .001:
                break
            side = Vector((v.x, v.y, 0)).normalized()
            if f != "thumb":                                # fingers a little closer together
                h = P.at("f_middle.01." + s) - P.at("hand." + s)
                side = side.lerp(Vector((h.x, h.y, 0)).normalized(), .3).normalized()
            w = side * math.sqrt(max(v.length_squared - (v.z - dz) ** 2, 1e-6)) + Vector((0, 0, v.z - dz))
            q = v.rotation_difference(w)
            P.turn(b.name, Quaternion().slerp(q, min(1, math.radians(30) / max(q.angle, 1e-6))).to_matrix())


def rest(P, s, J, to, hip, top, pole, roll=0, above=.002):
    """recorded hand laid on the table: the wrist goes up or down until the skin touches the top"""
    to = Vector(to)
    for _ in range(4):
        m, c = place(P, s, to, hip, top, pole)
        recorded_hand(P, s, J, roll=roll)
        to.z += top + above - lowest(P, s)
    settle(P, s, top)
    return m, c


def posed_job(key, rig, role, extra):
    if JOBS[key]["act"] == "yoga":                          # the library's pose as it is
        return dict(_posed(key, rig, role, extra) or {})
    if key not in DINE:
        return _before_dine(key, rig, role, extra)
    left, down, _, name = DINE[key]
    P, act, H = Pose(rig), JOBS[key]["act"], _CAP["poses"]
    note = captured(key, rig, name, role, extra)
    if act == "listen":                                     # leans on his forearms, else the arms are too short for the table
        for n in ("spine.001", "spine.002", "spine.003"):
            P.turn(n, Matrix.Rotation(math.radians(6), 3, "X"))
    note["look_off_deg"] = round(gaze(P, left, down), 1)
    hip = (P.at("thigh.L") + P.at("thigh.R")) / 2
    SOLE[key] = min(P.at("heel.02." + q).z for q in "LR") - .02
    f = os.path.join(WORK, key + "_lift.txt")
    lift = float(open(f).read()) if os.path.isfile(f) else 0.0
    top = SOLE[key] + lift + TABLE
    note["sole_measured"] = os.path.isfile(f)
    miss, clear = [], []
    out = lambda s: ((.6 if s == "L" else -.6), .45, -1)
    if act == "listen":                                     # both hands folded, as recorded: their places to each other in the size of this hand
        J = H["m_sit_table_breathe_01@1"]
        k = (P.at("f_middle.01.R") - P.at("hand.R")).length / (Vector(J["R Finger2"]) - Vector(J["R Hand"])).length
        d = {s: (Vector(J[s + " Hand"]) - (Vector(J["L Hand"]) + Vector(J["R Hand"])) / 2) * k for s in "LR"}
        d = {s: v + Vector((.009 if s == "L" else -.009, 0, 0)) for s, v in d.items()}
        mid = Vector((hip.x, hip.y - EDGE - .08, top + .05))
        turned = {q: Vector(v) for q, v in J.items()}
        for _ in range(4):
            for s in "LR":
                m, c = place(P, s, mid + d[s], hip, top, (2.2 if s == "L" else -2.2, .2, -.6))
                flat(P, s); P.hand(s, turned[s + " Finger2"] - turned[s + " Hand"], _palm(J, s)); fingers(P, J, s)      # directions in space, so that the hands fit together
                if _ == 3:
                    miss.append(m); clear.append(c)
            if _ < 3:
                mid.z += top + .006 - min(lowest(P, s) for s in "LR")
    else:
        m, c = rest(P, "L", H[REST[act][0]], (hip.x + REST[act][1], hip.y - EDGE - REST[act][2], top + .05), hip, top, (1.0, .35, -1))
        miss.append(m); clear.append(c)
        if act == "drink":                                  # the cup stands on the table, the hand lies round it
            r, to = .038, Vector((hip.x - .19, hip.y - EDGE - .07, top + .05))
            for _ in range(4):
                m, c = place(P, "R", to, hip, top, (-.9, .45, -.8))
                d = P.at("hand.R") - P.at("forearm.R"); d = Vector((d.x, d.y, 0)).normalized()
                n = Vector((-d.y, d.x, 0))                  # from the palm to the cup: to the person's left
                flat(P, "R"); P.hand("R", d, n + Vector((0, 0, -.25)), 0)
                to.z += top + .003 - lowest(P, "R")
            at = P.at("hand.R").lerp(P.at("f_middle.01.R"), .92) + n * (r + .030)
            P.aim("thumb.01.R", "thumb.02.R", P.at("thumb.01.R") + n * .8 + d * .5 - Vector((0, 0, .05)))
            gap = wrap(P, "R", at, (0, 0, 1), r)
            note["cup_gap_m"] = round(gap, 3)
            if gap > .015:
                log("FLAG", key, "a finger stands %.3f m off the cup" % gap)
            at.z = top + .0528
            CUP[key] = (P.r.matrix_world @ at, r)
        else:                                               # fork held like a pen, recorded from a writing hand: it runs from the fold beside the thumb to the finger tips
            to = Vector((hip.x - .25, hip.y - EDGE - .01, top + .10))
            for _ in range(14):
                m, c = place(P, "R", to, hip, top, (-.9, .35, -.8))
                recorded_hand(P, "R", H["f_documents_note@2"], roll=FORKROLL)
                for f_ in ("f_ring", "f_pinky"):            # the two last fingers fold in under the hand
                    for e in ("01", "02"):
                        P.turn("%s.%s.R" % (f_, e), Matrix.Rotation(math.radians(28), 3, (P.at("f_index.01.R") - P.at("f_pinky.01.R")).normalized()))
                bpy.context.view_layer.update()
                i, j, up = P.b["f_index.03.R"].tail.copy(), P.at("f_index.03.R"), P.at("f_index.01.R")
                web = up + (P.at("thumb.02.R") - up).normalized() * .016 + Vector((0, 0, .013))
                q = P.at("thumb.03.R") - j; q = (q - (j - up) * q.dot(j - up) / (j - up).length_squared).normalized()
                h = i.lerp(j, .3) + q * .010                # the handle touches the finger on the side of the thumb
                a = (h - web).normalized()
                l1, l2, l3 = (P.b["thumb.0%d.R" % e].length for e in (1, 2, 3))
                root = P.at("thumb.01.R")
                s_ = next((e * .004 for e in range(3, 16) if (h - a * e * .004 - root).length < (l1 + l2 + l3) * .96), .060)
                goal = h - a * s_ + q * .009                # the thumb closes on it from the other side, as far down the handle as it reaches
                wrist3 = goal + ((root + q * .05 - goal).normalized()) * l3
                P.reach("thumb.01.R", "thumb.02.R", "thumb.03.R", wrist3, q * .6 + P.at("thumb.02.R") - (root + P.at("thumb.03.R")) / 2)
                P.turn("thumb.03.R", (P.b["thumb.03.R"].tail - P.at("thumb.03.R")).rotation_difference(goal - P.at("thumb.03.R")).to_matrix())
                t_ = h + a * .105                           # the tip over the plate
                off = Vector((hip.x - .08 - t_.x, hip.y - EDGE - .15 - t_.y, top + .032 - t_.z))
                if off.length < .002:
                    break
                to += off * .8
            FORK[key] = (P.r.matrix_world @ h, a)
            note["fork_tip_off_mm"] = round(1000 * off.length)
            note["thumb_off_fork_mm"] = round(1000 * (P.b["thumb.03.R"].tail - goal).length)
            note["fork_down_deg"] = round(math.degrees(math.asin(-a.z)))
            note["hand_above_table_mm"] = round(1000 * (lowest(P, "R") - top))
            if off.length > .005 or note["thumb_off_fork_mm"] > 10 or not 25 <= note["fork_down_deg"] <= 65 or note["hand_above_table_mm"] < 0:
                log("FLAG", key, "the fork does not sit right in the hand")
        miss.append(m); clear.append(c)
    WRIST[:] = [(P.r.pose.bones["hand." + q].head.copy(), .07) for q in "LR"] + [(P.r.pose.bones["neck"].tail.copy(), .17)]      # the skin there stays, else a dark gap shows in the cuff
    bent = [math.degrees((P.at("hand." + s) - P.at("forearm." + s)).angle(P.at("f_middle.01." + s) - P.at("hand." + s))) for s in "LR"]
    note.update(hands_short_mm=[round(1000 * m) for m in miss], forearm_above_table_mm=[round(1000 * c) for c in clear], skin_above_table_mm=[round(1000 * (lowest(P, s) - top)) for s in "LR"], wrist_bend_deg=[round(q) for q in bent], edge_in_front_of_origin=EDGE)
    if note["look_off_deg"] > 3 or max(miss) > .02 or min(clear) < .02 or min(note["skin_above_table_mm"]) < -3 or max(bent) > 48:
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
    strip([(-.088, 0, .004, .004, .0008), (-.085, 0, .011, .004, .0012), (-.06, 0, .015, .003, .0012), (0, 0, .009, 0, .0014), (.035, 0, .006, 0, .0015), (.050, 0, .012, -.002, .0012), (.060, 0, .022, -.004, .001), (.070, 0, .024, -.005, .001)])
    for q in (-.0099, -.0033, .0033, .0099):
        strip([(.069, q, .0042, -.005, .001), (.090, q, .0032, -.003, .0008), (.105, q, .0016, .002, .0005)])
    out = body("fork", V, F, "C9CBCC", .22, 1.0)
    return [out]


def gear(key, parts, BN, skin, legs):
    return _gear_dine(key, parts, BN, skin, legs) + (fork(*FORK[key]) if key in FORK else [])
