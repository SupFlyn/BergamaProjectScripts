# -*- coding: utf-8 -*-
"""Outline of N6 (from the zone plan data) at the scale and place of masterplan 125 (same artboard and matrix as 124).

Writes an SVG with the artboard of the masterplan (paste in place in Illustrator) and a table with survey corners.
Place: turn and top right corner of the roof picture that Aras put into masterplan 124 (picture matrix below).
Outline = outer faces of the outside walls, plus the folded roof with its overhang as built (bergama_n6_building_v122.py).

python3 bergama_n6_masterplan_outline_v1.py [--data kit/Data/zone_plans_n6_v26.json] [--out folder]
"""
import argparse, json, math, os
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

ART = (7233.3553643, 1451.4573308)                                    # artboard of masterplan 124
M = (0.294267, -0.349519, -0.349519, -0.294267, 29777.7454, 32934.0166)  # SVG -> survey (E = a x + c y + e, N = b x + d y + f)
ROOF = [(8.0, -4.8), (90.6, -4.8), (90.6, -20.4), (121.0, -20.4), (121.0, 20.4), (8.0, 20.4)]   # roof edge of the Archicad model v122
FOLDS = [(33.0, -4.8), (63.0, -4.8), (84.0, -4.8), (99.0, -20.4), (108.0, -20.4)]               # fold lines: x, river end; all run to y 20.4
PIC = (4690.8965473, 471.1889236, 164.9703235)                        # his roof picture: corner, turn
CORNER = (117.0, 18.0)                                                # building point that goes on that corner
UNIT = math.hypot(M[0], M[1])                                         # metres per SVG unit
TURN = math.radians(PIC[2] - 180.0)
C, S = math.cos(TURN), math.sin(TURN)


def svg(x, y):
    """building metres (x along, y away from the river) -> SVG units"""
    dx, dy = (x - CORNER[0]) / UNIT, -(y - CORNER[1]) / UNIT
    return PIC[0] + C * dx - S * dy, PIC[1] + S * dx + C * dy


def survey(x, y):
    u, v = svg(x, y)
    return M[0] * u + M[2] * v + M[4], M[1] * u + M[3] * v + M[5]


def rings(g):
    g = g.simplify(0.001)
    for p in getattr(g, 'geoms', [g]):
        for r in [p.exterior] + list(p.interiors):
            yield list(r.coords)[:-1]


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', default=os.path.join(here, '..', 'Data', 'zone_plans_n6_v27.json'))
    ap.add_argument('--out', default='.')
    a = ap.parse_args()
    d = json.load(open(a.data, encoding='utf-8'))
    ver = os.path.splitext(os.path.basename(a.data))[0].rsplit('_', 1)[-1]
    un = lambda f: unary_union([box(*r) for q in d['rooms'] if q['floor'] == f for r in q['rects']])
    op = {(q['floor'], q['name']): box(*q['rect']) for q in d['open']}
    atrium = op[(0, 'Entrance atrium, open to the roof')]
    ground = unary_union([un(0), atrium])
    terr = [('cafe_roof_terrace', op[(1, 'Caf\u00e9 roof terrace')]), ('roof_terrace', op[(1, 'Roof terrace')]),
            ('main_terrace', op[(1, 'Main terrace')])]
    decks = [('gallery_deck', op[(1, 'Gallery deck')]), ('deck', op[(1, 'Deck')])]
    roofed = ground.union(un(1)).difference(unary_union([t for _, t in terr]))
    layers = [('river_terrace_ground', '#d9d3c6', 1, [op[(0, 'River terrace')]]),
              ('decks_first_floor', '#b99f86', 1, [g for _, g in decks]),
              ('roofed_part', '#7d6350', 1, [roofed]),
              ('terraces_first_floor', '#cdb9a2', 1, [t for _, t in terr]),
              ('entrance_atrium', '#a98f78', 1, [atrium])]
    os.makedirs(a.out, exist_ok=True)
    name = os.path.join(a.out, 'N6_outline_%s_masterplan125' % ver)
    pth = lambda g: ' '.join('M' + ' L'.join('%.4f,%.4f' % svg(*p) for p in r) + ' Z' for r in rings(g))
    with open(name + '.svg', 'w', encoding='utf-8') as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %.7f %.7f">\n<g id="N6_%s">\n' % (ART + (ver,)))
        for i, col, o, gs in layers:
            f.write('<g id="N6_%s" fill="%s" fill-opacity="%s">\n' % (i, col, o))
            for g in gs:
                f.write('<path fill-rule="evenodd" d="%s"/>\n' % pth(g))
            f.write('</g>\n')
        f.write('<g id="N6_wall_outline" fill="none" stroke="#2b2b2b" stroke-width=".6"><path d="%s"/></g>\n' % pth(ground))
        f.write('<g id="N6_roof" fill="#ffffff" stroke="#2b2b2b" stroke-width=".6"><path d="%s"/>\n' % pth(Polygon(ROOF)))
        f.write(''.join('<line x1="%.4f" y1="%.4f" x2="%.4f" y2="%.4f" stroke-width=".3"/>\n' % (svg(x, y) + svg(x, 20.4)) for x, y in FOLDS))
        f.write('</g>\n</g>\n</svg>\n')
    org = survey(0, 0)
    ang = math.degrees(math.atan2(survey(1, 0)[1] - org[1], survey(1, 0)[0] - org[0])) % 360
    x0, y0, x1, y1 = ground.bounds
    with open(name + '.md', 'w', encoding='utf-8') as f:
        f.write('# N6 outline, zone plan %s, on masterplan 125\nOuter faces of the walls; the roof edge has its own table. %.0f x %.0f m, ground floor inside this outline %.0f m2.\n' % (ver, x1 - x0, y1 - y0, ground.area))
        f.write('Place = turn and top right corner of the roof picture in masterplan 124. Calculated with the 124 matrix; not measured on site.\n\n')
        f.write('Building axes to survey: origin (0, 0) = E %.3f, N %.3f; x axis turned %.4f degrees counter-clockwise from east; not mirrored.\n' % (org + (ang,)))
        for t, gs in [('Walls, ground floor', [ground]), ('Roof edge with overhang', [Polygon(ROOF)]), ('River terrace', [layers[0][3][0]])] + [(n.replace('_', ' ').capitalize() + ' (+3.50)', [g]) for n, g in terr + decks]:
            f.write('\n## %s\n| x | y | E | N | SVG x | SVG y |\n|---|---|---|---|---|---|\n' % t)
            for g in gs:
                for k, r in enumerate(rings(g)):
                    if k:
                        f.write('| | | | | | |\n')
                    for p in r:
                        f.write('| %.2f | %.2f | %.3f | %.3f | %.3f | %.3f |\n' % (p + survey(*p) + svg(*p)))
        f.write('\nRoof fold lines: x = %s, each from the river eave to y 20.40.\n' % ', '.join('%.0f' % x for x, _ in FOLDS))
    print('RESULT ok: %s.svg + .md, %.0f x %.0f m, origin %.3f / %.3f, turn %.4f' % (name, x1 - x0, y1 - y0, org[0], org[1], ang))


if __name__ == '__main__':
    main()
