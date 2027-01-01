# -*- coding: utf-8 -*-
"""Bergama: adults dressed and posed for their job (Aras 28 Dec 2026: "regenerate all the people with human generator aswell according to the job they do").  v1.  Uses bergama_people_cast_v1.py beside it
make : blender -b --factory-startup --python bergama_people_jobs_v1.py -- make <Human Generator content folder> <kit folder> <work folder> <part> <parts>
merge: blender -b --factory-startup --python bergama_people_jobs_v1.py -- merge <content> <kit> <work>       adds them to kit.json and people_cast.json (fields job, act), contact sheet people_jobs_sheet.png
The library has lab coats and rubber boots.  Not in it, built here as plain shells over the clothes or simple bodies: waders, gloves, work vest, apron, rolled sleeves, tools.  Winter coats: the library's long coat in dark wool colours (no hoods)."""
import os, sys
_D = os.path.dirname(os.path.abspath(__file__))
_T = open(os.path.join(_D, "bergama_people_cast_v1.py"), encoding="utf-8").read()


def _r(a, b):
    global _T
    assert _T.count(a) == 1, (_T.count(a), a[:90])
    _T = _T.replace(a, b)


_r('''    f.set(pick(f.get_options(ctx), outfit), ctx)
    w.set(pick(w.get_options(ctx), shoes), ctx)
''', '''    f.set(pick(f.get_options(ctx), outfit), ctx)
    if shoes:
        w.set(pick(w.get_options(ctx), shoes), ctx)
''')
_T = _T.replace('jeans|chinos|pants|skirt"', 'jeans|chinos|pants|skirt|shorts"')      # shorts are trousers too
_r('''    note = posed(key, h.objects.rig, role, extra)
''', '''    note = posed_job(key, h.objects.rig, role, extra)
''')
_r('''    if not cloth or not shoe or not top or''', '''    if not cloth or not shoe and shoes or not top or''')
_r('''    hands = [((r.pose''', '''    BN = {b.name: (r.matrix_world @ b.head, r.matrix_world @ b.tail) for b in r.pose.bones}
    hands = [((r.pose''')
_r('''    new = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(new)
''', '''    new = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(new)
    for g in o.vertex_groups:
        if g.name not in new.vertex_groups:
            new.vertex_groups.new(name=g.name)
''')
_r('''    moved = tidy()
''', '''    before_tidy(key, parts, BN)
    moved = tidy()
''')
_r('''    mats, objs = {}, []
''', '''    parts += gear(key, parts, BN, body_, legs)
    mats, objs = {}, []
''')
_r('''        thin(o, LIMIT[kind] if kind != "cloth"''', '''        if kind == "gear":
            continue
        thin(o, LIMIT[kind] if kind != "cloth"''')
_r('''        me = o.data
        size = 512 if kind in ("shoes", "eye")''', '''        me = o.data
        if kind == "gear":
            tag = "%s|%s" % (key, name)
            mats[tag] = dict(col=None, alpha=None, nor=None, bump=None, color=[round(float(q), 4) for q in lin(o["hex"])], rough=o["rough"], metal=o["metal"], clear=0.0)
            me.materials.clear(); me.materials.append(bpy.data.materials.new(tag))
            me.polygons.foreach_set("material_index", np.zeros(len(me.polygons), np.int32))
            while len(me.uv_layers) > 1:
                me.uv_layers.remove(me.uv_layers[-1])
            (me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name="UVMap")).name = "UVMap"
            for q in [q.name for q in me.color_attributes]:
                me.color_attributes.remove(me.color_attributes[q])
            objs.append(o)
            continue
        size = 512 if kind in ("shoes", "eye")''')
_r('''for k, _, o in parts if k == "shoes")
    bpy.ops''', '''for k, _, o in parts if k == ("shoes" if shoe else "skin"))
    bpy.ops''')
_r('''triangles=n, **note)
''', '''triangles=n, job=JOBS[key]["job"], act=JOBS[key]["act"], **note)
    cast["season"] = JOBS[key].get("season")
''')
_r('''yaw={"hg_w19": 15, "hg_w20": -12, "hg_m18": -8, "hg_m19": 10}[key]''', '''yaw=0''')
_r('''text("%s  %d y  %d cm  %s%s" % (k[3:], c["age"], c["height_cm"], c["role"], "" if c["seat_height"] is None else "  seat %.2f" % c["seat_height"]), x, z - .13, .085)''',
   '''text("%s / %s%s" % (c["job"], c["act"], " / winter" if c.get("season") else ""), x, z - .13, .085)''')
