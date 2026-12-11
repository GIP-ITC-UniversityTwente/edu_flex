# Compare 20261210-2254-hosted-phase2-vector-order (A) vs 20261211-0022-hosted-v7-chain-live (B)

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
| current skills precision | 0.752 | 0.758 | +0.007 | [-0.013, +0.026] | no detectable change |
| current skills recall | 0.890 | 0.897 | +0.007 | [-0.013, +0.031] | no detectable change |
| target skills precision | 0.435 | 0.430 | -0.004 | [-0.028, +0.020] | no detectable change |
| target skills recall | 0.659 | 0.641 | -0.019 | [-0.044, +0.006] | no detectable change |
| hit rate@k | 0.742 | 0.747 | +0.004 | [-0.080, +0.098] | no detectable change |
| path precision (acceptable / path) | 0.386 | 0.356 | -0.029 | [-0.075, +0.016] | no detectable change |
| target coverage (builder) | 0.884 | 0.891 | +0.007 | [-0.013, +0.026] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| path length | 2.736 | 3.072 | +0.336 | [+0.076, +0.608] | higher |
| LLM latency per request (s) | 1.543 | 1.513 | -0.030 | [-0.048, -0.012] | better |
| total latency per request (s) | 2.000 | 2.074 | +0.073 | [+0.001, +0.148] | worse |
| prompt tokens per request | 343.860 | 343.860 | +0.000 | [+0.000, +0.000] | no detectable change |
| completion tokens per request | 141.252 | 140.864 | -0.388 | [-2.004, +1.228] | no detectable change |
