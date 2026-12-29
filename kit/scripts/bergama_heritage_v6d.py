# -*- coding: utf-8 -*-
"""Bergama heritage buildings with their real facades, v6d (25 Dec 2026: new UCK = arched body under the Uc Kemer bridge; dark back of the tunnel mouths 0.6 m behind the face, in front of the earth). Archicad + Tapir, runs on the open site file.

Aras 22 Dec 2026: "update the heritage buildings facades"; "Use street photos and etc to understand how the facades are";
"update the site model accordingly".

Each building = ONE library object (walls with true thickness, arched openings cut through, grilles, cornices, tiled
domes), made from numbers in survey metres and placed at its surveyed place. Tags at every number block:
  PHOTO  read off the site photos of 1 Oct 2026 (camera poses solved on the surveyed corners; relative +-0.2 m)
  SURVEY site survey DXF    PUB published (heritage spec 8 Dec, H files)    ASSUMED no source: listed in the log

Run:  python bergama_heritage_v6d.py PORT --expect PROJECTNAME [--only ULU,K4,HHH,K3,TUN,UCK,TAB,KIZ] [--dry] [--keep-old]
  --expect   part of the open project's name; stops if another file answers on that port
  --dry      only lists what would be deleted and placed
Old elements deleted: those named in heritage_old.json (GUIDs per building, written from the audit), nothing else.
Not saved: check it first, then save in Archicad.
"""
import bisect, json, math, os, random, struct, sys, urllib.request, zlib

VERSION = "v6d"
OFF = (30300.0, 31800.0)                                 # survey = model + OFF in the site plns (checked on the Ulu Cami corner, 23 Dec)
HERE = os.path.join(("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama")), *(("Archicad", "06_heritage") if os.path.isdir(os.path.join(("D:\\Bergama" if os.path.isdir("D:\\Bergama\\scripts") else os.path.join(os.path.expanduser("~"), "Downloads", "Bergama")), "Archicad", "06_heritage", "heritage")) else ("output",)), "heritage")
SURF = {                                                # surface: colour (site photos, lifted from the overcast exposure)
    "stone": ("Heritage andesite", "8F857B"), "stone_d": ("Heritage andesite dark", "6F6762"),
    "trim": ("Heritage dressed stone", "A89D90"), "yellow": ("Heritage yellow stone", "C4A77F"),
    "brick": ("Heritage brick", "96705A"), "tile": ("Heritage roof tile", "A8593F"),
    "plaster": ("Heritage plaster grille", "D2CFC6"), "glass": ("Heritage dark opening", "2B2D30"),
    "sand": ("Heritage minaret stone", "C2A57C"), "metal": ("Heritage metal", "4A5552"),
    "dome": ("Heritage dome lead", "C9CBC8"), "timber": ("Heritage timber", "7A6654"), "drum": ("Heritage tower ashlar", "8F857B"), "wedge": ("Heritage wedge stone", "857B72"), "bridge": ("Heritage bridge stone", "8C7F77"), "render": ("Heritage render", "D8D0C2")}
ASSUMED = {}
BANK = [4.5, 27.5]                                           # river bank opened in front of the small bridge arch: m out from the west face, north limit in m along the bridge; "bank" under K4 in heritage_old.json replaces it
# picture per surface: (kind, course height, stone length, joint tone); drawn by _picture in the surface's own colour. Sizes: ASSUMED from the photos
PICT = {"stone": ("wall", 0.36, 0.75), "stone_d": ("wall", 0.34, 0.60), "trim": ("wall", 0.45, 1.10), "yellow": ("wall", 0.30, 0.60), "brick": ("wall", 0.075, 0.30),
        "sand": ("wall", 0.34, 0.62), "bridge": ("wall", 0.38, 0.80), "drum": ("wall", 0.36, 0.75), "timber": ("grain", 0, 0), "wedge": ("grain", 0, 0), "tile": ("grain", 0, 0), "render": ("grain", 0, 0)}


# ---------------------------------------------------------------- geometry -> GDL text
def arch(cx, w, zb, zt, kind="round", n=12):
    """opening outline, counter-clockwise from bottom left; zt = crown"""
    r = w / 2.0
    if kind == "rect":
        return [(cx - r, zb), (cx + r, zb), (cx + r, zt), (cx - r, zt)]
    out = [(cx - r, zb), (cx + r, zb)]
    if kind == "round":
        rise = r
    elif kind == "flat":
        rise = 0.18 * w
    else:
        rise = 1.15 * r                                  # pointed: two arcs
    zs = zt - rise
    if kind in ("round", "flat"):
        R = (r * r + rise * rise) / (2 * rise)
        a0 = math.asin(min(1.0, r / R))
        for i in range(n + 1):
            a = a0 - 2 * a0 * i / n
            out.append((cx + R * math.sin(a), zs + rise - R + R * math.cos(a)))
    else:
        R = (r * r + rise * rise) / (2 * r)              # arc centres on the springing line
        a1 = math.asin(min(1.0, rise / R))
        h = n // 2
        for i in range(h + 1):
            a = a1 * i / h
            out.append((cx + r - R + R * math.cos(a), zs + R * math.sin(a)))
        for i in range(h - 1, -1, -1):
            a = a1 * i / h
            out.append((cx - r + R - R * math.cos(a), zs + R * math.sin(a)))
    cl = []
    for p in out:
        if not cl or math.hypot(p[0] - cl[-1][0], p[1] - cl[-1][1]) > 0.002:
            cl.append(p)
    return cl


def grow(o, d, floor=True):
    """outline o offset outward by d (convex openings); bottom edge kept when floor"""
    cx = sum(p[0] for p in o) / len(o)
    cz = sum(p[1] for p in o) / len(o)
    w = max(p[0] for p in o) - min(p[0] for p in o)
    h = max(p[1] for p in o) - min(p[1] for p in o)
    b = min(p[1] for p in o)
    fx, fz = (w + 2 * d) / w, (h + (1 if floor else 2) * d) / h
    if floor:
        return [(cx + (p[0] - cx) * fx, b + (p[1] - b) * fz) for p in o]
    return [(cx + (p[0] - cx) * fx, cz + (p[1] - cz) * fz) for p in o]


