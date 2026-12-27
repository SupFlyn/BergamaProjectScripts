# -*- coding: utf-8 -*-
"""Node context into a personal building file, v1.4 (23 Dec 2026). Archicad + Tapir, runs on the file that is open.

v1.4 (Final Review, N6 v115 on Aras's drawn N6 spot): --mirror-building merges the building mirrored about its own y axis
(x -> -x) into the empty file. His masterplan shows the N6 lab mirrored (research tail at the downstream end); the file then
holds the mirrored building at its true orientation, so plans and sections read like the masterplan. The site itself is
never mirrored (do not combine with --mirror). --origin / --rot / --floor then describe the mirrored building's own zero.

v1.3 (laptop run for N6 v112, 23 Dec): in the empty-file mode the new file kept the template's stories (0 / 3 / 6), so
the merged building sat off its storeys and storey-driven objects changed. New option --stories "name:level,..."
(for example --stories "Ground floor:0,First floor:3.5,Roof:7") sets the stories with Tapir SetStories BEFORE the
building is merged (payload proven on the laptop: name, level, dispOnSections). Without it a FLAG line reminds you.
STILL TRUE: the merge (hotlink + break) drops every story link of the building; set them again afterwards (the
laptop's scripts/_qa/copy_story_links_v1.py copies them from the building file, or bergama_story_links). And for a
SCRIPT-BUILT N6 use NO --mirror (Aras's hand-edited v105 is the x-mirror of the script layout; both stand on the same
ground with the same origin / rotation / floor).

v1.2 (21 Dec 2026):

v1.2 (laptop read-back of the v1.1 files, 21 Dec: they held ONLY the building): a broken hotlink leaves the merged
elements in ONE group, and deleting a member deleted the whole group, so every site element went with the first delete
(and every layer change was refused). Now: (1) Suspend Groups is ON while site elements are deleted / moved
(SetSuspendGroupsMode), restored afterwards; (2) deletes and layer moves are counted from Archicad's answer per element
and the first refusal is logged; (3) element types come from GetDetailsOfElements (API.GetTypesOfElements refuses
markers, stairs and railings: 7203), so the template markers and the site markers are found; (4) sub-elements without a
box of their own (stair risers / treads, railing parts, column / beam segments) follow their parent and are not
touched; other elements without a box are logged; (5) at the end the file is counted again, so the log says how many
site elements are really in it.

v1.1 (laptop run 20 Dec, all 3 stopped): (1) no ungrouping (UngroupElements of the 33,003 merged proposal elements in
one call timed out after 3600 s); elements in groups are deleted and moved one by one as they are, --ungroup turns it
back on, in chunks of 200 groups; (2) the empty-file check ignores the default template's own markers (4 elevation
markers) and deletes them; (3) placement can come from the master's own hotlink instance: --origin X,Y (survey m)
--rot DEG --floor Z (survey m) override master_links.json (its N6 row was the old v102 placement, 6.1 m off; Begum
floor 0.50 m off); (4) canopies = newest *_canopies.pln (v1 took the canopy rules BOARD file by its name).

Aras 17 Dec 2026 16:50-17:04 UTC: "draw all the context in the personal building files. Like the pavement around it,
greenhouses canopies and etc."; "include each node's whole area"; node areas = the boxes of panel3_group6 (= the urban
board B2 node boxes, 230 x 100 m, kit/scripts/bergama_urban_board_svg_v1_19.py NODES); "keep the things like terrain on
the site files"; "paving roads canopies and all other things in the personal files"; "keep the site file top layer and
items carried to personal files will be in sublayers of those".

What it does, in the open personal file (N6 -> node N6, hub -> N1, Begum -> N5):
  1 reads where the master places this building (origin, rotation, floor) LIVE from
    Downloads/Bergama/(Project Files/)output/linked_buildings/master_links.json;
  2 merges each site file (proposal, context, canopies; newest by date) at the reverse of that placement (Tapir
    MergeFile = place as hotlink + break, one undo step each), so the site lands round the building at the right height;
  3 deletes what is not wanted: every element on a terrain layer (layer name says "terrain"), every section /
    elevation / detail / worksheet marker and camera, and every element whose box lies wholly outside the node box
    (pieces crossing the box edge stay whole);
  4 puts every kept element on a layer "<Site file> - <its layer>" inside a layer folder "<Site file>" (Proposal,
    Context, Canopies); hidden / locked states copied from the site file's layer;
  5 prints counts per step and FLAG lines for anything that did not work.
The site files themselves are only read. Nothing of the building is touched.

Run, either on the personal file itself (best a copy named ..._ctx.pln):
      python bergama_node_context_v1.py               (finds the Archicad; asks which one if several are open)
      python bergama_node_context_v1.py 19724         (that Archicad's port)
or (Aras 17 Dec 17:06 UTC "run it from archicads default template and make sure it is an empty file") on a NEW EMPTY
file from Archicad's default template: the personal building is merged first, at 0,0 on its own layers, then the site:
      python bergama_node_context_v1.py 19724 --building <personal.pln> --save-as <new_ctx.pln> --yes
Options: --stories "Ground floor:0,First floor:3.5,Roof:7" (empty-file mode: the building's stories, set before the merge)
         --node N6|N1|N5  --key N6|HUB|BEGUM  --mirror (the master instance is mirrored)
         --origin X,Y --rot DEG --floor Z (survey m / deg: the master's own instance, overrides master_links.json)
         --mirror-building (with --building: the building mirrored about its own y axis, v1.4)
         --ungroup (dissolve the merged groups, in chunks)
         --proposal <pln> --context <pln> --canopies <pln>   --margin 25   --yes (no questions)
"""
import glob, json, math, os, re, sys, time, urllib.request

