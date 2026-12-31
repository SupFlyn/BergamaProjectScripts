# -*- coding: utf-8 -*-
"""Bergama: natural posing with the add-on Blaze AutoPose (Aras 31 Dec 2026: "Human generator generates, blaze autopose for natural posing").  v1.  The part above "# CAFE" runs inside bergama_people_jobs_v1.py (people at work), the part below it inside bergama_people_cafe_v1.py
A second hidden Blender holds only feet, seat, the busy hand and the look; AutoPose moves the rest.  Fingers, cup and the hand on the table come from our script afterwards.
Our own pose stays when AutoPose fails or lifts the shoulders by more than 25 mm (as at railings).  Off: BGA_AUTOPOSE=0.  Separate Blender settings folder for the add-on: BGA_AUTOPOSE_USER
Works when every person has a line "AutoPose used" and no line has FLAG."""
import json, math, os, re, subprocess, sys

_AP = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def ap_solve(blend, job):
    """inside the second Blender: solves one person, writes the bones"""
    import importlib, time, addon_utils, bpy
    from mathutils import Matrix, Vector
    t0 = time.time()
    say = lambda *a: print("AP %3.0f s" % (time.time() - t0), *a, flush=True)
    J = json.load(open(job))
    addon_utils.enable("bl_ext.user_default.blaze_autopose", default_set=True)
    bpy.ops.wm.open_mainfile(filepath=blend)
    t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "bergama_people_cast_v1.py"), encoding="utf-8").read()
    i = t.index("class Pose:")
    g = dict(bpy=bpy, math=math, re=re, Matrix=Matrix, Vector=Vector)
    exec(t[i:t.index("\ndef ", i)], g)
    Pose = g["Pose"]
    import bl_ext.user_default.blaze_autopose as BA
    m = lambda n: importlib.import_module(BA.__name__ + "." + n)
    ctx, rig = bpy.context, bpy.data.objects[J["rig"]]
    base = {b.name: b.matrix_basis.copy() for b in rig.pose.bones}
    for o in ctx.view_layer.objects:
        o.select_set(False)
    rig.hide_viewport = False; rig.hide_set(False)
    s = ctx.scene.blaze_autopose_settings; s.armature = rig
    ctx.view_layer.objects.active = rig; rig.select_set(True)
    ops, st = m("rigging.operators"), m("rigging.storage")
    rd = (st if hasattr(st, "rig_data_for") else ops).rig_data_for(rig, create=True)
    lists = {"spine_list": ["spine", "spine.001", "spine.002", "spine.003", "neck", "head"]}
    for q in "LR":
        lists["leg_%s_list" % q.lower()] = [n + "." + q for n in ("toe", "foot", "shin", "thigh")]
        lists["hand_%s_list" % q.lower()] = [n + "." + q for n in ("hand", "forearm", "upper_arm", "shoulder")]
    for lst, names in lists.items():
        for n in names:
            ops._initialize_recorded_item(rig, lst, getattr(rd, lst).add(), n)
    rd.no_root_controller = True
    bpy.ops.blaze_autopose.rig_setup_reconstruct("EXEC_DEFAULT")
    T = Pose(s.tpose_armature)
    for q, k in (("L", 1), ("R", -1)):
        for n, c in (("upper_arm.", "forearm."), ("forearm.", "hand.")):
            T.aim(n + q, c + q, T.at(n + q) + Vector((k, 0, 0)))
        for n, c in (("thigh.", "shin."), ("shin.", "foot.")):
            T.aim(n + q, c + q, T.at(n + q) + Vector((0, 0, -1)))
    bpy.ops.blaze_autopose.confirm_tpose(); bpy.ops.blaze_autopose.confirm_tpose()
    say("set up", s.status_message)
    for b in rig.pose.bones:
        b.matrix_basis = base[b.name]
    ctx.view_layer.update()
    P = Pose(rig)
    L, B_, PI, TG = m("posing.lifecycle"), m("posing.live_bake"), m("posing.solve.pipeline"), m("posing.targets")
    B_.begin_live_proxy_visibility_transaction(ctx, s)
    try:
        PI.initialize_overlay_session(ctx, s, warm_reentry=False)
    except Exception:
        L.commit_overlay_solve_base(ctx, s); B_.ensure_live_visual_bake_session(ctx, s)
    B_.begin_live_proxy_visibility_transaction(ctx, s)
    for j in J["hold"]:
        L.activate_overlay_constraint(ctx, s, j, "POSITION")
    W, wrist = rig.matrix_world, {q: Vector(v) for q, v in J["wrist"].items()}
    for q, v in wrist.items():
        j = {"L": "LeftWrist", "R": "RightWrist"}[q]
        L.activate_overlay_constraint(ctx, s, j, "POSITION"); L.set_overlay_target(s, j, W @ v, mode="POSITION")
    look = W @ (P.at("head") + Vector(J["look"]) * 1.5)
    L.activate_overlay_constraint(ctx, s, "Head", "LOOK_AT"); L.set_overlay_target(s, "Head", look, mode="LOOK_AT")
    build = PI._build_request                               # the add-on's own inner function: an update of it can break this line

    def with_look(*a, **k):
        k["look_at_target_positions"] = {"Head": look}
        return build(*a, **k)
    PI._build_request = with_look
    want = {j: v.copy() for j, v in TG.overlay_target_positions(s).items()}
    for i in range(8):                                      # each solve starts from the pose reached; two were enough in the tests
        PI.solve_from_settings(ctx, use_live_apply_cache=True, target_positions=want)
        ctx.view_layer.update()
        B_.finish_live_visual_bake_session(ctx, s)
        off = max((P.at("hand." + q) - v).length for q, v in wrist.items())
        say("solve", i + 1, "hand off by %.0f mm" % (1000 * off))
        if off < .003 or i == 7:
            break
        L.commit_overlay_pose(ctx, s); B_.begin_live_proxy_visibility_transaction(ctx, s)
    B_.clear_live_proxy_visibility_transactions(s)
    if ctx.object and ctx.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    ctx.view_layer.update()
    json.dump(dict(off=off, bones={b.name: [list(r) for r in b.matrix_basis] for b in rig.pose.bones}), open(job + ".done", "w"))
    say("END good")


