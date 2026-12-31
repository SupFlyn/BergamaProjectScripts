# -*- coding: utf-8 -*-
"""Bergama: a piece of the stone ramp on a high-water day, calculated as real flowing water with the add-on Pro Particles Studio 5.5.4 (FLIP).  v1, 31 Dec 2026.  New file, changes no older script.
Run     blender.exe --background --factory-startup --offline-mode --python bergama_pro_particles_river_v1.py -- <cell in m> <seconds of water> [tag]
        works only through the add-on's own functions (its terms forbid using the engine alone); no window, no preference is saved
Ground  stones and bed of river_winter.blend (same stones as in our pictures) as one closed ground, 2.5 cm squares.  Overhangs below a stone are lost
Data    164.1 l/s per metre of width = 5,400 l/s over 32.9 m (own division; both numbers from the job brief, from our earlier flow calculation, not measured on the river)
Ours    flat floor before the inflow, overflow sill 15 cm high at the end: 1.7 H^1.5 = q gives H = 21 cm, so the level water stands at about 36 cm (broad crested weir formula)
Foam    piece=front moves the box to the foreground of the view river_winter; foam=1 switches on the add-on's own spray, foam and bubbles (whitewater) and saves them alone as white_<tag>_<frame>.npz
Checks  height of the surface against our earlier flow calculation (river_flow_line_winter.npz), holes, number of parts"""
import json, math, os, sys, time, importlib
import numpy as np
import bpy

A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
CELL, SECONDS = float(A[0]) if A else .06, float(A[1]) if len(A) > 1 else 12.0
TAG = A[2] if len(A) > 2 else "c%02d" % round(CELL * 1000)
ROOT = r"C:\Users\Administrator\Downloads\Bergama"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bergama_river_piece_v1 as RP
RP.deep_line(True)
BLEND = ROOT + r"\Assets\output\bergama_octane\house\river_winter.blend"
FLOW = ROOT + r"\Assets\cached\render_outdoor\river_flow_line_winter.npz"
CACHE = r"D:\Bergama\cached\pro_particles_river"
OUT = ROOT + r"\output\bergama_octane\plugins_2026-12-31"
os.makedirs(CACHE, exist_ok=True)
Q = 5.4 / 32.9
FRONT, WHITE = "piece=front" in A, "foam=1" in A
X, Y, ZR = ((8.3, 15.3), (2.5, 6.9), (-.55, .95)) if FRONT else ((6.3, 15.3), (5.5, 10.0), (-.55, .95))      # the box of water
IN, HEAD, WEIR = X[0] + .15, .23, (14.70, 14.90, .15)
MORE = next((float(q[7:]) for q in A if q[:7] == "inflow="), 1.0)    # speed factor of the inflow: at 1.0 only 107 to 124 of the 164 l/s per m arrived (measured in run long6)
FPS = 24
LOG, T0 = [], time.time()


def log(*a):
    s = "%6.0f s  " % (time.time() - T0) + " ".join(str(q) for q in a)
    LOG.append(s); print(s, flush=True)
    open(os.path.join(OUT, "sim_%s.txt" % TAG), "w", encoding="utf-8").write("\n".join(LOG))


def ground():
    f = os.path.join(CACHE, "ground.npz")
    if not os.path.isfile(f):
        with bpy.data.libraries.load(BLEND, link=False) as (src, dst):
            dst.objects = [n for n in src.objects if n.startswith("RIVER_stones")]
        S = [(0, *RP.arrays(o.data)) for o in dst.objects]
        Z = RP.ground_of(S, RP.bed(()))
        mark = float(np.load(FLOW)["mark"])
        log("ground: %d stone bodies; sum of heights %.0f, in the earlier flow calculation %.0f" % (len(S), Z.sum(), mark))
        if abs(float(Z.sum()) - mark) > .002 * mark:
            log("FLAG ground differs from the earlier calculation")
        np.savez_compressed(f, Z=Z)
        for o in list(dst.objects):
            bpy.data.objects.remove(o)
    return np.load(f)["Z"]


