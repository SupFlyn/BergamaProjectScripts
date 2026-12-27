# -*- coding: utf-8 -*-
"""Bergama Kizil Avlu (Red Hall): detailed ground plan in its own Archicad file, Archicad 30 + Tapir 3, v1.1 (24 Dec 2026).
v1.1 (first run on the laptop): text anchor MiddleBottom; no area text on the fills.

Aras 24 Dec 10:19 UTC: "find a detailed plan of some sort ... draw it in a separate ArchiCAD file and like push it out
on us with a PDF so we can implement it into our master plan."

SOURCE of every shape: general plan in A. Hoffmann 2003, Anadolu/Anatolia 25, Resim 2 (after W. Radt 1999, Resim 144),
read off the figure in pixels (figure 1708 x 1060 px). Nothing is drawn that the figure does not show.
  recorded       black in the figure   -> solid black
  reconstructed  outline in the figure -> white with a thin grey line
  assumed        dotted in the figure, and the river tunnels under the court (dashed there) -> dashed grey line
The figure has no legend: "black = recorded, outline = reconstructed" is the usual reading, not a printed statement.
SCALE: the figure's own 0-100 m bar, 582 px = 100 m. Check: precinct length 1548 px = 266 m (published: 266 m).
PLACE: middle of the two surveyed towers, hall axis on bearing 109.8 deg (square to the line between the towers).
Each tower then lies 0.8 m from its survey centre (the figure has them 67.2 m apart, the survey 65.6 m).
Reading error of a wall edge: about +-0.3 m. The scan's lines fall 0.0045 px per px; that tilt is taken out.

Archicad = survey - (30300, 31800), as in the site files.
Run (file open in Archicad):   py -3 bergama_kizil_avlu_plan_v1_1.py --port N          draws, makes both layouts, publishes
Outputs: Downloads/Bergama/output/kizil_avlu_plan/
"""
import json, math, os, sys, urllib.request

ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
OUT = os.path.join(ROOT, *(("Archicad", "06_heritage") if os.path.isdir(os.path.join(ROOT, "Archicad", "06_heritage", "kizil_avlu_plan")) else ("output",)), "kizil_avlu_plan")
PROJECT = "Bergama_Kizil_Avlu_plan"                  # the open file's name must hold this
ORIGIN = (30300.0, 31800.0)
TN, TS = (30244.06, 31993.77), (30221.87, 31932.01)  # tower centres, site survey
S = 100.0 / 582.0                                    # m per px, scale bar
AXIS = math.radians(109.8)
XT, YM, TILT = 1578.0, 626.6, 0.0045                 # px: tower centres' x, middle between the towers, tilt of the scan
MP = (29777.8778, 0.294267, -0.34952, 32932.2147)    # masterplan svg -> survey: x = c + a X + b Y, y = f + b X - a Y
PT = 25.4 / 72.0                                     # 1 svg unit = 1 pt on paper
PEN_CUT, PEN_LINE, PEN_FLOOR, PEN_WHITE = 27, 81, 18, 19
PENS = [(27, "171614", 0.25), (81, "7B7C79", 0.10), (18, "F0F0F0", 0.10), (19, "FFFFFF", 0.10)]   # element_pens v7
PEN_SET = "Bergama elements v7 Kizil Avlu"
FLOOR, SOLID, RECON, LINE, DASH = "KA floor", "KA recorded", "KA reconstructed", "KA edges and basins", "KA assumed and river tunnels"
E = []                                               # (layer, kind, ring or line in straightened px)


# ---------------- geometry, px of the figure ----------------
def st(x, y):
    """raw figure px -> straightened px"""
    return (x, y - TILT * (x - XT))


def model(p):
    """straightened px -> Archicad m"""
    u, v = (p[0] - XT) * S, (p[1] - YM) * S
    mx, my = (TN[0] + TS[0]) / 2.0, (TN[1] + TS[1]) / 2.0
    sx, cx, sy, cy = math.sin(AXIS), math.cos(AXIS), math.sin(AXIS + math.pi / 2), math.cos(AXIS + math.pi / 2)
    return (mx + u * sx + v * sy - ORIGIN[0], my + u * cx + v * cy - ORIGIN[1])


def box(x0, y0, x1, y1, layer):
    E.append((layer, "fill", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]))


def line(pts, layer=LINE):
    E.append((layer, "line", pts))


