# Compare 20261211-0022-hosted-v7-chain-live (A) vs 20261211-0912-hosted-v8-replay-level-demote (B)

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
| current skills precision | 0.758 | 0.758 | +0.000 | [-0.015, +0.015] | no detectable change |
| current skills recall | 0.897 | 0.897 | +0.000 | [-0.018, +0.017] | no detectable change |
| target skills precision | 0.430 | 0.430 | +0.000 | [-0.019, +0.019] | no detectable change |
| target skills recall | 0.641 | 0.641 | +0.000 | [-0.018, +0.018] | no detectable change |
| hit rate@k | 0.747 | 0.747 | +0.000 | [-0.040, +0.040] | no detectable change |
| path precision (acceptable / path) | 0.356 | 0.370 | +0.014 | [-0.019, +0.048] | no detectable change |
| target coverage (builder) | 0.891 | 0.891 | +0.000 | [-0.011, +0.011] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| path length | 3.072 | 2.924 | -0.148 | [-0.352, +0.048] | no detectable change |
| LLM latency per request (s) | 1.513 | 1.513 | +0.000 | [-0.013, +0.013] | no detectable change |
| total latency per request (s) | - | - | - | - | n/a |
| prompt tokens per request | 343.860 | 343.860 | +0.000 | [+0.000, +0.000] | no detectable change |
| completion tokens per request | 140.864 | 140.864 | +0.000 | [-1.232, +1.256] | no detectable change |
