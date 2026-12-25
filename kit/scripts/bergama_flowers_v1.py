# -*- coding: utf-8 -*-
"""
bergama_flowers_v1.py - flower groups on the lawns of the Bergama site file (Archicad through Tapir)

Run:   py -3 bergama_flowers_v1.py PORT --expect PROJECTNAME [--places flowers_places.json] [--dry]
Reads: flowers_places.json beside this script: [{"kind", "x", "y", "z", "angle", "scale"}, ...] in model metres, z absolute
Makes: five light library parts (BGA/BGA Flowers *.gsm), their surfaces, one object per place on layer "BGA Greenery".
A second run deletes the flowers of the first run (ids "BGA-flowers-*") before it places new ones. Does not save the file.
It worked when the last line says "placed N of N".

Kinds and where they come from
  lavender     Lavandula stoechas, 0.30-0.80 m, project plant list (Cretan Flora; RHS)
  rosemary     Salvia rosmarinus, 0.50-1.00 m, project plant list (Cretan Flora; RHS)
  loosestrife  Lythrum salicaria, 0.30-2.40 m, wet bank only, project plant list (Munger 2002, USDA FEIS)
  rockrose     Cistus creticus, grows in Bergama: Eriz et al. 2022, Herbarium Turcicum 1, p. 30; height 0.70 m ASSUMED
  daisy        Anthemis cretica, grows in Bergama: Eriz et al. 2022, Herbarium Turcicum 1, p. 29; height 0.30 m ASSUMED
"""
import json, math, os, random, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
LAYER = "BGA Greenery"
SURF = {"leaf": ("BGA flower leaves green", "6E8450"), "grey": ("BGA flower leaves grey green", "7F8C6C"), "violet": ("BGA flower violet", "7C5FB0"),
        "blue": ("BGA flower pale blue", "8FA3D6"), "pink": ("BGA flower pink", "D9719F"), "white": ("BGA flower white", "F6F3E6"), "purple": ("BGA flower purple", "A8468F")}
# kind: plants in one group of about 1.3 x 1.0 m, height, plant radius, leaf surface, flower surface, flowers per plant, flower shape
KINDS = {"lavender": (6, 0.55, 0.27, "grey", "violet", 6, "spike"), "rosemary": (4, 0.75, 0.36, "leaf", "blue", 7, "spike"),
         "loosestrife": (4, 1.35, 0.22, "leaf", "purple", 6, "spike"), "rockrose": (3, 0.70, 0.42, "leaf", "pink", 16, "disc"),
         "daisy": (8, 0.30, 0.24, "leaf", "white", 11, "disc")}


def shapes(kind):
    """[(surface, "cone", x, y, z, h, r1, r2, sides) or (surface, "disc", x, y, z, r, tilt, turn)]: one group, foot at z 0"""
    n, h, r, leaf, flower, m, form = KINDS[kind]
    R = random.Random(kind)
    pts = []
    while len(pts) < n:                                                  # plants loosely apart
        p = (R.uniform(-0.55, 0.55), R.uniform(-0.38, 0.38))
        if all(math.hypot(p[0] - q[0], p[1] - q[1]) > 1.05 * r for q in pts) or R.random() < 0.004:
            pts.append(p)
    out = []
    for x, y in pts:
        k = R.uniform(0.82, 1.08)
        body = h * k * (0.62 if form == "spike" else 0.80)
        wide = body * R.uniform(0.40, 0.55)                                # leaves widest at mid height, a round bush instead of a cone
        out.append((leaf, "cone", x, y, -0.15, wide + 0.15, r * k * 0.45, r * k, 7))
        out.append((leaf, "cone", x, y, wide, body - wide, r * k, r * k * 0.42, 7))
        for i in range(m):
            a = 2 * math.pi * (i + R.uniform(-0.3, 0.3)) / m
            d = r * k * (0.25 if i % 3 == 0 else 0.62) * R.uniform(0.8, 1.15)
            if form == "spike":
                out.append((flower, "cone", x + d * math.cos(a), y + d * math.sin(a), body * 0.86, h * k * R.uniform(0.32, 0.44), 0.040 if kind != "loosestrife" else 0.055, 0.008, 3))
            else:
                d = r * k * (0.30 if i % 3 == 0 else 0.80)
                out.append((flower, "disc", x + d * math.cos(a), y + d * math.sin(a), body * (1.02 if i % 3 == 0 else 0.66) + 0.02, 0.050, 0 if i % 3 == 0 else 48, math.degrees(a)))
    return out


