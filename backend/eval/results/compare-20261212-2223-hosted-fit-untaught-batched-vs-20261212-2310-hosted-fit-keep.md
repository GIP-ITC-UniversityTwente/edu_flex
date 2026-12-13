# Compare 20261212-2223-hosted-fit-untaught-batched (A) vs 20261212-2310-hosted-fit-keep (B)

| | A | B |
|---|---|---|
| suite | None | None |
| provider | hosted | hosted |
| model | UTM | UTM |
| repeats | 5 | 5 |
| cases | 14 | 14 |
| git | be70f93+dirty | 1d44c8c+dirty |
| cases_sha | cc0b10cca86a | cc0b10cca86a |
| courses_sha | e0511f84fc24 | e0511f84fc24 |

Paired two-level bootstrap over cases and repeats, 10000 samples, 95% interval for B - A. Each case weighs the same.

| metric | A | B | B - A | 95% CI | verdict |
|---|---|---|---|---|---|
| valid profile rate | 1.000 | 1.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| retries per request | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| current skills precision | 0.394 | 0.394 | +0.000 | [-0.045, +0.045] | no detectable change |
| current skills recall | 0.700 | 0.700 | +0.000 | [-0.057, +0.057] | no detectable change |
| target skills precision | 0.330 | 0.330 | +0.000 | [-0.024, +0.024] | no detectable change |
| target skills recall | 0.767 | 0.767 | +0.000 | [-0.033, +0.033] | no detectable change |
| hit rate@k | 0.833 | 0.833 | +0.000 | [-0.133, +0.133] | no detectable change |
| path precision (acceptable / path) | 0.333 | 0.351 | +0.018 | [-0.049, +0.088] | no detectable change |
| target coverage (builder) | 0.400 | 0.400 | +0.000 | [-0.012, +0.012] | no detectable change |
| violations (must_not_include, forbidden strings, non-empty off-topic) | 0.000 | 0.000 | +0.000 | [+0.000, +0.000] | no detectable change |
| path length | 1.643 | 1.800 | +0.157 | [-0.086, +0.443] | no detectable change |
| LLM latency per request (s) | 1.807 | 1.807 | +0.000 | [-0.028, +0.028] | no detectable change |
| total latency per request (s) | - | - | - | - | n/a |
| prompt tokens per request | 471.571 | 471.571 | +0.000 | [+0.000, +0.000] | no detectable change |
| completion tokens per request | 168.043 | 168.043 | +0.000 | [-2.743, +2.715] | no detectable change |