def solid(Z):
    """closed body below the ground; flat inflow floor and sill worked in"""
    m = .4
    i = np.flatnonzero((RP.gx > X[0] - m) & (RP.gx < X[1] + m)); j = np.flatnonzero((RP.gy > Y[0] - m) & (RP.gy < Y[1] + m))
    x, y, z = RP.gx[i], RP.gy[j], Z[np.ix_(j, i)].astype(float).copy()
    k = x < IN + .45
    z[:, k] = RP.concrete(x[k]) + .13
    if "ground=flat" in A:                                  # trial: the same box without stones
        z[:] = RP.concrete(x)[None]
    z[:, x > WEIR[0]] = WEIR[2]
    z[:, x > WEIR[1]] = -.5
    ny, nx = z.shape
    P, R = np.meshgrid(x, y)
    top = np.stack([P, R, z], -1).reshape(-1, 3)
    low = top.copy(); low[:, 2] = -1.0
    a = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)).ravel(); n = nx * ny
    up = np.stack([a, a + 1, a + nx + 1, a + nx], 1)
    F = [up, up[:, ::-1] + n]
    rim = np.concatenate([np.arange(nx), np.arange(1, ny) * nx + nx - 1, (ny - 1) * nx + np.arange(nx - 2, -1, -1), np.arange(ny - 2, 0, -1) * nx])
    r2 = np.roll(rim, -1)
    F.append(np.stack([rim, rim + n, r2 + n, r2], 1))
    me = RP.mesh(bpy, "ground", np.concatenate([top, low]), np.concatenate(F), smooth=False)
    o = bpy.data.objects.new("ground", me)
    bpy.context.scene.collection.objects.link(o)
    import bmesh
    b = bmesh.new(); b.from_mesh(me)
    log("collider: %d faces, open edges %d, volume %.1f m3 (must be positive)" % (len(b.faces), sum(len(e.link_faces) != 2 for e in b.edges), b.calc_volume(signed=True))); b.free()
    return o


def compare(v, f, Z, flow, name):
    """height of the calculated surface on 5 cm squares against our earlier flow calculation"""
    d = .05
    x0, y0 = round(X[0] + .9, 3), round(Y[0] + .1, 3)       # to x 14.2 and 10 cm from the sides
    nx, ny = round((14.2 - x0) / d), round((Y[1] - .1 - y0) / d)
    top = np.full((ny, nx), -9.0)
    c = v[f]
    for w in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (1 / 3, 1 / 3, 1 / 3), (.5, .5, 0), (0, .5, .5), (.5, 0, .5)):
        p = c[:, 0] * w[0] + c[:, 1] * w[1] + c[:, 2] * w[2]
        i, j = np.floor((p[:, 0] - x0) / d).astype(int), np.floor((p[:, 1] - y0) / d).astype(int)
        k = (i >= 0) & (i < nx) & (j >= 0) & (j < ny)
        np.maximum.at(top, (j[k], i[k]), p[k, 2])
    a, b = round((x0 - RP.X0) / RP.DX), round((y0 - RP.Y0) / RP.DX)
    cut = lambda q: q[b:b + 2 * ny, a:a + 2 * nx].reshape(ny, 2, nx, 2)
    h, g = cut(flow["h"]).mean((1, 3)), cut(Z).mean((1, 3))
    old = cut(flow["h"] + Z).mean((1, 3))
    X_ = x0 + (np.arange(nx) + .5) * d
    wet = (h > .03) & (top > -5)
    R = {}
    for n, k in (("ramp x %.1f to 13.5" % x0, X_ < 13.5), ("level water x 13.5 to 14.2", X_ >= 13.5)):
        m = wet & k[None]
        R[n] = "above concrete %.1f cm (earlier %.1f), difference median %+.1f cm, middle spread %.1f cm" % (100 * np.median((top - RP.concrete(X_)[None])[m]), 100 * np.median((old - RP.concrete(X_)[None])[m]), 100 * np.median((top - old)[m]), 100 * (np.percentile((top - old)[m], 75) - np.percentile((top - old)[m], 25)))
    R["squares without water where the earlier calculation has more than 3 cm"] = "%.2f %%" % (100 * ((h > .03) & ((top < -5) | (top < g))).sum() / (h > .03).sum())
    for n, s in R.items():
        log(name, n + ":", s)
    return R


