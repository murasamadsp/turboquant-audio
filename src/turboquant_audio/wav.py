"""Minimal PCM WAV I/O using the Python standard library."""

from __future__ import annotations

import wave
from dataclasses import dataclass
from pathlib import Path

import numpy as np


@dataclass(frozen=True)
class WavData:
    samples: np.ndarray
    sample_rate: int
    sample_width: int
    channels: int


def read_wav(path: str | Path) -> WavData:
    """Read unsigned 8-bit or signed 16/24/32-bit PCM WAV into float32 samples."""
    with wave.open(str(path), "rb") as handle:
        channels = handle.getnchannels()
        sample_rate = handle.getframerate()
        sample_width = handle.getsampwidth()
        frames = handle.getnframes()
        payload = handle.readframes(frames)

    if sample_width == 1:
        values = np.frombuffer(payload, dtype=np.uint8).astype(np.float32)
        samples = (values - 128.0) / 128.0
    elif sample_width == 2:
        values = np.frombuffer(payload, dtype="<i2").astype(np.float32)
        samples = values / 32768.0
    elif sample_width == 3:
        raw = np.frombuffer(payload, dtype=np.uint8).reshape(-1, 3)
        values = (
            raw[:, 0].astype(np.int32)
            | (raw[:, 1].astype(np.int32) << 8)
            | (raw[:, 2].astype(np.int32) << 16)
        )
        values = np.where(values & 0x800000, values - 0x1000000, values)
        samples = values.astype(np.float32) / 8388608.0
    elif sample_width == 4:
        values = np.frombuffer(payload, dtype="<i4").astype(np.float32)
        samples = values / 2147483648.0
    else:
        raise ValueError(f"unsupported WAV sample width: {sample_width} bytes")

    return WavData(
        samples=samples.reshape(-1, channels).astype(np.float32),
        sample_rate=sample_rate,
        sample_width=sample_width,
        channels=channels,
    )


def write_wav(path: str | Path, samples: np.ndarray, sample_rate: int) -> None:
    """Write float samples as signed 16-bit PCM WAV."""
    data = np.asarray(samples, dtype=np.float32)
    if data.ndim == 1:
        data = data[:, None]
    clipped = np.clip(data, -1.0, 1.0 - (1.0 / 32768.0))
    pcm = np.round(clipped * 32768.0).astype("<i2")

    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(data.shape[1])
        handle.setsampwidth(2)
        handle.setframerate(sample_rate)
        handle.writeframes(pcm.tobytes())
