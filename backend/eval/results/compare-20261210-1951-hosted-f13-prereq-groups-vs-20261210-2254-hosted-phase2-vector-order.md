# Compare 20261210-1951-hosted-f13-prereq-groups (A) vs 20261210-2254-hosted-phase2-vector-order (B)

| | A | B |
|---|---|---|
| suite | None | None |
| provider | hosted | hosted |
| model | UTM | UTM |
| repeats | 5 | 5 |
| cases | 50 | 50 |
| git | fb687a1+dirty | 5659740+dirty |
| cases_sha | 2fb85cabd64c | 2fb85cabd64c |
| courses_sha | 2994074bbf1e | e0511f84fc24 |

**Warnings:** `courses_sha` differs: 2994074bbf1e vs e0511f84fc24. Differences may come from the data, not from the change under test.

Paired two-level bootstrap over cases and repeats, 10000 samples, 95% interval for B - A. Each case weighs the same.

| metric | A | B | B - A | 95% CI | verdict |
|---|---|---|---|---|---|
| valid profile rate | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| retries per request | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| current skills precision | 0.765 | 0.752 | -0.013 | [-0.036, +0.009] | no detectable change |
| current skills recall | 0.893 | 0.890 | -0.003 | [-0.023, +0.017] | no detectable change |
| target skills precision | 0.433 | 0.435 | +0.001 | [-0.019, +0.020] | no detectable change |
| target skills recall | 0.649 | 0.659 | +0.010 | [-0.015, +0.033] | no detectable change |
| hit rate@k | 0.396 | 0.742 | +0.347 | [+0.200, +0.493] | better |
| path precision (acceptable / path) | 0.135 | 0.385 | +0.250 | [+0.169, +0.335] | better |
| target coverage (builder) | 0.881 | 0.882 | +0.002 | [-0.013, +0.017] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| path length | 3.412 | 2.736 | -0.676 | [-0.944, -0.416] | lower |
| LLM latency per request (s) | 1.713 | 1.543 | -0.170 | [-0.193, -0.147] | better |
| total latency per request (s) | 6.009 | 2.000 | -4.009 | [-4.150, -3.873] | better |
| prompt tokens per request | 343.860 | 343.860 | +0.000 | [+0.000, +0.000] | no detectable change |
| completion tokens per request | 140.532 | 141.252 | +0.720 | [-1.060, +2.468] | no detectable change |
