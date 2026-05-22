# Synthetic Benchmark

This benchmark is fully reproducible from repository code:

```bash
python3 scripts/make_test_wav.py /tmp/tqa_synthetic.wav
PYTHONPATH=src python3 scripts/benchmark_audio.py /tmp/tqa_synthetic.wav --output-dir results/synthetic --bits 4,5,6,7 --block-sizes 256,512
```

The synthetic signal is simple tonal stereo audio. It is useful for regression
testing and sanity checks, but it is not enough to judge perceptual music
quality.

The manifest includes exact software versions used for the committed metrics.
