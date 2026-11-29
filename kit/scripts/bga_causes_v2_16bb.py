# -*- coding: utf-8 -*-
r"""Bergama: cause probe for v2.16bb (coordinator JOB 33, 29 Nov 2026, laptop). READ ONLY: no Archicad, no .pln change.
Imports scripts\bergama_acbuild_v2_16bb.py (runpy, its own functions), rebuilds the inputs its seating plan needs the way
its _run does (load_lib, sections cuts, MapBase frame as SITE_POLY, scope "proposal", site_pieces, the survey TIN from
cached\bergama_survey\survey.json, _seat_ground) and runs _seat_plan with a copy that records its stations, gv_, ip_ and
runs. Not rebuilt: the cover plan (COVER_PIECES; _cover_up returns None here, so zb_ below is the survey ground behind,
and "zb_ + up" adds the up of the BUILT cover there = built cover top - built ground) and _seat_tin (the bed mesh points
inside the river; the plain _bed_fn surface is used). Built values from the bga_sweep dump of the scratch copy of
Bergama_AC_v2.16bb_proposal (cached\bga_sweep\sweep_bb_proposal.json).
  py -3 bga_causes_v2_16bb.py [b] [c]
"""
import inspect, json, math, os, runpy, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bga_sweep_v2_1 as S
import numpy as np
from shapely.geometry import Point, Polygon, LineString
from shapely.ops import unary_union
from shapely.strtree import STRtree

HERE = os.path.dirname(os.path.abspath(__file__))
ACB = os.path.join(HERE, "bergama_acbuild_v2_16bb.py")
OUT = os.path.join(S.LOG_DIR, "causes_v2_16bb_2026-11-29.txt")
L = []


def w(s):
    L.append(s)
    print(s, flush=True)


def f(v, n=3):
    return u"-" if v is None or (isinstance(v, float) and np.isnan(v)) else (u"%%.%df" % n) % v


