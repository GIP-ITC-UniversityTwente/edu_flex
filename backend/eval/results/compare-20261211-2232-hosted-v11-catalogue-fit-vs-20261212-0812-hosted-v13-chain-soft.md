# Compare 20261211-2232-hosted-v11-catalogue-fit (A) vs 20261212-0812-hosted-v13-chain-soft (B)

| | A | B |
|---|---|---|
| suite | None | None |
| provider | hosted | hosted |
| model | UTM | UTM |
| repeats | 5 | 5 |
| cases | 50 | 50 |
| git | 821d6b7+dirty | 854cd41+dirty |
| cases_sha | 2fb85cabd64c | 2fb85cabd64c |
| courses_sha | e0511f84fc24 | e0511f84fc24 |

Paired two-level bootstrap over cases and repeats, 10000 samples, 95% interval for B - A. Each case weighs the same.

| metric | A | B | B - A | 95% CI | verdict |
|---|---|---|---|---|---|
| valid profile rate | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| retries per request | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| current skills precision | 0.763 | 0.764 | +0.001 | [-0.017, +0.021] | no detectable change |
| current skills recall | 0.903 | 0.905 | +0.002 | [-0.021, +0.024] | no detectable change |
| target skills precision | 0.400 | 0.391 | -0.009 | [-0.027, +0.011] | no detectable change |
| target skills recall | 0.666 | 0.663 | -0.002 | [-0.026, +0.022] | no detectable change |
| hit rate@k | 0.853 | 0.880 | +0.027 | [-0.031, +0.093] | no detectable change |
| path precision (acceptable / path) | 0.396 | 0.380 | -0.016 | [-0.051, +0.018] | no detectable change |
| target coverage (builder) | 0.876 | 0.887 | +0.011 | [-0.005, +0.026] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| path length | 3.256 | 3.492 | +0.236 | [+0.032, +0.444] | higher |
| LLM latency per request (s) | 1.651 | 1.635 | -0.017 | [-0.036, +0.002] | no detectable change |
| total latency per request (s) | 2.275 | 2.421 | +0.146 | [+0.077, +0.213] | worse |
| prompt tokens per request | 478.860 | 478.860 | +0.000 | [+0.000, +0.000] | no detectable change |
| completion tokens per request | 153.108 | 154.044 | +0.936 | [-0.920, +2.772] | no detectable change |
