# Compare 20261210-1400-hosted-baseline-v3 (A) vs 20261210-1513-hosted-f6-temperature (B)

| | A | B |
|---|---|---|
| suite | None | None |
| provider | hosted | hosted |
| model | UTM | UTM |
| repeats | 5 | 5 |
| cases | 50 | 50 |
| git | c841fd5+dirty | f5e2d67+dirty |
| cases_sha | 2fb85cabd64c | 2fb85cabd64c |
| courses_sha | f8f652f7d292 | f8f652f7d292 |

Paired two-level bootstrap over cases and repeats, 10000 samples, 95% interval for B - A. Each case weighs the same.

| metric | A | B | B - A | 95% CI | verdict |
|---|---|---|---|---|---|
| valid profile rate | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| retries per request | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| current skills precision | 0.748 | 0.756 | +0.009 | [-0.024, +0.041] | no detectable change |
| current skills recall | 0.859 | 0.889 | +0.030 | [-0.011, +0.075] | no detectable change |
| target skills precision | 0.417 | 0.426 | +0.009 | [-0.030, +0.045] | no detectable change |
| target skills recall | 0.594 | 0.649 | +0.055 | [+0.016, +0.097] | better |
| hit rate@k | 0.413 | 0.360 | -0.053 | [-0.133, +0.027] | no detectable change |
| path precision (acceptable / path) | 0.153 | 0.137 | -0.016 | [-0.044, +0.011] | no detectable change |
| target coverage (builder) | 0.835 | 0.859 | +0.024 | [-0.005, +0.055] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.004 | 0.016 | +0.012 | [+0.000, +0.044] | no detectable change |
| path length | 3.324 | 3.436 | +0.112 | [-0.108, +0.360] | no detectable change |
| LLM latency per request (s) | 1.579 | 1.630 | +0.051 | [-0.051, +0.109] | no detectable change |
| total latency per request (s) | 6.730 | 7.187 | +0.457 | [+0.228, +0.690] | worse |
| prompt tokens per request | 343.860 | 343.860 | +0.000 | [+0.000, +0.000] | no detectable change |
| completion tokens per request | 143.732 | 142.024 | -1.708 | [-4.760, +1.312] | no detectable change |
