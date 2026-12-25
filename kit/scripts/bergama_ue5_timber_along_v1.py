# -*- coding: utf-8 -*-
"""Bergama N6: the grain of the timber runs along level rails, door heads and window heads (mesh groups GRAIN-* of n6_grain_split_v1.py); same scan, colour and roughness as "timber".  v1, 25 Dec 2026.  Executed inside a job just before the picture starts."""
MAT["timber_along"] = tuple(MAT["timber"][:6]) + (1,) + tuple(MAT["timber"][7:])
CONTRAST["timber_along"] = CONTRAST.get("timber", 1.0)
RULES.insert(0, (r"GRAIN.*", r"wood", "timber_along"))