import sys, math, numpy as np
sys.path.insert(0, r"C:\Users\Nil\Downloads\Bergama\ue5_render_nil"); import camera_free_v1 as C
S = C.Place("hub"); z = np.load(C.I + "facade_hub.npz"); P, N = z["P"], z["N"]; asp = 4095 / 1969; water = [i for i, q in enumerate(S.names) if "water" in q or "bed" in q]
r = np.hypot(S.R[:, 0] + 9, S.R[:, 1] + 40); print("trunks near:", [(S.R[i, :2].round(1).tolist(), "r %.2f" % S.R[i, 3], "crown %.1f m wide" % (2 * S.E[i, 3])) for i in np.argsort(r)[:7]])
R = []
for x in np.arange(-24, 24, 1.5):
    for y in np.arange(-46, -14, 1.5):
        g0, k = S.ground(x, y); g0, k = float(g0), int(k)
        if k < 0 or k in water: continue
        for eye in (1.6, 3.0):
            o = np.array([x, y, g0 + eye])
            if (((o - S.E[:, :3]) / (S.E[:, [3, 3, 4]] + .8)) ** 2).sum(1).min() < 1: continue
            f = ((P - o) * N).sum(1) < 0; Q = P[f]
            if f.sum() < 150: continue
            a = np.unwrap(np.arctan2(Q[:, 1] - y, Q[:, 0] - x)); m = (np.percentile(a, 3) + np.percentile(a, 97)) / 2; half = (np.percentile(a, 97) - np.percentile(a, 3)) / 2; lens = min(40, 18 / math.tan(min(half * 1.1, 1.2)))
            if lens < 24: continue
            d = np.array([math.cos(m), math.sin(m)]); w = S.R[:, :2] - o[:2]; q = np.linalg.norm(w, axis=1); inn = w @ d > q * math.cos(math.atan(18 / lens) + .03); size = np.where(inn, 2 * S.R[:, 3] / np.maximum(q, .1), 0).max() / (2 * 18 / lens)
            if size > .035: continue
            g, n, _ = S.past(o, Q); g = g & ~S.posts(o, Q); roof = ((Q[:, 2] - o[2]) / ((Q[:, :2] - o[:2]) @ d)).max(); sh = min(.3, max(-.05, lens / 36 * asp * roof - .23))
            R.append(((g & (n == 0)).mean(), (g * .4 ** n).mean(), x, y, eye, lens, sh, x + 50 * d[0], y + 50 * d[1], size, S.names[k], f.sum()))
print(len(R)); got = []
for q in sorted(R, key=lambda q: -q[0] - q[1]):
    if all(math.hypot(q[2] - p[2], q[3] - p[3]) > 4 for p in got): got.append(q)
    if len(got) == 9: break
for q in got: print("closed %.0f 60: %.0f at %.1f, %.1f eye %.1f lens %.0f shift %.2f to %.1f, %.1f thickest trunk %.1f %% of the width, %s, points %d" % (100 * q[0], 100 * q[1], *q[2:9], 100 * q[9], q[10], q[11]))