# -*- coding: utf-8 -*-
"""Bergama: places round the outdoor furniture of a site model that plants must leave free -> cached/bergama_ue5/ifc/<key>_clear.json.  v1, 24 Dec 2026
python bergama_ue5_clear_spots_v1.py hub begum_slim n6v115b     read by bergama_ue5_render_v1_81.py (greens); 0.5 m cells, 0.9 m round every piece"""
import json, os, re, struct, sys
import numpy as np

IFC = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), *(("Assets",) if os.path.isdir(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "Assets", "cached", "bergama_ue5")) else ()), "cached", "bergama_ue5", "ifc")
if not os.path.isdir(IFC):
    IFC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), *(("Assets",) if os.path.isdir(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Assets", "cached", "bergama_ue5")) else ()), "cached", "bergama_ue5", "ifc")
for key in sys.argv[1:]:
    B = open(os.path.join(IFC, key + "_site_clean.glb"), "rb").read()
    n = struct.unpack("<I", B[12:16])[0]
    js, bd, cells, seen = json.loads(B[20:20 + n]), B[28 + n:], set(), []
    for m in js["meshes"]:
        if not re.search(r"Streetfurniture|Outdoor-Bench|BGA-Bench|Chair|Bench|Table|Play|Bicycle", m["name"]):
            continue
        seen.append(m["name"])
        for q in m["primitives"]:
            a = js["accessors"][q["attributes"]["POSITION"]]
            v = js["bufferViews"][a["bufferView"]]
            P = np.frombuffer(bd, "<f4", a["count"] * 3, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, 3)
            cells |= set(map(tuple, np.unique(np.floor(np.c_[P[:, 0], -P[:, 2]] / 0.5).astype(int), axis=0).tolist()))
    out = {(i + a, j + b) for i, j in cells for a in range(-2, 3) for b in range(-2, 3) if a * a + b * b <= 4}
    json.dump({"cell": 0.5, "cells": sorted(out), "from": seen}, open(os.path.join(IFC, key + "_clear.json"), "w"))
    print("%s: %d furniture meshes, %.0f m2 kept free of plants" % (key, len(seen), len(out) * 0.25))
    if not seen:
        print("FLAG %s: no outdoor furniture found" % key)
