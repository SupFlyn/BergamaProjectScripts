# -*- coding: utf-8 -*-
"""Bergama: books before the seated readers of a reading room (24 Dec 2026). Reads only; writes ifc/<key>_books.json for the render script.
Only before people who sit at a table; empty tables stay bare. A book lies where no hand, arm or other book is. Additions, not in Archicad.
Run: python bergama_ue5_reading_books_v1.py hub I4"""
import csv
import json
import math
import os
import random
import sys

import numpy as np

import bergama_ue5_people_v4 as P

OPEN, PILE, GAP = (0.38, 0.25), (0.24, 0.17), 0.025          # sizes along and across the table edge, m


def main(key, view):
    L = json.load(open(os.path.join(P.IFC, key + "_people.json"), encoding="utf-8"))["views"][view]
    F = json.load(open(os.path.join(P.IFC, key + ".rooms.json"), encoding="utf-8"))["furniture"]
    hips = {r["id"]: float(r["hip_joint_height_m"] or 0) for r in csv.DictReader(open(os.path.join(P.PPL, "people.csv"), encoding="utf-8-sig"))}
    tabs, sit = [f for f in F if P.TABLE.match(f["lib"])], [q for q in L if q["on"] not in ("floor", "ground") and "Office" not in q["on"]]
    body = {q["id"]: P.place(P.figure(q["id"], hips[q["id"]])["V"], q["x"], q["y"], q["z"], q["face"]) for q in sit}
    rnd, out, used = random.Random(24), [], []
    for n, q in enumerate(sit):
        t = min(tabs, key=lambda t: math.hypot(t["at"][0] - q["x"], t["at"][1] - q["y"]) + 9 * abs(t["z"] - q["z"]))
        top, a = t["z"] + t["size"][2], math.radians(q["face"])
        if math.hypot(t["at"][0] - q["x"], t["at"][1] - q["y"]) > 1.35:
            continue
        ta, V = math.radians(t["turn"]), np.vstack(list(body.values()))
        V = V[(V[:, 2] > top - 0.01) & (V[:, 2] < top + 0.16)]
        best = None
        for kind, (w, d) in (("open", OPEN), ("pile", PILE)) if n % 3 != 1 else (("pile", PILE),):
            for f in np.arange(0.30, 0.85, 0.02):
                for s in np.arange(-0.44, 0.45, 0.04):
                    x, y = q["x"] + f * math.cos(a) + s * math.sin(a), q["y"] + f * math.sin(a) - s * math.cos(a)
                    c = [(x + u * w / 2 * math.sin(a) + v * d / 2 * math.cos(a) - t["at"][0], y - u * w / 2 * math.cos(a) + v * d / 2 * math.sin(a) - t["at"][1]) for u in (-1, 1) for v in (-1, 1)]
                    if any(abs(i * math.cos(ta) + j * math.sin(ta)) > t["size"][0] / 2 - 0.02 or abs(-i * math.sin(ta) + j * math.cos(ta)) > t["size"][1] / 2 - 0.02 for i, j in c):
                        continue
                    r = V[:, :2] - (x, y)
                    fwd, sid = r[:, 0] * math.cos(a) + r[:, 1] * math.sin(a), r[:, 0] * math.sin(a) - r[:, 1] * math.cos(a)
                    if ((abs(fwd) < d / 2 + GAP) & (abs(sid) < w / 2 + GAP)).any() or any(math.hypot(x - i, y - j) < (w + k) / 2 + GAP for i, j, k in used):
                        continue
                    cost = abs(s) * 1.4 + abs(f - 0.45)
                    if best is None or cost < best[0]:
                        best = (cost, kind, x, y, w)
            if best:
                break
        if not best:
            print("   %s: no free place, no book" % q["id"])
            continue
        _c, kind, x, y, w = best
        used.append((x, y, w))
        out.append({"kind": kind, "x": round(x, 3), "y": round(y, 3), "z": round(top, 3), "face": round(q["face"] + rnd.uniform(-7, 7) * (kind == "pile"), 1), "n": rnd.randint(1, 3), "for": q["id"]})
        print("%s %s: %s for %s at %.2f, %.2f, table top %.3f, %.2f m from the hips" % (key, view, kind, q["id"], x, y, top, math.hypot(x - q["x"], y - q["y"])))
    json.dump({"view": view, "books": out}, open(os.path.join(P.IFC, key + "_books.json"), "w"))


if __name__ == "__main__":
    main(*(sys.argv[1:] or ["hub", "I4"]))