def dash(a, b, on=2.0 / S, off=1.2 / S):
    d = math.dist(a, b)
    t = 0.0
    while t < d:
        e = min(d, t + on)
        line([(a[0] + (b[0] - a[0]) * q / d, a[1] + (b[1] - a[1]) * q / d) for q in (t, e)], DASH)
        t = e + off


def arc(cx, cy, r, a0, a1, n=24):
    """angles in degrees, 0 = +x (hall axis, east), 90 = +y (south in the figure)"""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def col(x, y, r, layer):
    E.append((layer, "fill", arc(x, y, r, 0, 337.5, 15)))


def raw_cols(xs, ys, r, layer):
    for x in xs:
        for y in ys:
            q = st(x, y)
            col(q[0], q[1], r, layer)


def hall():
    n = 626.0                                        # axis of the hall
    h = [(1594, 0), (1594, 47), (1620, 47)] + arc(1620, 52, 5, -90, 90, 8)[1:-1] + [(1620, 57), (1600, 57), (1600, 51), (1594, 51), (1594, 53)]
    for a, b in ((1585, 1569), (1559, 1545), (1535, 1519)):            # bays between the pilasters
        h += [(a, 53), (a, 57), (b, 57), (b, 53)]
    h += [(1507, 53), (1507, 58.2)]
    for a, b in ((1503, 1488), (1471, 1453.5), (1437, 1421), (1405, 1388), (1371, 1354.5)):   # niches of the long walls
        h += [(a, 58.2), (a, 67.5), (b, 67.5), (b, 58.2)]
    h += [(1348, 58.2), (1348, 54), (1338, 54), (1338, 37), (1348, 37), (1348, 21), (1338, 21), (1338, 13), (1327, 13), (1327, 22),
          (1328, 22), (1328, 44), (1323, 44), (1323, 51), (1316, 51), (1316, 72.4), (1659, 72.4)]
    h += [(x, y) for x, y in arc(1658.5, 0, 48.5, 90, 180, 18)]          # recess in the outer east face
    up = [(x, n - y) for x, y in h]
    dn = [(x, n + y) for x, y in h]
    E.append((SOLID, "fill", up + dn[::-1][1:-1]))
    box(1348, n - 58.2, 1594, n + 58.2, FLOOR)
    for s in (-1, 1):
        for a, b in ((1503, 1488), (1471, 1453.5), (1437, 1421), (1405, 1388), (1371, 1354.5)):
            line([(b, n + s * 58.2), (a, n + s * 58.2)])
        line([(1348, n + s * 37), (1348, n + s * 54)])
        for x in (1513, 1541, 1563.5, 1589):                             # inner columns of the east part
            col(x, n + s * 42.5, 4.0, SOLID)
        dash((1509, n + s * 39), (1594, n + s * 39))
        line([(1513, n + s * 27.7), (1594, n + s * 27.7)])               # podium edge
    line([(1513, n - 27.7), (1513, n + 27.7)])
    line([(1507.5, n - 27.7), (1507.5, n + 27.7)])
    rect = lambda x0, x1, y0, y1: line([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)])
    rect(1454, 1487.5, n - 31.5, n + 31.5)                               # floor basin with three pits
    for y in (-18.5, 0.0, 18.5):
        rect(1463, 1479.5, n + y - 4.3, n + y + 4.3)
    rect(1498, 1507.5, n - 31.5, n + 31.5)
    rect(1556.5, 1584, n - 13, n + 13)                                   # statue base
    for s in (-1, 1):                                                    # wall stubs and piers north and south of the west front
        a, b = sorted((n + s * 72.4, n + s * 90.0))
        box(1316, a, 1325, b, SOLID)
        a, b = sorted((n + s * 102.5, n + s * 115.5))
        box(1315, a, 1325, b, SOLID)
        a, b = sorted((n + s * 275.0, n + s * 287.0))
        box(1315, a, 1325, b, RECON)


