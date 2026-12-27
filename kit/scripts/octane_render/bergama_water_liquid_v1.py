# -*- coding: utf-8 -*-
"""Bergama: liquid simulation (Mantaflow, FLIP) of the river of a block.  v1, 26 Dec 2026.  Processor only, no Octane.
Run     blender.exe --background --factory-startup --python bergama_water_liquid_v1.py -- <block> <name> <cell m> <frames>      e.g. e2_boulders_and_earth coarse .10 250
Needs   output/bergama_octane/water/<block>_bed.npy  (height of the solid ground with its boulders, 24 x 24 m)
Writes  cached/bergama_octane/liquid/<block>_<name>/  (simulation) and <block>_<name>.npz: u, v (m per s, top layer), h (m above still water), solid; first index y (low to high), second x
Set-up  The fall of the river is taken out (still level = 0), the current comes from a reservoir upstream (higher by HEAD) and a weir downstream, both outside the block.
        SPEED is a look choice, not a measured value."""
import bpy, glob, os, sys, time, traceback
import numpy as np

ROOT = (os.environ.get("BGA_ASSETS") or os.path.join(os.path.expanduser("~"), "Downloads", "Bergama", "Assets"))
KEY, NAME, CELL, N = sys.argv[sys.argv.index("--") + 1:][:4]
CELL, N = float(CELL), int(N)
SPEED, HEAD, CREST = .20, .02, -.16
X0, X1, Y0, Y1, Z0, Z1 = float(os.environ.get("LIQ_X0", "-6")), float(os.environ.get("LIQ_X1", "14")), -15.0, 15.0, -.70, .50        # river runs to low y
DT = .08                                                           # seconds of river time per frame
OUT = os.path.join(ROOT, "cached", "bergama_octane", "liquid")
DIR = os.path.join(OUT, KEY + "_" + NAME)
os.makedirs(DIR, exist_ok=True)
LOG, T0 = [], time.time()


def log(x):
    LOG.append(x)
    print("LIQ " + x, flush=True)
    open(os.path.join(OUT, KEY + "_" + NAME + ".txt"), "w", encoding="utf-8").write("\n".join(LOG))


def mesh(name, V, F):
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def box(name, x0, x1, y0, y1, z0, z1):
    V = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    return mesh(name, V, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)])


