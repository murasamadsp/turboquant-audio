#!/usr/bin/env python3
"""Generate a small synthetic test WAV for codec smoke tests."""

from __future__ import annotations

import argparse
import sys
from math import pi
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from turboquant_audio.wav import write_wav


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("output")
    parser.add_argument("--seconds", type=float, default=2.0)
    parser.add_argument("--sample-rate", type=int, default=16_000)
    args = parser.parse_args()

    t = np.arange(int(args.seconds * args.sample_rate), dtype=np.float32) / args.sample_rate
    tone = 0.42 * np.sin(2.0 * pi * 440.0 * t)
    overtone = 0.16 * np.sin(2.0 * pi * 1320.0 * t + 0.2)
    chirp = 0.10 * np.sin(2.0 * pi * (180.0 + 900.0 * t / max(args.seconds, 1e-6)) * t)
    envelope = np.linspace(0.2, 1.0, t.size, dtype=np.float32)
    mono = (tone + overtone + chirp) * envelope
    stereo = np.column_stack([mono, np.roll(mono, 37) * 0.92]).astype(np.float32)
    write_wav(args.output, stereo, args.sample_rate)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
