# -*- coding: utf-8 -*-
r"""Bergama: cause probe 2 for v2.16bc (coordinator JOB 37, 29 Nov 2026, laptop). READ ONLY: no Archicad, no .pln, no
cache written (the AcBuild code's file writes are refused). Imports scripts\bergama_acbuild_v2_16bc.py and runs its own
main() body up to the first Archicad call, then _seat_ground and cover_plan (as bga_bike_source_v2_16bb.py does), with
probe copies of _cover_items / cover_plan that record each planned cover piece's source item, and a probe copy of
_seat_plan that records its stations (bga_causes_v2_16bc.py). Built values: bga_sweep dump of the scratch copy of
Bergama_AC_v2.16bc_proposal (cached\bga_sweep\sweep_bc_proposal.json).
  py -3 bga_causes2_v2_16bc.py
Writes logs\causes2_v2_16bc_2026-11-29.txt.
"""
import builtins, inspect, json, math, os, runpy, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from shapely.geometry import Point, Polygon, LineString
from shapely.ops import unary_union, nearest_points
from shapely.strtree import STRtree
import bga_sweep_v2_1 as S
import bga_bike_source_v2_16bb as B
import bga_causes_v2_16bc as C

HERE = os.path.dirname(os.path.abspath(__file__))
ACB = os.path.join(HERE, "bergama_acbuild_v2_16bc.py")
OUT = os.path.join(S.LOG_DIR, "causes2_v2_16bc_2026-11-29.txt")
L = []


def w(s):
    L.append(s)
    print(s, flush=True)


def f(v, n=3):
    return u"-" if v is None or (isinstance(v, float) and np.isnan(v)) else (u"%%.%df" % n) % v


def run_plan():
    ns = runpy.run_path(ACB, run_name="bga_probe")
    ns["open"] = B._guard_open
    ns["SCOPE"][0] = "proposal"
    ns["CACHE_DIR"] = os.path.join(ns["BERGAMA_ROOT"], "cached", "bergama_archicad_proposal")
    REC = dict(items=None, srck={}, srcg={})
    ns["_REC"] = REC
    B.patch(ns, "_cover_items", [(
        u"            items.append((\"mp\", mat, lab, R_, [], None))\n",
        u"            items.append((\"mp\", mat, lab, R_, [], None))\n"
        u"            _REC['srck'][id(R_)] = (nm, id(H) in PIC_H, PIECE_KEY.get(id(H)), COVER_LAYERS.get(nm), "
        u"[i_ for i_, sp_ in enumerate(SP) if sp_[2] is H][:1])\n")])
    B.patch(ns, "cover_plan", [
        (u"        items.append((len(items), kind, mat, lab, g, bot))\n",
         u"        items.append((len(items), kind, mat, lab, g, bot))\n        _REC['srcg'][id(g)] = (kind, id(R) if R is not None else None, solid)\n"),
        (u"    tree = st_.STRtree([it[4] for it in items])\n",
         u"    tree = st_.STRtree([it[4] for it in items])\n    _REC['items'] = [(it[1], it[2], it[3], _REC['srcg'].get(id(it[4])), it[5]) for it in items]\n"),
        (u"            pieces.append(dict(mat=it[2], label=it[3], poly=Q,", u"            pieces.append(dict(src=it[0], mat=it[2], label=it[3], poly=Q,"),
    ])
    src = inspect.getsource(ns["main"]).splitlines(True)
    i0 = next(i for i, l in enumerate(src) if l.startswith(u"    RUN_T0[0] = t0"))
    i1 = next(i for i, l in enumerate(src) if l.startswith(u"    log = []"))
    j0 = next(i for i, l in enumerate(src) if l.startswith(u"    L_ = load_lib(log)"))
    j1 = next(i for i, l in enumerate(src) if l.startswith(u"    def counts():"))
    body = (u"def _probe_main(log):\n    t0 = time.time()\n" + u"".join(src[i0:i1]) + u"    miss = []\n" + u"".join(src[j0:j1]) +
            u"    _seat_ground(tin, ox, oy, rects)\n    cover_plan(log, tin, ox, oy, SP, bld, survey)\n"
            u"    return dict(SP=SP, bld=bld, ox=ox, oy=oy, tin=tin)\n")
    exec(compile(body, ACB + u" (probe copy of main up to the first Archicad call)", "exec"), ns)
    log = []
    r = ns["_probe_main"](log)
    return ns, REC, r, log