class G(object):
    """GDL 3D text of one building in its own frame (x, y in survey metres minus origin; z above its floor)"""
    def __init__(self, ox, oy):
        self.o, self.s, self.m, self.n = (ox, oy), [], None, 0
        self.soft = False                                # True: no edge lines on the faces
        self.round = False                               # True: no upright lines on round walls (turns under 20 degrees)
        self.cut = None                                  # solid that takes the ground away (hidden layer)

    def mat(self, k):
        if k != self.m:
            self.s.append('MATERIAL "%s"' % SURF[k][0])
            self.m = k

    def _prism(self, h, out, holes, ends=False):
        rows = []
        lo, hi = min(p[0] for p in out), max(p[0] for p in out)
        for c in [out] + list(holes):
            k = len(c)
            for i, p in enumerate(c):
                q = c[(i + 1) % k]
                end = ends and c is out and abs(p[0] - q[0]) < 1e-6 and (abs(p[0] - lo) < 1e-6 or abs(p[0] - hi) < 1e-6)
                s = 8 if self.soft else 14 if end else 15
                if self.round and not self.soft:
                    o = c[i - 1]
                    a, b = math.atan2(p[1] - o[1], p[0] - o[0]), math.atan2(q[1] - p[1], q[0] - p[0])
                    if abs((a - b + math.pi) % (2 * math.pi) - math.pi) < 0.35:
                        s -= 2
                rows.append("%.3f, %.3f, %d" % (p[0], p[1], s))
            rows.append("%.3f, %.3f, -1" % c[0])
        if not holes:
            rows.pop()
        self.s.append("PRISM_ %d, %.3f,\n%s" % (len(rows), h, ",\n".join(rows)))
        self.n += 1

    def face(self, p, q, t, out, holes=(), mat="stone", proud=0.0):
        """upright piece: outline (a along p->q, z); its outer face stands `proud` outside the line, t thick inward (left)"""
        self.mat(mat)
        a = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
        self.s += ["ADD %.3f, %.3f, 0" % (p[0] - self.o[0], p[1] - self.o[1]), "ROTZ %.4f" % a,
                   "ADDY %.3f" % (t - proud), "ROTX 90"]
        self._prism(t, out, holes, t >= 0.5)
        self.s.append("DEL 4")

    def flat(self, poly, z, h, mat="stone", holes=()):
        """horizontal slab, survey polygon"""
        self.mat(mat)
        self.s.append("ADDZ %.3f" % z)
        f = lambda c: [(x - self.o[0], y - self.o[1]) for x, y in c]
        self._prism(h, f(poly), [f(c) for c in holes])
        self.s.append("DEL 1")

    def rev(self, c, prof, mat, seg=32, rot=0.0):
        """body of revolution: profile [(r, z)] bottom to top as stacked cones"""
        self.mat(mat)
        self.s += ["RESOL %d" % seg, "ADD %.3f, %.3f, 0" % (c[0] - self.o[0], c[1] - self.o[1]), "ROTZ %.3f" % rot]
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            if z1 - z0 < 0.002:
                continue
            self.s += ["ADDZ %.3f" % z0, "CONE %.3f, %.3f, %.3f, 90, 90" % (z1 - z0, max(r0, 0.005), max(r1, 0.005)), "DEL 1"]
            self.n += 1
        self.s += ["DEL 2", "RESOL 24"]

    def loft(self, a, za, b, zb, mat):
        """skirt between two outlines with the same number of points (survey), as flat or folded faces"""
        self.mat(mat)
        n = len(a)
        for i in range(n):
            j = (i + 1) % n
            A, B, C, D = a[i], a[j], b[j], b[i]
            for tri, vis in ((((A, za), (B, za), (C, zb)), (0, 1, 0)), (((A, za), (C, zb), (D, zb)), (0, 0, 1))):
                pts = [(q[0] - self.o[0], q[1] - self.o[1], z) for q, z in tri]
                if max(math.dist(pts[0], pts[1]), 0) < 1e-3 or math.dist(pts[1], pts[2]) < 1e-3 or math.dist(pts[0], pts[2]) < 1e-3:
                    continue
                if self.soft:                            # only the ridges between the faces are drawn, none with "all"
                    self.s.append("PLANE_ 3, " + ", ".join("%.3f, %.3f, %.3f, %d" % (p + (v,)) for p, v in zip(pts, (0, 0, 0) if self.soft == "all" else vis)))
                else:
                    self.s.append("PLANE 3, " + ", ".join("%.3f, %.3f, %.3f" % p for p in pts))
                self.n += 1

    # ---- parts seen on the photos
    def window(self, p, q, t, o, frame="trim", grille=True, voussoir=None, depth=0.30):
        """what stands in an opening already cut: dark glass, plaster grille of round holes in a light rim (photos
        IMG_5803, 5808, 5812), flat stone surround or a ring of voussoirs"""
        self.face(p, q, 0.04, grow(o, 0.02, False), mat="glass", proud=-(depth + 0.10))
        if grille:
            x0, x1 = min(a for a, _ in o), max(a for a, _ in o)
            z0, z1 = min(b for _, b in o), max(b for _, b in o)
            pit = max(0.15, (x1 - x0 - 0.16) / 8.0)
            r = pit * 0.40
            inn = grow(o, -0.10, False)
            hs, row, z = [], 0, z0 + 0.10 + r
            while z < z1 - 0.10 - r:
                x = (x0 + x1) / 2 - pit * 6 + (pit / 2 if row % 2 else 0)
                while x < x1:
                    ring = [(x + r * math.cos(math.radians(30 + 60 * i)), z + r * math.sin(math.radians(30 + 60 * i))) for i in range(6)]
                    if all(_in(c, inn) for c in ring):
                        hs.append(ring)
                    x += pit
                row += 1
                z += pit * 0.87
            self.face(p, q, 0.06, o, hs, "plaster", -depth)
        else:                                            # iron bars
            x0, x1 = min(a for a, _ in o), max(a for a, _ in o)
            z0, z1 = min(b for _, b in o), max(b for _, b in o)
            for i in range(1, 5):
                x = x0 + (x1 - x0) * i / 5.0
                self.face(p, q, 0.025, [(x - 0.012, z0), (x + 0.012, z0), (x + 0.012, z1 - 0.02), (x - 0.012, z1 - 0.02)], mat="metal", proud=-0.12)
            for i in range(1, 6):
                z = z0 + (z1 - z0) * i / 6.0
                self.face(p, q, 0.025, [(x0, z - 0.012), (x1, z - 0.012), (x1, z + 0.012), (x0, z + 0.012)], mat="metal", proud=-0.12)
        if voussoir:
            self.ring(p, q, o, voussoir, frame)
        elif frame:
            self.face(p, q, 0.12, grow(o, 0.16, False), [o], frame, 0.02)

    def ring(self, p, q, o, w, mat, proud=0.025):
        """wedge stones round the arch part of the outline o"""
        mat = "wedge" if mat in ("stone_d", "trim") else mat
        top = max(z for _, z in o)
        cx = sum(a for a, _ in o) / len(o)
        ap = [c for c in o if c[1] > min(z for _, z in o) + 0.01]
        hw = max(a for a, _ in o) - cx
        zs = min(z for a, z in ap)
        n = max(9, int(2.6 * hw / 0.28) | 1)
        L = [0.0]
        for c, d in zip(ap, ap[1:]):
            L.append(L[-1] + math.dist(c, d))

        def at(s):
            for i in range(len(L) - 1):
                if s <= L[i + 1] + 1e-9:
                    f = (s - L[i]) / max(1e-9, L[i + 1] - L[i])
                    return (ap[i][0] + f * (ap[i + 1][0] - ap[i][0]), ap[i][1] + f * (ap[i + 1][1] - ap[i][1]))
            return ap[-1]
        cc = (cx, zs)
        for i in range(n):
            a, b = at(L[-1] * (i + 0.04) / n), at(L[-1] * (i + 0.96) / n)

            def outp(c):
                d = max(1e-6, math.dist(c, cc))
                return (cc[0] + (c[0] - cc[0]) * (d + w) / d, cc[1] + (c[1] - cc[1]) * (d + w) / d)
            self.face(p, q, 0.10, [b, a, outp(a), outp(b)][::-1], mat=mat, proud=proud)

    def cornice(self, p, q, pts, steps, mat="trim"):
        """moulded band under a sloping or level edge: pts = its top line (a, z); steps = [(drop to top, height, projection)]"""
        for d, h, pr in steps:
            up = [(a, z - d) for a, z in pts]
            self.face(p, q, pr + 0.05, [(a, z - h) for a, z in up] + up[::-1], mat=mat, proud=pr)

    def teeth(self, ring, z, mat="brick", pitch=0.24, dep=0.12, h=0.09):
        """kirpi (saw-tooth brick) course round a closed counter-clockwise outline"""
        out = []
        for i in range(len(ring)):
            a, b = ring[i], ring[(i + 1) % len(ring)]
            L = math.dist(a, b)
            k = max(1, int(L / pitch))
            u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
            for j in range(k):
                s = L * j / k
                out.append((a[0] + u[0] * s, a[1] + u[1] * s))
                s += L / k / 2
                out.append((a[0] + u[0] * s + u[1] * dep, a[1] + u[1] * s - u[0] * dep))
        self.flat(out, z, h, mat)

    def tiles(self, a, b, zf, zt, over, mat="tile", pitch=0.42, t=0.10):
        """tiled roof plane from eaves a (2 survey points) to its upper edge b: ribs along the fall"""
        self.mat(mat)
        ex = ((a[1][0] - a[0][0]), (a[1][1] - a[0][1]))
        L = math.hypot(*ex)
        ex = (ex[0] / L, ex[1] / L)
        d = (b[0][0] - a[0][0], b[0][1] - a[0][1])
        run = abs(-ex[1] * d[0] + ex[0] * d[1])
        sl = math.hypot(run, zt - zf)
        ang = math.degrees(math.atan2(zt - zf, run))
        n = int(L / pitch)
        pts = [(0, 0), (L, 0)]
        for i in range(n, 0, -1):
            x = L * (i - 0.5) / n
            w = L / n * 0.27
            pts += [(x + w, t), (x + w * 0.6, t + 0.07), (x - w * 0.6, t + 0.07), (x - w, t)]
        k = over / max(run, 1e-6)
        self.s += ["ADD %.3f, %.3f, %.3f" % (a[0][0] - self.o[0], a[0][1] - self.o[1], zf), "ROTZ %.4f" % math.degrees(math.atan2(ex[1], ex[0])),
                   "ROTX %.4f" % ang, "ADDY %.3f" % (sl), "ROTX 90"]
        self._prism(sl * (1 + k), pts, [])
        self.s.append("DEL 5")

    def dome(self, c, r, z0, z1, mat="tile", rows=9, seg=32, finial=True):
        """tiled dome: stepped rows, cap of radius r from z0 to z1 (photos: overlapping tile rows)"""
        h = z1 - z0
        R = (r * r + h * h) / (2 * h)
        a0 = math.asin(min(1.0, r / R)) if h <= r else math.pi - math.asin(min(1.0, r / R))
        pr = []
        for i in range(rows + 1):
            a = a0 * (1 - i / float(rows))
            pr.append((R * math.sin(a), z1 - R + R * math.cos(a)))
        self.mat(mat)
        for (r0, a), (r1, b) in zip(pr, pr[1:]):
            self.rev(c, [(r0 + 0.035, a - 0.03), (r1 + 0.035, b)], mat, seg)
        if finial:
            self.rev(c, [(0.16, z1 - 0.05), (0.10, z1 + 0.15), (0.24, z1 + 0.35), (0.20, z1 + 0.52), (0.05, z1 + 0.62), (0.03, z1 + 0.95)], "trim", 12)

    def text(self):
        return "TOLER 0.005\n" + "\n".join(self.s) + "\n"


def _in(p, poly):
    c = False
    for i in range(len(poly)):
        a, b = poly[i], poly[i - 1]
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]:
            c = not c
    return c


def off(p, q, d):
    """line p->q shifted d to the right (outside of a counter-clockwise ring)"""
    L = math.dist(p, q)
    n = ((q[1] - p[1]) / L * d, -(q[0] - p[0]) / L * d)
    return (p[0] + n[0], p[1] + n[1]), (q[0] + n[0], q[1] + n[1])


def along(p, q, a, b=0.0):
    L = math.dist(p, q)
    u = ((q[0] - p[0]) / L, (q[1] - p[1]) / L)
    return (p[0] + u[0] * a - u[1] * b, p[1] + u[1] * a + u[0] * b)


def octagon(c, ux, half, cham):
    """octagon with main faces square to ux (unit vector): half width, corner cut; counter-clockwise"""
    k = half - cham
    v = [(half, -k), (half, k), (k, half), (-k, half), (-half, k), (-half, -k), (-k, -half), (k, -half)]
    uy = (-ux[1], ux[0])
    return [(c[0] + ux[0] * a + uy[0] * b, c[1] + ux[1] * a + uy[1] * b) for a, b in v]