def court(s):
    """s = -1 north court, +1 south court"""
    n = 626.0
    y0, y1 = n + s * 114.7, n + s * 276.0
    line([(1328, y0), (1495.5, y0), (1495.5, y1), (1328, y1), (1328, y0)])                    # inner edge of the porticoes
    xs = (1348.5, 1374.5, 1400.5, 1425.5, 1450.5, 1475.0)
    for x in xs:
        col(x, n + s * 109.2, 3.9, SOLID)                                                    # row by the hall: black in both courts
        col(x, n + s * 282.5, 3.9, RECON)
    if s < 0:
        east = [(346, 1), (372, 1), (398, 1), (423, 1), (446, 1), (470, 1), (495, 1), (518, 1)]
        west = [(381, 0), (411.5, 0), (446, 0), (477, 0)]
    else:
        east = [(736, 1), (761, 1), (785, 1), (811, 0), (835, 0), (859, 0), (883, 0), (909.5, 0)]
        west = [(773, 1), (806, 1), (838, 1), (868, 0)]
    for y, k in east:
        raw_cols([1501.5], [y], 3.9, SOLID if k else RECON)
    for y, k in west:
        raw_cols([1319.8], [y], 4.6, SOLID if k else RECON)
    for y in (384.5, 478.5) if s < 0 else (774.5, 869.0):                                     # long and round basins
        c = 2.5
        x0, x1, a, b = 1376.5, 1447.0, st(1412, y)[1] - 6.7, st(1412, y)[1] + 6.7
        line([(x0 + c, a), (x1 - c, a), (x1, a + c), (x1, b - c), (x1 - c, b), (x0 + c, b), (x0, b - c), (x0, a + c), (x0 + c, a)])
        for x in (1365.5, 1458.5):
            line(arc(x, (a + b) / 2, 4.6, 0, 360, 20))


def ring(cx, cy, r0, r1, a0, a1, layer):
    """part of a tower wall; its west side ends flush with the west wall of the rooms, as in the figure"""
    E.append((layer, "fill", [(max(x, cx - 40.5), y) for x, y in arc(cx, cy, r1, a0, a1, 30)] + arc(cx, cy, r0, a1, a0, 30)))


def towers():
    box(1545, 309.8, 1629.5, 546, FLOOR)
    box(1544, 698, 1628.5, 938.5, FLOOR)
    # north tower: ring open to the west door and to the east recess
    cy, dw, de = 431.0, 9.5, 10.5
    a = lambda d, r: math.degrees(math.asin(d / r))
    ring(1578, cy, 35, 46, a(de, 35), 180 - a(dw, 35), SOLID)
    ring(1578, cy, 35, 46, 180 + a(dw, 35), 360 - a(de, 35), SOLID)
    for x0, x1, y0, y1 in ((1538, 1545, 309.8, cy - dw), (1538, 1545, cy + dw, 553.6),       # west wall of the rooms
                           (1629.5, 1637, 302.5, 553.6), (1497, 1637, 302.5, 309.8),          # east wall, north wall
                           (1608, 1629.5, cy - 22, cy - de), (1608, 1629.5, cy + de, cy + 23.5),
                           (1545, 1629.5, 486.2, 494.2), (1545, 1565.5, 494.2, 500.5), (1610, 1629.5, 494.2, 500.5)):
        box(x0, y0, x1, y1, SOLID)
    line([(1545, 546.8), (1562, 546.8), (1562, 553.6)])
    line([(1629.5, 546.8), (1609, 546.8), (1609, 553.6)])
    # south tower: two gaps in the north-west and south-west of the ring are reconstructed
    cy, dw, de = 822.2, 11.5, 12.0
    e, w = a(de, 35), a(dw, 35)
    for a0, a1, k in ((e, 108, SOLID), (108, 131, RECON), (131, 180 - w, SOLID), (180 + w, 229, SOLID), (229, 252, RECON), (252, 360 - e, SOLID)):
        ring(1577.5, cy, 35, 46, a0, a1, k)
    for x0, x1, y0, y1 in ((1537, 1544, 698.4, 740), (1537, 1544, 753, cy - dw), (1537, 1544, cy + dw, 938.5),
                           (1628.5, 1635.5, 698.4, 946), (1608, 1628.5, cy - 25.5, cy - de), (1608, 1628.5, cy + de, cy + 27),
                           (1552, 1628.5, 763, 770), (1552, 1565, 756.5, 763), (1544, 1548, 756.5, 770),
                           (1544, 1603, 872.5, 880), (1610, 1628.5, 872.5, 880), (1321, 1635.5, 938.5, 946),
                           (1434, 1454.5, 946, 999), (1483.5, 1504, 946, 999)):
        box(x0, y0, x1, y1, SOLID)


