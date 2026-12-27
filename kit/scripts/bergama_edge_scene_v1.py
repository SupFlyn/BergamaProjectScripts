# -*- coding: utf-8 -*-
"""Bergama: stream edge section blocks, scene of one block (called by bergama_edge_blocks_v1.py block NAME; run with cached/edge_blocks/venv).
v1, 23 Dec 2026 (people act as the place is used: parked bicycles, dogs on a leash, sitters on real seat edges, nobody on the cycle path)
From the Archicad files: every surface, the cut faces, the water. Added here (each on the additions list of the picture): people, bags, bicycle, dog,
grass blades, shrubs, reeds and trees that the block does not hold in Archicad, loose stones, fallen leaves.
Writes cached/edge_blocks/<block>/ : *.glb (local block frame, metres), scene.json (camera, light, plants, label points)."""
import collections, json, math, os, pickle, random, struct
import numpy as np
import trimesh
from scipy import ndimage
import bergama_edge_geo_v1 as G
import bergama_meadow_kit_v1 as MK
import bergama_people_kit_v1 as PK

WORK = G.WORK
S2 = 2 ** -0.5
SKIN, HAIR = ("C99A7B", "B98466", "D9AE90"), ("2A221D", "4A3526", "6B6259", "7A5C3C")
TOPS = ("8C9A93", "5C7A86", "B9A58A", "8B4A45", "D8CFC0", "70754C", "46525B", "C9B6AE", "A2B6B5", "6E7F8A")      # muted, near the project palette
LEGS = ("3B4250", "5B6470", "8A7D6B", "2F3336", "A79B88", "4C5A63")
# people and things of each block: x = towards the water, y = along the bank (m, block frame); head = direction of view in degrees (0 = towards the water)
SCENE = {
    "b1_seating_steps": dict(
        sit=[  # figure, x of the seat edge, y, turn, height factor, colours (top, legs, skin, hair)
            ("Man Sitting 02", 1.32, -5.3, 14, 1.0, (1, 0, 0, 1)), ("Woman Sitting", 1.32, -4.45, -16, 1.0, (4, 3, 2, 0)),
            ("Man Sitting 01", 0.42, 4.6, -8, 1.0, (5, 2, 1, 0)), ("Woman Sitting", 0.42, -9.3, 10, 0.99, (3, 1, 0, 3)),
            ("Woman Sitting", 2.22, 6.7, -12, 1.0, (8, 5, 1, 1)), ("Man Sitting 02", 2.22, 7.45, 16, 0.72, (7, 0, 0, 2)),
            ("Man Sitting 02", 0.42, 9.6, -20, 0.99, (6, 4, 2, 2)), ("Man Sitting 01", 2.22, -8.1, 6, 1.0, (9, 3, 0, 3)),
            # on the lowest row, feet at the water (Aras 24 Dec: "one more step please that shows in people can interact with the water")
            ("Woman Sitting", 3.12, -3.3, 12, 1.0, (2, 0, 1, 3)), ("Woman Sitting", 3.12, -2.55, -14, 1.0, (0, 4, 0, 1)), ("Man Sitting 02", 3.12, 3.7, 10, 1.0, (5, 0, 1, 0)),
            ("Man Sitting 01", 3.12, 4.45, -12, 0.72, (1, 2, 1, 2)), ("Man Sitting 01", 3.12, -9.7, -10, 1.0, (8, 1, 2, 1)), ("Woman Sitting", 3.12, 10.2, 8, 1.0, (6, 3, 0, 0))],
        stand=[  # figure, x, y, head, height m, colours
            ("Man Walking", -8.75, -3.1, 90, 1.80, (2, 0, 0, 0)), ("Woman Walking", -8.1, 7.6, -98, 1.68, (7, 1, 2, 3)),
            ("Man Hands in Pockets", -3.55, 1.0, 62, 1.78, (6, 2, 1, 1)), ("Woman Waiting", -2.95, 2.0, -118, 1.66, (0, 3, 0, 0)),
            ("Woman Hurrying", -5.2, -8.6, 74, 1.70, (3, 5, 1, 1)), ("Man Walking", -2.1, 9.6, -28, 1.76, (1, 4, 0, 2)), ("Woman Walking", -2.45, 8.95, -28, 1.12, (4, 0, 2, 3)),
            ("Man Walking", -2.9, 5.2, 14, 1.18, (7, 0, 1, 3)), ("Man Waiting", -9.2, -9.6, 96, 1.79, (9, 3, 1, 0)), ("Woman Waiting", -9.3, -8.7, -84, 1.67, (4, 5, 2, 1)),
            ("Woman@squat", 2.76, 5.35, -8, 0.88, (3, 0, 1, 2))],                                  # child on the lowest row, looks at the ducks
        bike=[(-10.93, 1.2, 96, 9, "8B4A45"), (-10.28, -6.0, -84, 9, "5C7A86")],                      # parked along the kerb: x, y, head, lean in degrees, colour
        dog=[(-7.45, 6.9, -95, 1.0, "9A7B58")],
        bag=[(0.05, -8.75, 20, "8B6A4A"), (0.85, -3.65, -15, "46525B"), (1.75, -7.4, 35, "B9A58A"), (0.05, 5.35, 8, "70754C")],
        rug=[(0.9, -4.9, 2, 2.0, 0.72, "8B4A45"), (1.78, 7.05, 0, 1.7, 0.7, "C9B08A")],
        cup=[(1.02, -4.9), (0.12, 5.05), (1.85, 6.25)],
        book=[(0.14, 5.7, 25), (0.95, -5.95, -20)],
        chair=[  # figure or None, x, y, turn, colours, chair colour: movable chairs, person seated on it
            ("Woman Sitting", -4.35, -3.85, 78, (0, 2, 0, 1), "B99C7C"), ("Man Sitting 02", -4.2, -2.35, -84, (6, 4, 1, 2), "B99C7C"), (None, -5.05, -3.05, 8, None, "B99C7C"),
            ("Man Sitting 01", -4.3, 6.35, 96, (3, 0, 2, 2), "B99C7C"), (None, -4.2, 7.95, -70, None, "B99C7C")],
        table=[(-4.3, -3.1), (-4.25, 7.15)],
        bench=[(-5.1, -10.1, 0, 1.8), (-5.6, 3.9, 0, 1.8)],                                       # x, y, turn, length m (timber, movable)
        on_bench=[("Woman Sitting", -4.88, -10.5, 6, (9, 1, 2, 0)), ("Man Sitting 02", -5.38, 4.3, -12, (2, 5, 0, 3))],
        ball=[(-2.35, 5.35, "C69666")],
        pigeon=[(-2.6, -2.2, 9, 1.0), (-1.9, 3.9, 6, 0.8)],                                       # x, y, how many, radius m
        duck=[(7.2, -5.2, 30, 1), (7.9, -4.7, 48, 0), (6.7, -4.4, 12, 0), (8.4, 3.6, -150, 1), (7.7, 4.3, -128, 0), (10.0, -9.2, 100, 1), (4.5, 3.3, 172, 1), (4.9, 4.3, -168, 0), (4.4, 5.2, -150, 0)],
        boat=[(3.75, 6.2, 20), (4.15, 6.9, -35)],   # x, y, head, 1 = green-headed
        float_leaves=90,
        tree=[("tamarisk", -11.5, -8.6, 4.8), ("ash", -11.6, -1.2, 7.4)],
        reeds=[(3.1, 10.1, 1.1, 0.95, 16), (4.6, 11.1, 0.9, 0.7, 10), (8.3, 11.2, 1.7, 0.75, 20), (11.1, 10.0, 0.8, 1.5, 14), (11.3, -2.6, 0.55, 1.3, 9)],                            # x, y, half width x, half width y, clumps
        labels=[("seating_steps", 0.85, -10.6, "stone seating step, top %.2f"), ("stair", 0.4, 0.88, "stair 9 x 15 cm"), ("terrace", -4.2, -10.6, "stone terrace"),
                ("promenade", -8.6, 3.0, "promenade, quay paving"), ("planting", -11.6, -4.6, "green strip with kerb"), ("water_level", 7.0, -12.0, "winter water %.2f"),
                ("river_bed", 12.0, 2.0, "river bed, concrete %.2f"), ("wall_foot", 2.35, -12.0, "foot of the lowest step")],
        sun=(0.45, -1.0, 44.0)),                                                                   # horizontal direction towards the sun (block frame), height in degrees
}

EMPTY = dict(sit=[], stand=[], sun=(0.45, -1.0, 44.0))
# the other blocks: "auto" = how many of each thing (up = so many walkers above this level: on the bridge); the places are found by the script on the modelled surfaces (same places in every run); "labels" as above
SUN = (0.45, -1.0, 44.0)                                 # over the water: the banks face the light (behind them they were in grazing light and dark)
SCENE.update({
    "d2_high_seating": dict(auto=dict(squat=1, sit=16, walk=5, pair=2, bike=1, bench=1, table=1, dog=1, pigeon=1, duck=5, heron=1, boulder=7, reed=4, leaves=70), tree=[("tamarisk", -11.4, -11.0, 4.2)], sun=SUN),
    "a_low_terrace": dict(damp=1.6, bank="mixed_green", foot=0.35, auto=dict(squat=1, sit=5, walk=9, up=(5, 70.15), pair=2, bike=2, bench=2, table=2, dog=1, pigeon=1, duck=3, heron=1, boulder=4, reed=5, leaves=40), tree=[("tamarisk", -10.8, -9.8, 4.8), ("tamarisk", -11.0, -3.9, 5.2), ("willow", -9.9, 4.6, 7.2)], sun=SUN),
    "c1_quay_promenade": dict(auto=dict(deck=1, sit=5, walk=5, pair=2, bike=2, table=3, dog=1, pigeon=1, duck=4, heron=1, reed=5, leaves=50), tree=[("tamarisk", -10.7, -10.6, 4.6), ("tamarisk", -10.8, -6.3, 4.8), ("willow", -10.6, 8.6, 7.0)], sun=SUN),
    "j_road_wall": dict(bank="none", auto=dict(picnic=1, picnic_at=(-2.6, 2.8), ride=3, lean=0, duck_at=[(-0.6683, -7.2806, 137.15, 0), (0.6595, -7.7482, 132.9, 1), (0.8584, -9.0233, 142.68, 0), (-0.262, -10.1919, 128.69, 1), (1.4635, -10.221, 104.36, 0)], heron_at=[(-3.3919, -10.3218, 8.25)], street=6, street_up=-0.05, car_at=0.0, car=(-7.75, -3.5, 90), duck=5, heron=1, leaves=70), tree=[], own=[("tamarisk", 6.5, 1.9), ("tamarisk", 11.9, 2.3), ("willow", 3.2, 2.6)], sun=SUN),
    "d1_gravel_promenade": dict(auto=dict(walk=7, pair=2, bike=3, bench=2, dog=1, pigeon=1, duck=5, heron=1, boulder=10, reed=6, leaves=50), tree=[("tamarisk", -11.5, -5.0, 4.4), ("plane", -11.5, 4.4, 6.0), ("tamarisk", -1.6, 9.2, 2.4)], sun=SUN),
    "e1_reed_bank": dict(reeds_from=0.44, bank="mixed_green", auto=dict(walk=6, pair=2, bike=3, bench=2, dog=1, pigeon=1, duck=4, heron=2, leaves=40), tree=[("tamarisk", -5.3, 10.6, 4.2), ("tamarisk", -1.0, -4.4, 2.4)], sun=SUN),
    "e2_natural_bank": dict(bank="mixed", auto=dict(walk=6, pair=2, bench=1, dog=1, duck=5, heron=2, leaves=60), tree=[("tamarisk", -5.9, 8.8, 2.8), ("tamarisk", -6.4, -7.4, 2.4), ("willow", -5.9, 1.6, 4.4)], sun=SUN),
    "g_inlet": dict(bank="mixed_green", auto=dict(walk=7, pair=3, bike=1, bench=3, table=1, dog=1, pigeon=1, duck=5, heron=1, boulder=5, leaves=40), flowers=0.42, tree=[("willow", -2.4, 10.4, 7.0), ("plane", -9.6, 8.6, 7.4)], sun=SUN),
    "h_old_bridge": dict(bank="mixed", foot=0.35, auto=dict(clear=[(-6.6, -10.6, 1.4), (-6.3, -6.6, 1.7)], sit=2, grown=1, walk=7, street=5, far_side=True, pair=2, bike=2, dog=1, duck=4, heron=1, boulder=5, reed=5, leaves=40), tree=[("plane", -10.2, -10.3, 6.8)], sun=SUN),
    "i1_lawn_seats": dict(auto=dict(sit=5, walk=5, pair=2, bike=2, dog=1, pigeon=1, duck=5, heron=1, boulder=6, reed=5, leaves=60), tree=[("willow", -9.6, 9.6, 6.6), ("tamarisk", 0.4, -8.0, 2.4), ("tamarisk", 0.2, 6.6, 2.7)], sun=SUN),
    "f1_timber_deck": dict(bank="mixed_green", auto=dict(deck=1, walk=7, pair=3, bench=2, table=4, table_at=[(-1.24, 5.4), (-8.26, -7.05), (-10.18, 5.73), (-1.59, 10.58)], bench_at=[(-4.75, 10.56), (-7.65, 10.79)], dog=1, duck=4, heron=2, leaves=40), tree=[("tamarisk", 4.0, 9.4, 2.6), ("tamarisk", 4.4, -3.4, 2.2)], sun=SUN),
    "i2_seat_reeds": dict(auto=dict(rack=[(0.79, 8.55, 12.5), (0.96, 7.77, 12.5), (1.14, 6.99, 12.5), (0.23, 11.1, 12.5), (0.4, 10.32, 12.5), (0.57, 9.54, 12.5)], sit=3, walk=6, pair=2, bike=6, bench=1, dog=1, pigeon=1, duck=4, heron=1, leaves=40), tree=[("tamarisk", -2.4, -10.6, 4.4)], own=[("willow", -6.5, -8.5)], bank="mixed", sun=SUN),
})


REED_UP = 0.15                                             # reeds only where the ground is at most this far above the water, m (common reed: water 15 cm above to 15 cm below the surface, Robinson 2002, S11 in research/water_data/04_plants)

SPECIES_SRC = "species = nearest trees of the masterplan tree layer (TREES_BY_SPECIES_v38_survey.csv); planted a little further in, on the green of the block"
# river banks: planted bank everywhere (Aras 25 Dec on the round of 25 Dec: "the boulders doesnt work here aswell", "it looks like uncompleted minecraft texture"), set boulders only where a block says bank="stone" (i2: "the boulders kind of work here")
FOOT = 0.85                                                # how far the foot of a bank runs out into the river, share of the height of the bank (drawing choice)
COVER = 46                                                 # plants per m2 of the closed meadow on the banks (drawing choice after Aras's reference board, no. 2)
KIT = {"grass": (0.35, "kit_short"), "grass2": (0.35, "kit_short"), "grass3": (0.35, "kit_short"), "tall": (0.6, "kit_mid"), "straw": (0.6, "kit_tall"), "sedge": (0.6, "kit_tall"), "reed": (0.30, "kit_reed"), "bush": (1.0, "kit_shrub"),
       "broom": (1.0, "kit_shrub"), "shrub": (1.0, "kit_shrub"), "flower": (0.7, "kit_white"), "fl_blue": (0.4, "kit_blue"), "fl_yellow": (0.7, "kit_yellow"), "fl_white": (0.7, "kit_white")}      # older plant kinds -> share kept, model of the kit
REED_OPEN = 0.5                                            # part of the reed line that stays open between the groups (drawing choice)


def water_line(ZW, H, st):
    """level of the nearest water for any place in the block"""
    from scipy import ndimage
    w = ZW > -1e8
    if not w.any():
        return lambda x, y: -1e9
    i, j = ndimage.distance_transform_edt(~w, return_distances=False, return_indices=True)
    L, n = ZW[i, j], len(ZW)
    return lambda x, y: float(L[min(n - 1, max(0, int((x + H) / st))), min(n - 1, max(0, int((y + H) / st)))])


