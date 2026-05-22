# Music Case Study

This benchmark was run on a local 44.1 kHz stereo 24-bit PCM music WAV. The
input audio and reconstructed audio are not redistributed in this repository.
Only objective metrics and a manifest are stored.

Reproduce with an equivalent local input:

```bash
PYTHONPATH=src python3 scripts/benchmark_audio.py "input.wav" --output-dir results/music_case_study --bits 4,5,6,7 --block-sizes 512
```

This case study is the main reason for the negative conclusion: waveform
TurboQuant is not clearly better than trivial uniform PCM on realistic music,
and it remains far from a production audio codec because it has no perceptual
model.

The manifest includes exact software versions used for the committed metrics.
