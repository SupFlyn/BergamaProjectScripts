import numpy as np


def distance_transform_edt(a, reach=64):
    """distance in cells to the nearest False; exact up to `reach` cells, larger ones = reach (our scripts look at 1 m = 57 cells)"""
    g = np.where(a, np.float32(reach), 0).astype(np.float32)
    for j in range(1, len(g)):
        g[j] = np.minimum(g[j], g[j - 1] + 1)
    for j in range(len(g) - 2, -1, -1):
        g[j] = np.minimum(g[j], g[j + 1] + 1)
    g *= g
    o = g.copy()
    for d in range(1, reach + 1):
        o[:, d:] = np.minimum(o[:, d:], g[:, :-d] + d * d)
        o[:, :-d] = np.minimum(o[:, :-d], g[:, d:] + d * d)
    return np.minimum(np.sqrt(o), reach).astype(np.float64)