def gdl(kind):
    s, mat = ["PEN 61", "SHADOW ON"], None
    for q in sorted(shapes(kind), key=lambda t: t[0]):
        if q[0] != mat:
            mat = q[0]
            s.append('MATERIAL "%s"' % SURF[mat][0])
        if q[1] == "cone":
            s.append("ADD %.3f, %.3f, %.3f\nRESOL %d\nCONE %.3f, %.3f, %.3f, 90, 90\nDEL 1" % (q[2:5] + (q[8],) + q[5:8]))
        else:
            c = ", ".join("%.3f, %.3f, 0" % (q[5] * math.cos(math.radians(60 * i)), q[5] * math.sin(math.radians(60 * i))) for i in range(6))
            s.append("ADD %.3f, %.3f, %.3f\nROTZ %.1f\nROTY %.1f\nPLANE 6, %s\nDEL 3" % (q[2], q[3], q[4], q[7], q[6], c))
    return "MULX A\nMULY B\nMULZ ZZYZX\n" + "\n".join(s) + "\nDEL 3\n"


GDL2 = "PEN 61\nHOTSPOT2 0, 0\nCIRCLE2 -0.30*A, 0, 0.26*A\nCIRCLE2 0.12*A, 0.10*B, 0.30*A\nCIRCLE2 0.38*A, -0.12*B, 0.22*A\n"


class AC(object):
    def __init__(self, port):
        self.port = port

    def raw(self, cmd, params):
        body = {"command": cmd, "parameters": params}
        rq = urllib.request.Request("http://127.0.0.1:%d" % self.port, json.dumps(body).encode("utf-8"), {"Content-Type": "application/json"})
        r = json.loads(urllib.request.urlopen(rq, timeout=1800).read().decode("utf-8"))
        if not r.get("succeeded"):
            raise RuntimeError("%s failed: %s" % (cmd, json.dumps(r.get("error"))[:300]))
        return r.get("result") or {}

    def t(self, cmd, params=None):
        p = {"addOnCommandId": {"commandNamespace": "TapirCommand", "commandName": cmd}}
        if params is not None:
            p["addOnCommandParameters"] = params
        r = self.raw("API.ExecuteAddOnCommand", p).get("addOnCommandResponse") or {}
        if isinstance(r, dict) and r.get("error"):
            raise RuntimeError("%s: %s" % (cmd, json.dumps(r["error"])[:300]))
        return r


def arg(k, d=None):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv and sys.argv.index(k) + 1 < len(sys.argv) else d