# ---------------------------------------------------------------- H02 Ulu Cami
def ulu():
    W, S, E, N = (29857.62, 32321.63), (29874.33, 32294.62), (29896.16, 32308.00), (29879.87, 32335.01)      # SURVEY
    g = G(*W)
    BOT, EAVE, APEX, T = -2.0, 10.0, 12.72, 2.1          # PHOTO eaves 10.4 / apex 13.15 at the tile edge; T: Ersoy plan
    up = dict(w=1.25, b=6.45, t=8.90)                    # PHOTO, SW wall upper windows
    walls = {}
    # SW wall W->S: door bay with blind niche, five upper windows (IMG_5794, 5796, 5803)
    L = math.dist(W, S)
    o1 = arch(6.75, 1.30, 7.10, 8.85, "pointed")
    door = arch(6.35, 1.90, 0.60, 2.85, "rect")
    ups = [arch(a, up["w"], up["b"], up["t"], "round") for a in (14.90, 17.60, 24.40, 27.80)]
    lows = [arch(a, 1.15, 1.10, 3.00, "rect") for a in (16.20, 26.00)]                                      # size as SE wall
    g.face(W, S, T, [(0, BOT), (L, BOT), (L, EAVE), (0, EAVE)], [o1, door] + ups + lows)
    g.window(W, S, T, o1, voussoir=0.28, frame="brick")
    for o in ups:
        g.window(W, S, T, o, voussoir=0.30)
    for a, o in zip((16.20, 26.00), lows):
        g.window(W, S, T, o, grille=False)
        g.ring(W, S, arch(a, 1.9, 3.55, 4.75, "round"), 0.32, "stone_d", 0.02)                              # PHOTO relieving arch
    g.face(W, S, 0.06, door, mat="glass", proud=-0.70)
    g.ring(W, S, arch(6.35, 2.75, 3.05, 5.15, "pointed"), 0.35, "trim", 0.03)
    g.face(W, S, 0.05, arch(6.35, 2.70, 3.05, 5.10, "pointed"), mat="render", proud=0.012)                  # PHOTO light tympanum
    g.face(W, S, 0.35, [(3.40, 6.75), (7.25, 6.75), (7.25, 7.00), (3.40, 7.00)], mat="trim", proud=0.22)    # spolia moulding
    for i in range(4):                                                                                      # PUB 4 steps
        a, b = along(W, S, 4.6 - 0.0, 0), along(W, S, 8.1, 0)
        p1, q1 = off(a, b, 0.32 * (4 - i))
        g.flat([a, p1, q1, b], 0.15 * i, 0.15, "trim")
    # SE (mihrab) wall S->E: gable, four upper round windows, two lower rectangular (IMG_5807, 5808, 5812)
    L2 = math.dist(S, E)
    gab = [(0, BOT), (L2, BOT), (L2, EAVE), (L2 / 2, APEX), (0, EAVE)]
    u2 = [arch(a, 1.40, 6.22, 8.85, "round") for a in (4.45, 9.95, 15.65, 21.05)]
    l2 = [arch(a, 1.15, b, b + 1.90, "rect") for a, b in ((4.55, 1.10), (21.05, 2.05))]                       # ground there +1.7
    g.face(S, E, T, gab, u2 + l2)
    for o in u2:
        g.window(S, E, T, o, voussoir=0.62)
    for o in l2:
        g.window(S, E, T, o, grille=False)
    g.ring(S, E, arch(21.05, 4.5, 1.75, 6.05, "pointed"), 0.30, "stone_d", 0.02)                               # PUB 4.5 m field
    ASSUMED["ULU"] = ["SE wall: the two middle upper windows (hidden by trees; count published)",
                      "NE and NW walls: window sizes copied from the photographed walls, positions from the plan",
                      "portal height (width from the plan); portal and low windows of the uphill sides lifted onto the model's ground", "SW lower windows: size copied from the SE wall"]
    # NE wall E->N (no photo; Ersoy 1988 pp. 58-59: 2 at the middle dome, 1 at each end dome)
    L3 = math.dist(E, N)
    n3 = [arch(a, 1.25, 6.45, 8.90, "round") for a in (6.0, 25.4)] + [arch(15.7, 1.50, 6.20, 9.05, "round")]
    n3l = arch(15.7, 1.15, 4.55, 5.85, "flat")            # ground there +4.2 in the model
    g.face(E, N, T, [(0, BOT), (L3, BOT), (L3, EAVE), (0, EAVE)], n3 + [n3l])
    for o in n3:
        g.window(E, N, T, o, voussoir=0.30)
    g.window(E, N, T, n3l, grille=False)
    # NW (portal) wall N->W (no photo; Ersoy 1988 pp. 60, 64; plan p. 58)
    L4 = math.dist(N, W)
    m4 = L4 / 2
    n4 = [arch(a, 1.25, 6.45, 8.90, "pointed") for a in (4.6, L4 - 4.6)]
    n4l = [arch(a, 1.15, b, t, "rect") for a, b, t in ((4.6, 4.85, 6.05), (L4 - 4.6, 1.80, 3.60))]           # ground +4.6 / +1.4
    GP = 3.25                                            # model ground at the portal, above the floor of the river side
    por = arch(m4, 2.60, GP, GP + 4.10, "pointed")
    pw = arch(m4, 1.10, 9.35, 10.55, "rect")
    g.face(N, W, T, [(0, BOT), (L4, BOT), (L4, EAVE), (L4 / 2, APEX), (0, EAVE)], n4 + n4l + [por, pw])
    for o in n4:
        g.window(N, W, T, o, voussoir=0.30)
    for o in n4l + [pw]:
        g.window(N, W, T, o, grille=False)
        g.ring(N, W, arch(sum(p[0] for p in o) / 4, 1.9, max(p[1] for p in o) + .1, max(p[1] for p in o) + 1.2, "round"), 0.28, "stone_d", 0.02) if o is n4l[1] else None
    fr = [(m4 - 2.35, GP - 1.2), (m4 + 2.35, GP - 1.2), (m4 + 2.35, 8.9), (m4 - 2.35, 8.9)]
    g.face(N, W, 0.45, fr, [grow(por, 0.25)], "trim", 0.22)
    g.face(N, W, 0.30, [(m4 - 2.55, 8.9), (m4 + 2.55, 8.9), (m4 + 2.55, 9.12), (m4 - 2.55, 9.12)], mat="trim", proud=0.32)
    dr = arch(m4, 1.70, GP, GP + 2.50, "flat")
    g.face(N, W, 0.40, por, [dr], "trim", -0.75)
    g.face(N, W, 0.06, dr, mat="stone_d", proud=-1.00)
    # cornices: moulded, all round (photo: two fasciae and a cyma under the tiles)
    st = [(0.0, 0.14, 0.33), (0.14, 0.12, 0.22), (0.26, 0.14, 0.10)]
    for p, q, L_ in ((W, S, L), (E, N, L3)):
        g.cornice(p, q, [(-0.3, EAVE + 0.40), (L_ + 0.3, EAVE + 0.40)], st)
        g.face(p, q, 0.6, [(0, EAVE), (L_, EAVE), (L_, EAVE + 0.40), (0, EAVE + 0.40)], mat="stone")
    for p, q, L_ in ((S, E, L2), (N, W, L4)):
        g.cornice(p, q, [(-0.3, EAVE + 0.34), (L_ / 2, APEX + 0.40), (L_ + 0.3, EAVE + 0.34)], st)
        g.face(p, q, 0.6, [(0, EAVE), (L_ / 2, APEX), (L_, EAVE), (L_, EAVE + 0.38), (L_ / 2, APEX + 0.40), (0, EAVE + 0.38)], mat="stone")
    # roof: two tiled slopes, ridge under the domes
    mS, mN = along(S, E, L2 / 2), along(N, W, L4 / 2)
    ux = ((S[0] - W[0]) / L, (S[1] - W[1]) / L)
    ov = 0.33
    A = (along(W, S, -ov), along(W, S, L + ov))
    g.tiles(A, (mN, mS), EAVE + 0.42, APEX + 0.42, 0.40)
    B = (along(E, N, -ov), along(E, N, L3 + ov))
    g.tiles(B, (mS, mN), EAVE + 0.42, APEX + 0.42, 0.40)
    # three domes on octagonal drums, banded yellow stone and brick (IMG_5805, 5807, 5808)
    axis = lambda a: along(mS, mN, a)
    for a, dz, wins, H in ((5.87, 0.0, 7, 15.15), (15.65, 0.97, 4, 16.12), (25.35, 0.0, 3, 15.15)):         # PHOTO a, heights; PUB counts
        c = axis(a)
        wal = octagon(c, (-ux[0], -ux[1]), 4.62, 2.40)
        zb = 11.0
        zt = H - 0.42
        order = [4, 5, 3, 6, 2, 7, 1, 0]                 # the faces that carry the windows, mihrab side first
        for i in range(8):
            p, q = wal[i], wal[(i + 1) % 8]
            Lf = math.dist(p, q)
            has = i in order[:wins] if wins == 7 else (i % 2 == 0 if wins == 4 else i in (2, 0, 6))
            o = arch(Lf / 2, 0.98, H - 1.76, H - 0.76, "round")                                              # PHOTO 1.0 x 1.1 m
            g.face(p, q, 0.70, [(0, zb), (Lf, zb), (Lf, zt), (0, zt)], [o] if has else [], "yellow")
            z = zb + 0.9
            while z < zt - 0.1:                          # brick bands between the stone courses
                if has and min(b for _, b in o) - 0.35 < z < max(b for _, b in o) + 0.45:
                    hw = 0.98 / 2 + 0.38
                    segs = ((0, Lf / 2 - hw), (Lf / 2 + hw, Lf))
                else:
                    segs = ((0, Lf),)
                for s0, s1 in segs:
                    if s1 - s0 > 0.1:
                        g.face(p, q, 0.03, [(s0, z), (s1, z), (s1, z + 0.17), (s0, z + 0.17)], mat="brick", proud=0.012)
                z += 0.45
            if has:
                g.window(p, q, 0.7, o, voussoir=0.34, frame="yellow")
        for k, (r, z0, z1) in enumerate(((4.75, H - 0.42, H - 0.24), (4.88, H - 0.24, H - 0.06))):
            g.flat(octagon(c, (-ux[0], -ux[1]), r, 2.40 + 0.06 * k), z0, z1 - z0, "trim")
        e = octagon(c, (-ux[0], -ux[1]), 5.02, 2.55)
        rr = 3.95
        base = math.atan2(-ux[1], -ux[0])
        ring8 = [(c[0] + rr * math.cos(base + math.radians(-22.5 + 45 * i)), c[1] + rr * math.sin(base + math.radians(-22.5 + 45 * i))) for i in range(8)]
        g.flat(e, H - 0.06, 0.08, "tile")
        g.loft(e, H + 0.02, ring8, H + 0.42, "tile")
        g.dome(c, rr + 0.05, H + 0.32, H + 2.00)         # PHOTO crown 17.15 / 18.1
    # minaret (IMG_5796, 5803, 5812): square base, chamfered pabuc, 12-sided shaft, corbelled balcony, stepped stone cap
    M = (29861.50, 32312.60)                             # SURVEY
    b = octagon(M, ux, 1.275, 0.0005)
    sq = [b[0], b[1], b[3], b[5]]
    sq = [(M[0] + ux[0] * a - ux[1] * d, M[1] + ux[1] * a + ux[0] * d) for a, d in ((1.275, -1.275), (1.275, 1.60), (-1.275, 1.60), (-1.275, -1.275))]   # reaches into the wall
    g.flat(sq, BOT, 6.0 - BOT, "sand")
    oc = octagon(M, ux, 0.925, 0.542)
    sq8 = [sq[0], sq[1], sq[1], sq[2], sq[2], sq[3], sq[3], sq[0]]
    g.loft(sq8, 6.0, oc, 10.0, "sand")
    sh = 0.925                                           # PHOTO shaft 1.85 m
    g.rev(M, [(sh + 0.10, 10.0), (sh + 0.10, 10.25), (sh, 10.25), (sh, 10.26), (sh, 18.85)], "sand", 12)
    g.rev(M, [(sh + 0.08, 18.85), (sh + 0.08, 19.03), (sh + 0.10, 19.03), (1.18, 19.40), (1.22, 19.40), (1.36, 19.78), (1.42, 19.78), (1.55, 20.15), (1.55, 20.32)], "sand", 24)
    for i in range(24):                                  # corbel niches: small teeth in two rows
        for rr, z in ((1.24, 19.12), (1.42, 19.50)):
            a = math.radians(15 * i)
            t = (M[0] + rr * math.cos(a), M[1] + rr * math.sin(a))
            g.rev(t, [(0.03, z), (0.11, z + 0.24)], "sand", 6)
    for i in range(12):                                  # balcony slabs
        a0, a1 = math.radians(30 * i), math.radians(30 * i + 30)
        p, q = (M[0] + 1.53 * math.cos(a0), M[1] + 1.53 * math.sin(a0)), (M[0] + 1.53 * math.cos(a1), M[1] + 1.53 * math.sin(a1))
        Lb = math.dist(p, q)
        g.face(p, q, 0.10, [(0, 20.32), (Lb, 20.32), (Lb, 21.17), (0, 21.17)], mat="sand")
        g.face(p, q, 0.04, [(0.1, 20.45), (Lb - 0.1, 20.45), (Lb - 0.1, 21.0), (0.1, 21.0)], mat="trim", proud=0.02)
    g.rev(M, [(0.88, 20.32), (0.88, 24.05), (0.98, 24.05), (0.98, 24.17), (0.93, 24.18), (0.55, 25.70), (0.52, 25.71), (0.47, 26.60), (0.55, 26.60), (0.55, 26.70), (0.47, 26.71), (0.06, 28.63)], "sand", 12)
    da = math.atan2(ux[1], ux[0]) + math.pi / 2
    dp, dq = along(M, (M[0] + math.cos(da), M[1] + math.sin(da)), -0.35, 0), along(M, (M[0] + math.cos(da), M[1] + math.sin(da)), 0.35, 0)
    dp, dq = off(dp, dq, 0.885)
    g.face(dp, dq, 0.05, arch(0.35, 0.62, 20.33, 22.05, "round"), mat="glass", proud=0.02)
    g.rev(M, [(0.05, 28.60), (0.19, 28.85), (0.05, 29.10), (0.15, 29.32), (0.04, 29.55), (0.11, 29.75), (0.03, 29.95), (0.02, 30.45)], "metal", 10)
    # ablution fountain: 8 columns, timber roof with lantern (IMG_5796, 5803)
    F = (29846.0, 32310.4)                               # SURVEY octagon 5.4 m
    e8 = octagon(F, (1.0, 0.0), 2.35, 1.38)
    g.flat(octagon(F, (1.0, 0.0), 2.7, 1.58), -0.6, 0.75, "trim")
    for c in e8:
        g.rev(c, [(0.20, 0.15), (0.20, 0.30), (0.15, 0.31), (0.14, 2.55), (0.21, 2.70), (0.21, 2.80)], "stone", 12)
    o8 = octagon(F, (1.0, 0.0), 2.70, 1.58)
    g.flat(o8, 2.80, 0.45, "stone", [octagon(F, (1.0, 0.0), 2.10, 1.23)[::-1]])
    g.flat(octagon(F, (1.0, 0.0), 2.95, 1.72), 3.25, 0.12, "metal")
    i8 = octagon(F, (1.0, 0.0), 0.95, 0.556)
    g.loft(octagon(F, (1.0, 0.0), 2.95, 1.72), 3.37, i8, 3.75, "metal")
    g.flat(i8, 3.75, 0.95, "metal")
    e2 = octagon(F, (1.0, 0.0), 1.30, 0.76)
    g.flat(e2, 4.70, 0.05, "metal")
    g.loft(e2, 4.75, octagon(F, (1.0, 0.0), 0.05, 0.029), 5.65, "metal")
    g.rev(F, [(1.25, 0.15), (1.25, 0.95), (1.05, 1.0), (0.6, 1.9), (0.25, 2.2)], "render", 16)
    ASSUMED["ULU"].append("fountain heights (photo proportion only)")
    return g, [W, S, E, N], "H02 Ulu Cami"


