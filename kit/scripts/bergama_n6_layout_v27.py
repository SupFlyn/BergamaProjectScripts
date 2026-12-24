# -*- coding: utf-8 -*-
"""N6 rooms, doors, decks, rails and cores of zone plan v27 (25 Dec 2026), in the form of bergama_n6_building_v121.py.

One table for two users: bergama_n6_floor_plans_v1.py draws the 1:200 floor plans from it, the next building script takes it
over. x along the building (public wing left, laboratory right), y away from the river, metres; no mirror needed any more.
v24 = v23 without the court: education and public wing stand 12 m further right, against the laboratory (Aras 24 Dec 22:47 UTC
"lets get rid of this court", "merge two buildings together"); building 111 m long.
v25: the two farmer workshops are one room (Aras 24 Dec 22:56 UTC "merge two workshops").
v26: education facade to the river 30 m instead of 36, building 105 m long: workshop 9 m, lounge 6 m, roof terrace 6 m (Aras 23:01 UTC, card "6 m shorter").
v27: public core turned 90 degrees, stairs and lift open to the corridor, the store behind it opens to the room on its left (Aras 23:08 UTC
"turn that core 90degrees", "storage is opened to the room that is on the left hand side of the core"); on the ground floor that room is the
women's WC, so there the store is reached under the upper flight.
"""
WALL_IN, WALL_OUT = 0.20, 0.40
# thicker inside walls: floor, direction, line, from, to, low face, high face. Education / laboratory, Aras 24 Dec 22:53 UTC "a little bit
# thicker than regular inside walls for better insulation"; the 0.10 m goes to the laboratory rooms, stage and backstage keep their size
THICK = [(0, "v", 99, 0, 18, 98.90, 99.20)]
W = 1.6
LIFT, FLIGHT = 2.24, 2.0
BLANK = {"clsA": "E"}                                   # board wall without windows
X0, X1 = 12, 117
DIM_X = ([12, 35, 45, 57, 69, 75, 81, 87, 99, 108, 117], [12, 22, 33, 51, 57, 69, 75, 84, 93, 99, 108, 117])      # dimension lines, ground / first floor
DIM_Y = [-30, -18, -9, -2, 6, 12, 18]
# name, x0, y0, x1, y1 (first floor, outside)
DECKS = [("Caf\u00e9 roof terrace", 12, 0, 22, 18), ("Roof terrace", 93, 0, 99, 18), ("Gallery deck", 87, -3, 93, 0),
         ("Deck", 93, -10.5, 99, 0), ("Main terrace", 99, -30, 117, -18), ("Bridge", 57, 6, 69, 9)]
OUTSIDE = [("Entrance atrium", 57, 0, 69, 18), ("River terrace", 30, -3, 45, 0)]
VOIDS = [(57, 0, 69, 6), (57, 9, 69, 18)]                # first floor, over the entrance atrium
FOLDW = [(1, "v", 84.0, 9.0, 18.0)]
# stair round the lift: name, low corner of the lift shaft, open side, lift shaft, flight width
CORES = [("public", 52.70, 10.50, "S", 2.30, 1.60), ("education", 71.40, 11.66, "E", LIFT, FLIGHT), ("laboratory", 101.40, -6.34, "E", LIFT, FLIGHT)]
# guard rails; the roof terrace, the gallery deck and the deck by the laboratory are one level without a rail between them
RAILS = [("h", 18, 12, 22), ("v", 12, 0, 18), ("h", 0, 12, 22), ("h", 18, 93, 99),
         ("h", -3, 87, 93), ("v", 87, -3, 0), ("v", 93, -10.5, -3), ("v", 99, -30, -18), ("h", -30, 99, 117), ("v", 117, -30, -18),
         ("h", 6, 57, 69), ("h", 9, 57, 69), ("v", 99, -18, -10.5)]
OUTSEAT = [("caf\u00e9 terrace", 1, 12.4, 0.4, 21.6, 17.6, "terrace"), ("roof terrace", 1, 93.4, 0.4, 98.6, 17.6, "terrace"),
           ("main terrace", 1, 99.4, -29.6, 116.6, -18.4, "terrace")]


