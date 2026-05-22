from __future__ import annotations

import tempfile
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from turboquant_audio.codec import CodecConfig, decode_audio, encode_audio, read_tqa, write_tqa
from turboquant_audio.metrics import compare_audio


class CodecRoundTripTest(unittest.TestCase):
    def test_round_trip_synthetic_audio(self) -> None:
        sample_rate = 16_000
        t = np.arange(sample_rate, dtype=np.float32) / sample_rate
        left = 0.45 * np.sin(2.0 * np.pi * 440.0 * t)
        right = 0.35 * np.sin(2.0 * np.pi * 660.0 * t + 0.3)
        samples = np.column_stack([left, right]).astype(np.float32)

        config = CodecConfig(bits=4, block_size=256, seed=123)
        encoded = encode_audio(samples, sample_rate, config)
        reconstructed, decoded_rate = decode_audio(encoded)
        metrics = compare_audio(samples, reconstructed)

        self.assertEqual(decoded_rate, sample_rate)
        self.assertEqual(reconstructed.shape, samples.shape)
        self.assertGreater(metrics.snr_db, 15.0)

    def test_file_round_trip(self) -> None:
        samples = np.zeros((300, 1), dtype=np.float32)
        samples[32:192, 0] = 0.25
        encoded = encode_audio(samples, 8_000, CodecConfig(bits=3, block_size=64, seed=7))

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample.tqa"
            write_tqa(path, encoded)
            loaded = read_tqa(path)
            reconstructed, sample_rate = decode_audio(loaded)

        self.assertEqual(sample_rate, 8_000)
        self.assertEqual(reconstructed.shape, samples.shape)
        self.assertLess(compare_audio(samples, reconstructed).mse, 0.01)


if __name__ == "__main__":
    unittest.main()
