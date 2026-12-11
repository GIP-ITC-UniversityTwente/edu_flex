# Compare 20261211-1712-hosted-v10-query-mean (A) vs 20261211-2114-hosted-v10-exclusion-rule-rerun (B)

| | A | B |
|---|---|---|
| suite | None | None |
| provider | hosted | hosted |
| model | UTM | UTM |
| repeats | 5 | 5 |
| cases | 50 | 50 |
| git | d578cce+dirty | acf3c70+dirty |
| cases_sha | 2fb85cabd64c | 2fb85cabd64c |
| courses_sha | e0511f84fc24 | e0511f84fc24 |

Paired two-level bootstrap over cases and repeats, 10000 samples, 95% interval for B - A. Each case weighs the same.

| metric | A | B | B - A | 95% CI | verdict |
|---|---|---|---|---|---|
| valid profile rate | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| retries per request | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| current skills precision | 0.747 | 0.753 | +0.006 | [-0.019, +0.032] | no detectable change |
| current skills recall | 0.898 | 0.890 | -0.008 | [-0.036, +0.020] | no detectable change |
| target skills precision | 0.396 | 0.391 | -0.005 | [-0.024, +0.013] | no detectable change |
| target skills recall | 0.670 | 0.663 | -0.007 | [-0.031, +0.018] | no detectable change |
| hit rate@k | 0.844 | 0.844 | +0.000 | [-0.049, +0.044] | no detectable change |
| path precision (acceptable / path) | 0.387 | 0.383 | -0.004 | [-0.037, +0.026] | no detectable change |
| target coverage (builder) | 0.887 | 0.882 | -0.005 | [-0.024, +0.014] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.008 | 0.012 | +0.004 | [-0.008, +0.020] | no detectable change |
| path length | 3.352 | 3.544 | +0.192 | [-0.028, +0.428] | no detectable change |
| LLM latency per request (s) | 1.633 | 1.669 | +0.036 | [+0.016, +0.057] | worse |
| total latency per request (s) | 2.585 | 2.361 | -0.224 | [-0.318, -0.132] | better |
| prompt tokens per request | 422.860 | 478.860 | +56.000 | [+56.000, +56.000] | worse |
| completion tokens per request | 152.348 | 153.964 | +1.616 | [-0.300, +3.680] | no detectable change |
