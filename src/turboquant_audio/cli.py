"""Command line interface for the TurboQuant Audio prototype."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .codec import (
    CodecConfig,
    decode_audio,
    encoded_nominal_bits_per_sample,
    encode_audio,
    nominal_bits_per_sample,
    read_tqa,
    write_tqa,
)
from .metrics import compare_audio
from .wav import read_wav, write_wav


def _encode(args: argparse.Namespace) -> int:
    wav = read_wav(args.input)
    config = CodecConfig(bits=args.bits, block_size=args.block_size, seed=args.seed)
    encoded = encode_audio(wav.samples, wav.sample_rate, config, sample_width=wav.sample_width)
    write_tqa(args.output, encoded)

    input_bytes = Path(args.input).stat().st_size
    output_bytes = Path(args.output).stat().st_size
    ratio = input_bytes / output_bytes if output_bytes else 0.0
    print(f"encoded: {args.output}")
    print(f"frames={encoded.metadata['frames']} channels={encoded.metadata['channels']} sample_rate={wav.sample_rate}")
    print(f"nominal_bits_per_sample={nominal_bits_per_sample(config):.3f}")
    print(f"file_size_ratio={ratio:.3f}x")
    return 0


def _decode(args: argparse.Namespace) -> int:
    encoded = read_tqa(args.input)
    samples, sample_rate = decode_audio(encoded)
    write_wav(args.output, samples, sample_rate)
    print(f"decoded: {args.output}")
    return 0


def _info(args: argparse.Namespace) -> int:
    encoded = read_tqa(args.input)
    print(json.dumps(encoded.metadata, indent=2, sort_keys=True))
    print(f"nominal_bits_per_sample={encoded_nominal_bits_per_sample(encoded):.3f}")
    print(f"payload_bytes={Path(args.input).stat().st_size}")
    return 0


def _metrics(args: argparse.Namespace) -> int:
    reference = read_wav(args.reference)
    reconstructed = read_wav(args.reconstructed)
    if reference.sample_rate != reconstructed.sample_rate:
        raise ValueError("sample rates differ")
    result = compare_audio(reference.samples, reconstructed.samples)
    print(f"mse={result.mse:.8g}")
    print(f"rmse={result.rmse:.8g}")
    print(f"snr_db={result.snr_db:.3f}")
    print(f"psnr_db={result.psnr_db:.3f}")
    print(f"max_abs_error={result.max_abs_error:.8g}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="TurboQuant Audio research codec")
    subcommands = parser.add_subparsers(dest="command", required=True)

    encode = subcommands.add_parser("encode", help="encode PCM WAV to .tqa")
    encode.add_argument("input", help="input WAV path")
    encode.add_argument("output", help="output .tqa path")
    encode.add_argument("--bits", type=int, default=4, help="bits per rotated coordinate")
    encode.add_argument("--block-size", type=int, default=256, help="power-of-two samples per vector")
    encode.add_argument("--seed", type=int, default=0, help="rotation seed")
    encode.set_defaults(func=_encode)

    decode = subcommands.add_parser("decode", help="decode .tqa to 16-bit PCM WAV")
    decode.add_argument("input", help="input .tqa path")
    decode.add_argument("output", help="output WAV path")
    decode.set_defaults(func=_decode)

    info = subcommands.add_parser("info", help="show .tqa metadata")
    info.add_argument("input", help="input .tqa path")
    info.set_defaults(func=_info)

    metrics = subcommands.add_parser("metrics", help="compare original and reconstructed WAV files")
    metrics.add_argument("reference", help="reference WAV path")
    metrics.add_argument("reconstructed", help="reconstructed WAV path")
    metrics.set_defaults(func=_metrics)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))
