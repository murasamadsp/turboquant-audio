# TurboQuant Audio: Negative Result

Research prototype testing whether TurboQuant-style online vector quantization
is useful as a direct lossy waveform audio codec.

Short answer: **not really**. The direct waveform version is easy to implement
and compresses PCM, but it produces clearly audible quantization noise at useful
bitrates. Raising the bit depth helps, but then the codec becomes a worse
version of what real audio codecs already do with transform coding,
psychoacoustics, stereo tools, and entropy coding.

This repository is meant to be a reproducible dead-end report: if someone is
tempted to apply TurboQuant directly to audio samples, they can inspect the
code, run the benchmarks, and see why this is probably not the right path.

This repository does not claim that TurboQuant is useless in general. The
negative result is narrower: **TurboQuant applied directly to PCM waveform
blocks is not a promising production audio codec design**.

The implementation follows the MSE-oriented path from TurboQuant:

1. split PCM audio into fixed-size sample vectors;
2. store one vector norm per block;
3. normalize each block to the unit sphere;
4. apply a deterministic random-sign/permutation Hadamard rotation;
5. quantize rotated coordinates with Lloyd-Max scalar codebooks;
6. bit-pack codebook indices into a `.tqa` file;
7. decode by reversing the transform and rescaling by the stored norms.

This is a research baseline, not a production audio codec. The absence of
psychoacoustic modeling, MDCT/window overlap, entropy coding, stereo mid/side
coding, and learned perceptual losses is not incidental; it is the core reason
the experiment fails as a practical waveform codec.

## Quick Start

Create a synthetic WAV, encode it, decode it, and measure reconstruction quality:

```bash
python3 scripts/make_test_wav.py /tmp/tqa_input.wav
PYTHONPATH=src python3 -m turboquant_audio encode /tmp/tqa_input.wav /tmp/tqa_audio.tqa --bits 4 --block-size 256 --seed 13
PYTHONPATH=src python3 -m turboquant_audio decode /tmp/tqa_audio.tqa /tmp/tqa_recon.wav
PYTHONPATH=src python3 -m turboquant_audio metrics /tmp/tqa_input.wav /tmp/tqa_recon.wav
```

Inspect a compressed file:

```bash
PYTHONPATH=src python3 -m turboquant_audio info /tmp/tqa_audio.tqa
```

Run the smoke test:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
```

Print the software environment recorded by benchmark manifests:

```bash
PYTHONPATH=src python3 scripts/collect_environment.py
```

Run a reproducible benchmark against trivial uniform PCM quantization:

```bash
python3 scripts/make_test_wav.py /tmp/tqa_input.wav
PYTHONPATH=src python3 scripts/benchmark_audio.py /tmp/tqa_input.wav --output-dir results/synthetic
cat results/synthetic/metrics.md
```

By default the benchmark writes only metrics and a manifest. Use `--write-audio`
or `--keep-tqa` when you explicitly want local audio artifacts.

## Format

The `.tqa` stream is intentionally simple:

- 4-byte magic: `TQA1`
- 4-byte little-endian JSON header length
- UTF-8 JSON metadata
- float32 little-endian block norms
- LSB-first packed codebook indices

The nominal rate is approximately:

```text
bits_per_sample = bits_per_coordinate + 32 / block_size
```

plus the small file header. For 16-bit PCM, 4-bit TurboQuant with a 256-sample
block has a nominal compression ratio of about `16 / 4.125 = 3.88x`.

## Research Artifacts

- Encoder/decoder: `src/turboquant_audio`
- CLI: `PYTHONPATH=src python3 -m turboquant_audio` from checkout, or `tqa`
  after `python3 -m pip install -e .`
- Negative-result article: `paper/turboquant_audio_article.md`
- Benchmark script: `scripts/benchmark_audio.py`
- Reproducibility notes: `REPRODUCIBILITY.md`
- Smoke tests: `tests/test_codec.py`

## Current Conclusion

The result is useful, but mostly as a warning:

- TurboQuant is elegant for high-dimensional vector quantization.
- Raw waveform audio is the wrong target.
- On a real stereo music case study, waveform TurboQuant was only competitive
  with trivial uniform PCM at 4-5 bits and became worse by SNR at 6-7 bits.
- If TurboQuant belongs in audio at all, it is more likely inside a transform or
  neural latent codec, not directly on PCM samples.
- A serious next experiment would replace or augment RVQ in EnCodec/DAC-style
  latent spaces, with decoder fine-tuning. That is a different project.

See `results/synthetic/metrics.md` for a fully reproducible generated signal
and `results/music_case_study/metrics.md` for a non-redistributed music-track
case study.

No input music, reconstructed WAVs, or `.tqa` payloads are committed. The
repository keeps only code, metrics, and manifests.

For exact software versions and regeneration commands, see
`REPRODUCIBILITY.md`.

## References

- TurboQuant paper: https://arxiv.org/abs/2504.19874
- Opus specification: https://www.rfc-editor.org/info/rfc6716/
- EnCodec paper: https://arxiv.org/abs/2210.13438
- DAC paper: https://arxiv.org/abs/2306.06546
