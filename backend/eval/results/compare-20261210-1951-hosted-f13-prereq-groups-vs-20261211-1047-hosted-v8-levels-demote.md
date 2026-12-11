# Compare 20261210-1951-hosted-f13-prereq-groups (A) vs 20261211-1047-hosted-v8-levels-demote (B)

| | A | B |
|---|---|---|
| suite | None | None |
| provider | hosted | hosted |
| model | UTM | UTM |
| repeats | 5 | 5 |
| cases | 50 | 50 |
| git | fb687a1+dirty | 52b6454+dirty |
| cases_sha | 2fb85cabd64c | 2fb85cabd64c |
| courses_sha | 2994074bbf1e | e0511f84fc24 |

**Warnings:** `courses_sha` differs: 2994074bbf1e vs e0511f84fc24. Differences may come from the data, not from the change under test.

Paired two-level bootstrap over cases and repeats, 10000 samples, 95% interval for B - A. Each case weighs the same.

| metric | A | B | B - A | 95% CI | verdict |
|---|---|---|---|---|---|
| valid profile rate | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| retries per request | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| current skills precision | 0.765 | 0.752 | -0.013 | [-0.043, +0.016] | no detectable change |
| current skills recall | 0.893 | 0.904 | +0.011 | [-0.017, +0.038] | no detectable change |
| target skills precision | 0.433 | 0.404 | -0.029 | [-0.055, -0.006] | worse |
| target skills recall | 0.649 | 0.650 | +0.000 | [-0.028, +0.029] | no detectable change |
| hit rate@k | 0.396 | 0.791 | +0.396 | [+0.249, +0.538] | better |
| path precision (acceptable / path) | 0.135 | 0.344 | +0.209 | [+0.150, +0.269] | better |
| target coverage (builder) | 0.881 | 0.881 | +0.001 | [-0.017, +0.019] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| path length | 3.412 | 3.184 | -0.228 | [-0.556, +0.108] | no detectable change |
| LLM latency per request (s) | 1.713 | 1.633 | -0.080 | [-0.106, -0.055] | better |
| total latency per request (s) | 6.009 | 2.233 | -3.776 | [-3.925, -3.636] | better |
| prompt tokens per request | 343.860 | 422.860 | +79.000 | [+79.000, +79.000] | worse |
| completion tokens per request | 140.532 | 152.312 | +11.780 | [+9.772, +13.764] | worse |
