# Compare 20261211-0022-hosted-v7-chain-live (A) vs 20261211-1047-hosted-v8-levels-demote (B)

| | A | B |
|---|---|---|
| suite | None | None |
| provider | hosted | hosted |
| model | UTM | UTM |
| repeats | 5 | 5 |
| cases | 50 | 50 |
| git | 16abe05+dirty | 52b6454+dirty |
| cases_sha | 2fb85cabd64c | 2fb85cabd64c |
| courses_sha | e0511f84fc24 | e0511f84fc24 |

Paired two-level bootstrap over cases and repeats, 10000 samples, 95% interval for B - A. Each case weighs the same.

| metric | A | B | B - A | 95% CI | verdict |
|---|---|---|---|---|---|
| valid profile rate | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| retries per request | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| current skills precision | 0.758 | 0.752 | -0.007 | [-0.035, +0.022] | no detectable change |
| current skills recall | 0.897 | 0.904 | +0.007 | [-0.022, +0.033] | no detectable change |
| target skills precision | 0.430 | 0.404 | -0.026 | [-0.055, +0.001] | no detectable change |
| target skills recall | 0.641 | 0.650 | +0.009 | [-0.022, +0.040] | no detectable change |
| hit rate@k | 0.747 | 0.791 | +0.044 | [-0.022, +0.120] | no detectable change |
| path precision (acceptable / path) | 0.356 | 0.345 | -0.011 | [-0.061, +0.036] | no detectable change |
| target coverage (builder) | 0.891 | 0.883 | -0.008 | [-0.024, +0.007] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| path length | 3.072 | 3.184 | +0.112 | [-0.156, +0.372] | no detectable change |
| LLM latency per request (s) | 1.513 | 1.633 | +0.120 | [+0.097, +0.142] | worse |
| total latency per request (s) | 2.074 | 2.233 | +0.159 | [+0.078, +0.240] | worse |
| prompt tokens per request | 343.860 | 422.860 | +79.000 | [+79.000, +79.000] | worse |
| completion tokens per request | 140.864 | 152.312 | +11.448 | [+9.396, +13.484] | worse |
