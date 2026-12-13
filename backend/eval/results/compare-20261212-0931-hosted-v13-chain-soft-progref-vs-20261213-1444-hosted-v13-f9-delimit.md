# Compare 20261212-0931-hosted-v13-chain-soft-progref (A) vs 20261213-1444-hosted-v13-f9-delimit (B)

| | A | B |
|---|---|---|
| suite | None | None |
| provider | hosted | hosted |
| model | UTM | UTM |
| repeats | 5 | 5 |
| cases | 50 | 50 |
| git | 854cd41+dirty | 82dcdf7+dirty |
| cases_sha | 2fb85cabd64c | 2fb85cabd64c |
| courses_sha | e0511f84fc24 | e0511f84fc24 |

Paired two-level bootstrap over cases and repeats, 10000 samples, 95% interval for B - A. Each case weighs the same.

| metric | A | B | B - A | 95% CI | verdict |
|---|---|---|---|---|---|
| valid profile rate | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| retries per request | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| current skills precision | 0.756 | 0.786 | +0.030 | [+0.001, +0.060] | better |
| current skills recall | 0.889 | 0.892 | +0.003 | [-0.030, +0.037] | no detectable change |
| target skills precision | 0.404 | 0.430 | +0.026 | [-0.000, +0.057] | no detectable change |
| target skills recall | 0.665 | 0.662 | -0.003 | [-0.034, +0.026] | no detectable change |
| hit rate@k | 0.876 | 0.867 | -0.009 | [-0.058, +0.036] | no detectable change |
| path precision (acceptable / path) | 0.396 | 0.409 | +0.014 | [-0.023, +0.051] | no detectable change |
| target coverage (builder) | 0.878 | 0.889 | +0.011 | [-0.006, +0.030] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| path length | 3.436 | 3.220 | -0.216 | [-0.460, +0.016] | no detectable change |
| LLM latency per request (s) | 1.647 | 1.635 | -0.012 | [-0.036, +0.012] | no detectable change |
| total latency per request (s) | 2.457 | 3.674 | +1.218 | [+0.827, +1.664] | worse |
| prompt tokens per request | 478.860 | 555.860 | +77.000 | [+77.000, +77.000] | worse |
| completion tokens per request | 152.936 | 150.112 | -2.824 | [-5.028, -0.576] | better |