# ---------------------------------------------------------------- H03 Ulu Cami bridge (K4)
def k4():
    B0, B1 = (29840.63, 32265.70), (29847.40, 32287.56)  # SURVEY west edge, south -> north
    u = ((B1[0] - B0[0]), (B1[1] - B0[1]))
    n = math.hypot(*u)
    u = (u[0] / n, u[1] / n)
    LEN, WID = 26.40, 4.10                               # PUB plaque on the bridge
    s0 = (n - LEN) / 2.0                                 # deck centred on the surveyed edge
    A = (B0[0] + u[0] * s0, B0[1] + u[1] * s0)
    B = (A[0] + u[0] * LEN, A[1] + u[1] * LEN)
    # z 0 = top of the parapet at its summit; PHOTO IMG_5790 + 5794 scaled to the published length
    TOP = [(0.0, -0.09), (15.6, 0.0), (22.0, -0.10), (28.2, -0.27)]          # north end: the model quay (70.93); the photo falls 1 m more
    PAR, DEP = 0.70, -8.6
    big = [(10.1, DEP), (21.2, DEP)]
    cx, r, crown = 15.65, 5.55, -1.50
    spr = crown - r
    big = [(10.1, DEP)] + [(cx - r * math.cos(math.pi * i / 28), spr + r * math.sin(math.pi * i / 28)) for i in range(29)] + [(21.2, DEP)]
    sm = arch(26.05, 5.0, -5.10 - 1.2, -2.80, "pointed", 16)
    g = G(*A)
    deck = [(0, -0.09 - PAR), (15.6, -PAR), (26.4, -1.25 - PAR)]
    R = lambda pts: pts
    body = [(0, DEP)] + big + [(23.55, DEP)]
    smr = [p for p in sm if p[1] > -6.29]
    smr = sorted([p for p in smr if p[0] <= 28.6], key=lambda p: p[0])
    body += [(23.55, -6.30)] + smr + [(28.95, -6.30), (28.95, -0.27 - PAR), (28.2, -0.27 - PAR), (22.0, -0.10 - PAR), (15.6, -PAR), (0, -0.09 - PAR)]
    cl = []
    for p in body:
        if not cl or math.dist(p, cl[-1]) > 0.004:
            cl.append(p)
    # west face runs north -> south for a counter-clockwise footprint: draw from the east side line instead
    e0 = (A[0] + u[1] * WID, A[1] - u[0] * WID)          # east edge (right of south -> north)
    e1 = (e0[0] + u[0] * LEN, e0[1] + u[1] * LEN)
    g.face(e0, e1, WID, cl, mat="bridge")
    for side, (p, q, fl) in enumerate(((e0, e1, False), (B, A, True))):
        m = (lambda pts: [(LEN - a, z) for a, z in pts][::-1]) if fl else (lambda pts: pts)
        g.face(p, q, 0.38, m([(a, z - PAR) for a, z in TOP] + TOP[::-1]), mat="bridge")                      # parapet
        for a in [i * 1.0 for i in range(1, 28)]:        # joints of the parapet blocks (PHOTO about 1 m stones)
            z = _y(TOP, a)
            g.face(p, q, 0.42, m([(a - 0.012, z - PAR), (a + 0.012, z - PAR), (a + 0.012, z + 0.004), (a - 0.012, z + 0.004)]), mat="trim", proud=0.004)
        g.cornice(p, q, m([(a, z - PAR) for a, z in TOP]), [(0.0, 0.16, 0.05)], "bridge")
        ob = m([(cx - r * math.cos(math.pi * i / 28), spr + r * math.sin(math.pi * i / 28)) for i in range(29)])
        g.ring(p, q, [(ob[0][0], spr - 0.02), (ob[-1][0], spr - 0.02)] + ob[::-1], 0.50, "stone_d", 0.03)
    # pier with pointed cutwater and pyramid cap, upstream (west) side (PHOTO)
    P0, P1 = along(A, B, 21.25), along(A, B, 23.50)
    mid = along(A, B, 22.4, 1.55)
    tri = [P1, P0, mid]
    if _area(tri) < 0:
        tri = tri[::-1]
    g.flat(tri, DEP, -4.35 - DEP, "bridge")
    t2 = along(A, B, 22.4, 0.02)
    g.loft(tri, -4.35, [t2, t2, t2], -3.35, "bridge")
    cut = G(*A)                                          # the bank of the model is taken out of the small arch (open on IMG_5790), down to the bed
    top = [q for q in arch(26.05, 5.0, -6.30, -2.80, "pointed", 16) if q[1] > -4.5]
    cut.face(off(e0, e1, 2.0)[0], off(e0, e1, 2.0)[1], WID + 2.1, [(min(a for a, _ in top), -4.5), (max(a for a, _ in top), -4.5)] + top, mat="bridge")
    cut.face(A, B, BANK[0], [(20.9, -4.5), (BANK[1], -4.5), (BANK[1], 1.0), (20.9, 1.0)], mat="bridge")   # in front of the west face: open to the sky
    g.cut = cut
    ASSUMED["K4"] = ["north end raised about 1 m against the photo to meet the quay of the model", "parapet thickness 0.38 m", "east face taken as a mirror of the photographed west face, no cutwater"]
    return g, [A, B], "H03 Ulu Cami Köprüsü"