def main():
    P = json.load(open(arg("--places", os.path.join(HERE, "flowers_places.json")), encoding="utf-8"))
    for k in KINDS:
        q = shapes(k)
        print("%-12s %4d places, %d faces in one group" % (k, sum(p["kind"] == k for p in P), sum(s[8] + 2 if s[1] == "cone" else 1 for s in q)))
    if "--dry" in sys.argv:
        return
    port = next((int(a) for a in sys.argv[1:] if a.isdigit()), None)
    exp = arg("--expect")
    if not port or not exp:
        sys.exit("give the port and --expect PROJECTNAME")
    ac = AC(port)
    pi = ac.t("GetProjectInfo")
    nm = str(pi.get("projectName") or pi.get("projectPath") or "")
    if exp.lower() not in nm.lower():
        sys.exit("STOP: port %d has '%s' open, not '%s'" % (port, nm, exp))
    rgb = lambda h: dict(red=int(h[0:2], 16) / 255.0, green=int(h[2:4], 16) / 255.0, blue=int(h[4:6], 16) / 255.0)
    ac.t("CreateSurfaces", {"overwriteExisting": True, "surfaceDataArray": [
        dict(name=n, materialType="Matte", ambientReflection=70, diffuseReflection=80, specularReflection=5, transparency=0, shine=5, transparencyAttenuation=0,
             emissionAttenuation=0, surfaceColor=rgb(h), specularColor=rgb("FFFFFF"), emissionColor=rgb("000000")) for n, h in SURF.values()]})
    r = ac.t("CreateLibraryParts", {"overwriteExisting": True, "libraryParts": [
        dict(name="BGA Flowers %s" % k, parentName=arg("--parent", "Model Element"), path="BGA/BGA Flowers %s.gsm" % k, script3D=gdl(k), script2D=GDL2) for k in KINDS]})
    bad = [e for e in r.get("libraryParts") or [{"error": "no answer"}] if not isinstance(e, dict) or e.get("error")]
    if bad:
        sys.exit("STOP: library part not made: %s" % json.dumps(bad[0])[:400])
    li = next((a["index"] for a in (x.get("attribute", x) for x in ac.t("GetAttributesByType", {"attributeType": "Layer"}).get("attributes") or []) if a.get("name") == LAYER), None)
    if li is None:
        sys.exit("STOP: layer %s not found" % LAYER)
    # flowers of an earlier run of this script out
    pid = ac.raw("API.GetPropertyIds", {"properties": [{"type": "BuiltIn", "nonLocalizedName": "General_ElementID"}]})["properties"][0]["propertyId"]["guid"]
    ob = [e["elementId"]["guid"] for e in ac.t("GetElementsByType", {"elementType": "Object"}).get("elements") or []]
    old = []
    for i in range(0, len(ob), 500):
        part = ob[i:i + 500]
        d = ac.raw("API.GetPropertyValuesOfElements", {"elements": [dict(elementId=dict(guid=g)) for g in part], "properties": [{"propertyId": {"guid": pid}}]})
        old += [g for g, e in zip(part, d.get("propertyValuesForElements") or []) if json.dumps(e).find('"BGA-flowers-') >= 0]
    if old:
        ac.t("DeleteElements", {"elements": [dict(elementId=dict(guid=g)) for g in old]})
        print("flowers of the last run deleted: %d" % len(old))
    ok, err = 0, None
    for i in range(0, len(P), 200):
        part = P[i:i + 200]
        r = ac.t("CreateObjects", {"objectsData": [dict(libraryPartName="BGA Flowers %s" % p["kind"], coordinates=dict(x=p["x"], y=p["y"], z=p["z"]),
                                                        dimensions=dict(x=p["scale"], y=p["scale"], z=p["scale"]), angle=p["angle"], pen=61) for p in part]})
        g = [(j, e["elementId"]["guid"]) for j, e in enumerate(r.get("elements") or []) if isinstance(e, dict) and "elementId" in e]
        err = err or next((e for e in r.get("elements") or [] if "elementId" not in e), None)
        ac.t("SetDetailsOfElements", {"elementsWithDetails": [dict(elementId=dict(guid=x), details=dict(layerIndex=li)) for j, x in g]})
        ac.raw("API.SetPropertyValuesOfElements", {"elementPropertyValues": [dict(elementId=dict(guid=x), propertyId=dict(guid=pid), propertyValue=dict(
            type="string", status="normal", value="BGA-flowers-%s-%d" % (part[j]["kind"], i + j))) for j, x in g]})
        ok += len(g)
    if err:
        print("FLAG first error:", json.dumps(err)[:300])
    print("placed %d of %d; not saved" % (ok, len(P)))


if __name__ == "__main__":
    main()
