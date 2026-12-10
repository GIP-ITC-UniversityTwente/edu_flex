# Compare 20261210-1550-hosted-f17-geoversity-skills (A) vs 20261210-1807-hosted-f6-temperature-v4 (B)

| | A | B |
|---|---|---|
| suite | None | None |
| provider | hosted | hosted |
| model | UTM | UTM |
| repeats | 5 | 5 |
| cases | 50 | 50 |
| git | a1bad63+dirty | a1bad63+dirty |
| cases_sha | 2fb85cabd64c | 2fb85cabd64c |
| courses_sha | 82c6d3ea63ec | 82c6d3ea63ec |

Paired two-level bootstrap over cases and repeats, 2000 samples, 95% interval for B - A. Each case weighs the same.

| metric | A | B | B - A | 95% CI | verdict |
|---|---|---|---|---|---|
| valid profile rate | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| retries per request | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| current skills precision | 0.727 | 0.767 | +0.040 | [+0.002, +0.081] | better |
| current skills recall | 0.864 | 0.893 | +0.029 | [-0.022, +0.089] | no detectable change |
| target skills precision | 0.410 | 0.432 | +0.022 | [-0.018, +0.060] | no detectable change |
| target skills recall | 0.598 | 0.649 | +0.051 | [+0.011, +0.093] | better |
| hit rate@k | 0.391 | 0.396 | +0.004 | [-0.053, +0.067] | no detectable change |
| path precision (acceptable / path) | 0.144 | 0.144 | +0.000 | [-0.030, +0.037] | no detectable change |
| target coverage (builder) | 0.837 | 0.888 | +0.052 | [+0.019, +0.087] | better |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.008 | 0.004 | -0.004 | [-0.020, +0.008] | no detectable change |
| path length | 3.440 | 3.472 | +0.032 | [-0.212, +0.300] | no detectable change |
| LLM latency per request (s) | 1.650 | 1.566 | -0.084 | [-0.143, -0.033] | better |
| total latency per request (s) | 30.518 | 5.731 | -24.787 | [-89.479, -1.540] | better |
| prompt tokens per request | 343.860 | 343.860 | +0.000 | [+0.000, +0.000] | no detectable change |
| completion tokens per request | 144.448 | 140.748 | -3.700 | [-6.792, -0.424] | better |
