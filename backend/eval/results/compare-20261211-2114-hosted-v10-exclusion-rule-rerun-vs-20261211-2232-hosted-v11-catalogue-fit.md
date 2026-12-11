# Compare 20261211-2114-hosted-v10-exclusion-rule-rerun (A) vs 20261211-2232-hosted-v11-catalogue-fit (B)

| | A | B |
|---|---|---|
| suite | None | None |
| provider | hosted | hosted |
| model | UTM | UTM |
| repeats | 5 | 5 |
| cases | 50 | 50 |
| git | acf3c70+dirty | 821d6b7+dirty |
| cases_sha | 2fb85cabd64c | 2fb85cabd64c |
| courses_sha | e0511f84fc24 | e0511f84fc24 |

Paired two-level bootstrap over cases and repeats, 10000 samples, 95% interval for B - A. Each case weighs the same.

| metric | A | B | B - A | 95% CI | verdict |
|---|---|---|---|---|---|
| valid profile rate | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| retries per request | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| current skills precision | 0.753 | 0.763 | +0.009 | [-0.008, +0.028] | no detectable change |
| current skills recall | 0.890 | 0.903 | +0.012 | [-0.008, +0.036] | no detectable change |
| target skills precision | 0.391 | 0.400 | +0.009 | [-0.007, +0.027] | no detectable change |
| target skills recall | 0.663 | 0.666 | +0.002 | [-0.020, +0.024] | no detectable change |
| hit rate@k | 0.844 | 0.853 | +0.009 | [-0.031, +0.053] | no detectable change |
| path precision (acceptable / path) | 0.383 | 0.396 | +0.013 | [-0.022, +0.048] | no detectable change |
| target coverage (builder) | 0.882 | 0.876 | -0.006 | [-0.025, +0.012] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.012 | 0.000 | -0.012 | [-0.044, +0.000] | no detectable change |
| path length | 3.544 | 3.256 | -0.288 | [-0.496, -0.084] | lower |
| LLM latency per request (s) | 1.669 | 1.651 | -0.018 | [-0.036, +0.001] | no detectable change |
| total latency per request (s) | 2.361 | 2.275 | -0.087 | [-0.156, -0.015] | better |
| prompt tokens per request | 478.860 | 478.860 | +0.000 | [+0.000, +0.000] | no detectable change |
| completion tokens per request | 153.964 | 153.108 | -0.856 | [-2.732, +0.936] | no detectable change |
