# Compare 20261211-1712-hosted-v10-query-mean (A) vs 20261211-2055-hosted-v10-exclusion-rule (B)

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
| current skills precision | 0.747 | 0.766 | +0.019 | [-0.004, +0.043] | no detectable change |
| current skills recall | 0.898 | 0.906 | +0.007 | [-0.016, +0.033] | no detectable change |
| target skills precision | 0.396 | 0.387 | -0.009 | [-0.029, +0.010] | no detectable change |
| target skills recall | 0.670 | 0.664 | -0.006 | [-0.035, +0.022] | no detectable change |
| hit rate@k | 0.844 | 0.858 | +0.013 | [-0.040, +0.071] | no detectable change |
| path precision (acceptable / path) | 0.387 | 0.380 | -0.007 | [-0.043, +0.026] | no detectable change |
| target coverage (builder) | 0.887 | 0.884 | -0.003 | [-0.019, +0.012] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.008 | 0.020 | +0.012 | [+0.000, +0.040] | no detectable change |
| path length | 3.352 | 3.468 | +0.116 | [-0.100, +0.340] | no detectable change |
| LLM latency per request (s) | 1.633 | 1.664 | +0.031 | [+0.014, +0.048] | worse |
| total latency per request (s) | 2.585 | 2.321 | -0.264 | [-0.363, -0.171] | better |
| prompt tokens per request | 422.860 | 478.860 | +56.000 | [+56.000, +56.000] | worse |
| completion tokens per request | 152.348 | 153.896 | +1.548 | [-0.164, +3.340] | no detectable change |
