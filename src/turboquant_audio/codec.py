"""TurboQuant-style block codec for PCM audio arrays."""

from __future__ import annotations

import json
import struct
from dataclasses import asdict, dataclass
from math import ceil
from pathlib import Path
from typing import Any

import numpy as np

from .bitpack import pack_indices, unpack_indices
from .codebook import turboquant_codebook
from .rotation import RandomHadamardRotation, is_power_of_two

MAGIC = b"TQA1"
HEADER_STRUCT = struct.Struct("<4sI")


@dataclass(frozen=True)
class CodecConfig:
    bits: int = 4
    block_size: int = 256
    seed: int = 0

    def validate(self) -> None:
        if self.bits < 1 or self.bits > 8:
            raise ValueError("bits must be in [1, 8]")
        if not is_power_of_two(self.block_size):
            raise ValueError("block_size must be a power of two")
        if self.block_size < 16:
            raise ValueError("block_size must be at least 16")


@dataclass
class EncodedAudio:
    metadata: dict[str, Any]
    norms: np.ndarray
    packed_indices: bytes


def _blocks_from_audio(samples: np.ndarray, block_size: int) -> tuple[np.ndarray, int]:
    data = np.asarray(samples, dtype=np.float32)
    if data.ndim == 1:
        data = data[:, None]
    frames, channels = data.shape
    padded_frames = int(ceil(frames / block_size) * block_size)
    padded = np.zeros((padded_frames, channels), dtype=np.float32)
    padded[:frames] = data
    blocks = padded.T.reshape(-1, block_size)
    return blocks, padded_frames


def _audio_from_blocks(
    blocks: np.ndarray,
    frames: int,
    channels: int,
    padded_frames: int,
    block_size: int,
) -> np.ndarray:
    expected_blocks = channels * (padded_frames // block_size)
    if blocks.shape != (expected_blocks, block_size):
        raise ValueError("decoded block matrix has an unexpected shape")
    padded = blocks.reshape(channels, padded_frames).T
    return padded[:frames].astype(np.float32)


def encode_audio(
    samples: np.ndarray,
    sample_rate: int,
    config: CodecConfig,
    sample_width: int = 2,
) -> EncodedAudio:
    """Encode a float PCM array into an in-memory TurboQuant Audio payload."""
    config.validate()
    data = np.asarray(samples, dtype=np.float32)
    if data.ndim == 1:
        data = data[:, None]
    if data.ndim != 2:
        raise ValueError("samples must be a 1-D mono or 2-D frame/channel array")

    frames, channels = data.shape
    blocks, padded_frames = _blocks_from_audio(data, config.block_size)
    norms = np.linalg.norm(blocks, axis=1).astype(np.float32)
    normalized = np.zeros_like(blocks, dtype=np.float32)
    nonzero = norms > 1e-12
    normalized[nonzero] = blocks[nonzero] / norms[nonzero, None]

    rotation = RandomHadamardRotation(config.block_size, config.seed)
    rotated = rotation.forward(normalized)
    centers, boundaries = turboquant_codebook(config.bits, config.block_size)
    indices = np.searchsorted(boundaries, rotated, side="left").astype(np.uint16)

    metadata: dict[str, Any] = {
        "version": 1,
        "codec": "turboquant-audio-mse-hadamard",
        "sample_rate": int(sample_rate),
        "sample_width": int(sample_width),
        "channels": int(channels),
        "frames": int(frames),
        "padded_frames": int(padded_frames),
        "block_size": int(config.block_size),
        "bits": int(config.bits),
        "seed": int(config.seed),
        "num_vectors": int(blocks.shape[0]),
        "norm_dtype": "float32-le",
        "index_order": "channel-major-blocks",
        "packing": "lsb-first",
    }
    return EncodedAudio(
        metadata=metadata,
        norms=norms.astype("<f4", copy=False),
        packed_indices=pack_indices(indices, config.bits),
    )


def decode_audio(encoded: EncodedAudio) -> tuple[np.ndarray, int]:
    """Decode an in-memory TurboQuant Audio payload into float PCM samples."""
    meta = encoded.metadata
    block_size = int(meta["block_size"])
    bits = int(meta["bits"])
    frames = int(meta["frames"])
    channels = int(meta["channels"])
    padded_frames = int(meta["padded_frames"])
    seed = int(meta["seed"])
    num_vectors = int(meta["num_vectors"])

    if num_vectors != channels * (padded_frames // block_size):
        raise ValueError("metadata has inconsistent vector count")

    total_indices = num_vectors * block_size
    indices = unpack_indices(encoded.packed_indices, bits, total_indices).reshape(num_vectors, block_size)
    centers, _ = turboquant_codebook(bits, block_size)
    rotated = centers[indices]

    rotation = RandomHadamardRotation(block_size, seed)
    normalized = rotation.inverse(rotated)
    norms = np.asarray(encoded.norms, dtype=np.float32)
    if norms.size != num_vectors:
        raise ValueError("norm count does not match metadata")
    blocks = normalized * norms[:, None]
    return (
        _audio_from_blocks(blocks, frames, channels, padded_frames, block_size),
        int(meta["sample_rate"]),
    )


def write_tqa(path: str | Path, encoded: EncodedAudio) -> None:
    """Write an encoded payload to disk."""
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    header = json.dumps(encoded.metadata, sort_keys=True, separators=(",", ":")).encode("utf-8")
    norms = np.asarray(encoded.norms, dtype="<f4")
    with output_path.open("wb") as handle:
        handle.write(HEADER_STRUCT.pack(MAGIC, len(header)))
        handle.write(header)
        handle.write(norms.tobytes())
        handle.write(encoded.packed_indices)


def read_tqa(path: str | Path) -> EncodedAudio:
    """Read an encoded payload from disk."""
    payload = Path(path).read_bytes()
    if len(payload) < HEADER_STRUCT.size:
        raise ValueError("file is too small to be a TQA stream")

    magic, header_len = HEADER_STRUCT.unpack(payload[: HEADER_STRUCT.size])
    if magic != MAGIC:
        raise ValueError("bad TQA magic")

    header_start = HEADER_STRUCT.size
    header_end = header_start + header_len
    if len(payload) < header_end:
        raise ValueError("file ended before JSON header")
    metadata = json.loads(payload[header_start:header_end].decode("utf-8"))
    if metadata.get("version") != 1:
        raise ValueError("unsupported TQA version")
    if metadata.get("codec") != "turboquant-audio-mse-hadamard":
        raise ValueError("unsupported TQA codec")
    num_vectors = int(metadata["num_vectors"])
    norms_bytes = num_vectors * 4
    norms_start = header_end
    norms_end = norms_start + norms_bytes
    if len(payload) < norms_end:
        raise ValueError("file ended before norm table")
    norms = np.frombuffer(payload[norms_start:norms_end], dtype="<f4").copy()
    packed_indices = payload[norms_end:]
    return EncodedAudio(metadata=metadata, norms=norms, packed_indices=packed_indices)


def nominal_bits_per_sample(config: CodecConfig) -> float:
    return float(config.bits) + 32.0 / float(config.block_size)


def encoded_nominal_bits_per_sample(encoded: EncodedAudio) -> float:
    meta = encoded.metadata
    return float(meta["bits"]) + 32.0 / float(meta["block_size"])


def metadata_from_config(config: CodecConfig) -> dict[str, int]:
    return asdict(config)
