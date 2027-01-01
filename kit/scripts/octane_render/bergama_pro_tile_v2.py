# -*- coding: utf-8 -*-
"""Bergama: one box of river water with Pro Particles Studio 5.5.4 (APIC), for any place where our own flow is known.  v2, 2 Jan 2027.  Replaces v1, which stays.
New     pressure solved to the end and even packing (v1 pressed the water together at the bed: 14 instead of 6 particles a box, 113 of 147 l/s per m);  a small pull along the stream makes up for the drag of the coarse boxes, regulated until the flow is ours;  flow counted by filled boxes;  no mesher of the tool: particles are saved, the sheet comes from bergama_pro_skin_v1.py
Run     blender.exe --background --factory-startup --offline-mode --python bergama_pro_tile_v2.py -- tag=<name> ground=<npz with Z> flow=<npz with h,u,v> box=x0,x1,y0,y1 cell=.02 seconds=3
        optional: body=<npz with v,t: closed ground with true stones; else made from Z>  from=1.0 (first saved second) every=12 (frames) out=<folder> winter=1 warm=1 keep=1 (state to go on from) resume=<state.npy>
Start   the box is filled and already flowing: every particle gets the level and the speed of our flow at its place, so it settles in about a second instead of four
Outlet  a sill that moves by itself until the level before it is ours.  Inflow: regulated until the flow through the middle of the box is ours
Speed   the tool's mesher is switched on only for the saved frames (left on it cost about 80 s a frame after the first mesh)
Needs   works only through the add-on's own functions (its terms); no window, no preference is saved"""
import importlib, json, math, os, subprocess, sys, time
import numpy as np
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bergama_river_piece_v1 as RP
O = dict(q.split("=", 1) for q in sys.argv[sys.argv.index("--") + 1:])
TAG, CELL, SECONDS = O["tag"], float(O.get("cell", .02)), float(O.get("seconds", 3))
X0, X1, Y0, Y1 = (float(q) for q in O["box"].split(","))
OUT, FROM, EVERY = O.get("out", r"D:\Bergama\cached\pro_tiles"), float(O.get("from", 1.0)), int(O.get("every", 12))
FINE, FPS, HEAD, SUB = float(O.get("radius", .28)), 24, .23, int(O.get("substeps", 6))
RP.deep_line(O.get("winter", "1") == "1")
os.makedirs(OUT, exist_ok=True)
LOG, T0 = [], time.time()


def log(*a):
    s = "%6.0f s  " % (time.time() - T0) + " ".join(str(q) for q in a)
    LOG.append(s); print(s, flush=True)
    open(os.path.join(OUT, TAG + ".txt"), "w", encoding="utf-8").write("\n".join(LOG))


def card():
    try:
        return int(subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=9).stdout.split()[0])
    except Exception:
        return -1


def at(A, x, y):
    a, b = (np.asarray(y) - RP.Y0) / RP.DX - .5, (np.asarray(x) - RP.X0) / RP.DX - .5
    i, j = np.clip(a.astype(int), 0, RP.NY - 2), np.clip(b.astype(int), 0, RP.NX - 2); a, b = np.clip(a - i, 0, 1), np.clip(b - j, 0, 1)
    return (A[i, j] * (1 - b) + A[i, j + 1] * b) * (1 - a) + (A[i + 1, j] * (1 - b) + A[i + 1, j + 1] * b) * a


def block(v0, v1):
    c = np.array([(x, y, z) for x in (v0[0], v1[0]) for y in (v0[1], v1[1]) for z in (v0[2], v1[2])], float)
    q = np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    return c, np.concatenate([q[:, :3], q[:, [0, 2, 3]]])


def ground(Z, lin, lout):
    """closed body from the heights: flat below the inflow, flat before the end where the sill stands"""
    m = .15
    i, j = np.flatnonzero((RP.gx > X0 - m) & (RP.gx < X1 + m)), np.flatnonzero((RP.gy > Y0 - m) & (RP.gy < Y1 + m))
    x, y, z = RP.gx[i], RP.gy[j], Z[np.ix_(j, i)].astype(float)
    k = RP.sst(X0 + .57, X0 + .42, x)[None]; z = z * (1 - k) + (lin - HEAD - .005) * k
    k = RP.sst(X1 - .60, X1 - .45, x)[None]; z = z * (1 - k) + np.minimum(z, lout - .25) * k
    z[:, x > X1 - .45] = lout - .30; z[:, x > X1 - .18] = lout - .9
    ny, nx = z.shape; low = min(z.min(), lout - .9) - .3
    P, R = np.meshgrid(x, y); top = np.stack([P, R, z], -1).reshape(-1, 3); b = top.copy(); b[:, 2] = low
    a = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)).ravel(); n = nx * ny
    up = np.stack([a, a + 1, a + nx + 1, a + nx], 1)
    rim = np.concatenate([np.arange(nx), np.arange(1, ny) * nx + nx - 1, (ny - 1) * nx + np.arange(nx - 2, -1, -1), np.arange(ny - 2, 0, -1) * nx]); r2 = np.roll(rim, -1)
    q = np.concatenate([up, up[:, ::-1] + n, np.stack([rim, rim + n, r2 + n, r2], 1)])
    return np.concatenate([top, b]), np.concatenate([q[:, :3], q[:, [0, 2, 3]]])


