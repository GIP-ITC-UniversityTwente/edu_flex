# Compare 20261211-1047-hosted-v8-levels-demote (A) vs 20261211-1405-hosted-v9-tools-identity (B)

| | A | B |
|---|---|---|
| suite | None | None |
| provider | hosted | hosted |
| model | UTM | UTM |
| repeats | 5 | 5 |
| cases | 50 | 50 |
| git | 52b6454+dirty | bb61856+dirty |
| cases_sha | 2fb85cabd64c | 2fb85cabd64c |
| courses_sha | e0511f84fc24 | e0511f84fc24 |

Paired two-level bootstrap over cases and repeats, 10000 samples, 95% interval for B - A. Each case weighs the same.

| metric | A | B | B - A | 95% CI | verdict |
|---|---|---|---|---|---|
| valid profile rate | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| retries per request | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| current skills precision | 0.752 | 0.752 | +0.000 | [-0.011, +0.011] | no detectable change |
| current skills recall | 0.904 | 0.904 | +0.000 | [-0.011, +0.011] | no detectable change |
| target skills precision | 0.404 | 0.404 | +0.000 | [-0.017, +0.016] | no detectable change |
| target skills recall | 0.650 | 0.650 | +0.000 | [-0.020, +0.020] | no detectable change |
| hit rate@k | 0.791 | 0.791 | +0.000 | [-0.036, +0.036] | no detectable change |
| path precision (acceptable / path) | 0.344 | 0.344 | +0.000 | [-0.025, +0.026] | no detectable change |
| target coverage (builder) | 0.881 | 0.881 | +0.000 | [-0.010, +0.010] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| path length | 3.184 | 3.184 | +0.000 | [-0.136, +0.140] | no detectable change |
| LLM latency per request (s) | 1.633 | 1.633 | +0.000 | [-0.013, +0.013] | no detectable change |
| total latency per request (s) | - | - | - | - | n/a |
| prompt tokens per request | 422.860 | 422.860 | +0.000 | [+0.000, +0.000] | no detectable change |
| completion tokens per request | 152.312 | 152.312 | +0.000 | [-1.168, +1.184] | no detectable change |
