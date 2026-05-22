# Reproducibility

This repository is a negative-result experiment, so the exact software context
matters. The committed benchmark manifests include input hashes, seeds, audio
metadata, and the software versions used to generate the metrics.

## Tested Environment

The committed results were generated with:

```text
Python: CPython 3.14.5
NumPy: 2.4.5
Platform: macOS-26.4.1-arm64-arm-64bit-Mach-O
Machine: arm64
```

The project pins the runtime dependency in `requirements.txt`. The package
metadata also restricts Python to the tested CPython minor line.

## Determinism

The codec is deterministic for a fixed input WAV, Python/NumPy environment,
bit width, block size, and seed.

The main sources of determinism are:

- fixed `seed` recorded in each manifest;
- deterministic `numpy.random.default_rng` usage for signs/permutations;
- deterministic Lloyd-Max codebook construction from Python's `statistics`
  normal distribution implementation;
- explicit little-endian `.tqa` storage for norms and metadata.

Exact floating-point metrics can still drift across Python/NumPy/libm versions
or CPU architectures. Recreate the tested environment when exact table values
matter.

## Commands

Create an environment:

```bash
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
```

Collect environment metadata:

```bash
PYTHONPATH=src python3 scripts/collect_environment.py
```

Regenerate the synthetic benchmark:

```bash
python3 scripts/make_test_wav.py /tmp/tqa_synthetic.wav
PYTHONPATH=src python3 scripts/benchmark_audio.py /tmp/tqa_synthetic.wav --output-dir results/synthetic --bits 4,5,6,7 --block-sizes 256,512
```

Regenerate a music benchmark with a local WAV:

```bash
PYTHONPATH=src python3 scripts/benchmark_audio.py "input.wav" --output-dir results/music_case_study --bits 4,5,6,7 --block-sizes 512
```

Do not commit input WAVs, reconstructed WAVs, or `.tqa` payloads.