exec(compile(_T[:_T.index('\nif MODE == "make":\n    begin()')], "bergama_people_cast_v1.py", "exec"), globals())
C.update(white="F1F1EE", rust="8A4B34", wine="4C2528", grass="55663F", navy="2A3546", wool="4A4340", straw="D3C08E")
BF, BM = "HG_Garden_Boot_Female", "HG_Garden_Boot_Male"
SF, SM, DS = "HG_Leather_Sneakers_Female", "HG_Suede_Sneakers_Male", "HG_Suede_Dress_Shoe"
# key: (row as in the cast, job, act, gear, season)
P_ = {
    # long section first
    "job_farmer_pick": (("male", "Jack", 46, 178, (), "Short Combed", "grey", "Summer_Lawyer", "brick", "offwhite", "stone", BM, "olive", "HG_Walking", "stand"), "farmer", "pick", ("rolled",)),
    "job_farmer_kneel": (("female", "Lisa", 39, 166, (), "Bun", "chestnut", "Weekend_Warrior", "slate", "offwhite", "denim", BF, "olive", "HG_Walking", "stand"), "farmer", "kneel", ("rolled", "gloves")),
    "job_farmer_reach": (("male", "Liam", 31, 182, (), "Short Side Part", "black", "Summer_Lawyer", "greygreen", "sand", "denim", BM, "brown", "HG_Walking", "stand"), "farmer", "reach", ("rolled",)),
    "job_greenhouse_pick": (("female", "Maya", 29, 164, (), "Bun", "black", "Weekend_Warrior", "sand", "sand", "denim", BF, "greygreen", "HG_Walking", "stand"), "greenhouse worker", "pick", ("gloves", "apron_green")),
    "job_lab_pipette": (("female", "Nova", 33, 168, (), "Ponytail", "dark", "Lab Tech", "white", "slate", "char", SF, "offwhite", "HG_Walking", "stand"), "lab staff", "pipette", ("pipette",)),
    "job_lab_sit": (("male", "Noah", 37, 179, (), "Short Combed", "dark", "Lab Tech", "white", "greygreen", "dark", SM, "offwhite", "HG_sitting_straight", "sit", "table"), "lab staff", "sit", ()),
    "job_lab_walk": (("male", "Dan", 28, 181, (), "Short Curly Fade", "black", "Lab Tech", "white", "dark", "stone", SM, "slate", "HG_walking_3", "walk"), "lab staff", "walk", ("case",)),
    "job_lab_clipboard": (("female", "Black 1", 44, 165, (), "Curly Afro", "black", "Lab Tech", "white", "blush", "dark", SF, "offwhite", "HG_Walking", "stand"), "lab staff", "clipboard", ("clipboard",)),
    "job_lab_talk": (("male", "Michael", 55, 176, ("overweight", .15), "Thin Side Comb", "grey", "Lab Tech", "white", "sand", "char", DS, "brown", "HG_Walking", "stand"), "lab staff", "talk", ()),
    "job_researcher_sit": (("female", "Asian 1", 35, 163, (), "Bob Short", "black", "Skinny_Look", "greygreen", "greygreen", "char", SF, "offwhite", "HG_sitting_straight", "sit", "table"), "researcher", "sit", ()),
    "job_researcher_talk": (("male", "Max", 41, 180, (), "Slicked Back", "chestnut", "Smart_Casual", "slate", "slate", "sand", DS, "brown", "HG_Walking", "stand"), "researcher", "talk", ()),
    "job_sampler_sample": (("male", "Asian 1", 34, 176, (), "Short Combed", "black", "Weekend_Warrior", "stone", "stone", "olive", BM, "olive", "HG_Walking", "stand"), "water sampler", "sample", ("waders", "gloves", "bottle")),
    "job_sampler_clipboard": (("female", "Caucasian 1", 30, 169, (), "Ponytail Short", "light", "Weekend_Warrior", "slate", "slate", "olive", BF, "olive", "HG_Walking", "stand"), "water sampler", "clipboard", ("waders", "clipboard")),
    "job_bed_cleaner_rake": (("male", "Black 1", 43, 183, ("muscular", .2), "Buzzcut Fade", "black", "Weekend_Warrior", "offwhite", "offwhite", "olive", BM, "olive", "HG_Walking", "stand"), "bed cleaner", "rake", ("waders", "gloves", "rake")),
    "job_reed_sickle": (("female", "Caucasian 2", 48, 167, (), "Bun", "grey", "Weekend_Warrior", "rust", "rust", "olive", BF, "olive", "HG_Walking", "stand"), "reed gardener", "sickle", ("waders", "gloves", "sickle")),
    "job_gardener_prune": (("male", "Mortimer", 52, 177, (), "Short Side Combed", "grey", "Weekend_Warrior", "grass", "char", "stone", BM, "brown", "HG_Walking", "stand"), "gardener", "prune", ("gloves", "shears")),
    "job_gardener_kneel": (("female", "Black 2", 36, 170, (), "Bun", "black", "Weekend_Warrior", "grass", "offwhite", "dark", BF, "grass", "HG_Walking", "stand"), "gardener", "kneel", ("gloves",)),
    "job_cleaner_broom": (("male", "Asian 2", 49, 172, (), "Short Combed", "black", "Weekend_Warrior", "navy", "navy", "char", SM, "brown", "HG_Walking", "stand"), "park cleaner", "broom", ("vest", "gloves", "broom")),
    "job_cyclist_push": (("female", "Asian 2", 27, 167, (), "Ponytail", "dark", "Skinny_Look", "offwhite", "offwhite", "denim", SF, "offwhite", "HG_walking_2", "walk"), "cyclist", "push", ()),
    "job_student_sit": (("female", "Black 3", 21, 165, (), "Curls High Top Fade", "black", "Weekend_Warrior", "olive", "olive", "denim", SF, "offwhite", "HG_sitting_straight", "sit"), "student", "sit", ("book",)),
    "job_talk_1": (("female", "Asian 3", 40, 162, (), "Bob Long", "black", "Relaxed_Dresscode", "sand", "offwhite", "dark", SF, "sand", "HG_Walking", "stand"), "visitor", "talk", ()),
    "job_talk_2": (("male", "Caucasian 1", 45, 184, (), "Combed Stylized", "light", "Smart_Casual", "greygreen", "greygreen", "sand", SM, "brown", "HG_Walking", "stand"), "visitor", "talk", ()),
    "job_talk_3": (("female", "Caucasian 3", 26, 171, (), "Medium Center Part", "blond", "Presentation", "offwhite", "offwhite", "denim", SF, "offwhite", "HG_Walking", "stand"), "visitor", "talk", ()),
    "job_talk_4": (("male", "Black 2", 32, 180, (), "Short Curly Fade", "black", "Summer_Lawyer", "slate", "slate", "stone", DS, "brown", "HG_Walking", "stand"), "visitor", "talk", ()),
    "job_talk_5": (("female", "Caucasian 4", 63, 161, ("overweight", .25), "Pixie", "white", "Skinny_Look", "wine", "wine", "char", DS, "brown", "HG_Walking", "stand"), "visitor", "talk", ()),
    "job_talk_6": (("male", "Asian 3", 24, 177, (), "Pixie Messy", "black", "Casual_Weekday", "straw", "straw", "dark", SM, "offwhite", "HG_Walking", "stand"), "visitor", "talk", ()),
    # seasons
    "job_wade_1": (("female", "Asian 4", 25, 166, (), "Ponytail", "black", "Beach_Day", "offwhite", "offwhite", "slate", None, "offwhite", "HG_walking_2", "walk"), "visitor", "wade", ()),
    "job_wade_2": (("male", "Caucasian 2", 35, 183, (), "Short Side Part", "chestnut", "Office_Excursion", "slate", "slate", "sand", None, "offwhite", "HG_walking_3", "walk"), "visitor", "wade", ()),
    "job_wade_3": (("female", "Black 4", 31, 169, (), "Bun", "black", "Office_Excursion", "straw", "straw", "dark", None, "offwhite", "HG_walking_5", "walk"), "visitor", "wade", ()),
    "job_wade_4": (("male", "Black 3", 28, 185, (), "Buzzcut Fade", "black", "Beach_Day", "brick", "brick", "stone", None, "offwhite", "HG_walking_4", "walk"), "visitor", "wade", ()),
    "job_wade_5": (("male", "Asian 4", 58, 171, ("overweight", .2), "Short Combed", "grey", "BBQ_Barry", "greygreen", "offwhite", "char", None, "offwhite", "HG_Walking", "walk"), "visitor", "wade", ()),
    "job_winter_1": (("female", "Asian 5", 38, 165, (), "Bob Bangs", "black", "Lab Tech", "wool", "sand", "dark", DS, "brown", "HG_walking_3", "walk"), "visitor", "walk", (), "winter"),
    "job_winter_2": (("male", "Caucasian 3", 50, 180, (), "Slicked Back", "grey", "Lab Tech", "navy", "stone", "char", DS, "brown", "HG_walking_5", "walk"), "visitor", "walk", (), "winter"),
    "job_winter_3": (("female", "Caucasian 5", 29, 172, (), "Medium Side Part", "light", "Lab Tech", "olive", "offwhite", "denim", SF, "offwhite", "HG_walking_2", "walk"), "visitor", "walk", (), "winter"),
    "job_winter_4": (("male", "Black 4", 40, 186, (), "Short Combed", "black", "Lab Tech", "brown", "char", "dark", DS, "brown", "HG_walking_4", "walk"), "visitor", "walk", (), "winter"),
    "job_winter_5": (("female", "Black 5", 54, 167, (), "Undercut", "black", "Lab Tech", "wine", "char", "char", DS, "brown", "HG_Walking", "stand"), "visitor", "talk", (), "winter"),
    "job_winter_6": (("male", "Asian 5", 33, 175, (), "Short Side Part", "black", "Lab Tech", "char", "slate", "denim", SM, "brown", "HG_Walking", "stand"), "visitor", "talk", (), "winter"),
    # cafe
    "job_cafe_tray": (("female", "Asian 6", 24, 168, (), "Bun", "dark", "Stock_Exchange", "offwhite", "offwhite", "char", DS, "brown", "HG_walking_3", "walk"), "cafe staff", "tray", ("apron", "tray")),
    "job_cafe_counter": (("male", "Asian 6", 30, 178, (), "Short Curly Fade", "black", "Summer_Lawyer", "offwhite", "offwhite", "char", DS, "brown", "HG_Walking", "stand"), "cafe staff", "counter", ("apron",)),
}
CAST = {k: v[0] for k, v in P_.items()}
JOBS = {k: dict(job=v[1], act=v[2], gear=v[3], season=v[4] if len(v) > 4 else None) for k, v in P_.items()}
_posed, _tint = posed, tint


