# Compare 20261210-1237-hosted-baseline (A) vs 20261210-1315-hosted-baseline-v1 (B)

| | A | B |
|---|---|---|
| provider | hosted | hosted |
| model | UTM | UTM |
| repeats | 3 | 3 |
| cases | 10 | 10 |
| git | 3d07814+dirty | 3d07814+dirty |
| cases_sha | d275a2c2a4a0 | dfd76c6c62fd |
| courses_sha | f8f652f7d292 | f8f652f7d292 |

**Warnings:** `cases_sha` differs: d275a2c2a4a0 vs dfd76c6c62fd. Differences may come from the data, not from the change under test.

Paired two-level bootstrap over cases and repeats, 5000 samples, 95% interval for B - A. Each case weighs the same.

| metric | A | B | B - A | 95% CI | verdict |
|---|---|---|---|---|---|
| valid profile rate | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| retries per request | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| current skills precision | 0.942 | 0.873 | -0.068 | [-0.193, +0.027] | no detectable change |
| current skills recall | 0.917 | 0.925 | +0.008 | [-0.067, +0.075] | no detectable change |
| target skills precision | 0.490 | 0.435 | -0.055 | [-0.177, +0.036] | no detectable change |
| target skills recall | 0.681 | 0.649 | -0.032 | [-0.125, +0.043] | no detectable change |
| hit rate@k | 0.370 | 0.259 | -0.111 | [-0.296, +0.000] | no detectable change |
| path precision (acceptable / path) | 0.116 | 0.108 | -0.008 | [-0.059, +0.045] | no detectable change |
| target coverage (builder) | 0.893 | 0.839 | -0.055 | [-0.169, +0.033] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| path length | 3.700 | 3.867 | +0.167 | [-0.367, +0.800] | no detectable change |
| LLM latency per request (s) | 1.520 | 1.529 | +0.010 | [-0.071, +0.097] | no detectable change |
| total latency per request (s) | 9.890 | 13.145 | +3.255 | [+2.080, +4.424] | worse |
| prompt tokens per request | 344.500 | 344.500 | +0.000 | [+0.000, +0.000] | no detectable change |
| completion tokens per request | 141.433 | 143.533 | +2.100 | [-6.134, +10.900] | no detectable change |
