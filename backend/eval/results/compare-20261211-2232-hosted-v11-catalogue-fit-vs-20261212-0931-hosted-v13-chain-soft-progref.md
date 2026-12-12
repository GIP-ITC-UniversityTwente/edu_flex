# Compare 20261211-2232-hosted-v11-catalogue-fit (A) vs 20261212-0931-hosted-v13-chain-soft-progref (B)

| | A | B |
|---|---|---|
| suite | None | None |
| provider | hosted | hosted |
| model | UTM | UTM |
| repeats | 5 | 5 |
| cases | 50 | 50 |
| git | 821d6b7+dirty | 854cd41+dirty |
| cases_sha | 2fb85cabd64c | 2fb85cabd64c |
| courses_sha | e0511f84fc24 | e0511f84fc24 |

Paired two-level bootstrap over cases and repeats, 10000 samples, 95% interval for B - A. Each case weighs the same.

| metric | A | B | B - A | 95% CI | verdict |
|---|---|---|---|---|---|
| valid profile rate | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| retries per request | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| current skills precision | 0.763 | 0.756 | -0.007 | [-0.032, +0.015] | no detectable change |
| current skills recall | 0.903 | 0.889 | -0.013 | [-0.039, +0.008] | no detectable change |
| target skills precision | 0.400 | 0.404 | +0.004 | [-0.018, +0.026] | no detectable change |
| target skills recall | 0.666 | 0.665 | -0.000 | [-0.025, +0.024] | no detectable change |
| hit rate@k | 0.853 | 0.876 | +0.022 | [-0.040, +0.093] | no detectable change |
| path precision (acceptable / path) | 0.396 | 0.396 | -0.000 | [-0.039, +0.038] | no detectable change |
| target coverage (builder) | 0.876 | 0.878 | +0.001 | [-0.015, +0.017] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| path length | 3.256 | 3.436 | +0.180 | [-0.052, +0.440] | no detectable change |
| LLM latency per request (s) | 1.651 | 1.647 | -0.004 | [-0.024, +0.017] | no detectable change |
| total latency per request (s) | 2.275 | 2.457 | +0.182 | [+0.107, +0.259] | worse |
| prompt tokens per request | 478.860 | 478.860 | +0.000 | [+0.000, +0.000] | no detectable change |
| completion tokens per request | 153.108 | 152.936 | -0.172 | [-2.116, +1.844] | no detectable change |
