# -*- coding: utf-8 -*-
"""Bergama hub, outside pictures (h1, h2, h3).  v2, 25 Dec 2026 (v2: rooms a further step brighter, their light 3000 -> 3500 K, timber walls one step lighter and less orange).  Executed after bergama_ue5_hub_outside and the look scripts.
Glass mirrors as double glazing (8 % a face instead of 3), the rooms behind it a little brighter, hub railings in the light tone of the site railings (the hub file: steel + light gray paint), grey walls one step lighter."""
LOOKS["soft"]["glass"] = 1.0
_lux = LOOKS["soft"].get("room_lux_out")
if _lux:
    LOOKS["soft"]["room_lux_out"] = _lux * 2.3
LOOKS["soft"]["room_k_out"] = 3500.0
MAT["timber_wall"] = (MAT["timber"][0], "E6D3BA", 0.80) + tuple(MAT["timber"][3:])
for T_ in (CONTRAST, JOINT, PATCH):
    if "timber" in T_:
        T_["timber_wall"] = T_["timber"]
RULES.insert(0, (r"^WALL", r"pine", "timber_wall"))
RULES.insert(0, (r"RAILING", r"steel", "rail_warm"))
MAT["concrete"] = (MAT["concrete"][0], "F3F0EB", 0.85) + tuple(MAT["concrete"][3:])
log(u"hub glass v2: mirror share up, room light %s -> %s, railings rail_warm, grey walls lighter" % (_lux, LOOKS["soft"].get("room_lux_out")))
