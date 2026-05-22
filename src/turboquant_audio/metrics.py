"""Objective reconstruction metrics for waveform experiments."""

from __future__ import annotations

from dataclasses import dataclass
from math import log10

import numpy as np


@dataclass(frozen=True)
class QualityMetrics:
    mse: float
    rmse: float
    snr_db: float
    psnr_db: float
    max_abs_error: float


def compare_audio(reference: np.ndarray, reconstructed: np.ndarray) -> QualityMetrics:
    ref = np.asarray(reference, dtype=np.float64)
    rec = np.asarray(reconstructed, dtype=np.float64)
    frames = min(ref.shape[0], rec.shape[0])
    ref = ref[:frames]
    rec = rec[:frames]
    if ref.shape != rec.shape:
        raise ValueError("audio arrays must have the same channel count")

    error = ref - rec
    mse = float(np.mean(error * error))
    rmse = float(np.sqrt(mse))
    signal_power = float(np.mean(ref * ref))
    max_abs = float(np.max(np.abs(error))) if error.size else 0.0

    snr_db = float("inf") if mse == 0.0 else 10.0 * log10(max(signal_power, 1e-30) / mse)
    psnr_db = float("inf") if mse == 0.0 else 10.0 * log10(1.0 / mse)
    return QualityMetrics(
        mse=mse,
        rmse=rmse,
        snr_db=snr_db,
        psnr_db=psnr_db,
        max_abs_error=max_abs,
    )