def auto_scene(C, b, rnd):
    """find places on the modelled ground for the counts in C["auto"] and return the full lists build() reads"""
    from shapely.geometry import Point, Polygon
    from shapely.ops import unary_union
    A, ZG, ZW, RG, st, H = C["auto"], b["ZG"], b["ZW"], b["RG"], b["st"], b["H"]
    n = len(ZG)
    C = dict(C, sit=[], stand=[], ride=[], bike=[], dog=[], bench=[], on_bench=[], chair=[], table=[], pigeon=[], duck=[], heron=[], boulder=[], reeds=[], bag=[], cup=[], rug=[], stones=[], float_leaves=A.get("leaves", 0))
    WALK = ("quay", "path", "pavers", "terrace", "wall")      # nobody stands on the cycle path or on seat boards; radius 0.75 keeps people off wall tops and seat steps
    SEAT = ("terrace", "deck", "wall", "timber")
    PLACE = ("quay", "terrace", "path", "pavers") + (("deck",) if A.get("deck") else ())       # deck=1: the timber deck of this block is a floor, not a seat
    WALK += PLACE[4:]
    wet = (ZW > ZG + 0.05) & (ZG > -1e8)
    taken = [(q["at"][0], q["at"][1], 0.7) for q in b["plants"] if "reed" not in q["lib"].lower()]
    taken += A.get("clear", [])                               # kept free: foot of a stair and the like
    xy = lambda i, j: ((i + 0.5) * st - H, (j + 0.5) * st - H)
    zat = lambda x, y: float(ZG[min(n - 1, max(0, int((x + H) / st))), min(n - 1, max(0, int((y + H) / st)))])
    post = {(round(x, 1), round(y, 1)) for V, _, e in b["faces"].get("frame_grey", []) for x, y, z in V if z < zat(x, y) + 2.0}      # canopy posts and foot plates stay free
    taken += [(x, y, 0.1) for x, y in post]
    roof = unary_union([Polygon(V[t][:, :2]).buffer(0.01) for r in ("facet", "glass") for V, T, e in b["faces"].get(r, []) if e["type"] != "Railing" for t in T])
    dry = roof.buffer(0.05).buffer(-0.85)                     # table and chairs wholly under closed panels, glass or opaque, not under slats (Aras 26 Dec: "so people can sit under it in rain")
    under = lambda x, y: roof.is_empty or (roof if dry.is_empty else dry).contains(Point(x, y))                            # tables stand under the canopy where there is one

    def ok(x, y, r, roles, dz=0.16, water=False):
        i, j, k = int((x + H) / st), int((y + H) / st), int(math.ceil(r / st))
        if i - k < 0 or j - k < 0 or i + k >= n or j + k >= n:
            return False
        q = (slice(i - k, i + k + 1), slice(j - k, j + k + 1))
        if wet[q].any() != water or (water and not wet[q].all()):
            return False
        if not water and (not np.isin(RG[q], roles).all() or ZG[q].max() - ZG[q].min() > dz * max(1.0, r)):
            return False
        return all(math.hypot(x - u, y - v) > r + w for u, v, w in taken)

    def find(r, roles=WALK, water=False, test=lambda x, y: True, dz=0.24):
        for _ in range(6000):
            x, y = rnd.uniform(-H, H), rnd.uniform(-H, H)
            if ok(x, y, r, roles, dz, water) and test(x, y):
                taken.append((x, y, r))
                return x, y
        return None
    e_ = math.radians(b["up"])
    trees = [(q["at"][0], q["at"][1], q["at"][2], q["h"]) for q in b["plants"] if "tree" in q["lib"].lower() or "pine" in q["lib"].lower()] + [(x, y, zat(x, y), h) for _, x, y, h in C.get("tree", [])]

    def hid(x, y, z, w=0.40):                                 # x, y stands straight behind or before z = (.., x, y) for the camera
        return abs((x + y) - (z[1] + z[2])) * S2 < w and abs((x - y) - (z[1] - z[2])) * S2 < 2.4

    def clear(x, y, w=0.55):                                  # nobody hides this place for the camera, no tree crown either
        if any(hid(x, y, z, w) for z in C["stand"] + C["sit"] + C["chair"] + C["on_bench"] + [(0,) + q[:2] for q in C["ride"]]):
            return False
        for u, v, z, h in trees:
            dx, dy, dz = x - u, y - v, zat(x, y) + 1.0 - z - 0.66 * h
            if (dx - dy) * S2 * math.cos(e_) + dz * math.sin(e_) < 0 and math.hypot((dx + dy) * S2, (dy - dx) * S2 * math.sin(e_) + dz * math.cos(e_)) < 0.38 * h + 0.2:
                return False
        return True
    col = lambda: (rnd.randrange(10), rnd.randrange(6), rnd.randrange(3), rnd.randrange(4))
    W, M = ("Woman Walking", "Woman Hurrying"), ("Man Walking",)
    seats, S0 = [], ("Man Sitting 01", "Man Sitting 02", "Woman Sitting")
    zat = lambda x, y: float(ZG[min(n - 1, max(0, int((x + H) / st))), min(n - 1, max(0, int((y + H) / st)))])
    role = lambda x, y: RG[min(n - 1, max(0, int((x + H) / st))), min(n - 1, max(0, int((y + H) / st)))]
    iswet = lambda x, y: wet[min(n - 1, max(0, int((x + H) / st))), min(n - 1, max(0, int((y + H) / st)))]

    ZH = np.where(ZG > -1e8, ZG, -1e9).copy()                  # heights with every thin upright board in it (backs of benches fall between the cells of the ground scan)
    for r in ("timber", "metal", "deck", "terrace", "wall", "kerb"):
        for V, T, e in b["faces"].get(r, []):
            if e["src"] == "canopies" or not len(T):
                continue
            V2, _ = trimesh.remesh.subdivide_to_size(V, T, 0.06, max_iter=14) if r in ("timber", "metal") else (V[np.unique(T)], None)
            i, j = ((V2[:, :2] + H) / st).astype(int).T
            k = (i >= 0) & (j >= 0) & (i < n) & (j < n)
            np.maximum.at(ZH, (i[k], j[k]), V2[k, 2])
    high = lambda x, y: float(ZH[min(n - 1, max(0, int((x + H) / st))), min(n - 1, max(0, int((y + H) / st)))])

    def open_front(x, y, t, zs):                              # nothing higher than the seat before the chest and the knees: nobody sits with the face to a back rest or a wall
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
        return all(high(x + u * c - v * s, y + u * s + v * c) < zs + 0.08 for u in np.arange(0.05, 1.0, 0.07) for v in (-0.2, 0, 0.2))

    def backed(x, y, t, zs):                                  # a back rest or the next step behind the seat
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
        return max(high(x - u * c, y - u * s) for u in np.arange(0.3, 0.75, 0.07)) > zs + 0.2

    glass_ = [np.asarray(V)[T].reshape(-1, 3)[:, :2] for r_ in ("glass", "railing", "timber") for V, T, e in b["faces"].get(r_, []) if e["type"] == "Railing"]
    from shapely.geometry import MultiLineString
    glass_ = [MultiLineString([(q[i], q[i + 1]) for i in range(0, len(q) - 1, 3) if (q[i] != q[i + 1]).any()] or [((99, 99), (99, 98))]) for q in glass_]

    def seat(x, y, t):                                        # flat dry seat behind the edge, flat dry foot level 0.40-0.60 m below in front of it
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
        B = [(x - u * c - v * s, y - u * s + v * c) for u in (0.08, 0.2, 0.34) for v in (-0.25, 0, 0.25)]
        F = [(x + u * c - v * s, y + u * s + v * c) for u in (0.12, 0.25, 0.38) for v in (-0.25, 0, 0.25)]
        zb, zf = [zat(*q) for q in B], [zat(*q) for q in F]
        return (all(role(*q) in SEAT for q in B) and not any(iswet(*q) for q in B + F) and np.ptp(zb) < 0.05 and np.ptp(zf) < 0.08 and 0.40 < np.mean(zb) - np.mean(zf) < 0.60)
    for _ in range(60000 if A.get("sit") else 0):
        if len(seats) >= A["sit"]:
            break
        x, y = rnd.uniform(-H + 0.7, H - 0.7), rnd.uniform(-H + 0.7, H - 0.7)
        if role(x, y) not in SEAT:
            continue
        zs = zat(x, y)
        T = [t for t in range(0, 360, 10) if seat(x, y, t) and open_front(x, y, t, zs)]
        T = [t for t in T if abs((t + 180) % 360 - 180) <= 110]      # the river in sight, not in the back
        T = [t for t in T if backed(x, y, t, zs)] or T
        if T:                                                 # a seat open to several sides: the group of directions nearest to the river (local x)
            m = min(T, key=lambda t: abs((t + 180) % 360 - 180))
            T = [t for t in T if abs((t - m + 180) % 360 - 180) <= 60]
        if not T:
            continue
        t = math.degrees(math.atan2(sum(math.sin(math.radians(q)) for q in T), sum(math.cos(math.radians(q)) for q in T)))
        near = [math.hypot(x - u, y - v) for u, v, _ in taken]
        if any(q.distance(Point(x, y)) < 0.45 for q in glass_):       # nobody sits inside a railing on a wall
            continue
        if not seat(x, y, t) or not open_front(x, y, t, zs) or near and min(near) < (0.75 if len(seats) % 3 == 1 else 1.5):
            continue
        if any(abs((x + y) - (q[1] + q[2])) * S2 < 0.40 and abs((x - y) - (q[1] - q[2])) * S2 < 2.4 for q in C["sit"]):      # nobody straight behind another one for the camera
            continue
        taken.append((x, y, 0.3))
        seats.append(1)
        C["sit"].append((rnd.choice(S0), x, y, t + rnd.uniform(-10, 10), 1.0 if rnd.random() < 0.88 else 0.74, col()))
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
        q = (x - 0.25 * c - 0.62 * s, y - 0.25 * s + 0.62 * c)
        if rnd.random() < 0.4 and abs(zat(*q) - zat(x - 0.2 * c, y - 0.2 * s)) < 0.03:
            C["bag"].append((q[0], q[1], t + 90, rnd.choice(("8B6A4A", "46525B", "B9A58A", "70754C"))))
            taken.append((q[0], q[1], 0.2))
    fixed_t, fixed_b = list(A.get("table_at", [])), list(A.get("bench_at", []))      # places the canopy roofs were made for
    for _ in range(A.get("table", 0)):
        p = fixed_t.pop(0) if fixed_t else find(1.25, PLACE, test=lambda x, y: under(x, y) and (not A.get("deck") or role(x, y) == "deck"))
        if p:
            C["table"].append(p)
            taken.append((p[0], p[1], 1.7))                  # nobody stands right at a table
            t = rnd.uniform(0, 360)
            for k, a in enumerate((0, 180, 95)):
                u = math.radians(t + a)
                C["chair"].append(((rnd.choice(S0[1:]) if k < 2 else None), p[0] + 0.78 * math.cos(u), p[1] + 0.78 * math.sin(u), t + a + 180 + rnd.uniform(-10, 10), col(), "B99C7C"))
    side = lambda x, y: any(role(x - u, y) not in WALK + ("deck",) for u in (1.2, 1.35, 1.5))      # back to the edge of the paving, way in front stays free
    for _ in range(A.get("bench", 0)):
        p = fixed_b.pop(0) if fixed_b else (find(1.05, PLACE, test=under) if not roof.is_empty else find(1.05, PLACE, test=side)) or find(1.05, PLACE)
        if p:
            C["bench"].append((p[0], p[1], 0, 1.8))
            C["on_bench"].append((rnd.choice(S0[1:]), p[0] + 0.22, p[1] + rnd.choice((-0.42, 0.42)), rnd.uniform(-12, 12), col()))
    if not roof.is_empty:                                     # check line: how much of each table (r 0.85 m) and bench (r 0.9 m) the closed panels cover
        print("   covered by closed roof panels, %: tables", [round(100 * roof.intersection(Point(q[:2]).buffer(0.85)).area / 2.27) for q in C["table"]], "benches", [round(100 * roof.intersection(Point(q[:2]).buffer(0.9)).area / 2.54) for q in C["bench"]])
    rest = [(q[0], q[1]) for q in C["bench"] + C["table"] + [(z[1], z[2]) for z in C["sit"]]]
    # railings: cells of the plan with a rail 0.9-1.3 m above the floor beside them
    rail = np.zeros(RG.shape, bool)
    for r_ in b["faces"]:
        if "rail" in r_:
            for V, T, e in b["faces"][r_]:
                V2 = trimesh.remesh.subdivide_to_size(V, T, 0.10, max_iter=14)[0]
                i, j = ((V2[:, :2] + H) / st).astype(int).T
                k = (i >= 0) & (j >= 0) & (i < n) & (j < n)
                rail[i[k], j[k]] = True
    to_rail, at_rail = ndimage.distance_transform_edt(~rail, return_indices=True) if rail.any() else (np.full(RG.shape, 1e6), None)
    railed = lambda x, y: to_rail[min(n - 1, max(0, int((x + H) / st))), min(n - 1, max(0, int((y + H) / st)))] * st < 1.2
    for u, v, t_ in A.get("rack", []):                        # bicycle stands of the site file: one bicycle in each
        C["bike"].append((u, v, t_, 2, rnd.choice(("5C7A86", "8B4A45", "46525B", "B9A58A"))))
        taken.append((u, v, 0.8))
    if rail.any():                                            # people lean on the railing and look at the river: a pair and one alone
        P = [tuple(int(v) for v in q) for q in np.argwhere((to_rail * st > 0.30) & (to_rail * st < 0.37) & np.isin(RG, WALK + ("deck", "kerb")) & ~wet)]
        rnd.shuffle(P)
        lean = []
        for q in P:
            if len(lean) >= A.get("lean", 3):
                break
            for first in (True, False):
                if first:
                    x, y = xy(*q)
                elif len(lean) % 3 != 1:
                    break
                else:                                         # the second of the pair, 0.7 m along the railing
                    L_ = [w for w in P if 0.62 < math.hypot(xy(*w)[0] - lean[-1][0], xy(*w)[1] - lean[-1][1]) < 0.78]
                    if not L_:
                        break
                    q = L_[0]
                    x, y = xy(*q)
                d = np.array((at_rail[0][q], at_rail[1][q]), float) - q
                d /= np.linalg.norm(d) + 1e-9
                f_ = (x + 1.6 * d[0], y + 1.6 * d[1])
                if max(abs(x), abs(y)) > H - 0.7 or max(map(abs, f_)) > H - 0.05 or zat(*f_) > zat(x, y) - 0.5 or any(math.hypot(x - u, y - v) < w + 0.4 for u, v, w in taken) or not clear(x, y, 0.45 if first else 0.2):
                    break
                sex = ("Woman", "Man")[len(lean) % 2]
                lean.append((x, y))
                C["stand"].append((sex + "@rail", x, y, math.degrees(math.atan2(d[1], d[0])), 1.0, col()))
                if not first:
                    taken.append((x, y, 0.45))
        taken += [(x, y, 0.45) for x, y in lean]
    if A.get("squat"):                                        # a child crouches at the edge and looks at the ducks, a grown-up stands beside it
        away, at_w = ndimage.distance_transform_edt(~wet, return_indices=True)
        P = [tuple(int(v) for v in q) for q in np.argwhere((away * st > 0.42) & (away * st < 0.60) & np.isin(RG, WALK + ("deck",)))]
        rnd.shuffle(P)
        dry_ = ndimage.distance_transform_edt(~((ZW > ZG - 0.02) & (ZG > -1e8)))      # also away from ground just at water level
        for q in P:
            if dry_[q] * st < 0.40:
                continue
            x, y = xy(*q)
            d = np.array((at_w[0][q], at_w[1][q]), float) - q
            d /= np.linalg.norm(d) + 1e-9
            w_ = (x + 0.9 * d[0], y + 0.9 * d[1])
            e_p = max(((x - 0.45 * d[0] - u * d[1], y - 0.45 * d[1] + u * d[0]) for u in (0.75, -0.75)), key=lambda q_: dry_[min(n - 1, max(0, int((q_[0] + H) / st))), min(n - 1, max(0, int((q_[1] + H) / st)))])
            if max(map(abs, w_ + e_p)) > H - 0.8 or not iswet(*w_) or zat(x, y) - float(ZW[int((w_[0] + H) / st), int((w_[1] + H) / st)]) > 1.0 or role(*e_p) not in WALK or any(math.hypot(e_p[0] - u, e_p[1] - v) < w + 0.35 for u, v, w in taken) or dry_[int((e_p[0] + H) / st), int((e_p[1] + H) / st)] * st < 0.40 or abs(zat(*e_p) - zat(x, y)) > 0.1 or any(math.hypot(x - u, y - v) < w + 0.8 for u, v, w in taken) or not clear(x, y, 0.7):
                continue
            h = math.degrees(math.atan2(d[1], d[0]))
            C["stand"] += [("Woman@squat", x, y, h, 0.88, col()), ("Man Waiting", e_p[0], e_p[1], h - 25, 1.78, col())]
            taken.append((x, y, 1.0))
            break
    lawn = RG == "lawn"                                       # a blanket on the lawn with two or three people, where it is flat enough to sit
    if lawn.sum() * st * st > 25 and A.get("picnic", 1):
        deep = ndimage.distance_transform_edt(np.pad(lawn, 1, mode="edge"))[1:-1, 1:-1] * st
        near_w = ndimage.distance_transform_edt(~(np.isin(RG, WALK) & ~wet), return_indices=True)[1]
        to_wet = ndimage.distance_transform_edt(~wet) * st if wet.any() else np.full(RG.shape, 99.0)
        k = int(1.1 / st)
        tilt = ndimage.maximum_filter(ZG, 2 * k + 1) - ndimage.minimum_filter(ZG, 2 * k + 1)
        P = [tuple(int(v) for v in q) for q in np.argwhere(lawn & (deep > 1.35) & (tilt < 0.62))]
        if C.get("damp"):                                     # nobody sits in the damp planting by the water
            low = low_green(RG, ZG, H, st, water_line(ZW, H, st), C["damp"])
            P = [q for q in P if not low[q]]
        rnd.shuffle(P)
        P.sort(key=lambda q: round(tilt[q] / 0.12))
        if A.get("picnic_at"):                                # a fixed place, so no tree hides the group
            P.sort(key=lambda q: math.dist(xy(*q), A["picnic_at"]))
        for q in P:
            x, y = xy(*q)
            p = near_w[0][q], near_w[1][q]                    # on the land side: never on the bank behind a railing or close to the water
            if any(to_rail[int(a_), int(b_)] * st < 0.15 for a_, b_ in zip(np.linspace(q[0], p[0], 200), np.linspace(q[1], p[1], 200))) or to_wet[q] < 4.0:
                continue
            if max(abs(x), abs(y)) > H - 1.7 or any(math.hypot(x - u, y - v) < 1.9 for u, v, _, _ in trees) or any(math.hypot(x - u, y - v) < w + 1.4 for u, v, w in taken) or not clear(x, y, 0.9):
                continue
            t = rnd.uniform(-35, 35)
            c, s_ = math.cos(math.radians(t)), math.sin(math.radians(t))
            at = lambda u, v: (x + u * c - v * s_, y + u * s_ + v * c)
            C["rug"].append((x, y, t, 1.9, 1.5, rnd.choice(("8B4A45", "5C7A86", "C9B08A"))))
            for i, (u, v, ps, dt) in enumerate(((-0.45, -0.48, "lawn", 8), (-0.30, 0.45, "knees", -24))):
                p = at(u, v)
                h = t + dt
                a_ = math.radians(h)
                C["stand"].append((("Woman", "Man")[(i + len(C["stand"])) % 2] + "@" + ps, p[0], p[1], h, 1.0, col(), math.degrees(math.atan2(zat(p[0] + 0.5 * math.cos(a_), p[1] + 0.5 * math.sin(a_)) - zat(*p), 0.5))))
            p = at(0.30, 0.78)
            C["bag"].append((p[0], p[1], t + 60, "A98A60"))
            C["cup"] += [at(0.12, -0.05), at(0.22, 0.12)]
            C["picnic"] = [(x, y, t)]
            taken.append((x, y, 1.5))
            break
    walk_ = np.isin(RG, WALK) & ~wet                          # bicycles stand along the edge of the paving, on their stand, the way beside them stays at least 1.6 m wide
    rim = ndimage.binary_opening(~walk_ & ~np.isin(RG, ("cycle", "bridge_road", "asphalt", "deck")) & (ZG > -1e8), iterations=2)      # not the thin lines between two pavings
    low = (ZG < ndimage.maximum_filter(ZG, int(1.2 / st)) - 0.35) | ndimage.binary_dilation(RG == "step", iterations=3)      # never at a drop or at the top of a stair
    if A.get("bike") and rim.any() and walk_.any():
        far, near = ndimage.distance_transform_edt(~rim, return_indices=True)
        P = np.argwhere(walk_ & (far * st > 0.34) & (to_rail * st > 0.48) & ((far * st < 0.50) | (to_rail * st < 0.62) & (far * st < 1.1)))      # beside a railing, handlebar and basket free of it
        wet_far = ndimage.distance_transform_edt(~wet)        # never parked at the open water edge
        rnd.shuffle(P_ := [tuple(int(v) for v in q) for q in P])
        P_.sort(key=lambda q: min([math.hypot(xy(*q)[0] - u, xy(*q)[1] - v) for u, v in rest] or [0]) > 4.5)      # near a place where someone sits first
        for q in P_:
            if len(C["bike"]) >= A["bike"]:
                break
            x, y = xy(*q)
            d = np.array(q, float) - (near[0][q], near[1][q])
            d /= np.linalg.norm(d) + 1e-9
            t = np.array((-d[1], d[0]))
            F = [(x + u * t[0] + v * d[0], y + u * t[1] + v * d[1]) for u in np.linspace(-1.0, 1.0, 7) for v in (-0.22, 0.25)] + [(x + v * d[0], y + v * d[1]) for v in np.arange(0.5, 2.0, 0.25)]
            if max(abs(c) for q_ in F[:14] for c in q_) > H - 0.3 or not all(max(map(abs, q_)) < H and walk_[int((q_[0] + H) / st), int((q_[1] + H) / st)] for q_ in F) or max(zat(*q_) for q_ in F[:14]) - min(zat(*q_) for q_ in F[:14]) > 0.16:
                continue
            if wet_far[q] * st < 1.6 and not railed(x, y) or low[near[0][q], near[1][q]] and not railed(x, y) or any(math.hypot(x - u, y - v) < w + 0.85 for u, v, w in taken) or any(math.hypot(x - z[0], y - z[1]) < 2.4 for z in C["bike"]) or not clear(x, y, 0.7):
                continue
            C["bike"].append((x, y, math.degrees(math.atan2(t[1], t[0])) + rnd.choice((0, 180)) + rnd.uniform(-4, 4), 9, rnd.choice(("5C7A86", "8B4A45", "46525B", "B9A58A"))))
            taken.append((x, y, 0.8))
    lane = RG == "cycle"                                      # one or two cyclists ride on the cycle path, on the right-hand side
    if lane.sum() * st * st > 14 and A.get("ride", 2):
        deep = ndimage.distance_transform_edt(np.pad(lane, 1, mode="edge"))[1:-1, 1:-1] * st
        P = [tuple(int(v) for v in q) for q in np.argwhere(lane & (deep > 0.58))]
        rnd.shuffle(P)
        for q in P:
            if len(C["ride"]) >= A.get("ride", 2):
                break
            x, y = xy(*q)
            if max(abs(x), abs(y)) > H - 1.3:
                continue
            k = int(2.0 / st)
            w_ = (slice(max(0, q[0] - k), q[0] + k + 1), slice(max(0, q[1] - k), q[1] + k + 1))
            Q = np.argwhere(lane[w_]).astype(float)
            Q = Q[np.hypot(*(Q - (q[0] - w_[0].start, q[1] - w_[1].start)).T) < k]
            e, v = np.linalg.eigh(np.cov(Q.T))
            if e[1] < 1.6 * e[0]:                             # too near to a crossing: no clear direction
                continue
            u = v[:, 1]
            m = (Q.mean(0) + (w_[0].start, w_[1].start) + 0.5) * st - H
            side_ = (x - m[0]) * u[1] - (y - m[1]) * u[0]     # > 0: right of the middle line when riding along u
            if abs(side_) < 0.12 or abs(side_) > 0.75:
                continue
            u = u if side_ > 0 else -u
            ends = [(x + 0.8 * u[0], y + 0.8 * u[1]), (x - 0.8 * u[0], y - 0.8 * u[1])]
            if not all(role(*q_) == "cycle" for q_ in ends) or any(math.hypot(x - z[0], y - z[1]) < 4.5 for z in C["ride"]) or not clear(x, y, 0.75) or any(math.hypot(x - z[1], y - z[2]) < 1.3 for z in C["stand"]):
                continue
            pitch = math.degrees(math.atan2(zat(*ends[0]) - zat(*ends[1]), 1.6))
            if abs(pitch) < 9:
                C["ride"].append((x, y, math.degrees(math.atan2(u[1], u[0])), pitch, rnd.randrange(0, 360, 15), ("Woman", "Man")[len(C["ride"]) % 2], col(), rnd.choice(("5C7A86", "8B4A45", "46525B", "B9A58A"))))

    def way(x, y):                                            # direction of the path at a point: long axis of the level ground within 3 m
        i, j, k = int((x + H) / st), int((y + H) / st), int(3 / st)
        q = (slice(max(0, i - k), i + k + 1), slice(max(0, j - k), j + k + 1))
        P = np.argwhere(np.isin(RG[q], WALK) & (np.abs(ZG[q] - ZG[i, j]) < 0.35)).astype(float)
        P = P[np.hypot(*(P - (i - q[0].start, j - q[1].start)).T) < k]
        w, v = np.linalg.eigh(np.cov(P.T))
        return math.degrees(math.atan2(v[1, 1], v[0, 1])) if w[1] > 1.25 * w[0] else 90.0
    if A.get("street"):                                       # a street (car bridge): people one behind the other on the narrow side walks, one car on the lane
        lane = np.isin(RG, ("bridge_road", "asphalt"))
        if lane.any():
            P = (np.argwhere(lane) + 0.5) * st - H
            m, d = P.mean(0), np.linalg.eigh(np.cov(P.T))[1][:, 1]
            far, near = ndimage.distance_transform_edt(~lane, return_indices=True)
            up = ZG - ZG[tuple(near)]
            Q = (np.argwhere(np.isin(RG, WALK) & (np.abs(far * st - 0.40) < 0.08) & (up > A.get("street_up", 0.05)) & (up < 0.2)) + 0.5) * st - H
            Q = [q for q in Q[np.abs(Q).max(1) < H - 0.8]]
            if A.get("far_side"):                             # the near parapet would hide them up to the head
                toward = np.array((-d[1], d[0])) * (1 if -d[1] - d[0] < 0 else -1)
                Q = [q for q in Q if (q - m) @ toward > 0]
            if "car_at" not in A:                             # bridge for people only: they use the whole roadway
                Q = [q for q in (np.argwhere(ndimage.binary_erosion(lane, iterations=int(0.6 / st))) + 0.5) * st - H if np.abs(q).max() < H - 0.8]
            for _ in range(A["street"]):
                Q = [q for q in Q if all(math.hypot(q[0] - z[1], q[1] - z[2]) > 1.9 for z in C["stand"]) and clear(*q)]
                if Q:
                    x, y = Q[rnd.randrange(len(Q))]
                    f = rnd.choice(M + W)
                    C["stand"].append((f, float(x), float(y), math.degrees(math.atan2(d[1], d[0])) + rnd.choice((0, 180)), rnd.uniform(1.74, 1.84) if f[0] == "M" else rnd.uniform(1.62, 1.72), col()))
                    taken.append((float(x), float(y), 0.5))
            c = m + d * A.get("car_at", 0.0)
            C["car"] = [] if "car_at" not in A else [A["car"]] if "car" in A else [(float(c[0]), float(c[1]), math.degrees(math.atan2(d[1], d[0])))]
    for k in range(A.get("walk", 0)):
        p = (find(0.75, dz=0.4, test=lambda x, y: zat(x, y) > A["up"][1] and clear(x, y)) if k < A.get("up", (0, 0))[0] else None) or find(0.75, dz=0.24 if k % 2 else 0.4, test=clear) or find(0.5, ("quay", "path", "pavers"), dz=0.4, test=lambda x, y: clear(x, y, 0.42))     # sloping and narrow paths too
        if p:
            h = way(*p) + rnd.choice((0, 180)) + rnd.uniform(-10, 10)
            f = rnd.choice(M + W)
            C["stand"].append((f, p[0], p[1], h, rnd.uniform(1.74, 1.84) if f[0] == "M" else rnd.uniform(1.62, 1.72), col()))
            if k % 3 == 0:
                c, s = math.cos(math.radians(h)), math.sin(math.radians(h))
                for u, v in ((0.62, 0), (-0.62, 0), (0.62, 0.4), (0.62, -0.4), (-0.62, 0.4), (-0.62, -0.4)):
                    q = (p[0] - u * s + v * c, p[1] + u * c + v * s)
                    if role(*q) not in WALK or abs(zat(*q) - zat(*p)) >= 0.12 or not clear(*q, 0.42):
                        continue
                    C["stand"].append((rnd.choice(M + W), q[0], q[1], h + rnd.uniform(-5, 5), rnd.choice((1.70, 1.78, 1.2)), col()))
                    break
    for _ in range(A.get("pair", 0)):
        p = find(0.8, test=lambda x, y: clear(x, y, 0.95)) or find(0.8, test=clear)
        if p:
            t = rnd.uniform(0, 360)
            t = t - (t - 45 + 90) % 180 + 90 + max(-40, min(40, (t - 45 + 90) % 180 - 90))      # side by side for the camera, nobody hides the other
            u = math.radians(t)
            C["stand"] += [(rnd.choice(("Man Hands in Pockets", "Man Waiting")), p[0] - 0.42 * math.cos(u), p[1] - 0.42 * math.sin(u), t + rnd.uniform(-15, 15), 1.78, col()),
                           ("Woman Waiting", p[0] + 0.42 * math.cos(u), p[1] + 0.42 * math.sin(u), t + 180 + rnd.uniform(-15, 15), 1.67, col())]
    for i, q in enumerate(C["stand"]):                       # one behind the other for the camera: the later one steps on along the own way
        rest_ = C["stand"][:i]
        if "Walking" in q[0] and any(hid(q[1], q[2], z) for z in rest_):
            c, s = math.cos(math.radians(q[3])), math.sin(math.radians(q[3]))
            for k in (0.5, -0.5, 0.8, -0.8, 1.1, -1.1, 1.5, -1.5, 2.0, -2.0):
                x, y = q[1] + k * c, q[2] + k * s
                if max(abs(x), abs(y)) < H - 0.6 and role(x, y) in WALK and abs(zat(x, y) - zat(q[1], q[2])) < 0.12 and not any(hid(x, y, z) or math.hypot(x - z[1], y - z[2]) < 0.55 for z in C["stand"] if z is not q) and all(math.hypot(x - z[0], y - z[1]) > 1.1 for z in rest):
                    C["stand"][i] = (q[0], x, y) + tuple(q[3:])
                    break
    for _ in range(A.get("dog", 0)):                          # on a leash, half a step in front of its walker
        for q in [q for q in C["stand"] if "Walking" in q[0] and q[4] > 1.5]:
            c, s = math.cos(math.radians(q[3])), math.sin(math.radians(q[3]))
            for k, f in ((0.7, 0.35), (-0.7, 0.35), (0.7, 0.8), (-0.7, 0.8), (0.55, -0.4), (-0.55, -0.4)):
                x, y = q[1] + f * c - k * s, q[2] + f * s + k * c
                if not C["dog"] and max(abs(x), abs(y)) < H - 0.7 and role(x, y) in WALK and abs(zat(x, y) - zat(q[1], q[2])) < 0.1 and all(math.hypot(x - z[1], y - z[2]) > 0.6 and not hid(x, y, z, 0.45) for z in C["stand"] + C["sit"] + C["chair"]):
                    C["dog"].append((x, y, q[3], 1.0, rnd.choice(("9A7B58", "4A4038", "C9B79A"))))
    for _ in range(A.get("pigeon", 0)):
        p = find(1.1, ("quay", "terrace", "path", "pavers"))
        if p:
            C["pigeon"].append((p[0], p[1], 10, 0.95))
    t = rnd.uniform(0, 360)
    for k in range(A.get("duck", 0)):
        p = find(0.45, water=True, test=lambda x, y: not C["duck"] or rnd.random() < 0.02 or math.hypot(x - C["duck"][-1][0], y - C["duck"][-1][1]) < 1.8)
        if p:
            C["duck"].append((p[0], p[1], t + rnd.uniform(-35, 35), k % 2))
    dry = ~wet & (ZG > -1e8)
    wl = water_line(ZW, H, st)

    def bank(x, y, r):                                       # water within r metres of the bank
        i, j, k = int((x + H) / st), int((y + H) / st), int(r / st)
        return dry[max(0, i - k):i + k + 1, max(0, j - k):j + k + 1].any()
    C["duck"], C["heron"] = A.get("duck_at", C["duck"]), []      # fixed ducks: the waves of the finished river simulation stay valid
    for _ in range(A.get("heron", 0)):
        p = find(0.3, water=True, test=lambda x, y: bank(x, y, 2.2) and ZW[int((x + H) / st), int((y + H) / st)] - zat(x, y) < 0.3 and all(math.hypot(x - q["at"][0], y - q["at"][1]) > 1.2 for q in b["plants"]) and all(math.hypot(x - q[0], y - q[1]) > 3.0 for q in C["heron"]))      # a heron stands only where it is shallow, beside the reeds
        if p:
            C["heron"].append((p[0], p[1], rnd.uniform(-90, 90)))
    C["heron"] = A.get("heron_at", C["heron"])
    for _ in range(A.get("reed", 0)):
        p = find(0.3, ("bank",), test=lambda x, y: -0.35 < zat(x, y) - wl(x, y) < 0.35, dz=1.0)      # on the earth bank at the water line, never in the concrete bed
        if p:
            C["reeds"].append((p[0], p[1], rnd.uniform(0.6, 1.0), rnd.uniform(0.8, 1.6), rnd.randint(9, 16)))
            taken.append((p[0], p[1], 0.9))
    for _ in range(A.get("boulder", 0)):
        r = rnd.uniform(0.22, 0.52)
        p = find(r * 1.35, water=True, test=lambda x, y: bank(x, y, 3.0) or rnd.random() < 0.15)
        if p:
            C["boulder"].append((p[0], p[1], r))
    return C


