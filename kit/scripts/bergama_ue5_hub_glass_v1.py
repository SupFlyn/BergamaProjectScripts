# -*- coding: utf-8 -*-
"""Bergama hub, outside pictures (h1, h2, h3).  v1, 25 Dec 2026.  Executed after bergama_ue5_hub_outside and the look scripts.
Glass mirrors as double glazing (8 % a face instead of 3), the rooms behind it a little brighter, hub railings in the light tone of the site railings (the hub file: steel + light gray paint), grey walls one step lighter."""
LOOKS["soft"]["glass"] = 1.0
_lux = LOOKS["soft"].get("room_lux_out")
if _lux:
    LOOKS["soft"]["room_lux_out"] = _lux * 1.8
RULES.insert(0, (r"RAILING", r"steel", "rail_warm"))
MAT["concrete"] = (MAT["concrete"][0], "F3F0EB", 0.85) + tuple(MAT["concrete"][3:])
log(u"hub glass v1: mirror share up, room light %s -> %s, railings rail_warm, grey walls lighter" % (_lux, LOOKS["soft"].get("room_lux_out")))
