# Compare 20261211-0022-hosted-v7-chain-live (A) vs 20261211-0939-hosted-v8-learner-level (B)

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
| current skills precision | 0.758 | 0.742 | -0.016 | [-0.047, +0.016] | no detectable change |
| current skills recall | 0.897 | 0.903 | +0.006 | [-0.022, +0.033] | no detectable change |
| target skills precision | 0.430 | 0.405 | -0.026 | [-0.059, +0.004] | no detectable change |
| target skills recall | 0.641 | 0.655 | +0.014 | [-0.021, +0.049] | no detectable change |
| hit rate@k | 0.747 | 0.791 | +0.044 | [-0.031, +0.124] | no detectable change |
| path precision (acceptable / path) | 0.356 | 0.326 | -0.030 | [-0.080, +0.017] | no detectable change |
| target coverage (builder) | 0.891 | 0.885 | -0.006 | [-0.023, +0.012] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.000 | 0.004 | +0.004 | [+0.000, +0.016] | no detectable change |
| path length | 3.072 | 3.400 | +0.328 | [+0.096, +0.564] | higher |
| LLM latency per request (s) | 1.513 | 1.640 | +0.127 | [+0.103, +0.150] | worse |
| total latency per request (s) | 2.074 | 2.331 | +0.258 | [+0.188, +0.326] | worse |
| prompt tokens per request | 343.860 | 422.860 | +79.000 | [+79.000, +79.000] | worse |
| completion tokens per request | 140.864 | 152.452 | +11.588 | [+9.412, +13.716] | worse |
