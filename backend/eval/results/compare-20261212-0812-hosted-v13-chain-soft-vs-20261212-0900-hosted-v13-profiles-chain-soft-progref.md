# Compare 20261212-0812-hosted-v13-chain-soft (A) vs 20261212-0900-hosted-v13-profiles-chain-soft-progref (B)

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
| current skills precision | 0.764 | 0.764 | +0.000 | [-0.014, +0.013] | no detectable change |
| current skills recall | 0.905 | 0.905 | +0.000 | [-0.016, +0.016] | no detectable change |
| target skills precision | 0.391 | 0.391 | +0.000 | [-0.013, +0.013] | no detectable change |
| target skills recall | 0.663 | 0.663 | +0.000 | [-0.018, +0.018] | no detectable change |
| hit rate@k | 0.880 | 0.884 | +0.004 | [-0.027, +0.040] | no detectable change |
| path precision (acceptable / path) | 0.380 | 0.382 | +0.003 | [-0.023, +0.028] | no detectable change |
| target coverage (builder) | 0.887 | 0.887 | +0.000 | [-0.011, +0.011] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| path length | 3.492 | 3.500 | +0.008 | [-0.156, +0.168] | no detectable change |
| LLM latency per request (s) | 1.635 | 1.635 | +0.000 | [-0.014, +0.014] | no detectable change |
| total latency per request (s) | - | - | - | - | n/a |
| prompt tokens per request | 478.860 | 478.860 | +0.000 | [+0.000, +0.000] | no detectable change |
| completion tokens per request | 154.044 | 154.044 | +0.000 | [-1.328, +1.332] | no detectable change |
