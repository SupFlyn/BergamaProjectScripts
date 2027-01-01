# -*- coding: utf-8 -*-
"""Bergama: poses recorded from real people on our Human Generator bodies (Aras 31 Dec 2026: "Posing is more important than humans generated ig their poses looks a bit akward can you improve them ?").  v1.  Runs inside bergama_people_jobs_v1.py
Poses: single frames of the motion recordings in the Microsoft Rocketbox Avatar Library, (c) 2020 Microsoft, MIT License, github.com/microsoft/Microsoft-Rocketbox; joint places in bergama_people_poses_v1.json
Works when every person has a line "captured pose" and no line has FLAG."""
from mathutils import Quaternion
_CAP = json.load(open(os.path.join(_D, "bergama_people_poses_v1.json"), encoding="utf-8"))
CAPTURED = {
    "job_farmer_kneel": "f_crouch_gestic@0", "job_gardener_kneel": "f_crouch_idle@4", "job_sampler_sample": "m_crouch_gestic@2",
    "job_farmer_pick": "m_documents_idle@4", "job_greenhouse_pick": "f_work_table@2", "job_cafe_counter": "m_work_table@4",
    "job_lab_pipette": "f_work_mid@2", "job_lab_clipboard": "f_documents_note@4", "job_sampler_clipboard": "f_documents_note@2",
    "job_lab_talk": "m_gestic_thoughtful_01@2", "job_researcher_talk": "m_gestic_talk_self_assured_01@1",
    "job_talk_1": "f_gestic_talk_neutral_03@4", "job_talk_2": "m_gestic_talk_relaxed_01@1", "job_talk_3": "f_gestic_listen_neutral_02@1", "job_talk_4": "m_gestic_talk_neutral_05@4", "job_talk_5": "f_gestic_talk_self-assured_01@1", "job_talk_6": "m_gestic_listen_neutral_03@1",
    "job_winter_5": "f_idle_waiting_01@4", "job_winter_6": "m_gestic_talk_relaxed_02@1",
    "job_lab_sit": "m_sit_table_idle_neutral_02@4", "job_researcher_sit": "f_sit_table_gestic_thoughtful@1", "job_student_sit": "f_sit_chair_idle_neutral_02@4"}
if os.environ.get("BGA_CAPTURED") == "0":
    CAPTURED = {}


def _axes3(x, z):
    x = Vector(x).normalized(); z = Vector(z); z = (z - x * z.dot(x)).normalized()
    return Matrix((x, z.cross(x), z)).transposed()


def _body(J):
    """turned frames of pelvis, chest and head"""
    v = lambda a, b: Vector(J[a]) - Vector(J[b])
    mid = (Vector(J["L Thigh"]) + Vector(J["R Thigh"])) / 2
    return _axes3(v("L Thigh", "R Thigh"), Vector(J["Spine1"]) - mid), _axes3(v("L Clavicle", "R Clavicle"), v("Neck", "Spine1")), _axes3(v("LEye", "REye"), v("HeadNub", "Head"))


