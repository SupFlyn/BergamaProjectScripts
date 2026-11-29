# -*- coding: utf-8 -*-
r"""Bergama: where the bike surface outside his drawn bike band comes from (coordinator JOB 34, 29 Nov 2026, laptop).
READ ONLY: no Archicad, no .pln, no cache written (every file opened for writing by the AcBuild code is refused here).
Imports scripts\bergama_acbuild_v2_16bb.py (runpy) and runs its own main() body from "L_ = load_lib(log)" up to the
first Archicad call (the survey, the TIN with its despike / smoothing, MapBase houses -> bld, node buildings, greenhouses,
collisions), then _seat_ground and cover_plan, exactly as _run does for the proposal file (scope "proposal"). Probe-only
copies of _cover_items and cover_plan record: the source of every item (his layer key, traced picture or not, the
material PIECE_KEY / COVER_LAYERS gave it), his drawn bike band BIKE_U, and every planned piece with mat "bike" after
each step: the box loop (his drawing order), _cover_leftovers (leftovers / slits up to COVER_SLIT_M), _cover_snap, and
the end of cover_plan. The fillet (_fillet) and the picture smoothing (_pic_smooth) act on the outlines BEFORE the box
loop (in _cover_items / site_pieces), so their effect shows in the "box loop" area of the source they act on.
  py -3 bga_bike_source_v2_16bb.py
Writes logs\bike_source_v2_16bb_2026-11-29.txt.
"""
import builtins, inspect, io, json, math, os, runpy, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
ACB = os.path.join(HERE, "bergama_acbuild_v2_16bb.py")
LOGD = os.path.join(os.path.dirname(HERE), "logs")
OUT = os.path.join(LOGD, "bike_source_v2_16bb_2026-11-29.txt")
NOTCHES = ((-635.46, 922.28), (1095.82, -1121.08), (471.62, -661.93))   # project m (JOB 33 c)
L = []


def w(s):
    L.append(s)
    print(s, flush=True)


def _guard_open(file, mode="r", *a, **k):
    if any(c in mode for c in "wax+"):
        raise PermissionError(u"probe is read only: %s (%s) not written" % (file, mode))
    return builtins.open(file, mode, *a, **k)


def patch(ns, src_name, edits):
    src = inspect.getsource(ns[src_name])
    for old, new in edits:
        if old not in src:
            raise RuntimeError(u"%s changed: %r not found" % (src_name, old[:80]))
        src = src.replace(old, new, 1)
    exec(compile(src, ACB + u" (probe copy of %s)" % src_name, "exec"), ns)


def build_probe_main(ns):
    src = inspect.getsource(ns["main"]).splitlines(True)
    i0 = next(i for i, l in enumerate(src) if l.startswith(u"    RUN_T0[0] = t0"))
    i1 = next(i for i, l in enumerate(src) if l.startswith(u"    log = []"))
    j0 = next(i for i, l in enumerate(src) if l.startswith(u"    L_ = load_lib(log)"))
    j1 = next(i for i, l in enumerate(src) if l.startswith(u"    def counts():"))
    body = (u"def _probe_main(log):\n    t0 = time.time()\n" + u"".join(src[i0:i1]) + u"    miss = []\n" +
            u"".join(src[j0:j1]) +
            u"    _seat_ground(tin, ox, oy, rects)\n    cover_plan(log, tin, ox, oy, SP, bld, survey)\n"
            u"    return dict(SP=SP, bld=bld, ox=ox, oy=oy)\n")
    exec(compile(body, ACB + u" (probe copy of main up to the first Archicad call)", "exec"), ns)