def precinct():
    N0, N1, S0, S1 = 309.8, 317.3, 931.3, 939.3
    # north wall; the piece at the court steps north
    box(97, N0, 150, N1, SOLID)
    box(150, N0, 291, N1, RECON)
    box(291, N0, 330, N1, SOLID)
    box(330, N0, 1316, N1, RECON)
    E.append((RECON, "fill", [(1316, 301.5), (1497, 302.5), (1497, 309.0), (1324, 308.5), (1324, 321.5), (1316, 321.5)]))
    # south wall with its niches
    box(97, S0, 411, S1, RECON)
    box(489, S0, 609, S1, RECON)
    box(609, S0, 676, S1, SOLID)
    box(750, S0, 950, S1, SOLID)
    box(1012, S0, 1326, S1, SOLID)
    box(1316, 925, 1326, S0, SOLID)
    line([(418, S0), (418, 979.5), (487, 979.5)])
    line([(411, S0), (411, 986.5), (487, 986.5), (487, S1)])
    dash((411, 897), (411, S0))
    dash((418, 897), (418, S0))
    E.append((SOLID, "fill", arc(713, S1 - 3, 45, 0, 180) + arc(713, S1 - 3, 37, 180, 0)))
    E.append((SOLID, "fill", [(942.5, S1), (950, S1), (950, 978), (1012, 978), (1012, S1), (1019.5, S1), (1019.5, 986), (942.5, 986)]))
    raw_cols((439, 460, 699, 726, 968, 991), (930.5,), 4.0, RECON)
    for x0, x1, y in ((406, 484, 255), (938, 1013, 255)):                                    # dotted niches of the north wall
        a, b = st(x0, y)[1], N0
        dash((x0, b), (x0, a))
        dash((x0, a), (x1, a))
        dash((x1, a), (x1, b))
    q = arc(710, N0, 44, 180, 360, 24)
    for i in range(0, 24, 2):
        line([q[i], q[i + 1]], DASH)
    # west wall and gate
    y = lambda v: st(93, v)[1]
    for a, b, x0, k in ((N0 - 6.7, 334, 88, 1), (350, 380, 86.5, 1), (380, 560, 90, 1), (560, 574, 86.5, 1), (574, 590, 86.5, 0), (590, 608, 90, 0),
                        (623, 637, 90, 0), (637, 675, 86.5, 0), (675, 857, 90.5, 0), (857, 888, 88, 0), (905, S1 - 6.7, 88, 0)):
        box(x0, y(a), 97, y(b), SOLID if k else RECON)
    for v, k in [(v, SOLID) for v in (405, 437, 469, 501, 533)] + [(v, RECON) for v in (699, 730, 765, 797, 830)]:
        E.append((k, "fill", arc(90, y(v), 5, 90, 270, 10)))                                  # half columns
    raw_cols((64.5,), (304, 325, 348, 372, 579, 604, 628, 650, 861, 885, 909, 930), 3.6, RECON)
    # inner edge of the court porticoes: only the pieces the figure shows
    for pts in (((168, 383), (195, 383)), ((168, 383), (168, 563)), ((202, 560), (202, 678)), ((169, 676), (169, 861)), ((169, 861), (238, 861)),
                ((318, 381), (1231, 386)), ((490, 859), (1231, 861)), ((1231, 386), (1231, 565), (1199.5, 565), (1199.5, 679), (1231, 679), (1231, 861))):
        line([st(*p) for p in pts])
    # great portico in front of the hall
    raw_cols((1238,), (347, 381, 411, 445, 475, 901), 4.6, RECON)
    raw_cols((1238,), (508, 539, 571, 674, 706, 739, 773, 806, 839, 866), 4.6, SOLID)
    raw_cols((1205,), (571, 606, 642, 673), 4.6, SOLID)


def tunnels():
    for a, b in (((330, 313), (1095, 930)), ((440, 305), (1210, 928)), ((565, 313), (1320, 922))):
        dash(st(*a), st(*b), 3.0 / S, 2.0 / S)
    for pts in (((334, 300), (420, 194), (548, 300)), ((372, 251), (432, 300)), ((1105, 941), (1170, 992), (1209, 942)), ((1227, 941), (1279, 985), (1310, 942))):
        line([st(*p) for p in pts])


def build():
    del E[:]
    for f in (tunnels, precinct, lambda: court(-1), lambda: court(1), towers, hall):
        f()
    # floors first, black last
    out = [e for e in E if e[0] == FLOOR] + [e for e in E if e[1] == "line"] + [e for e in E if e[0] == RECON and e[1] == "fill"] + \
          [e for e in E if e[0] == SOLID]
    assert len(out) == len(E)
    return [(l, k, [model(p) for p in r]) for l, k, r in out]