def captured(key, rig, name, role=None, extra=None):
    """the recorded pose on this body: turns of trunk and head, directions of the arms and fingers, feet where the recording has them, all in the size of this body"""
    P, J, N = Pose(rig), _CAP["poses"][name], _CAP["neutral"][name[0]]
    for b in P.b:
        b.matrix_basis = Matrix()
    V = lambda a, b, J=J: Vector(J[a]) - Vector(J[b])
    zf = min(P.at("foot." + s).z for s in "LR")
    sole = min(P.at("heel.02." + s).z for s in "LR") - .02
    (p1, c1, h1), (p0, c0, h0) = _body(J), _body(N)
    dp, dc, dh = p1 @ p0.transposed(), c1 @ c0.transposed(), h1 @ h0.transposed()
    part = lambda R, k: Quaternion().slerp(R.to_quaternion(), k).to_matrix()

    mid = lambda: (P.at("thigh.L") + P.at("thigh.R")) / 2
    m1 = (Vector(J["L Thigh"]) + Vector(J["R Thigh"])) / 2
    size = lambda f, a, b, c: (f(b) - f(a)).length + (f(c) - f(b)).length
    k = size(P.at, "thigh.L", "shin.L", "foot.L") / size(lambda q: Vector(J[q]), "L Thigh", "L Calf", "L Foot")
    za = (N["L Foot"][2] + N["R Foot"][2]) / 2
    o = mid()
    P.turn("spine", dp)
    z = zf + k * (m1.z - za)
    if role == "sit":                                       # the seats of our furniture
        z = sole + SEAT + .15
    P.move(Vector((o.x, o.y, z)) - mid())
    q = dc @ dp.transposed()
    for n in ("spine.001", "spine.002", "spine.003"):
        P.turn(n, part(q, 1 / 3))
    q = dh @ dc.transposed()
    P.turn("neck", part(q, .5)); P.turn("head", part(q, .5))
    miss = []
    for s in "LR":
        f = J[s + " Foot"]
        a = Vector((o.x + k * (f[0] - m1.x), o.y + k * (f[1] - m1.y), zf + k * (f[2] - za)))
        knee = V(s + " Calf", s + " Thigh") + V(s + " Calf", s + " Foot")
        toe0, toe1 = V(s + " Toe0", s + " Foot", N), V(s + " Toe0", s + " Foot")
        pole = knee if knee.length > .08 else knee + Vector((toe1.x, toe1.y, 0)).normalized() * .15      # nearly straight leg: the knee looks where the foot points
        R = toe0.rotation_difference(toe1).to_matrix()
        flat_ = Vector((toe0.x, toe0.y, 0)).normalized()
        miss.append(P.leg(s, a, pole, R @ Vector((flat_.x, flat_.y, -.42))))
        t0, t1 = V(s + " Toe0Nub", s + " Toe0", N), V(s + " Toe0Nub", s + " Toe0")
        P.turn("toe." + s, t0.rotation_difference(t1).to_matrix() @ R.transposed())
    for s in "LR":
        c = V(s + " UpperArm", s + " Clavicle")
        P.turn("shoulder." + s, part((dc @ V(s + " UpperArm", s + " Clavicle", N)).rotation_difference(c).to_matrix(), .8))
        for a, b, x, y in (("upper_arm.", "forearm.", " UpperArm", " Forearm"), ("forearm.", "hand.", " Forearm", " Hand")):
            P.aim(a + s, b + s, P.at(a + s) + V(s + y, s + x))
        P.hand(s, V(s + " Finger2", s + " Hand"), _palm(J, s))
        fingers(P, J, s)
    note = dict(captured=name, short_by_m=[round(q, 3) for q in miss])
    if role == "sit" and extra == "table":                  # wrists 4 cm above our table top
        w = {s: P.at("hand." + s) for s in "LR"}
        dz = sole + TABLE + .045 - min(q.z for q in w.values())
        for s in "LR":
            if w[s].z + dz < sole + TABLE + .25:             # a hand at the chin stays there
                S = P.at("upper_arm." + s)
                P.reach("upper_arm." + s, "forearm." + s, "hand." + s, w[s] + Vector((0, 0, dz)), P.at("forearm." + s) - (S + w[s]) / 2)
                P.hand(s, V(s + " Finger2", s + " Hand"), _palm(J, s))
        note["edge_in_front_of_origin"] = round(mid().y - (P.at("forearm.L").y + P.at("forearm.R").y) / 2 + .10, 3)
    low = min(P.b[n + s].tail.z if n == "toe." else P.at(n + s).z for n in ("toe.", "heel.02.") for s in "LR") - sole
    log("  %s: captured pose %s, legs short by %s m, lowest foot point %.3f m from the ground" % (key, name, note["short_by_m"], low))
    if max(note["short_by_m"]) > .03:
        log("FLAG", key, "a leg does not reach its place")
    return note


def _palm(J, s):
    """where the palm looks: from the knuckles of first and last finger"""
    h = Vector(J[s + " Hand"])
    n = (Vector(J[s + " Finger1"]) - h).cross(Vector(J[s + " Finger4"]) - h)
    return -n if s == "L" else n


def fingers(P, J, s):
    for i, f in enumerate(("thumb", "f_index", "f_middle", "f_ring", "f_pinky")):
        q = [Vector(J["%s Finger%d%s" % (s, i, j)]) for j in ("", "1", "2", "Nub")]
        for j, n in enumerate(("01", "02", "03")):
            bpy.context.view_layer.update()
            b = P.b["%s.%s.%s" % (f, n, s)]
            P.turn(b.name, (b.tail - b.head).rotation_difference(q[j + 1] - q[j]).to_matrix())


def look_at(P, to, most=50):
    """neck and head turn so that the face looks at a point, at most `most` degrees"""
    for n, k in (("neck", .4), ("head", 1.0)):
        b = P.b["head"]; bpy.context.view_layer.update()
        now = b.matrix.to_3x3() @ b.bone.matrix_local.to_3x3().inverted() @ Vector((0, -1, 0))
        q = now.rotation_difference(Vector(to) - (b.head + b.tail) / 2)
        part = k * min(1.0, math.radians(most) / max(q.angle, 1e-6))
        P.turn(n, Quaternion().slerp(q, part).to_matrix())