def main():
    t0 = time.time()
    ns = runpy.run_path(ACB, run_name="bga_probe")
    ns["open"] = _guard_open
    ns["SCOPE"][0] = "proposal"
    ns["CACHE_DIR"] = os.path.join(ns["BERGAMA_ROOT"], "cached", "bergama_archicad_proposal")
    REC = dict(items=None, bikeu=None, stages=[], srck={}, srcg={})
    ns["_REC"] = REC
    # _cover_items: the source of each masterplan item
    patch(ns, "_cover_items", [(
        u"            items.append((\"mp\", mat, lab, R_, [], None))\n",
        u"            items.append((\"mp\", mat, lab, R_, [], None))\n"
        u"            _REC['srck'][id(R_)] = (nm, id(H) in PIC_H, PIECE_KEY.get(id(H)), COVER_LAYERS.get(nm), "
        u"(PIC_H.get(id(H)) if isinstance(PIC_H, dict) else None))\n")])
    patch(ns, "cover_plan", [
        (u"    N_BIKE_WIN[0] = 0.0\n", u"    N_BIKE_WIN[0] = 0.0\n    _REC['bikeu'] = BIKE_U\n"),
        (u"        items.append((len(items), kind, mat, lab, g, bot))\n",
         u"        items.append((len(items), kind, mat, lab, g, bot))\n        _REC['srcg'][id(g)] = (kind, id(R) if R is not None else None, id(R) in PIC_R if R is not None else False)\n"),
        (u"    tree = st_.STRtree([it[4] for it in items])\n",
         u"    tree = st_.STRtree([it[4] for it in items])\n    _REC['items'] = [(it[1], it[2], it[3], _REC['srcg'].get(id(it[4]))) for it in items]\n"),
        (u"            pieces.append(dict(mat=it[2], label=it[3], poly=Q,", u"            pieces.append(dict(src=it[0], mat=it[2], label=it[3], poly=Q,"),
        (u"    try:                                                  # v2.16ab: no bare slivers between the pieces\n",
         u"    _REC['stages'].append(('box loop', [(k_, p_.get('src'), p_['mat'], p_['poly']) for k_, p_ in enumerate(pieces)]))\n"
         u"    try:                                                  # v2.16ab: no bare slivers between the pieces\n"),
        (u"    try:                                                  # v2.16az: touching pieces share one edge\n",
         u"    _REC['stages'].append(('leftovers', [(k_, p_.get('src'), p_['mat'], p_['poly']) for k_, p_ in enumerate(pieces)]))\n"
         u"    try:                                                  # v2.16az: touching pieces share one edge\n"),
        (u"    COVER_PIECES.extend(pieces)\n",
         u"    _REC['stages'].append(('snap', [(k_, p_.get('src'), p_['mat'], p_['poly']) for k_, p_ in enumerate(pieces)]))\n"
         u"    COVER_PIECES.extend(pieces)\n"),
    ])
    build_probe_main(ns)
    log = []
    w(u"JOB 34 bike source probe (read only): AcBuild %s imported; recorder in probe copies of _cover_items, cover_plan, main" % ns["VERSION"])
    r = ns["_probe_main"](log)
    ox, oy = r["ox"], r["oy"]
    REC["stages"].append(("end of cover_plan", [(k_, p_.get("src"), p_["mat"], p_["poly"]) for k_, p_ in enumerate(ns["COVER_PIECES"])]))
    fl = [l for l in log if "FLAG" in l or "ERROR" in l]
    w(u"run: %.0f s; %d houses in bld; %d masterplan pieces; FLAG lines in the probe's log: %d" % (
        time.time() - t0, len(r["bld"]), len(r["SP"]), len(fl)))
    for l in fl:
        w(u"  " + l[:400])
    for l in log:
        if l.startswith((u"ground covers (", u"house outlines")):
            w(u"  log: " + l[:300])
    B = REC["bikeu"]
    items = REC["items"] or []
    w(u"his drawn bike band BIKE_U: %s m2" % (u"%.1f" % B.area if B is not None else u"none"))

    def src_of(si):
        if si is None or si >= len(items):
            return (u"?", u"?")
        kind, mat, lab, sg = items[si]
        if sg is None:
            return (kind, u"%s (no source: added inside cover_plan)" % lab)
        k_, rid, inpic = sg
        sk = REC["srck"].get(rid)
        if sk:
            nm, pic, pk, cl, pid = sk
            return (kind, u"%s%s [PIECE_KEY %s, COVER_LAYERS %s]%s" % (nm, u" (traced picture)" if pic else u"", pk, cl,
                                                                       (u" pic %s" % pid) if pid else u""))
        return (kind, u"%s%s" % (lab, u" (traced picture)" if inpic else u""))

    tot = {}
    for st_name, ps in REC["stages"]:
        agg = {}
        for k_, si, mat, P in ps:
            if mat != "bike" or P is None or P.is_empty:
                continue
            kind, s_ = src_of(si)
            a_in = P.intersection(B).area if B is not None else 0.0
            a = agg.setdefault(s_, [0, 0.0, 0.0])
            a[0] += 1
            a[1] += a_in
            a[2] += P.area - a_in
        tot[st_name] = agg
    names = [s for s, _ in REC["stages"]]
    srcs = sorted(set(k for a in tot.values() for k in a), key=lambda k: -max(a.get(k, [0, 0, 0])[2] for a in tot.values()))
    w(u"")
    w(u"BIKE PIECES per source and step: pieces / m2 inside his band / m2 OUTSIDE it (survey m2)")
    for s_ in srcs:
        w(u"  %s" % s_)
        for st_name in names:
            a = tot[st_name].get(s_, [0, 0.0, 0.0])
            w(u"    %-18s %4d / %9.1f / %9.1f" % (st_name, a[0], a[1], a[2]))
    for st_name in names:
        a = tot[st_name]
        w(u"  ALL %-18s %4d / %9.1f / %9.1f" % (st_name, sum(v[0] for v in a.values()), sum(v[1] for v in a.values()),
                                              sum(v[2] for v in a.values())))
    w(u"")
    w(u"NOTCHES (JOB 33 c): bike area within 3 m of each notch, OUTSIDE his band, per step and source")
    for nx, ny in NOTCHES:
        p = Point(nx + ox, ny + oy)
        D = p.buffer(3.0)
        w(u"  notch %.2f,%.2f (survey %.2f,%.2f): band edge %.3f m away" % (nx, ny, p.x, p.y,
                                                                         B.exterior.distance(p) if B is not None and B.geom_type == "Polygon" else
                                                                         (min(g.exterior.distance(p) for g in B.geoms) if B is not None else -1)))
        for st_name, ps in REC["stages"]:
            rows = []
            for k_, si, mat, P in ps:
                if P is None or P.is_empty or P.distance(p) > 3.0:
                    continue
                g = P.intersection(D)
                out_ = g.difference(B).area if B is not None else g.area
                rows.append(u"#%d %s %s: %.3f m2 near, %.3f outside the band" % (k_, mat, src_of(si)[1][:70], g.area, out_))
            w(u"    %-18s %s" % (st_name, u"; ".join(rows) or u"no piece within 3 m"))
    w(u"")
    w(u"(%.0f s)" % (time.time() - t0))
    with builtins.open(OUT, "w", encoding="utf-8") as fh:
        fh.write(u"\n".join(L) + u"\n")
    print(u"written: %s" % OUT)


if __name__ == "__main__":
    main()
