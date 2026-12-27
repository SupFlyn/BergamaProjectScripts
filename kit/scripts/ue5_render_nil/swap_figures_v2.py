# -*- coding: utf-8 -*-
"""Bergama: the hooded man rb_walk_m03 leaves all people lists (seen from behind he can be read as a woman with a headscarf).  v2, 25 Dec 2026.  Same places; backups *_people_before_hood.json."""
import json, os, shutil
I = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), *(("Assets",) if os.path.isdir(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Assets", "cached", "bergama_ue5")) else ()), "cached", "bergama_ue5", "ifc")
OUT, NEW = "rb_walk_m03", {("n6v122", "C7"): "rb_stand_m01", ("n6v122", "C7f"): "rb_stand_m01", ("n6v122", "C11"): "rb_walk_m04"}      # else rb_walk_m02 (bare head)
for key in ("hub", "begum_paved", "n6v122"):
    p = os.path.join(I, key + "_people.json")
    D = json.load(open(p, encoding="utf-8"))
    if not os.path.isfile(p.replace(".json", "_before_hood.json")):
        shutil.copy2(p, p.replace(".json", "_before_hood.json"))
    for v, L in D["views"].items():
        for q in L:
            if q["id"] == OUT:
                q["id"] = "rb_walk_m04" if (key, v) == ("hub", "T1") and q["y"] < -30 else NEW.get((key, v), "rb_walk_m02")
                if q["id"] == "rb_stand_m01":
                    q["why"] = "stands in the open way"
                print(key, v, q["id"], q["x"], q["y"], "now in the view:", sum(w["id"] == q["id"] for w in L))
    json.dump(D, open(p, "w", encoding="utf-8"), indent=1)
    assert not any(q["id"] == OUT for L in D["views"].values() for q in L)