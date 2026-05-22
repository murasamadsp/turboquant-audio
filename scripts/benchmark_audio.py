#!/usr/bin/env python3
"""Benchmark waveform TurboQuant against trivial scalar PCM quantization."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from turboquant_audio.baselines import uniform_pcm_nominal_bits_per_sample, uniform_pcm_roundtrip
from turboquant_audio.codec import CodecConfig, decode_audio, encode_audio, write_tqa
from turboquant_audio.environment import collect_environment
from turboquant_audio.metrics import compare_audio
from turboquant_audio.wav import read_wav, write_wav


def _parse_int_list(raw: str) -> list[int]:
    return [int(part.strip()) for part in raw.split(",") if part.strip()]


def _metric_row(
    codec: str,
    bits: int,
    block_size: int | None,
    nominal_bits_per_sample: float,
    payload_bytes: int | None,
    input_bytes: int,
    metrics,
) -> dict[str, str | int | float]:
    ratio = "" if payload_bytes is None else input_bytes / payload_bytes
    return {
        "codec": codec,
        "bits": bits,
        "block_size": "" if block_size is None else block_size,
        "nominal_bits_per_sample": round(nominal_bits_per_sample, 6),
        "payload_bytes": "" if payload_bytes is None else payload_bytes,
        "file_size_ratio_vs_input": "" if ratio == "" else round(float(ratio), 6),
        "mse": round(metrics.mse, 10),
        "rmse": round(metrics.rmse, 8),
        "snr_db": round(metrics.snr_db, 3),
        "psnr_db": round(metrics.psnr_db, 3),
        "max_abs_error": round(metrics.max_abs_error, 8),
    }


def _write_markdown(path: Path, input_path: Path, rows: list[dict[str, str | int | float]]) -> None:
    header = [
        "codec",
        "bits",
        "block_size",
        "nominal_bits_per_sample",
        "payload_bytes",
        "file_size_ratio_vs_input",
        "snr_db",
        "psnr_db",
        "rmse",
    ]
    lines = [
        "# Benchmark Results",
        "",
        f"Input: `{input_path.name}`",
        "",
        "These numbers are objective reconstruction metrics only. They do not",
        "replace listening tests, but they are enough to catch obviously weak",
        "waveform quantizers.",
        "",
        "|" + "|".join(header) + "|",
        "|" + "|".join(["---"] * len(header)) + "|",
    ]
    for row in rows:
        lines.append("|" + "|".join(str(row[column]) for column in header) + "|")
    lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="input PCM WAV")
    parser.add_argument("--output-dir", default="results/benchmark_run", help="where to write artifacts")
    parser.add_argument("--bits", default="4,5,6,7", help="comma-separated bit widths")
    parser.add_argument("--block-sizes", default="256,512", help="comma-separated TurboQuant block sizes")
    parser.add_argument("--seed", type=int, default=13)
    parser.add_argument("--write-audio", action="store_true", help="also write reconstructed WAV files")
    parser.add_argument("--keep-tqa", action="store_true", help="keep intermediate .tqa payloads")
    args = parser.parse_args()

    input_path = Path(args.input)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    wav = read_wav(input_path)
    input_bytes = input_path.stat().st_size
    bits_values = _parse_int_list(args.bits)
    block_sizes = _parse_int_list(args.block_sizes)
    input_sha256 = hashlib.sha256(input_path.read_bytes()).hexdigest()

    rows: list[dict[str, str | int | float]] = []
    manifest = {
        "input_name": input_path.name,
        "input_sha256": input_sha256,
        "sample_rate": wav.sample_rate,
        "sample_width": wav.sample_width,
        "channels": wav.channels,
        "frames": int(wav.samples.shape[0]),
        "input_bytes": input_bytes,
        "seed": args.seed,
        "software": collect_environment(),
        "parameters": {
            "bits": bits_values,
            "block_sizes": block_sizes,
        },
    }

    for bits in bits_values:
        scalar_recon = uniform_pcm_roundtrip(wav.samples, bits)
        scalar_metrics = compare_audio(wav.samples, scalar_recon)
        rows.append(
            _metric_row(
                "uniform_pcm",
                bits,
                None,
                uniform_pcm_nominal_bits_per_sample(bits),
                (wav.samples.size * bits + 7) // 8,
                input_bytes,
                scalar_metrics,
            )
        )
        if args.write_audio:
            write_wav(output_dir / f"uniform_pcm_b{bits}.wav", scalar_recon, wav.sample_rate)

        for block_size in block_sizes:
            config = CodecConfig(bits=bits, block_size=block_size, seed=args.seed)
            encoded = encode_audio(wav.samples, wav.sample_rate, config, sample_width=wav.sample_width)
            tqa_path = output_dir / f"turboquant_b{bits}_d{block_size}.tqa"
            write_tqa(tqa_path, encoded)
            payload_bytes = tqa_path.stat().st_size
            decoded, _ = decode_audio(encoded)
            tqa_metrics = compare_audio(wav.samples, decoded)
            rows.append(
                _metric_row(
                    "turboquant_waveform",
                    bits,
                    block_size,
                    float(bits) + 32.0 / float(block_size),
                    payload_bytes,
                    input_bytes,
                    tqa_metrics,
                )
            )
            if not args.keep_tqa:
                tqa_path.unlink()
            if args.write_audio:
                write_wav(output_dir / f"turboquant_b{bits}_d{block_size}.wav", decoded, wav.sample_rate)

    csv_path = output_dir / "metrics.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    _write_markdown(output_dir / "metrics.md", input_path, rows)
    (output_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print(f"wrote {csv_path}")
    print(f"wrote {output_dir / 'metrics.md'}")
    print(f"wrote {output_dir / 'manifest.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
