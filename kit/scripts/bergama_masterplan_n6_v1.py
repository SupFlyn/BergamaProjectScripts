# -*- coding: utf-8 -*-
"""Bergama MASTERPLAN N6 v1 (23 Dec 2026): N6 v115 and its farm plots at Aras's pins, in the RECOLOURED COPY of his masterplan.

Aras, 23 Dec: "lets put the latest n6 building over here keep the public wing at the left hand side" (15:22 UTC), "we need to
carry the farmlands, greenhouses etc. that are in here next to the new n6 building aswell" (15:22), "keep those
farmland/greenhouse as close to n6 lab wing as we can" (15:23).
What it does, nothing else changes: the two old N6 buildings go, the v115 roof comes in at true scale, his own plots and
greenhouses move (same shapes, same size, same number), the ground of the old buildings becomes lawn.
Everything is in kit/Data/masterplan_n6_v1.json: "mirror" (the building the other way round, its open side stays at the river)
or "turn" (turned by 180 degrees, its open side looks away from the river).
Run:   py -3 bergama_masterplan_n6_v1.py --svg <recoloured svg> --out <file> [--option mirror|turn] [--draft]
       --draft also draws the old positions as thin dashed outlines (for the approval picture)
Works: the log ends "plots and greenhouses in = out" and gives every distance in metres.
"""
import json, math, os, sys, time
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


D = json.load(open(arg("--data", os.path.join(HERE, "..", "Data", "masterplan_n6_v1.json")), encoding="utf-8"))
EL = dict((e["key"], e) for e in json.load(open(os.path.join(HERE, "..", "Data", "element_pens_v7.json"), encoding="utf-8"))["elements"])
OPT = D["options"][arg("--option", D["option"])]
U = D["unit_m"]
NS = "{http://www.w3.org/2000/svg}"
BLACK, GREY, DECK = EL["proposed"]["line"], EL["edge"]["line"], EL["deck"]["fill"][0]


def site(x, y):
    """building metres (v115 axes) -> masterplan units"""
    a = math.radians(OPT["angle_deg"])
    u = -(x - OPT["anchor_local_m"][0]) / U
    v = (y - OPT["anchor_local_m"][1]) / U * (-1 if OPT["way"] == "mirror" else 1)
    return OPT["anchor_plan"][0] + u * math.cos(a) - v * math.sin(a), OPT["anchor_plan"][1] + u * math.sin(a) + v * math.cos(a)


def ring(pts):
    return " ".join("%.2f,%.2f" % site(*p) for p in pts)


def poly(parent, pts, fill, line=None, width=0.0, tag="polygon", dash=None, i=None):
    e = etree.SubElement(parent, NS + tag, points=pts, fill="#" + fill if fill else "none")
    if line:
        e.set("stroke", "#" + line)
        e.set("stroke-width", "%.3g" % width)
        e.set("stroke-linejoin", "miter")
    if dash:
        e.set("stroke-dasharray", dash)
    if i:
        e.set("id", i)
    return e


def main():
    t0 = time.time()
    root = etree.parse(arg("--svg"), etree.XMLParser(huge_tree=True)).getroot()
    ids = dict((e.get("id"), e) for e in root.iter() if isinstance(e.tag, str) and e.get("id"))
    # 1 the two old buildings go
    old = ids["aras"]
    print("old N6 pieces taken off: %d" % len(old))
    for e in list(old):
        old.remove(e)
    # 2 their ground becomes lawn, under everything that stands on the lawn
    g = etree.Element(NS + "g", id="n6_ground_of_the_old_buildings")
    for shade, r in D["old_ground_lawn"]:              # the lawn shade that lies around it
        poly(g, " ".join("%s,%s" % tuple(p) for p in r), shade)
    ids["yesil_alan"].addnext(g)
    # 3 his plots and greenhouses, moved as two blocks
    sera = ids["sera"]
    parts = [e for e in sera.iter() if isinstance(e.tag, str) and e is not sera and e.tag != NS + "g"]
    n_in, xs = len(parts), {}
    houses = etree.SubElement(old, NS + "g", id="n6_greenhouses_moved", transform="matrix(%s)" % " ".join("%.6f" % v for v in OPT["greenhouses_matrix"]))
    plots = etree.Element(NS + "g", id="n6_farm_plots_moved", transform="matrix(%s)" % " ".join("%.6f" % v for v in OPT["plots_matrix"]))
    for e, house in zip(parts, D["is_greenhouse"]):
        (houses if house == "1" else plots).append(e)
    sera.append(plots)
    n_out = len(houses) + len(plots)
    # 4 the building: terrace, roof, folds
    b = etree.SubElement(old, NS + "g", id="n6_v115_" + OPT["way"])
    for r in D["terraces_m"]:
        poly(b, ring(r), DECK, GREY, 0.10 / U)
    for r in D["roof_outline_m"]:
        poly(b, ring(r), "FFFFFF", BLACK, 0.18 / U)
    for p in D["roof_folds_m"]:
        poly(b, ring(p), None, GREY, 0.10 / U, "polyline")
    if "--draft" in sys.argv:
        q = etree.SubElement(old, NS + "g", id="n6_old_positions_draft_only")
        for r in D["old_positions"]:
            poly(q, " ".join("%s,%s" % tuple(p) for p in r), None, EL["marker"]["line"], 0.9, dash="4 3")
    etree.ElementTree(root).write(arg("--out"), encoding="utf-8", xml_declaration=True)
    print("plots and greenhouses in %d %s out %d" % (n_in, "=" if n_in == n_out else "FLAG not =", n_out))
    for k, v in OPT["measured_m"].items():
        print("%-62s %s" % (k, v))
    print("out %s, %.0f s" % (arg("--out"), time.time() - t0))


if __name__ == "__main__":
    main()
