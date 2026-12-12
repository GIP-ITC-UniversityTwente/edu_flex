# Compare 20261211-2303-hosted-v12-chain (A) vs 20261211-2307-hosted-v12-chain-soft (B)

| | A | B |
|---|---|---|
| suite | None | None |
| provider | hosted | hosted |
| model | UTM | UTM |
| repeats | 5 | 5 |
| cases | 50 | 50 |
| git | 854cd41+dirty | 854cd41+dirty |
| cases_sha | 2fb85cabd64c | 2fb85cabd64c |
| courses_sha | e0511f84fc24 | e0511f84fc24 |

Paired two-level bootstrap over cases and repeats, 10000 samples, 95% interval for B - A. Each case weighs the same.

| metric | A | B | B - A | 95% CI | verdict |
|---|---|---|---|---|---|
| valid profile rate | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| retries per request | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| current skills precision | 0.763 | 0.763 | +0.000 | [-0.013, +0.013] | no detectable change |
| current skills recall | 0.903 | 0.903 | +0.000 | [-0.017, +0.017] | no detectable change |
| target skills precision | 0.400 | 0.400 | +0.000 | [-0.012, +0.013] | no detectable change |
| target skills recall | 0.666 | 0.666 | +0.000 | [-0.016, +0.015] | no detectable change |
| hit rate@k | 0.853 | 0.884 | +0.031 | [-0.004, +0.089] | no detectable change |
| path precision (acceptable / path) | 0.396 | 0.394 | -0.002 | [-0.027, +0.025] | no detectable change |
| target coverage (builder) | 0.876 | 0.879 | +0.002 | [-0.009, +0.014] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| path length | 3.256 | 3.360 | +0.104 | [-0.080, +0.304] | no detectable change |
| LLM latency per request (s) | 1.651 | 1.651 | +0.000 | [-0.013, +0.012] | no detectable change |
| total latency per request (s) | - | - | - | - | n/a |
| prompt tokens per request | 478.860 | 478.860 | +0.000 | [+0.000, +0.000] | no detectable change |
| completion tokens per request | 153.108 | 153.108 | +0.000 | [-1.224, +1.184] | no detectable change |
