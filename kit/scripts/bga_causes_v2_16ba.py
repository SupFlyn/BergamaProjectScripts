# -*- coding: utf-8 -*-
r"""Bergama: cause probe for v2.16ba (coordinator JOB 31, 29 Nov 2026, laptop). READ ONLY: reads the bga_sweep_v2 dumps
of the ax / ba proposal copies (cached\bga_sweep\sweep_ax_proposal.json, sweep_ba_proposal.json), masterplan.json,
pictures.json and cached\bergama_archicad_proposal\acbuild.json; writes logs\causes_v2_16ba_2026-11-29.txt.
Ground = the BGA Terrain mesh (AcBuild's ground from the survey TIN); surfaces as in bga_sweep_v2 (Delaunay of mesh points).
  py -3 bga_causes_v2_16ba.py
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bga_sweep_v2 as S
import numpy as np
import shapely
from shapely.geometry import Point, Polygon, LineString
from shapely.ops import unary_union, nearest_points, polylabel
from shapely.strtree import STRtree

OUT = os.path.join(S.LOG_DIR, "causes_v2_16ba_2026-11-29.txt")
L = []
w = L.append


def f(v, n=3):
    return u"-" if v is None or (isinstance(v, float) and np.isnan(v)) else (u"%%.%df" % n) % v


def main():
    with open(os.path.join(S.ROOT, "cached", "bergama_archicad_proposal", "acbuild.json"), encoding="utf-8") as fh:
        AB = json.load(fh)
    origin = AB["origin"]
    KT = S.load_kinds(origin)
    tree_k, kpolys, kkinds, korder, terr_out = KT
    with open(os.path.join(S.ROOT, "cached", "bergama_masterplanbase", "masterplan.json"), encoding="utf-8") as fh:
        MP = json.load(fh)
    with open(os.path.join(S.ROOT, "cached", "bergama_masterplanbase", "pictures.json"), encoding="utf-8") as fh:
        PIC = json.load(fh)
    Db, Da = S.load("sweep_ax_proposal"), S.load("sweep_ba_proposal")
    Rb, Ra = S.analyse(Db, origin, KT), S.analyse(Da, origin, KT)
    w(u"JOB 31 cause probe v2.16ba (read only). Files: scratch copies of Bergama_AC_v2.16ax_proposal (ax) and "
      u"Bergama_AC_v2.16ba_proposal (ba); project metres (survey = + %s)" % origin)

    allp, allk = [], []
    for src, pre in ((MP["layers"], u""), (PIC["layers"], u"pic:")):
        for k, pcs in src.items():
            if k.startswith("agaclar"):
                continue
            for pc in pcs:
                if (pre or pc[0] in ("r", "a", "s")) and len(pc[4]) >= 3:
                    try:
                        g = Polygon(pc[4])
                        g = g if g.is_valid else g.buffer(0)
                    except Exception:
                        continue
                    if not g.is_empty:
                        allp.append(g)
                        allk.append(pre + k)
    MPT = STRtree(allp)

    def mp_keys_at(x, y, with_pic=True):
        p = Point(x + origin[0], y + origin[1])
        ks = sorted(set(allk[i] for i in MPT.query(p, predicate="intersects")))
        return [k for k in ks if with_pic or not k.startswith(u"pic:")]

    def covers(D):
        cs = [(e, S.poly_of(e)) for e in D["elements"] if e["type"] == "Mesh" and e["layer"] in (S.L_PROP, S.L_STREETS)]
        return [(e, P) for e, P in cs if P is not None]

    Ca, Cb = covers(Da), covers(Db)
    Ta, Tb = STRtree([P for e, P in Ca]), STRtree([P for e, P in Cb])

    def kind(e, P):
        if e["layer"] == S.L_STREETS:
            return "street"
        hit = list(tree_k.query(P.representative_point(), predicate="intersects"))
        return kkinds[min(hit, key=lambda i: kpolys[i].area)] if hit else "other"

    def cover_at(C, T, R, x, y):
        out = []
        for i in T.query(Point(x, y), predicate="intersects"):
            e, P = C[i]
            z, _ = R["_cov"].at([x], [y])
            out.append((e, kind(e, P)))
        return out

    # ------------------------------------------------------------------ A bridge
    w(u"")
    w(u"A) BRIDGE 13283684")
    rb = [e for e in Db["elements"] if e["guid"].upper().startswith("13283684")]
    ra = [e for e in Da["elements"] if e["guid"].upper().startswith("13283684")]
    eb, ea = (rb[0] if rb else None), (ra[0] if ra else None)
    if eb and ea:
        w(u"  ax: %s %s; ba: %s %s" % (eb["guid"], eb["eid"], ea["guid"], ea["eid"]))
        w(u"  same guid and same Element ID (fingerprint 43bf78a70fd7ef9d and 3D box) in ax and ba: KEPT by its Element ID, "
          u"not remade in v2.16ba")
        it = [x for x in AB.get("items", []) if x[1] == ea["guid"]]
        w(u"  ba proposal record (acbuild.json items): %s" % (json.dumps(it[0]) if it else u"not listed"))
        d = ea["d"]
        P = S.poly_of(ea)
        w(u"  roof: %s, thickness %s, level %s, angle %s rad, pivot line %s" % (
            d.get("roofClass"), d.get("thickness"), d.get("level"), d.get("angle"), json.dumps(d.get("pivotLine"))))
        pts = list(P.exterior.coords)[:-1]
        w(u"  outline (%d points): %s" % (len(pts), u"; ".join(u"%.2f,%.2f" % q for q in pts)))
        # AcBuild's end rule (_br_slope): long axis = the longest outline side; end = outline points within 1 m of each end
        H = pts
        e_ = max(((H[i - 1], H[i]) for i in range(len(H))), key=lambda ab: math.dist(ab[0], ab[1]))
        Le = math.dist(e_[0], e_[1])
        u = ((e_[1][0] - e_[0][0]) / Le, (e_[1][1] - e_[0][1]) / Le)
        c = (sum(q[0] for q in H) / len(H), sum(q[1] for q in H) / len(H))
        ts = [(q[0] - c[0]) * u[0] + (q[1] - c[1]) * u[1] for q in H]
        t0, t1 = min(ts), max(ts)
        pv = d["pivotLine"]
        a, b = pv["begin"], pv["end"]
        Lp = math.hypot(b["x"] - a["x"], b["y"] - a["y"]) or 1.0
        nx, ny = -(b["y"] - a["y"]) / Lp, (b["x"] - a["x"]) / Lp
        if (P.centroid.x - a["x"]) * nx + (P.centroid.y - a["y"]) * ny < 0:
            nx, ny = -nx, -ny
        tg = math.tan(d.get("angle") or 0.0)
        th = (d.get("thickness") or 0.0) / math.cos(d.get("angle") or 0.0)

        def plane(x, y):
            return (d.get("level") or 0.0) + tg * ((x - a["x"]) * nx + (y - a["y"]) * ny)

        w(u"  long axis %.2f m (t %.2f .. %.2f); plane = level + tan(angle) x distance from the pivot line; AcBuild sends "
          u"the roof's BOTTOM heights (top - thickness / cos), so the deck top = plane + %.3f m (from _br_slope / build_site)" % (t1 - t0, t0, t1, th))
        for lab, sel, s_ in (("end A (t min)", [q for q, t in zip(H, ts) if t <= t0 + 1.0], -1.0),
                             ("end B (t max)", [q for q, t in zip(H, ts) if t >= t1 - 1.0], 1.0)):
            for q in sel:
                row = [u"%s point %.2f,%.2f: deck bottom %.3f top %.3f" % (lab, q[0], q[1], plane(*q), plane(*q) + th)]
                for dd in (0.0, 0.25, 0.5):
                    x, y = q[0] + u[0] * s_ * dd, q[1] + u[1] * s_ * dd
                    zt, _ = Ra["_terrain"].at([x], [y])
                    cv = cover_at(Ca, Ta, Ra, x, y)
                    zc, _ = Ra["_cov"].at([x], [y])
                    row.append(u"+%.2f m: ground %s, cover %s (%s)" % (dd, f(zt[0]), f(zc[0]), u", ".join(
                        u"%s %s %s" % (e["guid"][:8], (e["eid"] or u"").split(u"@")[0], k) for e, k in cv) or u"none in the proposal file"))
                w(u"  " + u"; ".join(row))
    else:
        w(u"  not found in %s" % (u"ax" if not eb else u"ba"))

    # ------------------------------------------------------------------ B terraces
    w(u"")
    w(u"B) TERRACES (his begum_su_merdiven pieces; rows = ba proposal slabs on BGA Proposal inside a piece + 0.5 m)")
    river = Ra["_river"]
    pieces = [p for p in terr_out]
    slabs = [(e, S.poly_of(e)) for e in Da["elements"] if e["type"] == "Slab" and e["layer"] == S.L_PROP]
    slabs = [(e, P) for e, P in slabs if P is not None]
    Ts = STRtree([P for e, P in slabs])
    for tx, ty in ((-450.3, 469.4), (108.4, -187.9), (-381.4, 475.9)):
        c = Point(tx, ty)
        rows_all = [slabs[i] for i in Ts.query(c.buffer(80.0), predicate="intersects")]
        rows_all = [(e, P) for e, P in rows_all if any(pp.buffer(0.5).contains(P.representative_point()) for pp in pieces)]
        if not rows_all:
            w(u"  %.1f,%.1f: no rows" % (tx, ty))
            continue
        U = unary_union([P.buffer(0.01) for e, P in rows_all])
        G = min(getattr(U, "geoms", [U]), key=lambda g: g.distance(c))
        grp = [(e, P) for e, P in rows_all if G.contains(P.representative_point())]
        top = max(e["d"]["level"] for e, P in grp)
        drawn = [pp for pp in pieces if pp.intersects(G)]
        w(u"  terrace at %.1f,%.1f: %d row slab(s), %d drawn piece(s), shared top %.3f (row tops %s)" % (
            tx, ty, len(grp), len(drawn), top, u", ".join(sorted(set(u"%.3f" % e["d"]["level"] for e, P in grp)))))
        w(u"    rows: %s" % u", ".join(e["guid"][:8] for e, P in grp))
        Gd = unary_union(drawn)
        for k_, pp in enumerate(drawn):
            zs, land = [], {}
            ring = pp.exterior
            for s in np.arange(0.0, ring.length, 0.5):
                p = ring.interpolate(s)
                q = nearest_points(pp.buffer(-0.01), p)[0] if not pp.buffer(-0.01).is_empty else None
                if q is None or q.distance(p) < 1e-6:
                    continue
                ux, uy = (p.x - q.x) / q.distance(p), (p.y - q.y) / q.distance(p)
                o = Point(p.x + 0.3 * ux, p.y + 0.3 * uy)
                if Gd.contains(o) or (river is not None and river.distance(o) <= river.distance(q)):
                    continue                                 # inside the group or the river side: not the back edge
                cv = cover_at(Ca, Ta, Ra, o.x, o.y)
                zc, _ = Ra["_cov"].at([o.x], [o.y])
                kk = cv[0][1] if cv else ("slab" if len(Ts.query(o, predicate="intersects")) else "bare ground")
                land[kk] = land.get(kk, 0) + 1
                if not np.isnan(zc[0]):
                    zs.append(zc[0])
            rp = pp.representative_point()
            ptop = [e["d"]["level"] for e, P in grp if pp.buffer(0.5).contains(P.representative_point())]
            w(u"    piece %d (inner point %.1f,%.1f, %.0f m2): own top %s; paving 0.3 m behind its back edge: median %s, "
              u"min %s, max %s (%d samples); lands on %s" % (
                  k_ + 1, rp.x, rp.y, pp.area, f(max(ptop)) if ptop else u"-", f(float(np.median(zs))) if zs else u"-",
                  f(min(zs)) if zs else u"-", f(max(zs)) if zs else u"-", len(zs), json.dumps(land)))

    # ------------------------------------------------------------------ C gap
    w(u"")
    w(u"C) GAP 2.273 m2 at 645.08,-885.69 and the 0.0 deg spike at 654.40,-898.00")
    gx, gy = 645.08, -885.69
    for lab, C, T in (("ax", Cb, Tb), ("ba", Ca, Ta)):
        near = [C[i] for i in T.query(Point(gx, gy).buffer(8.0), predicate="intersects")]
        for e, P in sorted(near, key=lambda r: r[1].distance(Point(gx, gy)))[:6]:
            w(u"  %s %s %s %s: %.2f m2, %d points, %.2f m from the gap point, box %s" % (
                lab, e["guid"][:8], (e["eid"] or u"").split(u"@")[0], kind(e, P), P.area,
                len(P.exterior.coords) - 1 if P.geom_type == "Polygon" else -1, P.distance(Point(gx, gy)),
                u",".join(u"%.2f" % v for v in P.bounds)))
    gaps = [g for g in Ra["gaps"] if abs(g[2] - gx) < 0.5 and abs(g[3] - gy) < 0.5]
    w(u"  his drawing at the gap point: %s" % (mp_keys_at(gx, gy) or u"nothing"))
    w(u"  his drawing at the spike: %s" % (mp_keys_at(654.40, -898.00) or u"nothing"))
    eA = [e for e, P in Ca if e["guid"].upper().startswith("97E18BE8")]
    eB = [e for e, P in Ca if e["guid"].upper().startswith("A83C42CB")]
    for e in eA + eB:
        P = S.poly_of(e)
        prev = [(x, Q) for x, Q in Cb if Q.intersects(P)]
        same = [x for x, Q in prev if x["eid"] == e["eid"]]
        w(u"  ba %s: %s in ax (%s); ax pieces under it: %s" % (
            e["guid"][:8], u"unchanged" if same else u"NEW or CHANGED", e["eid"],
            u"; ".join(u"%s %s %.2f m2 overlap %.2f m2" % (x["guid"][:8], (x["eid"] or u"").split(u"@")[0], Q.area,
                                                         Q.intersection(P).area) for x, Q in prev[:5])))
    # the gap area in ax: what covered it
    g_ = Point(gx, gy).buffer(0.3)
    covb = [(e, Q) for e, Q in Cb if Q.intersects(g_)]
    w(u"  in ax the 0.3 m round the gap point was covered by: %s" % (
        u"; ".join(u"%s %s (%.3f m2 of it)" % (e["guid"][:8], kind(e, Q), Q.intersection(g_).area) for e, Q in covb) or u"nothing"))

    # ------------------------------------------------------------------ D bike jogs
    w(u"")
    w(u"D) BIKE JOGS (top 3)")
    bikekeys = [k for k in MP["layers"] if "bisiklet" in k]
    drawn_bike = []
    for k in bikekeys:
        for pc in MP["layers"][k]:
            if pc[0] in ("r", "a", "s") and len(pc[4]) >= 3:
                drawn_bike.append(Polygon([(x - origin[0], y - origin[1]) for x, y in pc[4]]).buffer(0))
    DB = unary_union(drawn_bike) if drawn_bike else None
    for jx, jy in ((-635.46, 922.28), (1095.82, -1121.08), (471.62, -661.93)):
        p = Point(jx, jy)
        inb = [j for j in Rb["jogs"] if math.hypot(j[1] - jx, j[2] - jy) < 0.5]
        dn = None
        if DB is not None:
            loc = DB.intersection(p.buffer(5.0))
            N = loc.buffer(0.5, join_style=2).buffer(-0.5, join_style=2).difference(loc)
            dn = max([g.area for g in getattr(N, "geoms", [N]) if g.distance(p) < 1.0] or [0.0])
        bk = [(e, P) for e, P in Ca if P.distance(p) < 1.0 and kind(e, P) == "bike"]
        ot = [(e, P) for e, P in Ca if P.distance(p) < 1.0 and kind(e, P) != "bike"]
        w(u"  %.2f,%.2f: in ax too: %s; his drawn bike band (masterplan %s) has a notch there: %s; drawing at the notch: %s; "
          u"bike pieces within 1 m: %s; other pieces within 1 m: %s" % (
              jx, jy, u"yes (%.3f m)" % inb[0][0] if inb else u"no", u",".join(bikekeys),
              u"no" if not dn else u"yes (%.3f m2)" % dn, mp_keys_at(jx, jy) or u"nothing",
              u", ".join(e["guid"][:8] for e, P in bk), u", ".join(u"%s %s" % (e["guid"][:8], kind(e, P)) for e, P in ot)))

    # ------------------------------------------------------------------ E spikes
    w(u"")
    w(u"E) NEW SPIKE TIPS in ba (no ax tip within 0.05 m)")
    bt = STRtree([Point(s_[1], s_[2]) for s_ in Rb["spikes"]])
    new = [s_ for s_ in Ra["spikes"] if not len(bt.query(Point(s_[1], s_[2]).buffer(0.05), predicate="intersects"))]
    gone = len(Rb["spikes"]) - (len(Ra["spikes"]) - len(new))
    byg = {}
    for e, P in Ca:
        byg[e["guid"][:8]] = (e, P)
    cnt = {"slit (grew by a strip up to 0.15 m wide)": 0, "cut by the bike band (lost a strip, a bike piece beside)": 0,
           "bike piece itself changed": 0, "piece unchanged": 0, "other change": 0, "not a cover": 0}
    for s_ in new:
        k8 = s_[3].split(" ")[0]
        if k8 not in byg:
            cnt["not a cover"] += 1
            continue
        e, P = byg[k8]
        if any(x["eid"] == e["eid"] for x, Q in Cb if x["guid"] == e["guid"]):
            cnt["piece unchanged"] += 1
            continue
        prev = [(x, Q) for x, Q in Cb if Q.intersects(P)]
        if not prev:
            cnt["other change"] += 1
            continue
        x, Q = max(prev, key=lambda r: r[1].intersection(P).area)
        grow, lose = P.difference(Q), Q.difference(P)

        def thin(G):
            if G.is_empty or G.area < 1e-4:
                return False
            return all(2.0 * g.boundary.distance(polylabel(g, 0.002)) <= 0.151 for g in getattr(G, "geoms", [G])
                       if g.geom_type == "Polygon" and g.area > 1e-4)

        k_ = kind(e, P)
        if k_ == "bike":
            cnt["bike piece itself changed"] += 1
        elif thin(grow):
            cnt["slit (grew by a strip up to 0.15 m wide)"] += 1
        elif not lose.is_empty and lose.area > 1e-4 and any(kind(ee, PP) == "bike" for ee, PP in Ca if PP.distance(lose) < 0.05):
            cnt["cut by the bike band (lost a strip, a bike piece beside)"] += 1
        else:
            cnt["other change"] += 1
    w(u"  ax %d tips, ba %d; new in ba %d, gone %d (net %+d)" % (len(Rb["spikes"]), len(Ra["spikes"]), len(new), gone,
                                                              len(Ra["spikes"]) - len(Rb["spikes"])))
    for k, v in cnt.items():
        w(u"    %s: %d" % (k, v))

    # ------------------------------------------------------------------ F bare strips
    w(u"")
    w(u"F) BARE STRIPS behind the terraces (ba): per back-edge sample with no cover within 0.20 m, the bare width "
      u"(first cover or slab outward, up to 5 m) and whether his drawing covers the strip's middle")
    allc = [P for e, P in Ca] + [P for e, P in slabs]
    Tall = STRtree(allc)
    for t in Ra["terraces"]:
        if not t["bare"]:
            continue
        rows_all = [slabs[i] for i in Ts.query(Point(t["x"], t["y"]).buffer(80.0), predicate="intersects")]
        rows_all = [(e, P) for e, P in rows_all if any(pp.buffer(0.5).contains(P.representative_point()) for pp in pieces)]
        U = unary_union([P.buffer(0.01) for e, P in rows_all])
        G = min(getattr(U, "geoms", [U]), key=lambda g: g.distance(Point(t["x"], t["y"])))
        T_ = unary_union([P for e, P in rows_all if G.contains(P.representative_point())])
        widths, drawn_cov, nod = [], 0, 0
        for bx, by in _bare_pts(T_, Tall, river):
            p = Point(bx[0], bx[1])
            ux, uy = by
            wd = None
            for dd in np.arange(0.25, 5.01, 0.05):
                o = Point(p.x + dd * ux, p.y + dd * uy)
                if len(Tall.query(o, predicate="intersects")) and not T_.contains(o):
                    wd = dd
                    break
            mid = (p.x + (wd or 5.0) / 2 * ux, p.y + (wd or 5.0) / 2 * uy)
            ks = [k for k in mp_keys_at(*mid, with_pic=True) if not k.startswith(("agaclar", "su/", "su/su-2"))]
            if ks:
                drawn_cov += 1
            widths.append(wd if wd is not None else 5.0)
            nod += 1 if wd is None else 0
        if widths:
            w(u"  %.1f,%.1f: %d samples; bare width median %.2f, max %.2f m (%d over 5 m); his drawing covers the middle of "
              u"%d of them" % (t["x"], t["y"], len(widths), float(np.median(widths)), max(widths), nod, drawn_cov))

    # ------------------------------------------------------------------ G shore fill
    w(u"")
    w(u"G) SHORE FILL +1.433 m at -43.10,46.66")
    x, y = -43.10, 46.66
    for lab, D, R in (("ax", Db, Rb), ("ba", Da, Ra)):
        T = [e for e in D["elements"] if e["type"] == "Mesh" and e["layer"] == S.L_TERRAIN and S.poly_of(e) is not None
             and S.poly_of(e).distance(Point(x, y)) < 3.0]
        for e in T:
            d = e["d"]
            lev = d.get("level") or 0.0
            pts = list(d.get("polygonCoordinates") or [])
            for s_ in d.get("sublines") or []:
                pts += s_.get("coordinates") or []
            np_ = sorted(((math.hypot(p["x"] - x, p["y"] - y), p["x"], p["y"], lev + p["z"]) for p in pts))[:8]
            w(u"  %s terrain %s %s: nearest points %s" % (lab, e["guid"][:8], (e["eid"] or u"").split(u"@")[0],
                                                       u"; ".join(u"%.2f,%.2f z %.3f (%.2f m)" % (a_, b_, c_, d_) for d_, a_, b_, c_ in np_)))
    w(u"  river: %.2f m away" % (river.distance(Point(x, y)) if river is not None else -1))
    cv = [(e, P) for e, P in Ca if P.distance(Point(x, y)) < 3.0]
    w(u"  ba covers within 3 m: %s" % (u"; ".join(u"%s %s %.2f m" % (e["guid"][:8], kind(e, P), P.distance(Point(x, y))) for e, P in cv) or u"none"))
    sl = [(e, P) for e, P in slabs if P.distance(Point(x, y)) < 3.0]
    w(u"  ba proposal slabs within 3 m: %s" % (u"; ".join(u"%s top %.3f %.2f m" % (e["guid"][:8], e["d"]["level"], P.distance(Point(x, y))) for e, P in sl) or u"none"))
    w(u"  his drawing there: %s" % (mp_keys_at(x, y) or u"nothing"))
    txt = u"\n".join(L) + u"\n"
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(txt)
    print(txt)
    print(u"written: %s" % OUT)


def _bare_pts(T, Tall, river):
    """back-edge samples (as in bga_sweep_v2 measure 5) of the highest row's outline on the terrace outline with no
    cover or slab within 0.20 m outward: (point, outward unit)"""
    out = []
    ring = T.exterior if T.geom_type == "Polygon" else max(T.geoms, key=lambda g: g.area).exterior
    Tin = T.buffer(-0.01)
    for s in np.arange(0.0, ring.length, 0.5):
        p = ring.interpolate(s)
        q = nearest_points(Tin, p)[0] if not Tin.is_empty else None
        if q is None or q.distance(p) < 1e-6:
            continue
        ux, uy = (p.x - q.x) / q.distance(p), (p.y - q.y) / q.distance(p)
        if river is not None and river.distance(Point(p.x + 0.3 * ux, p.y + 0.3 * uy)) <= river.distance(q):
            continue
        cov = False
        for dd in (0.05, 0.10, 0.15, 0.20):
            o = Point(p.x + dd * ux, p.y + dd * uy)
            if len(Tall.query(o, predicate="intersects")) and not T.contains(o):
                cov = True
                break
        if not cov:
            out.append(((p.x, p.y), (ux, uy)))
    return out


if __name__ == "__main__":
    main()
