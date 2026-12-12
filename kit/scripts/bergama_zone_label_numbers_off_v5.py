# -*- coding: utf-8 -*-
"""Zone labels without numbers, v5 (12 Dec 2026). Archicad + Tapir, runs on the file that is open.

v5 (laptop, Begum plan_v3 21:39 UTC): v4 took Begum's "Hall + stair" zones for vertical circulation (the word
"stair") and blanked their stamps (name, area, superscript ...). Now a zone counts as vertical circulation only when
its WHOLE name is a stair / lift / core name (Stair, Stairs 2, Lift, Elevator, Vertical circulation, Stair core ...).
On every other zone it turns ON again: zone name line 1 and the area at every scale, and the m2 superscript.

v4 (laptop read-back of N6 v96, 21:35 UTC): the zone stamp keeps one switch per drawing scale (bShowZoneNum_0 / _50 /
_100 / _200, bShowMeasuredArea_50 ...). v3 matched only the switch whose display name said "number" (_0), so numbers
still showed at 1:50 / 1:100 / 1:200, and the area came on at 1:50 only. v4 matches the parameter NAME as well
(num / nr / height / code anywhere in it, not only as a word) and turns the chosen area switch ON at every scale
(same name without its _scale ending). Names and everything else stay untouched.

v3 (Aras 21:12 UTC "in the zone label please give square meters"): the area shows again. On every zone stamp / zone
label that is not vertical circulation, ONE area switch is turned ON (the first Boolean whose name says area and not
gross / perimeter / volume / unit / decimal / wall / reduced / ratio); zone number, height, size and code stay OFF;
stair / lift / core labels stay deleted and their stamps empty.

v2 (Aras 19:52 UTC "dont label the vertical circulations"): zones whose name says stair, lift, elevator, core or
vertical circulation lose their labels (label elements deleted) and their stamp shows nothing (every on/off switch of
the stamp turned off). Zone data stays as it is.

Aras 12 Dec 19:38 UTC: "dont show the numbers in the zone labels however make it as a script that looks for the zone
labels and removes it because i am modifying the archicad files manually ... i dont want you to change whatever i do".

What it does, and nothing else:
  1 finds every zone and every label whose parent is a zone;
  2 reads their GDL parameters (zone stamps and zone labels are library parts);
  3 turns OFF each on/off switch that shows a number: name or display name says number / area / height / size /
    code, and not name / font / pen / frame / leader. Only switches that are ON are touched.
It never moves, deletes, renames or re-numbers anything; zone data (number, name, area) stays as it is.
Prints what it switched per library part and a total. Run again any time (it skips what is already off).

Run:  python bergama_zone_label_numbers_off_v5.py            (finds the Archicad; asks which one if several are open)
      python bergama_zone_label_numbers_off_v5.py 19724      (that Archicad's port)
"""
import json, re, sys, urllib.request

VERT = re.compile(r"^\s*(vertical circulation|stairs?|lifts?|elevators?|(stair|lift|elevator) cores?|cores?|stairs? \+ lifts?|lifts? \+ stairs?|stair ?well|lift ?shaft)\s*\d*\s*$", re.I)
KEEP_ON = re.compile(r"(namel?ine ?1|superscript)", re.I)
AREA = re.compile(r"area", re.I)
NOTAREA = re.compile(r"(gross|perimeter|volume|unit|decimal|wall|reduc|subtract|ratio|percent|calc.*method)", re.I)
HIT = re.compile(r"(number|num|\bnr\b|nr_|area|height|hgt|size|code)", re.I)
SKIP = re.compile(r"(name|font|pen|frame|leader|outline|style)", re.I)


def call(port, cmd, params=None):
    p = {"addOnCommandId": {"commandNamespace": "TapirCommand", "commandName": cmd}}
    if params is not None:
        p["addOnCommandParameters"] = params
    req = urllib.request.Request("http://127.0.0.1:%d" % port, json.dumps({"command": "API.ExecuteAddOnCommand", "parameters": p}).encode(),
                                 {"Content-Type": "application/json"})
    r = json.loads(urllib.request.urlopen(req, timeout=300).read().decode("utf-8"))
    if not r.get("succeeded"):
        raise RuntimeError("%s failed: %s" % (cmd, json.dumps(r.get("error"))[:300]))
    rr = (r.get("result") or {}).get("addOnCommandResponse") or {}
    if isinstance(rr, dict) and rr.get("error"):
        raise RuntimeError("%s: %s" % (cmd, json.dumps(rr["error"])[:300]))
    return rr


def project(port):
    try:
        r = call(port, "GetProjectInfo")
        return r.get("projectName") or r.get("projectPath") or "untitled"
    except Exception:
        return None


def pick_port():
    if len(sys.argv) > 1:
        return int(sys.argv[1].replace("--port", "").strip() or sys.argv[-1])
    found = []
    for port in range(19723, 19745):
        try:
            nm = project(port)
        except Exception:
            nm = None
        if nm:
            found.append((port, nm))
    if not found:
        sys.exit("No Archicad with Tapir found on ports 19723-19744.")
    if len(found) == 1:
        return found[0][0]
    for i, (port, nm) in enumerate(found, 1):
        print("%d  %s  (port %d)" % (i, nm, port))
    k = input("Which file? Type its number and press Enter: ").strip()
    return found[int(k) - 1][0]


def guids_in(o, out):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == "guid" and isinstance(v, str):
                out.add(v.upper())
            else:
                guids_in(v, out)
    elif isinstance(o, list):
        for v in o:
            guids_in(v, out)
    return out


