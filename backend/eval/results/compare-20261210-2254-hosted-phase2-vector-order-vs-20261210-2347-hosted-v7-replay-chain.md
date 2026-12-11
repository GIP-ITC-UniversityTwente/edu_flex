# Compare 20261210-2254-hosted-phase2-vector-order (A) vs 20261210-2347-hosted-v7-replay-chain (B)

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
| hit rate@k | 0.742 | 0.800 | +0.058 | [-0.018, +0.142] | no detectable change |
| path precision (acceptable / path) | 0.385 | 0.373 | -0.012 | [-0.049, +0.025] | no detectable change |
| target coverage (builder) | 0.882 | 0.894 | +0.012 | [-0.002, +0.028] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| path length | 2.736 | 3.088 | +0.352 | [+0.132, +0.576] | higher |
| LLM latency per request (s) | 1.543 | 1.543 | +0.000 | [-0.012, +0.013] | no detectable change |
| total latency per request (s) | - | - | - | - | n/a |
| prompt tokens per request | 343.860 | 343.860 | +0.000 | [+0.000, +0.000] | no detectable change |
| completion tokens per request | 141.252 | 141.252 | +0.000 | [-1.232, +1.268] | no detectable change |