VERSION = "v1.4"
BG = ("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama"))
OUT = os.path.join(BG, *(("Archicad", "03_context") if os.path.isdir(os.path.join(BG, "Archicad", "03_context", "node_context")) else ("output",)), "node_context")

# node box centres (survey m) = the middles of Aras's hand-drawn boxes (13 Dec 04:17 UTC), 230 m along the drawing's x
# axis (survey -49.9 deg), 100 m across; same numbers as kit/scripts/bergama_urban_board_svg_v1_19.py NODES / NODE_D,
# checked against panel3_group6 (17 Dec): the N1 and N6 boxes sit on the section crossings within 1 m.
NODE_C = {"N1": (29765.68, 32609.39), "N2": (29837.03, 32320.73), "N3": (29996.78, 32215.35),
          "N4": (30215.83, 31892.75), "N5": (30541.72, 31403.05), "N6": (31244.93, 30881.12)}
NODE_W, NODE_D, NODE_ANG = 230.0, 100.0, -49.9
KEY_NODE = {"N6": "N6", "HUB": "N1", "BEGUM": "N5"}
SITE = (("Proposal", "_proposal.pln"), ("Context", "_context.pln"), ("Canopies", "_canopies.pln"))
TERRAIN = re.compile(r"terrain", re.I)                 # Aras: terrain stays in the site files only
DROP_TYPES = {"Section", "Elevation", "InteriorElevation", "Detail", "Worksheet", "Camera", "CamSet", "CutPlane",
              "ChangeMarker", "Hotlink", "Drawing"}
BUILDING_TYPES = ("Wall", "Slab", "Roof", "Column", "Beam", "Shell", "CurtainWall", "Stair")
CHUNK = 500
SUB = re.compile(r"(Railing|Baluster|Riser|Tread|StairStructure|Segment|Handrail|Toprail|InnerPost|RailingPost|"
                 r"RailingNode|RailingPattern|RailEnd|Rail$|Post$|Node$|Pattern$)")   # v1.2: parts that follow a parent
LOG = []


def say(s):
    print(s)
    LOG.append(s)


def arg(name, default=None):
    for i, a in enumerate(sys.argv):
        if a == name and i + 1 < len(sys.argv):
            return sys.argv[i + 1]
    return default


class AC(object):
    def __init__(self, port):
        self.port = port
        self._has = {}

    def raw(self, cmd, params=None, timeout=3600):
        body = {"command": cmd}
        if params is not None:
            body["parameters"] = params
        req = urllib.request.Request("http://127.0.0.1:%d" % self.port, json.dumps(body).encode("utf-8"),
                                     {"Content-Type": "application/json"})
        r = json.loads(urllib.request.urlopen(req, timeout=timeout).read().decode("utf-8"))
        if not r.get("succeeded"):
            raise RuntimeError("%s failed: %s" % (cmd, json.dumps(r.get("error"))[:300]))
        return r.get("result") or {}

    def t(self, cmd, params=None, timeout=3600):
        p = {"addOnCommandId": {"commandNamespace": "TapirCommand", "commandName": cmd}}
        if params is not None:
            p["addOnCommandParameters"] = params
        rr = self.raw("API.ExecuteAddOnCommand", p, timeout).get("addOnCommandResponse") or {}
        if isinstance(rr, dict) and rr.get("error"):
            raise RuntimeError("%s: %s" % (cmd, json.dumps(rr["error"])[:300]))
        return rr

    def has(self, cmd):
        if cmd not in self._has:
            try:
                self._has[cmd] = bool(self.raw("API.IsAddOnCommandAvailable", {"addOnCommandId": {
                    "commandNamespace": "TapirCommand", "commandName": cmd}}).get("available"))
            except Exception:
                self._has[cmd] = False
        return self._has[cmd]