def setup():
    ns = runpy.run_path(ACB, run_name="bga_probe")
    log = []
    L_ = ns["load_lib"](log)
    Sx = ns["read_json"](os.path.join(ns["BERGAMA_ROOT"], "cached", "bergama_sections", "sections.json"), "Sections", log)
    M = ns["read_json"](os.path.join(ns["BERGAMA_ROOT"], "cached", "bergama_mapbase", "mapbase.json"), "MapBase", log)
    ns["SITE_POLY"][:] = [tuple(p[:2]) for p in (M.get("frame") or [])]
    ns["SCOPE"][0] = "proposal"
    cuts = [(c["name"], tuple(c["A"]), tuple(c["B"])) for c in Sx["cuts"]]
    with open(os.path.join(ns["BERGAMA_ROOT"], "cached", "bergama_archicad_proposal", "acbuild.json"), encoding="utf-8") as fh:
        ox, oy = [float(v) for v in json.load(fh)["origin"]]
    ns["ORIGIN"][:] = [ox, oy]
    rects = []
    for name, A, B in cuts:
        Ln, u, n = ns["frame"](A, B)
        rects.append((name, A, B, Ln, u, n))
    SP = ns["site_pieces"](log)
    with open(ns["SURVEY_CACHE"], encoding="utf-8") as fh:
        SV = json.load(fh)
    survey = SV["survey"]
    cp_ = [p for nm_ in L_["SURVEY_LAYERS"] if nm_.startswith("EGRI") for pl in survey.get(nm_, []) for p in pl if p[2] > 1.0]
    box = (min(p[0] for p in cp_), min(p[1] for p in cp_), max(p[0] for p in cp_), max(p[1] for p in cp_))
    SPOLY = ns["SITE_POLY"]
    if SPOLY:
        box = (min(q[0] for q in SPOLY) - 30.0, min(q[1] for q in SPOLY) - 30.0, max(q[0] for q in SPOLY) + 30.0,
               max(q[1] for q in SPOLY) + 30.0)
    spots = {}
    for name in L_["SURVEY_LAYERS"]:
        for pl in survey.get(name, []):
            for p in pl:
                if p[2] > 1.0 and box[0] <= p[0] <= box[2] and box[1] <= p[1] <= box[3]:
                    spots[(int(p[0] // ns["GRID_M"]), int(p[1] // ns["GRID_M"]))] = p
    pts = list(spots.values())
    tp_ = [(p[0] - ox, p[1] - oy, p[2]) for p in pts]
    if not (SV.get("n") == len(pts) and SV.get("origin") == [ox, oy] and SV.get("tri")):
        raise RuntimeError(u"the survey cache does not match the rebuilt points (%s vs %d)" % (SV.get("n"), len(pts)))
    tin = ns["_tin_from"](L_, tp_, SV["tri"])
    ns["_seat_ground"](tin, ox, oy, rects)
    return ns, log, SP, tin, ox, oy


def instrument(ns):
    src = inspect.getsource(ns["_seat_plan"])
    a = u"            sta.append((s, zl, zh, math.hypot(far[0] - p0.x, far[1] - p0.y), zl if zf is None else min(zl, zf), zb_))\n"
    if a not in src:
        raise RuntimeError(u"_seat_plan changed: station line not found")
    src = src.replace(a, a + u"            _DBG_ST.append((s, (p0.x, p0.y), far, nr, pb_, zl, zh, zb_))\n")
    b = u"        st_s = [w / 2.0 + 0.3, Lc.length / 2.0, Lc.length - w / 2.0 - 0.3] if Lc.length >= 3.0 * (w + 1.0) else \\\n            ([Lc.length / 2.0] if Lc.length >= w + 0.6 else [])\n        left = G\n"
    if b not in src:
        raise RuntimeError(u"_seat_plan changed: runs line not found")
    src = src.replace(b, u"        _DBG.update(k=k, gv=gv_, ih=list(ih), ip=None if ip_ is None else list(ip_), runs=[list(r) for r in runs], n_st=st_n, Lc=Lc.length)\n" + b)
    c = u"            if not gi.is_empty:\n                segs.append((gi, v, n))\n                soff.append(off)\n"
    if c not in src:
        raise RuntimeError(u"_seat_plan changed: segs line not found")
    src = src.replace(c, c + u"            _DBG.setdefault('segs', []).append((a, b, v, off, n, round(gi.area, 2) if not gi.is_empty else 0.0))\n")
    ns["_DBG"], ns["_DBG_ST"] = {}, []
    exec(compile(src, ACB + " (probe copy of _seat_plan)", "exec"), ns)


def part_b(ns, log, SP, tin, ox, oy):
    w(u"")
    w(u"(b) SEATING PLAN as v2.16bb computes it, against the built v2.16bb proposal (scratch copy dump)")
    D = S.load("sweep_bb_proposal")
    origin = [ox, oy]
    KT = S.load_kinds(origin)
    R = S.analyse(D, origin, KT)
    cov = [(e, S.poly_of(e)) for e in D["elements"] if e["type"] == "Mesh" and e["layer"] in (S.L_PROP, S.L_STREETS)]
    cov = [(e, P) for e, P in cov if P is not None]
    Tc = STRtree([P for e, P in cov])
    slabs = [(e, S.poly_of(e)) for e in D["elements"] if e["type"] == "Slab" and e["layer"] == S.L_PROP]
    slabs = [(e, P) for e, P in slabs if P is not None]
    Ts = STRtree([P for e, P in slabs])

    def kind(e, P):
        if e["layer"] == S.L_STREETS:
            return "street"
        hit = list(KT[0].query(P.representative_point(), predicate="intersects"))
        return KT[2][min(hit, key=lambda i: KT[1][i].area)] if hit else "other"

    gz0 = lambda p: tin.z(p[0] - ox, p[1] - oy)
    TK = [ns["_seat_key"](H) for H in ns["TERR_RINGS"]]
    w(u"  TERR_RINGS (the rings _seat_group_lv groups): %d, keys %s" % (len(TK), TK))
    tiers = [(n_, R_, H_) for n_, R_, H_ in SP if n_ in ns["TIER_KEYS"] or n_ == "sym_amphi"]
    ns["SEAT_PLANS"].clear()
    ns["SEAT_GV"].clear()
    for n_, R_, H in tiers:
        k = ns["_seat_key"](H)
        c = (sum(q[0] for q in H) / len(H), sum(q[1] for q in H) / len(H))
        stage = bool(ns["SEAT_LOW"].get(k[:2]))
        ns["_DBG"].clear()
        del ns["_DBG_ST"][:]
        ns["SEAT_PLANS"].pop(k, None)
        try:
            P = ns["_seat_plan"](H, gz0)
        except Exception as ex:
            w(u"  piece %s: _seat_plan ERROR %s: %s" % (k, type(ex).__name__, ex))
            continue
        d = ns["_DBG"]
        gv = d.get("gv")
        w(u"")
        w(u"  PIECE %s (layer %s, middle %.1f,%.1f survey = %.1f,%.1f project): %s; in TERR_RINGS: %s; gv_ %s" % (
            k, n_, c[0], c[1], c[0] - ox, c[1] - oy, u"stage (SEAT_LOW)" if stage else u"river step piece",
            u"yes" if k in TK else u"NO", u"None" if gv is None else u"(%d, %.3f, %d, %.3f)" % tuple(gv)))
        if P is None:
            w(u"    plan: None")
            continue
        w(u"    plan: %s" % P.get("why"))
        w(u"    low line %.2f m, %s stations; ih (bank-top grid index, median of 5) %s; ip_ %s" % (
            d.get("Lc") or 0.0, d.get("n_st"), d.get("ih"), d.get("ip")))
        w(u"    runs after the short-stretch merge (first, last station, level index v): %s" % d.get("runs"))
        for a, b, v, off, n, ar in d.get("segs", []):
            w(u"    stretch stations %d-%d: v %d (top %.3f = v x 0.45 + off), off %+.3f, n %d rises, %.2f m2" % (
                a, b, v, v * ns["SEAT_H"] + off, off, n, ar))
        for i, (s, p0, far, nr, pb, zl, zh, zb) in enumerate(ns["_DBG_ST"]):
            px, py = pb[0] - ox, pb[1] - oy
            zc, _ = R["_cov"].at([px], [py])
            zt, _ = R["_terrain"].at([px], [py])
            ci = [cov[j] for j in Tc.query(Point(px, py), predicate="intersects")]
            cs = u", ".join(u"%s %s" % (e["guid"][:8], kind(e, Q)) for e, Q in ci) or u"no cover"
            fin = (far[0] - nr[0] * 0.3 - ox, far[1] - nr[1] * 0.3 - oy)
            sl = [slabs[j] for j in Ts.query(Point(*fin), predicate="intersects")]
            top = max([e["d"]["level"] for e, Q in sl], default=None)
            up = (zc[0] - zt[0]) if not (np.isnan(zc[0]) or np.isnan(zt[0])) else None
            w(u"    st %2d s %6.2f: zl %s zh %s zb_ %s (+up %s = %s) | built 0.3 m behind (%.2f,%.2f): cover top %s, "
              u"ground %s, %s | built row top 0.3 m inside the back edge %s" % (
                  i, s, f(zl), f(zh), f(zb), f(up), f(zb + up if (zb is not None and up is not None) else None),
                  px, py, f(zc[0]), f(zt[0]), cs, f(top)))


def part_c(ns, SP, ox, oy):
    """(c) geometry of the 2.273 m2 gap and the 3 worst bike jogs, from the ax / ba / bb dumps and his drawing as
    site_pieces returns it (SP: the items cover_plan starts from, in his drawing order)"""
    w(u"")
    w(u"(c) GAP at 645.08,-885.69 and BIKE JOGS (dumps of the scratch copies; his drawing = site_pieces, project m)")
    origin = [ox, oy]
    KT = S.load_kinds(origin)
    dumps = dict(ax=S.load("sweep_ax_proposal"), ba=S.load("sweep_ba_proposal"), bb=S.load("sweep_bb_proposal"))

    def covers(D):
        cs = [(e, S.poly_of(e)) for e in D["elements"] if e["type"] == "Mesh" and e["layer"] in (S.L_PROP, S.L_STREETS)]
        return [(e, P) for e, P in cs if P is not None]
    C = {k: covers(D) for k, D in dumps.items()}
    sp = []
    for i, (n_, R_, H_) in enumerate(SP):
        try:
            g = Polygon([(q[0] - ox, q[1] - oy) for q in H_]).buffer(0)
        except Exception:
            continue
        if not g.is_empty:
            sp.append((i, n_, g))
    Tsp = STRtree([g for i, n_, g in sp])

    def drawn_at(G):
        out = []
        for j in Tsp.query(G, predicate="intersects"):
            i, n_, g = sp[j]
            a_ = g.intersection(G).area
            if a_ > 0.001:
                out.append(u"#%d %s (%.2f m2 of it, piece %.0f m2)" % (i, n_, a_, g.area))
        return out or [u"nothing"]

    def find(D, g8):
        return [(e, P) for e, P in C[D] if e["guid"].upper().startswith(g8)]

    a_ = find("ax", "15DDA022")
    t_ = find("ba", "97E18BE8")
    s_ = find("ba", "A83C42CB")
    if a_ and t_ and s_:
        ea, Pa = a_[0]
        et, Pt = t_[0]
        es, Ps = s_[0]
        took = Pa.intersection(Pt)
        w(u"  ax street 15DDA022 %.2f m2 -> ba street A83C42CB %.2f m2 + %.2f m2 of it inside ba piece 97E18BE8 (%s, %.2f m2)" % (
            Pa.area, Ps.area, took.area, et["layer"], Pt.area))
        w(u"  his drawing (site_pieces, drawing order #) over the part 97E18BE8 took: %s" % u"; ".join(drawn_at(took)))
        for lab in ("ba", "bb"):
            same = [e for e, P in C[lab] if e["guid"].upper().startswith(("97E18BE8", "A83C42CB"))]
            w(u"  in %s: %s" % (lab, u", ".join(u"%s %s" % (e["guid"][:8], e["eid"]) for e in same)))
        gp = Point(645.08, -885.69)
        G = Ps.buffer(0.075).intersection(Pt.buffer(0.075)).difference(unary_union([P for e, P in C["ba"] if P.distance(gp) < 10]))
        G = max(getattr(G, "geoms", [G]), key=lambda g: g.area if g.distance(gp) < 1 else 0)
        w(u"  gap polygon: %.3f m2, box %s" % (G.area, u",".join(u"%.2f" % v for v in G.bounds)))
        for lab, P in (("A83C42CB street", Ps), ("97E18BE8", Pt)):
            vs = [q for q in P.exterior.coords[:-1] if Point(q).distance(G) < 1.5]
            w(u"  %s vertices within 1.5 m of the gap: %s" % (lab, u"; ".join(u"%.3f,%.3f" % q for q in vs) or u"none"))
        w(u"  his drawing inside the gap: %s" % u"; ".join(drawn_at(G)))
    else:
        w(u"  pieces not found (ax 15DDA022 %d, ba 97E18BE8 %d, ba A83C42CB %d)" % (len(a_), len(t_), len(s_)))

    def kind(e, P):
        if e["layer"] == S.L_STREETS:
            return "street"
        hit = list(KT[0].query(P.representative_point(), predicate="intersects"))
        return KT[2][min(hit, key=lambda i: KT[1][i].area)] if hit else "other"
    bike = [(e, P) for e, P in C["bb"] if kind(e, P) == "bike"]
    U = unary_union([P for e, P in bike])
    N = U.buffer(0.5, join_style=2).buffer(-0.5, join_style=2).difference(U)
    bands = [g for i, n_, g in sp if n_ == "bisiklet"]
    DB = unary_union(bands) if bands else None
    for jx, jy in ((-635.46, 922.28), (1095.82, -1121.08), (471.62, -661.93)):
        p = Point(jx, jy)
        ns_ = [g for g in getattr(N, "geoms", [N]) if g.distance(p) < 0.5 and g.geom_type == "Polygon"]
        if not ns_:
            w(u"  jog %.2f,%.2f: no notch in bb" % (jx, jy))
            continue
        g = max(ns_, key=lambda q: q.area)
        bk = [(e, P) for e, P in bike if P.distance(g) < 0.05]
        ot = [(e, P, kind(e, P)) for e, P in C["bb"] if P.intersects(g.buffer(-0.01)) and kind(e, P) != "bike"]
        w(u"  jog %.2f,%.2f: notch %.3f m2, its points %s" % (jx, jy, g.area, u"; ".join(u"%.2f,%.2f" % q for q in g.exterior.coords[:-1])))
        w(u"    bike pieces on it: %s; at a joint of two bike pieces: %s" % (
            u", ".join(u"%s (%.0f m2, %d points)" % (e["guid"][:8], P.area, len(P.exterior.coords) - 1) for e, P in bk),
            u"yes" if len(bk) > 1 else u"no"))
        w(u"    in the notch (built): %s" % (u"; ".join(u"%s %s %.3f m2" % (e["guid"][:8], k_, P.intersection(g).area) for e, P, k_ in ot) or u"nothing (bare)"))
        if DB is not None:
            w(u"    his bike band (site_pieces bisiklet): notch inside it %.3f of %.3f m2; band edge %.3f m from the notch middle" % (
                DB.intersection(g).area, g.area, DB.exterior.distance(g.centroid) if DB.geom_type == "Polygon" else
                min(q.exterior.distance(g.centroid) for q in DB.geoms)))
        w(u"    his drawing in the notch: %s" % u"; ".join(drawn_at(g)))


def main():
    t0 = time.time()
    ns, log, SP, tin, ox, oy = setup()
    w(u"JOB 33 cause probe v2.16bb (read only): AcBuild %s imported; origin %.0f, %.0f; %d masterplan pieces" % (
        ns["VERSION"], ox, oy, len(SP)))
    instrument(ns)
    args = sys.argv[1:] or ["b"]
    if "b" in args:
        part_b(ns, log, SP, tin, ox, oy)
    if "c" in args:
        part_c(ns, SP, ox, oy)
    w(u"")
    w(u"(%.0f s)" % (time.time() - t0))
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(u"\n".join(L) + u"\n")
    print(u"written: %s" % OUT)


if __name__ == "__main__":
    main()
