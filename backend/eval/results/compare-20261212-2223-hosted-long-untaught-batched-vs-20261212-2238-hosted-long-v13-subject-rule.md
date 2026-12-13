# Compare 20261212-2223-hosted-long-untaught-batched (A) vs 20261212-2238-hosted-long-v13-subject-rule (B)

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
| current skills precision | 0.377 | 0.365 | -0.012 | [-0.044, +0.021] | no detectable change |
| current skills recall | 0.649 | 0.632 | -0.018 | [-0.057, +0.019] | no detectable change |
| target skills precision | 0.466 | 0.473 | +0.008 | [-0.019, +0.037] | no detectable change |
| target skills recall | 0.741 | 0.767 | +0.026 | [-0.011, +0.070] | no detectable change |
| hit rate@k | 0.970 | 0.950 | -0.020 | [-0.090, +0.030] | no detectable change |
| path precision (acceptable / path) | 0.491 | 0.496 | +0.005 | [-0.049, +0.051] | no detectable change |
| target coverage (builder) | 0.884 | 0.881 | -0.003 | [-0.020, +0.012] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| path length | 4.460 | 4.530 | +0.070 | [-0.460, +0.550] | no detectable change |
| LLM latency per request (s) | 2.338 | 2.350 | +0.012 | [-0.060, +0.074] | no detectable change |
| total latency per request (s) | - | - | - | - | n/a |
| prompt tokens per request | 1115.300 | 1206.300 | +91.000 | [+91.000, +91.000] | worse |
| completion tokens per request | 220.500 | 223.170 | +2.670 | [-4.050, +8.640] | no detectable change |
