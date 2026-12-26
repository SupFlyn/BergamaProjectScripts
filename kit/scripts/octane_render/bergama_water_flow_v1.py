# -*- coding: utf-8 -*-
"""Bergama: where a calm river runs: lines of the current around bank and stones, bands along them, trails and faint V behind stones, places for floating leaves.  v1, 26 Dec 2026
Used by bergama_octane_water_v1.py (version V5). All fields: rows from low y to high y; the river runs towards low y.
lines(): the current is worked out as smooth flow without friction (stream function, Laplace) with bank and stones as obstacles: s runs from 0 at the bank to about 12 across the river, in metres."""
import math
import numpy as np

SIZE = 24.0


def shrink(Z, k):
    n = Z.shape[0] // k
    return Z[:n * k, :n * k].reshape(n, k, n, k)


def labels(a):
    """number for each connected piece, 0 = nothing"""
    L = np.where(a, np.arange(1, a.size + 1).reshape(a.shape), 0)
    while True:
        P = np.pad(L, 1)
        M = np.where(a, np.max([P[1:-1, 1:-1], P[2:, 1:-1], P[:-2, 1:-1], P[1:-1, 2:], P[1:-1, :-2]], 0), 0)
        if (M == L).all():
            return L
        L = M


def lines(dry):
    """dry: n x n, True where bank or stone stands above the water -> s (metres across the river), stones [(label mask)], bank mask"""
    n = dry.shape[0]
    L = labels(dry)
    bank = np.zeros_like(dry)
    for q in np.unique(L[:, 0][L[:, 0] > 0]):
        bank |= L == q
    for j in range(n):                                       # everything on the land side of the outermost bank point counts as bank
        w = np.where(bank[j])[0]
        if len(w):
            bank[j, :w[-1] + 1] = True
    stones = [L == q for q in np.unique(L[dry & ~bank]) if q and (L == q).sum() * (SIZE / n) ** 2 > .03]
    edge = np.array([np.where(b)[0][-1] if b.any() else 0 for b in bank]) * SIZE / n
    x = (np.arange(n) + .5) * SIZE / n
    e = edge.mean()
    s = np.clip((x[None] - edge[:, None]) / (SIZE - edge[:, None]), 0, 1) * (SIZE - e)
    for it in range(2500):
        P = np.pad(s, 1, mode="edge")
        t = (P[2:, 1:-1] + P[:-2, 1:-1] + P[1:-1, 2:] + P[1:-1, :-2]) / 4
        t[bank] = 0
        t[:, -1] = SIZE - e
        for q in stones:
            t[q] = t[q].mean()
        s = t
    return s.astype(np.float32), stones, bank


def field(seed, wide, long_, n=1024):
    """random numbers between 0 and 1 (each equally often) with patches `wide` m across and `long_` m along the river"""
    k = np.fft.fftfreq(n, SIZE / n)
    kx, ky = np.meshgrid(k, k)
    q = np.hypot(kx * wide * 2, ky * long_ * 2)              # one patch and one gap = one wave
    F = np.exp(-.5 * (np.log(np.maximum(q, 1e-6)) / .45) ** 2)
    r = np.random.default_rng(seed)
    h = np.fft.ifft2(F * (r.standard_normal((n, n)) + 1j * r.standard_normal((n, n)))).real
    return h / h.std()


def follow(f, s, y):
    """values of f at (s across, y along), metres"""
    n = f.shape[0]
    a, b = s / SIZE * n % n, y / SIZE * n % n
    i, j = a.astype(int), b.astype(int)
    u, v = a - i, b - j
    g = lambda p, q: f[p % n, q % n]
    return (g(j, i) * (1 - u) + g(j, i + 1) * u) * (1 - v) + (g(j + 1, i) * (1 - u) + g(j + 1, i + 1) * u) * v


def rank(h):
    o = np.empty(h.size, np.float32)
    o[np.argsort(h, axis=None)] = np.linspace(0, 1, h.size)
    return o.reshape(h.shape)


def grow(a, n):
    i = np.clip((np.arange(n) + .5) * a.shape[0] / n - .5, 0, a.shape[0] - 1.001)
    k, f = i.astype(int), (i % 1).astype(np.float32)
    a = a[k] * (1 - f)[:, None] + a[k + 1] * f[:, None]
    return a[:, k] * (1 - f) + a[:, k + 1] * f


def split(dry):
    """like lines(), but for any outline: land that touches an edge of the block is bank, the rest are stones -> stones, bank on the low x side"""
    L = labels(dry)
    out = np.unique(np.concatenate([L[0], L[-1], L[:, 0], L[:, -1]]))
    return [L == q for q in np.unique(L) if q and q not in out and (L == q).sum() * (SIZE / dry.shape[0]) ** 2 > .03], np.isin(L, [q for q in np.unique(L[:, 0]) if q])