def project(port):
    try:
        r = AC(port).t("GetProjectInfo")
        return r.get("projectPath") or r.get("projectName") or "untitled"
    except Exception:
        return None


def pick_port():
    for a in sys.argv[1:]:
        if a.isdigit():
            return int(a)
    found = [(p, project(p)) for p in range(19723, 19745)]
    found = [(p, n) for p, n in found if n]
    if not found:
        sys.exit("No Archicad with Tapir found on ports 19723-19744.")
    if len(found) == 1:
        return found[0][0]
    for i, (p, n) in enumerate(found, 1):
        print("%d  %s  (port %d)" % (i, n, p))
    return found[int(input("Which file? Type its number and press Enter: ").strip()) - 1][0]


def ids(gs):
    return [{"elementId": {"guid": g}} for g in gs]


# ---------------------------------------------------------------- placement
def newest(paths):
    paths = [p for p in paths if os.path.isfile(p)]
    return max(paths, key=os.path.getmtime) if paths else None


def links_row(key):
    f = newest([os.path.join(BG, "cached", "linked_buildings", "master_links.json"),
                os.path.join(BG, "cached", "linked_buildings", "master_links.json")])
    if not f:
        sys.exit("master_links.json not found under %s\\(Project Files\\)output\\linked_buildings: build the proposal "
                 "with AcBuild v2.20cm or newer first." % BG)
    J = json.load(open(f, encoding="utf-8"))
    row = next((r for r in J.get("rows") or [] if r.get("key") == key), None)
    if not row:
        sys.exit("%s has no row %s (rows: %s)" % (f, key, ", ".join(r.get("key", "?") for r in J.get("rows") or [])))
    say("placement: %s row %s (written %s): origin %.3f, %.3f survey, rotation %.3f deg, floor %.3f m" % (
        f, key, J.get("written", "?"), row["origin_survey"][0], row["origin_survey"][1], row["rotation_deg"],
        row["floor_survey"]))
    return row


def guess_key(path):
    n = os.path.basename(path or "").lower()
    if "n6" in n:
        return "N6"
    if "hub" in n or "nil" in n:
        return "HUB"
    if "begum" in n or "beg" in n:
        return "BEGUM"
    return None


def site_files():
    roots = [os.path.join(BG, "archicad"), os.path.join(BG, "archicad"),
             os.path.join(BG, "output"), os.path.join(BG, "output")]
    out = []
    for name, pat in SITE:
        given = arg("--" + name.lower())
        if given:
            out.append((name, given))
            continue
        cands = []
        for r in roots:
            cands += [p for p in glob.glob(os.path.join(r, "**", "*.pln"), recursive=True)
                      if pat in os.path.basename(p).lower() and "backup" not in os.path.basename(p).lower()]
        f = newest(cands)
        if f:
            out.append((name, f))
        else:
            say("FLAG %s file not found (looked for *%s*.pln under %s): left out; give it with --%s <path>" % (
                name, pat.replace(".pln", ""), ", ".join(roots), name.lower()))
    return out


# ---------------------------------------------------------------- geometry (survey <-> personal file)
class Tf(object):
    """personal b = M * R(-rot) * (survey - origin_survey); master = survey - master origin (master_links.json)"""

    def __init__(self, row, mirror):
        self.o = row["origin_survey"]
        self.a = math.radians(row["rotation_deg"])
        self.m = mirror

    def to_b(self, s):
        dx, dy = s[0] - self.o[0], s[1] - self.o[1]
        c, n = math.cos(-self.a), math.sin(-self.a)
        x, y = c * dx - n * dy, n * dx + c * dy
        return (-x, y) if self.m else (x, y)

    def merge_params(self, master_origin, z):
        """the site file (master coordinates) placed so that its point m lands at to_b(m + master_origin)"""
        o = self.to_b((master_origin[0], master_origin[1]))          # where master 0,0 lands
        if self.m:                                                     # b = M R(-a) m + o = R(a) M m + o
            return dict(origin=dict(x=round(o[0], 4), y=round(o[1], 4), z=round(z, 4)),
                        rotationAngle=self.a, mirrored=True)
        return dict(origin=dict(x=round(o[0], 4), y=round(o[1], 4), z=round(z, 4)), rotationAngle=-self.a,
                    mirrored=False)


def node_frame(node):
    a = math.radians(NODE_ANG)
    return NODE_C[node], (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))


def quad_overlap(P, Q):
    """two convex polygons overlap (separating axis test)"""
    for poly in (P, Q):
        for i in range(len(poly)):
            x1, y1 = poly[i]
            x2, y2 = poly[(i + 1) % len(poly)]
            nx, ny = y1 - y2, x2 - x1
            a = [nx * p[0] + ny * p[1] for p in P]
            b = [nx * q[0] + ny * q[1] for q in Q]
            if max(a) < min(b) or max(b) < min(a):
                return False
    return True


