# Compare 20261211-2001-hosted-long-v2-generic-filler-rescored (A) vs 20261211-2050-hosted-long-v4-exclusion-rule-rescored (B)

| | A | B |
|---|---|---|
| suite | None | None |
| provider | hosted | hosted |
| model | UTM | UTM |
| repeats | 5 | 5 |
| cases | 20 | 20 |
| git | acf3c70+dirty | acf3c70+dirty |
| cases_sha | f51ffc1b3d57 | f51ffc1b3d57 |
| courses_sha | e0511f84fc24 | e0511f84fc24 |

Paired two-level bootstrap over cases and repeats, 10000 samples, 95% interval for B - A. Each case weighs the same.

| metric | A | B | B - A | 95% CI | verdict |
|---|---|---|---|---|---|
| valid profile rate | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| retries per request | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| current skills precision | 0.291 | 0.377 | +0.085 | [+0.041, +0.136] | better |
| current skills recall | 0.604 | 0.649 | +0.045 | [+0.003, +0.095] | better |
| target skills precision | 0.374 | 0.466 | +0.092 | [+0.041, +0.145] | better |
| target skills recall | 0.748 | 0.741 | -0.007 | [-0.046, +0.028] | no detectable change |
| hit rate@k | 0.960 | 0.970 | +0.010 | [-0.030, +0.060] | no detectable change |
| path precision (acceptable / path) | 0.466 | 0.506 | +0.040 | [-0.005, +0.084] | no detectable change |
| target coverage (builder) | 0.866 | 0.881 | +0.015 | [-0.023, +0.055] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| path length | 5.050 | 4.370 | -0.680 | [-1.260, -0.170] | lower |
| LLM latency per request (s) | 2.953 | 2.338 | -0.614 | [-1.259, -0.186] | better |
| total latency per request (s) | 4.175 | 3.337 | -0.838 | [-1.648, -0.249] | better |
| prompt tokens per request | 1059.300 | 1115.300 | +56.000 | [+56.000, +56.000] | worse |
| completion tokens per request | 281.480 | 220.500 | -60.980 | [-126.174, -17.429] | better |
