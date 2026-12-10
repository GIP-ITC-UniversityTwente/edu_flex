# Compare 20261210-2238-hosted-v6-replay-created (A) vs 20261210-2240-hosted-v6-replay-vector (B)

| | A | B |
|---|---|---|
| suite | None | None |
| provider | hosted | hosted |
| model | UTM | UTM |
| repeats | 5 | 5 |
| cases | 50 | 50 |
| git | 5659740+dirty | 5659740+dirty |
| cases_sha | 2fb85cabd64c | 2fb85cabd64c |
| courses_sha | e0511f84fc24 | e0511f84fc24 |

Paired two-level bootstrap over cases and repeats, 10000 samples, 95% interval for B - A. Each case weighs the same.

| metric | A | B | B - A | 95% CI | verdict |
|---|---|---|---|---|---|
| valid profile rate | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| retries per request | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| current skills precision | 0.765 | 0.765 | +0.000 | [-0.013, +0.013] | no detectable change |
| current skills recall | 0.893 | 0.893 | +0.000 | [-0.016, +0.016] | no detectable change |
| target skills precision | 0.433 | 0.433 | +0.000 | [-0.015, +0.015] | no detectable change |
| target skills recall | 0.649 | 0.649 | +0.000 | [-0.018, +0.018] | no detectable change |
| hit rate@k | 0.396 | 0.756 | +0.360 | [+0.218, +0.502] | better |
| path precision (acceptable / path) | 0.135 | 0.397 | +0.262 | [+0.183, +0.343] | better |
| target coverage (builder) | 0.881 | 0.879 | -0.001 | [-0.014, +0.011] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| path length | 3.412 | 2.636 | -0.776 | [-1.028, -0.524] | lower |
| LLM latency per request (s) | 1.713 | 1.713 | +0.000 | [-0.018, +0.018] | no detectable change |
| total latency per request (s) | - | - | - | - | n/a |
| prompt tokens per request | 343.860 | 343.860 | +0.000 | [+0.000, +0.000] | no detectable change |
| completion tokens per request | 140.532 | 140.532 | +0.000 | [-1.132, +1.132] | no detectable change |
