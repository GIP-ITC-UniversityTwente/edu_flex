# Compare 20261211-2001-hosted-long-v2-generic-filler-rescored (A) vs 20261211-2026-hosted-long-v3-target-skill-rule-rescored (B)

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
| current skills precision | 0.291 | 0.372 | +0.081 | [+0.042, +0.125] | better |
| current skills recall | 0.604 | 0.666 | +0.061 | [+0.017, +0.113] | better |
| target skills precision | 0.374 | 0.459 | +0.085 | [+0.031, +0.145] | better |
| target skills recall | 0.748 | 0.752 | +0.004 | [-0.038, +0.045] | no detectable change |
| hit rate@k | 0.960 | 0.930 | -0.030 | [-0.110, +0.030] | no detectable change |
| path precision (acceptable / path) | 0.466 | 0.518 | +0.051 | [+0.010, +0.092] | better |
| target coverage (builder) | 0.866 | 0.876 | +0.010 | [-0.026, +0.049] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| path length | 5.050 | 4.470 | -0.580 | [-1.140, -0.030] | lower |
| LLM latency per request (s) | 2.953 | 2.360 | -0.593 | [-1.234, -0.169] | better |
| total latency per request (s) | 4.175 | 3.368 | -0.807 | [-1.624, -0.215] | better |
| prompt tokens per request | 1059.300 | 1135.300 | +76.000 | [+76.000, +76.000] | worse |
| completion tokens per request | 281.480 | 223.630 | -57.850 | [-122.973, -14.940] | better |
