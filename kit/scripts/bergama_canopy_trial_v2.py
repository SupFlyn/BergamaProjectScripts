#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bergama canopy trial v2 (23 Dec 2026, after Aras 15:28 UTC: like the rules board, realistic parts; Aras: "Canopies are too thick revise the canopy drawings to more human scaled drawings").
One 7 x 3 module canopy (X, D, D rule, 3 m modules) drawn twice on flat ground in an EMPTY Archicad file: old part sizes
(AcBuild v2.20ct) at the left, new sizes (v2.20cv: rim 4.0, base plates) at the right, with 1.75 m high blocks as people. 4 pictures.
Run: py -3 bergama_canopy_trial_v2.py --port N      (N = your own Archicad 30 with a new empty file; stops if it is not empty)
Works when: the log ends with "refused 0" and 4 PNGs lie in Downloads\\Bergama\\output\\canopy_slim\\."""
import json, math, os, sys, urllib.request

PORT = int(sys.argv[sys.argv.index("--port") + 1])
OUT = os.path.join(("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama")), *(("Archicad", "05_canopies") if os.path.isdir(os.path.join(("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama")), "Archicad", "05_canopies", "canopy_slim")) else ("output",)), "canopy_slim")
M, NX, NY, REPEAT = 3.0, 7, 3, "XDD"
RISE = 0.5 * M * math.tan(math.radians(8.0)) * 0.995
#            trunk  branch frame w, h   skin  slat w, h    rim top  split
OLD = dict(trunk=0.60, br=0.30, fw=0.16, fh=0.60, t=0.15, sw=0.08, sh=0.30, rim=4.0, split=2.6)
NEW = dict(trunk=0.17, br=0.08, fw=0.10, fh=0.20, t=0.06, sw=0.05, sh=0.15, rim=4.0, split=2.6)
PLATE, PLATE_T = 0.35, 0.02     # base plate under the new columns
GAP = 6.0                       # m between the two canopies
TYPES = {"N": "slat", "W": "slat", "E": "glass", "S": "glass", "UR": "slat", "LL": "solid"}
REFUSED = [0]


def post(body):
    r = urllib.request.Request("http://127.0.0.1:%d" % PORT, json.dumps(body).encode("utf-8"), {"Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=600) as f:
        return json.loads(f.read().decode("utf-8"))


def t(name, params=None):
    p = {"addOnCommandId": {"commandNamespace": "TapirCommand", "commandName": name}}
    if params is not None:
        p["addOnCommandParameters"] = params
    r = post({"command": "API.ExecuteAddOnCommand", "parameters": p})
    if not r.get("succeeded"):
        raise RuntimeError("%s: %s" % (name, json.dumps(r.get("error"))[:300]))
    a = (r.get("result") or {}).get("addOnCommandResponse") or {}
    if isinstance(a, dict) and a.get("error"):
        raise RuntimeError("%s: %s" % (name, json.dumps(a["error"])[:300]))
    return a


def P(q):
    return {"x": round(q[0], 4), "y": round(q[1], 4)}


def beam(a, b, za, zb, w, h, mat):
    """top of the beam from za over a to zb over b (as AcBuild _beam)"""
    ln = math.hypot(b[0] - a[0], b[1] - a[1])
    d = dict(begCoordinate=P(a), endCoordinate=P(b), zCoordinate=round(za, 3), width=w, height=h, _mat=mat)
    sl = math.atan2(zb - za, ln)
    if abs(sl) > 1e-4:
        d["slantAngle"] = round(sl, 5)
    return d


def roof(T, Z, th, mat):
    """one roof plane over triangle T, underside heights Z (as AcBuild _facet_roof + _roof)"""
    (x1, y1), (x2, y2), (x3, y3) = T
    det = (x2 - x1) * (y3 - y1) - (x3 - x1) * (y2 - y1)
    a = ((Z[1] - Z[0]) * (y3 - y1) - (Z[2] - Z[0]) * (y2 - y1)) / det
    b = ((x2 - x1) * (Z[2] - Z[0]) - (x3 - x1) * (Z[1] - Z[0])) / det
    gl = math.hypot(a, b)
    gx, gy, ang = (a / gl, b / gl, math.atan(gl)) if gl > 1e-4 else (1.0, 0.0, 1e-3)
    d = (gy, -gx)
    k = min(range(3), key=lambda i: Z[i])
    p0, zp = (T[k], Z[k]) if gl > 1e-4 else ((sum(q[0] for q in T) / 3.0, sum(q[1] for q in T) / 3.0), sum(Z) / 3.0)
    ts = [(q[0] - p0[0]) * d[0] + (q[1] - p0[1]) * d[1] for q in T]
    e = lambda s: P((p0[0] + d[0] * s, p0[1] + d[1] * s))
    return dict(level=round(zp, 3), thickness=th, structureType="Basic", polygonCoordinates=[P(q) for q in T],
                pivotLine=dict(begCoordinate=e(min(ts)), endCoordinate=e(max(ts))), angle=round(ang, 5), _mat=mat)


def slats(T, Z, n, off):
    """slats square to n at every off + (k + 0.5) x 1.0 m inside triangle T: (a, b, za, zb)"""
    w = [q[0] * n[0] + q[1] * n[1] for q in T]
    s, out = off + math.floor(min(w) - off) + 0.5, []
    while s < max(w) - 1e-6:
        c = []
        for i in range(3):
            j = (i + 1) % 3
            if (w[i] - s) * (w[j] - s) < 0:
                f = (s - w[i]) / (w[j] - w[i])
                c.append(((T[i][0] + (T[j][0] - T[i][0]) * f, T[i][1] + (T[j][1] - T[i][1]) * f), Z[i] + (Z[j] - Z[i]) * f))
        if len(c) == 2 and math.hypot(c[0][0][0] - c[1][0][0], c[0][0][1] - c[1][0][1]) > 0.3:
            out.append((c[0][0], c[1][0], c[0][1], c[1][1]))
        s += 1.0
    return out


def canopy(x0, S):
    beams, roofs, cols, edges, plates = [], [], [], {}, []
    for i in range(NX):
        for j in range(NY):
            ax, bx, top, bot = x0 + i * M, x0 + (i + 1) * M, (NY - j) * M, (NY - j - 1) * M
            TL, TR, BR, BL, C = (ax, top), (bx, top), (bx, bot), (ax, bot), ((ax + bx) / 2.0, (top + bot) / 2.0)
            X = REPEAT[i % 3] == "X"
            tris = {"N": (TL, TR, C), "E": (TR, BR, C), "S": (BR, BL, C), "W": (BL, TL, C)} if X else {"UR": (TL, TR, BR), "LL": (TL, BR, BL)}
            zc = lambda q: S["rim"] + (RISE if X and q == C else 0.0)
            for k, T in tris.items():
                Zt = [zc(q) for q in T]
                for m in range(3):
                    a, b = T[m], T[(m + 1) % 3]
                    edges[tuple(sorted((a, b)))] = dict([(a, Zt[m] - S["t"]), (b, Zt[(m + 1) % 3] - S["t"])])
                if TYPES[k] == "slat":
                    n = (0.0, 1.0) if k in ("N", "UR") else (1.0, 0.0)
                    for a, b, za, zb in slats(T, Zt, n, 0.0 if n[1] else x0):
                        beams.append(beam(a, b, za, zb, S["sw"], S["sh"], "timber"))
                else:
                    roofs.append(roof(T, [z - S["t"] for z in Zt], S["t"], TYPES[k]))
            tree = []
            if X:
                tree = [(((C[0] + q[0]) / 2.0, (C[1] + q[1]) / 2.0), S["rim"] + RISE / 2.0) for q in (TL, TR, BR, BL)]
            elif not any(0 <= n < NX and REPEAT[n % 3] == "X" for n in (i - 1, i + 1)):
                mid = lambda a, b, f: (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
                tree = [(q, S["rim"]) for q in (mid(TL, TR, .5), mid(TR, BR, .5), mid(BR, BL, .5), mid(BL, TL, .5), mid(TL, BR, .25), mid(TL, BR, .75))]
            if tree:
                heads = [(q, z - S["t"] - S["fh"] / 2.0) for q, z in tree]
                split = min(S["split"], min(z for _q, z in heads) - S["br"] - 0.3)
                foot = PLATE_T if S is NEW else 0.0
                if foot:
                    h = PLATE / 2.0
                    plates.append(dict(level=foot, thickness=foot, structureType="Basic", referencePlaneLocation="Top", _mat="steel",
                                       polygonCoordinates=[P((C[0] + a * h, C[1] + b * h)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]))
                cols.append(dict(coordinates=dict(P(C), z=foot), height=round(split - foot, 3), circleBased=True, width=S["trunk"], depth=S["trunk"], _mat="steel"))
                for q, z in heads:
                    beams.append(beam(C, q, split + S["br"] / 2.0, z, S["br"], S["br"], "steel"))
    for (a, b), z in sorted(edges.items()):
        beams.append(beam(a, b, z[a], z[b], S["fw"], S["fh"], "steel"))
    for px, py in ((4.6, 1.2), (6.2, 5.0), (7.0, 4.4), (13.4, 7.6)):   # people as plain blocks, 1.75 m high
        cols.append(dict(coordinates=dict(P((x0 + px, py)), z=0.0), height=1.75, circleBased=False, width=0.45, depth=0.25))
    return beams, roofs, cols, plates


def mats():
    al = t("GetAttributesByType", {"attributeType": "BuildingMaterial"}).get("attributes") or []
    out = {}
    for k, ws in (("steel", ("steel",)), ("timber", ("timber", "wood")), ("glass", ("glass",)), ("solid", ("aluminium", "aluminum", "paint", "plaster"))):
        h = next((a for w in ws for a in al if w in a["name"].lower()), None)
        if h:
            out[k] = h["attributeId"]
            print("material %s = %s" % (k, h["name"]))
        else:
            print("FLAG no building material for %s: default used" % k)
    return out


def send(cmd, key, items, MT):
    n = 0
    for part in [items[i:i + 100] for i in range(0, len(items), 100)]:
        d = []
        for it in part:
            q = dict((k, v) for k, v in it.items() if k[0] != "_")
            if MT.get(it.get("_mat")):
                q["buildingMaterialId"] = MT[it["_mat"]]
            d.append(q)
        els = t(cmd, {key: d}).get("elements") or []
        for e in els:
            if isinstance(e, dict) and e.get("error"):
                if not REFUSED[0]:
                    print("FLAG first refusal %s: %s" % (cmd, json.dumps(e["error"])[:200]))
                REFUSED[0] += 1
            else:
                n += 1
    print("%s: %d of %d" % (cmd, n, len(items)))


def shot(name, cam, aim, cone):
    dx, dy, dz = aim[0] - cam[0], aim[1] - cam[1], aim[2] - cam[2]
    t("Set3DProjectionSettings", {"perspective": {
        "cameraPosition": dict(zip("xyz", cam)), "targetPosition": dict(zip("xyz", aim)), "distance": math.hypot(dx, dy),
        "azimuth": math.degrees(math.atan2(dy, dx)), "viewCone": cone, "rollAngle": 0.0, "isTwoPointPersp": True}})
    t("RebuildView")
    f = os.path.join(OUT, "canopy_trial_%s.png" % name)
    t("SaveCurrentWindowAsImage", {"imageFilePath": f})
    print("picture", f)


def main():
    for ty in ("Wall", "Beam", "Column", "Roof", "Slab"):
        if t("GetElementsByType", {"elementType": ty}).get("elements"):
            raise SystemExit("STOP: this file already holds %ss; open a new empty file" % ty)
    os.makedirs(OUT, exist_ok=True)
    MT, w = mats(), NX * M
    B, R, C, L = [], [], [], []
    for x0, S in ((0.0, OLD), (w + GAP, NEW)):
        b, r, c, l = canopy(x0, S)
        B, R, C, L = B + b, R + r, C + c, L + l
    g = [P(q) for q in ((-6, -8), (2 * w + GAP + 6, -8), (2 * w + GAP + 6, NY * M + 6), (-6, NY * M + 6))]
    send("CreateSlabs", "slabsData", [dict(level=0.0, thickness=0.2, polygonCoordinates=g, structureType="Basic", referencePlaneLocation="Top")] + L, MT)
    send("CreateColumns", "columnsData", C, MT)
    send("CreateBeams", "beamsData", B, MT)
    send("CreateRoofs", "roofsData", R, MT)
    print("refused %d" % REFUSED[0])
    t("ShowElementsIn3D", {})
    try:
        t("Set3DWindowSettings", {"hSize": 2400, "vSize": 1350})
    except Exception as ex:
        print("3D window size not set: %s" % ex)
    mid, x1 = w + GAP / 2.0, w + GAP
    shot("side_by_side", (mid, -26.0, 1.6), (mid, 4.5, 1.8), 85.0)
    shot("before_eye", (-3.0, -7.0, 1.6), (9.0, 5.0, 2.2), 65.0)
    shot("after_eye", (x1 - 3.0, -7.0, 1.6), (x1 + 9.0, 5.0, 2.2), 65.0)
    shot("after_board_view", (x1 - 7.0, -10.0, 9.0), (x1 + 9.0, 4.5, 2.6), 55.0)   # raised, as the picture on the rules board
    print("done: refused %d" % REFUSED[0])


if __name__ == "__main__":
    main()