if _AP and _AP[0] == "solve":
    try:
        ap_solve(*_AP[1:3])
    except Exception:
        import traceback
        print("AP FLAG\n" + traceback.format_exc(), flush=True)
    sys.stdout.flush(); os._exit(0)


def basis(rig, B=None):
    """reads the pose, or puts one back"""
    if B is None:
        return {b.name: b.matrix_basis.copy() for b in rig.pose.bones}
    for b in rig.pose.bones:
        b.matrix_basis = Matrix(B[b.name])
    bpy.context.view_layer.update()


def autopose(key, rig, wrist, look, hold=("LeftAnkle", "RightAnkle", "Hips")):
    """AutoPose from the present pose: wrist = {"R": point}, look = direction, both in the rig's space -> True when the new pose is on the rig"""
    f = os.path.join(WORK, "autopose_" + key)
    if os.path.exists(f + ".json.done"):
        os.remove(f + ".json.done")
    bpy.ops.wm.save_as_mainfile(filepath=f + ".blend", copy=True, compress=False)
    json.dump(dict(rig=rig.name, wrist={q: list(v) for q, v in wrist.items()}, look=list(look), hold=list(hold)), open(f + ".json", "w"))
    env = dict(os.environ, CUDA_VISIBLE_DEVICES="")         # never the graphics card
    if env.get("BGA_AUTOPOSE_USER"):
        env["BLENDER_USER_RESOURCES"] = env["BGA_AUTOPOSE_USER"]
    try:
        out = subprocess.run([bpy.app.binary_path, "-b", "--python", os.path.join(_D, "bergama_people_autopose_v1.py"), "--", "solve", f + ".blend", f + ".json"], env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300).stdout
    except subprocess.TimeoutExpired:
        out = "AP FLAG\nno answer in 300 s"
    os.remove(f + ".blend")
    if not os.path.exists(f + ".json.done"):
        log("FLAG", key, "AutoPose gave no pose:", out[out.find("AP FLAG"):][-600:] if "AP FLAG" in out else out[-600:])
        return False
    R = json.load(open(f + ".json.done"))
    if R["off"] > .01:
        log("FLAG", key, "AutoPose leaves the hand %.0f mm off" % (1000 * R["off"]))
        return False
    basis(rig, R["bones"])
    return True


def shoulders(P):
    """height of the higher shoulder joint against the neck joint"""
    return max(P.at("upper_arm." + q).z for q in "LR") - P.at("neck").z


def finger(P, s):
    """lowest fingertip or knuckle of hand s"""
    return min(min(b.head.z, b.tail.z) for b in P.b if b.name.endswith("." + s) and re.match(r"f_|thumb", b.name))


def flat(P, sides):
    for b in P.b:
        if re.match(r"f_|thumb|palm", b.name) and b.name[-1] in sides:
            b.matrix_basis = Matrix()
    bpy.context.view_layer.update()


