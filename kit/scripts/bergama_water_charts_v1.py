# -*- coding: utf-8 -*-
"""bergama_water_charts_v1.py  (23 Dec 2026): concept sheet A0-2, box "Water balance" (395.5 x 130 mm): four small charts, one after
the other: rain, stream, what the fields need, how big a store would have to be. Runs outside Archicad. Nothing is typed in here:
rain = A1_monthly_climate.csv (WMO normals 1991-2020, station Bergama 17742), stream = A3s_monthly_mean_depth_surveyed_sections.csv
(monthly mean flow 2016-2021 carried over from two gauges, middle of both), fields and store = water_balance_results_default.json
(34.9 ha cotton + 1.34 ha olives inside the study map, drip irrigation; store for a 1-in-5 dry year). None of it depends on the masterplan.
python bergama_water_charts_v1.py --basemap basemap_layers.json --tables <research/rain_river_levels/tables> --out DIR        ends with "RESULT ok" """
import csv, json, os

import bergama_site_maps_v1 as S1
from bergama_site_maps_v1 import INK, Sheet, arg, log, pen

W, H, GAP = 395.5, 121.0, 14.0                                     # the box without the 9 mm of its title
MON = "JFMAMJJASOND"
CROP = "orchard olive + cropland cotton"


def data():
    tb = arg("--tables")
    rain = [float(r["rain_mm"]) for r in csv.DictReader(open(os.path.join(tb, "A1_monthly_climate.csv"), encoding="utf-8")) if len(r["month"]) == 3][:12]
    q = [r for r in csv.DictReader(open(os.path.join(tb, "A3s_monthly_mean_depth_surveyed_sections.csv"), encoding="utf-8")) if r["section"] == "BEGUM1_K4"]
    flow = [(float(r["Q_via_Komurcu_m3s"]) + float(r["Q_via_Ilica_m3s"])) / 2 for r in q]
    j = json.load(open(os.path.join(S1.DATA, "water_balance_results_default.json"), encoding="utf-8"))
    need = [v / 1000.0 for v in j["farm_demand_month_m3"][CROP]["mean"]]
    store = [(k, v / 1000.0) for k, v in j["need_for_target_1in5_dry_m3"][CROP].items()]
    assert len(rain) == len(flow) == len(need) == 12
    return rain, flow, need, store


def chart(s, x, w, title, unit, vals, names, fill, line, top, fmt, marks):
    """thin columns on one baseline; numbers only on the columns in marks"""
    y0, y1 = H - 17.0, 36.0                                        # baseline and top of the plot, mm from the top of the box
    s.text(x, 7.5, title, "drawing_title", bold=True)
    s.text(x, 15.5, unit, "drawing_label", col=INK)
    k = (y0 - y1) / top
    p = w / len(vals)
    b = p * 0.62
    for i, v in enumerate(vals):
        cx = x + p * (i + 0.5)
        if v > 0:
            s.box(cx - b / 2, y0 - v * k, cx + b / 2, y0, line, fill, 0.2)
        s.text(cx, y0 + 6.0, names[i], "drawing_label", al="c")
        if i in marks:
            s.text(cx, y0 - v * k - 2.0, fmt(v), "drawing_label", al="c", bold=True, halo=True)
    s.poly([[(x, y0), (x + w, y0)]], None, INK, 0.3, close=False)


def main():
    log("bergama_water_charts_v1")
    os.makedirs(S1.OUT, exist_ok=True)
    rain, flow, need, store = data()
    log("rain %.1f mm a year; stream %.2f m3/s in January, %.3f in August; fields %.0f thousand m3 a year; store %s" % (
        sum(rain), flow[0], flow[7], sum(need), store))
    s = Sheet("water_balance", W, H)
    w = (W - 3 * GAP) / 4
    wf, wl = pen("water")
    lf, ll = pen("lawn")[0], pen("tree")[0]
    X = [i * (w + GAP) for i in range(4)]
    pk = lambda v: [v.index(max(v)), v.index(min(v))]
    chart(s, X[0], w, "It rains in winter", "Rain, mm a month", rain, MON, wf, wl, 104, lambda v: "%.0f" % v if v > 50 else "%.1f" % v, pk(rain))
    chart(s, X[1], w, "The stream follows", "Average flow, m³ a second, calculated", flow, MON, wf, wl, 2.7, lambda v: "%.1f" % v if v >= 0.05 else "%.2f" % v, [flow.index(max(flow)), 7])
    chart(s, X[2], w, "Fields need it in summer", "36 ha of fields, thousand m³ a month", need, MON, lf, ll, 110, lambda v: "%.0f" % v, [need.index(max(need))])
    chart(s, X[3], w, "What a store would take", "Store size, thousand m³, calculated", [v for _, v in store], [k + " %" for k, _ in store], lf, ll, 385, lambda v: "%.0f" % v, range(len(store)))
    s.text(X[3], H - 2.5, "Share of the need met in a dry year", "drawing_label")
    s.save()
    log("RESULT ok")


S1.OUT = os.path.abspath(arg("--out", "water_charts"))
if __name__ == "__main__":
    main()
