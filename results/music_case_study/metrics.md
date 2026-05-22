# Benchmark Results

Input: `Teminite - Sail Away.wav`

These numbers are objective reconstruction metrics only. They do not
replace listening tests, but they are enough to catch obviously weak
waveform quantizers.

|codec|bits|block_size|nominal_bits_per_sample|payload_bytes|file_size_ratio_vs_input|snr_db|psnr_db|rmse|
|---|---|---|---|---|---|---|---|---|
|uniform_pcm|4||4.0|11339213|6.000013|18.838|28.118|0.03927255|
|turboquant_waveform|4|512|4.0625|11516735|5.907527|20.208|29.488|0.0335415|
|uniform_pcm|5||5.0|14174017|4.80001|25.167|34.447|0.01895157|
|turboquant_waveform|5|512|5.0625|14351551|4.740632|25.545|34.825|0.01814521|
|uniform_pcm|6||6.0|17008820|4.000008|31.346|40.626|0.00930463|
|turboquant_waveform|6|512|6.0625|17186367|3.958686|29.904|39.185|0.0109842|
|uniform_pcm|7||7.0|19843623|3.428579|37.454|46.734|0.00460552|
|turboquant_waveform|7|512|7.0625|20021183|3.398172|33.929|43.21|0.00691068|
