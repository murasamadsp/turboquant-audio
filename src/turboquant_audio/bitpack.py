"""Small LSB-first bit-packing helpers for fixed-width integer indices."""

from __future__ import annotations

import numpy as np


def pack_indices(indices: np.ndarray, bits: int) -> bytes:
    """Pack unsigned integer indices into a compact byte string."""
    if bits < 1 or bits > 16:
        raise ValueError("bits must be in [1, 16]")

    flat = np.asarray(indices, dtype=np.uint32).ravel()
    limit = 1 << bits
    if flat.size and int(flat.max()) >= limit:
        raise ValueError("index value does not fit into requested bit width")

    if bits == 8:
        return flat.astype(np.uint8).tobytes()

    out = bytearray()
    accumulator = 0
    used = 0
    mask = limit - 1
    for value in flat:
        accumulator |= (int(value) & mask) << used
        used += bits
        while used >= 8:
            out.append(accumulator & 0xFF)
            accumulator >>= 8
            used -= 8
    if used:
        out.append(accumulator & 0xFF)
    return bytes(out)


def unpack_indices(payload: bytes, bits: int, count: int) -> np.ndarray:
    """Unpack fixed-width unsigned integer indices from a byte string."""
    if bits < 1 or bits > 16:
        raise ValueError("bits must be in [1, 16]")
    if count < 0:
        raise ValueError("count must be non-negative")
    if count == 0:
        return np.empty(0, dtype=np.uint16)

    if bits == 8:
        data = np.frombuffer(payload, dtype=np.uint8)
        if data.size < count:
            raise ValueError("payload ended before all indices were decoded")
        return data[:count].astype(np.uint16)

    out = np.empty(count, dtype=np.uint16)
    accumulator = 0
    available = 0
    written = 0
    mask = (1 << bits) - 1

    for byte in payload:
        accumulator |= int(byte) << available
        available += 8
        while available >= bits and written < count:
            out[written] = accumulator & mask
            accumulator >>= bits
            available -= bits
            written += 1
        if written == count:
            break

    if written != count:
        raise ValueError("payload ended before all indices were decoded")
    return out