def _y(line, a):
    for (x0, z0), (x1, z1) in zip(line, line[1:]):
        if a <= x1 + 1e-9:
            return z0 + (z1 - z0) * (a - x0) / (x1 - x0)
    return line[-1][1]


def _area(r):
    return sum(r[i][0] * r[(i + 1) % len(r)][1] - r[(i + 1) % len(r)][0] * r[i][1] for i in range(len(r))) / 2.0


# ---------------------------------------------------------------- H10 Hacı Hekim Hamamı
def hhh():
    # corners read on the 1 Mar 2023 image + its local offset (+2.6, +3.3); size PUB 22 x 30 m
    sw = (29894.1, 31845.3)
    d = (math.cos(math.radians(-15.5)), math.sin(math.radians(-15.5)))   # depth direction, away from the street
    f = (-d[1], d[0])                                     # along the street front, south -> north
    P = lambda a, b: (sw[0] + f[0] * a + d[0] * b, sw[1] + f[1] * a + d[1] * b)   # a front 0..22, b depth 0..30
    g = G(*sw)
    FW, DP, H1, H2, T = 22.0, 30.0, 5.75, 4.6, 1.2        # PUB, PUB, PHOTO front 5.9 m, ASSUMED rear, PUB 1-1.5
    c = [P(0, 0), P(0, DP), P(FW, DP), P(FW, 0)]          # counter-clockwise
    BOT = -1.5
    front = (P(FW, 0), P(0, 0))                          # north -> south, outside = street
    door = arch(4.3, 1.62, 0.05, 2.45, "pointed")        # PHOTO: door toward the north end of the front
    g.face(front[0], front[1], T, [(0, BOT), (FW, BOT), (FW, H1), (0, H1)], [door])
    g.face(front[0], front[1], 0.05, door, mat="glass", proud=-0.55)
    g.window(front[0], front[1], T, door, grille=False, frame="yellow", voussoir=0.38)
    for p, q, L in ((c[0], c[1], DP), (c[1], c[2], FW), (c[2], c[3], DP)):
        out = [(0, BOT), (L, BOT), (L, H1), (0, H1)] if False else None
        if L == DP:
            fr = 12.2
            pts = [(0, BOT), (L, BOT), (L, H2), (fr, H2), (fr, H1), (0, H1)] if p == c[0] else [(0, BOT), (L, BOT), (L, H1), (L - fr, H1), (L - fr, H2), (0, H2)]
        else:
            pts = [(0, BOT), (L, BOT), (L, H2), (0, H2)]
        g.face(p, q, T, pts)
    fr = [P(0, 0), P(0, 12.2), P(FW, 12.2), P(FW, 0)]
    g.flat(fr, H1 - 0.02, 0.10, "brick")
    g.teeth(fr, H1 + 0.08)
    g.flat(_grow(fr, 0.10), H1 + 0.17, 0.07, "brick")
    g.teeth(_grow(fr, 0.06), H1 + 0.24)
    g.flat(_grow(fr, 0.26), H1 + 0.33, 0.12, "tile")
    g.flat([P(0, 12.2), P(0, DP), P(FW, DP), P(FW, 12.2)], H2 - 0.25, 0.25, "render")
    # two big domes on octagonal drums with lanterns (IMG_5846)
    for a in (5.6, 16.4):
        o = P(a, 6.1)
        w = octagon(o, d, 5.20, 3.05)
        g.flat(w, H1 + 0.3, 7.55 - H1 - 0.3, "stone")
        g.teeth(w, 7.55)
        g.flat(_grow(w, 0.10), 7.64, 0.07, "brick")
        g.teeth(_grow(w, 0.06), 7.71)
        e = octagon(o, d, 5.55, 3.25)
        g.flat(e, 7.80, 0.10, "tile")
        n = 8
        prev, zp = e, 7.90
        for i in range(1, 7):                             # octagonal tiled dome, ribs at the corners
            t = i / 6.0
            r = 5.55 * math.cos(t * math.pi / 2 * 0.86)
            z = 7.90 + 2.75 * math.sin(t * math.pi / 2 * 0.86) / math.sin(math.pi / 2 * 0.86)
            cur = octagon(o, d, r, 3.25 * r / 5.55)
            g.loft(prev, zp, cur, z, "tile")
            for v0, v1 in zip(prev, cur):
                pass
            prev, zp = cur, z
        g.flat(prev, zp - 0.05, 0.10, "tile")
        ln = octagon(o, d, 0.85, 0.498)
        for i in range(8):
            p, q = ln[i], ln[(i + 1) % 8]
            Lf = math.dist(p, q)
            wi = arch(Lf / 2, 0.36, 10.85, 11.30, "round", 8)
            g.face(p, q, 0.15, [(0, 10.3), (Lf, 10.3), (Lf, 11.45), (0, 11.45)], [wi], "brick")
        g.flat(octagon(o, d, 0.98, 0.574), 11.45, 0.08, "tile")
        g.loft(octagon(o, d, 0.98, 0.574), 11.53, octagon(o, d, 0.12, 0.07), 11.85, "stone_d")
        g.rev(o, [(0.10, 11.8), (0.10, 12.0), (0.2, 12.02), (0.2, 12.10)], "stone_d", 8)
    for a in (5.6, 16.4):                                 # PUB 4 middle and 16 small domes, places read on the image
        for b in (17.6, 24.6):
            o = P(a, b)
            g.flat(octagon(o, d, 2.25, 1.318), H2, 0.75, "stone")
            g.dome(o, 2.2, H2 + 0.75, H2 + 2.0, "tile", 6, 24, False)
        for da, b in ((-3.6, 14.6), (3.6, 14.6), (-3.6, 18.4), (3.6, 18.4), (-3.6, 22.2), (3.6, 22.2), (-3.6, 26.0), (3.6, 26.0)):
            o = P(a + da, b)
            g.dome(o, 1.15, H2 - 0.02, H2 + 0.75, "render", 4, 20, False)
    ASSUMED["HHH"] = ["rear wall height 4.6 m", "small dome sizes and exact places (count published, seen from above only)",
                      "north, east and south sides plain masonry: no photo", "door at the photographed end of the front"]
    return g, c, "H10 Hacı Hekim Hamamı"


def _grow(ring, d):
    """closed counter-clockwise outline offset outward by d"""
    n = len(ring)
    out = []
    for i in range(n):
        a, b, c = ring[i - 1], ring[i], ring[(i + 1) % n]
        p1, q1 = off(a, b, d)
        p2, q2 = off(b, c, d)
        x1, y1, x2, y2 = p1[0], p1[1], q1[0], q1[1]
        x3, y3, x4, y4 = p2[0], p2[1], q2[0], q2[1]
        k = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(k) < 1e-9:
            out.append(q1)
            continue
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / k
        out.append((x1 + t * (x2 - x1), y1 + t * (y2 - y1)))
    return out


# ---------------------------------------------------------------- H04 Tabak Köprüsü (K3)
def k3():
    p = (30042.01, 32129.33)                             # SURVEY NW edge, NE end
    L0 = math.dist(p, (30027.28, 32118.18))
    u = ((30027.28 - p[0]) / L0, (32118.18 - p[1]) / L0)
    at = lambda a, b=0.0: (p[0] + u[0] * a - u[1] * b, p[1] + u[1] * a + u[0] * b)
    g = G(*p)
    WID, A0, A1 = 6.30, -4.30, 32.50                     # SURVEY width 5.84 to 6.85; PHOTO length (scale from IMG_5818's GPS, +-6 %)
    # z 0 = top of the parapet at its summit; PHOTO IMG_5833, both arches fitted as circles (residual about 1.5 px)
    TOP = [(-4.3, 0.20), (0.0, -0.05), (3.2, 0.0), (8.4, -0.32), (13.6, -0.66), (18.8, -0.98), (22.8, -1.45), (27.4, -2.20), (32.5, -3.41)]
    PAR, DEP = 0.75, -13.0
    arcs = ((3.29, -8.61, 6.80), (18.19, -9.31, 6.68))
    out = [(A0, DEP)]
    for c, z, r in arcs:
        out += [(c - r, DEP)] + [(c - r * math.cos(math.pi * i / 32), z + r * math.sin(math.pi * i / 32)) for i in range(33)] + [(c + r, DEP)]
    out += [(A1, DEP)] + [(a, z - PAR) for a, z in TOP[::-1]]
    g.face(at(0), at(1), WID, out, mat="bridge")
    for q0, q1, m in ((at(0), at(1), lambda s: s), (at(0, WID), at(-1, WID), lambda s: [(-a, z) for a, z in s][::-1])):
        g.face(q0, q1, 0.40, m([(a, z - PAR) for a, z in TOP] + TOP[::-1]), mat="bridge")
        for i in range(-3, 32):                          # joints of the coping blocks (PHOTO about 1 m)
            z = _y(TOP, i)
            g.face(q0, q1, 0.44, m([(i - 0.012, z - PAR), (i + 0.012, z - PAR), (i + 0.012, z + 0.004), (i - 0.012, z + 0.004)]), mat="trim", proud=0.004)
        for c, z, r in arcs:
            n = 37
            for i in range(n):                           # wedge stones 0.6 m deep
                a0, a1 = math.pi * (i + 0.04) / n, math.pi * (i + 0.96) / n
                f = lambda a, R: (c - R * math.cos(a), z + R * math.sin(a))
                g.face(q0, q1, 0.10, m([f(a0, r), f(a1, r), f(a1, r + 0.6), f(a0, r + 0.6)][::-1]), mat="wedge", proud=0.03)
    q = [at(9.85, -0.35), at(11.75, -0.35), at(11.75, WID + 0.35), at(9.85, WID + 0.35)]                    # projecting impost stones
    g.flat(q if _area(q) > 0 else q[::-1], -7.95, 0.32, "stone_d")
    ASSUMED["K3"] = ["SE face taken as a mirror of the photographed NW face", "NE end behind the house and the SW end behind the trees: ramps to the road levels of the model",
                     "overall scale +-6 % (no published length)"]
    cut = G(*p)                                          # ground under both arches is taken out down to the model's river bed
    for c, z, r in arcs:
        cut.face(at(0, -3.0), at(1, -3.0), WID + 4.0, [(c - r, -9.4), (c + r, -9.4)] + [(c + r * math.cos(math.pi * i / 32), z + r * math.sin(math.pi * i / 32)) for i in range(33)], mat="bridge")
    g.cut = cut
    return g, [at(A0), at(A1)], "H04 Tabak Köprüsü"


