# -*- coding: utf-8 -*-
"""Bergama meadow kit v1: grasses, herbs, flowers, reeds and shrubs as real small leaves (no pictures with holes), for the planted river banks.
Called by bergama_edge_scene_v1.py; writes cached/edge_blocks/meadow_kit.glb. Forms, heights and colours are drawing choices after Aras's reference board (KIYI TIPOLOJILERI, no. 2, 8, 9)."""
import json
import math
import random
import struct

import numpy as np

GREENS = ("5E6B34", "74823F", "8D994C", "A6A95E")            # dark to light olive: shares below
DRY = "C6B47C"
LEAFY = ("627539", "7B8F48", "97A85B")
SHRUB = ("56652F", "76853F", "98A455")
MOUND = ("48532A", "69773A", "8F9A4C", "B9BC6C")           # hollow, side, top, young tips
REED = ("7F884E", "A09C60", "BFAE78")
FLOWER = {"white": "FFFFFF", "yellow": "E0BE55", "blue": "A79FD0"}


class Kit:
    """one plant model: leaves sorted by colour"""

    def __init__(self, name, seed):
        self.name, self.r, self.p = name, random.Random(seed), {}

    def add(self, hx, V, N, T):
        q, V, N, T = self.p.setdefault(hx, [[], [], [], 0]), np.asarray(V, float), np.asarray(N, float), np.array(T, int)
        low = (np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]) * N[T].mean(1)).sum(1) < 0      # front side = the side its shading points to, or leaves turn black from above
        T[low] = T[low][:, ::-1]
        q[0].append(V); q[1].append(N); q[2].append(T + q[3])
        q[3] += len(V)

    def blade(self, at, az, length, width, lean, bend, hx, up=0.6, steps=3):
        """one leaf: starts at `at`, leans by `lean` (0 = upright) and bends over by `bend` radians; its shading points partly up, as in a dense sward"""
        d = np.array((math.cos(az), math.sin(az), 0.0)); s = np.array((-d[1], d[0], 0.0))
        p, V, N, T = np.array(at, float), [], [], []
        for i in range(steps + 1):
            a = lean + bend * i / steps
            t = d * math.sin(a) + np.array((0, 0, math.cos(a)))
            n = np.cross(s, t); n = n if n[2] >= 0 else -n
            n = (1 - up) * n + up * np.array((0, 0, 1.0)); n /= np.linalg.norm(n)
            w = width * (0.75 + 0.5 * i / steps if i < steps / 2 else 1.15 * (1 - i / steps) ** 0.7) / 2
            if i == steps:
                V.append(p); N.append(n)
            else:
                V += [p - s * w, p + s * w]; N += [n, n]
                p = p + t * length / steps
        for i in range(steps - 1):
            T += [(2 * i, 2 * i + 1, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 2)]
        T.append((2 * steps - 2, 2 * steps - 1, 2 * steps))
        self.add(hx, V, N, T)

    def disc(self, at, r, hx):
        """a small open flower: five petals round the middle, tilted a little"""
        q, n = self.r, np.array((self.r.uniform(-.4, .4), self.r.uniform(-.4, .4), 1.0)); n /= np.linalg.norm(n)
        u = np.cross(n, (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(n, u); o = q.uniform(0, 6.3)
        V = [np.array(at)] + [np.array(at) + r * (1 if i % 2 else 0.55) * (math.cos(o + i * math.pi / 5) * u + math.sin(o + i * math.pi / 5) * v) + n * r * 0.25 for i in range(10)]
        self.add(hx, V, [n] * 11, [(0, 1 + i, 1 + (i + 1) % 10) for i in range(10)])


def tuft(name, seed, n, h, spread, lean, width, dry):
    """grass: n blades of h[0]..h[1] metres, darker low blades and lighter tall ones"""
    k = Kit(name, seed); r = k.r
    for _ in range(n):
        a, d, f = r.uniform(0, 6.283), spread * math.sqrt(r.random()), r.random()
        l = h[0] + (h[1] - h[0]) * f
        hx = DRY if r.random() < dry else GREENS[min(3, int(4 * (0.65 * f + 0.35 * r.random())))]
        k.blade((d * math.cos(a), d * math.sin(a), -0.02), a + r.gauss(0, 0.9), l, width * r.uniform(0.7, 1.3), abs(r.gauss(0, lean)), r.uniform(0.3, 1.5), hx)
    return k


def herb(name, seed, stems, h, bloom=None, heads=0, size=0.018):
    """leafy meadow plant: stems with broad leaves, some with open flowers at the top"""
    k = Kit(name, seed); r = k.r
    for i in range(stems):
        a, d, l = r.uniform(0, 6.283), 0.10 * math.sqrt(r.random()), r.uniform(*h)
        le, b = abs(r.gauss(0, 0.3)), np.array((d * math.cos(a), d * math.sin(a), 0.0))
        t = np.array((math.sin(le) * math.cos(a), math.sin(le) * math.sin(a), math.cos(le)))
        k.blade(b, a, l, 0.006, le, 0.0, LEAFY[0], steps=2)
        for j in range(int(5 + l * 22)):
            f = 0.15 + 0.85 * r.random()
            k.blade(b + t * l * f, r.uniform(0, 6.283), r.uniform(0.045, 0.095) * (1.25 - 0.6 * f), r.uniform(0.018, 0.032), r.uniform(0.7, 1.5), r.uniform(0.2, 0.7), LEAFY[min(2, int(3 * (0.6 * f + 0.4 * r.random())))], 0.45, 2)
        for j in range(heads):
            k.disc(b + t * l * 1.02 + np.array((r.gauss(0, 0.035), r.gauss(0, 0.035), r.uniform(-0.03, 0.05))), size * r.uniform(0.75, 1.25), FLOWER[bloom])
    return k


def spikes(name, seed, stems, h):
    """purple loosestrife: upright stems with narrow leaves, a dense flower spike on the upper third"""
    k = Kit(name, seed); r = k.r
    for i in range(stems):
        a, d, l = r.uniform(0, 6.283), 0.13 * math.sqrt(r.random()), r.uniform(*h)
        le, b = abs(r.gauss(0, 0.10)), np.array((d * math.cos(a), d * math.sin(a), 0.0))
        t = np.array((math.sin(le) * math.cos(a), math.sin(le) * math.sin(a), math.cos(le)))
        k.blade(b, a, l, 0.008, le, 0.0, LEAFY[0], steps=2)
        for j in range(int(l * 34)):
            f = 0.06 + 0.62 * r.random()
            k.blade(b + t * l * f, r.uniform(0, 6.283), r.uniform(0.05, 0.09), r.uniform(0.010, 0.016), r.uniform(0.8, 1.3), r.uniform(0.1, 0.5), LEAFY[min(2, int(3 * (0.6 * f + 0.4 * r.random())))], 0.45, 2)
        for j in range(int(l * 75)):
            f = 0.66 + 0.36 * r.random()
            k.blade(b + t * l * f, r.uniform(0, 6.283), r.uniform(0.014, 0.026) * (1.5 - 1.0 * (f - 0.66) / 0.36), r.uniform(0.010, 0.015), r.uniform(0.8, 1.5), 0.2, ("8E4A86", "A35F9C", "B77DB0")[r.randrange(3)], 0.4, 2)
    return k


def reed(name, seed, culms, h):
    """common reed in winter: culms with long hanging leaves, soft plumes on top"""
    k = Kit(name, seed); r = k.r
    for _ in range(culms):
        a, d, l = r.uniform(0, 6.283), 0.20 * math.sqrt(r.random()), r.uniform(*h)
        le, b = abs(r.gauss(0, 0.09)), np.array((d * math.cos(a), d * math.sin(a), -0.05))
        t = np.array((math.sin(le) * math.cos(a), math.sin(le) * math.sin(a), math.cos(le)))
        k.blade(b, a, l, 0.012, le, 0.05, REED[1], 0.2, 2)
        for j in range(9):
            f = 0.18 + 0.76 * (j + r.random()) / 9
            k.blade(b + t * l * f, a + math.pi * j + r.gauss(0, 0.6), r.uniform(0.28, 0.48), r.uniform(0.016, 0.026), r.uniform(0.35, 0.8), r.uniform(0.7, 1.5), REED[min(2, int(3 * (0.25 + 0.5 * f) * r.uniform(0.6, 1.3)))], 0.4)
        if r.random() < 0.6:
            for j in range(16):
                k.blade(b + t * l * r.uniform(0.95, 1.10), a + r.gauss(0, 0.9), r.uniform(0.10, 0.20), 0.013, r.uniform(0.1, 0.5), r.uniform(0.4, 1.1), "CFC0A0", 0.3, 2)
    return k


def shrub(name, seed, leaves, lobes):
    """rounded shrub 1 m high: twigs carry small leaves in several loose heads, light on the outside, dark inside"""
    k = Kit(name, seed); r = k.r
    C = [(np.array((0, 0, 0.42)), 0.40)] + [(np.array((0.36 * math.cos(q), 0.36 * math.sin(q), r.uniform(0.26, 0.62))), r.uniform(0.20, 0.32)) for q in np.linspace(0, 6.283, lobes, endpoint=False) + r.random()]
    for c, _ in C:
        for _ in range(3):
            e = c + np.array([r.gauss(0, 0.10) for _ in range(3)]); L = np.linalg.norm(e); a = math.atan2(e[1], e[0])
            k.blade((0, 0, -0.03), a, L, 0.014, math.acos(max(-1, min(1, e[2] / L))), 0.0, "6B5B45", 0.1, 2)
    for _ in range(leaves):
        c, R = r.choice(C)
        n = np.array([r.gauss(0, 1) for _ in range(3)]); n /= np.linalg.norm(n)
        f = 1 - 0.45 * r.random() ** 2.2
        p = c + n * R * f * (1 + 0.16 * math.sin(9 * n[0] + 4 * n[1]) + 0.10 * r.gauss(0, 1))
        if p[2] < 0.03:
            continue
        hx = SHRUB[min(2, max(0, int(3 * (1.25 * (f - 0.55) + 0.25 * n[2] + 0.35 * r.random()))))]
        k.blade(p, math.atan2(n[1], n[0]) + r.gauss(0, 0.8), r.uniform(0.045, 0.085), r.uniform(0.016, 0.026), math.acos(n[2]) * 0.8 + r.gauss(0, 0.35), r.uniform(0.0, 0.6), hx, 0.35, 2)
    return k


def mound(name, seed, leaves, heads):
    """low leafy bush of a natural bank, 1 m high and about 2 m wide: several uneven heads, dark hollows between, light young tips, small white flowers"""
    k = Kit(name, seed); r = k.r
    C = [(np.array((0, 0, 0.28)), 0.55)] + [(np.array((d * math.cos(q), d * math.sin(q), r.uniform(0.10, 0.34))), r.uniform(0.28, 0.46)) for q in np.linspace(0, 6.283, 7, endpoint=False) + r.random() for d in (r.uniform(0.40, 0.78),)]
    V = np.array([p for _, p in sorted((r.random(), i) for i in range(len(C)))])
    for i in range(leaves):
        c, R = C[V[i % len(C)]]
        n = np.array([r.gauss(0, 1), r.gauss(0, 1), abs(r.gauss(0, 1)) * 1.1 - 0.15]); n /= np.linalg.norm(n)
        f = 1 - 0.5 * r.random() ** 2.0
        p = c + n * R * f * (1 + 0.20 * math.sin(7 * n[0] + 5 * n[1] + i % len(C)) + 0.13 * r.gauss(0, 1))
        if p[2] < 0.0:
            continue
        hx = MOUND[min(3, max(0, int(4 * (1.1 * (f - 0.62) + 0.45 * max(0, n[2]) + 0.30 * r.random()))))]
        k.blade(p, math.atan2(n[1], n[0]) + r.gauss(0, 0.9), r.uniform(0.10, 0.19), r.uniform(0.045, 0.075), math.acos(n[2]) * 0.8 + r.gauss(0, 0.4), r.uniform(0.1, 0.8), hx, 0.30, 2)
        if heads and f > 0.93 and n[2] > 0.1 and r.random() < heads:
            k.disc(p + n * 0.09, r.uniform(0.040, 0.065), FLOWER["white"])
    return k


def models():
    K = [tuft("short_%d" % i, 10 + i, 60, (0.07, 0.20), 0.13, 0.35, 0.007, 0.04) for i in range(4)]
    K += [tuft("mid_%d" % i, 20 + i, 70, (0.16, 0.46), 0.13, 0.40, 0.009, 0.06) for i in range(6)]
    K += [tuft("tall_%d" % i, 30 + i, 70, (0.30, 0.95), 0.12, 0.30, 0.010, 0.22) for i in range(4)]
    K += [tuft("dry_%d" % i, 25 + i, 60, (0.20, 0.58), 0.13, 0.45, 0.009, 0.55) for i in range(4)]
    K += [herb("herb_%d" % i, 40 + i, 9, (0.14, 0.36)) for i in range(5)]
    for j, (q, s) in enumerate((("white", 0.027), ("yellow", 0.023), ("blue", 0.020))):
        K += [herb("%s_%d" % (q, i), 50 + 10 * j + i, 7, (0.24, 0.50), q, 3 if q != "blue" else 6, s) for i in range(3)]
    K += [spikes("purple_%d" % i, 60 + 7 * i, 9, (0.65, 1.0)) for i in range(3)]
    K += [reed("reed_%d" % i, 80 + i, 9, (1.2, 2.0)) for i in range(4)]
    K += [mound("mound_%d" % i, 70 + i, 3400, 0) for i in range(5)]
    return K + [shrub("shrub_%d" % i, 90 + i, 5200, 5 + i % 3) for i in range(4)]


def make(path):
    """write the glb: one mesh per model, one material slot per colour (leaf__RRGGBB) -> {model: height in m}"""
    J = {"asset": {"version": "2.0", "generator": "bergama_meadow_kit_v1"}, "scene": 0, "scenes": [{"nodes": []}], "nodes": [], "meshes": [], "materials": [], "accessors": [], "bufferViews": [], "buffers": []}
    B, mats, H = bytearray(), {}, {}

    def acc(a, comp, typ, target):
        while len(B) % 4:
            B.append(0)
        J["bufferViews"].append({"buffer": 0, "byteOffset": len(B), "byteLength": a.nbytes, "target": target})
        q = {"bufferView": len(J["bufferViews"]) - 1, "componentType": comp, "count": len(a) if typ != "SCALAR" else a.size, "type": typ}
        if typ == "VEC3" and target == 34962:
            q.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        J["accessors"].append(q)
        B.extend(a.tobytes())
        return len(J["accessors"]) - 1
    yup = lambda a: np.stack((a[:, 0], a[:, 2], -a[:, 1]), 1).astype("<f4")
    for k in models():
        P = []
        for hx, (V, N, T, _) in sorted(k.p.items()):
            if hx not in mats:
                mats[hx] = len(J["materials"])
                c = [(int(hx[i:i + 2], 16) / 255.0) for i in (0, 2, 4)]
                J["materials"].append({"name": "leaf__" + hx, "doubleSided": True, "pbrMetallicRoughness": {"baseColorFactor": [q / 12.92 if q <= 0.04045 else ((q + 0.055) / 1.055) ** 2.4 for q in c] + [1.0], "metallicFactor": 0.0, "roughnessFactor": 0.7}})
            V, N, T = np.concatenate(V), np.concatenate(N), np.concatenate(T)
            H[k.name] = max(H.get(k.name, 0), float(V[:, 2].max()))
            P.append({"attributes": {"POSITION": acc(yup(V), 5126, "VEC3", 34962), "NORMAL": acc(yup(N), 5126, "VEC3", 34962)}, "indices": acc(T.astype("<u4").reshape(-1), 5125, "SCALAR", 34963), "material": mats[hx]})
        J["meshes"].append({"name": k.name, "primitives": P})
        J["nodes"].append({"name": k.name, "mesh": len(J["meshes"]) - 1})
        J["scenes"][0]["nodes"].append(len(J["nodes"]) - 1)
    while len(B) % 4:
        B.append(0)
    J["buffers"] = [{"byteLength": len(B)}]
    j = json.dumps(J).encode()
    j += b" " * (-len(j) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(j) + len(B)) + struct.pack("<II", len(j), 0x4E4F534A) + j + struct.pack("<II", len(B), 0x004E4942) + B)
    return H


if __name__ == "__main__":
    import sys
    print(make(sys.argv[1]))
