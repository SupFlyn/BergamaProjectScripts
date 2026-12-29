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


def sky(light, want, scene, cover=None):
    """light: the group "seen" alone; cover: True where the sky itself is visible; -> factor"""
    l = light @ Y
    cover = l > .04 * l.max() if cover is None else cover
    return want * scene / max(float(np.median(l[cover])), 1e-9) if cover.any() else 1.0
