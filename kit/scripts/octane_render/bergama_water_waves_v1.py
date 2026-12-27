# -*- coding: utf-8 -*-
"""Bergama: ripples of the river as a wave simulation on top of the simulated current.  v1, 26 Dec 2026.  Plain Python (numpy), 6 threads, no graphics card.
Run     python bergama_water_waves_v1.py <block> <current name> [seconds]          e.g. e2_boulders_and_earth coarse 14
Reads   cached/bergama_octane/liquid/<block>_<name>.npz  (bergama_water_liquid_v1.py), output/bergama_octane/water/<block>_bed.npy, <block>_ducks.npy (optional)
Writes  output/bergama_octane/water/<block>_V7_surface.npz: h (m, 1600 x 1600 over 28 x 28 m), live (0 sheltered to 1 lively), u, v (m per s);  <block>_V7_surface.png to look at
What    Real water waves, gravity and surface tension, real speed for every length, carried by the current; stones and bank stop them.
        Light gusts raise them in patches, sheltered water loses them; every duck pushes the water on its way and draws its own wake.
        Look choices, not measurements: SPEED of the current, WIND direction, STEEP."""
import json, math, os, sys, time
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt

ROOT = (os.environ.get("BGA_ASSETS") or os.path.join(os.path.expanduser("~"), "Downloads", "Bergama", "Assets"))
KEY, NAME = sys.argv[1:3]
SEC = float(sys.argv[3]) if len(sys.argv) > 3 else 14.0
W = os.path.join(ROOT, "output", "bergama_octane", "water")
N, L = 1600, 28.0                      # 1.75 cm grid; block = middle 24 m
SPEED, WIND, STEEP = 0.20, -65.0, 0.075       # middle of the current in m per s;  waves run mainly this way (degrees from +x);  mean steepness in lively water
DX, T0 = L / N, time.time()
rng = np.random.default_rng(7)
try:
    import scipy.fft as sf
    f2, i2 = (lambda a: sf.rfft2(a, workers=6)), (lambda a, s: sf.irfft2(a, s, workers=6))
    c2, ci = (lambda a: sf.fft2(a, workers=6)), (lambda a: sf.ifft2(a, workers=6))
except ImportError:
    f2, i2, c2, ci = np.fft.rfft2, np.fft.irfft2, np.fft.fft2, np.fft.ifft2
kx, ky = np.meshgrid(2 * np.pi * np.fft.rfftfreq(N, DX), 2 * np.pi * np.fft.fftfreq(N, DX))
k = np.hypot(kx, ky)
kk = np.maximum(k, 1e-3)


def soft(a, s):
    """blur, s in metres"""
    return i2(f2(a) * np.exp(-.5 * (s * k) ** 2), (N, N))