# ---------------------------------------------------------------- H05 Uc Kemer: body with three arches under the deck of the site file
def uck():
    p, q = (30310.73, 31810.12), (30272.21, 31777.97)    # SITE FILE outer face of the north-west parapets, NE to SW end
    L0 = math.dist(p, q)
    u = ((q[0] - p[0]) / L0, (q[1] - p[1]) / L0)
    at = lambda a, b=0.0: (p[0] + u[0] * a - u[1] * b, p[1] + u[1] * a + u[0] * b)
    g = G(*p)
    WID, DEP, MID = 5.53, -6.5, 23.8                     # SURVEY width at the SW end; MID = middle of the river bed in the site file
    # z 0 = underside of the deck surface. PUB: three round arches, the middle one 9.50 m wide (MSGSU inventory p. 66 after Tunc 1978: 195)
    R1, R2, PIER = 4.75, 2.75, 1.5
    arcs = ((MID - R1 - PIER - R2, -0.85 - R2, R2), (MID, -0.75 - R1, R1), (MID + R1 + PIER + R2, -0.85 - R2, R2))
    out = [(0.0, DEP)]
    for c, z, r in arcs:
        out += [(c - r, DEP)] + [(c - r * math.cos(math.pi * i / 40), z + r * math.sin(math.pi * i / 40)) for i in range(41)] + [(c + r, DEP)]
    out += [(L0, DEP), (L0, 0.0), (0.0, 0.0)]
    g.face(at(0), at(1), WID, out, mat="bridge")
    for q0, q1, m in ((at(0), at(1), lambda s: s), (at(0, WID), at(-1, WID), lambda s: [(-a, z) for a, z in s][::-1])):
        for c, z, r in arcs:
            n = 31 if r > 4 else 19
            for i in range(n):                           # wedge stones 0.6 m deep
                a0, a1 = math.pi * (i + 0.04) / n, math.pi * (i + 0.96) / n
                f = lambda a, R: (c - R * math.cos(a), z + R * math.sin(a))
                g.face(q0, q1, 0.10, m([f(a0, r), f(a1, r), f(a1, r + 0.6), f(a0, r + 0.6)][::-1]), mat="wedge", proud=0.03)
    ASSUMED["UCK"] = ["side arches 5.50 m wide and piers 1.50 m (no published size)", "middle arch stands in the middle of the river bed of the site file",
                      "published height 10 m from the bed to the keystone does not fit the deck level 59.2 of the site file: arch kept 9.50 m wide, lower part stands in the bed"]
    return g, [at(0), at(L0)], "H05 Uc Kemer Koprusu, body"


# ---------------------------------------------------------------- H07 upstream mouth of the twin tunnels
def tun():
    c = (30061.0, 32087.0)                               # PHOTO IMG_5840: 42 m from the camera on K3, +-3 m
    b = math.radians(149.0)                              # PUB plan axis 149 deg +-3
    d = (math.sin(b), math.cos(b))
    u = (math.sin(b + math.pi / 2), math.cos(b + math.pi / 2))
    at = lambda a, k=0.0: (c[0] + u[0] * a + d[0] * k, c[1] + u[1] * a + d[1] * k)
    g = G(*c)
    R, SPR, PIER, TOPZ, DEEP = 4.5, 3.0, 2.6, 9.6, 14.0  # PUB span 9 m, clear height 7.5 m; PHOTO pier, wall top
    p, q = at(0), at(1)
    xs = (-(PIER / 2 + R), PIER / 2 + R)
    out = [(-10.9, -2.5)]
    for x in xs:
        out += [(x - R, -2.5)] + [(x - R * math.cos(math.pi * i / 28), SPR + R * math.sin(math.pi * i / 28)) for i in range(29)] + [(x + R, -2.5)]
    out += [(10.9, -2.5), (10.9, 8.6), (-10.9, 8.6)]            # the river cut is 21.8 m wide here (site file, 25 Dec)
    g.face(p, q, DEEP, out, mat="stone_d")
    g.face(p, q, 0.5, [(-9.6, 8.6), (10.5, 8.6), (10.5, TOPZ), (-9.6, TOPZ)], mat="stone_d")
    for x in xs:
        g.face(p, q, 0.05, [(x - R, -2.5), (x + R, -2.5), (x + R, SPR + R), (x - R, SPR + R)], mat="glass", proud=-0.6)
        n = 25
        for i in range(n):
            a0, a1 = math.pi * (i + 0.04) / n, math.pi * (i + 0.96) / n
            f = lambda a, r: (x - r * math.cos(a), SPR + r * math.sin(a))
            g.face(p, q, 0.10, [f(a0, R), f(a1, R), f(a1, R + 0.75), f(a0, R + 0.75)][::-1], mat="stone", proud=0.04)
    g.rev(at(0), [(PIER / 2, -2.5), (PIER / 2, 2.7), (PIER / 2 + 0.18, 2.71), (PIER / 2 + 0.18, 3.1)], "stone", 20)
    ASSUMED["TUN"] = ["portal position +-3 m (photo + plan)", "arches closed by a dark plate 0.6 m behind the face (the site file has solid earth there)"]
    return g, [at(-10.9), at(10.9)], "H07 tunnel mouth"


# ---------------------------------------------------------------- H01 Tabaklar Hamamı (ruin)
def tab():
    P3 = (29905.73, 32235.96)                            # SURVEY south-east corner
    b = math.radians(103.5)                              # SURVEY south wall
    e, n = (math.sin(b), math.cos(b)), (-math.cos(b), math.sin(b))
    S = 0.0275                                           # m per pixel of the plan on the municipal sign (IMG_5809), scale from the survey
    P = lambda x, y: (P3[0] + ((x - 1170) * e[0] + (745 - y) * n[0]) * S, P3[1] + ((x - 1170) * e[1] + (745 - y) * n[1]) * S)
    ccw = lambda r: r if _area(r) > 0 else r[::-1]
    box = lambda x0, y0, x1, y1: ccw([P(x0, y0), P(x1, y0), P(x1, y1), P(x0, y1)])
    circ = lambda x, y, r: [(P(x, y)[0] + r * S * math.cos(math.radians(15 * i)), P(x, y)[1] + r * S * math.sin(math.radians(15 * i))) for i in range(24)]
    g = G(*P3)
    H, BOT = 5.0, -1.5                                   # PUB "kubbesine kadar yüksekliği 5 m" read as the dome springing
    west = ccw([P(*c) for c in ((264, 203), (840, 198), (840, 745), (264, 745))])
    rooms = [box(297, 236, 718, 323), box(735, 219, 820, 320), box(297, 350, 450, 504), box(482, 350, 617, 487), box(651, 348, 805, 489),
             ccw([P(*c) for c in ((297, 526), (812, 526), (812, 720), (690, 720), (690, 654), (375, 654), (375, 712), (297, 712))])]
    g.flat(west, BOT, H - BOT, "stone", rooms)
    domes = [(373, 427, 74), (549, 420, 64), (727, 418, 58), (545, 609, 80), (751, 589, 58)]                 # sign plan, dashed circles
    g.flat(west, H, 0.45, "stone_d", [circ(x, y, r) for x, y, r in domes])
    for x, y, r in domes:                                # broken crowns: only the lower ring of each dome stands
        a, rr = circ(x, y, r + 14), circ(x, y, r)
        g.flat(a, H + 0.45, 0.35, "brick", [rr])
    sw, se, ne, nw = P(840, 745), P(1170, 745), P(1170, 408), P(840, 408)
    T = 0.95
    L, D = math.dist(sw, se), math.dist(se, ne)
    door = arch(D - (575 - 408) * S, 1.75, 0.0, 2.60, "pointed")
    wi = [arch((1170 - x) * S, w, 1.6, 2.7, "rect") for x, w in ((990, 0.55), (1092, 0.50))]
    g.face(sw, se, T, [(0, BOT), (L, BOT), (L, H), (0, H)])
    g.face(se, ne, T, [(0, BOT), (D, BOT), (D, H), (0, H)], [door])
    g.ring(se, ne, door, 0.30, "brick")
    g.face(ne, nw, T, [(0, BOT), (L, BOT), (L, H), (0, H)], wi)
    hall = ccw([sw, se, ne, nw])
    c, r = P(988, 577), 139 * S
    g.flat(hall, H, 0.30, "stone_d", [[(c[0] + r * math.cos(math.radians(15 * i)), c[1] + r * math.sin(math.radians(15 * i))) for i in range(24)]])
    g.dome(c, r + 0.35, H + 0.30, H + 3.30, "wedge", 7, 28, False)
    a, c2 = P(264, 745), P(845, 745)                     # south wall as on IMG_5810: old plaster below, rubble above, wide opening under a timber beam
    o = [(1.70, 0.05), (3.75, 0.05), (3.75, 2.15), (1.70, 2.15)]
    rn = random.Random(5810)                             # broken upper edge of the old plaster
    pl = [(0.0, 0.0), (6.4, 0.0)] + [(6.4 + rn.uniform(-0.18, 0.10), 0.3 * i) for i in range(1, 9)]
    pl += [(6.1 - 0.25 * i, 2.80 + 0.012 * i + rn.uniform(-0.14, 0.14)) for i in range(24)] + [(0.0, 3.0)]
    g.face(a, c2, 0.05, pl, [o], "render", 0.012)
    g.face(a, c2, 0.05, o, mat="glass", proud=0.01)
    g.face(a, c2, 0.12, [(1.35, 2.15), (4.10, 2.15), (4.10, 2.42), (1.35, 2.42)], mat="timber", proud=0.09)
    pol = [(29905.73, 32235.96), (29908.10, 32244.85), (29902.41, 32249.25), (29904.09, 32256.72), (29890.39, 32257.31), (29888.11, 32252.90), (29887.31, 32253.81),
           (29883.53, 32248.17), (29881.38, 32248.88), (29879.89, 32243.52), (29883.21, 32241.36)]               # SURVEY outline of the ruin
    for i in range(len(pol) - 1):
        a, c2 = pol[i], pol[i + 1]
        if i in (0, 9):                                  # east front and the stretch at the south-west: the hall wall stands there
            continue
        Lw = math.dist(a, c2)
        g.face(a, c2, 0.60, [(0, BOT), (Lw, BOT), (Lw, 0.95), (Lw * 0.6, 1.35), (Lw * 0.3, 0.80), (0, 1.20)], mat="stone_d")
    ASSUMED["TAB"] = ["south opening: form from IMG_5810, place and 2.05 x 2.10 m size by eye (the phone's position is +-3 m)", "low wall remains, about 1.2 m, along the surveyed outline (satellite: low walls and growth)", "dome rise 3.0 m over the dressing hall", "height of the broken dome rings 0.35 m", "door and window heights (widths from the sign plan)",
                      "whole building taken at 5 m wall height; the boiler block on the plan's south side is left to the house that the survey shows there",
                      "west and north sides: no photo"]
    return g, [sw, se, ne, P(839, 198), P(264, 203), P(264, 745)], "H01 Tabaklar Hamamı"