def lay(P, s, top):
    """fingers and thumb lie down on the table instead of standing on their tips"""
    for f, H in (("f_index.%s.", (.013, .008, .004)), ("f_middle.%s.", (.013, .008, .004)), ("f_ring.%s.", (.013, .008, .004)), ("f_pinky.%s.", (.012, .007, .004)), ("thumb.%s.", (.022, .014, .007))):
        for j, h in zip(("01", "02", "03"), H):
            n = f % j + s
            bpy.context.view_layer.update()
            v = P.b[n].tail - P.b[n].head
            dz = max(min(top + h - P.b[n].head.z, v.length * .95), -v.length * .95)
            w = Vector((v.x, v.y, 0)).normalized() * math.sqrt(v.length_squared - dz * dz) + Vector((0, 0, dz))
            P.turn(n, v.rotation_difference(w).to_matrix())


WORKING = ("pick", "reach", "prune", "pipette", "sample", "rake", "broom", "sickle", "counter", "kneel", "sit")
_plain = posed_job


def posed_job(key, rig, role, extra):
    """people at work: feet, both hands and the look come from our own pose, AutoPose finds back, hips and arms for them"""
    note = _plain(key, rig, role, extra)
    act, P = JOBS[key]["act"], Pose(rig)
    if act not in WORKING or os.environ.get("BGA_AUTOPOSE") == "0" or act == "sit" and extra != "table":
        return note
    mine, rise = basis(rig), shoulders(P)
    hands = {q: P.b["hand." + q].matrix.copy() for q in "LR"}
    rest = P.r.data.bones["head"].matrix_local.to_3x3().inverted()
    look = (P.b["head"].matrix.to_3x3() @ rest @ Vector((0, -1, 0))).normalized()
    P.straight(); P.down("L"); P.down("R")
    if not autopose(key, rig, {q: M.translation for q, M in hands.items()}, look, ("LeftAnkle", "RightAnkle") + (("Hips",) if act == "sit" else ())):
        basis(rig, mine)
        return note
    up = shoulders(P) - rise
    if up > .025:
        log("FLAG", key, "AutoPose lifts the shoulders by %.0f mm, our own pose stays" % (1000 * up))
        basis(rig, mine)
        return note
    for q, M in hands.items():                              # hands and fingers as in our pose, the tools fit them
        P.b["hand." + q].matrix = Matrix.Translation(P.at("hand." + q)) @ M.to_3x3().to_4x4()
        for b in P.b:
            if re.match(r"f_|thumb|palm", b.name) and b.name.endswith("." + q):
                b.matrix_basis = mine[b.name]
    bpy.context.view_layer.update()
    note = dict(note or {}, autopose=True, shoulders_mm=round(1000 * up), hands_off_mm=[round(1000 * (P.at("hand." + q) - M.translation).length) for q, M in hands.items()])
    log(key, "AutoPose used", note)
    return note


# CAFE
AP_LIFT = dict(job_caf_front_w=.0, job_caf_front_m=.0, job_caf_mid_w=-.005, job_caf_mid_m=.009, job_caf_out_w=-.014, job_caf_out_m=.020)      # metres, table height for these poses, measured on the finished people at a table of .75 m
QUIET = dict(job_caf_front_w=(.21, .43), job_caf_front_m=(.19, .46), job_caf_mid_w=None, job_caf_mid_m=(.22, .45), job_caf_out_w=(.22, .40), job_caf_out_m=None)      # the other hand: beside the plate (to the side, before the hip), None = on the thigh
_own = posed_job


