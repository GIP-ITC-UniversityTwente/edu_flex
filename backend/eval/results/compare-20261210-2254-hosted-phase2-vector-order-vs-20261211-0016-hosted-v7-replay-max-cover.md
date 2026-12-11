# Compare 20261210-2254-hosted-phase2-vector-order (A) vs 20261211-0016-hosted-v7-replay-max-cover (B)

| | A | B |
|---|---|---|
| suite | None | None |
| provider | hosted | hosted |
| model | UTM | UTM |
| repeats | 5 | 5 |
| cases | 50 | 50 |
| git | 5659740+dirty | 16abe05+dirty |
| cases_sha | 2fb85cabd64c | 2fb85cabd64c |
| courses_sha | e0511f84fc24 | e0511f84fc24 |

Paired two-level bootstrap over cases and repeats, 10000 samples, 95% interval for B - A. Each case weighs the same.

| metric | A | B | B - A | 95% CI | verdict |
|---|---|---|---|---|---|
| valid profile rate | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| retries per request | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| current skills precision | 0.752 | 0.752 | +0.000 | [-0.015, +0.015] | no detectable change |
| current skills recall | 0.890 | 0.890 | +0.000 | [-0.016, +0.017] | no detectable change |
| target skills precision | 0.435 | 0.435 | +0.000 | [-0.016, +0.016] | no detectable change |
| target skills recall | 0.659 | 0.659 | +0.000 | [-0.017, +0.017] | no detectable change |
| hit rate@k | 0.742 | 0.556 | -0.187 | [-0.302, -0.076] | worse |
| path precision (acceptable / path) | 0.385 | 0.341 | -0.043 | [-0.114, +0.026] | no detectable change |
| target coverage (builder) | 0.882 | 0.877 | -0.005 | [-0.018, +0.007] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| path length | 2.736 | 1.988 | -0.748 | [-0.992, -0.516] | lower |
| LLM latency per request (s) | 1.543 | 1.543 | +0.000 | [-0.012, +0.013] | no detectable change |
| total latency per request (s) | - | - | - | - | n/a |
| prompt tokens per request | 343.860 | 343.860 | +0.000 | [+0.000, +0.000] | no detectable change |
| completion tokens per request | 141.252 | 141.252 | +0.000 | [-1.232, +1.268] | no detectable change |
