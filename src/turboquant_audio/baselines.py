"""Simple non-TurboQuant baselines for negative-result experiments."""

from __future__ import annotations

import numpy as np


def uniform_pcm_roundtrip(samples: np.ndarray, bits: int) -> np.ndarray:
    """Quantize float PCM samples uniformly and immediately reconstruct them.

    This baseline is intentionally plain: no prediction, transform, masking,
    dithering, entropy coding, or stereo tools. It is useful as a sanity check:
    a proposed waveform quantizer should clear this bar before it is worth
    comparing against real audio codecs.
    """
    if bits < 1 or bits > 16:
        raise ValueError("bits must be in [1, 16]")

    data = np.asarray(samples, dtype=np.float32)
    levels = (1 << bits) - 1
    clipped = np.clip(data, -1.0, 1.0)
    quantized = np.round((clipped + 1.0) * 0.5 * levels)
    reconstructed = (quantized / levels) * 2.0 - 1.0
    return reconstructed.astype(np.float32)


def uniform_pcm_nominal_bits_per_sample(bits: int) -> float:
    if bits < 1 or bits > 16:
        raise ValueError("bits must be in [1, 16]")
    return float(bits)