def main():
    t0 = time.time()
    ns, REC, r, log = run_plan()
    ox, oy, tin, SP = r["ox"], r["oy"], r["tin"], r["SP"]
    w(u"JOB 37 cause probe 2 (read only): AcBuild %s; the plan rebuilt in %.0f s; FLAG lines in its log: %d" % (
        ns["VERSION"], time.time() - t0, sum(1 for l in log if "FLAG" in l)))
    for l in log:
        if "FLAG" in l:
            w(u"  " + l[:300])
    D = S.load("sweep_bc_proposal")
    KT = S.load_kinds([ox, oy])
    R = S.analyse(D, [ox, oy], KT)
    riv = R["_river"]
    gzs = lambda x, y: tin.z(x, y)                         # survey TIN after despike / smoothing (project m)
    items = REC["items"] or []

    def src_of(si):
        kind, mat, lab, sg, bot = items[si]
        if not sg:
            return u"%s %s %s (added inside cover_plan)" % (kind, mat, lab)
        k_, rid, solid = sg
        sk = REC["srck"].get(rid)
        if sk:
            nm, pic, pk, cl, idx = sk
            return u"%s, his layer %s (site_pieces #%s)%s, PIECE_KEY %s, COVER_LAYERS %s, mat %s, label '%s'" % (
                kind, nm, idx[0] if idx else u"?", u" traced picture" if pic else u"", pk, cl, mat, lab)
        return u"%s, mat %s, label '%s'%s" % (kind, mat, lab, (u", his slab layer %s" % solid) if solid else u"")

    def piece_at(x, y):
        p = Point(x + ox, y + oy)
        return [(k, pc) for k, pc in enumerate(ns["COVER_PIECES"]) if pc["poly"].contains(p)]

    def dump_el(g8):
        return [e for e in D["elements"] if e["guid"].upper().startswith(g8)]

    # (b) and (c)
    for lab, g8, x, y in (("(b) 7E217F52 behind terrace 108.4,-187.9", "7E217F52", 112.29, -187.45),
                          ("(c) 0FCF16E3 beside terrace 1000.1,-1012.4", "0FCF16E3", 950.28, -1006.78)):
        w(u"")
        w(lab)
        es = dump_el(g8)
        for e in es:
            P = S.poly_of(e)
            zs = [e["d"]["level"] + q["z"] for q in e["d"].get("polygonCoordinates") or []]
            w(u"  built %s %s: %s, %.2f m2, top points %.3f-%.3f; Element ID %s" % (e["type"], e["layer"], g8, P.area if P else 0,
                                                                              min(zs) if zs else 0, max(zs) if zs else 0, e["eid"]))
            pt = P.representative_point() if P else Point(x, y)
            zt, _ = R["_terrain"].at([pt.x], [pt.y])
            zc, _ = R["_cov"].at([pt.x], [pt.y])
            w(u"  at its inner point %.2f,%.2f: survey TIN %s, built terrain %s, built cover top %s (up over the built ground %s)" % (
                pt.x, pt.y, f(gzs(pt.x, pt.y)), f(zt[0]), f(zc[0]), f(zc[0] - zt[0] if not (np.isnan(zc[0]) or np.isnan(zt[0])) else None)))
            for k, pc in piece_at(pt.x, pt.y):
                w(u"  planned piece #%d: %s; low %s, top (highest survey ground on it) %s, solid %s; COVER_UP of its label %s" % (
                    k, src_of(pc["src"]), f(pc.get("low")), f(pc.get("top")), pc.get("solid"),
                    f(ns["_up_of"](pc) if "_up_of" in ns else None)))
            if g8 == "0FCF16E3":
                rows = [(ee, S.poly_of(ee)) for ee in D["elements"] if ee["type"] == "Slab" and ee["layer"] == S.L_PROP]
                rows = [(ee, Q) for ee, Q in rows if Q is not None and Q.distance(Point(1000.1, -1012.4)) < 80 and
                        any(pp.buffer(0.5).contains(Q.representative_point()) for pp in KT[4])]
                T = unary_union([Q for ee, Q in rows])
                w(u"  distance from the terrace (its %d row slabs) to this paving: %.3f m; nearest row top %.3f" % (
                    len(rows), P.distance(T), min(rows, key=lambda r_: r_[1].distance(P))[0]["d"]["level"]))
        # the bb piece it replaced
        if g8 == "7E217F52":
            Db = S.load("sweep_bb_proposal")
            for e in [e for e in Db["elements"] if e["guid"].upper().startswith("8AAA8F7D")]:
                zs = [e["d"]["level"] + q["z"] for q in e["d"].get("polygonCoordinates") or []]
                P = S.poly_of(e)
                w(u"  bb 8AAA8F7D: %.2f m2, top points %.3f-%.3f; Element ID %s; overlap with 7E217F52 %.2f m2" % (
                    P.area, min(zs), max(zs), e["eid"], P.intersection(S.poly_of(es[0])).area if es else 0.0))
        p = Point(x, y)
        prof = []
        for dd in (0.0, 1.0, 2.0, 4.0, 6.0):
            q = nearest_points(riv, p)[0]
            L_ = p.distance(q) or 1e-9
            xx, yy = x + (x - q.x) / L_ * dd, y + (y - q.y) / L_ * dd
            prof.append(u"%.0f m: survey %s" % (dd, f(gzs(xx, yy))))
        w(u"  survey ground from the sample point away from the river: %s" % u"; ".join(prof))

    # (a) the 'too shallow' terraces
    w(u"")
    w(u"(a) RIVER STEP PIECES (rows = bc proposal slabs in his begum_su_merdiven outlines; stations = AcBuild's own plan)")
    C.instrument(ns)
    gz0 = lambda p_: tin.z(p_[0] - ox, p_[1] - oy)
    ns["SEAT_PLANS"].clear()
    slabs = [(e, S.poly_of(e)) for e in D["elements"] if e["type"] == "Slab" and e["layer"] == S.L_PROP]
    slabs = [(e, P) for e, P in slabs if P is not None]
    for n_, R_, H in [t for t in SP if t[0] in ns["TIER_KEYS"]]:
        k = ns["_seat_key"](H)
        ns["_DBG"].clear()
        del ns["_DBG_ST"][:]
        ns["SEAT_PLANS"].pop(k, None)
        try:
            Pl = ns["_seat_plan"](H, gz0)
        except Exception as ex:
            w(u"  %s: plan ERROR %s" % (k, ex))
            continue
        d = ns["_DBG"]
        G = Polygon([(q[0] - ox, q[1] - oy) for q in H]).buffer(0)
        rows = [(e, P) for e, P in slabs if G.buffer(0.5).contains(P.representative_point())]
        if not rows:
            continue
        tops = sorted(e["d"]["level"] for e, P in rows)
        low_e, low_P = min(rows, key=lambda r_: r_[0]["d"]["level"])
        TU = unary_union([P for e, P in rows])
        dep = [math.hypot(far[0] - p0[0], far[1] - p0[1]) for s, p0, far, nr, pb, zl, zh, zb in ns["_DBG_ST"]]
        dep_m = sorted(dep)[len(dep) // 2] if dep else None
        # the river-side face: the terrace outline every 0.5 m, 0.3 m straight out of it, where that point lies nearer the
        # river than the outline point does; the row there = the row slab nearest the outline point
        fr = []
        TUo = max(getattr(TU, "geoms", [TU]), key=lambda g: g.area)
        TUi = TUo.buffer(-0.01)
        Tr = STRtree([P for e, P in rows])
        for s in np.arange(0.0, TUo.exterior.length, 0.5):
            pp = TUo.exterior.interpolate(s)
            qi = nearest_points(TUi, pp)[0]
            if qi.distance(pp) < 1e-6:
                continue
            ux, uy = (pp.x - qi.x) / qi.distance(pp), (pp.y - qi.y) / qi.distance(pp)
            o = Point(pp.x + 0.3 * ux, pp.y + 0.3 * uy)
            if TUo.contains(o) or riv.distance(o) >= riv.distance(pp) or riv.distance(pp) > 6.0:
                continue
            ri = rows[int(Tr.nearest(pp))]
            zt = R["_built"](np.array([o.x]), np.array([o.y]), None, with_slabs=False)   # terrain, river bed, covers
            fr.append((zt[0], riv.contains(o), ri[0]["d"]["level"]))
        zf = [z for z, inr, t_ in fr if not np.isnan(z)]
        n_in = sum(1 for z, inr, t_ in fr if inr)
        fd = sorted(t_ - z for z, inr, t_ in fr if not np.isnan(z))
        gv = d.get("gv")
        top = tops[-1]
        bed = gv[1] if gv else None
        drop = top - bed if bed is not None else None
        w(u"  %s (middle %.1f,%.1f project): %d rows; top %.3f, lowest row top %.3f; gv_ lowest level (the bed in front) %s; "
          u"drop top -> bed %s; depth low edge -> far edge median %s m: rows that fit at 0.90 m %s, rows the drop needs at "
          u"0.45 m %s; 'too shallow' branch %s" % (
              k, sum(q_[0] for q_ in H) / len(H) - ox, sum(q_[1] for q_ in H) / len(H) - oy, len(rows), top, tops[0], f(bed), f(drop),
              f(dep_m, 2), (u"%d" % int(dep_m / 0.9)) if dep_m else u"-", (u"%d" % int(math.ceil(drop / 0.45))) if drop else u"-",
              u"TAKEN %s" % d.get("lowtop") if d.get("lowtop") else u"not taken"))
        w(u"    river-side face (0.3 m out of the terrace outline towards the river, %d samples): bed / ground there median %s, "
          u"min %s; row top there - it (the front face): median %s, min %s, max %s; samples inside his river outline %d of %d "
          u"(the rest on the bank between)" % (
              len(fr), f(sorted(zf)[len(zf) // 2] if zf else None), f(min(zf) if zf else None),
              f(fd[len(fd) // 2] if fd else None), f(fd[0] if fd else None), f(fd[-1] if fd else None), n_in, len(fr)))
    w(u"")
    w(u"(%.0f s)" % (time.time() - t0))
    with builtins.open(OUT, "w", encoding="utf-8") as fh:
        fh.write(u"\n".join(L) + u"\n")
    print(u"written: %s" % OUT)


if __name__ == "__main__":
    main()
