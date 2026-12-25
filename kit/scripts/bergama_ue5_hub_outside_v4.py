# -*- coding: utf-8 -*-
"""Bergama: the hub from outside (sheet C-HUB): T1 title from the opposite bank, W1 west side, A2 foot of the ramp and entrance.  v4, 25 Dec 2026
Executed inside a job, after bergama_ue5_river_view_v1.py (bank grass, reeds of the site file only). Needs the files of bergama_ue5_river_banks_v2.py with the key hub_<site>.
Places found by sight lines against hub_final2, the ground and the trees of the site file: no place on the opposite bank shows the whole ramp, 9 - 10 of 16 points along it are the most."""
HUB_SITE = globals().get("HUB_SITE", "hub_river7")
SITE_OF["hub"] = HUB_SITE
_HV = {
    "T1": {"pos": (102.0, -88.0), "eye": 1.6, "to": (50.0, 0.0), "lens": 27.0, "shift": 0.15, "ev": {"soft": -0.40}, "why": "title picture: across the stream, ramp along the water front, sky free at the upper left"},
    "W1": {"pos": (-3.4, -1.4), "eye": 1.6, "to": (30.6, 7.6), "lens": 22.0, "shift": 0.14, "ev": {"soft": -0.30}, "why": "west side with the foot of the ramp behind the corner"},
    "A2": {"pos": (34.0, 3.8, 1.6), "to": (60.0, -0.6), "lens": 22.0, "shift": 0.12, "ev": {"soft": -0.20}, "why": "entrance terrace: foot of the ramp ahead, terrace edge and trees at the right"},
}
CAMS["hub"] = {k: v for k, v in _HV.items() if k in HUB_VIEWS}
_h = MAT["rock"][1]
MAT["rock_moss"] = (MAT["rock"][0], "6E7358", 0.62) + tuple(MAT["rock"][3:])      # foot of the stones at the water line
if "rock" in CONTRAST:
    CONTRAST["rock_moss"] = CONTRAST["rock"]
if "rock" in JOINT:
    JOINT["rock_moss"] = JOINT["rock"]
SITE_RULES.insert(0, (r"Boulder", r"moss", "rock_moss"))
LIGHT_CLOTHES = ("rb_walk_f02", "rb_walk_m01", "rb_walk_m03", "rb_walk_f01", "rb_walk_m04")      # the people on the ramp, so that they read across the stream