def tint(o, colour):
    """the lab coat's own colour picture comes out as a check: one plain colour instead"""
    _tint(o, colour)
    if "Lab_Coat" in o.name:
        for m in o.data.materials:
            for n in m.node_tree.nodes if m and m.node_tree else ():
                if n.bl_idname == "ShaderNodeBsdfPrincipled":
                    for l in list(n.inputs["Base Color"].links):
                        m.node_tree.links.remove(l)
                    n.inputs["Base Color"].default_value = (*lin(C[colour]), 1)


def lean(P, deg, back=.0):
    """bends in the hips, feet stay where they are, hips go back as balance"""
    A = {s: P.at("foot." + s) for s in "LR"}
    P.move(Vector((0, back, -.02)))
    P.turn("spine", Matrix.Rotation(math.radians(deg), 3, "X"))
    for s, k in (("L", 1), ("R", -1)):
        P.leg(s, A[s], (k * .12, -1, 0), (k * .25, -1, -.42))


def standing(P):
    """a quiet stand: hips over the feet, feet a shoulder apart -> mean of the ankles, height of the sole"""
    P.straight()
    A = {s: P.at("foot." + s) for s in "LR"}
    sole = min(P.at("heel.02." + s).z for s in "LR") - .02
    zf = min(A["L"].z, A["R"].z)
    c = (P.at("thigh.L") + P.at("thigh.R")) / 2
    leg = (P.at("shin.L") - P.at("thigh.L")).length + (P.at("foot.L") - P.at("shin.L")).length
    P.move(Vector((0, 0, zf + leg - .02 - c.z)))
    c = (P.at("thigh.L") + P.at("thigh.R")) / 2
    for s, k in (("L", 1), ("R", -1)):
        P.leg(s, (c.x + k * .13, c.y + (.05 if k > 0 else -.07), zf), (k * .1, -1, 0), (k * .25, -1, -.42))
    return Vector((c.x, c.y, sole)), zf