# ---------------------------------------------------------------- shapes
def corner_normals(V, T, deg):
    """normal of every triangle corner, smooth over edges flatter than deg"""
    A = V[T]
    fn = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
    ar = np.linalg.norm(fn, axis=1)
    fu = fn / np.maximum(ar, 1e-12)[:, None]
    if deg <= 0:
        return np.repeat(fu, 3, 0)
    _, inv = np.unique(np.round(A.reshape(-1, 3), 4), axis=0, return_inverse=True)
    inv = np.asarray(inv).reshape(-1)
    o = np.argsort(inv, kind="stable")
    st = np.flatnonzero(np.r_[True, np.diff(inv[o]) > 0])
    n = np.diff(np.r_[st, len(o)])
    out, cos = np.zeros((len(inv), 3)), math.cos(math.radians(deg))
    for k in np.unique(n):
        I = o[st[n == k][:, None] + np.arange(k)]            # groups x k corners at one point
        for q in range(0, len(I), max(1, 400000 // (k * k))):
            J = I[q:q + max(1, 400000 // (k * k))]
            f = fu[J // 3]
            w = (np.einsum("gic,gjc->gij", f, f) > cos) * ar[J // 3][:, None, :]
            out[J] = np.einsum("gij,gjc->gic", w, f)
    ln = np.linalg.norm(out, axis=1)
    out[ln < 1e-9] = np.repeat(fu, 3, 0)[ln < 1e-9]
    return out / np.maximum(np.linalg.norm(out, axis=1), 1e-12)[:, None]


def glb(path, nodes):
    """nodes {name: (V, T, crease in degrees, u per corner or None[, normal per point])}: one mesh and one material each. z up -> glTF y up"""
    bv, ac, me, no, ma, blob = [], [], [], [], [], bytearray()

    def acc(a, ct, ty, tgt, mm=False):
        b = a.tobytes()
        bv.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(b), "target": tgt})
        blob.extend(b + b"\0" * (-len(b) % 4))
        d = {"bufferView": len(bv) - 1, "componentType": ct, "count": len(a), "type": ty}
        if mm:
            d["min"], d["max"] = a.min(0).tolist(), a.max(0).tolist()
        ac.append(d)
        return len(ac) - 1
    for name, (V, T, deg, u, *nv) in nodes.items():
        P, N = V[T].reshape(-1, 3), nv[0][T].reshape(-1, 3) if nv else corner_normals(V, T, deg)
        A = V[T]
        ok = np.repeat(np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1) > 1e-9, 3)
        P, N = P[ok], N[ok]
        sw = lambda q: np.c_[q[:, 0], q[:, 2], -q[:, 1]].astype("<f4")
        uv = np.zeros((len(P), 2), "<f4")
        if u is not None:
            uv[:, 0] = np.asarray(u).reshape(-1)[ok]
        else:
            uv[:] = P[:, :2]
        at = {"POSITION": acc(sw(P), 5126, "VEC3", 34962, True), "NORMAL": acc(sw(N), 5126, "VEC3", 34962), "TEXCOORD_0": acc(uv, 5126, "VEC2", 34962)}
        ma.append({"name": "M_" + name, "doubleSided": True})
        me.append({"name": name, "primitives": [{"attributes": at, "indices": acc(np.arange(len(P), dtype="<u4"), 5125, "SCALAR", 34963), "material": len(ma) - 1}]})
        no.append({"name": name, "mesh": len(me) - 1})
    js = json.dumps({"asset": {"version": "2.0", "generator": "bergama_edge_blocks_v1"}, "scene": 0, "scenes": [{"nodes": list(range(len(no)))}], "nodes": no, "meshes": me,
                     "materials": ma, "accessors": ac, "bufferViews": bv, "buffers": [{"byteLength": len(blob)}]}, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)
    return sum(len(x[1]) for x in nodes.values())


class Bag:
    """collects triangles per material name"""
    def __init__(self):
        self.d = collections.defaultdict(list)

    def add(self, name, V, T):
        self.d[name].append((np.asarray(V, float), np.asarray(T, int)))

    def nodes(self, deg):
        out = {}
        for k, L in self.d.items():
            n = np.cumsum([0] + [len(v) for v, _ in L])
            out[k] = (np.concatenate([v for v, _ in L]), np.concatenate([t + i for (_, t), i in zip(L, n)]), deg, None)
        return out


def frame(x, y, z, head, s=1.0):
    a = math.radians(head)
    R = np.array([(math.cos(a), -math.sin(a), 0), (math.sin(a), math.cos(a), 0), (0, 0, 1)])
    return lambda V: (np.asarray(V, float) * s) @ R.T + (x, y, z)


tube = lambda p, q, r, n=10: trimesh.creation.cylinder(r, segment=[p, q], sections=n)


def ball(c, r, sub=2):
    m = trimesh.creation.icosphere(subdivisions=sub)
    m.apply_scale(r)
    m.apply_translation(c)
    return m


def ring(c, R, r, axis="y"):
    m = trimesh.creation.torus(R, r, major_sections=36, minor_sections=8)
    if axis == "y":
        m.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, (1, 0, 0)))
    m.apply_translation(c)
    return m


def soft_box(sx, sy, sz, c=(0, 0, 0), p=5.0):
    """box with rounded edges (superellipsoid)"""
    m = trimesh.creation.icosphere(subdivisions=3)
    q = m.vertices
    k = (np.abs(q) ** p).sum(1) ** (-1 / p)
    m.vertices = q * k[:, None] * (sx / 2, sy / 2, sz / 2) + c
    return m


def bicycle(add, col):
    d, m = "hex__26282A_70", "hex__%s_40" % col
    for x in (-0.52, 0.55):
        add(d, ring((x, 0, 0.345), 0.325, 0.02))
        add("hex__B9BAB8_35", tube((x, -0.05, 0.345), (x, 0.05, 0.345), 0.02))
        for k in range(12):
            a = k * math.pi / 6
            add("hex__B9BAB8_35", tube((x, 0, 0.345), (x + 0.31 * math.cos(a), 0, 0.345 + 0.31 * math.sin(a)), 0.0025, 4))
    bb, st, ht, hb, ra, fa = (-0.08, 0, 0.29), (-0.23, 0, 0.80), (0.33, 0, 0.84), (0.37, 0, 0.70), (-0.52, 0, 0.345), (0.55, 0, 0.345)
    for a, b, r in ((bb, st, .016), (st, ht, .015), (bb, hb, .018), (ht, hb, .02), (hb, fa, .014), (ra, bb, .011), (ra, st, .010)):
        add(m, tube(a, b, r))
    add("hex__B9BAB8_35", tube(st, (-0.26, 0, 0.90), .013))
    add("hex__6B4C35_60", soft_box(0.27, 0.15, 0.07, (-0.27, 0, 0.93), 2.5))
    add("hex__B9BAB8_35", tube(ht, (0.30, 0, 0.98), .013))
    add("hex__B9BAB8_35", tube((0.30, -0.29, 0.99), (0.30, 0.29, 0.99), .011))
    for s in (-1, 1):
        add("hex__6B4C35_60", tube((0.30, s * 0.19, 0.99), (0.24, s * 0.30, 0.99), .016))
        add(d, tube((-0.08, s * 0.06, 0.29), (-0.08 + s * 0.12, s * 0.09, 0.29 - s * 0.10), .011))
        add(d, soft_box(0.10, 0.07, 0.025, (-0.08 + s * 0.12, s * 0.12, 0.29 - s * 0.10), 4))
    for x0, x1, a0, a1 in ((-0.52, 0, 20, 170), (0.55, 0, 60, 170)):                                # mudguards
        P = [(x0 + 0.365 * math.cos(math.radians(t)), 0, 0.345 + 0.365 * math.sin(math.radians(t))) for t in np.linspace(a0, a1, 10)]
        for p, q in zip(P, P[1:]):
            add(m, tube(p, q, .012, 6))
    b = trimesh.creation.box((0.26, 0.34, 0.20))
    b.apply_translation((0.56, 0, 0.88))
    add("hex__A98A60_85", b)


def dog(add, col, rnd):
    c = "hex__%s_90" % col
    m = ball((0, 0, 0), 1.0, 3)
    for ctr, r in (((0.0, 0, 0.40), (0.27, 0.105, 0.115)), ((0.17, 0, 0.41), (0.15, 0.12, 0.145)), ((-0.17, 0, 0.41), (0.13, 0.105, 0.12)), ((0.31, 0, 0.53), (0.10, 0.075, 0.13)),
                   ((0.40, 0, 0.64), (0.105, 0.075, 0.08)), ((0.50, 0, 0.615), (0.075, 0.04, 0.04))):
        q = m.copy()
        q.vertices = q.vertices * r + ctr
        add(c, q)
    add("hex__26221E_50", ball((0.572, 0, 0.625), 0.016, 1))
    for s in (-1, 1):
        q = ball((0, 0, 0), 1.0, 2)
        q.vertices = q.vertices * (0.045, 0.016, 0.075) + (0.355, s * 0.075, 0.645)
        add("hex__6E5438_90", q)
        for x, dx in ((0.19, 0.05 * s), (-0.20, -0.06 * s)):
            add(c, tube((x, s * 0.06, 0.38), (x + dx * 0.4, s * 0.065, 0.20), .034))
            add(c, tube((x + dx * 0.4, s * 0.065, 0.20), (x + dx, s * 0.065, 0.02), .022))
            add(c, soft_box(0.08, 0.05, 0.035, (x + dx + 0.012, s * 0.065, 0.018), 3))
    P = [(-0.28, 0, 0.45), (-0.36, 0.01, 0.52), (-0.42, 0.03, 0.62), (-0.43, 0.05, 0.71)]
    for p, q in zip(P, P[1:]):
        add(c, tube(p, q, .018))
    add("hex__8B4A45_60", ring((0.315, 0, 0.56), 0.083, 0.010, "z"))


def chair(add, col):
    c = "hex__%s_65" % col
    add(c, soft_box(0.42, 0.42, 0.03, (0, 0, 0.445), 8))
    for i in range(3):
        add(c, soft_box(0.02, 0.40, 0.075, (-0.215 - 0.02 * i, 0, 0.60 + 0.105 * i), 8))
    for s in (-1, 1):
        add("hex__4A4D50_45", tube((0.18, s * 0.19, 0.44), (0.21, s * 0.20, 0.0), .011, 8))
        add("hex__4A4D50_45", tube((-0.27, s * 0.19, 0.86), (-0.18, s * 0.19, 0.44), .011, 8))
        add("hex__4A4D50_45", tube((-0.18, s * 0.19, 0.44), (-0.23, s * 0.20, 0.0), .011, 8))


def round_table(add):
    add("hex__DEC19E_55", tube((0, 0, 0.715), (0, 0, 0.74), .36, 36))
    add("hex__4A4D50_45", tube((0, 0, 0.02), (0, 0, 0.715), .022, 12))
    add("hex__4A4D50_45", tube((0, 0, 0.0), (0, 0, 0.02), .22, 28))
    for x, y in ((0.13, 0.12), (-0.14, -0.10)):
        add("hex__F6F4F1_40", tube((x, y, 0.74), (x, y, 0.748), .065, 18))
        add("hex__F6F4F1_40", tube((x, y, 0.748), (x, y, 0.81), .036, 16))
        add("hex__3A2E26_40", tube((x, y, 0.81), (x, y, 0.812), .031, 16))
    for x, c in ((-0.035, "F2F0EA_30"), (0.005, "3B3733_30")):      # salt, pepper and napkins on every table (Aras 26 Dec)
        add("hex__" + c, tube((x, 0.03, 0.74), (x, 0.03, 0.80), .017, 14))
        add("hex__A9ACAE_30", tube((x, 0.03, 0.80), (x, 0.03, 0.815), .017, 14))
    move = trimesh.transformations.translation_matrix
    add("hex__4A4D50_45", trimesh.creation.box((0.12, 0.045, 0.06), move((0.0, -0.04, 0.77))))
    add("hex__F6F4F1_80", trimesh.creation.box((0.11, 0.030, 0.10), move((0.0, -0.04, 0.80))))


def bench(add, l):
    for i in range(4):
        add("site__timber", soft_box(0.095, l, 0.04, (-0.165 + 0.11 * i, 0, 0.43), 10))
    for y in (-l / 2 + 0.25, l / 2 - 0.25):
        add("hex__4A4D50_45", trimesh.creation.box((0.40, 0.05, 0.04), trimesh.transformations.translation_matrix((0, y, 0.39))))
        for x in (-0.17, 0.17):
            add("hex__4A4D50_45", trimesh.creation.box((0.05, 0.05, 0.39), trimesh.transformations.translation_matrix((x, y, 0.195))))


def bird(add, k, rnd):
    """small bird, m; k: pigeon, duck_m, duck_f (floating: waterline at z = 0), heron"""
    def e(c, ctr, r, tilt=0.0):
        m = ball((0, 0, 0), 1.0, 2)
        m.vertices = m.vertices * r
        m.apply_transform(trimesh.transformations.rotation_matrix(math.radians(tilt), (0, 1, 0)))
        m.apply_translation(ctr)
        add("hex__%s_80" % c, m)
    if k == "pigeon":
        c = rnd.choice(("7D848B", "8C9298", "6A7077", "B8B4AE"))
        d = rnd.choice((0.0, 0.0, -0.09))                    # some peck on the ground
        e(c, (0, 0, 0.125), (0.115, 0.058, 0.062), -14 if not d else 12)
        e("4E5A60", (0.095, 0, 0.185 + d), (0.035, 0.030, 0.055))
        e("4E5A60", (0.108, 0, 0.235 + d * 1.6), (0.033, 0.025, 0.026))
        e("3A3D40", (-0.15, 0, 0.10), (0.075, 0.032, 0.012), 10)
        for s in (-1, 1):
            add("hex__A8564A_60", tube((0.01, s * 0.022, 0.08), (0.015, s * 0.026, 0.0), .005, 6))
    elif k in ("duck_m", "duck_f"):
        b, h = ("A9A49B", "2F4A3C") if k == "duck_m" else ("8A6E50", "7A6047")
        e(b, (0, 0, 0.05), (0.24, 0.115, 0.095), -4)
        e("6B4F3E" if k == "duck_m" else b, (0.15, 0, 0.085), (0.10, 0.085, 0.085))
        e(h, (0.215, 0, 0.175), (0.045, 0.040, 0.085))
        e(h, (0.235, 0, 0.245), (0.062, 0.043, 0.046))
        e("C9A24A", (0.305, 0, 0.235), (0.038, 0.022, 0.010), 6)
        e("3F3A36", (-0.23, 0, 0.09), (0.075, 0.055, 0.022), 22)
    else:
        e("9BA3A9", (0, 0, 0.62), (0.26, 0.09, 0.105), -24)      # chest up, the neck starts on it
        P = [(0.18, 0, 0.72), (0.27, 0, 0.84), (0.21, 0, 0.95), (0.25, 0, 1.05)]
        for p, q in zip(P, P[1:]):
            add("hex__C9CCCD_80", tube(p, q, .030, 10))
            e("C9CCCD", q, (.030, .030, .030))
        e("E4E4E2", (0.27, 0, 1.06), (0.065, 0.028, 0.030))
        add("hex__C9A24A_60", trimesh.creation.cone(0.013, 0.15, sections=8, transform=trimesh.transformations.translation_matrix((0.32, 0, 1.055)) @ trimesh.transformations.rotation_matrix(math.pi / 2, (0, 1, 0))))
        for s in (-1, 1):
            add("hex__5E5A4E_70", tube((-0.02, s * 0.03, 0.55), (-0.02 + s * 0.03, s * 0.035, 0.0), .009, 6))


# ---------------------------------------------------------------- the car (the people come from bergama_people_kit_v1.py)
OWN = {"": "1F1F20_80", "Metal - Stainless Steel": "5C7A86_25", "Metal - Iron": "2B2C2E_60", "Paint - Cadmium Orange": "8B2D2D_25"}      # surfaces of the library car: tyres, body, underside, rear lights


def car_in(C, g, th, added):
    fp = os.path.join(G.WORK, "geo_car.pkl")                  # one car on the bridge: "Compact Car" of the Archicad library, read like the site files (dump car PORT PROJECT)
    if C.get("car") and os.path.isfile(fp):
        d = G.load("car")
        e = max(d["el"], key=lambda q: q["box"][3] - q["box"][0] + q["box"][4] - q["box"][1])
        parts = G.tris(e, d["attr"]["Surface"])
        A = np.concatenate([v for v, _, _ in parts])
        m, u = (A[:, :2].min(0) + A[:, :2].max(0)) / 2, np.linalg.eigh(np.cov(A[:, :2].T))[1][:, 1]
        R = np.array([(u[0], -u[1]), (u[1], u[0])])
        for x, y, h in C["car"]:
            f, names = frame(x, y, g(x, y), h), collections.Counter()
            for v, t, n in parts:
                q = f(np.c_[(v[:, :2] - m) @ R, v[:, 2] - A[:, 2].min()])
                n = np.array(n)
                for k in set(n):
                    l = k.lower()
                    c = OWN.get(str(k)) or next((c for w, c in (("glass", "2A3136_10"), ("window", "2A3136_10"), ("tire", "1F1F20_80"), ("tyre", "1F1F20_80"), ("rubber", "1F1F20_80"), ("black", "1F1F20_60"), ("plastic", "2B2C2E_60"), ("chrome", "B9BAB8_30"),
                                             ("alumin", "B9BAB8_35"), ("steel", "B9BAB8_35"), ("metal", "B9BAB8_35"), ("light", "E6E2D6_20"), ("lamp", "E6E2D6_20")) if w in l), "5C7A86_25")
                    th.add("hex__" + c, q, t[n == k])
                    names[k + " = " + c] += int((n == k).sum())
        print("car surfaces:", dict(names))
        added.append("1 car (Archicad 30 library object Compact Car, Graphisoft, CC BY 4.0)")
    elif C.get("car"):
        print("FLAG no car model: geo_car.pkl is missing")


def low_green(RG, ZG, H, st, wl, limit):
    """planted strips between a low walk and the walk above: every separate green whose mean height is less than limit above the water"""
    lab, m = ndimage.label((RG == "lawn") & (ZG > -1e8))
    out = np.zeros(RG.shape, bool)
    for k in range(1, m + 1):
        q = np.argwhere(lab == k)
        if np.mean([ZG[i, j] - wl((i + 0.5) * st - H, (j + 0.5) * st - H) for i, j in q[::max(1, len(q) // 200)]]) < limit:
            out |= lab == k
    return out


def green_banks(b, RG, ZG, H, st, keep_green=None):
    """the site file draws river banks as park green since round 17: green ground that falls to the river is a bank, not a lawn. RG is changed in place"""
    green = np.isin(RG, ("lawn", "bank", "ground")) & (ZG > -1e8)
    if keep_green is not None:
        green &= ~keep_green
    if not (RG == "riverbed").any() or not (RG == "lawn").any():
        return b
    k = ndimage.distance_transform_edt(~green, return_indices=True)[1]
    gx, gy = np.gradient(ndimage.gaussian_filter(ZG[k[0], k[1]], 0.3 / st), st)
    steep = green & ((np.hypot(gx, gy) > 0.24) | (RG == "bank"))
    steep = ndimage.binary_opening(ndimage.binary_closing(np.pad(steep, 8), iterations=int(0.6 / st)), iterations=int(0.3 / st))[8:-8, 8:-8] & green
    lab, m = ndimage.label(steep)
    keep = [q for q in np.unique(lab[ndimage.binary_dilation(RG == "riverbed", iterations=int(0.5 / st))]) if q]
    new = np.isin(lab, keep) & (RG == "lawn")
    if new.sum() * st * st < 2:
        return b
    F, n = {r: list(L) for r, L in b["faces"].items()}, len(ZG)
    lawn, F["lawn"] = F.get("lawn", []), []
    F.setdefault("bank", [])
    for v, t, e in lawn:
        v, t = trimesh.remesh.subdivide_to_size(np.asarray(v, float), t, 0.28, max_iter=12)
        c = np.clip(((v[t].mean(1)[:, :2] + H) / st).astype(int), 0, n - 1)
        q = new[c[:, 0], c[:, 1]]
        for r_, w in (("lawn", ~q), ("bank", q)):
            if w.any():
                F[r_].append((v, t[w], e))
    RG[new] = "bank"
    return dict(b, faces={r: L for r, L in F.items() if L})


def natural_bank(b, RG, ZG, H, st, soft, added, foot):
    """the straight slope of the site file gets the shape of a real river bank: rounded at the top, flatter towards the water, a planted foot running out into the river (Aras 25 Dec; shape after his reference board no. 2).
    The path edge stays, the ground is only raised, never lowered. RG and ZG are changed in place"""
    rk = RG == "rock"
    if rk.any():                                             # boulders of the site file that this picture leaves out: closed with the ground around them, or they leave pits
        R_ = ndimage.distance_transform_edt(ndimage.binary_dilation(rk, iterations=2) & np.isin(RG, ("rock", "bank", "ground", "riverbed")), return_indices=True)[1]
        fill = ndimage.binary_dilation(rk, iterations=2) & np.isin(RG, ("rock", "bank", "ground", "riverbed"))
        RG[fill], ZG[fill] = RG[R_[0], R_[1]][fill], ZG[R_[0], R_[1]][fill]
    bank, bed = RG == "bank", RG == "riverbed"
    land = np.isin(RG, ("lawn", "quay", "pavers", "kerb", "cycle", "ground", "path", "terrace", "asphalt", "step", "concrete", "deck")) & (ZG > -1e8) & ndimage.binary_dilation(bank, iterations=int(0.3 / st))
    if not land.any() or not bed.any():
        return b
    J0 = ndimage.distance_transform_edt(~bed, return_indices=True)[1]
    low = np.isin(RG, ("ground", "lawn")) & (ZG > -1e8) & (ZG < ZG[J0[0], J0[1]] + 0.6)   # scraps of ground at the foot are part of the bank, not its top
    lab, m = ndimage.label(np.isin(RG, ("ground", "lawn", "kerb")))
    if m:                                                    # ... and so are single scraps in the middle of it, or they leave pits
        size = ndimage.sum_labels(np.ones_like(lab), lab, np.arange(m + 1)) * st * st
        edge = ndimage.binary_dilation(np.isin(RG, ("quay", "pavers", "cycle", "path", "terrace", "asphalt", "step", "concrete", "deck")), iterations=int(0.3 / st))
        low |= (size[lab] < 4.0) & (lab > 0) & ~np.isin(lab, np.unique(lab[edge & (lab > 0)]))
    land &= ~low
    bank = bank | (low & ndimage.binary_dilation(bank, iterations=int(0.5 / st)))
    if not land.any():
        return b
    D, I = ndimage.distance_transform_edt(~land, return_indices=True)
    Db, J = ndimage.distance_transform_edt(~bed, return_indices=True)
    Dk, K = ndimage.distance_transform_edt(~bank, return_indices=True)
    D, sm = D * st, lambda A: ndimage.gaussian_filter(A, 0.8 / st, mode="nearest")
    W = sm((D + Db * st)[K[0], K[1]])                        # width of the slope as drawn
    top = np.where(RG == "deck", ZG[K[0], K[1]], ZG)          # a deck stands above its bank: the bank starts at its own upper edge
    zt, zb = sm(top[I[0], I[1]]), sm(ZG[J[0], J[1]])
    n = len(ZG)
    X = (np.arange(n) + 0.5) * st - H
    wavy = np.array([[soft(1, x + 50, y + 9, 4.6) for y in X] for x in X])
    t = np.clip(D / (W + foot * np.maximum(zt - zb, 0) * (0.65 + 0.8 * wavy)), 0, 1)
    u = np.linspace(0, 1, 201)
    q = np.minimum(u / 0.24, 1) * (1 - 0.90 * u)             # steepness along the slope: none at the top, most in the upper third, little at the foot
    f = 1 - np.cumsum(q) / q.sum()
    rough = np.array([[0.70 * (soft(0, x, y, 1.9) - 0.5) + 0.20 * (soft(2, x, y, 0.8) - 0.5) for y in X] for x in X])
    Z = zb + (zt - zb) * np.interp(t, u, f) + rough * np.clip(D / 0.8, 0, 1) * np.clip((1 - t) / 0.25, 0, 1)
    near = (bank | bed) & (t < 1) & (Dk * st < 9)
    Dh = ndimage.distance_transform_edt(~np.isin(RG, ("terrace", "wall", "step", "quay", "pavers", "concrete", "deck", "bridge")))
    near &= ~bed | (Dk < Dh)                                 # the foot runs out from a bank, never from below a terrace or a wall
    Z = np.where(near, np.maximum(Z, ZG), ZG)
    grown = near & (Z > ZG + 0.03)
    k = ndimage.distance_transform_edt(~near, return_indices=True)[1]
    Zs = np.where(near, Z, Z[k[0], k[1]])
    at = lambda p: ndimage.map_coordinates(Zs, ((p[:, :2].T + H) / st - 0.5), order=1, mode="nearest")
    out = {"bank": [], "riverbed": [], "ground": []}
    for role in out:
        for v, tr, e in b["faces"].get(role, []):
            v, tr = trimesh.remesh.subdivide_to_size(np.asarray(v, float), tr, 0.28, max_iter=12)
            c = np.clip(((v[:, :2] + H) / st).astype(int), 0, n - 1)
            in_, old = near[c[:, 0], c[:, 1]], v[:, 2].copy()
            w = np.clip(D[c[:, 0], c[:, 1]] / 0.4, 0, 1)
            v[:, 2] = np.where(in_, np.maximum(old, old + w * (at(v) - old)), old)
            up = (v[:, 2] - old)[tr].max(1) > 0.03
            for r_, m in ((role, ~up), ("bank", up)):
                if m.any():
                    out[r_].append((v, tr[m], e))
    cut = list(b["cut"])                                     # the black cut face follows the new ground
    for ax in (0, 1):
        for sd in (0, n - 1):
            g_ = grown[sd, :] if ax == 0 else grown[:, sd]
            z1, z0 = (Z[sd, :], ZG[sd, :]) if ax == 0 else (Z[:, sd], ZG[:, sd])
            V, T = [], []
            for i in range(n - 1):
                if g_[i] or g_[i + 1]:
                    a = (H + 0.003) * (1 if sd else -1)
                    P = [(X[i], z0[i] - 0.35), (X[i + 1], z0[i + 1] - 0.35), (X[i + 1], z1[i + 1] - 0.05), (X[i], z1[i] - 0.05)]
                    m = len(V)
                    V += [(a, p, z) if ax == 0 else (p, a, z) for p, z in P]
                    T += [(m, m + 1, m + 2), (m, m + 2, m + 3)] if (sd > 0) == (ax == 0) else [(m, m + 2, m + 1), (m, m + 3, m + 2)]
            if V:
                cut.append((np.array(V, float), np.array(T)))
    ZG[near], RG[grown] = Z[near], "bank"
    added.append("river bank shaped: rounded top, foot up to %.1f m further into the river (the site file has a straight slope)" % float(((t < 0.97) * (Dk * st))[near & bed].max() if (near & bed).any() else 0))
    return dict(b, cut=cut, faces=dict(b["faces"], **{k: v for k, v in out.items() if v}))


def broken_rock(rb):
    """one boulder of about 1 m radius: a broken block with flat faces and worn edges"""
    P_ = np.array([[rb.gauss(0, 1) for _ in range(3)] for _ in range(rb.randint(11, 17))])
    P_ /= np.linalg.norm(P_, axis=1)[:, None]
    P_ = np.sign(P_) * np.abs(P_) ** 0.75                    # a little towards a block
    P_ *= np.array((rb.uniform(1.0, 1.35), rb.uniform(0.8, 1.05), rb.uniform(0.62, 0.9)))
    m = trimesh.convex.convex_hull(P_)
    v, t = trimesh.remesh.subdivide_to_size(m.vertices, m.faces, 0.30, max_iter=8)
    m = trimesh.Trimesh(v, t)                                # joined corners, so that the edges can wear off
    trimesh.smoothing.filter_laplacian(m, lamb=0.45, iterations=2)
    q = np.array(m.vertices)
    for f_, a_ in ((2.7, 0.035), (6.3, 0.018), (13.0, 0.008)):
        w_ = [rb.uniform(0, 6.3) for _ in range(3)]
        q *= (1 + a_ * np.sin(q @ (f_, 0.7 * f_, 0.4 * f_) + w_[0]) * np.sin(q @ (-0.5 * f_, f_, 0.8 * f_) + w_[1]))[:, None]
    return q, np.array(m.faces)


def rocky_bank(RG, ZG, H, st, wl, soft, P, th, site, slope, green=0.0, reeds=0.60):
    """steep natural bank: open earth, broken boulders in groups that sit deep in it, gravel round them, a little grass and reed only (Aras 25 Dec: "boulder and dirt mixed"; rock groups after no. 2 of his reference board)"""
    rb, n = random.Random(17), len(ZG)
    bank = RG == "bank"
    ZS = ndimage.gaussian_filter(ZG[tuple(ndimage.distance_transform_edt(~bank, return_indices=True)[1])], 0.25 / st)
    gx, gy = np.gradient(ZS, st)
    room = ndimage.distance_transform_edt(np.pad(np.isin(RG, ("bank", "riverbed", "ground")), 1, constant_values=True))[1:-1, 1:-1] * st
    cells, zfoot = np.argwhere(bank), float(site["site__cut"][0][:, 2].min()) + 0.02
    area = len(cells) * st * st
    group = lambda x, y: 0.62 * soft(0, x + 23, y + 5, 3.4) + 0.38 * soft(1, x + 7, y + 19, 1.5)
    level = float(np.quantile([group((i + 0.5) * st - H, (j + 0.5) * st - H) for i, j in cells[::7]], 0.70 if green else 0.60))      # less than half of the bank carries the groups
    kinds = [broken_rock(rb) for _ in range(28)]
    Q, Rr = np.zeros((0, 3)), np.zeros(0)
    for rad, per, inside_ in ((0.95, 0.10, 1), (0.70, 0.26, 1), (0.50, 0.42, 1), (0.34, 0.60, 0.97), (0.22, 0.85, 0.93), (0.13, 1.8, 0.85), (0.075, 5.0, 0.70)):
        put = 0
        for _ in range(int(area * per * 14)):
            if put >= area * per:
                break
            i, j = cells[rb.randrange(len(cells))]
            r = rad * rb.uniform(0.82, 1.2)
            x, y, z = (i + rb.random()) * st - H, (j + rb.random()) * st - H, ZS[i, j]
            c, up = group(x, y) - level, z - wl(x, y)
            c += 0.16 * max(0.0, 1 - abs(up) / 0.7)           # more stone along the water, washed free
            if (c < 0.02 * rad / 0.3 if rb.random() < inside_ else c > 0.06) or room[i, j] < 0.95 * r or up < -0.45:
                continue
            if len(Q) and (np.linalg.norm(Q - (x, y, z), axis=1) < 0.80 * (Rr + r)).any():
                continue
            Q, Rr, put = np.vstack((Q, (x, y, z))), np.append(Rr, r), put + 1
            q, t = kinds[rb.randrange(len(kinds))]
            N = np.array((-0.75 * gx[i, j], -0.75 * gy[i, j], 1.0)); N /= np.linalg.norm(N)
            a, U = rb.uniform(0, 6.283) if rad < 0.4 else rb.gauss(0, 0.5), np.cross((0, 0, 1.0), N)
            U = U / np.linalg.norm(U) if np.linalg.norm(U) > 1e-6 else np.array((1.0, 0, 0))
            V_ = np.cross(N, U)
            U, V_ = U * math.cos(a) + V_ * math.sin(a), V_ * math.cos(a) - U * math.sin(a)
            q = (q[:, :1] * U + q[:, 1:2] * V_ + q[:, 2:] * N) * r + np.array((x, y, z)) + N * r * rb.uniform(-0.25, 0.18)
            q[:, :2] = np.clip(q[:, :2], -H + 0.004, H - 0.004)
            q[:, 2] = np.maximum(q[:, 2], zfoot)
            th.add("site__" + rb.choice(("rock", "rock", "rock_warm", "rock_dark")), q, t)
    free = lambda x, y, z, k: (np.hypot(Q[:, 0] - x, Q[:, 1] - y) > k * Rr).all()
    ng = nr = nb = 0
    for _ in range(int(area * 60)):                          # thin grass and herbs in patches, mostly beside the stones and towards the path; the earth stays open
        i, j = cells[rb.randrange(len(cells))]
        x, y, z = (i + rb.random()) * st - H, (j + rb.random()) * st - H, float(ZG[i, j])
        up, f = z - wl(x, y), 0.55 * soft(2, x + 3, y + 31, 1.5) + 0.45 * soft(1, x + 13, y + 2, 0.55)
        if up < 0.02 or max(abs(x), abs(y)) > H - 0.12 or f < 0.55 - 0.22 * max(0.0, 1 - room[i, j] / 0.7) or rb.random() > 0.55 or not free(x, y, z, 0.85):
            continue
        k = rb.random()
        P("kit_dry" if k < 0.34 else "kit_mid" if k < 0.62 else "kit_short" if k < 0.80 else "kit_herb" if k < 0.95 else "kit_white", x, y, z - 0.02, rb.uniform(0.14, 0.40))
        ng += 1
    if green:                                                # green patches between the stones (Aras 25 Dec 22:59: "dirt boulder green area mix"): closed in the middle, thin at the rim
        gf = lambda x, y: 0.62 * soft(2, x + 17, y + 11, 2.7) + 0.38 * soft(1, x + 31, y + 2, 0.9)
        cut_ = float(np.quantile([gf((i + 0.5) * st - H, (j + 0.5) * st - H) for i, j in cells[::7]], 1 - green))
        for _ in range(int(area * 75)):
            i, j = cells[rb.randrange(len(cells))]
            x, y = (i + rb.random()) * st - H, (j + rb.random()) * st - H
            c, e = min(1.0, max(0.0, (gf(x, y) - cut_ + 0.05) / 0.16)), H - max(abs(x), abs(y))
            if e < 0.08 or ZG[i, j] - wl(x, y) < 0.03 or rb.random() > c or not free(x, y, 0, 0.72):
                continue
            k = rb.random()
            P("kit_short" if k < 0.50 or e < 0.3 else "kit_mid" if k < 0.80 else "kit_dry" if k < 0.90 else "kit_herb", x, y, float(ZG[i, j]) - 0.02, (0.10 + 0.22 * c * rb.random()) * (1 if e > 0.3 else 0.6))
            ng += 1
        put = []
        for _ in range(int(area * 25)):                      # shrubs stand in the green, beside the stones
            if len(put) >= area / 11:
                break
            i, j = cells[rb.randrange(len(cells))]
            x, y, h = (i + rb.random()) * st - H, (j + rb.random()) * st - H, 0.45 + 0.75 * rb.random() ** 1.6
            if gf(x, y) < cut_ + 0.03 or ZG[i, j] - wl(x, y) < 0.45 or max(abs(x), abs(y)) > H - 0.8 or room[i, j] < 0.7 * h or not free(x, y, 0, 0.9) or any(math.hypot(x - u, y - v) < 0.55 * (h + q) for u, v, q in put):
                continue
            put.append((x, y, h))
            P("kit_shrub", x, y, float(ZG[i, j]) - 0.08, h)
        nb = len(put)
    for _ in range(int(area * (12 if reeds > 0.5 else 60))):
        i, j = cells[rb.randrange(len(cells))]
        x, y, z = (i + rb.random()) * st - H, (j + rb.random()) * st - H, float(ZG[i, j])
        up, f = z - wl(x, y), 0.7 * soft(0, x + 7, y + 31, 2.0) + 0.3 * soft(1, x, y, 0.6)
        if -0.22 < up < REED_UP and f > reeds and max(abs(x), abs(y)) < H - 0.8 and free(x, y, z, 0.8):
            P("reed", x, y, z - 0.03, rb.uniform(1.1, 1.9))
            nr += 1
        elif up > 0.6 and nb < area / 16 and max(abs(x), abs(y)) < H - 0.8 and room[i, j] > 0.6 and free(x, y, z, 1.05) and rb.random() < (0.12 if reeds > 0.5 else 0.024):
            P("kit_mound", x, y, z - 0.05, rb.uniform(0.25, 0.5))
            nb += 1
    return "rocky river bank: open earth with %d stones and boulders in groups (%.1f to %.1f m), %d grass tufts, %d low bushes, %d reed clumps (mean slope as drawn %.0f degrees; the Archicad file has plain ground there)" % (len(Q), 2 * Rr.min(), 2.4 * Rr.max(), ng, nb, nr, slope)


# ---------------------------------------------------------------- the scene
def build(b, log):
    name, H, st = b["name"], b["H"], b["st"]
    C, rnd = SCENE.get(name, EMPTY), random.Random(sum(map(ord, name)))
    it = [(v, t, r) for r, L in b["faces"].items() if r != "water" for v, t, e in L if e["src"] != "canopies"]      # objects of the model (bridge, benches, racks, rocks) laid over the ground heights; canopies stay above
    ZT, KT = G.raster([(v, t) for v, t, _ in it], -H, -H, len(b["ZG"]), st)
    over = (ZT > b["ZG"] + 0.12) & (b["ZG"] > -1e8)
    b = dict(b, ZG=np.where(over, ZT, b["ZG"]), RG=np.where(over, np.array([r for _, _, r in it] + ["?"])[KT], b["RG"]))
    ZG, ZW, RG = b["ZG"], b["ZW"], b["RG"]
    if C.get("auto"):
        C = auto_scene(C, b, random.Random(sum(map(ord, name)) * 7))
    n = len(ZG)
    cell = lambda x, y: (min(n - 1, max(0, int((x + H) / st))), min(n - 1, max(0, int((y + H) / st))))
    g = lambda x, y: float(ZG[cell(x, y)])
    wz = lambda x, y: float(ZW[cell(x, y)])
    out = os.path.join(WORK, name)
    os.makedirs(out, exist_ok=True)
    added, plants, checks = [k[1] + " (outline from the masterplan, not in Archicad yet; level = quay edge)" for k in b["used"] if k[0] == "masterplan"], [], []
    # ---- river banks: mean steepness decides between grass and boulders
    wl, slope, kind_ = water_line(b["ZW"], H, st), None, None
    lat = np.random.RandomState(sum(map(ord, b["name"])) if "name" in b else 5).rand(3, 64, 64)

    def soft(k, x, y, s):                                    # smooth random field 0-1, s = size of its patches in m
        u, v = (x + 40) / s % 63, (y + 40) / s % 63
        i, j = int(u), int(v)
        u, v = [w * w * (3 - 2 * w) for w in (u - i, v - j)]
        L = lat[k]
        return (L[i, j] * (1 - u) + L[i + 1, j] * u) * (1 - v) + (L[i, j + 1] * (1 - u) + L[i + 1, j + 1] * u) * v
    b = dict(b, faces={r: [(np.asarray(v, float) + (0, 0, {"step": 0.004, "wall": 0.003}[r]), t, e) for v, t, e in L] if r in ("step", "wall") else L for r, L in b["faces"].items()})      # treads and wall tops lie in the plane of the paving in the site file: two faces in one plane render black
    strip = low_green(RG, ZG, H, st, water_line(b["ZW"], H, st), C["damp"]) if C.get("damp") else None
    mixed = C.get("bank") in ("mixed", "mixed_green")                         # earth with half-buried boulders instead of the green cover (Aras 25 Dec, natural bank)
    if (C.get("bank") or "grass") in ("grass", "mixed", "mixed_green"):
        b = green_banks(b, RG, ZG, H, st, strip)
    A = np.concatenate([np.asarray(v)[t] for v, t, _ in b["faces"].get("bank", [])]) if b["faces"].get("bank") else np.zeros((0, 3, 3))
    nz = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0])
    ar = np.linalg.norm(nz, axis=1)
    tilt = np.degrees(np.arccos(np.clip(np.abs(nz[:, 2]) / np.maximum(ar, 1e-9), 0, 1)))
    k = (tilt > 15) & (tilt < 85)
    if ar[k].sum() / 2 > (5 if strip is not None else 15):                                 # m2 of real slope
        slope = float((tilt[k] * ar[k]).sum() / ar[k].sum())
        kind_ = "grass" if mixed else C.get("bank") or "grass"
    if kind_ == "grass":
        b = natural_bank(b, RG, ZG, H, st, soft, added, C.get("foot", FOOT))
    if kind_:                                                # above the water: green ground, under the grass blades and between the set stones
        dry, wet_ = [], []
        for v, t, e in b["faces"]["bank"]:
            for T_ in np.asarray(v, float)[t]:
                f = [p[2] - wl(p[0], p[1]) - 0.06 for p in T_]
                n_ = np.cross(T_[1] - T_[0], T_[2] - T_[0])
                if max(f) <= 0 or abs(n_[2]) < 0.05 * np.linalg.norm(n_):
                    wet_.append(T_)
                    continue
                for side, out_ in ((1, dry), (-1, wet_)):    # cut each triangle along the water line
                    P_ = []
                    for i in range(3):
                        p, q, fp, fq = T_[i], T_[(i + 1) % 3], f[i] * side, f[(i + 1) % 3] * side
                        if fp >= 0:
                            P_.append(p)
                        if fp * fq < 0:
                            P_.append(p + (q - p) * fp / (fp - fq))
                    out_ += [np.array((P_[0], P_[i], P_[i + 1])) for i in range(1, len(P_) - 1)]
        pack = lambda L: [(np.concatenate(L), np.arange(3 * len(L)).reshape(-1, 3), None)] if L else []
        b = dict(b, faces=dict(b["faces"], bank=pack(wet_), meadow=pack(dry)))
    if kind_ == "grass":                                     # where library boulders lay: earth again, planted like the rest
        ZK, _ = G.raster([(v, t) for v, t, _ in b["faces"]["bank"] + b["faces"]["meadow"]], -H, -H, len(ZG), st)
        was = (RG == "rock") & (ZK > -1e8)
        ZG[was], RG[was] = ZK[was], "bank"
    if kind_ == "grass" and b["faces"]["meadow"]:            # fine triangles for an even spread of plants
        v, t, _ = b["faces"]["meadow"][0]
        v, t = trimesh.remesh.subdivide_to_size(v, t, 0.24, max_iter=12)
        b = dict(b, faces=dict(b["faces"], meadow=[(v, t, None)]))
    if kind_ == "grass" and sum(np.linalg.norm(np.cross(v[t][:, 1] - v[t][:, 0], v[t][:, 2] - v[t][:, 0]), axis=1).sum() / 2 for v, t, _ in b["faces"]["meadow"] + b["faces"].get("soil", [])) < 10:
        kind_ = None                                         # only a strip under water at the foot of a wall: no bank to plant
    b = dict(b, faces={k: v for k, v in b["faces"].items() if k != "rock"})      # single library boulders of the site file: left out (Aras: boulders only at i2, where the set stones replace them)
    # ---- model surfaces
    site = {}
    dig = {"OLD-WALL": "bridge", "GROUND-EXHIBITION": "soil"}      # ancient walls = old stone, floor of the excavation court = bare earth
    if any(q[2] and q[2]["id"].startswith("GROUND-EXHIBITION") for q in b["faces"].get("ground", [])):
        dig["GROUND-"] = "soil"                               # the terrain that shows beside the court floor is the same earth
    split = {}
    for r, L in b["faces"].items():
        for q in L:
            split.setdefault(next((n for i, n in dig.items() if q[2] and q[2]["id"].startswith(i)), r), []).append(q)
    for r, L in split.items():
        if r == "water" or not L:
            continue
        k = np.cumsum([0] + [len(v) for v, _, _ in L])
        site["site__" + ("soil" if mixed and r == "meadow" else str(r))] = (np.concatenate([v for v, _, _ in L]), np.concatenate([t + i for (_, t, _), i in zip(L, k)]), 32, None)
    kc = np.cumsum([0] + [len(v) for v, _ in b["cut"]])
    site["site__cut"] = (np.concatenate([v for v, _ in b["cut"]]), np.concatenate([t + i for (_, t), i in zip(b["cut"], kc)]), 0, None)
    # ---- water: closed body = top (depth stored per corner) + sides
    ZB, _ = G.raster([(v, t) for v, t, _ in b["faces"].get("riverbed", []) + b["faces"].get("bank", []) + b["faces"].get("meadow", [])], -H, -H, n, st)
    Vw, Tw = [], []
    for v, t, _ in b["faces"].get("water", []):
        v2, t2 = trimesh.remesh.subdivide_to_size(v, t, 0.35, max_iter=12)
        Tw.append(t2 + sum(map(len, Vw)))
        Vw.append(v2)
    wat = {}
    if Vw:
        V, T = np.concatenate(Vw), np.concatenate(Tw)
        i = np.clip(((V[:, :2] + H) / st).astype(int), 0, n - 1)
        zb = ZB[i[:, 0], i[:, 1]]
        dep = np.where(zb > -1e8, np.clip(V[:, 2] - zb, 0, 3), 0.2)
        wat["water__top"] = (V, T, 20, dep[T])
        ks = np.cumsum([0] + [len(v) for v, _ in b["wside"]])
        if b["wside"]:
            wat["water__side"] = (np.concatenate([v for v, _ in b["wside"]]), np.concatenate([t + q for (_, t), q in zip(b["wside"], ks)]), 0, None)
            back = [(v, t) for v, t in b["wside"] if v[:, 0].max() < -H + 0.01 or v[:, 1].min() > H - 0.01]      # the two far sides, seen from inside through the water: the bed goes on there, no white background
            if back:
                ks = np.cumsum([0] + [len(v) for v, _ in back])
                wat["water__riverbed_back"] = (np.concatenate([v for v, _ in back]), np.concatenate([t[:, ::-1] + q for (_, t), q in zip(back, ks)]), 0, None)
    # ---- people
    th, cast, crowd, hands = Bag(), PK.Cast(WORK), [], {}

    def person(role, child, at, head, s, col, pitch=0.0):    # one figure of the people kit in its place; at = point under the hips, on the ground of the figure
        nm, again = role if isinstance(role, tuple) else cast.pick(role, child)
        d, c_, _ = cast.dressed(nm, again, col)
        q = math.radians(pitch)
        Q = np.array([(1, 0, 0), (0, math.cos(q), math.sin(q)), (0, -math.sin(q), math.cos(q))])      # up the slope with the front (-y)
        f, r = frame(at[0], at[1], at[2], head + 90, s), frame(0, 0, 0, head + 90)
        V, T = f(d["V"] @ Q.T), d["T"]
        crowd.append((V, r(d["N"] @ Q.T), T, c_))
        k = (d["part"] == "skin") & (np.abs(d["V"][T].mean(1)[:, 2] / d["V"][:, 2].max() - 0.5) < 0.12)
        return V[np.unique(T[k])] if k.any() else V[:1]

    def fit(role, child):                                     # figure for a role, its seat height, its own height
        r = cast.pick(role, child)
        d, _, seat_ = cast.dressed(*r, (0, 0, 0, 0))
        return r, seat_, float(d["V"][:, 2].max())
    for nm, x, y, turn, s, col in C["sit"]:
        r_, hip, _ = fit(nm, s < 0.9 and not (C.get("auto") or {}).get("grown"))      # grown=1: no child alone at the water
        s = 1.0
        if not C.get("auto") and g(x - 0.3, y) - g(x + 0.3, y) < 0.3:
            print("FLAG no seat edge at %.2f, %.2f: %s left out" % (x, y, nm))
            continue
        a = math.radians(turn)
        zs_ = g(x - 0.25 * math.cos(a), y - 0.25 * math.sin(a)) - 0.012
        room = zs_ - max(f_(x + 0.35 * math.cos(a), y + 0.35 * math.sin(a)) - q for f_, q in ((g, 0.0), (wz, 0.12)))      # feet may dip into the water
        if 0.88 * s * hip < room + 0.02 < s * hip:           # a little less room under the seat: a slightly smaller figure instead of feet in the ground
            s = (room + 0.02) / hip
        z = zs_ - hip * s
        V_ = cast.dressed(*r_, (0, 0, 0, 0))[0]["V"]
        o = -s * float(np.clip(-V_[V_[:, 2] < hip - 0.08, 1].max() - 0.012, 0.15, 0.40))      # hips so far behind the edge that the lower legs hang free before it
        person(r_, False, (x + o * math.cos(a), y + o * math.sin(a), z), turn, s, col)
        low = max(f_(x + 0.35 * math.cos(a), y + 0.35 * math.sin(a)) for f_ in (g, wz))
        checks.append("%s at %.2f, %.2f: seat %.2f, feet %.2f above the surface below" % (nm, x, y, z + hip * s, z - low))
    for q in C["stand"]:
        nm, x, y, head, h, col = q[:6]
        own = "@" in nm                                      # a new pose: h is the scale of the figure, under 0.95 a child
        r_, _, tall = fit(nm, h < (0.95 if own else 1.45))
        hands[id(q)] = person(r_, False, (x, y, g(x, y) + (0.02 if "lawn" in nm or "knees" in nm else -0.004)), head, h if own else h / tall, col, *q[6:])

    def seated(nm, x, y, zs, turn, col):                      # on a chair or bench: zs = top of the seat, x, y = middle of the hips
        r_, hip, _ = fit(nm, False)
        person(r_, False, (x, y, zs - hip - 0.012), turn, 1.0, col)
        checks.append("%s on a seat at %.2f, %.2f: feet %.2f above the ground" % (nm, x, y, zs - hip - 0.012 - g(x + 0.3 * math.cos(math.radians(turn)), y + 0.3 * math.sin(math.radians(turn)))))
    np_ = len(C["sit"]) + len(C["stand"]) + len(C.get("on_bench", [])) + sum(1 for q in C.get("chair", []) if q[0])
    if np_:
        added.append("%d people (3D figures of the Microsoft Rocketbox library, MIT licence, 1.12-1.84 m)" % np_)

    def group(make, x, y, z, head, s=1.0, lean=0.0):
        f, q = frame(x, y, z, head, s), math.radians(lean)
        R = np.array([(1, 0, 0), (0, math.cos(q), -math.sin(q)), (0, math.sin(q), math.cos(q))])
        make(lambda nm, m: th.add(nm, f(np.asarray(m.vertices) @ R.T), m.faces))
    for x, y, head, pitch, phase, sex, col, bc in C.get("ride", []):      # cyclists on the cycle path
        person("%s@ride:%d" % (sex, phase), False, (x, y, g(x, y)), head, 1.0, col, pitch)
        f, q = frame(x, y, g(x, y) - 0.002, head), math.radians(pitch)
        Q = np.array([(math.cos(q), 0, -math.sin(q)), (0, 1, 0), (math.sin(q), 0, math.cos(q))])
        bicycle(lambda n_, m: th.add(n_, f(np.asarray(m.vertices) @ Q.T), m.faces), bc)
    if C.get("ride"):
        added.append("%d cyclist%s on the cycle path (same figures, bicycle built by this script)" % (len(C["ride"]), "" if len(C["ride"]) == 1 else "s"))
    for x, y, head, lean, col in C.get("bike", []):
        group(lambda a: bicycle(a, col), x, y, g(x, y) - 0.002, head, 1.0, lean)
        if lean > 5:                                         # stand of the parked bicycle
            group(lambda a: a("hex__B9BAB8_35", tube((-0.12, 0.02, 0.28), (-0.16, -0.17, 0.0), .009)), x, y, g(x, y), head)
    for x, y, head, s, col in C.get("dog", []):
        group(lambda a: dog(a, col, rnd), x, y, g(x, y), head, s)
        w = min((q for q in C["stand"] if "Walking" in q[0]), key=lambda q: math.hypot(q[1] - x, q[2] - y))
        K = hands[id(w)]
        K = K[np.argsort(np.hypot(K[:, 0] - x, K[:, 1] - y))[:20]].mean(0)      # the hand on the side of the dog
        N = frame(x, y, g(x, y), head, s)([(0.27, 0, 0.62)])[0]
        L = [K + (N - K) * t - (0, 0, 0.10 * 4 * t * (1 - t)) for t in np.linspace(0, 1, 11)]
        for p_, q_ in zip(L, L[1:]):
            th.add("hex__8B4A45_60", (m_ := tube(p_, q_, .006, 6)).vertices, m_.faces)
        checks.append("leash %.2f m, from a hand %.2f m above the ground" % (np.linalg.norm(N - K), K[2] - g(w[1], w[2])))
    for nm, x, y, head, col, cc in C.get("chair", []):
        group(lambda a: chair(a, cc), x, y, g(x, y), head)
        if nm:
            a_ = math.radians(head)
            seated(nm + (" table" if any(math.hypot(x - u, y - v) < 1.1 for u, v in C.get("table", [])) else ""), x - 0.03 * math.cos(a_), y - 0.03 * math.sin(a_), g(x, y) + 0.46, head, col)
    for x, y in C.get("table", []):
        group(round_table, x, y, g(x, y), rnd.uniform(0, 90))
    for x, y, head, l in C.get("bench", []):
        group(lambda a: bench(a, l), x, y, g(x, y), head)
    for nm, x, y, head, col in C.get("on_bench", []):
        seated(nm, x - 0.25 * math.cos(math.radians(head)), y - 0.25 * math.sin(math.radians(head)), g(x, y) + 0.45, head, col)
    for x, y, col in C.get("ball", []):
        group(lambda a: a("hex__%s_55" % col, ball((0, 0, 0.11), 0.11, 3)), x, y, g(x, y), 0)
    for x, y, k, r in C.get("pigeon", []):
        for i in range(k):
            a_, q = 2.4 * i + rnd.uniform(-.4, .4), r * math.sqrt((i + 0.5) / k)
            u, v = x + q * math.cos(a_), y + q * math.sin(a_)
            group(lambda a: bird(a, "pigeon", rnd), u, v, g(u, v), rnd.uniform(0, 360), rnd.uniform(0.95, 1.08))
    for x, y, head, m_ in C.get("duck", []):
        group(lambda a: bird(a, "duck_m" if m_ else "duck_f", rnd), x, y, wz(x, y), head)
    for x, y, head in C.get("boat", []):                      # folded paper boats
        V = [(-0.14, 0, 0.07), (0.14, 0, 0.07), (-0.06, 0.045, 0.05), (0.06, 0.045, 0.05), (-0.06, -0.045, 0.05), (0.06, -0.045, 0.05), (-0.07, 0, 0), (0.07, 0, 0), (0, 0, 0.13)]
        T = [(0, 6, 2), (2, 6, 7), (2, 7, 3), (3, 7, 1), (0, 4, 6), (4, 7, 6), (4, 5, 7), (5, 1, 7), (2, 3, 8), (4, 8, 5), (2, 8, 4), (3, 5, 8)]
        th.add("hex__EFEDE6_80", frame(x, y, wz(x, y) - 0.01, head)(V), T)
    if C.get("boat"):
        added.append("%d paper boats" % len(C["boat"]))
    for x, y, head in C.get("heron", []):
        group(lambda a: bird(a, "heron", rnd), x, y, g(x, y), head)
    for x, y, head, col in C.get("bag", []):
        def mk(a, col=col):
            a("hex__%s_80" % col, soft_box(0.34, 0.15, 0.25, (0, 0, 0.125), 4))
            for s_ in (-1, 1):
                r_ = ring((0, s_ * 0.05, 0.24), 0.085, 0.009)
                a("hex__4A3A2C_60", r_)
        group(mk, x, y, g(x, y), head)
    for x, y, head, lx, ly, col in C.get("rug", []):
        def mk(a, lx=lx, ly=ly, col=col):
            q = soft_box(ly, lx, 0.022, (0, 0, 0.011), 14)
            a("hex__%s_95" % col, q)
            for t in (-0.38, -0.19, 0.0, 0.19, 0.38):
                a("hex__E4DCC8_95", soft_box(ly * 0.99, 0.035, 0.024, (0, t * lx, 0.0125), 14))
        if C.get("picnic"):                                  # on the lawn: the blanket follows the slope
            f = frame(x, y, 0.0, head)

            def lay(nm, m):
                m = m.subdivide().subdivide() if len(m.faces) < 700 else m
                V = f(m.vertices)
                V[:, 2] += [g(a_, b_) + 0.035 for a_, b_ in V[:, :2]]
                th.add(nm, V, m.faces)
            mk(lay)
        else:
            group(mk, x, y, g(x, y), head)
    for x, y, head, col in C.get("cushion", []):
        group(lambda a: a("hex__%s_95" % col, soft_box(0.42, 0.42, 0.09, (0, 0, 0.045), 3.2)), x, y, g(x, y), head)
    for x, y in C.get("cup", []):
        def mk(a):
            c_ = trimesh.creation.cone(0.052, 0.45, sections=20)
            a("hex__F1EDE8_50", tube((0, 0, 0), (0, 0, 0.105), .037, 18))
            a("hex__8B6A4A_60", tube((0, 0, 0.03), (0, 0, 0.075), .0385, 18))
            a("hex__3A2E26_50", tube((0, 0, 0.105), (0, 0, 0.113), .039, 18))
        group(mk, x, y, g(x, y), 0)
    for x, y, head in C.get("book", []):
        def mk(a):
            for s_ in (-1, 1):
                q = trimesh.creation.box((0.20, 0.145, 0.012))
                q.apply_transform(trimesh.transformations.rotation_matrix(math.radians(6 * s_), (1, 0, 0)))
                q.apply_translation((0, s_ * 0.073, 0.014))
                a("hex__F1EDE8_80", q)
            q = trimesh.creation.box((0.212, 0.305, 0.004))
            q.apply_translation((0, 0, 0.003))
            a("hex__5C7A86_60", q)
        group(mk, x, y, g(x, y), head)
    added += ["%d %s" % (len(C[k]), t) for k, t in (("bike", "bicycles"), ("dog", "dog"), ("bag", "bags"), ("rug", "blankets"), ("cushion", "cushions"), ("cup", "cups"), ("book", "open books"), ("chair", "movable chairs"), ("table", "small round tables"), ("bench", "movable timber benches"), ("ball", "ball"), ("duck", "ducks"), ("heron", "heron")) if C.get(k)]
    if C.get("pigeon"):
        added.append("%d pigeons" % sum(q[2] for q in C["pigeon"]))
    car_in(C, g, th, added)
    # ---- plants
    P = lambda kind, x, y, z, h, yaw=None, w=1.0: plants.append([kind, round(x, 3), round(y, 3), round(z, 3), round(h, 3), round(rnd.uniform(0, 360) if yaw is None else yaw, 1), w])
    own = collections.Counter()
    for q in b["plants"]:                                    # the plants of the Archicad files at their own place, height and kind
        l = q["lib"].lower()
        kind = "reed" if "reed" in l else "tree" if "tree" in l or "pine" in l else "shrub"
        x, y, z = q["at"]
        own[kind] += 1
        if kind == "tree":                                    # species of the same tree in the masterplan layer
            kind = "tree_" + min(C.get("own") or [("willow", 0, 0)], key=lambda w: math.hypot(w[1] - x, w[2] - y))[0]
        ok = []
        for _ in range(150 if kind == "reed" else 1):
            if len(ok) == 22:
                break
            d = 0.5 * (q["w"] or 0.5) if kind == "reed" else 0
            u, v = x + rnd.uniform(-d, d), y + rnd.uniform(-d, d)
            if kind != "reed" or max(abs(u), abs(v)) < H - 0.5 and RG[cell(u, v)] not in ("riverbed", "rock") and -0.35 < g(u, v) - wl(u, v) < REED_UP:       # not in deep water; leaves stay inside the block and on the bank, none in the concrete bed or on a boulder
                ok.append((u, v, g(u, v) if kind == "reed" else z, q["h"] * (rnd.uniform(0.7, 1.05) if kind == "reed" else 1)))
        if kind == "reed" and len(ok) < 6:                   # no single stalks; a clump on dry ground is left out
            continue
        for u in ok:
            P(kind, *u)
    # ---- greens. wild = the strip between path and bank and the bank itself; the rest = kept lawn with flower drifts, low bushes and longer grass at the rims
    bloom = lambda x, y: ("flower", "fl_blue", "fl_yellow", "fl_white")[min(3, int(4 * min(0.999, max(0.0, 1.6 * soft(2, x + 11, y + 7, 2.6) - 0.3))))]      # one kind per drift
    drift = lambda x, y: 0.75 * soft(0, x + 17, y + 9, 1.9) + 0.25 * soft(1, x + 3, y + 21, 0.6)
    many = C.get("flowers", 0.56)                             # lower = more flowers
    green = (RG == "lawn") & ~ndimage.binary_dilation(RG == "wall", iterations=int(0.22 / st))      # no blades over the top of a wall
    near = ndimage.distance_transform_edt(RG != "bank") * st < 4.2 if kind_ == "grass" else np.zeros_like(green)
    tr_ = [(x + u, y + v) for x, y, _ in C.get("picnic", []) for u in (-0.7, 0, 0.7) for v in (-0.7, 0, 0.7)] + [(x, y) for _, x, y, _ in C.get("tree", [])] + [(q["at"][0], q["at"][1]) for q in b["plants"] if "ree" in q["lib"]]
    inside = lambda x, y, r: max(abs(x), abs(y)) < H - r and all(RG[cell(x + r * math.cos(a), y + r * math.sin(a))] in ("lawn", "bank", "ground") for a in np.linspace(0, 6.3, 9))
    nf, nb_ = 0, 0

    slant = lambda q, x, y, a, b_: soft(q, (y + 0.5 * x) / a + 31, (x - 0.5 * y) / b_ + 23, 1.0)      # long patches that run slanting along the slope

    def wild(x, y, z, rw):                                    # one plant of the closed meadow: grass of changing height, leafy herbs between, small flowers spread through it
        up, e = z - wl(x, y), H - max(abs(x), abs(y))
        w = 0.45 * soft(0, x, y, 1.9) + 0.55 * soft(1, x, y, 0.75)
        w = min(1.0, max(0.0, (w - 0.28) / 0.44))             # 0 low hollows, 1 high clumps
        if e < 0.05:
            return 0
        if e > 0.3 and slant(0, x + 5, y + 17, 2.2, 1.1) < 0.27 and rw.random() < 0.8:      # open places where the earth shows
            return 0
        r, f = rw.random(), drift(x, y)
        d_, straw = slant(2, x, y, 2.6, 0.95), slant(1, x + 13, y + 5, 3.0, 1.1) + (0.10 if up > 1.1 else -0.10)
        k = "short" if e < 0.25 else "mid"
        h = (0.11 + 0.30 * w) * rw.uniform(0.75, 1.3)
        if e > 0.5:
            if d_ > 0.80 and up > 0.35 and r < min(0.12, 1.2 * (d_ - 0.80)) or r > 0.9985:      # flowers grow in a few dense patches of one kind, hardly any outside
                k, h = ("white", "yellow", "blue", "white")[int(soft(0, x + 3, y + 37, 5.0) * 8) % 4], (0.28 + 0.26 * w) * rw.uniform(0.85, 1.2)
            elif straw > 0.66 and rw.random() < min(0.6, 5 * (straw - 0.66)):                 # patches of straw-coloured grass, more on the upper half
                k, h = "dry", (0.38 + 0.30 * w) * rw.uniform(0.8, 1.2)
            elif r < 0.03 + 0.16 * w * w + (0.15 if up < 0.4 else 0):
                k, h = "tall", (0.32 + 0.34 * w) * rw.uniform(0.7, 1.15)
            elif r < 0.52:
                k, h = "short" if r > 0.22 else "herb", (0.12 + 0.14 * w) * rw.uniform(0.8, 1.25)
        else:
            h = min(h, 0.12 if e < 0.25 else 0.32)
        P("kit_" + k, x, y, z - 0.02, h)
        return int(k in ("white", "yellow", "blue"))

    def bushes(cells, per, top, rw, edge):                    # bushes in loose groups, never in a row
        put, out = [], 0
        for _ in range(int(len(cells) * st * st * 40)):
            if out >= len(cells) * st * st / per:
                break
            i, j = cells[rw.randrange(len(cells))]
            x, y = (i + rw.random()) * st - H, (j + rw.random()) * st - H
            if soft(0, x + 29, y + 13, 3.1) < 0.50 or not inside(x, y, edge) or g(x, y) - wl(x, y) < 0.45 or any(math.hypot(x - u, y - v) < 0.9 for u, v in tr_) or any(math.hypot(x - u, y - v) < 0.75 * (r + 0.45) for u, v, r in put):
                continue
            h = (0.35 + 0.65 * rw.random() ** 1.5) * top
            P("kit_shrub", x, y, g(x, y) - 0.10, h)
            put.append((x, y, h))
            out += 1
        return out
    damp = np.zeros_like(green)                               # low green close to the winter water: dense tufts of rush and sedge, purple loosestrife in drifts (no reeds, they need water; no oleander beside a seat)
    if C.get("damp"):
        damp = green & strip
        rd, cells = random.Random(41), np.argwhere(damp)
        edge = ndimage.distance_transform_edt(np.pad(RG == "lawn", 1, constant_values=True))[1:-1, 1:-1] * st
        for _ in range(int(len(cells) * st * st * 62)):
            i, j = cells[rd.randrange(len(cells))]
            x, y = (i + rd.random()) * st - H, (j + rd.random()) * st - H
            if not inside(x, y, 0.10):
                continue
            w, q, e, u = soft(0, x + 7, y + 3, 1.3), soft(2, x + 19, y + 11, 1.7), edge[i, j], rd.random()
            if ZG[i, j] - wl(x, y) > 1.15 + 0.35 * (w - 0.5):  # upper part of the slope: dry meadow grass, herbs and a few low shrubs
                if e > 0.45 and u < 0.012:
                    P("kit_shrub", x, y, g(x, y) - 0.05, rd.uniform(0.40, 0.70))
                elif u < 0.80:
                    k = "kit_short" if e < 0.3 or u < 0.30 else "kit_mid" if u < 0.52 else "kit_dry" if u < 0.64 else "kit_herb" if u < 0.76 else "kit_white"
                    P(k, x, y, g(x, y) - 0.02, rd.uniform(0.12, 0.26) if k == "kit_short" else rd.uniform(0.22, 0.42))
                continue
            if e < 0.35:
                P("kit_short" if u < 0.6 else "kit_mid", x, y, g(x, y) - 0.02, rd.uniform(0.12, 0.26))
            elif q > 0.62 and u < 0.16:
                P("kit_purple", x, y, g(x, y) - 0.02, rd.uniform(0.60, 0.95))
                nf += 1
            elif w > 0.52 and u < 0.42:
                P("kit_tall", x, y, g(x, y) - 0.02, rd.uniform(0.45, 0.80))
            elif u < 0.62:
                P("kit_mid", x, y, g(x, y) - 0.02, rd.uniform(0.25, 0.48))
            elif u < 0.82:
                P("kit_herb", x, y, g(x, y) - 0.02, rd.uniform(0.18, 0.34))
        added.append("planted slope behind the low walk (%.0f m2): rush, sedge and purple loosestrife low down, meadow grass, herbs and low shrubs higher up" % (len(cells) * st * st))
    green &= ~damp
    law = np.argwhere(green & ~near)
    rl = random.Random(23)
    if len(law):
        m2 = len(law) * st * st
        rim = ndimage.distance_transform_edt(np.pad(RG == "lawn", 1, constant_values=True))[1:-1, 1:-1] * st
        for _ in range(int(m2 * 120)):
            i, j = law[rl.randrange(len(law))]
            x, y = (i + rl.random()) * st - H, (j + rl.random()) * st - H
            if not inside(x, y, 0.09) or any(math.hypot(x - u, y - v) < 1.05 for u, v, _ in C.get("picnic", [])):
                continue
            e, r = rim[i, j], rl.random()
            if drift(x, y) > many and e > 0.25 and r < 0.075 and inside(x, y, 0.2) and max(abs(x), abs(y)) < H - 0.6:
                P(bloom(x, y), x, y, g(x, y) - 0.01, rl.uniform(0.22, 0.42))
                nf += 1
            elif r < 0.02 + 0.10 * max(0.0, drift(x, y) - many) and inside(x, y, 0.3):
                P(rl.choice(("tall", "straw", "tall")), x, y, g(x, y) - 0.02, rl.uniform(0.22, 0.45))
            else:
                P("kit_short", x, y, g(x, y) - 0.01, rl.uniform(0.07, 0.12) * (1.5 if e < 0.3 else 1.0))
        nb_ += bushes(law, 7.0, 1.15, rl, 0.42)
        added.append("grass on the modelled green (%.0f m2)" % m2)
    law = np.argwhere((green | (RG == "ground") & (ZG > np.where(ZW > -1e8, ZW, -1e9))) & near)
    for _ in range(int(len(law) * st * st * COVER * (0.2 if mixed else 1))):
        i, j = law[rl.randrange(len(law))]
        x, y = (i + rl.random()) * st - H, (j + rl.random()) * st - H
        if inside(x, y, 0.06):
            nf += wild(x, y, g(x, y), rl)
    if len(law):
        nb_ += bushes(law, 8.0, 0.80, rl, 0.45)
    if b["B"].get("seats"):                                  # the seats stand in planting: clumps at the sides and behind; the front edge stays free to sit
        rs, D, ns = random.Random(5), RG == "deck", 0
        for i, j in np.argwhere(ndimage.binary_dilation(D, iterations=9) & ~ndimage.binary_dilation(D, iterations=2) & (RG == "lawn")):
            front = D[max(0, i - 11):i, j].any()             # timber on the land side of this place = the side where people sit
            if rs.random() > (0.02 if front else 0.13):
                continue
            x, y = (i + rs.random()) * st - H, (j + rs.random()) * st - H
            if max(abs(x), abs(y)) < H - 0.25:
                P(rs.choice(("grass2", "flower") if front else ("tall", "straw", "broom", "flower", "fl_blue")), x, y, g(x, y), rs.uniform(0.2, 0.3) if front else rs.uniform(0.35, 0.65))
                ns += 1
        added.append("%d plants around the seats" % ns)
    for k, x, y, h in C.get("tree", []):
        P("tree_" + k, x, y, g(x, y) - 0.05, h)               # roots under the grass
    if C.get("tree"):
        added.append("trees: %s (%s)" % (", ".join("%s %.1f m" % (q[0], q[3]) for q in C["tree"]), SPECIES_SRC))
    nr = 0
    for x, y, wx, wy, k in C.get("reeds", []):
        ok = []
        for _ in range(k * 9):
            a, r = rnd.uniform(0, 6.283), math.sqrt(rnd.random())
            u, v = x + wx * r * math.cos(a), y + wy * r * math.sin(a)
            if max(abs(u), abs(v)) < H - 0.5 and RG[cell(u, v)] == "bank" and -0.3 < g(u, v) - wl(u, v) < REED_UP:
                ok.append((u, v, g(u, v), rnd.uniform(1.0, 1.75) * (1.12 - 0.45 * r)))
        for q in ok if len(ok) > 12 else []:                  # no single stalks
            P("reed", *q)
            nr += 1
    if nr:
        added.append("%d reed clumps on the bank at the water line (the river has others in Archicad)" % len(C["reeds"]))
    # ---- loose stones and fallen leaves
    base = trimesh.creation.icosphere(subdivisions=2)
    ns = 0
    for x, y, wx, wy, k in C.get("stones", []):
        for _ in range(k):
            u, v = x + rnd.uniform(-wx, wx), y + rnd.uniform(-wy, wy)
            r = 0.03 + 0.08 * rnd.random() ** 2.2
            if abs(u) > H - r - 0.05 or abs(v) > H - r - 0.05 or RG[cell(u, v)] != "riverbed" or RG[cell(u - r, v)] != "riverbed":
                continue
            q = np.array(base.vertices)
            for _k in range(5):                              # flat breaks, then a little noise
                d = np.array([rnd.gauss(0, 1) for _ in range(3)])
                d /= np.linalg.norm(d)
                o = rnd.uniform(0.62, 0.85)
                e = q @ d - o
                q -= np.maximum(e, 0)[:, None] * d * 0.85
            q *= np.array((rnd.uniform(0.9, 1.4), rnd.uniform(0.8, 1.1), rnd.uniform(0.5, 0.75))) * r
            th.add("site__rock", frame(u, v, g(u, v) + r * 0.18, rnd.uniform(0, 360))(q), base.faces)
            ns += 1
    if ns:
        added.append("%d loose stones on the river bed (3-11 cm)" % ns)
    C["boulder"] = [q for q in C.get("boulder", []) if RG[cell(q[0], q[1])] != "riverbed" and not kind_]      # no boulders on the concrete bed
    for x, y, r in C["boulder"]:
        q = np.array(trimesh.creation.icosphere(subdivisions=4).vertices)
        for _k in range(9):
            d = np.array([rnd.gauss(0, 1) for _ in range(3)])
            d /= np.linalg.norm(d)
            q -= np.maximum(q @ d - rnd.uniform(0.6, 0.86), 0)[:, None] * d * 0.8
        for f_, a_ in ((2.3, 0.05), (5.1, 0.025), (11.0, 0.010)):
            w_ = [rnd.uniform(0, 6.3) for _ in range(3)]
            q *= (1 + a_ * np.sin(q @ (f_, 0.7 * f_, 0.4 * f_) + w_[0]) * np.sin(q @ (-0.5 * f_, f_, 0.8 * f_) + w_[1]))[:, None]
        q *= np.array((rnd.uniform(1.0, 1.35), rnd.uniform(0.85, 1.05), rnd.uniform(0.62, 0.8))) * r
        th.add("site__rock", frame(x, y, g(x, y) + r * 0.28, rnd.uniform(0, 360))(q), trimesh.creation.icosphere(subdivisions=4).faces)
    if C.get("boulder"):
        added.append("%d boulders in the water (%.1f-%.1f m; the river has others in Archicad)" % (len(C["boulder"]), 2 * min(q[2] for q in C["boulder"]), 2 * max(q[2] for q in C["boulder"])))
    nl = 0
    for _, tx, ty, h in C.get("tree", []):
        for _ in range(130):
            a, r = rnd.uniform(0, 6.283), abs(rnd.gauss(0, 2.6))
            x, y = tx + r * math.cos(a) + 0.6, ty + r * math.sin(a)
            if abs(x) > H - 0.05 or abs(y) > H - 0.05:
                continue
            l, w = rnd.uniform(0.05, 0.085), rnd.uniform(0.025, 0.04)
            V = np.array([(-l, 0, 0.004), (0, -w, 0.012), (0, 0, 0.004), (0, w, 0.012), (l, 0, 0.012)]) / 1.0
            th.add("hex__%s_85" % rnd.choice(("B08A4E", "9A6B3A", "C2A15E", "7F7A45")), frame(x, y, max(g(x, y), wz(x, y)) + 0.002, rnd.uniform(0, 360))(V), [(0, 1, 2), (0, 2, 3), (1, 4, 2), (2, 4, 3)])
            nl += 1
    rw_ = random.Random(31)                                   # leaves on the water: in loose lines along the current, a few on their own
    wet_ = [(x, y) for x, y in ((rw_.uniform(-H, H), rw_.uniform(-H, H)) for _ in range(3000)) if wz(x, y) > g(x, y) + 0.03]
    line_ = [(*rw_.choice(wet_), rw_.uniform(1.5, 4.0), rw_.uniform(0, 6.3)) for _ in range(6)] if wet_ else []      # middle, half length, bend
    for _ in range(C.get("float_leaves", 0) if wet_ else 0):
        if rw_.random() < 0.85:
            u, v, q, f = rw_.choice(line_)
            t = q * (1 - 2 * rw_.random() ** 0.7) if rw_.random() < 0.5 else q * rw_.uniform(-1, 1)
            x, y, turn_ = u + 0.22 * math.sin(t / 1.3 + f) + rw_.gauss(0, 0.07), v + t, 90 + rw_.gauss(0, 35)
        else:
            (x, y), turn_ = rw_.choice(wet_), rw_.uniform(0, 360)
        if max(abs(x), abs(y)) < H - 0.1 and wz(x, y) > g(x, y):
            l, w = rnd.uniform(0.05, 0.085), rnd.uniform(0.025, 0.04)
            V = np.array([(-l, 0, 0.002), (0, -w, 0.005), (0, 0, 0.002), (0, w, 0.005), (l, 0, 0.004)])
            th.add("hex__%s_60" % rnd.choice(("B08A4E", "9A6B3A", "C2A15E", "7F7A45")), frame(x, y, wz(x, y) + 0.002, turn_)(V), [(0, 1, 2), (0, 2, 3), (1, 4, 2), (2, 4, 3)])
            nl += 1
    if nl:
        added.append("%d fallen leaves" % nl)
    # ---- reeds in loose groups with open water edge between them, tall in the middle and low at the rim; low wet grass in between (Aras: no hard barrier)
    rr = random.Random(11)
    rd = [q for q in plants if q[0] == "reed"]
    if rd:
        plants[:] = [q for q in plants if q[0] != "reed"]
        F = [0.7 * soft(0, q[1], q[2], 1.9) + 0.3 * soft(1, q[1], q[2], 0.6) for q in rd]
        loose = len(rd) < 25 * 2 * H                          # the site file already has loose groups (round 5): only soften them
        cut = float(np.quantile(F, 0.33 if loose else REED_OPEN))
        most = max(0.12, float(np.quantile(F, 0.95)) - cut)
        for q, w in zip(rd, F):
            c = min(1.0, max(0.0, (w - cut) / most))         # 0 at the rim of a group, 1 in its middle
            if rr.random() < (0.06 if c == 0 else (0.45 if loose else 0.12) + 0.38 * c):
                q[4] = round(q[4] * (0.42 + 0.58 * c ** 0.6) * rr.uniform(0.75, 1.12), 3)
                plants.append(q)
            elif rr.random() < 0.10:
                u, v = q[1] + rr.uniform(-0.7, 0.7), q[2] + rr.uniform(-0.7, 0.7)
                if max(abs(u), abs(v)) < H - 0.45 and RG[cell(u, v)] == "bank" and -0.05 < g(u, v) - wl(u, v) < 0.6:
                    P(rr.choice(("tall", "sedge", "grass", "straw")), u, v, g(u, v) - 0.03, rr.uniform(0.18, 0.5))
        added.append("reeds thinned to loose groups with open edge between them (%d of %d tufts drawn)" % (sum(q[0] == "reed" for q in plants), len(rd)))
    # ---- the bank itself: closed grass cover with some taller meadow grass and flowers, or stone boulders set side by side
    rb = random.Random(7)
    if kind_ == "grass" and mixed:
        added.append(rocky_bank(RG, ZG, H, st, wl, soft, P, th, site, slope, 0.42 if C["bank"] == "mixed_green" else 0.0, C.get("reeds_from", 0.60)))
    elif kind_ == "grass":
        for r_ in ("meadow",):
            for v, t, _ in b["faces"].get(r_, []):
                A = v[t]
                ar = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1) / 2
                for T_, a_ in zip(A, ar):
                    for _ in range(int(a_ * COVER + rb.random())):
                        p, q = sorted((rb.random(), rb.random()))
                        c = T_[0] * p + T_[1] * (q - p) + T_[2] * (1 - q)
                        if max(abs(c[0]), abs(c[1])) < H - 0.12 and RG[cell(c[0], c[1])] == "bank":
                            nf += wild(c[0], c[1], c[2], rb)
        cells = np.argwhere(RG == "bank")
        rim = ndimage.distance_transform_edt(~np.isin(RG, ("quay", "pavers", "kerb", "cycle", "path", "terrace", "deck", "step", "concrete", "asphalt", "wall"))) * st
        put, area, mass, few = [], len(cells) * st * st, [], 0
        for _ in range(4000):                                 # shrubs in masses of two to five that have grown together, at uneven distances, none alone
            if len(mass) >= max(2, area / 45):
                break
            i, j = cells[rb.randrange(len(cells))]
            x, y = (i + rb.random()) * st - H, (j + rb.random()) * st - H
            if ZG[i, j] - wl(x, y) < 0.8 or max(abs(x), abs(y)) > H - 1.2 or rim[i, j] < 0.9 or any(math.hypot(x - u, y - v) < rb.uniform(3.2, 7.5) for u, v in mass) or any(math.hypot(x - u, y - v) < 1.2 for u, v in tr_):
                continue
            mass.append((x, y))
            q, top, a = rb.randint(3, 5), rb.uniform(1.3, 1.9), rb.uniform(-0.5, 0.5)
            for k in range(q):
                h = top * rb.uniform(0.55, 1.0)
                u, v = x + 0.45 * k * math.sin(a) + rb.uniform(-0.3, 0.3), y + 0.72 * k * math.cos(a) * (-1 if y > 0 else 1) + rb.uniform(-0.15, 0.15)
                if max(abs(u), abs(v)) > H - 0.8 or RG[cell(u, v)] != "bank" or rim[cell(u, v)] < 0.55 * h:
                    continue
                P("kit_shrub", u, v, g(u, v) - 0.10, h)
                put.append((u, v, h))
                nb_ += 1
        for _ in range(int(area * 30)):                       # single low leafy bushes grown together into uneven groups: they give the slope its light and dark
            i, j = cells[rb.randrange(len(cells))]
            x, y = (i + rb.random()) * st - H, (j + rb.random()) * st - H
            c = min(1.0, max(0.0, (0.65 * soft(0, x + 41, y + 3, 2.4) + 0.35 * soft(1, x + 2, y + 8, 1.0) - 0.36) / 0.30))
            up, h = ZG[i, j] - wl(x, y), (0.24 + 0.46 * c) * rb.uniform(0.7, 1.25)
            h = min(h, 0.20 + 0.45 * rim[i, j], 0.35 + 0.9 * max(0.0, up + 0.1))
            if few >= area / 9 or up < 0.35 or c < 0.5 or max(abs(x), abs(y)) + 0.95 * h > H or rim[i, j] < 0.75 * h or any(math.hypot(x - u, y - v) < 0.62 * (h + q) for u, v, q in put):
                continue
            P("kit_mound", x, y, ZG[i, j] - 0.10 * h, h)
            few += 1
            put.append((x, y, h))
        foot = np.array([(i, j) for i, j in cells if -0.22 < ZG[i, j] - wl((i + 0.5) * st - H, (j + 0.5) * st - H) < REED_UP]).reshape(-1, 2)
        nw = 0
        for _ in range(int(len(foot) * st * st * 16)):        # reed belt, dense but broken: groups with open water edge between them
            i, j = foot[rb.randrange(len(foot))]
            x, y = (i + rb.random()) * st - H, (j + rb.random()) * st - H
            c = min(1.0, max(0.0, (0.7 * soft(0, x + 7, y + 31, 2.3) + 0.3 * soft(1, x, y, 0.6) - 0.44) / 0.20))
            if max(abs(x), abs(y)) < H - 0.8 and rb.random() < c:
                P("reed", x, y, ZG[i, j] - 0.03, rb.uniform(1.5, 2.5) * (0.6 + 0.4 * c))
                nw += 1
        for _ in range(int(len(foot) * st * st * 70)):        # wet edge: tall grass thins out into the shallow water, no hard line
            i, j = foot[rb.randrange(len(foot))]
            x, y = (i + rb.random()) * st - H, (j + rb.random()) * st - H
            dz = ZG[i, j] - wl(x, y)
            if max(abs(x), abs(y)) < H - 0.5 and -0.16 < dz < 0.05 and rb.random() < (dz + 0.17) / 0.17 * (0.25 + 0.75 * soft(1, x + 9, y + 2, 0.7)):
                P(rb.choice(("kit_tall", "kit_mid", "kit_mid")), x, y, ZG[i, j] - 0.02, rb.uniform(0.35, 0.75))
        added.append("planted river bank: closed meadow of grasses, leafy herbs and small flowers, %d low leafy bushes, %d reed clumps at the water (mean slope as drawn %.0f degrees; the Archicad file has earth there)" % (len(put), nw, slope))
    elif kind_ == "stone":
        ZK, _ = G.raster([(v, t) for v, t, _ in b["faces"]["bank"] + b["faces"]["meadow"]], -H, -H, n, st)
        ZK = np.where(ZK > -1e8, ZK, np.nan)
        k = max(1, int(round(0.4 / st)))
        gx, gy = [np.full_like(ZK, np.nan) for _ in range(2)]
        gx[k:-k, :] = (ZK[2 * k:, :] - ZK[:-2 * k, :]) / (2 * k * st)
        gy[:, k:-k] = (ZK[:, 2 * k:] - ZK[:, :-2 * k]) / (2 * k * st)
        free = ~np.isnan(ZK) & (np.abs(ZG - ZK) < 0.12)      # only where the bank is the visible ground, not under the paving
        room = ndimage.distance_transform_edt(np.pad(free, 1, constant_values=True))[1:-1, 1:-1] * st      # distance to the upper edge or to the bed; the cut sides do not count
        steep = np.hypot(np.nan_to_num(gx), np.nan_to_num(gy))
        bare = np.argwhere(free)
        cand = np.array([(i, j) for i, j in bare if steep[i, j] > 0.27 or ZK[i, j] - wl((i + 0.5) * st - H, (j + 0.5) * st - H) < 0.5]).reshape(-1, 2)      # also on the flat foot along the water
        zfoot = float(site["site__cut"][0][:, 2].min()) + 0.02         # no stone sticks out under the block
        reeds = np.array([(q[1], q[2]) for q in plants if q[0] == "reed"]).reshape(-1, 2)
        Q, Rr, ico = np.zeros((0, 3)), np.zeros(0), trimesh.creation.icosphere(subdivisions=3)
        for rad, tries in ((0.72, 900), (0.55, 1800), (0.42, 2600), (0.31, 3600), (0.22, 5000), (0.12, 9000)) if len(cand) else ():
            if rad < 0.2:                                    # small stones close the last gaps along the water
                cand = np.array([q for q in cand if ZK[q[0], q[1]] - wl((q[0] + 0.5) * st - H, (q[1] + 0.5) * st - H) < 0.45]).reshape(-1, 2)
                ico = trimesh.creation.icosphere(subdivisions=2)
                if not len(cand):
                    break
            for _ in range(tries):
                i, j = cand[rb.randrange(len(cand))]
                rr_ = rad * rb.uniform(0.88, 1.12)
                x, y, z = (i + rb.random()) * st - H, (j + rb.random()) * st - H, ZK[i, j]
                c_ = 1 / math.hypot(1, steep[i, j])
                if room[i, j] < 0.75 * rr_ * c_ or len(Q) and (np.linalg.norm(Q - (x, y, z), axis=1) < 0.86 * (Rr + rr_)).any():
                    continue
                if rad > 0.2 and len(reeds) and z - wl(x, y) < 0.5 and (np.hypot(*(reeds - (x, y)).T) < 0.35 * rr_ + 0.12).sum() > 2:       # the reeds keep their gaps between the stones
                    continue
                Q, Rr = np.vstack((Q, (x, y, z))), np.append(Rr, rr_)
                q = np.array(ico.vertices)
                for _k in range(10):                         # flat broken faces
                    d = np.array([rb.gauss(0, 1) for _ in range(3)])
                    d /= np.linalg.norm(d)
                    q -= np.maximum(q @ d - rb.uniform(0.62, 0.88), 0)[:, None] * d * 0.85
                for f_, a_ in ((2.3, 0.05), (5.1, 0.025), (11.0, 0.010)):
                    w_ = [rb.uniform(0, 6.3) for _ in range(3)]
                    q *= (1 + a_ * np.sin(q @ (f_, 0.7 * f_, 0.4 * f_) + w_[0]) * np.sin(q @ (-0.5 * f_, f_, 0.8 * f_) + w_[1]))[:, None]
                q *= np.array((rb.uniform(1.10, 1.30), rb.uniform(1.0, 1.15), rb.uniform(0.60, 0.75))) * rr_
                a = rb.uniform(-0.45, 0.45)                  # long side roughly level, flat side on the slope
                N = np.array((-gx[i, j], -gy[i, j], 1.0)) if not np.isnan(gx[i, j] + gy[i, j]) else np.array((0, 0, 1.0))
                N /= np.linalg.norm(N)
                U = np.cross((0, 0, 1.0), N)
                U = U / np.linalg.norm(U) if np.linalg.norm(U) > 1e-6 else np.array((1.0, 0, 0))
                V_ = np.cross(N, U)
                U, V_ = U * math.cos(a) + V_ * math.sin(a), V_ * math.cos(a) - U * math.sin(a)
                q = q[:, :1] * U + q[:, 1:2] * V_ + q[:, 2:] * N + np.array((x, y, z)) + N * 0.12 * rr_
                q[:, :2] = np.clip(q[:, :2], -H + 0.004, H - 0.004)
                q[:, 2] = np.maximum(q[:, 2], zfoot)
                th.add("site__" + rb.choice(("rock", "rock", "rock_warm", "rock_dark")), q, ico.faces)
        for _ in range(int(len(bare) * st * st * 40)):       # short grass in the joints and on the strip above the stones
            i, j = bare[rb.randrange(len(bare))]
            x, y, z = (i + rb.random()) * st - H, (j + rb.random()) * st - H, ZK[i, j]
            if z - wl(x, y) > 0.15 and max(abs(x), abs(y)) < H - 0.3 and (np.linalg.norm(Q - (x, y, z), axis=1) > 0.80 * Rr).all():
                for _k in range(5):
                    P(rb.choice(("grass", "grass", "tall")), x + rb.uniform(-.08, .08), y + rb.uniform(-.08, .08), z - 0.02, rb.uniform(0.14, 0.3))
        added.append("%d stone boulders set on the river bank (%.1f-%.1f m; mean slope %.0f degrees; the Archicad file has earth there)" % (len(Q), 2 * Rr.min(), 2.4 * Rr.max(), slope))
    if nf + nb_:
        added.append("%d flowers in drifts, %d bushes on the greens" % (nf, nb_))
    # ---- all greens in the models of the meadow kit; dense small tufts of the older parts are thinned to the size of the new ones
    rk, old = random.Random(29), plants[:]
    plants.clear()
    for q in old:
        keep, k = KIT.get(q[0], (1.0, q[0]))
        if rk.random() < keep:
            plants.append([k] + q[1:])
    if any(q[2] and q[2]["id"].startswith("GROUND-EXHIBITION") for q in b["faces"].get("ground", [])):      # excavation court: open earth, weeds mostly at the foot of the walls
        rd, dw = random.Random(41), ndimage.distance_transform_edt(~np.isin(RG, ("wall", "kerb"))) * st
        floor, nd = np.argwhere(RG == "ground"), 0
        for _ in range(int(len(floor) * st * st * 26)):
            i, j = floor[rd.randrange(len(floor))]
            x, y = (i + rd.random()) * st - H, (j + rd.random()) * st - H
            if max(abs(x), abs(y)) < H - 0.12 and RG[cell(x, y)] == "ground" and rd.random() < (0.75 if dw[i, j] < 0.35 else 0.07):
                k_, h_ = rd.choice((("kit_short", 0.10), ("kit_short", 0.13), ("kit_mid", 0.20), ("kit_mid", 0.26)))
                plants.append([k_, round(x, 3), round(y, 3), round(g(x, y) - 0.01, 3), round(h_ * rd.uniform(0.8, 1.2), 3), round(rd.uniform(0, 360), 1), 1.0])
                nd += 1
        added.append("%d grass tufts in the excavation court, mostly at the foot of the old walls" % nd)
    MK.make(os.path.join(os.path.dirname(out), "meadow_kit.glb"))
    # ---- files
    fig = PK.palette(crowd) if crowd else {}
    cnt = {"site": glb(os.path.join(out, "site.glb"), site), "water": glb(os.path.join(out, "water.glb"), wat), "people": glb(os.path.join(out, "people.glb"), fig), "things": glb(os.path.join(out, "things.glb"), th.nodes(38))}
    # ---- camera: isometric from the water corner; extent of everything in the picture plane
    el = math.radians(b["up"])
    R = np.array([(S2, S2, 0), (-S2 * math.sin(el), S2 * math.sin(el), math.cos(el)), (S2 * math.cos(el), -S2 * math.cos(el), math.sin(el))])
    pts = [np.concatenate([v for v, _, _, _ in site.values()])] + [x[0] for x in fig.values()]
    for k, x, y, z, h, yaw, w in plants:
        if k.startswith("tree"):
            pts.append(np.array([(x + 0.36 * h * math.cos(a), y + 0.36 * h * math.sin(a), z + h * f) for a in np.linspace(0, 6.28, 9) for f in (0.35, 0.75, 1.0)]))
        elif k in ("kit_reed", "kit_shrub", "kit_mound"):
            pts.append(np.array([(x, y, z + h)]))
    Q = np.concatenate(pts) @ R.T
    lo, hi = Q[:, :2].min(0), Q[:, :2].max(0)
    W, Hp, mg = b["px"][0], b["px"][1], 0.03
    width = max((hi[0] - lo[0]) / (1 - 2 * mg), (hi[1] - lo[1]) / (1 - 2 * mg) * W / Hp)       # metres across the picture
    mid = (lo + hi) / 2
    tgt = R.T @ np.array((mid[0], mid[1], 0.0))
    pix = lambda p: [round(float(((R @ np.asarray(p, float))[0] - mid[0]) / width * W + W / 2), 1), round(float(Hp / 2 - ((R @ np.asarray(p, float))[1] - mid[1]) / width * W), 1)]
    a = math.radians(b["B"]["water"])
    cx, cy = b["B"]["at"]
    sv = lambda x, y: [round(cx + x * math.cos(a) - y * math.sin(a), 3), round(cy + x * math.sin(a) + y * math.cos(a), 3)]
    lab = {}

    def label(k, x, y, z, what):
        lab[k] = {"text": what, "local": [round(float(x), 3), round(float(y), 3), round(float(z), 3)], "pixel": pix((x, y, z)), "survey": sv(x, y) + [round(z, 3)], "z": round(z, 2)}
    for k, x, y, what in C.get("labels", [("water_level", 7.0, -H, b["season"] + " water %.2f"), ("river_bed", H, 2.0, "river bed %.2f")]):       # %.2f = level read from the model
        xi, yi = max(-H + 0.1, min(H - 0.1, x)), max(-H + 0.1, min(H - 0.1, y))
        z = wz(xi, yi) if k.startswith("water") else g(xi, yi)
        label(k, x, y, z, what % z if "%" in what else what)
    sx, sy, sh = C["sun"]
    l = math.hypot(sx, sy)
    # tufts at the edge of the block close to a wall or quay that is higher: their blades would come out through the cut face
    tall_ = ndimage.maximum_filter(ZG, int(0.9 / st) | 1)
    plants[:] = [q for q in plants if not (q[0].startswith("kit_") and max(abs(q[1]), abs(q[2])) > H - 1.0 and RG[cell(q[1], q[2])] != "lawn" and tall_[cell(q[1], q[2])] > q[3] + 1.0)]
    J = {"block": name, "season": b["season"], "size_m": 2 * H, "centre_survey": [cx, cy], "direction_land_to_water_deg": b["B"]["water"],
         "corners_survey": {k: sv(x, y) for k, x, y in (("land_left", -H, -H), ("water_left", H, -H), ("water_right", H, H), ("land_right", -H, H))}, "base_level": b["zb"], "lowest_bed": round(b["bed"], 3),
         "camera": {"type": "orthographic", "elevation_deg": b["up"], "width_m": round(width, 4), "pixels": [W, Hp], "target_local": [round(float(v), 4) for v in tgt], "target_survey": sv(tgt[0], tgt[1]) + [round(float(tgt[2]), 3)],
                    "view_direction_local": [round(float(-v), 5) for v in R[2]]},
         "river_flows_local": [round(0.51 * math.cos(a) - 0.86 * math.sin(a), 3), round(-0.51 * math.sin(a) - 0.86 * math.cos(a), 3)],      # the same as a direction; where x is the bigger part (Tabak bridge block) the river runs along x
         "river_flows_to_local_y": 1 if 0.51 * -math.sin(a) - 0.86 * math.cos(a) > 0 else -1,      # the river falls to the south-east in the whole site: survey direction (0.51, -0.86)
         "axes": "local x = land to water, y = along the bank (90 deg counter-clockwise), z = level in m",
         "sun": {"to_sun_local": [sx / l * math.cos(math.radians(sh)), sy / l * math.cos(math.radians(sh)), math.sin(math.radians(sh))], "height_deg": sh},
         "water_level": round(float(np.median(ZW[(ZW > -1e8) & (ZW > ZG)])), 3), "labels": lab, "plants_from_archicad": dict(own), "additions": added, "triangles": cnt, "plants": plants}
    json.dump(J, open(os.path.join(out, "scene.json"), "w", encoding="utf-8"), ensure_ascii=False)
    log("scene %s: %s triangles; plants %s; from Archicad %s" % (name, cnt, dict(collections.Counter(p[0] for p in plants)), dict(own)))
    for c in checks:
        log("   " + c)
    for x in added:
        log("   added: " + x)
    return J, site, wat, fig, th, R, mid, width


def preview(J, site, wat, fig, th, R, mid, width, path, W=1600, col=None):
    """quick shaded check picture on the processor (no graphics card): same camera as the render"""
    from PIL import Image
    items = []
    cols = dict(cut="171614", riverbed="C6C3BC", bank="8B7D68", deck="D3BFA9", cycle="B9A99C", quay="C9C8C5", terrace="E4DFD4", lawn="8D9A72", meadow="7F9064", soil="8A7558", kerb="ADA89F", step="EADCC4", wall="C9C3BC", ground="8C8060", rock="8E8A84", rock_warm="999080", rock_dark="7A7975", timber="DEC19E", path="CFC6B8", asphalt="8F8F90", pavers="D6D3CC", concrete="C8C5BF", metal="4A4D50", railing="565A5E", bridge="C9BCA4", bridge_road="A9A49A", frame_grey="8F9294", facet="F4F2EE", glass="CBD8DD")
    h = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
    for nm, q in list(site.items()) + list(fig.items()) + list(th.nodes(0).items()):
        k = nm.split("__")[1]
        items.append((q[0], q[1], h(k[:6]) if nm.startswith("hex") else h(cols.get(k, "FF00FF"))))
    for nm, q in wat.items():
        items.append((q[0], q[1], (140, 165, 176) if "top" in nm else (95, 120, 132)))
    ico = trimesh.creation.icosphere(subdivisions=2)
    for k, x, y, z, hh, yaw, w in J["plants"]:
        if k.startswith("tree"):
            items.append((np.array(ico.vertices) * (0.33 * hh, 0.33 * hh, 0.33 * hh) + (x, y, z + 0.66 * hh), ico.faces, (95, 115, 80)))
            t = tube((x, y, z), (x, y, z + 0.5 * hh), 0.09)
            items.append((np.array(t.vertices), t.faces, (90, 75, 60)))
        elif k not in ("kit_short", "kit_mid", "kit_dry", "kit_herb"):
            r = 0.05 if k in ("kit_reed", "kit_tall") else 0.4 * hh if k == "kit_shrub" else 0.9 * hh if k == "kit_mound" else 0.04
            items.append((np.array(((x - r, y, z), (x + r, y, z), (x, y, z + hh), (x, y - r, z), (x, y + r, z))), np.array(((0, 1, 2), (3, 4, 2))),  {"kit_purple": (163, 95, 156), "kit_blue": (110, 130, 200), "kit_yellow": (225, 200, 70), "kit_white": (240, 240, 235), "kit_shrub": (80, 105, 65)}.get(k, (120, 140, 80))))
    n, ext = W, width
    I = [((np.asarray(V) @ R.T) - (mid[0], mid[1], 0), np.asarray(T)) for V, T, _ in items]
    Z, K = G.raster(I, -ext / 2, -ext / 2, n, ext / n)
    gx, gy = np.gradient(np.where(K < 0, 0, Z), ext / n)
    N = np.dstack([-gx, -gy, np.ones_like(Z)])
    N /= np.linalg.norm(N, axis=2)[:, :, None]
    sh = np.clip(N @ (R @ np.array(J["sun"]["to_sun_local"])), 0, 1) * 0.6 + 0.4
    im = np.array([c for _, _, c in items] + [(255, 255, 255)], float)[K] * np.where(K < 0, 1, sh)[:, :, None]
    a = np.clip(im, 0, 255).astype(np.uint8).transpose(1, 0, 2)[::-1]
    d = int(W * (1 - 9 / 16) / 2)
    Image.fromarray(a[d:n - d]).save(path)
