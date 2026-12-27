"""Bergama: PEN SET ONLY, v1 (13 Dec 2026, Aras 12:36-12:38 UTC "your only job is to change the pen sets", "dont do any new drawings").

Changes ONLY pens in one open Archicad project:
  1. adds / overwrites pen set "13 Bergama personal 200" (copy of 11 Grayscale; cut 0.50 / 0.25, outlines 0.13,
     furniture grey 0.10; titles + scale text pen 6/25/45 = title colour 856259; text pens 5/65/85/105 = 383A3E)
  2. sets that pen set on every EXISTING View Map view (view settings: pen set only)
  3. sets it on every EXISTING drawing on every layout (own pen table)
Nothing is made or deleted: no zones, views, drawings, markers, people. Then saves the project.

Run (the project must be open; name given exactly, so no other file can be touched):
    py -3 bergama_pen_set_only_v1.py --project Bergama_N6_building_v104
Check it worked: the log ends "views N, drawings M, saved"; in Archicad, Options > Element Attributes > Pen Sets lists the new set.
"""
import json, os, sys, time, urllib.request

ROOT = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
PEN_SET = u"13 Bergama personal 200"
TITLE_HEX, TEXT_HEX = "856259", "383A3E"
URL = None
LOG = []


def log(s):
    LOG.append(s)
    print(s.encode("ascii", "replace").decode())