def sst(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def field(a, x0, y0, d, fill="edge"):
    """grid a (first cell centre x0, y0, spacing d) -> wave grid"""
    g = (np.arange(N) + .5) * DX - L / 2
    q, p = ((g - o) / d for o in (x0, y0))
    q, p = np.clip(q, 0, a.shape[1] - 1.001), np.clip(p, 0, a.shape[0] - 1.001)
    i, j = q.astype(int), p.astype(int)
    s, t = (q - i)[None], (p - j)[:, None]
    return (a[np.ix_(j, i)] * (1 - s) + a[np.ix_(j, i + 1)] * s) * (1 - t) + (a[np.ix_(j + 1, i)] * (1 - s) + a[np.ix_(j + 1, i + 1)] * s) * t


# ---- current from the liquid simulation, ground from the block
S = np.load(os.path.join(ROOT, "cached", "bergama_octane", "liquid", "%s_%s.npz" % (KEY, NAME)))
c, (x0, x1, y0, y1) = float(S["cell"]), S["box"]
bad = S["solid"] | ~np.isfinite(S["h"])
U, V = (field(np.where(bad, 0, S[q]), x0 + c / 2, y0 + c / 2, c) for q in "uv")
g = (np.arange(1200) + .5) / 50 - 12
B = field(np.load(os.path.join(W, KEY + "_bed.npy")) - (69.1527 + .0009 * g[None] + .0020 * g[:, None]), -11.99, -11.99, .02)
dry = B > -.004
MID = float(np.median(-B[~dry]))                                                      # shallow rivers (15 cm in the season blocks): deep part = more than 0.7 of the middle depth
r = SPEED / max(np.median(np.hypot(U, V)[~dry & (B < -min(.25, .7 * MID))]), 1e-6)
U, V = (soft(np.where(dry, 0, q * r), .06) for q in (U, V))
q = np.minimum(1, .55 / np.maximum(np.abs(U) + np.abs(V), 1e-6))                      # jets between stones in very shallow water: faster than this the time step can't follow
print("current held back in %.2f %% of the water, fastest was %.2f m/s" % (100 * (q[~dry] < 1).mean(), (np.abs(U) + np.abs(V)).max()))
U, V = U * q, V * q
sp = np.hypot(U, V)
print("current: factor %.3f, middle %.3f m/s, 5-95 %% %s" % (r, np.median(sp[~dry]), np.percentile(sp[~dry], [5, 95]).round(3)))
free = 1 - sst(.0, .9, soft(dry.astype(float), .03))                                  # 0 in stones, 1 in open water
shel = soft(dry.astype(float), .55)                                                   # near bank and stones
calm = 1 - sst(.35, .95, soft(sp, .15) / SPEED)                                       # slack water behind stones and along the bank

# ---- light gusts: large soft patches that drift with the wind
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bergama_water_flow_v1 as FL
Z_ = np.load(os.path.join(W, KEY + "_bed.npy")) - (69.1527 + .0009 * g[None] + .0020 * g[:, None])
RUN = FL.river(Z_, 0.0)                                                                # bands, smooth lines and trails along the current
band, thin, trail, vee = (field(RUN[q].astype(np.float64), -12 + 12 / 1024, -12 + 12 / 1024, 24 / 1024) for q in ("band", "thin", "trail", "vee"))
ks = np.maximum(np.hypot(kx, 3.2 * ky), 1e-3)                                          # patches three times longer along the current
a = f2(rng.standard_normal((N, N))) * np.exp(-.5 * (np.log(ks / (2 * np.pi / 3.2)) / .55) ** 2)
G = i2(a, (N, N)); G = (G - G.mean()) / G.std()
a = f2(rng.standard_normal((N, N))) * np.exp(-.5 * (np.log(kk / (2 * np.pi / 1.6)) / .5) ** 2)
G2 = i2(a, (N, N)); G += .60 * G2 / G2.std()
near = sst(.02, .45, soft(dry.astype(float), .35))                                    # within about half a metre of stones and bank
raw = (.7 * G + 1.1 * (band - .5) / .29) - 2.2 * calm - 1.6 * near - 1.4 * thin - .8 * trail
lo, hi = np.percentile(raw[~dry][::7], [34, 93])                                       # a good third of the water stays nearly smooth
live = soft(sst(lo, hi, raw), .28)

# ---- waves: start with a natural mix of lengths, then let them run
g_, st, dep = 9.81, 7.3e-5, min(.40, MID)
om = np.sqrt((g_ * kk + st * kk ** 3) * np.tanh(kk * dep))
K = kk * np.tanh(kk * dep)
dt, T = .02, SEC
J = os.path.join(ROOT, "cached", "edge_blocks", KEY, "scene.json")                     # a river to high y is simulated mirrored: mirror the wind too, so the crests look the same in every picture
if os.path.isfile(J) and json.load(open(J, encoding="utf-8")).get("river_flows_to_local_y") == 1:
    WIND = -WIND
if KEY[:2] == "j_":                                      # river along local x: x and y change places
    WIND = 90 + 65
print("wind %.0f degrees" % WIND)
an = np.arctan2(ky, kx) - math.radians(WIND)
sp1 = np.exp(-.5 * (np.log(kk / (2 * np.pi / .42)) / .85) ** 2) / kk ** 1.6 * (.10 + np.clip(np.cos(an), 0, 1) ** 2)       # main waves 15 cm to 1 m
sp2 = np.exp(-.5 * (np.log(kk / (2 * np.pi / .12)) / .40) ** 2) / kk ** 1.7 * (.25 + np.clip(np.cos(an), 0, 1)) * .55       # fine ripples
A = (sp1 + sp2) * (f2(rng.standard_normal((N, N))))
A[k < 2 * np.pi / 3.5] = 0
eta = i2(A, (N, N)); phi = i2(-1j * A * g_ / om * (1 + st * kk ** 2 / g_), (N, N))      # running waves, one way
gy, gx = np.gradient(eta, DX)
q = STEEP / math.sqrt((gx ** 2 + gy ** 2).mean())
eta *= q; phi *= q
C, Sn = np.cos(om * dt), np.sin(om * dt)
damp = np.exp(-dt * (2 * 1.5e-6 * kk ** 2 + .04)) * np.exp(-(kk * DX / 2.4) ** 8)
want = STEEP * (.12 + .88 * live)                                                      # steepness the wind keeps up in each place
KX, KY = np.meshgrid(2 * np.pi * np.fft.fftfreq(N, DX), 2 * np.pi * np.fft.fftfreq(N, DX))
keep = np.exp(-(np.hypot(KX, KY) * DX / 2.2) ** 8)
to = lambda q: np.exp(-dt * .9 * (1 - np.clip(np.cos(q), 0, 1)))                       # waves across and against the wind fade first: no round rings
go, back = to(an), to(an + math.pi)


def fresh():
    """a new piece of the same wave mix, steepness 1: the wind starts new crests all the time, so no crest grows long and no ring stays"""
    a_ = (sp1 + sp2) * f2(rng.standard_normal((N, N)))
    a_[k < 2 * np.pi / 3.5] = 0
    e_, p_ = i2(a_, (N, N)), i2(-1j * a_ * g_ / om * (1 + st * kk ** 2 / g_), (N, N))
    j_, i_ = np.gradient(e_, DX)
    s_ = 1 / math.sqrt((j_ ** 2 + i_ ** 2).mean())
    return e_ * s_, p_ * s_


def carried(q):
    """rate of change of a field that the current carries along"""
    Q = c2(q) * keep * 1j
    return -(U * ci(Q * KX) + V * ci(Q * KY))


D = np.load(os.path.join(W, KEY + "_ducks.npy")) if os.path.isfile(os.path.join(W, KEY + "_ducks.npy")) else np.zeros((0, 4))
x = (np.arange(N) + .5) * DX - L / 2
pad = np.minimum(1, np.minimum(N - 1 - np.arange(N), np.arange(N)) * DX / 1.2)
edge = np.exp(-dt * 3 * (1 - np.minimum(pad[:, None], pad[None])))                    # waves leave the field
steps = int(T / dt)
for n in range(steps):
    e, p = f2(eta), f2(phi)
    e, p = (C * e + Sn * K / om * p) * damp, (C * p - Sn * om / K * e) * damp
    q = 1j * K / om * p
    f, w_ = .5 * (e + q) * go, .5 * (e - q) * back                                    # part that runs along k, part that runs against it
    e, p = f + w_, -1j * om / K * (f - w_)
    z = i2(e, (N, N)) + 1j * i2(p, (N, N))                                            # both fields in one, carried by the current (third order, stable up to 1.7 waves per step)
    a1 = z + dt * carried(z)
    a2 = .75 * z + .25 * (a1 + dt * carried(a1))
    z = z / 3 + 2 / 3 * (a2 + dt * carried(a2))
    eta, phi = z.real, z.imag
    if n % 25 == 0:
        gy, gx = np.gradient(eta, DX)
        loc = np.sqrt(np.maximum(soft(gx * gx + gy * gy, .25), 1e-10))
        grow = np.exp(dt * (.7 * np.clip(1 - loc / want, -2.5, .8) - 3.0 * near))
        e_, p_ = fresh()
        q_ = .30 * STEEP * live * (1 - near)
        eta += q_ * e_; phi += q_ * p_
    m = grow * edge * (1 - (1 - free) * .35)
    eta *= m; phi *= m
    left = T - (n + 1) * dt
    for dx_, dy_, tx, ty in D:                                                        # swimming ducks, 0.33 m per s over the ground, ending where they are in the picture
        v = .33 * min(1.0, (T - left) / 1.5)
        X, Y = dx_ - tx * .33 * left, dy_ - ty * .33 * left
        i, j = int((X + L / 2) / DX), int((Y + L / 2) / DX)
        o = 24
        if not (o < i < N - o and o < j < N - o):
            continue
        xx, yy = x[i - o:i + o][None] - X, x[j - o:j + o][:, None] - Y
        al, ac = xx * tx + yy * ty, -xx * ty + yy * tx
        phi[j - o:j + o, i - o:i + o] -= dt * .055 * v / .33 * np.exp(-(al / .11) ** 2 - (ac / .07) ** 2)
    if n % 25 == 0 and not np.abs(eta).max() < .5:
        raise RuntimeError("FLAG stopped: the waves ran away after %.1f s, highest %.1f m" % (n * dt, np.abs(eta).max()))
    if n % 100 == 0:
        print("%.1f s of %.1f, waves %.2f mm, %.0f s" % (n * dt, T, 1000 * eta[~dry].std(), time.time() - T0), flush=True)

# ---- slopes in lively water to the wanted steepness; long soft heave of the current from the liquid
gy, gx = np.gradient(eta, DX)
s = np.hypot(gx, gy)
far = np.ones_like(dry)
for q in D:
    far &= np.hypot(x[None] - q[0], x[:, None] - q[1]) > 1.2
q = STEEP / math.sqrt((s[(live > .6) & ~dry & far] ** 2).mean())
wake = np.zeros_like(eta)
eta *= q
print("ducks %d, factor to the wanted steepness %.2f" % (len(D), q))
sp_ = soft(sp, .10)
heave = -(sp_ ** 2 - np.median(sp_[~dry] ** 2)) / (2 * g_)                            # Bernoulli: higher before a stone, lower beside it
h = eta + soft(np.where(dry, 0, heave), .05)

# ---- drawn on top, small: long flat swell, soft bow wave before stones, trails behind them, V behind ducks
for lam, wid, stp in ((.80, .25, .014), (5.0, .30, .012)):
    a = f2(rng.standard_normal((N, N))) * np.exp(-.5 * (np.log(kk / (2 * np.pi / lam)) / wid) ** 2) * (.25 + np.clip(np.cos(an), 0, 1))
    a = i2(a, (N, N)); gy, gx = np.gradient(a, DX)
    h += a * stp / math.sqrt((gx ** 2 + gy ** 2).mean()) * (1 - .8 * near)
far_ = distance_transform_edt(~dry) * DX
gy, gx = np.gradient(soft(np.minimum(far_, 1.0), .04), DX)
h += .0011 * np.cos(2 * np.pi * (far_ - .05) / .17) * np.exp(-far_ / .13) * sst(.35, .95, gy) * (far_ > 0)      # the river runs to low y: upstream side = +y
h += .55 * vee * (~dry)
for dx_, dy_, tx, ty in D:
    X, Y = x[None] - dx_, x[:, None] - dy_
    bk, ac = -(X * tx + Y * ty) - .10, np.abs(-X * ty + Y * tx)
    on = sst(0, .12, bk) * np.exp(-np.clip(bk, 0, None) / .75) * np.exp(-((ac - .06 - .33 * bk) / (.030 + .07 * np.clip(bk, 0, None))) ** 2)
    h += .0030 * on * np.cos(2 * np.pi * (.55 * bk + .83 * ac) / .10)
gy, gx = np.gradient(h, DX)
s = np.hypot(gx, gy)
for nm, m in (("lively", (live > .6) & ~dry), ("sheltered", (live < .2) & ~dry), ("all water", ~dry)):
    print("%s: %.0f %% of the water, steepness %.3f, waves %.1f mm" % (nm, 100 * m.sum() / (~dry).sum(), math.sqrt((s[m] ** 2).mean()), 1000 * h[m].std()))
if not np.isfinite(h).all():
    print("FLAG the waves ran away")
    sys.exit(1)
np.savez(os.path.join(W, KEY + "_V7_surface.npz"), h=h.astype(np.float32), live=live.astype(np.float32), u=U.astype(np.float32), v=V.astype(np.float32), dry=dry)
lit = .5 + 2.6 * (gx * -.6 + gy * .6)                                                 # quick relief, not the look
Image.fromarray((np.clip(np.where(dry, .9, lit), 0, 1) * 255).astype(np.uint8)[::-1]).save(os.path.join(W, KEY + "_V7_surface.png"))
print("done %.0f s" % (time.time() - T0))