def posed_job(key, rig, role, extra):
    act, P = JOBS[key]["act"], Pose(rig)
    if role != "sit" or act not in ("cup", "speak") or os.environ.get("BGA_AUTOPOSE") == "0":
        return _own(key, rig, role, extra)
    start = basis(rig)
    note = _own(key, rig, role, extra)
    mine, rise = basis(rig), shoulders(P)
    basis(rig, start)
    _posed(key, rig, role, extra)                           # legs and seat; AutoPose starts from the library's sitting pose
    left, down, s = LOOK[key]
    q, k = "L" if s == "R" else "R", 1 if s == "L" else -1
    a, b = math.radians(left), math.radians(down)
    look = Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), -math.sin(b)))
    hip = (P.at("thigh.L") + P.at("thigh.R")) / 2
    top = min(P.at("heel.02." + t).z for t in "LR") - .02 + TABLE + AP_LIFT.get(key, 0)
    r = .038
    if act == "cup":                                        # the cup stands beside the plate, the hand is round it
        d, n = Vector((-k * .35, -.93, -.06)).normalized(), Vector((-k * .93, .35, 0)).normalized()
        at = Vector((hip.x + k * .20, hip.y - (.50 if key == "job_caf_out_w" else .55), top + .053))
        goals = [at - n * (r + .020) - d * .078]
    else:                                                   # speaks: the open hand low over the table; 20 cm above it, close to the chest, lifted the shoulders by 59 mm
        goals = [Vector((hip.x + k * x, hip.y - y, top + z)) for x, y, z in ((.20, .46, .11), (.24, .49, .08))]
    lib = basis(rig)
    for goal in goals:
        basis(rig, lib)
        if not autopose(key, rig, {s: goal}, look):
            basis(rig, mine)
            return note
        up = shoulders(P) - rise
        log(key, "AutoPose lifts the shoulders by %.0f mm" % (1000 * up))
        if up <= .025:
            break
    else:
        log("FLAG", key, "shoulders too high, our own pose stays")
        basis(rig, mine)
        return note
    flat(P, "LR")                                           # fingers start flat

    def low(t):                                             # forearm over the table, height of its lowest point
        E, H_ = P.at("forearm." + t), P.at("hand." + t)
        return min((E.lerp(H_, i / 10).z - top for i in range(11) if E.lerp(H_, i / 10).y < hip.y - .17), default=1)

    def settle(t, to):                                      # the elbow hangs as low as the table allows; pushed out to the sides, all six looked as if they stood up
        for i in range(10):
            a = math.radians(10 * i)
            m = P.reach("upper_arm." + t, "forearm." + t, "hand." + t, to, ((1 if t == "L" else -1) * math.sin(a), .1, -math.cos(a)))
            if low(t) >= .035:
                break
        return m
    settle(s, goal)
    if QUIET[key]:
        m = settle(q, Vector((hip.x - k * QUIET[key][0], hip.y - QUIET[key][1], top + .040)))
        P.hand(q, (k * .30, -1, -.15), (0, 0, -1), 0)
        lay(P, q, top)
    else:                                                   # hand on the thigh, under the table
        h, n_ = P.at("thigh." + q), P.at("shin." + q)
        m = P.reach("upper_arm." + q, "forearm." + q, "hand." + q, h.lerp(n_, .30 if key == "job_caf_mid_w" else .38) + Vector((0, 0, .145 if key == "job_caf_mid_w" else .125)), (-k * .5, 1, -.3))
        P.hand(q, (k * .25, -1, (n_ - h).normalized().z - .12), (0, 0, -1), 10)
    miss = [m, (P.at("hand." + s) - goal).length]
    note = dict(autopose=True, shoulders_mm=round(1000 * up))
    if act == "cup":
        def grip():
            P.hand(s, d, n, 0)
            P.aim("thumb.01." + s, "thumb.02." + s, P.at("thumb.01." + s) + n * .8 + Vector((0, -.25, .1)))
            return wrap(P, s, at, (0, 0, 1), r)
        gap = grip()
        lift = top + .003 - finger(P, s)
        if lift > 0:                                        # little finger in the table: the hand holds the cup higher up, the cup stays
            flat(P, s)
            miss[1] = settle(s, goal + Vector((0, 0, lift)))
            gap = grip()
            note["hand_up_mm"] = round(1000 * lift)
        note["cup_gap_m"] = round(gap, 3)
        if gap > .015:
            log("FLAG", key, "a finger stands %.3f m off the cup" % gap)
        CUP[key] = (P.r.matrix_world @ at, r)
    else:
        P.hand(s, (-k * .10, -1, .35), (-k * .75, 0, .65), 13)
    note["fingers_above_table_mm"] = [round(1000 * (finger(P, t) - top)) for t in ((q, s) if QUIET[key] else (s,))]
    if min(note["fingers_above_table_mm"]) < 0:
        log("FLAG", key, "fingers in the table", note["fingers_above_table_mm"])
    rest = P.r.data.bones["head"].matrix_local.to_3x3().inverted()
    fwd = (P.b["head"].matrix.to_3x3() @ rest @ Vector((0, -1, 0))).normalized()
    note["look_off_deg"] = round(math.degrees(fwd.angle(look)), 1)
    note["short_by_m"] = [round(m, 3) for m in miss]
    if note["look_off_deg"] > 3 or max(miss) > .015:
        log("FLAG", key, "look or hands off", note)
    log(key, "AutoPose used", note)
    return note