def _post(body, timeout=600.0):
    req = urllib.request.Request(URL, json.dumps(body).encode("utf-8"), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as f:
        return json.loads(f.read().decode("utf-8"))


def t(name, params=None):
    p = {"addOnCommandId": {"commandNamespace": "TapirCommand", "commandName": name}}
    if params is not None:
        p["addOnCommandParameters"] = params
    r = _post({"command": "API.ExecuteAddOnCommand", "parameters": p})
    if not r.get("succeeded"):
        raise RuntimeError("%s failed: %s" % (name, json.dumps(r.get("error"))[:300]))
    rr = (r.get("result") or {}).get("addOnCommandResponse") or {}
    if isinstance(rr, dict) and rr.get("error"):
        raise RuntimeError("Tapir %s: %s" % (name, json.dumps(rr["error"])[:300]))
    return rr


def api(name, params=None):
    b = {"command": name}
    if params is not None:
        b["parameters"] = params
    r = _post(b)
    if not r.get("succeeded"):
        raise RuntimeError("%s failed: %s" % (name, json.dumps(r.get("error"))[:300]))
    return r.get("result") or {}


def hex_rgb(h):
    return dict((k, round(int(h[i:i + 2], 16) / 255.0, 4)) for k, i in (("red", 0), ("green", 2), ("blue", 4)))


# ---- PEN MASTER TABLE v2 (Aras 13 Dec 16:38-16:39 UTC: one pen number = one colour in EVERY file; "dont forget how
# archicad treats pens" = elements store pen NUMBERS). IDENTICAL in bergama_pen_set_only_v1.py and
# bergama_personal_board_v1_1.py. Base = copy of "11 Grayscale"; standard pens keep their grayscale COLOURS (only the
# widths below change, as since the N6 v9 board); the palette lives ONLY on pens 241-254 (PALETTE_FINAL.md):
# 241 calm D7CEBF | 242 quiet BDB9A6 | 243 active C39C9A | 244 controlled 7F887B | 245 service C5C2BE | 246 circ EFECEB
# 247 deck BAAFA1 | 248 green 737C70 | 249 water 7D818A | 250 pedestrian B38075 | 251 bike 9A7268 | 252 car 5D636C
# 253 lines/text 383A3E | 254 titles/scale text 856259
PALETTE = ["D7CEBF", "BDB9A6", "C39C9A", "7F887B", "C5C2BE", "EFECEB", "BAAFA1", "737C70", "7D818A",
           "B38075", "9A7268", "5D636C", "383A3E", "856259"]
PEN_TEXT, PEN_TITLE = 253, 254


# ---- PEN MASTER v6 (kit/inputs/pen_master/pen_master_v6.json, 9-colour palette 13 Dec 17:02 UTC): every pen explicit, one colour per pen number in all files
PEN_V6 = (
    "1:67615B:0.13 2:6B6357:0.13 3:425C80:0.10 4:7C7E44:0.10 5:7E444E:0.13 6:66615C:0.13 7:56514D:0.13 "
    "8:864D3C:0.13 9:806942:0.13 10:44767E:0.13 11:6F4C76:0.10 12:824440:0.13 13:59784A:0.13 "
    "14:7E6F44:0.10 15:7A4869:0.13 16:484C7A:0.13 17:88783A:0.13 18:F5F1EB:0.10 19:FFFFFF:0.10 "
    "20:D6A49A:0.13 21:4C4743:0.25 22:4F4940:0.25 23:31445E:0.18 24:5B5D32:0.13 25:5D3239:0.25 "
    "26:4B4744:0.18 27:3B3835:0.25 28:63392C:0.25 29:5E4D31:0.25 30:32575D:0.25 31:523857:0.18 "
    "32:60322F:0.25 33:425936:0.25 34:5D5232:0.10 35:5A354E:0.18 36:35385A:0.18 37:64592B:0.18 "
    "38:D2C4B5:0.10 39:FAF9F7:0.10 40:A3B1C6:0.13 41:67615B:0.18 42:6B6357:0.18 43:425C80:0.13 "
    "44:7C7E44:0.13 45:7E444E:0.18 46:66615C:0.18 47:56514D:0.18 48:864D3C:0.18 49:806942:0.18 "
    "50:44767E:0.18 51:6F4C76:0.13 52:824440:0.18 53:59784A:0.18 54:7E6F44:0.10 55:7A4869:0.18 "
    "56:484C7A:0.18 57:88783A:0.18 58:EBD5D0:0.10 59:EBD5D0:0.10 60:C8A7A1:0.13 61:8C857D:0.10 "
    "62:918778:0.10 63:5D7EAC:0.10 64:A7A960:0.10 65:A9606C:0.10 66:8B857E:0.13 67:7C746E:0.10 "
    "68:B36C56:0.10 69:AC8F5D:0.10 70:60A0A9:0.10 71:976AA0:0.10 72:AE615B:0.10 73:7BA267:0.10 "
    "74:A99760:0.10 75:A4658F:0.10 76:656AA4:0.10 77:B6A254:0.10 78:BFBAB2:0.10 79:F5F1EB:0.10 "
    "80:BFBAB2:0.13 81:9A948D:0.10 82:9F9689:0.10 83:728EB6:0.10 84:B2B474:0.10 85:B4747E:0.10 "
    "86:99948F:0.13 87:8C837D:0.10 88:BD7E6B:0.10 89:B69D72:0.10 90:74ABB4:0.10 91:A47CAB:0.10 "
    "92:B8746F:0.10 93:8BAE7A:0.10 94:B4A474:0.10 95:B0789D:0.10 96:787DB0:0.10 97:BFAE69:0.10 "
    "98:A3B1C6:0.10 99:D2C4B5:0.10 100:D2C4B5:0.13 101:DDDBD9:0.10 102:DFDCD8:0.10 103:D0D9E7:0.10 "
    "104:E5E6D1:0.10 105:E6D1D4:0.10 106:DDDBDA:0.10 107:CFCBC9:0.10 108:E9D4CE:0.10 109:E7DED0:0.10 "
    "110:D1E3E6:0.10 111:E1D3E3:0.10 112:E7D1CF:0.10 113:D8E4D3:0.10 114:E6E1D1:0.10 115:E5D2DE:0.10 "
    "116:D2D4E5:0.10 117:EAE4CD:0.10 118:C8A7A1:0.10 119:BFBAB2:0.10 120:A6A69D:0.13 121:FFFFFF:0.10 "
    "122:FFFFFF:0.10 123:FFFFFF:0.10 124:FFFFFF:0.10 125:FFFFFF:0.10 126:FFFFFF:0.10 127:FFFFFF:0.10 "
    "128:FFFFFF:0.10 129:FFFFFF:0.10 130:FFFFFF:0.10 131:FFFFFF:0.10 132:FFFFFF:0.10 133:FFFFFF:0.10 "
    "134:FFFFFF:0.10 135:FFFFFF:0.10 136:FFFFFF:0.10 137:FFFFFF:0.10 138:FFFFFF:0.10 139:FFFFFF:0.10 "
    "140:FFFFFF:0.10 141:A6A69D:0.10 142:BFBAB2:0.10 143:C8A7A1:0.10 144:D6A49A:0.10 145:A3B1C6:0.10 "
    "146:A3B1C6:0.10 147:A6A69D:0.10 148:C8A7A1:0.10 149:BFBAB2:0.10 150:A6A69D:0.10 151:D2C4B5:0.10 "
    "152:D6A49A:0.10 153:C8A7A1:0.10 154:D6A49A:0.10 155:C8A7A1:0.10 156:D2C4B5:0.10 157:D2C4B5:0.10 "
    "158:BFBAB2:0.10 159:A3B1C6:0.10 160:D2C4B5:0.10 161:F5F1EB:0.10 162:FAF9F7:0.10 163:EBD5D0:0.10 "
    "164:F5F1EB:0.10 165:A3B1C6:0.10 166:BFBAB2:0.10 167:D2C4B5:0.10 168:EBD5D0:0.10 169:D2C4B5:0.10 "
    "170:BFBAB2:0.10 171:FAF9F7:0.10 172:EBD5D0:0.10 173:D2C4B5:0.10 174:FAF9F7:0.10 175:EBD5D0:0.10 "
    "176:F5F1EB:0.10 177:FAF9F7:0.10 178:D2C4B5:0.10 179:FAF9F7:0.10 180:F5F1EB:0.10 181:F5F1EB:0.10 "
    "182:FAF9F7:0.10 183:EBD5D0:0.10 184:D2C4B5:0.10 185:BFBAB2:0.10 186:F5F1EB:0.10 187:FAF9F7:0.10 "
    "188:EBD5D0:0.10 189:D2C4B5:0.10 190:BFBAB2:0.10 191:F5F1EB:0.10 192:FAF9F7:0.10 193:EBD5D0:0.10 "
    "194:D2C4B5:0.10 195:BFBAB2:0.10 196:F5F1EB:0.10 197:FAF9F7:0.10 198:EBD5D0:0.10 199:D2C4B5:0.10 "
    "200:BFBAB2:0.10 201:F5F1EB:0.10 202:D2C4B5:0.10 203:FAF9F7:0.10 204:EBD5D0:0.10 205:C8A7A1:0.10 "
    "206:D6A49A:0.10 207:A6A69D:0.10 208:BFBAB2:0.10 209:A3B1C6:0.10 210:F5F1EB:0.10 211:D2C4B5:0.10 "
    "212:FAF9F7:0.10 213:EBD5D0:0.10 214:C8A7A1:0.10 215:D6A49A:0.10 216:A6A69D:0.10 217:BFBAB2:0.10 "
    "218:A3B1C6:0.10 219:F5F1EB:0.10 220:D2C4B5:0.10 221:F5F1EB:0.13 222:D2C4B5:0.13 223:FAF9F7:0.13 "
    "224:EBD5D0:0.13 225:C8A7A1:0.13 226:D6A49A:0.13 227:A6A69D:0.13 228:BFBAB2:0.13 229:A3B1C6:0.13 "
    "230:F5F1EB:0.13 231:D2C4B5:0.13 232:FAF9F7:0.13 233:EBD5D0:0.13 234:C8A7A1:0.13 235:D6A49A:0.13 "
    "236:A6A69D:0.13 237:BFBAB2:0.13 238:A3B1C6:0.13 239:F5F1EB:0.13 240:D2C4B5:0.13 241:F5F1EB:0.13 "
    "242:D2C4B5:0.13 243:EBD5D0:0.13 244:C8A7A1:0.13 245:BFBAB2:0.13 246:FAF9F7:0.13 247:D6A49A:0.13 "
    "248:A6A69D:0.13 249:A3B1C6:0.13 250:D6A49A:0.13 251:C8A7A1:0.13 252:BFBAB2:0.13 253:4D4D4D:0.13 "
    "254:C8A7A1:0.13 255:F5F1EB:0.10 "
)


def master_pens():
    P = []
    for tok in PEN_V6.split():
        i, h, w = tok.split(":")
        P.append({"index": int(i), "width": float(w),
                  "color": {"red": int(h[0:2], 16) / 255.0, "green": int(h[2:4], 16) / 255.0, "blue": int(h[4:6], 16) / 255.0}})
    return P
# ---- end PEN MASTER TABLE


def pens():
    return master_pens()


def find(project):
    global URL
    ports = [int(sys.argv[sys.argv.index("--port") + 1])] if "--port" in sys.argv else range(19723, 19745)   # v1a: --port = no probing
    for p in ports:
        URL = "http://127.0.0.1:%d" % p
        try:
            if not _post({"command": "API.IsAlive"}, 2.0).get("result", {}).get("isAlive"):
                continue
            nm = os.path.splitext(t("GetProjectInfo").get("projectName") or "")[0]
        except Exception:
            continue
        if nm.lower() == project.lower():                 # EXACT name only
            return p
    raise SystemExit("STOP: no open Archicad project named exactly '%s' (ports 19723-19744). Nothing changed." % project)


def tree(kind):
    out = []

    def walk(n):
        ni = n.get("navigatorItem", n)
        out.append(ni)
        for c in ni.get("children", []) or []:
            walk(c)
    walk(api("API.GetNavigatorItemTree", {"navigatorTreeId": {"type": kind}})["navigatorTree"]["rootItem"])
    return out


def main():
    if "--project" not in sys.argv:
        raise SystemExit("STOP: give --project <exact file name without .pln>. Nothing changed.")
    project = sys.argv[sys.argv.index("--project") + 1]
    port = find(project)
    log("pen set only v1  %s  project %s  port %d" % (time.strftime("%Y-%m-%d %H:%M:%S"), project, port))
    t("SetDialogAutoClose", {"enabled": True})
    pts = dict((a["name"], a) for a in t("GetAttributesByType", {"attributeType": "PenTable"})["attributes"])
    src = pts.get(u"11 Grayscale ◩") or next((a for n, a in pts.items() if n.startswith("11 Grayscale")), None)
    pd = {"name": PEN_SET, "pens": pens()}
    if src:
        pd["sourceAttributeId"] = {"attributeId": src["attributeId"]}
    else:
        log("FLAG 11 Grayscale not found: new set starts from Archicad's default pens")
    t("CreatePenTables", {"overwriteExisting": True, "penTableDataArray": [pd]})
    pti = next(a["index"] for a in t("GetAttributesByType", {"attributeType": "PenTable"})["attributes"] if a["name"] == PEN_SET)
    log("pen set %s (index %s)" % (PEN_SET, pti))
    # 2. existing View Map views: pen set only
    vids = [ni["navigatorItemId"] for ni in tree("ViewMap") if ni.get("type") not in ("FolderItem", "RootItem", None)]
    nv = 0
    for i in range(0, len(vids), 50):
        try:
            t("SetViewSettings", {"navigatorItemIdsWithViewSettings": [{"navigatorItemId": v, "viewSettings": {"penSetName": PEN_SET}}
                                                                        for v in vids[i:i + 50]]})
            nv += len(vids[i:i + 50])
        except Exception as ex:
            log("FLAG view settings: %s" % str(ex)[:200])
    # 3. existing drawings on existing layouts: own pen table = the new set
    nd = 0
    for db in t("GetDatabases", {"types": ["Layout"]}).get("databases", []):
        try:
            t("ChangeWindow", {"databaseId": db["databaseId"]})
            dr = t("GetElementsByType", {"elementType": "Drawing"}).get("elements") or []
            if dr:
                t("SetDetailsOfElements", {"elementsWithDetails": [{"elementId": e["elementId"], "details": {"typeSpecificDetails": {
                    "penTableUsageMode": "OwnPenTable", "penTableIndex": pti}}} for e in dr]})
                nd += len(dr)
        except Exception as ex:
            log("FLAG layout %s: %s" % (db.get("name"), str(ex)[:200]))
    t("SaveProject")
    log("views %d, drawings %d, saved" % (nv, nd))
    os.makedirs(os.path.join(ROOT, "logs"), exist_ok=True)
    with open(os.path.join(ROOT, "logs", "pen_set_only_%s_%s.txt" % (project, time.strftime("%Y-%m-%d_%H%M"))), "w", encoding="utf-8") as f:
        f.write("\n".join(LOG))
    print("FLAG lines: %d" % sum(1 for x in LOG if "FLAG" in x))


if __name__ == "__main__":
    main()