def posed_job(key, rig, role, extra):
    act, P = JOBS[key]["act"], Pose(rig)
    if role == "sit":
        note = _posed(key, rig, role, extra)
        if act == "sit" and JOBS[key]["job"] == "student":
            hip = (P.at("thigh.L") + P.at("thigh.R")) / 2
            P.bend(10, -12)
            P.reach("upper_arm.L", "forearm.L", "hand.L", hip + Vector((.15, -.30, .17)), (.5, .5, -1)); P.hand("L", (-.4, -1, 0), (0, 0, -1), 20)
            P.reach("upper_arm.R", "forearm.R", "hand.R", hip + Vector((-.13, -.27, .19)), (-.5, .5, -1)); P.hand("R", (.4, -1, -.1), (.2, 0, -1), 30)
        return note
    if act in ("walk", "wade"):
        return _posed(key, rig, "walk", None)

    def hand(s, x, y, z, d=(0, -1, -.1), palm=(0, 0, -1), curl=18, pole=None):
        k = 1 if s == "L" else -1
        m = P.reach("upper_arm." + s, "forearm." + s, "hand." + s, o + Vector((x, y, z)), pole or (k * .5, .4, -1))
        P.hand(s, d, palm, 0)
        look[s] = (d, palm)
        if act in ("pick", "kneel"):
            bend(P, s, palm, pinch=True)
        else:
            bend(P, s, palm, min(curl / 18, 1.5))
        return round(m, 2)
    look = {}
    miss = []
    if act in ("push", "tray"):                             # walking legs, own arms
        A = {s: P.at("foot." + s) for s in "LR"}
        sole = min(P.at("heel.02." + s).z for s in "LR") - .02
        o = Vector(((A["L"].x + A["R"].x) / 2, P.at("spine").y, sole))
        P.straight(); P.bend(5 if act == "push" else 0)
        if act == "push":
            miss = [hand("L", .24, -.38, 1.02, curl=35), hand("R", -.24, -.38, 1.02, curl=35)]
        else:
            P.down("R")
            miss = [hand("L", .20, -.33, 1.10, (0, -1, 0), (0, 0, 1), 4)]
        return dict(short_by_m=miss)
    o, zf = standing(P)
    j = sum(map(ord, key))
    if act == "talk":
        P.bend(2, 3, (-1) ** j * 12)
        s, q = ("R", "L") if j % 2 else ("L", "R")
        k = 1 if s == "L" else -1
        P.down(q)
        if j % 3:                                           # the second hand joins in
            miss.append(hand(q, -k * .16, -.27, 1.02 + .03 * (j % 4), (k * .4, -1, .1), (k * .5, 0, .8), 14))
        miss.append(hand(s, k * .20, -.33, 1.12 + .04 * (j % 4), (k * .15, -1, .25), (-k * .6, 0, .7), 10))
    elif act == "pick":
        lean(P, 24, .08); P.bend(24, -8)
        miss = [hand("L", .13, -.47, .92, (-.1, -1, -.5), (-.7, 0, -.6), 22), hand("R", -.11, -.47, .90, (.1, -1, -.5), (.7, 0, -.6), 26)]
    elif act == "kneel":
        hip = (P.at("thigh.L") + P.at("thigh.R")) / 2
        thigh, shin = (P.at("shin.L") - P.at("thigh.L")).length, (P.at("foot.L") - P.at("shin.L")).length
        P.move(Vector((0, 0, o.z + thigh * .97 + .075 - hip.z)))
        P.turn("spine", Matrix.Rotation(math.radians(30), 3, "X"))
        P.leg("L", (o.x + .13, o.y - thigh * .92, zf), (.15, -.5, 1), (.12, -1, -.42))
        P.leg("R", (o.x - .12, o.y + shin * .95, o.z + .215), (-.05, -1, -.6), (0, .25, -1))
        P.bend(36, -4)
        miss = [hand("L", .11, -.49, .61, (-.25, -.9, -.35), (0, 0, -1), 20), hand("R", -.12, -.52, .26, (.1, -.8, -.7), (.6, 0, -.6), 28)]      # one arm rests on the knee, the other works at the ground
        flat(P, "L"); bend(P, "L", (0, 0, -1), 1.2)
    elif act == "reach":
        P.bend(-6, -8)
        P.down("L")
        miss = [hand("R", -.16, -.30, 1.96, (.05, -.5, 1), (0, -1, -.2), 24, (-1, -.2, -.6)), hand("L", .20, -.22, 1.24, (0, -1, .3), (-.4, 0, .8), 16)]
    elif act == "prune":
        P.bend(-5, -8)
        miss = [hand("R", -.09, -.34, 1.66, (.1, -.7, .7), (.8, 0, 0), 40, (-1, 0, -.6)), hand("L", .10, -.36, 1.70, (-.1, -.7, .7), (-.8, 0, 0), 40, (1, 0, -.6))]
    elif act == "pipette":
        P.bend(9, 16)
        miss = [hand("R", -.08, -.36, 1.14, (.35, -1, -.1), (.8, 0, -.3), 30), hand("L", .13, -.36, 1.04, (-.4, -1, 0), (-.5, 0, .3), 26)]
    elif act == "clipboard":
        P.bend(5, 18)
        miss = [hand("L", .12, -.28, 1.05, (-.8, -.7, 0), (0, 0, 1), 8), hand("R", -.07, -.34, 1.13, (.5, -1, -.3), (.2, 0, -1), 32)]
    elif act == "sample":
        lean(P, 44, .14); P.bend(30, -10)
        miss = [hand("R", -.12, -.56, .42, (0, -.7, -.8), (.8, 0, 0), 34), hand("L", .22, -.34, .62, (0, -.6, -.8), (0, .9, -.4), 12)]
    elif act in ("rake", "broom"):
        lean(P, 9, .03); P.bend(14, 4)
        miss = [hand("R", -.13, -.22, 1.24, (.5, -.9, 0), (.4, -.2, -1), 42), hand("L", .04, -.42, .82, (-.5, -.9, 0), (-.4, 0, 1), 42)]
    elif act == "sickle":
        lean(P, 36, .12); P.bend(30, -8)
        miss = [hand("L", .10, -.56, .66, (-.3, -1, -.2), (-.8, 0, 0), 40), hand("R", -.16, -.50, .46, (.4, -.8, -.3), (.6, 0, -.7), 40)]
    elif act == "counter":
        P.bend(12, 6)
        miss = [hand("L", .18, -.40, .965, (-.2, -1, -.15), (0, 0, -1), 6), hand("R", -.16, -.42, .965, (.2, -1, -.15), (0, 0, -1), 14)]
    else:
        raise RuntimeError("no pose for " + act)
    if act in ("rake", "broom", "prune", "sickle", "pipette", "sample"):
        return dict(short_by_m=miss, tool_gap_m=held_tools(key, P, act, look))
    if act == "counter":
        for s in "LR":
            lay(P, s, o.z + .925)
    return dict(short_by_m=miss)


