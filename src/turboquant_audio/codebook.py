"""Lloyd-Max scalar codebooks used by the TurboQuant audio prototype."""

from __future__ import annotations

from functools import lru_cache
from math import exp, isinf, pi, sqrt
from statistics import NormalDist

import numpy as np

_NORMAL = NormalDist()
_SQRT_2PI = sqrt(2.0 * pi)


def _normal_pdf(x: float) -> float:
    if isinf(x):
        return 0.0
    return exp(-0.5 * x * x) / _SQRT_2PI


@lru_cache(maxsize=32)
def gaussian_lloyd_max(bits: int, iterations: int = 100, tol: float = 1e-12) -> np.ndarray:
    """Return Lloyd-Max centroids for a standard normal source."""
    if bits < 1 or bits > 8:
        raise ValueError("bits must be in [1, 8]")

    levels = 1 << bits
    probabilities = (np.arange(levels, dtype=np.float64) + 0.5) / levels
    centers = np.array([_NORMAL.inv_cdf(float(p)) for p in probabilities], dtype=np.float64)

    for _ in range(iterations):
        boundaries = np.empty(levels + 1, dtype=np.float64)
        boundaries[0] = -np.inf
        boundaries[-1] = np.inf
        boundaries[1:-1] = 0.5 * (centers[:-1] + centers[1:])

        updated = np.empty_like(centers)
        for index in range(levels):
            left = float(boundaries[index])
            right = float(boundaries[index + 1])
            probability = _NORMAL.cdf(right) - _NORMAL.cdf(left)
            if probability <= 1e-15:
                updated[index] = centers[index]
            else:
                updated[index] = (_normal_pdf(left) - _normal_pdf(right)) / probability

        if float(np.max(np.abs(updated - centers))) < tol:
            centers = updated
            break
        centers = updated

    return centers


def turboquant_codebook(bits: int, dimension: int) -> tuple[np.ndarray, np.ndarray]:
    """Return coordinate centroids and decision boundaries for unit-sphere blocks.

    After a random orthogonal rotation, a coordinate of a unit vector in high
    dimension is well approximated by N(0, 1 / dimension). The paper derives the
    exact beta law; this prototype uses the high-dimensional Gaussian limit.
    """
    if dimension <= 1:
        raise ValueError("dimension must be greater than 1")
    centers = gaussian_lloyd_max(bits) / sqrt(float(dimension))
    boundaries = 0.5 * (centers[:-1] + centers[1:])
    return centers.astype(np.float32), boundaries.astype(np.float32)
