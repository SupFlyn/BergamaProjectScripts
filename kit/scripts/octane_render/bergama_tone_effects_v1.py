# -*- coding: utf-8 -*-
"""Bergama: effects of the tone step for all renders: corner darkening from Octane's own pass, and colour grade.  v1, 29 Dec 2026.  Plain numpy, works on arrays (rows from the top).
corners(light, ao, strength)   light: linear picture h x w x 3 (or one light group), ao: pass "ambient occlusion" h x w, 1 = open, 0 = closed corner
grade(picture, ...)            picture: finished sRGB numbers 0..1; cool shadows, warm lights, a little more depth in the middle
sky(light, want, scene)        factor for the light group of the visible sky, so that it is as bright as wanted against the scene, however much sky is in the picture
Path tracing has corner darkening by nature; the pass only deepens it, so keep strength at .2 to .5."""
import numpy as np

Y = np.array([0.2126, 0.7152, 0.0722])


def corners(light, ao, strength=.35):
    a = np.clip(np.asarray(ao, float).reshape(light.shape[:2]), 0, 1)
    return light * (1 - strength * (1 - a) ** 1.5)[..., None]


def grade(p, cool=(-.012, .0, .018), warm=(.016, .004, -.014), depth=.05, sat=1.03):
    """cool / warm: added to shadows / lights; depth: S curve round the middle; sat: 1 = untouched"""
    y = (p @ Y)[..., None]
    p = p + np.array(cool) * (1 - y) ** 2 * np.minimum(y / .08, 1) + np.array(warm) * y ** 2 * np.minimum((1 - y) / .08, 1)      # black stays black, white stays white
    p = p + depth * np.sin(2 * np.pi * np.clip(p, 0, 1)) / -2 / np.pi * 2
    y = (p @ Y)[..., None]
    return np.clip(y + (p - y) * sat, 0, 1)


def rim(s, seen, r=8):
    """no light line between trees and sky: the light groups are cleaned of noise one by one, and light of the leaves spills over pixels that already hold the full sky.  Pixels that are mostly sky (group `seen`) become no brighter than the clear sky within r pixels"""
    def mean(a):
        for ax in (0, 1):
            q = np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in range(a.ndim)], mode="edge").cumsum(ax)
            n = a.shape[ax]
            a = (np.take(q, np.arange(2 * r + 1, n + 2 * r + 1), ax) - np.take(q, np.arange(n), ax)) / (2 * r + 1)
        return a
    l = seen @ Y
    sky_ = l > .04 * np.percentile(l, 99.5)
    if not .002 < sky_.mean() < .98:
        return s, 0
    clear = sky_
    for _ in range(4):                                       # four pixels away from everything that is not sky
        q = np.pad(clear, 1, mode="edge"); clear = clear & q[:-2, 1:-1] & q[2:, 1:-1] & q[1:-1, :-2] & q[1:-1, 2:]
    w = mean(clear * 1.0)
    near = mean(s * clear[..., None]) / np.maximum(w, 1e-6)[..., None]
    most = sky_ & ~clear & (w > .01) & (l > .5 * mean(l * clear) / np.maximum(w, 1e-6))
    over = most & (s @ Y > near @ Y)
    return np.where(over[..., None], near, s), float(over.mean())


def sky(light, want, scene, cover=None):
    """light: the group "seen" alone; cover: True where the sky itself is visible; -> factor"""
    l = light @ Y
    cover = l > .04 * l.max() if cover is None else cover
    return want * scene / max(float(np.median(l[cover])), 1e-9) if cover.any() else 1.0
