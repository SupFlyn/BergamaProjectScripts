# -*- coding: utf-8 -*-
"""Bergama Group 6: BEGUM STOOLS v1 (24 Dec 2026): the 16 bar stools of the scroll workshop G10 at a working height, in the RENDER MODEL only. Archicad file unchanged.
Measured in the file: seat 0.815 m, table top 0.75 m, underside of the table frame 0.62 m: the seat is 6.5 cm above the table, nobody can work there.
Rule: seat 0.46 m to a table of 0.76 m, size mark 6 of BS EN 1729-1 (as listed by a school furniture supplier, not read in the standard itself);
empty stools are pushed under the table (0.46 m is lower than the 0.62 m of its frame); stools with somebody on them stand at the seat height of that figure (0.459 to 0.501 m, the stool is adjustable) and are pulled out to 0.26 m from the table edge.
Reads and writes  cached/bergama_ue5/ifc/begum_paved.glb and begum_paved.rooms.json (first run keeps both as *_high_stools.*)
Run after bergama_ue5_begum_changes_v1.py (that one writes the model again from the file): python -X utf8 bergama_ue5_begum_stools_v1.py"""
import json
import os
import shutil
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bergama_ue5_library_shelves_v1 as L

KEY, HIGH, LOW, THICK, TUCK = "begum_paved", 0.815, 0.46, 0.05, 0.22     # m; TUCK = how far an empty stool goes under; THICK = the leather seat keeps its thickness
# stool of the file x, y -> new x, seat height, figure, looks to (deg from east)
SEATED = [(45.963, 26.285, 46.173, 0.459, "rb_table_m03", 180), (45.963, 28.685, 46.173, 0.495, "rb_table_f02", 180), (45.063, 28.685, 44.853, 0.465, "rb_table_m05", 0),
          (49.579, 26.285, 49.789, 0.471, "rb_table_m04", 180), (49.579, 28.685, 49.789, 0.501, "rb_table_f03", 180)]


def main():
    glb, rooms = os.path.join(L.IFC, KEY + ".glb"), os.path.join(L.IFC, KEY + ".rooms.json")
    J = json.load(open(rooms, encoding="utf-8"))
    S = [f for f in J["furniture"] if f["lib"] == "Bar Stool"]
    if len(S) != 16 or any(abs(f["size"][2] - HIGH) > 0.002 for f in S):
        raise SystemExit("FLAG not the 16 stools at %.3f m (already lowered?): nothing written" % HIGH)
    T = [t for t in J["furniture"] if t["lib"].startswith("Dining Table")]
    tuck = lambda f: TUCK if min(T, key=lambda t: np.hypot(t["at"][0] - f["at"][0], t["at"][1] - f["at"][1]))["at"][0] > f["at"][0] else -TUCK
    for p in (glb, rooms):
        shutil.copy2(p, p.replace(KEY, KEY + "_high_stools"))
    was, st = os.path.getsize(glb), os.stat(glb)
    g, bb = L.read(glb)
    n = 0
    for m in g["meshes"]:
        if not m["name"].startswith("FURN-Bar-Stool"):
            continue
        for q in m["primitives"]:
            ac = g["accessors"][q["attributes"]["POSITION"]]
            P = L.arr(g, bb, q["attributes"]["POSITION"]).copy()          # glTF: y up, z = south
            for f in S:
                hit = np.hypot(P[:, 0] - f["at"][0], -P[:, 2] - f["at"][1]) < 0.35
                new = next((s for s in SEATED if np.hypot(s[0] - f["at"][0], s[1] - f["at"][1]) < 0.02), None)
                h, z = new[3] if new else LOW, P[hit, 1]
                foot, top = 0.03, HIGH - THICK
                P[hit, 1] = np.where(z <= foot, z, np.where(z >= top - 0.002, z - HIGH + h, foot + (z - foot) * (h - THICK - foot) / (top - foot)))
                P[hit, 0] += new[2] - new[0] if new else tuck(f)
                n += int(hit.sum())
            at = g["bufferViews"][ac["bufferView"]].get("byteOffset", 0) + ac.get("byteOffset", 0)
            bb[at:at + P.nbytes] = P.astype("<f4").tobytes()
            ac["min"], ac["max"] = P.min(0).tolist(), P.max(0).tolist()
    if not n:
        raise SystemExit("FLAG no stool points found: nothing written")
    for f in S:
        new = next((s for s in SEATED if np.hypot(s[0] - f["at"][0], s[1] - f["at"][1]) < 0.02), None)
        f["size"][2] = new[3] if new else LOW
        f["at"][0] = new[2] if new else f["at"][0] + tuck(f)
    L.write(glb, g, bb)
    os.utime(glb, ns=(st.st_atime_ns, st.st_mtime_ns + 2000000000))      # two seconds later: Unreal reads it again, the lists made from the model still fit
    json.dump(J, open(rooms, "w", encoding="utf-8"), ensure_ascii=False)
    dj = os.path.join(L.IFC, KEY + "_doors.json")
    d = json.load(open(dj))
    if d["size"] == was:
        d["size"] = os.path.getsize(glb)
        json.dump(d, open(dj, "w"), indent=0)
    elif d["size"] != os.path.getsize(glb):
        print("FLAG door list belongs to another model: run bergama_ue5_doors_v1.py")
    print("16 stools lowered from %.3f to %.2f m, %d of them occupied and pulled out; %d points" % (HIGH, LOW, len(SEATED), n))


if __name__ == "__main__":
    main()
