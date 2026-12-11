# Compare 20261211-1047-hosted-v8-levels-demote (A) vs 20261211-1712-hosted-v10-query-mean (B)

| | A | B |
|---|---|---|
| suite | None | None |
| provider | hosted | hosted |
| model | UTM | UTM |
| repeats | 5 | 5 |
| cases | 50 | 50 |
| git | 52b6454+dirty | d578cce+dirty |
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
| hit rate@k | 0.791 | 0.844 | +0.053 | [-0.031, +0.138] | no detectable change |
| path precision (acceptable / path) | 0.344 | 0.387 | +0.043 | [+0.003, +0.087] | better |
| target coverage (builder) | 0.881 | 0.887 | +0.006 | [-0.009, +0.021] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.000 | 0.008 | +0.008 | [+0.000, +0.032] | no detectable change |
| path length | 3.184 | 3.352 | +0.168 | [-0.120, +0.460] | no detectable change |
| LLM latency per request (s) | 1.633 | 1.633 | +0.000 | [-0.017, +0.019] | no detectable change |
| total latency per request (s) | 2.233 | 2.585 | +0.352 | [+0.246, +0.462] | worse |
| prompt tokens per request | 422.860 | 422.860 | +0.000 | [+0.000, +0.000] | no detectable change |
| completion tokens per request | 152.312 | 152.348 | +0.036 | [-1.700, +1.860] | no detectable change |
