# Compare 20261211-1556-hosted-v9-f23-query-mean (A) vs 20261211-1712-hosted-v10-query-mean (B)

| | A | B |
|---|---|---|
| suite | None | None |
| provider | hosted | hosted |
| model | UTM | UTM |
| repeats | 5 | 5 |
| cases | 50 | 50 |
| git | d578cce+dirty | d578cce+dirty |
| cases_sha | 2fb85cabd64c | 2fb85cabd64c |
| courses_sha | e0511f84fc24 | e0511f84fc24 |

Paired two-level bootstrap over cases and repeats, 10000 samples, 95% interval for B - A. Each case weighs the same.

| metric | A | B | B - A | 95% CI | verdict |
|---|---|---|---|---|---|
| valid profile rate | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| retries per request | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| current skills precision | 0.752 | 0.747 | -0.005 | [-0.024, +0.013] | no detectable change |
| current skills recall | 0.904 | 0.898 | -0.006 | [-0.027, +0.014] | no detectable change |
| target skills precision | 0.404 | 0.396 | -0.009 | [-0.039, +0.016] | no detectable change |
| target skills recall | 0.650 | 0.670 | +0.020 | [-0.004, +0.049] | no detectable change |
| hit rate@k | 0.836 | 0.844 | +0.009 | [-0.036, +0.058] | no detectable change |
| path precision (acceptable / path) | 0.390 | 0.387 | -0.003 | [-0.030, +0.024] | no detectable change |
| target coverage (builder) | 0.881 | 0.887 | +0.006 | [-0.009, +0.020] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.000 | 0.008 | +0.008 | [+0.000, +0.032] | no detectable change |
| path length | 3.268 | 3.352 | +0.084 | [-0.120, +0.296] | no detectable change |
| LLM latency per request (s) | 1.633 | 1.633 | +0.000 | [-0.017, +0.019] | no detectable change |
| total latency per request (s) | - | - | - | - | n/a |
| prompt tokens per request | 422.860 | 422.860 | +0.000 | [+0.000, +0.000] | no detectable change |
| completion tokens per request | 152.312 | 152.348 | +0.036 | [-1.700, +1.860] | no detectable change |
