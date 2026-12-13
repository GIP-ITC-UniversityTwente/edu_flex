# Compare 20261212-0931-hosted-v13-chain-soft-progref (A) vs 20261212-2230-hosted-v13-subject-rule (B)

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
| current skills precision | 0.756 | 0.822 | +0.066 | [+0.025, +0.112] | better |
| current skills recall | 0.889 | 0.884 | -0.005 | [-0.042, +0.033] | no detectable change |
| target skills precision | 0.404 | 0.563 | +0.159 | [+0.109, +0.211] | better |
| target skills recall | 0.665 | 0.638 | -0.027 | [-0.086, +0.025] | no detectable change |
| hit rate@k | 0.876 | 0.822 | -0.053 | [-0.142, +0.027] | no detectable change |
| path precision (acceptable / path) | 0.396 | 0.462 | +0.066 | [-0.008, +0.136] | no detectable change |
| target coverage (builder) | 0.878 | 0.886 | +0.009 | [-0.024, +0.041] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| path length | 3.436 | 2.488 | -0.948 | [-1.296, -0.624] | lower |
| LLM latency per request (s) | 1.647 | 1.528 | -0.119 | [-0.148, -0.089] | better |
| total latency per request (s) | 2.457 | 2.035 | -0.422 | [-0.510, -0.337] | better |
| prompt tokens per request | 478.860 | 569.860 | +91.000 | [+91.000, +91.000] | worse |
| completion tokens per request | 152.936 | 140.316 | -12.620 | [-15.300, -9.860] | better |