# ---------------------------------------------------------------- H06 Kızıl Avlu: hall and two round towers
def kiz():
    TN, TS, RT = (30244.06, 31993.77), (30221.87, 31932.01), 7.05                                            # SURVEY circles
    # DAI plan (Hoffmann 2003 Resim 2 after Radt 1999) laid on the two surveyed towers: 390 px between them = 65.6 m
    k = math.dist(TN, TS) / 390.0
    v = ((TS[0] - TN[0]) / math.dist(TN, TS), (TS[1] - TN[1]) / math.dist(TN, TS))                           # plan down (south)
    h = (-v[1], v[0])                                                                                        # plan right (east)
    P = lambda x, y: (TN[0] + h[0] * (x - 1578) * k + v[0] * (y - 430) * k, TN[1] + h[1] * (x - 1578) * k + v[1] * (y - 430) * k)
    NW, SW, SE, NE = P(1325, 553), P(1325, 698), P(1660, 698), P(1660, 553)
    g = G(*SW)
    L, W = math.dist(SW, SE), math.dist(NW, SW)
    T, BAND, TOP, BOT = 2.5, 14.5, 18.8, -3.5            # plan; PHOTO (person on the north photo = 1.72 m); PUB at least 19 m
    niche = [7.2 + 5.37 * i for i in range(5)]           # PUB niche 3.12 + pier 2.25 m; PHOTO first through opening 12.7 m from the west end
    rag = [(0.0, 12.6), (1.6, 13.4), (3.0, BAND), (17.5, BAND), (19.0, 13.7), (24.0, 13.2), (30.0, 13.8), (33.5, BAND), (L, BAND)]
    for p, q, north in ((SW, SE, False), (NE, NW, True)):
        m = (lambda s: [(L - a, z) for a, z in s][::-1]) if north else (lambda s: s)
        ops = [arch(a, 3.12, 3.6, 9.65, "round") for a in niche[1:4]] if north else [arch(a, 2.5, 1.9, 7.1, "rect") for a in niche[1:4]]
        ops = [m(o) for o in ops]
        g.face(p, q, T, m([(0, BOT), (L, BOT)] + rag[::-1]), ops, "brick")
        if north:
            for a in niche[1:4]:                         # brick arch rings round the openings
                n = 23
                for i in range(n):
                    a0, a1 = math.pi * (i + 0.05) / n, math.pi * (i + 0.95) / n
                    f = lambda t, r: (a - r * math.cos(t), 9.65 - 1.56 + r * math.sin(t))
                    g.face(p, q, 0.06, m([f(a0, 1.56), f(a1, 1.56), f(a1, 2.15), f(a0, 2.15)]), mat="stone_d", proud=0.02)
        for i in range(9):                               # two rows of beam holes (PHOTO), as dark plates
            for z in (10.7, 12.3):
                a = 3.4 + 2.685 * i
                g.face(p, q, 0.05, m([(a - 0.27, z), (a + 0.27, z), (a + 0.27, z + 0.65), (a - 0.27, z + 0.65)]), mat="glass", proud=0.01)
        g.face(p, q, T + 0.12, m([(3.0, BAND), (17.5, BAND), (17.5, BAND + 0.35), (3.0, BAND + 0.35)]), mat="plaster", proud=0.12)
        g.face(p, q, T + 0.12, m([(33.5, BAND), (L, BAND), (L, BAND + 0.35), (33.5, BAND + 0.35)]), mat="plaster", proud=0.12)
        for a, t in ((4.5, TOP), (9.9, TOP - 0.2), (15.3, TOP - 1.0)) if not north else ((4.5, TOP - 0.3), (9.9, TOP)):
            _pier(g, p, q, m, a, BAND + 0.35, t, T)
        for a, t in ((36.7, TOP - 1.0), (42.0, TOP - 1.2), (47.4, TOP - 0.8)):
            _pier(g, p, q, m, a, BAND + 0.35, t, T)
        g.face(p, q, 5.0, m([(L - 5.0, BAND), (L, BAND), (L, 16.5), (L - 5.0, 16.0)]), mat="brick")          # east corner blocks
    # west front: two wings, the great door open between them (PUB more than 7 m wide)
    for p, q in ((NW, SW),):
        T2 = 4.0
        g1 = (W - 7.2) / 2
        for a0, a1, s in ((0.0, g1, 1), (W - g1, W, -1)):
            hi = [(a0, 13.0), (a0, 14.8), (a0 + 1.6, 16.0), (a1, 16.0), (a1 + 0.9, 16.0), (a1, 14.6)] if s > 0 else [(a0, 14.6), (a0 - 0.9, 16.0), (a0, 16.0), (a1 - 1.6, 16.0), (a1, 14.8), (a1, 13.0)]
            g.face(p, q, T2, [(a0, BOT), (a1, BOT)] + hi[::-1], mat="brick")
            g.face(p, q, T2 + 0.2, [(a0 + (0.3 if s > 0 else 0), 11.6), (a1 - (0.3 if s < 0 else 0), 11.6), (a1 - (0.3 if s < 0 else 0), 12.0), (a0 + (0.3 if s > 0 else 0), 12.0)], mat="plaster", proud=0.1)
        g.face(p, q, 1.6, [(g1, -0.3), (W - g1, -0.3), (W - g1, 0.25), (g1, 0.25)], mat="plaster", proud=-1.2)  # one-piece sill
    # round towers (south one on the photo from the south-west): ashlar drum, two moulded bands, low grey dome
    for c in (TN, TS):
        g.rev(c, [(RT, BOT), (RT, 11.0)], "drum", 48)
        g.rev(c, [(RT, 11.0), (RT, 14.6), (RT + 0.18, 14.62), (RT + 0.25, 14.95), (RT, 14.97), (RT, 16.9), (RT + 0.2, 16.92), (RT + 0.35, 17.35), (RT + 0.35, 17.5)], "stone_d", 48)
        r, z0, z1 = RT - 0.25, 17.5, 19.0
        R = (r * r + (z1 - z0) ** 2) / (2 * (z1 - z0))
        prof = []
        for i in range(9):
            a = math.asin(r / R) * (1 - i / 8.0)
            prof.append((R * math.sin(a), z1 - R + R * math.cos(a)))
        g.rev(c, prof, "dome", 48)
        ww = (c[0] - h[0] * (RT + 0.9) + v[0] * -5.0, c[1] - h[1] * (RT + 0.9) + v[1] * -5.0)                 # west porch wall with the big arched window
        we = (ww[0] + v[0] * 10.0, ww[1] + v[1] * 10.0)
        o = arch(5.0, 4.6, 5.9, 11.0, "flat")
        g.face(ww, we, 2.6, [(0, BOT), (10, BOT), (10, 11.2), (8.4, 12.0), (1.6, 12.0), (0, 11.2)], [o], "stone")
        g.face(ww, we, 0.08, o, mat="glass", proud=-0.5)
        g.ring(ww, we, o, 0.55, "brick")
        g.face(ww, we, 0.10, arch(5.0, 1.0, 0.0, 2.1, "rect"), mat="glass", proud=0.01)
    ASSUMED["KIZ"] = ["ruined edge line and the piers of the eastern half (partly hidden by a tree on the photo)", "east end: only the two corner blocks, no apse wall (seen from above only)",
                      "north tower drawn like the photographed south tower", "tower porch wall depth", "beam holes drawn as dark plates",
                      "west front from the inside photo; its outside face is not seen"]
    return g, [SW, SE, NE, NW], "H06 Kızıl Avlu"


def _pier(g, p, q, m, a, z0, z1, T):
    """one of the brick piers between the lost upper windows, with its two marble bands (PHOTO; PUB width 2.25 m)"""
    g.face(p, q, T - 0.3, m([(a - 1.12, z0), (a + 1.12, z0), (a + 1.12, z1 - 0.5), (a + 0.5, z1), (a - 0.7, z1 - 0.1), (a - 1.12, z1 - 0.7)]), mat="brick", proud=-0.05)
    for f in (0.36, 0.72):
        z = z0 + (z1 - z0) * f
        g.face(p, q, T - 0.1, m([(a - 1.22, z), (a + 1.22, z), (a + 1.22, z + 0.28), (a - 1.22, z + 0.28)]), mat="plaster", proud=0.06)


BUILD = {"ULU": ulu, "K4": k4, "HHH": hhh, "K3": k3, "TUN": tun, "UCK": uck, "TAB": tab, "KIZ": kiz}