# ---------------------------------------------------------------- Archicad reads
def boxes(ac, gs):
    """guid -> (x0, y0, z0, x1, y1, z1) or (x0, y0, None, x1, y1, None) for 2D-only elements"""
    out = {}
    for i in range(0, len(gs), 2000):
        part = gs[i:i + 2000]
        try:
            r = ac.raw("API.Get3DBoundingBoxes", {"elements": ids(part)}, 900)
            for g, e in zip(part, r.get("boundingBoxes3D") or []):
                b = (e or {}).get("boundingBox3D") if isinstance(e, dict) else None
                if b:
                    out[g] = (b["xMin"], b["yMin"], b["zMin"], b["xMax"], b["yMax"], b["zMax"])
        except Exception as ex:
            say("FLAG 3D boxes not read for %d elements (%s)" % (len(part), ex))
    miss = [g for g in gs if g not in out]
    for i in range(0, len(miss), 2000):
        part = miss[i:i + 2000]
        try:
            r = ac.t("Get2DBoundingBoxes", {"elements": ids(part)}, 900)
            for g, e in zip(part, r.get("boundingBoxes2D") or []):
                b = (e or {}).get("boundingBox2D") if isinstance(e, dict) else None
                if b:
                    out[g] = (b["xMin"], b["yMin"], None, b["xMax"], b["yMax"], None)
        except Exception as ex:
            say("FLAG 2D boxes not read for %d elements (%s)" % (len(part), ex))
    return out


def types(ac, gs):
    """v1.2: the type field of GetDetailsOfElements (API.GetTypesOfElements refuses markers, stairs, railings: 7203)"""
    out = {}
    for i in range(0, len(gs), CHUNK):
        part = gs[i:i + CHUNK]
        try:
            r = ac.t("GetDetailsOfElements", {"elements": ids(part)}, 900)
        except Exception as ex:
            say("FLAG types not read for %d elements (%s)" % (len(part), ex))
            continue
        for g, d in zip(part, r.get("detailsOfElements") or []):
            if isinstance(d, dict):
                out[g] = d.get("type") or d.get("elementType")
    return out


def first_err(r):
    for e in ((r or {}).get("executionResults") or []):
        if isinstance(e, dict) and not e.get("success"):
            return json.dumps(e.get("error") or e)[:240]
    return None


def suspend(ac, on):
    """v1.2: Suspend Groups on / off; returns the state before, or None when this Tapir cannot"""
    if not (ac.has("SetSuspendGroupsMode") and ac.has("GetSuspendGroupsMode")):
        return None
    try:
        was = bool(ac.t("GetSuspendGroupsMode").get("suspendGroups"))
        ac.t("SetSuspendGroupsMode", {"suspendGroups": bool(on)})
        return was
    except Exception as ex:
        say("FLAG Suspend Groups not set (%s)" % ex)
        return None


def layer_of(ac, gs):
    out = {}
    for i in range(0, len(gs), CHUNK):
        part = gs[i:i + CHUNK]
        r = ac.t("GetDetailsOfElements", {"elements": ids(part)}, 900)
        for g, d in zip(part, r.get("detailsOfElements") or []):
            if isinstance(d, dict) and d.get("layerIndex") is not None:
                out[g] = int(d["layerIndex"])
    return out


def layers(ac):
    """name -> dict(index, attributeId, isHidden, isLocked)"""
    at = ac.t("GetAttributesByType", {"attributeType": "Layer"}).get("attributes") or []
    out = dict((a.get("name"), dict(a)) for a in at if a.get("name"))
    if ac.has("GetLayers"):
        try:
            gids = [a["attributeId"] for a in at if a.get("attributeId")]
            r = ac.t("GetLayers", {"attributeIds": [{"attributeId": g} for g in gids]}).get("layers") or []
            for L in r:
                L = L.get("layer", L) if isinstance(L, dict) else {}
                if L.get("name") in out:
                    out[L["name"]].update(isHidden=L.get("isHidden", False), isLocked=L.get("isLocked", False))
        except Exception as ex:
            say("FLAG layer hidden / locked states not read (%s): copies are made visible" % ex)
    return out


def set_layers(ac, rows):
    if rows:
        ac.t("CreateLayers", {"layerDataArray": rows, "overwriteExisting": True})


def ok_count(r):
    return sum(1 for e in ((r or {}).get("executionResults") or []) if isinstance(e, dict) and e.get("success"))