def river(Z, WL, n=1024, across=None):
    """-> dict of n x n fields: band 0 to 1, thin (smooth lines) 0 to 1, trail 0 to 1, vee (height in metres), mid 0 to 1, s"""
    dry = shrink(Z, 4).max((1, 3)) > WL + .01                # 300 x 300, 8 cm
    if across is None:
        s0, stones, bank = lines(dry)
    else:                                                    # from the current of the simulation
        s0, (stones, bank) = across, split(dry)
    m, c = dry.shape[0], SIZE / dry.shape[0]
    s = grow(s0, n)
    x, y = np.meshgrid((np.arange(n) + .5) * SIZE / n, (np.arange(n) + .5) * SIZE / n)
    bend = .45 * np.sin(2 * math.pi * y / 17 + .8) + .25 * np.sin(2 * math.pi * y / 9.5 + 2.1 + s * .25)
    sb = s + bend * np.clip(s / 3, 0, 1)
    band = .75 * follow(field(41, 1.9, 9.0), sb, y) + .45 * follow(field(42, .8, 6.0), sb, y) + .35 * follow(field(43, .8, 2.2), sb, y)
    band = rank(band)
    t = np.abs(follow(field(44, .42, 7.0), sb, y))           # smooth lines where this field passes zero
    thin = np.exp(-(t / .16) ** 2) * np.clip((rank(follow(field(45, 1.6, 4.0), sb, y)) - .35) * 4, 0, 1)
    # what stands in the current: single stones, and the points where the bank reaches out
    trail, vee = np.zeros((n, n), np.float32), np.zeros((n, n), np.float32)
    P = []
    for q in stones:
        j, i = np.where(q)
        P.append(((i.min()) * c, (i.max() + 1) * c, j.min() * c, j.mean() * c, True))
    edge = np.array([np.where(b)[0][-1] + 1 if b.any() else 0 for b in bank]) * c
    r = int(.9 / c)
    for j in range(m):
        a, b = edge[max(0, j - r):j + r + 1], max(0, j - r)
        if edge[j] == a.max() and j - b == int(np.argmax(a)) and edge[j] - max(np.median(edge[max(0, j - 2 * r):j + 1]), np.median(edge[j:j + 2 * r + 1])) > .18:
            P.append((edge[j] - .5, edge[j], (j - 3) * c, j * c, False))
    for x0, x1, y0, ym, both in P:
        w, back = x1 - x0, ym - y
        L = np.clip(1.1 + 1.3 * w, 1.2, 2.4)
        b = np.clip(y0 + .1 - y, 0, None)                    # metres behind the stone
        inside = np.where(y < y0 + .1, np.exp(-((x - (x0 + x1) / 2) / (w * .5 * np.clip(1 - .22 * b, .35, 1) + .06)) ** 4), 0)
        trail = np.maximum(trail, inside * np.exp(-(b / L) ** 2))
        for side, xe in ((1, x1), (-1, x0)):
            if side < 0 and not both:
                continue
            for k in range(4):                               # a few fine crests going outwards, each a little weaker
                u = (x - xe) * side - .30 * back + .17 * k
                on = np.where(back > .17 * k, np.clip((back - .17 * k) / .15, 0, 1) * np.exp(-back / (.75 * L)), 0)
                vee += .0032 * .72 ** k * on * np.exp(-(u / .035) ** 2)
    return dict(band=band, thin=thin.astype(np.float32), trail=trail.astype(np.float32), vee=vee, mid=np.clip(s / 5, 0, 1).astype(np.float32), s=s, dry=grow(dry.astype(np.float32), n) > .3, stops=P)


def leaves(F, count, full, seed=7, wide=.11, held=4):
    """places for floating leaves: [(x, y, turn)] in block metres (-12 to 12), turn: angle of the long side from +x;  full: n x n, True where something else floats or stands"""
    n = F["s"].shape[0]
    r, out, c = np.random.default_rng(seed), [], SIZE / n
    smax = F["s"].max()
    want = [(q * smax, wide) for q in (.17, .44, .74)]
    free = lambda i, j: 4 < i < n - 4 and 4 < j < n - 4 and not full[j - 4:j + 5, i - 4:i + 5].any()

    def add(i, j, loose):
        if not free(i, j) or any((i * c - 12 - a) ** 2 + (j * c - 12 - b) ** 2 < .012 for a, b, _ in out):
            return False
        gy, gx = F["s"][j + 3, i] - F["s"][j - 3, i], F["s"][j, i + 3] - F["s"][j, i - 3]
        out.append((i * c - 12 + r.uniform(-.5, .5) * c, j * c - 12, math.atan2(gx, -gy) + r.normal(0, loose)))
        return True

    caught = [p for p in F["stops"]]
    r.shuffle(caught)
    for x0, x1, y0, ym, both in caught[:held]:                  # a few held at the upstream side of stones
        for _ in range(40):
            if add(int((x1 + r.normal(-.05, .18)) / c), int((ym + abs(r.normal(.25, .15))) / c), .9) and r.random() < .55:
                break
    runs = [(r.uniform(0, 3) + 4.6 * k, r.uniform(1.8, 3.6)) for k in range(6)]
    tries = 0
    while len(out) < count and tries < 20000:
        tries += 1
        if r.random() < .12:                                 # a few on their own
            i, j = int(r.uniform(0, n)), int(r.uniform(0, n))
            if F["s"][j, i] > .5:
                add(i, j, .5)
            continue
        k = r.integers(0, 3)
        a, b = runs[r.integers(0, 6)]
        j = int(((a + 1.7 * k + r.random() * b) % 24) / c)
        t = want[k][0] + .25 * math.sin(j * c / 2.7 + k) + r.normal(0, want[k][1])
        w = np.where(F["s"][min(j, n - 1)] > t)[0]
        if len(w):
            add(int(w[0]), j, .38)
    return out[:count]