# ---------------------------------------------------------------- surface pictures
def _picture(key, path, px=1024, size=6.0):
    """PNG of coursed masonry (or plain grain) in the surface's colour, seamless, size x size metres; standard library only"""
    kind, ch, sl = PICT[key]
    rnd = random.Random(key)
    base = [int(SURF[key][1][i:i + 2], 16) for i in (0, 2, 4)]
    rows = max(1, int(round(size / ch))) if ch else 1
    cuts, tone = [], []
    for r in range(rows):
        n = max(2, int(round(size / sl))) if sl else 1
        if n % 2 and sl:
            n += 1
        o = (r % 2) * 0.5 + rnd.uniform(-0.12, 0.12)
        cuts.append(sorted(((i + o + rnd.uniform(-0.30, 0.30)) / n) % 1.0 for i in range(n)))
        tone.append([rnd.gauss(1.0, 0.025 if key == "drum" else 0.07) for _ in range(n)])
    hts = [rnd.uniform(0.72, 1.28) if ch and ch > 0.1 else 1.0 for _ in range(rows)]
    edge = [0.0]
    for q in hts:
        edge.append(edge[-1] + q / sum(hts))
    jw = 0.007 if ch and ch < 0.1 else 0.014
    raw = bytearray()
    for y in range(px):
        raw.append(0)
        v = y / float(px)
        r = min(rows - 1, bisect.bisect(edge, v) - 1)
        dy = min(v - edge[r], edge[r + 1] - v) * size
        c = cuts[r]
        for x in range(px):
            u = x / float(px)
            if kind == "wall":
                i = bisect.bisect(c, u) - 1
                a, b = c[i], c[(i + 1) % len(c)]
                f = tone[r][i]
                if min((u - a) % 1.0, (b - u) % 1.0) * size < jw or dy < jw:
                    f = 1.16
            else:
                f = 1.0
            f += rnd.uniform(-0.045, 0.045)
            raw += bytes(max(0, min(255, int(q * f))) for q in base)
    ck = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    with open(path, "wb") as fh:
        fh.write(b"\x89PNG\r\n\x1a\n" + ck(b"IHDR", struct.pack(">IIBBBBB", px, px, 8, 2, 0, 0, 0)) + ck(b"IDAT", zlib.compress(bytes(raw), 6)) + ck(b"IEND", b""))


# ---------------------------------------------------------------- Archicad
class AC(object):
    def __init__(self, port):
        self.port = port

    def raw(self, cmd, params=None, timeout=1800):
        body = {"command": cmd}
        if params is not None:
            body["parameters"] = params
        rq = urllib.request.Request("http://127.0.0.1:%d" % self.port, json.dumps(body).encode("utf-8"), {"Content-Type": "application/json"})
        r = json.loads(urllib.request.urlopen(rq, timeout=timeout).read().decode("utf-8"))
        if not r.get("succeeded"):
            raise RuntimeError("%s failed: %s" % (cmd, json.dumps(r.get("error"))[:300]))
        return r.get("result") or {}

    def t(self, cmd, params=None):
        p = {"addOnCommandId": {"commandNamespace": "TapirCommand", "commandName": cmd}}
        if params is not None:
            p["addOnCommandParameters"] = params
        r = self.raw("API.ExecuteAddOnCommand", p).get("addOnCommandResponse") or {}
        if isinstance(r, dict) and r.get("error"):
            raise RuntimeError("%s: %s" % (cmd, json.dumps(r["error"])[:300]))
        return r


def arg(k, d=None):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv and sys.argv.index(k) + 1 < len(sys.argv) else d


def main():
    port = next((int(a) for a in sys.argv[1:] if a.isdigit()), None)
    exp = arg("--expect")
    if not port or not exp:
        sys.exit("give the port and --expect PROJECTNAME")
    ac = AC(port)
    pi = ac.t("GetProjectInfo")
    nm = str(pi.get("projectName") or pi.get("projectPath") or "")
    if exp.lower() not in nm.lower():
        sys.exit("STOP: port %d has '%s' open, not '%s'" % (port, nm, exp))
    print("bergama_heritage %s on %s" % (VERSION, nm))
    keys = [k for k in (arg("--only") or ",".join(BUILD)).split(",") if k in BUILD]
    # heritage_old.json: {"ULU": {"z": floor level in project z, "delete": [guid, ...], "terrain": [mesh guid, ...]}, ...}
    cfgp = os.path.join(HERE, "heritage_old.json")
    cfg = json.load(open(cfgp, encoding="utf-8")) if os.path.isfile(cfgp) else {}
    dry = "--dry" in sys.argv
    if not dry:
        rgb = lambda h: dict(red=int(h[0:2], 16) / 255.0, green=int(h[2:4], 16) / 255.0, blue=int(h[4:6], 16) / 255.0)
        files, data = [], []
        os.makedirs(os.path.join(HERE, "pictures"), exist_ok=True)
        for k, (n, h) in SURF.items():
            d = dict(name=n, materialType="Matte", ambientReflection=70, diffuseReflection=80, specularReflection=5, transparency=0, shine=5,
                     transparencyAttenuation=0, emissionAttenuation=0, surfaceColor=rgb(h), specularColor=rgb("FFFFFF"), emissionColor=rgb("000000"))
            if k in PICT:
                f = "BGA_heritage_%s" % k
                path = os.path.join(HERE, "pictures", f + ".png")
                _picture(k, path)
                files.append(dict(inputPath=path, outputPath="BGA/%s.png" % f, type="Pict"))
                d["texture"] = dict(name=f, xSize=6.0, ySize=6.0, rotationAngle=0.0)
            data.append(d)
        r = ac.t("AddFilesToEmbeddedLibrary", {"files": files, "overwriteExisting": True})
        print("pictures: %d" % len(files), json.dumps([x for x in r.get("executionResults") or [] if not x.get("success")])[:300])
        r = ac.t("CreateSurfaces", {"overwriteExisting": True, "surfaceDataArray": data})
        print("surfaces: %d" % len(data), json.dumps([x for x in r.get("attributeIds") or [] if "error" in x])[:300])
        layer = "Heritage buildings"
        try:
            ac.t("CreateLayers", {"overwriteExisting": False, "layerDataArray": [dict(name=layer, isHidden=False, isLocked=False), dict(name=layer + " ground cut", isHidden=True, isLocked=False)]})
        except Exception as ex:
            print("layer:", ex)
    global BANK
    BANK = (cfg.get("K4") or {}).get("bank", BANK)
    for k in keys:
        g, ring, title = BUILD[k]()
        s3 = g.text()
        c = dict({"z": {"TUN": 58.88, "UCK": 58.86}[k]} if k in ("TUN", "UCK") else {}, **(cfg.get(k) or {}))      # tunnel floor: survey course at the mouth
        print("%s %s: %d bodies, %.0f KB of GDL; floor z %s; %d old element(s)" % (k, title, g.n, len(s3) / 1024.0, c.get("z"), len(c.get("delete") or [])))
        for a in ASSUMED.get(k, []):
            print("   ASSUMED:", a)
        if dry:
            continue
        if c.get("z") is None:
            print("FLAG %s: no floor level in %s, not placed" % (k, cfgp))
            continue
        gd = place(ac, k, g, "BGA Heritage %s %s" % (k, VERSION), c["z"], layer)
        if not gd:
            continue
        if g.cut and c.get("terrain"):                   # terrain meshes named in heritage_old.json
            cd = place(ac, k, g.cut, "BGA Heritage %s ground cut %s" % (k, VERSION), c["z"], layer + " ground cut")
            if cd:
                r = ac.t("CreateSolidElementLinks", {"solidLinks": [dict(targetId=dict(guid=x), operatorId=dict(guid=cd), operation="Subtraction") for x in c["terrain"]]})
                print("   ground cut:", json.dumps(r)[:200])
        old = [x for x in c.get("delete") or []]
        if old and "--keep-old" not in sys.argv:
            r = ac.t("DeleteElements", {"elements": [dict(elementId=dict(guid=x)) for x in old]})
            bad = [x for x in r.get("executionResults") or [] if not x.get("success")]
            print("   old elements deleted: %d of %d %s" % (len(old) - len(bad), len(old), json.dumps(bad[:1]) if bad else ""))
    print("not saved: check the model, then save")


def place(ac, k, g, part, z, layer):
    """makes the library part, places it at its survey place, returns its guid (None when it failed)"""
    r = ac.t("CreateLibraryParts", {"libraryParts": [dict(name=part, parentName=arg("--parent", "Model Element"), path="BGA/%s.gsm" % part,
                                                          script3D=g.text(), script2D="HOTSPOT2 0, 0\nPROJECT2 3, 270, 2\n")], "overwriteExisting": True})
    e = (r.get("libraryParts") or [None])[0]
    if not isinstance(e, dict) or e.get("error"):
        print("FLAG %s: part not made: %s" % (k, json.dumps(e)[:400]))
        return None
    r = ac.t("CreateObjects", {"objectsData": [dict(libraryPartName=part, coordinates=dict(x=g.o[0] - OFF[0], y=g.o[1] - OFF[1], z=z),
                                                    dimensions=dict(x=1.0, y=1.0, z=1.0), angle=0.0, pen=61)]})      # pen 61: grey outlines
    el = (r.get("elements") or [None])[0]
    if not isinstance(el, dict) or "elementId" not in el:
        print("FLAG %s: object not placed: %s" % (k, json.dumps(el)[:400]))
        return None
    gd = el["elementId"]["guid"]
    try:
        ac.t("SetDetailsOfElements", {"elementsWithDetails": [dict(elementId=dict(guid=gd), details=dict(layerIndex=_layer(ac, layer)))]})
    except Exception as ex:
        print("FLAG %s: layer not set: %s" % (k, ex))
    print("   placed", part, gd)
    return gd


def _layer(ac, name):
    for a in ac.t("GetAttributesByType", {"attributeType": "Layer"}).get("attributes") or []:
        a = a.get("attribute", a)
        if a.get("name") == name:
            return a.get("index")
    raise RuntimeError("layer %s not found" % name)


if __name__ == "__main__":
    main()