def body(name, V, F, hexa, rough=.6, metal=0.0):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in V], [], F); me.update()
    ob = bpy.data.objects.new("part_" + name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob["hex"], ob["rough"], ob["metal"] = hexa, rough, metal
    return ("gear", name, ob)


def axes(d, side=(1, 0, 0)):
    d = Vector(d).normalized()
    a = Vector(side); a = (a - d * a.dot(d))
    a = a.normalized() if a.length > .05 else d.orthogonal().normalized()
    return a, d.cross(a), d


def stick(a, b, r, n=24, r2=None):
    a, b = Vector(a), Vector(b)
    u, v, _ = axes(b - a)
    V = [p + (u * math.cos(6.28319 * i / n) + v * math.sin(6.28319 * i / n)) * q for p, q in ((a, r), (b, r2 or r)) for i in range(n)]
    return V, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))]


def box(c, u, v, w):
    """middle and the three half edges"""
    V = [Vector(c) + Vector(u) * a + Vector(v) * b + Vector(w) * d for d in (-1, 1) for b in (-1, 1) for a in (-1, 1)]
    return V, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]


def join(*L):
    V, F = [], []
    for v, f in L:
        F += [tuple(i + len(V) for i in q) for q in f]; V += list(v)
    return V, F


ARM = re.compile(r"(shoulder|upper_arm|forearm|hand|palm|f_|thumb)")


def weights(o, rx):
    ids = {g.index for g in o.vertex_groups if rx.match(re.sub("^DEF-", "", g.name))}
    off = {g.index for g in o.vertex_groups if re.match(r"(mask_|lip_|Hair_|Head$|eyeball_)", g.name)}      # helper groups that move nothing, they halved the arm's share
    return np.array([sum(g.weight for g in v.groups if g.group in ids) / max(sum(g.weight for g in v.groups if g.group not in off), 1e-6) for v in o.data.vertices])


def before_tidy(key, parts, BN):
    """sleeves end above the elbow's lower third; trousers end inside the boots"""
    import bmesh
    g = JOBS[key]["gear"]
    top = [o for k, m, o in parts if k == "cloth" and not re.search("jeans|chinos|pants|skirt|shorts", m)]
    for o in top:                                           # the shirt lies 7 mm deeper than the open jacket above it
        if len(top) > 1 and re.search("tshirt|sweater", o.name, re.I):
            sk = next(q for k, _, q in parts if k == "skin")      # both layers of the shirt close to the body, so nothing comes through the open jacket
            fa, wa = [weights(q, re.compile(r"(upper_arm|forearm|hand|palm|f_|thumb)")) for q in (sk, o)]
            full, body = tree(sk), tree(sk, [fa[list(p.vertices)].mean() < .3 for p in sk.data.polygons])      # the belly of the shirt never jumps to a hand resting in front of it
            for v in o.data.vertices:
                q = (full if wa[v.index] > .3 else body).find_nearest(v.co, .12)
                if q[0] is not None:
                    d = v.co - q[0]
                    v.co = q[0] + d * min(1.0, .006 / max(d.length, 1e-6))

    def drop(o, hit):
        b = bmesh.new(); b.from_mesh(o.data)
        F = [f for f in b.faces if hit(f.calc_center_median())]
        n = len(F)
        bmesh.ops.delete(b, geom=F, context="FACES")
        b.to_mesh(o.data); b.free()
        return n

    def along(p, bone, far):
        a, b = BN[bone]
        t = (p - a).dot(b - a) / (b - a).length_squared
        return t, (p - a - (b - a) * t).length < far

    def cut(o, bone, at_, far, lo, hi):                     # straight cut through the faces first, so the new edge has no teeth
        b = bmesh.new(); b.from_mesh(o.data)
        a, e = BN[bone]
        F = [f for f in b.faces for t, ok in [along(f.calc_center_median(), bone, far)] if ok and lo < t < hi]
        bmesh.ops.bisect_plane(b, geom=list({q for f in F for q in list(f.verts) + list(f.edges)}) + F, plane_co=a + (e - a) * at_, plane_no=(e - a).normalized())
        b.to_mesh(o.data); b.free()
    end = .28 if "rolled" in g else .86 if "gloves" in g else .93 if key in CAPTURED else None      # sleeves: rolled up, tucked into the cuff of the glove, or cut straight at the wrist
    if end == .93 and not key.startswith("job_table"):      # not at the table: it pushed lining, sleeve and turned-up cuff onto one surface, which looked torn close up.  The sleeve lies clear of the forearm, so no skin comes through its end
        sk = tree(next(o for k, m, o in parts if k == "skin"))
        for o in top:
            fw = weights(o, re.compile(r"(forearm|hand|palm|f_|thumb)"))
            gap = .004 if len(top) > 1 and re.search("tshirt|sweater", o.name, re.I) else .010 if len(top) > 1 else .007
            for v in o.data.vertices:
                if fw[v.index] > .5 and any(ok and .45 < t < 1.1 for t, ok in (along(v.co, "forearm." + s, .14) for s in "LR")):
                    p, nor, _, _ = sk.find_nearest(v.co, .05)
                    if p is not None and (v.co - p).dot(nor) < gap:
                        v.co += nor * (gap - (v.co - p).dot(nor))
            o.data.update()
    if end:
        n = 0
        for o in [o for k, m, o in parts if k == "cloth" and not re.search("jeans|chinos|pants", m)]:
            for s in "LR":
                cut(o, "forearm." + s, end, .14, end - .2, end + .2)
            fw = weights(o, re.compile(r"(forearm|hand|palm|f_|thumb)"))      # only faces that follow the forearm: the chest behind a raised hand stays
            b = bmesh.new(); b.from_mesh(o.data)
            F = [f for f in b.faces if sum(fw[v.index] for v in f.verts) / len(f.verts) > .5 and any(end < t < 1.5 and ok for t, ok in (along(f.calc_center_median(), "forearm." + s, .14) for s in "LR"))]
            n += len(F)
            bmesh.ops.delete(b, geom=F, context="FACES")
            b.to_mesh(o.data); b.free()
        log("  %s: %d faces of the sleeves away" % (key, n))
    if end == .93:                                          # arm inside a long sleeve stays away
        o = next(o for k, m, o in parts if k == "skin")
        drop(o, lambda p: any(ok and .1 < t < 1.02 for t, ok in (along(p, "upper_arm." + s, .09) for s in "LR")) or any(ok and -.1 < t < .70 for t, ok in (along(p, "forearm." + s, .09) for s in "LR")))
    if "rolled" in g:                                       # skin inside the sleeve stays away (cast script shows the whole arm)
        o = next(o for k, m, o in parts if k == "skin")
        drop(o, lambda p: any(ok and .1 < t < 1.02 for t, ok in (along(p, "upper_arm." + s, .09) for s in "LR")) or any(ok and -.1 < t < .2 for t, ok in (along(p, "forearm." + s, .09) for s in "LR")))
    low = [o for k, m, o in parts if k == "cloth" and re.search("jeans|chinos|pants", m)]
    bent = [s for s in "LR" if (BN["thigh." + s][1] - BN["thigh." + s][0]).normalized().z > -.6]
    if bent and low:                                        # sitting or kneeling: smooth folds at the hip
        def near(o):
            E = np.array([e.vertices[:] for e in o.data.edges]); n = len(o.data.vertices); c = np.bincount(E.ravel(), minlength=n).clip(1)[:, None]
            def mean(X):
                S = np.zeros_like(X); np.add.at(S, E[:, 0], X[E[:, 1]]); np.add.at(S, E[:, 1], X[E[:, 0]])
                return S / c
            return mean
        for o in low:
            mean = near(o); P = np.array([v.co[:] for v in o.data.vertices]); w = np.zeros(len(P))
            for s in bent:
                a, e = BN["thigh." + s]
                w = np.maximum(w, np.clip(1.6 - np.linalg.norm(P - np.array(a.lerp(e, .15)), axis=1) / .16, 0, 1))
            for _ in range(25):
                P += (mean(P) - P) * (.6 * w)[:, None]
            for v, p in zip(o.data.vertices, P):
                v.co = p
            o.data.update()
        hip = (BN["thigh.L"][0] + BN["thigh.R"][0]) / 2
        for o in [o for o in top if re.search("coat", o.name, re.I)]:      # the library coat has slits in front that gape on the lap: seated it ends straight above the thighs, like a short work coat
            b = bmesh.new(); b.from_mesh(o.data)
            bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, hip.z + .085), plane_no=(0, 0, -1), clear_outer=True)
            b.to_mesh(o.data); b.free(); o.data.update()
            log("  %s: %s ends above the thighs" % (key, o.name))
    if "Garden_Boot" in (CAST[key][11] or ""):
        shoes = [o for k, _, o in parts if k == "shoes"]
        for s in "LR":
            T = [along(v.co, "shin." + s, .13) for o in shoes for v in o.data.vertices]
            top = min((t for t, ok in T if ok), default=1.0)
            a, e = BN["shin." + s]
            rim = [v.co - a - (e - a) * t for o in shoes for v in o.data.vertices for t, ok in [along(v.co, "shin." + s, .13)] if ok and t < top + .05]      # the boot's own middle, not the shin's
            mid = sum(rim, Vector()) / len(rim) if rim else Vector()
            wide = sorted((q - mid).length for q in rim)
            wide = wide[int(len(wide) * .2)] - .010 if wide else 1.0
            for o in [o for k, m, o in parts if k == "cloth" and re.search("jeans|chinos|pants", m)]:      # the trouser leg narrows into the boot
                for v in o.data.vertices:
                    t, ok = along(v.co, "shin." + s, .16)
                    if ok and t > top - .3:
                        c = a + (e - a) * t + mid * min(1.0, (t - top + .3) / .3)
                        v.co = c + (v.co - c) * min(1.0, (wide + max(0, top - .03 - t) * (e - a).length * .6) / max((v.co - c).length, 1e-6))
                cut(o, "shin." + s, top + .10, .16, top - .1, top + .3)
            n = sum(drop(o, lambda p: (lambda t, ok: ok and t > top + .10)(*along(p, "shin." + s, .16))) for k, m, o in parts if k == "cloth" and re.search("jeans|chinos|pants", m))
            log("  %s: boot %s begins at %.2f of the shin, %d faces of the trousers inside it away" % (key, s, top, n))


