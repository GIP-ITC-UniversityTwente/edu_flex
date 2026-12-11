# Compare 20261211-1712-hosted-v10-query-mean (A) vs 20261211-2032-hosted-v10-target-skill-rule (B)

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
| current skills precision | 0.747 | 0.766 | +0.019 | [-0.004, +0.044] | no detectable change |
| current skills recall | 0.898 | 0.900 | +0.002 | [-0.022, +0.027] | no detectable change |
| target skills precision | 0.396 | 0.354 | -0.042 | [-0.069, -0.017] | worse |
| target skills recall | 0.670 | 0.656 | -0.014 | [-0.055, +0.026] | no detectable change |
| hit rate@k | 0.844 | 0.862 | +0.018 | [-0.062, +0.098] | no detectable change |
| path precision (acceptable / path) | 0.387 | 0.364 | -0.023 | [-0.067, +0.017] | no detectable change |
| target coverage (builder) | 0.887 | 0.861 | -0.026 | [-0.054, -0.001] | worse |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.008 | 0.020 | +0.012 | [+0.000, +0.044] | no detectable change |
| path length | 3.352 | 3.768 | +0.416 | [+0.160, +0.688] | higher |
| LLM latency per request (s) | 1.633 | 1.709 | +0.076 | [+0.054, +0.100] | worse |
| total latency per request (s) | 2.585 | 2.390 | -0.195 | [-0.301, -0.097] | better |
| prompt tokens per request | 422.860 | 498.860 | +76.000 | [+76.000, +76.000] | worse |
| completion tokens per request | 152.348 | 159.204 | +6.856 | [+4.580, +9.252] | worse |