# ---------------------------------------------------------------- merge one site file
def merge(ac, path, params):
    if ac.has("MergeFile"):
        r = ac.t("MergeFile", dict(sourceLocation=path, floorIndex=0, **params), 7200)
        return [e["elementId"]["guid"] for e in (r.get("elements") or []) if isinstance(e, dict) and e.get("elementId")]
    if not (ac.has("CreateHotlinkNodes") and ac.has("CreateHotlinkInstances") and ac.has("BreakHotlinkNodes")):
        sys.exit("This Tapir has neither MergeFile nor BreakHotlinkNodes: update Tapir (Archicad > Options > Tapir) "
                 "and run again.")
    before = set(e["elementId"]["guid"] for e in ac.t("GetAllElements").get("elements") or [])
    n = ac.t("CreateHotlinkNodes", {"hotlinkNodes": [dict(sourceLocation=path, storyRangeType="AllStories")]})
    g = ((n.get("hotlinkNodes") or [{}])[0].get("hotlinkNodeId") or {}).get("guid")
    if not g:
        raise RuntimeError("hotlink node not made: %s" % json.dumps(n)[:200])
    ac.t("CreateHotlinkInstances", {"hotlinkInstances": [dict(hotlinkNodeId={"guid": g}, floorIndex=0,
                                                              floorDifference=0, **params)]})
    ac.t("BreakHotlinkNodes", {"hotlinkNodes": [{"hotlinkNodeId": {"guid": g}}]})
    return [e["elementId"]["guid"] for e in ac.t("GetAllElements").get("elements") or []
            if e["elementId"]["guid"] not in before]


def ungroup(ac, gs):
    if not (ac.has("GetGroupsOfElements") and ac.has("UngroupElements")):
        return 0
    grp = set()
    for i in range(0, len(gs), 2000):
        r = ac.t("GetGroupsOfElements", {"elements": ids(gs[i:i + 2000])})
        for e in r.get("groupGuids") or []:
            g = ((e or {}).get("groupId") or {}).get("guid") if isinstance(e, dict) else None
            if g:
                grp.add(g)
    n = 0
    for _ in range(6):                     # nested groups: the outer one first, so repeat
        if not grp:
            break
        done = []
        gl = list(grp)
        for i in range(0, len(gl), 200):   # v1.1: in chunks (one call for all timed out after 3600 s)
            part = gl[i:i + 200]
            r = ac.t("UngroupElements", {"groups": [{"groupId": {"guid": g}} for g in part]})
            done += [g for g, e in zip(part, r.get("executionResults") or []) if isinstance(e, dict) and e.get("success")]
        n += len(done)
        grp -= set(done)
    return n