def gear(key, parts, BN, skin, legs):
    G, act, out = JOBS[key]["gear"], JOBS[key]["act"], []
    cloth = [o for k, _, o in parts if k == "cloth"]
    ups, low = [o for o in cloth if not legs.search(o.name)], [o for o in cloth if legs.search(o.name)]
    hip, neck = (BN["thigh.L"][0] + BN["thigh.R"][0]) / 2, BN["neck"][0]
    ax = neck - hip
    high = lambda p: (p - hip).dot(ax) / ax.length_squared      # 0 = hips, 1 = neck
    palm = {s: BN["hand." + s][0].lerp(BN["f_middle.01." + s][0], .85) for s in "LR"}
    palm.update(HOLD.get(key, {}))
    sole = min((v.co.z for k, _, o in parts if k in ("shoes", "skin") for v in o.data.vertices), default=0)
    if "waders" in G:
        out += shell("wader_legs", low, lambda p, w: 1.0, .008, skin, "4B5138", .55) + shell("wader_bib", ups, lambda p, w: min(high(p) + .35, .66 - high(p), .25 - w), .009, skin, "4B5138", .55)
        out += shell("wader_strap", ups, lambda p, w: min(high(p) - .6, 1.05 - high(p), .022 - abs(abs((p - hip).x) - .095), .75 - w), .017, skin, "2B2D28", .6, press=0)
    if "gloves" in G:
        _arm = globals()["ARM"]
        globals()["ARM"] = re.compile(r"(hand|palm|f_|thumb)")      # share of the hand instead of the arm
        try:
            out += shell("gloves", [o for k, m, o in parts if k == "skin"][:1], lambda p, w: w - .30, .0035, None, "7A6A4C", .8, press=.002)
        finally:
            globals()["ARM"] = _arm
        for s in "LR":                                      # cuff: a short tube over sleeve and wrist
            a, e = BN["forearm." + s]
            ln, d = (e - a).length, (e - a).normalized()
            fore = {o: weights(o, re.compile(r"(forearm|hand|palm|f_|thumb)")) for k, _, o in parts if k in ("skin", "cloth")}      # nothing of chest or hip
            D_ = sorted(q for k, _, o in parts if k in ("skin", "cloth") for v in o.data.vertices if fore[o][v.index] > .5 for u in [(v.co - a).dot(d) / ln] if .74 < u < .86 for q in [(v.co - a - d * u * ln).length] if q < .075)
            wide = min(D_[int(len(D_) * .9)] + .003, .046) if D_ else .045
            out.append(body("glove_cuff_" + s, *stick(a + d * ln * .80, e + d * .012, wide, 28, .036), "7A6A4C", .8))
            out[-1][2].data.shade_smooth()
    if "vest" in G:
        _arm = globals()["ARM"]
        globals()["ARM"] = re.compile(r"(upper_arm|forearm|hand|palm|f_|thumb)")      # the shoulder itself belongs to the vest
        out += shell("vest", ups, lambda p, w: min(high(p) + .05, 1.02 - high(p), .36 - w), .011, skin, "D9822B", .75)
        for i, h in enumerate((.18, .52)):
            out += shell("vest_band%d" % i, ups, lambda p, w: min(.05 - abs(high(p) - h), .34 - w), .018, skin, "D5D7D6", .35, press=0)
        globals()["ARM"] = _arm
    if "apron" in G or "apron_green" in G:
        out += apron(ups, low, hip, neck, "3C4733" if "apron_green" in G else "2E3032")
    L, R_ = palm["L"], palm["R"]
    d = (L - R_).normalized()
    down = Vector((0, 0, -1))
    if "rake" in G or "broom" in G:
        a, foot = R_ - d * .22, R_ + d * ((R_.z - sole - .03) / max(-d.z, .12))
        if (foot - R_).length > 1.9:
            foot = R_ + d * 1.9
        out.append(body("pole", *stick(a, foot, .014), "A98352", .7))
        f = Vector((d.x, d.y, 0)).normalized(); u = f.cross(Vector((0, 0, 1)))
        c = Vector((foot.x, foot.y, sole + .05))
        if "rake" in G:
            out.append(body("rake", *join(box(c, u * .19, f * .012, Vector((0, 0, .012))), *[stick(c + u * (-.18 + .04 * i), c + u * (-.18 + .04 * i) + Vector((0, 0, -.06)), .004, 6) for i in range(10)]), "50555A", .4, .8))
        else:
            out.append(body("broom", *box(c + Vector((0, 0, .02)), u * .17, f * .03, Vector((0, 0, .02))), "6B4A33", .7))
            out.append(body("bristle", *box(c + Vector((0, 0, -.025)), u * .17, f * .035, Vector((0, 0, .03))), "2E3032", .9))
    if "case" in G:
        c = R_ + Vector((0, 0, -.19))
        out.append(body("case", *join(box(c, (.045, 0, 0), (0, .17, 0), (0, 0, .12)), box(R_ + Vector((0, 0, -.045)), (.012, 0, 0), (0, .06, 0), (0, 0, .008))), "5C7A86", .45))
    if "clipboard" in G:
        c = (L + R_) / 2 + Vector((.03, -.02, -.005))
        n = Vector((0, .35, 1)).normalized(); u, v, _ = axes(n)
        if key in CAPTURED:                                 # the board lies on the open left hand
            F = board_frame(lambda b: BN[b][0], lambda b: BN[b][1])
            if F:
                c, n = F; u, v, _ = axes(n)
            else:
                log("FLAG", key, "the left hand does not lie open below the clipboard")
        out.append(body("clipboard", *box(c, u * .11, v * .155, n * .003), "6B4A33", .6)); out.append(body("paper", *box(c + n * .004, u * .1, v * .14, n * .0012), "F2F0EA", .8))
        h, e = (BN["f_index.03.R"][1] + BN["thumb.03.R"][1]) / 2, Vector((-.25, .55, .80)).normalized()
        out.append(body("pen", *stick(h + e * .10, h - e * .030, .0042, 10, .0012), "1E2A3A", .35))
    if "pipette" in G:
        t = R_ + Vector((0, 0, -.055))
        out.append(body("pipette", *join(stick(t + Vector((0, 0, .11)), t, .011), stick(t, t + Vector((.005, -.01, -.13)), .006, 8, .0015)), "5C7A86", .4))
        t = L
        out.append(body("tube", *stick(t + Vector((0, 0, .07)), t + Vector((0, 0, -.05)), .009), "A2B6B5", .15))
    if "bottle" in G:
        t = R_ + Vector((0, 0, .065))
        out.append(body("bottle", *join(stick(t + Vector((0, 0, .02)), t + Vector((0, 0, -.15)), .035, 14), stick(t + Vector((0, 0, .05)), t + Vector((0, 0, .02)), .016)), "DCE6E8", .15))
    if "sickle" in G:
        f = Vector((.35, -.9, 0)).normalized(); s_ = Vector((.9, .35, 0)).normalized(); t = R_
        out.append(body("handle", *stick(t - f * .07, t + f * .08, .014), "8A5F3A", .7))
        c = [t + f * (.08 + .16 * math.sin(a)) + s_ * (.16 - .16 * math.cos(a)) for a in np.linspace(0, 2.6, 14)]
        m = t + f * .08 + s_ * .16
        V = [q for p in c for q in (p, p + (m - p).normalized() * .025, p + Vector((0, 0, .002)))]
        out.append(body("blade", V, [(3 * i, 3 * i + 1, 3 * i + 4, 3 * i + 3) for i in range(13)] + [(3 * i + 1, 3 * i + 2, 3 * i + 5, 3 * i + 4) for i in range(13)] + [(3 * i + 2, 3 * i, 3 * i + 3, 3 * i + 5) for i in range(13)], "8E9396", .3, 1.0))
    if "shears" in G:
        m = (L + R_) / 2 + Vector((0, -.16, .17))
        out.append(body("shear_grips", *join(stick(L + (L - m).normalized() * .055, m, .012), stick(R_ + (R_ - m).normalized() * .055, m, .012)), "8B2D2D", .5))
        e = (m - (L + R_) / 2).normalized()
        out.append(body("shear_blade", *join(stick(m, m + e * .20 + Vector((.015, 0, 0)), .012, 6, .002), stick(m, m + e * .20 - Vector((.015, 0, 0)), .012, 6, .002)), "8E9396", .3, 1.0))
    if "book" in G:
        c = (L + R_) / 2 + Vector((0, -.05, -.035)); n = Vector((0, .3, 1)).normalized(); u, v, _ = axes(n)
        out.append(body("book", *box(c, u * .15, v * .105, n * .004), "2E3032", .7)); out.append(body("page", *box(c + n * .005, u * .145, v * .1, n * .0015), "F2F0EA", .85))
    if "tray" in G:
        c = L + Vector((-.02, -.04, .045))
        out.append(body("tray", *stick(c, c + Vector((0, 0, .012)), .17, 32, .175), "5A4636", .5))
        out.append(body("cups", *join(*[stick(c + Vector((x, y, .013)), c + Vector((x, y, .085)), .028, 18, .040) for x, y in ((-.07, .03), (.06, .05), (.01, -.08))]), "EDEBE6", .25))
    return out


