# Compare 20261212-0931-hosted-v13-chain-soft-progref (A) vs 20261212-2304-hosted-v13-keep (B)

| | A | B |
|---|---|---|
| suite | None | None |
| provider | hosted | hosted |
| model | UTM | UTM |
| repeats | 5 | 5 |
| cases | 50 | 50 |
| git | 854cd41+dirty | 1d44c8c+dirty |
| cases_sha | 2fb85cabd64c | 2fb85cabd64c |
| courses_sha | e0511f84fc24 | e0511f84fc24 |

Paired two-level bootstrap over cases and repeats, 10000 samples, 95% interval for B - A. Each case weighs the same.

| metric | A | B | B - A | 95% CI | verdict |
|---|---|---|---|---|---|
| valid profile rate | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| retries per request | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| current skills precision | 0.756 | 0.756 | +0.000 | [-0.013, +0.013] | no detectable change |
| current skills recall | 0.889 | 0.889 | +0.000 | [-0.013, +0.013] | no detectable change |
| target skills precision | 0.404 | 0.404 | +0.000 | [-0.015, +0.016] | no detectable change |
| target skills recall | 0.665 | 0.665 | +0.000 | [-0.019, +0.020] | no detectable change |
| hit rate@k | 0.876 | 0.880 | +0.004 | [-0.031, +0.040] | no detectable change |
| path precision (acceptable / path) | 0.396 | 0.395 | -0.001 | [-0.024, +0.022] | no detectable change |
| target coverage (builder) | 0.878 | 0.878 | +0.000 | [-0.011, +0.011] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| path length | 3.436 | 3.612 | +0.176 | [+0.012, +0.352] | higher |
| LLM latency per request (s) | 1.647 | 1.647 | +0.000 | [-0.014, +0.013] | no detectable change |
| total latency per request (s) | - | - | - | - | n/a |
| prompt tokens per request | 478.860 | 478.860 | +0.000 | [+0.000, +0.000] | no detectable change |
| completion tokens per request | 152.936 | 152.936 | +0.000 | [-1.316, +1.272] | no detectable change |