# ---------------------------------------------------------------- main
def main():
    port = pick_port()
    ac = AC(port)
    path = project(port)
    say("Node context %s, %s, file %s (port %d)" % (VERSION, time.strftime("%Y-%m-%d %H:%M"), path, port))
    bld = arg("--building")
    if bld:                                # the personal building into an empty file first
        if not os.path.isfile(bld):
            sys.exit("--building %s not found" % bld)
        have = [e["elementId"]["guid"] for e in ac.t("GetAllElements").get("elements") or []]
        if have:                           # v1.1: the default template's own markers do not count
            ty0 = types(ac, have)
            mk = [g for g in have if ty0.get(g) in DROP_TYPES]
            if mk:
                ac.t("DeleteElements", {"elements": ids(mk)})
                say("default template markers deleted: %d" % len(mk))
            have = [g for g in have if g not in set(mk)]
        if have:
            sys.exit("--building needs an EMPTY file (File > New from Archicad's default template); this one has %d "
                     "elements" % len(have))
        if arg("--stories"):            # v1.3: the building's own stories, before it is merged
            try:
                rows = [{"name": q.rsplit(":", 1)[0].strip(), "level": float(q.rsplit(":", 1)[1]), "dispOnSections": True}
                        for q in arg("--stories").split(",") if q.strip()]
                ac.t("SetStories", {"stories": rows})
                back = sorted(ac.t("GetStories").get("stories") or [], key=lambda q: q.get("index", 0))
                say("stories set: " + ", ".join("%s %.2f" % (q.get("name"), q.get("level", 0.0)) for q in back))
                if [round(q.get("level", 0.0), 3) for q in back] != [round(q["level"], 3) for q in rows]:
                    sys.exit("FLAG stories read back differently from --stories; nothing merged")
            except SystemExit:
                raise
            except Exception as ex:
                sys.exit("FLAG --stories not set (%s); nothing merged" % str(ex)[:200])
        else:
            say("FLAG no --stories given: the new file keeps the template's stories; the building may sit off its storeys")
        ts = time.time()
        mb = "--mirror-building" in sys.argv
        if mb and "--mirror" in sys.argv:
            sys.exit("--mirror-building turns the building itself; --mirror would mirror the site: use one of them")
        got = merge(ac, bld, dict(origin=dict(x=0.0, y=0.0, z=0.0), rotationAngle=0.0, mirrored=mb))
        if "--ungroup" in sys.argv:
            ungroup(ac, got)
        say("building %s merged%s into the empty file: %d elements (%.0f s)" % (bld, " MIRRORED (x -> -x)" if mb else "", len(got),
                                                                             time.time() - ts))
        if not got:
            sys.exit("the building file brought no elements")
    key = (arg("--key") or guess_key(bld or path) or "").upper()
    if key not in KEY_NODE:
        key = input("Which building is this: N6, HUB or BEGUM? ").strip().upper()
    node = (arg("--node") or KEY_NODE.get(key, "")).upper()
    if node not in NODE_C:
        sys.exit("unknown node %s" % node)
    row = links_row(key)
    if arg("--origin"):
        ox, oy = [float(t) for t in arg("--origin").split(",")]
        row = dict(row, origin_survey=[ox, oy])
    if arg("--rot"):
        row = dict(row, rotation_deg=float(arg("--rot")))
    if arg("--floor"):
        row = dict(row, floor_survey=float(arg("--floor")))
    if arg("--origin") or arg("--rot") or arg("--floor"):
        say("placement given: origin %.3f, %.3f survey, rotation %.3f deg, floor %.3f m (overrides master_links.json)" % (
            row["origin_survey"][0], row["origin_survey"][1], row["rotation_deg"], row["floor_survey"]))
    tf = Tf(row, "--mirror" in sys.argv)
    files = site_files()
    for nm, f in files:
        say("site file %s: %s (saved %s)" % (nm, f, time.strftime("%Y-%m-%d %H:%M", time.localtime(os.path.getmtime(f)))))
    if not files:
        sys.exit("no site file found")
    if "--yes" not in sys.argv and not bld:
        print("\nThis adds the %s node context to the OPEN file %s.\nIt should be a copy (..._ctx.pln). Go on? (y/n) " % (
            node, os.path.basename(path or "")), end="")
        if input().strip().lower() not in ("y", "yes"):
            sys.exit("stopped, nothing changed")
    t0 = time.time()

    # building extent (its own walls, slabs, roofs ...) before anything is merged
    own = []
    for ty in BUILDING_TYPES:
        try:
            own += [e["elementId"]["guid"] for e in ac.t("GetElementsByType", {"elementType": ty}).get("elements") or []]
        except Exception:
            pass
    bb_own = [b for b in boxes(ac, own).values()]
    bx = (min(b[0] for b in bb_own), min(b[1] for b in bb_own), max(b[3] for b in bb_own), max(b[4] for b in bb_own)) \
        if bb_own else None
    say("building: %d own elements%s" % (len(own), (", plan box %.1f x %.1f m" % (bx[2] - bx[0], bx[3] - bx[1]))
                                          if bx else " (none found: box not grown)"))

    # node box in survey, grown to take the building + margin, then in this file's coordinates
    c, u, v = node_frame(node)
    u0, u1, v0, v1 = -NODE_W / 2, NODE_W / 2, -NODE_D / 2, NODE_D / 2
    margin = float(arg("--margin", "25"))
    if bx:                                 # building corners back to survey, then onto the box axes
        a, o = tf.a, tf.o
        grown = []
        for x, y in ((bx[0], bx[1]), (bx[2], bx[1]), (bx[2], bx[3]), (bx[0], bx[3])):
            x = -x if tf.m else x
            sx = o[0] + math.cos(a) * x - math.sin(a) * y
            sy = o[1] + math.sin(a) * x + math.cos(a) * y
            pu, pv = (sx - c[0]) * u[0] + (sy - c[1]) * u[1], (sx - c[0]) * v[0] + (sy - c[1]) * v[1]
            if not (u0 <= pu <= u1 and v0 <= pv <= v1):
                grown.append((pu, pv))
            u0, u1, v0, v1 = (min(u0, pu - margin) if pu < u0 else u0, max(u1, pu + margin) if pu > u1 else u1,
                              min(v0, pv - margin) if pv < v0 else v0, max(v1, pv + margin) if pv > v1 else v1)
        if grown:
            say("FLAG building reaches out of the %s box: box grown to %.0f x %.0f m (building + %.0f m)" % (
                node, u1 - u0, v1 - v0, margin))
        else:
            say("building lies inside the %s box (%.0f x %.0f m)" % (node, NODE_W, NODE_D))
    box_s = [(c[0] + uu * u[0] + vv * v[0], c[1] + uu * u[1] + vv * v[1]) for uu, vv in ((u0, v0), (u1, v0), (u1, v1),
                                                                                         (u0, v1))]
    box_b = [tf.to_b(p) for p in box_s]

    # merge height: site story 0 (taken as 0.00, AcBuild's template) lands at -(floor) under this file's story 0
    J_origin = (0.0, 0.0)
    try:
        f = newest([os.path.join(BG, "cached", "linked_buildings", "master_links.json"),
                    os.path.join(BG, "cached", "linked_buildings", "master_links.json")])
        J_origin = tuple(json.load(open(f, encoding="utf-8")).get("origin") or (0.0, 0.0))
    except Exception:
        pass
    params = tf.merge_params(J_origin, -row["floor_survey"])
    say("merge at origin %.3f, %.3f, z %.3f, rotation %.3f deg%s (master origin %.1f, %.1f survey)" % (
        params["origin"]["x"], params["origin"]["y"], params["origin"]["z"], math.degrees(params["rotationAngle"]),
        ", mirrored" if params["mirrored"] else "", J_origin[0], J_origin[1]))

    L0 = layers(ac)                        # layers of this file before the merge
    total_keep, near_z = 0, []
    all_keep = []
    was_sus = suspend(ac, True)            # v1.2: one group per broken hotlink: act on single members
    if was_sus is None:
        say("FLAG this Tapir cannot suspend groups: a delete may take the whole site group with it")
    else:
        say("Suspend Groups ON (was %s)" % ("on" if was_sus else "off"))
    for nm, f in files:
        ts = time.time()
        try:
            new = merge(ac, f, params)
        except Exception as ex:
            say("FLAG %s not merged: %s" % (nm, ex))
            continue
        say("%s: %d elements merged (%.0f s)" % (nm, len(new), time.time() - ts))
        if not new:
            continue
        ng = ungroup(ac, new) if "--ungroup" in sys.argv else 0
        if ng:
            say("%s: %d groups dissolved" % (nm, ng))
        L1 = layers(ac)
        idx_name = dict((int(a["index"]), n) for n, a in L1.items() if a.get("index") is not None)
        lay = layer_of(ac, new)
        used = set(idx_name.get(i) for i in lay.values()) - {None}
        src_state = dict((n, (L1[n].get("isHidden", False), L1[n].get("isLocked", False))) for n in used)
        set_layers(ac, [dict(name=n, isHidden=False, isLocked=False) for n in used])   # hidden layers refuse edits
        ty = types(ac, new)
        bb = boxes(ac, new)
        drop, why, subs = [], {"terrain": 0, "markers": 0, "outside": 0}, set()
        for g in new:
            ln = idx_name.get(lay.get(g), "")
            if TERRAIN.search(ln):
                drop.append(g); why["terrain"] += 1
            elif ty.get(g) in DROP_TYPES:
                drop.append(g); why["markers"] += 1
            elif g not in bb and SUB.search(ty.get(g) or ""):
                subs.add(g)                # follows its parent (deleted / kept with it)
            elif g in bb:
                b = bb[g]
                if not quad_overlap(box_b, [(b[0], b[1]), (b[3], b[1]), (b[3], b[4]), (b[0], b[4])]):
                    drop.append(g); why["outside"] += 1
        dropped, derr = 0, None
        for i in range(0, len(drop), CHUNK):
            try:
                r = ac.t("DeleteElements", {"elements": ids(drop[i:i + CHUNK])}, 900)
                if isinstance(r, dict) and r.get("executionResults"):
                    dropped += ok_count(r)
                    derr = derr or first_err(r)
                else:
                    dropped += len(drop[i:i + CHUNK])
            except Exception as ex:
                say("FLAG %s: %d elements not deleted (%s)" % (nm, len(drop[i:i + CHUNK]), ex))
        if derr:
            say("FLAG %s: %d of %d deletes refused; first: %s" % (nm, len(drop) - dropped, len(drop), derr))
        dset = set(drop)
        keep = [g for g in new if g not in dset]
        nob = [g for g in keep if g not in bb and g not in subs]
        nob_t = {}
        for g in nob:
            nob_t[ty.get(g) or "?"] = nob_t.get(ty.get(g) or "?", 0) + 1
        say("%s: deleted %d (terrain %d, markers / cameras %d, outside the box %d); kept %d; parts that follow a parent "
            "%d; no box, kept: %d %s" % (nm, dropped, why["terrain"], why["markers"], why["outside"], len(keep),
                                        len(subs), len(nob), json.dumps(nob_t)[:200] if nob else ""))
        keep_m = [g for g in keep if g not in subs]     # layer moves: parents and plain elements
        # sublayers: "<Site> - <layer>" in folder <Site>
        new_l = sorted(set(idx_name.get(lay.get(g)) for g in keep) - {None})
        rows = [dict(name=u"%s - %s" % (nm, n), isHidden=src_state.get(n, (False, False))[0],
                     isLocked=False) for n in new_l]
        set_layers(ac, rows)
        L2 = layers(ac)
        tgt = dict((n, int(L2[u"%s - %s" % (nm, n)]["index"])) for n in new_l if u"%s - %s" % (nm, n) in L2)
        moved, lerr = 0, None
        items = [(g, tgt.get(idx_name.get(lay.get(g)))) for g in keep_m]
        items = [(g, t) for g, t in items if t is not None]
        for i in range(0, len(items), CHUNK):
            try:
                r = ac.t("SetDetailsOfElements", {"elementsWithDetails": [
                    {"elementId": {"guid": g}, "details": {"layerIndex": t}} for g, t in items[i:i + CHUNK]]}, 900)
                moved += ok_count(r)
                lerr = lerr or first_err(r)
            except Exception as ex:
                say("FLAG %s: layers not set on %d elements (%s)" % (nm, len(items[i:i + CHUNK]), ex))
        if moved < len(items):
            say("FLAG %s: %d of %d kept elements stay on their site layer (layer change refused); first: %s" % (
                nm, len(items) - moved, len(items), lerr))
        if ac.has("CreateAttributeFolders") and ac.has("MoveAttributesAndFolders") and tgt:
            try:
                ac.t("CreateAttributeFolders", {"attributeFolders": [{"attributeType": "Layer", "path": [nm]}]})
                aid = [{"attributeId": L2[u"%s - %s" % (nm, n)]["attributeId"]} for n in new_l
                       if L2.get(u"%s - %s" % (nm, n), {}).get("attributeId")]
                ac.t("MoveAttributesAndFolders", {"attributeIds": aid,
                                                  "targetFolder": {"attributeType": "Layer", "path": [nm]}})
            except Exception as ex:
                say("FLAG %s: layer folder not made (%s): the layers stay at the top, named '%s - ...'" % (nm, ex, nm))
        else:
            say("FLAG %s: this Tapir has no layer folder commands: the layers stay at the top, named '%s - ...'" % (nm, nm))
        # site layers back as they were: those this file had before keep their old state, new empty ones are hidden
        back = []
        for n in used:
            if n in L0:
                back.append(dict(name=n, isHidden=L0[n].get("isHidden", False), isLocked=L0[n].get("isLocked", False)))
            else:
                back.append(dict(name=n, isHidden=True, isLocked=False))
        set_layers(ac, back)
        total_keep += len(keep)
        all_keep += keep
        if bx:                             # height check: tops of kept slabs / meshes within 10 m of the building
            for g in keep:
                b = bb.get(g)
                if b and b[5] is not None and ty.get(g) in ("Slab", "Mesh") and \
                        b[0] < bx[2] + 10 and b[3] > bx[0] - 10 and b[1] < bx[3] + 10 and b[4] > bx[1] - 10:
                    near_z.append(b[5])
        say("%s: %d elements on %d layers in folder %s" % (nm, moved, len(tgt), nm))

    if was_sus is not None:
        suspend(ac, was_sus)
    alive = 0                              # v1.2: the kept site elements read back one by one
    for i in range(0, len(all_keep), CHUNK):
        try:
            r = ac.t("GetDetailsOfElements", {"elements": ids(all_keep[i:i + CHUNK])}, 900)
            alive += sum(1 for d in (r.get("detailsOfElements") or []) if isinstance(d, dict) and
                         (d.get("type") or d.get("layerIndex") is not None))
        except Exception as ex:
            say("FLAG read-back of %d kept elements failed (%s)" % (len(all_keep[i:i + CHUNK]), ex))
    say("%sread-back: %d of %d kept site elements are in the file" % (
        "FLAG " if alive < len(all_keep) else "", alive, len(all_keep)))
    if near_z:
        near_z.sort()
        med = near_z[len(near_z) // 2]
        say("%sground check: median top of %d site slabs / meshes round the building = %.2f m from story 0%s" % (
            "FLAG " if abs(med) > 1.0 else "", len(near_z), med,
            " (more than 1 m off: placement or story levels differ; tell Claude)" if abs(med) > 1.0 else ""))
    say("done: %d site elements in the %s box, %.0f s. Check it, then save. Undo (Ctrl+Z) takes back one merge "
        "per press." % (total_keep, node, time.time() - t0))
    sa = arg("--save-as")
    if sa:
        try:
            ac.t("SaveProject", {"projectPath": sa, "overwrite": False}, 3600)
            say("saved as %s (%.1f MB)" % (sa, os.path.getsize(sa) / 1e6 if os.path.isfile(sa) else -1))
        except Exception as ex:
            say("FLAG not saved as %s (%s): save it by hand (File > Save As)" % (sa, ex))
    try:
        os.makedirs(OUT, exist_ok=True)
        lf = os.path.join(OUT, "node_context_%s_%s.txt" % (key, time.strftime("%Y%m%d_%H%M%S")))
        open(lf, "w", encoding="utf-8").write("\n".join(LOG))
        print("log: %s" % lf)
    except Exception as ex:
        print("log not written (%s)" % ex)


if __name__ == "__main__":
    main()