def main():
    bpy.ops.wm.read_homefile(use_empty=True)
    import addon_utils
    N = "bl_ext.user_default.pro_particles"
    if addon_utils.enable(N, default_set=False) is None:
        log("FLAG add-on did not start"); return
    M = lambda q: importlib.import_module(N + "." + q)
    PT, HD, ST, FO = M("modules.example_projects.particle_tools"), M("simulation.handlers"), M("state"), M("operators.flip_fluid_operators")
    log("add-on started; background", bpy.app.background, "demo", M("demo_mode").IS_DEMO, "| tag", TAG, "cell", CELL)
    Z = ground(); flow = np.load(FLOW); flow = {k: flow[k] for k in ("h", "u")}
    C = bpy.context
    sc = C.scene
    frames = round(SECONDS * FPS)
    st = PT.start(C, frames=frames, fps=FPS, substeps=1)
    st.use_caching = False
    col = solid(Z)
    c0 = float(RP.concrete(IN))
    em, src = PT.emitter(C, "Water", radius=CELL / 4 / 1.02, life_frames=100000, duration=100000, normal_velocity=0, seed=7)
    src.emit_from, src.shape_type, src.shape_fluid_mode, src.shape_fluid_speed = "SHAPE", "RECTANGLE", True, MORE * Q / HEAD
    src.shape_location, src.shape_rotation, src.shape_size = (IN, sum(Y) / 2, c0 + .14 + HEAD / 2), (0, math.pi / 2, 0), (HEAD, Y[1] - Y[0], 1)
    PT.effect(C, "GRAVITY")
    co = PT.effect(C, "COLLISION", name="Ground", collider_object=col, restitution=0, friction=.1)
    fl = PT.effect(C, "FLIP_FLUID", flip_voxel_size=CELL, flip_quality="HIGH", flip_viscosity=0, flip_surface_tension=0,
                   flip_prefill_enabled=True, flip_prefill_level=100 * (.36 - ZR[0]) / (ZR[1] - ZR[0]), flip_prefill_radius_mode="VOXEL_SIZE",
                   flip_prefill_emitter_profile="UID_%d" % em.unique_id, flip_max_substeps=8, flip_boundary_right="KILL", flip_boundary_top="OPEN")
    KIND = {}
    if WHITE:                                                # one profile for each kind, so that they can be told apart; these three emit nothing themselves
        for k, life, rad in (("spray", 20, .0015), ("foam", 60, .002), ("bubble", 30, .0015)):
            e, _s = PT.emitter(C, "White " + k, rate=0, radius=rad, radius_random=.6, life_frames=life, life_variation=.5)
            KIND[int(e.unique_id)] = k; setattr(fl, "flip_%s_emitter_profile" % k, "UID_%d" % e.unique_id)
        fl.flip_whitewater_enabled, fl.flip_whitewater_max_particles = True, 1500000
    for q in [q for q in A[3:] if q[:7] not in ("ground=", "inflow=") and q not in ("piece=front", "foam=1")]:        # trial values: name=value
        k, w = q.split("="); o = fl if k.startswith("flip") else st if k == "substeps" else co; setattr(o, k, type(getattr(o, k))(w if isinstance(getattr(o, k), str) else eval(w))); log("trial:", k, getattr(o, k))
    dom = FO.ensure_flip_domain_object(C, fl)
    dom.location, dom.scale = [sum(q) / 2 for q in (X, Y, ZR)], [q[1] - q[0] for q in (X, Y, ZR)]
    mi = PT.post_effect(C, "MESHER")
    ms = mi.mesher
    ms.display_mode, ms.voxel_size, ms.reconstruction, ms.topology = "GEOMETRY", CELL * .6, "ANISOTROPIC", "TRIANGLES"
    ms.radius_scale, ms.transfer_velocity = 2.0, True
    C.view_layer.update()
    log("inflow wanted %.1f l/s per m, speed %.2f m/s over %.0f cm; %d frames; mesher layers %d" % (1000 * Q, MORE * Q / HEAD, 100 * HEAD, frames, len(getattr(ms, "layers", ()))))
    t0 = time.time()
    for w in M("simulation.startup").prepare_steps(sc):
        w.wait()
        if time.time() - t0 > 15:                            # the first start on a card takes minutes: it prepares its programs once
            t0 = time.time(); log("engine prepares: %s of %s" % (ST.solver_compile_completed, ST.solver_compile_total))
    log("engine ready:", ST.solver_runtime_state, "pid", getattr(M("simulation.ipc_manager").session.SOLVER_PROCESS, "pid", None))
    st.is_baking = True
    HD.reset_simulation_state(st)
    prev, t1, R, last = None, time.time(), {}, None
    for n in range(1, frames + 1):
        want = n in (1, 2, frames) or n % (FPS // 2 if WHITE else FPS) == 0
        sc.frame_set(n)
        r = HD.simulate_frame(sc, C.evaluated_depsgraph_get(), st, n, prev, force_reload=n == 1, need_aos=want, force_copy_soa=False, cache_result=False, force_cpu_outputs=True)
        if not r:
            log("FLAG no answer at frame", n, ST.solver_runtime_state, ST.solver_error); break
        prev = {"count": r["count"], "_simulation_count": r["_simulation_count"]}
        if n in (1, 5) or n % FPS == 0:
            log("frame %d: %d particles, %.2f s a frame%s" % (n, r["count"], (time.time() - t1) / n, "  " + st.physics_event_warning if st.physics_event_warning else ""))
        if want and r.get("array") is not None:
            if WHITE:
                q = r["array"]; q = q[np.isin(q["emitter_idx"], list(KIND))]
                np.savez(os.path.join(CACHE, "white_%s_%04d.npz" % (TAG, n)), pos=q["pos"], vel=q["vel"], radius=q["radius"], age=q["age"], life=q["lifetime"], kind=np.array([("spray", "foam", "bubble").index(KIND[int(k)]) for k in q["emitter_idx"]], np.int8))
                log("frame %d: " % n + ", ".join("%s %d" % (s, (q["emitter_idx"] == k).sum()) for k, s in KIND.items()))
            else:
                np.save(os.path.join(CACHE, "parts_%s_%04d.npy" % (TAG, n)), r["array"])
        if want and r.get("_fluid_meshes"):
            q = r["_fluid_meshes"][0]["mesh"]
            v, f = np.asarray(q["vertices"], np.float32), np.asarray(q["triangles"], np.int64)
            log("frame %d: mesh %d points, %d faces" % (n, len(v), len(f)))
            if len(f):
                R = compare(v, f, Z, flow, "frame %d" % n)
                last = dict(v=v, f=f, vel=np.asarray(q.get("vertex_velocities") if q.get("vertex_velocities") is not None else np.zeros_like(v), np.float32), frame=n)
                np.savez(os.path.join(CACHE, "mesh_%s_%04d.npz" % (TAG, n)), **last)
    st.is_baking = False
    log("bake: %.0f s for %d frames" % (time.time() - t1, n))
    json.dump(dict(tag=TAG, cell=CELL, seconds=n / FPS, bake_s=round(time.time() - t1), particles=int(prev["count"]) if prev else 0, faces=int(len(last["f"])) if last else 0, checks=R), open(os.path.join(OUT, "sim_%s.json" % TAG), "w"), indent=1)
    M("simulation.ipc_manager").shutdown_solver_host()
    log("engine closed")


try:
    main()
except Exception:
    import traceback
    log("FLAG stopped: " + traceback.format_exc())
