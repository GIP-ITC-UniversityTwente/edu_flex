# Compare 20261212-2223-hosted-long-untaught-batched (A) vs 20261212-2309-hosted-long-keep (B)

| | A | B |
|---|---|---|
| suite | None | None |
| provider | hosted | hosted |
| model | UTM | UTM |
| repeats | 5 | 5 |
| cases | 20 | 20 |
| git | be70f93+dirty | 1d44c8c+dirty |
| cases_sha | f51ffc1b3d57 | f51ffc1b3d57 |
| courses_sha | e0511f84fc24 | e0511f84fc24 |

Paired two-level bootstrap over cases and repeats, 10000 samples, 95% interval for B - A. Each case weighs the same.

| metric | A | B | B - A | 95% CI | verdict |
|---|---|---|---|---|---|
| valid profile rate | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| retries per request | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| current skills precision | 0.377 | 0.377 | +0.000 | [-0.018, +0.018] | no detectable change |
| current skills recall | 0.649 | 0.649 | +0.000 | [-0.023, +0.023] | no detectable change |
| target skills precision | 0.466 | 0.466 | +0.000 | [-0.020, +0.019] | no detectable change |
| target skills recall | 0.741 | 0.741 | +0.000 | [-0.029, +0.029] | no detectable change |
| hit rate@k | 0.970 | 0.980 | +0.010 | [-0.030, +0.060] | no detectable change |
| path precision (acceptable / path) | 0.491 | 0.479 | -0.012 | [-0.045, +0.019] | no detectable change |
| target coverage (builder) | 0.884 | 0.884 | +0.000 | [-0.010, +0.010] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| path length | 4.460 | 4.650 | +0.190 | [-0.090, +0.480] | no detectable change |
| LLM latency per request (s) | 2.338 | 2.338 | +0.000 | [-0.039, +0.038] | no detectable change |
| total latency per request (s) | - | - | - | - | n/a |
| prompt tokens per request | 1115.300 | 1115.300 | +0.000 | [+0.000, +0.000] | no detectable change |
| completion tokens per request | 220.500 | 220.500 | +0.000 | [-3.430, +3.580] | no detectable change |