def layout(R):
    # ---------------------------------------------------------------- public wing, ground floor
    b = "public"
    R(b, 0, "exh", "Exhibition", 12, 0, 35, 18, "pub", "2.1", [("W", 9.0, W), ("S", 32.5, W)], kind="exh", win="high")
    R(b, 0, "xsto", "Exhibition store", 35, 0, 45, 6, "serv", "S", [("W", 3.0, W)], kind="store")
    R(b, 0, "pcor0", "Corridor", 35, 6, 57, 9, doors=[("W", 7.5, W), ("E", 7.5, 1.8)], grp="pub0", glass="E")
    R(b, 0, "phall", "Entrance hall", 45, 0, 57, 6, "pub", "1.1", grp="pub0", kind="recep", glass="SE")
    R(b, 0, "sec", "Security", 35, 9, 39, 11, "serv", "9.4", [("S", None, 0.9)], kind="guard")
    R(b, 0, "psto", "Storage", 35, 11, 39, 18, "serv", "S", [("W", 14.5, 1.2)], kind="store")
    R(b, 0, "faid", "First aid + baby room", 39, 9, 42, 18, "pub", "1.9", [("S", None, 0.9)], kind="aid")
    R(b, 0, "pwcM", "WC men", 42, 9, 46, 18, "serv", "1.10", [("S", None, 0.9)], kind="wc")
    R(b, 0, "pwcW", "WC women", 46, 9, 51, 18, "serv", "1.10", [("S", None, 0.9)], kind="wc")
    R(b, 0, "pst0", "Stair core", 51, 9, 57, 14.5, grp="pub0", kind="stair")
    R(b, 0, "psb0", "Storage", 51, 14.5, 57, 18, "serv", "S", [("S", 55.8, 0.9)], kind="store")
    # ---------------------------------------------------------------- education, ground floor
    b = "lab"
    R(b, 0, "info", "Info", 69, 3, 72, 6, "serv", "9.4", [("N", None, 0.9)], kind="guard")
    R(b, 0, "wst", "Workshop store", 72, 0, 75, 6, "serv", "S", [("N", None, W)], grp="wst", kind="store")
    R(b, 0, "wst2", "Workshop store", 69, 0, 72, 3, "serv", "S", grp="wst", kind="store", free=True)
    R(b, 0, "ecor0", "Corridor", 69, 6, 87, 9, doors=[("W", 7.5, 1.8)], grp="edu0", glass="W")
    R(b, 0, "est0", "Stair core", 69, 9, 75, 16, grp="edu0", kind="stair")
    R(b, 0, "esb0", "Storage", 69, 16, 75, 18, "serv", "S", [("S", 74.3, 0.9)], kind="store")
    R(b, 0, "wcM2", "WC men", 75, 0, 78, 6, "serv", "4.7/5.5", [("N", None, 0.9)], kind="wc")
    R(b, 0, "wcW2", "WC women", 78, 0, 81, 6, "serv", "4.7/5.5", [("N", None, 0.9)], kind="wc")
    R(b, 0, "foy", "Foyer + break lounge", 81, 0, 87, 6, "staff", "7.1/7.2", grp="edu0", kind="lounge", glass="S")
    R(b, 0, "wshop", "Farmer workshop", 75, 9, 84, 18, "teach", "4.6", [("S", 80, W)], kind="workshop", win="big")
    R(b, 0, "jan", "Janitor room", 84, 9, 87, 13, "serv", "7.4", [("S", None, 0.9)], kind="store")
    R(b, 0, "wst3", "Storage", 84, 13, 87, 18, "serv", "S", [("W", None, 1.0)], kind="store")
    R(b, 0, "seat", "Conference hall", 87, 6, 96, 18, "conf", "3.1", [("W", 7.5, W)], grp="conf", kind="hall", win="high")
    R(b, 0, "stage", "Stage", 96, 6, 99, 18, "conf", "3.2", grp="conf", kind="stage", win="none", free=True)
    R(b, 0, "chst", "Chair store", 87, 0, 90, 6, "conf", "3.3", [("N", None, W)], kind="store")
    R(b, 0, "tech", "Technical + control room", 90, 0, 94, 6, "conf", "3.4/9.4", [("N", None, 0.9)], kind="single")
    R(b, 0, "back", "Backstage", 94, 0, 99, 6, "conf", "", [("N", 98, 0.9)], kind="change")
    # ---------------------------------------------------------------- laboratory, ground floor
    R(b, 0, "hallG", "Entrance hall", 93, -18, 99, -9, doors=[("W", -13.5, 1.8)], grp="rcore0", glass="NWS", win="none")
    R(b, 0, "hall0", "Entrance hall", 99, -18, 105, -9, grp="rcore0", kind="foyer", win="none", free=True)
    R(b, 0, "cor0", "Corridor", 105, -24, 108, 12, grp="rcore0")
    R(b, 0, "pass", "Passage", 108, -14.5, 117, -12.5, doors=[("E", -13.5, W)], grp="rcore0")
    R(b, 0, "chW", "Changing room women", 99, -21, 105, -18, "staff", "7.5", [("E", None, 0.9)], kind="change")
    R(b, 0, "chM", "Changing room men", 99, -24, 105, -21, "staff", "7.5", [("E", None, 0.9)], kind="change")
    R(b, 0, "plant", "Plant room", 99, -30, 108, -24, "serv", "", [("N", 106.5, W)], kind="tech0")
    R(b, 0, "st0", "Stairs", 99, -9, 105, -2, grp="rcore0", kind="stair")
    R(b, 0, "wcM0", "WC men", 99, -2, 105, 2, "serv", "5.5", [("E", None, 0.9)], kind="wc")
    R(b, 0, "wcW0", "WC women", 99, 2, 105, 6, "serv", "5.5", [("E", None, 0.9)], kind="wc")
    R(b, 0, "chem", "Chemical store", 99, 6, 105, 9, "serv", "5.2", [("E", None, 1.0)], kind="store")
    R(b, 0, "ris0", "Riser + server room", 99, 9, 105, 12, "serv", "9.1", [("E", None, 0.9)], kind="tech0", win="none")
    R(b, 0, "samp", "Sample receiving + prep", 99, 12, 108, 18, "res", "5.2", [("S", 106.5, W)], kind="lab")
    R(b, 0, "labB", "Plant + seed lab", 108, -30, 117, -18, "res", "5.1", [("W", -21.0, W)], kind="lab")
    R(b, 0, "waste", "Waste store", 108, -18, 117, -14.5, "serv", "9.2", [("W", None, 1.0)], kind="waste")
    R(b, 0, "grow", "Growth chambers + seed suite", 108, -12.5, 117, -7, "res", "5.3/5.4", [("W", None, W)], kind="store")
    R(b, 0, "wash", "Wash-up + drying room", 108, -7, 117, -1, "res", "5.2", [("W", None, 1.0)], kind="lab")
    R(b, 0, "instr", "Instrument + balance room", 108, -1, 117, 5, "res", "5.2", [("W", None, 1.0)], kind="lab")
    R(b, 0, "labA", "Soil + water lab", 108, 5, 117, 18, "res", "5.1", [("W", 9.0, W)], kind="lab")
    # ---------------------------------------------------------------- public wing, first floor
    b = "public"
    R(b, 1, "cafe", "Caf\u00e9", 22, 0, 33, 18, "pub", "1.4", [("E", 7.5, W), ("W", 9.0, W)], kind="cafe", glass="WS")
    R(b, 1, "lib", "Library", 33, 0, 51, 6, "teach", "4.5", [("N", 41, 1.0)], kind="lib", win="big")
    R(b, 1, "libw", "Library working area", 33, 9, 51, 18, "teach", "4.5", [("S", 41, 1.0)], kind="study", win="big")
    R(b, 1, "lsto", "Storage", 51, 0, 57, 6, "serv", "S", [("N", None, 1.0)], kind="store")
    R(b, 1, "pcor1", "Corridor", 33, 6, 57, 9, doors=[("E", 7.5, W)], grp="pub1", glass="E")
    R(b, 1, "pst1", "Stair core", 51, 9, 57, 14.5, grp="pub1", kind="stair")
    R(b, 1, "psb1", "Store", 51, 14.5, 57, 18, "serv", "S", [("W", 16.2, 0.9)], kind="store")
    # ---------------------------------------------------------------- education, first floor
    b = "lab"
    R(b, 1, "ecor1", "Corridor", 69, 6, 93, 9, doors=[("W", 7.5, W), ("E", 7.5, W)], grp="edu1", glass="WE")
    R(b, 1, "tlab", "Teaching lab", 69, 0, 78, 6, "teach", "4.3", [("N", 72, 1.0)], kind="lab")
    R(b, 1, "prep", "Prep room", 78, 0, 81, 6, "teach", "4.4", [("W", None, 0.9)], kind="store")
    R(b, 1, "wcM3", "WC men", 81, 0, 84, 6, "serv", "4.7/5.5", [("N", None, 0.9)], kind="wc")
    R(b, 1, "wcW3", "WC women", 84, 0, 87, 6, "serv", "4.7/5.5", [("N", None, 0.9)], kind="wc")
    R(b, 1, "slng", "Study lounge", 87, 0, 93, 6, "teach", "4.5", [("S", 90, W)], grp="edu1", kind="lounge", glass="S")
    R(b, 1, "est1", "Stair core", 69, 9, 75, 16, grp="edu1", kind="stair")
    R(b, 1, "esb1", "Store", 69, 16, 75, 18, "serv", "S", [("S", 74.3, 0.9)], kind="store")
    R(b, 1, "clsB", "Classroom B", 75, 9, 84, 18, "teach", "4.1", [("S", 81, 1.0)], kind="class", win="big")
    R(b, 1, "clsA", "Classroom A", 84, 9, 93, 18, "teach", "4.1", [("S", 87, 1.0)], kind="class", win="big")
    # ---------------------------------------------------------------- laboratory, first floor
    R(b, 1, "void", "Void over the entrance hall", 93, -18, 99, -10.5, grp="lng", kind="void", glass="NWS", win="none")
    R(b, 1, "lngA", "Staff lounge + recreation", 99, -18, 117, -12, "staff", "7.1/7.2", [("S", 108.0, W)], grp="lng", kind="lounge", glass="S", win="big")
    R(b, 1, "lngB", "Staff lounge + recreation", 99, -12, 113, -9, "staff", "7.1/7.2", [("W", -9.75, 1.0)], grp="lng", win="big", free=True)
    R(b, 1, "kit", "Staff kitchen", 113, -12, 117, -9, "staff", "7.3", [("W", None, 0.9)], kind="kitchen", win="high")
    R(b, 1, "cor1", "Corridor", 105, -9, 108, 12, grp="lng")
    R(b, 1, "st1", "Stairs", 99, -9, 105, -2, grp="lng", kind="stair")
    R(b, 1, "wcM1", "WC men", 99, -2, 105, 2, "serv", "5.5", [("E", None, 0.9)], kind="wc")
    R(b, 1, "wcW1", "WC women", 99, 2, 105, 6, "serv", "5.5", [("E", None, 0.9)], kind="wc")
    R(b, 1, "dir", "Director", 99, 6, 105, 9, "off", "6.4", [("E", None, 0.9)], kind="single")
    R(b, 1, "lead", "Lead researchers' office", 99, 9, 105, 12, "off", "6.1", [("E", None, 0.9)], kind="single")
    R(b, 1, "osrv", "Office service + archive", 99, 12, 108, 18, "off", "6.12/6.13", [("S", 106.5, 1.0)], kind="store", win="std")
    R(b, 1, "meet", "Meeting room 1", 108, -9, 117, -3, "off", "6.11", [("W", None, 1.0)], kind="table")
    R(b, 1, "meet2", "Meeting room 2", 108, -3, 117, 3, "off", "6.11", [("W", None, 1.0)], kind="table")
    R(b, 1, "roff", "Research office", 108, 3, 117, 10.5, "off", "6.2", [("W", 9.0, 1.0)], kind="office")
    R(b, 1, "admin", "Administration", 108, 10.5, 117, 18, "off", "6.5-6.10", [("W", 11.2, 1.0)], kind="office")


def box_of(c):
    """footprint of a stair core: (x0, y0, x1, y1)"""
    _n, x, y, side, li, fw = c
    return (x - (0 if side == "W" else fw), y - (0 if side == "S" else fw), x + li + (0 if side == "E" else fw), y + li + fw)
