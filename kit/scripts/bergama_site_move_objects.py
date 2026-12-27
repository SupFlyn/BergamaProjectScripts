"""Moves plants and furniture objects to their new height. Run: python bergama_site_move_objects.py SITE_objects24_changes.json PROJECTNAME [port]
Works when the last line says ALL RIGHT. Changes heights only; nothing is saved here."""
import json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import tapir_build as t
data = json.loads((HERE / sys.argv[1]).read_text(encoding="utf-8")); t.open_project(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 19723)
els = t.tapir("GetElementsByType", {"elementType": "Object"})["elements"]; guid = {}
for i in range(0, len(els), 500):
    for e, d in zip(els[i:i + 500], t.tapir("GetDetailsOfElements", {"elements": els[i:i + 500], "fields": ["id"]})["detailsOfElements"]):
        guid.setdefault(d.get("id"), []).append(e["elementId"]["guid"])
todo = [m for m in data["moves"] if len(guid.get(m["id"], [])) == 1]; bad = [(m["id"], "found", len(guid.get(m["id"], []))) for m in data["moves"] if len(guid.get(m["id"], [])) != 1]
for i in range(0, len(todo), 200):
    r = t.tapir("ModifyObjects", {"objectsWithDetails": [{"elementId": {"guid": guid[m["id"]][0]}, "coordinates": {k: m[k] for k in "xyz"}} for m in todo[i:i + 200]]})
    bad += [(m["id"], a.get("error")) for m, a in zip(todo[i:i + 200], r["executionResults"]) if not a.get("success")]
print("objects in file", len(els), "moved", len(data["moves"]) - len(bad), "of", len(data["moves"]), bad[:5]); print("ALL RIGHT" if not bad else "LOOK AT THE LINES ABOVE")