def apron(ups, low, hip, neck, hexa):
    """a cloth that hangs over chest and thighs: the foremost point of the clothes, smoothed, 1 cm before them"""
    from mathutils.bvhtree import BVHTree
    T = []
    for o in ups + low:
        w = weights(o, ARM); o.data.update()
        F = [p.vertices[:] for p in o.data.polygons if w[list(p.vertices)].mean() < .3]
        if F:
            T.append(BVHTree.FromPolygons([v.co for v in o.data.vertices], F))
    chest = hip.z + (neck.z - hip.z) * .74
    Z = np.linspace(chest, hip.z - .38, 42)
    U = np.linspace(-1, 1, 23)
    Y = np.full((42, 23), np.nan)
    wide = np.where(Z > hip.z + .14, .125 + .10 * np.clip((chest - Z) / (chest - hip.z - .14), 0, 1) ** 2, .225)
    k = np.clip((Z - hip.z) / (neck.z - hip.z), 0, 1)
    mid = hip.x + (neck.x - hip.x) * k
    for i, z in enumerate(Z):
        for j, u in enumerate(U):
            h = [q[0].y for t in T for q in [t.ray_cast(Vector((mid[i] + u * wide[i], hip.y - 1.2, z)), Vector((0, 1, 0)), 1.6)] if q[0] is not None]
            if h:
                Y[i, j] = min(h)
        ok = ~np.isnan(Y[i])
        Y[i] = np.interp(U, U[ok], Y[i, ok]) if ok.any() else Y[i - 1] if i else hip.y - .15
    base = Y.copy()
    for _ in range(40):
        q = np.pad(Y, 1, mode="edge")
        Y = np.minimum((q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]) / 4, base)
    Y -= .011
    V = [Vector((mid[i] + U[j] * wide[i], Y[i, j] + b, Z[i])) for b in (0, .003) for i in range(42) for j in range(23)]
    F = [(i * 23 + j, i * 23 + j + 1, (i + 1) * 23 + j + 1, (i + 1) * 23 + j) for i in range(41) for j in range(22)]
    out = [body("apron", V, F + [tuple(q + 966 for q in f)[::-1] for f in F], hexa, .85)]
    out[0][2].data.shade_smooth()
    skin = None
    out += shell("apron_band", ups + low, lambda p, w: min(.017 - abs(p.z - hip.z - .13), .3 - w), .009, skin, hexa, .85, press=0)
    out += shell("apron_strap", ups, lambda p, w: min(p.z - chest + .04, .014 - abs(abs(p.x - neck.x) - .085), .7 - w), .009, skin, hexa, .85, press=0)
    return out