def clear_hands(P):
    """a hand that hangs beside the leg keeps 4 cm more distance: our trousers are wider than those of the recording"""
    hip = (P.at("thigh.L") + P.at("thigh.R")) / 2
    for s in "LR":
        k, w = 1 if s == "L" else -1, P.at("hand." + s)
        if w.z < hip.z + .10 and abs(w.y - hip.y) < .22:
            d, n = P.at("f_middle.01." + s) - w, P.b["hand." + s].matrix.to_3x3()
            a = P.at("f_index.01." + s) - P.at("f_pinky.01." + s)
            palm = d.cross(a) if s == "L" else a.cross(d)
            P.reach("upper_arm." + s, "forearm." + s, "hand." + s, w + Vector((k * .045, 0, .006)), P.at("forearm." + s) - (P.at("upper_arm." + s) + w) / 2)
            P.hand(s, d, palm)


def board_frame(head, tail):
    """middle of the clipboard and the direction it faces: it rests on the highest points of the open left hand"""
    w = head("hand.L"); q = -(head("f_index.01.L") - w).cross(head("f_pinky.01.L") - w).normalized()
    if q.z <= .3:
        return None
    n = (q * 2 + Vector((0, .2, .6))).normalized(); c = head("f_middle.01.L") + Vector((-.03, .01, 0))
    H = [p for f in ("f_index", "f_middle", "f_ring", "f_pinky", "thumb") for p in (head(f + ".02.L"), head(f + ".03.L"), tail(f + ".03.L"))]
    return c + n * (max(0, max((p - c).dot(n) for p in H)) + .013), n


def board(P):
    """clipboard: lies on the open left hand, the right hand writes on it"""
    S, E, W = (P.at(b + "L") for b in ("upper_arm.", "forearm.", "hand."))
    P.reach("upper_arm.L", "forearm.L", "hand.L", W + Vector((0, -.06, -.05)), E - (S + W) / 2)
    flat(P, "L")
    P.hand("L", (-.50, -1, .10), (0, .25, 1), 0)
    q = Vector((0, .25, 1)).normalized()
    for a, b in (("thumb.01.L", "thumb.02.L"), ("thumb.02.L", "thumb.03.L")):      # the thumb lies flat below the board too
        v = P.at(b) - P.at(a); P.aim(a, b, P.at(a) + v - q * (v.dot(q) + .006))
    head, tail = P.at, lambda b: P.b[b].tail.copy()
    F = board_frame(head, tail)
    if F is None:
        return 1.0
    m, n = F
    flat(P, "R")
    goal = m + Vector((-.075, .085, .085))
    for _ in range(3):                                      # the lowest fingertip ends 7 mm over the paper
        miss = P.reach("upper_arm.R", "forearm.R", "hand.R", goal, (-.5, .35, -1))
        flat(P, "R"); P.hand("R", (.50, -.85, -.38), (.30, .1, -1), 0); bend(P, "R", (.30, .1, -1), pinch=True)
        bpy.context.view_layer.update()
        goal = goal + n * (.014 - min((tail(f + ".03.R") - m).dot(n) for f in ("f_index", "f_middle", "f_ring", "f_pinky")))
    look_at(P, m, 18)
    return miss


def at_plant(key, P, act):
    """picking and kneeling: thumb and two fingers at a stalk in front of the body; the left hand of a kneeling person stays where the recording has it"""
    todo = {"pick": {"L": (.04, -.50, -.86), "R": (.18, -.72, -.54)}, "kneel": {"R": (.16, -.62, -.72)}}[act]
    for s, d in todo.items():
        k = 1 if s == "L" else -1
        S, E, W = (P.at(n + s) for n in ("upper_arm.", "forearm.", "hand."))
        miss = P.reach("upper_arm." + s, "forearm." + s, "hand." + s, S + Vector(d).normalized() * ((E - S).length + (W - E).length) * .88, (k * .35, .5, -1))
        flat(P, s)
        P.hand(s, (-k * .12, -1, -.45), (-k * .75, .1, -.6), 0)
        bend(P, s, (-k * .75, .1, -.6), pinch=True)
        if miss > .02:
            log("FLAG", key, "hand %s misses its place by %.3f m" % (s, miss))
    look_at(P, P.at("f_index.01.R") + Vector((0, -.05, 0)), 28 if act == "kneel" else 50)


_drawn_job = posed_job


def posed_job(key, rig, role, extra):
    if key not in CAPTURED:
        return _drawn_job(key, rig, role, extra)
    act, P = JOBS[key]["act"], Pose(rig)
    note = captured(key, rig, CAPTURED[key], role, extra)
    if act in ("pick", "kneel"):
        at_plant(key, P, act)
    if act == "clipboard" and board(P) > .02:
        log("FLAG", key, "the writing hand does not reach the board")
    if act == "talk":
        clear_hands(P)
    if act in ("pipette", "sample"):                        # the hand closes round the tool where the recording holds it
        J = _CAP["poses"][CAPTURED[key]]
        look = {s: (Vector(J[s + " Finger2"]) - Vector(J[s + " Hand"]), _palm(J, s)) for s in "LR"}
        note["tool_gap_m"] = held_tools(key, P, act, look)
    return note
