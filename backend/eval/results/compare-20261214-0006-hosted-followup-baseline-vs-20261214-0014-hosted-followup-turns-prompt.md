# Compare 20261214-0006-hosted-followup-baseline (A) vs 20261214-0014-hosted-followup-turns-prompt (B)

| | A | B |
|---|---|---|
| suite | followup | followup |
| provider | hosted | hosted |
| model | UTM | UTM |
| repeats | 5 | 5 |
| cases | 20 | 20 |
| git | 5e5f4b4+dirty | eb8c074+dirty |
| cases_sha | e978f9e882e4 | e978f9e882e4 |
| courses_sha | e0511f84fc24 | e0511f84fc24 |

Paired two-level bootstrap over cases and repeats, 10000 samples, 95% interval for B - A. Each case weighs the same.

| metric | A | B | B - A | 95% CI | verdict |
|---|---|---|---|---|---|
| valid profile rate | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| retries per request | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| current skills precision | 0.904 | 0.844 | -0.060 | [-0.164, +0.037] | no detectable change |
| current skills recall | 0.288 | 0.983 | +0.695 | [+0.512, +0.867] | better |
| target skills precision | 0.579 | 0.449 | -0.130 | [-0.287, +0.013] | no detectable change |
| target skills recall | 0.379 | 0.702 | +0.323 | [+0.149, +0.494] | better |
| hit rate@k | 0.547 | 0.937 | +0.389 | [+0.168, +0.600] | better |
| path precision (acceptable / path) | 0.498 | 0.599 | +0.100 | [-0.012, +0.219] | no detectable change |
| target coverage (builder) | 0.901 | 0.933 | +0.032 | [-0.077, +0.153] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.050 | 0.020 | -0.030 | [-0.140, +0.060] | no detectable change |
| path length | 2.220 | 2.910 | +0.690 | [-0.240, +1.610] | no detectable change |
| LLM latency per request (s) | 1.334 | 1.627 | +0.293 | [+0.180, +0.412] | worse |
| total latency per request (s) | 2.163 | 2.208 | +0.045 | [-0.393, +0.472] | no detectable change |
| prompt tokens per request | 544.200 | 730.250 | +186.050 | [+183.250, +188.800] | worse |
| completion tokens per request | 121.100 | 150.490 | +29.390 | [+17.710, +41.610] | worse |
| context recall (expected skills only in earlier turns) | 0.123 | 0.879 | +0.756 | [+0.636, +0.867] | better |
| carryover violations (dropped skills still present) | 0.050 | 0.050 | +0.000 | [+0.000, +0.000] | no detectable change |