exec(compile(open(os.path.join(_D, "bergama_people_autopose_v1.py"), encoding="utf-8").read().split("\n# CAFE\n")[0], "bergama_people_autopose_v1.py", "exec"), globals())      # natural posing (Aras 31 Dec)
exec(compile(open(os.path.join(_D, "bergama_people_hands_v1.py"), encoding="utf-8").read(), "bergama_people_hands_v1.py", "exec"), globals())      # hands and clean edges (Aras 31 Dec)
exec(compile(open(os.path.join(_D, "bergama_people_captured_v1.py"), encoding="utf-8").read(), "bergama_people_captured_v1.py", "exec"), globals())      # recorded poses (Aras 31 Dec)

if MODE == "make":
    begin()
    bad = []
    for i, (k, row) in enumerate(CAST.items()):
        if i % PARTS != PART or ONLY and k not in ONLY:
            continue
        try:
            make(k, row)
        except Exception as x:
            bad.append(k)
            log("FLAG", k, repr(x)[:300])
            traceback.print_exc()
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.orphans_purge(do_recursive=True)
    log("END, not done:", bad)
else:
    rows = {k: json.load(open(os.path.join(WORK, k + ".json"), encoding="utf-8")) for k in CAST if os.path.isfile(os.path.join(WORK, k + ".json"))}
    for f, add in (("kit.json", {k: v["kit"] for k, v in rows.items()}), ("people_cast.json", None)):
        p = os.path.join(KIT, f)
        d = json.load(open(p, encoding="utf-8"))
        if not os.path.isfile(p + ".before_jobs"):
            json.dump(d, open(p + ".before_jobs", "w", encoding="utf-8"), indent=1)
        if add is not None:
            d.update(add)
        else:
            d = [c for c in d if c["key"] not in rows] + [v["cast"] for v in rows.values()]
        json.dump(d, open(p + ".new", "w", encoding="utf-8"), indent=1); os.replace(p + ".new", p)
    log("%d job people in the kit, missing: %s" % (len(rows), [k for k in CAST if k not in rows]))
    sheet(list(rows), {k: v["cast"] for k, v in rows.items()}, os.path.join(WORK, "people_jobs_sheet.png"))
    log("END")
