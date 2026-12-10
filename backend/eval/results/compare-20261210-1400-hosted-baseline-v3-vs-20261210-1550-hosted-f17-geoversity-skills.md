# Compare 20261210-1400-hosted-baseline-v3 (A) vs 20261210-1550-hosted-f17-geoversity-skills (B)

| | A | B |
|---|---|---|
| suite | None | None |
| provider | hosted | hosted |
| model | UTM | UTM |
| repeats | 5 | 5 |
| cases | 50 | 50 |
| git | c841fd5+dirty | a1bad63+dirty |
| cases_sha | 2fb85cabd64c | 2fb85cabd64c |
| courses_sha | f8f652f7d292 | 82c6d3ea63ec |

**Warnings:** `courses_sha` differs: f8f652f7d292 vs 82c6d3ea63ec. Differences may come from the data, not from the change under test.

Paired two-level bootstrap over cases and repeats, 2000 samples, 95% interval for B - A. Each case weighs the same.

| metric | A | B | B - A | 95% CI | verdict |
|---|---|---|---|---|---|
| valid profile rate | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| retries per request | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| current skills precision | 0.748 | 0.727 | -0.021 | [-0.060, +0.015] | no detectable change |
| current skills recall | 0.859 | 0.864 | +0.005 | [-0.045, +0.051] | no detectable change |
| target skills precision | 0.417 | 0.410 | -0.007 | [-0.044, +0.027] | no detectable change |
| target skills recall | 0.594 | 0.598 | +0.004 | [-0.036, +0.046] | no detectable change |
| hit rate@k | 0.413 | 0.391 | -0.022 | [-0.102, +0.071] | no detectable change |
| path precision (acceptable / path) | 0.153 | 0.148 | -0.006 | [-0.041, +0.030] | no detectable change |
| target coverage (builder) | 0.835 | 0.837 | +0.002 | [-0.033, +0.038] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.004 | 0.008 | +0.004 | [-0.008, +0.020] | no detectable change |
| path length | 3.324 | 3.440 | +0.116 | [-0.144, +0.388] | no detectable change |
| LLM latency per request (s) | 1.579 | 1.650 | +0.071 | [-0.038, +0.148] | no detectable change |
| total latency per request (s) | 6.730 | 30.518 | +23.788 | [+0.568, +90.763] | worse |
| prompt tokens per request | 343.860 | 343.860 | +0.000 | [+0.000, +0.000] | no detectable change |
| completion tokens per request | 143.732 | 144.448 | +0.716 | [-2.708, +3.944] | no detectable change |
