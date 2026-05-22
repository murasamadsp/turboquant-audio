# Benchmark Results

Input: `tqa_synthetic.wav`

These numbers are objective reconstruction metrics only. They do not
replace listening tests, but they are enough to catch obviously weak
waveform quantizers.

|codec|bits|block_size|nominal_bits_per_sample|payload_bytes|file_size_ratio_vs_input|snr_db|psnr_db|rmse|
|---|---|---|---|---|---|---|---|---|
|uniform_pcm|4||4.0|32000|4.001375|14.479|28.405|0.03799748|
|turboquant_waveform|4|256|4.125|33287|3.846667|20.092|34.018|0.01991049|
|turboquant_waveform|4|512|4.0625|33047|3.874603|20.327|34.253|0.01937977|
|uniform_pcm|5||5.0|40000|3.2011|20.642|34.568|0.01868878|
|turboquant_waveform|5|256|5.125|41287|3.101315|25.329|39.255|0.01089504|
|turboquant_waveform|5|512|5.0625|41111|3.114592|25.814|39.74|0.01030417|
|uniform_pcm|6||6.0|48000|2.667583|26.833|40.759|0.00916275|
|turboquant_waveform|6|256|6.125|49287|2.597926|29.461|43.387|0.00677116|
|turboquant_waveform|6|512|6.0625|49175|2.603843|30.186|44.112|0.00622853|
|uniform_pcm|7||7.0|56000|2.2865|32.926|46.852|0.00454376|
|turboquant_waveform|7|256|7.125|57287|2.235132|33.461|47.387|0.00427211|
|turboquant_waveform|7|512|7.0625|57239|2.237006|34.168|48.094|0.00393841|