def ground():
    """bed and stones as one closed body, still level = 0; beyond the block the edge goes on"""
    Z = np.load(os.path.join(OUT, "..", "..", "..", "output", "bergama_octane", "water", KEY + "_bed.npy"))
    g = (np.arange(1200) + .5) / 50 - 12
    Z = Z - (69.1527 + .0009 * g[None, :] + .0020 * g[:, None])     # plane through the water surface of e2
    s = min(.05, CELL)
    x, y = np.arange(X0 - .5, X1 + .5 + s / 2, s), np.arange(Y0 - .5, Y1 + .5 + s / 2, s)
    k = max(1, int(round(s * 50)))
    P = np.pad(Z, k, mode="edge")
    P = np.mean([P[k + a:k + a + 1200, k + b:k + b + 1200] for a in range(-(k // 2), k // 2 + 1) for b in range(-(k // 2), k // 2 + 1)], 0)
    i, j = (np.clip(((q + 12) * 50).astype(int), 0, 1199) for q in (x, y))
    H = np.clip(P[np.ix_(j, i)], Z0 + 2.5 * CELL, Z1 - .02)
    ny, nx = H.shape
    X, Y = np.meshgrid(x, y)
    lo = np.full_like(H, Z0 - .5)
    if "g" in os.environ.get("LIQ_TEST", ""):
        lo[:] = Z0 + .5 * CELL
        X, Y = X.clip(X0 + .3 * CELL, X1 - .3 * CELL), Y.clip(Y0 + .3 * CELL, Y1 - .3 * CELL)
    V = np.concatenate([np.stack([X, Y, H], -1).reshape(-1, 3), np.stack([X, Y, lo], -1).reshape(-1, 3)])
    q = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)).ravel()
    m = nx * ny
    F = [np.c_[q, q + 1, q + nx + 1, q + nx], np.c_[q + m, q + m + nx, q + m + nx + 1, q + m + 1]]
    a = np.arange(nx - 1); F += [np.c_[a, a + m, a + m + 1, a + 1]]; a = a + (ny - 1) * nx; F += [np.c_[a, a + 1, a + m + 1, a + m]]
    a = np.arange(ny - 1) * nx; F += [np.c_[a, a + nx, a + nx + m, a + m]]; a = a + nx - 1; F += [np.c_[a, a + m, a + nx + m, a + nx]]
    log("ground %d x %d, depth middle %.2f m, deepest %.2f m, water %.0f %% of the field" % (nx, ny, -np.median(H[H < 0]), -H.min(), 100 * (H < 0).mean()))
    return mesh("ground", V.tolist(), np.concatenate(F).tolist())


def role(o, kind):
    bpy.context.view_layer.objects.active = o
    o.modifiers.new("Fluid", "FLUID").fluid_type = kind
    return o.modifiers["Fluid"]


def flow(o, how, v=None):
    s = role(o, "FLOW").flow_settings
    s.flow_type, s.flow_behavior = "LIQUID", how
    if v:
        s.use_initial_velocity = True
        s.velocity_coord = (0, -v, 0)


def main():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end, sc.render.fps = 1, N, 25
    dom = box("domain", X0, X1, Y0, Y1, Z0, Z1)
    d = role(dom, "DOMAIN").domain_settings
    d.domain_type = "LIQUID"
    d.cache_directory, d.cache_type, d.cache_data_format = DIR, "ALL", "OPENVDB"
    d.cache_frame_start, d.cache_frame_end = 1, N
    d.resolution_max = int(round((Y1 - Y0) / CELL))
    T = os.environ.get("LIQ_TEST", "")
    if "b" not in T:
        for q in ("front", "back", "left", "right", "top", "bottom"):
            log("wall %s was %s" % (q, getattr(d, "use_collision_border_" + q)))
            setattr(d, "use_collision_border_" + q, True)
    d.time_scale = DT * 25                                          # frame at 25 per second and scale 1 = 0.04 s
    d.use_adaptive_timesteps, d.cfl_condition, d.timesteps_min, d.timesteps_max = True, 3.0, 1, 6
    d.use_spray_particles = d.use_foam_particles = d.use_bubble_particles = False
    d.use_mesh = CELL < .09 and "LIQ_NOMESH" not in os.environ
    d.mesh_scale = 1
    d.use_fractions, d.fractions_threshold, d.fractions_distance = False, .05, .5      # partly filled cells let the water leak through the bed (tested 26 Dec)
    d.flip_ratio, d.particle_number, d.particle_randomness, d.particle_radius, d.particle_band_width = .90, 2, .05, 1.0, 3.0
    e = role(ground(), "EFFECTOR").effector_settings
    e.effector_type, e.surface_distance = "COLLISION", 1.5 if "s" in T else 0.0
    role(box("weir", X0 - .5, X1 + .5, Y0 + .7, Y0 + 1.0, Z0 - .5, CREST), "EFFECTOR").effector_settings.effector_type = "COLLISION"
    flow(box("river", X0 + .02, X1 - .02, Y0 + 1.0, Y1 - .02, Z0 + .02, 0), "GEOMETRY", SPEED)
    flow(box("reservoir", X0 + .02, X1 - .02, Y1 - .8, Y1 - .02, Z0 + .02, HEAD), "INFLOW", SPEED)
    flow(box("drain", X0 + .02, X1 - .02, Y0 + .02, Y0 + .6, Z0 + .02, .3), "OUTFLOW")
    bpy.context.view_layer.objects.active = dom
    dom.select_set(True)
    log("%d cells along the river, %d frames of %.2f s, set up after %.0f s" % (d.resolution_max, N, DT, time.time() - T0))
    log("bake: %s" % bpy.ops.fluid.bake_all())
    log("simulation %.0f s" % (time.time() - T0))
    read()


def read():
    """middle of the last frames -> current just under the surface;  last surface mesh, if saved -> height"""
    import gzip, openvdb, struct
    fs = sorted(glob.glob(os.path.join(DIR, "data", "fluid_data_*.vdb")))
    log("%d frames saved" % len(fs))
    n = [int(round(q / CELL)) for q in (X1 - X0, Y1 - Y0, Z1 - Z0)]
    top = int((-.03 - Z0) / CELL)                                   # layer with the point 3 cm under the still level
    P = []
    for f in fs[-26:-1:3]:
        w = np.zeros(n + [3], np.float32)
        openvdb.read(f, "velocity").copyToArray(w)
        P.append(w[:, :, top - 1:top + 1, :2].mean(2))
    P = np.array(P)
    U, V = P[..., 0].mean(0).T, P[..., 1].mean(0).T
    x, y = X0 + (np.arange(n[0]) + .5) * CELL, Y0 + (np.arange(n[1]) + .5) * CELL
    Z = np.load(os.path.join(ROOT, "output", "bergama_octane", "water", KEY + "_bed.npy"))
    i, j = (np.clip(((q + 12) * 50).astype(int), 0, 1199) for q in (x, y))
    solid = Z[np.ix_(j, i)] - (69.1527 + .0009 * x[None] + .0020 * y[:, None]) > -.03
    ok = ~solid
    log("current as saved: across %.4f, along %.4f (middle), 5-95 %% %s, change between frames %.4f" % (np.median(U[ok]), np.median(V[ok]), np.percentile(V[ok], [5, 95]).round(4), np.median(P[..., 1].std(0).T[ok])))
    h = np.zeros_like(U)
    m = sorted(glob.glob(os.path.join(DIR, "mesh", "fluid_mesh_*.bobj.gz")))
    if m:
        b = gzip.open(m[-2 if len(m) > 1 else -1]).read()
        k = struct.unpack("i", b[:4])[0]
        c = np.frombuffer(b, "<f4", 3 * k, 4).reshape(-1, 3)
        log("surface mesh: %d points, from %s to %s" % (k, c.min(0).round(3), c.max(0).round(3)))
        np.save(os.path.join(OUT, KEY + "_" + NAME + "_mesh.npy"), c)
    np.savez(os.path.join(OUT, KEY + "_" + NAME + ".npz"), u=U, v=V, h=h, solid=solid, box=[X0, X1, Y0, Y1], cell=CELL)


try:
    read() if "read" in sys.argv else main()
except Exception:
    log("FLAG stopped: " + traceback.format_exc())