# ---------------- Archicad ----------------
def post(body, timeout):
    rq = urllib.request.Request(URL, json.dumps(body).encode("utf-8"), {"Content-Type": "application/json"})
    r = json.loads(urllib.request.urlopen(rq, timeout=timeout).read().decode("utf-8"))
    if not r.get("succeeded"):
        raise RuntimeError(json.dumps(r.get("error"))[:400])
    return r.get("result") or {}


def t(cmd, params=None, timeout=900):
    p = {"addOnCommandId": {"commandNamespace": "TapirCommand", "commandName": cmd}}
    if params is not None:
        p["addOnCommandParameters"] = params
    r = post({"command": "API.ExecuteAddOnCommand", "parameters": p}, timeout).get("addOnCommandResponse") or {}
    if isinstance(r, dict) and r.get("error"):
        raise RuntimeError("%s: %s" % (cmd, json.dumps(r["error"])[:400]))
    return r


def tree(kind, name=None):
    out = []

    def walk(n):
        n = n.get("navigatorItem", n)
        out.append(n)
        for c in n.get("children") or []:
            walk(c)
    i = {"type": kind}
    if name:
        i["name"] = name
    walk(post({"command": "API.GetNavigatorItemTree", "parameters": {"navigatorTreeId": i}}, 120)["navigatorTree"]["rootItem"])
    return out


def made(r, n, what):
    ok = [e["elementId"] for e in r.get("elements") or [] if isinstance(e, dict) and e.get("elementId")]
    bad = [e for e in r.get("elements") or [] if not (isinstance(e, dict) and e.get("elementId"))]
    print("%s: %d of %d%s" % (what, len(ok), n, "" if len(ok) == n else "  FLAG " + json.dumps(bad[:1])[:300]))
    return ok


def to_page(p):
    """Archicad m -> svg units of the masterplan (X right, Y down)"""
    x, y = p[0] + ORIGIN[0] - MP[0], p[1] + ORIGIN[1] - MP[3]
    k = MP[1] ** 2 + MP[2] ** 2
    return ((MP[1] * x + MP[2] * y) / k, (MP[2] * x - MP[1] * y) / k)


