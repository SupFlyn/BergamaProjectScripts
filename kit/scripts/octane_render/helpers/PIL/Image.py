"""open, fromarray, convert, resize, getchannel, save: same results as Pillow for our scripts"""
import numpy as np
import OpenImageIO as oiio

MAX_IMAGE_PIXELS = None
BOX, BILINEAR, LANCZOS = 4, 2, 1


class Img:
    def __init__(self, a):
        self.a = a
        self.height, self.width = a.shape[:2]
        self.size = (self.width, self.height)
        self.mode = "F" if a.dtype == np.float32 else {1: "L", 3: "RGB", 4: "RGBA"}[1 if a.ndim == 2 else a.shape[2]]

    def __array__(self, dtype=None, copy=None):
        return self.a if dtype is None else self.a.astype(dtype)

    def convert(self, m):
        if m == self.mode:
            return self
        a = self.a if self.a.ndim == 3 else np.repeat(self.a[..., None], 3, 2)
        if m == "RGB":
            return Img(a[..., :3])
        if m == "RGBA":
            return Img(a if a.shape[2] == 4 else np.concatenate([a, np.full_like(a[..., :1], 255)], 2))
        if m == "L":
            q = a[..., :3].astype(np.uint32)
            return Img(((q[..., 0] * 19595 + q[..., 1] * 38470 + q[..., 2] * 7471 + 0x8000) >> 16).astype(np.uint8))
        raise ValueError(m)

    def getchannel(self, c):
        return Img(self.a if self.a.ndim == 2 else self.a[..., "RGBA".index(c)])

    def resize(self, size, f=BOX):
        a = self.a
        for ax, n in ((0, size[1]), (1, size[0])):
            if a.shape[ax] != n:
                a = _scale(a, ax, n, f)
        if self.a.dtype == np.uint8 and a.dtype != np.uint8:
            a = np.clip(a + .5, 0, 255).astype(np.uint8)
        return Img(a)

    def save(self, path, **k):
        a = self.a if self.a.ndim == 3 else self.a[..., None]
        s = oiio.ImageSpec(self.width, self.height, a.shape[2], oiio.UINT8)
        if "quality" in k:
            s.attribute("Compression", "jpeg:%d" % k["quality"])
        if "compress_level" in k:
            s.attribute("png:compressionLevel", k["compress_level"])
        o = oiio.ImageOutput.create(str(path))
        if not o or not o.open(str(path), s) or not o.write_image(np.ascontiguousarray(a)):
            raise OSError("cannot write %s: %s" % (path, o.geterror() if o else oiio.geterror()))
        o.close()


def _scale(a, ax, n, f):
    """weights as Pillow: filter widened by the ratio when it gets smaller"""
    m, a = a.shape[ax], np.moveaxis(a, ax, 0)
    r = m / n
    if f == BOX and m % n == 0:
        k = int(r)
        o = np.zeros((n,) + a.shape[1:], np.float32)
        for i in range(k):
            o += a[i::k]
        return np.moveaxis(o / k, 0, ax)
    s = max(r, 1.0)
    sup = {BOX: .5, BILINEAR: 1.0, LANCZOS: 3.0}[f] * s
    o = np.empty((n,) + a.shape[1:], np.float32)
    for i in range(n):
        c = (i + .5) * r
        lo, hi = max(int(c - sup + .5), 0), min(int(c + sup + .5), m)
        x = (np.arange(lo, hi) + .5 - c) / s
        w = ((x > -.5) & (x <= .5)) * 1.0 if f == BOX else np.maximum(1 - abs(x), 0) if f == BILINEAR else np.where(abs(x) < 3, np.sinc(x) * np.sinc(x / 3), 0)
        o[i] = np.tensordot((w / w.sum()).astype(np.float32), a[lo:hi].astype(np.float32), 1)
    return np.moveaxis(o, 0, ax)


def open(path):
    f = oiio.ImageInput.open(str(path), _raw())
    if not f:
        raise OSError("cannot read %s: %s" % (path, oiio.geterror()))
    a = f.read_image(oiio.UINT8)
    f.close()
    a = np.asarray(a)
    a = a[..., 0] if a.ndim == 3 and a.shape[2] in (1, 2) else a
    return Img(a)


def _raw():
    s = oiio.ImageSpec()
    s.attribute("oiio:UnassociatedAlpha", 1)                # leaf pictures: colours as they are in the file
    return s


def fromarray(a, mode=None):
    a = np.asarray(a)
    return Img(np.ascontiguousarray(a if a.dtype == np.uint8 else a.astype(np.float32)))
