# -*- coding: utf-8 -*-
"""Bergama: room light that throws shadows.  v1, 25 Dec 2026.  Executed in a job for an inside view AFTER bergama_ue5_inside_look_v2.py and before main().
Why    the soft fill of render v1.55 to v1.96 is a grid of points WITHOUT shadows: plants, chairs and tables seem to float (reviewer of Aras, test100)
Fill   the same amount of light x FILL_KEEP, from wide, dim, soft areas under the ceiling that throw shadows
Blue   a light blue area light at every opening in BLUE_OPENINGS, 5 cm on the room side of the glass, facing the room: evening light that falls in
All lights are additions of the picture without a visible body; strengths are drawing choices.
A job may set before main():  FILL_KEEP, BLUE_LUX, BLUE_K, BLUE_OPENINGS = [((x, y, z) middle, (nx, ny) direction into the room, width, height)] in metres of the building file."""
FILL_KEEP, BLUE_LUX, BLUE_K, BLUE_OPENINGS = 0.6, 25.0, 9000.0, []
_rl_shadow = room_lights


def area_light(pos, look_dir, side, w, h, lumens, kelvin):
    """one-sided area light without a body; w runs along side, h across it (cm)"""
    a = spawn(unreal.RectLight, pos, unreal.MathLibrary.make_rot_from_xy(unreal.Vector(*look_dir), unreal.Vector(*side)), "BGA_room")
    c = a.get_component_by_class(unreal.RectLightComponent)
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    ssp(c, intensity_units=unreal.LightUnits.LUMENS, intensity=lumens, use_temperature=True, temperature=kelvin, source_width=w, source_height=h,
        barn_door_length=0.0, attenuation_radius=2500.0, cast_shadows=True)


def room_lights(J, look, more=1.0):
    fill = LOOKS[look].get("fill_share", FILL_SHARE)
    LOOKS[look]["fill_share"] = 0.0                          # the points without shadows give nothing; lamps and added lights of the older scripts stay
    _rl_shadow(J, look, more)
    LOOKS[look]["fill_share"] = fill
    lux, n = FILL_KEEP * fill * LOOKS[look]["room_lux"] * more, 0
    for r in J["rooms"]:
        xs, ys = [p[0] for p in r["poly"]], [p[1] for p in r["poly"]]
        nx, ny = max(1, int(round((max(xs) - min(xs)) / 3.6))), max(1, int(round((max(ys) - min(ys)) / 3.6)))
        dx, dy = (max(xs) - min(xs)) / nx, (max(ys) - min(ys)) / ny
        P = [(min(xs) + (i + .5) * dx, min(ys) + (j + .5) * dy) for i in range(nx) for j in range(ny)]
        P = [p for p in P if inside(p, r["poly"]) and edge(p, r["poly"]) > 0.35]
        for x, y in P:
            half = min(edge((x, y), r["poly"]) - 0.1, 0.42 * min(dx, dy))      # stays inside the walls
            z = r["z0"] * 100 + 150
            hits = [trace(((x + i * half) * 100, -(y + j * half) * 100, z), ((x + i * half) * 100, -(y + j * half) * 100, z + 1200)) for i, j in ((0, 0), (1, 1), (1, -1), (-1, 1), (-1, -1))]
            top = min(h.z if h else r["z1"] * 100 for h in hits)
            area_light((x * 100, -y * 100, top - 5), (0, 0, -1), (0, 1, 0), 200 * half, 200 * half, lux * r["area"] / len(P) / 0.55, LOOKS[look]["room_k"])
            n += 1
    for (x, y, z), (u, v), w, h in BLUE_OPENINGS:
        k = math.hypot(u, v)
        area_light(((x + 0.05 * u / k) * 100, -(y + 0.05 * v / k) * 100, z * 100), (u / k, -v / k, 0), (v / k, u / k, 0), w * 100, h * 100, BLUE_LUX * w * h * 3.0, BLUE_K)
    log(u"%sshadow light: %d soft areas at %.0f lux, %d blue openings" % ("" if n else "FLAG ", n, lux, len(BLUE_OPENINGS)))
