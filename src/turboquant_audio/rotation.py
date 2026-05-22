"""Deterministic orthogonal rotations based on randomized Hadamard transforms."""

from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property
from math import sqrt

import numpy as np


def is_power_of_two(value: int) -> bool:
    return value > 0 and (value & (value - 1)) == 0


def _fwht_inplace(values: np.ndarray) -> None:
    """Apply an in-place Walsh-Hadamard transform to rows of a 2-D array."""
    width = values.shape[1]
    step = 1
    while step < width:
        for start in range(0, width, step * 2):
            left = values[:, start : start + step].copy()
            right = values[:, start + step : start + 2 * step].copy()
            values[:, start : start + step] = left + right
            values[:, start + step : start + 2 * step] = left - right
        step *= 2


@dataclass(frozen=True)
class RandomHadamardRotation:
    """Fast deterministic approximation to a random orthogonal rotation."""

    dimension: int
    seed: int

    def __post_init__(self) -> None:
        if not is_power_of_two(self.dimension):
            raise ValueError("block_size/dimension must be a power of two")

    @cached_property
    def signs(self) -> np.ndarray:
        rng = np.random.default_rng(self.seed)
        values = rng.choice(np.array([-1.0, 1.0], dtype=np.float32), size=self.dimension)
        return values.astype(np.float32)

    @cached_property
    def permutation(self) -> np.ndarray:
        rng = np.random.default_rng(self.seed ^ 0x9E3779B97F4A7C15)
        return rng.permutation(self.dimension)

    @cached_property
    def inverse_permutation(self) -> np.ndarray:
        inverse = np.empty(self.dimension, dtype=np.int64)
        inverse[self.permutation] = np.arange(self.dimension)
        return inverse

    def forward(self, vectors: np.ndarray) -> np.ndarray:
        rotated = np.asarray(vectors, dtype=np.float32).copy()
        rotated *= self.signs
        rotated = rotated[:, self.permutation].copy()
        _fwht_inplace(rotated)
        rotated *= 1.0 / sqrt(float(self.dimension))
        return rotated

    def inverse(self, vectors: np.ndarray) -> np.ndarray:
        restored = np.asarray(vectors, dtype=np.float32).copy()
        _fwht_inplace(restored)
        restored *= 1.0 / sqrt(float(self.dimension))
        restored = restored[:, self.inverse_permutation].copy()
        restored *= self.signs
        return restored