def main():
    bpy.ops.wm.read_homefile(use_empty=True)
    import addon_utils
    N = "bl_ext.user_default.pro_particles"
    if addon_utils.enable(N, default_set=True) is None:      # only in this run: started from factory settings, never saved
        log("FLAG add-on did not start"); return
    M = lambda q: importlib.import_module(N + "." + q)
    PT, HD, ST, FO = M("modules.example_projects.particle_tools"), M("simulation.handlers"), M("state"), M("operators.flip_fluid_operators")
    Z = np.load(O["ground"])["Z"]; F = np.load(O["flow"]); h, u, v = (F[k].astype(np.float32) for k in ("h", "u", "v"))
    S = RP.surface(h, Z)                                     # our level, carried on under the stones
    jy = (RP.gy > Y0 + .1) & (RP.gy < Y1 - .1)
    col = lambda a, b: np.ix_(jy, (RP.gx > a) & (RP.gx < b))
    lin, lout = float(np.median(S[col(X0 + .05, X0 + .5)])), float(np.median(S[col(X1 - 1.0, X1 - .55)]))
    MID = (X0 + .7, X1 - 1.1); want = float((h * u)[col(*MID)].mean())
    top = float(np.percentile(S[col(X0, X1)], 99.9)); ZR = (min(float(np.percentile(Z[col(X0 + .5, X1 - .5)], 1)), lout - .35) - .06, top + .22)
    C = bpy.context; sc = C.scene
    frames = round(SECONDS * FPS)
    st = PT.start(C, frames=frames, fps=FPS, substeps=SUB); st.use_caching = False

    def solid(name, vt):
        o = bpy.data.objects.new(name, RP.mesh(bpy, name, *vt, smooth=False)); sc.collection.objects.link(o)
        PT.effect(C, "COLLISION", name=name, collider_object=o, restitution=0, friction=0)
        return o
    if O.get("body"):
        b = np.load(O["body"]); solid("ground", (b["v"], b["t"]))
    else:
        solid("ground", ground(Z, lin, lout))
    sill = solid("sill", block((X1 - .36, Y0 - .1, lout - .9), (X1 - .21, Y1 + .1, lout - .10)))      # its top starts 10 cm below our level
    em, src = PT.emitter(C, "Water", radius=FINE * CELL, life_frames=1000000, duration=1000000, normal_velocity=0, seed=7)
    more = float(O.get("inflow", 1.1))
    src.emit_from, src.shape_type, src.shape_fluid_mode, src.shape_fluid_speed = "SHAPE", "RECTANGLE", True, more * want / HEAD
    src.shape_location, src.shape_rotation, src.shape_size = (X0 + .15, (Y0 + Y1) / 2, lin - HEAD / 2), (0, math.pi / 2, 0), (HEAD, Y1 - Y0, 1)
    gr = PT.effect(C, "GRAVITY"); pull, mem = float(O.get("pull", .08)), float(O.get("pull", .08)); gr.gravity_force = (pull, 0, -9.81)
    fl = PT.effect(C, "FLIP_FLUID", flip_voxel_size=CELL, flip_solver="APIC", flip_quality="HIGH", flip_viscosity=0, flip_surface_tension=0,
                   flip_prefill_enabled=True, flip_prefill_level=min(100.0, 100 * (top + .02 - ZR[0]) / (ZR[1] - ZR[0])), flip_prefill_radius_mode="CUSTOM", flip_prefill_radius=FINE * CELL,
                   flip_prefill_emitter_profile="UID_%d" % em.unique_id, flip_max_substeps=16, flip_boundary_right="KILL", flip_boundary_top="OPEN")
    fl.flip_pressure_use_quality_preset = False; fl.flip_pressure_accuracy, fl.flip_pressure_max_iterations = float(O.get("accuracy", 92)), int(O.get("iterations", 200))
    if O.get("reseed", "1") == "1":
        fl.flip_reseeding_enabled = True; fl.flip_reseeding_max_particles = 8; fl.flip_reseeding_min_particles = 4
    dom = FO.ensure_flip_domain_object(C, fl)
    dom.location, dom.scale = [sum(q) / 2 for q in ((X0, X1), (Y0, Y1), ZR)], [q[1] - q[0] for q in ((X0, X1), (Y0, Y1), ZR)]
    C.view_layer.update()
    log("box %.1f x %.1f x %.2f m, cell %.1f cm, %d frames; ours: level in %.3f, out %.3f, flow %.0f l/s per m" % (X1 - X0, Y1 - Y0, ZR[1] - ZR[0], 100 * CELL, frames, lin, lout, 1000 * want))
    for w in M("simulation.startup").prepare_steps(sc):
        w.wait()
    log("engine ready:", ST.solver_runtime_state, "card %d MB" % card())
    st.is_baking = True; HD.reset_simulation_state(st)
    d = .05; nx, ny = int((MID[1] - MID[0]) / d), int((Y1 - Y0 - .3) / d)
    cx, cy = np.meshgrid(MID[0] + d * (np.arange(nx) + .5), Y0 + .15 + d * (np.arange(ny) + .5))
    cs, cz, ch = at(S, cx, cy), at(Z, cx, cy), at(h, cx, cy)

    IN = (X0 + .4, X0 + 1.0); wantin = want      # closed side walls: the same flow passes everywhere

    def look(p, name):
        nonlocal inn
        x, y, z = p["pos"].T
        k = (x > MID[0]) & (x < MID[0] + nx * d) & (y > Y0 + .15) & (y < Y0 + .15 + ny * d)
        c = np.minimum(((y[k] - Y0 - .15) / d).astype(int), ny - 1) * nx + np.minimum(((x[k] - MID[0]) / d).astype(int), nx - 1)
        t = np.full(nx * ny, -9.0); np.maximum.at(t, c, z[k]); n = np.bincount(c, minlength=nx * ny); s = np.bincount(c, weights=p["vel"][k, 0], minlength=nx * ny) / np.maximum(n, 1)
        w = (n > 0) & (ch.ravel() > .03)
        B = np.stack([((x[k] - MID[0]) / CELL), (y[k] - Y0) / CELL, (z[k] - ZR[0]) / CELL], 1).astype(np.int64); B = (B[:, 0] * 1000 + B[:, 1]) * 400 + np.clip(B[:, 2], 0, 399)
        m = np.bincount(B); full = (m > 0).sum(); g = np.bincount(B, weights=p["vel"][k, 0]) / np.maximum(m, 1); W = np.minimum(m / 5.69, 1); LX = nx * d
        q = float((g * W).sum()) * CELL ** 3 / (LX * ny * d); pack = float(m.sum() / full)
        e = float(np.median((t + CELL / 4 - cs.ravel())[w]))
        i = (x > IN[0]) & (x < IN[1]) & (y > Y0 + .1) & (y < Y1 - .1); Q = np.floor((p["pos"][i] - (X0, Y0, ZR[0])) / CELL).astype(np.int64); Q = (Q[:, 0] * 1000 + Q[:, 1]) * 400 + np.clip(Q[:, 2], 0, 399)
        m = np.bincount(Q); inn = float((np.bincount(Q, weights=p["vel"][i, 0]) / np.maximum(m, 1) * np.minimum(m / 5.69, 1)).sum()) * CELL ** 3 / ((IN[1] - IN[0]) * (Y1 - Y0 - .2))
        o = (x > X1 - .95) & (x < X1 - .50) & (y > Y0 + .1) & (y < Y1 - .1); a = np.full(400, -9.0); np.maximum.at(a, np.minimum(((y[o] - Y0) / (Y1 - Y0) * 400).astype(int), 399), z[o])
        end = float(np.median(a[a > -9]) if (a > -9).any() else -9) + CELL / 4 - lout
        log("%s %d particles, level %+.1f cm, before the sill %+.1f cm, flow %.0f of %.0f l/s per m, speed %.2f m/s, packing %.1f, pull %.3f, 99.9 %% below %.1f, sill %.3f, inflow x %.2f gives %.0f of %.0f, card %d MB" % (
            name, len(p), 100 * e, 100 * end, 1000 * q, 1000 * want, np.median(p["vel"][k, 0]), pack, pull, np.percentile(np.linalg.norm(p["vel"][k], axis=1), 99.9), lout - .10 + sill.location.z, more, 1000 * inn, 1000 * wantin, card()))
        return e, end, q
    sill.location.z = -max(0.0, (want / 1.7) ** (2 / 3) - .10 - (want / .35) ** 2 / 19.62) if 'sill' not in O else float(O['sill'])      # depth over a sill that lets our flow pass (weir formula 1.7 h^1.5); with the 10 cm of v1 the water backed up
    prev, t1, R, reload, inn = None, time.time(), [], True, 0.0
    if O.get("resume"):
        a = np.load(O["resume"]); prev = {"count": len(a), "_simulation_count": len(a), "array": a}; fl.flip_prefill_enabled = False
        q = json.load(open(O["resume"][:-4] + ".json")); sill.location.z, more = q["sill"], q["more"]; pull = mem = pull if "pull" in O else q.get("pull", pull); log("frame", q.get("frame"), "pull %.2f" % pull,"goes on from", O["resume"])
    for n in range(1, frames + 1):
        t2 = time.time()
        save = n >= FROM * FPS and (frames - n) % EVERY == 0
        warm = n == 1 and O.get("warm", "1") == "1" and prev is None
        see = save or warm or n in (2, 4) or n % 6 == 0
        gr.gravity_force = (pull, 0, -9.81)
        src.shape_fluid_speed = more * want / HEAD
        C.view_layer.update()
        sc.frame_set(n)
        r = HD.simulate_frame(sc, C.evaluated_depsgraph_get(), st, n, prev, force_reload=reload, need_aos=see, force_copy_soa=False, cache_result=False, force_cpu_outputs=see)
        if not r:
            log("FLAG no answer at frame", n, ST.solver_runtime_state, ST.solver_error); break
        prev, reload = {"count": r["count"], "_simulation_count": r["_simulation_count"]}, False
        if warm:
            a = np.array(r["array"][:r["count"]]); x, y, z = a["pos"].T.astype(float)
            a = a[(z < at(S, x, y) - CELL / 4) & (at(h, x, y) > .004) | (x < X0 + .4) & (z < lin) | (x > X1 - .45) & (z < lout - .05)]
            x, y, z = a["pos"].T.astype(float); H, zz = np.maximum(at(h, x, y), .02), z - at(Z, x, y)
            f = np.clip(zz / H, .02, 1) ** (1 / 7) * 8 / 7           # one seventh power law over the depth
            a_ = np.random.default_rng(7).random(len(a)) < float(O.get("thin", .85)); a, x, y, f = a[a_], x[a_], y[a_], f[a_]      # the tool fills 6.9 a box but calculates to 5.8: without this the level rises 3 cm in half a second
            a["vel"] = np.stack([at(u, x, y) * f, at(v, x, y) * f, 0 * x], 1); a["old_pos"] = a["pos"]
            log("filled with %d particles; %d keep our level and speed" % (r["count"], len(a)))
            prev, reload, fl.flip_prefill_enabled = {"count": len(a), "_simulation_count": len(a), "array": a}, True, False
            look(a, "start:"); continue
        if see and r.get("array") is not None:
            a = r["array"][:r["count"]]
            e, end, q = look(a, "frame %d, %.0f s:" % (n, time.time() - t2))
            R.append((n, e, end, q))
            if n >= 6 and n % 6 == 0 and n < frames - 6:
                sill.location.z = float(np.clip(sill.location.z + np.clip(-.6 * end, -.03, .03), -.35, .12))
                more = float(np.clip(more * np.clip(1 + .6 * (wantin / max(inn, .2 * wantin) - 1), .85, 1.2), .7, 2.6))      # the supply: our flow just behind the inlet
                mem = float(np.clip(mem + 1 * e, 0, .6)); pull = float(np.clip(mem + 5 * e, 0, .8))                          # the pull: water too high = it runs too slowly
        if save:
            f_ = os.path.join(OUT, "%s_p%03d.npy" % (TAG, n)); np.save(f_, np.stack([a["pos"][:, q] for q in range(3)], 1).astype(np.float32)); log("saved", os.path.basename(f_), len(a), "particles")
            if O.get("keep", "1") == "1" and r.get("array") is not None:
                f_ = os.path.join(OUT, TAG + "_state"); np.save(f_ + "_new.npy", a); os.replace(f_ + "_new.npy", f_ + ".npy"); json.dump(dict(sill=sill.location.z, more=more, pull=mem, frame=n), open(f_ + ".json", "w"))
    st.is_baking = False
    log("bake: %.0f s for %d frames, %d particles" % (time.time() - t1, n, prev["count"] if prev else 0))
    json.dump(dict(tag=TAG, cell=CELL, box=[X0, X1, Y0, Y1], bake_s=round(time.time() - t1), wanted=want, steps=R), open(os.path.join(OUT, TAG + ".json"), "w"), indent=1)
    M("simulation.ipc_manager").shutdown_solver_host()
    log("engine closed")


try:
    main()
except Exception:
    import traceback
    log("FLAG stopped: " + traceback.format_exc())
sys.stdout.flush()
os._exit(0)
