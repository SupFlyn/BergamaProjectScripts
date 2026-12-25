# -*- coding: utf-8 -*-
"""Bergama: Begum's inside pictures with the glass gallery railing (model begum_glass of prepare_glass_v1.py).  v1, 25 Dec 2026.
Executed in a job as the LAST set-up script, right before CFG.update(only=["begum_glass"], ...) and main().
Every table of the scripts that has a row for begum_paved gets the same row for begum_glass (cameras, site file, place, people rules); names of the new railing get their own materials."""
_done = []
for _n, _d in list(globals().items()):
    if isinstance(_d, dict) and not _n.startswith("__") and "begum_paved" in _d and "begum_glass" not in _d:
        _d["begum_glass"] = _d["begum_paved"]
        _done.append(_n)
MAT["green_edge"] = (None, "7FA893", 1.0, 1.0, 0.12, 0.0, 0, 0.0)      # narrow sides of the 15 mm panes, slightly green (drawing choice)
RULES[:0] = [(r"RAILING", r"edge green", "green_edge"), (r"RAILING", r"timber|wood", "timber"), (r"RAILING", r"stainless", "steel")]
log(u"%sbegum_glass: rows copied in %s" % ("" if {"CAMS", "SITE_OF", "PLACE", "ROT"} <= set(_done) else "FLAG a table is missing: ", sorted(_done)))
# the things on the hall's shelf (render v1.96 has them at 0.56, 1.06, 1.56 m): the boards of the shelf model lie at 0.41, 0.79, 1.16, 1.54 m
_up, _k = {0.56: 0.79, 1.06: 1.16, 1.56: 1.54}, 0
for _i, _q in enumerate(LIFE["begum_glass"]["in"]):
    if 14.3 < _q[2] < 15.6 and 14.3 < _q[3] < 14.5 and _q[4] in _up:
        LIFE["begum_glass"]["in"][_i] = tuple(_q[:4]) + (_up[_q[4]],) + tuple(_q[5:])
        _k += 1
log(u"%sthings on the shelf set on its boards: %d" % ("" if _k == 7 else "FLAG 7 expected: ", _k))