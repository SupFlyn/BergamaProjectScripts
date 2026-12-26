"""two-way Fourier transforms of numpy, shared out over the processor cores"""
from concurrent.futures import ThreadPoolExecutor
import numpy as np

_P = {}


def _run(f, a, ax, workers, shape, typ, **k):
    P = _P.setdefault(workers, ThreadPoolExecutor(workers))
    o, n = np.empty(shape, typ), shape[1 - ax]

    def part(i):
        s = slice(i * n // workers, (i + 1) * n // workers)
        s = (s, slice(None)) if ax == 1 else (slice(None), s)
        o[s] = f(a[s], axis=ax, **k)
    list(P.map(part, range(workers)))
    return o


def rfft2(a, workers=1):
    h, w = a.shape
    return _run(np.fft.fft, _run(np.fft.rfft, a, 1, workers, (h, w // 2 + 1), np.complex128), 0, workers, (h, w // 2 + 1), np.complex128)


def irfft2(a, s, workers=1):
    h, w = s
    return _run(np.fft.irfft, _run(np.fft.ifft, a, 0, workers, a.shape, np.complex128), 1, workers, (h, w), np.float64, n=w)


def fft2(a, workers=1):
    return _run(np.fft.fft, _run(np.fft.fft, a, 1, workers, a.shape, np.complex128), 0, workers, a.shape, np.complex128)


def ifft2(a, workers=1):
    return _run(np.fft.ifft, _run(np.fft.ifft, a, 1, workers, a.shape, np.complex128), 0, workers, a.shape, np.complex128)