def main():
    global URL
    if "--port" not in sys.argv:
        sys.exit("give --port N")
    URL = "http://127.0.0.1:%d" % int(sys.argv[sys.argv.index("--port") + 1])
    nm = str(t("GetProjectInfo").get("projectName") or "")
    if PROJECT.lower() not in nm.lower():
        sys.exit("STOP: '%s' is open there, not %s" % (nm, PROJECT))
    os.makedirs(OUT, exist_ok=True)
    try:
        t("SetDialogAutoClose", {"enabled": True})
    except Exception as ex:
        print("dialog auto close:", ex)
    els = build()
    rgb = lambda h: dict(zip(("red", "green", "blue"), (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))))
    t("CreatePenTables", {"overwriteExisting": True, "penTableDataArray": [dict(name=PEN_SET, isActiveForModel=True, isActiveForLayout=True,
                          pens=[dict(index=i, color=rgb(h), width=w) for i, h, w in PENS])]})
    t("CreateLayers", {"overwriteExisting": False, "layerDataArray": [dict(name=n, isHidden=False, isLocked=False) for n in (FLOOR, SOLID, RECON, LINE, DASH)]})
    lay = {a["name"]: a["index"] for a in t("GetAttributesByType", {"attributeType": "Layer"})["attributes"]}
    fills = {a["name"]: a["attributeId"] for a in t("GetAttributesByType", {"attributeType": "Fill"})["attributes"]}
    solid = next((fills[n] for n in ("Foreground", "Solid Fill", "Solid", "100 %", "100%") if n in fills), None)
    if not solid:
        sys.exit("STOP: no solid fill among %s" % sorted(fills)[:40])
    # floor plan of story 0; a second run first removes what this script drew before
    story = next(n for n in tree("ProjectMap") if n.get("type") == "StoryItem" and str(n.get("prefix", "")).strip(". ") in ("0", ""))
    t("ChangeWindow", {"navigatorItemId": story["navigatorItemId"]})
    mine = {lay[n] for n in (FLOOR, SOLID, RECON, LINE, DASH)}
    old = []
    for ty in ("Hatch", "PolyLine"):
        ids = t("GetElementsByType", {"elementType": ty}).get("elements") or []
        det = t("GetDetailsOfElements", {"elements": ids}).get("detailsOfElements") or [] if ids else []
        old += [i for i, d in zip(ids, det) if d.get("layerIndex") in mine]
    if old:
        t("DeleteElements", {"elements": old})
        print("removed from the last run: %d" % len(old))
    pen = {FLOOR: (0, PEN_FLOOR), RECON: (PEN_LINE, PEN_WHITE), SOLID: (PEN_CUT, PEN_CUT)}
    xy = lambda r: [dict(x=round(a, 4), y=round(b, 4)) for a, b in r]
    for grp in (FLOOR, None, RECON, SOLID):
        if grp is None:
            d = [dict(floorInd=0, layerIndex=lay[l], coordinates=xy(r), linePenIndex=PEN_LINE) for l, k, r in els if k == "line"]
            made(t("CreatePolylines", {"polylinesData": d}), len(d), "lines")
        else:
            d = [dict(floorInd=0, layerIndex=lay[l], coordinates=xy(r), contourPenIndex=pen[l][0], fillPenIndex=pen[l][1],
                      fillBackgroundPenIndex=pen[l][1], fillId=solid, showArea=False) for l, k, r in els if l == grp and k == "fill"]
            made(t("CreateHatches", {"hatchesData": d}), len(d), grp)
    # views, layouts
    unit = math.hypot(MP[1], MP[2])                  # m per svg unit
    mp_scale = unit * 1000.0 / PT                    # masterplan scale when 1 svg unit = 1 pt
    ang = math.atan2(-MP[2], MP[1])
    pg = [to_page(p) for _l, _k, r in els for p in r]
    X0, X1, Y0, Y1 = min(p[0] for p in pg), max(p[0] for p in pg), min(p[1] for p in pg), max(p[1] for p in pg)
    X0, Y1 = math.floor(X0 / 10.0) * 10 - 10, math.ceil(Y1 / 10.0) * 10 + 10             # page corner on round svg units
    W, H = math.ceil(X1 / 10.0) * 10 + 10 - X0, Y1 - (math.floor(Y0 / 10.0) * 10 - 10)
    o = to_page((0.0, 0.0))
    k5 = unit * 1000.0 / 500.0                       # mm on paper per svg unit at 1:500
    A1 = (841.0, 594.0)
    jobs = [("KA-01 Kizil Avlu plan 1-500", 500, A1, 1.0, ((o[0] - X0 - W / 2.0) * k5 + A1[0] / 2, (Y1 - H / 2.0 - o[1]) * k5 + A1[1] / 2)),
            ("KA-02 Kizil Avlu masterplan insert", int(round(mp_scale)), (W * PT, H * PT), round(mp_scale) / mp_scale, ((o[0] - X0) * PT, (Y1 - o[1]) * PT))]
    have = {n.get("name"): n["navigatorItemId"] for n in tree("ViewMap")}
    fold = have.get("Kizil Avlu") or t("CreateViewMapFolder", {"folderName": "Kizil Avlu"})["navigatorItemId"]
    for name, scale, size, ratio, pos in jobs:
        if name not in have:
            r = t("CreateViewsInViewMap", {"viewsData": [dict(navigatorItemId=story["navigatorItemId"], parentNavigatorItemId=fold, name=name)]})
            have[name] = r["navigatorItems"][0]["navigatorItemId"]
        r = t("SetViewSettings", {"navigatorItemIdsWithViewSettings": [dict(navigatorItemId=have[name], viewSettings=dict(penSetName=PEN_SET, drawingScale=scale))]})
        print("view %s: %s" % (name, json.dumps(r)[:160]))
        db = next((d["databaseId"] for d in t("GetDatabases", {"types": ["Layout"]})["databases"] if d.get("name") == name), None)
        if db:
            t("ChangeWindow", {"databaseId": db})
            ids = [i for ty in ("Drawing", "PolyLine", "Text") for i in t("GetElementsByType", {"elementType": ty, "databases": [{"databaseId": db}]}).get("elements") or []]
            if ids:
                t("DeleteElements", {"elements": ids})
        else:
            r = t("CreateLayout", {"layoutsData": [dict(layoutName=name, masterLayoutName="Kizil Avlu blank %d" % scale, paperWidth=size[0], paperHeight=size[1], position="last",
                                   layoutParameters=dict(leftMargin=0, rightMargin=0, topMargin=0, bottomMargin=0, doNotIncludeInNumbering=True))]})
            db = (r.get("databases") or r.get("layouts"))[0]["databaseId"]
            t("ChangeWindow", {"databaseId": db})
        r = t("CreateDrawings", {"drawingsData": [dict(navigatorItemId=have[name], layoutDatabaseId=db, name=name, scale=ratio, angle=ang,
                                 position=dict(x=pos[0] / 1000.0, y=pos[1] / 1000.0),
                                 clipPolygon=[dict(x=a * size[0] / 1000.0, y=b * size[1] / 1000.0) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))])]})
        dr = made(r, 1, "drawing on %s" % name)
        pti = next(a["index"] for a in t("GetAttributesByType", {"attributeType": "PenTable"})["attributes"] if a["name"] == PEN_SET)
        t("SetDetailsOfElements", {"elementsWithDetails": [dict(elementId=i, details=dict(typeSpecificDetails=dict(
            penTableUsageMode="OwnPenTable", penTableIndex=pti, titleLibraryPartIndex=0))) for i in dr]})
        if scale == 500:                             # scale bar 0-10-20-50 m and north arrow
            m = lambda x, y: dict(x=x / 1000.0, y=y / 1000.0)
            bx, by = 30.0, 25.0
            L = [[m(bx, by), m(bx + 100, by)]] + [[m(bx + q * 2, by), m(bx + q * 2, by + 2)] for q in (0, 10, 20, 50)]
            nx, ny, r_ = bx + 125, by + 6, 10.0
            d = (-math.sin(ang), math.cos(ang))      # survey north on the sheet
            tip, tail, e = (nx + d[0] * r_, ny + d[1] * r_), (nx - d[0] * r_, ny - d[1] * r_), (d[1], -d[0])
            L += [[m(*tail), m(*tip)], [m(tip[0] - d[0] * 5 + e[0] * 2, tip[1] - d[1] * 5 + e[1] * 2), m(*tip), m(tip[0] - d[0] * 5 - e[0] * 2, tip[1] - d[1] * 5 - e[1] * 2)]]
            made(t("CreatePolylines", {"polylinesData": [dict(coordinates=c, linePenIndex=PEN_CUT) for c in L]}), len(L), "scale bar and north arrow")
            T = [(bx + q * 2, by + 3, "%d%s" % (q, " m" if q == 50 else "")) for q in (0, 10, 20, 50)] + [(tip[0] + d[0] * 3, tip[1] + d[1] * 3, "N")]
            made(t("CreateTexts", {"databaseId": db, "textsData": [dict(coordinate=dict(x=x / 1000.0, y=y / 1000.0, z=0), text=s, height=3.0, pen=PEN_CUT,
                                   style=dict(anchor="MiddleBottom")) for x, y, s in T]}), len(T), "scale bar texts")
        t("UpdateDrawings", {"elements": [dict(elementId=i) for i in dr]})
        t("SaveCurrentWindowAsImage", {"imageFilePath": os.path.join(OUT, name + ".png"), "entireDrawing": True})
    t("SaveProject")
    sets = [s["name"] for s in t("GetPublisherSets")["publisherSets"]]
    ps = next((s for s in sets if "layout" in s.lower()), sets[0])
    names = [j[0] for j in jobs]
    sel = [dict(navigatorItemId=n["navigatorItemId"]) for n in tree("PublisherSets", ps) if n.get("name") in names]
    print("publisher set '%s': %d of 2 layouts in it" % (ps, len(sel)))
    if sel:
        r = t("PublishPublisherSet", {"publisherSetName": ps, "outputPath": OUT, "selectedNavigatorItemIds": sel}, 1800)
        print("published:", json.dumps(r.get("writtenFiles"))[:400])
    rd = "masterplan insert: scale 1:%.1f, page %.2f x %.2f mm. Place it at 100 %% with its top left corner at svg X %.0f, Y %.0f (page = %.0f x %.0f svg units)." % (
        mp_scale, W * PT, H * PT, X0, Y1 - H, W, H)
    open(os.path.join(OUT, "PLACE_IN_MASTERPLAN.txt"), "w", encoding="utf-8").write(rd + "\n")
    print(rd)


if __name__ == "__main__":
    main()