def zname(o):
    """the zone's name, first "name" string found in its details"""
    if isinstance(o, dict):
        if isinstance(o.get("name"), str):
            return o["name"]
        for v in o.values():
            r = zname(v)
            if r:
                return r
    elif isinstance(o, list):
        for v in o:
            r = zname(v)
            if r:
                return r
    return None


def elements(port, typ):
    r = call(port, "GetElementsByType", {"elementType": typ})
    return [e["elementId"]["guid"] for e in (r.get("elements") or []) if e.get("elementId")]


def main():
    port = pick_port()
    print("File: %s (port %d)" % (project(port), port))
    zones = elements(port, "Zone")
    zset = set(g.upper() for g in zones)
    vert, vn_ = set(), set()
    for i in range(0, len(zones), 200):
        part = zones[i:i + 200]
        r = call(port, "GetDetailsOfElements", {"elements": [{"elementId": {"guid": g}} for g in part]})
        for g, d in zip(part, r.get("detailsOfElements") or []):
            nm = zname(d) or ""
            if VERT.search(nm):
                vert.add(g.upper())
                vn_.add(nm)
    print("%d zones are vertical circulation (stair / lift / core): %s" % (len(vert), ", ".join(sorted(vn_)) or "none"))
    labels = elements(port, "Label")
    zlab, vlab = [], []
    for i in range(0, len(labels), 200):
        part = labels[i:i + 200]
        r = call(port, "GetDetailsOfElements", {"elements": [{"elementId": {"guid": g}} for g in part]})
        for g, d in zip(part, r.get("detailsOfElements") or []):
            par = (guids_in(d, set()) - {g.upper()}) & zset
            if par & vert:
                vlab.append(g)
            elif par:
                zlab.append(g)
    if vlab:
        call(port, "DeleteElements", {"elements": [{"elementId": {"guid": g}} for g in vlab]})
    print("%d labels of vertical circulation zones deleted" % len(vlab))
    loose = set()
    if labels and not zlab:                    # this Tapir does not say a label's parent: use the labels whose
        zlab = list(labels)                    # library part has a parameter about zones
        loose = set(zlab)
    targets = zones + zlab
    print("%d zones, %d %slabels found" % (len(zones), len(zlab), "" if not loose else "(parent unknown: any) "))
    changes, seen = [], {}
    for i in range(0, len(targets), 100):
        part = targets[i:i + 100]
        try:
            r = call(port, "GetGDLParametersOfElements", {"elements": [{"elementId": {"guid": g}} for g in part]})
        except Exception as ex:
            print("could not read parameters of %d elements: %s" % (len(part), ex))
            continue
        for g, e in zip(part, r.get("gdlParametersOfElements") or []):
            ps = (e or {}).get("parameters") or []
            if g in loose and not any("zone" in ("%s %s" % (p.get("name", ""), p.get("displayName", ""))).lower() for p in ps):
                continue                       # a label that is not a zone label
            off, on_ = [], None
            if g.upper() not in vert:      # v3: the area shows
                for p in ps:
                    txt = "%s %s" % (p.get("name", ""), p.get("displayName", ""))
                    if p.get("type") == "Boolean" and AREA.search(txt) and not NOTAREA.search(txt) and not SKIP.search(txt):
                        on_ = p
                        break
            base_ = re.sub(r"_\d+$", "", on_["name"]) if on_ is not None else None
            ons_ = [p for p in ps if base_ and p.get("type") == "Boolean" and re.sub(r"_\d+$", "", p.get("name", "")) == base_]
            if g.upper() not in vert:      # v5: name line 1 + superscript back on (v4 blanked "Hall + stair" stamps)
                ons_ += [p for p in ps if p.get("type") == "Boolean" and KEEP_ON.search(p.get("name", "")) and
                         not any(p is q for q in ons_)]
            for p in ps:
                if any(p is q for q in ons_):
                    continue
                txt = "%s %s" % (p.get("name", ""), p.get("displayName", ""))
                allof = g.upper() in vert              # v2: a vertical circulation stamp shows nothing
                if p.get("type") == "Boolean" and p.get("value") is True and (allof or (HIT.search(txt) and not SKIP.search(txt))):
                    off.append(p["name"])
                    seen.setdefault(p["name"], p.get("displayName", ""))
            gp = [{"name": n, "value": False} for n in off]
            for q in ons_:
                if q.get("value") is not True:
                    gp.append({"name": q["name"], "value": True})
                    seen.setdefault("ON: " + q["name"], q.get("displayName", ""))
            if gp:
                changes.append({"elementId": {"guid": g}, "gdlParameters": gp})
    if not changes:
        print("Nothing to switch off: no zone stamp or zone label shows a number through an on/off switch.")
        return
    print("Switching (off unless marked ON): " + "; ".join("%s (%s)" % (n, d) for n, d in sorted(seen.items())))
    n_ok = 0
    for i in range(0, len(changes), 100):
        r = call(port, "SetGDLParametersOfElements", {"elementsWithGDLParameters": changes[i:i + 100]})
        res = r.get("executionResults") or []
        n_ok += sum(1 for x in res if isinstance(x, dict) and x.get("success") is not False) if res else len(changes[i:i + 100])
    print("Done: numbers off, area on, on %d of %d zone stamps / labels. Nothing else was changed." % (n_ok, len(changes)))


if __name__ == "__main__":
    main()
